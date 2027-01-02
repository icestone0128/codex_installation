# 55-Report Page Skill 安裝

> 2026-10-17 建立。依外部教材描述的「一頁報告」能力，以自己的話重寫成 Codex／Claude／AntiGravity 三 Agent 共用的 `report-page`；
> HTML 範本、本機存檔伺服器與規格檢查腳本都是本 repo 自行撰寫，不含任何第三方品牌頁尾。
> 2026-12-12 起（0.2.0）改字功能與存檔伺服器整份重寫成「修字模式」：點一段文字開小框改字，頁面結構不可編輯；伺服器改用新的寫回方式、預設埠與歷史資料夾。舊版留下的 `.bak/` 資料夾不會再被使用，可自行移到垃圾桶。
> 同日 0.3.0 重新設計技能說明的骨架：以「一頁回答三個問題」與「球在誰手上」取代原本的兩種模式與狀態用語，頁型改為挑選頁、交接頁、釐清頁。
> 同日 0.3.1：`check_report.py` 會擋下被切壞的檔（標籤沒關、沒有內文、頁內程式語法錯）；存檔伺服器支援影音拖曳播放；修字輸入框字級不小於 16px（避免手機對焦時放大）；瀏覽器測試多了 Firefox 與手機尺寸兩組。
> 同日 0.3.2：存檔伺服器改成分塊送檔並支援 `ETag`／`If-Range`；`check_report.py` 多查頁內連結（目錄指到不存在的章節會擋下）、module 指令碼與寫在函式外的 `return`。

## 這個 Item 解決什麼

Agent 查完資料或做完一輪工作後，交回來的常常是一長段照時間順序寫的文字：結論在最後，要你做什麼得自己找。

本 Item 安裝 `report-page`：把這類結果排成一頁單檔 HTML，由上到下固定回答三個問題——現在怎樣、憑什麼這樣說、接下來誰動。每個項目都標「球在誰手上」（`球在你`、`球在我`、`已落地`、`不做`），等你處理的排最前面。依你看完要做的事分三種頁型：

- **挑選頁**（你要選一個）：建議與理由 → 方案並排，每個都有真的樣本與代價 → 選了之後的第一步與可複製的成品。
- **交接頁**（你要驗收）：當初每條要求各標球在誰 → 先講沒達成與只有你驗得了的，再講達成的怎麼驗、走過的彎路 → 怎麼退回、剩下的事。
- **釐清頁**（你要掌握現況）：查到什麼、哪些確定哪些還不確定 → 來源與互相矛盾的說法 → 要不要行動。

## 這個 Item 不解決什麼

| 需求 | 用哪個 |
| :-- | :-- |
| 看完不用做任何事、也沒有東西要並排比 | 直接在對話回答 |
| 成品本身是要拿去用的文字（稿子、信、步驟） | 寫成 `.md` |
| 要上線給大眾看的頁面、要上台講的簡報 | Item 15 `landing-page`、Item 19 `soil-html-deck` |

## 前置條件

- 已完成 README 設定表，知道 `{{SYNC_ROOT}}` 位置。
- Python 3（檢查腳本與本機存檔伺服器只用標準函式庫）。修字模式的瀏覽器行為測試另外需要 Playwright（Python 套件與瀏覽器）；沒有時那組測試顯示 skipped，不影響使用。
- 一個瀏覽器；選配：Playwright 或 Agent 內建瀏覽器，用來自動截圖檢查深淺色與窄螢幕。

## 安裝方式

複製文末「內建 Skill 完整安裝內容」的整段腳本執行。package 只寫入共用主版本，Item 16 與 chezmoi 負責三個 Agent 的原生入口。

## 安裝後的第一次試跑

1. 檢查範本本身：

   ```bash
   python3 "{{SYNC_ROOT}}/skills/report-page/scripts/check_report.py" \
     "{{SYNC_ROOT}}/skills/report-page/assets/report-shell.html"
   ```

   應輸出 `OK`。

2. 對 Agent 說「把這次做的事整理成一頁給我驗收」，確認它：做的是交接頁、每條要求都標了球在誰、`球在你` 的排最前面、有「走過的彎路」與退回方法、跑過檢查腳本；對話裡只回檔案位置、`球在你` 的項目與它接下來會做的事。

3. 報告右上角的 ✎ 是修字模式（窄螢幕時在畫面底部）：點在字上就能改，改完按「存檔」（或 ⌘S／Ctrl+S）。需要寫回原檔時，Agent 會替你執行：

   ```bash
   python3 "{{SYNC_ROOT}}/skills/report-page/scripts/serve_report.py" "<報告所在資料夾>"
   ```

   它只聽 `127.0.0.1`（預設埠 8642），只覆蓋資料夾內已經存在的 `.html`，覆蓋前把上一版放進 `_history/`（檔名帶子資料夾與時間，同一秒存兩次也不會互相覆蓋）；只接受這個伺服器自己的頁面送來的寫回請求，別的網站寫不進來；`_history/`、點開頭的檔案與通往它們的連結都不對外提供。埠被占用時加 `--port <別的埠>`。

## 驗證

- `check_report.py` 沒有 FAIL（外部資源、base64 影音、`palt`、深色 token 三處、切換鈕、`<title>`、viewport）。
- 淺色與深色、375px 與桌面寬度都沒有整頁橫向捲動。
- 只看不用捲動的那一屏，答得出「現在怎樣、要我做什麼」；把折疊區全部關上，答案不會變。
- 新對話輸入 `$report-page` 或「整理成一頁給我看」能正確觸發。
- 改過範本或伺服器時：在技能資料夾跑 `python-tools-python -m unittest discover -s tests`，瀏覽器行為測試不可以是 skipped。

## 踩坑修正

- **直接雙擊開啟時存檔是下載一份新檔**，不會覆蓋原檔；要寫回原檔用 `serve_report.py` 開。
- **修字模式只改字**：要刪掉整段、改結構或改程式碼區，交給 Agent。
- **畫關係圖用手寫 SVG**，不用要另外載入程式庫的圖表語法：檔案會變得很大，或者變成要連網才看得到。
- **不要開 `font-feature-settings: "palt"`**：全形標點會被壓窄。
- **`_history/` 不是報告的一部分**：它是修字存檔留下的舊版，把報告資料夾交給別人時不要帶上。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`report-page`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- report-page ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "report-page：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "report-page：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/report-page"
lazypack_backup=""
lazypack_shipped='SKILL.md
agents/openai.yaml
assets/report-shell.html
references/visual-patterns.md
scripts/check_report.py
scripts/serve_report.py
tests/test_check_report.py
tests/test_fix7.py
tests/test_fix_mode_browser.py
tests/test_serve_report.py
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
    printf '%s\n' "report-page：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/report-page.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "report-page：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/report-page.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "report-page：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "report-page：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "report-page：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/report-page"
# report-page/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/report-page/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/report-page/SKILL.md" <<'AGENT_LAZYPACK_REPORT_PAGE_SKILL_MD_0E95F5A366'
---
name: report-page
description: "觸發：整理成一頁給我看、幫我比較方案、交代這次做了什麼、要我拍板。輸出單檔離線 HTML。"
metadata:
  short-description: 把要人決定或驗收的事排成一頁離線 HTML
  version: "0.3.15"
  last-updated: "2027-01-02"
---

# 一頁報告（report-page）

一頁報告只有一個用途：讓讀的人**做出下一步**——選一個、點頭驗收，或確認現況後放心不管。它不是把做過的事留檔，所以每一塊內容都要過同一個問題：「拿掉這塊，讀者的下一步會不會變？」不會變的，收起來或刪掉。

成品是單一 HTML 檔，雙擊就開，不靠伺服器也不靠網路。

## 個人風格優先序

- 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
- 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。
- 頁面上自己寫的文字先套使用者的寫作風格檔（全域規則〈個人風格優先序〉指到的那一份，存在時用到才讀）：有對應場合就照那一段，沒有就只用它的共同底層；沒有這份檔就跳過。使用者逐字給的原文、引文與數字不改。
- 頁面上的字，中文和英文、數字之間留一個半形空白（「改了 3 個檔」「用 Claude Code 跑過」），全形標點旁邊不留；程式碼、指令、檔名、網址照原樣，照抄的原文放 `<blockquote>` 或在元素加 `data-verbatim`。`check_report.py` 看到漏掉的就是 FAIL（逐處列行號）：自己寫的字用 `--fix-spacing` 補上（只在文字裡插入空白）；使用者給的原文不改，在元素加 `data-verbatim`（或 `data-spacing-ignore`）（檢查會列出標了幾個、在第幾行；標在 `<html>`、`<body>`、`<main>` 或包住大半頁文字的外層會擋）；確定要照原樣留的用 `--allow-spacing 片段 理由` 放行（片段照 FAIL 那一行列出的寫，只寫「AI」這種太短的不放行；理由至少 4 個字、不收 `TODO`、`同上` 這類佔位詞；每個檔放行幾處會印出來）。網址、連結目標、`#標籤` 與路徑連同裡面的中文不算也不補；開頭的編號徽章不算緊貼。

## 先判斷要不要做成一頁

問自己兩件事，兩個都是「沒有」就不要做：

1. **讀者看完要做什麼嗎？**（選、驗收、確認、補資料）
2. **有東西要並排看才看得出差別嗎？**（方案、前後、數字、樣子）

| 情況 | 改做什麼 |
| :-- | :-- |
| 成品要上線給大眾看，或要上台講 | `landing-page`、`soil-html-deck` 等對應 skill |
| 成品本身就是要拿去用的文字，讀者會複製、轉貼或照著做 | 寫成 `.md` |
| 兩個問題都是「沒有」 | 直接在對話回答 |

## 開工前要拿到的四樣

- **讀者的下一步**：一句話寫得出「看完這頁，你要＿＿」。寫不出來就先問，不要邊做邊猜。
- **證據**：每個數字怎麼來的、每個說法的來源連結。沒有出處的數字不進頁面，寫「還沒量」比寫一個估的好。價格、開放範圍、版本、規定這類過一陣子會變的外部事實，旁邊寫查證日期；自己數的盤點數字（幾個檔、幾則筆記）寫盤點日與怎麼數的（寫法見 `references/visual-patterns.md`〈二、數字怎麼來〉）。
- **讀者是誰**：預設是要為這件事的結果負責、沒跟著過程、只有幾分鐘的人。
- **檔案放哪**：見〈回覆與檔案〉。

## 骨架：一頁回答三個問題

不管哪種頁，由上到下都是這三個問題，順序不換：

1. **現在怎樣**：一句結論，加上每個項目「球在誰手上」。
2. **憑什麼這樣說**：並排的方案或前後對照、量出來的數字、驗過的方法。
3. **接下來誰動**：要讀者做的事、Agent 接著會做的事、出問題怎麼退回、可以直接拿去用的成品。

### 球在誰手上

每個項目只標一種，讀者掃一眼就知道哪幾項在等他：

| 標記 | 意思 | 寫的時候要附 |
| :-- | :-- | :-- |
| `球在你` | 等讀者決定、提供東西，或只有他驗得了；他不動就卡住 | 要他做的是什麼、不做會卡住什麼（選項的比較放 ② 或 ③，這裡不重貼） |
| `球在我` | Agent 會接著做，讀者不用管 | 做到哪、下一步、**什麼條件成立時回報**（不知道時間就不寫時間） |
| `已落地` | 做完而且驗過 | 怎麼驗的、驗的範圍多大 |
| `不做` | 這次放掉 | 為什麼，什麼情況下會再撿回來 |

標記時最常遇到的四種為難：

- **做完但還沒驗**：不是 `已落地`。Agent 自己驗得了的標 `球在我` 並寫還差哪個驗證；只有讀者驗得了的（要實體裝置、要他的帳號、要他的眼睛判斷）標 `球在你`，寫「請你確認＿＿，確認前這項不算落地」。
- **一項只做到一部分**：拆成兩項各標各的（「84 篇裡的 81 篇」`已落地`、「剩下 3 篇」`球在你`），不要用一個標記蓋過去。
- **驗過但範圍有限**（只量一次、只看幾筆）：可以標 `已落地`，但範圍要寫在同一格的最前面，不放句尾；範圍小到不足以代表原本的要求時，降成 `球在我` 或 `球在你`。
- **寫 `球在我` 等於答應後續工作**：頁面上寫了「我會接著做＿＿」，就要真的排進接下來的事，並在對話回覆裡再講一次。

`球在你` 的項目一律排最前面。

### 三種頁型

看讀者的下一步是哪一種，照那一欄由上到下排。

| | 挑選頁（讀者要選一個） | 交接頁（讀者要驗收） | 釐清頁（讀者要掌握現況） |
| :-- | :-- | :-- | :-- |
| ① 現在怎樣 | 建議選哪個與一句理由；要他決定的事列成 `球在你` | 一句話講整體結果；把當初每一條要求列出來各標球在誰 | 一句話講查到什麼；把發現分成「確定的」與「還不確定的」兩堆 |
| ② 憑什麼 | 方案並排：每個都放真的樣本或數字，每個都寫代價；「維持現況」也是一個方案，同樣寫代價 | 依「讀者該多不放心」由高到低排：**沒達成的與只有讀者驗得了的** → 走過的彎路 → 達成的各自怎麼驗 | 每個發現的來源；互相矛盾的說法並排，不替讀者抹平 |
| ③ 誰動 | 選了之後第一步是什麼；可直接複製的設定、指令或文字 | 剩下的事各標球在誰；不滿意時怎麼退回、退回會失去什麼 | 要不要行動；出現什麼訊號時該再回來看 |

- **挑選頁的候選是封面、縮圖、標題這類成品時**，不只把候選彼此並排：放進它實際會出現的地方（平台清單、搜尋結果、排行榜）的模擬裡，和同類的既有東西排在一起比。做法與何時用見 `references/visual-patterns.md`〈放進實際出現的地方比〉。
- **交接頁壞消息先講。** 讀者驗收時最需要知道的是「哪裡不能信」，把它排在成果前面，他才知道後面的成果要看多細。整體的前後數字放 ① 的結論句，不另開一段。
- **走過的彎路**是交接頁必有的一段：過程中做壞又修好的事。每件回答讀者真正擔心的三件事——哪一批成果受過影響、那一批現在是什麼狀態（附確認方法）、同類問題之後會在哪一步被攔下。一件都沒有就寫「沒有」，不要整段省略。
- **釐清頁的標記**只用在「要不要行動」那幾項；發現本身用兩個小標「確定的」「還不確定的」各接一份清單，每條後面附來源，不硬套球在誰。
- 一頁混了兩種（例如交接時順便請讀者選下一階段），以讀者**最先要做的那件事**決定頁型，另一種縮成 ③ 裡的一段。

## 讀多久看到什麼

把內容照「讀者願意停多久」分三層，不照你做事的順序排。

- **30 秒（不用捲動）**：結論句、`球在你` 的項目、一個一眼看得出差別的數字或圖。只看這一屏就能回答「要我做什麼」。項目多到表格塞不進第一屏時（交接頁常見，窄螢幕更是），結論句下面先用清單列出 `球在你` 的幾項，完整的表往下放；關鍵數字直接寫進結論句。
- **3 分鐘（往下捲）**：②的並排與證據、③的下一步。全部攤開，不折。
- **要查才看（原生 `<details>` 折起來）**：量測過程、原始資料、指令輸出、除錯經過、程式與設定全文。

**折疊測試**：把所有折疊區關上，三個問題的答案都不能變——①每一項球在誰、②結論站不站得住、③誰要做什麼。答案會跟著變的內容就留在外面。最常被錯折的是「還沒驗的地方」「要讀者付出的東西」與「做了就回不去的動作」。折疊區的標題直接講裡面是哪一種佐證（例如「三次量測的原始數字」）。

**用讀者的話寫**：先寫他看得到的結果，名詞放後面當補充，例如「每天半夜自動整理一次（排程）」。講白話是換說法，不是少講：條件、限制與風險照樣要在。

## 怎麼呈現

先想讀者要做哪一種比較（哪幾項在等我、誰大誰小、前後差多少、樣子差在哪、走到哪一步、誰連到誰），再挑元件；對照表、交接頁的要求對照表、SVG、長頁的導覽、多人回饋怎麼整理、讓讀者自己試門檻的小實驗、讓讀者在自己瀏覽器重新量一次的按鈕、圖表五條、兩個條件的落點圖、截圖模式、數字怎麼量與版面自我檢查都在 `references/visual-patterns.md`。

起手式用 `assets/report-shell.html`：它是一張填好範例的挑選頁，已經有深淺色、球在誰的標記、階段條、數字卡、橫條、並排卡、折疊區、複製區與修字模式。交接頁與釐清頁用同一批元件，段落照上表換；範本沒示範的元件（要求對照表、時間軸、SVG）在 reference 有可以貼的片段。

## 交付底線

**腳本擋的**（`python3 scripts/check_report.py <檔案>`，有 FAIL 時結束代碼是 1）：

| 檢查 | 要求 |
| :-- | :-- |
| 外部載入 | 樣式、程式、字型、圖片都不從網路載入；給讀者點的來源連結不算。影音與大圖放同層 `assets/<日期>_<主題>/`，不轉成 base64 塞進檔案 |
| 深淺色 | 顏色變數在 `:root`、`@media (prefers-color-scheme: dark)` 裡的 `:root:not([data-theme="light"])`、`:root[data-theme="dark"]` 都有定義，頁面有切換鈕，預設跟系統 |
| 標點 | 沒有 `font-feature-settings: "palt"`（它會把全形標點擠窄） |
| 基本標記 | 有 `<title>` 與 viewport |
| 中英文空白 | 看得到的字裡，中文字沒有緊貼英文字母或數字（全形英數也算）。`--fix-spacing` 就地補；原文標 `data-verbatim`；`--allow-spacing 片段 理由` 放行。`「」` 引文、`<blockquote>`、程式碼、網址、檔名不算 |
| 檔案完整 | `<style>`、`<script>`、`<main>` 有開有關，`<body>` 與 `<main>` 裡有字，結尾的 `</body></html>` 要寫出來；本機有 `node` 時檢查頁內程式的語法（一般與 `type="module"` 都看，只編譯不執行；一般程式寫在函式外的 `return` 也會被擋）。用取代改檔後切壞的頁面多半會在這裡被擋。CSS 大括號不成對、按鈕找不到對應程式、沒有 `node` 或 `node` 跑不起來只會 WARN：看到就開頁面實際按一次 |
| 頁內連結 | `<a href="#x">` 指到的 `id="x"` 要在頁面上，找不到就是 FAIL：目錄還在、它指的章節不見了。`href="#"` 與 `#top` 不檢查；同一個 `id` 出現兩次以上是 WARN（多半是同一段貼了兩次）；SVG 的 `<use href="#x">` 找不到 `id` 也是 WARN。`<template>` 裡的 `id` 不算在頁面上，也不列入重複 |
| 元素數量沒少 | 頁面完成、檢查沒有 FAIL 之後跑一次 `python3 scripts/check_report.py --record <檔案>`，把 `<main>` 裡標題、段落、清單、表格列與格、區塊、連結與行內標記、圖片、`<svg>` 圖裡的圖形與字各有幾個寫進 `<head>` 的 `<meta name="report-outline">`。之後的檢查任何一種變少就是 FAIL，標籤照樣成對也抓得到；變多不算錯。元素被換成別種（`div` 改成 `article`）也算變少。沒有程式會改動 `<main>` 的頁，修字存檔照樣通過；頁內程式在載入時改動 `<main>` 的頁，修字存檔後可能被判變少。故意刪掉時，先拿 `_history/` 最新一份或 git 比對，確認少的就是要刪的，再跑 `--record --accept-fewer`；只跑 `--record` 會被擋下並列出少了什麼 |

找不到 `id` 的頁內連結在這幾種情況只印 WARN，因為目標可能是載入後才有、或根本不是位置：名字裡有 `/`、`=`、`!`（`#/tab/2`、`#tab=2`、`#!` 這類給程式讀的路由）；頁內程式寫到那個名字、會設定 `id`（`.id =`、`setAttribute("id"`）或會讀網址（`hashchange`、`location.hash`）；那個 `id` 只在 `<template>` 裡。代價是：頁內程式有這些寫法的頁，章節被挖掉時只會 WARN，不會 FAIL——看到這個 WARN 要實際點一次連結。

**紀錄不見時**：頁面上的紀錄不見了、但 `_history/` 或上一次 git commit 的版本還有，檢查會拿那一份來比：數量變少是 FAIL，沒少也印 WARN。看到 NOTE（頁面與舊版都沒有紀錄）時，先想這頁是不是記過、被蓋掉了（記錄前就開著的分頁存檔、整頁重寫沒帶上），查清楚再重記，不要直接重跑 `--record`。新頁沿用了舊頁的檔名、`_history/` 又留著舊頁的紀錄時，新頁一開始就會被拿去和舊頁比而 FAIL，第一次記錄也要 `--accept-fewer`；檔名照〈回覆與檔案〉帶日期就很少遇到，遇到時先確認 `_history/` 裡的確是另一份舊頁。

**腳本擋不到的切壞**：沒跑過 `--record` 的頁，`<main>` 中間少了一段、但前後標籤剛好還成對，只有在頁面有目錄（`.jump` 那類站內連結）而且連結指進那一段時才抓得到。跑過的頁也有幾種抓不到：只挖掉字、換行（`br`）或不計數的元素（表單欄位、數學式、`<svg>` 裡的 `defs` 與漸層這類定義）、切壞發生在 `--record` 之前、同一次修改又補進同樣多的同種元素，以及紀錄被蓋掉又沒有任何舊版留著。記錄和檢查最好用同一個 Python。用取代改過檔之後，自己把頁面從頭捲到尾看一次。

**主色還是範本的**：頁面的 `--accent` 和 `assets/report-shell.html` 的一樣時（淺色或深色其中一個就算），腳本印 WARN「還是範本預設色」，不擋、結束代碼不變。個人風格檔有定義主色就照〈個人風格優先序〉換掉；使用者當次指定用預設色就不用理會，回報時說一句。

**腳本看不到、要自己看的**：

- 375px 寬時整頁不會左右捲。寬的東西（表格、程式碼、大圖）自己包一層橫捲。
- 拿來比樣子的樣本是用 CSS 真的做出來的，不是截圖或一句形容。樣本取自別人的頁面時維持它原來的底色並註明出處。
- 頁面上沒有別人的品牌；顏色、字型照〈個人風格優先序〉，使用者自己的頁尾有定義才放。

## 修字模式

報告交出去之後，最常回來的要求是「這個詞換一下」「這句太硬」。這種事讓讀的人自己動手最快，所以範本預設帶修字功能。

- **怎麼用**：`assets/report-shell.html` 右上角 ✎ 進出修字模式（窄螢幕時按鈕排在畫面底部）。修字只作用在 `<main>` 裡的文字，報告內容要放在 `<main>` 裡。要點在字上才會開小框，點空白處沒有反應；Enter 完成、Esc 取消、點頁面其他地方也算完成。改過之後「存檔」鈕會一直留著並帶一個圓點，直到存好為止；也可以按 ⌘S／Ctrl+S。
- **改得到什麼**：一次只改一小段文字的字，標籤、表格列、圖表這些結構都碰不到，按錯鍵頂多改壞那幾個字；貼進來的格式或標記也只會變成純文字。一句話中間夾了粗體或標籤時，前、中、後是三段，各點各改。不能改的有：程式碼區（`pre`、`code`）、按鈕、SVG 圖裡的字、表單欄位、保留原始換行的段落（`white-space: pre*`），以及加了 `data-no-fix` 的區塊；要刪整段、改結構或改這些地方，交給 Agent。
- **存的是什麼**：當下頁面整理過的一份：不含修字小框與提示、不含深淺色的指定（`<html>` 上的 `data-theme` 一律拿掉，回到跟隨系統），摺疊區維持開檔時的狀態，不換行空白與全形空白原樣保留。第一次存檔後，瀏覽器會把標記寫成它的標準寫法（例如 `data-copy` 變成 `data-copy=""`），內容不變，之後靜態頁每次存檔都一致。兩種情況要先知道：頁面裡若有程式在載入後產生內容，產生出來的東西會被一起存進去；瀏覽器外掛（翻譯、深色、文法檢查）往頁面塞的東西也會。修字時用沒有這類外掛的視窗，存完用 `check_report.py` 再看一次。
- **寫回原檔**：替使用者執行 `python3 scripts/serve_report.py <報告資料夾>`（預設埠 8642，被占用時加 `--port <別的埠>`），把它印出的網址給使用者；子資料夾裡的報告也會列出。它只聽 `127.0.0.1`，只覆蓋資料夾裡已經存在的 `.html`，覆蓋前把上一版放進 `_history/`（檔名帶子資料夾與時間，不會互相蓋掉）；捷徑（symlink）會寫到它指向的檔，唯讀檔與有其他硬連結的檔不覆蓋，Finder 標籤這類附加屬性不會帶到新檔（`check_report.py --record` 寫檔也一樣）；`_history/`、點開頭的檔案與通往它們的連結都不對外提供。影音可以拖曳播放：檔案分小塊邊讀邊送，不會整份讀進記憶體，分段請求只讀要的那一段（一次一段；一次要好幾段時回整份）。每個檔案的回應帶 `ETag`（由檔案大小與修改時間組成），播放器續傳時帶 `If-Range`，檔案沒變才接著送那一段，變了就重送整份；回應不帶 `Last-Modified`，所以用日期當 `If-Range` 一律拿到整份。
- **用完要停**：這個伺服器是替這一次修字開的，不是常駐服務。啟動時記下它的埠與程序編號（背景啟動時就是啟動指令回報的那個編號），並在回覆告訴使用者「改完跟我說，我會把它關掉」。使用者說改完了、換去做別的事，或這段對話要結束時就停掉：在前景跑的按 Ctrl+C；背景啟動的對那個編號下 `kill <編號>`（背景啟動的程序收不到 Ctrl+C 那種中斷訊號，2026-12-30 本機實測 `kill -INT` 沒有反應、`kill` 有）。編號沒記到時，用 `lsof -nP -iTCP:<埠> -sTCP:LISTEN` 找出佔著那個埠的程序，再用 `ps -p <編號> -o command=` 確認指令列是 `serve_report.py` 加上這次的報告資料夾才結束它；對不上就不動，回報使用者。只結束自己這次啟動的那一個，不用程式名稱一次結束全部。停完再跑一次 `lsof` 確認那個埠沒有人在聽，回報寫「修字伺服器已停（埠幾號）」；沒停成也照實寫。
- **寫不回去時**：直接雙擊開檔（網址是 `file://`）、伺服器拒絕，或頁面不是從這台電腦的 `127.0.0.1`／`localhost` 開的（這種情況不會送出寫回請求），都會改成下載一份新檔，原檔不變；提示會留在畫面上直到點掉，而且仍算「未存檔」，關頁面前瀏覽器會再問一次。檔案在頁面打開之後跑過 `--record`（磁碟上的紀錄和頁面上的不同）時，伺服器也會拒絕，提示改成請讀者重新整理再改一次；下載的那份只是留底，不要拿它取代原檔。這個技能 0.3.4 以前的範本做出的頁不認得這種拒絕，提示仍會叫讀者用下載的檔取代原檔；這類頁加了紀錄之後遇到寫不回，同樣不要照做（下載的那份沒有紀錄），重新整理再改。
- **拿掉修字的時機**：判準只有一個——讀者改了字會不會讓頁面變成錯的。數字要和來源一致的頁面、給外部看的頁面都屬於這種。刪掉 `data-fix-toggle` 與 `data-fix-keep` 兩顆按鈕即可，其餘功能照常。
- **交付前**：開修字模式，頁面上用到的每一種元件各改一個字再存檔，然後對存出來的檔跑一次 `check_report.py`。剛進修字模式時左下角的提示不擋點擊，可以直接點它後面的字。

## 回覆與檔案

- **對話裡怎麼回**：照 `core-rules.md`〈交付回報與驗收〉用四種狀態之一開頭。回覆是頁面的入口：給檔案路徑，把 `球在你` 的項目逐條列出（沒有就說沒有），再確認頁面上標 `球在我` 的後續工作。其餘內容讀者去頁面看。
- **檔名與位置**：`YYYY-MM-DD_主題.html`。專案有 `100_Todo/` 時，和這件任務的其他草稿放一起（`100_Todo/drafts/<任務名>/`），定稿隨任務移到 `100_Todo/projects/<任務名>/`；專案沒有這個結構時先問使用者放哪，不自己新開資料夾。寫完確認檔案真的在那個位置。
- **分享時要帶什麼**：先看頁面有沒有用到同層的素材資料夾（〈交付底線〉規定影音與大圖放 `assets/<日期>_<主題>/`）。有的話，回覆裡寫明「要傳給別人時，這個 HTML 和旁邊的 `assets/<日期>_<主題>/` 要一起給，資料夾名稱與相對位置不能改，否則圖和影片會是空的」，並列出資料夾路徑與大小。沒有的話寫明「這一頁是單一檔案，只傳這個 HTML 就夠」。寫之前實際確認：在頁面裡搜 `assets/`，並把 HTML 複製到一個空的暫存資料夾打開看有沒有破圖，不憑印象寫。
- **`_history/` 不是報告的一部分**：它是修字存檔留下的舊版，把報告資料夾交給別人時不要帶上。同一個資料夾裡的系統雜檔（`.DS_Store`）、暫存與備份、頁面沒用到的素材也不帶：複製與壓縮不會看任何忽略清單，所以把 HTML 和它用到的素材複製到一個乾淨的資料夾再交。要移除時照 `core-rules.md` 的刪除規則（移到垃圾桶；整個資料夾要先說明內容並等使用者確認）。

## 停止條件

- 過不了〈先判斷要不要做成一頁〉：不做頁面，照表改用別的。
- 寫不出讀者的下一步：先問，不開工。
- 關鍵數字量不到：頁面上標「還沒量」與缺什麼，不填估計值。
- 素材有沒遮掉的個資、客戶資料或未公開價格：先用 `deid` 處理。
- 要公開或寄給外部的人：先取得使用者同意。同意之後、送出之前，頁面上的截圖、錄影畫面與範例資料逐張看過：有別人的姓名、帳號、信箱、頭像、單號或內部網址，就換成示範資料重截或遮掉，並在回報寫看了幾張。判準照 `knowledge/security-review-checklist.md`〈9.2 公開頁的資料最小化〉。

## 驗收標準

- `python3 scripts/check_report.py <檔案>` 沒有 FAIL，也跑過 `--record`，〈交付底線〉裡要自己看的三項也看過。
- 淺色、深色、375px、桌面寬度都實際看過（或截圖）。
- 只看不用捲動的那一屏（桌面與 375px 都要），答得出「現在怎樣、要我做什麼」。
- 通過折疊測試。
- 每個項目都有球在誰的標記（釐清頁的發現改用確定／還不確定）；`已落地` 的都寫了怎麼驗與範圍。
- 每個數字有量法（含量的是哪一段），會變的外部事實有查證日期、盤點數字有盤點日；挑選頁每個方案（含維持現況）都有代價；交接頁有「沒達成與只有讀者驗得了的」「走過的彎路」與退回方法。
- 範本的範例字都換掉了：`check_report.py` 沒有印 `sample words of the shell` 那一條提醒（它找標題與正文裡的「報告標題」「項目 A」「方案名稱」「YYYY」「＿＿」，以及連著範例說明一起留下的「0.9s」；只提醒、不擋）。
- 留著修字功能的頁面：照〈修字模式〉最後一條試過並重跑檢查。
- 對話回覆照〈回覆與檔案〉的格式，有寫分享時要不要連素材資料夾一起給。
- 開過修字伺服器的話，已經停掉並確認埠已釋出，或回報它還開著與原因。

## 常見失誤

- 照做事的先後順序寫成流水帳，結論在最後。結論永遠在第一屏。
- 把「做完但沒驗」標成 `已落地`，或用一個綠色標記蓋過只做到一部分的項目。
- 只列推薦方案的好處、其他方案的壞處。每個方案都要有代價，推薦的也一樣。
- 把風險、花費或沒做完的事收進折疊區，頁面看起來比較乾淨，但讀者會做錯決定。
- 數字是讀設定檔或文件推算的，不是量的。
- 同一件要讀者做的事在 ① 和 ③ 各貼一次一樣的內容。① 寫是什麼事與不做會卡住什麼；選項怎麼比放 ②，選了之後怎麼做放 ③。
- 修字存檔後沒有重跑 `check_report.py`（存的是瀏覽器當下的頁面）。
- 替使用者開了修字伺服器，改完沒關，下一次要開時埠被自己上一次佔著。
- 只把 HTML 傳給別人，沒帶旁邊的素材資料夾，對方看到的是破圖。

## 三 Agent 執行

- 共用步驟：用 `assets/report-shell.html` 起手，寫完跑 `scripts/check_report.py`，沒有 FAIL 就跑一次 `--record`，再用瀏覽器看淺色、深色與窄螢幕。改了範本或 `scripts/serve_report.py` 之後跑 `python-tools-python -m unittest discover -s tests`：其中 `test_fix_mode_browser.py` 用 Playwright 開 Chromium、WebKit、Firefox 與手機尺寸的 WebKit 測修字與存檔；哪一個顯示 skipped，那一個就不算測過（缺瀏覽器時執行 `python-tools-python -m playwright install firefox` 這類指令補上）。手機尺寸那組不是真的 iOS：對焦放大與螢幕鍵盤要拿實機看。
- Codex adapter：用可用的瀏覽器工具或 `playwright` skill 截圖檢查；需要寫回原檔時用 `scripts/serve_report.py`。
- Claude adapter：同上；Claude Code 桌面版可用內建瀏覽器預覽。使用者要一個可分享的私人連結時，可另外發布成 Artifact，但本機檔仍要留一份。
- AntiGravity adapter：用內建瀏覽器開啟本機檔檢查；寫回原檔同樣用 `scripts/serve_report.py`。
- Fallback：沒有瀏覽器工具時，用系統預設瀏覽器打開檔案，請使用者確認深淺色切換，並在回報中寫明這一步沒有自動化驗證。
- 驗證：三個 Agent 交出的都是同一種單檔 HTML，`check_report.py` 結果相同。
AGENT_LAZYPACK_REPORT_PAGE_SKILL_MD_0E95F5A366

# report-page/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/report-page/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/report-page/agents/openai.yaml" <<'AGENT_LAZYPACK_REPORT_PAGE_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "一頁報告"
  short_description: "把要人決定或驗收的事排成一頁離線 HTML"
  default_prompt: "Use $report-page to lay this out as one offline HTML page that shows where things stand, the evidence, and who has to act next."
AGENT_LAZYPACK_REPORT_PAGE_AGENTS_OPENAI_YAML_DEB9755D27

# report-page/assets/report-shell.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/report-page/assets/report-shell.html")"
cat > "{{SYNC_ROOT}}/skills/report-page/assets/report-shell.html" <<'AGENT_LAZYPACK_REPORT_PAGE_ASSETS_REPORT_SHELL_HTML_DC615C12A5'
<!doctype html>
<!-- report-page shell: copy, rename, replace the sample content -->
<html lang="zh-Hant" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="color-scheme" content="light dark">
<meta name="viewport" content="initial-scale=1, width=device-width">
<title>報告標題</title>
<style>
/* color tokens are declared three times: light default, system dark, manual dark */
:root{
  --bg:#f6f5f1; --card:#ffffff; --text:#23241f; --muted:#686961; --rule:rgba(0,0,0,.12);
  --accent:#1f6f78; --accent-soft:rgba(31,111,120,.10); --ok:#2f7a3d; --warn:#a1551c; --stop:#8a3b3b;
  --lift:0 1px 2px rgba(0,0,0,.05),0 6px 18px rgba(0,0,0,.05);
}
@media screen and (prefers-color-scheme: dark){
  :root:not([data-theme="light"]){
    --bg:#161714; --card:#1f201c; --text:#e8e7e1; --muted:#a3a39a; --rule:rgba(255,255,255,.13);
    --accent:#6cc3cb; --accent-soft:rgba(108,195,203,.13); --ok:#7fc58b; --warn:#e3a46d; --stop:#e08f8f; --lift:none;
  }
}
:root[data-theme="dark"]{
  --bg:#161714; --card:#1f201c; --text:#e8e7e1; --muted:#a3a39a; --rule:rgba(255,255,255,.13);
  --accent:#6cc3cb; --accent-soft:rgba(108,195,203,.13); --ok:#7fc58b; --warn:#e3a46d; --stop:#e08f8f; --lift:none;
}

*{box-sizing:border-box}
body{margin:0;color:var(--text);background:var(--bg);
  font:16px/1.75 -apple-system,BlinkMacSystemFont,"PingFang TC","Noto Sans TC","Microsoft JhengHei",sans-serif}
main{margin:0 auto;max-width:880px;padding:40px 16px 64px}
header{padding-right:44px}
h1{margin:0 0 6px;font-size:1.75rem;line-height:1.35}
h2{margin:40px 0 12px;font-size:1.2rem}
p{margin:0 0 12px}
h3{margin:24px 0 8px;font-size:1.02rem}
ul,ol{margin:0 0 12px;padding-left:1.4em}
code{padding:1px 5px;font:.88em ui-monospace,SFMono-Regular,Menlo,monospace;border-radius:4px;background:var(--accent-soft)}
.copy pre code{padding:0;background:none}
.meta{margin-bottom:20px;font-size:.85rem;color:var(--muted)}
.lede{font-size:1.08rem}
.scroll{overflow-x:auto;margin-bottom:14px}

/* one shared surface; components only add spacing */
.surface{background:var(--card);border-radius:12px;border:1px solid var(--rule)}
.raised{box-shadow:var(--lift)}

table{width:100%;border-collapse:collapse;font-size:.92rem}
th,td{padding:9px 10px;text-align:left;vertical-align:top;border-bottom:1px solid var(--rule)}
th{font-weight:600;color:var(--muted);white-space:nowrap}

/* status chips: colored text plus a hairline, never a filled block */
.chip{display:inline-block;padding:1px 8px;border:1px solid currentColor;border-radius:999px;
  font-size:.78rem;line-height:1.4;white-space:nowrap}
/* who has to move next: yours = the reader, mine = the agent, landed = done and checked, dropped = not this time */
.chip.yours{color:var(--warn)} .chip.mine{color:var(--accent)}
.chip.landed{color:var(--ok)} .chip.dropped{color:var(--muted)}
/* labels for options on comparison cards; never use the four above for this */
.chip.pick{color:var(--accent);font-weight:600} .chip.plain{color:var(--text)}
/* a row of in-page links under the conclusion, for pages with many sections */
.jump{display:flex;flex-wrap:wrap;gap:6px 14px;margin:0 0 20px;padding:0;list-style:none;font-size:.88rem}
.jump a{color:var(--accent);text-decoration:none;border-bottom:1px solid var(--accent-soft)}

.kpis{display:grid;gap:12px;margin:16px 0;grid-template-columns:repeat(auto-fit,minmax(150px,1fr))}
.kpi{padding:14px 16px}
.kpi b{display:block;font-size:1.6rem;line-height:1.2}
.kpi span{font-size:.84rem;color:var(--muted)}

/* process strip: one grid row, stages and arrows alternate */
.stages{display:grid;grid-auto-flow:column;grid-auto-columns:max-content;gap:6px;align-items:stretch;width:max-content}
.stages .stage{display:grid;place-items:center;min-width:88px;padding:8px 14px;font-size:.87rem;text-align:center}
.stages .stage.now{font-weight:700;border-color:var(--accent);background:var(--accent-soft)}
.stages .next{align-self:center;color:var(--muted)}

.bars{display:grid;gap:8px;margin:12px 0}
.bar{display:grid;gap:10px;align-items:center;grid-template-columns:7.5em 1fr 4.5em;font-size:.88rem}
/* the bar length is the custom property --share on the track, e.g. style="--share:35%" */
.bar .track{height:10px;border-radius:999px;background:linear-gradient(to right,var(--accent) var(--share,0%),var(--accent-soft) var(--share,0%))}
.bar .val{text-align:right;color:var(--muted);font-variant-numeric:tabular-nums}

.cards{display:grid;gap:14px;margin:14px 0;grid-template-columns:repeat(auto-fit,minmax(240px,1fr))}
.card{padding:16px;border-radius:14px}
.card h3{margin:8px 0;font-size:1rem}
.card .sample{margin:10px 0;padding:12px;overflow-x:auto;border:1px dashed var(--rule);border-radius:10px}
.card .cost{font-size:.86rem;color:var(--muted)}

.timeline{margin:12px 0;padding:0 0 0 18px;list-style:none;border-left:2px solid var(--rule)}
.timeline li{position:relative;margin:0 0 12px;padding-left:6px}
.timeline li::before{content:"";position:absolute;left:-25px;top:.62em;width:10px;height:10px;
  border:2px solid var(--accent);border-radius:50%;background:var(--card)}

details{margin:12px 0;padding:10px 14px}
details summary{font-weight:600;cursor:pointer}
details[open] summary{margin-bottom:8px}

.copy{position:relative;margin:14px 0}
.copy .head{display:grid;grid-template-columns:1fr auto;gap:8px;align-items:center;padding:6px 12px;
  font-size:.8rem;color:var(--muted);border-bottom:1px solid var(--rule)}
.copy pre{margin:0;padding:12px 14px;overflow-x:auto;font:13px/1.6 ui-monospace,SFMono-Regular,Menlo,monospace}
.copy button{padding:1px 10px;font:inherit;font-size:.78rem;color:var(--accent);cursor:pointer;
  border:1px solid var(--accent);border-radius:999px;background:none}

/* page tools sit outside the main element; the wording-fix tools are described in SKILL.md */
.tool{position:fixed;z-index:20;right:14px;min-width:36px;height:36px;padding:0 8px;font:inherit;font-size:15px;line-height:1;
  cursor:pointer;color:var(--text);border:1px solid var(--rule);border-radius:18px;background:var(--card)}
.tool.theme{top:14px}
.tool.fix{top:58px}
.tool.keep{top:102px;display:none;font-size:.82rem;font-weight:600;color:var(--card);background:var(--accent);border-color:var(--accent)}
.tool[aria-pressed="true"]{color:var(--card);background:var(--accent);border-color:var(--accent)}
body.fixing .tool.keep,body.unsaved .tool.keep{display:block}
body.unsaved .tool.keep::after{content:"●";margin-left:4px;font-size:.6rem;vertical-align:middle}
body.fixing main{cursor:text}
.fix-box{position:absolute;z-index:30;margin:0;padding:3px 6px;resize:none;overflow:hidden;color:var(--text);
  border:2px solid var(--accent);border-radius:6px;background:var(--card);box-shadow:var(--lift)}
/* a passing note lets clicks through to the text behind it; only a note that stays takes the click that closes it */
.fix-note{position:fixed;z-index:30;left:14px;bottom:14px;max-width:min(560px,calc(100vw - 28px));padding:6px 14px;
  font-size:.84rem;pointer-events:none;color:var(--accent);border:1px solid var(--accent);border-radius:14px;background:var(--card)}
/* narrow screens: the tools become one row along the bottom so they never sit on the text */
@media (max-width:640px){
  header{padding-right:0}
  main{padding-bottom:112px}
  .tool.theme,.tool.fix,.tool.keep{top:auto;bottom:14px}
  .tool.fix{right:58px}
  .tool.keep{right:102px}
  .fix-note{bottom:60px}
}
/* in between, the page is wider than a phone but the tools would still sit on the content column */
@media (min-width:641px) and (max-width:1040px){main{padding-right:68px}}
.fix-note.stays{pointer-events:auto;cursor:pointer}
@media print{.tool,.fix-box,.fix-note{display:none}}

footer{margin-top:48px;padding:14px 0 0;font-size:.82rem;color:var(--muted);border-top:1px dashed var(--rule)}
</style>
</head>
<body>
<button class="tool theme" type="button" data-theme-toggle aria-label="切換淺色或深色">◐</button>
<button class="tool fix" type="button" data-fix-toggle aria-pressed="false" aria-label="修字模式：點文字直接改" title="修字模式">✎</button>
<button class="tool keep" type="button" data-fix-keep aria-label="把修改存回檔案">存檔</button>

<main>
  <header>
    <h1>報告標題：看完這頁要請你決定什麼</h1>
    <div class="meta">YYYY-MM-DD｜挑選頁｜資料截至 YYYY-MM-DD</div>
    <p class="lede">一句結論：建議選哪個、最主要的理由、選了之後第一步是什麼。</p>
    <ul class="jump">
      <li><a href="#now">現在怎樣</a></li>
      <li><a href="#why">憑什麼這樣說</a></li>
      <li><a href="#next">接下來誰動</a></li>
    </ul>
  </header>

  <!-- 1. where things stand: every item says who has to move next; "yours" rows come first -->
  <h2 id="now">現在怎樣</h2>
  <section class="scroll surface">
    <table>
      <thead><tr><th>球在誰</th><th>項目</th><th>現在的狀況</th><th>下一個動作</th></tr></thead>
      <tbody>
        <tr><td><span class="chip yours">球在你</span></td><td>項目 A</td><td>要你決定的是什麼</td><td>不決定會卡住什麼（選項在下面比）</td></tr>
        <tr><td><span class="chip mine">球在我</span></td><td>項目 B</td><td>做到哪</td><td>下一步、什麼條件成立時回報</td></tr>
        <tr><td><span class="chip landed">已落地</span></td><td>項目 C</td><td>做完了</td><td>怎麼驗的、驗的範圍</td></tr>
        <tr><td><span class="chip dropped">不做</span></td><td>項目 D</td><td>這次放掉的原因</td><td>什麼情況再撿回來</td></tr>
      </tbody>
    </table>
  </section>

  <div class="kpis">
    <div class="kpi surface raised"><b>0.9s</b><span>建議方案的載入時間（量 5 次取中位數）</span></div>
    <div class="kpi surface raised"><b>−65%</b><span>和現況比</span></div>
    <div class="kpi surface raised"><b>1</b><span>等你決定的項目</span></div>
  </div>

  <!-- 2. the evidence: options side by side, each with a real sample and its cost -->
  <h2 id="why">憑什麼這樣說</h2>
  <div class="cards">
    <div class="card surface raised">
      <span class="chip plain">維持現況</span>
      <h3>現況也是一個選項</h3>
      <div class="sample">把現在的樣子真的做出來放這裡</div>
      <p class="cost">代價：具體寫哪裡不行、不改會怎樣</p>
    </div>
    <div class="card surface raised">
      <span class="chip pick">建議</span>
      <h3>方案名稱</h3>
      <div class="sample">把這個方案的樣子真的做出來放這裡</div>
      <p class="cost">代價：推薦的方案也要寫</p>
    </div>
  </div>

  <div class="bars">
    <div class="bar"><span>現況</span><div class="track" style="--share:100%"></div><span class="val">2.6s</span></div>
    <div class="bar"><span>建議方案</span><div class="track" style="--share:35%"></div><span class="val">0.9s</span></div>
  </div>

  <details class="surface">
    <summary>這兩個數字怎麼量的、原始數據</summary>
    <p>用什麼工具、在什麼環境、量了幾次、取哪個值。</p>
  </details>

  <!-- 3. who moves next -->
  <h2 id="next">接下來誰動</h2>
  <div class="scroll">
    <div class="stages">
      <div class="stage surface">查資料</div><span class="next">→</span>
      <div class="stage surface">比方案</div><span class="next">→</span>
      <div class="stage surface now">等你選</div><span class="next">→</span>
      <div class="stage surface">動手做並驗收</div>
    </div>
  </div>
  <p>你選定之後，我的第一步是＿＿；如果結果不如預期，退回的方法是＿＿。</p>

  <div class="copy surface">
    <div class="head"><span>選定後要貼到 settings.css 的內容</span><button type="button" data-copy>複製</button></div>
    <pre>/* 可以直接貼上的成品 */</pre>
  </div>

  <footer>這頁用到同層 assets/ 裡的檔案，搬動時整個資料夾一起搬（沒有用到就刪掉這行）。</footer>
</main>

<script>
(function () {
  "use strict";
  var page = document.documentElement;
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };

  /* ===== light or dark ===== */
  var THEME_KEY = "onepage.colour";
  var DARK_QUERY = "(prefers-color-scheme: dark)";
  function remembered() {
    try { return window.localStorage.getItem(THEME_KEY); } catch (blocked) { return null; }
  }
  function remember(name) {
    try { window.localStorage.setItem(THEME_KEY, name); } catch (blocked) { /* storage is off */ }
  }
  function systemIsDark() {
    return typeof window.matchMedia === "function" && window.matchMedia(DARK_QUERY).matches;
  }
  function shownTheme() {
    var chosen = page.getAttribute("data-theme");
    if (chosen === "dark" || chosen === "light") return chosen;
    if (systemIsDark()) return "dark";
    return "light";
  }
  (function () {
    var earlier = remembered();
    if (earlier === "dark" || earlier === "light") page.setAttribute("data-theme", earlier);
  })();
  document.querySelector("[data-theme-toggle]").onclick = function () {
    var next = shownTheme() === "dark" ? "light" : "dark";
    page.setAttribute("data-theme", next);
    remember(next);
  };

  /* ===== copy buttons ===== */
  var copyButtons = document.querySelectorAll("[data-copy]");
  var copyLabels = [];
  function putOnClipboard(text) {
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text);
    return new Promise(function (resolve, reject) {
      var holder = document.createElement("textarea");
      holder.setAttribute("data-transient", "");
      holder.style.cssText = "position:fixed;top:0;left:0;opacity:0";
      holder.value = text;
      document.body.appendChild(holder);
      holder.select();
      var copied = false;
      try { copied = document.execCommand("copy"); } catch (unsupported) { copied = false; }
      holder.remove();
      if (copied) resolve(); else reject(new Error("copy refused"));
    });
  }
  each(copyButtons, function (button, index) {
    copyLabels[index] = button.textContent;
    button.onclick = function () {
      var code = button.closest(".copy").querySelector("pre");
      var restore = function () { button.textContent = copyLabels[index]; };
      putOnClipboard(code.innerText).then(
        function () { button.textContent = "已複製"; window.setTimeout(restore, 1500); },
        function () { button.textContent = "複製失敗，請手動選取"; window.setTimeout(restore, 2500); }
      );
    };
  });

  /* ===== wording fixes =====
     In fix mode a click on a piece of text opens a small box over it. Only that one text node
     changes, and only its characters: the page structure is never editable, so nothing can be
     deleted or restyled by accident. What gets saved is a cleaned copy of the page, sent back
     to scripts/serve_report.py when the page came from it, otherwise handed over as a download. */
  var content = document.querySelector("main");
  var fixToggle = document.querySelector("[data-fix-toggle]");
  var keepButton = document.querySelector("[data-fix-keep]");
  if (!content || !fixToggle || !keepButton) return; /* a page may ship without the fix tools */
  var OFF_LIMITS = "script,style,svg,button,pre,code,textarea,input,select,[data-no-fix]";
  var GAPS = /[ \t\r\n\f]+/g; /* ordinary spacing only: no-break and full-width spaces are content */
  var foldedAtLoad = [];
  each(document.querySelectorAll("details"), function (fold, index) { foldedAtLoad[index] = fold.open; });
  /* edits counts every change; savedAt is the count that is safely on disk */
  var fix = { on: false, box: null, node: null, edits: 0, savedAt: 0, sending: null, noteTimer: 0 };

  function unsaved() { return fix.edits !== fix.savedAt; }
  function showUnsaved() { document.body.classList.toggle("unsaved", unsaved()); }

  /* brief notes fade; results of a save stay until the reader taps them away */
  function notify(message, stays) {
    var old = document.querySelector(".fix-note");
    if (old) old.remove();
    window.clearTimeout(fix.noteTimer);
    var note = document.createElement("div");
    note.className = stays ? "fix-note stays" : "fix-note";
    note.setAttribute("data-transient", "");
    note.setAttribute("role", "status");
    note.textContent = stays ? message + "　（點一下關閉）" : message;
    note.onclick = function () { note.remove(); };
    document.body.appendChild(note);
    if (!stays) fix.noteTimer = window.setTimeout(function () { note.remove(); }, 3500);
  }

  function tidy(text) {
    return text.replace(GAPS, " ").replace(/^ | $/g, "");
  }

  function textUnder(x, y) {
    var node = null;
    if (document.caretPositionFromPoint) {
      var spot = document.caretPositionFromPoint(x, y);
      node = spot && spot.offsetNode;
    } else if (document.caretRangeFromPoint) {
      var caret = document.caretRangeFromPoint(x, y);
      node = caret && caret.startContainer;
    }
    if (!node || node.nodeType !== Node.TEXT_NODE || !tidy(node.nodeValue)) return null;
    var owner = node.parentElement;
    if (!owner || !content.contains(owner) || owner.closest(OFF_LIMITS)) return null;
    /* text whose line breaks are kept as written cannot go through a one-line box */
    if (/^pre|^break-spaces/.test(window.getComputedStyle(owner).whiteSpace)) return null;
    /* the caret lookup snaps to the nearest text; accept it only when the click was on the text */
    var span = document.createRange();
    span.selectNodeContents(node);
    var hit = false;
    each(span.getClientRects(), function (r) {
      if (x >= r.left - 3 && x <= r.right + 3 && y >= r.top - 3 && y <= r.bottom + 3) hit = true;
    });
    return hit ? node : null;
  }

  function openBox(node) {
    closeBox(true);
    var span = document.createRange();
    span.selectNodeContents(node);
    var area = span.getBoundingClientRect();
    var look = window.getComputedStyle(node.parentElement);
    var box = document.createElement("textarea");
    box.className = "fix-box";
    box.setAttribute("data-transient", "");
    box.setAttribute("aria-label", "修改這段文字；Enter 完成，Esc 取消");
    box.value = tidy(node.nodeValue);
    box.style.font = look.font;
    box.style.letterSpacing = look.letterSpacing;
    /* a phone zooms the whole page in when a field with text under 16px takes focus */
    if (parseFloat(look.fontSize) < 16) box.style.fontSize = "16px";
    var room = document.documentElement.clientWidth;
    var width = Math.min(Math.max(area.width + 44, 180), room - 16);
    var left = Math.max(8, Math.min(area.left, room - width - 8));
    box.style.width = width + "px";
    box.style.left = (left + window.scrollX) + "px";
    box.style.top = (area.top + window.scrollY - 5) + "px";
    document.body.appendChild(box);
    var fit = function () { box.style.height = "auto"; box.style.height = (box.scrollHeight + 4) + "px"; };
    fit();
    box.addEventListener("input", fit);
    box.addEventListener("keydown", function (ev) {
      var choosingCandidate = ev.isComposing || ev.keyCode === 229;
      if (ev.key === "Enter" && !ev.shiftKey && !choosingCandidate) { ev.preventDefault(); closeBox(true); }
      else if (ev.key === "Escape") { ev.preventDefault(); closeBox(false); }
    });
    /* leaving the box for another part of the page finishes the edit; switching to another
       window does not, so the box is still there when the reader comes back */
    box.addEventListener("blur", function () {
      if (fix.box === box && document.hasFocus()) closeBox(true);
    });
    fix.box = box;
    fix.node = node;
    box.focus();
    box.select();
  }

  function closeBox(keepText) {
    var box = fix.box;
    var node = fix.node;
    if (!box) return;
    fix.box = null;
    fix.node = null;
    box.remove();
    if (!keepText) return;
    if (!node.isConnected) { notify("這段文字已經被頁面換掉，剛才打的字沒有套用"); return; }
    var typed = tidy(box.value);
    var before = node.nodeValue;
    if (!typed) { notify("這段沒有改：不能改成空白，要整段拿掉請交給 Agent"); return; }
    if (typed === tidy(before)) return; /* nothing was changed, so the spacing stays as written */
    var lead = /^[ \t\r\n\f]*/.exec(before)[0];
    var tail = /[ \t\r\n\f]*$/.exec(before)[0];
    node.nodeValue = lead + typed + tail;
    fix.edits += 1;
    showUnsaved();
    notify("已改，還沒存檔：按「存檔」或 ⌘S／Ctrl+S");
  }

  function setFixMode(on) {
    if (!on) closeBox(true);
    fix.on = on;
    document.body.classList.toggle("fixing", on);
    fixToggle.setAttribute("aria-pressed", on ? "true" : "false");
    if (on) notify("修字模式開了：直接點在要改的字上");
    else if (unsaved()) notify("有修改還沒存檔，「存檔」鈕還在右邊", true);
  }

  /* capture phase, so a link or a <summary> under the click does not also act */
  content.addEventListener("click", function (ev) {
    if (!fix.on) return;
    var node = textUnder(ev.clientX, ev.clientY);
    if (!node) return;
    ev.preventDefault();
    ev.stopPropagation();
    openBox(node);
  }, true);

  function cleanCopy() {
    closeBox(true);
    var copy = page.cloneNode(true);
    copy.removeAttribute("data-theme");
    each(copy.querySelectorAll("[data-transient]"), function (extra) { extra.remove(); });
    var body = copy.querySelector("body");
    body.classList.remove("fixing");
    body.classList.remove("unsaved");
    if (!body.getAttribute("class")) body.removeAttribute("class");
    /* the parser moves the line breaks after </body> into the body; without this every
       save-and-reload round would add one more blank line */
    while (body.lastChild && body.lastChild.nodeType === Node.TEXT_NODE && !body.lastChild.nodeValue.trim()) {
      body.removeChild(body.lastChild);
    }
    body.appendChild(document.createTextNode("\n"));
    each(copy.querySelectorAll("[data-fix-toggle]"), function (toggle) { toggle.setAttribute("aria-pressed", "false"); });
    each(copy.querySelectorAll("details"), function (fold, index) {
      if (index < foldedAtLoad.length) fold.open = foldedAtLoad[index];
    });
    each(copy.querySelectorAll("[data-copy]"), function (button, index) {
      if (index < copyLabels.length) button.textContent = copyLabels[index];
    });
    var lines = [];
    each(document.childNodes, function (top) {
      if (top.nodeType === Node.DOCUMENT_TYPE_NODE) lines.push("<!doctype html>");
      else if (top.nodeType === Node.COMMENT_NODE) lines.push("<!--" + top.data + "-->");
    });
    if (!lines.length || lines[0] !== "<!doctype html>") lines.unshift("<!doctype html>");
    lines.push(copy.outerHTML);
    return lines.join("\n") + "\n";
  }

  function fileName() {
    var tail = /[^\/]+$/.exec(location.pathname);
    if (!tail) return "index.html";
    try { return decodeURIComponent(tail[0]); } catch (badEscape) { return "report.html"; }
  }

  /* no server to write to: hand the cleaned page to the browser as a download.
     The file on disk is not changed by this, so the page still counts as unsaved. */
  function asDownload(source) {
    var blob = new Blob([source], { type: "text/html;charset=utf-8" });
    var link = document.createElement("a");
    link.setAttribute("data-transient", "");
    link.href = URL.createObjectURL(blob);
    link.download = fileName();
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.setTimeout(function () { URL.revokeObjectURL(link.href); }, 4000);
  }

  function writeBack(source) {
    var address = location.pathname.slice(-1) === "/" ? location.pathname + "index.html" : location.pathname;
    return fetch(address, {
      method: "PUT",
      headers: { "Content-Type": "text/html; charset=utf-8", "X-Report-Writer": "1" },
      body: source
    }).then(function (reply) {
      if (!reply.ok) {
        var refused = new Error("HTTP " + reply.status);
        refused.status = reply.status;
        throw refused;
      }
      return reply.json();
    }).then(function (receipt) {
      /* only this skill's server answers with a receipt; any other 200 did not save the file */
      if (!receipt || typeof receipt.saved !== "string") throw new Error("no receipt");
      return receipt;
    });
  }

  function keep() {
    if (fix.sending) return fix.sending; /* a second press while one save is on its way joins it */
    var source = cleanCopy();
    var upTo = fix.edits;
    /* write back only to a server on this computer; a page hosted anywhere else is never sent a PUT */
    var local = location.protocol === "http:" && /^(127\.0\.0\.1|localhost)$/.test(location.hostname);
    var attempt = local ? writeBack(source) : Promise.reject(new Error("no local server"));
    var done = function () { fix.sending = null; showUnsaved(); };
    fix.sending = attempt.then(function (receipt) {
      fix.savedAt = upTo;
      var more = fix.edits !== upTo ? "；存檔途中又改的部分還沒存，請再按一次「存檔」" : "";
      notify("已存回原檔，上一版在 " + (receipt.previous || "_history/") + more, true);
    }, function (why) {
      asDownload(source);
      /* 409: the file was recorded after this tab opened, so this copy is older than the file */
      if (why && why.status === 409) notify("檔案在這一頁打開之後更新過，這次沒有寫回；改過的這份已另外下載留底。請重新整理頁面、再改一次並存檔，不要拿下載的檔取代原檔", true);
      else notify((local ? "寫不回原檔。" : "") + "已下載一份新檔，原檔沒有變；請確認下載完成，再用它取代原檔", true);
    }).then(done, function () {
      done();
      notify("存檔失敗，修改還在這一頁", true);
    });
    return fix.sending;
  }

  fixToggle.onclick = function () { setFixMode(!fix.on); };
  keepButton.onclick = keep;
  window.addEventListener("keydown", function (ev) {
    if ((ev.metaKey || ev.ctrlKey) && !ev.altKey && ev.key.toLowerCase() === "s" && (fix.on || unsaved())) {
      ev.preventDefault();
      keep();
    }
  });
  window.addEventListener("beforeunload", function (ev) {
    if (!unsaved()) return;
    ev.preventDefault();
    ev.returnValue = "";
  });
})();
</script>
</body>
</html>
AGENT_LAZYPACK_REPORT_PAGE_ASSETS_REPORT_SHELL_HTML_DC615C12A5

# report-page/references/visual-patterns.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/report-page/references/visual-patterns.md")"
cat > "{{SYNC_ROOT}}/skills/report-page/references/visual-patterns.md" <<'AGENT_LAZYPACK_REPORT_PAGE_REFERENCES_VISUAL_PATTERNS_MD_3861DC5CDF'
# 動手排版時查的細節

`SKILL.md` 管「這頁要回答什麼、照什麼順序」；這份管「用什麼畫、數字怎麼量、交出去前看什麼」。`assets/report-shell.html` 是一張挑選頁，下表標「範本有」的元件直接複製那一段來改；標「貼下面片段」的在本檔後面。

## 一、先想讀者要做哪種比較

挑元件不是看手上資料長什麼樣，而是看**讀者要拿什麼跟什麼比**。同一份數字，要他「看哪個大」和要他「看有沒有變好」會用不同的元件。

| 讀者要做的比較 | 用 | class | 範例在哪 | 用的時候 |
| :-- | :-- | :-- | :-- | :-- |
| 哪幾項在等我 | 球在誰的標記 | `.chip.yours`（球在你）`.mine`（球在我）`.landed`（已落地）`.dropped`（不做） | 範本有 | 只有外框與字有顏色，不鋪底色；一個項目一個標記；這四個 class 只用來標球在誰 |
| 這是哪個方案 | 方案標籤 | `.chip.pick`（建議的）`.chip.plain`（其他） | 範本有 | 並排卡左上角用；不要拿球在誰的四個 class 來標方案 |
| 當初的要求做到沒 | 要求對照表 | 表格包 `.scroll` | 貼下面片段 | 交接頁用；一列一條要求 |
| 一個數字夠不夠好 | 數字卡 | `.kpis` `.kpi` | 範本有 | 大字是數字，小字寫它是什麼、跟誰比 |
| 前後差多少 | 兩列橫條，或數字卡寫「原本 → 現在」 | `.bars` `.bar` | 範本有 | 上列原本、下列現在；單位與量法兩列要一樣 |
| 誰大誰小、差幾倍 | 橫條 | `.bars` `.bar`，長度是 `.track` 上的 `style="--share:N%"` | 範本有 | 最長那條當 100%；實際數值寫在右邊，不讓人用目測估 |
| 兩三個方案的樣子或取捨 | 並排卡 | `.cards` `.card`，樣本放 `.sample`，代價放 `.cost` | 範本有 | 每張卡的欄位一樣多、順序一樣，才比得起來 |
| 方案很多，或每個方案有很多欄 | 表格 | 外面包 `.scroll` | 範本有 | 一列一個方案；最重要的兩欄放最左 |
| 候選成品放到它會出現的地方，看起來怎樣 | 並排卡，樣本換成一小塊模擬的使用場景 | `.cards` `.card` `.sample` | 見下方〈放進實際出現的地方比〉 | 每個候選放進同一格、鄰居相同；寫明模擬的依據 |
| 很多人看過方案之後該選哪個 | 並排卡或表格，多一組回饋欄 | 同上兩列 | 見下方〈有多人回饋時〉 | 票數、理由分類與共同元素分開寫 |
| 門檻或參數設在哪裡，各要承擔什麼 | 參數切換小實驗 | `.trial` | 貼下面片段 | 資料是真實紀錄，寫死在頁內；只有要讀者自己選門檻時才用 |
| 這個數字在我這台量出來也一樣嗎 | 重新量一次的按鈕 | `.remeasure` | 貼下面片段 | 只給在瀏覽器裡量得到的數字用；原本量到的值照樣寫在頁面上 |
| 現在走到哪一步 | 階段條 | `.stages` `.stage`，箭頭 `.next`，目前那格加 `.now` | 範本有 | 外面包 `.scroll`；最多七格，再多就合併 |
| 什麼時候發生什麼 | 時間軸 | `.timeline` | 貼下面片段 | 一點一件事，寫日期與結果 |
| 誰連到誰 | 手寫 SVG | — | 貼下面片段 | 見下方〈畫關係〉 |
| 幾個對象在兩個條件上各落在哪 | 手寫 SVG 落點圖 | — | 貼下面片段 | 見下方〈兩個條件的落點圖〉；最多六七個點，再多改用表格 |
| 想知道細節再看 | 折疊區 | 原生 `<details>` | 範本有 | 規則見 `SKILL.md`〈讀多久看到什麼〉 |
| 拿去直接用 | 複製區 | `.copy`，上方 `.head` 加 `[data-copy]` 按鈕 | 範本有 | `.head` 寫這段要貼到哪裡 |

所有外框共用 `.surface`，要浮起來再加 `.raised`；元件自己只管間距與排列，所以深淺色與個人風格只要改顏色變數一處。段落裡的小標、清單與行內程式碼（`h3`、`ul`、`code`）範本已有基本樣式，直接寫就好。

畫橫條、落點圖或任何手寫的圖表時守五條：一張圖只讓一筆用強調色，其餘用中性色；只用一條數值軸，兩種單位就拆成兩張；數值直接寫在條或點旁邊，不讓讀者去對圖例；要分層次用同一個顏色的深淺，不另外加顏色；資料是編的或簡化過的，圖上寫「示意資料」。

### 可以貼的片段

交接頁的要求對照表（放在 ①；`球在你` 的列排最上面；窄螢幕時這張表會比一屏高，所以結論句下面要先用清單列出 `球在你` 的項目）：

```html
<section class="scroll surface">
  <table>
    <thead><tr><th>球在誰</th><th>當初的要求</th><th>現在的狀況</th><th>怎麼驗的、範圍多大</th></tr></thead>
    <tbody>
      <tr><td><span class="chip yours">球在你</span></td><td>要求原文</td><td>做了什麼、還差什麼</td><td>請你確認＿＿；確認前不算落地</td></tr>
      <tr><td><span class="chip landed">已落地</span></td><td>要求原文</td><td>結果</td><td>範圍寫最前面，再寫量法</td></tr>
    </tbody>
  </table>
</section>
```

走過的彎路（交接頁 ②，排在「沒達成的」後面；一件一列）：

```html
<section class="scroll surface">
  <table>
    <thead><tr><th>哪一批成果受過影響</th><th>那一批現在的狀態（怎麼確認的）</th><th>同類問題之後在哪一步被攔下</th></tr></thead>
    <tbody><tr><td>…</td><td>…</td><td>…</td></tr></tbody>
  </table>
</section>
```

釐清頁的兩堆發現（放在 ①）：

```html
<h3>確定的</h3>
<ul><li>發現一句話（<a href="#">來源</a>）</li></ul>
<h3>還不確定的</h3>
<ul><li>發現一句話；還缺什麼才能確定（<a href="#">來源</a>）</li></ul>
```

時間軸：

```html
<ul class="timeline">
  <li><b>12-08</b>　開始改，先在三篇文章上試</li>
  <li><b>12-10</b>　全部轉完，發現一個問題並修掉</li>
</ul>
```

參數切換小實驗（挑選頁 ②；讀者按不同門檻，看同一批真實紀錄會被怎麼分）。一個點是一筆紀錄，`data-v` 是它的分數，事後確認「其實不該略過」的加 `data-need`；每個門檻一顆按鈕、一句解讀，解讀要寫出這個門檻換來什麼、賠掉什麼：

```html
<section class="surface trial" data-no-fix>
  <p>門檻設在哪裡？按一個看結果（12-01 到 12-13 的實際紀錄，共 13 筆）</p>
  <p class="cuts">
    <button type="button" data-cut="0.15">0.15</button>
    <button type="button" data-cut="0.2" aria-pressed="true">0.20</button>
    <button type="button" data-cut="0.4">0.40</button>
  </p>
  <p class="dots" aria-hidden="true">
    <i data-v="0.04"></i><i data-v="0.08"></i><i data-v="0.11"></i><i data-v="0.17"></i>
    <i data-v="0.18"></i><i data-v="0.19"></i><i data-v="0.26" data-need></i><i data-v="0.33"></i>
    <i data-v="0.38" data-need></i><i data-v="0.52" data-need></i><i data-v="0.61" data-need></i>
    <i data-v="0.74" data-need></i><i data-v="0.9" data-need></i>
  </p>
  <p>略過 <b data-n="skip">6</b> 筆，其中不該略過的 <b data-n="miss">0</b> 筆；照常處理 <b data-n="run">7</b> 筆。</p>
  <p data-read="0.15" hidden>一筆都沒漏，但只省下 3 筆。</p>
  <p data-read="0.2">一筆都沒漏，省下 6 筆。目前建議這個。</p>
  <p data-read="0.4" hidden>多省 3 筆，但有 2 筆該處理的被略過。</p>
</section>
```

```css
.trial{margin-bottom:14px;padding:14px 16px}
.trial .cuts{display:flex;flex-wrap:wrap;gap:8px}
.trial button{padding:2px 12px;font:inherit;color:var(--text);cursor:pointer;background:none;border:1px solid var(--rule);border-radius:999px}
.trial button[aria-pressed="true"]{color:var(--accent);border-color:currentColor;font-weight:600}
.trial .dots{display:flex;flex-wrap:wrap;gap:6px}
.trial .dots i{width:14px;height:14px;border-radius:50%;background:var(--accent)}
.trial .dots i.skip{background:none;border:1.5px solid var(--muted)}
.trial .dots i.miss{background:none;border:2.5px solid var(--stop)}
```

```html
<script>
(function () {
  var blocks = document.querySelectorAll(".trial");
  Array.prototype.forEach.call(blocks, function (block) {
    var buttons = block.querySelectorAll("[data-cut]");
    var show = function (cut) {
      var skip = 0, miss = 0, dots = block.querySelectorAll(".dots i");
      Array.prototype.forEach.call(dots, function (dot) {
        var skipped = Number(dot.getAttribute("data-v")) < Number(cut);
        var missed = skipped && dot.hasAttribute("data-need");
        dot.className = missed ? "skip miss" : skipped ? "skip" : "";
        skip += skipped ? 1 : 0; miss += missed ? 1 : 0;
      });
      block.querySelector('[data-n="skip"]').textContent = skip;
      block.querySelector('[data-n="miss"]').textContent = miss;
      block.querySelector('[data-n="run"]').textContent = dots.length - skip;
      Array.prototype.forEach.call(buttons, function (button) {
        button.setAttribute("aria-pressed", String(button.getAttribute("data-cut") === cut));
      });
      Array.prototype.forEach.call(block.querySelectorAll("[data-read]"), function (line) {
        line.hidden = line.getAttribute("data-read") !== cut;
      });
    };
    Array.prototype.forEach.call(buttons, function (button) {
      button.onclick = function () { show(button.getAttribute("data-cut")); };
      if (button.getAttribute("aria-pressed") === "true") show(button.getAttribute("data-cut"));
    });
  });
}());
</script>
```

- 樣式貼進頁面原本的 `<style>`，程式放在 `</body>` 前。它只換 class、數字與哪一句顯示，不增減元素，所以 `check_report.py --record` 之後照樣比得過。
- 點的顏色只分三種：實心是照常處理、空心是略過、粗紅框是略過了但不該略過。點下面那一行數字是給看不出顏色的人與螢幕閱讀器的，不能省。
- 預設選中的那顆按鈕就是你的建議；結論句仍然要自己寫在第一屏，不能只留給讀者去按。
- 資料筆數少（十幾筆）時在說明寫出期間與筆數，並在折疊區列出每一筆的分數與事後判定；沒有真實紀錄就不要做這個元件，改寫「還沒量」。
- 整塊加了 `data-no-fix`，修字模式不會動到它。

重新量一次的按鈕（放在 ② 那個數字旁邊）。頁面上的數字是在你這台量的，讀者的螢幕、瀏覽器、字型可能不同；數字本身在瀏覽器裡就量得到時，放一顆按鈕讓他當場再量，比請他相信你省事：

```html
<section class="surface remeasure" data-no-fix>
  <p class="probe">這一行就是被量的東西。</p>
  <p>實際套用的字級：<b data-measured>17px</b>（<span data-where>2027-01-01 在 Mac 的 Safari 量的</span>）</p>
  <p><button type="button" data-remeasure>在你的瀏覽器重新量一次</button></p>
</section>
```

```html
<script>
(function () {
  Array.prototype.forEach.call(document.querySelectorAll(".remeasure"), function (block) {
    block.querySelector("[data-remeasure]").onclick = function () {
      var value = getComputedStyle(block.querySelector(".probe")).fontSize;
      block.querySelector("[data-measured]").textContent = value;
      block.querySelector("[data-where]").textContent = "剛剛在這個瀏覽器量的";
    };
  });
}());
</script>
```

- `var value = …` 那一行換成這一頁要量的東西，量法照〈二、數字怎麼來〉的表（套用後的字級與間距、一塊多寬、載入花多久、兩種字型畫出來差幾個像素）。要在別台機器或伺服器上才量得到的數字不放這顆按鈕。
- 你量到的值照樣寫死在頁面上，連同在哪裡量的：讀者不按也看得到結論，按了只換那兩處文字、不增減元素，`check_report.py --record` 之後照樣比得過。
- 讀者量到的和你不同、而且會改變結論時怎麼辦，寫在按鈕下面一句（例如「低於 16px 請回報，我改用另一個方案」）。按鈕沿用頁面原本的按鈕樣式；整塊加 `data-no-fix`。

### 有多人回饋時

方案給一群人看過（票選、留言、問卷）之後再請讀者決定時，只列票數會選錯：最高票的那個可能只是最不討厭，而每個人喜歡它的原因不一樣。回饋資料由使用者貼上或匯出，不登入社群逐則去抓；頁面上不出現留言者的姓名與帳號。

每個方案在並排卡或表格裡多這幾格，順序固定：

| 格子 | 寫什麼 |
| :-- | :-- |
| 票數 | 幾票、佔幾成，旁邊寫總共幾人回覆。不到十個人回覆時寫明「樣本少，只當參考」 |
| 喜歡的理由 | 把理由歸成三到五類，各幾則，每類附一句去掉姓名的原話。沒寫理由的另計，不硬歸類 |
| 不喜歡的理由 | 同樣歸類。只有一兩則但講到看不懂、會誤會的，單獨列出 |
| 提案人原本的偏好 | 讀者自己原本最想要的那一個照樣標出來，票數很低或零票也寫，不藏 |

表的後面接一段**高票方案的共同元素**：前兩三名都有、後段班沒有的東西（例如都用了實物照片、標題都在上方）。這一段才是下一步的依據：

- 共同元素先做進下一版，不直接拿第一名定稿；第一名獨有而其他高票沒有的特色，標成「還不確定是不是加分」。
- 低票方案裡被稱讚的單一元素也列出來，問讀者要不要移植。
- ③「接下來誰動」寫成：照共同元素合一版再給同一群人或讀者看，或讀者直接拍板其中一個；兩條路的代價各寫一句。
- 理由分類是你歸的，分類表放折疊區讓讀者查得到每一則被歸到哪裡。

### 放進實際出現的地方比

候選是會被放進某個版面裡看的成品（書或影片的封面、縮圖、商品圖、標題、圖示、頭像）時，單獨放大看和實際被看到的樣子差很多：在清單裡它只有指甲大，旁邊還排著別人的。這時並排卡的樣本不放原圖，改放一小塊模擬的使用場景（2027-01-01，做法整理自外部教材）。

- **畫場景的簡化版**：平台的清單、搜尋結果、排行榜或手機桌面，用頁內的 HTML 與 CSS 排出格子，縮圖尺寸與間距照實際顯示的大小。只留排列與尺寸，不放平台的商標，也不貼它的介面截圖。
- **候選放進其中一格，其餘格子放同類的既有東西**：讀者自己的舊作，或公開的同類作品縮圖；拿不到就用灰塊加標題佔位，並寫明是佔位。別人的圖只當比較的背景，不改作，這一頁也只給讀者自己看。
- **每個候選一張同樣的模擬**：位置相同、鄰居相同，才比得出差別；候選多時同一張模擬放兩三個位置（最前面、中間、被擠到邊上）。
- **結論寫看到的差別**，不寫「比較好看」：縮到那個大小還讀得出哪幾個字、和鄰居撞不撞色、第一眼落在誰身上。

什麼時候用：候選三個以上而且彼此相近、讀者說單看都不錯選不出來，或成品最後一定是排在別人的東西旁邊被看到。比的是內容或做法（文字方案、流程取捨）、或成品沒有固定出現的版面時不用，照一般並排卡。

模擬是估的：在樣本下面寫依據（哪個平台的哪一種清單、縮圖尺寸是量到的還是估的），不寫成平台實際的畫面。

### 畫關係

東西之間的依賴、資料怎麼流、責任怎麼分這類「要看線怎麼連」的內容，直接在頁面裡手寫 `<svg>`，不引入要另外載入程式庫的圖表語法（會讓檔案變得很大，或者變成要連網才看得到）。

```html
<svg role="img" viewBox="0 0 320 70" style="max-width:320px">
  <title>上傳後先轉檔再發布</title>
  <g fill="none" stroke="currentColor" stroke-width="1.5">
    <rect x="4" y="14" width="88" height="40" rx="8"/><rect x="116" y="14" width="88" height="40" rx="8" stroke="var(--accent)"/><rect x="228" y="14" width="88" height="40" rx="8"/>
    <path d="M92 34h24M204 34h24"/>
  </g>
  <g fill="currentColor" font-size="13" text-anchor="middle"><text x="48" y="39">上傳</text><text x="160" y="39">轉檔</text><text x="272" y="39">發布</text></g>
</svg>
```

線與字用 `currentColor` 或頁面的顏色變數，切深淺色才會跟著變；要讀者看哪裡就只有那裡用強調色。圖下面用一句話講這張圖的結論。

### 兩個條件的落點圖

幾個對象要同時看兩個條件（例如花的時間與答對幾成），讀者想知道的是「誰在哪一角」時，畫一張兩軸的落點圖，同樣手寫 `<svg>`：

```html
<svg role="img" viewBox="0 0 340 230" style="max-width:440px">
  <title>三種做法各花多久、答對幾成</title>
  <path d="M44 16v170h280" fill="none" stroke="currentColor" stroke-width="1"/>
  <g fill="currentColor" font-size="11">
    <text x="44" y="10">答對幾成（越上面越好）</text>
    <text x="324" y="218" text-anchor="end">每篇花幾秒（越右越慢）</text>
    <text x="38" y="186" text-anchor="end">60%</text><text x="38" y="26" text-anchor="end">100%</text>
    <text x="44" y="202">0</text><text x="324" y="202" text-anchor="end">60 秒</text>
  </g>
  <g fill="currentColor">
    <circle cx="100" cy="126" r="5"/><circle cx="268" cy="42" r="5"/>
    <circle cx="156" cy="76" r="6" fill="var(--accent)"/>
  </g>
  <g fill="currentColor" font-size="12">
    <text x="110" y="130">做法甲　12 秒，74%</text>
    <text x="258" y="46" text-anchor="end">做法乙　48 秒，94%</text>
    <text x="166" y="80">做法丙　24 秒，86%</text>
  </g>
</svg>
```

- 兩條軸各寫量的是什麼、單位、哪一邊比較好，並標出兩端的數值；軸不從 0 開始時把起點寫出來。
- 每個點旁邊寫名稱與兩個數值，不讓讀者用目測估；要讀者看的那一點才用強調色。
- 點的位置照數值換算：橫向 `44 + (值 − 軸起點) ÷ 軸長 × 280`，縱向 `186 − (值 − 軸起點) ÷ 軸長 × 170`。
- 同一條軸上的數值要來自同一種量法、同一個來源。來源不同的不放進同一張圖，改成分開列並註明出處。
- 沒有數值的對象不畫點，在圖下面寫「＿＿還沒量」或「待查證」。圖下面同樣用一句話講結論。

### 截圖模式

讀者要把頁面截圖貼到別處時，右上角的按鈕與結論下面的導覽列會入鏡。需要時把下面這段貼在 `</body>` 前、範本原本的 `<script>` 後面：網址後面加 `?shot` 開啟的頁面不顯示這些東西，按 Esc 恢復。

```html
<script>
(function () {
  var HIDDEN = ".tool,.jump,.fix-note,[data-copy]{display:none!important}";
  function sheet() { return document.querySelector("style[data-shot]"); }
  function setShot(on) {
    var now = sheet();
    if (on && !now) {
      now = document.createElement("style");
      now.setAttribute("data-shot", "");
      now.setAttribute("data-transient", "");
      now.textContent = HIDDEN;
      document.head.appendChild(now);
    } else if (!on && now) {
      now.remove();
    }
  }
  if (/[?&]shot(?:[=&]|$)/.test(location.search)) setShot(true);
  var button = document.querySelector("[data-shot-toggle]");
  if (button) button.onclick = function () { setShot(true); };
  window.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape" && sheet() && !document.querySelector(".fix-box")) setShot(false);
  }, true);
}());
</script>
```

- 隱藏是靠一段臨時加進 `<head>` 的樣式，帶 `data-transient`，修字存檔時會被拿掉；所以在截圖模式下按 ⌘S／Ctrl+S 存檔，存出來的檔仍然有按鈕與導覽列。不要改成在 `<body>` 或 `<html>` 上加 class：那會被一起存進檔案。
- 想在頁面上放一顆進入的按鈕時，在其他工具按鈕後面加 `<button class="tool shot" type="button" data-shot-toggle aria-label="截圖模式：隱藏按鈕與導覽，按 Esc 恢復" title="截圖模式">▣</button>`，樣式加 `.tool.shot{top:146px}`，窄螢幕那組再加 `.tool.shot{top:auto;bottom:14px;right:146px}`。沒有實體鍵盤的裝置按不了 Esc，要重新整理才恢復，所以手機上用網址參數就好，不放按鈕。
- 修字小框開著時按 Esc 只取消那次修字，再按一次才離開截圖模式。
- 內容本身不會變：折疊區、複製區的文字都照原樣，只少了操作用的東西。截圖前先把要入鏡的折疊區打開。

### 頁面很長時

超過五個段落時，在結論句下面放一列站內連結（範本的 `.jump`），點了跳到那一段；每個段落標題要有 `id`，而且整頁不重複。`check_report.py` 會拿這列連結去對 `id`：連結指到的 `id` 不在頁面上是 FAIL，同一個 `id` 出現兩次是 WARN。改段落標題的 `id` 或刪掉一段時，連結要一起改；刪掉一段之後，確認少的就是要刪的，再跑 `check_report.py --record --accept-fewer`。還沒有網址的來源連結先寫 `href="#"`（不會被檢查），不要編一個 `#名字`。不做固定在旁邊的目錄：它在窄螢幕會壓到內容，而讀者需要的只是「跳到我要看的那段」。

## 二、數字怎麼來

頁面上的數字只有兩種：量出來的，或標明「還沒量」的。讀者看到一個數字會有四個疑問，頁面要先替他答完，答案放在數字旁邊的折疊區：

1. **這是實際跑出來的，還是看設定推的？** 一律量實際生效的結果。設定有預設值、有覆蓋、有環境差異，讀檔案推算出來的常常不是真正在跑的值。
2. **換一台、換一筆資料還會一樣嗎？** 寫明在什麼環境量的（裝置、瀏覽器或版本、資料量），以及只量了哪些範圍。只量一筆就說只量一筆。
3. **這個差距會不會只是誤差？** 量幾次、取哪個值（中位數比平均不容易被一次異常帶走）；前後兩個數字用同一種量法。
4. **這個數字量的是哪一段、沒算進去的是什麼？** 寫數字之前先講它從哪裡量到哪裡。例如「每秒輸出幾個字」只算開始出字之後，不含前面思考與來回呼叫工具的時間；「處理一篇 20 秒」含不含排隊與上傳。量到的那一段和讀者實際等的時間對不上時，兩個都寫（量測值與實際用起來的感受各是多少、差在哪一段），不挑一個；差距會隨情況變的寫成區間，不寫單一數字。

不是自己量的外部事實另外還有一個疑問：**這是哪一天的事？** 價格、方案內容、開放地區、版本、平台規定、別人公布的數字，過幾週就可能不同。

- 這類事實在數字或句子後面直接寫查證日期，例如「免費方案每天 50 次（2026-12-30 查官方說明頁）」，並連到查的那一頁。
- 頁尾用一句話總交代：哪些數字是這次自己量的、哪些是外部資料、外部資料各在哪一天查；來源連結多的頁，再寫一句連結是哪一天核對能打開的。
- 沒有查、只是記得的，寫「未查證」，不寫日期。讀者隔一段時間再打開這頁時，靠這些日期判斷要不要重查。
- 自己數出來、但之後會變的盤點數字（有幾個檔、幾則筆記、幾個技能、幾筆待辦）同樣寫日期：數字旁寫盤點日，折疊區寫怎麼數的（指令或條件）與排除了什麼。例如「技能 96 個（2026-12-30 盤點；只算有 `SKILL.md` 的資料夾，不含備份）」。

常用的量法：

| 量什麼 | 怎麼量 |
| :-- | :-- |
| 檔案或資料夾多大、有幾筆 | 指令直接數：`du -sh`、`wc -l`、`find … \| wc -l` |
| 一個動作花多久 | 同一個指令跑幾次計時；網頁用瀏覽器的 `performance.getEntriesByType("navigation")` 與 `"paint"` |
| 網頁上實際套用的字級、顏色、間距 | `getComputedStyle(元素)` 讀對應屬性 |
| 兩種字型或字重有沒有差 | 比畫出來的像素：同一段字用兩種設定各畫一張（canvas 或截圖），數有幾個像素不同。不比寬度：中文字不論粗細多半佔同樣寬的一格，量寬度會得到「沒差」 |
| 版面上兩塊隔多遠、一塊多寬 | 各取 `getBoundingClientRect()` 再相減 |
| 傳了多少東西 | 瀏覽器開發者工具的網路面板，關掉快取再載入 |

## 三、交出去前自己看一遍版面

`check_report.py` 只看得到一部分，其餘要用眼睛看。分兩組：

**顏色有沒有在說話**（顏色只該回答「球在誰」與「重點在哪」）

- 每一塊各用一種顏色，或者球在誰的四個標記顏色被拿去做別的事。
- 只做了深色或只做了淺色，或其中一種底下標記看不清楚。
- 用粗的彩色邊線強調一張卡或一列（左邊線 3px 以上 `check_report.py` 會印 WARN；時間軸那種 1～2px 的中性細線不算）。要強調就用標記，或讓那張卡浮起來。
- 裝飾比內容搶眼：漸層標題、很大的圖示、每段開頭一個表情符號。

**排列有沒有在幫忙比**

- 每個段落長得一樣（例如每段都是三張卡），代表沒有先想讀者要做哪種比較。
- 並排的卡片欄位不一樣多，或順序不同，讀者得自己對。
- 表格、清單與長句置中；只有標題與短句適合置中。
- 提醒框超過兩個。真正重要的話放進結論句。
- 標點被擠窄（開了 `palt`），或為了某個效果內嵌了整套字型。從別處搬來的樣式原本開著 `palt` 時，拿掉之後中文會整段變寬（標點越多差越多），原本剛好排滿的地方會多折一行或擠出去：表格欄寬、並排卡的標題、數字卡的大字、寫死寬度的按鈕都重看一次，375px 寬再看一次。頁面用系統字型；真的要比較字型本身才內嵌，而且先確認那款字的授權允許網頁內嵌、只放頁面用到的字。切法（要有 `uv`；第一次執行會從 PyPI 抓 `fonttools` 與 `brotli`，不會裝進系統）：

  ```bash
  uvx --from fonttools --with brotli pyftsubset <字型檔> --text-file=<頁面用到的字.txt> --flavor=woff2 --output-file=<輸出.woff2>
  ```

  切之前先確認拿到的真的是那款字，不看檔名：下載或轉存來的檔案可能是別款字改了檔名，或只有幾百個字的精簡版。下面這行印出檔案裡記的字族名稱、完整名稱與收了幾個字，和預期不符就停下來換檔（繁體中文的完整字型通常上萬字）：

  ```bash
  uvx --from fonttools python -c "import sys;from fontTools.ttLib import TTFont;f=TTFont(sys.argv[1],fontNumber=0,lazy=True);n=f['name'];print(n.getDebugName(1),'|',n.getDebugName(4),'|',len(f.getBestCmap()),'個字')" <字型檔>
  ```

  把頁面會出現的字存成一個文字檔再切；切完用 `base64 -i <輸出.woff2>` 轉成文字，放進 `@font-face` 的 `src:url(data:font/woff2;base64,…)`。切完先看檔案大小：幾十個字通常只有幾 KB，上百 KB 代表沒切到。
AGENT_LAZYPACK_REPORT_PAGE_REFERENCES_VISUAL_PATTERNS_MD_3861DC5CDF

# report-page/scripts/check_report.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/report-page/scripts/check_report.py")"
cat > "{{SYNC_ROOT}}/skills/report-page/scripts/check_report.py" <<'AGENT_LAZYPACK_REPORT_PAGE_SCRIPTS_CHECK_REPORT_PY_94A7EC11E1'
#!/usr/bin/env python3
"""Check a report page against the report-page hard rules that a script can see.

FAIL (exit 1):
  - loads an external stylesheet, script, font, image, frame or media by http(s) URL,
    including SVG <image>/<use> href or xlink:href, CSS url() written with &quot; entities,
    and an inline script that imports from or fetch()es a network URL
    (links in <a href> are fine; they point readers at sources, and so are
    <link rel="canonical"> / rel="alternate", which only name an address)
  - embeds audio or video as base64
  - uses font-feature-settings "palt"
  - lacks dark-mode tokens in all three places, or lacks a theme toggle
  - lacks <title> or a viewport meta tag
  - is structurally cut off (what a bad search-and-replace on the file leaves behind):
    a <style>, <script> or <main> that never closes, no <body>, no closing </body> or
    </html>, a <body> or <main> with no readable text, or an inline script (plain or
    type="module") that does not parse (checked with `node --check`; when node is
    missing or cannot be run this is a WARN saying so)
  - has a link inside the page, <a href="#x">, whose target is gone: no element has
    id="x" (or <a name="x">). This is how a jump list shows that the section it points
    at was cut out. href="#" and href="#top" always work and are not checked. It is
    only a WARN when the page may make the target itself or reads the name as a route:
    the name has "/", "=" or "!" in it (#/tab/2, #tab=2, #!), an inline script spells
    the name out, sets an id (.id = or setAttribute("id") or reads the address
    (hashchange, location.hash), or the id sits only inside a <template>
  - has fewer parts than its recorded outline. --record writes into <head>, as
    <meta name="report-outline" content="h2=3 p=9 ...">, how many of each OUTLINE_KINDS
    part <main> holds (<body>, when there is no <main>): headings, paragraphs, lists, table
    rows and cells, boxes, links and other marks inside a line, pictures, and the shapes
    and text of an <svg> drawing. When any kind is now fewer, a piece was cut out or
    replaced by other kinds (a div rewritten as article counts too), even if every tag
    still pairs up. More is fine. On a page with no script that changes <main>, a fix-mode
    save still passes: it changes words only. A page whose own script changes <main> when
    it loads can be saved with fewer parts.
    A page that lost its record is held to the newest earlier copy that has one: the
    _history/ folder serve_report.py keeps, then the last git commit
  - has a Chinese character written right next to a Latin letter or a digit, either way round, in the
    readable text (打開Claude Code的設定, 第3章; full-width letters and digits count too). Each place is
    listed with the line it is on, 30 at most, then how many more. One half-width space belongs there.
    Three ways out: --fix-spacing puts the spaces in (text nodes only, every other byte of the file stays);
    words the user gave verbatim get data-verbatim or data-spacing-ignore on their element (not "false");
    --allow-spacing PIECE REASON waives the places inside PIECE (repeatable). PIECE is what the FAIL line
    lists, whole, or at least one character on each side of the place; a place at the edge of PIECE is
    still reported. A NOTE line says how many places each piece waived in each file and on which lines.
    An empty piece or reason, or a piece with no such place in it ("AI", "3"), waives nothing and is
    itself a FAIL.
    Not looked at: script, style, textarea, code, pre, kbd, samp, var, sub, sup, math, blockquote, q,
    template, noscript, attribute values, elements whose class has the whole word katex / mathjax / math /
    formula / code / verbatim, and inside the text 「」『』 quotations, e-mail addresses, `code`, $math$,
    {{fields}}, and, Chinese inside them included: URLs and domains, link targets, [[wiki links]], #tags,
    @handles, paths and file names. A number badge that opens its element (<span class="num">1</span>
    followed by text or by another inline element) is not a place.
    Dates and ratios (3/31, 24/7), counts (共3堂) and words in plain "..." quotes are reported
WARN:
  - an element that is skipped for spacing (<script>, <blockquote>, data-verbatim ...) and never closes
    before the end of the file: the text after it was not checked for spacing
  - CSS whose braces do not pair up, or a theme or fix button with no inline script
    that mentions it (both can be a cut-off file, both can be a page written another
    way, so look before shipping)
  - the same id on more than one element (a link to it reaches only the first one);
    ids inside <template> are not on the page and are left out of this count
  - an SVG <use href="#x"> whose id is not on the page (the shape will not draw)
  - file larger than 1.5 MB, or a single base64 image larger than 200 KB
  - a <details> whose <summary> only says "more" instead of what it reveals
  - a left border 3px or wider (border-left, border-left-width, border-inline-start):
    a thick coloured stripe used as emphasis; use a thin outline, a shadow or a chip
  - sample words of assets/report-shell.html still on the page (in the title or the readable
    text, not in scripts or styles): 報告標題, 項目 A, 方案名稱, YYYY, ＿＿, and the sample
    figure 0.9s when its sample caption (量 5 次取中位數) is there too. A real 0.9s alone, or
    a word such as 方案名稱對照, is not reported
  - the page's --accent is still the colour of assets/report-shell.html (read from the shell
    each time, light or dark): the shell default was never swapped. Swap it when the personal
    style file defines a colour; ignore this line when the user asked for the default this time
  - a recorded outline with pieces that are not kind=number for a known kind, or name a
    kind twice (those pieces are not compared), or a page with more than one record
  - a record that is gone from the page while an earlier copy still has one, and no
    part is fewer than that copy's record
NOTE (passing is not affected): no record on the page and none in an earlier copy

HTML comments, and /* */ comments inside <style>, <script> and style="" attributes, are
removed before checking, so a dark-mode block or toggle that exists only in a comment does
not count, and a commented-out border does not warn.

What it cannot see, and you still have to check by eye: horizontal scrolling at 375px,
whether samples are really rendered, whether numbers were measured, whether each option
states its cost. It also cannot see a piece cut out of the middle of <main> when the tags
around the hole still pair up, no link in the page pointed into the lost piece and no
outline was recorded (or the record was lost with no earlier copy keeping it); nor, on a
recorded page, a cut that took out only words, line breaks (<br>) or parts that are not
counted (form fields, <math>, <svg> definitions such as <defs> and gradients), a cut made
before --record, or one made up for by as many new parts of the same kinds in the same
edit. Read the page after editing it.

Parts are counted on the page as a browser splits it into tags (see browser_view), so every
Python version counts the same: the tests compare 3.9 to 3.15 on markup that the versions
read differently. For markup stranger than that, record and check with the same Python.

Usage: python3 check_report.py <report.html> [more.html ...]
       python3 check_report.py --fix-spacing <report.html> [more.html ...]
       python3 check_report.py --allow-spacing PIECE REASON <report.html> [more.html ...]
       python3 check_report.py --record [--accept-fewer] <report.html> [more.html ...]
         checks, then writes the outline; refused while anything else FAILs. Run it when the
         page is complete. When the page has fewer parts than its record it is refused too:
         compare the page with _history/ or git first, and only when the parts were taken out
         on purpose run it again with --accept-fewer, which prints what it accepted.
         A link is followed and the file it points at is written (the output says which); a
         read-only file and a file with other hard links are left alone; extended attributes
         such as Finder tags are not carried over to the rewritten file.
"""
from __future__ import annotations

import contextlib
import errno
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

NET = r"(?:https?:)?//"  # also catches protocol-relative //cdn.example.com
EXTERNAL = [
    (r"<script\b[^>]*\bsrc\s*=\s*[\"']?" + NET, "external <script>"),
    (r"<(?:img|iframe|video|audio|source|embed|object|track)\b[^>]*\b(?:src|data|poster)\s*=\s*[\"']?" + NET,
     "external media or frame"),
    (r"<(?:image|use|feimage)\b[^>]*\b(?:xlink:)?href\s*=\s*[\"']?" + NET, "SVG <image>/<use> from the network"),
    (r"\bsrcset\s*=\s*[\"'][^\"']*" + NET, "srcset pointing at the network"),
    (r"@import\s+(?:url\()?\s*[\"']?" + NET, "CSS @import from the network"),
    (r"url\(\s*[\"']?" + NET, "CSS url() from the network"),
]
# Checked only inside inline <script> bodies, so prose that mentions them is not caught.
SCRIPT_NET = [
    (r"\bimport\b[^;]*?\bfrom\s*[\"'`]" + NET + r"|\bimport\s*\(?\s*[\"'`]" + NET,
     "inline script imports from the network"),
    (r"\bfetch\s*\(\s*[\"'`]" + NET, "inline script fetch()es from the network"),
]
# <link rel=...> values that only name an address and load nothing.
LINK_ADDRESS_ONLY = {"canonical", "alternate"}
LINK_LOADS = {"stylesheet", "icon", "preload", "modulepreload", "prefetch", "manifest"}
LINK_TAG = re.compile(r"<link\b[^>]*>", re.I)
LINK_HREF = re.compile(r"\bhref\s*=\s*[\"']?" + NET, re.I)
LINK_REL = re.compile(r"\brel\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s>]+))", re.I)
HTML_COMMENT = re.compile(r"<!--.*?(?:-->|\Z)", re.S)
BLOCK_COMMENT = re.compile(r"/\*.*?(?:\*/|\Z)", re.S)
STYLE_OR_SCRIPT = re.compile(r"(<(style|script)\b[^>]*>)(.*?)(</\2\s*>)", re.I | re.S)
STYLE_ATTR = re.compile(r"(\bstyle\s*=\s*)(\"[^\"]*\"|'[^']*')", re.I)
ENTITY = re.compile(r"&(?:#[0-9]+|#x[0-9a-f]+|[a-z][a-z0-9]*);?", re.I)
SCRIPT_BODY = re.compile(r"<script\b(?![^>]*\bsrc\s*=)[^>]*>(.*?)</script\s*>", re.I | re.S)
# border-left: 4px solid red / border-left-width: .25rem / border-inline-start: 3px solid ...
LEFT_BORDER = re.compile(
    r"border-(?:left|inline-start)(?:-width)?\s*:\s*([^;}\"'>]*)", re.I)
WIDTH = re.compile(r"(?<![\w.-])(\d*\.?\d+)(px|rem|em)\b", re.I)
VAGUE_SUMMARY = {"更多", "更多資訊", "詳情", "詳細", "展開", "more", "details", "show more", "click"}


def decode_entities(text: str) -> str:
    """Decode character references, but keep &lt; &gt; &amp; so escaped markup stays text."""
    def one(match: re.Match) -> str:
        char = html.unescape(match.group(0))
        return match.group(0) if char in {"<", ">", "&"} else char
    return ENTITY.sub(one, text)


def strip_comments(text: str) -> str:
    """Drop HTML comments, and /* */ comments inside <style>, <script> and style attributes."""
    text = HTML_COMMENT.sub("", text)
    text = STYLE_OR_SCRIPT.sub(
        lambda m: m.group(1) + BLOCK_COMMENT.sub("", m.group(3)) + m.group(4), text)
    return STYLE_ATTR.sub(lambda m: m.group(1) + BLOCK_COMMENT.sub("", m.group(2)), text)


def prepare(text: str) -> str:
    return decode_entities(strip_comments(text))


def external_links(text: str) -> int:
    """Count <link> tags that pull a resource from the network."""
    count = 0
    for tag in LINK_TAG.findall(text):
        if not LINK_HREF.search(tag):
            continue
        rel_match = LINK_REL.search(tag)
        rels = set((next((g for g in rel_match.groups() if g is not None), "") if rel_match else "")
                   .lower().split())
        if rels & LINK_ADDRESS_ONLY and not rels & LINK_LOADS:
            continue
        count += 1
    return count


SCRIPT_KINDS = {"": "plain", "text/javascript": "plain", "application/javascript": "plain",
                "module": "module"}
OUTLINE_NAME = "report-outline"  # <meta name="report-outline" content="h2=3 p=9 ..."> written by --record
# The parts whose number is recorded. When a browser reads a page back in (fix mode saves what
# the browser holds) it may add one of these but never drops one, and fix mode only changes text.
OUTLINE_KINDS = (
    "h1", "h2", "h3", "h4", "h5", "h6", "p", "blockquote", "pre", "hr", "ul", "ol", "li", "dl", "dt", "dd",
    "table", "caption", "tr", "th", "td",
    "header", "footer", "nav", "section", "article", "aside", "div", "details", "summary", "figure", "figcaption",
    "a", "span", "strong", "em", "b", "i", "u", "s", "mark", "small", "sub", "sup", "code", "kbd", "abbr",
    "cite", "q", "time", "del", "ins", "button", "label",
    "img", "picture", "svg", "canvas", "video", "audio", "iframe",
    # drawing inside an <svg>; <image> is left out because outside an <svg> a browser renames it <img>
    "g", "rect", "circle", "ellipse", "line", "polyline", "polygon", "path", "text", "tspan", "use")
IN_TABLE_ONLY = {"caption", "tr", "th", "td"}  # outside a table a browser drops them
# what a browser reads as plain text up to the matching end tag (plaintext: to the end of the file)
RAW_TEXT = ("script", "style", "textarea", "title", "xmp", "iframe", "noembed", "noframes", "noscript", "plaintext")
CLOSED_OFF = {"select", *RAW_TEXT}  # nothing inside these counts (a browser drops most of what is in a <select>)
OUTLINE_ITEM = re.compile(r"([a-z][a-z0-9]*)=(\d+)")
SHRANK = "fewer parts than"
ATTRIBUTE = re.compile(r"""[\s/]*([^\s"'>/=]+)(?:\s*=\s*("[^"]*"|'[^']*'|[^\s>]*))?""")
TAG_REST = re.compile(r"""(?:[^>"']|"[^"]*"|'[^']*')*>""")  # the rest of a tag, quoted values may hold ">"
VIEW_MARK = re.compile(r"<(?:!--|!|\?|/[A-Za-z]?|[A-Za-z])")
ALWAYS_THERE = {"", "top"}  # href="#" and href="#top" go to the top of any page
ROUTE_MARKS = set("/=!")  # #/tab/2, #tab=2, #!: an address a script reads, not a place on the page
# an inline script that gives elements an id, or that reads the part after "#" itself
MAKES_TARGETS = re.compile(r"\.id\s*=(?!=)|setAttribute\(\s*[\"'`]id[\"'`]|hashchange|location\.hash")
# compiles a plain script without running it; unlike `node --check` it does not wrap the
# code in a function, so a `return` outside any function is the error it is in a browser
COMPILE_ONLY = ('const fs = require("fs"), vm = require("vm");'
                'new vm.Script(fs.readFileSync(process.argv[1], "utf8"), {filename: process.argv[1]});')


class Outline(HTMLParser):
    """Counts opening and closing tags, and the readable characters inside <body>.

    It also collects the CSS, each inline script as one piece with its kind ("plain" or
    "module"), every id, and every link that points inside the page.
    """

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.opened: Counter = Counter()
        self.closed: Counter = Counter()
        self.readable = 0
        self.main_readable = 0
        self.in_main = 0
        self.inside: list[str] = []
        self.css: list[str] = []
        self.scripts: list[list[str]] = []  # [kind, body] for each inline script
        self.kind = ""  # kind of the script being read, "" when it is not one we parse
        self.buttons: set = set()
        self.ids: Counter = Counter()
        self.names: set = set()
        self.jumps: list[str] = []
        self.shapes: list[str] = []  # ids that SVG <use> elements draw
        self.in_template = 0
        self.kept_aside: set = set()  # ids inside <template>: not on the page until a script copies them

    def handle_starttag(self, tag, attrs):
        self.opened[tag] += 1
        given = dict(reversed(attrs))  # an attribute written twice: the first one counts, as in a browser
        self.buttons |= given.keys() & {"data-theme-toggle", "data-fix-toggle", "data-fix-keep"}
        if tag == "template":
            self.in_template += 1
        where = (given.get("href") or given.get("xlink:href") or "").strip()
        if self.in_template:
            if given.get("id"):
                self.kept_aside.add(given["id"])
        else:
            if given.get("id"):
                self.ids[given["id"]] += 1
            if tag in {"a", "area"}:
                if given.get("name"):
                    self.names.add(given["name"])
                if where.startswith("#"):
                    self.jumps.append(where[1:].split(":~:")[0])  # ":~:text=" marks words, not a place
            elif tag == "use" and where.startswith("#"):
                self.shapes.append(where[1:])
        if tag == "main":
            self.in_main += 1
        if tag == "script":
            wanted = SCRIPT_KINDS.get((given.get("type") or "").strip().lower(), "")
            self.kind = "" if "src" in given else wanted
            if self.kind:
                self.scripts.append([self.kind, ""])
        if tag in {"body", "style", "script"}:
            self.inside.append(tag)

    def handle_endtag(self, tag):
        self.closed[tag] += 1
        if tag == "main" and self.in_main:
            self.in_main -= 1
        if tag == "template" and self.in_template:
            self.in_template -= 1
        if tag == "script":
            self.kind = ""
        if tag in self.inside:
            while self.inside and self.inside.pop() != tag:
                pass

    def handle_data(self, data):
        where = self.inside[-1] if self.inside else ""
        if where == "body":
            self.readable += len(data.strip())
            if self.in_main:
                self.main_readable += len(data.strip())
        elif where == "style":
            self.css.append(data)
        elif where == "script" and self.kind:
            self.scripts[-1][1] += data  # the parser may hand one script over in several pieces


def script_errors(scripts) -> tuple[list[str], str]:
    """Check each inline script with `node --check`.

    scripts holds (kind, body) pairs. Returns the syntax errors found, and a reason when
    some script could not be checked at all ("" when every one was).
    """
    found: list[str] = []
    todo = [(number, kind, body) for number, (kind, body) in enumerate(scripts, 1) if body.strip()]
    if not todo:
        return found, ""
    node = shutil.which("node")
    if not node:
        return found, "node is not installed"
    unchecked = ""
    for number, kind, body in todo:
        # .mjs makes node read it by the rules of <script type="module">
        ending = ".mjs" if kind == "module" else ".cjs"
        with tempfile.NamedTemporaryFile("w", suffix=ending, encoding="utf-8", delete=False) as draft:
            draft.write(body)
        how = ["--check", draft.name] if kind == "module" else ["-e", COMPILE_ONLY, draft.name]
        try:
            ran = subprocess.run([node, *how], capture_output=True, text=True, timeout=30)
        except (OSError, subprocess.SubprocessError) as err:
            unchecked = f"node could not be run ({type(err).__name__})"
            continue
        finally:
            Path(draft.name).unlink(missing_ok=True)
        if ran.returncode:
            reason = next((ln.strip() for ln in ran.stderr.splitlines() if "Error" in ln), "syntax error")
            found.append(f"inline script {number} does not parse ({reason}); part of it is probably missing")
    return found, unchecked


# one pass, so a quote inside a comment and a comment mark inside a string are both read right
CSS_NOT_CODE = re.compile(
    r"/\*.*?(?:\*/|\Z)"                                   # a comment
    r"|\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'"         # a string, with \" and \' inside
    # url(...) written without quotes; it holds no "(" and is short, which also keeps a
    # long run of unclosed "url(" from being scanned to the end once for each of them
    r"|\burl\(\s*[^\"'\s()][^()\n]{0,4096}\)",
    re.S | re.I)


def css_braces(css: str) -> tuple[int, int]:
    """How many { and } the CSS has outside comments, strings and unquoted url()."""
    code = CSS_NOT_CODE.sub("", css)
    return code.count("{"), code.count("}")


def anchor_findings(outline: Outline, code: str) -> tuple[list[str], list[str]]:
    """Links inside the page whose target is gone (fail), and ids used twice (warn).

    A missing target only warns when the page may still make it or never meant a place:
    see the module docstring for the cases.
    """
    targets = set(outline.ids) | outline.names
    makes_targets = bool(MAKES_TARGETS.search(code))
    lost: list[str] = []
    maybe: list[str] = []
    for name in dict.fromkeys(outline.jumps):  # each name once, in page order
        plain = unquote(name)
        if name.lower() in ALWAYS_THERE or name in targets or plain in targets:
            continue
        excused = (makes_targets or ROUTE_MARKS & set(plain) or plain in outline.kept_aside
                   or any(mark + plain + mark in code for mark in "\"'`"))
        (maybe if excused else lost).append(name)
    fails: list[str] = []
    doubts: list[str] = []
    if lost:
        fails.append(f"{len(lost)} link(s) inside the page point at an id that is not there "
                     f"({', '.join('#' + n for n in lost[:5])}); the section they jump to is missing or lost its id")
    if maybe:
        doubts.append(f"{len(maybe)} link(s) inside the page point at an id that is not in the markup "
                      f"({', '.join('#' + n for n in maybe[:5])}); it looks like a route, or something a script "
                      "or a <template> supplies, so open the page and check that the link still works")
    undrawn = [n for n in dict.fromkeys(outline.shapes) if n and n not in targets and unquote(n) not in targets]
    if undrawn:
        doubts.append(f"{len(undrawn)} SVG <use> element(s) point at an id that is not on the page "
                      f"({', '.join('#' + n for n in undrawn[:5])}); check that the drawing still shows")
    twice = [name for name, count in outline.ids.items() if count > 1]
    if twice:
        doubts.append(f"{len(twice)} id(s) appear more than once ({', '.join(twice[:5])}); "
                      "a link to one reaches only the first, so check for a pasted-twice section")
    return fails, doubts


def blank(piece: str) -> str:
    """Spaces in place of every character but line breaks, so positions and line numbers stay put."""
    return re.sub(r"[^\r\n]", " ", piece)


def tag_end(text: str, start: int) -> int:
    """Where the tag whose name ends at start stops (just past its ">"), or -1."""
    found = TAG_REST.match(text, start)
    if found:
        return found.end()
    close = text.find(">", start)
    return close + 1 if close >= 0 else -1


def browser_view(text: str) -> str:
    """The page as a browser splits it into tags, for counting parts.

    Comments (ended the way a browser ends them: -->, --!>, or right away for <!--> and
    <!--->), bogus comments (<!x>, <?x>, </ x>, <![CDATA[ in HTML) and whatever sits inside
    the RAW_TEXT elements become spaces, and their end tags lose anything after the name.
    Old and new Python versions read those places differently; after this they all see the
    same tags a browser does. Length and line breaks do not change, so a position in the view
    is the same position in the page.
    """
    pieces: list[str] = []
    done = 0
    at = 0
    size = len(text)
    while True:
        mark = VIEW_MARK.search(text, at)
        if not mark:
            break
        start, sign = mark.start(), mark.group(0)
        if sign == "<!--":
            rest = start + 4
            if text.startswith(">", rest):
                end = rest + 1
            elif text.startswith("->", rest):
                end = rest + 2
            else:
                close = re.compile(r"--!?>").search(text, rest)
                end = close.end() if close else size
        elif sign == "<!" and text[start + 2:start + 9].lower() == "doctype":
            at = start + 2
            continue
        elif sign in ("<!", "<?", "</"):
            close = text.find(">", start)
            if close < 0:
                break
            end = close + 1
        else:
            name = re.match(r"[A-Za-z][^\s/>]*", text[start + 1 + sign.startswith("</"):start + 64]).group(0)
            after = start + 1 + sign.startswith("</") + len(name)
            end = tag_end(text, after)
            if end < 0:
                break
            if sign.startswith("</") or name.lower() not in RAW_TEXT:
                at = end
                continue
            name = name.lower()
            pieces.append(text[done:end])
            close = (None if name == "plaintext"
                     else re.compile(r"</%s(?=[\s/>])" % name, re.I).search(text, end))
            if close is None:
                pieces.append(blank(text[end:]))
                done = at = size
                break
            stop = tag_end(text, close.end())
            stop = size if stop < 0 else stop
            pieces.append(blank(text[end:close.start()]))
            pieces.append(close.group(0) + blank(text[close.end():stop - 1]) + text[stop - 1:stop])
            done = at = stop
            continue
        pieces.append(text[done:start])
        pieces.append(blank(text[start:end]))
        done = at = end
    pieces.append(text[done:])
    view = "".join(pieces)
    assert len(view) == len(text)
    return view


class Parts(HTMLParser):
    """Reads browser_view(page): how many of each OUTLINE_KINDS part <main> and <body> hold,
    every recorded outline with where it sits, and where </head> and <body> are."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.main: Counter = Counter()
        self.body: Counter = Counter()
        self.had_main = False
        self.in_main = 0
        self.in_body = False  # a browser puts everything after <body> in the body, even past </body>
        self.tables = 0
        self.in_template = 0
        self.closed_off: list[str] = []  # CLOSED_OFF elements now open, innermost last
        self.records: list[tuple[str, int, int, str]] = []  # (content, line, column, tag as written)
        self.head_end = None  # (line, column)
        self.body_start = None

    def counts(self) -> Counter:
        """The parts in <main>, or in <body> when the page has no <main>."""
        return self.main if self.had_main else self.body

    def handle_starttag(self, tag, attrs):
        if self.closed_off:
            if tag in CLOSED_OFF:
                self.closed_off.append(tag)
            return
        given = dict(reversed(attrs))
        if self.in_body and tag in OUTLINE_KINDS and (tag not in IN_TABLE_ONLY or self.tables):
            self.body[tag] += 1
            if self.in_main:
                self.main[tag] += 1
        if tag == "meta" and not self.in_template and (given.get("name") or "").strip().lower() == OUTLINE_NAME:
            self.records.append((given.get("content") or "", *self.getpos(), self.get_starttag_text()))
        if tag == "body" and self.body_start is None:
            self.body_start = self.getpos()
            self.in_body = True
        self.in_main += tag == "main"
        self.had_main |= tag == "main"
        self.tables += tag == "table"
        self.in_template += tag == "template"
        if tag in CLOSED_OFF:
            self.closed_off.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag in CLOSED_OFF:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if self.closed_off:
            if tag in self.closed_off:  # only the matching end tag closes it
                while self.closed_off.pop() != tag:
                    pass
            return
        if tag == "head" and self.head_end is None:
            self.head_end = self.getpos()
        if tag == "main" and self.in_main:
            self.in_main -= 1
        if tag == "table" and self.tables:
            self.tables -= 1
        if tag == "template" and self.in_template:
            self.in_template -= 1


def read_parts(text: str) -> Parts:
    parts = Parts()
    parts.feed(browser_view(text))
    parts.close()
    return parts


def outline_text(counts: Counter) -> str:
    return " ".join(f"{kind}={counts[kind]}" for kind in OUTLINE_KINDS if counts[kind])


def read_outline(content: str) -> tuple[dict, list[str]]:
    """({kind: number}, the pieces that cannot be used).

    Every space-separated piece has to be kind=number for a kind this script counts; a kind
    written twice is left out altogether, since there is no telling which number is right.
    """
    pieces = content.split()
    found = [OUTLINE_ITEM.fullmatch(piece.lower()) for piece in pieces]
    kinds = Counter(m.group(1) for m in found if m)
    counts: dict = {}
    unusable: list[str] = []
    for piece, m in zip(pieces, found):
        if m and m.group(1) in OUTLINE_KINDS and kinds[m.group(1)] == 1:
            counts[m.group(1)] = int(m.group(2))
        else:
            unusable.append(piece)
    return counts, unusable


def fewer(recorded: dict, now: Counter) -> list[str]:
    return [f"{kind} {count} -> {now[kind]}" for kind, count in recorded.items() if now[kind] < count]


def history_copies(path: Path) -> list[Path]:
    """Earlier versions of this page that serve_report.py kept, newest first (at most 50).

    The history folder sits in the folder the server was started on, which may be any folder
    above the page; a copy is named after the page's path from there, with a timestamp.
    """
    try:
        page = path.resolve()
    except OSError:
        return []
    found = []
    for folder in page.parents:
        keep = folder / "_history"
        if not keep.is_dir():
            continue
        label = "__".join(page.relative_to(folder).with_suffix("").parts)
        named = re.compile(re.escape(label) + r"\.(\d{8}-\d{6})(?:\.(\d+))?\.html")
        try:
            for item in keep.iterdir():
                m = named.fullmatch(item.name)
                if m:
                    found.append(((m.group(1), int(m.group(2) or 1)), item))
        except OSError:
            continue
    found.sort(reverse=True)
    return [item for _, item in found[:50]]


def committed_copy(path: Path):
    """The page as the last git commit has it, or None (no git, not in a repository, not committed)."""
    git = shutil.which("git")
    if not git:
        return None
    try:
        ran = subprocess.run([git, "-C", str(path.resolve().parent), "show", f"HEAD:./{path.name}"],
                             capture_output=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    return ran.stdout.decode("utf-8", errors="replace") if ran.returncode == 0 else None


def earlier_record(path: Path):
    """(where, content) of the newest earlier copy of this page that carries an outline record:
    the history kept by serve_report.py first, then the last git commit. None when there is none."""
    for copy in history_copies(path):
        try:
            records = read_parts(copy.read_text(encoding="utf-8", errors="replace")).records
        except OSError:
            continue
        if records:
            return f"{copy.parent.name}/{copy.name}", records[0][0]
    committed = committed_copy(path)
    if committed is not None:
        records = read_parts(committed).records
        if records:
            return "the last git commit", records[0][0]
    return None


def compare_hint(path: Path) -> str:
    copies = history_copies(path)
    where = f"the newest copy in {copies[0].parent.name}/ ({copies[0].name})" if copies else "_history/ or git (git diff)"
    return f"compare the page with {where} to see what is gone"


def outline_review(path: Path, parts: Parts) -> tuple[list[str], list[str], list[str]]:
    """(fails, warns, notes) about the recorded outline.

    Fewer parts than recorded fail; more is fine (a browser save may add an empty <p> for a
    stray </p>, and adding a section is an ordinary edit). A page whose record is gone is held
    to the newest earlier copy that had one.
    """
    fails: list[str] = []
    warns: list[str] = []
    if len(parts.records) > 1:
        warns.append(f'{len(parts.records)} <meta name="{OUTLINE_NAME}"> records; only the first is compared. '
                     "Keep the one that belongs to this page, delete the others, and run check_report.py --record")
    lost_from = None
    if parts.records:
        content = parts.records[0][0]
    else:
        earlier = earlier_record(path)
        if earlier is None:
            return [], [], ["no outline recorded, so a part cut out of the page later is not caught. If this page "
                            "was recorded before, something overwrote the record (a tab opened before --record, "
                            "or a rewrite): find out what before recording again. Otherwise run "
                            "check_report.py --record on it once it is complete"]
        lost_from, content = earlier
    recorded, unusable = read_outline(content)
    if unusable:
        warns.append(f"the recorded outline has {len(unusable)} piece(s) that cannot be used "
                     f"({', '.join(unusable[:5])}); they are not compared. Once the page is checked complete, "
                     "run check_report.py --record on it to write the record again")
    if not recorded:
        if not unusable:
            warns.append(f'the recorded outline (<meta name="{OUTLINE_NAME}">) is empty; once the page is checked '
                         "complete, run check_report.py --record on it to write it again")
        return fails, warns, []
    lost = fewer(recorded, parts.counts())
    where = "<main>" if parts.had_main else "<body>"
    gone = (f"the outline record is gone from this page, but {lost_from} still has one, so a tab opened "
            "before --record or a rewrite overwrote it; " if lost_from else "")
    if lost:
        fails.append(f"{gone}{where} has {SHRANK} recorded ({', '.join(lost[:8])}): a piece was cut out or "
                     "replaced by other kinds of parts (a div rewritten as article counts too), or a script on "
                     f"the page changed {where} before a fix-mode save. C{compare_hint(path)[1:]}; "
                     "if it was on purpose, run check_report.py --record --accept-fewer on this page")
    elif lost_from:
        warns.append(f"{gone}find out what overwrote it, then run check_report.py --record on this page")
    return fails, warns, []


def place(text: str, line: int, column: int) -> int:
    """Turn the parser's (line, column) into an index into text."""
    starts = [0] + [m.end() for m in re.finditer("\n", text)]
    return starts[line - 1] + column


def write_target(target: Path) -> Path:
    """The file a write to target replaces: a link is followed, and the link itself stays.

    Raises PermissionError for a read-only file, and for a file with other hard links (they
    would keep the old text once a new file is swapped in).
    """
    real = target.resolve()
    facts = real.stat()
    if not facts.st_mode & 0o222 or not os.access(real, os.W_OK):
        raise PermissionError(errno.EACCES, "the file is read-only, so it was left as it is", str(real))
    if facts.st_nlink > 1:
        raise PermissionError(errno.EPERM, "the file has other hard links, which a new file would leave "
                              "holding the old text, so it was left as it is", str(real))
    return real


def replace_text(target: Path, text: str) -> Path:
    """Write next to the file, then swap it in, so a failed write leaves the file as it was.

    See write_target for links, read-only files and hard links. The new file keeps the
    permissions; extended attributes such as Finder tags are not carried over. Returns the
    file that was written.
    """
    real = write_target(target)
    facts = real.stat()
    handle, draft = tempfile.mkstemp(dir=real.parent, prefix=".", suffix=".writing")
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="") as out:
            out.write(text)
        os.chmod(draft, facts.st_mode & 0o7777)  # the new file keeps the old file's permissions
        os.replace(draft, real)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(draft)
        raise
    return real


def with_content(tag: str, content: str) -> str:
    """The same <meta> tag, every other attribute kept, with content set to the new outline.

    Attributes are read one by one, the way a browser reads them, so "content=" written inside
    another attribute's value is never taken for the attribute; the first content counts.
    """
    value = f'"{content}"'
    at = re.match(r"<[^\s/>]+", tag).end()
    name_end = at
    while True:
        found = ATTRIBUTE.match(tag, at)
        if not found:
            return f"{tag[:name_end]} content={value}{tag[name_end:]}"
        if found.group(1).lower() == "content":
            if found.group(2) is None:  # written without a value
                return tag[:found.end(1)] + "=" + value + tag[found.end(1):]
            return tag[:found.start(2)] + value + tag[found.end(2):]
        at = found.end()


def record_outline(path: Path, data: bytes = None, accept_fewer: bool = False) -> str:
    """Write how many of each part the page holds into its <head>, or into the record it has.

    data is the file as already read for checking it; the file must still hold exactly that
    when it is replaced. Fewer parts than the page's record (or, when the page lost its record,
    than the newest earlier copy's) are written only with accept_fewer. Nothing else in the
    file changes, line endings and the record's other attributes included. Returns what was
    written; raises ValueError when it was not written.
    """
    data = path.read_bytes() if data is None else data
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError("the file is not UTF-8, so it was left as it is") from None
    parts = read_parts(text)
    if len(parts.records) > 1:
        raise ValueError(f'the page has {len(parts.records)} <meta name="{OUTLINE_NAME}"> records; keep the one '
                         "that belongs to this page, delete the others, then run --record again")
    content = outline_text(parts.counts())
    if not content:
        raise ValueError("there is nothing to record: no headings, paragraphs, lists, tables or blocks")
    if parts.records:
        before, against = parts.records[0][0], "its record"
    else:
        earlier = earlier_record(path)
        before, against = (earlier[1], earlier[0]) if earlier else ("", "")
    lost = fewer(read_outline(before)[0], parts.counts())
    if lost and not accept_fewer:
        raise ValueError(f"the page has fewer parts than {against} ({', '.join(lost)}); {compare_hint(path)}, "
                         "and if it was on purpose, run again with --record --accept-fewer")
    if parts.records:
        _, line, column, old = parts.records[0]
        at = place(text, line, column)
        if not text.startswith(old, at):
            raise ValueError("the earlier record could not be found where the parser saw it")
        text = text[:at] + with_content(old, content) + text[at + len(old):]
    else:
        spot = parts.head_end or parts.body_start
        if not spot:
            raise ValueError("no </head> or <body> to put it in front of")
        at = place(text, *spot)
        line_end = "\r\n" if "\r\n" in text else "\n"
        text = text[:at] + f'<meta name="{OUTLINE_NAME}" content="{content}">{line_end}' + text[at:]
    if path.read_bytes() != data:
        raise ValueError("the file changed while it was being checked; run --record again")
    written = replace_text(path, text)
    said = f"{content} (accepted fewer parts: {', '.join(lost)})" if lost else content
    if written != Path(os.path.abspath(path)):
        said += f" (written to {written}, the file the link points at; the link stays)"
    return said


def structure_problems(raw: str) -> list[str]:
    """Say how the document is cut off or unbalanced, if it is (these fail the check)."""
    return structure_findings(raw)[0]


def structure_findings(raw: str) -> tuple[list[str], list[str]]:
    """(problems that fail the check, doubts that only warn)."""
    outline = Outline()
    outline.feed(raw)
    outline.close()
    found: list[str] = []
    for tag in ("style", "script", "main"):
        if outline.opened[tag] != outline.closed[tag]:
            found.append(f"<{tag}> opens {outline.opened[tag]} time(s) but closes {outline.closed[tag]}; "
                         "the rest of the file is being read as part of it")
    if not outline.opened["body"]:
        found.append("no <body>; the page content is missing or sits inside an unclosed block")
    else:
        for tag in ("body", "html"):
            if not outline.closed[tag]:
                found.append(f"no closing </{tag}>; the file looks cut off")
        if not outline.readable:
            found.append("<body> has no readable text")
        elif outline.opened["main"] and not outline.main_readable:
            found.append("<main> has no readable text")
    doubts: list[str] = []
    opening, closing = css_braces("".join(outline.css))
    if opening != closing:
        doubts.append(f"CSS has {opening} opening and {closing} closing braces; "
                      "check that no rule was cut off")
    code = "".join(body for _, body in outline.scripts)
    if "data-theme-toggle" in outline.buttons and "data-theme" not in code:
        doubts.append("a theme button is on the page but no inline script mentions it; "
                      "check that the button still works")
    if outline.buttons & {"data-fix-toggle", "data-fix-keep"} and "data-fix-toggle" not in code:
        doubts.append("fix-mode buttons are on the page but no inline script mentions them; "
                      "check that fix mode still works")
    lost, unsure = anchor_findings(outline, code)
    found.extend(lost)
    doubts.extend(unsure)
    errors, unchecked = script_errors(outline.scripts)
    if unchecked:
        doubts.append(f"{unchecked}, so not every inline script was parsed; "
                      "open the page and try its buttons")
    found.extend(errors)
    return found, doubts


# ---- 中文和英數之間的半形空白（還有緊貼處就不通過）----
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


# ==== spacing-core:html begin ====
# HTML 裡看得到的字：粗體、連結這類行內標籤前後的字接起來看。兩種情形不接（版面上本來就分開）：
# 一、開頭的行內元素（它在上一層元素裡前面沒有字，或前面剛斷開；而且前一個字不是中文字或英數）後面緊接另一個行內元素，
#     例如 <span class="num">1</span><span>同一客戶</span>、一排標籤；
# 二、開頭的行內元素有 class、內容只有編號（1、01、12.），後面直接接字，例如 <span class="tn">00</span>總覽。
# 「第<span>3</span><span>章</span>」的 3 緊貼在字後面，不是開頭的元素，兩側都接起來看。
# 文字節點裡行首的 >（&gt;）不是引用行。
# 不看的：script、style、textarea（當原始文字，只找它自己的結束標籤）、code、pre、kbd、samp、var、上下標、math、
# 引文（blockquote、q）、template、noscript、註解、屬性值，以及標了 data-verbatim 或 data-spacing-ignore 的元素
# （值寫 false 不算）、aria-hidden="true" 的裝飾字（圖示字型）、class 有 katex、mathjax、math、formula、code、verbatim 這幾個完整名稱的元素。
# 沒寫結束標籤的 <p>、<li>、<td> 遇到下一個同層元素就收掉；略過中的元素遇到外層的結束標籤也收掉。
# 用屬性或 class 標成不看的元素要留痕跡：spacing_html_marks 列出每一個 data-verbatim、data-spacing-ignore、class="verbatim"
# 在第幾行、裡面幾個字；標在 <html>、<body>、<main>，或標在包住大半頁文字的外層（div、section、article、form、table）算擋下。
import html as _sp_html

SP_INLINE = frozenset("a abbr b bdi bdo cite del dfn em font i ins mark s small span strong u".split())
SP_SKIP = frozenset("script style code pre kbd samp var sub sup math textarea blockquote q template noscript".split())
SP_SKIP_INLINE = frozenset("code kbd samp var sub sup q".split())
SP_RAW = {name: _sp_re.compile("</" + name + r"(?![A-Za-z0-9:-])", _sp_re.I) for name in ("script", "style", "textarea")}
SP_VOID = frozenset("area base br col embed hr img input link meta param source track wbr".split())
SP_SKIP_CLASSES = frozenset("katex mathjax math formula code verbatim".split())
SP_OPT_OUT = ("data-verbatim", "data-spacing-ignore")
SP_PAGE = frozenset("html body main".split())
SP_WRAP = frozenset("div section article form table".split())
SP_WRAP_MIN = 200  # 外層元素裡至少這麼多字、而且超過全頁一半，才算包住整頁主要內容
SP_TOKEN = _sp_re.compile(r"<!--.*?(?:-->|\Z)|<(/?)([A-Za-z][A-Za-z0-9:-]*)((?:\"[^\"]*\"|'[^']*'|[^<>\"'])*)>|[^<]+|<", _sp_re.S)
SP_ATTR = _sp_re.compile(r"([^\s\"'=<>/]+)(?:\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s\"'>]+)))?")
SP_ENTITY = _sp_re.compile(r"&(?:#[0-9]{1,7}|#[xX][0-9A-Fa-f]{1,6}|[A-Za-z][A-Za-z0-9]{1,31});")
SP_CLOSES_P = frozenset("address article aside blockquote details div dl dd dt fieldset figcaption figure footer form h1 h2 h3 h4 h5 h6 "
                        "header hr li main nav ol p pre section table ul".split())
SP_SIBLINGS = {"li": ("li",), "dt": ("dt", "dd"), "dd": ("dt", "dd"), "td": ("td", "th"), "th": ("td", "th"), "tr": ("tr",),
               "option": ("option",)}
SP_SCOPE = frozenset("ul ol dl table select button template".split())
SP_BADGE = _sp_re.compile(r"\s*[0-9]{1,3}[.)]?\s*\Z")
SP_GLUED = _sp_re.compile("[A-Za-z0-9" + SP_CJK + "]")


def _sp_marked(name, attrs):
    """這個開始標籤把整個元素標成不看的原因：空字串是照常看，"tag" 是標籤本身不看，其餘是屬性的寫法（data-verbatim、class="verbatim"）。"""
    if name in SP_SKIP:
        return "tag"
    low = attrs.lower()
    if "class" not in low and "data-" not in low and "aria-hidden" not in low:
        return ""
    for match in SP_ATTR.finditer(attrs):
        key = match.group(1).lower()
        value = next((group for group in match.groups()[1:] if group is not None), "")
        if key in SP_OPT_OUT and value.strip().lower() != "false":
            return key
        if key == "aria-hidden" and value.strip().lower() == "true":
            return 'aria-hidden="true"'
        if key == "class":
            for word in value.lower().split():
                if word in SP_SKIP_CLASSES or word.startswith("katex-") or word.startswith("mjx-") or word.startswith("mathjax"):
                    return 'class="' + word + '"'
    return ""


def _sp_decoded(token):
    """(換掉字元參照的文字, 每個字在原始碼裡的位置；沒有參照時是 None)。"""
    if "&" not in token:
        return token, None
    out, places, last = [], [], 0
    for match in SP_ENTITY.finditer(token):
        plain = _sp_html.unescape(match.group(0))
        if plain == match.group(0):
            continue
        out.append(token[last:match.start()])
        places.extend(range(last, match.start()))
        out.append(plain)
        places.extend([match.start()] * len(plain))
        last = match.end()
    out.append(token[last:])
    places.extend(range(last, len(token) + 1))
    return "".join(out), places


def spacing_html_scan(source, allow=(), used=None, marks=None):
    """(找到的 [(行號, 前後文)], 該插入空白的原始碼位置, 一路沒關到檔尾的略過元素 (行號, 標籤名) 或 None)。

    used 給一個 list 就記下放行掉的 (第幾個片段, 行號)。
    marks 給一個 list 就記下用屬性或 class 標成不看的元素 [行號, 標籤名, 怎麼標的, 裡面幾個字]，最後一筆是 [0, "", "", 有看的字數]。"""
    breaks = [match.start() for match in _sp_re.finditer("\n", source)]
    found, cuts, pieces, stack, opened = [], [], [], [], {}
    # after：剛關掉的行內元素是 "lead"（開頭的元素）、"badge"（開頭的編號）或 None；seen：看過幾段有字的文字；run：斷開過幾次
    state = {"skipping": 0, "after": None, "seen": 0, "run": 0, "inked": False, "ink": 0}

    def flush():
        state["run"] += 1
        state["inked"] = False
        if not pieces:
            return
        text = "".join(piece[0] for piece in pieces)
        dropped = None if used is None else []
        masked, points = spacing_points(text, (), allow, False, dropped)
        if points or dropped:
            starts, at = [], 0
            for piece in pieces:
                starts.append(at)
                at += len(piece[0])

            def place(index, after):
                """joined 文字第 index 個字在原始碼的位置；after 是這個字的後面。"""
                k = _sp_bisect.bisect_right(starts, index) - 1
                decoded, begin, places = pieces[k]
                local = index - starts[k] + (1 if after else 0)
                return begin + (places[local] if places else local)

            for which, at in dropped or ():
                used.append((which, _sp_bisect.bisect_left(breaks, place(at, False)) + 1))
            if len(pieces) == 1 and pieces[0][2] is None:  # 只有一段、沒有字元參照：位置直接平移
                base = pieces[0][1]
                first = {at: base + cut for at, _, cut in points}
                cuts.extend(first.values())
            else:
                first = {}
                for at, size, cut in points:  # 空白補在中文字那一側
                    spot = place(at, True) if masked[at] > "\u2fff" else place(at + size - 1, False)
                    cuts.append(spot)
                    first[at] = spot
            for at, snippet in _sp_snippets(text, masked, points):
                found.append((_sp_bisect.bisect_left(breaks, first[at]) + 1, snippet.replace("\n", " ")))
        del pieces[:]

    def pop_to(depth):
        """收掉 stack[depth:]；回傳裡面有沒有區塊層級的元素。"""
        block = False
        while len(stack) > depth:
            name, skipped = stack.pop()[:2]
            opened[name] -= 1
            state["skipping"] -= skipped
            block = block or (name not in SP_INLINE and name not in SP_SKIP_INLINE)
        return block

    def nearest(names, scope):
        for index in range(len(stack) - 1, -1, -1):
            if stack[index][0] in names:
                return index
            if stack[index][0] in scope:
                return None
        return None

    pos, end = 0, len(source)
    while pos < end:
        match = SP_TOKEN.match(source, pos)
        pos = match.end()
        name = (match.group(2) or "").lower()
        if not name:
            token = match.group(0)
            if marks is not None and not token.startswith("<!--"):
                size = len("".join(token.split()))
                if not state["skipping"]:
                    state["ink"] += size
                elif marks and marks[-1][4]:
                    marks[-1][3] += size
            if not token.startswith("<!--") and not state["skipping"]:
                decoded, places = _sp_decoded(token)
                if decoded.strip():
                    if state["after"] == "badge":
                        flush()
                    state["seen"] += 1
                    state["inked"] = True
                pieces.append((decoded, match.start(), places))
                state["after"] = None
            continue
        if match.group(1):
            if not opened.get(name):
                if not state["skipping"] and name not in SP_INLINE:
                    flush()
                continue
            depth = nearest((name,), ())
            was_skipping, entry = state["skipping"], stack[depth]
            block = pop_to(depth)
            if marks and was_skipping and not state["skipping"]:
                marks[-1][4] = False
            if block and not (was_skipping and state["skipping"]):
                flush()
            state["after"] = None
            if name in SP_INLINE and not was_skipping and not entry[1] and entry[3]:
                state["after"] = "lead"
                if entry[4] and entry[5] == state["run"] and len(pieces) - entry[6] <= 3 and SP_BADGE.match(
                        "".join(piece[0] for piece in pieces[entry[6]:])):
                    state["after"] = "badge"
            continue
        attrs = match.group(3) or ""
        void = name in SP_VOID or attrs.rstrip().endswith("/")
        implied = None
        if name in SP_CLOSES_P and opened.get("p"):
            implied = nearest(("p",), ("td", "th", "table", "button", "template"))
        if implied is None and name in SP_SIBLINGS and any(opened.get(other) for other in SP_SIBLINGS[name]):
            implied = nearest(SP_SIBLINGS[name], SP_SCOPE | ({"tr"} if name in ("td", "th") else set()))
        if implied is not None:
            pop_to(implied)
            if not state["skipping"]:
                if marks:
                    marks[-1][4] = False
                flush()
        if state["skipping"]:
            if not void:
                stack.append((name, 0, match.start(), False))
                opened[name] = opened.get(name, 0) + 1
                if name in SP_RAW:
                    close = SP_RAW[name].search(source, pos)
                    pos = close.start() if close else end
            continue
        how = "" if void else _sp_marked(name, attrs)
        if how:
            if marks is not None:
                if marks:
                    marks[-1][4] = False
                if how != "tag":  # 第五格：這個元素還開著（裡面的字算它的）
                    marks.append([_sp_bisect.bisect_left(breaks, match.start()) + 1, name, how, 0, True])
            stack.append((name, 1, match.start(), False))
            opened[name] = opened.get(name, 0) + 1
            state["skipping"] += 1
            if name in SP_INLINE or name in SP_SKIP_INLINE:
                pieces.append(("\x00", match.start(), None))  # 行內的略過段：前後的字不要接在一起
            else:
                flush()
            if name in SP_RAW:
                close = SP_RAW[name].search(source, pos)
                pos = close.start() if close else end
            continue
        if name == "wbr":
            continue
        if name not in SP_INLINE or state["after"]:
            flush()
        state["after"] = None
        if not void:
            # 開頭的行內元素：前一個字不是中文字或英數，而且上一層元素裡前面還沒有字（或前面剛斷開）
            glued = bool(pieces) and bool(SP_GLUED.match(pieces[-1][0][-1:]))
            lead = name in SP_INLINE and not glued and (
                not state["inked"] or (bool(stack) and len(stack[-1]) > 7 and stack[-1][7] == state["seen"]))
            stack.append((name, 0, match.start(), lead, "class" in attrs.lower(), state["run"], len(pieces), state["seen"]))
            opened[name] = opened.get(name, 0) + 1
    flush()
    unclosed = next(((_sp_bisect.bisect_left(breaks, entry[2]) + 1, entry[0]) for entry in stack if entry[1]), None)
    if marks is not None:
        marks[:] = [entry[:4] for entry in marks] + [[0, "", "", state["ink"]]]
    return found, sorted(cuts), unclosed


def spacing_html_marks(source, marks=None):
    """(提醒, 擋下)：用屬性或 class 標成不檢查空白的元素。
    提醒是一句「有 N 個元素標了不檢查…：第 3 行 <p data-verbatim>（12 個字）、…」（沒有就是空字串）；
    擋下是每個標在 <html>、<body>、<main> 或包住大半頁文字的外層元素一句。
    marks 是同一份 source 剛才 spacing_html_scan 記下的那一份（不用再掃一次）；沒給就自己掃。"""
    if marks is None:
        marks = []
        spacing_html_scan(source, (), None, marks)
    total = sum(entry[3] for entry in marks)
    listed, blocked = [], []
    for line, name, how, size in marks[:-1]:
        spot = f"第 {line} 行 <{name} {how}>（{size} 個字）"
        if name in SP_PAGE or (name in SP_WRAP and size >= SP_WRAP_MIN and size * 2 > total):
            blocked.append(f"{spot}標在整頁或包住大半頁文字的外層，等於這一頁都不檢查中英空白：把標記移到真正要照抄的那幾個元素上")
        elif how in SP_OPT_OUT or how == 'class="verbatim"':
            listed.append(spot)
    note = f"有 {len(listed)} 個元素標了不檢查中英空白，裡面的字沒有看：" + spacing_listed(listed) if listed else ""
    return note, blocked


def spacing_html_fix(source, allow=()):
    """(補好空白的 HTML, 補了幾處)：只在文字節點裡該報的交界插入一個半形空白，標籤、屬性與其他位元組不動。"""
    cuts = spacing_html_scan(source, allow)[1]
    out, last = [], 0
    for cut in cuts:
        out.append(source[last:cut])
        last = cut
    out.append(source[last:])
    return " ".join(out), len(cuts)
# ==== spacing-core:html end ====


SPACING_MARK = "中文和英文、數字之間沒有半形空白"
SPACING_HOW = ("補法：加 --fix-spacing 自動補上；使用者給的原文不改，在那個元素加 data-verbatim 或 data-spacing-ignore；"
               "確定要照原樣留著就加 --allow-spacing 片段 理由（片段照這裡列出的寫）")


def spacing_findings(raw: str, allow=(), used=None, marks=None) -> tuple:
    """(FAIL 那一行或 None, WARN 那一行或 None)：頁面上還有幾處中文緊貼英數；略過的元素一路沒關到檔尾時另外提醒。
    used 給一個 list 就記下放行掉的 (第幾個片段, 行號)；marks 給一個 list 就記下標了不檢查的元素（給 spacing_marks 用）。"""
    gaps, _, unclosed = spacing_html_scan(raw, allow, used, marks)
    fail = warn = None
    if gaps:
        fail = (f"{SPACING_MARK}：{len(gaps)} 處：" + spacing_listed([f"L{line}「{words}」" for line, words in gaps], "；")
                + f"（{SPACING_HOW}）")
    if unclosed:
        warn = f"L{unclosed[0]} 的 <{unclosed[1]}> 到檔尾都沒有結束標籤，它後面的字沒有檢查中英文空白"
    return fail, warn


def spacing_marks(raw: str, marks=None) -> tuple:
    """([FAIL, ...], WARN 那一行或 None)：標了不檢查中英空白的元素有幾個、在哪；標在整頁或包住大半頁文字的外層是 FAIL。
    marks 是 spacing_findings 剛才記下的那一份；沒給就自己掃。"""
    marked, marked_wide = spacing_html_marks(raw, marks)
    return ([f"不檢查中英空白的標記放太大：{item}" for item in marked_wide],
            marked + "；只有使用者逐字給的字可以這樣標" if marked else None)


def check(path: Path, raw: str = None, allow=()) -> tuple[list[str], list[str]]:
    """(fails, warns) for one page; raw is its text when it has been read already."""
    fails, warns, _ = examine(path, raw, allow)
    return fails, warns


def examine(path: Path, raw: str = None, allow=(), used=None) -> tuple[list[str], list[str], list[str]]:
    """(fails, warns, notes) for one page; a note changes nothing about passing.
    allow: pieces of text whose Chinese-next-to-Latin places were waived with --allow-spacing."""
    fails: list[str] = []
    warns: list[str] = []
    raw = path.read_text(encoding="utf-8", errors="replace") if raw is None else raw
    text = prepare(raw)
    low = text.lower()

    broken, doubts = structure_findings(raw)
    fails.extend(broken)
    warns.extend(doubts)
    broken, doubts, notes = outline_review(path, read_parts(raw))
    fails.extend(broken)
    warns.extend(doubts)
    links = external_links(text)
    if links:
        fails.append(f"external <link> (stylesheet, font or icon): {links} found")
    for pattern, label in EXTERNAL:
        hits = re.findall(pattern, text, flags=re.I)
        if hits:
            fails.append(f"{label}: {len(hits)} found")
    scripts = "\n".join(SCRIPT_BODY.findall(text))
    for pattern, label in SCRIPT_NET:
        hits = re.findall(pattern, scripts, flags=re.I)
        if hits:
            fails.append(f"{label}: {len(hits)} found")
    if re.search(r"data:(?:audio|video)/", low):
        fails.append("audio or video embedded as base64; keep media next to the page and link it relatively")
    if re.search(r"font-feature-settings\s*:[^;]*palt", low):
        fails.append('font-feature-settings "palt" squeezes full-width punctuation; remove it')

    if not re.search(r"prefers-color-scheme\s*:\s*dark", low):
        fails.append("no @media (prefers-color-scheme: dark) token block")
    elif not re.search(r":root:not\(\[data-theme=[\"']?light[\"']?\]\)", low):
        fails.append('system dark block lacks the :root:not([data-theme="light"]) guard, so the light switch cannot win')
    if not re.search(r"\[data-theme=[\"']?dark[\"']?\]", low):
        fails.append('no :root[data-theme="dark"] token block for the manual switch')
    if not re.search(r"data-theme-toggle|setattribute\(\s*[\"']data-theme", low):
        fails.append("no theme toggle (button with data-theme-toggle, or script setting data-theme)")
    if not re.search(r"<title\b[^>]*>\s*[^<\s]", text, flags=re.I):
        fails.append("missing or empty <title>")
    if not re.search(r"<meta\b[^>]*name\s*=\s*[\"']?viewport", text, flags=re.I):
        fails.append("missing <meta name=viewport>; phones will render it zoomed out")

    size = path.stat().st_size
    if size > 1_500_000:
        warns.append(f"file is {size / 1_000_000:.1f} MB; check for embedded media or unused fonts")
    for match in re.finditer(r"data:image/[a-z+]+;base64,([A-Za-z0-9+/=]+)", raw):
        if len(match.group(1)) * 3 // 4 > 200_000:
            warns.append("a base64 image is larger than 200 KB; move it to assets/ and link it")
            break
    for summary in re.findall(r"<summary[^>]*>(.*?)</summary>", text, flags=re.I | re.S):
        plain = re.sub(r"<[^>]+>", "", summary).strip().lower()
        if plain in VAGUE_SUMMARY:
            warns.append(f'<summary> says only "{plain}"; say what opening it shows')
    thick = thick_left_borders(text)
    if thick:
        warns.append(f"{len(thick)} left border(s) 3px or wider ({', '.join(thick[:3])}); "
                     "a thick coloured left stripe reads as AI-made emphasis, use a thin outline, shadow or chip")
    left = shell_samples_left(text)
    if left:
        warns.append(f"sample words of the shell are still on the page ({'、'.join(left)}); replace them or remove that block")
    same = shell_accent_left(text)
    if same:
        warns.append(f"--accent is {SHELL_ACCENT_MARK} ({'、'.join(same)})：還是範本預設色；個人風格檔有定義就照它換"
                     "（使用者當次指定用預設色就不用理會）")
    marks: list = []
    tight, open_end = spacing_findings(raw, allow, used, marks)
    if tight:
        fails.append(tight)
    if open_end:
        warns.append(open_end)
    wide, marked = spacing_marks(raw, marks)
    fails.extend(wide)
    if marked:
        warns.append(marked)
    return fails, warns, notes


# The shell's own main colour is read from the shell, so it is written in one place only.
SHELL_FILE = Path(__file__).resolve().parent.parent / "assets" / "report-shell.html"
SHELL_ACCENT_MARK = "still the shell default"
ACCENT = re.compile(r"(?<![\w-])--accent\s*:\s*([^;}\"'<>]+)", re.I)


def accent_values(text: str) -> list[str]:
    """Every value given to --accent, lower case and without spaces, in the order written (no repeats).
    A trailing !important is dropped, and a value in a style="" attribute ends at the quote."""
    found = [re.sub(r"!important$", "", "".join(value.split()).lower()) for value in ACCENT.findall(text)]
    return list(dict.fromkeys(value for value in found if value))


def shell_accent_left(text: str, shell: Path = None) -> list[str]:
    """The --accent values of a page (comments gone already) that are the shell's own. [] when the shell
    cannot be read: then there is nothing to compare with, and nothing is said."""
    try:
        default = accent_values(strip_comments((shell or SHELL_FILE).read_text(encoding="utf-8")))
    except (OSError, UnicodeDecodeError):
        return []
    return [value for value in accent_values(text) if value in default]


# The sample words of assets/report-shell.html that a finished page must not keep. Each is matched as it stands in
# the shell: 方案名稱 only when nothing more of a word follows it, 0.9s only next to the shell's own caption.
SHELL_SAMPLES = (("報告標題", r"報告標題"), ("項目 A", r"項目 ?A(?![A-Za-z0-9])"), ("方案名稱", r"方案名稱(?![\u3400-\u9fffA-Za-z0-9])"),
                 ("YYYY", r"YYYY"), ("＿＿", r"＿＿"))
SHELL_FIGURE = ("0.9s", r"(?<![0-9.])0\.9s", "量 5 次取中位數")


def shell_samples_left(text: str) -> list[str]:
    """The shell's sample words still in the title or the readable text of a page (comments are gone already)."""
    plain = re.sub(r"<(script|style)\b[^>]*>.*?</\1\s*>", " ", text, flags=re.I | re.S)
    plain = decode_entities(re.sub(r"<[^>]+>", " ", plain))
    found = [name for name, pattern in SHELL_SAMPLES if re.search(pattern, plain)]
    name, pattern, caption = SHELL_FIGURE
    if re.search(pattern, plain) and caption in plain:
        found.append(name)
    return found


def thick_left_borders(text: str) -> list[str]:
    """Return the declarations whose left border is 3px or wider (em/rem counted at 16px)."""
    found: list[str] = []
    for match in LEFT_BORDER.finditer(text):
        value = match.group(1).strip().lower()
        if re.search(r"\b(?:none|hidden)\b|\btransparent\b", value):
            continue
        widths = [float(n) * (16 if unit.lower() in {"em", "rem"} else 1)
                  for n, unit in WIDTH.findall(value)]
        if not widths:
            if re.search(r"\bthick\b|\bmedium\b", value):
                found.append(match.group(0).strip())
            continue
        if widths[0] >= 3:
            found.append(match.group(0).strip())
    return found


def main(argv: list[str]) -> int:
    if not argv or argv[0] in {"-h", "--help"}:
        print(__doc__)
        return 0 if argv else 2
    recording = "--record" in argv
    accepting = "--accept-fewer" in argv
    fixing = "--fix-spacing" in argv
    names, waived, rest = [], [], list(argv)
    while rest:
        word = rest.pop(0)
        if word == "--allow-spacing":
            if len(rest) < 2:
                print("--allow-spacing takes two words: the piece of text, then the reason")
                return 2
            waived.append((rest.pop(0), rest.pop(0)))
        elif word not in {"--record", "--accept-fewer", "--fix-spacing"}:
            names.append(word)
    if accepting and not recording:
        print("--accept-fewer only goes with --record")
        return 2
    if not names:
        print(__doc__)
        return 2
    allow, wrong = spacing_allowances(waived)
    worst = 0
    for item in wrong:
        print(f"FAIL --allow-spacing: {item}")
        worst = 1
    if fixing and wrong:
        print("NOTE --fix-spacing: 沒有執行：有放行參數不算，先改好再補（不然想留的那一段也會被補上空白）")
        fixing = False
    for piece, reason in waived:
        if not spacing_allowances([(piece, reason)])[1]:
            print(f"NOTE --allow-spacing: 放行「{piece}」（{reason.strip()}）")
    for name in names:
        path = Path(name)
        if not path.is_file():
            print(f"FAIL {name}: not a file")
            worst = 1
            continue
        try:
            data = path.read_bytes()  # read once: what is checked is what --record writes over
        except OSError as err:
            print(f"FAIL {name}: cannot read: {err.strerror or err}")
            worst = 1
            continue
        if fixing:
            try:
                fixed, count = spacing_html_fix(data.decode("utf-8"), allow)
                if count:
                    replace_text(path, fixed)
                    data = fixed.encode("utf-8")
                print(f"FIX  {name}: 補了 {count} 處半形空白")
            except UnicodeDecodeError:
                print(f"FAIL {name}: --fix-spacing: the file is not UTF-8, so it was left as it is")
                worst = 1
            except OSError as err:
                print(f"FAIL {name}: --fix-spacing: {err.strerror or err}")
                worst = 1
        used: list = []
        fails, warns, notes = examine(path, data.decode("utf-8", errors="replace"), allow, used)
        for piece, count, where in spacing_allowed(allow, used):
            print(f"NOTE {name}: --allow-spacing「{piece}」"
                  + (f"放行 {count} 處（{where}）" if count else "沒有對到任何一處，片段要和 FAIL 那一行列出的那一處相同"))
        others = [item for item in fails if SHRANK not in item]
        for item in (others if recording and accepting and not others else fails):
            print(f"FAIL {name}: {item}")
        for item in warns:
            print(f"WARN {name}: {item}")
        if recording:
            try:
                if others:
                    raise ValueError("fix the FAILs above first")
                print(f"REC  {name}: outline recorded: {record_outline(path, data, accepting)}")
            except (OSError, ValueError) as err:
                print(f"FAIL {name}: outline not recorded: {err}")
                worst = 1
            continue
        if not fails and not warns:
            print(f"OK   {name}")
        if fails:
            worst = 1
        else:
            for item in notes:
                print(f"NOTE {name}: {item}")
    return worst


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
AGENT_LAZYPACK_REPORT_PAGE_SCRIPTS_CHECK_REPORT_PY_94A7EC11E1
chmod +x "{{SYNC_ROOT}}/skills/report-page/scripts/check_report.py"

# report-page/scripts/serve_report.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/report-page/scripts/serve_report.py")"
cat > "{{SYNC_ROOT}}/skills/report-page/scripts/serve_report.py" <<'AGENT_LAZYPACK_REPORT_PAGE_SCRIPTS_SERVE_REPORT_PY_D1E67C1811'
#!/usr/bin/env python3
"""Local page server for report-page: view reports and write wording fixes back to the file.

    python3 serve_report.py <report folder> [--port 8642]

Reading: GET returns files inside the folder. Names starting with a dot and the history
folder are not served, and nothing outside the folder is reachable. A file is sent in
pieces of 64 KB, never read whole into memory. Each file reply carries an ETag made from
the file's size and modification time. "Range: bytes=a-b" (one span) gets only that span;
with "If-Range" the span is sent only when the value is exactly the current ETag, and the
whole file otherwise (a date in If-Range never matches: this server sends no Last-Modified).

Writing: the report page sends the whole document back with

    PUT /<the page's own path>
    Content-Type: text/html
    X-Report-Writer: 1

A write is accepted only when all of these hold:
  - the Host header is this server (127.0.0.1 or localhost on the chosen port), and an
    Origin header, when present, is this server too, so no other web page can write here;
  - the target is an existing regular .html file inside the folder (never the history folder);
  - the body is UTF-8 text that begins with <!doctype html and is at most 20 MB;
  - when the file on disk carries an outline record (check_report.py --record), the body
    carries the same one. A page opened before that record was written gets 409 and is
    asked to reload. Only a changed record is caught: a tab opened before some other change
    to the file, while the record stayed the same, can still write over that change;
  - the file is not read-only and has no other hard links (those would keep the old text).
    A link inside the folder is followed and the file it points at is replaced; extended
    attributes such as Finder tags are not carried over to the new file.
Before the file is replaced, the version on disk is copied to _history/ under a name that
carries the sub-folder and a timestamp, so earlier versions are never overwritten.

The server listens on 127.0.0.1 only. Stop it with Ctrl+C.
"""
from __future__ import annotations

import html
import mimetypes
import os
import re
import socketserver
import sys
import threading
import time
from argparse import ArgumentParser
from http import HTTPStatus
from http import server as web
from json import dumps
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_report import read_parts, replace_text, write_target  # noqa: E402  (one writer and one record reader for both)

HISTORY = "_history"
LIMIT = 20 * 1024 * 1024
MARK = "X-Report-Writer"
# sent with every reply: pages are re-read from disk each time, and types are never guessed
ALWAYS = {"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff",
          "Cross-Origin-Resource-Policy": "same-origin"}
SPAN = re.compile(r"bytes=(\d{0,18})-(\d{0,18})")  # one span only; a list of spans gets the whole file
PIECE = 64 * 1024  # a file is read and sent this many bytes at a time
WRITING = threading.Lock()  # one write at a time, so two saves cannot mix their files


class Refuse(Exception):
    """A request this server will not carry out; holds the status and a one-line reason."""

    def __init__(self, status: HTTPStatus, reason: str):
        super().__init__(reason)
        self.status = status
        self.reason = reason


def allowed_names(parts) -> None:
    if any(p in (".", "..") or p.startswith(".") or "\\" in p or "\x00" in p for p in parts):
        raise Refuse(HTTPStatus.FORBIDDEN, "dot names and parent paths are not served")
    if any(p.casefold() == HISTORY.casefold() for p in parts):
        raise Refuse(HTTPStatus.FORBIDDEN, f"{HISTORY}/ is kept out of reach")


def inside(root: Path, url_path: str) -> Path:
    """Map a request path to a real path under root, or refuse.

    The names are checked twice: as written in the address, and again after links are
    followed, so a link inside the folder cannot lead to a dot file or to the history."""
    parts = [p for p in unquote(urlsplit(url_path).path).split("/") if p]
    allowed_names(parts)
    try:
        target = root.joinpath(*parts).resolve()
    except (OSError, RuntimeError):  # links that point at each other
        raise Refuse(HTTPStatus.NOT_FOUND, "no such file") from None
    if target != root and root not in target.parents:
        raise Refuse(HTTPStatus.FORBIDDEN, "outside the served folder")
    allowed_names(target.relative_to(root).parts)
    return target


def keep_version(root: Path, target: Path) -> Path:
    """Copy the version on disk into the history folder under a name nothing else has."""
    folder = root / HISTORY
    folder.mkdir(exist_ok=True)
    label = "__".join(target.relative_to(root).with_suffix("").parts)
    when = time.strftime("%Y%m%d-%H%M%S")
    current = target.read_bytes()
    serial = 1
    while True:
        name = f"{label}.{when}.html" if serial == 1 else f"{label}.{when}.{serial}.html"
        try:
            with open(folder / name, "xb") as out:  # "x": fail instead of replacing
                out.write(current)
            return folder / name
        except FileExistsError:
            serial += 1


def outline_record(text: str):
    """The first outline record check_report.py --record wrote into the page, or None."""
    records = read_parts(text).records
    return records[0][0] if records else None


def looks_like_page(text: str) -> bool:
    return text.lstrip("﻿ \t\r\n")[:14].lower() == "<!doctype html"


class LocalServer(web.ThreadingHTTPServer):
    """127.0.0.1 only. The default waiting line of 5 drops connections when a page and its
    assets, or several saves, arrive together."""

    request_queue_size = 64
    daemon_threads = True

    def server_bind(self) -> None:
        """Bind without asking the system for the name of 127.0.0.1. HTTPServer does ask, between
        taking the port and answering on it, so a slow reply keeps the page from opening for that long."""
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = self.server_address[:2]


def local_names(port: int) -> tuple[set, set]:
    """The Host values and the Origin values that mean this server.

    A browser leaves ":80" out of both headers, so on port 80 the bare names count too.
    """
    hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
    if port == 80:
        hosts |= {"127.0.0.1", "localhost"}
    return hosts, {f"http://{h}" for h in hosts}


def wanted_slice(header: str, size: int):
    """Read a Range header that asks for one span of bytes.

    Returns (first, last) for a span inside the file, None when the header is absent, is a
    form this server does not handle or ends before it starts (the whole file is sent
    then), and raises Refuse(416) when the span starts past the end.
    """
    found = SPAN.fullmatch(header.strip()) if header else None
    if not found or not (found.group(1) or found.group(2)):
        return None
    if not found.group(1):  # "-500": the last 500 bytes
        tail = int(found.group(2))
        if tail == 0:
            raise Refuse(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE, "that span is empty")
        return max(size - tail, 0), size - 1
    first = int(found.group(1))
    last = int(found.group(2)) if found.group(2) else size - 1
    if found.group(2) and last < first:
        return None
    if first >= size:
        raise Refuse(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE, "that span is outside the file")
    return first, min(last, size - 1)


def file_tag(facts: os.stat_result) -> str:
    """The ETag of a file: its size and modification time. A write-back changes both parts
    or at least the time, so a player that resumes after a save gets the new file whole."""
    return f'"{facts.st_size:x}-{facts.st_mtime_ns:x}"'


def still_the_same(header: str | None, tag: str) -> bool:
    """Whether an If-Range value allows a span to be sent.

    No header: yes. Otherwise only the exact current ETag does. A weak tag (W/"...") and
    a date do not: the reply to those is the whole file.
    """
    return header is None or header.strip() == tag


def build_handler(root: Path, port: int):
    """port is the port the server really listens on; Host and Origin must name it."""
    hosts, origins = local_names(port)

    class ReportHandler(web.BaseHTTPRequestHandler):
        server_version = "report-page"
        protocol_version = "HTTP/1.1"
        timeout = 30  # a client that stops sending does not hold a thread for ever

        # ---- replies -------------------------------------------------------
        def send_head(self, status: HTTPStatus, length: int, ctype: str, **extra) -> None:
            self.send_response(status)
            fields = {"Content-Type": ctype, "Content-Length": str(length), **ALWAYS, **extra}
            for name, value in fields.items():
                self.send_header(name, value)
            self.end_headers()

        def send_bytes(self, status: HTTPStatus, body: bytes, ctype: str, **extra) -> None:
            self.send_head(status, len(body), ctype, **extra)
            if self.command != "HEAD":
                self.wfile.write(body)

        def send_note(self, status: HTTPStatus, **fields) -> None:
            self.send_bytes(status, dumps(fields, ensure_ascii=False).encode("utf-8"),
                            "application/json; charset=utf-8")

        def log_message(self, fmt, *args):  # the terminal shows writes only
            return

        def local_only(self) -> None:
            if (self.headers.get("Host") or "").lower() not in hosts:
                raise Refuse(HTTPStatus.FORBIDDEN, "this server answers to 127.0.0.1 or localhost only")

        # ---- reading -------------------------------------------------------
        def do_GET(self):  # noqa: N802
            if self.headers.get("Content-Length") or self.headers.get("Transfer-Encoding"):
                self.close_connection = True  # a body on a read request is never parsed as a next request
            try:
                self.local_only()
                target = inside(root, self.path)
                address = urlsplit(self.path).path
                if target.is_dir() and not address.endswith("/"):
                    self.send_response(HTTPStatus.MOVED_PERMANENTLY)
                    self.send_header("Location", quote(unquote(address)) + "/")
                    self.send_header("Content-Length", "0")
                    return self.end_headers()
                if target.is_file() and address.endswith("/"):
                    raise Refuse(HTTPStatus.NOT_FOUND, "a file address does not end with a slash")
                if target.is_dir():
                    if (target / "index.html").is_file():
                        target = target / "index.html"
                    else:
                        return self.send_bytes(HTTPStatus.OK, self.listing(target), "text/html; charset=utf-8")
                if not target.is_file():
                    raise Refuse(HTTPStatus.NOT_FOUND, "no such file")
                ctype = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
                if ctype.startswith("text/") or ctype in ("application/javascript", "application/json"):
                    ctype += "; charset=utf-8"
                self.send_file(target, ctype)
            except Refuse as no:
                self.send_note(no.status, error=no.reason)
            except OSError as err:
                self.send_note(HTTPStatus.INTERNAL_SERVER_ERROR, error=f"cannot read: {err.strerror or err}")

        do_HEAD = do_GET  # noqa: N815

        def send_file(self, target: Path, ctype: str) -> None:
            """Send the file, or only the span a media player asked for (so seeking works).

            The size and the ETag are read from the opened file, so they describe the bytes
            that are sent even when a write-back swaps the file in the meantime.
            """
            with target.open("rb") as handle:
                facts = os.fstat(handle.fileno())
                size, tag = facts.st_size, file_tag(facts)
                marks = {"Accept-Ranges": "bytes", "ETag": tag}
                span = None
                if size and still_the_same(self.headers.get("If-Range"), tag):
                    try:
                        span = wanted_slice(self.headers.get("Range", ""), size)
                    except Refuse as no:  # tell the player how long the file really is
                        body = dumps({"error": no.reason}).encode("utf-8")
                        return self.send_bytes(no.status, body, "application/json; charset=utf-8",
                                               **{"Content-Range": f"bytes */{size}", "ETag": tag})
                if span is None:
                    first, last = 0, size - 1
                    self.send_head(HTTPStatus.OK, size, ctype, **marks)
                else:
                    first, last = span
                    self.send_head(HTTPStatus.PARTIAL_CONTENT, last - first + 1, ctype,
                                   **marks, **{"Content-Range": f"bytes {first}-{last}/{size}"})
                if self.command != "HEAD":
                    self.send_pieces(handle, first, last - first + 1)

        def send_pieces(self, handle, first: int, count: int) -> None:
            """Copy count bytes from the open file to the client, one piece at a time.

            The headers are already out, so nothing else can be said from here on: when the
            file turns out shorter than promised or the client goes away, the connection
            is closed instead of being used for another reply.
            """
            try:
                handle.seek(first)
                while count > 0:
                    piece = handle.read(min(PIECE, count))
                    if not piece:
                        break
                    self.wfile.write(piece)
                    count -= len(piece)
            except OSError:
                count = -1
            if count:
                self.close_connection = True

        def listing(self, folder: Path) -> bytes:
            rel = folder.relative_to(root).as_posix()
            prefix = "/" + (rel + "/" if rel != "." else "")
            names = sorted(p.name for p in folder.glob("*.html") if not p.name.startswith("."))
            rows = "".join(f'<li><a href="{quote(prefix + n)}">{html.escape(n)}</a></li>' for n in names)
            rows = rows or "<li>no .html files here yet</li>"
            page = ('<!doctype html><html lang="zh-Hant"><meta charset="utf-8">'
                    f"<title>reports</title><ul>{rows}</ul></html>")
            return page.encode("utf-8")

        # ---- writing -------------------------------------------------------
        def do_PUT(self):  # noqa: N802
            try:
                self.local_only()
                saved, kept = self.write_back()
            except Refuse as no:
                self.close_connection = True  # the body may not have been read
                return self.send_note(no.status, error=no.reason)
            except OSError as err:
                self.close_connection = True
                return self.send_note(HTTPStatus.INTERNAL_SERVER_ERROR, error=f"cannot write: {err.strerror or err}")
            print(f"wrote {saved}  (previous version: {HISTORY}/{kept})", flush=True)
            self.send_note(HTTPStatus.OK, saved=saved, previous=f"{HISTORY}/{kept}")

        def write_back(self) -> tuple[str, str]:
            origin = self.headers.get("Origin")
            if origin is not None and origin.lower() not in origins:
                raise Refuse(HTTPStatus.FORBIDDEN, "writes are accepted from this server's own pages only")
            kind = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
            if self.headers.get(MARK) != "1" or kind != "text/html":
                raise Refuse(HTTPStatus.UNSUPPORTED_MEDIA_TYPE, f"send text/html with {MARK}: 1")
            declared = self.headers.get("Content-Length")
            if declared is None or not (declared.isascii() and declared.isdigit()):
                raise Refuse(HTTPStatus.LENGTH_REQUIRED, "Content-Length must be a whole number")
            size = int(declared)
            if size == 0:
                raise Refuse(HTTPStatus.BAD_REQUEST, "empty body")
            if size > LIMIT:
                raise Refuse(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, "larger than 20 MB")
            target = inside(root, self.path)
            if target.suffix.lower() != ".html":
                raise Refuse(HTTPStatus.FORBIDDEN, "only .html files can be written")
            if not target.is_file():
                raise Refuse(HTTPStatus.NOT_FOUND, "this server only replaces a file that already exists")
            raw = self.rfile.read(size)
            if len(raw) != size:
                raise Refuse(HTTPStatus.BAD_REQUEST, "the body ended before its declared length")
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                raise Refuse(HTTPStatus.BAD_REQUEST, "body is not UTF-8") from None
            if not looks_like_page(text):
                raise Refuse(HTTPStatus.UNPROCESSABLE_ENTITY, "body does not start with <!doctype html")
            with WRITING:
                on_disk = outline_record(target.read_text(encoding="utf-8", errors="replace"))
                if on_disk is not None and outline_record(text) != on_disk:
                    raise Refuse(HTTPStatus.CONFLICT, "the file was recorded with check_report.py --record after "
                                 "this page was opened; reload the page, make the change again and save")
                write_target(target)  # a read-only or hard-linked file is refused before any copy is kept
                kept = keep_version(root, target)
                replace_text(target, text)
            return target.relative_to(root).as_posix(), kept.name

    return ReportHandler


def main() -> int:
    parser = ArgumentParser(description="View report pages locally and write wording fixes back to the file.")
    parser.add_argument("folder", help="folder that holds the report .html files")
    parser.add_argument("--port", type=int, default=8642)
    opts = parser.parse_args()
    root = Path(opts.folder).expanduser().resolve()
    if not root.is_dir():
        print(f"not a folder: {root}", file=sys.stderr)
        return 2
    if not 0 <= opts.port <= 65535:
        print(f"--port must be between 0 and 65535, got {opts.port}", file=sys.stderr)
        return 2
    try:
        httpd = LocalServer(("127.0.0.1", opts.port), None)
    except OSError as err:
        print(f"cannot listen on 127.0.0.1:{opts.port}: {err}; pick another with --port", file=sys.stderr)
        return 2
    port = httpd.server_address[1]
    httpd.RequestHandlerClass = build_handler(root, port)
    pages = [p for p in sorted(root.rglob("*.html"))
             if not any(part.startswith(".") or part.casefold() == HISTORY.casefold()
                        for part in p.relative_to(root).parts)]
    print(f"folder: {root}", flush=True)
    for page in pages[:40]:
        print(f"  http://127.0.0.1:{port}/{quote(page.relative_to(root).as_posix())}", flush=True)
    if len(pages) > 40:
        print(f"  ... and {len(pages) - 40} more; open http://127.0.0.1:{port}/ for a list", flush=True)
    print(f"earlier versions go to {HISTORY}/ ; Ctrl+C stops the server", flush=True)
    with httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("stopped", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_REPORT_PAGE_SCRIPTS_SERVE_REPORT_PY_D1E67C1811
chmod +x "{{SYNC_ROOT}}/skills/report-page/scripts/serve_report.py"

# report-page/tests/test_check_report.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/report-page/tests/test_check_report.py")"
cat > "{{SYNC_ROOT}}/skills/report-page/tests/test_check_report.py" <<'AGENT_LAZYPACK_REPORT_PAGE_TESTS_TEST_CHECK_REPORT_PY_01D457B727'
"""check_report.py 的測試。執行：cd skills/report-page && python3 -m unittest discover -s tests"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
SCRIPT = SKILL / "scripts" / "check_report.py"
SHELL = SKILL / "assets" / "report-shell.html"
sys.path.insert(0, str(SCRIPT.parent))
import check_report as cr  # noqa: E402

BASE = """<!doctype html><html><head><meta charset="utf-8"><title>測試報告</title>
<meta name="viewport" content="initial-scale=1, width=device-width">
<style>
:root{--text:#111}
@media (prefers-color-scheme: dark){/* 跟隨系統 */ :root:not([data-theme="light"]){--text:#eee}}
:root[data-theme="dark"]{--text:#eee}
%s
</style></head><body><button data-theme-toggle>切換</button>%s<script>document.querySelector('[data-theme-toggle]');</script></body></html>
"""


def calm(result):
    """(fails, warns) 去掉「範本範例字還在」「還是範本預設色」兩條：這些測試拿範本本身當頁面，
    那兩條另有 ShellSamplesTest、ShellAccentTest 管。"""
    fails, warns = result
    return fails, [w for w in warns if "sample words of the shell" not in w and cr.SHELL_ACCENT_MARK not in w]


def page(css: str = "", body: str = "") -> str:
    return BASE % (css, body)


class ShellAccentTest(unittest.TestCase):
    """主色還是範本的預設色：只提醒，不擋、結束代碼不變。"""

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp(prefix="accent-"))
        self.addCleanup(shutil.rmtree, self.folder, ignore_errors=True)
        self.light, self.dark = cr.accent_values(cr.strip_comments(SHELL.read_text(encoding="utf-8")))

    def run_page(self, css: str):
        path = self.folder / "r.html"
        path.write_text(page(css=css, body="<main><h1>三月載入速度比較</h1><p>內容</p></main>"), encoding="utf-8")
        run = subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True, text=True)
        return run.returncode, [line for line in run.stdout.splitlines() if cr.SHELL_ACCENT_MARK in line], run.stdout

    def test_the_shell_colour_is_read_from_the_shell(self):
        self.assertTrue(self.light.startswith("#") and self.dark.startswith("#") and self.light != self.dark)
        _, warns = cr.check(SHELL)
        self.assertEqual(len([w for w in warns if cr.SHELL_ACCENT_MARK in w]), 1, warns)

    def test_default_accent_warns_and_the_exit_code_stays_zero(self):
        code, lines, out = self.run_page(":root{--accent: %s ; --x:1}" % self.light.upper())
        self.assertEqual(code, 0, out)
        self.assertEqual(len(lines), 1, out)
        self.assertTrue(lines[0].startswith("WARN "), lines)
        for words in (self.light, "還是範本預設色", "個人風格檔有定義就照它換", "當次指定用預設色就不用理會"):
            self.assertIn(words, lines[0])
        self.assertNotIn("FAIL", out)

    def test_only_the_dark_colour_left_still_warns(self):
        code, lines, out = self.run_page(":root{--accent:#7a3b1d}:root[data-theme=\"dark\"]{--accent:%s}" % self.dark)
        self.assertEqual((code, len(lines)), (0, 1), out)
        self.assertIn(self.dark, lines[0])
        self.assertNotIn("#7a3b1d", lines[0])

    def test_a_swapped_accent_is_quiet(self):
        code, lines, out = self.run_page(":root{--accent:#7a3b1d}:root[data-theme=\"dark\"]{--accent:#e0a37d}")
        self.assertEqual((code, lines), (0, []), out)
        self.assertIn("OK", out)

    def test_no_accent_a_comment_or_another_name_is_quiet(self):
        for css in ("", "/* --accent:%s */" % self.light, ":root{--my-accent:%s; --accent-soft:%s}" % (self.light, self.light)):
            with self.subTest(css=css):
                self.assertEqual(self.run_page(css)[:2], (0, []))

    def test_a_failing_page_still_fails_with_the_same_code(self):
        path = self.folder / "bad.html"
        for accent in (self.light, "#7a3b1d"):
            path.write_text(page(css=":root{--accent:%s}" % accent,
                                 body='<main><p>內容</p></main><script src="https://cdn.example/x.js"></script>'), encoding="utf-8")
            run = subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True, text=True)
            self.assertEqual(run.returncode, 1, run.stdout)

    def test_a_shell_that_cannot_be_read_says_nothing(self):
        self.assertEqual(cr.shell_accent_left(":root{--accent:%s}" % self.light, self.folder / "沒有這個檔.html"), [])


class ShellSamplesTest(unittest.TestCase):
    """範本的範例字還留在頁面上：只提醒，不擋。"""

    def warned(self, body: str = "", title: str = None):
        text = page(body=body)
        if title is not None:
            text = text.replace("<title>測試報告</title>", f"<title>{title}</title>")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "r.html"
            path.write_text(text, encoding="utf-8")
            fails, warns = cr.check(path)
        return fails, [w for w in warns if "sample words of the shell" in w]

    def test_a_finished_page_is_quiet(self):
        fails, warns = self.warned("<main><h1>三月載入速度比較</h1><p>2027-01-01｜建議方案 1.2s</p></main>")
        self.assertEqual((fails, warns), ([], []))

    def test_the_shell_itself_is_warned_with_every_sample(self):
        _, warns = cr.check(SHELL)
        left = [w for w in warns if "sample words of the shell" in w]
        self.assertEqual(len(left), 1, warns)
        for word in ("報告標題", "項目 A", "方案名稱", "YYYY", "＿＿", "0.9s"):
            self.assertIn(word, left[0])

    def test_each_sample_left_behind_is_named_and_does_not_fail(self):
        for body, title, word in (("<main><p>x</p></main>", "報告標題", "報告標題"),
                                  ("<main><p>資料截至 YYYY-MM-DD</p></main>", None, "YYYY"),
                                  ("<main><table><tr><td>項目 A</td></tr></table></main>", None, "項目 A"),
                                  ("<main><h3>方案名稱</h3></main>", None, "方案名稱"),
                                  ("<main><p>我的第一步是＿＿</p></main>", None, "＿＿"),
                                  ("<main><b>0.9s</b><span>建議方案的載入時間（量 5 次取中位數）</span></main>", None, "0.9s")):
            with self.subTest(word=word):
                fails, warns = self.warned(body, title)
                self.assertEqual(fails, [])
                self.assertEqual(len(warns), 1, warns)
                self.assertIn(word, warns[0])

    def test_real_content_that_looks_like_a_sample_is_left_alone(self):
        for body in ("<main><p>首頁載入 0.9s，量 3 次</p></main>",                      # 真的量到 0.9s
                     "<main><table><tr><th>方案名稱對照</th><td>項目 AB 測試</td></tr></table></main>",
                     "<main><p>x</p><script>var hint = '報告標題 YYYY ＿＿';</script></main>",   # 程式裡的字不算
                     "<main><p>x</p><!-- 報告標題 --></main>"):                       # 註解不算
            with self.subTest(body=body):
                self.assertEqual(self.warned(body), ([], []))


class ThickLeftBorderTest(unittest.TestCase):
    def test_four_px_coloured_stripe_warns(self):
        self.assertEqual(len(cr.thick_left_borders(".card{border-left:4px solid #e11}")), 1)

    def test_three_px_is_the_threshold(self):
        self.assertEqual(len(cr.thick_left_borders(".a{border-left: 3px solid red}")), 1)
        self.assertEqual(cr.thick_left_borders(".a{border-left: 2px solid red}"), [])

    def test_width_property_and_logical_property(self):
        self.assertEqual(len(cr.thick_left_borders(".a{border-left-width:5px}")), 1)
        self.assertEqual(len(cr.thick_left_borders(".a{border-inline-start:6px solid blue}")), 1)

    def test_rem_and_keyword_widths(self):
        self.assertEqual(len(cr.thick_left_borders(".a{border-left:.25rem solid red}")), 1)
        self.assertEqual(cr.thick_left_borders(".a{border-left:.1rem solid red}"), [])
        self.assertEqual(len(cr.thick_left_borders(".a{border-left:thick solid red}")), 1)

    def test_inline_style_attribute(self):
        html = '<div style="border-left: 4px solid var(--accent)">x</div>'
        self.assertEqual(len(cr.thick_left_borders(html)), 1)

    def test_none_transparent_and_colour_only_are_ignored(self):
        self.assertEqual(cr.thick_left_borders(".a{border-left:none}"), [])
        self.assertEqual(cr.thick_left_borders(".a{border-left:4px solid transparent}"), [])
        self.assertEqual(cr.thick_left_borders(".a{border-left-color:red}"), [])

    def test_shell_timeline_two_px_line_is_fine(self):
        text = SHELL.read_text(encoding="utf-8")
        self.assertEqual(cr.thick_left_borders(text), [])


class CheckIntegrationTest(unittest.TestCase):
    def write(self, folder: str, html: str) -> Path:
        path = Path(folder) / "report.html"
        path.write_text(html, encoding="utf-8")
        return path

    def test_thick_border_is_warn_not_fail(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.write(folder, page(".note{border-left:4px solid #0a7}", '<p class="note">重點</p>'))
            fails, warns = cr.check(path)
            self.assertEqual(fails, [])
            self.assertTrue(any("left border" in w for w in warns), warns)
            run = subprocess.run([sys.executable, str(SCRIPT), str(path)],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertIn("WARN", run.stdout)
            self.assertNotIn("FAIL", run.stdout)

    def test_clean_page_is_ok(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.write(folder, page(".note{border:1px solid #ccc}", "<p>內容</p>"))
            fails, warns = cr.check(path)
            self.assertEqual((fails, warns), ([], []))

    def test_shell_has_no_fail(self):
        fails, _ = cr.check(SHELL)
        self.assertEqual(fails, [])


class ExitCodeTest(unittest.TestCase):
    def run_main(self, *names):
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = cr.main(list(names))
        return code, out.getvalue()

    def test_clean_page_exits_zero(self):
        with tempfile.TemporaryDirectory() as folder:
            done = Path(folder) / "done.html"
            done.write_text(page(body="<main><h1>三月載入速度比較</h1><p>建議方案 1.2s</p></main>"), encoding="utf-8")
            code, out = self.run_main(str(done))
        self.assertEqual(code, 0)
        self.assertIn("OK", out)
        code, out = self.run_main(str(SHELL))       # 範本本身：範例字還在，只提醒、結束代碼仍是 0
        self.assertEqual(code, 0)
        self.assertIn("sample words of the shell", out)
        self.assertNotIn("FAIL", out)

    def test_page_with_a_fail_exits_one(self):
        with tempfile.TemporaryDirectory() as folder:
            bad = Path(folder) / "bad.html"
            bad.write_text("<!doctype html><html><head><title>x</title></head><body></body></html>", encoding="utf-8")
            code, out = self.run_main(str(bad))
        self.assertEqual(code, 1)
        self.assertIn("FAIL", out)

    def test_missing_file_exits_one_even_next_to_a_clean_page(self):
        code, out = self.run_main(str(SHELL), "/nonexistent/none.html")
        self.assertEqual(code, 1)
        self.assertIn("not a file", out)


GOOD_HEAD = ('<title>測試報告</title><meta charset="utf-8">'
             '<meta name="viewport" content="initial-scale=1, width=device-width">')
GOOD_THEME = ('<style>:root{--t:#111} @media (prefers-color-scheme: dark){html:root:not([data-theme="light"]){--t:#eee}}'
              ' :root[data-theme="dark"]{--t:#eee}</style>')


def fails_of(html: str) -> list[str]:
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "report.html"
        path.write_text(html, encoding="utf-8")
        return cr.check(path)[0]


class EveryFailRuleTest(unittest.TestCase):
    """Each FAIL rule in the docstring has one page that trips it, and only it."""

    def assert_only(self, html: str, needle: str):
        got = fails_of(html)
        self.assertEqual(len(got), 1, got)
        self.assertIn(needle, got[0])

    def test_external_stylesheet(self):
        self.assert_only(page(body='<link rel="stylesheet" href="https://cdn.example/a.css">'), "external <link>")

    def test_external_font_link(self):
        self.assert_only(page(body='<link rel="preload" as="font" href="//fonts.example/f.woff2">'), "external <link>")

    def test_external_script(self):
        self.assert_only(page(body='<script src="https://cdn.example/x.js"></script>'), "external <script>")

    def test_external_image_frame_and_media(self):
        for tag in ('<img src="https://x.example/a.png">', '<iframe src="https://x.example/"></iframe>',
                    '<video poster="https://x.example/p.jpg"></video>'):
            with self.subTest(tag=tag):
                self.assert_only(page(body=tag), "external media or frame")

    def test_srcset(self):
        self.assert_only(page(body='<img src="a.png" srcset="https://x.example/a2.png 2x">'), "srcset")

    def test_css_import_and_url(self):
        self.assertTrue(any("@import" in f for f in fails_of(page('@import "https://x.example/a.css";'))))
        self.assert_only(page(".a{background:url(https://x.example/a.png)}"), "CSS url()")

    def test_base64_audio_video(self):
        self.assert_only(page(body='<audio src="data:audio/mpeg;base64,AAAA"></audio>'), "base64")

    def test_palt(self):
        self.assert_only(page('body{font-feature-settings:"palt"}'), "palt")

    def test_no_dark_media_block(self):
        html = (f'<html><head>{GOOD_HEAD}<style>:root[data-theme="dark"]{{--t:#eee}}</style></head>'
                '<body><button data-theme-toggle>t</button><script>document.querySelector("[data-theme-toggle]");</script></body></html>')
        self.assert_only(html, "prefers-color-scheme")

    def test_dark_media_block_without_light_guard(self):
        html = (f'<html><head>{GOOD_HEAD}<style>@media (prefers-color-scheme: dark){{:root{{--t:#eee}}}}'
                ' :root[data-theme="dark"]{--t:#eee}</style></head><body><button data-theme-toggle>t</button><script>document.querySelector("[data-theme-toggle]");</script></body></html>')
        self.assert_only(html, "guard")

    def test_no_manual_dark_block(self):
        html = (f'<html><head>{GOOD_HEAD}<style>@media (prefers-color-scheme: dark)'
                '{html:root:not([data-theme="light"]){--t:#eee}}</style></head><body><button data-theme-toggle>t</button><script>document.querySelector("[data-theme-toggle]");</script></body></html>')
        self.assert_only(html, 'data-theme="dark"')

    def test_no_toggle(self):
        self.assert_only(f"<html><head>{GOOD_HEAD}{GOOD_THEME}</head><body>x</body></html>", "theme toggle")

    def test_missing_title(self):
        html = page().replace("<title>測試報告</title>", "<title> </title>")
        self.assert_only(html, "<title>")

    def test_missing_viewport(self):
        html = page().replace('<meta name="viewport" content="initial-scale=1, width=device-width">', "")
        self.assert_only(html, "viewport")


class HiddenNetworkLoadTest(unittest.TestCase):
    """R5: loads that used to slip through."""

    def test_entity_quoted_css_url(self):
        body = '<div style="background:url(&quot;https://x.example/a.png&quot;)"></div>'
        self.assertTrue(any("CSS url()" in f for f in fails_of(page(body=body))))

    def test_svg_image_href_and_xlink(self):
        for tag in ('<svg><image href="https://x.example/a.png"/></svg>',
                    '<svg><image xlink:href="https://x.example/a.png"/></svg>',
                    '<svg><use href="https://x.example/s.svg#i"/></svg>'):
            with self.subTest(tag=tag):
                self.assertTrue(any("SVG" in f for f in fails_of(page(body=tag))))

    def test_inline_script_import_and_fetch(self):
        body = ('<script type="module">import x from "https://cdn.example/l.js";'
                'const m = await import("https://cdn.example/m.js"); fetch(`https://api.example/`);</script>')
        got = fails_of(page(body=body))
        self.assertTrue(any("imports" in f and "2 found" in f for f in got), got)
        self.assertTrue(any("fetch()" in f for f in got), got)

    def test_local_import_and_fetch_are_fine(self):
        body = '<script type="module">import x from "./l.js"; fetch("data.json");</script>'
        self.assertEqual(fails_of(page(body=body)), [])

    def test_prose_mentioning_fetch_is_fine(self):
        self.assertEqual(fails_of(page(body='<p>fetch("https://api.example/") 是範例</p>')), [])

    def test_dark_tokens_only_in_html_comment_fail(self):
        html = (f'<html><head>{GOOD_HEAD}<!-- @media (prefers-color-scheme: dark) '
                'html:root:not([data-theme="light"]) :root[data-theme="dark"] data-theme-toggle --></head><body><p>內容</p></body></html>')
        got = fails_of(html)
        self.assertEqual(len(got), 3, got)

    def test_dark_tokens_only_in_css_comment_fail(self):
        html = (f'<html><head>{GOOD_HEAD}<style>/* :root[data-theme="dark"]{{--t:#eee}} */'
                '@media (prefers-color-scheme: dark){html:root:not([data-theme="light"]){--t:#eee}}</style>'
                '</head><body><button data-theme-toggle>t</button><script>document.querySelector("[data-theme-toggle]");</script></body></html>')
        self.assertEqual(len(fails_of(html)), 1)

    def test_commented_out_thick_border_does_not_warn(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "report.html"
            path.write_text(page("/* .a{border-left:4px solid red} */"), encoding="utf-8")
            self.assertEqual(cr.check(path), ([], []))


class StructureTest(unittest.TestCase):
    def problems(self, text):
        return cr.structure_problems(text)

    def doubts(self, text):
        return cr.structure_findings(text)[1]

    def test_the_shell_and_the_base_page_are_whole(self):
        self.assertEqual(self.problems(SHELL.read_text(encoding="utf-8")), [])
        self.assertEqual(self.problems(page(body="<main><p>內容</p></main>")), [])

    def test_style_that_never_closes(self):
        cut = page(body="<p>內容</p>").replace("</style>", "", 1)
        found = self.problems(cut)
        self.assertTrue(any("<style> opens 1 time(s) but closes 0" in f for f in found), found)
        self.assertTrue(any("no <body>" in f for f in found), found)

    def test_script_that_never_closes(self):
        whole = page(body="<p>內容</p>")
        cut = whole[: whole.rindex("</script>")] + "</body></html>"
        found = self.problems(cut)
        self.assertTrue(any("<script> opens 1" in f for f in found), found)

    def test_file_cut_before_the_end(self):
        whole = page(body="<p>內容</p>")
        found = self.problems(whole[: whole.index("</body>")])
        self.assertEqual(sorted(found), ["no closing </body>; the file looks cut off",
                                         "no closing </html>; the file looks cut off"])

    def test_body_with_nothing_to_read(self):
        found = self.problems("<!doctype html><html><head><title>t</title><style>p{color:red}</style></head>"
                              "<body><script>var a = 1;</script></body></html>")
        self.assertEqual(found, ["<body> has no readable text"])

    def test_closing_tag_text_inside_a_script_string_is_fine(self):
        body = '<p>內容</p><script>var s = "<style>" + "<body>";</script>'
        self.assertEqual(self.problems(page(body=body)), [])

    def cut(self, start_mark, end_mark, keep=""):
        text = SHELL.read_text(encoding="utf-8")
        start = text.index(start_mark)
        return text[:start] + keep + text[text.index(end_mark, start):]

    def test_main_removed_or_left_open(self):
        gone = self.cut("<main", "</main>").replace("</main>", "", 1)
        self.assertEqual(self.problems(gone), [])  # a page may do without <main>...
        emptied = self.cut("<main", "</main>", "<main>")
        self.assertIn("<main> has no readable text", self.problems(emptied))  # ...but not an empty one
        text = SHELL.read_text(encoding="utf-8")
        self.assertTrue(any("<main> opens 1" in f for f in self.problems(text.replace("</main>", "", 1))))

    def test_css_cut_in_the_middle(self):
        text = SHELL.read_text(encoding="utf-8")
        start = text.index("{", text.index("<style"))
        cut = text[:start + 1] + text[text.index("}", start) + 1:]
        self.assertEqual(self.problems(cut), [])  # it warns, it does not fail
        self.assertTrue(any("CSS has" in f for f in self.doubts(cut)))
        quoted = text.replace("</style>", '.zz::before{content:"{"}</style>', 1)
        self.assertEqual([d for d in self.doubts(quoted) if "CSS has" in d], [])

    def test_buttons_without_their_script(self):
        text = SHELL.read_text(encoding="utf-8")
        first, last = text.rindex("<script"), text.rindex("</script>") + len("</script>")
        bare = text[:first] + text[last:]
        self.assertEqual(self.problems(bare), [])
        found = " / ".join(self.doubts(bare))
        self.assertIn("a theme button is on the page", found)
        self.assertIn("fix-mode buttons are on the page", found)
        module = page(body="<p>內容</p>").replace("<script>", '<script type="module">', 1)
        self.assertEqual(self.problems(module), [])  # a page written another way is not failed

    def test_without_node_it_says_scripts_were_not_parsed(self):
        with mock.patch.object(cr.shutil, "which", return_value=None):
            fails, doubts = cr.structure_findings(page(body="<p>內容</p>"))
            module = page(body="<p>內容</p>").replace("<script>", '<script type="module">', 1)
            self.assertTrue(any("node is not installed" in d for d in cr.structure_findings(module)[1]))
            data_only = ("<!doctype html><html><head><title>t</title></head><body><p>內容</p>"
                         '<script type="application/json">{"a": 1}</script><script>  </script></body></html>')
            self.assertEqual(cr.structure_findings(data_only), ([], []))  # nothing to parse, nothing to say
        self.assertEqual(fails, [])
        self.assertTrue(any("node is not installed" in d for d in doubts), doubts)

    def test_node_that_cannot_be_run_is_said_too(self):
        with mock.patch.object(cr.shutil, "which", return_value="/nonexistent/node"):
            fails, doubts = cr.structure_findings(page(body="<p>內容</p>"))
        self.assertEqual(fails, [])
        self.assertTrue(any("node could not be run" in d for d in doubts), doubts)
        timed_out = subprocess.TimeoutExpired("node", 30)
        with mock.patch.object(cr.subprocess, "run", side_effect=timed_out):
            fails, doubts = cr.structure_findings(page(body="<p>內容</p>"))
        self.assertEqual(fails, [])
        self.assertTrue(any("node could not be run (TimeoutExpired)" in d for d in doubts), doubts)

    def test_css_braces_inside_strings_comments_and_urls_are_not_counted(self):
        fine = ('.a::before{content:"\\""} .b{color:red} .c::after{content:"}"}',   # \" inside a string
                ".a::before{content:'\\''} .b::after{content:'{'}",
                '.a::before{content:"/*"} .b{color:red}',                        # a comment mark inside a string
                "/* it's { */ .a{color:red} /* don\"t } */",                      # a quote inside a comment
                ".a{background:url(data:image/svg+xml,%3Csvg{%3E)}",             # url() without quotes
                '.a{background:url("data:image/svg+xml,{")}',
                "@media (min-width:40em){.a{color:red}}")
        for css in fine:
            opening, closing = cr.css_braces(css)
            self.assertEqual(opening, closing, css)
            self.assertEqual([d for d in self.doubts(page(css)) if "CSS has" in d], [], css)
        cut = ('.a::before{content:"}"} .b{color:red',       # really one short
               ".a{color:red}} .b{color:blue}",              # really one too many
               '.a{background:url("x.png")} .b{',
               "/* { */ .a{color:red")
        for css in cut:
            self.assertTrue(any("CSS has" in d for d in self.doubts(page(css))), css)
        self.assertEqual(cr.css_braces(".a{color:red} .b{"), (2, 1))

    def test_a_script_handed_over_in_pieces_is_still_one_script(self):
        outline = cr.Outline()
        outline.handle_starttag("body", [])
        outline.handle_starttag("script", [])
        for piece in ('var a = {x: "', "</b>", '", y: 1};'):
            outline.handle_data(piece)
        outline.handle_endtag("script")
        outline.handle_starttag("script", [("type", "application/json")])
        outline.handle_data('{"a": ')
        outline.handle_endtag("script")
        outline.handle_starttag("script", [("type", "Module")])
        outline.handle_data("export {};")
        outline.handle_endtag("script")
        outline.handle_starttag("script", [("src", "local.js")])
        outline.handle_data("ignored")
        outline.handle_endtag("script")
        self.assertEqual(outline.scripts, [["plain", 'var a = {x: "</b>", y: 1};'], ["module", "export {};"]])

    def test_markup_inside_script_strings_does_not_split_or_fail_it(self):
        for body in ('<script>var a = {x: "</b>", y: 1};</script>',
                     '<script>var a = {x: 1 < 2, y: "<p id=\\"z\\">"}; if (a.x <a.y) {}</script>',
                     '<script>var a = {x: "<!-- hi -->", y: 2};</script>'):
            self.assertEqual(cr.structure_findings(page(body="<p>內容</p>" + body)), ([], []), body)

    @unittest.skipUnless(shutil.which("node"), "node is not installed, so scripts are not parsed")
    def test_module_scripts_are_parsed_by_module_rules(self):
        whole = '<p>內容</p><script type="module">import x from "./l.js"; const y = await x(); export {y};</script>'
        self.assertEqual(self.problems(page(body=whole)), [])
        cut = '<p>內容</p><script type="module">import x from "./l.js"; const y = {;</script>'
        self.assertTrue(any("inline script 1 does not parse" in f for f in self.problems(page(body=cut))))
        # what only a module may say is an error in a plain script, as it is in a browser
        plain = '<p>內容</p><script>import x from "./l.js";</script>'
        self.assertTrue(any("does not parse" in f for f in self.problems(page(body=plain))))
        upper = '<p>內容</p><script type="Text/JavaScript">var a = {;</script>'
        self.assertTrue(any("does not parse" in f for f in self.problems(page(body=upper))))

    def test_a_long_run_of_unclosed_urls_is_counted_quickly(self):
        import time
        for css in ("url(a " * 200_000, "url(" * 300_000, "url(a\n" * 200_000, '"a ' * 400_000,
                    "/* " * 400_000, "url(" + "a" * 1_200_000, ".a{" + "url(a " * 200_000 + "}"):
            began = time.monotonic()
            opening, closing = cr.css_braces(css)
            self.assertLess(time.monotonic() - began, 5, css[:12])
            self.assertEqual((opening, closing), ((1, 1) if css.startswith(".a{") else (0, 0)), css[:12])
        self.assertEqual(cr.css_braces(".a{background:url(" + "x" * 5000 + "{)}"), (2, 1))  # past the cap: left in

    @unittest.skipUnless(shutil.which("node"), "node is not installed, so scripts are not parsed")
    def test_a_return_outside_any_function_fails_in_a_plain_script(self):
        outside = '<p>內容</p><script>if (!window.x) return; var a = 1;</script>'
        self.assertTrue(any("does not parse" in f and "return" in f.lower() for f in self.problems(page(body=outside))))
        inside = '<p>內容</p><script>(function () { if (!window.x) return; })(); var f = () => { return 1; };</script>'
        self.assertEqual(self.problems(page(body=inside)), [])
        ran = '<p>內容</p><script>document.title = "ran"; throw new Error("ran");</script>'
        self.assertEqual(self.problems(page(body=ran)), [])  # scripts are compiled, never run

    def test_buttons_whose_script_is_a_module_do_not_warn(self):
        module = page(body="<p>內容</p>").replace("<script>", '<script type="module">', 1)
        self.assertEqual([d for d in self.doubts(module) if "button" in d], [])
        elsewhere = page(body="<p>內容</p>").replace("<script>", '<script src="theme.js">', 1)
        self.assertTrue(any("a theme button is on the page" in d for d in self.doubts(elsewhere)))
        only_keep = page(body="<p>內容</p><button data-fix-keep>存檔</button>")
        self.assertTrue(any("fix-mode buttons" in d for d in self.doubts(only_keep)))
        in_comment = page(body="<p>內容</p><!-- <button data-fix-toggle>✎</button> -->")
        self.assertEqual(self.doubts(in_comment), [])

    @unittest.skipUnless(shutil.which("node"), "node is not installed, so scripts are not parsed")
    def test_script_cut_in_the_middle(self):
        text = SHELL.read_text(encoding="utf-8")
        first = text.rindex("<script")
        middle = first + (text.rindex("</script>") - first) // 2
        found = self.problems(text[:middle] + text[text.rindex("</script>"):])
        self.assertTrue(any("does not parse" in f for f in found), found)
        data = page(body='<p>內容</p><script type="application/json">{"a": </script>')
        self.assertEqual(self.problems(data), [])  # only plain scripts are parsed

    def test_a_cut_shell_fails_the_whole_check(self):
        text = SHELL.read_text(encoding="utf-8")
        start, end = text.index("the main element"), text.index("<main")
        with tempfile.TemporaryDirectory() as tmp:
            broken = Path(tmp) / "broken.html"
            broken.write_text(text[:start] + text[end:], encoding="utf-8")
            fails, _ = cr.check(broken)
        self.assertTrue(any("<style>" in f for f in fails), fails)


class AnchorTest(unittest.TestCase):
    """Links inside the page whose target is gone, and ids used twice."""

    def findings(self, body):
        return cr.structure_findings(page(body=body))

    def test_the_shell_jump_list_reaches_every_section(self):
        outline = cr.Outline()
        outline.feed(SHELL.read_text(encoding="utf-8"))
        self.assertEqual(outline.jumps, ["now", "why", "next"])
        self.assertEqual(cr.anchor_findings(outline, ""), ([], []))

    def test_a_section_cut_out_of_the_middle_of_main_is_caught_by_its_link(self):
        text = SHELL.read_text(encoding="utf-8")
        start, end = text.index('<h2 id="why">'), text.index('<h2 id="next">')
        fails, doubts = cr.structure_findings(text[:start] + text[end:])
        self.assertEqual(len(fails), 1, fails)  # every tag still pairs up; only the link gives it away
        self.assertIn("#why", fails[0])
        self.assertNotIn("#now", fails[0])
        self.assertEqual(doubts, [])
        with tempfile.TemporaryDirectory() as tmp:
            broken = Path(tmp) / "broken.html"
            broken.write_text(text[:start] + text[end:], encoding="utf-8")
            run = subprocess.run([sys.executable, str(SCRIPT), str(broken)], capture_output=True, text=True)
        self.assertEqual(run.returncode, 1, run.stdout)
        self.assertIn("FAIL", run.stdout)

    def test_a_cut_page_without_a_jump_list_is_not_caught(self):
        """The limit the docs admit to: with no link into the lost piece and no recorded outline
        there is nothing to compare (OutlineTest covers the recorded case)."""
        text = SHELL.read_text(encoding="utf-8")
        start = text.index('<ul class="jump">')
        text = text[:start] + text[text.index("</ul>", start) + len("</ul>"):]
        start, end = text.index('<h2 id="why">'), text.index('<h2 id="next">')
        self.assertEqual(cr.structure_findings(text[:start] + text[end:]), ([], []))

    def test_link_to_a_missing_id_fails_and_names_it(self):
        fails, doubts = self.findings('<a href="#gone">跳</a><a href="#gone">再跳</a><a href="#also">跳</a>'
                                      '<h2 id="here">在</h2><a href="#here">跳</a>')
        self.assertEqual(len(fails), 1, fails)
        self.assertIn("2 link(s)", fails[0])  # the same name is counted once
        self.assertIn("#gone, #also", fails[0])
        self.assertEqual(doubts, [])

    def test_targets_that_count(self):
        fine = ('<a href="#a">跳</a><p id="a">內容</p>',
                '<a href="#a">跳</a><a name="a">舊式錨點</a>',
                '<a href="#%E7%B5%90%E8%AB%96">跳</a><h2 id="結論">結論</h2>',       # written percent-encoded
                '<a href="#結論">跳</a><h2 id="結論">結論</h2>',
                '<a href=" #a ">跳</a><p id="a">內容</p>',
                '<a href="#a:~:text=內容">跳</a><p id="a">內容</p>',               # a place plus marked words
                '<svg><a href="#fig"><text>圖</text></a><g id="fig"></g></svg><p>內容</p>',
                '<map><area href="#a"></map><p id="a">內容</p>')
        for body in fine:
            self.assertEqual(self.findings(body), ([], []), body)

    def test_links_that_are_not_checked(self):
        fine = ('<a href="#">來源</a>', '<a href="#top">回頂端</a>', '<a href="#TOP">回頂端</a>',
                '<a href="#:~:text=內容">標出字</a>',
                '<a href="other.html#part">另一頁</a>', '<a href="https://example.com/#part">來源</a>',
                '<a>沒有 href</a>', '<a href="">空的</a>',
                '<p>文字裡寫到 href="#nowhere" 不算</p>',
                '<pre><code>&lt;a href="#nowhere"&gt;</code></pre>',
                '<!-- <a href="#nowhere">註解裡</a> -->',
                '<template><a href="#nowhere">範本裡的連結不在頁面上</a></template>')
        for body in fine:
            self.assertEqual(self.findings("<p>內容</p>" + body), ([], []), body)

    def test_an_id_only_in_a_comment_or_in_text_is_not_a_target(self):
        for body in ('<a href="#a">跳</a><!-- <p id="a">內容</p> --><p>內容</p>',
                     '<a href="#a">跳</a><p>id="a"</p>',
                     '<a href="#a">跳</a><p id="A">大小寫不同</p>',
                     '<a href="#a">跳</a><p id="">空的</p>'):
            fails, _ = self.findings(body)
            self.assertTrue(any("#a" in f for f in fails), body)

    def test_a_name_that_a_script_spells_out_only_warns(self):
        body = ('<a href="#made">跳</a><p>內容</p>'
                '<script>var later = ["made"];</script>')
        fails, doubts = self.findings(body)
        self.assertEqual(fails, [])
        self.assertTrue(any("#made" in d and "not in the markup" in d for d in doubts), doubts)
        loose = '<a href="#made">跳</a><p>內容</p><script>var remade = 1; // made</script>'
        self.assertTrue(any("#made" in f for f in self.findings(loose)[0]))  # not spelled as a string

    def test_routes_read_by_a_script_only_warn(self):
        for where in ("#/tab/2", "#!", "#!/home", "#tab=2", "#a=1&b=2", "#%2Ftab%2F2"):
            fails, doubts = self.findings(f'<p>內容</p><a href="{where}">分頁</a>')
            self.assertEqual(fails, [], where)
            self.assertTrue(any(where in d for d in doubts), (where, doubts))

    def test_a_page_whose_script_makes_ids_or_reads_the_address_only_warns(self):
        scripts = ('document.querySelectorAll("h2").forEach(function (d, i) { d.id="sec-"+i; });',
                   'document.querySelectorAll("h2").forEach(function (d, i) { d.id = "sec-" + i; });',
                   "document.querySelector('h2').setAttribute( 'id', 'sec-' + 1);",
                   'addEventListener("hashchange", function () {});',
                   "var where = location.hash.slice(1);")
        for code in scripts:
            fails, doubts = self.findings(f'<a href="#sec-1">跳</a><h2>內容</h2><script>{code}</script>')
            self.assertEqual(fails, [], code)
            self.assertTrue(any("#sec-1" in d for d in doubts), (code, doubts))
        for code in ('if (el.id == "x") {}', 'if (el.id === "x") {}', "var valid = 1; var grid=2;",
                     'el.setAttribute("idle", "1");'):
            fails, _ = self.findings(f'<a href="#sec-1">跳</a><h2>內容</h2><script>{code}</script>')
            self.assertTrue(any("#sec-1" in f for f in fails), code)  # reading an id makes nothing

    def test_ids_inside_a_template_are_not_on_the_page(self):
        fails, doubts = self.findings('<a href="#a">跳</a><p>內容</p><template><p id="a">之後才放上去</p></template>')
        self.assertEqual(fails, [])  # a script may copy it in, so this warns rather than fails
        self.assertTrue(any("#a" in d and "<template>" in d for d in doubts), doubts)
        same = '<p id="a">頁面上</p><template><p id="a">範本裡</p><p id="a">範本裡</p></template><a href="#a">跳</a>'
        self.assertEqual(self.findings(same), ([], []))  # no "more than once" for what is not on the page
        after = '<template><p id="a">範本裡</p></template><p id="b">一</p><p id="b">二</p>'
        self.assertTrue(any("(b)" in d for d in self.findings(after)[1]))  # counting resumes after </template>

    def test_an_attribute_written_twice_counts_once_and_the_first_wins(self):
        self.assertEqual(self.findings('<a href="#a">跳</a><p id="a" id="b">內容</p>'), ([], []))
        fails, _ = self.findings('<a href="#b">跳</a><p id="a" id="b">內容</p>')
        self.assertTrue(any("#b" in f for f in fails))
        self.assertEqual(self.findings('<a href="#a" href="#gone">跳</a><p id="a">內容</p>'), ([], []))
        self.assertTrue(any("#gone" in f for f in self.findings('<a href="#gone" href="#a">跳</a><p id="a">內容</p>')[0]))

    def test_an_svg_use_that_points_at_nothing_warns(self):
        drawn = '<p>內容</p><svg><symbol id="shape"></symbol><use href="#shape"/><use xlink:href="#shape"/></svg>'
        self.assertEqual(self.findings(drawn), ([], []))
        fails, doubts = self.findings('<p>內容</p><svg><use href="#shape"/><use href="#shape"/><use href="other.svg#x"/></svg>')
        self.assertEqual(fails, [])
        self.assertEqual(len(doubts), 1, doubts)
        self.assertIn("1 SVG <use> element(s)", doubts[0])
        self.assertIn("#shape", doubts[0])

    def test_the_same_id_twice_warns_and_does_not_fail(self):
        fails, doubts = self.findings('<h2 id="a">一</h2><h2 id="a">二</h2><h2 id="b">三</h2>'
                                      '<p id="c">四</p><p id="c">五</p><p id="c">六</p><a href="#a">跳</a>')
        self.assertEqual(fails, [])
        self.assertEqual(len(doubts), 1, doubts)
        self.assertIn("2 id(s) appear more than once (a, c)", doubts[0])
        self.assertEqual(self.findings('<p id="a">一</p><a name="a">同名的舊式錨點</a>'), ([], []))

    def test_whole_check_reports_both(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "report.html"
            path.write_text(page(body='<a href="#gone">跳</a><p id="a">一</p><p id="a">二</p>'), encoding="utf-8")
            fails, warns = cr.check(path)
        self.assertEqual(len(fails), 1, fails)
        self.assertIn("#gone", fails[0])
        self.assertTrue(any("more than once" in w for w in warns), warns)


def without_jump_list(text: str) -> str:
    start = text.index('<ul class="jump">')
    return text[:start] + text[text.index("</ul>", start) + len("</ul>"):]


def cut_out(text: str, start_mark: str, end_mark: str) -> str:
    """Drop everything from start_mark up to (not including) end_mark, as a bad replace would."""
    start = text.index(start_mark)
    return text[:start] + text[text.index(end_mark, start):]


class OutlineTest(unittest.TestCase):
    """A piece cut out of <main> with every tag still paired, caught by the outline --record wrote."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "report.html"

    def tearDown(self):
        self.tmp.cleanup()

    def cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)

    def recorded(self, text: str) -> str:
        """Put text in the page, record its outline from the command line, return the page as recorded."""
        self.path.write_text(text, encoding="utf-8")
        self.record_run = self.cli("--record", str(self.path))
        return self.path.read_text(encoding="utf-8")

    def rewrite(self, text: str):
        self.path.write_text(text, encoding="utf-8")

    def outline_fails(self):
        return [f for f in cr.check(self.path)[0] if "fewer parts than" in f]

    def test_a_section_cut_out_of_a_recorded_page_without_a_jump_list_fails(self):
        whole = self.recorded(without_jump_list(SHELL.read_text(encoding="utf-8")))
        self.rewrite(cut_out(whole, '<h2 id="why">', '<h2 id="next">'))
        run = self.cli(str(self.path))
        self.assertEqual(run.returncode, 1, run.stdout)  # the check before --record existed printed OK here
        self.assertIn("FAIL", run.stdout)
        self.assertIn("h2 3 -> 2", run.stdout)
        self.assertIn("--record --accept-fewer", run.stdout)  # it says how to accept a removal made on purpose
        self.assertIn("_history/ or git", run.stdout)  # and where to look first
        self.assertEqual(self.record_run.returncode, 0, self.record_run.stdout)
        self.assertEqual(whole.count('<meta name="report-outline"'), 1)

    def test_rows_and_a_card_cut_out_fail_while_the_jump_list_still_works(self):
        whole = self.recorded(SHELL.read_text(encoding="utf-8"))
        text = cut_out(whole, '<tr><td><span class="chip mine">', '<tr><td><span class="chip dropped">')
        text = cut_out(text, '<div class="card surface raised">\n      <span class="chip pick">', '</div>\n\n  <div class="bars">')
        self.rewrite(text)
        fails, warns = cr.check(self.path)
        self.assertEqual(len(fails), 1, fails)  # every link still finds its id; only the outline sees it
        self.assertIn("tr 5 -> 3", fails[0])
        self.assertIn("h3 2 -> 1", fails[0])
        self.assertNotIn("#", fails[0])
        self.assertEqual(calm(([], warns))[1], [])

    def test_wording_changes_and_added_parts_still_pass(self):
        whole = self.recorded(SHELL.read_text(encoding="utf-8"))
        changed = (whole.replace("報告標題", "新的標題").replace("項目 A", "第一項").replace("0.9s", "1.2s")
                   .replace("<p>用什麼工具", "<p>改過的說明：用什麼工具")
                   .replace('<h2 id="next">', '<h2 id="more">多加的一段</h2><p>新段落</p><ul><li>新項目</li></ul>\n  <h2 id="next">'))
        self.rewrite(changed)
        self.assertEqual(calm(cr.check(self.path)), ([], []))

    def test_what_a_browser_save_rewrites_does_not_count_as_a_cut(self):
        written = page(body=('<main><h2>表</h2><table><tr><td>一</td></tr><tr><td>二</td></tr></table>'
                             '<p>段落<div>區塊</div></p>'
                             '<div><tr><td>表格外的格子</td></tr></div>'
                             '<textarea><p>框裡的段落</p><b>框裡的字</b></textarea>'
                             '<select><div>選單裡</div></select></main>'))
        self.recorded(written)
        self.assertEqual(self.record_run.returncode, 0, self.record_run.stdout)
        # what a browser writes back for the same page: an added <tbody>, the stray </p> as an empty
        # paragraph, the cells outside a table dropped, markup in a text box escaped, the <select>
        # emptied, and a valueless attribute spelled out
        saved = (self.path.read_text(encoding="utf-8")
                 .replace("<table><tr>", "<table><tbody><tr>").replace("</tr></table>", "</tr></tbody></table>")
                 .replace("<div>區塊</div></p>", "<div>區塊</div><p></p>")
                 .replace("<div><tr><td>表格外的格子</td></tr></div>", "<div>表格外的格子</div>")
                 .replace("<p>框裡的段落</p><b>框裡的字</b>", "&lt;p&gt;框裡的段落&lt;/p&gt;&lt;b&gt;框裡的字&lt;/b&gt;")
                 .replace("<div>選單裡</div>", "")
                 .replace("<button data-theme-toggle>", '<button data-theme-toggle="">'))
        self.rewrite(saved)
        self.assertEqual(self.outline_fails(), [])

    def test_a_page_without_a_record_is_checked_as_before_with_one_note(self):
        cut = cut_out(without_jump_list(SHELL.read_text(encoding="utf-8")), '<h2 id="why">', '<h2 id="next">')
        self.rewrite(cut)
        self.assertEqual(calm(cr.check(self.path)), ([], []))
        run = self.cli(str(self.path))
        self.assertEqual(run.returncode, 0, run.stdout)
        self.assertNotIn("FAIL", run.stdout)   # 頁面是範本本身，範例字那一條提醒會在，所以不是 OK
        self.assertIn("NOTE", run.stdout)
        self.assertIn("--record", run.stdout)
        self.assertNotIn("FAIL", run.stdout)
        self.assertEqual([line for line in run.stdout.splitlines() if line.startswith("WARN")
                          and "sample words of the shell" not in line and cr.SHELL_ACCENT_MARK not in line], [])

    def test_record_refuses_a_page_that_fails_something_else(self):
        bad = page(body='<main><p>內容</p></main><script src="https://cdn.example/x.js"></script>')
        self.path.write_text(bad, encoding="utf-8")
        run = self.cli("--record", str(self.path))
        self.assertEqual(run.returncode, 1, run.stdout)
        self.assertIn("external <script>", run.stdout)
        self.assertIn("not recorded", run.stdout)
        self.assertEqual(self.path.read_text(encoding="utf-8"), bad)

    def test_fewer_parts_are_recorded_only_with_accept_fewer_and_the_run_says_what_it_accepted(self):
        whole = self.recorded(SHELL.read_text(encoding="utf-8"))
        smaller = cut_out(whole, '<div class="bars">', "<details")
        self.rewrite(smaller)
        self.assertEqual(len(self.outline_fails()), 1)
        refused = self.cli("--record", str(self.path))
        self.assertEqual(refused.returncode, 1, refused.stdout)
        self.assertIn("div 23 -> 18", refused.stdout)
        self.assertIn("--accept-fewer", refused.stdout)
        self.assertEqual(self.path.read_text(encoding="utf-8"), smaller)  # nothing written
        with self.assertRaises(ValueError):
            cr.record_outline(self.path)
        run = self.cli("--record", "--accept-fewer", str(self.path))
        self.assertEqual(run.returncode, 0, run.stdout)
        self.assertIn("accepted fewer parts: ", run.stdout)
        self.assertIn("div 23 -> 18", run.stdout)  # the run that accepts the removal shows what it accepted
        self.assertNotIn("FAIL", run.stdout)
        text = self.path.read_text(encoding="utf-8")
        self.assertEqual(text.count('name="report-outline"'), 1)
        self.assertEqual(calm(cr.check(self.path)), ([], []))

    def test_record_touches_nothing_else_and_a_second_run_changes_nothing(self):
        original = SHELL.read_bytes().replace(b"\n", b"\r\n")
        self.path.write_bytes(original)
        run = self.cli("--record", str(self.path))
        self.assertEqual(run.returncode, 0, run.stdout)
        once = self.path.read_bytes()
        head_end = original.index(b"</head>")
        added = once[head_end:len(once) - (len(original) - head_end)]
        self.assertEqual(once[:head_end] + once[head_end + len(added):], original)  # line ends kept as \r\n
        self.assertRegex(added.decode("utf-8"), r'^<meta name="report-outline" content="[a-z0-9= ]+">\r\n$')
        self.assertEqual(self.cli("--record", str(self.path)).returncode, 0)
        self.assertEqual(self.path.read_bytes(), once)

    def test_an_unreadable_record_warns_and_a_hidden_one_does_not_count(self):
        body = '<main><h2>一</h2><p>內容</p></main>'
        for meta, warned in (('<meta name="report-outline" content="">', True),
                             ('<meta name="report-outline" content="sections: many">', True),
                             ('<!-- <meta name="report-outline" content="h2=9"> -->', False),
                             ('<template><meta name="report-outline" content="h2=9"></template>', False)):
            self.rewrite(page(body=body).replace("</head>", meta + "</head>"))
            fails, warns = cr.check(self.path)
            self.assertEqual(fails, [], meta)
            self.assertEqual(any("outline" in w for w in warns), warned, (meta, warns))

    def test_a_page_without_main_is_measured_on_its_body(self):
        whole = self.recorded(page(body="<h2>一</h2><p>第一段</p><h2>二</h2><p>第二段</p>"))
        self.assertEqual(self.record_run.returncode, 0, self.record_run.stdout)
        self.rewrite(cut_out(whole, "<h2>二</h2>", "<script>"))
        fails = self.outline_fails()
        self.assertEqual(len(fails), 1, fails)
        self.assertIn("<body>", fails[0])
        self.assertIn("p 2 -> 1", fails[0])


# Markup an author may write that browsers and Python versions read differently. Each is put in
# <main><h1>標題</h1> ... <p>尾段</p></main>; the browser round trip lives in test_fix_mode_browser.py.
CORPUS = {
    "p_with_div": '<p class="lede">結論<div class="kpis"><div class="kpi">1</div></div></p>',
    "p_with_ul": '<p>清單：<ul><li>一<li>二</ul></p>',
    "td_no_tr": '<table><td>一</td><td>二</td></table>',
    "tr_outside": '<div><tr><td>表外</td></tr></div>',
    "svg_title": '<svg viewBox="0 0 10 10"><title>圖</title><rect width="5" height="5"/></svg>',
    "svg_html_inside": '<svg viewBox="0 0 10 10"><text>x</text><p>跑出去的段落</p></svg>',
    "svg_chart": ('<figure><svg viewBox="0 0 300 60" role="img"><title>量</title><g fill="currentColor">'
                  '<rect x="10" y="5" width="80" height="20"/><text x="95" y="20">一月 <tspan>80</tspan></text>'
                  '<path d="M0 0h10"/><circle cx="5" cy="5" r="2"/><line x1="0" y1="0" x2="1" y2="1"/>'
                  '<polyline points="0,0 1,1"/><polygon points="0,0 1,1 1,0"/><ellipse cx="1" cy="1" rx="1" ry="1"/>'
                  '<use href="#dot"/></g></svg><figcaption>每月量</figcaption></figure>'),
    "inline": ('<p><a href="#">連結</a><strong>粗</strong><em>斜</em><b>b</b><i>i</i><u>u</u><s>s</s>'
               '<mark>標</mark><small>小</small><sub>下</sub><sup>上</sup><code>碼</code><kbd>鍵</kbd>'
               '<abbr title="x">縮</abbr><cite>引</cite><q>語</q><time>12-19</time><del>刪</del><ins>加</ins>'
               '<label>標籤</label><button type="button">鈕</button></p><canvas></canvas>'),
    "misnested": '<p><b>粗<i>粗斜</b>斜</i></p><p><a href="#">一<a href="#">二</a></a></p>',
    "textarea": '<textarea><p>框裡</p></textarea>',
    "select_div": '<select><option>一</option><div>選單</div></select>',
    "noscript": '<noscript><p>請開 JS</p></noscript>',
    "template": '<template><section><p>樣板</p></section></template>',
    "image_tag": '<image src="a.png">',
    "selfclose_div": '<div/><span/>後面<p>段</p>',
    "h3_in_h2": '<h2>大<h3>小</h3></h2>',
    "table_in_p": '<p>前<table><tr><td>格</td></tr></table>後</p>',
    "dl_loose": '<dl><dt>詞<dd>解釋<dt>詞二<dd>解釋二</dl>',
    "details_nosum": '<details><p>沒有 summary</p></details>',
    "nested_table": '<table><tr><td><table><tr><td>內</td></tr></table></td></tr></table>',
    "caption_tr": '<table><caption>表名<tr><td>x</td></tr></caption></table>',
    "math": '<math><mi>x</mi><p>跑出</p></math>',
    "hr_in_p": '<p>上<hr>下</p>',
    "li_in_p": '<p>段<li>項</li></p>',
    "pre_in_p": '<p>段<pre>碼</pre></p>',
    "figure_in_p": '<p><figure><img src="a.png"><figcaption>說明</figcaption></figure></p>',
    "stray_end_body": '<p>前</p></body><p>後</p>',
    "button_div": '<button type="button"><div>鈕裡區塊</div></button>',
    "a_block": '<a href="#"><div>連結裡的區塊</div></a>',
    "iframe_srcdoc": '<iframe srcdoc="<p>x</p>"><p>fallback</p></iframe>',
    "summary_outside": '<summary>孤兒</summary>',
    "object_fallback": '<object data="a.svg"><p>備援</p></object>',
    "audio_fallback": '<audio src="a.mp3"><p>備援</p></audio>',
    "picture": '<picture><source srcset="a.webp"><img src="a.png"></picture>',
    "textarea_unclosed_tag": '<textarea><div>a</textarea><div>真的區塊</div>',
    "title_in_textarea": '<textarea></title><p>x</p></textarea><p>外</p>',
    "xmp": '<xmp><p>範例</p></xmp>',
    "cdata_in_body": '<p>a</p><![CDATA[ x > y ]]><div>區塊</div>',
    "bogus_comment": '<p>a</p><!x><div>區塊</div>',
    "comment_bang": '<p>a</p><!-- x --!><div>區塊</div><!-- y -->',
    "comment_dash_space": '<p>內容</p><!-- 舊版 -- > <div class="old">舊的區塊</div> --><p>後面</p>',
    "comment_abrupt": '<p>內容</p><!--><div class="x">區塊</div><p>後面</p><!-- 尾 -->',
    "lt_slash_space": '<p>a</ p><div>區塊</div>',
    "attribute_with_markup": '<div title="<textarea> <!-- x">屬性裡的字</div><p>後面</p>',
}


def corpus_page(name: str) -> str:
    return page(body="<main><h1>標題</h1>" + CORPUS[name] + "<p>尾段</p></main>")


class BrowserViewTest(unittest.TestCase):
    """browser_view: comments and raw text read the way a browser reads them, positions kept."""

    def parts(self, body):
        return cr.read_parts(page(body=f"<main>{body}</main>")).counts()

    def test_length_and_line_breaks_do_not_change(self):
        for name in CORPUS:
            text = corpus_page(name).replace("<p>尾段", "\r\n<p>尾\n段")
            view = cr.browser_view(text)
            self.assertEqual(len(view), len(text), name)
            self.assertEqual([i for i, c in enumerate(view) if c in "\r\n"],
                             [i for i, c in enumerate(text) if c in "\r\n"], name)

    def test_comments_end_where_a_browser_ends_them(self):
        self.assertEqual(self.parts('<!-- a -- > <div>藏</div> --><p>外</p>')["div"], 0)
        self.assertEqual(self.parts('<!-- a --!><div>外</div><!-- b -->')["div"], 1)
        self.assertEqual(self.parts('<!--><div>外</div>')["div"], 1)
        self.assertEqual(self.parts('<!---><div>外</div>')["div"], 1)
        self.assertEqual(self.parts('<!-- 沒有結尾 <div>藏</div>')["div"], 0)
        self.assertEqual(self.parts('<!x><?y><div>外</div></ z><p>外</p>'), {"div": 1, "p": 1})

    def test_raw_text_is_blanked_and_its_end_tag_tidied(self):
        for tag in ("textarea", "title", "xmp", "iframe", "noembed", "noframes", "noscript", "script", "style"):
            text = f'<{tag} a="1"><p>裡面</p><!-- x</{tag}  data-x="y"><p>外面</p>'
            view = cr.browser_view(text)
            self.assertNotIn("<p>裡面", view, tag)
            self.assertIn(f'</{tag}', view, tag)
            self.assertNotIn('data-x', view, tag)
            self.assertIn("<p>外面</p>", view, tag)
        self.assertEqual(cr.browser_view("<plaintext><p>x</p></body></html>"), "<plaintext>" + " " * 22)
        # a browser never ends plaintext, not even at its own end tag
        self.assertEqual(self.parts("<p>前</p><plaintext><p>x</p></plaintext><div>y</div>"), {"p": 1})
        self.assertEqual(self.parts('<textarea><p>框裡</p><b>字</b></textarea><p>外</p>'), {"p": 1})

    def test_tags_inside_attribute_values_are_not_tags(self):
        self.assertEqual(self.parts('<div title="<textarea> <!-- x">字</div><p>後</p>'), {"div": 1, "p": 1})
        self.assertEqual(self.parts("<div title='<script>'>字</div><p>後</p>"), {"div": 1, "p": 1})

    def test_closed_off_elements_close_only_on_their_own_end_tag(self):
        counts = self.parts('<select><option>一</option></textarea></title><div>選單</div></select><div>外</div>')
        self.assertEqual(counts["div"], 1)  # </textarea> and </title> do not close a <select>

    def test_every_python_counts_the_same(self):
        """Record with one Python, check with another: the counts must not depend on the version."""
        found = {}
        for candidate in (sys.executable, "/usr/bin/python3", *(shutil.which(f"python3.{n}") or "" for n in range(9, 17))):
            if not candidate or not Path(candidate).exists():
                continue
            ran = subprocess.run([candidate, "-c", "import sys; print('%d.%d' % sys.version_info[:2])"],
                                 capture_output=True, text=True)
            if ran.returncode == 0:
                found.setdefault(ran.stdout.strip(), candidate)
        if len(found) < 2:
            self.skipTest(f"only Python {', '.join(found)} here; two versions are needed")
        with tempfile.TemporaryDirectory() as tmp:
            pages = Path(tmp) / "pages.json"
            pages.write_text(json.dumps({name: corpus_page(name) for name in CORPUS}), encoding="utf-8")
            driver = ("import json, sys; sys.path.insert(0, sys.argv[1]); import check_report as cr; "
                      "pages = json.load(open(sys.argv[2], encoding='utf-8')); "
                      "print(json.dumps({n: cr.outline_text(cr.read_parts(t).counts()) for n, t in pages.items()}))")
            outputs = {}
            for version, python in found.items():
                ran = subprocess.run([python, "-c", driver, str(SCRIPT.parent), str(pages)],
                                     capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
                self.assertEqual(ran.returncode, 0, ran.stderr)
                outputs[version] = json.loads(ran.stdout)
        first, *others = outputs.items()
        for version, counts in others:
            differ = {n: (first[1][n], counts[n]) for n in CORPUS if first[1][n] != counts[n]}
            self.assertEqual(differ, {}, f"Python {first[0]} and {version} count differently")


class RecordGateTest(unittest.TestCase):
    """Items that --record refuses, and how a lost record is found again."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        self.path = self.root / "report.html"

    def tearDown(self):
        self.tmp.cleanup()

    def cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True)

    def recorded_shell(self) -> str:
        self.path.write_text(SHELL.read_text(encoding="utf-8"), encoding="utf-8")
        cr.record_outline(self.path)
        return self.path.read_text(encoding="utf-8")

    def test_another_fail_does_not_hide_the_shrink_and_accept_fewer_does_not_skip_it(self):
        whole = self.recorded_shell()
        bad = cut_out(whole, '<h2 id="why">', '<h2 id="next">').replace("</main>", '<img src="https://x.example/a.png"></main>')
        self.path.write_text(bad, encoding="utf-8")
        for flags in (["--record"], ["--record", "--accept-fewer"]):
            run = self.cli(*flags, self.path)
            self.assertEqual(run.returncode, 1, run.stdout)
            self.assertIn("external media", run.stdout)
            self.assertIn("fewer parts than recorded", run.stdout)
            self.assertIn("outline not recorded", run.stdout)
            self.assertEqual(self.path.read_text(encoding="utf-8"), bad)

    def test_accept_fewer_goes_with_record_only(self):
        self.recorded_shell()
        run = self.cli("--accept-fewer", self.path)
        self.assertEqual(run.returncode, 2, run.stdout)

    def keep_in_history(self, text: str, name: str):
        folder = self.root / "_history"
        folder.mkdir(exist_ok=True)
        (folder / name).write_text(text, encoding="utf-8")

    def test_a_record_lost_since_the_newest_history_copy_warns_and_a_cut_fails(self):
        whole = self.recorded_shell()
        start = whole.index('<meta name="report-outline"')
        bare = whole[:start] + whole[whole.index("\n", start) + 1:]
        self.keep_in_history(SHELL.read_text(encoding="utf-8"), "report.20261219-090000.html")  # older, no record
        self.keep_in_history(whole, "report.20261219-100000.html")
        self.keep_in_history(bare, "report.20261219-110000.html")  # the stale tab's first save
        self.path.write_text(bare, encoding="utf-8")
        fails, warns = cr.check(self.path)
        self.assertEqual(fails, [])
        self.assertTrue(any("record is gone" in w and "report.20261219-100000.html" in w for w in warns), warns)
        cut = cut_out(without_jump_list(bare), '<h2 id="why">', '<h2 id="next">')
        self.path.write_text(cut, encoding="utf-8")
        fails, _ = cr.check(self.path)
        self.assertEqual(len(fails), 1, fails)
        self.assertIn("record is gone", fails[0])
        self.assertIn("h2 3 -> 2", fails[0])
        self.assertIn("report.20261219-110000.html", fails[0])  # where to compare: the newest copy
        self.assertEqual(self.cli("--record", self.path).returncode, 1)  # the history record gates too
        self.assertEqual(self.cli("--record", "--accept-fewer", self.path).returncode, 0)
        self.assertEqual(calm(cr.check(self.path)), ([], []))

    def test_a_page_in_a_sub_folder_finds_its_history_above(self):
        (self.root / "sub").mkdir()
        page_path = self.root / "sub" / "report.html"
        page_path.write_text(SHELL.read_text(encoding="utf-8"), encoding="utf-8")
        cr.record_outline(page_path)
        whole = page_path.read_text(encoding="utf-8")
        self.keep_in_history(whole, "sub__report.20261219-100000.html")
        self.keep_in_history(whole.replace("<h2", "<h3"), "report.20261219-120000.html")  # another page
        start = whole.index('<meta name="report-outline"')
        page_path.write_text(whole[:start] + whole[whole.index("\n", start) + 1:], encoding="utf-8")
        warns = cr.check(page_path)[1]
        self.assertTrue(any("sub__report.20261219-100000.html" in w for w in warns), warns)

    @unittest.skipUnless(shutil.which("git"), "git is not installed")
    def test_a_record_lost_since_the_last_commit_warns(self):
        whole = self.recorded_shell()
        git = ["git", "-C", str(self.root), "-c", "user.name=test", "-c", "user.email=test@example.invalid",
               "-c", "commit.gpgsign=false"]
        for step in (["init", "-q"], ["add", "report.html"], ["commit", "-q", "-m", "page"]):
            self.assertEqual(subprocess.run(git + step, capture_output=True).returncode, 0, step)
        start = whole.index('<meta name="report-outline"')
        self.path.write_text(whole[:start] + whole[whole.index("\n", start) + 1:], encoding="utf-8")
        warns = cr.check(self.path)[1]
        self.assertTrue(any("the last git commit" in w for w in warns), warns)

    def test_a_record_inside_a_text_box_and_head_end_inside_the_title_are_left_alone(self):
        text = (page(body='<main><h2>怎麼記錄</h2><textarea readonly><meta name="report-outline" content="h2=1">'
                          '</head></textarea><p>完</p></main>')
                .replace("<title>測試報告</title>", "<title>示範 </head> 標籤</title>"))
        self.path.write_text(text, encoding="utf-8")
        self.assertEqual(self.cli("--record", self.path).returncode, 0)
        after = self.path.read_text(encoding="utf-8")
        self.assertIn('<textarea readonly><meta name="report-outline" content="h2=1"></head></textarea>', after)
        self.assertIn("<title>示範 </head> 標籤</title>", after)
        self.assertIn('</style><meta name="report-outline" content="h2=1 p=1">\n</head>', after)  # the real </head>
        self.assertEqual(after.count('name="report-outline"'), 2)

    def test_svg_drawing_and_inline_parts_are_counted(self):
        self.path.write_text(corpus_page("svg_chart").replace("<h1>標題</h1>", "<h1>標題</h1>" + CORPUS["inline"]),
                             encoding="utf-8")
        cr.record_outline(self.path)
        whole = self.path.read_text(encoding="utf-8")
        for start, end, lost in (('<rect x="10"', "<path", "rect 1 -> 0"),
                                 ("<strong>", "<b>", "strong 1 -> 0"),
                                 ('<a href="#">連結</a>', "<strong>", "a 1 -> 0")):
            self.path.write_text(cut_out(whole, start, end), encoding="utf-8")
            fails = cr.check(self.path)[0]
            self.assertTrue(any(lost in f for f in fails), (lost, fails))

    def test_a_kind_swapped_for_another_reads_as_replaced(self):
        whole = self.recorded_shell()
        swapped = (whole.replace('<div class="card surface raised">', '<article class="card surface raised">')
                   .replace("</p>\n    </div>", "</p>\n    </article>"))
        self.path.write_text(swapped, encoding="utf-8")
        fails = cr.check(self.path)[0]
        self.assertEqual(len(fails), 1, fails)
        self.assertIn("div 23 -> 21", fails[0])
        self.assertIn("replaced", fails[0])


class RecordFormatTest(unittest.TestCase):
    def test_every_piece_must_be_a_known_kind_and_a_number_once(self):
        self.assertEqual(cr.read_outline("h2=1 p=two div=1x"), ({"h2": 1}, ["p=two", "div=1x"]))
        self.assertEqual(cr.read_outline("p=9 p=1 h2=2"), ({"h2": 2}, ["p=9", "p=1"]))
        self.assertEqual(cr.read_outline("H2=3  P=4\n"), ({"h2": 3, "p": 4}, []))
        self.assertEqual(cr.read_outline("blink=2 h2=1"), ({"h2": 1}, ["blink=2"]))
        self.assertEqual(cr.read_outline(""), ({}, []))

    def test_a_partly_readable_record_warns_and_still_compares_the_rest(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "report.html"
            head = '<meta name="report-outline" content="h2=2 p=two div=1x">'
            path.write_text(page(body="<main><h2>一</h2><p>內容</p></main>").replace("</head>", head + "</head>"),
                            encoding="utf-8")
            fails, warns = cr.check(path)
        self.assertTrue(any("h2 2 -> 1" in f for f in fails), fails)
        self.assertTrue(any("p=two, div=1x" in w for w in warns), warns)


class RecordWriteTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "report.html"

    def tearDown(self):
        self.tmp.cleanup()

    def leftovers(self):
        return [p.name for p in self.path.parent.iterdir() if p.name.endswith(".writing")]

    def test_without_head_end_it_goes_in_front_of_body(self):
        self.path.write_text(page(body="<main><h2>一</h2><p>內容</p></main>").replace("</head>", ""), encoding="utf-8")
        cr.record_outline(self.path)
        after = self.path.read_text(encoding="utf-8")
        self.assertIn('</style><meta name="report-outline" content="h2=1 p=1">\n<body>', after)

    def test_bom_and_line_ends_are_kept(self):
        original = ("\ufeff" + page(body="<main><h2>一</h2><p>內容</p></main>")).replace("\n", "\r\n").encode("utf-8")
        self.path.write_bytes(original)
        cr.record_outline(self.path)
        after = self.path.read_bytes()
        self.assertTrue(after.startswith(b"\xef\xbb\xbf<!doctype"))
        self.assertEqual(after.replace(b'<meta name="report-outline" content="h2=1 p=1">\r\n', b""), original)

    def test_a_file_that_is_not_utf8_is_left_alone(self):
        original = page(body="<main><h2>一</h2><p>café</p></main>").encode("utf-8").replace("é".encode("utf-8"), b"\xe9")
        self.path.write_bytes(original)
        with self.assertRaises(ValueError):
            cr.record_outline(self.path)
        self.assertEqual(self.path.read_bytes(), original)

    def test_other_attributes_and_the_place_of_an_old_record_are_kept(self):
        body = '<main><meta name="report-outline" data-note="keep me" content=h2=9 /><h2>一</h2><p>內容</p></main>'
        self.path.write_text(page(body=body), encoding="utf-8")
        cr.record_outline(self.path, accept_fewer=True)
        after = self.path.read_text(encoding="utf-8")
        self.assertIn('<main><meta name="report-outline" data-note="keep me" content="h2=1 p=1" /><h2>', after)
        self.assertEqual(after.count("report-outline"), 1)

    def test_content_written_inside_another_attribute_is_not_the_attribute(self):
        new = "h2=2 p=1"
        self.assertEqual(cr.with_content('<meta name="report-outline" data-note="old content=1" content="h2=5">', new),
                         f'<meta name="report-outline" data-note="old content=1" content="{new}">')
        self.assertEqual(cr.with_content("<meta data-x='a content=b' name=report-outline content=h2=9 />", new),
                         f"<meta data-x='a content=b' name=report-outline content=\"{new}\" />")
        self.assertEqual(cr.with_content("<meta name=report-outline content>", new),
                         f'<meta name=report-outline content="{new}">')
        self.assertEqual(cr.with_content('<meta name="report-outline" data-note="content=1">', new),
                         f'<meta content="{new}" name="report-outline" data-note="content=1">')
        self.assertEqual(cr.with_content("<meta content='a' content='b' name=report-outline>", new),
                         f"<meta content=\"{new}\" content='b' name=report-outline>")  # the first one counts

    def test_a_link_is_followed_and_stays_a_link(self):
        real = self.path.with_name("real.html")
        real.write_text(page(body="<main><h2>一</h2><p>內容</p></main>"), encoding="utf-8")
        self.path.symlink_to(real)
        run = subprocess.run([sys.executable, str(SCRIPT), "--record", str(self.path)], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout)
        self.assertIn("the file the link points at", run.stdout)
        self.assertIn(str(real.resolve()), run.stdout)
        self.assertTrue(self.path.is_symlink())
        self.assertIn('content="h2=1 p=1"', real.read_text(encoding="utf-8"))
        self.assertEqual(cr.check(self.path), ([], []))

    def test_read_only_and_hard_linked_files_are_left_alone(self):
        text = page(body="<main><h2>一</h2><p>內容</p></main>")
        self.path.write_text(text, encoding="utf-8")
        os.chmod(self.path, 0o444)
        try:
            run = subprocess.run([sys.executable, str(SCRIPT), "--record", str(self.path)], capture_output=True, text=True)
            self.assertEqual(run.returncode, 1, run.stdout)
            self.assertIn("read-only", run.stdout)
            self.assertEqual(self.path.read_text(encoding="utf-8"), text)
            self.assertEqual(self.path.stat().st_mode & 0o777, 0o444)
        finally:
            os.chmod(self.path, 0o644)
        twin = self.path.with_name("twin.html")
        os.link(self.path, twin)
        with self.assertRaises(PermissionError) as refused:
            cr.record_outline(self.path)
        self.assertIn("hard links", str(refused.exception))
        self.assertEqual((self.path.read_text(encoding="utf-8"), twin.read_text(encoding="utf-8")), (text, text))
        self.assertEqual(self.leftovers(), [])

    def test_two_records_warn_and_record_refuses(self):
        head = '<meta name="report-outline" content="h2=1"><meta name="report-outline" content="h2=7 p=7">'
        text = page(body="<main><h2>一</h2><p>內容</p></main>").replace("</head>", head + "</head>")
        self.path.write_text(text, encoding="utf-8")
        warns = cr.check(self.path)[1]
        self.assertTrue(any("2 <meta" in w for w in warns), warns)
        with self.assertRaises(ValueError):
            cr.record_outline(self.path)
        self.assertEqual(self.path.read_text(encoding="utf-8"), text)

    def test_a_failed_write_leaves_the_page_and_no_draft(self):
        text = page(body="<main><h2>一</h2><p>內容</p></main>")
        self.path.write_text(text, encoding="utf-8")
        with mock.patch.object(cr.os, "replace", side_effect=OSError(28, "No space left on device")):
            with self.assertRaises(OSError):
                cr.record_outline(self.path)
            import contextlib
            import io
            with contextlib.redirect_stdout(io.StringIO()) as out:
                code = cr.main(["--record", str(self.path)])
        self.assertEqual(code, 1)
        self.assertIn("outline not recorded", out.getvalue())
        self.assertEqual(self.path.read_text(encoding="utf-8"), text)
        self.assertEqual(self.leftovers(), [])

    def test_a_file_changed_after_it_was_read_is_not_written(self):
        text = page(body="<main><h2>一</h2><p>內容</p></main>")
        self.path.write_text(text, encoding="utf-8")
        read = self.path.read_bytes()
        self.path.write_text(text.replace("內容", "別人剛改的"), encoding="utf-8")
        with self.assertRaises(ValueError):
            cr.record_outline(self.path, data=read)
        self.assertIn("別人剛改的", self.path.read_text(encoding="utf-8"))

    def test_permissions_are_kept(self):
        self.path.write_text(page(body="<main><h2>一</h2><p>內容</p></main>"), encoding="utf-8")
        os.chmod(self.path, 0o640)
        cr.record_outline(self.path)
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o640)


class FalseFailTest(unittest.TestCase):
    """R13: valid pages that used to FAIL."""

    def test_extra_space_in_media_query(self):
        html = page().replace("prefers-color-scheme: dark", "prefers-color-scheme:  dark")
        self.assertEqual(fails_of(html), [])

    def test_title_with_attribute(self):
        self.assertEqual(fails_of(page().replace("<title>", '<title lang="zh">')), [])

    def test_canonical_and_alternate_links(self):
        body = ('<link rel="canonical" href="https://example.com/r">'
                '<link rel="alternate" hreflang="en" href="https://example.com/en">')
        self.assertEqual(fails_of(page(body=body)), [])

    def test_alternate_stylesheet_still_fails(self):
        body = '<link rel="alternate stylesheet" href="https://example.com/a.css">'
        self.assertTrue(any("external <link>" in f for f in fails_of(page(body=body))))

    def test_escaped_markup_in_code_sample_is_text(self):
        body = '<pre><code>&lt;script src="https://cdn.example/x.js"&gt;&lt;/script&gt;</code></pre>'
        self.assertEqual(fails_of(page(body=body)), [])


class MixedSpacingTest(unittest.TestCase):
    """中文字緊貼英文字母或數字就不通過；程式碼、網址、檔名、數學式、引文與屬性值不算。"""

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp(prefix="spacing-"))
        self.addCleanup(shutil.rmtree, self.folder, ignore_errors=True)
        self.path = self.folder / "report.html"

    def write(self, body: str) -> Path:
        self.path.write_bytes(page(body=body).encode("utf-8"))
        return self.path

    def run_script(self, *words):
        return subprocess.run([sys.executable, str(SCRIPT), *words], capture_output=True, text=True)

    def pieces(self, words):
        return [piece for _, piece in cr.spacing_gaps(words)]

    def test_text_reports_all_four_directions(self):
        for words in ("打開Claude", "Claude很好", "第3", "3章"):
            self.assertEqual(len(self.pieces(words)), 1, words)
        self.assertEqual(self.pieces("用AI做圖卡"), ["用AI做圖卡"])      # 擠在一起的兩個交界算一處
        self.assertEqual(self.pieces("打開Claude Code的設定"), ["打開Claude", "Code的設定"])

    def test_text_leaves_spaced_words_and_exceptions_alone(self):
        for words in ("打開 Claude Code 的設定", "第 3 章", "3D 列印、A4 紙、4K 螢幕、H3 模型、MP4 檔、1080p 畫質",
                      "「AI」很強（GPT）好，Claude。", "到https://example.com/a看", "寄到me@example.com即可",
                      "改report.html再跑", "放在assets/fonts/裡", "用`npm install`安裝", "算$x^2+1$的值",
                      "標籤#AI工具 帳號@someone", "色碼#E27F2E很亮", "填{{name}}這格", "純中文，沒有英數。", "plain English 123",
                      "他說「用AI做圖」很快"):
            self.assertEqual(self.pieces(words), [], words)

    def test_dates_tags_and_prices_no_longer_hide_the_rest(self):
        """F8：日期、#標籤、@帳號、兩個價錢中間的字以前整段不報。"""
        self.assertEqual(self.pieces("報名到3/31止，1/15開課，24/7客服"), ["報名到3/31止", "1/15開課", "24/7客服"])
        self.assertEqual(self.pieces("排名#1的AI工具用AI做圖"), ["排名#1的AI工具用AI做"])   # N5：#1 是排名，不是標籤
        self.assertEqual(self.pieces("追蹤@arry老師用AI"), ["老師用AI"])
        self.assertEqual(self.pieces("原價$3000的AI課，早鳥$2000起"), ["價$3000的AI課", "鳥$2000起"])

    def test_html_reads_visible_text_only(self):
        page_ = ('<html><head><title>報告</title><style>.a{color:red}/*中文abc*/</style></head><body>\n'
                 '<h1>用<b>AI</b>做圖卡</h1>\n'
                 '<p>執行<code>npm</code>安裝，見<a href="中文abc.html" title="圖1說明">說明</a>。</p>\n'
                 '<p class="katex">設x為3則</p><div data-verbatim>原文abc照抄</div><div data-spacing-ignore>原文abc照抄</div>\n'
                 '<blockquote>他說AI很好</blockquote><pre>中文abc</pre>\n'
                 '<p>第 3 章<br>共5頁</p><script>var a="中文abc"</script><!-- 註解abc -->\n'
                 '<div><b>0.9s</b><span>載入時間</span></div>\n'
                 '</body></html>')
        self.assertEqual(cr.spacing_html_scan(page_)[0], [(2, "用AI做圖卡"), (6, "共5頁")])

    def test_a_less_than_sign_in_a_script_does_not_hide_the_rest(self):
        """F4：<script> 裡的 i<n 以前會把後面整份吃掉。"""
        for source in ("<script>for(i=0;i<n;i++){}</script><p>我們用AI做圖</p><p>第3章</p>",
                       "<script>el.innerHTML=`<b>${x}</b>`;if(a<b)c();</script><p>我們用AI做圖</p><p>第3章</p>",
                       "<p data-verbatim>原文用AI<p>我們用AI做圖<p>第3章",
                       "<p>執行<code>npm</p><p>我們用AI做圖</p><p>第3章</p>"):
            self.assertEqual([piece for _, piece in cr.spacing_html_scan(source)[0]], ["我們用AI做圖", "第3章"], source)

    def test_class_and_marker_names_are_whole_words(self):
        """F11：class 只認完整名稱；data-verbatim 要是屬性名，值寫 false 不算。"""
        for source in ('<div class="promo-code">限AI課程</div>', '<div class="math-note">用AI</div>',
                       '<p data-verbatim="false">用AI</p>', '<p title="not data-verbatim">用AI</p>'):
            self.assertEqual(len(cr.spacing_html_scan(source)[0]), 1, source)
        for source in ('<div class="code">用AI</div>', '<span class="katex">第3章</span>', '<p data-verbatim>用AI</p>',
                       '<p data-spacing-ignore>用AI</p>'):
            self.assertEqual(cr.spacing_html_scan(source)[0], [], source)

    def test_character_references_and_line_numbers(self):
        """F12、F13：數字字元參照要解開；行號是交界所在的那一行。"""
        self.assertEqual(cr.spacing_html_scan("<p>我們用&#x41;I做圖</p>")[0], [(1, "我們用AI做圖")])
        self.assertEqual(cr.spacing_html_scan("<html>\n<p>\n第一行沒事\n第二行沒事\n第五行有第3章\n</p>")[0], [(5, "第五行有第3章")])

    def test_fail_line_lists_every_place(self):
        fail, warn = cr.spacing_findings("<h1>\n用AI做圖卡</h1>\n<p>共5頁</p>")
        self.assertIsNone(warn)
        for words in (cr.SPACING_MARK + "：2 處", "L2「用AI做圖卡」", "L3「共5頁」", "--fix-spacing", "data-verbatim", "--allow-spacing"):
            self.assertIn(words, fail)
        many = cr.spacing_findings("".join(f"<p>第{n}章</p>" for n in range(40)))[0]
        self.assertIn("40 處", many)
        self.assertIn("還有 10 處", many)

    def test_a_skipped_element_left_open_is_told(self):
        fail, warn = cr.spacing_findings("<p>好</p>\n<blockquote>原文用AI\n<p>後面用AI")
        self.assertIsNone(fail)
        self.assertIn("L2 的 <blockquote>", warn)

    def test_page_with_gaps_fails(self):
        path = self.write("<p>這次改了3個檔，用Claude Code跑過。</p><p>第 3 章用 <code>npm</code> 安裝</p>")
        fails, warns = cr.check(path)
        self.assertEqual(len(fails), 1, fails)
        self.assertIn("沒有半形空白：3 處", fails[0])
        self.assertEqual(warns, [])
        run = self.run_script(str(path))
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertIn("FAIL", run.stdout)

    def test_fix_spacing_adds_spaces_and_nothing_else(self):
        body = ('<p class="用AI" title="第3章">這次改了3個檔，\r\n用<b>Claude Code</b>跑過。</p><code>用AI</code>'
                '<blockquote>他說用AI</blockquote><p data-verbatim>原話用AI</p><p>他說「用AI」</p>')
        path = self.write(body)
        before = path.read_bytes()
        run = self.run_script("--fix-spacing", str(path))
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("補了 4 處半形空白", run.stdout)
        after = path.read_bytes()
        fixed = body.replace("改了3個檔", "改了 3 個檔").replace("用<b>Claude Code</b>跑過", "用 <b>Claude Code</b> 跑過")
        self.assertEqual(after, page(body=fixed).encode("utf-8"))
        self.assertEqual(after.replace(b" ", b""), before.replace(b" ", b""))
        self.assertEqual(cr.check(path)[0], [])
        again = self.run_script("--fix-spacing", str(path))
        self.assertIn("補了 0 處半形空白", again.stdout)
        self.assertEqual(path.read_bytes(), after)

    def test_allow_spacing_needs_a_reason(self):
        path = self.write("<p>iPhone15發表會心得，共3頁</p>")
        run = self.run_script("--allow-spacing", "iPhone15發表會", "活動的正式名稱", "--fix-spacing", str(path))
        self.assertEqual(run.returncode, 0, run.stdout)
        self.assertIn("放行「iPhone15發表會」（活動的正式名稱）", run.stdout)
        self.assertRegex(run.stdout, r"--allow-spacing「iPhone15發表會」放行 1 處（第 \d+ 行）")
        self.assertIn("iPhone15發表會心得，共 3 頁", path.read_text(encoding="utf-8"))
        for reason in ("", "  "):
            run = self.run_script("--allow-spacing", "iPhone15發表會", reason, str(path))
            self.assertEqual(run.returncode, 1, run.stdout)
            self.assertIn("放行理由是空的", run.stdout)
            self.assertIn("iPhone15發表會", run.stdout)
        self.assertEqual(self.run_script(str(path), "--allow-spacing", "只有片段").returncode, 2)

    def test_shell_itself_has_no_gap(self):
        self.assertEqual(cr.spacing_html_scan(SHELL.read_text(encoding="utf-8"))[0], [])
        self.assertEqual(cr.spacing_html_fix(SHELL.read_text(encoding="utf-8"))[1], 0)

    def shown(self, markup):
        return [piece for _, piece in cr.spacing_html_scan(markup)[0]]

    def test_links_tags_and_paths_with_chinese_are_left_alone(self):
        """複驗 N1：畫面文字裡含中文的網址、路徑與標籤以前會被擋，--fix-spacing 還會把它們拆開。"""
        markup = ('<p>見 https://example.com/第3章 與 ~/Documents/第3章/a.txt，標籤 #第3週 ，網站 www.example.com/第3章 ，'
                  '<a href="https://example.com/第3頁">說明</a>，改了3個檔</p>')
        self.assertEqual(self.shown(markup), ["改了3個檔"])
        self.assertEqual(cr.spacing_html_fix(markup)[0], markup.replace("改了3個檔", "改了 3 個檔"))

    def test_ordinary_words_with_a_slash_or_a_dot_are_still_reported(self):
        """複驗 N5，以及上一輪修好的 AI/ML、3/31。"""
        for words in ("用AI/ML工具", "報名到3/31止", "1.AI工具很好用", "Mr.Wang說好", "用pull/push模式", "排名#1的工具", "我們用AI寫.NET程式"):
            self.assertTrue(self.pieces(words), words)

    def test_a_leading_number_badge_is_not_a_gap_and_glued_elements_are_joined(self):
        """複驗 N2、N7、N12。"""
        self.assertEqual(self.shown('<a href="#s0"><span class="tn">00</span>總覽</a>'), [])
        self.assertEqual(self.shown('<li><span class="num">1</span><span>同一客戶</span></li>'), [])
        self.assertEqual(len(self.shown("<p><span>01</span>打開設定</p>")), 1, "沒有 class 的不是徽章")
        self.assertEqual(cr.spacing_html_fix("<p>第<span>3</span><span>章</span></p>")[0], "<p>第 <span>3</span><span> 章</span></p>")
        self.assertEqual(len(self.shown("<li>&gt; 共3堂</li>")), 1, "文字裡行首的 > 不是引用行")

    def test_a_refused_allowance_stops_the_fix(self):
        path = self.write("<p>我們用AI做圖</p>")
        before = path.read_bytes()
        run = self.run_script("--fix-spacing", "--allow-spacing", "AI", "縮寫", str(path))
        self.assertEqual(run.returncode, 1, run.stdout)
        self.assertIn("--fix-spacing: 沒有執行", run.stdout)
        self.assertEqual(path.read_bytes(), before, "想留的那一段不能被補上空白")

    def test_an_allowance_must_hold_a_gap_and_says_what_it_let_through(self):
        """複驗 N3。"""
        path = self.write("<p>我們用AI做圖，AI很快，共13頁</p>")
        run = self.run_script("--allow-spacing", "AI", "縮寫", str(path))
        self.assertEqual(run.returncode, 1, run.stdout)
        self.assertIn("「AI」太短", run.stdout)
        self.assertIn("3 處", run.stdout)
        run = self.run_script("--allow-spacing", "用AI做", "講者的原話", "--allow-spacing", "第9章", "沒有這一段", str(path))
        self.assertRegex(run.stdout, r"--allow-spacing「用AI做」放行 1 處（第 \d+ 行）")
        self.assertIn("--allow-spacing「第9章」沒有對到任何一處", run.stdout)
        self.assertIn("2 處", run.stdout)


class AccentLoopholesTest(unittest.TestCase):
    """預設色提醒：!important 與行內 style 也認得。"""

    def setUp(self):
        self.light = cr.accent_values(cr.strip_comments(SHELL.read_text(encoding="utf-8")))[0]

    def test_important_and_inline_style(self):
        for text in (":root{--accent:%s !important}" % self.light, ":root{--accent: %s!important;}" % self.light,
                     '<body style="--accent:%s">' % self.light, "<body style='--accent: %s'>" % self.light):
            self.assertEqual(cr.shell_accent_left(text), [self.light], text)
        self.assertEqual(cr.shell_accent_left('<body style="--accent:#7a3b1d">'), [])


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_REPORT_PAGE_TESTS_TEST_CHECK_REPORT_PY_01D457B727

# report-page/tests/test_fix7.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/report-page/tests/test_fix7.py")"
cat > "{{SYNC_ROOT}}/skills/report-page/tests/test_fix7.py" <<'AGENT_LAZYPACK_REPORT_PAGE_TESTS_TEST_FIX7_PY_F18D0ACC22'
#!/usr/bin/env python3
"""第三輪複驗（2027-01-02）的修正：A3 標了不檢查的元素要留痕跡、標在整頁外層是 FAIL。"""
import importlib.util
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_report.py"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SCRIPT.parent))
_spec = importlib.util.spec_from_file_location("rp_check_report_fix7", SCRIPT)
mod = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = mod
_spec.loader.exec_module(mod)

BODY = "<p>我們用 AI 做圖，共 3 堂課，第 3 章的內容很多。</p>" * 12


class MarkedElements(unittest.TestCase):
    def test_a_mark_on_body_is_a_fail(self):
        fails, warn = mod.spacing_marks("<body data-verbatim>" + BODY.replace(" ", "") + "</body>")
        self.assertEqual(len(fails), 1)
        self.assertIn("<body data-verbatim>", fails[0])

    def test_a_wrapper_round_most_of_the_page_is_a_fail(self):
        fails, _ = mod.spacing_marks('<body><div class="page" data-spacing-ignore>' + BODY + "</div><p>頁尾</p></body>")
        self.assertEqual(len(fails), 1)

    def test_marked_elements_are_counted_and_located(self):
        fails, warn = mod.spacing_marks("<body>\n<p data-verbatim>使用者說用AI做圖</p>\n" + BODY + "</body>")
        self.assertEqual(fails, [])
        self.assertIn("有 1 個元素", warn)
        self.assertIn("第 2 行 <p data-verbatim>", warn)
        self.assertEqual(mod.spacing_marks("<body>" + BODY + "</body>"), ([], None))


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_REPORT_PAGE_TESTS_TEST_FIX7_PY_F18D0ACC22

# report-page/tests/test_fix_mode_browser.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/report-page/tests/test_fix_mode_browser.py")"
cat > "{{SYNC_ROOT}}/skills/report-page/tests/test_fix_mode_browser.py" <<'AGENT_LAZYPACK_REPORT_PAGE_TESTS_TEST_FIX_MODE_BROWSER_PY_CF8805360E'
"""report-shell.html 修字模式的真瀏覽器行為測試。

需要 Playwright（Python 套件與瀏覽器）；沒有就整組標成 skipped，不算通過也不算失敗。
執行：cd skills/report-page && python-tools-python -m unittest tests.test_fix_mode_browser -v
（用一般 python3 跑、而它沒有 playwright 時，會看到 skipped。）
"""
import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
SHELL = SKILL / "assets" / "report-shell.html"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(SKILL / "scripts"))
import check_report as cr  # noqa: E402
import serve_report as sr  # noqa: E402
from test_check_report import CORPUS, corpus_page  # noqa: E402
from test_serve_report import LiveServer  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # pragma: no cover - depends on the machine
    sync_playwright = None

TITLE = "報告標題：看完這頁要請你決定什麼"


class FixModeMixin:
    engine = ""
    device = ""  # a Playwright device name, to run the same tests at a phone's size with touch

    @classmethod
    def setUpClass(cls):
        if sync_playwright is None:
            raise unittest.SkipTest("playwright is not installed for this interpreter")
        cls.pw = sync_playwright().start()
        cls.home = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)  # macOS guards a "Downloads" folder
        how = {}
        if cls.engine == "firefox":
            # the test build of Firefox stops with "Could not find profile folder" when it may not
            # set up its folders under the real home; a throwaway home keeps it out of there
            how["env"] = {**os.environ, "HOME": cls.home.name, "CFFIXED_USER_HOME": cls.home.name}
        try:
            cls.browser = getattr(cls.pw, cls.engine).launch(**how)
        except Exception as err:  # browser binary missing
            cls.pw.stop()
            cls.home.cleanup()
            raise unittest.SkipTest(f"{cls.engine} cannot start: {str(err).splitlines()[0]}")

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls.home.cleanup()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        (self.root / "sub").mkdir()
        shutil.copyfile(SHELL, self.root / "report.html")
        shutil.copyfile(SHELL, self.root / "sub" / "index.html")
        self.srv = LiveServer(self.root)
        look = dict(self.pw.devices[self.device]) if self.device else {}
        self.ctx = self.browser.new_context(accept_downloads=True, **look)
        self.page = self.ctx.new_page()
        self.errors = []
        self.page.on("pageerror", lambda e: self.errors.append(str(e)))
        self.base = f"http://127.0.0.1:{self.srv.port}"
        self.page.goto(f"{self.base}/report.html")

    def tearDown(self):
        self.ctx.close()
        self.srv.close()
        self.tmp.cleanup()
        self.assertEqual(self.errors, [])

    # ---- helpers ----
    def saved(self, rel="report.html"):
        return (self.root / rel).read_text(encoding="utf-8")

    def fix_on(self):
        self.page.click("[data-fix-toggle]")
        self.assertEqual(self.page.get_attribute("[data-fix-toggle]", "aria-pressed"), "true")

    def open_box(self, selector, position=None):
        # the box opens only when the click lands on the text itself, so aim at the first characters
        self.page.click(selector, position=position or {"x": 14, "y": 14})
        self.page.wait_for_selector("textarea.fix-box", timeout=5000)

    def retype(self, selector, text, key="Enter", position=None):
        self.open_box(selector, position)
        self.page.fill("textarea.fix-box", text)
        self.page.press("textarea.fix-box", key)

    def keep(self):
        with self.page.expect_response(lambda r: r.request.method == "PUT") as waiting:
            self.page.click("[data-fix-keep]")
        self.page.wait_for_function("!document.body.classList.contains('unsaved')")
        return waiting.value

    def history(self):
        folder = self.root / sr.HISTORY
        return sorted(p.name for p in folder.iterdir()) if folder.is_dir() else []

    # ---- tests ----
    def test_text_is_not_editable_until_fix_mode_is_on(self):
        self.page.click("main h1")
        self.assertEqual(self.page.locator("textarea.fix-box").count(), 0)
        self.assertEqual(self.page.locator("[contenteditable]").count(), 0)

    def test_change_one_text_and_write_it_back(self):
        original = self.saved()
        self.fix_on()
        self.retype("main h1", "新的標題")
        self.assertEqual(self.page.inner_text("main h1"), "新的標題")
        self.assertEqual(self.saved(), original, "nothing is written before the user saves")
        reply = self.keep()
        self.assertEqual(reply.status, 200)
        text = self.saved()
        self.assertIn("<h1>新的標題</h1>", text)
        self.assertNotIn(TITLE, text)
        self.assertEqual(len(self.history()), 1)
        self.assertEqual((self.root / sr.HISTORY / self.history()[0]).read_text(encoding="utf-8"), original)

    def test_saved_file_is_clean_and_stable(self):
        self.fix_on()
        self.page.click("[data-theme-toggle]")           # a forced theme must not be saved
        self.page.evaluate("document.querySelector('details').open = true")  # nor an opened fold
        self.retype("main h1", "乾淨的存檔")
        self.keep()
        first = self.saved()
        self.assertTrue(first.startswith("<!doctype html>\n<!-- report-page shell"), first[:80])
        self.assertTrue(first.endswith("</html>\n"))
        body = first.split("<body", 1)[1].split("<script>", 1)[0]  # markup only: no CSS, no script
        for leftover in ("data-transient", "fix-box", "fix-note", "fixing", 'aria-pressed="true"',
                         "<textarea", "contenteditable"):
            self.assertNotIn(leftover, body, leftover)
        self.assertNotIn("data-theme=", first.split("<head", 1)[0])
        self.assertIsNone(re.search(r"<details[^>]*\sopen", first), "an opened fold was saved")
        fails, _ = cr.check(self.root / "report.html")
        self.assertEqual(fails, [])
        # saving again right away, while the status note is still up, writes the same bytes
        self.keep()
        self.assertEqual(self.saved(), first)
        # and the saved page still works after a reload
        self.page.reload()
        self.fix_on()
        self.retype("main h1", "第二次")
        self.keep()
        self.assertIn("<h1>第二次</h1>", self.saved())
        self.assertEqual(self.saved().replace("第二次", "乾淨的存檔"), first)

    def test_a_recorded_outline_survives_a_save(self):
        cr.record_outline(self.root / "report.html")
        recorded = cr.read_parts(self.saved()).counts()
        self.page.reload()
        self.fix_on()
        self.retype("main h1", "記錄過骨架的頁")
        self.retype("main .cost", "改過的代價")
        self.keep()
        text = self.saved()
        self.assertEqual(text.count('<meta name="report-outline" content="'), 1)
        self.assertEqual(cr.check(self.root / "report.html")[0], [])
        # what the browser wrote back has exactly the recorded parts: none lost, none added
        self.assertEqual(cr.read_parts(text).counts(), recorded)

    def test_a_tab_opened_before_the_record_is_asked_to_reload(self):
        cr.record_outline(self.root / "report.html")  # recorded after this tab loaded the page
        recorded = self.saved()
        self.fix_on()
        self.retype("main h1", "舊分頁改的字")
        with self.page.expect_download() as waiting:
            with self.page.expect_response(lambda r: r.request.method == "PUT") as reply:
                self.page.click("[data-fix-keep]")
        self.assertEqual(reply.value.status, 409)
        self.assertIn("<h1>舊分頁改的字</h1>", Path(waiting.value.path()).read_text(encoding="utf-8"))
        self.assertEqual(self.saved(), recorded)
        self.assertEqual(self.history(), [])
        self.page.wait_for_selector(".fix-note")
        note = self.page.inner_text(".fix-note")
        self.assertIn("重新整理", note)
        self.assertIn("不要拿下載的檔取代原檔", note)
        self.page.reload()  # a fresh tab carries the record and saves as usual
        self.fix_on()
        self.retype("main h1", "新分頁改的字")
        self.assertEqual(self.keep().status, 200)
        self.assertEqual(cr.check(self.root / "report.html")[0], [])

    def test_markup_a_browser_rewrites_keeps_every_recorded_part(self):
        """What fix mode saves is the browser's own copy of the page: it may add parts, never lose one."""
        lost = {}
        for name in CORPUS:
            path = self.root / f"case_{name}.html"
            path.write_text(corpus_page(name), encoding="utf-8")
            cr.record_outline(path)
            self.page.goto(f"{self.base}/{path.name}")
            path.write_text(self.page.evaluate("'<!doctype html>\\n' + document.documentElement.outerHTML + '\\n'"),
                            encoding="utf-8")
            found = [f for f in cr.check(path)[0] if "fewer parts than" in f]
            if found:
                lost[name] = found[0][:160]
        self.assertEqual(lost, {})

    def test_text_beside_an_element_keeps_the_element(self):
        self.page.evaluate("""() => {
            const p = document.querySelector('main .lede');
            p.innerHTML = '前段文字 <span class="chip mine">標籤</span> 後段文字';
        }""")
        self.fix_on()
        self.open_box("main .lede", position={"x": 12, "y": 10})
        self.assertEqual(self.page.input_value("textarea.fix-box"), "前段文字")
        self.page.fill("textarea.fix-box", "改過的前段")
        self.page.press("textarea.fix-box", "Enter")
        html = self.page.inner_html("main .lede")
        self.assertEqual(html, '改過的前段 <span class="chip mine">標籤</span> 後段文字')

    def test_markup_typed_or_pasted_stays_text(self):
        self.fix_on()
        self.retype("main h1", "<b>粗體</b> & <img src=x onerror=alert(1)>")
        self.assertEqual(self.page.locator("main h1 b, main h1 img").count(), 0)
        self.assertEqual(self.page.inner_text("main h1"), "<b>粗體</b> & <img src=x onerror=alert(1)>")
        self.keep()
        self.assertIn("&lt;b&gt;粗體&lt;/b&gt; &amp; &lt;img", self.saved())

    def test_line_breaks_become_spaces(self):
        self.fix_on()
        self.open_box("main h1")
        self.page.fill("textarea.fix-box", "第一行\n第二行")
        self.page.press("textarea.fix-box", "Enter")
        self.assertEqual(self.page.evaluate("document.querySelector('main h1').firstChild.nodeValue"), "第一行 第二行")

    def test_escape_cancels_and_empty_is_refused(self):
        self.fix_on()
        self.retype("main h1", "不要這個", key="Escape")
        self.assertEqual(self.page.inner_text("main h1"), TITLE)
        self.retype("main h1", "   ")
        self.assertEqual(self.page.inner_text("main h1"), TITLE)
        self.assertEqual(self.page.locator("textarea.fix-box").count(), 0)

    def test_enter_that_confirms_an_input_method_candidate_does_not_close_the_box(self):
        self.fix_on()
        self.open_box("main h1")
        self.page.evaluate("""() => {
            const box = document.querySelector('textarea.fix-box');
            box.dispatchEvent(new KeyboardEvent('keydown', {key: 'Enter', isComposing: true, bubbles: true, cancelable: true}));
            // Safari reports the candidate-confirming Enter with keyCode 229 and isComposing false
            box.dispatchEvent(new KeyboardEvent('keydown', {key: 'Enter', keyCode: 229, bubbles: true, cancelable: true}));
        }""")
        self.assertEqual(self.page.locator("textarea.fix-box").count(), 1)

    def test_clicking_elsewhere_keeps_the_change(self):
        self.fix_on()
        self.open_box("main h1")
        self.page.fill("textarea.fix-box", "點旁邊也算完成")
        self.page.click("footer")
        self.assertEqual(self.page.inner_text("main h1"), "點旁邊也算完成")

    def test_code_and_buttons_are_off_limits(self):
        self.fix_on()
        self.page.evaluate("""() => {
            const add = (html) => document.querySelector('main').insertAdjacentHTML('beforeend', html);
            add('<p id="t-code">前 <code>inline code</code></p>');
            add('<p id="t-nofix" data-no-fix>不能改的段落</p>');
            add('<p id="t-pre" style="white-space:pre-line">保留換行的段落</p>');
            add('<p id="t-ok">可以改的段落</p>');
        }""")
        at_text = {"x": 14, "y": 12}
        for selector in (".copy pre", ".copy [data-copy]", "#t-code code", "#t-nofix", "#t-pre"):
            self.page.click(selector, position=at_text)
            self.assertEqual(self.page.locator("textarea.fix-box").count(), 0, selector)
        self.page.click("#t-ok", position=at_text)   # the same click on ordinary text does open
        self.assertEqual(self.page.locator("textarea.fix-box").count(), 1)

    def test_click_beside_the_text_or_outside_main_opens_nothing(self):
        self.page.evaluate("""() => {
            document.querySelector('main').insertAdjacentHTML('afterbegin', '<p id="t-short">短</p>');
            document.body.insertAdjacentHTML('beforeend', '<p id="t-out" style="padding:20px">main 外面的字</p>');
        }""")
        self.fix_on()
        width = self.page.evaluate("document.querySelector('#t-short').getBoundingClientRect().width")
        self.page.click("#t-short", position={"x": width - 20, "y": 12})   # far right: empty space
        self.assertEqual(self.page.locator("textarea.fix-box").count(), 0)
        self.page.click("#t-out", position={"x": 30, "y": 30})
        self.assertEqual(self.page.locator("textarea.fix-box").count(), 0)
        self.page.click("#t-short", position={"x": 6, "y": 12})
        self.assertEqual(self.page.locator("textarea.fix-box").count(), 1)

    def test_special_spaces_survive_and_an_unchanged_box_changes_nothing(self):
        self.page.evaluate("""() => {
            document.querySelector('main h1').textContent = '\\n  甲乙\\u00a0丙丁\\u3000戊己  ';
        }""")
        before = self.page.evaluate("document.querySelector('main h1').firstChild.nodeValue")
        self.fix_on()
        self.open_box("main h1")
        self.assertEqual(self.page.input_value("textarea.fix-box"), "甲乙\u00a0丙丁\u3000戊己")
        self.page.press("textarea.fix-box", "Enter")
        self.assertEqual(self.page.evaluate("document.querySelector('main h1').firstChild.nodeValue"), before)
        self.assertFalse(self.page.evaluate("document.body.classList.contains('unsaved')"))
        self.retype("main h1", "甲乙\u00a0丙丁\u3000改過")
        self.assertEqual(self.page.evaluate("document.querySelector('main h1').firstChild.nodeValue"),
                         "\n  甲乙\u00a0丙丁\u3000改過  ")

    def test_a_passing_note_does_not_block_the_text_behind_it(self):
        self.page.evaluate("""() => {
            document.querySelector('main').insertAdjacentHTML('beforeend',
              '<p id="t-low" style="position:fixed;left:20px;bottom:18px;margin:0">被提示蓋住的字</p>');
        }""")
        self.fix_on()                                   # the "fix mode is on" note is showing now
        self.assertEqual(self.page.locator(".fix-note").count(), 1)
        self.page.mouse.click(40, self.page.evaluate("document.querySelector('#t-low').getBoundingClientRect().top") + 8)
        self.page.wait_for_selector("textarea.fix-box", timeout=5000)

    def test_shift_enter_keeps_the_box_open(self):
        self.fix_on()
        self.open_box("main h1")
        self.page.press("textarea.fix-box", "Shift+Enter")
        self.assertEqual(self.page.locator("textarea.fix-box").count(), 1)

    def test_unsaved_state_is_shown_asked_about_and_cleared_by_a_save(self):
        leaving = """() => { const ev = new Event('beforeunload', {cancelable: true});
                             window.dispatchEvent(ev); return ev.defaultPrevented; }"""
        self.assertFalse(self.page.evaluate(leaving))
        self.fix_on()
        self.assertFalse(self.page.evaluate(leaving), "fix mode alone is not a change")
        self.retype("main h1", "還沒存")
        self.assertTrue(self.page.evaluate(leaving))
        self.page.click("[data-fix-toggle]")              # leave fix mode with a change pending
        self.assertTrue(self.page.is_visible("[data-fix-keep]"), "the save button must stay while unsaved")
        self.assertTrue(self.page.evaluate("document.body.classList.contains('unsaved')"))
        self.keep()
        self.page.wait_for_function("!document.body.classList.contains('unsaved')")
        self.assertFalse(self.page.evaluate(leaving))
        self.assertFalse(self.page.is_visible("[data-fix-keep]"))
        self.assertIn("已存回原檔", self.page.inner_text(".fix-note"))
        self.page.wait_for_timeout(3600)                   # a save result stays until tapped
        self.assertEqual(self.page.locator(".fix-note").count(), 1)
        self.page.click(".fix-note")
        self.assertEqual(self.page.locator(".fix-note").count(), 0)

    def test_two_presses_send_one_write(self):
        puts = []
        self.page.on("request", lambda r: puts.append(r.url) if r.method == "PUT" else None)
        self.fix_on()
        self.retype("main h1", "連按兩下")
        self.page.evaluate("() => { const b = document.querySelector('[data-fix-keep]'); b.click(); b.click(); }")
        self.page.wait_for_function("!document.body.classList.contains('unsaved')")
        self.assertEqual(len(puts), 1)
        self.assertEqual(len(self.history()), 1)
        self.assertIn("已存回原檔", self.page.inner_text(".fix-note"))

    def test_a_200_without_the_server_receipt_is_not_a_save(self):
        original = self.saved()
        self.page.route("**/report.html", lambda route: route.fulfill(status=200, content_type="application/json", body='{"ok": true}')
                        if route.request.method == "PUT" else route.continue_())
        self.fix_on()
        self.retype("main h1", "假的成功")
        with self.page.expect_download():
            self.page.click("[data-fix-keep]")
        self.page.wait_for_selector(".fix-note")
        self.assertIn("寫不回原檔", self.page.inner_text(".fix-note"))
        self.assertEqual(self.saved(), original)
        self.assertTrue(self.page.evaluate("document.body.classList.contains('unsaved')"))

    def test_a_change_made_while_a_save_is_on_its_way_stays_unsaved(self):
        # hold the write back for a moment inside the page, so a second edit can land before the reply
        self.page.evaluate("""() => {
            const send = window.fetch.bind(window);
            window.fetch = (...args) => new Promise(resolve => setTimeout(() => resolve(send(...args)), 900));
        }""")
        self.fix_on()
        self.retype("main h1", "第一段")
        self.page.click("[data-fix-keep]")
        self.retype("main .lede", "存檔途中改的第二段")   # typed before the reply arrives
        self.page.wait_for_selector(".fix-note:has-text('已存回原檔')")
        self.assertIn("<h1>第一段</h1>", self.saved())
        self.assertNotIn("存檔途中改的第二段", self.saved())
        self.assertTrue(self.page.evaluate("document.body.classList.contains('unsaved')"))
        self.assertTrue(self.page.is_visible("[data-fix-keep]"))
        self.assertIn("再按一次", self.page.inner_text(".fix-note"))

    def test_keyboard_save_is_left_to_the_browser_when_nothing_is_being_fixed(self):
        prevented = self.page.evaluate("""() => {
            const ev = new KeyboardEvent('keydown', {key: 's', ctrlKey: true, bubbles: true, cancelable: true});
            window.dispatchEvent(ev); return ev.defaultPrevented; }""")
        self.assertFalse(prevented)

    def test_wider_than_a_phone_the_tools_do_not_sit_on_the_content(self):
        self.page.set_viewport_size({"width": 800, "height": 700})
        self.fix_on()
        gap = self.page.evaluate("""() => {
            const card = document.querySelector('main .cards').getBoundingClientRect();
            const tool = document.querySelector('[data-fix-keep]').getBoundingClientRect();
            return tool.left - card.right; }""")
        self.assertGreaterEqual(gap, 0)

    def test_saving_closes_an_open_box_first_and_so_does_leaving_fix_mode(self):
        self.fix_on()
        self.open_box("main h1")
        self.page.fill("textarea.fix-box", "框還開著就存")
        with self.page.expect_response(lambda r: r.request.method == "PUT"):
            self.page.keyboard.press("Control+s")
        self.assertIn("<h1>框還開著就存</h1>", self.saved())
        self.assertNotIn("<textarea", self.saved().split("<script>")[0])
        self.open_box("main h1")
        self.page.fill("textarea.fix-box", "離開模式也算完成")
        self.page.evaluate("document.querySelector('[data-fix-toggle]').onclick()")
        self.assertEqual(self.page.locator("textarea.fix-box").count(), 0)
        self.assertEqual(self.page.inner_text("main h1"), "離開模式也算完成")

    def test_text_replaced_by_the_page_while_the_box_is_open_is_reported(self):
        self.fix_on()
        self.open_box("main h1")
        self.page.fill("textarea.fix-box", "打到一半")
        self.page.evaluate("document.querySelector('main h1').textContent = '頁面自己換掉了'")
        self.page.press("textarea.fix-box", "Enter")
        self.assertEqual(self.page.inner_text("main h1"), "頁面自己換掉了")
        self.assertIn("沒有套用", self.page.inner_text(".fix-note"))

    def test_the_older_caret_lookup_also_works(self):
        if not self.page.evaluate("typeof document.caretRangeFromPoint === 'function'"):
            self.skipTest("this engine has no caretRangeFromPoint")
        self.page.evaluate("document.caretPositionFromPoint = undefined")
        self.fix_on()
        self.retype("main h1", "舊的查法")
        self.assertEqual(self.page.inner_text("main h1"), "舊的查法")

    def test_narrow_screen_keeps_the_tools_off_the_text(self):
        self.page.set_viewport_size({"width": 375, "height": 700})
        self.fix_on()
        boxes = self.page.evaluate("""() => ['[data-theme-toggle]', '[data-fix-toggle]', '[data-fix-keep]']
            .map(s => document.querySelector(s).getBoundingClientRect()).map(r => [r.top, r.bottom, r.left, r.right])""")
        for top, bottom, left, right in boxes:
            self.assertGreater(top, 700 - 70)
            self.assertLessEqual(right, 375)
        self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth"), 375)
        # scrolled to the end, the last line of content is above the tool row
        self.page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
        footer_bottom = self.page.evaluate("document.querySelector('footer').getBoundingClientRect().bottom")
        self.assertLess(footer_bottom, min(b[0] for b in boxes))

    def test_summary_text_is_edited_without_toggling_the_fold(self):
        self.fix_on()
        before = self.page.evaluate("document.querySelector('details').open")
        self.retype("details summary", "新的摺疊標題", position={"x": 60, "y": 12})
        self.assertEqual(self.page.evaluate("document.querySelector('details').open"), before)
        self.assertEqual(self.page.inner_text("details summary"), "新的摺疊標題")

    def test_keyboard_save(self):
        self.fix_on()
        self.retype("main h1", "鍵盤存檔")
        with self.page.expect_response(lambda r: r.request.method == "PUT") as waiting:
            self.page.keyboard.press("Control+s")
        self.assertEqual(waiting.value.status, 200)
        self.assertIn("<h1>鍵盤存檔</h1>", self.saved())

    def test_copy_button_label_is_not_saved(self):
        self.fix_on()
        self.retype("main h1", "複製鈕")
        self.page.evaluate("document.querySelector('[data-copy]').textContent = '已複製'")
        self.keep()
        self.assertNotIn("已複製</button>", self.saved())
        self.assertIn(">複製</button>", self.saved())

    def test_folder_address_writes_index_html(self):
        self.page.goto(f"{self.base}/sub/")
        self.fix_on()
        self.retype("main h1", "子資料夾首頁")
        reply = self.keep()
        self.assertEqual(reply.status, 200)
        self.assertIn("<h1>子資料夾首頁</h1>", self.saved("sub/index.html"))
        self.assertNotIn("子資料夾首頁", self.saved("report.html"))

    def test_when_the_server_refuses_the_user_gets_a_download_and_the_file_is_untouched(self):
        original = self.saved()
        self.page.route("**/report.html", lambda route: route.fulfill(status=403, body="{}")
                        if route.request.method == "PUT" else route.continue_())
        self.fix_on()
        self.retype("main h1", "下載這一份")
        with self.page.expect_download() as waiting:
            self.page.click("[data-fix-keep]")
        download = waiting.value
        self.assertEqual(download.suggested_filename, "report.html")
        got = Path(download.path()).read_text(encoding="utf-8")
        self.assertIn("<h1>下載這一份</h1>", got)
        self.assertEqual(self.saved(), original)
        self.page.wait_for_selector(".fix-note")
        self.assertIn("寫不回原檔", self.page.inner_text(".fix-note"))

    def test_opened_as_a_file_it_downloads(self):
        self.page.goto((self.root / "report.html").as_uri())
        original = self.saved()
        self.fix_on()
        self.retype("main h1", "直接開檔")
        with self.page.expect_download() as waiting:
            self.page.click("[data-fix-keep]")
        got = Path(waiting.value.path()).read_text(encoding="utf-8")
        self.assertIn("<h1>直接開檔</h1>", got)
        self.assertEqual(self.saved(), original)

    def test_box_text_is_never_smaller_than_16px(self):
        # a phone zooms the page in when a field with smaller text takes focus
        self.fix_on()
        before = self.page.evaluate("parseFloat(getComputedStyle(document.querySelector('.meta')).fontSize)")
        self.assertLess(before, 16, "pick a sample text that really is small")
        self.open_box(".meta", {"x": 10, "y": 8})
        size = self.page.evaluate("parseFloat(getComputedStyle(document.querySelector('textarea.fix-box')).fontSize)")
        self.assertGreaterEqual(size, 16)
        self.page.keyboard.press("Escape")
        self.open_box("main h1")
        big = self.page.evaluate("parseFloat(getComputedStyle(document.querySelector('textarea.fix-box')).fontSize)")
        self.assertGreater(big, 20, "larger text keeps its own size")

    def test_page_without_fix_buttons_still_works(self):
        text = re.sub(r'<button class="tool (?:fix|keep)"[^>]*>[^<]*</button>\n?', "", self.saved())
        self.assertNotIn("<button class=\"tool fix\"", text)
        (self.root / "plain.html").write_text(text, encoding="utf-8")
        self.page.goto(f"{self.base}/plain.html")
        self.assertEqual(self.page.locator("[data-fix-toggle], [data-fix-keep]").count(), 0)
        self.page.click("[data-theme-toggle]")
        self.assertIn(self.page.get_attribute("html", "data-theme"), ("dark", "light"))
        self.page.click("[data-copy]")
        self.page.wait_for_function("document.querySelector('[data-copy]').textContent !== '複製'")
        self.page.click("main h1", position={"x": 14, "y": 14})
        self.assertEqual(self.page.locator("textarea.fix-box").count(), 0)

    # ---- screenshot mode (a paste-in piece from references/visual-patterns.md) ----
    def shot_page(self, with_button=False):
        text = self.saved()
        if with_button:
            button = ('<button class="tool shot" type="button" data-shot-toggle '
                      'aria-label="截圖模式" style="top:146px">▣</button>\n')
            text = text.replace("\n<main>", "\n" + button + "<main>", 1)
        head, close, tail = text.rpartition("</body>")  # the shell's own script also spells </body> in a comment
        text = head + shot_snippet() + "\n" + close + tail
        (self.root / "shot.html").write_text(text, encoding="utf-8")

    def test_shot_mode_from_the_address_hides_the_tools_until_escape(self):
        self.shot_page()
        self.page.goto(f"{self.base}/shot.html?shot")
        for selector in ("[data-theme-toggle]", "[data-fix-toggle]", ".jump", "[data-copy]"):
            self.assertFalse(self.page.locator(selector).first.is_visible(), selector)
        self.assertTrue(self.page.locator("main h1").is_visible())
        self.page.keyboard.press("Escape")
        for selector in ("[data-theme-toggle]", "[data-fix-toggle]", ".jump"):
            self.assertTrue(self.page.locator(selector).first.is_visible(), selector)
        self.page.goto(f"{self.base}/shot.html")
        self.assertTrue(self.page.locator("[data-fix-toggle]").is_visible(), "no parameter, no shot mode")

    def test_saving_in_shot_mode_does_not_write_the_hidden_state_into_the_file(self):
        self.shot_page(with_button=True)
        self.page.goto(f"{self.base}/shot.html")
        self.fix_on()
        self.retype("main h1", "截圖前改的標題")
        self.page.click("[data-shot-toggle]")
        self.assertFalse(self.page.locator("[data-fix-keep]").is_visible())
        self.assertEqual(self.page.locator("style[data-shot]").count(), 1)
        with self.page.expect_response(lambda r: r.request.method == "PUT"):
            self.page.keyboard.press("Control+s")
        self.page.wait_for_function("!document.body.classList.contains('unsaved')")
        got = self.saved("shot.html")
        self.assertIn("<h1>截圖前改的標題</h1>", got)
        self.assertNotIn("<style data-shot", got)
        self.assertNotIn("display:none!important", got.split("<script>")[0])
        self.assertEqual(cr.check(self.root / "shot.html")[0], [])
        self.page.goto(f"{self.base}/shot.html")
        self.assertTrue(self.page.locator("[data-fix-toggle]").is_visible())
        self.assertTrue(self.page.locator(".jump").is_visible())

    def test_escape_in_shot_mode_first_cancels_an_open_fix_box(self):
        self.shot_page(with_button=True)
        self.page.goto(f"{self.base}/shot.html")
        self.fix_on()
        self.page.click("[data-shot-toggle]")
        self.open_box("main h1")
        self.page.keyboard.press("Escape")
        self.assertEqual(self.page.locator("textarea.fix-box").count(), 0)
        self.assertEqual(self.page.locator("style[data-shot]").count(), 1, "still in shot mode")
        self.page.keyboard.press("Escape")
        self.assertEqual(self.page.locator("style[data-shot]").count(), 0)


def shot_snippet():
    """The script under 〈截圖模式〉 in the reference, so the test runs what the page author pastes."""
    text = (SKILL / "references" / "visual-patterns.md").read_text(encoding="utf-8")
    part = text.split("### 截圖模式", 1)[1]
    return re.search(r"```html\n(<script>.*?</script>)\n```", part, re.S).group(1)


class ChromiumFixModeTest(FixModeMixin, unittest.TestCase):
    engine = "chromium"


class WebKitFixModeTest(FixModeMixin, unittest.TestCase):
    engine = "webkit"


class FirefoxFixModeTest(FixModeMixin, unittest.TestCase):
    engine = "firefox"


class PhoneSizeFixModeTest(FixModeMixin, unittest.TestCase):
    """WebKit at an iPhone's viewport, pixel ratio and touch setting. It is not iOS Safari:
    the zoom on focus and the on-screen keyboard only exist on a real phone."""
    engine = "webkit"
    device = "iPhone 13"


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_REPORT_PAGE_TESTS_TEST_FIX_MODE_BROWSER_PY_CF8805360E

# report-page/tests/test_serve_report.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/report-page/tests/test_serve_report.py")"
cat > "{{SYNC_ROOT}}/skills/report-page/tests/test_serve_report.py" <<'AGENT_LAZYPACK_REPORT_PAGE_TESTS_TEST_SERVE_REPORT_PY_3DE80E018B'
"""serve_report.py 的測試（讀檔與寫回）。執行：cd skills/report-page && python3 -m unittest discover -s tests"""
from __future__ import annotations

import contextlib
import http.client
import io
import json
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
import types
import unittest
from pathlib import Path
from unittest import mock
from urllib.parse import quote

SKILL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL / "scripts"))
import serve_report as sr  # noqa: E402

PAGE = "<!doctype html>\n<html><body><p>new</p></body></html>\n"


class LiveServer:
    """A serve_report server on a free port, for tests in this folder."""

    def __init__(self, root: Path, named_port: int | None = None):
        """named_port: the port the handler is told it listens on, when that is not the real
        one (port 80 cannot be bound without privileges, so its rules are tested this way)."""
        self.root = root
        self.httpd = sr.LocalServer(("127.0.0.1", 0), None)
        self.port = self.httpd.server_address[1]
        self.httpd.RequestHandlerClass = sr.build_handler(root, named_port or self.port)
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.thread.join(timeout=5)

    def call(self, method, path, body=None, headers=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                conn.request(method, quote(path), body=body, headers=headers or {})
                res = conn.getresponse()
                return res.status, res.read(), res.getheader("Content-Type") or ""
        finally:
            conn.close()


class StartupTest(unittest.TestCase):
    """The standard HTTP server looks up the name of its own address while starting. When the
    system answers slowly (35 seconds was seen), the port is taken but no page opens."""

    def test_binding_never_looks_up_a_name(self):
        with mock.patch("socket.getfqdn", side_effect=AssertionError("looked up a name")):
            httpd = sr.LocalServer(("127.0.0.1", 0), None)
        self.addCleanup(httpd.server_close)
        self.assertEqual((httpd.server_name, httpd.server_port), httpd.server_address[:2])

    def test_a_port_that_does_not_exist_gets_one_line_and_code_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            for port in ("65536", "99999", "-1"):
                run = subprocess.run([sys.executable, str(SKILL / "scripts" / "serve_report.py"), tmp, f"--port={port}"],
                                     capture_output=True, text=True, timeout=20)
                self.assertEqual((run.returncode, run.stdout), (2, ""), run.stderr)
                self.assertEqual(len(run.stderr.splitlines()), 1, run.stderr)
                self.assertIn("65535", run.stderr)

    def test_the_command_answers_while_name_lookups_hang(self):
        with tempfile.TemporaryDirectory() as tmp:
            pages, patch = Path(tmp) / "pages", Path(tmp) / "patch"
            pages.mkdir()
            patch.mkdir()
            (pages / "report.html").write_text(PAGE, encoding="utf-8")
            (patch / "sitecustomize.py").write_text(
                "import pathlib, socket, time\n"
                "socket.getfqdn = lambda name='': time.sleep(60) or name\n"
                "pathlib.Path(__file__).with_name('loaded').touch()\n", encoding="utf-8")
            run = subprocess.Popen([sys.executable, str(SKILL / "scripts" / "serve_report.py"), str(pages),
                                    "--port", "0"], env={**os.environ, "PYTHONPATH": str(patch)},
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            lines = []
            reader = threading.Thread(target=lambda: lines.extend(iter(run.stdout.readline, "")), daemon=True)
            try:
                reader.start()
                limit = time.monotonic() + 8
                while time.monotonic() < limit and not any("Ctrl+C" in line for line in list(lines)):
                    time.sleep(0.05)
                shown = [line.strip() for line in list(lines) if "http://" in line]
                self.assertTrue((patch / "loaded").exists(), "the slow lookup was not in place")
                self.assertEqual(len(shown), 1, lines)
                port = int(shown[0].split(":")[2].split("/")[0])
                conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
                conn.request("GET", "/report.html")
                self.assertEqual(conn.getresponse().status, 200)
                conn.close()
            finally:
                run.kill()
                run.wait()
                reader.join(timeout=5)
                run.stdout.close()


class ServeReportTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        (self.root / "report.html").write_text("<!doctype html><p>old</p>", encoding="utf-8")
        (self.root / "notes.txt").write_text("keep", encoding="utf-8")
        (self.root / ".env").write_text("SECRET", encoding="utf-8")
        (self.root / "sub").mkdir()
        (self.root / "sub" / "report.html").write_text("<!doctype html><p>sub old</p>", encoding="utf-8")
        (self.root / "中文 報告.html").write_text("<!doctype html><p>舊</p>", encoding="utf-8")
        self.outside = self.root.parent / (self.root.name + "-outside.html")
        self.outside.write_text("<!doctype html><p>outside</p>", encoding="utf-8")
        self.srv = LiveServer(self.root)
        self.good = {"Content-Type": "text/html; charset=utf-8", sr.MARK: "1"}

    def tearDown(self):
        self.srv.close()
        self.outside.unlink()
        self.tmp.cleanup()

    def put(self, path, body=PAGE, headers=None):
        raw = body if isinstance(body, bytes) else body.encode("utf-8")
        status, data, _ = self.srv.call("PUT", path, raw, self.good if headers is None else headers)
        return status, json.loads(data.decode("utf-8"))

    def text(self, rel):
        return (self.root / rel).read_text(encoding="utf-8")

    def history(self):
        folder = self.root / sr.HISTORY
        return sorted(p.name for p in folder.iterdir()) if folder.is_dir() else []

    # ---- reading ----
    def test_get_serves_pages_and_assets(self):
        status, data, ctype = self.srv.call("GET", "/report.html")
        self.assertEqual((status, data.decode()), (200, "<!doctype html><p>old</p>"))
        self.assertIn("text/html", ctype)
        self.assertEqual(self.srv.call("GET", "/notes.txt")[0], 200)
        self.assertEqual(self.srv.call("GET", "/中文 報告.html")[0], 200)
        self.assertEqual(self.srv.call("GET", "/missing.html")[0], 404)

    def ranged(self, span, path="/notes.txt"):
        conn = http.client.HTTPConnection("127.0.0.1", self.srv.port, timeout=5)
        try:
            conn.request("GET", path, headers={"Range": span})
            res = conn.getresponse()
            return res.status, res.read(), res.getheader("Content-Range"), res.getheader("Accept-Ranges")
        finally:
            conn.close()

    def test_get_sends_only_the_span_asked_for(self):
        (self.root / "notes.txt").write_text("0123456789", encoding="utf-8")
        self.assertEqual(self.ranged("bytes=2-5"), (206, b"2345", "bytes 2-5/10", "bytes"))
        self.assertEqual(self.ranged("bytes=7-"), (206, b"789", "bytes 7-9/10", "bytes"))
        self.assertEqual(self.ranged("bytes=-3"), (206, b"789", "bytes 7-9/10", "bytes"))
        self.assertEqual(self.ranged("bytes=8-99"), (206, b"89", "bytes 8-9/10", "bytes"))
        self.assertEqual(self.ranged("bytes=-99")[:3], (206, b"0123456789", "bytes 0-9/10"))

    def test_get_span_outside_the_file_is_refused(self):
        (self.root / "notes.txt").write_text("0123456789", encoding="utf-8")
        for span in ("bytes=10-", "bytes=10-12", "bytes=50-60", "bytes=-0"):
            status, _, where, _ = self.ranged(span)
            self.assertEqual((status, where), (416, "bytes */10"), span)

    def test_get_span_forms_it_does_not_handle_get_the_whole_file(self):
        (self.root / "notes.txt").write_text("0123456789", encoding="utf-8")
        for span in ("bytes=0-1,4-5", "items=0-1", "bytes=-", "bytes=a-b", "", "bytes=5-2",
                     "bytes=" + "9" * 5000 + "-", "bytes=0-" + "9" * 5000, "bytes=-" + "9" * 5000):
            status, data, where, accepts = self.ranged(span)
            self.assertEqual((status, data, where, accepts), (200, b"0123456789", None, "bytes"), span[:30])

    def test_get_span_of_an_empty_file_is_the_empty_file(self):
        (self.root / "notes.txt").write_text("", encoding="utf-8")
        self.assertEqual(self.ranged("bytes=0-5")[:3], (200, b"", None))

    def test_get_span_still_cannot_reach_hidden_files(self):
        self.assertEqual(self.ranged("bytes=0-2", "/.env")[0], 403)

    def test_names_that_mean_this_server(self):
        hosts, origins = sr.local_names(8642)
        self.assertEqual(hosts, {"127.0.0.1:8642", "localhost:8642"})
        self.assertEqual(origins, {"http://127.0.0.1:8642", "http://localhost:8642"})
        hosts, origins = sr.local_names(80)
        self.assertEqual(hosts, {"127.0.0.1:80", "localhost:80", "127.0.0.1", "localhost"})
        self.assertIn("http://localhost", origins)
        self.assertNotIn("127.0.0.1", sr.local_names(8080)[0])

    # ---- validators, If-Range and sending in pieces ----
    def fetch(self, path="/notes.txt", method="GET", **headers):
        conn = http.client.HTTPConnection("127.0.0.1", self.srv.port, timeout=5)
        try:
            conn.request(method, path, headers=headers)
            res = conn.getresponse()
            return res.status, res.read(), res
        finally:
            conn.close()

    def test_file_replies_carry_one_validator_that_follows_the_file(self):
        (self.root / "notes.txt").write_text("0123456789", encoding="utf-8")
        status, _, res = self.fetch()
        tag = res.getheader("ETag")
        self.assertEqual(status, 200)
        self.assertRegex(tag, r'^"[0-9a-f]+-[0-9a-f]+"$')
        self.assertIsNone(res.getheader("Last-Modified"))  # one validator only
        self.assertEqual(self.fetch()[2].getheader("ETag"), tag)  # same file, same tag
        self.assertEqual(self.fetch(Range="bytes=2-5")[2].getheader("ETag"), tag)
        self.assertEqual(self.fetch(Range="bytes=50-")[2].getheader("ETag"), tag)  # the 416 names it too
        self.assertEqual(self.fetch(method="HEAD")[2].getheader("ETag"), tag)
        self.assertIsNone(self.fetch("/")[2].getheader("ETag"))  # a listing is not a file
        facts = (self.root / "notes.txt").stat()
        os.utime(self.root / "notes.txt", ns=(facts.st_atime_ns, facts.st_mtime_ns + 1_000_000_000))
        self.assertNotEqual(self.fetch()[2].getheader("ETag"), tag)
        (self.root / "notes.txt").write_text("0123456789+", encoding="utf-8")
        os.utime(self.root / "notes.txt", ns=(facts.st_atime_ns, facts.st_mtime_ns))
        self.assertNotEqual(self.fetch()[2].getheader("ETag"), tag)  # same time, other size

    def test_a_write_back_changes_the_validator(self):
        before = self.fetch("/report.html")[2].getheader("ETag")
        self.assertEqual(self.put("/report.html")[0], 200)
        self.assertNotEqual(self.fetch("/report.html")[2].getheader("ETag"), before)

    def test_if_range_with_the_current_tag_gets_the_span(self):
        (self.root / "notes.txt").write_text("0123456789", encoding="utf-8")
        tag = self.fetch()[2].getheader("ETag")
        for sent in (tag, f"  {tag} "):
            status, data, res = self.fetch(Range="bytes=2-5", **{"If-Range": sent})
            self.assertEqual((status, data, res.getheader("Content-Range")), (206, b"2345", "bytes 2-5/10"), sent)
        status, _, res = self.fetch(Range="bytes=50-", **{"If-Range": tag})
        self.assertEqual((status, res.getheader("Content-Range")), (416, "bytes */10"))

    def test_if_range_that_does_not_match_gets_the_whole_file(self):
        (self.root / "notes.txt").write_text("0123456789", encoding="utf-8")
        tag = self.fetch()[2].getheader("ETag")
        stale = ('"0-0"', "W/" + tag, tag.strip('"'), tag + ", " + tag, "", "*",
                 "Sat, 12 Dec 2026 00:00:00 GMT", "Thu, 01 Jan 2099 00:00:00 GMT")
        for sent in stale:
            for span in ("bytes=2-5", "bytes=50-", "bytes=-0"):  # not even a 416: the file changed
                status, data, res = self.fetch(Range=span, **{"If-Range": sent})
                self.assertEqual((status, data, res.getheader("Content-Range")),
                                 (200, b"0123456789", None), (sent, span))
                self.assertEqual(res.getheader("ETag"), tag)

    def test_if_range_without_a_range_changes_nothing(self):
        (self.root / "notes.txt").write_text("0123456789", encoding="utf-8")
        tag = self.fetch()[2].getheader("ETag")
        for sent in (tag, '"0-0"'):
            self.assertEqual(self.fetch(**{"If-Range": sent})[:2], (200, b"0123456789"))

    def test_if_range_after_the_file_changed_gets_the_new_file(self):
        (self.root / "notes.txt").write_text("0123456789", encoding="utf-8")
        tag = self.fetch()[2].getheader("ETag")
        (self.root / "notes.txt").write_text("abcdefghijkl", encoding="utf-8")
        status, data, res = self.fetch(Range="bytes=2-5", **{"If-Range": tag})
        self.assertEqual((status, data), (200, b"abcdefghijkl"))
        self.assertNotEqual(res.getheader("ETag"), tag)

    def test_if_range_still_cannot_reach_hidden_files(self):
        self.assertEqual(self.fetch("/.env", Range="bytes=0-2", **{"If-Range": '"0-0"'})[0], 403)

    def test_tag_and_if_range_helpers(self):
        facts = types.SimpleNamespace(st_size=255, st_mtime_ns=4096)
        self.assertEqual(sr.file_tag(facts), '"ff-1000"')
        self.assertTrue(sr.still_the_same(None, '"ff-1000"'))
        self.assertTrue(sr.still_the_same('"ff-1000"', '"ff-1000"'))
        for other in ('W/"ff-1000"', '"FF-1000"', "ff-1000", "", "Sat, 12 Dec 2026 00:00:00 GMT"):
            self.assertFalse(sr.still_the_same(other, '"ff-1000"'), other)

    def test_a_large_file_is_sent_in_pieces_and_never_read_whole(self):
        size = sr.PIECE * 3 + 17
        blob = bytes(i % 251 for i in range(size))
        (self.root / "clip.bin").write_bytes(blob)
        reads = []

        class Watched(io.FileIO):
            def read(self, count=-1):
                reads.append(count)
                return super().read(count)

        def no_whole_read(path):
            raise AssertionError(f"read_bytes({path.name}) loads the whole file")

        opened = lambda path, mode="r", *a, **k: Watched(str(path), "rb")  # noqa: E731
        with mock.patch.object(Path, "read_bytes", no_whole_read), mock.patch.object(Path, "open", opened):
            status, data, res = self.fetch("/clip.bin")
            self.assertEqual((status, data == blob, res.getheader("Content-Length")), (200, True, str(size)))
            whole = list(reads)
            del reads[:]
            first, last = sr.PIECE - 5, sr.PIECE * 2 + 9  # crosses two piece borders
            status, data, res = self.fetch("/clip.bin", Range=f"bytes={first}-{last}")
            self.assertEqual((status, data == blob[first:last + 1]), (206, True))
            self.assertEqual(res.getheader("Content-Range"), f"bytes {first}-{last}/{size}")
            part = list(reads)
            del reads[:]
            status, data, res = self.fetch("/clip.bin", method="HEAD")
            self.assertEqual((status, data, res.getheader("Content-Length")), (200, b"", str(size)))
            self.assertEqual(reads, [])  # HEAD reads nothing
        self.assertEqual(whole, [sr.PIECE, sr.PIECE, sr.PIECE, 17])
        self.assertEqual(sum(part), last - first + 1)  # only the span is read from disk
        self.assertTrue(all(0 < n <= sr.PIECE for n in part), part)

    def test_small_pieces_still_add_up_to_the_same_bytes(self):
        (self.root / "notes.txt").write_text("0123456789", encoding="utf-8")
        with mock.patch.object(sr, "PIECE", 3):
            self.assertEqual(self.fetch()[:2], (200, b"0123456789"))
            self.assertEqual(self.fetch(Range="bytes=1-8")[:2], (206, b"12345678"))
            self.assertEqual(self.fetch(Range="bytes=-1")[:2], (206, b"9"))

    def test_a_file_shorter_than_promised_ends_the_connection(self):
        (self.root / "notes.txt").write_text("0123456789", encoding="utf-8")
        longer = types.SimpleNamespace(st_size=25, st_mtime_ns=1)  # as if the file shrank after the headers
        request = f"GET /notes.txt HTTP/1.1\r\nHost: 127.0.0.1:{self.srv.port}\r\n\r\n".encode()
        with mock.patch.object(sr.os, "fstat", return_value=longer):
            with socket.create_connection(("127.0.0.1", self.srv.port), timeout=5) as sock:
                sock.sendall(request + request)  # the second one must not be answered on this connection
                sock.settimeout(5)
                reply = b""
                while True:
                    got = sock.recv(65536)
                    if not got:
                        break
                    reply += got
        self.assertEqual(reply.count(b"HTTP/1.1 "), 1)
        self.assertIn(b"Content-Length: 25\r\n", reply)
        self.assertTrue(reply.endswith(b"\r\n\r\n0123456789"), reply[-30:])

    def test_a_client_that_leaves_midway_does_not_break_the_server(self):
        (self.root / "clip.bin").write_bytes(b"x" * (sr.PIECE * 40))
        for _ in range(3):
            with socket.create_connection(("127.0.0.1", self.srv.port), timeout=5) as sock:
                sock.sendall(f"GET /clip.bin HTTP/1.1\r\nHost: 127.0.0.1:{self.srv.port}\r\n\r\n".encode())
                sock.recv(1024)
        self.assertEqual(self.fetch()[:2], (200, b"keep"))

    # ---- port 80, where browsers leave the port out of Host and Origin ----
    def test_a_server_told_it_is_on_port_80_answers_to_the_bare_names(self):
        self.srv.close()
        self.srv = LiveServer(self.root, named_port=80)
        real = self.srv.port
        for host in ("127.0.0.1", "localhost", "LOCALHOST", "127.0.0.1:80", "localhost:80"):
            self.assertEqual(self.srv.call("GET", "/report.html", headers={"Host": host})[0], 200, host)
        refused = ("evil.example", "evil.example:80", "localhost.evil.example", "127.0.0.1.evil.example",
                   "localhost:81", f"127.0.0.1:{real}", f"localhost:{real}", "127.0.0.2", "[::1]", "0.0.0.0",
                   "localhost:", "localhost.", "localhost, evil.example", "")
        for host in refused:
            self.assertEqual(self.srv.call("GET", "/report.html", headers={"Host": host})[0], 403, repr(host))
            self.assertEqual(self.put("/report.html", headers=dict(self.good, Host=host))[0], 403, repr(host))
        self.assertEqual(self.text("report.html"), "<!doctype html><p>old</p>")
        bare = dict(self.good, Host="localhost")
        for origin in ("http://evil.example", "https://localhost", "http://localhost:81", f"http://localhost:{real}",
                       "http://localhost.evil.example", "http://localhost/", "null"):
            self.assertEqual(self.put("/report.html", headers=dict(bare, Origin=origin))[0], 403, origin)
        self.assertEqual(self.text("report.html"), "<!doctype html><p>old</p>")
        self.assertEqual(self.put("/report.html", headers=dict(bare, Origin="http://localhost"))[0], 200)
        self.assertEqual(self.put("/report.html", headers=dict(self.good, Host="127.0.0.1:80",
                                                               Origin="http://127.0.0.1"))[0], 200)
        self.assertEqual(self.text("report.html"), PAGE)

    def test_a_server_on_any_other_port_refuses_the_bare_names(self):
        self.srv.close()
        self.srv = LiveServer(self.root, named_port=8080)
        for host in ("127.0.0.1", "localhost", "localhost:80", f"127.0.0.1:{self.srv.port}"):
            self.assertEqual(self.srv.call("GET", "/report.html", headers={"Host": host})[0], 403, host)
        self.assertEqual(self.srv.call("GET", "/report.html", headers={"Host": "localhost:8080"})[0], 200)

    def test_get_folder_lists_html_files(self):
        status, data, _ = self.srv.call("GET", "/")
        self.assertEqual(status, 200)
        page = data.decode("utf-8")
        self.assertIn("report.html", page)
        self.assertIn(quote("/中文 報告.html"), page)
        self.assertNotIn("notes.txt", page)

    def test_get_refuses_dot_files_history_and_outside(self):
        self.put("/report.html")
        self.assertEqual(self.srv.call("GET", "/.env")[0], 403)
        self.assertEqual(self.srv.call("GET", f"/{sr.HISTORY}/{self.history()[0]}")[0], 403)
        self.assertEqual(self.srv.call("GET", f"/../{self.outside.name}")[0], 403)

    def test_get_refuses_another_host_name(self):
        self.assertEqual(self.srv.call("GET", "/report.html", headers={"Host": "evil.example"})[0], 403)

    # ---- writing ----
    def test_put_replaces_the_file_and_keeps_the_old_version(self):
        status, note = self.put("/report.html")
        self.assertEqual(status, 200)
        self.assertEqual(self.text("report.html"), PAGE)
        self.assertEqual(note["saved"], "report.html")
        kept = self.history()
        self.assertEqual(len(kept), 1)
        self.assertEqual(self.text(f"{sr.HISTORY}/{kept[0]}"), "<!doctype html><p>old</p>")
        self.assertEqual(note["previous"], f"{sr.HISTORY}/{kept[0]}")
        self.assertEqual([p.name for p in self.root.iterdir() if p.name.endswith(".writing")], [])

    def test_two_quick_writes_keep_two_versions(self):
        self.put("/report.html", PAGE)
        self.put("/report.html", PAGE.replace("new", "newer"))
        kept = self.history()
        self.assertEqual(len(kept), 2)
        self.assertEqual({self.text(f"{sr.HISTORY}/{k}") for k in kept}, {"<!doctype html><p>old</p>", PAGE})

    def test_same_name_in_a_subfolder_gets_its_own_history_name(self):
        self.put("/report.html")
        self.put("/sub/report.html")
        kept = self.history()
        self.assertEqual(len(kept), 2)
        self.assertTrue(any(k.startswith("sub__report.") for k in kept), kept)
        self.assertEqual(self.text("sub/report.html"), PAGE)

    def test_put_works_for_names_with_spaces_and_cjk(self):
        self.assertEqual(self.put("/中文 報告.html")[0], 200)
        self.assertEqual(self.text("中文 報告.html"), PAGE)

    def test_put_needs_the_marker_and_html_type(self):
        self.assertEqual(self.put("/report.html", headers={"Content-Type": "text/html"})[0], 415)
        self.assertEqual(self.put("/report.html", headers={"Content-Type": "text/plain", sr.MARK: "1"})[0], 415)
        self.assertEqual(self.put("/report.html", headers={"Content-Type": "application/json", sr.MARK: "1"})[0], 415)
        self.assertEqual(self.text("report.html"), "<!doctype html><p>old</p>")
        self.assertEqual(self.history(), [])

    def test_put_refuses_a_foreign_origin_or_host(self):
        self.assertEqual(self.put("/report.html", headers=dict(self.good, Origin="http://evil.example"))[0], 403)
        self.assertEqual(self.put("/report.html", headers=dict(self.good, Origin="null"))[0], 403)
        self.assertEqual(self.put("/report.html", headers=dict(self.good, Host="evil.example"))[0], 403)
        self.assertEqual(self.text("report.html"), "<!doctype html><p>old</p>")
        own = dict(self.good, Origin=f"http://127.0.0.1:{self.srv.port}")
        self.assertEqual(self.put("/report.html", headers=own)[0], 200)

    def test_put_only_replaces_existing_html_inside_the_folder(self):
        self.assertEqual(self.put("/notes.txt")[0], 403)
        self.assertEqual(self.put("/new.html")[0], 404)
        self.assertEqual(self.put("/")[0], 403)
        self.assertEqual(self.put(f"/../{self.outside.name}")[0], 403)
        self.assertEqual(self.put("/.hidden.html")[0], 403)
        self.assertEqual(self.text("notes.txt"), "keep")
        self.assertFalse((self.root / "new.html").exists())
        self.assertEqual(self.outside.read_text(encoding="utf-8"), "<!doctype html><p>outside</p>")

    def test_put_cannot_touch_history_in_any_letter_case(self):
        self.put("/report.html")
        name = self.history()[0]
        for folder in (sr.HISTORY, sr.HISTORY.upper(), sr.HISTORY.title()):
            self.assertEqual(self.put(f"/{folder}/{name}", "<!doctype html>HACK")[0], 403, folder)
        self.assertEqual(self.text(f"{sr.HISTORY}/{name}"), "<!doctype html><p>old</p>")

    def test_put_refuses_a_symlink_that_points_outside(self):
        link = self.root / "link.html"
        try:
            link.symlink_to(self.outside)
        except OSError:
            self.skipTest("symlinks unavailable")
        self.assertEqual(self.put("/link.html")[0], 403)
        self.assertEqual(self.outside.read_text(encoding="utf-8"), "<!doctype html><p>outside</p>")

    def test_put_checks_the_body(self):
        self.assertEqual(self.put("/report.html", "<p>no doctype</p>")[0], 422)
        self.assertEqual(self.put("/report.html", "123")[0], 422)
        self.assertEqual(self.put("/report.html", b"\xff\xfe\x00bad")[0], 400)
        self.assertEqual(self.put("/report.html", "")[0], 400)
        self.assertEqual(self.put("/report.html", "﻿  <!DOCTYPE HTML><p>bom</p>")[0], 200)

    def test_put_checks_the_declared_length(self):
        too_big = dict(self.good, **{"Content-Length": str(sr.LIMIT + 1)})
        self.assertEqual(self.put("/report.html", "x", headers=too_big)[0], 413)
        not_a_number = dict(self.good, **{"Content-Length": "abc"})
        self.assertEqual(self.put("/report.html", "x", headers=not_a_number)[0], 411)
        self.assertEqual(self.text("report.html"), "<!doctype html><p>old</p>")

    def test_links_inside_the_folder_cannot_reach_dot_files_or_history(self):
        self.put("/report.html")
        name = self.history()[0]
        try:
            (self.root / "old").symlink_to(self.root / sr.HISTORY, target_is_directory=True)
            (self.root / "env.html").symlink_to(self.root / ".env")
        except OSError:
            self.skipTest("symlinks unavailable")
        self.assertEqual(self.srv.call("GET", f"/old/{name}")[0], 403)
        self.assertEqual(self.put(f"/old/{name}", "<!doctype html>HACK")[0], 403)
        self.assertEqual(self.srv.call("GET", "/env.html")[0], 403)
        self.assertEqual(self.text(f"{sr.HISTORY}/{name}"), "<!doctype html><p>old</p>")

    def test_origin_and_host_must_match_exactly(self):
        port = self.srv.port
        for origin in (f"http://127.0.0.1:{port}.evil.example", f"http://127.0.0.1:{port + 1}",
                       f"https://127.0.0.1:{port}", f"http://127.0.0.1:{port}/"):
            self.assertEqual(self.put("/report.html", headers=dict(self.good, Origin=origin))[0], 403, origin)
        for host in (f"127.0.0.1:{port + 1}", "127.0.0.1", f"127.0.0.1:{port}.evil.example"):
            self.assertEqual(self.put("/report.html", headers=dict(self.good, Host=host))[0], 403, host)
            self.assertEqual(self.srv.call("GET", "/report.html", headers={"Host": host})[0], 403, host)
        self.assertEqual(self.put("/report.html", headers=dict(self.good, Host=f"localhost:{port}"))[0], 200)

    def test_line_endings_and_characters_are_written_exactly(self):
        body = "<!doctype html>\r\n<p>甲\u00a0乙\u3000丙</p>\r\n"
        self.assertEqual(self.put("/report.html", body)[0], 200)
        self.assertEqual((self.root / "report.html").read_bytes(), body.encode("utf-8"))

    def test_many_writes_at_once_all_succeed_and_every_version_is_kept(self):
        import threading
        bodies = [PAGE.replace("new", f"v{i}") for i in range(12)]
        results = []

        def send(body):
            try:
                results.append(self.put("/report.html", body)[0])
            except Exception as err:  # a dropped connection is a failure here
                results.append(repr(err))

        threads = [threading.Thread(target=send, args=(b,)) for b in bodies]
        for th in threads:
            th.start()
        for th in threads:
            th.join(timeout=20)
        self.assertEqual(results, [200] * 12)
        kept = [self.text(f"{sr.HISTORY}/{k}") for k in self.history()]
        self.assertEqual(len(kept), 12)
        final = self.text("report.html")
        self.assertIn(final, bodies)
        # the 12 kept versions are the original plus every body except the one now on disk
        self.assertEqual(sorted(kept), sorted(["<!doctype html><p>old</p>"] + [b for b in bodies if b != final]))
        self.assertEqual([p.name for p in self.root.iterdir() if p.name.endswith(".writing")], [])

    def test_a_page_opened_before_the_record_cannot_write_over_it(self):
        record = '<meta name="report-outline" content="p=1">'
        recorded = f"<!doctype html><html><head>{record}</head><body><p>old</p></body></html>"
        (self.root / "report.html").write_text(recorded, encoding="utf-8")
        for body in (PAGE, PAGE.replace("<html>", '<html><head><meta name="report-outline" content="p=2"></head>'),
                     PAGE.replace("<html>", f'<html><head><!-- {record} --></head>')):
            status, note = self.put("/report.html", body)
            self.assertEqual(status, 409, body)
            self.assertIn("reload", note["error"])
        self.assertEqual(self.text("report.html"), recorded)
        self.assertEqual(self.history(), [])
        same = PAGE.replace("<html>", f"<html><head>{record}</head>")
        self.assertEqual(self.put("/report.html", same)[0], 200)  # a tab that has the record saves as usual
        # written by hand with single quotes, given back by the browser with double: the same record
        (self.root / "report.html").write_text(recorded.replace(record, "<meta name='report-outline' content='p=1'>"),
                                               encoding="utf-8")
        self.assertEqual(self.put("/report.html", same)[0], 200)
        self.assertEqual(self.put("/sub/report.html")[0], 200)  # a page never recorded is not held back

    def test_a_link_is_written_through_and_read_only_or_hard_linked_files_are_refused(self):
        (self.root / "link.html").symlink_to(self.root / "report.html")
        self.assertEqual(self.put("/link.html")[0], 200)
        self.assertTrue((self.root / "link.html").is_symlink())
        self.assertEqual(self.text("report.html"), PAGE)
        kept = self.history()
        os.chmod(self.root / "report.html", 0o444)
        try:
            status, note = self.put("/report.html", PAGE.replace("new", "newer"))
        finally:
            os.chmod(self.root / "report.html", 0o644)
        self.assertEqual(status, 500)
        self.assertIn("read-only", note["error"])
        os.link(self.root / "report.html", self.root / "twin.html")
        status, note = self.put("/report.html", PAGE.replace("new", "newer"))
        self.assertEqual(status, 500)
        self.assertIn("hard links", note["error"])
        self.assertEqual(self.text("report.html"), PAGE)
        self.assertEqual(self.history(), kept)  # a refused write keeps no copy either

    def test_a_failed_write_leaves_the_file_and_no_draft(self):
        original = sr.os.replace

        def broken(src, dst):
            raise OSError(28, "No space left on device")

        sr.os.replace = broken
        try:
            status, note = self.put("/report.html")
        finally:
            sr.os.replace = original
        self.assertEqual(status, 500)
        self.assertIn("cannot write", note["error"])
        self.assertEqual(self.text("report.html"), "<!doctype html><p>old</p>")
        self.assertEqual([p.name for p in self.root.iterdir() if p.name.endswith(".writing")], [])

    def test_length_must_be_plain_digits(self):
        for odd in ("\u00b2", "\u0665", "+5", "5.0"):
            headers = dict(self.good, **{"Content-Length": odd})
            conn = http.client.HTTPConnection("127.0.0.1", self.srv.port, timeout=5)
            try:
                conn.putrequest("PUT", "/report.html")
                for k, v in headers.items():
                    conn.putheader(k, v.encode("utf-8") if isinstance(v, str) else v)
                conn.endheaders()
                self.assertEqual(conn.getresponse().status, 411, repr(odd))
            finally:
                conn.close()
        self.assertEqual(self.text("report.html"), "<!doctype html><p>old</p>")

    def test_replies_carry_the_fixed_headers(self):
        conn = http.client.HTTPConnection("127.0.0.1", self.srv.port, timeout=5)
        try:
            conn.request("GET", "/report.html")
            res = conn.getresponse()
            res.read()
            self.assertEqual(res.getheader("Cache-Control"), "no-store")
            self.assertEqual(res.getheader("X-Content-Type-Options"), "nosniff")
            self.assertEqual(res.getheader("Cross-Origin-Resource-Policy"), "same-origin")
        finally:
            conn.close()

    def test_folder_without_slash_redirects_and_file_with_slash_is_missing(self):
        conn = http.client.HTTPConnection("127.0.0.1", self.srv.port, timeout=5)
        try:
            conn.request("GET", "/sub")
            res = conn.getresponse()
            res.read()
            self.assertEqual((res.status, res.getheader("Location")), (301, "/sub/"))
        finally:
            conn.close()
        self.assertEqual(self.srv.call("GET", "/report.html/")[0], 404)

    def test_listing_escapes_file_names(self):
        (self.root / "a&b <i>.html").write_text("<!doctype html>", encoding="utf-8")
        page = self.srv.call("GET", "/")[1].decode("utf-8")
        self.assertIn("a&amp;b &lt;i&gt;.html", page)
        self.assertNotIn("<i>.html", page)

    def test_a_refused_write_closes_the_connection_so_its_body_is_never_run(self):
        hidden = (f"PUT /report.html HTTP/1.1\r\nHost: 127.0.0.1:{self.srv.port}\r\n"
                  f"Content-Type: text/html\r\n{sr.MARK}: 1\r\nContent-Length: {len(PAGE.encode())}\r\n\r\n{PAGE}")
        import socket
        for first in ("PUT /notes.txt HTTP/1.1", "GET /report.html HTTP/1.1"):
            with socket.create_connection(("127.0.0.1", self.srv.port), timeout=5) as sock:
                head = (f"{first}\r\nHost: 127.0.0.1:{self.srv.port}\r\nContent-Type: text/html\r\n"
                        f"{sr.MARK}: 1\r\nContent-Length: {len(hidden.encode())}\r\n\r\n")
                sock.sendall((head + hidden).encode("utf-8"))
                sock.settimeout(3)
                chunks = b""
                try:
                    while True:
                        got = sock.recv(65536)
                        if not got:
                            break
                        chunks += got
                except OSError:
                    pass
            self.assertEqual(chunks.count(b"HTTP/1.1 "), 1, first)
            self.assertEqual(self.text("report.html"), "<!doctype html><p>old</p>", first)

    def test_a_body_shorter_than_declared_is_not_written(self):
        import socket
        with socket.create_connection(("127.0.0.1", self.srv.port), timeout=5) as sock:
            head = (f"PUT /report.html HTTP/1.1\r\nHost: 127.0.0.1:{self.srv.port}\r\nContent-Type: text/html\r\n"
                    f"{sr.MARK}: 1\r\nContent-Length: 5000\r\n\r\n<!doctype html><p>cut")
            sock.sendall(head.encode("utf-8"))
            sock.shutdown(socket.SHUT_WR)
            sock.settimeout(5)
            reply = b""
            try:
                while True:
                    got = sock.recv(65536)
                    if not got:
                        break
                    reply += got
            except OSError:
                pass
        self.assertTrue(reply.startswith(b"HTTP/1.1 400"), reply[:40])
        self.assertEqual(self.text("report.html"), "<!doctype html><p>old</p>")
        self.assertEqual(self.history(), [])

    def test_the_file_keeps_its_permissions(self):
        import os
        import stat
        target = self.root / "report.html"
        os.chmod(target, 0o644)
        self.assertEqual(self.put("/report.html")[0], 200)
        self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o644)

    def test_folder_redirect_works_for_names_with_spaces_and_cjk(self):
        (self.root / "子 資料夾").mkdir()
        (self.root / "子 資料夾" / "index.html").write_text("<!doctype html><p>子</p>", encoding="utf-8")
        conn = http.client.HTTPConnection("127.0.0.1", self.srv.port, timeout=5)
        try:
            conn.request("GET", quote("/子 資料夾"))
            res = conn.getresponse()
            res.read()
            self.assertEqual((res.status, res.getheader("Location")), (301, quote("/子 資料夾") + "/"))
        finally:
            conn.close()
        self.assertEqual(self.srv.call("GET", "/子 資料夾/")[0], 200)

    def test_links_that_point_at_each_other_are_just_missing(self):
        try:
            (self.root / "a.html").symlink_to(self.root / "b.html")
            (self.root / "b.html").symlink_to(self.root / "a.html")
        except OSError:
            self.skipTest("symlinks unavailable")
        self.assertIn(self.srv.call("GET", "/a.html")[0], (403, 404))
        self.assertIn(self.put("/a.html")[0], (403, 404))

    def test_other_methods_are_not_implemented(self):
        self.assertEqual(self.srv.call("POST", "/report.html", b"x", self.good)[0], 501)
        self.assertEqual(self.srv.call("DELETE", "/report.html")[0], 501)
        self.assertEqual(self.text("report.html"), "<!doctype html><p>old</p>")


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_REPORT_PAGE_TESTS_TEST_SERVE_REPORT_PY_3DE80E018B

# report-page/tests/test_spacing_core.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/report-page/tests/test_spacing_core.py")"
cat > "{{SYNC_ROOT}}/skills/report-page/tests/test_spacing_core.py" <<'AGENT_LAZYPACK_REPORT_PAGE_TESTS_TEST_SPACING_CORE_PY_CD0A062751'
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

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_report.py"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SCRIPT.parent))
_spec = importlib.util.spec_from_file_location("spacing_core_under_test_report_page", SCRIPT)
mod = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = mod
_spec.loader.exec_module(mod)

TEXT_CORE_SHA256 = "1b5c10573b10f9582c5a576b1ea31532f7fccfc85e58bdafefb91d4e1ac786a3"
HTML_CORE_SHA256 = "95d35d83d0ab067674bfcb09ef1e1f8f10c85c4505a212fd6e8e4c2c4fcd019b"
HAS_HTML = True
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
HTML_CASES = json.loads(r'''[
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
]''')
# 長而沒有空白的輸入：以前會平方級變慢的樣式
LONG_TEXT = ["a", "中", "a.", "_", "{", "\\(", "中a", "「", "$", "#a", "a@", "中.md", "a*中", "/",
             "[a](", " #中a", "../中a/", "www.a(中", "[中](a)b", "\n```"]
LONG_HTML = ["<a ", "<a \"", "<li>x", "<b>", "<", "&#x41;", "<p class=\"a b\" data-x>中a",
             "<span class=\"n\">1</span>中", "<b>中</b>a"]
LIMITS = ((50_000, 0.2), (2_000_000, 2.0))
# 這個技能自己的入口（整支檢查實際會呼叫的那一個）也要一樣快
ENTRIES = {"spacing_findings": (mod.spacing_findings, "<p>{}</p>")}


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
AGENT_LAZYPACK_REPORT_PAGE_TESTS_TEST_SPACING_CORE_PY_CD0A062751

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
  printf '%s\n' "report-page：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "report-page：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "report-page：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "report-page：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/report-page/SKILL.md" && echo "report-page installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
