# 23-Visual-Note-Generator-Skill-安裝

> 版本：2026-06-19 三 Agent 共用版
> 用途：使用固定、可攜的手繪筆記轉圖流程，搭配可替換的個人 Style Profile，生成方向正確、文字與版面忠實、16:9、至少 2K 的圖解作品。

## 設計原則

這個 Skill 將「通用流程」和「個人風格」分開：

| 檔案 | 責任 | 是否因使用者而改變 |
|---|---|---|
| `SKILL.md` | 觸發、載入順序、流程與 Style Profile 邊界 | 否 |
| `references/workflow-contract.md` | 方向校正、必要提問、生成步驟、輸出格式、作品集交付 | 否 |
| `references/generation-guardrails.md` | 內容與版面限制、提示結構、驗收、修復與踩坑 | 否 |
| `references/style-profile-guide.md` | Style Profile 欄位、優先序與替換方式 | 否 |
| `references/default-style-profile.yaml` | 預設風格；內建暖色教育型手繪風格，純文字即可使用，不含個人名字或簽名 | 是 |
| `references/style-profile-template.yaml` | 其他使用者建立個人風格的空白模板 | 是 |
| `agents/openai.yaml` | Codex UI 顯示名稱、簡介與預設啟動 prompt | 否；不是流程或風格來源 |

## 預設效果

所有 LazyPack 安裝者預設都會取得同一套文字化風格：近白暖底、黑色手繪線、低飽和粉彩、橘紅重點、大量留白、克制點綴、教育型 Q 版人物與手寫標題。

這個預設不依賴任何本機圖片路徑，也不會替主角簽名。若使用者本機有角色圖或作品集，可作為額外 fidelity reference；若沒有，仍使用 YAML 文字風格完成生成。

要用自己的風格或簽名，照 `style-profile-template.yaml` 建一份個人 profile，存成 `{{SYNC_ROOT}}/knowledge/visual-note-style-profile.yaml`；它會優先於內建預設，之後更新 LazyPack 也不會被覆蓋。

## 固定 Workflow

- 先校正照片方向，再讀取文字與版面。
- 建立精確文字、版面、圖示與人物姿勢清單。
- 原稿有人物時，先確認保留、套用 Profile 角色，或建立其他 Q 版角色。
- 保留人物方向、角度、手勢與道具，不自行新增動作。
- 原文逐字保留，版塊只接受小幅挪移。
- 每次編修後重新檢查全部文字與版面。
- 成品固定 16:9，最終至少 2560 × 1440。
- 使用者確認成品後，才詢問是否存入作品集。
- `--out` 指到不是這個技能產生的既有檔時會停下、不蓋掉（更新前的舊成品也算，先移走或換檔名）；多頁 TIFF／GIF 先用它印出的 `split` 指令拆頁（2027-01-02）。

## 改成自己的風格

1. 複製 `references/style-profile-template.yaml`。
2. 依 3–8 張代表作品填入背景、線條、配色、字體、裝飾、角色與參考圖用途。
3. 將完成的內容存成新的 YAML，並在使用時明確選擇；若要成為預設，取代 `default-style-profile.yaml`。
4. 不要修改 `workflow-contract.md` 來改顏色、角色或手繪風格。
5. 本機資產路徑是選用項目；維持 `missing_asset_behavior: use_text_profile`。

## 安裝

本文件採自含式安裝；全域 skill 的實體主版本在 `{{SYNC_ROOT}}/skills/visual-note-generator/`，三個 Agent 的 skills 入口透過 symlink 指向這個主版本。LazyPack 不再維護舊式獨立 skill 子目錄。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`visual-note-generator`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- visual-note-generator ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "visual-note-generator：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "visual-note-generator：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/visual-note-generator"
lazypack_backup=""
lazypack_shipped='SKILL.md
agents/openai.yaml
references/default-style-profile.yaml
references/generation-guardrails.md
references/style-profile-guide.md
references/style-profile-template.yaml
references/workflow-contract.md
scripts/visual_note_size.py
tests/test_visual_note_size.py'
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
    printf '%s\n' "visual-note-generator：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/visual-note-generator.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "visual-note-generator：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/visual-note-generator.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "visual-note-generator：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "visual-note-generator：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "visual-note-generator：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/visual-note-generator"
# visual-note-generator/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-note-generator/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/visual-note-generator/SKILL.md" <<'AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_SKILL_MD_0E95F5A366'
---
name: visual-note-generator
description: "觸發：手繪筆記、圖解筆記、白紙草圖、拍照筆記。轉成正立、忠於原稿的 16:9 圖解筆記。"
---

# Visual Note Generator

Create one finished raster visual note from one hand-drawn source. Keep the workflow portable and keep personal rendering style in a replaceable YAML Style Profile.

## 個人風格優先序

- 本技能不套個人風格（`core-rules.md`〈個人風格優先序〉的例外）：圖解筆記照原稿與本技能自己的 style profile。
- 圖上的字忠於原稿：原稿怎麼寫就怎麼畫，不為了中英文之間的空白去改。只有原稿沒有、由你補上的標題或說明，中文和英文、數字之間才留一個半形空白。

## File Responsibilities

- `SKILL.md`: trigger, routing, loading order, and ownership boundaries.
- `references/workflow-contract.md`: process steps, required questions, output contract, and portfolio handoff.
- `references/generation-guardrails.md`: content/layout locks, prompt construction, validation, failure recovery, and learned pitfalls.
- `references/style-profile-guide.md`: Style Profile schema, precedence, customization, and portability rules.
- `references/default-style-profile.yaml`: bundled default style: a warm educational hand-drawn look that every LazyPack installation can reproduce without local image assets. It carries no personal name or signature.
- `references/style-profile-template.yaml`: blank portable starting point for another user's style.
- `scripts/visual_note_size.py`: measures real pixels. `check` (exactly 16:9 and at least 2560 × 1440), `fit` (pad to 16:9 with the paper colour, then uniform Lanczos upscale; never stretches, never crops), `orient` (bakes EXIF orientation into pixels and rotates a working copy), `split` (a multi-page scan into one PNG per page, `<name>-page1.png` …; page numbers are zero-padded to the width of the page count, so 12 pages give `-page01` … `-page12` and sort in page order, while 9 pages or fewer keep the unpadded names), `shrink` (an image over the pixel limit to a 12,000-pixel long side).
- `tests/`: `python3 -m unittest discover -s tests` (without Pillow the Pillow tests are skipped and the rest still pass; run with `python-tools-python` for the full suite).
- `agents/openai.yaml`: Codex UI metadata only. Never treat it as workflow instructions, output rules, or style data.

## Mandatory Loading Order

Before analyzing or generating:

1. Read `references/workflow-contract.md` completely.
2. Read `references/generation-guardrails.md` completely.
3. Read `references/style-profile-guide.md` completely.
4. Resolve and read exactly one Style Profile:
   - explicit profile supplied or selected by the user;
   - otherwise the personal default `{{SYNC_ROOT}}/knowledge/visual-note-style-profile.yaml` when it exists (private, never bundled into LazyPack);
   - otherwise `references/default-style-profile.yaml`.

Do not merge Style Profile fields into the generic workflow files. Do not infer generic workflow rules from a personal profile.

## Style Profile Precedence

Use this order:

1. the user's explicit instructions for the current image;
2. a user-selected or attached Style Profile;
3. the personal default `{{SYNC_ROOT}}/knowledge/visual-note-style-profile.yaml` when it exists;
4. the bundled `default-style-profile.yaml`;
5. generic clean hand-drawn rendering only if no profile can be read.

User instructions may override style choices, but never override source-text fidelity or safety constraints unless the user explicitly corrects the source content.

## Execution

- Generate or edit the raster result through the route in〈Agent Execution Notes〉below.
- Treat the upright source image as the sole content and composition authority.
- Treat the selected Style Profile as rendering data only.
- Apply the workflow and guardrails independently of which Style Profile is selected.
- Script: `{{SYNC_ROOT}}/skills/visual-note-generator/scripts/visual_note_size.py`. Write this full path in every command (each agent command runs in a fresh shell, so a variable set earlier is gone, and a relative path fails from the project folder). Run it with `python3`; when that Python lacks Pillow, use `python-tools-python` (all three agents share it) with the same arguments.
- Orientation: make the upright working copy with `python3 "{{SYNC_ROOT}}/skills/visual-note-generator/scripts/visual_note_size.py" orient <photo> --out <work>/upright.png [--clockwise 90|180|270]`, then view it before transcribing. iPhone HEIC/HEIF works without extra installs: with `pillow_heif` it is read directly; otherwise macOS converts it with the built-in `sips` (EXIF orientation kept). On other systems without `pillow_heif`, the script exits 2 with a hint: export the photo as JPEG or PNG first. CMYK JPEGs are converted to RGB. A multi-page scan (TIFF) or an animated file is refused (exit 1) with the `split` command to paste: run each page as its own note, because taking only page 1 would drop the rest silently.
- Size: deliver exactly 16:9 and at least 2560 × 1440 pixels, measured by script, never by eye:
  1. Run `python3 "{{SYNC_ROOT}}/skills/visual-note-generator/scripts/visual_note_size.py" check <native output>`.
  2. Not exactly 16:9, or smaller than 2560 × 1440 → `python3 "{{SYNC_ROOT}}/skills/visual-note-generator/scripts/visual_note_size.py" fit <native output> --out <final>.png` straight away (a Codex landscape image is usually 1672 × 941, before 2026-12 often 3:2; neither is exactly 16:9, so regenerating rarely helps and uploads the source again). It applies EXIF orientation, pads the short side with the source's own paper colour (transparent edges stay transparent) to the smallest exact 16:9 canvas, then upscales uniformly with Lanczos. Never stretch, never centre-crop (do not use `codex_image.py --size`, which crops), never resize width and height by different factors. If it warns about an uneven border, look at the result; when the seam shows, regenerate or ask the user. If it warns that the upscale exceeded 4×, zoom in and check that lines and text are still sharp; regenerate or ask for a larger original when they are not.
  3. Only when `fit` refuses because padding would exceed 35% of the canvas (the source is too far from 16:9; no output file is written) → regenerate once with the same prompt and an explicit 16:9 landscape request, then `fit` again. Still refused → ask the user.
  4. Run `check` again on the exact file you will show, save, or hand off. Only `PASS` counts; act on the exit code table below.
- `check` / `fit` exit codes (this table is the single source; the references point here):

  | Exit | Line | Meaning | What to do |
  | :-- | :-- | :-- | :-- |
  | 0 | `PASS` | exactly 16:9, at least the minimum size, fully decoded, not blank | deliver |
  | 1 | `FAIL` | wrong ratio or too small; blank (single colour, or under 0.05% of pixels visible at alpha ≥ 16); over the pixel limit, truncated or corrupt (`check` only); animated or multi-page (GIF, APNG, WebP, TIFF; `orient` too); `fit` padding over 35% | ratio or size → `fit`; over the limit → run the printed `shrink` command; blank or corrupt → regenerate; multi-page → run the printed `split` command; padding over 35% → step 3 above |
  | 2 | `ERROR` | file missing, bad arguments, `--out` is the source itself, a symlink loop, a folder, a place without write permission, or an existing file this tool did not make (or that was edited since), an `--out` suffix other than `.png`/`.jpg`/`.jpeg`, a transparent image written to JPEG without `--background` (`orient` and `shrink`: use `.png`), or a format this computer cannot read (for example HEIC with neither `pillow_heif` nor macOS `sips`); for `fit` and `orient` also a source that is over the pixel limit (about 179 million pixels), truncated or corrupt, and a Python without Pillow | read the line: fix the path or arguments (choose a new output name); export HEIC as JPEG or PNG; run the printed `shrink` command for an oversized image; a corrupt native output → regenerate; no Pillow → `python-tools-python` |
  | 3 | `UNVERIFIED` | `check` only: this Python has no Pillow, so the pixels were never decoded | rerun with `python-tools-python`; never treat it as `PASS` |
  | 4 | `TEST-ONLY` | `--min-width`/`--min-height` set below 2560 × 1440 | test runs only; never use for delivery. A stricter minimum (for example 3840 × 2160) is a normal check and can `PASS` |

  With several files, `check` reports each one and exits with the most severe code: `FAIL` > `ERROR` > `UNVERIFIED` > `TEST-ONLY` > `PASS`. `fit` refuses a non-16:9 minimum (exit 2) and judges its own output with the same rules as `check`. `fit` and `orient` never overwrite the source: when `--out` is the source file itself, including a hard link, a symlink, or the same file spelled with different case or Unicode normalization (NFC/NFD), they print one `ERROR` line, exit 2 and write nothing. An existing file at `--out` is replaced only when this tool made it and nobody edited it since (its outputs carry a mark with a checksum); any other file is neither replaced nor moved: choose another name. Outputs made before the mark existed count as other files. An RGB colour profile travels with the image; CMYK and greyscale sources are converted to sRGB through theirs. The file format always follows the `--out` suffix (PNG, or JPEG when the user asked for one). When `fit` fails (padding over 35%, blank, multi-page or unreadable source), a stale file this tool left at `--out` in an earlier run is moved to the Trash (renamed to `<name>.rejected` when there is no `trash` command) so a later `check` cannot pass it; the source is never touched.
- Output location: save working copies and the final PNG in the project's `100_Todo/projects/<task-name>/` (or the destination the user names), never only in an agent sandbox or a tool's default folder.

## Agent Execution Notes

- Shared steps: one upright working copy, one source specification, one prompt built per `generation-guardrails.md`, one Style Profile, the size steps above, and the same validation checklist, whichever agent runs.
- Codex adapter: use the native image tool (`image_gen`) with the upright working copy as the source reference. The tool itself runs on OpenAI's servers. When it is limited (quota, login, safety block), stop and ask before switching to another engine.
- Claude adapter: Claude Code has no native image tool. Use `image-generator`'s CLI route: `python3 "{{SYNC_ROOT}}/skills/image-generator/scripts/codex_image.py" --prompt <prompt.txt> --ref <work>/upright.png --shape landscape --out <work>/native.png`. **This uploads the handwritten source and the prompt to OpenAI** (and to Google if the user later agrees to the Gemini fallback). Tell the user before the first call; if the note holds private material (student or family names, personal data, unreleased work), ask first. Switching engines is the user's call: on `ASK：` / exit 3, ask before adding Gemini; switching to the local `qwenedit` route (`media-asset-kit` `media_kit.py edit`, nothing uploaded, Apple Silicon Mac only) also needs the user's yes first. Always pass a 16:9 size, because without `--width`/`--height` it keeps the input's ratio (a portrait phone photo comes out about 768 × 1024, which `fit` must refuse): `python3 "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/media_kit.py" edit --image <work>/upright.png --prompt <prompt.txt> --width 1024 --height 576 --out <work>/native.png`. The output is below 2560 × 1440, so it always needs `fit`; check it side by side against the source because it may redraw the whole image.
- AntiGravity adapter: use the native Gemini image tool with the upright working copy as reference (it runs on Google's servers). When it is limited, ask before switching to the Codex CLI route or local `qwenedit`.
- Fallback: when no route is authorized, deliver the source specification and the final prompt without an image.
- Verification: `visual_note_size.py check` prints `PASS` for the delivered file, and the validation checklist in `generation-guardrails.md` passes against the upright source.

## Portability

The bundled profile is textual and must work without any local asset folders. Local character sheets and portfolio images are optional fidelity references, not installation requirements.

Another user should keep the same Skill workflow and save a personal profile based on `style-profile-template.yaml` as `{{SYNC_ROOT}}/knowledge/visual-note-style-profile.yaml`, so LazyPack updates never overwrite it. They must not rewrite `workflow-contract.md` merely to change colors, handwriting, characters, decorations, or visual mood.
AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_SKILL_MD_0E95F5A366

# visual-note-generator/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-note-generator/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/visual-note-generator/agents/openai.yaml" <<'AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "圖解筆記生成"
  short_description: "把手繪筆記套用可替換 Style Profile 生成圖解"
  default_prompt: "Use $visual-note-generator to turn this hand-drawn note into an upright, source-faithful 16:9 visual note using the selected Style Profile."

policy:
  allow_implicit_invocation: true
AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_AGENTS_OPENAI_YAML_DEB9755D27

# visual-note-generator/references/default-style-profile.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-note-generator/references/default-style-profile.yaml")"
cat > "{{SYNC_ROOT}}/skills/visual-note-generator/references/default-style-profile.yaml" <<'AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_REFERENCES_DEFAULT_STYLE_PROFILE_YAML_C1D1A71E43'
profile_version: "1.0"
profile_id: "warm-educational-default"
display_name: "Warm educational hand-drawn notes"
classification: "personal-rendering-style-only"

visual_style:
  canvas_mood:
    background: "very pale warm white or ivory, nearly white"
    white_space_ratio: "approximately 75-85 percent"
    texture: "subtle paper or marker texture; never tan, sepia, gray, or heavily shaded"
  line_language:
    primary: "clean black hand-marker or pen outlines"
    geometry: "slightly human and irregular, never sterile vector-perfect"
    fills: "light marker hatching or translucent pastel washes"
    arrows: "simple black hand-drawn arrows and braces"
  palette:
    primary_accent: "orange-red for title banners, flags, underlines, and key emphasis"
    secondary_accents:
      - "clear blue"
      - "soft purple"
      - "leaf green"
      - "yellow-orange"
      - "soft pink"
    fill_behavior: "low saturation, translucent, pale enough that white remains dominant"
    avoid:
      - "heavy gradients"
      - "dark shadows"
      - "muddy beige"
      - "neon colors"
      - "large saturated panels"
  typography:
    traditional_chinese: "clear handwritten marker lettering"
    english: "simple handwritten Latin lettering"
    body_color: "black"
    emphasis_colors:
      - "orange-red"
      - "dark blue"
    hierarchy: "large title, medium section labels, compact readable body text"
  composition_preferences:
    atmosphere: "clean sketchbook spread with generous breathing room"
    title_treatments:
      - "ribbon banner"
      - "outlined arrow banner"
      - "large handwritten title with underline"
    common_shapes:
      - "rounded rectangles"
      - "speech and thought bubbles"
      - "Venn circles"
      - "simple grids and axes"
      - "hand-drawn braces"
      - "mountains, roads, flags, keys, stars, and lightbulbs when supported by the source"
    decoration: "sparse stars, spark lines, clouds, tape strokes, and underlines; never decorate every empty area"
    density: "spacious, readable, educational, and warm rather than corporate"

character_profiles:
  main_character:
    role: "recurring professional Q-version educator"
    appearance:
      hair: "short black hair with soft layered bangs"
      eyes: "large warm dark-brown eyes"
      face: "round friendly face with light blush"
      outfit: "white inner shirt, light beige-orange striped overshirt, khaki pants, white sneakers"
      mood: "warm, optimistic, curious, calm, and helpful"
    rendering: "professional educational chibi; expressive but not babyish"
    pose_policy: "match the source pose, direction, gesture, visible face angle, and props instead of defaulting to a front-facing presenter"
    # No signature by default. A personal profile may set required: true and its own exact_text.
    signature:
      required: false
      exact_text: ""
      placement: "small handwritten signature beside the character without covering content"
  other_characters:
    rendering: "use the same professional educational chibi line language"
    identity_policy: "preserve supplied hair, glasses, clothing, role cues, and source pose"
    signature_policy: "never give another character the main character's signature"

reference_guidance:
  use_by_property:
    mountain_road_and_summit: "a portfolio work with a mountain road and summit motif"
    pale_palette_and_diagrams: "a portfolio work with a pale palette and diagrams"
    thinking_side_profile_and_boxes: "a portfolio work with a side-profile thinking pose and boxes"
    multi_character_role_scenes: "a portfolio work with several role characters"
    mixed_diagrams_and_restrained_decoration: "a portfolio work mixing diagrams with restrained decoration"
    rear_three_quarter_backpack_and_road: "a portfolio work with a rear three-quarter backpack figure on a road"
  selection_rule: "select references by one named property and do not copy unrelated content"

optional_asset_routes:
  character_assets: ""  # 私人角色素材路徑由個人 profile 指定，公開預設不放
  visual_note_references: "{{SYNC_ROOT}}/knowledge/visual-note-references/"
  obsidian_portfolio: "{{OBSIDIAN_VAULT}}/創作庫/Visual-Note-References/"
  missing_asset_behavior: "use_text_profile"

rendering_snippet: "Render as a warm educational visual note: near-white warm ivory background, clean black hand-marker lines, slight human irregularity, sparse orange-red emphasis, pale blue/purple/green/yellow-orange/pink washes, generous whitespace, handwritten Traditional Chinese, restrained sketchbook decoration, and professional educational Q-version characters."
AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_REFERENCES_DEFAULT_STYLE_PROFILE_YAML_C1D1A71E43

# visual-note-generator/references/generation-guardrails.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-note-generator/references/generation-guardrails.md")"
cat > "{{SYNC_ROOT}}/skills/visual-note-generator/references/generation-guardrails.md" <<'AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_REFERENCES_GENERATION_GUARDRAILS_MD_9CC057022D'
# Generation Guardrails and Failure Recovery

These rules apply to every Style Profile.

## Content and Composition Locks

- Use the upright source as the sole authority for concepts, wording, hierarchy, and visual logic.
- Preserve all text verbatim. Do not summarize, shorten, modernize, translate, or replace difficult words.
- Preserve relative block placement, reading order, character side, direction, pose, gesture, and props.
- Preserve small marks that carry meaning: dot anchors, slash direction, speech tails, thought marks, callout pointers, arrow direction, underlines, and emphasis strokes.
- Do not force a standard infographic layout over the source.
- Do not add unsupported concepts, labels, characters, metaphors, examples, or claims.
- Small spacing, scale, and alignment adjustments are allowed only for legibility and 16:9 fitting.

## Prompt Assembly Contract

Build generation or edit prompts in this order:

1. `REFERENCE ROLES`: state the role of every supplied image.
2. `EXACT TEXT`: list canonical strings verbatim.
3. `COMPOSITION INVARIANTS`: list locations, reading order, diagrams, and character direction/pose.
4. `SELECTED STYLE PROFILE`: translate only the relevant profile fields into rendering instructions.
5. `CHARACTER DECISION`: state the confirmed identity and any profile-defined signature rule.
6. `OUTPUT CONTRACT`: 16:9, highest native quality, final minimum 2560 × 1440.
7. `NEGATIVE CONSTRAINTS`: no new content, no layout redesign, no gesture invention, no copied reference text, no watermark.

When a reference is used for one property, explicitly forbid copying its unrelated text, objects, people, gestures, or layout.

## Validation Checklist

Compare the generated image with the upright source and selected Style Profile:

- orientation is correct;
- aspect ratio is exactly 16:9 and dimensions are at least 2560 × 1440, shown by `python3 "{{SYNC_ROOT}}/skills/visual-note-generator/scripts/visual_note_size.py" check <file>` printing `PASS` (exit codes: `SKILL.md`〈Execution〉);
- pixel dimensions were inspected after the latest generation, edit, upscale, and save operation;
- any padding added by `fit` blends with the paper and covers no content;
- every string, number, punctuation mark, Latin letter, and symbol is correct;
- title and blocks preserve relative placement and reading order;
- diagrams and arrows preserve their relationships;
- characters preserve direction, pose, visible face angle, gesture, clothing, and props;
- profile-specific identity marks or signatures are present;
- palette, line style, typography, decoration, and visual density match the selected profile;
- no reference-only content leaked into the image;
- no watermark, accidental crop, or unintended border appears.

## Failure Recovery

Make one targeted correction at a time. State the exact change and declare all other elements invariant. Re-run the full validation checklist after every edit.

Before every targeted correction, re-open or re-view the upright source crop that contains the issue. Do not correct from the previous generated image alone.

Treat the user's correction as evidence that the current source specification is wrong or incomplete. Update `EXACT TEXT` or `COMPOSITION INVARIANTS` first; do not convert the correction into a long negative-constraint list unless it prevents a repeated model error.

If two targeted edit attempts keep corrupting correct text or layout:

- stop repeating broad image edits;
- explain the unstable elements;
- use deterministic text overlay/compositing when appropriate, or ask the user which defect should be prioritized;
- never claim exact text fidelity without re-reading the image.

For background, paper tone, shadow, or warmth mismatches after content approval:

- compare against two to four selected portfolio references before changing the image;
- prefer deterministic pixel-level or compositing adjustment that affects only low-saturation paper/background areas;
- preserve text, line art, characters, props, and layout;
- re-check dimensions and aspect ratio after the adjustment.

## Learned Pitfalls

### Orientation Drift

Raw pixels and displayed EXIF orientation may differ. Rotate a working copy and inspect it before deciding left/right placement. If an image tool only changes EXIF metadata or produces a blank/black working copy, it is not a valid normalization step; create a new pixel-rotated working copy and view it before transcription.

### Handwriting Misread

Similar Chinese characters, abbreviations, or Latin letters are easily misread. Build a canonical text inventory and ask about uncertain strings before generation.

Do not treat visible but small marks as optional decoration. In source-faithful notes, items like `XXX`, small circles, slashes, tails, and horizontal thought lines may encode relationships and must be transcribed into the source specification.

### Correction Drift

User corrections often describe what is already in the source. They should repair the source specification and guide a fresh comparison with the upright image. Do not frame source-reading fixes as arbitrary hard constraints, and do not keep editing from memory of a previous failed generation.

### Character Drift

Style references can move a character to another side or invent a presenter gesture. Source pose and direction are hard invariants.

When replacing a simple source figure with a profile character, map the source figure's position, facing direction, expression, gesture, and prop directly onto the profile identity. Do not default to the profile's common presenter pose.

### Missing Identity Mark

A profile may require a signature or author mark. Treat it as identity data and validate it after every generation or edit.

### Style Profile Contamination

Do not copy workflow rules, output dimensions, or source text into a Style Profile. Do not copy palette or character identity into workflow files.

### Reference Contamination

A motif reference can introduce tunnels, flags, text, or props. Restrict every reference to one declared role.

### Missing Portfolio Calibration

When a Style Profile points to existing visual-note references, inspect representative portfolio images before generation. Same-series references and profile-named references are the best calibration source for background warmth, line density, character rendering, and accent restraint.

### Edit Regression

An edit may silently damage previously correct areas. Re-check all text and layout after every edit.

### Style-Only Regeneration Risk

Regenerating the whole image to fix paper tone, shadow, or subtle palette can damage correct text and layout. Once content is approved, prefer local background adjustment or compositing and then verify dimensions.

### False 2K Assumption

Do not treat “high resolution” as proof of 2K. Inspect pixel dimensions with `visual_note_size.py check` and run `fit` when required.

### Stretch or Crop to Fit

A native output such as 1536 × 1024 cannot become 2560 × 1440 by resizing alone without distortion, and a centre crop cuts source content. Use `visual_note_size.py fit` (pad with the paper colour, then uniform upscale); never resize width and height by different factors and never use a cropping `--size` option.

The dimension check must run on the actual file being shown, saved, or handed off, not only on an earlier generated version.
AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_REFERENCES_GENERATION_GUARDRAILS_MD_9CC057022D

# visual-note-generator/references/style-profile-guide.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-note-generator/references/style-profile-guide.md")"
cat > "{{SYNC_ROOT}}/skills/visual-note-generator/references/style-profile-guide.md" <<'AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_REFERENCES_STYLE_PROFILE_GUIDE_MD_6CDDFC8991'
# Style Profile Guide

A Style Profile is personal rendering data. It changes how a note looks without changing how the Skill works.

## What Belongs in a Style Profile

- background tone and texture;
- line weight, irregularity, and drawing medium;
- palette and fill behavior;
- typography appearance and emphasis colors;
- typical shapes and decorative vocabulary;
- whitespace and visual-density preferences;
- character identities, appearance, clothing, author marks, and signature rules;
- optional portfolio filenames and asset paths used only for fidelity;
- a concise rendering prompt snippet.

## What Must Not Be in a Style Profile

- orientation workflow;
- required user questions;
- source transcription rules;
- output aspect ratio, resolution, or file format;
- generic content/layout fidelity rules;
- validation procedure;
- failure recovery;
- save, overwrite, or portfolio handoff behavior.

Those belong in `workflow-contract.md` or `generation-guardrails.md`.

## Default and Custom Profiles

`default-style-profile.yaml` is the bundled textual style. It is the default for every LazyPack installation, carries no personal name or signature, and works without private or local image folders. A personal profile at `{{SYNC_ROOT}}/knowledge/visual-note-style-profile.yaml` takes precedence when it exists.

To use another personal style:

1. Copy `style-profile-template.yaml` to `{{SYNC_ROOT}}/knowledge/` (as `visual-note-style-profile.yaml` for your personal default, or under another name for a profile you select explicitly). Do not save personal profiles inside this skill folder: LazyPack updates replace it.
2. Give it a unique `profile_id` and `display_name`.
3. Analyze three to eight representative works and fill only stable visual traits.
4. Add optional local asset paths if available; keep `missing_asset_behavior: use_text_profile`.
5. Select that file explicitly in the request, or save it as `{{SYNC_ROOT}}/knowledge/visual-note-style-profile.yaml` to make it your personal default without editing the bundled profile.
6. Keep workflow and guardrail files unchanged.

## Profile Precedence

1. current user instructions;
2. explicitly selected profile;
3. personal default `{{SYNC_ROOT}}/knowledge/visual-note-style-profile.yaml`, when it exists;
4. bundled default profile;
5. generic clean hand-drawn fallback.

## Asset Behavior

Asset paths are optional fidelity enhancements. A portable installation must still render from the YAML's textual traits when those paths are absent.

Never create another user's personal folder structure merely because an optional path is missing.

## Schema Stability

Keep these top-level keys:

- `profile_version`
- `profile_id`
- `display_name`
- `classification`
- `visual_style`
- `character_profiles`
- `reference_guidance`
- `optional_asset_routes`
- `rendering_snippet`

Additional style-only keys are allowed. Workflow keys are not.
AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_REFERENCES_STYLE_PROFILE_GUIDE_MD_6CDDFC8991

# visual-note-generator/references/style-profile-template.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-note-generator/references/style-profile-template.yaml")"
cat > "{{SYNC_ROOT}}/skills/visual-note-generator/references/style-profile-template.yaml" <<'AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_REFERENCES_STYLE_PROFILE_TEMPLATE_YAML_07855E64EB'
profile_version: "1.0"
profile_id: "replace-with-unique-id"
display_name: "Replace with personal style name"
classification: "personal-rendering-style-only"

visual_style:
  canvas_mood:
    background: "Describe background color and brightness"
    white_space_ratio: "Describe desired whitespace"
    texture: "Describe paper, marker, watercolor, or other texture"
  line_language:
    primary: "Describe line color and medium"
    geometry: "Describe line regularity"
    fills: "Describe fill technique"
    arrows: "Describe arrow and connector style"
  palette:
    primary_accent: "Primary accent"
    secondary_accents:
      - "Accent 1"
      - "Accent 2"
    fill_behavior: "Describe saturation and opacity"
    avoid:
      - "Unwanted palette behavior"
  typography:
    traditional_chinese: "Describe Chinese lettering"
    english: "Describe Latin lettering"
    body_color: "Body text color"
    emphasis_colors:
      - "Emphasis color"
    hierarchy: "Describe title, section, and body hierarchy"
  composition_preferences:
    atmosphere: "Describe overall visual atmosphere"
    title_treatments:
      - "Preferred title treatment"
    common_shapes:
      - "Preferred shape vocabulary"
    decoration: "Describe allowed decoration and density"
    density: "Describe whitespace and information density"

character_profiles:
  default_character:
    role: "Describe recurring character role"
    appearance:
      hair: "Describe"
      eyes: "Describe"
      face: "Describe"
      outfit: "Describe"
      mood: "Describe"
    rendering: "Describe character illustration style"
    pose_policy: "Describe only style-specific pose tendencies; source pose remains authoritative"
    signature:
      required: false
      exact_text: ""
      placement: ""

reference_guidance:
  use_by_property: {}
  selection_rule: "select references by one named property and do not copy unrelated content"

optional_asset_routes:
  character_assets: ""
  visual_note_references: ""
  obsidian_portfolio: ""
  missing_asset_behavior: "use_text_profile"

rendering_snippet: "Write one concise paragraph that describes only the personal rendering style."
AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_REFERENCES_STYLE_PROFILE_TEMPLATE_YAML_07855E64EB

# visual-note-generator/references/workflow-contract.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-note-generator/references/workflow-contract.md")"
cat > "{{SYNC_ROOT}}/skills/visual-note-generator/references/workflow-contract.md" <<'AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_REFERENCES_WORKFLOW_CONTRACT_MD_43267AFB66'
# Workflow Contract

This file defines the generic process and output behavior. It must remain valid when the personal Style Profile changes.

## Inputs

Required:

- one photographed or scanned hand-drawn note;
- a readable source or user corrections for ambiguous text.

Optional:

- a selected Style Profile;
- character identity references;
- portfolio images for style fidelity;
- a requested filename or destination (default: the project's `100_Todo/projects/<task-name>/`).

## Required Workflow

### 0. Normalize Orientation

- Inspect the raw image before transcription.
- If sideways or upside down, create a non-destructive upright working copy with pixels actually rotated, not merely an EXIF orientation tag changed.
- Apply the required clockwise or counterclockwise rotation exactly.
- View the working copy and confirm that text reads naturally before continuing. If the working copy renders blank, black, or otherwise invalid, remake it with another image tool before transcription.
- Use the upright working copy for all transcription, layout, and correction checks. Do not rely on the chat preview or memory of the original orientation.
- Never overwrite the original source image.
- Tool: `python3 "{{SYNC_ROOT}}/skills/visual-note-generator/scripts/visual_note_size.py" orient <photo> --out <work>/upright.png --clockwise 90` (0, 90, 180 or 270; EXIF orientation is applied first). It prints the new pixel size and refuses a blank or almost fully transparent result. HEIC, CMYK, multi-page scans and the Pillow fallback are covered in `SKILL.md`〈Execution〉.

### 1. Build a Source Specification

Record internally:

- every exact string, punctuation mark, number, Latin letter, and symbol;
- title, sections, diagrams, arrows, braces, icons, speech bubbles, and visual metaphor;
- relative positions, reading order, hierarchy, and whitespace;
- each character's location, direction, body angle, visible face angle, pose, gesture, clothing, and props.

User corrections are source-spec corrections, not extra style restrictions. Fold them back into the canonical transcription and composition notes, then continue to use the upright source as the placement authority.

Do not silently guess ambiguous handwriting. Ask only for the uncertain strings. User corrections become canonical.

### 2. Ask the Character Question When Needed

If a person appears in the source, ask whether to:

1. keep the original drawn character;
2. replace it with a character defined in the selected Style Profile;
3. create another Q-version character from a supplied reference.

Preserve the source direction, pose, gesture, props, and visible face angle. Allow only small shifts needed to prevent overlap. If no person appears, do not add one unless explicitly requested.

### 3. Resolve the Style Profile

- Use the profile precedence defined in `SKILL.md`.
- Read the profile before choosing reference images or writing the generation prompt.
- If optional asset paths do not exist, continue from the textual profile; do not fail and do not recreate another user's directory structure.
- If the user requests a different personal style, use or create a new profile based on `style-profile-template.yaml` rather than editing generic workflow files.

### 4. Select Reference Images

Use two to four references only when available and useful. Select by a named property such as palette, title treatment, diagram density, character angle, road/mountain rendering, or background paper tone.

When the selected profile points to a portfolio, inspect it before generation when available:

- the configured `visual_note_references` route from the selected Style Profile;
- the configured `obsidian_portfolio` route when accessible;
- same-series or nearby-numbered works first, then style matches named in `reference_guidance`.

Assign each image exactly one role:

- source image: content and composition authority;
- style reference: rendering only;
- character reference: identity only;
- motif reference: one named structural motif only.

### 5. Generate and Iterate

- Generate an upright 16:9 image at the highest native resolution available, through the route in `SKILL.md`〈Agent Execution Notes〉. Measure the native output with `python3 "{{SYNC_ROOT}}/skills/visual-note-generator/scripts/visual_note_size.py" check` before judging it.
- Preserve source text and composition; allow only small spacing adjustments.
- Inspect the first result against the upright source, not only against the user's latest text description or a previous generated version.
- Correct one issue at a time. Each correction must restate the relevant source placement, symbol direction, arrow/tail relationship, or character prop from the upright source.
- After every edit, re-check the entire image against the upright source and selected profile for regressions.
- For style-only corrections such as background tone, paper warmth, shadow cleanup, or subtle palette matching, prefer local image adjustment/compositing on the approved image when it preserves text and layout better than regenerating the whole note.

### 6. Produce the Final Deliverable

The final image must be:

- exactly 16:9;
- at least 2560 × 1440 pixels;
- PNG unless the user requests another format (`fit --out <final>.jpg` writes a real JPEG; convert other formats from the PNG afterwards);
- free of watermarks and unintended borders;
- visually checked after any required upscaling.

Inspect pixel dimensions with `python3 "{{SYNC_ROOT}}/skills/visual-note-generator/scripts/visual_note_size.py" check` for every generated, edited, upscaled, and saved candidate that might be shown or handed off. Do not infer resolution from display size, filename, or "high quality" wording.

When the native output is not exactly 16:9 or is smaller than 2560 × 1440:

1. Run `python3 "{{SYNC_ROOT}}/skills/visual-note-generator/scripts/visual_note_size.py" fit <native> --out <final>.png` first. It applies EXIF orientation, extends the paper background on the short side to the smallest exact 16:9 canvas (source pixels untouched; transparent edges stay transparent), then upscales uniformly with Lanczos to at least 2560 × 1440.
2. Only when `fit` refuses because padding would exceed 35% of the canvas (it writes no output file): regenerate once, restating the 16:9 landscape requirement, then `fit` again. Still refused → ask the user.
3. Never stretch to 2560 × 1440, never centre-crop, and never cut content to reach 16:9. A cropping helper such as `codex_image.py --size` is not allowed here.
4. If `fit` warns that the border colour is uneven, view the result; regenerate or ask the user when the padded seam is visible.
5. Run `check` on the final file; only `PASS` meets the contract. `FAIL`, `ERROR`, `UNVERIFIED` (no Pillow) and `TEST-ONLY` (lowered minimum) do not: what each exit code means and what to do next is in the exit code table in `SKILL.md`〈Execution〉.

### Default Output Location

Save the upright working copy, intermediate generations and the final PNG under the project's `100_Todo/projects/<task-name>/` unless the user names another destination. Do not leave them only in an agent sandbox or an image tool's default folder.

### 7. Portfolio Handoff

- Iterate until the user explicitly confirms the image is correct.
- Only after confirmation, ask whether to save it as a future style reference.
- If yes, confirm the filename and destination.
- Do not overwrite an existing work without explicit approval.
- Verify the saved file exists and meets the output contract.

## Further Questions

Ask only when one of these affects the result materially:

- ambiguous handwriting;
- unclear rotation direction;
- a character is present and identity choice is required;
- conflicting placement instructions;
- the user requests a non-default style but has not supplied or selected a profile;
- the destination or overwrite decision is unresolved after final approval.

Do not ask again for details already visible in the source or already specified by the user.
AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_REFERENCES_WORKFLOW_CONTRACT_MD_43267AFB66

# visual-note-generator/scripts/visual_note_size.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-note-generator/scripts/visual_note_size.py")"
cat > "{{SYNC_ROOT}}/skills/visual-note-generator/scripts/visual_note_size.py" <<'AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_SCRIPTS_VISUAL_NOTE_SIZE_PY_0C064BA601'
#!/usr/bin/env python3
"""visual-note-generator 的尺寸與方向工具：量實際像素，不靠看。

  check  <圖>...                 剛好 16:9（寬×9 = 高×16）且至少 2560×1440 才 PASS
  fit    <圖> --out <新檔.png>   補成 16:9 再放大：不拉伸、不裁切（--out 也可以是 .jpg）
  orient <圖> --out <新檔.png> [--clockwise 90|180|270]
                                 先把 EXIF 方向寫進像素，再順時針轉；輸出不帶 EXIF 方向
  split  <多頁檔>                 拆成一頁一個 PNG（放在旁邊，檔名避開既有的檔；10 頁以上頁碼補零：-page01 … -page12）
  shrink <太大的圖> [--out <新檔>]  長邊縮到 12000 以內，其餘子命令才讀得了

fit 的做法（原生輸出不是 16:9 或太小時用；補邊超過 35% 才回頭重生）：
  1. 先套 EXIF 方向（和 check 一樣以顯示方向為準）；16-bit 灰階依亮度比例轉成 8-bit，CMYK 等轉成 RGB。
  2. 已是 16:9 且夠大 → 只轉存 PNG。
  3. 不是 16:9 → 以原圖置中，四周用原圖最外圈「看得見的像素」的中位數顏色（紙張底色）補到最小的 16k×9k 畫布；
     原圖邊緣大多是透明的就補透明，不補黑邊。原圖像素一個都不動、不縮放、不裁切。
  4. 小於最小尺寸 → 整張等比 Lanczos 放大（此時已是 16:9，等比＝不變形）。
  5. 寫檔前先判空白（空白就和補邊超過 35% 一樣不寫檔）；寫完再用 check 的同一套判斷（完整解碼、空白、尺寸）驗收輸出檔。
  RGB／灰階 PNG 用色鍵（tRNS）存的透明色先轉成 RGBA，補邊與存檔都保留透明。
邊緣顏色不一致（例如圖案碰到邊）時補邊會看得出接縫：腳本會警告，交付前要看圖確認。

check 先讀尺寸，再完整解碼、套 EXIF 方向，擋空白（單一顏色、幾乎全透明）、截斷損毀檔與動態圖（多格 GIF／APNG／WebP）。
空白的判斷：看得見（alpha ≥ 16）的像素不到 0.05% 算「幾乎全透明」；其餘透明圖分別壓到白底與黑底，兩種都只剩一種顏色才算「單一顏色」。
多格／多頁檔（GIF、APNG、WebP、TIFF）check、fit、orient 一律 FAIL 並印出 split 指令（只拿第一頁會讓後面的頁無聲消失）；手機的 MPO 只取第一張。
超過 Pillow 像素上限（約 1.79 億像素）的圖說「太大」並印出 shrink 指令，不說損毀。
輸出位置已經有檔案時，只取代這支工具自己產生、之後沒有被改過的檔（成品裡有標記和雜湊）；別的檔一律停下，不取代也不移走。
色彩描述檔：RGB 的照原樣帶到成品；CMYK、灰階的照描述檔轉成 sRGB，不把不相符的描述檔留在 RGB 成品裡。
--out 的副檔名要和寫出的格式一致：只收 .png、.jpg、.jpeg，其他先擋；JPEG 存不了透明，透明圖要給 --background。
HEIC／HEIF：有 pillow_heif 就用它；沒有時 macOS 用系統的 sips 轉成暫存 PNG（EXIF 方向保留）；其他平台印提示、結束碼 2。
AVIF 先用 Pillow 自己讀，讀不了才走同一條路。
沒有 Pillow 就無法解碼：check 印 UNVERIFIED，**不會印 PASS**，要改用三 Agent 共用的 python-tools-python 重跑；fit、orient 同樣需要 Pillow。

結束碼：0 PASS、1 FAIL、2 參數或讀檔錯誤（ERROR）、3 UNVERIFIED（沒有 Pillow）、4 TEST-ONLY（用了比預設寬鬆的最小尺寸）。
多個檔案逐檔報告（找不到的檔也只記一筆 ERROR，不中止），結束碼取最嚴重的一個：FAIL > ERROR > UNVERIFIED > TEST-ONLY > PASS。
--min-width／--min-height 調得比預設寬鬆只給測試用：結果行標 TEST-ONLY、不印 PASS；調得更嚴（例如 3840×2160）是正常驗收。
fit 的補邊面積超過 35%、原圖空白或讀不了，就失敗並且不寫出輸出檔（請重生，不要硬補）；
輸出路徑上若有上一輪的舊檔，會移到垃圾桶（沒有 trash 指令時改名成 .rejected），免得 check 對舊檔 PASS。原圖絕不動。
"""
from __future__ import annotations

import argparse
import errno
import hashlib
import io
import math
import os
import shlex
import shutil
import struct
import subprocess
import sys
import tempfile
import unicodedata
import warnings
import zlib
from contextlib import contextmanager
from pathlib import Path

RATIO_W, RATIO_H = 16, 9
MIN_W, MIN_H = 2560, 1440
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MIN_OPAQUE_ALPHA = 16       # alpha 低於這個值幾乎看不見
MIN_VISIBLE_RATIO = 0.0005  # 看得見的像素占比低於 0.05% 視為空白（透明底的稀疏線稿約 0.5%～1%，不能被擋）
MAX_PAD_RATIO = 0.35  # fit 補邊面積占輸出畫布的比例上限
MAX_UPSCALE = 4  # fit 放大超過這個倍數就提醒畫質（不擋）
OUT_FORMATS = {".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG"}
MULTI_FRAME_OK = ("MPO",)  # 手機的多圖 JPEG 只取第一張，不算動態圖；其他格式有多格／多頁（GIF、APNG、WebP、TIFF…）一律拒絕
HEIF_BRANDS = (b"heic", b"heix", b"hevc", b"hevx", b"heim", b"heis", b"hevm", b"hevs", b"mif1", b"msf1", b"avif", b"avis")
HEIF_HINT = ("{kind} 照片讀不了：這個 Python 讀不了這個格式，這台電腦也沒有 macOS 的 sips。"
             "請先在手機或相片 App 把它匯出成 JPEG 或 PNG，再對匯出的檔案重跑")
SHRINK_SIDE = 12000             # shrink 後的長邊；12000×12000 仍在 Pillow 上限內
SHRINK_LIMIT = 1_000_000_000    # 再大就不讀了（解開約要 3 GB 記憶體）
OWN_MARK = b"visual_note_size.py sha256="  # 成品裡的標記：後面接「去掉標記後整個檔」的雜湊
PIXEL_LIMIT_TEXT = "約 1.79 億"  # Pillow 的上限：MAX_IMAGE_PIXELS 的兩倍
BLANK_TRANSPARENT = "幾乎全透明：看得見（alpha ≥ 16）的像素不到 0.05%，等於一張空白"
BLANK_SINGLE = "整張圖是單一顏色（空白或全黑）"
SEVERITY = {0: 0, 4: 1, 3: 2, 2: 3, 1: 4}  # 結束碼 → 嚴重度：FAIL > ERROR > UNVERIFIED > TEST-ONLY > PASS

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


class ImageOpenError(ValueError):
    """讀不了這個格式，訊息已經是給使用者看的處理方式。"""


class MultiFrameError(ImageOpenError):
    """多頁檔或動態圖：不是讀不了，是不能只拿第一頁。結束碼 1（FAIL）。"""


def multi_frame_problem(image, path: Path, also_ok: tuple[str, ...] = ()) -> str | None:
    """多格／多頁就回傳說明與拆頁指令，單張回傳 None。"""
    frames = getattr(image, "n_frames", 1)
    if image.format in MULTI_FRAME_OK + also_ok or frames <= 1:
        return None
    return (f"是動態圖或多頁檔（{image.format}，{frames} 格）：只收單張靜態圖，只拿第一頁會漏掉後面的內容。"
            f"先用下面這行拆成單頁 PNG，再一頁一頁跑：\n  {own_command('split', path)}\n")


def own_command(name: str, path: Path) -> str:
    """印給使用者貼上的指令：同一支腳本的子命令，用現在這個讀得了圖的 Python。"""
    python = "python-tools-python" if shutil.which("python-tools-python") else sys.executable
    return " ".join(shlex.quote(part) for part in (python, str(Path(__file__).resolve()), name, str(path)))


def _is_too_large(error: BaseException) -> bool:
    return type(error).__name__ == "DecompressionBombError"


def too_large_problem(path: Path) -> str:
    return (f"圖太大：超過{PIXEL_LIMIT_TEXT}像素的處理上限，檔案本身不一定有問題。"
            f"先用下面這行縮小（長邊 {SHRINK_SIDE}），再對縮小後的檔重跑：\n  {own_command('shrink', path)}\n")


def _jpeg_size(data: bytes) -> tuple[int, int] | None:
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        length = struct.unpack(">H", data[i + 2:i + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            height, width = struct.unpack(">HH", data[i + 5:i + 9])
            return width, height
        i += 2 + length
    return None


def is_heif(path: Path) -> bool:
    with open(path, "rb") as handle:
        head = handle.read(12)
    return head[4:8] == b"ftyp" and head[8:12] in HEIF_BRANDS


def _is_avif(path: Path) -> bool:
    with open(path, "rb") as handle:
        return handle.read(12)[8:12] in (b"avif", b"avis")


def _register_heif() -> bool:
    """有 pillow_heif 就讓 Pillow 直接讀 HEIC；沒有不安裝，改走 sips。"""
    try:
        import pillow_heif
    except ImportError:
        return False
    pillow_heif.register_heif_opener()
    return True


def _pillow_opens(path: Path) -> bool:
    """這個 Pillow 自己認不認得這個格式（太大不算不認得）。"""
    from PIL import Image
    try:
        with Image.open(path):
            return True
    except Exception as error:
        return _is_too_large(error)


@contextmanager
def open_image(path: Path):
    """用 Pillow 開圖。HEIC／HEIF 沒有 pillow_heif 時，macOS 用系統 sips 轉成暫存 PNG 再開（EXIF 方向會保留）。"""
    from PIL import Image
    warnings.simplefilter("ignore", Image.DecompressionBombWarning)  # 超過上限才擋；接近上限不用多印英文警告
    if is_heif(path) and not _register_heif() and not (_is_avif(path) and _pillow_opens(path)):
        kind = "AVIF" if _is_avif(path) else "HEIC／HEIF"
        sips = shutil.which("sips") if sys.platform == "darwin" else None
        if not sips:
            raise ImageOpenError(HEIF_HINT.format(kind=kind))
        with tempfile.TemporaryDirectory() as tmp:
            png = Path(tmp) / "converted.png"
            done = subprocess.run([sips, "-s", "format", "png", str(path), "--out", str(png)],
                                  capture_output=True, text=True)
            if done.returncode != 0 or not png.is_file():
                raise ImageOpenError(f"{kind} 用 sips 轉 PNG 失敗（結束碼 {done.returncode}）：檔案可能損毀；"
                                     "請在相片 App 匯出成 JPEG 或 PNG 再重跑")
            with Image.open(png) as image:
                yield image
        return
    with Image.open(path) as image:
        yield image


def read_size(path: Path) -> tuple[int, int]:
    """實際像素尺寸（不套 EXIF 旋轉）。PNG、JPEG 讀檔頭，其他格式用 Pillow。"""
    data = path.read_bytes()
    if data.startswith(PNG_SIGNATURE) and data[12:16] == b"IHDR":
        return struct.unpack(">II", data[16:24])
    if data[:2] == b"\xff\xd8":
        size = _jpeg_size(data)
        if size:
            return size
    try:
        import PIL  # noqa: F401
    except ImportError as error:
        raise ValueError("不是 PNG／JPEG，且這個 Python 沒有 Pillow；改用 python-tools-python 執行") from error
    try:
        with open_image(path) as image:
            return image.size
    except Exception as error:
        if _is_too_large(error):
            raise ValueError(too_large_problem(path)) from error
        raise


def blank_reason(image) -> str | None:
    """空白就回傳原因，否則 None。
    - 幾乎全透明：alpha ≥ 16 的像素不到 0.05%（含 alpha 全為 1、只有零星幾個像素看得見）。
    - 單一顏色：不透明圖每個通道最小值＝最大值（16-bit 灰階不先轉 8-bit）；
      透明圖分別壓到白底與黑底，兩種都只剩一種顏色才算（藏在透明像素底下的 RGB 不算內容，白線稿在黑底看得見也不算空白）。"""
    from PIL import Image
    if _is_16bit_gray(image) and "transparency" in image.info:
        image = _keyed_16bit_to_rgba(image)  # Pillow 的 convert("RGBA") 會忽略 16-bit 色鍵
    if has_alpha(image):
        rgba = image.convert("RGBA")
        hist = rgba.getchannel("A").histogram()
        if sum(hist[MIN_OPAQUE_ALPHA:]) < MIN_VISIBLE_RATIO * sum(hist):
            return BLANK_TRANSPARENT
        for backdrop in ((255, 255, 255, 255), (0, 0, 0, 255)):
            flat = Image.alpha_composite(Image.new("RGBA", rgba.size, backdrop), rgba).convert("RGB")
            if not all(lo == hi for lo, hi in flat.getextrema()):
                return None
        return BLANK_SINGLE
    extrema = image.getextrema()
    if extrema and isinstance(extrema[0], tuple):
        single = all(lo == hi for lo, hi in extrema)
    else:
        single = extrema[0] == extrema[1]
    return BLANK_SINGLE if single else None


def decode_check(path: Path) -> tuple[tuple[int, int] | None, list[str]]:
    """完整解碼並套 EXIF 方向：回傳（實際顯示尺寸, 問題）。沒有 Pillow 時回傳 (None, [])（呼叫端要當成未驗證）。"""
    try:
        from PIL import ImageOps
    except ImportError:
        return None, []
    try:
        with open_image(path) as opened:
            problem = multi_frame_problem(opened, path)
            if problem:
                return None, [problem]
            image = ImageOps.exif_transpose(opened)
            image.load()
    except ImageOpenError as error:
        return None, [str(error)]
    except Exception as error:  # 太大，或截斷、損毀、偽造檔頭
        if _is_too_large(error):
            return None, [too_large_problem(path)]
        return None, [f"檔案無法完整解碼（{type(error).__name__}）：截斷或損毀"]
    reason = blank_reason(image)
    return image.size, [reason] if reason else []


def check_size(width: int, height: int, min_w: int = MIN_W, min_h: int = MIN_H) -> list[str]:
    problems = []
    if width * RATIO_H != height * RATIO_W:
        problems.append(f"不是剛好 16:9（{width}×{height}，寬×9={width * RATIO_H}、高×16={height * RATIO_W}）")
    if width < min_w or height < min_h:
        problems.append(f"小於 {min_w}×{min_h}（{width}×{height}）")
    return problems


def is_test_only(min_w: int, min_h: int) -> bool:
    """比預設寬鬆的最小尺寸只給測試用；比預設更嚴仍是正常驗收。"""
    return min_w < MIN_W or min_h < MIN_H


def worse(a: int, b: int) -> int:
    return a if SEVERITY[a] >= SEVERITY[b] else b


def padded_canvas(width: int, height: int) -> tuple[int, int]:
    """能完整裝下原圖的最小 16k×9k 畫布。"""
    k = max(math.ceil(width / RATIO_W), math.ceil(height / RATIO_H))
    return RATIO_W * k, RATIO_H * k


def _is_16bit_gray(image) -> bool:
    return image.mode.startswith("I;16") or image.mode == "I"


def _gray_to_8bit(image):
    """16-bit 灰階依亮度比例縮成 8-bit（直接 convert 會整片變白）。"""
    scale = 1 / 256 if (image.mode.startswith("I;16") or image.getextrema()[1] > 255) else 1
    return image.convert("I").point(lambda v: v * scale).convert("L")


def _keyed_16bit_to_rgba(image):
    """16-bit 灰階的色鍵（tRNS）是 16-bit 值：先比對原始值做出透明遮罩，再把亮度轉 8-bit。
    遮罩用兩個線性 point（v−k 與 k−v 乘 255，轉 L 時夾在 0～255）取較亮者：等於色鍵的像素是 0，其餘 255。"""
    from PIL import ImageChops
    key = image.info["transparency"]
    wide = image.convert("I")
    above = wide.point(lambda v: (v - key) * 255).convert("L")
    below = wide.point(lambda v: (key - v) * 255).convert("L")
    alpha = ImageChops.lighter(above, below)
    rgba = _gray_to_8bit(image).convert("RGBA")
    rgba.putalpha(alpha)
    return rgba


def has_alpha(image) -> bool:
    """有 alpha 通道，或 RGB／L／P 用色鍵（PNG tRNS，info["transparency"]）存了透明色。"""
    return image.mode in ("RGBA", "LA", "La", "RGBa", "PA") or (
        image.mode in ("RGB", "L", "P", "1") and "transparency" in image.info)


def match_fill(image, fill: tuple[int, ...]):
    """補邊色的通道數一定要和畫布一致：透明色配 RGB 圖就把圖轉 RGBA；不透明色配 RGBA 圖就補 alpha 255。"""
    if len(fill) == 4 and image.mode != "RGBA":
        image = image.convert("RGBA")
    elif len(fill) == 3 and image.mode == "RGBA":
        fill = fill + (255,)
    if len(fill) != len(image.getbands()):
        raise ValueError(f"補邊色 {fill} 和畫布模式 {image.mode} 的通道數不一致")
    return image, fill


def to_working_mode(image):
    """fit／orient 存檔前統一成 RGB 或 RGBA：16-bit 灰階依亮度比例縮成 8-bit（直接 convert 會整片變白），
    CMYK、YCbCr 等 PNG 存不了的模式轉 RGB，有透明的轉 RGBA。回傳（新圖, 說明或 None）。"""
    mode = image.mode
    note = None
    if _is_16bit_gray(image) and "transparency" in image.info:
        return _keyed_16bit_to_rgba(image), "16-bit 灰階依亮度比例轉成 8-bit，色鍵透明轉成 alpha 保留"
    if _is_16bit_gray(image):
        image = _gray_to_8bit(image)
        note = "16-bit 灰階依亮度比例轉成 8-bit"
    elif mode == "F":
        image = image.convert("L")
    if has_alpha(image):  # 含 RGB／灰階的色鍵透明：不先轉 RGBA，透明色會在存檔時丟掉、補邊變黑
        return image.convert("RGBA"), note
    if image.mode != "RGB":
        image, by_profile = _to_rgb(image)
        if mode not in ("L", "1", "P", "I", "F") and not mode.startswith("I;16"):
            note = f"{mode} 色彩模式轉成 RGB" + ("（照內嵌的色彩描述檔）" if by_profile else "")
    return image, note


def _to_rgb(image):
    """CMYK、灰階等轉 RGB。帶描述檔的照描述檔轉成 sRGB；描述檔只適用原本的色彩模式，不能留在 RGB 成品裡。
    調色盤圖的描述檔本來就是 RGB 的，保留。回傳（新圖, 有沒有用到描述檔）。"""
    profile = image.info.get("icc_profile")
    if not profile or image.mode == "P":
        return image.convert("RGB"), False
    result = None
    try:
        from PIL import ImageCms
        source = ImageCms.ImageCmsProfile(io.BytesIO(profile))
        result = ImageCms.profileToProfile(image, source, ImageCms.createProfile("sRGB"), outputMode="RGB")
    except Exception:  # 描述檔壞了、和圖不合，或這個 Pillow 沒有色彩管理：照一般方式轉
        pass
    by_profile = result is not None
    if result is None:
        result = image.convert("RGB")
    result.info.pop("icc_profile", None)
    return result, by_profile


def border_color(image, ring: int = 2) -> tuple[tuple[int, ...], float]:
    """最外圈「看得見（alpha ≥ 16）」像素的中位數顏色，以及和它相近（每色差 ≤ 24）的比例。
    邊緣過半是透明的就回傳透明 (0, 0, 0, 0)，比例改成透明像素的比例：透明底的圖補透明，不補成黑邊。"""
    rgba = image.convert("RGBA")
    w, h = rgba.size
    ring = max(1, min(ring, w // 2, h // 2))
    pixels = []
    for box in ((0, 0, w, ring), (0, h - ring, w, h), (0, ring, ring, h - ring), (w - ring, ring, w, h - ring)):
        if box[2] > box[0] and box[3] > box[1]:
            data = rgba.crop(box).tobytes()
            pixels.extend(zip(data[0::4], data[1::4], data[2::4], data[3::4]))
    visible = [p for p in pixels if p[3] >= MIN_OPAQUE_ALPHA]
    if len(visible) * 2 < len(pixels):
        return (0, 0, 0, 0), (len(pixels) - len(visible)) / len(pixels)
    channels = list(zip(*visible))[:3]
    median = tuple(sorted(c)[len(c) // 2] for c in channels)
    close = sum(1 for p in visible if all(abs(p[i] - median[i]) <= 24 for i in range(3)))
    return median, close / len(pixels)


def _require_pillow():
    try:
        from PIL import Image, ImageOps  # noqa: F401
    except ImportError:
        print("ERROR 這個 Python 沒有 Pillow；改用 python-tools-python 執行這支腳本。", file=sys.stderr)
        raise SystemExit(2)
    from PIL import Image, ImageOps
    return Image, ImageOps


def _has_pillow() -> bool:
    try:
        import PIL  # noqa: F401
    except ImportError:
        return False
    return True


def _load_upright(src: Path, ImageOps):
    """開圖並把 EXIF 方向寫進像素。回傳（圖, 檔頭尺寸, EXIF 方向）；讀不了時丟 ImageOpenError。"""
    try:
        with open_image(src) as opened:
            problem = multi_frame_problem(opened, src, also_ok=("PSD",))  # PSD 的「格」是圖層，開出來已是合併後的整張
            if problem:
                raise MultiFrameError(f"{src.name} {problem}")
            raw_size = opened.size
            orientation = opened.getexif().get(0x0112, 1)
            image = ImageOps.exif_transpose(opened)
            image.load()
    except ImageOpenError:
        raise
    except Exception as error:
        if _is_too_large(error):
            raise ImageOpenError(f"{src.name} {too_large_problem(src)}") from error
        if isinstance(error, PermissionError):
            raise ImageOpenError(f"沒有讀取 {src} 的權限") from error
        raise ImageOpenError(f"讀不出 {src.name}（{type(error).__name__}）：不是支援的圖片格式，或檔案截斷、損毀") from error
    return image, raw_size, orientation


def cmd_check(args) -> int:
    worst = 0
    test_only = is_test_only(args.min_width, args.min_height)
    if test_only:
        print(f"注意：最小尺寸被調寬鬆成 {args.min_width}×{args.min_height}（預設 {MIN_W}×{MIN_H}）；這只給測試用，"
              "不是交付驗收，通過的行會標 TEST-ONLY、結束碼 4")
    elif (args.min_width, args.min_height) != (MIN_W, MIN_H):
        print(f"注意：用了比預設更嚴的最小尺寸 {args.min_width}×{args.min_height}（預設 {MIN_W}×{MIN_H}）")
    for path in args.images:
        problem = path_problem(path)
        if problem:
            print(f"ERROR {problem}")
            worst = worse(worst, 2)
            continue
        if not path.is_file():
            print(f"ERROR {path}: 找不到圖檔")
            worst = worse(worst, 2)
            continue
        try:
            width, height = read_size(path)
        except (OSError, ValueError) as error:
            print(f"ERROR {path}: {error}")
            worst = worse(worst, 2)
            continue
        shown, decode_problems = decode_check(path)
        if shown is None and not decode_problems and not _has_pillow():
            problems = check_size(width, height, args.min_width, args.min_height)
            if problems:
                print(f"FAIL {path.name} {width}×{height}：" + "；".join(problems))
                worst = worse(worst, 1)
            else:
                print(f"UNVERIFIED {path.name} {width}×{height}：檔頭尺寸符合，但這個 Python 沒有 Pillow，無法解碼確認是完整的圖，"
                      "不能算 PASS；改用 python-tools-python 重跑 check")
                worst = worse(worst, 3)
            continue
        if shown is not None and shown != (width, height):
            print(f"注意：{path.name} 帶 EXIF 方向，顯示尺寸 {shown[0]}×{shown[1]}（檔頭 {width}×{height}），以顯示尺寸驗收")
            width, height = shown
        problems = check_size(width, height, args.min_width, args.min_height) + decode_problems
        if problems:
            print(f"FAIL {path.name} {width}×{height}：" + "；".join(problems))
            worst = worse(worst, 1)
        elif test_only:
            print(f"TEST-ONLY {path.name} {width}×{height}：用了比預設寬鬆的最小尺寸，不是交付驗收，不能當 PASS")
            worst = worse(worst, 4)
        else:
            print(f"PASS {path.name} {width}×{height}（16:9，≥ {args.min_width}×{args.min_height}，已完整解碼）")
    return worst


def _case_insensitive_at(path: Path) -> bool:
    """這個檔所在的檔案系統是否不分大小寫（macOS APFS、Windows NTFS 預設如此）：把檔名大小寫對調後還指到同一個檔就是。"""
    flipped = path.with_name(path.name.swapcase())
    if flipped.name == path.name:
        return False
    try:
        return flipped.exists() and os.path.samefile(flipped, path)
    except OSError:
        return False


def _unicode_insensitive_at(path: Path) -> bool:
    """檔案系統是否不分 Unicode 正規化（macOS APFS 如此）：檔名換成另一種寫法（NFC／NFD）後還指到同一個檔就是。"""
    nfd = unicodedata.normalize("NFD", path.name)
    other = nfd if nfd != path.name else unicodedata.normalize("NFC", path.name)
    if other == path.name:
        return False
    try:
        flipped = path.with_name(other)
        return flipped.exists() and os.path.samefile(flipped, path)
    except OSError:
        return False


def path_problem(path: Path) -> str | None:
    """路徑本身壞掉（symlink 迴圈、權限）就回傳說明；不存在不算，由呼叫端決定。
    Python 3.12 的 resolve() 遇到迴圈丟 RuntimeError、新版丟 OSError，這裡先用 os.stat 一次問清楚。"""
    try:
        os.stat(path)
    except (FileNotFoundError, NotADirectoryError):
        return None
    except OSError as error:
        if error.errno == errno.ELOOP:
            return f"{path} 是 symlink 迴圈（連結互相指來指去），找不到真正的檔案；請改用實際的檔名"
        return f"{path} 讀不了（{error.strerror or type(error).__name__}）"
    except (RuntimeError, ValueError) as error:
        return f"{path} 的路徑解析失敗（{type(error).__name__}）"
    return None


def same_file(out: Path, src: Path) -> bool:
    """輸出其實就是原圖嗎？resolve 後相同（含 symlink）、輸出已存在且是同一個檔（含硬連結、只差大小寫或 Unicode 寫法），
    或在不分大小寫／不分 Unicode 正規化的檔案系統上，換成同一種寫法後路徑相同，都算。
    判斷不了（權限錯誤、symlink 迴圈等）也當成相同，寧可拒絕。"""
    try:
        a, b = out.resolve(), src.resolve()
        if a == b:
            return True
        if out.exists() and os.path.samefile(out, src):
            return True
        fold_case, fold_unicode = _case_insensitive_at(b), _unicode_insensitive_at(b)
        if not (fold_case or fold_unicode):
            return False

        def norm(p: Path) -> str:
            s = unicodedata.normalize("NFC", str(p)) if fold_unicode else str(p)
            return s.casefold() if fold_case else s
        return norm(a) == norm(b)
    except (OSError, RuntimeError, ValueError):
        return True


def _trash_command() -> list[str] | None:
    """系統的 trash 指令（macOS 內建 /usr/bin/trash；Linux 的 trash-cli 同名）；沒有就回傳 None。測試會換掉這個函式。"""
    found = shutil.which("trash")
    return [found] if found else None


def _jpeg_comment_at(data: bytes) -> int:
    """JPEG 放註解段的位置：開頭的 APP 段之後。"""
    at = 2
    while at + 4 <= len(data) and data[at] == 0xFF and 0xE0 <= data[at + 1] <= 0xEF:
        at += 2 + struct.unpack(">H", data[at + 2:at + 4])[0]
    return at


def _mark_span(data: bytes) -> tuple[int, int, bytes] | None:
    """檔案裡的標記：（起點, 終點, 記下的雜湊）；沒有就回傳 None。"""
    if data.startswith(PNG_SIGNATURE):
        at, head, tail = 33, 8 + len(b"Software\0"), 4   # IHDR 固定在前 33 個位元組；長度＋類型＋關鍵字、CRC
        is_mark = data[at + 4:at + head] == b"tEXtSoftware\0"
        length = struct.unpack(">I", data[at:at + 4])[0] + 12 if is_mark else 0
    elif data[:2] == b"\xff\xd8":
        at, head, tail = _jpeg_comment_at(data), 4, 0
        is_mark = data[at:at + 2] == b"\xff\xfe"
        length = struct.unpack(">H", data[at + 2:at + 4])[0] + 2 if is_mark else 0
    else:
        return None
    text = data[at + head:at + length - tail]
    return (at, at + length, text[len(OWN_MARK):]) if is_mark and text.startswith(OWN_MARK) else None


def strip_mark(data: bytes) -> bytes:
    span = _mark_span(data)
    return data[:span[0]] + data[span[1]:] if span else data


def add_mark(data: bytes) -> bytes:
    data = strip_mark(data)
    text = OWN_MARK + hashlib.sha256(data).hexdigest().encode()
    if data.startswith(PNG_SIGNATURE):
        body = b"tEXtSoftware\0" + text
        return data[:33] + struct.pack(">I", len(body) - 4) + body + struct.pack(">I", zlib.crc32(body)) + data[33:]
    at = _jpeg_comment_at(data)
    return data[:at] + b"\xff\xfe" + struct.pack(">H", len(text) + 2) + text + data[at:]


def is_own_output(path: Path) -> bool:
    """這支工具產生、之後沒有被改過的檔：標記裡的雜湊和內容對得上。讀不了就當成不是。"""
    try:
        data = path.read_bytes()
    except OSError:
        return False
    span = _mark_span(data)
    return span is not None and hashlib.sha256(strip_mark(data)).hexdigest().encode() == span[2]


def is_foreign(out: Path) -> bool:
    """那裡已經有檔案，而且不是這支工具產生的（或產生後改過）。"""
    return out.exists() and not is_own_output(out)


def output_problem(out: Path, src: Path) -> str | None:
    """輸出位置能不能寫：是資料夾、沒有權限、已經有不是自己產生的檔，都先擋下，什麼都不動。"""
    if out.is_dir():
        return f"{out} 是資料夾：--out 要給檔名，例如 {out / (src.stem + '-out.png')}"
    if is_foreign(out):
        return (f"{out} 已經有別的檔，不是這支工具產生的，或產生後改過：不會取代也不會移走它，請換一個檔名"
                "（舊版工具產生的成品沒有標記，也會停在這裡：確定不要了就先移到垃圾桶）")
    folder = out.parent
    while not folder.exists() and folder != folder.parent:
        folder = folder.parent
    if not folder.is_dir():
        return f"{folder} 不是資料夾，沒辦法在裡面建立 {out.name}"
    if not os.access(folder, os.W_OK | os.X_OK):
        return f"沒有寫入 {folder} 的權限：換一個資料夾，或改成寫得進去的位置"
    return None


class OutputError(Exception):
    """寫檔失敗，訊息已經是給使用者看的。"""


def write_bytes(data: bytes, out: Path) -> None:
    """先寫到旁邊的暫存檔再換過去：寫到一半失敗時，原本的檔還在。"""
    target = Path(os.path.realpath(out))
    temp = target.with_name(f".{target.name}.{os.getpid()}.tmp")
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        temp.write_bytes(add_mark(data))
        if is_foreign(target):  # 開頭查過；算圖途中才出現的檔也不能蓋掉
            temp.unlink()
            raise OutputError(f"{out} 在處理途中出現了別的檔，不會取代它：請換一個檔名重跑；沒有寫出檔案")
        os.replace(temp, target)
    except OSError as error:
        temp.unlink(missing_ok=True)
        raise OutputError(f"寫不進 {out}（{error.strerror or type(error).__name__}）；沒有寫出檔案") from error


def free_path(path: Path) -> Path:
    """還沒有人用的檔名：已經有就在後面加 -2、-3…"""
    n, candidate = 2, path
    while candidate.exists() or candidate.is_symlink():
        candidate = path.with_name(f"{path.stem}-{n}{path.suffix}")
        n += 1
    return candidate


def discard_stale_output(out: Path, src: Path) -> str:
    """fit 失敗時，輸出路徑上若有上一輪留下的舊檔就移走，否則之後 check 會對舊檔 PASS。只動這支工具自己產生的檔。
    先用 trash 移到垃圾桶；沒有 trash 或失敗時改名成 <檔名>.rejected。絕不動原圖。回傳要印給使用者的說明。"""
    if not out.exists() and not out.is_symlink():
        return "沒有寫出任何輸出檔。"
    if same_file(out, src) or not out.is_file() or not is_own_output(out):
        return f"沒有寫出新的輸出檔；注意：{out} 原本就存在而且沒動，不要拿它交付。"
    command = _trash_command()
    if command:
        done = subprocess.run([*command, str(out)], capture_output=True, text=True)
        if done.returncode == 0 and not out.exists():
            return f"沒有寫出新的輸出檔；輸出路徑上一輪的舊檔 {out.name} 已移到垃圾桶，免得 check 誤把它當成這次的成品。"
    rejected = out.with_name(out.name + ".rejected")
    n = 2
    while rejected.exists():
        rejected = out.with_name(f"{out.name}.rejected-{n}")
        n += 1
    try:
        out.rename(rejected)
    except OSError as error:
        return (f"沒有寫出新的輸出檔；注意：輸出路徑上一輪的舊檔 {out} 移不走（{type(error).__name__}），"
                "check 可能會對它 PASS，不要拿它交付，請手動移到垃圾桶。")
    return f"沒有寫出新的輸出檔；輸出路徑上一輪的舊檔已改名成 {rejected.name}（沒有 trash 指令），免得 check 誤把它當成這次的成品。"


def hex_color(code: str) -> tuple[int, int, int]:
    code = code.lstrip("#")
    return int(code[0:2], 16), int(code[2:4], 16), int(code[4:6], 16)


def save_as(image, out: Path, profile: bytes | None = None) -> None:
    """照副檔名存檔，格式和副檔名一定一致（副檔名在 main 先檢查過）。profile：來源的 RGB 色彩描述檔。"""
    buffer = io.BytesIO()
    extra = {"icc_profile": profile}
    if OUT_FORMATS[out.suffix.lower()] == "JPEG":
        image.convert("RGB").save(buffer, "JPEG", quality=95, subsampling=0, **extra)
    else:
        image.save(buffer, "PNG", **extra)
    write_bytes(buffer.getvalue(), out)


def _has_transparency(image) -> bool:
    return image.mode == "RGBA" and image.getchannel("A").getextrema()[0] < 255


def cmd_fit(args) -> int:
    Image, ImageOps = _require_pillow()
    src, out = args.image, args.out
    if same_file(out, src):
        print(f"ERROR 輸出 {out} 就是原圖（同一路徑、symlink、硬連結、大小寫或 Unicode 寫法（NFC／NFD）不同的同一檔）：不能覆寫原圖，請另存新檔名；沒有做任何事。", file=sys.stderr)
        return 2
    if args.min_width * RATIO_H != args.min_height * RATIO_W:
        print(f"ERROR fit 的 --min-width／--min-height 必須是 16:9（收到 {args.min_width}×{args.min_height}），否則會拉伸；沒有做任何事。", file=sys.stderr)
        return 2
    try:
        image, raw_size, orientation = _load_upright(src, ImageOps)
    except MultiFrameError as error:
        print(f"FAIL {error}{discard_stale_output(out, src)}")
        return 1
    except ImageOpenError as error:
        print(f"ERROR {error}；{discard_stale_output(out, src)}", file=sys.stderr)
        return 2
    steps = []
    if orientation != 1:
        steps.append(f"已套 EXIF 方向 {orientation}：檔頭 {raw_size[0]}×{raw_size[1]} → 顯示 {image.size[0]}×{image.size[1]}，以顯示方向補邊")
    image, note = to_working_mode(image)
    profile = image.info.get("icc_profile")
    if note:
        steps.append(note)
    width, height = image.size
    if width * RATIO_H != height * RATIO_W:
        canvas_w, canvas_h = padded_canvas(width, height)
        pad_ratio = 1 - (width * height) / (canvas_w * canvas_h)
        if pad_ratio > MAX_PAD_RATIO:
            print(f"FAIL {src.name} {width}×{height}：補邊面積會占 {pad_ratio:.0%}，超過 {MAX_PAD_RATIO:.0%}：原圖比例差太多，"
                  "硬補會留大片空白；請依 SKILL.md 重生成 16:9，不要硬補。" + discard_stale_output(out, src))
            return 1
        if args.background == "auto":
            color, uniform = border_color(image)
            if len(color) == 4:
                steps.append(f"原圖邊緣 {uniform:.0%} 是透明的：補邊也用透明，成品維持透明背景（不補黑邊）；"
                             "有些檢視器把透明顯示成黑色或棋盤格，交付前要看圖，要白底就加 --background #ffffff")
            else:
                steps.append(f"補邊色＝原圖最外圈看得見像素的中位數 #{color[0]:02x}{color[1]:02x}{color[2]:02x}（{uniform:.0%} 的邊緣像素和它相近）")
            if uniform < 0.8:
                steps.append("警告：邊緣顏色不一致，補邊可能看得出接縫；交付前要看圖，必要時回頭重生")
        else:
            color = hex_color(args.background)
            steps.append(f"補邊色＝指定的 #{args.background.lstrip('#')}")
        image, fill = match_fill(image, color)
        canvas = Image.new(image.mode, (canvas_w, canvas_h), fill)
        left, top = (canvas_w - width) // 2, (canvas_h - height) // 2
        canvas.paste(image, (left, top))
        steps.append(f"補成 16:9：{width}×{height} 置中放在 {canvas_w}×{canvas_h}（左右各約 {left}px、上下各約 {top}px），原圖不縮放、不裁切")
        image, width, height = canvas, canvas_w, canvas_h
    if width < args.min_width or height < args.min_height:
        image = image.resize((args.min_width, args.min_height), Image.LANCZOS)
        steps.append(f"等比 Lanczos 放大：{width}×{height} → {args.min_width}×{args.min_height}")
        if args.min_width / width > MAX_UPSCALE:
            steps.append(f"提醒：放大了 {args.min_width / width:.1f} 倍（超過 {MAX_UPSCALE} 倍），線條和字會糊；"
                         "交付前放大看字清不清楚，能重生或重拍就用較大的原圖")
    if OUT_FORMATS[out.suffix.lower()] == "JPEG" and _has_transparency(image):
        if args.background == "auto":
            print(f"ERROR JPEG 存不了透明背景：要 JPEG 就加 --background '#ffffff' 指定底色，要保留透明就把 --out 改成 .png；沒有做任何事。", file=sys.stderr)
            return 2
        image = Image.alpha_composite(Image.new("RGBA", image.size, hex_color(args.background) + (255,)), image)
        steps.append(f"JPEG 沒有透明：壓到指定的底色 {args.background}")
    reason = blank_reason(image)  # 和補邊超過 35% 一樣：寫檔前就擋下，不留一張會被 check 判 FAIL 的成品
    if reason:
        for step in steps:
            print(step)
        print(f"FAIL {src.name}：{reason}；請重生或換來源圖。" + discard_stale_output(out, src))
        return 1
    original = src.read_bytes()
    out_format = OUT_FORMATS[out.suffix.lower()]
    if not steps and original.startswith(PNG_SIGNATURE) and out_format == "PNG":  # 看內容不看副檔名：副檔名寫 .png 的 JPEG 不能照抄
        write_bytes(original, out)
        steps.append("原圖已是 16:9 且夠大，直接另存")
    else:
        if not steps:
            steps.append(f"原圖已是 16:9 且夠大，轉存成 {out_format}")
        save_as(image, out, profile)
    for step in steps:
        print(step)
    # 和 check 同一套判斷：完整解碼、空白、尺寸
    shown, problems = decode_check(out)
    final_w, final_h = shown if shown else read_size(out)
    problems = check_size(final_w, final_h, args.min_width, args.min_height) + problems
    if problems:
        print(f"FAIL {out.name} {final_w}×{final_h}：" + "；".join(problems))
        return 1
    if is_test_only(args.min_width, args.min_height):
        print(f"TEST-ONLY {out.name} {final_w}×{final_h}：用了比預設寬鬆的最小尺寸，不是交付驗收，不能當 PASS")
        return 4
    print(f"PASS {out.name} {final_w}×{final_h}（16:9，≥ {args.min_width}×{args.min_height}，已完整解碼）")
    return 0


def cmd_orient(args) -> int:
    Image, ImageOps = _require_pillow()
    src, out = args.image, args.out
    if same_file(out, src):
        print(f"ERROR 輸出 {out} 就是原稿（同一路徑、symlink、硬連結、大小寫或 Unicode 寫法（NFC／NFD）不同的同一檔）：不能覆寫原稿，請另存工作複本；沒有做任何事。", file=sys.stderr)
        return 2
    try:
        image, raw_size, exif_orientation = _load_upright(src, ImageOps)
    except MultiFrameError as error:
        print(f"FAIL {error}沒有寫出工作複本。")
        return 1
    except ImageOpenError as error:
        print(f"ERROR {error}", file=sys.stderr)
        return 2
    turns = {0: None, 90: Image.Transpose.ROTATE_270, 180: Image.Transpose.ROTATE_180, 270: Image.Transpose.ROTATE_90}
    if turns[args.clockwise] is not None:
        image = image.transpose(turns[args.clockwise])
    image, note = to_working_mode(image)
    if OUT_FORMATS[out.suffix.lower()] == "JPEG" and _has_transparency(image):
        print("ERROR JPEG 存不了透明背景：工作複本的 --out 請改成 .png；沒有做任何事。", file=sys.stderr)
        return 2
    save_as(image, out, image.info.get("icc_profile"))
    print(f"原始像素 {raw_size[0]}×{raw_size[1]}，EXIF 方向 {exif_orientation}；已寫進像素並順時針轉 {args.clockwise}°")
    if note:
        print(f"{note}（存得下、生圖工具讀得了）")
    print(f"工作複本 {out.name}：{image.size[0]}×{image.size[1]}（不帶 EXIF 方向）")
    reason = blank_reason(image)
    if reason == BLANK_TRANSPARENT:
        print("警告：工作複本幾乎全透明（看得見的像素不到 0.05%），不能拿來轉寫。打開原稿確認："
              "原稿本來就是透明底的淡線稿就先壓到白底或改拍照片；原稿看得清楚就是轉檔出錯，換工具重做")
        return 1
    if reason == BLANK_SINGLE:
        print("警告：工作複本是單一顏色（空白或全黑），不能拿來轉寫；換工具重做")
        return 1
    print("下一步：打開工作複本確認文字是正的，再開始轉寫")
    return 0


def cmd_split(args) -> int:
    """多頁檔拆成一頁一個 PNG。每頁先套 EXIF 方向，再照 fit／orient 同一套規則轉色彩（16-bit 不會變全白）。"""
    _, ImageOps = _require_pillow()
    src = args.image
    try:
        with open_image(src) as opened:
            frames = getattr(opened, "n_frames", 1)
            if frames <= 1:
                print(f"{src.name} 只有一頁，不用拆；直接跑 orient 或 fit。")
                return 0
            folder = args.out_dir or src.parent
            blocker = next((part for part in (folder, *folder.parents) if part.exists()), folder)
            if blocker.exists() and not blocker.is_dir():
                print(f"ERROR --out-dir {folder} 放不了檔案：{blocker} 是檔案，不是資料夾；請換一個位置；沒有做任何事。", file=sys.stderr)
                return 2
            for i in range(1, frames + 1):  # 先把每一頁都讀過，才不會寫了一半才發現後面壞掉
                try:
                    opened.seek(i - 1)
                    opened.load()
                except Exception as error:
                    if _is_too_large(error):
                        raise
                    print(f"ERROR {src.name} 第 {i} 頁讀不出來（共 {frames} 頁，{type(error).__name__}）：檔案可能截斷、損毀，"
                          "請重新掃描或重新匯出；一頁都沒有寫出。", file=sys.stderr)
                    return 2
            n, stem = 2, f"{src.stem}-page"
            digits = len(str(frames))  # 頁碼補零到總頁數的位數，照檔名排序才等於頁序；9 頁以下不變
            names = [f"{i:0{digits}d}.png" for i in range(1, frames + 1)]
            try:
                there = [entry.name.lower() for entry in folder.iterdir()]
            except OSError:  # 資料夾還不存在：沒有舊檔
                there = []

            def taken(prefix: str) -> bool:
                """這組名字有沒有人用過：不管頁碼補了幾個零。先拆過 9 頁版（page1…9）再拆 12 頁版（page01…12），
                兩組混在同一個資料夾會分不出哪幾頁是同一份。"""
                low = prefix.lower()
                return (any(name.startswith(low) and name.endswith(".png") and name[len(low):-4].isdigit() for name in there)
                        or any((folder / f"{prefix}{name}").exists() for name in names))
            while taken(stem):
                stem, n = f"{src.stem}-{n}-page", n + 1
            for i, name in enumerate(names, 1):
                opened.seek(i - 1)
                page, _ = to_working_mode(ImageOps.exif_transpose(opened.copy()))
                save_as(page, folder / f"{stem}{name}", page.info.get("icc_profile"))
                print(f"第 {i} 頁 → {folder / f'{stem}{name}'}（{page.size[0]}×{page.size[1]}）")
    except (ImageOpenError, OutputError) as error:
        print(f"ERROR {error}", file=sys.stderr)
        return 2
    except Exception as error:
        print(f"ERROR 拆不了 {src.name}（{type(error).__name__}）：檔案可能截斷、損毀" if not _is_too_large(error)
              else f"ERROR {src.name} 每一頁都太大，請先用看圖軟體另存較小的尺寸", file=sys.stderr)
        return 2
    print(f"共 {frames} 頁，原檔沒動。下一步：一頁一頁跑 orient。")
    return 0


def cmd_shrink(args) -> int:
    """太大的圖縮到長邊 SHRINK_SIDE：只在這裡放寬 Pillow 的像素上限。"""
    Image, ImageOps = _require_pillow()
    src = args.image
    before = Image.MAX_IMAGE_PIXELS
    Image.MAX_IMAGE_PIXELS = None
    try:
        with open_image(src) as opened:
            problem = multi_frame_problem(opened, src, also_ok=("PSD",))
            if problem:
                print(f"FAIL {src.name} {problem}沒有寫出任何檔。")
                return 1
            if opened.size[0] * opened.size[1] > SHRINK_LIMIT:
                print(f"ERROR {src.name} {opened.size[0]}×{opened.size[1]} 超過 10 億像素，請用看圖軟體另存較小的尺寸", file=sys.stderr)
                return 2
            size = opened.size
            opened.draft(None, (SHRINK_SIDE, SHRINK_SIDE))  # JPEG 可以直接讀成一半大小，省記憶體；其他格式沒作用
            image, _ = to_working_mode(ImageOps.exif_transpose(opened))
            profile = image.info.get("icc_profile")
            image.thumbnail((SHRINK_SIDE, SHRINK_SIDE), Image.LANCZOS)
        if args.out and OUT_FORMATS[args.out.suffix.lower()] == "JPEG" and _has_transparency(image):
            print("ERROR JPEG 存不了透明背景，硬存會變黑：把 --out 改成 .png，或不給 --out（會自動存成 PNG）；沒有做任何事。", file=sys.stderr)
            return 2
        out = args.out or free_path(src.with_name(f"{src.stem}-small{'.png' if _has_transparency(image) else '.jpg'}"))
        save_as(image, out, profile)
    except (ImageOpenError, OutputError) as error:
        print(f"ERROR {error}", file=sys.stderr)
        return 2
    except Exception as error:
        print(f"ERROR 讀不出 {src.name}（{type(error).__name__}）：不是支援的圖片格式，或檔案截斷、損毀", file=sys.stderr)
        return 2
    finally:
        Image.MAX_IMAGE_PIXELS = before
    print(f"{size[0]}×{size[1]} → {image.size[0]}×{image.size[1]}：{out}（原檔沒動）")
    return 0


class _Parser(argparse.ArgumentParser):
    """參數錯誤也印一行 ERROR、結束碼 2，和 SKILL.md 的結束碼表一致（子命令沿用同一個類別）。"""

    def error(self, message):
        print(f"ERROR {self.prog}：{message}（加 -h 看用法）", file=sys.stderr)
        raise SystemExit(2)


def build_parser() -> argparse.ArgumentParser:
    parser = _Parser(description="visual-note-generator：16:9 與最小尺寸驗收、補邊放大、方向校正")
    sub = parser.add_subparsers(dest="cmd", required=True)
    check = sub.add_parser("check", help="驗收：剛好 16:9 且至少 2560×1440")
    check.add_argument("images", nargs="+", type=Path)
    fit = sub.add_parser("fit", help="補成 16:9 再等比放大，不拉伸、不裁切")
    fit.add_argument("image", type=Path)
    fit.add_argument("--out", type=Path, required=True)
    fit.add_argument("--background", default="auto", help="補邊顏色：auto（原圖最外圈看得見像素的中位數；透明邊就補透明）或 #RRGGBB")
    orient = sub.add_parser("orient", help="方向校正：EXIF 寫進像素後順時針旋轉")
    orient.add_argument("image", type=Path)
    orient.add_argument("--out", type=Path, required=True)
    orient.add_argument("--clockwise", type=int, choices=(0, 90, 180, 270), default=0)
    split = sub.add_parser("split", help="多頁 TIFF、動態圖拆成一頁一個 PNG，不蓋既有的檔")
    split.add_argument("image", type=Path)
    split.add_argument("--out-dir", type=Path, help="放到哪個資料夾；預設在原檔旁邊")
    shrink = sub.add_parser("shrink", help=f"太大的圖縮到長邊 {SHRINK_SIDE} 以內")
    shrink.add_argument("image", type=Path)
    shrink.add_argument("--out", type=Path, help="預設是原檔旁邊的 <檔名>-small，避開既有的檔")
    for p in (check, fit):
        p.add_argument("--min-width", type=int, default=MIN_W, help="比預設寬鬆只給測試用（TEST-ONLY）；更嚴可以")
        p.add_argument("--min-height", type=int, default=MIN_H, help="比預設寬鬆只給測試用（TEST-ONLY）；更嚴可以")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.cmd == "fit" and args.background != "auto":
        code = args.background.lstrip("#")
        if len(code) != 6 or any(c not in "0123456789abcdefABCDEF" for c in code):
            print("ERROR --background 要是 auto 或 #RRGGBB", file=sys.stderr)
            return 2
    for path in ([args.image] if hasattr(args, "image") else []):  # check 逐檔回報找不到的檔，不在這裡中止
        problem = path_problem(path) or (None if path.is_file() else f"找不到圖檔：{path}")
        if problem:
            print(f"ERROR {problem}", file=sys.stderr)
            return 2
    if getattr(args, "out", None) is not None:
        problem = path_problem(args.out)
        if problem:
            print(f"ERROR 輸出路徑 {problem}；沒有做任何事。", file=sys.stderr)
            return 2
        if args.out.suffix.lower() not in OUT_FORMATS:
            print(f"ERROR --out 的副檔名只能是 {'、'.join(OUT_FORMATS)}（收到 {args.out.name}）：要其他格式請先存 .png 再另外轉檔；沒有做任何事。", file=sys.stderr)
            return 2
        if not same_file(args.out, args.image):  # fit、orient 對「輸出就是原圖」各有自己的說明
            problem = output_problem(args.out, args.image)
        elif args.cmd == "shrink":
            problem = f"輸出 {args.out} 就是原圖：不能覆寫原圖，請另存新檔名"
        if problem:
            print(f"ERROR {problem}；沒有做任何事。", file=sys.stderr)
            return 2
    commands = {"check": cmd_check, "fit": cmd_fit, "orient": cmd_orient, "split": cmd_split, "shrink": cmd_shrink}
    try:
        return commands[args.cmd](args)
    except OutputError as error:
        print(f"ERROR {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_SCRIPTS_VISUAL_NOTE_SIZE_PY_0C064BA601

# visual-note-generator/tests/test_visual_note_size.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-note-generator/tests/test_visual_note_size.py")"
cat > "{{SYNC_ROOT}}/skills/visual-note-generator/tests/test_visual_note_size.py" <<'AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_TESTS_TEST_VISUAL_NOTE_SIZE_PY_BD08CE549F'
"""visual_note_size.py 測試：16:9＋最小尺寸驗收、補邊放大不拉伸不裁切、方向校正。

執行（在 visual-note-generator 資料夾裡）：python3 -m unittest discover -s tests
沒有 Pillow 時，需要 Pillow 的測試會略過；其餘照跑（包含「沒有 Pillow 絕不印 PASS」）。
要跑完整測試就改用 python-tools-python。
"""
from __future__ import annotations

import io
import os
import shlex
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

SKILL = Path(__file__).resolve().parents[1]
SCRIPT = SKILL / "scripts" / "visual_note_size.py"
sys.path.insert(0, str(SKILL / "scripts"))

import visual_note_size as vns  # noqa: E402

try:
    from PIL import Image, ImageDraw
except ImportError:  # pragma: no cover
    Image = ImageDraw = None

needs_pil = unittest.skipIf(Image is None, "這個 Python 沒有 Pillow（改用 python-tools-python）")
HAS_SIPS = sys.platform == "darwin" and shutil.which("sips") is not None


def _chunk(tag: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))


def png_header(path: Path, width: int, height: int) -> None:
    """只有檔頭的假 PNG：檔頭尺寸對，但解碼會失敗。"""
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    path.write_bytes(vns.PNG_SIGNATURE + _chunk(b"IHDR", ihdr))


def real_png(path: Path, width: int, height: int) -> None:
    """有內容的真 PNG（左半白、右半灰），不靠 Pillow 寫出，沒有 Pillow 的環境也能用。"""
    row = b"\x00" + bytes([255]) * (width // 2) + bytes([100]) * (width - width // 2)
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)
    path.write_bytes(vns.PNG_SIGNATURE + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", zlib.compress(row * height, 1))
                     + _chunk(b"IEND", b""))


def run(*argv: str) -> tuple[int, str]:
    """直接走 main()（和命令列同一條路），stdout 與 stderr 一起收。"""
    buffer = io.StringIO()
    with redirect_stdout(buffer), redirect_stderr(buffer):
        code = vns.main(list(argv))
    return code, buffer.getvalue()


def cli(*argv: str) -> tuple[int, str]:
    """真的開一個 Python 跑腳本，確認實際使用路徑。"""
    done = subprocess.run([sys.executable, str(SCRIPT), *argv], capture_output=True, text=True, encoding="utf-8")
    return done.returncode, done.stdout + done.stderr


class _Tmp(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)


def _block_pillow(test: unittest.TestCase) -> None:
    """讓 import PIL 丟 ImportError，結束時還原。"""
    saved = {k: v for k, v in sys.modules.items() if k == "PIL" or k.startswith("PIL.")}
    for k in saved:
        del sys.modules[k]
    sys.modules["PIL"] = None

    def restore():
        sys.modules.pop("PIL", None)
        sys.modules.update(saved)
    test.addCleanup(restore)


class CheckTests(_Tmp):
    @needs_pil
    def test_exact_16_9_and_minimum_size(self):
        cases = {(2560, 1440): 0, (3840, 2160): 0, (1024, 576): 1, (1536, 1024): 1, (1344, 768): 1, (2561, 1440): 1}
        for (w, h), expected in cases.items():
            path = self.tmp / f"{w}x{h}.png"
            real_png(path, w, h)
            code, out = run("check", str(path))
            self.assertEqual(code, expected, out)
        self.assertIn("小於 2560×1440", run("check", str(self.tmp / "1024x576.png"))[1])
        self.assertIn("不是剛好 16:9", run("check", str(self.tmp / "1344x768.png"))[1])

    @needs_pil
    def test_truncated_fake_header_and_blank_images_fail(self):
        fake = self.tmp / "fake.png"
        png_header(fake, 2560, 1440)
        code, out = run("check", str(fake))
        self.assertEqual(code, 1, out)
        self.assertIn("無法完整解碼", out)
        good = self.tmp / "good.png"
        real_png(good, 2560, 1440)
        cut = self.tmp / "cut.png"
        cut.write_bytes(good.read_bytes()[:3000])
        self.assertEqual(run("check", str(cut))[0], 1)
        blank = self.tmp / "blank.png"
        Image.new("RGB", (2560, 1440), (0, 0, 0)).save(blank)
        code, out = run("check", str(blank))
        self.assertEqual(code, 1, out)
        self.assertIn("單一顏色", out)

    @needs_pil
    def test_16bit_gray_and_alpha_are_not_misjudged_as_single_color(self):
        gray = Image.new("I;16", (2560, 1440), 1000)
        gray.paste(60000, (0, 0, 1280, 1440))
        p16 = self.tmp / "g16.png"
        gray.save(p16)
        self.assertEqual(run("check", str(p16))[0], 0)
        rgba = Image.new("RGBA", (2560, 1440), (10, 20, 30, 255))
        rgba.putpixel((5, 5), (10, 20, 30, 0))
        pa = self.tmp / "alpha.png"
        rgba.save(pa)
        self.assertEqual(run("check", str(pa))[0], 0)
        flat = self.tmp / "flat16.png"
        Image.new("I;16", (2560, 1440), 40000).save(flat)
        self.assertEqual(run("check", str(flat))[0], 1)

    @needs_pil
    def test_exif_orientation_is_applied_before_checking(self):
        path = self.tmp / "rot.jpg"
        image = Image.new("L", (2560, 1440), 255)
        image.paste(90, (0, 0, 1280, 1440))
        exif = Image.Exif()
        exif[0x0112] = 6
        image.save(path, "JPEG", exif=exif)
        code, out = run("check", str(path))
        self.assertEqual(code, 1, out)
        self.assertIn("EXIF 方向", out)

    @needs_pil
    def test_lower_minimum_is_test_only(self):
        path = self.tmp / "small.png"
        real_png(path, 1920, 1080)
        code, out = run("check", str(path), "--min-width", "1920", "--min-height", "1080")
        self.assertEqual(code, 4, out)
        self.assertIn("TEST-ONLY", out)
        self.assertFalse(any(line.startswith("PASS") for line in out.splitlines()), out)

    @needs_pil
    def test_stricter_minimum_is_a_real_check_not_test_only(self):
        big = self.tmp / "4k.png"
        real_png(big, 3840, 2160)
        code, out = run("check", str(big), "--min-width", "3840", "--min-height", "2160")
        self.assertEqual(code, 0, out)
        self.assertIn("PASS", out)
        self.assertNotIn("TEST-ONLY", out)
        normal = self.tmp / "2k.png"
        real_png(normal, 2560, 1440)
        code, out = run("check", str(normal), "--min-width", "3840", "--min-height", "2160")
        self.assertEqual(code, 1, out)

    @needs_pil
    def test_fail_is_never_hidden_by_test_only_or_unverified(self):
        ok = self.tmp / "ok1080.png"
        real_png(ok, 1920, 1080)
        black = self.tmp / "black1080.png"
        Image.new("RGB", (1920, 1080), (0, 0, 0)).save(black)
        code, out = run("check", str(ok), str(black), "--min-width", "1920", "--min-height", "1080")
        self.assertEqual(code, 1, out)  # 以前 TEST-ONLY(4) 蓋掉 FAIL(1)
        self.assertIn("TEST-ONLY", out)
        self.assertIn("FAIL", out)
        good = self.tmp / "good.png"
        real_png(good, 2560, 1440)
        self.assertEqual(run("check", str(good), str(self.tmp / "none.png"), str(black))[0], 1)

    @needs_pil
    def test_animated_images_are_rejected(self):
        frames = [Image.new("RGB", (2560, 1440), c) for c in ((255, 255, 255), (200, 100, 50))]
        gif = self.tmp / "anim.gif"
        frames[0].save(gif, save_all=True, append_images=frames[1:], duration=100)
        code, out = run("check", str(gif))
        self.assertEqual(code, 1, out)
        self.assertIn("動態圖", out)
        apng = self.tmp / "anim.png"
        frames[0].save(apng, save_all=True, append_images=frames[1:], duration=100)
        code, out = run("check", str(apng))
        self.assertEqual(code, 1, out)
        self.assertIn("動態圖", out)
        still = self.tmp / "still.gif"
        frames[0].paste(0, (0, 0, 1280, 1440))
        frames[0].save(still)
        self.assertNotIn("動態圖", run("check", str(still))[1])

    @needs_pil
    def test_nearly_transparent_images_are_blank(self):
        one = Image.new("RGBA", (2560, 1440), (0, 0, 0, 0))
        one.putpixel((10, 10), (255, 0, 0, 255))  # 只有一個看得見的像素
        faint = Image.new("RGBA", (2560, 1440), (30, 60, 90, 1))  # alpha 全為 1：壓到白底仍是一片白
        tiny = Image.new("RGBA", (2560, 1440), (0, 0, 0, 0))
        tiny.paste((20, 20, 20, 255), (0, 0, 30, 49))  # 0.04%，低於 0.05% 門檻
        for name, image in (("one.png", one), ("faint.png", faint), ("tiny.png", tiny)):
            path = self.tmp / name
            image.save(path)
            code, out = run("check", str(path))
            self.assertEqual(code, 1, out)
            self.assertIn("幾乎全透明", out)
        ok = Image.new("RGBA", (2560, 1440), (0, 0, 0, 0))
        ok.paste((20, 40, 60, 255), (0, 0, 61, 61))  # 約 0.1%，高於門檻
        okp = self.tmp / "ok.png"
        ok.save(okp)
        self.assertEqual(run("check", str(okp))[0], 0)

    @needs_pil
    def test_sparse_line_art_on_transparent_background_is_not_blank(self):
        image = Image.new("RGBA", (2560, 1440), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        for i in range(12):
            draw.line([(200 + i * 180, 300), (300 + i * 180, 1100)], fill=(40, 40, 40, 255), width=3)
        hist = image.getchannel("A").histogram()
        self.assertLess(sum(hist[16:]) / sum(hist), 0.01)  # 以前的 1% 門檻會誤判成空白
        path = self.tmp / "sparse.png"
        image.save(path)
        code, out = run("check", str(path))
        self.assertEqual(code, 0, out)
        code, out = run("orient", str(path), "--out", str(self.tmp / "sparse_up.png"))
        self.assertEqual(code, 0, out)
        self.assertNotIn("警告", out)

    @needs_pil
    def test_multipage_tiff_is_rejected(self):
        frames = [Image.new("RGB", (2560, 1440), c) for c in ((255, 255, 255), (10, 20, 30))]
        path = self.tmp / "multi.tif"
        frames[0].save(path, save_all=True, append_images=frames[1:])
        code, out = run("check", str(path))
        self.assertEqual(code, 1, out)
        self.assertIn("多頁", out)

    @needs_pil
    def test_mixed_files_report_each(self):
        good = self.tmp / "good.png"
        real_png(good, 2560, 1440)
        code, out = run("check", str(good), str(self.tmp / "none.png"), str(good))
        self.assertEqual(code, 2, out)
        self.assertEqual(sum(1 for line in out.splitlines() if line.startswith("PASS")), 2, out)
        self.assertIn("ERROR", out)

    @needs_pil
    def test_fully_transparent_rgba_with_different_rgb_is_blank(self):
        image = Image.new("RGBA", (2560, 1440), (0, 0, 0, 0))
        image.paste((255, 0, 0, 0), (0, 0, 1280, 1440))  # RGB 不同但 alpha 全 0
        path = self.tmp / "ghost.png"
        image.save(path)
        code, out = run("check", str(path))
        self.assertEqual(code, 1, out)
        self.assertIn("全透明", out)

    def test_without_pillow_never_prints_pass(self):
        good = self.tmp / "good.png"
        real_png(good, 2560, 1440)
        fake = self.tmp / "fake.png"
        png_header(fake, 2560, 1440)
        small = self.tmp / "small.png"
        png_header(small, 1024, 576)
        _block_pillow(self)
        for path, want_code, want_word in ((good, 3, "UNVERIFIED"), (fake, 3, "UNVERIFIED"), (small, 1, "FAIL")):
            code, out = run("check", str(path))
            self.assertEqual(code, want_code, out)
            self.assertIn(want_word, out)
            self.assertFalse(any(line.startswith("PASS") for line in out.splitlines()), out)
        # 多檔時照嚴重度取結束碼：FAIL(1) > ERROR(2) > UNVERIFIED(3)
        code, out = run("check", str(good), str(self.tmp / "none.png"))
        self.assertEqual(code, 2, out)
        self.assertIn("UNVERIFIED", out)
        self.assertIn("ERROR", out)
        self.assertEqual(run("check", str(good), str(small))[0], 1)

    def test_padded_canvas_is_smallest_16_9_that_holds_the_image(self):
        self.assertEqual(vns.padded_canvas(1536, 1024), (1824, 1026))
        self.assertEqual(vns.padded_canvas(1024, 1536), (2736, 1539))
        self.assertEqual(vns.padded_canvas(2560, 1440), (2560, 1440))

    def test_missing_file_is_usage_error(self):
        self.assertEqual(run("check", str(self.tmp / "none.png"))[0], 2)


@needs_pil
class FitAndOrientTests(_Tmp):
    def setUp(self):
        super().setUp()
        # 測試不能把檔案丟進使用者真正的垃圾桶：預設沒有 trash（走改名），要測 trash 的測試自己換成假的
        patcher = mock.patch.object(vns, "_trash_command", return_value=None)
        patcher.start()
        self.addCleanup(patcher.stop)

    def make(self, name: str, size: tuple[int, int], paper=(250, 244, 230)) -> Path:
        image = Image.new("RGB", size, paper)
        w, h = size
        image.paste((20, 20, 20), (w // 4, h // 2 - 2, 3 * w // 4, h // 2 + 3))  # 一條橫線當成「內容」
        path = self.tmp / name
        image.save(path)
        return path

    def test_non_16_9_is_padded_then_upscaled_without_crop_or_stretch(self):
        src = self.make("native.png", (1536, 1024))
        out = self.tmp / "final.png"
        code, log = run("fit", str(src), "--out", str(out))
        self.assertEqual(code, 0, log)
        self.assertIn("補成 16:9", log)
        self.assertIn("等比 Lanczos 放大", log)
        with Image.open(out) as result:
            self.assertEqual(result.size, (2560, 1440))
            scale = 2560 / 1824
            # 原圖的內容寬度等比保留：橫線長度 = 768 × scale（允許 Lanczos 邊緣 2px 誤差）
            row = [result.getpixel((x, 720))[0] for x in range(2560)]
            dark = [x for x, v in enumerate(row) if v < 128]
            self.assertAlmostEqual(dark[-1] - dark[0] + 1, 768 * scale, delta=3)
            # 補上的邊是紙色，不是黑邊
            self.assertGreater(result.getpixel((5, 720))[0], 240)
        self.assertEqual(run("check", str(out))[0], 0)

    def test_small_16_9_is_only_upscaled(self):
        src = self.make("small.png", (1024, 576))
        out = self.tmp / "big.png"
        code, log = run("fit", str(src), "--out", str(out))
        self.assertEqual(code, 0, log)
        self.assertNotIn("補成 16:9", log)
        self.assertEqual(vns.read_size(out), (2560, 1440))

    def test_heavy_padding_is_rejected_without_output(self):
        src = self.make("tall.png", (2000, 3000))
        out = self.tmp / "wide.png"
        code, log = run("fit", str(src), "--out", str(out))
        self.assertEqual(code, 1, log)
        self.assertIn("補邊面積會占", log)
        self.assertFalse(out.exists(), "被拒絕時不能留下輸出檔，否則 check 會對它 PASS")
        self.assertEqual(vns.padded_canvas(2000, 3000), (5344, 3006))

    def test_moderate_padding_passes(self):
        src = self.make("mild.png", (1536, 1024))  # 補邊約 16%，低於 35%
        out = self.tmp / "mild_fit.png"
        self.assertEqual(run("fit", str(src), "--out", str(out))[0], 0)
        self.assertEqual(run("check", str(out))[0], 0)

    def test_fit_with_lower_minimum_is_test_only_and_stricter_minimum_passes(self):
        src = self.make("t.png", (1600, 900))
        code, log = run("fit", str(src), "--out", str(self.tmp / "t_fit.png"), "--min-width", "1920", "--min-height", "1080")
        self.assertEqual(code, 4, log)
        self.assertIn("TEST-ONLY", log)
        self.assertFalse(any(line.startswith("PASS") for line in log.splitlines()), log)
        out = self.tmp / "t_4k.png"
        code, log = run("fit", str(src), "--out", str(out), "--min-width", "3840", "--min-height", "2160")
        self.assertEqual(code, 0, log)
        self.assertEqual(vns.read_size(out), (3840, 2160))

    def test_fit_rejects_non_16_9_minimum(self):
        src = self.make("m.png", (1600, 900))
        code, _ = run("fit", str(src), "--out", str(self.tmp / "m_fit.png"), "--min-width", "2560", "--min-height", "1000")
        self.assertEqual(code, 2)
        self.assertFalse((self.tmp / "m_fit.png").exists())

    def test_uneven_border_warns(self):
        image = Image.new("RGB", (1200, 1000), (255, 255, 255))
        for x in range(1200):
            for y in range(0, 1000, 2):
                image.putpixel((x, y), (0, 0, 0) if (x // 3) % 2 else (255, 0, 0))
        src = self.tmp / "busy.png"
        image.save(src)
        code, log = run("fit", str(src), "--out", str(self.tmp / "busy_fit.png"))
        self.assertEqual(code, 0)
        self.assertIn("警告：邊緣顏色不一致", log)

    def test_fit_refuses_to_overwrite_source(self):
        src = self.make("same.png", (1000, 1000))
        self.assertEqual(run("fit", str(src), "--out", str(src))[0], 2)

    # 輸出其實就是原圖（硬連結、只差大小寫、symlink）：fit 與 orient 都要拒絕，不寫檔、不碰原圖
    def _aliases(self, src: Path) -> dict[str, Path]:
        hard = self.tmp / "hard_alias.png"
        os.link(src, hard)
        sym = self.tmp / "sym_alias.png"
        sym.symlink_to(src)
        aliases = {"硬連結": hard, "symlink": sym}
        upper = src.with_name(src.name.upper())
        if upper.exists() and os.path.samefile(upper, src):  # 大小寫不分的檔案系統（APFS 預設）
            aliases["只差大小寫"] = upper
        return aliases

    def _assert_refused(self, cmd: str, src: Path, alias: Path, label: str, extra=()):
        before = src.read_bytes()
        code, log = run(cmd, str(src), "--out", str(alias), *extra)
        self.assertEqual(code, 2, f"{cmd} {label}：{log}")
        self.assertNotIn("Traceback", log)
        self.assertNotIn("PASS", log)
        self.assertEqual(len([line for line in log.splitlines() if line.strip()]), 1, f"{cmd} {label} 要一行訊息：{log}")
        self.assertEqual(src.read_bytes(), before, f"{cmd} {label}：原圖被改了")

    def test_fit_and_orient_refuse_output_that_is_the_source(self):
        for size in ((1536, 1024), (2560, 1440)):  # 2560×1440 PNG 以前會走 copyfile 拋 SameFileError
            src = self.make(f"note{size[0]}.png", size)
            for label, alias in self._aliases(src).items():
                self._assert_refused("fit", src, alias, label)
                self._assert_refused("orient", src, alias, label, ("--clockwise", "90"))
                alias.unlink()

    def test_symlink_loop_is_one_error_line_not_a_traceback(self):
        src = self.make("x.png", (1536, 1024))
        loop_a, loop_b = self.tmp / "loopA", self.tmp / "loopB"
        loop_a.symlink_to(loop_b)
        loop_b.symlink_to(loop_a)
        before = src.read_bytes()
        for argv in (("fit", str(src), "--out", str(loop_a)), ("orient", str(src), "--out", str(loop_a)),
                     ("fit", str(loop_a), "--out", str(self.tmp / "y.png")), ("check", str(loop_a))):
            for runner in (run, cli):  # cli 走真的命令列，確認 Python 3.12 的 RuntimeError 也接住
                code, log = runner(*argv)
                self.assertEqual(code, 2, f"{argv}：{log}")
                self.assertNotIn("Traceback", log)
                lines = [line for line in log.splitlines() if line.strip()]
                self.assertEqual(len(lines), 1, f"{argv}：{log}")
                self.assertTrue(lines[0].startswith("ERROR"), f"{argv}：{log}")
                self.assertIn("symlink 迴圈", log)
        self.assertEqual(src.read_bytes(), before)
        self.assertFalse((self.tmp / "y.png").exists())

    def test_every_exit_2_line_starts_with_error(self):
        src = self.make("e.png", (1536, 1024))
        heic = self.tmp / "e.heic"
        heic.write_bytes(b"\x00\x00\x00\x18ftypheic" + b"\x00" * 64)
        cases = [
            ("fit", str(src), "--out", str(src)),
            ("orient", str(src), "--out", str(src)),
            ("fit", str(src), "--out", str(self.tmp / "m.png"), "--min-width", "2560", "--min-height", "1000"),
            ("fit", str(src), "--out", str(self.tmp / "b.png"), "--background", "red"),
            ("fit", str(self.tmp / "none.png"), "--out", str(self.tmp / "n.png")),
            ("orient", str(self.tmp / "none.png"), "--out", str(self.tmp / "n.png")),
            ("check", str(self.tmp / "none.png")),
            ("fit", str(heic), "--out", str(self.tmp / "h.png")),
            ("orient", str(heic), "--out", str(self.tmp / "h.png")),
            ("fit", str(src)),  # 少了 --out：argparse 的錯誤也要一行 ERROR
            ("orient", str(src), "--out", str(self.tmp / "r.png"), "--clockwise", "45"),
        ]
        with mock.patch.object(vns, "_register_heif", return_value=False), \
                mock.patch.object(vns.shutil, "which", return_value=None):
            for argv in cases:
                try:
                    code, log = run(*argv)
                except SystemExit as stop:  # argparse 直接 exit
                    code, log = stop.code, ""
                    buffer = io.StringIO()
                    with redirect_stdout(buffer), redirect_stderr(buffer):
                        try:
                            vns.main(list(argv))
                        except SystemExit:
                            pass
                    log = buffer.getvalue()
                self.assertEqual(code, 2, f"{argv}：{log}")
                lines = [line for line in log.splitlines() if line.strip()]
                self.assertTrue(lines and all(line.startswith("ERROR") for line in lines), f"{argv}：{log}")

    def test_unicode_normalization_alias_is_refused(self):
        import unicodedata
        src = self.make(unicodedata.normalize("NFC", "café.png"), (1536, 1024))
        alias = self.tmp / unicodedata.normalize("NFD", "café.png")
        if not (alias.exists() and os.path.samefile(alias, src)):
            self.skipTest("這個檔案系統分得出 NFC／NFD，兩種寫法本來就是不同的檔")
        for cmd, extra in (("fit", ()), ("orient", ("--clockwise", "90"))):
            self._assert_refused(cmd, src, alias, "Unicode 寫法不同", extra)

    def test_same_file_message_mentions_unicode_forms(self):
        src = self.make("same_msg.png", (1536, 1024))
        code, log = run("fit", str(src), "--out", str(src))
        self.assertEqual(code, 2)
        self.assertIn("Unicode", log)

    @unittest.skipIf(sys.platform != "darwin", "APFS 預設大小寫不分；其他系統的大小寫測試由 _aliases 自動判斷")
    def test_case_only_difference_is_detected_on_macos(self):
        src = self.make("Note9.png", (1536, 1024))
        self.assertIn("只差大小寫", self._aliases(src))
        self.assertTrue(vns.same_file(self.tmp / "note9.png", src))
        self.assertFalse(vns.same_file(self.tmp / "other.png", src))

    # 失敗時輸出路徑上的上一輪舊檔要移走，否則 check 會對舊檔 PASS
    def _stale(self, name: str) -> Path:
        stale = self.tmp / name
        good = Image.new("RGB", (2560, 1440), (250, 244, 230))
        good.paste((20, 20, 20), (100, 100, 900, 300))
        source = self.tmp / f"source-of-{name}"
        good.save(source)
        self.assertEqual(run("fit", str(source), "--out", str(stale))[0], 0)  # 上一輪由這支工具產生
        self.assertEqual(run("check", str(stale))[0], 0)
        return stale

    def _fake_trash(self) -> tuple[list[str], Path]:
        bin_dir = self.tmp / "bin"
        bin_dir.mkdir()
        can = self.tmp / "fake-trash"
        can.mkdir()
        script = bin_dir / "fake_trash.py"
        script.write_text("import shutil, sys\nfor f in sys.argv[2:]:\n    shutil.move(f, sys.argv[1])\n", encoding="utf-8")
        return [sys.executable, str(script), str(can)], can

    def test_rejected_fit_moves_stale_output_to_trash(self):
        flat = self.tmp / "flat.png"
        Image.new("RGB", (1536, 1024), (255, 255, 255)).save(flat)
        tall = self.make("tall.png", (2000, 3000))
        command, can = self._fake_trash()
        for src, name in ((flat, "stale_blank.png"), (tall, "stale_pad.png")):
            stale = self._stale(name)
            with mock.patch.object(vns, "_trash_command", return_value=command):
                code, log = run("fit", str(src), "--out", str(stale))
            self.assertEqual(code, 1, log)
            self.assertFalse(stale.exists(), "舊檔要移走")
            self.assertTrue((can / name).exists(), "要進（假的）垃圾桶，不是直接刪掉")
            self.assertIn("垃圾桶", log)
            self.assertIn(name, log)
            self.assertTrue(src.exists(), "原圖不能動")

    def test_rejected_fit_renames_stale_output_when_no_trash(self):
        flat = self.tmp / "flat.png"
        Image.new("RGB", (1536, 1024), (255, 255, 255)).save(flat)
        stale = self._stale("stale.png")
        code, log = run("fit", str(flat), "--out", str(stale))  # setUp 已讓 _trash_command 回傳 None
        self.assertEqual(code, 1, log)
        self.assertFalse(stale.exists())
        self.assertTrue((self.tmp / "stale.png.rejected").exists())
        self.assertIn(".rejected", log)
        self.assertEqual(run("check", str(stale))[0], 2, "舊檔移走後 check 不能再 PASS")

    def test_rejected_fit_never_touches_source_or_missing_output(self):
        flat = self.tmp / "flat.png"
        Image.new("RGB", (1536, 1024), (255, 255, 255)).save(flat)
        command, can = self._fake_trash()
        with mock.patch.object(vns, "_trash_command", return_value=command):
            code, log = run("fit", str(flat), "--out", str(self.tmp / "new.png"))
            self.assertEqual(code, 1, log)
            self.assertNotIn("垃圾桶", log)
            self.assertEqual(run("fit", str(flat), "--out", str(flat))[0], 2)
        self.assertTrue(flat.exists())
        self.assertEqual(list(can.iterdir()), [])

    # H1：透明背景不能補成不透明黑邊
    def _transparent_note(self) -> Path:
        image = Image.new("RGBA", (1536, 1024), (0, 0, 0, 0))
        ImageDraw.Draw(image).rectangle([300, 300, 1200, 700], fill=(30, 30, 30, 255))
        path = self.tmp / "transparent_native.png"
        image.save(path)
        return path

    def test_transparent_background_is_padded_with_transparency_not_black(self):
        src = self._transparent_note()
        out = self.tmp / "t_fit.png"
        code, log = cli("fit", str(src), "--out", str(out))
        self.assertEqual(code, 0, log)
        self.assertIn("透明", log)
        with Image.open(out) as result:
            self.assertEqual(result.mode, "RGBA")
            self.assertEqual(result.getpixel((5, 720))[3], 0, "補邊不能是不透明的黑邊")
        self.assertEqual(cli("check", str(out))[0], 0)
        white = self.tmp / "t_white.png"
        code, log = run("fit", str(src), "--out", str(white), "--background", "#ffffff")
        self.assertEqual(code, 0, log)
        with Image.open(white) as result:
            self.assertEqual(result.getpixel((5, 720)), (255, 255, 255, 255))

    def test_opaque_rgba_edge_uses_paper_colour(self):
        image = Image.new("RGBA", (1536, 1024), (250, 244, 230, 255))
        image.paste((20, 20, 20, 255), (300, 500, 1200, 520))
        src = self.tmp / "paper_rgba.png"
        image.save(src)
        out = self.tmp / "paper_fit.png"
        self.assertEqual(run("fit", str(src), "--out", str(out))[0], 0)
        with Image.open(out) as result:
            self.assertEqual(result.getpixel((5, 720))[3], 255)
            self.assertGreater(result.getpixel((5, 720))[0], 240)

    # M1：fit 要先套 EXIF 方向
    def test_fit_applies_exif_orientation_before_measuring(self):
        exif = Image.Exif()
        exif[0x0112] = 8
        sideways = self.tmp / "exif_native.jpg"  # 檔頭 1536×1024，顯示 1024×1536（直式）
        note = Image.new("RGB", (1536, 1024), (250, 244, 230))
        note.paste((20, 20, 20), (100, 100, 900, 300))
        note.save(sideways, exif=exif.tobytes(), quality=95)
        out = self.tmp / "exif_fit.png"
        code, log = run("fit", str(sideways), "--out", str(out))
        self.assertEqual(code, 1, log)  # 直式要補 63%，超過 35%
        self.assertIn("補邊面積會占", log)
        self.assertFalse(out.exists())
        exif[0x0112] = 6
        landscape = self.tmp / "exif_land.jpg"  # 檔頭 1024×1536，顯示 1536×1024
        note.transpose(Image.Transpose.ROTATE_90).save(landscape, exif=exif.tobytes(), quality=95)
        code, log = run("fit", str(landscape), "--out", str(out))
        self.assertEqual(code, 0, log)
        self.assertIn("EXIF 方向", log)
        self.assertEqual(vns.read_size(out), (2560, 1440))

    # 色鍵透明（PNG tRNS）：RGB、灰階存的透明色不能變成黑邊、也不能丟掉
    def _colour_key_note(self, mode: str) -> Path:
        key, ink = ((255, 255, 255), (30, 30, 30)) if mode == "RGB" else (255, 30)
        image = Image.new(mode, (1536, 1024), key)
        image.paste(ink, (300, 300, 1200, 700))
        path = self.tmp / f"{mode.lower()}_trns.png"
        image.save(path, transparency=key)
        return path

    def test_colour_keyed_rgb_and_gray_png_stay_transparent(self):
        for mode in ("RGB", "L"):
            src = self._colour_key_note(mode)
            out = self.tmp / f"{mode}_fit.png"
            code, log = cli("fit", str(src), "--out", str(out))
            self.assertEqual(code, 0, log)
            with Image.open(out) as result:
                rgba = result.convert("RGBA")
                self.assertEqual(rgba.getpixel((5, 720))[3], 0, f"{mode}：補邊不能是不透明的黑邊")
                self.assertEqual(rgba.getpixel((400, 400))[3], 0, f"{mode}：原圖的色鍵透明不能丟")
                self.assertEqual(rgba.getpixel((1280, 720))[3], 255, f"{mode}：內容要留著")
            up = self.tmp / f"{mode}_up.png"
            self.assertEqual(run("orient", str(src), "--out", str(up))[0], 0)
            with Image.open(up) as result:
                self.assertEqual(result.convert("RGBA").getpixel((5, 5))[3], 0, f"{mode}：orient 也要保留透明")

    def test_colour_keyed_16bit_gray_png_stays_transparent(self):
        """16-bit 灰階的色鍵是 16-bit 值：轉 8-bit 前要先做出透明遮罩，不能只轉亮度。"""
        scan = Image.new("I;16", (1536, 1024), 60000)
        scan.paste(16448, (300, 300, 1200, 700))
        src = self.tmp / "g16_trns.png"
        scan.save(src, transparency=60000)
        out = self.tmp / "g16_fit.png"
        code, log = cli("fit", str(src), "--out", str(out))
        self.assertEqual(code, 0, log)
        with Image.open(out) as result:
            rgba = result.convert("RGBA")
            self.assertEqual(rgba.getpixel((5, 720))[3], 0, "補邊不能變成不透明")
            self.assertEqual(rgba.getpixel((400, 400))[3], 0, "原圖的色鍵透明不能丟")
            self.assertEqual(rgba.getpixel((1280, 720))[3], 255)
            self.assertLess(rgba.getpixel((1280, 720))[0], 100, "內容亮度要照比例轉成 8-bit")
        self.assertEqual(cli("check", str(out))[0], 0)
        up = self.tmp / "g16_up.png"
        code, log = run("orient", str(src), "--out", str(up))
        self.assertEqual(code, 0, log)
        with Image.open(up) as result:
            rgba = result.convert("RGBA")
            self.assertEqual(rgba.getpixel((5, 5))[3], 0, "orient 也要保留透明")
            self.assertEqual(rgba.getpixel((500, 500))[3], 255)

    def test_check_sees_16bit_colour_key_as_transparency(self):
        tiny = Image.new("I;16", (2560, 1440), 60000)
        tiny.paste(1000, (0, 0, 10, 10))  # 只有 100 個像素看得見（0.003%）
        path = self.tmp / "g16_tiny.png"
        tiny.save(path, transparency=60000)
        code, out = run("check", str(path))
        self.assertEqual(code, 1, out)
        self.assertIn("幾乎全透明", out)
        sparse = Image.new("I;16", (2560, 1440), 60000)
        sparse.paste(1000, (0, 0, 2560, 40))  # 約 2.8% 看得見
        ok = self.tmp / "g16_ok.png"
        sparse.save(ok, transparency=60000)
        self.assertEqual(run("check", str(ok))[0], 0)

    def test_fill_colour_always_matches_canvas_channels(self):
        rgb = Image.new("RGB", (4, 4))
        image, fill = vns.match_fill(rgb, (0, 0, 0, 0))
        self.assertEqual((image.mode, len(fill)), ("RGBA", 4))
        image, fill = vns.match_fill(Image.new("RGBA", (4, 4)), (250, 244, 230))
        self.assertEqual((image.mode, fill), ("RGBA", (250, 244, 230, 255)))
        image, fill = vns.match_fill(rgb, (250, 244, 230))
        self.assertEqual((image.mode, fill), ("RGB", (250, 244, 230)))

    # M2：16-bit 灰階不能變成整片白；fit 的結論要和 check 一致
    def test_16bit_gray_scan_keeps_its_content(self):
        scan = Image.new("I;16", (1536, 1024), 60000)
        scan.paste(16448, (500, 400, 1000, 600))
        src = self.tmp / "scan16.png"
        scan.save(src)
        out = self.tmp / "scan_fit.png"
        code, log = cli("fit", str(src), "--out", str(out))
        self.assertEqual(code, 0, log)
        self.assertEqual(cli("check", str(out))[0], 0)
        with Image.open(out) as result:
            rgb = result.convert("RGB")
            self.assertLess(rgb.getpixel((1280, 720))[0], 100)   # 原本的深色區塊
            self.assertGreater(rgb.getpixel((300, 300))[0], 200)  # 原本的淺色底

    def test_fit_fails_on_blank_source_like_check(self):
        src = self.tmp / "flat.png"
        Image.new("RGB", (1536, 1024), (255, 255, 255)).save(src)
        out = self.tmp / "flat_fit.png"
        code, log = run("fit", str(src), "--out", str(out))
        self.assertEqual(code, 1, log)
        self.assertIn("單一顏色", log)
        self.assertFalse(any(line.startswith("PASS") for line in log.splitlines()), log)
        self.assertFalse(out.exists(), "空白原圖和補邊超過 35% 一樣：寫檔前就擋下，不留輸出檔")

    # M4：CMYK、HEIC
    def test_cmyk_jpeg_works_in_orient_and_fit(self):
        image = Image.new("CMYK", (800, 600), (0, 0, 0, 0))
        ImageDraw.Draw(image).rectangle([10, 10, 200, 200], fill=(0, 0, 0, 255))
        src = self.tmp / "cmyk.jpg"
        image.save(src)
        out = self.tmp / "cmyk_up.png"
        code, log = run("orient", str(src), "--out", str(out))
        self.assertEqual(code, 0, log)
        with Image.open(out) as result:
            self.assertEqual(result.mode, "RGB")
            self.assertLess(result.getpixel((100, 100))[0], 60)
        self.assertEqual(run("fit", str(src), "--out", str(self.tmp / "cmyk_fit.png"))[0], 0)

    def test_heic_without_converter_gives_clear_message(self):
        heic = self.tmp / "phone.heic"
        heic.write_bytes(b"\x00\x00\x00\x18ftypheic" + b"\x00" * 64)
        with mock.patch.object(vns, "_register_heif", return_value=False), \
                mock.patch.object(vns.shutil, "which", return_value=None):
            code, log = run("orient", str(heic), "--out", str(self.tmp / "h.png"))
            self.assertEqual(code, 2, log)
            self.assertIn("HEIC", log)
            self.assertNotIn("Traceback", log)
            code, log = run("check", str(heic))
            self.assertEqual(code, 2, log)
            self.assertIn("HEIC", log)

    @unittest.skipUnless(HAS_SIPS, "只有 macOS 有 sips")
    def test_heic_is_converted_with_sips_and_keeps_orientation(self):
        image = Image.new("RGB", (2560, 1440), (250, 244, 230))
        image.paste((20, 20, 20), (0, 0, 1280, 200))
        png = self.tmp / "note.png"
        image.save(png)
        heic = self.tmp / "note.heic"
        subprocess.run(["sips", "-s", "format", "heic", str(png), "--out", str(heic)], check=True, capture_output=True)
        code, log = run("check", str(heic))
        self.assertEqual(code, 0, log)
        exif = Image.Exif()
        exif[0x0112] = 6
        jpg = self.tmp / "o6.jpg"
        marked = Image.new("RGB", (400, 200), (255, 255, 255))
        marked.paste((200, 0, 0), (0, 0, 50, 50))
        marked.save(jpg, exif=exif.tobytes())
        heic6 = self.tmp / "o6.heic"
        subprocess.run(["sips", "-s", "format", "heic", str(jpg), "--out", str(heic6)], check=True, capture_output=True)
        out = self.tmp / "o6_up.png"
        with mock.patch.object(vns, "_register_heif", return_value=False):
            code, log = run("orient", str(heic6), "--out", str(out))
        self.assertEqual(code, 0, log)
        self.assertEqual(vns.read_size(out), (200, 400))

    def test_orient_bakes_exif_and_rotates_pixels(self):
        image = Image.new("RGB", (400, 200), (255, 255, 255))
        image.putpixel((0, 0), (255, 0, 0))
        exif = Image.Exif()
        exif[0x0112] = 6  # 檢視時要順時針轉 90°
        src = self.tmp / "photo.jpg"
        image.save(src, exif=exif.tobytes(), quality=95)
        out = self.tmp / "upright.png"
        code, log = run("orient", str(src), "--out", str(out))
        self.assertEqual(code, 0, log)
        self.assertIn("EXIF 方向 6", log)
        with Image.open(out) as result:
            self.assertEqual(result.size, (200, 400))
            self.assertNotIn(0x0112, result.getexif())
        out2 = self.tmp / "turned.png"
        self.assertEqual(run("orient", str(out), "--out", str(out2), "--clockwise", "90")[0], 0)
        self.assertEqual(vns.read_size(out2), (400, 200))

    def test_orient_flags_blank_and_transparent_results_differently(self):
        src = self.tmp / "blank.png"
        Image.new("RGB", (100, 50), (0, 0, 0)).save(src)
        code, log = run("orient", str(src), "--out", str(self.tmp / "blank_up.png"))
        self.assertEqual(code, 1)
        self.assertIn("單一顏色", log)
        clear = self.tmp / "clear.png"
        Image.new("RGBA", (100, 50), (0, 0, 0, 0)).save(clear)
        code, log = run("orient", str(clear), "--out", str(self.tmp / "clear_up.png"))
        self.assertEqual(code, 1)
        self.assertIn("幾乎全透明", log)
        self.assertNotIn("單一顏色", log)


class DocumentationTests(unittest.TestCase):
    def setUp(self):
        self.skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.contract = (SKILL / "references" / "workflow-contract.md").read_text(encoding="utf-8")
        self.guardrails = (SKILL / "references" / "generation-guardrails.md").read_text(encoding="utf-8")

    def test_docs_point_to_the_script_and_ask_before_switching_engines(self):
        self.assertIn("scripts/visual_note_size.py", self.skill)
        self.assertIn("codex_image.py", self.skill)
        self.assertIn("qwenedit", self.skill)
        self.assertIn('visual_note_size.py" fit', self.contract)
        self.assertNotIn("Lanczos-upscaled version without changing composition or aspect ratio", self.contract)

    def test_profile_guide_matches_personal_profile_location(self):
        guide = (SKILL / "references" / "style-profile-guide.md").read_text(encoding="utf-8")
        self.assertNotIn("to a new YAML file in this `references/` directory", guide)
        profile = (SKILL / "references" / "default-style-profile.yaml").read_text(encoding="utf-8")
        self.assertNotIn("{{ASSISTANT_ROOT}}", profile)
        self.assertNotIn("knowledge/visual-identity/", profile)

    def test_skill_has_one_exit_code_table(self):
        for word in ("UNVERIFIED", "TEST-ONLY", "--min-width", "HEIC", "35%"):
            self.assertIn(word, self.skill)
        for code in range(5):
            self.assertIn(f"| {code} |", self.skill)
        self.assertIn("SKILL.md", self.contract)
        self.assertIn("UNVERIFIED", self.contract)

    def test_script_paths_work_from_any_folder(self):
        full = "{{SYNC_ROOT}}/skills/visual-note-generator/scripts/visual_note_size.py"
        for name, text in (("SKILL.md", self.skill), ("workflow-contract.md", self.contract),
                           ("generation-guardrails.md", self.guardrails)):
            self.assertNotIn(" scripts/visual_note_size.py", text, name)
            self.assertNotIn("`scripts/visual_note_size.py ", text, name)
        self.assertIn(full, self.skill)
        self.assertIn(full, self.contract)

    def test_commands_do_not_rely_on_shell_variables(self):
        """各 Agent 每個指令是新的 shell，前一個指令設的變數不會留下來。"""
        for name, text in (("SKILL.md", self.skill), ("workflow-contract.md", self.contract),
                           ("generation-guardrails.md", self.guardrails)):
            self.assertNotIn("$VNS", text, name)
            self.assertNotIn("VNS=", text, name)

    def test_skill_says_fit_and_orient_refuse_output_that_is_the_source(self):
        for word in ("hard link", "symlink", "case", "Unicode"):
            self.assertIn(word, self.skill)
        self.assertIn("never overwrite the source", self.skill)

    def test_qwenedit_asks_for_16_9_size(self):
        self.assertIn("--width 1024 --height 576", self.skill)

    def test_fit_comes_before_regenerating(self):
        self.assertNotIn("Not exactly 16:9 → regenerate", self.skill)  # 重生只在 fit 拒絕（補邊 > 35%）之後
        self.assertIn("Only when `fit` refuses", self.skill)
        self.assertNotIn("1. Not 16:9: regenerate once", self.contract)


class NoPillowSuiteTests(unittest.TestCase):
    @unittest.skipIf(os.environ.get("VNS_NO_PIL_SUBRUN"), "子行程裡不再遞迴")
    def test_suite_passes_without_pillow(self):
        """SKILL.md 說只有 fit／orient 需要 Pillow：沒有 Pillow 時整套測試要全過（需要 Pillow 的略過）。"""
        code = ("import sys\nsys.modules['PIL'] = None\nimport unittest\n"
                "r = unittest.main(module=None, argv=['t', 'discover', '-s', sys.argv[1]], exit=False)\n"
                "sys.exit(0 if r.result.wasSuccessful() else 1)\n")
        done = subprocess.run([sys.executable, "-c", code, str(SKILL / "tests")], cwd=str(SKILL), capture_output=True,
                              text=True, encoding="utf-8", env={**os.environ, "VNS_NO_PIL_SUBRUN": "1"})
        self.assertEqual(done.returncode, 0, done.stderr[-3000:])


@needs_pil
class SourceAndOutputTests(_Tmp):
    """多頁檔、輸出副檔名、像素上限、放大倍數。"""

    def note(self, width=1672, height=941, color=(247, 241, 227)):
        image = Image.new("RGB", (width, height), color)
        ImageDraw.Draw(image).ellipse((width * .3, height * .3, width * .6, height * .7), outline=(180, 60, 40), width=max(1, height // 100))
        return image

    def run_printed(self, text: str, name: str) -> str:
        """把工具印出來要使用者貼上的那一行真的跑一次（換成現在這個 Python）。"""
        line = next(line for line in text.splitlines() if f" {name} " in line and str(SCRIPT) in line)
        done = subprocess.run([sys.executable, *shlex.split(line)[1:]], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done.stdout

    def test_fit_and_orient_refuse_multi_page_and_animated_sources(self):
        pages = [self.note(), self.note(color=(255, 255, 255)), self.note(color=(200, 220, 240))]
        for name in ("筆記 掃描.tif", "anim.png", "anim.gif", "anim.webp"):
            src = self.tmp / name
            pages[0].save(src, save_all=True, append_images=pages[1:])
            for command in ("fit", "orient"):
                out = self.tmp / "out.png"
                code, text = run(command, str(src), "--out", str(out))
                self.assertEqual(code, 1, f"{command} {name}\n{text}")
                self.assertIn("FAIL", text)
                self.assertIn("3 格", text)
                self.assertFalse(out.exists(), f"{command} {name}")
                self.assertNotIn("Traceback", text)

    def test_printed_split_command_really_splits_the_pages(self):
        src = self.tmp / "筆記 掃描.tif"
        colors = [(250, 240, 230), (200, 100, 50), (30, 60, 90)]
        pages = [Image.new("RGB", (40, 20), c) for c in colors]
        pages[0].save(src, save_all=True, append_images=pages[1:])
        _, text = run("fit", str(src), "--out", str(self.tmp / "out.png"))
        self.run_printed(text, "split")
        for i, color in enumerate(colors, 1):
            with Image.open(self.tmp / f"筆記 掃描-page{i}.png") as page:
                self.assertEqual(page.convert("RGB").getpixel((5, 5)), color)

    def test_single_page_tiff_and_gif_still_work(self):
        for name in ("one.tif", "one.gif"):
            src = self.tmp / name
            self.note().save(src)
            code, text = run("fit", str(src), "--out", str(self.tmp / f"{name}.png"))
            self.assertEqual(code, 0, text)
            code, text = run("orient", str(src), "--out", str(self.tmp / f"{name}-o.png"))
            self.assertEqual(code, 0, text)

    def test_output_format_follows_the_suffix(self):
        src = self.tmp / "src.png"
        self.note().save(src)
        for command in ("fit", "orient"):
            for suffix, kind in ((".png", "PNG"), (".jpg", "JPEG"), (".JPEG", "JPEG")):
                out = self.tmp / f"{command}{suffix}"
                code, text = run(command, str(src), "--out", str(out))
                self.assertEqual(code, 0, text)
                with Image.open(out) as image:
                    self.assertEqual(image.format, kind, out.name)
            for bad in ("x.webp", "x.heic", "noext"):
                code, text = run(command, str(src), "--out", str(self.tmp / bad))
                self.assertEqual(code, 2, text)
                self.assertIn("副檔名只能是", text)
                self.assertFalse((self.tmp / bad).exists())

    def test_jpeg_named_png_is_not_copied_as_is(self):
        src = self.tmp / "really-jpeg.png"
        self.note(2560, 1440).save(src, "JPEG")
        out = self.tmp / "out.png"
        code, text = run("fit", str(src), "--out", str(out))
        self.assertEqual(code, 0, text)
        with Image.open(out) as image:
            self.assertEqual(image.format, "PNG")

    def test_jpeg_output_of_a_transparent_image_needs_a_background(self):
        for width, height in ((1672, 941), (2560, 1440)):  # 要補邊的、已經是 16:9 的
            src = self.tmp / f"clear{width}.png"
            image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            ImageDraw.Draw(image).rectangle((200, 200, 900, 700), fill=(20, 20, 20, 255))
            image.save(src)
            out = self.tmp / f"clear{width}.jpg"
            code, text = run("fit", str(src), "--out", str(out))
            self.assertEqual(code, 2, text)
            self.assertIn("--background", text)
            self.assertFalse(out.exists())
            code, text = run("fit", str(src), "--out", str(out), "--background", "#ffffff")
            self.assertEqual(code, 0, text)
            with Image.open(out) as result:
                self.assertEqual(result.format, "JPEG")
                self.assertGreater(min(result.getpixel((5, 5))), 245)
            code, text = run("orient", str(src), "--out", str(self.tmp / "o.jpg"))
            self.assertEqual(code, 2, text)

    def test_oversized_images_are_called_too_large_not_damaged(self):
        png, tif = self.tmp / "照片 大.png", self.tmp / "big.tif"
        self.note(400, 225).save(png)
        self.note(400, 225).save(tif)
        with mock.patch.object(Image, "MAX_IMAGE_PIXELS", 1000):
            for src in (png, tif):
                for argv in (("check", str(src)), ("fit", str(src), "--out", str(self.tmp / "o.png")), ("orient", str(src), "--out", str(self.tmp / "o.png"))):
                    code, text = run(*argv)
                    self.assertIn(code, (1, 2), text)
                    self.assertIn("圖太大", text)
                    self.assertIn(" shrink ", text)
                    self.assertNotIn("損毀", text)
        self.assertFalse((self.tmp / "o.png").exists())

    def test_large_but_allowed_image_prints_no_library_warning(self):
        src = self.tmp / "wide.png"
        self.note(2560, 1440).save(src)
        with mock.patch.object(Image, "MAX_IMAGE_PIXELS", 2_000_000):  # 3.7 百萬像素：超過一倍、不到兩倍
            code, text = run("check", str(src))
        self.assertEqual(code, 0, text)
        self.assertNotIn("DecompressionBombWarning", text)

    def test_more_than_four_times_upscale_is_flagged_but_passes(self):
        for width, height, flagged in ((320, 180, True), (640, 360, False), (1280, 720, False)):
            src = self.tmp / f"s{width}.png"
            self.note(width, height).save(src)
            code, text = run("fit", str(src), "--out", str(self.tmp / f"f{width}.png"))
            self.assertEqual(code, 0, text)
            self.assertEqual("提醒：放大了" in text, flagged, text)


@needs_pil
class ExistingFilesAndColourTests(_Tmp):
    """不是自己產生的檔絕不動；拆頁、縮小不蓋檔；色彩描述檔；輸出位置寫不進去。"""

    def setUp(self):
        super().setUp()
        self.trashed = []
        patcher = mock.patch.object(vns, "_trash_command", side_effect=lambda: self.trashed.append("asked") or None)
        patcher.start()
        self.addCleanup(patcher.stop)

    def note(self, size=(1672, 941), color=(247, 241, 227), mode="RGB"):
        image = Image.new("RGB", size, color)
        ImageDraw.Draw(image).ellipse((size[0] * .3, size[1] * .3, size[0] * .6, size[1] * .7), outline=(180, 60, 40), width=8)
        return image.convert(mode)

    def saved(self, name, image, **options):
        path = self.tmp / name
        image.save(path, **options)
        return path

    def test_a_file_the_tool_did_not_make_is_never_replaced_or_moved(self):
        src = self.saved("src.png", self.note())
        tall = self.saved("tall.png", self.note((900, 2400)))
        pages = self.saved("pages.tif", self.note(), save_all=True, append_images=[self.note()])
        for name in ("mine.png", "mine.jpg"):
            mine = self.saved(name, self.note((300, 200), (10, 90, 160)))
            before = mine.read_bytes()
            for argv in (("fit", src), ("orient", src), ("fit", tall), ("fit", pages), ("orient", pages), ("shrink", src)):
                code, log = run(argv[0], str(argv[1]), "--out", str(mine))
                self.assertEqual(code, 2, f"{argv[0]} {argv[1].name}\n{log}")
                self.assertIn("已經有別的檔", log)
                self.assertEqual(mine.read_bytes(), before, argv)
        link = self.tmp / "link.png"
        link.symlink_to(self.tmp / "mine.png")
        self.assertEqual(run("orient", str(src), "--out", str(link))[0], 2)
        self.assertEqual(self.trashed, [], "連垃圾桶指令都不該查")
        self.assertEqual(list(self.tmp.glob("*.rejected*")) + list(self.tmp.glob(".*tmp")), [])

    def test_own_output_can_be_replaced_until_someone_edits_it(self):
        src = self.saved("src.png", self.note())
        exact = self.saved("exact.png", self.note((2560, 1440)))
        for command, source, name in (("fit", src, "a.png"), ("fit", src, "a.jpg"), ("fit", exact, "b.png"), ("orient", src, "c.png")):
            out = self.tmp / name
            for _ in range(2):
                code, log = run(command, str(source), "--out", str(out))
                self.assertEqual(code, 0, log)
            self.assertTrue(vns.is_own_output(out), name)
            with Image.open(out) as image:
                image.load()
            edited = bytearray(out.read_bytes())
            edited[len(edited) // 2] ^= 1
            out.write_bytes(edited)
            self.assertFalse(vns.is_own_output(out), name)
            self.assertEqual(run(command, str(source), "--out", str(out))[0], 2)
            self.assertEqual(out.read_bytes(), bytes(edited))
        self.assertFalse(vns.is_own_output(src))
        self.assertFalse(vns.is_own_output(self.tmp / "none.png"))

    def test_marking_twice_keeps_one_mark(self):
        src = self.saved("src.png", self.note((2560, 1440)))
        once, twice = self.tmp / "once.png", self.tmp / "twice.png"
        run("fit", str(src), "--out", str(once))
        run("fit", str(once), "--out", str(twice))
        self.assertEqual(once.read_bytes(), twice.read_bytes())
        self.assertEqual(vns.strip_mark(once.read_bytes()), src.read_bytes())

    def test_multi_page_source_moves_only_our_own_stale_output(self):
        src = self.saved("src.png", self.note())
        pages = self.saved("pages.tif", self.note(), save_all=True, append_images=[self.note()])
        out = self.tmp / "final.png"
        self.assertEqual(run("fit", str(src), "--out", str(out))[0], 0)
        code, log = run("fit", str(pages), "--out", str(out))
        self.assertEqual(code, 1, log)
        self.assertFalse(out.exists(), "留著的話 check 會對舊檔 PASS")
        self.assertTrue((self.tmp / "final.png.rejected").exists())

    def test_clearing_stale_output_skips_files_of_others(self):
        mine, src = self.saved("mine.png", self.note()), self.saved("src.png", self.note())
        self.assertIn("沒動", vns.discard_stale_output(mine, src))
        self.assertTrue(mine.exists())
        self.assertEqual(self.trashed, [])

    def test_wrong_option_leaves_our_own_output_alone(self):
        clear = Image.new("RGBA", (1672, 941), (0, 0, 0, 0))
        ImageDraw.Draw(clear).rectangle((200, 200, 900, 700), fill=(20, 20, 20, 255))
        src, out = self.saved("clear.png", clear), self.tmp / "final.jpg"
        self.assertEqual(run("fit", str(src), "--out", str(out), "--background", "#ffffff")[0], 0)
        self.assertEqual(run("fit", str(src), "--out", str(out))[0], 2)
        self.assertTrue(out.exists())

    def test_split_keeps_16_bit_pages_visible_and_replaces_nothing(self):
        gray = [self.note(mode="L").convert("I").point(lambda v: v * 256).convert("I;16"), self.note(color=(120, 120, 120), mode="L").convert("I").point(lambda v: v * 256).convert("I;16")]
        src = self.saved("掃描 16.tif", gray[0], save_all=True, append_images=gray[1:])
        taken = self.tmp / "掃描 16-page2.png"
        taken.write_bytes(b"mine")
        helper = SourceAndOutputTests()
        helper.run_printed(run("check", str(src))[1], "split")
        self.assertEqual(taken.read_bytes(), b"mine")
        self.assertFalse((self.tmp / "掃描 16-page1.png").exists(), "整組一起換名字，不和舊檔混在一起")
        for i, expected in ((1, 241), (2, 120)):
            with Image.open(self.tmp / f"掃描 16-2-page{i}.png") as page:
                low, high = page.convert("L").getextrema()
                self.assertLess(low, 130)
                self.assertAlmostEqual(page.convert("L").getpixel((5, 5)), expected, delta=3)
        code, log = run("split", str(src), "--out-dir", str(self.tmp / "pages"))
        self.assertEqual(code, 0, log)
        self.assertEqual(len(list((self.tmp / "pages").glob("*.png"))), 2)
        self.assertEqual(run("split", str(self.saved("one.png", self.note())))[0], 0)

    def test_split_pads_page_numbers_so_file_names_sort_in_page_order(self):
        def pages(count):  # 每頁的灰階就是頁碼 × 10，讀回來才知道是不是那一頁
            return [Image.new("L", (64, 36), i * 10) for i in range(1, count + 1)]
        twelve = pages(12)
        src = self.saved("十二頁.tif", twelve[0], save_all=True, append_images=twelve[1:])
        code, log = run("split", str(src))
        self.assertEqual(code, 0, log)
        names = sorted(p.name for p in self.tmp.glob("十二頁-page*.png"))
        self.assertEqual(names, [f"十二頁-page{i:02d}.png" for i in range(1, 13)])
        for order, name in enumerate(names, 1):
            with Image.open(self.tmp / name) as page:
                self.assertEqual(page.convert("L").getpixel((5, 5)), order * 10, name)
        self.assertIn("十二頁-page01.png", log)
        nine = pages(9)
        self.assertEqual(run("split", str(self.saved("九頁.tif", nine[0], save_all=True, append_images=nine[1:])))[0], 0)
        self.assertEqual(sorted(p.name for p in self.tmp.glob("九頁-page*.png")), [f"九頁-page{i}.png" for i in range(1, 10)])
        hundred = pages(100)
        self.assertEqual(run("split", str(self.saved("百頁.tif", hundred[0], save_all=True, append_images=hundred[1:])))[0], 0)
        names = sorted(p.name for p in self.tmp.glob("百頁-page*.png"))
        self.assertEqual((names[0], names[9], names[-1]), ("百頁-page001.png", "百頁-page010.png", "百頁-page100.png"))
        (self.tmp / "再拆-page07.png").write_bytes(b"mine")  # 補零後的檔名被佔用：整組換名字
        again = self.saved("再拆.tif", twelve[0], save_all=True, append_images=twelve[1:])
        self.assertEqual(run("split", str(again))[0], 0)
        self.assertEqual((self.tmp / "再拆-page07.png").read_bytes(), b"mine")
        self.assertEqual(len(list(self.tmp.glob("再拆-2-page??.png"))), 12)

    def test_split_does_not_mix_with_an_earlier_split_numbered_another_way(self):
        """先拆過 9 頁版（page1…9，不補零），同名的檔換成 12 頁再拆：舊檔也算撞名，整組換名字。"""
        def pages(count):
            return [Image.new("L", (64, 36), i * 10) for i in range(1, count + 1)]
        nine, twelve = pages(9), pages(12)
        self.assertEqual(run("split", str(self.saved("doc.tif", nine[0], save_all=True, append_images=nine[1:])))[0], 0)
        old = sorted(p.name for p in self.tmp.glob("doc-page*.png"))
        self.assertEqual(old, [f"doc-page{i}.png" for i in range(1, 10)])
        code, log = run("split", str(self.saved("doc.tif", twelve[0], save_all=True, append_images=twelve[1:])))
        self.assertEqual(code, 0, log)
        self.assertEqual(sorted(p.name for p in self.tmp.glob("doc-page*.png")), old)           # 舊的一組原封不動，沒有混進新頁
        self.assertEqual(sorted(p.name for p in self.tmp.glob("doc-2-page*.png")), [f"doc-2-page{i:02d}.png" for i in range(1, 13)])
        # 反過來也一樣：有補零的舊檔在，拆 9 頁版不會寫出 page1…9 混進去
        self.assertEqual(run("split", str(self.saved("doc.tif", nine[0], save_all=True, append_images=nine[1:])))[0], 0)
        self.assertEqual(sorted(p.name for p in self.tmp.glob("doc-3-page*.png")), [f"doc-3-page{i}.png" for i in range(1, 10)])
        # 別的檔名開頭相同但不是頁碼的檔不算：doc-pageA.png、doc-page-notes.png
        (self.tmp / "other-pageA.png").write_bytes(b"x")
        self.assertEqual(run("split", str(self.saved("other.tif", nine[0], save_all=True, append_images=nine[1:])))[0], 0)
        self.assertEqual(len(list(self.tmp.glob("other-page?.png"))), 10)

    def test_split_applies_each_page_orientation(self):
        pages = [self.note((400, 200)), self.note((400, 200))]
        src = self.saved("turned.tif", pages[0], save_all=True, append_images=pages[1:], tiffinfo={274: 6})
        self.assertEqual(run("split", str(src))[0], 0)
        with Image.open(self.tmp / "turned-page1.png") as page:
            self.assertEqual(page.size, (200, 400))

    def test_shrink_reads_what_the_others_cannot_and_picks_a_free_name(self):
        src = self.saved("照片 大.png", self.note((400, 225)))
        taken = self.tmp / "照片 大-small.jpg"
        taken.write_bytes(b"mine")
        with mock.patch.object(Image, "MAX_IMAGE_PIXELS", 1000), mock.patch.object(vns, "SHRINK_SIDE", 100):
            code, log = run("shrink", str(src))
            self.assertEqual(code, 0, log)
            self.assertEqual(Image.MAX_IMAGE_PIXELS, 1000, "只在 shrink 裡放寬上限")
            with mock.patch.object(vns, "SHRINK_LIMIT", 100):
                self.assertEqual(run("shrink", str(src))[0], 2)
        self.assertEqual(taken.read_bytes(), b"mine")
        with Image.open(self.tmp / "照片 大-small-2.jpg") as small:
            self.assertEqual(small.size, (100, 56))
        self.assertEqual(run("shrink", str(src), "--out", str(src))[0], 2)

    def test_shrink_never_turns_transparency_black(self):
        ink = Image.new("RGBA", (400, 225), (0, 0, 0, 0))
        ImageDraw.Draw(ink).line((20, 20, 300, 200), fill=(0, 0, 0, 255), width=6)
        src = self.saved("ink.png", ink)
        code, log = run("shrink", str(src), "--out", str(self.tmp / "ink.jpg"))
        self.assertEqual(code, 2, log)
        self.assertIn(".png", log)
        self.assertFalse((self.tmp / "ink.jpg").exists())
        self.assertEqual(run("shrink", str(src))[0], 0)
        with Image.open(self.tmp / "ink-small.png") as small:
            self.assertEqual(small.getchannel("A").getextrema(), (0, 255))
        self.assertEqual(run("shrink", str(src), "--out", str(self.tmp / "named.png"))[0], 0)

    def test_a_file_that_appears_while_drawing_is_not_replaced(self):
        src = self.saved("src.png", self.note())
        for command, argv in (("fit", ["--out"]), ("orient", ["--out"]), ("shrink", ["--out"])):
            out = self.tmp / f"{command}-late.png"
            real = vns.add_mark

            def appear(data, out=out):
                out.write_bytes(b"mine")
                return real(data)
            with mock.patch.object(vns, "add_mark", appear):
                code, log = run(command, str(src), *argv, str(out))
            self.assertEqual(code, 2, log)
            self.assertIn("途中出現了別的檔", log)
            self.assertEqual(out.read_bytes(), b"mine")
        self.assertEqual(list(self.tmp.glob(".*tmp")), [])

    def test_split_says_what_is_wrong_and_writes_all_pages_or_none(self):
        pages = [self.note((400, 225)), self.note((400, 225)), self.note((400, 225))]
        src = self.saved("pages.tif", pages[0], save_all=True, append_images=pages[1:], compression="tiff_lzw")
        blocker = self.tmp / "file-not-folder"
        blocker.write_text("x")
        for place in (blocker, blocker / "sub", blocker / "sub" / "deeper"):
            code, log = run("split", str(src), "--out-dir", str(place))
            self.assertEqual(code, 2, log)
            self.assertIn(f"{blocker} 是檔案，不是資料夾", log)
            self.assertNotIn("損毀", log)
        self.assertEqual(run("split", str(src), "--out-dir", str(self.tmp / "new" / "sub"))[0], 0)
        real_open = vns.open_image

        @vns.contextmanager
        def last_page_broken(path):
            with real_open(path) as image:
                load = image.load

                def checked():
                    if image.tell() == 2:
                        raise OSError("image file is truncated")
                    return load()
                image.load = checked
                yield image
        with mock.patch.object(vns, "open_image", last_page_broken):
            code, log = run("split", str(src))
        self.assertEqual(code, 2, log)
        self.assertIn("第 3 頁讀不出來", log)
        self.assertIn("一頁都沒有寫出", log)
        self.assertEqual(list(self.tmp.glob("*-page*.png")), [])
        self.assertEqual(run("split", str(src))[0], 0)
        self.assertEqual(len(list(self.tmp.glob("pages-page*.png"))), 3)

    def test_output_that_cannot_be_written_is_one_error_line(self):
        src = self.saved("src.png", self.note())
        (self.tmp / "folder.png").mkdir()
        locked = self.tmp / "locked"
        locked.mkdir()
        locked.chmod(0o500)
        self.addCleanup(locked.chmod, 0o700)
        for out, words in ((self.tmp / "folder.png", "是資料夾"), (locked / "x.png", "權限"), (locked / "deep" / "x.png", "權限"), (src / "x.png", "不是資料夾")):
            for command in ("fit", "orient"):
                code, log = run(command, str(src), "--out", str(out))
                self.assertEqual(code, 2, log)
                self.assertIn("ERROR", log)
                self.assertIn(words, log)
        with mock.patch.object(vns.os, "replace", side_effect=OSError(28, "No space left on device")):
            code, log = run("fit", str(src), "--out", str(self.tmp / "full.png"))
        self.assertEqual(code, 2, log)
        self.assertIn("No space left", log)
        self.assertEqual(list(self.tmp.glob(".*tmp")), [], "暫存檔要清掉")

    def test_colour_profiles_match_the_pixels_they_travel_with(self):
        try:
            from PIL import ImageCms
        except ImportError:
            self.skipTest("這個 Pillow 沒有色彩管理")
        srgb = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
        rgb = self.saved("rgb.png", self.note(), icc_profile=srgb)
        cmyk = self.saved("cmyk.jpg", self.note(mode="CMYK"), icc_profile=srgb)   # 描述檔和色彩模式不合：照一般方式轉
        gray = self.saved("gray.jpg", self.note(mode="L"), icc_profile=srgb)
        for src, kept in ((rgb, True), (cmyk, False), (gray, False)):
            for command in ("fit", "orient"):
                out = self.tmp / f"{command}-{src.stem}.png"
                code, log = run(command, str(src), "--out", str(out))
                self.assertEqual(code, 0, log)
                with Image.open(out) as image:
                    self.assertEqual(image.mode, "RGB")
                    self.assertEqual(image.info.get("icc_profile") == srgb, kept, out.name)
                    self.assertEqual("icc_profile" in image.info, kept, out.name)

    def test_avif_is_read_by_pillow_itself_and_named_correctly(self):
        fake = self.tmp / "photo.avif"
        fake.write_bytes(b"\x00\x00\x00\x18ftypavif" + b"\x00" * 64)
        with mock.patch.object(vns, "_register_heif", return_value=False), mock.patch.object(vns.shutil, "which", return_value=None):
            _, log = run("orient", str(fake), "--out", str(self.tmp / "x.png"))
            self.assertIn("AVIF", log)
            self.assertNotIn("HEIC", log)
            try:
                real = self.saved("real.avif", self.note())
            except (KeyError, ValueError, OSError):
                self.skipTest("這個 Pillow 不能寫 AVIF")
            code, log = run("orient", str(real), "--out", str(self.tmp / "y.png"))
            self.assertEqual(code, 0, log)

    def test_photoshop_layers_are_not_pages(self):
        layered = self.note()
        layered.format, layered.n_frames = "PSD", 3
        self.assertIsNone(vns.multi_frame_problem(layered, self.tmp / "a.psd", also_ok=("PSD",)))
        self.assertIn("3 格", vns.multi_frame_problem(layered, self.tmp / "a.psd"))
        src = self.saved("a.psd.png", self.note())

        @vns.contextmanager
        def opened(path):
            yield layered
        with mock.patch.object(vns, "open_image", opened):
            code, log = run("orient", str(src), "--out", str(self.tmp / "psd.png"))
        self.assertEqual(code, 0, log)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_TESTS_TEST_VISUAL_NOTE_SIZE_PY_BD08CE549F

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
  printf '%s\n' "visual-note-generator：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "visual-note-generator：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "visual-note-generator：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "visual-note-generator：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/visual-note-generator/SKILL.md" && echo "visual-note-generator installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->

## 驗證

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-creator/scripts/quick_validate.py" \
  "${CODEX_HOME:-$HOME/.codex}/skills/visual-note-generator"

test -f "${CODEX_HOME:-$HOME/.codex}/skills/visual-note-generator/SKILL.md"
test -f "${CODEX_HOME:-$HOME/.codex}/skills/visual-note-generator/agents/openai.yaml"
test -f "${CODEX_HOME:-$HOME/.codex}/skills/visual-note-generator/references/default-style-profile.yaml"
test -f "${CODEX_HOME:-$HOME/.codex}/skills/visual-note-generator/references/generation-guardrails.md"
test -f "${CODEX_HOME:-$HOME/.codex}/skills/visual-note-generator/references/style-profile-guide.md"
test -f "${CODEX_HOME:-$HOME/.codex}/skills/visual-note-generator/references/style-profile-template.yaml"
test -f "${CODEX_HOME:-$HOME/.codex}/skills/visual-note-generator/references/workflow-contract.md"
```

更新全域 Skill 後，對 Codex、Claude、AntiGravity 分別開新對話或重載原生入口，讓 metadata 重新載入。
