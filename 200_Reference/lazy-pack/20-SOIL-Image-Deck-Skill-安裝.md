# 20-SOIL-Image-Deck-Skill-安裝

> 版本：2026-07-20 三 Agent 共用 v2 版
> 用途：建立 SOIL 風格 image-first 簡報，每頁以 AI 生成全頁圖像為核心，再打包成 .pptx，支援 baked 與 plate 模式。
> 成品：下載者可直接使用本文文末「內建 Skill 完整安裝內容」建立 `{{SYNC_ROOT}}/skills/soil-image-deck/`，不需要取得原作者本機資料夾。

## 來源與歷史紀錄

- 初次同步日期：2026-05-25。
- v2 更新日期：2026-07-13。
- 原始來源包：使用者提供的 SOIL Deck skills package；本版已整理為 `soil-image-deck`。
- v2 來源：`mathruffian-dot/soil-image-deck`，讀取 commit `a4da933 feat: add shared SOIL deck core`。
- 2026-07-13 補入 `yaml-image-deck` 路由：通用 YAML 圖片式簡報改用 LazyPack Item 38；需要 SOIL 六引擎才使用本 skill。
- 三 Agent 共用全域 skill：`{{SYNC_ROOT}}/skills/soil-image-deck/SKILL.md`。
- Obsidian 全域索引已記錄用途：SOIL 全圖像 PPTX；以 Codex 影像生成建立每頁全版圖，再用打包腳本輸出 baked 或可疊 editable text 的 plate 模式。

## 這版和來源工具文件的差異

| 項目 | 三 Agent 共用版調整 |
|---|---|
| 1 | 將 Windows-only 範例改為跨平台 `python` / `python3` 指令，避免限定單一終端環境。 |
| 2 | v2 改為完整 SOIL image deck package，包含 `assets/soil-spec-template.yaml`、`references/soil-deck-core.md`、YAML profile、prompt contract、layout recipes、validation 與 subagent batching 指引。 |
| 3 | 新增 `scripts/validate_spec.py` 與 `scripts/verify_images.py`，並更新 `scripts/pack_pptx.py`：baked 模式先裁切 16:9；plate 模式要求繁中粗圓字型，不再默默退回尖角預設字型。 |
| 4 | 正式安裝路徑統一為 `{{SYNC_ROOT}}/skills/soil-image-deck/`。 |
| 5 | 補入分流規則：`yaml-image-deck` 處理非 SOIL 的 NotebookLM-style / YAML-controlled image deck，本 skill 專注 SOIL 教學圖片式 PPTX。 |

## 安裝方式

1. 打開本文文末「內建 Skill 完整安裝內容」。
2. 把整段安裝腳本複製到自己的環境執行。
3. 執行前先把 `{{CODEX_HOME}}` 替換成自己的 Codex 設定資料夾，例如 `{{HOME}}/.codex`。
4. 若要使用內建 Python helpers，安裝依賴：

```bash
python3 -m pip install -r "{{SYNC_ROOT}}/skills/soil-image-deck/requirements.txt"
```

裝過 Item 34 共用工具包的電腦，改用 `python-tools-python -m pip install -r "{{SYNC_ROOT}}/skills/soil-image-deck/requirements.txt"`，之後的腳本也用 `python-tools-python` 執行；Windows 用 `py -3`。

依賴包含 `PyYAML`、`Pillow` 與 `python-pptx`，供 `validate_spec.py`、`verify_images.py` 與 `pack_pptx.py` 使用。

從規格檢查、逐張核對到打包，都用一行 `scripts/make_deck.py --spec <規格>` 依序跑，哪一關沒過就停在那裡。AI 圖紀錄由 Item 22 `image-generator` 的程式檢查，要一起裝。

5. 安裝後依 Item 16 確認三 Agent 原生入口，分別重載 skill 清單。

## 驗證

```bash
test -f "{{SYNC_ROOT}}/skills/soil-image-deck/SKILL.md" && echo "soil-image-deck SKILL.md ok"
test -f "{{SYNC_ROOT}}/skills/soil-image-deck/assets/soil-spec-template.yaml" && echo "soil spec template ok"
test -d "{{SYNC_ROOT}}/skills/soil-image-deck/references" && echo "references ok"
test -d "{{SYNC_ROOT}}/skills/soil-image-deck/scripts" && echo "scripts ok"
python3 -m pip install -r "{{SYNC_ROOT}}/skills/soil-image-deck/requirements.txt"
python3 "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/validate_spec.py" --spec "{{SYNC_ROOT}}/skills/soil-image-deck/assets/soil-spec-template.yaml"
```

合理結果是每一行都顯示 `ok`。

## 使用方式

安裝後可用下列語句觸發：

- 「使用 soil-image-deck 幫我做簡報」
- 「用 SOIL 架構做一份教學簡報」
- 「幫我把這份教材轉成 SOIL 風格 slides」
- 「幫我檢查這份 SOIL deck 的教學流與認知負荷」

觸發語意包含：pure image deck, all-image slides, AI-generated poster-like slides, visual-impact teaching slides, livestream opening slides, social sharing slides, 不需要後續文字編輯的簡報。

## 預設工作流程

1. 讀取使用者提供的主題、素材、教學目標、受眾與輸出格式。
2. 先完成 SOIL 六引擎：概念定位、脈絡定位、頁面架構、認知編修、風格建構、生產驗證。
3. 先做 renderer-neutral SOIL Core，保留 `learning_task`、`semantic_structure`、`layout.id`、`visible_text` 與 `speaker_only`，YAML 最後才出場。
4. 建立或更新 `spec.yaml`，先跑 `validate_spec.py`，再生成黃金樣張並鎖定風格。
5. 若需要 bitmap 視覺，使用當前 Agent 的原生生圖能力；若缺少，改走已核准 API／CLI／手動流程，不用本機假圖替代。
6. 以 `verify_images.py` 檢查圖片存在與 16:9 比例，打包後再檢查 PPTX 可開啟、文字可讀、版面不溢出、引用資源可攜。

## 踩坑紀錄

### 1. 不要把來源工具專用路徑帶進正式安裝

正式版使用三 Agent 共用主版本 `{{SYNC_ROOT}}/skills/soil-image-deck/`。來源工具專用命令改寫為共用工作流與三個 adapter，不複製來源作者的本機路徑。

### 2. AI 圖像規則不能用本機假圖替代

這三組 SOIL skills 的品質前提是視覺素材由當前 Agent 可用的高品質影像生成路線產生。只有精準幾何、數學圖或明確 prototype 需求可使用 deterministic SVG／Python 圖形。

### 3. 可攜式 package 要包含 assets / references / scripts / agents

只複製 `SKILL.md` 不夠。本文內嵌完整 v2 package，包含來源 package 中必要的 `assets/`、`references/`、`scripts/` 與 `agents/openai.yaml`。

### 4. YAML 不是第一步

v2 的重點是先完成概念、脈絡、頁面架構與認知編修，再把決策寫進 YAML。不要一開始就把任務變成填表，否則簡報會格式正確但教學意圖不清楚。

### 5. Plate 模式必須守住繁中粗圓字體

新版 `pack_pptx.py` 會尋找 `jf open 粉圓 2.1`、`GenSenRounded TW` 或 `GenJyuuGothic` 等繁中粗圓字型。找不到時會停止，避免輸出尖角、機械感或不符合樣張風格的文字。

## 最終檢查清單

- [ ] `{{SYNC_ROOT}}/skills/soil-image-deck/SKILL.md` 存在。
- [ ] assets / references / scripts / agents 依本 skill package 實際內容存在。
- [ ] `validate_spec.py` 可通過內建 `assets/soil-spec-template.yaml`。
- [ ] package 共用核心沒有來源工具專屬路徑或單一 Agent frontmatter；差異均有 adapter 註記。
- [ ] Codex、Claude、AntiGravity 重載後，都可用 `soil-image-deck` 或 SOIL 簡報相關語句觸發。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`soil-image-deck`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- soil-image-deck ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "soil-image-deck：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "soil-image-deck：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/soil-image-deck"
lazypack_backup=""
lazypack_shipped='LICENSE
NOTICE.md
SKILL.md
agents/openai.yaml
assets/soil-spec-template.yaml
references/gates-and-redo.md
references/layout-recipes.md
references/plate-overlay.md
references/prompting.md
references/soil-deck-core.md
references/soil-engines.md
references/subagent-batching.md
references/validation.md
references/yaml-profile.md
requirements.txt
scripts/image_deck_checks.py
scripts/make_deck.py
scripts/pack_pptx.py
scripts/picture_words.py
scripts/render_check.py
scripts/scratch.py
scripts/spec_yaml.py
scripts/validate_spec.py
scripts/verify_images.py
scripts/whole_picture.py
tests/test_fix7.py
tests/test_image_deck_checks.py
tests/test_scripts.py
tests/test_spacing_core.py'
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
    printf '%s\n' "soil-image-deck：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/soil-image-deck.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "soil-image-deck：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/soil-image-deck.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "soil-image-deck：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "soil-image-deck：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "soil-image-deck：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/soil-image-deck"
# soil-image-deck/LICENSE
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/LICENSE")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/LICENSE" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_LICENSE_C693279643'
MIT License

Copyright (c) 2026 三師爸 Sense Bar

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

AGENT_LAZYPACK_SOIL_IMAGE_DECK_LICENSE_C693279643

# soil-image-deck/NOTICE.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/NOTICE.md")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/NOTICE.md" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_NOTICE_MD_53337BF7EA'
# 第三方來源說明

## 改寫來源

本技能的工作流程與部分腳本改寫自 [mathruffian-dot/soil-image-deck](https://github.com/mathruffian-dot/soil-image-deck)
（Copyright (c) 2026 三師爸 Sense Bar，MIT License）。上游授權全文見同資料夾的 `LICENSE`。

## 本機和上游的差別

- `SKILL.md` 與 `references/plate-overlay.md` 以繁體中文重寫：生圖改走 `image-generator`（三個 Agent 各自的路線），
  黃金樣張要當參考圖送進引擎、中途換引擎先問、收費課程不用只能非商業使用的引擎、每張 AI 圖寫紀錄，
  三個 Agent 都用本機 `pack_pptx.py` 打包並用 `render_check.py` 轉圖複查。
- `scripts/pack_pptx.py`、`scripts/validate_spec.py` 已有本機改動，檔頭逐項列出；`scripts/verify_images.py` 只剩入口，檢查在
  `scripts/image_deck_checks.py`。上游更新時逐段合併，不直接覆蓋。
- `scripts/render_check.py`、`scripts/make_deck.py`、`scripts/image_deck_checks.py`、`scripts/picture_words.py`、`scripts/scratch.py`、
  `scripts/whole_picture.py`、`scripts/spec_yaml.py`、`references/gates-and-redo.md` 與 `tests/` 是本機新增。
- `references/prompting.md`、`references/subagent-batching.md` 以繁體中文重寫；`prompting.md` 的英文字體段是上游原文。
- `assets/soil-spec-template.yaml`：同版型連續上限改成 2（與 `references/layout-recipes.md` 一致），字型候選加上 macOS 內建的圓體-繁。
- 其餘 `references/`、`agents/openai.yaml` 維持上游內容。

## 2026-12-21 深度核對後的改動

- `pack_pptx.py`：WebP 另存 PNG 再放進簡報；plate 檢查顏色寫法與 palette 名稱，用到內建深色預設時警告；
  `title_font`、`body_font` 與框裡的 `font` 要和本機字族名稱完全相同。
- `render_check.py`：字型名稱只認完全相同的字族；轉完讀 PDF 內嵌字型，被換字就判失敗；結果另存 `render_check.txt`。
- `verify_images.py`：`style_lock: golden_sample` 時，第 2 頁起每張圖的 AI 紀錄都要附目前的樣張（比對雜湊）。
- `validate_spec.py`：接受 `visual_intent`；`source_refs` 要對到根層 `sources`；共用 11 個 `semantic_structure` 以外的值印警告。
  範本第 3 頁的 `semantic_structure` 與 `layout_router` 由 `action` 改成共用詞 `decision`。
- `SKILL.md`：接手 `soil-general-deck`／`soil-html-deck` 規格時教學欄位照搬；要成品時做到轉圖複查才算完成；
  中文字多或要逐字正確的頁選 plate 的判斷（另參考同作者 `opencode-presentation-skills` 的 soil-image-deck 變體，自己改寫）。

- 獨立審查後（同日）：`pack_pptx.py` 的字型偏好只認完全相同或「spec 名稱是字族名稱開頭」並算替換、核對字型涵蓋框裡的字、
  數值欄位與 align／anchor／bold 的寫法、字數估算改成字型行高與照單字換行、`--mode` 要和 spec 一致、暫存不放圖片資料夾、
  舊 PPTX 移到 `_prev/`、Windows 字型名稱整理；`render_check.py` 核對不了時回 `UNVERIFIED`（結束代碼 3）、PDF 多出未指定
  字型時 WARN、崩潰也寫紀錄、上一次輸出移到 `_prev/`；`verify_images.py` 擋過期的 AI 紀錄；`validate_spec.py` 擋沒有 `id`
  的版型、空白必填欄位、格式錯的 spec。
- 第二次獨立審查後（同日）：形狀框不套用 `font`、數值欄位的 null 當成沒寫並寫回預設值、`--output` 要是一般 `.pptx`、
  baked 遇到 `overlay_blocks` 就停、`validate_spec.py` 要求 `output_mode` 與 `soil_image_deck_v2`、`render_check.py`
  用 `--allow-missing-fonts` 時判 `UNVERIFIED` 並把判決放在最後一行、紀錄檔名不符與雜湊不符分開報、CMYK 圖可裁切、
  fc-list 列不出字型時改讀字型檔、先存檔再清暫存。
- 最終審查後（同日）：選填欄位空字串當成沒寫；缺字檢查略過格式字元並附 U+XXXX；字族名稱換寫時印出；多頁與樣張同圖報重複；
  `validate_spec.py` 擋空 `deck`、baked 帶 `overlay_blocks`、非對照表的 `palette`。沒有 fontconfig 時，`render_check.py`
  用 fontTools 讀字型檔核對 PDF 字型（可變字型每個具名樣式的 PostScript 名稱都收進來）；fontconfig 與 fontTools 都沒有、
  或指定的字型在字型檔裡找不到時判 `UNVERIFIED`。有 fontconfig 時也併入字型檔讀到的具名樣式名稱（fontconfig 把可變字型的
  預設字重記成 nameID 6，例如 OpenSans-Regular，LibreOffice 嵌的是 OpenSansRoman-Regular）。讀字型檔時照 fontconfig 只收
  Windows、Mac Roman 與 Unicode 平台的家族名；fvar 壞掉只略過具名樣式；缺 nameID 6 時照 fontconfig 的寫法補。
  `requirements.txt` 加上 fonttools。尚未做：Windows 實機的字族名稱、Windows 以捷徑安裝的字型、字重比對。
- 另參考同作者 `mathruffian-dot/codex-presentation-skills` 的 `image-poster-deck` 與 `image-editable-deck`（MIT），只取想法、
  自己改寫：baked 每頁畫進圖的字最多 20 字（`validate_spec.py` 擋）、中文畫錯不反覆重生、plate 底圖不畫假圖表、
  成段文字與小字標籤不交給生圖。

## 2026-12-28

- 和 `yaml-image-deck` 共用 `make_deck.py`、`image_deck_checks.py`、`picture_words.py`（用 macOS 內建的文字辨識讀圖上的字，只提醒）、`scratch.py`（暫存資料夾）、`whole_picture.py`（整張讀完一張圖）、`spec_yaml.py`、`tests/test_image_deck_checks.py`、
  `references/gates-and-redo.md`、`references/subagent-batching.md`，兩邊的測試都會逐位元比對；改一邊就複製到另一邊。
- `verify_images.py` 只剩入口，檢查在共用檔：圖檔損毀不當掉、兩頁同圖、樣張誤存成某一頁、寬度、圖資料夾要和 spec 一致；
  紀錄的提示詞和 spec 不同時提醒，`baked` 一頁的字全都對不上、`plate` 每一頁的畫面都對不上時擋。`validate_spec.py` 在生圖前擋畫布比例、講稿寫成清單、檔名只差大小寫。
- `pack_pptx.py`：整份寫完、舊檔在 `_prev/` 留好一份之後，才用新檔一步蓋過去，任何時候中斷原位都有完整的簡報；寫不進去或存檔失敗時印一行說明；上次被強制結束留下的暫存，超過一天、沒有程序在用、裡面有它自己的 `owner.json` 才清掉。
- `pack_pptx.py`：每張圖放進去之前都整張讀完，截斷、沒寫完或損毀就停，說是哪一張；和旁邊的 AI 圖紀錄不符時提醒。要裁的圖先照方向標記轉正，CMYK 用它的描述檔轉成 sRGB。
- `render_check.py`：被要求停止時先結束 LibreOffice、清掉暫存；簡報裡的圖截斷或損毀時不通過，說是第幾頁或哪個版面配置。
- `make_deck.py`：依序跑每一關，哪一關沒過就停。

## 刻意不跟

- 上游 plate 舊格式的局部擺圖（每頁 `img_x`、`img_y`、`img_w`、`img_h`、`no_crop`）：本技能的 plate 底圖一律滿版，
  要局部配圖的頁改用 `soil-general-deck`。上游這段讀的是 `pages`／`style`／`blocks` 舊欄位，和它自己的 v2 範本對不上。
- `opencode-presentation-skills` 變體的三處：plate 沒有粗圓字時可改用「穩重」的非圓字（本技能照主 repo 與
  `soil-deck-skills`：沒有粗圓字就停）；生圖改走 OpenCode 的 `draw` 技能（本技能照 `image-generator`）；
  繁中教學簡報一律預設 plate（本技能不改範本預設，改成依每頁的字量判斷，見 `SKILL.md`〈兩種輸出〉）。
AGENT_LAZYPACK_SOIL_IMAGE_DECK_NOTICE_MD_53337BF7EA

# soil-image-deck/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/SKILL.md" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_SKILL_MD_0E95F5A366'
---
name: soil-image-deck
description: "觸發：SOIL 圖像簡報、純圖教學投影片、YAML 驅動 SOIL deck。每頁由 AI 生成整頁視覺驅動。"
---

# SOIL Image Deck

用 SOIL 教學設計（引起動機 → 維持注意 → 喚起行動，加上六引擎）規劃一份「每頁都是一張 AI 整頁圖」的教學簡報。
順序固定：先寫頁面規劃與 YAML 設計契約，再用黃金樣張鎖住風格，然後逐頁生圖、檢查、在本機打包成 PPTX、轉圖複查。

規劃層不綁輸出格式：同一份 SOIL 核心之後也能交給 `soil-html-deck` 做互動網頁，只有出圖相關欄位屬於本技能。
寫或搬移 YAML 前先讀 `references/soil-deck-core.md`。

## 個人風格優先序

- 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
- 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。
- 要畫進圖裡或疊在圖上的字（`visible_text`、`overlay_blocks` 的 `text`），中文和英文、數字之間留一個半形空白（「用 AI 出題」「第 3 章」）；使用者指定逐字的標題不改，`visual` 與提示詞是寫給生圖引擎看的，不適用。漏掉的 `validate_spec.py` 會判 INVALID：加 `--fix-spacing` 就地補（只動這兩種欄位的值、只插入空白，其他位元組不變；改不了的會列出來由人改）；使用者指定逐字的字用 `--allow-spacing <片段> <理由>` 放行（片段照 INVALID 那一行列出的寫，只寫「AI」這種太短的不放行；理由至少 4 個字、不收 `TODO`、`同上` 這類佔位詞；放行幾處、在第幾頁會印出來），並在回報寫明。網址、`#標籤` 與路徑連同裡面的中文不算也不補。

## 什麼時候用、什麼時候不用

- 用：SOIL 圖像簡報、純圖教學投影片、YAML 驅動的 SOIL deck、要 baked 或 plate 的 PPTX。
- 不用：不需要 SOIL 教學節奏或六引擎的一般圖像簡報 → `yaml-image-deck`；以可編輯文字與物件為主 →
  `soil-general-deck`；互動網頁簡報 → `soil-html-deck`；單張資訊圖 → `visual-prompt-kit` 的 infographic 版位。

## 設定軸

| 欄位（`deck.`） | 可選值 | 預設 |
| :-- | :-- | :-- |
| `output_mode` | `baked`、`plate` | 一定要寫，依需求選（見〈兩種輸出〉）；`validate_spec.py` 沒看到就擋 |
| `planning_mode` | `quick`、`yaml_spec` | `yaml_spec` |
| `generation_strategy` | `sequential`、`subagents` | `sequential`；使用者明確要求平行、環境也允許才用 `subagents` |
| `style_lock` | `none`、`golden_sample` | `golden_sample` |

`quick` 是本機補上的定義（上游只列名稱）：使用者已經給了逐頁內容，或只是 5 頁以內的試做時，引擎 1–4 不另寫書面規劃，
直接把頁面填進 `spec.yaml`；spec 仍要過 `validate_spec.py`，仍要做黃金樣張。內容還沒想清楚時不用 `quick`。

## 生圖路線（照 `image-generator`）

- 每一頁的圖都經 `image-generator`：Codex 用原生生圖；Claude 沒有內建生圖工具，用 `codex_image.py`，這就是 Claude
  的正式路線，照用不必另外問；AntiGravity 用原生生圖。不寫 API 程式，也不要求 API key。
- 不拿 Pillow、CSS、SVG、程式畫的形狀、通用漸層底、假截圖或佔位圖充當投影片的圖。
- 換到下一個引擎（Gemini、本機 Qwen）之前一律先問使用者，見〈中途換引擎與授權〉。
- 收下的圖存進專案的 `slides/images/`，檔名就是 spec 那頁的 `output`。退件的舊版連同紀錄移到 `slides/rejected/`，
  不留在 images 資料夾（`verify_images.py` 會擋）。
- 每張圖都寫 AI 圖紀錄（格式見 `image-generator/references/ai-image-record.md`）：Claude 加 `--record`；原生工具生完用
  `ai_image_record.py write` 補寫，並用 `--ref` 記下樣張。

## 黃金樣張要真的送進引擎

1. 先生一張有代表性的內容頁（不是封面）當樣張，檢查教學清楚度、主體數量、閱讀動線、版型、文字、粗圓字、
   safe area 與風格，通過後把路徑寫進 `design_system.style_reference`。使用者說要先看樣張時，停下給他看，同意再往下。
2. 後面每一頁都把樣張「當成圖」帶進生圖，不能只在 YAML 寫路徑。各路線帶法與提示詞寫法見
   `image-generator/references/series-consistency.md`（Codex、AntiGravity 原生附圖尚未實測，第一次先試一頁比對）。
   Claude 的指令：

   ```bash
   G="{{SYNC_ROOT}}/skills/image-generator/scripts"
   python3 "$G/codex_image.py" --prompt prompts/page_03.txt --ref slides/images/page_02.png \
     --shape landscape --size 1920x1080 --out slides/images/page_03.png --record
   ```

3. 本機 Qwen 不能帶參考圖；換過去前問使用者時要先講風格可能漂移。
4. `verify_images.py` 會核對除了樣張本身以外每一頁（封面也算）的 AI 紀錄：紀錄要是這張圖現在的版本（檔名與雜湊對得上，
   圖重生過卻沒重寫紀錄會報 stale），`references` 裡要有「目前這張」樣張；樣張重生過，之前用舊樣張畫的頁要重畫。
    只有使用者同意改用不能帶參考圖的引擎時，才加 `--allow-missing-style-ref` 放行，回報要寫明；把樣張誤存成別頁不在放行範圍。
   `validate_spec.py` 在生圖前就要 `style_reference`：先填好樣張要存的路徑（範本是 `slides/images/page_02.png`），
   樣張生好後檔名要一致。
5. 簡報要剛好 16:9：引擎的橫圖多半不是 16:9，`--size 1920x1080` 會置中裁掉邊緣，重要內容要在 safe area 內。

## 中途換引擎與授權

- 額度用完、登入失效或被擋時，照 `image-generator`〈Core Rule〉每次換引擎都先問。問的內容（已完成頁、待補頁、換到哪、
  會上傳到哪、風格風險）見 `series-consistency.md` 第 3 節。
- 使用者不同意就停下，回報已完成與待補的頁碼與檔名，等使用者決定。圖像簡報每一頁都是圖，沒有「先交無圖可編輯版」
  這個選項；也不自己換引擎、不把半套當完成交付。
- 收費課程的簡報不用本機 Qwen 的圖（只能非商業使用）；`make_deck.py` 加 `--commercial` 跑，會擋下不能商用的圖。

## 字型

- baked：每一頁的提示詞都重複 `references/prompting.md` 的粗圓繁中字體段，排除尖角、窄長、機械感與模板字。
- plate：照全域〈文件轉圖、截圖與列印的字型〉先用文件指定的字型，也就是 spec 的
  `design_system.typography.plate_font_preferences`；都沒裝才由 `pack_pptx.py` 依內建候選挑本機有的粗圓字
  （jf open 粉圓、GenSenRounded TW、GenJyuuGothic／源柔ゴシック，最後是 macOS 內建的「圓體-繁」Yuanti TC），
  並印出實際用了哪一套。全都沒有就停下回報，不換成尖角字。
- plate 另外指定的 `title_font`、`body_font` 與框裡的 `font`，要和本機字族名稱完全相同（`Yuanti TC` 或 `圓體-繁` 可以，
  `Yuanti` 不行：轉檔程式與 PowerPoint 照名稱找字，差一點就換成尖角字）；`--check-only` 會擋，並提示本機有的名稱。
- `plate_font_preferences` 先找名稱完全相同的字族；找不到時只接受「spec 寫的名稱是本機字族名稱的開頭」
  （`jf open 粉圓` → `jf open 粉圓 2.1`），而且當成替換印出 `[font] … 改用 …`；`PingFang TC Rounded` 不會落到 `PingFang TC`。
- `--check-only` 也核對字型涵蓋框裡每個字（讀字型的字表）；缺字時 PowerPoint 會拿別的字補，常是尖角黑體，所以擋下。
  字表讀不到會印 `[warn]`，那就靠轉圖複查。
- `render_check.py` 轉完會讀 PDF 內嵌的字型，PPTX 指定的字沒出現在 PDF 就判失敗（代表轉檔時被換字）；PDF 另外多了
  PPTX 沒指定的字型時印 `WARN`（多半是缺字被補），要看 montage 那幾個字。字型名稱查不到、核對不了時最後一行是
  `UNVERIFIED`、結束代碼 3，不算通過。沒有 fontconfig 時改用 fontTools 讀字型檔核對（可變字型的每個具名樣式都算；
  有 fontconfig 時也會併入這些名稱，因為 fontconfig 把預設字重記成另一個名字）；
  兩個都沒有、或指定的字型在字型檔裡找不到時判 `UNVERIFIED`，補裝 fontconfig 或 fontTools 後重跑；讀不到 PDF 字型時補裝 poppler。加了 `--allow-missing-fonts`
  照轉時，只要有字型沒裝或被換掉，判決也是 `UNVERIFIED`。螢幕上第一行印 `report=` 紀錄位置，最後一行是判決
  （`PASS`／`FAIL`／`UNVERIFIED`），`render_check.txt` 的最後一行也是。LibreOffice
  轉出的粗體可能是合成粗體，總覽的字重會和 PowerPoint 略有差別，不算失敗。
- PPTX 不內嵌字型：plate 簡報要在別台電腦（特別是 Windows）打開時，對方也要有那套字，否則 PowerPoint 會換字；交付時寫明。

## SOIL 六引擎

1. **概念定位**：一個大概念、三個子概念、常見誤解、學生要帶走的一句話、最少的事實包，並分清楚哪些上投影片、哪些用講的。
2. **脈絡定位**：排成引起動機 → 維持注意 → 喚起行動；10 頁大約 2／6／2。
3. **頁面架構**：每頁只有一個角色、一個核心觀點、一個學習任務、一種語意關係、一個 `layout.id`、最少的可見文字和一段畫面描述。
4. **認知編修**：逐頁檢查降雜訊、區塊化、增資訊、結構化、順脈絡、步驟化。
5. **風格建構**：從 `assets/soil-spec-template.yaml` 建 `spec.yaml`，寫定色票、固定外框、粗圓字、版型路由、safe area、圖像規則與驗收規則。
6. **製作**：照下一節的流程。

使用者交來的 SOIL YAML 已驗證、而且概念、流程、頁面角色與視覺系統都寫清楚時，才可以略過引擎 1–5。

### 接手 `soil-general-deck`、`soil-html-deck` 的規格

- 拿到 `<slug>.soil.yaml`（`soil_core_v1`）或 HTML 簡報規格時，教學欄位照搬：`learning_task`、`core_point`、
  `visible_text`、`speaker_only`、`source_refs` 與根層 `sources` 不改寫；只補本技能的欄位（`deck` 的四個設定軸、
  `canvas`、`design_system`、每頁 `output`、plate 的 `overlay_blocks`）。`visual_intent` 可以代替 `visual`。
- 發現教學上的問題要改字或改學習任務時，先回報，改核心那份，再同步進 `spec.yaml`，兩份不各改各的。
- `semantic_structure` 用三種 SOIL 簡報共用的 11 個值（清單在 `soil-general-deck/references/soil-deck-core.md`）；
  `validate_spec.py` 遇到舊詞（例如 `action`）會印 `WARN`，之後要轉 HTML 前先換掉。

## 製作流程與指令

先設變數（`{{SYNC_ROOT}}` 換成本機的同步根目錄）。AI 圖紀錄的檢查用 `image-generator` 的腳本，兩個技能要一起安裝。
`python-tools-python` 是三個 Agent 共用、已裝 PyYAML、Pillow、python-pptx 的 Python；沒有它時改用裝了這三個套件的 `python3`。Windows PowerShell 寫成
`$S = "<同步根目錄>\skills\soil-image-deck\scripts"`，再用 `py -3 "$S\make_deck.py" --spec spec.yaml`。

```bash
S="{{SYNC_ROOT}}/skills/soil-image-deck/scripts"
python-tools-python "$S/make_deck.py" --spec spec.yaml --until spec      # 1. 生圖前
python-tools-python "$S/make_deck.py" --spec spec.yaml --until images    # 5. 生圖途中或中斷後：列出還要補的頁
python-tools-python "$S/make_deck.py" --spec spec.yaml                   # 6. 打包並轉圖複查；收費課程加 --commercial
```

`make_deck.py` 依序跑規格、圖與樣張、AI 圖紀錄、打包、轉圖複查，每次都從頭跑，哪一關沒過就停在那裡、不往下做。各關是哪支程式、
看到訊息怎麼處理、單獨執行的寫法、中斷後續作與只重做一頁，見 `references/gates-and-redo.md`。圖資料夾照每頁的 `output`
（預設 `slides/images`），成品是 `slides/deck.pptx`；同一個專案的第二份簡報，`output` 寫另一個資料夾，例如 `slides_ch2/images/page_01.png`，
`style_reference` 一起改，成品就是 `slides_ch2/deck.pptx`，不會換掉第一份。

1. `--until spec` 通過才開始生圖；plate 這時就會查可編輯字的字型、顏色與放不放得下。YAML 語法寫壞時，訊息會寫停在第幾行；先看那行，
   再往上找沒關的引號或括號。畫布不是 16:9、講稿寫成清單也會擋。印出 `WARN` 時仍算通過，但 YAML 讀到的可能和寫的不同
   （`#` 後面被丟掉、`3.10` 變 3.1、`NO` 變 False…）：逐條看過，不是故意的就加引號，再重跑。
2. 生黃金樣張並驗收，路徑寫回 spec。
3. 逐頁生圖：提示詞照 `references/prompting.md` 組好存成 `prompts/page_NN.txt`，帶樣張、寫紀錄。平行生成先讀
   `references/subagent-batching.md`，每個 worker 拿同一份 spec 與樣張。
4. 逐張看原圖；只重生沒過的頁，舊版移到 `slides/rejected/`。檢查項目見 `references/validation.md`。
5. `--until images` 要通過：每頁的圖都在而且讀得開、沒有 spec 沒列的圖、比例是 16:9、寬度至少 640 px、提示詞畫的是這份 spec、
   除了樣張本身每一頁都附了樣張，AI 圖紀錄都有效；`baked` 沒有兩頁文字不同卻用同一張圖（字相同的議程頁可以重複，只會提醒）。
   `WARN` 逐條處理，特別是「the recorded prompt…」（spec 改過字、版型或畫面，圖還是舊的）與「the words in the picture…」（圖可能放錯頁，macOS 才會讀圖上的字）。
   各引擎張數照抄進回報。
6. 不帶 `--until` 再跑一次：打包（見下一節）並轉圖複查，要印「通過：跑到 render」（結果另存在 `slides/render/render_check.txt`；
   上一次的總覽與紀錄移到 `slides/render/_prev/`）。再打開 `slides/render/montage.png` 逐頁看；看出風格不一致的頁，只重生那幾頁，再跑同一行指令。
7. 回報 PPTX、模式、圖資料夾、spec、AI 紀錄摘要、plate 實際用的字型、`montage.png` 與 `render_check.txt`，全部寫絕對路徑；還留著的 `WARN` 一起寫。

使用者要的是成品時，做到第 7 步才算完成，不停在提示詞或大綱。中途只在使用者要求逐步確認，或要換引擎（見〈中途換引擎與授權〉）時停下問。

## 打包：三個 Agent 都用本機 `pack_pptx.py`

- 不用 Codex 的 Presentations 外掛：它預設把簡報放到雲端並回傳連結，投影片圖會上傳。三個 Agent 一律在本機打包，成品留在專案。
- baked 一律給 `--spec`：只打包 spec 列出的頁，缺圖就停，資料夾裡多出來的圖列為「略過」；有 `speaker_only` 就寫進備忘稿。
  不給 `--spec` 時只收嚴格命名的 `page_NN.png`，頁碼要從 1 連續，也不會有備忘稿。
- plate：每頁的 `overlay_blocks` 寫法見 `references/plate-overlay.md`；只有它會出現在簡報上，`visible_text` 改了字，框裡也要跟著改。
  打包前先查（`--check-only`，`make_deck.py` 在生圖前就會跑）：字型與缺字、底圖、顏色、數值欄位、文字框有沒有超出投影片、估算字數放不放得下。字數是估算，轉圖複查為準；轉圖目視確認沒溢出後才可以加 `--allow-overflow`。
- `--mode` 要和 spec 的 `deck.output_mode` 一樣，不一樣就停（plate 的 spec 用 baked 打包會做出沒字的簡報）；baked 打包時
  只要有一頁寫了 `overlay_blocks` 也停。`--output` 要是 `.pptx`，已存在時要是一般檔案，不是就停、什麼都不搬。
- 打包時的裁切與轉檔暫存放在輸出檔旁邊、用完就清，圖片資料夾不會多東西；同名 PPTX 已存在時，舊檔會留一份在同資料夾的
  `_prev/`（檔名加時間戳），會印出位置。整份寫完才一步換上去，磁碟滿或中途停止時原位仍是完整的簡報。
- 轉圖複查用 `render_check.py`：先列出 PPTX 用到的字型、沒裝就停（LibreOffice 無頭模式只讀它自己的字型資料夾，
  見全域〈文件轉圖字型〉），再用 LibreOffice 轉 PDF、轉成每頁 PNG，核對頁數、空白頁與 PDF 內嵌的字型，拼出 `montage.png`。
  LibreOffice 用自己的設定檔（`$AGENT_DATA_HOME/render-check/lo-profile`，字型資料夾連到平常那個），不碰平常的設定檔，
  所以已經開著的 LibreOffice 不會被牽動；同時跑第二份時改用暫存資料夾裡的一次性設定檔（Windows 沒有這種檔案鎖，
  每次都用一次性設定檔）。做不出連結時（Windows 沒有建立
  連結的權限）退回平常的設定檔，這時要先關掉 LibreOffice 視窗。

## 兩種輸出

- `baked`：短文字直接畫在圖裡。適合示範、社群分享、開場與視覺敘事。
- `plate`：生無字底圖、留好文字區，打包時疊上可編輯文字。適合要長期使用、會再修改、有公式或精確數據的教材。

使用者沒指定時看每頁的字：中文超過一句短標題、或每個字都要對（定義、步驟、題目）的頁，選 plate。生圖引擎常把中文畫錯、
多畫或少畫字，baked 只放短句，而且每張都要逐字核對。公式、精確幾何、圖表、表格、數據與引用出處要正確時，
用 plate 疊原生文字或另做可編輯頁，不交給生圖畫。

- baked 每頁要畫進圖裡的字（`visible_text`）最多 20 個中文字（英數算半個、標點不算），`validate_spec.py` 會擋；
  多的放進 `speaker_only`，或改用 plate。成段文字、表格、長公式與小字標籤都不交給生圖。
- 中文字畫錯時，只針對那個問題重生一次；還是錯就縮短字，或把這份改成 plate，不要一直重生同一張。
- plate 的底圖只管氣氛、情境與視覺比喻：提示詞要排除假圖表、假公式與要讀數字的圖，數字與圖表標籤放進可編輯的框。

## Agent 執行

- 共用步驟：同一份 spec、同一張樣張、同一套提示詞規則、同一組本機腳本與驗收。
- Codex adapter：原生生圖並附上樣張（未實測，第一次先試一頁）；生完補寫 AI 圖紀錄；打包與轉圖用本機腳本，不用 Presentations 外掛。
- Claude adapter：`codex_image.py --ref <樣張> --size 1920x1080 --record`；用 Bash 跑腳本，用 Read 看原圖與 `montage.png`。
- AntiGravity adapter：原生生圖並附上樣張（未實測，第一次先試一頁）；生完補寫紀錄；打包與轉圖用本機腳本。
- Fallback：目前的引擎不能用時先問使用者要不要換；不同意就停下，回報已完成與待補頁。
- 驗證：`make_deck.py` 印「通過：跑到 render」、結束代碼 0，`WARN` 都處理過，而且看過 `montage.png`。

## 常見錯誤

- 重生的圖存成 `page_02_v2.png`，spec 還指著舊的 `page_02.png`：`verify_images.py` 會報 `extra`。新圖改成 spec 的檔名，舊版移到 `rejected/`。
  改名後要用 `ai_image_record.py write` 重寫紀錄（紀錄裡記的是舊檔名，`verify_images.py` 會報「the record names …」）。
- 只在 YAML 寫 `style_reference`、生圖時沒附樣張：每頁只收到文字描述，風格會漂移。
- Claude 路線沒加 `--size`：Codex 多半回 1672×941（`verify_images.py` 會過，但不是精確的 16:9），有時回 3:2，會判不是 16:9。
- 用 Homebrew 的 `python3` 跑打包：它沒有 python-pptx，改用 `python-tools-python`。
- 在 zsh 照抄 Windows 寫法 `.\scripts\x.py`：反斜線會被吃掉，找不到檔。
- plate 的顏色名稱打錯（例如 `txet`）或寫成三碼 `#FFF`：`--check-only` 會擋（以前會悄悄變成白字或打包到一半中斷）。
  `card`、`muted` 沒寫進 palette 時用的是內建深色主題的值，淺色底會看不清楚，檢查會印 `[warn]`，照提示補上。
- 樣張驗收後又重生：舊樣張畫的頁 `verify_images.py` 會報「older version」，要用新樣張重畫，不是改紀錄。
  只改樣張那一頁的字、風格沒變時，其他頁不用重畫，做法見 `references/gates-and-redo.md`。

## 停止條件

- `validate_spec.py` 沒過不生圖；`verify_images.py` 或 AI 圖紀錄檢查沒過不打包；`render_check.py` 沒過不交付
  （`UNVERIFIED`／結束代碼 3 也不算過：補工具重跑，補不了就在回報寫明字型沒核對到）。
- 使用者不同意換引擎：停下回報已完成與待補頁。
- plate 找不到任何粗圓字型：停下回報缺字型。

## 驗收

- 每頁一個學習任務與核心觀點，節奏照引起動機 → 維持注意 → 喚起行動（`references/validation.md`）。
- 除了樣張本身，每張圖的紀錄都帶著目前的樣張；收費課程的 `--commercial` 檢查通過。
- PPTX 頁數等於 spec 頁數；`montage.png` 看過，文字正確、沒有裁到重點、沒有螢幕或 mockup、plate 文字沒有溢出。

## 參考檔

- `references/soil-engines.md`：六引擎各自要交出的規劃。
- `references/soil-deck-core.md`：同一份規劃也要做互動網頁時。
- `references/yaml-profile.md`：寫 `spec.yaml` 前。
- `references/plate-overlay.md`：plate 模式的 `overlay_blocks` 欄位與打包檢查。
- `references/layout-recipes.md`：分配版型前。
- `references/prompting.md`：生圖前。
- `references/subagent-batching.md`：使用者要求平行生成時。
- `references/validation.md`：驗收每一頁、打包與交付前。
- `references/gates-and-redo.md`：檢查沒過、中斷後續作、只重做一頁時。
- `LICENSE`、`NOTICE.md`：上游 MIT 授權與本機改動說明。
AGENT_LAZYPACK_SOIL_IMAGE_DECK_SKILL_MD_0E95F5A366

# soil-image-deck/requirements.txt
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/requirements.txt")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/requirements.txt" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_REQUIREMENTS_TXT_4D7C51B1EF'
PyYAML
Pillow
python-pptx
fonttools
AGENT_LAZYPACK_SOIL_IMAGE_DECK_REQUIREMENTS_TXT_4D7C51B1EF

# soil-image-deck/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/agents/openai.yaml" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "SOIL Image Deck"
  short_description: "用 SOIL 六引擎、黃金樣張與 YAML 生成一致的教學圖片簡報"
  default_prompt: "Use $soil-image-deck to turn this teaching topic into a SOIL image-first deck."

AGENT_LAZYPACK_SOIL_IMAGE_DECK_AGENTS_OPENAI_YAML_DEB9755D27

# soil-image-deck/assets/soil-spec-template.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/assets/soil-spec-template.yaml")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/assets/soil-spec-template.yaml" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_ASSETS_SOIL_SPEC_TEMPLATE_YAML_117B91FFD2'
schema_version: "soil_image_deck_v2"

deck:
  title: "SOIL image deck"
  audience: "Teachers"
  purpose: "Teach one concept clearly"
  takeaway: "One sentence students should retain"
  language: "zh-TW"
  output_mode: "baked"
  planning_mode: "yaml_spec"
  generation_strategy: "sequential"
  style_lock: "golden_sample"
  slide_count: 3

canvas:
  target_ratio: "16:9"
  safe_area_pct: {left: 6, right: 6, top: 10, bottom: 10}

soil_flow:
  sequence: [hook, attention, action]
  suggested_ratio: {hook: 0.2, attention: 0.6, action: 0.2}

design_system:
  visual_direction: "Warm educational editorial infographic"
  palette:
    background: "#F5F1E8"
    primary: "#176B87"
    highlight: "#F4A261"
    text: "#173042"
  typography:
    font_feel: "粗圓、飽滿、低稜角的繁體中文無襯線字"
    avoid: "尖角、窄長、機械感、科技模板字"
    plate_font_preferences:
      - "jf open 粉圓 2.1"
      - "GenSenRounded TW"
      - "GenJyuuGothic"
      - "Yuanti TC"
  style_reference: "slides/images/page_02.png"
  negative_prompt:
    - "不要 Logo 或浮水印"
    - "不要未指定文字"
    - "不要螢幕、投影幕或 mockup"

rhythm_policy:
  max_same_layout_in_row: 2
  alternate_visual_direction: true

layout_router:
  focus: "question_focus"
  hierarchy: "relationship_map"
  decision: "action_next_step"

slides:
  - page: 1
    soil_phase: "hook"
    role: "question"
    learning_task: "Care about the problem"
    core_point: "The topic matters"
    semantic_structure: "focus"
    layout: {id: "question_focus", variant: "single_focal"}
    visible_text: {title: "為什麼要學？"}
    speaker_only: "Connect the question to the audience"
    visual: "One concrete tension or question"
    output: "slides/images/page_01.png"
  - page: 2
    soil_phase: "attention"
    role: "relationship"
    learning_task: "See how the parts relate"
    core_point: "Three parts work together"
    semantic_structure: "hierarchy"
    layout: {id: "relationship_map", variant: "three_layer_stack"}
    visible_text: {title: "三層一起工作", labels: ["概念", "脈絡", "頁面"]}
    speaker_only: "Explain one layer at a time"
    visual: "Three tactile layers connected into one teaching page"
    output: "slides/images/page_02.png"
  - page: 3
    soil_phase: "action"
    role: "action"
    learning_task: "Apply the method"
    core_point: "Start with the learning task"
    semantic_structure: "decision"
    layout: {id: "action_next_step", variant: "center_statement"}
    visible_text: {title: "先決定學習任務"}
    speaker_only: "Ask the audience to apply the method"
    visual: "A teacher placing the final card into a coherent deck"
    output: "slides/images/page_03.png"

validation:
  regenerate_on:
    - "文字錯誤"
    - "字體不夠粗圓"
    - "教學任務或版型不清楚"

AGENT_LAZYPACK_SOIL_IMAGE_DECK_ASSETS_SOIL_SPEC_TEMPLATE_YAML_117B91FFD2

# soil-image-deck/references/gates-and-redo.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/references/gates-and-redo.md")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/references/gates-and-redo.md" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_GATES_AND_REDO_MD_C92BDDC663'
# 各關擋什麼、只重做一頁、中斷後續作

`yaml-image-deck` 與 `soil-image-deck` 各帶同一份，改一邊就複製到另一邊（測試會比對）。

## 各關擋什麼

`make_deck.py` 依序執行；圖資料夾照 spec 每頁的 `output`（從 spec 所在的資料夾算起），PPTX 與轉圖結果放在它的上一層。
同一個專案有第二份簡報時，`output` 寫另一個資料夾，`design_system.style_reference` 也改成那個資料夾裡的樣張，圖和成品都不會和第一份混在一起：

| `output` | `style_reference` | PPTX | 轉圖結果 |
| :-- | :-- | :-- | :-- |
| `slides/images/page_01.png` | `slides/images/page_02.png` | `slides/deck.pptx` | `slides/render/` |
| `slides_ch2/images/page_01.png` | `slides_ch2/images/page_02.png` | `slides_ch2/deck.pptx` | `slides_ch2/render/` |
| `slides/images_ch2/page_01.png` | `slides/images_ch2/page_02.png` | `slides/images_ch2.pptx` | `slides/images_ch2_render/` |

兩份要用同一張樣張時，`style_reference` 才留著第一份的路徑，而且第二份的每一頁（包括它自己的第 2 頁）都附那張圖。

| 關卡 | 程式 | 沒過就停（`INVALID`、`FAIL`） | 只提醒（`WARN`、`[warn]`） |
| :-- | :-- | :-- | :-- |
| 規格 | `validate_spec.py` | YAML 讀不出來（訊息寫第幾行；先看那行，再往上找沒關的引號或括號）；少一個引號吃掉下一行、顏色沒加引號變註解、同一欄位寫兩次、雙引號裡的 `\theta`；沒寫 `output_mode`；`baked` 頁帶 `overlay_blocks`、`plate` 頁沒有；畫布不是 16:9；講稿寫成清單；檔名重複、各頁的圖放在不同資料夾；同版型連續太多頁 | YAML 讀到的可能和寫的不同（`3.10`、沒加引號的 Yes／No、`#` 後面）；沒有 safe area；plate 的框漏了 `visible_text` 的字 |
| 可編輯字（plate） | `pack_pptx.py --check-only` | 沒有粗圓字型、字型缺字、顏色名稱打錯、框超出投影片、估算放不下 | 用到內建配色、spec 指定的字型沒裝而改用別套 |
| 圖與樣張 | `verify_images.py` | 缺圖、圖檔損毀、多出 spec 沒列的圖、不是 16:9、寬度不到 640 px、圖資料夾不是 spec 寫的那個、紀錄附的參考圖就是這張圖本身（把樣張誤存成某一頁）、沒附目前的樣張、紀錄過期。只限 `baked`：兩頁用同一張圖而文字不同（字相同的議程頁可以重複）、提示詞裡沒有這一頁現在的任何一句字。只限 `plate`：每一頁的提示詞都不是在畫 spec 現在的 `visual` | 紀錄的提示詞和 spec 有一部分字、版型或畫面不同，或沒要求粗圓字；`plate` 兩頁共用一張底圖；寬度 640～1280 px；兩頁幾乎一樣；各頁來自不同引擎；檔名只差大小寫；macOS 上另讀圖裡的字（見〈讀圖上的字〉） |
| AI 圖紀錄 | `ai_image_record.py check` | 沒有紀錄、紀錄和圖對不上、沒有提示詞；加 `--commercial` 時另擋不能商用的圖 | 子資料夾裡還有圖沒查 |
| 打包 | `pack_pptx.py` | 模式和 spec 不同、缺圖、圖檔不完整或損毀、圖超過 1.78 億像素、寫不進去（舊的 PPTX 都留在原位）。JPEG、WebP 只查得出截斷與沒寫完；中段改到但還解得開的看不出來，要看圖 | 圖和旁邊的 AI 圖紀錄不符（單獨打包時才會看到）：自己沒改過圖，就是檔案壞了 |
| 轉圖複查 | `render_check.py` | 字型沒裝或被換掉、頁數不符、空白頁、簡報裡的圖不完整或損毀（說是第幾頁或哪個版面配置；以前做的簡報也可以這樣查）。JPEG、WebP 只查得出截斷與沒寫完；中段改到但還解得開的看不出來，要看 `montage.png`；結束代碼 3 是字型核對不到，補工具後重跑 | PDF 多出沒指定的字型（多半是缺字） |

結束代碼：0 通過、1 有一關沒過、2 缺技能或套件、3 字型核對不到。`baked` 每頁超過 20 個字，`soil-image-deck` 擋、`yaml-image-deck` 提醒；
欄位空白也是。程式看不出畫面上的字對不對、版型像不像，要照 `references/validation.md` 用眼睛看。

「pages that need work」是要先看的頁。兩頁同一張圖時兩頁都會列出來：先打開圖，看上面的字屬於哪一頁，只重畫另一頁。
好幾頁有同樣的提醒時合併成一行，頁碼列在前面。

提示詞的訊息怎麼處理：

- 「has none of the words this page has now」「no recorded prompt of this deck…」：這是別頁或別份簡報的圖，或畫好後整頁（整份）都改寫過。
  把對的圖放回來，或照現在的 spec 重畫。圖其實是對的時，讓兩邊一致：spec 改回畫圖時的字或 `visual`；紀錄只寫了摘要的，照實際送出的完整提示詞重寫紀錄。
- 「does not have these words」「still draws words」：spec 改過字、圖還是舊的，或提示詞漏寫。看圖上的字，和 spec 不同就重畫。
- 「does not have layout／the picture brief」：spec 改過版型或畫面。和圖比對，不符就重畫。
- 「neither layout.id nor visual」：提示詞沒照 `references/prompting.md` 寫進這兩項，程式看不出後來有沒有改過，自己比對一次。

`plate` 的底圖沒有字，認不出是哪一頁的，只有「每一頁的提示詞都清楚在畫別的東西」才擋；比的是畫面描述，寫 `layout.id` 與版位的那一句不算：

- 只提醒，不擋：`visual` 很短；提示詞的畫面和 `visual` 用不同語言，或兩種語言都寫了不少；只有幾頁拿錯；整份只有一頁。
  一份 `plate` 每頁都出現提醒時，先確認圖資料夾裡是不是這份簡報的圖。
- 圖是對的卻被擋：每一頁的提示詞都用別的說法重寫了畫面，沒有放 `visual` 原句；或版位另起一行寫得很長，而畫面換了語言。
  把 `spec.yaml` 的 `visual` 改成提示詞裡的那一句，再跑一次。

## 讀圖上的字

`verify_images.py` 在 macOS 上用系統內建的文字辨識讀每張圖（在本機、不上傳、不用安裝；一頁約 0.1 秒，這台電腦第一次用要 10～20 秒），只提醒、不擋：

| 訊息 | 意思 | 怎麼做 |
| :-- | :-- | :-- |
| 「those of page N」 | 圖上的字是第 N 頁的，多半是兩張放反了，連紀錄也跟著重寫過 | 打開兩張圖看，把檔案換回來，兩頁的紀錄都重寫 |
| 「none of this page's words can be read」 | 讀到別的字，或整張讀不到字 | 看圖；不是這一頁的就重畫 |
| 「not found in the picture」 | 規格有的整句（三個字以上）沒讀到 | 看圖；真的沒有就重畫 |
| 「the picture also says」 | 圖上有規格沒有的字，例如刪掉的標籤還在 | 看圖；真的有就重畫 |
| 「the plate seems to have words」 | `plate` 底圖畫了字 | 看圖；真的有就重畫 |
| 「were not read」 | 這次沒有讀（不是 macOS、系統沒回應、磁碟滿或沒有可寫的暫存位置）；其他檢查的結果照樣列出 | 自己逐頁和規格比對 |

它分得出整句，分不出錯字：每十個標題約有一個會讀錯或漏掉一個字，所以差一兩個字時不會說。
整頁只有一兩個字時常常讀不到，也不說。逐字核對仍要用眼睛看。
不想讀時加 `--no-ocr`。

## 只重做一頁

1. 把舊圖和它的 `.ai.json` 一起移到 `slides/rejected/`，檔名加時間，免得第二次退件蓋掉第一次的。
2. 改 `prompts/page_NN.txt`；要改字、版型或畫面就先改 `spec.yaml`，再照新的內容改提示詞。
3. 用同一個檔名重畫，照樣附樣張、寫紀錄。Codex 與 AntiGravity 的原生工具畫完要補寫紀錄，否則會報 stale。
4. 再跑同一行 `make_deck.py`。其他頁不用動。

## 樣張重畫了，哪些頁要跟著重畫

樣張內容一變，用舊樣張畫的頁都會報「older version of the golden sample」。看改的是什麼：

- **風格改了**（配色、材質、字感）：其他頁全部用新樣張重畫。
- **只是樣張那一頁的字要改，風格沒變**：不必重畫整份。先把目前的樣張複製成 `slides/style/golden_sample.png`，
  `style_reference` 改指這個檔，再附著它重畫那一頁。其他頁的紀錄記的就是這張圖，仍然算數。已經蓋掉的話，從 `slides/rejected/` 找回舊樣張來放。

不要為了讓檢查通過去改紀錄裡的雜湊：紀錄要寫實際附上的那張圖。

## 中斷後續作

跑 `make_deck.py --spec spec.yaml --until images`，「pages that need work」就是還沒畫、畫壞或紀錄對不上的頁，只補那些。
換過引擎時會列出哪幾頁是哪個引擎畫的，把兩邊並排比對風格。

## 單獨執行

```bash
S="{{SYNC_ROOT}}/skills/<這個技能>/scripts"
P="{{SYNC_ROOT}}/skills/soil-image-deck/scripts"
G="{{SYNC_ROOT}}/skills/image-generator/scripts"
python-tools-python "$S/validate_spec.py" --spec spec.yaml
python-tools-python "$P/pack_pptx.py" --mode plate --spec spec.yaml --images-dir slides/images --check-only
python-tools-python "$S/verify_images.py" --spec spec.yaml --images-dir slides/images
python3 "$G/ai_image_record.py" check slides/images
python-tools-python "$P/pack_pptx.py" --mode baked --spec spec.yaml --images-dir slides/images --output slides/deck.pptx
python-tools-python "$P/render_check.py" --pptx slides/deck.pptx --out-dir slides/render --spec spec.yaml
```

打包一律給 `--spec`，`--mode` 和 spec 的 `output_mode` 相同，`--images-dir` 就是 spec 的 `output` 那個資料夾。
AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_GATES_AND_REDO_MD_C92BDDC663

# soil-image-deck/references/layout-recipes.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/references/layout-recipes.md")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/references/layout-recipes.md" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_LAYOUT_RECIPES_MD_3B74F384E1'
# SOIL Controlled Layouts

| Teaching job | Layout ID | Budget |
|---|---|---|
| 封面 | `cover_hero` | One title, one visual idea |
| 問題引入 | `question_focus` | One large question |
| 迷思澄清 | `misconception_dual` | Two sides |
| 比較 | `comparison_split` | Two options |
| 流程 | `process_timeline` | Three to five steps |
| 分類 | `classification_grid` | Four or six groups |
| 案例 | `case_scene_analysis` | Scenario plus interpretation |
| 關係 | `relationship_map` | Hierarchy or causal chain |
| 數據 | `data_focus` | One number or chart |
| 總結 | `summary_three` | Three takeaways |
| 行動 | `action_next_step` | One next step |
| 過渡 | `section_divider` | One line, full bleed |

Do not repeat one layout more than twice in a row. Alternate visual weight while preserving title anchor, palette, rounded typography, material, and recurring motif.

AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_LAYOUT_RECIPES_MD_3B74F384E1

# soil-image-deck/references/plate-overlay.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/references/plate-overlay.md")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/references/plate-overlay.md" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_PLATE_OVERLAY_MD_18A5D95147'
# plate 模式的疊字欄位（overlay_blocks）

plate 模式的每一頁是「無字底圖＋可編輯文字」。底圖照一般流程生成（提示詞要求不畫任何字、留出安靜的文字區），
文字寫在該頁的 `overlay_blocks`，由 `scripts/pack_pptx.py --mode plate` 疊上去。`yaml-image-deck` 也用同一份欄位定義。

## 規則

- `deck.output_mode: plate` 時，每一頁都要有非空的 `overlay_blocks` 清單（`validate_spec.py` 會擋）。
- 底圖就是該頁 `output` 指的圖，滿版鋪在 13.333 × 7.5 吋的投影片上；不是 16:9 會置中裁切。找不到底圖就停，不會只剩底色。
- 座標與尺寸用 PowerPoint 英吋：`x`、`y` 是左上角，`w`、`h` 是寬高，整個框要在投影片內。
  生圖提示詞用的是百分比版位；換算是 `x = 百分比 ÷ 100 × 13.333`、`y = 百分比 ÷ 100 × 7.5`。
- 文字框要落在底圖預留的安靜區；轉圖後在 `montage.png` 看文字有沒有壓到圖案。
- 底圖不畫假圖表、假公式或要讀數字的圖；圖表數字、標籤與成段說明都寫成這裡的框。

## 欄位

| 欄位 | 說明 |
| :-- | :-- |
| `type` | `title`、`subtitle`、`body`、`highlight`、`muted`、`badge`（圓角色塊加字）、`card`（只有色塊）、`bar`（細橫條）、`progress`（進度條） |
| `text` | 文字類必填；`\n` 換行 |
| `x`、`y`、`w`、`h` | 英吋，必填 |
| `size` | 字級（pt）；不填用下表預設 |
| `bold`、`color`、`align`、`anchor` | 粗體、顏色（色票名稱或 `#RRGGBB`）、水平對齊 `left／center／right`、垂直對齊 `top／middle／bottom` |
| `font` | 只有這個框要用別的字型時才填；平常用 spec 的字型。要和本機字族名稱完全相同 |
| `bg`、`border`、`border_width` | `badge`、`card` 的底色與框線 |
| `line_spacing` | 行距倍數，預設 1.2 |
| `current`、`total`、`track` | `progress` 用：0 ≤ current ≤ total；`track` 是底條顏色（預設 `card`），`color` 是已完成段（預設 `primary`） |

每一頁（和 `overlay_blocks` 同一層）也可以寫 `bg`：底圖後面墊的底色，預設 `bg`。

數值與選項的寫法（`--check-only` 會擋）：`x`、`y`、`w`、`h`、`size`、`line_spacing`、`border_width` 要是數字，寫成 `"30"`
這種數字字串也收（會轉成數字）；`border_width` 不能小於 0，`size`、`line_spacing` 要大於 0；`current`、`total` 要是整數；
`bold` 寫 `true` 或 `false`（不加引號）；`align` 只能 `left／center／right`，`anchor` 只能 `top／middle／bottom`；
`text` 要是文字，純數字請加引號（`"2026"`）；`type` 要是文字。寫成 `null` 的數值欄位當成沒寫，用預設值（行距 1.2、框線 1.5 pt、
進度 1／10）。`card`、`bar`、`progress` 沒有文字，寫了 `text` 或 `font` 會印 `[warn]` 並略過。

| 類型 | 預設字級 | 預設粗細 | 預設顏色 |
| :-- | --: | :-- | :-- |
| `title` | 72 | 粗 | `text` |
| `subtitle` | 34 | 粗 | `primary` |
| `highlight` | 26 | 粗 | `highlight` |
| `body` | 21 | 一般 | `text` |
| `badge` | 18 | 粗 | `bg` |
| `muted` | 14 | 一般 | `muted` |

顏色名稱來自 `design_system.palette`：`background`（也可寫 `bg`）、`primary`、`highlight`、`text`，另可加 `card`、`muted`。
顏色要寫 `#RRGGBB` 六碼或 palette 裡的名稱，其他寫法檢查不過。palette 沒寫 `card`、`muted` 時用的是內建的深色主題值
（`card` 深藍、`muted` 淺灰藍），淺色底會看不清楚，檢查會印 `[warn]`；用到就補進 palette。
字型取 `design_system.typography.plate_font_preferences` 第一個本機有裝的；也可以加 `title_font`、`body_font` 分開指定，
這兩個與框裡的 `font` 不做近似比對，名稱要和本機字族完全相同（`Yuanti TC`、`圓體-繁` 可以，`Yuanti` 不行），
而且字型要有框裡的每個字（例如 `Arial Rounded MT Bold` 沒有中文，放中文標題會被擋）。

## 範例

```yaml
deck:
  output_mode: "plate"
slides:
  - page: 2
    output: "slides/images/page_02.png"
    overlay_blocks:
      - {type: "title", text: "三層一起工作", x: 0.8, y: 0.5, w: 7.2, h: 1.8, color: "text"}
      - {type: "badge", text: "概念", x: 0.8, y: 2.5, w: 1.6, h: 0.6, bg: "primary"}
      - {type: "body", text: "先定學習任務，再決定畫面。", x: 0.8, y: 3.4, w: 6.0, h: 0.9}
```

## 檢查

```bash
python-tools-python "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/pack_pptx.py" --mode plate \
  --spec spec.yaml --images-dir slides/images --check-only
```

會檢查：字型（spec 指定的優先，沒有才換本機最接近的粗圓字，並印出用了哪一套；`title_font`、`body_font`、`font`
要完全相同）、字型有沒有框裡的字、每頁底圖在不在、`type` 與數值欄位、顏色寫法、框有沒有超出投影片，以及估算的行數放不放得進框高。

估算的算法：中文全形字 1 個字寬、英數約 0.68 個字寬，英文照單字換行、中文任兩字之間都能斷；每行高度是
字級 × `line_spacing` × 字型自己的行高（字型 hhea 的 ascent＋descent，至少 1.2，讀不到時用 1.25）。72 pt 的標題用
圓體-繁大約要 1.7 吋高。這是估算，轉圖複查為準；轉圖後確認沒有溢出，才可以在打包時加 `--allow-overflow`
放行估算超框的那幾個框。
AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_PLATE_OVERLAY_MD_18A5D95147

# soil-image-deck/references/prompting.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/references/prompting.md")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/references/prompting.md" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_PROMPTING_MD_F5263C9E0F'
# 每頁提示詞的組法

每一頁都照同一個順序組，缺一段就容易和別頁不一致：

1. 畫布：整張 16:9 的投影片，四邊各留多少（`canvas.safe_area_pct`）。
2. 版型：先寫出 `layout.id`（例如 `Layout question_focus: one large question…`），再寫各區塊的位置（用百分比）與閱讀順序。
3. 教學畫面：先原樣放 spec 的 `visual`（或 `visual_intent`）那一句，再補主體、動作，以及要讓學生看出來的關係。
4. 逐字文字：`visible_text` 的每一句原樣放進引號（plate 改寫「畫面上不要有任何文字」，並在疊字的位置留出安靜的空間）。
5. 共用風格：`design_system` 的視覺方向與配色，加上樣張。
6. 字體：下面那一段。
7. 排除條件：`negative_prompt`，加上本頁特別要避開的東西。

baked 的每一頁都附這段字體說明，一字不改：

```text
Typography: bold rounded Traditional Chinese display lettering with thick even
strokes, soft terminals, generous counters, friendly proportions, and low corner
sharpness. Avoid angular geometric Chinese type, condensed mechanical forms,
sharp wedges, thin strokes, or techno-stencil lettering. Render only the quoted
text, exactly once, with no extra characters.
```

其他要點：

- 每頁都寫明成品就是投影片本身，不是螢幕、投影幕或樣機照片。
- 只修一個字或一小塊的提示詞，也把整頁的字與 `visual` 原句寫進去，否則檢查會當成別頁的圖擋下。
- 引號只用來框要畫出來的字；其他要強調的詞不加引號，免得被畫進圖裡。
- 提示詞存成 `prompts/page_NN.txt` 再送出。AI 圖紀錄記的是同一份，`verify_images.py` 會拿它和現在的 spec 比對，字、版型或畫面不同就提醒：
  這是發現「spec 改了、圖沒重畫」的唯一依據，所以第 2、3、4 項要照寫。
AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_PROMPTING_MD_F5263C9E0F

# soil-image-deck/references/soil-deck-core.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/references/soil-deck-core.md")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/references/soil-deck-core.md" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_SOIL_DECK_CORE_MD_6359B215C1'
# SOIL Deck Core

Use one renderer-neutral planning model for Image, PowerPoint, and HTML outputs.

Core fields cover audience, purpose, SOIL flow, design system, page role, learning task, core point, semantic structure, visible copy, speaker-only content, and visual intent. Keep renderer-specific coordinates and behaviors outside the core.

```yaml
- page: 1
  soil_phase: "hook"
  role: "cover"
  learning_task: "Know why the topic matters"
  core_point: "One teachable claim"
  semantic_structure: "focus"
  layout: {id: "cover_hero", variant: "left_title_right_visual"}
  visible_text: {title: "Short title"}
  speaker_only: "What the teacher explains aloud"
  visual: {brief: "Concrete visual intent"}
```

## Renderer mapping

| Core field | Image/PPTX | Interactive HTML |
|---|---|---|
| `visible_text` | baked or plate overlay | live DOM text |
| `visual` | full slide or plate | hero/supporting asset |
| `layout.id` | image composition | responsive component |
| `semantic_structure` | visual relationship | interaction routing |
| `speaker_only` | notes or talk track | optional speaker mode |

When upgrading an Image Deck to HTML, preserve the core and add HTML-only `interaction`, `accessibility`, responsive behavior, and static fallback fields. Do not restart concept planning unless the existing core is incomplete.
AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_SOIL_DECK_CORE_MD_6359B215C1

# soil-image-deck/references/soil-engines.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/references/soil-engines.md")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/references/soil-engines.md" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_SOIL_ENGINES_MD_355967CF80'
# SOIL Planning Outputs

## Engine 1: Concept

- One central idea.
- Three supporting ideas.
- Three likely misunderstandings.
- One takeaway sentence.
- Minimal fact pack.
- Slide-visible content versus oral-only content.

## Engine 2: Context

- 引起動機: pain, curiosity, or a relevant question.
- 維持注意: explain, compare, classify, visualize, and practice.
- 喚起行動: synthesize, decide, apply, or take the next step.

## Engine 3: Page Architecture

For every page specify page number, SOIL phase, role, core point, learning task, semantic relationship, layout ID, visible text, oral-only content, visual brief, and output path.

## Engine 4: Cognitive Editing

- 降雜訊: remove decoration and repeated content.
- 區塊化: group related information.
- 增資訊: add labels, arrows, examples, or contrast only when helpful.
- 結構化: expose hierarchy and relationships.
- 順脈絡: place prerequisite ideas first.
- 步驟化: turn procedures into visible stages.

## Engines 5–6

Write the YAML design contract only after engines 1–4. Then generate and validate the deck; do not use YAML as a substitute for teaching judgment.

AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_SOIL_ENGINES_MD_355967CF80

# soil-image-deck/references/subagent-batching.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/references/subagent-batching.md")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/references/subagent-batching.md" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_SUBAGENT_BATCHING_MD_3439466C63'
# 平行生圖

使用者明確要求平行、環境也有子代理時才用。平行只縮短等待：額度照樣一張算一張，風格也不會因此比較一致。

## 主 Agent 先做

1. 規格通過 `make_deck.py --until spec`，之後凍結：分工期間誰都不改 `spec.yaml`。
2. 自己先畫好樣張並驗收，路徑寫進 `design_system.style_reference`。樣張沒定案不分工，否則改一次就要全部重畫。
3. 把其餘頁碼切成不重疊的幾段，每個子代理一段。

## 每個子代理拿到的東西

- 同一份 `spec.yaml`、同一張樣張、`references/prompting.md` 的順序與字體段，以及自己負責的頁碼。
- 只寫自己那幾頁的 `slides/images/page_NN.png`、它的 `.ai.json` 與 `prompts/page_NN.txt`；不碰別人的頁、樣張和規格。
- 一次畫一頁，每一頁都附樣張並寫紀錄（Claude 是 `codex_image.py --ref <樣張> --shape landscape --size 1920x1080 --record`）。沒附樣張或沒寫紀錄的頁，
  之後過不了 `verify_images.py`，要重畫。
- 畫完自己看原圖，照 `references/validation.md` 的退件條件重畫。
- 引擎額度用完或被擋時停下回報，不自己換引擎；一段換了、別段沒換，整份風格就分成兩半。

## 收齊之後

主 Agent 跑 `make_deck.py --until images`。它會抓出漏畫的頁、沒附樣張的頁，以及兩頁存成同一張圖（好幾張同時畫時發生過），
也會列出各頁是不是同一個引擎畫的。再把所有頁和樣張並排看一次，風格跑掉的只重畫那幾頁。
AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_SUBAGENT_BATCHING_MD_3439466C63

# soil-image-deck/references/validation.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/references/validation.md")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/references/validation.md" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_VALIDATION_MD_13ED9B90BE'
# SOIL Deck Validation

Validate teaching quality and artifact quality.

Teaching checks:

- The deck follows 引起動機 → 維持注意 → 喚起行動.
- Every page has one learning task and one core point.
- The layout exposes the intended relationship.
- Oral-only explanations are not crammed into the image.

Image checks:

- Exact text is correct and no extra text appears.
- Chinese display type is visibly bold and rounded, not angular or condensed.
- Safe area, subject count, layout, palette, material, and golden-sample style pass.
- No screen mockup, logo, watermark, or accidental UI appears.

Delivery checks:

1. Validate YAML and image count/ratio.
2. Inspect every source image and a montage.
3. Package the deck.
4. Render the exported PPTX and inspect the rendered montage.
5. Run overflow checks and report final absolute paths.

AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_VALIDATION_MD_13ED9B90BE

# soil-image-deck/references/yaml-profile.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/references/yaml-profile.md")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/references/yaml-profile.md" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_YAML_PROFILE_MD_92303F5525'
# SOIL YAML Profile

Use these top-level sections:

```yaml
schema_version: "soil_image_deck_v2"
deck: {}
canvas: {}
soil_flow: {}
design_system: {}
rhythm_policy: {}
layout_router: {}
slides: []
validation: {}
```

The fixed layer belongs in `design_system`; controlled layout choices belong in `layout_router`; page teaching data belongs in `slides`.

Required per-slide fields:

```yaml
- page: 1
  soil_phase: "hook"
  role: "cover"
  learning_task: "Know why this topic matters"
  core_point: "One teachable claim"
  semantic_structure: "focus"
  layout: {id: "cover_hero", variant: "left_title_right_visual"}
  visible_text: {title: "Short title"}
  speaker_only: "What the teacher explains aloud"
  visual: "Concrete image brief"
  output: "slides/images/page_01.png"
```

Use percentage zones for image prompts. Use PowerPoint coordinates only in `plate` overlay blocks.

AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_YAML_PROFILE_MD_92303F5525

# soil-image-deck/scripts/image_deck_checks.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/image_deck_checks.py")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/image_deck_checks.py" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_IMAGE_DECK_CHECKS_PY_02B61F4C58'
"""What yaml-image-deck and soil-image-deck check the same way: the pictures against spec.yaml, and the fields both read.

Both skills carry this same file, like spec_yaml.py; change one, copy it to the other (a test in each compares them).

verify() grew out of the verify_images.py of mathruffian-dot/yaml-image-deck (commit 8fd0e1e) and
mathruffian-dot/soil-image-deck (commit b139032), MIT License, Copyright (c) 2026 三師爸 Sense Bar; full text in the
skill folder's LICENSE. What it stops on (INVALID) and what it only points out (WARN):
- INVALID: a missing, damaged or extra picture; not 16:9; narrower than 640 px; a folder that is not the one the spec
  names; a reference picture saved as the page drawn with it; with style_lock golden_sample, a page whose AI record
  (<picture>.ai.json) is missing, stale or does not list the current sample. Baked only: one picture on two pages with
  different words; a page whose recorded prompt has none of its words. Plate only: no page was drawn for its brief.
- WARN: 640 to 1280 px wide; the recorded prompt and the page differ in some words, in layout or picture brief, or it
  never asks for rounded lettering; pages that look alike; pages from different engines; a name that differs in case only;
  what picture_words.py reads in the pictures (macOS): another page's words, a line missing or too many, words in a plate.

spacing_remarks() is for validate_spec.py (INVALID since 2027-01-02): the words a page shows (visible_text, overlay_blocks text)
with a Chinese character right against a Latin letter or a digit. Maths, `code`, addresses, link targets, #tags, paths and
file names (Chinese inside them included) and words in 「」 do not count. fix_spec_spacing() adds the spaces in the spec file;
--allow-spacing PIECE REASON lets the gaps inside one piece stand: the piece is what the INVALID line lists (or at least one
character on each side of the gap), a piece with no gap in it ("AI", "3") or an empty reason is refused, and a line says how
many places each piece let through and on which pages.
"""
import argparse
import difflib
import functools
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import unicodedata

import picture_words
from spec_yaml import read_spec
import whole_picture

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}   # what pack_pptx.py looks for
BAKED_TEXT_LIMIT = 20
LAYOUTS = {
    "cover_hero", "question_focus", "misconception_dual", "comparison_split", "process_timeline", "classification_grid",
    "case_scene_analysis", "relationship_map", "data_focus", "summary_three", "action_next_step", "section_divider",
}
SAFE_AREA_SIDES = ("left", "right", "top", "bottom")
RATIO = 16 / 9
TOO_NARROW, MIN_WIDTH = 640, 1280   # a 13.33 inch slide at 48 and 96 dpi; the engines draw wider pictures than that
NEAR_COPY = 0.2   # mean difference (0-255) of two 64x36 grey copies: a re-saved or resized picture stays below 0.04, another title is about 2
QUOTED = re.compile(r"「([^「」]*)」|『([^『』]*)』|“([^“”\n]*)”|\"([^\"\n]*)\"")
FORBIDDEN = re.compile(r"(?:不要|不得|不可|不能|不出現|避免|禁止|排除|\b(?:no|not|never|avoid|without|exclude)\b)[^,:，：;；。]{0,12}$", re.I)
FIELD = re.compile(r"(?:逐字|可見|畫面)?文字|[主副]?標題?|標籤|內文|說明|項目|(?:exact |visible )?(?:text|words)|(?:sub)?title|heading|labels?|body|items?|caption", re.I)
ROUNDED = re.compile(
    r"粗圓|圓體|圓潤|粉圓|圓[^。\n]{0,12}[字體筆]|[字體筆][^。\n]{0,16}圓"
    r"|\bround(?:ed)?\b[^.]{0,60}\b(?:letter|typ|font|text|stroke|glyph|terminal|chinese|charact)"
    r"|\b(?:letter|typ|font|text|stroke|glyph|terminal|charact)\w*[^.]{0,60}\bround", re.I)


# ---- texts

def words(value):
    """Every text and number in a field, however it is nested. True and False are not text (spec_yaml.py points them out)."""
    if isinstance(value, dict):
        value = list(value.values())
    if isinstance(value, list):
        return [text for item in value for text in words(item)]
    return [] if value is None or isinstance(value, bool) or not str(value).strip() else [str(value)]


def flat(text):
    """One width, without invisible format characters."""
    return "".join(ch for ch in unicodedata.normalize("NFKC", text) if unicodedata.category(ch) != "Cf")


def plain(text):
    """For comparing texts: flat, without white space. Case counts: AI and ai are different words in a picture."""
    return "".join(flat(text).split())


def same_words(one, other):
    """Whether two pages show the same words, in whatever order the fields are written."""
    return sorted(plain(text).casefold() for text in words(one)) == sorted(plain(text).casefold() for text in words(other))


def same_name(one, other):
    """File names compared the way macOS and Windows do (as image-generator's ai_image_record.py)."""
    return isinstance(one, str) and unicodedata.normalize("NFC", one).casefold() == unicodedata.normalize("NFC", other).casefold()


def drawn_length(visible_text):
    """Characters an image engine has to draw: a Chinese one counts 1, a Latin letter or digit half, spaces and punctuation 0."""
    return sum(1.0 if unicodedata.east_asian_width(ch) in ("W", "F") else 0.5 for text in words(visible_text) for ch in text
               if not ch.isspace() and not unicodedata.category(ch).startswith("P"))


def bare(text):
    """Only what a reader would call the words: no punctuation, no case; a text of signs alone stays as it is."""
    letters = "".join(ch for ch in plain(text).casefold() if unicodedata.category(ch)[0] in "LNS")
    return letters or plain(text)


@functools.lru_cache(maxsize=None)
def pattern(line):
    """Finds one line of words, however the white space falls. A label A is not the a of "bold and rounded"."""
    letters = plain(line)
    ends = [r"(?<![A-Za-z0-9])", r"(?![A-Za-z0-9])"]
    before, after = (end if ch.isascii() and ch.isalnum() else "" for end, ch in zip(ends, (letters[0], letters[-1])))
    return re.compile(before + r"\s*".join(map(re.escape, letters)) + after)


def lines_of(texts):
    return [line for text in texts for line in text.splitlines() if plain(line)]


# ---- parts of a spec that both validate_spec.py read

def palette_errors(palette):
    """A colour may be described in words (暖米白, "#F5F1E8 暖米白"); a code must be a complete one."""
    errors = []
    for name, value in (palette.items() if isinstance(palette, dict) else ()):
        code = re.match(r"\s*#([0-9A-Za-z]*)", value) if isinstance(value, str) else None
        if value is None or value == "":
            errors.append(f"design_system.palette.{name} is empty: write the colour in quotes, such as \"#173042\" (an unquoted # starts a comment)")
        elif isinstance(value, (int, float)) and not isinstance(value, bool):
            errors.append(f"design_system.palette.{name} is the number {value}: write the colour in quotes, such as \"#173042\"")
        elif code and not re.fullmatch(r"[0-9A-Fa-f]{3,4}|[0-9A-Fa-f]{6}|[0-9A-Fa-f]{8}", code[1]):
            errors.append(f"design_system.palette.{name} is {value!r}, not a complete colour code such as \"#173042\"")
    return errors


def canvas_remarks(canvas):
    """(errors, warnings) about the canvas every prompt starts from; a bare text such as "16:9" is taken as the ratio."""
    errors, warnings = [], []
    ratio, area = (canvas.get("target_ratio"), canvas.get("safe_area_pct")) if isinstance(canvas, dict) else (canvas, None)
    if isinstance(ratio, str):   # every pair in it: "2x 1920x1080", "16:9 (1920x1080)"
        pairs = re.findall(r"(?<![\d.])(?=(\d+(?:\.\d+)?)\s*[:：xX×*/]\s*(\d+(?:\.\d+)?))", ratio)
        values = [float(width) / float(height) for width, height in pairs if float(height)]
    else:
        values = [float(ratio)] if isinstance(ratio, (int, float)) and not isinstance(ratio, bool) else []
    if values and all(abs(value - RATIO) > 0.01 for value in values):
        errors.append(f"canvas.target_ratio is {ratio!r}: this skill makes 16:9 slides only (verify_images.py refuses other shapes "
                      "after they are drawn); for single cards in another shape use visual-prompt-kit")

    def percent(side):
        written = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*%\s*", side) if isinstance(side, str) else None
        side = float(written[1]) if written else side
        return isinstance(side, (int, float)) and not isinstance(side, bool) and 0 <= side <= 40
    if not all(map(percent, [area.get(side) for side in SAFE_AREA_SIDES] if isinstance(area, dict) else [area])):   # one number: all sides
        warnings.append("canvas.safe_area_pct should give left, right, top and bottom in percent (0 to 40): every prompt states "
                        "the safe area, and cutting the picture to 1920x1080 takes a strip off the edges")
    return errors, warnings


def notes_remarks(slide):
    """(errors, warnings) about speaker_only: pack_pptx.py writes it as notes only when it is one text."""
    notes = slide.get("speaker_only")
    if isinstance(notes, (list, dict)) and words(notes):
        return [f"speaker_only must be one text (several lines: start it with |), not {type(notes).__name__}; the packer would leave these notes out"], []
    if notes is not None and not isinstance(notes, (str, list, dict)):
        return [], [f"speaker_only is read as {notes!r}, not as text, and the packer leaves it out; put it in quotes"]
    return [], []


def plate_remarks(slide):
    """Words of a plate page that no overlay block carries."""
    blocks = slide.get("overlay_blocks")
    if not isinstance(blocks, list) or not blocks:
        return []
    carried = plain("".join(str(block.get("text") or "") for block in blocks if isinstance(block, dict)))
    absent = [text for text in words(slide.get("visible_text")) if any(plain(line) not in carried for line in text.splitlines())]
    return [f"no overlay block carries these words of visible_text: {' / '.join(absent)}; only overlay_blocks reach the slide"] if absent else []


# ---- a half-width space between Chinese and Latin letters or digits (the rule is about words people read)
# The core below is the same text in every skill that checks this; spacing_remarks(), fix_spec_spacing() and the two
# command-line helpers after it are what validate_spec.py uses.

# ==== spacing-core:text begin ====
# 中文和英文字母、數字之間的半形空白：每支檢查逐字相同的一段（各技能自己帶一份，不跨技能匯入）。
# 改這一段要每一份一起改；各技能的測試用這一段的雜湊與同一張案例表把關。
# 規則：中文字緊貼英文字母或數字（兩個方向、隔著 ** 粗體記號也算）就是一處；全形英數先當成半形再判，訊息用原文。
# 不算的：成對的 ``` 程式碼區塊（落單的一行 ``` 不當程式碼，用 spacing_lone_fence 找出來提醒）、> 引用行、反引號、
# $…$ 與 \(…\) 算式、{{樣板}}、{欄位}、「」『』裡照抄的原話、〔？聽不準的詞〕、<!-- 註解 -->、Markdown 裡的 HTML 標籤、信箱，
# 以及下面這些「整個本體連同裡面的中文」：網址（主機那一段只有英數，第一個 / ? # 之後到空白或全形標點為止；
# example.com/… 這種沒寫協定的也算）、Markdown 連結與圖片的目標 (…)、[[雙鏈]]、#標籤（不是數字開頭）、
# @帳號（英數開頭的只算英數那一段；中文開頭的要整串到空白為止都沒有英文字母才算，例如 @王小明3號）、
# ~/ ./ ../ 或 / 開頭的路徑（到空白或全形標點為止）、其他路徑（中文那一段後面還有 / 或有副檔名才算路徑的一部分；
# 檔名或結尾的 / 前面緊貼的中文路徑段也算，例如 素材/第3週/圖1.png、第3章/）、檔名與網域。
# 中文名稱接數字的檔名（圖3.png、附件2.pdf、錄音001.wav）要是常見的副檔名才算檔名。
# 要報的：日期與比例（3/31、24/7）、量詞（共3堂）、一般引號 "…" 裡的字、AI/ML、pull/push 這類斜線並列的詞、
# 1.AI、Mr.Wang 這種不是檔名的寫法、連結文字兩側（[ 與 ](…) 當成透明的）、排名#1 這種數字開頭的、
# 帳號或主機名稱後面直接接的中文句子（@arry看更多AI工具、https://example.com我們來看第3章）。
# 分不出來而照舊不動的：網址第一個 / 之後直接接的中文（https://example.com/我們來看第3章 當成網址的一部分）、
# ](…) 裡的字（當成連結目標）、沒有副檔名也沒有結尾 / 的中文路徑（素材/第3週 照報）。
# 每一步都只往前掃一次，長而沒有空白的輸入不會變慢。
import bisect as _sp_bisect
import re as _sp_re

SP_CJK = "\u3400-\u4dbf\u4e00-\u9fff"
SP_WIDE = "\u3000-\u303f\uff00-\uffef"
SP_SHOWN = 30      # 每次最多列幾處，其餘只報「還有 N 處」
SP_HALF = {code: code - 0xFEE0 for lo, hi in ((0xFF10, 0xFF1A), (0xFF21, 0xFF3B), (0xFF41, 0xFF5B)) for code in range(lo, hi)}
SP_FENCE = _sp_re.compile(r"^[ \t]*(```|~~~)[^\n]*", _sp_re.M)
SP_QUOTE_LINE = _sp_re.compile(r"^[ \t]*>[^\n]*", _sp_re.M)
# 成對記號：每一條的內文都不含自己的開頭記號，配不到時只掃到下一個開頭就放棄。
SP_SPANS = _sp_re.compile(
    r"`[^`\n]*`"
    r"|\$\$[^$]*\$\$"
    r"|\$[^$\n" + SP_WIDE + SP_CJK + r"]+\$"
    r"|\\\([^\\\n]*(?:\\(?![()])[^\\\n]*)*\\\)"
    r"|\\\[[^\\\n]*(?:\\(?![\[\]])[^\\\n]*)*\\\]"
    r"|\$?\{\{[^{}\n]*\}\}|\$\{[^{}\n]*\}|\{[^{}\s]+\}"
    r"|「[^「」\n]*」|『[^『』\n]*』|〔？[^〔〕\n]*〕"
    r"|<!--[^<\-]*(?:(?:-(?!->)|<(?!!--))[^<\-]*)*-->"
    r"|\[\[[^\[\]\n]*\]\]"
    r"|\[(?=[^\[\]\n]*\]\()"
    r"|\]\([^()\n]*(?:\([^()\n]*\)[^()\n]*)*\)"
    r"|</?[A-Za-z][A-Za-z0-9:\-]*(?:[ \t][^<>\n]*)?/?>"
    r"|(?:https?://|www\.)[^\s<>\"()/?#\x00\x01" + SP_WIDE + SP_CJK + r"]*"
    r"(?:[/?#](?:[^\s<>\"()\x00\x01" + SP_WIDE + r"]+|\([^\s<>\"()\x00\x01" + SP_WIDE + r"]*\))*)?"
    r"|#(?<![A-Za-z0-9_/&#@].)[A-Za-z_" + SP_CJK + r"][A-Za-z0-9_" + SP_CJK + r"]*(?:[.\-/][A-Za-z0-9_" + SP_CJK + r"]+)*"
    r"|@(?<![A-Za-z0-9_/&#@" + SP_CJK + r"].)[" + SP_CJK + r"][0-9_" + SP_CJK + r"]*(?:[.\-/][0-9_" + SP_CJK + r"]+)*"
    r"(?![A-Za-z0-9_.\-/" + SP_CJK + r"])"
    r"|@(?<![A-Za-z0-9_/&#@" + SP_CJK + r"].)[A-Za-z0-9_]+(?:[.\-/][A-Za-z0-9_]+)*"
    r"|@(?<=[" + SP_CJK + r"].)[A-Za-z0-9_]+(?:[.\-][A-Za-z0-9_]+)*", _sp_re.I)
SP_CHUNK = _sp_re.compile(r"[A-Za-z0-9_.~+\-/@#%]+")
SP_MAIL = _sp_re.compile(r"[A-Za-z0-9_.%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)+\Z")
SP_HASH = _sp_re.compile(r"#[A-Za-z0-9_.\-]+\Z")
SP_SEGMENT = _sp_re.compile(r"[a-z][a-z0-9\-]{2,}\Z")
SP_EXT = _sp_re.compile(r"(?:[a-z][a-z0-9]{1,4}|[A-Z][A-Z0-9]{1,4})\Z")
SP_STEM = _sp_re.compile(r"[A-Za-z0-9_\-" + SP_CJK + r"]")
SP_HAN = _sp_re.compile("[" + SP_CJK + "]")
# 中文名稱接數字的檔名（圖3.png）只認這些副檔名：步驟1.open、第1.AI 這種編號後面接英文字的寫法照報。
SP_FILE_EXT = frozenset("png jpg jpeg gif webp svg heic bmp tif tiff pdf doc docx xls xlsx ppt pptx csv tsv txt md json yaml yml xml html htm "
                        "zip rar mp3 mp4 m4a m4v mov wav aac flac ogg webm mkv avi srt vtt py js ts sh key epub psd".split())
SP_BACK = 200      # 檔名前面緊貼的路徑段最多往回看幾個字
SP_ROOT = _sp_re.compile(r"~/|\.\.?/")
SP_DOMAIN = _sp_re.compile(r"(?:[A-Za-z0-9\-]+\.)+[A-Za-z]{2,}/")
SP_TAIL = _sp_re.compile(r"[A-Za-z0-9_.~+\-/@#%?=&:" + SP_CJK + r"]*")
SP_TAIL_FILE = _sp_re.compile(r"[^/]*?\.[A-Za-z][A-Za-z0-9]{1,4}(?![A-Za-z0-9_\-])")
SP_BEFORE_ROOT = _sp_re.compile(r"[A-Za-z0-9_" + SP_CJK + r"]")
# [ 與 ](…) 蓋成 \x01：交界照樣隔著它們判（連結文字兩側要留空白），其餘蓋成 \x00。
SP_GAP = _sp_re.compile(r"(?=([" + SP_CJK + r"](?:[A-Za-z0-9]|[*\x01]\*{0,2}\x01*\*{0,3}[A-Za-z0-9])"
                        r"|[A-Za-z0-9](?:[" + SP_CJK + r"]|[*\x01]\*{0,2}\x01*\*{0,3}[" + SP_CJK + r"])))")
SP_STOP = "\x00，。；：！？、,;:!?（）()「」『』｜|"


def _sp_exempt(chunk, before=""):
    """一串英數與 . / @ # 這類符號裡，開頭幾個字不用補空白（信箱、路徑、檔名、網域）；0 是照常判斷。before 是這一串前面那個字。"""
    core = chunk.rstrip(".")
    if not core or core[0] == "@":
        return 0
    if core[0] == "#":  # 數字開頭的色碼與標籤（#4AB897）；只有數字的 #1 是排名，照常判斷
        return len(core) if SP_HASH.match(core) and core.upper() != core.lower() else 0
    if "@" in core:
        return len(core) if SP_MAIL.match(core) else 0
    if "/" in core:
        # 路徑至少要有英文字母（3/31、2027/1/2、24/7 是日期與比例），而且看得出是路徑：
        # / ~ . 開頭、/ 結尾、含 . 或 _，或有兩個以上的 / 而且有一段是三個字以上的小寫字
        # （AI/ML、A/B、iOS/Android、pull/push 是並列的詞）。
        if core.upper() == core.lower():
            return 0
        if core[0] in "/~." or core[-1] == "/" or "." in core or "_" in core:
            return len(core)
        parts = core.split("/", 8)[:8]
        return len(core) if len(parts) > 2 and any(SP_SEGMENT.match(part) for part in parts) else 0
    if "~" in core or "+" in core or "#" in core or "%" in core or ".." in core:
        return 0
    # 檔名與網域：名稱.副檔名（副檔名是字母開頭的 2 到 5 個英數字，全小寫或全大寫；名稱要有字母）。
    # 1.AI、2.GPT 是編號，Mr.Wang 是稱呼，vs.AI 是兩個詞；.env 這類點開頭的檔名要全小寫（.NET 不算）。
    cut = core.rfind(".")
    if cut < 0 or not SP_EXT.match(core, cut + 1):
        return 0
    if cut == 0:
        return len(core) if core[1:].islower() else 0
    stem = core[:cut]
    if stem.upper() == stem.lower():
        # 名稱沒有字母：前面緊貼中文字而且是常見副檔名才是檔名（圖3.png、附件2.pdf）；1.AI、第1.AI 是編號
        return len(core) if before and SP_HAN.match(before) and core[cut + 1:].lower() in SP_FILE_EXT else 0
    if core[cut + 1].isupper() and stem != stem.upper():
        return 0  # 小寫名稱配大寫副檔名（vs.AI）
    return len(core)


def _sp_path_end(masked, end, rooted):
    """路徑的英數那一串到 end：連同後面的中文一起算到哪裡。rooted 是 ~/ ./ ../ / 開頭或網域開頭（整串到空白為止）。"""
    tail = SP_TAIL.match(masked, end).group(0)
    if rooted:
        return end + len(tail.rstrip("."))
    keep = tail.rfind("/") + 1  # 中文那一段後面還有 / 才算路徑的一部分
    named = SP_TAIL_FILE.match(tail, keep)  # 或最後一段有副檔名
    return end + (named.end() if named else keep)


def _sp_path_start(masked, at, floor):
    """at 前面緊貼的路徑段（素材/第3週/）從哪裡開始；沒有跨過任何 / 就回 at。
    只跨過有一側是中文字的 /（3/4、2027/1/2 是日期與比例，AI/ML 是並列的詞）。"""
    floor, lo, start = max(floor, at - SP_BACK), at, at
    while lo > floor:
        ch = masked[lo - 1]
        if ch == "/":
            if not ((lo > 1 and SP_HAN.match(masked[lo - 2])) or (lo < len(masked) and SP_HAN.match(masked[lo]))):
                break
            start = lo - 1
        elif not SP_STEM.match(ch):
            break
        lo -= 1
    return lo if start < at else at


def _sp_masked(text, spans, fill="\x00"):
    """把 spans（(起, 迄)，照起點排好）蓋成等長的 fill。"""
    out, at = [], 0
    for lo, hi in spans:
        if hi <= at:
            continue
        lo = max(lo, at)
        out.append(text[at:lo])
        out.append(fill * (hi - lo))
        at = hi
    out.append(text[at:])
    return "".join(out)


def _sp_word(ch):
    return ch.isascii() and ch.isalnum()


def spacing_points(text, hide=(), allow=(), quote_lines=True, used=None):
    """(蓋掉不算的片段之後的文字, 每一處交界 [(起點, 長度, 該插入空白的位置)])。

    hide：另外不看的 (起, 迄)。allow：放行的片段，整個落在某一次出現裡面的交界不算（片段邊上的交界照算）。
    quote_lines=False：行首的 > 不是引用行（HTML 的文字節點）。
    used 給一個 list 就記下放行掉的 (第幾個片段, 那一次出現的位置)；同一次出現放掉幾個交界都只記一筆。"""
    masked = text.translate(SP_HALF)
    spans, allowed = list(hide), []
    for index, piece in enumerate(allow):
        piece = piece.translate(SP_HALF)
        at = masked.find(piece) if piece else -1
        while at >= 0:
            stop = at + len(piece)
            # 片段開頭或結尾是英數時，不算更長的英數詞裡面的那一次（放行「3堂」不連「13堂」一起放）
            if not ((at and _sp_word(piece[0]) and _sp_word(masked[at - 1]))
                    or (stop < len(masked) and _sp_word(piece[-1]) and _sp_word(masked[stop]))):
                allowed.append((at, stop, index))
            at = masked.find(piece, stop)
    fence = None
    for match in SP_FENCE.finditer(masked):
        if fence is None:
            fence = (match.group(1), match.start())
        elif match.group(1) == fence[0]:
            spans.append((fence[1], match.end()))
            fence = None
    if quote_lines:
        spans.extend(match.span() for match in SP_QUOTE_LINE.finditer(masked))
    if spans:
        masked = _sp_masked(masked, sorted(spans))
    spans, clear = [], []
    for match in SP_SPANS.finditer(masked):
        first = masked[match.start()]
        link = first == "]" or (first == "[" and match.end() - match.start() == 1)
        (clear if link else spans).append(match.span())
    if spans:
        masked = _sp_masked(masked, spans)
    if clear:
        masked = _sp_masked(masked, clear, "\x01")
    spans, done = [], 0
    for match in SP_CHUNK.finditer(masked):
        lo, end, chunk = match.start(), match.end(), match.group(0)
        if lo < done or ("/" not in chunk and "." not in chunk and "@" not in chunk and chunk[0] != "#"):
            continue
        size = _sp_exempt(chunk, masked[lo - 1] if lo else "")
        rooted = SP_ROOT.match(chunk) or (chunk[0] == "/" and not (lo and SP_BEFORE_ROOT.match(masked[lo - 1])))
        if "/" in chunk and (size == len(chunk) or (rooted and not size)):
            hi = _sp_path_end(masked, end, rooted or SP_DOMAIN.match(chunk))
            if not size and hi == end:
                continue  # 只有 ./ ../ / 而後面沒有東西：不是路徑
            if chunk[0] == "/" and not rooted:
                lo = min(lo, _sp_path_start(masked, lo + 1, done))  # 「素材/第3週/img/a.png」：/ 前面的中文路徑段
        elif size:
            hi = lo + size
            if masked[lo] == "." and lo:
                # 「第3章.md」「報告v2.md」：副檔名前面緊貼的中英數字是檔名的一部分
                floor = max(done, lo - 40)
                while lo > floor and SP_STEM.match(masked[lo - 1]):
                    lo -= 1
            if "@" not in chunk and chunk[0] != "#":
                lo = _sp_path_start(masked, lo, done)  # 「素材/第3週/圖1.png」：檔名前面的中文路徑段
        elif (chunk == "/" and lo and SP_HAN.match(masked[lo - 1])
              and (end == len(masked) or masked[end].isspace() or masked[end] in SP_STOP)):
            hi, lo = end, _sp_path_start(masked, end, done)  # 「第3章/」「素材/第3週/」：結尾的 / 是資料夾
        else:
            continue
        spans.append((lo, hi))
        done = hi
    if spans:
        masked = _sp_masked(masked, spans)
    points = []
    for match in SP_GAP.finditer(masked):
        at, stop = match.span(1)
        points.append((at, stop - at, at + 1 if masked[at] > "\u2fff" else stop - 1))
    if allowed and points:
        allowed.sort()
        starts, widest = [], []
        for span in allowed:
            starts.append(span[0])
            widest.append(span if not widest or span[1] > widest[-1][1] else widest[-1])
        kept = []
        for point in points:
            k = _sp_bisect.bisect_right(starts, point[0]) - 1
            if k >= 0 and widest[k][1] >= point[0] + point[1]:
                if used is not None and (not used or used[-1] != (widest[k][2], widest[k][0])):
                    used.append((widest[k][2], widest[k][0]))
            else:
                kept.append(point)
        points = kept
    return masked, points


def spacing_lone_fence(text):
    """落單的 ``` 或 ~~~（沒有成對的那一行）在第幾行；都成對回 0。落單的不當程式碼，後面的字照常檢查。"""
    fence = None
    for match in SP_FENCE.finditer(text):
        if fence is None:
            fence = (match.group(1), match.start())
        elif match.group(1) == fence[0]:
            fence = None
    return text.count("\n", 0, fence[1]) + 1 if fence else 0


def _sp_snippets(text, masked, points):
    found, seen_to, end = [], 0, len(masked)
    for at, size, _ in points:
        if at < seen_to:
            continue
        lo, hi = at, at + size
        while lo > seen_to and at - lo < 5 and not masked[lo - 1].isspace() and masked[lo - 1] not in SP_STOP:
            lo -= 1
        while hi < end and hi - at < 7 and not masked[hi].isspace() and masked[hi] not in SP_STOP:
            hi += 1
        while hi < end and hi - at < 24 and masked[hi].isascii() and masked[hi].isalnum():
            hi += 1  # 把這個英文詞或數字列完，緊接的中文字一起列
        stars = hi
        while stars < end and stars - hi < 3 and masked[stars] == "*":
            stars += 1  # 粗體記號後面緊接的中文字也一起列
        if stars < end and "\u3400" <= masked[stars] <= "\u9fff":
            hi = stars + 1
        found.append((at, text[lo:hi]))
        seen_to = hi
    return found


def spacing_gaps(text, hide=(), allow=(), used=None):
    """[(位置, 前後一小段原文)]：擠在一起的幾個交界（「用AI做圖」）合成一處。used 給一個 list 就記下放行掉的 (第幾個片段, 行號)。"""
    dropped = None if used is None else []
    masked, points = spacing_points(text, hide, allow, True, dropped)
    if dropped:
        used.extend(zip((which for which, _ in dropped), spacing_lines(text, [at for _, at in dropped])))
    return _sp_snippets(text, masked, points)


def spacing_fix(text, hide=(), allow=()):
    """(補好空白的文字, 補了幾處)：只在該報的交界插入一個半形空白，其他字元不動。"""
    points = spacing_points(text, hide, allow)[1]
    out, last = [], 0
    for _, _, cut in points:
        out.append(text[last:cut])
        last = cut
    out.append(text[last:])
    return " ".join(out), len(points)


def spacing_lines(text, offsets):
    """各個位置在第幾行（一次算好，不逐處重數）。"""
    breaks = [match.start() for match in _sp_re.finditer("\n", text)]
    return [_sp_bisect.bisect_left(breaks, offset) + 1 for offset in offsets]


def spacing_listed(spots, joiner="、"):
    """最多列 SP_SHOWN 處，其餘寫「還有 N 處」。"""
    spots = list(spots)
    more = len(spots) - SP_SHOWN
    return joiner.join(spots[:SP_SHOWN]) + (f"…還有 {more} 處" if more > 0 else "")


SP_REASON_MIN = 4  # 放行理由至少幾個字（不算空白與標點）
SP_REASON_EMPTY = frozenset("x xx xxx xxxx ok okay yes no na none null nil todo tbd fixme wip tmp temp test testing asdf asdfg qwer qwert "
                            "abc abcd aaaa same ditto reason why because skip ignore allow pass 同上 待補 待定 待填 待確認 理由 原因 沒有 "
                            "沒有理由 不知道 略 無 測試 隨便 就是這樣 不用 不需要 放行 略過 忽略".split())
SP_REASON_LEAD = ("todo", "tbd", "fixme", "待補", "待定", "待填", "同上")


def spacing_reason_gap(reason):
    """放行理由說不通的原因（空字串是可以）：不算空白與標點至少 SP_REASON_MIN 個字，而且不是 x、ok、TODO、n/a、同上、待補這類佔位詞。"""
    bare = "".join(ch for ch in (reason or "").translate(SP_HALF).lower() if ch.isalnum())
    if not bare:
        return "是空的"
    if bare in SP_REASON_EMPTY or bare.startswith(SP_REASON_LEAD) or len(set(bare)) == 1:
        return f"「{reason.strip()}」只是佔位詞：請寫出這裡為什麼不留空白（例如「產品正式名稱」）"
    if len(bare) < SP_REASON_MIN:
        return f"「{reason.strip()}」太短：至少 {SP_REASON_MIN} 個字，寫出這裡為什麼不留空白（例如「產品正式名稱」）"
    return ""


def spacing_allowances(pairs):
    """放行參數 [(片段, 理由)] → (放行的片段, 說不通的參數)。片段是空的、理由說不通（spacing_reason_gap）、
    片段本身沒有緊貼處（只寫 AI、3）不放行。"""
    fine, wrong = [], []
    for piece, reason in pairs:
        if not (piece and piece.strip()):
            wrong.append("放行參數沒有寫片段")
        elif not (reason and reason.strip()):
            wrong.append(f"「{piece}」的放行理由是空的")
        elif not spacing_points(piece)[1]:
            wrong.append(f"「{piece}」太短：片段要照檢查訊息列出的那一處寫，至少含交界兩側各一個字（例如「用AI」），只寫「AI」「3」不放行")
        elif spacing_reason_gap(reason):
            wrong.append(f"「{piece}」的放行理由{spacing_reason_gap(reason)}")
        else:
            fine.append(piece)
    return fine, wrong


def spacing_allowed(pieces, used):
    """每個放行片段放掉幾處（片段出現而且真的放掉交界的地方，一次出現算一處）、在哪：[(片段, 幾處, 「第 3、7 行」或空字串)]。
    used 是 spacing_gaps／spacing_html_scan 記下的 (第幾個片段, 行號)。"""
    out = []
    for index, piece in enumerate(pieces):
        lines = [line for which, line in used if which == index]
        shown = sorted(set(lines))
        out.append((piece, len(lines), "第 " + "、".join(str(line) for line in shown[:SP_SHOWN]) + " 行" if shown else ""))
    return out
# ==== spacing-core:text end ====


def _shown_texts(slide):
    """(the field it is in, the text) for the words a page shows: visible_text, and the text of overlay_blocks."""
    blocks = slide.get("overlay_blocks")
    return [("visible_text", text) for text in words(slide.get("visible_text"))] + [
        (f"overlay_blocks[{index}].text", str(block.get("text") or ""))
        for index, block in enumerate(blocks if isinstance(blocks, list) else []) if isinstance(block, dict)]


def spacing_remarks(slide, allow=(), used=None):
    """Words a page shows (visible_text, and the text of overlay_blocks) with no space between Chinese and Latin letters or digits.
    The picture brief and the prompt are not looked at: those are written for the image engine. An error since 2027-01-02:
    validate_spec.py --fix-spacing adds the spaces, --allow-spacing PIECE REASON lets one piece stand.
    used: a list that receives (index of the allowed piece, page) for every place an allowed piece let through."""
    found = []
    for _, text in _shown_texts(slide):
        let = None if used is None else []
        found += [piece.replace("\n", " ") for _, piece in spacing_gaps(text, (), allow, let)]
        if let:
            used.extend((which, slide.get("page")) for which, _ in let)
    found = list(dict.fromkeys(found))
    if not found:
        return []
    return [f"{len(found)} place(s) where a Chinese character stands right against a Latin letter or a digit: {spacing_listed(found, ' / ')}; "
            "leave one half-width space between them (用 AI 做、第 3 章): run validate_spec.py with --fix-spacing to add them, "
            "or, for words the user gave to keep as written, pass --allow-spacing PIECE REASON (the piece as listed here)"]


def spacing_suggestions(data, allow=()):
    """[(page, field, as written, with the spaces)] for every shown text that needs a space: what to change by hand."""
    slides = data.get("slides") if isinstance(data, dict) else None
    out = []
    for slide in slides if isinstance(slides, list) else []:
        if isinstance(slide, dict):
            for field, text in _shown_texts(slide):
                fixed, count = spacing_fix(text, (), allow)
                if count:
                    out.append((slide.get("page"), field, text, fixed))
    return out


_SPEC_KEY = re.compile(r"(?P<lead>[ \t]*(?:-[ \t]+)*)(?P<key>[A-Za-z_][A-Za-z0-9_]*)[ \t]*:(?=[ \t]|$)")
_SPEC_FLOW_TEXT = re.compile(r"[{,][ \t]*[\"']?text[\"']?[ \t]*:")
_SPEC_COMMENT = re.compile(r"[ \t]#")


def _value_end(body, start):
    """Where the value on this line stops: at a trailing comment ( # after closed quotes), else the end of the line."""
    for match in _SPEC_COMMENT.finditer(body, start):
        before = body[start:match.start()]
        if before.count('"') % 2 == 0 and before.count("'") % 2 == 0:
            return match.start()
    return len(body)


def spec_text_fixed(raw, allow=()):
    """(the spec text with the spaces added, how many): only inside the values of visible_text and of text under overlay_blocks,
    found by indentation in the text as written, so every other byte stays. The caller checks the result by reading it as YAML."""
    keep, offset = [], 0          # (from, to) spans that may change
    region = None                 # indentation of the key whose value we are in
    overlay = None                # indentation of overlay_blocks while inside it
    for line in raw.splitlines(True):
        body = line.rstrip("\r\n")
        indent = len(body) - len(body.lstrip(" "))
        blank, comment = not body.strip(), body.lstrip().startswith("#")
        if region is not None and not blank:
            inside = indent > region or (indent == region and body.lstrip().startswith("- "))
            if inside and not comment:
                keep.append((offset, offset + _value_end(body, 0)))
            elif not inside:
                region = None
        if region is None and not blank and not comment:
            if overlay is not None and indent <= overlay and not (indent == overlay and body.lstrip().startswith("- ")):
                overlay = None
            match = _SPEC_KEY.match(body)
            if match and match.group("key") == "overlay_blocks":
                overlay = len(match.group("lead"))
            elif match and (match.group("key") == "visible_text" or (match.group("key") == "text" and overlay is not None)):
                region = len(match.group("lead"))
                keep.append((offset + match.end(), offset + _value_end(body, match.end())))
            elif overlay is not None:          # - {type: body, text: "..."} written on one line
                flow = _SPEC_FLOW_TEXT.search(body)
                if flow:
                    keep.append((offset + flow.end(), offset + _value_end(body, flow.end())))
        offset += len(line)
    hide, at = [], 0
    for start, end in keep:
        hide.append((at, start))
        at = end
    hide.append((at, len(raw)))
    return spacing_fix(raw, hide, allow)


def _with_spaces(data, allow):
    """The spec as it should read after the fix: the same data with spacing_fix() on each shown text."""
    def mend(value):
        if isinstance(value, dict):
            return {key: mend(item) for key, item in value.items()}
        if isinstance(value, list):
            return [mend(item) for item in value]
        return spacing_fix(value, (), allow)[0] if isinstance(value, str) else value
    out = dict(data)
    out["slides"] = []
    for slide in data.get("slides") or []:
        if isinstance(slide, dict):
            slide = dict(slide)
            if "visible_text" in slide:
                slide["visible_text"] = mend(slide["visible_text"])
            if isinstance(slide.get("overlay_blocks"), list):
                slide["overlay_blocks"] = [dict(block, text=mend(block["text"])) if isinstance(block, dict) and "text" in block else block
                                           for block in slide["overlay_blocks"]]
        out["slides"].append(slide)
    return out


def fix_spec_spacing(path, allow=()):
    """Add the missing spaces to the spec file in place. (how many were added, lines to print). The file is written only
    when reading the new text gives exactly the old data with the spaces added; otherwise it is left alone and the lines
    say what to change by hand."""
    path = Path(path)
    data, problem = read_spec(path)
    if problem or not isinstance(data, dict) or not isinstance(data.get("slides"), list):
        return 0, ["--fix-spacing: the spec cannot be read as a deck yet; nothing was changed"]
    wanted = spacing_suggestions(data, allow)
    if not wanted:
        return 0, ["--fix-spacing: 補了 0 處半形空白 (nothing to add)"]
    raw = path.read_bytes().decode("utf-8")
    fixed, count = spec_text_fixed(raw, allow)
    with tempfile.TemporaryDirectory() as folder:      # read the new text back before the spec itself is touched
        trial = Path(folder) / path.name
        trial.write_bytes(fixed.encode("utf-8"))
        again, problem = read_spec(trial)
    if not problem and again == _with_spaces(data, allow):
        path.write_bytes(fixed.encode("utf-8"))
        return count, [f"--fix-spacing: 補了 {count} 處半形空白 in {path.name} (only spaces were added; every other byte is as it was)"]
    return 0, ["--fix-spacing: these words could not be changed safely in the file as written (quoting or layout); nothing was changed. "
               "Change them by hand:"] + [f"  page {page} {field}: {before!r} -> {after!r}" for page, field, before, after in wanted]


def add_spacing_arguments(parser):
    parser.add_argument("--fix-spacing", action="store_true",
                        help="add the missing half-width spaces to visible_text and overlay_blocks text in the spec file, then validate")
    parser.add_argument("--allow-spacing", nargs=2, action="append", default=[], metavar=("PIECE", "REASON"),
                        help="let the gaps inside this piece stand without spaces; the piece must hold a gap and the reason "
                             "may not be empty (repeatable)")


def spacing_allowance_args(args):
    """(pieces to let stand, errors for allowances without a piece, a gap in it or a reason, lines to print)."""
    fine, wrong = spacing_allowances([tuple(pair) for pair in args.allow_spacing])
    reasons = [reason.strip() for piece, reason in args.allow_spacing if not spacing_allowances([(piece, reason)])[1]]
    return fine, [f"--allow-spacing: {message}" for message in wrong], [
        f"spacing allowed: {piece!r} ({reason})" for piece, reason in zip(fine, reasons)]


def spacing_allowance_lines(allow, used):
    """One line for each allowed piece: how many places it let through and on which pages; used is what spacing_remarks() noted."""
    lines = []
    for piece, count, where in spacing_allowed(list(allow), used):
        pages = where.replace("第 ", "").replace(" 行", "").replace("、", ", ")
        lines.append(f"spacing allowed: {piece!r} let {count} place(s) through on page {pages}" if count else
                     f"spacing allowed: {piece!r} matched nothing; write the piece as the INVALID line lists it")
    return lines


# ---- files

def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def pictures_folder(spec, spec_path, given=None):
    """(the folder with the pages' pictures, why it cannot be used). The spec's own output says which folder it is, so that
    another deck's page_01.png is never taken for this one's."""
    named = _output_folders(spec)
    if len(named) > 1:
        return None, f"the pages put their pictures in different folders ({', '.join(named)}); one deck keeps them in one folder, correct output"
    base = Path(spec_path).parent
    if not named:   # only file names
        return given or base / "slides" / "images", None
    wanted = Path(named[0]).expanduser()
    if given is None:
        return base / wanted, None
    given, tail = Path(given), wanted.parts
    if any(_same_place(given, start / wanted) for start in (base, Path.cwd())):
        return given, None
    real = given.resolve()
    if not wanted.is_absolute() and real.parts[-len(tail):] == tail and real.parents[len(tail) - 1] in Path(spec_path).resolve().parents:
        return given, None   # the spec lies deeper in the same project
    return None, (f"the spec puts its pictures in {wanted}, not in {given}, which may hold another deck; "
                  "give the folder the spec names, or correct output in the spec")


def _output_folders(spec):
    """The folders the pages' output names, without the pages that give only a file name."""
    slides = spec.get("slides") if isinstance(spec.get("slides"), list) else []
    return sorted({str(Path(slide["output"].strip()).parent) for slide in slides
                   if isinstance(slide, dict) and isinstance(slide.get("output"), str) and slide["output"].strip()} - {"."})


def _same_place(one, other):
    try:
        return os.path.samefile(one, other)
    except OSError:
        return one.resolve() == other.resolve()


def find_reference(value, spec, spec_path, folder):
    """The golden sample file: next to the spec or in the working folder; in the images folder only when the spec gives no
    folder for it, or the same one as for its pages (another deck has a page_02.png too)."""
    given = Path(str(value)).expanduser()
    candidates = [given] if given.is_absolute() else [spec_path.parent / given, Path.cwd() / given]
    if str(given.parent) in [".", *_output_folders(spec)]:
        candidates.append(folder / given.name)
    return next((candidate for candidate in candidates if candidate.is_file()), None)


SHRINK = "make it 3840 px wide and write its AI image record again"


def look_at(path):
    """What the checks need from one picture, or why it cannot be read. Decodes all of it: a file cut short still has a
    good header."""
    if not path.is_file():
        return None, "is not a file"
    try:
        digest = sha256(path)
        stored = whole_picture.read(path)
        image = whole_picture.upright(stored)
        size, pixels = image.size, whole_picture.rgb(image)
    except whole_picture.TooLarge as error:
        return None, f"is too large ({error}); {SHRINK}"
    except (OSError, ValueError, whole_picture.Broken) as error:
        return None, f"cannot be read ({error})"
    return {"size": size, "stored": stored.size, "sha": digest, "pixels": hashlib.sha256(pixels.tobytes()).hexdigest(),
            "small": pixels.convert("L").resize((64, 36))}, None


def read_record(path):
    """(the AI image record, None) or ({}, why not)."""
    if not path.is_file():
        return {}, "missing"
    try:
        record = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError, RecursionError):
        return {}, "invalid"
    return (record, None) if isinstance(record, dict) else ({}, "invalid")


def references(record):
    """(sha256 values, file names) of the reference pictures a record lists."""
    listed = record.get("references")
    listed = [ref for ref in listed if isinstance(ref, dict)] if isinstance(listed, list) else []
    return ({ref["sha256"] for ref in listed if isinstance(ref.get("sha256"), str)}, {Path(str(ref.get("file", ""))).name for ref in listed})


# ---- the pages against each other, their records and the golden sample

def picture_twins(looks, slides, records, sample, baked):
    """Pages that show one picture: errors as (page files to look at, text about the first), warnings as (page file, text),
    and the pages holding the sample's picture. sample: {name, page, sha, pixels} or None."""
    errors, warnings = [], []

    def alike(name, other):
        return same_words(slides[name].get("visible_text"), slides[other].get("visible_text"))

    def is_sample(name):
        return sample and (looks[name]["sha"] == sample["sha"] or looks[name]["pixels"] == sample["pixels"])

    def drawn_with_itself(name):
        """The record says this very picture was attached as a reference: the reference was saved, not the result."""
        return looks[name]["sha"] in references(records[name][0])[0]

    # The page the sample was taken from may hold its picture: the sample file itself, or the first page not drawn with it.
    copies = [name for name in looks if is_sample(name)]
    owner = sample["page"] if sample and sample["page"] in looks else next(
        (name for name in copies if sample["sha"] not in references(records[name][0])[0]), None)
    look_first = "look which of the two it belongs to and redraw the other"
    for name in copies:
        if name == owner:
            continue
        if owner and alike(name, owner):
            warnings.append((name, f"the same picture as the golden sample {sample['name']}; fine only when both pages are meant to look alike"))
        elif sample["sha"] in references(records[name][0])[0]:
            errors.append(([name], f"the golden sample {sample['name']} itself was saved as this page; draw the page "
                                   "(a plate page that is meant to share it: record it without --ref)"))
        elif not baked:
            warnings.append((name, f"the same picture as the golden sample {sample['name']}; fine only when both pages are meant to look alike"))
        else:
            errors.append(([name, owner], f"the same picture as the golden sample {sample['name']} (a duplicate page); {look_first}"))
    seen = []
    for name in looks:
        if name in copies and name != owner:
            continue
        exact = [other for other in seen if looks[name]["pixels"] == looks[other]["pixels"]]
        differ = next((other for other in exact if not alike(name, other)), None)
        near = None if exact else next((other for other in seen if _difference(looks[name], looks[other]) < NEAR_COPY), None)
        if name != owner and drawn_with_itself(name):
            errors.append(([name], "one of its own reference pictures was saved as this page; draw the page"))
        elif baked and differ:
            errors.append(([name, differ], f"the same picture as {differ}, but the spec gives the two pages different words; {look_first}"))
        elif exact:
            warnings.append((name, f"the same picture as {exact[0]}; fine only when both pages are meant to look alike"))
        elif near:
            warnings.append((name, f"almost the same picture as {near}; compare the two pages"))
        seen.append(name)
    return errors, warnings, copies


def _difference(one, other):
    from PIL import ImageChops, ImageStat
    return ImageStat.Stat(ImageChops.difference(one["small"], other["small"])).mean[0]


def sample_problems(looks, records, sample, copies):
    """Pages (file, text) whose AI record does not show the current golden sample among its reference pictures."""
    problems = []
    for name, look in looks.items():
        if name in copies:
            continue
        record, problem = records[name]
        if problem == "missing":
            problems.append((name, f"no AI image record ({name}.ai.json), so nothing shows the golden sample was attached"))
            continue
        if problem:
            problems.append((name, f"{name}.ai.json is not a valid record"))
            continue
        renamed, stale = not same_name(record.get("image"), name), record.get("sha256") != look["sha"]
        if renamed:
            problems.append((name, f"the record names {record.get('image')!r}, not {name!r}; after renaming a picture, "
                                   "rewrite its record (image-generator ai_image_record.py write)"))
        if stale:
            problems.append((name, "the record is stale (its sha256 belongs to another picture); "
                                   "the picture was redrawn or replaced without rewriting its record"))
        shas, files = references(record)
        if renamed or stale or sample["sha"] in shas:
            continue
        problems.append((name, f"drawn with an older version of the golden sample {sample['name']}; redraw it with the current sample"
                         if Path(sample["name"]).name in files else f"the golden sample {sample['name']} was not attached as a reference image"))
    return problems


def prompt_remarks(looks, slides, records, spec, baked):
    """How the recorded prompts differ from the spec as it is now: errors as (page files, text), warnings as text.
    Broken or stale records are the other checks' work."""
    errors, remarks, engines, silent, lost, briefs = [], [], {}, [], {}, {}
    design = words(spec.get("design_system"))
    for name, slide in slides.items():
        record, problem = records.get(name, ({}, "missing"))
        prompt, engine = record.get("prompt"), record.get("engine")
        if problem or name not in looks or record.get("sha256") != looks[name]["sha"]:
            continue
        if isinstance(engine, str):
            engines.setdefault(engine, []).append(name)
        if not isinstance(prompt, str) or not prompt.strip():
            continue
        wanted, brief = words(slide.get("visible_text")), words(slide.get("visual")) or words(slide.get("visual_intent"))
        sent = flat(prompt)
        layout = slide.get("layout").get("id") if isinstance(slide.get("layout"), dict) else None
        if baked:
            quoted = "\n".join(_quoted(prompt, wanted))
            # a label A is looked for in the quotes: "A calm desk" has one of its own
            absent = [text for text in wanted if any(
                not pattern(line).search(quoted if quoted and re.fullmatch("[A-Za-z0-9]", plain(line)) else sent) for line in lines_of([text]))]
            dropped = dropped_words(prompt, wanted, brief + design)
            if wanted:
                lost[name] = words_lost(prompt, wanted, brief + design)
            if lost.get(name) == "all":
                errors.append(([name], f"the recorded prompt has none of the words this page has now ({' / '.join(wanted)})"
                               + (f", it draws {' / '.join(dropped)}" if dropped else "") + "; this is another page's or deck's picture, or all its "
                               "words changed after it was drawn. Draw the page again (references/gates-and-redo.md)"))
                continue
            if absent:
                remarks.append(f"{name}: the recorded prompt does not have these words of the spec: {' / '.join(absent)}; the spec "
                               "changed after the page was drawn, or the prompt left them out. Read the picture; redraw it if the words differ")
            if dropped:
                remarks.append(f"{name}: the recorded prompt still draws words the spec does not have: {' / '.join(dropped)}. "
                               "Read the picture; redraw it if the words differ")
            if wanted and not ROUNDED.search(without_quotes(prompt, wanted)):
                remarks.append(f"{name}: the recorded prompt never asks for rounded lettering (references/prompting.md)")
        has_layout = isinstance(layout, str) and layout.replace("_", "").casefold() in re.sub(r"[_-]", "", plain(prompt)).casefold()
        has_brief = bool(brief) and all(pattern(line).search(sent) for line in lines_of(brief))
        if brief:
            briefs[name] = (None if has_brief else " ".join(brief), without_quotes(prompt, wanted))
        if has_layout != has_brief and layout and brief:
            missing = f"layout {layout}" if not has_layout else "the picture brief (visual) as it is written now"
            remarks.append(f"{name}: the recorded prompt does not have {missing}; the page was drawn from an earlier version of the spec, "
                           "or the prompt left it out. Compare the picture with the spec")
        elif layout and brief and not has_layout:
            silent.append(name)
    if len(lost) > 1 and all(lost.values()):   # each page may only look like a small change; all of them together are another deck
        others = [name for name in lost if lost[name] != "all"]
        if others:
            errors.append((others, "no recorded prompt of this deck has the words its page has now; these look like another deck's pictures, "
                                   "or every page was rewritten after it was drawn. Draw them again (references/gates-and-redo.md)"))
    if not baked and other_pictures(briefs):
        errors.append((list(briefs), "no recorded prompt of this deck asks for the picture its page asks for now (visual); these look like another "
                                     "deck's pictures, or every visual was rewritten after they were drawn (references/gates-and-redo.md)"))
    elif silent:
        remarks.append(f"{', '.join(silent)}: the recorded prompt has neither layout.id nor visual of the spec, so a page that was not redrawn "
                       "after one of them changed cannot be told; compare these pages with the spec (references/prompting.md)")
    if len(engines) > 1:
        remarks.append("pages come from different engines, compare their style side by side: "
                       + "; ".join(f"{engine} {', '.join(names)}" for engine, names in sorted(engines.items())))
    return errors, remarks


def _quoted(prompt, known):
    """What the prompt has in quotes, without field names such as "title":. known only helps to find where a quote ends."""
    text = flat(prompt)
    covered = _cover(text, known)
    return [text[quote.start(quote.lastindex):quote.end(quote.lastindex)] for quote in QUOTED.finditer(covered)
            if not re.match(r"\s*:", covered[quote.end():])]


def words_lost(prompt, wanted, other):
    """"" when a line of the page's words is in the prompt, "changed" when only something like one is (設計先有語法 for
    設計先有語法嗎), "all" when there is nothing like them. Punctuation, line breaks and case do not matter here."""
    text = flat(prompt)
    joined, lines = bare(prompt), lines_of(wanted)
    in_pieces = bare("".join(_quoted(prompt, wanted)))   # first line 「春天」, second line 「來了」
    if any(pattern(line).search(text) or len(bare(line)) > 1 and (bare(line) in joined or bare(line) in in_pieces) for line in lines):
        return ""
    covered = _cover(text, other)
    drawn = [quote[quote.lastindex] for quote in QUOTED.finditer(covered) if not re.match(r"\s*:", covered[quote.end():])]
    drawn = [part for part in drawn or re.split(r"[\n。；;、,，:：/|]", covered) if not FIELD.fullmatch(part.strip())]
    return "changed" if any(_alike(bare(line), bare(part)) for line in lines for part in drawn) else "all"


def _alike(one, other):
    """Whether two short texts share at least half of their characters in runs of two or more."""
    if min(len(one), len(other)) < 3 or max(len(one), len(other)) > 200:
        return False
    runs = difflib.SequenceMatcher(None, one, other, autojunk=False).get_matching_blocks()
    return 2 * sum(run.size for run in runs if run.size > 1) >= 0.5 * (len(one) + len(other))


def _content(text):
    """The words of a description that can be compared: Latin words of four letters and more, pairs of Chinese characters."""
    text = flat(text).casefold()
    pairs = {run[at:at + 2] for run in re.findall(r"[\u3040-\u9fff]+", text) for at in range(len(run) - 1)}
    return set(re.findall(r"[a-z]{4,}", text)), pairs


def other_pictures(briefs):
    """Whether not one page of a deck was drawn for its brief. briefs: page -> (the brief, None when the prompt has it word
    for word; the prompt without quoted words). Only said when it can be told on every page: the prompts describe their
    pictures in the language of the brief and share too few of its words. What most prompts say alike is no description.
    A prompt that names its layout.id follows references/prompting.md, so it should have the brief as it is written (with
    40% of its words it may be a shorter version); of any other prompt only a description in other words can be asked."""
    if len({brief for brief, _ in briefs.values()}) < 2 or any(brief is None for brief, _ in briefs.values()):
        return False
    # the layout and where its parts go say nothing about the picture, and may be in another language than the brief
    layouts = re.compile("(?:" + "|".join(name.replace("_", "[_ -]?") for name in LAYOUTS) + r")[^\n。]*?(?=\n|。|\.\s|$)", re.I)
    prompts = {name: _content(layouts.sub(" ", prompt)) for name, (_, prompt) in briefs.items()}

    def special(name, script):
        others = [prompts[other][script] for other in prompts if briefs[other][0] != briefs[name][0]]
        return sum(sum(word in other for other in others) * 2 < len(others) for word in prompts[name][script])

    for name, (brief, prompt) in briefs.items():
        own = _content(brief)
        script = 0 if len(own[0]) * 2 >= len(own[1]) else 1
        follows = any(layout in prompt for layout in LAYOUTS)
        said, else_said = special(name, script), special(name, 1 - script) * (0.5, 2)[script]   # a word is worth two pairs
        # a description in two languages may be a translation of the brief; a prompt that follows the rules has the brief itself
        described = said >= (4, 7)[script] and said >= 1.5 * else_said if follows else said >= max(3, 2 * else_said)
        shared = len(own[script] & prompts[name][script]) / max(1, len(own[script]))
        if not own[script] or not described or shared >= (0.4 if follows else 1 / 3):
            return False
    return True


def _cover(text, known):
    """text with every known line of words blanked out (NUL)."""
    for line in sorted({plain(line) for line in lines_of(known)}, key=len, reverse=True):
        text = pattern(line).sub(lambda found: "\0" * len(found[0]), text)
    return text


def without_quotes(prompt, wanted):
    """The prompt without what is in quotes: 圓周率 in a title does not ask for round letters. The words are blanked out only
    to find where the quotes end (a title may hold some itself)."""
    text = flat(prompt)
    for quote in QUOTED.finditer(_cover(text, wanted)):
        text = text[:quote.start()] + " " * len(quote[0]) + text[quote.end():]
    return text


def dropped_words(prompt, wanted, other):
    """Quoted words of the prompt that the page no longer has. Only what is in quotes is drawn (references/prompting.md)."""
    text, found = flat(prompt), []
    covered, banned_to = _cover(text, wanted + other), None
    for quote in QUOTED.finditer(covered):
        group = quote.lastindex
        inside, start = quote[group], quote.start()
        listed_on = banned_to is not None and re.fullmatch(r"(?:[\s、,，/|和與或及]|and|or)*", covered[banned_to:start])
        if listed_on or FORBIDDEN.search(covered[max(0, start - 30):start]):   # 不要「浮水印」、「螢幕」
            banned_to = quote.end()
            continue
        if not any(unicodedata.category(ch)[0] in "LNS" or ch in "?!" for ch in inside if ch != "\0"):
            continue
        original = text[quote.start(group):quote.end(group)]
        line = covered[covered.rfind("\n", 0, start) + 1:(covered.find("\n", start) + 1 or len(covered) + 1) - 1]
        drawn_here = any("\0" in other[other.lastindex] for other in QUOTED.finditer(line))
        if group > 2 and (re.match(r"\s*:", covered[quote.end():])   # the key of {"title": "..."}
                          or not drawn_here and not re.search(r"[\u3040-\u9fff\uac00-\ud7af]", original)):   # "glossy" in a remark
            continue
        found.append(original.strip())
    return list(dict.fromkeys(found))


# the words prompt_remarks() names, for the kind of remark below that would say them again
NAMED = {"missing": re.compile(r"does not have these words of the spec: (.*); the spec changed after the page", re.S),
         "extra": re.compile(r"still draws words the spec does not have: (.*)\. Read the picture; redraw", re.S)}


def picture_remarks(slides, files, records, baked, said):
    """What the words read in the pictures say against the spec. said: the remarks already made, so that nothing is said twice."""
    pages = {name: (slide.get("page"), files[name], lines_of(words(slide.get("visible_text"))) if baked else [],
                    str(records[name][0].get("prompt") or "")) for name, slide in slides.items()}
    found, remarks = picture_words.remarks(pages), []
    for kind, name, text in found:
        about = [line for line in said if f", {name}, " in f", {line.split(': ')[0]}, "]   # one line may name several pages
        named = [match[1] for match in map(NAMED[kind].search, about) if match] if kind in NAMED else []
        if kind == "missing":
            before = {picture_words.letters(line) for line in lines_of(part for each in named for part in each.split(" / "))}
        else:   # labels side by side may be read as one line
            before = "".join(map(picture_words.letters, named))
        known = lambda line: picture_words.letters(line) in before
        if kind == "page":
            remarks.append(f"{name}: the words in the picture are those of page {pages[text][0]} ({text}), not of this page; look whether the pictures were mixed up")
        elif kind == "none":
            if not any("has none of the words" in line or "no recorded prompt of this deck" in line for line in about):
                remarks.append(f"{name}: none of this page's words can be read in the picture" + (f", it says: {text}" if text else "")
                               + ". Compare it with the spec; draw it again if they are not there")
        elif not baked:
            remarks.append(f"{name}: the plate seems to have words in it: {text}. A plate has none, they come from overlay_blocks; draw it again if they are there")
        elif not all(map(known, text.split(" / "))):
            text = " / ".join(line for line in text.split(" / ") if not known(line))
            remarks.append(f"{name}: not found in the picture: {text}. Read it; draw it again if the words are not there" if kind == "missing" else
                           f"{name}: the picture also says: {text}, which the spec does not have. Read it; draw it again if it says so")
    return remarks


def merged(remarks, names):
    """One line for the pages that get the same remark."""
    lines = {}
    for remark in remarks:
        name, _, text = remark.partition(": ")
        page = name in names and bool(text)
        lines.setdefault(text if page else remark, []).append(name if page else None)
    return [text if pages[0] is None else f"{', '.join(pages)}: {text}" for text, pages in lines.items()]


# ---- the command

def verify(argv=None):
    parser = argparse.ArgumentParser(description="Check the generated slide images against spec.yaml before packaging.")
    parser.add_argument("--spec", required=True)
    parser.add_argument("--images-dir", required=True)
    parser.add_argument("--ratio-tolerance", type=float, default=0.01)
    parser.add_argument("--allow-missing-style-ref", action="store_true",
                        help="pages drawn without the golden sample become warnings (only for an engine that cannot take a "
                             "reference image, after the user agreed; say so in the delivery report)")
    parser.add_argument("--no-ocr", action="store_true",
                        help="do not read the words in the pictures (macOS does it on this computer; it only gives warnings)")
    args = parser.parse_args(argv)
    spec_path = Path(args.spec)
    spec, problem = read_spec(spec_path)
    if not problem and not isinstance(spec, dict):
        problem = f"{spec_path} is not a YAML mapping (run validate_spec.py first)"
    if not problem and (not isinstance(spec.get("slides"), list) or not spec["slides"]):
        problem = "slides must be a non-empty list (run validate_spec.py first)"
    folder = None
    if not problem:
        folder, problem = pictures_folder(spec, spec_path, Path(args.images_dir))
    if not problem and not folder.is_dir():
        problem = f"images folder not found: {folder}"
    if problem:
        print(f"INVALID\n- {problem}")
        return 1

    deck = spec.get("deck") if isinstance(spec.get("deck"), dict) else {}
    baked = deck.get("output_mode") != "plate"
    errors, warnings, unfinished = [], [], []   # unfinished: the pages to draw, redraw or record again
    listing = sorted(path.name for path in folder.iterdir())
    expected_names, on_disk, looks, slides = [], {}, {}, {}

    def fault(name, text):
        errors.append(f"{name}: {text}")
        unfinished.append(name)

    for index, slide in enumerate(spec["slides"], 1):
        if not isinstance(slide, dict) or not isinstance(slide.get("output"), str) or not slide["output"].strip():
            errors.append(f"slides[{index}]: output must be a file path written as text (run validate_spec.py first)")
            continue
        expected = Path(slide["output"].strip()).name
        expected_names.append(expected)
        actual = expected if expected in listing else next((name for name in listing if same_name(name, expected)), None)
        if actual is None:
            errors.append(f"missing {expected}")
            unfinished.append(expected)
            continue
        on_disk[expected] = actual
        if actual != expected:
            remark = f"on the disk it is called {actual} (another case or character form); rename the picture and its record to {expected}"
            if (folder / expected).exists():   # macOS and Windows find it all the same
                warnings.append(f"{expected}: {remark}")
            else:
                fault(expected, remark)
        look, why = look_at(folder / actual)
        if why:
            fault(expected, why if why.endswith(SHRINK) else f"{why}; draw this page again")
            continue
        looks[expected], slides[expected] = look, slide
        width, height = look["size"]
        print(f"{expected}: {width}x{height} ratio={width / height:.4f}")
        if abs(width / height - RATIO) > args.ratio_tolerance:
            turned = (" after it is turned the way its orientation note says (how the phone was held); file information shows "
                      f"{look['stored'][0]}x{look['stored'][1]}, the size before turning") if look["stored"] != look["size"] else ""
            fault(expected, f"ratio {width / height:.4f} is not 16:9{turned}")
        if width < TOO_NARROW:
            fault(expected, f"only {width} px wide, too small for a slide; draw it again at 1920x1080")
        elif width < MIN_WIDTH:
            warnings.append(f"{expected}: only {width} px wide, it will look blurred on a full slide (1920x1080 is the usual size)")
    if any(same_name(name, other) for index, name in enumerate(expected_names) for other in expected_names[:index]):
        errors.append("spec lists the same output file name more than once")
    errors += [f"extra {name}: not in the spec; move rejected versions to a rejected/ folder" for name in listing
               if Path(name).suffix.lower() in IMAGE_SUFFIXES and not name.startswith("._") and name not in on_disk.values()
               and (folder / name).is_file()]

    records = {name: read_record(folder / next((other for other in listing if same_name(other, f"{name}.ai.json")), f"{name}.ai.json"))
               for name in looks}
    locked = deck.get("style_lock", "golden_sample") == "golden_sample"
    sample, style_problems = (golden_sample(spec, spec_path, folder, on_disk) if locked else (None, []))
    twin_errors, twin_warnings, copies = picture_twins(looks, slides, records, sample, baked)
    prompt_errors, prompt_warnings = prompt_remarks(looks, slides, records, spec, baked)
    for names, text in twin_errors:
        errors.append(f"{names[0]}: {text}")
        unfinished += names
    for names, text in prompt_errors:
        errors.append(f"{', '.join(names)}: {text}")
        unfinished += names
    warnings += [f"{name}: {text}" for name, text in twin_warnings]
    if sample:
        style_problems += sample_problems(looks, records, sample, copies)
    for name, text in style_problems:
        text = f"{name}: {text}" if name else text
        if args.allow_missing_style_ref:
            warnings.append(f"{text} (allowed by --allow-missing-style-ref; report it)")
        else:
            errors.append(text)
            unfinished.append(name)
    warnings += prompt_warnings
    if looks and not args.no_ocr:
        try:
            warnings += picture_remarks(slides, {name: folder / on_disk[name] for name in slides}, records, baked, errors + warnings)
        except Exception as error:   # a help, not a gate: whatever goes wrong in it, what was found so far is said
            why = str(error) if isinstance(error, picture_words.CannotRead) else f"{type(error).__name__}: {error}"
            warnings.append(f"the words in the pictures were not read ({why}); compare every picture with the spec by eye")
    for warning in merged(warnings, expected_names):
        print(f"WARN {warning}")

    if errors:
        print("INVALID")
        for error in errors:
            print(f"- {error}")
        if any("older version of the golden sample" in error for error in errors):
            print("Only the words on the sample page changed, not the look? Keep the earlier sample as its own file and point "
                  "style_reference to it; then only that page is redrawn (references/gates-and-redo.md).")
        if sample and sample["page"] is None and any("golden sample" in error for error in errors) and any(
                same_name(name, Path(sample["name"]).name) for name in expected_names):
            print(f"style_reference is {sample['name']}, not this deck's own {Path(sample['name']).name}. When output was changed for a second "
                  "deck, change style_reference too.")
        todo = [name for name in dict.fromkeys(expected_names) if name in unfinished]
        if todo:
            print(f"pages that need work: {', '.join(todo)} ({len(todo)} of {len(expected_names)}"
                  + ("; leave the others as they are)" if len(todo) < len(expected_names) else ")"))
        return 1
    print(f"VALID: exactly the {len(expected_names)} planned images exist and match the target ratio"
          + ("; every page other than the golden sample was drawn with it" if locked and not style_problems else ""))
    return 0


def golden_sample(spec, spec_path, folder, on_disk):
    """({name (as the spec writes it when it is not one of the pages), page (when it is one), sha, pixels}, []) or (None, [(None, why)])."""
    design = spec.get("design_system") if isinstance(spec.get("design_system"), dict) else {}
    value = str(design.get("style_reference") or "").strip()
    if not value:
        return None, [(None, "style_lock golden_sample needs design_system.style_reference (the approved sample's path)")]
    path = find_reference(value, spec, spec_path, folder)
    if path is None:
        return None, [(None, f"golden sample not found: {value} (looked next to the spec and in the working folder)")]
    look, why = look_at(path)
    if why:
        return None, [(None, f"golden sample {value} {why}")]
    page = next((name for name, actual in on_disk.items() if _same_place(folder / actual, path)), None)
    return {"name": page or value, "page": page, "sha": look["sha"], "pixels": look["pixels"]}, []
AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_IMAGE_DECK_CHECKS_PY_02B61F4C58

# soil-image-deck/scripts/make_deck.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/make_deck.py")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/make_deck.py" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_MAKE_DECK_PY_65371E5246'
#!/usr/bin/env python3
"""依序跑完一份圖像簡報的每一關，哪一關沒過就停在那裡，後面的不跑。

  spec     validate_spec.py；plate 另外先查可編輯字的字型、顏色、位置與放不放得下（這時還不需要任何圖）
  images   verify_images.py 與 image-generator 的 ai_image_record.py check；兩個都跑完，一次列出所有要補的頁
  pack     soil-image-deck 的 pack_pptx.py，模式照 spec 的 deck.output_mode
  render   soil-image-deck 的 render_check.py

  python-tools-python make_deck.py --spec spec.yaml --until spec     # 生圖前
  python-tools-python make_deck.py --spec spec.yaml --until images   # 生圖途中：還剩哪幾頁
  python-tools-python make_deck.py --spec spec.yaml                  # 打包並轉圖複查

圖資料夾照 spec 每頁的 output（從 spec 所在的資料夾算起），PPTX 與轉圖結果放在它的上一層：slides/images 得到 slides/deck.pptx 與
slides/render；資料夾叫別的名字時用它當檔名，slides/images_ch2 得到 slides/images_ch2.pptx 與 slides/images_ch2_render。
每次都從第一關重跑，所以重畫一頁之後用同一行指令就好，不會拿舊的檢查結果打包。
結束代碼：0 全部通過；1 有一關沒過；2 缺少技能或套件；3 轉圖時字型核對不到（render_check.py 的 UNVERIFIED，不算通過）；130 中途按 Ctrl-C；
143 被要求停止（kill）。
本機新增（2026-12-28），上游沒有這支。yaml-image-deck 與 soil-image-deck 各帶同一個檔，改一邊就複製到另一邊（測試會比對）。
"""
import argparse
import datetime
import importlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import scratch

HERE = Path(__file__).resolve().parent
STAGES = ("spec", "images", "pack", "render")


def tool(skill, name):
    """這個技能自己有就用自己的，沒有就用旁邊那個技能的。"""
    return HERE / name if (HERE / name).is_file() else HERE.parents[1] / skill / "scripts" / name


RECORD = tool("image-generator", "ai_image_record.py")
PACK = tool("soil-image-deck", "pack_pptx.py")
RENDER = tool("soil-image-deck", "render_check.py")
NEEDS = {"spec": (("yaml", "PyYAML"),), "images": (("PIL", "Pillow"), RECORD), "pack": (("pptx", "python-pptx"), PACK), "render": (RENDER,)}


class Gate:
    """跑檢查程式、照樣印出它說的話，並記下有哪些提醒（同一條印兩次只算一條）。"""

    def __init__(self):
        self.warnings = set()
        self.lines = []

    def run(self, title, script, *arguments):
        print(f"\n=== {title}（{script.name}）", flush=True)
        # 要求停止時可能只有這支收到：轉給它，等它把自己的暫存清掉
        done = scratch.run([sys.executable, str(script), *map(str, arguments)], patience=10, stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env={**os.environ, "PYTHONUTF8": "1"})
        self.lines = done.stdout.decode("utf-8", "replace").splitlines()
        print("\n".join(self.lines), flush=True)
        self.warnings |= {line.strip() for line in self.lines if line.lstrip().startswith(("WARN", "[warn]", "NOTE"))}
        return done.returncode

    def remind(self, text):
        print(f"[warn] {text}", flush=True)
        self.warnings.add(text)

    def value(self, key):
        """render_check.py 印的 key=路徑。"""
        return next((line.split("=", 1)[1] for line in self.lines if line.startswith(f"{key}=")), "")


def missing(stage):
    """這一關缺的技能與套件。"""
    lacking = []
    for need in NEEDS[stage]:
        if isinstance(need, Path):
            if not need.is_file():
                lacking.append(f"{need.parents[1].name} 技能的 {need.name}")
            continue
        try:
            importlib.import_module(need[0])
        except ImportError:
            lacking.append(f"Python 套件 {need[1]}")
    return lacking


HOW = "缺技能就一起安裝，缺套件就改用 python-tools-python 執行"


def cannot_run(lacking):
    print(f"\n缺少：{'、'.join(lacking)}。{HOW}。這不是規格或圖的問題。")
    return 2


def plate_text_check(gate, spec_path, spec, extra):
    """打包程式的 plate 檢查，圖用空檔代替：字型與版面的錯，在畫任何一張圖之前就看得到。"""
    with tempfile.TemporaryDirectory(prefix="make_deck_") as work:
        for slide in spec["slides"]:
            (Path(work) / Path(slide["output"].strip()).name).touch()
        return gate.run("可編輯字", PACK, "--mode", "plate", "--spec", spec_path, "--images-dir", work, "--check-only", *extra)


def stopped(stage, output=None):
    print(f"\n停在「{stage}」：照上面的訊息修好，再跑同一行指令；後面的關卡都還沒跑。")
    if output and output.is_file():
        when = datetime.datetime.fromtimestamp(output.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
        print(f"{output} 是之前打包的（{when}），不是這次的內容，不要拿去交付。")
    return 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--images-dir", type=Path, help="預設：spec 每頁 output 寫的資料夾；和 spec 寫的不同就停")
    parser.add_argument("--output", type=Path, help="預設：圖資料夾上一層的 deck.pptx；資料夾不叫 images 時是 <資料夾名>.pptx（叫 deck 時是 deck_images.pptx）")
    parser.add_argument("--render-dir", type=Path, help="預設：PPTX 旁邊的 render；PPTX 不叫 deck 時是 <檔名>_render")
    parser.add_argument("--until", choices=STAGES, default="render", help="跑到這一關就停（預設跑完）")
    parser.add_argument("--commercial", action="store_true", help="收費課程或營利用途：擋下不能商用的圖")
    parser.add_argument("--allow-missing-style-ref", action="store_true",
                        help="使用者同意改用不能帶參考圖的引擎時才加；回報要寫明")
    parser.add_argument("--no-ocr", action="store_true", help="不讀圖上的字（只有 macOS 會讀，在本機、不上傳；只影響提醒）")
    parser.add_argument("--allow-overflow", action="store_true",
                        help="plate：估算放不下的字只提醒；轉圖看過、確認沒溢出才加")
    args = parser.parse_args(argv)
    if args.render_dir and args.render_dir.exists() and not args.render_dir.is_dir():
        parser.error(f"--render-dir {args.render_dir} 是檔案，要給資料夾")
    last = STAGES.index(args.until)
    overflow = ["--allow-overflow"] if args.allow_overflow else []

    gate = Gate()
    lacking = [need for stage in STAGES[:last + 1] for need in missing(stage)]
    if lacking:
        return cannot_run(lacking)
    later = [need for stage in STAGES[last + 1:] for need in missing(stage)]
    if later:
        gate.remind(f"後面的關卡還缺：{'、'.join(later)}。{HOW}；先補上，免得圖都畫完才發現打包不了")

    if gate.run("規格", HERE / "validate_spec.py", "--spec", args.spec):
        return stopped("規格", args.output)
    sys.path.insert(0, str(HERE))
    from image_deck_checks import pictures_folder
    from spec_yaml import read_spec
    spec = read_spec(args.spec)[0]
    mode = spec["deck"]["output_mode"]
    images, problem = pictures_folder(spec, args.spec, args.images_dir)
    if problem:
        print(f"- {problem}")
        return stopped("圖資料夾", args.output)
    # slides/images -> slides/deck.pptx；slides/images_ch2 -> slides/images_ch2.pptx，兩份簡報才不會共用一個檔名
    name = {"images": "deck", "deck": "deck_images"}.get(images.name.casefold(), images.name)
    output = args.output or images.parent / f"{name}.pptx"
    render = args.render_dir or output.parent / ("render" if output.stem == "deck" else f"{output.stem}_render")

    if mode == "plate":
        lacking = missing("pack")
        if lacking:
            return cannot_run(lacking)
        if plate_text_check(gate, args.spec, spec, overflow):
            return stopped("可編輯字", output)
        swapped = next((line for line in gate.lines if line.startswith("[font]") and "都沒有" in line), None)
        if swapped:   # 打包程式照樣通過，但字形和 spec 指定的不同
            gate.remind(swapped.removeprefix("[font]").strip())
    engines = ""
    if last >= 1:
        style = [flag for flag, on in (("--allow-missing-style-ref", args.allow_missing_style_ref), ("--no-ocr", args.no_ocr)) if on]
        pictures = gate.run("圖與樣張", HERE / "verify_images.py", "--spec", args.spec, "--images-dir", images, *style)
        records = gate.run("AI 圖紀錄", RECORD, "check", images, *(["--commercial"] if args.commercial else []))
        if pictures or records:
            return stopped("圖與樣張" if pictures else "AI 圖紀錄", output)
        engines = gate.lines[-1]
    if last >= 2 and gate.run("打包", PACK, "--mode", mode, "--spec", args.spec, "--images-dir", images, "--output", output, *overflow):
        return stopped("打包", output)
    code, montage, report = 0, "", ""
    if last >= 3:
        code = gate.run("轉圖複查", RENDER, "--pptx", output, "--out-dir", render, "--spec", args.spec)
        montage, report = gate.value("montage"), gate.value("report")

    print(f"\n=== {'通過' if not code else '沒有通過'}：跑到 {args.until}；提醒 {len(gate.warnings)} 條"
          + ("，逐條看過，不是故意的就修好再跑一次" if gate.warnings else ""))
    facts = [("mode", mode), ("spec", args.spec.resolve())]
    facts += [("images", images.resolve()), ("records", engines)] if last >= 1 else []
    facts += [("pptx", output.resolve())] if last >= 2 else []
    facts += [("montage", montage), ("report", report)] if last >= 3 else []
    for key, value in facts:
        print(f"{key}={value}")
    if last >= 3:
        print("PPTX 已打包，但轉圖複查沒過，還不能交付。" if code else "還沒完成：打開 montage 逐頁看過，才算可以交付。")
    elif last == 2:
        print("還沒轉圖複查，不能交付：不帶 --until 再跑一次。"
              + (f"{render / 'montage.png'} 是之前那份的總覽，不是這份的。" if (render / "montage.png").is_file() else ""))
    return code if code in (0, 3) else 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    scratch.stop_cleanly()
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n中途停止：這次沒有跑完，再跑同一行指令就會從頭檢查。")
        sys.exit(130)
AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_MAKE_DECK_PY_65371E5246

# soil-image-deck/scripts/pack_pptx.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/pack_pptx.py")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/pack_pptx.py" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_PACK_PPTX_PY_51D5CCA4D8'
"""
soil-image-deck 打包腳本（Codex、Claude、AntiGravity 共用的本機 PPTX 打包路線；yaml-image-deck 也用這支）

兩種模式：
- baked：圖裡已含文字，每頁一張滿版圖。
- plate：圖是無字底圖，依 spec 每頁的 overlay_blocks 疊可編輯文字框。

來源：mathruffian-dot/soil-image-deck 的 scripts/pack_pptx.py（commit b139032，MIT License，
Copyright (c) 2026 三師爸 Sense Bar；授權全文見技能資料夾的 LICENSE）。
本機改動（2026-11-28，已不和上游逐位元相同；上游更新時逐段合併，不直接覆蓋）：
1. baked 只打包 spec 列出的頁（照 slides 的頁碼與各頁 output 檔名），缺檔就停；沒給 --spec 時只收嚴格命名
   page_NN.png 且頁碼要連續。重生留下的 page_02_bad.png 之類不會變成多一頁，會列為「略過」。
2. plate 改讀本技能自己的 v2 欄位：slides、design_system.palette、design_system.typography.plate_font_preferences、
   每頁 overlay_blocks；底圖用每頁 output，找不到就停（原本會悄悄只剩底色）。
3. 字型：spec 指定的字型優先；都沒裝才改用內建候選（含 macOS 內建「圓體-繁」Yuanti TC），並印出實際用的字型。
   東亞字型（a:ea）也一起寫入；原本只寫拉丁字型，中文會落回主題預設字。
4. plate 疊字前先檢查：文字框不得超出投影片、估算字數放不放得下；--check-only 只檢查不輸出。
5. spec 有 speaker_only 時寫進每頁備忘稿。
6. 字級註解改成中性描述；schema_version 也接受 yaml_image_deck_v1。
本機改動（2026-12-21 深度核對與獨立審查，實測重現後修正）：
7. WebP 這類 PowerPoint 不收的格式另存 PNG 再放進簡報（原本剛好 16:9 的 WebP 會讓打包整個中斷）。
8. plate 檢查顏色：color、bg、border、track 要是 #RRGGBB 或 palette 裡的名稱；原本打錯字會悄悄變成白字。
   用到 spec 沒定義、改用內建深色主題預設的名稱（常見是 card、muted）時印出警告。
9. 字型名稱：title_font、body_font 與框的 font 要和本機字族名稱完全相同；plate_font_preferences 先找完全相同的，
   再只接受「spec 名稱是本機字族名稱的前段」（例如 jf open 粉圓 → jf open 粉圓 2.1），而且算替換、會印出來。
   原本雙向子字串比對，PingFang TC Rounded 會被當成已指定的 PingFang TC（尖角字）。
10. 指定的字型要涵蓋框裡每個字（讀字型的字表），缺字時 PowerPoint 會拿別的字補，常是尖角黑體。
11. 數值欄位：數字字串轉成數字寫回框；其他型別、範圍不對、bold 不是真假值、align／anchor 不在允許值都擋下
    （原本 --check-only 通過、正式打包才當掉，或打錯字悄悄靠上靠左）。
12. 字數估算：行高 = 字級 × 行距 × 字型行高（hhea 的 ascent＋descent，至少 1.2，讀不到用 1.25）；英數字寬 0.68
    並照單字換行。這是估算，轉圖複查為準。
13. --mode 和 spec 的 deck.output_mode 不同就停（原本 plate 的 spec 用 baked 打包會做出沒字的簡報）。
14. 裁切與轉檔的暫存放在 --output 旁邊、用完即清；不在使用者的圖片資料夾建 cropped/。
15. 輸出檔已存在時先移到同資料夾的 _prev/（檔名加時間戳）再寫新檔。
16. Windows 登錄檔的字型名稱去掉 (TrueType)／(OpenType)、拆開「A & B」、去掉字重字尾後才當字族名稱（只模擬測試）。
本機改動（2026-12-21 第二次獨立審查後）：
17. 只有文字類框套用 font；card、bar、progress 寫了 font 會在檢查時警告並略過（原本打包時 KeyError）。
18. 數值欄位寫 null 當成沒寫：把預設值寫回框，檢查估算與打包用同一個值（原本 null 打包當掉，line_spacing 變單倍）。
19. --output 要是 .pptx，已存在時要是一般檔案；不是就停、什麼都不搬（原本會把整個資料夾或圖檔搬進 _prev/）。
20. baked 打包遇到有 overlay_blocks 的頁就停（plate 的字會整個不見）。
21. type 不是文字、CMYK 圖要裁切、fc-list 列不出字型、可變字型的序號高位元、長英文字先換行再斷，都照實處理。
22. 先存檔再清暫存；暫存清不掉只警告。
本機改動（2026-12-21 最終審查後）：
23. 比對到的字族名稱和 spec 寫的不同時（例如 圓體-繁 → Yuanti TC、Hiragino Sans W8 → Hiragino Sans）印 [font] … 改用 …。
24. 選填的 font、size、align、anchor 寫空字串，比照 null 當成沒寫。
25. 缺字檢查略過 Unicode 格式字元（Cf，例如零寬空白），缺的字附 U+XXXX。
26. palette 不是對照表時當成沒寫，不當掉（validate_spec.py 會擋）。
27. 沒有 fc-list 時用 fontTools 讀字型檔，可變字型的每個具名樣式也收進字型清單：PostScript 名稱用 fvar 的
    postscriptNameID，沒有就用 nameID 25（或家族名，去掉空白與符號）加「-」加子家族名（去掉空白）。這是轉檔程式嵌進
    PDF 的名稱；fontconfig 對落在預設位置的那個樣式改列 nameID 6，所以 render_check.py 有 fc-list 時也會併入這些名稱。
28. 讀字型檔時只收 Windows 平台（platformID 3）的家族名，和 fontconfig 一致；沒有才用 Mac 平台的。名稱表缺 nameID 6 時，
    照 fontconfig 的寫法用家族名（去掉空白）加「-」加樣式名。fvar 壞掉時只略過具名樣式，這套字本身照收。
本機改動（2026-12-28）：
29. 整份先寫進暫存資料夾，寫完先把舊檔複製一份到 _prev/，再用新檔一步蓋過去；任何時候中斷，原位都有完整的簡報（舊的或新的）。
    輸出資料夾寫不進去、存檔失敗都印一行說明，不是程式錯誤訊息。
30. 被強制結束（kill -9、當機）的那次會留下 .pack_pptx_* 暫存；下次打包到同一個資料夾時，清掉超過一天、沒有程序在用、
    有它自己的 owner.json，而且裡面都是這支程式自己產生的檔的暫存。沒有 owner.json 的資料夾不動（空的也一樣），可能是使用者的。
31. (2026-12-28) 每張圖放進簡報前都整張讀完（whole_picture.py），截斷、損毀、不是圖片就停，說是哪一張；原本尺寸剛好的圖不解碼就放進去，
    傳到一半的檔會變成半頁全黑還印 [OK]。長度完整但後半沒寫完（全是 0）的也停。旁邊有 AI 圖紀錄而內容對不上時提醒：JPEG、WebP 沒有檢查碼，中段壞掉只有這樣看得出來。
32. (2026-12-28) 要裁或要轉檔的圖：CMYK 用它的描述檔轉成 sRGB，不再把 CMYK 描述檔留在 RGB 圖上；手機照片先照方向標記轉正。
"""
from __future__ import annotations

import argparse
import datetime
import functools
import io
import math
import os
import platform
import re
import shlex
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from image_deck_checks import read_record, sha256  # noqa: E402
import scratch  # noqa: E402
from spec_yaml import read_spec  # noqa: E402
import whole_picture  # noqa: E402

SLIDE_W_IN = 13.333
SLIDE_H_IN = 7.5
SUPPORTED_SCHEMAS = {"soil_image_deck_v2", "yaml_image_deck_v1"}
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}
STRICT_NAME = re.compile(r"^page_(\d{2,3})\.png$")
# python-pptx 放得進簡報的點陣格式（Pillow 的格式名）；其餘（例如 WebP）先另存 PNG。
PPTX_IMAGE_FORMATS = {"PNG", "JPEG", "GIF", "BMP", "TIFF"}
HEX_COLOR = re.compile(r"^#[0-9A-Fa-f]{6}$")
FONT_FILE_SUFFIXES = {".ttf", ".otf", ".ttc", ".otc"}
# LibreOffice 與 PowerPoint 的單倍行高約為字級的 1.2 倍（2026-12-21 用 LibreOffice 實轉量過四種字型都一樣）。
MIN_LINE_RATIO = 1.2
FALLBACK_LINE_RATIO = 1.25
NARROW_EM = 0.68
SPACE_EM = 0.3


def to_rgb(img, profile: bytes | None):
    """(the picture in RGB, its colour profile). The profile of CMYK says what its inks look like: it is used for the change
    and must not stay on the result, where it would turn the colours."""
    if img.mode == "CMYK" and profile:
        from PIL import ImageCms
        try:
            srgb = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB"))
            given = ImageCms.ImageCmsProfile(io.BytesIO(profile))
            return ImageCms.profileToProfile(img, given, srgb, renderingIntent=ImageCms.Intent.RELATIVE_COLORIMETRIC, outputMode="RGB",
                                             flags=ImageCms.Flags.BLACKPOINTCOMPENSATION), srgb.tobytes()
        except (ImageCms.PyCMSError, OSError, ValueError, TypeError):   # a damaged profile, or not one for CMYK
            pass
    return img.convert("RGBA" if "A" in img.mode else "RGB"), None


def crop_to_ratio(src_path: str, target_w_in: float, target_h_in: float, cache_dir: Path) -> str:
    """依目標寬高比中央裁切，避免 python-pptx 強制拉伸變形；PowerPoint 不收的格式另存 PNG。

    新檔寫進 cache_dir（打包用的暫存資料夾），原圖與圖片資料夾都不動。不管要不要裁，都先整張讀完：
    只傳到一半的檔案，檔頭是好的，直接放進去會是半頁全黑的投影片。手機照片先照方向標記轉正再裁。
    """
    target_ratio = target_w_in / target_h_in
    name = Path(src_path).name
    try:
        source = whole_picture.upright(whole_picture.read(src_path))
    except whole_picture.TooLarge as error:
        raise SystemExit(f"{name} 太大（{error}）：圖不一定有問題，只是大到不能檢查；沒有打包，已有的簡報沒有動。先另外留一份原檔，"
                         f"再縮到寬 3840 像素（macOS：sips --resampleWidth 3840 {shlex.quote(str(src_path))}；其他系統用修圖軟體另存成同一個檔名），"
                         "有 AI 圖紀錄的縮完重寫一次") from error
    except whole_picture.Broken as error:
        raise SystemExit(f"{name} 讀不了（{error}）：檔案不完整、壞掉，或不是圖片；沒有打包，已有的簡報沒有動。"
                         "換成完整的原檔再跑一次；沒有原檔就重畫這一頁") from error
    noted = read_record(Path(f"{src_path}.ai.json"))[0].get("sha256")
    if isinstance(noted, str) and noted.lower() != sha256(Path(src_path)):
        print(f"  [warn] {name} 和它的 AI 圖紀錄不符：寫好紀錄之後檔案變過。自己改過就重寫紀錄；沒改過就是檔案壞了，換回原檔")
    try:
        w, h = source.size
        current_ratio = w / h
        if abs(current_ratio - target_ratio) < 0.01:
            if source.format in PPTX_IMAGE_FORMATS:
                return src_path
            img = source
        elif current_ratio > target_ratio:
            new_w = int(h * target_ratio)
            left = (w - new_w) // 2
            img = source.crop((left, 0, left + new_w, h))
        else:
            new_h = int(w / target_ratio)
            top = (h - new_h) // 2
            img = source.crop((0, top, w, top + new_h))
        profile = source.info.get("icc_profile")
        if img.mode not in ("1", "L", "LA", "P", "RGB", "RGBA", "I;16"):  # CMYK, YCbCr… cannot be written as PNG
            img, profile = to_rgb(img, profile)
        out = Path(cache_dir) / f"{Path(name).stem}__{target_w_in:.2f}x{target_h_in:.2f}.png"
        img.save(out, icc_profile=profile)
    except (OSError, SyntaxError, ValueError) as error:   # the disk is full
        raise SystemExit(f"{name} 裁切或轉檔失敗：{error}；沒有打包") from error
    return str(out)


DEFAULT_PALETTE = {
    "bg": "#0D1B2A",
    "primary": "#00C6FF",
    "highlight": "#FFD700",
    "card": "#1E3A5F",
    "text": "#FFFFFF",
    "muted": "#A5B4CB",
}

# 內建候選：spec 指定的字型都沒裝時才用。最後兩個是 macOS 內建的「圓體-繁」（同一套字的英文與中文名）。
ROUNDED_FONT_CANDIDATES = [
    "jf open 粉圓 2.1",
    "jf open 粉圓",
    "GenSenRounded TW",
    "GenJyuuGothic",
    "源柔ゴシック",
    "Yuanti TC",
    "圓體-繁",
]

MAC_FONT_DIRS = [
    "/System/Library/Fonts",
    "/Library/Fonts",
    "~/Library/Fonts",
    "/System/Library/AssetsV2",
]


def font_dirs() -> list[Path]:
    system = platform.system()
    if system == "Darwin":
        dirs = MAC_FONT_DIRS
    elif system == "Windows":
        dirs = [os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts"),
                os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts")]
    else:
        dirs = ["/usr/share/fonts", "/usr/local/share/fonts", "~/.fonts", "~/.local/share/fonts"]
    return [Path(d).expanduser() for d in dirs]


def _face(families: list[str], ps: str = "", style: str = "", file: str = "", index: int = 0,
          source: str = "file", instance: bool = False) -> dict:
    """One installed face. source: "fc-list" or "file"; instance: a named style of a variable font read from the file."""
    return {"families": families, "ps": ps, "style": style, "file": file, "index": index,
            "source": source, "instance": instance}


def _faces_from_fc_list() -> list[dict] | None:
    """Every face fontconfig knows; None when fc-list is missing, fails or lists nothing (then font files are read)."""
    try:
        done = subprocess.run(
            ["fc-list", "--format=%{family}|%{style}|%{postscriptname}|%{index}|%{file}\n"],
            capture_output=True, text=True, check=False)
    except OSError:
        return None
    if done.returncode != 0:
        return None
    listing = done.stdout
    faces = []
    for line in listing.splitlines():
        parts = line.split("|", 4)
        if len(parts) < 5:
            continue
        families = [p.strip().replace("\\-", "-") for p in parts[0].split(",") if p.strip()]
        if families:
            # fontconfig puts a variable font's named-instance number in the high 16 bits; the face is the low part.
            index = int(parts[3]) & 0xFFFF if parts[3].strip().isdigit() else 0
            faces.append(_face(families, parts[2].strip(), parts[1].split(",")[0].strip(), parts[4].strip(), index,
                               source="fc-list"))
    return faces or None  # an fc-list that lists nothing (broken config) is treated like a missing one


def _ttc_count(path: Path) -> int:
    try:
        with open(path, "rb") as handle:
            head = handle.read(12)
    except OSError:
        return 0
    return int.from_bytes(head[8:12], "big") if head[:4] == b"ttcf" else 1


def _name_strings(table, ids: tuple) -> list[str]:
    """The font's names with these nameIDs, in that order, English first.

    Read like fontconfig: Windows-platform (platformID 3), Mac Roman (platformID 1, encoding 0) and Unicode-platform
    records. Other Mac encodings are left out: Apple LiGothic's Big5 record 蘋果儷中黑 is not a name fontconfig
    lists or LibreOffice finds, while Al Bayan's Mac Roman name is.
    """
    records = [r for r in table.names if r.nameID in ids
               and (r.platformID in (0, 3) or (r.platformID == 1 and r.platEncID == 0))]
    records.sort(key=lambda r: (ids.index(r.nameID), r.langID not in (0x409, 0), r.platformID != 3))
    found: list[str] = []
    for record in records:
        try:
            text = record.toUnicode().strip()
        except Exception:
            continue
        if text and text not in found:
            found.append(text)
    return found


def _faces_with_fonttools(path: Path) -> list[dict]:
    from fontTools.ttLib import TTFont

    faces = []
    for index in range(_ttc_count(path)):
        font = None
        try:
            font = TTFont(str(path), fontNumber=index, lazy=True)
            table = font["name"]
            families = _name_strings(table, (16, 1))
            styles = _name_strings(table, (17, 2))
            style = styles[0] if styles else ""
            ps = table.getDebugName(6) or ""
            if not ps and families:  # fontconfig's rule when the font has no PostScript name
                ps = "-".join(part for part in (re.sub(r"\s", "", families[0]), re.sub(r"\s", "", style)) if part)
            instances = _named_instances(font, table, families, ps)
        except Exception:
            continue
        finally:
            if font is not None:
                font.close()
        if families:
            faces.append(_face(families, ps, style, str(path), index))
            faces += [_face(families, instance_ps, instance_style, str(path), index, instance=True)
                      for instance_ps, instance_style in instances]
    return faces


def _named_instances(font, table, families: list, default_ps: str) -> list[tuple[str, str]]:
    """(PostScript name, style) of every named style of a variable font; [] for a static font or a broken fvar.

    The PostScript name is the instance's own postscriptNameID; without one, the usual construction (the
    variations prefix nameID 25, else the family name, without spaces or punctuation, else the part of nameID 6
    before "-"; then "-", then the style name without spaces). These are the names converters embed in a PDF.
    """
    try:
        if "fvar" not in font:
            return []
        instances = list(font["fvar"].instances)
    except Exception:
        return []
    prefix = re.sub(r"[^A-Za-z0-9]", "", table.getDebugName(25) or (families[0] if families else ""))
    prefix = prefix or default_ps.split("-")[0]
    found = []
    for instance in instances:
        try:
            style = table.getDebugName(instance.subfamilyNameID) or ""
            ps_id = getattr(instance, "postscriptNameID", 0xFFFF)
            ps = table.getDebugName(ps_id) if ps_id not in (None, 0xFFFF) else None
        except Exception:
            continue
        if not ps and prefix and style:
            ps = f"{prefix}-{re.sub(r'[^A-Za-z0-9]', '', style)}"
        if ps:
            found.append((ps, style))
    return found


def _faces_with_pillow(path: Path) -> list[dict]:
    from PIL import ImageFont

    faces = []
    for index in range(max(1, _ttc_count(path))):
        try:
            name, style = ImageFont.truetype(str(path), size=12, index=index).getname()
        except Exception:
            break
        if name:
            faces.append(_face([name], "", style or "", str(path), index))
    return faces


def _faces_from_files() -> list[dict]:
    """Without fc-list: read the fonts' name tables (fontTools; family names only through Pillow without it)."""
    try:
        import fontTools.ttLib  # noqa: F401
        reader = _faces_with_fonttools
    except ImportError:
        reader = _faces_with_pillow
    faces = []
    for base in font_dirs():
        if not base.is_dir():
            continue
        pattern = "com_apple_MobileAsset_Font*/*/AssetData/*" if base.name == "AssetsV2" else "**/*"
        for path in base.glob(pattern):
            if path.suffix.lower() in FONT_FILE_SUFFIXES:
                faces += reader(path)
    return faces


@functools.lru_cache(maxsize=1)
def file_faces() -> tuple:
    """Every face read from the font files (cached; see _faces_from_files)."""
    return tuple(_faces_from_files())


def clear_font_caches() -> None:
    for cached in (font_faces, file_faces, font_tables):
        cached.cache_clear()


@functools.lru_cache(maxsize=1)
def font_faces() -> tuple:
    """Installed faces: families (every name), ps (PostScript name), style, file, index."""
    faces = _faces_from_fc_list()
    if faces is None:
        faces = list(file_faces())
    return tuple(faces)


WIN_SUFFIX = re.compile(r"\s*\((?:TrueType|OpenType|All res|VGA res)[^)]*\)\s*$", re.IGNORECASE)
WIN_WEIGHT = re.compile(
    r"\s+(?:Thin|Hairline|ExtraLight|UltraLight|Light|SemiLight|Regular|Normal|Book|Medium|SemiBold|DemiBold|"
    r"Bold|ExtraBold|UltraBold|Heavy|ExtraBlack|Italic|Oblique|EL|XL|UL|L|R|M|SB|DB|B|EB|XB|H|W[1-9])$",
    re.IGNORECASE)


def windows_family_names(display_name: str) -> list[list[str]]:
    """A Windows registry font entry -> family name lists.

    "GenSenRounded TW R (OpenType)" -> [["GenSenRounded TW"], ["GenSenRounded TW R"]];
    "Microsoft JhengHei & Microsoft JhengHei UI (TrueType)" -> [["Microsoft JhengHei"], ["Microsoft JhengHei UI"]].
    The name before stripping stays as its own entry, because some weights are separate families in Windows
    (for example "Segoe UI Light").
    """
    result: list[list[str]] = []
    for part in WIN_SUFFIX.sub("", display_name).split("&"):
        part = part.strip()
        family = part
        while True:
            stripped = WIN_WEIGHT.sub("", family).strip()
            if stripped == family or not stripped:
                break
            family = stripped
        for name in dict.fromkeys([family, part]):
            if name and [name] not in result:
                result.append([name])
    return result


def _windows_registry_names() -> list[str]:
    import winreg

    names = []
    key_path = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts"
    for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        try:
            with winreg.OpenKey(hive, key_path) as key:
                index = 0
                while True:
                    try:
                        display_name, _, _ = winreg.EnumValue(key, index)
                    except OSError:
                        break
                    names.append(display_name)
                    index += 1
        except OSError:
            continue
    return names


def installed_font_families() -> list[list[str]]:
    """Installed fonts as name lists (the first name is the one written into the PPTX)."""
    if platform.system() == "Windows":
        families: list[list[str]] = []
        try:
            for display_name in _windows_registry_names():
                for names in windows_family_names(display_name):
                    if names not in families:
                        families.append(names)
        except Exception:
            pass
        return families
    seen: dict[tuple, None] = {}
    for face in font_faces():
        seen.setdefault(tuple(face["families"]), None)
    return [list(names) for names in seen]


def _norm_font(value: str) -> str:
    return "".join(value.casefold().split())


TRADITIONAL_MARK = re.compile(r"tc|tw|hk|繁")


def find_font(candidate: str, families: list[list[str]], exact: bool = False, prefix: bool = False) -> str | None:
    """The PPTX name of the installed font matching candidate, or None.

    exact=True only accepts one of the family's own names (spaces and case ignored): PowerPoint and LibreOffice
    look a family up by its full name, so "Yuanti" does not reach "Yuanti TC" there.
    prefix=True also accepts a family whose name starts with candidate ("jf open 粉圓" -> "jf open 粉圓 2.1");
    when several do, a Traditional Chinese one (TC/TW/HK/繁) and then the shortest name wins.
    Neither flag: the old two-way substring match, kept only for "did you mean" hints.
    """
    wanted = _norm_font(candidate)
    for names in families:
        if any(_norm_font(name) == wanted for name in names):
            return names[0]
    if exact:
        return None
    if prefix:
        if len(wanted) < 4:
            return None
        hits = [(names[0], _norm_font(alias)) for names in families for alias in names
                if _norm_font(alias).startswith(wanted)]
        if not hits:
            return None
        hits.sort(key=lambda hit: (not TRADITIONAL_MARK.search(hit[1][len(wanted):]), len(hit[1])))
        return hits[0][0]
    for names in families:
        for name in names:
            have = _norm_font(name)
            shorter = min(have, wanted, key=len)
            if len(shorter) >= 4 and (wanted in have or have in wanted):
                return names[0]
    return None


def resolve_rounded_font(preferences, families: list[list[str]] | None = None) -> tuple[str, bool]:
    """(font name, substituted): a spec font with exactly that family name, else a family the spec name is the
    start of, else the built-in rounded list. Never an angular default."""
    if isinstance(preferences, str):
        preferences = [preferences]
    preferences = [p for p in (preferences or []) if isinstance(p, str) and p.strip()]
    families = installed_font_families() if families is None else families
    for candidate in preferences:
        found = find_font(candidate, families, exact=True)
        if found:
            return found, False
    for candidate in preferences + [c for c in ROUNDED_FONT_CANDIDATES if c not in preferences]:
        found = find_font(candidate, families, exact=True) or find_font(candidate, families, prefix=True)
        if found:
            return found, True
    raise SystemExit(
        "plate 模式需要繁體中文粗圓字型，但 spec 指定的與內建候選都沒有安裝："
        + "、".join(dict.fromkeys([*preferences, *ROUNDED_FONT_CANDIDATES]))
        + "。macOS 可在「字體簿」下載「圓體-繁」；本技能不會默默換成尖角字型。"
    )


def resolve_named_font(name, families: list[list[str]]) -> tuple[str | None, str | None]:
    """(PPTX name, problem) for a font the spec names directly: title_font, body_font or a block's font."""
    if not isinstance(name, str) or not name.strip():
        return None, f"字型名稱要是文字：{name!r}"
    found = find_font(name, families, exact=True)
    if found:
        return found, None
    wanted = _norm_font(name)
    near = list(dict.fromkeys(names[0] for names in families for alias in names
                              if len(min(wanted, _norm_font(alias), key=len)) >= 4
                              and (wanted in _norm_font(alias) or _norm_font(alias) in wanted)))
    hint = f"；本機相近的有「{'」「'.join(near[:4])}」，要用就照字族名稱寫" if near else ""
    return None, f"字型「{name}」沒裝（要和字族名稱完全相同{hint}）"


def face_of(family: str) -> dict | None:
    """The installed face of family that a normal-weight run would use (Regular when there is one)."""
    wanted = _norm_font(family)
    matches = [face for face in font_faces() if any(_norm_font(n) == wanted for n in face["families"])]
    regular = [face for face in matches if re.search(r"regular|normal|book|roman|標準|常规|^w4$|^r$", face["style"].casefold())]
    return (regular or matches or [None])[0]


@functools.lru_cache(maxsize=None)
def font_tables(family: str) -> tuple[float | None, frozenset | None]:
    """(hhea ascent+descent per em, characters in the cmap) of the family; (None, None) when unreadable."""
    face = face_of(family)
    if not face or not face["file"]:
        return None, None
    try:
        from fontTools.ttLib import TTFont

        font = TTFont(face["file"], fontNumber=face["index"], lazy=True)
        upm = font["head"].unitsPerEm
        ratio = (font["hhea"].ascent - font["hhea"].descent) / upm
        cmap = frozenset(font.getBestCmap() or {})
        font.close()
    except Exception:
        return None, None
    return ratio, cmap


def line_ratio(family: str) -> float:
    """Line height per font size for the overflow estimate: the font's own, at least 1.2; 1.25 when unknown."""
    ratio = font_tables(family)[0]
    return max(MIN_LINE_RATIO, ratio) if ratio else FALLBACK_LINE_RATIO


def font_coverage(family: str) -> frozenset | None:
    return font_tables(family)[1]


def hex_to_rgb(h: str) -> RGBColor:
    h = h.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _resolve_color(name_or_hex: str, palette: dict) -> RGBColor:
    if not name_or_hex:
        return hex_to_rgb("#FFFFFF")
    if name_or_hex.startswith("#"):
        return hex_to_rgb(name_or_hex)
    hex_v = palette.get(name_or_hex, "#FFFFFF")
    return hex_to_rgb(hex_v)


def set_run_font(run, name: str) -> None:
    """Write the font as Latin, East Asian and complex-script typeface, so Chinese text uses it too."""
    run.font.name = name  # <a:latin>
    rpr = run._r.get_or_add_rPr()
    anchor = rpr.find(qn("a:latin"))
    for tag in ("a:ea", "a:cs"):
        element = rpr.find(qn(tag))
        if element is None:
            element = rpr.makeelement(qn(tag), {})
            anchor.addnext(element)
        element.set("typeface", name)
        anchor = element


# 類型預設值：字級沿用來源的 55／34／21／13 黃金比例階層，標題放大到 72 pt 增加海報感。
TYPE_DEFAULTS = {
    "title":     {"size": 72, "bold": True,  "color": "text"},
    "subtitle":  {"size": 34, "bold": True,  "color": "primary"},
    "body":      {"size": 21, "bold": False, "color": "text"},
    "badge":     {"size": 18, "bold": True,  "color": "bg"},
    "highlight": {"size": 26, "bold": True,  "color": "highlight"},
    "muted":     {"size": 14, "bold": False, "color": "muted"},
}
TEXT_TYPES = set(TYPE_DEFAULTS)
SHAPE_TYPES = {"card", "bar", "progress"}
BLOCK_TYPES = TEXT_TYPES | SHAPE_TYPES
TITLE_TYPES = {"title", "subtitle", "badge", "highlight"}
BADGE_MARGIN_IN = 2 * 30000 / 914400
ALIGNS = {"left", "center", "right"}
ANCHORS = {"top", "middle", "bottom"}


def block_colors(block: dict) -> list[tuple[str, object]]:
    """(field, value) for every colour this block paints with, defaults included (same as add_textbox)."""
    btype = block.get("type", "body")
    if btype == "badge":
        return [("color", block.get("color") or TYPE_DEFAULTS["badge"]["color"]), ("bg", block.get("bg") or "primary")]
    if btype == "card":
        pairs = [("bg", block.get("bg") or "card")]
        if block.get("border"):
            pairs.append(("border", block["border"]))
        return pairs
    if btype == "bar":
        return [("color", block.get("color") or TYPE_DEFAULTS["body"]["color"])]
    if btype == "progress":
        return [("track", block.get("track") or "card"), ("color", block.get("color") or "primary")]
    return [("color", block.get("color") or TYPE_DEFAULTS[btype]["color"])]


def color_problem(value, palette: dict) -> str | None:
    """Why value cannot be painted (None when it can): a #RRGGBB code or a palette name with a valid code."""
    if isinstance(value, str) and value.startswith("#"):
        return None if HEX_COLOR.match(value) else f"顏色 {value} 要寫成 #RRGGBB（六碼）"
    if isinstance(value, str) and value in palette:
        code = palette[value]
        return None if isinstance(code, str) and HEX_COLOR.match(code) else f"palette 的 {value} 是 {code!r}，要寫成 #RRGGBB"
    return f"顏色 {value!r} 不是 #RRGGBB，也不是 palette 裡的名稱（{', '.join(sorted(palette))}）"


def char_em(ch: str) -> float:
    if ch.isspace():
        return SPACE_EM
    return 1.0 if unicodedata.east_asian_width(ch) in ("W", "F", "A") else NARROW_EM


def wrapped_lines(paragraph: str, em_in: float, box_w_in: float) -> float:
    """Lines one paragraph takes: Chinese breaks between any two characters, other text only between words.

    math.inf when a single character is wider than the box.
    """
    tokens: list[str] = []  # a line may break before any token
    word = ""
    for ch in paragraph:
        if ch.isspace() or char_em(ch) == 1.0:
            if word:
                tokens.append(word)
                word = ""
            tokens.append(ch)
        else:
            word += ch
    if word:
        tokens.append(word)
    lines, used = 1, 0.0
    for text in tokens:
        if text.isspace():
            used += char_em(text) * em_in  # a space at the end of a line may hang past the edge
            continue
        width = sum(char_em(ch) for ch in text) * em_in
        if width <= box_w_in:
            if used > 0 and used + width > box_w_in + 1e-9:
                lines, used = lines + 1, 0.0
            used += width
            continue
        if used > 0:  # a word longer than the box starts on a new line, then breaks between characters
            lines, used = lines + 1, 0.0
        for ch in text:
            w = char_em(ch) * em_in
            if w > box_w_in:
                return math.inf
            if used > 0 and used + w > box_w_in + 1e-9:
                lines, used = lines + 1, 0.0
            used += w
    return lines


def estimate_height_in(text: str, size_pt: float, box_w_in: float, line_spacing: float = 1.2,
                       ratio: float = FALLBACK_LINE_RATIO) -> float:
    """Estimated height of the wrapped text (an estimate: the rendered deck is what counts)."""
    if box_w_in <= 0:
        return math.inf
    lines = 0.0
    for paragraph in text.split("\n"):
        lines += wrapped_lines(paragraph, size_pt / 72, box_w_in)
        if lines == math.inf:
            return math.inf
    return lines * size_pt * line_spacing * ratio / 72


def _number(block: dict, key: str, where: str, errors: list[str], *, default=None, integer: bool = False,
            minimum: float | None = None, above: float | None = None, blank_is_missing: bool = False):
    """The number in block[key] (a numeric string is converted and written back); None after an error.

    A missing key gives default. A key written as null counts as not written: default is written back into the
    block (when there is one), so the overflow estimate and the packed PPTX use the same value.
    """
    value = block.get(key)
    if value is None or (blank_is_missing and isinstance(value, str) and not value.strip()):
        if key in block and default is not None:
            block[key] = default
        return default
    if isinstance(value, str):
        try:
            value = float(value.strip())
        except ValueError:
            errors.append(f"{where}: {key} 要是數字，現在是 {block[key]!r}")
            return None
        if integer and value.is_integer():
            value = int(value)
        block[key] = value
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        errors.append(f"{where}: {key} 要是數字，現在是 {value!r}")
        return None
    if integer and not float(value).is_integer():
        errors.append(f"{where}: {key} 要是整數，現在是 {value!r}")
        return None
    if minimum is not None and value < minimum:
        errors.append(f"{where}: {key} 不能小於 {minimum:g}，現在是 {value!r}")
        return None
    if above is not None and value <= above:
        errors.append(f"{where}: {key} 要大於 {above:g}，現在是 {value!r}")
        return None
    return int(value) if integer else value


def _unset(value) -> bool:
    """An optional field left out: missing, null or an empty string (add_textbox treats all three as not given)."""
    return value is None or (isinstance(value, str) and not value.strip())


def check_block(block, where: str, allow_overflow: bool, palette: dict | None = None,
                ratio: float = FALLBACK_LINE_RATIO) -> tuple[list[str], list[str]]:
    """(errors, warnings) for one overlay block; numeric strings are normalised in place.

    palette is the merged plate palette (default: built-in); ratio is the font's line height per size.
    """
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(block, dict):
        return [f"{where}: 要是對照表（type、x、y、w、h…）"], warnings
    btype = block.get("type", "body")
    if not isinstance(btype, str) or btype not in BLOCK_TYPES:
        return [f"{where}: type={btype!r} 不支援，可用 {', '.join(sorted(BLOCK_TYPES))}"], warnings
    for field, value in block_colors(block):
        problem = color_problem(value, DEFAULT_PALETTE if palette is None else palette)
        if problem:
            errors.append(f"{where}: {field} 的{problem}")
    box = [_number(block, key, where, errors) for key in ("x", "y", "w", "h")]
    if any(block.get(key) is None for key in ("x", "y", "w", "h")):
        errors.append(f"{where}: x、y、w、h 都要填（PowerPoint 英吋，投影片 {SLIDE_W_IN}×{SLIDE_H_IN}）")
    if None in box:
        return errors, warnings
    x, y, w, h = box
    if min(x, y) < 0 or w <= 0 or h <= 0:
        errors.append(f"{where}: 位置不能是負的，寬高要大於 0")
    if x + w > SLIDE_W_IN + 0.01 or y + h > SLIDE_H_IN + 0.01:
        errors.append(f"{where}: 超出投影片（{x + w:.2f}×{y + h:.2f} > {SLIDE_W_IN}×{SLIDE_H_IN}）")
    _number(block, "border_width", where, errors, default=1.5, minimum=0)  # same default as add_textbox
    if btype == "progress":
        total = _number(block, "total", where, errors, default=10, integer=True, above=0)
        current = _number(block, "current", where, errors, default=1, integer=True, minimum=0)
        if total is not None and current is not None and current > total:
            errors.append(f"{where}: progress 要 0 ≤ current ≤ total（現在 {current}／{total}）")
    if "bold" in block and block["bold"] is not None and not isinstance(block["bold"], bool):
        errors.append(f"{where}: bold 要寫 true 或 false（不加引號），現在是 {block['bold']!r}")
    for key, allowed in (("align", ALIGNS), ("anchor", ANCHORS)):
        value = block.get(key)
        if not _unset(value) and (not isinstance(value, str) or value.strip().lower() not in allowed):
            errors.append(f"{where}: {key} 只能是 {'／'.join(sorted(allowed))}，現在是 {value!r}")
    if btype in SHAPE_TYPES:
        if block.get("text"):
            warnings.append(f"{where}: {btype} 不顯示 text，這段字會被略過；要字請另加文字框")
        if not _unset(block.get("font")):
            warnings.append(f"{where}: {btype} 沒有文字，不用 font，已略過")
        return errors, warnings
    text = block.get("text")
    if text is None or (isinstance(text, str) and not text.strip()):
        errors.append(f"{where}: {btype} 要有 text")
        return errors, warnings
    if not isinstance(text, str):
        errors.append(f"{where}: text 要是文字，現在是 {type(text).__name__}（數字請加引號，例如 \"2026\"）")
        return errors, warnings
    size = _number(block, "size", where, errors, default=TYPE_DEFAULTS[btype]["size"], above=0, blank_is_missing=True)
    spacing = 1.2 if btype == "badge" else _number(block, "line_spacing", where, errors, default=1.2, above=0)
    if size is None or spacing is None:
        return errors, warnings
    width = w - BADGE_MARGIN_IN if btype == "badge" else w
    need = estimate_height_in(text, size, width, spacing, ratio)
    if need > h + 0.02:
        message = (f"{where}: 「{text[:16]}」估計需要高 {need:.2f} 吋，框只有 {h:.2f} 吋（估算，轉圖複查為準）"
                   if need != math.inf else f"{where}: 框寬 {w:.2f} 吋放不下單一個 {size:g} pt 的字")
        if allow_overflow:
            warnings.append(message + "（已用 --allow-overflow 放行，轉圖後要目視確認）")
        else:
            errors.append(message)
    return errors, warnings


def block_font(block: dict, default_font: str, title_font: str | None, body_font: str | None) -> str:
    """The font a text block is written with: its own font, else title or body font by type, else the default."""
    return block.get("font") or (title_font if block.get("type", "body") in TITLE_TYPES else body_font) or default_font


def add_textbox(slide, block: dict, palette: dict, default_font: str, title_font: str | None = None,
                body_font: str | None = None) -> str | None:
    """依 block 規格在 slide 上加一個文字框或形狀；回傳文字用的字型（形狀回 None）。
    block keys: type, text, x, y, w, h, size, bold, color, align, anchor, font, bg, border, line_spacing
    """
    btype = block.get("type", "body")
    x = Inches(float(block["x"]))
    y = Inches(float(block["y"]))
    w = Inches(float(block["w"]))
    h = Inches(float(block["h"]))
    text = block.get("text", "")
    size = block.get("size")
    bold = block.get("bold")
    color_name = block.get("color")
    align_name = (block.get("align") or "left").strip().lower()
    align_map = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}
    anchor_map = {"top": MSO_ANCHOR.TOP, "middle": MSO_ANCHOR.MIDDLE, "bottom": MSO_ANCHOR.BOTTOM}
    anchor_name = (block.get("anchor") or "top").strip().lower()

    d = TYPE_DEFAULTS.get(btype, TYPE_DEFAULTS["body"])
    size = size or d["size"]
    bold = d["bold"] if bold is None else bold
    color_name = color_name or d["color"]
    font_name = block_font(block, default_font, title_font, body_font)

    # badge = 先畫圓角矩形底色，再放文字
    if btype == "badge":
        bg_color_name = block.get("bg") or "primary"
        shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
        shape.fill.solid()
        shape.fill.fore_color.rgb = _resolve_color(bg_color_name, palette)
        shape.line.fill.background()
        tf = shape.text_frame
        tf.margin_left = tf.margin_right = Emu(30000)
        tf.margin_top = tf.margin_bottom = Emu(20000)
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        p.text = text
        for run in p.runs:
            run.font.size = Pt(size)
            run.font.bold = True
            run.font.color.rgb = _resolve_color(color_name, palette)
            set_run_font(run, font_name)
        return font_name

    # card = 矩形卡片底，無文字（僅背景）
    if btype == "card":
        card_color = block.get("bg") or "card"
        border_color = block.get("border")
        shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
        shape.fill.solid()
        shape.fill.fore_color.rgb = _resolve_color(card_color, palette)
        if border_color:
            shape.line.color.rgb = _resolve_color(border_color, palette)
            shape.line.width = Pt(block.get("border_width", 1.5))
        else:
            shape.line.fill.background()
        return None

    # bar = 細橫條
    if btype == "bar":
        shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
        shape.fill.solid()
        shape.fill.fore_color.rgb = _resolve_color(color_name, palette)
        shape.line.fill.background()
        return None

    # progress = 進度條（current／total）
    if btype == "progress":
        current = int(block.get("current", 1))
        total = int(block.get("total", 10))
        track_color = block.get("track") or "card"
        fill_color = block.get("color") or "primary"
        track = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
        track.fill.solid()
        track.fill.fore_color.rgb = _resolve_color(track_color, palette)
        track.line.fill.background()
        ratio = max(0.0, min(1.0, current / total))
        fill_w = int(w * ratio)
        if fill_w > 0:
            fill = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, Emu(fill_w), h)
            fill.fill.solid()
            fill.fill.fore_color.rgb = _resolve_color(fill_color, palette)
            fill.line.fill.background()
        return None

    # 一般文字框
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor_map.get(anchor_name, MSO_ANCHOR.TOP)
    tf.margin_left = tf.margin_right = Emu(0)
    tf.margin_top = tf.margin_bottom = Emu(0)
    line_spacing = block.get("line_spacing", 1.2)  # 行距倍數，乘在單倍行高上
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align_map.get(align_name, PP_ALIGN.LEFT)
        p.line_spacing = line_spacing
        p.text = line
        for run in p.runs:
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.color.rgb = _resolve_color(color_name, palette)
            set_run_font(run, font_name)
    return font_name


def load_spec(spec_path: Path) -> dict:
    spec, problem = read_spec(spec_path)
    if problem:
        raise SystemExit(f"規格讀不出來：{problem}")
    if not isinstance(spec, dict):
        raise SystemExit(f"{spec_path} 不是 YAML 對照表")
    if spec.get("schema_version") not in SUPPORTED_SCHEMAS:
        raise SystemExit(f"schema_version 要是 {' 或 '.join(sorted(SUPPORTED_SCHEMAS))}；"
                         "舊的 pages／style／blocks 格式已不支援，請改用 slides 與 overlay_blocks")
    slides = spec.get("slides")
    if not isinstance(slides, list) or not slides:
        raise SystemExit("spec.yaml 的 slides 要是非空清單")
    return spec


def planned_pages(spec: dict) -> list[tuple[int, str, dict]]:
    """(page, image file name, slide) in page order; stops on duplicates or a missing output."""
    pages = []
    for index, slide in enumerate(spec["slides"], 1):
        if not isinstance(slide, dict) or not slide.get("output"):
            raise SystemExit(f"slides[{index}] 缺少 output")
        pages.append((int(slide.get("page", index)), Path(slide["output"]).name, slide))
    pages.sort(key=lambda item: item[0])
    names = [name for _, name, _ in pages]
    if len(set(names)) != len(names):
        raise SystemExit("slides 有重複的 output 檔名")
    return pages


def image_files(images_dir: Path) -> list[Path]:
    return sorted(p for p in images_dir.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES)


def strict_pages(images_dir: Path) -> tuple[list[Path], list[Path]]:
    """(page_NN.png files in order, ignored files) for packing without a spec."""
    numbered, ignored = [], []
    for path in image_files(images_dir):
        match = STRICT_NAME.match(path.name)
        (numbered.append((int(match.group(1)), path)) if match else ignored.append(path))
    numbered.sort()
    numbers = [n for n, _ in numbered]
    if numbers != list(range(1, len(numbers) + 1)):
        raise SystemExit(f"嚴格命名的頁碼要從 1 連續：找到 {numbers}。請給 --spec，或把多出來的檔移出資料夾")
    return [p for _, p in numbered], ignored


def add_notes(slide, text) -> None:
    if isinstance(text, str) and text.strip():
        slide.notes_slide.notes_text_frame.text = text.strip()


def new_presentation():
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W_IN)
    prs.slide_height = Inches(SLIDE_H_IN)
    return prs, prs.slide_layouts[6]


def check_output(output: Path) -> None:
    """Stop unless output is a .pptx path that is free or an existing regular file (never a folder, link or image)."""
    if output.suffix.lower() != ".pptx":
        raise SystemExit(f"--output 要是 .pptx 檔，現在是 {output}；沒有打包，也沒有搬動任何檔案")
    if output.is_symlink() or (output.exists() and not output.is_file()):
        raise SystemExit(f"--output {output} 已存在，但不是一般檔案（資料夾或連結）；換一個檔名，沒有搬動任何東西")


def remove_temp(work: Path) -> None:
    """Delete this script's own scratch folder; a failure (for example on a cloud drive) is only a warning."""
    try:
        scratch.remove(work)
    except OSError as error:
        print(f"  [warn] 打包暫存 {work} 沒清掉（{error}）；這個資料夾可以自己移到垃圾桶")


def keep_previous(output: Path, work: Path) -> Path | None:
    """Copy an existing output into _prev/ next to it (time-stamped name) before a new one takes its place. The copy is made in
    the scratch folder and renamed, so that _prev/ never holds half a deck, and the output itself is never away."""
    check_output(output)
    if not output.exists():
        return None
    folder = output.parent / "_prev"
    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    target = folder / f"{output.stem}-{stamp}{output.suffix}"
    count = 1
    while target.exists():
        target = folder / f"{output.stem}-{stamp}-{count}{output.suffix}"
        count += 1
    copy = work / "previous.pptx"
    shutil.copyfile(output, copy)   # not copy2: a deck locked in Finder would give a copy that nothing can move or delete
    made = output.stat()
    os.utime(copy, ns=(made.st_atime_ns, made.st_mtime_ns))
    os.replace(copy, target)
    return target


def register_notes_master(prs) -> None:
    """python-pptx 建了備註母片卻沒有在 presentation.xml 登記；PowerPoint 會自己補，Keynote 打不開。"""
    from pptx.opc.constants import RELATIONSHIP_TYPE as RT
    from pptx.oxml import parse_xml
    main = "http://schemas.openxmlformats.org/presentationml/2006/main"
    part = prs.part
    relation = next((rel.rId for rel in part.rels.values() if rel.reltype == RT.NOTES_MASTER), None)
    if relation and part._element.find(f"{{{main}}}notesMasterIdLst") is None:
        part._element.sldMasterIdLst.addnext(parse_xml(
            f'<p:notesMasterIdLst xmlns:p="{main}" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            f'<p:notesMasterId r:id="{relation}"/></p:notesMasterIdLst>'))


WORK_PREFIX = ".pack_pptx_"
WORK_FILES = re.compile(r"(?:finished|previous)\.pptx|.+__\d+\.\d{2}x\d+\.\d{2}\.png")


def make_work(output: Path) -> Path:
    """The scratch folder next to the output (same disk, so the finished file can simply be renamed into place)."""
    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        for name in scratch.clear(WORK_PREFIX, WORK_FILES, output.parent):
            print(f"  [清理] 上次中途停掉留下的暫存 {name}")
        return scratch.make(WORK_PREFIX, output.parent)
    except OSError as error:
        raise SystemExit(f"寫不進 {output.parent}：{error}；沒有打包") from error


def save_presentation(prs, output: Path, work: Path) -> None:
    """Write the whole file in the scratch folder, keep a copy of the old deck in _prev/, then let the new one take its
    place in one step. Stopped at any moment, output is a whole deck: the old one or the new one."""
    register_notes_master(prs)
    finished = work / "finished.pptx"
    try:
        prs.save(finished)
        check_output(output)
        previous = keep_previous(output, work)
        try:
            os.replace(finished, output)
        except OSError:
            if previous:
                previous.unlink(missing_ok=True)   # the same deck is still in its place
            raise
        if previous:
            print(f"  [prev] 原本的 {output.name} 移到 {previous}")
    except OSError as error:
        raise SystemExit(f"存檔失敗：{error}；" + (f"原本的 {output.name} 沒有動" if output.exists() else "沒有產生簡報")) from error


def pack_baked(images_dir: Path, output: Path, spec: dict | None = None):
    if spec is not None:
        pages = planned_pages(spec)
        with_text = [page for page, _, slide in pages if slide.get("overlay_blocks")]
        if with_text:
            raise SystemExit(f"spec 第 {'、'.join(str(n) for n in with_text)} 頁有 overlay_blocks（plate 的可編輯字），"
                             "用 baked 打包這些字會整個不見；拿掉 overlay_blocks，或把 spec 改成 plate 並重生無字底圖")
        missing = [name for _, name, _ in pages if not (images_dir / name).is_file()]
        if missing:
            raise SystemExit("缺少 spec 列出的圖，沒有打包：" + "、".join(missing))
        planned = {name for _, name, _ in pages}
        ignored = [p for p in image_files(images_dir) if p.name not in planned]
        entries = [(images_dir / name, slide) for _, name, slide in pages]
    else:
        files, ignored = strict_pages(images_dir)
        if not files:
            raise SystemExit(f"錯誤：{images_dir} 找不到 page_NN.png")
        print("[warn] 沒給 --spec：只打包嚴格命名的 page_NN.png，也不會寫備忘稿")
        entries = [(path, {}) for path in files]
    for path in ignored:
        print(f"  [略過] {path.name}（不在打包清單；退件的圖請移到 rejected/）")

    check_output(output)
    prs, blank = new_presentation()
    work = make_work(output)
    try:
        for path, slide_def in entries:
            png = crop_to_ratio(str(path), SLIDE_W_IN, SLIDE_H_IN, work)
            slide = prs.slides.add_slide(blank)
            slide.shapes.add_picture(png, 0, 0, prs.slide_width, prs.slide_height)
            add_notes(slide, slide_def.get("speaker_only"))
            print(f"  [baked] {path.name}  <-  {Path(png).name}")
        save_presentation(prs, output, work)
    finally:
        remove_temp(work)
    print(f"[OK] {output.resolve()}  ({len(entries)} 頁)")


def _given_palette(spec: dict) -> dict:
    """design_system.palette when it is a mapping; anything else counts as not written (validate_spec.py reports it)."""
    design = spec.get("design_system")
    palette = design.get("palette") if isinstance(design, dict) else None
    return dict(palette) if isinstance(palette, dict) else {}


def plate_palette(spec: dict) -> dict:
    given = _given_palette(spec)
    if "background" in given and "bg" not in given:
        given["bg"] = given["background"]
    return {**DEFAULT_PALETTE, **given}


def spec_palette_names(spec: dict) -> set[str]:
    """Colour names the spec itself defines (background also counts as bg, as in plate_palette)."""
    given = set(_given_palette(spec))
    return given | {"bg"} if "background" in given else given


def pack_plate(images_dir: Path, output: Path, spec: dict, check_only: bool = False,
               allow_overflow: bool = False, families: list[list[str]] | None = None,
               coverage=font_coverage, ratio_of=line_ratio):
    """Check, then pack a plate deck. coverage(font) -> characters or None; ratio_of(font) -> line height per size."""
    if not check_only:
        check_output(output)
    families = installed_font_families() if families is None else families
    typography = (spec.get("design_system") or {}).get("typography") or {}
    preferences = typography.get("plate_font_preferences") or []
    if isinstance(preferences, str):
        preferences = [preferences]
    elif not isinstance(preferences, list):
        raise SystemExit("design_system.typography.plate_font_preferences 要是字型名稱的清單")
    default_font, substituted = resolve_rounded_font(preferences, families)
    if substituted:
        listed = "、".join(p for p in preferences if isinstance(p, str)) or "（spec 沒指定）"
        print(f"[font] spec 指定的字型 {listed} 本機都沒有完全相同的字族，改用 {default_font}")
    else:
        asked = next((p for p in preferences if isinstance(p, str)
                      and find_font(p, families, exact=True) == default_font), default_font)
        if _norm_font(asked) != _norm_font(default_font):
            print(f"[font] spec 指定的字型「{asked}」改用本機的字族名稱「{default_font}」寫進簡報")
        else:
            print(f"[font] 使用 spec 指定的字型：{default_font}")
    palette = plate_palette(spec)
    defined = spec_palette_names(spec)

    errors: list[str] = []
    warnings: list[str] = []
    fallbacks: set[str] = set()
    unread: set[str] = set()
    named_fonts: dict[str, str | None] = {}

    def use_font(name, where: str) -> str | None:
        key = name if isinstance(name, str) else repr(name)
        if key not in named_fonts:
            found, problem = resolve_named_font(name, families)
            if problem:
                errors.append(f"{where}: {problem}")
            elif _norm_font(found) != _norm_font(name):
                print(f"[font] {where} 寫的「{name}」改用本機的字族名稱「{found}」寫進簡報")
            named_fonts[key] = found
        return named_fonts[key]

    def note_fallback(value) -> None:
        if isinstance(value, str) and not value.startswith("#") and value not in defined and value in palette:
            fallbacks.add(value)

    title_font = (use_font(typography["title_font"], "design_system.typography.title_font")
                  if typography.get("title_font") else default_font)
    body_font = (use_font(typography["body_font"], "design_system.typography.body_font")
                 if typography.get("body_font") else default_font)
    fonts_used: set[str] = set()
    pages = planned_pages(spec)
    for page, name, slide_def in pages:
        if not (images_dir / name).is_file():
            errors.append(f"page {page}: 找不到底圖 {name}")
        slide_bg = slide_def.get("bg") or "bg"
        problem = color_problem(slide_bg, palette)
        if problem:
            errors.append(f"page {page} bg: {problem}")
        note_fallback(slide_bg)
        blocks = slide_def.get("overlay_blocks")
        if not isinstance(blocks, list) or not blocks:
            errors.append(f"page {page}: plate 模式每頁要有非空的 overlay_blocks")
            continue
        for index, block in enumerate(blocks, 1):
            where = f"page {page} overlay_blocks[{index}]"
            btype = block.get("type", "body") if isinstance(block, dict) else None
            if not isinstance(btype, str) or btype not in BLOCK_TYPES:
                errors += check_block(block, where, allow_overflow, palette)[0]
                continue
            font = None
            if btype in TEXT_TYPES:
                own = use_font(block["font"], where) if not _unset(block.get("font")) else None
                font = own or (None if not _unset(block.get("font"))
                               else block_font({**block, "font": None}, default_font, title_font, body_font))
            found, warned = check_block(block, where, allow_overflow, palette,
                                        ratio_of(font) if font else FALLBACK_LINE_RATIO)
            errors += found
            warnings += warned
            for _, value in block_colors(block):
                note_fallback(value)
            text = block.get("text")
            if font and isinstance(text, str):
                fonts_used.add(font)
                chars = coverage(font)
                if chars is None:
                    unread.add(font)
                else:
                    missing = list(dict.fromkeys(ch for ch in text if not ch.isspace()
                                                 and unicodedata.category(ch) != "Cf" and ord(ch) not in chars))
                    if missing:
                        listed = "、".join(f"{ch} U+{ord(ch):04X}" for ch in missing[:20])
                        errors.append(f"{where}: 字型「{font}」沒有這些字：{listed}（PowerPoint 與轉檔程式會拿別的字型補，"
                                      "常是尖角黑體；換一套有這些字的圓體，或改字）")
    for message in warnings:
        print(f"  [warn] {message}")
    for color in sorted(fallbacks):
        print(f"  [warn] design_system.palette 沒有 {color}，用內建預設 {palette[color]}（內建值配深色底；"
              f"淺色底請在 palette 加 {color}）")
    for font in sorted(unread):
        print(f"  [warn] 讀不到字型「{font}」的字表，沒核對缺字；轉圖後看 montage 與 render_check 的字型結果")
    if errors:
        raise SystemExit("plate 檢查沒過，沒有打包：\n- " + "\n- ".join(errors))
    font_summary = "、".join(sorted(fonts_used)) or default_font
    if check_only:
        print(f"[OK] plate 檢查通過：{len(pages)} 頁，字型 {font_summary}")
        return

    prs, blank = new_presentation()
    written: set[str] = set()
    work = make_work(output)
    try:
        for page, name, slide_def in pages:
            slide = prs.slides.add_slide(blank)
            bg_shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
            bg_shape.fill.solid()
            bg_shape.fill.fore_color.rgb = _resolve_color(slide_def.get("bg") or "bg", palette)
            bg_shape.line.fill.background()
            img_path = crop_to_ratio(str(images_dir / name), SLIDE_W_IN, SLIDE_H_IN, work)
            slide.shapes.add_picture(img_path, 0, 0, prs.slide_width, prs.slide_height)
            for block in slide_def["overlay_blocks"]:
                btype = block.get("type", "body")
                if btype in SHAPE_TYPES:
                    block = {key: value for key, value in block.items() if key != "font"}  # shapes have no text
                elif not _unset(block.get("font")):
                    block = {**block, "font": named_fonts[block["font"]]}
                elif "font" in block:  # an empty font means not given
                    block = {key: value for key, value in block.items() if key != "font"}
                font = add_textbox(slide, block, palette, default_font, title_font, body_font)
                if font:
                    written.add(font)
            add_notes(slide, slide_def.get("speaker_only"))
            print(f"  [plate] page {page}  img={name}  blocks={len(slide_def['overlay_blocks'])}")
        save_presentation(prs, output, work)
    finally:
        remove_temp(work)
    print(f"[OK] {output.resolve()}  ({len(pages)} 頁，字型 {'、'.join(sorted(written)) or default_font})")


def main(argv: list[str] | None = None):
    p = argparse.ArgumentParser(description="soil-image-deck／yaml-image-deck 打包 pptx（本機，不上傳）")
    p.add_argument("--images-dir", default="slides/images", help="圖片目錄")
    p.add_argument("--output", default="slides/output.pptx",
                   help="輸出 pptx；同名檔已存在時先移到同資料夾的 _prev/（檔名加時間戳）")
    p.add_argument("--mode", choices=["baked", "plate"], default="baked",
                   help="baked=圖內含文字；plate=底圖+可編輯文字框；要和 spec 的 deck.output_mode 相同")
    p.add_argument("--spec", default=None, help="spec.yaml；plate 必填，baked 也應給（只打包 spec 列出的頁）")
    p.add_argument("--check-only", action="store_true", help="plate：只檢查字型、缺字、底圖與 overlay_blocks，不輸出")
    p.add_argument("--allow-overflow", action="store_true",
                   help="plate：字數估算超框時只警告（估算，轉圖目視確認沒溢出才用）")
    args = p.parse_args(argv)

    images_dir = Path(args.images_dir)
    if not images_dir.is_dir():
        raise SystemExit(f"找不到圖片目錄：{images_dir}")
    output = Path(args.output)
    if not args.check_only:
        check_output(output)
    spec = load_spec(Path(args.spec)) if args.spec else None
    if spec is not None:
        declared = (spec.get("deck") or {}).get("output_mode") if isinstance(spec.get("deck"), dict) else None
        if declared is not None and declared != args.mode:
            raise SystemExit(f"spec 的 deck.output_mode 是 {declared}，--mode 卻是 {args.mode}；兩者要一致"
                             "（plate 的 spec 用 baked 打包會做出沒有文字的簡報）")

    if args.mode == "baked":
        if args.check_only:
            raise SystemExit("--check-only 只用在 plate")
        pack_baked(images_dir, output, spec)
    else:
        if spec is None:
            raise SystemExit("plate 模式需要 --spec <spec.yaml>")
        pack_plate(images_dir, output, spec, args.check_only, args.allow_overflow)


if __name__ == "__main__":
    scratch.stop_cleanly()   # 被要求停止時才會走到清暫存那一步
    main()
AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_PACK_PPTX_PY_51D5CCA4D8

# soil-image-deck/scripts/picture_words.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/picture_words.py")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/picture_words.py" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_PICTURE_WORDS_PY_845ED003C1'
"""Reads the words in the finished slide pictures and says where they do not fit the page. Reminders only.

yaml-image-deck and soil-image-deck carry this same file; change one, copy it to the other (a test in each compares them).

The reading is macOS's own text recognition (Vision, through osascript): on this computer, free, nothing to install, about
0.1 seconds a page (the first time on a computer 10 to 20 seconds). Measured 2026-12-28 on 240 drawn pages in six Chinese
typefaces: every page was recognised as itself, but about one title in ten had one character misread or left out. So this
can tell whose page a picture is, and that a whole line is missing or too many; it cannot check spelling. Read the words.
"""
import difflib
import json
import re
import shutil
import subprocess
import sys
import unicodedata

import scratch
import whole_picture

WIDTHS = (1344, 1920, 960)   # the first for every page; the others when something looks wrong (one size may misread a page, the next not)
BATCH = 30
WORK, COPIES = "picture_words_", re.compile(r"\d+_\d+\.jpg")   # the scratch folder and the small copies in it
SCRIPT = """
ObjC.import("Foundation"); ObjC.import("Vision");
function run(paths) {
  return JSON.stringify(paths.map(function (path) {
    var ask = $.VNRecognizeTextRequest.alloc.init;
    ask.recognitionLevel = 0;
    ask.recognitionLanguages = $(["zh-Hant", "en-US"]);
    ask.usesLanguageCorrection = false;
    var handler = $.VNImageRequestHandler.alloc.initWithURLOptions($.NSURL.fileURLWithPath(path), $({}));
    if (!handler.performRequestsError($([ask]), null)) return null;
    return (ObjC.unwrap(ask.results) || []).map(function (hit) { return ObjC.unwrap(ObjC.unwrap(hit.topCandidates(1))[0].string); });
  }));
}
"""
SAME = str.maketrans("内爲麽説様歩", "內為麼說樣步")   # one character, two forms; Vision may answer with the other


class CannotRead(Exception):
    pass


def letters(text):
    return "".join(ch for ch in unicodedata.normalize("NFKC", str(text)).translate(SAME).casefold() if unicodedata.category(ch)[0] in "LN")


def is_text(line):
    """Two Chinese characters or three Latin letters in a row of reading; less is a dot, a face or a leaf."""
    found = letters(line)
    return sum(ch > "\u2fff" for ch in found) >= 2 or sum("a" <= ch <= "z" for ch in found) >= 3


def read(paths):
    """The lines of words Vision sees in each picture file."""
    if sys.platform != "darwin" or not shutil.which("osascript"):
        raise CannotRead("only macOS has the text recognition this uses")
    lines = []
    for start in range(0, len(paths), BATCH):
        try:
            done = subprocess.run(["osascript", "-l", "JavaScript", "-e", SCRIPT, *map(str, paths[start:start + BATCH])],
                                  stdin=subprocess.DEVNULL, capture_output=True, timeout=180)
            answer = json.loads(done.stdout.decode("utf-8"))
        except (OSError, subprocess.TimeoutExpired, ValueError) as error:
            raise CannotRead(f"macOS text recognition gave no answer ({type(error).__name__})") from error
        if not isinstance(answer, list) or len(answer) != len(paths[start:start + BATCH]) or None in answer:
            raise CannotRead("macOS text recognition could not open a picture")
        lines += answer
    return lines


def look(files, widths):
    """{name: [the lines read at each width]} for {name: picture file}."""
    folder = None
    try:
        scratch.clear(WORK, COPIES)
        folder = scratch.make(WORK)
        copies = []
        for index, path in enumerate(files.values()):
            whole = whole_picture.rgb(whole_picture.upright(whole_picture.read(path)))
            for width in widths:
                copies.append(folder / f"{index}_{width}.jpg")
                whole.resize((width, max(1, round(whole.height * width / whole.width)))).save(copies[-1], quality=92)
        seen = read(copies)
    except (OSError, whole_picture.Broken) as error:   # nowhere to write, or the disk is full
        raise CannotRead(f"no small copies could be made: {error}") from error
    finally:
        if folder:
            shutil.rmtree(folder, ignore_errors=True)
    return {name: seen[index * len(widths):(index + 1) * len(widths)] for index, name in enumerate(files)}


def _shared(one, other):
    return sum(run.size for run in difflib.SequenceMatcher(None, one, other, autojunk=False).get_matching_blocks())


def _found(line, seen):
    """How much of one line of the page's words is in the lines read: 1 is all of it, 0 when less than half is."""
    line = letters(line)
    if line in "".join(map(letters, seen)):
        return 1.0
    part = max((_shared(line, letters(other)) for other in seen), default=0) / len(line)
    return part if part >= 0.5 else 0.0


def _score(words, seen):
    lengths = [len(letters(line)) for line in words]
    return sum(_found(line, seen) * length for line, length in zip(words, lengths)) / sum(lengths)


def _extra(words, seen, prompt):
    """Lines read that are not the page's words, or have more than them: labels side by side may be read as one line. What is
    half like one of them may be that one misread (肯架 for 骨架), unless the prompt asked for it (之後 beside 之前)."""
    extra, prompt, known = [], letters(prompt), "".join(map(letters, words))
    for line in filter(is_text, seen):
        left = letters(line)
        for word in sorted(map(letters, words), key=len, reverse=True):
            left = left.replace(word, "\0")
        close = max((_shared(part, letters(word)) / len(part) for part in left.split("\0") if part for word in words), default=0)
        parts = list(filter(is_text, left.split("\0")))
        if parts and (close < 0.5 or any(part in prompt and part not in known for part in parts)):
            extra.append(line.strip())
    return extra


def remarks(pages, look=look):
    """[(kind, page name, text)] for pages {name: (number, picture file, lines of its words, prompt)}; raises CannotRead.
    A page without words (every plate) should have none in its picture.
    kind: "page" (the words are another page's), "none", "missing" or "extra"."""
    if not pages:
        return []
    words = {name: [line for line in page[2] if letters(line)] for name, page in pages.items()}
    looks = look({name: page[1] for name, page in pages.items()}, WIDTHS[:1])

    def best(name, lines):
        return max(looks[name], key=lambda seen: _score(lines, seen))

    def unseen(name):
        return [line for line in words[name] if len(letters(line)) > 2 and not any(_found(line, seen) for seen in looks[name])]

    doubtful = {name: pages[name][1] for name in pages if words[name] and (_score(words[name], looks[name][0]) < 0.8 or unseen(name))}
    if doubtful:
        for name, seen in look(doubtful, WIDTHS[1:]).items():
            looks[name] = looks[name] + seen

    own = {name: _score(words[name], best(name, words[name])) if words[name] else None for name in pages}
    size = {name: sum(len(letters(line)) for line in words[name]) for name in pages}
    fits = {}   # (page, other page): how well the other page's words fit this page's picture
    for name in pages:
        for other in pages:
            if other == name or not words[other] or words[other] == words[name]:
                continue
            seen = best(name, words[other])
            total = sum(len(letters(line)) for line in seen)
            explained = sum(_found(line, seen) * len(letters(line)) for line in words[other]) / total if total else 0
            fits[name, other] = _score(words[other], seen) if explained >= 0.5 else 0
    nearest = {name: max((other for other in pages if fits.get((name, other))), key=lambda other: (fits[name, other], size[other]), default=None) for name in pages}

    def like_another(name):
        """第1課 and 第2課 nearly fit each other's pictures. Then the other page's words must be there to the last character,
        and either two characters or more tell the pages apart, or the pictures have gone round among such pages."""
        def exact(page):
            return own[page] is not None and own[page] < 1 and nearest[page] and fits[page, nearest[page]] == 1
        if not exact(name):
            return False
        if (1 - own[name]) * size[name] > 1.5:
            return True
        page, seen = nearest[name], set()
        while page != name and page not in seen and exact(page):
            seen.add(page)
            page = nearest[page]
        return page == name

    found = []
    for name in pages:
        seen = best(name, words[name]) if words[name] else looks[name][0]
        text = [line for line in seen if is_text(line)]
        other = nearest[name]
        if other and (fits[name, other] >= 0.7 and (own[name] or 0) < 0.5 or like_another(name)):
            found.append(("page", name, other))
        elif words[name] and own[name] < 0.3 and (size[name] > 2 or size[name] == 2 and text):   # one or two characters are often not read
            found.append(("none", name, " / ".join(text)))
        else:
            missing, extra = unseen(name), _extra(words[name], seen, pages[name][3])
            found += [("missing", name, " / ".join(missing))] if missing else []
            found += [("extra", name, " / ".join(extra))] if extra else []
    return found
AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_PICTURE_WORDS_PY_845ED003C1

# soil-image-deck/scripts/render_check.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/render_check.py")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/render_check.py" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_RENDER_CHECK_PY_AB5E4B3FDA'
#!/usr/bin/env python3
"""Render a packed deck back to images and build a contact sheet, after checking its fonts.

Written for soil-image-deck and yaml-image-deck (2026-11-28); not from upstream.

  python-tools-python render_check.py --pptx slides/output.pptx --out-dir slides/render [--spec spec.yaml]

1. Lists every font the PPTX names (Latin and East Asian) and stops when one is not installed,
   because the converter would silently swap it (global rule: check the document's fonts first).
2. Converts with LibreOffice (headless) to PDF, then to one PNG per page with pdftoppm (PyMuPDF when pdftoppm is
   missing). (2026-12-21 acceptance) LibreOffice runs with its own profile, not the normal one, so a LibreOffice that is
   already running (it holds the normal profile and takes over the conversion, then quits) is left alone. Headless
   LibreOffice reads fonts only from its bundled set and the profile's user/fonts folder, so that folder is a link to the
   normal profile's one: the same fonts and fc_local.conf are used. The profile lives at a fixed path,
   $AGENT_DATA_HOME/render-check/lo-profile (default ~/.local/share/agent-tools), because fontconfig keys its cache by
   folder path: a new path per run left about 8 MB of cache behind and rescanned every font each time. A file lock keeps
   two runs off it; a run that finds it busy, or cannot lock (Windows has no fcntl), uses a one-off profile in its
   temporary folder. When the
   link cannot be made at all (Windows without the right to make links), it falls back to the normal profile.
3. Compares the page count with the spec (or the PPTX), flags blank pages, and writes montage.png.
4. (2026-12-21) Reads the fonts embedded in the PDF (pdffonts, or PyMuPDF) and fails when a font the PPTX
   names is not among them, i.e. the converter swapped it. Font names must match an installed family
   exactly: a near name such as "Yuanti" for "Yuanti TC" passed the old check and rendered in Hiragino Sans.
5. Writes everything it printed to render_check.txt in --out-dir, so the QA result stays with the render.
6. (2026-12-21 review) PostScript names come from fc-list; without a working fontconfig, from the font files read
   with fontTools (pack_pptx.font_faces, cached). With fontTools the named styles of variable fonts read from the
   files are always added: fontconfig lists the style at the default position under nameID 6 (OpenSans-Regular),
   while LibreOffice embeds the style's own name (OpenSansRoman-Regular). With neither source, or when a named
   font is in none of the sources used, the last line is UNVERIFIED and the exit code 3, never PASS. A font in the PDF that
   the PPTX does not name is a WARN (usually a missing glyph filled from another font). The report is written
   even when the check crashes; the previous montage, report, PDF and page images move to _prev/<time>/.
7. (2026-12-21 second review) --allow-missing-fonts still converts, but a missing or swapped font makes the
   verdict UNVERIFIED (exit 3), never PASS. The report path is printed first and the verdict is the last line,
   on screen and in render_check.txt.
8. (2026-12-28) Told to stop (kill, a closed terminal), it ends LibreOffice and clears its temporary folder first.
9. (2026-12-28) Reads every picture inside the PPTX to its last byte and fails when one is cut short or damaged, on a
   page or in a layout: the converter draws what there is of it, so half a black page used to pass. One too large to
   read is only pointed out.
Nothing is uploaded. Exit 0 PASS, 1 FAIL, 3 UNVERIFIED.
"""
from __future__ import annotations

import argparse
import contextlib
import datetime
import html
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
from xml.etree import ElementTree
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scratch  # noqa: E402
from pack_pptx import file_faces, find_font, font_faces, installed_font_families  # noqa: E402
from spec_yaml import read_spec  # noqa: E402
import whole_picture  # noqa: E402

THEME_FONT = re.compile(r"^\+(mn|mj)-")
SOFFICE_CANDIDATES = ["soffice", "libreoffice", "/Applications/LibreOffice.app/Contents/MacOS/soffice"]
PICTURE_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tif", ".tiff", ".webp"}
SUBSET_PREFIX = re.compile(r"^[A-Z]{6}\+")


def _norm_ps(value: str) -> str:
    return re.sub(r"[^0-9a-z]", "", value.casefold())


NO_FONT_TABLE = "這台沒有 fontconfig 也沒有 fontTools，轉檔字型無法核對；補裝 fontconfig 或 fontTools 後重跑"


def fonttools_available() -> bool:
    try:
        import fontTools.ttLib  # noqa: F401
    except ImportError:
        return False
    return True


def name_sources() -> tuple[bool, bool]:
    """(fc-list listed the fonts, fontTools can read the font files)."""
    return any(face.get("source") == "fc-list" for face in font_faces()), fonttools_available()


def postscript_names() -> dict[str, set[str]] | None:
    """Installed family name (normalised, every alias) -> PostScript names of its faces.

    From fc-list, plus the named styles of variable fonts read from the files when fontTools is there; without
    fontconfig, from the font files alone. None when neither is available: the caller then reports UNVERIFIED.
    A family with no PostScript name here cannot be checked either; the caller reports it as UNVERIFIED.
    """
    listed, readable = name_sources()
    if not listed and not readable:
        return None
    faces = list(font_faces())
    if listed and readable:
        faces += [face for face in file_faces() if face.get("instance")]
    table: dict[str, set[str]] = {}
    for face in faces:
        if not face["ps"]:
            continue
        for family in face["families"]:
            table.setdefault("".join(family.casefold().split()), set()).add(_norm_ps(face["ps"]))
    return table


def pdf_fonts(pdf: Path) -> list[str] | None:
    """Base names of the fonts embedded in pdf (subset prefix removed); None when no reader is available."""
    if shutil.which("pdffonts"):
        done = subprocess.run(["pdffonts", str(pdf)], capture_output=True, text=True)
        if done.returncode == 0:
            names = []
            for line in done.stdout.splitlines()[2:]:
                parts = line.split()
                if parts and parts[0] != "[none]":
                    names.append(SUBSET_PREFIX.sub("", parts[0]))
            return names
    try:
        import pymupdf as fitz
    except ImportError:
        try:
            import fitz  # older PyMuPDF
        except ImportError:
            return None
    names = []
    with fitz.open(pdf) as document:
        for page in document:
            for font in page.get_fonts():
                if font[3]:
                    names.append(SUBSET_PREFIX.sub("", font[3]))
    return names


def swapped_fonts(used: list[str], embedded: list[str], table: dict[str, set[str]]) -> tuple[list[str], list[str]]:
    """(fonts the PDF does not contain, fonts that could not be checked) for the families named in the PPTX."""
    have = {_norm_ps(name) for name in embedded}
    swapped, unknown = [], []
    for family in used:
        faces = table.get("".join(family.casefold().split()))
        if not faces:
            unknown.append(family)
        elif not faces & have:
            swapped.append(family)
    return swapped, unknown


def extra_fonts(used: list[str], embedded: list[str], table: dict[str, set[str]]) -> list[str]:
    """Fonts in the PDF that belong to none of the families the PPTX names (a missing glyph was filled)."""
    expected: set[str] = set()
    for family in used:
        expected |= table.get("".join(family.casefold().split()), set())
    return sorted({name for name in embedded if _norm_ps(name) not in expected})


def keep_previous_render(out_dir: Path, keep: set[Path]) -> Path | None:
    """Move the last run's montage, report, PDF and page images into _prev/<time>/ (nothing is deleted)."""
    old = [path for path in [out_dir / "montage.png", out_dir / "render_check.txt", out_dir / "deck.pdf",
                             *sorted(out_dir.glob("page-*.png"))]
           if path.is_file() and path.resolve() not in keep]
    if not old:
        return None
    target = out_dir / "_prev" / datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    count = 1
    while target.exists():
        target = target.with_name(f"{target.name.split('-v')[0]}-v{count}")
        count += 1
    target.mkdir(parents=True)
    for path in old:
        shutil.move(str(path), str(target / path.name))
    return target


def fonts_used(pptx: Path) -> list[str]:
    """Typefaces named in the slides (theme references such as +mn-lt are skipped)."""
    names: set[str] = set()
    with zipfile.ZipFile(pptx) as archive:
        for member in archive.namelist():
            if re.fullmatch(r"ppt/slides/slide\d+\.xml", member):
                xml = archive.read(member).decode("utf-8", errors="replace")
                for tag, face in re.findall(r"<a:(latin|ea|cs)\b[^>]*\btypeface=\"([^\"]*)\"", xml):
                    if face and not THEME_FONT.match(face):
                        names.add(face)
    return sorted(names)


def slide_count(pptx: Path) -> int:
    with zipfile.ZipFile(pptx) as archive:
        return sum(1 for m in archive.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", m))


def broken_pictures(pptx: Path, unchecked: list[str] | None = None) -> list[str]:
    """What to say about the pictures in the deck that cannot be read whole, with the place that shows them. unchecked gets
    what to say about those too large to read: nothing is known to be wrong with them."""
    found, holders = [], {}

    def targets(part: str) -> dict[str, str]:
        """{relation id: the part it points to} of one part."""
        folder, name = posixpath.split(part)
        listed = f"{folder}/_rels/{name}.rels"
        if listed not in archive.namelist():
            return {}
        return {each.get("Id"): posixpath.normpath(posixpath.join("/", folder, each.get("Target", ""))).lstrip("/")
                for each in ElementTree.fromstring(archive.read(listed)) if each.get("TargetMode") != "External"}

    def place(name: str) -> tuple[str, str]:
        """(where the picture is seen, what to do about it)"""
        parts = holders.get(name, [])
        listed = [str(numbers[part]) for part in parts if part in numbers]
        if listed:
            return f"第 {'、'.join(listed)} 頁", "用完整的原圖重新打包，沒有原圖就重畫這一頁"
        for part in parts:
            kind = next((kind for folder, kind in (("ppt/slideLayouts/", "版面配置"), ("ppt/slideMasters/", "投影片母片")) if part.startswith(folder)), None)
            if kind:
                title = re.search(r'<p:cSld[^>]*\bname="([^"]+)"', archive.read(part).decode("utf-8", errors="replace"))
                seen = f"第 {'、'.join(map(str, used[part]))} 頁用到" if part in used else "沒有頁面用到"
                return f"{kind}{f'「{html.unescape(title[1])}」' if title else ''}（{seen}）", "在 PowerPoint 的「檢視」→「投影片母片」換掉或刪掉這張圖"
        return "簡報裡（沒有頁面、版面配置或母片用到）", "用完整的原圖換掉，或刪掉這張圖"

    with zipfile.ZipFile(pptx) as archive:
        slides = targets("ppt/presentation.xml")
        order = [value for each in ElementTree.fromstring(archive.read("ppt/presentation.xml")).iter() if each.tag.endswith("}sldId")
                 for key, value in each.items() if key.endswith("}id")]
        numbers = {slides[relation]: number for number, relation in enumerate(order, 1) if relation in slides}
        used: dict[str, list[int]] = {}   # the pages of each layout and master
        for slide, number in numbers.items():
            for layout in [part for part in targets(slide).values() if part.startswith("ppt/slideLayouts/")]:
                for part in [layout, *(part for part in targets(layout).values() if part.startswith("ppt/slideMasters/"))]:
                    used.setdefault(part, []).append(number)
        for part in [*numbers, *(name for name in archive.namelist() if re.fullmatch(r"ppt/slide(Layout|Master)s/[^/]+\.xml", name))]:
            for target in dict.fromkeys(targets(part).values()):
                holders.setdefault(target, []).append(part)
        for name in archive.namelist():
            if name.startswith("ppt/media/") and posixpath.splitext(name)[1].lower() in PICTURE_SUFFIXES:
                try:
                    whole_picture.read(archive.read(name))
                except whole_picture.TooLarge as error:
                    if unchecked is not None:
                        unchecked.append(f"{place(name)[0]}的圖太大（{posixpath.basename(name)}：{error}），沒有檢查是不是完整；用寬 3840 像素的圖就夠")
                except Exception as error:   # the picture, or its place in the archive
                    where, remedy = place(name)
                    found.append(f"{where}的圖壞了（{posixpath.basename(name)}：{error}）；{remedy}")
    return found


def find_soffice() -> str | None:
    for candidate in SOFFICE_CANDIDATES:
        found = shutil.which(candidate) or (candidate if Path(candidate).is_file() else None)
        if found:
            return found
    return None


def libreoffice_font_folder() -> Path | None:
    """The normal profile's user/fonts folder: headless LibreOffice reads fonts only from there and its bundled set."""
    candidates = [Path.home() / "Library" / "Application Support" / "LibreOffice" / "4" / "user" / "fonts",
                  Path.home() / ".config" / "libreoffice" / "4" / "user" / "fonts"]
    if os.environ.get("APPDATA"):
        candidates.append(Path(os.environ["APPDATA"]) / "LibreOffice" / "4" / "user" / "fonts")
    return next((folder for folder in candidates if folder.is_dir()), None)


def profile_home() -> Path:
    """Where the shared profile lives (local data that can be rebuilt; nothing personal is kept there)."""
    base = os.environ.get("AGENT_DATA_HOME")
    return (Path(base) if base else Path.home() / ".local" / "share" / "agent-tools") / "render-check"


def prepare_profile(profile: Path, fonts: Path | None) -> bool:
    """Make profile/user/fonts a link to fonts (no link when there is no font folder); False when it cannot."""
    try:
        link = profile / "user" / "fonts"
        link.parent.mkdir(parents=True, exist_ok=True)
        if link.is_symlink() and (fonts is None or os.readlink(link) != str(fonts)):
            link.unlink()  # the font folder moved or went away
        if fonts is not None and not link.is_symlink():
            os.symlink(fonts, link, target_is_directory=True)  # fails when a real folder is in the way
        (profile / ".lock").unlink(missing_ok=True)  # LibreOffice's own lock, left by a run that was killed
    except OSError:
        return False
    return True


@contextlib.contextmanager
def libreoffice_profile(work: Path):
    """Yield (the -env option, a note for errors). The shared profile while this run holds its lock; otherwise a one-off
    profile under work; ([], ...) keeps the normal profile when the font link cannot be made."""
    fonts = libreoffice_font_folder()
    lock = None
    try:
        import fcntl

        home = profile_home()
        home.mkdir(parents=True, exist_ok=True)
        lock = open(home / "lock", "w")
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except (ImportError, OSError):  # no fcntl (Windows), not writable, or another run holds it
        if lock is not None:
            lock.close()
        lock = None
    try:
        shared = profile_home() / "lo-profile"
        if lock is not None and prepare_profile(shared, fonts):
            yield ["-env:UserInstallation=" + shared.resolve().as_uri()], f"（還是不行就刪掉 {shared} 再試，下次會重建）"
        elif prepare_profile(work / "lo-profile", fonts):
            yield ["-env:UserInstallation=" + (work / "lo-profile").resolve().as_uri()], ""
        else:
            yield [], "（用的是平常的設定檔，開著 LibreOffice 視窗時會這樣；先關掉再試）"
    finally:
        if lock is not None:
            lock.close()


def to_pdf(pptx: Path, work: Path) -> Path:
    soffice = find_soffice()
    if not soffice:
        raise RuntimeError("找不到 LibreOffice（soffice）；先安裝，或在 PowerPoint／Keynote 匯出 PDF 後用 --pdf 給它")
    with libreoffice_profile(work) as (profile, hint):
        try:
            done = scratch.run([soffice, *profile, "--headless", "--convert-to", "pdf", "--outdir", str(work), str(pptx)],
                               timeout=600, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        except subprocess.TimeoutExpired:
            raise RuntimeError("LibreOffice 10 分鐘內沒轉完" + hint)
    pdf = work / (pptx.stem + ".pdf")
    if done.returncode != 0 or not pdf.is_file():
        raise RuntimeError("LibreOffice 轉 PDF 失敗" + hint + "：" + (done.stderr or done.stdout)[-300:])
    return pdf


def pdf_to_pngs(pdf: Path, out_dir: Path, dpi: int) -> list[Path]:
    if shutil.which("pdftoppm"):
        subprocess.run(["pdftoppm", "-png", "-r", str(dpi), str(pdf), str(out_dir / "page")], check=True)
    else:
        try:
            import pymupdf as fitz
        except ImportError:
            try:
                import fitz  # older PyMuPDF
            except ImportError:
                raise RuntimeError("需要 pdftoppm（poppler）或 PyMuPDF 才能把 PDF 轉成圖")
        with fitz.open(pdf) as document:
            for index, page in enumerate(document, 1):
                page.get_pixmap(dpi=dpi).save(str(out_dir / f"page-{index:02d}.png"))
    return sorted(out_dir.glob("page-*.png"), key=lambda p: int(re.findall(r"\d+", p.stem)[-1]))


def is_blank(png: Path) -> bool:
    from PIL import Image

    with Image.open(png) as image:
        low, high = image.convert("L").getextrema()
    return high - low < 8


def montage(pages: list[Path], target: Path, columns: int = 4, width: int = 480) -> Path:
    from PIL import Image, ImageDraw

    thumbs = []
    for page in pages:
        with Image.open(page) as image:
            image = image.convert("RGB")
            height = round(image.height * width / image.width)
            thumbs.append(image.resize((width, height)))
    gap = 16
    rows = (len(thumbs) + columns - 1) // columns
    cell_h = max(t.height for t in thumbs) + gap + 18
    sheet = Image.new("RGB", (columns * (width + gap) + gap, rows * cell_h + gap), "white")
    draw = ImageDraw.Draw(sheet)
    for index, thumb in enumerate(thumbs):
        x = gap + (index % columns) * (width + gap)
        y = gap + (index // columns) * cell_h
        sheet.paste(thumb, (x, y + 18))
        draw.text((x, y), f"{index + 1}", fill="black")
    sheet.save(target)
    return target


def check(a: argparse.Namespace, say) -> int:
    if not a.pptx.is_file():
        say(f"FAIL：找不到 {a.pptx}")
        return 1
    unverified: list[str] = []
    fonts = fonts_used(a.pptx)
    families = installed_font_families() if fonts else []
    # 轉檔程式照名稱找字族，差一點就會換字，所以這裡只認完全相同的字族名稱（不分大小寫與空白）。
    missing = [name for name in fonts if not find_font(name, families, exact=True)]
    say(f"fonts_used={', '.join(fonts) or '（沒有指定，baked 圖片頁）'} missing={', '.join(missing) or '無'}")
    if missing and not a.allow_missing_fonts:
        say("FAIL：上面這些字型沒裝（名稱要和字族完全相同），轉檔程式會悄悄換字。先裝字型（LibreOffice 無頭模式只讀"
            "它自己的字型資料夾，見全域〈文件轉圖字型〉），或改 spec 的字型名稱重新打包。")
        return 1
    if missing:
        unverified.append(f"{', '.join(missing)} 沒裝，用 --allow-missing-fonts 照轉，畫面上的字型不對")

    expected = slide_count(a.pptx)
    if a.spec:
        spec, problem = read_spec(a.spec)
        if problem or not isinstance(spec, dict) or not isinstance(spec.get("slides"), list):
            say(f"FAIL：規格讀不出來或沒有 slides 清單：{problem or a.spec}")
            return 1
        expected_spec = len(spec["slides"])
        if expected_spec != expected:
            say(f"FAIL：PPTX 有 {expected} 頁，spec 有 {expected_spec} 頁")
            return 1

    unchecked: list[str] = []
    problems = broken_pictures(a.pptx, unchecked)
    for remark in unchecked:
        say(f"WARN：{remark}")
    try:
        if a.pdf:
            pdf = a.pdf
            pages = pdf_to_pngs(pdf, a.out_dir, a.dpi)
        else:
            with tempfile.TemporaryDirectory(prefix="render_check_") as work:
                converted = to_pdf(a.pptx, Path(work))
                pdf = a.out_dir / "deck.pdf"
                shutil.copyfile(converted, pdf)
            pages = pdf_to_pngs(pdf, a.out_dir, a.dpi)
    except (RuntimeError, subprocess.CalledProcessError, OSError) as error:
        for problem in (*problems, error):
            say(f"FAIL：{problem}")
        return 1
    if len(pages) != expected:
        problems.append(f"轉出 {len(pages)} 頁，PPTX 有 {expected} 頁")
    blank = [p.name for p in pages if is_blank(p)]
    if blank:
        problems.append("空白頁：" + "、".join(blank))
    if fonts:
        embedded = pdf_fonts(pdf)
        table = postscript_names() if embedded is not None else None
        if embedded is not None:
            say(f"pdf_fonts={', '.join(sorted(set(embedded))) or '無'}")
        if embedded is None:
            unverified.append("讀不到 PDF 內嵌的字型（沒有 pdffonts 也沒有 PyMuPDF；裝 Homebrew 的 poppler 後重跑）")
        elif table is None:
            unverified.append(NO_FONT_TABLE)
        else:
            swapped, unknown = swapped_fonts(fonts, embedded, table)
            unknown_installed = [name for name in unknown if name not in missing]
            if unknown_installed:
                listed, readable = name_sources()
                where = ("fc-list 與字型檔都" if listed and readable else "fc-list " if listed else "字型檔裡")
                unverified.append(f"{where}查不到 {', '.join(unknown_installed)} 的 PostScript 名稱，轉檔字型無法核對")
            if swapped:
                message = f"轉出的 PDF 沒有用到 {', '.join(swapped)}，轉檔時被換成別的字"
                if a.allow_missing_fonts:
                    say(f"WARN：{message}（已用 --allow-missing-fonts 放行，畫面不能當成品樣子）")
                    unverified.append(message)
                else:
                    problems.append(message + "；確認轉檔程式看得到這套字（全域〈文件轉圖字型〉）")
            extra = extra_fonts(fonts, embedded, table) if not unknown else []
            if extra:
                say(f"WARN：PDF 另外用到 PPTX 沒指定的字型 {', '.join(extra)}：多半是指定的字型缺字、被別的字補上，"
                    "看 montage 確認那些字的字形")
    if pages:
        sheet = montage(pages, a.out_dir / "montage.png")
        say(f"montage={sheet.resolve()}")
    for problem in problems:
        say(f"FAIL：{problem}")
    if problems:
        return 1
    if unverified:
        say("UNVERIFIED：字型沒有核對到（" + "；".join(unverified) + "）。這不算通過")
        return 3
    say(f"PASS：{len(pages)} 頁都轉出來了；打開 montage.png 逐頁看文字、裁切與字型，plate 再看文字有沒有溢出框")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pptx", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True,
                    help="轉出的 page-N.png、montage.png 與 render_check.txt（這次的檢查紀錄）放這裡")
    ap.add_argument("--spec", type=Path, help="spec.yaml：頁數要和 slides 一致")
    ap.add_argument("--pdf", type=Path, help="已經匯出的 PDF（不用 LibreOffice 轉）")
    ap.add_argument("--dpi", type=int, default=72)
    ap.add_argument("--allow-missing-fonts", action="store_true",
                    help="字型沒裝或轉檔時被換掉也照轉（轉出的畫面字型不對，不能當成品樣子）")
    a = ap.parse_args(argv)

    lines: list[str] = []

    def say(line: str) -> None:
        print(line)
        lines.append(line)

    a.out_dir.mkdir(parents=True, exist_ok=True)
    report = a.out_dir / "render_check.txt"
    print(f"report={report.resolve()}")  # first, so the last line printed is always the verdict
    code = 1
    try:
        previous = keep_previous_render(a.out_dir, {a.pdf.resolve()} if a.pdf else set())
        if previous:
            say(f"previous={previous.resolve()}（上一次的總覽與紀錄）")
        code = check(a, say)
    except Exception as error:  # the report must not keep the last run's PASS
        say(f"FAIL：{type(error).__name__}: {error}")
        code = 1
    finally:
        report.write_text(f"pptx={a.pptx.resolve()}\nexit={code}\n" + "\n".join(lines) + "\n", encoding="utf-8")
    return code


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):   # a console that cannot show a character still gets the line number
        sys.stdout.reconfigure(errors="backslashreplace")
    scratch.stop_cleanly()   # else LibreOffice runs on, and its temporary folder stays, when this is told to stop
    sys.exit(main())
AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_RENDER_CHECK_PY_AB5E4B3FDA

# soil-image-deck/scripts/scratch.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/scratch.py")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/scratch.py" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_SCRATCH_PY_4AB354FCC2'
"""Scratch folders that clean up after themselves, also when the run before was killed, and programs that end with this one.

yaml-image-deck and soil-image-deck carry this same file; change one, copy it to the other (a test in each compares them).
A folder is only ever deleted when it is certainly one of these: our prefix, our note in it, otherwise only files we
name ourselves, untouched for a day, and the process that made it gone. Without the note it is left, also when it is empty.
"""
import atexit
import json
import os
from pathlib import Path
import platform
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time

OWNER = "owner.json"   # whose folder it is: {"pid", "host"}
OLD = 24 * 3600        # seconds; no run takes this long
_held = None           # while a program is being started: the requests to stop that came in the meantime


def make(prefix, folder=None):
    """A new scratch folder in folder (the system's temporary place when None). OSError when it cannot be made."""
    work = Path(tempfile.mkdtemp(dir=folder, prefix=prefix))
    atexit.register(shutil.rmtree, work, ignore_errors=True)   # a stop may come just before the caller's own clearing begins
    try:
        (work / OWNER).write_text(json.dumps({"pid": os.getpid(), "host": platform.node()}), encoding="utf-8")
    except BaseException:
        shutil.rmtree(work, ignore_errors=True)
        raise
    return work


def remove(work):
    """Delete a scratch folder, its note last: what could not be deleted is then still known as ours the next time."""
    for path in sorted(work.iterdir(), key=lambda path: path.name == OWNER):
        path.unlink(missing_ok=True)
    work.rmdir()


def clear(prefix, names, folder=None):
    """Delete the folders killed runs left in folder; names is a compiled pattern for the files that are ours. Returns what
    was deleted. What cannot be deleted is left for the next time."""
    gone = []
    try:
        candidates = list(Path(folder or tempfile.gettempdir()).glob(f"{prefix}*"))
    except OSError:
        return gone
    for work in candidates:
        try:
            if work.is_symlink() or not work.is_dir():
                continue
            if not (work / OWNER).is_file():   # someone's own folder that happens to have such a name
                continue
            files = list(work.iterdir())
            if not all(path.is_file() and not path.is_symlink() and (path.name in (OWNER, ".DS_Store") or names.fullmatch(path.name)) for path in files):
                continue
            newest = max(path.lstat().st_mtime for path in [work, *files])
            if time.time() - newest < OLD or in_use(work):
                continue
            remove(work)
            gone.append(work.name)
        except OSError:
            continue
    return gone


def in_use(work):
    """Whether the process that made the folder still runs on this computer. Another computer's (a shared drive) is judged by
    its age alone; so is a folder whose note cannot be read."""
    try:
        owner = json.loads((work / OWNER).read_text(encoding="utf-8"))
        if owner["host"] != platform.node():
            return False
        pid = int(owner["pid"])
    except (OSError, ValueError, KeyError, TypeError, OverflowError, RecursionError):
        return False
    if pid <= 0:   # 0 and below mean groups of processes
        return False
    if os.name == "nt":   # os.kill would end the process there
        listed = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace").stdout
        return str(pid) in listed.split()
    try:
        os.kill(pid, 0)
    except (ProcessLookupError, OverflowError):
        return False
    except PermissionError:
        pass
    return True


def stop_cleanly():
    """Make a request to stop (kill, a closed terminal) an ordinary exit, so that the scratch folders are cleared. Once: a
    second request must not interrupt the clearing."""
    def stop(number, _frame):
        for name in ("SIGTERM", "SIGHUP"):
            if hasattr(signal, name):
                signal.signal(getattr(signal, name), signal.SIG_IGN)
        if _held is None:
            sys.exit(128 + number)
        _held.append(SystemExit(128 + number))
    for name in ("SIGTERM", "SIGHUP"):
        # a run started with nohup has SIGHUP ignored already; leave it so
        if hasattr(signal, name) and signal.getsignal(getattr(signal, name)) is not signal.SIG_IGN:
            signal.signal(getattr(signal, name), stop)


def run(command, timeout=None, patience=0, **options):
    """subprocess.run() for a program that would go on by itself: when this one is stopped, by a request, Ctrl-C or an
    error, it is ended first. patience: seconds it gets to clear up after itself; 0 ends it at once.
    A request that comes while it is being started waits until it is known which program to end."""
    global _held
    child, keyboard, asked = None, None, []
    try:
        _held = asked
        if threading.current_thread() is threading.main_thread() and signal.getsignal(signal.SIGINT) is signal.default_int_handler:
            keyboard = signal.signal(signal.SIGINT, lambda *_: asked.append(KeyboardInterrupt()))
        try:
            child = subprocess.Popen(command, **options)
        finally:
            _held = None
            if keyboard:
                signal.signal(signal.SIGINT, keyboard)
        if asked:
            raise asked[0]
        out, said = child.communicate(timeout=timeout)
    except BaseException as reason:
        if child:
            _end(child, patience, isinstance(reason, KeyboardInterrupt))
        if asked:   # also when the program could not be started
            raise asked[0] from None
        raise
    return subprocess.CompletedProcess(command, child.returncode, out, said)


def _end(child, patience, told):
    """told: it had the same Ctrl-C, so it is on its way out already."""
    for ask in ([] if not patience else [child.terminate] if not told else [lambda: None, child.terminate]):
        ask()
        try:
            child.communicate(timeout=patience)
            return
        except subprocess.TimeoutExpired:
            continue
    child.kill()
    child.communicate()
AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_SCRATCH_PY_4AB354FCC2

# soil-image-deck/scripts/spec_yaml.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/spec_yaml.py")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/spec_yaml.py" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_SPEC_YAML_PY_D602488380'
"""Read spec.yaml for the scripts in this folder: the data, or one message that names the line to fix.

yaml-image-deck and soil-image-deck carry the same file; keep the two in step (soil-image-deck's tests compare them).
"""
from pathlib import Path
import re

import yaml

HINT = ("Usual causes: text that contains ': ' or ' #', or starts with a quote, [, {, *, & or @, without quotes around the whole "
        "value; a quote or bracket that is never closed; no space after the colon, or a full-width one (：); a backslash inside "
        "double quotes (use single quotes); a tab, or lines of one block that do not start in the same column.")


class _Loader(yaml.SafeLoader):
    def construct_object(self, node, deep=False):
        try:
            return super().construct_object(node, deep)
        except (ValueError, KeyError, IndexError, AttributeError) as error:   # not what it looks like (2026-02-30) or is tagged (!!bool 對)
            raise yaml.constructor.ConstructorError(
                None, None, f"this value cannot be read as {node.tag.rsplit(':', 1)[-1]} ({error}); put quotes around it when it is meant as text",
                node.start_mark) from error


def _place(mark, text):
    """Counted the way editors do; PyYAML also breaks lines at U+0085, U+2028 and U+2029."""
    line = len(re.findall("\r\n?|\n", text[:mark.index]))
    shown = re.split("\r\n?|\n", text)[line].strip()
    return f"line {line + 1}, column {mark.column + 1}: " + (shown[:80] or "(nothing left on this line)")


COLOUR = re.compile(r"\s*(#(?:[0-9A-Fa-f]{8}|[0-9A-Fa-f]{6}))(?!\w)")   # "notes: #123 ..." is a remark; validate_spec.py finds an empty palette entry
ENTRY = re.compile(r"(?:-\s+)?[\w.-]+\s*:(?:\s|$)|[^\"'#:,]{1,30}:\s+[\"'#]|-\s")   # "key: ...", "my key: "..." or "- item"
SPACED_KEY = re.compile(r"[^\"'#:,，。；]{1,12}:\s+\S")   # "主 色: 深藍": taken for a key only in the very column of the one above
# 深藍" is a slip. After a number, a Latin letter or a blank (27", 5cm", 按 "), or with more quotes in the text, it may be meant.
STRAY_QUOTE = re.compile(r"^[^\"]*[\u3000-\u303f\u3400-\u9fff\uff01-\uff0f\uff1a-\uff20]\"$")
MAYBE_STRAY = re.compile(r"\"$|[\u3400-\u9fff.!?…]'$")
# In double quotes "\theta" is a tab and "heta", without a word. No text on a slide holds the other control characters, so
# \a \b \e \f before a letter are always LaTeX; \t \r \n, and \v \L \N \P (line breaks in text taken from PowerPoint), are when
# they spell a command.
LATEX = re.compile(
    r"(?<!\\)(?:\\\\)*\\([abef][A-Za-z]+|(?:v(?:ec|ar[a-z]+|ar[A-Z][a-z]+|ert|dots|ee|Dash|dash)|Lambda|Leftarrow|Leftrightarrow|Longrightarrow|Longleftrightarrow|Pi|Phi|Psi|Pr"
    r"|rho|right[a-z]*|rvert|rVert|rangle|rceil|rfloor|rm|theta|times|text[a-z]*|tau|triangle[a-z]*|therefore|tfrac|tilde|tanh"
    r"|nabla|notin|newline|nonumber|nleq|ngeq|tbinom|tiny)(?![A-Za-z]))")
MAYBE_LATEX = re.compile(r"(?<!\\)(?:\\\\)*\\(?:(neq?|nu|not|neg|tan|to|top)(?![A-Za-z])|(nmid|nparallel|nexists)(?![A-Za-z-]))|(?<![A-Za-z])[C-Fc-f]:\\[a-z]")   # \ne-mail, \nmid-term: a new line and a word
ANOTHER_COLOUR = re.compile(r"\s*#[0-9A-Fa-f]{3,8}\s*,\s*[^,，:：#]{1,30}:\s*[\"']?#")
# Only here is 3.10 or NO worth a word; x: 0.50 and bold: yes are what they look like.
TEXT_KEY = re.compile(r"text|title|point|label|name|caption|note|head|content|message|foot|quote|bullet|version|[\u3400-\u9fff]", re.I)

def lost_text(text):
    """PyYAML reads some slips without a word and drops what follows; say where, or return None.

    background: "#F5F1E8      <- not closed: this value swallows the next line
    primary: "#176B87"        <- and this key is gone
    text: #173042             <- not quoted: everything after # is a comment, so the value is empty
    target_ratio: 16:9        <- not quoted: read as 16 x 60 + 9
    core_point: 甲            <- written twice on one page: only the last one stays
    {title:"設計"}            <- no space after the colon: a key named title:"設計" with nothing in it
    formula: "\\times"        <- in double quotes \\t is a tab
    """
    seen = set()

    def broken_keys(node):
        keys, before = {}, None
        for key, value in node.value:
            if isinstance(key, yaml.ScalarNode) and key.value != "<<":
                name = (key.tag, key.value)   # 1 and "1" are two keys
                if name in keys:
                    return (f"{key.value} is written twice, so the first one is dropped: {_place(keys[name], text)}\n"
                            f"  and again at {_place(key.start_mark, text)}")
                keys[name] = key.start_mark
                if node.flow_style and not key.style and isinstance(value, yaml.ScalarNode) and not value.value and not value.style \
                        and ":" not in text[key.end_mark.index:value.end_mark.index]:   # no value at all
                    joined = re.match(r"([^\s:]+?)\s*:(.+)", key.value, re.S)
                    if joined:
                        return f"there is no space after the colon at {_place(key.start_mark, text)}\n  write {joined[1]}: {joined[2][:40]}"
                    if isinstance(before, yaml.ScalarNode) and before.value and not before.style and before.tag.endswith(":str"):
                        return (f"the comma cuts the text at {_place(before.start_mark, text)}\n  \"{key.value[:40]}\" is read as a key of its own; "
                                "put the whole text in quotes")
            before = value
        return None

    def scalar(node, column, item):
        start, end = node.start_mark.index, node.end_mark.index
        if node.style in ("'", '"'):
            for found in re.finditer("\r\n?|\n", text[start:end]) if column is not None else ():
                line = re.split("[\r\n]", text[start + found.end():], maxsplit=1)[0]
                # YAML wants the rest of a quoted text further in than the key it belongs to
                indent = len(line) - len(line.lstrip())
                if (ENTRY.match(line.strip()) and indent <= column) or (indent == column and SPACED_KEY.match(line.strip())):
                    return f"the quoted text at {_place(node.start_mark, text)}\n  is not closed and swallows: {line.strip()[:80]}"
            spoiled = LATEX.search(text[start:end]) if node.style == '"' else None
            if spoiled:
                return (f"\\{spoiled[1]} inside double quotes is not kept (\\{spoiled[1][0]} means a control character) at {_place(node.start_mark, text)}\n"
                        f"  use single quotes, or write \\\\{spoiled[1]}")
            if text[end:end + 1] == "#":
                return f"text right after the closing quote is dropped at {_place(node.end_mark, text)}\n  an earlier quote may not be closed; a comment needs a space before #"
        elif not node.value and not node.style:
            behind = re.split("[\r\n]", text[end:], maxsplit=1)[0]
            colour = COLOUR.match(behind)
            if colour:
                return f"the colour is read as a comment at {_place(node.start_mark, text)}\n  put it in quotes: \"{colour[1]}\""
            if item and re.match(r"\s*#\S", behind):
                return f"the list item is read as a comment and is empty at {_place(node.start_mark, text)}\n  put the text in quotes"
        elif not node.style and STRAY_QUOTE.search(node.value):
            return (f"the text ends with a quote that never opened at {_place(node.start_mark, text)}\n  add the quote in front, or take this one away "
                    "(when it belongs to the text, put single quotes around the whole value)")
        elif not node.style and ":" in node.value and node.tag in ("tag:yaml.org,2002:int", "tag:yaml.org,2002:float"):
            return f"{node.value} is read as a number (base 60) at {_place(node.start_mark, text)}\n  put it in quotes: \"{node.value}\""
        return None

    def walk(node, column, item=False):
        if node is None or id(node) in seen:
            return None
        seen.add(id(node))
        if isinstance(node, yaml.ScalarNode):
            return scalar(node, column, item)
        if isinstance(node, yaml.SequenceNode):
            inside = None if node.flow_style else node.start_mark.column
            return next(filter(None, (walk(part, inside, True) for part in node.value)), None)
        found = broken_keys(node)
        if found:
            return found
        for key, value in node.value:
            if node.flow_style and isinstance(value, yaml.ScalarNode) and ANOTHER_COLOUR.match(value.value):
                return f"the value holds another colour at {_place(value.start_mark, text)}\n  a quote before the comma is missing"
            found = walk(key, None) or walk(value, None if node.flow_style else key.start_mark.column)
            if found:
                return found
        return None

    return walk(yaml.compose(text, Loader=_Loader), None)


def _doubt(node, text, alone, wording, drawn=False):
    """Why this value may not be what was meant, or None. wording: it is a text on the slide, not a size or a switch;
    drawn: it lies in visible_text, where nothing is a switch."""
    behind = text[node.end_mark.index:]
    if node.style:
        odd = MAYBE_LATEX.search(text[node.start_mark.index:node.end_mark.index]) if node.style == '"' else None
        return (f"{odd[0]} in double quotes is read as a new line or a tab and the rest; use single quotes if it is a formula or a path"
                if odd else None)
    if not node.value:
        if re.match(r"[ \t]*#+[^\s#]", behind) or re.match(r"[ \t]*(?:\r\n?|\n)[ \t]+#+[^\s#]", behind):
            return "empty, because an unquoted # starts a comment; put the text in quotes if it is meant as the value"
        return None
    kind, raw = node.tag.rsplit(":", 1)[-1], node.value
    if kind == "str" and re.match(r"[ \t]#[^\s#!]", behind):
        return "everything after the unquoted # is dropped; put the whole text in quotes if it belongs to it"
    if drawn and kind == "bool":
        return f"{raw} is read as {raw.lower() in ('yes', 'on', 'y', 'true')}, not as a word for the slide; put it in quotes"
    if wording and kind == "bool" and raw.lower() not in ("true", "false"):
        return f"{raw} is read as {raw.lower() in ('yes', 'on', 'y')}; put it in quotes if it is meant as text"
    if wording and kind in ("int", "float") and not raw.lstrip("+-").startswith("."):
        value = _Loader("").construct_object(node)
        if str(value) != raw.lstrip("+"):
            return f"{raw} is read as {value}; put it in quotes if it is meant as text"
    if kind == "str":
        if alone and "，" in raw:
            return "one item only: a full-width comma (，) does not separate items; use a half-width one if these are several"
        if MAYBE_STRAY.search(raw) and raw.count(raw[-1]) % 2:
            return "ends with a quote that never opened; fine when it belongs to the text (27\"), otherwise add the one in front"
        if re.search(r"[\r\n][ \t]*-[ \t]", text[node.start_mark.index:node.end_mark.index]):
            return "a line that starts with - is read as part of the item above, because it stands further in"
    return None


def doubtful_values(path):
    """Values YAML reads otherwise than they look, though they may be meant that way (a real remark #待補, a size 27"),
    so the caller only warns. Call it after read_spec has accepted the file."""
    text = Path(path).read_text(encoding="utf-8")
    found, seen = [], set()

    def walk(node, alone=False, wording=False, drawn=False):
        if node is None or id(node) in seen:
            return
        seen.add(id(node))
        if isinstance(node, yaml.ScalarNode):
            why = _doubt(node, text, alone, wording or drawn, drawn)
            if why:
                found.append(f"{why}: {_place(node.start_mark, text)}")
        elif isinstance(node, yaml.SequenceNode):
            wording = wording or any(part.tag.endswith(":str") for part in node.value)
            for part in node.value:
                walk(part, node.flow_style and len(node.value) == 1, wording, drawn)
        else:
            for key, value in node.value:
                if isinstance(key, yaml.ScalarNode) and not key.style and key.tag.endswith(":bool"):
                    found.append(f"the key {key.value} is read as true or false, not as text; put it in quotes: {_place(key.start_mark, text)}")
                named = key.value if isinstance(key, yaml.ScalarNode) else ""
                walk(value, wording=bool(TEXT_KEY.search(named)), drawn=drawn or named == "visible_text")

    walk(yaml.compose(text, Loader=_Loader))
    return found


def read_spec(path):
    """(data, None), or (None, why it cannot be read)."""
    try:
        text = Path(path).read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return None, f"{path} is not UTF-8 text: save it again as UTF-8"
    except OSError as error:
        return None, f"cannot read {path}: {error.strerror or error}"
    try:
        data = yaml.load(text, Loader=_Loader)
        lost = lost_text(text)
        return (None, f"{path}: {lost}") if lost else (data, None)
    except yaml.reader.ReaderError as error:   # it has a position but no line
        line = text.count("\n", 0, error.position) + 1
        return None, (f"{path} is not valid YAML\n"
                      f"  line {line}: the invisible character U+{error.character:04X} is not allowed; delete it")
    except yaml.MarkedYAMLError as error:
        context, begun, stop = error.context or "", error.context_mark, error.problem_mark
        if context.startswith("found duplicate anchor"):   # the problem only says "second occurrence"
            why, context = context.split(";")[0], "the same anchor"
        else:
            why = f"{context} {error.problem}" if context.startswith("expected") else error.problem
        out = [f"{path} is not valid YAML: {why}"]
        if stop:
            out.append(f"stopped at {_place(stop, text)}")
        if begun and not context.startswith("expected") and (not stop or begun.line != stop.line):
            out.append(f"{context}, begun at {_place(begun, text)}")
            if context.startswith("while parsing a block"):
                out.append("look at the line it stopped at, then upwards to where that block begins: "
                           "a quote that is never closed can be many lines above")
        elif stop:
            out.append("the mistake is on that line or just above it")
        return None, "\n  ".join(out + [HINT])
    except RecursionError:
        return None, f"{path} is nested too deeply to read"
AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_SPEC_YAML_PY_D602488380

# soil-image-deck/scripts/validate_spec.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/validate_spec.py")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/validate_spec.py" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_VALIDATE_SPEC_PY_95CCEC28C1'
#!/usr/bin/env python3
"""Validate a SOIL image-deck spec.yaml before any image is generated.

Source: mathruffian-dot/soil-image-deck scripts/validate_spec.py (commit b139032, MIT License,
Copyright (c) 2026 三師爸 Sense Bar; full text in the skill folder's LICENSE).
Local changes (2026-11-28; no longer byte-identical, merge upstream updates by hand):
- deck modes must be known values; style_lock golden_sample needs design_system.style_reference;
- output file names must be unique (pack_pptx.py and verify_images.py match pages by them);
- no layout may repeat more than rhythm_policy.max_same_layout_in_row times in a row (default 2);
- output_mode plate needs a non-empty overlay_blocks list on every slide
  (pack_pptx.py --mode plate --check-only checks the blocks themselves).
Local changes (2026-12-21):
- a slide may carry visual_intent instead of visual (specs handed over from soil-general-deck or soil-html-deck);
- source_refs must be a list of IDs that exist in the root sources mapping with a location (same rule as
  soil-general-deck's validate_core.py);
- a semantic_structure outside the 11 values shared by the three SOIL deck skills is a warning (exit 0):
  this deck does not route on it, but soil-html-deck rejects it if the plan is turned into HTML later.
Local changes (2026-12-21 review):
- layout must be a mapping with an id from the 12 shared layouts (a string or a missing id used to skip
  both the layout check and the repeat check);
- required page fields must have content, not just a key ("" / null / {} fail); speaker_only may be empty;
- output must name an image file (.png/.jpg/.jpeg/.webp);
- a malformed spec (slides: null, design_system as text, slide_count as text) is reported, not a crash;
- baked: the words to be drawn into one image (visible_text) may not exceed 20 characters (a Latin letter or
  digit counts half, punctuation is not counted). Longer text is shortened or the deck goes plate, because
  image engines get long Chinese wrong (idea from mathruffian-dot/codex-presentation-skills image-poster-deck).
Local changes (2026-12-21 second review):
- deck.output_mode must be written (a plate spec without it used to be packed as baked, every word lost);
- schema_version must be soil_image_deck_v2 (pack_pptx.py refuses anything else after the images are made);
- output must be a text path.
Local changes (2026-12-21 final review):
- deck must be a non-empty mapping when it is there, and output_mode is required whatever deck holds;
- baked pages may not carry overlay_blocks (that text would be dropped by pack_pptx.py);
- visual or visual_intent: either one with content is enough;
- design_system.palette must be a mapping.
Local changes (2026-12-26):
- a spec that cannot be read (broken YAML, not UTF-8, missing) is INVALID with the line to fix, not a traceback
  (spec_yaml.py); so is text YAML drops without a word (a colour with no closing quote hides the next key);
- a palette colour that is a number or an incomplete #code is an error.
Local changes (2026-12-28; the checks yaml-image-deck makes too are in image_deck_checks.py, the same file in both skills):
- refused before any image is made: a canvas that is not 16:9, speaker notes written as a list or mapping (pack_pptx.py
  leaves them out), output names that differ only in case, pages that put their pictures in different folders;
- warnings: no usable safe area, words of a plate page that no overlay block carries, an unquoted Yes or No in visible_text.
Local changes (2027-01-02):
- refused (was a warning until 13:28): words a page shows (visible_text, overlay_blocks text) with a Chinese character right
  against a Latin letter or a digit; leave one half-width space (image_deck_checks.spacing_remarks). visual, visual_intent
  and prompts are not looked at. --fix-spacing adds the spaces in the spec file (only inside those values, nothing else
  changes); --allow-spacing PIECE REASON lets one piece stand, and an empty reason is an error.
"""
import argparse
from pathlib import Path
import sys
import unicodedata

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from image_deck_checks import (BAKED_TEXT_LIMIT, IMAGE_SUFFIXES, LAYOUTS as ALLOWED_LAYOUTS, canvas_remarks, drawn_length, notes_remarks,
                                   palette_errors, pictures_folder, plate_remarks, spacing_remarks,
                                   add_spacing_arguments, fix_spec_spacing, spacing_allowance_args,
                                   spacing_allowance_lines)
    from spec_yaml import read_spec, doubtful_values
except ImportError as error:
    raise SystemExit(f"PyYAML is required: run this with python-tools-python, or pip install PyYAML ({error})")


ALLOWED_PHASES = {"hook", "attention", "action"}
# Shared with soil-general-deck/scripts/deck_checks.py SEMANTIC_STRUCTURES (tests compare them when installed).
SEMANTIC_STRUCTURES = (
    "focus", "contrast", "sequence", "classification", "causality", "hierarchy",
    "scenario", "data", "decision", "practice", "synthesis",
)
OLD_SEMANTIC = {"comparison": "contrast", "process": "sequence", "case": "scenario", "summary": "synthesis",
                "action": "decision or practice"}
SCHEMA_VERSION = "soil_image_deck_v2"
CONTENT_KEYS = ("role", "learning_task", "core_point", "semantic_structure", "visible_text", "output")
DECK_ENUMS = {
    "output_mode": {"baked", "plate"},
    "planning_mode": {"quick", "yaml_spec"},
    "generation_strategy": {"sequential", "subagents"},
    "style_lock": {"none", "golden_sample"},
}


def _has_content(value) -> bool:
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (dict, list)):
        return any(_has_content(item) for item in (value.values() if isinstance(value, dict) else value))
    return value is not None and not isinstance(value, bool)


def _mapping(data, key, errors):
    value = data.get(key) if isinstance(data, dict) else None
    if value is None:
        return {}
    if not isinstance(value, dict):
        errors.append(f"root: {key} must be a mapping, not {type(value).__name__}")
        return {}
    return value


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--spec", required=True)
    add_spacing_arguments(parser)
    args = parser.parse_args(argv)
    path = Path(args.spec)
    allow, allowance_errors, lines = spacing_allowance_args(args)
    let = []
    if args.fix_spacing and not allowance_errors:
        lines += fix_spec_spacing(path, allow)[1]
    for line in lines:
        print(line)
    data, problem = read_spec(path)
    if problem:
        print(f"INVALID\n- {problem}")
        return 1
    errors = list(allowance_errors)

    required_root = ("schema_version", "deck", "canvas", "soil_flow", "design_system", "layout_router", "slides", "validation")
    for key in required_root:
        if not isinstance(data, dict) or key not in data:
            errors.append(f"root: missing {key}")
    if isinstance(data, dict) and "schema_version" in data and data["schema_version"] != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION}, not {data['schema_version']!r}")
    deck = _mapping(data, "deck", errors)
    design = _mapping(data, "design_system", errors)
    rhythm = _mapping(data, "rhythm_policy", errors)
    canvas_errors, warnings = canvas_remarks(data["canvas"]) if isinstance(data, dict) and "canvas" in data else ([], [])
    errors += canvas_errors
    sources = data.get("sources") if isinstance(data, dict) else None
    if sources is None:
        sources = {}
    elif not isinstance(sources, dict):
        errors.append("root: sources must be a mapping of source ID to {location: ...}")
        sources = {}

    slides = data.get("slides") if isinstance(data, dict) else None
    if not isinstance(slides, list) or not slides:
        errors.append("root: slides must be a non-empty list")
        slides = slides if isinstance(slides, list) else []
    if isinstance(data, dict) and "deck" in data and (data["deck"] is None or data["deck"] == {}):
        errors.append("root: deck must be a non-empty mapping (output_mode and the other deck settings)")
    if isinstance(data, dict) and "output_mode" not in deck:
        errors.append("deck.output_mode is required: baked (text drawn into the image) or plate (editable text on top)")
    baked = deck.get("output_mode") == "baked"
    pages = []
    layout_ids = []
    for index, slide in enumerate(slides, 1):
        where = f"slides[{index}]"
        if not isinstance(slide, dict):
            errors.append(f"{where}: must be a mapping of page fields")
            layout_ids.append(None)
            continue
        for key in ("page", "soil_phase", "role", "learning_task", "core_point", "semantic_structure", "layout", "visible_text", "speaker_only", "output"):
            if key not in slide:
                errors.append(f"{where}: missing {key}")
        for key in CONTENT_KEYS:
            if key in slide and not _has_content(slide[key]):
                errors.append(f"{where}: {key} is empty")
        notes_errors, notes_warnings = notes_remarks(slide)
        errors += [f"{where}: {remark}" for remark in notes_errors]
        errors += [f"{where}: {remark}" for remark in spacing_remarks(slide, allow, let)]
        warnings += [f"{where}: {remark}" for remark in notes_warnings + (plate_remarks(slide) if deck.get("output_mode") == "plate" else [])]
        if "visual" not in slide and "visual_intent" not in slide:
            errors.append(f"{where}: missing visual (or visual_intent)")
        elif not (_has_content(slide.get("visual")) or _has_content(slide.get("visual_intent"))):
            errors.append(f"{where}: visual is empty")
        output = slide.get("output")
        if "output" in slide and output is not None and not isinstance(output, str):
            errors.append(f"{where}: output must be a file path written as text, not {output!r}")
        elif isinstance(output, str) and output.strip() and Path(output).suffix.lower() not in IMAGE_SUFFIXES:
            errors.append(f"{where}: output {output!r} must be an image file ({', '.join(sorted(IMAGE_SUFFIXES))})")
        semantic = slide.get("semantic_structure")
        if "semantic_structure" in slide and semantic not in SEMANTIC_STRUCTURES:
            hint = f"; the shared value is {OLD_SEMANTIC[semantic]}" if isinstance(semantic, str) and semantic in OLD_SEMANTIC else ""
            warnings.append(f"{where}: semantic_structure {semantic!r} is not one of the shared values "
                            f"({', '.join(SEMANTIC_STRUCTURES)}){hint}")
        refs = slide.get("source_refs")
        refs = [] if refs is None else refs
        if not isinstance(refs, list) or not all(isinstance(ref, str) for ref in refs):
            errors.append(f"{where}: source_refs must be a list of source IDs")
        else:
            for ref in refs:
                entry = sources.get(ref)
                if not isinstance(entry, dict) or not str(entry.get("location") or "").strip():
                    errors.append(f"{where}: source {ref!r} needs an entry with a location in the root sources")
        pages.append(slide.get("page"))
        if not isinstance(slide.get("soil_phase"), str) or slide["soil_phase"] not in ALLOWED_PHASES:
            errors.append(f"{where}: invalid soil_phase")
        layout = slide.get("layout")
        layout_id = layout.get("id") if isinstance(layout, dict) else None
        if "layout" in slide and not isinstance(layout, dict):
            errors.append(f"{where}: layout must be a mapping such as {{id: question_focus, variant: ...}}, not {layout!r}")
        elif isinstance(layout, dict) and not layout_id:
            errors.append(f"{where}: layout needs an id")
        elif isinstance(layout, dict) and (not isinstance(layout_id, str) or layout_id not in ALLOWED_LAYOUTS):
            errors.append(f"{where}: unsupported layout id {layout_id}")
        layout_ids.append(layout_id if isinstance(layout_id, str) else None)
        if baked and "visible_text" in slide:
            length = drawn_length(slide["visible_text"])
            if length > BAKED_TEXT_LIMIT:
                errors.append(f"{where}: baked visible_text has {length:g} characters to draw (limit {BAKED_TEXT_LIMIT}); "
                              "shorten it, move the rest to speaker_only, or use plate")

    try:
        duplicate_pages = len(pages) != len(set(pages))
    except TypeError:
        duplicate_pages = False
        errors.append("slides: page must be a number")
    if duplicate_pages:
        errors.append("slides: duplicate page numbers")
    if pages and pages != list(range(1, len(pages) + 1)):
        errors.append("slides: page numbers must be sequential from 1")

    expected = deck.get("slide_count")
    if expected is not None:
        if isinstance(expected, bool) or not isinstance(expected, int):
            errors.append(f"deck.slide_count must be an integer, not {expected!r}")
        elif expected != len(slides):
            errors.append(f"deck.slide_count={expected}, but slides has {len(slides)} entries")

    if "palette" in design and not isinstance(design["palette"], dict):
        errors.append("design_system.palette must be a mapping of colour name to #RRGGBB")
    errors += palette_errors(design.get("palette"))
    typography = design.get("typography") if isinstance(design.get("typography"), dict) else {}
    font_feel = typography.get("font_feel", "")
    if not any(token in str(font_feel).lower() for token in ("圓", "round")):
        errors.append("design_system.typography.font_feel must require rounded typography")

    phases = {slide["soil_phase"] for slide in slides if isinstance(slide, dict) and isinstance(slide.get("soil_phase"), str)}
    if slides and not ALLOWED_PHASES <= phases:
        errors.append("slides must include hook, attention, and action phases")

    for key, allowed in DECK_ENUMS.items():
        if key in deck and (not isinstance(deck[key], str) or deck[key] not in allowed):
            errors.append(f"deck.{key} must be one of {', '.join(sorted(allowed))}")
    if deck.get("style_lock", "golden_sample") == "golden_sample" and not str(design.get("style_reference") or "").strip():
        errors.append("style_lock golden_sample needs design_system.style_reference (the approved sample's path)")

    names = [unicodedata.normalize("NFC", Path(str(slide.get("output"))).name).casefold() for slide in slides if isinstance(slide, dict) and slide.get("output")]
    if len(names) != len(set(names)):
        errors.append("slides: output file names must be unique (upper and lower case count as the same)")
    folder_problem = pictures_folder(data, path)[1] if isinstance(data, dict) else None
    errors += [folder_problem] if folder_problem else []

    limit = rhythm.get("max_same_layout_in_row", 2)
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        errors.append("rhythm_policy.max_same_layout_in_row must be a positive integer")
        limit = 2
    run, previous = 0, None
    for page_index, layout_id in enumerate(layout_ids, 1):
        run = run + 1 if layout_id is not None and layout_id == previous else 1
        previous = layout_id
        if run > limit:
            errors.append(f"page {page_index}: layout {layout_id} repeats more than {limit} times in a row")

    if baked:
        for slide in slides:
            if isinstance(slide, dict) and slide.get("overlay_blocks"):
                errors.append(f"page {slide.get('page')}: baked pages cannot carry overlay_blocks (pack_pptx.py refuses "
                              "them, that text would be lost); remove them, or switch the spec to plate and redraw "
                              "text-free plates")

    if deck.get("output_mode") == "plate":
        for slide in slides:
            if isinstance(slide, dict) and (not isinstance(slide.get("overlay_blocks"), list) or not slide["overlay_blocks"]):
                errors.append(f"page {slide.get('page')}: plate mode needs a non-empty overlay_blocks list")

    for line in spacing_allowance_lines(allow, let):
        print(line)
    for warning in warnings + doubtful_values(path):
        print(f"WARN {warning}")
    if errors:
        print("INVALID")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"VALID: {path} ({len(slides)} SOIL slides)")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):   # a console that cannot show a character still gets the line number
        sys.stdout.reconfigure(errors="backslashreplace")
    sys.exit(main())

AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_VALIDATE_SPEC_PY_95CCEC28C1

# soil-image-deck/scripts/verify_images.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/verify_images.py")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/verify_images.py" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_VERIFY_IMAGES_PY_D0F52176BC'
#!/usr/bin/env python3
"""Check the generated slide images against spec.yaml before packaging: exit 0 VALID, 1 INVALID.

Source: mathruffian-dot/soil-image-deck scripts/verify_images.py (commit b139032, MIT License,
Copyright (c) 2026 三師爸 Sense Bar; full text in the skill folder's LICENSE).
The checks live in image_deck_checks.py, which yaml-image-deck carries too; its head lists what stops a deck and what is
only pointed out. The upstream checks (every page exists, 16:9) are still among them; merge upstream updates there by hand.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import PIL  # noqa: F401  image_deck_checks.py loads it when it opens the first picture
    from image_deck_checks import look_at, verify as main  # noqa: F401
    import scratch
except ImportError as error:
    raise SystemExit(f"PyYAML and Pillow are required: run this with python-tools-python, or pip install PyYAML Pillow ({error})")

if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):   # a console that cannot show a character still gets the line number
        sys.stdout.reconfigure(errors="backslashreplace")
    scratch.stop_cleanly()
    sys.exit(main())
AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_VERIFY_IMAGES_PY_D0F52176BC

# soil-image-deck/scripts/whole_picture.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/whole_picture.py")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/whole_picture.py" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_WHOLE_PICTURE_PY_084EB5757E'
"""Read a picture to its last byte, or say that this is not possible.

yaml-image-deck and soil-image-deck carry this same file; change one, copy it to the other (a test in each compares them).
A download or a sync that stopped half way leaves a file with a good header: it opens, has a size, and shows half a page.
Some leave the full length with zeros where the rest belongs; decoders take those for picture data.
PNG carries checksums, so bytes changed in the middle are found as well. JPEG and WebP have none: a changed byte that
still decodes only shows in the picture, or against the sha256 in its AI image record.
"""
import io
from pathlib import Path
import struct
import warnings

NEEDLESS = 16   # zeros at the end of WebP data that a decoder can do without: whole files have 3 at most (1,100 measured)


class Broken(Exception):
    """The file is cut short, damaged or no picture; the text says which."""


class TooLarge(Broken):
    """Nothing is known to be wrong with it, but Pillow does not open a picture of this size."""


def read(source):
    """The picture (Pillow's, with its format and mode) of a file, or of the bytes of one, all of it decoded."""
    from PIL import Image
    # python-pptx opens the picture once more, so not only for this call: up to twice the limit is opened with a warning
    warnings.filterwarnings("ignore", category=Image.DecompressionBombWarning)
    try:
        data = source if isinstance(source, bytes) else Path(source).read_bytes()
        with Image.open(io.BytesIO(data)) as image:
            if image.format == "PNG":
                image.verify()   # decoding alone does not compare the checksums
        image = Image.open(io.BytesIO(data))
        image.load()
        unfinished = image.format in ("JPEG", "MPO") and not _jpeg_ends(data) or image.format == "WEBP" and _webp_unfinished(data)
    except Image.DecompressionBombError as error:
        size = next((int(word.strip("(")) for word in str(error).split() if word.strip("(").isdigit()), 0)
        raise TooLarge(f"{size:,} pixels, the limit is {2 * Image.MAX_IMAGE_PIXELS:,}") from error
    except Exception as error:   # decoders fail in many ways on damaged data
        raise Broken("not a picture" if type(error).__name__ == "UnidentifiedImageError" else str(error) or type(error).__name__) from error
    if unfinished:
        raise Broken("the end of the file was never written")
    return image


def _jpeg_ends(data):
    """Whether the (first) picture has its end marker."""
    at = data.find(b"\xff", 2)
    while 0 <= at < len(data) - 1:
        kind = data[at + 1]
        if kind == 0xD9:
            return True
        if kind == 0xFF:                             # padding before a marker
            at += 1
        elif kind <= 0x01 or 0xD0 <= kind <= 0xD8:   # an FF of the picture data, or a marker without a length
            at += 2
        else:                                        # a part with its length: a thumbnail in it has an end marker of its own
            at += 2 + int.from_bytes(data[at + 2:at + 4], "big")
        at = data.find(b"\xff", at)
    return False


def _webp_unfinished(data):
    """Whether the picture data ends in zeros that are not needed. A plain page may well end in thousands of zeros, but its
    encoder writes no more of them than it takes; without the last ones it does not decode."""
    from PIL import Image
    parts, at, end = [], 12, 8 + int.from_bytes(data[4:8], "little")
    while at + 8 <= min(end, len(data)):
        size = int.from_bytes(data[at + 4:at + 8], "little")
        parts.append((data[at:at + 4], data[at + 8:at + 8 + size]))
        at += 8 + size + size % 2
    for index, (name, body) in enumerate(parts):
        if name in (b"VP8 ", b"VP8L") and body.endswith(bytes(NEEDLESS)):
            shorter = [*parts[:index], (name, body[:-NEEDLESS]), *parts[index + 1:]]
            packed = b"".join(name + struct.pack("<I", len(body)) + body + bytes(len(body) % 2) for name, body in shorter)
            try:
                with Image.open(io.BytesIO(b"RIFF" + struct.pack("<I", 4 + len(packed)) + b"WEBP" + packed)) as image:
                    image.load()
            except Exception:
                return False
            return True
    return False


def upright(image):
    """As it is meant to be seen: a phone notes how it was held instead of turning the picture."""
    from PIL import ImageOps
    try:
        turned = image.getexif().get(0x0112) in range(2, 9)
    except Exception:   # notes that cannot be read turn nothing
        return image
    return ImageOps.exif_transpose(image) if turned else image


def rgb(image):
    """In RGB. Grey with 16 bits is scaled first: Pillow would cut everything above 255 to white."""
    if image.mode.startswith("I;16") or image.mode == "I":
        image = image.convert("I").point(lambda value: value * (1 / 257)).convert("L")
    return image.convert("RGB")
AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_WHOLE_PICTURE_PY_084EB5757E

# soil-image-deck/tests/test_fix7.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/tests/test_fix7.py")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/tests/test_fix7.py" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_TESTS_TEST_FIX7_PY_F18D0ACC22'
#!/usr/bin/env python3
"""第三輪複驗（2027-01-02）的修正：A1 visible_text 裡的檔名不拆開。"""
import importlib.util
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "image_deck_checks.py"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SCRIPT.parent))
_spec = importlib.util.spec_from_file_location("soil_image_deck_fix7", SCRIPT)
mod = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = mod
_spec.loader.exec_module(mod)

BODY = "<p>我們用 AI 做圖，共 3 堂課，第 3 章的內容很多。</p>" * 12


class Specs(unittest.TestCase):
    def test_a_file_name_in_visible_text_is_left_alone(self):
        spec = 'slides:\n  - page: 1\n    visible_text:\n      title: "圖3.png"\n      items:\n        - 共3堂\n'
        fixed, count = mod.spec_text_fixed(spec)
        self.assertEqual(count, 2)
        self.assertIn('title: "圖3.png"', fixed)
        self.assertIn("- 共 3 堂", fixed)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_SOIL_IMAGE_DECK_TESTS_TEST_FIX7_PY_F18D0ACC22

# soil-image-deck/tests/test_image_deck_checks.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/tests/test_image_deck_checks.py")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/tests/test_image_deck_checks.py" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_TESTS_TEST_IMAGE_DECK_CHECKS_PY_99150ED043'
"""Tests of what yaml-image-deck and soil-image-deck share: image_deck_checks.py, picture_words.py, scratch.py,
whole_picture.py, make_deck.py and spec_yaml.py.

Both skills carry this same file, so each of them is tested with its own spec template and validate_spec.py:

    python-tools-python -m unittest discover -s tests
    RUN_RENDER_TEST=1 python-tools-python -m unittest discover -s tests   # also converts with LibreOffice
"""
import contextlib
import copy
import functools
import importlib
import importlib.util
import io
import json
import os
import re
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import time
import unicodedata
import unittest
import warnings
import zipfile
import zlib
from pathlib import Path
from unittest import mock

import yaml
from PIL import Image, ImageCms, ImageDraw, ImageFont, PngImagePlugin

SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
NEIGHBOUR = SKILL.parent / {"yaml-image-deck": "soil-image-deck", "soil-image-deck": "yaml-image-deck"}.get(SKILL.name, "-")
RECORD_PATH = SKILL.parent / "image-generator" / "scripts" / "ai_image_record.py"
TEMPLATE = next((SKILL / "assets").glob("*spec-template.yaml"))
SAMPLE = "page_02.png"   # both templates take the second page as the golden sample


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    with mock.patch.object(sys, "path", [str(path.parent), *sys.path]):
        spec.loader.exec_module(module)
    return module


CHECKS = load(SCRIPTS / "image_deck_checks.py", "shared_image_deck_checks")
WORDS = CHECKS.picture_words
CMYK_PROFILE = Path("/System/Library/ColorSync/Profiles/Generic CMYK Profile.icc")
CHINESE_FONT = Path("/System/Library/Fonts/STHeiti Medium.ttc")
VALIDATE = load(SCRIPTS / "validate_spec.py", "shared_validate_spec")
RECORD = load(RECORD_PATH, "shared_ai_image_record") if RECORD_PATH.is_file() else None
PACK_PATH = next((path for path in (SCRIPTS / "pack_pptx.py", SKILL.parent / "soil-image-deck" / "scripts" / "pack_pptx.py") if path.is_file()), None)
HAS_PPTX = importlib.util.find_spec("pptx") is not None


def listed(pictures):
    """The pictures are drawn and saved once for each size."""
    return functools.lru_cache(maxsize=None)(lambda size: list(pictures(size)))


@listed
def good_pictures(size):
    """(what it is, suffix, bytes) of whole pictures as engines, cameras and editors write them."""
    down = Image.linear_gradient("L").resize(size)
    base = Image.merge("RGB", (down, down.transpose(Image.Transpose.ROTATE_180), Image.effect_noise(size, 40)))
    ImageDraw.Draw(base).rectangle((40, 60, 200, 160), fill=(20, 60, 140))
    clear = base.copy()
    clear.putalpha(down)
    exif = Image.Exif()
    exif[0x010E], exif[0x0131] = "春天的校園", "an editor"
    notes = PngImagePlugin.PngInfo()
    notes.add_text("Software", "an engine")
    notes.add_itxt("Description", "春天的校園", "zh", "說明")
    icc = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    grey16 = down.convert("I").point(lambda value: value * 257).convert("I;16")

    def saved(image, kind, **options):
        out = io.BytesIO()
        image.save(out, kind, **options)
        return out.getvalue()

    def colour16():
        chunk = lambda name, data: struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))
        wide, high = size
        line = b"\0" + b"".join(struct.pack(">HHH", x * 65535 // wide, 30000, 65535 - x * 65535 // wide) for x in range(wide))
        return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", wide, high, 16, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(line * high)) + chunk(b"IEND", b"")

    png, jpg = saved(base, "PNG"), saved(base, "JPEG", quality=90)
    for name, image, options in (("rgb", base, {}), ("transparent", clear, {}), ("grey", down, {}), ("grey, transparent", clear.convert("LA"), {}), ("palette", base.quantize(64), {}), ("palette, transparent", base.quantize(64), {"transparency": 3}),
                                 ("black and white", base.convert("1"), {}), ("grey 16 bits", grey16, {}), ("optimized", base, {"optimize": True}), ("not compressed", base, {"compress_level": 0}), ("texts", base, {"pnginfo": notes}),
                                 ("exif", base, {"exif": exif}), ("colour profile", base, {"icc_profile": icc}), ("dpi", base, {"dpi": (300, 300)})):
        yield f"png {name}", ".png", saved(image, "PNG", **options)
    yield "png colour 16 bits", ".png", colour16()
    yield "png with bytes after its end", ".png", png + b"\0" * 7
    for name, image, options in (("95", base, {"quality": 95}), ("50", base, {"quality": 50}), ("no subsampling", base, {"subsampling": 0}), ("optimized", base, {"optimize": True}), ("progressive", base, {"progressive": True}), ("grey", down, {}),
                                 ("grey progressive", down, {"progressive": True}), ("cmyk", base.convert("CMYK"), {}), ("cmyk progressive", base.convert("CMYK"), {"progressive": True}), ("exif", base, {"exif": exif}), ("colour profile", base, {"icc_profile": icc}),
                                 ("comment", base, {"comment": "春天".encode()}), ("dpi", base, {"dpi": (72, 72)}), ("restart markers", base, {"restart_marker_rows": 1})):
        yield f"jpeg {name}", ".jpg", saved(image, "JPEG", **options)
    yield "jpeg with bytes after its end", ".jpg", jpg + b"\0\0\r\n"
    yield "jpeg .jpeg", ".jpeg", jpg
    yield "jpeg named .png", ".png", jpg
    for name, image, options in (("lossy", base, {}), ("lossless", base, {"lossless": True}), ("transparent", clear, {}), ("exif", base, {"exif": exif})):
        yield f"webp {name}", ".webp", saved(image, "WEBP", **options)
    plain = Image.new("RGB", size, (250, 245, 232))   # its data ends in a thousand zeros, all of them needed
    yield "webp of one colour", ".webp", saved(plain, "WEBP", quality=100, method=0)
    yield "webp with bytes after its end", ".webp", saved(base, "WEBP") + bytes(40)
    half = plain.copy()
    half.paste(base.crop((0, 0, size[0], size[1] // 3)), (0, 0))
    yield "webp plain below", ".webp", saved(half, "WEBP", quality=100, method=0)
    yield "jpeg of one colour", ".jpg", saved(plain.convert("L"), "JPEG", optimize=True)
    yield "jpeg with zeros after its end", ".jpg", jpg + bytes(5000)
    small = io.BytesIO()
    base.resize((160, 90)).save(small, "JPEG")
    best = saved(base, "JPEG", quality=95)
    yield "jpeg with a thumbnail in its notes", ".jpg", best[:2] + b"\xff\xe5" + struct.pack(">H", 2 + len(small.getvalue())) + small.getvalue() + best[2:]


@listed
def damaged_pictures(size):
    """(what happened, suffix, bytes) of files that are no whole picture."""
    good = {name: data for name, _, data in good_pictures(size)}
    for name, suffix in (("png rgb", ".png"), ("jpeg 95", ".jpg"), ("jpeg progressive", ".jpg"), ("webp lossy", ".webp")):
        data = good[name]
        for what, part in (("half of it", data[:len(data) // 2]), ("the last 300 bytes gone", data[:-300]), ("only the header", data[:60]), ("empty", b""), ("a text", "這不是圖片".encode() * 50), ("a web page", b"<html><body>404</body></html>")):
            yield f"{name}: {what}", suffix, part
    for name, suffix in (("png rgb", ".png"), ("jpeg 95", ".jpg"), ("jpeg grey", ".jpg"), ("jpeg exif", ".jpg"), ("jpeg with a thumbnail in its notes", ".jpg"), ("jpeg progressive", ".jpg"), ("webp lossy", ".webp"), ("webp lossless", ".webp"), ("webp exif", ".webp")):
        data = good[name]
        for part in (3, 6, 9):   # the length is right, the rest was never written
            at = len(data) * part // 10
            yield f"{name}: zeros from {part}0% on", suffix, data[:at] + bytes(len(data) - at)
    yield "jpeg 95: the end marker gone", ".jpg", good["jpeg 95"][:-2]
    yield "png rgb: the end chunk gone", ".png", good["png rgb"][:-12]
    yield "jpeg 95 named .png: half of it", ".png", good["jpeg 95"][:len(good["jpeg 95"]) // 2]
    data = good["png rgb"]
    for part in range(2, 9):   # some of these decode without a word and only show in the checksum
        at = len(data) * part // 10
        yield f"png rgb: a byte changed at {part}0%", ".png", data[:at] + bytes([data[at] ^ 0x55]) + data[at + 1:]


def quiet(function, *args):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = function(*args)
    return code, out.getvalue()


def picture(path, seed, size=(1280, 720)):
    image = Image.new("RGB", size, (250, 245, 232))
    draw = ImageDraw.Draw(image)
    for part in range(4):
        left = (seed * 97 + part * 211) % (size[0] - 60)
        draw.rectangle((left, 40 + part * size[1] // 6, left + 60 + seed * 13 % 200, 90 + part * size[1] // 6), fill=(seed * 53 % 255, part * 60, 140))
    image.save(path)


@unittest.skipUnless(RECORD, "needs image-generator next to this skill")
class DeckCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        self.images = self.root / "slides" / "images"
        self.images.mkdir(parents=True)
        self.spec = yaml.safe_load(TEMPLATE.read_text(encoding="utf-8"))
        self.pages = self.spec["slides"]
        for number in (2, 1, 3):
            picture(self.images / f"page_{number:02d}.png", number)
            self.record(number)

    def prompt(self, number):
        page = self.pages[number - 1]
        words = "".join(f"「{word}」" for word in CHECKS.words(page["visible_text"]))
        return (f"A full 16:9 slide. Layout {page['layout']['id']}: title on the left.\n{page.get('visual')}\n"
                f"Text: {words}\nTypography: bold rounded Traditional Chinese display lettering.")

    def record(self, number, prompt=None, refs=None, engine="codex-cli", note=""):
        refs = ([] if number == 2 else [self.images / SAMPLE]) if refs is None else refs
        RECORD.write_record(self.images / f"page_{number:02d}.png", engine=engine, prompt=prompt or self.prompt(number), refs=refs, note=note)

    def path(self, number):
        return self.images / f"page_{number:02d}.png"

    def save(self, name="spec.yaml", spec=None):
        path = self.root / name
        path.write_text(yaml.safe_dump(spec or self.spec, allow_unicode=True, sort_keys=False), encoding="utf-8")
        return path

    def verify(self, *extra, spec=None):
        # the drawn test pictures have no words in them; PictureWordsTests are about reading them
        return quiet(CHECKS.verify, ["--spec", str(self.save(spec=spec)), "--images-dir", str(self.images), "--no-ocr", *extra])

    def validate(self, change):
        spec = copy.deepcopy(self.spec)
        change(spec)
        return quiet(VALIDATE.main, ["--spec", str(self.save(spec=spec))])

    def warnings(self, *extra):
        code, out = self.verify(*extra)
        self.assertEqual(code, 0, out)
        return [line for line in out.splitlines() if line.startswith("WARN")]

    def errors(self, *extra):
        code, out = self.verify(*extra)
        self.assertEqual(code, 1, out)
        return [line for line in out.splitlines() if line.startswith("- ")]


class SharedFilesTests(unittest.TestCase):
    @unittest.skipUnless(NEIGHBOUR.is_dir(), "the other image deck skill is not installed next to this one")
    def test_both_skills_carry_the_same_files(self):
        for name in ("scripts/image_deck_checks.py", "scripts/picture_words.py", "scripts/scratch.py", "scripts/whole_picture.py", "scripts/make_deck.py", "scripts/spec_yaml.py", "tests/test_image_deck_checks.py", "references/gates-and-redo.md", "references/subagent-batching.md"):
            self.assertEqual((SKILL / name).read_bytes(), (NEIGHBOUR / name).read_bytes(), f"{name}: copy the newer one to the other skill")

    def test_the_skill_calls_make_deck(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        for words in ("make_deck.py\" --spec spec.yaml --until spec", "--until images", "make_deck.py\" --spec spec.yaml  "):
            self.assertIn(words, text)


class ScratchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.scratch = WORDS.scratch

    def left(self, name, files=("0_1344.jpg",), owner=None, hours=25):
        folder = self.root / f"picture_words_{name}"
        folder.mkdir()
        for file in files:
            (folder / file).write_bytes(b"x")
        if owner is not None:
            (folder / "owner.json").write_text(owner if isinstance(owner, str) else json.dumps(owner), encoding="utf-8")
        return self.age(folder, hours)

    def age(self, folder, hours=25):
        for path in (*folder.iterdir(), folder):
            os.utime(path, (time.time() - hours * 3600,) * 2, **({"follow_symlinks": False} if path.is_symlink() else {}))
        return folder

    def test_only_old_folders_of_our_own_are_cleared(self):
        here = self.scratch.platform.node()
        gone = [self.left("a", owner={"pid": 10 ** 9, "host": here}), self.left("b", (), "{"), self.left("c", owner={"pid": os.getpid(), "host": "another"}), self.left("d", owner="[" * 200000), self.left("e", owner={"pid": 10 ** 30, "host": here}),
                self.left("f", owner={"pid": 0, "host": here}), self.left("g", owner={"pid": -1, "host": here}), self.left("h", owner="[1]"), self.left("i", owner={"pid": None, "host": here}), self.left("j", owner='{"pid": 1e999, "host": "%s"}' % here)]
        kept = [self.left("young", owner="{", hours=23), self.left("mine", owner={"pid": os.getpid(), "host": here}), self.left("photo", ("0_1344.jpg", "holiday.jpg"), "{"),
                self.left("copy", ("0_1344.jpg.bak",), "{"), self.left("unit1", ("1_1.jpg", "1_2.jpg"))]   # the last has names like ours, but not our note
        empty = self.left("empty", ())
        if os.name != "nt":
            (self.root / "elsewhere").mkdir()
            (self.root / "elsewhere/0_1344.jpg").write_bytes(b"x")
            (self.root / "elsewhere/owner.json").write_text("{", encoding="utf-8")
            kept += [self.left("link", (), "{"), self.root / "picture_words_whole"]
            (kept[-2] / "1_960.jpg").symlink_to(self.age(self.root / "elsewhere") / "0_1344.jpg")
            self.age(kept[-2])
            kept[-1].symlink_to(self.root / "elsewhere")
        self.assertEqual(sorted(self.scratch.clear(WORDS.WORK, WORDS.COPIES, self.root)), sorted(path.name for path in gone))
        self.assertEqual([path.name for path in kept if not path.exists() or not list(path.iterdir())], [])
        self.assertTrue(empty.is_dir())
        self.assertEqual(self.scratch.clear(WORDS.WORK, WORDS.COPIES, self.root / "nowhere"), [])
        with mock.patch.object(self.scratch.tempfile, "gettempdir", side_effect=FileNotFoundError(2, "No usable temporary directory")):
            self.assertEqual(self.scratch.clear(WORDS.WORK, WORDS.COPIES), [])

    def test_what_could_not_be_deleted_is_still_known_as_ours(self):
        folder, real = self.left("a", ("0_1344.jpg", "1_1344.jpg", "2_1344.jpg"), "{"), Path.unlink
        with mock.patch.object(Path, "unlink", autospec=True, side_effect=lambda path, **options: real(path, **options) if path.name != "1_1344.jpg" else (_ for _ in ()).throw(PermissionError("locked"))):
            self.assertEqual(self.scratch.clear(WORDS.WORK, WORDS.COPIES, self.root), [])
        self.assertTrue((folder / "owner.json").is_file())
        self.age(folder)
        self.assertEqual(self.scratch.clear(WORDS.WORK, WORDS.COPIES, self.root), [folder.name])

    def test_windows_answers_in_its_own_encoding(self):
        folder = self.left("a", owner={"pid": 4321, "host": self.scratch.platform.node()})
        for answer, used in (("資訊: 沒有執行中的工作符合指定的準則。\r\n", False), ("\r\npython.exe      4321 主控台     1    30,000 K\r\n", True)):
            tasklist = [sys.executable, "-c", f"import sys; sys.stdout.buffer.write({answer.encode('cp950')!r})"]
            real = subprocess.run
            with mock.patch.object(self.scratch.subprocess, "run", side_effect=lambda command, **options: real(tasklist, **{**options, "encoding": "utf-8"})), \
                    mock.patch.object(self.scratch, "os", mock.Mock(wraps=os)) as system:
                system.name = "nt"
                self.assertEqual(self.scratch.in_use(folder), used)

    def test_reading_clears_its_own_folder_and_older_ones(self):
        self.left("old", owner="{")
        picture = self.root / "page.png"
        Image.new("RGB", (64, 36)).save(picture)
        for answer in ([["字"]], WORDS.CannotRead("no")):
            with mock.patch.object(self.scratch.tempfile, "tempdir", str(self.root)), mock.patch.object(WORDS, "read", side_effect=[answer]):
                if isinstance(answer, Exception):
                    self.assertRaises(WORDS.CannotRead, WORDS.look, {"page.png": picture}, (32,))
                else:
                    self.assertEqual(WORDS.look({"page.png": picture}, (32,)), {"page.png": [["字"]]})
            self.assertEqual(list(self.root.iterdir()), [picture])

    def test_a_folder_whose_note_cannot_be_written_is_taken_back(self):
        with mock.patch.object(Path, "write_text", side_effect=OSError(28, "No space left")), self.assertRaises(OSError):
            self.scratch.make("picture_words_", self.root)
        self.assertEqual(list(self.root.iterdir()), [])
        self.assertTrue(self.scratch.in_use(self.scratch.make("picture_words_", self.root)))

    def test_a_stop_while_a_program_starts_ends_it(self):
        note = self.root / "pid"
        code = f"""if True:
            import os, signal, subprocess, sys, time
            sys.path.insert(0, {str(SCRIPTS)!r}); import scratch
            scratch.stop_cleanly(); start = subprocess.Popen
            def slow(*command, **options):   # the request comes when the program runs, but nobody knows its number yet
                if sys.argv[3] == "before": os.kill(os.getpid(), int(sys.argv[1]))
                child = start(*command, **options); open({str(note)!r}, "w").write(str(child.pid))
                if sys.argv[3] == "during": os.kill(os.getpid(), int(sys.argv[1]))
                return child
            subprocess.Popen = slow
            scratch.run([sys.executable, "-c", "import time; time.sleep(60)"], patience=float(sys.argv[2]), stdout=subprocess.PIPE)"""
        for number, wanted in ((signal.SIGTERM, 143), (signal.SIGHUP, 129), (signal.SIGINT, -signal.SIGINT)):
            for patience in ("0", "0.5"):
                for when in ("during", "before"):
                    with self.subTest(number=number, patience=patience, when=when):
                        note.unlink(missing_ok=True)
                        done = subprocess.run([sys.executable, "-c", code, str(int(number)), patience, when], stdin=subprocess.DEVNULL, capture_output=True, timeout=50,
                                              preexec_fn=lambda: [signal.signal(each, signal.SIG_DFL) for each in (signal.SIGINT, signal.SIGHUP)])
                        self.assertEqual(done.returncode, wanted, done.stderr)
                        self.assertRaises(ProcessLookupError, os.kill, int(note.read_text()), 0)

    def test_a_request_to_stop_is_kept_when_the_program_cannot_start(self):
        def fails(*_, **__):
            self.scratch._held.append(SystemExit(143))
            raise FileNotFoundError(2, "no such program")
        with mock.patch.object(self.scratch.subprocess, "Popen", side_effect=fails), self.assertRaises(SystemExit) as stop:
            self.scratch.run(["nothing"])
        self.assertEqual((stop.exception.code, self.scratch._held), (143, None))
        self.assertRaises(FileNotFoundError, self.scratch.run, ["/nowhere/nothing"])
        self.assertRaises(subprocess.TimeoutExpired, self.scratch.run, [sys.executable, "-c", "import time; time.sleep(60)"], timeout=0.2)
        done = self.scratch.run([sys.executable, "-c", "print('out'); import sys; print('err', file=sys.stderr); sys.exit(5)"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.assertEqual((done.returncode, done.stdout.strip(), done.stderr.strip()), (5, "out", "err"))

    def test_a_stop_before_the_caller_clears_leaves_nothing(self):
        code = f"import sys; sys.path.insert(0, {str(SCRIPTS)!r}); import scratch; scratch.make('picture_words_', {str(self.root)!r}); raise SystemExit(143)"
        self.assertEqual(subprocess.run([sys.executable, "-c", code], stdin=subprocess.DEVNULL).returncode, 143)
        self.assertEqual(list(self.root.iterdir()), [])


class SpecTests(DeckCase):
    def test_the_template_is_quiet(self):
        code, out = self.validate(lambda spec: None)
        self.assertEqual((code, "WARN" in out), (0, False), out)

    def test_only_a_16_9_canvas_goes_to_the_image_engine(self):
        for ratio in ("9:16", "4:3", "1:1", "2x 1080x1920", "9:16 (1080x1920)", "1080x1920", "4：3", "3/2", 1.5):
            for canvas in ({"target_ratio": ratio, "safe_area_pct": 6}, ratio):
                code, out = self.validate(lambda spec: spec.update(canvas=canvas))
                self.assertEqual(code, 1, canvas)
                self.assertIn("this skill makes 16:9 slides only", out)
        for ratio in ("16:9", "16：9", "16:9 (1920x1080)", "2x 1920x1080", "4K 16:9", "13.333 x 7.5 in", "1672x941", "16/9", 1.7778, "widescreen", "16:0", None, True):
            self.assertEqual(self.validate(lambda spec: spec["canvas"].update(target_ratio=ratio))[0], 0, ratio)
        for canvas in ("16:9", {}, None, ["16:9"]):   # said, not refused
            code, out = self.validate(lambda spec: spec.update(canvas=canvas))
            self.assertEqual((code, out.count("WARN canvas.safe_area_pct should give")), (0, 1), canvas)

    def test_safe_area(self):
        for area, warned in ((8, 0), ("6%", 0), ({"left": "6%", "right": 6.5, "top": 10, "bottom": "10 %"}, 0), ({"left": 6}, 1), ("some", 1), ({"left": 60, "right": 6, "top": 1, "bottom": 1}, 1)):
            code, out = self.validate(lambda spec: spec["canvas"].update(safe_area_pct=area))
            self.assertEqual((code, out.count("WARN canvas.safe_area_pct")), (0, warned), area)

    def test_speaker_notes_the_packer_would_leave_out(self):
        for notes in (["第一點", "第二點"], {"開場": "問好"}):
            code, out = self.validate(lambda spec: spec["slides"][0].update(speaker_only=notes))
            self.assertEqual(code, 1, notes)
            self.assertIn("slides[1]: speaker_only must be one text", out)
        for notes, warned in (("第一點\n第二點", 0), ("", 0), (None, 0), ([], 0), ({}, 0), ([None], 0), (2026, 1), (False, 1)):
            code, out = self.validate(lambda spec: spec["slides"][0].update(speaker_only=notes))
            self.assertEqual((code, out.count("WARN slides[1]: speaker_only is read as")), (0, warned), notes)

    def test_names_and_folders(self):
        self.assertIn("must be unique", self.validate(lambda spec: spec["slides"][2].update(output="slides/images/PAGE_01.png"))[1])
        self.assertIn("different folders", self.validate(lambda spec: spec["slides"][2].update(output="slides/other/page_03.png"))[1])
        self.assertEqual(self.validate(lambda spec: spec["slides"][2].update(output="page_03.png"))[0], 0)

    def test_plate_words_no_block_carries(self):
        def plate(spec):
            spec["deck"]["output_mode"] = "plate"
            for page in spec["slides"]:
                page["overlay_blocks"] = [{"type": "body", "text": word, "x": 1, "y": 1, "w": 5, "h": 1} for word in CHECKS.words(page["visible_text"])]
            spec["slides"][2]["visible_text"] = "新的標題\n"
        code, out = self.validate(plate)
        self.assertEqual((code, out.count("WARN")), (0, 1), out)
        self.assertIn("slides[3]: no overlay block carries these words of visible_text: 新的標題", out)

    def test_an_unquoted_yes_in_the_words_is_pointed_out(self):
        text = self.save().read_text(encoding="utf-8")
        title = self.pages[0]["visible_text"]["title"]
        for value, warned in (("{left: Yes, right: No}", 2), ("[true, 甲]", 1), ("{left: 'Yes', right: \"No\"}", 0), ("{n: 3.10}", 1), ("{title: NO}", 1)):
            path = self.root / "yes.yaml"
            self.assertEqual(text.count(f"visible_text:\n    title: {title}\n"), 1)
            path.write_text(text.replace(f"visible_text:\n    title: {title}\n", f"visible_text: {value}\n"), encoding="utf-8")
            out = quiet(VALIDATE.main, ["--spec", str(path)])[1]
            self.assertEqual(out.count("put it in quotes"), warned, out)


class MixedSpacingTests(DeckCase):
    """Words a page shows with a Chinese character right against a Latin letter or a digit: INVALID until the spaces are
    added (--fix-spacing) or the piece is allowed with a reason (--allow-spacing PIECE REASON)."""

    @staticmethod
    def pieces(text):
        return [piece for _, piece in CHECKS.spacing_gaps(text)]

    def test_all_four_directions_are_found(self):
        for text in ("打開Claude", "Claude很好", "第3", "3章"):
            self.assertEqual(len(self.pieces(text)), 1, text)
        self.assertEqual(self.pieces("用AI做圖卡"), ["用AI做圖卡"])   # two places close together are one
        self.assertEqual(len(self.pieces("打開Claude Code的設定")), 2)

    def test_spaced_words_and_exceptions_are_left_alone(self):
        for text in ("打開 Claude Code 的設定", "第 3 章", "3D 列印、A4 紙、4K 螢幕、H3 模型、MP4 檔、1080p 畫質", "「AI」很強（GPT）好，Claude。",
                     "到https://example.com/a看", "寄到me@example.com即可", "改report.html再跑", "放在assets/fonts/裡", "用`npm install`安裝",
                     "算$x^2+1$的值", "標籤#AI工具 帳號@someone", "色碼#E27F2E很亮", "填{{name}}這格", "純中文，沒有英數。", "plain English 123"):
            self.assertEqual(self.pieces(text), [], text)

    def test_dates_tags_and_prices_no_longer_hide_what_follows(self):   # F8
        self.assertEqual(self.pieces("報名到3/31止，1/15開課，24/7客服"), ["報名到3/31止", "1/15開課", "24/7客服"])
        self.assertEqual(self.pieces("追蹤@arry老師用AI"), ["老師用AI"])
        self.assertEqual(self.pieces("原價$3000的AI課，早鳥$2000起"), ["價$3000的AI課", "鳥$2000起"])
        self.assertEqual(self.pieces("排名#1的AI工具用AI做圖"), ["排名#1的AI工具用AI做"])   # N5: #1 is a rank, not a tag

    def test_a_page_with_such_words_is_refused(self):
        code, out = self.validate(lambda spec: spec["slides"][0].update(visible_text={"title": "用AI做簡報", "items": ["共3步"]}))
        lines = [line for line in out.splitlines() if "right against a Latin letter or a digit" in line]
        self.assertEqual((code, len(lines)), (1, 1), out)
        self.assertTrue(lines[0].startswith("- slides[1]: 2 place(s)"), lines)
        self.assertIn("用AI做簡報 / 共3步", lines[0])
        self.assertIn("--fix-spacing", lines[0])
        self.assertIn("--allow-spacing PIECE REASON", lines[0])
        self.assertIn("INVALID", out)
        code, out = self.validate(lambda spec: spec["slides"][0].update(visible_text={"title": "用 AI 做簡報", "items": ["共 3 步"]}))
        self.assertEqual((code, "right against" in out), (0, False), out)

    def test_the_list_stops_at_thirty_and_says_how_many_more(self):
        remark = CHECKS.spacing_remarks({"visible_text": [f"第{n}章" for n in range(34)]})[0]
        self.assertTrue(remark.startswith("34 place(s)"), remark)
        self.assertIn("第29章…還有 4 處", remark)
        self.assertNotIn("第30章", remark)

    def test_overlay_text_is_read_and_the_picture_brief_is_not(self):
        self.assertEqual(len(CHECKS.spacing_remarks({"visible_text": "標題", "overlay_blocks": [{"text": "第3章"}, "x", {"text": None}]})), 1)
        self.assertEqual(CHECKS.spacing_remarks({"visible_text": "標題", "visual": "畫一台3D印表機", "visual_intent": "AI機器人", "speaker_only": "講AI的事"}), [])
        self.assertEqual(CHECKS.spacing_remarks({}), [])

    def crowded(self):
        """The template as it is written, with crowded words put into page 1 and an overlay block, and crowded words where
        nothing may change (the picture brief, the notes, a comment)."""
        text = TEMPLATE.read_text(encoding="utf-8")
        first = re.search(r"^( *)visible_text:.*$", text, re.M)
        pad = first.group(1)
        new = (f'{pad}visible_text:\n{pad}  title: "用AI做簡報"   # 標題用AI\n{pad}  items:\n{pad}    - 共3步\n{pad}    - 他說「用AI很快」\n'
               f'{pad}  note: |\n{pad}    第1行\n{pad}    見https://example.com/a說明\n'
               f'{pad}overlay_blocks:\n{pad}  - type: title\n{pad}    text: 第3章用GPT\n{pad}    x: 1\n{pad}  - {{type: body, text: "共5頁"}}')
        text = text[:first.start()] + new + text[first.end():]
        brief = re.search(r"^( *)visual:.*$", text, re.M)     # the picture brief is written for the image engine: never changed
        text = "# 說明用AI，第3版\n" + text[:brief.start()] + brief.group(1) + 'visual: "畫一台3D印表機，講AI的事"' + text[brief.end():]
        path = self.root / "crowded.yaml"
        path.write_bytes(text.replace("\n", "\r\n", 3).encode("utf-8"))
        return path

    def test_fix_spacing_adds_only_the_spaces_and_leaves_every_other_byte(self):
        path = self.crowded()
        before = path.read_bytes().decode("utf-8")
        code, out = quiet(VALIDATE.main, ["--spec", str(path)])
        self.assertEqual(code, 1, out)
        self.assertEqual(path.read_bytes().decode("utf-8"), before, "without --fix-spacing the file is not touched")
        code, out = quiet(VALIDATE.main, ["--spec", str(path), "--fix-spacing"])
        self.assertIn("補了 11 處半形空白", out)
        self.assertNotIn("right against", out)
        after = path.read_bytes().decode("utf-8")
        expected = before
        for old, new in (('title: "用AI做簡報"', 'title: "用 AI 做簡報"'), ("- 共3步", "- 共 3 步"), ("        第1行", "        第 1 行"),
                         ("text: 第3章用GPT", "text: 第 3 章用 GPT"), ('text: "共5頁"', 'text: "共 5 頁"')):
            self.assertEqual(expected.count(old), 1, old)
            expected = expected.replace(old, new)
        self.assertEqual(after, expected)
        for kept in ("# 說明用AI，第3版", "# 標題用AI", "他說「用AI很快」", "見https://example.com/a說明", '"畫一台3D印表機，講AI的事"'):
            self.assertIn(kept, after)
        code, again = quiet(VALIDATE.main, ["--spec", str(path), "--fix-spacing"])
        self.assertIn("補了 0 處半形空白", again)
        self.assertEqual(path.read_bytes().decode("utf-8"), after)

    def test_fix_spacing_does_not_write_what_it_cannot_place(self):
        # a key with crowded words cannot be changed without changing the data: the file stays, the lines say what to change
        text = re.sub(r"^( *)visible_text:.*$", r'\1visible_text: {"第3點": "用AI做簡報"}', TEMPLATE.read_text(encoding="utf-8"), count=1, flags=re.M)
        path = self.root / "key.yaml"
        path.write_text(text, encoding="utf-8")
        code, out = quiet(VALIDATE.main, ["--spec", str(path), "--fix-spacing"])
        self.assertEqual(code, 1, out)
        self.assertEqual(path.read_text(encoding="utf-8"), text)
        self.assertIn("nothing was changed", out)
        self.assertIn("visible_text: '用AI做簡報' -> '用 AI 做簡報'", out)

    def test_an_allowance_needs_a_reason(self):
        change = lambda spec: spec["slides"][0].update(visible_text={"title": "iPhone15發表會", "items": ["共3步"]})   # noqa: E731
        spec = copy.deepcopy(self.spec)
        change(spec)
        path = str(self.save(spec=spec))
        code, out = quiet(VALIDATE.main, ["--spec", path, "--allow-spacing", "iPhone15發表會", "活動正式名稱"])
        self.assertEqual(code, 1, out)
        self.assertIn("spacing allowed: 'iPhone15發表會' (活動正式名稱)", out)
        self.assertIn("spacing allowed: 'iPhone15發表會' let 1 place(s) through on page 1", out)
        self.assertIn("1 place(s)", out)
        self.assertNotIn("iPhone15發表會 /", out)
        code, out = quiet(VALIDATE.main, ["--spec", path, "--allow-spacing", "iPhone15發表會", "活動正式名稱", "--allow-spacing", "共3步", "主辦單位指定寫法"])
        self.assertEqual(code, 0, out)
        for reason in ("", "  "):
            code, out = quiet(VALIDATE.main, ["--spec", path, "--allow-spacing", "iPhone15發表會", reason, "--allow-spacing", "共3步", reason, "--fix-spacing"])
            self.assertEqual(code, 1, out)
            self.assertIn("--allow-spacing: 「iPhone15發表會」的放行理由是空的", out)
            self.assertIn("iPhone15發表會", Path(path).read_text(encoding="utf-8"), "an allowance that is wrong stops the fix too")
        # an allowed piece is not touched by the fix
        code, out = quiet(VALIDATE.main, ["--spec", path, "--allow-spacing", "iPhone15發表會", "活動正式名稱", "--fix-spacing"])
        self.assertEqual(code, 0, out)
        fixed = yaml.safe_load(Path(path).read_text(encoding="utf-8"))["slides"][0]["visible_text"]
        self.assertEqual(fixed, {"title": "iPhone15發表會", "items": ["共 3 步"]})

    def test_links_tags_and_paths_with_chinese_are_left_alone(self):
        """Review N1: an address, a path or a tag with Chinese in it was blocked, and --fix-spacing broke it apart."""
        for text in ("<https://example.com/第3章>", "看 https://example.com/第3章 的說明", "![圖](../素材/第3週/)", "[[第3章筆記]]",
                     "#第3週", "~/Documents/第3章/a.txt", "www.example.com/第3章"):
            self.assertEqual(self.pieces(text), [], text)
            self.assertEqual(CHECKS.spacing_fix(text), (text, 0), text)
        for text in ("用AI/ML工具", "報名到3/31止", "1.AI工具很好用", "Mr.Wang說好", "用pull/push模式", "排名#1的工具", "我們用AI寫.NET程式"):
            self.assertTrue(self.pieces(text), text)       # N5, and AI/ML and 3/31 from the round before

    def test_an_allowance_must_hold_a_gap_and_says_what_it_let_through(self):
        """Review N3: --allow-spacing AI let every AI in the deck through, and nothing said how many."""
        spec = copy.deepcopy(self.spec)
        spec["slides"][0].update(visible_text={"title": "我們用AI做圖", "items": ["AI很快", "共13頁"]})
        path = str(self.save(spec=spec))
        code, out = quiet(VALIDATE.main, ["--spec", path, "--allow-spacing", "AI", "縮寫", "--fix-spacing"])
        self.assertEqual(code, 1, out)
        self.assertIn("「AI」太短", out)
        self.assertIn("3 place(s)", out)
        self.assertIn("我們用AI做圖", Path(path).read_text(encoding="utf-8"), "an allowance that is refused stops the fix too")
        code, out = quiet(VALIDATE.main, ["--spec", path, "--allow-spacing", "用AI做", "講者的原話", "--allow-spacing", "第9章", "沒有這一段"])
        self.assertIn("spacing allowed: '用AI做' let 1 place(s) through on page 1", out)
        self.assertIn("spacing allowed: '第9章' matched nothing", out)
        self.assertIn("2 place(s)", out)

    def test_the_spec_template_passes(self):
        code, out = quiet(VALIDATE.main, ["--spec", str(TEMPLATE)])
        self.assertNotIn("right against", out)


class PictureTests(DeckCase):
    def test_a_good_deck_is_quiet(self):
        code, out = self.verify()
        self.assertEqual((code, "WARN" in out), (0, False), out)
        self.assertIn("every page other than the golden sample was drawn with it", out)

    def test_damaged_pages_are_lines_not_crashes(self):
        whole = self.path(3).read_bytes()
        self.path(1).unlink()
        for data, why in ((b"not a picture", "not a picture"), (b"", "not a picture"), (whole[:len(whole) // 2], "")):
            self.path(3).write_bytes(data)
            code, out = self.verify()
            self.assertEqual(code, 1)
            self.assertIn(f"- page_03.png: cannot be read ({why}", out)
            self.assertIn("- missing page_01.png", out)          # the other pages are still reported
            self.assertIn("pages that need work: page_01.png, page_03.png (2 of 3; leave the others as they are)", out)
        self.path(3).unlink()
        self.path(3).mkdir()
        self.assertTrue(any("page_03.png: is not a file" in line for line in self.errors()))

    @unittest.skipIf(os.name == "nt" or not hasattr(os, "geteuid") or os.geteuid() == 0, "needs file permissions")
    def test_files_that_may_not_be_read(self):
        for path, words in ((self.path(3), "page_03.png: cannot be read ("), (self.images / "page_03.png.ai.json", "page_03.png.ai.json is not a valid record")):
            path.chmod(0)
            self.addCleanup(path.chmod, 0o644)
            self.assertTrue(any(words in line for line in self.errors()))
            path.chmod(0o644)

    def test_records_of_every_kind(self):
        path = self.images / "page_03.png.ai.json"
        good = path.read_bytes()
        record = json.loads(good)
        for data, words in ((b"\xef\xbb\xbf" + good, None), (b"{", "not a valid record"), (b"[]", "not a valid record"), (b"null", "not a valid record"), (b"[" * 200000, "not a valid record"),
                            ("中文".encode("big5"), "not a valid record"), (json.dumps({**record, "references": [{"file": SAMPLE, "sha256": {}}]}).encode(), "older version"),
                            (json.dumps({**record, "references": 5}).encode(), "was not attached"), (json.dumps({**record, "references": ["x", None]}).encode(), "was not attached")):
            path.write_bytes(data)
            if words:
                self.assertTrue(any(words in line for line in self.errors()), data[:40])
            else:
                self.assertEqual(self.warnings(), [])
        path.unlink()
        self.assertIn("- page_03.png: no AI image record", self.errors()[0])

    def test_small_pictures(self):
        for size, blocked, words in (((192, 108), True, "only 192 px wide, too small"), ((639, 359), True, "only 639 px"), ((640, 360), False, "only 640 px wide, it will look blurred"), ((1279, 719), False, "only 1279 px"), ((1280, 720), False, None)):
            picture(self.path(3), 3, size)
            self.record(3)
            found = self.errors() if blocked else self.warnings()
            self.assertEqual(sum("px wide" in line for line in found), 1 if words else 0)
            self.assertTrue(not words or any(words in line for line in found), found)

    def test_companion_files_and_leftovers(self):
        (self.images / "._page_03.png").write_bytes(b"\0" * 50)   # written by macOS on external disks
        self.assertEqual(self.warnings(), [])
        picture(self.images / "page_03_v2.png", 9)
        self.assertIn("- extra page_03_v2.png: not in the spec", self.errors()[0])

    def test_a_name_in_another_case_is_told_to_be_renamed(self):
        for new in ("PAGE_01.PNG", "Page_01.png"):
            for suffix in ("", ".ai.json"):
                old = next(name for name in os.listdir(self.images) if CHECKS.same_name(name, f"page_01.png{suffix}"))
                os.rename(self.images / old, self.images / "aside")
                os.rename(self.images / "aside", self.images / (new + suffix))
            code, out = self.verify()
            self.assertEqual(code, 0 if (self.images / "page_01.png").exists() else 1)   # a disk that tells cases apart must be renamed
            self.assertIn(f"page_01.png: on the disk it is called {new}", out)
            self.assertNotIn("extra", out)
            self.assertNotIn("record names", out)

    def test_accents_written_as_two_characters(self):
        nfc = unicodedata.normalize("NFC", "café.png")
        nfd = unicodedata.normalize("NFD", nfc)
        self.pages[0]["output"] = f"slides/images/{nfc}"
        os.rename(self.path(1), self.images / nfc)
        (self.images / "page_01.png.ai.json").unlink()
        RECORD.write_record(self.images / nfc, engine="codex-cli", prompt=self.prompt(1), refs=[self.images / SAMPLE])
        path = self.images / f"{nfc}.ai.json"
        path.write_text(json.dumps({**json.loads(path.read_text(encoding="utf-8")), "image": nfd}), encoding="utf-8")
        self.assertEqual(self.warnings(), [])

    def test_a_spec_without_pages(self):
        for slides in ([], 5, None, "page"):
            code, out = self.verify(spec={**self.spec, "slides": slides})
            self.assertEqual(code, 1)
            self.assertIn("slides must be a non-empty list", out)

    def test_the_folder_must_be_the_one_the_spec_names(self):
        other = copy.deepcopy(self.spec)
        for page in other["slides"]:
            page["output"] = page["output"].replace("slides/", "slides_ch2/")
        code, out = self.verify(spec=other)
        self.assertEqual(code, 1)
        self.assertIn("the spec puts its pictures in slides_ch2/images, not in", out)
        inner = self.root / "plan" / "spec.yaml"                 # the spec may lie deeper in the project
        inner.parent.mkdir()
        inner.write_bytes(self.save().read_bytes())
        self.assertEqual(quiet(CHECKS.verify, ["--spec", str(inner), "--images-dir", str(self.images)])[0], 0)
        elsewhere = Path(tempfile.mkdtemp(dir=self.root)) / "spec.yaml"
        away = self.root / "another"
        shutil.copytree(self.images, away / "slides" / "images")
        elsewhere.write_bytes(self.save().read_bytes())
        self.assertEqual(quiet(CHECKS.verify, ["--spec", str(elsewhere), "--images-dir", str(away / "slides" / "images")])[0], 1)

    def test_a_second_deck_that_still_names_the_first_ones_sample(self):
        shutil.copytree(self.images, self.root / "slides_ch2" / "images")
        for page in self.pages:
            page["output"] = page["output"].replace("slides/", "slides_ch2/")
        self.images = self.root / "slides_ch2" / "images"
        for number in (2, 1, 3):
            picture(self.path(number), number + 40)
            self.record(number)
        code, out = self.verify()
        self.assertEqual(code, 1)
        self.assertIn("page_01.png: drawn with an older version of the golden sample slides/images/page_02.png;", out)
        self.assertIn("style_reference is slides/images/page_02.png, not this deck's own page_02.png.", out)
        self.spec["design_system"]["style_reference"] = "slides_ch2/images/page_02.png"
        self.assertEqual(self.warnings(), [])
        self.record(3, refs=[])
        self.assertNotIn("style_reference is", self.verify()[1])

    def test_the_sample_is_not_looked_for_by_name_alone(self):
        self.spec["design_system"]["style_reference"] = "slides_ch1/images/page_02.png"
        self.assertIn("golden sample not found: slides_ch1/images/page_02.png", self.errors()[0])
        self.spec["design_system"]["style_reference"] = SAMPLE   # a bare name means the images folder
        self.assertEqual(self.warnings(), [])


class WholePictureTests(DeckCase):
    """2026-12-28: a picture of the right shape went into the deck without being decoded; half a file made half a black page."""

    def pack(self, mode, suffix, data, record=None):
        """(exit text or None, everything printed) of packing three pages, the third with these bytes, over an old deck."""
        spec = copy.deepcopy(self.spec)
        spec["deck"]["output_mode"] = mode
        spec["slides"][2]["output"] = f"slides/images/page_03{suffix}"
        for page in spec["slides"]:
            if mode == "plate":
                page["overlay_blocks"] = [{"type": "body", "text": "春天", "x": 0.8, "y": 0.5, "w": 11.5, "h": 1.8}]
        for old in self.images.glob("page_03*"):
            old.unlink()
        picture = self.images / f"page_03{suffix}"
        picture.write_bytes(data)
        if record:
            Path(f"{picture}.ai.json").write_text(record, encoding="utf-8")
        out = self.root / "deck.pptx"
        out.write_bytes(b"old deck")
        shutil.rmtree(self.root / "_prev", ignore_errors=True)
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            try:
                if mode == "plate":
                    self.packer.pack_plate(self.images, out, spec, families=[["Yuanti TC"]], coverage=lambda font: None, ratio_of=lambda font: 1.25)
                else:
                    self.packer.pack_baked(self.images, out, spec if mode == "baked" else None)
                stopped = None
            except SystemExit as stop:
                stopped = str(stop)
        self.assertEqual(out.read_bytes() == b"old deck", stopped is not None)
        self.assertEqual(list(self.root.glob(".pack_pptx_*")), [])
        self.assertEqual((self.root / "_prev").exists(), stopped is None)
        return stopped, said.getvalue()

    @property
    def packer(self):
        if not hasattr(type(self), "_packer"):
            type(self)._packer = load(PACK_PATH, "shared_pack_pptx")
        return type(self)._packer

    def test_whole_pictures_are_read_and_damaged_ones_are_not(self):
        for size in ((640, 360), (600, 400)):
            good = good_pictures(size)
            self.assertGreaterEqual(len(good) * 2, 70)
            for what, _, data in good:
                with self.subTest(what, size=size):
                    self.assertEqual(CHECKS.whole_picture.read(data).size, size)
            plain = next(data for what, _, data in good if what == "webp of one colour")
            self.assertTrue(plain.endswith(bytes(CHECKS.whole_picture.NEEDLESS)))
            for what, _, data in damaged_pictures(size):
                with self.subTest(what, size=size):
                    self.assertRaises(CHECKS.whole_picture.Broken, CHECKS.whole_picture.read, data)

    @unittest.skipUnless(PACK_PATH and HAS_PPTX, "needs soil-image-deck and python-pptx")
    def test_every_whole_picture_is_packed_and_found_whole_in_the_deck(self):
        render = load(PACK_PATH.with_name("render_check.py"), "shared_render_check")
        for size in ((640, 360), (600, 400)):
            for number, (what, suffix, data) in enumerate(good_pictures(size)):
                for mode in ("baked", "plate") if number % 5 == 0 else ("baked",):
                    with self.subTest(what, size=size, mode=mode):
                        stopped, said = self.pack(mode, suffix, data)
                        self.assertIsNone(stopped)
                        self.assertNotIn("紀錄不符", said)
                        self.assertEqual(render.broken_pictures(self.root / "deck.pptx"), [])

    @unittest.skipUnless(PACK_PATH and HAS_PPTX, "needs soil-image-deck and python-pptx")
    def test_the_packer_stops_at_a_damaged_picture(self):
        for size in ((640, 360), (836, 471), (600, 400)):
            for what, suffix, data in damaged_pictures(size):
                for mode in ("baked", "plate") + (("no spec",) if suffix == ".png" else ()):
                    with self.subTest(what, size=size, mode=mode):
                        stopped, _ = self.pack(mode, suffix, data)
                        self.assertRegex(stopped or "", rf"^page_03\{suffix} 讀不了（.+）：.*沒有打包，已有的簡報沒有動。換成完整的原檔")

    @unittest.skipUnless(PACK_PATH and HAS_PPTX, "needs soil-image-deck and python-pptx")
    def test_a_jpeg_changed_after_its_record_is_pointed_out(self):
        data = next(data for name, _, data in good_pictures((640, 360)) if name == "jpeg 95")
        middle = len(data) // 2
        changed = data[:middle] + bytes(byte ^ 0x15 for byte in data[middle:middle + 4]) + data[middle + 4:]
        CHECKS.whole_picture.read(changed)   # JPEG has no checksum: this decodes
        self.path(3).unlink()
        (self.images / "page_03.jpg").write_bytes(data)
        RECORD.write_record(self.images / "page_03.jpg", engine="codex-cli", prompt=self.prompt(3), refs=[self.images / SAMPLE], note="")
        note = (self.images / "page_03.jpg.ai.json").read_text(encoding="utf-8")
        for bytes_, record, told in ((data, note, False), (changed, note, True), (changed, "{", False), (changed, '{"sha256": 5}', False)):
            stopped, said = self.pack("baked", ".jpg", bytes_, record)
            self.assertIsNone(stopped)
            self.assertEqual("page_03.jpg 和它的 AI 圖紀錄不符" in said, told, (record[:20], said))

    @unittest.skipUnless(PACK_PATH and HAS_PPTX, "needs soil-image-deck and python-pptx")
    def test_make_deck_stops_before_packing(self):
        deck = self.root / "slides" / "deck.pptx"
        deck.write_bytes(b"old deck")
        for size in ((640, 360), (600, 400)):
            cases = [case for case in damaged_pictures(size) if case[0].startswith(("png rgb: ", "jpeg 95: "))]
            whole = next(data for what, _, data in good_pictures(size) if what == "jpeg 95")
            cases.append(("jpeg 95: bytes changed after the record", ".jpg", whole))
            for what, suffix, data in cases:
                with self.subTest(what, size=size):
                    for old in self.images.glob("page_03*"):
                        old.unlink()
                    page = self.images / f"page_03{suffix}"
                    page.write_bytes(whole)
                    self.pages[2]["output"] = f"slides/images/page_03{suffix}"
                    RECORD.write_record(page, engine="codex-cli", prompt=self.prompt(3), refs=[self.images / SAMPLE], note="")
                    if "after the record" in what:
                        middle = len(data) // 2
                        page.write_bytes(data[:middle] + bytes(byte ^ 0x15 for byte in data[middle:middle + 4]) + data[middle + 4:])
                    else:   # the worst case: the record was written for the damaged file
                        page.write_bytes(data)
                        record = Path(f"{page}.ai.json")
                        record.write_text(json.dumps({**json.loads(record.read_text(encoding="utf-8")), "sha256": CHECKS.sha256(page)}), encoding="utf-8")
                    done = subprocess.run([sys.executable, str(SCRIPTS / "make_deck.py"), "--spec", str(self.save()), "--no-ocr", "--until", "pack"], cwd=self.root, stdin=subprocess.DEVNULL,
                                          capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONUTF8": "1"})
                    self.assertEqual(done.returncode, 1, done.stdout)
                    self.assertNotIn("Traceback", done.stdout + done.stderr)
                    self.assertRegex(done.stdout, rf"page_03\{suffix}: cannot be read \(" if "after the record" not in what else rf"page_03\{suffix}")
                    self.assertNotIn("=== 打包", done.stdout)
                    self.assertEqual(deck.read_bytes(), b"old deck")

    @unittest.skipUnless(PACK_PATH and HAS_PPTX, "needs soil-image-deck and python-pptx")
    def test_a_damaged_picture_inside_a_deck_is_found(self):
        render = load(PACK_PATH.with_name("render_check.py"), "shared_render_check")
        deck, broken = self.root / "deck.pptx", self.root / "broken.pptx"
        rgb = good_pictures((640, 360))[0][2]
        self.pack("baked", ".png", rgb)
        for what, _, data in damaged_pictures((640, 360)):
            with self.subTest(what), zipfile.ZipFile(deck) as old, zipfile.ZipFile(broken, "w") as new:
                for part in old.namelist():
                    content = old.read(part)
                    if part == "ppt/presentation.xml":   # the third slide is moved to the second place
                        ids = re.findall(rb"<p:sldId [^>]*/>", content)
                        content = content.replace(b"".join(ids), ids[0] + ids[2] + ids[1])
                    new.writestr(part, data if content == rgb else content)
            found = render.broken_pictures(broken)
            self.assertEqual(len(found), 1, what)
            self.assertRegex(found[0], r"^第 2 頁的圖壞了（image\d\.png：.+）；用完整的原圖重新打包")
        with mock.patch.object(render, "to_pdf", side_effect=RuntimeError("no LibreOffice here")):
            code, out = quiet(render.main, ["--pptx", str(broken), "--out-dir", str(self.root / "render")])
        self.assertEqual(code, 1)
        self.assertLess(out.index("FAIL：第 2 頁的圖壞了"), out.index("FAIL：no LibreOffice here"))

    @unittest.skipUnless(PACK_PATH and HAS_PPTX, "needs soil-image-deck and python-pptx")
    def test_a_damaged_picture_in_a_layout_is_placed(self):
        from pptx import Presentation
        render = load(PACK_PATH.with_name("render_check.py"), "shared_render_check")
        good, other = (data for what, _, data in good_pictures((640, 360)) if what in ("png rgb", "png grey"))
        deck, broken = Presentation(), self.root / "broken.pptx"
        slides = [deck.slides.add_slide(deck.slide_layouts[number]) for number in (6, 5, 6)]
        relation = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"

        def place(part, tree):
            picture = slides[0].shapes.add_picture(io.BytesIO(good), 0, 0)._element
            tree.append(picture)
            next(each for each in picture.iter() if each.tag.endswith("}blip")).set(relation, part.get_or_add_image_part(io.BytesIO(other))[1])
        for owner, words in ((deck.slide_layouts[6], "版面配置「Blank」（第 1、3 頁用到）的圖壞了"), (deck.slide_layouts[2], "版面配置「Section Header」（沒有頁面用到）的圖壞了"), (deck.slide_master, "投影片母片（第 1、2、3 頁用到）的圖壞了")):
            place(owner.part, owner.shapes._spTree)
            deck.save(self.root / "deck.pptx")
            with zipfile.ZipFile(self.root / "deck.pptx") as old, zipfile.ZipFile(broken, "w") as new:
                for part in old.namelist():
                    content = old.read(part)
                    new.writestr(part, content[:len(content) // 2] if content == other else content)
            self.assertEqual(render.broken_pictures(self.root / "deck.pptx"), [])
            found = render.broken_pictures(broken)
            self.assertEqual(len(found), 1)
            self.assertIn(words, found[0])
            self.assertIn("「投影片母片」換掉或刪掉", found[0])
            next(each for each in owner.shapes._spTree if each.tag.endswith("}pic")).getparent().remove(owner.shapes._spTree[-1])
            for key in [key for key, each in owner.part.rels.items() if each.reltype.endswith("/image")]:
                owner.part.drop_rel(key) if hasattr(owner.part, "drop_rel") else owner.part.rels.pop(key)

    @unittest.skipUnless(PACK_PATH and HAS_PPTX, "needs soil-image-deck and python-pptx")
    def test_a_picture_too_large_to_check_is_not_called_damaged(self):
        render = load(PACK_PATH.with_name("render_check.py"), "shared_render_check")
        data = good_pictures((640, 360))[0][2]
        self.pack("baked", ".png", data)
        shutil.copy(self.root / "deck.pptx", self.root / "large.pptx")
        for limit, large in ((640 * 360 // 2, False), (640 * 360 // 2 - 1, True)):   # Pillow warns above the limit and stops above twice of it
            with mock.patch.object(Image, "MAX_IMAGE_PIXELS", limit), warnings.catch_warnings(record=True) as seen:
                warnings.simplefilter("always")
                look, why = CHECKS.look_at(self.path(3))
                try:
                    self.packer.crop_to_ratio(str(self.path(3)), 13.333, 7.5, self.root)
                    stopped = None
                except SystemExit as stop:
                    stopped = str(stop)
                unchecked = []
                self.assertEqual(render.broken_pictures(self.root / "large.pptx", unchecked), [])
                with mock.patch.object(render, "to_pdf", side_effect=RuntimeError("no LibreOffice here")):
                    out = quiet(render.main, ["--pptx", str(self.root / "large.pptx"), "--out-dir", str(self.root / "render")])[1]
                self.assertEqual("WARN：第 3 頁的圖太大" in out, large)
            self.assertEqual(seen, [])
            if large:
                self.assertIn("is too large (230,400 pixels, the limit is 230,398); make it 3840 px wide", why)
                self.assertRegex(stopped, r"^page_03\.png 太大（230,400 pixels.*沒有打包.*sips --resampleWidth 3840 \S*page_03\.png；")
                self.assertRegex(unchecked[-1], r"^第 3 頁的圖太大（image\d\.png：.*沒有檢查")
            else:
                self.assertIsNone(stopped)
                self.assertEqual([line for line in unchecked if "第 3 頁" in line], [])

    def test_what_to_do_is_said_once_and_fits(self):
        with mock.patch.object(Image, "MAX_IMAGE_PIXELS", 640 * 360):   # the pages are 1280x720
            lines = self.errors()
        large = [line for line in lines if "is too large" in line]
        self.assertEqual(len(large), 4)   # the pages, and the golden sample by its path
        for line in large:
            self.assertRegex(line, r"make it 3840 px wide and write its AI image record again$")
        self.path(3).write_bytes(self.path(3).read_bytes()[:3000])
        self.assertRegex(next(line for line in self.errors() if "page_03.png: cannot be read" in line), r"; draw this page again$")

    def test_a_wide_photo_held_upright_is_explained(self):
        for note, size, words in ((6, (1280, 720), "ratio 0.5625 is not 16:9 after it is turned the way its orientation note says (how the phone was held); file information shows 1280x720, the size before turning"),
                                  (1, (720, 1280), "ratio 0.5625 is not 16:9"), (3, (720, 1280), "ratio 0.5625 is not 16:9")):
            exif = Image.Exif()
            exif[0x0112] = note
            picture(self.path(3), 3, size)
            Image.open(self.path(3)).save(self.path(3), exif=exif)
            self.record(3)
            self.assertEqual([line for line in self.errors() if "is not 16:9" in line], [f"- page_03.png: {words}"])

    @unittest.skipUnless(PACK_PATH and HAS_PPTX, "needs soil-image-deck and python-pptx")
    def test_a_photo_is_turned_before_it_is_cropped(self):
        def packed(picture, suffix=".jpg"):
            self.assertIsNone(self.pack("baked", suffix, picture)[0])
            with zipfile.ZipFile(self.root / "deck.pptx") as deck:
                media = max((name for name in deck.namelist() if name.startswith("ppt/media/")), key=lambda name: int(re.findall(r"\d+", name)[0]))
                return deck.read(media), Image.open(io.BytesIO(deck.read(media)))
        for size in ((640, 360), (600, 400)):   # as it is meant to be seen: red above, blue below, green on the left
            seen = Image.new("RGB", size, (200, 40, 40))
            seen.paste((40, 40, 200), (0, size[1] // 2, *size))
            seen.paste((40, 180, 40), (0, 0, size[0] // 4, size[1]))
            for note, back in {2: "FLIP_LEFT_RIGHT", 3: "ROTATE_180", 4: "FLIP_TOP_BOTTOM", 5: "TRANSPOSE", 6: "ROTATE_90", 7: "TRANSVERSE", 8: "ROTATE_270"}.items():
                exif = Image.Exif()
                exif[0x0112] = note
                out = io.BytesIO()
                seen.transpose(Image.Transpose[back]).save(out, "JPEG", quality=95, exif=exif)
                with self.subTest(note=note, size=size):
                    _, picture = packed(out.getvalue())
                    self.assertAlmostEqual(picture.width / picture.height, 16 / 9, delta=0.02)
                    self.assertEqual(picture.getexif().get(0x0112), None)
                    wide, high = picture.size
                    for at, colour in (((wide * 3 // 4, high // 4), (200, 40, 40)), ((wide * 3 // 4, high * 3 // 4), (40, 40, 200)), ((wide // 8, high // 2), (40, 180, 40))):
                        self.assertLess(max(abs(one - other) for one, other in zip(picture.convert("RGB").getpixel(at), colour)), 12, (note, at))
                    look, why = CHECKS.look_at(self.path(3).with_suffix(".jpg"))
                    self.assertEqual((look["size"], why), (size, None))
        exif = Image.Exif()
        exif[0x0112] = 1
        out = io.BytesIO()
        seen.resize((640, 360)).save(out, "JPEG", exif=exif)
        self.assertEqual(packed(out.getvalue())[0], out.getvalue())   # nothing to turn: the file itself

    @unittest.skipUnless(PACK_PATH and HAS_PPTX and CMYK_PROFILE.is_file(), "needs soil-image-deck, python-pptx and a CMYK profile")
    def test_cmyk_is_changed_with_its_profile(self):
        inks, screen = ImageCms.ImageCmsProfile(str(CMYK_PROFILE)), ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB"))
        colours = Image.new("RGB", (600, 400), (200, 60, 40))
        colours.paste((60, 120, 180), (300, 0, 600, 400))
        cmyk = ImageCms.profileToProfile(colours, screen, inks, outputMode="CMYK")
        for profile, off in ((inks.tobytes(), 12), (b"no profile", 90), (screen.tobytes(), 90), (None, 90)):
            out = io.BytesIO()
            cmyk.save(out, "JPEG", quality=95, **({"icc_profile": profile} if profile else {}))
            self.assertIsNone(self.pack("baked", ".jpg", out.getvalue())[0])
            with zipfile.ZipFile(self.root / "deck.pptx") as deck:
                picture = next(image for image in (Image.open(io.BytesIO(deck.read(name))) for name in deck.namelist() if name.startswith("ppt/media/")) if image.size == (600, 338) or image.size == (600, 337))
            self.assertEqual(picture.mode, "RGB")
            kept = picture.info.get("icc_profile")
            self.assertEqual(ImageCms.ImageCmsProfile(io.BytesIO(kept)).profile.xcolor_space.strip() if kept else None, "RGB" if off == 12 else None)
            for at, colour in (((100, 100), (200, 60, 40)), ((450, 100), (60, 120, 180))):
                self.assertLess(max(abs(one - other) for one, other in zip(picture.getpixel(at), colour)), off)

    def test_grey_pages_with_16_bits_are_told_apart(self):
        for number in (1, 2, 3):
            grey = Image.open(self.path(number)).convert("L").convert("I").point(lambda value: value * 257).convert("I;16")
            grey.save(self.path(number))
        for number in (2, 1, 3):
            self.record(number)
        self.assertEqual(self.warnings(), [])
        with mock.patch.object(WORDS, "read", side_effect=lambda paths: [[str(Image.open(path).convert("L").getextrema()[0] < 200)] for path in paths]):
            self.assertEqual(WORDS.look({"a": self.path(1)}, (640,)), {"a": [["True"]]})


class SamePictureTests(DeckCase):
    def copy(self, source, target, **record):
        shutil.copyfile(source, self.path(target))
        self.record(target, **record)

    def test_two_pages_with_different_words(self):
        self.copy(self.path(1), 3)
        self.assertEqual(self.errors(), ["- page_03.png: the same picture as page_01.png, but the spec gives the two pages different words; "
                                         "look which of the two it belongs to and redraw the other"])
        self.assertIn("pages that need work: page_01.png, page_03.png (2 of 3", self.verify()[1])   # either may be the wrong one
        with Image.open(self.path(1)) as image:
            image.save(self.path(3), compress_level=0)            # the same pixels in another file
        self.record(3)
        self.assertIn("the same picture as page_01.png", self.errors()[0])
        with Image.open(self.path(1)) as image:
            image.resize((1920, 1080)).save(self.path(3))
        self.record(3)
        self.assertIn("WARN page_03.png: almost the same picture as page_01.png", self.warnings()[0])

    def test_the_same_words_in_any_order(self):
        self.pages[0]["visible_text"] = {"title": "今天的議程", "items": ["骨架", "版型"]}
        self.pages[2]["visible_text"] = {"items": ["版型", "骨架"], "title": "今天的議程"}
        self.record(1)
        self.copy(self.path(1), 3)
        self.assertEqual(self.warnings(), ["WARN page_03.png: the same picture as page_01.png; fine only when both pages are meant to look alike"])

    def test_plate_pages_may_share_a_picture(self):
        self.spec["deck"]["output_mode"] = "plate"
        self.copy(self.path(1), 3)
        self.assertIn("page_03.png: the same picture as page_01.png; fine only", self.warnings()[0])
        self.copy(self.path(2), 3, refs=[])                       # said to be shared, not drawn
        self.assertIn("page_03.png: the same picture as the golden sample page_02.png; fine only", self.warnings()[0])
        self.record(3)                                            # said to be drawn with the very picture it is
        self.assertIn("- page_03.png: the golden sample page_02.png itself was saved as this page", self.errors()[0])
        self.assertIn("pages that need work: page_03.png (1 of 3", self.verify()[1])
        self.copy(self.path(1), 3, refs=[self.path(1), self.path(2)])
        self.assertIn("- page_03.png: one of its own reference pictures was saved as this page", self.errors()[0])

    def test_an_exact_copy_is_found_behind_a_near_one(self):
        self.pages.append({**copy.deepcopy(self.pages[2]), "page": 4, "output": "slides/images/page_04.png", "visible_text": {"title": "第四頁"}})
        with Image.open(self.path(1)) as image:
            image = image.copy()
        ImageDraw.Draw(image).point((5, 5), (0, 0, 0))            # page 3: nearly page 1; page 4: page 3 once more
        image.save(self.path(3))
        self.record(3)
        self.copy(self.path(3), 4)
        self.assertIn("- page_04.png: the same picture as page_03.png, but the spec gives", self.errors()[0])
        self.copy(self.path(1), 3)                                # three times one picture; the first of them has the words of page 4
        self.copy(self.path(1), 4)
        self.pages[3]["visible_text"] = copy.deepcopy(self.pages[0]["visible_text"])
        self.record(4)
        self.assertEqual([line.split(",")[0] for line in self.errors()], ["- page_03.png: the same picture as page_01.png", "- page_04.png: the same picture as page_03.png"])

    def test_the_sample_page_shown_twice(self):
        self.copy(self.path(2), 3, refs=[])
        self.assertEqual(self.errors(), ["- page_03.png: the same picture as the golden sample page_02.png (a duplicate page); "
                                         "look which of the two it belongs to and redraw the other"])
        self.assertIn("pages that need work: page_02.png, page_03.png (2 of 3", self.verify()[1])
        self.assertEqual(self.errors("--allow-missing-style-ref"), self.errors())   # the flag is about engines, not copies
        self.pages[2]["visible_text"] = copy.deepcopy(self.pages[1]["visible_text"])
        self.record(3)
        self.assertIn("page_03.png: the same picture as the golden sample page_02.png; fine only", self.warnings()[0])

    def test_the_sample_saved_as_a_page(self):
        kept = self.root / "slides" / "style" / "golden_sample.png"
        kept.parent.mkdir()
        self.spec["design_system"]["style_reference"] = "slides/style/golden_sample.png"
        shutil.copyfile(self.path(2), kept)                       # taken from page 2, whose own record lists no sample
        for number in (1, 3):
            self.record(number, refs=[kept])
        self.assertEqual(self.warnings(), [])
        self.copy(kept, 1, refs=[kept])
        wrong = ("- page_01.png: the golden sample slides/style/golden_sample.png itself was saved as this page; draw the page "
                 "(a plate page that is meant to share it: record it without --ref)")
        self.assertEqual(self.errors(), [wrong])                  # page 1 is blamed, not page 2
        picture(self.path(2), 20)
        self.record(2, refs=[kept])
        self.assertEqual(self.errors(), [wrong])                  # and still after page 2 was redrawn
        with Image.open(kept) as image:
            image.save(self.path(1), compress_level=0)
        self.record(1, refs=[kept])
        self.assertEqual(self.errors(), [wrong])
        self.spec["deck"]["style_lock"] = "none"
        self.copy(self.path(3), 1, refs=[self.path(3)])
        self.assertTrue(any("one of its own reference pictures was saved as this page" in line for line in self.errors()))

    def test_only_the_sample_page_is_redrawn_when_the_old_sample_is_kept(self):
        old = self.path(2).read_bytes()
        picture(self.path(2), 21)
        self.record(2)
        code, out = self.verify()
        self.assertIn("pages that need work: page_01.png, page_03.png", out)
        self.assertIn("Keep the earlier sample as its own file", out)
        kept = self.root / "slides" / "style" / "golden_sample.png"
        kept.parent.mkdir()
        kept.write_bytes(old)
        self.record(2, refs=[kept])
        self.spec["design_system"]["style_reference"] = "slides/style/golden_sample.png"
        self.assertEqual(self.warnings(), [])


class PromptTests(DeckCase):
    def change(self, **fields):
        self.pages[2].update(fields)
        return self.warnings()

    def test_words_that_changed_after_the_page_was_drawn(self):
        self.pages[2]["visible_text"] = {"title": "用 ai 寫規格", "labels": ["骨架", "版型"]}
        self.record(3)
        self.assertEqual(self.warnings(), [])
        lacks, draws = "does not have these words of the spec: ", "still draws words the spec does not have: "
        for text, found in (({"title": "用 AI 寫規格", "labels": ["骨架", "版型"]}, (lacks + "用 AI 寫規格;", draws + "用 ai 寫規格.")),
                            ({"title": "用 ai 寫規格", "labels": ["骨架"]}, (draws + "版型.",)), ({"title": "寫規格", "labels": ["骨架", "版型"]}, (draws + "用 ai 寫規格.",)),
                            ({"title": "用 ai 寫規格！", "labels": ["骨架", "版型"]}, (lacks + "用 ai 寫規格！;", draws + "用 ai 寫規格.")), ({}, (draws + "用 ai 寫規格 / 骨架 / 版型.",)),
                            ({"title": "用 ai 寫好規格"}, (lacks + "用 ai 寫好規格;", draws + "用 ai 寫規格 / 骨架 / 版型.")),
                            ({"labels": ["版型", "骨架"], "title": "用ai寫規格"}, ())):
            warned = self.change(visible_text=text)
            self.assertEqual(len(warned), len(found), warned)
            for line, words in zip(warned, found):
                self.assertIn(f"WARN page_03.png: the recorded prompt {words}", line)
        self.pages[2]["visible_text"] = {"title": "別份簡報", "labels": ["春天"]}
        code, out = self.verify()
        self.assertEqual((code, out.count("WARN")), (1, 0), out)
        self.assertIn("- page_03.png: the recorded prompt has none of the words this page has now (別份簡報 / 春天), it draws 用 ai 寫規格 / 骨架 / 版型;", out)
        self.assertIn("pages that need work: page_03.png (1 of 3", out)
        self.spec["deck"]["output_mode"] = "plate"                # the words are not drawn there
        self.assertEqual(self.change(visible_text="別的字"), [])

    def test_a_page_is_not_stopped_for_the_way_its_words_are_written(self):
        for words, sent in (("設計先有語法。", "「設計先有語法」"), ("開場。", "「開場」"), ("設計\n先有語法", "標題 \"設計 先有語法\""), ("設計先有語法嗎", "「設計先有語法」"), ("DESIGN FIRST", "Text: \"Design first\""), ("C#：入門", "「C# 入門」"),
                            ("設計先有語法", "標題：設計先有語法\n標籤：骨架／版型"), ("設計先有語法", '{"title": "設計先有語法"}'), ("第２課", "「第2課」"), ("Three layers", "Title: Three layers."), ("🎉", "「🎉」"), ("甲", "『甲』"), ("2026", "“2026”")):
            self.pages[2]["visible_text"] = {"title": words}
            self.record(3, prompt=self.prompt(3).split("Text:")[0] + sent + "\nbold rounded lettering")
            code, out = self.verify()
            self.assertEqual(code, 0, (words, sent, out))
        for words, sent in (("乙", "「甲」"), ("春天", "標題：設計先有語法"), ("Before and after", "\"Hello, world\""), ("🎉", "「🚀」"), ("4096", "「2026」")):
            self.pages[2]["visible_text"] = {"title": words}
            self.record(3, prompt=self.prompt(3).split("Text:")[0] + sent + "\nbold rounded lettering")
            self.assertIn("has none of the words this page has now", self.errors()[0])

    def test_a_title_quoted_in_pieces_is_found(self):
        head = self.prompt(3).split("Text:")[0]
        for words, sent in (("春天來了", "第一行「春天」，第二行「來了」"), ("25 分鐘", "one huge number 「25」 and a small 「分鐘」 under it"), ("學會提問", "「學會」 in dark blue, 「提問」 in orange"), ("Ask Better", '"Ask" in blue, "Better" in orange'), ("3 步驟", "a huge 「3」 with 「步驟」 beside it")):
            self.pages[2]["visible_text"] = {"title": words}
            self.record(3, prompt=f"{head}{sent}\nbold rounded lettering")
            self.assertTrue(any("does not have these words of the spec" in line for line in self.warnings()), words)   # still said
        for number, words, sent in ((2, "三個步驟就開始", "first line 「三個步驟」, second line 「就開始」"), (1, "番茄鐘怎麼用", "first line 「番茄鐘」, second line 「怎麼用」"), (3, "現在就按下開始", "first line 「現在就」, second line 「按下開始」")):
            self.pages[number - 1]["visible_text"] = {"title": words}
            self.record(number, prompt=f"{self.prompt(number).split('Text:')[0]}{sent}\nbold rounded lettering")
        self.assertEqual(self.verify()[0], 0)                     # every page of the deck in two lines
        self.pages[2]["visible_text"] = {"title": "春天來了"}
        self.assertIn("page_03.png: the recorded prompt has none of the words", self.errors()[0])

    def test_a_label_of_one_letter_is_looked_for_in_the_quotes(self):
        self.pages[2]["visible_text"] = {"title": "選哪一個", "labels": ["B", "C"]}
        self.record(3, prompt=self.prompt(3) + "\nA calm desk, 6 books.")
        self.assertEqual(self.warnings(), [])
        for labels in (["B", "C", "A"], ["B", "C", "6"]):
            self.pages[2]["visible_text"]["labels"] = labels
            self.assertIn(f"does not have these words of the spec: {labels[-1]};", self.warnings()[0])
        self.record(3, prompt=self.prompt(3).split("Text:")[0] + "標題：選哪一個\n標籤：B／C／6\nbold rounded lettering")   # no quotes at all
        self.assertEqual(self.warnings(), [])

    def test_every_page_a_little_different_is_another_deck(self):
        for number in (2, 1, 3):
            self.pages[number - 1]["visible_text"] = {"title": f"第{number}課 光的折射"}
            self.record(number)
        self.assertEqual(self.warnings(), [])
        for number in (1, 2, 3):
            self.pages[number - 1]["visible_text"] = {"title": f"第{number + 3}課 光的折射"}
        self.assertIn("page_01.png, page_02.png, page_03.png: no recorded prompt of this deck has the words its page has now", self.errors()[0])
        self.assertIn("(3 of 3)", self.verify()[1])
        self.pages[1]["visible_text"] = {"title": "第2課 光的折射"}        # one page is right: the others are reminders
        self.assertEqual(sum("does not have these words" in line for line in self.warnings()), 2)

    def test_a_plate_deck_with_another_decks_pictures(self):
        self.spec["deck"]["output_mode"] = "plate"
        mine = ["一杯水裡的吸管看起來折斷了", "光線從空氣斜斜射進水面", "漁夫瞄準比魚更深一點的位置"]
        beans = ["咖啡豆落進手搖磨豆機", "熱水繞圈注入濾紙", "三只杯子排在木桌上"]
        plain = ["A straw in a glass of water that looks broken", "Light entering the water surface at an angle", "A fisherman aiming slightly deeper than the fish"]

        def drawn(briefs, head="Layout cover_hero: title on the left.\n"):
            for number in (2, 1, 3):
                self.record(number, prompt=f"{head}{briefs[number - 1]}\nNo text anywhere, calm area on the left.")

        def spec(briefs):
            for page, brief in zip(self.pages, briefs):
                page["visual"] = brief
        drawn(beans)
        spec(mine)
        self.assertIn("page_01.png, page_02.png, page_03.png: no recorded prompt of this deck asks for the picture its page asks for now", self.errors()[0])
        self.assertIn("(3 of 3)", self.verify()[1])
        for briefs in ([mine[0], *beans[1:]], ["手搖磨豆機裡落進幾顆咖啡豆", "濾紙上繞圈注入熱水", "木桌上排著三只杯子"], plain, ["杯子", "窗", "門"]):   # one page is right; reworded; another language; too short
            spec(briefs)
            self.assertEqual(self.verify()[0], 0, briefs)
        for number, layout in ((2, "relationship_map"), (1, "cover_hero"), (3, "summary_three")):   # names the layouts, no picture
            self.record(number, prompt=f"Layout {layout}: title on the left.\nNo text anywhere.")
        self.assertEqual(self.verify()[0], 0)
        zones = ("heading on the left third, large scene filling the right side, generous empty margin above", "five equal panels in one row, heading over them",
                 "two balanced halves, a thin divider between them, heading across the top")
        for briefs, said, stopped in ((plain, mine, 0), (mine, beans, 1)):   # long English places: a translation passes, another deck does not
            spec(briefs)
            for number in (2, 1, 3):
                self.record(number, prompt=f"Layout cover_hero: {zones[number - 1]}.\n{said[number - 1]}\n畫面上不要有任何文字")
            self.assertEqual(self.verify()[0], stopped, briefs)
        spec([mine[0]] * 3)                                       # one picture asked for three times: nothing to compare it with
        drawn(beans)
        self.assertEqual(self.verify()[0], 0)
        for head in ("", "Layout cover_hero: title on the left.\n"):   # translated, with remarks in the language of the brief
            drawn([f"{one}, quiet morning, shallow depth, warm paper texture {number}. {two}" for number, (one, two) in enumerate(zip(
                plain, ("左側大片留白，柔和的光線", "視線由左邊慢慢移到右邊", "近景特寫，粗糙紙張紋理")))], head=head)
            spec(mine)
            self.assertEqual(self.verify()[0], 0)
        drawn(["", "", ""], head="")                              # an old prompt that says nothing about the picture
        spec(mine)
        self.assertIn("has neither layout.id nor visual", self.warnings()[0])

    def test_invisible_characters_do_not_count(self):
        self.record(3, prompt=self.prompt(3).replace("「", "「\u200b"))
        self.pages[2]["visible_text"] = {"title": self.pages[2]["visible_text"]["title"][:2] + "\u200b" + self.pages[2]["visible_text"]["title"][2:]}
        self.assertEqual(self.warnings(), [])

    def test_quotes_that_are_not_words_to_draw(self):
        self.pages[2]["visible_text"] = {"title": 'He said "Hi"', "body": "第一行\n第二行"}
        base = self.prompt(3).replace("Text:", 'Text: {"title": "He said "Hi""}')
        for extra in ("不要出現「浮水印」或 Logo。", "排除條件：不要出現「螢幕」、「投影幕」、「mockup」", 'Draw no "logo", "watermark" or "screen".', 'Avoid "glossy" plastic.', 'The mood is "calm".', "Match <image1>, no other words.", "「第一行」 above 「第二行」", "「第一行、第二行」", "照「" + self.pages[2]["visual"] + "」畫"):
            self.record(3, prompt=f"{base}\n{extra}")
            self.assertEqual(self.warnings(), [], extra)
        self.pages[0]["visible_text"] = {"title": "Three layers", "labels": ["Base", "Layout"]}
        self.record(1, prompt=self.prompt(1).split("Text:")[0] + 'Text: "Three layers", "Base", "Layout", "Text"\nThe mood is "calm".\nbold rounded lettering')
        warned = [line for line in self.warnings() if "page_01" in line]
        self.assertEqual(len(warned), 1)
        self.assertIn("still draws words the spec does not have: Text.", warned[0])
        self.record(3, prompt=base + "\nText: \"第三行\"")
        self.assertTrue(any("page_03.png: the recorded prompt still draws words the spec does not have: 第三行" in line for line in self.warnings()))

    def test_layout_or_picture_changed(self):
        layout, visual = self.pages[2]["layout"], self.pages[2]["visual"]
        self.assertIn("page_03.png: the recorded prompt does not have layout data_focus;", self.change(layout={"id": "data_focus"})[0])
        self.assertIn("page_03.png: the recorded prompt does not have the picture brief (visual) as it is written now", self.change(layout=layout, visual="完全不同的畫面")[0])
        self.spec["deck"]["output_mode"] = "plate"
        self.assertEqual(len(self.change(layout=layout, visual="完全不同的畫面")), 1)
        self.record(3, prompt="Layout data focus. 另一句 bold rounded lettering")
        self.assertEqual(self.change(layout={"id": "data_focus"}, visual={"brief": "另一句"}), [])
        both = self.change(layout={"id": "section_divider"}, visual="再換一句")   # nothing to tell it by: said once for all such pages
        self.assertEqual(len(both), 1)
        self.assertIn("page_03.png: the recorded prompt has neither layout.id nor visual of the spec", both[0])
        self.assertEqual(self.change(layout={"id": "section_divider"}, visual=""), [])
        self.pages[2]["visual_intent"] = self.pages[2].pop("visual") or visual   # specs handed over from soil-general-deck
        self.record(3, prompt=f"section_divider {visual}")
        self.assertEqual(self.warnings(), [])
        self.assertIn("does not have the picture brief", self.change(visual_intent="又換一句")[0])

    def test_rounded_lettering_is_asked_for_and_not_only_drawn(self):
        self.pages[2]["visible_text"] = {"title": "圓周率"}
        head = f"Layout {self.pages[2]['layout']['id']}. {self.pages[2]['visual']}\n「圓周率」\n"
        for text, warned in (("", 1), ("warm background, thick text", 1), ("字體要粗圓、飽滿", 0), ("圓體繁中", 0), ("圓角的粗字", 0), ("Bold rounded\nTraditional Chinese lettering", 0), ("letters with round ends", 0), ("students around a table", 1)):
            self.record(3, prompt=head + text)
            self.assertEqual(sum("never asks for rounded lettering" in line for line in self.warnings()), warned, text)
        self.pages[2]["visible_text"] = {"title": "選哪一個", "labels": ["A", "B", "o"]}   # letters of "bold rounded" itself
        self.record(3)
        self.assertEqual(self.warnings(), [])
        self.record(3, prompt=self.prompt(3) + '\nA calm "glossy" look.')
        self.assertEqual(self.warnings(), [])
        for label in "Dd":                                        # not found in "Display" or "bold"; o is no longer a label
            self.pages[2]["visible_text"]["labels"] = ["A", "B", label]
            self.assertEqual(len(self.warnings()), 2)
        self.pages[2]["visible_text"] = {"title": "圓的筆記"}      # the words to draw are not a request
        self.record(3, prompt=head.replace("圓周率", "圓的筆記"))
        self.assertIn("never asks for rounded lettering", self.warnings()[0])

    def test_pages_with_the_same_remark_share_a_line(self):
        for number in (2, 1, 3):
            self.record(number, prompt=self.prompt(number).split("Typography")[0].replace("Layout ", ""))
        for page in self.pages:
            page["visual"] = "另一個畫面"
        warned = self.warnings()
        self.assertEqual(len(warned), 2, warned)                  # not two for each page
        self.assertTrue(all(line.startswith("WARN page_01.png, page_02.png, page_03.png: the recorded prompt ") for line in warned))
        self.pages[0]["visual"] = "第一頁自己的畫面"
        self.assertEqual(len(self.warnings()), 2)

    def test_pages_from_different_engines(self):
        self.record(3, engine="gemini-cli")
        self.assertEqual(self.warnings(), ["WARN pages come from different engines, compare their style side by side: codex-cli page_01.png, page_02.png; gemini-cli page_03.png"])

    def test_the_flag_for_engines_without_reference_pictures(self):
        self.record(3, refs=[])
        self.assertIn("the golden sample page_02.png was not attached", self.errors()[0])
        self.assertIn("allowed by --allow-missing-style-ref", self.warnings("--allow-missing-style-ref")[0])


class PictureWordsTests(DeckCase):
    """What the words read in the pictures say. The reader is replaced: what it returns for a picture is set by the test."""

    def read(self, **pages):
        """remarks() for page name -> (its words, what is read in its picture[, what is read at the other sizes])."""
        self.looks = []

        def look(files, widths):
            self.looks.append((list(files), widths))
            first = widths == WORDS.WIDTHS[:1]
            return {name: [pages[name][1 if first or len(pages[name]) < 3 else 2]] * len(widths) for name in files}
        return WORDS.remarks({name: (number, name, list(page[0]), page[3] if len(page) > 3 else "") for number, (name, page) in enumerate(pages.items(), 1)}, look)

    def test_pages_in_their_place_are_quiet(self):
        self.assertEqual(self.read(a=(["光為什麼轉彎？"], ["光爲什麽轉彎"]), b=(["三層一起工作", "骨架", "內容"], ["三層起工作", "骨架内容", "●"]), c=(["地球的水", "人"], ["地球水"]), d=([], ["//", "？", "5"])), [])
        self.assertEqual([names for names, _ in self.looks], [["a", "b", "c", "d"], ["c"]])   # one look was enough for most

    def test_a_page_misread_once_gets_another_look(self):
        self.assertEqual(self.read(a=(["先規劃再生圖", "之前"], ["彩子", "塩仪"], ["先規劃再生圖"]), b=(["四步完成一頁"], ["四步完成一頁"])), [])
        self.assertEqual(self.looks[1], (["a"], WORDS.WIDTHS[1:]))
        long = ["春天的校園裡有三種常見的花", "櫻花在三月中旬以前就會開滿整條路", "杜鵑花"]
        self.assertEqual(self.read(a=(long, long[:2], long)), [])  # most of it was read, a short line only at the other size

    def test_pictures_that_were_mixed_up(self):
        one, two, three = ["光為什麼轉彎", "空氣", "水"], ["三層一起工作"], ["先規劃再生圖"]
        self.assertEqual(self.read(a=(one, two, two), b=(two, one, one), c=(three, three)), [("page", "a", "b"), ("page", "b", "a")])
        self.assertEqual(self.read(a=(one, one), b=(two, one, one)), [("page", "b", "a")])
        self.assertEqual(self.read(a=(["第1課 光的折射"], ["第2課光的折射"]), b=(["第2課 光的折射"], ["第1課光的折射"])), [("page", "a", "b"), ("page", "b", "a")])
        self.assertEqual(self.read(a=(["第1課 光的折射"], ["第l課光的折射"]), b=(["第2課 光的折射"], ["第2課光的折射"])), [])
        self.assertEqual(self.read(a=(["第1課 光的折射"], ["第2課光的折射"]), b=(["第2課 光的折射"], ["第2課光的折射"])), [])   # 1 misread as 2
        self.assertEqual(self.read(a=(["議程"], ["議程"]), b=(["議程"], ["議程"])), [])
        lessons = [[f"第{number}課 開始"] for number in "一二三四"]
        right = {name: (words, words) for name, words in zip("abcd", lessons)}
        self.assertEqual(self.read(**right), [])
        moved = {**right, "a": (lessons[0], lessons[1]), "b": (lessons[1], lessons[2]), "c": (lessons[2], lessons[0])}
        self.assertEqual(self.read(**moved), [("page", "a", "b"), ("page", "b", "c"), ("page", "c", "a")])   # three gone round
        self.assertEqual(self.read(**{**right, "a": (lessons[0], lessons[1])}), [])   # one character, nothing else: perhaps misread
        names, verbs = ["練習一：找主詞"], ["練習二：找動詞"]                   # two characters apart: not a misreading
        self.assertEqual(self.read(a=(names, names), b=(verbs, names)), [("page", "b", "a")])
        self.assertEqual(self.read(a=(["光"], ["光"]), b=(["光合作用"], ["光合作用"]), c=(["光合作用的公式"], ["光合作用的公式"])), [])
        self.assertEqual(self.read(a=(["雲從哪裡來"], ["光合作用的公式"]), b=(["光合作用"], ["光合作用"]), c=(["光合作用的公式"], ["光合作用的公式"])), [("page", "a", "c")])
        self.assertEqual(self.read(a=(["水"], ["水"]), b=(["光為什麼轉彎"], ["水從哪裡來到海邊"], ["水從哪裡來到海邊"]))[0][0], "none")   # 水 alone explains too little

    def test_words_missing_and_words_too_many(self):
        look = ["三層一起工作", "骨架"]
        self.assertEqual(self.read(a=(["三層一起工作", "骨架", "一個很長的說明"], look, look)), [("missing", "a", "一個很長的說明")])
        self.assertEqual(self.read(a=(["三層一起工作", "骨架", "版型"], look)), [])   # two characters are misread too often to say
        self.assertEqual(self.read(a=(["三層一起工作"], ["三層一起工作", "舊的標籤", "x"])), [("extra", "a", "舊的標籤")])
        side = ["先規劃再生圖", "之前之後"]                          # two labels read as one line; 之後 was taken out
        self.assertEqual(self.read(a=(["先規劃再生圖", "之前"], side)), [])
        self.assertEqual(self.read(a=(["先規劃再生圖", "之前"], side, side, "標題 先規劃再生圖 標籤 之前／之後")), [("extra", "a", "之前之後")])
        self.assertEqual(self.read(a=(["三層一起工作", "骨架"], ["三層一起工作", "肯架"], [], "標籤 骨架")), [])
        self.assertEqual(self.read(a=(["一致但不重複"], ["致但不重複"], [], "標題 一致但不重複")), [])
        self.assertEqual(self.read(a=(["完全不同的標題"], ["三層一起工作"], ["三層一起工作"])), [("none", "a", "三層一起工作")])
        self.assertEqual(self.read(a=(["完全不同的標題"], [], [])), [("none", "a", "")])
        self.assertEqual(self.read(a=(["光"], [], []), b=(["A"], ["4"], []), c=(["結語"], [], [])), [])   # too short to miss
        self.assertEqual(self.read(a=(["結語"], ["春天的校園"], ["春天的校園"])), [("none", "a", "春天的校園")])
        self.assertEqual(self.read(a=([], ["多出來的字"])), [("extra", "a", "多出來的字")])

    def test_a_plate_with_words(self):
        self.assertEqual(self.read(a=([], ["光為什麼轉彎", "●"]), b=([], ["？", "一", "6"]), c=([], ["OK"]), d=([], ["Logo"])), [("extra", "a", "光為什麼轉彎"), ("extra", "d", "Logo")])
        self.assertEqual(len(self.looks), 1)

    def test_the_remarks_of_the_check(self):
        def said(answer, *errors):
            with mock.patch.object(WORDS, "remarks", side_effect=answer if isinstance(answer, Exception) else None, return_value=answer), \
                    mock.patch.object(WORDS.scratch, "make", side_effect=AssertionError("not needed here")):
                code, out = quiet(CHECKS.verify, ["--spec", str(self.save()), "--images-dir", str(self.images)])
            self.assertEqual(code, 0, out)                        # they never stop a deck
            return [line for line in out.splitlines() if line.startswith("WARN")]
        self.assertEqual(said([]), [])
        self.assertIn("were not read (only macOS", said(WORDS.CannotRead("only macOS has it"))[0])
        self.assertIn("page_01.png: the words in the picture are those of page 3 (page_03.png), not of this page", said([("page", "page_01.png", "page_03.png")])[0])
        self.assertIn("page_01.png: none of this page's words can be read in the picture, it says: 甲乙.", said([("none", "page_01.png", "甲乙")])[0])
        self.assertIn("page_01.png: not found in the picture: 甲乙丙.", said([("missing", "page_01.png", "甲乙丙")])[0])
        self.assertIn("page_01.png: the picture also says: 甲乙,", said([("extra", "page_01.png", "甲乙")])[0])
        words = self.pages[2]["visible_text"]
        self.pages[2]["visible_text"] = {"title": words["title"], "more": "新加的一句"}
        self.assertEqual(len(said([("missing", "page_03.png", "新加的一句")])), 1)   # the prompt said so already
        self.assertEqual(len(said([("missing", "page_03.png", "新加的一句 / 別的句子")])), 2)

    def test_a_page_the_prompt_already_stopped_is_not_told_again(self):
        self.pages[0]["visible_text"] = {"title": "完全換掉的字"}
        for found, lines in (([("none", "page_01.png", "舊的字")], 0), ([("page", "page_01.png", "page_03.png")], 1)):
            with mock.patch.object(WORDS, "remarks", return_value=found):
                code, out = quiet(CHECKS.verify, ["--spec", str(self.save()), "--images-dir", str(self.images)])
            self.assertEqual((code, out.count("WARN page_01.png: ")), (1, lines), out)

    def test_a_failing_reader_never_hides_what_was_found(self):
        self.path(3).unlink()
        for problem, words in ((mock.patch.object(WORDS.scratch.tempfile, "mkdtemp", side_effect=FileNotFoundError(2, "No usable temporary directory")), "no small copies could be made"),
                               (mock.patch.object(Image.Image, "save", side_effect=OSError(28, "No space left on device")), "No space left on device"),
                               (mock.patch.object(WORDS, "_score", side_effect=ZeroDivisionError("oops")), "ZeroDivisionError: oops"),
                               (mock.patch.object(WORDS, "read", side_effect=MemoryError()), "MemoryError")):
            with problem, mock.patch.object(WORDS, "read", return_value=[["字"]] * 9) if "Zero" in words else contextlib.nullcontext():
                code, out = quiet(CHECKS.verify, ["--spec", str(self.save()), "--images-dir", str(self.images)])
            self.assertEqual(code, 1)
            self.assertIn("- missing page_03.png", out)
            self.assertIn(words, next(line for line in out.splitlines() if "were not read" in line))

    def test_a_remark_about_page_11_is_not_about_page_1(self):
        slides = {name: {"page": number, "visible_text": {"title": title}} for name, number, title in (("1.png", 1, "春天的校園"), ("11.png", 11, "夏天的海邊"))}
        for said, count in ((["11.png: the recorded prompt has none of the words this page has now"], 1), (["11.png, 1.png: the recorded prompt has none of the words this page has now"], 0), ([], 1)):
            with mock.patch.object(WORDS, "remarks", return_value=[("none", "1.png", "別的字")]):
                self.assertEqual(len(CHECKS.picture_remarks(slides, {name: name for name in slides}, {name: ({}, None) for name in slides}, True, said)), count, said)
        with mock.patch.object(WORDS, "remarks", return_value=[("extra", "1.png", "舊標籤")]):
            self.assertEqual(len(CHECKS.picture_remarks(slides, {name: name for name in slides}, {name: ({}, None) for name in slides}, True, ["11.png: still draws 舊標籤"])), 1)

    def test_what_is_said_twice_is_judged_by_the_words_named(self):
        slides = {"1.png": {"page": 1, "visible_text": {"title": "春天的校園", "labels": ["Slide", "水蒸氣"]}}}

        def said(kind, text, *before):
            with mock.patch.object(WORDS, "remarks", return_value=[(kind, "1.png", text)]):
                return CHECKS.picture_remarks(slides, {"1.png": "1.png"}, {"1.png": ({}, None)}, True, [f"1.png: {remark}" for remark in before])
        narrow = "only 1120 px wide, it will look blurred on a full slide (1920x1080 is the usual size)"
        lacks = "the recorded prompt does not have these words of the spec: %s; the spec changed after the page was drawn, or the prompt left them out. Read the picture; redraw it if the words differ"
        draws = "the recorded prompt still draws words the spec does not have: %s. Read the picture; redraw it if the words differ"
        self.assertIn("not found in the picture: Slide / 水蒸氣.", said("missing", "Slide / 水蒸氣", narrow)[0])
        self.assertIn("not found in the picture: 水蒸氣.", said("missing", "Slide / 水蒸氣", narrow, lacks % "春天的校園 / Slide")[0])
        self.assertEqual(said("missing", "Slide / 水蒸氣", lacks % "Slide\n水蒸氣"), [])
        self.assertIn("not found in the picture: 水蒸氣.", said("missing", "水蒸氣", lacks % "水蒸氣的旅行")[0])
        self.assertIn("not found in the picture: Slide.", said("missing", "Slide", draws % "Slide")[0])
        self.assertIn("also says: words,", said("extra", "words", draws % "舊標籤", narrow)[0])
        self.assertEqual(said("extra", "舊標籤 新標籤", draws % "舊標籤 / 新標籤"), [])

    def test_the_words_named_are_read_back_from_the_real_remarks(self):
        picture = {"sha": "x"}
        prompt = "Draw a slide. Title: 「春天的校園」. Label: 「舊的標籤」. Bold rounded letters."
        slides = {"1.png": {"page": 1, "visible_text": {"title": "春天的校園", "labels": ["新的標籤", "水蒸氣"]}}}
        _, remarks = CHECKS.prompt_remarks({"1.png": picture}, slides, {"1.png": ({"prompt": prompt, "sha256": "x"}, None)}, {}, True)
        self.assertEqual({kind: [match[1] for match in map(form.search, remarks) if match] for kind, form in CHECKS.NAMED.items()}, {"missing": ["新的標籤 / 水蒸氣"], "extra": ["舊的標籤"]})

    @unittest.skipUnless(sys.platform == "darwin", "reads with macOS")
    def test_a_reading_that_is_stopped_leaves_nothing(self):
        place = self.root / "tmp"
        place.mkdir()
        for number, code in ((signal.SIGTERM, 143), (signal.SIGHUP, 129)):
            run = subprocess.Popen([sys.executable, str(SCRIPTS / "verify_images.py"), "--spec", str(self.save()), "--images-dir", str(self.images)], env={**os.environ, "TMPDIR": str(place)},
                                   stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, preexec_fn=lambda: signal.signal(signal.SIGHUP, signal.SIG_DFL))
            end = time.time() + 60
            while not list(place.glob("picture_words_*/*.jpg")) and run.poll() is None and time.time() < end:
                time.sleep(0.005)
            run.send_signal(number)
            self.assertEqual(run.wait(60), code)
            self.assertEqual(list(place.iterdir()), [])

    def test_without_the_reader_of_this_computer(self):
        with mock.patch.object(WORDS.sys, "platform", "win32"), self.assertRaises(WORDS.CannotRead):
            WORDS.read(["x.png"])
        for answer in (mock.Mock(stdout=b""), mock.Mock(stdout=b"[null]"), mock.Mock(stdout=b"[]"), subprocess.TimeoutExpired("osascript", 1), OSError("no")):
            with mock.patch.object(WORDS.sys, "platform", "darwin"), mock.patch.object(WORDS.shutil, "which", return_value="/usr/bin/osascript"), \
                    mock.patch.object(WORDS.subprocess, "run", side_effect=[answer]), self.assertRaises(WORDS.CannotRead):
                WORDS.read(["x.png"])

    @unittest.skipUnless(sys.platform == "darwin" and CHINESE_FONT.is_file(), "reads with macOS")
    def test_real_reading(self):
        def draw(number, lines):
            image = Image.new("RGB", (1280, 720), (245, 241, 232))
            pen = ImageDraw.Draw(image)
            for at, line in enumerate(lines):
                pen.text((90, 80 + at * 130), line, font=ImageFont.truetype(str(CHINESE_FONT), 80), fill=(23, 48, 66))
            image.save(self.path(number))
            self.record(number)

        def warned():
            code, out = quiet(CHECKS.verify, ["--spec", str(self.save()), "--images-dir", str(self.images)])
            self.assertEqual(code, 0, out)
            return [line for line in out.splitlines() if line.startswith("WARN")]
        texts = {number: CHECKS.words(self.pages[number - 1]["visible_text"]) for number in (1, 2, 3)}
        for number in (2, 1, 3):
            draw(number, texts[number])
        self.assertEqual(warned(), [])
        draw(1, texts[3])                                         # exchanged, and both recorded again as if they were right
        draw(3, texts[1])
        self.assertEqual([line.split(", not of")[0] for line in warned()], [f"WARN page_0{one}.png: the words in the picture are those of page {two} (page_0{two}.png)" for one, two in ((1, 3), (3, 1))])
        draw(1, [*texts[1], "舊版說明"])                          # taken out of the spec, still in the picture; the prompt is silent about it
        draw(3, texts[3])
        self.assertIn("page_01.png: the picture also says: 舊版說明", warned()[0])


@unittest.skipUnless(PACK_PATH and HAS_PPTX, "needs soil-image-deck next to this skill, and python-pptx (python-tools-python)")
class MakeDeckTests(DeckCase):
    """make_deck.py runs every gate in order and stops at the first one that fails."""

    def setUp(self):
        super().setUp()
        self.deck = self.root / "slides" / "deck.pptx"

    def make(self, *extra, spec=None, script=SCRIPTS / "make_deck.py", env=None):
        done = subprocess.run([sys.executable, str(script), "--spec", str(spec or self.save()), "--no-ocr", *extra], stdin=subprocess.DEVNULL, cwd=self.root,
                              capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONUTF8": "1", **(env or {})})
        self.assertNotIn("Traceback", done.stdout + done.stderr)
        return done.returncode, done.stdout + done.stderr

    def plate(self, spec=None):
        spec = spec or self.spec
        spec["deck"]["output_mode"] = "plate"
        for page in spec["slides"]:
            page["overlay_blocks"] = [{"type": "body", "text": "、".join(CHECKS.words(page["visible_text"])), "x": 0.8, "y": 0.5, "w": 11.5, "h": 1.8}]

    def test_a_good_deck_is_packed(self):
        code, out = self.make("--until", "pack")
        self.assertEqual(code, 0, out)
        from pptx import Presentation
        self.assertEqual(len(Presentation(str(self.deck)).slides), 3)
        for words in ("提醒 0 條", "mode=baked", f"pptx={self.deck}", "codex-cli 3 張", "還沒轉圖複查，不能交付"):
            self.assertIn(words, out)
        self.assertNotIn("之前那份的總覽", out)
        (self.root / "slides" / "render").mkdir()
        (self.root / "slides" / "render" / "montage.png").write_bytes(b"old")
        self.assertIn("montage.png 是之前那份的總覽", self.make("--until", "pack")[1])

    def test_a_bad_spec_stops_everything(self):
        del self.spec["deck"]["output_mode"]
        code, out = self.make()
        self.assertEqual(code, 1)
        self.assertIn("deck.output_mode is required", out)
        self.assertIn("停在「規格」", out)
        self.assertNotIn("verify_images.py", out)

    def test_pictures_and_records_are_reported_together_and_nothing_is_packed(self):
        self.assertEqual(self.make("--until", "pack")[0], 0)
        before = self.deck.read_bytes()
        self.path(3).unlink()
        (self.images / "page_01.png.ai.json").unlink()
        code, out = self.make()
        self.assertEqual(code, 1)
        for words in ("missing page_03.png", "FAIL page_01.png：沒有紀錄檔", "停在「圖與樣張」", "是之前打包的"):
            self.assertIn(words, out)
        self.assertNotIn("pack_pptx.py", out)
        self.assertEqual(self.deck.read_bytes(), before)

    def test_a_picture_that_fails_alone_stops_too(self):
        self.path(3).unlink()
        code, out = self.make("--until", "images")
        self.assertEqual(code, 1)
        self.assertIn("PASS：2 張", out)          # every record left is fine
        self.assertIn("停在「圖與樣張」", out)

    def test_a_record_that_fails_alone_stops_too(self):
        for number in (2, 1, 3):
            self.record(number, engine="other", note="test")
        self.assertEqual(self.make("--until", "images")[0], 0)
        code, out = self.make("--until", "images", "--commercial")
        self.assertEqual(code, 1)
        self.assertIn("停在「AI 圖紀錄」", out)

    def test_the_second_deck_of_a_project_never_takes_the_first_ones_pictures(self):
        for plate in (False, True):
            if plate:
                self.plate()
            self.assertEqual(self.make("--until", "pack")[0], 0)
            before = self.deck.read_bytes()
            second = copy.deepcopy(self.spec)
            for page in second["slides"]:
                page["output"] = page["output"].replace("slides/", "slides_ch2/")
            for sample in ("slides/images/page_02.png", "slides_ch2/images/page_02.png"):
                second["design_system"]["style_reference"] = sample
                path = self.save("spec_ch2.yaml", second)
                code, out = self.make("--until", "pack", spec=path)
                self.assertEqual(code, 1, out)
                self.assertIn(f"images folder not found: {self.root / 'slides_ch2' / 'images'}", out)
                code, out = self.make("--until", "pack", "--images-dir", "slides/images", spec=path)
                self.assertEqual(code, 1, out)
                self.assertIn("停在「圖資料夾」", out)
            self.assertEqual(self.deck.read_bytes(), before)
            shutil.copytree(self.images, self.root / "slides_ch2" / "images")   # drawn: its deck goes next to its own pictures
            code, out = self.make("--until", "pack", spec=path)
            self.assertEqual(code, 0, out)
            self.assertTrue((self.root / "slides_ch2" / "deck.pptx").is_file())
            self.assertEqual(self.deck.read_bytes(), before)
            shutil.rmtree(self.root / "slides_ch2")

    def test_two_picture_folders_side_by_side_give_two_decks(self):
        self.assertEqual(self.make("--until", "pack")[0], 0)
        before = self.deck.read_bytes()
        os.rename(self.images, self.root / "slides" / "images_ch2")
        for page in self.pages:
            page["output"] = page["output"].replace("/images/", "/images_ch2/")
        self.spec["design_system"]["style_reference"] = "slides/images_ch2/page_02.png"
        code, out = self.make("--until", "pack")
        self.assertEqual(code, 0, out)
        self.assertIn(f"pptx={self.root / 'slides' / 'images_ch2.pptx'}", out)
        self.assertEqual(self.deck.read_bytes(), before)
        self.assertFalse((self.root / "slides" / "_prev").exists())
        (self.root / "slides" / "images_ch2_render").mkdir()
        (self.root / "slides" / "images_ch2_render" / "montage.png").write_bytes(b"old")
        self.assertIn("images_ch2_render/montage.png 是之前那份的總覽", self.make("--until", "pack")[1])
        os.rename(self.root / "slides" / "images_ch2", self.root / "slides" / "deck")
        for page in self.pages:
            page["output"] = page["output"].replace("/images_ch2/", "/deck/")
        self.spec["design_system"]["style_reference"] = "slides/deck/page_02.png"
        code, out = self.make("--until", "pack")
        self.assertEqual(code, 0, out)
        self.assertIn("deck_images.pptx", out)
        self.assertEqual(self.deck.read_bytes(), before)

    def test_plate_text_is_checked_before_any_picture_exists(self):
        self.plate()
        for path in self.images.iterdir():
            path.unlink()
        block = self.pages[1]["overlay_blocks"][0]
        block["color"] = "txet"
        code, out = self.make("--until", "spec")
        self.assertEqual(code, 1)
        self.assertIn("txet", out)
        self.assertIn("停在「可編輯字」", out)
        self.assertNotIn("找不到底圖", out)
        del block["color"]
        code, out = self.make("--until", "spec")
        self.assertEqual(code, 0, out)
        self.assertIn("mode=plate", out)
        block["h"] = 0.1
        self.assertEqual(self.make("--until", "spec")[0], 1)
        self.assertEqual(self.make("--until", "spec", "--allow-overflow")[0], 0)

    def test_a_reminder_is_counted_once(self):
        self.plate()
        self.pages[0]["overlay_blocks"].append({"type": "muted", "text": "註", "x": 1, "y": 6, "w": 3, "h": 0.6})
        code, out = self.make("--until", "pack")   # the plate check runs twice and warns about the missing colour twice
        self.assertEqual(code, 0, out)
        self.assertEqual(out.count("design_system.palette 沒有 muted"), 2)
        self.assertIn("提醒 1 條", out)

    def test_another_font_than_the_spec_asks_for_is_a_reminder(self):
        self.plate()
        self.spec["design_system"]["typography"]["plate_font_preferences"] = ["沒有這套圓體 9.9"]
        code, out = self.make("--until", "spec")
        self.assertEqual(code, 0, out)
        self.assertIn("提醒 1 條", out)

    def test_what_is_missing_is_named_before_anything_is_checked(self):
        alone = self.root / "alone" / SKILL.name
        shutil.copytree(SCRIPTS, alone / "scripts", ignore=shutil.ignore_patterns("__pycache__", "pack_pptx.py", "render_check.py"))
        script = alone / "scripts" / "make_deck.py"
        code, out = self.make("--until", "spec", script=script)
        self.assertEqual(code, 0, out)                        # the spec can be checked, but not a word too late
        for words in ("[warn] 後面的關卡還缺", "image-generator 技能的 ai_image_record.py", "soil-image-deck 技能的 pack_pptx.py", "提醒 1 條"):
            self.assertIn(words, out)
        code, out = self.make("--until", "images", script=script)
        self.assertEqual(code, 2)
        self.assertIn("缺少：image-generator 技能的 ai_image_record.py。", out)
        self.assertNotIn("===", out)

    def test_missing_packages_are_not_blamed_on_the_spec(self):
        for module, name in (("yaml", "PyYAML"), ("PIL", "Pillow"), ("pptx", "python-pptx")):
            broken = self.root / f"without_{module}"
            broken.mkdir()
            (broken / f"{module}.py").write_text(f"raise ImportError('No module named {module}')", encoding="utf-8")
            code, out = self.make("--until", "pack", env={"PYTHONPATH": str(broken)})
            self.assertEqual(code, 2, out)
            self.assertIn(f"Python 套件 {name}", out)
            self.assertNotIn("停在", out)

    def test_a_render_folder_that_is_a_file(self):
        (self.root / "r").write_text("x")
        code, out = self.make("--render-dir", "r")
        self.assertEqual(code, 2)
        self.assertIn("是檔案", out)
        self.assertFalse(self.deck.exists())

    @unittest.skipIf(os.name == "nt", "signals of macOS and Linux")
    def test_an_interrupted_run_leaves_the_old_deck(self):
        for number, code in ((signal.SIGINT, 130), (signal.SIGTERM, 143), (signal.SIGHUP, 129)):   # Ctrl-C; a request to stop; a closed terminal
            with self.subTest(number):
                self.interrupt(number, code)
        self.interrupt(signal.SIGTERM, 143, os.kill)              # only make_deck.py is told; it passes it on

    def interrupt(self, number, code, tell=os.killpg):
        (self.root / "writing").unlink(missing_ok=True)
        shutil.rmtree(self.root / "slow", ignore_errors=True)
        self.assertEqual(self.make("--until", "pack")[0], 0)
        shutil.rmtree(self.root / "slides" / "_prev", ignore_errors=True)
        before = self.deck.read_bytes()
        stub = self.root / "slow"
        stub.mkdir()
        (stub / "sitecustomize.py").write_text(   # every write of the new file waits, so that the signal falls into it
            "import sys\nif sys.argv[0].endswith('pack_pptx.py') or 'pack_pptx' in ' '.join(sys.argv):\n    import time, zipfile\n    old = zipfile.ZipFile.writestr\n"
            "    def slow(self, *a, **k):\n        old(self, *a, **k)\n        open(r'%s', 'w').close()\n        time.sleep(5)\n    zipfile.ZipFile.writestr = slow\n" % (self.root / "writing"), encoding="utf-8")
        run = subprocess.Popen([sys.executable, str(SCRIPTS / "make_deck.py"), "--spec", str(self.save()), "--until", "pack", "--no-ocr"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               stdin=subprocess.DEVNULL, env={**os.environ, "PYTHONUTF8": "1", "PYTHONPATH": str(stub)}, start_new_session=True,
                               preexec_fn=lambda: signal.signal(signal.SIGINT, signal.SIG_DFL))   # a test started in the background ignores it
        end = time.time() + 60
        while not (self.root / "writing").exists() and run.poll() is None and time.time() < end:
            time.sleep(0.05)
        self.assertTrue((self.root / "writing").exists())
        tell(run.pid, number)
        out = run.communicate(timeout=60)[0].decode("utf-8")
        self.assertEqual(run.returncode, code, out)
        self.assertEqual("這次沒有跑完" in out, code == 130)
        self.assertEqual(self.deck.read_bytes(), before)
        self.assertFalse((self.root / "slides" / "_prev").exists())
        self.assertEqual(list((self.root / "slides").glob(".pack_pptx_*")), [])

    # 2026-12-28: only make_deck.py was told, LibreOffice ran on and its temporary folder stayed
    def test_a_stop_while_rendering_ends_the_converter_too(self):
        self.assertEqual(self.make("--until", "pack")[0], 0)
        tools, temporary, note = self.root / "tools", self.root / "tmp", self.root / "converter"
        tools.mkdir()
        temporary.mkdir()
        (tools / "soffice").write_text(f"#!/bin/sh\necho $$ > '{note}.new'\nmv '{note}.new' '{note}'\nexec sleep 60\n", encoding="utf-8")
        (tools / "soffice").chmod(0o755)
        for number, code, tell in ((signal.SIGTERM, 143, os.kill), (signal.SIGHUP, 129, os.kill), (signal.SIGTERM, 143, os.killpg), (signal.SIGINT, 130, os.killpg)):
            with self.subTest(number=number, tell=tell):
                note.unlink(missing_ok=True)
                run = subprocess.Popen([sys.executable, str(SCRIPTS / "make_deck.py"), "--spec", str(self.save()), "--no-ocr"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True,
                                       env={**os.environ, "PATH": f"{tools}{os.pathsep}{os.environ['PATH']}", "TMPDIR": str(temporary), "AGENT_DATA_HOME": str(self.root / "data")},
                                       preexec_fn=lambda: [signal.signal(each, signal.SIG_DFL) for each in (signal.SIGINT, signal.SIGHUP)])
                end = time.time() + 60
                while not note.exists() and run.poll() is None and time.time() < end:
                    time.sleep(0.02)
                converter = int(note.read_text())
                tell(run.pid, number)
                out = run.communicate(timeout=60)[0].decode("utf-8")
                self.assertEqual(run.returncode, code, out)
                self.assertEqual(list(temporary.iterdir()), [])
                self.assertRaises(ProcessLookupError, os.kill, converter, 0)

    @unittest.skipUnless(os.environ.get("RUN_RENDER_TEST"), "set RUN_RENDER_TEST=1 to convert with LibreOffice")
    def test_the_whole_way(self):
        code, out = self.make()
        self.assertEqual(code, 0, out)
        self.assertIn("PASS：3 頁", out)
        self.assertTrue((self.root / "slides" / "render" / "montage.png").is_file())


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_SOIL_IMAGE_DECK_TESTS_TEST_IMAGE_DECK_CHECKS_PY_99150ED043

# soil-image-deck/tests/test_scripts.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/tests/test_scripts.py")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/tests/test_scripts.py" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_TESTS_TEST_SCRIPTS_PY_77D9A7B274'
"""Tests for the soil-image-deck scripts. Run with the shared runtime (it has python-pptx):

    python-tools-python -m unittest discover -s tests
    RUN_RENDER_TEST=1 python-tools-python -m unittest discover -s tests   # also converts with LibreOffice

Under a Python without python-pptx the packing and render tests are skipped, the rest still run.
"""
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import os
import platform
import re
import subprocess
import sys
import tempfile
import time
import unittest
import zipfile
from pathlib import Path
from unittest import mock

import yaml
from PIL import Image

SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module  # render_check's "from pack_pptx import ..." then shares PACK, so one patch covers both
    spec.loader.exec_module(module)
    return module


VALIDATE = load("validate_spec")
VERIFY = load("verify_images")
try:
    import pptx  # noqa: F401
    PACK = load("pack_pptx")
    RENDER = load("render_check")
except ImportError:
    PACK = RENDER = None

FAMILIES = [["Yuanti TC", "圓體-繁", "圆体-繁"], ["Helvetica"]]
# Names the review found being matched the wrong way round (installed name inside the spec name).
NEAR_FAMILIES = [["PingFang TC"], ["Noto Sans TC"], ["Heiti TC"], ["Arial"], ["Yuanti SC", "圓體-簡"],
                 ["Yuanti TC", "圓體-繁"], ["jf open 粉圓 2.1"], ["Arial Rounded MT Bold"]]
EVERYTHING = None  # coverage stub: unreadable font table


def no_table(_font):
    return EVERYTHING


@contextlib.contextmanager
def font_sources(fc=mock.DEFAULT, files=mock.DEFAULT, tools=None):
    """Replace where fonts are listed: fc (fc-list faces, None = no fontconfig), files (faces read from font files),
    tools (whether fontTools is there for render_check). The font caches are cleared before and after."""
    with contextlib.ExitStack() as stack:
        if fc is not mock.DEFAULT:
            stack.enter_context(mock.patch.object(PACK, "_faces_from_fc_list", return_value=fc))
        if files is not mock.DEFAULT:
            stack.enter_context(mock.patch.object(PACK, "_faces_from_files", return_value=files))
        if tools is not None:
            stack.enter_context(mock.patch.object(RENDER, "fonttools_available", return_value=tools))
        PACK.clear_font_caches()
        try:
            yield
        finally:
            PACK.clear_font_caches()


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_record(image, refs=()):
    """A minimal ai-image-record-v1 sidecar like image-generator writes (only the fields read here)."""
    record = {"schema": "ai-image-record-v1", "image": image.name, "sha256": digest(image),
              "references": [{"file": Path(ref).name, "sha256": digest(ref)} for ref in refs]}
    Path(f"{image}.ai.json").write_text(json.dumps(record), encoding="utf-8")


def quiet(function, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        result = function(*args, **kwargs)
    return result, out.getvalue()


def exit_message(test, function, *args, **kwargs):
    """Run function, require SystemExit, return its message."""
    with test.assertRaises(SystemExit) as caught:
        quiet(function, *args, **kwargs)
    return str(caught.exception)


# How a hand-written spec breaks: (what replaces page 1's core_point line, what the message must name; {n} is that line).
BROKEN_YAML = (
    ("      core_point: 光: 折射的方向", "stopped at line {n}, column 18: core_point: 光: 折射的方向"),
    ('      core_point: [一, 二', "while parsing a flow sequence, begun at line {n}, column 17: core_point: [一, 二"),
    ('      core_point: "沒有關引號', "stopped at line {after}, "),
    ("\t core_point: 光", "stopped at line {n}, column 1"),
    ("      core_point 光", "while scanning a simple key, begun at line {n}, column "),
    ("      core_point: 2026-02-30", "stopped at line {n}, column "),
    ("      core_point: 光\x07", "line {n}: the invisible character U+0007"),
    ("      core_point: {{重點}}", "stopped at line {n}, column "),
    ("      core_point: !!bool 對", "this value cannot be read as bool"),
    ("      core_point: [&a 1, &a 2]", "found duplicate anchor 'a'"),
    ("---", "expected a single document in the stream but found another document"),
)


def broken_specs(template):
    """(file bytes, the text its message must contain) for every way in BROKEN_YAML, a non-UTF-8 file and endless nesting."""
    lines = template.read_text(encoding="utf-8").splitlines()
    at = next(index for index, line in enumerate(lines) if "core_point:" in line)
    indent = lines[at][:len(lines[at]) - len(lines[at].lstrip())]
    for line, wanted in BROKEN_YAML:
        line = indent + line.strip(" ") if line.startswith("  ") else line
        text = "\n".join(lines[:at] + [line] + lines[at + 1:])
        yield text.encode("utf-8"), wanted.replace("{n}", str(at + 1)).replace("{after}", str(at + 2)).replace("column 18", f"column {len(indent) + 14}").replace("column 17", f"column {len(indent) + 13}")
    yield "標題: 中文".encode("big5"), "is not UTF-8 text"
    yield b"[" * 5000, "nested too deeply"


class DeckCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.images = self.root / "slides" / "images"
        self.images.mkdir(parents=True)
        self.spec = yaml.safe_load((SKILL / "assets" / "soil-spec-template.yaml").read_text(encoding="utf-8"))
        for page in (1, 2, 3):
            image = Image.new("RGB", (640, 360), (40 * page, 80, 120))
            image.paste((250, 250, 250), (20, 20, 120, 60))
            image.save(self.images / f"page_{page:02d}.png")

    def write_spec(self, spec=None):
        path = self.root / "spec.yaml"
        path.write_text(yaml.safe_dump(spec or self.spec, allow_unicode=True), encoding="utf-8")
        return path

    def _validate(self, spec):
        return VALIDATE.main(["--spec", str(self.write_spec(spec))])

    def plate_spec(self):
        spec = copy.deepcopy(self.spec)
        spec["deck"]["output_mode"] = "plate"
        for slide in spec["slides"]:
            slide["overlay_blocks"] = [
                {"type": "title", "text": slide["visible_text"]["title"], "x": 0.8, "y": 0.5, "w": 11.5, "h": 1.8},
                {"type": "body", "text": "一句說明", "x": 0.8, "y": 2.6, "w": 6, "h": 0.8},
            ]
        return spec


class ValidateSpecTests(DeckCase):
    def _validate_quiet(self, spec):
        return quiet(self._validate, spec)

    def test_template_is_valid(self):
        code, out = self._validate_quiet(self.spec)
        self.assertEqual(code, 0, out)

    # 2026-12-26: broken YAML used to end in a traceback
    def test_unreadable_spec_names_the_line_to_fix(self):
        path = self.root / "broken.yaml"
        for data, wanted in broken_specs(SKILL / "assets" / "soil-spec-template.yaml"):
            path.write_bytes(data)
            for main, extra in ((VALIDATE.main, []), (VERIFY.main, ["--images-dir", str(self.images)])):
                with self.subTest(wanted=wanted, main=main.__module__):
                    code, out = quiet(main, ["--spec", str(path), *extra])
                    self.assertEqual(code, 1)
                    self.assertTrue(out.startswith("INVALID\n- "), out)
                    self.assertIn(wanted, out)
        # a quote closed only by a later one: the block it began in is named, not just the line where reading stopped
        path.write_text("slides:\n  - page: 1\n    core_point: '光\n    role: hook\n    title: 折射\n    note: 'x'\n", encoding="utf-8")
        out = quiet(VALIDATE.main, ["--spec", str(path)])[1]
        self.assertIn("stopped at line 6, ", out)
        self.assertIn("while parsing a block mapping, begun at line 2, ", out)
        # U+2028 is a line end for PyYAML, not for editors
        path.write_text('a: "一\u2028二"\nb: c: d\n', encoding="utf-8")
        out = quiet(VALIDATE.main, ["--spec", str(path)])[1]
        self.assertIn("stopped at line 2, column 5: b: c: d", out)
        self.assertIn("on that line or just above it", out)
        # a Windows console that cannot show a character still gets the line number
        path.write_text("a: 💬: b\n", encoding="utf-8")
        for script, extra in (("validate_spec.py", []), ("verify_images.py", ["--images-dir", str(self.images)])):
            result = subprocess.run([sys.executable, str(SCRIPTS / script), "--spec", str(path), *extra], capture_output=True,
                                    env={**os.environ, "PYTHONIOENCODING": "cp950"})
            self.assertEqual((result.returncode, result.stderr), (1, b""))
            self.assertIn(b"stopped at line 1, ", result.stdout)
        path.unlink()
        self.assertIn("cannot read", quiet(VALIDATE.main, ["--spec", str(path)])[1])

    # 2026-12-26: PyYAML reads these without a word; the key or the colour was simply gone and the spec was VALID
    def test_text_that_yaml_drops_is_reported(self):
        path = self.root / "lost.yaml"
        template = (SKILL / "assets" / "soil-spec-template.yaml").read_text(encoding="utf-8")
        for old, new, wanted in (
                ('background: "#F5F1E8"', 'background: "#F5F1E8', 'is not closed and swallows: primary: "#176B87"'),
                ('primary: "#176B87"', "primary: '#176B87", "INVALID"),
                ('background: "#F5F1E8"', "background: #F5F1E8", 'put it in quotes: "#F5F1E8"'),
                ('text: "#173042"', 'text: ""#173042', "a comment needs a space before #"),
                ('text: "#173042"', "text: 173042", "design_system.palette.text is the number 173042"),
                ('text: "#173042"', "text: #333", "palette.text is empty"), ('text: "#173042"', "text: #173042FF", 'put it in quotes: "#173042FF"'),
                ('text: "#173042"', "text: null", "palette.text is empty"), ('text: "#173042"', "text: #深藍", "palette.text is empty"),
                ('target_ratio: "16:9"', "target_ratio: 16:9", 'put it in quotes: "16:9"'),
                ('text: "#173042"', 'text: 深藍"', "the text ends with a quote that never opened"),
                ('text: "#173042"', 'text: "#173042\n    主 色: "#176B87"', 'is not closed and swallows: 主 色: "#176B87"'),
                ('text: "#173042"', 'text: "#17304"', "not a complete colour code")):
            with self.subTest(new=new):
                self.assertEqual(template.count(old), 1)
                path.write_text(template.replace(old, new), encoding="utf-8")
                code, out = quiet(VALIDATE.main, ["--spec", str(path)])
                self.assertEqual(code, 1, out)
                self.assertIn(wanted, out)
        for old, new in (('text: "#173042"', 'text: "深藍（#173042）"'), ('text: "#173042"', 'text: "#173042" # 內文'), ('text: "#173042"', "text: '#173042FF'"), ('text: "#173042"', 'text: "深藍\n      備註: 內文用"'),
                         ('text: "#173042"', 'text: "#173042 深藍"'), ('text: "#173042"', 'text: "#173042（深藍）"'), ('text: "#173042"', 'text: "#173042, #FFFFFF"'), ('text: "#173042"', 'text: "#FFF8"'),
                         ('text: "#173042"', 'text: "深\u2028藍"'), ('text: "#173042"', 'text: "深\u0085藍"'),
                         ("palette:", "palette: # #F5F1E8 系列"), ("palette:", "palette: #F5F1E8")):
            with self.subTest(new=new):
                path.write_text(template.replace(old, new), encoding="utf-8")
                self.assertEqual(quiet(VALIDATE.main, ["--spec", str(path)])[0], 0)

    def test_an_unquoted_hash_is_a_reminder(self):
        path = self.root / "hash.yaml"
        template = (SKILL / "assets" / "soil-spec-template.yaml").read_text(encoding="utf-8")
        for new, count in (("deck:\n  note: #1 重點", 1), ("deck:\n  note: # 待補", 0), ("deck:  # 說明", 0), ("deck:\n  note: '#1 重點'", 0)):
            path.write_text(template.replace("deck:", new, 1), encoding="utf-8")
            code, out = quiet(VALIDATE.main, ["--spec", str(path)])
            self.assertEqual((code, out.count("an unquoted # starts a comment")), (0, count), new)

    def test_text_yaml_would_change_is_blocked_or_pointed_out(self):
        spec_yaml, path = sys.modules["spec_yaml"], self.root / "slip.yaml"

        def result(text):
            path.write_text(text, encoding="utf-8")
            problem = spec_yaml.read_spec(path)[1]
            return "blocked" if problem else "warned" if spec_yaml.doubtful_values(path) else "fine"

        for wanted, texts in (
                ("blocked", ("p: {a: \"#173042, 主 色: '#176B87'\"}\n", 's: {title: Hello, world}\n', 's: {title:設計}\n', 's: {left:6, right:6}\n', 's: {title :"設計"}\n',
                             'a: "\\Phi 與 \\ell"\n', 'a: "\\varphi"\n', 'a: "\\arctan x"\n', 'a: 1\nb: 2\na: 3\n', 's:\n- {title:"設計", b: 1}\n', '底 色: "暖米白\n主 色: 深藍"\n', 'a: "\\theta"\n', 'a: "3 \\times 4"\n',
                             'a: "\\frac{1}{2}"\n', 'a: "\\right)"\n')),
                ("warned", ('a: "a \\nmid b"\n', 'a: "Lines that are\\nparallel"\n', 'a: 重點 #1 光\n', 'a: ##標題\n', 'a:\n  #1 重點\nb: 1\n', 'title: NO\n', 'title: on\n', 'title: 3.10\n', 'title: 007\n', 'a: [甲, 3.10]\n', 'NO: x\n', 'a: "C:\\new"\n', 'a: "x \\neq y"\n', 'a: 約 5cm"\n', "a: Close with…'\n", 'a: [骨架，版型，內容]\n',
                            'a: Q3 2026"\n', 'a: 27"\n', 'a: 寬 5½"\n', 'a: 尺寸 N"\n', 'a: 鍵盤上的 "\n', "a: 折射'\n", 'a:\n- 甲\n  - 乙\n')),
                ("fine", ('a: "Week 8\\nmid-term"\n', "a: '\\theta'\n", 'a: \\theta\n', 'a: "\\\\theta"\n', 'a: "第一行\\n第二行"\n', 'a: "\\nto be"\n', 'a: true\n', 'a: 3.5\n', 'x: 0.50\nbold: yes\nbox: [0.50, 1.20]\n', 'a: "Steps:\\nopen the box"\n', 'a: "step one\\vline two"\n', 'a: "one\\Ltwo"\n', 'show: on    #預設\n', 'a: "聯絡\\n電話"\n', '1: a\n"1": b\n', 'p: "#F5F1E8, hover: #EEE8DC"\n', 's: {a: , b: 1}\n', 's: {title: "Hello, world"}\n', 'a: 2026-12-26\n', 'a: 重點 # 說明\n',
                          'a: ["骨架，版型"]\n', "a: students'\n", 'a: "第一行\n  主 色: 深藍"\n', 'a: "3.10"\n', 'a: &x {c: 1}\nb:\n  <<: *x\n  c: 2\n', 'a:\n#待辦\nb: 1\n'))):
            for text in texts:
                with self.subTest(text=text):
                    self.assertEqual(result(text), wanted)

    def test_a_palette_colour_may_be_described_with_others(self):
        path = self.root / "palette.yaml"
        template = (SKILL / "assets" / "soil-spec-template.yaml").read_text(encoding="utf-8")
        for text in ("漸層，起點: #F5F1E8，終點: #FFFFFF", "暖米白, 點綴: #F4A261", "light: #FFF, dark: #111"):
            path.write_text(template.replace('text: "#173042"', f'text: "{text}"'), encoding="utf-8")
            code, out = quiet(VALIDATE.main, ["--spec", str(path)])
            self.assertEqual(code, 0, out)

    def test_lost_text_leaves_correct_yaml_alone(self):
        read = sys.modules["spec_yaml"].read_spec
        path = self.root / "fine.yaml"
        for text in ('a: "第一行\n  第二行: 說明"\nb: 1\n', 'a: "注意\n    重點: 要寫\n    - 列點"\n', 'a: |\n  x: "y\n  #F5F1E8\n', "a: >\n  k: v\n", 'a: "x" # note\nb: # 說明\n  c: 1\n', "a:\nb: ~\n", "a: # 還沒定\n",
                     'a: ["#111111", "#222222"]\nb: {c: "x: y"}\n', 'a: [\n"x: 1",\n"b"\n]\n', 'a: "C#: 語言"\nb: x#y\n', "a: 主色 #F5F1E8\n", 'a: "上\u2028下"\nb: "x: y"\n', "a: #待補\nb: 1\n", 'a: 寬 5"\nb: 他說"好"\n', "a: 老師說: 好\n".replace(": 好", "：好"), "a: #123 之後補\nb: #add 之後\n", 't: "12:30"\nu: 2026-12-26 12:30:00\n', "c:\n  - # 說明\n    x: 1\n", 'a: &x {c: "#111111"}\nb: *x\nd:\n  <<: *x\n', 'a: "第一行\n第二行"\n', "", "- a\n"):
            path.write_text(text, encoding="utf-8")
            self.assertEqual(read(path), (yaml.safe_load(text), None), text)
        for text in ("s:\n  - t: '甲\n  - t: '乙'\n".replace("'乙'", "乙'"), 'c:\n  - "#F5F1E8\n  - "#176B87"\n', "c:\n  - #F5F1E8\n", "c:\n  - #不要未指定文字\n  - b\n", "t: 12:30\n", 'a: 深藍"\n', 'a: "光\nb: 折射"\n'):
            path.write_text(text, encoding="utf-8")
            self.assertIsNotNone(read(path)[1], text)

    def test_three_same_layouts_in_a_row_fail(self):
        spec = copy.deepcopy(self.spec)
        for slide in spec["slides"]:
            slide["layout"] = {"id": "question_focus", "variant": "x"}
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("repeats more than 2", out)

    def test_plate_without_overlay_blocks_fails(self):
        spec = copy.deepcopy(self.spec)
        spec["deck"]["output_mode"] = "plate"
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("overlay_blocks", out)
        self.assertEqual(self._validate_quiet(self.plate_spec())[0], 0)

    def test_duplicate_output_and_missing_style_reference_fail(self):
        spec = copy.deepcopy(self.spec)
        spec["slides"][2]["output"] = spec["slides"][1]["output"]
        del spec["design_system"]["style_reference"]
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("unique", out)
        self.assertIn("style_reference", out)

    def test_unknown_mode_fails(self):
        spec = copy.deepcopy(self.spec)
        spec["deck"]["planning_mode"] = "fast"
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("deck.planning_mode must be one of", out)

    def test_template_has_no_warnings(self):
        self.assertNotIn("WARN", self._validate_quiet(self.spec)[1])

    def test_visual_intent_counts_as_visual(self):
        spec = copy.deepcopy(self.spec)
        brief = spec["slides"][0].pop("visual")
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("missing visual", out)
        spec["slides"][0]["visual_intent"] = {"mode": "plate", "brief": brief}
        self.assertEqual(self._validate_quiet(spec)[0], 0)

    def test_old_semantic_value_only_warns(self):
        spec = copy.deepcopy(self.spec)
        spec["slides"][2]["semantic_structure"] = "action"
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 0)
        self.assertIn("WARN", out)
        self.assertIn("decision or practice", out)
        spec["slides"][2]["semantic_structure"] = {"not": "a string"}
        self.assertEqual(self._validate_quiet(spec)[0], 0)

    def test_source_refs_need_a_located_source(self):
        spec = copy.deepcopy(self.spec)
        spec["slides"][1]["source_refs"] = ["S1"]
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("'S1'", out)
        spec["sources"] = {"S1": {"location": ""}}
        self.assertEqual(self._validate_quiet(spec)[0], 1)
        spec["sources"] = {"S1": {"location": "textbook vol. 3 p.42"}}
        self.assertEqual(self._validate_quiet(spec)[0], 0)
        spec["slides"][1]["source_refs"] = "S1"
        self.assertEqual(self._validate_quiet(spec)[0], 1)
        spec["slides"][1]["source_refs"] = None  # null means none
        self.assertEqual(self._validate_quiet(spec)[0], 0)

    def test_semantic_values_match_soil_general_deck(self):
        shared = SKILL.parent / "soil-general-deck" / "scripts" / "deck_checks.py"
        if not shared.is_file():
            self.skipTest("soil-general-deck not installed next to this skill")
        import ast
        tree = ast.parse(shared.read_text(encoding="utf-8"))
        values = next(ast.literal_eval(node.value) for node in tree.body if isinstance(node, ast.Assign)
                      and any(getattr(target, "id", None) == "SEMANTIC_STRUCTURES" for target in node.targets))
        self.assertEqual(tuple(values), VALIDATE.SEMANTIC_STRUCTURES)

    # review #8
    def test_layout_must_be_a_mapping_with_an_id(self):
        for layout, expected in (("made_up_layout", "layout must be a mapping"), ({"variant": "x"}, "layout needs an id"),
                                 ({"id": "made_up"}, "unsupported layout id made_up")):
            spec = copy.deepcopy(self.spec)
            for slide in spec["slides"]:
                slide["layout"] = copy.deepcopy(layout)
            code, out = self._validate_quiet(spec)
            self.assertEqual(code, 1, layout)
            self.assertIn(expected, out)

    # review #12
    def test_malformed_spec_is_reported_not_crashed(self):
        spec = copy.deepcopy(self.spec)
        spec["slides"] = None
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("slides must be a non-empty list", out)
        spec = copy.deepcopy(self.spec)
        spec["design_system"] = "warm"
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("design_system must be a mapping", out)
        spec = copy.deepcopy(self.spec)
        spec["deck"]["slide_count"] = "3"
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("slide_count must be an integer", out)
        spec = copy.deepcopy(self.spec)
        spec["slides"][0]["soil_phase"] = ["hook"]
        self.assertEqual(self._validate_quiet(spec)[0], 1)

    # review #13
    def test_required_fields_need_content(self):
        for key, value in (("learning_task", ""), ("core_point", None), ("visual", ""), ("visible_text", {}),
                           ("output", "  ")):
            spec = copy.deepcopy(self.spec)
            spec["slides"][0][key] = value
            code, out = self._validate_quiet(spec)
            self.assertEqual(code, 1, key)
            self.assertIn("is empty", out)
        spec = copy.deepcopy(self.spec)
        spec["slides"][0]["speaker_only"] = ""
        self.assertEqual(self._validate_quiet(spec)[0], 0)
        spec["slides"][0]["output"] = "slides/images/page_01"
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("must be an image file", out)

    # second review #4, #13, #14
    def test_output_mode_schema_and_output_type(self):
        spec = copy.deepcopy(self.plate_spec())
        del spec["deck"]["output_mode"]
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("deck.output_mode is required", out)
        spec = copy.deepcopy(self.spec)
        spec["schema_version"] = "soil_image_deck_v1"
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("schema_version must be soil_image_deck_v2", out)
        for value in (1, {"path": "slides/images/page_01.png"}):
            spec = copy.deepcopy(self.spec)
            spec["slides"][0]["output"] = value
            code, out = self._validate_quiet(spec)
            self.assertEqual(code, 1, value)
            self.assertIn("output must be a file path written as text", out)

    # final review #2, #8, #12, #13
    def test_final_review_spec_rules(self):
        spec = copy.deepcopy(self.spec)
        spec["deck"] = None
        spec["slides"][1]["visible_text"] = {"title": "這是一段超過二十個中文字的標題文字會被畫進圖片裡面嗎"}
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("deck must be a non-empty mapping", out)
        self.assertIn("deck.output_mode is required", out)
        spec = self.plate_spec()
        spec["deck"]["output_mode"] = "baked"
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("baked pages cannot carry overlay_blocks", out)
        spec = copy.deepcopy(self.spec)
        spec["slides"][0]["visual"] = ""
        spec["slides"][0]["visual_intent"] = {"brief": "一個具體的衝突"}
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 0, out)
        spec = copy.deepcopy(self.spec)
        spec["design_system"]["palette"] = ["#FFFFFF"]
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("design_system.palette must be a mapping", out)

    # codex-presentation-skills image-poster-deck: at most 20 characters drawn into one image
    def test_baked_text_is_limited_to_twenty_characters(self):
        spec = copy.deepcopy(self.spec)
        spec["slides"][1]["visible_text"] = {"title": "三層一起工作", "labels": ["概念定位與誤解", "脈絡與節奏安排", "頁面架構"]}
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("characters to draw (limit 20)", out)
        self.assertEqual(VALIDATE.drawn_length({"title": "SOIL 為什麼？"}), 5.0)  # 4 letters = 2, 3 Chinese, no "？"
        plate = self.plate_spec()
        plate["slides"][1]["visible_text"] = spec["slides"][1]["visible_text"]
        self.assertEqual(self._validate_quiet(plate)[0], 0)


class SkillFilesTests(unittest.TestCase):
    def test_frontmatter_and_codex_prompt(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\nname: soil-image-deck\n"))
        prompt = yaml.safe_load((SKILL / "agents" / "openai.yaml").read_text(encoding="utf-8"))["interface"]["default_prompt"]
        self.assertIn("$soil-image-deck", prompt)

    def test_spec_reader_is_the_same_file_in_yaml_image_deck(self):
        other = SKILL.parent / "yaml-image-deck" / "scripts" / "spec_yaml.py"
        if not other.is_file():
            self.skipTest("yaml-image-deck not installed next to this skill")
        self.assertEqual((SCRIPTS / "spec_yaml.py").read_bytes(), other.read_bytes())

    # review #17
    def test_skill_describes_the_sample_check_like_the_program(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("第 2 頁起", text)
        self.assertIn("除了樣張本身", text)


class VerifyImagesTests(DeckCase):
    def setUp(self):
        super().setUp()
        sample = self.images / "page_02.png"  # the template's style_reference
        write_record(sample)
        for page in (1, 3):
            write_record(self.images / f"page_{page:02d}.png", [sample])

    def run_verify(self, *extra, spec=None):
        path = self.write_spec(spec)
        return quiet(VERIFY.main, ["--spec", str(path), "--images-dir", str(self.images), "--no-ocr", *extra])

    def test_clean_folder_passes(self):
        code, out = self.run_verify()
        self.assertEqual(code, 0, out)
        self.assertIn("drawn with it", out)

    def test_leftover_and_missing_are_reported(self):
        Image.new("RGB", (640, 360)).save(self.images / "page_02_bad.png")
        (self.images / "page_03.png").unlink()
        code, out = self.run_verify()
        self.assertEqual(code, 1)
        self.assertIn("extra page_02_bad.png", out)
        self.assertIn("missing page_03.png", out)

    def test_record_sidecars_are_not_extra(self):
        self.assertTrue((self.images / "page_01.png.ai.json").is_file())
        self.assertEqual(self.run_verify()[0], 0)

    def test_page_without_golden_sample_fails(self):
        write_record(self.images / "page_03.png")
        code, out = self.run_verify()
        self.assertEqual(code, 1)
        self.assertIn("page_03.png: the golden sample page_02.png was not attached", out)

    def test_missing_record_fails(self):
        (self.images / "page_01.png.ai.json").unlink()
        code, out = self.run_verify()
        self.assertEqual(code, 1)
        self.assertIn("page_01.png: no AI image record", out)

    def test_older_sample_is_reported(self):
        Image.new("RGB", (640, 360), "red").save(self.images / "page_02.png")  # sample redrawn afterwards
        write_record(self.images / "page_02.png")
        code, out = self.run_verify()
        self.assertEqual(code, 1)
        self.assertIn("older version of the golden sample", out)

    # review #7
    def test_stale_record_fails(self):
        Image.new("RGB", (640, 360), "blue").save(self.images / "page_03.png")  # redrawn, record not rewritten
        code, out = self.run_verify()
        self.assertEqual(code, 1)
        self.assertIn("page_03.png: the record is stale", out)

    # second review #15
    def test_renamed_picture_and_redrawn_picture_are_told_apart(self):
        Image.new("RGB", (640, 360), "green").save(self.images / "page_03_v2.png")
        write_record(self.images / "page_03_v2.png", [self.images / "page_02.png"])
        (self.images / "page_03.png").unlink()
        (self.images / "page_03_v2.png").rename(self.images / "page_03.png")
        (self.images / "page_03_v2.png.ai.json").rename(self.images / "page_03.png.ai.json")
        code, out = self.run_verify()
        self.assertEqual(code, 1)
        self.assertIn("the record names 'page_03_v2.png', not 'page_03.png'", out)
        self.assertNotIn("stale", out)

    # final review #7
    def test_second_copy_of_the_sample_is_a_duplicate(self):
        (self.images / "page_03.png").write_bytes((self.images / "page_02.png").read_bytes())
        (self.images / "page_03.png.ai.json").unlink()
        code, out = self.run_verify()
        self.assertEqual(code, 1)
        self.assertIn("page_03.png: the same picture as the golden sample page_02.png (a duplicate page)", out)
        self.assertNotIn("drawn with it", out)

    # final review #11
    def test_spec_that_is_not_a_mapping_is_invalid(self):
        path = self.root / "list.yaml"
        path.write_text("- a\n- b\n", encoding="utf-8")
        code, out = quiet(VERIFY.main, ["--spec", str(path), "--images-dir", str(self.images)])
        self.assertEqual(code, 1)
        self.assertIn("is not a YAML mapping", out)

    # second review #14
    def test_non_text_output_is_reported(self):
        spec = copy.deepcopy(self.spec)
        spec["slides"][0]["output"] = 1
        code, out = self.run_verify(spec=spec)
        self.assertEqual(code, 1)
        self.assertIn("slides[1]: output must be a file path written as text", out)

    def test_allow_flag_and_style_lock_none(self):
        write_record(self.images / "page_03.png")
        code, out = self.run_verify("--allow-missing-style-ref")
        self.assertEqual(code, 0, out)
        self.assertIn("WARN", out)
        spec = copy.deepcopy(self.spec)
        spec["deck"]["style_lock"] = "none"
        self.assertEqual(self.run_verify(spec=spec)[0], 0)

    def test_missing_sample_file_fails(self):
        spec = copy.deepcopy(self.spec)
        spec["design_system"]["style_reference"] = "slides/images/sample_gone.png"
        code, out = self.run_verify(spec=spec)
        self.assertEqual(code, 1)
        self.assertIn("golden sample not found", out)


@unittest.skipUnless(PACK, "python-pptx not installed; run with python-tools-python")
class PackTests(DeckCase):
    def slides_of(self, path):
        from pptx import Presentation
        return list(Presentation(str(path)).slides)

    def plate(self, spec, **kwargs):
        kwargs.setdefault("families", FAMILIES)
        kwargs.setdefault("coverage", no_table)
        kwargs.setdefault("ratio_of", lambda font: 1.25)
        return quiet(PACK.pack_plate, self.images, self.root / "plate.pptx", spec, **kwargs)

    def test_baked_with_spec_ignores_leftovers_and_writes_notes(self):
        Image.new("RGB", (640, 360)).save(self.images / "page_02_bad.png")
        out = self.root / "deck.pptx"
        _, text = quiet(PACK.pack_baked, self.images, out, self.spec)
        slides = self.slides_of(out)
        self.assertEqual(len(slides), 3)
        self.assertIn("page_02_bad.png", text)
        self.assertEqual(slides[0].notes_slide.notes_text_frame.text, self.spec["slides"][0]["speaker_only"])
        with zipfile.ZipFile(out) as archive:   # without it Keynote cannot open a deck that has notes
            self.assertIn(b"notesMasterIdLst", archive.read("ppt/presentation.xml"))

    def test_baked_without_spec_uses_strict_names_only(self):
        Image.new("RGB", (640, 360)).save(self.images / "page_02_v1.png")
        out = self.root / "deck.pptx"
        quiet(PACK.pack_baked, self.images, out, None)
        self.assertEqual(len(self.slides_of(out)), 3)

    def test_baked_without_spec_stops_on_gap(self):
        (self.images / "page_02.png").unlink()
        message = exit_message(self, PACK.pack_baked, self.images, self.root / "deck.pptx", None)
        self.assertIn("頁碼要從 1 連續", message)

    def test_baked_missing_planned_page_stops(self):
        (self.images / "page_03.png").unlink()
        message = exit_message(self, PACK.pack_baked, self.images, self.root / "deck.pptx", self.spec)
        self.assertIn("缺少 spec 列出的圖", message)
        self.assertIn("page_03.png", message)
        self.assertFalse((self.root / "deck.pptx").exists())

    def test_font_resolution(self):
        self.assertEqual(PACK.resolve_rounded_font(["Yuanti TC"], FAMILIES), ("Yuanti TC", False))
        self.assertEqual(PACK.resolve_rounded_font(["jf open 粉圓 2.1"], FAMILIES), ("Yuanti TC", True))
        self.assertEqual(PACK.resolve_rounded_font(["圓體-繁"], FAMILIES), ("Yuanti TC", False))
        message = exit_message(self, PACK.resolve_rounded_font, ["jf open 粉圓 2.1"], [["Helvetica"]])
        self.assertIn("不會默默換成尖角字型", message)

    # review #1
    def test_preferences_never_fall_to_a_shorter_family(self):
        for wanted in (["PingFang TC Rounded"], ["Noto Sans TC Rounded"], ["Heiti TC Rounded"], ["Arial Rounded"]):
            found, substituted = PACK.resolve_rounded_font(wanted, NEAR_FAMILIES)
            self.assertNotIn(found, {"PingFang TC", "Noto Sans TC", "Heiti TC", "Arial"}, wanted)
            self.assertTrue(substituted, wanted)
        self.assertEqual(PACK.resolve_rounded_font(["Yuanti"], NEAR_FAMILIES), ("Yuanti TC", True))  # not SC
        self.assertEqual(PACK.resolve_rounded_font(["jf open 粉圓"], NEAR_FAMILIES), ("jf open 粉圓 2.1", True))
        spec = self.plate_spec()
        spec["design_system"]["typography"]["plate_font_preferences"] = ["PingFang TC Rounded"]
        _, text = self.plate(spec, check_only=True, families=NEAR_FAMILIES)
        self.assertIn("沒有完全相同的字族，改用", text)
        self.assertNotIn("使用 spec 指定的字型", text)

    def test_plate_writes_east_asian_font(self):
        spec = self.plate_spec()
        spec["design_system"]["typography"]["plate_font_preferences"] = ["jf open 粉圓 2.1"]
        out = self.root / "plate.pptx"
        _, text = self.plate(spec)
        self.assertIn("改用 Yuanti TC", text)
        with zipfile.ZipFile(out) as archive:
            xml = archive.read("ppt/slides/slide1.xml").decode("utf-8")
        self.assertIn('<a:ea typeface="Yuanti TC"', xml)
        self.assertIn('<a:latin typeface="Yuanti TC"', xml)
        self.assertEqual(RENDER.fonts_used(out), ["Yuanti TC"])

    def test_plate_check_only_and_missing_image(self):
        out = self.root / "plate.pptx"
        self.plate(self.plate_spec(), check_only=True)
        self.assertFalse(out.exists())
        (self.images / "page_02.png").unlink()
        message = exit_message(self, PACK.pack_plate, self.images, out, self.plate_spec(), families=FAMILIES,
                               coverage=no_table)
        self.assertIn("page 2: 找不到底圖 page_02.png", message)

    # review #4 and #19
    def test_overflow_and_bounds(self):
        long_text = {"type": "body", "text": "這是一段很長的說明文字" * 6, "x": 1, "y": 1, "w": 2, "h": 0.5}
        errors, warnings = PACK.check_block(dict(long_text), "b", allow_overflow=False)
        self.assertTrue(any("估算，轉圖複查為準" in e for e in errors))
        errors, warnings = PACK.check_block(dict(long_text), "b", allow_overflow=True)
        self.assertEqual(errors, [])
        self.assertTrue(any("--allow-overflow" in w for w in warnings))
        outside = {"type": "title", "text": "標題", "x": 12, "y": 1, "w": 3, "h": 1.8}
        self.assertTrue(any("超出投影片" in e for e in PACK.check_block(outside, "b", False)[0]))
        # 72 pt in 1.4 inch: LibreOffice needs about 1.44 inch (review #19)
        tight = {"type": "title", "text": "為什麼要學？", "x": 0.8, "y": 0.6, "w": 11.5, "h": 1.4}
        self.assertTrue(PACK.check_block(dict(tight), "b", False)[0])
        self.assertEqual(PACK.check_block(dict(tight, h=1.6), "b", False), ([], []))

    def test_estimate_covers_the_rendered_heights(self):
        # Heights LibreOffice drew for the review's three boxes (Yuanti TC, 144 dpi): 1.25, 1.44 and 0.97 inch.
        yuanti = 1.4  # hhea ascent+descent of Yuanti TC
        self.assertGreaterEqual(PACK.estimate_height_in("第一行說明\n第二行說明\n第三行說明", 21, 6, 1.2, yuanti), 1.25)
        self.assertGreaterEqual(PACK.estimate_height_in("三層一起工作", 72, 11.5, 1.2, yuanti), 1.44)
        self.assertGreaterEqual(PACK.estimate_height_in("MMMM WWWW MMMM WWWW", 26, 3.6, 1.2, yuanti), 0.97)
        self.assertEqual(PACK.wrapped_lines("MMMM WWWW MMMM WWWW", 26 / 72, 3.6), 2)  # breaks between words
        self.assertEqual(PACK.wrapped_lines("一二三四五六", 1.0, 3.0), 2)  # Chinese breaks anywhere
        self.assertEqual(PACK.wrapped_lines("", 1.0, 3.0), 1)
        self.assertEqual(PACK.estimate_height_in("字", 72, 0.5), float("inf"))

    # review #3 and #14
    def test_numeric_strings_are_converted_and_bad_values_stop(self):
        block = {"type": "body", "text": "一句", "x": "0.8", "y": 1, "w": 6, "h": "1.0", "size": "30",
                 "line_spacing": "1.5", "align": "Center", "anchor": "middle"}
        self.assertEqual(PACK.check_block(block, "b", False)[0], [])
        self.assertEqual((block["x"], block["size"], block["line_spacing"]), (0.8, 30.0, 1.5))
        card = {"type": "card", "x": 1, "y": 1, "w": 2, "h": 1, "border": "primary", "border_width": "2"}
        self.assertEqual(PACK.check_block(card, "b", False)[0], [])
        self.assertEqual(card["border_width"], 2.0)
        bad = [({"border_width": -3, "type": "card", "border": "primary"}, "border_width 不能小於 0"),
               ({"bold": "false"}, "bold 要寫 true 或 false"),
               ({"align": 1}, "align 只能是"), ({"align": "centre"}, "align 只能是"),
               ({"anchor": "center"}, "anchor 只能是"),
               ({"size": "big"}, "size 要是數字"), ({"size": True}, "size 要是數字"),
               ({"type": "progress", "current": 1, "total": 3.5}, "total 要是整數"),
               ({"type": "progress", "current": 4, "total": 3}, "0 ≤ current ≤ total"),
               ({"text": 2026}, "text 要是文字"), ({"x": None}, "x、y、w、h 都要填")]
        for change, expected in bad:
            case = {"type": "body", "text": "一句", "x": 1, "y": 1, "w": 6, "h": 1, **change}
            errors = PACK.check_block(case, "b", False)[0]
            self.assertTrue(any(expected in e for e in errors), (change, errors))
        shape_text = PACK.check_block({"type": "bar", "x": 1, "y": 1, "w": 2, "h": 0.1, "text": "略過"}, "b", False)
        self.assertEqual(shape_text[0], [])
        self.assertTrue(any("不顯示 text" in w for w in shape_text[1]))

    def test_numeric_strings_pack_without_crashing(self):
        spec = self.plate_spec()
        spec["slides"][0]["overlay_blocks"].append({"type": "card", "x": "1", "y": "4", "w": "3", "h": "1",
                                                     "border": "primary", "border_width": "2"})
        spec["slides"][0]["overlay_blocks"][1].update(size="24", line_spacing="1.5")
        self.plate(spec)
        self.assertEqual(len(self.slides_of(self.root / "plate.pptx")), 3)

    def test_webp_is_converted_for_powerpoint(self):
        spec = copy.deepcopy(self.spec)
        for slide in spec["slides"]:
            name = Path(slide["output"]).stem
            Image.open(self.images / f"{name}.png").save(self.images / f"{name}.webp")
            slide["output"] = f"slides/images/{name}.webp"
        out = self.root / "deck.pptx"
        quiet(PACK.pack_baked, self.images, out, spec)
        self.assertEqual(len(self.slides_of(out)), 3)

    # review #15
    def test_nothing_is_left_in_the_image_folder(self):
        for page in (1, 2, 3):  # 3:2 images force a crop
            Image.new("RGB", (300, 200), (60 * page, 90, 90)).save(self.images / f"page_{page:02d}.png")
        before = sorted(p.name for p in self.images.iterdir())
        out_dir = self.root / "slides" / "out"
        quiet(PACK.pack_baked, self.images, out_dir / "deck.pptx", self.spec)
        self.assertEqual(sorted(p.name for p in self.images.iterdir()), before)
        self.assertEqual(sorted(p.name for p in out_dir.iterdir()), ["deck.pptx"])

    # review #16
    def test_existing_output_moves_to_prev(self):
        out = self.root / "deck.pptx"
        out.write_bytes(b"old deck")
        _, text = quiet(PACK.pack_baked, self.images, out, self.spec)
        kept = list((self.root / "_prev").glob("deck-*.pptx"))
        self.assertEqual(len(kept), 1)
        self.assertEqual(kept[0].read_bytes(), b"old deck")
        self.assertIn(str(kept[0]), text)
        self.assertEqual(len(self.slides_of(out)), 3)

    def test_colour_names_are_checked(self):
        typo = {"type": "title", "text": "標題", "x": 0.8, "y": 0.6, "w": 11.5, "h": 1.8, "color": "txet"}
        self.assertTrue(any("txet" in e for e in PACK.check_block(dict(typo), "b", False)[0]))
        short = dict(typo, color="#FFF")
        self.assertTrue(any("#RRGGBB" in e for e in PACK.check_block(short, "b", False)[0]))
        card = {"type": "card", "x": 1, "y": 1, "w": 2, "h": 1, "bg": "nope"}
        self.assertTrue(any("nope" in e for e in PACK.check_block(card, "b", False)[0]))
        palette = PACK.plate_palette({"design_system": {"palette": {"primary": "blue"}}})
        self.assertTrue(any("要寫成 #RRGGBB" in e for e in PACK.check_block(dict(typo, color="primary"), "b", False, palette)[0]))
        self.assertEqual(PACK.check_block(dict(typo, color="#173042"), "b", False)[0], [])

    def test_plate_rejects_typo_and_warns_on_builtin_fallback(self):
        spec = self.plate_spec()
        spec["slides"][0]["overlay_blocks"][0]["color"] = "txet"
        message = exit_message(self, PACK.pack_plate, self.images, self.root / "p.pptx", spec, check_only=True,
                               families=FAMILIES, coverage=no_table)
        self.assertIn("txet", message)
        spec = self.plate_spec()
        spec["slides"][0]["overlay_blocks"].append({"type": "muted", "text": "註", "x": 0.8, "y": 6, "w": 4, "h": 0.5})
        _, text = self.plate(spec, check_only=True)
        self.assertIn("palette 沒有 muted", text)
        self.assertNotIn("palette 沒有 bg", text)

    def test_named_fonts_must_match_exactly(self):
        spec = self.plate_spec()
        spec["design_system"]["typography"]["title_font"] = "GenSenRounded TW"
        spec["slides"][1]["overlay_blocks"][1]["font"] = "Yuanti"
        message = exit_message(self, PACK.pack_plate, self.images, self.root / "p.pptx", spec, check_only=True,
                               families=FAMILIES, coverage=no_table)
        self.assertIn("title_font: 字型「GenSenRounded TW」沒裝", message)
        self.assertIn("字型「Yuanti」沒裝", message)
        self.assertIn("Yuanti TC", message)  # the near name is offered as a hint, not used
        spec = self.plate_spec()
        spec["design_system"]["typography"]["title_font"] = "圓體-繁"
        self.plate(spec)
        self.assertEqual(RENDER.fonts_used(self.root / "plate.pptx"), ["Yuanti TC"])

    # review #6
    def test_font_must_cover_the_text(self):
        spec = self.plate_spec()
        spec["design_system"]["typography"]["title_font"] = "Arial Rounded MT Bold"
        families = FAMILIES + [["Arial Rounded MT Bold"]]
        latin_only = frozenset(range(32, 127))
        message = exit_message(self, PACK.pack_plate, self.images, self.root / "p.pptx", spec, check_only=True,
                               families=families,
                               coverage=lambda font: latin_only if font == "Arial Rounded MT Bold" else None)
        self.assertIn("字型「Arial Rounded MT Bold」沒有這些字：為 U+70BA、什 U+4EC0、麼 U+9EBC、要 U+8981、學 U+5B78", message)
        _, text = self.plate(self.plate_spec(), check_only=True)
        self.assertIn("讀不到字型「Yuanti TC」的字表", text)

    # review #11
    def test_summary_names_the_fonts_actually_written(self):
        spec = self.plate_spec()
        spec["design_system"]["typography"]["title_font"] = "Helvetica"
        _, text = self.plate(spec)
        self.assertIn("字型 Helvetica、Yuanti TC", text.splitlines()[-1])
        self.assertEqual(RENDER.fonts_used(self.root / "plate.pptx"), ["Helvetica", "Yuanti TC"])

    # review #2
    def test_mode_must_match_the_spec(self):
        path = self.write_spec(self.plate_spec())
        message = exit_message(self, PACK.main, ["--images-dir", str(self.images), "--mode", "baked", "--spec", str(path),
                                                 "--output", str(self.root / "x.pptx")])
        self.assertIn("deck.output_mode 是 plate", message)
        self.assertFalse((self.root / "x.pptx").exists())

    # review #9 (simulated; not run on Windows)
    def test_windows_registry_names(self):
        self.assertEqual(PACK.windows_family_names("GenSenRounded TW R (OpenType)"),
                         [["GenSenRounded TW"], ["GenSenRounded TW R"]])
        self.assertEqual(PACK.windows_family_names("Microsoft JhengHei & Microsoft JhengHei UI (TrueType)"),
                         [["Microsoft JhengHei"], ["Microsoft JhengHei UI"]])
        self.assertEqual(PACK.windows_family_names("Microsoft JhengHei Bold & Microsoft JhengHei UI Bold (TrueType)"),
                         [["Microsoft JhengHei"], ["Microsoft JhengHei Bold"], ["Microsoft JhengHei UI"],
                          ["Microsoft JhengHei UI Bold"]])
        self.assertEqual(PACK.windows_family_names("Noto Sans TC (TrueType)"), [["Noto Sans TC"]])
        with mock.patch.object(PACK.platform, "system", return_value="Windows"), \
                mock.patch.object(PACK, "_windows_registry_names",
                                  return_value=["GenSenRounded TW R (OpenType)", "Segoe UI Light (TrueType)",
                                                "Microsoft JhengHei & Microsoft JhengHei UI (TrueType)"]):
            families = PACK.installed_font_families()
        self.assertEqual(PACK.resolve_rounded_font(["GenSenRounded TW"], families), ("GenSenRounded TW", False))
        self.assertEqual(PACK.find_font("Microsoft JhengHei", families, exact=True), "Microsoft JhengHei")
        self.assertEqual(PACK.find_font("Segoe UI Light", families, exact=True), "Segoe UI Light")

    # second review #1
    def test_shapes_ignore_font(self):
        spec = self.plate_spec()
        spec["slides"][0]["overlay_blocks"].append({"type": "card", "x": 1, "y": 4, "w": 3, "h": 1, "font": "Yuanti TC"})
        _, text = self.plate(copy.deepcopy(spec), check_only=True)
        self.assertIn("card 沒有文字，不用 font，已略過", text)
        self.plate(spec)
        self.assertEqual(len(self.slides_of(self.root / "plate.pptx")), 3)

    # second review #2
    def test_null_numbers_mean_not_written(self):
        spec = self.plate_spec()
        extra = [{"type": "progress", "x": 1, "y": 7, "w": 3, "h": 0.2, "current": None, "total": 3},
                 {"type": "progress", "x": 5, "y": 7, "w": 3, "h": 0.2, "current": 1, "total": None},
                 {"type": "card", "x": 1, "y": 4, "w": 3, "h": 1, "border": "primary", "border_width": None}]
        spec["slides"][0]["overlay_blocks"] += extra
        body = spec["slides"][0]["overlay_blocks"][1]
        body.update(text="第一行\n第二行", h=1.5, line_spacing=None)
        self.plate(spec)
        self.assertEqual((extra[0]["current"], extra[1]["total"], extra[2]["border_width"], body["line_spacing"]),
                         (1, 10, 1.5, 1.2))
        with zipfile.ZipFile(self.root / "plate.pptx") as archive:
            xml = archive.read("ppt/slides/slide1.xml").decode("utf-8")
        # every paragraph of the title and of the two-line body carries the 1.2 spacing the estimate used
        self.assertEqual(xml.count('<a:spcPct val="120000"/>'), 3)

    # second review #3
    def test_output_must_be_a_pptx_file(self):
        folder = self.root / "slides"
        message = exit_message(self, PACK.pack_baked, self.images, folder, self.spec)
        self.assertIn(".pptx", message)
        self.assertTrue((self.images / "page_01.png").is_file())
        picture = self.images / "page_01.png"
        message = exit_message(self, PACK.pack_baked, self.images, picture, self.spec)
        self.assertIn(".pptx", message)
        self.assertEqual(Image.open(picture).format, "PNG")
        odd = self.root / "deck.pptx"
        odd.mkdir()
        message = exit_message(self, PACK.main, ["--images-dir", str(self.images), "--spec", str(self.write_spec()),
                                                 "--output", str(odd)])
        self.assertIn("不是一般檔案", message)
        self.assertTrue(odd.is_dir())
        self.assertFalse((self.root / "_prev").exists())

    # second review #4
    def test_baked_stops_on_overlay_blocks(self):
        spec = self.plate_spec()
        spec["deck"]["output_mode"] = "baked"
        message = exit_message(self, PACK.pack_baked, self.images, self.root / "deck.pptx", spec)
        self.assertIn("overlay_blocks", message)
        self.assertFalse((self.root / "deck.pptx").exists())

    # second review #6, #9
    def test_list_type_and_single_string_preferences(self):
        spec = self.plate_spec()
        spec["slides"][0]["overlay_blocks"].append({"type": ["title"], "text": "x", "x": 1, "y": 4, "w": 3, "h": 1})
        message = exit_message(self, PACK.pack_plate, self.images, self.root / "p.pptx", spec, check_only=True,
                               families=FAMILIES, coverage=no_table)
        self.assertIn("type=['title'] 不支援", message)
        spec = self.plate_spec()
        spec["design_system"]["typography"]["plate_font_preferences"] = "jf open 粉圓"
        _, text = self.plate(spec, check_only=True, families=[["Yuanti TC"], ["jf open 粉圓 2.1"]])
        self.assertIn("spec 指定的字型 jf open 粉圓 本機", text)

    # second review #7
    def test_cmyk_images_are_cropped(self):
        spec = copy.deepcopy(self.spec)
        for page, slide in enumerate(spec["slides"], 1):
            Image.new("CMYK", (300, 200), (10 * page, 20, 30, 0)).save(self.images / f"page_{page:02d}.jpg")
            (self.images / f"page_{page:02d}.png").unlink()
            slide["output"] = f"slides/images/page_{page:02d}.jpg"
        quiet(PACK.pack_baked, self.images, self.root / "cmyk.pptx", spec)
        self.assertEqual(len(self.slides_of(self.root / "cmyk.pptx")), 3)

    # second review #8 and #11
    def test_fc_list_that_lists_nothing_falls_back_and_index_low_bits(self):
        for code, out in ((0, ""), (1, "")):
            done = subprocess.CompletedProcess(["fc-list"], code, out, "Fontconfig error")
            with mock.patch.object(PACK.subprocess, "run", return_value=done):
                self.assertIsNone(PACK._faces_from_fc_list())
        line = "Some Var,Some Var Bold|Bold|SomeVar-Bold|22675456|/fonts/SomeVar.ttc\n"
        with mock.patch.object(PACK.subprocess, "run", return_value=subprocess.CompletedProcess(["fc-list"], 0, line, "")):
            faces = PACK._faces_from_fc_list()
        self.assertEqual(faces[0]["index"], 22675456 & 0xFFFF)

    # second review #10
    def test_long_word_starts_a_new_line(self):
        self.assertEqual(PACK.wrapped_lines("一二三四五六" + "A" * 20, 20 / 72, 3.0), 3)
        blk = {"type": "body", "text": "一二三四五六" + "A" * 20, "x": 1, "y": 1, "w": 3.0, "h": 0.8, "size": 20,
               "line_spacing": 1.0}
        self.assertTrue(PACK.check_block(blk, "b", False, None, 1.4)[0])

    # final review #4
    def test_matched_alias_is_reported_as_replaced(self):
        spec = self.plate_spec()
        spec["design_system"]["typography"]["title_font"] = "圓體-繁"
        _, text = self.plate(copy.deepcopy(spec), check_only=True)
        self.assertIn("title_font 寫的「圓體-繁」改用本機的字族名稱「Yuanti TC」", text)
        spec["design_system"]["typography"]["plate_font_preferences"] = ["圓體-繁"]
        _, text = self.plate(spec, check_only=True)
        self.assertIn("spec 指定的字型「圓體-繁」改用本機的字族名稱「Yuanti TC」", text)

    # final review #5
    def test_empty_optional_fields_mean_not_written(self):
        spec = self.plate_spec()
        spec["slides"][0]["overlay_blocks"][1].update(font="", size="", align="", anchor="")
        spec["slides"][1]["overlay_blocks"][1].update(font="  ")
        spec["slides"][2]["overlay_blocks"].append({"type": "card", "x": 1, "y": 4, "w": 3, "h": 1, "font": ""})
        _, text = self.plate(copy.deepcopy(spec), check_only=True)
        self.assertNotIn("card 沒有文字", text)
        self.plate(spec)
        self.assertEqual(RENDER.fonts_used(self.root / "plate.pptx"), ["Yuanti TC"])
        self.assertEqual(spec["slides"][0]["overlay_blocks"][1]["size"], 21)

    # final review #6
    def test_format_characters_are_not_missing_glyphs(self):
        spec = self.plate_spec()
        spec["slides"][0]["overlay_blocks"][1]["text"] = "一句\u200b說明\ufeff"
        chars = frozenset(ord(c) for c in "為什麼要學？三層一起工作先決定學習任務一句說明")
        self.plate(copy.deepcopy(spec), check_only=True, coverage=lambda font: chars)
        spec["slides"][0]["overlay_blocks"][1]["text"] = "一句說明囧"
        message = exit_message(self, PACK.pack_plate, self.images, self.root / "p.pptx", spec, check_only=True,
                               families=FAMILIES, coverage=lambda font: chars)
        self.assertIn("沒有這些字：囧 U+56E7", message)

    # final review #8 (message) and #13
    def test_baked_overlay_message_and_palette_list(self):
        spec = self.plate_spec()
        spec["deck"]["output_mode"] = "baked"
        message = exit_message(self, PACK.pack_baked, self.images, self.root / "deck.pptx", spec)
        self.assertIn("把 spec 改成 plate 並重生無字底圖", message)
        spec = self.plate_spec()
        spec["design_system"]["palette"] = ["#FFFFFF"]
        _, text = self.plate(spec, check_only=True)
        self.assertIn("plate 檢查通過", text)

    # 2026-12-28: the old deck used to be moved away first, and a full disk left a broken deck.pptx in its place
    def test_a_failed_save_leaves_the_old_deck_in_place(self):
        out = self.root / "deck.pptx"
        out.write_bytes(b"old deck")
        for target, name in ((PACK.os, "replace"), (type(PACK.new_presentation()[0]), "save")):
            with mock.patch.object(target, name, side_effect=lambda *a, real=getattr(target, name): real(*a) if "_prev" in str(a) else (_ for _ in ()).throw(OSError(28, "No space left"))):
                message = exit_message(self, PACK.pack_baked, self.images, out, self.spec)
            self.assertIn("No space left", message)
            self.assertIn("原本的 deck.pptx 沒有動", message)
            self.assertEqual(out.read_bytes(), b"old deck")
            self.assertEqual(list(self.root.glob(".pack_pptx_*")), [])
            self.assertEqual(list((self.root / "_prev").glob("*")) if (self.root / "_prev").exists() else [], [])
        out.unlink()
        with mock.patch.object(type(PACK.new_presentation()[0]), "save", side_effect=OSError("full")):
            self.assertIn("沒有產生簡報", exit_message(self, PACK.pack_baked, self.images, out, self.spec))
        self.assertFalse(out.exists())

    # 2026-12-28: a run ended with kill -9 cannot clean up after itself
    def test_scratch_folders_of_killed_runs_are_cleared_a_day_later(self):
        out = self.root / "deck.pptx"
        old = time.time() - PACK.scratch.OLD - 60

        def left(name, files=("finished.pptx", "page_01__13.33x7.50.png"), owner=None, age=old):
            folder = self.root / f".pack_pptx_{name}"
            folder.mkdir()
            for file in files:
                (folder / file).write_bytes(b"half")
            if owner:
                (folder / "owner.json").write_text(owner if isinstance(owner, str) else json.dumps(owner), encoding="utf-8")
            for path in (*folder.iterdir(), folder):
                os.utime(path, (age, age))
            return folder

        here = platform.node()
        gone = subprocess.Popen([sys.executable, "-c", ""])
        gone.wait()
        clear = [left("b", owner={"pid": gone.pid, "host": here}), left("c", owner={"pid": os.getpid(), "host": "another-mac"}), left("d", owner="{"), left("e", ("previous.pptx",), "{")]
        keep = [left("young", owner="{", age=old + 3600), left("busy", owner={"pid": os.getpid(), "host": here}), left("mine", ("notes.txt",), "{"), left("no note"), left("empty", ())]
        inner = left("nested", ())
        (inner / "folder").mkdir()
        os.utime(inner, (old, old))
        (self.root / ".pack_pptx_file").write_text("not a folder")
        _, text = quiet(PACK.pack_baked, self.images, out, self.spec)
        self.assertEqual([path.name for path in clear if path.exists()], [])
        self.assertEqual([path.name for path in (*keep, inner, self.root / ".pack_pptx_file") if not path.exists()], [])
        self.assertEqual(text.count("上次中途停掉留下的暫存"), len(clear))
        self.assertEqual(len(self.slides_of(out)), 3)
        self.assertEqual(len(list(self.root.glob(".pack_pptx_*"))), len(keep) + 2)   # and none of its own

    def test_an_output_folder_that_cannot_be_written(self):
        for target, name in ((PACK.scratch.tempfile, "mkdtemp"), (Path, "write_text")):   # not even the folder; its note does not fit
            with mock.patch.object(target, name, side_effect=PermissionError("read-only")):
                self.assertIn("寫不進", exit_message(self, PACK.pack_baked, self.images, self.root / "deck.pptx", self.spec))
            self.assertEqual(list(self.root.glob(".pack_pptx_*")), [])

    def test_a_crop_that_cannot_be_written_is_one_line(self):
        out = self.root / "deck.pptx"
        out.write_bytes(b"old deck")
        Image.new("RGB", (1600, 1000), "white").save(self.images / "page_02.png")
        for pack in (lambda: PACK.pack_baked(self.images, out, self.spec), lambda: PACK.pack_plate(self.images, out, self.plate_spec(), families=FAMILIES, coverage=no_table)):
            with mock.patch.object(Image.Image, "save", side_effect=OSError(28, "No space left on device")):
                self.assertIn("page_02.png 裁切或轉檔失敗：[Errno 28] No space left on device；沒有打包", exit_message(self, pack))
            self.assertEqual(out.read_bytes(), b"old deck")
            self.assertEqual(list(self.root.glob(".pack_pptx_*")), [])

    @unittest.skipUnless(hasattr(os, "chflags"), "macOS locks files this way")
    def test_a_locked_old_deck_leaves_nothing_behind(self):
        out = self.root / "deck.pptx"
        out.write_bytes(b"old deck")
        os.utime(out, (1_700_000_000,) * 2)
        os.chflags(out, 2)   # UF_IMMUTABLE: Finder's Locked
        self.addCleanup(lambda: out.exists() and os.chflags(out, 0))
        for _ in range(2):
            with contextlib.redirect_stdout(io.StringIO()) as said:
                self.assertRaisesRegex(SystemExit, "原本的 deck.pptx 沒有動", PACK.pack_baked, self.images, out, self.spec)
            self.assertNotIn("沒清掉", said.getvalue())
            self.assertEqual([*(self.root / "_prev").glob("*"), *self.root.glob(".pack_pptx_*")], [])
        self.assertEqual(out.read_bytes(), b"old deck")
        os.chflags(out, 0)
        quiet(PACK.pack_baked, self.images, out, self.spec)
        self.assertEqual([(kept.read_bytes(), kept.stat().st_mtime) for kept in (self.root / "_prev").glob("*")], [(b"old deck", 1_700_000_000)])

    def test_a_half_copied_old_deck_is_never_kept(self):
        out = self.root / "deck.pptx"
        out.write_bytes(b"old deck")

        def half(_source, target):
            Path(target).write_bytes(b"old")
            raise OSError(28, "No space left on device")
        with mock.patch.object(PACK.shutil, "copyfile", side_effect=half):
            self.assertIn("原本的 deck.pptx 沒有動", exit_message(self, PACK.pack_baked, self.images, out, self.spec))
        self.assertEqual(out.read_bytes(), b"old deck")
        self.assertEqual([*(self.root / "_prev").glob("*"), *self.root.glob(".pack_pptx_*")], [])

    # 2026-12-28: the old deck was moved away before the new one came, and a stop between the two left no deck at all
    def test_stopped_at_any_step_of_the_change_there_is_a_whole_deck(self):
        class Stop(BaseException):
            pass
        out, functions = self.root / "deck.pptx", {"save_presentation", "keep_previous", "check_output"}
        steps, stopped = 0, True
        while stopped:
            steps, seen, stopped = steps + 1, 0, False
            out.write_bytes(b"old deck")

            def trace(frame, event, _arg):
                nonlocal seen
                if frame.f_code.co_name not in functions or not frame.f_code.co_filename.endswith("pack_pptx.py"):
                    return None
                if event in ("line", "return"):
                    seen += 1
                    if seen == steps:
                        sys.settrace(None)
                        raise Stop
                return trace
            sys.settrace(trace)
            try:
                quiet(PACK.pack_baked, self.images, out, self.spec)
            except Stop:
                stopped = True
            finally:
                sys.settrace(None)
            self.assertTrue(out.read_bytes() == b"old deck" or len(self.slides_of(out)) == 3, steps)
            for kept in (self.root / "_prev").glob("*"):
                self.assertEqual(kept.read_bytes(), b"old deck")
                kept.unlink()
            self.assertEqual(list(self.root.glob(".pack_pptx_*")), [])
        self.assertGreater(steps, 25)

    # suggestion: save first, then clean; a cleanup failure only warns
    def test_temp_cleanup_failure_only_warns(self):
        with mock.patch.object(PACK.scratch, "remove", side_effect=OSError("drive busy")):
            _, text = quiet(PACK.pack_baked, self.images, self.root / "deck.pptx", self.spec)
        self.assertIn("沒清掉（drive busy）", text)
        self.assertNotIn("存好", text)
        self.assertEqual(len(self.slides_of(self.root / "deck.pptx")), 3)
        for leftover in self.root.glob(".pack_pptx_*"):  # the test's own leftover from the simulated failure
            for item in leftover.iterdir():
                item.unlink()
            leftover.rmdir()

    def test_cli_rejects_legacy_schema(self):
        legacy = self.root / "legacy.yaml"
        legacy.write_text("pages: []\nstyle: {}\n", encoding="utf-8")
        message = exit_message(self, PACK.main, ["--images-dir", str(self.images), "--mode", "plate", "--spec", str(legacy)])
        self.assertIn("schema_version", message)

    def test_unreadable_spec_stops_with_the_line(self):
        path = self.root / "broken.yaml"
        path.write_text("slides:\n  - output: a: b\n", encoding="utf-8")
        message = exit_message(self, PACK.main, ["--images-dir", str(self.images), "--mode", "plate", "--spec", str(path)])
        self.assertIn("規格讀不出來", message)
        self.assertIn("line 2, column 14", message)


@unittest.skipUnless(RENDER, "python-pptx not installed; run with python-tools-python")
class RenderTests(DeckCase):
    def test_unreadable_spec_is_a_fail_with_the_line(self):
        path = self.root / "broken.yaml"
        for text, wanted in (("slides:\n  - output: a: b\n", "line 2, column 14"), ("- a\n", "沒有 slides 清單"), ("slides:\n", "沒有 slides 清單")):
            path.write_text(text, encoding="utf-8")
            with mock.patch.object(RENDER, "installed_font_families", return_value=FAMILIES):
                code, out = quiet(RENDER.main, ["--pptx", str(self.plate_deck()), "--spec", str(path), "--out-dir", str(self.root / "render"), "--allow-missing-fonts"])
            self.assertEqual(code, 1)
            self.assertIn(wanted, out)
            self.assertNotIn("Traceback", out)

    def plate_deck(self):
        out = self.root / "plate.pptx"
        quiet(PACK.pack_plate, self.images, out, self.plate_spec(), families=FAMILIES, coverage=no_table)
        return out

    def run_mocked(self, pptx_path, embedded, table, families=FAMILIES):
        """render_check.main with LibreOffice and the font lookups replaced (no conversion is run)."""
        dummy = self.root / "converted.pdf"
        dummy.write_bytes(b"%PDF-1.4\n")
        pages = sorted(self.images.glob("page_*.png"))
        with mock.patch.object(RENDER, "to_pdf", return_value=dummy), \
                mock.patch.object(RENDER, "pdf_to_pngs", return_value=pages), \
                mock.patch.object(RENDER, "pdf_fonts", return_value=embedded), \
                mock.patch.object(RENDER, "postscript_names", return_value=table), \
                mock.patch.object(RENDER, "installed_font_families", return_value=families):
            return quiet(RENDER.main, ["--pptx", str(pptx_path), "--out-dir", str(self.root / "render")])

    def test_swapped_fonts(self):
        table = {"yuantitc": {"styuantitcregular", "styuantitcbold"}}
        self.assertEqual(RENDER.swapped_fonts(["Yuanti TC"], ["STYuanti-TC-Regular"], table), ([], []))
        self.assertEqual(RENDER.swapped_fonts(["Yuanti TC"], ["HiraginoSans-W7"], table), (["Yuanti TC"], []))
        self.assertEqual(RENDER.swapped_fonts(["Other"], [], table), ([], ["Other"]))

    def test_mocked_render_pass_fail_and_extra_font(self):
        deck = self.plate_deck()
        table = {"yuantitc": {"styuantitcregular"}}
        code, text = self.run_mocked(deck, ["STYuanti-TC-Regular"], table)
        self.assertEqual(code, 0, text)
        lines = text.splitlines()
        self.assertTrue(lines[0].startswith("report="), lines[0])  # second review #12
        self.assertTrue(lines[-1].startswith("PASS"), lines[-1])
        report = (self.root / "render" / "render_check.txt").read_text(encoding="utf-8").splitlines()
        self.assertTrue(report[-1].startswith("PASS"))
        code, text = self.run_mocked(deck, ["HiraginoSans-W7"], table)
        self.assertEqual(code, 1)
        self.assertIn("沒有用到 Yuanti TC", text)
        # review #6: part of the text came from another font
        code, text = self.run_mocked(deck, ["STYuanti-TC-Regular", "HiraginoSans-W7"], table)
        self.assertEqual(code, 0, text)
        self.assertIn("WARN：PDF 另外用到 PPTX 沒指定的字型 HiraginoSans-W7", text)

    # review #5 and #18
    def test_unverifiable_fonts_are_not_a_pass(self):
        deck = self.plate_deck()
        code, text = self.run_mocked(deck, ["STYuanti-TC-Regular"], {})
        self.assertEqual(code, 3, text)
        self.assertTrue(text.splitlines()[-1].startswith("UNVERIFIED"))
        self.assertNotIn("PASS", text)
        code, text = self.run_mocked(deck, None, {"yuantitc": {"styuantitcregular"}})
        self.assertEqual(code, 3, text)
        self.assertIn("exit=3", (self.root / "render" / "render_check.txt").read_text(encoding="utf-8"))

    # second review #5
    def test_allow_missing_fonts_is_never_a_pass(self):
        deck = self.plate_deck()
        table = {"yuantitc": {"styuantitcregular"}}
        with mock.patch.object(RENDER, "installed_font_families", return_value=[["Helvetica"]]):
            code, text = self.run_mocked_allow(deck, ["HiraMaruPro-W4"], table)
        self.assertEqual(code, 3, text)
        self.assertTrue(text.splitlines()[-1].startswith("UNVERIFIED"))
        self.assertIn("Yuanti TC 沒裝", text)
        code, text = self.run_mocked_allow(deck, ["HiraginoSans-W7"], table)  # installed but swapped
        self.assertEqual(code, 3, text)
        self.assertIn("WARN", text)
        code, text = self.run_mocked(deck, ["HiraginoSans-W7"], table)  # without the flag it fails
        self.assertEqual(code, 1, text)

    def run_mocked_allow(self, pptx_path, embedded, table):
        dummy = self.root / "converted.pdf"
        dummy.write_bytes(b"%PDF-1.4\n")
        pages = sorted(self.images.glob("page_*.png"))
        families = RENDER.installed_font_families() if isinstance(RENDER.installed_font_families, mock.Mock) else FAMILIES
        with mock.patch.object(RENDER, "to_pdf", return_value=dummy), \
                mock.patch.object(RENDER, "pdf_to_pngs", return_value=pages), \
                mock.patch.object(RENDER, "pdf_fonts", return_value=embedded), \
                mock.patch.object(RENDER, "postscript_names", return_value=table), \
                mock.patch.object(RENDER, "installed_font_families", return_value=families):
            return quiet(RENDER.main, ["--pptx", str(pptx_path), "--out-dir", str(self.root / "render"),
                                       "--allow-missing-fonts"])

    def test_font_files_are_read_without_fc_list(self):
        """The real fallback (no mock): reads the font files with fontTools and finds what fc-list finds."""
        try:
            import fontTools  # noqa: F401
        except ImportError:
            self.skipTest("fontTools not installed; the fallback then only reads family names with Pillow")
        listed = PACK._faces_from_fc_list() or []
        reference = [face for face in listed if "Yuanti TC" in face["families"] and face["ps"]]
        if not reference:
            self.skipTest("this computer has no Yuanti TC (圓體-繁) known to fc-list to compare against")
        faces = PACK._faces_from_files()
        found = {face["ps"] for face in faces if "Yuanti TC" in face["families"]}
        self.assertIn(reference[0]["ps"], found)
        self.assertTrue(any("圓體-繁" in face["families"] for face in faces))

    def test_postscript_names_fall_back_to_font_files(self):
        listed = [PACK._face(["Yuanti TC", "圓體-繁"], "STYuanti-TC-Regular", source="fc-list"),
                  PACK._face(["Nameless"], "", source="fc-list")]
        read = [PACK._face(["Yuanti TC", "圓體-繁"], "STYuanti-TC-Regular")]
        expected = {"yuantitc": {"styuantitcregular"}, "圓體-繁": {"styuantitcregular"}}
        with font_sources(fc=listed, files=[], tools=True):
            self.assertEqual(RENDER.postscript_names(), expected)
        with font_sources(fc=None, files=read, tools=True):
            self.assertEqual(RENDER.postscript_names(), expected)  # no fontconfig: the font files
        with font_sources(fc=None, files=read, tools=False):
            self.assertIsNone(RENDER.postscript_names())  # neither: nothing to check against

    # review 5 #1: fontconfig names the default style of a variable font by nameID 6
    def test_named_styles_from_files_are_merged_into_fc_list(self):
        listed = [PACK._face(["Open Sans"], "OpenSans-Regular", source="fc-list"),
                  PACK._face(["Open Sans"], "OpenSansRoman-Bold", source="fc-list")]
        read = [PACK._face(["Open Sans"], "OpenSans-Regular"),
                PACK._face(["Open Sans"], "OpenSansRoman-Regular", instance=True),
                PACK._face(["Open Sans"], "OpenSansRoman-Bold", instance=True)]
        with font_sources(fc=listed, files=read, tools=True):
            table = RENDER.postscript_names()
        self.assertEqual(table["opensans"], {"opensansregular", "opensansromanregular", "opensansromanbold"})
        self.assertEqual(RENDER.swapped_fonts(["Open Sans"], ["OpenSansRoman-Regular"], table), ([], []))
        with font_sources(fc=listed, files=read, tools=False):
            self.assertNotIn("opensansromanregular", RENDER.postscript_names()["opensans"])

    def test_variable_font_named_styles_are_read_from_the_file(self):
        """No mock: every PostScript name fc-list lists for a real variable font comes out of the file reader too."""
        if not RENDER.fonttools_available():
            self.skipTest("fontTools not installed")
        listed = PACK._faces_from_fc_list()
        if listed is None:
            self.skipTest("no fc-list on this computer to compare the file reader against")
        from fontTools.ttLib import TTFont

        def variable(path):
            try:
                font = TTFont(path, lazy=True, fontNumber=0)
                found = "fvar" in font
                font.close()
                return found
            except Exception:
                return False
        files = sorted({face["file"] for face in listed if face["index"] == 0 and face["file"].lower().endswith((".ttf", ".otf"))})
        preferred = [f for f in files if "OpenSans" in f] + files
        target = next((f for f in preferred if variable(f)), None)
        if target is None:
            self.skipTest("no variable font installed on this computer")
        norm = lambda name: re.sub(r"[^0-9a-z]", "", name.casefold())  # noqa: E731
        expected = {norm(face["ps"]) for face in listed if face["file"] == target and face["ps"]}
        read = {norm(face["ps"]) for face in PACK._faces_with_fonttools(Path(target)) if face["ps"]}
        self.assertGreater(len(expected), 1, target)
        self.assertLessEqual(expected, read, target)

    def test_open_sans_named_style_without_fontconfig(self):
        """No mock of the font files: only fontconfig is hidden; the reviewer's Open Sans PDF name must be known."""
        if not RENDER.fonttools_available():
            self.skipTest("fontTools not installed")
        if not any("Open Sans" in face["families"] for face in (PACK._faces_from_fc_list() or [])):
            self.skipTest("Open Sans (variable) is not installed on this computer")
        with font_sources(fc=None, tools=True):  # only fontconfig is hidden; the files are read for real
            table = RENDER.postscript_names()
        self.assertIn("opensansromanbold", table["opensans"])
        swapped, unknown = RENDER.swapped_fonts(["Open Sans"], ["OpenSansRoman-Bold"], table)
        self.assertEqual((swapped, unknown), ([], []))
        self.assertEqual(RENDER.extra_fonts(["Open Sans"], ["OpenSansRoman-Bold"], table), [])

    # final review #1: neither fontconfig nor fontTools
    def test_no_font_table_is_unverified_not_fail(self):
        deck = self.plate_deck()
        dummy = self.root / "converted.pdf"
        dummy.write_bytes(b"%PDF-1.4\n")
        pages = sorted(self.images.glob("page_*.png"))
        with mock.patch.object(RENDER, "to_pdf", return_value=dummy), \
                mock.patch.object(RENDER, "pdf_to_pngs", return_value=pages), \
                mock.patch.object(RENDER, "pdf_fonts", return_value=["STYuanti-TC-Regular"]), \
                mock.patch.object(RENDER, "installed_font_families", return_value=FAMILIES), \
                font_sources(fc=None, files=[PACK._face(["Yuanti TC"])], tools=False):
            code, text = quiet(RENDER.main, ["--pptx", str(deck), "--out-dir", str(self.root / "render")])
        self.assertEqual(code, 3, text)
        self.assertIn("這台沒有 fontconfig 也沒有 fontTools，轉檔字型無法核對；補裝 fontconfig 或 fontTools 後重跑",
                      text.splitlines()[-1])
        self.assertNotIn("FAIL", text)

    def test_font_missing_from_the_files_is_unverified(self):
        deck = self.plate_deck()
        dummy = self.root / "converted.pdf"
        dummy.write_bytes(b"%PDF-1.4\n")
        pages = sorted(self.images.glob("page_*.png"))
        with mock.patch.object(RENDER, "to_pdf", return_value=dummy), \
                mock.patch.object(RENDER, "pdf_to_pngs", return_value=pages), \
                mock.patch.object(RENDER, "pdf_fonts", return_value=["STYuanti-TC-Regular"]), \
                mock.patch.object(RENDER, "installed_font_families", return_value=FAMILIES), \
                font_sources(fc=None, files=[PACK._face(["Other"], "Other-Regular")], tools=True):
            code, text = quiet(RENDER.main, ["--pptx", str(deck), "--out-dir", str(self.root / "render")])
        self.assertEqual(code, 3, text)
        # review 5 #5: the message names the source that was actually searched
        self.assertIn("字型檔裡查不到 Yuanti TC 的 PostScript 名稱", text.splitlines()[-1])
        self.assertNotIn("fc-list", text.splitlines()[-1])

    # final review #3
    def test_previous_render_that_cannot_move_is_a_fail_record(self):
        out_dir = self.root / "render"
        out_dir.mkdir()
        (out_dir / "_prev").write_text("a file, not a folder", encoding="utf-8")
        (out_dir / "render_check.txt").write_text("pptx=old\nexit=0\nPASS\n", encoding="utf-8")
        code, text = quiet(RENDER.main, ["--pptx", str(self.root / "missing.pptx"), "--out-dir", str(out_dir)])
        self.assertEqual(code, 1)
        self.assertTrue(text.splitlines()[0].startswith("report="))
        report = (out_dir / "render_check.txt").read_text(encoding="utf-8").splitlines()
        self.assertIn("exit=1", report)
        self.assertTrue(report[-1].startswith("FAIL"))

    def test_pack_reads_font_files_without_fc_list(self):
        faces = (PACK._face(["Yuanti TC", "圓體-繁"], "STYuanti-TC-Regular"),)
        with font_sources(fc=None, files=list(faces)):
            self.assertEqual(PACK.font_faces(), faces)

    # review 5 #2, #4, #6, #8: small fonts built here, independent of the fonts on this computer
    def build_font(self, path, names, instances=None, ps_names=None, mac_family=None, drop_ps=False):
        from fontTools.fontBuilder import FontBuilder
        from fontTools.pens.ttGlyphPen import TTGlyphPen

        pen = TTGlyphPen(None)
        pen.moveTo((0, 0)); pen.lineTo((0, 500)); pen.lineTo((500, 500)); pen.closePath()  # noqa: E702
        builder = FontBuilder(1000, isTTF=True)
        builder.setupGlyphOrder([".notdef", "A"])
        builder.setupCharacterMap({0x41: "A"})
        builder.setupGlyf({".notdef": pen.glyph(), "A": pen.glyph()})
        builder.setupHorizontalMetrics({".notdef": (500, 0), "A": (500, 0)})
        builder.setupHorizontalHeader(ascent=800, descent=-200)
        builder.setupNameTable(names, mac=False)
        builder.setupOS2()
        builder.setupPost()
        if instances:
            styles = []
            for number, (style, weight) in enumerate(instances):
                entry = {"location": {"wght": weight}, "stylename": style}
                if ps_names and ps_names[number]:
                    entry["postscriptfontname"] = ps_names[number]
                styles.append(entry)
            builder.setupFvar([("wght", 100, 400, 900, "Weight")], styles)
        for text, encoding, language in mac_family or ():
            builder.font["name"].setName(text, 1, 1, encoding, language)
        if drop_ps:
            builder.font["name"].removeNames(nameID=6)
        builder.font.save(path)
        return path

    def synthetic(self):
        try:
            import fontTools.fontBuilder  # noqa: F401
        except ImportError:
            self.skipTest("fontTools not installed")
        folder = self.root / "fonts"
        folder.mkdir(exist_ok=True)
        return folder

    def ps_of(self, path):
        return [face["ps"] for face in PACK._faces_with_fonttools(path)]

    def test_named_styles_of_synthetic_variable_fonts(self):
        folder = self.synthetic()
        own = self.build_font(folder / "own.ttf", {"familyName": "Synth Own", "styleName": "Regular",
                                                    "psName": "SynthOwn-Regular"},
                              [("Light", 300), ("Bold", 700)], ["SynthOwnPS-Light", "SynthOwnPS-Bold"])
        self.assertEqual(self.ps_of(own), ["SynthOwn-Regular", "SynthOwnPS-Light", "SynthOwnPS-Bold"])
        prefixed = self.build_font(folder / "prefix.ttf", {"familyName": "Synth Prefix", "styleName": "Regular",
                                                            "psName": "SynthPrefix-Regular"},
                                   [("Semi Bold", 600)])
        from fontTools.ttLib import TTFont
        font = TTFont(prefixed)
        font["name"].setName("SynthPrefixRoman", 25, 3, 1, 0x409)
        font.save(prefixed)
        self.assertEqual(self.ps_of(prefixed), ["SynthPrefix-Regular", "SynthPrefixRoman-SemiBold"])
        family = self.build_font(folder / "family.ttf", {"familyName": "Synth Var Sans", "styleName": "Regular",
                                                          "psName": "SynthVarSans-Regular"},
                                 [("Light", 300), ("Regular", 400)])
        self.assertEqual(self.ps_of(family), ["SynthVarSans-Regular", "SynthVarSans-Light", "SynthVarSans-Regular"])
        faces = PACK._faces_with_fonttools(family)
        self.assertEqual([face["instance"] for face in faces], [False, True, True])

    def test_variable_font_second_in_a_collection(self):
        folder = self.synthetic()
        from fontTools.ttLib import TTCollection, TTFont
        static = self.build_font(folder / "s.ttf", {"familyName": "Synth Static", "styleName": "Regular",
                                                     "psName": "SynthStatic-Regular"})
        variable = self.build_font(folder / "v.ttf", {"familyName": "Synth Coll", "styleName": "Regular",
                                                       "psName": "SynthColl-Regular"}, [("Black", 900)])
        collection = TTCollection()
        collection.fonts = [TTFont(static), TTFont(variable)]
        collection.save(folder / "both.ttc")
        faces = PACK._faces_with_fonttools(folder / "both.ttc")
        self.assertEqual([(face["ps"], face["index"]) for face in faces],
                         [("SynthStatic-Regular", 0), ("SynthColl-Regular", 1), ("SynthColl-Black", 1)])

    def test_broken_fvar_keeps_the_font(self):
        folder = self.synthetic()
        from fontTools.ttLib import TTFont
        from fontTools.ttLib.tables.DefaultTable import DefaultTable
        path = self.build_font(folder / "broken.ttf", {"familyName": "Synth Broken", "styleName": "Regular",
                                                        "psName": "SynthBroken-Regular"}, [("Bold", 700)])
        font = TTFont(path)
        table = DefaultTable("fvar")
        table.data = font.getTableData("fvar")[:18]
        font["fvar"] = table
        font.save(path)
        faces = PACK._faces_with_fonttools(path)
        self.assertEqual([(face["families"], face["ps"]) for face in faces], [(["Synth Broken"], "SynthBroken-Regular")])

    def test_missing_postscript_name_and_mac_only_names(self):
        folder = self.synthetic()
        path = self.build_font(folder / "nops.ttf", {"familyName": "Synth No PS", "styleName": "Regular"}, drop_ps=True)
        self.assertEqual(self.ps_of(path), ["SynthNoPS-Regular"])  # fontconfig's rule
        # like fontconfig: Windows and Mac Roman names count, other Mac encodings (Big5 here) do not
        path = self.build_font(folder / "mac.ttf", {"familyName": "Synth Win", "styleName": "Regular",
                                                     "psName": "SynthWin-Regular"},
                               mac_family=[("Synth Mac Roman", 0, 0), ("蘋果測試黑", 2, 19)])
        from fontTools.ttLib import TTFont
        records = TTFont(path)["name"].names
        self.assertTrue(any(r.platformID == 1 and r.platEncID == 2 and r.toUnicode() == "蘋果測試黑" for r in records))
        self.assertEqual(PACK._faces_with_fonttools(path)[0]["families"], ["Synth Win", "Synth Mac Roman"])

    def test_near_font_name_fails_before_converting(self):
        from pptx import Presentation
        from pptx.util import Inches
        prs = Presentation()
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        run = slide.shapes.add_textbox(0, 0, Inches(4), Inches(1)).text_frame.paragraphs[0].add_run()
        run.text = "標題"
        PACK.set_run_font(run, "Yuanti")  # an installed family is called "Yuanti TC", never just "Yuanti"
        pptx_path = self.root / "near.pptx"
        prs.save(pptx_path)
        out_dir = self.root / "render"
        code, text = quiet(RENDER.main, ["--pptx", str(pptx_path), "--out-dir", str(out_dir)])
        self.assertEqual(code, 1)
        self.assertIn("missing=Yuanti", text)
        report = (out_dir / "render_check.txt").read_text(encoding="utf-8")
        self.assertIn("exit=1", report)
        self.assertIn("missing=Yuanti", report)

    # review #10
    def test_crash_rewrites_report_and_keeps_previous_render(self):
        out_dir = self.root / "render"
        out_dir.mkdir()
        (out_dir / "render_check.txt").write_text("pptx=old\nexit=0\nPASS\n", encoding="utf-8")
        (out_dir / "montage.png").write_bytes(b"old montage")
        broken = self.root / "broken.pptx"
        broken.write_text("not a zip", encoding="utf-8")
        code, text = quiet(RENDER.main, ["--pptx", str(broken), "--out-dir", str(out_dir)])
        self.assertEqual(code, 1)
        report = (out_dir / "render_check.txt").read_text(encoding="utf-8")
        self.assertIn("exit=1", report)
        self.assertIn("BadZipFile", report)
        kept = list((out_dir / "_prev").glob("*/montage.png"))
        self.assertEqual(len(kept), 1)
        self.assertEqual(kept[0].read_bytes(), b"old montage")
        self.assertFalse((out_dir / "montage.png").exists())

    def test_montage_and_blank_detection(self):
        pages = sorted(self.images.glob("page_*.png"))
        sheet = RENDER.montage(pages, self.root / "montage.png")
        self.assertTrue(sheet.is_file())
        blank = self.root / "blank.png"
        Image.new("RGB", (100, 60), "white").save(blank)
        self.assertTrue(RENDER.is_blank(blank))
        self.assertFalse(RENDER.is_blank(pages[0]))

    @unittest.skipUnless(os.environ.get("RUN_RENDER_TEST") == "1", "set RUN_RENDER_TEST=1 to run LibreOffice")
    def test_full_render(self):
        out = self.root / "deck.pptx"
        quiet(PACK.pack_baked, self.images, out, self.spec)
        code, text = quiet(RENDER.main, ["--pptx", str(out), "--out-dir", str(self.root / "render"),
                                         "--spec", str(self.write_spec())])
        self.assertEqual(code, 0, text)
        self.assertTrue((self.root / "render" / "montage.png").is_file())

    @unittest.skipUnless(os.environ.get("RUN_RENDER_TEST") == "1", "set RUN_RENDER_TEST=1 to run LibreOffice")
    def test_full_render_of_variable_fonts_without_fontconfig(self):
        """LibreOffice converts for real; only fontconfig is hidden, so the font files are read with fontTools."""
        listed = PACK._faces_from_fc_list() or []
        if not RENDER.fonttools_available():
            self.skipTest("fontTools not installed")
        if not any("Open Sans" in face["families"] for face in listed):
            self.skipTest("Open Sans (variable) is not installed on this computer")
        spec = self.plate_spec()
        spec["design_system"]["typography"]["title_font"] = "Open Sans"
        for slide in spec["slides"]:
            slide["overlay_blocks"][0]["text"] = "Three Layers"
            slide["overlay_blocks"][1]["text"] = "One idea"
        out = self.root / "variable.pptx"
        quiet(PACK.pack_plate, self.images, out, spec)
        with font_sources(fc=None, tools=True):  # pack_pptx and render_check both lose fontconfig
            code, text = quiet(RENDER.main, ["--pptx", str(out), "--out-dir", str(self.root / "render")])
        self.assertEqual(code, 0, text)
        self.assertNotIn("WARN", text)
        self.assertIn("OpenSansRoman-Bold", text)

    @unittest.skipUnless(os.environ.get("RUN_RENDER_TEST") == "1", "set RUN_RENDER_TEST=1 to run LibreOffice")
    def test_full_render_of_variable_default_style_with_fontconfig(self):
        """Review 5 #1: with fontconfig, the regular (default) style of a variable font used to FAIL."""
        listed = PACK._faces_from_fc_list() or []
        if listed == []:
            self.skipTest("no fc-list on this computer")
        if not RENDER.fonttools_available():
            self.skipTest("fontTools not installed")
        checked = 0
        for family in ("Open Sans", "STIX Two Text"):
            if not any(family in face["families"] for face in listed):
                continue
            spec = self.plate_spec()
            spec["design_system"]["typography"]["body_font"] = family
            spec["design_system"]["typography"]["title_font"] = family
            for slide in spec["slides"]:
                slide["overlay_blocks"][0].update(text="Three Layers", bold=False)
                slide["overlay_blocks"][1]["text"] = "One idea"
            out = self.root / f"{family}.pptx"
            quiet(PACK.pack_plate, self.images, out, spec)
            code, text = quiet(RENDER.main, ["--pptx", str(out), "--out-dir", str(self.root / f"render-{family}")])
            self.assertEqual(code, 0, text)
            self.assertNotIn("WARN", text)
            checked += "Roman-Regular" in text   # the case above; macOS 27.3.1's STIX Two Text is embedded as plain STIXTwoText
        if not checked:
            self.skipTest("no installed variable font is embedded under the name of its regular style")

    @unittest.skipUnless(os.environ.get("RUN_RENDER_TEST") == "1", "set RUN_RENDER_TEST=1 to run LibreOffice")
    def test_full_plate_render_checks_embedded_fonts(self):
        out = self.root / "plate.pptx"
        quiet(PACK.pack_plate, self.images, out, self.plate_spec())
        code, text = quiet(RENDER.main, ["--pptx", str(out), "--out-dir", str(self.root / "render")])
        self.assertEqual(code, 0, text)  # UNVERIFIED would be 3
        fonts_line = next(line for line in text.splitlines() if line.startswith("pdf_fonts="))
        embedded = [name.strip() for name in fonts_line.split("=", 1)[1].split(",") if name.strip()]
        table = RENDER.postscript_names()
        allowed = set()
        for family in RENDER.fonts_used(out):
            allowed |= table.get("".join(family.casefold().split()), set())
        self.assertTrue(embedded)
        for name in embedded:  # every embedded font belongs to a family the PPTX names
            self.assertIn(re.sub(r"[^0-9a-z]", "", name.casefold()), allowed, name)
        self.assertNotIn("UNVERIFIED", text)
        self.assertIn("exit=0", (self.root / "render" / "render_check.txt").read_text(encoding="utf-8"))



@unittest.skipIf(RENDER is None, "python-pptx is not installed")
class LibreOfficeProfileTests(unittest.TestCase):
    """12-21 acceptance: a running LibreOffice holds the normal profile, so convert with an own profile whose user/fonts
    links to the normal font folder (headless LibreOffice reads no other user fonts). Review: keep that profile at a
    fixed path, because fontconfig keys its cache by folder path and a new path per run left ~8 MB behind each time."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.fonts = self.root / "fonts"
        self.fonts.mkdir()
        self.work = self.root / "work"
        self.work.mkdir()
        self.home = self.root / "data" / "render-check"
        self.original_profile_home = RENDER.profile_home
        patcher = mock.patch.object(RENDER, "profile_home", return_value=self.home)
        patcher.start()
        self.addCleanup(patcher.stop)

    def tearDown(self):
        self.tmp.cleanup()

    def convert(self, fonts, returncode=0):
        seen = {}

        def fake_run(argv, **_kwargs):
            seen["argv"] = list(argv)
            if returncode == 0:
                (self.work / "deck.pdf").write_bytes(b"%PDF-1.4\n")
            return subprocess.CompletedProcess(argv, returncode, "", "locked")

        with mock.patch.object(RENDER, "find_soffice", return_value="soffice"), \
                mock.patch.object(RENDER, "libreoffice_font_folder", return_value=fonts), \
                mock.patch.object(RENDER.scratch, "run", side_effect=fake_run):
            try:
                return RENDER.to_pdf(self.root / "deck.pptx", self.work), seen["argv"]
            except RuntimeError as error:
                return error, seen["argv"]

    def profile_of(self, argv):
        import urllib.parse
        import urllib.request

        option = [item for item in argv if item.startswith("-env:UserInstallation=")]
        self.assertEqual(len(option), 1, argv)
        self.assertEqual(argv.index(option[0]), 1, argv)
        return Path(urllib.request.url2pathname(urllib.parse.urlparse(option[0].split("=", 1)[1]).path))

    def test_shared_profile_at_a_fixed_path_links_the_font_folder(self):
        pdf, argv = self.convert(self.fonts)
        self.assertEqual(pdf, self.work / "deck.pdf")
        profile = self.profile_of(argv)
        self.assertEqual(profile, (self.home / "lo-profile").resolve())
        link = profile / "user" / "fonts"
        self.assertTrue(link.is_symlink())
        self.assertEqual(link.resolve(), self.fonts.resolve())
        _, again = self.convert(self.fonts)
        self.assertEqual(self.profile_of(again), profile)  # same path every run, so fontconfig reuses its cache

    def test_a_run_that_finds_the_profile_busy_uses_a_one_off_profile(self):
        import fcntl

        self.home.mkdir(parents=True)
        with open(self.home / "lock", "w") as holder:
            fcntl.flock(holder, fcntl.LOCK_EX | fcntl.LOCK_NB)
            _, argv = self.convert(self.fonts)
        profile = self.profile_of(argv)
        self.assertEqual(profile.parent, self.work.resolve())
        self.assertEqual((profile / "user" / "fonts").resolve(), self.fonts.resolve())

    def test_an_unwritable_data_folder_uses_a_one_off_profile(self):
        self.home.parent.mkdir(parents=True)
        self.home.write_text("a file where the folder should be", encoding="utf-8")
        _, argv = self.convert(self.fonts)
        self.assertEqual(self.profile_of(argv).parent, self.work.resolve())

    def test_moved_font_folder_is_relinked_and_stale_lock_removed(self):
        self.convert(self.fonts)
        moved = self.root / "fonts2"
        moved.mkdir()
        lock = self.home / "lo-profile" / ".lock"
        lock.write_text("killed run", encoding="utf-8")
        _, argv = self.convert(moved)
        self.assertEqual((self.profile_of(argv) / "user" / "fonts").resolve(), moved.resolve())
        self.assertFalse(lock.exists())

    def test_without_a_font_folder_the_profile_is_still_separate(self):
        _, argv = self.convert(None)
        profile = self.profile_of(argv)
        self.assertTrue((profile / "user").is_dir())
        self.assertFalse((profile / "user" / "fonts").exists())

    def test_without_the_right_to_link_the_normal_profile_is_kept(self):
        with mock.patch.object(RENDER.os, "symlink", side_effect=OSError("no rights")):
            error, argv = self.convert(self.fonts, returncode=1)
        self.assertFalse(any(item.startswith("-env:") for item in argv), argv)
        self.assertIn("平常的設定檔", str(error))

    def test_a_failed_conversion_with_the_shared_profile_says_how_to_reset_it(self):
        error, argv = self.convert(self.fonts, returncode=1)
        self.assertIsInstance(error, RuntimeError)
        self.assertNotIn("視窗", str(error))
        self.assertIn(str(self.home / "lo-profile"), str(error))

    def test_lock_is_released_after_the_run(self):
        import fcntl

        self.convert(self.fonts)
        with open(self.home / "lock", "w") as other:
            fcntl.flock(other, fcntl.LOCK_EX | fcntl.LOCK_NB)  # raises if the run kept it

    def test_font_folder_candidates(self):
        home = self.root / "home"
        mac = home / "Library" / "Application Support" / "LibreOffice" / "4" / "user" / "fonts"
        with mock.patch.object(RENDER.Path, "home", return_value=home), mock.patch.dict(os.environ, {"APPDATA": ""}):
            self.assertIsNone(RENDER.libreoffice_font_folder())
            mac.mkdir(parents=True)
            self.assertEqual(RENDER.libreoffice_font_folder(), mac)

    def test_profile_home_follows_agent_data_home(self):
        with mock.patch.dict(os.environ, {"AGENT_DATA_HOME": str(self.root / "agent")}):
            self.assertEqual(self.original_profile_home(), self.root / "agent" / "render-check")
        with mock.patch.dict(os.environ), mock.patch.object(RENDER.Path, "home", return_value=self.root / "home"):
            os.environ.pop("AGENT_DATA_HOME", None)
            self.assertEqual(self.original_profile_home(),
                             self.root / "home" / ".local" / "share" / "agent-tools" / "render-check")


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_SOIL_IMAGE_DECK_TESTS_TEST_SCRIPTS_PY_77D9A7B274

# soil-image-deck/tests/test_spacing_core.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/tests/test_spacing_core.py")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/tests/test_spacing_core.py" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_TESTS_TEST_SPACING_CORE_PY_CD0A062751'
#!/usr/bin/env python3
"""中英空白共用核心：和其他技能同一張案例表、同一段核心（用雜湊核對）、長而沒有空白的輸入不會卡住。

這個檔由同一份樣板產生，每個帶 spacing-core 的技能各有一份；案例表或核心要改時，每一份一起改。
"""
import hashlib
import importlib.util
import json
import sys
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "image_deck_checks.py"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SCRIPT.parent))
_spec = importlib.util.spec_from_file_location("spacing_core_under_test_image_deck", SCRIPT)
mod = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = mod
_spec.loader.exec_module(mod)

TEXT_CORE_SHA256 = "1b5c10573b10f9582c5a576b1ea31532f7fccfc85e58bdafefb91d4e1ac786a3"
HTML_CORE_SHA256 = "95d35d83d0ab067674bfcb09ef1e1f8f10c85c4505a212fd6e8e4c2c4fcd019b"
HAS_HTML = False
# [輸入, 該列出的片段, 補好空白的結果]
TEXT_CASES = json.loads(r'''[
[
"我們用AI做圖",
[
"我們用AI做圖"
],
"我們用 AI 做圖"
],
[
"Claude很好用",
[
"Claude很好用"
],
"Claude 很好用"
],
[
"第3章",
[
"第3章"
],
"第 3 章"
],
[
"共3堂課",
[
"共3堂課"
],
"共 3 堂課"
],
[
"我們用 AI 做圖，第 3 章",
[],
"我們用 AI 做圖，第 3 章"
],
[
"用3D列印",
[
"用3D列印"
],
"用 3D 列印"
],
[
"買A4紙",
[
"買A4紙"
],
"買 A4 紙"
],
[
"看1080p影片",
[
"看1080p影片"
],
"看 1080p 影片"
],
[
"これはAIです",
[],
"これはAIです"
],
[
"報名到3/31止，1/15開課，24/7客服",
[
"報名到3/31止",
"1/15開課",
"24/7客服"
],
"報名到 3/31 止，1/15 開課，24/7 客服"
],
[
"有3/4的人用AI/ML工具",
[
"有3/4的人用AI",
"/ML工具"
],
"有 3/4 的人用 AI/ML 工具"
],
[
"2027/1/2開課",
[
"27/1/2開課"
],
"2027/1/2 開課"
],
[
"下午3:30開始",
[
"下午3",
"30開始"
],
"下午 3:30 開始"
],
[
"時速60km/h的車",
[
"時速60km/h的"
],
"時速 60km/h 的車"
],
[
"#AI工具用AI做圖第3章都沒空白",
[],
"#AI工具用AI做圖第3章都沒空白"
],
[
"#AI工具 很好用",
[],
"#AI工具 很好用"
],
[
"排名#1的AI工具用AI做圖",
[
"排名#1的AI工具用AI做"
],
"排名#1 的 AI 工具用 AI 做圖"
],
[
"追蹤@arry老師用AI",
[
"老師用AI"
],
"追蹤@arry老師用 AI"
],
[
"原價$3000的AI課，早鳥$2000起",
[
"價$3000的AI課",
"鳥$2000起"
],
"原價$3000 的 AI 課，早鳥$2000 起"
],
[
"$x^2+1$是算式",
[],
"$x^2+1$是算式"
],
[
"用\\(x_1\\)算",
[],
"用\\(x_1\\)算"
],
[
"請到example.com報名",
[],
"請到example.com報名"
],
[
"請到www.example.com報名",
[],
"請到www.example.com報名"
],
[
"到https://example.com/a?b=1報名",
[],
"到https://example.com/a?b=1報名"
],
[
"寄到amy@example.com就好",
[],
"寄到amy@example.com就好"
],
[
"放在scripts/run.py裡面",
[],
"放在scripts/run.py裡面"
],
[
"放在drive/quotes/底下",
[],
"放在drive/quotes/底下"
],
[
"放在~/Documents/a.txt裡",
[],
"放在~/Documents/a.txt裡"
],
[
"在knowledge/REPOS裡",
[
"在knowledge",
"/REPOS裡"
],
"在 knowledge/REPOS 裡"
],
[
"看report.md裡",
[],
"看report.md裡"
],
[
"看報告v2.md裡",
[],
"看報告v2.md裡"
],
[
"放在第3章.md裡",
[],
"放在第3章.md裡"
],
[
"在.env裡",
[],
"在.env裡"
],
[
"用Node.js寫",
[],
"用Node.js寫"
],
[
"他說「用AI做圖」很快",
[],
"他說「用AI做圖」很快"
],
[
"他說『用AI做圖』很快",
[],
"他說『用AI做圖』很快"
],
[
"他說\"用AI做圖\"很快",
[
"他說\"用AI做圖\"很快"
],
"他說\"用 AI 做圖\"很快"
],
[
"他說“用AI做圖”很快",
[
"他說“用AI做圖”很快"
],
"他說“用 AI 做圖”很快"
],
[
"用**Zoom**上課",
[
"用**Zoom**上"
],
"用 **Zoom** 上課"
],
[
"先用**GTD**整理",
[
"先用**GTD**整"
],
"先用 **GTD** 整理"
],
[
"`用AI`做圖",
[],
"`用AI`做圖"
],
[
"{{name}}好，{title}好",
[],
"{{name}}好，{title}好"
],
[
"〔？用AI〕聽不清",
[],
"〔？用AI〕聽不清"
],
[
"<!-- 用AI -->好",
[],
"<!-- 用AI -->好"
],
[
"> 對方說用AI做圖\n我回用AI做圖",
[
"我回用AI做圖"
],
"> 對方說用AI做圖\n我回用 AI 做圖"
],
[
"```\n用AI\n```\n外面用AI",
[
"外面用AI"
],
"```\n用AI\n```\n外面用 AI"
],
[
"費用是１，２００元",
[
"費用是１",
"２００元"
],
"費用是 １，２００ 元"
],
[
"我們用ＡＩ做圖",
[
"我們用ＡＩ做圖"
],
"我們用 ＡＩ 做圖"
],
[
"第３章",
[
"第３章"
],
"第 ３ 章"
],
[
"我們用\nAI做圖",
[
"AI做圖"
],
"我們用\nAI 做圖"
],
[
"第一行\n第二行用AI",
[
"第二行用AI"
],
"第一行\n第二行用 AI"
],
[
"<https://example.com/第3章>",
[],
"<https://example.com/第3章>"
],
[
"看 https://example.com/第3章 的說明",
[],
"看 https://example.com/第3章 的說明"
],
[
"(https://example.com/a)用AI",
[
"用AI"
],
"(https://example.com/a)用 AI"
],
[
"https://zh.example.org/wiki/AI_(第3版)",
[],
"https://zh.example.org/wiki/AI_(第3版)"
],
[
"www.example.com/第3章",
[],
"www.example.com/第3章"
],
[
"example.com/第3章",
[],
"example.com/第3章"
],
[
"![圖](../素材/第3週/)",
[],
"![圖](../素材/第3週/)"
],
[
"[說明](第3章/筆記.md)",
[],
"[說明](第3章/筆記.md)"
],
[
"[[第3章筆記]]",
[],
"[[第3章筆記]]"
],
[
"[[筆記#第3節|看這裡]]",
[],
"[[筆記#第3節|看這裡]]"
],
[
"#第3週",
[],
"#第3週"
],
[
"#AI工具 很好用，用AI做圖",
[
"用AI做圖"
],
"#AI工具 很好用，用 AI 做圖"
],
[
"加上#AI標籤",
[],
"加上#AI標籤"
],
[
"看#第3週的筆記 ，用AI",
[
"用AI"
],
"看#第3週的筆記 ，用 AI"
],
[
"請 @王小明3號 看",
[],
"請 @王小明3號 看"
],
[
"C#很好用，寄 a@b.com用AI",
[
"用AI"
],
"C#很好用，寄 a@b.com用 AI"
],
[
"色碼#4AB897很亮，#E27F2E也亮",
[],
"色碼#4AB897很亮，#E27F2E也亮"
],
[
"排名#123的工具",
[
"排名#123的工具"
],
"排名#123 的工具"
],
[
"~/Documents/第3章/a.txt",
[],
"~/Documents/第3章/a.txt"
],
[
"請看 ./第3章/筆記 這份",
[],
"請看 ./第3章/筆記 這份"
],
[
"../素材/第3週/",
[],
"../素材/第3週/"
],
[
"看 /素材/第3週/ 裡",
[],
"看 /素材/第3週/ 裡"
],
[
"scripts/第3章/run.py裡",
[],
"scripts/第3章/run.py裡"
],
[
"docs/第3章.md裡面",
[],
"docs/第3章.md裡面"
],
[
"放在drive/quotes/底下用AI",
[
"底下用AI"
],
"放在drive/quotes/底下用 AI"
],
[
"在/usr/local/第3章/裡用AI",
[
"裡用AI"
],
"在/usr/local/第3章/裡用 AI"
],
[
"看<span title=\"第3章\">這裡</span>用AI",
[
"用AI"
],
"看<span title=\"第3章\">這裡</span>用 AI"
],
[
"A / B測試",
[
"B測試"
],
"A / B 測試"
],
[
"和/或3天",
[
"和/或3天"
],
"和/或 3 天"
],
[
"1.AI工具很好用",
[
"1.AI工具很好用"
],
"1.AI 工具很好用"
],
[
"2.GPT很強",
[
"2.GPT很強"
],
"2.GPT 很強"
],
[
"Mr.Wang說好",
[
"r.Wang說好"
],
"Mr.Wang 說好"
],
[
"用pull/push模式",
[
"用pull/push模"
],
"用 pull/push 模式"
],
[
"用input/output裝置",
[
"用input/output裝"
],
"用 input/output 裝置"
],
[
"排名#1的工具",
[
"排名#1的工具"
],
"排名#1 的工具"
],
[
"用[Claude](https://claude.ai)做圖",
[
"用[Claude"
],
"用 [Claude](https://claude.ai) 做圖"
],
[
"用**[Claude](https://claude.ai)**做圖",
[
"用**[Claude"
],
"用 **[Claude](https://claude.ai)** 做圖"
],
[
"參考[1]的做法",
[],
"參考[1]的做法"
],
[
"我們公司用AI寫.NET程式",
[
"我們公司用AI寫.NET程"
],
"我們公司用 AI 寫.NET 程式"
],
[
"vs.AI的差別",
[
"vs.AI的差別"
],
"vs.AI 的差別"
],
[
"讀README.MD裡",
[],
"讀README.MD裡"
],
[
"第一段用AI\n```\n第二段用AI做圖",
[
"第一段用AI",
"第二段用AI做圖"
],
"第一段用 AI\n```\n第二段用 AI 做圖"
],
[
"```\n用AI\n```\n中間用AI\n```\n後面用AI",
[
"中間用AI",
"後面用AI"
],
"```\n用AI\n```\n中間用 AI\n```\n後面用 AI"
],
[
"開啟 圖3.png 看",
[],
"開啟 圖3.png 看"
],
[
"附件2.pdf請查收",
[],
"附件2.pdf請查收"
],
[
"會議3.m4a",
[],
"會議3.m4a"
],
[
"錄音001.wav",
[],
"錄音001.wav"
],
[
"報告2027.pdf",
[],
"報告2027.pdf"
],
[
"表1.csv",
[],
"表1.csv"
],
[
"照片3.JPG在這",
[],
"照片3.JPG在這"
],
[
"放在 素材/第3週/圖1.png 這裡",
[],
"放在 素材/第3週/圖1.png 這裡"
],
[
"素材/第3週/img/圖1.png",
[],
"素材/第3週/img/圖1.png"
],
[
"第3章/",
[],
"第3章/"
],
[
"素材/第3週/ 裡面",
[],
"素材/第3週/ 裡面"
],
[
"花3/4的時間讀圖3.png",
[
"花3/4的時間讀"
],
"花 3/4 的時間讀圖3.png"
],
[
"用AI/ML工具看表1.csv",
[
"用AI/ML工具"
],
"用 AI/ML 工具看表1.csv"
],
[
"第1.AI工具",
[
"第1.AI工具"
],
"第 1.AI 工具"
],
[
"步驟1.open設定",
[
"步驟1.open設"
],
"步驟 1.open 設定"
],
[
"1.mp4是影片",
[
"1.mp4是影片"
],
"1.mp4 是影片"
],
[
"共3.5小時",
[
"共3.5小時"
],
"共 3.5 小時"
],
[
"版本1.2.3已發布",
[
"版本1.2.3已發"
],
"版本 1.2.3 已發布"
],
[
"素材/第3週",
[
"素材/第3週"
],
"素材/第 3 週"
],
[
"和/或3天",
[
"和/或3天"
],
"和/或 3 天"
],
[
"@帳號看更多AI工具",
[
"@帳號看更多AI工具"
],
"@帳號看更多 AI 工具"
],
[
"追蹤 @arry看更多AI工具",
[
"看更多AI工具"
],
"追蹤 @arry看更多 AI 工具"
],
[
"請 @王小明3號 看第3章",
[
"看第3章"
],
"請 @王小明3號 看第 3 章"
],
[
"@org/repo用AI",
[
"用AI"
],
"@org/repo用 AI"
],
[
"網址是https://example.com我們來看第3章",
[
"我們來看第3章"
],
"網址是https://example.com我們來看第 3 章"
],
[
"到www.example.com報名第3梯",
[
"報名第3梯"
],
"到www.example.com報名第 3 梯"
],
[
"網址是https://example.com/我們來看第3章",
[],
"網址是https://example.com/我們來看第3章"
],
[
"步驟[a](打開Claude)做圖用AI",
[
"步驟[a](打開",
"de)做圖用AI"
],
"步驟 [a](打開Claude) 做圖用 AI"
]
]''')
# [輸入, [[行號, 片段]], 補好空白的結果, 沒關上的略過元素]
HTML_CASES = json.loads(r'''[]''')
# 長而沒有空白的輸入：以前會平方級變慢的樣式
LONG_TEXT = ["a", "中", "a.", "_", "{", "\\(", "中a", "「", "$", "#a", "a@", "中.md", "a*中", "/",
             "[a](", " #中a", "../中a/", "www.a(中", "[中](a)b", "\n```"]
LONG_HTML = ["<a ", "<a \"", "<li>x", "<b>", "<", "&#x41;", "<p class=\"a b\" data-x>中a",
             "<span class=\"n\">1</span>中", "<b>中</b>a"]
LIMITS = ((50_000, 0.2), (2_000_000, 2.0))
# 這個技能自己的入口（整支檢查實際會呼叫的那一個）也要一樣快
ENTRIES = {"spacing_remarks": (lambda text: mod.spacing_remarks({"visible_text": text}), "{}"), "spec_text_fixed": (lambda text: mod.spec_text_fixed("slides:\n  - visible_text: " + text + "\n"), "{}")}


def block(name):
    source = SCRIPT.read_text(encoding="utf-8")
    begin, end = f"# ==== spacing-core:{name} begin ====", f"# ==== spacing-core:{name} end ===="
    return source[source.index(begin):source.index(end) + len(end)]


def fastest(call, arg, limit, tries=3):
    """用掉的處理器時間（不受同時在跑的其他測試影響）；第一次就在限制內就不重跑。"""
    best = None
    for _ in range(tries):
        started = time.process_time()
        call(arg)
        spent = time.process_time() - started
        best = spent if best is None else min(best, spent)
        if best < limit:
            break
    return best


class SameCore(unittest.TestCase):
    def test_the_text_core_is_the_shared_one(self):
        self.assertEqual(hashlib.sha256(block("text").encode("utf-8")).hexdigest(), TEXT_CORE_SHA256,
                         "spacing-core:text 和其他技能不同了；要改就每一份一起改，並更新每一份測試的雜湊")

    @unittest.skipUnless(HAS_HTML, "這個技能沒有 HTML 那一段")
    def test_the_html_core_is_the_shared_one(self):
        self.assertEqual(hashlib.sha256(block("html").encode("utf-8")).hexdigest(), HTML_CORE_SHA256)


class SameAnswers(unittest.TestCase):
    def test_text_cases(self):
        for text, pieces, fixed in TEXT_CASES:
            with self.subTest(text=text):
                self.assertEqual([piece for _, piece in mod.spacing_gaps(text)], pieces)
                self.assertEqual(mod.spacing_fix(text)[0], fixed)
                self.assertEqual(mod.spacing_gaps(fixed), [], "補完再查要是 0 處")
                self.assertEqual(fixed.replace(" ", ""), text.replace(" ", ""), "只能多出半形空白")

    def test_the_fix_count_is_the_number_of_spaces_added(self):
        for text, _, fixed in TEXT_CASES:
            with self.subTest(text=text):
                self.assertEqual(mod.spacing_fix(text)[1], len(fixed) - len(text))

    def test_full_width_pieces_are_quoted_as_written(self):
        self.assertEqual([piece for _, piece in mod.spacing_gaps("共３堂ＡＩ課")], ["共３堂ＡＩ課"])

    def test_the_offset_is_where_the_gap_is(self):
        text = "第一行沒事\n第二行沒事\n第三行有第3章"
        offsets = [offset for offset, _ in mod.spacing_gaps(text)]
        self.assertEqual(mod.spacing_lines(text, offsets), [3])

    def test_an_allowed_piece_is_left_alone(self):
        text = "我們用AI做圖，第3章"
        self.assertEqual([piece for _, piece in mod.spacing_gaps(text, (), ["用AI做"])], ["第3章"])
        self.assertEqual(mod.spacing_fix(text, (), ["用AI做"])[0], "我們用AI做圖，第 3 章")

    def test_an_allowance_needs_a_piece_and_a_reason(self):
        fine, wrong = mod.spacing_allowances([("iPhone15發表會", "活動正式名稱"), ("用AI", ""), ("用AI", "  "), ("", "理由")])
        self.assertEqual(fine, ["iPhone15發表會"])
        self.assertEqual(len(wrong), 3)

    def test_a_piece_with_no_gap_of_its_own_is_not_an_allowance(self):
        fine, wrong = mod.spacing_allowances([("AI", "英文縮寫照寫"), ("3", "數字照原樣"), ("用AI", "使用者的原話")])
        self.assertEqual(fine, ["用AI"])
        self.assertEqual(len(wrong), 2)
        self.assertIn("太短", wrong[0])

    def test_an_allowance_reason_has_to_say_something(self):
        # A3：理由至少 4 個字，佔位詞不算
        for reason in ("x", "ok", "TODO", "n/a", "N/A", "同上", "asdf", "待補", "TODO: 之後補", "品名", "aaaa", "。。。。", "ＯＫ"):
            with self.subTest(reason=reason):
                self.assertTrue(mod.spacing_reason_gap(reason))
                fine, wrong = mod.spacing_allowances([("iPhone15發表會", reason)])
                self.assertEqual((fine, len(wrong)), ([], 1))
        for reason in ("產品正式名稱", "brand name", "使用者的原話", "客戶指定寫法"):
            with self.subTest(reason=reason):
                self.assertEqual(mod.spacing_reason_gap(reason), "")

    def test_an_allowed_piece_does_not_reach_into_a_longer_word(self):
        # B9：放行「3堂」不連「13堂」一起放
        self.assertEqual(mod.spacing_fix("3堂和13堂共3堂", (), ["3堂"])[0], "3堂和 13 堂共 3堂")
        self.assertEqual(mod.spacing_fix("我們用AI做圖用AIX", (), ["用AI"])[0], "我們用AI 做圖用 AIX")

    def test_a_chinese_name_with_a_number_is_still_a_file_name(self):
        # A1：圖3.png 不拆開、不報；1.AI 這種編號照報
        for text in ("開啟 圖3.png 看", "附件2.pdf請查收", "會議3.m4a", "錄音001.wav", "放在 素材/第3週/圖1.png 這裡", "報告v2.md", "第3章.md"):
            with self.subTest(text=text):
                self.assertEqual(mod.spacing_gaps(text), [])
                self.assertEqual(mod.spacing_fix(text), (text, 0))
        self.assertEqual(mod.spacing_fix("1.AI工具")[0], "1.AI 工具")
        self.assertEqual(mod.spacing_fix("第1.AI工具")[0], "第 1.AI 工具")
        self.assertEqual(mod.spacing_fix("步驟1.open設定")[0], "步驟 1.open 設定")

    def test_the_sentence_after_a_handle_or_a_host_is_still_checked(self):
        self.assertEqual(mod.spacing_fix("@帳號看更多AI工具")[0], "@帳號看更多 AI 工具")
        self.assertEqual(mod.spacing_fix("追蹤 @arry看更多AI工具")[0], "追蹤 @arry看更多 AI 工具")
        self.assertEqual(mod.spacing_fix("網址是https://example.com我們來看第3章")[0], "網址是https://example.com我們來看第 3 章")
        self.assertEqual(mod.spacing_fix("請 @王小明3號 看 https://example.com/第3章/筆記"), ("請 @王小明3號 看 https://example.com/第3章/筆記", 0))

    def test_an_allowance_only_covers_the_gaps_inside_it_and_says_where(self):
        text = "我們用AI做圖\n第二行也用AI做圖，13頁"
        used = []
        self.assertEqual(len(mod.spacing_gaps(text, (), ["用AI"], used)), 3, "片段邊上的「I做」與別處的「13頁」照報")
        self.assertEqual(used, [(0, 1), (0, 2)])
        self.assertEqual(mod.spacing_allowed(["用AI", "第3章"], used), [("用AI", 2, "第 1、2 行"), ("第3章", 0, "")])
        self.assertEqual(mod.spacing_fix(text, (), ["用AI"])[0], "我們用AI 做圖\n第二行也用AI 做圖，13 頁")

    def test_a_lone_fence_is_not_code_and_is_pointed_out(self):
        text = "第一段\n```\n第二段用AI"
        self.assertEqual(mod.spacing_lone_fence(text), 2)
        self.assertEqual(mod.spacing_lone_fence("```\n用AI\n```\n好"), 0)
        self.assertEqual([piece for _, piece in mod.spacing_gaps(text)], ["第二段用AI"])

    def test_the_list_stops_at_the_limit_and_says_how_many_more(self):
        spots = [f"「第{n}章」" for n in range(mod.SP_SHOWN + 5)]
        listed = mod.spacing_listed(spots)
        self.assertIn(spots[mod.SP_SHOWN - 1], listed)
        self.assertNotIn(spots[mod.SP_SHOWN], listed)
        self.assertTrue(listed.endswith("還有 5 處"))
        self.assertNotIn("還有", mod.spacing_listed(spots[:mod.SP_SHOWN]))

    @unittest.skipUnless(HAS_HTML, "這個技能沒有 HTML 那一段")
    def test_html_cases(self):
        for source, gaps, fixed, unclosed in HTML_CASES:
            with self.subTest(source=source):
                found, cuts, left_open = mod.spacing_html_scan(source)
                self.assertEqual([list(gap) for gap in found], gaps)
                self.assertEqual(list(left_open) if left_open else None, unclosed)
                self.assertEqual(mod.spacing_html_fix(source), (fixed, len(cuts)))
                self.assertEqual(mod.spacing_html_scan(fixed)[0], [], "補完再查要是 0 處")
                self.assertEqual(fixed.replace(" ", ""), source.replace(" ", ""), "只能多出半形空白")

    @unittest.skipUnless(HAS_HTML, "這個技能沒有 HTML 那一段")
    def test_html_fix_only_touches_text_nodes(self):
        source = ('<p class="用AI" title="第3章" data-x=用AI>我們用<b class="k">AI</b>做圖<code>用AI</code>'
                  '<script>var s = "用AI";</script><style>.a::after{content:"第3章"}</style><!-- 用AI --></p>')
        fixed, count = mod.spacing_html_fix(source)
        self.assertEqual(count, 2)
        self.assertEqual(fixed, source.replace('我們用<b class="k">AI</b>做圖', '我們用 <b class="k">AI</b> 做圖'))

    @unittest.skipUnless(HAS_HTML, "這個技能沒有 HTML 那一段")
    def test_elements_marked_as_not_checked_are_listed(self):
        # A3：data-verbatim、data-spacing-ignore 要留痕跡（幾個、在第幾行）
        note, blocked = mod.spacing_html_marks('<p>第一行</p>\n<p data-spacing-ignore="x">共3堂</p>\n<h1 data-verbatim>用AI做圖卡</h1>\n'
                                               '<p data-verbatim="false">好</p><blockquote>引文</blockquote><span aria-hidden="true">x</span>')
        self.assertEqual(blocked, [])
        self.assertIn("有 2 個元素", note)
        self.assertIn("第 2 行 <p data-spacing-ignore>（3 個字）", note)
        self.assertIn("第 3 行 <h1 data-verbatim>（6 個字）", note)
        self.assertEqual(mod.spacing_html_marks("<p>我們用 AI 做圖</p>"), ("", []))

    @unittest.skipUnless(HAS_HTML, "這個技能沒有 HTML 那一段")
    def test_marking_the_whole_page_as_not_checked_is_refused(self):
        body = "<p>我們用AI做圖，共3堂課，第3章的內容很多。</p>" * 12
        for page in ("<html><body data-spacing-ignore>" + body + "</body></html>", '<body data-verbatim="x">' + body + "</body>",
                     '<html data-verbatim><body>' + body, '<body class="verbatim">' + body + "</body>", "<body><main data-verbatim><p>共3堂</p></main></body>",
                     '<body><div class="wrap" data-spacing-ignore>' + body + "</div><p>頁尾</p></body>"):
            with self.subTest(page=page[:40]):
                self.assertEqual(len(mod.spacing_html_marks(page)[1]), 1)
        # 一小段照抄的區塊不算整頁
        self.assertEqual(mod.spacing_html_marks("<body><div data-verbatim>使用者的原話用AI</div>" + body + "</body>")[1], [])

    @unittest.skipUnless(HAS_HTML, "這個技能沒有 HTML 那一段")
    def test_html_allowance(self):
        used = []
        self.assertEqual(mod.spacing_html_scan("<p>第一行</p>\n<p>我們用<b>AI</b>做圖，第3章</p>", ["用AI做"], used)[0], [(2, "第3章")])
        self.assertEqual(used, [(0, 2)], "一次出現放掉兩個交界，只算一處")


class LongLines(unittest.TestCase):
    def check(self, call, samples, wrap="{}"):
        for size, limit in LIMITS:
            for unit in samples:
                text = wrap.format((unit * (size // len(unit) + 1))[:size])
                with self.subTest(size=size, unit=unit):
                    self.assertLess(fastest(call, text, limit), limit)

    def test_text_core(self):
        self.check(mod.spacing_gaps, LONG_TEXT)
        self.check(mod.spacing_fix, LONG_TEXT)

    @unittest.skipUnless(HAS_HTML, "這個技能沒有 HTML 那一段")
    def test_html_core(self):
        self.check(mod.spacing_html_scan, LONG_TEXT, "<p>{}</p>")
        self.check(mod.spacing_html_scan, LONG_HTML)

    def test_this_skill_s_own_entry(self):
        for name, (call, wrap) in ENTRIES.items():
            with self.subTest(entry=name):
                self.check(call, LONG_TEXT, wrap)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_SOIL_IMAGE_DECK_TESTS_TEST_SPACING_CORE_PY_CD0A062751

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
  printf '%s\n' "soil-image-deck：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "soil-image-deck：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "soil-image-deck：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "soil-image-deck：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/soil-image-deck/SKILL.md" && echo "soil-image-deck installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
