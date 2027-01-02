# 38-YAML-Image-Deck-Skill-安裝

> 版本：2026-07-13 三 Agent 共用版
> 用途：建立通用 YAML-controlled image-first deck，不限定 SOIL；用固定視覺語法、受控版型、黃金樣張與逐頁 YAML 內容產生 NotebookLM-style 圖片式簡報。
> 成品：下載者可直接使用本文文末「內建 Skill 完整安裝內容」建立 `{{SYNC_ROOT}}/skills/yaml-image-deck/`，不需要取得原作者本機資料夾。

## 來源與歷史紀錄

- 初次同步日期：2026-07-13。
- 來源 repo：`mathruffian-dot/yaml-image-deck`。
- 來源 commit：`8fd0e1e feat: add YAML-driven image deck skill`。
- Codex 全域 skill：`{{SYNC_ROOT}}/skills/yaml-image-deck/SKILL.md`。
- 適用場景：NotebookLM-style image presentation、非 SOIL 的全圖片 PPTX、固定視覺語法的 batch image slides、baked 或 plate 模式。

## 和 SOIL Deck Skills 的分工

| 需求 | 使用 |
|---|---|
| 通用 YAML 圖片式簡報，不限定教學法 | `yaml-image-deck` |
| 需要 SOIL 教學節奏、六引擎、引起動機 / 維持注意 / 喚起行動 | `soil-image-deck` |
| 需要互動網頁簡報 | `soil-html-deck` |
| 需要可編輯 PowerPoint 文字與物件 | `soil-general-deck` |
| NotebookLM 風格 YAML 規劃與反覆修改 | `presentation-workflow`；必要時轉給 `yaml-image-deck` 產出可控圖片式 deck |

## 這版和來源工具文件的差異

| 項目 | 三 Agent 共用版調整 |
|---|---|
| 1 | 保留 `yaml-image-deck` 為獨立全域 skill，不併入 SOIL 三 skill，避免模糊通用圖片簡報與 SOIL 教學簡報的邊界。 |
| 2 | 正式安裝路徑統一為 `{{SYNC_ROOT}}/skills/yaml-image-deck/`。 |
| 3 | 保留來源 package 的 `assets/spec-template.yaml`、layout / prompting / schema / validation / subagent references，以及 `validate_spec.py`、`verify_images.py`。 |
| 4 | Codex 預設使用內建 image generation，不要求 API key；本機腳本只做 YAML 檢查、圖片比例檢查與包裝前驗收輔助。 |

## 安裝方式

1. 打開本文文末「內建 Skill 完整安裝內容」。
2. 把整段安裝腳本複製到自己的環境執行。
3. 執行前先把 `{{CODEX_HOME}}` 替換成自己的 Codex 設定資料夾，例如 `{{HOME}}/.codex`。
4. 若要使用內建 Python helpers，安裝依賴：

```bash
python3 -m pip install -r "{{SYNC_ROOT}}/skills/yaml-image-deck/requirements.txt"
```

裝過 Item 34 共用工具包的電腦，改用 `python-tools-python -m pip install -r "{{SYNC_ROOT}}/skills/yaml-image-deck/requirements.txt"`，之後的腳本也用 `python-tools-python` 執行；Windows 用 `py -3`。

打包 PPTX 用 Item 20 `soil-image-deck` 的 `scripts/pack_pptx.py`（三個 Agent 都在本機打包，不用 Codex 的 Presentations 外掛），所以要先裝 Item 20。

依賴包含 `PyYAML` 與 `Pillow`，供 `validate_spec.py` 與 `verify_images.py` 使用。

從規格檢查、逐張核對到打包，都用一行 `scripts/make_deck.py --spec <規格>` 依序跑，哪一關沒過就停在那裡。它會呼叫 Item 20 `soil-image-deck`（打包與轉圖複查）和 Item 22 `image-generator`（AI 圖紀錄），三個要一起裝；缺哪一個會在第一關就說。

5. 安裝後對 Codex、Claude、AntiGravity 分別重載 skill 清單。

## 驗證

```bash
test -f "{{SYNC_ROOT}}/skills/yaml-image-deck/SKILL.md" && echo "yaml-image-deck SKILL.md ok"
test -f "{{SYNC_ROOT}}/skills/yaml-image-deck/assets/spec-template.yaml" && echo "spec template ok"
test -d "{{SYNC_ROOT}}/skills/yaml-image-deck/references" && echo "references ok"
test -d "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts" && echo "scripts ok"
python3 -m pip install -r "{{SYNC_ROOT}}/skills/yaml-image-deck/requirements.txt"
python3 "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts/validate_spec.py" --spec "{{SYNC_ROOT}}/skills/yaml-image-deck/assets/spec-template.yaml"
```

合理結果是每一行都顯示 `ok`，且 validator 顯示 `VALID`。

## 使用方式

安裝後可用下列語句觸發：

- 「使用 yaml-image-deck 幫我做圖片式簡報」
- 「把這份內容做成 YAML 控制版型的圖片簡報」
- 「做一份 NotebookLM-style 全圖片 PPTX」
- 「固定視覺語法，用黃金樣張批次生圖」
- 「我要 baked / plate 模式的圖片 deck」

觸發語意包含：YAML image deck, NotebookLM-style image presentation, full-image PPTX, fixed visual grammar, controlled layouts, golden-sample style locking, batch image slides, baked slides, text-free plates。

## 預設工作流程

1. 確認簡報工作、受眾、中心 takeaway、頁數與語言。
2. 從 `assets/spec-template.yaml` 建立或整理 `spec.yaml`。
3. 為每頁指定 `semantic_structure` 與固定 `layout.id`。
4. 先跑 `validate_spec.py`。
5. 產生一張代表性內容頁作為黃金樣張，確認後寫入 `design_system.style_reference`。
6. 使用當前 Agent 的原生 image generation 逐頁生成圖片；若缺少，改走已核准 API／CLI／手動 fallback，保存到專案資料夾。
7. 用 `verify_images.py` 檢查圖片存在與 16:9 比例。
8. 交給目前可用的簡報工作流打包 PPTX；交付時回報 PPTX 路徑、圖片資料夾、spec 路徑與模式。

## 踩坑紀錄

### 1. YAML 是設計契約，不是像素渲染程式

YAML 固定視覺語法、版型路由與逐頁內容；真正的投影片圖像由當前 Agent 原生 image generation 或已核准 fallback 產生。不要用 Pillow／CSS／SVG 假圖取代圖片生成。

### 2. 通用圖片 deck 不等於 SOIL 教學 deck

`yaml-image-deck` 不要求 SOIL 六引擎。若使用者要求教學節奏、引起動機、維持注意與喚起行動，應改用 `soil-image-deck`。

### 3. Plate 模式必須先確認繁中粗圓字型

如果輸出 text-free plates 後要疊可編輯文字，打包前需確認本機有適合的繁中粗圓字型；不要默默使用尖角、機械感或不可讀的預設字型。

## 最終檢查清單

- [ ] `{{SYNC_ROOT}}/skills/yaml-image-deck/SKILL.md` 存在。
- [ ] `assets/spec-template.yaml` 存在。
- [ ] references / scripts / agents 依本 skill package 實際內容存在。
- [ ] `validate_spec.py` 可通過內建 `assets/spec-template.yaml`。
- [ ] package 共用核心沒有來源工具專屬路徑或單一 Agent frontmatter；差異均有 adapter 註記。
- [ ] Codex、Claude、AntiGravity 重載後，都可用 `yaml-image-deck` 或 YAML 圖片簡報相關語句觸發。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`yaml-image-deck`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- yaml-image-deck ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "yaml-image-deck：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "yaml-image-deck：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/yaml-image-deck"
lazypack_backup=""
lazypack_shipped='LICENSE
NOTICE.md
SKILL.md
agents/openai.yaml
assets/spec-template.yaml
references/gates-and-redo.md
references/layout-library.md
references/prompting.md
references/schema.md
references/subagent-batching.md
references/validation.md
requirements.txt
scripts/image_deck_checks.py
scripts/make_deck.py
scripts/picture_words.py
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
    printf '%s\n' "yaml-image-deck：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/yaml-image-deck.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "yaml-image-deck：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/yaml-image-deck.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "yaml-image-deck：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "yaml-image-deck：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "yaml-image-deck：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/yaml-image-deck"
# yaml-image-deck/LICENSE
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/LICENSE")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/LICENSE" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_LICENSE_C693279643'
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

AGENT_LAZYPACK_YAML_IMAGE_DECK_LICENSE_C693279643

# yaml-image-deck/NOTICE.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/NOTICE.md")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/NOTICE.md" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_NOTICE_MD_53337BF7EA'
# 第三方來源說明

## 改寫來源

本技能的工作流程與部分腳本改寫自 [mathruffian-dot/yaml-image-deck](https://github.com/mathruffian-dot/yaml-image-deck)
（Copyright (c) 2026 三師爸 Sense Bar，MIT License）。上游授權全文見同資料夾的 `LICENSE`。

## 本機和上游的差別

- `SKILL.md` 與 `references/schema.md` 以繁體中文重寫：生圖改走 `image-generator`、黃金樣張要當參考圖送進引擎、
  中途換引擎先問、收費課程不用只能非商業使用的引擎、每張 AI 圖寫紀錄；三個 Agent 都用 `soil-image-deck` 的本機
  `pack_pptx.py` 打包、`render_check.py` 轉圖複查（需要一起安裝 `soil-image-deck` 與 `image-generator`）。
- `scripts/validate_spec.py` 已有本機改動，檔頭逐項列出；`scripts/verify_images.py` 只剩入口，檢查在 `scripts/image_deck_checks.py`。
  上游更新時逐段合併，不直接覆蓋。
- `scripts/make_deck.py`、`scripts/image_deck_checks.py`、`scripts/picture_words.py`、`scripts/scratch.py`、`scripts/whole_picture.py`、`scripts/spec_yaml.py`、`references/gates-and-redo.md`、`tests/` 是本機新增；`assets/spec-template.yaml` 的字型候選加上 macOS 內建的圓體-繁。
- `references/validation.md`、`references/subagent-batching.md`、`references/prompting.md` 以繁體中文重寫並補上本機流程；
  `prompting.md` 的英文字體段是上游原文。
- `references/layout-library.md`、`agents/openai.yaml` 維持上游內容。

## 2026-12-21

- `scripts/verify_images.py` 加上黃金樣張核對：除了樣張本身，每一頁的 AI 紀錄要是這張圖現在的版本（檔名與雜湊對得上），
  而且 `references` 有目前樣張的雜湊。2026-12-28 起這段在共用的 `scripts/image_deck_checks.py`。
- 本技能沒有版本號或 CHANGELOG，改動記在這裡。

## 2026-12-28

- 新增 `scripts/make_deck.py`：依序跑規格、圖與樣張、AI 圖紀錄、打包、轉圖複查，哪一關沒過就停；plate 的可編輯字在畫圖前先查；
  圖資料夾與成品檔名照 spec 的 `output`，同專案的兩份簡報不會拿到對方的圖、也不會換掉對方的 PPTX。
- 新增 `scripts/image_deck_checks.py`：和 `soil-image-deck` 共用的檢查（圖、樣張、紀錄、畫布、講稿、配色）。`verify_images.py` 只剩入口，
  上游那兩項檢查（每頁的圖都在、16:9）在共用檔裡。圖本身被換成別份的，靠紀錄的提示詞判斷：`baked` 一頁的字全都對不上、
  `plate` 每一頁的畫面都對不上時擋，其餘提醒。
- 新增 `scripts/picture_words.py`：用 macOS 內建的文字辨識讀圖上的字，像別頁的、少一整句、多出來的字、`plate` 底圖有字時提醒；讀不成時說明，不影響其他檢查。
- 新增 `scripts/scratch.py`：暫存資料夾的建立、清除，與被要求停止時的收尾（包括正在跑的程式），讀圖和 `soil-image-deck` 的打包共用。
- 新增 `scripts/whole_picture.py`：整張讀完一張圖，截斷、沒寫完、損毀、不是圖片就說明；圖的檢查、讀字、打包、轉圖複查共用。
- `soil-image-deck` 帶同樣的 `make_deck.py`、`image_deck_checks.py`、`picture_words.py`、`scratch.py`、`whole_picture.py`、`spec_yaml.py`、`tests/test_image_deck_checks.py`、
  `references/gates-and-redo.md`、`references/subagent-batching.md`，兩邊的測試都會逐位元比對；改一邊就複製到另一邊。
- `scripts/validate_spec.py`：版型和語意關係對不上、項目太多、欄位空白、baked 字太多時提醒；其餘新檢查在共用檔。
AGENT_LAZYPACK_YAML_IMAGE_DECK_NOTICE_MD_53337BF7EA

# yaml-image-deck/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/SKILL.md" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_SKILL_MD_0E95F5A366'
---
name: yaml-image-deck
description: "觸發：YAML 圖像簡報、NotebookLM／Gemini Notebook 風格圖像簡報、全圖 PPTX、固定視覺語法、黃金樣張、批次圖卡。用 YAML 設計系統產生風格一致的圖像簡報。"
---

# YAML Image Deck

把結構化內容做成一份每頁都是整張 AI 圖、風格一致的簡報。YAML 是設計契約，也是組提示詞的材料，不是逐像素排版的程式。

## 個人風格優先序

- 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
- 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。
- 要畫進圖裡或疊在圖上的字（`visible_text`、`overlay_blocks` 的 `text`），中文和英文、數字之間留一個半形空白（「用 AI 出題」「第 3 章」）；使用者指定逐字的標題不改，`visual` 與提示詞是寫給生圖引擎看的，不適用。漏掉的 `validate_spec.py` 會判 INVALID：加 `--fix-spacing` 就地補（只動這兩種欄位的值、只插入空白，其他位元組不變；改不了的會列出來由人改）；使用者指定逐字的字用 `--allow-spacing <片段> <理由>` 放行（片段照 INVALID 那一行列出的寫，只寫「AI」這種太短的不放行；理由至少 4 個字、不收 `TODO`、`同上` 這類佔位詞；放行幾處、在第幾頁會印出來），並在回報寫明。網址、`#標籤` 與路徑連同裡面的中文不算也不補。

## 什麼時候用、什麼時候不用

- 用：YAML 圖像簡報、Gemini Notebook（原 NotebookLM）風格的圖片式簡報、全圖 PPTX、固定視覺語法加受控版型、黃金樣張鎖風格、任何主題的批次圖片頁。
- 不用：要 SOIL 教學節奏與六引擎 → `soil-image-deck`；以可編輯文字與物件為主 → `soil-general-deck`；
  互動網頁 → `soil-html-deck`；單張資訊圖 → `visual-prompt-kit` 的 infographic 版位。
- 打包與轉圖複查用 `soil-image-deck` 的腳本，AI 圖紀錄用 `image-generator` 的，三個技能要一起安裝。

## 設定軸

| 欄位（`deck.`） | 可選值 | 預設 |
| :-- | :-- | :-- |
| `output_mode` | `baked`、`plate` | 沒有預設、一定要寫（見〈兩種輸出〉） |
| `planning_mode` | `quick`、`yaml_spec` | `yaml_spec` |
| `generation_strategy` | `sequential`、`subagents` | `sequential`；使用者明確要求平行、環境也允許才用 `subagents` |
| `style_lock` | `none`、`golden_sample` | `golden_sample` |

`quick` 是本機補上的定義（上游只列名稱）：使用者已給逐頁內容，或只是 5 頁以內的試做時，不另寫溝通任務與頁面規劃的書面稿，
直接把頁面填進 `spec.yaml`；spec 仍要過 `validate_spec.py`，仍要做黃金樣張。

## 硬性規則

- 每一頁的圖都經 `image-generator`：Codex 用原生生圖；Claude 沒有內建生圖工具，用 `codex_image.py`，這就是 Claude
  的正式路線，照用不必另外問；AntiGravity 用原生生圖。不寫 API 程式、不要求 API key；換到下一個引擎前先問（見〈中途換引擎與授權〉）。
- 每頁的圖都由 AI 生成；本機工具只負責裁切、檢查、拼總覽與打包，不拿程式畫的圖代替。
- 一頁一個核心主張，畫面上的中文要短。
- 畫布 16:9，重要內容放在 YAML 的 safe area 內。
- 收下的圖存進專案 `slides/images/`，檔名照 spec 的 `output`；不要只留在生圖工具的預設資料夾。退件的版本連同紀錄移到 `slides/rejected/`。
- 每張圖寫 AI 圖紀錄（`image-generator/references/ai-image-record.md`）。
- 交付前逐頁看原圖，也看整份總覽。

## 字型

- baked：每頁提示詞都重複 `references/prompting.md` 的粗圓繁中字體段，排除尖角、窄長、高反差與模板字。
- plate：照全域字型規則，先用 spec `design_system.typography.plate_font_preferences` 指定的字型；都沒裝才由
  `soil-image-deck` 的 `pack_pptx.py` 依內建候選挑本機有的粗圓字（jf open 粉圓、GenSenRounded TW、源柔ゴシック／GenJyuuGothic，
  最後是 macOS 內建「圓體-繁」Yuanti TC），並印出實際用的字型；全都沒有就停下回報，不換成尖角字。PPTX 不內嵌字型，
  別台電腦沒有那套字時會被換掉，交付時寫明。

## 工作流程

```bash
S="{{SYNC_ROOT}}/skills/yaml-image-deck/scripts"
python-tools-python "$S/make_deck.py" --spec spec.yaml --until spec      # 生圖前
python-tools-python "$S/make_deck.py" --spec spec.yaml --until images    # 生圖途中或中斷後：列出還要補的頁
python-tools-python "$S/make_deck.py" --spec spec.yaml                   # 打包並轉圖複查；收費課程加 --commercial
```

`make_deck.py` 依序跑規格、圖與樣張、AI 圖紀錄、打包、轉圖複查，每次都從頭跑，哪一關沒過就停在那裡、不往下做。各關是哪支程式、
看到訊息怎麼處理、單獨執行的寫法見 `references/gates-and-redo.md`。圖資料夾照每頁的 `output`（預設 `slides/images`），成品是 `slides/deck.pptx`；
同一個專案的第二份簡報，`output` 寫另一個資料夾，例如 `slides_ch2/images/page_01.png`，`style_reference` 一起改，成品就是 `slides_ch2/deck.pptx`，不會換掉第一份。
`python-tools-python` 是三個 Agent 共用、裝好 PyYAML、Pillow、python-pptx 的 Python；沒有它時用裝了這些套件的 `python3`。
Windows PowerShell 寫成 `$S = "<同步根目錄>\skills\yaml-image-deck\scripts"`，再用 `py -3 "$S\make_deck.py" --spec spec.yaml`。

1. 定下溝通任務、受眾、核心結論與頁數。
2. 從 `assets/spec-template.yaml` 建立或整理 `spec.yaml`。
3. 每頁指定語意關係與固定的 `layout.id`（先讀 `references/layout-library.md`）。
4. 跑 `--until spec`，通過才生圖。plate 這時就會查可編輯字的字型、顏色與放不放得下。`WARN` 仍算通過，但代表 YAML 讀到的可能和寫的不同
   （`3.10` 變 3.1、`#` 後面被丟掉…），或頁面不像原本的規劃（字太多、版型和語意關係對不上…）：逐條看過，不是故意的就改好再跑。
5. 每頁提示詞照這個順序組：畫布與 safe area、版型、畫面內容、逐字文字、共用風格、字體、參考圖、排除條件（`references/prompting.md`），
   存成 `prompts/page_NN.txt` 再送出。
6. 先生一張有代表性的內容頁，照 `references/validation.md` 的退件條件驗收後當黃金樣張，路徑寫進 `design_system.style_reference`。
   使用者說要先看樣張時，停下給他看，同意再往下。
7. 其餘頁一頁一次生圖，每次都把樣張當參考圖送進引擎（見〈黃金樣張〉）。使用者明確要求平行時讀 `references/subagent-batching.md`。
8. 逐張看原圖：逐字文字、版型、主體數量、safe area、粗圓字與風格，只重生沒過的頁。
9. 跑 `--until images`，要通過：每頁的圖都在而且讀得開、沒有 spec 沒列的圖、比例 16:9、圖資料夾就是 spec 寫的那個、提示詞畫的是這份 spec；`baked` 沒有兩頁文字不同卻用同一張圖（字相同的議程頁可以重複，只會提醒）；`style_lock: golden_sample` 時，
   除了樣張本身，每一頁的 AI 紀錄都要是這張圖現在的版本，而且附了目前的樣張（比對雜湊；只有使用者同意改用不能帶參考圖的引擎時才加
   `--allow-missing-style-ref`，回報寫明）。`WARN` 逐條處理，特別是「the recorded prompt…」（spec 改過字、版型或畫面，圖還是舊的）與「the words in the picture…」（圖可能放錯頁，macOS 才會讀圖上的字）。
10. 不帶 `--until` 再跑一次：打包、轉圖，最後打開 `montage.png` 逐頁看（見〈打包〉）。看完要重畫某一頁時，重畫後跑同一行指令。
11. 回報 PPTX、模式、圖資料夾、spec、AI 紀錄摘要（各引擎張數）、`montage.png` 與每頁最終提示詞的位置（`prompts/` 與各圖的 `.ai.json`），
    全部寫絕對路徑；還留著的 `WARN` 一起寫。

中斷後續作、只重做一頁、樣張重畫後哪些頁要跟著重畫，照 `references/gates-and-redo.md`。

## 黃金樣張

只在 YAML 寫路徑不夠，每次生圖都要把樣張當成圖附上。各路線怎麼帶、提示詞怎麼寫，以 `image-generator/references/series-consistency.md`
為準：Claude 用 `codex_image.py --ref slides/images/page_02.png --shape landscape --size 1920x1080 --record`；Codex 與 AntiGravity
原生附圖尚未實測，第一次先試一頁比對；本機 Qwen 不能帶參考圖，換過去前要先講風格可能漂移。`--size` 會裁掉邊緣，重要內容放 safe area 內。

## 中途換引擎與授權

- 照 `image-generator`〈Core Rule〉每次換引擎都先問；要講的內容見 `series-consistency.md` 第 3 節。
- 使用者不同意就停下，回報已完成與待補的頁碼與檔名。這份簡報每頁都是圖，沒有「無圖可編輯版」可交，也不自己換引擎。
- 收費課程的簡報不用本機 Qwen 的圖；`make_deck.py` 加 `--commercial` 跑，會擋下不能商用的圖。

## 打包

- 三個 Agent 都用 `soil-image-deck` 的本機 `pack_pptx.py`，不用 Codex 的 Presentations 外掛（預設放到雲端並回傳連結，圖會上傳）。
- 只打包 spec 列出的頁，缺圖就停；同名的舊 PPTX 移到 `slides/_prev/`。`make_deck.py` 停下時，資料夾裡的舊 PPTX 不是這次的內容，不能交付。
- plate：每頁在 `overlay_blocks` 寫可編輯文字，欄位見 `soil-image-deck/references/plate-overlay.md`；只有 `overlay_blocks` 會出現在簡報上，
  `visible_text` 改了字，框裡也要跟著改。估算放不下、但轉圖看過確認沒溢出時，才加 `--allow-overflow`。
- 轉圖複查（`render_check.py`）：先查 PPTX 用到的字型都有裝，再轉成每頁 PNG 與 `montage.png`，核對頁數與空白頁；打開總覽逐頁看，
  plate 另外看文字有沒有溢出框。

## 兩種輸出

- `baked`：文字直接畫進圖裡。適合快速示範、社群分享與視覺敘事。
- `plate`：生無字底圖並留好文字區，打包時疊上可編輯文字。適合要再修改、中文多、有公式或精確數據、要長期使用的簡報。

公式、精確幾何、圖表與數據要正確時保持可編輯，不交給生圖畫。

## Agent 執行

- 共用步驟：同一份 spec、同一張樣張、同一套提示詞順序、同一組本機腳本與驗收。
- Codex adapter：原生生圖並附上樣張（未實測，第一次先試一頁），生完補寫紀錄；本機打包與轉圖，不用 Presentations 外掛。
- Claude adapter：`codex_image.py --ref <樣張> --size 1920x1080 --record`；用 Bash 跑腳本，用 Read 看原圖與 `montage.png`。
- AntiGravity adapter：原生生圖並附上樣張（未實測，第一次先試一頁），生完補寫紀錄；本機打包與轉圖。
- Fallback：引擎不能用時先問使用者；不同意就停下回報已完成與待補頁。
- 驗證：`make_deck.py` 印「通過：跑到 render」、結束代碼 0，`WARN` 都處理過，看過總覽。

## 常見錯誤

- 重生的圖另存成 `page_02_v2.png`：會報 `extra`。新圖改用 spec 的檔名並用 `ai_image_record.py write` 重寫紀錄（紀錄裡記的是舊檔名），舊版移到 `rejected/`。
- 生圖時沒附樣張，只寫「照樣張風格」：引擎看不到樣張，風格漂移。
- Claude 路線沒加 `--size`：Codex 多半回 1672×941，接近但不是精確的 16:9；有時回 3:2，不能用。
- 用沒有 python-pptx 的 `python3` 打包：改用 `python-tools-python`。

## 停止條件

- 規格沒過不生圖；圖、樣張或紀錄沒過不打包；轉圖複查沒過不交付（結束代碼 3 是字型核對不到，也不算過）。
- 使用者不同意換引擎：停下回報。
- plate 找不到任何粗圓字型：停下回報。

## 參考檔

- `references/schema.md`：新增或修改 YAML 欄位時。
- `references/layout-library.md`：分配版型前。
- `references/prompting.md`：生圖前。
- `references/subagent-batching.md`：使用者要求平行生成時。
- `references/validation.md`：驗收樣張與每一頁、交付前。
- `references/gates-and-redo.md`：檢查沒過、中斷後續作、只重做一頁時。
- `LICENSE`、`NOTICE.md`：上游 MIT 授權與本機改動說明。
AGENT_LAZYPACK_YAML_IMAGE_DECK_SKILL_MD_0E95F5A366

# yaml-image-deck/requirements.txt
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/requirements.txt")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/requirements.txt" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_REQUIREMENTS_TXT_4D7C51B1EF'
PyYAML
Pillow
AGENT_LAZYPACK_YAML_IMAGE_DECK_REQUIREMENTS_TXT_4D7C51B1EF

# yaml-image-deck/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/agents/openai.yaml" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "YAML Image Deck"
  short_description: "以 YAML 規格鎖定風格與版型，批次生成一致的圖片式簡報"
  default_prompt: "Use $yaml-image-deck to turn this topic into a consistent YAML-driven image deck."

AGENT_LAZYPACK_YAML_IMAGE_DECK_AGENTS_OPENAI_YAML_DEB9755D27

# yaml-image-deck/assets/spec-template.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/assets/spec-template.yaml")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/assets/spec-template.yaml" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_ASSETS_SPEC_TEMPLATE_YAML_88748454DC'
schema_version: "yaml_image_deck_v1"

deck:
  title: "Example image deck"
  audience: "General audience"
  purpose: "Explain one idea clearly"
  takeaway: "Consistency comes from visual grammar"
  language: "zh-TW"
  output_mode: "baked"
  planning_mode: "yaml_spec"
  generation_strategy: "sequential"
  style_lock: "golden_sample"
  slide_count: 3

canvas:
  target_ratio: "16:9"
  safe_area_pct: {left: 6, right: 6, top: 10, bottom: 10}

design_system:
  visual_direction: "Warm editorial educational infographic"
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
    - "不要螢幕、投影幕或簡報 mockup"

layout_router:
  focus: "cover_hero"
  hierarchy: "relationship_map"
  synthesis: "summary_three"

slides:
  - page: 1
    role: "cover"
    core_point: "Introduce the central idea"
    semantic_structure: "focus"
    layout: {id: "cover_hero", variant: "left_title_right_visual"}
    visible_text: {title: "設計先有語法"}
    visual: "A visual system blueprint unfolding into several coordinated slides"
    output: "slides/images/page_01.png"
  - page: 2
    role: "relationship"
    core_point: "Show the system layers"
    semantic_structure: "hierarchy"
    layout: {id: "relationship_map", variant: "three_layer_stack"}
    visible_text: {title: "三層一起工作", labels: ["骨架", "版型", "內容"]}
    visual: "Three tactile layers connected into one finished slide"
    output: "slides/images/page_02.png"
  - page: 3
    role: "summary"
    core_point: "Close with a reusable principle"
    semantic_structure: "synthesis"
    layout: {id: "summary_three", variant: "center_statement"}
    visible_text: {title: "一致但不重複"}
    visual: "Different slide silhouettes connected by one shared visual grammar"
    output: "slides/images/page_03.png"

validation:
  regenerate_on:
    - "文字錯誤"
    - "字體不夠粗圓"
    - "版型或風格漂移"

AGENT_LAZYPACK_YAML_IMAGE_DECK_ASSETS_SPEC_TEMPLATE_YAML_88748454DC

# yaml-image-deck/references/gates-and-redo.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/references/gates-and-redo.md")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/references/gates-and-redo.md" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_REFERENCES_GATES_AND_REDO_MD_C92BDDC663'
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
AGENT_LAZYPACK_YAML_IMAGE_DECK_REFERENCES_GATES_AND_REDO_MD_C92BDDC663

# yaml-image-deck/references/layout-library.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/references/layout-library.md")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/references/layout-library.md" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_REFERENCES_LAYOUT_LIBRARY_MD_E28FD81A25'
# Controlled Layout Library

Route by information relationship, not by decoration.

| Relationship | Layout ID | Composition |
|---|---|---|
| focus | `cover_hero`, `question_focus` | One dominant claim and one focal visual |
| contrast | `misconception_dual`, `comparison_split` | Two balanced or weighted sides |
| sequence | `process_timeline` | Three to five ordered steps |
| classification | `classification_grid` | 2x2 or 2x3 groups |
| scenario | `case_scene_analysis` | Situation plus interpretation |
| hierarchy | `relationship_map` | Layered, tree, or center-and-branches |
| causal | `relationship_map` | Cause-to-effect chain |
| metric | `data_focus` | One number or one chart plus conclusion |
| synthesis | `summary_three` | Three takeaways and one core sentence |
| action | `action_next_step` | Clear next move or checklist |
| section | `section_divider` | Full-bleed transition with one line |

Rules:

- Do not repeat the same layout more than twice in a row.
- Use full-bleed compositions mainly for cover, section, and closing pages.
- Split content when a layout exceeds its item budget.
- Alternate left/right visual weight without changing the fixed visual grammar.

AGENT_LAZYPACK_YAML_IMAGE_DECK_REFERENCES_LAYOUT_LIBRARY_MD_E28FD81A25

# yaml-image-deck/references/prompting.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/references/prompting.md")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/references/prompting.md" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_REFERENCES_PROMPTING_MD_F5263C9E0F'
# 每頁提示詞的組法

每一頁都照同一個順序組，缺一段就容易和別頁不一致：

1. 畫布：整張 16:9 的投影片，四邊各留多少（`canvas.safe_area_pct`）。
2. 版型：先寫出 `layout.id`（例如 `Layout cover_hero: title on the left…`），再寫各區塊的位置（用百分比）與閱讀順序。
3. 畫面：先原樣放 spec 的 `visual` 那一句，再補主體、動作，以及要讓人看出來的關係。
4. 逐字文字：`visible_text` 的每一句原樣放進引號（plate 改寫「畫面上不要有任何文字」，並留出安靜的文字區）。
5. 共用風格：`design_system` 的視覺方向與配色，加上樣張。
6. 字體：下面那一段。
7. 排除條件：`negative_prompt`，加上本頁特別要避開的東西。

baked 的每一頁都附這段字體說明，一字不改：

```text
Typography: bold rounded Traditional Chinese display lettering, thick even strokes,
soft terminals, generous counters, friendly proportions, low corner sharpness.
Avoid angular geometric Chinese type, condensed type, techno stencil forms,
sharp wedges, thin strokes, or high-contrast calligraphic forms.
Render the quoted text verbatim and add no other characters.
```

其他要點：

- 每頁都寫明成品就是投影片本身，不是螢幕、投影幕、筆電或樣機照片。
- 附樣張時照 `image-generator/references/series-consistency.md` 的寫法，說清楚樣張只管風格，不照抄它的版面、物件與文字。
- plate 的底圖另外排除假圖表、假公式與要讀數字的圖；數字與標籤寫在 `overlay_blocks`，打包時用本機裝好的粗圓字疊上去。
- 只修一個字或一小塊的提示詞，也把整頁的字與 `visual` 原句寫進去，否則檢查會當成別頁的圖擋下。
- 引號只用來框要畫出來的字；其他要強調的詞不加引號，免得被畫進圖裡。
- 提示詞存成 `prompts/page_NN.txt` 再送出，重畫與回報都用得到。AI 圖紀錄記的是同一份，`verify_images.py` 會拿它和現在的 spec 比對，
  字、版型或畫面不同就提醒：這是發現「spec 改了、圖沒重畫」的唯一依據，所以上面第 2、3、4 項要照寫。
AGENT_LAZYPACK_YAML_IMAGE_DECK_REFERENCES_PROMPTING_MD_F5263C9E0F

# yaml-image-deck/references/schema.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/references/schema.md")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/references/schema.md" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_REFERENCES_SCHEMA_MD_A0DB303F38'
# spec.yaml 的結構

分四層，由上往下越來越接近單頁內容：

1. `deck`：受眾、目的、輸出模式、頁數與四個設定軸（`output_mode`、`planning_mode`、`generation_strategy`、`style_lock`）。
2. `canvas` 與 `design_system`：固定比例與 safe area、色票、整體視覺方向、粗圓字型規則、排除條件、黃金樣張路徑（`style_reference`）。
3. `layout_router`（加上 `references/layout-library.md` 的版型清單）：哪種語意關係用哪個版型。
4. `slides`：每一頁的內容。

頂層一定要有的鍵：

```yaml
schema_version: "yaml_image_deck_v1"
deck: {output_mode: "baked"}   # 或 plate
canvas: {}
design_system: {}
layout_router: {}
slides: []
validation: {}
```

每一頁一定要有的鍵：

```yaml
- page: 1
  role: "cover"
  core_point: "One claim"
  semantic_structure: "focus"
  layout: {id: "cover_hero", variant: "left_title_right_visual"}
  visible_text: {title: "Short title"}
  visual: "Concrete image brief"
  output: "slides/images/page_01.png"
```

- 頁碼從 1 連續；`output` 的檔名不可重複（只差大小寫也算重複），打包與檢查都靠它對應頁面。
  資料夾從 spec 所在的地方算起，整份要放同一個；專案裡有第二份簡報時換一個，例如 `slides_ch2/images/page_01.png`（成品是 `slides_ch2/deck.pptx`），`style_reference` 也要一起改。
- `role`、`core_point`、`semantic_structure`、`visual` 空白會提醒，畫那一頁之前要補上。`visible_text` 可以是一句話、`{title, labels: […]}` 或左右兩欄，
  寫的就是要出現在畫面上的字；整頁只有圖時留空，會提醒一次。
- `canvas.target_ratio` 只收 16:9（寫 `1920x1080` 也可以）；`canvas.safe_area_pct` 寫四邊各留百分之幾，每頁提示詞都要用到。
- `semantic_structure` 與 `layout.id` 的配對照 `references/layout-library.md`；這份簡報另有規定時寫進 `layout_router`（例如 `sequence: "relationship_map"`），檢查會一起認。
- 生圖提示詞裡的位置一律用百分比版位。PowerPoint 英吋座標只出現在 plate 模式每頁的 `overlay_blocks`，
  欄位定義見 `soil-image-deck/references/plate-overlay.md`；`output_mode` 一定要寫：`plate` 時每頁都要有非空的 `overlay_blocks`，`baked` 的頁不能有（打包會停）。
- 選用：`speaker_only`（講稿，打包時寫進備忘稿；要是一段文字，多行用 `|` 開頭，不能寫成清單）、`rhythm_policy.max_same_layout_in_row`（同版型連續上限，預設 2）。
- 鍵名與列舉值用英文；內容可以用受眾的語言。
AGENT_LAZYPACK_YAML_IMAGE_DECK_REFERENCES_SCHEMA_MD_A0DB303F38

# yaml-image-deck/references/subagent-batching.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/references/subagent-batching.md")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/references/subagent-batching.md" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_REFERENCES_SUBAGENT_BATCHING_MD_3439466C63'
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
AGENT_LAZYPACK_YAML_IMAGE_DECK_REFERENCES_SUBAGENT_BATCHING_MD_3439466C63

# yaml-image-deck/references/validation.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/references/validation.md")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/references/validation.md" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_REFERENCES_VALIDATION_MD_13ED9B90BE'
# 看圖驗收

程式檢查什麼、沒過怎麼辦、怎麼只重做一頁，見 `gates-and-redo.md`。這裡是程式看不出來、要用眼睛看的；
macOS 上會讀圖裡的字，但只分得出整句對不對，錯一兩個字不會說。

## 退件條件

有一項就重畫那一頁：

- 指定的字有錯、少字、重複，或多出沒指定的字。逐字唸過，不用「看起來對」帶過。
- 字形尖角、窄長或像機械字，和粗圓的規定不合。
- 構圖和 `layout.id` 明顯不同；主體或步驟的數量不對。
- 重要內容跑到 safe area 外面。
- 配色、材質、光線或重複出現的圖案和樣張不一致。和樣張並排看，不憑印象。
- 畫成螢幕、投影幕或簡報的樣機，而不是投影片本身。
- plate 底圖出現文字，或有假圖表、假公式、要讀數字的圖。

中文字畫錯時針對那個字重畫一次；還是錯，就縮短文字或把這份改成 plate，不要一直重畫同一張。

## 交付前

1. 每一張原圖都看過，不只看總覽的縮圖。
2. `make_deck.py` 跑到 render、結束代碼 0。
3. 打開 `slides/render/montage.png` 逐頁看：風格、裁切、頁序，plate 另看文字有沒有壓到圖或溢出框。
4. 還留著的 `WARN` 逐條寫進回報，說明為什麼可以留。
AGENT_LAZYPACK_YAML_IMAGE_DECK_REFERENCES_VALIDATION_MD_13ED9B90BE

# yaml-image-deck/scripts/image_deck_checks.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts/image_deck_checks.py")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts/image_deck_checks.py" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_SCRIPTS_IMAGE_DECK_CHECKS_PY_02B61F4C58'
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
AGENT_LAZYPACK_YAML_IMAGE_DECK_SCRIPTS_IMAGE_DECK_CHECKS_PY_02B61F4C58

# yaml-image-deck/scripts/make_deck.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts/make_deck.py")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts/make_deck.py" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_SCRIPTS_MAKE_DECK_PY_65371E5246'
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
AGENT_LAZYPACK_YAML_IMAGE_DECK_SCRIPTS_MAKE_DECK_PY_65371E5246

# yaml-image-deck/scripts/picture_words.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts/picture_words.py")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts/picture_words.py" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_SCRIPTS_PICTURE_WORDS_PY_845ED003C1'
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
AGENT_LAZYPACK_YAML_IMAGE_DECK_SCRIPTS_PICTURE_WORDS_PY_845ED003C1

# yaml-image-deck/scripts/scratch.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts/scratch.py")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts/scratch.py" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_SCRIPTS_SCRATCH_PY_4AB354FCC2'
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
AGENT_LAZYPACK_YAML_IMAGE_DECK_SCRIPTS_SCRATCH_PY_4AB354FCC2

# yaml-image-deck/scripts/spec_yaml.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts/spec_yaml.py")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts/spec_yaml.py" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_SCRIPTS_SPEC_YAML_PY_D602488380'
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
AGENT_LAZYPACK_YAML_IMAGE_DECK_SCRIPTS_SPEC_YAML_PY_D602488380

# yaml-image-deck/scripts/validate_spec.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts/validate_spec.py")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts/validate_spec.py" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_SCRIPTS_VALIDATE_SPEC_PY_95CCEC28C1'
#!/usr/bin/env python3
"""Validate a YAML image-deck spec.yaml before any image is generated.

Source: mathruffian-dot/yaml-image-deck scripts/validate_spec.py (commit 8fd0e1e, MIT License,
Copyright (c) 2026 三師爸 Sense Bar; full text in the skill folder's LICENSE).
Local changes (2026-11-28; no longer byte-identical, merge upstream updates by hand):
- deck modes must be known values; style_lock golden_sample needs design_system.style_reference;
- output file names must be unique (pack_pptx.py and verify_images.py match pages by them);
- no layout may repeat more than twice in a row (rhythm_policy.max_same_layout_in_row overrides);
- output_mode plate needs a non-empty overlay_blocks list on every slide
  (soil-image-deck's pack_pptx.py --mode plate --check-only checks the blocks themselves).
Local changes (2026-12-26, the same rules and words as soil-image-deck's validator):
- deck.output_mode must be written, and deck must be a non-empty mapping: a spec without it used to be VALID, though
  nothing says whether the text is drawn into the images or laid on top;
- baked pages may not carry overlay_blocks (pack_pptx.py refuses them after every image is made);
- a section, slide, page, layout or slide_count of the wrong type is an error, not a traceback;
- what pack_pptx.py would only refuse once every image is made is refused here: another schema_version, an output that
  is empty, not text or not an image file, a layout without an id;
- a spec that cannot be read (broken YAML, not UTF-8, missing) is INVALID with the line to fix, not a traceback; so is
  text YAML drops without a word (a colour with no closing quote hides the next key, see spec_yaml.lost_text);
- a palette colour that is a number or an incomplete #code is an error.
Local changes (2026-12-28):
- refused before any image is made: a canvas that is not 16:9 (verify_images.py takes nothing else), speaker notes
  written as a list or mapping (the packer leaves them out), output names that differ only in case (one file on macOS
  and Windows);
- warnings (still VALID): an empty role, core_point, semantic_structure or visual (it may be a note such as #待補), no
  usable safe area, no words or too many words to draw on a baked page, words of a plate page that no overlay block
  carries, a layout that references/layout-library.md does not give for the relationship, more items than the layout holds.
Local changes (2027-01-02):
- refused (a warning until 2027-01-02 13:28): words a page shows (visible_text, overlay_blocks text) with a Chinese character
  right against a Latin letter or a digit; leave one half-width space (image_deck_checks.spacing_remarks). visual and prompts
  are not looked at. --fix-spacing adds the spaces in the spec file (only inside those values, nothing else changes);
  --allow-spacing PIECE REASON lets one piece stand, and an empty reason is an error.
The checks soil-image-deck makes too are in image_deck_checks.py; both skills carry the same file.
"""
import argparse
from pathlib import Path
import re
import sys
import unicodedata

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from image_deck_checks import (BAKED_TEXT_LIMIT, IMAGE_SUFFIXES, LAYOUTS as ALLOWED_LAYOUTS, canvas_remarks, drawn_length, notes_remarks,
                                   palette_errors, pictures_folder, plate_remarks, spacing_remarks, words,
                                   add_spacing_arguments, fix_spec_spacing, spacing_allowance_args,
                                   spacing_allowance_lines)
    from spec_yaml import read_spec, doubtful_values
except ImportError as error:
    raise SystemExit(f"PyYAML is required: run this with python-tools-python, or pip install PyYAML ({error})")


SCHEMA_VERSION = "yaml_image_deck_v1"
# references/layout-library.md: which layouts show which relationship, and how many items they hold (a test compares them)
LAYOUTS_FOR = {
    "focus": {"cover_hero", "question_focus"}, "contrast": {"misconception_dual", "comparison_split"},
    "sequence": {"process_timeline"}, "classification": {"classification_grid"}, "scenario": {"case_scene_analysis"},
    "hierarchy": {"relationship_map"}, "causal": {"relationship_map"}, "metric": {"data_focus"},
    "synthesis": {"summary_three"}, "action": {"action_next_step"}, "section": {"section_divider"},
}
MOST_ITEMS = {"process_timeline": 5, "classification_grid": 6, "summary_three": 3}
DECK_ENUMS = {
    "output_mode": {"baked", "plate"},
    "planning_mode": {"quick", "yaml_spec"},
    "generation_strategy": {"sequential", "subagents"},
    "style_lock": {"none", "golden_sample"},
}


def section(data, key, errors, where="root"):
    """data[key] as a mapping; {} when it is missing or empty, and an error when it is something else."""
    value = data.get(key) if isinstance(data, dict) else None
    if value is None or isinstance(value, dict):
        return value or {}
    errors.append(f"{where}: {key} must be a mapping, not {type(value).__name__}")
    return {}


def require(mapping, key, where, errors):
    if not isinstance(mapping, dict) or key not in mapping:
        errors.append(f"{where}: missing {key}")


def longest_list(value):
    inside = list(value.values()) if isinstance(value, dict) else value if isinstance(value, list) else []
    return max([len(value) if isinstance(value, list) else 0, *map(longest_list, inside)])


def has_switch(value):
    """Whether a True or False (an unquoted Yes or No) lies somewhere in the field."""
    if isinstance(value, dict):
        value = list(value.values())
    return any(map(has_switch, value)) if isinstance(value, list) else isinstance(value, bool)


def slide_remarks(slide, mode, router):
    """What looks unlike the plan on one page; it may be meant, so these are warnings."""
    remarks = [f"{key} is empty; fill it in before this page is drawn" for key in ("role", "core_point", "semantic_structure", "visual")
               if key in slide and not isinstance(slide[key], bool) and not words(slide[key])]
    texts = words(slide.get("visible_text"))
    if mode == "baked" and "visible_text" in slide:
        if not texts and not has_switch(slide["visible_text"]):   # title: NO is pointed out as such
            remarks.append("visible_text is empty, so the page will have no words; fine for a picture-only page")
        elif drawn_length(texts) > BAKED_TEXT_LIMIT:   # soil-image-deck stops here; this skill also makes pages with more words
            remarks.append(f"{drawn_length(texts):g} characters to draw into the picture (more than {BAKED_TEXT_LIMIT}): image engines get "
                           "long Chinese wrong; shorten it, move the rest to speaker_only, or use plate")
    if mode == "plate":
        remarks += plate_remarks(slide)
    layout = slide.get("layout")
    layout_id = layout.get("id") if isinstance(layout, dict) else None
    relation = slide.get("semantic_structure")
    if not isinstance(layout_id, str) or layout_id not in ALLOWED_LAYOUTS or not isinstance(relation, str):
        return remarks
    fitting = LAYOUTS_FOR.get(relation, set()) | set(words(router.get(relation)))
    if fitting and layout_id not in fitting:
        remarks.append(f"layout {layout_id} does not show the relationship {relation} (layout_router and layout-library.md give "
                       f"{', '.join(sorted(fitting))})")
    if longest_list(slide.get("visible_text")) > MOST_ITEMS.get(layout_id, 99):
        remarks.append(f"layout {layout_id} holds at most {MOST_ITEMS[layout_id]} items, visible_text lists "
                       f"{longest_list(slide['visible_text'])}; split the page")
    return remarks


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

    for key in ("schema_version", "deck", "canvas", "design_system", "layout_router", "slides", "validation"):
        require(data, key, "root", errors)
    deck = section(data, "deck", errors)
    design = section(data, "design_system", errors)
    typography = section(design, "typography", errors, "design_system")
    rhythm = section(data, "rhythm_policy", errors)
    router = data.get("layout_router") if isinstance(data, dict) and isinstance(data.get("layout_router"), dict) else {}
    canvas_errors, warnings = canvas_remarks(data["canvas"]) if isinstance(data, dict) and "canvas" in data else ([], [])
    errors += canvas_errors
    errors += palette_errors(design.get("palette"))
    if isinstance(data, dict) and "schema_version" in data and data["schema_version"] != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION}, not {data['schema_version']!r}")
    if isinstance(data, dict) and "deck" in data and data["deck"] in (None, {}):
        errors.append("root: deck must be a non-empty mapping (output_mode and the other deck settings)")
    if isinstance(data, dict) and "output_mode" not in deck:
        errors.append("deck.output_mode is required: baked (text drawn into the image) or plate (editable text on top)")

    slides = data.get("slides", []) if isinstance(data, dict) else []
    if not isinstance(slides, list) or not slides:
        errors.append("root: slides must be a non-empty list")
        slides = []

    pages = []
    for index, slide in enumerate(slides, 1):
        where = f"slides[{index}]"
        if not isinstance(slide, dict):
            errors.append(f"{where}: must be a mapping of page fields")
            continue
        for key in ("page", "role", "core_point", "semantic_structure", "layout", "visible_text", "visual", "output"):
            require(slide, key, where, errors)
        notes_errors, notes_warnings = notes_remarks(slide)
        errors += [f"{where}: {remark}" for remark in notes_errors]
        errors += [f"{where}: {remark}" for remark in spacing_remarks(slide, allow, let)]
        warnings += [f"{where}: {remark}" for remark in notes_warnings + slide_remarks(slide, deck.get("output_mode"), router)]
        pages.append(slide.get("page"))
        layout = slide.get("layout")
        layout_id = layout.get("id") if isinstance(layout, dict) else None
        if "layout" in slide and not isinstance(layout, dict):
            errors.append(f"{where}: layout must be a mapping such as {{id: question_focus, variant: ...}}, not {layout!r}")
        elif isinstance(layout, dict) and not layout_id:
            errors.append(f"{where}: layout needs an id")
        elif isinstance(layout, dict) and (not isinstance(layout_id, str) or layout_id not in ALLOWED_LAYOUTS):
            errors.append(f"{where}: unsupported layout id {layout_id}")
        output = slide.get("output")
        if "output" in slide and (not isinstance(output, str) or not output.strip()):
            errors.append(f"{where}: output must be a file path written as text, not {output!r}")
        elif isinstance(output, str) and Path(output).suffix.lower() not in IMAGE_SUFFIXES:
            errors.append(f"{where}: output {output!r} must be an image file ({', '.join(sorted(IMAGE_SUFFIXES))})")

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
    if expected is not None and (isinstance(expected, bool) or not isinstance(expected, int)):
        errors.append(f"deck.slide_count must be an integer, not {expected!r}")
    elif expected is not None and expected != len(slides):
        errors.append(f"deck.slide_count={expected}, but slides has {len(slides)} entries")

    if not any(token in str(typography.get("font_feel", "")).lower() for token in ("圓", "round")):
        errors.append("design_system.typography.font_feel must require rounded typography")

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
    for slide in slides:
        layout = slide.get("layout") if isinstance(slide, dict) else None
        layout_id = layout.get("id") if isinstance(layout, dict) and isinstance(layout.get("id"), str) else None
        run = run + 1 if layout_id is not None and layout_id == previous else 1
        previous = layout_id
        if run > limit:   # layout_id is not None here, so slide is a mapping
            errors.append(f"page {slide.get('page')}: layout {layout_id} repeats more than {limit} times in a row")

    if deck.get("output_mode") == "baked":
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
    for remark in warnings + doubtful_values(path):
        print(f"WARN {remark}")
    if errors:
        print("INVALID")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"VALID: {path} ({len(slides)} slides)")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):   # a console that cannot show a character still gets the line number
        sys.stdout.reconfigure(errors="backslashreplace")
    sys.exit(main())

AGENT_LAZYPACK_YAML_IMAGE_DECK_SCRIPTS_VALIDATE_SPEC_PY_95CCEC28C1

# yaml-image-deck/scripts/verify_images.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts/verify_images.py")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts/verify_images.py" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_SCRIPTS_VERIFY_IMAGES_PY_D0F52176BC'
#!/usr/bin/env python3
"""Check the generated slide images against spec.yaml before packaging: exit 0 VALID, 1 INVALID.

Source: mathruffian-dot/yaml-image-deck scripts/verify_images.py (commit 8fd0e1e, MIT License,
Copyright (c) 2026 三師爸 Sense Bar; full text in the skill folder's LICENSE).
The checks live in image_deck_checks.py, which soil-image-deck carries too; its head lists what stops a deck and what is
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
AGENT_LAZYPACK_YAML_IMAGE_DECK_SCRIPTS_VERIFY_IMAGES_PY_D0F52176BC

# yaml-image-deck/scripts/whole_picture.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts/whole_picture.py")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts/whole_picture.py" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_SCRIPTS_WHOLE_PICTURE_PY_084EB5757E'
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
AGENT_LAZYPACK_YAML_IMAGE_DECK_SCRIPTS_WHOLE_PICTURE_PY_084EB5757E

# yaml-image-deck/tests/test_fix7.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/tests/test_fix7.py")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/tests/test_fix7.py" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_TESTS_TEST_FIX7_PY_F18D0ACC22'
#!/usr/bin/env python3
"""第三輪複驗（2027-01-02）的修正：A1 visible_text 裡的檔名不拆開。"""
import importlib.util
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "image_deck_checks.py"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SCRIPT.parent))
_spec = importlib.util.spec_from_file_location("yaml_image_deck_fix7", SCRIPT)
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
AGENT_LAZYPACK_YAML_IMAGE_DECK_TESTS_TEST_FIX7_PY_F18D0ACC22

# yaml-image-deck/tests/test_image_deck_checks.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/tests/test_image_deck_checks.py")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/tests/test_image_deck_checks.py" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_TESTS_TEST_IMAGE_DECK_CHECKS_PY_99150ED043'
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
AGENT_LAZYPACK_YAML_IMAGE_DECK_TESTS_TEST_IMAGE_DECK_CHECKS_PY_99150ED043

# yaml-image-deck/tests/test_scripts.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/tests/test_scripts.py")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/tests/test_scripts.py" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_TESTS_TEST_SCRIPTS_PY_77D9A7B274'
"""Tests for the yaml-image-deck scripts: python3 -m unittest discover -s tests (needs PyYAML and Pillow).
What it shares with soil-image-deck is tested in test_image_deck_checks.py.

Packing is soil-image-deck's pack_pptx.py; the last test checks that it accepts this skill's spec
when soil-image-deck sits next to this skill and python-pptx is installed.
"""
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml
from PIL import Image

SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
PACK_PATH = SKILL.parent / "soil-image-deck" / "scripts" / "pack_pptx.py"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


VALIDATE = load(SCRIPTS / "validate_spec.py", "yaml_validate_spec")
VERIFY = load(SCRIPTS / "verify_images.py", "yaml_verify_images")
try:
    import pptx  # noqa: F401
    PACK = load(PACK_PATH, "soil_pack_pptx") if PACK_PATH.is_file() else None
except ImportError:
    PACK = None


def write_record(image, refs=()):
    """A minimal ai-image-record-v1 sidecar like image-generator writes (only the fields read here)."""
    def digest(path):
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()
    record = {"schema": "ai-image-record-v1", "image": image.name, "sha256": digest(image),
              "references": [{"file": Path(ref).name, "sha256": digest(ref)} for ref in refs]}
    Path(f"{image}.ai.json").write_text(json.dumps(record), encoding="utf-8")


def quiet(function, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        result = function(*args, **kwargs)
    return result, out.getvalue()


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


class YamlDeckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.images = self.root / "slides" / "images"
        self.images.mkdir(parents=True)
        self.spec = yaml.safe_load((SKILL / "assets" / "spec-template.yaml").read_text(encoding="utf-8"))
        for page in (1, 2, 3):
            image = Image.new("RGB", (640, 360), (30 * page, 90, 140))
            image.paste((250, 250, 250), (20, 20, 120, 60))
            image.save(self.images / f"page_{page:02d}.png")
        sample = self.images / "page_02.png"  # the template's style_reference
        write_record(sample)
        for page in (1, 3):
            write_record(self.images / f"page_{page:02d}.png", [sample])

    def write(self, spec=None):
        path = self.root / "spec.yaml"
        path.write_text(yaml.safe_dump(spec or self.spec, allow_unicode=True), encoding="utf-8")
        return path

    def validate(self, spec):
        return quiet(VALIDATE.main, ["--spec", str(self.write(spec))])

    def test_template_is_valid(self):
        self.assertEqual(self.validate(self.spec)[0], 0)

    # 2026-12-26: broken YAML used to end in a traceback
    def test_unreadable_spec_names_the_line_to_fix(self):
        path = self.root / "broken.yaml"
        for data, wanted in broken_specs(SKILL / "assets" / "spec-template.yaml"):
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
        template = (SKILL / "assets" / "spec-template.yaml").read_text(encoding="utf-8")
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
        template = (SKILL / "assets" / "spec-template.yaml").read_text(encoding="utf-8")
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
        template = (SKILL / "assets" / "spec-template.yaml").read_text(encoding="utf-8")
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

    def test_plate_needs_overlay_blocks(self):
        spec = copy.deepcopy(self.spec)
        spec["deck"]["output_mode"] = "plate"
        code, out = self.validate(spec)
        self.assertEqual(code, 1)
        self.assertIn("overlay_blocks", out)

    # 2026-12-26: the same answers as soil-image-deck's validator
    def test_output_mode_must_be_written(self):
        def without(spec):
            del spec["deck"]["output_mode"]

        def overlay(spec):
            for slide in spec["slides"]:
                slide["overlay_blocks"] = [{"type": "title", "text": "標題", "x": 1, "y": 1, "w": 5, "h": 1}]

        for change, words in (((without,), "deck.output_mode is required"),
                              ((without, overlay), "deck.output_mode is required"),
                              ((overlay,), "baked pages cannot carry overlay_blocks"),
                              ((lambda spec: spec.update(deck=None),), "deck must be a non-empty mapping"),
                              ((lambda spec: spec.update(deck={}),), "deck.output_mode is required")):
            with self.subTest(words=words):
                spec = copy.deepcopy(self.spec)
                for one in change:
                    one(spec)
                code, out = self.validate(spec)
                self.assertEqual(code, 1, out)
                self.assertIn(words, out)

    def test_only_the_page_that_carries_overlay_text_is_named(self):
        for page in (1, 3):
            spec = copy.deepcopy(self.spec)
            spec["slides"][page - 1]["overlay_blocks"] = [{"type": "title", "text": "標題"}]
            code, out = self.validate(spec)
            self.assertEqual((code, out.count("baked pages cannot carry")), (1, 1), out)
            self.assertIn(f"page {page}: baked", out)
        spec = copy.deepcopy(self.spec)
        for slide in spec["slides"]:
            slide["overlay_blocks"] = []   # as the packer: nothing to lose
        self.assertEqual(self.validate(spec)[0], 0)

    def test_what_the_packer_refuses_is_refused_before_any_image_is_made(self):
        def first(**fields):
            return lambda spec: spec["slides"][0].update(fields)

        for change, words in ((first(output=None), "output must be a file path"), (first(output=5), "output must be a file path"),
                              (first(output=["a.png"]), "output must be a file path"), (first(output="  "), "output must be a file path"),
                              (first(output="slides/images/page_01"), "must be an image file"),
                              (first(layout="cover_hero"), "layout must be a mapping"), (first(layout={}), "layout needs an id"),
                              (first(layout={"id": ["cover_hero"]}), "unsupported layout id"),
                              (first(layout={"id": "no_such"}), "unsupported layout id"),
                              (first(page=[1]), "page must be a number"), (first(page={"n": 1}), "page must be a number"),
                              (lambda spec: spec.update(schema_version="v9"), "schema_version must be yaml_image_deck_v1"),
                              (lambda spec: spec["deck"].update(slide_count="3"), "slide_count must be an integer"),
                              (lambda spec: spec["slides"].__setitem__(1, "page two"), "slides[2]: must be a mapping")):
            with self.subTest(words=words):
                spec = copy.deepcopy(self.spec)
                change(spec)
                code, out = self.validate(spec)
                self.assertEqual(code, 1, out)
                self.assertIn(words, out)

    def test_a_section_of_the_wrong_type_is_named(self):
        for change, words in ((lambda s: s.update(deck="baked"), "deck must be a mapping, not str"),
                              (lambda s: s["deck"].update(output_mode=["baked"]), "deck.output_mode must be one of"),
                              (lambda s: s["deck"].update(output_mode=None), "deck.output_mode must be one of"),
                              (lambda s: s.update(design_system=["x"]), "design_system must be a mapping, not list"),
                              (lambda s: s["design_system"].update(typography="圓"), "typography must be a mapping"),
                              (lambda s: s.update(rhythm_policy=2), "rhythm_policy must be a mapping, not int")):
            with self.subTest(words=words):
                spec = copy.deepcopy(self.spec)
                change(spec)
                code, out = self.validate(spec)
                self.assertEqual(code, 1, out)
                self.assertIn(words, out)
        path = self.root / "list.yaml"
        path.write_text("- not a spec\n", encoding="utf-8")
        code, out = quiet(VALIDATE.main, ["--spec", str(path)])
        self.assertEqual(code, 1)
        self.assertIn("root: missing deck", out)

    @unittest.skipUnless((SKILL.parent / "soil-image-deck/scripts/validate_spec.py").is_file(), "needs soil-image-deck next door")
    def test_both_validators_say_the_same_about_output_mode(self):
        theirs = (SKILL.parent / "soil-image-deck/scripts/validate_spec.py").read_text(encoding="utf-8")
        mine = (SCRIPTS / "validate_spec.py").read_text(encoding="utf-8")
        for words in ("deck.output_mode is required: baked (text drawn into the image) or plate (editable text on top)",
                      "root: deck must be a non-empty mapping (output_mode and the other deck settings)",
                      "baked pages cannot carry overlay_blocks (pack_pptx.py refuses "):
            self.assertIn(words, theirs)
            self.assertIn(words, mine)

    def test_repeated_layout_and_duplicate_output_fail(self):
        spec = copy.deepcopy(self.spec)
        for slide in spec["slides"]:
            slide["layout"] = {"id": "cover_hero", "variant": "x"}
        spec["slides"][1]["output"] = spec["slides"][0]["output"]
        code, out = self.validate(spec)
        self.assertEqual(code, 1)
        self.assertIn("repeats", out)
        self.assertIn("unique", out)

    def test_golden_sample_needs_reference(self):
        spec = copy.deepcopy(self.spec)
        spec["design_system"]["style_reference"] = ""
        self.assertEqual(self.validate(spec)[0], 1)

    def test_verify_reports_leftovers(self):
        Image.new("RGB", (640, 360)).save(self.images / "page_01_old.png")
        code, out = quiet(VERIFY.main, ["--spec", str(self.write()), "--images-dir", str(self.images)])
        self.assertEqual(code, 1)
        self.assertIn("extra page_01_old.png", out)
        (self.images / "page_01_old.png").unlink()
        self.assertEqual(quiet(VERIFY.main, ["--spec", str(self.write()), "--images-dir", str(self.images)])[0], 0)

    def verify(self, *extra, spec=None):
        return quiet(VERIFY.main, ["--spec", str(self.write(spec)), "--images-dir", str(self.images), "--no-ocr", *extra])

    def test_verify_checks_golden_sample_records(self):
        code, out = self.verify()
        self.assertEqual(code, 0, out)
        self.assertIn("drawn with it", out)
        write_record(self.images / "page_03.png")  # drawn without the sample
        code, out = self.verify()
        self.assertEqual(code, 1)
        self.assertIn("page_03.png: the golden sample page_02.png was not attached", out)
        code, out = self.verify("--allow-missing-style-ref")
        self.assertEqual(code, 0, out)
        self.assertIn("WARN", out)
        (self.images / "page_01.png.ai.json").unlink()
        code, out = self.verify()
        self.assertIn("page_01.png: no AI image record", out)
        spec = copy.deepcopy(self.spec)
        spec["deck"]["style_lock"] = "none"
        self.assertEqual(self.verify(spec=spec)[0], 0)

    def test_verify_reports_stale_record_and_older_sample(self):
        Image.new("RGB", (640, 360), "blue").save(self.images / "page_03.png")  # redrawn, record not rewritten
        code, out = self.verify()
        self.assertEqual(code, 1)
        self.assertIn("page_03.png: the record is stale", out)
        write_record(self.images / "page_03.png", [self.images / "page_02.png"])
        Image.new("RGB", (640, 360), "red").save(self.images / "page_02.png")  # sample redrawn afterwards
        write_record(self.images / "page_02.png")
        code, out = self.verify()
        self.assertEqual(code, 1)
        self.assertIn("older version of the golden sample", out)

    # final review #7, #10, #11
    def test_verify_duplicate_sample_and_malformed_spec(self):
        (self.images / "page_03.png").write_bytes((self.images / "page_02.png").read_bytes())
        code, out = self.verify()
        self.assertEqual(code, 1)
        self.assertIn("page_03.png: the golden sample page_02.png itself was saved as this page", out)
        listed = self.root / "list.yaml"
        listed.write_text("- a\n", encoding="utf-8")
        code, out = quiet(VERIFY.main, ["--spec", str(listed), "--images-dir", str(self.images)])
        self.assertEqual(code, 1)
        self.assertIn("is not a YAML mapping", out)
        spec = copy.deepcopy(self.spec)
        spec["slides"][0]["output"] = None
        code, out = self.verify(spec=spec)
        self.assertEqual(code, 1)
        self.assertIn("slides[1]: output must be a file path written as text", out)

    @unittest.skipUnless(PACK, "needs soil-image-deck next to this skill and python-pptx (python-tools-python)")
    def test_soil_packer_accepts_this_schema_in_plate_mode(self):
        spec = copy.deepcopy(self.spec)
        spec["deck"]["output_mode"] = "plate"
        for slide in spec["slides"]:
            slide["overlay_blocks"] = [{"type": "title", "text": "標題", "x": 0.8, "y": 0.5, "w": 11.5, "h": 1.8},
                                       {"type": "body", "text": "一句說明", "x": 0.8, "y": 2.6, "w": 6, "h": 0.8}]
        self.assertEqual(self.validate(spec)[0], 0)
        self.assertEqual(spec["schema_version"], "yaml_image_deck_v1")
        out = self.root / "plate.pptx"
        quiet(PACK.pack_plate, self.images, out, spec, families=[["Yuanti TC", "圓體-繁"]],
              coverage=lambda font: None, ratio_of=lambda font: 1.25)
        from pptx import Presentation
        slides = list(Presentation(str(out)).slides)
        self.assertEqual(len(slides), 3)
        self.assertIn("標題", [shape.text_frame.text for shape in slides[0].shapes if shape.has_text_frame])

    @unittest.skipUnless(PACK, "needs soil-image-deck next to this skill and python-pptx (python-tools-python)")
    def test_soil_packer_accepts_this_schema(self):
        out = self.root / "deck.pptx"
        Image.new("RGB", (640, 360)).save(self.images / "page_02_bad.png")
        quiet(PACK.pack_baked, self.images, out, self.spec)
        from pptx import Presentation
        self.assertEqual(len(Presentation(str(out)).slides), 3)

    # 2026-12-28
    def edited(self, change):
        spec = copy.deepcopy(self.spec)
        change(spec)
        return self.validate(spec)

    def test_an_empty_field_is_a_reminder(self):   # it may be a note to oneself such as "visual: #待補"
        for key in ("role", "core_point", "semantic_structure", "visual"):
            for value, warned in (("", 1), ("  ", 1), (None, 1), ({}, 1), ([], 1), ({"brief": ""}, 1), ({"brief": "三層玻璃"}, 0), (False, 0)):
                code, out = self.edited(lambda s: s["slides"][1].update({key: value}))
                self.assertEqual((code, out.count(f"WARN slides[2]: {key} is empty")), (0, warned), (key, value))

    def test_what_looks_unlike_the_plan_is_a_reminder(self):
        self.assertNotIn("WARN", self.validate(self.spec)[1])   # the template itself is quiet

        def page(**fields):
            return lambda s: s["slides"][1].update(fields)

        def plate(s):
            s["deck"]["output_mode"] = "plate"
            for slide in s["slides"]:
                slide["overlay_blocks"] = [{"type": "title", "text": "設計先有\n語法 三層一起工作"}, {"type": "body", "text": "骨架、版型"}]

        for change, wanted in (
                (lambda s: s["canvas"].pop("safe_area_pct"), ["canvas.safe_area_pct should give"]),
                (lambda s: s.update(layout_router=[{"focus": "cover_hero"}]), []),
                (page(visible_text={}), ["slides[2]: visible_text is empty"]),
                (page(visible_text={"title": False}), ["is read as False, not as a word for the slide"]),
                (page(visible_text={"title": "一二三四五六七八九十", "body": "一二三四五六七八九十，A！"}), ["slides[2]: 20.5 characters to draw"]),
                (page(visible_text={"title": "一二三四五六七八九十", "body": "一二三四五六七八九十，！"}), []),
                (plate, ["slides[2]: no overlay block carries these words of visible_text: 內容;", "slides[3]: no overlay block carries these words of visible_text: 一致但不重複;"]),
                (lambda s: (plate(s), s["slides"][1].update(visible_text="骨架\n三層一起工作"), s["slides"][2].update(visible_text="語法")), []),
                (page(semantic_structure="sequence"), ["slides[2]: layout relationship_map does not show the relationship sequence"]),
                (lambda s: (s["layout_router"].update(sequence="relationship_map"), s["slides"][1].update(semantic_structure="sequence")), []),
                (page(semantic_structure="自訂關係"), []),
                (page(semantic_structure="sequence", layout={"id": "process_timeline"}, visible_text={"steps": list("一二三四五六")}), ["slides[2]: layout process_timeline holds at most 5 items, visible_text lists 6"]),
                (page(semantic_structure="sequence", layout={"id": "process_timeline"}, visible_text={"steps": list("一二三四五")}), [])):
            code, out = self.edited(change)
            self.assertEqual(code, 0, out)
            warned = [line for line in out.splitlines() if line.startswith("WARN")]
            self.assertEqual(len(warned), len(wanted), out)
            for line, words in zip(warned, wanted):
                self.assertIn(words, line)

    def test_the_layout_tables_match_the_reference(self):
        import re
        listed = {}
        for line in (SKILL / "references" / "layout-library.md").read_text(encoding="utf-8").splitlines():
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if len(cells) == 3 and "`" in cells[1]:
                listed[cells[0]] = set(re.findall(r"`(\w+)`", cells[1]))
        self.assertEqual(listed, VALIDATE.LAYOUTS_FOR)
        self.assertEqual(set().union(*listed.values()), VALIDATE.ALLOWED_LAYOUTS)
        theirs = SKILL.parent / "soil-image-deck" / "scripts" / "validate_spec.py"
        if theirs.is_file():
            soil = load(theirs, "soil_validate_spec")
            self.assertEqual(soil.BAKED_TEXT_LIMIT, VALIDATE.BAKED_TEXT_LIMIT)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_YAML_IMAGE_DECK_TESTS_TEST_SCRIPTS_PY_77D9A7B274

# yaml-image-deck/tests/test_spacing_core.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/tests/test_spacing_core.py")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/tests/test_spacing_core.py" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_TESTS_TEST_SPACING_CORE_PY_CD0A062751'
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
AGENT_LAZYPACK_YAML_IMAGE_DECK_TESTS_TEST_SPACING_CORE_PY_CD0A062751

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
  printf '%s\n' "yaml-image-deck：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "yaml-image-deck：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "yaml-image-deck：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "yaml-image-deck：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/yaml-image-deck/SKILL.md" && echo "yaml-image-deck installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
