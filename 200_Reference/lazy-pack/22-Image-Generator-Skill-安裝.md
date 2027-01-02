# 22-Image-Generator-Skill-安裝

> 版本：2026-09-02 三 Agent 共用版
> 用途：建立 `image-generator` 全域 skill，讓使用者用自然語句在 Codex、Claude、AntiGravity 裡生圖、修圖、寫圖像提示與整理圖片資產。
> 成品：下載者可直接使用本文文末「內建 Skill 完整安裝內容」建立 `{{SYNC_ROOT}}/skills/image-generator/`；預設優先當前 Agent 的原生生圖通道，缺少時再使用已核准 API／CLI／手動 fallback。

## 來源與歷史紀錄

- 初次同步日期：2026-05-25。
- 來源文件：`08-用Image Gen Skill在Codex生圖.md`。
- 三 Agent 共用全域 skill：`{{SYNC_ROOT}}/skills/image-generator/SKILL.md`。
- 這版定位：以當前 Agent 的原生 image generation capability 作為一般生圖與修圖入口；若該 Agent 沒有原生通道，依序改走已核准 API／CLI／手動流程。
- 2026-09-02：Concept Card 改採 DNA 優先交棒：四道確認（DNA、DNA 合併方案與比例、內容示意、中文最終 Prompt）完成後，才可正式生圖；內容示意一律是已選方案的單張樣本。

## 這版和來源文件的差異

| 項目 | 三 Agent 共用版調整 |
|---|---|
| 1 | 將來源工具路徑、命令與 frontmatter 假設轉成共用核心及三個 Agent adapter。 |
| 2 | 不預設要求 `OPENAI_API_KEY`；一般生圖、修圖與提示設計先走當前 Agent 的原生影像生成能力。 |
| 3 | 使用可攜式路徑 `{{SYNC_ROOT}}/skills/image-generator/`，不寫入個人電腦絕對路徑。 |
| 4 | 把新手教學整理成可由三 Agent 觸發的共用 workflow 與 reference 文件。 |

## 安裝方式

1. 打開本文文末「內建 Skill 完整安裝內容」。
2. 把整段安裝腳本複製到自己的環境執行。
3. 執行前先把 `{{SYNC_ROOT}}` 替換成自己的共用技能母資料夾（README 設定表）。要用正式圖的確認關卡（`--approval`）時，另外安裝 [[43-Visual-Prompt-Kit-Skill-安裝]] 與 [[34-Python-Tools-全域工具包安裝]]（部分驗證要 PyYAML）。
4. 安裝後依 Item 16 確認三 Agent 原生入口，分別重載 skill 清單。

## 驗證

```bash
test -f "{{SYNC_ROOT}}/skills/image-generator/SKILL.md" && echo "image-generator SKILL.md ok"
test -f "{{SYNC_ROOT}}/skills/image-generator/references/imagegen-codex-workflow.md" && echo "image-generator reference ok"
test -f "{{SYNC_ROOT}}/skills/image-generator/scripts/codex_image.py" && echo "image-generator scripts ok"
cd "{{SYNC_ROOT}}/skills/image-generator" && python-tools-python -m unittest discover -s tests
```

合理結果是每一行都顯示 `ok`，測試最後是 `OK`（沒裝 Item 43 時會略過 3 條；測試用假的生圖程式，不會用到額度）。

## 使用方式

安裝後可用下列語句觸發：

- 「使用 image-generator 幫我生成一張教學封面圖」
- 「幫我畫一張 16:9 的數學闖關遊戲背景圖」
- 「幫我把這張圖改成 YouTube 縮圖風格」
- 「幫我寫一段適合 Codex 生圖的提示詞」
- 「生成一個透明背景的課程徽章素材」

觸發語意包含：image-generator、generate image、生圖、修圖、圖片編輯、圖像提示、封面、插圖、角色、背景、透明背景素材、縮圖、漫畫分鏡、教學圖片。

## 預設工作流程

1. 判斷任務是生圖、修圖、提示詞撰寫，還是圖片資產整理。
2. 擷取用途、比例、主體、場景、風格、色彩、文字需求與限制。
3. 一般情況直接使用當前 Agent 的原生 image generation capability；缺少時才走已核准 fallback，不要無故要求使用者設定 API key。
4. 預設建議圖片不要含文字；重要文字後續用簡報、HTML、Canva 或其他編輯工具加入。
5. 若使用者指定專案或 Obsidian 位置，完成後才回報實際檔案路徑。

## 踩坑紀錄

### 1. 不要把 API key 當成新手必備

當前 Agent 的原生生圖和外部 API 是兩條路。一般生圖、修圖、教材視覺與圖片提示先用原生能力；只有缺少原生通道、大量批次、自動化或成本追蹤需求才考慮已核准 API／CLI。

### 2. 不要把來源工具專屬路徑帶進共用核心

正式版使用三 Agent 共用主版本 `{{SYNC_ROOT}}/skills/image-generator/`。來源工具命令或 metadata 改寫為共用規則與各 Agent adapter。

### 3. 圖中文字通常要保守

若圖片需要標題、按鈕字或精準中文，優先生成「無文字」視覺，再用簡報、HTML、Canva 或其他工具加文字。

## 最終檢查清單

- [ ] `{{SYNC_ROOT}}/skills/image-generator/SKILL.md` 存在。
- [ ] `{{SYNC_ROOT}}/skills/image-generator/references/imagegen-codex-workflow.md` 存在。
- [ ] `scripts/` 與 `tests/` 存在，測試通過。
- [ ] package 共用核心沒有來源工具專屬路徑、單一 Agent frontmatter 或無條件 API key 要求。
- [ ] Codex、Claude、AntiGravity 重載後，都可用 `image-generator`、生圖、修圖或圖片提示相關語句觸發。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`image-generator`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- image-generator ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "image-generator：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "image-generator：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/image-generator"
lazypack_backup=""
lazypack_shipped='SKILL.md
references/ai-image-record.md
references/concept-card-generation.md
references/high-density-knowledge-card.md
references/imagegen-codex-workflow.md
references/series-consistency.md
references/visual-prompt-kit-preview-generation.md
scripts/ai_image_record.py
scripts/codex_image.py
scripts/validate_high_density_knowledge_card_plan.py
scripts/validate_image_aspect.py
tests/test_sample_wording.py
tests/test_scripts.py'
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
    printf '%s\n' "image-generator：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/image-generator.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "image-generator：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/image-generator.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "image-generator：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "image-generator：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "image-generator：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/image-generator"
# image-generator/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/image-generator/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/image-generator/SKILL.md" <<'AGENT_LAZYPACK_IMAGE_GENERATOR_SKILL_MD_0E95F5A366'
---
name: image-generator
description: "觸發：生圖、修圖、圖像提示、教學圖片、封面、插圖、角色、背景、去背素材、縮圖、漫畫分格。"
metadata:
  short-description: Generate and edit images across three agents
  version: "1.0.7"
  last-updated: "2027-01-02"
---

# Image Generator

Use this skill as the shared image-generation workflow for Codex, Claude, and
AntiGravity. It is a lightweight front door to the active agent's native image
capability or an approved shared fallback, not an automatic API-key setup.

## 個人風格優先序

- 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
- 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。
- 要畫進圖裡的中文字（標題、標籤、對白），寫進提示詞前先在中文和英文、數字之間補一個半形空白（「用 AI 備課」「第 3 步」）；使用者指定逐字的字不改，提示詞裡給模型看的英文描述不適用。
- 生圖時把風格檔的顏色寫成 Colors 欄的色名描述（例如「深藍主色、淺灰底」），不把色碼表整段貼進提示詞；風格檔沒有生圖用得上的項目就用本技能預設。
- 例外：選了風格庫裡的風格時，整張照該風格（`core-rules.md`〈個人風格優先序〉的例外）；沒選風格時才照上面的順序。

## Core Rule

- For ordinary image creation, style exploration, or image editing, use the
  active agent's native image generation capability when it is available.
- Do not ask the user to set `OPENAI_API_KEY` for normal image work.
- Do not create API scripts, billing setup, batch-generation workflows, or CLI
  routes unless the user explicitly asks for API automation.
- Keep the shared package under `{{SYNC_ROOT}}/skills/image-generator`; native
  metadata or commands belong only in the corresponding Agent adapter.
- Switching engines is the user's call (decided 2026-11-27): when the engine
  in use (the native tool, Codex or Gemini) is limited, for example the quota is
  used up, the login has lapsed or a safety check blocks it, stop and ask before
  using the next one (Gemini, local Qwen, or the Codex CLI route). Say why it
  failed and when it recovers, and offer: wait, allow the next engine, or (when
  blocked) rewrite the picture. The user may agree in advance for one long
  unattended job; that agreement covers that job only.
- Exception: on an Apple Silicon Mac where `media-asset-kit`'s `qwenedit`
  component is installed, the local edit route below is an approved shared
  route. It needs no API key and never uploads the image.
- Exception: the Codex and Gemini CLI route below (`scripts/codex_image.py`:
  Codex's own built-in image_gen through `codex exec` first, AntiGravity's
  built-in Gemini image model through `agy -p` second) is an approved shared
  route for an agent without a native image tool. It uses the user's ChatGPT
  or AntiGravity plan, needs no API key, and uploads the prompt and any
  reference images to OpenAI or Google.
- Exception: on an Apple Silicon Mac where `media-asset-kit`'s `qwenimage`
  component is installed, the local text-to-image route below is an approved
  shared route (Qwen-Image 2.1, non-commercial licence, nothing uploaded).

## Agent Execution Notes

- Shared steps: use the same visual brief, source images, safety rules, output
  format, placement path, and acceptance criteria.
- Codex adapter: use the active native image generation/editing tool. Do not
  require the user to select a model name or configure an API key for this
  route. When it is limited, ask before using Gemini or local Qwen.
- Claude adapter: use Claude's native image-capable tool when exposed. Without
  one, new images and edits go through the Codex and Gemini CLI route below:
  Codex first; Gemini, then local Qwen as the last fallback, only after the
  user agrees. That fallback order is for images that may be uploaded.
  An image that must not be uploaded never enters that route: it goes straight
  to the local edit route (existing image) or the local text-to-image route
  (new image), and when this machine has neither, stop and tell the user
  (see 〈本機改圖〉). Only for uploadable images with no CLI at all, use the
  approved shared image CLI/API or browser/manual route.
- AntiGravity adapter: use AntiGravity's native image tool (`generate_image`, with
  its default model); when it is unavailable or limited, ask before
  using the Codex and Gemini CLI route below or local Qwen.
- Fallback: ask before enabling a paid/API route; if no generation route is
  authorized, deliver the final prompt and exact placement/verification steps.
- Verification: confirm subject fidelity, dimensions/aspect ratio, text policy,
  requested edits, file readability, and final placement identically.

## 共用個人資產

產出使用者個人或品牌用途的圖像時，先查 `{{SYNC_ROOT}}/knowledge/個人資產索引.md`，
讀其中列出的視覺識別指標檔取得目前的視覺識別與角色資產（沒有這份索引就跳過）；一般性、非品牌的生圖需求不需要載入。
怎麼分：會掛使用者的名字、頻道或課程品牌對外的（封面、宣傳圖、頭像、角色）才算；課堂內部用的一般教材插圖不算。

## When To Use

Use this skill when the user asks for:

- new images, illustrations, covers, thumbnails, backgrounds, teaching visuals,
  game assets, badges, icons, comics, storyboards, or social visuals;
- edits to an attached or referenced image, such as restyling, changing the
  background, adjusting composition, creating variants, or making transparent
  assets;
- image prompts for later generation;
- guidance on where generated images should be saved or copied inside a project,
  Obsidian vault, slide deck, website, or asset folder.

If the request is really a deterministic diagram, chart, UI mockup, PowerPoint
layout, SVG icon, or code-native canvas element, decide whether a code/vector
tool is more appropriate before using image generation.

### Layouts that will keep being revised go to an editable skill

A generated image is one flat picture: asking for "the same, but fix this word" redraws all of
it, so the typo goes away and a face, a colour or another word changes instead. When the piece
is a layout the user will keep adjusting, do not answer each request with another generation.

Route it when any of these holds:

- the text has to be exactly right (names, dates, numbers, a title someone will proofread), or
  there is more of it than a short headline;
- the user is likely to come back with 改字、換色、搬位置、換一張圖 after seeing it (covers,
  posters, cards, event pages, one-page summaries);
- it is already the second request to fix wording or spacing on the same generated image.

| The piece is | Use |
| :-- | :-- |
| Social cards, carousels, quote cards | `social-cards` |
| Slides | `soil-general-deck` (editable .pptx) or `soil-html-deck` |
| A web page for an event, course or product | `landing-page` |
| A one-page comparison, summary or report | `report-page` |

Two cases stay here: one cover or title picture for a deck (not the deck) is made as a text-free
base and the title is added in the slide tool; a carousel is generated only when
`visual-prompt-kit` hands it over with its approval log (`--approval carousel:…`).

Those outputs keep every text block, colour and picture separately editable. Image generation
still has two jobs in such a piece: exploring directions before the layout is chosen, and the
text-free base picture that the editable layout places. Say which of the two an image is when
handing it over, and tell the user once, in one sentence, why the layout is moving to the other
skill. A user who explicitly wants a single generated picture with the text baked in still gets
it; mention that later wording changes mean a redraw.

Which wins when both this section and a baked-in-text workflow below fit (concept cards,
〈全文章最高密度知識圖卡〉): the user's explicit request for a generated card wins for the first
version, and that workflow's verbatim-text checks apply. This section takes over when the user
did not ask for a generated picture by name, or when the same card comes back a second time
for wording or spacing: stop regenerating and move it to the editable skill in the table.

## Workflow

1. Identify the output intent: image generation, image editing, prompt writing,
   or asset placement.
2. Extract the minimum useful prompt fields:
   - purpose;
   - aspect ratio or target size;
   - subject and scene;
   - style;
   - colors;
   - text policy;
   - constraints and exclusions.
3. If enough information is present, generate or edit directly. Ask a short
   clarification only when the missing detail changes the output materially.
   No style given (decided 2027-01-02): **generate one picture straight away**
   in the style that best fits the stated purpose, and say in one line which
   style you picked. Do not ask about style first and do not open with samples.
   Samples are the second step, only after the user has seen a picture and says
   the taste is off without being able to name what they want (不對味、不是這個
   感覺、換個風格看看): say first that three or four samples will use three or
   four generations, and **wait for the user's yes before generating any of
   them** (先講會用掉幾次，等使用者點頭才生; only a user who asked for several
   styles themselves needs no second yes: state the count and go on). Then make
   three (at most four) clearly different ones, let the user pick, and redo the
   chosen one as the final. A user who names the
   change ("warmer", "flat, not 3D") gets one regenerated picture, not samples.
   Sample size, the sentence to say and where samples go:
   `references/imagegen-codex-workflow.md` (Taste Samples).
4. Prefer "no text" for images unless the user explicitly needs text in the
   image. Important text is usually better added later in slides, HTML, Canva,
   or another editor.
5. After generation, report the useful result and any local path or project
   placement action that was actually completed. When the user named no place
   to save (and `--out` needs one), use the project's task package from
   `references/imagegen-codex-workflow.md` (Project Placement) and say where it went.
6. An AI image that goes into a deliverable gets a record next to it (engine,
   prompt, references): read `references/ai-image-record.md`. A set of images that
   must look alike (deck pages, carousel, infographic zone plates) also follows
   `references/series-consistency.md` for the style reference, size and engine
   switches.

### Visual Prompt Kit｜Landing Page 圖卡

當上游 `visual-prompt-kit` 交出 Landing Page 圖卡的圖面示意或正式生圖時，先讀任務的
`visual-dna.yaml` 與對應 brief。這條路徑的目的不是把每張圖片重新設計一次，而是讓 Hero、
痛點、成果與流程圖在不同尺寸中保持同一個已確認的 Style Library DNA。

- **圖面示意**：只接收最高優先區塊的已選風格示意。`style.source=library` 時，先執行
  `python-tools-python {{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_visual_dna.py --library <styles.yaml> visual-dna.yaml`；未 PASS、缺少完整
  `style.library_record` 或缺少逐字 `style.reference_prompt` 時，不得生成。
- **正式生圖**：先執行 `python3 {{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_landing_page_approvals.py briefs/landing-page-approval-log.md`
  驗證四道確認，再執行相同的 DNA 驗證。僅接收每張都完整展開的 Prompt Stack，不能接受
  「同上 DNA」或只有 YAML 路徑的交棒。Claude 走 `codex_image.py` 時每張都加
  `--approval landing-page:briefs/landing-page-approval-log.md --style-library <styles.yaml>`，確認紀錄與 DNA 驗證都由腳本在
  呼叫引擎前跑（見〈Codex 與 Gemini CLI 生圖〉的核准閘門）。
- **每張 Prompt Stack** 必須具備：固定 Visual DNA 前綴（原始 `reference_prompt`、配色、字體、
  構圖與人物策略）／本張內容與佈局／固定風格與否定後綴（來源 `chars`、語言否定提示與共用禁項）。
  前綴與後綴必須逐張完全一致；中段才可隨區塊功能、比例和具體視覺錨點改變。
- **驗收**：回傳實際像素尺寸，逐張檢查比例、核准文字白名單、具體視覺錨點、完整 DNA 前後綴與
  無假文字。任一張偏離時，只重生該張，不裁切、拉伸或用下一張的風格覆蓋它。

生圖照〈Agent Execution Notes〉各 Agent 的路線（Claude 沒有內建生圖工具時，就是下方〈Codex 與 Gemini CLI 生圖〉）；
不因驗證需求另開 API 或新 provider，換引擎照〈Core Rule〉先問。

### Visual Prompt Kit｜圖面示意（所有圖卡共用）

除 Concept Card 外，所有由 `visual-prompt-kit` 交出的圖卡都先依
`references/visual-prompt-kit-preview-generation.md` 生成圖面示意：路徑 1／2／參考圖是 1 張、
路徑 3 是 3 張。示意只寫入 drafts，必須沿用已確認內容、比例、文字白名單與暫定 DNA，不能當成
正式圖或直接放進 Archive。使用者確認後，正式圖仍依最終 Prompt 重新生成。Concept Card 不走這個圖面示意
路徑：它先確認 DNA、DNA 合併方案與比例、中文格式化最終 Prompt，然後才單次生成正式圖。

### Visual Prompt Kit｜Concept Card（可選比例）

當上游 `visual-prompt-kit` 交出「Concept Card 正式生圖」時，這不是一般封面或長內容知識圖卡。
它只生成 **1 張使用者已確認比例的極簡手繪概念圖卡**，必須保持一個核心命題、單一視覺隱喻與大量留白。

開始前必須檢查交接包中的 `briefs/concept-card-approval-log.md`，並執行：

```text
python3 {{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_concept_card_approvals.py \
  briefs/concept-card-approval-log.md
```

只有 `PASS` 才能啟動原生生圖；缺少交接包、三道確認未完成，或 `person.mode` 不是 `none` 時，
停止並回到上游確認流程。Claude 走 `codex_image.py` 時一律加
`--approval concept-card:briefs/concept-card-approval-log.md`，腳本會在呼叫引擎前再跑一次這個驗證器，連同 DNA 驗證
（`--placement concept-card`）與方案驗證。不得用未確認的提案或其他 Concept Card 的內容代替。

交接包必須包含 `visual-dna.yaml`、已確認的 `briefs/concept-card-proposals.md`、唯一的
`briefs/concept-card-final.md`、圖中文字白名單、目標比例和指定輸出路徑。最終 Prompt 必須依同一份 DNA、
選定方案、比例與文字腳本完成確認，且不另產生內容示意。這條路徑是「文字例外」：主標、副標與最多三個必要標籤必須依白名單
逐字生成，不能因一般圖片的無文字偏好而移除或自行改寫；其他文字一律排除。

若 Concept Card 選定 Style Library，先以 `validate_visual_dna.py --placement concept-card` 驗證。
原始 `style.reference_prompt` 與完整 `style.library_record` 是稽核資料，生圖只使用
`style.resolved_design` 的有效風格描述、保留特徵與硬性排除；不得把相互衝突的原始風格特徵
直接送入 Prompt，再用後段文字嘗試覆寫。

生成後必須驗收：實際像素符合 `composition.aspect_ratio`、白名單以外的文字不存在、沒有任何人物／人臉／手部／剪影／人形
輪廓、沒有多欄資訊圖或複雜流程圖，且遮住文字後仍能看懂物件、動作與結果。任何一項失敗時，
只針對失敗項重生，不得裁切、拉伸或靜默交付。完整交接與驗收規格見
`references/concept-card-generation.md`。

### 全文章最高密度知識圖卡（9:16）

當使用者提供完整文章並明確要求「知識圖卡」、「盡量全部包含」或「最高密度」時，預設是
**單張 9:16 直式深度知識圖卡**，不是只放標題、金句與三個摘要的語錄卡。若使用者已指定
風格，直接沿用；未指定時才由上游 `visual-prompt-kit` 完成風格選擇。請求直接落在本技能時一樣先轉
`visual-prompt-kit`：已指定風格只省掉選風格那一步，確認紀錄與 `visual-dna.yaml` 仍然要有，核准閘門跳不過。
只有題目、沒有文章時先問內容從哪裡來（貼文章，或同意由 Agent 寫一份文字先給使用者看過），不從記憶補料直接生圖。

與〈Layouts that will keep being revised go to an editable skill〉的先後：使用者明確點名要生成的
知識圖卡時，第一版走本節；交付時說一句「之後改字要整張重畫」。同一張卡第二次回來改字或調
間距，或使用者沒有點名要生圖、只說要一張字很多的卡，就照那一節改走可編輯的技能，不再重生。

生成前必須先建立可讀的內容覆蓋計畫，至少涵蓋原文中實際存在的：

1. 故事或問題情境；
2. 原因、心理機制或矛盾；
3. 核心框架、判斷法或關鍵區辨；
4. 行動方法、步驟或資源；
5. 結論或核心金句。

不可因插畫美感把其中任何一類縮成一句泛泛摘要。把所有會出現在卡上的文字以逐字清單放進
Prompt；插畫、分隔線、箭頭與小圖示只服務於閱讀順序，不得覆蓋、擠壓或取代知識文字。
先執行 `python3 {{SYNC_ROOT}}/skills/image-generator/scripts/validate_high_density_knowledge_card_plan.py briefs/knowledge-card-content.md` 驗證計畫。接著依共同流程產出
路徑 1／2／參考圖的 1 張、或路徑 3 的 3 張 9:16 圖面示意；使用者確認後才接受完整 Prompt。
正式生圖前另執行
`python3 {{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_high_density_knowledge_card_approvals.py briefs/knowledge-card-approval-log.md`（Claude 走 `codex_image.py` 時加
`--approval high-density-knowledge-card:briefs/knowledge-card-approval-log.md`，計畫、DNA 與確認紀錄會一起驗）。計畫驗證器分兩級：缺少、空白或太短的區塊與欄位（五類各至少 4 個字）、範本原句、`{…}` 裡有中文（`{標題}`、`1. {步驟一}`，不論在哪一行）、整個值只有 `{name}`、`[副標]` 這種佔位、「目標比例」沒寫 9:16、閱讀順序少於 6 個字、驗收沒提五類或故事，會擋下（結束碼 1）；「待補」「TODO」「○○○」、步驟後面空白、`{正面, 反面}`、整個值都在 `[ ]` 裡這類只是看起來沒寫完的，印 `WARN` 不擋，走 `--approval` 時也會原樣印出。五類裡超過半數（三類以上）寫「原文無此類」也印 `WARN`，`PASS` 那一行會寫實際有幾類有內容：這時先問使用者要照做還是改做別種圖卡，不直接生圖。看到 `WARN` 要逐行確認，真的沒寫完就補完再生圖。
示意只能放 drafts，正式圖必須重新生成。

生成後依序檢查：文章五類內容是否真的都被呈現、逐字文本是否可讀且無憑空增寫、只有明列的
外語點綴文字、沒有敘事頁碼／Logo／浮水印，及實際像素是否符合目標比例。目標為 9:16 時，
使用 `python3 {{SYNC_ROOT}}/skills/image-generator/scripts/validate_image_aspect.py --ratio 9:16 <image.png>`；不通過時只重生失敗成品，
不得裁切、拉伸或靜默交付。

三個 Agent 共用同一份內容覆蓋計畫、Prompt 與驗收結果：Codex 使用原生 image tool；Claude
沒有內建生圖工具，走〈Codex 與 Gemini CLI 生圖〉（正式圖與圖面示意的完整指令、最終提示詞檔名見
`references/high-density-knowledge-card.md`〈Claude 的指令〉；正式圖一定帶 `--approval`，兩種都帶 `--size 1080x1920`，
不加 `--size` 時尺寸由 Codex 決定，偶爾是 2:3，過不了上面的 9:16 驗證）；AntiGravity 使用其原生 image tool。換到下一個引擎前照〈Core Rule〉先問使用者。
工具不同不改變文字覆蓋、比例與驗收契約。

## Prompt Template

Describe the picture in English (engines follow it more steadily); give any text that must appear
in the image verbatim, in the language it will be read in.

```text
Generate an image:
Purpose:
Aspect ratio:
Subject:
Scene:
Style:
Colors:
Text:
Constraints:
```

## Editing Images

When the user provides or references an image:

- preserve the user-specified subject, identity, composition, or object if they
  ask to keep it;
- state the intended edit in the prompt rather than rewriting the whole image
  from scratch;
- when the edit asked for is to wording or layout inside a generated picture and it is not
  the first such request, stop and use the routing above instead of generating again;
- for transparent-background assets, write "transparent background" in the prompt
  (Codex's image tool has a switch for it) and save as PNG or WebP; request a clean
  isolated subject and avoid complex semi-transparent edges when possible;
- if the user needs project assets, copy or move the final file only when a
  concrete destination is requested and available.

### 本機改圖（Apple Silicon Mac）

Apple Silicon Mac（統一記憶體 48GB 以上）裝了 `media-asset-kit` 的 `qwenedit` 元件時，可以在本機用
Qwen-Image-Edit-2511 照中文指令改圖（2026-11-26 決定接入）。圖與指令都不離開這台電腦。

什麼時候走這條：

- Agent 沒有內建改圖工具（例如 Claude Code），使用者要改一張現有的圖；
- 圖不能上傳：學生、家人或客戶的照片、含個資或未公開的素材；
- 使用者點名要本機改。

不走這條：從文字生成新圖（這條只改現有的圖）；Agent 有內建工具、圖也不私密時，照〈Core Rule〉用內建工具。
這台沒裝或記憶體不夠時，不替使用者下載模型；接下來看圖能不能上傳：

- 圖可以上傳（不私密、不含個資）：回到內建工具或 Fallback。
- 圖不能上傳（上面第二種情況）：**停下來告訴使用者這台做不了本機改圖，不上傳、不改走內建工具或 CLI 路線**；
  由使用者決定換一台有本機路線的電腦、自己先把圖去識別化，或不做。

```bash
K="{{SYNC_ROOT}}/skills/media-asset-kit/scripts/media_kit.py"
python3 "$K" status                       # qwenedit 是不是已安裝
python3 "$K" edit --image in.png --prompt "把背景換成教室，人物的臉、衣服和姿勢都不變" --out out.png
python3 "$K" edit --image a.png --image b.png --prompt "把圖 2 的杯子放到圖 1 的桌上" --out out.png
```

- 指令寫清楚兩件事：要改什麼、哪些要保持不變。中文可以。
- 尺寸預設照第一張輸入圖，長邊縮到 1024 以內；要固定尺寸加 `--width`、`--height`。
  合照或遠景縮到 1024 後臉會很小、容易被改掉：先裁出要改的區域，或用 `--width`、`--height` 放大再跑。
- 品質：預設 20 步，最忠於原圖，1024×1024 一張約 11 分鐘（M5 Pro 64GB 實測）；長時間工作用背景執行。
  `--quality fast` 用 Lightning 4 步，約 3 分鐘，但整張顏色會被拉得過飽和，改動處旁可能有殘影，
  只用來先試方向，確定後用預設品質重跑一次再交付（2026-11-26 對照後決定）。
- 驗收：和原圖並排看，只有要改的地方變了，其他地方（臉、文字、構圖、顏色）沒有被一起改掉；實際像素符合要求。
  **有的圖會被整張重畫**：2026-11-26 實測一張山路照片加紅車，車加上了，但山形、彎道方向都和原圖不同（換尺寸重跑結果一樣）；
  同一天的海岸照片加熱氣球則只改了該改的地方。所以每張都要並排比，不能只看要改的東西有沒有出現。
  沒過就換一個 `--seed` 或改寫指令再跑，不裁切、不手動修補後當成功交付。
- 交付時寫明這張是本機改圖做的、用了哪一種品質模式。
- **只能非商業使用**（和下方本機生圖同一份授權）：收費課程的教材、講義、簡報與其他營利成品不用這條改出來的圖。
- 要放進成品的圖，交付前補一筆 AI 圖紀錄：`ai_image_record.py write --image out.png --engine qwen-image-edit --prompt-file <指令檔> --ref in.png`
  （格式見 `references/ai-image-record.md`；收費成品跑 `check --commercial` 會擋下這個引擎）。

### Codex 與 Gemini CLI 生圖（沒有內建生圖工具時）

Agent 沒有內建生圖工具（例如 Claude Code）時，借用 Codex CLI 自己的 image_gen 來畫，路線依序是 Codex、AntiGravity CLI 內建的 Gemini、下方的本機生圖（Qwen）（2026-11-26 決定）；往下一個換之前一律先問使用者（2026-11-27 決定）。Agent 只負責寫提示詞與驗收。用的是使用者 ChatGPT 與 AntiGravity 方案的額度，不需要 API key，也不另寫 API 程式。

```bash
G="{{SYNC_ROOT}}/skills/image-generator/scripts/codex_image.py"
python3 "$G" --prompt "提示詞或文字檔路徑" --shape landscape --out cover.png
python3 "$G" --prompt "Keep exactly the same person as <image1> ..." --ref person.png --shape landscape --size 1344x768 --out frame.png
```

- 這就是 Claude 生圖的正式路線，照用不必另外問；要問的是往下換引擎（Gemini、本機 Qwen）的時候。
- 預設 `--engines codex`：只用使用者同意過的引擎。沒畫出來時印出原因和一行 `ASK：…` 並以 3 結束；Agent 照那行問使用者（等額度恢復、改用 Gemini、改用本機 Qwen，被擋就先改寫畫面），同意後才加 `--engines codex,gemini` 重跑。Gemini 由 `agy -p` 在 `--sandbox` 加 `--dangerously-skip-permissions` 的無人值守模式下、在新的暫存資料夾裡執行。
- 一次一張；`--ref` 可重複，依序對應 `<image1>`、`<image2>`…。**Codex 內建 image_gen 每次最多收 5 張參考圖**（2026-12-01 實測，2026-12-26 查原始碼仍是 5），超過時腳本直接停下（回 2）；系列圖的風格樣張＋四個角色就滿了，身高對照圖改由樣張承擔或拿掉。`--shape` 選 `square`、`landscape`（16:9；要剛好 16:9 加 `--size 1920x1080`）、`portrait`（9:16），不寫就照 `--size` 選最接近的（沒有 `--size` 時是 landscape）；知識圖卡（`--approval high-density-knowledge-card:…`）固定 9:16 直式，配別的方向或尺寸會停下（回 2）；要精確像素加 `--size 寬x高`，會置中裁切再縮放（要有 ffmpeg），切掉超過三成會印 `WARN`。
- 輸入有問題時在呼叫引擎前停下（回 2，不耗額度）：提示詞檔不存在或是空的、參考圖不是完整的 PNG／JPEG／WebP（Codex 會不說一聲就當作沒附）、`--shape` 和 `--size` 方向相反或尺寸做不出來、`--out` 是資料夾、別種副檔名、不能寫入或就是參考圖本身、需要 ffmpeg 而沒有它或它沒有該格式的編碼器。
- 想先確認參數、核准閘門與輸出位置，又不想用掉額度：加 `--dry-run`。它照常做上面的輸入檢查與核准閘門，然後印出每個引擎會執行的指令、圖與紀錄會寫到哪裡，印 `RESULT ok=dry-run` 回 0；不呼叫任何引擎、不複製參考圖、不寫任何檔。
- 不帶 `--model`，用 Codex 設定的預設模型；使用者點名模型時才加。
- 引擎存出來的檔要是完整的 PNG、JPEG 或 WebP 才算成功（擋下佔位文字檔與只存到一半的圖）；透明圖轉成 JPG 時鋪白底；格式和 `--out` 副檔名不同時（例如 JPEG 存成 image.png）用 ffmpeg 轉成副檔名的格式。`--no-overwrite` 會在 `--out` 已存在時停下（回 2；畫圖期間才出現的也不覆寫，回 5），要求「不得覆寫同名檔」的流程加這個並用版本化檔名。沒加 `--size` 時，實際比例和 `--shape` 差超過 3% 會印 `WARN`（2026-12 起 Codex 的橫圖多半是 1672×941，以前常是 3:2）；需要剛好的比例就加 `--size`。
- Codex 只負責畫，不叫它存檔或搬檔；腳本從這次執行自己的 session 資料夾（`$CODEX_HOME/generated_images/<session id>/`，id 印在 log 開頭）取圖。原因（2026-11-30 實測）：叫 Codex 自己把圖存成 `image.png` 時，它會去翻所有 session 的資料夾找最新的圖，好幾張同時跑時會搬到別張剛畫好的圖（媽媽的圖存成了女兒那張），也曾卡在找檔案 6 分鐘。改成只畫之後，一張約 20～25 秒。那個資料夾沒有圖時，失敗原因會寫明；工作資料夾裡若有 `image.png` 才退回用它。並行跑完後仍要比對檔案雜湊有沒有重複，並逐張看過人物有沒有放錯。
- **核准閘門**：visual-prompt-kit 交來的正式圖（不含圖面示意）一律加 `--approval <類型>:<確認紀錄>`，類型是
  `concept-card`、`landing-page`、`high-density-knowledge-card`、`infographic`、`cover`、`carousel`。腳本在呼叫引擎前，
  於同一行程跑完這個版位生圖前必跑的全部驗證器：
  - 確認紀錄：旁邊 visual-prompt-kit 的 `validate_<版位>_approvals.py --during-generation`（「正式生圖」是 `not-started`
    或 `in-progress` 都算通過，`done` 擋下）。
  - 所有類型：`validate_visual_dna.py <任務>/visual-dna.yaml`（Concept Card 加 `--placement concept-card`；
    `style.source=library` 時要帶 `--style-library <風格庫>/styles.yaml`，沒帶就不會過）。
  - Concept Card 另跑 `validate_concept_card_proposals.py <任務>/briefs/concept-card-proposals.md`；高密度知識圖卡另跑本 skill 的
    `validate_high_density_knowledge_card_plan.py <任務>/briefs/knowledge-card-content.md`；資訊圖另跑
    `validate_infographic.py <任務>/infographic.yaml`。
  - `<任務>` 是確認紀錄所在 `briefs/` 的上一層（visual-prompt-kit 的輸出結構）；檔案放在別處時加
    `--approval-input <鍵>=<路徑>`（鍵：`visual-dna`、`proposals`、`plan`、`spec`）。
  - 缺任何一個輸入、任何一支沒 PASS、找不到驗證器或驗證器出錯，都回 4，不呼叫任何引擎；所有問題一次列出。
    DNA 和資訊圖驗證要 PyYAML，用 `python-tools-python` 執行 `codex_image.py`（缺套件時會擋下並提示）。
  - 加 `--record` 時紀錄的 `options.approval` 會寫上類型、確認紀錄的路徑與雜湊。一般生圖不用加，行為不變。
  - `--out` 在某任務的 `assets/images/` 時，確認紀錄要是同一個任務、同一種版位的，否則回 4（同一任務有好幾份確認紀錄時，程式看不出這張圖屬於哪一種，類型要自己寫對）。
  - `--out` 在任務的 `assets/images/`、旁邊 `briefs/` 有確認紀錄，卻沒加 `--approval` 時也回 4：那裡只放正式圖，圖面示意放 drafts。
- 加 `--record` 會在成功後寫 `<輸出檔>.ai.json`（引擎、提示詞、參考圖，格式見 `references/ai-image-record.md`）；預設不寫，以免影響其他技能的批次流程。要放進成品的圖都加。
- 成功印 `RESULT ok=yes engine=<codex|gemini> path=<檔>`；全部失敗印出各引擎的原因與 log 路徑，再印 `ASK` 回 3（Gemini 也失敗時，問的是改用本機 Qwen，這支腳本不會自己跑它）；參數錯誤回 2；核准閘門沒過回 4；圖畫好了但存不進去回 5，並印出原圖路徑（排除原因後轉存那張，不重畫、不換引擎）；原因從 log 和這次 session 的紀錄讀出來，分得出額度用完（附幾點恢復）、被安全機制擋下、登入失效、沒裝、逾時，其他才寫「看 log」。被擋時先改寫畫面，不靠換模型硬做。
- 收到 Ctrl-C、SIGTERM 或 SIGHUP（多數指令逾時、關掉終端機時送的訊號）時，腳本會結束引擎和同一個程序群組裡的子程序，並刪掉參考圖副本。管不到的有三種：直接送 SIGKILL 的強制結束、自己另開工作階段的子程序，以及 `agy` 可能共用的背景伺服器。
- 提示詞和參考圖會送到 OpenAI（Codex）或 Google（Gemini）：私人照片、學生或客戶的臉、未公開素材不送，改走下方本機路線。
- 兩個 CLI 都沒裝或都不能用時，先問使用者；同意後 Apple Silicon Mac 走下方本機路線，其他電腦回到 Fallback。
- 驗收照〈Agent Execution Notes〉的 Verification，比例用 `scripts/validate_image_aspect.py` 量實際像素（`--size 1344x768` 是 7:4，用 `--ratio 7:4`）。
- 實測（2026-11-26）：附一張參考圖畫 1344×768，Codex 約 47 秒、Gemini 約 68 秒，人物、眼鏡、髮型、衣服都照參考圖。

### 本機生圖（Apple Silicon Mac）

Apple Silicon Mac（統一記憶體 48GB 以上）裝了 `media-asset-kit` 的 `qwenimage` 元件時，可以在本機用 Qwen-Image 2.1 從文字生成新圖（2026-11-26 決定接入），提示詞不離開這台電腦。**只能非商業使用**（Qwen RESEARCH LICENSE）。

什麼時候走這條：要畫新圖而內容不能上傳、使用者點名本機，或 Codex 與 Gemini 都畫不出來（沒登入、額度用完、被擋）而且使用者同意改用本機。營利用途（含收費課程）不走這條。

```bash
K="{{SYNC_ROOT}}/skills/media-asset-kit/scripts/media_kit.py"
python3 "$K" image --prompt "Studio photo of ..., plain light grey background. No text, no watermark." --width 1024 --height 1024 --out out.png
```

- 預設 50 步（上游做法）；1024×1024 約 2.5 分鐘。英文、像攝影師描述畫面的長提示詞效果最好，房間裡的東西不要一樣一樣列（上游經驗，列太多畫面會亂）。
- 只畫新圖；要沿用某張圖裡的人或物，改走上方本機改圖。交付時寫明這張是本機 Qwen-Image 2.1 畫的、不能商用。
- 不能帶參考圖：系列圖（簡報、輪播）換到這條時風格可能和樣張不一致，問使用者時要先講（`references/series-consistency.md`）。
- 收費課程的教材、講義、簡報也算營利用途，不用這條的圖；生出的圖照 `references/ai-image-record.md` 記 `qwen-image`，
  收費成品跑 `ai_image_record.py check --commercial` 會擋下；`engine=other` 的圖在 `--commercial` 也一律擋下（授權是手填的，要人工確認條款後另行處理）。

### 資訊圖底圖（visual-prompt-kit infographic plate）

`visual-prompt-kit` 交出單畫布資訊圖的 plate 時：

- 先確認 `validate_infographic_approvals.py` 已 `PASS`（交接包會附確認紀錄）。
- 底圖像素要等於畫布：Claude 用 `codex_image.py --size <畫布寬>x<畫布高> --record --approval infographic:briefs/infographic-approval-log.md`；原生工具不能指定像素時存檔後量尺寸，不符就重生。
- 提示詞用 `visual-prompt-kit/scripts/validate_infographic.py <規格> --write-prompt <提示詞檔>` 產生；自己改寫時仍要逐字帶上
  `visual-prompt-kit/references/placements/infographic.md` 的「plate 禁項段」，並寫 AI 圖紀錄；
  疊字前 `validate_infographic.py --plate` 會核對紀錄裡的提示詞有沒有帶到禁項段。
- 長圖分區生成時，每一區各自一張、各自一份紀錄，尺寸用該區的像素。

## Safety And Secrets

- Never ask the user to paste API keys into chat, `AGENTS.md`, Obsidian notes,
  or repo files.
- If an API route is explicitly requested, keep the key only in
  `{{CODEX_HOME}}/secrets/<service>_api_key` (folder `700`, file `600`) or load it
  from an environment variable; never in a repo, `.env`, LazyPack or notes.
- For public LazyPack documentation, keep paths portable with placeholders such
  as `{{CODEX_HOME}}`, `{{PROJECT_ROOT}}`, and `{{OBSIDIAN_VAULT}}`.

## Reference

Read `references/imagegen-codex-workflow.md` for examples, native adapter guidance,
and common pitfalls. Read `references/ai-image-record.md` for the per-image record
format and its checker, and `references/series-consistency.md` for a set of images
that must share one style (style reference per route, sizes, engine switches). For full-article 9:16 knowledge cards, read
`references/high-density-knowledge-card.md` and use its content-coverage template.
For a Concept Card with approved visual DNA, a DNA-merged proposal, and ratio from `visual-prompt-kit`, read
`references/concept-card-generation.md`.
AGENT_LAZYPACK_IMAGE_GENERATOR_SKILL_MD_0E95F5A366

# image-generator/references/ai-image-record.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/image-generator/references/ai-image-record.md")"
cat > "{{SYNC_ROOT}}/skills/image-generator/references/ai-image-record.md" <<'AGENT_LAZYPACK_IMAGE_GENERATOR_REFERENCES_AI_IMAGE_RECORD_MD_873DA2A7BE'
# AI 圖紀錄格式（ai-image-record-v1）

每一張要交付或要放進成品的 AI 圖，都在圖旁邊放一份紀錄，記下用哪個引擎、送出的提示詞與參考圖。
這是三個 Agent、所有會生圖的技能共用的唯一格式：`soil-image-deck`、`yaml-image-deck`、
`visual-prompt-kit` 的資訊圖底圖，以及一般簡報裡用到的 AI 圖都沿用這一份，不另訂格式。

## 為什麼要記

- 事後查得到每張圖是哪個引擎畫的：本機 Qwen-Image 只能非商業使用，收費課程的教材不能用它的圖。
- 風格漂移或要重生時，拿得到當時的提示詞與參考圖，不必猜。
- 紀錄裡的 `sha256` 綁住圖檔本身；重生或改圖後沒重寫紀錄，檢查就會失敗，不會拿舊紀錄充數。

## 檔名與位置

- 圖 `<名稱>.<副檔名>` 的紀錄是同一資料夾的 `<名稱>.<副檔名>.ai.json`，例如 `page_01.png` → `page_01.png.ai.json`。
- 紀錄跟著圖走：把退件的圖移到別的資料夾（例如 `rejected/`）時，紀錄一起移。
- 只記 AI 生成或 AI 改過的圖。本機程式產生的圖（SVG 疊字、裁切副本、總覽圖）不記；資訊圖的成品
  `final.png` 是底圖加原生疊字，只記底圖。

## 欄位

| 欄位 | 內容 |
| :-- | :-- |
| `schema` | 固定 `ai-image-record-v1` |
| `image` | 圖檔名（不含資料夾） |
| `sha256` | 圖檔內容的雜湊；圖一改就對不上 |
| `format`、`width`、`height` | 從檔頭讀出的格式與實際像素 |
| `engine` | 下表其中一個 |
| `uploaded_to` | 提示詞與參考圖送去哪裡：`openai`、`google`、`meta`、`none`、`unknown`（由 `engine` 決定） |
| `license` | `provider-terms`（照該服務自己的條款）、`non-commercial`（只能非商業使用）、`unknown`（還沒確認） |
| `route` | 怎麼生的，例如 `image-generator/scripts/codex_image.py`、`native image tool`、`media_kit.py image` |
| `prompt` | 實際送出的完整提示詞，不是摘要 |
| `references` | 參考圖清單，每筆 `{file, sha256}`；黃金樣張也記在這裡 |
| `options` | 其他參數，例如 `shape`、`size`；走核准閘門的圖有 `approval`：`{type, log, sha256}`（版位、確認紀錄相對於圖的路徑、它當時的雜湊） |
| `note` | 補充；`engine: other` 時必填，寫明是哪個工具或模型 |
| `created_at` | 寫入時間（含時區） |

| `engine` | 是什麼 | 送到 | 授權類別 |
| :-- | :-- | :-- | :-- |
| `codex-native` | Codex 對話裡的內建生圖 | openai | provider-terms |
| `codex-cli` | `codex_image.py` 的 codex 引擎 | openai | provider-terms |
| `gemini-cli` | `codex_image.py` 的 gemini 引擎（AntiGravity CLI） | google | provider-terms |
| `antigravity-native` | AntiGravity 對話裡的內建生圖 | google | provider-terms |
| `muse-image-gen` | Meta Muse 對話裡的內建生圖 | meta | provider-terms |
| `qwen-image` | `media-asset-kit` 本機 Qwen-Image 生圖 | none | non-commercial |
| `qwen-image-edit` | `media-asset-kit` 本機 Qwen-Image-Edit 改圖 | none | non-commercial |
| `other` | 其他工具；`note` 要寫明 | unknown | 預設 unknown，可用 `--license` 記下；但 `--commercial` 一律擋下 `other` |

授權類別只是分類，不是法律意見；`provider-terms` 代表要照該服務當下的條款。

## 怎麼寫

`codex_image.py` 加 `--record` 會在成功後自動寫好紀錄（預設不寫，避免影響其他技能的批次流程）：

```bash
G="{{SYNC_ROOT}}/skills/image-generator/scripts"
python3 "$G/codex_image.py" --prompt prompt.txt --ref slides/images/page_02.png \
  --shape landscape --size 1920x1080 --out slides/images/page_03.png --record
```

原生工具或本機 Qwen 生的圖，存進專案後補寫一筆：

```bash
python3 "$G/ai_image_record.py" write --image slides/images/page_01.png \
  --engine codex-native --prompt-file prompts/page_01.txt --ref slides/images/page_02.png
```

## 怎麼查

交付前對成品用到的圖跑一次；收費課程或任何營利用途加 `--commercial`：

```bash
python3 "$G/ai_image_record.py" check slides/images --commercial
```

資料夾只看第一層的 png、jpg、jpeg、webp；子資料夾裡還有圖時會印 `NOTE`，成品有用到就把那個資料夾也列進指令。任何一張沒有紀錄、紀錄對不上、沒有提示詞，或（加
`--commercial` 時）用了 `non-commercial`／`unknown` 引擎或任何 `engine: other` 的圖，就回 `FAIL` 並以 1 結束。
`other` 的授權是手填的，紀錄改得動，所以收費成品不靠它放行：先人工確認該工具的條款，再決定要不要改用清單內的引擎重生。
已知引擎的 `license`、`uploaded_to` 由引擎決定，手改紀錄會被擋下；格式與寬高要和圖相符，只存到一半的圖也算 `FAIL`。最後一行列出各引擎各幾張，
交付回報照抄這一行。

## 驗收

- 成品用到的每張 AI 圖都 `OK`，最後一行是 `PASS`。
- 收費課程的成品加跑 `--commercial` 也是 `PASS`；不通過就重生那幾張，不換成沒有紀錄的圖。
- 交付回報寫出各引擎張數；有用到 `qwen-*` 的要寫明「只能非商業使用」。
AGENT_LAZYPACK_IMAGE_GENERATOR_REFERENCES_AI_IMAGE_RECORD_MD_873DA2A7BE

# image-generator/references/concept-card-generation.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/image-generator/references/concept-card-generation.md")"
cat > "{{SYNC_ROOT}}/skills/image-generator/references/concept-card-generation.md" <<'AGENT_LAZYPACK_IMAGE_GENERATOR_REFERENCES_CONCEPT_CARD_GENERATION_MD_7ED610DB59'
# Concept Card 正式生圖交接規格

此規格只處理由 `visual-prompt-kit` 已確認後交出的 **單張、使用者已確認比例的極簡概念圖卡**。它不是 Cover，
不保留封面人物；也不是高密度知識圖卡，不摘要全文或加入步驟、列表與多欄資訊。

## 最終 Prompt 交接（正式生圖前）

Concept Card 的風格確認不是直接生圖。上游必須先確認完整有效 DNA，再以同一份 DNA 提出三個含
文字腳本的圖像方案，並由使用者選定方案與 `composition.aspect_ratio`，最後確認唯一的中文格式化
最終 Prompt。Concept Card 不產生內容圖面示意；完成三道確認後才可進行**1 張**正式生圖。

- 只讀已確認的 `briefs/concept-card-proposals.md` 中之已選方案、`visual-dna.yaml`、比例與圖中文字白名單；
  不得用未選方案、只有風格名稱的描述或其他任務內容補足。
- 不依路徑 1／2／3 分別產出 1／3 張內容圖。路徑差異已在 DNA 選擇階段結束；這一關只核對**已選內容方案的唯一最終 Prompt**。
- 先執行 `validate_concept_card_proposals.py briefs/concept-card-proposals.md` 與
  `validate_visual_dna.py --placement concept-card`；使用風格庫時加上 `--library`。
- 遮字語意、無人物、逐字文字白名單與已確認比例必須寫入最終 Prompt，並在正式圖完成後驗收。
- 使用者未確認「最終 Concept Card Prompt」前，停止在此關；不得先生成草稿、預覽圖或 Archive 圖檔。

## 啟動閘門

下游只接受下列任務結構：

```text
100_Todo/projects/visual-prompt-kit/YYYY-MM-DD-{topic-slug}/
├── visual-dna.yaml
├── briefs/
│   ├── concept-card-final.md
│   ├── concept-card-proposals.md
│   └── concept-card-approval-log.md
└── assets/images/
```

執行前在任務目錄中驗證：

```text
python-tools-python {{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_visual_dna.py \
  --placement concept-card \
  [--library <風格庫>/styles.yaml] \
  visual-dna.yaml

python3 {{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_concept_card_proposals.py \
  briefs/concept-card-proposals.md

python3 {{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_concept_card_approvals.py \
  briefs/concept-card-approval-log.md
```

三個驗證都必須通過。若不通過、缺少 `concept-card-final.md`、缺少 `concept-card-proposals.md`、缺少 `visual-dna.yaml`，或 `person.mode` 不是 `none`，
不得生成；清楚指出哪個閘門未通過，回到上游流程。

## 生圖輸入契約

以 `concept-card-final.md` 為唯一內容來源，不自行擴寫文章。原生生圖 Prompt 至少逐項轉入：

- 核心命題、核心視覺隱喻、主要物體、動作／變化與語意驗證；
- `composition.aspect_ratio` 的畫布、依比例調整的單一圖解與大量乾淨留白；
- 背景、手繪線條、色彩與字體的 Design Anchor；
- 主標、副標、必要標籤的逐字繁中白名單；
- `person.mode: none` 與所有排除項目。

若 `style.source=library`，原始 `style.reference_prompt` 與 `style.library_record` 只供稽核，
不得直接放進生圖 Prompt。必須使用 `style.resolved_design.active_reference_prompt`、
`retained_traits` 與共用 DNA 欄位作為有效視覺來源；`excluded_traits` 是強制排除清單，
不得以最後一段自然語言覆寫取代。

Prompt 必須明示：只有白名單的台灣繁體中文文字可以出現；禁止英文、日文、Logo、署名、
浮水印、假文字與未核准標籤。主標與副標不是選配，不得因「少文字」而省略；然而不得加入
完整段落、方法清單、案例、日期或促銷資訊。

## 原生生圖與檔案落點

1. Codex、AntiGravity 使用原生生圖工具；Claude 沒有內建生圖工具，走 `SKILL.md`〈Codex 與 Gemini CLI 生圖〉
   的 `codex_image.py`（這是 Claude 的正式路線，不必另外問）。不要求 API key 或模型名稱；換到下一個引擎前先問。
2. 一次只生成 1 張最終圖。正式圖是唯一一次內容生圖，沒有可轉交、封存或重用的內容示意圖。
3. 若使用者指定存檔，或成品將被專案引用，將選定成品放到：

   ```text
   100_Todo/projects/visual-prompt-kit/YYYY-MM-DD-{topic-slug}/assets/images/
   ```

   不得覆寫同名既有圖檔；重生使用版本化檔名。Claude 走 `codex_image.py` 時加 `--no-overwrite`，檔名已存在會停下（回 2）；
   並用 `python-tools-python` 執行（DNA 驗證要 PyYAML）、加 `--approval concept-card:briefs/concept-card-approval-log.md`（選了 Style Library 再加 `--style-library <styles.yaml>`）：
   確認紀錄、`validate_visual_dna.py --placement concept-card` 與 `validate_concept_card_proposals.py` 任一沒 PASS 或缺檔時不呼叫引擎（回 4）。
4. 若該路線無法保留指定文字、比例或無人物規格，回報限制並等待使用者決定是否換到下一個已核准的
   引擎；不得私自換用付費 API 或改變已確認內容。

## 驗收與重生

完成後依序檢查：

1. 以 `python3 {{SYNC_ROOT}}/skills/image-generator/scripts/validate_image_aspect.py --ratio <composition.aspect_ratio> <image.png>` 驗證實際像素。
2. 只出現白名單內的繁體中文字；沒有英文、日文、亂碼或假文字。
3. 沒有任何人物、人臉、手部、剪影或人形輪廓。
4. 只有一個主要物件或不可拆分的一組場景；沒有多欄資訊圖、心智圖、Dashboard、複雜流程圖。
5. 畫面保留大量留白，具備黑／深灰手繪線條與最多兩種有語意的強調色；沒有寫實光影、3D、漸層
   或無關裝飾。
6. 遮住文字後，仍可從物件、動作與結果讀出核心命題。

有任一失敗時，僅重生該張圖片並重做完整驗收。不得以裁切、拉伸、人工補入未確認文字或
口頭聲稱通過取代驗收。
AGENT_LAZYPACK_IMAGE_GENERATOR_REFERENCES_CONCEPT_CARD_GENERATION_MD_7ED610DB59

# image-generator/references/high-density-knowledge-card.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/image-generator/references/high-density-knowledge-card.md")"
cat > "{{SYNC_ROOT}}/skills/image-generator/references/high-density-knowledge-card.md" <<'AGENT_LAZYPACK_IMAGE_GENERATOR_REFERENCES_HIGH_DENSITY_KNOWLEDGE_CARD_MD_1A517138D5'
# 全文章最高密度知識圖卡契約

適用於使用者提供一篇完整文章，並要求「知識圖卡」、「盡量全部包含」或「最高密度」時。
成品是**一張 9:16 直式、可獨立閱讀的深度知識圖卡**；它不是輪播圖卡，也不是只放一則
金句的海報。

## 先做內容覆蓋，而非先想插畫

先從原文抽出所有可獨立理解的論點，按下列五類映射到圖卡。若原文沒有某一類，可明確標記
「原文無此類」，不可捏造；若有，就不能為了畫面簡潔而刪成泛泛摘要。

| 覆蓋類別 | 要回答的問題 |
|---|---|
| 故事或問題情境 | 發生了什麼？讀者正卡在哪裡？ |
| 原因／心理機制 | 為什麼會發生？彼此各處於什麼狀態？ |
| 核心框架／判斷法 | 用什麼概念重新理解問題？ |
| 行動方法 | 下一步怎麼做？順序或邊界是什麼？ |
| 結論／核心金句 | 最後必須帶走的判斷或提醒是什麼？ |

## 生成前計畫檔

在任務目錄建立 `briefs/knowledge-card-content.md`，再執行：

```text
python3 {{SYNC_ROOT}}/skills/image-generator/scripts/validate_high_density_knowledge_card_plan.py briefs/knowledge-card-content.md
```

使用下列格式；每個區塊都要有具體內容。會擋下的：缺少、空白或太短（五類各至少 4 個字），留著範本原句，`{…}` 裡有中文（`{標題}`、`1. {步驟一}`，不論在哪一行；LaTeX、JSON、`{3}` 不算，`{正面, 反面}`、`{x | x 是偶數}` 這種可能是集合的只提醒；文章本來就在教樣板時，句子裡的 `` 你是 `{角色}` `` 用反引號包起來、或整段放進圍欄程式碼區塊、外面另寫一句 4 個字以上的說明就不擋（圍欄裡有佔位會印一次 `WARN`，確認是要展示的樣板），組生圖提示詞時拿掉反引號；整個值只有 `` `{主標題}` `` 仍算沒填），整個值只有 `{name}`、`[副標]` 這種佔位，「目標比例」那一行（空白時看下一行）沒寫 9:16，閱讀順序少於 6 個字，驗收沒提五類或故事。只提醒（`WARN`）的：「待補」「TODO」「○○○」、步驟後面空白、整個值都在 `[ ]` 或 `< >` 裡等看起來沒寫完的地方，要逐行確認。卡片文字可以依讀性拆成多個小段，但必須忠於下方
覆蓋內容。

```markdown
# 全文章最高密度 9:16 知識圖卡計畫

## 文章內容覆蓋

### 故事或問題情境
- {從原文保留的情境、衝突或痛點}

### 心理機制或原因
- {從原文保留的因果、心理狀態或矛盾}

### 核心框架或判斷法
- {從原文保留的概念、模型、區辨或原則}

### 行動方法
- {從原文保留的具體步驟、順序、資源或邊界}

### 結論或核心金句
- {從原文保留的最終結論}

## 卡片文字（逐字）

- 主標題：{台灣繁體中文}
- 副標題：{台灣繁體中文}
- 內文區塊：{依五類覆蓋整理的所有正文、對比、步驟與金句}
- 允許的外語點綴：{若無則寫「無」}

## 視覺裝飾與閱讀順序

- {由上到下的閱讀順序；每個插畫／箭頭／分隔線如何協助哪一段文字}

## 生成限制與驗收

- 目標比例：9:16
- 文字規則：台灣繁體中文；只允許上方明列的外語點綴。
- 禁止：不在清單內的外語招牌或文字、敘事頁碼、hashtag、Logo、簽名、浮水印、價格、促銷。
- 驗收：五類文章內容均可在成品中讀到；圖像不遮文字；逐字文本、禁項與實際像素比例均已檢查。
```

## 生圖 Prompt 的必要結構

用可讀的標示區塊寫 Prompt，而非單段堆疊形容詞：

1. **Use case / Asset type**：明示「ultra-high-density 9:16 knowledge card」。
2. **文章內容完整性**：列出五類內容與它們的關係；說明這是可獨立閱讀的完整論述。
3. **風格與插畫**：描述風格、色彩、紙張／材質；逐項說明裝飾只協助閱讀。
4. **構圖與文字層級**：指定連續閱讀順序與高密度、但不可犧牲可讀性的原則。
5. **Text (verbatim)**：列出每一段實際文字；不能只說「加上本文重點」。
6. **Constraints**：外語白名單、禁止項、無額外招牌文字、比例與驗收。

可用細線、留白、分隔線、箭頭、器物、抽象符號、人物或空間插畫作裝飾；人物只有在原文情境
或使用者方向確實需要時才加入。**插畫是閱讀導航，不是主角。**

## 圖面示意與正式生圖

依 `visual-prompt-kit` 的共同圖卡流程，內容覆蓋與逐字文字確認後，必須先完成風格圖面示意：

- 路徑 1、2 或參考圖：1 張；路徑 3：3 張同一份內容、逐字文字、比例與閱讀順序的 9:16 示意。
- 示意只寫入 `100_Todo/drafts/visual-prompt-kit/YYYY-MM-DD-{topic-slug}/assets/style-samples/`，並回傳像素尺寸；
  不能放入正式圖目錄或 Archive。
- 使用者確認示意後，才提出完整 Prompt 並確認。正式圖必須以最終 Prompt 重新生成，示意不能直接升格。
- 正式生成前，除了內容計畫驗證，還要執行：

  ```text
  python3 {{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_high_density_knowledge_card_approvals.py briefs/knowledge-card-approval-log.md
  ```

  未取得 `PASS` 不得正式生成。Claude 走 `codex_image.py` 時加
  `--approval high-density-knowledge-card:briefs/knowledge-card-approval-log.md`，腳本在呼叫引擎前會再驗一次確認紀錄，
  並一起跑 `briefs/knowledge-card-content.md` 的計畫驗證與 `visual-dna.yaml` 的 DNA 驗證（任一沒過或缺檔就回 4）。

## Claude 的指令

最終提示詞存成 `briefs/knowledge-card-final.md`（示意用的是 `briefs/knowledge-card-preview.md`）。都用
`python-tools-python` 執行（DNA 驗證要 PyYAML）：

```bash
G="{{SYNC_ROOT}}/skills/image-generator/scripts/codex_image.py"
# 圖面示意：放 drafts，不帶 --approval、不寫紀錄
python-tools-python "$G" --prompt briefs/knowledge-card-preview.md --shape portrait --size 1080x1920 \
  --out <drafts 任務夾>/assets/style-samples/sample-1.png
# 正式圖：確認紀錄 PASS 之後
python-tools-python "$G" --prompt briefs/knowledge-card-final.md --shape portrait --size 1080x1920 --record \
  --approval high-density-knowledge-card:briefs/knowledge-card-approval-log.md --out assets/images/<檔名>.png
```

要先看參數與輸出位置對不對，又不想用掉額度，加 `--dry-run`（只做輸入與核准閘門檢查，不呼叫引擎、不寫圖）。

## 生成後驗收與修正

1. 逐區對照內容覆蓋計畫，確認五類內容沒有缺漏或被錯誤合併。
2. 檢視可讀性：主標／區塊標／正文／步驟有明顯層級，線稿與裝飾不蓋住文字。
3. 對照 `Text (verbatim)`：不得有錯字、任意改寫、額外英文／日文招牌，或未核准的頁碼、Logo、
   浮水印。
4. 以實際檔案驗證比例：

   ```text
   python3 {{SYNC_ROOT}}/skills/image-generator/scripts/validate_image_aspect.py --ratio 9:16 assets/images/<filename>.png
   ```

5. 缺的是內容或文字 → 以完整文字／內容覆蓋為唯一目標重生；缺的是比例 → 以畫布比例為唯一目標
   重生。一次只修正一個明確問題，避免把已正確的內容帶偏。

## 三 Agent 執行契約

- **Shared steps**：同一份計畫、同一份逐字文字、同一個比例、1／3 張圖面示意與同一套驗收。
- **Codex adapter**：使用原生 image tool；輸出後保存到任務目錄並跑驗證。
- **Claude adapter**：沒有內建生圖工具，走 `SKILL.md`〈Codex 與 Gemini CLI 生圖〉（用 `python-tools-python` 執行 `codex_image.py --shape portrait --size 1080x1920 --record --approval high-density-knowledge-card:briefs/knowledge-card-approval-log.md`）；輸出後保存到任務目錄並跑同一驗證。
- **AntiGravity adapter**：使用原生 image tool；輸出後保存到任務目錄並跑同一驗證。
- **Fallback**：上述路線不可用（額度、登入、被擋）時，保留同一份 Prompt 與驗收清單，照 `SKILL.md`〈Core Rule〉
  先問使用者，同意後才換下一個引擎。
- **Verification**：沒有通過內容覆蓋、可讀性、文字白名單與實際比例，不得稱為正式交付。
AGENT_LAZYPACK_IMAGE_GENERATOR_REFERENCES_HIGH_DENSITY_KNOWLEDGE_CARD_MD_1A517138D5

# image-generator/references/imagegen-codex-workflow.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/image-generator/references/imagegen-codex-workflow.md")"
cat > "{{SYNC_ROOT}}/skills/image-generator/references/imagegen-codex-workflow.md" <<'AGENT_LAZYPACK_IMAGE_GENERATOR_REFERENCES_IMAGEGEN_CODEX_WORKFLOW_MD_502FEBA26E'
# Image Generator Reference: Three-Agent Image Workflow

This reference rewrites an external teaching guide on built-in image generation
into a workflow shared by Codex, Claude, and AntiGravity.

## Positioning

There are two possible image routes:

| Route | Best for | API key |
|---|---|---|
| Active Agent native image generation | ordinary image creation, teaching visuals, covers, thumbnails, image edits, simple assets | normally not required |
| Approved shared CLI/API/browser route | native tool unavailable, large batches, programmatic pipelines, or explicit cost tracking | depends on selected route and requires consent |

Default to the active Agent's native route. Mention a paid or key-based API only
when the user explicitly approves automation, large-scale generation, or API control.

## Beginner Requests

Useful prompt patterns:

```text
Generate a 16:9 teaching slide cover about AI helping teachers prepare lessons.
Style: bright modern illustration, warm classroom, clean composition.
Text: no text.
Constraints: no watermark, no futuristic UI, no clutter.
```

```text
Generate a transparent-background badge for a math game.
Subject: equation-solving champion badge.
Style: friendly classroom game asset.
Text: no text.
Constraints: clean silhouette, readable at small size.
```

```text
Edit the attached image into a YouTube thumbnail style.
Preserve the main person.
Change the background to a bright classroom.
Text: no text.
```

## Prompt Fields

Use these fields when the user needs help writing a prompt:

- Purpose: where the image will be used.
- Aspect ratio: 16:9, 1:1, 4:5, 9:16, transparent asset, etc.
- Subject: main person, object, scene, or concept.
- Scene: environment and composition.
- Style: photo, watercolor, modern anime illustration, flat editorial, etc.
- Colors: key palette or mood.
- Text: no text, or exact requested text if unavoidable.
- Constraints: no watermark, no logo, no clutter, no sci-fi UI, no fake text.

## Taste Samples

沒給風格時的分界（2027-01-02 定案）：

| 情況 | 做法 | 用掉的生成 |
| :-- | :-- | :-- |
| 沒給風格、其他資訊夠 | 直接生一張，用一句話說這張選了什麼風格 | 1 次 |
| 看過圖後說得出要改什麼（「暖一點」「不要 3D」） | 照那句話重生一張 | 1 次 |
| 看過圖後說不對味、又講不出要什麼 | 做三張（最多四張）小樣讓他挑，挑中的再生一張正式圖 | 3～4 次，加正式圖 1 次 |

不在第一步就做小樣，也不為了風格先問一輪。由 `visual-prompt-kit` 交來的圖卡不適用這一節，照它自己的圖面示意張數。

做小樣前先講：

- 動手前先說一句「接下來做三張小樣讓你挑，會用掉三次生成；挑中的那張再生一張正式圖」（四張就說四次），先講會用掉幾次，等使用者點頭才生。只有使用者自己開口要「幾個風格看看」時不用再等一次點頭，講完張數就可以直接做。
- 目前引擎這次對話已經出現過額度或登入的訊息時，把它一起講；額度用完要換引擎照 `SKILL.md`〈Core Rule〉另外問。
- 一輪就是三或四張。都不對味要再做一輪時，重新講一次會再用掉幾次。

小樣怎麼做小：

- 每張小樣都是一次完整的生成，額度不會因為圖小而少算。能縮的只有等待時間與檔案大小。
- Codex 與 Gemini CLI 路線（`scripts/codex_image.py`）：不加 `--size`，只加和正式圖同方向的 `--shape`（`square`、`landscape`、`portrait`），拿引擎原生尺寸當小樣。`--size` 是生成之後才裁切縮放，加了不會省額度。一次一張，分三（四）次跑。
- Agent 原生生圖工具：工具有尺寸或畫質選項時選最小的那一檔；沒有就用它的預設。
- 本機生圖（`media_kit.py image`）：`--width`、`--height` 用預設的 1024（本技能只實測過這個尺寸）。不用方案額度，但每張要等幾分鐘，講張數時改講大約要等多久。
- 三（四）張要看得出差別：同一個主題與構圖，只換一個方向（例如寫實照片、扁平插畫、水彩），交出時各用幾個字標明是哪個方向。
- 小樣不加 `--record`、不加 `--approval`，存在專案的 `100_Todo/drafts/<圖片任務>/`，不放進正式圖的 `assets/images/`，也不當成正式圖交付。挑中之後用同一份提示詞加上正式尺寸重新生成，那一張才照 `references/ai-image-record.md` 留紀錄。

## Common Pitfalls

| Problem | Cause | Practical fix |
|---|---|---|
| User is unsure which quota is used | built-in image generation and API billing are separate systems | Use built-in image generation by default; API is only for explicit automation |
| Image contains poor text | image models may render text inaccurately | 一般圖片可改為無文字後製；但高密度知識圖卡或已確認的 Concept Card，必須保留逐字文字、逐區檢視並重生有缺字／錯字的成品，不可未經同意把文字改交外部排版 |
| 完整文章被做成少量摘要 | 先想畫面、沒有逐段盤點文章論點 | 建立五類內容覆蓋與逐字文本計畫；缺少故事、原因、框架、行動、結論任一類即重生 |
| Prompt 寫了比例但成品不對 | 只相信模型理解，沒有讀檔驗證 | 生成後以 `scripts/validate_image_aspect.py --ratio <比例>` 驗證實際像素（PNG、JPEG、WebP） |
| 出現未要求的英文／日文招牌 | 插畫場景自行補出環境文字 | 在 Prompt 建立外語白名單；生成後逐一檢視，未核准文字不可交付 |
| Transparent edges look messy | hair, smoke, glass, or semi-transparent objects are hard | Write "transparent background" in the prompt, save as PNG or WebP, and use a clean isolated subject with simple edges |
| Asset is hard to reuse | image stays only in generated output location | Copy it into the project or Obsidian attachment folder when requested |
| Prompt is too detailed without purpose | image loses focus | Start from purpose and composition, then add style and constraints |

## Project Placement

When the user wants the generated image saved into a standard four-box project,
prefer a task package under `100_Todo/projects/<image-task>/assets/images/`.
Use `200_Reference/docs/images/` only for deployable/static site assets and
`200_Reference/templates/images/` only for reusable templates. Do not create
project-root `assets/`, `public/`, or `src/` folders just for generated images.

- `{{PROJECT_ROOT}}/100_Todo/projects/<image-task>/assets/images/`
- `{{PROJECT_ROOT}}/200_Reference/docs/images/`
- `{{PROJECT_ROOT}}/200_Reference/templates/images/`
- `{{OBSIDIAN_VAULT}}/<note-folder>/attachments/`

Report the final path only after the file has actually been copied or created.

## Agent Execution Compatibility

- Keep the skill source in `{{SYNC_ROOT}}/skills/image-generator/`; each Agent
  reads it through its native skills entrypoint.
- Codex and AntiGravity use their native image tools. Claude has no native image
  tool, so its normal route is `scripts/codex_image.py` (SKILL.md〈Codex 與 Gemini
  CLI 生圖〉); moving to the next engine still needs the user's say. Use another
  approved shared CLI/API/browser route only when these are unavailable.
- Keep native metadata and commands in the corresponding adapter without forking
  the prompt, output, safety, or verification contract.
- Do not require API keys for normal image work.
- 當使用者要求全文章最高密度 9:16 知識圖卡時，三個 Agent 必須共用
  `references/high-density-knowledge-card.md` 的內容覆蓋、逐字文本與驗收契約；不可因原生工具不同
  而改成摘要卡或跳過實際比例驗證。
- 當上游 `visual-prompt-kit` 交出已確認的 Concept Card 時，三個 Agent 必須共用
  `references/concept-card-generation.md` 的三道確認、DNA 合併方案、繁中白名單、無人物、已確認比例、單次正式生圖與實際像素驗收；
  不產生內容圖面示意，也不可把最終圖改成封面或長內容資訊圖。
AGENT_LAZYPACK_IMAGE_GENERATOR_REFERENCES_IMAGEGEN_CODEX_WORKFLOW_MD_502FEBA26E

# image-generator/references/series-consistency.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/image-generator/references/series-consistency.md")"
cat > "{{SYNC_ROOT}}/skills/image-generator/references/series-consistency.md" <<'AGENT_LAZYPACK_IMAGE_GENERATOR_REFERENCES_SERIES_CONSISTENCY_MD_C854B67AE0'
# 系列圖：風格參考圖、尺寸與中途換引擎

一組要看起來是同一套的多張圖（圖像簡報每一頁、輪播、資訊圖的分區底圖），共用這份規則。
各技能只寫自己特有的部分，這裡是主版本。

## 1. 風格參考圖（黃金樣張）要真的送進引擎

先做一張代表頁當樣張，使用者或 Agent 驗收後，後面每一張都要把樣張「當成圖」送進生圖引擎，
不能只在 YAML 寫路徑、提示詞寫一句「照樣張風格」。每次生圖都是新的一次呼叫，引擎不會記得上一張。

提示詞裡寫清楚樣張只管風格，不管內容（英文提示詞效果較穩定）：

```text
<image1> is the approved style reference for this series. Match its palette, materials, lighting,
line quality and lettering feel. Do not copy its layout, objects or text.
```

| 路線 | 怎麼帶樣張 | 狀態 |
| :-- | :-- | :-- |
| Claude（沒有內建生圖工具） | `codex_image.py --ref <樣張>`，樣張放第一個 `--ref`，提示詞用 `<image1>` 指它 | 已實測可附參考圖（`SKILL.md`〈Codex 與 Gemini CLI 生圖〉的 2026-11-26 實測） |
| Codex 原生生圖 | 先用看圖工具開啟樣張，讓它進入同一段對話，再要求以它為風格參考生圖 | **未實測**：原生工具會不會真的拿它當參考圖。第一次用時先畫一頁比對；不行就問使用者，同意後改用 `codex_image.py --ref`（同一個 Codex 引擎與額度，只是改從 CLI 附圖） |
| AntiGravity 原生生圖 | 在生圖請求裡附上樣張檔並說明它是風格參考 | **未實測**：原生工具能不能附圖。第一次用時先畫一頁比對；不行就問使用者，同意後改用 `codex_image.py --engines gemini --ref`（同一個 Gemini 模型，CLI 附圖已實測） |
| 本機 Qwen-Image（`media_kit.py image`） | **不能帶參考圖**，只能靠文字描述 | 換到這條時風格很可能漂移，問使用者時要先講 |

`media_kit.py edit`（本機改圖）雖然收得下圖，但它是改那張圖本身，拿樣張去「畫新頁」會沿用樣張的構圖，不當成參考圖路線用。

## 2. 尺寸

- 圖像簡報要剛好 16:9：Claude 路線用 `--shape landscape --size 1920x1080`。引擎原生的橫圖不一定是 16:9
  （Codex 2026-12 起多半是 1672×941，以前常是 3:2），`--size` 會置中裁切再縮放，上下或左右可能被切掉一些，重要內容要留在 YAML 的 safe area 內。
- 資訊圖底圖要和畫布同尺寸：`--size <畫布寬>x<畫布高>`，`--shape` 不寫就會選最接近的方向。
- 原生工具不能指定像素時，存檔後量實際像素（`scripts/validate_image_aspect.py`），不符就重生，不拉伸。

## 3. 一組圖做到一半要換引擎

額度用完、登入失效或被擋時，照 `SKILL.md`〈Core Rule〉**每次換引擎都先問使用者**，不因為「這份簡報已經做一半」就自己換。問的時候一次講清楚：

- 哪幾張已完成、哪幾張還沒畫；
- 原因與恢復時間（`codex_image.py` 會印出來）；
- 要換到哪個引擎、提示詞與參考圖會送到哪裡；
- 風格風險：Gemini 仍可帶樣張；本機 Qwen 不能帶樣張，畫出來可能和前面不一致，而且**只能非商業使用**；
- 選項：等額度恢復、換引擎只補待補的張、換引擎並把已完成的也重畫（連樣張一起重做）以求一致。

使用者不同意換引擎時就停下，回報已完成與待補的張數與檔名，等使用者決定；不自己換、不交半套冒充完成。
使用者可以事先同意「這一份」整套無人值守做完時才可以照預先同意的順序換，同意只涵蓋那一份。

## 4. 授權與紀錄

- 收費課程的教材、講義、簡報，以及任何營利用途，**不用本機 Qwen 的圖**（Qwen RESEARCH LICENSE，只能非商業使用）。
- 每一張都照 `references/ai-image-record.md` 寫紀錄；交付前跑 `ai_image_record.py check`，收費課程加 `--commercial`。
- 交付回報寫出各引擎各幾張，以及中途有沒有換過引擎、從第幾張開始換。

## 驗收

- 第 2 張起的每一張，紀錄的 `references` 都有樣張（原生路線補寫紀錄時用 `--ref` 記下樣張）。
- 換過引擎的話，回報裡有使用者同意的那一次問答與換的位置。
- 總覽圖看過一遍，風格明顯不一致的張只重生那幾張。
AGENT_LAZYPACK_IMAGE_GENERATOR_REFERENCES_SERIES_CONSISTENCY_MD_C854B67AE0

# image-generator/references/visual-prompt-kit-preview-generation.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/image-generator/references/visual-prompt-kit-preview-generation.md")"
cat > "{{SYNC_ROOT}}/skills/image-generator/references/visual-prompt-kit-preview-generation.md" <<'AGENT_LAZYPACK_IMAGE_GENERATOR_REFERENCES_VISUAL_PROMPT_KIT_PREVIEW_GENERATION_MD_23FB568095'
# Visual Prompt Kit 圖面示意交接規格

適用於 Cover、Carousel、Info Carousel、Landing Page 圖卡與 9:16 高密度知識圖卡。Concept Card 不使用本內容
示意流程；它採 DNA 優先、方案與最終 Prompt 確認後單次正式生圖，另依 `concept-card-generation.md` 執行。
圖面示意是正式生圖前的可見校準樣本，不是正式成品，也不能寫入正式 `assets/images/` 或 Archive。

## 可接受的交接

上游必須交出：

- 已確認的內容／語意範圍、具體視覺錨點、比例與圖中文字白名單；
- 完整 Preview Prompt；
- 暫定 Visual DNA，或路徑 3 的候選 DNA；
- 圖面示意的輸出路徑：

  ```text
  100_Todo/drafts/visual-prompt-kit/YYYY-MM-DD-{topic-slug}/assets/style-samples/
  ```

- 路徑 1、2 或參考圖：1 張示意；路徑 3：3 張同一內容錨點的差異化示意。

若是 Style Library，先執行 `validate_visual_dna.py`。未通過時不得生成。

## 生成邊界

- 三個路徑中的 Preview Prompt 均使用最終比例，且所有圖中文字只能使用上游白名單。
- 路徑 3 的三張不可以改變內容、視覺隱喻、比例、人物策略或文字；只比較色彩、光感、媒材、字體感與構圖語彙。
- 回傳每張示意的實際檔案路徑與像素尺寸，並檢查比例、文字白名單、具體視覺錨點與 DNA 是否相符。
- 不以「preview」「sample」等字樣寫入圖面，也不得標示為正式成品。
- 使用者未確認圖面示意前，禁止產出其他正式圖或全套成品。

## 完成後清理

正式圖通過驗收後，預設把該任務的 drafts 圖面示意移到垃圾桶（`trash`，不用 `rm`）；使用者明確要求保留時才留存。正式圖必須以
最終確認的 Prompt 重新生成，示意不可自動轉為正式圖。
AGENT_LAZYPACK_IMAGE_GENERATOR_REFERENCES_VISUAL_PROMPT_KIT_PREVIEW_GENERATION_MD_23FB568095

# image-generator/scripts/ai_image_record.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/image-generator/scripts/ai_image_record.py")"
cat > "{{SYNC_ROOT}}/skills/image-generator/scripts/ai_image_record.py" <<'AGENT_LAZYPACK_IMAGE_GENERATOR_SCRIPTS_AI_IMAGE_RECORD_PY_02BF7811C5'
#!/usr/bin/env python3
"""Write or check the record kept next to every AI-generated image (engine, prompt, references).

The format is defined in references/ai-image-record.md. Each image <name>.<ext> gets a sidecar
<name>.<ext>.ai.json; the sha256 inside ties the record to those exact bytes, so a regenerated image
with a stale record fails the check.

  write  python3 ai_image_record.py write --image page_01.png --engine codex-native --prompt-file p.txt
                                         [--ref style.png] [--route "..."] [--note "..."]
  check  python3 ai_image_record.py check slides/images [other.png ...] [--commercial]

`check` scans folders non-recursively (png, jpg, jpeg, webp) and exits 1 when any image has no
valid record. `--commercial` (paid courses or any money-making use) also fails images from engines
whose licence is non-commercial or unknown, and every engine=other image (its licence is only typed in). Standard library only (Python 3.9+).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
import unicodedata
import zlib
from datetime import datetime
from pathlib import Path

SCHEMA = "ai-image-record-v1"
SUFFIX = ".ai.json"
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}

# engine -> (where the prompt and references were sent, licence class)
# Licence classes: provider-terms = follow that provider's own terms; non-commercial = research licence,
# no paid or money-making use (Qwen-Image, see image-generator SKILL.md); unknown = must be confirmed first.
ENGINES = {
    "codex-native": ("openai", "provider-terms"),
    "codex-cli": ("openai", "provider-terms"),
    "gemini-cli": ("google", "provider-terms"),
    "antigravity-native": ("google", "provider-terms"),
    "muse-image-gen": ("meta", "provider-terms"),
    "qwen-image": ("none", "non-commercial"),
    "qwen-image-edit": ("none", "non-commercial"),
    "other": ("unknown", "unknown"),
}
LICENCES = {"provider-terms", "non-commercial", "unknown"}


def image_size(path: Path) -> tuple[str, int, int]:
    """(format, width, height) read from the file header; raises ValueError when it is not a PNG, JPEG or WebP
    (a truncated header too, so callers only need to catch OSError and ValueError)."""
    try:
        return _image_size(path)
    except struct.error as error:
        raise ValueError(f"圖檔標頭不完整（檔案可能被截斷）：{error}") from error


def _image_size(path: Path) -> tuple[str, int, int]:
    with open(path, "rb") as fh:
        head = fh.read(32)
        if head.startswith(b"\x89PNG\r\n\x1a\n") and head[12:16] == b"IHDR":
            width, height = struct.unpack(">II", head[16:24])
            return "png", width, height
        if head.startswith(b"RIFF") and head[8:12] == b"WEBP":
            chunk = head[12:16]
            if chunk == b"VP8X":
                width = 1 + int.from_bytes(head[24:27], "little")
                height = 1 + int.from_bytes(head[27:30], "little")
                return "webp", width, height
            fh.seek(0)
            data = fh.read(64)
            if chunk == b"VP8 ":
                width, height = struct.unpack("<HH", data[26:30])
                return "webp", width & 0x3FFF, height & 0x3FFF
            if chunk == b"VP8L":
                bits = int.from_bytes(data[21:25], "little")
                return "webp", (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
            raise ValueError("WebP 標頭看不懂")
        if head.startswith(b"\xff\xd8"):
            fh.seek(2)
            while True:
                marker = fh.read(2)
                if len(marker) < 2 or marker[0] != 0xFF:
                    break
                kind = marker[1]
                while kind == 0xFF:   # fill bytes may pad a marker (JPEG spec B.1.1.2)
                    nxt = fh.read(1)
                    if not nxt:
                        break
                    kind = nxt[0]
                if kind in (0xD8, 0x01) or 0xD0 <= kind <= 0xD7:
                    continue
                length_bytes = fh.read(2)
                if len(length_bytes) < 2:
                    break
                length = struct.unpack(">H", length_bytes)[0]
                if 0xC0 <= kind <= 0xCF and kind not in (0xC4, 0xC8, 0xCC):
                    data = fh.read(5)
                    height, width = struct.unpack(">HH", data[1:5])
                    return "jpeg", width, height
                fh.seek(length - 2, 1)
            raise ValueError("JPEG 找不到尺寸區段")
    raise ValueError("不是 PNG、JPEG 或 WebP 圖檔")


def whole_image(path: Path) -> tuple[str, int, int]:
    """image_size() of a file that is also complete; ValueError when it was cut short or damaged.

    An engine stopped halfway leaves a file with a good header: PNG chunks are walked to IEND with their CRCs, a
    JPEG needs its end marker after the picture data (an embedded thumbnail has one too), a WebP its RIFF length."""
    fmt, width, height = image_size(path)
    if width <= 0 or height <= 0:
        raise ValueError("檔頭的尺寸是 0")
    data = path.read_bytes()
    if fmt == "png":
        at, kind, pixels = 8, b"", False
        while kind != b"IEND":
            if at + 12 > len(data):
                raise ValueError("PNG 不完整（檔案沒有結尾，可能只存到一半）")
            length, kind = struct.unpack(">I4s", data[at:at + 8])
            end = at + 12 + length
            if end > len(data):
                raise ValueError("PNG 不完整（檔案沒有結尾，可能只存到一半）")
            if zlib.crc32(data[at + 4:end - 4]) != struct.unpack(">I", data[end - 4:end])[0]:
                raise ValueError("PNG 內容損壞（檢查碼不符）")
            pixels = pixels or kind == b"IDAT"
            at = end
        if not pixels:
            raise ValueError("PNG 沒有影像資料")
    elif fmt == "jpeg":
        scan = _jpeg_scan(data)
        if scan < 0 or data.find(b"\xff\xd9", scan) < 0:
            raise ValueError("JPEG 不完整（檔案沒有結尾，可能只存到一半）")
    elif int.from_bytes(data[4:8], "little") + 8 > len(data):
        raise ValueError("WebP 不完整（檔案比檔頭寫的短，可能只存到一半）")
    return fmt, width, height


def _jpeg_scan(data: bytes) -> int:
    """Where the picture data (SOS) of a JPEG starts, or its end marker when that comes first; -1 when neither does."""
    at = 2
    while 0 <= at and at + 2 <= len(data):
        if data[at] != 0xFF:   # stray bytes between two segments; decoders skip them
            at = data.find(b"\xff", at)
            continue
        kind = data[at + 1]
        if kind == 0xFF:   # fill byte
            at += 1
        elif kind in (0xDA, 0xD9):
            return at
        elif kind == 0x01 or 0xD0 <= kind <= 0xD8:
            at += 2
        else:
            at += 2 + int.from_bytes(data[at + 2:at + 4], "big")
    return -1


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def record_path(image: Path) -> Path:
    return image.with_name(image.name + SUFFIX)


def _ref_entry(ref: Path, image: Path, digest: str | None = None) -> dict:
    ref = ref.resolve()
    try:
        name = str(ref.relative_to(image.resolve().parent))
    except ValueError:
        name = ref.name
    return {"file": name, "sha256": digest or sha256(ref)}


def write_record(image: Path, *, engine: str, prompt: str, refs: list[Path] | None = None, route: str = "",
                 options: dict | None = None, note: str = "", licence: str | None = None,
                 image_sha: str | None = None, ref_shas: list[str] | None = None) -> Path:
    """Write <image>.ai.json for the image as it is now; returns the record path.

    image_sha and ref_shas are for a caller that hashed the files when it used them (codex_image.py): a file changed
    or removed since then must not slip its new contents into the record."""
    image = Path(image)
    if engine not in ENGINES:
        raise ValueError(f"engine 只能是 {', '.join(ENGINES)}")
    if not has_text(prompt):
        raise ValueError("prompt 不能是空的：要記下實際送出的提示詞")
    uploaded, default_licence = ENGINES[engine]
    if licence and engine != "other":
        raise ValueError("--license 只用在 engine=other；其他引擎的授權類別固定")
    if engine == "other" and not note.strip():
        raise ValueError("engine=other 要用 --note 寫明是哪個工具或模型")
    licence = licence or default_licence
    if licence not in LICENCES:
        raise ValueError(f"license 只能是 {', '.join(sorted(LICENCES))}")
    fmt, width, height = whole_image(image)
    refs = [Path(r) for r in refs or []]
    digests = ref_shas if ref_shas is not None else [None] * len(refs)
    record = {
        "schema": SCHEMA,
        "image": image.name,
        "sha256": image_sha or sha256(image),
        "format": fmt,
        "width": width,
        "height": height,
        "engine": engine,
        "uploaded_to": uploaded,
        "license": licence,
        "route": route,
        "prompt": prompt.strip(),
        "references": [_ref_entry(r, image, digest) for r, digest in zip(refs, digests)],
        "options": options or {},
        "note": note,
        "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    }
    path = record_path(image)
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path


def has_text(value: object) -> bool:
    """A string with something in it (null, a list or a lone byte order mark is not)."""
    return isinstance(value, str) and bool(value.strip().strip("\ufeff").strip())


def same_name(a: object, b: str) -> bool:
    """File names compared the way macOS and Windows do: case and Unicode composition do not matter."""
    return isinstance(a, str) and unicodedata.normalize("NFC", a).casefold() == unicodedata.normalize("NFC", b).casefold()


def check_image(image: Path, commercial: bool = False) -> tuple[bool, str, dict | None]:
    """(ok, message, record) for one image."""
    path = record_path(image)
    if not path.is_file():
        return False, f"沒有紀錄檔 {path.name}", None
    try:
        record = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as error:   # ValueError: not JSON, or not UTF-8
        return False, f"紀錄檔讀不了：{error}", None
    except RecursionError:
        return False, "紀錄檔讀不了：括號一層包一層，深到讀不完，不是這支程式寫的紀錄；重寫這張圖的紀錄", None
    if not isinstance(record, dict) or record.get("schema") != SCHEMA:
        return False, f"紀錄檔不是 {SCHEMA}", None
    if not same_name(record.get("image"), image.name):
        return False, f"紀錄寫的是 {record.get('image')}，不是這張", record
    try:
        if record.get("sha256") != sha256(image):
            return False, "圖檔和紀錄對不上（重生或改過圖後沒重寫紀錄）", record
        actual = whole_image(image)
    except (OSError, ValueError) as error:
        return False, f"圖檔讀不了：{error}", record
    if (record.get("format"), record.get("width"), record.get("height")) != actual:
        return False, f"紀錄的格式或尺寸和圖不符（圖是 {actual[0]} {actual[1]}x{actual[2]}）", record
    engine = record.get("engine")
    if not isinstance(engine, str) or engine not in ENGINES:
        return False, f"engine={engine} 不在清單內", record
    if not has_text(record.get("prompt")):
        return False, "沒有記下提示詞", record
    licence = record.get("license")
    if not isinstance(licence, str) or licence not in LICENCES:
        return False, f"license={licence} 不在清單內", record
    # The licence and upload target of a known engine are fixed; a hand-edited record must not turn a
    # non-commercial engine into a commercial one (that would slip past --commercial).
    uploaded, default_licence = ENGINES[engine]
    if engine != "other":
        if licence != default_licence:
            return False, f"engine={engine} 的 license 固定是 {default_licence}，紀錄卻寫 {licence}", record
        if record.get("uploaded_to") != uploaded:
            return False, f"engine={engine} 的 uploaded_to 固定是 {uploaded}，紀錄卻寫 {record.get('uploaded_to')}", record
    elif not has_text(record.get("note")):
        return False, "engine=other 沒有用 note 寫明是哪個工具或模型", record
    if commercial and engine == "other":
        # The licence of an "other" engine is only what someone typed; a paid product needs a person to
        # confirm that tool's terms and handle the image outside this check.
        return False, "engine=other 的授權只是手填的，收費課程或營利用途一律擋下；先人工確認該工具條款再另行處理", record
    if commercial and licence != "provider-terms":
        why = "只能非商業使用" if licence == "non-commercial" else "授權未確認"
        return False, f"engine={engine} {why}，收費課程或營利用途不能用這張", record
    return True, f"engine={engine} license={licence}", record


def is_image_name(path: Path) -> bool:
    """An image by its suffix; macOS writes ._name.png companions on some disks, which are not pictures."""
    return path.suffix.lower() in IMAGE_SUFFIXES and not path.name.startswith("._")


def collect(targets: list[Path]) -> list[Path]:
    images: list[Path] = []
    for target in targets:
        if target.is_dir():
            images += sorted(p for p in target.iterdir() if p.is_file() and is_image_name(p))
        elif target.is_file():
            images.append(target)
        else:
            raise FileNotFoundError(str(target))
    return images


def unchecked_below(targets: list[Path], images: list[Path]) -> list[Path]:
    """Images in subfolders of the given folders that this run does not look at."""
    seen = {p.resolve() for p in images}
    return sorted(p for t in targets if t.is_dir() for p in t.rglob("*")
                  if is_image_name(p) and p.is_file() and p.resolve() not in seen)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="command", required=True)
    w = sub.add_parser("write", help="寫入（或重寫）一張圖的紀錄")
    w.add_argument("--image", type=Path, required=True)
    w.add_argument("--engine", required=True, choices=list(ENGINES))
    group = w.add_mutually_exclusive_group(required=True)
    group.add_argument("--prompt", help="實際送出的提示詞")
    group.add_argument("--prompt-file", type=Path, help="存著實際提示詞的 UTF-8 文字檔")
    w.add_argument("--ref", type=Path, action="append", default=[], help="參考圖（可重複，照順序）")
    w.add_argument("--route", default="", help="怎麼生的，例如 native image tool、media_kit.py image")
    w.add_argument("--note", default="", help="補充；engine=other 時必填")
    w.add_argument("--license", dest="licence", choices=sorted(LICENCES), help="只用在 engine=other")
    c = sub.add_parser("check", help="檢查圖都有對得上的紀錄")
    c.add_argument("targets", nargs="+", type=Path, help="圖檔或資料夾（資料夾只看第一層）")
    c.add_argument("--commercial", action="store_true", help="收費課程或營利用途：擋下不能商用或授權未知的圖")
    a = ap.parse_args(argv)

    if a.command == "write":
        try:
            prompt = a.prompt if a.prompt is not None else a.prompt_file.read_text(encoding="utf-8-sig")
            missing = [str(r) for r in a.ref if not r.is_file()]
            if missing:
                raise ValueError("找不到參考圖：" + "、".join(missing))
            replaced = record_path(a.image).exists()
            path = write_record(a.image, engine=a.engine, prompt=prompt, refs=a.ref, route=a.route,
                                note=a.note, licence=a.licence)
        except (OSError, ValueError) as error:
            print(f"FAIL：{error}")
            return 1
        print(f"RECORD {'replaced' if replaced else 'written'} path={path}")
        return 0

    try:
        images = collect(a.targets)
    except FileNotFoundError as error:
        print(f"FAIL：找不到 {error}")
        return 1
    if not images:
        print("FAIL：沒有找到任何圖檔")
        return 1
    failed = 0
    engines: dict[str, int] = {}
    for image in images:
        ok, message, record = check_image(image, a.commercial)
        print(f"{'OK  ' if ok else 'FAIL'} {image.name}：{message}")
        if ok and record:
            engines[record["engine"]] = engines.get(record["engine"], 0) + 1
        failed += not ok
    below = unchecked_below(a.targets, images)
    if below:
        folders = sorted({str(p.parent) for p in below})
        print(f"NOTE：子資料夾裡還有 {len(below)} 張圖沒查（{'、'.join(folders[:3])}{'…' if len(folders) > 3 else ''}）；"
              "成品有用到就把那個資料夾也列進來。")
    summary = "、".join(f"{k} {v} 張" for k, v in sorted(engines.items())) or "無"
    print(f"{'PASS' if not failed else 'FAIL'}：{len(images)} 張，紀錄有效 {len(images) - failed} 張（{summary}）")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_IMAGE_GENERATOR_SCRIPTS_AI_IMAGE_RECORD_PY_02BF7811C5

# image-generator/scripts/codex_image.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/image-generator/scripts/codex_image.py")"
cat > "{{SYNC_ROOT}}/skills/image-generator/scripts/codex_image.py" <<'AGENT_LAZYPACK_IMAGE_GENERATOR_SCRIPTS_CODEX_IMAGE_PY_1825934439'
#!/usr/bin/env python3
"""Draw one image through another agent's built-in image tool: Codex CLI first, Gemini second.

For an agent without a native image tool (for example Claude). The route is Codex first, Gemini second, and local
Qwen (media-asset-kit) last (decided 2026-11-26), but moving down the route needs the user's say (decided 2026-11-27):
--engines lists only the engines the user has agreed to, in that order, and defaults to codex alone. When they all
fail, the script prints why and an `ASK` line naming the next engine and exits 3; the agent asks the user (wait for
the quota, or allow the next engine) and runs it again. It never moves on by itself.
  codex   `codex exec` runs Codex's own imagegen skill (built-in image_gen) on the user's ChatGPT plan
  gemini  `agy -p` runs AntiGravity's built-in Gemini image model on the user's AntiGravity plan; it runs
          headless in --sandbox with --dangerously-skip-permissions inside a fresh scratch folder
Neither needs an API key or an API script. The prompt and every reference image are uploaded to OpenAI
(codex) or Google (gemini): only attach images the user may upload.
Codex is asked only to draw; the script takes the image from that run's own session folder
($CODEX_HOME/generated_images/<session id>/, the id is in the log header). Asking Codex to save the file itself made it
search other sessions' folders for the newest image: it could take minutes and, with parallel runs, return another
run's image (both seen 2026-11-30). An image.png in the work folder is still used when that folder has none.

  python3 codex_image.py --prompt "..." --out cover.png [--ref a.png --ref b.png] [--shape landscape]
                         [--size 1344x768] [--engines codex[,gemini]] [--record] [--no-overwrite]
                         [--approval concept-card:briefs/concept-card-approval-log.md] [--dry-run]

--shape asks for square / landscape (16:9) / portrait (9:16). Left out, it follows --size (the closest of the three)
or is landscape; a --shape whose orientation contradicts --size is refused. Engines may return another aspect (Codex
used to answer 3:2, since 2026-12 mostly 1672x941), so without --size the script warns when the result is far from
the shape. --size centre-crops to that aspect and scales to exactly that many pixels with ffmpeg, and warns when the
crop threw away a lot. The engine's file only counts when it is a whole PNG, JPEG or WebP; when its format differs
from the --out suffix it is converted with ffmpeg.
Bad input stops with exit 2 before any engine is called: a prompt file that does not exist or is empty, a reference
that is not a whole PNG, JPEG or WebP (Codex would silently draw without it), more than CODEX_MAX_REFS references
for Codex, an --out that is a folder, has another suffix, is one of the references or cannot be written, a --size
nobody can draw, or an ffmpeg that is missing or cannot write the format.
--record also writes <out>.ai.json (engine, prompt, references; format in references/ai-image-record.md).
--no-overwrite stops instead of replacing an existing --out, also when the file appears while the engine draws.
--dry-run does every check below (input, --approval gate, placement) and then prints, per agreed engine, the command
it would run and where the picture and the record would go. It calls no engine, uses no quota, copies no reference and
writes nothing, not even the --out folder; exit codes 2 and 4 are as usual, 0 means the real run would reach the engine.
The picture is checked for completeness, built in a temporary file next to --out and moved into place in one step.
--approval <type>:<approval log> is for the final image of a visual-prompt-kit placement that needs the user's
approvals first (types in APPROVAL_VALIDATORS). Before any engine, the script runs in this process that
placement's approval validator from the sibling visual-prompt-kit skill, with --during-generation (正式生圖 may be
not-started or in-progress, never done), plus the other pre-generation checks in TYPE_INPUTS: validate_visual_dna.py
on <task>/visual-dna.yaml for every type (--style-library adds --library), the Concept Card proposals, the
high-density card plan, the infographic spec. <task> is the folder above briefs/; --approval-input KEY=PATH points
at a file kept elsewhere. A missing input or anything short of PASS exits 4 and no engine runs. An --out inside a
visual-prompt-kit task's assets/images/ (final images only) also exits 4 without --approval, or when the approval log
is another task's or another placement's. Ordinary images and
the preview images (圖面示意) leave it out. Prints `RESULT ok=yes engine=<engine> path=<out>`;
otherwise each engine's reason and log path, then `ASK …` with exit code 3 (after gemini the question is about
local Qwen, which this script does not run). Exit 2 is a bad argument, exit 4 a failed --approval gate, exit 5 a
picture that was drawn but could not be saved (its path is printed; no other engine is tried or asked about).
Stopped by Ctrl-C, SIGTERM or SIGHUP (a command timeout, a closed terminal) it ends the engine with everything that
engine started, removes the copies of the references and exits with 128 + the signal.
Standard library only (Python 3.9+);
--size and format conversion also need ffmpeg.
"""
from __future__ import annotations

import argparse
import contextlib
import errno
import importlib.util
import inspect
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ai_image_record import image_size, sha256, whole_image, write_record  # noqa: E402

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ENGINES = ("codex", "gemini")
ROUTE = ("codex", "gemini", "qwen")   # qwen is media-asset-kit's local image route, not run from here
ASK = 3                               # exit code: the user has to choose before another engine is used
BLOCKED = 4                           # exit code: the --approval gate did not PASS, no engine was run
UNSAVED = 5                           # exit code: the picture was drawn but could not be stored at --out
ENGINE_TIMEOUT = 900                  # seconds
FFMPEG_TIMEOUT = 120                  # seconds, for one picture

# placement -> visual-prompt-kit approval validator; only these final images need --approval
APPROVAL_VALIDATORS = {
    "concept-card": "validate_concept_card_approvals.py",
    "landing-page": "validate_landing_page_approvals.py",
    "high-density-knowledge-card": "validate_high_density_knowledge_card_approvals.py",
    "infographic": "validate_infographic_approvals.py",
    "cover": "validate_cover_approvals.py",
    "carousel": "validate_carousel_approvals.py",
}
# The other checks visual-prompt-kit and this skill require before a final image, per input:
# key -> (default path inside the task folder, where the validator lives, validator script)
APPROVAL_INPUTS = {
    "visual-dna": ("visual-dna.yaml", "vpk", "validate_visual_dna.py"),
    "proposals": ("briefs/concept-card-proposals.md", "vpk", "validate_concept_card_proposals.py"),
    "plan": ("briefs/knowledge-card-content.md", "local", "validate_high_density_knowledge_card_plan.py"),
    "spec": ("infographic.yaml", "vpk", "validate_infographic.py"),
}
TYPE_INPUTS = {   # every placement locks one visual-dna.yaml before its final images (visual-prompt-kit rule)
    "concept-card": ("visual-dna", "proposals"),
    "landing-page": ("visual-dna",),
    "high-density-knowledge-card": ("visual-dna", "plan"),
    "infographic": ("visual-dna", "spec"),
    "cover": ("visual-dna",),
    "carousel": ("visual-dna",),
}
VALIDATOR_DIR = Path(__file__).resolve().parents[2] / "visual-prompt-kit" / "scripts"
LOCAL_DIR = Path(__file__).resolve().parent
# briefs/<name> in a visual-prompt-kit task folder -> placement (carousel and high-density use their own names)
APPROVAL_LOGS = {"concept-card-approval-log.md": "concept-card", "landing-page-approval-log.md": "landing-page",
                 "knowledge-card-approval-log.md": "high-density-knowledge-card",
                 "infographic-approval-log.md": "infographic", "cover-approval-log.md": "cover",
                 "approval-log.md": "carousel"}
CODEX_MAX_REFS = 5   # image_gen takes at most 5 references (whole run lost 2026-12-01; still 5 in its source 2026-12-26)
PROMPT_SUFFIXES = {".txt", ".text", ".md", ".markdown", ".prompt", ".yaml", ".yml", ".json"}
OFFICE_SUFFIXES = {".docx", ".doc", ".rtf", ".odt", ".pages", ".pdf"}   # documents, not plain text
SIZE_SIDES = (16, 16383)   # 16383 is the WebP limit; beyond the others no engine picture survives the crop or scale
SIZE_PIXELS = 100_000_000
SIZE_RATIO = 20


def user_path(value: str) -> Path:
    """Path with a leading ~ expanded; unlike Path.expanduser it leaves an unknown "~name" as it is."""
    return Path(os.path.expanduser(value))


def parse_approval(spec: str) -> tuple[str, Path] | None:
    """'<type>:<log>' split at the first colon (a Windows path keeps its drive colon); None when malformed."""
    kind, sep, log = spec.partition(":")
    kind, log = kind.strip(), log.strip()
    if not sep or kind not in APPROVAL_VALIDATORS or not log:
        return None
    return kind, user_path(log)


def task_folder(log: Path) -> Path:
    """The visual-prompt-kit task folder: approval logs live in <task>/briefs/, visual-dna.yaml in <task>/."""
    log = log.resolve()
    return log.parent.parent if log.parent.name == "briefs" else log.parent


def final_images_task(out: Path) -> Path | None:
    """The folder X when out lies in X/assets/images/, where visual-prompt-kit keeps final images only (previews go
    to the drafts' style-samples/). Names are compared without case: macOS and Windows open Assets/Images too."""
    for folder in out.parents:
        if folder.name.casefold() == "images" and folder.parent.name.casefold() == "assets":
            return folder.parent.parent
    return None


def task_logs(task: Path) -> dict[str, Path]:
    """placement -> approval log for every known log in the task's briefs/."""
    return {kind: task / "briefs" / name for name, kind in APPROVAL_LOGS.items() if (task / "briefs" / name).is_file()}


def placement_problem(out: Path, approval: tuple[str, Path] | None) -> str:
    """Why this approval does not cover a final image at out; "" when it does, or when out is no task's final image.

    Without this, one task's confirmed log would let pictures into another task that nobody approved."""
    task = final_images_task(out)
    if task is None:
        return ""
    logs = task_logs(task)
    if approval is None:
        if not logs:
            return ""
        kind, log = next(iter(logs.items()))
        return (f"--out 在 visual-prompt-kit 任務的正式圖資料夾，正式圖要加 --approval {kind}:{log}；"
                "圖面示意改存 drafts 的 assets/style-samples/。")
    kind, log = approval
    if logs:
        if kind not in logs:
            return f"--out 所在任務沒有 {kind} 的確認紀錄（只有 {'、'.join(logs)}）：{task}"
        if not os.path.samefile(log, logs[kind]):
            return f"確認紀錄不是 --out 所在任務的：給的是 {log}，這個任務的是 {logs[kind]}"
        return ""
    owner = task_folder(log)
    if not any(folder.exists() and os.path.samefile(folder, owner) for folder in out.parents):
        return f"確認紀錄（{log}）屬於另一個資料夾，不是 --out 所在的任務：{task}"
    return ""


def read_prompt(value: str) -> tuple[str, str]:
    """(prompt, problem): the text of --prompt, read from its file when it names one; problem is "" when usable.

    A path that does not exist must not be drawn as if it were the prompt, so one short line that ends like a text
    file's name (PROMPT_SUFFIXES) stops here: a wrong guess costs a full stop, a wrong picture costs quota."""
    line = value.strip()
    if not line:
        return "", "--prompt 是空的。"
    path = user_path(line)
    try:   # a long prompt is not a path: the OS refuses names over 255 bytes ("File name too long")
        is_file, is_folder = len(line) < 1024 and path.is_file(), len(line) < 1024 and path.is_dir()
    except (OSError, ValueError):
        is_file = is_folder = False
    escape = "（真的要拿這串字當提示詞，就在結尾加句號）"
    if is_folder:
        return "", f"--prompt 給的是資料夾，要給提示詞檔或文字：{line}{escape}"
    one_line = "\n" not in line and len(line) < 255
    if one_line and Path(line).suffix.lower() in OFFICE_SUFFIXES:
        return "", f"--prompt 只讀純文字檔（UTF-8），先把內容存成 .txt 或 .md：{line}{escape}"
    if is_file:
        try:
            text = path.read_text(encoding="utf-8-sig").strip()
        except (OSError, UnicodeDecodeError) as error:
            return "", f"提示詞檔讀不了（要 UTF-8 文字檔）：{path}（{error}）"
        text = text.strip("\ufeff").strip()
        return text, "" if text else f"提示詞檔是空的：{path}"
    if one_line and Path(line).suffix.lower() in PROMPT_SUFFIXES:
        return "", f"--prompt 看起來是檔案路徑，但找不到這個檔：{line}{escape}"
    return value, ""


def out_problem(out: Path, refs: list[Path]) -> str:
    """Why this --out cannot be used, checked before an engine spends quota; "" when it can."""
    if out.is_dir():
        return f"--out 是資料夾，要寫到檔名：{out}"
    if out.suffix.lower() not in SUFFIX_FORMATS:
        return f"--out 的副檔名只能是 {'、'.join(SUFFIX_FORMATS)}：{out.name}"
    for ref in refs:
        if ref.resolve() == out or (out.exists() and os.path.samefile(ref, out)):
            return f"--out 和參考圖是同一個檔，會蓋掉原圖：{out.name}；換一個檔名。"
    return ""


def size_problem(size: tuple[int, int]) -> str:
    """Why nobody can draw this --size; "" when it is sensible."""
    low, high = SIZE_SIDES
    if min(size) < low or max(size) > high or size[0] * size[1] > SIZE_PIXELS:
        return f"--size 每邊要在 {low} 到 {high} 之間，總像素不超過 {SIZE_PIXELS // 1_000_000} 百萬：{size[0]}x{size[1]}"
    if max(size) > SIZE_RATIO * min(size):
        return f"--size 太細長（超過 {SIZE_RATIO}:1），裁切後幾乎不剩畫面：{size[0]}x{size[1]}；長圖改成分區各畫一張。"
    return ""


def encoder_problem(suffix: str, size: tuple[int, int] | None) -> str:
    """Why ffmpeg could not produce the --out format; "" when it can. A plain PNG needs no ffmpeg: engines send PNG."""
    if not size and suffix.lower() == ".png":
        return ""
    if not shutil.which("ffmpeg"):
        return ("--size" if size else f"存成 {suffix}") + " 需要 ffmpeg。"
    encoder = {"png": "png", "jpeg": "mjpeg", "webp": "libwebp"}[SUFFIX_FORMATS[suffix.lower()]]
    listed = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], stdin=subprocess.DEVNULL, capture_output=True)
    if not re.search(rb"^\s*V\S*\s+" + encoder.encode() + rb"\s", listed.stdout, re.M):
        return f"這個 ffmpeg 沒有 {encoder} 編碼器，存不了 {suffix}；改存 .png，或改用有這個編碼器的 ffmpeg（{shutil.which('ffmpeg')}）。"
    return ""


def write_problem(out: Path) -> str:
    """Why nothing can be stored at out, tried for real before an engine spends quota; "" when it works."""
    try:
        out.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(prefix=".write-test-", dir=out.parent):
            pass
    except OSError as error:
        return f"--out 的資料夾不能寫入：{out.parent}（{error.strerror or error}）"
    if out.exists() and not os.access(out, os.W_OK):
        return f"--out 已有一個唯讀的檔，不覆寫：{out}"
    return ""


def closest_shape(size: tuple[int, int]) -> str:
    """The --shape whose centre crop to size loses the least."""
    return min(SHAPE_RATIOS, key=lambda name: abs(math.log(size[0] / size[1] / SHAPE_RATIOS[name])))


def run_validator(script: Path, args: list[str]) -> bool:
    """Run one validator's main() in this process; True only when it returns or exits with the int 0.

    Fails closed: a missing script, a failed import (for example no PyYAML), an argparse exit, a non-int result
    (None, False) or any exception all count as not passed. The validator's folder is put first on sys.path while
    it runs, so it can import its sibling modules; sys.path is restored afterwards and those modules are dropped from sys.modules afterwards, so a
    same-named module from another skill's folder never answers for them."""
    if not script.is_file():
        print(f"STOP：找不到驗證器 {script}。")
        return False
    folder = str(script.parent.resolve())
    saved_argv, saved_path, saved_modules = sys.argv[:], sys.path[:], set(sys.modules)
    sys.path.insert(0, folder)
    try:
        sys.argv = [str(script), *args]   # validators whose main() takes no argv read sys.argv
        spec = importlib.util.spec_from_file_location(f"gate_{script.stem}", script)
        module = importlib.util.module_from_spec(spec)
        with contextlib.redirect_stderr(sys.stdout):   # argparse errors land next to the STOP line
            spec.loader.exec_module(module)
            code = module.main(args) if inspect.signature(module.main).parameters else module.main()
    except SystemExit as error:
        code = error.code
    except ModuleNotFoundError as error:
        print(f"STOP：{script.name} 需要 {error.name}；改用 python-tools-python 執行 codex_image.py。")
        return False
    except Exception as error:   # a broken validator must not open the gate
        print(f"STOP：{script.name} 執行失敗（{type(error).__name__}: {error}）。")
        return False
    finally:
        sys.argv = saved_argv
        sys.path[:] = saved_path   # also drops any sys.path.insert the validator made itself
        for name in set(sys.modules) - saved_modules:
            origin = getattr(sys.modules.get(name), "__file__", None) or ""
            if origin and str(Path(origin).resolve().parent) == folder:
                del sys.modules[name]
    return type(code) is int and code == 0   # False, None or a string never opens the gate


def approval_gate(kind: str, log: Path, inputs: dict[str, Path] | None = None, library: Path | None = None) -> bool:
    """Every check the placement needs before its final image; True only when all of them PASS.

    The approval validator runs with --during-generation; the other inputs default to fixed names in the task
    folder (APPROVAL_INPUTS) and a missing one blocks. All checks run so the user sees every problem at once.
    Every path is checked to be a file and passed absolute: a validator would answer "-h" with its help and a 0."""
    folders = {"vpk": VALIDATOR_DIR, "local": LOCAL_DIR}
    if not log.is_file():
        print(f"STOP：找不到確認紀錄 {log}，沒有呼叫任何引擎。")
        return False
    log = log.resolve()
    task = task_folder(log)
    args = [str(log), "--during-generation"]
    if kind == "infographic":   # its log records a fingerprint of the confirmed content; compare it with this spec
        spec = (inputs or {}).get("spec") or task / APPROVAL_INPUTS["spec"][0]
        args += ["--spec", str(spec.resolve())] if spec.is_file() else []
    ok = run_validator(VALIDATOR_DIR / APPROVAL_VALIDATORS[kind], args)
    for key in TYPE_INPUTS[kind]:
        default, where, script = APPROVAL_INPUTS[key]
        path = (inputs or {}).get(key) or task / default
        if not path.is_file():
            print(f"STOP：{kind} 的正式生圖要有 {key}（{path}）；檔案放在別處時加 --approval-input {key}=<路徑>。")
            ok = False
            continue
        args = [str(path.resolve())]
        if key == "visual-dna":
            if kind == "concept-card":
                args += ["--placement", "concept-card"]
            if library:
                args += ["--library", str(library.resolve())]
        ok = run_validator(folders[where] / script, args) and ok
    if not ok:
        print(f"STOP：{kind} 的生圖前驗證沒有全部 PASS（{log}），沒有呼叫任何引擎；回到 visual-prompt-kit 補完再重跑。")
    return ok


def ask_line(tried: list[str]) -> str | None:
    """The question for the user when every allowed engine failed, or None at the end of the route."""
    last = max(ROUTE.index(e) for e in tried if e in ROUTE)
    if last + 1 >= len(ROUTE):
        return None
    nxt = ROUTE[last + 1]   # the next step down the route after the furthest engine already tried
    how = (f"同意後加 --engines {','.join(tried + ['gemini'])} 重跑（提示詞與參考圖會送到 Google）" if nxt == "gemini" else
           "同意後改用 media-asset-kit 的本機生圖（Qwen，只能在 Apple Silicon Mac，不能商用）")
    return (f"ASK：{'、'.join(tried)} 沒畫出來。換到 {nxt} 之前要先問使用者：等額度恢復再重跑，或{how}。"
            "被安全機制擋下時，先改寫畫面再試。")
SHAPES = {"square": "Square image.", "landscape": "Wide landscape image (16:9).", "portrait": "Tall portrait image (9:16)."}
SHAPE_RATIOS = {"square": 1.0, "landscape": 16 / 9, "portrait": 9 / 16}
SHAPE_TOLERANCE = 0.03   # relative; a 3:2 image (1536x1024) is about 16% off 16:9 and gets the warning
CROP_KEPT = 0.7          # with --size: warn when the centre crop keeps less than this part of the picture
RECORD_ENGINES = {"codex": "codex-cli", "gemini": "gemini-cli"}


def task_text(engine: str, prompt: str, shape: str, refs: list[str]) -> str:
    tool = ("your imagegen skill (built-in image_gen tool, NOT a CLI or API fallback)" if engine == "codex"
            else "your built-in image generation tool (Gemini image model), not a script or API call")
    if not refs:
        note = ""
    elif engine == "codex":
        note = ("The attached images are references, in order: "
                + ", ".join(f"image{i}" for i in range(1, len(refs) + 1))
                + ". In the prompt, <imageN> or Image N means the N-th attached image.\n\n")
    else:
        note = ("The reference images are these files in the current working directory, in order: "
                + ", ".join(f"image{i} = {name}" for i, name in enumerate(refs, 1))
                + ". In the prompt, <imageN> or Image N means that file.\n\n")
    if engine == "codex":
        # The script takes the image from this session's own folder (codex_session_image). Asking Codex to save it
        # made it search every session's folder for the newest file: minutes lost, and sometimes another run's image.
        finish = ("Generate exactly one image with one call, then stop. Do not save, copy, move, convert or search "
                  "for any file, and do not run shell commands: the image is collected automatically from this session.")
        tail = ""
    else:
        finish = ("Generate exactly one image with one call, then save the final PNG in the current working "
                  "directory as image.png. Do not edit or create any other file.")
        tail = "\n\nFinally print the saved file path."
    return f"Use {tool}. {finish}\n\n{SHAPES[shape]}\n\n{note}Prompt:\n{prompt}{tail}"


def copy_refs(refs: list[Path], work: Path) -> list[str]:
    """Copy the references into the scratch folder as ref1.png, ref2.jpg… (suffix from the real format); the names.

    Codex's -i splits a path at commas and agy only reads its working folder, so both get these copies."""
    names = []
    for i, ref in enumerate(refs, 1):
        try:
            suffix = {"png": ".png", "jpeg": ".jpg", "webp": ".webp"}[image_size(ref)[0]]
        except (OSError, ValueError):
            suffix = ref.suffix.lower()
        shutil.copyfile(ref, work / f"ref{i}{suffix}")
        names.append(f"ref{i}{suffix}")
    return names


def discard_refs(work: Path) -> None:
    """Take the reference copies out of a scratch folder that stays: they may be private photos."""
    for copy in work.glob("ref[0-9]*"):
        with contextlib.suppress(OSError):
            copy.unlink()


class Stopped(BaseException):
    """Ctrl-C, SIGTERM or SIGHUP; a BaseException so that no `except Exception` swallows it."""


class Stopper:
    """While active, those signals end the run as Stopped, so that every `finally` still runs: Python's default for
    SIGTERM and SIGHUP is to die on the spot, with the engine (in a process group of its own) drawing on. A signal the
    caller ignores (nohup) stays ignored."""

    def __init__(self) -> None:
        self.old: dict = {}
        self.caught = 0
        self.holding = False

    def __enter__(self) -> "Stopper":
        self.caught, self.holding = 0, False
        for name in ("SIGINT", "SIGTERM", "SIGHUP"):
            sig = getattr(signal, name, None)
            if sig is not None and signal.getsignal(sig) in (signal.SIG_DFL, signal.default_int_handler):
                with contextlib.suppress(ValueError):   # not the main thread
                    self.old[sig] = signal.signal(sig, self.on_signal)
        return self

    def __exit__(self, *_error) -> None:
        for sig, handler in self.old.items():
            signal.signal(sig, handler)
        self.old = {}

    def on_signal(self, number: int, _frame) -> None:
        if self.caught:
            return   # already on the way out: a second one must not cut the cleaning short
        self.caught = number
        if not self.holding:
            raise Stopped

    @contextlib.contextmanager
    def held(self):
        """A step that must not be cut in half (a process that was started but is not known yet, or is being stopped):
        a signal during it takes effect right after it."""
        self.holding = True
        try:
            yield
        finally:
            self.holding = False
        if self.caught:
            raise Stopped


STOPPER = Stopper()


ENGINE_CLI = {"codex": ("codex", "codex CLI"), "gemini": ("agy", "agy (AntiGravity CLI)")}
ENGINE_SENDS_TO = {"codex": "OpenAI", "gemini": "Google"}


def engine_command(engine: str, exe: str, prompt: str, shape: str, refs: list[Path], effort: str,
                   model: str = "") -> tuple[list[str], bytes | None]:
    """The command one engine is run with and what goes to its stdin. Building it starts nothing."""
    task = task_text(engine, prompt, shape, [ref.name for ref in refs])
    if engine == "codex":
        # --effort is the dedicated flag; `-c model_reasoning_effort=...` is marked deprecated in `codex exec --help`.
        cmd = [exe, "exec", "--skip-git-repo-check", "-s", "workspace-write", "--effort", effort]
        if model:
            cmd += ["-m", model]
        # "-" (task on stdin: codex.cmd mangles long arguments) goes before the images: -i takes every value after it,
        # so a trailing "-" is read as one more image.
        cmd.append("-")
        for ref in refs:
            cmd += ["-i", str(ref)]
        return cmd, task.encode("utf-8")
    return [exe, "--sandbox", "--dangerously-skip-permissions", "--print-timeout", "600s", "-p", task], None


def dry_run(engines: list[str], prompt: str, shape: str, refs: list[Path], effort: str, model: str, out: Path,
            size: str, record: bool, approval: tuple[str, Path] | None) -> int:
    """Print what a real run would do. Starts no engine, copies no reference, creates no file or folder."""
    print("DRY-RUN：下面是正式執行會做的事。這次沒有呼叫任何引擎、沒有用額度、沒有寫任何檔。")
    for engine in engines:
        exe = shutil.which(ENGINE_CLI[engine][0])
        # the real run hands over copies named ref1.png, ref2.jpg… in a scratch folder made for that run
        copies = [Path("<暫存資料夾>") / f"ref{i}{ref.suffix.lower()}" for i, ref in enumerate(refs, 1)]
        cmd, stdin = engine_command(engine, exe or ENGINE_CLI[engine][0], prompt, shape, copies, effort,
                                    model if engine == "codex" else "")
        if stdin is None:   # agy takes the task as its last argument; do not print the whole prompt
            cmd = [*cmd[:-1], f"<任務文字 {len(cmd[-1])} 字>"]
        found = "" if exe else f"（這台找不到 {ENGINE_CLI[engine][1]}，正式執行時這個引擎會失敗）"
        print(f"DRY-RUN engine={engine} 指令：{' '.join(cmd)}" + (f" ＜ 任務文字 {len(stdin.decode('utf-8'))} 字從 stdin 送入" if stdin else "") + found)
        print(f"DRY-RUN engine={engine} 會送到 {ENGINE_SENDS_TO[engine]}：提示詞 {len(prompt)} 字、參考圖 {len(refs)} 張")
    where = "已存在，會被覆寫" if out.exists() else "還不存在" if out.parent.is_dir() else "資料夾還不存在，正式執行時會建立"
    if out.parent.is_dir() and not os.access(out.parent, os.W_OK):
        where += "；資料夾目前不能寫入，正式執行會在這裡停下"
    print(f"DRY-RUN 輸出：{out}（{where}）；--shape {shape}" + (f"、--size {size}" if size else "、沒有 --size（尺寸由引擎決定）"))
    print("DRY-RUN 紀錄：" + (f"{out}.ai.json" if record else "不寫（沒有 --record）")
          + ("；核准閘門：已通過 " + approval[0] if approval else "；核准閘門：沒有 --approval"))
    print(f"RESULT ok=dry-run engines={','.join(engines)} path={out}")
    return 0


def run_engine(engine: str, prompt: str, shape: str, refs: list[Path], work: Path, effort: str,
               model: str = "") -> Path | None:
    """Run one engine in its own scratch folder, where copy_refs has put the references; returns the picture or None
    (the log stays in the folder)."""
    log = work / f"{engine}.log"
    exe = shutil.which(ENGINE_CLI[engine][0])   # codex.cmd on Windows
    if not exe:
        log.write_text(f"{ENGINE_CLI[engine][1]} not found", encoding="utf-8")
        return None
    cmd, stdin = engine_command(engine, exe, prompt, shape, refs, effort, model)
    run_logged(cmd, work, log, stdin)
    if engine == "codex":
        own = codex_session_image(log)
        if own is not None:
            return own
    out = work / "image.png"
    return out if out.exists() and out.stat().st_size > 0 else None


def run_logged(cmd: list[str], work: Path, log: Path, stdin: bytes | None) -> None:
    """Run cmd in work with its output in log. After ENGINE_TIMEOUT, or when this run is stopped, the whole process
    group is stopped: the CLIs start helpers that would go on drawing, and writing into the folder, on their own."""
    process, timed_out = None, False
    with open(log, "wb") as fh:
        try:
            with STOPPER.held():
                process = subprocess.Popen(cmd, cwd=work, stdout=fh, stderr=subprocess.STDOUT,
                                           stdin=subprocess.DEVNULL if stdin is None else subprocess.PIPE,
                                           start_new_session=os.name != "nt")
            process.communicate(stdin, timeout=ENGINE_TIMEOUT)
        except OSError as error:
            fh.write(f"cannot run {cmd[0]}: {error}".encode("utf-8"))
        except subprocess.TimeoutExpired:
            timed_out = True
        finally:
            if process is not None and process.returncode is None:
                with STOPPER.held():
                    stop_group(process)
        if timed_out:
            fh.write(b"\n[timeout]")


def stop_group(process: subprocess.Popen) -> None:
    """End a process and everything it started, then collect it."""
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(process.pid)], stdin=subprocess.DEVNULL, capture_output=True)
    else:
        with contextlib.suppress(ProcessLookupError, PermissionError):
            os.killpg(process.pid, signal.SIGKILL)
    process.wait()
    if process.stdin:   # the prompt pipe stays open when communicate() was interrupted
        with contextlib.suppress(OSError):
            process.stdin.close()


def codex_home() -> Path:
    return user_path(os.environ.get("CODEX_HOME") or "~/.codex")


def session_id(text: str) -> str | None:
    """The session id from a Codex CLI log header."""
    found = re.search(r"^session id:\s*([0-9a-fA-F-]{36})\s*$", text, re.M)
    return found.group(1) if found else None


def image_tool_error(session: str) -> str:
    """What image_gen itself answered when it failed in this session, from the session's rollout file; "" when nothing.

    The CLI log only has the agent's own words, which may leave out the reason and the reset time."""
    try:
        for path in (codex_home() / "sessions").rglob(f"rollout-*{session}.jsonl"):
            found = re.findall(r"image generation failed: .{0,600}", path.read_text(encoding="utf-8", errors="replace"))
            if found:
                return found[-1].replace("\\", "")
    except OSError:
        pass
    return ""


def codex_session_image(log: Path) -> Path | None:
    """The newest image Codex saved in this run's own session folder; None when the log or the folder has none.

    Codex keeps each session's images in $CODEX_HOME/generated_images/<session id>/ and prints the id in the log
    header. The agent's own copy (image.png) is not trusted: when several runs finish within seconds of each other it
    may copy another session's newer image (2026-11-30, a mother's portrait came back as her daughter's)."""
    try:
        session = session_id(log.read_text(encoding="utf-8", errors="replace"))
    except OSError:
        return None
    if not session:
        return None
    folder = codex_home() / "generated_images" / session
    images = [p for p in folder.glob("*") if p.is_file() and p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")]
    images = [p for p in images if readable_image(p)] or images   # a half-written file does not hide a whole one
    return max(images, key=lambda p: p.stat().st_mtime) if images else None


def readable_image(path: Path | None) -> tuple[int, int] | None:
    """(width, height) when the file really is a whole PNG, JPEG or WebP; None otherwise (a text file, or a picture
    that was cut short)."""
    if path is None:
        return None
    try:
        _, width, height = whole_image(path)
    except (OSError, ValueError):
        return None
    return width, height


def flatten(raw: Path, dst: Path) -> str:
    """Extra ffmpeg filter for a JPEG made from a picture that may be transparent: put it on white (JPEG has no
    transparency and would show the hidden colours, usually black)."""
    if SUFFIX_FORMATS.get(dst.suffix.lower()) != "jpeg" or image_size(raw)[0] == "jpeg":
        return ""
    return ",format=rgba,split[bg][fg];[bg]drawbox=c=white@1:t=fill:replace=1[white];[white][fg]overlay=format=rgb"


def ffmpeg_image(raw: Path, dst: Path, filters: str) -> bool:
    """One picture through ffmpeg; OSError when there is no ffmpeg. Its default JPEG quality is visibly poor."""
    quality = ["-q:v", "2"] if SUFFIX_FORMATS.get(dst.suffix.lower()) == "jpeg" else []
    with STOPPER.held():   # stopped half-way it would go on writing dst after the caller has cleaned up
        try:
            return subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-filter_complex", filters,
                                   "-frames:v", "1", *quality, str(dst)], stdin=subprocess.DEVNULL, timeout=FFMPEG_TIMEOUT).returncode == 0
        except subprocess.TimeoutExpired:
            return False


def fit(raw: Path, dst: Path, w: int, h: int) -> bool:
    """Centre-crop raw to w:h and scale it to exactly w x h; False (never a traceback) when that fails."""
    size = readable_image(raw)
    if not size:
        return False
    sw, sh = size
    if sw / sh > w / h:
        cw, ch = round(sh * w / h), sh
    else:
        cw, ch = sw, round(sw * h / w)
    crop = f"crop={cw}:{ch}:{(sw - cw) // 2}:{(sh - ch) // 2},scale={w}:{h}:flags=lanczos"
    try:
        return ffmpeg_image(raw, dst, crop + flatten(raw, dst)) and readable_image(dst) == (w, h)
    except OSError:
        return False


SUFFIX_FORMATS = {".png": "png", ".jpg": "jpeg", ".jpeg": "jpeg", ".webp": "webp"}


def place(raw: Path, dst: Path) -> bool:
    """Copy raw to dst; when the bytes are another format than dst's suffix (an engine may save a JPEG as
    image.png), convert with ffmpeg so out.png really is a PNG. False when that cannot be done."""
    try:
        fmt = image_size(raw)[0]
    except (OSError, ValueError):
        return False
    want = SUFFIX_FORMATS.get(dst.suffix.lower())
    if want is None or want == fmt:
        shutil.copyfile(raw, dst)
        return True
    try:
        ok = ffmpeg_image(raw, dst, "null" + flatten(raw, dst))
    except OSError:
        print(f"WARN：引擎存的是 {fmt}，要轉成 {dst.suffix} 需要 ffmpeg。")
        return False
    try:
        ok = ok and whole_image(dst)[0] == want
    except (OSError, ValueError):
        ok = False
    if ok:
        print(f"NOTE：引擎存的是 {fmt}，已轉成 {want}。")
    return ok


def store(raw: Path, out: Path, size: tuple[int, int] | None, keep_existing: bool) -> tuple[str, str]:
    """Build the picture in a temporary file next to out and move it into place in one step; (sha256, problem).

    A failure leaves an existing out untouched. keep_existing also refuses a file that appeared since the start."""
    temp = None
    try:
        handle, name = tempfile.mkstemp(prefix=f".{out.stem[:40]}-", suffix=out.suffix, dir=out.parent)
        os.close(handle)
        temp = Path(name)
        if not (fit(raw, temp, *size) if size else place(raw, temp)):
            return "", "裁切、縮放或轉檔失敗（看上面的 ffmpeg 訊息）"
        mask = os.umask(0)
        os.umask(mask)
        temp.chmod(out.stat().st_mode & 0o777 if out.exists() else 0o666 & ~mask)   # mkstemp made it private
        digest = sha256(temp)
        if not keep_existing:
            os.replace(temp, out)
            return digest, ""
        try:
            os.link(temp, out)
        except FileExistsError:
            raise
        except OSError:   # a disk without hard links: create the name exclusively, then fill it
            with open(out, "xb") as target, open(temp, "rb") as source:
                shutil.copyfileobj(source, target)
        return digest, ""
    except FileExistsError:
        return "", f"{out.name} 在畫圖期間已經出現，--no-overwrite 不覆寫"
    except OSError as error:
        return "", f"寫不進 {out.parent}（{error.strerror or error}）"
    finally:
        if temp is not None:
            with contextlib.suppress(OSError):
                temp.unlink()


def shape_warning(size: tuple[int, int], shape: str) -> str | None:
    """A warning when the image is far from the requested shape (no --size given)."""
    width, height = size
    want = SHAPE_RATIOS[shape]
    off = abs(width / height - want) / want
    if off <= SHAPE_TOLERANCE:
        return None
    return (f"WARN：實際是 {width}x{height}，和 --shape {shape} 的比例差 {off:.0%}；"
            "需要剛好的比例時加 --size 寬x高 重跑，或交給後續流程裁切（裁切會切掉邊緣）。")


def crop_warning(got: tuple[int, int], size: tuple[int, int]) -> str | None:
    """A warning when the --size centre crop threw away a large part of the picture."""
    have, want = got[0] / got[1], size[0] / size[1]
    kept = min(have / want, want / have)
    if kept >= CROP_KEPT:
        return None
    return (f"WARN：引擎畫的是 {got[0]}x{got[1]}，置中裁成 {size[0]}x{size[1]} 切掉了約 {1 - kept:.0%} 的畫面；"
            "看圖確認主體和文字沒被切掉，不行就重生（長圖改成分區各畫一張）。")


def why(log: Path, prompt: str) -> str:
    """Name the real reason from the engine's log, so a slow local fallback does not look like a hang.

    The prompt is echoed in the log, so it is removed first: words in it must not read as an error."""
    try:
        full = log.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return "沒有留下 log"
    session = session_id(full)   # from the header, before a long log is cut to its end
    # The log echoes the prompt as lines of its own; only those go, so that a prompt like "limit" does not eat the
    # word out of the error message.
    text = re.sub(r"(?m)^[^\S\n]*" + re.escape(prompt.strip()) + r"[ \t\r]*$", "", full)[-20000:] if prompt.strip() else full[-20000:]
    if text.strip() in ("codex CLI not found", "agy (AntiGravity CLI) not found"):   # written by run_engine itself
        return "這台沒有裝這個 CLI"
    if session:
        text += "\n" + image_tool_error(session)
    if re.search(r"usage[ _]limit", text, re.I):   # Codex: "You've hit your usage limit ... try again at 10:28 PM."
        m = re.search(r"try again at ([^.\n]+)", text, re.I)
        epoch = re.search(r"resets_at\W+(\d{9,11})\b", text)   # image_gen's own 429 answer
        when = m.group(1).strip() if m else (
            time.strftime("%m/%d %H:%M", time.localtime(int(epoch.group(1)))) if epoch else "")
        return "額度用完" + (f"，{when} 後恢復" if when else "")
    if re.search(r"moderation_blocked|rejected by (?:the|our) safety system", text, re.I):
        return "被安全機制擋下；先改寫畫面再試，不靠換引擎硬做"
    if re.search(r"RESOURCE_EXHAUSTED|QUOTA_EXHAUSTED|429 Too Many|reset after \d", text):
        # Gemini 429; the agent words it differently each time: an ISO time "2026-11-27T15:44:25Z" when it
        # gives one, else the API's "reset after 3h2m52s", else any "1h27m41s"-style duration in its summary
        iso = re.search(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)Z", text)
        dur = re.search(r"reset after (\d+h\d+m\d+s|\d+m\d+s|\d+h|\d+m|\d+s)", text) or \
            re.search(r"(\d+h\d+m\d+s|\d+m\d+s)", text)
        when = ""
        if iso:
            import calendar
            when = time.strftime("%H:%M", time.localtime(calendar.timegm(time.strptime(iso.group(1), "%Y-%m-%dT%H:%M:%S"))))
        elif dur:
            secs = sum(int(n) * {"h": 3600, "m": 60, "s": 1}[u] for n, u in re.findall(r"(\d+)([hms])", dur.group(1)))
            when = time.strftime("%H:%M", time.localtime(log.stat().st_mtime + secs))
        return "額度用完" + (f"，{when} 後恢復" if when else "")
    if re.search(r"\bUNAVAILABLE\b|No capacity available|\b503\b[^\n]{0,40}(?:Unavailable|overloaded|error)|model is overloaded", text, re.I):
        return "伺服器忙（503），不是額度或登入的問題；等幾分鐘再試一次"
    if re.search(r"invalidated oauth token|token_revoked|refresh token was|Not logged in|log in again", text, re.I):
        return "登入失效，要重新登入（Codex 在終端機跑 codex login；AntiGravity 開 App 登入）"
    if text.rstrip().endswith("[timeout]"):
        return f"{ENGINE_TIMEOUT // 60} 分鐘內沒畫完"
    if session:   # a Codex CLI log; that session's folder holds the image
        return ("Codex 有執行，但這次 session 的資料夾裡沒有圖：可能被安全機制擋下或沒畫成功，"
                "也可能 Codex 改了存圖位置（查 $CODEX_HOME/generated_images/<session id>/），細節看 log")
    return "沒裝、沒登入、額度用完或被安全機制擋下，細節看 log"


def main(argv: list[str] | None = None) -> int:
    try:
        with STOPPER:
            return run(argv)
    except Stopped:
        with contextlib.suppress(OSError):   # the terminal may be gone
            print(f"STOP：收到停止訊號（{signal.Signals(STOPPER.caught).name}），引擎已停掉。", flush=True)
        return 128 + STOPPER.caught


def run(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--prompt", required=True, help="prompt text, or a path to a UTF-8 text file")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--ref", type=Path, action="append", default=[], help="reference image (repeat; order matters)")
    ap.add_argument("--shape", choices=list(SHAPES),
                    help="default: the one closest to --size, or landscape without --size (portrait for the "
                         "9:16 knowledge card)")
    ap.add_argument("--size", help="exact output size WxH, e.g. 1344x768 (centre crop + scale)")
    ap.add_argument("--engines", default="codex",
                    help="engines the user agreed to, in order (codex, gemini); the next one needs the user's say")
    ap.add_argument("--effort", default="medium", help="Codex reasoning effort")
    ap.add_argument("--model", default="",
                    help="Codex model id for this call; omit to use the Codex config default. "
                         "Only when the user asks for a specific model.")
    ap.add_argument("--record", action="store_true",
                    help="also write <out>.ai.json with the engine, prompt and references (references/ai-image-record.md)")
    ap.add_argument("--no-overwrite", action="store_true",
                    help="stop (exit 2) instead of replacing an existing --out file; use a versioned name to redo")
    ap.add_argument("--approval-input", action="append", default=[], metavar="KEY=PATH",
                    help="with --approval: a check input outside its default place in the task folder "
                         f"(keys: {', '.join(APPROVAL_INPUTS)})")
    ap.add_argument("--style-library", type=Path,
                    help="with --approval: the Style Library styles.yaml (needed when visual-dna.yaml has style.source=library)")
    ap.add_argument("--dry-run", action="store_true",
                    help="run every check, then print the command per engine and where the picture would go; "
                         "no engine is called and nothing is written")
    ap.add_argument("--approval", metavar="TYPE:LOG",
                    help="final image of a placement that needs approvals: run its visual-prompt-kit validator first "
                         f"and stop (exit 4) unless PASS; TYPE is one of {', '.join(APPROVAL_VALIDATORS)}")
    a = ap.parse_args(argv)
    prompt, problem = read_prompt(a.prompt)
    if problem:
        print(f"STOP：{problem}")
        return 2
    engines = list(dict.fromkeys(e.strip() for e in a.engines.split(",") if e.strip()))
    bad = [e for e in engines if e not in ENGINES]
    if not engines or bad:
        print(f"STOP：--engines 只能是 {', '.join(ENGINES)}（逗號分隔）。")
        return 2
    a.ref = [user_path(str(r)) for r in a.ref]
    for path in [*a.ref, user_path(str(a.out))]:
        try:
            os.lstat(path)
        except OSError as error:   # each system has its own limit; it refuses to even look such a name up
            if error.errno == errno.ENAMETOOLONG:
                print(f"STOP：檔名或資料夾名稱太長，系統不收：{path.name[:40]}…")
                return 2
    missing = [str(r) for r in a.ref if not r.is_file()]
    if missing:
        print("STOP：找不到參考圖：" + "、".join(missing))
        return 2
    broken = [str(r) for r in a.ref if not readable_image(r)]
    if broken:   # Codex drops such a file from the request without a word and draws anyway
        print("STOP：參考圖不是完整、讀得到的 PNG、JPEG 或 WebP，引擎會當作沒附就畫：" + "、".join(broken))
        return 2
    if "codex" in engines and len(a.ref) > CODEX_MAX_REFS:
        print(f"STOP：Codex 一次最多收 {CODEX_MAX_REFS} 張參考圖，這次給了 {len(a.ref)} 張；先減少（例如身高對照由樣張承擔）。")
        return 2
    size = None
    if a.size:
        try:
            size = tuple(int(x) for x in a.size.lower().split("x"))
            assert len(size) == 2 and min(size) > 0
        except Exception:
            print("STOP：--size 要寫成 寬x高，例如 1344x768。")
            return 2
    card = (a.approval or "").split(":")[0].strip() == "high-density-knowledge-card"   # always one 9:16 portrait card
    shape = a.shape or (closest_shape(size) if size else "portrait" if card else "landscape")
    if card and (shape != "portrait" or (size and abs(size[0] - size[1] * 9 / 16) > 1)):
        print(f"STOP：知識圖卡固定是 9:16 直式，這次要的是 --shape {shape}" + (f" --size {a.size}" if size else "")
              + "；改用 --shape portrait --size 1080x1920。")
        return 2
    if size and ((shape == "landscape" and size[0] < size[1]) or (shape == "portrait" and size[0] > size[1])):
        print(f"STOP：--shape {shape} 和 --size {a.size} 的方向相反，會切掉大半張；改用 --shape {closest_shape(size)} 或拿掉 --shape。")
        return 2
    out = user_path(str(a.out)).resolve()
    problem = (size_problem(size) if size else "") or out_problem(out, a.ref) or encoder_problem(out.suffix, size)
    if problem:
        print(f"STOP：{problem}")
        return 2
    if a.no_overwrite and out.exists():
        print(f"STOP：{out.name} 已存在，--no-overwrite 不覆寫；重生請用版本化檔名（例如加 _v2）。")
        return 2
    approval, approved = None, {}
    if a.approval is not None:
        approval = parse_approval(a.approval)
        if approval is None:
            print(f"STOP：--approval 要寫成 類型:核准紀錄檔，類型只能是 {', '.join(APPROVAL_VALIDATORS)}。")
            return 2
        inputs = {}
        for item in a.approval_input:
            key, sep, value = item.partition("=")
            if not sep or key.strip() not in TYPE_INPUTS[approval[0]] or not value.strip():
                print(f"STOP：--approval-input 要寫成 鍵=路徑；{approval[0]} 可用的鍵：{', '.join(TYPE_INPUTS[approval[0]])}。")
                return 2
            inputs[key.strip()] = user_path(value.strip())
        library = user_path(str(a.style_library)) if a.style_library else None
        if not approval_gate(*approval, inputs=inputs, library=library):
            return BLOCKED
        log = approval[1].resolve()
        try:
            shown = Path(os.path.relpath(log, out.parent)).as_posix()
        except ValueError:   # another drive on Windows
            shown = log.name
        approved = {"approval": {"type": approval[0], "log": shown, "sha256": sha256(log)}}
    elif a.approval_input or a.style_library:
        print("STOP：--approval-input 和 --style-library 只能搭配 --approval 使用。")
        return 2
    problem = placement_problem(out, approval)
    if problem:
        print(f"STOP：{problem} 沒有呼叫任何引擎。")
        return BLOCKED
    if a.dry_run:
        return dry_run(engines, prompt, shape, a.ref, a.effort, a.model, out, a.size or "", a.record, approval)
    problem = write_problem(out)
    if problem:
        print(f"STOP：{problem}")
        return 2
    logs = []
    for engine in engines:
        work = Path(tempfile.mkdtemp(prefix=f"{engine}_image_"))
        try:
            names = copy_refs(a.ref, work)
            ref_shas = [sha256(work / name) for name in names]   # what the engine gets, whatever happens to the originals
            raw = run_engine(engine, prompt, shape, [work / name for name in names], work, a.effort,
                             a.model if engine == "codex" else "")
            got = readable_image(raw)
            if got:
                digest, problem = store(raw, out, size, a.no_overwrite)
                if problem:
                    print(f"STOP：{engine} 已經畫好，但存不到 --out：{problem}。原圖在 {raw}；排除原因後轉存那張就好，不用重畫、不用換引擎。")
                    return UNSAVED
                shutil.rmtree(work, ignore_errors=True)
                warning = crop_warning(got, size) if size else shape_warning(got, shape)
                if warning:
                    print(warning)
                if a.record:
                    try:
                        record = write_record(out, engine=RECORD_ENGINES[engine], prompt=prompt, refs=a.ref,
                                              route="image-generator/scripts/codex_image.py", image_sha=digest,
                                              ref_shas=ref_shas,
                                              options={"shape": shape, "size": a.size or "",
                                                       **({"model": a.model, "effort": a.effort}
                                                          if a.model and engine == "codex" else {}), **approved})
                        print(f"RECORD path={record}")
                    except (OSError, ValueError) as error:
                        print(f"WARN：圖已存好，但紀錄沒寫成（{error}）；用 ai_image_record.py write 補寫。")
                print(f"RESULT ok=yes engine={engine} path={out}")
                return 0
            logs.append(work / f"{engine}.log")
            reason = why(logs[-1], prompt)
            if raw is not None:   # a file is there but it is no whole picture: say so, with a timeout or quota if that is why
                reason = "存出來的不是可讀的完整圖檔" + ("" if "log" in reason else f"；{reason}")
            print(f"{engine}：沒有生出圖（{reason}），log：{logs[-1]}")
        finally:   # whatever ends this: a failure, a full disk or a signal
            discard_refs(work)
    question = ask_line(engines)
    if question:
        print(question)
        return ASK
    print("STOP：所有引擎都沒有生出圖。")
    return 1


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_IMAGE_GENERATOR_SCRIPTS_CODEX_IMAGE_PY_1825934439

# image-generator/scripts/validate_high_density_knowledge_card_plan.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/image-generator/scripts/validate_high_density_knowledge_card_plan.py")"
cat > "{{SYNC_ROOT}}/skills/image-generator/scripts/validate_high_density_knowledge_card_plan.py" <<'AGENT_LAZYPACK_IMAGE_GENERATOR_SCRIPTS_VALIDATE_HIGH_DENSITY_KNOWLEDGE_CARD_PLAN_PY_D146D4A14F'
#!/usr/bin/env python3
"""Validate that a full-article 9:16 knowledge-card plan has all coverage sections, filled in.

ERROR (exit 1): a required section or field is missing, empty or too short; a sentence of the template in
references/high-density-knowledge-card.md is still there; braces with Chinese inside, anywhere ({步驟一}, {主標題/一句話}),
or a value that is nothing but a blank to fill in ({name}, [副標], 【標題】); 目標比例 does not say 9:16; the acceptance line
does not mention the five classes. LaTeX, sets such as {x | x > 2} or {正面, 反面}, JSON and {name} inside a sentence are text.
WARN (exit code unchanged): anything that only looks unfinished (待補, TODO, ○○○, an empty step, {標題，15 字內}, a value that
stands in [ ] or < > as a whole, ...). A plan may well talk about TODO lists, so a person or the Agent has to look at those lines.
"""

from __future__ import annotations

import argparse
import re
import unicodedata
from pathlib import Path


REQUIRED_SECTIONS = (
    "## 文章內容覆蓋",
    "### 故事或問題情境",
    "### 心理機制或原因",
    "### 核心框架或判斷法",
    "### 行動方法",
    "### 結論或核心金句",
    "## 卡片文字（逐字）",
    "## 視覺裝飾與閱讀順序",
    "## 生成限制與驗收",
)

REQUIRED_TEXT_FIELDS = (
    "主標題：",
    "副標題：",
    "內文區塊：",
    "允許的外語點綴：",
)

COVERAGE_SECTIONS = REQUIRED_SECTIONS[1:6]
PLAN_HEADINGS = {heading.lstrip("# ") for heading in REQUIRED_SECTIONS} | {"卡片文字(逐字)"}
NOT_IN_SOURCE = "原文無此類"
# Sentences that only exist in the template; finding one means that part was never filled in.
TEMPLATE_PHRASES = (
    "從原文保留的",
    "依五類覆蓋整理的所有正文",
    "若無則寫「無」",
    "由上到下的閱讀順序；每個插畫",
)
# What a blank to fill in has between its brackets: Chinese or English words, no | , 、 operators or quotes.
WORDS = r"(?=[^{}\[\]<>【】\n]*(?:[\u3400-\u9fff]|[A-Za-z]{2}))[^{}\[\]<>【】\n|,，、=+*/\\\"^]*"
BRACES = re.compile(r"[{｛]" + WORDS + r"[}｝]")
# Braces with Chinese inside, wherever they stand; a_{第一項} is a subscript, __{主標題}__ is bold.
BRACED = re.compile(r"(?<![^\s_*：:][_^])[{｛](?=[^{}｛｝\n]*[\u3400-\u9fff])[^{}｛｝\n]*[}｝]")
ONE_BLANK = re.compile(r"[{｛\[［【][^{}｛｝\[\]［］【】]*[}｝\]］】]")
JSON_LIKE = re.compile(r"[\"']\s*:")
MAY_BE_A_SET = re.compile(r"[=|｜,，、<>≤≥\"']")   # {x | x 是偶數}, {正面, 反面}
# What a blank asks for. Everyday nouns are left out: {原因, 結果} and {選擇, 填充, 計算} are lists.
ASKS_FOR = re.compile(r"標題|[主副]標|內文|一句話|字以?內|填入|填寫|請填|待填|繁體中文|從原文|若無|依五類|閱讀順序")
WHOLE = re.compile(r"[\s\-*•>「《]*(?:[{｛]{2,}[^{}｛｝]*[}｝]{2,}|[{｛]\s*[?？.．…·_\-]+\s*[}｝])[\s*」》]*")   # {{TITLE}}, {?}, {…} as a whole value
# $...$ only when it hugs what is inside: "$300 的 {商品} 降到 $100" is money.
# An article about prompts quotes blanks on purpose: `{角色}` in a sentence, or a fenced block.
CODE_SPAN = re.compile(r"`(?=[^\s`])[^`\n]*(?<=[^\s`])`")
FENCED = re.compile(r"^[ \t]*(`{3,}|~{3,})[^\n]*\n(.*?)^[ \t]*\1[`~]*[ \t]*$", re.M | re.S)
ACROSS_LINES = re.compile(r"[{｛](?=[^{}｛｝]*\n)(?=[^{}｛｝]*[\u3400-\u9fff])[^{}｛｝]{1,200}[}｝]")
# 【三分鐘看懂通膨】 is a headline; 【原文的最終結論】 says what should stand there.
STILL_ASKING = re.compile(
    r"【(?:[^【】\n]*(?:原文(?!書)|這裡[放填寫是]|此處[放填寫]|請(?:填|輸入|補|放|依)|填[入寫上]|一句話(?:主張|總結|標題)?(?=】)|字以?內|最終結論|金句內容|依五類|若無則|繁體中文)[^【】\n]*"
    r"|情境、衝突或痛點|因果、心理狀態或矛盾|概念、模型、區辨或原則"
    r"|具體步驟、順序、資源或邊界)】[\s*_。.！!]*$")
# "1080px × 1350px", "寬 1080、高 1350"; small ones are icons.
SIZES = re.compile(r"(?<!\d)(\d{3,5})\s*(?:px|像素)?\s*[xX×*]\s*(\d{3,5})(?!\d)|[寬W]度?\s*(\d{3,5})\D{1,6}[高H]度?\s*(\d{3,5})", re.I)
SIDEWAYS = re.compile(r"橫[式版](?!時間|流程|排|長條|列|圖表|標題)|橫[的著]|橫幅(?!放|標|文)|橫向(?![排列並箭流對分捲閱連長時])|landscape", re.I)
LATEX = re.compile(r"\$\$[^$\n]+\$\$|\$(?=\S)[^$\n]*(?<=\S)\$(?!\d)|\\[A-Za-z]+(?:\s*\{[^{}\n]*\})+")
# 【三分鐘看懂通膨】 is a headline and [FOMO] a term, so the other brackets count only with a field's name inside.
NAMES = r"\s*(?:[主副]?標題?|內文|正文|故事|情境|原因|框架|步驟\w?|方法|結論|金句|(?:請?填入|請?填寫|待填|待補)[^\]］>＞】\n]*)\s*"
ANY_BRACKETS = re.compile(r"[{｛]" + WORDS + r"[}｝]|[\[［<＜【]" + NAMES + r"[\]］>＞】]")
MARKER = r"\s*(?:[-*+•]+\s*|\d+[.)、]\s*)?(?:\*\*|__)?\s*"
IN_BRACKETS = re.compile(MARKER + r"(?:[^:\[<]{1,14}:\s*)?(?:\*\*|__)?\s*(?:\[(?=[^\[\]]*(?:[\u3400-\u9fff]|[A-Za-z]{2}))[^\[\]]{2,}\]|<(?=[^<>]*[\u3400-\u9fff])[^<>]{2,}>)(?:\*\*|__)?\s*$")
TARGET_RATIO = re.compile(r"\s*\|?" + MARKER + r"目標比例[^:\d]{0,8}(?::\s*|(?=\d))(.*)$")   # also "目標比例 9:16" and a table row
RATIO = r"(?<![\d.])(\d+)\s*[:∶]\s*(\d+)(?!\d)"
LIST_ITEM = r"\s*(?:[-*+•]|\d+[.)、])"
UNFINISHED = re.compile(
    r"待(?:補|填|定|寫|確認|整理|命名|設計)|(?:之後|稍後)再?補|(?:還沒|尚未)(?:寫|撰寫|決定)|撰寫中|請填|"
    r"\b(?:TODO|TBD|FIXME|XXX+)\b|Lorem ipsum|<!--|[○〇◯]{2,}|_{3,}|如上|同上|見上|"
    r"(?:^|:)[\s*「(-]*(?:略|\.{3,}|\?{2,})[\s*」).]*$|^" + LIST_ITEM + r"\s*(?:\[ \])?\s*$", re.I)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="驗證全文章最高密度 9:16 知識圖卡的內容覆蓋與逐字文本計畫。"
    )
    parser.add_argument("plan_file", type=Path, help="knowledge-card-content.md 計畫檔。")
    return parser.parse_args()


def section_body(content: str, heading: str) -> str:
    """The text under a heading, down to the next one of its level or higher. "#備課 #教學" is a tag line."""
    def parts(line: str) -> tuple[int, str]:
        # ①故事 becomes 1故事 below; ❶ and 1️⃣ are digits as well
        line = re.sub(r"[\u2776-\u277f]", lambda one: f"{ord(one[0]) - 0x2775} ", re.sub(r"[\ufe0e\ufe0f\u20e3]+", " ", line))
        line = re.sub(r"([\u2460-\u2473])", r"\1 ", line)
        found = re.match(r"\s*(#+)\s+(.*?)[\s#]*$", unicodedata.normalize("NFKC", line))
        if not found:
            return 0, ""
        # ### **行動方法**, ### 4. 行動方法, ### 1.4 行動方法, ### 第四類：行動方法 and ### 四、行動方法: are the same heading
        name = re.sub(r"^[^\w(]+|[^\w):]+$", "", re.sub(r"[*_]{1,3}", "", found.group(2)))
        name = re.sub(r"^\(?(?:第|類別|step|part)?\s*(?:\d{1,2}(?:[.\-]\d{1,2})*|[一二三四五六七八九十]{1,3}|[A-Z](?=\s*[.)]))\s*(?:類|部分)?"
                      r"(?:\s*[.、):|\-]\s*|\s+)", "", name, flags=re.I)
        return len(found.group(1)), name.rstrip(": ")

    level, title = parts(heading)
    lines, quoted = content.splitlines(), set()   # "# 角色" inside a fenced prompt is not a heading of the plan
    for found in FENCED.finditer(content):
        inside = range(content.count("\n", 0, found.start()) + 1, content.count("\n", 0, found.end()))
        if not any(parts(lines[at])[1] in PLAN_HEADINGS for at in inside if at < len(lines)):
            quoted.update(inside)
    for start_index, line in enumerate(lines):
        if start_index in quoted or parts(line) != (level, title):
            continue
        body: list[str] = []
        for at, candidate in enumerate(lines[start_index + 1 :], start_index + 1):
            if at not in quoted and 0 < parts(candidate)[0] <= level:
                break
            body.append(candidate)
        return "\n".join(body).strip()
    return ""


def meaningful(text: str) -> str:
    """The text without list markers, whitespace and punctuation-only lines."""
    return re.sub(r"[\s\-–—*•・、，。：:；;（）()「」]+", "", text)


def beside(rest: str) -> str:
    """What stands beside the `code` of a value; list marker, bold, 《》 and a remark such as （15 字內） left out."""
    return meaningful(re.sub(r"[（(][^（）()]*[）)]|[！!？?.,《》_*\\]", "", re.sub(MARKER, "", rest, count=1)))


def outside_code(text: str) -> str:
    """text without fenced blocks and `code`, which only quote a blank. They do so beside other words: a section or
    value that is nothing but a fence, a fence with the plan's own headings or fields in it, and a value that is
    nothing but `{主標題}` were not filled in, so those stay."""
    def part_of_plan(inside: str) -> bool:
        return any(re.match(MARKER + r"(?:主標題|副標題|內文區塊|允許的外語點綴)", line) or section_body(line + "\n.", heading)
                   for line in inside.splitlines() for heading in (REQUIRED_SECTIONS if line.lstrip().startswith("#") else REQUIRED_SECTIONS[:1]))

    prose = FENCED.sub(lambda found: found[0] if part_of_plan(found[2]) else "\n" * found[0].count("\n"), text)
    for heading in (*COVERAGE_SECTIONS, "## 視覺裝飾與閱讀順序"):
        if len(meaningful(section_body(prose, heading))) < 4:
            prose += "\n" + section_body(text, heading)
    cards = "## 卡片文字（逐字）"
    if len(meaningful(field_value(section_body(prose, cards), "內文區塊：") or "")) < 4:
        prose += "\n" + (field_value(section_body(text, cards), "內文區塊：") or "")
    prose = re.sub(r"(?m)^[ \t]*(?:`{3,}|~{3,}).*$", "", prose)

    lines = []
    for line in prose.split("\n"):
        masked = CODE_SPAN.sub(lambda found: "\0" * len(found[0]), line)
        at = max(map(masked.rfind, ":：;；|｜")) + 1   # where the value starts
        value = masked[at:] if meaningful(masked[at:]) else masked
        single = all(ONE_BLANK.fullmatch(code[1:-1]) for code in CODE_SPAN.findall(line))   # `{數字}個方法` is a formula
        if "\0" in value and single and ASKS_FOR.search(line) and not beside(value.replace("\0", "")):
            lines.append(line.replace("`", " "))
        else:
            lines.append(masked.replace("\0", " "))
    return "\n".join(lines)


def slots(text: str) -> tuple[list[str], list[str]]:
    """({…} with Chinese that is a blank for certain, {…} that may be a set or a description)."""
    found = [part for part in BRACED.findall(LATEX.sub(" ", text)) if not JSON_LIKE.search(part)]
    sure = [part for part in found if ASKS_FOR.search(part) or not MAY_BE_A_SET.search(part)]
    return sure, [part for part in found if part not in sure]


def without_slots(text: str) -> str:
    for part in slots(text)[0]:
        text = text.replace(part, " ")
    return text


def blank_only(text: str, brackets: re.Pattern) -> bool:
    """True when text has a blank to fill in and nothing else."""
    return bool(brackets.search(text)) and not JSON_LIKE.search(text) and not meaningful(brackets.sub("", text))


def field_value(card_text: str, field: str) -> str | None:
    """The value after `- 欄位：` (**bold** and a half-width colon too) or, when that is empty, the indented lines under
    it. 內文區塊 always takes everything down to the next field, indented or not."""
    names = "|".join(name.rstrip("：") for name in REQUIRED_TEXT_FIELDS)
    label = re.compile(MARKER + r"(" + names + r")\s*(?:\*\*|__)?\s*[:：]\s*(?:\*\*|__)?(.*)$")
    lines = card_text.splitlines()
    for index, line in enumerate(lines):
        found = label.match(line)
        if not found or found.group(1) != field.rstrip("："):
            continue
        value, is_body = [found.group(2).strip()], field == "內文區塊："
        for follow in lines[index + 1:] if is_body or not value[0] else []:
            if label.match(follow) or (follow.strip() and not follow[:1].isspace() and not is_body):
                break
            value.append(follow.strip())
        return "\n".join(value).strip()
    return None


def target_ratio(constraints: str) -> str | None:
    """The value of the 目標比例 line(s), or what is indented under it (at least the next line) when nothing stands
    behind the colon; None without such a line. Full-width digits and colons are made plain."""
    def indent(line: str) -> int:
        return len(line) - len(line.lstrip())

    lines = [line for line in unicodedata.normalize("NFKC", constraints).splitlines() if line.strip()]
    values = []
    for index, line in enumerate(lines):
        found = TARGET_RATIO.match(line)
        if found and meaningful(found.group(1).strip("*_| ")):
            values.append(found.group(1))
        elif found:
            under = lines[index + 1:index + 2]
            for below in lines[index + 2:]:
                if indent(below) <= indent(line):
                    break
                under.append(below)
            values += under
    return "\n".join(values) if values else None


def check_plan(content: str) -> list[str]:
    """What blocks the plan."""
    errors: list[str] = []
    for heading in REQUIRED_SECTIONS:
        body = section_body(content, heading)
        if not body:
            errors.append(f"缺少或留白必要區塊：{heading}")

    # Besides slots: {name} as a whole line, or a whole value after a colon or in a table cell.
    prose = outside_code(content)
    blanks = slots(prose)[0] + [part.strip() for line in without_slots(LATEX.sub(" ", prose)).splitlines()
                                  for part in re.split(r"[:：;；|｜]", line) if blank_only(part, BRACES) or WHOLE.fullmatch(part)]
    if blanks:
        errors.append("還有沒填的範本佔位：" + "、".join(blanks[:6]) + ("…" if len(blanks) > 6 else "")
                      + "（文章本來就在教樣板、句子裡要原樣畫出來時，才用反引號包起來：你是 `{角色}`；整段樣板放圍欄程式碼區塊，區塊外面要另有一句說明）")
    leftovers = [phrase for phrase in TEMPLATE_PHRASES if phrase in content]
    if leftovers:
        errors.append("還留著範本原句：" + "、".join(leftovers))

    for heading in COVERAGE_SECTIONS:
        body = section_body(content, heading).replace("`", " ")
        if body and NOT_IN_SOURCE not in body and (len(meaningful(without_slots(body))) < 4 or blank_only(body, ANY_BRACKETS)):
            errors.append(f"{heading} 要寫出原文的實際內容（至少 4 個字），或明寫「{NOT_IN_SOURCE}」")

    card_text = section_body(content, "## 卡片文字（逐字）")
    for field in REQUIRED_TEXT_FIELDS:
        value = field_value(card_text.replace("`", " "), field)
        if value is None:
            errors.append(f"`## 卡片文字（逐字）` 缺少欄位：{field}")
        elif not meaningful(value).strip("{}｛｝") or blank_only(value, ANY_BRACKETS):
            errors.append(f"`## 卡片文字（逐字）` 的 {field} 後面沒有實際文字")

    reading = section_body(content, "## 視覺裝飾與閱讀順序").replace("`", " ")
    if reading and (len(meaningful(reading)) < 6 or blank_only(reading, ANY_BRACKETS)):
        errors.append("`## 視覺裝飾與閱讀順序` 要寫出實際的閱讀順序與每個裝飾服務哪段文字")

    constraints = section_body(content, "## 生成限制與驗收")
    ratio = target_ratio(constraints)
    if ratio is None:   # a table or a sentence instead of the 目標比例 line
        ratio = unicodedata.normalize("NFKC", constraints)
    if ("9", "16") not in re.findall(RATIO, ratio) or re.search(r"\{[^{}\n]*9:16[^{}\n]*\}", ratio):
        errors.append("`## 生成限制與驗收` 必須明示目標比例 `9:16`。")
    if "五類" not in constraints and "故事" not in constraints:
        errors.append("`## 生成限制與驗收` 必須包含文章內容覆蓋的驗收說明。")
    return errors


def absent_classes(content: str) -> list[str]:
    """The coverage classes whose section says the source has nothing of that kind."""
    return [heading.lstrip("# ") for heading in COVERAGE_SECTIONS if NOT_IN_SOURCE in section_body(content, heading)]


def plan_warnings(content: str) -> list[str]:
    """What may be unfinished; never blocks."""
    def indent(line: str) -> int:
        return len(line) - len(line.lstrip())

    warnings: list[str] = []
    written = [line for line in content.splitlines() if line.strip()]
    lines = [unicodedata.normalize("NFKC", line) for line in written]
    fields = tuple(field.rstrip("：") for field in REQUIRED_TEXT_FIELDS)
    for shown, line, below in zip(written, lines, [*lines[1:], "#"]):
        # "第二步:" with nothing after it: the next line is not indented under it but the next item or heading.
        left_open = (re.match(LIST_ITEM + r".*:[\s*]*$", line) and not re.search("|".join(fields), line)
                     and re.match(LIST_ITEM + r"\s|#", below) and indent(below) <= indent(line))
        code = CODE_SPAN.findall(line)
        quoted = (code and "|" not in line and all(ONE_BLANK.fullmatch(one[1:-1]) for one in code)
                  and not beside(re.sub(r"^.*:", "", CODE_SPAN.sub("", line))))
        quoted = quoted or (re.match(MARKER + r"[主副]標題\W*:", line) and any(slots(one)[0] for one in code))
        maybe = quoted or slots(CODE_SPAN.sub(" ", line))[1] or IN_BRACKETS.match(line) or STILL_ASKING.search(line)
        if left_open or ((maybe or UNFINISHED.search(line)) and not line.lstrip().startswith("#")):
            warnings.append(f"這一行可能還沒寫完：{shown.strip()[:60]}")

    bodies = {heading.lstrip("# "): section_body(content, heading) for heading in COVERAGE_SECTIONS}
    absent = absent_classes(content)
    if len(absent) == len(COVERAGE_SECTIONS):
        warnings.append(f"五類都寫「{NOT_IN_SOURCE}」，卡片等於沒有內容覆蓋")
    elif len(absent) * 2 > len(COVERAGE_SECTIONS):   # more than half of the classes are empty
        warnings.append(f"五類裡有 {len(absent)} 類寫「{NOT_IN_SOURCE}」（{'、'.join(absent)}）：這份原文可能撐不起最高密度知識圖卡，"
                        "生圖前先跟使用者確認要照做，還是改做別種圖卡")
    card_text = section_body(content, "## 卡片文字（逐字）")
    bodies.update({name: field_value(card_text, name + "：") or "" for name in ("主標題", "內文區塊")})
    for name, body in bodies.items():
        value = meaningful(body).strip("【】*_")
        if value in (*PLAN_HEADINGS, name, "標題", "沒有", "台灣繁體中文") or re.fullmatch(r"\w|[xXoO]+|\W+", value):
            warnings.append(f"「{name}」只寫了「{value}」")

    # Ratios after 不是, 不可以 or 圖文比例 are not another choice.
    stated = [re.split(r"[不非別勿]|圖文", line)[0]
              for line in (target_ratio(section_body(content, "## 生成限制與驗收")) or "").splitlines()]
    if any(int(a) * 16 != int(b) * 9 for a, b in re.findall(RATIO, "\n".join(stated))):
        warnings.append("「目標比例」裡還寫了別的比例；這張卡只能是 9:16")
    for line in unicodedata.normalize("NFKC", section_body(content, "## 生成限制與驗收")).splitlines():
        line = re.split(r"[不非別勿]|禁止", line)[0]
        line = re.sub(r"(?<=\d),(?=\d{3})", "", line)
        sizes = [(int(a or c), int(b or d)) for a, b, c, d in SIZES.findall(line)]
        if SIDEWAYS.search(line) or any(min(w, h) >= 500 and abs(w * 16 - h * 9) > 0.02 * h * 9 for w, h in sizes):
            warnings.append(f"和 9:16 直式對不起來：{line.strip()[:60]}")
    fenced = [slots(found[2])[0][0] for found in FENCED.finditer(content) if slots(found[2])[0]]
    if fenced:   # quoted on purpose or never filled in: only a reader can tell
        warnings.append(f"圍欄程式碼區塊裡有 {'、'.join(fenced[:4])}：確認是文章要展示的樣板，不是還沒填")
    for part in ACROSS_LINES.findall(outside_code(content)):
        if not JSON_LIKE.search(part):
            warnings.append(f"跨行的大括號可能還沒填：{' '.join(part.split())[:60]}")
    return warnings


def main() -> int:
    args = parse_args()
    path = args.plan_file.resolve()
    if not path.is_file():
        print(f"知識圖卡計畫驗證失敗：找不到檔案：{path}")
        return 1

    try:
        content = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as error:
        print(f"知識圖卡計畫驗證失敗：檔案讀不了（要 UTF-8 文字檔）：{path}（{error}）")
        return 1
    errors = check_plan(content)
    if errors:
        print("知識圖卡計畫驗證失敗：")
        for error in errors:
            print(f"- {error}")
    for warning in plan_warnings(content):
        print(f"WARN：{warning}")
    if errors:
        return 1

    absent = len(absent_classes(content))
    covered = ("具備五類內容覆蓋" if not absent else
               f"五類內容裡 {len(COVERAGE_SECTIONS) - absent} 類有原文內容、{absent} 類寫「{NOT_IN_SOURCE}」")
    print(f"PASS：全文章最高密度知識圖卡計畫{covered}，逐字文本與 9:16 驗收條件齊全。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_IMAGE_GENERATOR_SCRIPTS_VALIDATE_HIGH_DENSITY_KNOWLEDGE_CARD_PLAN_PY_D146D4A14F

# image-generator/scripts/validate_image_aspect.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/image-generator/scripts/validate_image_aspect.py")"
cat > "{{SYNC_ROOT}}/skills/image-generator/scripts/validate_image_aspect.py" <<'AGENT_LAZYPACK_IMAGE_GENERATOR_SCRIPTS_VALIDATE_IMAGE_ASPECT_PY_825F866365'
#!/usr/bin/env python3
"""Validate image dimensions (PNG, JPEG or WebP) against a requested aspect ratio."""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ai_image_record import whole_image  # noqa: E402


def parse_ratio(value: str) -> tuple[int, int]:
    try:
        numerator_text, denominator_text = value.split(":", maxsplit=1)
        numerator = int(numerator_text)
        denominator = int(denominator_text)
    except (ValueError, TypeError) as error:
        raise argparse.ArgumentTypeError("比例必須是 `9:16` 形式的正整數比。") from error
    if numerator <= 0 or denominator <= 0:
        raise argparse.ArgumentTypeError("比例的兩個數字都必須大於 0。")
    return numerator, denominator


def read_dimensions(path: Path) -> tuple[int, int]:
    """(width, height) of a whole PNG, JPEG or WebP; ValueError for anything else, a half-written file too."""
    _, width, height = whole_image(path)
    return width, height


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="以實際像素尺寸（PNG、JPEG、WebP）驗證圖片比例；容許原生工具整數像素四捨五入。"
    )
    parser.add_argument("images", nargs="+", type=Path, help="待驗證的圖片（PNG、JPEG、WebP）。")
    parser.add_argument("--ratio", type=parse_ratio, required=True, help="目標比例，例如 9:16。")
    parser.add_argument(
        "--tolerance-pixels",
        type=float,
        default=1.0,
        help="容許相對於目標寬度的像素誤差；預設 1.0。",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    numerator, denominator = args.ratio
    if not math.isfinite(args.tolerance_pixels) or args.tolerance_pixels < 0:
        print("比例驗證失敗：`--tolerance-pixels` 必須是 0 以上的有限數字。")
        return 1

    errors: list[str] = []
    for image_path in args.images:
        path = image_path.resolve()
        if not path.is_file():
            errors.append(f"找不到圖片：{path}")
            continue
        try:
            width, height = read_dimensions(path)
        except (OSError, ValueError) as error:
            errors.append(f"無法讀取 {path.name}：{error}")
            continue

        expected_width = height * numerator / denominator
        delta = abs(width - expected_width)
        if delta > args.tolerance_pixels:
            errors.append(
                f"{path.name} 為 {width}×{height}；目標 {numerator}:{denominator} 應為寬 "
                f"{expected_width:.2f}px，誤差 {delta:.2f}px 超過 {args.tolerance_pixels:.2f}px。"
            )

    if errors:
        print("比例驗證失敗：")
        for error in errors:
            print(f"- {error}")
        return 1

    print(
        f"PASS：{len(args.images)} 張圖均符合 {numerator}:{denominator}，"
        f"容許整數像素誤差 {args.tolerance_pixels:.2f}px。"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_IMAGE_GENERATOR_SCRIPTS_VALIDATE_IMAGE_ASPECT_PY_825F866365

# image-generator/tests/test_sample_wording.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/image-generator/tests/test_sample_wording.py")"
cat > "{{SYNC_ROOT}}/skills/image-generator/tests/test_sample_wording.py" <<'AGENT_LAZYPACK_IMAGE_GENERATOR_TESTS_TEST_SAMPLE_WORDING_PY_489B856A87'
"""小樣要先講會用掉幾次、等使用者點頭才生：SKILL.md 與 references 兩處要說同一件事。"""
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SENTENCE = "先講會用掉幾次，等使用者點頭才生"


class SampleWording(unittest.TestCase):
    def test_both_places_say_to_wait_for_a_yes(self):
        for name in ("SKILL.md", "references/imagegen-codex-workflow.md"):
            with self.subTest(name):
                self.assertIn(SENTENCE, (SKILL / name).read_text(encoding="utf-8"))

    def test_the_skill_file_does_not_tell_to_go_on_without_it(self):
        text = " ".join((SKILL / "SKILL.md").read_text(encoding="utf-8").split())
        self.assertIn("wait for the user's yes before generating", text)
        self.assertNotIn("four generations, then make three", text)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_IMAGE_GENERATOR_TESTS_TEST_SAMPLE_WORDING_PY_489B856A87

# image-generator/tests/test_scripts.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/image-generator/tests/test_scripts.py")"
cat > "{{SYNC_ROOT}}/skills/image-generator/tests/test_scripts.py" <<'AGENT_LAZYPACK_IMAGE_GENERATOR_TESTS_TEST_SCRIPTS_PY_77D9A7B274'
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import re
import signal
import struct
import subprocess
import sys
import tempfile
import time
import unicodedata
import unittest
import zlib
from pathlib import Path
from unittest import mock

SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


RECORD = load("ai_image_record")
CODEX = load("codex_image")
PLAN = load("validate_high_density_knowledge_card_plan")
ASPECT = load("validate_image_aspect")


def png_bytes(width, height, colour=(200, 120, 40)):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    row = b"\x00" + bytes(colour) * width
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(row * height)) + chunk(b"IEND", b""))


def jpeg_bytes(whole=True):
    """A JPEG skeleton whose thumbnail (inside APP1) has an end marker of its own."""
    app1 = b"\xff\xe1" + struct.pack(">H", 12) + b"\xff\xd8thumb\xff\xd9" + b"\x00"
    sof0 = b"\xff\xc0" + struct.pack(">HBHH", 17, 8, 30, 40) + b"\x00" * 10
    sos = b"\xff\xda" + struct.pack(">H", 12) + b"\x00" * 10 + b"\x12\xff\x00\x34" * 20
    return b"\xff\xd8" + app1 + sof0 + sos + (b"\xff\xd9" if whole else b"")


def webp_bytes(whole=True):
    body = b"WEBPVP8X" + struct.pack("<I", 10) + b"\x00" * 4 + b"\x27\x00\x00" + b"\x1d\x00\x00" + b"\x00" * 40
    data = b"RIFF" + struct.pack("<I", len(body)) + body
    return data if whole else data[:-20]


def broken_pictures():
    """name -> bytes that start like a picture but are not a whole one."""
    png = png_bytes(32, 18)
    pixels = png.index(b"IDAT") + 6
    return {"half.png": png[:len(png) - 20], "header.png": png[:33], "no-pixels.png": png[:33] + png[-12:],
            "damaged.png": png[:pixels] + bytes([png[pixels] ^ 255]) + png[pixels + 1:],
            "half.jpg": jpeg_bytes(False), "half.webp": webp_bytes(False)}


class RecordTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.image = self.dir / "page_01.png"
        self.image.write_bytes(png_bytes(32, 18))

    def test_png_size(self):
        self.assertEqual(RECORD.image_size(self.image), ("png", 32, 18))

    def test_jpeg_and_webp_size(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow not installed")
        for fmt, suffix in (("JPEG", ".jpg"), ("WEBP", ".webp")):
            path = self.dir / f"x{suffix}"
            Image.new("RGB", (40, 30), (10, 20, 30)).save(path, fmt)
            self.assertEqual(RECORD.image_size(path)[1:], (40, 30))

    def test_jpeg_fill_bytes_before_sof(self):
        app0 = b"\xff\xe0" + struct.pack(">H", 16) + b"JFIF\x00" + b"\x00" * 9
        sof0 = b"\xff\xff\xff\xc0" + struct.pack(">HBHH", 17, 8, 1350, 1080) + b"\x00" * 12
        path = self.dir / "fill.jpg"
        path.write_bytes(b"\xff\xd8" + app0 + sof0 + b"\xff\xd9")
        self.assertEqual(RECORD.image_size(path), ("jpeg", 1080, 1350))
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(ASPECT.main([str(path), "--ratio", "4:5"]), 0)

    def test_text_file_is_not_an_image(self):
        fake = self.dir / "image.png"
        fake.write_text("placeholder", encoding="utf-8")
        with self.assertRaises(ValueError):
            RECORD.image_size(fake)

    def test_write_then_check_passes(self):
        style = self.dir / "page_02.png"
        style.write_bytes(png_bytes(32, 18, (1, 2, 3)))
        path = RECORD.write_record(self.image, engine="codex-cli", prompt="A calm slide", refs=[style])
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(path.name, "page_01.png.ai.json")
        self.assertEqual(data["references"][0]["file"], "page_02.png")
        self.assertEqual(data["uploaded_to"], "openai")
        ok, _, _ = RECORD.check_image(self.image)
        self.assertTrue(ok)

    def test_regenerated_image_with_old_record_fails(self):
        RECORD.write_record(self.image, engine="codex-native", prompt="first try")
        self.image.write_bytes(png_bytes(32, 18, (0, 0, 0)))
        ok, message, _ = RECORD.check_image(self.image)
        self.assertFalse(ok)
        self.assertIn("對不上", message)

    def test_missing_record_and_empty_prompt(self):
        ok, _, _ = RECORD.check_image(self.image)
        self.assertFalse(ok)
        with self.assertRaises(ValueError):
            RECORD.write_record(self.image, engine="codex-cli", prompt="   ")

    def test_commercial_rejects_qwen_and_unknown(self):
        RECORD.write_record(self.image, engine="qwen-image", prompt="local draft")
        self.assertTrue(RECORD.check_image(self.image)[0])
        self.assertFalse(RECORD.check_image(self.image, commercial=True)[0])
        RECORD.write_record(self.image, engine="other", prompt="x", note="some tool")
        self.assertFalse(RECORD.check_image(self.image, commercial=True)[0])
        with self.assertRaises(ValueError):
            RECORD.write_record(self.image, engine="other", prompt="x")

    def tamper(self, **fields):
        path = RECORD.record_path(self.image)
        data = json.loads(path.read_text(encoding="utf-8"))
        data.update(fields)
        path.write_text(json.dumps(data), encoding="utf-8")

    def test_hand_edited_licence_cannot_pass_commercial(self):
        RECORD.write_record(self.image, engine="qwen-image", prompt="local draft")
        self.tamper(license="provider-terms", uploaded_to="openai")
        ok, message, _ = RECORD.check_image(self.image, commercial=True)
        self.assertFalse(ok)
        self.assertIn("固定是 non-commercial", message)

    def test_hand_edited_upload_target_fails(self):
        RECORD.write_record(self.image, engine="codex-cli", prompt="x")
        self.tamper(uploaded_to="none")
        self.assertFalse(RECORD.check_image(self.image)[0])

    def test_other_engine_record_without_note_fails(self):
        RECORD.write_record(self.image, engine="other", prompt="x", note="some tool")
        self.tamper(note="")
        self.assertFalse(RECORD.check_image(self.image)[0])

    def test_other_engine_never_passes_commercial(self):
        RECORD.write_record(self.image, engine="qwen-image", prompt="local draft")
        self.tamper(engine="other", license="provider-terms", uploaded_to="unknown", note="some tool")
        self.assertTrue(RECORD.check_image(self.image)[0])
        ok, message, _ = RECORD.check_image(self.image, commercial=True)
        self.assertFalse(ok)
        self.assertIn("engine=other", message)
        RECORD.write_record(self.image, engine="other", prompt="x", note="tool", licence="provider-terms")
        self.assertFalse(RECORD.check_image(self.image, commercial=True)[0])

    def test_non_string_engine_or_licence_fails_without_crash(self):
        RECORD.write_record(self.image, engine="codex-cli", prompt="x")
        self.tamper(engine=["codex-cli"])
        self.assertFalse(RECORD.check_image(self.image)[0])
        RECORD.write_record(self.image, engine="codex-cli", prompt="x")
        self.tamper(license={"a": 1})
        self.assertFalse(RECORD.check_image(self.image)[0])
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(RECORD.main(["check", str(self.image)]), 1)
        self.assertIn("FAIL", out.getvalue())

    def test_truncated_headers_raise_value_error(self):
        full = png_bytes(32, 18)
        samples = {"cut.png": full[:20], "cut.webp": b"RIFF\x00\x00\x00\x00WEBPVP8 " + b"\x00" * 4,
                   "cut.jpg": b"\xff\xd8\xff\xc0\x00\x11\x08"}
        for name, data in samples.items():
            path = self.dir / name
            path.write_bytes(data)
            with self.assertRaises(ValueError, msg=name):
                RECORD.image_size(path)
        self.assertIsNone(CODEX.readable_image(self.dir / "cut.png"))
        self.assertFalse(CODEX.place(self.dir / "cut.jpg", self.dir / "o.png"))

    def test_cli_check_scans_folder(self):
        RECORD.write_record(self.image, engine="codex-cli", prompt="ok")
        (self.dir / "page_02.png").write_bytes(png_bytes(32, 18))
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = RECORD.main(["check", str(self.dir)])
        self.assertEqual(code, 1)
        self.assertIn("page_02.png", out.getvalue())

    def test_record_nested_too_deeply_fails_without_crash(self):
        RECORD.write_record(self.image, engine="codex-cli", prompt="ok")
        for text in ("[" * 200000, '{"a":' * 200000):
            RECORD.record_path(self.image).write_text(text, encoding="utf-8")
            ok, message, record = RECORD.check_image(self.image)
            self.assertEqual((ok, record), (False, None))
            self.assertIn("深到讀不完", message)

    def test_record_that_is_not_utf8_fails_without_crash(self):
        RECORD.write_record(self.image, engine="codex-cli", prompt="ok")
        RECORD.record_path(self.image).write_bytes('{"備註": "x"}'.encode("big5"))
        ok, message, _ = RECORD.check_image(self.image)
        self.assertFalse(ok)
        self.assertIn("讀不了", message)

    def test_check_names_subfolder_images_it_skipped(self):
        RECORD.write_record(self.image, engine="codex-cli", prompt="ok")
        zones = self.dir / "zones"
        zones.mkdir()
        (zones / "z.png").write_bytes(png_bytes(8, 8))
        for targets, noted in (([self.dir], True), ([self.dir, zones], False)):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                RECORD.main(["check", *map(str, targets)])
            self.assertEqual("NOTE" in out.getvalue(), noted)
            self.assertNotIn("NOTE", out.getvalue().splitlines()[-1])

    def test_pictures_that_were_cut_short_are_refused(self):
        for name, data in (("ok.png", png_bytes(32, 18)), ("ok.jpg", jpeg_bytes()), ("ok.webp", webp_bytes())):
            path = self.dir / name
            path.write_bytes(data)
            self.assertEqual(RECORD.whole_image(path), RECORD.image_size(path), name)
        for name, data in broken_pictures().items():
            path = self.dir / name
            path.write_bytes(data)
            RECORD.image_size(path)   # the header alone looks fine
            with self.assertRaises(ValueError, msg=name):
                RECORD.write_record(path, engine="codex-cli", prompt="x")
            self.assertFalse(RECORD.record_path(path).exists())
            record = {"schema": RECORD.SCHEMA, "image": name, "sha256": RECORD.sha256(path), "engine": "codex-cli",
                      "uploaded_to": "openai", "license": "provider-terms", "prompt": "x"}
            fmt, width, height = RECORD.image_size(path)
            RECORD.record_path(path).write_text(json.dumps(dict(record, format=fmt, width=width, height=height)))
            self.assertFalse(RECORD.check_image(path)[0], name)

    def test_record_fields_that_only_look_filled_fail(self):
        RECORD.write_record(self.image, engine="other", prompt="x", note="some tool")
        good = RECORD.record_path(self.image).read_bytes()
        for fields in ({"prompt": None}, {"prompt": []}, {"prompt": "\ufeff"}, {"note": None}, {"note": ["x"]},
                       {"width": 9999}, {"height": None}, {"format": "jpeg"}, {"image": "page_02.png"}, {"image": None}):
            RECORD.record_path(self.image).write_bytes(good)
            self.assertTrue(RECORD.check_image(self.image)[0])
            self.tamper(**fields)
            self.assertFalse(RECORD.check_image(self.image)[0], fields)

    def test_prompt_file_with_only_a_byte_order_mark_is_empty(self):
        prompt = self.dir / "p.txt"
        prompt.write_bytes(b"\xef\xbb\xbf\n")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(RECORD.main(["write", "--image", str(self.image), "--engine", "codex-cli",
                                          "--prompt-file", str(prompt)]), 1)

    def test_file_names_match_like_the_disk_does(self):
        name = "\u30ab\u3099_\u0065\u0301.png"   # decomposed, as some macOS tools write names
        image = self.dir / name
        image.write_bytes(png_bytes(8, 8))
        RECORD.write_record(image, engine="codex-cli", prompt="x")
        self.assertTrue(RECORD.check_image(image)[0])
        data = json.loads(RECORD.record_path(image).read_text(encoding="utf-8"))
        data["image"] = unicodedata.normalize("NFC", name).upper()
        RECORD.record_path(image).write_text(json.dumps(data), encoding="utf-8")
        self.assertTrue(RECORD.check_image(image)[0])

    def test_macos_companion_files_are_not_pictures(self):
        RECORD.write_record(self.image, engine="codex-cli", prompt="ok")
        (self.dir / "._page_01.png").write_bytes(b"\x00\x05\x16\x07")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(RECORD.main(["check", str(self.dir)]), 0, out.getvalue())

    @unittest.skipIf(os.name == "nt" or getattr(os, "geteuid", lambda: 1)() == 0, "needs POSIX permissions")
    def test_unreadable_image_fails_without_crash(self):
        RECORD.write_record(self.image, engine="codex-cli", prompt="ok")
        self.image.chmod(0)
        ok, message, _ = RECORD.check_image(self.image)
        self.assertFalse(ok)
        self.assertIn("讀不了", message)

    def test_hashes_taken_at_use_go_into_the_record(self):
        style = self.dir / "style.png"
        style.write_bytes(png_bytes(8, 8))
        used, drawn = RECORD.sha256(style), RECORD.sha256(self.image)
        style.write_bytes(png_bytes(8, 8, (9, 9, 9)))
        self.image.write_bytes(png_bytes(32, 18, (9, 9, 9)))
        path = RECORD.write_record(self.image, engine="codex-cli", prompt="x", refs=[style], ref_shas=[used], image_sha=drawn)
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(data["references"], [{"file": "style.png", "sha256": used}])
        self.assertFalse(RECORD.check_image(self.image)[0])   # the picture was swapped after it was stored

    def test_licence_of_a_known_engine_cannot_be_chosen(self):
        with self.assertRaises(ValueError):
            RECORD.write_record(self.image, engine="qwen-image", prompt="x", licence="provider-terms")


def own_scratch(case):
    """Failed runs keep their scratch folder on purpose; in a test it belongs into the test's own folder."""
    patcher = mock.patch.object(tempfile, "tempdir", case.tmp.name)
    patcher.start()
    case.addCleanup(patcher.stop)


class CodexImageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        own_scratch(self)
        self.dir = Path(self.tmp.name)

    def test_shape_warning(self):
        self.assertIsNotNone(CODEX.shape_warning((1536, 1024), "landscape"))
        self.assertIsNone(CODEX.shape_warning((1920, 1080), "landscape"))
        self.assertIsNone(CODEX.shape_warning((1024, 1024), "square"))

    def test_fit_returns_false_for_non_image(self):
        fake = self.dir / "image.png"
        fake.write_text("not an image", encoding="utf-8")
        self.assertFalse(CODEX.fit(fake, self.dir / "out.png", 16, 9))

    def run_main(self, produced, extra=()):
        def fake_engine(engine, prompt, shape, refs, work, effort, model=""):
            target = work / "image.png"
            target.write_bytes(produced)
            return target
        out = self.dir / "slide.png"
        with mock.patch.object(CODEX, "run_engine", fake_engine), \
                contextlib.redirect_stdout(io.StringIO()) as stdout:
            code = CODEX.main(["--prompt", "A slide", "--out", str(out), "--shape", "landscape", *extra])
        return code, stdout.getvalue(), out

    def test_success_warns_and_records(self):
        code, text, out = self.run_main(png_bytes(30, 20), ["--record"])
        self.assertEqual(code, 0)
        self.assertIn("WARN", text)
        self.assertIn("RESULT ok=yes engine=codex", text)
        data = json.loads((self.dir / "slide.png.ai.json").read_text(encoding="utf-8"))
        self.assertEqual(data["engine"], "codex-cli")
        self.assertEqual(data["prompt"], "A slide")

    def test_no_record_by_default(self):
        code, _, _ = self.run_main(png_bytes(32, 18))
        self.assertEqual(code, 0)
        self.assertFalse((self.dir / "slide.png.ai.json").exists())

    def test_non_image_output_is_a_failure(self):
        code, text, out = self.run_main(b"this is text, not a picture")
        self.assertEqual(code, CODEX.ASK)
        self.assertIn("不是可讀的完整圖檔", text)
        self.assertFalse(out.exists())

    def test_no_overwrite_stops_before_any_engine(self):
        out = self.dir / "slide.png"
        out.write_bytes(png_bytes(4, 4))
        called = []
        with mock.patch.object(CODEX, "run_engine", lambda *a: called.append(a)), \
                contextlib.redirect_stdout(io.StringIO()) as stdout:
            code = CODEX.main(["--prompt", "x", "--out", str(out), "--no-overwrite"])
        self.assertEqual(code, 2)
        self.assertEqual(called, [])
        self.assertIn("已存在", stdout.getvalue())
        self.assertEqual(RECORD.image_size(out)[1:], (4, 4))

    def test_place_copies_matching_format(self):
        raw = self.dir / "image.png"
        raw.write_bytes(png_bytes(8, 6))
        dst = self.dir / "out.png"
        self.assertTrue(CODEX.place(raw, dst))
        self.assertEqual(dst.read_bytes(), raw.read_bytes())

    def test_place_converts_jpeg_saved_as_png(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow not installed")
        if not CODEX.shutil.which("ffmpeg"):
            self.skipTest("ffmpeg not installed")
        raw = self.dir / "image.png"
        Image.new("RGB", (40, 30), (10, 20, 30)).save(raw, "JPEG")
        dst = self.dir / "out.png"
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertTrue(CODEX.place(raw, dst))
        self.assertEqual(RECORD.image_size(dst), ("png", 40, 30))

    def test_place_rejects_non_image(self):
        raw = self.dir / "image.png"
        raw.write_text("text", encoding="utf-8")
        self.assertFalse(CODEX.place(raw, self.dir / "out.png"))

    def run_codex_engine(self, header):
        """run_engine with a fake codex whose agent copies session B's image while its own session is A."""
        home = self.dir / "codex_home"
        own, other = "01a22900-0000-7000-8000-00000000000a", "01a22900-0000-7000-8000-00000000000b"
        for sid, colour in ((own, (255, 0, 0)), (other, (0, 0, 255))):
            folder = home / "generated_images" / sid
            folder.mkdir(parents=True)
            (folder / "exec-1.png").write_bytes(png_bytes(4, 4, colour))

        def fake_run(cmd, work, log, stdin):
            log.write_text(header.format(own=own), encoding="utf-8")
            (work / "image.png").write_bytes((home / "generated_images" / other / "exec-1.png").read_bytes())

        work = self.dir / "work"
        work.mkdir()
        with mock.patch.object(CODEX.shutil, "which", lambda name: name), \
                mock.patch.object(CODEX, "run_logged", fake_run), \
                mock.patch.dict(os.environ, {"CODEX_HOME": str(home)}):
            raw = CODEX.run_engine("codex", "x", "square", [], work, "low")
        return raw, home / "generated_images" / own, work

    def test_codex_image_comes_from_its_own_session(self):
        # 2026-11-30: two parallel runs finished seconds apart and one saved the other's picture as image.png
        raw, own_folder, _ = self.run_codex_engine("OpenAI Codex\n--------\nsession id: {own}\n--------\n")
        self.assertEqual(raw.parent, own_folder)
        self.assertEqual(raw.read_bytes(), png_bytes(4, 4, (255, 0, 0)))

    def test_codex_without_session_id_uses_agent_copy(self):
        raw, _, work = self.run_codex_engine("OpenAI Codex\n(no session line)\n")
        self.assertEqual(raw, work / "image.png")

    def test_codex_is_asked_only_to_draw(self):
        # 2026-11-30: told to save image.png, Codex spent minutes searching other sessions' folders for its picture
        codex = CODEX.task_text("codex", "A red apple", "square", ["a.png"])
        self.assertIn("then stop", codex)
        self.assertNotIn("image.png", codex)
        self.assertIn("A red apple", codex)
        self.assertIn("image1", codex)
        gemini = CODEX.task_text("gemini", "A red apple", "square", ["ref1.png"])
        self.assertIn("image.png", gemini)

    def codex_argv(self, model=""):
        seen = []
        work = self.dir / "argv_work"
        work.mkdir(exist_ok=True)
        with mock.patch.object(CODEX.shutil, "which", lambda name: name), \
                mock.patch.object(CODEX, "run_logged", lambda cmd, work, log, stdin: seen.append(list(cmd))), \
                mock.patch.dict(os.environ, {"CODEX_HOME": str(self.dir / "empty_home")}):
            CODEX.run_engine("codex", "x", "square", [], work, "low", model)
        return seen[0]

    def test_codex_effort_goes_in_through_its_own_flag(self):
        # `codex exec --help` marks -c as deprecated; the reasoning effort has a dedicated flag
        cmd = self.codex_argv()
        self.assertEqual(cmd[cmd.index("--effort") + 1], "low")
        self.assertNotIn("-c", cmd)
        self.assertFalse([part for part in cmd if "model_reasoning_effort" in part], cmd)

    def test_codex_gets_no_model_unless_one_is_named(self):
        # image calls run on the agent's default model (global rule); only an explicit --model adds -m
        self.assertNotIn("-m", self.codex_argv())
        named = self.codex_argv("some-model")
        self.assertEqual(named[named.index("-m") + 1], "some-model")

    def test_why_names_a_codex_session_without_image(self):
        log = self.dir / "codex.log"
        log.write_text("OpenAI Codex\n--------\nsession id: 01a22900-0000-7000-8000-00000000000a\n--------\n"
                       "user\nA red apple\ncodex\nDone.\n", encoding="utf-8")
        with mock.patch.dict(os.environ, {"CODEX_HOME": str(self.dir)}):   # never the user's own sessions
            self.assertIn("session 的資料夾裡沒有圖", CODEX.why(log, "A red apple"))
            log.write_text("session id: 01a22900-0000-7000-8000-00000000000a\nYou've hit your usage limit. "
                           "Try again at 10:28 PM.\n", encoding="utf-8")
            self.assertTrue(CODEX.why(log, "x").startswith("額度用完"))

    def test_why_is_not_misled_by_words(self):
        log = self.dir / "gemini.log"
        for text, prompt, expected in (
                ("Prompt:\nlimit\n\nYou've hit your usage limit.\n", "limit", "額度用完"),
                ("Prompt:\n You've hit your usage limit\n\nDone.\n", " You've hit your usage limit", "沒裝、沒登入"),
                ("Prompt:\nA poster about the usage limit\n\nDone.\n", "A poster about the usage limit", "沒裝、沒登入"),
                ("Error: conversation not found\n", "x", "沒裝、沒登入"),
                ('{"code": 503, "message": "No capacity available for model", "status": "UNAVAILABLE"}\n', "x", "伺服器忙"),
                ("Prompt:\nA sign that says 503 Service Unavailable\n\nDone.\n", "A sign that says 503 Service Unavailable", "沒裝、沒登入"),
                ("agy (AntiGravity CLI) not found", "x", "這台沒有裝"), ("codex CLI not found", "x", "這台沒有裝")):
            log.write_text(text, encoding="utf-8")
            self.assertTrue(CODEX.why(log, prompt).startswith(expected), (text, CODEX.why(log, prompt)))

    def test_newest_whole_picture_of_the_session_wins(self):
        sid = "01a22900-0000-7000-8000-00000000000a"
        folder = self.dir / "generated_images" / sid
        folder.mkdir(parents=True)
        for i, (name, data) in enumerate((("a.png", png_bytes(4, 4)), ("b.png", png_bytes(5, 5)),
                                          ("c.png", png_bytes(6, 6)[:-15]))):
            (folder / name).write_bytes(data)
            os.utime(folder / name, (1000 + i, 1000 + i))
        log = self.dir / "codex.log"
        log.write_text(f"session id: {sid}\n", encoding="utf-8")
        with mock.patch.dict(os.environ, {"CODEX_HOME": str(self.dir)}):
            self.assertEqual(CODEX.codex_session_image(log).name, "b.png")

    def test_sizes_nobody_can_draw(self):
        for size in ((1920, 1080), (1080, 1920), (108, 192), (1200, 8000), (16, 16)):
            self.assertEqual(CODEX.size_problem(size), "", size)
        for size in ((1, 5000), (15, 100), (20000, 1080), (16000, 16000), (100, 2001)):
            self.assertTrue(CODEX.size_problem(size), size)

    def fit_columns(self, width, height, size):
        """Fit a picture whose left third is red, middle green, right blue; the colours at the left, centre, right."""
        from PIL import Image
        raw, dst = self.dir / "raw.png", self.dir / "fit.png"
        image = Image.new("RGB", (width, height))
        for i, colour in enumerate(((255, 0, 0), (0, 255, 0), (0, 0, 255))):
            image.paste(colour, (i * width // 3, 0, (i + 1) * width // 3, height))
        image.save(raw)
        self.assertTrue(CODEX.fit(raw, dst, *size))
        with Image.open(dst) as done:
            self.assertEqual(done.size, size)
            return [max(range(3), key=done.convert("RGB").getpixel((x, size[1] // 2)).__getitem__)
                    for x in (2, size[0] // 2, size[0] - 3)]

    def test_crop_is_centred_and_on_the_right_axis(self):
        try:
            import PIL  # noqa: F401
        except ImportError:
            self.skipTest("Pillow not installed")
        if not CODEX.shutil.which("ffmpeg"):
            self.skipTest("ffmpeg not installed")
        self.assertEqual(self.fit_columns(300, 100, (60, 60)), [1, 1, 1])    # wide to square: only the middle stays
        self.assertEqual(self.fit_columns(300, 300, (60, 20)), [0, 1, 2])    # square to wide: full width stays

    def test_jpeg_is_stored_in_good_quality(self):
        try:
            from PIL import Image, ImageChops, ImageStat
        except ImportError:
            self.skipTest("Pillow not installed")
        if not CODEX.shutil.which("ffmpeg"):
            self.skipTest("ffmpeg not installed")
        raw, dst = self.dir / "raw.png", self.dir / "o.jpg"
        image = Image.new("RGB", (320, 180))   # full of detail: ffmpeg's default quality is off by about 14 here
        image.putdata([((x * 7 + y * 3) % 256, x * y % 256, (x * 3 + x * y * 13 % 40) % 256)
                       for y in range(180) for x in range(320)])
        image.save(raw)
        for make in (lambda: CODEX.place(raw, dst), lambda: CODEX.fit(raw, dst, 320, 180)):
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertTrue(make())
            with Image.open(dst) as done:
                error = max(ImageStat.Stat(ImageChops.difference(image, done.convert("RGB"))).rms)
            self.assertLess(error, 9)

    def test_transparent_picture_becomes_white_in_a_jpeg(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow not installed")
        if not CODEX.shutil.which("ffmpeg"):
            self.skipTest("ffmpeg not installed")
        raw = self.dir / "alpha.png"
        image = Image.new("RGBA", (80, 80), (0, 0, 0, 0))
        image.paste((255, 0, 0, 255), (30, 30, 50, 50))
        image.save(raw)
        for make in (lambda dst: CODEX.place(raw, dst), lambda dst: CODEX.fit(raw, dst, 40, 40)):
            dst = self.dir / "o.jpg"
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertTrue(make(dst))
            with Image.open(dst) as done:
                self.assertTrue(min(done.convert("RGB").getpixel((3, 3))) > 240)
                red, green, _ = done.convert("RGB").getpixel((done.width // 2, done.height // 2))
                self.assertTrue(red > 200 and green < 60)

    def test_why_reads_what_the_image_tool_answered(self):
        # 2026-12-19 wording: the CLI log only had the agent's own words, the reason was in the session's rollout file
        sid = "01a22900-0000-7000-8000-00000000000a"
        home = self.dir / "codex_home"
        day = home / "sessions" / "2026" / "12" / "19"
        day.mkdir(parents=True)
        rollout = day / f"rollout-2026-12-19T22-43-21-{sid}.jsonl"
        log = self.dir / "codex.log"
        log.write_text(f"OpenAI Codex\n--------\nsession id: {sid}\n--------\n" + "x\n" * 15000 + "Sorry.\n",
                       encoding="utf-8")
        limit = {"error": {"type": "usage_limit_reached", "message": "The usage limit has been reached",
                           "resets_at": 1797685212, "resets_in_seconds": 15446}}
        blocked = {"error": {"message": "Your request was rejected by the safety system.", "code": "moderation_blocked"}}
        with mock.patch.dict(os.environ, {"CODEX_HOME": str(home)}):
            for answer, expected in ((limit, "額度用完，"), (blocked, "被安全機制擋下")):
                text = "image generation failed: http 4xx: Some(" + json.dumps(json.dumps(answer)) + ")"
                rollout.write_text(json.dumps({"output": text}) + "\n", encoding="utf-8")
                reason = CODEX.why(log, "A red apple")
                self.assertTrue(reason.startswith(expected), reason)
                self.assertEqual("後恢復" in reason, answer is limit)

    def test_closest_shape_and_crop_warning(self):
        for size, shape in (((1920, 1080), "landscape"), ((1080, 1920), "portrait"), ((1080, 1350), "square"),
                            ((1344, 768), "landscape"), ((1200, 4000), "portrait")):
            self.assertEqual(CODEX.closest_shape(size), shape, size)
        self.assertIsNone(CODEX.crop_warning((1536, 1024), (1920, 1080)))
        self.assertIn("切掉", CODEX.crop_warning((1672, 941), (1080, 1920)))


FAKE_CODEX = """#!{python}
import json, os, pathlib, subprocess, sys
task = sys.stdin.buffer.read().decode("utf-8")
home = pathlib.Path(os.environ["CODEX_HOME"])
argv = sys.argv[1:]
refs = [argv[i + 1] for i, word in enumerate(argv) if word == "-i"]
seen = [[pathlib.Path(r).name, pathlib.Path(r).read_bytes().hex()] for r in refs]
(home / "call.json").write_text(json.dumps(dict(argv=argv, task=task, refs=seen)))
sid = "01a22900-0000-7000-8000-00000000000a"
print("OpenAI Codex\\n--------\\nsession id: " + sid + "\\n--------", flush=True)
if os.environ.get("FAKE_HOOK"):   # something that happens while the engine draws
    subprocess.run(["/bin/sh", "-c", os.environ["FAKE_HOOK"]], check=True)
if os.environ.get("FAKE_HANG"):   # a helper that would write into the folder long after the timeout
    late = "import time, pathlib; time.sleep(1.2); pathlib.Path(" + repr(str(home / "late")) + ").write_text('x')"
    subprocess.run([sys.executable, "-c", late])
if (home / "drawn.png").exists():
    folder = home / "generated_images" / sid
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "exec-1.png").write_bytes((home / "drawn.png").read_bytes())
else:
    print("Sorry.")
"""
FAKE_AGY = """#!{python}
import json, os, pathlib, sys
home = pathlib.Path(os.environ["CODEX_HOME"])
refs = [[n, pathlib.Path(n).read_bytes().hex()] for n in sorted(os.listdir(".")) if n.startswith("ref")]
(home / "agy.json").write_text(json.dumps(dict(argv=sys.argv[1:], refs=refs)))
if (home / "agy.png").exists():
    pathlib.Path("image.png").write_bytes((home / "agy.png").read_bytes())
"""


@unittest.skipIf(os.name == "nt", "the fake codex is a POSIX script")
class FakeCodexCliTests(unittest.TestCase):
    """The whole script with a fake `codex` first on PATH: what it sends, and that bad input never reaches it."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name).resolve()
        self.home, bin_dir = self.dir / "home", self.dir / "bin"
        self.home.mkdir()
        bin_dir.mkdir()
        for name, text in (("codex", FAKE_CODEX), ("agy", FAKE_AGY)):
            fake = bin_dir / name
            fake.write_text(text.replace("{python}", sys.executable), encoding="utf-8")
            fake.chmod(0o755)
        self.bin, self.scratch = bin_dir, self.dir / "scratch"
        self.scratch.mkdir()
        self.env = {"PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "CODEX_HOME": str(self.home)}
        self.work = self.dir / "工作 夾"
        self.work.mkdir()
        self.ref = self.work / "媽媽,正面.png"
        self.ref.write_bytes(png_bytes(8, 8, (1, 2, 3)))
        self.out = self.work / "圖.png"

    def run_cli(self, *args, drawn=(48, 27), **env):
        """drawn: the size of the picture Codex makes, its bytes, or None for no picture."""
        picture, call = self.home / "drawn.png", self.home / "call.json"
        for old in (picture, call, self.home / "agy.json"):
            old.unlink(missing_ok=True)
        CODEX.shutil.rmtree(self.home / "generated_images", ignore_errors=True)
        if drawn is not None:
            picture.write_bytes(drawn if isinstance(drawn, bytes) else png_bytes(*drawn))
        with mock.patch.dict(os.environ, {**self.env, **env}), mock.patch.object(tempfile, "tempdir", str(self.scratch)), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            code = CODEX.main([str(a) for a in args])
        return code, out.getvalue(), json.loads(call.read_text()) if call.exists() else None

    def test_dry_run_prints_the_plan_and_starts_nothing(self):
        if not CODEX.shutil.which("ffmpeg"):
            self.skipTest("ffmpeg not installed")   # --size is checked before anything else
        out = self.work / "還沒有的資料夾" / "圖.png"
        code, text, call = self.run_cli("--prompt", "A calm desk", "--ref", self.ref, "--out", out, "--size", "1344x768",
                                        "--engines", "codex,gemini", "--record", "--dry-run")
        self.assertEqual(code, 0, text)
        self.assertIsNone(call)                                   # the fake codex was never started
        self.assertFalse((self.home / "agy.json").exists())       # nor the fake agy
        self.assertFalse(out.exists())
        self.assertFalse(out.parent.exists())                     # not even the folder
        self.assertEqual(list(self.scratch.iterdir()), [])        # no scratch folder, no copy of the reference
        self.assertFalse(Path(str(out) + ".ai.json").exists())
        for part in ("DRY-RUN：", f"engine=codex 指令：{self.bin / 'codex'} exec", "engine=gemini 指令：", "會送到 OpenAI", "會送到 Google",
                     f"輸出：{out}", "--size 1344x768", f"紀錄：{out}.ai.json", f"RESULT ok=dry-run engines=codex,gemini path={out}"):
            self.assertIn(part, text)
        self.assertNotIn("ok=yes", text)
        self.assertNotIn("A calm desk", text)                     # the prompt itself is not echoed
        # the same arguments without --dry-run do reach the engine and write the picture
        code, text, call = self.run_cli("--prompt", "A calm desk", "--ref", self.ref, "--out", out, "--size", "1344x768", "--record")
        self.assertEqual(code, 0, text)
        self.assertIsNotNone(call)
        self.assertTrue(out.exists())

    def test_dry_run_still_stops_on_bad_input_and_says_when_the_cli_is_missing(self):
        code, text, call = self.run_cli("--prompt", "x", "--ref", self.work / "沒有.png", "--out", self.out, "--dry-run")
        self.assertEqual((code, call), (2, None), text)
        self.assertNotIn("DRY-RUN", text)
        (self.bin / "codex").rename(self.bin / "codex.off")
        with mock.patch.object(CODEX.shutil, "which", lambda name: None):
            code, text, call = self.run_cli("--prompt", "x", "--out", self.out, "--dry-run")
        self.assertEqual((code, call), (0, None), text)
        self.assertIn("這台找不到 codex CLI", text)
        self.assertFalse(self.out.exists())

    def test_reference_reaches_codex_whole(self):
        # -i splits at commas and takes every value after it; codex exec then draws without the reference (2026-12-26)
        code, text, call = self.run_cli("--prompt", "A calm slide", "--ref", self.ref, "--out", self.out, "--record")
        self.assertEqual(code, 0, text)
        self.assertEqual(call["refs"], [["ref1.png", self.ref.read_bytes().hex()]])
        self.assertLess(call["argv"].index("-"), call["argv"].index("-i"))
        self.assertNotIn(",", " ".join(call["argv"]))
        self.assertNotIn("-m", call["argv"])
        self.assertIn("A calm slide", call["task"])
        record = json.loads((self.work / "圖.png.ai.json").read_text(encoding="utf-8"))
        self.assertEqual(record["references"][0]["file"], self.ref.name)

    def test_bad_input_never_reaches_codex(self):
        fake = self.work / "fake.png"
        fake.write_text("not an image", encoding="utf-8")
        empty, big5 = self.work / "empty.txt", self.work / "big5.txt"
        empty.write_text("\n", encoding="utf-8")
        big5.write_bytes("畫一顆蘋果".encode("big5"))
        rich = self.work / "p.rtf"
        rich.write_text("{\\rtf1 A red apple}", encoding="utf-8")
        plain_file = self.work / "file"
        plain_file.write_text("x", encoding="utf-8")
        before = self.ref.read_bytes()
        cases = {
            "unreadable reference": ["--prompt", "x", "--out", self.out, "--ref", fake],
            "six references": ["--prompt", "x", "--out", self.out] + ["--ref", self.ref] * 6,
            "missing prompt file": ["--prompt", "prompts/page_03.txt", "--out", self.out],
            "missing prompt file with a space": ["--prompt", "工作 夾/page 03.md", "--out", self.out],
            "missing prompt file, no slash": ["--prompt", "page 03.txt", "--out", self.out],
            "missing YAML prompt": ["--prompt", "~/none/page.yaml", "--out", self.out],
            "missing Markdown prompt": ["--prompt", "page.markdown", "--out", self.out],
            "missing .text prompt": ["--prompt", "page.text", "--out", self.out],
            "missing Word prompt": ["--prompt", "my page.docx", "--out", self.out],
            "existing RTF prompt": ["--prompt", rich, "--out", self.out],
            "folder as prompt": ["--prompt", self.work, "--out", self.out],
            "size too long and thin": ["--prompt", "x", "--out", self.out, "--size", "20x5000"],
            "missing reference in the home folder": ["--prompt", "x", "--out", self.out, "--ref", "~/none/x.png"],
            "empty prompt": ["--prompt", " ", "--out", self.out],
            "empty prompt file": ["--prompt", empty, "--out", self.out],
            "prompt file not UTF-8": ["--prompt", big5, "--out", self.out],
            "out is a folder": ["--prompt", "x", "--out", self.work],
            "out suffix": ["--prompt", "x", "--out", self.work / "o.pdf"],
            "out below a file": ["--prompt", "x", "--out", plain_file / "o.png"],
            "out is the reference": ["--prompt", "x", "--out", self.ref, "--ref", self.ref],
            "shape against size": ["--prompt", "x", "--out", self.out, "--shape", "landscape", "--size", "1080x1920"],
        }
        for name, args in cases.items():
            with self.subTest(name):
                if "--size" in args and not CODEX.shutil.which("ffmpeg"):
                    continue
                code, text, call = self.run_cli(*args)
                self.assertEqual(code, 2, text)
                self.assertIn("STOP", text)
                self.assertIsNone(call)
        self.assertEqual(self.ref.read_bytes(), before)
        self.assertFalse(self.out.exists())

    def test_prompt_text_that_mentions_a_file_name_is_still_a_prompt(self):
        for prompt in ("A sign that says readme.md.", "~wave, a poster", "two lines\nreadme.md", "Fig. " * 60 + "a.txt"):
            code, text, call = self.run_cli("--prompt", prompt, "--out", self.out)
            self.assertEqual(code, 0, text)
            self.assertIn(prompt, call["task"])

    def test_shape_follows_size(self):
        if not CODEX.shutil.which("ffmpeg"):
            self.skipTest("ffmpeg not installed")
        code, text, call = self.run_cli("--prompt", "x", "--out", self.out, "--size", "108x192", drawn=(27, 48))
        self.assertEqual(code, 0, text)
        self.assertIn(CODEX.SHAPES["portrait"], call["task"])
        self.assertNotIn("WARN", text)
        code, text, _ = self.run_cli("--prompt", "x", "--out", self.out, "--size", "108x192", drawn=(48, 27))
        self.assertIn("WARN", text)

    def test_final_image_folder_needs_approval(self):
        for name, kind in CODEX.APPROVAL_LOGS.items():
            with self.subTest(kind):
                task = self.dir / kind
                (task / "briefs").mkdir(parents=True)
                out = task / "assets" / "images" / "card.png"
                code, text, _ = self.run_cli("--prompt", "x", "--out", out)
                self.assertEqual(code, 0, text)   # no approval log next to it: an ordinary project folder
                (task / "briefs" / name).write_text("x", encoding="utf-8")
                code, text, call = self.run_cli("--prompt", "x", "--out", out.with_name("v2.png"))
                self.assertEqual(code, CODEX.BLOCKED)
                self.assertIn(f"--approval {kind}:", text)
                self.assertIsNone(call)
                sample = task / "assets" / "style-samples" / "a.png"
                self.assertEqual(self.run_cli("--prompt", "x", "--out", sample)[0], 0)
                deeper = task / "Assets" / "IMAGES" / "zones" / "z.png"   # the same folder on macOS and Windows
                self.assertEqual(self.run_cli("--prompt", "x", "--out", deeper)[0], CODEX.BLOCKED)
        self.assertEqual(set(CODEX.APPROVAL_LOGS.values()), set(CODEX.APPROVAL_VALIDATORS))

    def test_broken_pictures_are_not_a_success(self):
        self.out.write_bytes(png_bytes(4, 4))
        before = self.out.read_bytes()
        for name, data in broken_pictures().items():
            with self.subTest(name):
                code, text, _ = self.run_cli("--prompt", "x", "--out", self.out, "--record", drawn=data)
                self.assertEqual(code, CODEX.ASK, text)
                self.assertIn("不是可讀的完整圖檔", text)
                self.assertNotIn("RESULT", text)
                self.assertEqual(self.out.read_bytes(), before)
                broken = self.work / name
                broken.write_bytes(data)
                code, text, call = self.run_cli("--prompt", "x", "--out", self.out, "--ref", broken)
                self.assertEqual((code, call), (2, None), text)

    def test_only_the_engines_the_user_allowed_are_used(self):
        # moving down the route is the user's call (2026-11-27)
        (self.home / "agy.png").write_bytes(png_bytes(48, 27))
        code, text, call = self.run_cli("--prompt", "x", "--out", self.out, drawn=None)
        self.assertEqual(code, CODEX.ASK)
        self.assertIsNotNone(call)
        self.assertFalse((self.home / "agy.json").exists())
        self.assertFalse(self.out.exists())
        self.assertIn("ASK：", text)
        self.assertIn("--engines codex,gemini", text)
        code, text, _ = self.run_cli("--prompt", "x", "--out", self.out, "--engines", "codex,codex", drawn=None)
        self.assertEqual((code, text.count("沒有生出圖")), (CODEX.ASK, 1))
        self.assertFalse((self.home / "agy.json").exists())

    def test_gemini_gets_the_references_and_its_own_engine_name(self):
        (self.home / "agy.png").write_bytes(png_bytes(48, 27))
        second = self.work / "b.jpg"
        second.write_bytes(jpeg_bytes())
        code, text, call = self.run_cli("--prompt", "x", "--out", self.out, "--engines", "gemini", "--record",
                                        "--ref", self.ref, "--ref", second)
        self.assertEqual(code, 0, text)
        self.assertIsNone(call)
        agy = json.loads((self.home / "agy.json").read_text())
        self.assertEqual(agy["refs"], [["ref1.png", self.ref.read_bytes().hex()], ["ref2.jpg", second.read_bytes().hex()]])
        self.assertIn("--sandbox", agy["argv"])
        self.assertIn("image1 = ref1.png, image2 = ref2.jpg", agy["argv"][-1])
        record = json.loads((self.work / "圖.png.ai.json").read_text(encoding="utf-8"))
        self.assertEqual((record["engine"], record["uploaded_to"]), ("gemini-cli", "google"))
        self.assertEqual([r["file"] for r in record["references"]], [self.ref.name, "b.jpg"])

    def test_codex_arguments(self):
        second = self.work / "b.jpg"
        second.write_bytes(jpeg_bytes())
        _, _, call = self.run_cli("--prompt", "x", "--out", self.out, "--ref", self.ref, "--ref", second, "--model", "m-1")
        self.assertEqual([r[1] for r in call["refs"]], [self.ref.read_bytes().hex(), second.read_bytes().hex()])
        self.assertEqual(call["argv"][call["argv"].index("-s") + 1], "workspace-write")
        self.assertEqual(call["argv"][call["argv"].index("-m") + 1], "m-1")
        # -i takes every value after it, so the "-" (task on stdin) must come before the first -i and nothing may
        # follow the last picture (real Codex CLI against a local server, 2026-12-26)
        self.assertEqual([Path(a).name for a in call["argv"][-5:]], ["-", "-i", "ref1.png", "-i", "ref2.jpg"])

    def test_failed_run_keeps_the_log_but_not_the_private_references(self):
        code, text, _ = self.run_cli("--prompt", "x", "--out", self.out, "--ref", self.ref, drawn=None)
        self.assertEqual(code, CODEX.ASK)
        kept = [p.name for folder in self.scratch.iterdir() for p in folder.iterdir()]
        self.assertEqual(kept, ["codex.log"])

    def test_reference_changed_while_drawing_keeps_the_hash_that_was_sent(self):
        sent = hashlib.sha256(self.ref.read_bytes()).hexdigest()
        code, text, _ = self.run_cli("--prompt", "x", "--out", self.out, "--ref", self.ref, "--record",
                                     FAKE_HOOK=f"printf changed > '{self.ref}'")
        self.assertEqual(code, 0, text)
        record = json.loads((self.work / "圖.png.ai.json").read_text(encoding="utf-8"))
        self.assertEqual(record["references"], [{"file": self.ref.name, "sha256": sent}])
        self.assertEqual(record["sha256"], hashlib.sha256(self.out.read_bytes()).hexdigest())

    def test_names_the_system_refuses_stop_before_drawing(self):
        long = self.dir / ("長" * 300 + ".png")
        for extra in (["--out", str(long)], ["--out", str(self.dir / "o.png"), "--ref", str(long)]):
            with mock.patch.object(CODEX, "run_engine") as engine, contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(CODEX.main(["--prompt", "一隻貓", *extra]), 2)
            self.assertIn("太長", out.getvalue())
            engine.assert_not_called()

    def test_a_signal_during_the_conversion_waits_for_ffmpeg(self):
        seen = []

        def convert(command, **_options):
            os.kill(os.getpid(), signal.SIGTERM)   # arrives while ffmpeg is writing
            seen.append(CODEX.STOPPER.caught)
            return subprocess.CompletedProcess(command, 0)
        with CODEX.STOPPER, mock.patch.object(CODEX.subprocess, "run", side_effect=subprocess.TimeoutExpired("ffmpeg", 1)):
            self.assertFalse(CODEX.ffmpeg_image(self.ref, self.out, "null"))
        with CODEX.STOPPER, mock.patch.object(CODEX.subprocess, "run", side_effect=convert):
            with self.assertRaises(CODEX.Stopped):
                CODEX.ffmpeg_image(self.ref, self.out, "null")
        self.assertEqual(seen, [signal.SIGTERM])

    def test_timeout_stops_the_whole_process_group(self):
        with mock.patch.object(CODEX, "ENGINE_TIMEOUT", 0.6):
            code, text, _ = self.run_cli("--prompt", "x", "--out", self.out, FAKE_HANG="1")
        self.assertEqual(code, CODEX.ASK, text)
        self.assertIn("沒畫完", text)
        time.sleep(1.2)
        self.assertFalse((self.home / "late").exists(), "a helper went on after the timeout")

    def gone(self, pid):
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return True
        return False

    def test_a_stopped_run_leaves_no_engine_and_no_references(self):
        # Ctrl-C, a command timeout (SIGTERM) and a closed terminal (SIGHUP), sent to the caller's process group
        (self.home / "drawn.png").write_bytes(png_bytes(48, 27))
        pids = self.home / "pids"
        hang = f"sleep 60 & echo $$ $! > '{pids}.new' && mv '{pids}.new' '{pids}'; wait"
        env = {**os.environ, **self.env, "FAKE_HOOK": hang, "TMPDIR": str(self.scratch)}

        def defaults():   # a shell starts background jobs with SIGINT ignored, and so would this test's child
            for name in ("SIGINT", "SIGTERM", "SIGHUP"):
                signal.signal(getattr(signal, name), signal.SIG_DFL)

        for name in ("SIGINT", "SIGTERM", "SIGHUP"):
            with self.subTest(name):
                pids.unlink(missing_ok=True)
                run = subprocess.Popen([sys.executable, "-B", str(SCRIPTS / "codex_image.py"), "--prompt", "x", "--ref",
                                        str(self.ref), "--out", str(self.out)], env=env, stdin=subprocess.DEVNULL,
                                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True,
                                       preexec_fn=defaults)
                started = []
                try:
                    end = time.monotonic() + 20
                    while not pids.exists() and time.monotonic() < end:
                        time.sleep(0.02)
                    started = [int(pid) for pid in pids.read_text().split()]
                    self.assertTrue([p for p in self.scratch.rglob("ref1.png")])
                    os.killpg(run.pid, getattr(signal, name))
                    text = run.communicate(timeout=20)[0].decode("utf-8", "replace")
                    self.assertEqual(run.returncode, 128 + getattr(signal, name), text)
                    self.assertNotIn("Traceback", text)
                    end = time.monotonic() + 5   # a killed grandchild needs a moment to be collected
                    while not all(map(self.gone, started)) and time.monotonic() < end:
                        time.sleep(0.02)
                    self.assertTrue(all(map(self.gone, started)), "the engine or its helper is still running")
                    self.assertEqual(list(self.scratch.rglob("ref*")), [])
                    self.assertFalse(self.out.exists())
                finally:
                    for pid in (run.pid, *started):
                        with contextlib.suppress(ProcessLookupError):
                            os.kill(pid, signal.SIGKILL)
                    run.stdout.close()
                    run.wait()

    def test_signal_during_the_start_of_the_engine_waits_for_it(self):
        real, seen = subprocess.Popen, []

        def popen(*args, **kwargs):
            process = real(*args, **kwargs)
            seen.append(process.pid)
            os.kill(os.getpid(), signal.SIGTERM)   # the caller does not know the new process yet
            time.sleep(0.05)
            return process

        with mock.patch.object(CODEX.subprocess, "Popen", popen):
            code, text, _ = self.run_cli("--prompt", "x", "--out", self.out, FAKE_HOOK="sleep 30")
        self.assertEqual(code, 128 + signal.SIGTERM, text)
        self.assertTrue(seen and self.gone(seen[0]))

    def test_signal_handlers_are_put_back_and_nohup_is_respected(self):
        before = {sig: signal.getsignal(sig) for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)}
        self.addCleanup(signal.signal, signal.SIGHUP, before[signal.SIGHUP])
        self.assertEqual(self.run_cli("--prompt", "x", "--out", self.out)[0], 0)
        self.assertEqual({sig: signal.getsignal(sig) for sig in before}, before)
        self.assertNotIn(CODEX.STOPPER.on_signal, before.values())   # nor did an earlier run leave its own behind
        signal.signal(signal.SIGHUP, signal.SIG_IGN)
        self.assertEqual(self.run_cli("--prompt", "x", "--out", self.out, FAKE_HOOK=f"kill -HUP {os.getpid()}")[0], 0)

    def test_file_that_appears_while_drawing_is_not_overwritten(self):
        hook = f"printf mine > '{self.out}'"
        code, text, _ = self.run_cli("--prompt", "x", "--out", self.out, "--no-overwrite", FAKE_HOOK=hook)
        self.assertEqual(code, CODEX.UNSAVED, text)
        self.assertEqual(self.out.read_text(), "mine")
        self.assertNotIn("ASK", text)
        self.assertEqual([p.name for p in self.work.iterdir() if p.name.startswith(".")], [])
        with mock.patch.object(CODEX.os, "link", side_effect=OSError("no hard links here")):
            code, text, _ = self.run_cli("--prompt", "x", "--out", self.out, "--no-overwrite")
            self.assertEqual(code, 2)   # it is there from the start this time
            self.out.unlink()
            self.assertEqual(self.run_cli("--prompt", "x", "--out", self.out, "--no-overwrite")[0], 0)
            self.assertEqual(RECORD.whole_image(self.out), ("png", 48, 27))
            self.out.unlink()
            code, text, _ = self.run_cli("--prompt", "x", "--out", self.out, "--no-overwrite", FAKE_HOOK=hook)
            self.assertEqual((code, self.out.read_text()), (CODEX.UNSAVED, "mine"))

    @unittest.skipIf(getattr(os, "geteuid", lambda: 1)() == 0, "root can write anywhere")
    def test_output_that_cannot_be_written_stops_before_drawing(self):
        locked = self.dir / "locked"
        locked.mkdir()
        locked.chmod(0o555)
        self.addCleanup(locked.chmod, 0o755)
        self.out.write_bytes(png_bytes(4, 4))
        self.out.chmod(0o444)
        for out in (locked / "o.png", locked / "new" / "o.png", self.out):
            code, text, call = self.run_cli("--prompt", "x", "--out", out)
            self.assertEqual((code, call), (2, None), text)
        self.assertEqual(RECORD.whole_image(self.out), ("png", 4, 4))

    @unittest.skipIf(getattr(os, "geteuid", lambda: 1)() == 0, "root can write anywhere")
    def test_drawn_picture_that_cannot_be_stored_is_kept(self):
        folder = self.dir / "later"
        folder.mkdir()
        self.addCleanup(folder.chmod, 0o755)
        code, text, _ = self.run_cli("--prompt", "x", "--out", folder / "o.png", "--engines", "codex,gemini", "--ref", self.ref,
                                     FAKE_HOOK=f"chmod 555 '{folder}'")
        self.assertEqual(code, CODEX.UNSAVED, text)
        self.assertNotIn("ASK", text)
        self.assertFalse((self.home / "agy.json").exists())
        self.assertEqual([p.name for work in self.scratch.iterdir() for p in work.iterdir()], ["codex.log"])
        kept = Path(re.search(r"原圖在 (\S+\.png)", text).group(1))
        self.assertEqual(RECORD.whole_image(kept), ("png", 48, 27))

    def test_missing_ffmpeg_or_encoder_stops_before_drawing(self):
        only = {"PATH": str(self.bin)}
        for args in (["--out", self.work / "o.jpg"], ["--out", self.work / "o.webp"], ["--out", self.out, "--size", "64x36"]):
            code, text, call = self.run_cli("--prompt", "x", *args, **only)
            self.assertEqual((code, call), (2, None), text)
            self.assertIn("ffmpeg", text)
        self.assertEqual(self.run_cli("--prompt", "x", "--out", self.out, **only)[0], 0)   # a PNG needs no ffmpeg
        code, text, _ = self.run_cli("--prompt", "x", "--out", self.out, drawn=jpeg_bytes(), **only)
        self.assertEqual(code, CODEX.UNSAVED, text)   # the engine sent a JPEG after all: the picture is not lost
        fake = self.bin / "ffmpeg"
        fake.write_text("#!/bin/sh\necho ' V....D mjpeg   MJPEG'\necho ' V....D png   PNG'\n", encoding="utf-8")
        fake.chmod(0o755)
        code, text, call = self.run_cli("--prompt", "x", "--out", self.work / "o.webp", **only)
        self.assertEqual((code, call), (2, None), text)
        self.assertIn("libwebp", text)

    def test_new_file_gets_the_usual_permissions(self):
        self.assertEqual(self.run_cli("--prompt", "x", "--out", self.out)[0], 0)
        plain = self.work / "plain"
        plain.write_text("x")
        self.assertEqual(self.out.stat().st_mode, plain.stat().st_mode)

    def test_reference_in_the_home_folder(self):
        code, text, call = self.run_cli("--prompt", "x", "--out", self.out, "--ref", "~/媽媽,正面.png", HOME=str(self.work))
        self.assertEqual(code, 0, text)
        self.assertEqual(len(call["refs"]), 1)


class AspectTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def run_cli(self, *args):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = ASPECT.main(list(args))
        return code, out.getvalue()

    def test_exact_ratio_passes_and_wrong_ratio_fails(self):
        good = self.dir / "card.png"
        good.write_bytes(png_bytes(90, 160))
        bad = self.dir / "bad.png"
        bad.write_bytes(png_bytes(100, 160))
        self.assertEqual(self.run_cli("--ratio", "9:16", str(good))[0], 0)
        code, text = self.run_cli("--ratio", "9:16", str(good), str(bad))
        self.assertEqual(code, 1)
        self.assertIn("bad.png", text)

    def test_missing_and_non_image_fail(self):
        fake = self.dir / "fake.png"
        fake.write_text("x", encoding="utf-8")
        self.assertEqual(self.run_cli("--ratio", "1:1", str(fake))[0], 1)
        self.assertEqual(self.run_cli("--ratio", "1:1", str(self.dir / "nope.png"))[0], 1)

    def test_nan_or_infinite_tolerance_is_rejected(self):
        bad = self.dir / "bad.png"
        bad.write_bytes(png_bytes(100, 160))
        for value in ("nan", "inf"):
            code, text = self.run_cli("--ratio", "9:16", "--tolerance-pixels", value, str(bad))
            self.assertEqual(code, 1, value)
            self.assertIn("有限數字", text)

    def test_truncated_png_reports_instead_of_traceback(self):
        cut = self.dir / "cut.png"
        cut.write_bytes(png_bytes(90, 160)[:20])
        code, text = self.run_cli("--ratio", "9:16", str(cut))
        self.assertEqual(code, 1)
        self.assertIn("cut.png", text)

    def test_half_written_pictures_do_not_pass(self):
        for name, data in broken_pictures().items():
            path = self.dir / name
            path.write_bytes(data)
            width, height = RECORD.image_size(path)[1:]
            code, text = self.run_cli("--ratio", f"{width}:{height}", str(path))
            self.assertEqual(code, 1, name)
            self.assertIn("無法讀取", text)

    def test_jpeg_and_webp_are_measured(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow not installed")
        paths = []
        for fmt, suffix in (("JPEG", ".jpg"), ("WEBP", ".webp")):
            path = self.dir / f"x{suffix}"
            Image.new("RGB", (90, 160), (10, 20, 30)).save(path, fmt)
            paths.append(str(path))
        self.assertEqual(self.run_cli("--ratio", "9:16", *paths)[0], 0)


PLAN_FILL = {
    "{從原文保留的情境、衝突或痛點}": "老師每天備課到深夜，卻覺得學生沒在聽",
    "{從原文保留的因果、心理狀態或矛盾}": "原文無此類",
    "{從原文保留的概念、模型、區辨或原則}": "先定學習任務，再決定畫面",
    "{從原文保留的具體步驟、順序、資源或邊界}": "一頁只放一個主張；口說內容放講稿",
    "{從原文保留的最終結論}": "少即是多",
    "主標題：{台灣繁體中文}": "主標題：備課不是做投影片",
    "副標題：{台灣繁體中文}": "副標題：先想學生要做什麼",
    "{依五類覆蓋整理的所有正文、對比、步驟與金句}": "\n  - 情境：備課到深夜\n  - 方法：一頁一主張",
    "{若無則寫「無」}": "無",
    "{由上到下的閱讀順序；每個插畫／箭頭／分隔線如何協助哪一段文字}": "由上而下：情境插畫帶出標題，箭頭連到方法區",
}


def plan_template():
    text = (SKILL / "references" / "high-density-knowledge-card.md").read_text(encoding="utf-8")
    return re.search(r"```markdown\n(.*?)```", text, re.S).group(1)


def filled_plan():
    filled = plan_template()
    for old, new in PLAN_FILL.items():
        assert old in filled, old
        filled = filled.replace(old, new)
    return filled


class PlanTests(unittest.TestCase):
    def template(self):
        text = (SKILL / "references" / "high-density-knowledge-card.md").read_text(encoding="utf-8")
        return re.search(r"```markdown\n(.*?)```", text, re.S).group(1)

    def test_unfilled_template_fails(self):
        errors = PLAN.check_plan(self.template())
        self.assertTrue(any("範本原句" in e for e in errors) and any("佔位" in e for e in errors), errors)

    def test_filled_plan_passes(self):
        self.assertEqual(PLAN.check_plan(filled_plan()), [])

    def test_empty_field_fails(self):
        plan = self.template().replace("{台灣繁體中文}", "")
        self.assertTrue(any("主標題" in e for e in PLAN.check_plan(plan)))

    def cases(self, pairs):
        good = filled_plan()
        for name, old, new in pairs:
            plan = re.sub(old, new, good)
            self.assertNotEqual(plan, good, name)
            yield name, PLAN.check_plan(plan)

    EVERY_CLASS, TITLE, RATIO = r"(### [^\n]+\n)- [^\n]+", "主標題：備課不是做投影片", "- 目標比例：9:16"
    BODY = "內文區塊：\n[^\n]+\n[^\n]+"

    def test_plan_that_is_not_filled_in_is_blocked(self):
        for name, errors in self.cases((
                ("主標題大括號", self.TITLE, "主標題：{標題}"), ("主標題全形大括號", self.TITLE, "主標題：｛台灣繁體中文｝"),
                ("主標題方括號", self.TITLE, "主標題：[標題]"), ("主標題尖括號", self.TITLE, "主標題：<標題>"),
                ("主標題方頭括號", self.TITLE, "主標題：【標題】"), ("副標題方括號", "副標題：[^\n]+", "副標題：[副標]"),
                ("粗體大括號", self.TITLE, "**主標題**：**{標題}**"), ("英文名稱", self.TITLE, "主標題：{title}"),
                ("有標點的佔位", self.TITLE, "主標題：{標題，十個字內}"), ("主標題空白", self.TITLE, "主標題："),
                ("內文大括號", self.BODY, "內文區塊：{內文}"), ("內文一行大括號", "方法：一頁一主張", "方法：{方法}"),
                ("表格裡的大括號", "方法：一頁一主張", "| 方法 | {方法} |"), ("外語大括號", "外語點綴：無", "外語點綴：{外語}"),
                ("結論大括號", "- 少即是多", "- {一句話}"), ("故事方括號", "- 老師每天[^\n]+", "- [故事]"),
                ("範本原句", "少即是多", "從原文保留的最終結論"), ("改過的範本句", "少即是多", "從原文保留的結論與金句"),
                ("待補", "- 少即是多", "- 待補"), ("引言待補", "- 少即是多", "> 待補"), ("見原文", "- 少即是多", "- 見原文"),
                ("還沒寫", "- 少即是多", "- 還沒寫"), ("撰寫中", "- 少即是多", "- 撰寫中"), ("暫無", "- 少即是多", "- 暫無"),
                ("比例 16:9", self.RATIO, "- 目標比例：16:9"), ("比例 19:16", self.RATIO, "- 比例：19:16"),
                ("比例大括號", self.RATIO, "- 目標比例：{9:16}"), ("比例待定", self.RATIO, "- 目標比例：待定"),
                ("比例寫在別的欄位", self.RATIO, "- 目標比例：4:5\n- 圖文比例：9:16"),
                ("閱讀順序太短", "由上而下：[^\n]+", "由上而下"), ("少一節", "## 視覺裝飾與閱讀順序", "## 其他"),
                ("編號加大括號", "- 少即是多", "1. {步驟一}\n2. {步驟二}"), ("兩層大括號", self.TITLE, "主標題：{{主標題}}"),
                ("大括號有斜線", self.TITLE, "主標題：{主標題/一句話}"), ("大括號有半形逗號", "副標題：[^\n]+", "副標題：{副標題, 15 字內}"),
                ("書名號包大括號", self.TITLE, "主標題：《{書名}》"), ("勾選框加大括號", "- 少即是多", "- [ ] {步驟}"),
                ("英文兩層大括號", self.TITLE, "主標題：{{TITLE}}"), ("只有問號的大括號", self.TITLE, "主標題：{?}"), ("空大括號", self.TITLE, "主標題：{ }"),
                ("箭頭接大括號", "- 少即是多", "- {情境} → {方法}"), ("樣板相加", "少即是多", "{角色} + {任務} 就是提示詞"),
                ("多條只剩一條", "- 少即是多", "- 少即是多\n- {步驟二：動作}"),
                ("比例是像素，9:16 寫在別行", self.RATIO, "- 目標比例：1080x1350\n- 備註：不是 9:16 就重生"), ("比例只寫直式", self.RATIO, "- 目標比例：直式\n- 畫布：9:16"), ("比例沒冒號又寫錯", self.RATIO, "- 目標比例 4:5\n- 備註：不是 9:16 就重生"), ("表格比例寫錯", self.RATIO, "| 目標比例 | 4:5 |\n- 備註：不是 9:16 就重生"),
                ("底線粗體佔位", self.TITLE, "主標題：__{主標題}__"), ("底線斜體佔位", "少即是多", "_{金句}_"),
                ("大括號有等號", self.TITLE, "主標題：{主標題=一句話}"), ("大括號有引號", self.TITLE, "主標題：{主標題，例如 \"少開會\"}"),
                ("夾在兩個金額之間", "少即是多", "$300 的 {商品名稱} 降到 $100"),
                ("驗收沒寫五類", "- 驗收：[^\n]+", "- 驗收：看過就好"))):
            self.assertTrue(errors, name)

    def test_ordinary_text_is_not_mistaken_for_a_blank(self):
        ratio = "目標比例：9:16"
        for name, errors in self.cases((
                ("LaTeX", "少即是多", r"斜率是 $\\frac{1}{2}$，少即是多"), ("句中樣板", "少即是多", "寫成 {name} 就能重用"),
                ("集合單行", "少即是多", "解：{x | x = 2 或 x = 3}"), ("集合有中文", "少即是多", "{x | x 是偶數}"), ("集合有大於", "少即是多", "解集合：{x | x > 2 且 x 為整數}"),
                ("列舉半形逗號", "少即是多", "樣本空間：{正面, 反面}"), ("列舉頓號", "少即是多", "顏色：{紅、黃、藍}"), ("列舉常用名詞", "少即是多", "題型：{選擇, 填充, 計算}；{原因, 結果}；{屬性, 方法}"), ("統計量", "少即是多", "{平均數, 中位數, 標準差}"), ("條件有標字", "少即是多", "{x | x 達到目標}"),
                ("數學獨立式", "少即是多", "$$P(\\{正面\\}) = 0.5$$"), ("比例分行寫", self.RATIO, "- 目標比例：\n  - 直式\n  - 9:16\n- 備註：無"), ("比例在表格", self.RATIO, "| 目標比例 | 9:16 |"), ("只有一個數", "少即是多", "解集合：{3}"), ("不等式", "少即是多", "{x > 3}"),
                ("空字典", "少即是多", "初始值：{}"), ("Python 字典", "少即是多", "{'姓名': '小明'}"), ("下標", "少即是多", "通項 a_{第一項} 與 x^{次方}"), ("數學緊貼", "少即是多", "$a_{項}+b$ 是總和"),
                ("值域單行", "方法：一頁一主張", "值域：{1, 2, 3}"), ("JSON 單行", "方法：一頁一主張", '{"name": "小明", "age": 12}'),
                ("粗體標題", "### 行動方法", "### **行動方法**"), ("編號標題", "### 行動方法", "### 4. 行動方法"), ("中文編號標題", "### 行動方法", "### 四、行動方法："), ("括號編號標題", "## 卡片文字", "## （二） 卡片文字"),
                ("文章在教樣板", "少即是多", "提示詞寫成 `你是{角色}，請{任務}`，換掉大括號就好"),
                ("粗體欄位名", "主標題：備課", "**主標題**：備課"), ("粗體含冒號", "主標題：備課", "**主標題：**備課"),
                ("半形冒號", "主標題：備課", "主標題: 備課"), ("減號沒空格", "- 主標題", "-主標題"),
                ("條列不縮排", "\n  - (情境|方法)", r"\n- \1"), ("內文標題加條列", "內文區塊：\n", "內文區塊：【三個重點】\n"),
                ("標籤行", "## 卡片文字（逐字）\n", "## 卡片文字（逐字）\n\n#備課 #教學\n"), ("方括號開頭", self.TITLE, "主標題：【必看】備課"),
                ("整句方頭括號標題", self.TITLE, "主標題：【三分鐘看懂通膨】"), ("多組方頭括號", "- 少即是多", "- 【停】【看】【聽】"),
                ("多組方括號", "- 少即是多", "- [寄議程] [標負責人]"), ("外語方括號", "外語點綴：無", "外語點綴：[FOMO]"),
                ("LaTeX 裡有中文", "少即是多", r"$\\text{面積} = ab$，少即是多"),
                ("Todo 標題", self.TITLE, "主標題：Todo 清單越長，越做不完"), ("外語 TBD", "外語點綴：無", "外語點綴：TBD、Focus"),
                ("待確認冒號", "- 少即是多", "- 待確認：護照、簽證、保險"), ("圖形", self.TITLE, "主標題：○△□ 好朋友"),
                ("驗收提到禁止", "- 驗收：[^\n]+", "- 驗收：五類內容均可讀到，沒有出現禁止清單裡的文字"),
                ("畫布欄位", self.RATIO, "- 目標比例：9:16\n- 畫布：米白色紙張，文字和插圖約 7:3"),
                ("圖文比例同行", ratio, "目標比例：9:16；圖文比例約 3:7"), ("比例加註", ratio, "目標比例：9:16（不是 16:9）"),
                ("比例沒有冒號", ratio, "目標比例 9:16"), ("比例寫成為", ratio, "目標比例為 9:16"), ("比例在下一行", ratio, "目標比例：\n  - 9:16"),
                ("沒有目標比例欄位", self.RATIO, "- 畫布：1080×1920，9:16 直式"), ("全形比例", ratio, "目標比例：直式 ９：１６"),
                ("CRLF", "\n", "\r\n"), ("BOM 開頭", "^", "\ufeff"))):
            self.assertEqual(errors, [], name)

    def test_what_only_looks_unfinished_is_a_reminder(self):
        good = filled_plan()
        self.assertEqual(PLAN.plan_warnings(good), [])
        for old, new in ((self.TITLE, "主標題：○○○"), (self.TITLE, "主標題：OOO"), (self.TITLE, "主標題：主標題"), (self.TITLE, "主標題：？！"),
                         (self.TITLE, "主標題：台灣繁體中文"), ("- 少即是多", "- 待確認：還缺一句金句"), ("- 少即是多", "- TBD：下週決定"),
                         ("- 少即是多", "- 故事待補"), ("- 少即是多", "- TODO 補步驟"), ("- 少即是多", "- ＴＯＤＯ：之後寫"),
                         ("- 一頁只放一個主張；[^\n]+", "- 第一步：一頁一個主張\n- 第二步：\n- 第三步："), ("一頁一主張", "……"),
                         ("- 一頁只放一個主張；[^\n]+", "| 步驟 | 內容 |\n| --- | --- |\n| 1 | 待補 |"), (self.BODY, "內文區塊：如上"),
                         (self.EVERY_CLASS, r"\1- 原文無此類"), (self.RATIO, "- 目標比例：9:16 或 4:5"),
                         (self.RATIO, "- 目標比例：16:9（不是 9:16）"), (self.TITLE, "主標題：[你的標題]"), (self.TITLE, "主標題：[主標題 15 字內]"), (self.TITLE, "主標題：<一句話主標題>"),
                         ("- 少即是多", "- [步驟一：動作]"), ("- 少即是多", "- [原文的情境或痛點]"), ("- 少即是多", "- 顏色：{紅、黃、藍}"),
                         ("- 少即是多", "- 【原文的最終結論】"), ("- 少即是多", "- {一句話\n  結論}"), (self.RATIO, "- 目標比例：9:16\n- 尺寸：1920x1080"), (self.RATIO, "- 目標比例：9:16\n- 畫面：橫式")):
            plan = re.sub(old, new, good)
            self.assertNotEqual(plan, good, new)
            self.assertEqual(PLAN.check_plan(plan), [], new)
            self.assertTrue(PLAN.plan_warnings(plan), new)
        for old, new in ((self.RATIO, "- 目標比例：9:16，1080×1920，不要橫式"), (self.TITLE, "主標題：【三分鐘看懂通膨】"), (self.RATIO, "- 目標比例：9:16，不可以輸出成 2:3 或 3:4"), (self.RATIO, "- 目標比例：9:16；圖文比例約 3:7"),
                         ("- 一頁只放一個主張；[^\n]+", "- 第一步：\n  - 一頁一個主張\n- 第二步：\n  - 講稿另外寫"),
                         ("- 一頁只放一個主張；[^\n]+", "| 步驟 | 內容 |\n| :-- | :-- |\n| 1 | 一頁一主張 |"), ("外語點綴：無", "外語點綴：♩、♪")):
            self.assertEqual(PLAN.plan_warnings(re.sub(old, new, good)), [], new)

    def test_mostly_empty_classes_get_a_reminder_and_an_honest_pass_line(self):
        good = filled_plan()                                      # one class of five says 原文無此類
        code, lines = self.run_plan(good)
        self.assertEqual(code, 0)
        self.assertFalse(any(line.startswith("WARN") for line in lines), lines)
        self.assertIn("4 類有原文內容、1 類寫「原文無此類」", lines[-1])
        self.assertNotIn("具備五類內容覆蓋", lines[-1])
        full = good.replace("- 原文無此類", "- 越忙越想把每一頁塞滿，學生反而抓不到重點")
        self.assertIn("具備五類內容覆蓋", self.run_plan(full)[1][-1])
        thin = good
        for kept in ("先定學習任務，再決定畫面", "一頁只放一個主張；口說內容放講稿"):
            thin = thin.replace("- " + kept, "- 原文無此類")
        self.assertNotEqual(thin, good)
        self.assertEqual(PLAN.check_plan(thin), [])               # still only a reminder
        code, lines = self.run_plan(thin)
        self.assertEqual(code, 0)
        warned = [line for line in lines if line.startswith("WARN：五類裡有 3 類寫「原文無此類」")]
        self.assertEqual(len(warned), 1, lines)
        self.assertIn("先跟使用者確認", warned[0])
        self.assertIn("2 類有原文內容、3 類寫「原文無此類」", lines[-1])
        two = good.replace("- 先定學習任務，再決定畫面", "- 原文無此類")   # two of five: not more than half
        self.assertFalse(any("五類裡有" in line for line in self.run_plan(two)[1]))

    def run_plan(self, text):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "plan.md"
            path.write_text(text, encoding="utf-8")
            with mock.patch.object(sys, "argv", ["plan", str(path)]), contextlib.redirect_stdout(io.StringIO()) as out:
                return PLAN.main(), out.getvalue().splitlines()

    def test_reminders_do_not_change_the_result(self):
        code, lines = self.run_plan(filled_plan().replace(self.TITLE, "主標題：○○○"))
        self.assertEqual(code, 0)
        self.assertTrue(lines[0].startswith("WARN：") and lines[-1].startswith("PASS"), lines)
        code, lines = self.run_plan(filled_plan().replace(self.TITLE, "主標題：{標題}").replace("少即是多", "故事待補"))
        self.assertEqual(code, 1)
        self.assertTrue(any(line.startswith("WARN：") for line in lines) and not any(line.startswith("PASS") for line in lines))

    def test_every_placeholder_of_the_template_is_known(self):
        for text in re.findall(r"\{([^{}\n]+)\}", plan_template()):
            self.assertEqual(PLAN.slots("{" + text + "}")[0], ["{" + text + "}"])

    def change(self, old, new):
        plan = filled_plan()
        self.assertIn(old, plan)
        return plan.replace(old, new)

    def test_backticks_do_not_turn_a_blank_into_content(self):
        for old, new in ((self.TITLE, "主標題：`{主標題}`"), (self.TITLE, "主標題：`{角色}`"), ("少即是多", "`{金句}`"),
                         ("少即是多", "```\n{金句}\n```"), ("少即是多", "按 ` 鍵 {說明} 再按 ` 鍵")):
            with self.subTest(new=new):
                self.assertTrue(PLAN.check_plan(self.change(old, new)))
        self.assertTrue(PLAN.check_plan("```markdown\n" + self.change(self.TITLE, "主標題：{主標題}") + "```\n"))
        for new in ("提示詞開頭寫「你是 `{角色}`」，少即是多", "少即是多\n- `{角色}`：AI 扮演誰", "少即是多\n```text\n你是{角色}，請幫我{任務}\n```",
                    "少即是多\n~~~\n你是{角色}\n~~~", "少即是多，把 `{標題：副標}` 換掉"):
            with self.subTest(new=new):
                self.assertEqual(self.run_plan(self.change("少即是多", new))[0], 0)
        code, lines = self.run_plan(self.change("少即是多", "少即是多\n- `{步驟二}`"))
        self.assertTrue(code == 0 and lines[0].startswith("WARN："), lines)

    def test_a_fence_does_not_hide_an_unfilled_plan(self):
        for old, new in (("- 少即是多", "```\n1. {步驟一}\n2. {步驟二}\n```"), ("- 少即是多", "```\n核心金句：{金句}\n```"), (self.TITLE, "主標題：`{主標題}`（15 字內）"),
                         (self.TITLE, "主標題：《`{主標題}`》")):
            with self.subTest(new=new):
                self.assertTrue(PLAN.check_plan(self.change(old, new)))
        numbered = re.sub(r"(?m)^(#{2,3}) ", r"\1 1. ", self.change("少即是多", "會議只分兩種：{第一種} 和 {第二種}"))
        self.assertTrue(PLAN.check_plan(f"```markdown\n{numbered}```\n"))
        for new in ("少即是多\n- 標題公式：`{數字}個方法，讓你{好處}`", "少即是多，樣板如下：\n```text\n# 角色\n你是{角色}\n# 任務\n請幫我{任務}\n```"):
            with self.subTest(new=new):
                code, lines = self.run_plan(self.change("少即是多", new))
                self.assertEqual((code, len(lines)), (0, 2 if "```" in new else 1), lines)   # one reminder for the fence
        code, lines = self.run_plan(self.change(self.TITLE, "主標題：`{數字}個方法，讓你{好處}`"))
        self.assertTrue(code == 0 and lines[0].startswith("WARN："), lines)

    def test_numbered_headings_and_what_only_gets_a_reminder(self):
        for number in ("1.1 ", "1-1 ", "1：", "第一類：", "📌 ", "（一）", "①", "❶", "1️⃣ ", "01. ", "第 1 部分 ", "Step 1：", "A. ", "1｜"):
            with self.subTest(number=number):
                self.assertEqual(PLAN.check_plan(self.change("### 故事或問題情境", f"### {number}故事或問題情境")), [])
        for old, new, warned in (
                ("少即是多", "**【原文的最終結論】**", True), ("少即是多", "【核心框架或判斷法】", True), ("少即是多", "【依五類整理的正文】。", True),
                (self.RATIO, "- 目標比例：9:16（1080px × 1350px）", True), (self.RATIO, "- 目標比例：9:16（寬 1080、高 1350）", True),
                (self.RATIO, "- 目標比例：9:16，橫的", True), (self.TITLE, "主標題：【請假不用怕】", False), (self.TITLE, "主標題：【原文書怎麼讀】", False),
                (self.RATIO, "- 目標比例：9:16（寬 1080、高 1920）\n- 圖示：每個 120x120\n- 三個步驟橫向排成一列", False)):
            with self.subTest(new=new):
                code, lines = self.run_plan(self.change(old, new))
                self.assertEqual((code, lines[0].startswith("WARN：")), (0, warned), lines)

    def test_plan_that_is_not_utf8_fails_without_crash(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "plan.md"
            path.write_bytes("計畫".encode("big5"))
            with mock.patch.object(sys, "argv", ["plan", str(path)]), contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(PLAN.main(), 1)
            self.assertIn("UTF-8", out.getvalue())


VPK = SKILL.parent / "visual-prompt-kit"
TEMPLATES = {   # each approval type's log template in visual-prompt-kit/assets
    "concept-card": "concept-card-approval-log-template.md",
    "landing-page": "landing-page-approval-log-template.md",
    "high-density-knowledge-card": "high-density-knowledge-card-approval-log-template.md",
    "infographic": "infographic-approval-log-template.md",
    "cover": "cover-approval-log-template.md",
    "carousel": "carousel-approval-log-template.md",
}


class ApprovalGateTests(unittest.TestCase):
    """--approval runs every pre-generation check of the placement before any engine."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        own_scratch(self)
        self.dir = self.dir.resolve()   # macOS: /var is a link, and the gate passes absolute, resolved paths
        self.task = self.dir / "task"
        (self.task / "briefs").mkdir(parents=True)
        self.calls = []

    def fake_engine(self, engine, prompt, shape, refs, work, effort, model=""):
        self.calls.append(engine)
        target = work / "image.png"
        target.write_bytes(png_bytes(32, 18))
        return target

    def run_main(self, extra, validator_dir=None, out=None):
        out = out or self.dir / "card.png"
        with contextlib.ExitStack() as stack:
            stack.enter_context(mock.patch.object(CODEX, "run_engine", self.fake_engine))
            if validator_dir is not None:
                stack.enter_context(mock.patch.object(CODEX, "VALIDATOR_DIR", validator_dir))
                stack.enter_context(mock.patch.object(CODEX, "LOCAL_DIR", validator_dir))
            stdout = stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
            code = CODEX.main(["--prompt", "A card", "--out", str(out), *extra])
        return code, stdout.getvalue(), out

    def fake_validators(self, body, **special):
        """Every validator the gate can run, as one fake body (special: script name -> its own body)."""
        folder = self.dir / "validators"
        folder.mkdir(exist_ok=True)
        names = list(CODEX.APPROVAL_VALIDATORS.values()) + [v[2] for v in CODEX.APPROVAL_INPUTS.values()]
        for script in names:
            (folder / script).write_text(special.get(script, body), encoding="utf-8")
        return folder

    def touch_inputs(self, kind):
        for key in CODEX.TYPE_INPUTS[kind]:
            path = self.task / CODEX.APPROVAL_INPUTS[key][0]
            path.write_text("x", encoding="utf-8")
        log = self.task / "briefs" / "log.md"
        log.write_text("x", encoding="utf-8")
        return log

    def test_without_approval_nothing_changes(self):
        with mock.patch.object(CODEX, "approval_gate", side_effect=AssertionError("gate ran")):
            code, text, out = self.run_main([])
        self.assertEqual(code, 0)
        self.assertEqual(self.calls, ["codex"])
        self.assertTrue(out.exists())

    def test_pass_runs_engine_and_records_type(self):
        folder = self.fake_validators("def main(argv):\n    return 0\n",
                                      **{"validate_cover_approvals.py":
                                         "def main(argv):\n    assert argv[1] == '--during-generation'\n    return 0\n"})
        log = self.touch_inputs("cover")
        code, text, out = self.run_main(["--approval", f"cover:{log}", "--record"], folder)
        self.assertEqual(code, 0, text)
        self.assertEqual(self.calls, ["codex"])
        data = json.loads((self.dir / "card.png.ai.json").read_text(encoding="utf-8"))
        self.assertEqual(data["options"]["approval"],
                         {"type": "cover", "log": "task/briefs/log.md", "sha256": hashlib.sha256(b"x").hexdigest()})

    def test_each_type_runs_its_extra_checks(self):
        seen = self.dir / "seen.txt"
        body = ("import sys\ndef main():\n    with open(%r, 'a') as fh:\n        fh.write(' '.join(sys.argv) + '\\n')\n"
                "    return 0\n" % str(seen))
        folder = self.fake_validators(body)
        library = self.dir / "styles.yaml"
        for kind, inputs in CODEX.TYPE_INPUTS.items():
            with self.subTest(kind=kind):
                seen.write_text("", encoding="utf-8")
                log = self.touch_inputs(kind)
                code, text, _ = self.run_main(["--approval", f"{kind}:{log}", "--style-library", str(library)], folder)
                self.assertEqual(code, 0, text)
                lines = seen.read_text(encoding="utf-8").splitlines()
                self.assertEqual(len(lines), 1 + len(inputs))
                self.assertIn(CODEX.APPROVAL_VALIDATORS[kind], lines[0])
                self.assertIn("--during-generation", lines[0])
                dna = next(line for line in lines if "validate_visual_dna.py" in line)
                self.assertIn(str(self.task / "visual-dna.yaml"), dna)
                self.assertIn(f"--library {library}", dna)
                self.assertEqual("--placement concept-card" in dna, kind == "concept-card")
                for key in inputs:
                    self.assertTrue(any(CODEX.APPROVAL_INPUTS[key][2] in line
                                        and str(self.task / CODEX.APPROVAL_INPUTS[key][0]) in line for line in lines))
        self.assertNotIn("validate_visual_dna.py", " ".join(CODEX.sys.argv))   # sys.argv is restored

    def test_missing_input_blocks_and_override_finds_it(self):
        folder = self.fake_validators("def main(argv):\n    return 0\n")
        log = self.touch_inputs("high-density-knowledge-card")
        (self.task / "briefs" / "knowledge-card-content.md").unlink()
        code, text, _ = self.run_main(["--approval", f"high-density-knowledge-card:{log}"], folder)
        self.assertEqual(code, CODEX.BLOCKED)
        self.assertIn("plan", text)
        self.assertEqual(self.calls, [])
        elsewhere = self.dir / "my-plan.md"
        elsewhere.write_text("x", encoding="utf-8")
        code, text, _ = self.run_main(["--approval", f"high-density-knowledge-card:{log}",
                                       "--approval-input", f"plan={elsewhere}"], folder)
        self.assertEqual(code, 0, text)
        self.assertEqual(self.calls, ["codex"])

    def test_one_failing_extra_check_blocks(self):
        for script in ("validate_visual_dna.py", "validate_concept_card_proposals.py"):
            folder = self.fake_validators("def main(argv):\n    return 0\n",
                                          **{script: "def main():\n    print('EXTRA FAIL')\n    return 1\n"})
            log = self.touch_inputs("concept-card")
            code, text, out = self.run_main(["--approval", f"concept-card:{log}"], folder)
            self.assertEqual(code, CODEX.BLOCKED, script)
            self.assertIn("EXTRA FAIL", text)
        self.assertEqual(self.calls, [])

    def test_fail_blocks_every_engine(self):
        folder = self.fake_validators("def main(argv):\n    print('NOT YET')\n    return 1\n")
        log = self.touch_inputs("concept-card")
        code, text, out = self.run_main(["--approval", f"concept-card:{log}", "--engines", "codex,gemini"], folder)
        self.assertEqual(code, CODEX.BLOCKED)
        self.assertEqual(self.calls, [])
        self.assertFalse(out.exists())
        self.assertIn("NOT YET", text)

    def test_dry_run_goes_through_the_gate_but_never_draws(self):
        log = self.touch_inputs("cover")
        passing = self.fake_validators("def main(argv):\n    return 0\n")
        code, text, out = self.run_main(["--approval", f"cover:{log}", "--dry-run"], passing)
        self.assertEqual(code, 0, text)
        self.assertEqual(self.calls, [])
        self.assertFalse(out.exists())
        self.assertIn("核准閘門：已通過 cover", text)
        failing = self.fake_validators("def main(argv):\n    print('FAIL')\n    return 1\n")
        code, text, out = self.run_main(["--approval", f"cover:{log}", "--dry-run"], failing)
        self.assertEqual(code, CODEX.BLOCKED, text)
        self.assertEqual(self.calls, [])
        self.assertNotIn("DRY-RUN", text)

    def test_broken_or_missing_validator_fails_closed(self):
        log = self.touch_inputs("infographic")
        for body in ("raise RuntimeError('boom')\n", "def main(argv):\n    raise SystemExit(2)\n",
                     "def main(argv):\n    return None\n", "import no_such_module_xyz\n"):
            folder = self.fake_validators(body)
            code, _, _ = self.run_main(["--approval", f"infographic:{log}"], folder)
            self.assertEqual(code, CODEX.BLOCKED, body)
        code, text, _ = self.run_main(["--approval", f"infographic:{log}"], self.dir / "no-such-skill")
        self.assertEqual(code, CODEX.BLOCKED)
        self.assertIn("找不到驗證器", text)
        self.assertEqual(self.calls, [])

    def test_only_the_int_zero_passes(self):
        script = self.dir / "v.py"
        for body, expected in (("def main(argv):\n    return 0\n", True),
                               ("def main(argv):\n    return False\n", False),
                               ("def main(argv):\n    return None\n", False),
                               ("def main(argv):\n    return '0'\n", False),
                               ("def main(argv):\n    raise SystemExit(0)\n", True),
                               ("def main(argv):\n    raise SystemExit(False)\n", False),
                               ("def main(argv):\n    raise SystemExit(None)\n", False),
                               ("def main(argv):\n    raise SystemExit(1)\n", False)):
            script.write_text(body, encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertIs(CODEX.run_validator(script, []), expected, body)

    def test_validator_imports_its_sibling_and_leaves_no_trace(self):
        before_path, names = sys.path[:], []
        for folder_name, answer in (("one", 0), ("two", 1)):   # same module name, different folders
            folder = self.dir / folder_name
            folder.mkdir()
            (folder / "gate_helper_mod.py").write_text(f"ANSWER = {answer}\n", encoding="utf-8")
            (folder / "v.py").write_text("import sys\nsys.path.insert(0, 'junk-entry')\n"
                                         "from gate_helper_mod import ANSWER\ndef main(argv):\n    return ANSWER\n",
                                         encoding="utf-8")
            names.append(folder / "v.py")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertTrue(CODEX.run_validator(names[0], []))
            self.assertFalse(CODEX.run_validator(names[1], []))   # not the cached module from folder one
        self.assertNotIn("需要", out.getvalue())
        self.assertNotIn("gate_helper_mod", sys.modules)
        self.assertEqual(sys.path, before_path)

    def test_approval_belongs_to_the_task_and_placement_of_the_picture(self):
        folder = self.fake_validators("def main(argv):\n    return 0\n")
        tasks = {}
        for name, logs in (("a", ["cover-approval-log.md"]), ("b", ["concept-card-approval-log.md"]), ("c", [])):
            task = tasks[name] = self.dir / name
            (task / "briefs").mkdir(parents=True)
            for path in ("visual-dna.yaml", "briefs/concept-card-proposals.md", *(f"briefs/{log}" for log in logs)):
                (task / path).write_text("x", encoding="utf-8")
        loose = tasks["b"] / "briefs" / "cover.md"   # confirmed for another placement, copied into the task
        loose.write_text("x", encoding="utf-8")
        cover, concept = tasks["a"] / "briefs/cover-approval-log.md", tasks["b"] / "briefs/concept-card-approval-log.md"
        for owner, spec, expected in (("a", f"cover:{cover}", 0), ("b", f"concept-card:{concept}", 0),
                                      ("b", f"cover:{cover}", 4), ("a", f"concept-card:{concept}", 4),
                                      ("b", f"concept-card:{cover}", 4), ("b", f"cover:{loose}", 4), ("c", f"cover:{cover}", 4)):
            with self.subTest(task=owner, approval=spec):
                self.calls.clear()
                out = tasks[owner] / "assets" / "images" / "card.png"
                code, text, _ = self.run_main(["--approval", spec], folder, out)
                self.assertEqual(code, expected, text)
                self.assertEqual(self.calls, ["codex"] if expected == 0 else [])

    def test_knowledge_card_is_always_portrait(self):
        folder = self.fake_validators("def main(argv):\n    return 0\n")
        spec = f"high-density-knowledge-card:{self.touch_inputs('high-density-knowledge-card')}"
        for extra in (["--shape", "landscape"], ["--shape", "square"], ["--size", "1920x1080"], ["--size", "1080x1350"],
                      ["--shape", "portrait", "--size", "1080x1700"]):
            code, text, _ = self.run_main(["--approval", spec, *extra], folder)
            self.assertEqual(code, 2, text)
            self.assertIn("9:16", text)
        self.assertEqual(self.calls, [])
        for extra in ([], ["--shape", "portrait"]):
            self.assertEqual(self.run_main(["--approval", spec, *extra], folder)[0], 0)
        self.calls.clear()
        self.assertEqual(self.run_main(["--approval", spec.replace(":", " :", 1), "--shape", "landscape"], folder)[0], 2)   # a space before the colon
        self.assertEqual(self.calls, [])

    @unittest.skipUnless(VPK.is_dir(), "visual-prompt-kit is not installed next to image-generator")
    def test_plan_reminders_reach_the_caller_through_the_gate(self):
        try:
            import yaml  # noqa: F401
        except ImportError:
            self.skipTest("PyYAML not installed")
        kind = "high-density-knowledge-card"
        self.write_real_inputs(kind)
        plan = self.task / "briefs" / "knowledge-card-content.md"
        plan.write_text(plan.read_text(encoding="utf-8").replace("少即是多", "TODO 補一句金句"), encoding="utf-8")
        code, text, _ = self.run_main(["--approval", f"{kind}:{self.write_log(kind)}"])
        self.assertEqual(code, 0, text)
        self.assertIn("WARN：這一行可能還沒寫完：- TODO 補一句金句", text)

    @unittest.skipUnless(VPK.is_dir(), "visual-prompt-kit is not installed next to image-generator")
    def test_an_option_in_place_of_the_log_does_not_open_the_gate(self):
        # argparse answers -h with the help text and exit code 0
        here = os.getcwd()
        self.addCleanup(os.chdir, here)
        os.chdir(self.dir)
        for kind in CODEX.APPROVAL_VALIDATORS:
            for log in ("-h", "--help"):
                code, text, _ = self.run_main(["--approval", f"{kind}:{log}"])
                self.assertEqual(code, CODEX.BLOCKED, text)
                self.assertIn("找不到確認紀錄", text)
        self.assertEqual(self.calls, [])
        Path("-h").write_text("x", encoding="utf-8")   # even as a real file name it must reach the validator as a path
        code, text, _ = self.run_main(["--approval", "cover:-h", "--approval-input", "visual-dna=-h"])
        self.assertEqual(code, CODEX.BLOCKED, text)
        self.assertNotIn("usage:", text)

    def test_bad_arguments(self):
        for extra in (["--approval", "concept-card"], ["--approval", "poster:log.md"], ["--approval", "cover:"],
                      ["--approval", ":log.md"], ["--approval", "cover:log.md", "--approval-input", "plan=x.md"],
                      ["--approval", "cover:log.md", "--approval-input", "visual-dna"],
                      ["--approval-input", "visual-dna=x.yaml"], ["--style-library", "styles.yaml"]):
            code, _, _ = self.run_main(extra)
            self.assertEqual(code, 2, extra)
        self.assertEqual(self.calls, [])

    def test_windows_path_keeps_its_drive_colon(self):
        self.assertEqual(CODEX.parse_approval(r"cover:C:\work\log.md"), ("cover", Path(r"C:\work\log.md")))

    def test_task_folder(self):
        self.assertEqual(CODEX.task_folder(self.task / "briefs" / "log.md"), self.task.resolve())
        self.assertEqual(CODEX.task_folder(self.dir / "log.md"), self.dir.resolve())

    def write_log(self, kind, status="confirmed", final="not-started"):
        text = (VPK / "assets" / TEMPLATES[kind]).read_text(encoding="utf-8")
        text = text.replace("：pending", f"：{status}").replace("正式生圖：not-started", f"正式生圖：{final}")
        log = self.task / "briefs" / f"{kind}-approval-log.md"
        log.write_text(text, encoding="utf-8")
        return log

    def write_real_inputs(self, kind):
        import yaml
        dna = {"topic": "t", "slug": "t", "created": "2026-11-29", "style": {"source": "builtin"},
               "language": {"primary": "zh-TW", "accent": "none", "forbidden": ["en", "ja"]},
               "palette": {"main": "#222222"}, "typography": {"title": "sans"}, "person": {"mode": "none"},
               "composition": {"aspect_ratio": "16:9", "blocks_max": 1, "ashirai_max": 0, "decoration_max": 1},
               "forbidden": ["watermark"]}
        if kind == "concept-card":
            dna["style"]["resolved_design"] = {
                "placement": "concept-card", "source_record_usage": "n/a", "active_reference_prompt": "hand drawn",
                "precedence": ["concept-card-hard-constraints", "user-confirmed-design-anchor",
                               "library-compatible-traits", "generic-visual-rules"],
                "retained_traits": ["thin ink lines"], "excluded_traits": []}
        (self.task / "visual-dna.yaml").write_text(yaml.safe_dump(dna, allow_unicode=True), encoding="utf-8")
        if kind == "concept-card":
            sections = "\n".join(["### 0. 設計定位", "### 1. 圖中文字腳本", "### 2. 視覺隱喻與語意",
                                  "### 3. 已合併的 Visual DNA", "### 4. 比例適配", "### 5. 修改風險"])
            fields = "\n".join(f"- {f}：內容" for f in (
                "核心命題", "閱讀任務", "原文依據", "主標題", "副標題", "必要標籤", "主要物體", "動作／變化", "遮字語意",
                "色彩、線條、字體與留白", "構圖策略", "適合比例", "可能誤解", "若要修改文字，會影響"))
            text = "\n\n".join(f"## 方案 {x}｜方案\n\n{sections}\n\n{fields}" for x in "ABC")
            (self.task / "briefs" / "concept-card-proposals.md").write_text(text, encoding="utf-8")
        if kind == "high-density-knowledge-card":
            (self.task / "briefs" / "knowledge-card-content.md").write_text(filled_plan(), encoding="utf-8")
        if kind == "infographic":
            spec = {"schema": "infographic-v1", "canvas": {"width": 1200, "height": 900}, "mode": "plate",
                    "alt_text": "A two, B three", "style_ref": "visual-dna.yaml",
                    "palette": {"text": "1F1F1F", "background": "FFFFFF"},
                    "sources": [{"id": "source", "title": "test input", "locator": "test.csv rows 1-2"}],
                    "datasets": [{"id": "data", "source_id": "source", "unit": "items",
                                  "values": [{"label": "A", "value": 2}, {"label": "B", "value": 3}]}],
                    "sections": [{"id": "comparison", "relation": "data", "layout": "bar", "text": "Comparison",
                                  "dataset_id": "data", "zone": {"x": 20, "y": 20, "width": 1000, "height": 800}}]}
            (self.task / "infographic.yaml").write_text(yaml.safe_dump(spec, allow_unicode=True), encoding="utf-8")

    @unittest.skipUnless(VPK.is_dir(), "visual-prompt-kit is not installed next to image-generator")
    def test_real_validators_for_every_type(self):
        try:
            import yaml  # noqa: F401
        except ImportError:
            self.skipTest("PyYAML not installed")
        self.assertEqual(set(TEMPLATES), set(CODEX.APPROVAL_VALIDATORS))
        for kind in TEMPLATES:
            with self.subTest(kind=kind):
                for path in [self.task / "visual-dna.yaml", self.task / "infographic.yaml",
                             *(self.task / "briefs").iterdir()]:
                    if path.exists():
                        path.unlink()
                self.calls.clear()
                ok = self.write_log(kind)
                self.assertEqual(self.run_main(["--approval", f"{kind}:{ok}"])[0], CODEX.BLOCKED)   # no inputs yet
                self.write_real_inputs(kind)
                pending = self.write_log(kind, status="pending")
                self.assertEqual(self.run_main(["--approval", f"{kind}:{pending}"])[0], CODEX.BLOCKED)
                self.assertEqual(self.calls, [])
                for final in ("not-started", "in-progress"):
                    ok = self.write_log(kind, final=final)
                    code, text, _ = self.run_main(["--approval", f"{kind}:{ok}"])
                    self.assertEqual(code, 0, text)
                self.assertEqual(self.calls, ["codex", "codex"])
                done = self.write_log(kind, final="done")
                self.assertEqual(self.run_main(["--approval", f"{kind}:{done}"])[0], CODEX.BLOCKED)
                ok = self.write_log(kind)
                (self.task / "visual-dna.yaml").write_text("style: [broken", encoding="utf-8")
                self.assertEqual(self.run_main(["--approval", f"{kind}:{ok}"])[0], CODEX.BLOCKED)
                self.assertEqual(self.calls, ["codex", "codex"])

    def test_a_stopped_engine_leaves_no_open_prompt_pipe(self):
        process = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"], stdin=subprocess.PIPE, start_new_session=os.name != "nt")
        process.stdin.write(b"half a prompt")           # still in the buffer when the engine is stopped
        CODEX.stop_group(process)
        self.assertIsNotNone(process.returncode)
        self.assertTrue(process.stdin.closed)

    @unittest.skipUnless(VPK.is_dir(), "visual-prompt-kit is not installed next to image-generator")
    def test_infographic_changed_after_confirmation_blocks_wherever_the_spec_is(self):
        try:
            import yaml  # noqa: F401
        except ImportError:
            self.skipTest("PyYAML not installed")
        self.write_real_inputs("infographic")
        spec = self.task / "infographic.yaml"
        checked = subprocess.run([sys.executable, str(CODEX.VALIDATOR_DIR / "validate_infographic.py"), str(spec)],
                                 stdin=subprocess.DEVNULL, capture_output=True, text=True).stdout
        code = re.search(r'"content_fingerprint": "(\w+)"', checked).group(1)
        log = self.write_log("infographic")
        log.write_text(log.read_text(encoding="utf-8").replace("- 內容指紋：", f"- 內容指紋：{code}"), encoding="utf-8")
        self.assertIn(code, log.read_text(encoding="utf-8"))
        elsewhere = self.dir / "spec v2.yaml"
        (self.dir / "visual-dna.yaml").write_text((self.task / "visual-dna.yaml").read_text(encoding="utf-8"), encoding="utf-8")
        elsewhere.write_text(spec.read_text(encoding="utf-8"), encoding="utf-8")
        spec.unlink()
        approval = ["--approval", f"infographic:{log}", "--approval-input", f"spec={elsewhere}"]
        code, text, _ = self.run_main(approval)
        self.assertEqual(code, 0, text)
        elsewhere.write_text(elsewhere.read_text(encoding="utf-8").replace("value: 3", "value: 8"), encoding="utf-8")
        self.assertEqual(self.run_main(approval)[0], CODEX.BLOCKED)
        self.assertEqual(self.calls, ["codex"])


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_IMAGE_GENERATOR_TESTS_TEST_SCRIPTS_PY_77D9A7B274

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
  printf '%s\n' "image-generator：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "image-generator：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "image-generator：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "image-generator：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/image-generator/SKILL.md" && echo "image-generator installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
