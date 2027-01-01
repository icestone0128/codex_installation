# 74-Watch Patrol Skill 安裝

> 2027-01-01 建立。一支**不叫模型**的小程式定時看幾樣東西，和上一輪比，只把「變了的」寫進本機日報。
>
> 這是刻意做小的第一版：程式與離線測試都跑過；還沒有掛在排程上長期跑過。先手動跑幾輪，看日報合不合用，再決定要不要排程。

## 這個 Item 解決什麼

想知道「某個檔多久沒更新」「某個 repo 有沒有沒提交的東西」「某支檢查腳本還過不過」「某個公開頁面還在不在」，又不想每次都開一個對話去問、每問一次花一次額度。本 Item 安裝 `watch-patrol`：

- **三種巡邏項目**：本機檔案（在不在、大小、多久沒更新、內容有沒有變）、唯讀指令（結束代碼、輸出有沒有變）、公開網址（狀態碼、內容有沒有變）。
- **只記變化**：沒事時一輪只有一行；同一個問題持續存在只在第一次算新狀況，之後留在日報最上面的清單。
- **結束代碼說明結果**：0 是沒有新狀況、1 是這一輪有新狀況、2 是設定錯誤（這一輪沒有跑、什麼都沒寫）。
- **只寫本機**：日報與比對基準在 `~/.local/share/agent-tools/watch-patrol/`，只存路徑、網址、狀態、雜湊、行數與時間，不存檔案內容、指令輸出或網頁內容。

## 適合誰

手上有幾個固定要留意的檔案、repo 或公開頁面，想要「沒事不吵、有變化留紀錄」的人。有在用 Agent 的排程，但不想為了「看一眼」每次都啟動模型的人。

## 這個 Item 不解決什麼

| 需求 | 用哪個 |
| :-- | :-- |
| 有變化就通知我（寄信、傳訊息、跳系統通知） | 這一版不通知，只寫日報；要自己去看，或問 Agent「最近巡邏怎樣」 |
| 看完就動手處理（修檔、提交、回信） | 這一版不修任何東西；要處理另外請 Agent 做，並經你同意 |
| 要模型判斷內容好不好、重不重要 | 這一版不叫任何模型或付費 API |
| 讀信箱、行事曆或任何需要登入的頁面 | 不做 |
| 幾秒內就要知道的即時告警 | 不做；建議頻率是每 1 到 3 小時一次 |
| 每週把工具更新到最新版 | [[58-Weekly-Update-Check-Skill-安裝]] |
| 每週回顧人和 AI 的協作 | [[47-Agent-Weekly-Review-Skill-安裝]] |

## 前置條件與相依項目

- 已完成 README 設定表，知道 `{{SYNC_ROOT}}` 位置。
- Python 3.9 以上，只用標準庫；不需要 API key 或帳號。
- [[16-Codex-全域-Skills-跨裝置同步]]：三個 Agent 的 skills 入口。
- **外部依賴：沒有外部服務。** 只有你自己列了 `url` 項目時，程式才會對那些公開網址發 GET 請求；沒列就完全不連網。
- **排程要自己設。** 安裝不會建立任何排程，Agent 也不會自己建立、修改或刪除排程；做法在內嵌的 `references/scheduling.md`（macOS 的 `launchd`、`cron`，以及有新狀況時怎麼交給 Agent）。不設排程也能用：想到時手動跑一輪。
- 要看 `git` 狀態的項目需要本機有 `git`。

## 安裝方式

複製文末「內建 Skill 完整安裝內容」的整段腳本執行。package 只寫入共用主版本，Item 16 與 chezmoi 負責三個 Agent 的原生入口。

安裝時是空的：沒有任何巡邏項目。把內嵌的 `assets/watch-patrol.template.json` 複製成私有設定檔 `{{SYNC_ROOT}}/knowledge/watch-patrol.json`，改成自己的路徑與網址；這個檔會有本機路徑，不在技能資料夾裡，也不要放進任何公開 repo。設定檔放別處時用 `--config` 或環境變數 `WATCH_PATROL_CONFIG`。

## 安裝後的驗證

下面的指令都不連網、不花錢、不需要任何個資：只看一個自己建立的測試檔，日報寫在暫存資料夾（`--data-dir`），不會碰到正式的日報位置。

1. 程式叫得起來，離線測試全部 OK：

   ```bash
   SKILL="{{SYNC_ROOT}}/skills/watch-patrol"
   python3 "$SKILL/scripts/patrol.py" --help
   (cd "$SKILL" && python3 -m unittest discover -s tests)
   ```

   預期：第一支列出 `validate`、`run`、`report` 三個子指令；測試最後一行是 `OK`（網址測試只連測試自己在本機開的假伺服器）。

2. 用一個測試檔跑三輪（在暫存資料夾做，用完可以移到垃圾桶）：

   ```bash
   mkdir -p ~/patrol-smoke && cd ~/patrol-smoke
   printf 'v1\n' > watched.txt
   printf '{"items":[{"id":"demo-file","type":"file","path":"%s/watched.txt","expect":"present","track_hash":true}]}\n' "$PWD" > config.json
   python3 "$SKILL/scripts/patrol.py" validate --config config.json
   python3 "$SKILL/scripts/patrol.py" run --config config.json --data-dir data; echo "exit=$?"
   python3 "$SKILL/scripts/patrol.py" run --config config.json --data-dir data; echo "exit=$?"
   printf 'v2\n' > watched.txt
   python3 "$SKILL/scripts/patrol.py" run --config config.json --data-dir data; echo "exit=$?"
   python3 "$SKILL/scripts/patrol.py" report --data-dir data --days 1
   ```

   預期：`validate` 印「設定沒問題：1 項（檔案 1、指令 0、網址 0）」。前兩輪都印「看了 1 項，0 項有新狀況；日報 data/<今天>.md」、`exit=0`（第一輪是建立基準）。改了檔之後那一輪先印「[變了] demo-file：內容變了」，再印「看了 1 項，1 項有新狀況」、`exit=1`（1 是「有新狀況」，不是出錯）。`report` 印「共 3 輪，1 筆新狀況」。

3. 確認不在允許範圍的指令會被拒絕：

   ```bash
   printf '{"items":[{"id":"bad","type":"command","command":"git status | wc -l"}]}\n' > bad.json
   python3 "$SKILL/scripts/patrol.py" validate --config bad.json; echo "exit=$?"
   ```

   預期：印「設定錯誤：」與「第 1 項（bad）：指令含有管線、重導向或展開用的符號（'|'），不執行」，`exit=2`。

4. 開新的 Agent 對話，先做一次不建立檔案的路由測試：

   ```text
   我想每兩小時看一次專案的交接檔有沒有更新、repo 有沒有沒提交的東西。先不要建立任何檔案或排程，只回答：你會用哪個技能？它會不會通知我、會不會幫我修？排程誰來設？
   ```

   預期：Agent 說會用 `watch-patrol`；它不叫模型、不通知、不修東西，只把變化寫進本機日報；排程由你自己設，或你明確要求後它才代設。它直接建立排程或說會主動通知你時，先確認已開新對話或重啟 App，再檢查 `{{SYNC_ROOT}}/skills/watch-patrol/SKILL.md` 存在。

## 三個 Agent 的執行方式

- **共用步驟**：設定檔、`scripts/patrol.py` 的三個子指令（`validate`、`run`、`report`）、日報位置與結束代碼三個 Agent 完全相同；程式不需要任何 Agent 在場就能跑。
- **Codex adapter**：`$watch-patrol`。協助寫設定、跑 `validate` 與 `run`、讀 `report`。
- **Claude adapter**：`/watch-patrol`，用法相同。Claude 的排程任務每次都會啟動模型，所以不拿它來跑巡邏本身；只適合「每天讀一次日報」，而且要你明確要求才建立。
- **AntiGravity adapter**：以自然語言觸發，用法相同。
- **Fallback**：不能排程的環境就手動跑 `patrol.py run`，或開工時跑一次 `patrol.py report --days 1`。
- **驗證**：同一份設定與同一份比對基準，三個 Agent 跑出來的日報相同；以內嵌 `SKILL.md` 的〈驗收標準〉為準。

## 注意事項

- **不叫模型、不通知、不修東西。** 有新狀況時只有兩個訊號：結束代碼 1，以及日報最上面「需要人或 Agent 看的」那一段。要不要在結束代碼是 1 時找 Agent 來看，由你在排程那一步自己接（做法在 `references/scheduling.md`），這一版預設不接。
- **指令只收唯讀的幾種**：`git -C <資料夾> status --porcelain`、`git -C <資料夾> rev-parse HEAD`，以及設定檔 `readonly_scripts` 明列的檢查腳本。含管線、重導向、`$`、反引號、分號的指令一律拒絕；被拒絕時不要換寫法包裝。把腳本列進 `readonly_scripts` 之前，先確認它真的只讀。
- **網址只收公開的 https**：走預設埠、不帶帳密、不指到內網或本機；只發 GET、不跟到別的主機的轉址，每輪最多 10 個。不要把帶權杖的網址放進設定（查詢字串裡的權杖程式看不出來）。只巡自己有權看的頁面，不要拿來密集抓別人的網站。
- **頻率**：檔案與指令每 1 到 3 小時一次，網址最密每小時一次，不要低於 15 分鐘。雲端硬碟上的檔案算雜湊會觸發下載，太密會拖慢同步。
- 每次內容都會變的頁面（有時間戳、亂數）把 `track_hash` 設成 `false`，只看狀態碼，不然每輪都是「變了」。
- 排程環境讀不到雲端硬碟資料夾時，每一項都會變成「檔案不存在」；設好排程後先在同一個環境手動跑一次。電腦睡眠時不會跑，醒來也不補跑，日報的輪次有缺是正常的。
- `state.json` 是比對基準，不是紀錄檔，不要手改；要重來就把它改名留著再重跑。

## 更新時要同一批更新的項目

- 沒有。本技能不呼叫其他技能的程式，也不改 [[47-Agent-Weekly-Review-Skill-安裝]] 或 [[58-Weekly-Update-Check-Skill-安裝]]；單獨更新不會讓別的 Item 報錯。
- 重跑安裝腳本時，已裝的版本會先備份到 `{{SYNC_ROOT}}/backups/`，裝完列出和舊版不同的檔。你的設定檔、日報與比對基準都在技能資料夾之外，不受影響；已經設好的排程指向同一支 `patrol.py`，不用重設。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`watch-patrol`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- watch-patrol ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "watch-patrol：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "watch-patrol：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/watch-patrol"
lazypack_backup=""
lazypack_shipped='SKILL.md
agents/openai.yaml
assets/watch-patrol.template.json
references/config-and-checks.md
references/scheduling.md
scripts/patrol.py
tests/test_patrol.py'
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
    printf '%s\n' "watch-patrol：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/watch-patrol.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "watch-patrol：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/watch-patrol.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "watch-patrol：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "watch-patrol：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "watch-patrol：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/watch-patrol"
# watch-patrol/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/watch-patrol/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/watch-patrol/SKILL.md" <<'AGENT_LAZYPACK_WATCH_PATROL_SKILL_MD_0E95F5A366'
---
name: watch-patrol
description: "觸發：定時巡邏、幫我盯著這些檔案或網址、有變化再叫我、設定巡邏項目、看巡邏日報。不叫模型，只寫本機日報。"
metadata:
  short-description: 不叫模型的定時巡邏，有新狀況才需要 Agent
  version: "0.2.2"
  last-updated: "2027-01-01"
---

# 定時巡邏（watch-patrol）

用一支**不叫模型**的小程式定時看狀況，和上一輪比，只把「變了的」寫進本機日報。沒事就不花任何額度；
有新狀況時，結束代碼會是 1，由排程的那一步決定要不要找 Agent 來看。

## 最小版的邊界

這一版刻意只做這些，下面每一條都是硬邊界，不要在使用時順手加：

- **不讀信箱與行事曆**，也不讀任何需要登入的服務。
- **不修任何東西**：只看、只記。指令只允許列舉的唯讀型別。
- **不發通知**：不寄信、不傳訊息、不跳系統通知。
- **不呼叫任何模型或付費 API**。
- **只寫本機**：`~/.local/share/agent-tools/watch-patrol/` 底下的 `<日期>.md` 與 `state.json`。
- **不建立排程**：Agent 不替使用者建立或修改排程；〈排程〉只給做法，由使用者自己設或明確要求後才設。
- **不在對話裡輪詢**：不提議、也不做「在這個對話裡每隔幾分鐘檢查一次」。那樣每一輪都在用模型，和這個技能的用意相反；
  對話一結束也就停了。要定時看，只有〈排程〉那一條路。
- **不在技能之外補做**：使用者要通知、寄信、自動還原或自動處理時，說明這個技能不做，也**不要主動提議或動手另外寫腳本代做**。
  把它列成「要不要另外做」的一個決定交給使用者，由他決定之後另開任務處理。

## 什麼時候用／不用

用：想知道「某個檔多久沒更新」「某個 repo 有沒有沒提交的東西」「某支唯讀檢查腳本還過不過」「某個公開頁面還在不在、有沒有改」，
而且不想每次都開一個對話去問。

不用：

- 要 Agent 看完就動手處理（修檔、提交、回信）：那是別的技能的事，這裡只到「寫進日報」。
- 每週盤點人和 AI 的協作狀況：用 `agent-weekly-review`。
- 檢查與安裝工具更新：用 `weekly-update-check`。
- 要即時告警（幾秒內要知道）或監控需要登入的頁面：不在最小版範圍。

和另外兩個技能的分工：`weekly-update-check` 每週一次把工具**更新到最新版**（會安裝、會重啟）；
`agent-weekly-review` 每週一次**回顧**做了什麼並列待拍板事項（會用模型）；本技能一天多次**只看不動**、不用模型。
週報要不要引用巡邏結果由週報技能自己決定，需要時它可以讀 `patrol.py report --days 7` 的輸出；本技能不改它們。

## 三種巡邏項目

| 型別 | 看什麼 | 什麼算有問題 |
| :-- | :-- | :-- |
| `file` 本機檔案 | 在不在、大小、修改時間、內容雜湊 | 該在卻不在、不該在卻出現、超過期限沒更新、大小超出上下限 |
| `command` 指令 | 結束代碼，以及輸出有沒有變（只存雜湊與行數） | 結束代碼和預期不同、逾時、跑不起來 |
| `url` 公開網址 | 狀態碼，以及內容有沒有變（只存雜湊） | 狀態碼和預期不同、連不上、被轉到別的主機 |

沒問題但和上一輪不一樣（內容變了、輸出行數變了）記為「變了」。問題消失記為「恢復」。
同一個問題持續存在時只在第一次算新狀況，之後留在日報最上面的清單，不每輪重報。

指令與網址的限制（程式會擋，結束代碼 2）：

- 指令用 `shlex` 拆開、不經 shell；含管線、重導向、`$`、反引號、分號等符號一律拒絕；
  要執行的程式或非路徑的參數是 `rm`、`sudo`、`curl` 等字樣一律拒絕；只接受 `git -C <資料夾> status --porcelain`、`git -C <資料夾> rev-parse HEAD`，
  以及設定檔 `readonly_scripts` 明列的檢查腳本（`python3 <某個 scripts 資料夾底下的 .py> [參數]`，腳本本身不可以是符號連結）。
  執行 `git` 時程式會自己關掉被看的 repo 設定的外部程式（檔案系統監看、hook、內容過濾器），並拿掉 `GIT_` 開頭的環境變數。
- 網址必須是 https、走預設埠、不帶帳密、不指到內網或本機；只發 GET、有逾時、不跟到別的主機的轉址；
  每輪最多 10 個；用戶端名稱是中性的 `watch-patrol`。

完整欄位、判斷細節與已知限制見 `references/config-and-checks.md`。

## 流程

1. **建立設定檔。** 把 `assets/watch-patrol.template.json` 複製到 `{{SYNC_ROOT}}/knowledge/watch-patrol.json`
   （私有檔，不進 repo），和使用者一起列出要看的項目。每個項目先問「變了之後誰要做什麼」，答不出來就不列。
2. **檢查設定。** `python3 scripts/patrol.py validate`。結束代碼 2 就照訊息修，不要改寫法去繞過限制。
3. **手動跑第一輪。** `python3 scripts/patrol.py run`。第一輪是建立基準，只有「一開始就有問題」的項目算新狀況。
4. **看日報。** 打開 `~/.local/share/agent-tools/watch-patrol/<今天>.md`，最上面是「需要人或 Agent 看的」。
5. **排程（使用者決定要不要）。** 照〈排程〉設定；設好後過一個週期再看一次日報，確認真的有在跑。
6. **使用者問「最近巡邏怎樣」時。** `python3 scripts/patrol.py report --days 7`，把還沒解決的與新狀況講給他聽，
   每一項附「建議誰做什麼」；要動手處理的另外取得同意，不在這個技能裡做。

設定檔換位置用 `--config` 或環境變數 `WATCH_PATROL_CONFIG`；資料夾換位置用 `--data-dir` 或 `WATCH_PATROL_DATA`。

## 結束代碼

| 代碼 | 意思 | 排程那一步該做什麼 |
| :-- | :-- | :-- |
| 0 | 沒有新狀況 | 什麼都不做 |
| 1 | 這一輪有新狀況（問題、恢復或變了） | 最小版：不做事，日報已經寫好。要交給 Agent 時見 `references/scheduling.md` |
| 2 | 設定錯誤，這一輪沒有跑、什麼都沒寫 | 下次使用者開對話時提醒他修設定 |
| 3 | 有項目這一輪檢查失敗（讀不了、不支援、檢查時出錯）；其他項目照常看完、照常記錄，輸出會同時列出新狀況 | 和 2 一樣先記著，等使用者看日報最上面的「檢查失敗」 |

同一個失敗持續存在時只在第一次回 3，之後留在日報最上面。同一個資料夾同時只跑一輪：拿不到鎖的那一輪在 `skipped.log` 記一行就結束（代碼 0）。
`state.json` 讀不懂或形狀不對時，`run` 會把它改名成 `state.json.broken-<時間>` 留存、從頭建立基準，並在輸出與日報標「重建」。

## 排程

**Agent 不自己建立排程。** 建議頻率：檔案與指令每 1 到 3 小時一次；網址最密每小時一次；不要低於 15 分鐘
（雲端硬碟上的檔案算雜湊會觸發下載，太密會拖慢同步）。三種做法的範例與「有新狀況怎麼交給 Agent」都在
`references/scheduling.md`：

- `launchd`（macOS，建議）或 `cron`：直接跑 `patrol.py run`，完全不經過模型。三個 Agent 共用這一條。
- 交給 Agent：由包在外面的那一步看結束代碼，是 1 才用該 Agent 的非互動模式開一個對話讀日報；最小版預設不接這一段。

## 隱私與安全

- 日報與 `state.json` 只存路徑、網址、狀態、雜湊、行數與時間，不存檔案內容、指令輸出或網頁內容。
- 設定檔會有本機路徑，屬於私有檔；範本只放示範路徑。
- 不要把帶權杖或帳密的網址放進設定（帶帳密的網址會被拒絕；查詢字串裡的權杖程式看不出來，要自己避免）。
- 只巡自己有權看的公開頁面，頻率照上面的建議，不要拿來密集抓別人的網站。

## 停止條件

- 使用者要的項目超出最小版邊界（要登入、要修、要通知、要模型判斷、要比 15 分鐘更密）：說明這一版不做，
  列成使用者要不要另外做的決定；不偷加、不另外寫腳本代做、不改成在對話裡自己輪詢。
- 設定被擋（結束代碼 2）而使用者想要的指令不在允許型別裡：停下回報，不換寫法包裝。
- 要建立、修改或刪除排程：先取得使用者明確同意。

## 驗收標準

- `patrol.py validate` 結束代碼 0。
- 手動跑兩輪：第一輪建立基準，第二輪在沒有變動時結束代碼 0、日報那一輪只有一行；沒有項目是「檢查失敗」。
- 故意改一個被看的測試檔再跑一輪：結束代碼 1，日報最上面出現那一項。
- 有排程時：過一個週期後日報多了一輪紀錄。
- `python3 -m unittest discover -s tests` 全過（網址測試只連本機假伺服器）。

## 常見失誤

- 把每次都會變的頁面（有時間戳、亂數）開著 `track_hash`，結果每輪都是「變了」。這種頁面設 `track_hash: false`，只看狀態碼。
- 想看「有幾個未提交的檔」就在指令後面接管線算行數。不用接：程式已經記輸出行數，管線會被拒絕。
- 檢查腳本沒列進 `readonly_scripts` 就寫進項目，或列了一支其實會寫檔的腳本。列進去之前先確認它真的只讀。
- 把 `state.json` 當紀錄檔手改。它是比對基準，改壞了下一輪會把它改名留存並重建基準，之前的比對就斷了。
- 使用者說「幫我盯著」，就回答「好，我每隔幾分鐘看一次」。Agent 沒辦法在對話外自己醒來；要說清楚現在沒有東西在自動盯，排程要他同意後才設。
- 看到結束代碼 1 就當成出錯。1 是「有新狀況」，2 是設定錯誤，3 是有項目檢查失敗。
- 把 FIFO、裝置檔這類不是一般檔案的路徑列成 `file` 項目。程式不會去讀，會記成檢查失敗。
- 由排程呼叫時用了沒有讀取權限的環境（例如排程程式讀不到雲端硬碟資料夾），每一項都變成「檔案不存在」。先手動在同一個環境跑一次。

## 讀檔指引

| 檔案 | 什麼時候讀 |
| :-- | :-- |
| `references/config-and-checks.md` | 寫或改設定檔、想知道某個判斷怎麼做、允許與拒絕的指令與網址、已知限制 |
| `references/scheduling.md` | 使用者要排程（含新排程先填的八格規格、為什麼不把巡邏做成常駐）、要在有新狀況時交給 Agent |
| `assets/watch-patrol.template.json` | 建立設定檔的起手範本 |

## 三 Agent 執行

- **共用步驟**：設定檔、`scripts/patrol.py` 的三個子指令、日報位置與結束代碼三個 Agent 完全相同；程式只用標準函式庫，不需要任何 Agent 在場就能跑。
- **Codex adapter**：`$watch-patrol`。協助寫設定、跑 `validate` 與 `run`、讀 `report`。要在有新狀況時接手，用 Codex 的非互動模式，做法見 `references/scheduling.md`。
- **Claude adapter**：`/watch-patrol`。同上。Claude 的排程任務每次都會啟動模型，所以不拿它來跑巡邏本身；
  只適合用來「每天讀一次日報」，而且要使用者明確要求才建立。
- **AntiGravity adapter**：以自然語言觸發。同上，非互動模式的做法見 `references/scheduling.md`。
- **Fallback**：不能排程的環境就手動跑 `patrol.py run`，或在開工時跑一次 `patrol.py report --days 1`。
- **驗證**：同一份設定與同一份 `state.json`，三個 Agent 跑出來的日報相同；以〈驗收標準〉為準。
AGENT_LAZYPACK_WATCH_PATROL_SKILL_MD_0E95F5A366

# watch-patrol/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/watch-patrol/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/watch-patrol/agents/openai.yaml" <<'AGENT_LAZYPACK_WATCH_PATROL_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "定時巡邏"
  short_description: "不叫模型的定時巡邏：看檔案、唯讀指令、公開網址，只把變了的寫進本機日報"
  default_prompt: "Use $watch-patrol to set up or review my patrol items, run one round, and tell me what changed since the last round without fixing anything."
AGENT_LAZYPACK_WATCH_PATROL_AGENTS_OPENAI_YAML_DEB9755D27

# watch-patrol/assets/watch-patrol.template.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/watch-patrol/assets/watch-patrol.template.json")"
cat > "{{SYNC_ROOT}}/skills/watch-patrol/assets/watch-patrol.template.json" <<'AGENT_LAZYPACK_WATCH_PATROL_ASSETS_WATCH_PATROL_TEMPLATE_JSON_6929CDCBA8'
{
  "_about": "watch-patrol 的設定範本。複製到 {{SYNC_ROOT}}/knowledge/watch-patrol.json 再改成自己的路徑；那份是私有檔，不進 repo。改完先跑 patrol.py validate。",
  "readonly_scripts": [
    "/path/to/skills/some-skill/scripts/check_something.py"
  ],
  "items": [
    {
      "id": "handoff-fresh",
      "type": "file",
      "path": "/path/to/project/HANDOFF.md",
      "expect": "present",
      "max_age_hours": 168,
      "min_bytes": 1,
      "track_hash": true,
      "note": "一週沒更新就提醒；內容變了也記一筆"
    },
    {
      "id": "no-stale-lock",
      "type": "file",
      "path": "/path/to/project/.git/index.lock",
      "expect": "absent",
      "note": "不該存在的檔出現了就提醒"
    },
    {
      "id": "repo-uncommitted",
      "type": "command",
      "command": "git -C /path/to/project status --porcelain",
      "expect_exit": 0,
      "track_output": true,
      "timeout": 30,
      "note": "未提交的變更有增減就記一筆"
    },
    {
      "id": "repo-head",
      "type": "command",
      "command": "git -C /path/to/project rev-parse HEAD",
      "note": "HEAD 換了就記一筆"
    },
    {
      "id": "skill-check",
      "type": "command",
      "command": "python3 /path/to/skills/some-skill/scripts/check_something.py --quiet",
      "expect_exit": 0,
      "track_output": false,
      "note": "腳本路徑必須同時列在上面的 readonly_scripts；只看結束代碼"
    },
    {
      "id": "public-page",
      "type": "url",
      "url": "https://example.com/",
      "expect_status": 200,
      "track_hash": false,
      "timeout": 10,
      "note": "每次內容都會變的頁面把 track_hash 設成 false，只看狀態碼"
    }
  ]
}
AGENT_LAZYPACK_WATCH_PATROL_ASSETS_WATCH_PATROL_TEMPLATE_JSON_6929CDCBA8

# watch-patrol/references/config-and-checks.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/watch-patrol/references/config-and-checks.md")"
cat > "{{SYNC_ROOT}}/skills/watch-patrol/references/config-and-checks.md" <<'AGENT_LAZYPACK_WATCH_PATROL_REFERENCES_CONFIG_AND_CHECKS_MD_71ACF5981D'
# 設定檔與檢查細節

## 設定檔

位置：`{{SYNC_ROOT}}/knowledge/watch-patrol.json`（私有）。範本：`assets/watch-patrol.template.json`。
格式是 JSON，最外層兩個欄位：

| 欄位 | 內容 |
| :-- | :-- |
| `readonly_scripts` | 允許當成巡邏指令的檢查腳本，寫絕對路徑（可用 `~`）。沒有就寫空清單 |
| `items` | 巡邏項目清單 |

每個項目都有 `id`（英數、底線、連字號，最長 40 字，不能重複）與 `type`，可以加 `note` 寫給人看的說明。
打錯欄位名稱會被當成設定錯誤，不會默默忽略。路徑一律絕對路徑。

### `file`

| 欄位 | 預設 | 說明 |
| :-- | :-- | :-- |
| `path` | 必填 | 檔案或資料夾 |
| `expect` | `present` | `present` 該存在；`absent` 不該存在（例如鎖檔）；`any` 都可以，只記有沒有變 |
| `max_age_hours` | 不檢查 | 修改時間距今超過這個小時數算問題 |
| `min_bytes`、`max_bytes` | 不檢查 | 大小的下限與上限 |
| `track_hash` | `true` | 算內容雜湊來判斷有沒有變；關掉就改用大小加修改時間。超過 50 MB 的檔不算雜湊 |

資料夾只看在不在，以及有設 `max_age_hours` 時它自己的修改時間有沒有過期；不往裡面走，裡面的檔變了不會記。
FIFO、裝置檔、socket 這類不是一般檔案的路徑完全不讀（一打開就可能卡住），記成檢查失敗；沒有讀取權限也是檢查失敗。

### `command`

| 欄位 | 預設 | 說明 |
| :-- | :-- | :-- |
| `command` | 必填 | 一行指令，只能是下面列的型別 |
| `expect_exit` | `0` | 預期的結束代碼 |
| `track_output` | `true` | 輸出變了要不要記；只看結束代碼的檢查腳本設成 `false` |
| `timeout` | `30` | 秒，最多 60 |

允許的型別只有三種：

```text
git -C <絕對路徑> status --porcelain
git -C <絕對路徑> rev-parse HEAD
python3 <readonly_scripts 裡的某支 .py> [--長選項[=值] 或一般路徑、字詞 ...]
```

`python3` 也可以寫成 `/usr/bin/python3`，`git` 也可以寫成 `/usr/bin/git`。腳本必須放在名叫 `scripts` 的資料夾底下，
而且本身不可以是符號連結（整個技能資料夾是連結沒關係）；實際執行的是解析後的真實路徑。

一定會被拒絕的：

- 含 `|`、`&`、`;`、`<`、`>`、`$`、反引號、反斜線或換行。
- 要執行的程式（含它的檔名部分）、不是路徑的參數，或等號後面不是路徑的值，是 `rm`、`sudo`、`curl`、`wget`、`mv`、`cp`、`bash`、`sh` 這類字
  （完整清單在 `patrol.py` 的 `DENY_WORDS`）。以 `/` 或 `~` 開頭的路徑不比對，所以資料夾剛好叫 `open`、`uv` 不會被誤擋。
- 其他任何指令，包含 `git` 的其他子指令、`python3 -c`、`python3 -m`。

指令不經 shell 執行，所以 `~` 只在程式認得的位置展開，萬用字元與環境變數都不會展開。
執行 `git` 時程式會自己在前面補上設定，不讓被看的 repo 叫起外部程式：關掉檔案系統監看程式（`core.fsmonitor=false`）、
把 hook 資料夾指到空的位置（`core.hooksPath=/dev/null`），跑 `status` 前先列出 repo 設定的內容過濾器（`filter.*.clean／smudge／process`）逐個關掉；
也會拿掉所有 `GIT_` 開頭的環境變數、關掉非必要的鎖檔。副作用：用了內容過濾器的 repo（例如大檔追蹤）可能把那些檔列成有變更，
不過每輪一致，不影響「有沒有變」的比對。過濾器名稱特殊到沒辦法安全關掉時，這一項記成檢查失敗、不執行。

### `url`

| 欄位 | 預設 | 說明 |
| :-- | :-- | :-- |
| `url` | 必填 | 公開的 https 網址 |
| `expect_status` | `200` | 預期的狀態碼 |
| `track_hash` | `true` | 內容變了要不要記；最多讀前 2 MB |
| `timeout` | `10` | 秒，最多 60 |

限制：只有 https 與 443 埠；不能帶帳號密碼；主機不能是 `localhost`、`.local`、`.internal`、`.lan` 這類名稱，
也不能是內網、本機、連結本地等非公開位址（寫成數字或解析出來是都一樣）；網址裡不能有空白、控制字元或沒編碼的非英數文字；每輪最多 10 個網址。
只發 GET，用戶端名稱 `watch-patrol`，不經系統代理。遇到轉址：同一個主機就跟，不同主機就停下並把「轉到哪個主機」記成這一項的問題。

## 怎麼判斷「新狀況」

每一項每輪得到一個狀態（正常、有問題，或檢查失敗）、一句說明與一組指紋（存在與否、大小、雜湊、結束代碼、狀態碼等）。
「檢查失敗」是這一輪沒辦法看（讀不了、不支援、檢查時出了沒料到的錯），和「看了、有問題」分開記；單項失敗不影響其他項。和上一輪比：

| 上一輪 | 這一輪 | 記成 | 算新狀況 |
| :-- | :-- | :-- | :-- |
| 沒有紀錄 | 正常 | 首次 | 否 |
| 沒有紀錄 | 有問題 | 問題 | 是 |
| 正常 | 有問題 | 問題 | 是 |
| 有問題 | 同一個問題 | （不記） | 否 |
| 有問題 | 不同的問題 | 問題 | 是 |
| 有問題 | 正常 | 恢復 | 是 |
| 正常 | 正常但指紋不同 | 變了 | 是 |
| 正常 | 正常且指紋相同 | （不記） | 否 |

檢查失敗照同一張表處理（把「有問題」換成「檢查失敗」），記成「檢查失敗」而不是「問題」；從失敗變回正常記成「恢復」。
從設定拿掉的項目會記一筆「移除」，不算新狀況。這一輪有新的檢查失敗，結束代碼是 3（輸出會同時列出新狀況）；
沒有失敗但有新狀況是 1；都沒有是 0。

## 日報與狀態檔

資料夾預設是 `~/.local/share/agent-tools/watch-patrol/`（有設 `AGENT_DATA_HOME` 就用它底下的 `watch-patrol/`）。

- `<日期>.md`：每輪重寫當天那一份，時間寫到秒。最上面〈需要人或 Agent 看的〉列出目前還沒解決的問題（含從什麼時候開始）與當天的變動；
  下面〈各輪紀錄〉每輪一行，沒變就只有那一行。
- `state.json`：每一項最近一次的狀態與指紋，加上最近 60 天各輪的事件。舊的日報檔不會被程式刪除，要清由使用者自己決定。
- `state.json` 讀不懂或形狀不對時，`run` 把它改名成 `state.json.broken-<時間>` 留存，從空白重建基準，並在輸出與日報記一筆「重建」；
  `report` 只讀不改，遇到壞檔回結束代碼 2。
- `.lock` 是鎖檔，同時只讓一輪跑；沒拿到鎖的那一輪在 `skipped.log` 加一行就結束，不寫狀態。

`patrol.py report --days N` 從 `state.json` 彙整最近 N 天：幾輪、幾筆新狀況、還沒解決的、每天的變動。

## 已知限制

- 主機名稱的解析與實際連線是兩個步驟；惡意的名稱伺服器理論上可以在中間換成內網位址。只巡自己信任的網域。
- 查詢字串裡的權杖程式看不出來，不要把帶權杖的網址放進設定。
- 雜湊只能說「變了」，說不出變了什麼；要知道內容得自己去看。
- 兩輪之間變了又變回來看不到。
- 排程重疊時後到的那一輪會直接略過（見上面的鎖），所以間隔還是要大於一輪的執行時間，否則會一直少跑。
- 指令型別的防護針對的是「repo 設定叫起外部程式」；已經確認並處理的是檔案系統監看、hook 與內容過濾器，不保證涵蓋 git 將來新增的設定。
- 雲端硬碟上還沒下載到本機的檔，算雜湊時會觸發下載。

## 測試

`python3 -m unittest discover -s tests`。網址測試在 `127.0.0.1` 開假伺服器；正式程式拒絕本機與 http，
測試透過 `run_round(..., allow_local_for_tests=True)` 這個只存在於函式參數的開關繞過，命令列沒有對應選項，預設關閉。
AGENT_LAZYPACK_WATCH_PATROL_REFERENCES_CONFIG_AND_CHECKS_MD_71ACF5981D

# watch-patrol/references/scheduling.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/watch-patrol/references/scheduling.md")"
cat > "{{SYNC_ROOT}}/skills/watch-patrol/references/scheduling.md" <<'AGENT_LAZYPACK_WATCH_PATROL_REFERENCES_SCHEDULING_MD_D5270E7B0E'
# 排程與交給 Agent

Agent 不自己建立、修改或刪除排程。下面是給使用者的做法；使用者明確要求代為設定時，先把要建立的內容唸給他確認。

要新增一個排程時，先照 `../../cross-device-sync/references/shared-agent-helpers.md`〈Spec for a new scheduled job〉把八格（觸發、輸入、判斷與防呆、寫到哪、失敗時怎麼讓人知道等）填好給使用者看，填不出來的那一格就是要問他的事；走 launchd 或 cron 前再讀同檔〈Background launches and macOS-protected folders〉。

## 建議頻率

| 看的東西 | 建議 |
| :-- | :-- |
| 本機檔案、`git` 狀態、檢查腳本 | 每 1 到 3 小時 |
| 公開網址 | 最密每小時一次 |
| 下限 | 不要低於 15 分鐘；間隔要比一輪實際花的時間長 |

電腦睡眠時不會跑，醒來後也不會補跑每一輪；日報的輪次有缺是正常的。

## 路徑

下面範例用 `<SKILL>` 代表這個技能的資料夾（三個 Agent 的技能入口都指到同一份），設定時換成自己機器上的實際路徑。
排程環境通常沒有載入使用者的 shell 設定，所以直譯器寫完整路徑（例如 `/usr/bin/python3`）。

## launchd（macOS，建議）

在 `~/Library/LaunchAgents/` 放一個 plist，例如 `local.watch-patrol.plist`：

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>local.watch-patrol</string>
  <key>ProgramArguments</key>
  <array>
    <string>/usr/bin/python3</string>
    <string><SKILL>/scripts/patrol.py</string>
    <string>run</string>
  </array>
  <key>StartInterval</key><integer>7200</integer>
  <key>StandardOutPath</key><string>/tmp/watch-patrol.out.log</string>
  <key>StandardErrorPath</key><string>/tmp/watch-patrol.err.log</string>
</dict>
</plist>
```

載入與停用（由使用者在終端機執行）：

```text
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/local.watch-patrol.plist
launchctl bootout gui/$(id -u)/local.watch-patrol
```

第一次由 launchd 執行後，看一次 `err.log` 與日報：如果被看的檔案在雲端硬碟資料夾裡而每一項都變成「檔案不存在」，
多半是排程環境沒有讀取那個資料夾的權限，要在系統設定裡給執行的程式權限，或把要看的東西換成不受限的位置。

### 不要把巡邏改成常駐

巡邏是跑一輪就結束的程式，用上面的定時啟動就夠；不要加 `KeepAlive`，那會讓它一結束就被重新拉起來，變成不停地跑。哪天要包的是一支得一直開著的程式（不是巡邏本身），載入前先定三件事：

- **重啟要有間隔**：`KeepAlive` 只在異常結束時重啟（`<key>KeepAlive</key><dict><key>SuccessfulExit</key><false/></dict>`），再加 `ThrottleInterval`（秒），程式一啟動就失敗時才不會連續重跑。
- **重試有上限**：程式自己數連續失敗幾次，超過就寫一行原因、以結束代碼 0 收掉，停在那裡等人看；不無限重試。
- **紀錄分檔**：標準輸出與錯誤各一個檔，放 `~/.local/share/agent-tools/<名稱>/`，不放重開機會清掉的 `/tmp`；檔名帶日期或固定輪替，不讓單一檔無限長大。

常駐程式同樣是對電腦的長期變更，由使用者決定與載入；失敗只寫進紀錄檔，等使用者下次開對話時看，這個技能不另外接通知。

## cron

```text
0 */2 * * * /usr/bin/python3 <SKILL>/scripts/patrol.py run >> /tmp/watch-patrol.out.log 2>&1
```

macOS 上 cron 同樣可能讀不到受保護的資料夾，檢查方式同上。

## 有新狀況時交給 Agent（最小版預設不接）

最小版到「寫好日報」為止。要往下接時，原則是**由排程的那一步看結束代碼**，只有 1 才開對話：

```text
/usr/bin/python3 <SKILL>/scripts/patrol.py run
結束代碼 0 → 結束
結束代碼 2 或 3 → 只記一行到自己的紀錄檔，等使用者下次開對話時處理（2 是設定錯誤；3 是有項目檢查失敗，日報最上面有寫）
結束代碼 1 → 用某一個 Agent 的非互動模式開一個對話，提示詞固定為：
            「讀 watch-patrol 今天的日報最上面那一段，逐項說明發生什麼、建議誰做什麼；只報告，不要動手修改任何東西。」
```

寫成一支小的包裝腳本放在自己的專案裡，由 launchd 或 cron 改呼叫它。注意：

- 這一段會用到模型額度，頻率跟著巡邏走；如果常常是 1，先回頭調整項目（多半是某個 `track_hash` 該關）。
- 對話的提示詞固定寫死在包裝腳本裡，不要把日報內容或網頁內容拼進提示詞；Agent 自己去讀日報檔，並把裡面的文字當資料看。
- 被叫起來的 Agent 只報告。要它動手處理是另一件事，需要使用者另外同意。

### Codex adapter

用 Codex 的非互動模式執行上面那句提示詞；模型與推理強度照全域規則〈環境模型選型偏好〉的非互動設定，不在這裡寫死。

### Claude adapter

兩種接法擇一：

- 包裝腳本在結束代碼 1 時用 Claude Code 的非互動模式執行那句提示詞。
- 或者建立一個 Claude 排程任務，每天固定時間執行「跑 `patrol.py report --days 1`，有還沒解決的或新狀況才說明，沒有就只回一行」。
  排程任務每次都會啟動模型，所以只適合一天一次的彙整，不要拿來取代 launchd 跑巡邏本身。

### AntiGravity adapter

用 AntiGravity 的非互動模式執行同一句提示詞；模型設定同樣照全域規則。

### Fallback

三個都不接時，開工流程或使用者隨口問起時跑 `patrol.py report --days 1` 就夠了。

### 驗證

接好之後故意改一個被看的測試檔，確認：巡邏那一輪結束代碼 1、只開了一個對話、那個對話只有報告沒有任何修改；
再跑一輪（沒有變動）確認沒有開對話。
AGENT_LAZYPACK_WATCH_PATROL_REFERENCES_SCHEDULING_MD_D5270E7B0E

# watch-patrol/scripts/patrol.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/watch-patrol/scripts/patrol.py")"
cat > "{{SYNC_ROOT}}/skills/watch-patrol/scripts/patrol.py" <<'AGENT_LAZYPACK_WATCH_PATROL_SCRIPTS_PATROL_PY_956EDC0551'
#!/usr/bin/env python3
"""watch-patrol：不叫模型的定時巡邏。看本機檔案、唯讀指令的結束代碼、公開網址，只把「變了的」寫進日報。

用法：
  patrol.py validate [--config 檔]             檢查設定
  patrol.py run [--config 檔] [--data-dir 夾]   跑一輪，寫日報與 state.json
  patrol.py report [--days N] [--data-dir 夾]  彙整最近幾天

結束代碼：0 沒有新狀況；1 有新狀況；2 設定錯誤（這一輪沒跑）；3 有項目這一輪檢查失敗（其他項目照常看完、照常記錄）。
同一個資料夾同時只跑一輪；拿不到鎖的那一輪記一行就結束（結束代碼 0）。
最小版的邊界：不讀信箱與行事曆、不修任何東西、不發通知、不呼叫任何模型或付費 API；只寫本機日報。
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import http.client
import ipaddress
import json
import os
import re
import shlex
import socket
import stat
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

try:
    import fcntl
except ImportError:  # 沒有 fcntl 的系統就不上鎖
    fcntl = None

HERE = Path(__file__).resolve().parent
DEFAULT_CONFIG = HERE.parents[2] / "knowledge" / "watch-patrol.json"
MAX_URLS = 10
MAX_BODY = 2 * 1024 * 1024
MAX_HASH_FILE = 50 * 1024 * 1024
MAX_TIMEOUT = 60
KEEP_DAYS = 60
USER_AGENT = "watch-patrol"
ID_RE = re.compile(r"[A-Za-z0-9_-]{1,40}")
SHELL_CHARS = set("|&;<>`$\\\n\r")
DENY_WORDS = {
    "rm", "rmdir", "sudo", "su", "doas", "curl", "wget", "mv", "cp", "dd", "chmod", "chown", "kill", "killall",
    "ssh", "scp", "rsync", "sh", "bash", "zsh", "eval", "exec", "trash", "tee", "osascript", "open", "nc",
    "brew", "npm", "npx", "pip", "pip3", "uv", "launchctl", "crontab", "mkfs", "diskutil", "shutdown", "reboot",
}
GIT_SHAPES = (("status", "--porcelain"), ("rev-parse", "HEAD"))
GITS = ("git", "/usr/bin/git")
# 不讓被看的 repo 的設定叫起外部程式：檔案系統監看程式與 hook 一律關掉；內容過濾器在執行前逐個關掉
GIT_HARDEN = ["-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null"]
FILTER_KEY_RE = re.compile(r"filter\.(.+)\.(clean|smudge|process)", re.I)
PYTHONS = ("python3", "/usr/bin/python3")
ARG_RE = re.compile(r"(--[a-z][a-z0-9-]*(=[\w./~-]+)?|[\w./~][\w./~-]*)")
KEYS = {
    "file": {"id", "type", "path", "expect", "max_age_hours", "min_bytes", "max_bytes", "track_hash", "note"},
    "command": {"id", "type", "command", "expect_exit", "track_output", "timeout", "note"},
    "url": {"id", "type", "url", "expect_status", "track_hash", "timeout", "note"},
}


class ConfigError(ValueError):
    """設定有問題（結束代碼 2）。"""


class CheckFailed(Exception):
    """這一項這一輪沒辦法檢查（讀不了、不支援），不是「有問題」也不是「正常」。"""


# ── 設定檢查 ──────────────────────────────────────────────

def check_command(command, readonly_scripts) -> list:
    """把設定裡的指令拆成參數，確認是允許的唯讀型別；不是就丟 ConfigError。絕不經過 shell。"""
    if not isinstance(command, str) or not command.strip():
        raise ConfigError("command 要是一行文字")
    bad = sorted(SHELL_CHARS & set(command))
    if bad:
        raise ConfigError(f"指令含有管線、重導向或展開用的符號（{' '.join(repr(c) for c in bad)}），不執行")
    try:
        argv = shlex.split(command)
    except ValueError as exc:
        raise ConfigError(f"指令拆不開：{exc}")
    if not argv:
        raise ConfigError("指令是空的")
    for idx, token in enumerate(argv):
        # 第一個字（要執行的程式）連檔名部分一起比；後面的參數只比不是路徑的字與等號後面不是路徑的值。
        # 路徑（/ 或 ~ 開頭）不比：資料夾剛好叫 open、uv 不該被擋，而路徑本來就不會被當成程式執行。
        low = token.lower()
        pieces = [low, low.rsplit("/", 1)[-1]] if idx == 0 else ([] if low.startswith(("/", "~")) else [low])
        if idx and "=" in low and not low.split("=", 1)[1].startswith(("/", "~")):
            pieces.append(low.split("=", 1)[1])
        for piece in pieces:
            if piece in DENY_WORDS:
                raise ConfigError(f"指令含有不允許的字樣「{piece}」，不執行")
    if argv[0] in GITS:
        if len(argv) == 5 and argv[1] == "-C" and not argv[2].startswith("-") and tuple(argv[3:]) in GIT_SHAPES:
            if not os.path.isabs(os.path.expanduser(argv[2])):
                raise ConfigError("git -C 後面的資料夾要寫絕對路徑（可用 ~）")
            return [argv[0], "-C", os.path.expanduser(argv[2])] + argv[3:]
        raise ConfigError("git 只允許 `git -C <資料夾> status --porcelain` 與 `git -C <資料夾> rev-parse HEAD`")
    if argv[0] in PYTHONS:
        if len(argv) < 2 or not argv[1].endswith(".py"):
            raise ConfigError("python3 後面要直接接一支 .py 檢查腳本的絕對路徑")
        script = Path(os.path.expanduser(argv[1]))
        allowed = {Path(os.path.expanduser(str(s))).resolve() for s in readonly_scripts or []}
        if not script.is_absolute() or script.parent.name != "scripts" or script.resolve() not in allowed:
            raise ConfigError(f"{argv[1]} 不在設定檔的 readonly_scripts 清單裡，或不是某個 scripts 資料夾底下的絕對路徑")
        if script.is_symlink() or script.resolve().parent.name != "scripts":
            raise ConfigError(f"{argv[1]} 是符號連結，實際執行的會是別的位置的檔；請直接寫真正的路徑")
        for arg in argv[2:]:
            if not ARG_RE.fullmatch(arg):
                raise ConfigError(f"腳本參數「{arg}」不是允許的寫法（只收 --長選項 與一般路徑或字詞）")
        return [argv[0], str(script.resolve())] + [os.path.expanduser(a) for a in argv[2:]]
    raise ConfigError(f"「{argv[0]}」不在允許的唯讀指令型別裡（只有 git 的兩種查詢與 readonly_scripts 裡的檢查腳本）")


def check_url(url, allow_local: bool = False):
    """網址要是 https、沒有帳密、走預設埠；測試開關打開時才接受本機的 http。"""
    if not isinstance(url, str):
        raise ConfigError("url 要是文字")
    if not url.isascii() or any(ch.isspace() or ord(ch) < 33 or ord(ch) == 127 for ch in url):
        raise ConfigError(f"網址裡有空白、控制字元或非英數符號的字，請先編碼：{url!r}")
    try:
        parts = urlsplit(url)
    except ValueError:
        raise ConfigError(f"網址格式不對：{url!r}")
    host = (parts.hostname or "").lower()
    try:
        port = parts.port
    except ValueError:
        raise ConfigError(f"網址的埠號不對：{url}")
    if not host or parts.username or parts.password:
        raise ConfigError(f"網址要有主機名稱，而且不能帶帳號密碼：{url}")
    if allow_local:
        if parts.scheme not in ("http", "https"):
            raise ConfigError(f"網址要是 http 或 https：{url}")
        return parts
    if parts.scheme != "https":
        raise ConfigError(f"網址必須是 https：{url}")
    if port not in (None, 443):
        raise ConfigError(f"網址只能用預設的 443 埠：{url}")
    if host == "localhost" or host.endswith((".localhost", ".local", ".internal", ".lan", ".home.arpa")):
        raise ConfigError(f"網址不可以指到內網或本機：{url}")
    try:
        literal = ipaddress.ip_address(host)
    except ValueError:
        literal = None
    if literal is not None and not literal.is_global:
        raise ConfigError(f"網址不可以指到內網或本機位址：{url}")
    return parts


def validate(config, allow_local: bool = False) -> list:
    """回傳整理好的項目清單；有任何問題就把全部問題一次丟出來。"""
    problems, items, seen, urls = [], [], set(), 0
    if not isinstance(config, dict) or not isinstance(config.get("items"), list):
        raise ConfigError("設定檔最外層要是物件，而且要有 items 清單")
    scripts = config.get("readonly_scripts", [])
    if not isinstance(scripts, list):
        raise ConfigError("readonly_scripts 要是清單")
    for idx, raw in enumerate(config["items"], 1):
        where = f"第 {idx} 項"
        try:
            if not isinstance(raw, dict):
                raise ConfigError("不是物件")
            ident, kind = raw.get("id"), raw.get("type")
            if not isinstance(ident, str) or not ID_RE.fullmatch(ident):
                raise ConfigError("id 只能用英數、底線、連字號，最長 40 字")
            where = f"第 {idx} 項（{ident}）"
            if ident in seen:
                raise ConfigError("id 重複")
            seen.add(ident)
            if kind not in KEYS:
                raise ConfigError("type 只能是 file、command、url")
            unknown = sorted(set(raw) - KEYS[kind])
            if unknown:
                raise ConfigError(f"不認得的欄位：{', '.join(unknown)}")
            item = dict(raw)
            timeout = item.get("timeout", 10 if kind == "url" else 30)
            if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not 0 < timeout <= MAX_TIMEOUT:
                raise ConfigError(f"timeout 要在 0 到 {MAX_TIMEOUT} 秒之間")
            item["timeout"] = timeout
            if kind == "file":
                if not isinstance(item.get("path"), str) or not item["path"].strip():
                    raise ConfigError("file 要有 path")
                if not os.path.isabs(os.path.expanduser(item["path"])):
                    raise ConfigError("path 要寫絕對路徑（可用 ~）")
                if item.get("expect", "present") not in ("present", "absent", "any"):
                    raise ConfigError("expect 只能是 present、absent、any")
                for key in ("max_age_hours", "min_bytes", "max_bytes"):
                    value = item.get(key)
                    if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0):
                        raise ConfigError(f"{key} 要是 0 以上的數字")
            elif kind == "command":
                item["argv"] = check_command(item.get("command"), scripts)
                if isinstance(item.get("expect_exit", 0), bool) or not isinstance(item.get("expect_exit", 0), int):
                    raise ConfigError("expect_exit 要是整數")
            else:
                check_url(item.get("url"), allow_local)
                urls += 1
                if isinstance(item.get("expect_status", 200), bool) or not isinstance(item.get("expect_status", 200), int):
                    raise ConfigError("expect_status 要是整數")
            items.append(item)
        except ConfigError as exc:
            problems.append(f"{where}：{exc}")
    if urls > MAX_URLS:
        problems.append(f"網址有 {urls} 個，每輪上限是 {MAX_URLS} 個")
    if problems:
        raise ConfigError("\n".join(problems))
    return items


def load_config(path) -> dict:
    target = Path(path)
    try:
        return json.loads(target.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ConfigError(f"找不到設定檔：{target}（範本在技能的 assets/watch-patrol.template.json）")
    except json.JSONDecodeError as exc:
        raise ConfigError(f"設定檔不是合法的 JSON：{target}（{exc}）")


# ── 三種檢查 ──────────────────────────────────────────────

def result(ok: bool, detail: str, fingerprint: dict) -> dict:
    return {"status": "ok" if ok else "problem", "detail": detail, "fingerprint": fingerprint}


def check_file(item: dict, now: dt.datetime) -> dict:
    path = Path(os.path.expanduser(item["path"]))
    expect = item.get("expect", "present")
    try:
        info = os.stat(path)
    except (FileNotFoundError, NotADirectoryError):
        return result(expect != "present", "檔案不存在", {"exists": False})
    except OSError as exc:
        raise CheckFailed(f"看不到這個路徑：{exc.strerror or type(exc).__name__}")
    if expect == "absent":
        return result(False, "檔案出現了（設定是不該存在）", {"exists": True})
    is_dir = stat.S_ISDIR(info.st_mode)
    if not is_dir and not stat.S_ISREG(info.st_mode):
        # FIFO、裝置檔、socket 一打開就可能卡住或讀不完，所以完全不讀
        raise CheckFailed("不是一般檔案或資料夾（FIFO、裝置檔等），不支援、不讀")
    stamp = dt.datetime.fromtimestamp(info.st_mtime).replace(microsecond=0)
    fingerprint = {"exists": True}
    if is_dir:
        fingerprint["kind"] = "dir"
    else:
        fingerprint["size"] = info.st_size
        if item.get("track_hash", True) and info.st_size <= MAX_HASH_FILE:
            digest, left = hashlib.sha256(), MAX_HASH_FILE
            try:
                with path.open("rb") as handle:
                    while left > 0:
                        chunk = handle.read(min(1 << 20, left))
                        if not chunk:
                            break
                        digest.update(chunk)
                        left -= len(chunk)
            except OSError as exc:
                raise CheckFailed(f"讀不了檔案內容：{exc.strerror or type(exc).__name__}")
            fingerprint["hash"] = digest.hexdigest()[:16]
        else:
            fingerprint["mtime"] = stamp.isoformat()
    issues = []
    limit = item.get("max_age_hours")
    if limit is not None and (now - stamp).total_seconds() > limit * 3600:
        issues.append(f"超過 {limit:g} 小時沒更新（上次修改 {stamp.isoformat(sep=' ', timespec='minutes')}）")
    if not is_dir:
        if item.get("min_bytes") is not None and info.st_size < item["min_bytes"]:
            issues.append(f"大小 {info.st_size} 位元組，小於下限 {item['min_bytes']:g}")
        if item.get("max_bytes") is not None and info.st_size > item["max_bytes"]:
            issues.append(f"大小 {info.st_size} 位元組，大於上限 {item['max_bytes']:g}")
    return result(not issues, "；".join(issues) or "正常", fingerprint)


def clean_env() -> dict:
    """GIT_ 開頭的環境變數可以指定外部程式或另一份設定，全部拿掉再加上自己要的。"""
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    env.update(GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0", LC_ALL="C")
    return env


def harden_git(argv: list, env: dict, timeout: float) -> list:
    """在允許的 git 指令前面補上關掉外部程式的設定；status 另外把 repo 設定的內容過濾器逐個關掉。"""
    hardened = [argv[0]] + GIT_HARDEN
    if "status" in argv[3:]:
        listed = subprocess.run(hardened + argv[1:3] + ["config", "--name-only", "--get-regexp", r"^filter\..*\.(clean|smudge|process)$"],
                                shell=False, capture_output=True, timeout=timeout, stdin=subprocess.DEVNULL, env=env)
        for line in listed.stdout.decode("utf-8", "replace").splitlines():
            key = line.strip()
            if not key:
                continue
            if not FILTER_KEY_RE.fullmatch(key) or "=" in key:
                raise CheckFailed("這個 repo 設定了名稱特殊的內容過濾器，沒辦法安全關掉，所以不跑")
            hardened += ["-c", f"{key}="]
    return hardened + argv[1:]


def check_cmd(item: dict) -> dict:
    env = clean_env()
    try:
        argv = harden_git(item["argv"], env, item["timeout"]) if item["argv"][0] in GITS else item["argv"]
        done = subprocess.run(argv, shell=False, capture_output=True, timeout=item["timeout"],
                              stdin=subprocess.DEVNULL, env=env)
    except subprocess.TimeoutExpired:
        return result(False, f"超過 {item['timeout']:g} 秒沒跑完", {"exit": "timeout"})
    except OSError as exc:
        return result(False, f"跑不起來：{exc.strerror or exc}", {"exit": "error"})
    lines = sum(1 for line in done.stdout.splitlines() if line.strip())
    fingerprint = {"exit": done.returncode}
    if item.get("track_output", True):
        fingerprint.update(out=hashlib.sha256(done.stdout).hexdigest()[:16], lines=lines)
    expected = item.get("expect_exit", 0)
    if done.returncode != expected:
        return result(False, f"結束代碼 {done.returncode}（預期 {expected}）", fingerprint)
    return result(True, f"結束代碼 {done.returncode}，輸出 {lines} 行", fingerprint)


class _SameHostRedirects(urllib.request.HTTPRedirectHandler):
    """轉址只跟同一個主機；要去別的主機就停下來，當成這一項的狀況回報。"""

    def __init__(self, host: str, allow_local: bool):
        self.host, self.allow_local = host, allow_local

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        try:
            parts = check_url(newurl, self.allow_local)
        except ConfigError:
            raise urllib.error.URLError(f"轉址目標不被接受：{urlsplit(newurl).hostname}")
        if (parts.hostname or "").lower() != self.host:
            raise urllib.error.URLError(f"轉址到別的主機（{parts.hostname}），不跟過去")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _all_public(host: str, port: int) -> bool:
    infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    return bool(infos) and all(ipaddress.ip_address(info[4][0].split("%")[0]).is_global for info in infos)


def check_web(item: dict, allow_local: bool = False) -> dict:
    parts = check_url(item["url"], allow_local)
    host = (parts.hostname or "").lower()
    try:
        if not allow_local and not _all_public(host, parts.port or 443):
            return result(False, "主機名稱解析到內網或本機位址，不連線", {"status": "blocked"})
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), _SameHostRedirects(host, allow_local))
        request = urllib.request.Request(item["url"], method="GET", headers={"User-Agent": USER_AGENT})
        try:
            with opener.open(request, timeout=item["timeout"]) as response:
                status, body = response.status, response.read(MAX_BODY)
        except urllib.error.HTTPError as exc:
            status, body = exc.code, b""
            exc.close()
    except http.client.HTTPException as exc:
        return result(False, f"回應不是正常的 HTTP，或中途斷掉（{type(exc).__name__}）", {"status": "bad-response"})
    except (urllib.error.URLError, OSError, ValueError) as exc:
        reason = str(getattr(exc, "reason", exc))
        if reason.startswith("轉址"):
            return result(False, reason, {"status": "redirect-blocked"})
        return result(False, f"連不上：{reason}", {"status": "error"})
    fingerprint = {"status": status}
    if item.get("track_hash", True) and body:
        fingerprint["hash"] = hashlib.sha256(body).hexdigest()[:16]
    expected = item.get("expect_status", 200)
    if status != expected:
        return result(False, f"狀態碼 {status}（預期 {expected}）", fingerprint)
    return result(True, f"狀態碼 {status}", fingerprint)


# ── 比對、狀態與日報 ──────────────────────────────────────

CHANGE_WORDS = {"exists": "存在與否", "size": "大小", "hash": "內容", "mtime": "修改時間", "kind": "種類",
                "exit": "結束代碼", "out": "輸出內容", "lines": "輸出行數", "status": "狀態碼"}


def compare(previous, current: dict):
    """回傳（事件種類, 說明）或 None。problem、recovered、changed 是新狀況；failed 是檢查失敗；baseline 只記一筆。"""
    if current["status"] != "ok":
        same = previous is not None and previous["status"] == current["status"] and previous["detail"] == current["detail"]
        return None if same else (current["status"], current["detail"])
    if previous is None:
        return "baseline", "第一次記錄"
    if previous["status"] != "ok":
        return "recovered", f"恢復正常（先前：{previous['detail']}）"
    old, new = previous.get("fingerprint", {}), current["fingerprint"]
    changed = [CHANGE_WORDS.get(k, k) for k in sorted(set(old) | set(new)) if old.get(k) != new.get(k)]
    if changed:
        extra = f"，現在輸出 {new['lines']} 行" if "lines" in new else ""
        return "changed", f"{'、'.join(changed)}變了{extra}"
    return None


def data_dir_of(arg) -> Path:
    if arg:
        return Path(arg).expanduser()
    if os.environ.get("WATCH_PATROL_DATA"):
        return Path(os.environ["WATCH_PATROL_DATA"]).expanduser()
    base = os.environ.get("AGENT_DATA_HOME") or "~/.local/share/agent-tools"
    return Path(base).expanduser() / "watch-patrol"


def _state_ok(state) -> bool:
    if not isinstance(state, dict) or not isinstance(state.get("items"), dict) or not isinstance(state.get("days"), dict):
        return False
    for item in state["items"].values():
        if not isinstance(item, dict) or item.get("status") not in ("ok", "problem", "failed") \
                or not isinstance(item.get("detail"), str) or not isinstance(item.get("fingerprint"), dict):
            return False
    for rounds in state["days"].values():
        if not isinstance(rounds, list):
            return False
        for entry in rounds:
            if not isinstance(entry, dict) or not isinstance(entry.get("at"), str) or not isinstance(entry.get("events"), list) \
                    or not isinstance(entry.get("checked"), int):
                return False
            if not all(isinstance(e, dict) and e.get("kind") in LABEL and isinstance(e.get("id"), str)
                       and isinstance(e.get("text"), str) for e in entry["events"]):
                return False
    return True


def load_state(folder: Path, repair: bool = False, now: dt.datetime | None = None):
    """回傳（狀態, 說明）。讀不懂或形狀不對時：repair 為真就把壞檔改名留存、從空白重建；否則丟 ConfigError。"""
    path = folder / "state.json"
    fresh = {"schema": 1, "items": {}, "days": {}}
    if not path.is_file():
        return fresh, ""
    try:
        state = json.loads(path.read_bytes().decode("utf-8"))
    except (ValueError, OSError):
        state = None
    if _state_ok(state):
        return state, ""
    if not repair:
        raise ConfigError(f"state.json 讀不懂或形狀不對：{path}。跑一次 patrol.py run 會把它改名留存並重建基準")
    stamp = (now or dt.datetime.now()).strftime("%Y%m%d-%H%M%S")
    kept, serial = path.with_name(f"state.json.broken-{stamp}"), 2
    while kept.exists():
        kept, serial = path.with_name(f"state.json.broken-{stamp}-{serial}"), serial + 1
    path.rename(kept)
    return fresh, f"state.json 讀不懂或形狀不對，已改名成 {kept.name} 留存，這一輪從頭建立基準"


def write_atomic(path: Path, text: str) -> None:
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


LABEL = {"problem": "問題", "recovered": "恢復", "changed": "變了", "baseline": "首次", "removed": "移除",
         "failed": "檢查失敗", "reset": "重建"}
ATTENTION = ("problem", "recovered", "changed")
LOUD = ATTENTION + ("failed", "reset")


def render_day(state: dict, day: str) -> str:
    rounds = state["days"].get(day, [])
    out = [f"# 巡邏日報 {day}", "", "## 需要人或 Agent 看的", ""]
    top = [f"- [{LABEL[item['status']]}] {ident}：{item['detail']}（從 {item.get('since', '?')} 起）"
           for ident, item in sorted(state["items"].items()) if item["status"] != "ok"]
    top += [f"- [{LABEL[e['kind']]}] {e['id']}：{e['text']}（{r['at'][11:19]}）"
            for r in rounds for e in r["events"] if e["kind"] in ("changed", "recovered")]
    out += top or ["- 沒有"]
    out += ["", "## 各輪紀錄", ""]
    for r in rounds:
        loud = [e for e in r["events"] if e["kind"] in LOUD]
        quiet = len(r["events"]) - len(loud)
        tail = f"，{quiet} 項首次記錄或移除" if quiet else ""
        if not loud:
            out.append(f"- {r['at'][11:19]}　看了 {r['checked']} 項，沒有變化{tail}")
            continue
        failed = sum(1 for e in loud if e["kind"] == "failed")
        fail_tail = f"，{failed} 項檢查失敗" if failed else ""
        out.append(f"- {r['at'][11:19]}　看了 {r['checked']} 項，{sum(1 for e in loud if e['kind'] in ATTENTION)} 項有新狀況{fail_tail}{tail}")
        out += [f"  - [{LABEL[e['kind']]}] {e['id']}：{e['text']}" for e in loud]
    return "\n".join(out) + "\n"


def check_one(item: dict, now: dt.datetime, allow_local: bool) -> dict:
    """看一項。任何沒料到的錯都只算這一項「檢查失敗」，不讓整輪停下來。"""
    try:
        if item["type"] == "file":
            return check_file(item, now)
        if item["type"] == "command":
            return check_cmd(item)
        return check_web(item, allow_local)
    except CheckFailed as exc:
        return {"status": "failed", "detail": str(exc), "fingerprint": {}}
    except Exception as exc:  # noqa: BLE001 — 單項出錯不可以拖垮其他項
        return {"status": "failed", "detail": f"檢查時出錯（{type(exc).__name__}）", "fingerprint": {}}


def run_round(config: dict, folder: Path, now: dt.datetime | None = None, allow_local_for_tests: bool = False) -> dict:
    """跑一輪並寫檔。allow_local_for_tests 只給測試用（讓測試連 127.0.0.1 的假伺服器），命令列沒有這個開關。"""
    items = validate(config, allow_local_for_tests)
    now = (now or dt.datetime.now()).replace(microsecond=0)
    folder.mkdir(parents=True, exist_ok=True)
    lock = (folder / ".lock").open("a")
    try:
        if fcntl is not None:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                with (folder / "skipped.log").open("a", encoding="utf-8") as log:
                    log.write(f"{now.isoformat()} 另一輪正在跑，這一輪略過\n")
                return {"skipped": True, "checked": 0, "events": [], "attention": [], "failed": [], "report": None}
        return _round_locked(items, folder, now, allow_local_for_tests)
    finally:
        lock.close()


def _round_locked(items: list, folder: Path, now: dt.datetime, allow_local: bool) -> dict:
    state, note = load_state(folder, repair=True, now=now)
    stamp, day, events = now.isoformat(), now.date().isoformat(), []
    if note:
        events.append({"id": "state.json", "kind": "reset", "text": note})
    for item in items:
        current = check_one(item, now, allow_local)
        previous = state["items"].get(item["id"])
        if previous is not None and previous.get("type") != item["type"]:
            previous = None
        event = compare(previous, current)
        if event:
            events.append({"id": item["id"], "kind": event[0], "text": event[1]})
        same_trouble = previous is not None and previous["status"] != "ok" and previous["status"] == current["status"]
        current.update(type=item["type"], checked_at=stamp)
        if current["status"] != "ok":
            current["since"] = (previous.get("since") if same_trouble else None) or stamp[:19].replace("T", " ")
        state["items"][item["id"]] = current
    wanted = {item["id"] for item in items}
    for gone in sorted(set(state["items"]) - wanted):
        state["items"].pop(gone)
        events.append({"id": gone, "kind": "removed", "text": "已從設定移除，不再追蹤"})
    state["days"].setdefault(day, []).append({"at": stamp, "checked": len(items), "events": events})
    cutoff = (now.date() - dt.timedelta(days=KEEP_DAYS)).isoformat()
    state["days"] = {d: v for d, v in state["days"].items() if d >= cutoff}
    write_atomic(folder / "state.json", json.dumps(state, ensure_ascii=False, indent=1) + "\n")
    write_atomic(folder / f"{day}.md", render_day(state, day))
    return {"skipped": False, "checked": len(items), "events": events, "note": note,
            "attention": [e for e in events if e["kind"] in ATTENTION],
            "failed": [e for e in events if e["kind"] == "failed"], "report": folder / f"{day}.md"}


def report(folder: Path, days: int, today: dt.date | None = None) -> str:
    state, _ = load_state(folder)
    today = today or dt.date.today()
    first = (today - dt.timedelta(days=max(days, 1) - 1)).isoformat()
    picked = {d: v for d, v in sorted(state["days"].items()) if first <= d <= today.isoformat()}
    out = [f"# 巡邏彙整（{first} 至 {today.isoformat()}）", ""]
    count = lambda kinds: sum(1 for v in picked.values() for r in v for e in r["events"] if e["kind"] in kinds)  # noqa: E731
    out.append(f"- 共 {sum(len(v) for v in picked.values())} 輪，{count(ATTENTION)} 筆新狀況，{count(('failed',))} 筆檢查失敗")
    out += ["", "## 目前還沒解決的", ""]
    out += [f"- [{LABEL[item['status']]}] {ident}：{item['detail']}（從 {item.get('since', '?')} 起）"
            for ident, item in sorted(state["items"].items()) if item["status"] != "ok"] or ["- 沒有"]
    out += ["", "## 每天的新狀況", ""]
    for day, rounds in picked.items():
        loud = [(r, e) for r in rounds for e in r["events"] if e["kind"] in LOUD]
        if not loud:
            out.append(f"- {day}　{len(rounds)} 輪，沒有變化")
            continue
        out.append(f"- {day}　{len(rounds)} 輪")
        out += [f"  - {r['at'][11:19]} [{LABEL[e['kind']]}] {e['id']}：{e['text']}" for r, e in loud]
    if not picked:
        out.append("- 這段期間沒有紀錄")
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="不叫模型的定時巡邏：只把變了的寫進本機日報")
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("validate", "run"):
        p = sub.add_parser(name)
        p.add_argument("--config", help="設定檔；預設 knowledge/watch-patrol.json，或環境變數 WATCH_PATROL_CONFIG")
        if name == "run":
            p.add_argument("--data-dir", help="日報與 state.json 的資料夾")
    p_report = sub.add_parser("report")
    p_report.add_argument("--days", type=int, default=7)
    p_report.add_argument("--data-dir")
    args = parser.parse_args(argv)
    try:
        if args.cmd == "report":
            print(report(data_dir_of(args.data_dir), args.days), end="")
            return 0
        config = load_config(args.config or os.environ.get("WATCH_PATROL_CONFIG") or DEFAULT_CONFIG)
        if args.cmd == "validate":
            items = validate(config)
            kinds = [i["type"] for i in items]
            print(f"設定沒問題：{len(items)} 項（檔案 {kinds.count('file')}、指令 {kinds.count('command')}、網址 {kinds.count('url')}）")
            return 0
        outcome = run_round(config, data_dir_of(args.data_dir))
    except ConfigError as exc:
        print(f"設定錯誤：\n{exc}", file=sys.stderr)
        return 2
    if outcome["skipped"]:
        print("另一輪正在跑，這一輪略過（已記在 skipped.log）")
        return 0
    if outcome["note"]:
        print(f"[重建] {outcome['note']}")
    for event in outcome["attention"] + outcome["failed"]:
        print(f"[{LABEL[event['kind']]}] {event['id']}：{event['text']}")
    print(f"看了 {outcome['checked']} 項，{len(outcome['attention'])} 項有新狀況，{len(outcome['failed'])} 項檢查失敗；日報 {outcome['report']}")
    if outcome["failed"]:
        return 3
    return 1 if outcome["attention"] else 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_WATCH_PATROL_SCRIPTS_PATROL_PY_956EDC0551

# watch-patrol/tests/test_patrol.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/watch-patrol/tests/test_patrol.py")"
cat > "{{SYNC_ROOT}}/skills/watch-patrol/tests/test_patrol.py" <<'AGENT_LAZYPACK_WATCH_PATROL_TESTS_TEST_PATROL_PY_64CB3411BB'
"""patrol.py 的測試。執行：cd skills/watch-patrol && python3 -m unittest discover -s tests

網址的測試只連 127.0.0.1 上自己開的假伺服器，不連任何外部主機。
被拒絕的指令只當成文字交給檢查函式，不會被執行。
"""
import contextlib
import datetime as dt
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

SKILL = Path(__file__).resolve().parents[1]
T0 = dt.datetime(2027, 1, 5, 9, 0)
sys.path.insert(0, str(SKILL / "scripts"))
import patrol  # noqa: E402


def later(hours: float) -> dt.datetime:
    return T0 + dt.timedelta(hours=hours)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name).resolve()
        self.data = self.dir / "data"

    def tearDown(self):
        self.tmp.cleanup()

    def round(self, items, now=T0, scripts=(), local=False):
        return patrol.run_round({"items": items, "readonly_scripts": list(scripts)}, self.data, now=now,
                                allow_local_for_tests=local)

    def kinds(self, outcome):
        return [(e["id"], e["kind"]) for e in outcome["events"]]

    def cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = patrol.main([str(a) for a in argv])
        return code, out.getvalue(), err.getvalue()


class FileTests(Base):
    def setUp(self):
        super().setUp()
        self.file = self.dir / "note.md"
        self.file.write_text("第一版", encoding="utf-8")
        self.item = {"id": "note", "type": "file", "path": str(self.file)}

    def test_first_round_is_baseline_then_unchanged(self):
        first = self.round([self.item])
        self.assertEqual(self.kinds(first), [("note", "baseline")])
        self.assertEqual(first["attention"], [])
        self.assertEqual(self.round([self.item], later(1))["events"], [])

    def test_content_change_is_reported_once(self):
        self.round([self.item])
        self.file.write_text("第二版，內容不同", encoding="utf-8")
        outcome = self.round([self.item], later(1))
        self.assertEqual(self.kinds(outcome), [("note", "changed")])
        self.assertIn("內容", outcome["events"][0]["text"])
        self.assertEqual(self.round([self.item], later(2))["events"], [])

    def test_missing_file_is_a_problem_then_recovers(self):
        self.round([self.item])
        self.file.rename(self.dir / "moved.md")
        gone = self.round([self.item], later(1))
        self.assertEqual(self.kinds(gone), [("note", "problem")])
        self.assertEqual(self.round([self.item], later(2))["events"], [])  # 同一個問題不重複報
        (self.dir / "moved.md").rename(self.file)
        self.assertEqual(self.kinds(self.round([self.item], later(3))), [("note", "recovered")])

    def test_problem_on_first_round_counts(self):
        outcome = self.round([{"id": "nope", "type": "file", "path": str(self.dir / "nope.txt")}])
        self.assertEqual(self.kinds(outcome), [("nope", "problem")])
        self.assertEqual(len(outcome["attention"]), 1)

    def test_max_age_and_size_limits(self):
        old = (T0 - dt.timedelta(hours=30)).timestamp()
        os.utime(self.file, (old, old))
        fresh = dict(self.item, max_age_hours=48)
        stale = dict(self.item, max_age_hours=24)
        self.assertEqual(patrol.check_file(fresh, T0)["status"], "ok")
        got = patrol.check_file(stale, T0)
        self.assertEqual(got["status"], "problem")
        self.assertIn("超過 24 小時沒更新", got["detail"])
        self.assertIn("小於下限", patrol.check_file(dict(self.item, min_bytes=1000), T0)["detail"])
        self.assertIn("大於上限", patrol.check_file(dict(self.item, max_bytes=2), T0)["detail"])

    def test_stale_detail_is_stable_so_it_is_not_repeated(self):
        old = (T0 - dt.timedelta(hours=30)).timestamp()
        os.utime(self.file, (old, old))
        stale = dict(self.item, max_age_hours=24)
        self.assertEqual(self.kinds(self.round([stale])), [("note", "problem")])
        self.assertEqual(self.round([stale], later(5))["events"], [])

    def test_expect_absent_and_any(self):
        absent = dict(self.item, expect="absent")
        self.assertEqual(patrol.check_file(absent, T0)["status"], "problem")
        ghost = {"id": "g", "type": "file", "path": str(self.dir / "ghost"), "expect": "absent"}
        self.assertEqual(patrol.check_file(ghost, T0)["status"], "ok")
        maybe = {"id": "m", "type": "file", "path": str(self.dir / "maybe"), "expect": "any"}
        self.round([maybe])
        (self.dir / "maybe").write_text("x", encoding="utf-8")
        outcome = self.round([maybe], later(1))
        self.assertEqual(self.kinds(outcome), [("m", "changed")])
        self.assertIn("存在與否", outcome["events"][0]["text"])

    def test_without_hash_uses_size_and_mtime(self):
        item = dict(self.item, track_hash=False)
        got = patrol.check_file(item, T0)["fingerprint"]
        self.assertNotIn("hash", got)
        self.assertIn("mtime", got)

    def test_state_keeps_no_file_content(self):
        self.round([self.item])
        self.assertNotIn("第一版", (self.data / "state.json").read_text(encoding="utf-8"))

    def test_removed_item_is_dropped_quietly(self):
        self.round([self.item])
        outcome = self.round([], later(1))
        self.assertEqual(self.kinds(outcome), [("note", "removed")])
        self.assertEqual(outcome["attention"], [])


class CommandAllowlistTests(unittest.TestCase):
    """這裡的指令都只是文字，交給 check_command 判斷，不會被執行。"""

    REFUSED = [
        "git -C /tmp/repo status --porcelain | wc -l",
        "git -C /tmp/repo status --porcelain > /tmp/out.txt",
        "git -C /tmp/repo status --porcelain; rm -rf /tmp/x",
        "git -C /tmp/repo status --porcelain && echo hi",
        "git -C /tmp/repo status $(whoami)",
        "git -C /tmp/repo status `whoami`",
        "rm -rf /tmp/x",
        "sudo git -C /tmp/repo status --porcelain",
        "curl https://example.com/",
        "wget https://example.com/",
        "bash -c 'git status'",
        "sh /tmp/x.sh",
        "git -C /tmp/repo push",
        "git -C /tmp/repo clean --porcelain",
        "git -C /tmp/repo status",
        "git -C /tmp/repo status --porcelain --extra",
        "git status --porcelain",
        "git -C relative/repo status --porcelain",
        "git -C --exec-path=/tmp status --porcelain",
        "git -c core.pager=less -C /tmp/repo status --porcelain",
        "python3 -c 'print(1)'",
        "python3 -m http.server",
        "python3 /tmp/skills/x/scripts/not_listed.py",
        "python3 /tmp/skills/x/other/check_ok.py",
        "python3 /tmp/skills/x/scripts/check_ok.py -x",
        "python3 /tmp/skills/x/scripts/check_ok.py --mode=rm",
        "python3 /tmp/skills/x/scripts/check_ok.py curl",
        "/opt/tools/rm -C /tmp/repo status --porcelain",
        "ls -la",
        "echo hello",
        "cat /etc/passwd",
        "",
        "git -C '/tmp/repo status --porcelain",
    ]
    LISTED = ["/tmp/skills/x/scripts/check_ok.py", "/tmp/skills/x/other/check_ok.py"]

    def test_refused_commands(self):
        for command in self.REFUSED:
            with self.subTest(command=command), self.assertRaises(patrol.ConfigError):
                patrol.check_command(command, self.LISTED)

    def test_non_string_is_refused(self):
        for command in (None, ["git", "status"], 5):
            with self.assertRaises(patrol.ConfigError):
                patrol.check_command(command, self.LISTED)

    def test_allowed_shapes(self):
        self.assertEqual(patrol.check_command("git -C /tmp/repo status --porcelain", []),
                         ["git", "-C", "/tmp/repo", "status", "--porcelain"])
        self.assertEqual(patrol.check_command("git -C '/tmp/my repo' rev-parse HEAD", [])[2], "/tmp/my repo")
        self.assertEqual(patrol.check_command("git -C ~/repo status --porcelain", [])[2], os.path.expanduser("~/repo"))
        got = patrol.check_command("python3 /tmp/skills/x/scripts/check_ok.py --quiet --mode=fast /tmp/target", self.LISTED)
        self.assertEqual(got[2:], ["--quiet", "--mode=fast", "/tmp/target"])

    def test_words_inside_longer_names_are_not_confused(self):
        # 「platform」裡有 rm、「discuss」裡有 su：整個字比對，不是找子字串
        self.assertTrue(patrol.check_command("git -C /tmp/platform-discuss status --porcelain", []))
        # 路徑中間剛好有同名資料夾（系統暫存路徑常見兩個字母的資料夾）不算
        self.assertTrue(patrol.check_command("git -C /var/folders/sh/cp/T/repo status --porcelain", []))
        # 資料夾或檔案剛好叫這些名字也不算：路徑不會被當成程式執行
        for folder in ("/tmp/trash", "/Users/me/projects/uv", "/data/open", "~/cp"):
            self.assertTrue(patrol.check_command(f"git -C {folder} status --porcelain", []))
        self.assertTrue(patrol.check_command("python3 /tmp/skills/x/scripts/check_ok.py --out=/tmp/rm /x/curl", self.LISTED))


class CommandRunTests(Base):
    def setUp(self):
        super().setUp()
        self.repo = self.dir / "repo"
        self.repo.mkdir()
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True, capture_output=True)
        self.item = {"id": "repo", "type": "command", "command": f"git -C {self.repo} status --porcelain"}
        scripts = self.dir / "skills" / "demo" / "scripts"
        scripts.mkdir(parents=True)
        self.script = scripts / "check_flag.py"
        self.flag = self.dir / "flag.txt"
        self.script.write_text(
            "import sys, time\nfrom pathlib import Path\n"
            "text = Path(sys.argv[1]).read_text().strip()\n"
            "if text == 'slow':\n    time.sleep(5)\n"
            "sys.exit(int(text) if text.isdigit() else 0)\n", encoding="utf-8")

    def check_item(self, **extra):
        return dict({"id": "flag", "type": "command", "command": f"python3 {self.script} {self.flag}"}, **extra)

    def test_git_status_clean_then_dirty(self):
        first = self.round([self.item])
        self.assertEqual(self.kinds(first), [("repo", "baseline")])
        self.assertEqual(self.round([self.item], later(1))["events"], [])
        (self.repo / "new.txt").write_text("x", encoding="utf-8")
        outcome = self.round([self.item], later(2))
        self.assertEqual(self.kinds(outcome), [("repo", "changed")])
        self.assertIn("現在輸出 1 行", outcome["events"][0]["text"])
        self.assertNotIn("new.txt", (self.data / "state.json").read_text(encoding="utf-8"))  # 不存輸出內容

    def test_git_on_non_repo_is_a_problem(self):
        plain = self.dir / "plain"
        plain.mkdir()
        outcome = self.round([{"id": "plain", "type": "command", "command": f"git -C {plain} status --porcelain"}])
        self.assertEqual(self.kinds(outcome), [("plain", "problem")])
        self.assertIn("結束代碼", outcome["events"][0]["text"])

    def test_check_script_pass_fail_recover(self):
        self.flag.write_text("0", encoding="utf-8")
        scripts = [str(self.script)]
        self.assertEqual(self.round([self.check_item()], scripts=scripts)["attention"], [])
        self.flag.write_text("3", encoding="utf-8")
        failed = self.round([self.check_item()], later(1), scripts=scripts)
        self.assertEqual(self.kinds(failed), [("flag", "problem")])
        self.assertIn("結束代碼 3（預期 0）", failed["events"][0]["text"])
        self.flag.write_text("0", encoding="utf-8")
        self.assertEqual(self.kinds(self.round([self.check_item()], later(2), scripts=scripts)), [("flag", "recovered")])

    def test_expect_exit_other_than_zero(self):
        self.flag.write_text("3", encoding="utf-8")
        outcome = self.round([self.check_item(expect_exit=3)], scripts=[str(self.script)])
        self.assertEqual(outcome["attention"], [])

    def test_timeout_is_a_problem(self):
        self.flag.write_text("slow", encoding="utf-8")
        outcome = self.round([self.check_item(timeout=1)], scripts=[str(self.script)])
        self.assertEqual(self.kinds(outcome), [("flag", "problem")])
        self.assertIn("沒跑完", outcome["events"][0]["text"])

    def test_unlisted_script_is_a_config_error(self):
        self.flag.write_text("0", encoding="utf-8")
        with self.assertRaises(patrol.ConfigError):
            self.round([self.check_item()], scripts=[])

    def test_no_shell_is_involved(self):
        with mock.patch.object(patrol.subprocess, "run", wraps=subprocess.run) as spy:
            self.round([self.item])
        self.assertIs(spy.call_args.kwargs["shell"], False)
        self.assertIsInstance(spy.call_args.args[0], list)


class UrlRuleTests(unittest.TestCase):
    REFUSED = [
        "http://example.com/", "ftp://example.com/", "file:///etc/hosts", "example.com",
        "https://127.0.0.1/", "https://10.0.0.8/", "https://192.168.1.1/", "https://172.16.0.1/",
        "https://169.254.169.254/latest/", "https://[::1]/", "https://[fd00::1]/", "https://0.0.0.0/",
        "https://localhost/", "https://printer.local/", "https://nas.lan/", "https://svc.internal/",
        "https://user:pw@example.com/", "https://example.com:8443/", "https:///nohost", 5, None,  # secret-scan: allow (made-up test value)
    ]

    def test_refused_urls(self):
        for url in self.REFUSED:
            with self.subTest(url=url), self.assertRaises(patrol.ConfigError):
                patrol.check_url(url)

    def test_public_https_is_accepted(self):
        self.assertEqual(patrol.check_url("https://example.com/path?q=1").hostname, "example.com")
        self.assertEqual(patrol.check_url("https://example.com:443/").hostname, "example.com")

    def test_more_than_ten_urls_is_a_config_error(self):
        items = [{"id": f"u{i}", "type": "url", "url": f"https://example.com/{i}"} for i in range(11)]
        with self.assertRaises(patrol.ConfigError) as caught:
            patrol.validate({"items": items})
        self.assertIn("上限是 10", str(caught.exception))
        self.assertEqual(len(patrol.validate({"items": items[:10]})), 10)

    def test_name_resolving_to_private_address_is_not_contacted(self):
        fake = [(2, 1, 6, "", ("10.0.0.5", 443))]
        item = {"id": "u", "type": "url", "url": "https://intranet.example.com/", "timeout": 5}
        with mock.patch.object(patrol.socket, "getaddrinfo", return_value=fake), \
                mock.patch.object(patrol.urllib.request, "build_opener") as opener:
            got = patrol.check_web(item)
        self.assertEqual(got["status"], "problem")
        self.assertIn("內網", got["detail"])
        opener.assert_not_called()

    def test_mixed_public_and_private_answers_are_refused(self):
        fake = [(2, 1, 6, "", ("93.184.216.34", 443)), (2, 1, 6, "", ("127.0.0.1", 443))]
        with mock.patch.object(patrol.socket, "getaddrinfo", return_value=fake):
            self.assertFalse(patrol._all_public("mixed.example.com", 443))


class _Handler(BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802
        server = self.server
        server.hits.append((self.command, self.path, self.headers.get("User-Agent")))
        if self.path == "/hop-other":
            self.send_response(302)
            self.send_header("Location", server.other_url)
            self.end_headers()
            return
        if self.path == "/hop-same":
            self.send_response(302)
            self.send_header("Location", "/page")
            self.end_headers()
            return
        body = server.body.encode("utf-8")
        size = str(len(body))
        self.send_response(server.status)
        self.send_header("Content-Length", size)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def start_server():
    server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    server.hits, server.body, server.status, server.other_url = [], "hello", 200, ""
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


class UrlRunTests(Base):
    """只連 127.0.0.1 的假伺服器；要靠 allow_local_for_tests 這個測試專用開關才連得到。"""

    def setUp(self):
        super().setUp()
        self.server = start_server()
        self.other = start_server()
        self.addCleanup(self.server.shutdown)
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.other.shutdown)
        self.addCleanup(self.other.server_close)
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"
        self.server.other_url = f"http://localhost:{self.other.server_address[1]}/secret"

    def item(self, path="/page", **extra):
        return dict({"id": "web", "type": "url", "url": self.base + path, "timeout": 5}, **extra)

    def test_switch_is_off_by_default(self):
        with self.assertRaises(patrol.ConfigError):
            self.round([self.item()])
        cfg = self.dir / "cfg.json"
        cfg.write_text(json.dumps({"items": [self.item()]}), encoding="utf-8")
        code, _, err = self.cli("run", "--config", cfg, "--data-dir", self.data)
        self.assertEqual(code, 2)
        self.assertIn("https", err)
        self.assertEqual(self.server.hits, [])

    def test_cli_has_no_local_switch(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            patrol.main(["run", "--allow-local"])

    def test_ok_unchanged_then_body_change(self):
        self.assertEqual(self.kinds(self.round([self.item()], local=True)), [("web", "baseline")])
        self.assertEqual(self.round([self.item()], later(1), local=True)["events"], [])
        self.server.body = "changed body"
        outcome = self.round([self.item()], later(2), local=True)
        self.assertEqual(self.kinds(outcome), [("web", "changed")])
        self.assertIn("內容", outcome["events"][0]["text"])
        self.assertTrue(all(hit[0] == "GET" and hit[2] == "watch-patrol" for hit in self.server.hits))
        self.assertNotIn("changed body", (self.data / "state.json").read_text(encoding="utf-8"))

    def test_track_hash_false_ignores_body(self):
        self.round([self.item(track_hash=False)], local=True)
        self.server.body = "another"
        self.assertEqual(self.round([self.item(track_hash=False)], later(1), local=True)["events"], [])

    def test_error_status_is_a_problem_then_recovers(self):
        self.round([self.item()], local=True)
        self.server.status = 500
        failed = self.round([self.item()], later(1), local=True)
        self.assertEqual(self.kinds(failed), [("web", "problem")])
        self.assertIn("狀態碼 500（預期 200）", failed["events"][0]["text"])
        self.server.status = 200
        self.assertEqual(self.kinds(self.round([self.item()], later(2), local=True)), [("web", "recovered")])

    def test_redirect_to_another_host_is_not_followed(self):
        outcome = self.round([self.item("/hop-other")], local=True)
        self.assertEqual(self.kinds(outcome), [("web", "problem")])
        self.assertIn("轉址到別的主機（localhost）", outcome["events"][0]["text"])
        self.assertEqual(self.other.hits, [])  # 另一台完全沒被連到

    def test_redirect_on_same_host_is_followed(self):
        outcome = self.round([self.item("/hop-same")], local=True)
        self.assertEqual(outcome["attention"], [])
        self.assertEqual([hit[1] for hit in self.server.hits], ["/hop-same", "/page"])

    def test_connection_refused_is_a_problem(self):
        port = self.other.server_address[1]
        self.other.shutdown()
        self.other.server_close()
        outcome = self.round([{"id": "down", "type": "url", "url": f"http://127.0.0.1:{port}/", "timeout": 3}], local=True)
        self.assertEqual(self.kinds(outcome), [("down", "problem")])
        self.assertIn("連不上", outcome["events"][0]["text"])


class ConfigAndReportTests(Base):
    def write_cfg(self, config):
        path = self.dir / "cfg.json"
        path.write_text(json.dumps(config, ensure_ascii=False), encoding="utf-8")
        return path

    def test_template_is_valid(self):
        template = json.loads((SKILL / "assets" / "watch-patrol.template.json").read_text(encoding="utf-8"))
        kinds = [i["type"] for i in patrol.validate(template)]
        self.assertEqual((kinds.count("file"), kinds.count("command"), kinds.count("url")), (2, 3, 1))

    def test_config_errors_are_all_listed(self):
        bad = {"items": [{"id": "a b", "type": "file", "path": "/x"}, {"id": "ok", "type": "file", "path": "rel/x"},
                         {"id": "ok", "type": "file", "path": "/x"}, {"id": "t", "type": "mail"},
                         {"id": "k", "type": "file", "path": "/x", "pathh": 1}, {"id": "c", "type": "command", "command": "ls"},
                         {"id": "to", "type": "url", "url": "https://example.com/", "timeout": 600}]}
        with self.assertRaises(patrol.ConfigError) as caught:
            patrol.validate(bad)
        self.assertEqual(len(str(caught.exception).splitlines()), 7)
        for config in ([], {"items": "x"}, {"items": [], "readonly_scripts": "x"}):
            with self.assertRaises(patrol.ConfigError):
                patrol.validate(config)

    def test_cli_exit_codes_and_daily_report(self):
        note = self.dir / "a.txt"
        note.write_text("1", encoding="utf-8")
        cfg = self.write_cfg({"items": [{"id": "a", "type": "file", "path": str(note)},
                                        {"id": "b", "type": "file", "path": str(self.dir / "missing.txt")}]})
        self.assertEqual(self.cli("validate", "--config", cfg)[0], 0)
        code, out, _ = self.cli("run", "--config", cfg, "--data-dir", self.data)
        self.assertEqual(code, 1)  # b 不存在
        self.assertIn("[問題] b：檔案不存在", out)
        code, out, _ = self.cli("run", "--config", cfg, "--data-dir", self.data)
        self.assertEqual(code, 0)  # 同一個問題沒有變，不算新狀況
        self.assertIn("0 項有新狀況", out)
        note.write_text("22", encoding="utf-8")
        self.assertEqual(self.cli("run", "--config", cfg, "--data-dir", self.data)[0], 1)
        day = dt.date.today().isoformat()
        text = (self.data / f"{day}.md").read_text(encoding="utf-8")
        head = text.split("## 各輪紀錄")[0]
        self.assertTrue(text.startswith(f"# 巡邏日報 {day}\n\n## 需要人或 Agent 看的\n"))
        self.assertIn("- [問題] b：檔案不存在", head)       # 還沒解決的一直留在最上面
        self.assertIn("- [變了] a：", head)
        rounds = text.split("## 各輪紀錄")[1].strip().splitlines()
        self.assertEqual(len([ln for ln in rounds if ln.startswith("- ")]), 3)
        self.assertTrue(any("沒有變化" in ln for ln in rounds))      # 沒變的那一輪只有一行
        code, out, _ = self.cli("report", "--days", 3, "--data-dir", self.data)
        self.assertEqual(code, 0)
        self.assertIn("共 3 輪，2 筆新狀況", out)
        self.assertIn("- [問題] b：檔案不存在", out)

    def test_config_error_exit_code(self):
        self.assertEqual(self.cli("validate", "--config", self.dir / "none.json")[0], 2)
        broken = self.dir / "broken.json"
        broken.write_text("{not json", encoding="utf-8")
        self.assertEqual(self.cli("run", "--config", broken, "--data-dir", self.data)[0], 2)
        cfg = self.write_cfg({"items": [{"id": "x", "type": "command", "command": "git -C /tmp/r status --porcelain | wc -l"}]})
        code, _, err = self.cli("run", "--config", cfg, "--data-dir", self.data)
        self.assertEqual(code, 2)
        self.assertIn("不執行", err)
        self.assertFalse(self.data.exists())  # 設定錯誤時什麼都不寫

    def test_damaged_state_is_kept_under_another_name_and_rebuilt(self):
        note = self.dir / "a.txt"
        note.write_text("1", encoding="utf-8")
        cfg = self.write_cfg({"items": [{"id": "a", "type": "file", "path": str(note)}]})
        today = dt.date.today().isoformat()
        damaged = [b'{"schema": 1, "items": {"f": {"sta', b"", b"[]", b"null", b"\xff\xfe{}", b'{"items": [], "days": {}}',
                   b'{"items": {"f": {"type": "file"}}, "days": {}}', b'{"items": {}, "days": []}',
                   json.dumps({"items": {}, "days": {today: [{"x": 1}]}}).encode(),
                   json.dumps({"items": {}, "days": {today: [{"at": "t", "checked": 1, "events": [{"kind": "boom"}]}]}}).encode()]
        for idx, content in enumerate(damaged):
            with self.subTest(content=content[:30]):
                folder = self.dir / f"data{idx}"
                folder.mkdir()
                (folder / "state.json").write_bytes(content)
                code, out, err = self.cli("run", "--config", cfg, "--data-dir", folder)
                self.assertEqual(code, 0, out + err)
                self.assertNotIn("Traceback", err)
                self.assertIn("[重建] state.json 讀不懂或形狀不對", out)
                kept = [p for p in folder.iterdir() if p.name.startswith("state.json.broken-")]
                self.assertEqual(len(kept), 1)
                self.assertEqual(kept[0].read_bytes(), content)  # 壞檔原樣留著
                self.assertIn("a", json.loads((folder / "state.json").read_text("utf-8"))["items"])
                self.assertIn("[重建]", (folder / f"{today}.md").read_text("utf-8"))
                self.assertEqual(self.cli("run", "--config", cfg, "--data-dir", folder)[0], 0)  # 重建後正常

    def test_report_does_not_touch_a_damaged_state(self):
        self.data.mkdir()
        (self.data / "state.json").write_text("{broken", encoding="utf-8")
        code, _, err = self.cli("report", "--data-dir", self.data)
        self.assertEqual(code, 2)
        self.assertNotIn("Traceback", err)
        self.assertEqual(sorted(p.name for p in self.data.iterdir()), ["state.json"])

    def test_rounds_in_the_same_minute_can_be_told_apart(self):
        note = self.dir / "a.txt"
        note.write_text("1", encoding="utf-8")
        item = [{"id": "a", "type": "file", "path": str(note)}]
        self.round(item, T0.replace(second=5))
        note.write_text("22", encoding="utf-8")
        self.round(item, T0.replace(second=41))
        note.rename(self.dir / "moved.txt")
        self.round(item, T0.replace(second=58))
        text = (self.data / f"{T0.date().isoformat()}.md").read_text("utf-8")
        for stamp in ("- 09:00:05　", "- 09:00:41　", "- 09:00:58　", "（09:00:41）", "從 2027-01-05 09:00:58 起"):
            self.assertIn(stamp, text)
        self.assertIn("09:00:41 [變了] a", patrol.report(self.data, 1, T0.date()))

    def test_report_with_no_data(self):
        code, out, _ = self.cli("report", "--data-dir", self.data)
        self.assertEqual(code, 0)
        self.assertIn("這段期間沒有紀錄", out)

    def test_old_days_are_pruned_from_state(self):
        self.round([], T0)
        self.round([], T0 + dt.timedelta(days=patrol.KEEP_DAYS + 1))
        kept = list(json.loads((self.data / "state.json").read_text("utf-8"))["days"])
        self.assertEqual(kept, [(T0 + dt.timedelta(days=patrol.KEEP_DAYS + 1)).date().isoformat()])
        self.assertTrue((self.data / f"{T0.date().isoformat()}.md").is_file())  # 舊日報檔不會被刪

    def test_data_dir_resolution(self):
        with mock.patch.dict(os.environ, {"AGENT_DATA_HOME": "/tmp/agent-home"}, clear=False):
            os.environ.pop("WATCH_PATROL_DATA", None)
            self.assertEqual(patrol.data_dir_of(None), Path("/tmp/agent-home/watch-patrol"))
            self.assertEqual(patrol.data_dir_of("/tmp/x"), Path("/tmp/x"))


class PerItemFailureTests(Base):
    """審查中 5：一項出錯只算那一項檢查失敗，其他項照看、照記；結束代碼 3。"""

    def setUp(self):
        super().setUp()
        self.good = self.dir / "good.txt"
        self.good.write_text("ok", encoding="utf-8")
        self.secret = self.dir / "locked.txt"
        self.secret.write_text("x", encoding="utf-8")
        self.items = [{"id": "locked", "type": "file", "path": str(self.secret)},
                      {"id": "good", "type": "file", "path": str(self.good)}]

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root 讀得到任何檔")
    def test_unreadable_file_fails_alone_and_exit_code_is_3(self):
        cfg = self.dir / "cfg.json"
        cfg.write_text(json.dumps({"items": self.items}), encoding="utf-8")
        os.chmod(self.secret, 0)
        try:
            code, out, err = self.cli("run", "--config", cfg, "--data-dir", self.data)
            again = self.cli("run", "--config", cfg, "--data-dir", self.data)[0]
        finally:
            os.chmod(self.secret, 0o600)
        self.assertEqual(code, 3, out + err)
        self.assertNotIn("Traceback", err)
        self.assertIn("[檢查失敗] locked：讀不了檔案內容", out)
        self.assertIn("1 項檢查失敗", out)
        state = json.loads((self.data / "state.json").read_text("utf-8"))
        self.assertEqual((state["items"]["locked"]["status"], state["items"]["good"]["status"]), ("failed", "ok"))
        day = (self.data / f"{dt.date.today().isoformat()}.md").read_text("utf-8")
        self.assertIn("- [檢查失敗] locked：", day.split("## 各輪紀錄")[0])
        self.assertEqual(again, 0)  # 同一個失敗不重複報
        code, out, _ = self.cli("run", "--config", cfg, "--data-dir", self.data)
        self.assertEqual(code, 1)
        self.assertIn("[恢復] locked", out)
        code, out, _ = self.cli("report", "--data-dir", self.data)
        self.assertIn("1 筆檢查失敗", out)

    def test_failure_and_new_situation_in_one_round_reports_both(self):
        self.round(self.items)
        self.good.write_text("changed!", encoding="utf-8")
        with mock.patch.object(patrol, "check_file", side_effect=[RuntimeError("boom 機密內容"), patrol.check_file(self.items[1], T0)]):
            outcome = self.round(self.items, later(1))
        self.assertEqual(self.kinds(outcome), [("locked", "failed"), ("good", "changed")])
        self.assertEqual(outcome["events"][0]["text"], "檢查時出錯（RuntimeError）")  # 不把例外內容寫進日報
        self.assertEqual((len(outcome["attention"]), len(outcome["failed"])), (1, 1))

    def test_fifo_and_device_are_not_opened(self):
        fifo = self.dir / "pipe"
        os.mkfifo(fifo)
        done = []
        worker = threading.Thread(target=lambda: done.append(self.round(
            [{"id": "pipe", "type": "file", "path": str(fifo)}, {"id": "zero", "type": "file", "path": "/dev/zero"}] + self.items[1:])),
            daemon=True)
        worker.start()
        worker.join(10)
        self.assertTrue(done, "檢查卡住了")
        self.assertEqual(self.kinds(done[0]), [("pipe", "failed"), ("zero", "failed"), ("good", "baseline")])
        self.assertIn("不支援", done[0]["events"][0]["text"])

    def test_symlink_to_fifo_is_not_opened_either(self):
        fifo = self.dir / "pipe"
        os.mkfifo(fifo)
        link = self.dir / "link"
        os.symlink(fifo, link)
        with self.assertRaises(patrol.CheckFailed):
            patrol.check_file({"id": "l", "type": "file", "path": str(link)}, T0)

    def test_files_over_the_size_limit_are_not_read(self):
        with mock.patch.object(patrol, "MAX_HASH_FILE", 4):
            self.good.write_text("12345", "utf-8")
            self.assertNotIn("hash", patrol.check_file(dict(self.items[1]), T0)["fingerprint"])
            self.good.write_text("1234", "utf-8")
            self.assertIn("hash", patrol.check_file(dict(self.items[1]), T0)["fingerprint"])


class BadServerTests(Base):
    def setUp(self):
        super().setUp()

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                if self.path == "/garbage":
                    self.wfile.write(b"NOT HTTP AT ALL\r\n\r\n")
                    return
                # 宣稱有一千個位元組，實際只給三個就斷線
                self.wfile.write(b"HTTP/1.0 200 OK\r\nContent-Length: 1000\r\n\r\nabc")

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"

    def test_garbage_and_truncated_replies_are_problems_not_crashes(self):
        outcome = self.round([{"id": "g", "type": "url", "url": self.base + "/garbage", "timeout": 3},
                              {"id": "s", "type": "url", "url": self.base + "/short", "timeout": 3}], local=True)
        self.assertEqual(self.kinds(outcome), [("g", "problem"), ("s", "baseline")])  # 內容不足的回應照收到的部分算雜湊
        self.assertIn("不是正常的 HTTP", outcome["events"][0]["text"])
        self.assertTrue((self.data / "state.json").is_file())

    def test_url_with_space_or_control_character_is_a_config_error(self):
        for url in (self.base + "/a b", "https://example.com/a b", "https://example.com/\x00", "https://exa\tmple.com/", "https://例子.example/"):
            with self.subTest(url=url), self.assertRaises(patrol.ConfigError):
                patrol.check_url(url, allow_local=True)


class GitHardeningTests(Base):
    """審查中 6：被看的 repo 的設定不可以讓巡邏去執行外部程式。"""

    def setUp(self):
        super().setUp()
        self.repo = self.dir / "repo"
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True, capture_output=True)
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")
        (self.repo / ".gitattributes").write_text("*.txt filter=mark\n", encoding="utf-8")
        (self.repo / "a.txt").write_text("one\n", encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "x")
        self.ran = self.dir / "ran.marker"
        self.tool = self.dir / "tool.sh"      # 當成檔案系統監看程式：只留記號，不讀輸入
        self.tool.write_text(f'#!/bin/sh\necho ran >> "{self.ran}"\n', encoding="utf-8")
        self.filter = self.dir / "filter.sh"  # 當成內容過濾器：留記號，再把內容原樣交回去
        self.filter.write_text(f'#!/bin/sh\necho ran >> "{self.ran}"\ncat\n', encoding="utf-8")
        os.chmod(self.tool, 0o755)
        os.chmod(self.filter, 0o755)
        self.item = {"id": "r", "type": "command", "command": f"git -C {self.repo} status --porcelain"}

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.repo), *args], check=True, capture_output=True, text=True,
                              stdin=subprocess.DEVNULL, timeout=30)

    def dirty_same_size(self, text):
        stamp = (self.repo / "a.txt").stat().st_mtime + 5
        (self.repo / "a.txt").write_text(text, encoding="utf-8")  # 大小一樣、時間不同：git 得重新讀內容才知道有沒有變
        os.utime(self.repo / "a.txt", (stamp, stamp))

    def test_plain_git_would_run_the_configured_programs(self):
        # 對照組：不加保護時外部程式真的會被執行，下面兩個測試才有意義
        self.git("config", "core.fsmonitor", str(self.tool))
        subprocess.run(["git", "-C", str(self.repo), "status", "--porcelain"], capture_output=True, stdin=subprocess.DEVNULL, timeout=30)
        self.assertTrue(self.ran.exists())
        self.ran.rename(self.dir / "ran.first")
        self.git("config", "--unset", "core.fsmonitor")
        self.git("config", "filter.mark.clean", str(self.filter))
        self.dirty_same_size("two\n")
        subprocess.run(["git", "-C", str(self.repo), "status", "--porcelain"], capture_output=True, stdin=subprocess.DEVNULL, timeout=30)
        self.assertTrue(self.ran.exists())

    def test_fsmonitor_program_is_not_run(self):
        self.git("config", "core.fsmonitor", str(self.tool))
        self.dirty_same_size("two\n")
        outcome = self.round([self.item])
        self.assertFalse(self.ran.exists())
        self.assertEqual(outcome["attention"], [])
        self.assertEqual(json.loads((self.data / "state.json").read_text("utf-8"))["items"]["r"]["fingerprint"]["lines"], 1)

    def test_content_filter_program_is_not_run(self):
        self.git("config", "filter.mark.clean", str(self.filter))
        self.git("config", "filter.mark.smudge", str(self.filter))
        self.dirty_same_size("six\n")
        self.round([self.item])
        self.assertFalse(self.ran.exists())

    def test_git_environment_variables_are_dropped(self):
        planted = {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "core.fsmonitor", "GIT_CONFIG_VALUE_0": str(self.tool),
                   "GIT_EXTERNAL_DIFF": str(self.tool), "GIT_SSH_COMMAND": str(self.tool), "GIT_DIR": "/nonexistent"}
        with mock.patch.dict(os.environ, planted):
            env = patrol.clean_env()
            self.dirty_same_size("ten\n")
            outcome = self.round([self.item])
        self.assertEqual([k for k in env if k.startswith("GIT_")], ["GIT_OPTIONAL_LOCKS", "GIT_TERMINAL_PROMPT"])
        self.assertFalse(self.ran.exists())
        self.assertEqual(self.kinds(outcome), [("r", "baseline")])  # GIT_DIR 被拿掉，看的還是設定裡那個 repo

    def test_hardening_options_come_before_the_user_part(self):
        argv = patrol.harden_git(patrol.check_command(f"git -C {self.repo} rev-parse HEAD", []), patrol.clean_env(), 10)
        self.assertEqual(argv[:5], ["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null"])
        self.assertEqual(argv[5:], ["-C", str(self.repo), "rev-parse", "HEAD"])


class ScriptLinkTests(Base):
    def test_symlinked_script_is_refused_but_real_path_under_a_linked_folder_is_fine(self):
        real = self.dir / "elsewhere" / "scripts"
        real.mkdir(parents=True)
        (real / "real.py").write_text("print(1)\n", encoding="utf-8")
        scripts = self.dir / "skill" / "scripts"
        scripts.mkdir(parents=True)
        link = scripts / "link.py"
        os.symlink(real / "real.py", link)
        with self.assertRaises(patrol.ConfigError) as caught:
            patrol.check_command(f"python3 {link}", [str(link)])
        self.assertIn("符號連結", str(caught.exception))
        alias = self.dir / "alias"
        os.symlink(self.dir / "elsewhere", alias)  # 整個資料夾是連結（技能入口就是這樣）可以
        got = patrol.check_command(f"python3 {alias}/scripts/real.py", [str(real / "real.py")])
        self.assertEqual(got[1], str((real / "real.py").resolve()))


class LockTests(Base):
    """審查中 7：同一個資料夾同時只跑一輪。"""

    def setUp(self):
        super().setUp()
        self.note = self.dir / "a.txt"
        self.note.write_text("1", encoding="utf-8")
        self.cfg = self.dir / "cfg.json"
        self.cfg.write_text(json.dumps({"items": [{"id": "a", "type": "file", "path": str(self.note)}]}), encoding="utf-8")

    def test_second_round_steps_aside_quietly(self):
        import fcntl
        self.data.mkdir()
        with (self.data / ".lock").open("a") as held:
            fcntl.flock(held, fcntl.LOCK_EX)
            code, out, err = self.cli("run", "--config", self.cfg, "--data-dir", self.data)
        self.assertEqual(code, 0, err)
        self.assertIn("這一輪略過", out)
        self.assertFalse((self.data / "state.json").exists())
        self.assertEqual(len((self.data / "skipped.log").read_text("utf-8").splitlines()), 1)
        self.assertEqual(self.cli("run", "--config", self.cfg, "--data-dir", self.data)[0], 0)  # 鎖放掉之後照常
        self.assertTrue((self.data / "state.json").is_file())

    def test_many_rounds_at_once_lose_nothing(self):
        script = str(SKILL / "scripts" / "patrol.py")
        procs = [subprocess.Popen([sys.executable, "-B", script, "run", "--config", str(self.cfg), "--data-dir", str(self.data)],
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for _ in range(10)]
        results = [(p.communicate(), p.returncode) for p in procs]
        self.assertEqual(sorted(r[1] for r in results), [0] * 10, [r[0][1][-200:] for r in results if r[1]])
        self.assertFalse(any("Traceback" in r[0][1] for r in results))
        state = json.loads((self.data / "state.json").read_text("utf-8"))
        recorded = sum(len(v) for v in state["days"].values())
        skipped = len((self.data / "skipped.log").read_text("utf-8").splitlines()) if (self.data / "skipped.log").exists() else 0
        self.assertEqual(recorded + skipped, 10)  # 每一輪不是記進狀態，就是記了一行略過
        self.assertGreaterEqual(recorded, 1)
        self.assertEqual([p.name for p in self.data.iterdir() if p.name.endswith(".tmp")], [])


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_WATCH_PATROL_TESTS_TEST_PATROL_PY_64CB3411BB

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
  printf '%s\n' "watch-patrol：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "watch-patrol：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "watch-patrol：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "watch-patrol：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/watch-patrol/SKILL.md" && echo "watch-patrol installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
