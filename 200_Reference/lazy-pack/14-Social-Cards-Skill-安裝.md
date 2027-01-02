# 14-Social-Cards-Skill-安裝

> 自含式 Skill 安裝文件：用本文文末「內建 Skill 完整安裝內容」建立 `{{SYNC_ROOT}}/skills/social-cards/`，再照下面裝執行環境與字型。
> 用途：把文章、筆記、網址或文字做成社群 PNG 圖卡（IG 4:5、1:1），Codex、Claude、AntiGravity 共用。
> 2026-11-28 改版：截圖前會檢查文字溢出、圖片裁切、沒換掉的佔位字與帳號，有問題整批不匯出；字型改成離線載入並確認真的用上；Playwright 套件改放本機資料區，技能資料夾不再放 `node_modules`。

## 來源與授權

- 原作者：Raymond Hou／雷蒙；素材來源頁：`https://cc.lifehacker.tw`
- 原始授權：CC BY-NC-SA 4.0（個人使用、學習、分享自由，禁止商業用途）。
- 本檔與技能是上述內容的衍生作品，依 ShareAlike 條款同以 CC BY-NC-SA 4.0 釋出；再散布時保留署名、維持非商業用途、以相同授權釋出。
- 取用範圍：只取授權變更前的 CC 版本（本地整合 snapshot `b2cd801`）；原始 repo 目前已無法取得，本技能之後的改動都是本地改寫。
- 內附字型：Inter、Noto Sans TC，皆為 SIL Open Font License 1.1，授權檔在 `assets/fonts/`。

## 安裝

1. 用文末「內建 Skill 完整安裝內容」建立技能資料夾。
2. 補 Noto Sans TC 的四個字重（共約 23MB，不內嵌在本文，從官方 noto-cjk 取得）：

```bash
F="{{SYNC_ROOT}}/skills/social-cards/assets/fonts"
for w in Regular Medium Bold Black; do
  curl -fL -o "$F/NotoSansTC-$w.otf" "https://github.com/notofonts/noto-cjk/raw/main/Sans/SubsetOTF/TC/NotoSansTC-$w.otf"
done
```

3. 裝執行環境（Node.js 22 以上）：Playwright 套件裝到本機資料區 `$AGENT_DATA_HOME/social-cards`（沒設時是 `~/.local/share/agent-tools/social-cards`），不放進技能資料夾，也不放 Google Drive。

```bash
node "{{SYNC_ROOT}}/skills/social-cards/scripts/setup-runtime.mjs"
node "{{SYNC_ROOT}}/skills/social-cards/scripts/setup-runtime.mjs" --dry-run
```

第一行從 npm 裝最新版 playwright 套件（約 15MB），不下載瀏覽器；第二行加 `--dry-run`，只看會做什麼、不安裝。

截圖用的瀏覽器依序找：`SOCIAL_CARDS_BROWSER` 指定的路徑、Playwright 共用快取裡版本相符的 Chromium、這台已安裝的 Chrome／Edge／Chromium；都沒有才停下說明，不會自動下載。

4. 對 Codex、Claude、AntiGravity 分別重載 skill 清單。

## 驗證

```bash
S="{{SYNC_ROOT}}/skills/social-cards"
test -f "$S/SKILL.md" && echo "SKILL.md ok"
for w in Regular Medium Bold Black; do test -f "$S/assets/fonts/NotoSansTC-$w.otf" || echo "缺 NotoSansTC-$w.otf"; done; echo "fonts checked"
test -d "${AGENT_DATA_HOME:-$HOME/.local/share/agent-tools}/social-cards/node_modules/playwright" && echo "runtime ok"
cd "$S" && node --test tests/
```

測試會實際匯出一組卡片，並確認做壞的卡片（字溢出、圖被裁、佔位字沒換、帳號不符、字型沒載入）都被擋下、沒有產出 PNG。

## 使用方式

安裝後用下列任一方式觸發：`$social-cards`、「Social Cards」、「做圖卡」、「幫我做 IG 圖」、「把這篇做成圖卡」，或 `/cards` 加一段文字、網址或 Markdown 檔路徑。流程是：收集內容、確認尺寸、確認帳號（`--handle` 或 `.handle` 檔）、拆卡、產生預覽、等待修改、確認後匯出 PNG。

更新提醒（2027-01-02）：輸出位置有同名的 PNG、而且不是這個技能產生的，匯出會停下、不蓋掉它；更新前匯出的舊成品沒有標記，第一次重匯也會停，先把舊圖移走或換資料夾。一個 HTML 只放一張 `.card`。截斷的圖片、字型裡沒有的字（方框）也會被擋下。

## 踩坑紀錄

1. **不要把技能放在專案的 `000_Agent/skills`**：三 Agent 共用的主版本是 `{{SYNC_ROOT}}/skills/social-cards`；只有單一專案自用的卡片流程才放專案本地。
2. **`/cards` 不是 Codex 的 slash command**：在 Codex 只是使用者可能輸入的觸發文字；顯式呼叫用 `$social-cards`。
3. **`npm install` 遇到 `.npm/_cacache` 權限錯誤**：不要改全域 npm 權限，先用暫存 cache 重跑：`NPM_CONFIG_CACHE=/private/tmp/npm-cache node .../setup-runtime.mjs`。
4. **不要把 Chromium 裝進技能資料夾**：不要設 `PLAYWRIGHT_BROWSERS_PATH=0`，那會把幾百 MB 的瀏覽器灌進 `node_modules`；用這台已有的 Chrome 或 Playwright 的共用快取即可。
5. **範本裡的帳號與佔位字一定要換**：範本預設是 `@yourhandle`、「標題標題」「內文內文」；沒換掉時截圖會被擋下。
6. **字型沒載入會悄悄換字型**：截圖前會用瀏覽器實際算繪的字型逐一核對，有字退回系統字就停下並印出 `fonts_used=… missing=… substitutes=…`。
7. **修改全域 skill 後要重啟或開新對話**：三 Agent 不一定會在同一個對話立刻載入新的 skill metadata。

## 最終檢查清單

- [ ] `{{SYNC_ROOT}}/skills/social-cards/SKILL.md` 存在，`name` 是 `social-cards`。
- [ ] `assets/fonts/` 有 Inter（6 個 woff2）、Noto Sans TC（Regular、Medium、Bold、Black）與兩份 OFL 授權檔。
- [ ] 本機資料區有 `social-cards/node_modules/playwright`，技能資料夾裡沒有 `node_modules`。
- [ ] `node --test tests/` 全部通過。
- [ ] Codex、Claude、AntiGravity 重載後，用 `social-cards`、「Social Cards」或「做圖卡」都可觸發。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`social-cards`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- social-cards ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "social-cards：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "social-cards：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/social-cards"
lazypack_backup=""
lazypack_shipped='SKILL.md
assets/blue-dark/content-image.html
assets/blue-dark/content-text.html
assets/blue-dark/cover.html
assets/blue-dark/cta.html
assets/brand-dark/content-image.html
assets/brand-dark/content-text.html
assets/brand-dark/cover.html
assets/brand-dark/cta.html
assets/brand-light/content-image.html
assets/brand-light/content-text.html
assets/brand-light/cover.html
assets/brand-light/cta.html
assets/fonts/NotoSansTC-Black.otf
assets/fonts/NotoSansTC-Bold.otf
assets/fonts/NotoSansTC-Medium.otf
assets/fonts/NotoSansTC-Regular.otf
assets/fonts/OFL-Inter.txt
assets/fonts/OFL-NotoSansTC.txt
assets/fonts/inter-latin-400-normal.woff2
assets/fonts/inter-latin-500-normal.woff2
assets/fonts/inter-latin-600-normal.woff2
assets/fonts/inter-latin-700-normal.woff2
assets/fonts/inter-latin-800-normal.woff2
assets/fonts/inter-latin-900-normal.woff2
assets/orange-light/content-image.html
assets/orange-light/content-text.html
assets/orange-light/cover.html
assets/orange-light/cta.html
package-lock.json
package.json
preview-all.html
references/check-limits.md
references/source-adaptation.md
references/upstream-readme.md
scripts/card_checks.mjs
scripts/card_fonts.mjs
scripts/fonts.mjs
scripts/image_files.mjs
scripts/png_mark.mjs
scripts/runtime.mjs
scripts/screenshot.mjs
scripts/setup-runtime.mjs
tests/card_checks.test.mjs
tests/image_files.test.mjs
tests/png_mark.test.mjs
tests/screenshot.integration.test.mjs
tests/spacing-core.test.mjs'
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
    printf '%s\n' "social-cards：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/social-cards.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "social-cards：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/social-cards.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "social-cards：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "social-cards：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "social-cards：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/social-cards"
# social-cards/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/social-cards/SKILL.md" <<'AGENT_LAZYPACK_SOCIAL_CARDS_SKILL_MD_0E95F5A366'
---
name: social-cards
description: "觸發：Social Cards、$social-cards、做圖卡、幫我做 IG 圖、IG 圖卡、輪播貼文、/cards。把文章、筆記、網址或文字轉成品牌風格的社群 PNG 圖卡。"
metadata:
  short-description: Social Cards
  version: "0.3.7"
  last-updated: "2027-01-02"
---

# Social Cards

把文章、筆記、網址或貼上的文字轉成品牌一致的社群圖卡。顏色與字型先照下一節的順序；沒有個人風格檔、使用者也沒指定時，預設用上游 `orange-light` / `blue-dark` 兩套模板；本機仍保留 Pantone 285C 版 `brand-light` / `brand-dark` 作為相容模板。

## 個人風格優先序

- 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
- 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。
- 卡上給人看的字，中文和英文、數字之間留一個半形空白（「用 AI 做圖卡」「第 3 步」），全形標點旁邊不留；帳號、主題標籤、網址照原樣。截圖前檢查遇到漏掉的會擋下整批：自己寫的字加 `--fix-spacing` 自動補；使用者逐字給的標題、引文與文案不改，先在那個元素加 `data-verbatim`（或 `data-spacing-ignore`）（檢查會列出標了幾個、在第幾行；標在 `<html>`、`<body>`、`<main>` 或包住大半頁文字的外層會擋）再跑補空白，分不清是誰寫的就不自動補、把列出的片段拿去問；確定要留的用 `--allow-spacing <片段> <理由>` 放行並在回報寫明。細節見 `references/check-limits.md`。

## Trigger Phrases

- 「做圖卡」
- `$social-cards`
- 「/cards」
- 「Social Cards」
- 「幫我做 IG 圖」
- 「社群圖卡」
- 「把這篇做成圖卡」
- 「手寫混搭數位風格」
- 使用者提供文章、Markdown、網址或段落，並要求轉成 IG / Threads / X 可用圖卡

## Assets

模板 HTML 在本 skill 的 `assets/` 子資料夾：

- `assets/blue-dark/cover.html`
- `assets/blue-dark/content-text.html`
- `assets/blue-dark/content-image.html`
- `assets/blue-dark/cta.html`
- `assets/orange-light/cover.html`
- `assets/orange-light/content-text.html`
- `assets/orange-light/content-image.html`
- `assets/orange-light/cta.html`

相容模板：

- `assets/brand-dark/cover.html`
- `assets/brand-dark/content-text.html`
- `assets/brand-dark/content-image.html`
- `assets/brand-dark/cta.html`
- `assets/brand-light/cover.html`
- `assets/brand-light/content-text.html`
- `assets/brand-light/content-image.html`
- `assets/brand-light/cta.html`

截圖與檢查：`scripts/screenshot.mjs`（判斷邏輯在 `scripts/card_checks.mjs`，逐段查字型在 `scripts/card_fonts.mjs`，圖片檔有沒有截斷在 `scripts/image_files.mjs`，成品標記在 `scripts/png_mark.mjs`，字型清單在 `scripts/fonts.mjs`，執行環境與瀏覽器選擇在 `scripts/runtime.mjs`）

執行環境安裝：`scripts/setup-runtime.mjs`

全版型預覽：`preview-all.html`（把 16 個模板排在同一頁，選版型時用瀏覽器打開看；不參與匯出）

內附字型：`assets/fonts/`（Inter 400–900、Noto Sans TC 400／500／700／900，SIL OFL 1.1，授權檔 `OFL-*.txt`）

測試：`tests/`（`node --test tests/`）

來源、授權署名與本機修改：`references/source-adaptation.md`

上游說明改寫摘要：`references/upstream-readme.md`

## Optional Style Presets

### 手寫混搭數位風格

Only apply this preset when the user explicitly says `手寫混搭數位風格`. Do not make it the default for ordinary Social Cards requests.

- 主標題使用精確、清楚、偏粗黑體的中文，優先確保可讀性與資訊層級。
- 在主標題旁邊或下方加入短英文手寫感裝飾語，例如 1-4 個單字的 mood phrase；它是氛圍元素，不承載主要資訊。
- 手寫英文可以稍微傾斜、錯位或不規則排列，但不得干擾中文標題、內文、頁碼或 CTA。
- 手寫英文用的字型要本機有安裝或放進 `assets/fonts/`，否則截圖前檢查會因退回系統字而停下；它若刻意疊在留白或裝飾上，元素加 `data-allow-overlap`，但不可蓋住中文標題、內文或帳號。
- 背景維持簡潔，可用深色或淺色；讓「工整黑體中文 x 手寫英文」成為視覺焦點。
- 版面可以有數位感的留白、細線、框線、格線或輕微 UI 感元素，但避免過度裝飾。
- 若使用者沒有指定英文短語，依內容產生簡短氛圍詞，例如 `learn better`, `make it clear`, `tiny steps`, `focus mode`。

## Workflow

1. 收集內容來源：貼文、網址、Markdown 檔案路徑或使用者直接貼上的文字。
2. 若來源是網址，優先使用可用的網頁讀取工具擷取主要內容；若來源是本機檔案，先讀檔再整理。
   - 內容是使用者自己的觀點（心得、主張、經驗談），而來源只有一個題目或幾句話時：先讀 `{{OBSIDIAN_VAULT}}/AGENTS.md`，在筆記庫搜同主題的筆記與已發表內容，觀點取自那裡，並在拆卡規劃列出用到的筆記路徑；讀不到筆記庫或搜不到就照實說，請使用者補觀點，不替他編。
3. 輸出比例：現有 16 個模板都是 `4:5`（1080 x 1350）。使用者要 `1:1`（1080 x 1080）時，先說明要另做模板（把 `.card` 高度改成 1080、重排版位），做好後匯出時加 `--size 1:1`；不要直接把 4:5 模板截成正方形。
4. 決定風格，照〈個人風格優先序〉由上往下，前面有答案就不再問後面的：
   - 使用者已指定（某套模板、某種顏色、風格庫裡的某個風格）：照做。要從風格庫挑時，`{{SYNC_ROOT}}/knowledge/card-style-library/` 存在才用，做法見 `visual-prompt-kit`；選了就整張照該風格。
   - 沒指定而個人風格檔存在：讀它，版型用 `orange-light`（要深底用 `blue-dark`），把複製出來的卡片 CSS 裡的底色、標題、內文、裝飾線與字型換成檔案裡對應角色的值，範本原檔與版位不動；在拆卡規劃寫明「套用個人風格」，使用者想換再換。換色後打開預覽看字和底色分不分得清，帳號那行範本是半透明的，也要一起換。
   - 兩者都沒有：詢問風格，預設 `orange-light`，也可選 `blue-dark`；若使用者指定 Pantone 285C 品牌版，使用 `brand-light` 或 `brand-dark`；若使用者明確說 `手寫混搭數位風格`，才套用該 optional style preset。
5. 確認社群 handle：若 `100_Todo/projects/social-cards/.handle` 已有，讀出來向使用者確認；沒有就問一次。使用者確認後寫入（一行，例如 `@my_handle`；第一次用時資料夾還不存在，所以先建）：`mkdir -p 100_Todo/projects/social-cards && printf '%s\n' '@my_handle' > 100_Todo/projects/social-cards/.handle`，之後自動帶入，匯出時也拿它比對每張卡。
6. 拆卡並先展示規劃，等使用者確認後才產生預覽：
   - 第 1 張：`cover`
   - 中間：`content-text` 或 `content-image`
   - 最後：`cta`
   - 卡上的字是你濃縮或改寫過的（標題、每張的主張、CTA），展示規劃前照固定順序過兩遍：先套使用者的寫作風格檔（全域規則〈個人風格優先序〉指到的那一份，沒有就跳過），再用 `speak-human-tw` 去掉 AI 腔；風格檔明定要用的詞第二遍不改。順序與衝突怎麼處理見 `personal-style-loop`〈交稿順序〉。使用者逐字給的標題與引文不動。
   - 封面標題、整組的口氣或版型這類他說不出要求、看到才知道的決定：不用問答逼近，先出三四個差很多的小樣（只做封面那一張或只列標題）讓他挑，做法見 `brainstorm/references/quick-interview.md`〈先出小樣再選〉。
7. 產生輸出資料夾：標準四盒專案使用 `100_Todo/projects/social-cards/YYYY-MM-DD-{topic-slug}/`；沒有 `100_Todo/` 時才使用最接近的專案本地輸出資料夾。
8. 讀取對應模板，替換標題、副標題、內文、條列、handle 與圖片（範本沒有頁碼；要加頁碼照〈截圖前檢查〉的 `data-decorative` 規則）。範本的佔位字（`標題標題`、`副標題副標題`、`內文內文`、`@yourhandle`、圖片區的註解）都要換掉；圖片一律用本機絕對路徑，放進 `.image-area` 的 `<img>`，維持模板的 `object-fit: contain`（不裁圖）。一張卡存成一個 HTML 檔，不要把兩張 `.card` 放在同一個檔。網路圖片先下載到輸出資料夾再引用，檔名不要和卡片檔同名（`card-2.html` 會匯出成 `card-2.png`）。
9. 建立 `preview.html` 總覽頁並打開預覽。預覽階段只產生 HTML，不產生 PNG；可先跑 `--check-only` 把溢出、佔位字等問題在預覽階段就抓出來。預覽時瀏覽器用本機已安裝的同名字型，匯出時才換成內附字型，字重可能有細微差異。
10. 依使用者回饋修改單張或整組圖卡。
11. 使用者明確確認「匯出」後，執行：
    `node "{{SYNC_ROOT}}/skills/social-cards/scripts/screenshot.mjs" 100_Todo/projects/social-cards/YYYY-MM-DD-{topic-slug}/`
    腳本先檢查每一張卡（見〈截圖前檢查〉），全部通過才截 2x PNG；任何一張有問題就整批停下、印出哪張哪裡，不產出 PNG。把問題修好（拆卡、縮短文字、換圖或改 handle）再重跑，不要為了過關改掉檢查或把文字縮到看不清。
12. 完成後回報 PNG 資料夾位置與檔名，並附上腳本印出的 `fonts_used=… missing=…` 與 `substitutes=…` 那一行（字型替代要讓使用者知道）。HTML 預設保留供之後修改；使用者要清掉時加 `--clean-html`（移到垃圾桶，不永久刪除）。

## 截圖前檢查（`scripts/screenshot.mjs`）

任一項不符就整批停下，結束碼 1，`RESULT=FAIL`：

- 範本佔位沒換掉：`@yourhandle`、`標題標題`、`副標題副標題`、`內文內文`、`your-screenshot.png`（HTML 註解不算）。
- 帳號和 `--handle` 或 `.handle`（輸出資料夾或上兩層）不同。沒有設定時只檢查佔位字，並提醒寫入 `.handle`。
- 卡片尺寸不是 `--size` 指定的大小；內容比卡片高或寬；文字超出卡片、被有裁切的外框切掉、在自己的框裡被截斷。
- 文字互相重疊、文字壓到圖片或圖片區。刻意疊放的裝飾元素加 `data-allow-overlap` 屬性才略過。
- 圖片沒載入、圖片檔被截斷（PNG、JPEG、GIF、WebP、AVIF 看檔案本身；瀏覽器對這種檔照樣回報成功，畫面只有上面一截；JPEG 只少結尾標記而畫面資料齊全時只提醒）、卡片用到的其他本機圖（CSS 背景、SVG 的 `<image>`、`content:url()`、邊框圖、清單圖、影片封面）不存在或被截斷、用本機檔當 `mask-image`（瀏覽器會擋，整個元素消失，改用漸層或 `data:` 網址）、圖片區是空的、`object-fit: cover` 裁掉超過 1%、`fill` 拉伸變形、圖片超出外框被切掉。
- 內附字型沒載入，或有字退回指定字型以外的系統字型（emoji 字型除外）。逐段文字查，`::before`／`::after`／`::marker` 的字也算；標題裡夾一小段別的字型，只看那一段自己指定的字型。
- 字型裡沒有的字（會變成方框或直接消失），以及任何私用區字元（從 Word、PowerPoint、PDF 複製的項目符號常見）。
- 一個 HTML 檔有兩張以上看得見的 `.card`（只會截第一張；包在卡片裡、class 也叫 `card` 的小元件不算）。
- 卡片引用了網路資源（截圖時網路一律擋下）。
- 中文字緊貼英文字母或數字（逐處列出行號與片段，最多 30 處）：`--fix-spacing` 補上，或照〈個人風格優先序〉最後一條標記、放行。不看的範圍與已知限制見 `references/check-limits.md`。
- 文字的有效字級小於 24px。有效字級看畫面上實際渲染的大小，任何縮放方式都算：`transform`、`scale`、`zoom`（含外層）、SVG `viewBox`、`font-size: 0`，以及 `::before`／`::after` 的字、清單 `::marker` 的符號或編號，和 `::first-line`／`::first-letter` 另設的字級。
- 刻意的小裝飾字（頁碼、符號）在該元素加 `data-decorative`：下限放寬到 16px，但每個元素的字（含它的 `::before`／`::after`／`::marker`，不含空白）不能超過 8 個，整張卡所有 `data-decorative` 合計不能超過 16 個，超過照樣擋。8 字夠放「01 / 05」這類頁碼，16 字是頁碼加幾個符號；再多就是在用小字放內容，拆成好幾段也算進合計。只有 `aria-hidden` 不算豁免。符號必須是內附字型裡有的字，否則字型檢查仍會擋（寫在 `::before` 也一樣）：Noto Sans TC 有 `★ ● ◆ ▲ → ✓ ※ •`，沒有 `✦ ✔ ✕ ✗`。
- 設定了帳號卻找不到看得見的帳號元素（class 含 `handle`）。
- 看不見的元素（自己或祖先 `display: none`、`visibility: hidden`、`opacity: 0`）不檢查字級、溢出與帳號。
- 主標題任一行超過 20 個字，或用 `<br>` 拆行後總共超過 40 個字，只提醒（不擋），請拆行或拆卡。哪些元素算主標題，照下面的命名規則判斷（class 一律用完整單字比對，依 `-`、`_` 分詞，BEM 的 `__` 也一樣；大小寫不分）：
  - 卡片層（不在版位外框裡）：第一個 h1／h2，加上 class 裡有 `title`／`headline` 這個詞的元素（如 `title`、`headline`、`card-title`、`title-main`）。只認第一個 h1／h2，後面的 h1／h2 沒有 title class 就不算。
  - 不算主標題、也不算進主標題字數：副標題與說明（class 帶 `sub`、`subtitle`、`desc`、`description`、`note`、`label`、`caption`、`meta` 這些字，如 `sub-title`、`title-desc`、`title-note`），以及眉標（class 帶 `kicker` 或 `eyebrow`）。眉標若用 h1／h2，一定要加 `kicker` 或 `eyebrow` class，否則它會被當成卡片第一個 h1／h2。`subtle`、`submit` 這種只是字首相同的 class 不受影響。
  - 以最外層的主標題元素計數：包在裡面的強調（如 `span.title-accent`、`em`、`small`）不論 display 都算進同一個標題。
  - 版位外框只看 class 名稱：`title`／`headline` 後面接 `-area`、`-wrap`、`-wrapper`、`-block`、`-box`、`-group`、`-container`、`-section`（如 `title-area`、`title__wrap`、`headline-block`、`card-title-box`）。外框本身不算主標題，改算它裡面的主標題：外框裡所有的 h1／h2（不論是不是卡片第一個），以及 class 有 `title`／`headline` 的元素。外框裡找不到看得見的主標題時，退回把外框本身（扣掉眉標、副標題、說明）當主標題計，所以把長字直接放在 `title-box` 裡一樣會被提醒。h1／h2 一律算標題，不當外框。寫範本時，要包住標題和其他文字的容器就用這些字尾命名。
- 卡片原始碼裡還留著預設範本的主色（`orange-light`、`blue-dark` 各一個，色碼在 `scripts/card_checks.mjs` 的 `TEMPLATE_MAIN_COLORS`），只提醒「還是範本預設色」（不擋、結束碼不變；帶透明度的八碼色碼與 `rgb()`／`rgba()` 寫的同一個顏色也算，所以 `blue-dark` 的光暈要一起換）：個人風格檔有定義就照〈個人風格優先序〉換；使用者當次指定用預設色就不用理會。`brand-*` 是使用者指名才用的，不提醒。
- 另外四種只提醒（不擋、結束碼不變，門檻在 `scripts/card_checks.mjs` 開頭的常數），看到就打開預覽確認：
  - 文字被不透明的色塊蓋住：每段字取幾個點，看上面有沒有不透明度 0.9 以上的色塊（`pointer-events:none` 的也算）。半透明的罩色不算；刻意的在其中一個元素加 `data-allow-overlap`。
  - 字色和底色幾乎相同：對比低於 1.3:1。底是圖片、字有陰影／描邊／漸層填色，或顏色寫法讀不出來時判斷不了，不提醒，所以沒提醒不代表看得清楚。
  - 小圖被放大：`<img>` 在卡片上畫得比原圖大超過 1.5 倍（匯出是 2 倍，成品裡是 3 倍以上）；SVG 不算，CSS 背景圖不查。
  - 只剩一組佔位字：整個元素只寫「標題」「副標題」「內文」「請輸入標題」這類字（或 Title、Heading 1、Lorem ipsum）。
  - 這幾種提醒判斷不了的情況列在 `references/check-limits.md`，沒提醒不代表沒問題。
- 匯出的檔名（`<卡片檔名>.png`）已經有別的檔：正被某張卡當圖用，或不是這支工具匯出的（成品裡有標記，匯出後改過也算別的檔）。不會蓋掉，改名或移走再重跑；0.2.0 以前匯出的舊成品沒有標記，移到垃圾桶就好。
- 加 `--check-only` 只做檢查不產出 PNG。

## 字型

- 依全域字型規則，先用文件指定的字型：模板指定 `Inter` 與 `Noto Sans TC`，兩者都內附在 `assets/fonts/`，截圖時由腳本以本機檔案載入，不連 Google Fonts。
- 模板用到的字重（Inter 400–900、Noto Sans TC 400／500／700／900）都有實檔；卡片改用沒內附的字重時，照 CSS 字重比對落到同字族最接近的字重，腳本在 `substitutes=` 印出來。要加字重時，把 OFL 授權的檔案放進 `assets/fonts/` 並加進 `scripts/fonts.mjs` 的清單。
- 卡片若改用其他字型（個人風格檔指定的手寫字型、手寫混搭風格的英文手寫字）：本機有安裝就照用，CSS 寫英文名、系統登記中文名（或反過來）也認得，腳本會問瀏覽器那個名稱實際畫成哪個字型；認不得的名稱會多印一行提醒；沒有安裝時會退回系統字，檢查會擋下並列出是哪個元素，換成本機有的字型或放進 `assets/fonts/`（只放授權允許再散布的字型，附授權檔）。
- 內附字型檔不在時腳本直接停下並說明補檔來源，不改用系統字或網路字型。

## 執行環境（Playwright 與瀏覽器）

- Playwright 套件**不放技能資料夾**（Google Drive），裝在本機共用資料區 `$AGENT_DATA_HOME/social-cards/`（預設 `~/.local/share/agent-tools/social-cards/`；要換位置設 `SOCIAL_CARDS_RUNTIME`）。三個 Agent 共用這一份。
- 第一次使用或要更新到最新版：`node "{{SYNC_ROOT}}/skills/social-cards/scripts/setup-runtime.mjs"`。**無參數執行就是真的安裝／更新**，它在那個資料夾執行 `npm install playwright@latest`（只下載 npm 套件約 15 MB，不下載瀏覽器）；`--dry-run` 只建資料夾與說明檔；`--help` 只印說明、不做任何事，且要單獨使用，和其他參數並用或有不認得的參數（含空字串）一律報錯、結束碼 2、不安裝。這是下載，第一次跑前先告訴使用者。
- 瀏覽器不另外下載，依序用：`--browser <路徑>` 或 `SOCIAL_CARDS_BROWSER` → Playwright 共用快取（`~/Library/Caches/ms-playwright`）裡版本相符的 Chromium → 這台已安裝的 Google Chrome／Microsoft Edge／Chromium。腳本會印出用了哪一個。匯出固定關掉 GPU 算圖：GPU 偶爾會在字上多出小方塊，成品看不出其他差別。
- 都沒有時腳本停下說明，不自動下載；要下載 Playwright 的 Chromium（約一百多 MB，放本機快取、不進 Google Drive）必須先經使用者同意，再在執行環境資料夾跑 `npx playwright install chromium`。**不要**加 `PLAYWRIGHT_BROWSERS_PATH=0`（會把瀏覽器裝進 node_modules）。
- 技能資料夾裡若還有舊的 `node_modules/`，它已不再被使用（腳本只從執行環境資料夾載入 Playwright），可移到垃圾桶。

## Card Planning Rules

- 標題最多 10 個中文字左右；超過時拆行或拆卡。
- 每張只放一個主張或重點。
- 內文最多 3-4 行。
- 條列最多 4 個，每項不超過 25 字。
- 使用 `手寫混搭數位風格` 時，手寫英文只作為裝飾層，不能取代中文主標題或降低資訊可讀性。
- 提到流程、介面、設定檔、程式碼、前後對照或使用者提供圖片時，優先使用 `content-image`。
- 寧可多拆卡，不要把單張塞滿。
- 圖卡是要公開貼出去的：放進 `content-image` 的截圖與使用者提供的圖，在展示拆卡規劃前逐張看有沒有別人的姓名、帳號、信箱、頭像、訂單編號或內部網址；有就請使用者換成示範資料重截或遮掉，示範資料標「示意」。規則在 `{{SYNC_ROOT}}/knowledge/security-review-checklist.md` 9.2〈公開頁的資料最小化〉最後一項；回報寫逐張看過幾張。
- 文字來源是逐字稿、對話紀錄、問卷回覆或學生作品這類帶著別人個資的素材時，先用 `deid` 換成代號再拆卡；卡上要引用某個人的話，要本人同意。

## Agent Execution Notes

- Shared steps：三個 Agent 讀同一份 `SKILL.md`、同一組模板，用同一支 `scripts/screenshot.mjs` 檢查與匯出、同一個執行環境 `$AGENT_DATA_HOME/social-cards/`；輸出位置、檢查項目與驗收都相同。
- Codex adapter：顯式呼叫用 `$social-cards`（不使用未安裝的 `$cards` 別名）；在終端機跑 `node …/screenshot.mjs`。沙盒若擋下啟動 Chrome 或寫入 `~/.local/share/agent-tools/`，依沙盒規則申請權限後再跑，不改用其他截圖方式繞過檢查。
- Claude adapter：用 Bash 跑同一支腳本；`.handle` 用 Write 或 Bash 寫入；預覽用 `open preview.html` 交給使用者看。
- AntiGravity adapter：用 terminal 跑同一支腳本與 `setup-runtime.mjs`；預覽頁由使用者在瀏覽器打開。
- Fallback：沒有 Node.js 或執行環境裝不起來時，停在 HTML 預覽，說明缺什麼（Node.js、執行環境或瀏覽器）與需要下載什麼、多大，等使用者決定；不改用沒有檢查的截圖方式交付 PNG。
- Verification：必須是**同一次執行**印出的 `RESULT=PASS`，且 PNG 數量等於卡片數、PNG 修改時間在這次匯出之後（檢查失敗時不會清掉上一輪留下的 PNG，腳本會印「先前留下的 PNG」提醒，那些不能當成品）；回報附 `fonts_used=` 那一行；技能有改動時 `node --test tests/` 全過（端到端測試需要執行環境與瀏覽器，沒有時會略過，要註明）。

## Gotchas

- 不要叫 `/cards` slash command 或依賴來源工具專用欄位；`/cards` 只是觸發語。
- 檢查失敗時修內容，不要刪掉 `.card` 的 `overflow: hidden`、把字縮到很小、加 `data-allow-overlap` 或 `data-decorative` 來硬過；`data-allow-overlap` 只給刻意疊放的裝飾，`data-decorative` 只給頁碼與符號。
- 圖片用 `contain` 會留邊，邊色是 `.image-area` 的底色；要滿版就換比例相符的圖，不要改回 `cover`。
- 範本 HTML 在技能 `assets/` 裡，不要直接改範本當成品；複製到輸出資料夾再改。
AGENT_LAZYPACK_SOCIAL_CARDS_SKILL_MD_0E95F5A366

# social-cards/package-lock.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/package-lock.json")"
cat > "{{SYNC_ROOT}}/skills/social-cards/package-lock.json" <<'AGENT_LAZYPACK_SOCIAL_CARDS_PACKAGE_LOCK_JSON_053150B640'
{
  "name": "social-cards",
  "version": "1.0.0",
  "lockfileVersion": 3,
  "requires": true,
  "packages": {
    "": {
      "name": "social-cards",
      "version": "1.0.0",
      "license": "CC-BY-NC-SA-4.0",
      "dependencies": {
        "playwright": "^1.60.0"
      }
    },
    "node_modules/fsevents": {
      "version": "2.3.2",
      "resolved": "https://registry.npmjs.org/fsevents/-/fsevents-2.3.2.tgz",
      "integrity": "sha512-xiqMQR4xAeHTuB9uWm+fFRcIOgKBMiOBP+eXiyT7jsgVCq1bkVygt00oASowB7EdtpOHaaPgKt812P9ab+DDKA==",
      "hasInstallScript": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "darwin"
      ],
      "engines": {
        "node": "^8.16.0 || ^10.6.0 || >=11.0.0"
      }
    },
    "node_modules/playwright": {
      "version": "1.60.0",
      "resolved": "https://registry.npmjs.org/playwright/-/playwright-1.60.0.tgz",
      "integrity": "sha512-hheHdokM8cdqCb0lcE3s+zT4t4W+vvjpGxsZlDnikarzx8tSzMebh3UiFtgqwFwnTnjYQcsyMF8ei2mCO/tpeA==",
      "license": "Apache-2.0",
      "dependencies": {
        "playwright-core": "1.60.0"
      },
      "bin": {
        "playwright": "cli.js"
      },
      "engines": {
        "node": ">=18"
      },
      "optionalDependencies": {
        "fsevents": "2.3.2"
      }
    },
    "node_modules/playwright-core": {
      "version": "1.60.0",
      "resolved": "https://registry.npmjs.org/playwright-core/-/playwright-core-1.60.0.tgz",
      "integrity": "sha512-9bW6zvX/m0lEbgTKJ6YppOKx8H3VOPBMOCFh2irXFOT4BbHgrx5hPjwJYLT40Lu+4qtD36qKc/Hn56StUW57IA==",
      "license": "Apache-2.0",
      "bin": {
        "playwright-core": "cli.js"
      },
      "engines": {
        "node": ">=18"
      }
    }
  }
}
AGENT_LAZYPACK_SOCIAL_CARDS_PACKAGE_LOCK_JSON_053150B640

# social-cards/package.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/package.json")"
cat > "{{SYNC_ROOT}}/skills/social-cards/package.json" <<'AGENT_LAZYPACK_SOCIAL_CARDS_PACKAGE_JSON_7AE45AD102'
{
  "name": "social-cards",
  "version": "1.0.0",
  "description": "Shared Codex, Claude, and AntiGravity skill for social cards. node_modules lives in $AGENT_DATA_HOME/social-cards, not in this folder (run scripts/setup-runtime.mjs).",
  "scripts": {
    "setup": "node scripts/setup-runtime.mjs",
    "test": "node --test tests/",
    "check": "node scripts/screenshot.mjs --check-only"
  },
  "keywords": [],
  "author": "",
  "license": "CC-BY-NC-SA-4.0",
  "type": "commonjs",
  "dependencies": {
    "playwright": ">=1.60.0"
  }
}
AGENT_LAZYPACK_SOCIAL_CARDS_PACKAGE_JSON_7AE45AD102

# social-cards/preview-all.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/preview-all.html")"
cat > "{{SYNC_ROOT}}/skills/social-cards/preview-all.html" <<'AGENT_LAZYPACK_SOCIAL_CARDS_PREVIEW_ALL_HTML_34E6FE3646'
<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<title>Social Cards — 全版型預覽</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { background: #f0f0f0; font-family: 'Inter', -apple-system, sans-serif; padding: 40px; }
  .row { margin-bottom: 60px; }
  .row-label {
    font-size: 14px; font-weight: 600; color: #999;
    letter-spacing: 2px; margin-bottom: 16px;
  }
  .grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 24px;
  }
  .cell { display: flex; flex-direction: column; gap: 8px; }
  .cell-label {
    font-size: 12px; font-weight: 600; color: #aaa;
    letter-spacing: 1px;
  }
  .frame-wrap {
    width: 100%;
    aspect-ratio: 1080 / 1350;
    position: relative;
    border-radius: 8px;
    overflow: hidden;
    box-shadow: 0 2px 12px rgba(0,0,0,0.12);
  }
  .frame-wrap iframe {
    position: absolute;
    top: 0; left: 0;
    width: 1080px;
    height: 1350px;
    transform-origin: top left;
    border: none;
  }
</style>
<script>
  function scaleFrames() {
    document.querySelectorAll('.frame-wrap').forEach(wrap => {
      const scale = wrap.offsetWidth / 1080;
      wrap.querySelector('iframe').style.transform = `scale(${scale})`;
    });
  }
  window.addEventListener('load', scaleFrames);
  window.addEventListener('resize', scaleFrames);
</script>
</head>
<body>

<div class="row">
  <div class="row-label">ORANGE LIGHT</div>
  <div class="grid">
    <div class="cell">
      <div class="cell-label">orange-cover</div>
      <div class="frame-wrap"><iframe src="assets/orange-light/cover.html"></iframe></div>
    </div>
    <div class="cell">
      <div class="cell-label">orange-img</div>
      <div class="frame-wrap"><iframe src="assets/orange-light/content-image.html"></iframe></div>
    </div>
    <div class="cell">
      <div class="cell-label">orange-text</div>
      <div class="frame-wrap"><iframe src="assets/orange-light/content-text.html"></iframe></div>
    </div>
    <div class="cell">
      <div class="cell-label">orange-cta</div>
      <div class="frame-wrap"><iframe src="assets/orange-light/cta.html"></iframe></div>
    </div>
  </div>
</div>

<div class="row">
  <div class="row-label">BLUE DARK</div>
  <div class="grid">
    <div class="cell">
      <div class="cell-label">dark-cover</div>
      <div class="frame-wrap"><iframe src="assets/blue-dark/cover.html"></iframe></div>
    </div>
    <div class="cell">
      <div class="cell-label">dark-img</div>
      <div class="frame-wrap"><iframe src="assets/blue-dark/content-image.html"></iframe></div>
    </div>
    <div class="cell">
      <div class="cell-label">dark-text</div>
      <div class="frame-wrap"><iframe src="assets/blue-dark/content-text.html"></iframe></div>
    </div>
    <div class="cell">
      <div class="cell-label">dark-cta</div>
      <div class="frame-wrap"><iframe src="assets/blue-dark/cta.html"></iframe></div>
    </div>
  </div>
</div>

<div class="row">
  <div class="row-label">BRAND LIGHT</div>
  <div class="grid">
    <div class="cell">
      <div class="cell-label">brand-light-cover</div>
      <div class="frame-wrap"><iframe src="assets/brand-light/cover.html"></iframe></div>
    </div>
    <div class="cell">
      <div class="cell-label">brand-light-img</div>
      <div class="frame-wrap"><iframe src="assets/brand-light/content-image.html"></iframe></div>
    </div>
    <div class="cell">
      <div class="cell-label">brand-light-text</div>
      <div class="frame-wrap"><iframe src="assets/brand-light/content-text.html"></iframe></div>
    </div>
    <div class="cell">
      <div class="cell-label">brand-light-cta</div>
      <div class="frame-wrap"><iframe src="assets/brand-light/cta.html"></iframe></div>
    </div>
  </div>
</div>

<div class="row">
  <div class="row-label">BRAND DARK</div>
  <div class="grid">
    <div class="cell">
      <div class="cell-label">brand-dark-cover</div>
      <div class="frame-wrap"><iframe src="assets/brand-dark/cover.html"></iframe></div>
    </div>
    <div class="cell">
      <div class="cell-label">brand-dark-img</div>
      <div class="frame-wrap"><iframe src="assets/brand-dark/content-image.html"></iframe></div>
    </div>
    <div class="cell">
      <div class="cell-label">brand-dark-text</div>
      <div class="frame-wrap"><iframe src="assets/brand-dark/content-text.html"></iframe></div>
    </div>
    <div class="cell">
      <div class="cell-label">brand-dark-cta</div>
      <div class="frame-wrap"><iframe src="assets/brand-dark/cta.html"></iframe></div>
    </div>
  </div>
</div>

</body>
</html>
AGENT_LAZYPACK_SOCIAL_CARDS_PREVIEW_ALL_HTML_34E6FE3646

# social-cards/assets/blue-dark/content-image.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/assets/blue-dark/content-image.html")"
cat > "{{SYNC_ROOT}}/skills/social-cards/assets/blue-dark/content-image.html" <<'AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_BLUE_DARK_CONTENT_IMAGE_HTML_35BF438C30'
<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080">
<title>Content Image — Blue Dark</title>
<!-- 字型：Inter、Noto Sans TC。匯出時由 scripts/screenshot.mjs 從技能 assets/fonts/ 離線載入（不連網路）；在瀏覽器預覽時用本機已安裝的同名字型。 -->
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  .card {
    width: 1080px;
    height: 1350px;
    background:
      radial-gradient(ellipse 900px 900px at 100% 0%, #0A2A35 0%, transparent 70%),
      radial-gradient(circle 1200px at -10% 105%, #4AB897 0%, rgba(74,184,151,0.5) 25%, rgba(74,184,151,0.15) 50%, transparent 75%),
      #01101A;
    position: relative;
    overflow: hidden;
    font-family: 'Inter', 'Noto Sans TC', sans-serif;
    padding: 80px 90px 150px; /* 底部留給 .handle，圖片區不壓到帳號 */
    display: flex;
    flex-direction: column;
  }
  .title {
    font-weight: 900;
    font-size: 72px;
    color: #fff;
    line-height: 1.3;
    margin-bottom: 28px;
    text-shadow: 0 2px 8px rgba(0,0,0,0.3);
  }
  .description {
    font-weight: 500;
    font-size: 44px;
    color: rgba(255,255,255,0.65);
    line-height: 1.6;
    margin-bottom: 48px;
  }
  .image-area {
    flex: 1;
    background: #D9D9D9;
    border-radius: 20px;
    overflow: hidden;
    box-shadow: 0 12px 40px rgba(0,0,0,0.3);
  }
  .image-area img {
    width: 100%;
    height: 100%;
    object-fit: contain;
  }
  .handle {
    position: absolute;
    bottom: 72px;
    left: 90px;
    font-family: 'Inter', sans-serif;
    font-size: 33px;
    font-weight: 600;
    color: rgba(255,255,255,0.3);
  }
</style>
</head>
<body>
<div class="card">
  <h2 class="title">標題標題標題標題標題</h2>
  <p class="description">內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文</p>
  <div class="image-area">
    <!-- 替換為 <img src="your-screenshot.png"> -->
  </div>
  <span class="handle">@yourhandle</span>
</div>
</body>
</html>
AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_BLUE_DARK_CONTENT_IMAGE_HTML_35BF438C30

# social-cards/assets/blue-dark/content-text.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/assets/blue-dark/content-text.html")"
cat > "{{SYNC_ROOT}}/skills/social-cards/assets/blue-dark/content-text.html" <<'AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_BLUE_DARK_CONTENT_TEXT_HTML_32537A7530'
<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080">
<title>Content Text — Blue Dark</title>
<!-- 字型：Inter、Noto Sans TC。匯出時由 scripts/screenshot.mjs 從技能 assets/fonts/ 離線載入（不連網路）；在瀏覽器預覽時用本機已安裝的同名字型。 -->
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  .card {
    width: 1080px;
    height: 1350px;
    background:
      radial-gradient(ellipse 900px 900px at 100% 0%, #0A2A35 0%, transparent 70%),
      radial-gradient(circle 1200px at -10% 105%, #4AB897 0%, rgba(74,184,151,0.5) 25%, rgba(74,184,151,0.15) 50%, transparent 75%),
      #01101A;
    position: relative;
    overflow: hidden;
    font-family: 'Inter', 'Noto Sans TC', sans-serif;
    padding: 100px 90px;
    display: flex;
    flex-direction: column;
  }
  .title {
    font-weight: 900;
    font-size: 72px;
    color: #fff;
    line-height: 1.4;
    margin-bottom: 56px;
  }
  .bullet-list {
    list-style: none;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 36px;
    flex: 1;
  }
  .bullet-item {
    display: flex;
    gap: 36px;
    align-items: flex-start;
  }
  .bullet-dot {
    flex-shrink: 0;
    width: 22px;
    height: 22px;
    background: #fff;
    border-radius: 50%;
    margin-top: 30px;
  }
  .bullet-text {
    font-size: 44px;
    font-weight: 500;
    color: rgba(255,255,255,0.8);
    line-height: 1.6;
  }
  .handle {
    position: absolute;
    bottom: 72px;
    left: 90px;
    font-family: 'Inter', sans-serif;
    font-size: 33px;
    font-weight: 600;
    color: rgba(255,255,255,0.3);
  }
</style>
</head>
<body>
<div class="card">
  <h2 class="title">標題標題<br>標題標題標題標題？</h2>

  <div class="bullet-list">
    <div class="bullet-item">
      <div class="bullet-dot"></div>
      <p class="bullet-text">內文內文內文內文內文內文內文內文內文內文內文</p>
    </div>
    <div class="bullet-item">
      <div class="bullet-dot"></div>
      <p class="bullet-text">內文內文內文內文內文內文內文內文內文內文內文內文內文</p>
    </div>
    <div class="bullet-item">
      <div class="bullet-dot"></div>
      <p class="bullet-text">內文內文內文內文內文內文內文內文內文內文內文</p>
    </div>
    <div class="bullet-item">
      <div class="bullet-dot"></div>
      <p class="bullet-text">內文內文內文內文內文內文內文內文內文內文內文內文內文</p>
    </div>
  </div>

  <span class="handle">@yourhandle</span>
</div>
</body>
</html>
AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_BLUE_DARK_CONTENT_TEXT_HTML_32537A7530

# social-cards/assets/blue-dark/cover.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/assets/blue-dark/cover.html")"
cat > "{{SYNC_ROOT}}/skills/social-cards/assets/blue-dark/cover.html" <<'AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_BLUE_DARK_COVER_HTML_E1D611B68C'
<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080">
<title>Cover — Blue Dark</title>
<!-- 字型：Inter、Noto Sans TC。匯出時由 scripts/screenshot.mjs 從技能 assets/fonts/ 離線載入（不連網路）；在瀏覽器預覽時用本機已安裝的同名字型。 -->
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  .card {
    width: 1080px;
    height: 1350px;
    background:
      radial-gradient(ellipse 900px 900px at 100% 0%, #0A2A35 0%, transparent 70%),
      radial-gradient(circle 1200px at -10% 105%, #4AB897 0%, rgba(74,184,151,0.5) 25%, rgba(74,184,151,0.15) 50%, transparent 75%),
      #01101A;
    position: relative;
    overflow: hidden;
    font-family: 'Inter', 'Noto Sans TC', sans-serif;
  }
  .content {
    position: absolute;
    bottom: 200px;
    left: 90px;
    right: 90px;
  }
  .title {
    font-weight: 900;
    font-size: 88px;
    color: #fff;
    line-height: 1.3;
    margin-bottom: 32px;
  }
  .subtitle {
    font-weight: 500;
    font-size: 44px;
    color: #6DE3EA;
    line-height: 1.5;
  }
  .handle {
    position: absolute;
    bottom: 72px;
    left: 90px;
    font-family: 'Inter', sans-serif;
    font-size: 33px;
    font-weight: 600;
    color: rgba(255,255,255,0.3);
  }
</style>
</head>
<body>
<div class="card">
  <div class="content">
    <h1 class="title">標題標題<br>標題標題標題標題</h1>
    <p class="subtitle">副標題副標題副標題</p>
  </div>
  <span class="handle">@yourhandle</span>
</div>
</body>
</html>
AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_BLUE_DARK_COVER_HTML_E1D611B68C

# social-cards/assets/blue-dark/cta.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/assets/blue-dark/cta.html")"
cat > "{{SYNC_ROOT}}/skills/social-cards/assets/blue-dark/cta.html" <<'AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_BLUE_DARK_CTA_HTML_2E99AAC48C'
<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080">
<title>CTA — Blue Dark</title>
<!-- 字型：Inter、Noto Sans TC。匯出時由 scripts/screenshot.mjs 從技能 assets/fonts/ 離線載入（不連網路）；在瀏覽器預覽時用本機已安裝的同名字型。 -->
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  .card {
    width: 1080px;
    height: 1350px;
    background:
      radial-gradient(ellipse 900px 900px at 100% 0%, #0A2A35 0%, transparent 70%),
      radial-gradient(circle 1200px at -10% 105%, #4AB897 0%, rgba(74,184,151,0.5) 25%, rgba(74,184,151,0.15) 50%, transparent 75%),
      #01101A;
    position: relative;
    overflow: hidden;
    font-family: 'Inter', 'Noto Sans TC', sans-serif;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
  }
  .title {
    font-weight: 900;
    font-size: 88px;
    color: #fff;
    text-align: center;
    line-height: 1.35;
    margin-bottom: 44px;
  }
  .subtitle {
    font-weight: 500;
    font-size: 40px;
    color: rgba(255,255,255,0.5);
    text-align: center;
    line-height: 1.6;
    margin-bottom: 52px;
  }
  .handle-badge {
    display: inline-block;
    background: rgba(255,255,255,0.12);
    border: 1px solid rgba(255,255,255,0.2);
    color: #fff;
    font-family: 'Inter', sans-serif;
    font-size: 40px;
    font-weight: 700;
    padding: 20px 48px;
    border-radius: 60px;
  }
  /* 底部互動提示 */
  .bottom-actions {
    position: absolute;
    bottom: 64px;
    left: 90px;
    right: 90px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .action {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12px;
    color: #fff;
  }
  .action-icon {
    width: 44px;
    height: 44px;
  }
  .action-icon svg {
    width: 44px;
    height: 44px;
    fill: none;
    stroke: #fff;
    stroke-width: 2;
  }
  .action-text {
    font-size: 26px;
    font-weight: 500;
  }
</style>
</head>
<body>
<div class="card">
  <h2 class="title">有幫助的話<br>記得按讚分享</h2>
  <p class="subtitle">更多教學與實戰分享<br>追蹤我的帳號，不錯過最新內容</p>
  <span class="handle-badge">@yourhandle</span>

  <div class="bottom-actions">
    <div class="action">
      <span class="action-icon"><svg viewBox="0 0 24 24"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg></span>
      <span class="action-text">喜歡點愛心</span>
    </div>
    <div class="action">
      <span class="action-icon"><svg viewBox="0 0 24 24"><path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/></svg></span>
      <span class="action-text">實用請收藏</span>
    </div>
  </div>
</div>
</body>
</html>
AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_BLUE_DARK_CTA_HTML_2E99AAC48C

# social-cards/assets/brand-dark/content-image.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/assets/brand-dark/content-image.html")"
cat > "{{SYNC_ROOT}}/skills/social-cards/assets/brand-dark/content-image.html" <<'AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_BRAND_DARK_CONTENT_IMAGE_HTML_03D2EC76BA'
<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080">
<title>Content Image — Brand Dark</title>
<!-- 字型：Inter、Noto Sans TC。匯出時由 scripts/screenshot.mjs 從技能 assets/fonts/ 離線載入（不連網路）；在瀏覽器預覽時用本機已安裝的同名字型。 -->
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  .card {
    width: 1080px;
    height: 1350px;
    background:
      radial-gradient(ellipse 900px 900px at 100% 0%, #003A70 0%, transparent 70%),
      radial-gradient(circle 1200px at -10% 105%, #0072CE 0%, rgba(0,114,206,0.5) 25%, rgba(0,114,206,0.15) 50%, transparent 75%),
      #001F3F;
    position: relative;
    overflow: hidden;
    font-family: 'Inter', 'Noto Sans TC', sans-serif;
    padding: 80px 90px 150px; /* 底部留給 .handle，圖片區不壓到帳號 */
    display: flex;
    flex-direction: column;
  }
  .title {
    font-weight: 900;
    font-size: 72px;
    color: #fff;
    line-height: 1.3;
    margin-bottom: 28px;
    text-shadow: 0 2px 8px rgba(0,0,0,0.3);
  }
  .description {
    font-weight: 500;
    font-size: 44px;
    color: rgba(255,255,255,0.65);
    line-height: 1.6;
    margin-bottom: 48px;
  }
  .image-area {
    flex: 1;
    background: #D9D9D9;
    border-radius: 20px;
    overflow: hidden;
    box-shadow: 0 12px 40px rgba(0,0,0,0.3);
  }
  .image-area img {
    width: 100%;
    height: 100%;
    object-fit: contain;
  }
  .handle {
    position: absolute;
    bottom: 72px;
    left: 90px;
    font-family: 'Inter', sans-serif;
    font-size: 33px;
    font-weight: 600;
    color: rgba(255,255,255,0.3);
  }
</style>
</head>
<body>
<div class="card">
  <h2 class="title">標題標題標題標題標題</h2>
  <p class="description">內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文</p>
  <div class="image-area">
    <!-- 替換為 <img src="your-screenshot.png"> -->
  </div>
  <span class="handle">@yourhandle</span>
</div>
</body>
</html>
AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_BRAND_DARK_CONTENT_IMAGE_HTML_03D2EC76BA

# social-cards/assets/brand-dark/content-text.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/assets/brand-dark/content-text.html")"
cat > "{{SYNC_ROOT}}/skills/social-cards/assets/brand-dark/content-text.html" <<'AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_BRAND_DARK_CONTENT_TEXT_HTML_4DC359E04E'
<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080">
<title>Content Text — Brand Dark</title>
<!-- 字型：Inter、Noto Sans TC。匯出時由 scripts/screenshot.mjs 從技能 assets/fonts/ 離線載入（不連網路）；在瀏覽器預覽時用本機已安裝的同名字型。 -->
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  .card {
    width: 1080px;
    height: 1350px;
    background:
      radial-gradient(ellipse 900px 900px at 100% 0%, #003A70 0%, transparent 70%),
      radial-gradient(circle 1200px at -10% 105%, #0072CE 0%, rgba(0,114,206,0.5) 25%, rgba(0,114,206,0.15) 50%, transparent 75%),
      #001F3F;
    position: relative;
    overflow: hidden;
    font-family: 'Inter', 'Noto Sans TC', sans-serif;
    padding: 100px 90px;
    display: flex;
    flex-direction: column;
  }
  .title {
    font-weight: 900;
    font-size: 72px;
    color: #fff;
    line-height: 1.4;
    margin-bottom: 56px;
  }
  .bullet-list {
    list-style: none;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 36px;
    flex: 1;
  }
  .bullet-item {
    display: flex;
    gap: 36px;
    align-items: flex-start;
  }
  .bullet-dot {
    flex-shrink: 0;
    width: 22px;
    height: 22px;
    background: #fff;
    border-radius: 50%;
    margin-top: 30px;
  }
  .bullet-text {
    font-size: 44px;
    font-weight: 500;
    color: rgba(255,255,255,0.8);
    line-height: 1.6;
  }
  .handle {
    position: absolute;
    bottom: 72px;
    left: 90px;
    font-family: 'Inter', sans-serif;
    font-size: 33px;
    font-weight: 600;
    color: rgba(255,255,255,0.3);
  }
</style>
</head>
<body>
<div class="card">
  <h2 class="title">標題標題<br>標題標題標題標題？</h2>

  <div class="bullet-list">
    <div class="bullet-item">
      <div class="bullet-dot"></div>
      <p class="bullet-text">內文內文內文內文內文內文內文內文內文內文內文</p>
    </div>
    <div class="bullet-item">
      <div class="bullet-dot"></div>
      <p class="bullet-text">內文內文內文內文內文內文內文內文內文內文內文內文內文</p>
    </div>
    <div class="bullet-item">
      <div class="bullet-dot"></div>
      <p class="bullet-text">內文內文內文內文內文內文內文內文內文內文內文</p>
    </div>
    <div class="bullet-item">
      <div class="bullet-dot"></div>
      <p class="bullet-text">內文內文內文內文內文內文內文內文內文內文內文內文內文</p>
    </div>
  </div>

  <span class="handle">@yourhandle</span>
</div>
</body>
</html>
AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_BRAND_DARK_CONTENT_TEXT_HTML_4DC359E04E

# social-cards/assets/brand-dark/cover.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/assets/brand-dark/cover.html")"
cat > "{{SYNC_ROOT}}/skills/social-cards/assets/brand-dark/cover.html" <<'AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_BRAND_DARK_COVER_HTML_4782B780FC'
<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080">
<title>Cover — Brand Dark</title>
<!-- 字型：Inter、Noto Sans TC。匯出時由 scripts/screenshot.mjs 從技能 assets/fonts/ 離線載入（不連網路）；在瀏覽器預覽時用本機已安裝的同名字型。 -->
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  .card {
    width: 1080px;
    height: 1350px;
    background:
      radial-gradient(ellipse 900px 900px at 100% 0%, #003A70 0%, transparent 70%),
      radial-gradient(circle 1200px at -10% 105%, #0072CE 0%, rgba(0,114,206,0.5) 25%, rgba(0,114,206,0.15) 50%, transparent 75%),
      #001F3F;
    position: relative;
    overflow: hidden;
    font-family: 'Inter', 'Noto Sans TC', sans-serif;
  }
  .content {
    position: absolute;
    bottom: 200px;
    left: 90px;
    right: 90px;
  }
  .title {
    font-weight: 900;
    font-size: 88px;
    color: #fff;
    line-height: 1.3;
    margin-bottom: 32px;
  }
  .subtitle {
    font-weight: 500;
    font-size: 44px;
    color: #7DB9E8;
    line-height: 1.5;
  }
  .handle {
    position: absolute;
    bottom: 72px;
    left: 90px;
    font-family: 'Inter', sans-serif;
    font-size: 33px;
    font-weight: 600;
    color: rgba(255,255,255,0.3);
  }
</style>
</head>
<body>
<div class="card">
  <div class="content">
    <h1 class="title">標題標題<br>標題標題標題標題</h1>
    <p class="subtitle">副標題副標題副標題</p>
  </div>
  <span class="handle">@yourhandle</span>
</div>
</body>
</html>
AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_BRAND_DARK_COVER_HTML_4782B780FC

# social-cards/assets/brand-dark/cta.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/assets/brand-dark/cta.html")"
cat > "{{SYNC_ROOT}}/skills/social-cards/assets/brand-dark/cta.html" <<'AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_BRAND_DARK_CTA_HTML_9BDC352260'
<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080">
<title>CTA — Brand Dark</title>
<!-- 字型：Inter、Noto Sans TC。匯出時由 scripts/screenshot.mjs 從技能 assets/fonts/ 離線載入（不連網路）；在瀏覽器預覽時用本機已安裝的同名字型。 -->
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  .card {
    width: 1080px;
    height: 1350px;
    background:
      radial-gradient(ellipse 900px 900px at 100% 0%, #003A70 0%, transparent 70%),
      radial-gradient(circle 1200px at -10% 105%, #0072CE 0%, rgba(0,114,206,0.5) 25%, rgba(0,114,206,0.15) 50%, transparent 75%),
      #001F3F;
    position: relative;
    overflow: hidden;
    font-family: 'Inter', 'Noto Sans TC', sans-serif;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
  }
  .title {
    font-weight: 900;
    font-size: 88px;
    color: #fff;
    text-align: center;
    line-height: 1.35;
    margin-bottom: 44px;
  }
  .subtitle {
    font-weight: 500;
    font-size: 40px;
    color: rgba(255,255,255,0.5);
    text-align: center;
    line-height: 1.6;
    margin-bottom: 52px;
  }
  .handle-badge {
    display: inline-block;
    background: rgba(255,255,255,0.12);
    border: 1px solid rgba(255,255,255,0.2);
    color: #fff;
    font-family: 'Inter', sans-serif;
    font-size: 40px;
    font-weight: 700;
    padding: 20px 48px;
    border-radius: 60px;
  }
  /* 底部互動提示 */
  .bottom-actions {
    position: absolute;
    bottom: 64px;
    left: 90px;
    right: 90px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .action {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12px;
    color: #fff;
  }
  .action-icon {
    width: 44px;
    height: 44px;
  }
  .action-icon svg {
    width: 44px;
    height: 44px;
    fill: none;
    stroke: #fff;
    stroke-width: 2;
  }
  .action-text {
    font-size: 26px;
    font-weight: 500;
  }
</style>
</head>
<body>
<div class="card">
  <h2 class="title">有幫助的話<br>記得按讚分享</h2>
  <p class="subtitle">更多教學與實戰分享<br>追蹤我的帳號，不錯過最新內容</p>
  <span class="handle-badge">@yourhandle</span>

  <div class="bottom-actions">
    <div class="action">
      <span class="action-icon"><svg viewBox="0 0 24 24"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg></span>
      <span class="action-text">喜歡點愛心</span>
    </div>
    <div class="action">
      <span class="action-icon"><svg viewBox="0 0 24 24"><path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/></svg></span>
      <span class="action-text">實用請收藏</span>
    </div>
  </div>
</div>
</body>
</html>
AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_BRAND_DARK_CTA_HTML_9BDC352260

# social-cards/assets/brand-light/content-image.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/assets/brand-light/content-image.html")"
cat > "{{SYNC_ROOT}}/skills/social-cards/assets/brand-light/content-image.html" <<'AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_BRAND_LIGHT_CONTENT_IMAGE_HTML_AE5E06CD01'
<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080">
<title>Content Image — Brand Light</title>
<!-- 字型：Inter、Noto Sans TC。匯出時由 scripts/screenshot.mjs 從技能 assets/fonts/ 離線載入（不連網路）；在瀏覽器預覽時用本機已安裝的同名字型。 -->
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  .card {
    width: 1080px;
    height: 1350px;
    background: #F6F7F8;
    position: relative;
    overflow: hidden;
    font-family: 'Inter', 'Noto Sans TC', sans-serif;
  }
  /* 頂部橘色色塊（居中） */
  .deco-bar {
    position: absolute;
    top: 0;
    left: 227px;
    width: 636px;
    height: 18px;
    background: #0072CE;
  }
  .title {
    position: absolute;
    top: 107px;
    left: 83px;
    right: 83px;
    font-size: 72px;
    font-weight: 900;
    color: #0072CE;
    line-height: 1.4;
    text-align: center;
  }
  .description {
    position: absolute;
    top: 253px;
    left: 103px;
    right: 103px;
    font-size: 44px;
    font-weight: 500;
    color: #40444D;
    line-height: 1.6;
    text-align: center;
  }
  .image-area {
    position: absolute;
    top: 590px;
    left: 83px;
    right: 83px;
    height: 519px;
    background: #D9D9D9;
    border-radius: 17px;
    overflow: hidden;
    box-shadow: 0px 22px 22px 12px rgba(200, 200, 200, 0.25);
  }
  .image-area img {
    width: 100%;
    height: 100%;
    object-fit: contain;
  }
  .handle {
    position: absolute;
    bottom: 72px;
    left: 90px;
    font-family: 'Inter', sans-serif;
    font-size: 33px;
    font-weight: 600;
    color: rgba(0,0,0,0.25);
  }
</style>
</head>
<body>
<div class="card">
  <div class="deco-bar"></div>
  <h2 class="title">標題標題標題標題標題</h2>
  <p class="description">內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文</p>
  <div class="image-area">
    <!-- 替換為 <img src="your-screenshot.png"> -->
  </div>
  <span class="handle">@yourhandle</span>
</div>
</body>
</html>
AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_BRAND_LIGHT_CONTENT_IMAGE_HTML_AE5E06CD01

# social-cards/assets/brand-light/content-text.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/assets/brand-light/content-text.html")"
cat > "{{SYNC_ROOT}}/skills/social-cards/assets/brand-light/content-text.html" <<'AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_BRAND_LIGHT_CONTENT_TEXT_HTML_37DD4DFAC4'
<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080">
<title>Content Text — Brand Light</title>
<!-- 字型：Inter、Noto Sans TC。匯出時由 scripts/screenshot.mjs 從技能 assets/fonts/ 離線載入（不連網路）；在瀏覽器預覽時用本機已安裝的同名字型。 -->
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  .card {
    width: 1080px;
    height: 1350px;
    background: #F6F7F8;
    position: relative;
    overflow: hidden;
    font-family: 'Inter', 'Noto Sans TC', sans-serif;
    padding: 100px 90px;
    display: flex;
    flex-direction: column;
  }
  .title {
    font-weight: 900;
    font-size: 72px;
    color: #0072CE;
    line-height: 1.4;
    margin-bottom: 56px;
  }
  .bullet-list {
    list-style: none;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 36px;
    flex: 1;
  }
  .bullet-item {
    display: flex;
    gap: 36px;
    align-items: flex-start;
    padding-left: 24px;
  }
  .bullet-dot {
    flex-shrink: 0;
    width: 22px;
    height: 22px;
    background: #0072CE;
    border-radius: 50%;
    margin-top: 30px;
  }
  .bullet-text {
    font-size: 44px;
    font-weight: 500;
    color: #40444D;
    line-height: 1.6;
  }
  .handle {
    position: absolute;
    bottom: 72px;
    left: 90px;
    font-family: 'Inter', sans-serif;
    font-size: 33px;
    font-weight: 600;
    color: rgba(0,0,0,0.25);
  }
</style>
</head>
<body>
<div class="card">
  <h2 class="title">標題標題<br>標題標題標題標題？</h2>

  <div class="bullet-list">
    <div class="bullet-item">
      <div class="bullet-dot"></div>
      <p class="bullet-text">內文內文內文內文內文內文內文內文內文內文內文</p>
    </div>
    <div class="bullet-item">
      <div class="bullet-dot"></div>
      <p class="bullet-text">內文內文內文內文內文內文內文內文內文內文內文內文內文</p>
    </div>
    <div class="bullet-item">
      <div class="bullet-dot"></div>
      <p class="bullet-text">內文內文內文內文內文內文內文內文內文內文內文</p>
    </div>
    <div class="bullet-item">
      <div class="bullet-dot"></div>
      <p class="bullet-text">內文內文內文內文內文內文內文內文內文內文內文內文內文</p>
    </div>
  </div>

  <span class="handle">@yourhandle</span>
</div>
</body>
</html>
AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_BRAND_LIGHT_CONTENT_TEXT_HTML_37DD4DFAC4

# social-cards/assets/brand-light/cover.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/assets/brand-light/cover.html")"
cat > "{{SYNC_ROOT}}/skills/social-cards/assets/brand-light/cover.html" <<'AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_BRAND_LIGHT_COVER_HTML_B692C799FE'
<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080">
<title>Cover — Brand Light</title>
<!-- 字型：Inter、Noto Sans TC。匯出時由 scripts/screenshot.mjs 從技能 assets/fonts/ 離線載入（不連網路）；在瀏覽器預覽時用本機已安裝的同名字型。 -->
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  .card {
    width: 1080px;
    height: 1350px;
    background: #fff;
    position: relative;
    overflow: hidden;
    font-family: 'Inter', 'Noto Sans TC', sans-serif;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
  }
  /* 頂部品牌藍薄紗 */
  .card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 600px;
    background: linear-gradient(180deg, rgba(0,114,206,0.22) 0%, rgba(0,114,206,0.06) 65%, transparent 100%);
    pointer-events: none;
  }
  /* 格紋紋理 */
  .card::after {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background-image:
      linear-gradient(rgba(0,0,0,0.03) 1px, transparent 1px),
      linear-gradient(90deg, rgba(0,0,0,0.03) 1px, transparent 1px);
    background-size: 40px 40px;
    pointer-events: none;
  }
  .title {
    font-weight: 900;
    font-size: 88px;
    color: #0072CE;
    text-align: center;
    line-height: 1.35;
    margin-bottom: 36px;
  }
  .divider {
    width: 80px;
    height: 5px;
    background: #0072CE;
    border-radius: 3px;
    margin-bottom: 40px;
  }
  .subtitle {
    font-weight: 500;
    font-size: 44px;
    color: #40444D;
    text-align: center;
    line-height: 1.6;
    padding: 0 100px;
  }
  .handle {
    position: absolute;
    bottom: 72px;
    left: 90px;
    font-family: 'Inter', sans-serif;
    font-size: 33px;
    font-weight: 600;
    color: rgba(0,0,0,0.25);
  }
</style>
</head>
<body>
<div class="card">
  <h1 class="title">標題標題<br>標題標題標題標題</h1>
  <div class="divider"></div>
  <p class="subtitle">副標題副標題副標題副標題<br>副標題副標題副標題</p>
  <span class="handle">@yourhandle</span>
</div>
</body>
</html>
AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_BRAND_LIGHT_COVER_HTML_B692C799FE

# social-cards/assets/brand-light/cta.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/assets/brand-light/cta.html")"
cat > "{{SYNC_ROOT}}/skills/social-cards/assets/brand-light/cta.html" <<'AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_BRAND_LIGHT_CTA_HTML_2A00EB1A7D'
<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080">
<title>CTA — Brand Light</title>
<!-- 字型：Inter、Noto Sans TC。匯出時由 scripts/screenshot.mjs 從技能 assets/fonts/ 離線載入（不連網路）；在瀏覽器預覽時用本機已安裝的同名字型。 -->
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  .card {
    width: 1080px;
    height: 1350px;
    background: #fff;
    position: relative;
    overflow: hidden;
    font-family: 'Inter', 'Noto Sans TC', sans-serif;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
  }
  .title {
    font-weight: 900;
    font-size: 88px;
    color: #0072CE;
    text-align: center;
    line-height: 1.35;
    margin-bottom: 44px;
  }
  .subtitle {
    font-weight: 500;
    font-size: 40px;
    color: #666;
    text-align: center;
    line-height: 1.6;
    margin-bottom: 52px;
  }
  .handle-badge {
    display: inline-block;
    background: #0072CE;
    color: #fff;
    font-family: 'Inter', sans-serif;
    font-size: 40px;
    font-weight: 700;
    padding: 20px 48px;
    border-radius: 60px;
  }
  .bottom-actions {
    position: absolute;
    bottom: 64px;
    left: 90px;
    right: 90px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .action {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12px;
    color: #40444D;
  }
  .action-icon {
    width: 44px;
    height: 44px;
  }
  .action-icon svg {
    width: 44px;
    height: 44px;
    fill: none;
    stroke: #40444D;
    stroke-width: 2;
  }
  .action-text {
    font-size: 26px;
    font-weight: 500;
  }
</style>
</head>
<body>
<div class="card">
  <h2 class="title">有幫助的話<br>記得按讚分享</h2>
  <p class="subtitle">更多教學與實戰分享<br>追蹤我的帳號，不錯過最新內容</p>
  <span class="handle-badge">@yourhandle</span>

  <div class="bottom-actions">
    <div class="action">
      <span class="action-icon"><svg viewBox="0 0 24 24"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg></span>
      <span class="action-text">喜歡點愛心</span>
    </div>
    <div class="action">
      <span class="action-icon"><svg viewBox="0 0 24 24"><path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/></svg></span>
      <span class="action-text">實用請收藏</span>
    </div>
  </div>
</div>
</body>
</html>
AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_BRAND_LIGHT_CTA_HTML_2A00EB1A7D

# social-cards/assets/fonts/OFL-Inter.txt
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/assets/fonts/OFL-Inter.txt")"
cat > "{{SYNC_ROOT}}/skills/social-cards/assets/fonts/OFL-Inter.txt" <<'AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_FONTS_OFL_INTER_TXT_191EA71EAF'
Copyright 2016 The Inter Project Authors (https://github.com/rsms/inter) Inter-Italic[opsz,wght].ttf: Copyright 2016 The Inter Project Authors (https://github.com/rsms/inter)

This Font Software is licensed under the SIL Open Font License, Version 1.1.
This license is copied below, and is also available with a FAQ at:
http://scripts.sil.org/OFL


-----------------------------------------------------------
SIL OPEN FONT LICENSE Version 1.1 - 26 February 2007
-----------------------------------------------------------

PREAMBLE
The goals of the Open Font License (OFL) are to stimulate worldwide
development of collaborative font projects, to support the font creation
efforts of academic and linguistic communities, and to provide a free and
open framework in which fonts may be shared and improved in partnership
with others.

The OFL allows the licensed fonts to be used, studied, modified and
redistributed freely as long as they are not sold by themselves. The
fonts, including any derivative works, can be bundled, embedded,
redistributed and/or sold with any software provided that any reserved
names are not used by derivative works. The fonts and derivatives,
however, cannot be released under any other type of license. The
requirement for fonts to remain under this license does not apply
to any document created using the fonts or their derivatives.

DEFINITIONS
"Font Software" refers to the set of files released by the Copyright
Holder(s) under this license and clearly marked as such. This may
include source files, build scripts and documentation.

"Reserved Font Name" refers to any names specified as such after the
copyright statement(s).

"Original Version" refers to the collection of Font Software components as
distributed by the Copyright Holder(s).

"Modified Version" refers to any derivative made by adding to, deleting,
or substituting -- in part or in whole -- any of the components of the
Original Version, by changing formats or by porting the Font Software to a
new environment.

"Author" refers to any designer, engineer, programmer, technical
writer or other person who contributed to the Font Software.

PERMISSION & CONDITIONS
Permission is hereby granted, free of charge, to any person obtaining
a copy of the Font Software, to use, study, copy, merge, embed, modify,
redistribute, and sell modified and unmodified copies of the Font
Software, subject to the following conditions:

1) Neither the Font Software nor any of its individual components,
in Original or Modified Versions, may be sold by itself.

2) Original or Modified Versions of the Font Software may be bundled,
redistributed and/or sold with any software, provided that each copy
contains the above copyright notice and this license. These can be
included either as stand-alone text files, human-readable headers or
in the appropriate machine-readable metadata fields within text or
binary files as long as those fields can be easily viewed by the user.

3) No Modified Version of the Font Software may use the Reserved Font
Name(s) unless explicit written permission is granted by the corresponding
Copyright Holder. This restriction only applies to the primary font name as
presented to the users.

4) The name(s) of the Copyright Holder(s) or the Author(s) of the Font
Software shall not be used to promote, endorse or advertise any
Modified Version, except to acknowledge the contribution(s) of the
Copyright Holder(s) and the Author(s) or with their explicit written
permission.

5) The Font Software, modified or unmodified, in part or in whole,
must be distributed entirely under this license, and must not be
distributed under any other license. The requirement for fonts to
remain under this license does not apply to any document created
using the Font Software.

TERMINATION
This license becomes null and void if any of the above conditions are
not met.

DISCLAIMER
THE FONT SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO ANY WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT
OF COPYRIGHT, PATENT, TRADEMARK, OR OTHER RIGHT. IN NO EVENT SHALL THE
COPYRIGHT HOLDER BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY,
INCLUDING ANY GENERAL, SPECIAL, INDIRECT, INCIDENTAL, OR CONSEQUENTIAL
DAMAGES, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
FROM, OUT OF THE USE OR INABILITY TO USE THE FONT SOFTWARE OR FROM
OTHER DEALINGS IN THE FONT SOFTWARE.
AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_FONTS_OFL_INTER_TXT_191EA71EAF

# social-cards/assets/fonts/OFL-NotoSansTC.txt
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/assets/fonts/OFL-NotoSansTC.txt")"
cat > "{{SYNC_ROOT}}/skills/social-cards/assets/fonts/OFL-NotoSansTC.txt" <<'AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_FONTS_OFL_NOTOSANSTC_TXT_1CFFDF13DC'
Copyright © 2014-2021 Adobe (http://www.adobe.com/). Noto is a trademark of Google Inc.
(Copyright and trademark lines as stated in the name table of NotoSansTC-Regular.otf and NotoSansTC-Bold.otf, version 2.004.)

This Font Software is licensed under the SIL Open Font License, Version 1.1.
This license is copied below, and is also available with a FAQ at:
http://scripts.sil.org/OFL


-----------------------------------------------------------
SIL OPEN FONT LICENSE Version 1.1 - 26 February 2007
-----------------------------------------------------------

PREAMBLE
The goals of the Open Font License (OFL) are to stimulate worldwide
development of collaborative font projects, to support the font creation
efforts of academic and linguistic communities, and to provide a free and
open framework in which fonts may be shared and improved in partnership
with others.

The OFL allows the licensed fonts to be used, studied, modified and
redistributed freely as long as they are not sold by themselves. The
fonts, including any derivative works, can be bundled, embedded,
redistributed and/or sold with any software provided that any reserved
names are not used by derivative works. The fonts and derivatives,
however, cannot be released under any other type of license. The
requirement for fonts to remain under this license does not apply
to any document created using the fonts or their derivatives.

DEFINITIONS
"Font Software" refers to the set of files released by the Copyright
Holder(s) under this license and clearly marked as such. This may
include source files, build scripts and documentation.

"Reserved Font Name" refers to any names specified as such after the
copyright statement(s).

"Original Version" refers to the collection of Font Software components as
distributed by the Copyright Holder(s).

"Modified Version" refers to any derivative made by adding to, deleting,
or substituting -- in part or in whole -- any of the components of the
Original Version, by changing formats or by porting the Font Software to a
new environment.

"Author" refers to any designer, engineer, programmer, technical
writer or other person who contributed to the Font Software.

PERMISSION & CONDITIONS
Permission is hereby granted, free of charge, to any person obtaining
a copy of the Font Software, to use, study, copy, merge, embed, modify,
redistribute, and sell modified and unmodified copies of the Font
Software, subject to the following conditions:

1) Neither the Font Software nor any of its individual components,
in Original or Modified Versions, may be sold by itself.

2) Original or Modified Versions of the Font Software may be bundled,
redistributed and/or sold with any software, provided that each copy
contains the above copyright notice and this license. These can be
included either as stand-alone text files, human-readable headers or
in the appropriate machine-readable metadata fields within text or
binary files as long as those fields can be easily viewed by the user.

3) No Modified Version of the Font Software may use the Reserved Font
Name(s) unless explicit written permission is granted by the corresponding
Copyright Holder. This restriction only applies to the primary font name as
presented to the users.

4) The name(s) of the Copyright Holder(s) or the Author(s) of the Font
Software shall not be used to promote, endorse or advertise any
Modified Version, except to acknowledge the contribution(s) of the
Copyright Holder(s) and the Author(s) or with their explicit written
permission.

5) The Font Software, modified or unmodified, in part or in whole,
must be distributed entirely under this license, and must not be
distributed under any other license. The requirement for fonts to
remain under this license does not apply to any document created
using the Font Software.

TERMINATION
This license becomes null and void if any of the above conditions are
not met.

DISCLAIMER
THE FONT SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO ANY WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT
OF COPYRIGHT, PATENT, TRADEMARK, OR OTHER RIGHT. IN NO EVENT SHALL THE
COPYRIGHT HOLDER BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY,
INCLUDING ANY GENERAL, SPECIAL, INDIRECT, INCIDENTAL, OR CONSEQUENTIAL
DAMAGES, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
FROM, OUT OF THE USE OR INABILITY TO USE THE FONT SOFTWARE OR FROM
OTHER DEALINGS IN THE FONT SOFTWARE.
AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_FONTS_OFL_NOTOSANSTC_TXT_1CFFDF13DC

# social-cards/assets/fonts/inter-latin-400-normal.woff2
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/assets/fonts/inter-latin-400-normal.woff2")"
python3 - "{{SYNC_ROOT}}/skills/social-cards/assets/fonts/inter-latin-400-normal.woff2" <<'AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_FONTS_INTER_LATIN_400_NORMAL_WOFF2_35F62469CD'
import base64
from pathlib import Path
import sys
payload = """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
3vqc//d/XUIz"""
Path(sys.argv[1]).write_bytes(base64.b64decode(payload))
AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_FONTS_INTER_LATIN_400_NORMAL_WOFF2_35F62469CD

# social-cards/assets/fonts/inter-latin-500-normal.woff2
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/assets/fonts/inter-latin-500-normal.woff2")"
python3 - "{{SYNC_ROOT}}/skills/social-cards/assets/fonts/inter-latin-500-normal.woff2" <<'AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_FONTS_INTER_LATIN_500_NORMAL_WOFF2_B6487CE481'
import base64
from pathlib import Path
import sys
payload = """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"""
Path(sys.argv[1]).write_bytes(base64.b64decode(payload))
AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_FONTS_INTER_LATIN_500_NORMAL_WOFF2_B6487CE481

# social-cards/assets/fonts/inter-latin-600-normal.woff2
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/assets/fonts/inter-latin-600-normal.woff2")"
python3 - "{{SYNC_ROOT}}/skills/social-cards/assets/fonts/inter-latin-600-normal.woff2" <<'AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_FONTS_INTER_LATIN_600_NORMAL_WOFF2_7A0AA20240'
import base64
from pathlib import Path
import sys
payload = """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"""
Path(sys.argv[1]).write_bytes(base64.b64decode(payload))
AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_FONTS_INTER_LATIN_600_NORMAL_WOFF2_7A0AA20240

# social-cards/assets/fonts/inter-latin-700-normal.woff2
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/assets/fonts/inter-latin-700-normal.woff2")"
python3 - "{{SYNC_ROOT}}/skills/social-cards/assets/fonts/inter-latin-700-normal.woff2" <<'AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_FONTS_INTER_LATIN_700_NORMAL_WOFF2_29CB374A62'
import base64
from pathlib import Path
import sys
payload = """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
ThTdoFfp57oM//6f/6nX9R8="""
Path(sys.argv[1]).write_bytes(base64.b64decode(payload))
AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_FONTS_INTER_LATIN_700_NORMAL_WOFF2_29CB374A62

# social-cards/assets/fonts/inter-latin-800-normal.woff2
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/assets/fonts/inter-latin-800-normal.woff2")"
python3 - "{{SYNC_ROOT}}/skills/social-cards/assets/fonts/inter-latin-800-normal.woff2" <<'AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_FONTS_INTER_LATIN_800_NORMAL_WOFF2_B50CEE2AE7'
import base64
from pathlib import Path
import sys
payload = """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
7ccDAA=="""
Path(sys.argv[1]).write_bytes(base64.b64decode(payload))
AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_FONTS_INTER_LATIN_800_NORMAL_WOFF2_B50CEE2AE7

# social-cards/assets/fonts/inter-latin-900-normal.woff2
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/assets/fonts/inter-latin-900-normal.woff2")"
python3 - "{{SYNC_ROOT}}/skills/social-cards/assets/fonts/inter-latin-900-normal.woff2" <<'AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_FONTS_INTER_LATIN_900_NORMAL_WOFF2_0C6B2D143E'
import base64
from pathlib import Path
import sys
payload = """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
Hb0Vfl7B8Pv/+Z/FmzwBAAA="""
Path(sys.argv[1]).write_bytes(base64.b64decode(payload))
AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_FONTS_INTER_LATIN_900_NORMAL_WOFF2_0C6B2D143E

# social-cards/assets/orange-light/content-image.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/assets/orange-light/content-image.html")"
cat > "{{SYNC_ROOT}}/skills/social-cards/assets/orange-light/content-image.html" <<'AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_ORANGE_LIGHT_CONTENT_IMAGE_HTML_CBCBC086D1'
<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080">
<title>Content Image — Orange Light</title>
<!-- 字型：Inter、Noto Sans TC。匯出時由 scripts/screenshot.mjs 從技能 assets/fonts/ 離線載入（不連網路）；在瀏覽器預覽時用本機已安裝的同名字型。 -->
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  .card {
    width: 1080px;
    height: 1350px;
    background: #F6F7F8;
    position: relative;
    overflow: hidden;
    font-family: 'Inter', 'Noto Sans TC', sans-serif;
  }
  /* 頂部橘色色塊（居中） */
  .deco-bar {
    position: absolute;
    top: 0;
    left: 227px;
    width: 636px;
    height: 18px;
    background: #E27F2E;
  }
  .title {
    position: absolute;
    top: 107px;
    left: 83px;
    right: 83px;
    font-size: 72px;
    font-weight: 900;
    color: #E27F2E;
    line-height: 1.4;
    text-align: center;
  }
  .description {
    position: absolute;
    top: 253px;
    left: 103px;
    right: 103px;
    font-size: 44px;
    font-weight: 500;
    color: #40444D;
    line-height: 1.6;
    text-align: center;
  }
  .image-area {
    position: absolute;
    top: 590px;
    left: 83px;
    right: 83px;
    height: 519px;
    background: #D9D9D9;
    border-radius: 17px;
    overflow: hidden;
    box-shadow: 0px 22px 22px 12px rgba(200, 200, 200, 0.25);
  }
  .image-area img {
    width: 100%;
    height: 100%;
    object-fit: contain;
  }
  .handle {
    position: absolute;
    bottom: 72px;
    left: 90px;
    font-family: 'Inter', sans-serif;
    font-size: 33px;
    font-weight: 600;
    color: rgba(0,0,0,0.25);
  }
</style>
</head>
<body>
<div class="card">
  <div class="deco-bar"></div>
  <h2 class="title">標題標題標題標題標題</h2>
  <p class="description">內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文內文</p>
  <div class="image-area">
    <!-- 替換為 <img src="your-screenshot.png"> -->
  </div>
  <span class="handle">@yourhandle</span>
</div>
</body>
</html>
AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_ORANGE_LIGHT_CONTENT_IMAGE_HTML_CBCBC086D1

# social-cards/assets/orange-light/content-text.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/assets/orange-light/content-text.html")"
cat > "{{SYNC_ROOT}}/skills/social-cards/assets/orange-light/content-text.html" <<'AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_ORANGE_LIGHT_CONTENT_TEXT_HTML_D8B7B49F3E'
<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080">
<title>Content Text — Orange Light</title>
<!-- 字型：Inter、Noto Sans TC。匯出時由 scripts/screenshot.mjs 從技能 assets/fonts/ 離線載入（不連網路）；在瀏覽器預覽時用本機已安裝的同名字型。 -->
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  .card {
    width: 1080px;
    height: 1350px;
    background: #F6F7F8;
    position: relative;
    overflow: hidden;
    font-family: 'Inter', 'Noto Sans TC', sans-serif;
    padding: 100px 90px;
    display: flex;
    flex-direction: column;
  }
  .title {
    font-weight: 900;
    font-size: 72px;
    color: #E27F2E;
    line-height: 1.4;
    margin-bottom: 56px;
  }
  .bullet-list {
    list-style: none;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 36px;
    flex: 1;
  }
  .bullet-item {
    display: flex;
    gap: 36px;
    align-items: flex-start;
    padding-left: 24px;
  }
  .bullet-dot {
    flex-shrink: 0;
    width: 22px;
    height: 22px;
    background: #E27F2E;
    border-radius: 50%;
    margin-top: 30px;
  }
  .bullet-text {
    font-size: 44px;
    font-weight: 500;
    color: #40444D;
    line-height: 1.6;
  }
  .handle {
    position: absolute;
    bottom: 72px;
    left: 90px;
    font-family: 'Inter', sans-serif;
    font-size: 33px;
    font-weight: 600;
    color: rgba(0,0,0,0.25);
  }
</style>
</head>
<body>
<div class="card">
  <h2 class="title">標題標題<br>標題標題標題標題？</h2>

  <div class="bullet-list">
    <div class="bullet-item">
      <div class="bullet-dot"></div>
      <p class="bullet-text">內文內文內文內文內文內文內文內文內文內文內文</p>
    </div>
    <div class="bullet-item">
      <div class="bullet-dot"></div>
      <p class="bullet-text">內文內文內文內文內文內文內文內文內文內文內文內文內文</p>
    </div>
    <div class="bullet-item">
      <div class="bullet-dot"></div>
      <p class="bullet-text">內文內文內文內文內文內文內文內文內文內文內文</p>
    </div>
    <div class="bullet-item">
      <div class="bullet-dot"></div>
      <p class="bullet-text">內文內文內文內文內文內文內文內文內文內文內文內文內文</p>
    </div>
  </div>

  <span class="handle">@yourhandle</span>
</div>
</body>
</html>
AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_ORANGE_LIGHT_CONTENT_TEXT_HTML_D8B7B49F3E

# social-cards/assets/orange-light/cover.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/assets/orange-light/cover.html")"
cat > "{{SYNC_ROOT}}/skills/social-cards/assets/orange-light/cover.html" <<'AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_ORANGE_LIGHT_COVER_HTML_E833B0F886'
<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080">
<title>Cover — Orange Light</title>
<!-- 字型：Inter、Noto Sans TC。匯出時由 scripts/screenshot.mjs 從技能 assets/fonts/ 離線載入（不連網路）；在瀏覽器預覽時用本機已安裝的同名字型。 -->
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  .card {
    width: 1080px;
    height: 1350px;
    background: #fff;
    position: relative;
    overflow: hidden;
    font-family: 'Inter', 'Noto Sans TC', sans-serif;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
  }
  /* 頂部淡橘色薄紗 */
  .card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 600px;
    background: linear-gradient(180deg, rgba(231,155,80,0.22) 0%, rgba(231,155,80,0.06) 65%, transparent 100%);
    pointer-events: none;
  }
  /* 格紋紋理 */
  .card::after {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background-image:
      linear-gradient(rgba(0,0,0,0.03) 1px, transparent 1px),
      linear-gradient(90deg, rgba(0,0,0,0.03) 1px, transparent 1px);
    background-size: 40px 40px;
    pointer-events: none;
  }
  .title {
    font-weight: 900;
    font-size: 88px;
    color: #E27F2E;
    text-align: center;
    line-height: 1.35;
    margin-bottom: 36px;
  }
  .divider {
    width: 80px;
    height: 5px;
    background: #E27F2E;
    border-radius: 3px;
    margin-bottom: 40px;
  }
  .subtitle {
    font-weight: 500;
    font-size: 44px;
    color: #40444D;
    text-align: center;
    line-height: 1.6;
    padding: 0 100px;
  }
  .handle {
    position: absolute;
    bottom: 72px;
    left: 90px;
    font-family: 'Inter', sans-serif;
    font-size: 33px;
    font-weight: 600;
    color: rgba(0,0,0,0.25);
  }
</style>
</head>
<body>
<div class="card">
  <h1 class="title">標題標題<br>標題標題標題標題</h1>
  <div class="divider"></div>
  <p class="subtitle">副標題副標題副標題副標題<br>副標題副標題副標題</p>
  <span class="handle">@yourhandle</span>
</div>
</body>
</html>
AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_ORANGE_LIGHT_COVER_HTML_E833B0F886

# social-cards/assets/orange-light/cta.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/assets/orange-light/cta.html")"
cat > "{{SYNC_ROOT}}/skills/social-cards/assets/orange-light/cta.html" <<'AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_ORANGE_LIGHT_CTA_HTML_B487BC5599'
<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080">
<title>CTA — Orange Light</title>
<!-- 字型：Inter、Noto Sans TC。匯出時由 scripts/screenshot.mjs 從技能 assets/fonts/ 離線載入（不連網路）；在瀏覽器預覽時用本機已安裝的同名字型。 -->
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  .card {
    width: 1080px;
    height: 1350px;
    background: #fff;
    position: relative;
    overflow: hidden;
    font-family: 'Inter', 'Noto Sans TC', sans-serif;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
  }
  .title {
    font-weight: 900;
    font-size: 88px;
    color: #E27F2E;
    text-align: center;
    line-height: 1.35;
    margin-bottom: 44px;
  }
  .subtitle {
    font-weight: 500;
    font-size: 40px;
    color: #666;
    text-align: center;
    line-height: 1.6;
    margin-bottom: 52px;
  }
  .handle-badge {
    display: inline-block;
    background: #E27F2E;
    color: #fff;
    font-family: 'Inter', sans-serif;
    font-size: 40px;
    font-weight: 700;
    padding: 20px 48px;
    border-radius: 60px;
  }
  .bottom-actions {
    position: absolute;
    bottom: 64px;
    left: 90px;
    right: 90px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .action {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12px;
    color: #40444D;
  }
  .action-icon {
    width: 44px;
    height: 44px;
  }
  .action-icon svg {
    width: 44px;
    height: 44px;
    fill: none;
    stroke: #40444D;
    stroke-width: 2;
  }
  .action-text {
    font-size: 26px;
    font-weight: 500;
  }
</style>
</head>
<body>
<div class="card">
  <h2 class="title">有幫助的話<br>記得按讚分享</h2>
  <p class="subtitle">更多教學與實戰分享<br>追蹤我的帳號，不錯過最新內容</p>
  <span class="handle-badge">@yourhandle</span>

  <div class="bottom-actions">
    <div class="action">
      <span class="action-icon"><svg viewBox="0 0 24 24"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg></span>
      <span class="action-text">喜歡點愛心</span>
    </div>
    <div class="action">
      <span class="action-icon"><svg viewBox="0 0 24 24"><path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/></svg></span>
      <span class="action-text">實用請收藏</span>
    </div>
  </div>
</div>
</body>
</html>
AGENT_LAZYPACK_SOCIAL_CARDS_ASSETS_ORANGE_LIGHT_CTA_HTML_B487BC5599

# social-cards/references/check-limits.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/references/check-limits.md")"
cat > "{{SYNC_ROOT}}/skills/social-cards/references/check-limits.md" <<'AGENT_LAZYPACK_SOCIAL_CARDS_REFERENCES_CHECK_LIMITS_MD_33915CC7C9'
# 截圖前檢查：中英空白的細節與已知限制

`SKILL.md`〈截圖前檢查〉只寫會擋什麼、怎麼處理；這裡是細節。判斷都在 `scripts/card_checks.mjs`。

## 中英文之間的半形空白（會擋）

- 一處的定義：中文字緊貼英文字母或數字（兩個方向都算，隔著 `**` 也算）。全形英數當成半形判斷，訊息照卡片上的原文列。行號是那個交界所在的行。最多列 30 處，其餘寫「還有 N 處」。
- 不算的：`<script>`、`<style>`、`<textarea>`、`<code>`、`<pre>`、`<kbd>`、`<samp>`、`<var>`、上下標、`<blockquote>`、`<q>`、`<template>`、`<noscript>`、註解、屬性值；標了 `data-verbatim` 或 `data-spacing-ignore` 的元素（值寫 `false` 不算標記）；class 有 `katex`、`mathjax`、`math`、`formula`、`code`、`verbatim` 這幾個完整名稱的元素（`promo-code`、`math-note` 不算）；「」『』裡照抄的原話、反引號、`$…$` 算式、`{{樣板}}`、網址、信箱、`@帳號` 與 `#標籤`（只到中文字前）、路徑、檔名與網域。
- 要報的：日期與比例（`3/31`、`24/7`）、量詞（`共3堂`）、一般引號 `"…"` 裡的字、`AI/ML` 這類並列的詞。`3D`、`A4`、`1080p` 這類英數混合的詞內部不算，只看它和中文字的交界。
- 補：`--fix-spacing` 就地改每張卡片的 HTML，只在文字節點裡該補的交界插入一個半形空白，標籤、屬性、樣式與其他位元組不動，印「補了 N 處半形空白」後照常檢查。`preview.html` 不動（重新產生即可）。
- 不自動補的：使用者逐字給的標題、引文與文案。先在那個元素加 `data-verbatim`，再跑 `--fix-spacing`；分不清哪些字是使用者原稿時，不要用 `--fix-spacing`，把檢查列出的片段拿去問。
- 放行：`--allow-spacing <片段> <理由>`（可重複）。片段照檢查列出的那一處寫（整段，或至少含交界兩側各一個字）；只有整個落在片段裡面的交界不算、也不會被 `--fix-spacing` 改，片段邊上的交界照報。片段是空的、理由說不通（空的、不到 4 個字、`TODO` 或「同上」這類佔位詞）、片段太短（只寫「AI」「3」，本身沒有緊貼處）都不放行，腳本以結束碼 1 停下（和其他技能一致；少了值這類用法錯誤仍是 2）。每個片段放行了幾處、在哪張卡第幾行（或「沒有對到任何一處」）連同理由會印出來，交付回報要照抄。
- 連同裡面的中文整段不算也不補的：網址（到空白或全形標點為止）、`#標籤`（不是數字開頭）、前面不是字的 `@帳號`、`~/`、`./`、`../` 或 `/` 開頭的路徑。`排名#1` 的 `#1` 是排名不是標籤，後面的字照報。
- 開頭的編號徽章不算緊貼：一個行內元素在上一層元素裡前面沒有字、有 class、內容只有編號（`<span class="num">01</span>`），後面直接接字或接另一個行內元素，版面上本來就分開。緊貼在字後面的兩個行內元素（`第<span>3</span><span>章</span>`）兩側都接起來看、兩側都補。文字節點裡行首的 `>` 不是引用行。
- `<script>`、`<blockquote>` 這類不看的元素一路沒關到檔尾時，會印一行提醒「後面的字都沒檢查」：補上結束標籤再跑。

已知限制：

- `class="form code"` 這種寫法，`code` 是完整的一個 class 名稱，整個元素仍然不看；別拿 `code`、`math`、`formula`、`verbatim` 當一般版面的 class 名稱。
- Markdown 連結 `[字](網址)` 前後的交界不看（卡片是 HTML，不會有）。
- `.env` 這類點開頭的字、`名稱.副檔名` 樣子的字（`Node.js`、`example.com`）一律當檔名或網域，前後不報。

## 預設色與四種壞卡提醒（只提醒）的已知限制

- 預設色：認六碼色碼、帶透明度的八碼色碼與 `rgb()`／`rgba()` 寫的同一個顏色。`hsl()`、CSS 變數繞一層、三碼簡寫、腳本裡動態設定的顏色不認。
- 字色和底色：每個色標都不透明的漸層當成底（不再往下找實色）；底是圖片、半透明漸層底下沒有實色、顏色寫法讀不出來時判斷不了，不提醒。
- 被色塊蓋住：不透明度 0.9 以上才算；0.85 這種很濃的半透明罩色不提醒，要自己看預覽。
- 小圖被放大：只看 `<img>`。CSS 背景圖不查；`blob:` 來源的 SVG 從網址看不出是向量圖，會被當成點陣圖提醒，可以不理會。
- 只剩一組佔位字：認「標題、主／副／小／大標題、內文、標題一、標題文字、請輸入標題、【標題】、Title、Subtitle、Heading 1、Your Title、Body text、Lorem ipsum…」；其他語言或自創的佔位字不認。
AGENT_LAZYPACK_SOCIAL_CARDS_REFERENCES_CHECK_LIMITS_MD_33915CC7C9

# social-cards/references/source-adaptation.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/references/source-adaptation.md")"
cat > "{{SYNC_ROOT}}/skills/social-cards/references/source-adaptation.md" <<'AGENT_LAZYPACK_SOCIAL_CARDS_REFERENCES_SOURCE_ADAPTATION_MD_6047167E40'
---
title: Social Cards Source Adaptation
date: 2026-05-25
updated: 2027-01-02
type: reference
tags:
  - codex
  - skills
  - social-cards
---

# 來源與改編紀錄

## 授權要求的署名（CC BY-NC-SA 4.0）

- 原作者：Raymond Hou（雷蒙）
- 原作：社群圖卡技能套件 `skills/social-cards/`（上游快照 `b2cd801`；上游 repo 自 2026-11 起已無法存取）
- 素材來源連結：`https://cc.lifehacker.tw`
- 授權：CC BY-NC-SA 4.0（`https://creativecommons.org/licenses/by-nc-sa/4.0/`）：可個人使用、學習與分享，禁止商業用途；改作要用同一授權釋出
- 本技能是改作：模板與截圖腳本經本機修改（見下方〈本機修改〉），改作部分同樣以 CC BY-NC-SA 4.0 授權（`package.json` 的 `license`）
- 這份套件取自一份外部教材附的技能範例；教材本身的名稱、網址與章節不記在這裡

## 轉成三 Agent 共用技能

- 共用主版本：`{{SYNC_ROOT}}/skills/social-cards`，經 Codex、Claude、AntiGravity 三個原生 skills 入口載入。
- 只給單一專案用時，改放 `<project-root>/000_Agent/skills/social-cards`，當成該專案的可攜技能。
- 名稱由上游的 `cards` 改成 `social-cards`，顯示名 Social Cards；顯式呼叫用 `$social-cards`，不匯入 `$cards` 別名。
- 拿掉來源工具專用的 frontmatter 欄位與 slash command 假設；`/cards` 只當觸發語。
- 上游 `blue-dark`、`orange-light` 兩套模板照上游同步；本機原有的 Pantone 285C `brand-dark`、`brand-light` 保留為相容模板。

## 上游安裝說明 → 本機做法

| 上游做法 | 本機做法 |
|---|---|
| 裝到來源工具的全域 skills 路徑 | 裝在 `{{SYNC_ROOT}}/skills/social-cards`，三個原生入口都指向它 |
| 裝到 `000_Agent/skills` | 只限專案本地或助手本地流程；不 symlink 到全域 skills |
| 資料夾改名 `cards` | 改名 `social-cards` |
| `/cards` slash command | 只當觸發語，靠技能 metadata 觸發 |
| 在技能資料夾 `npm install playwright` 並下載 Chromium | Playwright 套件裝在本機共用資料區 `$AGENT_DATA_HOME/social-cards/`（`scripts/setup-runtime.mjs`），技能資料夾只留 `package.json`；瀏覽器用 Playwright 共用快取裡已有的 Chromium 或這台已安裝的 Chrome，不在技能資料夾另外下載 |
| 檢查核心檔案存在 | `node --test tests/`（單元測試＋有瀏覽器時的端到端測試） |
| Playwright 截 2x PNG | 先跑截圖前檢查，全部通過才截 2x PNG（2026-11-28 在暫存資料夾驗證：16 個模板填入內容後全數通過，溢出、裁圖、拉伸、缺圖、帳號不符、網路資源、退回系統字型都會擋下） |

## 本機修改（2026-11-28）

- 8 個上游模板寫死的作者社群帳號改成中性佔位 `@yourhandle`；截圖前會擋下仍是佔位的帳號與「標題標題」「內文內文」等佔位字。
- 拿掉 Google Fonts 連結：Inter 與 Noto Sans TC 改放在 `assets/fonts/`（SIL OFL 1.1，授權檔同資料夾），截圖時離線載入並確認真的用上。
- 圖片區由 `object-fit: cover` 改成 `contain`，不裁掉使用者的截圖。
- `blue-dark`、`brand-dark` 的 `content-image` 底部留白加大，圖片區不再壓到帳號。
- `screenshot.mjs` 改寫：截圖前檢查文字溢出、重疊、圖片載入與裁切、佔位字、帳號、字型與網路資源；任一張有問題整批不出 PNG；HTML 預設保留，`--clean-html` 才移到垃圾桶。

## 本機修改（2027-01-02）

- 截圖前檢查加上：截斷的圖片檔、不存在的背景圖、字型裡沒有的字與私用區字元、`::before`／`::after` 的字型、一檔多卡；字型改成逐段文字查，並認得字型的中英文名稱；匯出不用 GPU；卡片用到的每個本機檔都查存在與截斷；匯出不蓋掉不是自己產生的檔。

## 品牌色

- Pantone：Pantone 285C
- Digital HEX：`#0072CE`
- RGB：`0, 114, 206`

使用者選 Pantone 285C 品牌模板時用 `#0072CE` 當主色；選 `blue-dark`、`orange-light` 時用上游配色。
AGENT_LAZYPACK_SOCIAL_CARDS_REFERENCES_SOURCE_ADAPTATION_MD_6047167E40

# social-cards/references/upstream-readme.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/references/upstream-readme.md")"
cat > "{{SYNC_ROOT}}/skills/social-cards/references/upstream-readme.md" <<'AGENT_LAZYPACK_SOCIAL_CARDS_REFERENCES_UPSTREAM_README_MD_7C2DACA41D'
# 上游說明摘要（改寫，不是原文）

原作者：Raymond Hou（雷蒙）｜授權：CC BY-NC-SA 4.0｜署名與來源連結見 `source-adaptation.md`。
本檔用自己的話整理上游技能說明裡和使用有關的部分，取代原先整份照貼的快照（2026-11-28）；推廣、課程與訂閱等內容不收。

## 上游想解決的事

把一篇文章或筆記交給 AI，由它拆成一組風格一致的 IG 圖卡，先在瀏覽器預覽、改到滿意，再匯出可直接發布的 2x PNG，省掉在設計軟體裡挑模板、對齊、調字的時間。

## 上游提供的內容

- 兩套配色：深色藍黑系（偏教學、工具介紹）與明亮橘白系（偏觀點、心得）。
- 四種版型：封面、純文字條列、文字加圖片、結尾呼籲。
- 上游說支援 4:5（1080×1350）與 1:1（1080×1080）兩種尺寸；實際附的模板都是 4:5，沒有 1:1 版本。
- AI 依內容決定拆幾張、每張放什麼。
- 帳號記憶：第一次設定社群帳號後，之後自動帶入。
- 一支 Playwright 截圖腳本，把 HTML 卡片截成 PNG。

## 上游的使用流程

1. 給一個網址、一個筆記檔，或直接貼文字。
2. 選配色與尺寸，確認帳號。
3. AI 列出拆卡規劃（通常 5–8 張）等使用者確認。
4. 產生預覽頁在瀏覽器打開。
5. 使用者指出要改的卡，AI 修改後重新整理。
6. 使用者說「匯出」，AI 截圖成 PNG。

## 上游的安裝方式

把技能資料夾複製到來源工具的 skills 路徑並改名 `cards`，在資料夾裡初始化 npm、安裝 Playwright，再下載 Chromium。需要 Node.js。

## 本機和上游不同的地方

- 名稱是 `social-cards`，三個 Agent 共用同一份主版本。
- Playwright 套件裝在本機共用資料區，不放技能資料夾；瀏覽器用已有的，不另外下載。
- 字型內附、離線載入；截圖前有完整檢查，有問題整批不出 PNG。
- 帳號記憶落在專案的 `100_Todo/projects/social-cards/.handle`，第一次確認後寫入。
- 1:1 尺寸要另做模板（把卡片高度改成 1080 並重排），匯出時加 `--size 1:1`。
AGENT_LAZYPACK_SOCIAL_CARDS_REFERENCES_UPSTREAM_README_MD_7C2DACA41D

# social-cards/scripts/card_checks.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/scripts/card_checks.mjs")"
cat > "{{SYNC_ROOT}}/skills/social-cards/scripts/card_checks.mjs" <<'AGENT_LAZYPACK_SOCIAL_CARDS_SCRIPTS_CARD_CHECKS_MJS_0D7404E818'
// social-cards 截圖前檢查的判斷邏輯。量測在瀏覽器裡做（collectCardMeasurements），
// 判斷在這裡用純函式做，方便 node --test 不開瀏覽器就能測。

import { existsSync, readFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { aliasKey } from './card_fonts.mjs';
import { availableWeights, bundledFamilies, familyKey, nearestWeight } from './fonts.mjs';

export const CARD_SIZES = { '4:5': { width: 1080, height: 1350 }, '1:1': { width: 1080, height: 1080 } };

// 文字最小字級（px）與主標題字數上限；SKILL.md 規定標題約 10 字、禁止用縮小字來硬過檢查。
// 主標題一行最多 MAX_TITLE_CHARS 字；已經用 <br> 拆行的標題看最長一行，但總字數超過 MAX_TITLE_TOTAL_CHARS 仍提醒拆卡。
export const MIN_FONT_SIZE = 24;
export const MAX_TITLE_CHARS = 20;
export const MAX_TITLE_TOTAL_CHARS = 40;
// 刻意的小裝飾字（頁碼、符號）在元素加 data-decorative：下限放寬，但字數有上限，避免把內文標成裝飾來過關。
// 每個元素 8 字（含偽元素的字）夠放「01 / 05」這類頁碼；整張卡合計 16 字＝頁碼加幾個符號，
// 再多就是在用小字放內容，拆成好幾個元素也一樣擋。
export const DECORATIVE_MIN_FONT_SIZE = 16;
export const DECORATIVE_MAX_CHARS = 8;
export const DECORATIVE_MAX_TOTAL_CHARS = 16;

export const PLACEHOLDERS = [
  { re: /@yourhandle/i, message: '帳號還是範本佔位 @yourhandle' },
  { re: /副標題副標題/, message: '副標題還是範本佔位字「副標題副標題」' },
  { re: /標題標題/, message: '標題還是範本佔位字「標題標題」' },
  { re: /內文內文/, message: '內文還是範本佔位字「內文內文」' },
  { re: /your-screenshot\.png/i, message: '圖片還是範本佔位 your-screenshot.png' },
];

// 只剩一組的佔位字（整個元素只寫「標題」「副標題」「內文」）：只提醒，不擋（真的有人拿它當內容時照樣能匯出）。
export const LONE_PLACEHOLDER = /^(?:[【\[（(]?(?:請輸入|your)?[主副小大]?(?:標題|內文|title|subtitle|heading|body ?text)(?:文字|[一二三四五六0-9])?[】\]）)]?[?？!！:：。.]*|loremipsum.*)$/i;
// 字色和底色的對比（WCAG 算法，1 是同色、21 是黑白）低於這個值算「幾乎相同」；範本最淡的帳號字是 1.5 上下。
export const NEAR_SAME_CONTRAST = 1.3;
// 蓋在字上面的色塊、字後面的底：不透明度到這個值才算實色。
export const OPAQUE_ALPHA = 0.9;
// 圖片在卡片上畫得比原圖大超過這個倍數就提醒會糊（CSS 像素；匯出是 2 倍，所以成品裡是 3 倍以上）。
export const UPSCALE_LIMIT = 1.5;

const EMOJI_FONTS = ['applecoloremoji', 'notocoloremoji', 'segoeuiemoji', 'segoeuisymbol', 'twemoji'];
const GENERIC_FAMILIES = new Set(['serif', 'sans-serif', 'monospace', 'cursive', 'fantasy', 'system-ui', 'emoji',
  'math', 'fangsong', 'ui-serif', 'ui-sans-serif', 'ui-monospace', 'ui-rounded', '-apple-system', 'blinkmacsystemfont']);

export function usage() {
  return [
    '用法：node scripts/screenshot.mjs <圖卡資料夾> [選項]',
    '  --handle @帳號     每張卡的帳號都要等於這個（沒給時找資料夾或上兩層的 .handle）',
    '  --size 4:5|1:1    卡片尺寸（預設 4:5＝1080×1350；1:1＝1080×1080）',
    '  --check-only      只做檢查，不產出 PNG',
    '  --clean-html      匯出成功後把 HTML 與 preview.html 移到垃圾桶（預設保留，可再編輯）',
    '  --browser <路徑>   指定 Chromium 系瀏覽器執行檔（也可設 SOCIAL_CARDS_BROWSER）',
    '  --fix-spacing     先把卡片裡中文緊貼英文、數字的地方補上半形空白（就地改 HTML，只動文字節點），再照常檢查；',
    '                    使用者逐字給的標題與文案先在那個元素加 data-verbatim，分不清是誰寫的就不要用這個選項',
    '  --allow-spacing <片段> <理由>   這個片段裡的緊貼處不補空白也放行（可重複）。片段照檢查列出的那一處寫，',
    '                    只寫「AI」「3」這種太短的片段，與空的、不到 4 個字或 TODO 這類佔位的理由都不放行（結束碼 1）；放行幾處、在哪一行會印出來',
    '任何一張卡有問題（文字溢出、圖片被裁或沒載入、佔位字、帳號不符、字型沒載入、引用網路資源、中英文之間沒留空白）',
    '就整批停下、列出是哪張哪裡，不產出任何 PNG。',
  ].join('\n');
}

export function parseArgs(argv) {
  const opts = { folder: null, handle: null, size: '4:5', checkOnly: false, cleanHtml: false, browser: null, help: false,
    fixSpacing: false, allowSpacing: [], allowed: [], allowReasons: [], allowErrors: [], errors: [] };
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    const next = () => {
      i += 1;
      if (i >= argv.length) opts.errors.push(`${arg} 後面要接值`);
      return argv[i];
    };
    if (arg === '--help' || arg === '-h') opts.help = true;
    else if (arg === '--handle') opts.handle = next();
    else if (arg === '--size') opts.size = next();
    else if (arg === '--check-only') opts.checkOnly = true;
    else if (arg === '--clean-html') opts.cleanHtml = true;
    else if (arg === '--keep-html') opts.cleanHtml = false;
    else if (arg === '--browser') opts.browser = next();
    else if (arg === '--fix-spacing') opts.fixSpacing = true;
    else if (arg === '--allow-spacing') {
      const piece = next();
      opts.allowed.push([piece, next()]);
    }
    else if (arg.startsWith('--')) opts.errors.push(`不認得的選項 ${arg}`);
    else if (!opts.folder) opts.folder = arg;
    else opts.errors.push(`多了一個參數 ${arg}`);
  }
  const { fine, wrong } = spacingAllowances(opts.allowed.map(([piece, reason]) => [piece ?? '', reason ?? '']));
  opts.allowSpacing = fine;
  // 放行得了的那幾個理由（和 allowSpacing 同順序）；說不通的另外放，不算用法錯誤：結束碼和其他技能一樣是 1
  opts.allowReasons = opts.allowed.filter(([piece, reason]) => !spacingAllowances([[piece ?? '', reason ?? '']]).wrong.length)
    .map(([, reason]) => String(reason).trim());
  opts.allowErrors = wrong.map((message) => `--allow-spacing：${message}`);
  if (opts.size && !CARD_SIZES[opts.size]) opts.errors.push(`--size 只能是 ${Object.keys(CARD_SIZES).join(' 或 ')}`);
  if (opts.handle && !opts.handle.startsWith('@')) opts.handle = `@${opts.handle}`;
  if (!opts.folder && !opts.help) opts.errors.push('要給圖卡資料夾');
  return opts;
}

export function findHandle(folder) {
  let dir = resolve(folder);
  for (let depth = 0; depth < 3; depth += 1) {
    const file = join(dir, '.handle');
    if (existsSync(file)) {
      const value = readFileSync(file, 'utf8').trim().split(/\r?\n/)[0].trim();
      if (value) return { handle: value.startsWith('@') ? value : `@${value}`, path: file };
    }
    const parent = dirname(dir);
    if (parent === dir) break;
    dir = parent;
  }
  return null;
}

export function stripComments(html) {
  return html.replace(/<!--[\s\S]*?-->/g, '');
}

// 沒指定風格時預設用的兩套範本的主色（標題、裝飾線、底部光暈用的那個顏色）。只放技能自己範本的色碼；
// tests 會確認每個色碼真的在該套的四個範本裡，範本改色時這裡要一起改。brand-* 是使用者指名才用的相容範本，不列。
export const TEMPLATE_MAIN_COLORS = { 'orange-light': '#E27F2E', 'blue-dark': '#4AB897' };

// 卡片原始碼裡還留著哪幾套預設範本的主色（HTML 與 CSS 註解不算）。同一個顏色的其他寫法也算：
// 帶透明度的八碼色碼（#E27F2E80）、rgb()／rgba()（範本的光暈就是用 rgba 寫的同一個顏色）。
export function templateColorsLeft(html) {
  const source = stripComments(html).replace(/\/\*[\s\S]*?\*\//g, '');
  return Object.entries(TEMPLATE_MAIN_COLORS)
    .filter(([, color]) => {
      const [r, g, b] = [1, 3, 5].map((at) => parseInt(color.slice(at, at + 2), 16));
      const hex = new RegExp(`${color}(?:[0-9a-f]{2})?(?![0-9a-f])`, 'i');
      const rgb = new RegExp(`rgba?\\(\\s*${r}\\s*[,\\s]\\s*${g}\\s*[,\\s]\\s*${b}\\s*(?:[,/][^)]*)?\\)`, 'i');
      return hex.test(source) || rgb.test(source);
    })
    .map(([theme, color]) => `${theme} ${color}`);
}

// ==== spacing-core begin ====
// 中文和英文字母、數字之間的半形空白。判斷規則和各技能 Python 檢查裡的 spacing-core 相同（同一張案例表把關），這一份是 Node 版。
// 規則：中文字緊貼英文字母或數字（兩個方向、隔著 ** 粗體記號也算）就是一處；全形英數先當成半形再判，訊息用原文。
// 不算的：成對的 ``` 程式碼區塊（落單的一行 ``` 不當程式碼，用 spacingLoneFence 找出來提醒）、> 引用行、反引號、
// $…$ 與 \(…\) 算式、{{樣板}}、{欄位}、「」『』裡照抄的原話、〔？聽不準的詞〕、<!-- 註解 -->、Markdown 裡的 HTML 標籤、信箱，
// 以及下面這些「整個本體連同裡面的中文」：網址（主機那一段只有英數，第一個 / ? # 之後到空白或全形標點為止；
// example.com/… 這種沒寫協定的也算）、Markdown 連結與圖片的目標 (…)、[[雙鏈]]、#標籤（不是數字開頭）、
// @帳號（英數開頭的只算英數那一段；中文開頭的要整串到空白為止都沒有英文字母才算，例如 @王小明3號）、
// ~/ ./ ../ 或 / 開頭的路徑（到空白或全形標點為止）、其他路徑（中文那一段後面還有 / 或有副檔名才算路徑的一部分；
// 檔名或結尾的 / 前面緊貼的中文路徑段也算，例如 素材/第3週/圖1.png、第3章/）、檔名與網域。
// 中文名稱接數字的檔名（圖3.png、附件2.pdf、錄音001.wav）要是常見的副檔名才算檔名。
// 要報的：日期與比例（3/31、24/7）、量詞（共3堂）、一般引號 "…" 裡的字、AI/ML、pull/push 這類斜線並列的詞、
// 1.AI、Mr.Wang 這種不是檔名的寫法、連結文字兩側（[ 與 ](…) 當成透明的）、排名#1 這種數字開頭的、
// 帳號或主機名稱後面直接接的中文句子（@arry看更多AI工具、https://example.com我們來看第3章）。
// 分不出來而照舊不動的：網址第一個 / 之後直接接的中文（https://example.com/我們來看第3章 當成網址的一部分）、
// ](…) 裡的字（當成連結目標）、沒有副檔名也沒有結尾 / 的中文路徑（素材/第3週 照報）。
const SP_CJK = '\\u3400-\\u4dbf\\u4e00-\\u9fff';
const SP_WIDE = '\\u3000-\\u303f\\uff00-\\uffef';
export const SP_SHOWN = 30; // 每次最多列幾處，其餘只報「還有 N 處」
const SP_FULLWIDTH = /[\uff10-\uff19\uff21-\uff3a\uff41-\uff5a]/g;
const SP_FENCE = /^[ \t]*(```|~~~)[^\n]*/gm;
const SP_QUOTE_LINE = /^[ \t]*>[^\n]*/gm;
// 成對記號：每一條的內文都不含自己的開頭記號，配不到時只掃到下一個開頭就放棄。
const SP_SPANS = new RegExp([
  '`[^`\\n]*`',
  '\\$\\$[^$]*\\$\\$',
  `\\$[^$\\n${SP_WIDE}${SP_CJK}]+\\$`,
  '\\\\\\([^\\\\\\n]*(?:\\\\(?![()])[^\\\\\\n]*)*\\\\\\)',
  '\\\\\\[[^\\\\\\n]*(?:\\\\(?![\\[\\]])[^\\\\\\n]*)*\\\\\\]',
  '\\$?\\{\\{[^{}\\n]*\\}\\}', '\\$\\{[^{}\\n]*\\}', '\\{[^{}\\s]+\\}',
  '「[^「」\\n]*」', '『[^『』\\n]*』', '〔？[^〔〕\\n]*〕',
  '<!--[^<\\-]*(?:(?:-(?!->)|<(?!!--))[^<\\-]*)*-->',
  '\\[\\[[^\\[\\]\\n]*\\]\\]',
  '\\[(?=[^\\[\\]\\n]*\\]\\()',
  '\\]\\([^()\\n]*(?:\\([^()\\n]*\\)[^()\\n]*)*\\)',
  '</?[A-Za-z][A-Za-z0-9:\\-]*(?:[ \\t][^<>\\n]*)?/?>',
  `(?:https?://|www\\.)[^\\s<>"()/?#\\x00\\x01${SP_WIDE}${SP_CJK}]*`
    + `(?:[/?#](?:[^\\s<>"()\\x00\\x01${SP_WIDE}]+|\\([^\\s<>"()\\x00\\x01${SP_WIDE}]*\\))*)?`,
  `#(?<![A-Za-z0-9_/&#@].)[A-Za-z_${SP_CJK}][A-Za-z0-9_${SP_CJK}]*(?:[.\\-/][A-Za-z0-9_${SP_CJK}]+)*`,
  `@(?<![A-Za-z0-9_/&#@${SP_CJK}].)[${SP_CJK}][0-9_${SP_CJK}]*(?:[.\\-/][0-9_${SP_CJK}]+)*(?![A-Za-z0-9_.\\-/${SP_CJK}])`,
  `@(?<![A-Za-z0-9_/&#@${SP_CJK}].)[A-Za-z0-9_]+(?:[.\\-/][A-Za-z0-9_]+)*`,
  `@(?<=[${SP_CJK}].)[A-Za-z0-9_]+(?:[.\\-][A-Za-z0-9_]+)*`,
].join('|'), 'gi');
const SP_CHUNK = /[A-Za-z0-9_.~+\-/@#%]+/g;
const SP_MAIL = /^[A-Za-z0-9_.%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)+$/;
const SP_HASH = /^#[A-Za-z0-9_.\-]+$/;
const SP_SEGMENT = /^[a-z][a-z0-9\-]{2,}$/;
const SP_EXT = /^(?:[a-z][a-z0-9]{1,4}|[A-Z][A-Z0-9]{1,4})$/;
const SP_STEM = new RegExp(`[A-Za-z0-9_\\-${SP_CJK}]`);
const SP_HAN = new RegExp(`[${SP_CJK}]`);
// 中文名稱接數字的檔名（圖3.png）只認這些副檔名：步驟1.open、第1.AI 這種編號後面接英文字的寫法照報。
const SP_FILE_EXT = new Set(('png jpg jpeg gif webp svg heic bmp tif tiff pdf doc docx xls xlsx ppt pptx csv tsv txt md json yaml yml xml html htm '
  + 'zip rar mp3 mp4 m4a m4v mov wav aac flac ogg webm mkv avi srt vtt py js ts sh key epub psd').split(' '));
const SP_BACK = 200; // 檔名前面緊貼的路徑段最多往回看幾個字
const SP_ROOT = /^(?:~\/|\.\.?\/)/;
const SP_DOMAIN = /^(?:[A-Za-z0-9\-]+\.)+[A-Za-z]{2,}\//;
const SP_TAIL = new RegExp(`[A-Za-z0-9_.~+\\-/@#%?=&:${SP_CJK}]*`, 'y');
const SP_TAIL_FILE = /[^/]*?\.[A-Za-z][A-Za-z0-9]{1,4}(?![A-Za-z0-9_\-])/y;
const SP_BEFORE_ROOT = new RegExp(`[A-Za-z0-9_${SP_CJK}]`);
// [ 與 ](…) 蓋成 \x01：交界照樣隔著它們判（連結文字兩側要留空白），其餘蓋成 \x00。
const SP_GAP = new RegExp(`(?=([${SP_CJK}](?:[A-Za-z0-9]|[*\\x01]\\*{0,2}\\x01*\\*{0,3}[A-Za-z0-9])`
  + `|[A-Za-z0-9](?:[${SP_CJK}]|[*\\x01]\\*{0,2}\\x01*\\*{0,3}[${SP_CJK}])))`, 'g');
const SP_STOP = '\x00，。；：！？、,;:!?（）()「」『』｜|';
const SP_SPACE = /\s/;
const SP_ALNUM = /[A-Za-z0-9]/;

// 一串英數與 . / @ # 這類符號裡，開頭幾個字不用補空白（信箱、路徑、檔名、網域）；0 是照常判斷。before 是這一串前面那個字。
function spExempt(chunk, before = '') {
  const core = chunk.replace(/\.+$/, '');
  if (!core || core[0] === '@') return 0;
  // 數字開頭的色碼與標籤（#4AB897）；只有數字的 #1 是排名，照常判斷
  if (core[0] === '#') return SP_HASH.test(core) && /[A-Za-z]/.test(core) ? core.length : 0;
  if (core.includes('@')) return SP_MAIL.test(core) ? core.length : 0;
  if (core.includes('/')) {
    // 路徑至少要有英文字母（3/31、2027/1/2、24/7 是日期與比例），而且看得出是路徑：
    // / ~ . 開頭、/ 結尾、含 . 或 _，或有兩個以上的 / 而且有一段是三個字以上的小寫字
    // （AI/ML、A/B、iOS/Android、pull/push 是並列的詞）。
    if (!/[A-Za-z]/.test(core)) return 0;
    if ('/~.'.includes(core[0]) || core.endsWith('/') || core.includes('.') || core.includes('_')) return core.length;
    const parts = core.split('/', 8);
    return parts.length > 2 && parts.some((part) => SP_SEGMENT.test(part)) ? core.length : 0;
  }
  if (/[~+#%]/.test(core) || core.includes('..')) return 0;
  // 檔名與網域：名稱.副檔名（副檔名是字母開頭的 2 到 5 個英數字，全小寫或全大寫；名稱要有字母）。
  // 1.AI、2.GPT 是編號，Mr.Wang 是稱呼，vs.AI 是兩個詞；.env 這類點開頭的檔名要全小寫（.NET 不算）。
  const cut = core.lastIndexOf('.');
  if (cut < 0 || !SP_EXT.test(core.slice(cut + 1))) return 0;
  if (cut === 0) return /[a-z]/.test(core) && !/[A-Z]/.test(core) ? core.length : 0;
  const stem = core.slice(0, cut);
  if (!/[A-Za-z]/.test(stem)) {
    // 名稱沒有字母：前面緊貼中文字而且是常見副檔名才是檔名（圖3.png、附件2.pdf）；1.AI、第1.AI 是編號
    return before && SP_HAN.test(before) && SP_FILE_EXT.has(core.slice(cut + 1).toLowerCase()) ? core.length : 0;
  }
  if (/[A-Z]/.test(core[cut + 1]) && /[a-z]/.test(stem)) return 0; // 小寫名稱配大寫副檔名（vs.AI）
  return core.length;
}

// 路徑的英數那一串到 end：連同後面的中文一起算到哪裡。rooted 是 ~/ ./ ../ / 開頭或網域開頭（整串到空白為止）。
function spPathEnd(masked, end, rooted) {
  SP_TAIL.lastIndex = end;
  const tail = SP_TAIL.exec(masked)[0];
  if (rooted) return end + tail.replace(/\.+$/, '').length;
  const keep = tail.lastIndexOf('/') + 1; // 中文那一段後面還有 / 才算路徑的一部分
  SP_TAIL_FILE.lastIndex = keep;
  const named = SP_TAIL_FILE.exec(tail); // 或最後一段有副檔名
  return end + (named ? named.index + named[0].length : keep);
}

// at 前面緊貼的路徑段（素材/第3週/）從哪裡開始；沒有跨過任何 / 就回 at。
// 只跨過有一側是中文字的 /（3/4、2027/1/2 是日期與比例，AI/ML 是並列的詞）。
function spPathStart(masked, at, floor) {
  const stop = Math.max(floor, at - SP_BACK);
  let lo = at;
  let start = at;
  while (lo > stop) {
    const ch = masked[lo - 1];
    if (ch === '/') {
      if (!((lo > 1 && SP_HAN.test(masked[lo - 2])) || (lo < masked.length && SP_HAN.test(masked[lo])))) break;
      start = lo - 1;
    } else if (!SP_STEM.test(ch)) break;
    lo -= 1;
  }
  return start < at ? lo : at;
}

// 把 spans（[起, 迄]，照起點排好）蓋成等長的 fill。
function spMasked(text, spans, fill = '\x00') {
  const out = [];
  let at = 0;
  for (const [from, hi] of spans) {
    if (hi <= at) continue;
    const lo = Math.max(from, at);
    out.push(text.slice(at, lo), fill.repeat(hi - lo));
    at = hi;
  }
  out.push(text.slice(at));
  return out.join('');
}

// { masked, points }：points 是每一處交界 [起點, 長度, 該插入空白的位置]。
// hide：另外不看的 [起, 迄]。allow：放行的片段，整個落在某一次出現裡面的交界不算（片段邊上的交界照算）。
// quoteLines=false：行首的 > 不是引用行（HTML 的文字節點）。
// used 給一個陣列就記下放行掉的 [第幾個片段, 那一次出現的位置]；同一次出現放掉幾個交界都只記一筆。
export function spacingPoints(text, hide = [], allow = [], quoteLines = true, used = null) {
  const half = (value) => String(value).replace(SP_FULLWIDTH, (ch) => String.fromCharCode(ch.charCodeAt(0) - 0xfee0));
  let masked = half(text);
  let spans = hide.map((span) => [span[0], span[1]]);
  const allowed = [];
  allow.forEach((raw, index) => {
    const piece = half(raw);
    let at = piece ? masked.indexOf(piece) : -1;
    while (at >= 0) {
      const stop = at + piece.length;
      // 片段開頭或結尾是英數時，不算更長的英數詞裡面的那一次（放行「3堂」不連「13堂」一起放）
      if (!((at && SP_ALNUM.test(piece[0]) && SP_ALNUM.test(masked[at - 1]))
        || (stop < masked.length && SP_ALNUM.test(piece[piece.length - 1]) && SP_ALNUM.test(masked[stop])))) allowed.push([at, stop, index]);
      at = masked.indexOf(piece, stop);
    }
  });
  let fence = null;
  for (const match of masked.matchAll(SP_FENCE)) {
    if (fence === null) fence = [match[1], match.index];
    else if (match[1] === fence[0]) {
      spans.push([fence[1], match.index + match[0].length]);
      fence = null;
    }
  }
  if (quoteLines) for (const match of masked.matchAll(SP_QUOTE_LINE)) spans.push([match.index, match.index + match[0].length]);
  if (spans.length) masked = spMasked(masked, spans.sort((a, b) => a[0] - b[0] || a[1] - b[1]));
  spans = [];
  const clear = [];
  for (const match of masked.matchAll(SP_SPANS)) {
    const first = masked[match.index];
    const link = first === ']' || (first === '[' && match[0].length === 1);
    (link ? clear : spans).push([match.index, match.index + match[0].length]);
  }
  if (spans.length) masked = spMasked(masked, spans);
  if (clear.length) masked = spMasked(masked, clear, '\x01');
  spans = [];
  let done = 0;
  for (const match of masked.matchAll(SP_CHUNK)) {
    let lo = match.index;
    const chunk = match[0];
    const end = lo + chunk.length;
    if (lo < done || (!/[/.@]/.test(chunk) && chunk[0] !== '#')) continue;
    const size = spExempt(chunk, lo ? masked[lo - 1] : '');
    const rooted = SP_ROOT.test(chunk) || (chunk[0] === '/' && !(lo && SP_BEFORE_ROOT.test(masked[lo - 1])));
    let hi;
    if (chunk.includes('/') && (size === chunk.length || (rooted && !size))) {
      hi = spPathEnd(masked, end, rooted || SP_DOMAIN.test(chunk));
      if (!size && hi === end) continue; // 只有 ./ ../ / 而後面沒有東西：不是路徑
      if (chunk[0] === '/' && !rooted) lo = Math.min(lo, spPathStart(masked, lo + 1, done)); // 「素材/第3週/img/a.png」：/ 前面的中文路徑段
    } else if (size) {
      hi = lo + size;
      if (masked[lo] === '.' && lo) {
        // 「第3章.md」「報告v2.md」：副檔名前面緊貼的中英數字是檔名的一部分
        const floor = Math.max(done, lo - 40);
        while (lo > floor && SP_STEM.test(masked[lo - 1])) lo -= 1;
      }
      if (!chunk.includes('@') && chunk[0] !== '#') lo = spPathStart(masked, lo, done); // 「素材/第3週/圖1.png」：檔名前面的中文路徑段
    } else if (chunk === '/' && lo && SP_HAN.test(masked[lo - 1])
      && (end === masked.length || SP_SPACE.test(masked[end]) || SP_STOP.includes(masked[end]))) {
      hi = end;
      lo = spPathStart(masked, end, done); // 「第3章/」「素材/第3週/」：結尾的 / 是資料夾
    } else continue;
    spans.push([lo, hi]);
    done = hi;
  }
  if (spans.length) masked = spMasked(masked, spans);
  let points = [];
  for (const match of masked.matchAll(SP_GAP)) {
    const at = match.index;
    const size = match[1].length;
    points.push([at, size, masked[at] > '\u2fff' ? at + 1 : at + size - 1]);
  }
  if (allowed.length && points.length) {
    allowed.sort((a, b) => a[0] - b[0] || a[1] - b[1] || a[2] - b[2]);
    const starts = [];
    const widest = [];
    for (const span of allowed) {
      starts.push(span[0]);
      widest.push(!widest.length || span[1] > widest[widest.length - 1][1] ? span : widest[widest.length - 1]);
    }
    points = points.filter((point) => {
      const k = spUpper(starts, point[0]) - 1;
      if (k < 0 || widest[k][1] < point[0] + point[1]) return true;
      const last = used && used[used.length - 1];
      if (used && !(last && last[0] === widest[k][2] && last[1] === widest[k][0])) used.push([widest[k][2], widest[k][0]]);
      return false;
    });
  }
  return { masked, points };
}

// 落單的 ``` 或 ~~~（沒有成對的那一行）在第幾行；都成對回 0。落單的不當程式碼，後面的字照常檢查。
export function spacingLoneFence(text) {
  const source = String(text);
  let fence = null;
  for (const match of source.matchAll(SP_FENCE)) {
    if (fence === null) fence = [match[1], match.index];
    else if (match[1] === fence[0]) fence = null;
  }
  return fence ? source.slice(0, fence[1]).split('\n').length : 0;
}

function spSnippets(text, masked, points) {
  const found = [];
  const end = masked.length;
  const open = (ch) => !SP_SPACE.test(ch) && !SP_STOP.includes(ch);
  let seenTo = 0;
  for (const [at, size] of points) {
    if (at < seenTo) continue;
    let lo = at;
    let hi = at + size;
    while (lo > seenTo && at - lo < 5 && open(masked[lo - 1])) lo -= 1;
    while (hi < end && hi - at < 7 && open(masked[hi])) hi += 1;
    while (hi < end && hi - at < 24 && SP_ALNUM.test(masked[hi])) hi += 1; // 把這個英文詞或數字列完，緊接的中文字一起列
    let stars = hi;
    while (stars < end && stars - hi < 3 && masked[stars] === '*') stars += 1; // 粗體記號後面緊接的中文字也一起列
    if (stars < end && masked[stars] >= '\u3400' && masked[stars] <= '\u9fff') hi = stars + 1;
    // 不切在代理對（表情符號這類佔兩個位置的字）中間
    if (lo > 0 && /[\udc00-\udfff]/.test(text[lo]) && /[\ud800-\udbff]/.test(text[lo - 1])) lo += 1;
    if (hi < end && /[\udc00-\udfff]/.test(text[hi]) && /[\ud800-\udbff]/.test(text[hi - 1])) hi -= 1;
    found.push([at, text.slice(lo, hi)]);
    seenTo = hi;
  }
  return found;
}

// 各個位置在第幾行。
function spLineOf(source) {
  const breaks = [];
  for (let at = source.indexOf('\n'); at >= 0; at = source.indexOf('\n', at + 1)) breaks.push(at);
  return (offset) => spUpper(breaks, offset - 1) + 1;
}

// [[位置, 前後一小段原文]]：擠在一起的幾個交界（「用AI做圖」）合成一處。used 給一個陣列就記下放行掉的 [第幾個片段, 行號]。
export function spacingGaps(text, hide = [], allow = [], used = null) {
  const source = String(text);
  const dropped = used ? [] : null;
  const { masked, points } = spacingPoints(source, hide, allow, true, dropped);
  if (dropped && dropped.length) {
    const lineOf = spLineOf(source);
    for (const [which, at] of dropped) used.push([which, lineOf(at)]);
  }
  return spSnippets(source, masked, points);
}

function spInsert(text, cuts) {
  const out = [];
  let last = 0;
  for (const cut of cuts) {
    out.push(text.slice(last, cut));
    last = cut;
  }
  out.push(text.slice(last));
  return out.join(' ');
}

// { text, count }：只在該報的交界插入一個半形空白，其他字元不動。
export function spacingFix(text, hide = [], allow = []) {
  const source = String(text);
  const { points } = spacingPoints(source, hide, allow);
  return { text: spInsert(source, points.map((point) => point[2])), count: points.length };
}

// 最多列 SP_SHOWN 處，其餘寫「還有 N 處」。
export function spacingListed(spots, joiner = '、') {
  const more = spots.length - SP_SHOWN;
  return spots.slice(0, SP_SHOWN).join(joiner) + (more > 0 ? `…還有 ${more} 處` : '');
}

const SP_REASON_MIN = 4; // 放行理由至少幾個字（不算空白與標點）
const SP_REASON_EMPTY = new Set(('x xx xxx xxxx ok okay yes no na none null nil todo tbd fixme wip tmp temp test testing asdf asdfg qwer qwert '
  + 'abc abcd aaaa same ditto reason why because skip ignore allow pass 同上 待補 待定 待填 待確認 理由 原因 沒有 '
  + '沒有理由 不知道 略 無 測試 隨便 就是這樣 不用 不需要 放行 略過 忽略').split(' '));
const SP_REASON_LEAD = ['todo', 'tbd', 'fixme', '待補', '待定', '待填', '同上'];

// 放行理由說不通的原因（空字串是可以）：不算空白與標點至少 SP_REASON_MIN 個字，而且不是 x、ok、TODO、n/a、同上、待補這類佔位詞。
export function spacingReasonGap(reason) {
  const raw = String(reason ?? '');
  const half = raw.replace(SP_FULLWIDTH, (ch) => String.fromCharCode(ch.charCodeAt(0) - 0xfee0)).toLowerCase();
  const bare = [...half].filter((ch) => /[\p{L}\p{N}]/u.test(ch));
  if (!bare.length) return '是空的';
  const word = bare.join('');
  if (SP_REASON_EMPTY.has(word) || SP_REASON_LEAD.some((lead) => word.startsWith(lead)) || new Set(bare).size === 1) {
    return `「${raw.trim()}」只是佔位詞：請寫出這裡為什麼不留空白（例如「產品正式名稱」）`;
  }
  if (bare.length < SP_REASON_MIN) return `「${raw.trim()}」太短：至少 ${SP_REASON_MIN} 個字，寫出這裡為什麼不留空白（例如「產品正式名稱」）`;
  return '';
}

// 放行參數 [[片段, 理由]] → { fine: 放行的片段, wrong: 說不通的參數 }。
// 片段是空的、理由說不通（spacingReasonGap）、片段本身沒有緊貼處（只寫 AI、3）不放行。
export function spacingAllowances(pairs) {
  const fine = [];
  const wrong = [];
  for (const [piece, reason] of pairs) {
    if (!(piece && String(piece).trim())) wrong.push('放行參數沒有寫片段');
    else if (!(reason && String(reason).trim())) wrong.push(`「${piece}」的放行理由是空的`);
    else if (!spacingPoints(String(piece)).points.length) {
      wrong.push(`「${piece}」太短：片段要照檢查訊息列出的那一處寫，至少含交界兩側各一個字（例如「用AI」），只寫「AI」「3」不放行`);
    } else if (spacingReasonGap(reason)) wrong.push(`「${piece}」的放行理由${spacingReasonGap(reason)}`);
    else fine.push(String(piece));
  }
  return { fine, wrong };
}

// 每個放行片段放掉幾處（片段出現而且真的放掉交界的地方，一次出現算一處）、在哪：[[片段, 幾處, 「第 3、7 行」或空字串]]。
// used 是 spacingGaps／spacingHtmlScan 記下的 [第幾個片段, 行號]。
export function spacingAllowed(pieces, used) {
  return pieces.map((piece, index) => {
    const lines = used.filter((entry) => entry[0] === index).map((entry) => entry[1]);
    const shown = [...new Set(lines)].sort((a, b) => a - b);
    return [piece, lines.length, shown.length ? `第 ${shown.slice(0, SP_SHOWN).join('、')} 行` : ''];
  });
}

// ---- HTML ----
// 看得到的字：粗體、連結這類行內標籤前後的字接起來看。兩種情形不接（版面上本來就分開）：
// 一、開頭的行內元素（它在上一層元素裡前面沒有字，或前面剛斷開；而且前一個字不是中文字或英數）後面緊接另一個行內元素，
//     例如 <span class="num">1</span><span>同一客戶</span>、一排標籤；
// 二、開頭的行內元素有 class、內容只有編號（1、01、12.），後面直接接字，例如 <span class="tn">00</span>總覽。
// 「第<span>3</span><span>章</span>」的 3 緊貼在字後面，不是開頭的元素，兩側都接起來看。
// 文字節點裡行首的 >（&gt;）不是引用行。
// 不看的：script、style、textarea（當原始文字，只找它自己的結束標籤）、code、pre、kbd、samp、var、上下標、math、
// 引文（blockquote、q）、template、noscript、註解、屬性值，以及標了 data-verbatim 或 data-spacing-ignore 的元素
// （值寫 false 不算）、aria-hidden="true" 的裝飾字（圖示字型）、class 有 katex、mathjax、math、formula、code、verbatim 這幾個完整名稱的元素。
// 沒寫結束標籤的 <p>、<li>、<td> 遇到下一個同層元素就收掉；略過中的元素遇到外層的結束標籤也收掉。
// 用屬性或 class 標成不看的元素要留痕跡：spacingHtmlMarks 列出每一個 data-verbatim、data-spacing-ignore、class="verbatim"
// 在第幾行、裡面幾個字；標在 <html>、<body>、<main>，或標在包住大半頁文字的外層（div、section、article、form、table）算擋下。
const words = (list) => new Set(list.split(' '));
const SP_INLINE = words('a abbr b bdi bdo cite del dfn em font i ins mark s small span strong u');
const SP_SKIP = words('script style code pre kbd samp var sub sup math textarea blockquote q template noscript');
const SP_SKIP_INLINE = words('code kbd samp var sub sup q');
const SP_RAW = { script: /<\/script(?![A-Za-z0-9:-])/gi, style: /<\/style(?![A-Za-z0-9:-])/gi, textarea: /<\/textarea(?![A-Za-z0-9:-])/gi };
const SP_VOID = words('area base br col embed hr img input link meta param source track wbr');
const SP_SKIP_CLASSES = words('katex mathjax math formula code verbatim');
const SP_OPT_OUT = ['data-verbatim', 'data-spacing-ignore'];
const SP_PAGE = words('html body main');
const SP_WRAP = words('div section article form table');
const SP_WRAP_MIN = 200; // 外層元素裡至少這麼多字、而且超過全頁一半，才算包住整頁主要內容
const SP_TOKEN = /<!--[\s\S]*?(?:-->|$)|<(\/?)([A-Za-z][A-Za-z0-9:-]*)((?:"[^"]*"|'[^']*'|[^<>"'])*)>|[^<]+|</y;
const SP_ATTR = /([^\s"'=<>/]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'>]+)))?/g;
const SP_ENTITY = /&(?:#[0-9]{1,7}|#[xX][0-9A-Fa-f]{1,6}|[A-Za-z][A-Za-z0-9]{1,31});/g;
const SP_NAMED = { nbsp: '\u00a0', ensp: '\u2002', emsp: '\u2003', thinsp: '\u2009', amp: '&', lt: '<', gt: '>', quot: '"', apos: "'" };
const SP_CLOSES_P = words('address article aside blockquote details div dl dd dt fieldset figcaption figure footer form h1 h2 h3 h4 h5 h6 '
  + 'header hr li main nav ol p pre section table ul');
const SP_SIBLINGS = { li: ['li'], dt: ['dt', 'dd'], dd: ['dt', 'dd'], td: ['td', 'th'], th: ['td', 'th'], tr: ['tr'], option: ['option'] };
const SP_SCOPE = words('ul ol dl table select button template');
const SP_P_SCOPE = words('td th table button template');
const SP_BADGE = /^\s*[0-9]{1,3}[.)]?\s*$/;
const SP_GLUED = new RegExp(`[A-Za-z0-9${SP_CJK}]`);

// 這個開始標籤把整個元素標成不看的原因：空字串是照常看，'tag' 是標籤本身不看，其餘是屬性的寫法（data-verbatim、class="verbatim"）。
function spMarked(name, attrs) {
  if (SP_SKIP.has(name)) return 'tag';
  const low = attrs.toLowerCase();
  if (!low.includes('class') && !low.includes('data-') && !low.includes('aria-hidden')) return '';
  for (const match of attrs.matchAll(SP_ATTR)) {
    const key = match[1].toLowerCase();
    const value = match[2] ?? match[3] ?? match[4] ?? '';
    if (SP_OPT_OUT.includes(key) && value.trim().toLowerCase() !== 'false') return key;
    if (key === 'aria-hidden' && value.trim().toLowerCase() === 'true') return 'aria-hidden="true"';
    if (key === 'class') {
      const hit = value.toLowerCase().split(/\s+/).find((word) => SP_SKIP_CLASSES.has(word)
        || word.startsWith('katex-') || word.startsWith('mjx-') || word.startsWith('mathjax'));
      if (hit) return `class="${hit}"`;
    }
  }
  return '';
}

function spEntity(entity) {
  const body = entity.slice(1, -1);
  if (body[0] !== '#') return Object.hasOwn(SP_NAMED, body) ? SP_NAMED[body] : entity;
  const code = /^#[xX]/.test(body) ? parseInt(body.slice(2), 16) : parseInt(body.slice(1), 10);
  if (!(code > 0 && code <= 0x10ffff) || (code >= 0xd800 && code <= 0xdfff)) return entity;
  return String.fromCodePoint(code);
}

// [換掉字元參照的文字, 每個字在原始碼裡的位置；沒有參照時是 null]
function spDecoded(token) {
  if (!token.includes('&')) return [token, null];
  const out = [];
  const places = [];
  let last = 0;
  for (const match of token.matchAll(SP_ENTITY)) {
    const plain = spEntity(match[0]);
    if (plain === match[0]) continue;
    out.push(token.slice(last, match.index));
    for (let i = last; i < match.index; i += 1) places.push(i);
    out.push(plain);
    for (let i = 0; i < plain.length; i += 1) places.push(match.index);
    last = match.index + match[0].length;
  }
  out.push(token.slice(last));
  for (let i = last; i <= token.length; i += 1) places.push(i);
  return [out.join(''), places];
}

// 第一個大於 value 的位置（list 由小到大）。
function spUpper(list, value) {
  let lo = 0;
  let hi = list.length;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (list[mid] <= value) lo = mid + 1;
    else hi = mid;
  }
  return lo;
}

// { gaps: [{ line, text }], cuts: 該插入空白的原始碼位置, unclosed: 一路沒關到檔尾的略過元素 { line, name } 或 null }
// used 給一個陣列就記下放行掉的 [第幾個片段, 行號]。
// marks 給一個陣列就記下用屬性或 class 標成不看的元素 [行號, 標籤名, 怎麼標的, 裡面幾個字]，最後一筆是 [0, '', '', 有看的字數]。
export function spacingHtmlScan(html, allow = [], used = null, marks = null) {
  const source = String(html);
  const lineOf = spLineOf(source);
  const gaps = [];
  const cuts = [];
  let pieces = [];
  const stack = [];
  const opened = new Map();
  let skipping = 0;
  // after：剛關掉的行內元素是 'lead'（開頭的元素）、'badge'（開頭的編號）或 null；seen：看過幾段有字的文字；run：斷開過幾次
  let after = null;
  let seen = 0;
  let run = 0;
  let inked = false;
  let ink = 0;
  const lastMark = () => (marks && marks.length ? marks[marks.length - 1] : null);

  const flush = () => {
    run += 1;
    inked = false;
    if (!pieces.length) return;
    const text = pieces.map((piece) => piece[0]).join('');
    const dropped = used ? [] : null;
    const { masked, points } = spacingPoints(text, [], allow, false, dropped);
    if (points.length || (dropped && dropped.length)) {
      const starts = [];
      let at = 0;
      for (const piece of pieces) {
        starts.push(at);
        at += piece[0].length;
      }
      // joined 文字第 index 個字在原始碼的位置；after 是這個字的後面。
      const place = (index, after) => {
        const k = spUpper(starts, index) - 1;
        const [, begin, places] = pieces[k];
        const local = index - starts[k] + (after ? 1 : 0);
        return begin + (places ? places[local] : local);
      };
      for (const [which, at] of dropped || []) used.push([which, lineOf(place(at, false))]);
      const first = new Map();
      for (const [start, size] of points) { // 空白補在中文字那一側
        const spot = masked[start] > '\u2fff' ? place(start, true) : place(start + size - 1, false);
        cuts.push(spot);
        first.set(start, spot);
      }
      for (const [start, snippet] of spSnippets(text, masked, points)) {
        gaps.push({ line: lineOf(first.get(start)), text: snippet.replace(/\n/g, ' ') });
      }
    }
    pieces = [];
  };
  const push = (name, skipped, at, lead = false, classed = false) => {
    stack.push([name, skipped, at, lead, classed, run, pieces.length, seen]);
    opened.set(name, (opened.get(name) || 0) + 1);
  };
  // 收掉 stack[depth:]；回傳裡面有沒有區塊層級的元素。
  const popTo = (depth) => {
    let block = false;
    while (stack.length > depth) {
      const [name, skipped] = stack.pop();
      opened.set(name, opened.get(name) - 1);
      skipping -= skipped;
      block = block || (!SP_INLINE.has(name) && !SP_SKIP_INLINE.has(name));
    }
    return block;
  };
  const nearest = (names, scope) => {
    for (let index = stack.length - 1; index >= 0; index -= 1) {
      if (names.includes(stack[index][0])) return index;
      if (scope.has(stack[index][0])) return null;
    }
    return null;
  };
  const skipRaw = (name, from) => {
    const close = SP_RAW[name];
    close.lastIndex = from;
    const hit = close.exec(source);
    return hit ? hit.index : source.length;
  };

  let pos = 0;
  while (pos < source.length) {
    SP_TOKEN.lastIndex = pos;
    const match = SP_TOKEN.exec(source);
    const start = pos;
    pos = SP_TOKEN.lastIndex;
    const name = (match[2] || '').toLowerCase();
    if (!name) {
      const token = match[0];
      if (marks && !token.startsWith('<!--')) {
        const size = token.replace(/\s+/g, '').length;
        if (!skipping) ink += size;
        else if (lastMark() && lastMark()[4]) lastMark()[3] += size;
      }
      if (!token.startsWith('<!--') && !skipping) {
        const [decoded, places] = spDecoded(token);
        if (decoded.trim()) {
          if (after === 'badge') flush();
          seen += 1;
          inked = true;
        }
        pieces.push([decoded, start, places]);
        after = null;
      }
      continue;
    }
    if (match[1]) {
      if (!opened.get(name)) {
        if (!skipping && !SP_INLINE.has(name)) flush();
        continue;
      }
      const depth = nearest([name], new Set());
      const wasSkipping = skipping;
      const entry = stack[depth];
      const block = popTo(depth);
      if (lastMark() && wasSkipping && !skipping) lastMark()[4] = false;
      if (block && !(wasSkipping && skipping)) flush();
      after = null;
      if (SP_INLINE.has(name) && !wasSkipping && !entry[1] && entry[3]) {
        after = 'lead';
        if (entry[4] && entry[5] === run && pieces.length - entry[6] <= 3
          && SP_BADGE.test(pieces.slice(entry[6]).map((piece) => piece[0]).join(''))) after = 'badge';
      }
      continue;
    }
    const attrs = match[3] || '';
    const isVoid = SP_VOID.has(name) || attrs.trimEnd().endsWith('/');
    let implied = null;
    if (SP_CLOSES_P.has(name) && opened.get('p')) implied = nearest(['p'], SP_P_SCOPE);
    if (implied === null && Object.hasOwn(SP_SIBLINGS, name) && SP_SIBLINGS[name].some((other) => opened.get(other))) {
      implied = nearest(SP_SIBLINGS[name], name === 'td' || name === 'th' ? new Set([...SP_SCOPE, 'tr']) : SP_SCOPE);
    }
    if (implied !== null) {
      popTo(implied);
      if (!skipping) {
        if (lastMark()) lastMark()[4] = false;
        flush();
      }
    }
    if (skipping) {
      if (!isVoid) {
        push(name, 0, start);
        if (Object.hasOwn(SP_RAW, name)) pos = skipRaw(name, pos);
      }
      continue;
    }
    const how = isVoid ? '' : spMarked(name, attrs);
    if (how) {
      if (marks) {
        if (lastMark()) lastMark()[4] = false;
        if (how !== 'tag') marks.push([lineOf(start), name, how, 0, true]); // 第五格：這個元素還開著（裡面的字算它的）
      }
      push(name, 1, start);
      skipping += 1;
      if (SP_INLINE.has(name) || SP_SKIP_INLINE.has(name)) pieces.push(['\x00', start, null]); // 行內的略過段：前後的字不要接在一起
      else flush();
      if (Object.hasOwn(SP_RAW, name)) pos = skipRaw(name, pos);
      continue;
    }
    if (name === 'wbr') continue;
    if (!SP_INLINE.has(name) || after) flush();
    after = null;
    if (!isVoid) {
      // 開頭的行內元素：前一個字不是中文字或英數，而且上一層元素裡前面還沒有字（或前面剛斷開）
      const last = pieces.length ? pieces[pieces.length - 1][0].slice(-1) : '';
      const glued = last !== '' && SP_GLUED.test(last);
      const parent = stack[stack.length - 1];
      const lead = SP_INLINE.has(name) && !glued && (!inked || (parent !== undefined && !parent[1] && parent[7] === seen));
      push(name, 0, start, lead, attrs.toLowerCase().includes('class'));
    }
  }
  flush();
  const open = stack.find((entry) => entry[1]);
  if (marks) {
    marks.forEach((entry) => entry.pop());
    marks.push([0, '', '', ink]);
  }
  return { gaps, cuts: cuts.sort((a, b) => a - b), unclosed: open ? { line: lineOf(open[2]), name: open[0] } : null };
}

// { note, blocked }：用屬性或 class 標成不檢查空白的元素。
// note 是一句「有 N 個元素標了不檢查…：第 3 行 <p data-verbatim>（12 個字）、…」（沒有就是空字串）；
// blocked 是每個標在 <html>、<body>、<main> 或包住大半頁文字的外層元素一句。
// found 是同一份 html 剛才 spacingHtmlScan 記下的那一份（不用再掃一次）；沒給就自己掃。
export function spacingHtmlMarks(html, found = null) {
  const marks = found || [];
  if (!found) spacingHtmlScan(html, [], null, marks);
  const total = marks.reduce((sum, entry) => sum + entry[3], 0);
  const listed = [];
  const blocked = [];
  for (const [line, name, how, size] of marks.slice(0, -1)) {
    const spot = `第 ${line} 行 <${name} ${how}>（${size} 個字）`;
    if (SP_PAGE.has(name) || (SP_WRAP.has(name) && size >= SP_WRAP_MIN && size * 2 > total)) {
      blocked.push(`${spot}標在整頁或包住大半頁文字的外層，等於這一頁都不檢查中英空白：把標記移到真正要照抄的那幾個元素上`);
    } else if (SP_OPT_OUT.includes(how) || how === 'class="verbatim"') listed.push(spot);
  }
  return { note: listed.length ? `有 ${listed.length} 個元素標了不檢查中英空白，裡面的字沒有看：${spacingListed(listed)}` : '', blocked };
}

// { html, count }：只在文字節點裡該報的交界插入一個半形空白，標籤、屬性與其他位元組不動。
export function spacingHtmlFix(html, allow = []) {
  const source = String(html);
  const { cuts } = spacingHtmlScan(source, allow);
  return { html: spInsert(source, cuts), count: cuts.length };
}
// ==== spacing-core end ====

// 一段給人看的文字裡該補空白的每一處（前後一小段原文）。
export function spacingGapsInText(text, allow = []) {
  return spacingGaps(text, [], allow).map((gap) => gap[1]);
}

// 卡片原始碼裡看得到的字：回傳 [{ line, text }]，line 是交界所在行。
export function spacingGapsInHtml(html, allow = []) {
  return spacingHtmlScan(html, allow).gaps;
}

// 還有緊貼處就不能匯出：這一行說有幾處、在哪裡、怎麼補、怎麼放行。
export function spacingProblem(gaps) {
  const spots = gaps.map((gap) => (typeof gap === 'string' ? `「${gap}」` : `第 ${gap.line} 行「${gap.text}」`));
  return `中文和英文、數字之間沒有半形空白：${spots.length} 處：${spacingListed(spots, '；')}`
    + '（自己寫的字加 --fix-spacing 自動補；使用者逐字給的標題與引文不改，在那個元素加 data-verbatim 或 data-spacing-ignore；'
    + '確定要留的加 --allow-spacing 片段 理由，片段照這裡列出的寫）';
}

// allowSpacing：--allow-spacing 放行的片段。used 給一個陣列就記下放行掉的 [第幾個片段, 行號]。
export function scanSource(html, { allowSpacing = [], used = null } = {}) {
  const problems = [];
  const warnings = [];
  const source = stripComments(html);
  const left = templateColorsLeft(html);
  if (left.length) {
    warnings.push(`主色是 ${left.join('、')}：還是範本預設色；個人風格檔有定義就照它換（使用者當次指定用預設色就不用理會）`);
  }
  for (const { re, message } of PLACEHOLDERS) {
    if (re.test(source)) problems.push(message);
  }
  if (/fonts\.(googleapis|gstatic)\.com/i.test(source)) {
    warnings.push('還連著 Google Fonts（截圖時網路會被擋，字型改由技能內附檔案載入；可刪掉那行 <link>）');
  }
  const marked = [];
  const spacing = spacingHtmlScan(html, allowSpacing, used, marked);
  if (spacing.gaps.length) problems.push(spacingProblem(spacing.gaps));
  if (spacing.unclosed) {
    warnings.push(`第 ${spacing.unclosed.line} 行的 <${spacing.unclosed.name}> 沒有結束標籤，後面的字都沒檢查中英空白`);
  }
  const marks = spacingHtmlMarks(html, marked);
  if (marks.note) warnings.push(`${marks.note}；只有使用者逐字給的標題與引文可以這樣標`);
  for (const item of marks.blocked) problems.push(`不檢查中英空白的標記放太大：${item}`);
  return { problems, warnings };
}

export function objectFitIssue({ naturalWidth: nw, naturalHeight: nh, boxWidth: bw, boxHeight: bh, fit }, tolerance = 0.01) {
  if (!(nw > 0 && nh > 0 && bw > 0 && bh > 0)) return null;
  const mode = fit || 'fill';
  if (mode === 'cover') {
    const scale = Math.max(bw / nw, bh / nh);
    const visible = (bw * bh) / (nw * scale * nh * scale);
    const cropped = 1 - visible;
    if (cropped > tolerance) return `object-fit: cover 裁掉了原圖約 ${Math.round(cropped * 100)}%（改用 contain 或換比例相符的圖）`;
    return null;
  }
  if (mode === 'fill') {
    const distortion = Math.abs((bw / bh) / (nw / nh) - 1);
    if (distortion > tolerance) return `圖片被拉伸變形（長寬比差 ${Math.round(distortion * 100)}%；改用 object-fit: contain）`;
    return null;
  }
  if (mode === 'none') {
    if (nw > bw + 0.5 || nh > bh + 0.5) {
      const cropped = 1 - (Math.min(bw, nw) * Math.min(bh, nh)) / (nw * nh);
      return `object-fit: none 裁掉了原圖約 ${Math.round(cropped * 100)}%`;
    }
    return null;
  }
  return null; // contain、scale-down 不會裁
}

export function outside(inner, outer, tolerance = 1) {
  const amounts = [outer.left - inner.left, inner.right - outer.right, outer.top - inner.top, inner.bottom - outer.bottom];
  const worst = Math.max(...amounts);
  return worst > tolerance ? Math.round(worst) : 0;
}

export function overlap(a, b, tolerance = 2) {
  const width = Math.min(a.right, b.right) - Math.max(a.left, b.left);
  const height = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
  return width > tolerance && height > tolerance ? { width: Math.round(width), height: Math.round(height) } : null;
}

function related(a, b) {
  return a.ancestors.includes(b.index) || b.ancestors.includes(a.index);
}

export function evaluateMeasurements(m, { size = '4:5', expectedHandle = null } = {}) {
  const problems = [];
  if (!m || !m.hasCard) return ['找不到 class="card" 的卡片元素'];
  if (m.cardCount > 1) problems.push(`這個檔有 ${m.cardCount} 張 .card，匯出只會截第一張；一張卡存成一個 HTML 檔`);
  const want = CARD_SIZES[size];
  if (want && (Math.abs(m.card.width - want.width) > 0.5 || Math.abs(m.card.height - want.height) > 0.5)) {
    problems.push(`卡片尺寸是 ${Math.round(m.card.width)}×${Math.round(m.card.height)}，${size} 應為 ${want.width}×${want.height}`);
  }
  if (m.card.scrollHeight > m.card.clientHeight + 1) problems.push(`內容比卡片高 ${m.card.scrollHeight - m.card.clientHeight}px，超出部分會被切掉`);
  if (m.card.scrollWidth > m.card.clientWidth + 1) problems.push(`內容比卡片寬 ${m.card.scrollWidth - m.card.clientWidth}px，超出部分會被切掉`);

  for (const t of m.texts) {
    const beyond = outside(t.rect, m.card);
    if (beyond) problems.push(`文字超出卡片 ${beyond}px：${t.label}「${t.text}」`);
    for (const clip of t.clips) {
      const cut = outside(t.rect, clip.rect);
      if (cut) problems.push(`文字被 ${clip.label} 裁掉 ${cut}px：${t.label}「${t.text}」`);
    }
    if (t.clipsSelf) problems.push(`文字在 ${t.label} 裡被截斷（內容比框大）：「${t.text}」`);
  }

  const blocks = [
    ...m.texts.map((t) => ({ ...t, kind: 'text' })),
    ...m.images.map((img) => ({ ...img, kind: 'image', text: img.src })),
    ...m.imageAreas.map((area) => ({ ...area, kind: 'image' })),
  ];
  for (let i = 0; i < blocks.length; i += 1) {
    for (let j = i + 1; j < blocks.length; j += 1) {
      const a = blocks[i];
      const b = blocks[j];
      if (a.kind === 'image' && b.kind === 'image') continue;
      if (a.allowOverlap || b.allowOverlap || related(a, b)) continue;
      const hit = overlap(a.rect, b.rect);
      if (!hit) continue;
      const what = a.kind === 'text' && b.kind === 'text' ? '文字互相重疊' : '文字壓到圖片';
      problems.push(`${what}（${hit.width}×${hit.height}px）：${a.label}「${a.text || ''}」與 ${b.label}「${b.text || ''}」`);
    }
  }

  for (const img of m.images) {
    if (!img.complete || !img.naturalWidth) {
      problems.push(`圖片沒載入：${img.src || '(沒有 src)'}（用本機絕對路徑，確認檔案存在）`);
      continue;
    }
    if (img.file?.issue) problems.push(cutImage('圖片檔', img.src, img.file.issue));
    const fitIssue = objectFitIssue(img);
    if (fitIssue) problems.push(`圖片被裁或變形：${img.src}　${fitIssue}`);
    const beyond = outside(img.rect, m.card);
    if (beyond) problems.push(`圖片超出卡片 ${beyond}px：${img.src}`);
    for (const clip of img.clips) {
      const cut = outside(img.rect, clip.rect);
      if (cut) problems.push(`圖片被 ${clip.label} 裁掉 ${cut}px：${img.src}`);
    }
  }
  for (const bg of m.backgrounds || []) {
    if (/^https?:/i.test(bg.url)) continue;  // 網路資源另外報
    const name = bg.url.slice(0, 120);
    if (bg.loaded === false) problems.push(`背景圖沒載入：${bg.label} 的 ${name}（用本機絕對路徑，確認檔案存在）`);
    else if (bg.file?.issue) problems.push(cutImage('背景圖檔', `${bg.label} 的 ${name}`, bg.file.issue));
  }
  for (const g of m.glyphIssues || []) {
    const codes = g.chars.slice(0, 5).map((c) => `U+${c.codePointAt(0).toString(16).toUpperCase().padStart(4, '0')}`).join('、');
    problems.push(g.privateUse
      ? `${g.label} 有私用區字元 ${codes}（從 Word、PowerPoint、PDF 複製的項目符號常見），畫出來是方框或別的圖：改成一般符號（例如「•」）或刪掉`
      : `${g.label} 有 ${g.chars.length} 個字在字型裡找不到，會變成方框或直接消失：${g.chars.slice(0, 5).join('')}（${codes}）；換字，或換成有這個字的字型`);
  }
  for (const area of m.imageAreas) {
    if (!area.hasImage) problems.push(`${area.label} 還沒放圖（範本的圖片區是空的）`);
  }

  // 字級一律看畫面上實際渲染的大小（collectCardMeasurements 已把各種縮放乘進 fontSize），偽元素的字也算。
  for (const t of [...m.texts, ...(m.pseudoTexts || [])]) {
    if (typeof t.fontSize !== 'number') continue;
    const min = t.decorative ? DECORATIVE_MIN_FONT_SIZE : MIN_FONT_SIZE;
    if (t.fontSize < min) {
      const note = typeof t.scale === 'number' && Math.abs(t.scale - 1) > 0.001
        ? `，含縮放 ×${Math.round(t.scale * 100) / 100}（transform、scale、zoom、SVG viewBox 都算）` : '';
      const limit = t.decorative ? `data-decorative 小裝飾字下限 ${DECORATIVE_MIN_FONT_SIZE}px` : `下限 ${MIN_FONT_SIZE}px`;
      problems.push(`字太小（有效字級 ${Math.round(t.fontSize * 10) / 10}px${note}，${limit}）：${t.label}「${t.text}」；改短文字或拆卡，不要縮字`);
    }
  }
  for (const d of m.decoratives || []) {
    if (d.textLength > DECORATIVE_MAX_CHARS) {
      problems.push(`${d.label} 標了 data-decorative 但有 ${d.textLength} 個字（含 ::before／::after，上限 ${DECORATIVE_MAX_CHARS} 字，只給頁碼或符號）；內文請拿掉這個屬性、用 ${MIN_FONT_SIZE}px 以上`);
    }
  }
  const decoTotal = (m.decoratives || []).filter((d) => d.outermost !== false).reduce((sum, d) => sum + d.textLength, 0);
  if (decoTotal > DECORATIVE_MAX_TOTAL_CHARS) {
    problems.push(`整張卡的 data-decorative 小字合計 ${decoTotal} 個字（上限 ${DECORATIVE_MAX_TOTAL_CHARS} 字）；拆成好幾段也算，內文請用 ${MIN_FONT_SIZE}px 以上`);
  }

  if (expectedHandle) {
    if (!m.handles.some((h) => h.text)) problems.push(`卡片裡找不到帳號元素（class 含 handle），無法確認是 ${expectedHandle}`);
    for (const h of m.handles) {
      if (h.text && h.text !== expectedHandle) problems.push(`帳號是 ${h.text}，和設定的 ${expectedHandle} 不同（${h.label}）`);
    }
  }
  return problems;
}

const cutImage = (kind, name, issue) => `${kind}不完整，只會顯示前半段：${name.slice(0, 160)}（${issue}）；重新下載或重新匯出這張圖`;

// <img> 與 CSS 背景以外用到的本機檔（SVG 的 <image>、遮罩、邊框圖、content:url()、清單圖、影片封面、<object>…）：
// 沒載入或截斷就擋；樣式表、程式、字型檔與分頁小圖示沒載入只提醒（字型有沒有真的用上另外查）。
// files：[{url, type, failed}]；inspect：讀檔判斷截斷的函式。
export function otherFileProblems(files, m, inspect) {
  const problems = [];
  const warnings = [];
  const plain = (url) => { try { return decodeURIComponent(url.replace(/^file:\/\//, '')); } catch { return url; } };
  const reported = new Set([...m.images, ...(m.backgrounds || [])].map((one) => one.url));
  const masks = new Set(m.maskUrls || []);
  for (const { url, type, failed } of files) {
    if (reported.has(url)) continue;
    const helper = type === 'stylesheet' || type === 'script' || type === 'font' || (m.iconUrls || []).includes(url);
    if (failed && masks.has(url)) problems.push(`遮罩圖沒作用，套用它的元素會整個消失：${plain(url)}；檔案不存在，或瀏覽器不讓本機檔當遮罩，改用漸層或 data: 網址`);
    else if (failed && helper) warnings.push(`卡片引用的檔案沒載入：${plain(url)}（不影響畫面就刪掉那一行）`);
    else if (failed) problems.push(`卡片引用的檔案沒載入：${plain(url)}（用本機絕對路徑，確認檔案存在）`);
    else if (!helper) {
      const { issue, note } = inspect(url);
      if (issue) problems.push(cutImage('圖片檔', plain(url), issue));
      else if (note) warnings.push(`${plain(url)}：${note}`);
    }
  }
  return { problems, warnings };
}

// 不擋匯出、但要提醒的項目：主標題字數、檔尾不合規格但畫面完整的圖、小圖被放大、只剩一組的佔位字、
// 文字被不透明色塊蓋住、字色和底色幾乎相同。
export function evaluateWarnings(m) {
  const warnings = [];
  if (!m || !m.hasCard) return warnings;
  for (const one of [...(m.images || []), ...(m.backgrounds || [])]) {
    if (one.file?.note) warnings.push(`${(one.src || one.url).slice(0, 120)}：${one.file.note}`);
  }
  for (const img of m.images || []) {
    const times = upscale(img);
    if (times > UPSCALE_LIMIT) {
      warnings.push(`小圖被放大約 ${Math.round(times * 10) / 10} 倍，成品會糊：${(img.src || img.url || '').slice(0, 120)} 原圖只有 ${img.naturalWidth}×${img.naturalHeight}，`
        + `在卡片上畫成 ${Math.round(img.naturalWidth * times)}×${Math.round(img.naturalHeight * times)}；換一張寬高至少這麼大的原圖（匯出是 2 倍，再大一倍最清楚）`);
    }
  }
  for (const t of m.texts || []) {
    if (LONE_PLACEHOLDER.test(String(t.text || '').replace(/\s+/g, ''))) {
      warnings.push(`${t.label} 只寫了「${t.text}」，像是還沒換掉的佔位字；換成真的內容，用不到就刪掉這個元素`);
    }
    const points = t.points || [];
    const covers = points.map((point) => coveredBy(point, t)).filter(Boolean);
    if (covers.length) {
      warnings.push(`文字被不透明的色塊蓋住（${points.length} 個取樣點有 ${covers.length} 個，上面是 ${[...new Set(covers)].join('、')}）：${t.label}「${t.text}」；`
        + '把色塊移開、調整前後順序（z-index），或確定是刻意的就在其中一個元素加 data-allow-overlap');
    }
    if (t.outlined) continue;  // 有陰影、描邊或漸層字時，同色也看得見
    const faint = points.filter((point) => !coveredBy(point, t)).map(lowestContrast).filter((ratio) => ratio !== null && ratio < NEAR_SAME_CONTRAST);
    if (faint.length) {
      warnings.push(`字色和底色幾乎相同（對比 ${Math.round(Math.min(...faint) * 100) / 100}:1，低於 ${NEAR_SAME_CONTRAST}:1 幾乎看不見）：${t.label}「${t.text}」；換字色或底色後打開預覽確認`);
    }
  }
  for (const t of m.titles || []) {
    if (t.longestLine > MAX_TITLE_CHARS) {
      const what = t.lines > 1 ? `主標題最長一行有 ${t.longestLine} 個字` : `主標題有 ${t.longestLine} 個字`;
      warnings.push(`${what}（建議約 10 字、一行最多 ${MAX_TITLE_CHARS} 字）：${t.label}；拆行或拆成兩張卡`);
    } else if (t.textLength > MAX_TITLE_TOTAL_CHARS) {
      warnings.push(`主標題拆成 ${t.lines} 行仍共有 ${t.textLength} 個字（最多 ${MAX_TITLE_TOTAL_CHARS} 字）：${t.label}；拆成兩張卡`);
    }
  }
  return warnings;
}

// 圖片在卡片上畫得比原圖大幾倍（照 object-fit 算）；向量圖與量不到的回 0。
export function upscale({ naturalWidth: nw, naturalHeight: nh, boxWidth: bw, boxHeight: bh, fit, url = '', src = '' }) {
  if (!nw || !nh || !bw || !bh || /\.svgz?(?:[?#]|$)|^data:image\/svg/i.test(url || src)) return 0;
  const [x, y] = [bw / nw, bh / nh];
  if (fit === 'none') return 1;
  if (fit === 'contain') return Math.min(x, y);
  if (fit === 'scale-down') return Math.min(1, x, y);
  return Math.max(x, y);  // cover、fill
}

const solid = (paint) => Boolean(paint.color && paint.color[3] >= OPAQUE_ALPHA)
  || (paint.stops?.length > 0 && !paint.unknown && paint.stops.every((stop) => stop[3] >= OPAQUE_ALPHA));

// 這個取樣點上，字的上面有沒有不透明的色塊；有就回它的名稱。圖片壓到字另外有檢查，這裡只看色塊。
function coveredBy(point, text) {
  if (text.allowOverlap) return null;
  const block = (point.front || []).find((paint) => !paint.allowOverlap && !paint.picture && solid(paint));
  return block ? block.label : null;
}

const over = (top, base) => [0, 1, 2].map((i) => top[i] * top[3] + base[i] * (1 - top[3]));
const luminance = (rgb) => {
  const [r, g, b] = rgb.map((v) => (v / 255 <= 0.03928 ? v / 255 / 12.92 : ((v / 255 + 0.055) / 1.055) ** 2.4));
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};
export function contrastRatio(a, b) {
  const [high, low] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (high + 0.05) / (low + 0.05);
}

// 字後面可能是哪些顏色。layers 由上到下：每層有底色 color、漸層用到的顏色 stops。
// 走到第一個實色底為止，把上面的半透明層疊回去；漸層在每個點的顏色不一定，所以每個色標都算一種可能。
// 每個色標都不透明的漸層也算底（它把下面蓋住了）。碰到圖片、認不得的顏色寫法，或整疊都沒有實色底，回 null（判斷不了就不提醒）。
export function backdropColours(layers) {
  const above = [];
  for (const layer of layers || []) {
    if (layer.picture || layer.unknown) return null;
    above.push(layer);
    // 每個色標都不透明的漸層把底下整個蓋住：它自己就是底，不再往下找實色
    const wall = !layer.color?.[3] && layer.stops?.length > 0 && layer.stops.every((stop) => stop[3] >= OPAQUE_ALPHA);
    if (!wall && (!layer.color || layer.color[3] < OPAQUE_ALPHA)) continue;
    let colours = wall ? layer.stops.map((stop) => stop.slice(0, 3)) : [layer.color.slice(0, 3)];
    for (const one of above.reverse()) {
      if (wall && one === layer) continue;
      if (one !== layer && one.color && one.color[3] > 0) colours = colours.map((c) => over(one.color, c));
      const stops = (one.stops || []).filter((stop) => stop[3] > 0);
      if (stops.length) colours = colours.flatMap((c) => [c, ...stops.map((stop) => over(stop, c))]).slice(0, 64);
    }
    return colours;
  }
  return null;
}

// 這個取樣點上字和底的對比；底有好幾種可能時取最高的（有一種看得見就不提醒）。判斷不了回 null。
export function lowestContrast(point) {
  const colours = point.color ? backdropColours(point.layers) : null;
  if (!colours) return null;
  return Math.max(...colours.map((c) => contrastRatio(over(point.color, c), c)));
}

export function parseFontStack(stack) {
  return String(stack || '').split(',').map((name) => name.trim().replace(/^["']|["']$/g, '')).filter(Boolean);
}

const isEmojiFont = (font) => EMOJI_FONTS.some((emoji) => familyKey(font.familyName).startsWith(emoji));
const namedFamilies = (entry) => [entry.fontFamily, ...(entry.lineFamilies || [])].flatMap(parseFontStack)
  .filter((name) => !GENERIC_FAMILIES.has(name.toLowerCase()));
// 字型是不是清單裡的哪一個：名稱開頭相同，或系統對那個名稱回報的就是這個字型（aliases，中英文名不同時用）。
const matchFamily = (font, entry, aliases) => {
  const named = namedFamilies(entry);
  return named.find((name) => familyKey(font.familyName).startsWith(familyKey(name)))
    || named.find((name) => aliases.get(aliasKey(name, entry)) === font.familyName);
};

// 名稱對不上的本機字型：要再問系統「這個名稱是哪個字型」的清單。
export function unmatchedFamilies(entries) {
  return entries.filter((entry) => (entry.platformFonts || []).some((font) => !font.isCustomFont && !isEmojiFont(font) && !matchFamily(font, entry, new Map())))
    .flatMap((entry) => namedFamilies(entry).map((name) => ({ name, fontWeight: entry.fontWeight, fontStyle: entry.fontStyle || 'normal' })));
}

// entries：每段文字 {label, fontFamily, fontWeight, platformFonts: [{familyName, isCustomFont, glyphCount}]}
export function evaluateFontUsage(entries, aliases = new Map()) {
  const fallbacks = new Map();  // 同一個元素、同一個字型的字數合併成一行
  const unknownNames = new Set();
  const used = new Map();
  const substitutions = new Set();
  const declared = new Set();
  const usedNames = new Set();
  const bundled = bundledFamilies();
  const bundledKeys = new Set(bundled.map(familyKey));
  for (const entry of entries) {
    const stack = parseFontStack(entry.fontFamily);
    namedFamilies(entry).forEach((name) => declared.add(name));
    for (const font of entry.platformFonts || []) {
      const matched = matchFamily(font, entry, aliases);
      if (matched) usedNames.add(matched);
      const isEmoji = isEmojiFont(font);
      const source = font.isCustomFont ? '內附或 @font-face' : '本機系統字型';
      const usedKey = `${font.familyName}（${source}）`;
      used.set(usedKey, (used.get(usedKey) || 0) + (font.glyphCount || 0));
      if (!font.isCustomFont && !matched && !isEmoji) {
        const where = [entry.label, font.familyName, stack.join(', ')];
        const key = JSON.stringify(where);
        fallbacks.set(key, { where, count: (fallbacks.get(key)?.count || 0) + font.glyphCount });
        namedFamilies(entry).filter((name) => !bundledKeys.has(familyKey(name)) && !aliases.has(aliasKey(name, entry))).forEach((name) => unknownNames.add(name));
      }
      if (font.isCustomFont && matched) {
        const family = bundled.find((name) => familyKey(name) === familyKey(matched));
        if (family) {
          const weights = availableWeights(family);
          const want = Number(entry.fontWeight) || 400;
          const got = nearestWeight(want, weights);
          if (got !== null && got !== want) substitutions.add(`${family} ${want}→${got}`);
        }
      }
    }
  }
  const usedFamilies = [...used.keys()].map((name) => familyKey(name));
  const missing = [...declared].filter((name) => !usedNames.has(name) && !usedFamilies.some((key) => key.startsWith(familyKey(name))));
  return {
    problems: [...fallbacks.values()].map(({ where: [label, drawn, asked], count }) => `${label} 有 ${count} 個字退回系統字型 ${drawn}（不在指定的 ${asked} 裡）`),
    warnings: [...unknownNames].map((name) => `這台電腦認不得字型名稱「${name}」：沒有安裝，或系統登記的是別的名稱；有裝就改寫成系統顯示的名稱，沒裝就把字型檔放進 assets/fonts/`),
    used: [...used.entries()].map(([name, glyphs]) => `${name}×${glyphs}`),
    substitutions: [...substitutions].sort(),
    missing: missing.sort(),
  };
}

// 在瀏覽器裡執行（page.evaluate），所以必須自給自足、不能引用外部變數。
export function collectCardMeasurements() {
  const card = document.querySelector('.card');
  const all = card ? [card, ...card.querySelectorAll('*')] : [];
  const counts = {};
  const labelOf = new Map();
  const indexOf = new Map();
  all.forEach((el, i) => {
    const cls = typeof el.className === 'string' && el.className.trim() ? `.${el.className.trim().split(/\s+/)[0]}` : '';
    const base = el.tagName.toLowerCase() + cls;
    counts[base] = (counts[base] || 0) + 1;
    labelOf.set(el, counts[base] > 1 ? `${base}#${counts[base]}` : base);
    indexOf.set(el, i);
  });
  const rectOf = (r) => ({ left: r.left, top: r.top, right: r.right, bottom: r.bottom, width: r.width, height: r.height });
  const ancestorsOf = (el) => {
    const out = [];
    for (let p = el.parentElement; p && indexOf.has(p); p = p.parentElement) out.push(indexOf.get(p));
    return out;
  };
  const clipsOf = (el) => {
    const out = [];
    for (let p = el.parentElement; p && p !== card && indexOf.has(p); p = p.parentElement) {
      const cs = getComputedStyle(p);
      if (cs.overflowX !== 'visible' || cs.overflowY !== 'visible') out.push({ label: labelOf.get(p), rect: rectOf(p.getBoundingClientRect()) });
    }
    return out;
  };
  // 有效縮放倍率＝畫面上實際渲染的大小，不逐一解析 CSS：在元素裡放三個看不見的定位點，量它們在畫面上的距離。
  // transform、scale、rotate、zoom 與所有祖先的縮放都會反映在距離上；inline 元素上不生效的 transform 也不會誤算。
  // SVG 元素不能放 HTML 定位點，改用 getScreenCTM()（含 viewBox 與外層 CSS 縮放）。任一方向縮小都算，取兩軸較小者。
  const scaleCache = new Map();
  const renderedScale = (el) => {
    if (scaleCache.has(el)) return scaleCache.get(el);
    let scale = 1;
    if (el instanceof SVGElement) {
      const m = typeof el.getScreenCTM === 'function' ? el.getScreenCTM() : null;
      if (m) scale = Math.min(Math.hypot(m.a, m.b), Math.hypot(m.c, m.d));
    } else {
      const mark = (x, y) => {
        const d = document.createElement('span');
        d.style.cssText = `position:absolute;left:${x}px;top:${y}px;width:0;height:0;margin:0;padding:0;border:0;display:block;zoom:1;transform:none;scale:none`;
        el.appendChild(d);
        return d;
      };
      const marks = [mark(0, 0), mark(1000, 0), mark(0, 1000)];
      const rendered = marks[0].getClientRects().length > 0;
      const [o, x, y] = marks.map((d) => d.getBoundingClientRect());
      marks.forEach((d) => d.remove());
      if (rendered) scale = Math.min(Math.hypot(x.left - o.left, x.top - o.top), Math.hypot(y.left - o.left, y.top - o.top)) / 1000;
      else if (el.parentElement) scale = renderedScale(el.parentElement);  // textarea 之類放不進子元素時，看外層
    }
    scaleCache.set(el, scale);
    return scale;
  };
  // 偽元素自己的縮放（宿主與祖先的縮放另外由 renderedScale 量）；inline 的 transform／scale 不生效。
  const pseudoOwnScale = (pcs) => {
    let s = parseFloat(pcs.zoom) || 1;
    if (pcs.display !== 'inline') {
      if (pcs.transform && pcs.transform !== 'none') {
        const m = new DOMMatrix(pcs.transform);
        s *= Math.min(Math.hypot(m.a, m.b), Math.hypot(m.c, m.d));
      }
      if (pcs.scale && pcs.scale !== 'none') s *= Math.min(...pcs.scale.trim().split(/\s+/).slice(0, 2).map((v) => Math.abs(parseFloat(v))));
    }
    return s;
  };
  // 偽元素 content 裡看得到的字：引號字串、attr()、counter()、引號；content: "" 這類純裝飾形狀不算字。
  const pseudoText = (host, content) => {
    if (!content || content === 'none' || content === 'normal') return '';
    let out = '';
    for (const m of content.matchAll(/"((?:[^"\\]|\\.)*)"/g)) out += m[1].replace(/\\(.)/g, '$1');
    for (const m of content.matchAll(/attr\(\s*([\w-]+)/g)) out += host.getAttribute(m[1]) || '';
    if (/counters?\(/.test(content)) out += '#';
    if (/(open|close)-quote/.test(content)) out += '"';
    return out.trim();
  };
  // content: normal 的 ::marker 顯示什麼：list-style-type 是字串就是那串字；none 或用圖片就沒有字；
  // disc 之類是一個符號；其他（decimal、cjk-decimal…）是編號，字數用 1 估。
  const markerText = (cs) => {
    if (cs.listStyleImage && cs.listStyleImage !== 'none') return '';
    const type = cs.listStyleType || 'none';
    if (type === 'none') return '';
    const quoted = type.match(/^"((?:[^"\\]|\\.)*)"$/);
    if (quoted) return quoted[1].replace(/\\(.)/g, '$1').trim();
    return /^(disc|circle|square|disclosure-open|disclosure-closed)$/.test(type) ? '•' : '#';
  };
  // 看不見的元素（自己或祖先 display:none、visibility:hidden、opacity:0）不檢查字級、溢出與帳號。
  const visible = (el) => (typeof el.checkVisibility === 'function'
    ? el.checkVisibility({ opacityProperty: true, visibilityProperty: true })
    : getComputedStyle(el).display !== 'none' && getComputedStyle(el).visibility !== 'hidden');
  const decorativeOf = (el) => Boolean(el.closest('[data-decorative]'));
  const squeeze = (s) => String(s || '').replace(/\s+/g, '');
  // 主標題判斷全照 class 名稱與標籤，不看 display，寫範本的人照命名就能預期結果（規則寫在 SKILL.md〈截圖前檢查〉）。
  // class 用完整單字比對：依 -、_ 拆字（BEM 的 __ 也拆，去掉空字），subtle、submit 這類字首相同的不受影響。
  const classParts = (el) => [...el.classList].map((c) => c.toLowerCase().split(/[-_]+/).filter(Boolean));
  const TITLE_WORDS = new Set(['title', 'headline']);
  // 帶這些字的是副標題或說明（title-desc、title-note、sub-title…），不是主標題，也不算進主標題字數。
  const NOT_TITLE_WORDS = new Set(['sub', 'subtitle', 'subheadline', 'desc', 'description', 'note', 'label', 'caption', 'meta']);
  // 版位外框：title／headline 後面接這些字尾（title-area、title-wrap、headline-block、card-title-box…）。
  const WRAPPER_SUFFIXES = new Set(['area', 'wrap', 'wrapper', 'block', 'box', 'group', 'container', 'section']);
  const isHeading = (el) => el.tagName === 'H1' || el.tagName === 'H2';
  const isKicker = (el) => classParts(el).some((parts) => parts.includes('kicker') || parts.includes('eyebrow'));
  const isTitleNoise = (el) => isKicker(el) || classParts(el).some((parts) => parts.some((p) => NOT_TITLE_WORDS.has(p)));
  const hasTitleClass = (el) => classParts(el).some((parts) => parts.some((p) => TITLE_WORDS.has(p)) && !parts.some((p) => NOT_TITLE_WORDS.has(p)));
  const isTitleWrapper = (el) => !isHeading(el)
    && classParts(el).some((parts) => parts.some((p, i) => TITLE_WORDS.has(p) && WRAPPER_SUFFIXES.has(parts[i + 1])));
  const allowOverlap = (el) => Boolean(el.closest('[data-allow-overlap]'));
  const elements = all.map((el) => {
    const cs = getComputedStyle(el);
    const hasText = [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
    // ::first-line／::first-letter 另設的字型也算這段文字指定的字型。
    const lineFamilies = hasText ? ['::first-line', '::first-letter'].map((which) => getComputedStyle(el, which).fontFamily).filter((f) => f && f !== cs.fontFamily) : [];
    return { label: labelOf.get(el), hasText, fontFamily: cs.fontFamily, fontWeight: cs.fontWeight, fontStyle: cs.fontStyle, lineFamilies, pseudoFonts: [] };
  });
  const visibleEls = new Set(all.filter(visible));
  // 每段字取幾個點，看那個點上由上到下疊了哪些元素：字的上面有沒有色塊（front）、字自己的顏色與後面每一層的底（layers）。
  // 判斷在 evaluateWarnings 做，這裡只回報事實。pointer-events:none 的元素 elementsFromPoint 看不到，量的時候暫時打開。
  const rgba = (value, opacity = 1) => {
    const found = /^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:\s*[,/]\s*([\d.]+%?))?\s*\)$/.exec(String(value).trim());
    if (!found) return null;
    const alpha = found[4] === undefined ? 1 : (found[4].endsWith('%') ? parseFloat(found[4]) / 100 : parseFloat(found[4]));
    return [Number(found[1]), Number(found[2]), Number(found[3]), alpha * opacity];
  };
  const opacityOf = (el) => {
    let value = 1;
    for (let p = el; p; p = p.parentElement) value *= parseFloat(getComputedStyle(p).opacity);
    return value;
  };
  const PICTURES = new Set(['IMG', 'VIDEO', 'CANVAS', 'IFRAME', 'OBJECT', 'EMBED', 'PICTURE']);
  const paintOf = (el) => {
    const cs = getComputedStyle(el);
    const opacity = opacityOf(el);
    const image = cs.backgroundImage === 'none' ? '' : cs.backgroundImage;
    const stops = [...image.matchAll(/rgba?\([^()]*\)/g)].map((found) => rgba(found[0], opacity)).filter(Boolean);
    return {
      label: labelOf.get(el), color: rgba(cs.backgroundColor, opacity), stops, allowOverlap: allowOverlap(el),
      picture: PICTURES.has(el.tagName) || el instanceof SVGElement || /url\(/.test(image),
      unknown: !rgba(cs.backgroundColor) || /(?:color|color-mix|oklch|oklab|lab|lch|hsla?|hwb)\(/.test(image),
    };
  };
  const pointsOf = (el, range) => {
    const boxes = [...range.getClientRects()].filter((r) => r.width > 2 && r.height > 2);
    const step = Math.max(1, Math.ceil(boxes.length / 6));
    const points = [];
    for (let b = 0; b < boxes.length; b += step) {
      for (const part of [1 / 6, 1 / 2, 5 / 6]) {
        const [x, y] = [boxes[b].left + boxes[b].width * part, boxes[b].top + boxes[b].height / 2];
        if (x < 0 || y < 0 || x >= innerWidth || y >= innerHeight) continue;
        const stack = document.elementsFromPoint(x, y).filter((one) => indexOf.has(one));
        const at = stack.findIndex((one) => el.contains(one));
        if (at < 0) continue;  // 這個點上的字被裁掉了，另外有檢查
        const ink = getComputedStyle(stack[at]);
        const fill = ink.webkitTextFillColor && ink.webkitTextFillColor !== 'currentcolor' ? ink.webkitTextFillColor : ink.color;
        points.push({
          front: stack.slice(0, at).filter((one) => !one.contains(el)).map(paintOf),
          color: rgba(fill, opacityOf(stack[at])), layers: stack.slice(at).map(paintOf),
        });
      }
    }
    return points;
  };
  const hitAll = document.createElement('style');
  hitAll.textContent = '* { pointer-events: auto !important; }';
  document.head.appendChild(hitAll);
  const texts = [];
  all.forEach((el, i) => {
    if (!elements[i].hasText || !visibleEls.has(el)) return;
    const cs = getComputedStyle(el);
    const range = document.createRange();
    range.selectNodeContents(el);
    const r = range.getBoundingClientRect();
    const baseSize = parseFloat(cs.fontSize);
    if (r.width === 0 && r.height === 0 && baseSize > 0) return;  // font-size 0 的文字不能因此被略過
    const clipsSelf = (cs.overflowX !== 'visible' || cs.overflowY !== 'visible')
      && (el.scrollHeight > el.clientHeight + 1 || el.scrollWidth > el.clientWidth + 1);
    const scale = renderedScale(el);
    texts.push({
      index: i, label: labelOf.get(el), text: el.textContent.trim().replace(/\s+/g, ' ').slice(0, 24),
      fontSize: baseSize * scale, scale, decorative: decorativeOf(el),
      rect: rectOf(r), clips: clipsOf(el), clipsSelf, ancestors: ancestorsOf(el), allowOverlap: allowOverlap(el),
      points: pointsOf(el, range),
      outlined: cs.textShadow !== 'none' || parseFloat(cs.webkitTextStrokeWidth) > 0 || /text/.test(`${cs.backgroundClip} ${cs.webkitBackgroundClip}`),
    });
  });
  hitAll.remove();
  // ::before／::after 的字，以及 ::first-line／::first-letter 另外設的字級，也照同一個下限檢查。
  const NO_PSEUDO = new Set(['IMG', 'INPUT', 'TEXTAREA', 'SELECT', 'VIDEO', 'CANVAS', 'IFRAME', 'BR', 'HR']);
  const BLOCK_CONTAINERS = new Set(['block', 'inline-block', 'list-item', 'flow-root', 'table-cell', 'table-caption']);
  const pseudoTexts = [];
  const runs = [];  // 看得見的每段字與它的字型，用來找缺字
  all.forEach((el, i) => {
    if (!visibleEls.has(el)) return;
    const cs = getComputedStyle(el);
    for (const n of el.childNodes) if (n.nodeType === 3 && n.textContent.trim() && elements[i].hasText) runs.push({ label: labelOf.get(el), text: n.textContent, cs });
  });
  const pseudoChars = new Map();  // 宿主元素 → ::before／::after 的字數（算 data-decorative 字數用）
  all.forEach((el) => {
    if (el instanceof SVGElement || NO_PSEUDO.has(el.tagName) || !visibleEls.has(el)) return;
    const cs = getComputedStyle(el);
    const found = [];
    for (const which of ['::before', '::after']) {
      const pcs = getComputedStyle(el, which);
      if (pcs.display === 'none' || pcs.visibility === 'hidden' || parseFloat(pcs.opacity) === 0) continue;
      const content = pseudoText(el, pcs.content);
      if (content) {
        found.push({ which, pcs, content });
        pseudoChars.set(el, (pseudoChars.get(el) || 0) + squeeze(content).length);
      }
    }
    // 清單項目的 ::marker（content 字串、清單編號或符號）也是字。
    if (cs.display.includes('list-item')) {
      const pcs = getComputedStyle(el, '::marker');
      const content = pseudoText(el, pcs.content) || (pcs.content === 'normal' ? markerText(cs) : '');
      if (content) {
        found.push({ which: '::marker', pcs, content });
        pseudoChars.set(el, (pseudoChars.get(el) || 0) + squeeze(content).length);
      }
    }
    if (BLOCK_CONTAINERS.has(cs.display) && squeeze(el.innerText)) {
      for (const which of ['::first-line', '::first-letter']) {
        const pcs = getComputedStyle(el, which);
        if (pcs.fontSize !== cs.fontSize) found.push({ which, pcs, content: squeeze(el.innerText).slice(0, which === '::first-letter' ? 1 : 24) });
      }
    }
    for (const { which, pcs, content } of found) {
      if (which === '::before' || which === '::after' || which === '::marker') {
        elements[indexOf.get(el)].pseudoFonts.push({ which, fontFamily: pcs.fontFamily, fontWeight: pcs.fontWeight, fontStyle: pcs.fontStyle, lineFamilies: [] });
        runs.push({ label: `${labelOf.get(el)}${which}`, text: content, cs: pcs });
      }
      const scale = renderedScale(el) * pseudoOwnScale(pcs);
      pseudoTexts.push({
        label: `${labelOf.get(el)}${which}`, text: content.slice(0, 24), fontSize: parseFloat(pcs.fontSize) * scale, scale,
        decorative: decorativeOf(el),
      });
    }
  });
  // data-decorative 的字數：元素裡看得見的字，加上它與子元素 ::before／::after 的字。
  // outermost 標出沒有被另一個 data-decorative 包住的元素，整張卡合計只加這些，巢狀的不重複算。
  const decoRoots = all.filter((el) => el.hasAttribute('data-decorative') && visibleEls.has(el));
  const decoratives = decoRoots.map((el) => {
    let chars = squeeze(el.innerText ?? el.textContent).length;
    for (const [host, n] of pseudoChars) if (el.contains(host)) chars += n;
    return { label: labelOf.get(el), textLength: chars, outermost: !decoRoots.some((other) => other !== el && other.contains(el)) };
  });
  // 主標題候選：
  // - 卡片層（不在外框裡）：第一個看得見、不是 kicker／eyebrow 的 h1／h2，以及 class 有 title／headline 的元素。
  // - 外框裡：所有 h1／h2 與 class 有 title／headline 的元素都算這個外框的主標題。
  // - 外框裡找不到看得見的主標題時，退回把外框本身當主標題（直接把長字放在 title-box 裡也會被提醒）。
  // 再以最外層的候選計數，裡面的 title-accent、em 之類強調一起算（不論 display）。
  const visibleTitleEls = all.filter((el) => visibleEls.has(el) && !isKicker(el));
  const wrappers = visibleTitleEls.filter(isTitleWrapper);
  const inWrapper = (el) => wrappers.some((w) => w !== el && w.contains(el));
  const cardHeading = visibleTitleEls.find((el) => isHeading(el) && !inWrapper(el));
  const titleEls = visibleTitleEls.filter((el) => !isTitleWrapper(el) && !isTitleNoise(el)
    && (el === cardHeading || hasTitleClass(el) || (isHeading(el) && inWrapper(el))));
  for (const w of [...wrappers].reverse()) {  // 文件順序倒著走，內層外框先決定要不要退回
    if (!titleEls.some((el) => w.contains(el))) titleEls.push(w);
  }
  // 計字時不算 kicker／eyebrow、副標題與說明（暫時隱藏它們讀 innerText，讀完還原）。
  const titleText = (el) => {
    const noise = [...el.querySelectorAll('*')].filter(isTitleNoise);
    const saved = noise.map((n) => [n.style.getPropertyValue('display'), n.style.getPropertyPriority('display')]);
    noise.forEach((n) => n.style.setProperty('display', 'none', 'important'));
    const text = String(el.innerText ?? el.textContent);
    noise.forEach((n, i) => (saved[i][0] ? n.style.setProperty('display', saved[i][0], saved[i][1]) : n.style.removeProperty('display')));
    return text;
  };
  const titles = titleEls.filter((el) => !titleEls.some((other) => other !== el && other.contains(el))).map((el) => {
    const lines = titleText(el).split('\n').map((line) => squeeze(line).length).filter((n) => n > 0);
    return {
      label: labelOf.get(el), lines: lines.length, longestLine: lines.length ? Math.max(...lines) : 0,
      textLength: lines.reduce((sum, n) => sum + n, 0),
    };
  });
  // 缺字：字型裡沒有的字會畫成那個字型的「缺字框」，DevTools 仍回報指定的字型，所以把字畫出來和缺字框比對。
  // 缺字框用一個沒有字型會有的碼位畫；有的字型（例如蘋方）的缺字框是空白，字會直接消失，一樣比得出來。
  // 本來就看不見的字（空白、控制字元、單獨的附加符號、盲文空格、韓文填充字）不比。私用區字元一律列出。
  const PRIVATE_USE = /[\uE000-\uF8FF]|[\u{F0000}-\u{FFFFD}]|[\u{100000}-\u{10FFFD}]/u;
  const INVISIBLE = /^[\s\p{Cf}\p{Cc}\p{M}\u2800\u3164\u115F\u1160\uFFA0]*$/u;
  const canvas = document.createElement('canvas');
  canvas.width = 96;
  canvas.height = 96;
  const ctx = canvas.getContext('2d', { willReadFrequently: true });
  const drawn = new Map();
  const bitmap = (font, text) => {
    const key = `${font}\n${text}`;
    if (!drawn.has(key)) {
      ctx.clearRect(0, 0, 96, 96);
      ctx.font = font;
      ctx.fillText(text, 16, 68);
      const { data } = ctx.getImageData(0, 0, 96, 96);
      let hash = 0;
      let ink = 0;
      for (let p = 3; p < data.length; p += 4) { hash = (Math.imul(hash, 31) + data[p]) | 0; ink += data[p]; }
      drawn.set(key, ink ? `${hash}:${ink}` : '');
    }
    return drawn.get(key);
  };
  const segmenter = new Intl.Segmenter(undefined, { granularity: 'grapheme' });
  const glyphIssues = [];
  for (const { label, text, cs } of runs) {
    const font = `${cs.fontStyle} ${cs.fontWeight} 48px ${cs.fontFamily}`;
    const box = bitmap(font, '\u{10FFFD}');
    const privateUse = new Set();
    const missing = new Set();
    for (const { segment } of segmenter.segment(text)) {
      if (PRIVATE_USE.test(segment)) privateUse.add(segment.match(PRIVATE_USE)[0]);
      else if (!INVISIBLE.test(segment) && bitmap(font, segment) === box) missing.add(segment);
    }
    if (privateUse.size) glyphIssues.push({ label, privateUse: true, chars: [...privateUse] });
    if (missing.size) glyphIssues.push({ label, privateUse: false, chars: [...missing] });
  }
  // CSS 背景圖（含 ::before／::after）的網址。
  const backgrounds = [];
  const maskUrls = [];
  for (const el of visibleEls) {
    for (const which of [null, '::before', '::after']) {
      const pcs = getComputedStyle(el, which);
      for (const m of (pcs.maskImage || '').matchAll(/url\("((?:[^"\\]|\\.)*)"\)/g)) maskUrls.push(m[1].replace(/\\(.)/g, '$1'));
      if (which && (pcs.content === 'none' || pcs.content === 'normal' || pcs.display === 'none')) continue;
      for (const m of pcs.backgroundImage.matchAll(/url\("((?:[^"\\]|\\.)*)"\)/g)) {
        backgrounds.push({ label: `${labelOf.get(el)}${which || ''}`, url: m[1].replace(/\\(.)/g, '$1') });
      }
    }
  }
  // 卡片裡面的小元件也可能叫 card，只數沒有被另一張 .card 包住、看得見的。
  const cardCount = [...document.querySelectorAll('.card')].filter((el) => !el.parentElement?.closest('.card') && (el === card || visible(el))).length;
  const images = card ? [...card.querySelectorAll('img')].map((img) => ({
    index: indexOf.get(img), label: labelOf.get(img), src: img.getAttribute('src') || '', url: img.currentSrc || img.src,
    complete: img.complete, naturalWidth: img.naturalWidth, naturalHeight: img.naturalHeight,
    boxWidth: img.clientWidth, boxHeight: img.clientHeight, fit: getComputedStyle(img).objectFit,
    rect: rectOf(img.getBoundingClientRect()), clips: clipsOf(img), ancestors: ancestorsOf(img), allowOverlap: allowOverlap(img),
  })) : [];
  const imageAreas = card ? [...card.querySelectorAll('.image-area')].map((el) => ({
    index: indexOf.get(el), label: labelOf.get(el), rect: rectOf(el.getBoundingClientRect()), ancestors: ancestorsOf(el),
    allowOverlap: allowOverlap(el),
    hasImage: Boolean(el.querySelector('img, svg *, video, canvas, picture')) || getComputedStyle(el).backgroundImage !== 'none',
  })) : [];
  const handles = card ? [...card.querySelectorAll('[class*="handle"]')].filter((el) => visibleEls.has(el))
    .map((el) => ({ label: labelOf.get(el), text: el.textContent.trim() })) : [];
  return {
    hasCard: Boolean(card),
    cardCount,
    card: card ? { ...rectOf(card.getBoundingClientRect()), scrollWidth: card.scrollWidth, scrollHeight: card.scrollHeight,
      clientWidth: card.clientWidth, clientHeight: card.clientHeight } : null,
    elements, texts, pseudoTexts, decoratives, titles, images, imageAreas, handles, backgrounds, maskUrls, glyphIssues,
    iconUrls: [...document.querySelectorAll('link[rel~="icon" i], link[rel="apple-touch-icon" i]')].map((link) => link.href),
  };
}

// 在瀏覽器裡執行：逐一試著載入背景圖，回報有沒有成功。
export function loadBackgrounds(urls) {
  return Promise.all(urls.map((url) => new Promise((done) => {
    const img = new Image();
    img.onload = () => done(true);
    img.onerror = () => done(false);
    img.src = url;
  })));
}

// 在瀏覽器裡執行：逐一要求載入內附字型，回報每個字型的狀態。
export async function loadBundledFonts(faces) {
  const samples = { inter: 'Aa1', default: '測試字型' };
  await Promise.all(faces.map((face) => {
    const sample = face.family.toLowerCase().includes('inter') ? samples.inter : samples.default;
    return document.fonts.load(`${face.weight} 32px "${face.family}"`, sample).catch(() => []);
  }));
  await document.fonts.ready;
  const loaded = [...document.fonts].map((ff) => ({ family: ff.family.replace(/["']/g, ''), weight: String(ff.weight), status: ff.status }));
  return faces.map((face) => {
    const hit = loaded.find((ff) => ff.family === face.family && ff.weight === String(face.weight));
    return { family: face.family, weight: face.weight, status: hit ? hit.status : 'not-registered' };
  });
}
AGENT_LAZYPACK_SOCIAL_CARDS_SCRIPTS_CARD_CHECKS_MJS_0D7404E818

# social-cards/scripts/card_fonts.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/scripts/card_fonts.mjs")"
cat > "{{SYNC_ROOT}}/skills/social-cards/scripts/card_fonts.mjs" <<'AGENT_LAZYPACK_SOCIAL_CARDS_SCRIPTS_CARD_FONTS_MJS_9B0DBFCBC1'
// 卡片上每一段字實際用哪個字型：逐個文字節點與偽元素問 Chrome DevTools。
// 不問整個元素：元素的答案含子元素的字，會把子元素的字型算到外層頭上；也不會漏掉只有 ::before／::after 的空元素。

const PSEUDO = { before: '::before', after: '::after', marker: '::marker' };

// elements：collectCardMeasurements() 的 elements，順序和 '.card, .card *' 一致。
export async function collectFontUsage(client, elements) {
  const { root } = await client.send('DOM.getDocument', { depth: -1 });
  const { nodeIds } = await client.send('DOM.querySelectorAll', { nodeId: root.nodeId, selector: '.card, .card *' });
  const elementOf = new Map(nodeIds.slice(0, elements.length).map((id, i) => [id, elements[i]]));
  const entries = [];
  const ask = async (nodeId, entry) => {
    const { fonts } = await client.send('CSS.getPlatformFontsForNode', { nodeId });
    if (fonts.length) entries.push({ ...entry, platformFonts: fonts });
  };
  const walk = async (node) => {
    const element = elementOf.get(node.nodeId);
    if (element) {
      for (const child of node.children || []) {
        if (child.nodeType === 3 && child.nodeValue.trim()) await ask(child.nodeId, element);
      }
      for (const pseudo of node.pseudoElements || []) {
        const which = PSEUDO[pseudo.pseudoType];
        const style = which && element.pseudoFonts.find((p) => p.which === which);
        if (style) await ask(pseudo.nodeId, { ...element, ...style, label: `${element.label}${which}` });
      }
    }
    for (const child of node.children || []) await walk(child);
  };
  await walk(root);
  return entries;
}

// 字型的中英文名稱可能不同（CSS 寫英文名，系統回報中文名）。直接問瀏覽器「這個名稱畫出來是哪個字型」：
// 用兩種不同的退路各畫一個 A，兩次都畫成同一個字型、又和不存在的名稱畫出來的不同，才算認得。
// requests：[{name, fontWeight, fontStyle}]；回傳 Map(aliasKey → 系統回報的名稱)，認不得的不在裡面。
export const aliasKey = (name, entry) => `${name}|${entry.fontWeight}|${entry.fontStyle || 'normal'}`;

export async function resolveFamilies(page, client, requests) {
  const NO_SUCH = 'social-cards-no-such-font';
  const asked = [...new Map(requests.map((r) => [aliasKey(r.name, r), r])).values()];
  if (!asked.length) return new Map();
  const probes = asked.flatMap((r) => [{ ...r, name: NO_SUCH }, r]);
  await page.evaluate((list) => {
    for (const { name, fontWeight, fontStyle } of list) {
      for (const fallback of ['Courier', 'Times']) {
        const el = document.createElement('sc-font-probe');
        el.textContent = 'A';
        el.style.cssText = 'position:absolute!important;left:-9999px!important;display:inline!important;'
          + `font-family:"${name.replace(/["\\]/g, '')}",${fallback}!important;font-weight:${fontWeight}!important;font-style:${fontStyle}!important`;
        document.body.appendChild(el);
      }
    }
    return document.body.offsetHeight;  // 先逼瀏覽器排版，否則前幾個查到的是空的
  }, probes);
  try {
    const { root } = await client.send('DOM.getDocument', { depth: 0 });
    const { nodeIds } = await client.send('DOM.querySelectorAll', { nodeId: root.nodeId, selector: 'sc-font-probe' });
    const drawn = [];
    for (const nodeId of nodeIds) {
      const { fonts } = await client.send('CSS.getPlatformFontsForNode', { nodeId });
      drawn.push(fonts[0]?.familyName || '');
    }
    const found = new Map();
    asked.forEach((r, i) => {
      const [none1, none2, one, two] = drawn.slice(4 * i, 4 * i + 4);
      if (one && one === two && !(one === none1 && one === none2)) found.set(aliasKey(r.name, r), one);
    });
    return found;
  } finally {
    await page.evaluate(() => document.querySelectorAll('sc-font-probe').forEach((el) => el.remove()));
  }
}
AGENT_LAZYPACK_SOCIAL_CARDS_SCRIPTS_CARD_FONTS_MJS_9B0DBFCBC1

# social-cards/scripts/fonts.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/scripts/fonts.mjs")"
cat > "{{SYNC_ROOT}}/skills/social-cards/scripts/fonts.mjs" <<'AGENT_LAZYPACK_SOCIAL_CARDS_SCRIPTS_FONTS_MJS_FEC4880F3E'
// social-cards 內附字型：模板指定 Inter 與 Noto Sans TC，截圖前由 screenshot.mjs 以本機檔案載入，
// 不連 Google Fonts。授權：兩者都是 SIL OFL 1.1，授權檔在 assets/fonts/OFL-*.txt。
//
// 內附的字重（2026-11-28 本機實有、可再散布的檔案）：
//   Inter 400–900（latin 子集）；Noto Sans TC 400、500、700、900（notofonts/noto-cjk 的 SubsetOTF/TC，
//   500、900 於 2026-11-28 下載補齊）。模板用到的字重都有實檔；其他字重仍照 CSS 字重比對落到最接近的
//   字重，screenshot.mjs 會把替代印出來，不是悄悄換。

import { existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

export const FONT_DIR = join(dirname(fileURLToPath(import.meta.url)), '..', 'assets', 'fonts');

export const BUNDLED_FACES = [
  { family: 'Inter', weight: 400, file: 'inter-latin-400-normal.woff2', format: 'woff2' },
  { family: 'Inter', weight: 500, file: 'inter-latin-500-normal.woff2', format: 'woff2' },
  { family: 'Inter', weight: 600, file: 'inter-latin-600-normal.woff2', format: 'woff2' },
  { family: 'Inter', weight: 700, file: 'inter-latin-700-normal.woff2', format: 'woff2' },
  { family: 'Inter', weight: 800, file: 'inter-latin-800-normal.woff2', format: 'woff2' },
  { family: 'Inter', weight: 900, file: 'inter-latin-900-normal.woff2', format: 'woff2' },
  { family: 'Noto Sans TC', weight: 400, file: 'NotoSansTC-Regular.otf', format: 'opentype' },
  { family: 'Noto Sans TC', weight: 500, file: 'NotoSansTC-Medium.otf', format: 'opentype' },
  { family: 'Noto Sans TC', weight: 700, file: 'NotoSansTC-Bold.otf', format: 'opentype' },
  { family: 'Noto Sans TC', weight: 900, file: 'NotoSansTC-Black.otf', format: 'opentype' },
];

// 字型檔不在時（例如精簡版安裝沒帶字型）去哪裡補：都是 OFL，可自行下載後放進 assets/fonts/。
export const FONT_SOURCES = {
  Inter: 'Inter（OFL）：Google Fonts 或 rsms/inter 的 latin 子集 woff2',
  'Noto Sans TC': 'Noto Sans TC（OFL）：Google Fonts 或 notofonts/noto-cjk 的 SubsetOTF/TC',
};

export function familyKey(name) {
  return String(name || '').replace(/["']/g, '').replace(/\s+/g, '').toLowerCase();
}

export function bundledFamilies() {
  return [...new Set(BUNDLED_FACES.map((face) => face.family))];
}

export function missingFontFiles(dir = FONT_DIR) {
  return BUNDLED_FACES.filter((face) => !existsSync(join(dir, face.file)));
}

export function buildFontCss(dir = FONT_DIR) {
  return BUNDLED_FACES.map((face) => {
    const url = pathToFileURL(join(dir, face.file)).href;
    return `@font-face { font-family: '${face.family}'; font-style: normal; font-weight: ${face.weight}; ` +
      `font-display: block; src: url("${url}") format("${face.format}"); }`;
  }).join('\n');
}

export function availableWeights(family) {
  const key = familyKey(family);
  return BUNDLED_FACES.filter((face) => familyKey(face.family) === key).map((face) => face.weight).sort((a, b) => a - b);
}

// CSS Fonts 4 字重比對：要的字重沒有時，瀏覽器實際會用哪一個。
export function nearestWeight(requested, available) {
  const weights = [...new Set(available)].sort((a, b) => a - b);
  if (!weights.length) return null;
  const want = Number(requested) || 400;
  if (weights.includes(want)) return want;
  if (want >= 400 && want <= 500) {
    const up = weights.filter((w) => w > want && w <= 500);
    if (up.length) return up[0];
    const down = weights.filter((w) => w < want).reverse();
    if (down.length) return down[0];
    return weights.find((w) => w > 500);
  }
  if (want < 400) {
    const down = weights.filter((w) => w < want).reverse();
    if (down.length) return down[0];
    return weights.find((w) => w > want);
  }
  const up = weights.filter((w) => w > want);
  if (up.length) return up[0];
  return weights.filter((w) => w < want).reverse()[0];
}
AGENT_LAZYPACK_SOCIAL_CARDS_SCRIPTS_FONTS_MJS_FEC4880F3E

# social-cards/scripts/image_files.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/scripts/image_files.mjs")"
cat > "{{SYNC_ROOT}}/skills/social-cards/scripts/image_files.mjs" <<'AGENT_LAZYPACK_SOCIAL_CARDS_SCRIPTS_IMAGE_FILES_MJS_F07AF05E49'
// 圖片檔有沒有截斷：只讀檔案結構、不解碼，不需要額外套件。
// Chrome 對「檔頭完整、內容只有前半段」的圖回報載入成功（complete、naturalWidth、decode() 都過），
// 畫面上只有上面一截，所以要看檔案本身。認得 PNG、JPEG、GIF、WebP、AVIF；其他格式不判斷。
// 每個格式的函式回傳 {issue, note}：issue 是畫面不完整（要擋），note 是檔尾不合規格但畫面完整（只提醒）。

import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const FINE = { issue: null, note: null };
const cut = (issue) => ({ issue, note: null });

function pngIssue(b) {
  for (let i = 8; i + 8 <= b.length;) {
    const end = i + 12 + b.readUInt32BE(i);
    if (end > b.length) return cut('PNG 的資料中途斷掉');
    if (b.toString('latin1', i + 4, i + 8) === 'IEND') return FINE;
    i = end;
  }
  return cut('PNG 沒有結尾（IEND）');
}

// 逐段走到結尾標記 EOI；縮圖藏在 APP 段裡，照長度跳過，不會把縮圖的 EOI 當成整張的。
function jpegIssue(b) {
  let i = 2;
  while (i + 1 < b.length) {
    if (b[i] !== 0xff) { i += 1; continue; }        // 壓縮資料
    const marker = b[i + 1];
    if (marker === 0xd9) return FINE;                // EOI
    if (marker === 0xff) { i += 1; continue; }        // 填充位元組
    if (marker === 0x00 || marker === 0x01 || (marker >= 0xd0 && marker <= 0xd8)) { i += 2; continue; }
    if (i + 4 > b.length) break;
    i += 2 + b.readUInt16BE(i + 2);
  }
  return jpegPictureIsWhole(b) ? { issue: null, note: 'JPEG 少了結尾標記，但畫面資料是完整的' } : cut('JPEG 沒有結尾（EOI）');
}

// 沒有結尾標記的 JPEG，畫面資料到底齊不齊。一般（循序）JPEG 把每個區塊的編碼走過一遍，數到應有的數量才算齊；
// 漸進式 JPEG 看每個色版的係數是不是都掃到最細，而且最後一次掃描只是補細節（斷在這裡肉眼看不出來）。看不懂的一律當成不齊。
function jpegPictureIsWhole(b) {
  const tables = {};
  let frame = null;
  let interval = 0;
  let lastRefines = false;
  const fine = new Map();  // 漸進式：色版 → 已掃到最細的係數
  let i = 2;
  while (i + 4 <= b.length) {
    const marker = b[i + 1];
    if (b[i] !== 0xff || marker === 0xff) { i += 1; continue; }
    if (marker === 0x00 || marker === 0x01 || (marker >= 0xd0 && marker <= 0xd8)) { i += 2; continue; }
    const s = i + 4;
    const end = i + 2 + b.readUInt16BE(i + 2);
    if (end > b.length) return false;
    if (marker >= 0xc0 && marker <= 0xc2) {
      frame = { progressive: marker === 0xc2, height: b.readUInt16BE(s + 1), width: b.readUInt16BE(s + 3),
        parts: Array.from({ length: b[s + 5] }, (_, k) => ({ id: b[s + 6 + 3 * k], h: b[s + 7 + 3 * k] >> 4, v: b[s + 7 + 3 * k] & 15 })) };
    } else if (marker > 0xc2 && marker < 0xd0 && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc) return false;
    else if (marker === 0xdd) interval = b.readUInt16BE(s);
    else if (marker === 0xc4) {
      for (let p = s; p + 17 <= end;) {
        const counts = b.subarray(p + 1, p + 17);
        const total = counts.reduce((sum, n) => sum + n, 0);
        tables[b[p]] = { counts, symbols: b.subarray(p + 17, p + 17 + total) };
        p += 17 + total;
      }
    } else if (marker === 0xda) {
      if (!frame || !frame.height) return false;
      const scan = Array.from({ length: b[s] }, (_, k) => ({ id: b[s + 1 + 2 * k], dc: b[s + 2 + 2 * k] >> 4, ac: b[s + 2 + 2 * k] & 15 }));
      const [from, to, approx] = b.subarray(s + 1 + 2 * scan.length, end);
      if (!frame.progressive) return scan.length === frame.parts.length && scanIsWhole(b, end, frame, scan, tables, interval);
      lastRefines = approx >> 4 > 0;
      if ((approx & 15) === 0) for (const { id } of scan) for (let k = from; k <= to; k += 1) fine.set(id, (fine.get(id) || new Set()).add(k));
    }
    i = end;
  }
  return Boolean(frame?.progressive) && lastRefines && frame.parts.every(({ id }) => fine.get(id)?.size === 64);
}

function scanIsWhole(b, start, frame, scan, tables, interval) {
  const lookup = new Map();
  const table = (id) => {                            // 編碼長度 → 起始編碼與符號位置
    if (!lookup.has(id)) {
      let code = 0;
      let first = 0;
      lookup.set(id, { symbols: tables[id].symbols, rows: [...tables[id].counts].map((count) => {
        const row = { code, count, first };
        code = (code + count) * 2;
        first += count;
        return row;
      }) });
    }
    return lookup.get(id);
  };
  let p = start;
  let bits = 0;
  let held = 0;
  const END = new Error('end of data');
  const bit = () => {
    if (!held) {
      if (p >= b.length) throw END;
      bits = b[p];
      p += 1;
      if (bits === 0xff) {
        if (b[p] !== 0) throw END;
        p += 1;
      }
      held = 8;
    }
    held -= 1;
    return (bits >> held) & 1;
  };
  const skip = (n) => { for (let k = 0; k < n; k += 1) bit(); };
  const symbol = ({ symbols, rows }) => {
    let code = 0;
    for (const row of rows) {
      code = code * 2 + bit();
      if (code - row.code < row.count) return symbols[row.first + code - row.code];
    }
    throw END;
  };
  const most = (key) => Math.max(...frame.parts.map((part) => part[key]));
  const units = frame.parts.length === 1
    ? Math.ceil(frame.width / 8) * Math.ceil(frame.height / 8)
    : Math.ceil(frame.width / (8 * most('h'))) * Math.ceil(frame.height / (8 * most('v')));
  try {
    const plan = scan.flatMap(({ id, dc, ac }) => {
      const part = frame.parts.find((one) => one.id === id);
      return Array(frame.parts.length === 1 ? 1 : part.h * part.v).fill([table(dc), table(16 + ac)]);
    });
    for (let unit = 0; unit < units; unit += 1) {
      if (interval && unit && unit % interval === 0) {  // 重新開始標記：對齊到位元組再跳過
        held = 0;
        if (b[p] !== 0xff || b[p + 1] < 0xd0 || b[p + 1] > 0xd7) return false;
        p += 2;
      }
      for (const [dc, ac] of plan) {
        skip(symbol(dc));
        for (let k = 1; k < 64; k += 1) {
          const value = symbol(ac);
          if (value === 0) break;
          k += value >> 4;
          skip(value & 15);
        }
      }
    }
    return true;
  } catch {
    return false;
  }
}

function gifIssue(b) {
  const broken = cut('GIF 的資料中途斷掉');
  const table = (flags) => (flags & 0x80 ? 3 * 2 ** ((flags & 7) + 1) : 0);
  if (b.length < 13) return broken;
  let i = 13 + table(b[10]);
  let frames = 0;
  const skipBlocks = () => {                         // 子區塊：長度＋內容，長度 0 結束
    while (i < b.length && b[i] !== 0) i += b[i] + 1;
    i += 1;
    return i <= b.length;
  };
  while (i < b.length && b[i] !== 0x3b) {
    if (b[i] === 0x21) i += 2;
    else if (b[i] === 0x2c) {
      if (i + 10 > b.length) return broken;
      i += 10 + table(b[i + 9]) + 1;
      frames += 1;
    } else break;                                    // 結尾後面的雜訊
    if (!skipBlocks()) return broken;
  }
  return frames ? FINE : broken;
}

// AVIF 是一個接一個的盒子，每個開頭寫自己的長度；認不得的盒子名稱當成檔尾雜訊，不判斷。
function avifIssue(b) {
  let hasData = false;
  for (let i = 0; i + 8 <= b.length;) {
    const type = b.toString('latin1', i + 4, i + 8);
    if (!['ftyp', 'meta', 'mdat', 'moov', 'free', 'skip', 'uuid'].includes(type)) break;
    let size = b.readUInt32BE(i);
    if (size === 1 && i + 16 <= b.length) size = Number(b.readBigUInt64BE(i + 8));
    if (size === 0) return FINE;                     // 一直到檔尾，看不出有沒有斷
    if (size < 8 || i + size > b.length) return cut('AVIF 的資料中途斷掉');
    hasData = hasData || type === 'mdat' || type === 'moov';
    i += size;
  }
  return hasData || b.includes('idat') ? FINE : cut('AVIF 沒有圖片資料');
}

export function inspectImage(b) {
  if (b.length >= 8 && b.readUInt32BE(0) === 0x89504e47) return pngIssue(b);
  if (b.length >= 3 && b[0] === 0xff && b[1] === 0xd8) return jpegIssue(b);
  if (/^GIF8[79]a/.test(b.toString('latin1', 0, 6))) return gifIssue(b);
  if (b.toString('latin1', 0, 4) === 'RIFF' && b.toString('latin1', 8, 12) === 'WEBP') {
    return b.readUInt32LE(4) + 8 > b.length ? cut('WebP 比檔頭宣告的長度短') : FINE;
  }
  if (b.toString('latin1', 4, 8) === 'ftyp' && /avi[fs]/.test(b.toString('latin1', 8, Math.min(b.length, b.readUInt32BE(0), 64)))) return avifIssue(b);
  return FINE;
}

// 卡片上的圖片網址（file: 或 data:）→ {issue, note}。讀不到的檔由「沒載入」另外報。
export function inspectUrl(url) {
  try {
    if (url.startsWith('file:')) return inspectImage(readFileSync(fileURLToPath(url.split(/[?#]/)[0])));
    const data = /^data:[^,]*;base64,(.*)$/s.exec(url);
    return data ? inspectImage(Buffer.from(data[1], 'base64')) : FINE;
  } catch {
    return FINE;
  }
}
AGENT_LAZYPACK_SOCIAL_CARDS_SCRIPTS_IMAGE_FILES_MJS_F07AF05E49

# social-cards/scripts/png_mark.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/scripts/png_mark.mjs")"
cat > "{{SYNC_ROOT}}/skills/social-cards/scripts/png_mark.mjs" <<'AGENT_LAZYPACK_SOCIAL_CARDS_SCRIPTS_PNG_MARK_MJS_DC993DF2AB'
// 匯出的 PNG 在檔內留一個標記，重新匯出時才知道哪些檔是自己產生的、可以取代。
// 標記是 tEXt 區塊，內容含「去掉標記後整個檔」的 SHA-256：匯出後被別的軟體改過就對不上，當成使用者的檔。

import { createHash } from 'node:crypto';
import { existsSync, readFileSync, realpathSync, renameSync, rmSync, statSync, writeFileSync } from 'node:fs';

const KEY = 'Software\0social-cards export sha256=';
const TABLE = Array.from({ length: 256 }, (_, n) => {
  let c = n;
  for (let k = 0; k < 8; k += 1) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
  return c >>> 0;
});
const crc32 = (b) => {
  let c = 0xffffffff;
  for (const byte of b) c = TABLE[(c ^ byte) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
};
const sha256 = (b) => createHash('sha256').update(b).digest('hex');
const isPng = (b) => b.length > 33 && b.readUInt32BE(0) === 0x89504e47 && b.toString('latin1', 12, 16) === 'IHDR';

export function markPng(png) {
  const body = Buffer.from(`tEXt${KEY}${sha256(png)}`, 'latin1');
  const length = Buffer.alloc(4);
  length.writeUInt32BE(body.length - 4);
  const crc = Buffer.alloc(4);
  crc.writeUInt32BE(crc32(body));
  return Buffer.concat([png.subarray(0, 33), length, body, crc, png.subarray(33)]);  // IHDR 固定在前 33 個位元組
}

export function isOwnExport(png) {
  if (!isPng(png)) return false;
  const size = png.readUInt32BE(33);
  const text = png.toString('latin1', 37, 41 + size);
  if (!text.startsWith(`tEXt${KEY}`)) return false;
  return text.slice(4 + KEY.length) === sha256(Buffer.concat([png.subarray(0, 33), png.subarray(45 + size)]));
}

// 那裡已經有的檔能不能取代：只有這支工具匯出、之後沒被改過的才可以。讀不了就當成別人的。
export function existingFileProblem(target, name) {
  if (!existsSync(target)) return null;
  if (!statSync(target).isFile()) return `匯出會寫成 ${name}，但那裡已經有同名的資料夾：先改名`;
  let data;
  try {
    data = readFileSync(target);
  } catch (error) {
    return `資料夾裡已經有 ${name}，而且讀不了（${error.code || error.message}），不會蓋掉它：先改名或移走再重跑`;
  }
  return isOwnExport(data) ? null
    : `資料夾裡已經有 ${name}，不是這支工具匯出的，或匯出後改過，不會蓋掉它：先改名或移走再重跑（0.2.0 以前匯出的舊成品也會這樣，移到垃圾桶就好）`;
}

// 寫一張匯出的 PNG：先寫暫存檔，換過去之前再查一次，檢查之後才出現的檔也不蓋。回傳問題說明，寫好了回傳 null。
export function writeExport(target, name, png) {
  const temp = `${target}.${process.pid}.tmp`;
  try {
    writeFileSync(temp, markPng(png));
    const problem = existingFileProblem(target, name);
    if (!problem) renameSync(temp, existsSync(target) ? realpathSync.native(target) : target);
    return problem;
  } catch (error) {
    return `寫不進 ${name}（${error.code || error.message}）`;
  } finally {
    rmSync(temp, { force: true });
  }
}
AGENT_LAZYPACK_SOCIAL_CARDS_SCRIPTS_PNG_MARK_MJS_DC993DF2AB

# social-cards/scripts/runtime.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/scripts/runtime.mjs")"
cat > "{{SYNC_ROOT}}/skills/social-cards/scripts/runtime.mjs" <<'AGENT_LAZYPACK_SOCIAL_CARDS_SCRIPTS_RUNTIME_MJS_6CE91E0728'
// social-cards 的執行環境：Playwright 的 node_modules 不放在技能資料夾（Google Drive），
// 而在本機共用資料區 $AGENT_DATA_HOME/social-cards/（預設 ~/.local/share/agent-tools/social-cards/）。
// 瀏覽器不另外下載：依序用 --browser／SOCIAL_CARDS_BROWSER、Playwright 共用快取裡已有的 Chromium、
// 這台已安裝的 Chrome／Edge／Chromium。都沒有就停下說明，不自動下載。

import { existsSync } from 'node:fs';
import { createRequire } from 'node:module';
import { homedir, platform as osPlatform } from 'node:os';
import { join } from 'node:path';

export function agentDataHome(env = process.env) {
  return env.AGENT_DATA_HOME || join(homedir(), '.local', 'share', 'agent-tools');
}

export function runtimeDir(env = process.env) {
  return env.SOCIAL_CARDS_RUNTIME || join(agentDataHome(env), 'social-cards');
}

export function loadPlaywright(env = process.env) {
  const dir = runtimeDir(env);
  const req = createRequire(join(dir, 'package.json'));
  try {
    const playwright = req('playwright');
    let version = 'unknown';
    try { version = req('playwright/package.json').version; } catch { /* 舊版沒有匯出 package.json */ }
    return { playwright, version, dir };
  } catch (error) {
    return { error, dir };
  }
}

export function systemBrowserCandidates(platform = osPlatform(), env = process.env) {
  if (platform === 'darwin') {
    const apps = ['/Applications', join(homedir(), 'Applications')];
    const names = [
      ['Google Chrome.app/Contents/MacOS/Google Chrome', 'Google Chrome'],
      ['Microsoft Edge.app/Contents/MacOS/Microsoft Edge', 'Microsoft Edge'],
      ['Chromium.app/Contents/MacOS/Chromium', 'Chromium'],
    ];
    return apps.flatMap((dir) => names.map(([rel, label]) => ({ path: join(dir, rel), label })));
  }
  if (platform === 'win32') {
    const roots = [env.PROGRAMFILES, env['PROGRAMFILES(X86)'], env.LOCALAPPDATA].filter(Boolean);
    return roots.flatMap((root) => [
      { path: join(root, 'Google', 'Chrome', 'Application', 'chrome.exe'), label: 'Google Chrome' },
      { path: join(root, 'Microsoft', 'Edge', 'Application', 'msedge.exe'), label: 'Microsoft Edge' },
    ]);
  }
  return ['/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser',
    '/usr/bin/microsoft-edge'].map((path) => ({ path, label: path.split('/').pop() }));
}

// GPU 算圖偶爾在字上多出小方塊或毛刺（2027-01-02 實測：手寫字型當標題的卡 520 次有 15 次，關掉 GPU 是 0 次；
// 16 種範本的成品看不出差別），所以匯出一律不用 GPU。
export const RENDER_ARGS = ['--disable-gpu'];

// 回傳 {launchOptions, label, path} 或 {error}。exists 可在測試時替換。
export function chooseBrowser(chromium, { browserPath = null, env = process.env, platform = osPlatform(), exists = existsSync } = {}) {
  const explicit = browserPath || env.SOCIAL_CARDS_BROWSER;
  if (explicit) {
    if (!exists(explicit)) return { error: `指定的瀏覽器不存在：${explicit}` };
    return { launchOptions: { executablePath: explicit }, label: '指定的瀏覽器', path: explicit };
  }
  let bundled = null;
  try { bundled = chromium.executablePath(); } catch { bundled = null; }
  if (bundled && exists(bundled)) {
    return { launchOptions: {}, label: 'Playwright 共用快取裡的 Chromium', path: bundled };
  }
  const found = systemBrowserCandidates(platform, env).find((candidate) => exists(candidate.path));
  if (found) return { launchOptions: { executablePath: found.path }, label: `這台已安裝的 ${found.label}`, path: found.path };
  return {
    error: [
      '找不到可用的 Chromium 系瀏覽器，這次不截圖、也不自動下載。',
      `Playwright 要的瀏覽器不在共用快取（${bundled || '未知路徑'}），這台也沒有 Chrome／Edge／Chromium。`,
      '請擇一：安裝 Google Chrome；或用 --browser／SOCIAL_CARDS_BROWSER 指定已有的瀏覽器；',
      '或經使用者同意後，在執行環境資料夾跑 npx playwright install chromium（會下載 Playwright 的 Chromium，約一百多 MB，放在本機快取，不進 Google Drive）。',
    ].join('\n'),
  };
}

export function setupHint(dir) {
  return [
    `找不到 Playwright：${dir}/node_modules/playwright 不存在。`,
    '請先建立執行環境（會從 npm 下載 playwright 套件，約 15 MB，裝在本機、不進 Google Drive）：',
    '  node "<social-cards>/scripts/setup-runtime.mjs"',
    '要裝到別的位置時設 SOCIAL_CARDS_RUNTIME；只看會做什麼加 --dry-run。',
  ].join('\n');
}
AGENT_LAZYPACK_SOCIAL_CARDS_SCRIPTS_RUNTIME_MJS_6CE91E0728

# social-cards/scripts/screenshot.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/scripts/screenshot.mjs")"
cat > "{{SYNC_ROOT}}/skills/social-cards/scripts/screenshot.mjs" <<'AGENT_LAZYPACK_SOCIAL_CARDS_SCRIPTS_SCREENSHOT_MJS_8817456FDC'
#!/usr/bin/env node
// 社群圖卡匯出：先檢查、全部通過才截 2x PNG。
// 改寫自 Raymond Hou（雷蒙）的 social-cards 截圖腳本，授權 CC BY-NC-SA 4.0；本機加上截圖前檢查、
// 內附字型離線載入、共用執行環境與瀏覽器選擇，HTML 預設保留。
//
// 用法：node scripts/screenshot.mjs <圖卡資料夾> [--handle @帳號] [--size 4:5|1:1] [--check-only] [--clean-html] [--browser <路徑>] [--fix-spacing] [--allow-spacing <片段> <理由>]

import { spawnSync } from 'node:child_process';
import { accessSync, constants, existsSync, readdirSync, readFileSync, realpathSync, statSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import {
  collectCardMeasurements, evaluateFontUsage, evaluateMeasurements, evaluateWarnings, findHandle, loadBackgrounds, loadBundledFonts,
  otherFileProblems, parseArgs, scanSource, spacingAllowed, spacingHtmlFix, unmatchedFamilies, usage, CARD_SIZES,
} from './card_checks.mjs';
import { collectFontUsage, resolveFamilies } from './card_fonts.mjs';
import { BUNDLED_FACES, FONT_DIR, FONT_SOURCES, buildFontCss, missingFontFiles } from './fonts.mjs';
import { inspectUrl } from './image_files.mjs';
import { existingFileProblem, writeExport } from './png_mark.mjs';
import { RENDER_ARGS, chooseBrowser, loadPlaywright, setupHint } from './runtime.mjs';

const opts = parseArgs(process.argv.slice(2));
if (opts.help) {
  console.log(usage());
  process.exit(0);
}
if (opts.errors.length) {
  console.error(`${opts.errors.join('\n')}\n\n${usage()}`);
  process.exit(2);
}
if (opts.allowErrors.length) {
  console.error(`${opts.allowErrors.join('\n')}\nRESULT=FAIL（放行參數不算，沒有檢查也沒有產出 PNG）`);
  process.exit(1);
}

const dir = resolve(opts.folder);
let files;
try {
  if (!statSync(dir).isDirectory()) throw new Error('not a directory');
  files = readdirSync(dir).filter((f) => f.endsWith('.html') && f !== 'preview.html').sort();
} catch {
  console.error(`找不到圖卡資料夾：${dir}`);
  process.exit(2);
}
if (!files.length) {
  console.error(`資料夾裡沒有圖卡 HTML（preview.html 不算）：${dir}`);
  process.exit(2);
}

if (!opts.checkOnly) {
  try {
    accessSync(dir, constants.W_OK);
  } catch {
    console.error(`沒有寫入 ${dir} 的權限，匯不出 PNG：換一個資料夾，或改成寫得進去的位置（只想檢查就加 --check-only）`);
    process.exit(2);
  }
}

const handleInfo = opts.handle ? { handle: opts.handle, path: '--handle' } : findHandle(dir);
const report = new Map(files.map((f) => [f, { problems: [], warnings: [], fonts: null }]));

console.log(`social-cards 截圖前檢查：${dir}（${files.length} 張，尺寸 ${opts.size}＝${CARD_SIZES[opts.size].width}×${CARD_SIZES[opts.size].height}）`);
console.log(handleInfo
  ? `帳號比對：${handleInfo.handle}（來自 ${handleInfo.path}）`
  : '帳號比對：沒有 --handle 也找不到 .handle，只檢查範本佔位字（第一次確認帳號後請寫入 .handle）');

const allowedLines = opts.allowSpacing.map(() => []);
if (opts.fixSpacing) {
  for (const file of files) {
    const fixed = spacingHtmlFix(readFileSync(join(dir, file), 'utf8'), opts.allowSpacing);
    if (fixed.count) writeFileSync(join(dir, file), fixed.html);
    console.log(`[${file}] 補了 ${fixed.count} 處半形空白`);
  }
}
for (const file of files) {
  const used = [];
  const { problems, warnings } = scanSource(readFileSync(join(dir, file), 'utf8'), { allowSpacing: opts.allowSpacing, used });
  report.get(file).problems.push(...problems);
  report.get(file).warnings.push(...warnings);
  spacingAllowed(opts.allowSpacing, used).forEach(([, count, where], index) => {
    if (count) allowedLines[index].push(`${file} ${count} 處（${where}）`);
  });
}
opts.allowSpacing.forEach((piece, index) => {
  console.log(`中英空白放行：「${piece}」（${opts.allowReasons[index]}）：`
    + (allowedLines[index].length ? `放行 ${allowedLines[index].join('、')}` : '沒有對到任何一處，片段要和檢查列出的那一處相同'));
});

const missingFonts = missingFontFiles();
if (missingFonts.length) {
  const families = [...new Set(missingFonts.map((face) => face.family))];
  console.error(`內附字型檔不在 ${FONT_DIR}：${missingFonts.map((face) => face.file).join('、')}`);
  console.error(`這次不截圖（不改用系統字或網路字型）。補檔來源：${families.map((f) => FONT_SOURCES[f]).join('；')}`);
  process.exit(2);
}

const runtime = loadPlaywright();
if (runtime.error) {
  console.error(setupHint(runtime.dir));
  process.exit(2);
}
const { chromium } = runtime.playwright;
const choice = chooseBrowser(chromium, { browserPath: opts.browser });
if (choice.error) {
  console.error(choice.error);
  process.exit(2);
}
console.log(`瀏覽器：${choice.label}（${choice.path}）　Playwright ${runtime.version}（${runtime.dir}）`);

const fontCss = buildFontCss();
const size = CARD_SIZES[opts.size];
const browser = await chromium.launch({ headless: true, args: RENDER_ARGS, ...choice.launchOptions });
const context = await browser.newContext({ deviceScaleFactor: 2, viewport: { width: size.width, height: size.height } });
const shots = new Map();
const usedFiles = new Map();  // 卡片用到的本機檔 → 用到它的卡片

try {
  for (const file of files) {
    const entry = report.get(file);
    const page = await context.newPage();
    const remote = [];
    await page.route(/^https?:\/\//i, (route) => {
      remote.push(route.request().url());
      return route.abort();
    });
    // 卡片用到的每個本機檔（圖、SVG 裡的圖、遮罩、邊框、影片封面…）都會經過這裡，不用逐一認 CSS 寫法。
    const localFiles = new Map();
    const self = pathToFileURL(join(dir, file)).href;
    const note = (request, failed) => {
      const url = request.url();
      if (url.startsWith('file:') && url !== self) localFiles.set(url, { url, type: request.resourceType(), failed: failed || localFiles.get(url)?.failed || false });
    };
    page.on('request', (request) => note(request, false));
    page.on('requestfailed', (request) => note(request, request.failure()?.errorText !== 'net::ERR_ABORTED'));  // 影片只讀一段就停也會報中止
    await page.goto(self, { waitUntil: 'load' });
    await page.addStyleTag({ content: fontCss });
    const fontStatus = await page.evaluate(loadBundledFonts, BUNDLED_FACES);
    for (const face of fontStatus.filter((f) => f.status !== 'loaded')) {
      entry.problems.push(`內附字型沒載入：${face.family} ${face.weight}（${face.status}）`);
    }
    await page.evaluate(() => Promise.all([...document.images].map((img) => (img.complete ? null : img.decode().catch(() => null)))));

    const measurements = await page.evaluate(collectCardMeasurements);
    for (const img of measurements.images) img.file = inspectUrl(img.url);
    const loaded = await page.evaluate(loadBackgrounds, measurements.backgrounds.map((bg) => bg.url));
    measurements.backgrounds.forEach((bg, i) => Object.assign(bg, { loaded: loaded[i], file: inspectUrl(bg.url) }));
    entry.problems.push(...evaluateMeasurements(measurements, { size: opts.size, expectedHandle: handleInfo?.handle }));
    entry.warnings.push(...evaluateWarnings(measurements));

    const client = await context.newCDPSession(page);
    await client.send('DOM.enable');
    await client.send('CSS.enable');
    const usageEntries = await collectFontUsage(client, measurements.elements);
    const aliases = await resolveFamilies(page, client, unmatchedFamilies(usageEntries));
    await client.detach();
    const fonts = evaluateFontUsage(usageEntries, aliases);
    entry.fonts = fonts;
    entry.problems.push(...fonts.problems);
    entry.warnings.push(...fonts.warnings);
    for (const url of [...new Set(remote)]) {
      entry.problems.push(`引用了網路資源（截圖時已擋下）：${url}；圖片請下載到本機、用絕對路徑`);
    }

    const others = otherFileProblems([...localFiles.values()], measurements, inspectUrl);
    entry.problems.push(...others.problems);
    entry.warnings.push(...others.warnings);
    for (const { url, type } of localFiles.values()) {
      if (type === 'font' || type === 'stylesheet' || type === 'script') continue;
      try { usedFiles.set(realpathSync.native(fileURLToPath(url.split(/[?#]/)[0])), file); } catch { /* 沒載入的已經報過 */ }
    }
    if (!entry.problems.length && !opts.checkOnly) {
      const card = await page.$('.card');
      shots.set(file, await card.screenshot());
    }
    await page.close();
  }
} finally {
  await browser.close();
}

// 匯出會寫到哪裡：同名的檔正被某張卡使用，或不是這支工具匯出的，就停，不蓋掉。
const pngOf = (file) => file.replace(/\.html$/, '.png');
for (const file of files) {
  const target = join(dir, pngOf(file));
  if (!existsSync(target)) continue;
  const user = usedFiles.get(realpathSync.native(target));
  if (user) report.get(file).problems.push(`匯出會寫成 ${pngOf(file)}，但 ${user} 正在用這個檔當圖，會被蓋掉：把圖改名（並改卡片裡的路徑）再重跑`);
  else {
    const problem = existingFileProblem(target, pngOf(file));
    if (problem) report.get(file).problems.push(problem);
  }
}

let failed = 0;
for (const [file, entry] of report) {
  const fontLine = entry.fonts
    ? `fonts_used=${entry.fonts.used.join(', ') || '（無）'} missing=${entry.fonts.missing.join(', ') || '無'}`
      + (entry.fonts.substitutions.length ? ` substitutes=${entry.fonts.substitutions.join(', ')}` : '')
    : '';
  if (entry.problems.length) {
    failed += 1;
    console.log(`[${file}] 有 ${entry.problems.length} 個問題　${fontLine}`);
    entry.problems.forEach((p) => console.log(`  - ${p}`));
  } else {
    console.log(`[${file}] OK　${fontLine}`);
  }
  entry.warnings.forEach((w) => console.log(`  提醒：${w}`));
}

if (failed) {
  const stale = readdirSync(dir).filter((f) => f.endsWith('.png'));
  if (stale.length) {
    console.log(`注意：資料夾裡有 ${stale.length} 個先前留下的 PNG（${stale.slice(0, 5).join('、')}${stale.length > 5 ? '…' : ''}），這次沒有更新，不能當成這次的成品。`);
  }
  console.log(`RESULT=FAIL（${failed} 張有問題；整批都沒有產出 PNG，修好後重跑）`);
  process.exit(1);
}
if (opts.checkOnly) {
  console.log('RESULT=PASS（--check-only，沒有產出 PNG）');
  process.exit(0);
}

for (const [file, buffer] of shots) {
  const target = join(dir, pngOf(file));
  const problem = writeExport(target, pngOf(file), buffer);
  if (problem) {
    console.log(`  - ${problem}`);
    console.log(`RESULT=FAIL（寫到 ${pngOf(file)} 時停下；前面標 ✅ 的已經寫好，其餘沒有產出）`);
    process.exit(1);
  }
  console.log(`✅ ${pngOf(file)}`);
}

if (opts.cleanHtml) {
  const targets = [...files, 'preview.html'].map((f) => join(dir, f)).filter((p) => {
    try { return statSync(p).isFile(); } catch { return false; }
  });
  const trashed = spawnSync('trash', targets, { stdio: 'inherit' });
  if (trashed.error || trashed.status !== 0) {
    console.log('HTML 沒有移到垃圾桶（找不到 trash 指令或被拒）；檔案原樣保留，請手動處理。');
  } else {
    console.log(`已把 ${targets.length} 個 HTML 移到垃圾桶。`);
  }
} else {
  console.log('HTML 保留在資料夾裡，可再編輯；要清掉時加 --clean-html（移到垃圾桶）。');
}
console.log(`RESULT=PASS　${shots.size} 張 2x PNG 在 ${dir}/`);
AGENT_LAZYPACK_SOCIAL_CARDS_SCRIPTS_SCREENSHOT_MJS_8817456FDC

# social-cards/scripts/setup-runtime.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/scripts/setup-runtime.mjs")"
cat > "{{SYNC_ROOT}}/skills/social-cards/scripts/setup-runtime.mjs" <<'AGENT_LAZYPACK_SOCIAL_CARDS_SCRIPTS_SETUP_RUNTIME_MJS_48480D629E'
#!/usr/bin/env node
// 建立或更新 social-cards 的 Playwright 執行環境。
// 位置：$SOCIAL_CARDS_RUNTIME，沒設時 $AGENT_DATA_HOME/social-cards（預設 ~/.local/share/agent-tools/social-cards）。
// 這個資料夾是本機可重生的資料：不進 Google Drive、Git、LazyPack；刪掉後重跑本腳本就回來。
//
//   node scripts/setup-runtime.mjs            # 無參數＝真的安裝／更新：從 npm 下載最新版 playwright 套件（約 15 MB），不下載瀏覽器
//   node scripts/setup-runtime.mjs --dry-run  # 只建資料夾與說明檔，印出會做什麼，不下載

import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chooseBrowser, loadPlaywright, runtimeDir } from './runtime.mjs';

const skillDir = join(dirname(fileURLToPath(import.meta.url)), '..');
const argv = process.argv.slice(2);
// 先檢查參數：任何不認得的（含空字串）都報錯；--help 只能單獨使用。
const unknown = argv.filter((a) => a !== '--dry-run' && a !== '--help' && a !== '-h');
if (unknown.length) {
  console.error(`不認得的參數：${unknown.map((a) => JSON.stringify(a)).join('、')}（只接受 --dry-run、--help）；沒有做任何事。`);
  process.exit(2);
}
if (argv.includes('--help') || argv.includes('-h')) {
  if (argv.length > 1) {
    console.error('--help 要單獨使用，不能和其他參數並用；沒有做任何事。');
    process.exit(2);
  }
  console.log('用法：node scripts/setup-runtime.mjs [--dry-run]\n  注意：無參數＝真的安裝／更新（從 npm 下載 playwright 到本機執行環境，約 15 MB，不下載瀏覽器）。\n  --dry-run 只建資料夾與說明檔，不下載；--help 只印這段說明，不做任何事。');
  process.exit(0);
}
const dryRun = argv.includes('--dry-run');
const dir = runtimeDir();

const readme = `# social-cards 執行環境

這個資料夾放 social-cards 技能截圖用的 Playwright 套件（node_modules）。Codex、Claude、AntiGravity 共用這一份。

- 是本機可重生的資料：不放 Google Drive、不進 Git 或 LazyPack；刪掉後重跑安裝就回來。
- 安裝或更新到最新版：\`node "<social-cards 技能資料夾>/scripts/setup-runtime.mjs"\`（只下載 npm 的 playwright 套件，不下載瀏覽器）。
- 截圖用的瀏覽器：Playwright 共用快取裡已有的 Chromium，或這台已安裝的 Chrome／Edge／Chromium（\`screenshot.mjs\` 會印出用了哪一個）。都沒有時才需要經使用者同意另外下載。
- 要換位置：設環境變數 \`SOCIAL_CARDS_RUNTIME\`。
`;

console.log(`social-cards 執行環境：${dir}`);
mkdirSync(dir, { recursive: true });
writeFileSync(join(dir, 'README.md'), readme);

const skillPkg = JSON.parse(readFileSync(join(skillDir, 'package.json'), 'utf8'));
const runtimePkg = {
  name: 'social-cards-runtime',
  private: true,
  description: 'Local Playwright runtime for the social-cards skill (regenerable, not synced).',
  dependencies: skillPkg.dependencies,
};
const npm = process.platform === 'win32' ? 'npm.cmd' : 'npm';
const npmArgs = ['install', 'playwright@latest', '--no-audit', '--no-fund'];

if (dryRun) {
  console.log('（--dry-run）已建立資料夾與 README.md；沒有寫 package.json、沒有下載。');
  console.log(`實際安裝會在該資料夾執行：PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 ${npm} ${npmArgs.join(' ')}`);
  process.exit(0);
}

if (!existsSync(join(dir, 'package.json'))) writeFileSync(join(dir, 'package.json'), `${JSON.stringify(runtimePkg, null, 2)}\n`);
const result = spawnSync(npm, npmArgs, {
  cwd: dir,
  stdio: 'inherit',
  env: { ...process.env, PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD: '1' },
  shell: process.platform === 'win32',
});
if (result.error || result.status !== 0) {
  console.error('npm install 失敗；技能資料夾沒有被改動。看上面的 npm 訊息處理後重跑。');
  process.exit(1);
}

const runtime = loadPlaywright();
if (runtime.error) {
  console.error(`裝完仍載入不到 playwright：${runtime.error.message}`);
  process.exit(1);
}
console.log(`✅ Playwright ${runtime.version} 已裝在 ${runtime.dir}`);
const choice = chooseBrowser(runtime.playwright.chromium);
console.log(choice.error ? choice.error : `截圖會用：${choice.label}（${choice.path}）`);
AGENT_LAZYPACK_SOCIAL_CARDS_SCRIPTS_SETUP_RUNTIME_MJS_48480D629E

# social-cards/tests/card_checks.test.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/tests/card_checks.test.mjs")"
cat > "{{SYNC_ROOT}}/skills/social-cards/tests/card_checks.test.mjs" <<'AGENT_LAZYPACK_SOCIAL_CARDS_TESTS_CARD_CHECKS_TEST_MJS_B84A825384'
// social-cards 截圖前檢查的單元測試（不開瀏覽器）。執行：node --test tests/
import assert from 'node:assert/strict';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import {
  TEMPLATE_MAIN_COLORS, evaluateFontUsage, evaluateMeasurements, evaluateWarnings, findHandle, objectFitIssue, otherFileProblems, outside, overlap, parseArgs,
  parseFontStack, scanSource, templateColorsLeft, unmatchedFamilies,
  LONE_PLACEHOLDER, NEAR_SAME_CONTRAST, UPSCALE_LIMIT, backdropColours, contrastRatio, lowestContrast, upscale,
  spacingGapsInHtml, spacingGapsInText, spacingListed, spacingProblem,
} from '../scripts/card_checks.mjs';
import { aliasKey, collectFontUsage, resolveFamilies } from '../scripts/card_fonts.mjs';
import { BUNDLED_FACES, FONT_DIR, buildFontCss, missingFontFiles, nearestWeight } from '../scripts/fonts.mjs';
import { RENDER_ARGS, chooseBrowser, runtimeDir, systemBrowserCandidates } from '../scripts/runtime.mjs';

const SKILL = join(dirname(fileURLToPath(import.meta.url)), '..');
const rect = (left, top, width, height) => ({ left, top, width, height, right: left + width, bottom: top + height });
const card = { ...rect(0, 0, 1080, 1350), scrollWidth: 1080, scrollHeight: 1350, clientWidth: 1080, clientHeight: 1350 };
const base = () => ({ hasCard: true, card: { ...card }, elements: [], texts: [], images: [], imageAreas: [], handles: [] });
const text = (index, label, r, extra = {}) => ({ index, label, text: label, rect: r, clips: [], clipsSelf: false, ancestors: [0], allowOverlap: false, ...extra });

test('parseArgs reads options and rejects bad size', () => {
  const opts = parseArgs(['out', '--handle', 'me', '--size', '1:1', '--check-only', '--clean-html']);
  assert.equal(opts.folder, 'out');
  assert.equal(opts.handle, '@me');
  assert.equal(opts.size, '1:1');
  assert.ok(opts.checkOnly && opts.cleanHtml);
  assert.deepEqual(opts.errors, []);
  assert.ok(parseArgs(['out', '--size', '16:9']).errors.length);
  assert.ok(parseArgs([]).errors.length);
  assert.equal(parseArgs(['out']).cleanHtml, false, 'HTML 預設保留');
});

test('scanSource flags template placeholders but ignores comments', () => {
  const html = '<!-- <img src="your-screenshot.png"> --><h1>標題標題</h1><p>內文內文</p><span>@yourhandle</span>';
  const { problems } = scanSource(html);
  assert.equal(problems.length, 3);
  assert.ok(!problems.some((p) => p.includes('your-screenshot')));
  assert.equal(scanSource('<img src="your-screenshot.png">').problems.length, 1);
  assert.equal(scanSource('<h1>真正的標題</h1>').problems.length, 0);
  assert.equal(scanSource('<link href="https://fonts.googleapis.com/css2?x">').warnings.length, 1);
});

test('主色還是預設範本的顏色只提醒，不算問題；換過色就不提醒', () => {
  const colorLine = (result) => result.warnings.filter((w) => w.includes('還是範本預設色'));
  for (const [theme, color] of Object.entries(TEMPLATE_MAIN_COLORS)) {
    // 常數和範本一起改：每個色碼都真的在那一套的四個範本裡
    for (const file of ['cover', 'content-text', 'content-image', 'cta']) {
      const html = readFileSync(join(SKILL, 'assets', theme, `${file}.html`), 'utf8');
      assert.ok(html.includes(color), `${theme}/${file} 應該有 ${color}`);
      const kept = scanSource(html.replaceAll('標題', '題目').replaceAll('內文', '文字'));
      assert.equal(colorLine(kept).length, 1, `${theme}/${file} 沒換色要提醒`);
      assert.match(colorLine(kept)[0], new RegExp(`${theme} ${color}.*個人風格檔有定義就照它換.*當次指定用預設色就不用理會`));
      // 提醒不會變成問題：問題數和換過色的那一份一樣（擋不擋、結束碼都看問題數）
      const swapped = scanSource(html.replaceAll('標題', '題目').replaceAll('內文', '文字').replaceAll(color, '#7A3B1D').replaceAll('rgba(74,184,151,', 'rgba(122,59,29,'));  // 光暈是同一個顏色的 rgba 寫法，要一起換
      assert.deepEqual(colorLine(swapped), [], `${theme}/${file} 換過色不提醒`);
      assert.deepEqual(kept.problems, swapped.problems);
    }
  }
  assert.deepEqual(templateColorsLeft('<style>.t{color:#e27f2e}</style>'), ['orange-light #E27F2E'], '大小寫不分');
  assert.deepEqual(templateColorsLeft('<!-- #E27F2E --><style>/* #4AB897 */ .t{color:#E27F2E9}</style>'), [], '註解與別的色碼不算');
  assert.deepEqual(templateColorsLeft('<style>.t{color:#E27F2E99}</style>'), ['orange-light #E27F2E'], '帶透明度的八碼是同一個顏色');
  assert.deepEqual(colorLine(scanSource('<h1 style="color:#0072CE">指名用的品牌版</h1>')), [], '使用者指名才用的 brand 範本不提醒');
  assert.deepEqual(scanSource('<h1>真正的標題</h1>').warnings, []);
});

test('objectFitIssue reports cover crop and fill distortion only', () => {
  const box = { boxWidth: 914, boxHeight: 519 };
  assert.match(objectFitIssue({ naturalWidth: 900, naturalHeight: 1600, fit: 'cover', ...box }), /裁掉了原圖約 68%/);
  assert.equal(objectFitIssue({ naturalWidth: 900, naturalHeight: 1600, fit: 'contain', ...box }), null);
  assert.match(objectFitIssue({ naturalWidth: 900, naturalHeight: 1600, fit: 'fill', ...box }), /拉伸變形/);
  assert.equal(objectFitIssue({ naturalWidth: 914, naturalHeight: 519, fit: 'fill', ...box }), null);
  assert.match(objectFitIssue({ naturalWidth: 2000, naturalHeight: 519, fit: 'none', ...box }), /none 裁掉/);
});

test('outside and overlap geometry', () => {
  assert.equal(outside(rect(10, 10, 100, 100), rect(0, 0, 200, 200)), 0);
  assert.equal(outside(rect(10, 150, 100, 100), rect(0, 0, 200, 200)), 50);
  assert.deepEqual(overlap(rect(0, 0, 100, 100), rect(50, 50, 100, 100)), { width: 50, height: 50 });
  assert.equal(overlap(rect(0, 0, 100, 100), rect(100, 0, 100, 100)), null);
});

test('evaluateMeasurements catches overflow, overlap, clipping, images and handle', () => {
  const m = base();
  m.card.scrollHeight = 1410;
  m.texts.push(text(1, 'p.bullet', rect(90, 1200, 800, 200)));
  m.texts.push(text(2, 'span.handle', rect(90, 1240, 200, 40)));
  m.texts.push(text(3, 'p.boxed', rect(90, 300, 800, 120), { clips: [{ label: 'div.box', rect: rect(90, 300, 800, 80) }], clipsSelf: true }));
  m.images.push({ index: 4, label: 'img', src: '/x.png', complete: true, naturalWidth: 0, naturalHeight: 0, rect: rect(0, 0, 10, 10), clips: [], ancestors: [0] });
  m.imageAreas.push({ index: 5, label: 'div.image-area', rect: rect(83, 590, 914, 519), ancestors: [0], hasImage: false });
  m.handles.push({ label: 'span.handle', text: '@other' });
  const problems = evaluateMeasurements(m, { expectedHandle: '@me' });
  const joined = problems.join('\n');
  assert.match(joined, /內容比卡片高 60px/);
  assert.match(joined, /文字超出卡片 50px/);
  assert.match(joined, /文字互相重疊/);
  assert.match(joined, /被 div\.box 裁掉/);
  assert.match(joined, /被截斷/);
  assert.match(joined, /圖片沒載入/);
  assert.match(joined, /還沒放圖/);
  assert.match(joined, /和設定的 @me 不同/);
});

test('evaluateMeasurements ignores nested text, opt-out overlap and checks size', () => {
  const m = base();
  m.texts.push(text(1, 'p', rect(90, 100, 800, 100)));
  m.texts.push(text(2, 'strong', rect(100, 110, 50, 40), { ancestors: [1, 0] }));
  m.texts.push(text(3, 'span.deco', rect(120, 120, 80, 40), { allowOverlap: true }));
  assert.deepEqual(evaluateMeasurements(m), []);
  assert.match(evaluateMeasurements(m, { size: '1:1' }).join(), /1:1 應為 1080×1080/);
  assert.deepEqual(evaluateMeasurements({ hasCard: false }), ['找不到 class="card" 的卡片元素']);
});

test('evaluateFontUsage blocks fallback to unnamed system fonts and reports substitutions', () => {
  const result = evaluateFontUsage([
    { label: 'h1.title', fontFamily: 'Inter, "Noto Sans TC", sans-serif', fontWeight: '900',
      platformFonts: [{ familyName: 'Inter Black', isCustomFont: true, glyphCount: 2 }, { familyName: 'Noto Sans TC', isCustomFont: true, glyphCount: 8 }] },
    { label: 'p.body', fontFamily: '"NoSuchFont", sans-serif', fontWeight: '400',
      platformFonts: [{ familyName: 'PingFang TC', isCustomFont: false, glyphCount: 10 }] },
    { label: 'span.emoji', fontFamily: 'Inter, sans-serif', fontWeight: '400',
      platformFonts: [{ familyName: 'Apple Color Emoji', isCustomFont: false, glyphCount: 1 }] },
    { label: 'span.hand', fontFamily: '"Bradley Hand", cursive', fontWeight: '400',
      platformFonts: [{ familyName: 'Bradley Hand', isCustomFont: false, glyphCount: 5 }] },
  ]);
  assert.equal(result.problems.length, 1);
  assert.match(result.problems[0], /p\.body 有 10 個字退回系統字型 PingFang TC/);
  assert.deepEqual(result.substitutions, []);   // 900 is bundled now (NotoSansTC-Black)
  assert.ok(result.missing.includes('NoSuchFont'));
  // a weight that is not bundled is still reported: 300 falls to the nearest heavier one, 400
  const light = evaluateFontUsage([
    { label: 'p.light', fontFamily: '"Noto Sans TC", sans-serif', fontWeight: '300',
      platformFonts: [{ familyName: 'Noto Sans TC', isCustomFont: true, glyphCount: 4 }] },
  ]);
  assert.deepEqual(light.substitutions, ['Noto Sans TC 300→400']);
  assert.deepEqual(parseFontStack('"Noto Sans TC", Inter, sans-serif'), ['Noto Sans TC', 'Inter', 'sans-serif']);
});

test('nearestWeight follows CSS font matching', () => {
  assert.equal(nearestWeight(500, [400, 700]), 400);
  assert.equal(nearestWeight(900, [400, 700]), 700);
  assert.equal(nearestWeight(600, [400, 700]), 700);
  assert.equal(nearestWeight(300, [400, 700]), 400);
  assert.equal(nearestWeight(450, [400, 500, 700]), 500);
  assert.equal(nearestWeight(700, [400, 700]), 700);
});

test('findHandle walks up to the social-cards folder', () => {
  const root = mkdtempSync(join(tmpdir(), 'sc-handle-'));
  try {
    const out = join(root, 'social-cards', '2026-11-28-topic');
    mkdirSync(out, { recursive: true });
    assert.equal(findHandle(out), null);
    writeFileSync(join(root, 'social-cards', '.handle'), 'my_handle\n');
    assert.equal(findHandle(out).handle, '@my_handle');
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

test('bundled fonts and licenses are present; CSS points at local files', () => {
  assert.deepEqual(missingFontFiles(), []);
  assert.ok(existsSync(join(FONT_DIR, 'OFL-Inter.txt')));
  assert.ok(existsSync(join(FONT_DIR, 'OFL-NotoSansTC.txt')));
  const css = buildFontCss();
  assert.equal((css.match(/@font-face/g) || []).length, BUNDLED_FACES.length);
  assert.ok(css.includes('file://') && !css.includes('googleapis'));
});

test('templates carry no real account, no CDN fonts and do not crop images', () => {
  const assets = join(SKILL, 'assets');
  for (const theme of readdirSync(assets).filter((d) => d !== 'fonts')) {
    for (const file of readdirSync(join(assets, theme)).filter((f) => f.endsWith('.html'))) {
      const html = readFileSync(join(assets, theme, file), 'utf8');
      const handles = [...html.matchAll(/class="handle[^"]*">([^<]+)</g)].map((m) => m[1]);
      handles.forEach((h) => assert.equal(h, '@yourhandle', `${theme}/${file} 的帳號應是中性佔位`));
      assert.ok(!/fonts\.googleapis/.test(html), `${theme}/${file} 不該連 Google Fonts`);
      assert.ok(!/object-fit:\s*cover/.test(html), `${theme}/${file} 不該用 cover 裁圖`);
    }
  }
});

test('references keep only the licence attribution, no course promotion', () => {
  // 允許清單：只留授權要求的素材來源連結與授權條款連結；不允許任何社群帳號。
  const allowedUrls = new Set(['https://cc.lifehacker.tw', 'https://creativecommons.org/licenses/by-nc-sa/4.0/']);
  const refs = join(SKILL, 'references');
  for (const file of readdirSync(refs)) {
    const textContent = readFileSync(join(refs, file), 'utf8');
    for (const url of textContent.match(/https?:\/\/[^\s`）)」>]+/g) || []) {
      assert.ok(allowedUrls.has(url), `${file} 有不在允許清單的網址 ${url}`);
    }
    const handles = (textContent.match(/(?<![\w.])@[A-Za-z0-9_.]{3,}/g) || []).filter((h) => h !== '@yourhandle');
    assert.deepEqual(handles, [], `${file} 不該有社群帳號`);
    if (file === 'source-adaptation.md') {
      assert.match(textContent, /Raymond Hou/);
      assert.match(textContent, /CC BY-NC-SA 4\.0/);
    }
  }
});

test('runtime lives outside the skill folder and browser choice never downloads', () => {
  assert.equal(runtimeDir({ SOCIAL_CARDS_RUNTIME: '/x/rt' }), '/x/rt');
  assert.equal(runtimeDir({ AGENT_DATA_HOME: '/data' }), join('/data', 'social-cards'));
  const chromium = { executablePath: () => '/cache/chromium' };
  const none = () => false;
  assert.match(chooseBrowser(chromium, { browserPath: '/nope', exists: none }).error, /不存在/);
  assert.equal(chooseBrowser(chromium, { env: {}, exists: (p) => p === '/cache/chromium' }).path, '/cache/chromium');
  const chrome = systemBrowserCandidates('darwin', {})[0].path;
  assert.equal(chooseBrowser(chromium, { env: {}, platform: 'darwin', exists: (p) => p === chrome }).path, chrome);
  assert.match(chooseBrowser(chromium, { env: {}, platform: 'linux', exists: none }).error, /不自動下載/);
});

test('setup-runtime 不認得的參數與 --help 不會安裝任何東西', async () => {
  const { spawnSync } = await import('node:child_process');
  const script = join(SKILL, 'scripts', 'setup-runtime.mjs');
  const empty = mkdtempSync(join(tmpdir(), 'sc-rt-'));
  const env = { ...process.env, SOCIAL_CARDS_RUNTIME: join(empty, 'rt') };
  const bad = spawnSync('node', [script, '--bogus'], { env, encoding: 'utf8' });
  assert.equal(bad.status, 2);
  const help = spawnSync('node', [script, '--help'], { env, encoding: 'utf8' });
  assert.equal(help.status, 0);
  const mixed = spawnSync('node', [script, '--help', '--bogus'], { env, encoding: 'utf8' });
  assert.equal(mixed.status, 2);
  assert.match(mixed.stderr, /不認得的參數："--bogus"/);
  const mixedDry = spawnSync('node', [script, '--help', '--dry-run'], { env, encoding: 'utf8' });
  assert.equal(mixedDry.status, 2);
  const emptyArg = spawnSync('node', [script, ''], { env, encoding: 'utf8' });
  assert.equal(emptyArg.status, 2);
  assert.match(help.stdout, /無參數＝真的安裝／更新/);
  assert.match(emptyArg.stderr, /不認得的參數：""（只接受 --dry-run、--help）；沒有做任何事。/);
  assert.equal(existsSync(join(empty, 'rt')), false);
  rmSync(empty, { recursive: true, force: true });
});

test('其他腳本當作程式直接執行（--help）不會有副作用', async () => {
  const { spawnSync } = await import('node:child_process');
  const empty = mkdtempSync(join(tmpdir(), 'sc-help-'));
  const env = { ...process.env, SOCIAL_CARDS_RUNTIME: join(empty, 'rt'), AGENT_DATA_HOME: join(empty, 'data') };
  for (const name of ['screenshot.mjs', 'card_checks.mjs', 'fonts.mjs', 'runtime.mjs']) {
    const r = spawnSync('node', [join(SKILL, 'scripts', name), '--help'], { env, cwd: empty, encoding: 'utf8' });
    assert.equal(r.status, 0, `${name} --help 結束碼`);
  }
  assert.deepEqual(readdirSync(empty), [], '--help 不能建立任何檔案或資料夾');
  rmSync(empty, { recursive: true, force: true });
});

test('字太小與找不到帳號元素會被擋，主標題太長只提醒', () => {
  const m = base();
  m.texts.push(text(1, 'h1.title', rect(90, 100, 800, 100), { fontSize: 6 }));
  m.texts.push(text(2, 'p.ok', rect(90, 400, 800, 100), { fontSize: 33 }));
  m.titles = [{ label: 'h1.title', lines: 1, longestLine: 60, textLength: 60 }];
  const joined = evaluateMeasurements(m).join('\n');
  assert.match(joined, /字太小（有效字級 6px，下限 24px）：h1\.title/);
  assert.doesNotMatch(joined, /p\.ok/);
  assert.match(evaluateWarnings(m).join(), /主標題有 60 個字/);
  const scaled = base();
  scaled.texts.push(text(1, 'h1.title', rect(90, 100, 300, 30), { fontSize: 88 * 0.2, scale: 0.2 }));
  scaled.texts.push(text(2, 'p.zero', rect(90, 400, 0, 0), { fontSize: 0, scale: 1 }));
  const sj = evaluateMeasurements(scaled).join('\n');
  assert.match(sj, /字太小（有效字級 17\.6px，含縮放 ×0\.2（transform、scale、zoom、SVG viewBox 都算）/);
  assert.match(sj, /字太小（有效字級 0px.*p\.zero/);
  assert.deepEqual(evaluateWarnings({ hasCard: false }), []);
  m.titles = [{ label: 'h1.title', lines: 1, longestLine: 12, textLength: 12 }];
  assert.deepEqual(evaluateWarnings(m), []);
  m.titles = [{ label: 'h1.title', lines: 3, longestLine: 9, textLength: 24 }];
  assert.deepEqual(evaluateWarnings(m), [], '已用 <br> 拆成短行的標題不再提醒');
  m.titles = [{ label: 'h1.title', lines: 2, longestLine: 23, textLength: 27 }];
  assert.match(evaluateWarnings(m).join(), /主標題最長一行有 23 個字/);
  m.titles = [{ label: 'h1.title', lines: 5, longestLine: 10, textLength: 50 }];
  assert.match(evaluateWarnings(m).join(), /主標題拆成 5 行仍共有 50 個字/);
  assert.match(evaluateMeasurements(m, { expectedHandle: '@me' }).join('\n'), /找不到帳號元素/);
  m.handles.push({ label: 'span.handle', text: '@me' });
  assert.doesNotMatch(evaluateMeasurements(m, { expectedHandle: '@me' }).join('\n'), /找不到帳號元素/);
});

test('偽元素的字也看字級；data-decorative 放寬到 16px 但限 8 個字', () => {
  const m = base();
  m.pseudoTexts = [{ label: 'p.subtitle::after', text: '超小的偽元素字', fontSize: 8, scale: 1 }];
  assert.match(evaluateMeasurements(m).join('\n'), /字太小（有效字級 8px，下限 24px）：p\.subtitle::after/);
  const deco = base();
  deco.texts.push(text(1, 'span.page', rect(900, 1250, 80, 24), { fontSize: 20, decorative: true }));
  deco.decoratives = [{ label: 'span.page', textLength: 5 }];
  assert.deepEqual(evaluateMeasurements(deco), []);
  deco.texts[0].fontSize = 12;
  assert.match(evaluateMeasurements(deco).join(), /字太小（有效字級 12px，data-decorative 小裝飾字下限 16px）/);
  deco.texts[0].fontSize = 20;
  deco.decoratives[0].textLength = 11;
  assert.match(evaluateMeasurements(deco).join(), /span\.page 標了 data-decorative 但有 11 個字（含 ::before／::after，上限 8 字/);
  const split = base();
  split.decoratives = [6, 5, 6, 6].map((n, i) => ({ label: `span#${i}`, textLength: n, outermost: true }));
  assert.match(evaluateMeasurements(split).join(), /整張卡的 data-decorative 小字合計 23 個字（上限 16 字/);
  split.decoratives = [{ label: 'p.outer', textLength: 8, outermost: true }, { label: 'span.inner', textLength: 8, outermost: false },
    { label: 'span.mark', textLength: 8, outermost: true }];
  assert.deepEqual(evaluateMeasurements(split), [], '巢狀的 data-decorative 不重複計入合計');
  const plain = base();
  plain.texts.push(text(1, 'span.page', rect(900, 1250, 80, 24), { fontSize: 20 }));
  assert.match(evaluateMeasurements(plain).join(), /字太小（有效字級 20px，下限 24px）/);
});

test('字型的中英文名稱對得起來就不算退回；認不得的名稱照擋並提醒', async () => {
  const hand = { label: 'span.quote', fontFamily: '"Hand Font TC"', fontWeight: '500', fontStyle: 'normal', platformFonts: [{ familyName: '手寫體 TC Medium', isCustomFont: false, glyphCount: 6 }] };
  const gone = { label: 'p.gone', fontFamily: '"Gone Font"', fontWeight: '400', fontStyle: 'normal', platformFonts: [{ familyName: 'PingFang TC', isCustomFont: false, glyphCount: 3 }] };
  const plain = { label: 'p', fontFamily: 'Georgia', fontWeight: '400', fontStyle: 'normal', platformFonts: [{ familyName: 'Georgia', isCustomFont: false, glyphCount: 3 }] };
  const requests = unmatchedFamilies([hand, gone, plain]);
  assert.deepEqual(requests.map((r) => r.name), ['Hand Font TC', 'Gone Font'], '名稱本來就對得上的不用問');
  // 假的瀏覽器：不存在的名稱畫成退路字型，有裝的畫成系統登記的中文名。
  let probes = [];
  const page = { evaluate: async (fn, list) => { if (list) probes = list.flatMap((p) => ['Courier', 'Times'].map((fallback) => ({ ...p, fallback }))); } };
  const client = { send: async (method, { nodeId } = {}) => {
    if (method === 'DOM.getDocument') return { root: { nodeId: 0 } };
    if (method === 'DOM.querySelectorAll') return { nodeIds: probes.map((_, i) => i + 1) };
    const p = probes[nodeId - 1];
    return { fonts: [{ familyName: p.name === 'Hand Font TC' ? '手寫體 TC Medium' : p.fallback }] };
  } };
  const aliases = await resolveFamilies(page, client, requests);
  assert.deepEqual([...aliases], [[aliasKey('Hand Font TC', hand), '手寫體 TC Medium']]);
  const result = evaluateFontUsage([hand, gone, plain], aliases);
  assert.equal(result.problems.length, 1);
  assert.match(result.problems[0], /p\.gone 有 3 個字退回系統字型 PingFang TC/);
  assert.deepEqual(result.missing, ['Gone Font']);
  assert.equal(result.warnings.length, 1);
  assert.match(result.warnings[0], /認不得字型名稱「Gone Font」/);
  assert.deepEqual([...(await resolveFamilies(page, client, []))], []);
  // 有裝的字型缺某個字、退到別的字型時，仍然要擋
  const partly = { ...hand, platformFonts: [...hand.platformFonts, { familyName: 'Zapf Dingbats', isCustomFont: false, glyphCount: 1 }] };
  assert.match(evaluateFontUsage([partly], aliases).problems.join(), /1 個字退回系統字型 Zapf Dingbats/);
});

test('字型逐段文字查：子元素的字不算到外層，空元素的 ::before 也查', async () => {
  const element = (label, extra = {}) => ({ label, hasText: true, fontFamily: 'Inter', fontWeight: '400', fontStyle: 'normal', lineFamilies: [], pseudoFonts: [], ...extra });
  const elements = [element('div.card'), element('p.subtitle'), element('span.hand', { fontFamily: 'Hand' }), element('span.ico', { hasText: false, pseudoFonts: [{ which: '::before', fontFamily: 'Inter', fontWeight: '700' }] })];
  const text = (nodeId, nodeValue) => ({ nodeId, nodeType: 3, nodeValue });
  const root = { nodeId: 1, nodeType: 1, children: [{ nodeId: 2, nodeType: 1, children: [
    { nodeId: 3, nodeType: 1, children: [text(10, '內文'), { nodeId: 4, nodeType: 1, children: [text(11, 'focus')] }, text(12, '  ')] },
    { nodeId: 5, nodeType: 1, children: [], pseudoElements: [{ nodeId: 13, pseudoType: 'before' }, { nodeId: 14, pseudoType: 'after' }] },
  ] }] };
  const asked = [];
  const client = { send: async (method, { nodeId } = {}) => {
    if (method === 'DOM.getDocument') return { root };
    if (method === 'DOM.querySelectorAll') return { nodeIds: [2, 3, 4, 5] };
    asked.push(nodeId);
    return { fonts: [{ familyName: nodeId === 11 ? 'Hand' : 'Inter', isCustomFont: false, glyphCount: 2 }] };
  } };
  const entries = await collectFontUsage(client, elements);
  assert.deepEqual(asked, [10, 11, 13], '只問文字節點和有內容的偽元素，不問整個元素');
  assert.deepEqual(entries.map((e) => [e.label, e.fontFamily, e.fontWeight]), [['p.subtitle', 'Inter', '400'], ['span.hand', 'Hand', '400'], ['span.ico::before', 'Inter', '700']]);
  assert.deepEqual(evaluateFontUsage(entries).problems, []);
});

test('截斷的圖、沒載入的背景圖、缺字、私用區字元、一檔多卡都會擋', () => {
  const rect = { left: 0, top: 0, right: 1080, bottom: 1350, width: 1080, height: 1350 };
  const base = { hasCard: true, cardCount: 1, card: { ...rect, scrollWidth: 1080, scrollHeight: 1350, clientWidth: 1080, clientHeight: 1350 }, texts: [], images: [], imageAreas: [], handles: [], backgrounds: [], glyphIssues: [] };
  const img = { index: 1, label: 'img', src: '/a.png', complete: true, naturalWidth: 100, naturalHeight: 100, boxWidth: 100, boxHeight: 100, fit: 'contain', rect: { ...rect, right: 100, bottom: 100 }, clips: [], ancestors: [] };
  const problems = (extra) => evaluateMeasurements({ ...base, ...extra }).join('\n');
  assert.equal(problems({}), '');
  assert.equal(problems({ images: [{ ...img, file: { issue: null, note: null } }], backgrounds: [{ label: 'div.bg', url: 'file:///b.png', loaded: true, file: { issue: null, note: null } }] }), '');
  assert.match(problems({ images: [{ ...img, file: { issue: 'PNG 沒有結尾（IEND）' } }] }), /圖片檔不完整，只會顯示前半段：\/a\.png/);
  assert.match(problems({ backgrounds: [{ label: 'div.bg', url: 'file:///b.png', loaded: false }] }), /背景圖沒載入：div\.bg/);
  assert.match(problems({ backgrounds: [{ label: 'div.bg', url: 'file:///b.png', loaded: true, file: { issue: 'JPEG 沒有結尾（EOI）' } }] }), /背景圖檔不完整/);
  assert.match(problems({ cardCount: 2 }), /有 2 張 \.card.*一張卡存成一個 HTML 檔/);
  assert.match(problems({ glyphIssues: [{ label: 'p', privateUse: true, chars: ['\uF0B7'] }] }), /私用區字元 U\+F0B7/);
  assert.match(problems({ glyphIssues: [{ label: 'p', privateUse: false, chars: ['\u{323AF}'] }] }), /找不到.*U\+323AF/);
});

test('匯出固定不用 GPU 算圖，版型總覽列出全部 16 個範本', () => {
  assert.ok(RENDER_ARGS.includes('--disable-gpu'));
  assert.match(readFileSync(join(SKILL, 'scripts', 'screenshot.mjs'), 'utf8'), /chromium\.launch\(\{[^}]*args: RENDER_ARGS/);
  const overview = readFileSync(join(SKILL, 'preview-all.html'), 'utf8');
  for (const theme of ['orange-light', 'blue-dark', 'brand-light', 'brand-dark']) {
    for (const name of ['cover', 'content-text', 'content-image', 'cta']) assert.ok(overview.includes(`src="assets/${theme}/${name}.html"`), `${theme}/${name}`);
  }
});

test('<img> 與背景以外用到的檔：沒載入、截斷會擋，樣式表只提醒，遮罩另外說明', () => {
  const m = { images: [{ url: 'file:///a.png' }], backgrounds: [{ url: 'file:///b.png' }], maskUrls: ['file:///mask.png'] };
  const inspect = (url) => (url.includes('cut') ? { issue: 'PNG 的資料中途斷掉', note: null } : { issue: null, note: url.includes('tail') ? 'JPEG 少了結尾標記' : null });
  const check = (...files) => otherFileProblems(files, m, inspect);
  assert.deepEqual(check({ url: 'file:///a.png', type: 'image', failed: true }, { url: 'file:///b.png', type: 'image', failed: true }), { problems: [], warnings: [] }, '已經另外報過的不重複');
  assert.match(check({ url: 'file:///%E5%9C%96.png', type: 'image', failed: true }).problems.join(), /沒載入：\/圖\.png/);
  assert.match(check({ url: 'file:///cut.png', type: 'image', failed: false }).problems.join(), /不完整.*cut\.png/);
  assert.match(check({ url: 'file:///mask.png', type: 'image', failed: true }).problems.join(), /遮罩圖沒作用/);
  const icon = otherFileProblems([{ url: 'file:///favicon.ico', type: 'other', failed: true }], { ...m, iconUrls: ['file:///favicon.ico'] }, inspect);
  assert.deepEqual([icon.problems.length, icon.warnings.length], [0, 1], '分頁小圖示不影響畫面');
  const soft = check({ url: 'file:///x.css', type: 'stylesheet', failed: true }, { url: 'file:///tail.jpg', type: 'image', failed: false });
  assert.deepEqual([soft.problems.length, soft.warnings.length], [0, 2]);
  assert.match(evaluateWarnings({ hasCard: true, images: [{ src: '/tail.jpg', file: { issue: null, note: 'JPEG 少了結尾標記，但畫面資料是完整的' } }] }).join(), /tail\.jpg：JPEG 少了結尾標記/);
});

test('字型探針用完一定移除，中途出錯也一樣', async () => {
  const calls = [];
  const page = { evaluate: async (fn, list) => { calls.push(list ? 'add' : String(fn)); } };
  const requests = [{ name: 'Hand', fontWeight: '400', fontStyle: 'normal' }];
  await assert.rejects(resolveFamilies(page, { send: async () => { throw new Error('closed'); } }, requests));
  assert.equal(calls.length, 2);
  assert.match(calls[1], /sc-font-probe.*remove\(\)/);
});

// 以下四種都只提醒：evaluateWarnings 回一行字，evaluateMeasurements（會擋的那邊）不受影響。
const WHITE = { label: 'div.card', color: [255, 255, 255, 1], stops: [] };
const clear = (label, extra = {}) => ({ label, color: [0, 0, 0, 0], stops: [], ...extra });
const textWith = (points, extra = {}) => ({ hasCard: true, texts: [{ label: 'p.subtitle', text: '今天就能開始', points, ...extra }] });

test('小圖被放大超過 1.5 倍只提醒；夠大的圖、向量圖、量不到的不提醒', () => {
  const img = (nw, nh, extra = {}) => ({ src: '/tmp/a.png', url: 'file:///tmp/a.png', naturalWidth: nw, naturalHeight: nh, boxWidth: 914, boxHeight: 519, fit: 'contain', ...extra });
  assert.equal(Math.round(upscale(img(160, 90)) * 100) / 100, 5.71);
  assert.equal(upscale(img(160, 90, { fit: 'none' })), 1);
  assert.equal(upscale(img(160, 90, { fit: 'scale-down' })), 1);
  assert.ok(upscale(img(1600, 300, { fit: 'cover' })) > UPSCALE_LIMIT, 'cover 看放大比較多的那一邊');
  assert.equal(upscale(img(16, 9, { url: 'file:///tmp/a.svg' })), 0);
  assert.equal(upscale(img(16, 9, { url: 'data:image/svg+xml,%3Csvg' })), 0);
  assert.equal(upscale(img(0, 0)), 0);
  const warned = evaluateWarnings({ hasCard: true, images: [img(160, 90)] });
  assert.equal(warned.length, 1);
  assert.match(warned[0], /小圖被放大約 5\.7 倍.*原圖只有 160×90.*914×514/);
  for (const ok of [img(1600, 900), img(640, 360), img(610, 346), img(16, 9, { url: 'file:///tmp/a.svg' })]) {
    assert.deepEqual(evaluateWarnings({ hasCard: true, images: [ok] }), [], `${ok.naturalWidth}`);
  }
  assert.deepEqual(evaluateMeasurements({ hasCard: true, cardCount: 1, card: { width: 1080, height: 1350, left: 0, top: 0, right: 1080, bottom: 1350, scrollWidth: 1080, scrollHeight: 1350, clientWidth: 1080, clientHeight: 1350 },
    texts: [], imageAreas: [], handles: [], images: [{ ...img(160, 90), complete: true, rect: { left: 83, top: 590, right: 997, bottom: 1109, width: 914, height: 519 }, clips: [], ancestors: [] }] }), [], '不擋');
});

test('整個元素只寫一組佔位字只提醒；正常句子裡有這些字不提醒', () => {
  for (const text of ['標題', '副標題', '內文', '主標題', '標題？', 'Title', 'SUBTITLE', 'Body text']) {
    assert.ok(LONE_PLACEHOLDER.test(text.replace(/\s+/g, '')), text);
    assert.match(evaluateWarnings({ hasCard: true, texts: [{ label: 'h1.title', text }] }).join(), /h1\.title 只寫了「.*」，像是還沒換掉的佔位字/, text);
  }
  for (const text of ['標題怎麼下', '三步驟整理筆記', '內文寫短一點', '下標題', 'Title IX', '副標題副標題', '']) {
    assert.deepEqual(evaluateWarnings({ hasCard: true, texts: [{ label: 'h1.title', text }] }), [], text);
  }
});

test('字的上面有不透明色塊只提醒；半透明、圖片、加了 data-allow-overlap 的不提醒', () => {
  const point = (front) => ({ front, color: [64, 68, 77, 1], layers: [clear('p.subtitle'), WHITE] });
  const orange = { label: 'div.patch', color: [226, 127, 46, 1], stops: [] };
  const warned = evaluateWarnings(textWith([point([orange]), point([orange]), point([])]));
  assert.equal(warned.length, 1);
  assert.match(warned[0], /文字被不透明的色塊蓋住（3 個取樣點有 2 個，上面是 div\.patch）：p\.subtitle「今天就能開始」/);
  assert.match(evaluateWarnings(textWith([point([clear('div.patch', { stops: [[255, 255, 255, 1], [238, 238, 238, 1]] })])])).join(), /色塊蓋住/, '不透明的漸層也算');
  for (const front of [
    [{ ...orange, color: [226, 127, 46, 0.5] }],
    [clear('div.glow', { stops: [[255, 255, 255, 0.5], [0, 0, 0, 0]] })],
    [{ ...orange, allowOverlap: true }],
    [{ ...orange, picture: true }],
    [clear('div.wrap')],
  ]) assert.deepEqual(evaluateWarnings(textWith([point(front)])), [], JSON.stringify(front));
  assert.deepEqual(evaluateWarnings(textWith([point([orange])], { allowOverlap: true })), []);
  assert.deepEqual(evaluateWarnings(textWith(undefined)), [], '舊的量測資料沒有取樣點也不會壞');
});

test('字色和底色幾乎相同只提醒；看得見的淡字、有描邊陰影、底是圖片或判斷不了的不提醒', () => {
  assert.equal(Math.round(contrastRatio([0, 0, 0], [255, 255, 255])), 21);
  assert.equal(contrastRatio([10, 20, 30], [10, 20, 30]), 1);
  const on = (color, layers) => textWith([{ front: [], color, layers }]);
  const warned = evaluateWarnings(on([253, 253, 253, 1], [clear('p.subtitle'), WHITE]));
  assert.equal(warned.length, 1);
  assert.match(warned[0], /字色和底色幾乎相同（對比 1\.02:1，低於 1\.3:1 幾乎看不見）：p\.subtitle「今天就能開始」/);
  assert.match(evaluateWarnings(on([64, 68, 77, 0.04], [clear('p.subtitle'), WHITE])).join(), /幾乎相同/, '幾乎透明的字');
  assert.match(evaluateWarnings(on([34, 170, 102, 1], [{ label: 'p.subtitle', color: [34, 187, 102, 1], stops: [] }, WHITE])).join(), /幾乎相同/, '看最靠近字的那一層底');
  assert.match(evaluateWarnings(on([1, 16, 26, 1], [clear('h1'), { label: 'div.card', color: [1, 16, 26, 1], stops: [] }])).join(), /幾乎相同/);
  // 範本裡最淡的字：淺色版帳號 rgba(0,0,0,.25) 在白底、深色版帳號 rgba(255,255,255,.3) 在 #01101A、橘色標題在白底
  for (const [color, base] of [[[0, 0, 0, 0.25], [255, 255, 255, 1]], [[255, 255, 255, 0.3], [1, 16, 26, 1]], [[226, 127, 46, 1], [255, 255, 255, 1]], [[154, 160, 166, 1], [255, 255, 255, 1]]]) {
    const point = { front: [], color, layers: [clear('span.handle'), { label: 'div.card', color: base, stops: [] }] };
    assert.ok(lowestContrast(point) > NEAR_SAME_CONTRAST, JSON.stringify(color));
    assert.deepEqual(evaluateWarnings(textWith([point])), []);
  }
  // 深色範本：底是 #01101A 加綠色漸層。白字看得見；和底同色的字，只要漸層有一種顏色襯得出來就不提醒
  const dark = { label: 'div.card', color: [1, 16, 26, 1], stops: [[10, 42, 53, 1], [74, 184, 151, 1], [74, 184, 151, 0.5], [0, 0, 0, 0]] };
  assert.equal(backdropColours([clear('h1'), dark]).length, 4);
  assert.deepEqual(evaluateWarnings(on([255, 255, 255, 1], [clear('h1'), dark])), []);
  assert.deepEqual(evaluateWarnings(on([1, 16, 26, 1], [clear('h1'), dark])), []);
  // 半透明的層疊回實色底再比
  assert.deepEqual(backdropColours([{ label: 'span', color: [0, 0, 0, 0.5], stops: [] }, WHITE]), [[127.5, 127.5, 127.5]]);
  // 判斷不了：底是圖片、顏色寫法認不得、沒有實色底、字色讀不到
  for (const layers of [[clear('p'), { ...WHITE, picture: true }], [clear('p', { unknown: true }), WHITE], [clear('p')], []]) {
    assert.equal(backdropColours(layers), null);
    assert.deepEqual(evaluateWarnings(on([255, 255, 255, 1], layers)), []);
  }
  assert.deepEqual(evaluateWarnings(on(null, [WHITE])), []);
  assert.deepEqual(evaluateWarnings(textWith([{ front: [], color: [253, 253, 253, 1], layers: [WHITE] }], { outlined: true })), [], '有陰影、描邊或漸層字');
  // 被色塊蓋住的點只報蓋住，不再報同色
  const both = evaluateWarnings(textWith([{ front: [{ label: 'div.patch', color: [255, 255, 255, 1], stops: [] }], color: [253, 253, 253, 1], layers: [WHITE] }]));
  assert.equal(both.length, 1);
  assert.match(both[0], /色塊蓋住/);
});

test('中文字緊貼英文字母或數字會擋匯出：中英、英中、中數、數中都列出來', () => {
  for (const words of ['打開Claude', 'Claude很好', '第3', '3章']) assert.equal(spacingGapsInText(words).length, 1, words);
  assert.deepEqual(spacingGapsInText('用AI做圖卡'), ['用AI做圖卡'], '擠在一起的兩個交界算一處');
  assert.equal(spacingGapsInText('打開Claude Code的設定').length, 2);
  const { problems, warnings } = scanSource('<div class="card"><h1>用AI做圖卡</h1><p>共3步驟</p></div>');
  assert.deepEqual(warnings, []);
  const lines = problems.filter((w) => w.includes('沒有半形空白'));
  assert.equal(lines.length, 1, '沒補就擋（2027-01-02 起）');
  assert.match(lines[0], /2 處/);
  assert.match(lines[0], /第 1 行「用AI做圖卡」/);
  assert.match(spacingProblem(Array.from({ length: 33 }, (_, n) => `甲${n}`)), /…還有 3 處/);
  assert.ok(!spacingListed(['甲A']).includes('還有'));
});

test('有空白的字、程式碼、網址、檔名、帳號、數學式、引文與屬性值不算', () => {
  for (const words of ['打開 Claude Code 的設定', '第 3 章', '3D 列印、A4 紙、4K 螢幕、H3 模型、MP4 檔、1080p 畫質',
    '「AI」很強（GPT）好，Claude。', '到https://example.com/a看', '寄到me@example.com即可', '改report.html再跑',
    '放在assets/fonts/裡', '用`npm install`安裝', '算$x^2+1$的值', '標籤#AI工具 帳號@someone', '色碼#E27F2E很亮',
    '填{{name}}這格', '純中文，沒有英數。', 'plain English 123']) {
    assert.deepEqual(spacingGapsInText(words), [], words);
  }
  const page = '<html><head><title>報告</title><style>.a{color:red}/*中文abc*/</style></head><body>\n'
    + '<h1>用<b>AI</b>做圖卡</h1>\n'
    + '<p>執行<code>npm</code>安裝，見<a href="中文abc.html" title="圖1說明">說明</a>。</p>\n'
    + '<p class="katex">設x為3則</p><div data-verbatim>原文abc照抄</div>\n'
    + '<blockquote>他說AI很好</blockquote><pre>中文abc</pre>\n'
    + '<p>第 3 章<br>共5頁</p><script>var a="中文abc"</script><!-- 註解abc -->\n'
    + '<div><b>0.9s</b><span>載入時間</span></div>\n</body></html>';
  assert.deepEqual(spacingGapsInHtml(page), [{ line: 2, text: '用AI做圖卡' }, { line: 6, text: '共5頁' }]);
});

test('16 個範本與版型總覽本身沒有中英緊貼的字', () => {
  const files = ['orange-light', 'blue-dark', 'brand-light', 'brand-dark']
    .flatMap((theme) => readdirSync(join(SKILL, 'assets', theme)).filter((f) => f.endsWith('.html')).map((f) => join(SKILL, 'assets', theme, f)));
  assert.equal(files.length, 16);
  for (const file of [...files, join(SKILL, 'preview-all.html')]) assert.deepEqual(spacingGapsInHtml(readFileSync(file, 'utf8')), [], file);
});

// 第三輪複驗（2027-01-02）A1、A3
test('fix7: a Chinese name with a number is still a file name', async () => {
  const { spacingHtmlFix } = await import('../scripts/card_checks.mjs');
  assert.equal(spacingHtmlFix('<p>看 圖3.png 與 附件2.pdf請查收</p>').html, '<p>看 圖3.png 與 附件2.pdf請查收</p>');
  assert.equal(spacingHtmlFix('<p>1.AI工具</p>').html, '<p>1.AI 工具</p>');
});

test('fix7: elements marked as not checked are listed, and a mark on body is a problem', async () => {
  const { scanSource } = await import('../scripts/card_checks.mjs');
  const body = '<p>我們用 AI 做圖，共 3 堂課。</p>'.repeat(12);
  const one = scanSource(`<body>\n<p data-spacing-ignore="x">共3堂</p>\n${body}</body>`);
  assert.equal(one.problems.filter((p) => p.includes('半形空白') || p.includes('標記放太大')).length, 0);
  assert.ok(one.warnings.some((w) => w.includes('有 1 個元素') && w.includes('第 2 行 <p data-spacing-ignore>')));
  const whole = scanSource(`<body data-verbatim>${body.replaceAll(' ', '')}</body>`);
  assert.ok(whole.problems.some((p) => p.includes('不檢查中英空白的標記放太大') && p.includes('<body data-verbatim>')));
  assert.ok(!scanSource(`<body>${body}</body>`).warnings.some((w) => w.includes('標了不檢查')));
});

test('fix7: a placeholder reason is not an allowance', async () => {
  const { spacingAllowances } = await import('../scripts/card_checks.mjs');
  for (const reason of ['x', 'TODO', 'ok', '同上', '待補', 'n/a', 'asdf', '品名']) {
    const { fine, wrong } = spacingAllowances([['iPhone15發表會', reason]]);
    assert.deepEqual([fine, wrong.length], [[], 1], reason);
  }
  assert.deepEqual(spacingAllowances([['iPhone15發表會', '活動的正式名稱']]).fine, ['iPhone15發表會']);
});
AGENT_LAZYPACK_SOCIAL_CARDS_TESTS_CARD_CHECKS_TEST_MJS_B84A825384

# social-cards/tests/image_files.test.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/tests/image_files.test.mjs")"
cat > "{{SYNC_ROOT}}/skills/social-cards/tests/image_files.test.mjs" <<'AGENT_LAZYPACK_SOCIAL_CARDS_TESTS_IMAGE_FILES_TEST_MJS_AD9D528382'
// 圖片檔截斷的判斷：只看檔案結構，不開瀏覽器。
import assert from 'node:assert/strict';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { pathToFileURL } from 'node:url';
import { deflateSync } from 'node:zlib';
import { inspectImage, inspectUrl } from '../scripts/image_files.mjs';

const imageDataIssue = (data) => inspectImage(data).issue;
const imageUrlIssue = (url) => inspectUrl(url).issue;

const u32 = (n) => { const b = Buffer.alloc(4); b.writeUInt32BE(n); return b; };
const chunk = (type, data) => Buffer.concat([u32(data.length), Buffer.from(type), data, u32(0)]);
const png = Buffer.concat([Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]), chunk('IHDR', Buffer.alloc(13)),
  chunk('tEXt', Buffer.from('IEND is only a word here')), chunk('IDAT', deflateSync(Buffer.alloc(400))), chunk('IEND', Buffer.alloc(0))]);
const seg = (marker, data) => Buffer.concat([Buffer.from([0xff, marker, (data.length + 2) >> 8, (data.length + 2) & 255]), data]);
// APP1 裡放一張完整的小縮圖（含 EOI）：截斷的大圖不能因為縮圖有 EOI 就過關。
const thumb = Buffer.from([0xff, 0xd8, 0xff, 0xda, 0, 2, 1, 2, 0xff, 0xd9]);
const jpeg = Buffer.concat([Buffer.from([0xff, 0xd8]), seg(0xe1, thumb), seg(0xda, Buffer.from([1])), Buffer.from([1, 2, 0xff, 0x00, 3, 0xff, 0xd0, 4, 5]),
  seg(0xc4, Buffer.from([9])), seg(0xda, Buffer.from([1])), Buffer.from([7, 8, 0xff, 0xff, 0xd9])]);
const gif = Buffer.concat([Buffer.from('GIF89a'), Buffer.from([1, 0, 1, 0, 0x80, 0, 0, 0, 0, 0, 255, 255, 255]), Buffer.from([0x21, 0xf9, 4, 0, 0, 0, 0, 0]),
  Buffer.from([0x2c, 0, 0, 0, 0, 1, 0, 1, 0, 0, 2, 2, 0x44, 1, 0, 0x3b])]);
const webp = Buffer.concat([Buffer.from('RIFF'), Buffer.from([16, 0, 0, 0]), Buffer.from('WEBPVP8 '), Buffer.from([4, 0, 0, 0, 1, 2, 3, 4])]);

test('whole files pass, also with bytes after the end', () => {
  for (const [name, data] of Object.entries({ png, jpeg, gif, webp })) {
    assert.equal(imageDataIssue(data), null, name);
    assert.equal(imageDataIssue(Buffer.concat([data, Buffer.from('trailing notes')])), null, `${name} + trailer`);
  }
  assert.equal(imageDataIssue(gif.subarray(0, gif.length - 1)), null, 'GIF 只少最後的結尾標記，畫面完整');
});

test('files cut in the middle are reported', () => {
  for (const [name, data, from] of [['png', png, 40], ['jpeg', jpeg, 4], ['gif', gif, 14], ['webp', webp, 13]]) {
    const last = name === 'gif' ? data.length - 2 : data.length - 1;
    for (let cut = from; cut <= last; cut += 1) assert.ok(imageDataIssue(data.subarray(0, cut)), `${name} cut at ${cut}/${data.length}`);
  }
});

test('other formats are left alone, urls are read as file: or data:', () => {
  for (const data of [Buffer.from('<svg></svg>'), Buffer.from('BM....'), Buffer.alloc(0), Buffer.from('x')]) assert.equal(imageDataIssue(data), null);
  const dir = mkdtempSync(join(tmpdir(), 'sc-img-'));
  try {
    const whole = join(dir, '截圖 一#1.png');
    const cut = join(dir, '截圖 二.png');
    writeFileSync(whole, png);
    writeFileSync(cut, png.subarray(0, 60));
    assert.equal(imageUrlIssue(pathToFileURL(whole).href), null);
    assert.match(imageUrlIssue(pathToFileURL(cut).href), /PNG/);
    assert.match(imageUrlIssue(`${pathToFileURL(cut).href}?v=2`), /PNG/);
    assert.match(imageUrlIssue(`data:image/png;base64,${png.subarray(0, 60).toString('base64')}`), /PNG/);
    assert.equal(imageUrlIssue(pathToFileURL(join(dir, 'none.png')).href), null);
    assert.equal(imageUrlIssue('https://example.com/a.png'), null);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

// 真的 JPEG（40×24 的雜訊圖，Pillow 產生）：一般、有重新開始標記、漸進式、灰階。
const JPEGS = Object.fromEntries(Object.entries({
  baseline: '/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDABsSFBcUERsXFhceHBsgKEIrKCUlKFE6PTBCYFVlZF9VXVtqeJmBanGQc1tdhbWGkJ6jq62rZ4C8ybqmx5moq6T/2wBDARweHigjKE4rK06kbl1upKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKT/wAARCAAYACgDASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMzUvAVYnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPExcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwBQyTDcY97EnYE+c7e5bufTPbimsXckwt5JdAEkGXDHtk9BwDxyeO9KkcMkKFiIonI4yxJwMnI+pPQ9x+DYtrq8c/yRoQXbBbHBIOOeOCMcHk+mKAFkQAFonQuJNwJcgcqBnrjAI9ecCljOSoj3FJBtBD4yD9eQQMevJ7Y5cwWVAhdXSViT1Pl9Qc+o+mP60y42S7UjRCCSOQcbsdBnOP4skHt160APtgJJvNKtkhS7tjBI9+3Xgj0PPFFIzuIQkW9XIACiP7oGQcDsOTzj8aKAIz5ZfacDcwwZU+7zkrnHOR3J59Oc1NIDEAwTe0pCDYMjOMf1/l9aKKAGQoBFIjjH3RgH5VxnHOPXOAfy9FDLNlhAjoseTiEFc9h6k8jj2/GiigBGxtjDKzEICjFgD9M85HQY56CiiigD/9k=',
  restarts: '/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDABsSFBcUERsXFhceHBsgKEIrKCUlKFE6PTBCYFVlZF9VXVtqeJmBanGQc1tdhbWGkJ6jq62rZ4C8ybqmx5moq6T/2wBDARweHigjKE4rK06kbl1upKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKT/wAARCAAYACgDASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMzUvAVYnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPExcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/90ABAAB/9oADAMBAAIRAxEAPwBQyTDcY97EnYE+c7e5bufTPbimsXckwt5JdAEkGXDHtk9BwDxyeO9KkcMkKFiIonI4yxJwMnI+pPQ9x+DYtrq8c/yRoQXbBbHBIOOeOCMcHk+mKAP/0EkQAFonQuJNwJcgcqBnrjAI9ecCljOSoj3FJBtBD4yD9eQQMevJ7Y5cwWVAhdXSViT1Pl9Qc+o+mP60y42S7UjRCCSOQcbsdBnOP4skHt160Af/0XWwEk3mlWyQpd2xgke/brwR6HniikZ3EISLerkABRH90DIOB2HJ5x+NFAH/0mHyy+04G5hgyp93nJXOOcjuTz6c5qaQGIBgm9pSEGwZGcY/r/L60UUAf//TIUAikRxj7owD8q4zjnHrnAP5eihlmywgR0WPJxCCuew9SeRx7fjRRQB//9QbG2MMrMQgKMWAP0zzkdBjnoKKKKAP/9k=',
  progressive: '/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDABsSFBcUERsXFhceHBsgKEIrKCUlKFE6PTBCYFVlZF9VXVtqeJmBanGQc1tdhbWGkJ6jq62rZ4C8ybqmx5moq6T/2wBDARweHigjKE4rK06kbl1upKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKT/wgARCAAYACgDASIAAhEBAxEB/8QAFgABAQEAAAAAAAAAAAAAAAAAAAEC/8QAFAEBAAAAAAAAAAAAAAAAAAAAAP/aAAwDAQACEAMQAAABSwW5NIM7CAA//8QAGxAAAgIDAQAAAAAAAAAAAAAAAAEhMQIQEUH/2gAIAQEAAQUCvTEYy+JpFmUnkDgVXr//xAAUEQEAAAAAAAAAAAAAAAAAAAAg/9oACAEDAQE/AV//xAAUEQEAAAAAAAAAAAAAAAAAAAAg/9oACAECAQE/AV//xAAfEAEAAQMEAwAAAAAAAAAAAAAAIQExURFBYXGhsdH/2gAIAQEABj8CsiOUZRu1Yo0rZ34Qj0+u1VtsKP/EAB4QAAICAgMBAQAAAAAAAAAAAAERACExQVFhceHw/9oACAEBAAE/IWL2Olddws53FZOBsg7Z6mllTM0R0yYArs9iEGkMnMKBMEFCIAH384SasDxpMlydMdTYmaVBoPXgjF1IHjDhgTVFz//aAAwDAQACAAMAAAAQwkM8cA//xAAUEQEAAAAAAAAAAAAAAAAAAAAg/9oACAEDAQE/EF//xAAUEQEAAAAAAAAAAAAAAAAAAAAg/9oACAECAQE/EF//xAAgEAEBAAEEAgMBAAAAAAAAAAABESEAMUFRcYFhkcGx/9oACAEBAAE/EAVVLOfs8nq8Y0nWgwqVxXYwOMuOdCCuYKwyC7yCd5hpVFChJo+ciE7y8TJKaIpop88b4TpzjTCh5ipYVp5XZ5PW9WjJjCjM4wkw5epoDbcu7yG9nifustYqZGYbFs7I8b76GL0AGwUYcGXM96atCEe9WpmnK56zdBILoZpZP3+edCFzZB2LMzuwfrooF8YGuDtcmPj3qIIBWA+LmmxM7Gv/2Q==',
  gray: '/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDABsSFBcUERsXFhceHBsgKEIrKCUlKFE6PTBCYFVlZF9VXVtqeJmBanGQc1tdhbWGkJ6jq62rZ4C8ybqmx5moq6T/wAALCAAYACgBAREA/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/9oACAEBAAA/AFDJMNxj3sSdgT5zt7lu59M9uKaxdyTC3kl0ASQZcMe2T0HAPHJ470SIAC0ToXEm4EuQOVAz1xgEevOBSxnJUR7ikg2gh8ZB+vIIGPXk9scutgJJvNKtkhS7tjBI9+3Xgj0PPFNSOGSFCxEUTkcZYk4GTkfUnoe4/BsW11eOf5I0ILtgtjgkHHPHBGODyfTFSMFlQIXV0lYk9T5fUHPqPpj+tMuNku1I0QgkjkHG7HQZzj+LJB7detOZ3EISLerkABRH90DIOB2HJ5x+NRnyy+04G5hgyp93nJXOOcjuTz6c5qaQGIBgm9pSEGwZGcY/r/L60yFAIpEcY+6MA/KuM45x65wD+XooZZssIEdFjycQgrnsPUnkce340jY2xhlZiEBRiwB+mecjoMc9BX//2Q==',
}).map(([name, text]) => [name, Buffer.from(text, 'base64')]));

test('a JPEG that only lacks its end marker is noted, not blocked', () => {
  for (const [name, data] of Object.entries(JPEGS)) {
    assert.deepEqual(inspectImage(data), { issue: null, note: null }, name);
    for (const cut of [1, 2]) {
      const { issue, note } = inspectImage(data.subarray(0, data.length - cut));
      assert.equal(issue, null, `${name} -${cut}`);
      assert.match(note, /畫面資料是完整的/, `${name} -${cut}`);
    }
    assert.match(inspectImage(data.subarray(0, data.length >> 1)).issue || '', /JPEG/, `${name} half`);
    if (name !== 'progressive') assert.match(inspectImage(data.subarray(0, data.length - 12)).issue || '', /JPEG/, `${name} -12`);
  }
});

test('AVIF boxes are followed to the end', () => {
  const box = (type, data) => { const b = Buffer.alloc(8); b.writeUInt32BE(data.length + 8); b.write(type, 4, 'latin1'); return Buffer.concat([b, data]); };
  const avif = Buffer.concat([box('ftyp', Buffer.from('avif\0\0\0\0mif1')), box('meta', Buffer.alloc(40)), box('mdat', Buffer.alloc(90))]);
  assert.equal(imageDataIssue(avif), null);
  assert.equal(imageDataIssue(Buffer.concat([avif, Buffer.from('trailing notes')])), null);
  for (const cut of [1, 50, 97, 98, 120]) assert.match(imageDataIssue(avif.subarray(0, avif.length - cut)) || '', /AVIF/, `-${cut}`);
});
AGENT_LAZYPACK_SOCIAL_CARDS_TESTS_IMAGE_FILES_TEST_MJS_AD9D528382

# social-cards/tests/png_mark.test.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/tests/png_mark.test.mjs")"
cat > "{{SYNC_ROOT}}/skills/social-cards/tests/png_mark.test.mjs" <<'AGENT_LAZYPACK_SOCIAL_CARDS_TESTS_PNG_MARK_TEST_MJS_A6155C5911'
// 匯出成品的檔內標記：認得自己產生的，改過的就不認。
import assert from 'node:assert/strict';
import { chmodSync, existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { deflateSync } from 'node:zlib';
import { inspectImage } from '../scripts/image_files.mjs';
import { existingFileProblem, isOwnExport, markPng, writeExport } from '../scripts/png_mark.mjs';

const chunk = (type, data) => { const n = Buffer.alloc(4); n.writeUInt32BE(data.length); return Buffer.concat([n, Buffer.from(type), data, Buffer.alloc(4)]); };
const png = Buffer.concat([Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]), chunk('IHDR', Buffer.alloc(13)), chunk('IDAT', deflateSync(Buffer.alloc(90))), chunk('IEND', Buffer.alloc(0))]);

test('a marked export is recognised until anything in it changes', () => {
  const marked = markPng(png);
  assert.equal(isOwnExport(marked), true);
  assert.deepEqual(inspectImage(marked), { issue: null, note: null }, 'still a whole PNG');
  assert.equal(isOwnExport(png), false);
  for (const at of [20, marked.length - 20]) {
    const edited = Buffer.from(marked);
    edited[at] ^= 1;
    assert.equal(isOwnExport(edited), false, `byte ${at}`);
  }
  for (const other of [Buffer.alloc(0), Buffer.from('not a png'), marked.subarray(0, 60)]) assert.equal(isOwnExport(other), false);
});

test('writing checks the target again and never replaces a file of someone else', () => {
  const dir = mkdtempSync(join(tmpdir(), 'sc-png-'));
  const target = join(dir, 'a.png');
  try {
    assert.equal(existingFileProblem(target, 'a.png'), null);
    for (let i = 0; i < 2; i += 1) assert.equal(writeExport(target, 'a.png', png), null);
    assert.equal(isOwnExport(readFileSync(target)), true);
    writeFileSync(target, 'mine');  // 檢查之後、寫檔之前才出現的檔
    assert.match(writeExport(target, 'a.png', png), /不是這支工具匯出的/);
    assert.equal(readFileSync(target, 'utf8'), 'mine');
    chmodSync(target, 0o000);
    assert.match(writeExport(target, 'a.png', png), /讀不了（EACCES）/);
    mkdirSync(join(dir, 'b.png'));
    assert.match(writeExport(join(dir, 'b.png'), 'b.png', png), /同名的資料夾/);
    assert.match(writeExport(join(dir, 'none', 'c.png'), 'c.png', png), /寫不進 c\.png（ENOENT）/);
    assert.deepEqual(readdirSync(dir).sort(), ['a.png', 'b.png'], '不留暫存檔');
    assert.equal(existsSync(join(dir, 'none')), false);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});
AGENT_LAZYPACK_SOCIAL_CARDS_TESTS_PNG_MARK_TEST_MJS_A6155C5911

# social-cards/tests/screenshot.integration.test.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/tests/screenshot.integration.test.mjs")"
cat > "{{SYNC_ROOT}}/skills/social-cards/tests/screenshot.integration.test.mjs" <<'AGENT_LAZYPACK_SOCIAL_CARDS_TESTS_SCREENSHOT_INTEGRATION_TEST_MJS_57E5E39441'
// 端到端測試：真的開瀏覽器跑 screenshot.mjs（只在暫存資料夾產出 PNG）。
// 執行環境（$SOCIAL_CARDS_RUNTIME 或 $AGENT_DATA_HOME/social-cards）沒有 Playwright、或這台找不到瀏覽器時自動略過。
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { chmodSync, existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { deflateSync } from 'node:zlib';
import { chooseBrowser, loadPlaywright } from '../scripts/runtime.mjs';

const SKILL = join(dirname(fileURLToPath(import.meta.url)), '..');
const SCRIPT = join(SKILL, 'scripts', 'screenshot.mjs');
const runtime = loadPlaywright();
const choice = runtime.error ? { error: 'no runtime' } : chooseBrowser(runtime.playwright.chromium);
const skip = runtime.error ? `執行環境沒有 Playwright（${runtime.dir}）` : choice.error ? '這台找不到可用的瀏覽器' : false;

function crcTable() {
  const table = [];
  for (let n = 0; n < 256; n += 1) {
    let c = n;
    for (let k = 0; k < 8; k += 1) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    table.push(c >>> 0);
  }
  return table;
}
const TABLE = crcTable();
const crc32 = (buf) => {
  let c = 0xffffffff;
  for (const byte of buf) c = TABLE[(c ^ byte) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
};
function makePng(width, height) {
  const chunk = (type, data) => {
    const len = Buffer.alloc(4); len.writeUInt32BE(data.length);
    const body = Buffer.concat([Buffer.from(type), data]);
    const crc = Buffer.alloc(4); crc.writeUInt32BE(crc32(body));
    return Buffer.concat([len, body, crc]);
  };
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(width, 0); ihdr.writeUInt32BE(height, 4); ihdr[8] = 8; ihdr[9] = 2;
  const row = Buffer.concat([Buffer.from([0]), Buffer.alloc(width * 3, 0x9c)]);
  const raw = Buffer.concat(Array.from({ length: height }, () => row));
  return Buffer.concat([Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]), chunk('IHDR', ihdr), chunk('IDAT', deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]);
}
const pngSize = (file) => { const b = readFileSync(file); return [b.readUInt32BE(16), b.readUInt32BE(20)]; };

function fill(html, image) {
  return html
    .replaceAll('@yourhandle', '@demo_handle')
    .replace(/副標題(副標題)+(<br>副標題(副標題)+)?/g, '三個步驟，<br>今天就能開始')
    .replace(/標題(標題)+<br>標題(標題)+？?/g, 'AI 筆記<br>怎麼開始？')
    .replace(/標題(標題)+/g, '三步驟整理筆記')
    .replace(/(<p class="description">)內文(內文)+/g, '$1先收集、再分類、最後回顧。')
    .replace(/內文(內文)+/g, '每天花五分鐘寫下想法')
    .replace(/<div class="image-area">[\s\S]*?<\/div>/, `<div class="image-area"><img src="${image}"></div>`);
}

function setup() {
  const root = mkdtempSync(join(tmpdir(), 'sc-int-'));
  const out = join(root, 'social-cards', '2026-11-28-demo');
  mkdirSync(out, { recursive: true });
  writeFileSync(join(root, 'social-cards', '.handle'), '@demo_handle\n');
  const image = join(root, 'shot.png');
  writeFileSync(image, makePng(1600, 900));
  for (const name of ['cover', 'content-image']) {
    const html = readFileSync(join(SKILL, 'assets', 'orange-light', `${name}.html`), 'utf8');
    writeFileSync(join(out, `${name}.html`), fill(html, image));
  }
  return { root, out };
}

const run = (args, env = {}) => spawnSync(process.execPath, [SCRIPT, ...args], { encoding: 'utf8', env: { ...process.env, ...env }, timeout: 120000 });

test('filled templates pass the checks and export 2x PNG while keeping HTML', { skip }, () => {
  const { root, out } = setup();
  try {
    const checked = run([out, '--check-only']);
    assert.equal(checked.status, 0, checked.stdout + checked.stderr);
    assert.match(checked.stdout, /RESULT=PASS/);
    assert.match(checked.stdout, /fonts_used=.*Noto Sans TC/);
    assert.equal(readdirSync(out).filter((f) => f.endsWith('.png')).length, 0);

    const exported = run([out]);
    assert.equal(exported.status, 0, exported.stdout + exported.stderr);
    assert.deepEqual(pngSize(join(out, 'cover.png')), [2160, 2700]);
    assert.ok(existsSync(join(out, 'cover.html')), 'HTML 預設保留');
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

test('中英緊貼會擋匯出；--fix-spacing 只補空白後通過；--allow-spacing 要寫理由才放行', { skip }, () => {
  const { root, out } = setup();
  try {
    const cover = join(out, 'cover.html');
    const original = readFileSync(cover, 'utf8');
    const crowded = original.replace('三個步驟，', '用AI做3個步驟，');
    assert.notEqual(crowded, original);
    writeFileSync(cover, crowded);
    const blocked = run([out, '--check-only']);
    assert.equal(blocked.status, 1, blocked.stdout + blocked.stderr);
    assert.match(blocked.stdout, /沒有半形空白：1 處：第 \d+ 行「用AI做3個步驟」/);
    assert.match(blocked.stdout, /RESULT=FAIL/);
    assert.equal(readFileSync(cover, 'utf8'), crowded, '沒加 --fix-spacing 不改檔');

    const empty = run([out, '--check-only', '--allow-spacing', '用AI做3個步驟', '']);
    assert.equal(empty.status, 1, 'N12：空理由和其他技能一樣是結束碼 1，不是用法錯誤的 2');
    assert.match(empty.stderr, /放行理由是空的/);
    const short = run([out, '--check-only', '--fix-spacing', '--allow-spacing', 'AI', '縮寫']);
    assert.equal(short.status, 1, short.stdout + short.stderr);
    assert.match(short.stderr, /「AI」太短/);
    assert.equal(readFileSync(cover, 'utf8'), crowded, 'N3：放行參數不算時不檢查也不補');
    assert.equal(run([out, '--check-only', '--allow-spacing', '用AI做3個步驟']).status, 2, '少了值才是用法錯誤');

    const allowed = run([out, '--check-only', '--allow-spacing', '用AI做3個步驟', '活動名稱，主辦單位指定寫法']);
    assert.equal(allowed.status, 0, allowed.stdout + allowed.stderr);
    assert.match(allowed.stdout, /中英空白放行：「用AI做3個步驟」（活動名稱，主辦單位指定寫法）：放行 cover\.html 1 處（第 \d+ 行）/);
    const missed = run([out, '--check-only', '--allow-spacing', '第9章', '沒有這一段']);
    assert.match(missed.stdout, /中英空白放行：「第9章」（沒有這一段）：沒有對到任何一處/);

    const fixed = run([out, '--check-only', '--fix-spacing']);
    assert.equal(fixed.status, 0, fixed.stdout + fixed.stderr);
    assert.match(fixed.stdout, /\[cover\.html\] 補了 4 處半形空白/);
    assert.match(fixed.stdout, /\[content-image\.html\] 補了 0 處半形空白/);
    assert.equal(readFileSync(cover, 'utf8'), original.replace('三個步驟，', '用 AI 做 3 個步驟，'), '只多出半形空白');
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

test('one overflowing card stops the whole batch without any PNG', { skip }, () => {
  const { root, out } = setup();
  try {
    const long = '這一句故意寫得很長很長很長，'.repeat(12);
    const html = readFileSync(join(out, 'content-image.html'), 'utf8').replace('先收集、再分類、最後回顧。', long);
    writeFileSync(join(out, 'content-image.html'), html);
    const result = run([out]);
    assert.equal(result.status, 1, result.stdout);
    assert.match(result.stdout, /文字壓到圖片|超出/);
    assert.match(result.stdout, /RESULT=FAIL/);
    assert.equal(readdirSync(out).filter((f) => f.endsWith('.png')).length, 0);
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

test('tiny title font fails, and leftover PNG from an earlier run is called out', { skip }, () => {
  const { root, out } = setup();
  try {
    const html = readFileSync(join(out, 'cover.html'), 'utf8').replace('font-size: 88px', 'font-size: 6px');
    writeFileSync(join(out, 'cover.html'), html);
    writeFileSync(join(out, 'old.png'), 'old');
    const result = run([out]);
    assert.equal(result.status, 1, result.stdout);
    assert.match(result.stdout, /字太小/);
    assert.match(result.stdout, /先前留下的 PNG/);
    assert.match(result.stdout, /RESULT=FAIL/);
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

test('scale() shrink, font-size 0 and headline-class titles are all handled', { skip }, () => {
  const read = (out) => readFileSync(join(out, 'cover.html'), 'utf8');
  for (const [name, mutate, expect] of [
    ['scale', (h) => h.replace('</style>', '.title { transform: scale(.2); transform-origin: left top; }</style>'), /字太小.*含縮放 ×0\.2（transform、scale、zoom、SVG viewBox 都算）/],
    ['zero', (h) => h.replace('</style>', '.subtitle { font-size: 0 !important; }</style>'), /字太小（有效字級 0px/],
    ['headline', (h) => h.replace('class="title"', 'class="page-headline"').replace('AI 筆記<br>怎麼開始？', '這是一個超過二十個字的很長很長很長的主標題文字'), /主標題有 \d+ 個字/],
  ]) {
    const { root, out } = setup();
    try {
      writeFileSync(join(out, 'cover.html'), mutate(read(out)));
      const result = run([out, '--check-only']);
      assert.match(result.stdout, expect, `${name}\n${result.stdout}`);
    } finally {
      rmSync(root, { recursive: true, force: true });
    }
  }
});

// 改 cover.html 後跑整支 screenshot.mjs --check-only，回傳結果。
function checkCover(mutate) {
  const { root, out } = setup();
  try {
    const file = join(out, 'cover.html');
    writeFileSync(file, mutate(readFileSync(file, 'utf8')));
    return run([out, '--check-only']);
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
}
const addCss = (css) => (h) => h.replace('</style>', `${css}</style>`);
const addBody = (markup) => (h) => h.replace('<span class="handle">', `${markup}<span class="handle">`);

test('every way of shrinking text is measured as rendered (scale, zoom, SVG viewBox, pseudo-elements)', { skip }, () => {
  for (const [name, mutate] of [
    ['scale property', addCss('.title { scale: 0.2; transform-origin: left top; }')],
    ['zoom', addCss('.title { zoom: 0.2; }')],
    ['zoom on ancestor', (h) => addCss('.shrink { zoom: 0.25; }')(h.replace('<p class="subtitle">', '<div class="shrink"><p class="subtitle">').replace('今天就能開始</p>', '今天就能開始</p></div>'))],
    ['SVG viewBox', addBody('<svg width="300" height="40" viewBox="0 0 3000 400"><text x="0" y="300" font-size="100">很小的SVG字</text></svg>')],
    ['::after', addCss('.subtitle::after { content: "超小的偽元素字"; font-size: 8px; display: block; }')],
    ['::before scaled', addCss('.subtitle::before { content: "縮小的前綴"; display: block; transform: scale(0.3); }')],
    ['::first-line', addCss('.subtitle::first-line { font-size: 10px; }')],
    ['::marker content', (h) => addCss('.lst { position: absolute; left: 60px; top: 40px; font-size: 30px; } .lst li::marker { content: "偽裝成清單符號的內文"; font-size: 10px; }')(addBody('<ul class="lst"><li>短</li></ul>')(h))],
    ['::marker numbers', (h) => addCss('.lst { position: absolute; left: 90px; top: 40px; font-size: 30px; } .lst li::marker { font-size: 12px; }')(addBody('<ol class="lst"><li>第一點</li></ol>')(h))],
  ]) {
    const result = checkCover(mutate);
    assert.equal(result.status, 1, `${name}\n${result.stdout}${result.stderr}`);
    assert.match(result.stdout, /字太小（有效字級/, `${name}\n${result.stdout}`);
    assert.match(result.stdout, /RESULT=FAIL/, name);
  }
});

test('normal-size SVG text and plain inline text are not blocked', { skip }, () => {
  for (const [name, mutate] of [
    ['SVG 1:1', addBody('<svg width="300" height="60" viewBox="0 0 300 60"><text x="0" y="45" font-size="40">圖表標籤</text></svg>')],
    ['SVG enlarged', addBody('<svg width="300" height="60" viewBox="0 0 150 30"><text x="0" y="22" font-size="20">放大的字</text></svg>')],
    ['transform on inline span has no effect', (h) => addCss('.ink { transform: scale(0.2); }')(h.replace('三個步驟，', '<span class="ink">三個步驟，</span>'))],
    ['empty decorative ::after', addCss('.subtitle::after { content: ""; display: block; height: 4px; font-size: 2px; }')],
    ['list at normal size', (h) => addCss('.lst { position: absolute; left: 90px; top: 40px; font-size: 30px; }')(addBody('<ol class="lst"><li>第一點</li></ol>')(h))],
    ['list without markers', (h) => addCss('.lst { position: absolute; left: 90px; top: 40px; font-size: 30px; list-style: none; } .lst li::marker { font-size: 8px; }')(addBody('<ul class="lst"><li>沒有符號</li></ul>')(h))],
  ]) {
    const result = checkCover(mutate);
    assert.equal(result.status, 0, `${name}\n${result.stdout}${result.stderr}`);
    assert.match(result.stdout, /RESULT=PASS/, name);
  }
});

test('data-decorative allows a short 16px+ page number, nothing smaller or longer', { skip }, () => {
  const pageCss = addCss('.page { position: absolute; right: 90px; bottom: 72px; font-family: Inter, sans-serif; font-size: 20px; }');
  const pass = checkCover((h) => pageCss(addBody('<span class="page" data-decorative>01 / 05</span>')(h)));
  assert.equal(pass.status, 0, pass.stdout + pass.stderr);
  for (const [name, markup, css, expect] of [
    ['no attribute', '<span class="page">01 / 05</span>', '', /字太小（有效字級 20px，下限 24px）/],
    ['below 16px', '<span class="page" data-decorative>01 / 05</span>', '.page { font-size: 12px; }', /字太小（有效字級 12px，data-decorative 小裝飾字下限 16px）/],
    ['too many characters', '<span class="page" data-decorative>這段其實是內文不是頁碼</span>', '', /data-decorative.*11 個字/],
  ]) {
    const result = checkCover((h) => addCss(css)(pageCss(addBody(markup)(h))));
    assert.equal(result.status, 1, `${name}\n${result.stdout}`);
    assert.match(result.stdout, expect, `${name}\n${result.stdout}`);
  }
});

test('data-decorative limits count pseudo-element text and the whole card, so body text cannot sneak through', { skip }, () => {
  const corner = '.dp { position: absolute; top: 10px; left: 10px; font-size: 16px; }';
  for (const [name, mutate, expect] of [
    ['empty span with long ::after', (h) => addCss(`${corner} .dp::after { content: "這其實是一大段內文偽裝成裝飾超過八個字"; }`)(addBody('<span class="dp" data-decorative></span>')(h)),
      /span\.dp 標了 data-decorative 但有 19 個字/],
    ['24 characters split into short spans', (h) => addCss(`${corner} .dp span { font-size: 16px; }`)(addBody(
      '<p class="dp"><span data-decorative>這是一段內文</span><span data-decorative>拆成很多段</span><span data-decorative>每段都不超過</span><span data-decorative>八個字就過了</span></p>')(h)),
      /整張卡的 data-decorative 小字合計 23 個字（上限 16 字/],
  ]) {
    const result = checkCover(mutate);
    assert.equal(result.status, 1, `${name}\n${result.stdout}`);
    assert.match(result.stdout, expect, `${name}\n${result.stdout}`);
  }
  // 正常用法：頁碼加兩個符號（含 ::before 的箭頭）合計不超過 16 字
  const ok = checkCover((h) => addCss('.pg { position: absolute; right: 90px; bottom: 72px; font-size: 20px; } .mk { position: absolute; right: 90px; top: 40px; font-size: 18px; } .mk::before { content: "→"; }')(
    addBody('<span class="pg" data-decorative>01 / 05</span><span class="mk" data-decorative>★</span>')(h)));
  assert.equal(ok.status, 0, ok.stdout + ok.stderr);
});

test('decorative symbols must exist in the bundled fonts', { skip }, () => {
  const deco = (glyph) => (h) => addCss('.deco { position: absolute; right: 20px; top: 20px; font-size: 16px; }')(addBody(`<span class="deco" data-decorative aria-hidden="true">${glyph}</span>`)(h));
  const star = checkCover(deco('★'));
  assert.equal(star.status, 0, star.stdout + star.stderr);
  const sparkle = checkCover(deco('✦'));
  assert.equal(sparkle.status, 1, sparkle.stdout);
  assert.match(sparkle.stdout, /span\.deco 有 1 個字退回系統字型/);
  assert.doesNotMatch(sparkle.stdout, /字太小/);
});

test('invisible text and hidden handles are not checked', { skip }, () => {
  for (const [name, mutate] of [
    ['ancestor display:none with font-size 0', (h) => addCss('.dn { display: none; } .dn i { font-size: 0; }')(addBody('<span class="dn"><i>隱藏</i></span>')(h))],
    ['opacity 0', (h) => addCss('.op { opacity: 0; font-size: 12px; position: absolute; top: 0; left: 0; }')(addBody('<span class="op">x</span>')(h))],
    ['visibility hidden', (h) => addCss('.vh { visibility: hidden; font-size: 10px; }')(addBody('<span class="vh">隱藏</span>')(h))],
    ['hidden handle with another account', (h) => addCss('.hh { display: none; }')(addBody('<span class="hh handle">@someone_else</span>')(h))],
  ]) {
    const result = checkCover(mutate);
    assert.equal(result.status, 0, `${name}\n${result.stdout}${result.stderr}`);
  }
  const allHidden = checkCover(addCss('.handle { display: none; }'));
  assert.equal(allHidden.status, 1, allHidden.stdout);
  assert.match(allHidden.stdout, /找不到帳號元素/);
});

test('title length reminder sees nested spans and title-* classes, and accepts lines already split', { skip }, () => {
  const long = '這是一個超過二十個字的很長很長很長的主標題文字';
  const spans = checkCover((h) => h.replace('AI 筆記<br>怎麼開始？', `<span>${long}</span><br><span>還有更多</span>`));
  assert.match(spans.stdout, /主標題最長一行有 23 個字/, spans.stdout);
  const titleMain = checkCover(addBody(`<div class="title-main" style="font-size: 36px">${long}</div>`));
  assert.match(titleMain.stdout, /主標題有 23 個字.*div\.title-main/, titleMain.stdout);
  const split = checkCover((h) => h.replace('AI 筆記<br>怎麼開始？', 'AI 筆記怎麼開始<br>三個步驟今天就能<br>上手不用再拖延了'));
  assert.equal(split.status, 0, split.stdout);
  assert.doesNotMatch(split.stdout, /主標題/, split.stdout);
  const accent = checkCover((h) => h.replace('AI 筆記<br>怎麼開始？', '<span class="title-accent">AI</span>筆記這是一個超過二十個字的很長很長很長的主標題'));
  assert.match(accent.stdout, /主標題有 25 個字.*h1\.title/, accent.stdout);
  const long24 = '這其實是一個超過二十個字的很長很長很長的主標題啊';
  for (const [name, inner] of [
    ['<small class="sub"> inside the title', `${long24}<small class="sub">副</small>`],
    ['span.subtle inside the title', `<span class="subtle">AI</span>${long24}`],
    ['button-like span.submit inside the title', `${long24}<span class="submit">!</span>`],
  ]) {
    const result = checkCover((h) => h.replace('AI 筆記<br>怎麼開始？', inner));
    assert.match(result.stdout, /主標題有 2\d 個字.*h1\.title/, `${name}\n${result.stdout}`);
  }
  const H1 = /<h1 class="title"[^>]*>[\s\S]*?<\/h1>/;
  for (const [name, markup] of [
    ['div.title with span.title-accent', `<div class="title" style="font-size: 60px; font-weight: 900">${long24}<span class="title-accent">強調</span></div>`],
    ['p.title with em.title-em', `<p class="title" style="font-size: 60px">${long24}<em class="title-em">強調</em></p>`],
  ]) {
    const result = checkCover((h) => h.replace(H1, markup));
    assert.match(result.stdout, /主標題有 26 個字/, `${name}: inline accent is part of the title, not a nested title\n${result.stdout}`);
  }
  const blockInside = checkCover((h) => h.replace(H1, `<div class="title-block"><div class="title" style="font-size: 60px">${long24}</div><span class="kicker" style="display: block; font-size: 28px">第三課</span></div>`));
  assert.match(blockInside.stdout, /主標題有 24 個字.*div\.title/, `block-level title inside title-block wrapper is the one counted\n${blockInside.stdout}`);
  const kicker = checkCover((h) => h.replace('<h1 class="title">', '<div class="title-wrap"><span class="kicker" style="display: block; font-size: 28px">第三課重點整理系列之一的開場</span><h1 class="title">')
    .replace('怎麼開始？</h1>', '怎麼開始？</h1></div>'));
  assert.equal(kicker.status, 0, kicker.stdout);
  assert.doesNotMatch(kicker.stdout, /主標題/, `title-wrap around a kicker and the h1 is a wrapper\n${kicker.stdout}`);
  const area = checkCover((h) => h.replace('<h1 class="title">', '<div class="title-area"><h1 class="title">').replace('今天就能開始</p>', '今天就能開始</p></div>'));
  assert.doesNotMatch(area.stdout, /主標題/, `title-area containing a subtitle is a wrapper, not a title\n${area.stdout}`);
  const tooMuch = checkCover((h) => h.replace('AI 筆記<br>怎麼開始？', Array(5).fill('十個字的標題第一行好').join('<br>')));
  assert.match(tooMuch.stdout, /主標題拆成 5 行仍共有 50 個字/, tooMuch.stdout);
});

test('title wrappers are recognised by class name only (title-area, title-wrap, headline-block…), never by display', { skip }, () => {
  const long24 = '這其實是一個超過二十個字的很長很長很長的主標題啊';
  const sub30 = '副標副標副標副標副標副標副標副標副標副標副標副標副標副標副標';
  const H1 = /<h1 class="title"[^>]*>[\s\S]*?<\/h1>/;
  const swap = (markup) => (h) => h.replace(H1, markup);
  const wrapH1 = (before, after = '') => (h) => h.replace('<h1 class="title">', `${before}<h1 class="title">`).replace('怎麼開始？</h1>', `怎麼開始？</h1>${after}`);
  const list = (markup, css = '') => (h) => addCss(css)(addBody(markup)(h));
  const cases = [
    // 強調子元素不論 display，都算外層標題的一部分
    ['A1 div.title + span.title-accent', swap(`<div class="title" style="font-size:60px;font-weight:900">${long24}<span class="title-accent">強調</span></div>`), /主標題有 26 個字.*div\.title/],
    ['A2 p.title + em', swap(`<p class="title" style="font-size:60px">${long24}<em>強調</em></p>`), /主標題有 26 個字.*p\.title/],
    ['A3 p.title + em.title-em', swap(`<p class="title" style="font-size:60px">${long24}<em class="title-em">強調</em></p>`), /主標題有 26 個字.*p\.title/],
    ['A4 div.title + strong.title-accent', swap(`<div class="title" style="font-size:60px">${long24}<strong class="title-accent">強調</strong></div>`), /主標題有 26 個字.*div\.title/],
    ['N1 title-accent inline-block', swap(`<div class="title" style="font-size:60px;font-weight:900">${long24}<span class="title-accent" style="display:inline-block">強調</span></div>`), /主標題有 26 個字.*div\.title/],
    ['N2 em.title-em inline-block', swap(`<p class="title" style="font-size:60px">${long24}<em class="title-em" style="display:inline-block">強調</em></p>`), /主標題有 26 個字.*p\.title/],
    ['N3 title-accent inline-flex', swap(`<div class="title" style="font-size:60px">${long24}<span class="title-accent" style="display:inline-flex">強調</span></div>`), /主標題有 26 個字.*div\.title/],
    // 外框（依 class 字尾）只算裡面的主標題
    ['B1 title-area with h1 and sub-title', wrapH1('<div class="title-area">', `<p class="sub-title" style="font-size:28px">${sub30}</p></div>`), null],
    ['B2 title-wrap with block eyebrow', wrapH1(`<div class="title-wrap"><span class="eyebrow" style="display:block;font-size:28px">第三課・${sub30}</span>`, '</div>'), null],
    ['B3 title-wrap with inline eyebrow', wrapH1(`<div class="title-wrap"><span class="eyebrow" style="font-size:28px">第三課・${sub30}</span>`, '</div>'), null],
    ['B4 title-wrap with long h1', swap(`<div class="title-wrap"><h1 class="title" style="font-size:60px">${long24}</h1><p class="subtitle" style="font-size:28px">短副標</p></div>`), /主標題有 24 個字.*h1\.title/],
    ['N4 title-area with inline span.title', swap(`<div class="title-area"><span class="title" style="font-size:60px;font-weight:900">短標題</span><p class="desc" style="font-size:28px">${sub30}</p></div>`), null],
    ['headline-block with div.headline', swap(`<div class="headline-block"><div class="headline" style="font-size:60px">${long24}</div><p class="desc" style="font-size:28px">短說明</p></div>`), /主標題有 24 個字.*div\.headline/],
    // 上一輪 probe 的 A–H
    ['prev-A div.title + accent', swap(`<div class="title" style="font-size:60px;font-weight:900">${long24}<span class="title-accent">強調</span></div>`), /主標題有 26 個字/],
    ['prev-B h1.title + accent', (h) => h.replace('AI 筆記<br>怎麼開始？', `${long24}<span class="title-accent">強調</span>`), /主標題有 26 個字.*h1\.title/],
    ['prev-C p.title', swap(`<p class="title" style="font-size:60px">${long24}</p>`), /主標題有 24 個字.*p\.title/],
    ['prev-D title-area with sub-title', wrapH1('<div class="title-area">', `<p class="sub-title" style="font-size:28px">${sub30.slice(0, 18)}</p></div>`), null],
    ['prev-E string marker at normal size', list('<ul style="position:absolute;left:90px;top:40px;font-size:30px;list-style-type:\'→ \'"><li>重點</li></ul>'), null],
    ['prev-G details summary', list('<details open style="position:absolute;left:90px;top:40px;font-size:30px"><summary>摘要</summary>內容</details>'), null],
    ['prev-H div.title-main alone', swap(`<div class="title-main" style="font-size:60px">${long24}</div>`), /主標題有 24 個字.*div\.title-main/],
  ];
  for (const [name, mutate, expect] of cases) {
    const result = checkCover(mutate);
    assert.equal(result.status, 0, `${name}\n${result.stdout}${result.stderr}`);
    const lines = result.stdout.split('\n').filter((l) => l.includes('主標題')).join('\n');
    if (expect) assert.match(lines, expect, `${name}\n${result.stdout}`);
    else assert.equal(lines, '', `${name}\n${result.stdout}`);
  }
  // prev-F：清單編號縮到 10px 仍要被字級檢查擋
  const marker = checkCover(list('<ol class="z" style="position:absolute;left:90px;top:40px;font-size:30px"><li>一</li></ol>', 'ol.z li::marker{font-size:10px}'));
  assert.equal(marker.status, 1, marker.stdout);
  assert.match(marker.stdout, /字太小（有效字級 10px.*li::marker/);
});

test('title wrappers fall back to their own text, BEM and caption classes, kicker/eyebrow headings', { skip }, () => {
  const L24 = '這其實是一個超過二十個字的很長很長很長的主標題啊';
  const S30 = '副標副標副標副標副標副標副標副標副標副標副標副標副標副標副標';
  const H1 = /<h1 class="title"[^>]*>[\s\S]*?<\/h1>/;
  const sw = (m) => (h) => h.replace(H1, m);
  const eb = (txt, tag = 'span') => `<${tag} class="eyebrow" style="display:block;font-size:28px">第三課・${txt}</${tag}>`;
  const W24 = /主標題有 24 個字/;
  const cases = [
    ['C1a title+title-area with eyebrow and short h1', sw(`<div class="title title-area">${eb(S30)}<h1 class="title" style="font-size:60px">短標題</h1></div>`), null],
    ['C1b title+title-area with only long text', sw(`<div class="title title-area" style="font-size:60px">${L24}</div>`), W24],
    ['C1c title-wrap+card-title with only long text', sw(`<div class="title-wrap card-title" style="font-size:60px">${L24}</div>`), W24],
    ['C2a title-box with only long text', sw(`<div class="title-box" style="font-size:60px">${L24}</div>`), W24],
    ['C2b headline-block with only long text', sw(`<div class="headline-block" style="font-size:60px">${L24}</div>`), W24],
    ['C2c title-wrap with only an eyebrow', (h) => h.replace('<h1 class="title">', `<div class="title-wrap">${eb(S30)}</div><h1 class="title">`), null],
    ['C3a nested wrappers, eyebrow and short h1', sw(`<div class="title-area"><div class="title-wrap">${eb(S30)}<h1 class="title" style="font-size:60px">短標題</h1></div><p class="desc" style="font-size:28px">${S30}</p></div>`), null],
    ['C3b nested wrappers, long h1', sw(`<div class="title-area"><div class="title-wrap"><h1 class="title" style="font-size:60px">${L24}</h1></div></div>`), /主標題有 24 個字.*h1\.title/],
    ['C5b Title-Area', sw(`<div class="Title-Area">${eb(S30)}<h1 class="title" style="font-size:60px">短標題</h1></div>`), null],
    ['C6b h2 eyebrow before a short h1', sw(`<section class="headline-section">${eb(S30, 'h2')}<h1 style="font-size:60px">短標題</h1></section>`), null],
    ['C7a BEM title__wrap', sw(`<div class="title__wrap">${eb(S30)}<h1 class="title" style="font-size:60px">短標題</h1></div>`), null],
    ['C8 .title around title-wrap with eyebrow', sw(`<div class="title"><div class="title-wrap">${eb(S30)}<h1 class="title" style="font-size:60px">短標題</h1></div></div>`), null],
    ['C9 title-desc is not a title', sw(`<div class="title-area"><h1 class="title" style="font-size:60px">短標題</h1><p class="title-desc" style="font-size:28px">${S30}</p></div>`), null],
    ['caption/note/label/meta are not titles', sw(`<div class="title-area"><h1 class="title" style="font-size:60px">短標題</h1><p class="title-note" style="font-size:28px">${S30}</p><p class="title-caption" style="font-size:28px">${S30}</p><p class="title-label" style="font-size:28px">${S30}</p><p class="title-meta" style="font-size:28px">${S30}</p></div>`), null],
    ['C11 h2.title-area is a heading, not a wrapper', sw(`<h2 class="title-area" style="font-size:60px">${L24}</h2>`), W24],
    ['C12 wrapper with hidden h1 and eyebrow', sw(`<div class="title-wrap">${eb(S30)}<h1 class="title" style="display:none">${L24}</h1></div>`), null],
    ['C15 wrapper around a title split by <br>', sw('<div class="title-wrapper"><h1 class="title" style="font-size:50px">一二三四五六七八九十一二三四五六七八<br>一二三四五六七八九十一二三四五六七八</h1></div>'), null],
    ['D1 h2.kicker then title-area with long h1', sw(`<h2 class="kicker" style="font-size:28px">第三課</h2><div class="title-area"><h1 style="font-size:60px">${L24}</h1><p class="desc" style="font-size:28px">說明</p></div>`), W24],
    ['D2 h2.kicker then long h1', sw(`<h2 class="kicker" style="font-size:28px">第三課</h2><h1 style="font-size:60px">${L24}</h1>`), W24],
  ];
  for (const [name, mutate, expect] of cases) {
    const result = checkCover(mutate);
    assert.equal(result.status, 0, `${name}\n${result.stdout}${result.stderr}`);
    const lines = result.stdout.split('\n').filter((l) => l.includes('主標題')).join('\n');
    if (expect) assert.match(lines, expect, `${name}\n${result.stdout}`);
    else assert.equal(lines, '', `${name}\n${result.stdout}`);
  }
});

test('all 16 templates, filled in, pass --check-only in every theme without warnings', { skip }, () => {
  const root = mkdtempSync(join(tmpdir(), 'sc-all-'));
  try {
    writeFileSync(join(root, '.handle'), '@demo_handle\n');
    const image = join(root, 'shot.png');
    writeFileSync(image, makePng(1600, 900));
    const themes = readdirSync(join(SKILL, 'assets')).filter((d) => d !== 'fonts');
    assert.equal(themes.length, 4);
    for (const theme of themes) {
      const out = join(root, theme);
      mkdirSync(out);
      const names = readdirSync(join(SKILL, 'assets', theme)).filter((f) => f.endsWith('.html'));
      assert.equal(names.length, 4, theme);
      for (const name of names) writeFileSync(join(out, name), fill(readFileSync(join(SKILL, 'assets', theme, name), 'utf8'), image));
      const result = run([out, '--check-only']);
      assert.equal(result.status, 0, `${theme}\n${result.stdout}${result.stderr}`);
      assert.match(result.stdout, /RESULT=PASS/, theme);
      // 唯一允許的提醒：預設兩套範本沒換色時的「還是範本預設色」（不擋，上面 status 0、RESULT=PASS 照舊）；brand-* 指名才用，不提醒
      const reminders = result.stdout.split('\n').filter((line) => line.includes('提醒：'));
      const colorReminders = reminders.filter((line) => line.includes('還是範本預設色'));
      assert.deepEqual(reminders, colorReminders, `${theme}\n${result.stdout}`);
      assert.equal(colorReminders.length, theme.startsWith('brand-') ? 0 : 4, `${theme}\n${result.stdout}`);
      assert.equal((result.stdout.match(/\] OK/g) || []).length, 4, `${theme}\n${result.stdout}`);
    }
    // 換過色的預設範本：一行提醒都沒有，結束碼一樣是 0
    for (const [theme, color] of [['orange-light', '#E27F2E'], ['blue-dark', '#4AB897']]) {
      const out = join(root, `${theme}-swapped`);
      mkdirSync(out);
      for (const name of readdirSync(join(SKILL, 'assets', theme)).filter((f) => f.endsWith('.html'))) {
        writeFileSync(join(out, name), fill(readFileSync(join(SKILL, 'assets', theme, name), 'utf8'), image).replaceAll(color, '#7A3B1D')
          .replaceAll('rgba(74,184,151,', 'rgba(122,59,29,'));  // 光暈是同一個顏色的 rgba 寫法，要一起換
      }
      const result = run([out, '--check-only']);
      assert.equal(result.status, 0, `${theme}\n${result.stdout}${result.stderr}`);
      assert.match(result.stdout, /RESULT=PASS/, theme);
      assert.doesNotMatch(result.stdout, /提醒：/, `${theme}\n${result.stdout}`);
    }
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

test('--clean-html hands the HTML to trash instead of deleting it', { skip }, () => {
  const { root, out } = setup();
  try {
    const bin = join(root, 'bin');
    mkdirSync(bin);
    const log = join(root, 'trash.log');
    writeFileSync(join(bin, 'trash'), `#!/bin/sh\nprintf '%s\\n' "$@" > "${log}"\n`);
    chmodSync(join(bin, 'trash'), 0o755);
    const result = run([out, '--clean-html'], { PATH: `${bin}:${process.env.PATH}` });
    assert.equal(result.status, 0, result.stdout + result.stderr);
    const trashed = readFileSync(log, 'utf8');
    assert.match(trashed, /cover\.html/);
    assert.ok(existsSync(join(out, 'cover.png')));
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

// 一次跑一個資料夾裡的多張卡：cards＝{檔名: 改 cover 或 content-image 的函式}，回傳整份輸出與每張卡的那一段。
function checkFolder(cards, prepare = () => {}) {
  const { root, out } = setup();
  try {
    const source = { cover: readFileSync(join(out, 'cover.html'), 'utf8'), image: readFileSync(join(out, 'content-image.html'), 'utf8') };
    for (const name of readdirSync(out)) rmSync(join(out, name));
    const shot = readFileSync(join(root, 'shot.png'));
    writeFileSync(join(root, 'cut.png'), shot.subarray(0, shot.length - 20));
    prepare(root);
    for (const [name, mutate] of Object.entries(cards)) writeFileSync(join(out, `${name}.html`), mutate(source, root));
    const result = run([out, '--check-only']);
    const parts = Object.fromEntries(result.stdout.split(/^(?=\[)/m).filter((p) => p.startsWith('[')).map((p) => [p.slice(1, p.indexOf('.html')), p]));
    return { result, parts };
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
}
const corner = '.ico { position: absolute; top: 60px; left: 60px; font-size: 60px; }';
const ico = (css, markup = '<span class="ico"></span>') => ({ cover }) => addCss(corner + css)(addBody(markup)(cover));
const area = (style, inner = '') => ({ image }) => image.replace(/<div class="image-area">[\s\S]*?<\/div>/, `<div class="image-area" style="${style}">${inner}</div>`);

test('problems the page hides from a quick look are caught: cut images, glyph boxes, pseudo fonts, second card', { skip }, () => {
  const expected = {
    cutimage: /圖片檔不完整，只會顯示前半段/,
    cutbackground: /背景圖檔不完整/,
    nobackground: /背景圖沒載入：div\.image-area/,
    nopseudobackground: /背景圖沒載入：div\.card::after/,
    emptysvg: /還沒放圖/,
    pseudosymbol: /span\.ico::before 有 1 個字退回系統字型/,
    pseudofont: /span\.ico::before 有 4 個字退回系統字型/,
    wordbullet: /私用區字元 U\+F0B7/,
    pseudobullet: /span\.ico::before 有私用區字元 U\+F0A7/,
    noglyph: /p\.subtitle 有 1 個字在字型裡找不到.*U\+323AF/,
    twocards: /這個檔有 2 張 \.card/,
    svgimage: /卡片引用的檔案沒載入：\/no\/such\/inside\.png/,
    svgcut: /圖片檔不完整，只會顯示前半段：.*cut\.png/,
    contenturl: /卡片引用的檔案沒載入：\/no\/such\/icon\.png/,
    borderimage: /卡片引用的檔案沒載入：\/no\/such\/border\.png/,
    mask: /遮罩圖沒作用，套用它的元素會整個消失/,
    unknownfont: /提醒：這台電腦認不得字型名稱「NoSuchFont-XYZ」/,
  };
  const { result, parts } = checkFolder({
    cutimage: ({ image }, root) => image.replace(/src="[^"]*"/, `src="${join(root, 'cut.png')}"`),
    cutbackground: (s, root) => area(`background:url('file://${join(root, 'cut.png')}') center/contain no-repeat`)(s),
    nobackground: area("background:url('file:///no/such/file.png') center/contain no-repeat"),
    nopseudobackground: ({ cover }) => addCss(".card::after { background-image: url('file:///no/such/file.png') !important; }")(cover),
    emptysvg: area('', '<svg></svg>'),
    pseudosymbol: ico('.ico::before { content: "✦"; }', '<span class="ico" data-decorative></span>'),
    pseudofont: ico('.ico::before { content: "手寫風格"; font-family: "NoSuchFont-XYZ"; }'),
    wordbullet: ({ cover }) => cover.replace('今天就能開始', '\uF0B7今天就能開始'),
    pseudobullet: ico('.ico::before { content: "\\F0A7"; }', '<span class="ico" data-decorative></span>'),
    noglyph: ({ cover }) => cover.replace('今天就能開始', '今天就能開始\u{323AF}'),
    svgimage: area('', '<svg viewBox="0 0 9 9"><image href="file:///no/such/inside.png" width="9" height="9"/></svg>'),
    svgcut: (s, root) => area('', `<svg viewBox="0 0 9 9"><image href="file://${join(root, 'cut.png')}" width="9" height="9"/></svg>`)(s),
    contenturl: ico(".ico::before { content: url('file:///no/such/icon.png'); }"),
    borderimage: ico(".ico { width: 60px; height: 60px; border: 9px solid; border-image: url('file:///no/such/border.png') 9; }"),
    mask: (s, root) => ico(`.ico { width: 60px; height: 60px; background: red; mask-image: url('file://${join(root, 'shot.png')}'); }`)(s),
    unknownfont: ({ cover }) => addCss('.subtitle { font-family: "NoSuchFont-XYZ"; }')(cover),
    twocards: ({ cover }) => cover.replace('</body>', '<div class="card"><h1 class="title">第二張</h1><span class="handle">@demo_handle</span></div></body>'),
  });
  assert.equal(result.status, 1, result.stdout + result.stderr);
  for (const [name, pattern] of Object.entries(expected)) assert.match(parts[name] || '', pattern, `${name}\n${parts[name]}`);
});

test('ordinary variants of the same things are not blocked', { skip }, () => {
  const cards = {
    background: (s, root) => area(`background:url('file://${join(root, 'shot.png')}') center/contain no-repeat`)(s),
    gradient: ({ cover }) => addCss('.card { background-image: linear-gradient(#fff, #eee); }')(cover),
    innercard: ({ cover }) => cover.replace('<p class="subtitle">', '<div class="card" style="all:unset"></div><p class="subtitle">'),
    hiddencard: ({ cover }) => cover.replace('</body>', '<div class="card" style="display:none"></div></body>'),
    pseudotext: ico('.ico::before { content: "★ 重點"; }'),
    symbols: ({ cover }) => cover.replace('今天就能開始', '「今天」就能開始……— ★●◆▲→✓※•①😀👍🏽1️⃣ é か\u3099 ㎡℃'),
    spaces: ({ cover }) => cover.replace('今天就能開始', '今天\u3000就能\u00a0開始\u200b'),
    drawing: area('', '<svg viewBox="0 0 10 10"><rect width="10" height="10"/></svg>'),
    hiddentext: ({ cover }) => addBody('<p style="display:none">\uF0B7看不見的草稿\u{323AF}</p>')(cover),
    svgphoto: (s, root) => area('', `<svg viewBox="0 0 160 90"><image href="file://${join(root, 'shot.png')}" width="160" height="90"/></svg>`)(s),
    gradientmask: ico('.ico { width: 60px; height: 60px; background: #456; mask-image: linear-gradient(#000, transparent); }'),
    favicon: ({ cover }) => cover.replace('</head>', '<link rel="icon" href="file:///no/such/favicon.png"></head>'),
    missingcss: ({ cover }) => cover.replace('</head>', '<link rel="stylesheet" href="file:///no/such.css"></head>'),
    firstline: ({ cover }) => addCss('.subtitle::first-letter { font-family: "Noto Sans TC"; }')(cover),
  };
  if (process.platform === 'darwin') {
    // 蘋方的缺字框是空白：本來就看不見的字不能因此被當成缺字
    cards.blankglyphs = ({ cover }) => addCss('.subtitle { font-family: "PingFang TC"; }')(cover.replace('今天就能開始', '今天 就能\u3000開始\u200b'));
    cards.nestedfont = ({ cover }) => addCss('.h { font-family: Georgia; }')(cover.replace('今天就能開始', '今天就能開始 <span class="h">focus mode</span>'));
    if (existsSync(join(process.env.HOME, 'Library', 'Fonts', 'LXGWWenKaiTC-Medium.ttf'))) {
      cards.localizedname = ({ cover }) => addCss('.h { font-family: "LXGW WenKai TC"; font-weight: 500; }')(cover.replace('今天就能開始', '<span class="h">今天就能開始</span>'));
    }
  }
  const { result, parts } = checkFolder(cards);
  assert.equal(result.status, 0, result.stdout + result.stderr);
  assert.equal(Object.keys(parts).length, Object.keys(cards).length);
  if (parts.localizedname) assert.match(parts.localizedname, /missing=無/);
  assert.doesNotMatch(result.stdout, /色塊蓋住|幾乎相同|小圖被放大|還沒換掉的佔位字/, result.stdout);
});

// 不擋、只提醒的四種壞卡：結束碼 0、RESULT=PASS 不變，各印一行提醒。
const REMINDERS = { covered: /文字被不透明的色塊蓋住/, faint: /字色和底色幾乎相同/, smallimage: /小圖被放大/, lone: /像是還沒換掉的佔位字/ };
const onlyReminder = (part, name) => {
  for (const [kind, pattern] of Object.entries(REMINDERS)) assert.equal(pattern.test(part), kind === name, `${kind}\n${part}`);
};

test('covered text, text in the colour of its background, a small picture blown up and a lone placeholder are each called out, never blocked', { skip }, () => {
  const block = (style) => addBody(`<div class="patch" style="position:absolute;${style}"></div>`);
  const cards = {
    covered: ({ cover }) => block('left:60px;right:60px;bottom:180px;height:420px;background:#E27F2E;z-index:5')(cover),
    coveredNoPointer: ({ cover }) => block('inset:0;background:#fff;z-index:5;pointer-events:none')(cover),
    coveredGradient: ({ cover }) => block('inset:0;background:linear-gradient(#fff,#eee);z-index:5')(cover),
    faint: ({ cover }) => addCss('.subtitle { color: #FDFDFD; }')(cover),
    faintAlpha: ({ cover }) => addCss('.subtitle { color: rgba(64,68,77,0.04); }')(cover),
    faintOnBox: ({ cover }) => addCss('.subtitle { color: #2A6; background: #2B6; }')(cover),
    smallimage: (s, root) => s.image.replace(/<img src="[^"]*">/, `<img src="${join(root, 'small.png')}">`),
    lone: ({ cover }) => cover.replace(/<h1 class="title">[\s\S]*?<\/h1>/, '<h1 class="title">標題</h1>'),
    loneSub: ({ cover }) => cover.replace(/<p class="subtitle">[\s\S]*?<\/p>/, '<p class="subtitle">副標題</p>'),
  };
  const kinds = { covered: 'covered', coveredNoPointer: 'covered', coveredGradient: 'covered', faint: 'faint', faintAlpha: 'faint', faintOnBox: 'faint', smallimage: 'smallimage', lone: 'lone', loneSub: 'lone' };
  const { result, parts } = checkFolder(cards, (root) => writeFileSync(join(root, 'small.png'), makePng(160, 90)));
  assert.equal(result.status, 0, result.stdout + result.stderr);
  assert.match(result.stdout, /RESULT=PASS/);
  for (const [name, kind] of Object.entries(kinds)) {
    assert.match(parts[name], /\] OK/, name);
    onlyReminder(parts[name], kind);
  }
});

test('ordinary cards get none of the four reminders: behind-text blocks, see-through overlays, outlined or gradient text, allowed overlap, vector art', { skip }, () => {
  const block = (style, extra = '') => addBody(`<div class="patch" ${extra} style="position:absolute;${style}"></div>`);
  const cards = {
    behind: ({ cover }) => block('inset:0;background:#FFF3E0;z-index:0')(addCss('.title, .subtitle { position: relative; z-index: 1; } .handle { z-index: 1; }')(cover)),
    veil: ({ cover }) => block('inset:0;background:rgba(255,255,255,0.3);z-index:5')(cover),
    fade: ({ cover }) => block('inset:0;background:linear-gradient(transparent,rgba(255,255,255,0.5));z-index:5;pointer-events:none')(cover),
    allowed: ({ cover }) => block('left:0;right:0;bottom:180px;height:60px;background:#E27F2E;z-index:5', 'data-allow-overlap')(cover),
    highlight: ({ cover }) => cover.replace('今天就能開始', '<span style="background:#FFE08A">今天就能開始</span>'),
    shadow: ({ cover }) => addCss('.subtitle { color: #fff; text-shadow: 0 2px 6px #000; }')(cover),
    stroke: ({ cover }) => addCss('.subtitle { color: #fff; -webkit-text-stroke: 2px #40444D; }')(cover),
    cliptext: ({ cover }) => addCss('.subtitle { color: transparent; background: linear-gradient(90deg,#E27F2E,#40444D); -webkit-background-clip: text; background-clip: text; }')(cover),
    pale: ({ cover }) => addCss('.subtitle { color: #9AA0A6; }')(cover),
    darkbox: ({ cover }) => addCss('.subtitle { color: #fff; background: #40444D; }')(cover),
    photoback: (s, root) => addCss(`.card { background: url('file://${join(root, 'shot.png')}') center/cover; } .subtitle { color: #9c9c9c; }`)(s.cover),
    vector: ({ image }) => image.replace(/<img src="[^"]*">/, `<img src="data:image/svg+xml,${encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="9"><rect width="16" height="9" fill="#456"/></svg>')}">`),
    exactfit: (s, root) => s.image.replace(/<img src="[^"]*">/, `<img src="${join(root, 'mid.png')}">`),
    words: ({ cover }) => cover.replace('今天就能開始', '標題怎麼下？內文怎麼寫？'),
  };
  const { result, parts } = checkFolder(cards, (root) => writeFileSync(join(root, 'mid.png'), makePng(640, 360)));
  assert.equal(result.status, 0, result.stdout + result.stderr);
  assert.equal(Object.keys(parts).length, Object.keys(cards).length);
  for (const [name, part] of Object.entries(parts)) onlyReminder(part, `none of them (${name})`);
});

test('an export never replaces a picture it did not make', { skip }, () => {
  const { root, out } = setup();
  const shot = readFileSync(join(root, 'shot.png'));
  const fails = (pattern) => {
    const result = run([out]);
    assert.equal(result.status, 1, result.stdout + result.stderr);
    assert.match(result.stdout, pattern);
  };
  try {
    // 同名的圖正被另一張卡使用
    const html = readFileSync(join(out, 'content-image.html'), 'utf8');
    writeFileSync(join(out, 'cover.png'), shot);
    writeFileSync(join(out, 'content-image.html'), html.replace(/src="[^"]*"/, `src="${join(out, 'cover.png')}"`));
    fails(/匯出會寫成 cover\.png，但 content-image\.html 正在用這個檔當圖/);
    assert.deepEqual(readFileSync(join(out, 'cover.png')), shot);
    // 沒有卡片用，但不是這支工具匯出的
    writeFileSync(join(out, 'content-image.html'), html);
    fails(/已經有 cover\.png，不是這支工具匯出的/);
    assert.deepEqual(readFileSync(join(out, 'cover.png')), shot);
    assert.equal(existsSync(join(out, 'content-image.png')), false, '整批都不寫');
    // 移走之後可以匯出，自己匯出的可以一直重跑
    rmSync(join(out, 'cover.png'));
    for (let i = 0; i < 2; i += 1) assert.equal(run([out]).status, 0);
    assert.deepEqual(pngSize(join(out, 'cover.png')), [2160, 2700]);
    // 讀不了的檔、寫不進去的資料夾：一句話說清楚，沒有錯誤堆疊
    chmodSync(join(out, 'cover.png'), 0o000);
    fails(/已經有 cover\.png，而且讀不了（EACCES）/);
    chmodSync(join(out, 'cover.png'), 0o644);
    chmodSync(out, 0o500);
    const locked = run([out]);
    chmodSync(out, 0o700);
    assert.equal(locked.status, 2, locked.stdout + locked.stderr);
    assert.match(locked.stderr, /沒有寫入 .* 的權限/);
    assert.doesNotMatch(locked.stderr, /at .*\.mjs/);
    assert.deepEqual(readdirSync(out).filter((name) => name.endsWith('.tmp')), []);
    // 匯出後被改過，當成使用者的檔
    const edited = Buffer.concat([readFileSync(join(out, 'cover.png')), Buffer.from('edited')]);
    writeFileSync(join(out, 'cover.png'), edited);
    fails(/已經有 cover\.png/);
    assert.deepEqual(readFileSync(join(out, 'cover.png')), edited);
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});
AGENT_LAZYPACK_SOCIAL_CARDS_TESTS_SCREENSHOT_INTEGRATION_TEST_MJS_57E5E39441

# social-cards/tests/spacing-core.test.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/social-cards/tests/spacing-core.test.mjs")"
cat > "{{SYNC_ROOT}}/skills/social-cards/tests/spacing-core.test.mjs" <<'AGENT_LAZYPACK_SOCIAL_CARDS_TESTS_SPACING_CORE_TEST_MJS_DC3B127E79'
// 中英空白共用核心（Node 版）：和各技能 Python 檢查同一張案例表、結果逐項相同；核心用雜湊核對；長而沒有空白的輸入不會卡住。
// 案例表或核心要改時，每個技能的那一份一起改。執行：node --test tests/
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import {
  SP_SHOWN, parseArgs, scanSource, spacingAllowances, spacingAllowed, spacingFix, spacingGaps, spacingGapsInHtml, spacingGapsInText,
  spacingHtmlFix, spacingHtmlScan, spacingListed, spacingLoneFence, spacingProblem, templateColorsLeft, LONE_PLACEHOLDER, lowestContrast,
} from '../scripts/card_checks.mjs';

const SCRIPT = join(dirname(fileURLToPath(import.meta.url)), '..', 'scripts', 'card_checks.mjs');
const CORE_SHA256 = 'eb287d5fd89f09d52ffe8ad97940e2d18ed6b4c426be54e46fa0ee20cd18be4a';
// [輸入, 該列出的片段, 補好空白的結果]
const TEXT_CASES = [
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
];
const HTML_CASES = [
[
"<p>我們用AI做圖</p>",
[
[
1,
"我們用AI做圖"
]
],
"<p>我們用 AI 做圖</p>",
null
],
[
"<p>我們用<b>AI</b>做圖</p>",
[
[
1,
"我們用AI做圖"
]
],
"<p>我們用 <b>AI</b> 做圖</p>",
null
],
[
"<a href=\"x\">Claude Code</a>的設定",
[
[
1,
"Code的設定"
]
],
"<a href=\"x\">Claude Code</a> 的設定",
null
],
[
"<p>我們用<span class=\"hl\">AI</span>做圖</p>",
[
[
1,
"我們用AI做圖"
]
],
"<p>我們用 <span class=\"hl\">AI</span> 做圖</p>",
null
],
[
"<span class=\"num\">01</span>打開設定",
[],
"<span class=\"num\">01</span>打開設定",
null
],
[
"<span>01</span><span>打開設定</span>",
[],
"<span>01</span><span>打開設定</span>",
null
],
[
"<title>用AI做圖</title>",
[
[
1,
"用AI做圖"
]
],
"<title>用 AI 做圖</title>",
null
],
[
"<p>我們用<br>AI做圖</p>",
[
[
1,
"AI做圖"
]
],
"<p>我們用<br>AI 做圖</p>",
null
],
[
"<script>for(i=0;i<n;i++){}</script><p>我們用AI做圖</p><p>第3章</p>",
[
[
1,
"我們用AI做圖"
],
[
1,
"第3章"
]
],
"<script>for(i=0;i<n;i++){}</script><p>我們用 AI 做圖</p><p>第 3 章</p>",
null
],
[
"<script>var s=\"<script>x<\\/script>\";</script><p>我們用AI做圖</p>",
[
[
1,
"我們用AI做圖"
]
],
"<script>var s=\"<script>x<\\/script>\";</script><p>我們用 AI 做圖</p>",
null
],
[
"<style>a>b{color:red}</style><p>第3章</p>",
[
[
1,
"第3章"
]
],
"<style>a>b{color:red}</style><p>第 3 章</p>",
null
],
[
"<textarea>a<b</textarea><p>用AI</p>",
[
[
1,
"用AI"
]
],
"<textarea>a<b</textarea><p>用 AI</p>",
null
],
[
"<p data-verbatim>原文用AI<p>我們用AI做圖<p>第3章",
[
[
1,
"我們用AI做圖"
],
[
1,
"第3章"
]
],
"<p data-verbatim>原文用AI<p>我們用 AI 做圖<p>第 3 章",
null
],
[
"<ul><li data-verbatim>原文AI工具<li>我們用AI做圖</ul><p>第3章</p>",
[
[
1,
"我們用AI做圖"
],
[
1,
"第3章"
]
],
"<ul><li data-verbatim>原文AI工具<li>我們用 AI 做圖</ul><p>第 3 章</p>",
null
],
[
"<p>執行<code>npm</p><p>我們用AI做圖</p>",
[
[
1,
"我們用AI做圖"
]
],
"<p>執行<code>npm</p><p>我們用 AI 做圖</p>",
null
],
[
"<p>H<sub>2O是水</p><p>我們用AI做圖</p>",
[
[
1,
"我們用AI做圖"
]
],
"<p>H<sub>2O是水</p><p>我們用 AI 做圖</p>",
null
],
[
"<p>他說<q>好</p><p>我們用AI做圖</p>",
[
[
1,
"我們用AI做圖"
]
],
"<p>他說<q>好</p><p>我們用 AI 做圖</p>",
null
],
[
"<p>用<code>npm</code>安裝AI工具</p>",
[
[
1,
"安裝AI工具"
]
],
"<p>用<code>npm</code>安裝 AI 工具</p>",
null
],
[
"<pre>用AI</pre><blockquote>用AI</blockquote><q>用AI</q><kbd>用AI</kbd>",
[],
"<pre>用AI</pre><blockquote>用AI</blockquote><q>用AI</q><kbd>用AI</kbd>",
null
],
[
"<div class=\"promo-code\">輸入折扣碼享8折，限AI課程</div>",
[
[
1,
"輸入折扣碼享8折"
],
[
1,
"限AI課程"
]
],
"<div class=\"promo-code\">輸入折扣碼享 8 折，限 AI 課程</div>",
null
],
[
"<section class=\"code-of-conduct\"><p>第3條</p></section>",
[
[
1,
"第3條"
]
],
"<section class=\"code-of-conduct\"><p>第 3 條</p></section>",
null
],
[
"<div class=\"math-note\">第3章說明用AI</div>",
[
[
1,
"第3章說明用AI"
]
],
"<div class=\"math-note\">第 3 章說明用 AI</div>",
null
],
[
"<div class=\"codeblock\">用AI做圖</div>",
[
[
1,
"用AI做圖"
]
],
"<div class=\"codeblock\">用 AI 做圖</div>",
null
],
[
"<div class=\"code\">用AI</div><span class=\"katex\">第3章</span><span class=\"katex-display\">第3章</span><div class=\"hl verbatim\">用AI</div>",
[],
"<div class=\"code\">用AI</div><span class=\"katex\">第3章</span><span class=\"katex-display\">第3章</span><div class=\"hl verbatim\">用AI</div>",
null
],
[
"<p data-verbatim=\"false\">我們用AI做圖</p>",
[
[
1,
"我們用AI做圖"
]
],
"<p data-verbatim=\"false\">我們用 AI 做圖</p>",
null
],
[
"<p title=\"not data-verbatim\">我們用AI做圖</p>",
[
[
1,
"我們用AI做圖"
]
],
"<p title=\"not data-verbatim\">我們用 AI 做圖</p>",
null
],
[
"<h1 data-verbatim>用AI做圖卡</h1>",
[],
"<h1 data-verbatim>用AI做圖卡</h1>",
null
],
[
"<h1 data-spacing-ignore>用AI做圖卡</h1>",
[],
"<h1 data-spacing-ignore>用AI做圖卡</h1>",
null
],
[
"<h1 DATA-SPACING-IGNORE=\"\">用AI做圖卡</h1>",
[],
"<h1 DATA-SPACING-IGNORE=\"\">用AI做圖卡</h1>",
null
],
[
"<p>我們用&#x41;I做圖 第&#51;章</p>",
[
[
1,
"我們用AI做圖"
],
[
1,
"第3章"
]
],
"<p>我們用 &#x41;I 做圖 第 &#51; 章</p>",
null
],
[
"<p>&#29992;AI做圖</p>",
[
[
1,
"用AI做圖"
]
],
"<p>&#29992; AI 做圖</p>",
null
],
[
"<p>若a&lt;b則用AI</p>",
[
[
1,
"若a<b則用AI"
]
],
"<p>若 a&lt;b 則用 AI</p>",
null
],
[
"<p>用&nbsp;AI&nbsp;做圖</p>",
[],
"<p>用&nbsp;AI&nbsp;做圖</p>",
null
],
[
"<html>\n<p>\n第一行沒事\n第二行沒事\n第五行有第3章\n</p>",
[
[
5,
"第五行有第3章"
]
],
"<html>\n<p>\n第一行沒事\n第二行沒事\n第五行有第 3 章\n</p>",
null
],
[
"<p alt=\"用AI\" title=\"第3章\">好</p><img alt=\"用AI\">",
[],
"<p alt=\"用AI\" title=\"第3章\">好</p><img alt=\"用AI\">",
null
],
[
"<p>他說「用AI做圖」很快，我們用AI</p>",
[
[
1,
"我們用AI"
]
],
"<p>他說「用AI做圖」很快，我們用 AI</p>",
null
],
[
"<p>用AI<script>x=1",
[
[
1,
"用AI"
]
],
"<p>用 AI<script>x=1",
[
1,
"script"
]
],
[
"<span class=\"mi\" aria-hidden=\"true\">download</span>下載第3版",
[
[
1,
"下載第3版"
]
],
"<span class=\"mi\" aria-hidden=\"true\">download</span>下載第 3 版",
null
],
[
"<span aria-hidden=\"false\">第3章</span>",
[
[
1,
"第3章"
]
],
"<span aria-hidden=\"false\">第 3 章</span>",
null
],
[
"<a href=\"#s0\"><span class=\"tn\">00</span>總覽</a>\n  <a href=\"#s1\"><span class=\"tn\">01</span>綱要瀏覽</a>",
[],
"<a href=\"#s0\"><span class=\"tn\">00</span>總覽</a>\n  <a href=\"#s1\"><span class=\"tn\">01</span>綱要瀏覽</a>",
null
],
[
"<span>01</span>打開設定",
[
[
1,
"01打開設定"
]
],
"<span>01</span> 打開設定",
null
],
[
"<li><span class=\"num\">1</span><span>同一客戶</span></li>",
[],
"<li><span class=\"num\">1</span><span>同一客戶</span></li>",
null
],
[
"<h2><span class=\"no\">2.</span>第二步用AI</h2>",
[
[
1,
"第二步用AI"
]
],
"<h2><span class=\"no\">2.</span>第二步用 AI</h2>",
null
],
[
"<p>共 <span class=\"big\">120</span>張</p>",
[
[
1,
"120張"
]
],
"<p>共 <span class=\"big\">120</span> 張</p>",
null
],
[
"<p><strong>3</strong>個月內完成</p>",
[
[
1,
"3個月內完成"
]
],
"<p><strong>3</strong> 個月內完成</p>",
null
],
[
"<p><b>AI</b>工具很好用</p>",
[
[
1,
"AI工具很好用"
]
],
"<p><b>AI</b> 工具很好用</p>",
null
],
[
"<p>共<a><span class=\"n\">3</span>堂課</a></p>",
[
[
1,
"共3堂課"
]
],
"<p>共 <a><span class=\"n\">3</span> 堂課</a></p>",
null
],
[
"<div><span class=\"tag\">AI</span><span class=\"tag\">工具</span><span class=\"tag\">GPT</span><span class=\"tag\">課程</span></div>",
[],
"<div><span class=\"tag\">AI</span><span class=\"tag\">工具</span><span class=\"tag\">GPT</span><span class=\"tag\">課程</span></div>",
null
],
[
"<p>第<span>3</span><span>章</span></p>",
[
[
1,
"第3章"
]
],
"<p>第 <span>3</span><span> 章</span></p>",
null
],
[
"<p>我們用<b>AI</b><i>工具</i></p>",
[
[
1,
"我們用AI工具"
]
],
"<p>我們用 <b>AI</b><i> 工具</i></p>",
null
],
[
"<li>&gt; 共3堂</li>",
[
[
1,
"共3堂"
]
],
"<li>&gt; 共 3 堂</li>",
null
],
[
"<p>首頁\n> 課程用AI做圖</p>",
[
[
2,
"課程用AI做圖"
]
],
"<p>首頁\n> 課程用 AI 做圖</p>",
null
],
[
"<p>看 https://example.com/第3章 的說明，<a href=\"https://example.com/第3章\">第3章</a></p>",
[
[
1,
"第3章"
]
],
"<p>看 https://example.com/第3章 的說明，<a href=\"https://example.com/第3章\">第 3 章</a></p>",
null
],
[
"<p>標籤 #第3週 與 [[第3章筆記]]</p>",
[],
"<p>標籤 #第3週 與 [[第3章筆記]]</p>",
null
],
[
"<p>附件2.pdf請查收，見 素材/第3週/圖1.png</p>",
[],
"<p>附件2.pdf請查收，見 素材/第3週/圖1.png</p>",
null
],
[
"<body data-spacing-ignore><p>共3堂</p></body>",
[],
"<body data-spacing-ignore><p>共3堂</p></body>",
null
],
[
"<p data-spacing-ignore=\"x\">共3堂</p><p>第3章</p>",
[
[
1,
"第3章"
]
],
"<p data-spacing-ignore=\"x\">共3堂</p><p>第 3 章</p>",
null
]
];
// 長而沒有空白的輸入：以前會平方級變慢的樣式
const LONG_TEXT = ['a', '中', 'a.', '_', '{', '\\(', '中a', '「', '$', '#a', 'a@', '中.md', 'a*中', '/',
  '[a](', ' #中a', '../中a/', 'www.a(中', '[中](a)b', '\n```'];
const LONG_HTML = ['<a ', '<a "', '<li>x', '<b>', '<', '&#x41;', '<p class="a b" data-x>中a', '<span class="n">1</span>中', '<b>中</b>a'];
const LIMITS = [[50_000, 200], [2_000_000, 2000]];

const fastest = (call, arg, tries = 3) => {
  let best = Infinity;
  for (let i = 0; i < tries && best >= 50; i += 1) {
    const started = performance.now();
    call(arg);
    best = Math.min(best, performance.now() - started);
  }
  return best;
};
const long = (unit, size) => unit.repeat(Math.ceil(size / unit.length)).slice(0, size);

test('核心和共用的那一份逐字相同', () => {
  const source = readFileSync(SCRIPT, 'utf8');
  const [begin, end] = ['// ==== spacing-core begin ====', '// ==== spacing-core end ===='];
  const block = source.slice(source.indexOf(begin), source.indexOf(end) + end.length);
  assert.equal(createHash('sha256').update(block, 'utf8').digest('hex'), CORE_SHA256,
    'spacing-core 改過了；要改就連同 Python 各技能的那一份一起改，並更新這個雜湊');
});

test('文字案例表：結論、片段與補好的結果都和 Python 各支相同', () => {
  for (const [text, pieces, fixed] of TEXT_CASES) {
    assert.deepEqual(spacingGaps(text).map((gap) => gap[1]), pieces, text);
    assert.deepEqual(spacingGapsInText(text), pieces, text);
    const result = spacingFix(text);
    assert.equal(result.text, fixed, text);
    assert.equal(result.count, fixed.length - text.length, text);
    assert.deepEqual(spacingGaps(fixed), [], `補完再查要是 0 處：${fixed}`);
    assert.equal(fixed.replaceAll(' ', ''), text.replaceAll(' ', ''), '只能多出半形空白');
  }
});

test('HTML 案例表：行號、片段、補好的結果與沒關上的元素都相同', () => {
  for (const [source, gaps, fixed, unclosed] of HTML_CASES) {
    const scan = spacingHtmlScan(source);
    assert.deepEqual(scan.gaps.map((gap) => [gap.line, gap.text]), gaps, source);
    assert.deepEqual(scan.unclosed ? [scan.unclosed.line, scan.unclosed.name] : null, unclosed, source);
    assert.deepEqual(spacingHtmlFix(source), { html: fixed, count: scan.cuts.length }, source);
    assert.deepEqual(spacingHtmlScan(fixed).gaps, [], `補完再查要是 0 處：${fixed}`);
    assert.equal(fixed.replaceAll(' ', ''), source.replaceAll(' ', ''), '只能多出半形空白');
  }
});

test('F4 <script> 裡的 i<n 不會吃掉後面整份；沒寫結束標籤的 <p>、<li> 與略過中的元素會收掉', () => {
  assert.equal(spacingGapsInHtml('<script>for(i=0;i<n;i++){}</script><p>我們用AI做圖</p><p>第3章</p>').length, 2);
  assert.equal(spacingGapsInHtml('<script>el.innerHTML=`<b>${x}</b>`;if(a<b)c();</script><p>我們用AI做圖</p>').length, 1);
  assert.equal(spacingGapsInHtml('<p data-verbatim>原文用AI<p>我們用AI做圖<p>第3章').length, 2);
  assert.equal(spacingGapsInHtml('<p>執行<code>npm</p><p>我們用AI做圖</p>').length, 1);
  const open = scanSource('<p>好</p><script>var a = 1;');
  assert.ok(open.warnings.some((line) => /第 1 行的 <script> 沒有結束標籤/.test(line)), '後半沒檢查要說一聲');
});

test('F8 日期、#標籤與 @帳號後面的字、兩個價錢中間的字都要報', () => {
  assert.deepEqual(spacingGapsInText('報名到3/31止，1/15開課，24/7客服'), ['報名到3/31止', '1/15開課', '24/7客服']);
  assert.deepEqual(spacingGapsInText('排名#1的AI工具用AI做圖'), ['排名#1的AI工具用AI做'], 'N5：#1 是排名，不是標籤');
  assert.deepEqual(spacingGapsInText('#AI工具用AI做圖第3章都沒空白'), [], 'N1：#標籤整個本體連同裡面的中文都不算');
  assert.deepEqual(spacingGapsInText('追蹤@arry老師用AI'), ['老師用AI']);
  assert.deepEqual(spacingGapsInText('原價$3000的AI課，早鳥$2000起'), ['價$3000的AI課', '鳥$2000起']);
});

test('F11 F12 F13 class 與 data-verbatim 只認完整名稱、數字字元參照會解、行號是交界所在行', () => {
  assert.equal(spacingGapsInHtml('<div class="promo-code">輸入折扣碼享8折，限AI課程</div>').length, 2);
  assert.equal(spacingGapsInHtml('<p data-verbatim="false">我們用AI做圖</p>').length, 1);
  assert.equal(spacingGapsInHtml('<p title="not data-verbatim">我們用AI做圖</p>').length, 1);
  assert.deepEqual(spacingGapsInHtml('<h1 data-spacing-ignore>用AI做圖卡</h1><h1 data-verbatim>用AI做圖卡</h1>'), [], '兩個標記名稱都認');
  assert.deepEqual(spacingGapsInHtml('<p>我們用&#x41;I做圖</p>'), [{ line: 1, text: '我們用AI做圖' }]);
  assert.deepEqual(spacingGapsInHtml('<html>\n<p>\n第一行沒事\n第二行沒事\n第五行有第3章\n</p>'), [{ line: 5, text: '第五行有第3章' }]);
});

test('F14 片段不切在表情符號這類代理對中間', () => {
  for (const text of ['👍👍👍字用AI', '用AI字👍👍👍👍👍', '👍👍字用AI做👍👍👍']) {
    for (const piece of spacingGapsInText(text)) {
      assert.ok(!/^[\udc00-\udfff]/.test(piece) && !/[\ud800-\udbff]$/.test(piece), JSON.stringify(piece));
      assert.ok(piece.isWellFormed?.() ?? true, JSON.stringify(piece));
    }
  }
  assert.deepEqual(spacingGapsInText('👍👍👍字用AI'), ['👍👍字用AI']);
});

test('全形英數照半形判斷，訊息用原文', () => {
  assert.deepEqual(spacingGapsInText('共３堂ＡＩ課'), ['共３堂ＡＩ課']);
});

test('長而沒有空白的輸入：50 KB 0.2 秒內、2 MB 2 秒內（核心與整支檢查的入口 scanSource）', () => {
  for (const [size, limit] of LIMITS) {
    for (const unit of LONG_TEXT) {
      const text = long(unit, size);
      assert.ok(fastest(spacingGaps, text) < limit, `text ${unit} ${size}`);
      assert.ok(fastest(spacingFix, text) < limit, `fix ${unit} ${size}`);
      assert.ok(fastest(spacingHtmlScan, `<p>${text}</p>`) < limit, `html ${unit} ${size}`);
      assert.ok(fastest(scanSource, `<p>${text}</p>`) < limit, `scanSource ${unit} ${size}`);
    }
    for (const unit of LONG_HTML) {
      assert.ok(fastest(spacingHtmlScan, long(unit, size)) < limit, `html ${unit} ${size}`);
      assert.ok(fastest(scanSource, long(unit, size)) < limit, `scanSource ${unit} ${size}`);
    }
  }
});

test('還有緊貼處就擋匯出；最多列 30 處，其餘寫還有 N 處', () => {
  const { problems } = scanSource('<div class="card"><h1>用AI做圖卡</h1><p>共3步驟</p></div>');
  assert.equal(problems.length, 1);
  assert.match(problems[0], /2 處/);
  assert.match(problems[0], /--fix-spacing/);
  assert.match(problems[0], /data-verbatim 或 data-spacing-ignore/);
  assert.match(problems[0], /--allow-spacing 片段 理由/);
  const many = Array.from({ length: SP_SHOWN + 5 }, (_, n) => `<p>第${n}章</p>`).join('\n');
  const line = scanSource(many).problems[0];
  assert.match(line, /35 處/);
  assert.ok(line.includes(`第 ${SP_SHOWN} 行「第${SP_SHOWN - 1}章」`) && !line.includes(`第 ${SP_SHOWN + 1} 行`));
  assert.match(line, /…還有 5 處/);
  assert.ok(!spacingListed(['a', 'b']).includes('還有'));
  assert.match(spacingProblem(['甲A']), /1 處：「甲A」/);
});

test('補空白：只動文字節點，標籤、屬性、程式碼、標了原文的元素與引號裡的原話不動；補完再查是 0', () => {
  const source = '<div class="card" title="用AI"><h1 data-verbatim>使用者給的AI標題</h1>\n'
    + '<p class="用AI">我們用<b class="k">AI</b>做圖，他說「用AI很快」</p><code>用AI</code>\n'
    + '<script>var s = "用AI";</script><style>.a::after{content:"第3章"}</style><!-- 用AI --><p>共3步，見https://example.com/a說明</p></div>';
  const fixed = spacingHtmlFix(source);
  assert.equal(fixed.count, 4);
  assert.equal(fixed.html, source.replace('我們用<b class="k">AI</b>做圖', '我們用 <b class="k">AI</b> 做圖').replace('共3步', '共 3 步'));
  assert.deepEqual(scanSource(fixed.html).problems, []);
  assert.deepEqual(spacingHtmlFix(fixed.html), { html: fixed.html, count: 0 }, '再補一次不會多加');
});

test('放行：帶理由的片段不擋也不補；片段或理由是空的不放行', () => {
  const page = '<h1>iPhone15發表會</h1><p>第3章</p>';
  assert.equal(scanSource(page).problems.length, 1);
  const allowed = scanSource(page, { allowSpacing: ['iPhone15發表會'] }).problems;
  assert.ok(allowed[0].includes('1 處') && allowed[0].includes('第3章') && !allowed[0].includes('iPhone'));
  assert.equal(spacingHtmlFix(page, ['iPhone15發表會']).html, '<h1>iPhone15發表會</h1><p>第 3 章</p>');
  const good = parseArgs(['out', '--fix-spacing', '--allow-spacing', 'iPhone15發表會', '活動正式名稱']);
  assert.deepEqual(good.errors, []);
  assert.ok(good.fixSpacing);
  assert.deepEqual(good.allowSpacing, ['iPhone15發表會']);
  for (const argv of [['out', '--allow-spacing', '用AI', ''], ['out', '--allow-spacing', '用AI', '  '], ['out', '--allow-spacing', '', '理由'], ['out', '--allow-spacing', '用AI']]) {
    const bad = parseArgs(argv);
    assert.ok(bad.errors.length + bad.allowErrors.length, JSON.stringify(argv));
    assert.deepEqual(bad.allowSpacing, []);
  }
  assert.deepEqual(parseArgs(['out', '--allow-spacing', '用AI', '']).errors, [], 'N12：空理由不是用法錯誤（結束碼 1，和其他技能一致）');
  assert.equal(parseArgs(['out', '--allow-spacing', '用AI', '']).allowErrors.length, 1);
  assert.deepEqual(spacingAllowances([['甲A', '客戶指定寫法'], ['乙B', '']]).fine, ['甲A']);
});

test('N1 含中文的網址、路徑與標籤不擋，--fix-spacing 也不會把它們拆開', () => {
  const card = '<p>看 https://example.com/第3章 與 ~/Documents/第3章/a.txt，標籤 #第3週 ，網站 www.example.com/第3章 ，'
    + '<a href="https://example.com/第3頁">說明</a>，共3步</p>';
  assert.deepEqual(spacingGapsInHtml(card), [{ line: 1, text: '共3步' }]);
  assert.equal(spacingHtmlFix(card).html, card.replace('共3步', '共 3 步'));
  for (const text of ['<https://example.com/第3章>', '![圖](../素材/第3週/)', '[[第3章筆記]]', '#第3週']) {
    assert.deepEqual(spacingGapsInText(text), [], text);
    assert.equal(spacingFix(text).text, text);
  }
  for (const text of ['用AI/ML工具', '報名到3/31止', '1.AI工具很好用', 'Mr.Wang說好', '用pull/push模式', '我們用AI寫.NET程式',
    '用[Claude](https://claude.ai)做圖']) assert.ok(spacingGapsInText(text).length, `N5 ${text}`);
});

test('N2 N7 N12 開頭的編號徽章不算緊貼；緊貼在字後面的兩個行內元素兩側都補；行首的 > 不是引用行', () => {
  assert.deepEqual(spacingGapsInHtml('<a href="#s0"><span class="tn">00</span>總覽</a>'), []);
  assert.deepEqual(spacingGapsInHtml('<li><span class="num">1</span><span>同一客戶</span></li>'), []);
  assert.equal(spacingGapsInHtml('<p><span>01</span>打開設定</p>').length, 1, '沒有 class 的不是徽章');
  assert.equal(spacingHtmlFix('<p>第<span>3</span><span>章</span></p>').html, '<p>第 <span>3</span><span> 章</span></p>');
  assert.equal(spacingGapsInHtml('<li>&gt; 共3堂</li>').length, 1);
});

test('N3 片段本身沒有緊貼處就不放行；只放行片段裡面的交界，並說放行幾處、在哪一行', () => {
  const { fine, wrong } = spacingAllowances([['AI', '英文縮寫照寫'], ['3', '數字照原樣'], ['用AI', '使用者的原話']]);
  assert.deepEqual(fine, ['用AI']);
  assert.equal(wrong.length, 2);
  assert.match(wrong[0], /太短/);
  const used = [];
  const page = '<p>我們用AI做圖</p>\n<p>第二行也用AI做圖，13頁</p>';
  assert.equal(scanSource(page, { allowSpacing: ['用AI'], used }).problems[0].includes('3 處'), true, '片段邊上的「I做」與別處的「13頁」照報');
  assert.deepEqual(used, [[0, 1], [0, 2]]);
  assert.deepEqual(spacingAllowed(['用AI', '第3章'], used), [['用AI', 2, '第 1、2 行'], ['第3章', 0, '']]);
  assert.equal(scanSource(page, { allowSpacing: ['AI'] }).problems[0].includes('3 處'), true, '只寫 AI 放不掉任何一處');
  const args = parseArgs(['out', '--allow-spacing', 'AI', '縮寫', '--allow-spacing', '用AI做', '講者的原話']);
  assert.deepEqual([args.allowSpacing, args.allowReasons, args.allowErrors.length], [['用AI做'], ['講者的原話'], 1]);
});

test('N6 落單的 ``` 不當程式碼', () => {
  assert.equal(spacingLoneFence('第一段\n```\n第二段用AI'), 2);
  assert.equal(spacingLoneFence('```\n用AI\n```\n好'), 0);
  assert.deepEqual(spacingGapsInText('第一段\n```\n第二段用AI'), ['第二段用AI']);
});

test('--fix-spacing 寫回的檔只多出半形空白', () => {
  const dir = mkdtempSync(join(tmpdir(), 'social-cards-spacing-'));
  const file = join(dir, 'card.html');
  const before = '<div class="card">\r\n<h1>用AI做圖卡</h1>\t<p data-spacing-ignore>原文AI</p>\r\n</div>\n';
  writeFileSync(file, before);
  const fixed = spacingHtmlFix(readFileSync(file, 'utf8'));
  writeFileSync(file, fixed.html);
  assert.equal(readFileSync(file, 'utf8'), before.replace('用AI做圖卡', '用 AI 做圖卡'));
});

test('F15 預設色也認帶透明度的色碼與 rgb()／rgba()；佔位字多認幾種；不透明漸層就是底', () => {
  for (const css of ['color: rgb(226,127,46)', 'color: rgb(226 127 46 / 50%)', 'color:#E27F2E80', 'color:#e27f2eff', 'background: rgba(226, 127, 46, 0.5)']) {
    assert.deepEqual(templateColorsLeft(`<style>.t{${css}}</style>`), ['orange-light #E27F2E'], css);
  }
  assert.deepEqual(templateColorsLeft('<style>.t{background:rgba(74,184,151,0.5)}</style>'), ['blue-dark #4AB897'], '只換掉色碼、光暈還是範本色');
  assert.deepEqual(templateColorsLeft('<style>.t{color:#E27F2E9;background:rgb(226,127,461)}</style>'), [], '別的顏色不算');
  for (const words of ['小標題', '大標題', '標題一', '標題1', '標題文字', '請輸入標題', 'YourTitle', 'Heading1', 'Loremipsum', '【標題】', '標題', 'bodytext']) {
    assert.ok(LONE_PLACEHOLDER.test(words), words);
  }
  for (const words of ['標題怎麼下', '內文排版三原則', 'Title Case 寫法', '大標題要短']) assert.ok(!LONE_PLACEHOLDER.test(words.replace(/\s+/g, '')), words);
  const dark = [10, 20, 40, 1];
  assert.ok(lowestContrast({ color: dark, layers: [{ stops: [dark, [12, 24, 48, 1]] }, { color: [255, 255, 255, 1] }] }) < 1.3, '深色字在同色不透明漸層上');
  assert.ok(lowestContrast({ color: dark, layers: [{ stops: [[10, 20, 40, 0.2]] }, { color: [255, 255, 255, 1] }] }) > 5, '半透明漸層仍看底下的實色');
});
AGENT_LAZYPACK_SOCIAL_CARDS_TESTS_SPACING_CORE_TEST_MJS_DC3B127E79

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
  printf '%s\n' "social-cards：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "social-cards：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "social-cards：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "social-cards：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/social-cards/SKILL.md" && echo "social-cards installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
