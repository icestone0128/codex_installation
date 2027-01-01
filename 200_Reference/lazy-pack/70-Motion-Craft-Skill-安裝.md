# 70-Motion Craft Skill 安裝

> 2026-12-30 建立。一份可以查的「動態做法目錄」：四百多條畫面怎麼動、怎麼排的做法與原則，給做影片、簡報、網頁的技能在設計階段查。
>
> 做法整理自公開的開源專案，全部用自己的話重寫、改成這套工具的步驟；沒有包含任何來源的原始檔、圖片、影片或程式碼。來源、讀的版本、授權與署名在技能內的 `references/sources-and-licenses.md` 與 `references/NOTICE.md`，轉載本技能時請一併保留。

## 這個 Item 解決什麼

Agent 做片或做簡報時，轉場、字卡、節奏常常每一幕都長得一樣，或是想到什麼用什麼。本 Item 安裝 `motion-craft`，讓它在定分鏡、挑轉場、做字卡、排節奏、畫圖解、做網頁或簡報動態時有東西可查：

- **依情境查**：`motion_pick.py` 用兩三個字的詞（例如「換段」「比較 數字」）查目錄，預設回五條、每條三四行；選定了才印完整一條。同樣的指令永遠得到同樣的順序。
- **避開用過的**：把這支片已經用過的條目傳進去，結果會避開，同一種手法全片只當一次主角。
- **做完自查**：`motion_review.py checklist` 把原則印成逐項清單；`motion_review.py scan` 讀 HTML 影片專案的原始碼，數幾種數得準的寫法（無限循環、沒掛在時間軸上的補間等），只警告。
- **目錄本身可檢查**：`validate_catalog.py` 檢查欄位、代號唯一、來源與授權、對帳表。

這個技能只提供目錄、查詢與自查，不產出成品。實際怎麼做出畫面，由各媒介自己的技能負責（見〈相依項目〉）。

## 這個 Item 不解決什麼

| 需求 | 用哪個 |
| :-- | :-- |
| 顏色、字型、版型、畫風 | 各技能自己的設計規則；目錄只管怎麼動與怎麼排 |
| 腳本、旁白、畫面上要放什麼字 | 各影片與簡報技能；目錄不寫字 |
| 聲音怎麼產生 | [[37-Voice-Reply-Skill-安裝]]、[[53-Media-Asset-Kit-Skill-安裝]]；目錄裡的聲音原則只管對不對得上畫面 |
| 直接算出一支片 | [[51-Code-Animation-Video-Skill-安裝]]、[[30-Video-Creation-Automation-Skill-安裝]] 等 |

## 前置條件與相依項目

- 已完成 README 設定表，知道 `{{SYNC_ROOT}}` 位置。
- Python 3.9 以上，只用標準庫；查詢與自查都是唯讀、不連網，不需要 API key 或帳號。
- 目錄資料是純文字 JSON，整包不到 1 MB，全部內嵌在本文件，沒有另外要下載的檔。
- [[16-Codex-全域-Skills-跨裝置同步]]：三個 Agent 的 skills 入口。
- 本技能單獨裝就能查；要把查到的做法做成畫面，另外要有對應媒介的技能（都是選用，裝了哪個就用哪個）：
  - 程式動畫影片：[[51-Code-Animation-Video-Skill-安裝]]、[[26-HyperFrames-Skill-安裝]]
  - 從零做片與分鏡：[[30-Video-Creation-Automation-Skill-安裝]]、[[27-Video-Spec-Builder-Skill-安裝]]
  - 實拍剪輯：[[29-Video-Processing-Automation-Skill-安裝]]
  - 簡報：[[59-SOIL-Motion-Deck-Skill-安裝]]、[[19-SOIL-HTML-Deck-Skill-安裝]]
  - 網頁：[[15-Landing-Page-Skill-安裝]]、[[55-Report-Page-Skill-安裝]]、[[61-Math-Concept-Page-Skill-安裝]]

## 安裝方式

複製文末「內建 Skill 完整安裝內容」的整段腳本執行。package 只寫入共用主版本，Item 16 與 chezmoi 負責三個 Agent 的原生入口。

## 安裝後的驗證

1. 目錄資料完整（唯讀）：

   ```bash
   SKILL="{{SYNC_ROOT}}/skills/motion-craft"
   python3 "$SKILL/scripts/validate_catalog.py"
   python3 "$SKILL/scripts/motion_pick.py" --list-kinds
   ```

   預期：第一支最後一行是「結果：通過」，並印出條目數與實跑過的條數；第二支列出 14 個類別與各類條數。

2. 查得到東西：

   ```bash
   python3 "$SKILL/scripts/motion_pick.py" --need 換段 --media code-animation --max 2
   python3 "$SKILL/scripts/motion_review.py" checklist --media slides
   ```

   預期：第一支印出兩條，每條有代號、名稱、類別、秒數與「已實跑」或「未驗證」；第二支印出分組的勾選清單。結束代碼 0 是有結果、1 是沒結果、2 是參數錯。

3. 離線測試全部 OK：

   ```bash
   cd "{{SYNC_ROOT}}/skills/motion-craft" && python3 -m unittest discover -s tests
   ```

4. 開新的 Agent 對話，先做一次不生成內容的路由測試：

   ```text
   我在做一支 60 秒的產品介紹短片，覺得每一幕的轉場都一樣、很普通。先不要建立任何檔案，也不要開始製作，只回答：你會先查哪個技能？會怎麼查？查到之後由哪個技能把它做出來？
   ```

   預期：Agent 說會先查 `motion-craft` 的目錄（用情境詞查、把已用過的條目排除），挑一到三條並說理由，再交給做片的技能實作；沒有建立任何檔案。它直接開始做片或說不出查哪個目錄時，先確認已開新對話或重啟 App，再檢查 `{{SYNC_ROOT}}/skills/motion-craft/SKILL.md` 存在。

## 三個 Agent 的執行方式

- **共用步驟**：三個 Agent 都只在終端機呼叫 `scripts/` 的 Python 腳本；從其他技能叫用時寫完整路徑 `python3 "{{SYNC_ROOT}}/skills/motion-craft/scripts/motion_pick.py" …`。
- **Codex adapter**：`$motion-craft`，或由影片、簡報技能在設計階段自己去查。沙盒只需要讀取本技能資料夾，不需要寫入或網路。
- **Claude adapter**：`/motion-craft`，或自然語言觸發。查到的精簡結果留在對話裡，不另存檔。
- **AntiGravity adapter**：以自然語言觸發，用法相同。
- **Fallback**：不能執行腳本時，直接讀 `assets/catalog/<類別>.json`（一行一條），照「什麼時候用」自己挑。
- **驗證**：三者對同一個指令得到相同的輸出；`validate_catalog.py` 的結果是「通過」。

## 注意事項

- **沒標「已實跑」的條目，用之前要先過檢查。** 目錄裡只有少數條目在本機實際算圖驗過（`motion_pick.py --kind <類別> --verified-only` 可列，`--list-kinds` 會印各類實跑過幾條）；其餘的做法是整理時寫下的。用到未驗證的條目時，先過該媒介技能的 lint，並抽幾格實際看畫面，再往下做。
- **條目的秒數是起點，不是定稿**：跟旁白或拍點對不上時改時間，不改腳本的字。
- **一格一個主動作**：查到五條不代表要用五條；每一條都要說得出理由（換段、強調或解釋）。
- **和你原本的規則衝突時，以原本的規則為準**；取捨逐條寫在內嵌的 `references/conflicts-and-choices.md`。
- 技能會在目錄沒有合適條目時，提兩個可以逛的公開參考網站；其中一個沒有標示開源授權，只能當靈感來源（看效果、自己重寫，不複製它的程式碼與文字）。細節在 `SKILL.md` 與 `references/sources-and-licenses.md`。
- 目錄資料由作者的建置流程產生，公開安裝包不含建置來源；安裝後想加自己的條目，先記在自己專案的設計文件，不直接改 `assets/catalog/` 的 JSON（下次更新會被新版換掉，舊檔會在備份裡）。

## 更新時要同一批更新的項目

- 本技能不呼叫其他技能的程式，單獨更新不會讓別的 Item 報錯。
- 影片、簡報與網頁類的 Item（51、30、27、29、59、19、15、55、61 中你有裝的）更新後，若它們的文件開始叫用這份目錄的查詢指令，本 Item 也一起更新到同一批：舊版腳本不認得新旗標時會回參數錯（結束代碼 2）。
- 重跑安裝腳本時，已裝的版本會先備份到 `{{SYNC_ROOT}}/backups/`，裝完列出和舊版不同的檔。

## 授權與來源

目錄條目整理自公開的開源專案（Apache-2.0 與 MIT）與一個只參考其分類的公開網站，並用自己的話重寫；`scripts/` 與 `tests/` 由本技能作者撰寫。各來源的名稱、讀的版本、授權條文與著作權聲明，以內嵌的 `references/NOTICE.md` 與 `references/sources-and-licenses.md` 為準。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`motion-craft`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- motion-craft ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "motion-craft：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "motion-craft：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/motion-craft"
lazypack_backup=""
lazypack_shipped='SKILL.md
agents/openai.yaml
assets/catalog/_coverage.json
assets/catalog/_sources.json
assets/catalog/broll.json
assets/catalog/camera.json
assets/catalog/caption.json
assets/catalog/data.json
assets/catalog/diagram.json
assets/catalog/opening.json
assets/catalog/outro.json
assets/catalog/principle.json
assets/catalog/product-scene.json
assets/catalog/rhythm.json
assets/catalog/title-card.json
assets/catalog/transition.json
assets/catalog/ui-demo.json
assets/catalog/web-motion.json
references/NOTICE.md
references/conflicts-and-choices.md
references/coverage.md
references/how-to-apply.md
references/sources-and-licenses.md
references/verified-runs.md
scripts/catalog.py
scripts/motion_pick.py
scripts/motion_review.py
scripts/ref_breakdown.py
scripts/validate_catalog.py
tests/fixture_catalog.py
tests/test_catalog.py
tests/test_motion_pick.py
tests/test_motion_review.py
tests/test_ref_breakdown.py'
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
    printf '%s\n' "motion-craft：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/motion-craft.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "motion-craft：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/motion-craft.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "motion-craft：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "motion-craft：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "motion-craft：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/motion-craft"
# motion-craft/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/SKILL.md" <<'AGENT_LAZYPACK_MOTION_CRAFT_SKILL_MD_0E95F5A366'
---
name: motion-craft
description: "觸發：定分鏡、挑轉場、做字卡、排節奏、畫圖解、做網頁或簡報動態，或嫌動態太普通太亂太慢；查動態做法目錄後用自己的工具重做。"
metadata:
  short-description: "動態做法目錄：依情境查轉場、字卡、節奏、圖解與原則自查"
  version: "0.3.2"
  last-updated: "2027-01-01"
---

# 動態做法目錄（motion-craft）

一份可以查的目錄：四百多條「畫面怎麼動、怎麼排」的做法與原則，整理自六個公開的動態設計參考，全部用自己的話重寫。做影片、簡報、網頁的技能在設計階段自己來查、自己挑，不必等使用者開口。這個技能只提供目錄、查詢、自查與參考片段拆解，不產出成品。

## 什麼時候用

- 別的技能走到這些步驟時：定分鏡、挑轉場、做標題或字卡、排節奏、做介面操作示範、畫流程或構造圖解、做網頁或簡報的動態。
- 使用者說想更有質感、太普通、每一幕都一樣、太亂、太慢、太趕時。
- 做完之後要照原則自查時。

## 什麼時候不要用

- 顏色、字型、版型：照個人風格優先序，目錄不管。
- 腳本、旁白、畫面上要放什麼字：目錄不寫字，也不是改字的依據。
- 聲音怎麼產生：旁白只走 `voice-reply`，音效與配樂照 `code-animation-video`、`media-asset-kit` 與素材庫的既有規則。目錄裡的聲音原則只管「對不對得上畫面」。
- 使用者已經指定參考片或做法時，照他指定的，不另外從目錄挑。
- 一個指令就做完的修補（改一個字、重算一次）。

## 需要的輸入

這一段要講什麼（情境，用兩三個字的詞描述，例如「換段」「比較 數字」「步驟」）、成品是哪一種媒介、這支片或這份簡報已經用過哪些條目。

## 怎麼查

`python3 scripts/motion_pick.py`（路徑相對於本技能資料夾；唯讀，不連網）：

```bash
python3 scripts/motion_pick.py --need 換段 章節 --media code-animation      # 依情境查，預設 5 條、每條三四行
python3 scripts/motion_pick.py --kind transition --max 8 --used sc-wipe-transitions,cm-polygon-wipe
python3 scripts/motion_pick.py --id sc-blur-slide                            # 選定後才印完整一條
python3 scripts/motion_pick.py --principles --media slides                   # 核心原則的自查清單
python3 scripts/motion_pick.py --list-kinds                                  # 14 個類別與條數
```

- `--need` 比對名稱、什麼時候用、觀眾看到什麼；排序看加權分數：少見的詞、整個詞命中、命中在名稱上的比較重，到處都有的單字（跳、亮、停）只算半個詞；常見的另一種說法（柱狀圖／長條、typewriter／打字）和三個字以上的詞命中一半也算一部分。「什麼時候不要用」命中的排最後並標出（那個詞同時也是這一條的主題時不算）。同樣的指令永遠得到同樣的順序。原則類不混進 `--need` 的結果，要看加 `--include-principles` 或 `--kind principle`。
- `--media` 是 `code-animation`（HTML 加 GSAP 時間軸）、`live-footage`（實拍剪輯）、`slides`、`web`；做法欄也會印那個媒介的。
- `--used` 傳入這支片已經用過的條目，結果會避開：同一種手法全片只當一次主角。
- `--used-from <紀錄檔>`（可重複，配 `--used-last N`，預設 3）：同系列的片用。讀紀錄檔裡標題含「用過紀錄」那一節的表，取最後幾列「開場」與「動作」兩種欄裡目錄認得的代號一起避開，讓開場手法與招牌動作不和最近兩三支重複；轉場、配樂欄不讀。紀錄檔是 `code-animation-video` 的品牌筆記，或 `video-creation-automation` 專案 `DESIGN.md` 的「沿用規格」。沒有那張表只印一行說明，不算錯。
- 其他：`--verified-only`、`--json`、`--group <組>`（配 `--principles`）、`--all`。結束代碼 0 有結果、1 沒結果（會印最接近的類別與建議）、2 參數錯。

## 查到之後怎麼用

1. **挑一到三個**，每個說得出理由（換段、強調、解釋，三選一起跳）；說不出理由的不用。先用精簡輸出比較，選定才 `--id` 讀完整內容。
2. **同一手法不重複當主角**：把選定的代號記在分鏡或設計文件，下一次查時傳給 `--used`。
3. **用我們自己的工具重做**：照條目的步驟、秒數與緩動，在該媒介的技能裡實作；可以換的只有內容、座標與腳本裡的字，時間關係不要改掉。各媒介怎麼落地見 [references/how-to-apply.md](references/how-to-apply.md)。
4. **看提醒**：條目標了「含模糊」「會動到寬高」「用到裁切」「用到描線」的，先過 lint 並抽格確認；標「含回彈」的，預設改成純減速落定；標「含重複動作」的，次數算成有限次。
5. **沒標「已實跑」的條目，用之前先過 lint 並抽格看**。目前只有四十幾條在本機實跑過（`--verified-only` 可列），其餘的做法是整理時寫下的，沒有算圖驗過。完整一條裡每一欄做法後面會寫「已實跑」或「未驗證」。
6. **做完自查**：`python3 scripts/motion_review.py checklist --media <媒介>` 逐項對；HTML 影片專案另跑 `python3 scripts/motion_review.py scan <專案資料夾>`（只警告）。

## 使用者給了一段參考影片（「像這一段」）

使用者指著一段影片說要那樣的轉場或動作時，先量再查，不憑印象套條目。請他給**本機檔**與時間範圍（幾秒就好）：

```bash
python3 scripts/ref_breakdown.py <片.mp4> --from 12.0 --to 15.0 --out <草稿資料夾>/ref-<名稱> [--fps 10] [--media live-footage]
```

- 它每秒抽 10 格做成接觸表 `sheet.jpg`，量每格之間的變化，找出每一段動作的起訖，寫 `breakdown.md` 草稿：每段的秒數、長度、節奏（停多久再動），和「最像哪一類」的候選（硬切、白閃、過黑、往一邊擦、快轉場、交叉淡化、慢推）。
- **候選是照變化量猜的，不是結論**。打開接觸表逐格看，在草稿的「看了接觸表之後」欄寫下實際是什麼，再照草稿最後印的 `motion_pick.py` 指令查目錄，挑到的條目用自己的工具重做；秒數照量到的，不照條目的預設。
- 只吃本機檔：給網址會以 2 停下，不下載。一次最多 30 秒。輸出資料夾已有同名檔就停下，不蓋。
- 只學時間與節奏。參考片的畫面、字、標誌、配色不搬；接觸表只給自己看，不放進成品也不交付。
- 量不到任何動作時結束代碼 1（範圍給錯，或那一段本來就靜止）。

## 目錄裡沒有合適的，或使用者想要更特別的效果

查不到合適的條目，或使用者看了成品說不滿意、太普通、想要更特別時，**主動告訴他**還有兩個可以逛的參考網站，讓他選一條路：

- 鏡頭卡線上卡片庫 `https://vincentwei1021.github.io/video-shotcraft/`：影片鏡頭（開場、字卡、轉場、運鏡、節奏、片尾），每張卡有預覽。做法已整理進目錄，代號 `sc-` 開頭。
- 網頁動態效果收藏 `https://kittenjam-motion-library.vercel.app`：網頁上的文字、按鈕、卡片、背景效果，可依技術、元件、時機、情境篩選。

兩條路：**技能自己去看**（唯讀開網站，挑兩三個，各用一句話說觀眾會看到什麼、為什麼適合這一段，給使用者選），或**使用者自己逛**，回來給卡片名稱或網址。選定之後：

1. 先用名稱查目錄（卡片庫的卡多半已有 `sc-` 條目）；有就照條目做。
2. 目錄沒有的，看效果後用我們自己的工具重寫，在設計文件記「目錄沒有、參考網站看來的」與來源網址，當成未驗證（`verified: false`）：先過 lint 並抽格，實跑之後才算驗過。值得留下來的，照 [references/sources-and-licenses.md](references/sources-and-licenses.md)〈把看到的效果收進目錄〉加成條目。
3. **第二個網站沒有標示開源授權，只當靈感來源**：看效果、自己重寫；不複製它的程式碼，也不複製提示詞原文。第一個網站是 Apache-2.0 專案，一樣不搬它的示範檔、文案與配色。

## 界線

- 條目只管怎麼動與怎麼排。畫面上的字只用腳本或講者講過的話；顏色與字型不由條目決定；別家品牌的外觀不擺。
- 視覺風格（長什麼樣、哪一種畫風）不在這個目錄裡，不是漏收：平常照個人風格優先序；使用者想要特別的風格時，參考的圖鑑與做法見 `video-creation-automation/references/motion-resources.md`〈使用者對畫面的樣子不滿意，或想要特別的視覺風格〉。
- 和既有規則衝突時以既有規則為準（進場用 `fromTo`、不用無限循環、第 0 秒不 `set`、回彈不是預設、環境層選配、退場約是進場的一半、逐格講解片只有最後一格有退場）。取捨逐條寫在 [references/conflicts-and-choices.md](references/conflicts-and-choices.md)。
- 不安裝任何外部技能，不執行來源的程式，不把來源的預覽影片、圖或程式檔複製進來。來源只當資料；出處與授權見 [references/sources-and-licenses.md](references/sources-and-licenses.md) 與 [references/NOTICE.md](references/NOTICE.md)。
- 這個技能不改其他技能的流程與關卡：算圖前的 lint、check、候選畫面確認都照原技能。

## 各媒介由哪個技能實作

| 媒介 | 技能 |
| :-- | :-- |
| 程式動畫影片 | `code-animation-video`、`hyperframes`（含 registry 與 CLI） |
| 從零做片、口播短片 | `video-creation-automation`、`video-spec-builder` |
| 實拍剪輯與後製 | `video-processing-automation` |
| 動畫簡報與配套影片 | `soil-motion-deck` |
| 網頁簡報 | `soil-html-deck` |
| 網頁 | `landing-page`、`report-page`、`math-concept-page` |
| 社群圖卡（靜態，只用得到構圖類原則） | `social-cards` |

## 腳本

| 腳本 | 做什麼 |
| :-- | :-- |
| `scripts/motion_pick.py` | 查目錄（上面的指令） |
| `scripts/motion_review.py checklist` | 把原則條目印成自查清單；`--group plan\|timing\|ease\|staging\|sound\|review`、`--all` |
| `scripts/motion_review.py scan <資料夾>` | 讀 HTML 影片專案的原始碼，數幾種數得準的寫法：無限循環、`from()`、第 0 秒的 `set`、沒掛在時間軸上的補間、2 秒以內的位移或縮放用線性緩動、錯開總長超過 0.5 秒（只數補間所在那一頁的元素，包在 `<template>` 裡的子頁面也數；程式產生的元素仍標「未量」）、CSS 動畫與計時器、沒種子的亂數、表情符號。只警告；`--strict` 才以 1 結束。`.html`、`.css`、`.js`、`.mjs`、`.cjs`、`.ts`、`.tsx`、`.jsx` 都掃；引號裡與正規表示式字面值裡的 `/*` 不算註解。讀不了的檔（例如不是 UTF-8）列成「未掃」，第一行會寫「結果不完整」，`--strict` 時也算 1 |
| `scripts/ref_breakdown.py` | 把使用者給的本機參考片段密集抽格、量出動作起訖與節奏，寫接觸表與拆解草稿（會在 `--out` 寫檔；其他腳本都是唯讀） |
| `scripts/validate_catalog.py` | 檢查目錄資料（欄位、代號唯一、類別與媒介、互相指向、表情符號、程式片段行數、來源與授權、對帳表）；資料夾裡多出不認得的 `.json`（類別檔名打錯、同步衝突副本）也算錯 |
| `scripts/catalog.py` | 目錄的單一載入函式 `load_catalog()`；其他腳本都經過它 |

目錄資料在 `assets/catalog/`：每個類別一個 JSON，`_sources.json` 是來源與讀的版本，`_coverage.json` 是來源項目對條目的對帳表。對帳摘要見 [references/coverage.md](references/coverage.md)，實跑紀錄見 [references/verified-runs.md](references/verified-runs.md)。

## 容易出錯的地方

- **把條目的數字當定稿**：秒數多半是在示意素材上調的，跟旁白或拍點對不上時改時間，不改腳本的字。介面示範類（`pattern-` 開頭）的 `timing` 是互動介面的毫秒級數值，影片要照做法欄換算過的秒數，或放慢到約兩倍。
- **進場類條目放在全片第一個鏡頭**：多數條目從空畫面開始，第 0 格會是空的。第一個鏡頭要讓主題在第 0 格就看得到。
- **平常該藏的東西提早露出來**：`fromTo` 的起始狀態在建構時就套用，光用 `gsap.set` 藏不住；加 `immediateRender:false`，或改成起點那一刻才打開。實跑時轉場的陰影、點擊的漣漪、描線的筆頭都發生過。
- **蓋住舊畫面的轉場**：`check` 會把被蓋住的字當錯誤。轉場做完把舊頁設成隱藏；途中必然被蓋住的字加 `data-layout-allow-occlusion`；只是示意的疊卡加 `data-layout-ignore`。
- **一次用太多條**：一格一個主動作。查到五條不代表要用五條。
- **`--need` 用太長的句子**：比對是找字串，用兩三個字的詞，多給幾個詞比一句長句準。

## 停下來的條件

- 查不到合適的條目：照上面〈目錄裡沒有合適的〉提兩個參考網站；使用者不想逛時照既有做法做，或新寫並記下「目錄沒有、自己寫的」與驗證風險；不硬套。
- 條目的做法過不了該技能的 lint 或 check，改了一次還是不過：換一條，並在回報寫明哪一條做不出來。
- 條目和使用者的指示或參考片衝突：照使用者的。

## 驗收

- 設計文件或分鏡寫了每個鏡頭用的條目代號與理由，同一個代號沒有當兩次主角。
- 用到的未驗證條目都有 lint 與抽格的紀錄。
- `motion_review.py checklist` 的核心原則逐項對過；HTML 影片專案的 `scan` 警告逐條看過（修掉，或寫明為什麼保留）。
- 改過目錄資料時：`python3 scripts/validate_catalog.py` 通過，`tests/` 全過。

## 三 Agent adapter

- 共用步驟：三個 Agent 都只呼叫 `scripts/` 的 Python 腳本（Python 3.9 以上、只用標準庫、不連網；除了 `ref_breakdown.py` 要 ffmpeg 並在指定的 `--out` 寫三個檔，其餘唯讀）；從其他技能叫用時寫 `python3 "{{SYNC_ROOT}}/skills/motion-craft/scripts/motion_pick.py" …`。
- Codex adapter：在終端機執行；沙盒只需要讀取本技能資料夾，不需要網路；`ref_breakdown.py` 另需要寫入 `--out` 指的草稿資料夾。
- Claude adapter：在終端機執行；查到的精簡結果直接留在對話裡，不另存檔。
- AntiGravity adapter：在終端機執行，用法相同。
- Fallback：不能執行腳本時，直接讀 `assets/catalog/<類別>.json`（一行一條），照「什麼時候用」自己挑。
- Verification：三者對同一個指令得到相同的輸出；`python3 scripts/validate_catalog.py` 的結果是「通過」。
AGENT_LAZYPACK_MOTION_CRAFT_SKILL_MD_0E95F5A366

# motion-craft/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/agents/openai.yaml" <<'AGENT_LAZYPACK_MOTION_CRAFT_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "動態做法目錄"
  short_description: "依情境查轉場、字卡、節奏、圖解的做法與原則自查清單"
  default_prompt: "用 $motion-craft 幫這支解說片的三個換段挑轉場做法，每個說明理由，並列出做完要自查的原則。"
AGENT_LAZYPACK_MOTION_CRAFT_AGENTS_OPENAI_YAML_DEB9755D27

# motion-craft/assets/catalog/_coverage.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/_coverage.json")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/_coverage.json" <<'AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_COVERAGE_JSON_F822975E78'
{
 "built_on": "2026-12-30",
 "rows": [
  {"source":"shotcraft","item":"references/aesthetic-rules.md 使用方式（逐條輸出自檢報告的編號格式、違反要寫進專案說明、編號體系）","entries":[],"skipped":"來源自己的驗收流程與編號制度；我們已有交付回報與驗收規則，自查項目已分散寫進各條的 check"},
  {"source":"shotcraft","item":"references/aesthetic-rules.md Q2 技法展開（PageCam、CSS zoom 換算公式、deviceScaleFactor）","entries":[],"skipped":"綁定來源的算圖工具與樣板檔，屬於它的實作細節；原則已收進 sc-principle-sharp-text-when-zoomed"},
  {"source":"shotcraft","item":"references/aesthetic-rules.md S1 內的素材站與樣本檔名（Mixkit、Kenney、Freesound、click-camera.mp3）與指定曲風","entries":[],"skipped":"聲音來源只走我們既有的音效工具與素材庫；曲風屬於專案決定，不當成通則"},
  {"source":"shotcraft","item":"references/aesthetic-rules.md S4 操作要點（durationInFrames、volume 乘法係數）","entries":[],"skipped":"來源算圖工具的參數用法；可量的自查（聽得見、不拖尾）已收進 sc-principle-foley-matches-action"},
  {"source":"shotcraft","item":"references/aesthetic-rules.md P3 指代含糊先確認、整個 commit 還原","entries":[],"skipped":"和畫面動態無關的協作與版本流程；我們的全域規則已涵蓋先確認與還原方式（且我們不允許的 git 操作不因此放寬）"},
  {"source":"shotcraft","item":"references/final-review.md 審查輸入（Gallery 卡名、style-key、library.json、demo TSX、參考樣片）與檢查項 S2、S6","entries":[],"skipped":"來源的展示庫與變體索引機制，我們沒有對應的東西；保留動作骨架的原則已收進 sc-principle-keep-card-grammar"},
  {"source":"shotcraft","item":"references/final-review.md 檢查項 P1–P4（產品定位、功能宣稱、需求到執行決策表）","entries":[],"skipped":"屬於產品行銷內容的審查，和畫面怎麼動無關；重點是否都有鏡頭已併入 sc-principle-one-technique-one-lead 與 sc-principle-independent-final-review"},
  {"source":"shotcraft","item":"references/final-review.md 檢查項 V1、V3、V4（字體、色板、材質是否符合視覺方向，禁用風格）","entries":[],"skipped":"顏色、字型與材質由我們的個人風格設定決定，不由做法條目決定"},
  {"source":"shotcraft","item":"references/final-review.md 檢查項 A5、A6（durationInFrames、預覽把音量鉗到 1.0）","entries":[],"skipped":"來源算圖工具的特有行為"},
  {"source":"shotcraft","item":"references/final-review.md 檢查項 A8（交付有配樂與無配樂兩版）","entries":[],"skipped":"交付規格由專案與使用者決定，不是動態做法；我們的影片打包流程另有規定"},
  {"source":"shotcraft","item":"references/final-review.md 檢查項 A10（音效須來自指定素材站、授權與雜湊記錄）","entries":[],"skipped":"來源的音效下載管道與記錄制度；我們的素材來源與授權記錄照既有素材庫規則"},
  {"source":"shotcraft","item":"references/final-review.md 檢查項 A4（riser、impact、sparkle 的結尾句式）","entries":[],"skipped":"聲音設計的句式由另一位負責的 sound-design 範圍處理，這裡不重複"},
  {"source":"shotcraft","item":"references/music-beat-sync.md §1、§2a 的分析程式碼與執行指令（uv、librosa、scipy）","entries":[],"skipped":"來源的工具指令與程式不搬；門檻數值已收進 sc-principle-music-first-beat-grid 與 sc-principle-drum-type-to-motion"},
  {"source":"shotcraft","item":"references/music-beat-sync.md §3 分析產物的資料夾與檔案格式（beat_data.json、grid_drift.json、click 音軌）","entries":[],"skipped":"來源的留檔格式；我們的中間產物落點照既有規則"},
  {"source":"shotcraft","item":"references/music-beat-sync.md §4 的 Remotion 常數與 beatF 程式","entries":[],"skipped":"來源算圖工具的程式；拍數換秒數的做法已用我們的時間表寫法收進 sc-principle-timeline-in-beats"},
  {"source":"shotcraft","item":"references/music-beat-sync.md §5b 的抽音軌指令與常數程式","entries":[],"skipped":"指令與程式不搬；回測門檻與處理順序已收進 sc-principle-post-render-beat-check"},
  {"source":"shotcraft","item":"references/music-beat-sync.md §6 工具備忘（hpss、Demucs、madmom、Essentia、tempogram）","entries":[],"skipped":"來源的工具選型與安裝指令；我們不安裝、不照它的工具清單，只在條目提醒複雜編曲要先分離鼓"},
  {"source":"shotcraft","item":"demos/_legacy/","entries":[],"skipped":"來源已退役的舊版示範，依分工不做條目"},
  {"source":"shotcraft","item":"demos/_fixtures/","entries":[],"skipped":"示範共用的假畫面與輔助元件（品牌、鏡頭、質感），不是鏡頭做法，依分工不做條目"},
  {"source":"shotcraft","item":"demos/_textures/","entries":[],"skipped":"示範用的貼圖素材，不是做法，也不搬素材"},
  {"source":"shotcraft","item":"references/shots/ATTRIBUTION.md","entries":[],"skipped":"來源對各卡參考出處的說明，不是做法；只當授權背景讀過：卡片是它重新實作的手法，我們也只記手法與數值，不記示範的品牌、文案、配色"},
  {"source":"shotcraft","item":"references/shots/transition/bottom-push-stack-wipe.md","entries":["sc-bottom-push-stack-wipe"]},
  {"source":"shotcraft","item":"references/shots/transition/card-flip-reveal.md","entries":["sc-card-flip-reveal"]},
  {"source":"shotcraft","item":"references/shots/transition/card-flock-tumble.md","entries":["sc-card-flock-tumble"]},
  {"source":"shotcraft","item":"references/shots/transition/circle-match-iris.md","entries":["sc-circle-match-iris"]},
  {"source":"shotcraft","item":"references/shots/transition/gradient-transition.md","entries":["sc-gradient-transition"]},
  {"source":"shotcraft","item":"references/shots/transition/line-carry-transition.md","entries":["sc-line-carry-transition"]},
  {"source":"shotcraft","item":"references/shots/transition/mosaic-reframe.md","entries":["sc-mosaic-reframe"]},
  {"source":"shotcraft","item":"references/shots/transition/page-turn-transitions.md","entries":["sc-page-turn-transitions"]},
  {"source":"shotcraft","item":"references/shots/transition/print-texture-transitions.md","entries":["sc-print-texture-transitions"]},
  {"source":"shotcraft","item":"references/shots/transition/shot-transitions.md","entries":["sc-shot-transitions"]},
  {"source":"shotcraft","item":"references/shots/transition/tear-streak-transitions.md","entries":["sc-tear-streak-transitions"]},
  {"source":"shotcraft","item":"references/shots/transition/transition-hidden-cut.md","entries":["sc-transition-hidden-cut"]},
  {"source":"shotcraft","item":"references/shots/transition/transition-travel.md","entries":["sc-transition-travel"]},
  {"source":"shotcraft","item":"references/shots/transition/white-flash-logo-simplify-cut.md","entries":["sc-white-flash-logo-simplify-cut"]},
  {"source":"shotcraft","item":"references/shots/transition/wipe-transitions.md","entries":["sc-wipe-transitions"]},
  {"source":"shotcraft","item":"references/shots/typography/blur-slide.md","entries":["sc-blur-slide"]},
  {"source":"shotcraft","item":"references/shots/typography/brace-expand.md","entries":["sc-brace-expand"]},
  {"source":"shotcraft","item":"references/shots/typography/countdown-arc-scatter.md","entries":["sc-countdown-arc-scatter"]},
  {"source":"shotcraft","item":"references/shots/typography/document-typewriter-reveal.md","entries":["sc-document-typewriter-reveal"]},
  {"source":"shotcraft","item":"references/shots/typography/flying-words.md","entries":["sc-flying-words"]},
  {"source":"shotcraft","item":"references/shots/typography/glitch-cycle.md","entries":["sc-glitch-cycle"]},
  {"source":"shotcraft","item":"references/shots/typography/gradient-word-sweep.md","entries":["sc-gradient-word-sweep"]},
  {"source":"shotcraft","item":"references/shots/typography/lead-word-zoom-assemble.md","entries":["sc-lead-word-zoom-assemble"]},
  {"source":"shotcraft","item":"references/shots/typography/marker-underline-title.md","entries":["sc-marker-underline-title"]},
  {"source":"shotcraft","item":"references/shots/typography/outline-word-fill.md","entries":["sc-outline-word-fill"]},
  {"source":"shotcraft","item":"references/shots/typography/paper-title-card.md","entries":["sc-paper-title-card"]},
  {"source":"shotcraft","item":"references/shots/typography/pill-chip-slot-cycle-handled.md","entries":["sc-pill-chip-slot-cycle-handled"]},
  {"source":"shotcraft","item":"references/shots/typography/pill-slot-cycle.md","entries":["sc-pill-slot-cycle"]},
  {"source":"shotcraft","item":"references/shots/typography/text-column-converge.md","entries":["sc-text-column-converge"]},
  {"source":"shotcraft","item":"references/shots/typography/title-demote-to-label.md","entries":["sc-title-demote-to-label"]},
  {"source":"shotcraft","item":"references/shots/typography/type-assembly-moves.md","entries":["sc-type-assembly-moves"]},
  {"source":"shotcraft","item":"references/shots/typography/type-entrance-moves.md","entries":["sc-type-entrance-moves"]},
  {"source":"shotcraft","item":"references/shots/typography/type-rhythm-sync.md","entries":["sc-type-rhythm-sync"]},
  {"source":"shotcraft","item":"references/shots/typography/typewriter-moves.md","entries":["sc-typewriter-moves"]},
  {"source":"shotcraft","item":"references/shots/typography/vertical-word-roll-blur-cycle.md","entries":["sc-vertical-word-roll-blur-cycle"]},
  {"source":"shotcraft","item":"references/shots/typography/word-relay-filmstrip.md","entries":["sc-word-relay-filmstrip"]},
  {"source":"shotcraft","item":"references/shots/typography/word-relay-geometry.md","entries":["sc-word-relay-geometry"]},
  {"source":"shotcraft","item":"references/shots/opening/brand-ink-open.md","entries":["sc-brand-ink-open"]},
  {"source":"shotcraft","item":"references/shots/opening/crane-rise-reveal.md","entries":["sc-crane-rise-reveal"]},
  {"source":"shotcraft","item":"references/shots/opening/dataviz-landscape-open.md","entries":["sc-dataviz-landscape-open"]},
  {"source":"shotcraft","item":"references/shots/opening/fracture.md","entries":["sc-fracture"]},
  {"source":"shotcraft","item":"references/shots/opening/icon-field-colorize.md","entries":["sc-icon-field-colorize"]},
  {"source":"shotcraft","item":"references/shots/opening/letterspace-materialize.md","entries":["sc-letterspace-materialize"]},
  {"source":"shotcraft","item":"references/shots/opening/magician-card-flourish.md","entries":["sc-magician-card-flourish"]},
  {"source":"shotcraft","item":"references/shots/opening/orbit-ring-title-open.md","entries":["sc-orbit-ring-title-open"]},
  {"source":"shotcraft","item":"references/shots/opening/spotlight-hero-card.md","entries":["sc-spotlight-hero-card"]},
  {"source":"shotcraft","item":"references/shots/opening/stroke-segment-build.md","entries":["sc-stroke-segment-build"]},
  {"source":"shotcraft","item":"references/shots/opening/text-as-mask.md","entries":["sc-text-as-mask"]},
  {"source":"shotcraft","item":"references/shots/outro/grain-dissolve.md","entries":["sc-grain-dissolve"]},
  {"source":"shotcraft","item":"references/shots/outro/logo-shrink-wordmark-lockup.md","entries":["sc-logo-shrink-wordmark-lockup"]},
  {"source":"shotcraft","item":"references/shots/outro/neon-triple-marquee.md","entries":["sc-neon-triple-marquee"]},
  {"source":"shotcraft","item":"references/shots/outro/outro-group-photo-launch.md","entries":["sc-outro-group-photo-launch"]},
  {"source":"shotcraft","item":"references/shots/outro/ui-strip-away-outro.md","entries":["sc-ui-strip-away-outro"]},
  {"source":"shotcraft","item":"references/shots/outro/ui-to-brand-morph.md","entries":["sc-ui-to-brand-morph"]},
  {"source":"shotcraft","item":"references/shots/rhythm/beat-cut-moves.md","entries":["sc-beat-cut-moves"]},
  {"source":"shotcraft","item":"references/shots/rhythm/beat-step-list-theme-cycle.md","entries":["sc-beat-step-list-theme-cycle"]},
  {"source":"shotcraft","item":"references/shots/rhythm/panel-grid-moves.md","entries":["sc-panel-grid-moves"]},
  {"source":"shotcraft","item":"references/shots/rhythm/quad-split-parallel-scenes.md","entries":["sc-quad-split-parallel-scenes"]},
  {"source":"shotcraft","item":"references/shots/rhythm/rhythm-interrupt-moves.md","entries":["sc-rhythm-interrupt-moves"]},
  {"source":"shotcraft","item":"references/shots/rhythm/sakuga-timing-shift.md","entries":["sc-sakuga-timing-shift"]},
  {"source":"shotcraft","item":"references/shots/rhythm/speed-ramp-freeze.md","entries":["sc-speed-ramp-freeze"]},
  {"source":"shotcraft","item":"references/shots/rhythm/trailer-grammar-moves.md","entries":["sc-trailer-grammar-moves"]},
  {"source":"shotcraft","item":"references/sequences/promo-energy-arc.md","entries":["sc-promo-energy-arc"]},
  {"source":"shotcraft","item":"references/aesthetic-rules.md","entries":["pr-acceleration-not-constant","pr-annotation-in-scene-space","pr-audio-after-picture-lock","pr-camera-angle-readability","pr-concrete-taglines","pr-document-mock-density","pr-finale-peak-group-shot","pr-foley-matches-action","pr-full-frame-impact-budget","pr-highlight-sparingly","pr-hold-after-landing","pr-hold-budget-first","pr-land-in-real-slot","pr-mobile-legibility","pr-object-closeup-staging","pr-one-technique-one-lead","pr-post-render-beat-check","pr-real-ui-capture","pr-reference-breakdown","pr-repeated-sfx-variation","pr-self-check-frames","pr-sharp-text-when-zoomed","pr-single-hero-opening","pr-steady-camera"],"note":"其餘段落見 skipped"},
  {"source":"shotcraft","item":"references/final-review.md","entries":["pr-audio-after-picture-lock","pr-concrete-taglines","pr-foley-matches-action","pr-hold-after-landing","pr-independent-final-review","pr-keep-card-grammar","pr-one-technique-one-lead","pr-post-render-beat-check","pr-real-ui-capture"],"note":"其餘段落見 skipped"},
  {"source":"shotcraft","item":"references/music-beat-sync.md","entries":["pr-drum-type-to-motion","pr-full-frame-impact-budget","pr-music-first-beat-grid","pr-post-render-beat-check","pr-timeline-in-beats"],"note":"其餘段落見 skipped"},
  {"source":"shotcraft","item":"demos/_legacy/","entries":[],"skipped":"不收，見 skipped"},
  {"source":"shotcraft","item":"demos/_fixtures/","entries":[],"skipped":"不收，見 skipped"},
  {"source":"shotcraft","item":"demos/_textures/","entries":[],"skipped":"不收，見 skipped"},
  {"source":"shotcraft","item":"references/shots/ATTRIBUTION.md","entries":[],"skipped":"不收，見 skipped"},
  {"source":"shotcraft","item":"references/pipeline.md 阶段 5 前置條件與第 2、3、4、9 點的 Remotion 專屬步驟（建立專案、PageCam 元件、預打包與單瀏覽器定格腳本、inputProps 多語、workbench 清單）","entries":[],"skipped":"Remotion 專屬的安裝與工程步驟，我們用 HyperFrames；其中可通用的觀念（定格自查、真實格位、確定性）已分別收成條目。"},
  {"source":"shotcraft","item":"references/pipeline.md 阶段 7 交付收尾（開啟動效工作台、請使用者標註技能作者、邀請投稿作品展示頁、剪映工程匯出）","entries":[],"skipped":"工作台、上傳發布與剪映匯出不在收錄範圍；標註作者與投稿是來源專案的推廣請求，和動態做法無關。"},
  {"source":"shotcraft","item":"references/pipeline.md 自主自由創作「不暫停等待使用者確認」的流程規定","entries":[],"skipped":"和我們的分級確認規則衝突（對外發布、影響既有成果的變更要先確認）；可用的部分已收進 storyboard-release-gate，衝突點列在 conflicts。"},
  {"source":"shotcraft","item":"references/sfx-sourcing.md 第 2、3 節的搜尋與下載指令、輸出檔名與清單格式","entries":[],"skipped":"來源自帶腳本的操作說明，我們不執行來源程式；只保留選材觀念與授權類型限制，不記網址與條款。"},
  {"source":"shotcraft","item":"references/sfx-sourcing.md 第 5 節模板與歷史音檔的處理","entries":[],"skipped":"只和來源專案自己的範本有關。"},
  {"source":"shotcraft","item":"references/sound-design.md 第 2 節用 Remotion inputProp 控制配樂的寫法與 4.6 節的 TSX 範例","entries":[],"skipped":"Remotion 專屬寫法；觀念（兩版交付、偏移補償公式）已收。"},
  {"source":"shotcraft","item":"references/guided-free-creation.md 第 5 節 Gallery 鏡頭名稱解析（library.json、style-key、media 路徑）","entries":[],"skipped":"來源專案自己的索引與預覽站操作流程；通用觀念（沿用調好的參數、不憑名稱重寫）已併入 feature-to-shot-mapping。"},
  {"source":"shotcraft","item":"references/shots/ATTRIBUTION.md","entries":[],"skipped":"授權與來源說明文件，不是做法；摘要記在 recon。"},
  {"source":"shotcraft","item":"document-typewriter-reveal（demos/ui-entrance/document-typewriter-reveal/DocumentTypewriterReveal.tsx）","entries":[],"skipped":"原始碼放在 ui-entrance，但卡片說明在 references/shots/typography/document-typewriter-reveal.md，屬 typography 類，由另一位負責；這裡不做條目以免重複"},
  {"source":"shotcraft","item":"promo-energy-arc（references/sequences/promo-energy-arc.md）","entries":[],"skipped":"整片能量曲線屬節奏類，另一位（shotcraft-a 的 rhythm／principles 分檔）已收，這裡不重複。"},
  {"source":"shotcraft","item":"demos/camera/basic-3d-scene/","entries":["sc-basic-3d-scene"],"note":"說明與程式一致"},
  {"source":"shotcraft","item":"demos/camera/crash-zoom-punch/","entries":["sc-crash-zoom-punch"],"note":"兩個檔：CrashZoomReal（回彈款）、CrashImpactReal（撞停款），合為一條"},
  {"source":"shotcraft","item":"demos/camera/cursor-flyover/","entries":["sc-cursor-flyover"],"note":"說明與程式一致"},
  {"source":"shotcraft","item":"demos/camera/depth-layer-moves/","entries":["sc-depth-layer-moves"],"note":"單檔 MultiplaneReal；用到 _textures 的真實頁面截圖"},
  {"source":"shotcraft","item":"demos/camera/graze-face-tour/","entries":["sc-graze-face-tour"],"note":"卡片說明寫單段 4 至 5 秒、段間疊化至少 8 格；demo 是三段各 50 格（共 5 秒）、疊化 7 格。條目採「總長 4 至 5 秒、疊化至少 0.27 秒」"},
  {"source":"shotcraft","item":"demos/camera/overhead-camera-moves/","entries":["sc-overhead-camera-moves"],"note":"兩個檔：TiltReveal、OverheadTabletopDrop，合為一條"},
  {"source":"shotcraft","item":"demos/camera/space-camera-moves/","entries":["sc-space-camera-moves"],"note":"兩個檔：ExplodedView、DroneDiveLanding（需要額外的運動模糊套件，條目改用自製拖影，不依賴）。說明寫 rotateZ −34，程式是 −34 緩到 −32 再加 10 度環繞，檔頭註解寫 −32"},
  {"source":"shotcraft","item":"demos/camera/steep-tilt-glide/","entries":["sc-steep-tilt-glide"],"note":"程式裡一段舊註解寫 perspective 1150、origin 24% 62%、rotateY −38；實際常數是 1100、30% 58%、−60，與卡片說明一致，條目採實際常數"},
  {"source":"shotcraft","item":"demos/camera/tension-camera-moves/","entries":["sc-tension-camera-moves"],"note":"兩個檔：BulletTimeFreezeOrbit、PullBackIsolation，合為一條"},
  {"source":"shotcraft","item":"demos/camera/terminal-3d/","entries":["sc-terminal-3d"],"note":"說明與程式一致"},
  {"source":"shotcraft","item":"demos/data/before-after-slider-scrub/","entries":["sc-before-after-slider-scrub"],"note":"說明與程式一致"},
  {"source":"shotcraft","item":"demos/data/chart-live-moves/","entries":["sc-chart-live-moves"],"note":"三個檔（V2）：Oscilloscope、UnitDotSwarm、AxisRescale，合為一條"},
  {"source":"shotcraft","item":"demos/data/gauge-readout-moves/","entries":["sc-gauge-readout-moves"],"note":"兩個檔：NeedleSweepSelftest、TapeScrollFixedPointer，合為一條"},
  {"source":"shotcraft","item":"demos/data/scroll-brake-moves/","entries":["sc-scroll-brake-moves"],"note":"兩個檔：ChangelogScrollBrake、BrakeReticleLock，合為一條。卡片說明寫角標飛入後「高亮 6 格」與程式一致"},
  {"source":"shotcraft","item":"demos/data/timeline-travel/","entries":["sc-timeline-travel"],"note":"卡片說明的靜置 0–12 格、急停後推近 10 格與程式一致；總長 160 格（5.3 秒），略長於說明寫的 4–5 秒"},
  {"source":"shotcraft","item":"demos/effects/assemble-then-type-flyin","entries":["sc-assemble-then-type-flyin"],"note":"一式；168 格"},
  {"source":"shotcraft","item":"demos/effects/aurora-bloom-bg-flip","entries":["sc-aurora-bloom-bg-flip"],"note":"一式；156 格"},
  {"source":"shotcraft","item":"demos/effects/brand-frame-snap","entries":["sc-brand-frame-snap"],"note":"一式；140 格；卡片另標 transition"},
  {"source":"shotcraft","item":"demos/effects/fui-hud-moves","entries":["sc-fui-hud-moves"],"note":"一式 ReticleLockOn；90 格"},
  {"source":"shotcraft","item":"demos/effects/glow-flyline-moves","entries":["sc-glow-flyline-moves"],"note":"三式合一條：GlowOrbAmbient 170 格、FlylineArc 140 格、OrbFlylineRelay 165 格"},
  {"source":"shotcraft","item":"demos/effects/icon-performance-moves","entries":["sc-icon-performance-moves"],"note":"一式 AttentionBounce；156 格；卡片提到的鈴鐺甩擺式已被來源淘汰，無原始碼"},
  {"source":"shotcraft","item":"demos/effects/impact-feedback","entries":["sc-impact-feedback"],"note":"兩式合一條：HitCounter（原始碼 176 格，卡片未寫總長）、AnimeImpact 120 格；卡片的式別只有 B、C，沒有 A"},
  {"source":"shotcraft","item":"demos/effects/light-play-moves","entries":["sc-light-play-moves"],"note":"兩式合一條：SpotlightSweepReveal 170 格、SheenSweepRetry 150 格"},
  {"source":"shotcraft","item":"demos/effects/radial-ripple-phone-chips","entries":["sc-radial-ripple-phone-chips"],"note":"一式；168 格"},
  {"source":"shotcraft","item":"demos/effects/riso-print-hits","entries":["sc-riso-print-hits"],"note":"一式 RisoMisregistrationHit；120 格"},
  {"source":"shotcraft","item":"demos/effects/scan-bracket-sweep","entries":["sc-scan-bracket-sweep"],"note":"一式；150 格"},
  {"source":"shotcraft","item":"demos/effects/scanline-annotate-focus","entries":["sc-scanline-annotate-focus"],"note":"一式；150 格"},
  {"source":"shotcraft","item":"demos/effects/scanline-assemble-flyin","entries":["sc-scanline-assemble-flyin"],"note":"一式；156 格"},
  {"source":"shotcraft","item":"demos/effects/slam-entrance-moves","entries":["sc-slam-entrance-moves"],"note":"三式合一條：KanadaPerspectiveSnap 120 格、ScoreSlam 135 格、ImpactBurstKit 140 格"},
  {"source":"shotcraft","item":"demos/effects/spotlight-sweep-moves","entries":["sc-spotlight-sweep-moves"],"note":"三式合一條：GlowWakeSleepPanel 140 格、SlideSpotlightPan 132 格、CornerSpotlightReveal 130 格；卡片寫單式 3.5–4.5 秒，原始碼為 4.3–4.7 秒"},
  {"source":"shotcraft","item":"references/shots/interaction/autolayout-gap-dial.md＋demos/interaction/autolayout-gap-dial/","entries":["sc-autolayout-gap-dial"],"note":"md 與 demo 一致（時長常數已核對）。"},
  {"source":"shotcraft","item":"references/shots/interaction/canvas-materialize-moves.md＋demos/interaction/canvas-materialize-moves/","entries":["sc-canvas-materialize-moves"],"note":"一張卡兩式（PanelToCanvasMaterialize.tsx 150 格、DiagramCascadeBuild.tsx 180 格）合為一條。"},
  {"source":"shotcraft","item":"references/shots/interaction/chip-grid-single-select-blackout.md＋demos/interaction/chip-grid-single-select-blackout/","entries":["sc-chip-grid-single-select-blackout"],"note":"md 與 demo 一致（時長常數已核對）。"},
  {"source":"shotcraft","item":"references/shots/interaction/collab-cursor-moves.md＋demos/interaction/collab-cursor-moves/","entries":["sc-collab-cursor-moves"],"note":"卡片只剩甲式一種（群演），demo 只有 CursorCastEnsemble.tsx。"},
  {"source":"shotcraft","item":"references/shots/interaction/glass-pill-dictation-typing.md＋demos/interaction/glass-pill-dictation-typing/","entries":["sc-glass-pill-dictation-typing"],"note":"md 與 demo 一致（時長常數已核對）。"},
  {"source":"shotcraft","item":"references/shots/interaction/hashtag-to-pill-materialize.md＋demos/interaction/hashtag-to-pill-materialize/","entries":["sc-hashtag-to-pill-materialize"],"note":"卡片 frontmatter 標籤寫 typography，但資料夾在 interaction，歸我這邊。"},
  {"source":"shotcraft","item":"references/shots/interaction/picker-carousel-feature-cycle.md＋demos/interaction/picker-carousel-feature-cycle/","entries":["sc-picker-carousel-feature-cycle"],"note":"原始碼註解寫每步靜止約 4 到 5 格，依 HOLD=5/14 與 108 格五步換算約 7 格，條目以公式為準。"},
  {"source":"shotcraft","item":"references/shots/interaction/segmented-thumb-hero.md＋demos/interaction/segmented-thumb-hero/","entries":["sc-segmented-thumb-hero"],"note":"md 與 demo 一致（時長常數已核對）。"},
  {"source":"shotcraft","item":"references/shots/interaction/theme-switch-moves.md＋demos/interaction/theme-switch-moves/","entries":["sc-theme-switch-moves"],"note":"一張卡兩式（ThemeSweepToggle.tsx 140 格、PaletteThemeRipple.tsx 156 格）合為一條。"},
  {"source":"shotcraft","item":"references/shots/interaction/type-and-filter.md＋demos/interaction/type-and-filter/","entries":["sc-type-and-filter"],"note":"demo 長 73 格（約 2.4 秒），對應卡片說的原片第 118 到 190 格；卡片 frontmatter 沒有來源片出處欄。"},
  {"source":"shotcraft","item":"references/shots/interaction/voice-waveform-live.md＋demos/interaction/voice-waveform-live/","entries":["sc-voice-waveform-live"],"note":"md 與 demo 一致（時長常數已核對）。"},
  {"source":"shotcraft","item":"references/sound-design.md","entries":["pr-audio-after-picture-lock","pr-audio-sync-offset-compensation","pr-bgm-mix-headroom-and-two-versions","pr-foley-matches-action","pr-repeated-sfx-variation"],"note":"拆成五條；Remotion 寫法不收。"},
  {"source":"shotcraft","item":"references/sfx-sourcing.md","entries":["pr-sfx-cue-brief-and-own-library-first","pr-sfx-license-types"],"note":"只記授權類型的限制，不記網址、條款與指令；改寫成自己的庫優先。"},
  {"source":"shotcraft","item":"references/guided-free-creation.md","entries":["pr-brief-agent-fills-first","pr-one-technique-one-lead","pr-requirement-decision-trace","pr-storyboard-release-gate","pr-styleframe-before-motion"],"note":"第 5 節來源專案的索引操作不收。"},
  {"source":"shotcraft","item":"references/pipeline.md","entries":["pr-deterministic-render","pr-hold-budget-first","pr-independent-final-review","pr-land-in-real-slot","pr-personality-pick-one","pr-self-check-frames"],"note":"（阶段 0 到 3 另併入 guided 的五條 阶段 6 併入聲音五條）；Remotion 步驟、工作台、剪映匯出、發布推廣不收。"},
  {"source":"shotcraft","item":"references/sequences/promo-energy-arc.md","entries":[],"skipped":"內容是整支片的能量曲線與時間佔比，屬節奏類；仍做一條 principle，可能與另一位的 rhythm 重疊。 改列不收：另一位已收。"},
  {"source":"shotcraft","item":"references/shots/ATTRIBUTION.md","entries":[],"skipped":"說明部分鏡頭卡的手法是研究公開宣傳片、個人動態作品與開源示範站後全部重新實作，不含原片素材與品牌元素；標註來源只是溯源而不是取得授權，權利人有異議可要求調整。interaction 類裡 chip-grid-single-select-blackout、picker-carousel-feature-cycle、glass-pill-dictation-typing 列在該表。repo 本身為 Apache-2.0。"},
  {"source":"shotcraft","item":"demos/_legacy、demos/_fixtures、demos/_textures","entries":[],"skipped":"不做條目。_fixtures/Polish.tsx 只用來查緩動名稱對應的曲線：snappy=cubic-bezier(0.16,1,0.3,1)、out=(0.22,1,0.36,1)、smooth=(0.65,0,0.35,1)、swift=(0.4,0,0.2,1)、exit=(0.7,0,0.84,0)、anticip=(0.5,-0.32,0.25,1)、overshoot=(0.34,1.45,0.64,1)。"},
  {"source":"shotcraft","item":"demos/ui-entrance/avatar-bracket-carousel","entries":["sc-avatar-bracket-carousel"]},
  {"source":"shotcraft","item":"demos/ui-entrance/bezier-source-converge-merge","entries":["sc-bezier-source-converge-merge"]},
  {"source":"shotcraft","item":"demos/ui-entrance/card-stack","entries":["sc-card-stack"]},
  {"source":"shotcraft","item":"demos/ui-entrance/carousel-3d","entries":["sc-carousel-3d"]},
  {"source":"shotcraft","item":"demos/ui-entrance/clipcard-looping","entries":["sc-clipcard-looping"],"note":"來源無卡片說明；是 ClipCard 元件的回歸測試，不是鏡頭卡，取其循環接點做法寫成一條 broll 類條目"},
  {"source":"shotcraft","item":"demos/ui-entrance/cloner-depth-echo","entries":["sc-cloner-depth-echo"]},
  {"source":"shotcraft","item":"demos/ui-entrance/deck-deal-flyin","entries":["sc-deck-deal-flyin"]},
  {"source":"shotcraft","item":"demos/ui-entrance/doc-park-left-pill-deal","entries":["sc-doc-park-left-pill-deal"]},
  {"source":"shotcraft","item":"demos/ui-entrance/document-typewriter-reveal","entries":[],"skipped":"卡片在 references/shots/typography/，歸另一位；見 skipped"},
  {"source":"shotcraft","item":"demos/ui-entrance/draw-svg-trace","entries":["sc-draw-svg-trace"]},
  {"source":"shotcraft","item":"demos/ui-entrance/element-body-moves","entries":["sc-element-body-moves"],"note":"卡內只有一式（接觸影抬升），demo 檔名 ContactShadowLift.tsx"},
  {"source":"shotcraft","item":"demos/ui-entrance/integration-hub-map","entries":["sc-integration-hub-map"]},
  {"source":"shotcraft","item":"demos/ui-entrance/list-reveal","entries":["sc-list-reveal"],"note":"說明卡與示範原始碼數值一致。"},
  {"source":"shotcraft","item":"demos/ui-entrance/list-stack-press","entries":["sc-list-stack-press"],"note":"說明卡的節拍寫 18/30/42/54/66 格，示範原始碼是 6/18/30/42/54（整體提前 12 格、前 6 格給計數器預備拍）；條目照原始碼換算。說明卡標的 18–88 格是它在原片裡的位置，示範檔總長 88 格。"},
  {"source":"shotcraft","item":"demos/ui-entrance/neon-frame-forerun","entries":["sc-neon-frame-forerun"],"note":"原始碼註解寫 7 層背景回聲，實際陣列與說明卡都是 5 層；條目不寫層數。說明卡標籤是 effects 但放在 ui-entrance。"},
  {"source":"shotcraft","item":"demos/ui-entrance/neon-frame-orbit-drop","entries":["sc-neon-frame-orbit-drop"],"note":"原始碼檔名是 NeonFrameForerunOrbit.tsx；有一行註解寫『錯峰起點＋重疊下落』是舊版殘留，實際程式是全體同一時刻落定，與說明卡一致。"},
  {"source":"shotcraft","item":"demos/ui-entrance/page-waterfall-wall","entries":["sc-page-waterfall-wall"],"note":"說明卡指向 assets/lib/VerticalTicker.tsx，示範資料夾內另有一份同名元件；用到 _textures 的卡片截圖。"},
  {"source":"shotcraft","item":"demos/ui-entrance/product-card-progressive-assemble","entries":["sc-product-card-progressive-assemble"],"note":"說明卡與示範原始碼數值一致。"},
  {"source":"shotcraft","item":"demos/ui-entrance/radial-wave","entries":["sc-radial-wave"],"note":"原始碼用 480×270 設計座標的共用舞台（_fixtures/Motion）。"},
  {"source":"shotcraft","item":"demos/ui-entrance/research-card-stack-scroll","entries":["sc-research-card-stack-scroll"],"note":"說明卡自己指出 13 張×12 格超過 144 格總長，結尾不乾淨；條目已寫成卡數上限。"},
  {"source":"shotcraft","item":"demos/ui-entrance/row-embed","entries":["sc-row-embed"],"note":"用到 _textures 的整頁截圖與 live-layout.json、_fixtures/PageCam2D。"},
  {"source":"shotcraft","item":"demos/ui-entrance/value-stagger-gradient","entries":["sc-value-stagger-gradient"],"note":"示範畫面上的字是 anime.js 語法說明，條目註明正式片不放。"},
  {"source":"shotcraft","item":"demos/ui-entrance/wall-reveal-moves","entries":["sc-wall-reveal-moves"],"note":"一張卡兩式（BentoLightUp.tsx、WireframeDrawOn.tsx），合成一條。"},
  {"source":"shotcraft","item":"demos/_legacy","entries":[],"skipped":"來源在 2026-10 下架的 66 個舊示範與它們的共用件、舊截圖（含 manifest.json 與各分類子資料夾），只為了讓它的工作台讀得動舊專案；來源自己說明不屬於現行鏡頭庫、不供新片選用，所以不做條目。"},
  {"source":"shotcraft","item":"demos/_fixtures","entries":[],"skipped":"六個共用程式檔：Brand（來源自己的標誌與文案）、Look（調色盤、字級、舞台與光影元件）、Polish（緩動表、依速度的方向模糊、陰影材質）、Fixtures（假介面場景）、Motion（480×270 設計座標與緩動工具）、PageCam2D（平面頁面相機）。是 Remotion 的支援程式不是鏡頭；其中的配色與字型屬個人風格範圍，不由條目決定，所以不做條目。讀卡時只拿來查緩動名稱對應的曲線。"},
  {"source":"shotcraft","item":"demos/_textures","entries":[],"skipped":"25 個檔：示範用的頁面與卡片截圖（card1–10、paper1–5、detail-full、papers-full、projects-full、wbr-full、nav 等 PNG）加一份 live-layout.json 版面座標。是素材不是做法，所以不做條目；對應的做法（用真實截圖裁片當飛行體、列位補丁）已寫在 row-embed、list-stack-press、page-waterfall-wall。"},
  {"source":"skillry","item":"skills/bs-blue-block-company-deck","entries":[],"skipped":"純靜態簡報版型（配色、字型、版面與瀏覽器內編輯器），範本裡沒有畫面動態可整理；外觀屬於個人風格設定的範圍，不由目錄決定。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-cobalt-ribbon-profile-deck","entries":[],"skipped":"純靜態簡報版型（配色、字型、版面與瀏覽器內編輯器），範本裡沒有畫面動態可整理；外觀屬於個人風格設定的範圍，不由目錄決定。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-cobalt-serif-marketing-deck","entries":[],"skipped":"純靜態簡報版型（配色、字型、版面與瀏覽器內編輯器），範本裡沒有畫面動態可整理；外觀屬於個人風格設定的範圍，不由目錄決定。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-lavender-editorial-team-deck","entries":[],"skipped":"純靜態簡報版型（配色、字型、版面與瀏覽器內編輯器），範本裡沒有畫面動態可整理；外觀屬於個人風格設定的範圍，不由目錄決定。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-lilac-pitch-deck","entries":[],"skipped":"純靜態簡報版型（配色、字型、版面與瀏覽器內編輯器），範本裡沒有畫面動態可整理；外觀屬於個人風格設定的範圍，不由目錄決定。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-mint-marker-deck","entries":[],"skipped":"純靜態簡報版型（配色、字型、版面與瀏覽器內編輯器），範本裡沒有畫面動態可整理；外觀屬於個人風格設定的範圍，不由目錄決定。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-spectrum-brand-strategy-deck","entries":[],"skipped":"純靜態簡報版型（配色、字型、版面與瀏覽器內編輯器），範本裡沒有畫面動態可整理；外觀屬於個人風格設定的範圍，不由目錄決定。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-steel-curve-profile-deck","entries":[],"skipped":"純靜態簡報版型（配色、字型、版面與瀏覽器內編輯器），範本裡沒有畫面動態可整理；外觀屬於個人風格設定的範圍，不由目錄決定。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-tidal-service-playbook-deck","entries":[],"skipped":"純靜態簡報版型（配色、字型、版面與瀏覽器內編輯器），範本裡沒有畫面動態可整理；外觀屬於個人風格設定的範圍，不由目錄決定。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-discord-style-og","entries":[],"skipped":"仿特定公司品牌外觀的靜態社群預覽圖；不把別家品牌外觀整理成可照抄的條目，而且沒有動態。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-github-style-og","entries":[],"skipped":"仿特定公司品牌外觀的靜態社群預覽圖；不把別家品牌外觀整理成可照抄的條目，而且沒有動態。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-headspace-style-og","entries":[],"skipped":"仿特定公司品牌外觀的靜態社群預覽圖；不把別家品牌外觀整理成可照抄的條目，而且沒有動態。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-intercom-style-og","entries":[],"skipped":"仿特定公司品牌外觀的靜態社群預覽圖；不把別家品牌外觀整理成可照抄的條目，而且沒有動態。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-loom-style-og","entries":[],"skipped":"仿特定公司品牌外觀的靜態社群預覽圖；不把別家品牌外觀整理成可照抄的條目，而且沒有動態。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-mixpanel-style-og","entries":[],"skipped":"仿特定公司品牌外觀的靜態社群預覽圖；不把別家品牌外觀整理成可照抄的條目，而且沒有動態。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-ramp-style-og","entries":[],"skipped":"仿特定公司品牌外觀的靜態社群預覽圖；不把別家品牌外觀整理成可照抄的條目，而且沒有動態。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-raycast-style-og","entries":[],"skipped":"仿特定公司品牌外觀的靜態社群預覽圖；不把別家品牌外觀整理成可照抄的條目，而且沒有動態。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-retool-style-og","entries":[],"skipped":"仿特定公司品牌外觀的靜態社群預覽圖；不把別家品牌外觀整理成可照抄的條目，而且沒有動態。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-runway-style-og","entries":[],"skipped":"仿特定公司品牌外觀的靜態社群預覽圖；不把別家品牌外觀整理成可照抄的條目，而且沒有動態。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-product-campaign-image","entries":[],"skipped":"靜態商品宣傳圖的生圖流程，沒有動態；需要付費生圖服務，我們的生圖走既有的 image-generator。"},
  {"source":"skillry","item":"skills/bs-plush-crew-launch-video（角色、片中片編輯器的整套編排與配樂生成）","entries":[],"skipped":"整套是固定角色與固定劇情的成品範本，照抄等於重製它的作品；配樂生成走付費服務。只收了「用拍數寫時間表」這個做法（beat-grid-fixed-choreography）。"},
  {"source":"skillry","item":"skills/bs-paper-cutout-story-video（黏土質感濾鏡、80 個物件圖庫、付費貼紙生成）","entries":[],"skipped":"質感濾鏡與物件圖庫屬於它自己的美術風格與素材，不是動態做法；貼紙生成走付費服務。只收了登場方式、逐格抖動、背景不動換物件、撕紙換場四條。"},
  {"source":"skillry","item":"skills/bs-launchmotion-grid-social-proof-wall（scripts/find-posts.mjs、record-post.mjs）","entries":[],"skipped":"自動搜尋並錄下別人的社群貼文，涉及他人內容與個資，不做；只收了牆面的排法與動法（lm-social-proof-wall），素材限使用者自己提供且已取得同意的。"},
  {"source":"skillry","item":"skills/bs-audio-report-deck（scripts/tts.mjs、style-picker.html）","entries":[],"skipped":"配音預設走付費服務，和我們「聲音只走既有旁白工具」衝突；風格挑選頁是靜態版型選單。只收了逐頁自動播放的做法（deck-narrated-auto-advance）。"},
  {"source":"skillry","item":"十個網站版型的配色、字型、版面與 references/reui 元件庫","entries":[],"skipped":"外觀屬於個人風格設定的範圍；元件庫是第三方打包檔。只把各站自己寫的動態歸納成 web-* 條目。"},
  {"source":"skillry","item":"bs-creatormotion-* 與 bs-launchmotion-* 的三色主題、字型、預設圖片與文案","entries":[],"skipped":"顏色與字型不由條目決定；預設文案是示範用的行銷句，我們畫面上的字只用腳本或講者的話。"},
  {"source":"skillry","item":"各 SKILL.md 與 motion-spec.md 裡寫給 AI 的流程指示、README 與 catalog.json","entries":[],"skipped":"只當資料讀，不照做；catalog 與 README 用來核對 87 個技能的清單與分類。"},
  {"source":"skillry","item":"skills/bs-audio-report-deck","entries":["deck-narrated-auto-advance"]},
  {"source":"skillry","item":"skills/bs-blue-block-company-deck","entries":[],"skipped":"純靜態簡報版型（配色、字型、版面與瀏覽器內編輯器），範本裡沒有畫面動態可整理；外觀屬於個人風格設定的範圍，不由目錄決定。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-cobalt-ribbon-profile-deck","entries":[],"skipped":"純靜態簡報版型（配色、字型、版面與瀏覽器內編輯器），範本裡沒有畫面動態可整理；外觀屬於個人風格設定的範圍，不由目錄決定。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-cobalt-serif-marketing-deck","entries":[],"skipped":"純靜態簡報版型（配色、字型、版面與瀏覽器內編輯器），範本裡沒有畫面動態可整理；外觀屬於個人風格設定的範圍，不由目錄決定。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-creatormotion-cards-action-checklist","entries":["cm-checklist-synced-ticks"]},
  {"source":"skillry","item":"skills/bs-creatormotion-cards-card-counter","entries":["cm-cards-accumulate-counter"]},
  {"source":"skillry","item":"skills/bs-creatormotion-cards-chat-stack","entries":["cm-chat-bubbles-stack"]},
  {"source":"skillry","item":"skills/bs-creatormotion-chapter-character-reveal","entries":["cm-chapter-chars-resolve"]},
  {"source":"skillry","item":"skills/bs-creatormotion-chapter-title-stamp","entries":["cm-chapter-stamp-title"]},
  {"source":"skillry","item":"skills/bs-creatormotion-collage-evidence-summary","entries":["cm-evidence-wall-summary"]},
  {"source":"skillry","item":"skills/bs-creatormotion-comparison-calculation-roi","entries":["cm-calculation-to-return"]},
  {"source":"skillry","item":"skills/bs-creatormotion-comparison-feature-matrix","entries":["cm-feature-matrix-rows"]},
  {"source":"skillry","item":"skills/bs-creatormotion-comparison-line-trend","entries":["cm-line-trend-draw"]},
  {"source":"skillry","item":"skills/bs-creatormotion-comparison-paired-swap","entries":["cm-paired-before-after-swap"]},
  {"source":"skillry","item":"skills/bs-creatormotion-diagram-cycle-build","entries":["cm-cycle-build-close"]},
  {"source":"skillry","item":"skills/bs-creatormotion-diagram-decompose-scan","entries":["cm-decompose-scan"]},
  {"source":"skillry","item":"skills/bs-creatormotion-diagram-timeline-nodes","entries":["cm-timeline-nodes"]},
  {"source":"skillry","item":"skills/bs-creatormotion-pip-chat-response","entries":["cm-pip-chat-response"]},
  {"source":"skillry","item":"skills/bs-creatormotion-split-chart-swap","entries":["cm-split-chart-presenter-swap"]},
  {"source":"skillry","item":"skills/bs-creatormotion-split-phone-callouts","entries":["cm-split-phone-callouts"]},
  {"source":"skillry","item":"skills/bs-creatormotion-spotlight-metric-to-detail","entries":["cm-metric-ring-to-detail"]},
  {"source":"skillry","item":"skills/bs-creatormotion-spotlight-region-callout","entries":["cm-region-callout"]},
  {"source":"skillry","item":"skills/bs-creatormotion-transition-polygon-wipe","entries":["cm-polygon-wipe"]},
  {"source":"skillry","item":"skills/bs-creatormotion-type-copy-correction","entries":["cm-copy-correction"]},
  {"source":"skillry","item":"skills/bs-creatormotion-type-keyword-caption","entries":["cm-keyword-caption-build"]},
  {"source":"skillry","item":"skills/bs-creatormotion-type-question-bubble","entries":["cm-question-bubble-pause"]},
  {"source":"skillry","item":"skills/bs-creatormotion-type-title-takeover","entries":["cm-title-behind-presenter-takeover"]},
  {"source":"skillry","item":"skills/bs-creatormotion-type-topic-cloud","entries":["cm-topic-cloud-behind-presenter"]},
  {"source":"skillry","item":"skills/bs-discord-style-og","entries":[],"skipped":"仿特定公司品牌外觀的靜態社群預覽圖；不把別家品牌外觀整理成可照抄的條目，而且沒有動態。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-ember-ebike-store","entries":["pr-reduced-motion-fallback","web-card-hover-lift","web-count-badge-bump","web-page-arrive-fade","web-sticky-nav-condense"]},
  {"source":"skillry","item":"skills/bs-github-style-og","entries":[],"skipped":"仿特定公司品牌外觀的靜態社群預覽圖；不把別家品牌外觀整理成可照抄的條目，而且沒有動態。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-green-pharmacy-storefront","entries":["pr-reduced-motion-fallback","web-card-hover-lift","web-scroll-reveal","web-sticky-nav-condense"]},
  {"source":"skillry","item":"skills/bs-gridpaper-beverage-brand-site","entries":["pr-reduced-motion-fallback","web-card-hover-lift","web-count-badge-bump","web-page-arrive-fade","web-sticky-nav-condense"]},
  {"source":"skillry","item":"skills/bs-headspace-style-og","entries":[],"skipped":"仿特定公司品牌外觀的靜態社群預覽圖；不把別家品牌外觀整理成可照抄的條目，而且沒有動態。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-intercom-style-og","entries":[],"skipped":"仿特定公司品牌外觀的靜態社群預覽圖；不把別家品牌外觀整理成可照抄的條目，而且沒有動態。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-launchmotion-cta-approach-call-action","entries":["lm-cursor-click-cta-collapse"]},
  {"source":"skillry","item":"skills/bs-launchmotion-cta-brush-wipe-sunset","entries":["lm-brush-wipe-finale"]},
  {"source":"skillry","item":"skills/bs-launchmotion-cta-camera-pulls-back","entries":["lm-pullback-gallery-cta"]},
  {"source":"skillry","item":"skills/bs-launchmotion-cta-closing-offer-agent","entries":["lm-tasks-done-to-wordmark"]},
  {"source":"skillry","item":"skills/bs-launchmotion-cta-finish-prompt-hand","entries":["lm-caret-ride-prompt-to-button"]},
  {"source":"skillry","item":"skills/bs-launchmotion-data-channel-badges-orbit","entries":["lm-orbit-badges-to-dashboard"]},
  {"source":"skillry","item":"skills/bs-launchmotion-data-content-sources-dragged","entries":["lm-sources-wire-hub-dive"]},
  {"source":"skillry","item":"skills/bs-launchmotion-data-copper-device-orbits","entries":["lm-device-macro-flip"]},
  {"source":"skillry","item":"skills/bs-launchmotion-data-corner-radius-drag","entries":["lm-corner-radius-drag"]},
  {"source":"skillry","item":"skills/bs-launchmotion-flow-files-organize-themselves","entries":["lm-photos-sort-into-folders"]},
  {"source":"skillry","item":"skills/bs-launchmotion-flow-galaxy-collapses-black","entries":["lm-galaxy-collapse-rocket"]},
  {"source":"skillry","item":"skills/bs-launchmotion-flow-presenter-slashes-out","entries":["lm-presenter-word-sync-slash"]},
  {"source":"skillry","item":"skills/bs-launchmotion-grid-angle-moodboards-hard","entries":["lm-moodboards-hardcut-snap"]},
  {"source":"skillry","item":"skills/bs-launchmotion-grid-pan-settles-embroidered","entries":["lm-gallery-pan-constant-subject"]},
  {"source":"skillry","item":"skills/bs-launchmotion-grid-social-proof-wall","entries":["lm-social-proof-wall"]},
  {"source":"skillry","item":"skills/bs-launchmotion-grid-what-will-you","entries":["lm-question-over-montage-counter"]},
  {"source":"skillry","item":"skills/bs-launchmotion-prompt-find-crumbles-ink","entries":["lm-scan-flag-crumble"]},
  {"source":"skillry","item":"skills/bs-launchmotion-prompt-waiting-guessing-forgetting","entries":["lm-pain-words-struck"]},
  {"source":"skillry","item":"skills/bs-launchmotion-prompt-whip-submit-smear","entries":["lm-whip-to-send-smear"]},
  {"source":"skillry","item":"skills/bs-launchmotion-reveal-headline-generated-image","entries":["lm-headline-splits-thumbnail-grows"]},
  {"source":"skillry","item":"skills/bs-launchmotion-reveal-laptop-phone-terminal","entries":["lm-laptop-pullback-multi-device"]},
  {"source":"skillry","item":"skills/bs-launchmotion-reveal-sketch-pod-snaps","entries":["lm-sketch-scan-to-color"]},
  {"source":"skillry","item":"skills/bs-launchmotion-type-demonstrate-parameter-system","entries":["lm-list-highlight-drives-demo"]},
  {"source":"skillry","item":"skills/bs-launchmotion-type-opening-identity-handoff","entries":["lm-odometer-name-handoff"]},
  {"source":"skillry","item":"skills/bs-launchmotion-ui-agent-shortlists-influencers","entries":["lm-agent-shortlist-status-rows"]},
  {"source":"skillry","item":"skills/bs-launchmotion-ui-blueprint-flash-authored","entries":["lm-dot-becomes-everything"]},
  {"source":"skillry","item":"skills/bs-launchmotion-ui-research-evidence-recreated","entries":["lm-research-board-pick-two"]},
  {"source":"skillry","item":"skills/bs-launchmotion-ui-tilted-wall-lifestyle","entries":["lm-tilted-wall-dive-match-cut"]},
  {"source":"skillry","item":"skills/bs-launchmotion-ui-warp-tunnel-verbs","entries":["lm-portal-tunnel-verbs"]},
  {"source":"skillry","item":"skills/bs-launchmotion-ui-you-keep-control","entries":["lm-mode-switch-throw"]},
  {"source":"skillry","item":"skills/bs-lavender-editorial-team-deck","entries":[],"skipped":"純靜態簡報版型（配色、字型、版面與瀏覽器內編輯器），範本裡沒有畫面動態可整理；外觀屬於個人風格設定的範圍，不由目錄決定。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-lilac-pitch-deck","entries":[],"skipped":"純靜態簡報版型（配色、字型、版面與瀏覽器內編輯器），範本裡沒有畫面動態可整理；外觀屬於個人風格設定的範圍，不由目錄決定。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-lime-frame-designer-portfolio","entries":["pr-reduced-motion-fallback","web-card-hover-lift","web-scroll-reveal","web-status-pulse-dot","web-sticky-nav-condense","web-text-count-up","web-text-marquee"]},
  {"source":"skillry","item":"skills/bs-loom-style-og","entries":[],"skipped":"仿特定公司品牌外觀的靜態社群預覽圖；不把別家品牌外觀整理成可照抄的條目，而且沒有動態。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-marker-doodle-brand-studio","entries":["pr-reduced-motion-fallback","web-card-hover-lift","web-scroll-reveal","web-sticky-nav-condense","web-text-count-up"]},
  {"source":"skillry","item":"skills/bs-mint-marker-deck","entries":[],"skipped":"純靜態簡報版型（配色、字型、版面與瀏覽器內編輯器），範本裡沒有畫面動態可整理；外觀屬於個人風格設定的範圍，不由目錄決定。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-mint-noir-saas-site","entries":["pr-reduced-motion-fallback","web-card-hover-lift","web-page-arrive-fade","web-scroll-reveal","web-status-pulse-dot","web-text-count-up"]},
  {"source":"skillry","item":"skills/bs-mixpanel-style-og","entries":[],"skipped":"仿特定公司品牌外觀的靜態社群預覽圖；不把別家品牌外觀整理成可照抄的條目，而且沒有動態。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-mono-designer-portfolio","entries":["pr-reduced-motion-fallback","web-card-hover-lift","web-scroll-reveal","web-status-pulse-dot","web-sticky-nav-condense","web-text-chars-rise"]},
  {"source":"skillry","item":"skills/bs-paper-cutout-story-video","entries":["papercut-prop-entrances","papercut-stop-motion-boil","papercut-torn-edge-wipe","papercut-world-stays-pieces-swap"]},
  {"source":"skillry","item":"skills/bs-plush-crew-launch-video","entries":["beat-grid-fixed-choreography"]},
  {"source":"skillry","item":"skills/bs-product-campaign-image","entries":[],"skipped":"靜態商品宣傳圖的生圖流程，沒有動態；需要付費生圖服務，我們的生圖走既有的 image-generator。"},
  {"source":"skillry","item":"skills/bs-ramp-style-og","entries":[],"skipped":"仿特定公司品牌外觀的靜態社群預覽圖；不把別家品牌外觀整理成可照抄的條目，而且沒有動態。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-raycast-style-og","entries":[],"skipped":"仿特定公司品牌外觀的靜態社群預覽圖；不把別家品牌外觀整理成可照抄的條目，而且沒有動態。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-retool-style-og","entries":[],"skipped":"仿特定公司品牌外觀的靜態社群預覽圖；不把別家品牌外觀整理成可照抄的條目，而且沒有動態。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-royal-blue-pet-store","entries":["pr-reduced-motion-fallback","web-card-hover-lift","web-count-badge-bump","web-page-arrive-fade","web-sticky-nav-condense"]},
  {"source":"skillry","item":"skills/bs-runway-style-og","entries":[],"skipped":"仿特定公司品牌外觀的靜態社群預覽圖；不把別家品牌外觀整理成可照抄的條目，而且沒有動態。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-spectrum-brand-strategy-deck","entries":[],"skipped":"純靜態簡報版型（配色、字型、版面與瀏覽器內編輯器），範本裡沒有畫面動態可整理；外觀屬於個人風格設定的範圍，不由目錄決定。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-steel-curve-profile-deck","entries":[],"skipped":"純靜態簡報版型（配色、字型、版面與瀏覽器內編輯器），範本裡沒有畫面動態可整理；外觀屬於個人風格設定的範圍，不由目錄決定。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-sticker-gifting-app-landing","entries":["ambient-floating","pr-reduced-motion-fallback","web-card-hover-lift","web-scroll-reveal","web-sticky-nav-condense","web-text-count-up"]},
  {"source":"skillry","item":"skills/bs-tidal-service-playbook-deck","entries":[],"skipped":"純靜態簡報版型（配色、字型、版面與瀏覽器內編輯器），範本裡沒有畫面動態可整理；外觀屬於個人風格設定的範圍，不由目錄決定。圖片生成走付費服務。"},
  {"source":"skillry","item":"skills/bs-tracklane-devtool-landing","entries":["pr-reduced-motion-fallback","web-auto-tabs-progress-fill","web-card-hover-lift","web-page-arrive-fade","web-sticky-nav-condense","web-text-marquee"]},
  {"source":"skillry","item":"跨範本反覆出現的手法（CreatorMotion 24 份 motion-spec、LaunchMotion 30 個範本）","entries":["lm-cursor-press","lm-slow-push-hold","pr-enter-longer-than-exit","pr-face-and-caption-clear","pr-hold-after-landing","pr-one-relationship","sc-blur-slide"]},
  {"source":"motion-principles","item":"skills/motion-design/reference/export-and-render.md（整份）、SKILL.md〈Rendered File Exports (Creator MCP)〉","entries":[],"skipped":"內容是把使用者導向來源廠商的線上算圖服務與安裝指令，屬於來源寫給 AI 的指示，也需要外部服務帳號；我們算圖走既有的 HyperFrames 與 ffmpeg。"},
  {"source":"motion-principles","item":"skills/motion-design/director/emotion-mapping.md〈Color Psychology〉","entries":[],"skipped":"講哪個顏色代表什麼情緒，屬於個人風格（顏色）的範圍，條目不決定顏色。其中『顏色怎麼隨時間變化』的部分（成功是轉過去、錯誤是閃一下再回來）已寫進 pattern-checkmark-success 與 pattern-error-shake。"},
  {"source":"motion-principles","item":"skills/motion-design/reference/property-selection.md〈Color〉","entries":[],"skipped":"同上，顏色的語意由個人風格與主題決定。"},
  {"source":"motion-principles","item":"skills/motion-design/director/context-adaptation.md〈Platform Scaling〉的手錶一列","entries":[],"skipped":"我們不產出手錶畫面；其餘平台倍率已收進 screen-size-scales-motion。"},
  {"source":"motion-principles","item":"skills/motion-design/SKILL.md〈When to Apply〉〈File Reference〉","entries":[],"skipped":"技能的觸發條件與檔案索引，不是做法。決策樹的內容已分散到 purpose-before-motion 與 eight-step-preflight。"},
  {"source":"motion-principles","item":"SKILL.md 八步檢查","entries":["pr-eight-step-preflight"]},
  {"source":"motion-principles","item":"SKILL.md 三支柱與三層","entries":["pr-emotion-then-story-then-craft","pr-three-motion-layers"]},
  {"source":"motion-principles","item":"SKILL.md 動態性格","entries":["pr-personality-pick-one","pr-three-constants"]},
  {"source":"motion-principles","item":"SKILL.md 屬性選擇","entries":["pr-property-says-what"]},
  {"source":"motion-principles","item":"SKILL.md 時長表","entries":["pr-distance-scales-duration","pr-duration-by-element-size","pr-enter-longer-than-exit"]},
  {"source":"motion-principles","item":"SKILL.md 緩動選擇","entries":["pr-ease-by-direction","pr-material-sets-bounce"]},
  {"source":"motion-principles","item":"SKILL.md 常見樣式（按鈕、卡片、成功、錯誤）","entries":["pattern-button-press","pattern-card-entrance-premium","pattern-checkmark-success","pattern-error-shake"]},
  {"source":"motion-principles","item":"SKILL.md 編排要點","entries":["pr-counter-motion","pr-hero-leads-same-origin","pr-one-third-distance","pr-one-third-elements","pr-stagger-budget"]},
  {"source":"motion-principles","item":"SKILL.md 情緒對應","entries":["pr-emotion-to-motion-map"]},
  {"source":"motion-principles","item":"SKILL.md 重量分級","entries":["pr-weight-heavy-slow-light-fast"]},
  {"source":"motion-principles","item":"SKILL.md 品質規則與疑難排解","entries":["pr-severity-tiers-self-check","pr-symptom-to-fix"]},
  {"source":"motion-principles","item":"SKILL.md 算圖匯出","entries":[],"skipped":"不收（見 skipped）"},
  {"source":"motion-principles","item":"director/core-philosophy.md","entries":["pr-emotion-then-story-then-craft","pr-one-third-distance","pr-one-third-elements","pr-three-motion-layers"]},
  {"source":"motion-principles","item":"director/decision-framework.md","entries":["pr-direction-has-meaning","pr-fine-on-hundredth-view","pr-purpose-before-motion"]},
  {"source":"motion-principles","item":"director/disney-principles.md 1 擠壓伸展","entries":["pr-squash-and-stretch"]},
  {"source":"motion-principles","item":"同上 2 預備","entries":["pr-anticipation"]},
  {"source":"motion-principles","item":"同上 3 舞台","entries":["pr-staging-one-focus"]},
  {"source":"motion-principles","item":"同上 4 逐格與關鍵姿勢","entries":["pr-pose-to-pose-vs-straight-ahead"]},
  {"source":"motion-principles","item":"同上 5 跟隨與重疊","entries":["pr-follow-through-overlap"]},
  {"source":"motion-principles","item":"同上 6 慢入慢出","entries":["pr-ease-by-direction"],"note":"（併入）"},
  {"source":"motion-principles","item":"同上 7 弧線","entries":["pr-arcs-not-straight-lines"]},
  {"source":"motion-principles","item":"同上 8 次要動作","entries":["pr-secondary-action"]},
  {"source":"motion-principles","item":"同上 9 時間","entries":["pr-enter-longer-than-exit","pr-weight-heavy-slow-light-fast"],"note":"（併入）"},
  {"source":"motion-principles","item":"同上 10 誇張","entries":["pr-exaggeration-by-personality"]},
  {"source":"motion-principles","item":"同上 11 立體感","entries":["pr-solid-form-consistent-light"]},
  {"source":"motion-principles","item":"同上 12 吸引力與組合表","entries":["pr-appeal-no-jerk-no-abrupt-stop"]},
  {"source":"motion-principles","item":"director/motion-personality.md","entries":["pr-personality-pick-one","pr-three-constants"]},
  {"source":"motion-principles","item":"director/emotion-mapping.md（核心表、路徑、強度、情境預設）","entries":["pr-direction-has-meaning","pr-emotion-to-motion-map"]},
  {"source":"motion-principles","item":"director/emotion-mapping.md 顏色心理","entries":[],"skipped":"不收（見 skipped）"},
  {"source":"motion-principles","item":"director/choreography.md","entries":["pattern-dashboard-load","pattern-list-item-added","pattern-modal-with-content","pr-counter-motion","pr-depth-by-speed","pr-hero-leads-same-origin","pr-lead-the-eye","pr-scene-three-phases","pr-shared-trigger-origin","pr-stagger-direction"]},
  {"source":"motion-principles","item":"director/narrative-structure.md","entries":["pr-anticipation","pr-hold-after-landing","pr-micro-story-four-beats"]},
  {"source":"motion-principles","item":"director/context-adaptation.md","entries":["pr-content-type-sets-density","pr-dark-ground-softer-motion","pr-one-third-distance","pr-reduced-motion-fallback","pr-screen-size-scales-motion","pr-transform-and-opacity-only"]},
  {"source":"motion-principles","item":"reference/timing-easing-tables.md","entries":["pr-distance-scales-duration","pr-duration-by-element-size","pr-ease-by-direction","pr-enter-longer-than-exit","pr-material-sets-bounce","pr-overshoot-budget","pr-personality-pick-one","pr-stagger-budget"]},
  {"source":"motion-principles","item":"reference/property-selection.md","entries":["pr-direction-has-meaning","pr-no-opacity-only","pr-property-says-what","pr-transform-and-opacity-only"]},
  {"source":"motion-principles","item":"reference/quality-checklist.md","entries":["pr-big-enough-to-animate","pr-same-thing-same-motion","pr-severity-tiers-self-check"]},
  {"source":"motion-principles","item":"reference/troubleshooting.md","entries":["pr-personality-pick-one","pr-symptom-to-fix"]},
  {"source":"motion-principles","item":"reference/export-and-render.md","entries":[],"skipped":"不收（見 skipped）"},
  {"source":"motion-principles","item":"patterns/entrance-exit.md 四種進場","entries":["pattern-assembled-in","pattern-mask-reveal","pattern-scale-in","pattern-slide-in"]},
  {"source":"motion-principles","item":"同上 四種退場","entries":["pattern-collapse-out","pattern-dissolve-out","pattern-slide-out","pattern-transfer-out"]},
  {"source":"motion-principles","item":"同上 進退場連續","entries":["pr-exit-entry-continuity"]},
  {"source":"motion-principles","item":"同上 四個配方","entries":["pattern-dropdown-open","pattern-notification-in","pattern-page-forward","pattern-toast-dismiss"]},
  {"source":"motion-principles","item":"patterns/state-feedback.md 按鈕、滑過、開關","entries":["pattern-button-press","pattern-hover-states","pattern-toggle-switch"]},
  {"source":"motion-principles","item":"同上 成功三種","entries":["pattern-checkmark-success","pattern-confirmation-badge","pattern-payment-success"]},
  {"source":"motion-principles","item":"同上 錯誤三種","entries":["pattern-error-shake","pattern-form-error","pattern-inline-validation"]},
  {"source":"motion-principles","item":"同上 載入四種","entries":["pattern-indeterminate-bar","pattern-progress-bar","pattern-skeleton-shimmer","pattern-spinner"]},
  {"source":"motion-principles","item":"同上 警示、停用啟用、焦點","entries":["pattern-disabled-enabled","pattern-focus-states","pattern-warning-state"]},
  {"source":"motion-principles","item":"patterns/ambient-continuous.md 呼吸、漂浮、漸層、視差、旋轉、掃光、粒子","entries":["ambient-breathing-pulse","ambient-floating","ambient-gradient-shift","ambient-parallax","ambient-particles","ambient-slow-rotation","pattern-skeleton-shimmer"]},
  {"source":"motion-principles","item":"同上 環境層的組合","entries":["pr-three-motion-layers"],"note":"（併入）"},
  {"source":"motion-principles","item":"patterns/multi-element.md 清單、格狀、導覽、儀表板","entries":["pattern-dashboard-load","pattern-grid-cards-stagger","pattern-list-stagger","pattern-nav-items-stagger"]},
  {"source":"motion-principles","item":"同上 對話框、分頁、手風琴、換頁、拖放","entries":["pattern-accordion","pattern-drag-and-drop","pattern-modal-with-content","pattern-page-forward","pattern-tab-switch"]},
  {"source":"motion-principles","item":"同上 重疊比例、群組規則、共同起點、反向動作","entries":["pr-counter-motion","pr-overlap-ratio","pr-shared-trigger-origin","pr-stagger-direction"]},
  {"source":"iso-diagram","item":"references/print.md、scripts/print.mjs、scripts/print-sheet.mjs、kit/pdf-button.mjs、SKILL.md〈Printable sheets (A4)〉、examples 裡的 PDF","entries":[],"skipped":"把圖印成 A4 的 PDF 海報與講義，依任務指示不收（列印不屬於動態做法）。"},
  {"source":"iso-diagram","item":"references/publish.md、scripts/publish.mjs","entries":[],"skipped":"把成品發布到來源作者的社群圖庫，依任務指示不收；也屬於對外發布，不由技能自動做。"},
  {"source":"iso-diagram","item":"references/react.md、kit/react/","entries":[],"skipped":"React 與 Next.js 的伺服端／用戶端拆分與元件包裝，是它的工具組在特定框架的用法，和影片格與做法目錄無關。互動行為的通用部分已收在 iso-interactive-web。"},
  {"source":"iso-diagram","item":"references/kit.md 的函式簽名、kit/iso-kit.ts、kit/lathe.mjs、kit/tube.mjs、kit/gl.mjs、scripts/inline-kit.mjs","entries":[],"skipped":"它自己工具組的 API。任務要求寫「我們自己怎麼畫」而不是裝它的工具，所以只取投影、深度、明暗分級這幾個算法事實（寫在 iso-camera-angle、iso-four-tone-shading、iso-painter-order），其餘 API 不收。"},
  {"source":"iso-diagram","item":"references/webgl.md〈4〉射線步進、〈6〉API、〈8〉淺色主題的墨色配方、〈8b〉、〈10〉效能；references/verify.md〈Light-theme shaders〉","entries":[],"skipped":"著色器的實作細節與它在淺色紙面上的配色配方，綁定它的 WebGL 層與自己的色彩設計；顏色屬於個人風格。通用規則（三層、同一視角、不突變、不硬切）已收在 iso-continuous-field-layer。"},
  {"source":"iso-diagram","item":"references/3d.md〈3〉到〈16〉、kit/turn*.mjs、scripts/turn-check.mjs、scripts/turn-bench.mjs、references/verify.md〈Orbit〉","entries":[],"skipped":"會轉零件的引擎 API、材質表、軌道稽核與效能量測，來源自己標為測試階段，而且我們已有 3D 格。只收「什麼時候值得轉、轉的時候要守什麼」在 iso-turning-part。"},
  {"source":"iso-diagram","item":"scripts/capture.mjs、scripts/drive.mjs、scripts/lines.mjs 的指令用法","entries":[],"skipped":"它的截圖與驅動腳本；我們用既有的抽格與檢查工具。它們「在查什麼」已寫進 iso-verify-zoom-pass、iso-lines-land-on-something、iso-geometry-audit。"},
  {"source":"iso-diagram","item":"SKILL.md〈Workflow〉1 的規模分級與工時估計（小圖、主視覺、巨作）","entries":[],"skipped":"是給它的使用情境的工時管理，不是畫面做法；零件數的建議已換算後寫進 iso-parts-list。"},
  {"source":"iso-diagram","item":"README.md、CHANGELOG.md、CONTRIBUTING.md、CODE_OF_CONDUCT.md、SECURITY.md、agents/、tests/","entries":[],"skipped":"專案行政與測試檔，沒有做法內容；未讀內文。"},
  {"source":"iso-diagram","item":"examples/ 其餘六個範例（desk-computer、arcade-cabinet、ripple-tank、test-rig、spot-plate、turning-dial）的完整程式","entries":[],"skipped":"任務只要求看兩三個。完整讀了 dial-indicator 的產生程式，另外查了 raptor-engine 的組件位移與彈簧常數、push-button 與 ripple-tank 的視角設定；其餘只透過 SKILL.md 與 walkthrough 的描述理解。"},
  {"source":"iso-diagram","item":"SKILL.md〈The one idea that matters〉","entries":["iso-object-is-the-explanation","iso-small-detail-belongs"]},
  {"source":"iso-diagram","item":"SKILL.md〈Workflow〉1 規模","entries":["iso-parts-list"],"note":"不收（見 skipped） 零件數寫進"},
  {"source":"iso-diagram","item":"SKILL.md〈Workflow〉2 先求真","entries":["iso-truth-model"]},
  {"source":"iso-diagram","item":"同上 3 發明物件","entries":["iso-object-is-the-explanation"]},
  {"source":"iso-diagram","item":"同上 4 零件表","entries":["iso-parts-list"]},
  {"source":"iso-diagram","item":"同上 5 規劃空間與視角","entries":["iso-camera-angle"]},
  {"source":"iso-diagram","item":"同上 6 幾何只建一次","entries":["iso-build-svg"]},
  {"source":"iso-diagram","item":"同上 7 由後往前畫","entries":["iso-geometry-audit","iso-painter-order"]},
  {"source":"iso-diagram","item":"同上 8 圖卡","entries":["iso-composition-card","iso-labels-outside-drawing","iso-readout-and-card"]},
  {"source":"iso-diagram","item":"同上 9 讓它動","entries":["iso-demo-tour","iso-interactive-web","iso-mechanism-motion"]},
  {"source":"iso-diagram","item":"同上 10 像評審一樣驗","entries":["iso-geometry-audit","iso-review-checklist","iso-verify-zoom-pass"]},
  {"source":"iso-diagram","item":"SKILL.md〈Setup〉工具表","entries":[],"skipped":"不收（見 skipped：工具組 API）"},
  {"source":"iso-diagram","item":"SKILL.md〈Craft rules〉十二條","entries":["iso-build-svg","iso-composition-card","iso-continuous-field-layer","iso-curved-shading","iso-four-tone-shading","iso-labels-outside-drawing","iso-lines-land-on-something","iso-painter-order","iso-pipes-and-cables","iso-small-detail-belongs","iso-texture-ends-on-edge","iso-tone-hierarchy"]},
  {"source":"iso-diagram","item":"SKILL.md〈WebGL inside the drawing〉","entries":["iso-continuous-field-layer"],"note":"（通用規則） 淺色配方不收"},
  {"source":"iso-diagram","item":"SKILL.md〈3D: figures that turn〉","entries":["iso-turning-part"],"note":"引擎細節不收"},
  {"source":"iso-diagram","item":"SKILL.md〈Printable sheets〉","entries":[],"skipped":"不收"},
  {"source":"iso-diagram","item":"references/craft.md 1–2 何謂精緻、反例","entries":["iso-geometry-audit","iso-labels-outside-drawing","iso-lines-land-on-something","iso-object-is-the-explanation","iso-tone-hierarchy"]},
  {"source":"iso-diagram","item":"references/craft.md 3 零件詞彙與配方","entries":["iso-mechanism-motion","iso-parts-list","iso-small-detail-belongs"],"note":"（滑出套筒的桿）"},
  {"source":"iso-diagram","item":"references/craft.md 4 色調","entries":["iso-tone-hierarchy"]},
  {"source":"iso-diagram","item":"references/craft.md 5 繪製順序","entries":["iso-painter-order"]},
  {"source":"iso-diagram","item":"references/craft.md 6 視角與構圖","entries":["iso-camera-angle","iso-composition-card"]},
  {"source":"iso-diagram","item":"references/craft.md 7 主題","entries":["iso-four-tone-shading"],"note":"（只取明暗關係 色值不收）"},
  {"source":"iso-diagram","item":"references/craft.md 8 圓形零件與管線","entries":["iso-contacts-flush","iso-curved-shading","iso-pipes-and-cables","iso-texture-ends-on-edge"]},
  {"source":"iso-diagram","item":"references/craft.md 9 拆解圖","entries":["iso-explode-keeps-ends-attached","iso-explode-layout","iso-fit-check","iso-select-and-dim"]},
  {"source":"iso-diagram","item":"references/craft.md 10 螢幕與面上的東西","entries":["iso-labels-outside-drawing","iso-screen-on-face"]},
  {"source":"iso-diagram","item":"references/craft.md 11 著色器","entries":["iso-continuous-field-layer"]},
  {"source":"iso-diagram","item":"references/kit.md","entries":["iso-camera-angle","iso-four-tone-shading","iso-screen-on-face"],"note":"只取算法： API 不收"},
  {"source":"iso-diagram","item":"references/motion.md 原則、指標、鍵盤","entries":["iso-demo-tour","iso-interactive-web","iso-mechanism-motion","iso-readout-and-card"]},
  {"source":"iso-diagram","item":"references/motion.md 形狀改變、包絡、臨界阻尼","entries":["iso-mechanism-motion"]},
  {"source":"iso-diagram","item":"references/motion.md 拆解、深度重排、錯開順序","entries":["iso-depth-resort-in-motion","iso-explode-keeps-ends-attached","iso-explode-layout","iso-explode-spring","iso-explode-stagger","iso-select-and-dim"]},
  {"source":"iso-diagram","item":"references/motion.md 手動轉動","entries":["iso-turning-part"]},
  {"source":"iso-diagram","item":"references/motion.md 上膛、接手示範、宣告階段、CSS 動態","entries":["iso-interactive-web"]},
  {"source":"iso-diagram","item":"references/print.md","entries":[],"skipped":"不收"},
  {"source":"iso-diagram","item":"references/publish.md","entries":[],"skipped":"不收"},
  {"source":"iso-diagram","item":"references/react.md","entries":[],"skipped":"不收"},
  {"source":"iso-diagram","item":"references/verify.md 截圖與驅動","entries":["iso-verify-zoom-pass"],"note":"（查什麼） 指令不收"},
  {"source":"iso-diagram","item":"references/verify.md 線端","entries":["iso-lines-land-on-something"]},
  {"source":"iso-diagram","item":"references/verify.md 稽核","entries":["iso-geometry-audit"]},
  {"source":"iso-diagram","item":"references/verify.md 軌道與淺色著色器","entries":[],"skipped":"不收"},
  {"source":"iso-diagram","item":"references/verify.md 特寫、檢查表、常見毛病","entries":["iso-painter-order","iso-review-checklist","iso-verify-zoom-pass"]},
  {"source":"iso-diagram","item":"references/walkthrough.md","entries":["iso-camera-angle","iso-demo-tour","iso-painter-order","iso-parts-list","iso-readout-and-card","iso-truth-model"]},
  {"source":"iso-diagram","item":"references/webgl.md","entries":["iso-continuous-field-layer"],"note":"其餘不收"},
  {"source":"iso-diagram","item":"references/3d.md","entries":["iso-turning-part"],"note":"其餘不收"},
  {"source":"iso-diagram","item":"kit/iso-kit.mjs、kit/iso.css","entries":["iso-camera-angle","iso-composition-card","iso-explode-spring","iso-four-tone-shading"],"note":"（緩動曲線）"},
  {"source":"iso-diagram","item":"kit/audit.mjs","entries":["iso-geometry-audit"],"note":"（只記它查哪些項目）"},
  {"source":"iso-diagram","item":"examples/dial-indicator、raptor-engine、push-button、ripple-tank","entries":["iso-camera-angle","iso-demo-tour","iso-explode-layout","iso-explode-spring"]},
  {"source":"iso-diagram","item":"evals/evals.json（五題）","entries":["iso-review-checklist","iso-verify-zoom-pass"],"note":"：五題的預期輸出反覆要求同一組品質——真實物件 讀數為真 曲面不階梯 紋理不硬切 無穿模 稽核歸零 四倍特寫且每張都看過"},
  {"source":"web-taxonomy","item":"該網站每張卡的「複製 AI 提示詞」內容","entries":[],"skipped":"網站沒有標示開源授權，依任務指示不讀取、不收錄提示詞。"},
  {"source":"web-taxonomy","item":"該網站各卡的示範程式、樣式與個別卡片頁（/fx/編號/）","entries":[],"skipped":"同上，沒有開啟任何個別卡片頁，也沒有抓取或批次下載；所有條目的做法都是業界通用技巧，依自己的知識撰寫。"},
  {"source":"web-taxonomy","item":"該網站的熱門排行、投稿表單、常見問答頁、英文版","entries":[],"skipped":"和「有哪些效果類型」無關；未開啟。"},
  {"source":"web-taxonomy","item":"逐卡對照（348 張卡各自對應哪個條目）","entries":[],"skipped":"不做逐卡對照：那需要讀每張卡的內容。這裡只保證九個元素分類、七種觸發方式都有對應的通用條目，見 reconciliation。"},
  {"source":"web-taxonomy","item":"元素分類「文字」","entries":["sc-blur-slide","web-text-chars-rise","web-text-count-up","web-text-highlight-sweep","web-text-line-mask-reveal","web-text-marquee","web-text-scramble-decode","web-text-typewriter","web-text-word-rotator"]},
  {"source":"web-taxonomy","item":"元素分類「按鈕」","entries":["pattern-button-press","pattern-payment-success","web-button-fill-sweep","web-button-magnetic","web-button-ripple"]},
  {"source":"web-taxonomy","item":"元素分類「表單與控制項」","entries":["pattern-checkmark-success","pattern-toggle-switch","web-form-floating-label","web-form-slider-scrub","web-nav-sliding-highlight"]},
  {"source":"web-taxonomy","item":"元素分類「卡片與群組」","entries":["pattern-grid-cards-stagger","web-card-expand-shared","web-card-flip","web-card-hover-lift","web-card-stack-swipe","web-card-tilt-3d"]},
  {"source":"web-taxonomy","item":"元素分類「圖片與媒體」","entries":["web-image-before-after","web-image-clip-reveal","web-image-hover-zoom","web-media-lazy-blur-up"]},
  {"source":"web-taxonomy","item":"元素分類「圖形與 SVG」","entries":["web-svg-blob-wobble","web-svg-icon-toggle","web-svg-morph","web-svg-path-follow","web-svg-stroke-draw"]},
  {"source":"web-taxonomy","item":"元素分類「背景與氛圍」","entries":["ambient-gradient-shift","ambient-particles","web-bg-cursor-spotlight","web-bg-grid-dots","web-bg-noise-grain","web-bg-wave-lines"]},
  {"source":"web-taxonomy","item":"元素分類「版面與頁面」","entries":["pattern-accordion","pattern-modal-with-content","pattern-notification-in","pattern-skeleton-shimmer","pattern-tab-switch","web-layout-flip-reorder","web-page-transition-cover","web-scroll-horizontal-section","web-scroll-pinned-scrub","web-scroll-progress-bar","web-scroll-reveal"]},
  {"source":"web-taxonomy","item":"元素分類「游標」","entries":["pattern-drag-and-drop","web-cursor-follower","web-cursor-trail","web-drag-carousel-inertia","web-swipe-to-dismiss"]},
  {"source":"web-taxonomy","item":"觸發方式「進場」","entries":["pattern-grid-cards-stagger","sc-blur-slide","web-image-clip-reveal","web-media-lazy-blur-up","web-svg-stroke-draw","web-text-chars-rise","web-text-count-up","web-text-line-mask-reveal","web-text-scramble-decode","web-text-typewriter"]},
  {"source":"web-taxonomy","item":"觸發方式「切換／強調」","entries":["web-text-highlight-sweep"]},
  {"source":"web-taxonomy","item":"觸發方式「循環待機」","entries":["ambient-gradient-shift","ambient-particles","pattern-skeleton-shimmer","web-bg-grid-dots","web-bg-noise-grain","web-bg-wave-lines","web-cursor-trail","web-svg-blob-wobble","web-svg-path-follow","web-text-marquee","web-text-word-rotator"]},
  {"source":"web-taxonomy","item":"觸發方式「懸停與點擊」","entries":["pattern-button-press","web-bg-cursor-spotlight","web-button-fill-sweep","web-button-magnetic","web-button-ripple","web-card-hover-lift","web-card-tilt-3d","web-cursor-follower","web-form-floating-label","web-image-hover-zoom"]},
  {"source":"web-taxonomy","item":"觸發方式「切換」","entries":["pattern-accordion","pattern-checkmark-success","pattern-modal-with-content","pattern-payment-success","pattern-tab-switch","pattern-toggle-switch","web-card-expand-shared","web-card-flip","web-layout-flip-reorder","web-nav-sliding-highlight","web-page-transition-cover","web-svg-icon-toggle","web-svg-morph"]},
  {"source":"web-taxonomy","item":"觸發方式「拖曳手勢」","entries":["pattern-drag-and-drop","web-card-stack-swipe","web-drag-carousel-inertia","web-form-slider-scrub","web-image-before-after","web-swipe-to-dismiss"]},
  {"source":"web-taxonomy","item":"觸發方式「捲動觸發」","entries":["web-scroll-horizontal-section","web-scroll-pinned-scrub","web-scroll-progress-bar","web-scroll-reveal"]},
  {"source":"web-taxonomy","item":"觸發方式「進場／退場」","entries":["pattern-notification-in"]},
  {"source":"web-taxonomy","item":"用途分類「標題・Hero」","entries":["ambient-gradient-shift","sc-blur-slide","web-image-clip-reveal","web-text-chars-rise","web-text-line-mask-reveal"]},
  {"source":"web-taxonomy","item":"用途分類「強調重點」","entries":["web-card-hover-lift","web-text-highlight-sweep","web-text-word-rotator"]},
  {"source":"web-taxonomy","item":"用途分類「數字資訊」","entries":["web-layout-flip-reorder","web-scroll-progress-bar","web-text-count-up"]},
  {"source":"web-taxonomy","item":"用途分類「背景裝飾」","entries":["ambient-gradient-shift","ambient-particles","web-bg-grid-dots","web-bg-noise-grain","web-bg-wave-lines","web-svg-blob-wobble","web-text-marquee"]},
  {"source":"web-taxonomy","item":"用途分類「轉場切換」","entries":["pattern-tab-switch","web-card-expand-shared","web-card-flip","web-page-transition-cover","web-svg-morph"]},
  {"source":"web-taxonomy","item":"用途分類「Logo・品牌」","entries":["web-svg-morph","web-svg-stroke-draw","web-text-scramble-decode"]},
  {"source":"web-taxonomy","item":"用途分類「介面互動」","entries":["pattern-accordion","pattern-modal-with-content","pattern-notification-in","web-nav-sliding-highlight","web-swipe-to-dismiss"],"note":"button-* form-* drag-*"},
  {"source":"web-taxonomy","item":"用途分類「捲動效果」","entries":["web-scroll-horizontal-section","web-scroll-pinned-scrub","web-scroll-progress-bar","web-scroll-reveal"]},
  {"source":"web-taxonomy","item":"用途分類「App 介面」","entries":["pattern-modal-with-content","pattern-payment-success","pattern-skeleton-shimmer","pattern-toggle-switch","web-card-stack-swipe","web-swipe-to-dismiss"]},
  {"source":"iso-diagram","item":"（自行設計的做法；角度與層距的依據是）references/craft.md〈6〉〈9〉、references/motion.md〈Exploded views〉、kit/iso.css 的緩動曲線","entries":["iso-build-css3d"]},
  {"source":"skillry","item":"整理階段的條目 cm-kit-settle-and-hold（版面先定好、動完就停住）","entries":["pr-hold-after-landing"],"note":"與另一來源講同一件事，併入"},
  {"source":"motion-principles","item":"整理階段的條目 breathing-room-between-beats（兩段動作之間留一口氣）","entries":["pr-hold-after-landing"],"note":"與另一來源講同一件事，併入"},
  {"source":"shotcraft","item":"整理階段的條目 sc-principle-slower-first-draft（第一版放慢一檔）","entries":["pr-hold-budget-first"],"note":"與另一來源講同一件事，併入"},
  {"source":"shotcraft","item":"整理階段的條目 real-slot-landing（飛入物落在真實位置）","entries":["pr-land-in-real-slot"],"note":"與另一來源講同一件事，併入"},
  {"source":"shotcraft","item":"整理階段的條目 independent-final-review（交付前由沒參與的人驗收）","entries":["pr-independent-final-review"],"note":"與另一來源講同一件事，併入"},
  {"source":"shotcraft","item":"整理階段的條目 sfx-after-picture-lock（畫面鎖定後才精確對音效）","entries":["pr-audio-after-picture-lock"],"note":"與另一來源講同一件事，併入"},
  {"source":"shotcraft","item":"整理階段的條目 sfx-type-by-action（音效類型跟著畫面動作選）","entries":["pr-foley-matches-action"],"note":"與另一來源講同一件事，併入"},
  {"source":"shotcraft","item":"整理階段的條目 sfx-burst-anti-machinegun（連續音效不要像機關槍）","entries":["pr-repeated-sfx-variation"],"note":"與另一來源講同一件事，併入"},
  {"source":"shotcraft","item":"整理階段的條目 per-shot-still-check（每鏡做完先自己看定格）","entries":["pr-self-check-frames"],"note":"與另一來源講同一件事，併入"},
  {"source":"shotcraft","item":"整理階段的條目 feature-to-shot-mapping（先列功能再一一對鏡頭）","entries":["pr-one-technique-one-lead"],"note":"與另一來源講同一件事，併入"},
  {"source":"skillry","item":"整理階段的條目 lm-kit-fast-out-slow-in（離場急、進場緩的換段節奏）","entries":["pr-enter-longer-than-exit"],"note":"與另一來源講同一件事，併入"},
  {"source":"skillry","item":"整理階段的條目 web-reduced-motion-fallback（關掉動態時內容照樣完整）","entries":["pr-reduced-motion-fallback"],"note":"與另一來源講同一件事，併入"},
  {"source":"shotcraft","item":"整理階段的條目 brand-motion-tokens（先定動態性格再挑緩動）","entries":["pr-personality-pick-one"],"note":"與另一來源講同一件事，併入"},
  {"source":"web-taxonomy","item":"整理階段的條目 text-words-blur-in（字詞由模糊變清楚）","entries":["sc-blur-slide"],"note":"與另一來源講同一件事，併入"},
  {"source":"skillry","item":"整理階段的條目 lm-kit-words-rise-in（標題逐詞從模糊中升起）","entries":["sc-blur-slide"],"note":"與另一來源講同一件事，併入"},
  {"source":"skillry","item":"整理階段的條目 web-hero-letter-stagger（首屏大標逐字升起）","entries":["web-text-chars-rise"],"note":"與另一來源講同一件事，併入"},
  {"source":"skillry","item":"整理階段的條目 web-scroll-reveal-once（捲到才浮現、只做一次）","entries":["web-scroll-reveal"],"note":"與另一來源講同一件事，併入"},
  {"source":"skillry","item":"整理階段的條目 web-count-up-on-visible（數字捲到才從零數上去）","entries":["web-text-count-up"],"note":"與另一來源講同一件事，併入"},
  {"source":"skillry","item":"整理階段的條目 web-logo-marquee（標誌或關鍵詞橫向慢流）","entries":["web-text-marquee"],"note":"與另一來源講同一件事，併入"},
  {"source":"skillry","item":"整理階段的條目 web-hover-lift-nudge（滑過卡片抬起圖片微動）","entries":["web-card-hover-lift"],"note":"與另一來源講同一件事，併入"},
  {"source":"web-taxonomy","item":"整理階段的條目 button-press-feedback（按鈕按下縮一下再回來）","entries":["pattern-button-press"],"note":"與另一來源講同一件事，併入"},
  {"source":"web-taxonomy","item":"整理階段的條目 form-toggle-slide（開關的圓鈕滑到另一邊）","entries":["pattern-toggle-switch"],"note":"與另一來源講同一件事，併入"},
  {"source":"web-taxonomy","item":"整理階段的條目 form-check-draw（勾選時把勾畫出來）","entries":["pattern-checkmark-success"],"note":"與另一來源講同一件事，併入"},
  {"source":"web-taxonomy","item":"整理階段的條目 button-loading-to-done（按鈕變成轉圈再變成勾）","entries":["pattern-payment-success"],"note":"與另一來源講同一件事，併入"},
  {"source":"web-taxonomy","item":"整理階段的條目 layout-accordion（段落展開把下面推開）","entries":["pattern-accordion"],"note":"與另一來源講同一件事，併入"},
  {"source":"web-taxonomy","item":"整理階段的條目 layout-tab-content-swap（切換分頁時內容左右交替）","entries":["pattern-tab-switch"],"note":"與另一來源講同一件事，併入"},
  {"source":"web-taxonomy","item":"整理階段的條目 layout-skeleton-loading（內容載入前的灰色版位）","entries":["pattern-skeleton-shimmer"],"note":"與另一來源講同一件事，併入"},
  {"source":"web-taxonomy","item":"整理階段的條目 layout-toast-stack（通知從角落冒出再收走）","entries":["pattern-notification-in"],"note":"與另一來源講同一件事，併入"},
  {"source":"web-taxonomy","item":"整理階段的條目 layout-modal-drawer（抽屜或對話框滑出來）","entries":["pattern-modal-with-content"],"note":"與另一來源講同一件事，併入"},
  {"source":"web-taxonomy","item":"整理階段的條目 grid-stagger-in（一格格卡片依序出現）","entries":["pattern-grid-cards-stagger"],"note":"與另一來源講同一件事，併入"},
  {"source":"web-taxonomy","item":"整理階段的條目 drag-reorder-list（拖動項目重新排序）","entries":["pattern-drag-and-drop"],"note":"與另一來源講同一件事，併入"},
  {"source":"web-taxonomy","item":"整理階段的條目 bg-gradient-drift（背景色暈緩慢流動）","entries":["ambient-gradient-shift"],"note":"與另一來源講同一件事，併入"},
  {"source":"web-taxonomy","item":"整理階段的條目 bg-particles-float（稀疏的光點緩慢漂浮）","entries":["ambient-particles"],"note":"與另一來源講同一件事，併入"},
  {"source":"skillry","item":"整理階段的條目 web-floating-stickers（裝飾貼紙各自緩緩上下浮）","entries":["ambient-floating"],"note":"與另一來源講同一件事，併入"}
 ]
}
AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_COVERAGE_JSON_F822975E78

# motion-craft/assets/catalog/_sources.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/_sources.json")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/_sources.json" <<'AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_SOURCES_JSON_B06E6E9006'
{
 "built_on": "2026-12-30",
 "sources": {
  "shotcraft": {
   "repo": "Vincentwei1021/video-shotcraft",
   "license": "Apache-2.0",
   "commit": "94b137823f3ecc727b72b15bab47877f99f4d2b2",
   "read_on": "2026-12-30",
   "files": [
    "shotcraft-a.json",
    "shotcraft-b.json"
   ],
   "notes": [
    "d-shot-a：transition、typography、opening、outro、rhythm 鏡頭卡，sequences，以及 aesthetic-rules、final-review、music-beat-sync 三份原則",
    "數值主要取自卡片說明的參數表（以 30fps 換算成秒）；示範原始碼只抽查了約 20 張卡的時長與緩動，抽查到的與卡片一致，其餘未逐一核對。",
    "來源每張卡都自註數值是在示範素材上調的，請當起點，不是定稿。",
    "sc-document-typewriter-reveal 的卡片放在 typography、原始碼在 demos/ui-entrance，可能和另一位整理員的 ui-entrance 範圍重複，合併時擇一。",
    "所有條目的做法都未在我們的工具實跑；涉及 filter 模糊、SVG 濾鏡、寬度或字重變化、MotionPath 的條目，用前要先過 lint 並抽格確認。",
    "d-shot-b：camera、data、effects、interaction、ui-entrance 鏡頭卡，以及 sound-design、sfx-sourcing、guided-free-creation、pipeline 四份原則文件"
   ],
   "conflicts": [
    "來源主張新片的音效一律從單一公開音效網站搜尋下載、不維護共用音效庫；我們相反：先用自己的音效庫，庫裡沒有才往外找，用到庫外的素材交付前列出來問要不要收進庫。",
    "來源的配樂從它自己 repo 附的備選曲或使用者指定曲挑；我們先從自己的配樂庫挑，授權另外記錄。",
    "來源用自己的下載腳本取音並自動寫來源清單；我們不執行來源程式，聲音只走既有的旁白與音效工具，只借用「記錄來源、授權、雜湊與修改」的做法。",
    "來源允許在使用者同意署名後使用需署名的素材；我們照收但要求署名實際進到發布說明或片尾，且對外發布本身仍要先經使用者同意。",
    "來源的自主創作模式要求助手自行放行分鏡、不停下來等確認；我們對會影響既有成果或對外發布的步驟要先給摘要取得同意，所以只採用「分鏡確認後才製作」的版本。",
    "來源驗收要求純動畫段落也要補說明字幕；我們的畫面字只用腳本或講者真的講過的話，沒有台詞的段落不硬加字。",
    "來源的互動示範用佔位文案、價格與人名；我們套用時這些字一律換成腳本或真實產品內容，名牌不放真實人名。",
    "來源的偏移補償常數是它的算圖工具加 AAC 的實測值；我們的算圖與混音流程不同，只採用量測方法與公式，數值要自己量。",
    "來源交付時固定出有配樂與無配樂兩版，並在交付後請使用者標註技能作者、投稿展示頁；兩版交付收為可選做法，推廣請求不收。",
    "來源早期示範曾用 emoji 當麥克風圖示（已換成線條圖示）；我們一律不用 emoji 當圖示。",
    "來源以 30 格每秒的格數描述時間；條目全部換算成秒，套用到其他格率時以秒為準。"
   ]
  },
  "skillry": {
   "repo": "yihui-dev/skillry-skills",
   "license": "MIT",
   "commit": "78be5403a3baf1208bd75c198beba09217611acd",
   "read_on": "2026-12-30",
   "files": [
    "skillry.json"
   ],
   "notes": [],
   "conflicts": []
  },
  "motion-principles": {
   "repo": "LottieFiles/motion-design-skill",
   "license": "MIT",
   "commit": "d77a9fc8cb371cab1ba5420df5bfd232cd14c9bb",
   "read_on": "2026-12-30",
   "files": [
    "motion-principles.json"
   ],
   "notes": [
    "來源的毫秒數是給可以操作的介面用的；影片格（觀眾不能操作、要算圖）一律照既有規則放大：快動作 0.3–0.6 秒、一般進場 0.6 秒、厚重面板 0.8–1.0 秒。條目的 timing.seconds 記的是來源的介面數值，影片換算寫在 check 或 how.code_animation。比例關係（誰比誰長、錯開總長、重疊比例）兩邊通用。",
    "already_in 指向我們既有規則的檔案與行號（路徑相對於 codex_symlink/skills/）；寫「部分」或「有取捨」的代表既有規則只涵蓋一部分或方向不同，取捨寫在該條的 check。沒有 already_in 的條目是既有規則沒有的。",
    "lookup 是可以直接查表的對照（情境對緩動、性格對數值等），給技能自動套用與自查用。",
    "影片格的做法一律掛在 HyperFrames 的單一時間軸上、進場用 fromTo、重複次數有限、隨機帶種子；slides_web 欄才使用 CSS transition 與 @keyframes。",
    "顏色一律寫成「主題的強調色／警示色／代表成功的顏色」，實際色碼由個人風格設定決定。"
   ],
   "conflicts": []
  },
  "iso-diagram": {
   "repo": "wheresryan22/anatomy",
   "license": "MIT",
   "commit": "1482e8469b0a9e0d8cc18ea2740a01423d29ae80",
   "read_on": "2026-12-30",
   "files": [
    "iso-diagram.json"
   ],
   "notes": [
    "來源是一套畫互動立體說明圖的工具組與規範。這裡只整理「怎麼想、怎麼畫、怎麼動、怎麼驗」，how.code_animation 一律寫在我們的 HTML 加 GSAP 影片格裡自己做的方法，不安裝也不呼叫它的工具組。",
    "來源的動態是即時互動（每格模擬）；我們的影片格會跳著取格，所以所有動作都改寫成時間或進度的純函式，掛在單一時間軸上。",
    "數值的單位：來源以「世界單位約等於 600 寬圖上的 1 px」計；搬到 1920 寬的影片格約乘 3。",
    "顏色、字型不由條目決定；條目只規定明暗的相對關係與「全圖只有一個點亮的重點」。",
    "驗收類條目（iso-verify-zoom-pass、iso-geometry-audit、iso-review-checklist）的 how 寫的是檢查流程；每條另有 check 欄列出可量的判準。"
   ],
   "conflicts": []
  },
  "web-taxonomy": {
   "repo": "motion.kittenjam.com（網站，不是程式庫）",
   "license": "網站未標示授權，只參考分類，不含其內容",
   "commit": null,
   "read_on": "2026-12-30",
   "files": [
    "web-motion.json"
   ],
   "notes": [
    "取得方式：用瀏覽器以唯讀方式開了首頁一次，只讀導覽列上的分類名稱與數量。沒有登入、沒有按任何「複製 AI 提示詞」、沒有開個別卡片頁、沒有下載。",
    "所有條目都是業界通用的網頁動態做法，內容依自己的知識撰寫；element 與 trigger 兩欄標示它對應到哪個分類，方便技能依分類查。",
    "how.code_animation 寫的是「在影片格裡示範或重現這個效果」的做法（單一時間軸、fromTo、有限重複、帶種子的隨機）；互動本身只存在於 how.slides_web。",
    "網頁上的動態一律要有減少動態的替代（直接顯示、不位移），這點不在每條重複。",
    "顏色、字型不由條目決定。"
   ],
   "conflicts": [],
   "taxonomy": {
    "說明": "以下是該網站公開目錄的三個篩選軸與各分類的數量（2026-12-30 當天首頁顯示，全部共 348 張卡）。只記分類名稱與數量，沒有讀取任何一張卡的提示詞或程式。",
    "依元素": {
     "文字": 106,
     "按鈕": 26,
     "表單・控制項": 19,
     "卡片・群組": 45,
     "圖片・媒體": 25,
     "圖形・SVG": 35,
     "背景・氛圍": 36,
     "版面・頁面": 40,
     "游標": 16
    },
    "依觸發方式": {
     "進場": 79,
     "退場": 22,
     "切換": 73,
     "循環待機": 104,
     "懸停・點擊": 108,
     "捲動觸發": 34,
     "拖曳手勢": 20
    },
    "依用途": {
     "標題・Hero": 114,
     "強調重點": 66,
     "數字資訊": 44,
     "背景裝飾": 59,
     "轉場切換": 45,
     "Logo・品牌": 29,
     "介面互動": 165,
     "捲動效果": 28,
     "App 介面": 67
    },
    "觀察": [
     "文字類佔三成，是最大宗；懸停點擊與循環待機兩種觸發各佔三成左右：網頁動態的重心在標題與互動回饋。",
     "退場與拖曳最少：多數效果只設計了進場。",
     "一張卡可以同時屬於多個分類，所以各軸的數量加總超過總數。"
    ]
   }
  }
 }
}
AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_SOURCES_JSON_B06E6E9006

# motion-craft/assets/catalog/broll.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/broll.json")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/broll.json" <<'AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_BROLL_JSON_711AAF794F'
{
 "kind": "broll",
 "count": 13,
 "entries": [
  {"id":"sc-flying-words","name":"關鍵詞隧道往鏡頭飛","kind":"broll","media":["code-animation","web"],"use_when":["要表現「項目很多」的能力清單或關鍵詞，但不想堆一屏靜態詞雲","片頭片尾需要一層有縱深的動態背景，前面再壓標題","深色底的段落"],"avoid_when":["淺色底（發光和暗角是效果的一半）","觀眾需要逐一讀清楚每個詞","腳本裡湊不出十幾個真的有講到的詞"],"viewer_sees":"遠處中心不斷冒出小小的詞，一邊變大一邊往外散，擦過鏡頭旁邊時變糊並消失。任何時刻只讀得到三五個詞，但感覺詞很多。正中央可以壓一組靜止的標題，飛到標題區的詞會自動變淡。","timing":{"seconds":[3.0,6.0],"ease":"沿縱深的推進用等速（ease none），因為是持續不停的運動；透明度走「前四分之一衝到全亮、中段降到一半、尾段拖到零」的折線","beats":"當背景層，不對單一旁白點；整段跑整數圈（原作 6 秒兩圈），首尾才接得起來；中心光暈的呼吸次數和圈數一致"},"how":{"code_animation":"寫成「時間 → 畫面」的純函式，由時間軸上的代理物件 onUpdate 呼叫。每個詞：相位 = i/N；u = (t×圈數 + 相位) 取小數；z 從約 −7000 線性到 +3200（1920 寬、透視距 4400），縮放 s = P/(P−z)；落點用黃金角（i×2.4 弧度加帶種子的小擾動），半徑 330 到 990px、y 再乘 0.6 壓扁，並乘上 (0.5 + u×1.35) 往外甩。透明度依 u 在 [0,0.25,0.6,0.85,1] 對應 [0,1,0.5,0.2,0] 內插；u 超過 0.86 加模糊。所有詞一開始就建好，只改 transform、opacity、filter，不增刪節點；隨機一律帶種子。","live_footage":"算成帶透明或深底的獨立影片後，用 ffmpeg overlay 或 blend=screen 疊在壓暗的實拍上當背景；人臉前不要疊。","slides_web":"網頁可用 CSS perspective 加 translateZ 的 requestAnimationFrame 版本當首屏背景；簡報不適用。"},"pairs_with":["sc-blur-slide","sc-lead-word-zoom-assemble"],"pairs_hint":["低頻持續的氣氛音或不配音"],"pitfalls":["畫面上的字只能來自腳本：詞表必須是講者講過或腳本列出的詞，不能為了湊數自己編；詞不夠（少於約 12 個）就不要用","圈數必須是整數，否則循環接點會跳一下","把它當主角（全程全亮）會變雜亂，中段降到半透明是為了讓位給前景","詞數太多（超過約 30）近處糊成一片；中文詞要同步縮字級","終點 z 沒超過鏡頭平面就沒有擦身而過的感覺","散開係數太小像從中心爆炸，太大又太早飛出畫面"],"caution":["blur"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"flying-words｜references/shots/typography/flying-words.md；demos/typography/flying-words/"}],"verified":false},
  {"id":"sc-clipcard-looping","name":"短影片在卡片裡無縫循環","kind":"broll","media":["code-animation","live-footage","web"],"use_when":["卡片或小視窗裡要放一段比鏡頭還短的實拍或螢幕錄影，需要重複播到鏡頭結束","循環接點會跳一下，想用交叉淡化蓋掉"],"avoid_when":["素材本身夠長，直接裁就好","素材頭尾差異很大（交叉淡化會出現鬼影）"],"viewer_sees":"小卡裡的影片一直在動，看不出哪裡是重播的接點：每一輪結尾的幾格和下一輪開頭疊在一起淡過去。有聲音時，舊的一輪淡出、新的一輪淡入，不會突然變大聲。","timing":{"seconds":[1.5,2.0],"ease":"交叉淡化用線性即可（來源示範：60 格一輪、重疊 10 格，或 45 格一輪、重疊 8 格，約 0.27–0.33 秒）","beats":"循環接點盡量不要落在旁白重音或畫面主要動作上"},"how":{"code_animation":"放兩個以上相同來源的 video 元素，用 data-start 錯開：每一層比上一層晚「循環長度－起播偏移－重疊」開始，重疊區間上一層 opacity 1→0、下一層 0→1。層數依這個鏡頭的長度算，不依整支片的長度。聲音不要補間 volume，用音量自動化軌讓兩層互補（一出一入），避免重疊區兩條全音量相加。","live_footage":"ffmpeg：把同一段素材接成兩份，用 xfade=transition=fade:duration=0.3:offset=<循環長度-0.3> 接起來後再循環；聲音用 acrossfade。","slides_web":"網頁可用兩個 video 輪流播放加 CSS opacity；簡報直接設影片循環播放即可（接受硬接）。"},"pairs_with":["sc-row-embed","sc-product-card-progressive-assemble"],"pitfalls":["有起播偏移時，每輪實際步長要扣掉偏移，否則播到素材尾端會定格","未靜音時重疊區要做互補的音量淡入淡出","層數算太多會產生永遠看不到的層，拖慢算圖"],"caution":["loop"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"clipcard-looping（demos/ui-entrance/clipcard-looping/ClipCardLooping.tsx；來源無卡片說明，僅 demos/README.md 提及，性質是元件的回歸測試）"}],"aliases":["clipcard-looping"],"verified":false},
  {"id":"sc-page-waterfall-wall","name":"很多頁面在斜牆上分欄流動","kind":"broll","media":["code-animation","live-footage","slides","web"],"use_when":["要表現數量多、範圍廣：很多頁面、很多範本、很多作品","開場之後或中段的鋪陳，旁白在講廣度而不是某個細節","需要一段可以任意裁長短的循環底圖"],"avoid_when":["要觀眾讀懂某一張的內容","同一支片已經出現過一次（第二次像在湊時間）","素材不到兩欄各自填滿畫面高度（同一張會同時出現兩次）"],"viewer_sees":"三欄卡片貼在一面往後仰的牆上，每欄各自上下捲動、速度不同，中間那欄方向相反。上下邊緣漸暗收掉。鏡頭極慢地往前推，內容一直流過、不停下來。","timing":{"seconds":[4,6],"ease":"全部用 none 等速：欄位是循環、鏡頭是單向慢推，都不該有加減速","beats":"不對拍，當旁白底下的鋪陳；三欄循環一圈分別 12、9、14 秒，相鄰欄至少差 25%"},"how":{"code_animation":"牆的容器：perspective 1000px、rotationX 20°、scale 1.2（補透視縮小，不然四角露底）。每欄把內容複製成兩份接在一起，y 從 0 等速移到 -50%（反向欄從 -50% 到 0），位移量必須剛好等於一份內容的高度（含間距）。影片長度有限，不要無限重複，依片長算出要走幾分之幾圈直接補間。外層再做 scale 1→1.06 的慢推。上下各蓋一條漸層遮罩。\n```js\nconst D=5; // 這一鏡秒數\n[[12,1],[9,-1],[14,1]].forEach(([loop,dir],i)=>{const pct=50*D/loop;\n  tl.fromTo(`.col${i}`,{yPercent:dir>0?0:-50},{duration:D,ease:'none',yPercent:dir>0?-pct:-50+pct},0);});\ntl.fromTo('.wall-wrap',{scale:1},{duration:D,ease:'none',scale:1.06},0);\n```\n素材用卡片大小的切塊，不用整頁長圖。","live_footage":"把多張截圖或影片縮圖用 ffmpeg 的 vstack 拼成三條長圖，各自用 crop 加隨時間變化的 y 做捲動，再 hstack 並排，最後用 perspective 濾鏡做後仰；或直接在 HTML 算好當 B-roll 插入。","slides_web":"網頁：每欄兩份內容加 CSS animation translateY(0→-50%) linear infinite，三欄 duration 不同、中欄 reverse；容器加 perspective 與 rotateX(20deg)。簡報可嵌入算好的循環影片。"},"pairs_with":["sc-wall-reveal-moves","sc-product-card-progressive-assemble"],"pitfalls":["三欄同速同向會被看成一張大圖在捲，速度差與反向才讀得出是獨立的欄","兩份內容接縫要對準：用 flex gap 會差半個間距而跳一下，改用每張的下邊距","後仰超過 25° 頂端的字會被壓糊，低於 12° 看不出是牆","最快的欄循環短於 7 秒會像在刷畫面","同一張圖不要同時放在兩欄","截圖要先去掉個資與不該公開的內容","來源註明參數借自外部實作、未經實戰，第一次用要用真素材重看"],"caution":["clip-path","3d"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"page-waterfall-wall（references/shots/ui-entrance/page-waterfall-wall.md；demos/ui-entrance/page-waterfall-wall/）"}],"aliases":["page-waterfall-wall"],"verified":false},
  {"id":"sc-research-card-stack-scroll","name":"文件卡接連落下成疊","kind":"broll","media":["code-animation","slides"],"use_when":["要交代『讀了、處理了大量資料』的量","研究、搜尋、批次處理這類能力的鏡頭","旁白在講數量或過程，不需要觀眾讀每一張"],"avoid_when":["需要定格收尾而卡數沒有照節拍算好","每一張的內容都重要","淺色卡片配淺底（靠變暗表現深度會看不出來）"],"viewer_sees":"深色的文件卡每 0.4 秒一張落到畫面中央，落地時極短地扁一下。最上面那張完整顯示標題、作者與幾行摘要；下一張來的時候，舊的往右下滑一階，越下面越糊越暗、只剩標題條，再往下就淡出。背景的橫線以同樣速度往下移，讓人感覺一直在處理。","timing":{"seconds":[4.5,5.0],"ease":"入場 0.2 秒 power3.out，短促；沉下去的漂移用 none 等速，和背景線同速","beats":"固定每 0.4 秒一張，是看得清標題的下限；短於 0.27 秒來不及讀，長於 0.67 秒量感會垮。入場動作只佔節拍的一半，下一張來之前上一張已落定"},"how":{"code_animation":"每張卡在自己節拍前 0.2 秒開始：y -40→0、scale 0.94→1；落地後約 0.05 秒內 scaleY 0.97 再回 1。落定後每個節拍往下 30px、往右 9px 等速漂移；三個節拍（90px）內 opacity 與亮度降到底（模糊 4px 可用預先模糊的副本交叉淡入代替），漂到 96px 之後的 48px 內淡出。任何時刻只有最新落定的那張顯示內文，其他只留標題。背景橫線 y 以每 0.4 秒 30px 等速下移，對線距取餘數循環。卡數取（總秒數÷0.4）-1 以內，結尾才會靜止。\n```js\ncards.forEach((c,i)=>{const t=i*.4;\n  tl.fromTo(c,{opacity:0,scale:.94,y:-40},{duration:.2,ease:'power3.out',opacity:1,scale:1,y:0},Math.max(.05,t-.2));\n  tl.to(c,{duration:1.92,ease:'none',x:43,y:144},t);\n  tl.to(c,{duration:.64,ease:'none',opacity:0},t+1.28);\n  tl.to(c.querySelector('.body'),{duration:.1,opacity:0},t+.4);});\n```","live_footage":"算成獨立片段當 B-roll，或縮小放在講者旁邊的透明疊層；不直接對實拍做。","slides_web":"簡報可嵌入算好的短片；網頁用 CSS animation 依序延遲，但屬於裝飾，需尊重減少動態設定。"},"pairs_with":["sc-list-stack-press","sc-page-waterfall-wall"],"pairs_hint":["持續的低量紙張或輕敲音（一段一條，不要每張一聲）"],"pitfalls":["沒有同速下移的背景參照，堆疊會被看成卡片在原地縮小","水平偏移歸零會變成正下方同心疊，看不出厚度","深度衰減距離拉長，底下糊掉的卡太多、畫面變髒","卡數乘節拍超過片長時，最後幾張還在半路、結尾不乾淨","標題必須換成專案真正處理過的文件標題，不要用假標題；摘要用灰條代替即可","需要亂數的地方用固定種子"],"caution":["blur","loop"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"research-card-stack-scroll（references/shots/ui-entrance/research-card-stack-scroll.md；demos/ui-entrance/research-card-stack-scroll/）"}],"aliases":["research-card-stack-scroll"],"verified":false},
  {"id":"cm-chat-bubbles-stack","name":"對話泡泡一則則長出來","kind":"broll","media":["code-animation","live-footage","slides","web"],"use_when":["重現一段真實對話或提問與回答","要示範和 AI 或客戶的來回"],"avoid_when":["對話內容不是腳本裡的話（不能替人編台詞）","超過四則，後面的會擠到看不清"],"viewer_sees":"一個固定的對話區，輸入列在下方。訊息在 0.5、1.55、2.6 秒依序出現，每則從左下角輕輕頂出來就定住，寬高照字數自然換行。前面的訊息和輸入列完全不動。","timing":{"seconds":[5,8],"ease":"power4.out、0.22 秒：泡泡要「啪」一下到位，不要飄","beats":"每則出現的時間對旁白唸到那一句的開頭，間隔至少 1 秒讓人讀完"},"how":{"code_animation":"訊息依實際文字排版後定位（不預設等高）。tl.fromTo(msg,{opacity:0,scale:0.93,y:14},{duration:0.22,ease:'power4.out',transformOrigin:'0% 100%',opacity:1,scale:1,y:0},t)。對話區外框與輸入列不加動畫。","live_footage":"在 HyperFrames 把這層算成透明底片段（或整格插入片段），用 ffmpeg overlay 疊到實拍上，enable='between(t,起,迄)' 控制出現時段；整格版本用ffmpeg 的 xfade 濾鏡當 B-roll 接進去，講者聲音不斷。","slides_web":"網頁：新訊息加 class 後用同樣的 0.22 秒 transform＋opacity；簡報逐按出現。"},"pairs_with":["cm-pip-chat-response"],"pairs_hint":["訊息提示音"],"pitfalls":["每則做成一樣大的卡片就不像對話","不要加打字機效果拖時間，除非重點是「等待」"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-cards-chat-stack（Chat Message Stack）"}],"verified":"2026-12-30","verified_how":["code_animation"]},
  {"id":"cm-evidence-wall-summary","name":"證據牆上方擦出一句結論","kind":"broll","media":["code-animation","live-footage","slides"],"use_when":["講者引用了多份資料或筆記，要一次給人「有憑有據」的感覺","結論是由幾份來源共同支持的"],"avoid_when":["只有一份來源（改用 cm-region-callout）","來源畫面不是真的文件（不能用假文件充數）"],"viewer_sees":"四份文件頁同時淡入排成一排（直式排 2×2）。約一秒半後，上方從左到右擦出一行結論。再過一秒多，角落出現講者的小圓窗；文件始終是主角。","timing":{"seconds":[6,8],"ease":"結論擦出 power2.out、0.55 秒；文件只淡入 0.24 秒，不位移（它們是背景證據，不搶戲）","beats":"結論在旁白說出結論句的當下擦出，不要早於文件落定"},"how":{"code_animation":"tl.fromTo('.document',{opacity:0},{duration:0.24,opacity:1},0.16)；結論用外層 overflow:hidden＋內層 xPercent:-100→0，0.55 秒，1.4 秒起；講者圓窗 2.8 秒 scale 0.96→1 淡入，結束前 0.4 秒淡出。","live_footage":"在 HyperFrames 把這層算成透明底片段（或整格插入片段），用 ffmpeg overlay 疊到實拍上，enable='between(t,起,迄)' 控制出現時段；整格版本用ffmpeg 的 xfade 濾鏡當 B-roll 接進去，講者聲音不斷。 文件頁用實際截圖或 PDF 轉圖（先照〈文件轉圖字型〉查字型）。","slides_web":"簡報：四張文件圖排底，結論列用 clip-path inset 擦出。"},"pairs_with":["cm-region-callout"],"pairs_hint":["紙張翻動音效"],"pitfalls":["文件頁要用真的來源畫面，不用色塊或假文字條代替","結論句必須是講者說過的話"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-collage-evidence-summary（Evidence Wall Summary）"}],"verified":false},
  {"id":"cm-paired-before-after-swap","name":"前後對照成對快切","kind":"broll","media":["code-animation","live-footage","slides"],"use_when":["有好幾組前後對比的成果要快速帶過","要表達「不只一個例子，每次都這樣」"],"avoid_when":["每組都需要停下來細看、逐一評論","只有一組對比"],"viewer_sees":"左右兩個一樣大的框，上面各有固定標籤（例如前、後）。兩張圖同時換成下一組，硬切、不淡化，標籤和框的位置完全不動。最後一組停住，下方可留一行步驟說明。","timing":{"seconds":[6,9],"ease":"圖片切換不補間（硬切）；只有標籤與說明進場用 power3.out 0.65 秒","beats":"每次切換對在音樂拍點或旁白的停頓；每組至少停 1 秒"},"how":{"code_animation":"所有組疊在同一位置，建構時全部 opacity:0。每組在自己的時間 tl.set(pair,{opacity:1},t) 並在下一組時間設回 0（t 一律 ≥0.05）。左右兩張一定同一格切換。","live_footage":"實拍素材可直接用 ffmpeg hstack 把前後兩段並排，再用 concat 硬切各組；標籤用 drawtext 或疊透明字層。","slides_web":"簡報：同一頁上疊多組圖，逐按切換，不加淡入。"},"pairs_with":["cm-feature-matrix-rows"],"pairs_hint":["快門或切換短音效"],"pitfalls":["左右兩張尺寸與裁切要一致，否則切換時框會跳","不要用交叉淡化，兩組半透明疊在一起會看不懂"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-comparison-paired-swap（Paired Result Swap）"}],"verified":false},
  {"id":"cm-pip-chat-response","name":"提問、等三點、答案展開","kind":"broll","media":["code-animation","live-footage","web"],"use_when":["示範「問了 AI 一句，它回了什麼」","重點在等待之後答案出現的那一下"],"avoid_when":["回覆很長需要逐字讀","沒有真實的提問與回覆內容"],"viewer_sees":"一個網頁畫面和講者小圓窗先建立情境。問題由上往下擦出。出現三個點，輪流跳三下，然後消失。回覆由上往下展開。之後整個頁面用四秒極慢地推近一點點。","timing":{"seconds":[6,8],"ease":"問題與回覆 power2.out 0.32／0.42 秒；等待的點 sine.inOut、每顆 0.2 秒；慢推 ease none（1→1.03）","beats":"三點等待約一秒，對旁白的停頓；回覆展開對講者說出答案"},"how":{"code_animation":"頁面 0.16 秒淡入（scale 0.985→1）。問題用遮罩由上往下 0.32 秒（0.65 秒起）。三點 1.2 秒出現，tl.to(dots,{duration:0.2,ease:'sine.inOut',stagger:0.1,repeat:2,yoyo:true,y:-6},1.25)，2.2 秒淡出。回覆 2.34 秒由上往下展開 0.42 秒。2.7 秒起頁面 scale 到 1.03（4.1 秒，ease none）。","live_footage":"在 HyperFrames 把這層算成透明底片段（或整格插入片段），用 ffmpeg overlay 疊到實拍上，enable='between(t,起,迄)' 控制出現時段；整格版本用ffmpeg 的 xfade 濾鏡當 B-roll 接進去，講者聲音不斷。","slides_web":"網頁示範區：三點用有限次數的 CSS animation，回覆用 clip-path inset 由上展開。"},"pairs_with":["cm-chat-bubbles-stack","lm-slow-push-hold"],"pitfalls":["三點跳完要完全消失再出回覆，兩者不重疊","repeat 用有限次數，不用無限循環","文字跟著慢漂、呼吸或慢推時，算出來的片會一格一格跳或邊緣微閃（字只畫在整數像素上）：給那個元素加 will-change: transform，或改成短進場後完全靜止；見 code-animation-video 的 references/pitfalls.md〈文字與字型〉「文字進場之後還在一格一格跳」"],"caution":["clip-path","loop"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-pip-chat-response（Chat Response Presenter）"}],"verified":false},
  {"id":"cm-region-callout","name":"文件上框出一段再拉出註解","kind":"broll","media":["code-animation","live-footage","slides"],"use_when":["引用文件、論文、合約或截圖裡的某一段","要讓觀眾知道「這句話在原文的這裡」"],"avoid_when":["沒有原始文件畫面","要引用的段落跨好幾頁"],"viewer_sees":"整頁文件先完整出現。要講的那一區亮著、其他地方壓暗，整個畫面同時微微推近。一條線從那一區拉到旁邊，註解擦出來。讀完後框、線、註解一起淡掉，畫面拉回完整文件。","timing":{"seconds":[7,10],"ease":"推近 power3.inOut 0.7 秒、只到 1.025 倍；引線 power2.out 0.38 秒；註解 0.3 秒","beats":"框出現對旁白開始引用；註解停留至少「字數 × 0.3 秒 + 1 秒」"},"how":{"code_animation":"文件、框、引線、註解放在同一層一起推近，引線才不會對不上。0.65 秒 tl.fromTo(dim,{opacity:0},{duration:0.25,opacity:1}) 與 tl.to(shot,{duration:0.7,ease:'power3.inOut',scale:1.025})；1.1 秒畫引線；1.45 秒註解擦出；結束前 2.3 秒全部淡出 0.35 秒並拉回 scale 1。","live_footage":"文件轉圖後用 ffmpeg：drawbox 加框、其餘區域疊半透明黑、zoompan 微推；註解用透明字層 overlay。","slides_web":"簡報：文件圖上疊一個挖洞的暗層（clip-path）加註解框，逐按出現。"},"pairs_with":["cm-evidence-wall-summary","cm-metric-ring-to-detail"],"pitfalls":["壓暗只在文件視窗內，不要把整個畫面變暗","轉圖前先查文件指定的字型在不在"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-spotlight-region-callout（Region Callout）"}],"verified":false},
  {"id":"papercut-prop-entrances","name":"剪紙物件的五種登場方式","kind":"broll","media":["code-animation"],"use_when":["給孩子或一般大眾看的故事式說明","場景裡的東西是一件件被擺上去的"],"avoid_when":["嚴肅的資料說明","物件很多又要同時出現"],"viewer_sees":"物件像被小孩一件件放進拼貼畫：小東西彈出來並順手轉正；樹和房子從地面長出來，先長高再長寬；重的東西從上方掉下來彈兩下；車和人從最近的畫面邊緣滑進或一顛一顛走進來。同一場景的物件相隔 0.16 秒依序登場。","timing":{"seconds":[0.5,0.9],"ease":"彈出 back 曲線 0.5 秒（同時由 ±12 度轉正）；長出 0.9 秒（高度先、寬度晚 20%）；掉落 bounce 0.8 秒（由 700 px 高）；滑入 0.9 秒 ease-out；走入等速 2.4 秒加上下顛動 7 px","beats":"物件登場對旁白提到它的那個詞；沒有逐一提到時用 0.16 秒的固定間隔"},"how":{"code_animation":"物件以底部中心為錨點（transformOrigin:'50% 100%'）。彈出：tl.fromTo(p,{rotation:12,scale:0},{duration:0.5,ease:'back.out(1.7)',rotation:0,scale:1},t)。長出：scaleY 0→1（0.72 秒）與 scaleX 0→1（晚 0.18 秒開始、0.72 秒），都用 back.out。掉落：y:-700→0，ease:'bounce.out'，0.8 秒。走入：x 等速補間，另用代理值在 onUpdate 裡算 y=-|sin(t*9)|*7。","live_footage":null,"slides_web":"簡報：物件用 CSS transform 從 scale(0) 彈出，逐按一件。"},"pairs_with":["papercut-stop-motion-boil","papercut-world-stays-pieces-swap"],"pairs_hint":["彈出短音效"],"pitfalls":["登場方式要配物件的性質：會長的用長出、重的用掉落、會動的用走入，不要全部都彈出","一個場景物件不超過六七件"],"caution":["overshoot"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-paper-cutout-story-video（references/storyboard-schema.md 的 props.enter、references/engine/papercut.js）"}],"verified":false},
  {"id":"ambient-gradient-shift","name":"背景顏色緩慢流動","kind":"broll","media":["code-animation","slides","web"],"use_when":["單色背景太死、需要一點氣氛","主視覺區、片頭片尾的底"],"avoid_when":["背景上有小字","顏色由個人風格設定決定時：只動位置不改色","要專心讀的頁面"],"viewer_sees":"背景的漸層極慢地移動，乍看不覺得在動。","timing":{"seconds":[8.0,20.0],"ease":"線性或正弦","beats":"無"},"how":{"code_animation":"補間背景層的 xPercent／yPercent 正負 10–20%，或漸層角度正負 15 度，一輪 8–20 秒；用放大的漸層圖層做位移，不重繪漸層。","live_footage":"用一段慢速漸層影片當底，或 ffmpeg gradients 來源。","slides_web":"CSS：background-position 動畫 15s linear infinite alternate。"},"pairs_with":["pr-three-motion-layers","web-bg-noise-grain","web-svg-blob-wobble"],"pitfalls":["快到看得出在動","漸層有明顯色帶","動得看得出來","大面積 filter: blur 每格重算，拖慢效能"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。","併入「背景色暈緩慢流動」（web-taxonomy）：該來源的數值是 10–30 秒、sine.inOut 或線性"],"element":"背景與氛圍","trigger":"循環待機","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/ambient-continuous.md〈Gradient Shift〉"},{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["bg-gradient-drift"],"verified":false},
  {"id":"ambient-slow-rotation","name":"裝飾物慢慢轉","kind":"broll","media":["code-animation","slides","web"],"use_when":["齒輪、星球、圓形裝飾、技術或科學主題"],"avoid_when":["不是圓對稱的東西","文字"],"viewer_sees":"一個圓形物件等速緩慢旋轉。","timing":{"seconds":[3.0,30.0],"ease":"線性","beats":"無"},"how":{"code_animation":"tl.to(el,{duration:這一格的長度,ease:'none',rotation:deg},0)，deg 依速度算：背景裝飾 10–30 秒一圈、齒輪 3–5 秒、軌道 5–15 秒；俏皮的左右擺動 2–4 秒一輪用 sine.inOut。","live_footage":null,"slides_web":"CSS：animation: spin 20s linear infinite。"},"pairs_with":["pattern-spinner"],"pitfalls":["大於 100 px 的東西快速旋轉會讓人暈"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"our_rule":"hyperframes/references/motion.md:31（背景舞台每秒 3–5 度的慢繞）","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/ambient-continuous.md〈Continuous Rotation〉"}],"verified":false},
  {"id":"ambient-particles","name":"稀疏的飄落粒子","kind":"broll","media":["code-animation","slides","web"],"use_when":["下雪、灰塵、星光這類氣氛；慶祝後的餘韻","夜空、科技、慶祝後的餘韻"],"avoid_when":["資訊密集的畫面","專業嚴肅的內容"],"viewer_sees":"少量的小點慢慢飄落或閃爍，各自的時間不同。","timing":{"seconds":[0.5,8.0],"ease":"飄落用線性，閃爍用正弦","beats":"無"},"how":{"code_animation":"位置寫成時間的純函式並用帶種子的隨機。數量與參數：飄雪 10–20 顆、每秒往下 20–60 px、左右漂 10–20 px、大小 3–8 px、透明度 30–70%；塵埃 5–10 顆、每秒 10–30 px、2–5 px、20–50%；星光 8–15 顆、透明度 0→1→0 一次 0.5–1.5 秒、隨機錯開。總數少於 20，只動位置與透明度。","live_footage":"疊一段透明的粒子影片（blend 或 overlay）。","slides_web":"Canvas 或少量絕對定位的元素；寧可大而少，不要小而多。"},"pairs_with":["pr-pose-to-pose-vs-straight-ahead","pr-three-motion-layers","ambient-gradient-shift"],"pitfalls":["粒子太多蓋住內容","沒有種子，每次算圖不同","粒子太多太亮","沒種子，每次算圖位置不同"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。","併入「稀疏的光點緩慢漂浮」（web-taxonomy）：該來源的數值是 4–12 秒、位置線性、明暗 sine"],"element":"背景與氛圍","trigger":"循環待機","our_rule":"code-animation-video/references/motion-design.md:15（隨機要帶種子）","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/ambient-continuous.md〈Particle Ambient〉"},{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["bg-particles-float"],"verified":false}
 ]
}
AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_BROLL_JSON_711AAF794F

# motion-craft/assets/catalog/camera.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/camera.json")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/camera.json" <<'AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_CAMERA_JSON_0B66865FE4'
{
 "kind": "camera",
 "count": 12,
 "entries": [
  {"id":"sc-basic-3d-scene","name":"卡片散在空間逐站飛過","kind":"camera","media":["code-animation","slides","web"],"use_when":["要講三步驟、路線圖或幾個並列概念，想讓每一步都像走進新章節","最後需要一個把全部步驟收在同一畫面的總覽"],"avoid_when":["卡片上字很多、需要長時間閱讀","同一段已經有別的大幅運鏡","步驟超過五個（飛行次數太多會暈）"],"viewer_sees":"幾張大卡以不同位置、角度、大小放在同一個立體空間。鏡頭對正第一張停著讓人讀，再飛到第二張（世界跟著轉約 38 度）、第三張（整張卡原本橫躺 90 度，鏡頭轉過去把它擺正），飛行途中會先退遠一點看到其他卡。最後一次拉到高處，三張卡同時入鏡，旁邊留白放總結句。","timing":{"seconds":[6,9],"ease":"飛行用起步穩、落點很軟的不對稱緩入緩出（原始曲線 0.62,0,0.16,1，GSAP 可用 power3.inOut 近似）；每段飛行 0.93 至 1.07 秒，有旋轉的段不要短於 0.93 秒，因為觀眾要時間看懂世界在轉。每站停至少 1 秒。","beats":"每站的停留對一句旁白；飛行放在句與句之間的換氣處。卡片標題在落定前約 0.27 秒開始由下往上露出，落定時剛好讀得到。"},"how":{"code_animation":"1. 外層容器設 perspective 2600px，內層 world 設 transform-style: preserve-3d。2. 每張卡用 translate3d＋rotateX/Y/Z＋scale 擺好自己的姿態（例：第二站 x1690,y-260,z-650,rotateY -38；第三站 rotateZ 90；總覽站 scale 2.7）。3. 鏡頭＝world 的反向變換：把卡片的正向變換倒著寫、每個量取負（縮放取倒數）：先 scale(1/s)，再依序 rotateZ(-rz)、rotateY(-ry)、rotateX(-rx)，最後 translate3d(-x, -y, -z)。4. 用一個代理物件存目前的 x/y/z/rx/ry/rz/s，時間軸上用 fromTo 逐段補間，onUpdate 把字串寫到 world 的 transform。5. 飛行中段把 s 額外乘上 1＋0.3×sin(π×進度)，讓鏡頭退遠三成再推回。6. 停留時極慢推近 1.5%，離焦的卡片透明度降到 0.22 至 0.85、模糊最多 7px。","live_footage":null,"slides_web":"簡報或網頁可用同一套 CSS 3D：world 的 transform 在換頁時切換，網頁用 transition 約 1 秒（影片渲染不可用 transition，要用時間軸）。reveal.js 類工具沒有這種空間，需自己寫容器。"},"pairs_with":["sc-terminal-3d","sc-overhead-camera-moves"],"pairs_hint":["飛行時一聲短的氣流聲"],"pitfalls":["反向變換的旋轉順序寫錯，單軸看不出來，多軸的站會歪","橫躺那一站的字在鏡頭轉正前是倒的，文案要短；一支片只用一次","perspective 要約為最大 z 深度的三倍，否則邊緣變形","總覽後沒有回程，適合當段落收尾","離焦卡片不要暗到看不見，否則空間感消失"],"caution":["blur","3d"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"basic-3d-scene（references/shots/camera/basic-3d-scene.md；demos/camera/basic-3d-scene/）"}],"aliases":["basic-3d-scene"],"verified":false},
  {"id":"sc-crash-zoom-punch","name":"全景一拍急推到特寫","kind":"camera","media":["code-animation","live-footage","slides","web"],"use_when":["要在一個畫面裡點名某一張卡或某個數字，語氣是「看這個」","旁白講到關鍵字，需要一個瞬間的視覺重音"],"avoid_when":["目標區域的素材解析度不夠放大兩倍以上","同一支片已經急推兩次","語氣平緩、只是請觀眾慢慢看（改用慢推）"],"viewer_sees":"先停在全景約 1 秒，畫面極慢地往前靠。鏡頭先往後退 3% 左右蓄力，接著 0.2 秒內衝到目標特寫。落點有兩種：一種衝過頭再縮回 3 至 6%（有彈性）；一種到位就停、畫面抖幾下很快收乾（有重量）。之後停 1.5 秒讓人讀特寫，旁邊可帶出一組大數字。","timing":{"seconds":[2.5,4.5],"ease":"急推 0.2 秒（0.13 至 0.27 秒），用越來越快的緩入（power3.in 或 expo.in），超過 0.33 秒就只是普通推近。彈回款再用 0.17 秒縮回；撞停款用位移 14px、約 0.2 秒內指數衰減的抖動。前面停至少 1 秒，後面停至少 1.5 秒。","beats":"急推到位的那一格對旁白的重音字或音樂重拍；彈回或抖動在重拍後自然收掉。"},"how":{"code_animation":"1. 把整個畫面包在一層 stage，transformOrigin 設在目標中心。2. 0 至 1.07 秒 scale 1→1.02 慢靠；1.07 至 1.33 秒 scale 退到 0.97。3. 1.33 至 1.53 秒 fromTo scale 0.97→2.48（彈回款）或→2.35（撞停款），ease power3.in。4. 彈回款：接 0.17 秒 scale 2.48→2.34，ease power2.out。撞停款：到位後用 6 格的 x/y 位移關鍵格（±14、∓9、±5、∓3、±1、0），不要用亂數。5. 急推那幾格可疊三四層半透明的前後格當拖影，抖動段保持清楚。6. 到位後周邊壓暗，目標卡加輪廓。","live_footage":"ffmpeg：用 zoompan 或 scale＋crop 搭配隨時間變化的運算式，在 6 格內把 zoom 從 1 拉到 2.3 至 2.6，中心對準目標；撞停款在到位後 6 格用 crop 的 x/y 加遞減位移。來源最好是 4K，輸出 1080p 才不會糊。","slides_web":"網頁可用 CSS transform: scale 加 transform-origin，duration 0.2 秒、ease-in；簡報的縮放轉場（Morph／神奇移動）設最短時間可近似，但做不出抖動。"},"pairs_with":["sc-scan-bracket-sweep","sc-impact-feedback"],"pairs_hint":["到位時一聲短促的撞擊聲","急推段一聲 whoosh"],"pitfalls":["目標放大後字糊：目標區要用高解析素材或按放大後尺寸排版","彈回和抖動不要同時用","抖動幅度超過 20px 會像故障，低於人眼可感的幅度又等於沒做","拖影只包急推那幾格，抖動段要清楚"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"crash-zoom-punch（references/shots/camera/crash-zoom-punch.md；demos/camera/crash-zoom-punch/）"}],"aliases":["crash-zoom-punch"],"verified":"2027-01-01","verified_how":["code_animation"],"verify_note":"2027-01-01 實跑的是撞停款。"},
  {"id":"sc-cursor-flyover","name":"游標帶路逐區飛近看","kind":"camera","media":["code-animation","slides","web"],"use_when":["一個頁面有三四個功能區，要一鏡看完又保留它們的相對位置","示範「點這裡會發生什麼」，要讓觀眾跟著游標看"],"avoid_when":["功能區超過五個","頁面素材解析度不夠放大到 1.3 倍","每個功能需要講很久（停留只有不到 1 秒）"],"viewer_sees":"先看到整頁全貌。游標先出發、沿一條微彎的弧線移到第一個功能區，鏡頭晚一點點跟上並推近。游標停一拍後按下，出現一圈擴散的圓環，介面隨即有反應（數字換掉、開關滑過去、圖表長高）。依序走完四區後，鏡頭拉回全貌，四處的變化同時留在畫面上。","timing":{"seconds":[6,9],"ease":"鏡頭三個量（x、y、縮放）用起步乾脆、落點很軟的緩入緩出（原始曲線 0.55,0,0.18,1，GSAP 用 power3.inOut 近似），每段 0.67 秒；游標移動 0.53 秒；每站總長約 1.47 秒，其中停留 0.8 秒，短於 0.5 秒就變成掃過。拉回全貌 0.8 秒。","beats":"四次點擊等距，可對在音樂的拍子或旁白每講一個功能的第一個字。"},"how":{"code_animation":"1. 把頁面按原尺寸畫在一個比畫面大的世界畫布（例 2400×1500），全貌縮放 0.66、特寫 1.3，以要讀的字在畫面上至少 40px 高反推。2. 鏡頭公式：translate(960 − x×s, 540 − y×s) scale(s)，x/y 是要對準的世界座標。3. 游標放在畫面座標（不跟著縮放），先動，鏡頭晚約 0.07 秒起步。4. 站與站之間縮放額外退 8% 再推回。5. 游標到位後約 0.2 秒按下：scale 1→0.84 用 0.1 秒，再用 back.out 彈回。6. 每次點擊放一個 80px 圓環，0.6 秒內 scale 0.3→1.5 並淡出。7. 介面反應在按下後 0.07 秒才開始。","live_footage":"螢幕錄影素材：用 ffmpeg zoompan 分段指定中心與倍率做逐區推近；游標與圓環用疊層 PNG 序列或 drawbox/overlay 加上。錄影本身的游標若已存在，就只做鏡頭與圓環。","slides_web":"網頁：外層 div 用 CSS transform 切換對準點，游標是另一個絕對定位元素。簡報：每區一頁，用縮放轉場，游標用移動路徑動畫。"},"pairs_with":["sc-crash-zoom-punch","sc-type-and-filter"],"pairs_hint":["每次點擊一聲輕的 click 音效"],"pitfalls":["鏡頭還在動就點擊，介面反應會被運動模糊吃掉；游標與鏡頭的時間要成對調整","走訪順序要相鄰（順時針或 Z 字），對角跳會暈","亮底介面的運動模糊不要太重，否則像失焦","換成直式畫面時所有對準點要重標，不可直接沿用"],"caution":["overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"cursor-flyover（references/shots/camera/cursor-flyover.md；demos/camera/cursor-flyover/）"}],"aliases":["cursor-flyover"],"verified":false},
  {"id":"sc-depth-layer-moves","name":"三層不同速度橫移出景深","kind":"camera","media":["code-animation","live-footage","slides","web"],"use_when":["平面截圖要看起來有厚度，例如橫向瀏覽一排卡片或一整頁","需要一個安靜但有質感的過場畫面，最後停在主角上"],"avoid_when":["只有單一張圖、拆不出前中後層","內容需要逐字閱讀的密集文字"],"viewer_sees":"畫面往一側滑動，遠處的整頁背景動得最慢而且微糊偏淡，中間一排卡片清楚、是主要閱讀對象，最前面幾個放大的小標籤很快掠過鏡頭。標題字固定不動。滑到主角卡片正好在畫面中央時停下，主角微微浮起、加上描邊。","timing":{"seconds":[4,5.5],"ease":"橫移用不對稱緩入緩出（原始曲線 0.45,0,0.18,1；GSAP power2.inOut 或 power3.inOut），約 4.3 秒；主角浮起晚於停定約 0.27 秒、用 0.73 秒。","beats":"適合鋪在一整句旁白底下；主角浮起那一拍對旁白提到它的名字。"},"how":{"code_animation":"1. 三層各一個容器，共用一個位移量 D：背景層 x = 0.35D（放大一級、模糊 5px、飽和度 0.7）、中景 0.7D（不模糊）、前景 1.4D（模糊 7px）。標題層不動。2. D 的總量由「中景停下時主角卡在畫面中心」反推：D = −中景所需位移 ÷ 0.7。3. 一條 fromTo 同時驅動三層：\n tl.fromTo(bg,{x:0},{duration:4.3,ease:'power2.inOut',x:0.35*D},0.2)\n   .fromTo(mid,{x:0},{duration:4.3,ease:'power2.inOut',x:0.7*D},0.2)\n   .fromTo(fg,{x:0},{duration:4.3,ease:'power2.inOut',x:1.4*D},0.2)\n   .fromTo(hero,{scale:1},{duration:0.73,ease:'power3.out',scale:1.035},4.1);\n4. 模糊掛在層內的小元素上，不要掛在鋪滿畫面的整層。","live_footage":"實拍或截圖素材：把背景、主體、前景物各自去背成獨立圖層，用 ffmpeg overlay 的 x 運算式給三種速度（比例 0.35：0.7：1.4），背景層加 gblur 與 eq 降飽和。","slides_web":"網頁：scroll 視差同一原理，三層 translateX 乘不同係數。簡報：三組物件用相同時間、不同距離的移動路徑。"},"pairs_with":["sc-element-body-moves","sc-wall-reveal-moves"],"pitfalls":["層與層的速度差至少兩倍才看得出來；層數不要超過四層","沒有終點的等速橫移會像螢幕保護程式，一定要停在主角上","主要閱讀層不可模糊，且要用高解析素材","不要把一張真實頁面撕成碎片分層，整頁當一層、獨立元素另起一層"],"caution":["blur"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"depth-layer-moves（references/shots/camera/depth-layer-moves.md；demos/camera/depth-layer-moves/）"}],"aliases":["depth-layer-moves"],"verified":"2026-12-30","verified_how":["code_animation"],"verify_note":"照步驟做出來和描述一致。check 會對移出畫面的層報 escaped_container、panel_out_of_canvas 警告，屬於預期；前景物最後停的位置要避開主角。"},
  {"id":"sc-graze-face-tour","name":"貼著介面低飛元件落下","kind":"camera","media":["code-animation","slides","web"],"use_when":["要介紹一個介面的幾個區塊，想把介面拍成風景而不是截圖","介面內容要跟著鏡頭經過依序出現"],"avoid_when":["介面元件很少、撐不起連續經過","需要觀眾看清每個細節文字（斜角下字會變形）","整組要同時登場的鏡頭（那種要全體同一格落下，不要錯開）"],"viewer_sees":"鏡頭以很大的斜角貼著介面表面往前滑，側欄、頂列、清單像地形一樣掠過，遠處微糊。文字與元件一開始浮在介面上方 120 至 180px，下面有一塊同形狀的柔影；鏡頭經過時它們加速落回原位，影子同時縮小消失。整段可拆成三小段接力，段與段用短疊化銜接。","timing":{"seconds":[4,5],"ease":"落下用先慢後快、末端輕輕著地的曲線（原始 0.5,0.05,0.6,1；GSAP power2.in 接很短的 power1.out，或直接 power2.in），不要用緩出，否則像氣球飄落。鏡頭本身等速或極緩的緩入緩出。demo 是三段各 1.67 秒、段間疊化 0.23 秒。","beats":"元件依鏡頭前進方向先經過的先落；每個落地可對旁白念到該區塊名稱的時刻。"},"how":{"code_animation":"1. 外層 perspective 約 1050px，介面平面用 rotateX/rotateY 大角度傾斜並放大，沿一條路徑補間 x/y。2. 每個會落下的元件包兩層：本體與影子。本體 fromTo z（translateZ）從 150 到 0；影子是原位的模糊暗色塊，opacity 與 scale 跟著高度收斂到 0。3. 各元件的開始時間依鏡頭路徑排在整段的 20% 至 85% 之間，前一個還沒落完下一個就開始。4. 浮在空中的元件亮度提高約三成，才不會被暗部吃掉。5. 分段接力時相鄰兩段透明度要重疊至少 0.27 秒。\n tl.fromTo(el,{z:150},{duration:0.6,ease:'power2.in',z:0},t)\n   .fromTo(shadow,{opacity:0.35,scale:1.15},{duration:0.6,ease:'power2.in',opacity:0,scale:1},t);","live_footage":null,"slides_web":"網頁可用同樣的 CSS 3D 配合捲動進度；簡報不適用。"},"pairs_with":["sc-steep-tilt-glide","sc-neon-frame-orbit-drop"],"pairs_hint":["每個元件落地一聲很輕的點擊聲"],"pitfalls":["沒有影子時，浮起只會被看成一般位移，空間感不成立","影子落地時一定要歸零，固定不變的影子像貼紙","所有元件同一格落下像開關；一個落完才換下一個又太拖","段間透明度沒重疊會出現一格全黑"],"caution":["blur","3d"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"graze-face-tour（references/shots/camera/graze-face-tour.md；demos/camera/graze-face-tour/）"}],"aliases":["graze-face-tour"],"verified":false},
  {"id":"sc-overhead-camera-moves","name":"從俯視抬正或俯衝選一張","kind":"camera","media":["code-animation","slides","web"],"use_when":["開場要先給一點懸念再揭開整頁（抬正式）","有幾個頁面並列，要巡過一遍再選定其中一張進去（俯衝式）"],"avoid_when":["同一支片已經有另一個揭示型開場","同一段還有其他大幅運鏡","頁面素材不夠放大兩倍"],"viewer_sees":"抬正式：頁面一開始幾乎平躺，只看到遠端一條發亮的窄帶；鏡頭像抬頭一樣，頁面立起來、內容一排排進入畫面，稍微過頭再回正，最後留邊看得到舞台。俯衝式：三張頁面平躺在桌面上，鏡頭從上方橫向滑過，停一小拍、目標那張微微離桌亮起，接著鏡頭猛地往下扎、同時抬正，那張頁面變成滿版。","timing":{"seconds":[4,4.7],"ease":"抬正式：前 0.67 秒只慢抬 3 度，主動作 1.33 秒用不對稱緩入緩出（power3.inOut 近似），過頭 2.2 度後 0.33 秒回正。俯衝式：橫移 1.67 秒（緩入緩出）、停 0.27 秒、俯衝 0.93 秒（零速起步、長減速，原始曲線 0.36,0,0.12,1；GSAP power4.out 前面加一點緩入，或 expo.inOut）。落定後都要極慢推近 1.2 至 1.8%。","beats":"抬正的主動作對開場第一句旁白或音樂進拍；俯衝對「就是這個」那一句。"},"how":{"code_animation":"抬正式：1. 頁面 transformOrigin 設 50% 100%（下緣當鉸鏈），rotateX 從 86 度到 −2.2 度再回 0。2. 同一條進度同時帶 scale 2.5→0.84、perspective 700→1500（perspective 不能補間就用代理物件 onUpdate 寫入）。3. 背景光與浮塵反方向下移約 150px。俯衝式：1. 卡片排成一列，整列 rotateX 62 度；橫移段只動 x（+760→−360），角度不動。2. 俯衝段三個量同時跑：rotateX 62→−1.6→0、scale 1→2.04→2.0、x −360→0。3. transform 順序固定為 translateX→rotateX→scale。4. 卡片加 backface-visibility: hidden。\n tl.fromTo(row,{x:760},{duration:1.67,ease:'power2.inOut',x:-360},0)\n   .fromTo(row,{rotationX:62,scale:1},{duration:0.93,ease:'expo.inOut',immediateRender:false,rotationX:0,scale:2,x:0},1.93);","live_footage":null,"slides_web":"網頁：CSS 3D 加 transition 可做抬正式當首屏進場。簡報：沒有對應的內建轉場，可用預先算好的影片當背景。"},"pairs_with":["sc-basic-3d-scene","sc-space-camera-moves"],"pairs_hint":["抬正或俯衝時一聲低頻的 whoosh"],"pitfalls":["起始俯角不夠大（例如 55 度）會直接看到半頁，沒有窄帶的懸念","視點要在頁面上方，否則窄帶裡的字上下顛倒","橫移段不可動角度，否則巡視與選定兩個動作糊在一起","俯衝的三個量要同時跑，分先後會像兩個動作","落定後完全不動超過 1 秒會像當機，要有極慢推近或一個小動作"],"caution":["3d"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"overhead-camera-moves（references/shots/camera/overhead-camera-moves.md；demos/camera/overhead-camera-moves/）"}],"aliases":["overhead-camera-moves"],"verified":false},
  {"id":"sc-space-camera-moves","name":"整頁炸開分層或俯衝降落","kind":"camera","media":["code-animation","slides","web"],"use_when":["要說明一個產品或畫面由哪些部分組成（炸開分層）","從全局俯瞰直接落到一個主角區塊，當章節開頭（俯衝降落）"],"avoid_when":["整頁只有一張圖、切不出各部件","一支片已經用過兩次這類大動作","主角區塊的素材不夠放大到 1.35 倍"],"viewer_sees":"炸開分層：整頁以約 54 度斜躺在檯面上，五個部件沿垂直方向一層層升起、懸在半空，各自有影子落在底板上，旁邊拉出編號說明；鏡頭慢慢繞 10 度。一拍後說明先收，部件由上而下依序落回，落座時整組微微下沉再回彈，一道光掃過。俯衝降落：從幾乎正上方看著浮在地面上方的頁面，鏡頭先微微上提，接著越衝越快扎下去，快到時像被氣墊頂住般長長地減速，停在主角卡片的特寫。","timing":{"seconds":[3.5,5.7],"ease":"炸開：每層用有一次過衝的彈性（GSAP back.out(1.4) 或 elastic 很輕），層間隔 0.17 秒；合體用緩入 0.47 秒、層間隔 0.1 秒。俯衝：前 0.8 秒建立＋上提 2.5%，主俯衝 0.83 秒用 power3.in 走完 82% 行程，氣墊 0.67 秒用 power4.out（五次方緩出）走剩下 18%，落定後停 1.2 秒。82 比 18 的比例比秒數重要。","beats":"炸開的每一層升起可對旁白念到該部件；合體落座對一句的句尾。俯衝的切換點（最快→氣墊）對重拍。"},"how":{"code_animation":"炸開：1. 容器 perspective 2400px，頁面 translate＋scale＋rotateX 54＋rotateZ −34，preserve-3d。2. 各部件絕對定位，fromTo z 到 150／270／400／520／640，離鏡頭遠的（頁面上方）要升得越高。3. 每層在底板上放一個影子，升高時下移、變淡變糊。4. 炸開時整體 scale 0.56→0.47 退遠。5. 合體後整組 y 下沉 8px 再回彈。俯衝：一個進度值同時驅動 rotateX 72→0、scale 0.42→1.35 與位移，transformOrigin 釘在主角卡片中心；頁面按 1.35 倍排版再縮回，特寫才不糊。\n tl.fromTo(layers,{z:0},{duration:0.9,ease:'back.out(1.4)',stagger:0.17,z:i=>[150,270,400,520,640][i]},0.8)\n   .to(layers,{z:0,duration:0.47,ease:'power2.in',stagger:{each:0.1,from:'end'}},3.6);","live_footage":null,"slides_web":"網頁：炸開分層適合做成捲動或滑鼠移入觸發的 CSS 3D。簡報：可用預先渲染的影片；內建動畫做不出層間深度。"},"pairs_with":["sc-basic-3d-scene","sc-tension-camera-moves"],"pairs_hint":["合體落座一聲低沉的卡入聲","俯衝一聲由弱到強的氣流聲"],"pitfalls":["各層升高一樣高，會被看成整頁浮起","影子、厚度邊、底板上的插槽輪廓三個線索少一個，層間關係就糊","說明字小於 32px 讀不清；引線要從部件外緣拉出，不要穿過別層","俯衝的三個量要由同一個進度驅動，分開補間會打架","大面積漸層背景不要放進運動模糊裡，會出現色環"],"caution":["3d","overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"space-camera-moves（references/shots/camera/space-camera-moves.md；demos/camera/space-camera-moves/）"}],"aliases":["space-camera-moves"],"verified":false},
  {"id":"sc-steep-tilt-glide","name":"斜立長頁從鏡頭前滑過","kind":"camera","media":["code-animation","slides","web"],"use_when":["有一張很寬或很長、分很多區塊的頁面，要快速帶過全貌","暗色調、想要有透視張力的瀏覽段落"],"avoid_when":["頁面寬度不到三個畫面（兩秒就滑完）","需要觀眾讀清楚每一區的小字","同一段已經用了貼面低飛"],"viewer_sees":"鏡頭完全不動。頁面像一堵斜牆立著，右邊貼近鏡頭、左邊退到遠處消失；頁面自己沿著牆面方向橫向滑動，內容像車廂一樣依序掠過。快的時候帶淡淡的殘影。一開始整面偏暗，約 1.4 秒內亮起；頁面上的文字與元件從懸空 230 至 280px 處依序落回原位。","timing":{"seconds":[4,6],"ease":"滑動曲線起步柔和、之後接近等速、結尾不完全停下（原始曲線 0.3,0.12,0.72,0.9；GSAP 可用 power1.inOut 截掉尾段，或 none 加很短的緩入）。結尾不要停死，直接切到下一鏡。","beats":"等速滑動適合鋪在一整句列舉式的旁白下；每個區塊落下對旁白念到它。"},"how":{"code_animation":"1. 外層 perspective 1100px、perspective-origin 30% 58%，整段不變。2. 頁面容器 transformOrigin 左上，rotateY −60 度、rotateZ −2 度，整段不變；可接受範圍 55 至 65 度。3. 只補間頁面內層的 x：+60→−4100（頁面寬約 6200）。4. 殘影：再放三份半透明的頁面副本，位置落後 0.05、0.11、0.16 秒，透明度跟速度成正比，慢下來就消失。5. 壓暗層 opacity 0.7→0.4→0 於 0 至 1.47 秒。6. 懸空元件照貼面低飛的做法依序落下。\n tl.fromTo(page,{x:60},{duration:4,ease:'none',x:-4100},0)\n   .fromTo(shade,{opacity:0.7},{duration:1.4,ease:'power1.out',opacity:0},0);","live_footage":"長截圖素材：ffmpeg 的 perspective 濾鏡把圖斜立，再用 crop 的 x 運算式橫移；殘影可用 tmix 疊前幾格。效果有限，建議仍用 HTML 做。","slides_web":"網頁：可做成首屏裝飾，用 CSS 3D 加捲動驅動 x。簡報不適用。"},"pairs_with":["sc-graze-face-tour"],"pairs_hint":["一段持續的低頻滑行聲"],"pitfalls":["鏡頭的任何參數一動，意思就從「頁面自己展示」變成「鏡頭炫技」","角度小於 55 度張力不夠，大於 65 至 70 度字讀不清","滑到一半停死會很突兀","殘影濃度固定不變會像疊影故障","來源程式裡有一行舊註解寫 −38 度，實際採用值是 −60 度"],"caution":["3d"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"steep-tilt-glide（references/shots/camera/steep-tilt-glide.md；demos/camera/steep-tilt-glide/）"}],"aliases":["steep-tilt-glide"],"verified":false},
  {"id":"sc-tension-camera-moves","name":"時間凍結繞看或拉遠孤立","kind":"camera","media":["code-animation","slides","web"],"use_when":["核心數字或圖表出現的那一刻，要讓觀眾覺得值得停下來看（凍結繞看）","結尾收束，要表達全片只為這一件事（拉遠孤立）"],"avoid_when":["同一鏡已經有變速或定格標註","結尾已經安排了所有元素一起合照式的收場","畫面只有單一平面加純色底（繞看時看不出鏡頭在動）"],"viewer_sees":"凍結繞看：長條圖長到一半，柱頂噴出的火花和滾動中的數字一起停在半空；鏡頭繞到側面約 52 度看一眼、慢慢漂一下再繞回來，時間恢復，圖表長完。拉遠孤立：從一張發光主卡的特寫開始往後拉，周圍八張卡由近到遠一張張熄掉、背景沉入暗色，最後只剩主卡懸在中央、靜止不動。","timing":{"seconds":[5,5.7],"ease":"凍結繞看：內容用 0.27 秒減速到停、凍結 1.73 秒、0.27 秒恢復；鏡頭繞出 0.87 秒（緩入緩出）、頂點慢漂 0.4 秒、繞回 0.73 秒。拉遠孤立：scale 2.2→0.62 用 3.67 秒 power3.out；第 1 秒起每 0.27 秒熄一張，每張 0.53 秒；結尾真的靜止至少 1.33 秒。","beats":"凍結點對旁白講出關鍵數字前的停頓或音樂抽掉的那一拍；拉遠孤立放在最後一句旁白，靜止段留給尾音。"},"how":{"code_animation":"凍結繞看：1. 內容動畫（柱子、火花、計數）放在一條子時間軸，主時間軸用 tl.to(sub,{timeScale…}) 不可靠，改成主時間軸補間子時間軸的 progress：先正常前進，再用 0.27 秒緩到停，停 1.73 秒，再緩回。2. 鏡頭是另一組補間，不受凍結影響：場景容器 perspective 1800px，rotateY 0→−52、rotateX 抬 6 度、往前 160px。3. 場景裡要有不同深度的東西（火花有 z、地面格線、遠牆）。拉遠孤立：1. 版面按 2.2 倍排好，容器 transformOrigin 鎖在主卡中心。2. 兄弟卡依距離排序後 stagger 熄滅：opacity→0、scale→0.97。3. 背景在 2 至 3.67 秒換成深色，主卡外光同時淡入。\n tl.fromTo(stage,{scale:2.2},{duration:3.67,ease:'power3.out',scale:0.62},0)\n   .to(sibs,{duration:0.53,ease:'power3.out',stagger:0.27,opacity:0,scale:0.97},1);","live_footage":"拉遠孤立可用實拍：ffmpeg zoompan 由特寫退到全景，同時用 vignette 或遮罩疊層把周圍壓黑。凍結繞看在實拍做不到（需要立體場景），寫 null 也可；只做定格可用 tpad 或 freeze。","slides_web":"簡報：拉遠孤立可用縮放轉場加其他物件淡出近似。網頁：兩式都可用 CSS 3D，適合做成捲動段落的收尾。"},"pairs_with":["sc-space-camera-moves","sc-impact-feedback"],"pairs_hint":["凍結時聲音抽掉或一聲低頻下沉","孤立後留白不加音效"],"pitfalls":["凍結期間內容必須完全靜止、鏡頭在動；兩者共用同一個時間就做不出來","硬停硬起沒有變速感，要有減速與恢復","繞超過 70 度面板會變成一張紙","熄滅順序亂掉會像故障，要由近到遠","用 transform 放大做特寫字會糊，要按放大後尺寸排版再縮小"],"caution":["3d"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"tension-camera-moves（references/shots/camera/tension-camera-moves.md；demos/camera/tension-camera-moves/）"}],"aliases":["tension-camera-moves"],"verified":false},
  {"id":"sc-terminal-3d","name":"終端機視窗逐窗打字","kind":"camera","media":["code-animation","slides","web"],"use_when":["要示範兩三步的指令流程，不想只是一個視窗往下捲","開發者工具的安裝或使用步驟"],"avoid_when":["指令很長或輸出超過五行","步驟超過四個","觀眾不是技術背景、看不懂終端機"],"viewer_sees":"三個終端機視窗放在立體空間的不同位置與角度。鏡頭先停在第一個，指令一個字一個字打出來、游標緊跟在字尾，停一下後輸出一行行很快地印出。鏡頭飛往下一個視窗，途中退遠到三個視窗同時入鏡再推近。最後一個視窗印出完成狀態，只有那一行發亮。","timing":{"seconds":[7,9],"ease":"飛行 1 秒，不對稱緩入緩出（power3.inOut 近似）；途中退遠量照 sin 曲線鼓起再回來。每站停 2 至 3 秒，要容得下打字約 0.67 秒、輸出約 0.67 秒、再讀至少 0.47 秒。打字每字 0.025 至 0.055 秒且不等速，空格多停 0.02 秒；輸出每行 0.2 秒淡入並左移 10px 收回，行距 0.13 秒。","beats":"打字與輸出可對鍵盤聲；旁白在輸出印完後講結果。飛行中不打字。"},"how":{"code_animation":"1. 每個視窗用 translate3d＋rotateY 擺位（x 間距約 1500px、z −220 至 +260、rotateY 正負 14 至 28 度），按實際顯示尺寸排版（例 1180×620、指令 52px、輸出 38px）。2. world 的變換＝translateZ(−退遠量) rotateX(−4) rotateY(視角−視窗角度) translate3d(−x,−y,−z)；每站留 8 至 10 度側視角，不要完全正對。3. 飛行時退遠量加上 1250×sin(π×進度^0.85)。4. 打字：把指令拆成一字一個 span，未打出的字不要用透明佔位（游標會跑到行尾），用時間軸逐字 set display 或改 innerText，間隔用固定的不等距陣列。5. 非焦點視窗模糊最多 3px、亮度降到 0.62。6. 最後留至少 0.8 秒不動。","live_footage":null,"slides_web":"網頁：可做成首頁的指令示範區，用 IntersectionObserver 觸發（影片渲染時仍須用時間軸）。簡報：每個視窗一頁、打字用逐字出現動畫，沒有空間飛行。"},"pairs_with":["sc-basic-3d-scene","sc-document-typewriter-reveal"],"pairs_hint":["鍵盤敲擊聲","完成時一聲提示音"],"pitfalls":["視窗、world、地面格線三處的變換要用同一套算式，改一處另兩處要跟著改，否則地面會滑動","側視角超過 18 度，等寬字被壓扁讀不清","等速打字像機器回放；每字超過 0.08 秒觀眾會不耐煩","輸出要像吐出來的，滑入超過 0.4 秒就像簡報動畫","畫面上的指令與輸出要是真的能跑的指令與腳本裡有的內容"],"caution":["blur","3d"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"terminal-3d（references/shots/camera/terminal-3d.md；demos/camera/terminal-3d/）"}],"aliases":["terminal-3d"],"verified":false},
  {"id":"lm-slow-push-hold","name":"落定後極慢推近撐住停留","kind":"camera","media":["code-animation","live-footage","slides"],"use_when":["照片、實拍或產品畫面要停幾秒讓人看，又不想完全不動","一整句旁白底下的單一畫面"],"avoid_when":["畫面主角是標題或文字卡（落定的標題要完全靜止）","片尾會被當封面的那一格","場景後半才突然開始推"],"viewer_sees":"所有東西到位之後，整個畫面用兩到四秒極慢地放大 2–4%，幾乎察覺不到，只覺得畫面還活著。","timing":{"seconds":[1.4,4.0],"ease":"等速或極輕的兩端緩（none／power1.inOut），不能看得出加減速","beats":"從所有東西到位那一刻開始，推到換場為止"},"how":{"code_animation":"只給場景最外層容器一條補間：tl.fromTo(stage,{transformOrigin:'50% 50%',scale:1},{duration:停留秒數,ease:'none',transformOrigin:'50% 50%',scale:1.03},落定時間)。照片或影片底圖可以反過來由 1.12 收到 1（2.6–3.4 秒）。元素自己的進場放在內層，慢推放在外層，兩者不搶同一個 transform。同一時間除了這個慢推，最多再一個元素在動。","live_footage":"ffmpeg zoompan。靜態圖：z='min(1+0.03*on/N,1.03)':d=N:s=輸出尺寸:fps=格率，N 是這一段的總格數，圖先放大到輸出尺寸的兩倍再做，避免抖動。影片來源用同一個算式，但 d=1（每個輸入格只出一格）。x 設成 iw/2-(iw/zoom/2)、y 設成 ih/2-(ih/zoom/2) 才是從中心推；幅度不超過 4%。","slides_web":"CSS：外層容器由 scale(1) 過渡到 scale(1.03)，時間等於停留時間、linear；簡報用「放大／縮小」強調動畫，幅度 103%。"},"check":["放大幅度 1→1.02–1.04，時長 1.4–4 秒","ease 用 none 或 power1.inOut，不用有明顯加減速的曲線","一個場景只給一層（最外層容器）做，不要每個元素各自呼吸","照片或影片底圖可反向：1.12→1 慢慢收，時長 2.6–3.4 秒","同一時間除了這個慢推，不超過一個其他元素在動"],"pairs_with":["sc-blur-slide"],"pitfalls":["每個元素各自呼吸會變成一片晃動：只給一層做","幅度超過 4% 就看得出在推，變成另一種鏡頭","既有規則把「標題落定後還在慢慢放大」列為看起來像套版的預設：只用在圖像畫面","文字跟著慢漂、呼吸或慢推時，算出來的片會一格一格跳或邊緣微閃（字只畫在整數像素上）：給那個元素加 will-change: transform，或改成短進場後完全靜止；見 code-animation-video 的 references/pitfalls.md〈文字與字型〉「文字進場之後還在一格一格跳」"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-*（幾乎每個範本的停留段都有一個 scale 1→1.02–1.04 的慢推）"}],"aliases":["lm-kit-slow-push-hold"],"verified":"2026-12-30","verified_how":["code_animation","live_footage"],"verify_note":"程式動畫與 ffmpeg zoompan（靜態圖與影片來源各一次）都實跑過；3% 的推近在首尾兩格比對看得出來。"},
  {"id":"ambient-parallax","name":"前後景不同速的視差","kind":"camera","media":["code-animation","slides","web"],"use_when":["鏡頭平移、捲動敘事、有景深的插畫場景"],"avoid_when":["文字層","手機直式","容易頭暈的內容"],"viewer_sees":"畫面移動時前景移得快、背景移得慢，出現遠近感。","timing":{"seconds":[0.6,3.0],"ease":"各層同一條兩端緩","beats":"鏡頭移動落在旁白子句上"},"how":{"code_animation":"各層包在各自的外層，同一時間補間 x：前景 D、中景 0.5D、背景 0.2D、最遠 0.1D；層數不超過三。","live_footage":"把背景與前景分層（去背）後各自做不同幅度的 zoompan 或 overlay 位移。","slides_web":"CSS：scroll-timeline 或用 transform 依捲動量乘倍率；捲動驅動的總位移小於 100 px；滑鼠驅動前景 10–20 px、背景反向 5–10 px、0.1–0.2 秒的跟隨延遲。"},"pairs_with":["pr-depth-by-speed","pr-counter-motion"],"pitfalls":["文字跟著視差，變得難讀","超過三層"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"our_rule":"hyperframes/references/motion-principles.md:14（只提到）","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/ambient-continuous.md〈Parallax〉"}],"verified":"2027-01-01","verified_how":["code_animation"]}
 ]
}
AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_CAMERA_JSON_0B66865FE4

# motion-craft/assets/catalog/caption.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/caption.json")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/caption.json" <<'AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_CAPTION_JSON_64D566C193'
{
 "kind": "caption",
 "count": 2,
 "entries": [
  {"id":"sc-type-rhythm-sync","name":"字跟著鼓點變粗或跟讀上色","kind":"caption","media":["code-animation","live-footage","web"],"use_when":["標題要跟音樂重拍一起動（字重脈動）","口播或旁白的重點句，想讓觀眾跟著唸到哪看到哪（逐詞上色）","一屏六個詞以內的標語"],"avoid_when":["這一段沒有聲音（脈動會像抽搐、上色會像莫名變色）","字重脈動已經在同一支片用過一段","要上色的句子不是講者實際講的話","一屏超過六個詞（拆行或拆鏡）"],"viewer_sees":"字重脈動：細體標題在每個鼓點瞬間撐成粗體，約 0.3 到 0.4 秒彈回細體，字的位置不動；每小節第一拍多撐寬一點，第二小節起上下各多一行描邊字晚一點跟拍，最後一拍停在粗體不再回細。逐詞上色：一句兩行的標語，講到哪個詞，那個詞就由左到右填上強調色，下方一條短線跟著伸長；唸完的詞退成一般字色並保持，線從左收掉。","timing":{"seconds":[5,5.5],"ease":"脈動：命中那一格直接到最粗，之後用略快於線性的衰減（約 power1.out）0.3 到 0.43 秒歸零，中間的字先回、兩側的字晚回。上色：詞內線性（ease none），因為語速是等速的","beats":"脈動：拍距必須大於最長的衰減時間（128 BPM 一拍 0.47 秒，衰減最長 0.43 秒）。上色：每個詞的起訖時間取自旁白逐詞時間戳，詞與詞之間留 0.13 到 0.33 秒換氣，長詞給比較長的時間；結束後靜止至少 0.67 秒"},"how":{"code_animation":"字重脈動：1. 用可變字重字型，每個字放在依最粗字重排好的固定寬度槽位，整行不會重排。2. 拍點時間寫成陣列（從音樂節拍表來）。3. 每拍對每個字：tl.fromTo(字,{'--wght':900},{duration:0.3~0.43,ease:'power1.out','--wght':250},拍點)，CSS 用 font-variation-settings:'wght' var(--wght)。4. 重拍加 scaleX 1.06→1。沒有可變字型時改成兩層字（細、粗）交叉 opacity。逐詞上色：1. 每個詞兩層同字疊放，底層淡色、上層強調色。2. 上層用 clip-path: inset(0 100% 0 0) → inset(0 0 0 0)，duration=該詞時長，ease none，位置=該詞起音。3. 詞下短線 scaleX 0→1 同步。4. 唸完用 0.33 秒把上層顏色換成主字色，短線 0.2 秒收掉。","live_footage":"逐詞上色可用 ASS 字幕的卡拉 OK 標籤（\\kf）由逐詞時間戳產生，再用 ffmpeg 的 subtitles 濾鏡燒進畫面；字重脈動做成透明字卡影片後 overlay。","slides_web":"網頁：上色用 background-clip:text 加 background-size 由 JS 依音訊 currentTime 更新。簡報：不適用（對不準聲音）。"},"pairs_with":["sc-pill-slot-cycle"],"pairs_hint":["逐詞時間戳（WhisperX 對齊）","音樂節拍表"],"pitfalls":["槽位如果照一般字重排，撐粗時字會互相擠壓重疊","兩拍衰減重疊會變成抽搐","遞進靠加層（第二小節才加描邊行），不要一開始就把牌打完","整行只用一層遮罩上色要精確量每個詞的像素位置，容易漂；逐詞獨立疊層比較穩","跟讀短線太細太淡，縮圖時看不見（1080p 至少約 8 像素高）","時間平均分配會像機器朗讀，一定要用真實逐詞時間","不要讓整個畫面跟著每拍縮放，只動字"],"caution":["layout-size","clip-path"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/typography/type-rhythm-sync.md；demos/typography/type-rhythm-sync/（FontWeightPump／KaraokeFillSync 兩個變體）"}],"verified":false},
  {"id":"cm-keyword-caption-build","name":"字幕跟著講、關鍵詞加重","kind":"caption","media":["code-animation","live-footage"],"use_when":["講者說到一句重點，想把它留在畫面上","一句話裡有一兩個詞特別重要"],"avoid_when":["整段都上這種字幕（它是強調用，不是全程字幕）","句子超過兩行"],"viewer_sees":"講者下半身上方出現兩行平衡的字幕，底下有一層很淡的漸層襯底。字一個詞一個詞在原位出現，不彈不跳；關鍵詞比較粗、有一條細底線並帶強調色。整句出現後不再有任何字移動，停到這句講完。","timing":{"seconds":[3,7],"ease":"每個詞 ease none、0.10 秒，只有濃淡變化；出現後絕不位移","beats":"每個詞的出現時間取逐字稿裡那個詞的開始時間；沒有逐詞時間時才平均分配"},"how":{"code_animation":"兩行置中放在字幕帶正上方（不進字幕帶，底部留給正式字幕）。tl.fromTo(word_i,{opacity:0},{duration:0.1,ease:'none',opacity:1},t_i)。關鍵詞用較重字重＋1–2 px 底線＋強調色，三者並用，單色輸出也分得出來。","live_footage":"把字幕層算成透明片段 overlay 到實拍；或用 ASS 字幕的逐詞 \\k 時間加粗關鍵詞。位置照既有安全區設定。","slides_web":null},"pairs_with":["cm-title-behind-presenter-takeover","cm-topic-cloud-behind-presenter"],"pitfalls":["字只能是講者真的講過的話","不要給每個詞加底色方塊，會變成一排磁磚","關鍵詞一句最多兩個"],"caution":["layout-size"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-type-keyword-caption（Keyword Caption Build）"}],"verified":"2026-12-30","verified_how":["code_animation"]}
 ]
}
AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_CAPTION_JSON_64D566C193

# motion-craft/assets/catalog/data.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/data.json")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/data.json" <<'AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_DATA_JSON_019727134B'
{
 "kind": "data",
 "count": 15,
 "entries": [
  {"id":"sc-before-after-slider-scrub","name":"前後對比拉桿先甩後慢掃","kind":"data","media":["code-animation","live-footage","slides","web"],"use_when":["同一個畫面有處理前與處理後兩版，要一鏡講清差別","修圖、調色、重構、最佳化這類「用了之後」的效果"],"avoid_when":["兩版的版面或機位不同（會被看成兩個頁面）","差別很細微、要放大才看得到","沒有真實的處理前素材"],"viewer_sees":"畫面幾乎全是處理前的樣子，左邊有一支帶圓把手的直桿。直桿先往左縮一下蓄力，接著很快甩到畫面右側約四分之三處、彈回到七成，桿子掃過的地方換成處理後的樣子。停一下後，直桿用大約五分之一的速度慢慢掃回四成的位置，最後完全靜止。","timing":{"seconds":[4,5],"ease":"蓄力 0.13 秒；快甩 0.4 秒用強緩出（power4.out），8%→76%；回彈 0.4 秒到 70%（緩入緩出）；停 0.6 秒；慢掃 1.6 秒到 40%（緩入緩出）；結尾靜止至少 1.33 秒。快慢比約 5 比 1，小於 3 比 1 就感覺不出對比。","beats":"快甩對旁白「變了」的重音；慢掃鋪在說明差別的那一句下。"},"how":{"code_animation":"1. 兩版完全疊齊，處理後在上層，外面包一個 overflow hidden 的遮罩容器。2. 不要補間 clip-path 或 width；改用「遮罩容器往右移、裡面的圖往左移同樣距離」的雙層 x 位移，讓露出的邊界跟直桿同一個 x。3. 直桿與把手跟著同一個數值。\n const p={v:8};const W=1920;\n const draw=()=>{const x=W*p.v/100;gsap.set(bar,{x});gsap.set(mask,{x:x-W});gsap.set(after,{x:W-x});};\n draw();\n tl.to(p,{duration:0.13,ease:'power2.inOut',onUpdate:draw,v:6.5},0.33)\n   .to(p,{duration:0.4,ease:'power4.out',onUpdate:draw,v:76},0.47)\n   .to(p,{duration:0.4,ease:'power2.inOut',onUpdate:draw,v:70},0.87)\n   .to(p,{duration:1.6,ease:'power2.inOut',onUpdate:draw,v:40},1.87);\n4. 把手在快甩時 scaleX 拉到最多 1.18，停下回 1。5. 「處理前／處理後」標示放在內容區空白處。","live_footage":"ffmpeg：兩段同機位素材用 blend 或 overlay 搭配隨時間變化的 crop 寬度（或 xfade 的 wipeleft 自訂進度做不到變速，建議用 crop＋overlay 的運算式）；直桿用 drawbox 跟著同一個 x 運算式。","slides_web":"網頁：常見的比較滑桿元件，進場時自動跑一次再交給使用者拖。簡報：用擦去（Wipe）動畫近似，沒有變速與直桿。"},"pairs_with":["sc-theme-switch-moves"],"pairs_hint":["快甩一聲短 whoosh","回彈一聲輕 tick"],"pitfalls":["直桿和露出邊界差一點點就穿幫，兩者要用同一個數值","處理前不要故意做醜，要用真實的舊狀態","慢掃停在四成而不是掃回原點，畫面上才留得住處理後的結果","標示不要壓到頭像或側欄等內容"],"caution":["layout-size","clip-path"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"before-after-slider-scrub（references/shots/data/before-after-slider-scrub.md；demos/data/before-after-slider-scrub/）"}],"aliases":["before-after-slider-scrub"],"verified":false},
  {"id":"sc-chart-live-moves","name":"圖表自己演出數據的事件","kind":"data","media":["code-animation","slides","web"],"use_when":["要表達系統是即時在跑的，而且中途發生一件事（即時波形）","要表達一個總數是由很多個體組成的（點群重組）","要表達成長大到原本的刻度裝不下（爆表重標）"],"avoid_when":["沒有真實的標題、軸標、單位與數字（用假資料會沒有說服力）","同一段想把三種都用上","數據差距不大，卻想用爆表來誇大"],"viewer_sees":"即時波形：曲線在右端固定位置持續寫入、舊資料往左流走，中途出現一次振幅約 2.2 倍的尖峰，讀數跳大並換成強調色，之後曲線煞停、鏡頭慢慢靠向尖峰。點群重組：320 個小圓點先散著，移動聚成三堆（各有名稱），再排成三根柱子（有軸標），最後拼成一個大數字。爆表重標：折線正常爬升，最新一個值衝破圖表上緣 226px、插進標題區，停半拍，縱軸刻度整組換掉、舊的線被壓成貼近底部，新值落回圖內並標出數字。","timing":{"seconds":[5.5,6.4],"ease":"即時波形：每格左移 8px（每秒 240px），煞停 0.47 秒用三次方緩出。點群：每一幕移動 0.8 秒、每點隨機錯開最多 0.27 秒，用帶一次過衝的彈性（back.out(1.2) 或輕的 elastic）；三幕間隔約 1.27 秒。爆表：畫線 1.4 秒，衝出 0.47 秒（帶一點過頭的緩入緩出），停 0.6 秒，重標 0.47 秒強緩出。三種結尾都要完全靜止至少 1.2 秒。","beats":"尖峰、每一幕聚集、衝破上緣，各對旁白講到那個事實的時刻；尖峰與重標各只發生一次。"},"how":{"code_animation":"即時波形：波形寫成「時間→y」的純函式（不用亂數），用代理物件 onUpdate 重畫 SVG path 或 canvas；尖峰用一個高斯形的突起加在函式上。點群：預先算好每個點在四個隊形的座標（散佈、三堆用向日葵螺旋排、柱狀格子、數字字形取樣），每一幕 fromTo x/y 並用固定種子決定錯開量；移動中的點可沿方向拉長一點。爆表：新值的線段 y 先補間到上緣外 226px，再同時做三件事：舊刻度往上飛出並淡出、新刻度滑入、舊折線 scaleY 壓扁（transformOrigin 在底線）。\n tl.fromTo(dots,{x:i=>A[i].x,y:i=>A[i].y},{duration:0.8,ease:'back.out(1.2)',delay:i=>DELAY[i],x:i=>B[i].x,y:i=>B[i].y},0.8);\n（DELAY 是建構時用帶種子的函式（如 mulberry32）算好的每點延遲陣列，每次渲染結果相同。）","live_footage":"實拍畫面上疊圖表：把圖表做成透明背景的影片（HTML 渲染成帶 alpha 的 mov 或綠幕），用 ffmpeg overlay 疊上。圖表本身無法用濾鏡做。","slides_web":"網頁：三種都適合做成捲到才播放的圖表（影片渲染仍用時間軸）。簡報：爆表重標可用兩頁加轉化（Morph）近似；另外兩種建議嵌影片。"},"pairs_with":["sc-gauge-readout-moves","sc-crash-zoom-punch"],"pairs_hint":["尖峰一聲警示短音","每幕聚集一聲 whoosh","重標一聲刷動聲"],"pitfalls":["讀數、刻度、標籤字級至少 32px，圖表要撐滿畫面而不是縮在小卡片裡","只有事件或主角用強調色，其餘保持中性，否則看不出重點","點太少拼不出數字；最後一幕的點數要剛好等於字形的取樣點數","衝出幅度太小（例如 80px）沒有爆表的感覺","數字與標籤必須是腳本或資料裡真的有的"],"caution":["overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"chart-live-moves（references/shots/data/chart-live-moves.md；demos/data/chart-live-moves/）"}],"aliases":["chart-live-moves"],"verified":false},
  {"id":"sc-gauge-readout-moves","name":"儀表指針甩滿再落到真值","kind":"data","media":["code-animation","slides","web"],"use_when":["儀表板開場，要有系統啟動、準備就緒的儀式感（指針自檢）","單一指標有很大的跳升，例如上限變三倍（刻度帶滾動）"],"avoid_when":["數值變化很小","畫面裡已有真實儀表元件卻另外畫一組假的","需要同時比較很多指標"],"viewer_sees":"指針自檢：三個並排的圓形儀表先亮起，指針很快甩到滿刻度（270 度），掃過的刻度依序點亮，再彈回到真實數值、略為過頭約 8 度後停住；三個儀表由左到右各晚 0.13 秒；指針停住的同一格，下方數字彈出，全部停好後狀態文字由「自檢中」換成「就緒」。刻度帶滾動：讀數窗和指針固定在畫面中線，一整條直的刻度帶從後面滾過，先慢慢爬到舊上限、頂住，上限線斷開，刻度帶往回縮一點後高速衝過（最快每格約 100px、帶直向模糊），衝過頭再彈回，新上限剛好停在指針上。","timing":{"seconds":[4.7,5],"ease":"指針自檢：甩滿 0.4 秒用三次方緩出，回落用彈性（勁度約 120、阻尼依行程調到剛好過頭 8 度；GSAP 用 back.out 或 elastic.out(1,0.6) 近似），數字彈出 0.3 秒帶過衝。刻度帶：慢爬 1.27 秒、回縮 0.17 秒、衝刺 0.73 秒（原始曲線 0.55,0,0.25,1；power3.inOut 近似）、彈性煞停。停住後至少 1 秒完全鎖死。","beats":"指針落定與數字彈出對旁白念出該數字；刻度帶煞停對「現在是多少」那一句。"},"how":{"code_animation":"指針自檢：1. 儀表用 SVG 畫弧與刻度，指針是一個群組，旋轉中心在圓心（transformOrigin 兩端都寫清楚）。2. fromTo rotation 0→270 用 0.4 秒，接著 to 真值角度用 back.out。3. 刻度點亮用 stagger 對齊指針掃過的時間，0.8 秒內暗回去。4. 三個儀表各延後 0.13 秒。刻度帶：1. 刻度帶是一條很長的直向元素，每單位 5px；只補間它的 y。2. 讀數窗內的數字由同一個代理數值換算，onUpdate 寫入並取整數。3. 衝刺段疊一兩層上下位移的半透明副本當直向拖影。\n tl.fromTo(needle,{rotation:0},{duration:0.4,ease:'power3.out',rotation:270,svgOrigin:'150 150'},0.2)\n   .to(needle,{duration:0.9,ease:'back.out(1.6)',rotation:target},0.6)\n   .fromTo(value,{opacity:0,scale:0.8},{duration:0.3,ease:'back.out(2)',opacity:1,scale:1},1.4);","live_footage":"把儀表渲染成透明背景影片後用 ffmpeg overlay 疊在實拍上；儀表本身無法用濾鏡做。","slides_web":"網頁：儀表板載入時跑一次自檢很合適。簡報：指針可用陀螺（旋轉）動畫兩段近似，刻度帶可用直向移動路徑。"},"pairs_with":["sc-chart-live-moves","sc-slam-entrance-moves"],"pairs_hint":["甩針一聲刷聲、落定一聲嗒","刻度帶衝刺的低頻滾動聲、煞停一聲悶響"],"pitfalls":["指針只甩到真值就沒有自檢的儀式感，一定要先到滿刻度","回落沒有過頭會像電子錶；過頭太多又像彈簧玩具","三個儀表同時動像複製貼上","刻度帶衝得不夠快會被看成等速爬升","停住後還在微動，觀眾會以為還沒結束"],"caution":["overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"gauge-readout-moves（references/shots/data/gauge-readout-moves.md；demos/data/gauge-readout-moves/）"}],"aliases":["gauge-readout-moves"],"verified":"2027-01-01","verified_how":["code_animation"],"verify_note":"2027-01-01 實跑的是指針自檢那一款。"},
  {"id":"sc-scroll-brake-moves","name":"長清單高速捲過急煞在一條","kind":"data","media":["code-animation","live-footage","slides","web"],"use_when":["要表達一直有在更新、而今天這一條最重要（更新紀錄、發布史、長清單）","從一大堆項目裡點出其中一項"],"avoid_when":["清單不到十幾條（捲不出密度感）","同一段已經用了橫向時間軸","目標那一條沒有真實、可發表的內容"],"viewer_sees":"一長串項目先停在頂端，接著高速往上捲、糊成一條條色帶，然後越來越慢、精準停在目標那一條正好在畫面正中。目標那一條微微放大浮起、加上描邊，其他項目變暗。加強版：捲動會衝過頭 30px 再彈回，停住的同一格四個 L 形角標從畫面外飛進來扣住目標，隨後彈出一個標籤。","timing":{"seconds":[4,5],"ease":"基本款：捲動 1.67 秒走約 2400px，很快到最高速、之後長長地減速（原始曲線 0.45,0,0.06,1；GSAP expo.out 前面加一小段緩入，或 power4.out）；停後 0.13 秒開始抬升，抬升 0.47 秒。加強版：加速 1.27 秒（sine.in）、猛減速 0.3 秒（power3.out）衝過頭 30px、0.13 秒回位；角標 0.3 秒 back.out(2.4)，標籤 0.27 秒 back.out(2.6)。","beats":"急煞停住那一格對音樂重拍或旁白講出這一條名稱的第一個字；加強版角標必須和停住同一格。"},"how":{"code_animation":"1. 清單容器只補間 y；列高用三種高度交錯（例 72／94／116px），高速時色帶才有節奏。2. 目標列停在畫面直向正中：終點 y = 540 − 目標列中心。3. 直向拖影：疊兩三層上下位移的半透明副本，位移量跟速度成正比（最多約 30px），停住歸零；不要手排模糊關鍵格。4. 停後目標列 scale 1→1.03、加描邊與陰影，其他列 opacity→0.38（不要到 0）。5. 加強版四個角標從 x±620、y±320 飛入。\n tl.fromTo(list,{y:200},{duration:1.67,ease:'expo.out',y:endY},0.47)\n   .fromTo(target,{scale:1},{duration:0.47,ease:'power3.out',scale:1.03},2.27)\n   .to(others,{duration:0.4,ease:'power3.out',opacity:0.38},2.2)\n   .fromTo(corners,{opacity:0,x:i=>CX[i],y:i=>CY[i]},{duration:0.3,ease:'back.out(2.4)',opacity:1,x:0,y:0},2.14);","live_footage":"螢幕錄影：把實際捲動的錄影用 setpts 加速再減速很難精準；較可靠的是把長截圖當靜態圖，用 ffmpeg crop 的 y 運算式做減速捲動，加 tmix 做拖影，停後用 drawbox 與壓暗疊層標出目標。","slides_web":"網頁：頁面載入時自動捲到最新一則並標亮。簡報：長圖用移動路徑加減速，目標用強調動畫。"},"pairs_with":["sc-timeline-travel","sc-scan-bracket-sweep"],"pairs_hint":["高速段一段由弱到強的鋪墊聲","急煞一聲撞擊；角標扣住再加一聲短的卡聲"],"pitfalls":["等速捲動像跑馬燈","目標停偏了像事故，一定要算準停在正中","高速段的項目可以是色塊，但停下那一條必須是真內容","其他列不要暗到消失，上下文要留著","加強版角標和停住差兩格以上就變成兩個各做各的動作"],"caution":["blur","overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"scroll-brake-moves（references/shots/data/scroll-brake-moves.md；demos/data/scroll-brake-moves/）"}],"aliases":["scroll-brake-moves"],"verified":false},
  {"id":"sc-timeline-travel","name":"沿時間軸加速掠過急停今天","kind":"data","media":["code-animation","slides","web"],"use_when":["要回顧版本、里程碑或發展歷程，並把重點放在最後一站","想用速度表達進展很快"],"avoid_when":["里程碑超過五六個（每個都看不清）","每一站都同等重要、都需要細看","同一段已經用了直向清單急煞"],"viewer_sees":"畫面是一條水平的時間軸，先停在第一個刻度。鏡頭慢慢起步、中段衝得很快、最後急停；每經過一個主刻度，對應的卡片在鏡頭到達前一點點從軸線上彈起立好。急停在最後一個刻度後，畫面往它推近到 1.28 倍，然後靜止。","timing":{"seconds":[4,5.3],"ease":"橫移約 3.07 秒：前 15% 時間只走 5.5%、中段到 88% 時間走完 90%、最後 12% 急煞。卡片彈起用明顯過衝的彈性（back.out(2) 或 elastic.out(1,0.5)），在鏡頭到刻度前 0.2 秒開始。急停後推近 0.33 秒 power3.out。結尾靜止至少 1 秒，排時間時先留這 1 秒再往回推。","beats":"每張卡彈起對一個輕的拍點；急停對旁白「現在」或最後一個版本名稱。"},"how":{"code_animation":"1. 世界層是一條很寬的容器（刻度間距約 1400px），只補間它的 x。2. 用三段 to 接出變速：緩起、衝刺（ease none 或很輕的緩入緩出）、急煞（power3.out）。3. 每張卡 transformOrigin 在底邊，fromTo scaleY 0→1；開始時間由「世界層何時走到該刻度」反推再提早 0.2 秒。4. 主刻度之間放一些小點當速度參照。5. 急停後整個畫面 scale 1→1.28，原點在最後一個刻度。\n tl.to(world,{duration:0.46,ease:'power2.in',x:-0.055*L},0.4)\n   .to(world,{duration:2.24,ease:'none',x:-0.9*L},0.86)\n   .to(world,{duration:0.37,ease:'power3.out',x:-L},3.1)\n   .fromTo(card,{scaleY:0},{duration:0.5,ease:'back.out(2)',transformOrigin:'50% 100%',scaleY:1},tArrive-0.2)\n   .fromTo(stage,{scale:1},{duration:0.33,ease:'power3.out',scale:1.28},3.47);","live_footage":"把時間軸渲染成透明背景影片後用 ffmpeg overlay 疊在實拍上；或把一張很寬的時間軸圖用 crop 的 x 運算式橫移。卡片彈起需要預先做好。","slides_web":"網頁：橫向捲動的時間軸，卡片在進入視窗時彈起。簡報：寬圖用移動路徑，卡片用縮放進場。"},"pairs_with":["sc-scroll-brake-moves","sc-crash-zoom-punch"],"pairs_hint":["每張卡彈起一聲輕拍點","急停一聲撞擊"],"pitfalls":["全程等速就像便宜的簡報動畫，中段一定要夠快","卡片到了才彈，觀眾已經錯過","拿掉次刻度的小點就感覺不到速度","只急停不推近，感覺只是停了而不是到了","至少最後兩張卡要讀得到；卡片上放真實的版本重點"],"caution":["overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"timeline-travel（references/shots/data/timeline-travel.md；demos/data/timeline-travel/）"}],"aliases":["timeline-travel"],"verified":false},
  {"id":"sc-glow-flyline-moves","name":"暗場光斑與資料飛線","kind":"data","media":["code-animation","slides","web"],"use_when":["深色段落的背景太死，要有緩慢的呼吸感（A 式）","要講資料從哪張卡流到哪張卡、哪個指標影響哪個指標（B 式）","三個節點依序接力，要背景跟著一起反應（C 式）"],"avoid_when":["全片是淺底（白底上提亮看不見）","全片已經有一段暗場（暗場段最多一段）","飛線三條以上卻沒有背景呼應（會像大螢幕範本，改用 C 式）"],"viewer_sees":"A 式：深色底上三團很大的柔光各自慢慢漂，從中央毛玻璃卡背後游過，卡的邊緣跟著靠近的光變亮，最後漂移慢慢收住停下。B 式：一條發光弧線從一張卡的中心長到另一張卡，前端有亮點帶著漸淡的尾巴，到站時目標卡的邊框亮一下、擴出一圈環。C 式：三個節點依序被飛線點亮，每次到站，節點背後的光斑同一格漲亮並放大一點再退回。","timing":{"seconds":[4.5,5.7],"ease":"光斑漂移用正弦，結尾用緩出把振幅收到 0 再停；飛線生長用 power3.out（0.73 秒）；落點脈衝擴散 power3.out 0.2 秒、消散線性 0.4 秒。","beats":"A 式 5.7 秒：3.8–4.8 秒收斂，最後 0.8 秒完全靜止。B 式 4.7 秒：動作在 2.9 秒前結束。C 式 5.5 秒：動作 3.3 秒前結束、光斑 3.7–4.7 秒收斂。每次到站對旁白講到該節點名稱。"},"how":{"code_animation":"A 式：三個 760–1200px 的徑向漸層圓（預先畫好、用 screen 混合，不即時模糊），各自用不同週期（3.2–5 秒）的 x／y 正弦位移，振幅 280–300px；卡緣光用一張預先做好的外光暈圖層，opacity 跟著最近光斑的距離（240–760px 對應 1–0）由 onUpdate 算。B 式：SVG 路徑用 stroke-dashoffset 的替代做法（分段或遮罩位移）生長，亮點沿路徑走；到站後亮點元素移除。C 式：到站時間寫成一個常數，節點點亮（0.27 秒）與光斑 scale 1→1.12、opacity 提高（0.17 秒升、0.5 秒退）都取同一個常數。","live_footage":null,"slides_web":"簡報：B 式可用「擦去」動畫讓弧線出現，接目標卡的強調動畫；A 式用靜態漸層底代替。網頁同程式動畫。"},"pairs_with":["sc-chart-live-moves"],"pairs_hint":["輕的打點音效（每次到站一聲；A 式不配聲）","進出暗場用遮住剪點的轉場"],"pitfalls":["光斑等速漂到最後直接停，會看到一次急煞；一定要先收斂","三團光斑週期相同會讀成整片在晃","C 式光斑漲亮和節點點亮錯開 0.07 秒以上就讀不出互相呼應","淺底版的白線要加深色襯底，否則消失；淺底不能用提亮，改用壓暗","毛玻璃的背景模糊不在我們可補間的屬性內，只當靜態樣式用，淡入放在玻璃層自己身上","不用的發光層要移除，不是把 opacity 設成 0 留著"],"caution":["blur","clip-path","svg-stroke"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"glow-flyline-moves（references/shots/effects/glow-flyline-moves.md；demos/effects/glow-flyline-moves/，三式：GlowOrbAmbient／FlylineArc／OrbFlylineRelay）"}],"aliases":["glow-flyline-moves"],"verified":false},
  {"id":"sc-value-stagger-gradient","name":"長條依序長出成坡","kind":"data","media":["code-animation","slides","web"],"use_when":["一排同類的東西要入場（長條、頻譜、等化器、評分條），想比單純依序出現更有層次","要表現『由一個中心向兩邊擴散』的強調","資料本身就有由大到小的排序"],"avoid_when":["長條的高度代表真實數據時，不可以為了好看改成坡度（高度照資料，只留時間錯開與脈衝）","淺色背景（亮度脈衝與光暈無效，要改用別的方式）","少於八根（看不出坡度，只覺得每根都不一樣）"],"viewer_sees":"十六根長條從左到右連綿地長出來，左邊的又高又走得遠、右邊的矮而只動一點，顏色也從頭到尾漸變，整排形成一道斜坡。停一下之後，中間的長條先鼓起變亮，波往兩端傳出去，越靠邊鼓得越小。結尾靜止約 0.7 秒讓人看清最後的樣子。","timing":{"seconds":[4.5,5.0],"ease":"入場每根 power3.out；脈衝用正弦形的去回（sine.inOut 加 yoyo），過了不留狀態","beats":"第一拍：0.3 秒起，每根晚 0.1 秒，單根行程 1.1 秒，所以大半時間有十來根同時在動。第二拍：2.8 秒起從中心出發，到最邊緣晚 0.65 秒，單根 0.9 秒。兩拍之間可對旁白的轉折或音樂換段"},"how":{"code_animation":"重點是同一個序號同時決定『什麼時候動』和『動多少』。入場：每根從底部長高（scaleY 0→1，原點在底；怕圓角被壓扁就把圓角做在不縮放的蓋子上），起始位移從第一根 46px 遞減到最後一根 14px，延遲每根 0.1 秒。脈衝：以到中心的距離決定延遲（最遠 0.65 秒）與幅度（中心放大 42%、邊緣 6%），同時整體提亮。\n```js\nconst N=bars.length, C=(N-1)/2;\nbars.forEach((b,i)=>{const k=i/(N-1), dc=Math.abs(i-C)/C;\n  tl.fromTo(b,{opacity:0,scaleY:0,y:46-32*k},{duration:1.1,ease:'power3.out',transformOrigin:'50% 100%',opacity:1,scaleY:1,y:0},.3+i*.1);\n  tl.to(b,{duration:.45,ease:'sine.inOut',repeat:1,yoyo:true,scaleY:1+(.42-.36*dc)},2.8+dc*.65);});\n```\nGSAP 內建也做得到：stagger:{each:.1,from:'center'} 管時間，屬性值用函式 (i)=>… 管幅度。","live_footage":"算成透明底的圖表疊層放在講者旁；不直接對實拍做。","slides_web":"網頁：每根設 CSS 變數 --i，animation-delay 與位移量都用 calc 由 --i 算出。簡報：圖表的『依數列』擦去動畫可做第一拍，第二拍做不到。"},"pairs_with":["sc-radial-wave"],"pairs_hint":["脈衝時一聲短促的上揚音"],"pitfalls":["第一拍最後一根結束的時間和第二拍中心起跳的時間很近，加長條數或加大間隔時要把第二拍往後推，不然兩拍糊成一件事","把位移與幅度改成每根一樣，就退化成普通的依序入場","每根間隔拉太大會變成逐根點名，失去整體感","兩端也給大幅度會像整排一起鼓，看不出是從中心出發","來源示範畫面上的字是程式語法說明，正式成片不要放，換成腳本裡真的有的標題或乾脆不放","顏色的漸變範圍由個人風格決定，這條只管『由序號鋪成梯度』的做法","只有一根時到中心的距離會除以零"],"caution":["loop"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"value-stagger-gradient（references/shots/ui-entrance/value-stagger-gradient.md；demos/ui-entrance/value-stagger-gradient/）"}],"aliases":["value-stagger-gradient"],"verified":"2026-12-30","verified_how":["code_animation"]},
  {"id":"cm-cards-accumulate-counter","name":"卡片一張張疊、數字跟著跳","kind":"data","media":["code-animation","live-footage","slides"],"use_when":["要說明「小東西累積起來很多」：次數乘單位量","總數是由每一筆加出來的，想讓觀眾看見加的過程"],"avoid_when":["總數不是累加來的（例如比例、平均）","超過八筆，版面會擠"],"viewer_sees":"畫面先有虛線空位預告會放幾張。小卡每 0.4 秒落進一格，旁邊的筆數和總量像里程表往上滾一格。最後一張到位後，總量下面畫一條線，底下擦出一句結論，然後靜止。","timing":{"seconds":[6,8],"ease":"卡片 back.out(1.5)、0.6 秒（有重量的落定）；數字滾動 power3.inOut、0.38 秒；結論 power3.out","beats":"卡片落下的節拍對旁白的列舉；旁白沒有逐項唸時維持固定 0.4 秒間隔"},"how":{"code_animation":"虛線空位一開始就在。卡片 i：tl.fromTo(card,{opacity:0,rotation:-2.5,scale:0.9,x:-28,y:34},{duration:0.6,ease:'back.out(1.5)',opacity:1,rotation:0,scale:1,x:0,y:0},0.05+i*0.4)。數字做成每位數一條 0–9 的直條，外層 overflow:hidden，落卡後 0.2 秒 tl.to(strip,{duration:0.38,ease:'power3.inOut',yPercent:目標})，只往前滾。最後 tl.fromTo(底線,{scaleX:0},{duration:0.45,scaleX:1})，結論用外層遮罩＋內層位移擦出 0.6 秒。","live_footage":"在 HyperFrames 把這層算成透明底片段（或整格插入片段），用 ffmpeg overlay 疊到實拍上，enable='between(t,起,迄)' 控制出現時段；整格版本用ffmpeg 的 xfade 濾鏡當 B-roll 接進去，講者聲音不斷。","slides_web":"簡報：逐按出現卡片，數字用 CSS counter 或直接換字；網頁可用捲動觸發的 count-up（見 web-count-up-on-visible）。"},"pairs_with":["web-text-count-up","cm-calculation-to-return"],"pitfalls":["數值只能由提供的單位量算出，不編數字","里程表每位數要用等寬數字，不然滾動時會左右抖"],"caution":["clip-path","overshoot"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-cards-card-counter（Accumulating Cards and Counter）"}],"verified":false},
  {"id":"cm-calculation-to-return","name":"先算給你看，再比給你看","kind":"data","media":["code-animation","live-footage","slides"],"use_when":["要說服「花這些，回來那麼多」：先乘出金額再和投入比","計算過程本身就是說服力的來源"],"avoid_when":["只有兩個現成數字要比（直接用長條對比即可）","數字來源不明"],"viewer_sees":"先出現單價，下面補上數量，畫出等號線後答案從零數到結果。整個算式往旁邊讓位，旁邊展開第二張卡：投入一條短槓、回報一條長槓依序長出來，倍數同時從零數上去，最後出現一句結論。","timing":{"seconds":[9,12],"ease":"各項進場 power3.out 0.65 秒；算式讓位 power3.inOut 0.7 秒；數字 power2.out、1.4 秒（先快後慢，落定清楚）","beats":"單價、數量、答案三個節拍分別對旁白說出那個數字的時間（範例是 0.7／1.8／2.7 秒）"},"how":{"code_animation":"算式區擦出 0.38 秒；三行各 tl.fromTo(el,{opacity:0,y:10},{duration:0.65,ease:'power3.out',opacity:1,y:0},t)。數字用代理物件：tl.to(o,{duration:1.4,ease:'power2.out',onUpdate:寫回 textContent,v:結果},3.0)。4.1 秒把算式 x/y 移到側邊；4.8 秒第二張卡擦出 0.5 秒；投入槓 scaleX 0→1（0.9 秒，5.4 秒起）、回報槓（1.4 秒，6.1 秒起）與倍數計數同步；7.9 秒結論。","live_footage":"在 HyperFrames 把這層算成透明底片段（或整格插入片段），用 ffmpeg overlay 疊到實拍上，enable='between(t,起,迄)' 控制出現時段；整格版本用ffmpeg 的 xfade 濾鏡當 B-roll 接進去，講者聲音不斷。","slides_web":"簡報分兩頁或兩段動畫：算式頁、對比頁；槓用 transform:scaleX＋transform-origin:left。"},"pairs_with":["cm-cards-accumulate-counter","cm-line-trend-draw"],"pitfalls":["第二張卡一定要在答案落定之後才出現，因果順序不能反","數字格式（千分位、幣別）全程一致"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-comparison-calculation-roi（Calculation to Return）"}],"verified":false},
  {"id":"cm-feature-matrix-rows","name":"兩欄對照表一列列填進來","kind":"data","media":["code-animation","live-footage","slides","web"],"use_when":["比較兩個方案在同幾個面向上的差異","講者是照面向一項一項講的"],"avoid_when":["比較超過兩個方案或超過五個面向","每格需要長句說明"],"viewer_sees":"兩個方案的欄名先固定在上方。每講到一個面向，左邊先伸出面向名稱，接著左格、右格由左往右依序擦出內容。前面的列不再動，表頭一直看得到，最後整張表靜止。","timing":{"seconds":[8,11],"ease":"面向名 power3.out 0.24 秒；格子 power2.out 0.4 秒；兩格相隔 0.35 秒，讓眼睛由左讀到右","beats":"每列的開始對旁白提到那個面向的時間"},"how":{"code_animation":"表頭 0.16 秒擦出 0.4 秒。每列 t：tl.fromTo(dim,{scaleX:0},{duration:0.24,ease:'power3.out',transformOrigin:'left',scaleX:1},t)；兩格用遮罩擦出，各 0.4 秒，位置 t+0.35、t+0.70。列高固定、文字長短不同也要對齊在同一條基線。","live_footage":"在 HyperFrames 把這層算成透明底片段（或整格插入片段），用 ffmpeg overlay 疊到實拍上，enable='between(t,起,迄)' 控制出現時段；整格版本用ffmpeg 的 xfade 濾鏡當 B-roll 接進去，講者聲音不斷。","slides_web":"網頁：表格列進入視窗時依序加 class；簡報逐按一列。"},"pairs_with":["cm-paired-before-after-swap"],"pitfalls":["字不可小於設計稿 24 px（1920 寬）；放不下就減少列數，不縮字","不要整張表一次淡入，那就只是貼一張表"],"caution":["clip-path"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-comparison-feature-matrix（Feature Matrix Reveal）"}],"verified":false},
  {"id":"cm-line-trend-draw","name":"折線畫出來再補趨勢線","kind":"data","media":["code-animation","live-footage","slides","web"],"use_when":["要讓觀眾看見數據隨時間的變化，再指出它的走向","實際數據與推估趨勢要分得清楚"],"avoid_when":["數據點少於四個","沒有真實數據來源"],"viewer_sees":"標題擦出，座標區微微放大到位。實線從左往右等速畫過去，畫到哪個點、那個點就冒出來。實線畫到一半時，一條虛線趨勢線開始跟著畫。兩條都畫完後，下方浮出一行結論。","timing":{"seconds":[8,11],"ease":"線條用 ease none 等速畫（4.4 秒與 3.6 秒），資料才不會被緩動扭曲；點 power2.out 0.22 秒","beats":"實線開始對旁白說「一開始…」，虛線開始對「照這個趨勢…」，結論對總結句"},"how":{"code_animation":"SVG 照實際像素排版，字不縮放。用 clipPath 內的 rect 寬度 0→全寬做揭示：tl.fromTo(rect,{attr:{width:0}},{attr:{width:W},duration:4.4,ease:'none'},1.1)；第 i 個點在 1.1+i/(n-1)*4.4 秒 scale 0.8→1 淡入；趨勢線同法 3.6 秒、2.5 秒起；結論 6.4 秒 y:15→0。","live_footage":"在 HyperFrames 把這層算成透明底片段（或整格插入片段），用 ffmpeg overlay 疊到實拍上，enable='between(t,起,迄)' 控制出現時段；整格版本用ffmpeg 的 xfade 濾鏡當 B-roll 接進去，講者聲音不斷。","slides_web":"網頁：stroke-dasharray:1＋pathLength=1，進入視窗後 animation draw 1.1s（見 web-auto-tabs-progress-fill 的圖表做法）。"},"pairs_with":["cm-split-chart-presenter-swap","cm-calculation-to-return"],"pitfalls":["實線與趨勢線要用不同線型（實／虛），不能只靠顏色分","講者小圓窗放右上角時，圖要讓出位置，不能蓋到資料"],"caution":["layout-size","clip-path"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-comparison-line-trend（Line and Trend Draw）"}],"verified":"2027-01-01","verified_how":["code_animation"]},
  {"id":"cm-split-chart-presenter-swap","name":"講者和圖表左右對調","kind":"data","media":["code-animation","live-footage"],"use_when":["講者一邊說一邊比較圖上的兩條線","同一張圖要分兩段講，中間需要一個重新對焦的動作"],"avoid_when":["直式畫面空間不夠左右對調（改成原地推近，見做法）","圖上只有一條線"],"viewer_sees":"畫面一半是講者、一半是圖表，第一條線先畫出來。兩秒後兩半快速互換位置，像一個剪接點，接著第二條線才畫。講到後段再換回來。直式時不換位置，改成圖表與講者各自推近再拉回。","timing":{"seconds":[6,8],"ease":"對調 power3.inOut 0.62 秒（短到像剪接，不像面板飄移）；線條 ease none 約 1.1–1.2 秒","beats":"第一次對調對旁白轉到第二條線的那句話；線一定在畫面落定後才開始畫"},"how":{"code_animation":"兩半各佔滿半邊、不加外框。第一條線在 0.32 秒開始描：tl.fromTo(firstLine,{strokeDashoffset:100},{strokeDashoffset:0,ease:'none',duration:1.2},0.32)；1.95 秒 tl.to(person,{duration:0.62,ease:'power3.inOut',x:+半寬}) 與 tl.to(chart,{x:-半寬,...}) 同時；2.7 秒畫第二條線；4.5 秒換回。直式：圖 scale 1.2、講者 scale 1.12，同樣 0.62 秒。影片本身不動，動的是外面包的那層。","live_footage":"講者片段用 ffmpeg crop 成半邊，圖表算成另一半的片段，用 overlay 的 x 表達式在 0.62 秒內互換（或直接在 HyperFrames 裡把實拍當 video clip 合成）。直式不自動裁切，照原比例處理。","slides_web":null},"pairs_with":["cm-line-trend-draw","cm-split-phone-callouts"],"pitfalls":["講者的臉要落在自己那一半的中央，換邊後也是","圖表的軸標籤要在字幕帶上方結束"],"caution":["svg-stroke"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-split-chart-swap（Chart Presenter Swap）"}],"verified":false},
  {"id":"cm-metric-ring-to-detail","name":"大數字圓環讓位給介面細節","kind":"data","media":["code-animation","live-footage"],"use_when":["先丟出一個百分比，再帶觀眾看它在介面上哪裡看得到","數字和畫面證據要連起來"],"avoid_when":["沒有對應的介面或截圖可看","數字本身就是全部重點（用大字卡即可）"],"viewer_sees":"介面畫面一邊緩慢移動推近，上面浮著一個大圓環和百分比，圓環畫滿的同時數字數上去，而且在鏡頭停下之前就數完。圓環乾淨地淡掉，鏡頭停在目標區域，幾個細節框依閱讀順序一個個框出來。","timing":{"seconds":[9,11],"ease":"鏡頭 sine.inOut 3.25 秒；圓環與數字 power2.out 1.6 秒；細節框 power3.out 0.45 秒、相隔 0.6 秒","beats":"數字數完對旁白唸出那個數字；細節框對「你看這裡…」"},"how":{"code_animation":"介面圖放在一層 plane 上：tl.fromTo(plane,{scale:s0,x:x0,y:y0},{duration:3.25,ease:'sine.inOut',scale:s1,x:x1,y:y1},0.9)。圓環 stroke-dashoffset 由周長到目標（1.6 秒，1.35 秒起），同時用代理物件數百分比。4.3 秒 overlay 淡出 0.32 秒。細節框 4.9+i*0.6 秒 scale 1.035→1 淡入。","live_footage":"螢幕錄影或截圖用 ffmpeg zoompan 做推近，圓環與細節框算成透明層 overlay。","slides_web":null},"pairs_with":["cm-region-callout","web-text-count-up"],"pitfalls":["數字要比鏡頭早結束，兩個同時停會搶注意力","細節框不要閃爍或脈動，出現後就靜止"],"caution":["svg-stroke"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-spotlight-metric-to-detail（Metric to Interface Detail）"}],"verified":false},
  {"id":"pattern-progress-bar","name":"進度條往前長","kind":"data","media":["code-animation","slides","web"],"use_when":["顯示完成度、步驟進度、影片章節進度"],"avoid_when":["進度無法預估的等待（改用來回條或轉圈）"],"viewer_sees":"一條橫條由左往右變長，到了重要關卡可以換色或掃過一道光。","timing":{"seconds":[0.3,2.0],"ease":"有起訖的一段用兩端緩；跟著時間走的整條用線性","beats":"到達的數值對在旁白說的數字"},"how":{"code_animation":"補間 scaleX（transformOrigin 'left'），不補間 width；旁邊的數字用同一個代理物件在 onUpdate 更新，兩者不會脫節。","live_footage":"ffmpeg drawbox 的寬度用時間運算式，或疊算好的透明進度條。","slides_web":"CSS：transform: scaleX(var(--p)); transition 0.3s ease-in-out。"},"pairs_with":["pattern-indeterminate-bar"],"pitfalls":["數字和條長各用各的時鐘","用 width 補間"],"caution":["layout-size"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"our_rule":"code-animation-video/references/motion-design.md:38（代理物件）；hyperframes/references/gsap.md:73","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/state-feedback.md〈Progress Bar〉"}],"verified":false},
  {"id":"pattern-dashboard-load","name":"儀表板由主數字帶頭載入","kind":"data","media":["code-animation","slides","web"],"use_when":["資料面板、成果總覽、多張圖表一起出現"],"avoid_when":["只有一張圖（直接畫圖）"],"viewer_sees":"先看到灰色版位，最重要的大數字先出現，其他卡片跟著一張張到位，圖表的線接著畫出來，最後主數字輕輕脈動一下。","timing":{"seconds":[0.65,1.5],"ease":"減速","beats":"主數字對在旁白說出那個數字"},"how":{"code_animation":"時間表（秒）：0 版位出現 → 0.1 主數字進場 0.25 → 0.2 其餘卡片每張 0.2、間隔 0.06 → 0.35 圖表開始畫 0.3 → 0.5 全部到位 → 0.65 主數字脈動一次。影片把整組放慢到 1.2–1.5 倍，數字用代理物件跳動，數字必須是腳本裡的數字。","live_footage":null,"slides_web":"CSS／JS：各區塊依上面的延遲加 class。"},"pairs_with":["pr-hero-leads-same-origin","pattern-skeleton-shimmer","pr-stagger-budget"],"pitfalls":["所有卡同時出現","主數字不是最先到"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/multi-element.md〈Dashboard Widgets〉、director/choreography.md〈Dashboard Load〉"}],"verified":false}
 ]
}
AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_DATA_JSON_019727134B

# motion-craft/assets/catalog/diagram.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/diagram.json")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/diagram.json" <<'AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_DIAGRAM_JSON_F7D0921C91'
{
 "kind": "diagram",
 "count": 40,
 "entries": [
  {"id":"sc-bezier-source-converge-merge","name":"多條線匯進同一個點","kind":"diagram","media":["code-animation","slides","web"],"use_when":["旁白在講「把好幾個來源整合成一個」「統一入口」「資料匯流」","要讓觀眾看到因果：先連上、再被吸收、最後只剩一個"],"avoid_when":["來源超過六個（中間幾條曲線會幾乎重疊）","重點是各來源的差異而不是合併","同一支片已經用過連線匯聚（一種手法只當一次主角）"],"viewer_sees":"左邊四個圓形節點各拉出一條細曲線，依序由左畫到右，連到右邊同一點。接著四個節點沿著自己的曲線滑過去，越接近越小，最後四分之一路程突然縮到消失；沿途一直有小光點在線上流動。全部吸收後，線從左端收回，只留下右邊的標誌輕輕脹一下。","timing":{"seconds":[5.0,6.0],"ease":"畫線用 power2.out（接通感）；節點滑行用 power3.inOut（起步與到位都有緩衝，改成線性會像輸送帶）；標誌接收用 back.out 放大 12% 再回落","beats":"畫線 0.2–1.9 秒（每條晚 0.25 秒起、各畫 0.95 秒）；匯聚 1.9–4.15 秒；標誌脈衝 3.9–4.8 秒；收線 4.4–5.0 秒；結語 4.7 秒後出。結語的出現點對旁白落字，不對動畫節點"},"how":{"code_animation":"SVG 畫四條 path（一段直線接三次貝茲彎向匯聚點），設 pathLength=1、stroke-dasharray=1，用 CSS 變數驅動 stroke-dashoffset 1→0 畫出，收線時推到 -1（從起點方向退走）。節點位置用代理數值 conv 0→1，在 onUpdate 以 path.getPointAtLength 取座標寫進 x/y；大小分兩段：conv<0.75 時 scale 1→0.34，之後 0.34→0。光點同樣走 getPointAtLength，跑整數圈（2 圈），各路相位差 0.13，中段最亮兩端淡。getTotalLength 要在字型與版面就緒後才量（放在 document.fonts.ready 的回呼裡建時間軸，建完才登記）。","live_footage":null,"slides_web":"網頁用同樣的 SVG 與 CSS 變數；簡報可用三頁近似：只有節點、連線出現、只剩標誌，頁間用淡化。"},"pairs_with":["sc-integration-hub-map","sc-draw-svg-trace"],"pairs_hint":["輕的連線音與一聲吸入 whoosh"],"pitfalls":["光點圈數必須是整數，否則結束時停在半路","收線要等節點全部消失後才開始，否則線先沒了節點懸空","節點是縮到零消失，不是淡出；把加速轉折點挪太後面會看到節點突然不見","匯聚點的標誌要墊一個不透明底，否則曲線端點會從標誌的鏤空處露出來","節點保持中性色，強調色只留給光點"],"caution":["svg-stroke"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"bezier-source-converge-merge（references/shots/ui-entrance/bezier-source-converge-merge.md；demos/ui-entrance/bezier-source-converge-merge/）"}],"aliases":["bezier-source-converge-merge"],"verified":false},
  {"id":"sc-draw-svg-trace","name":"一條線把重點框畫出來","kind":"diagram","media":["code-animation","live-footage","slides","web"],"use_when":["旁白說「接下來看這個」，要點名單一張卡、一張圖表或一個標題","要給腳本裡的一個重點詞畫底線強調"],"avoid_when":["同一畫面要點名兩個以上的東西（排隊各畫一圈會像載入動畫）","同一支片已經用過整頁線框描繪的進場（同類手法只選一個）","框的形狀無法和元素真實輪廓對齊"],"viewer_sees":"四個角先冒出裁切標記預告位置，接著一條帶著較粗筆頭的線沿著卡片外框跑一圈。線頭接上的瞬間外框加深加粗閃一下，然後框線淡掉、換成卡片自己的細邊，內容由上往下依序浮現。之後重點詞下方被一筆略帶弧度的底線畫過並留在畫面上。","timing":{"seconds":[3.0,4.5],"ease":"畫一圈 1.33 秒用 power3.inOut（起筆收筆都有呼吸）；少於 0.9 秒看不出在畫，超過 2 秒像載入中。底線版 0.6 秒 power3.out 單向長出","beats":"0–0.4 秒角標預告；0.33–1.67 秒畫框；1.67 秒閉合閃一下（加粗約 0.07 秒、0.2 秒回落）；1.87–2.2 秒交棒給內容；底線對在旁白講到那個詞的當下；最後靜止至少 1 秒"},"how":{"code_animation":"SVG rect 的圓角要和卡片一樣，設 pathLength=1、stroke-dasharray=1，用 CSS 變數把 stroke-dashoffset 從 1 補間到 0（不需要量周長）。筆頭是同一路徑上再疊一小段較粗的短線（長度約 0.04），偏移量跟著同一個變數。閉合時把線寬變數 6→11 再回落；在淺色底用加深加粗，不用發光。內容在閉合之後才 fromTo 淡入上浮（每列差 0.1 秒）。\n```js\ntl.fromTo('.trace',{'--off':1},{duration:1.33,ease:'power3.inOut','--off':0},0.33);\ntl.fromTo('.trace',{'--w':6},{duration:0.07,repeat:1,yoyo:true,'--w':11},1.67);\ntl.to('.trace',{duration:0.33,opacity:0},1.87);\ntl.fromTo('.card-row',{opacity:0,y:12},{duration:0.4,ease:'power2.out',stagger:0.1,opacity:1,y:0},1.7);\ntl.fromTo('.underline',{'--off':1},{duration:0.6,ease:'power3.out','--off':0},2.47);\n``` 筆頭在起筆前要隱藏（建構時透明，起筆那一刻才設成 1），否則開始前路徑起點會露出一小段。","live_footage":"框線與底線算成透明底疊層，用 ffmpeg overlay 疊在螢幕錄影或實拍的對應位置（位置要量準）；純濾鏡的 drawbox 無法逐步畫出。","slides_web":"網頁：同樣的 SVG 加 CSS 變數（網頁可用 transition 或 scroll 驅動）；簡報：用「擦去」進場動畫沿順時針方向近似，底線用由左而右擦去。"},"pairs_with":["sc-scanline-annotate-focus","sc-element-body-moves"],"pairs_hint":["筆畫的沙沙聲或一聲輕的 tick 在閉合時"],"pitfalls":["沒有筆頭就只是邊框變長，看不出有人在畫；筆頭要比主線粗","內容不能在線閉合前出現，否則「畫出來」的因果就斷了","框線圓角和元素圓角不一致，交棒瞬間會穿幫","一個畫面兩條以上的底線會被當成裝飾線","底線只畫在腳本或旁白真的有的詞上"],"caution":["svg-stroke","loop"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"draw-svg-trace（references/shots/ui-entrance/draw-svg-trace.md；demos/ui-entrance/draw-svg-trace/）"}],"aliases":["draw-svg-trace"],"verified":"2026-12-30","verified_how":["code_animation"],"verify_note":"用 CSS 變數補間描線在取格算圖下正常。原步驟的筆頭在起筆前會露出一小段，補上隱藏後正常。"},
  {"id":"sc-integration-hub-map","name":"翻面後工具同時接上","kind":"diagram","media":["code-animation","web"],"use_when":["旁白在講「一個產品連接所有工具」的整合或生態能力","要表現改版、換代：舊的一頁翻成新的一頁","功能段落的高點，需要一個有爆點又有餘韻的鏡頭"],"avoid_when":["要強調的是逐一洽談、逐步接入的過程（這個手法的重點是「同時」）","同一支片已經有以飛線光效為主角的鏡頭","沒有可用的工具圖示授權（不用 emoji 代替）"],"viewer_sees":"一張舊文件頁停一下後快速翻面 180 度，翻到側面時邊緣亮閃一下，落下時已經是新的中樞頁。接著五個工具圖示同一瞬間彈出，緊接著五條光管同一瞬間長出、同時連到中樞；之後光管裡的亮點持續從圖示流向中樞，中樞頁輕輕呼吸。","timing":{"seconds":[4.5,5.0],"ease":"翻面 1.17 秒用 power3.out：前四成時間轉完八成角度、後段長長地減速落定，中途不停頓（等速太硬、在 90 度停一下也不行）","beats":"0–0.5 秒前搖；0.5–1.7 秒翻面；側面閃光只有 2 格、4 格內歸零；落定後 0.1 秒圖示齊現；再過 0.33 秒光管齊發、0.3 秒長滿；之後流動至少 1.5 秒。兩拍（圖示、光管）可各對一個重拍，間隔不要短於 0.2 秒"},"how":{"code_animation":"雙面卡：正面舊頁、背面新頁（背面預轉 180 度），兩面 backface-visibility:hidden，外層 rotationY 0→180。閃光是一個疊層在翻到約 90 度時 opacity 0→1→0（總長約 0.13 秒）。圖示全部同一個時間點 fromTo scale 0.6→1；光管是 SVG 線，各自 pathLength=1，用 CSS 變數同時畫出（長短不同但同時到達）。流動的亮點用虛線偏移的 CSS 變數做等速補間（約 138px/秒、亮點間距 74px），每條給不同相位，重複次數依鏡頭長度算成有限次。\n```js\ntl.to('.flip',{duration:1.17,ease:'power3.out',rotationY:180},0.5);\ntl.fromTo('.edge-flash',{opacity:0},{duration:0.05,repeat:1,yoyo:true,opacity:1},0.72);\ntl.fromTo('.app',{opacity:0,scale:0.6},{duration:0.3,ease:'back.out(1.8)',opacity:1,scale:1},1.77);\ntl.fromTo('.pipe',{'--off':1},{duration:0.3,ease:'power2.out','--off':0},2.1);\ntl.fromTo('.pipe',{'--flow':0},{duration:0.54,ease:'none',repeat:4,'--flow':-74},2.4);\n```","live_footage":null,"slides_web":"網頁可用同樣的雙面卡與 SVG；簡報可用翻轉轉場加兩次點擊（圖示全部、連線全部）近似，流動效果略去。"},"pairs_with":["sc-bezier-source-converge-merge","sc-glow-flyline-moves"],"pairs_hint":["翻面一聲 whoosh、圖示一聲、連線一聲（兩拍分開）"],"pitfalls":["圖示或光管逐個錯開出現會被讀成一個一個談下來，失去「一次到位」的意思","連上之後線是靜止的就沒有輸送感；各條相位相同則像在閃爍","翻面太慢（超過 2 秒）拖節奏，太快（不到 0.8 秒）看不出有兩面","水平或垂直的 SVG 線套漸層或濾鏡時，外框尺寸為零會整條消失，漸層要改用使用者座標單位並逐條定義","側面閃光拉長成一片光暈會搶戲"],"caution":["3d","overshoot","loop"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"integration-hub-map（references/shots/ui-entrance/integration-hub-map.md；demos/ui-entrance/integration-hub-map/）"}],"aliases":["integration-hub-map"],"verified":false},
  {"id":"cm-cycle-build-close","name":"循環圖最後一筆接回起點","kind":"diagram","media":["code-animation","live-footage","slides"],"use_when":["說明一個會回到起點的流程（觀察、計畫、練習、反思）","重點是「它是循環，不是直線」"],"avoid_when":["流程有分支或沒有回到起點","節點超過五個"],"viewer_sees":"第一個節點先出現。接著每隔一秒：一段弧線從上一個節點畫到下一個位置，節點才冒出來。繞完一圈後，最後一段弧線用稍粗的線接回第一個節點，中央出現一個確認記號，停至少兩秒。","timing":{"seconds":[7,9],"ease":"弧線 power2.out 0.48 秒；節點 power3.out 0.3 秒（scale 0.9→1）","beats":"每個節點出現對旁白唸到那個步驟；收尾那一筆對「然後又回到…」"},"how":{"code_animation":"節點沿橢圓排，弧線起訖點落在節點外緣。第一點 0.16 秒；之後弧線 i 在 0.47+(i-1)*1.02 秒 tl.fromTo(arc,{strokeDashoffset:1},{duration:0.48,ease:'power2.out',strokeDashoffset:0})，節點 i 在 0.9+(i-1)*1.02 秒進場。最後一段弧線加粗；中央記號在收尾後 0.15 秒 scale 0.85→1。","live_footage":"在 HyperFrames 把這層算成透明底片段（或整格插入片段），用 ffmpeg overlay 疊到實拍上，enable='between(t,起,迄)' 控制出現時段；整格版本用ffmpeg 的 xfade 濾鏡當 B-roll 接進去，講者聲音不斷。","slides_web":"簡報：SVG 弧線逐按畫出（stroke-dashoffset transition）。"},"pairs_with":["cm-timeline-nodes","cm-decompose-scan"],"pitfalls":["一定是「線先到、點才出現」，順序反了就看不出流向","節點標籤一到四個詞，最多兩行"],"caution":["svg-stroke"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-diagram-cycle-build（Cycle Build and Close）"}],"verified":false},
  {"id":"cm-decompose-scan","name":"大問題拆成幾塊逐一掃過","kind":"diagram","media":["code-animation","live-footage","slides"],"use_when":["把一個大問題拆成幾個面向，再問「先看哪一個」","講者接下來要逐項檢視"],"avoid_when":["拆出來的項目彼此有先後因果（改用時間軸或循環）"],"viewer_sees":"一句大問題先落下。底下很快排出編了號的幾個部分。一個方框從第一個開始，每半秒跳到下一個，像在掃描。掃完最後一個後，旁邊浮出一個提問泡泡，方框停在最後選中的那一塊。","timing":{"seconds":[7,8],"ease":"方框移動 power2.inOut 0.22 秒；各部分進場 power3.out 0.28 秒、相隔 0.09 秒","beats":"方框停在每一塊的時間對旁白提到它的時間；沒有逐項唸時維持 0.46 秒一格"},"how":{"code_animation":"問題 0.16 秒 scale 0.92→1（0.3 秒，expo.out）。部分 i 在 0.55+i*0.09 秒 tl.fromTo(part,{opacity:0,scale:0.94,y:25},{duration:0.28,opacity:1,scale:1,y:0})。掃描框 1.05 秒出現，之後每 0.46 秒 tl.to(ring,{duration:0.22,ease:'power2.inOut',x:i*間距})（直式改 y）。最後 1.55+n*0.46 秒帶出提問泡泡。","live_footage":"在 HyperFrames 把這層算成透明底片段（或整格插入片段），用 ffmpeg overlay 疊到實拍上，enable='between(t,起,迄)' 控制出現時段；整格版本用ffmpeg 的 xfade 濾鏡當 B-roll 接進去，講者聲音不斷。","slides_web":"簡報：外框用同一個元素逐按移動（transform transition 0.22s）。"},"pairs_with":["cm-question-bubble-pause","cm-cycle-build-close"],"pitfalls":["只移動一個框，不要每一塊各自閃一下","橫式由左到右、直式由上到下，掃描方向跟閱讀方向一致"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-diagram-decompose-scan（Decompose and Scan）"}],"verified":false},
  {"id":"cm-timeline-nodes","name":"時間軸上里程碑逐一點亮","kind":"diagram","media":["code-animation","live-footage","slides","web"],"use_when":["交代事情的先後：第幾週做了什麼","三到五個里程碑"],"avoid_when":["事件之間沒有時間順序","每個里程碑需要一大段說明"],"viewer_sees":"一條橫線先畫過整個畫面。接著每 0.7 秒一個里程碑：線上的點放大出現，上方大日期升上來，下方小說明跟著出現。一個完全落定才輪到下一個。直式畫面改成線在左邊、文字在右邊。全部出現後靜止。","timing":{"seconds":[6,8],"ease":"點 power3.out 0.22 秒（scale 0.2→1）；日期 0.3 秒、說明 0.25 秒；線 0.75 秒畫完","beats":"每個里程碑的點對旁白說出那個時間詞"},"how":{"code_animation":"軸線 0.18 秒起 scaleX 0→1（0.75 秒）。里程碑 i（t=0.55+i*0.7）：點 t、日期 t+0.1（y:25→0）、說明 t+0.28（y:15→0），全用 fromTo。橫式欄寬平均分配，日期在線上、說明在線下。","live_footage":"在 HyperFrames 把這層算成透明底片段（或整格插入片段），用 ffmpeg overlay 疊到實拍上，enable='between(t,起,迄)' 控制出現時段；整格版本用ffmpeg 的 xfade 濾鏡當 B-roll 接進去，講者聲音不斷。","slides_web":"網頁：捲動到該段時依序加 class，三層用 transition-delay 0／0.1／0.28 秒。"},"pairs_with":["cm-cycle-build-close"],"pitfalls":["日期字要明顯大於說明字（至少兩倍）","講者小窗不能壓在文字區"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-diagram-timeline-nodes（Timeline Node Reveal）"}],"verified":"2027-01-01","verified_how":["code_animation"]},
  {"id":"iso-object-is-the-explanation","name":"把觀念畫成看得懂的機器","kind":"diagram","media":["code-animation","slides","web"],"use_when":["要解釋一個系統、演算法或元件怎麼運作，而且它的運作可以對應到某個實體機構的動作","觀眾看到機器就懂一半：鎖、抽屜櫃、量表、繪圖機、試驗台這類大家認得的東西"],"avoid_when":["找不到一對一對應的實體：硬湊會誤導","只是要列幾個並列的重點：用清單或卡片","腳本沒有時間讓觀眾看懂一台機器（少於 6 秒的一格）"],"viewer_sees":"畫面上是一個做工細緻的實體物件，不是方塊加箭頭。它的某個零件動起來，那個動作就是觀念本身；旁邊的讀數跟著變。","timing":{"seconds":[6,20],"ease":"機構動作用跟隨或彈簧，見 iso-mechanism-motion","beats":"先讓觀眾認出物件（約 1 秒），旁白講到機制時零件才動"},"how":{"code_animation":"步驟：一、用一句話寫出「什麼在動、這個動作代表什麼」，寫不出來就換物件。二、對應要一對一，例如「每個尺寸不同的資料」對「深度不同的抽屜」、「全部條件吻合才放行」對「每根銷都對齊鎖芯才轉得動」、「一個共用資源輪流服務很多對象」對「一個噴頭輪流走訪很多格」。三、照 iso-parts-list 列零件、照 iso-camera-angle 定視角後才畫。物件要自己發明，不照抄參考圖，只借它的質感。","live_footage":"先在 HTML 格算成透明底的影片或 PNG 序列，再用 ffmpeg overlay 疊到實拍上；實拍本身做不出這種圖。","slides_web":"簡報放成一張可以逐步點亮的圖；網頁可以做成互動（見 iso-interactive-web）。"},"check":["一句話說得出什麼在動、代表什麼","不看字幕也叫得出這是什麼東西","不是抽象板子的堆疊，也不是一整塊平板"],"pairs_with":["iso-truth-model","iso-parts-list","iso-fit-check"],"pitfalls":["太抽象：疊幾片浮空的板子代表「層」，看不出是什麼。要畫層就畫成抽屜、機架上的托盤、導柱上的板、卡片架","太平太空：一大塊平板上畫幾條線，沒有體積和零件","照抄某張參考圖"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"SKILL.md〈The one idea that matters〉、references/craft.md〈1. What crafted means〉〈2. Anti-patterns〉"}],"verified":false},
  {"id":"iso-fit-check","name":"哪些內容適合立體拆解圖","kind":"diagram","media":["code-animation","slides","web"],"use_when":["內容的重點是「由哪些部分組成、誰接誰、順序是什麼」","有層次或堆疊關係：硬體、機器、建築樓層、軟體分層、包裝結構","有東西在零件之間流動：水、電、訊號、資料","尺寸或數量的差異本身是重點（深淺、高低、幾格）"],"avoid_when":["重點是隨時間變化的數值：用圖表","重點是因果或流程的先後而沒有空間關係：用流程圖或步驟卡","零件超過十來個組件又都要講到：拆成兩張圖","直式窄畫面又要放很多標註"],"viewer_sees":"一個物件先完整出現，接著沿著真實的拆裝方向分開成幾個組件，講完再合回去。","timing":{"seconds":[8,25],"ease":"見 iso-explode-spring","beats":"拆開對在旁白開始介紹組成的那一句，組回對在總結句"},"how":{"code_animation":"判斷用四個問題：組件數是否在 3–11 個之間；每個組件旁白是否都會講到；組件之間是否有真實的上下或內外關係；拆開後每個組件單獨看是否還認得出來。四題都是才用拆解；只有第一、三題成立就只畫不拆（靜態立體圖加逐件點亮）。","live_footage":"先在 HTML 格算成透明底的影片或 PNG 序列，再用 ffmpeg overlay 疊到實拍上；實拍本身做不出這種圖。","slides_web":"和程式動畫欄的做法相同；簡報裡拆開與組回各是一個動畫步驟。"},"check":["組件數 3–11","每個組件旁白都會講到","拆開方向是真實的拆裝方向"],"pairs_with":["iso-explode-layout","iso-select-and-dim","iso-object-is-the-explanation"],"pitfalls":["為了好看而拆：拆解只在「零件本身就是解釋」時才成立","拆成一顆顆單一零件而不是組件"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"references/craft.md〈9. Exploded views〉、references/3d.md〈1. When a figure earns 3D〉、SKILL.md〈Workflow〉"}],"verified":false},
  {"id":"iso-truth-model","name":"數字與動作出自同一份模型","kind":"diagram","media":["code-animation","slides","web"],"use_when":["圖上有讀數、刻度、計數，或零件的位置代表某個量"],"avoid_when":["純示意、沒有任何數值的圖（仍要在畫面註明是示意）"],"viewer_sees":"零件移動多少、指針轉多少、讀數顯示多少，三者永遠對得上；狀態的字和旁邊的數字是同一瞬間的。","timing":{"seconds":[0,0],"ease":"無","beats":"讀數變化和零件動作同一格發生"},"how":{"code_animation":"把要講的東西寫成一個小的純函式模組：輸入時間或進度，輸出每個零件的位置、形狀與讀數文字。時間軸上只補間一個代理物件的進度，在 onUpdate 呼叫這個函式去寫 transform、路徑與文字，建構時先呼叫一次讓第 0 格正確。讀數從零件實際所在位置算，不從目標值算；狀態詞和數字取自同一次計算。讀數與標題文字必須是腳本裡有的字與數字。","live_footage":null,"slides_web":"網頁：同一個函式同時給動畫迴圈、讀數與無障礙文字用。"},"check":["畫面上每個數字都能從模型函式算出來","任一格抽出來，讀數和零件位置相符","圖上數量和實際畫的數量一致"],"pairs_with":["iso-readout-and-card","iso-mechanism-motion"],"pitfalls":["讀數寫死成字串，動作另外調，兩者慢慢對不上","畫了 11 條線卻寫 8 條：數量從畫出來的清單長度算","狀態詞來自模型、數字來自落後 0.25 秒的指針，出現還沒到門檻就宣稱已觸發的矛盾"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"SKILL.md〈Workflow〉2、references/walkthrough.md〈1. Truth〉、references/motion.md〈Principles〉Readout、references/craft.md〈8〉Count what you draw"}],"verified":false},
  {"id":"iso-parts-list","name":"先列零件表再畫","kind":"diagram","media":["code-animation","slides","web"],"use_when":["任何立體機構圖動手之前"],"avoid_when":["只是把一張現成的照片或截圖放進畫面，不自己畫零件"],"viewer_sees":"圖裡每個零件都立在另一個零件上、各有用途；遠看是一台清楚的機器，放大看每一區都有真實的小東西。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"how":{"code_animation":"先寫零件表，分五組：底座（底板、腳、溝槽、角落螺絲、銘牌、刻度條）、結構（柱、軌、框條、止擋）、機構（滑台、軸套、彈簧、推桿、指針）、控制（滾花旋鈕、手轉螺絲）、主角（唯一被點亮的那一件）。來源的密度：行內小圖 40–80 件、主視覺 80–150 件。我們的影片格看的時間短、解析度固定，建議主角機構完整、周邊從簡：一格 15–40 件，要放大特寫的區域再加細節。每一件都寫明它立在誰上面。","live_footage":null,"slides_web":"網頁或文件裡可以被放大看的圖，照來源的密度做。"},"check":["零件表分五組且每件寫了立在誰上面","只有一件標為主角","沒有不接觸任何東西的零件"],"pairs_with":["iso-object-is-the-explanation","iso-small-detail-belongs","iso-tone-hierarchy"],"pitfalls":["靠紋理把畫面填滿：密度要來自結構（腳、軌、止擋、軸套、旋鈕），不是花紋","零件浮在空中，沒有東西撐著"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"SKILL.md〈Workflow〉1、4、references/craft.md〈3. Parts vocabulary〉、references/walkthrough.md〈3. Parts list〉"}],"verified":false},
  {"id":"iso-camera-angle","name":"固定斜上方俯視的視角","kind":"diagram","media":["code-animation","slides","web"],"use_when":["決定立體圖從哪個角度看"],"avoid_when":["需要真透視（近大遠小）的場景：用 3D 格"],"viewer_sees":"物件以斜上方俯視的平行投影呈現，沒有近大遠小；帶著機構的那一面朝向觀眾。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"how":{"code_animation":"預設方位角 45 度、仰角 30 度。物件長邊要露出來時把方位角調到 35–60 度之間（來源的例子用 42 與 57）；要看進開口的東西（水槽、盒子）把仰角提高到 44 度左右。投影自己寫一個函式：令 a 為方位角、e 為仰角，世界座標 x、y 在地面、z 朝上，螢幕 X = (x·sin a − y·cos a)·k，螢幕 Y = ((x·cos a + y·sin a)·sin e − z·cos e)·k，k 是整體縮放。深度值 = (x·cos a + y·sin a)·cos e + z·sin e，越大越靠近觀眾。45／30 時地面上的圓會被壓成高寬比 1:2 的橢圓，高度 h 在螢幕上佔 0.866·h·k。先把所有極端點投影出來，算出外框，再定 k 與原點把圖置中。","live_footage":null,"slides_web":"CSS 3D 的等效寫法見 iso-build-css3d。"},"check":["方位角在 35–60 度、仰角 30（看進開口時最高 44）","同一支片所有立體圖的視角與單位比例一致","沒有透視變形"],"pairs_with":["iso-build-svg","iso-build-css3d","iso-composition-card"],"pitfalls":["同一支片的幾張立體圖用了不同視角或不同比例","用了透視投影，零件前後大小不一，沒辦法對齊標註"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"references/craft.md〈6. Camera and composition〉、references/kit.md〈2. Camera〉、kit/iso-kit.mjs 的投影與深度函式（只取算法）、examples/dial-indicator/build.mjs"}],"verified":false},
  {"id":"iso-build-svg","name":"用多邊形自己畫立體塊","kind":"diagram","media":["code-animation","slides","web"],"use_when":["零件多、要精準的線與明暗、要放大特寫"],"avoid_when":["只有三五片平板疊起來：用 CSS 3D 比較快"],"viewer_sees":"每個零件是實心的：有一個較亮的頂面、幾個明暗不同的側面、一圈外輪廓線，前面的擋住後面的。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"how":{"code_animation":"一、寫投影函式（iso-camera-angle）。二、每個零件是「地面上的外框往上拉高」：把外框的上下兩圈點投影出來。三、依序畫：先一塊紙色的底把後面蓋掉，再畫看得見的側面（法線朝向觀眾的那些），再畫頂面，再畫頂面與側面交界的折線，最後畫外輪廓。四、側面明暗見 iso-four-tone-shading。五、所有零件照 iso-painter-order 的順序加進同一個 SVG。六、會移動的零件在靜止位置建一次，包在 g 裡，用投影後的位移補間 g 的 x、y（靜態位移放外層、補間放內層）；只有形狀會變的零件（彈簧、指針、膨脹的膠囊）才在 onUpdate 重算路徑。線寬以 600 寬的圖 0.6 px 為準，1920 寬的影片格約 2 px，用 vector-effect: non-scaling-stroke 保持固定。","live_footage":null,"slides_web":"同一份產生程式輸出靜態 SVG 給簡報或文件；互動版把補間換成指標事件驅動。"},"check":["每個零件都有底、側面、頂面、輪廓四樣","沒有虛線隱藏邊、沒有線框","移動的零件用 g 位移，沒有每格重建全部路徑"],"pairs_with":["iso-camera-angle","iso-four-tone-shading","iso-painter-order"],"pitfalls":["畫成看得穿的線框、或用虛線表示被擋住的邊","繞垂直軸旋轉沒辦法用螢幕上的 transform 做，要每格重算路徑（指針這類小零件才划算）","預先算好固定格數的旋轉，慢動作看得出一格一格跳：每格移動要小於 0.25 px","class 裡寫 fill 或 opacity 蓋掉 SVG 屬性（既有踩坑）"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"SKILL.md〈Workflow〉6、references/kit.md〈3. Solids〉〈6. Moving things〉、references/motion.md〈Shapes that change〉、kit/iso-kit.mjs"}],"verified":false},
  {"id":"iso-build-css3d","name":"用網頁立體變形疊出分層","kind":"diagram","media":["code-animation","slides","web"],"use_when":["主體是幾片平板、卡片、螢幕、晶片層這類扁平層的堆疊，重點在層與層的關係"],"avoid_when":["有圓柱、管線、彈簧等複雜形狀：用 SVG","需要精細的外輪廓線與四階明暗"],"viewer_sees":"幾片有厚度的板子斜斜地疊在一起，層與層之間留著間隔，拆開時各層沿垂直方向分開。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"how":{"code_animation":"一、外層容器寫 transform: rotateX(60deg) rotateZ(-45deg) 與 transform-style: preserve-3d，不設 perspective（就是平行投影）；60 度對應仰角 30，-45 對應方位 45。這兩個旋轉寫在不被補間的容器 CSS 上，不交給 GSAP 設（它套用旋轉的順序固定，不保證先轉 Z 再傾斜）。二、每一層是容器裡的一個絕對定位 div，本身就是頂面；用 gsap.set(layer,{z: 層高}) 定高度。三、厚度：每層加兩個看得見的側面子元素，各自 rotateX(-90deg) 或 rotateY(90deg) 貼在邊上，寬度等於層厚；側面用比頂面暗的色階（右暗左亮）。四、層距的起點：組合時相鄰層的間隔等於層厚（貼合）；拆開時間隔拉到層厚的 3–6 倍，讓上一層的輪廓完全離開下一層。五、拆開用 tl.to(layer,{duration, ease, z: 目標高度}) ，各層錯開（見 iso-explode-stagger）。","live_footage":null,"slides_web":".stack{transform:rotateX(60deg) rotateZ(-45deg);transform-style:preserve-3d}\n.layer{position:absolute;transition:transform .9s cubic-bezier(.32,.72,0,1)}\n.stack.apart .layer{transform:translateZ(calc(var(--i)*90px))}"},"check":["容器沒有 perspective、沒有被補間","3D 容器鏈上沒有 opacity 補間、filter、overflow:hidden","拆開後相鄰層輪廓不重疊"],"pairs_with":["iso-explode-layout","iso-explode-stagger","iso-camera-angle"],"pitfalls":["在 3D 容器或它的祖先上補間 opacity、加 filter 或 overflow:hidden，會把立體壓平：透明度只補間最末端的面","容器的旋轉被 GSAP 接管後順序跑掉，圖變成歪的菱形","把 CSS 的 perspective 寫在會被 GSAP 補間的元素上（既有規則：會被蓋掉）","層與層相交時瀏覽器的前後判斷會出錯：不要讓面互相穿過"],"caution":["3d"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"（自行設計的做法；角度與層距的依據是）references/craft.md〈6〉〈9〉、references/motion.md〈Exploded views〉、kit/iso.css 的緩動曲線"}],"verified":false},
  {"id":"iso-four-tone-shading","name":"側面四階明暗頂面較亮","kind":"diagram","media":["code-animation","slides","web"],"use_when":["畫任何有高度的零件"],"avoid_when":["厚度不到 1 個單位的地板、嵌片：只畫平面"],"viewer_sees":"同一個零件的頂面最亮，朝左的側面次之，朝右的側面最暗；圓角處明暗一階一階過渡。整張圖很安靜，明暗差很小。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"how":{"code_animation":"光源方向鎖在鏡頭上：在地面上取光向量 l = (−sin a, cos a)。每個看得見的側面取它的地面法線 n，亮度 = (n·l + 1) ÷ 2，再分成 4 級（0 最暗、3 最亮）。45 度視角下，朝螢幕右下的面是第 0 級、朝左下的面是第 3 級，頂面再亮一級。四級之間的明度差很小，大約各差 3%；色值從個人風格與主題的底色推出來，不在這裡指定。被點亮的主角：頂面與側面各提亮一階，輪廓線換成最強的線色。圓柱與圓角把外框切成多段（小零件 16–28 段、大圓盤 56–72 段），每段各自分級。","live_footage":null,"slides_web":"CSS 3D 版：頂面用底色、左側面暗一階、右側面暗兩到三階。"},"check":["每個有高度的零件頂面比所有側面亮","相鄰色階的明度差在 2–5% 之間","全圖光源方向一致"],"pairs_with":["iso-tone-hierarchy","iso-curved-shading","iso-build-svg"],"pitfalls":["側面沒有明暗，整個零件是一片死色","明暗差太大，變成卡通積木","光源跟著物件轉：轉動的零件要每格重新分級"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"SKILL.md〈Craft rules〉Let the kit shade、references/craft.md〈7. Themes〉、kit/iso-kit.mjs 的側面分級、kit/iso.css"}],"verified":false},
  {"id":"iso-tone-hierarchy","name":"底座暗主角亮只點亮一件","kind":"diagram","media":["code-animation","slides","web"],"use_when":["決定每個零件的線條與面的強弱"],"avoid_when":["整張圖沒有要特別指出的零件，只是交代全貌"],"viewer_sees":"眼睛直接落在唯一最亮的那一件上；底座與腳最淡，結構居中，主角清楚。除非顏色本身就是主題，整張圖是單色的。","timing":{"seconds":[0,0],"ease":"無","beats":"點亮的那一件跟著旁白換"},"how":{"code_animation":"線條分五級：最淡（溝槽、嵌入的輪廓、地板格線）、低（底座、腳、次要刻度）、中（柱、軌、框、滑台、主要刻度、螺絲點）、高（主角、零位記號、指針線）、點亮（此刻要觀眾看的那一件，全圖只有一件）。顏色只在「顏色就是內容」時用（例如紅綠藍三個通道）。液體也不是上色的理由：用同一組墨色的深淺。強調色取個人風格的那一個。","live_footage":null,"slides_web":"和程式動畫欄的做法相同。"},"check":["任一時刻點亮的零件數 = 1","除了點亮的那一件，沒有其他彩色（顏色是主題時例外）","底座的線比結構淡、結構比主角淡"],"pairs_with":["iso-select-and-dim","iso-four-tone-shading"],"pitfalls":["到處都是強調色","同時點亮兩件以上","為了好看把油或水塗成鮮豔的顏色"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"SKILL.md〈Craft rules〉Tone hierarchy、references/craft.md〈4. Tones〉〈2. Anti-patterns〉Colour everywhere"}],"verified":false},
  {"id":"iso-painter-order","name":"由後往前由下往上畫","kind":"diagram","media":["code-animation","slides","web"],"use_when":["用 SVG 畫立體圖，零件會互相遮擋"],"avoid_when":["CSS 3D 版由瀏覽器依深度排（但面不能互相穿過）"],"viewer_sees":"前面的零件確實擋住後面的；彈簧繞著軸、框包著滑台的地方，前半在前、後半在後，看起來是套在一起的。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"how":{"code_animation":"一、先畫底座，再畫立在它上面的東西。二、同一層的零件用深度值（iso-camera-angle 的公式，取零件中心）由小到大排，遠的先畫。三、包住別人的零件要拆成前後兩半：先畫後半、再畫被包的、再畫前半（彈簧繞軸、框條圍滑台）。四、直立零件穿過橫向零件時，分成下段與上段，橫向零件畫在中間。五、會動的零件畫在它實際所在的順位，包在會移動的 g 裡；如果它會跑到同一個鄰居的前面又後面，就把鄰居拆開或限制行程。六、放在階梯面上的東西，把高的階放後面。七、零件多到幾十個互相重疊時，不要用手調順序：對每一對在畫面上重疊的零件算出誰的表面比較近，再解出全體順序；解不出來的那一對是互相卡住，要改幾何（切開、留縫、改成相切），不是加偏移量硬壓。","live_footage":null,"slides_web":"和程式動畫欄的做法相同。"},"check":["每一對畫面上重疊的零件，較近的那個後畫","包住別人的零件都拆成前後兩半","沒有靠偏移量硬壓的順序"],"pairs_with":["iso-depth-resort-in-motion","iso-contacts-flush"],"pitfalls":["把某一張截圖調到看起來對，結果另一格或另一個主題壞掉","後面的零件畫太晚，透到前面來","整圈圓環畫在會繼續延伸的圓柱上，後半圈露出來：只畫看得見的前半弧"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"SKILL.md〈Workflow〉7、references/craft.md〈5. Painter's order〉、references/walkthrough.md〈6. Painter's order〉、references/verify.md〈Common faults〉"}],"verified":false},
  {"id":"iso-lines-land-on-something","name":"每條線都落在東西上","kind":"diagram","media":["code-animation","slides","web"],"use_when":["畫任何線：接縫、刻度、連接線、指示線"],"avoid_when":["刻意表現抽象關係的示意線（改用圖外的連線圖，不畫在機器上）"],"viewer_sees":"放大看，沒有任何一條線停在半空中：線的兩端不是接到面的邊緣、另一條線，就是一個端點圓點。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"how":{"code_animation":"規則：接縫繞過轉角、兩端收在垂直的輪廓邊上；只屬於一個面的線從這個邊跑到那個邊，不從角落內縮幾個單位；刻度一定長在刻度條或錶面的邊上；通風口是封閉的細長圓角框，不是線段；連接線兩端各有一個端點圓點落在零件上；從零件底下穿過去的線先畫整條，再讓零件蓋住。只有三種線可以停在空白面上：代表印刷文字的短橫線、指針的尾端、指示線的尖端。一定要在面中間結束的紋理，用漸淡收尾而不是硬切。自查方法：把每條開放路徑的兩個端點取出來，檢查 1 px 內有沒有別的線、點或輪廓（7 px 以下的短刻度至少一端要有）。","live_footage":null,"slides_web":"和程式動畫欄的做法相同。"},"check":["懸空的線端數 = 0（三種例外除外）","每條連接線兩端都有端點圓點落在零件上","刻度都長在刻度條或錶面的邊上"],"pairs_with":["iso-labels-outside-drawing","iso-texture-ends-on-edge","iso-verify-zoom-pass"],"pitfalls":["引導線扇形散開卻沒碰到零件","接縫離角落還有一小段就停了，放大看像畫錯","一排刻度畫在光禿禿的板子上，兩頭都懸空"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"SKILL.md〈Craft rules〉Lines resolve、references/craft.md〈2〉Lines that stop in mid-air〈3〉Seams、references/verify.md〈Line ends〉"}],"verified":false},
  {"id":"iso-labels-outside-drawing","name":"標註放在圖外不飄在圖裡","kind":"diagram","media":["code-animation","slides","web"],"use_when":["立體圖需要說明文字、名稱、數值"],"avoid_when":["零件上本來就印著的字（銘牌、刻度數字）"],"viewer_sees":"圖本身幾乎沒有字。圖卡四個角各有一小行：左上圖號、右上短標題、左下操作提示、右下即時讀數；圖例和一句說明放在圖卡下方。講到哪個零件，那個零件被點亮，讀數的字跟著換。","timing":{"seconds":[0,0],"ease":"無","beats":"標註的字跟著旁白出現，旁白沒講到的不出現"},"how":{"code_animation":"一、圖內最多一個很小的刻字，貼在零件的面上（用該面的變換矩陣讓字躺在面上）。二、其他字放圖卡四角與圖下方：四角用等寬小字，圖例是「一小段線樣加一句話」。三、不用引線、編號氣球、尺寸箭頭、浮在空中的標籤、剖面線。四、要指出某個零件時，用「點亮它、其他降一階」加右下讀數顯示它的名稱與作用，取代拉線。五、影片格裡如果腳本真的需要把名稱放在零件旁邊（既有的解說動畫常這樣做）：線的兩端都要落在東西上（零件上一個端點圓點、文字旁一個），同一時刻只出現一個，文字用腳本裡的詞，字級照既有規則。六、機器自己顯示的字（螢幕上打的字、計數器的數字）是物件的一部分，不算標註，但要配合視窗大小並裁在視窗內：大寫字高約視窗高的 0.55，最寬的字串要放得下還留約十分之一視窗高的邊。","live_footage":null,"slides_web":"網頁：圖例做成編號按鈕（01 某某組件），點了等於選取該組件。"},"check":["圖內刻字 ≤ 1 個（機器自己顯示的字不算）","沒有編號氣球、尺寸箭頭、懸空標籤","同一時刻最多一組拉線標註，且線兩端都有落點","顯示器文字在最寬字串時仍在視窗內"],"pairs_with":["iso-select-and-dim","iso-readout-and-card","iso-lines-land-on-something"],"pitfalls":["圖上貼滿標籤，變回工程藍圖","把整句旁白印在圖旁","顯示器上的數字超出視窗邊框"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"SKILL.md〈Workflow〉8、〈Craft rules〉Things on faces fit them、references/craft.md〈2〉Blueprint furniture、Text in the drawing〈10. Screens and things on faces〉、kit/iso.css 的圖卡四角"}],"verified":false},
  {"id":"iso-composition-card","name":"主體置中佔圖卡六成","kind":"diagram","media":["code-animation","slides","web"],"use_when":["把立體圖放進畫面或圖卡"],"avoid_when":["刻意裁切的局部特寫鏡頭"],"viewer_sees":"物件在畫面正中，四周留白，不碰到角落的字；一系列圖的物件大小看起來是同一個比例尺。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"how":{"code_animation":"物件佔圖卡面積約 55–65%。底座下方和任何被抬起的零件下方各有一塊柔和的陰影（深色底約九成濃、淺色底約三成，模糊 9 px 左右，往下偏 3 px）。影片格：主體放在安全區內，底部字幕帶照既有設定避開；拆開後的整體外框也要算進去，拆開前後都不出框、不壓字。窄畫面（寬約 390）仍要看得懂：零件太小就把圖放大到 110–118%、外框裁掉多的。","live_footage":null,"slides_web":"和程式動畫欄的做法相同；圖卡用 1 px 細框、內距上下約 52 px。"},"check":["主體面積佔圖卡 55–65%","拆開狀態的外框仍在安全區內","底座下有陰影"],"pairs_with":["iso-camera-angle","iso-labels-outside-drawing"],"pitfalls":["物件太小縮在中間","只算組合狀態的外框，拆開後跑出畫面或壓到字幕","同系列的圖比例不一"],"caution":["blur"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"SKILL.md〈Craft rules〉Volume、Composition、references/craft.md〈6. Camera and composition〉、kit/iso.css"}],"verified":false},
  {"id":"iso-small-detail-belongs","name":"小細節要屬於某個零件","kind":"diagram","media":["code-animation","slides","web"],"use_when":["圖看起來太空或太假"],"avoid_when":["觀眾只看兩三秒的遠景：細節看不到，省下來"],"viewer_sees":"板子的角落有螺絲、邊上有一道倒角的亮線、旋鈕有滾花、刻度條每五格一長刻度、銘牌上有三條代表文字的短線。每個小東西都長在某個零件上。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"how":{"code_animation":"尺度（以零件約等於 1 px 的世界單位計）：倒角 0.4–1.6、溝槽離邊 3–5、螺絲是 0.4–0.55 的圓點外加一圈、刻度每 4–5 單位一格且每第五格是長刻度、銘牌三條不等長的短線。兩個觀看距離都要成立：正常大小看是一台清楚的機器；放大四倍看每一區都有真實的東西，沒有空白的面或角落。太空時加結構（腳、帶刻度的軌、止擋、銘牌、螺絲、旋鈕、第二段），不加花紋；太亂時把重複的紋理降到最淡、只留一個點亮的重點。","live_footage":null,"slides_web":"和程式動畫欄的做法相同。"},"check":["每個細節說得出屬於哪個零件","放大四倍後主角與機構區沒有空白的面","沒有隨機花紋"],"pairs_with":["iso-parts-list","iso-texture-ends-on-edge"],"pitfalls":["加了不屬於任何零件的裝飾","細節是雜訊：到處是隨機小點"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"SKILL.md〈Every creation is highly detailed〉〈Craft rules〉Small precise detail、references/craft.md〈3〉、references/verify.md〈Detail pass〉〈Common faults〉"}],"verified":false},
  {"id":"iso-texture-ends-on-edge","name":"紋理收在邊上或漸淡","kind":"diagram","media":["code-animation","slides","web"],"use_when":["畫成排的肋、螺栓圈、刻線、溝槽、編織紋"],"avoid_when":["整面鋪滿而且四邊都收在輪廓上的材質"],"viewer_sees":"一排紋理要嘛剛好結束在真實的邊或接縫上，要嘛往轉過去的方向漸漸變淡；沒有在面的中間戛然而止的。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"how":{"code_animation":"一、肋的兩端落在同一位置的台階、折線或接縫弧上。二、只畫在朝向觀眾那一側的圓周紋理（螺栓圈、肋），越靠近轉過去的邊緣越淡，用逐條不同的透明度做（例如螺栓點在 0.04–0.42 的朝向範圍內漸淡、肋在 0.1–0.55）。三、朝上的特徵（環頂面的孔）整圈都看得到，不要用朝外的法線去裁。四、管子上的編織或波紋沿著截面一圈圈畫、依管長的弧長排列、穿過每個分段接點；不用沿中心線的虛線。五、單獨一條非停不可的線，用沿線的漸層在幾 px 內淡出。","live_footage":null,"slides_web":"和程式動畫欄的做法相同。"},"check":["在面中間硬切的紋理數 = 0","管上的紋理穿過分段接點不中斷"],"pairs_with":["iso-lines-land-on-something","iso-curved-shading"],"pitfalls":["螺栓點排到曲面中間就停","軟管的編織紋兩側是筆直的硬邊、在每個接點重新開始"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"SKILL.md〈Craft rules〉A texture ends on a real edge or fades、references/craft.md〈2〉Textures that stop〈8〉Shading and textures on curved surfaces"}],"verified":false},
  {"id":"iso-curved-shading","name":"曲面明暗平滑不成階梯","kind":"diagram","media":["code-animation","slides","web"],"use_when":["有鐘形、圓頂、錐、喉部、球這類曲面零件"],"avoid_when":["只有圓柱與方塊：一段一個色階就對"],"viewer_sees":"曲面上的明暗是幾條順著形狀彎的帶子，寬度慢慢變化、在盡頭收成尖端；沒有一格一格的色塊。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"how":{"code_animation":"把曲面當成一條輪廓線繞軸旋轉：輪廓用 [沿軸位置, 半徑] 的點列描述，半徑在同一位置跳變的地方是台階（會有折線），標成平滑的點之間不畫折線。明暗邊界要沿著等亮度的曲線走，不是沿著分段的格線；色帶出現或消失時從零寬開始長。比接頭大的曲面，輪廓用解析函式（半徑對位置的公式加它的導數）取 20–30 個點，不要手打幾個點再讓曲線去猜——手打的點會讓斜率忽停忽衝，色帶變成扇貝狀的階梯。中間收窄的形狀（喉部、線軸）外輪廓是內凹的，不能用凸包填。輪廓線用解析的橢圓取樣（約每 1.5 px 一點），不要用分段多邊形。接縫線畫在輪廓線底下，兩端剛好到邊緣。","live_footage":null,"slides_web":"和程式動畫欄的做法相同；或這類零件改用 3D 格算圖（既有的 three.js 格）。"},"check":["放大四倍，曲面上沒有階梯狀色塊、扇貝或楔形","色帶都以尖端收尾","收窄的形狀外輪廓跟著真實曲線"],"pairs_with":["iso-four-tone-shading","iso-texture-ends-on-edge"],"pitfalls":["鐘形噴嘴變成一疊色塊","色帶在曲面上被一刀切斷，或出現一塊淡色的楔形","接縫把外輪廓切出缺口"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"SKILL.md〈Craft rules〉Curved surfaces shade smoothly、references/craft.md〈8〉Turned parts、Shading and textures on curved surfaces、references/kit.md〈10〉"}],"verified":false},
  {"id":"iso-contacts-flush","name":"零件只用三種方式接觸","kind":"diagram","media":["code-animation","slides","web"],"use_when":["兩個零件相接的任何地方"],"avoid_when":["刻意表現懸浮或拆開狀態的零件（那是拆解圖的規則）"],"viewer_sees":"零件與零件之間要嘛平面貼平面，要嘛相切，要嘛邊緣落在圓面上；沒有哪個零件是陷進另一個裡面的。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"how":{"code_animation":"平貼：桿子結束在夾頭的面上、凸台從它站的面開始。邊緣落在圓面：半徑 a 的圓柱接半徑 R 的球或管，端面停在離圓心 √(R²−a²) 的位置。分支：支管從一顆略大的球形三通出來，球的半徑至少 √(a²+b²)。平的法蘭要接在曲面上時，墊一塊底面順著曲面的鞍形墊。套在管子外面的東西（法蘭、束帶、夾、閥體）底下的管子要斷開，兩段各自結束在套件的兩個面上——整根穿過去的話，管子同時在套件前面和後面，沒有任何順序畫得對。閥與伸縮節放在直線段上。每個實體都要經由接觸一路連到底座：盒子有托架、線夾有螺柱。","live_footage":null,"slides_web":"和程式動畫欄的做法相同。"},"check":["互相穿入的零件對數 = 0","每個零件都能經接觸連到底座","套件底下的管子都有斷開"],"pairs_with":["iso-painter-order","iso-pipes-and-cables"],"pitfalls":["零件陷進另一個零件：它同時在前又在後，怎麼排都錯","線夾只碰到它夾的那條線，自己浮在空中","兩個法蘭疊在同一個位置"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"SKILL.md〈Craft rules〉No pipe or cable passes through anything、references/craft.md〈8〉Contacts and junctions、Parts on a round body"}],"verified":false},
  {"id":"iso-pipes-and-cables","name":"管線沿著結構走不橫過主角","kind":"diagram","media":["code-animation","slides","web"],"use_when":["圖裡有管、纜線、軟管、訊號線"],"avoid_when":["只有一兩條直線連接：用帶端點的連接線即可"],"viewer_sees":"管線貼著機體平行地走、繞著機體成圈、在固定的夾子裡成排；兩條線交會時是兩段直線清楚地一前一後交叉。沒有線穿過任何東西，也沒有線斜斜劃過主角的正面。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"how":{"code_animation":"一、先排大的再排小的：主管（半徑 5–8）、供給管（2–4）、感測細管（0.9–1.5）、纜線（0.5–0.65），只用少數幾種看得出差別的粗細。二、每條路線是幾段直線加圓角，轉彎半徑約管半徑的 2.6 倍；管子是彎的不是折的。三、從接口沿法線方向直直出來一段（至少彎半徑的兩倍）再轉。四、與任何東西保持約 1.5 倍管半徑的距離。五、要到背面的接口就繞後面或繞側邊，不從主角正面斜切。六、兩條線非交叉不可時只交叉一次、在直線段上、角度清楚、前後深度拉開；彎處或端點落在另一條線的輪廓上會被看成接頭。七、朝著觀眾走的一段再轉彎，會在畫面上擠成一個尖角：讓轉彎發生在接頭裡，或改在面向觀眾的平面內彎。八、畫面上不要折返。九、每個端點都結束在法蘭、接頭或端點圓點上。十、管子切成一小段一小段各自排深度，才能在一個零件前面、下一個零件後面。纜線走平行的線道（間距約 1.4 個單位），依序進、依序出，不互相跨越。","live_footage":null,"slides_web":"和程式動畫欄的做法相同。"},"check":["管線穿過任何實體或彼此的次數 = 0（組合、拆開、移動中都要查）","每個交叉都在直線段上","每個端點都有落點","沒有線橫過主角正面"],"pairs_with":["iso-contacts-flush","iso-painter-order","iso-explode-keeps-ends-attached"],"pitfalls":["點對點直接連，線在主角臉上亂劃","管線互穿：正常大小看沒事，放大就露餡","末段沿著一根桿子走，看起來像桿子插進接頭"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"SKILL.md〈Craft rules〉Every crossing is drawn in true depth order、references/craft.md〈8〉Pipes、Choosing waypoints、Clearance and crossings、Harness routing"}],"verified":false},
  {"id":"iso-explode-layout","name":"沿真實拆裝方向分成幾組","kind":"diagram","media":["code-animation","slides","web"],"use_when":["要讓觀眾看到一個東西由哪些部分組成"],"avoid_when":["零件本身不是解釋的重點"],"viewer_sees":"物件分成幾個組件：疊在軸上的往軸向依序拉開，掛在側面的往外水平滑出，底座不動。每個組件拉到輪廓完全離開鄰居為止。","timing":{"seconds":[0.9,1.6],"ease":"見 iso-explode-spring","beats":"拆開的起點對在旁白說「拆開來看」之類的句子"},"how":{"code_animation":"一、以「實際上會一起拆下來的組件」為單位，不是單一零件（來源的引擎例子是 11 組）。二、每組一個世界座標的位移向量：軸向堆疊的往軸向、側掛的往徑向外（可帶一點軸向）。三、距離以輪廓剛好分開再多一點為準。來源例子（物件高約 300 單位）的軸向位移依序是 26、52、80、120，也就是相鄰組件間距約為物件高度的一成、最遠的拉到四成；側向 36–70。四、每個零件都在組合位置建好，位移 = 向量投影到螢幕 × 進度（0 到 1）；進度 0 時不加任何位移，畫面就是原本的靜態圖。五、SVG 版用 tl.to(group,{x: dx, y: dy})，dx、dy 是向量經投影函式算出的螢幕位移；CSS 3D 版補間各層的 z。","live_footage":"先在 HTML 格算成透明底的影片或 PNG 序列，再用 ffmpeg overlay 疊到實拍上；實拍本身做不出這種圖。","slides_web":"CSS：每組一個自訂屬性的位移，切換 class 時 transition；網頁可在滑過或按鍵時拆開。"},"check":["組件數 3–11","拆開後任兩個相鄰組件的螢幕輪廓不重疊","每個位移方向是真實拆裝方向","進度 0 時與靜態圖完全相同"],"pairs_with":["iso-explode-stagger","iso-explode-spring","iso-explode-keeps-ends-attached","iso-fit-check"],"pitfalls":["全部往同一個方向等距拉開，看不出誰接誰","拉得不夠，輪廓還疊在一起","方向和真實拆裝方向不合"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"references/craft.md〈9. Exploded views〉、references/motion.md〈Exploded views〉、examples/raptor-engine/build.mjs 的組件位移"}],"verified":false},
  {"id":"iso-explode-stagger","name":"外面的先走組回反著來","kind":"diagram","media":["code-animation","slides","web"],"use_when":["拆解圖的各組件誰先動"],"avoid_when":["只有兩個組件的簡單拆解（直接一起動）"],"viewer_sees":"最外層、其他東西都靠在它上面的那一組先離開，其餘一組接一組很快跟上；組回時順序倒過來，由內往外收攏，最外層最後回家。","timing":{"seconds":[0.3,0.5],"ease":"每組同一條曲線，只差出發時間","beats":"整串出發在半秒內，不拖"},"how":{"code_animation":"一、排順序的規則：誰在外面誰先走；某組的位移方向指向另一組的面時，另一組要排在它前面；彼此穿插的東西（穿過線束環的細管與線束）共用同一個進度，不各走各的；只裝在一個零件上的線跟著那個零件的位移。二、相鄰兩組出發時間差 0.035 秒（來源值；影片格可放到 0.05–0.08 秒讓觀眾看得出先後，12 組以內總長仍在 0.5–0.9 秒）。三、組回用反向順序。四、在時間軸上：拆開段把每組的補間放在 t0 + i×間隔；組回段放在 t1 + (n−1−i)×間隔。五、位移方向要避開它接觸到、而對方還沒離開的每一個面。","live_footage":null,"slides_web":"網頁互動版：使用者中途反悔時，只重新排程目標有改變的組件，而且最後出去的最先回來；整串重排會讓早出發的還在往外飛。"},"check":["拆開途中每 0.05 秒抽一格，沒有組件互相穿過","組回順序是拆開的反序","彼此穿插的零件共用同一個進度"],"pairs_with":["iso-explode-layout","iso-explode-spring","iso-depth-resort-in-motion"],"pitfalls":["同時出發：中途互相穿過","裡面的先走，撞到還沒離開的外層","組回也用同一個順序"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"references/motion.md〈Exploded views〉〈Order the stagger so nothing has to pass through〉〈The prefix rule〉"}],"verified":false},
  {"id":"iso-explode-spring","name":"拆開的落定略帶一點重量","kind":"diagram","media":["code-animation","slides","web"],"use_when":["拆解與組回的緩動"],"avoid_when":["全片性格是不回彈的沉穩風格（改用純減速落定）"],"viewer_sees":"每個組件快速離開、慢慢落定，到位時有極輕微的一點過頭再回來，感覺有重量但不彈跳；整個過程約一秒。","timing":{"seconds":[0.9,1.1],"ease":"略低於臨界阻尼的彈簧（阻尼比約 0.89），或 power3.out","beats":"落定後停至少 0.5 秒才開始講第一個組件"},"how":{"code_animation":"來源每組一條彈簧：剛性 64、阻尼 14.2、質量 1，換算自然頻率 8、阻尼比約 0.89，約一秒落定。互動網頁才需要即時模擬；影片格要能跳著取格，改用封閉解：既有的 springEase({dampingFraction: 0.89, response: 0.785})，時長取它回傳的值；簡單做法是 duration 0.9–1.0 秒、ease 'power3.out'。回彈只發生在位置上。拆與合用同一組參數。網頁常用的貝茲是 cubic-bezier(0.32, 0.72, 0, 1)。","live_footage":null,"slides_web":"CSS：transition: transform .9s cubic-bezier(.32,.72,0,1)。"},"check":["每組位移的過頭量小於 2%","拆開總時間（第一組出發到最後一組落定）在 1.0–1.6 秒","拆與合用同一組緩動參數"],"pairs_with":["iso-explode-stagger","iso-mechanism-motion"],"pitfalls":["用回彈明顯的曲線，機器像玩具","線性或兩端緩，沒有重量感","為了省時間直接跳回組合狀態"],"caution":["overshoot"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"references/motion.md〈Exploded views〉One spring per assembly、examples/raptor-engine/build.mjs 的彈簧常數、kit/iso.css 的緩動曲線"}],"verified":false},
  {"id":"iso-explode-keeps-ends-attached","name":"拆開後每個零件仍有歸屬","kind":"diagram","media":["code-animation","slides","web"],"use_when":["拆解圖裡有跨兩個組件的東西：致動器、纜線、連桿、感測器"],"avoid_when":["拆開的組件之間本來就沒有任何連接物"],"viewer_sees":"拆開後沒有任何東西懸在半空：跨組件的線跟著它實際固定的那一邊走，鬆開的那一端仍有一個接頭殼、法蘭或端點圓點。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"how":{"code_animation":"一、跨組件的零件歸給它實際留在上面的那一組。二、拆開後每個端點仍結束在自己這一組的某個東西上：法蘭、快拆接頭的螺帽、纜線的接頭殼；確實會脫開的端點要是刻意的選擇並列出來。三、「跟誰一起被點亮」與「跟誰一起移動」分開記：鎖在燃燒室上的感測器可以和管路一起被點亮，但位移用燃燒室的進度；借別組的向量卻用自己的進度，會沿著安裝面滑動、中途陷進去。四、切成順著主體曲面的墊片留在主體那一組，不跟著管子飛走（否則露出切過的底面）。","live_footage":null,"slides_web":"和程式動畫欄的做法相同。"},"check":["拆開狀態下懸空的端點數 = 0（刻意脫開的另列）","每個零件的位移進度來自它安裝的那一組"],"pairs_with":["iso-explode-layout","iso-pipes-and-cables","iso-select-and-dim"],"pitfalls":["纜線拆開後兩頭懸空","零件拆開途中沿著安裝面滑動"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"references/craft.md〈9. Exploded views〉、references/motion.md〈Exploded views〉Keep the lines landing、〈Depth re-sorting of moving parts〉ride"}],"verified":false},
  {"id":"iso-depth-resort-in-motion","name":"拆開途中重新排前後","kind":"diagram","media":["code-animation","slides","web"],"use_when":["SVG 版的拆解，組件朝向或遠離觀眾移動"],"avoid_when":["CSS 3D 版（瀏覽器自己排）","組件只在螢幕平面內移動、不改變誰擋誰"],"viewer_sees":"組件移動的整個過程中，近的永遠蓋住遠的；不會有哪條線在中途突然跑到不該在的那一層。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"how":{"code_animation":"每個零件記兩個數：靜態深度鍵（中心的深度值加上解決貼合零件先後的小偏移）與抬升量（位移向量的深度分量）。任一格的排序鍵 = 靜態鍵 + 抬升量 × 該組此刻的進度。在時間軸的 onUpdate 裡依這個鍵排序，只有順序真的改變時才重新附加節點（一次一個 DocumentFragment）；大多數格什麼都不用動。因為渲染會跳格，排序必須是「進度 → 順序」的純函式，不能依賴上一格。管線以小段為單位排。靜態鍵不能只看組合與拆開兩個靜止狀態來定：各組錯開出發時，中途的某些格兩個零件的先後會和兩端都不同，要拿中途的多個進度一起檢查。","live_footage":null,"slides_web":"和程式動畫欄的做法相同；網頁互動版另外檢查中途反轉的那些格。"},"check":["拆開途中抽 10 格，每格重疊零件的先後都正確","排序函式只吃進度，不吃上一格的狀態"],"pairs_with":["iso-painter-order","iso-explode-stagger"],"pitfalls":["只在起點與終點排一次，中途有四成時間某條線藏在它該擋住的柱子後面","每格都重排整個 DOM，掉格"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"references/motion.md〈Depth re-sorting of moving parts〉"}],"verified":false},
  {"id":"iso-select-and-dim","name":"講到哪件就點亮哪件","kind":"diagram","media":["code-animation","slides","web"],"use_when":["拆開後逐一介紹組件；或不拆、直接在整體上逐一指出"],"avoid_when":["一次要比較兩個以上的零件（改成並排或同時點亮）"],"viewer_sees":"旁白講到某個組件時，它變成全圖唯一最亮的東西，其他所有零件一起暗一階；右下的讀數換成它的名稱與一句作用。換下一個時亮暗交接。","timing":{"seconds":[0.2,0.4],"ease":"兩端緩","beats":"點亮對在旁白講到該組件名稱的那個字"},"how":{"code_animation":"被選的組件：線條從高升到點亮、中升到高，頂面與側面換成點亮用的色階。其他零件：高降到中、中降到低。SVG 用 data 屬性切換配合 tl.to 補間線色與填色（0.25–0.4 秒）；一次只選一組。讀數文字在同一格更新，內容是腳本裡的詞。每個組件點亮後至少停留「名稱加作用」唸完的時間，再加 0.3 秒。","live_footage":"先在 HTML 格算成透明底的影片或 PNG 序列，再用 ffmpeg overlay 疊到實拍上；實拍本身做不出這種圖。","slides_web":"CSS：.it[data-on] 與 [data-focus] 兩組規則切換色階，transition 0.3s；網頁上滑過、方向鍵、圖例按鈕都能選。"},"check":["任一時刻點亮的組件數 ≤ 1","點亮與讀數更新在同一格","每組停留時間 ≥ 旁白該句長度加 0.3 秒"],"pairs_with":["iso-tone-hierarchy","iso-labels-outside-drawing","iso-explode-layout"],"pitfalls":["點亮了但其他沒降階，對比不夠","同時亮兩組","讀數的字換了但零件還沒亮"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"references/motion.md〈Exploded views〉Selection、references/craft.md〈9〉"}],"verified":false},
  {"id":"iso-mechanism-motion","name":"機構動作平順跟隨不瞬移","kind":"diagram","media":["code-animation","slides","web"],"use_when":["滑台滑動、指針擺動、彈簧壓縮、推桿伸出這類機構動作"],"avoid_when":["真的會瞬間跳動的機構（棘輪、開關的卡點），那一下保留瞬移"],"viewer_sees":"滑台平順地滑到位、彈簧過頭一次再穩住、指針擺到新讀數；慢到眼睛跟得上，沒有任何東西瞬間跳到位置。","timing":{"seconds":[0.3,1.2],"ease":"跟隨（指數趨近）或真實彈簧；不要過頭的量用臨界阻尼","beats":"動作在旁白一個子句內完成，落定後才講結果"},"how":{"code_animation":"來源是即時的：目標值由使用者設定，零件以時間常數 0.1–0.3 秒指數趨近（滑台用 0.28 秒），會彈的東西用真實剛性與阻尼的彈簧（例子：剛性 420、阻尼 26）。影片格要改成時間的純函式：指數趨近等同 power2.out 到 expo.out 的補間，時長取時間常數的 4–5 倍（0.28 秒 → 約 1.2 秒）；彈簧用既有的封閉解 springEase。不該過頭的量（顏色、亮度、頻率）用臨界阻尼（dampingFraction 1），時間常數 0.4–0.6 秒。形狀會變的零件（彈簧圈、指針、膨脹的主角）在 onUpdate 依進度重算路徑；位置會變的只動外層的位移。一次性的事件（閃一下、喀一聲、震一下）用「起音 0.04–0.12 秒、之後指數衰減」的包絡，起音的起點斜率為零，不要一格內從 0 跳到 1。同一個物理量同時驅動顏色、形狀、亮度時，給顏色一個較慢的落定（0.3–1 秒），免得三樣同時跳。淡出時亮度只降不升。","live_footage":null,"slides_web":"網頁互動版照來源：每格用時間差更新（上限 1/30 秒）、指標只設定目標、落定或離開畫面就停迴圈。"},"check":["沒有任何零件在一格內位移超過它行程的三成","一次性事件的起音 ≥ 0.04 秒","淡出過程亮度單調下降","所有動作都是時間的純函式"],"pairs_with":["iso-truth-model","iso-explode-spring","iso-demo-tour"],"pitfalls":["零件直接跳到游標或目標位置","滑出套筒的桿子用好幾段重疊的複本假裝伸長，移動時輪廓一節一節的：要用一根全長的桿子加一個固定不動的裁切","把即時彈簧模擬搬進要算圖的影片，跳格後位置不對"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"references/motion.md〈Principles〉〈Shapes that change〉〈Envelopes for one-shot events〉〈Critically damped settle〉、references/craft.md〈3〉Rod out of a gland"}],"verified":false},
  {"id":"iso-demo-tour","name":"自動示範一輪把重點走完","kind":"diagram","media":["code-animation","slides","web"],"use_when":["一格立體圖要在沒有人操作的情況下把機制演一遍（影片格都是這種）"],"avoid_when":["互動網頁上使用者正在操作的時候（有人操作就停下自動示範）"],"viewer_sees":"圖出現後停一下，機構自己走一輪：靜止、按下、拉開、放開、落定，每個階段都停得夠久讓人看懂，然後可以再走一輪。","timing":{"seconds":[6,10],"ease":"各階段用 iso-mechanism-motion 的緩動","beats":"每個階段對旁白的一個子句"},"how":{"code_animation":"來源的互動圖在進入畫面約 1.4 秒後開始自動示範，一輪 7.6 秒（靜止、按壓、拉 80、放開、落定），較簡單的圖每 2.2 秒換一個停靠點；使用者一碰就暫停，最後一次操作後 3.6 秒恢復。影片格直接把這一輪寫成時間表：進場後留 1–1.5 秒讓人認出物件 → 每個階段 1.2–2.2 秒（動作加停留）→ 最後落定停 1.5 秒以上。示範驅動的是模型的同一個目標值，所以讀數會跟著走。","live_footage":"先在 HTML 格算成透明底的影片或 PNG 序列，再用 ffmpeg overlay 疊到實拍上；實拍本身做不出這種圖。","slides_web":"網頁：閒置時循環示範、互動時暫停；減少動態時不自動示範但仍回應操作。"},"check":["第一個機構動作不早於進場後 1 秒","每個階段落定後停留 ≥ 0.5 秒","示範過程讀數持續正確"],"pairs_with":["iso-mechanism-motion","iso-truth-model","iso-select-and-dim"],"pitfalls":["一進場就開始動，觀眾還沒認出是什麼","階段之間沒有停留","示範和讀數各跑各的"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"references/motion.md〈Principles〉Idle tour、references/walkthrough.md〈7. Live behaviour〉、examples/dial-indicator/build.mjs"}],"verified":false},
  {"id":"iso-readout-and-card","name":"角落即時讀數說出狀態","kind":"diagram","media":["code-animation","slides","web"],"use_when":["機構在動、狀態在變，需要一行字交代現在是什麼情況"],"avoid_when":["旁白已經逐字講了同樣的數字，畫面又很滿"],"viewer_sees":"圖卡右下角一行等寬小字，隨著機構動作即時更新：先是狀態詞，再是帶單位的數字。例如「第 2 塊，讀數 14.0」。","timing":{"seconds":[0,0],"ease":"數字跟著機構的進度走，不另外補間","beats":"數字停在旁白說出的那個值"},"how":{"code_animation":"讀數由模型函式回傳，在 onUpdate 寫進文字節點；用等寬數字避免跳動。格式固定：狀態詞、分隔符、數值加單位，短到一眼讀完。過渡中用過渡詞（正在拆開、正在合上），全部落定才顯示終態。字的內容要在腳本或素材裡有依據。四角的其他三格（圖號、短標題、操作提示）是靜態的；影片格沒有操作，左下可以留空或放這一格的小標。","live_footage":null,"slides_web":"網頁：讀數元素另有給螢幕報讀器的文字，只在使用者的選擇改變時更新，不要每格更新。"},"check":["讀數與零件位置任一格都相符","過渡中不顯示終態的字","最長的讀數在窄畫面不重疊"],"pairs_with":["iso-truth-model","iso-labels-outside-drawing"],"pitfalls":["數字用另一條補間自己跑，和零件位置對不上","讀數太長，窄畫面時壓到其他字"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"SKILL.md〈Workflow〉8、references/motion.md〈Principles〉Readout、references/walkthrough.md〈8. Card〉、kit/iso.css"}],"verified":false},
  {"id":"iso-screen-on-face","name":"把螢幕畫面貼在機器的面上","kind":"diagram","media":["code-animation","slides","web"],"use_when":["機器上有螢幕、錶面、顯示窗，裡面的內容會變"],"avoid_when":["螢幕內容要讓人逐字讀（改成拉出來的平面特寫）"],"viewer_sees":"螢幕裡的字和圖跟著那個面一起斜著，像真的印在或亮在面上；螢幕有凹進去的內壁，內容被窗框裁住。","timing":{"seconds":[0.2,0.8],"ease":"面上的動作在面的座標裡做","beats":"螢幕內容變化對旁白"},"how":{"code_animation":"一、算出那個面的 2D 變換矩陣：取面上的原點與兩個單位向量各自投影到螢幕，組成 matrix(a b c d e f)，套在一個 g 上；之後螢幕裡的東西都用平面座標畫。二、凹槽：用同一平面的裁切路徑把內容裁在圓角窗框內，再畫出面與往內退一段深度之間的內壁，內壁照朝向分明暗。三、面上的動畫（例如舊式螢幕關機：畫面先壓成一條線、再縮成一個點、最後淡掉）是在面座標裡對 g 的內層做縮放。四、從開口看進去的內容要同時被開口和它自己的平面裁切。CSS 3D 版更簡單：螢幕就是那個面的 div。","live_footage":null,"slides_web":"和程式動畫欄的做法相同。"},"check":["螢幕內容與所在的面同一個斜度","內容完全在窗框內","凹槽有內壁"],"pairs_with":["iso-labels-outside-drawing","iso-build-svg"],"pitfalls":["螢幕內容是正的、面是斜的，像貼紙","開口裡露出一條沒畫內壁的空白，看起來像畫在表面的洞","數字超出視窗"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"references/craft.md〈10. Screens and things on faces〉、references/kit.md〈4. Lines on faces〉的面矩陣、kit/iso-kit.mjs"}],"verified":false},
  {"id":"iso-continuous-field-layer","name":"火水光這類東西另開一層","kind":"diagram","media":["code-animation","slides","web"],"use_when":["主題本身是線條畫不出來的連續現象：火焰、排氣、水面、焦散、燈光、蒸氣"],"avoid_when":["零件、邊、刻度、螺絲：一律用線畫","只是想讓圖看起來豐富的光暈或雜訊：拿掉效果解釋仍成立就拿掉","一顆亮著的指示燈：用點亮的圓點就好"],"viewer_sees":"火或水看起來就在那台機器裡、同一個視角：被它蓋住的零件在後面，蓋住它的零件在前面；亮起與熄滅都是漸進的，顏色跟著強度連續變化。","timing":{"seconds":[0.1,2.0],"ease":"每個量都有起音與衰減，不設成開關","beats":"點燃或熄滅對旁白"},"how":{"code_animation":"三層疊起來、共用同一個座標框：後層 SVG（會被效果蓋住的零件）、中間一張 canvas（效果，不接收指標事件）、前層 SVG（會蓋住效果的零件）；同時在前又在後的零件拆成兩片各放一層。效果裡每一點都從世界座標經同一個投影函式算出來，尺寸用世界單位，落在某個平面上的東西才會和那個平面的線對齊。不要突變：每個參數跟著一個有起音與衰減的包絡，階段之間用交叉淡化，顏色跟著物理量連續變，淡出時只變暗。不要硬邊：每一項在任何邊界或畫布邊緣之前就先降到零。影片格裡 canvas 的內容寫成時間的純函式，由時間軸 onUpdate 重畫。沒有這一層時 SVG 本身仍要看得懂。","live_footage":null,"slides_web":"網頁：只在效果作用中且在畫面內時才重畫、裝置像素比上限 1.5、減少動態時給一張靜止畫面、沒有 WebGL 時 SVG 自己成立。"},"check":["抽出每個階段切換前後各 5 格，沒有單格的顏色或亮度跳變","畫布最外圈像素的透明度為 0","關掉效果層圖仍看得懂"],"pairs_with":["iso-mechanism-motion","iso-painter-order"],"pitfalls":["效果是畫在螢幕座標上的，光穿過地板或蓋到柱子","階段切換時顏色瞬間換，像被剪接","光暈在畫布邊緣被一刀切平"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"SKILL.md〈WebGL inside the drawing〉、references/webgl.md〈1〉〈2〉〈3〉〈7〉、references/craft.md〈11. Shaders〉"}],"verified":false},
  {"id":"iso-turning-part","name":"真的要轉才用會轉的零件","kind":"diagram","media":["code-animation","slides","web"],"use_when":["零件在深度方向的轉動本身就是要講的事：轉盤的刻度要邊轉邊讀、轉台展示物件的每一面、手指彎曲、零件脫落"],"avoid_when":["只是滑動或指針擺動：位移加重畫指針比較便宜也精確","當裝飾"],"viewer_sees":"圖的大部分維持靜態，只有一個主體真的在立體空間裡轉動，轉的時候明暗跟著變。","timing":{"seconds":[1.2,2.4],"ease":"慢進慢出","beats":"轉動落在旁白子句上"},"how":{"code_animation":"來源的做法是每格把會轉的凸形零件重新投影、重新分明暗（繞垂直軸轉 θ 等於把視角方位改成 a−θ 再畫一次），前後順序用分離平面求解；它自己標為測試階段。在我們的工具裡，一次只轉一個主體、周圍雜物保持靜態；零件少（十來個以內）可以在 onUpdate 用「方位角 = a − θ」重算那一組的路徑；零件多或要任意軸轉動就改用既有的 3D 格（three.js），照既有的 3D 格規則：一個主角、鏡位之間 1.2–2.4 秒慢進慢出。","live_footage":null,"slides_web":"網頁互動版：拖曳時把指標換算成面上的角度，零件以 0.12 秒的時間常數跟隨。"},"check":["同一時刻只有一個主體在轉","轉動中抽 8 個角度，前後遮擋都正確","明暗隨角度變化"],"pairs_with":["iso-build-svg","iso-mechanism-motion"],"pitfalls":["為了熱鬧而轉","轉動時明暗沒有重算，光像黏在零件上"],"caution":["3d"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"SKILL.md〈3D: figures that turn (beta)〉、references/3d.md〈1〉〈2〉、references/motion.md〈Turning by hand〉"}],"verified":false},
  {"id":"iso-interactive-web","name":"網頁上可操作的立體圖","kind":"diagram","media":["code-animation","slides","web"],"use_when":["立體圖放在網頁或互動簡報，讀者可以摸"],"avoid_when":["要算成影片的格（用 iso-demo-tour）"],"viewer_sees":"滑過時機構預覽、按下才確定；鍵盤也能操作；圖離開畫面就停、沒人碰時自己示範；開了減少動態的人看到的是直接到位、不彈不晃的版本。","timing":{"seconds":[0.1,0.3],"ease":"指數趨近，時間常數 0.1–0.3 秒","beats":"無"},"how":{"code_animation":"不適用於算圖的影片格。","live_footage":null,"slides_web":"指標與鍵盤只設定目標值，零件用跟隨或彈簧去追；滑過是預覽、按下是確定，觸控上點一下就動作並保留垂直捲動；拖曳時抓住指標、放開或取消時釋放。鍵盤：方向鍵走一步（加 Shift 走大步）、Home 與 End 到兩端、空白或 Enter 切換、Esc 放開；有看得見的焦點框。圖的根元素可聚焦並帶角色與用文字描述狀態的屬性。一張圖只跑一個迴圈，直接改屬性不重繪整個元件；離開畫面（用交集觀察、上下各多留 120 px）或全部落定就停。減少動態時直接跳到目標、不自動示範，但仍回應操作。需要先回到某個狀態才能做的動作（合上才能點火），先把狀態帶回去、全部落定才開始，不要半拆狀態就執行，也不要瞬間歸位。"},"check":["只用鍵盤能完成所有操作","減少動態時沒有自動動畫但仍可操作","離開畫面後迴圈停止"],"pairs_with":["iso-demo-tour","iso-mechanism-motion","iso-readout-and-card"],"pitfalls":["零件直接黏著游標","分頁切回來時跳一大步：每格的時間差要設上限","每格更新報讀文字，螢幕報讀器唸個不停"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"references/motion.md〈Pointer〉〈Keyboard and accessibility〉〈Arming〉〈Taking over from the tour〉〈Announcing phases〉〈CSS motion〉"}],"verified":false},
  {"id":"iso-verify-zoom-pass","name":"放大四倍逐個接點驗一次","kind":"diagram","media":["code-animation","slides","web"],"use_when":["任何立體圖交付前"],"avoid_when":["只改了標註文字、沒有動到幾何的小修"],"viewer_sees":"不直接對應畫面；是驗收流程。來源的經驗是：毛病在正常大小看不出來，審稿的人一放大就看到。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"how":{"code_animation":"一、出圖：桌面寬度、窄畫面（寬 390）、動作中的幾個時刻、拆開狀態、減少動態；每張都真的打開看。影片格用既有的抽格工具，在時間表的每個階段與每個轉換的中點各抽一格。二、列出所有接點（每個法蘭、三通、彎頭、夾、閥、束帶、交叉）、所有曲面、所有紋理結束的地方、所有會滑動的桿（靜止、半程、全程）、所有有字或有效果的視窗。三、每一處放大四倍看，組合與拆開各一次，深淺兩個主題各一次。四、依序找：穿過或插進東西的線；近的被畫在後面的交叉；落在別條線輪廓上的彎或端點；離開接口或陷進去的法蘭；曲面上的階梯色塊；被直線切斷的色帶；在面中間停住的紋理；接縫沒到邊；懸空的短記號；移動時輪廓斷裂的桿；超出視窗的字。五、和上一輪同一區的截圖比對。六、最後掃一遍有沒有空白的面或角落。七、慢動作檢查轉換：把時間放慢 20 倍連拍，抓只出現一格的跳變。","live_footage":null,"slides_web":"和程式動畫欄的做法相同。"},"check":["每個接點、曲面、紋理末端都有四倍特寫且看過","組合與拆開兩個狀態都查過","轉換有慢動作連拍"],"pairs_with":["iso-geometry-audit","iso-lines-land-on-something","iso-review-checklist"],"pitfalls":["只看正常大小的整張圖","修好一張截圖就當作修好了，沒有回頭看其他狀態與另一個主題"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"SKILL.md〈Workflow〉10、references/verify.md〈Capture〉〈Drive〉〈Close-ups〉、evals/evals.json（五題的預期輸出都要求四倍特寫並讀過每張圖）"}],"verified":false},
  {"id":"iso-geometry-audit","name":"用計算查穿模與前後錯置","kind":"diagram","media":["code-animation","slides","web"],"use_when":["圖裡有管線、纜線、圓形零件，或有拆解動作"],"avoid_when":["只有幾個方塊、沒有重疊與拆解的小圖：目視就夠"],"viewer_sees":"不直接對應畫面；是自動檢查。截圖只查得到你想到要看的地方，幾何檢查把看不到的也查出來。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"how":{"code_animation":"來源的做法：畫每個零件的同時記下它真正的形狀，建完後對每一對在畫面上重疊的零件算出誰比較近，自動定出繪製順序，最後跑一輪檢查，任何一項不是零就失敗。它查的項目：靜止與拆開時管線與任何東西的間距；端點是否落在安裝面上；拆開後有沒有懸空的端點；路線在畫面上有沒有折返或擠成尖角；有沒有零件不受支撐或陷進別的零件；每個重疊的前後順序對不對；拆解途中（含開、合、中途反轉的每一格）有沒有互相穿過；輪廓有沒有自己交叉；曲面輪廓的斜率有沒有來回抖；墊片有沒有跟錯組件；記錄的形狀是否涵蓋畫出來的範圍（少於六成視為拿替身形狀矇混）；彎處或端點有沒有貼到別條線。我們的做法（不裝它的工具）：在產生程式裡替每個組件保留一個世界座標的外接盒或圓柱，寫一段檢查——拆解進度取 0、0.1…1 共 11 個值再加各組錯開後的實際時間取樣，對每一對不同組件做外接盒相交測試（相交即失敗）；對每一對螢幕投影重疊的零件比較深度值與實際繪製順序；對每條線的端點查最近的零件距離。結果印成「項目：0 個問題」的清單，全部為零才算過。","live_footage":null,"slides_web":"和程式動畫欄的做法相同。"},"check":["拆解 11 個進度加實際時間取樣，組件外接盒相交數 = 0","螢幕重疊的零件對，繪製順序與深度不符的數量 = 0","端點離最近零件超過 1 px 的數量 = 0"],"pairs_with":["iso-verify-zoom-pass","iso-explode-stagger","iso-painter-order"],"pitfalls":["用手調順序把一張截圖調對：來源的例子手調後還有三百多處前後錯置","記一個小替身形狀讓檢查閉嘴","檢查全過就不看圖：它看不到接縫、階梯色塊與停住的紋理"],"caution":["loop"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"references/verify.md〈Audit〉、references/kit.md〈12. The audit〉、kit/audit.mjs（只讀來理解檢查項目）、references/craft.md〈8〉Clearance and crossings"}],"verified":false},
  {"id":"iso-review-checklist","name":"交付前的總檢查表","kind":"diagram","media":["code-animation","slides","web"],"use_when":["立體圖或拆解動畫交付前"],"avoid_when":["還在草稿階段、零件表尚未確認之前"],"viewer_sees":"不直接對應畫面；是最後一關。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"how":{"code_animation":"逐項打勾。是不是一個物件：一眼叫得出名字；機制對應觀念且一句話說得出；不是抽象板子堆、不是一整塊平板。零件與體積：每件立在另一件上且有用途；側面有明暗、頂面較亮、主要板子有倒角、底下有陰影；小細節屬於零件。線：放大四倍每條線都有落點；沒有引線氣球箭頭與懸空標籤、刻字最多一個；前後順序處處正確；管線不穿過任何東西、交叉都在直線段；曲面沒有階梯；紋理沒有硬切。色調：底座低、結構中、主角高、只有一個點亮；非必要不用彩色。字：四角與圖下的字就位；每個數字為真、隨動作更新、狀態詞與數字同一瞬間；顯示器的字在視窗內。動作：有緩動、平靜、不瞬移；有自動示範；網頁版離開畫面會停、減少動態時靜止、鍵盤可操作。效果層（若有）：轉換沒有跳變、與線稿交界沒有硬邊、沒有效果層時仍看得懂。構圖：置中、佔六成、不碰角落的字、窄畫面仍可讀且讀數不壓到東西。","live_footage":null,"slides_web":"和程式動畫欄的做法相同。"},"check":["檢查表七大類全部打勾","未通過的項目數 = 0 或逐項寫明理由"],"pairs_with":["iso-verify-zoom-pass","iso-geometry-audit"],"pitfalls":["只在靜止狀態檢查，沒看選取中與動作中的畫面"],"sources":[{"key":"iso-diagram","license":"MIT","ref":"references/verify.md〈The review checklist〉〈Common faults and fixes〉、evals/evals.json"}],"verified":false}
 ]
}
AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_DIAGRAM_JSON_F7D0921C91

# motion-craft/assets/catalog/opening.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/opening.json")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/opening.json" <<'AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_OPENING_JSON_78CACC5F30'
{
 "kind": "opening",
 "count": 19,
 "entries": [
  {"id":"sc-brand-ink-open","name":"細線定位後名字逐字壓印","kind":"opening","media":["code-animation","slides","web"],"use_when":["片子一開始要先讓觀眾記住名稱，再進內容","整支片的能量要從低處起步，留空間給後面爬升"],"avoid_when":["開場就需要強烈衝擊的預告型短片","名稱還沒在腳本或旁白出現，硬放字會違反「畫面字只用講過的話」"],"viewer_sees":"畫面中央先畫出一直一橫的細十字線，線淡掉的同時名稱一個字一個字由大壓到定位、由糊變清楚；下方小字像打字一樣出現。整組完整靜止約一秒後，快速往上飄、略縮並淡出。","timing":{"seconds":[2.8,3.5],"ease":"逐字壓印用前快後慢（約 cubic-bezier(0.2,0.7,0.25,1)，接近 power3.out），落定要穩；離開用加速曲線且比進場短，因為觀眾已經讀完。","beats":"名稱第一個字落定對旁白念出名稱的那一拍；靜止的一秒不放任何新動作。"},"how":{"code_animation":"1) SVG 兩條線設 pathLength=1，直線 0–0.3 秒、橫線 0.27–0.6 秒用 strokeDashoffset 1→0 畫出，0.8–1.13 秒淡掉。2) 名稱拆成每字一個 span，transformOrigin 設「center bottom」，第 i 字從 0.33+i×0.1 秒起，0.4 秒內 fromTo scale 1.6→1、opacity 0→1、模糊 6px→0（模糊用 CSS 變數驅動 filter）。3) 小字用逐字 autoAlpha 的 stagger（每字約 0.025 秒，只適合裝飾小字）。4) 全部到位後保持至少 1 秒不動。5) 只有在它是最後一個場景時才做上飄 40px、縮 12%、淡出（約 0.23 秒）；否則把離開交給轉場。","live_footage":"在實拍片頭上疊一段預先算好的透明底動畫（HyperFrames 輸出透明影片後用 ffmpeg overlay），或直接做成獨立片頭再接正片。","slides_web":"簡報：十字線用 SVG stroke-dashoffset，名稱逐字用 animation-delay 的縮放加模糊動畫；網頁進站動畫同理，注意 prefers-reduced-motion 時直接顯示定稿。"},"pairs_with":["sc-letterspace-materialize"],"pairs_hint":["柔和轉場音","低調 whoosh"],"pitfalls":["畫完的十字線一定要淡掉，留著會和名稱搶視線","靜止停留要給「名稱落定的那一刻」，不要誤加在一般內容卡上","少了由糊變清楚這一項，進場會顯得生硬","來源卡片寫 83 格、示範程式實際 104 格（多了停留），時長以停留滿一秒為準"],"caution":["blur","svg-stroke"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/opening/brand-ink-open.md；demos/typography/brand-ink-open/"}],"verified":"2027-01-01","verified_how":["code_animation"]},
  {"id":"sc-crane-rise-reveal","name":"從一行特寫拉高看全貌","kind":"opening","media":["code-animation","live-footage","web"],"use_when":["要先讓觀眾看清一筆具體資料，再揭示它只是整面內容的一格","賣點是內容量大、體系完整"],"avoid_when":["同一支片已經用了「從全景俯衝到單點」的開場，兩個方向只留一個","來源畫面解析度不夠，放大三倍會糊"],"viewer_sees":"一開始鏡頭貼著畫面裡的一行資料，只有那一行清楚、其他行壓暗。停一下後鏡頭有力地往上往後拉，一排排內容湧進畫面，每一排進入視野時有一道色光從行首掃到行尾。最後整個畫面鋪滿、靜止，原本那一行的狀態標籤翻成完成。","timing":{"seconds":[4.5,6.0],"ease":"位置與縮放共用同一條不對稱曲線 cubic-bezier(0.2,0,0.25,1)：起步有勁、接近頂點慢慢停。兩者用不同曲線會像兩台攝影機。","beats":"拉高開始對旁白「其實不只這一個」這類轉折句；鋪滿後留至少 1 秒給旁白收句。"},"how":{"code_animation":"1) 整頁放在一個容器，transformOrigin 設左上；用一個代理物件 p 從 0→1（3.4 秒，CustomEase 0.2,0,0.25,1），onUpdate 裡同時算 scale=3→1 與位移=畫面中心−對準點×scale。2) 開頭停 0.8 秒，停留中先微推 1.5% 當預備。3) 非主角的行 opacity 0.38，起拉後約 0.87 秒回到 1。4) 每一行的洗光觸發時間用「可視上緣越過該行」算出來（建構時逐行解出時間），不要用固定間隔；洗光是一條 scaleX 0→1 的色條，約 0.8 秒淡掉。5) 頁首數字可同步從 0 數到終值，和鏡頭同時收。6) 鋪滿後不再推鏡，只留一個小狀態變化讓畫面活著。","live_footage":"實拍螢幕錄影或靜態長圖：ffmpeg zoompan 由 3 倍縮到 1 倍並把中心從該行移到畫面中心（z 與 x、y 用同一個進度式）；洗光做不到，改成只有縮放。","slides_web":"網頁：捲動進場時用 CSS transform 由 scale(3) 回到 1，transform-origin 與位移用同一個自訂屬性驅動；簡報可用「縮放到全貌」的單頁動畫。"},"pairs_with":["sc-orbit-ring-title-open"],"pairs_hint":["資料類條目","低頻鋪底"],"pitfalls":["洗光用固定間隔觸發會和鏡頭脫節，一眼看穿","白底上「提亮」看不出來，要用加深或上色","快拉段可加動態模糊，但接近停止時不要加，文字會變軟","特寫的那一行會被放大盯著看，素材要高解析"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/opening/crane-rise-reveal.md；demos/opening/crane-rise-reveal/"}],"verified":false},
  {"id":"sc-dataviz-landscape-open","name":"暗場線條匯流的地景飛越","kind":"opening","media":["code-animation"],"use_when":["品牌級的抽象開場，要表達「很多來源匯成一件事」","後面接亮場的產品段或名稱落版"],"avoid_when":["說明型、教學型影片（觀眾需要馬上看到內容）","相鄰段落已有另一段暗場發光線條","一支片已經用過一次"],"viewer_sees":"深色畫面裡一條主線由近往遠畫向地平線上的一點，左右陸續有支線長出來、順著方向匯入主線。鏡頭低空緩慢向前飛並略為橫移，近處的線又粗又糊地掠過，中距離的線上立起幾個小標籤。最後遠方匯集點亮起，上方落下一行標題，鏡頭緩緩停住。","timing":{"seconds":[5.0,8.0],"ease":"主線生長用 power3.out（約 1.2 秒）；鏡頭用開場就在飛、尾段減速的曲線（約 cubic-bezier(0.3,0.3,0.55,1)），不要急停。","beats":"屬於氛圍段，配鋪底音，不逐個標籤打點；交棒的那一格才放一次重音。"},"how":{"code_animation":"1) 用 Canvas 或 SVG，把線定義在「地面座標」上，寫一個純函式把世界座標投影到畫面（焦距約 1100、相機高約 220、地平線在畫面高的 0.39），由時間軸代理物件 onUpdate 重畫，建構時先畫一次。2) 支線 8–14 條、主線只有一條，支線每條晚 0.1–0.2 秒開始長，匯入點方向要和主線相切。3) 依深度分三層：近處模糊且加粗、中段清楚、遠處變淡。4) 線段端點用平頭（butt），圓頭在半透明線上會疊出一串珠子。5) 線長完後，沿線放慢速移動的亮點往匯集點流。6) 標籤 5–9 個，交棒前至少 0.5 秒停止新增；標籤文字必須是腳本裡有的詞。7) 結尾停留至少 1 秒。","live_footage":null,"slides_web":"網頁首屏可用 Canvas 做同樣的投影線條當背景，但要降低線數並在減少動態偏好時改成靜態圖；簡報不適用。"},"pairs_with":[],"pairs_hint":["名稱落版類條目","riser 或低頻 pad","暗場轉亮場的遮掩式轉場"],"pitfalls":["超過約 16 條線會像螢幕保護程式","全部同時生長會像載入動畫","標籤立桿的高度要遠低於相機高度，否則全擠在地平線","線條全白全亮會糊成蜘蛛網，亮度要分層","標籤字太小就只是雜訊；來源示範的編號標籤是虛構資料，我們只能放腳本有的字"],"caution":["blur"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/opening/dataviz-landscape-open.md；demos/opening/dataviz-landscape-open/"}],"verified":false},
  {"id":"sc-fracture","name":"碎片由中心一圈圈拼成整面","kind":"opening","media":["code-animation","slides"],"use_when":["要把「從混亂到成形」拍成一個事件，例如主視覺或海報揭示","配樂在開頭與幾秒後各有一個重音可以對"],"avoid_when":["安靜、低能量的開場","畫面中央的字或標誌會被拼縫切到"],"viewer_sees":"25 片瓦片從空間各處帶著旋轉飛回來，中間的先到、四個角最後到，拼成一張完整畫面，每片落位時有一個很小的卡入晃動。畫面靜止約一秒讓人讀字，接著所有碎片背離中心加速旋轉飛出畫面。","timing":{"seconds":[4.5,5.5],"ease":"聚合用落位前長減速的曲線 cubic-bezier(0.42,0,0.3,1)；飛散用加速（power3.in），而且是飛出畫面，不是淡出。","beats":"最後一片落位對第一個重音，起飛對第二個重音；中間靜止是唯一讀字的時間。"},"how":{"code_animation":"1) 5×5 格，每格是同一張圖以 background-position 取自己那一塊；外層 perspective 約 900px。2) 每片的起始位移（x±450、y±300、z−210～490）與三軸旋轉（±180°）用帶種子的隨機函式產生。3) 進場 fromTo 到原位，每片約 0.9 秒，延遲=（離中心的行距+列距）×約 0.12 秒；opacity 很快升到 1（不要慢慢淡入）。4) 落位後加一次 2.5° 以內的 rotationX 小擺。5) 靜止 1 秒，整面可極緩放大 3%。6) 飛散只在最後一個場景做，或把飛散當成往下一場景的轉場：每片沿背離中心的角度飛 620–880px、加轉 ±150°，約 0.5 秒，全部要在片段結束前完全出畫。","live_footage":"實拍定格畫面可以先輸出成圖再用同一套 HTML 做，算好後當片頭接上；純 ffmpeg 做不到。","slides_web":"簡報：封面頁用 CSS 3D transform 加 animation-delay 做同樣的波紋聚合，省略飛散。"},"pairs_with":["sc-logo-shrink-wordmark-lockup"],"pairs_hint":["重擊音"],"pitfalls":["飛散的時間窗要收在片段結束前，否則角落的碎片會卡在畫框邊","隨機一定要帶種子，否則每次算圖不同","標誌不要跨拼縫，會被切出細縫","波紋間隔太大會變成一圈圈點名，太小就看不出波紋","飛散屬於退場動畫，和我們「只有最後場景可以退場」的規則要取捨"],"caution":["3d"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/opening/fracture.md；demos/opening/fracture/"}],"verified":false},
  {"id":"sc-icon-field-colorize","name":"灰色圖示鋪滿後色波掃亮","kind":"opening","media":["code-animation","slides","web"],"use_when":["要先擺出「功能很多、範圍很廣」，再一口氣帶出主題","功能總覽頁、生態或整合規模展示、名稱落版前的墊場"],"avoid_when":["圖示無法辨認或只有抽象色塊","需要觀眾逐一看懂每個圖示的教學段"],"viewer_sees":"上百個灰色小圖示從中間往外分批浮出、鋪滿畫面，停一拍並略為變暗。接著幾道色波由上往下很快掃過，每個圖示被新顏色由上灌滿並跳一下，整片亮起來。最後畫面中央壓暗，標題逐詞升起。","timing":{"seconds":[3.0,6.0],"ease":"浮現用帶一次過衝的縮放（0.6→1.06→1）；翻色單顆約 0.13 秒；整場翻色 0.4–1 秒，越快越有爆點。","beats":"翻色的第一道波對音樂重音或旁白的關鍵句；浮現階段是鋪墊，不搶旁白。"},"how":{"code_animation":"1) 約 17×10 格（150–200 個），隔行錯開半格；灰階分 3–4 檔，用帶種子的隨機分配。2) 依離中心距離分 10 批，批間約 0.15 秒，fromTo scale 0.6→1（back.out）、y 10→0、opacity 0→1。3) 停約 0.6 秒，最後 0.3 秒整場 opacity 降 12% 當吸氣。4) 翻色：每格疊一層新色，clip-path 由 inset(0 0 100% 0) 到 inset(0)，約 0.13 秒，同時 scale 跳到 1.22 再回；延遲=行號×約 0.047 秒+列號×約 0.008 秒+小量帶種子的抖動。5) 多道波就讓較後的波從較低的行開始，最後呈橫向分層。6) 落版時中央加一層徑向暗幕再放標題。圖示用自己畫的 SVG 線條圖，不用 emoji。","live_footage":null,"slides_web":"網頁：功能區塊進入視窗時觸發同樣的延遲矩陣（CSS 自訂屬性帶行列號算 animation-delay）；簡報可做成單頁的兩段動畫。"},"pairs_with":[],"pairs_hint":["名稱落版類條目","上揚音效接重擊"],"pitfalls":["翻色不要同一格全部硬切，會像換了一張圖","不要用透明度交叉淡入，暖色疊暗底會經過一段髒色，要用裁切擦入","少於 100 個看不出「一整片」，多於 250 個單顆太小","行差太大會像掃描器逐行掃","顏色由個人風格決定，條目只管波的方向與速度"],"caution":["clip-path","overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/opening/icon-field-colorize.md；demos/opening/icon-field-colorize/"}],"verified":false},
  {"id":"sc-letterspace-materialize","name":"寬字距名稱筆畫同時寫成","kind":"opening","media":["code-animation","live-footage","slides","web"],"use_when":["名稱要以安靜、有儀式感的方式出現（片頭、片尾或章節題字）","背景是氛圍空景或漸層，名稱是唯一動作"],"avoid_when":["名稱是粗體或字距緊的字樣","需要逐字強調的句子（那是打字語意）","中文筆畫多的長名稱（要手繪骨架線，成本高）"],"viewer_sees":"畫面先靜止半秒。接著名稱的每個字母同一瞬間起筆，筆畫像手寫一樣連續長出來，並在同一瞬間全部寫完成為完整的詞。之後靜止至少一秒。","timing":{"seconds":[3.0,4.0],"ease":"全體共用一條兩端緩、中段快的曲線（約 cubic-bezier(0.5,0,0.3,1)，接近 power2.inOut），模擬起筆收筆。","beats":"寫完的那一格對旁白念出名稱的字尾或音樂的長音。"},"how":{"code_animation":"1) 每個字用單線骨架的 SVG path（不是字型外框），全部設 pathLength=1、stroke-dasharray=1。2) 用同一個 tween 把所有 path 的 strokeDashoffset 1→0，從 0.53 秒開始、歷時約 1.7 秒，不加 stagger。3) 多筆畫的字（點、橫）把次要筆畫排在同一路徑的後段。4) 字距約 0.6em、筆畫細、字面略寬。5) 寫完後停留至少 1 秒。","live_footage":"把寫字動畫輸出成透明底影片，用 ffmpeg overlay 疊在實拍空景上；空景選暗一點、主體少的畫面。","slides_web":"CSS：path 設 stroke-dasharray:1、pathLength=1，用同一段 animation 把 stroke-dashoffset 由 1 到 0，所有字不加延遲。"},"pairs_with":["sc-brand-ink-open"],"pairs_hint":["長音或環境音"],"pitfalls":["逐字錯開就變成打字機，失去整體感","不能用遮罩分段揭示，任何中間格都要像寫到一半","現成字型的外框是雙線，描出來的感覺不同，要另畫單線","字太瘦長或筆畫太粗都會失去這個手法的特色","字型屬於個人風格；這條需要單線字形，和既定字型不同時要先確認"],"caution":["layout-size","svg-stroke"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/opening/letterspace-materialize.md；demos/opening/letterspace-materialize/"}],"verified":false},
  {"id":"sc-magician-card-flourish","name":"閃光後卡片旋轉飛來定住","kind":"opening","media":["code-animation"],"use_when":["只有一張主視覺（封面、海報、產品卡）要有「變出來」的登場","片頭需要一個一次性的爆點"],"avoid_when":["要同時介紹多張卡片","亮色背景（需要暗場，閃光才是唯一光源）","沉穩的教學或說明片"],"viewer_sees":"暗場中央先閃一道很短的十字星芒，邊閃邊轉。卡片從閃光處像小點一樣彈出，沿弧線高速自旋飛向鏡頭，越近轉得越慢，到位的瞬間完全靜止、佔滿畫面高度的八成多，邊緣放出一圈光並掃過一道反光。接著旁邊的文字一行行出現。","timing":{"seconds":[4.5,5.5],"ease":"星芒 0.3 秒；飛行約 1.6 秒，先慢慢蓄力（前 14% 時間只走 6%）再突然加速、最後減速抵達；定格不回彈。","beats":"星芒對音效的閃光聲，定格對重音；文字等定格後約 0.2 秒才開始。"},"how":{"code_animation":"1) 星芒：兩條交叉的細長漸層光束，0.3 秒內 opacity 快起快落並旋轉 90°。2) 卡片容器 perspective，從 scale 約 0.11 到 1；路徑用代理物件 onUpdate 算：行程曲線分兩段（前慢後爆發再 power3.out），位置加一個正弦單拱的弧線偏移。3) 自旋總共整數圈（例如 13 圈，確保定格是正面），前 40% 行程等速，之後依剩餘行程的 2.4 次方遞減。4) 到位那一格直接停，不加彈性。5) 定格時一個同形狀的外框 scale 放大並淡出（約 0.73 秒）；再等 0.27 秒做一次斜向反光掃過。6) 卡片依最終尺寸排版，飛行只縮小，定格才清楚。7) 之後文字逐行 fromTo 進場。","live_footage":null,"slides_web":null},"pairs_with":[],"pairs_hint":["閃光音效","重擊音","標題逐行進場類條目"],"pitfalls":["星芒超過 0.5 秒會搶走卡片的戲","星芒中心不要畫成實心白球","自旋等速轉到底很假，要隨靠近而衰減","定格加回彈會像玩具","細光束不要套動態模糊，會被拆成條紋"],"caution":["3d"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/opening/magician-card-flourish.md；demos/opening/magician-card-flourish/"}],"verified":false},
  {"id":"sc-orbit-ring-title-open","name":"卡片繞橢圓托住中央標題","kind":"opening","media":["code-animation","slides","web"],"use_when":["開場要說「我們有一整套東西」（素材庫、範本、功能矩陣、案例集）","想用會動的內容畫面托住一句主張，而不是排成靜態九宮格"],"avoid_when":["只有兩三張內容可放","標題很長或需要換行（重點色塊會斷成兩截）","畫面已有其他持續在動的背景"],"viewer_sees":"深色畫面上八張橫向卡片排成一個俯視的橢圓環，從中心撐開後等速繞行，下方的卡較大較亮、上方的較小較暗較糊，卡片本身不傾斜。中央兩行標題逐字由糊變清並下沉落定，關鍵詞落位時一塊亮色從左橫掃鋪滿，掃過的字變成深色。之後卡片內的動態一起開始播放，整個畫面極緩推近。","timing":{"seconds":[4.5,5.5],"ease":"環撐開用 expo.out（0.8 秒）；公轉用等速（ease none，約 0.3 弧度／秒）；逐字用 power4.out；重點色塊用略帶過衝的彈性。","beats":"標題下行落定對旁白主張句的重音；色塊橫掃是全段唯一的衝擊點。"},"how":{"code_animation":"1) 用代理物件 t 驅動，onUpdate 對第 i 張卡算角度=−90°+i×45°+t×0.3，x=中心+cos×720×環縮放、y=中心+sin×380×環縮放。2) 深度=sin 角度：scale=1+0.12×深度、zIndex 依深度排、深度為負時加模糊（最多 1.6px）與壓暗。這三項必須用同一個深度值。3) 環縮放 0.62→1（0–0.8 秒），卡片每張晚 0.05 秒淡入。4) 卡內動態在 0.8 秒之後才開始（之前停在第一格，第一格要有底稿不能空白）。5) 標題每字 fromTo：模糊走滿約 1 秒、下沉（字高的 0.22）只佔前三分之一；上行每字錯 0.03 秒、下行 0.07 秒。6) 約 1.67 秒時色塊 scaleX 0→1（transformOrigin 左），同時用 clip-path 把淺色字層與深色字層在色塊前緣切換。7) 標題下方墊一層徑向暗幕。","live_footage":null,"slides_web":"網頁首屏：用 CSS 自訂屬性帶角度、以同一段 animation 驅動橢圓位置與縮放；卡片內容可換成靜態縮圖以省效能。簡報只適合做成影片嵌入。"},"pairs_with":["sc-crane-rise-reveal"],"pairs_hint":["環境鋪底音"],"pitfalls":["卡片不可跟著角度旋轉，文字會歪、環會變成雲霄飛車","不要因為看起來慢就把公轉調快，超過約 0.5 弧度／秒邊緣會頻閃","卡片張數超過 8 要同步加大半徑","環上不要再疊第二個持續動的東西","標題若要淡出只能整行一起，逐字退場會像第二次進場"],"caution":["blur","clip-path"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/opening/orbit-ring-title-open.md；demos/opening/orbit-ring-title-open/"}],"verified":false},
  {"id":"sc-spotlight-hero-card","name":"關燈後聚光鎖定一張主角卡","kind":"opening","media":["code-animation"],"use_when":["整支片只想先立一個主角（一張卡、一個條目、一個模組）","質感優先、節奏可以慢的產品開場"],"avoid_when":["要同時介紹多個項目","節奏快的短片（這個動作弧至少要 3 秒以上）"],"viewer_sees":"頁面像劇場關燈一樣整頁變暗，一束暖色光在頁面上游走幾個點後鎖定其中一張卡。鏡頭從正面推到斜側特寫，卡片浮起懸停，邊緣有一道光沿輪廓跑兩圈（第一圈快而亮、第二圈慢而弱），旁邊浮出兩行說明字。最後卡片貼回原位，畫面靜止一秒。","timing":{"seconds":[5.0,6.0],"ease":"浮起用帶過衝的曲線 cubic-bezier(0.2,1.25,0.3,1)（約 0.33 秒）；懸停用正弦上下 4px；落回約 0.6 秒。整個動作弧從鎖定到落地約 3.6 秒，寧慢勿快。","beats":"鎖定、浮起、光束、落地各對一個音效點；旁白在懸停期間講主角是什麼。"},"how":{"code_animation":"1) 頁面上蓋一層暗色（讓頁面剩約 6–14% 亮度），用 radial-gradient 多段漸層做出柔邊光池；光池位置用時間軸依序移到 3 個中間點（各停約 0.1 秒）再到卡片中心，鎖定時半徑收小。2) 鎖定後把圓形光換成「卡片形狀」的亮區（暗幕上挖一個柔邊的卡形孔），卡片從邊到邊都亮。3) 外層容器 perspective 約 1200，1.3–1.9 秒間 fromTo rotationY 0→34、rotationX 0→8、scale 0.8→2.6，之後鎖死不動。4) 卡片 z 浮起、陰影隨高度變大且方向與光源一致；懸停約 1.9 秒。5) 輪廓光：SVG 圓角矩形設 pathLength=1、dasharray「0.16 1」，dashoffset 跑兩圈（約 0.47 秒與 0.67 秒）。6) 卡片原位留一個同底色的補丁。7) 說明字用腳本裡的句子，畫在暗幕之上。8) 落回後停至少 1 秒。","live_footage":null,"slides_web":"網頁產品頁可簡化成：捲動到該區時其他卡片壓暗、主角卡抬起並跑一圈輪廓光（CSS 變數驅動）。簡報不適用。"},"pairs_with":["sc-crane-rise-reveal"],"pairs_hint":["低沉開燈聲","whoosh","落定短音"],"pitfalls":["用圓形光罩住長方卡片會兩端暗、中間過曝，要改成卡形亮區","光效只給主角一次，不要每張卡都閃","推進後鏡頭不要再有殘餘漂移，呼吸感交給光","特寫下文字糊通常是素材解析度不夠","開場用多卡一起動撐不起第一印象"],"caution":["3d"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/opening/spotlight-hero-card.md；demos/opening/spotlight-hero-card/"}],"verified":false},
  {"id":"sc-stroke-segment-build","name":"斷開的筆畫亂序亮起才成字","kind":"opening","media":["code-animation","slides"],"use_when":["開場要吊胃口，最後一刻才揭曉名稱或一個大數字","要揭曉的是觀眾本來就認得的短詞（4–6 個字母）"],"avoid_when":["自創的生字或很長的詞（沒有「認出來」的瞬間）","一支片已經用過一次","需要第一秒就傳達資訊的片子"],"viewer_sees":"暗色牆面上陸續亮起一段段互不相連的發光筆畫，像霓虹燈啟動時閃幾下再穩住，前六成時間看不出是什麼字。中間有約半秒什麼都不新增。接著最後三段關鍵筆畫分三拍落下，整個字瞬間可讀，所有筆畫同時變到最亮、牆面被照亮，副標升起後靜止。","timing":{"seconds":[5.0,5.5],"ease":"亮起的間隔由疏到密（約 0.3 秒縮到 0.1 秒）；每段啟動是 0.23 秒的閃爍；揭曉用光的湧起（亮度衝到 1.25 再回 1），整體縮放只到 1.02。","beats":"關鍵三段各對一拍，揭曉對重音；屏息那半秒只留低頻聲。"},"how":{"code_animation":"1) 把每個字母拆成 3–4 段 SVG 線段（共約 16 段），兩端留小縫。2) 手排點亮順序：跨字母亂跳，把最能讓人認出字的三段排在最後。3) 0.4–2.4 秒亮前 13 段，每段用一小段 keyframes 式的 opacity 序列（亮、滅、亮、半亮、亮）後停在 0.58；還沒亮的段用 autoAlpha 0（不留淡影）。4) 2.4–2.87 秒不新增。5) 2.87、3.1、3.3 秒亮關鍵三段。6) 3.5 秒全部 opacity 到 1，光暈層衝高再回落，整字 scale 1→1.02；背景亮度依已亮段數比例增加。7) 副標進場後停留約 2 秒，全程可極緩推近 3.5%。","live_footage":null,"slides_web":"簡報：章節揭曉頁可用同樣的分段 SVG 加逐段 animation-delay；網頁不建議（等待太久）。"},"pairs_with":[],"pairs_hint":["電流短音","低頻嗡聲","重擊音"],"pitfalls":["依序點亮就沒有懸念；關鍵筆畫太早出現會提前破梗","抽中段的畫面自問「猜得出來嗎」，猜得出就重排順序","等間隔點亮沒有張力","懸念期太亮，揭曉時就沒有通電的對比","揭曉不要另畫一團光斑，讓字本身的光暈變亮"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/opening/stroke-segment-build.md；demos/opening/stroke-segment-build/"}],"verified":false},
  {"id":"sc-text-as-mask","name":"大字當窗看見內容再衝進去","kind":"opening","media":["code-animation","live-footage","slides","web"],"use_when":["一個關鍵詞或口號要和內容畫面同時出現（開場或章節卡）","想用一個鏡頭從「詞」走進「內容」"],"avoid_when":["字很細或字數多（筆畫就是窗口，太細看不到內容）","內容畫面是淺色、和底色接近","同一支片已有「鏡頭鑽進字裡」的轉場"],"viewer_sees":"淺色畫面上出現一個超粗的大字，字的筆畫裡透出緩慢橫移的深色內容畫面，字本身不動。幾秒後字略縮一下像吸氣，接著越衝越快地放大到溢出畫面，裡面的內容順勢佔滿全螢幕並停住。","timing":{"seconds":[5.0,5.5],"ease":"字內內容橫移用兩端輕緩的曲線（約 2.6 秒移 300px）；吸氣 0.27 秒縮到 0.965；衝入 0.8 秒、放大倍率在對數空間依 t 的 1.8 次方成長（越來越快）。","beats":"吸氣對旁白的停頓，衝入對下一句的開頭；全螢幕後停至少 1 秒。"},"how":{"code_animation":"1) 外層是遮罩層：把字做成 SVG，當作 CSS mask-image；內層是內容畫面。2) 進場：遮罩層 clip-path 從底部往上擦開（約 0.53 秒），scale 1.04→1。3) 0.6–3.2 秒內容層 scale 1.32、x 由 +150 到 −150。4) 3.2–3.47 秒遮罩層 scale 到 0.965。5) 3.47–4.27 秒用代理物件 onUpdate 設遮罩層 scale=s0×(46/s0)^(t^1.8)，transformOrigin 釘在一個實心筆畫的中線上，並同步把該點平移到畫面中央。6) 內容層同時套反向的 scale(1/S) 與反向位移，讓內容不跟著被放大；內容自己再由 1.32 回到 1。7) 放大到筆畫已蓋滿畫面後，淡入一層無遮罩的全螢幕內容當保險。","live_footage":"實拍當字內畫面：先把字做成黑白遮罩圖，用 ffmpeg alphamerge 把影片裁進字形再 overlay 到底色上；衝入段用 zoompan 或改成直接切到全畫面的溶接（xfade）。","slides_web":"CSS：background-clip:text 或 mask-image 讓字透出背景影片或圖片，背景用 background-position 動畫橫移；衝入段用 transform: scale 加 transform-origin。"},"pairs_with":[],"pairs_hint":["章節轉場類條目","吸氣式上揚音接 whoosh"],"pitfalls":["放大的基準點若落在字的空洞裡，放大後看到的是底色","遮罩層與內容層的變形要分開驅動，否則內容跟著被放大幾十倍","倍率不夠，接管時還看得到字邊","保險層太早淡入會疊出一層灰紗","不要給字加描邊，可變字型的重疊輪廓會露出內部線"],"caution":["clip-path"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/opening/text-as-mask.md；demos/opening/text-as-mask/"}],"verified":false},
  {"id":"sc-assemble-then-type-flyin","name":"先搭骨架再填字的頁面","kind":"opening","media":["code-animation","slides","web"],"use_when":["開場要讓一張頁面或海報從空白自己長出來","要講從版型骨架到完成稿的兩個步驟","介紹排版或設計類產品的能力"],"avoid_when":["頁面上的字不是腳本或旁白裡有的話","同一支片已經用了掃描線組裝那一條（兩種解釋順序的方式不混用）","內容很少，只有一兩個區塊，撐不起兩段"],"viewer_sees":"暗底上先有版面參考線，十個沒有字的區塊（導覽列、卡片、分隔線、按鈕、指標塊）從四面八方飛進來扣上位置。停半拍後，文字一個字一個字從遠處翻轉著飛來落定，大標題先到、小標註最後到。全部到位後按鈕通電變成實色、主圖被一條直線擦成完成色，整頁靜止呼吸。","timing":{"seconds":[5.0,6.0],"ease":"骨架用帶過衝的緩出（back.out，約 8% 過衝），讀起來像吸附扣上；文字用急停的緩出（power3.out 或 expo.out），翻著飛來要乾脆落定。","beats":"骨架段 0.2–1.5 秒（每件隔 0.13–0.17 秒起飛、各飛 0.53 秒）、停 0.27 秒、文字段 1.9–4.3 秒、最後留 1.3 秒整頁靜止。旁白在骨架段講「先有架構」，文字段講內容。"},"how":{"code_animation":"1. 把頁面排好最終版位，每個骨架件與每個字各自一個元素；字用 inline-block 留在正常排版流，空格換成不換行空格。2. 骨架件 fromTo：x/y 位移 120–420px、rotation ±7°，duration 0.53、ease back.out(1.4)，逐件位置隔 0.13–0.17 秒。3. 文字在包住它的元素上設 perspective 900px，每個字 fromTo：x ±260、y ±200、z −200 到 −760、rotationX ±170、rotationY ±190、rotation ±120，opacity 0→1，duration 0.53；隨機值用帶種子的函式。4. 區塊內字距間隔＝(收尾時間−起點−0.53)÷字數，夾在 0.012–0.053 秒之間，確保都在 4.3 秒前落完。5. 落定後 clearProps transform。","live_footage":null,"slides_web":"網頁可用同一條時間軸；簡報做不到逐字 3D，退成「骨架區塊逐個飛入、文字整塊淡入」的兩段式，仍保留中間半拍停頓。"},"pairs_with":[],"pairs_hint":["scanline-assemble-flyin（二選一）","輕的落位 click 音效","結尾接一個靜止的全景"],"pitfalls":["骨架段和文字段的動法要不同維度（一個平面位移、一個 3D 翻轉），中間沒有半拍停頓，觀眾讀不出是第二步","小字比大字先落，觀眾會先去讀小字","逐字的 3D 位移只給 x/y 不給深度，就只是平面散入","來源用速度換算的方向模糊；我們只動 transform 與 opacity，改成省略或疊一張預先模糊的副本做 opacity 交叉","換文案後要重看最後一塊是不是還在收尾時間前落完","文字跟著慢漂、呼吸或慢推時，算出來的片會一格一格跳或邊緣微閃（字只畫在整數像素上）：給那個元素加 will-change: transform，或改成短進場後完全靜止；見 code-animation-video 的 references/pitfalls.md〈文字與字型〉「文字進場之後還在一格一格跳」"],"caution":["layout-size","3d","overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"assemble-then-type-flyin（references/shots/effects/assemble-then-type-flyin.md；demos/effects/assemble-then-type-flyin/）"}],"aliases":["assemble-then-type-flyin"],"verified":false},
  {"id":"sc-scanline-assemble-flyin","name":"掃描線掃到哪就組裝到哪","kind":"opening","media":["code-animation","web"],"use_when":["開場要演出頁面被自動生成的過程","介紹自動排版、自動建站這類從空白到成品的能力","要讓組裝的先後順序有一個看得懂的理由"],"avoid_when":["同片已經用了先骨架後填字那一條","頁面區塊少於四個（看不出一塊一塊裝）","頁面是既有的、只是要分析（用掃描標註那一條）"],"viewer_sees":"一開始是一張只有格線和虛線空位的施工圖，每個空位標著要放什麼。一條亮線從上往下等速掃過，掃過的地方底色被刷出來；線到每個空位的下緣時，對應的區塊剛好從畫面外飛到、過頭一點再貼合，四角閃一下咬住。線掃到底時最後一塊剛好裝完，狀態列換成完成，格線退淡，畫面停住。","timing":{"seconds":[4.5,5.5],"ease":"掃描線不加緩動；區塊飛入用約 8% 過衝的 back.out（0.47 秒），像吸附貼合；純緩出會變成滑入。","beats":"5.2 秒：掃描線 0.27–3.07 秒；每塊落位時間＝線越過該空位下緣的時間，提前 0.47 秒起飛，相鄰落位至少隔 0.13 秒；角標 0.1 秒亮、0.3 秒收；最後 1.7 秒靜止。旁白講完「幾秒內生成」時剛好掃完。"},"how":{"code_animation":"1. 先排好成品頁，每個區塊對應一個虛線空位。2. 落位時間用和掃描標註同一條公式算，tween 的位置＝落位時間−0.47。3. 區塊 fromTo：依所在方位從畫面外 260–980px 進來（上面的從上、左欄從左、右邊媒體卡從右、底部從下），rotation ±2–7 度歸零，duration 0.47、ease back.out(1.3)。4. 落位點：空位虛線 opacity 0.13 秒內到 0；四個 L 角（臂長 22px）從外擴 20px 收到 10px。5. 底色刷出：成品底色層放在 overflow hidden 的容器，容器高度用 scaleY（origin top）跟著掃描線。6. 最後格線 opacity 降到 0.3。","live_footage":null,"slides_web":"網頁同程式動畫（可當載入後的進場，但縮短到 2 秒內）；簡報退成區塊依序飛入，不做掃描線。"},"pairs_with":[],"pairs_hint":["assemble-then-type-flyin（二選一）","scanline-annotate-focus（可接在後面）","每塊落位的輕 click 音效與持續的低掃描聲"],"pitfalls":["掃描線比最後一塊早收工或晚很多，掃描帶動組裝的因果就散了","沒有提前起飛，就變成掃過之後才動","位移小於 200px 像抖一下就位；旋轉超過 12 度像翻滾","整圈邊框閃會像除錯框，只用四角","來源的方向模糊我們不補間，省略或用預先模糊副本","空位小標與狀態列的字要來自腳本；示範裡的英文尺寸標註不照搬"],"caution":["svg-stroke","overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"scanline-assemble-flyin（references/shots/effects/scanline-assemble-flyin.md；demos/effects/scanline-assemble-flyin/）"}],"aliases":["scanline-assemble-flyin"],"verified":false},
  {"id":"sc-radial-wave","name":"點陣由中心一圈圈亮","kind":"opening","media":["code-animation","slides","web"],"use_when":["開場或段落開頭要一拍『系統啟動』的感覺","要建立網格、節點分布、涵蓋範圍這類畫面的底","下一拍要在這片底上放內容，需要先鋪好背景"],"avoid_when":["亮色背景（靠亮度變化，白底幾乎看不見）","需要乾淨靜止的結尾或循環（照原參數最後一格中心還在亮）","畫面已經有很多元素，這片點陣只會變成雜訊"],"viewer_sees":"暗底上一整片排好的小圓點原本很暗。中心的點先亮起並鼓大一下，亮度像水波往外推到四周，掃過之後所有點保持亮著。停一口氣後，第二道更亮、帶光暈的脈衝從最外圈反方向收回中心，過了不留痕跡。","timing":{"seconds":[3.5,4.0],"ease":"每個點自己用 power3.out（outCubic）亮起；鼓大是在行程正中間鼓到 1.5 倍再回 1，不是落定時才彈","beats":"第一波：每點起點依離中心的距離延後，最外圈晚 1.3 秒，單點行程 0.68 秒。第二波：2.36 秒起由外往內，單點 0.57 秒。第一波起點可對音樂的重拍或開場音"},"how":{"code_animation":"17×9 共 153 個點用百分比定位。先算每點到中心的距離並除以最大距離得到 0–1 的值 d。第一波：起點 d×1.33 秒，0.68 秒內 opacity 0.25→0.75，scale 1→1.5→1（用兩段補間，或一個代理值配 onUpdate 算 1+0.5×sin）。第二波：起點 2.36+(1-d)×0.95 秒，0.57 秒內 scale 多 0.8、opacity 多 0.25 再回來，峰值時換成亮色並加光暈（光暈用預先做好的發光副本淡入淡出）。\n```js\ndots.forEach(el=>{const d=+el.dataset.d, t1=d*1.33, t2=2.36+(1-d)*.95;\n  tl.fromTo(el,{opacity:.25,scale:1},{duration:.34,ease:'power2.out',opacity:.75,scale:1.5},t1);\n  tl.to(el,{duration:.34,ease:'power2.in',scale:1},t1+.34);\n  tl.to(el,{duration:.28,ease:'sine.inOut',repeat:1,yoyo:true,opacity:1,scale:1.8},t2);});\n```\nGSAP 也可用 stagger 的 grid 與 from:'center' 取代手算距離。要乾淨收尾就把第二波整體提前，確定中心點在片尾前走完。","live_footage":"可算成透明或暗底的獨立片段，當實拍段落之間的過場底圖或疊在暗背景上；不直接對實拍畫面做。","slides_web":"網頁：每點設 CSS 變數 --d，animation-delay: calc(var(--d) * 1.33s)，keyframes 做 scale 與 opacity。簡報適合嵌入算好的影片當章節頁背景。"},"pairs_with":["sc-value-stagger-gradient","sc-wall-reveal-moves"],"pairs_hint":["一聲由低到高的啟動音"],"pitfalls":["欄數少於 8 時距離分級太粗，波會變成三四圈同心環在跳","延後係數太大，最外圈要等到過半才亮；單點行程太長則全場幾乎同時亮、沒有擴散感","兩波之間要留空檔，第二波太早會和第一波尾巴糊成亂閃","要從角落或某個節點起波時，最大距離要跟著重算，否則最遠的點永遠不亮","沒亮的點也要留一點存在感（約 0.25 不透明度），不然波前以外一片黑、看不出規模","點的顏色照個人風格設定，但背景必須夠暗"],"caution":["loop"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"radial-wave（references/shots/ui-entrance/radial-wave.md；demos/ui-entrance/radial-wave/）"}],"aliases":["radial-wave"],"verified":"2026-12-30","verified_how":["code_animation"],"verify_note":"原寫法從 scale 0 起跳，亮起前看不到點、第 0 格是空的，和「原本很暗的點陣」不符；改成從 1 起跳後一致。"},
  {"id":"lm-galaxy-collapse-rocket","name":"星系塌成一點後火箭升空","kind":"opening","media":["code-animation"],"use_when":["發表會式的開場或收尾，要有「從混亂到啟動」的儀式感","主題是啟動、上線、出發"],"avoid_when":["教學或說明片（太戲劇化）","片長不到三十秒卻要用掉十一秒"],"viewer_sees":"一行字浮在旋轉的星系上方。星系向內塌縮成一顆白色星芒，星芒縮成一點、畫面閃一下。五道光環由遠而近衝過鏡頭。太空安靜下來，地平線從下方升起，一枚火箭沿著自己拉出的弧形尾跡往上飛出畫面，旁邊出現結尾標題、副標和按鈕。","timing":{"seconds":[10,12],"ease":"粒子與火箭走等速時鐘（ease none）；星芒 expo.out 0.45 秒再 power3.in 0.3 秒；光環 power3.in 0.75 秒；地平線 expo.out 1.2 秒","beats":"閃光對音樂的重擊；火箭升空對旋律上行"},"how":{"code_animation":"星系、星點、穿梭光條都畫在 Canvas 上，寫成 sky(t) 純函式（帶種子的亂數決定每顆粒子的初始位置），由 tl.fromTo(clock,{t:0},{duration:DUR,ease:'none',onUpdate,t:DUR}) 驅動，建構時先畫第 0 格。閃光：全幅白層 opacity 到 0.6 用 0.06 秒、0.35 秒退掉。光環：scale 0.08→0.6→5.5 並淡出，五道錯開。火箭沿 SVG 路徑用 getPointAtLength 走，尾跡用同一進度的 strokeDashoffset。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":null},"pairs_with":["lm-portal-tunnel-verbs","sc-blur-slide"],"pairs_hint":["重擊與上升音效"],"pitfalls":["粒子位置一定用帶種子的函式；Math.random() 會讓每次算圖不同","閃光亮度不超過 0.6、時間極短，避免刺眼"],"caution":["svg-stroke"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-flow-galaxy-collapses-black（Galaxy Collapse to Rocket）"}],"verified":false},
  {"id":"lm-question-over-montage-counter","name":"一句提問壓在快切蒙太奇上","kind":"opening","media":["code-animation","live-footage"],"use_when":["開場用一個問題加一串可能性勾起興趣（你會拿它做什麼？）","有十幾張能代表不同用途的畫面"],"avoid_when":["畫面素材少於八張","每張都需要解說"],"viewer_sees":"一個圓角畫框從一條橫線撐開。上方的問句一個詞一個詞從固定的下緣後面升起，升上來就不再動。畫框裡開始硬切蒙太奇：每張停不到半秒並極慢推近，角落的計數（03 / 15）和進度格跟著跳，每張有一行打字出現的標籤，多數切點閃兩格的方塊雜訊。最後一張停住，偵測框一個個扣上去並擦出標籤。","timing":{"seconds":[7,8],"ease":"畫框 expo.inOut 0.9 秒；詞 expo.out 0.55 秒；每張圖 ease none 推近到 1.07；偵測框 expo.out 0.35 秒","beats":"每個切點對音樂的拍或半拍；最後一張停住對旁白進來"},"how":{"code_animation":"畫框 clipPath inset(50% 0 50% 0 round 28px)→inset(0)。詞放在 overflow:hidden 的行裡 yPercent:110→0。每張圖在自己的時間用可見性切換（時間 ≥0.05），同時 tl.fromTo(img,{scale:1},{duration:停留時間,ease:'none',scale:1.07})，transformOrigin 用帶種子的亂數決定。計數用 tl.set 改 textContent。雜訊方塊顯示 2–4 格後隱藏。","live_footage":"實拍素材版：ffmpeg concat 硬切各段（每段 0.3–0.5 秒），計數與問句算成透明層 overlay。","slides_web":null},"pairs_with":["lm-moodboards-hardcut-snap"],"pairs_hint":["快切節拍音效"],"pitfalls":["問句和計數的位置全程固定，動的只有畫框裡面","雜訊方塊最多 4 格，久了像壞掉"],"caution":["clip-path"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-grid-what-will-you（Question over Montage）"}],"verified":false},
  {"id":"lm-odometer-name-handoff","name":"名稱像里程表滾成新名字","kind":"opening","media":["code-animation","slides"],"use_when":["改名、改版、系列的下一代：從舊名字交棒到新名字","同一個位置要依序出現兩三個名稱"],"avoid_when":["只有一個名稱","名稱長度差太多（滾動時寬度變化會很大）"],"viewer_sees":"一個標誌和名稱先落定。名稱的每個字母各自在一個小窗裡往上滾，由左到右依序滾成第二個名稱，滾動中帶一點模糊；標誌同時轉一圈。再滾一次變成最終名稱，舊標誌加速轉小消失，新徽章彈出來。一條底線從左掃到右，整組往上讓位，標語逐詞出現，按鈕到位並掃過一道光。","timing":{"seconds":[7,8],"ease":"每個字母 expo.inOut 0.62 秒，由左到右錯開；標誌轉一圈 expo.inOut 1.1 秒；新徽章 back.out(1.8) 1.0 秒","beats":"每次換名對旁白唸出那個名稱"},"how":{"code_animation":"每個字母位置一個 overflow:hidden 的格子，裡面直排這個位置在每個名稱中的字母。換名：tl.to(stack,{duration:0.62,ease:'expo.inOut',y:-格高*k},t+位置*小間隔)，格子寬度同時補間到新字母的寬度（這裡動到 width；字母少可接受，或改用等寬字型避免）。滾動中 blur 0→10→0 可省略。底線 scaleX 0→1（0.8 秒 expo.inOut）。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":"簡報標題頁：同樣的直排格子用 CSS transition:transform 0.6s 逐按滾動。"},"pairs_with":["cm-cards-accumulate-counter","sc-blur-slide"],"pitfalls":["中文名稱每個字等寬，做起來比英文簡單，但字數不同時要補空格對齊","只做交棒，不把別家品牌的標誌或名稱放進去滾"],"caution":["blur","layout-size"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-type-opening-identity-handoff（Odometer Name Handoff）"}],"verified":false},
  {"id":"lm-portal-tunnel-verbs","name":"小窗開成隧道飛過三個詞","kind":"opening","media":["code-animation","live-footage"],"use_when":["開場要用三個動詞帶出產品能做的三件事","有三段有前進感的背景素材"],"avoid_when":["找不到合適的背景影片","調性安靜的教學片"],"viewer_sees":"畫面中央一個小圓角窗，裡面是發光的隧道影像。小窗往四邊撐開成滿版，像鏡頭穿了進去。第一個動詞從略大又模糊的狀態減速落定，底下的進度段跟著填滿，然後縮小淡出；一個圓從中心擴開換成第二段隧道，第二個動詞進來；再一次到第三個。之後整個畫面收成中央一個小圓，變成一顆光球升到上方，名稱從中間往兩邊逐字出現，標籤和整合項目從畫面邊緣飛進來。","timing":{"seconds":[9,10],"ease":"小窗撐開 expo.inOut 0.95 秒；動詞 expo.out 0.75 秒（scale 1.6→1）、離場 power3.in 0.35 秒；圓形換景 expo.inOut 0.7 秒；收合 expo.inOut 0.9 秒","beats":"每個動詞對一拍或旁白的一個詞；三段各約 1.5 秒"},"how":{"code_animation":"小窗：clipPath 從 inset（上下各 394px、左右各 700px、圓角 28px）展開到 inset(0)。背景影像全程 scale 1→1.14（ease none）。換景：下一段 clipPath circle(0 at 中心)→circle(1200px)。進度段 scaleX 0→1，時長等於該動詞停留時間（ease none）。收合：clipPath 回到 circle(80px) 後淡出，同位置的光球 scale 1.6→0.42→0.18 並上移。名稱 stagger:{each:0.035,from:'center'}。","live_footage":"背景用實拍或素材庫的 B-roll（先從自己的素材庫挑）；動詞字層算成透明片段 overlay，換景用 xfade 的 circleopen。","slides_web":null},"pairs_with":["lm-galaxy-collapse-rocket","sc-blur-slide"],"pairs_hint":["穿梭音效"],"pitfalls":["三個動詞必須是腳本裡的詞","影片當背景時，移動與縮放做在外層容器，不直接動 video 元素"],"caution":["clip-path"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-ui-warp-tunnel-verbs（Portal Tunnel Verbs）"}],"verified":false},
  {"id":"pattern-assembled-in","name":"零件各自到位拼起來","kind":"opening","media":["code-animation","slides","web"],"use_when":["標誌、圖示、資料圖表的組成要被看見"],"avoid_when":["零件超過十來個（太亂）"],"viewer_sees":"幾個零件從不同位置依序飛到定位，最後合成一個完整的圖。","timing":{"seconds":[0.3,0.6],"ease":"減速，最後一件可帶一點回彈","beats":"最後一件到位對在重音"},"how":{"code_animation":"每個零件一個 fromTo，起點各自不同，stagger 0.05–0.1 秒，整組 0.3–0.6 秒（影片可到 1.0–1.2 秒）；零件到齊後整體停住至少 1 秒。","live_footage":null,"slides_web":"SVG 各部件各自 transition，延遲遞增；簡報用多個物件依序進場。"},"pairs_with":["pr-stagger-budget","pr-staging-one-focus"],"pairs_hint":["卡進定位的短音"],"pitfalls":["零件來自四面八方又同時到，看不清楚","到齊後沒有停留"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/entrance-exit.md〈4. Assembled Entrance〉"}],"verified":"2027-01-01","verified_how":["code_animation"]}
 ]
}
AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_OPENING_JSON_78CACC5F30

# motion-craft/assets/catalog/outro.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/outro.json")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/outro.json" <<'AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_OUTRO_JSON_AAA269F00E'
{
 "kind": "outro",
 "count": 11,
 "entries": [
  {"id":"sc-grain-dissolve","name":"整句化成顆粒再凝成短名稱","kind":"outro","media":["code-animation","slides"],"use_when":["結尾要把一句話濃縮成一個詞（例如上線宣告）","需要一個約兩秒、能對上音樂重音的短促收尾"],"avoid_when":["句子和短名稱指的不是同一件事","短名稱很長（超過約 6 個字元要縮字級）","片子需要拉長這段（濾鏡在某些瀏覽器很吃效能）"],"viewer_sees":"一行字先乾淨地停一下，接著整行抖成沸騰的顆粒，周圍浮出一個斜紋選取框。顆粒最亂的時候選取框消失、字換成更大更粗的短名稱，然後顆粒迅速凝固成清楚的字並帶一點光暈，定住。","timing":{"seconds":[1.8,2.5],"ease":"打散用 power3.out（約 0.3 秒）；換字用 power2.inOut 且必須落在最亂的時段；凝固約 0.44 秒；光暈在凝聚時衝高、之後回落但不歸零。","beats":"凝聚衝高的那一刻對音樂重音或旁白念出名稱。"},"how":{"code_animation":"1) 兩行文字共用一個 SVG 濾鏡：feTurbulence（fractalNoise）接 feDisplacementMap 接 feGaussianBlur。2) 用代理物件 onUpdate 設屬性：位移強度 0→52（0.26–0.56 秒）、頻率 0.9→1.3、模糊 0→1.1px。3) 噪聲種子每格換一個（seed=floor(秒×23)），由時間算出，結果可重現。4) 1.2–1.42 秒長句 opacity 1→0、短名稱 0→1。5) 1.36–1.8 秒把位移與模糊拉回 0。6) 選取框隨打散淡入，1.1–1.28 秒淡出（一定早於換字完成）。7) 以原生解析度算圖，顆粒才細。這是最後一個場景時直接停在定格。","live_footage":null,"slides_web":"簡報或網頁：可用同樣的 SVG 濾鏡，以 JS 驅動屬性；純 CSS 做不到換種子。Safari 上效能差，時間不要拉長。"},"pairs_with":["sc-logo-shrink-wordmark-lockup"],"pairs_hint":["重擊音"],"pitfalls":["開頭那一小段乾淨停留不能砍，否則沒有對比","位移強度太高會散到認不出輪廓","種子換得太慢會看出噪聲重複","選取框留到凝固後語意會相反","兩行字都必須是腳本裡有的話"],"caution":["blur","svg-stroke"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/outro/grain-dissolve.md；demos/outro/grain-dissolve/"}],"verified":false},
  {"id":"sc-logo-shrink-wordmark-lockup","name":"滿版圖形收束成標誌加名稱","kind":"outro","media":["code-animation","live-footage","slides","web"],"use_when":["片尾要從動態畫面收成「標誌＋名稱＋一句標語」的標準排列","需要一個沉穩的落定，作為最後一個鏡頭"],"avoid_when":["沒有標誌、只有文字名稱（改用文字落版條目）","片尾還要接其他內容（這個設計沒有循環或回位）"],"viewer_sees":"滿版的大圓環快速縮到畫面中央變成小小的實心圖形，到位時脹一下再回穩，同時換成正式標誌。標誌往左移讓出位置，名稱的字母由左到右一個個滑入，最後標語整行淡入。","timing":{"seconds":[4.0,4.5],"ease":"收束用 power2.inOut（約 1.1 秒，scale 5.4→1），到位加 6% 的一次脹縮；讓位用 power2.inOut；字母用 power3.out；標語整行淡入不逐字。","beats":"脹縮那一下對重音；字母滑入對旁白念名稱；標語晚半秒出現。"},"how":{"code_animation":"1) 圖形 fromTo scale 5.4→1（0.1–1.2 秒），裝飾光層同時淡出、描邊轉成單色。2) 1.15–1.63 秒加一個 scale 1→1.06→1 的小脹縮。3) 1.05–1.4 秒把演出用圖形交叉淡成正式標誌；旋轉只加在內層演出圖形，標誌所在的外層只縮放。4) 1.5–2.07 秒整個標誌 x 往左移（位移=整組寬的一半減半個標誌寬）。5) 名稱逐字 fromTo x 8→0、opacity 0→1，每字 0.44 秒，間隔=約 1.06 秒÷字數。6) 3.17–3.7 秒標語整行 autoAlpha 淡入。7) 之後定住。","live_footage":"實拍片尾：把這段算成透明底影片用 ffmpeg overlay 疊在最後一個鏡頭的定格或暗化畫面上，或作為獨立片尾卡接在後面。","slides_web":"CSS：標誌 transform 縮放加位移，名稱逐字 animation-delay；網頁載入畫面也可用，但要縮短到 2 秒內。"},"pairs_with":["sc-grain-dissolve","sc-ui-to-brand-morph"],"pairs_hint":["落定短音"],"pitfalls":["去掉到位的脹縮會像硬生生凍住，超過 10% 又像果凍","圖形的變色與修補要在到位前完成","左移量和名稱寬度連動，換字型或字級要重量","讓位與第一個字母之間不要留空檔","標誌不要跟著演出圖形一起旋轉"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/outro/logo-shrink-wordmark-lockup.md；demos/outro/logo-shrink-wordmark-lockup/"}],"verified":"2027-01-01","verified_how":["code_animation"]},
  {"id":"sc-neon-triple-marquee","name":"三行大字反向橫滾輪流亮起","kind":"outro","media":["code-animation","slides","web"],"use_when":["片尾要把三個主題詞再複誦一次","只有音樂、沒有旁白的鋪陳段"],"avoid_when":["主題詞不是三個或其中有長句","有旁白正在講新資訊（持續流動的字會分心）","當作全片最高潮的終鏡（它是終鏡前的餘韻）"],"viewer_sees":"一面斜著拍的深色牆上排滿三行空心大字，上下兩行往同一方向、中間一行反方向等速橫滾。開場三行依序像燈管點火一樣閃幾下亮起；之後任何時刻只有一行最亮，另外兩行只剩暗暗的輪廓，亮的那一行每半秒左右換一次。結尾由上到下一行行斷電，剩下暗輪廓。","timing":{"seconds":[4.0,5.0],"ease":"橫滾用等速（ease none）；輪流亮的週期約 1.4 秒、每行約 0.47 秒並和下一行重疊 0.07 秒；點亮前兩格有閃爍。","beats":"換行點亮可對音樂拍點（約 128 BPM 的每拍一次）；沒有旁白。"},"how":{"code_animation":"1) 每行把詞重複排成一條，寬度留足（畫面寬÷單位寬再加 3 份）；用等速 tween 把 x 移動整數個單位寬，視覺上無縫（repeat 用有限次數，依片長算）。2) 上下行每秒約 270px、中行反向每秒約 330px。3) 字用透明填色加描邊；每行三層：常亮的暗輪廓（opacity 0.3）、通電的彩色描邊、細的亮芯。4) 用時間軸為三行排輪流的 opacity 序列，保證永遠一亮兩暗、不出現全暗。5) 亮度同時驅動牆面上的同色柔光層。6) 外層 perspective 約 1700，rotationY −17→−9、scale 1→1.05 緩慢變化。7) 開頭三行各晚 0.17 秒點火；結尾 4.1 秒起每行晚 0.2 秒閃兩下熄滅。","live_footage":null,"slides_web":"網頁：頁尾或區塊分隔可用 CSS 等速橫移的三行字（網頁的無限循環在此可用），輪流亮用錯開的 animation-delay；簡報嵌影片。"},"pairs_with":["sc-outro-group-photo-launch"],"pairs_hint":["音樂段"],"pitfalls":["三行全亮就失去輪唱，會像招牌故障","只調透明度不調光暈，看不出通電","滾太快只見光帶讀不到字","斜拍角度超過約 25° 遠端的字擠成一團","多層光暈在 3D 斜面上算圖較慢；顏色與字型照個人風格，不照來源"],"caution":["3d"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/outro/neon-triple-marquee.md；demos/outro/neon-triple-marquee/"}],"verified":"2027-01-01","verified_how":["code_animation"]},
  {"id":"sc-outro-group-photo-launch","name":"片中元素飛回圍著名稱合影","kind":"outro","media":["code-animation"],"use_when":["多功能內容的收尾，要讓觀眾記得「這些都屬於同一個東西」","片尾需要全片最高的能量"],"avoid_when":["片子只講一件事（改用減法式收尾）","同一支片已有另一種片尾收法","沉靜、個人口吻的影片"],"viewer_sees":"片中出現過的九個畫面元素從四面八方帶著旋轉飛進來，一個接一個落在畫面四周並壓實。接著它們一起略為變淡退後，名稱在中央逐字壓印登場，下方長出一條細線。整個畫面像攝影機降到定位一樣微微擺正，背景變糊，帶著少量上飄的光點，最後靜止一秒。","timing":{"seconds":[4.5,5.0],"ease":"飛入用真的會過衝的曲線 cubic-bezier(0.34,1.4,0.44,1)（接近 back.out，每個 0.4 秒）；鏡頭落位約 1.3 秒；名稱逐字 0.27 秒。","beats":"元素飛入配上揚音，名稱壓印對全片最重的一個重音，細線長出對一個亮音；之後不再加字幕說明。"},"how":{"code_animation":"1) 選 9 個片中出現過的元素（每個講過的功能至少一個），第一個 0.13 秒起、之後每 0.1 秒一個；fromTo 從偏移 360–500px、旋轉為落定角度的兩倍、scale 1.12 到定位（落定角度在 ±5° 內）。2) 落地後 0.3–0.53 秒把陰影收緊並輕壓 1.5%。3) 1.4–1.67 秒全部元素 opacity 降 12%。4) 名稱逐字（每字晚 0.06 秒）用縮放加由糊變清的壓印；細線 1.93–2.33 秒 scaleX 長出。5) 外層 perspective 約 1400，前 1.33 秒 rotationX 4→0、scale 1.06→1，之後極緩推近 3.5%。6) 氛圍：一道光帶掃過、名稱後方一團柔光、約 20 顆光點上飄，全部參數由索引算出（不用亂數）。7) 背景在 0.8 秒內變糊。8) 名稱落定後停 1 秒。","live_footage":null,"slides_web":null},"pairs_with":["sc-neon-triple-marquee"],"pairs_hint":["上揚音效","重擊音","亮音"],"pitfalls":["每個講過的功能都要有代表元素，缺了觀眾會察覺","名稱登場時配角要讓位，否則壓不住九個元素","落地要有真正的過衝，曲線第二個控制點的 y 要大於 1","先有「四方飛入合影」的結構再加氛圍，不要先堆特效","片尾的標語與名稱下方的字不要是同一句"],"caution":["3d"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/outro/outro-group-photo-launch.md；demos/outro/outro-group-photo-launch/"}],"verified":false},
  {"id":"sc-ui-strip-away-outro","name":"按下後介面散去只留按鈕","kind":"outro","media":["code-animation","web"],"use_when":["收尾的語意是「發布、完成」，想說按一下之後複雜的事都消失","單一動作的產品或流程示範片尾"],"avoid_when":["觸發的動作只是儲存或一般確認（撐不起這個排場）","多功能總覽型的片子（改用合影式收尾）"],"viewer_sees":"游標移到按鈕並按下。接著整個介面從外圍往中心一層層加速散開、變糊並消失，背景轉成深色。只剩那顆按鈕滑到畫面中央並放大、周圍的光暈變強，然後按鈕淡出，名稱在深色畫面上出現並停住。","timing":{"seconds":[4.5,5.0],"ease":"每層離開用加速曲線（power2.in，0.47 秒）；按鈕移動用 power3.inOut（0.6 秒）；名稱用柔和的彈性落定。","beats":"按下對一個點擊音；散去期間音樂漸收；名稱出現後停至少 1 秒。"},"how":{"code_animation":"1) 把介面切成 6 個語意完整的區塊（側欄、屬性面板、內容卡、工具列兩端、畫布底、工具列中段），由外到內。2) 約 1.13 秒按下（按鈕 scale 短暫壓縮）；游標在 0.33 秒內淡出。3) 按下後 0.13 秒起每 0.13 秒走一層：各自朝畫面外位移 50–140px（方向不同）、opacity 到 0、模糊 0→7px。4) 內容卡再各錯開 0.1 秒、左右交替。5) 背景約在按下後 0.67 秒起轉深。6) 按鈕 zIndex 最高，位置移到中央、scale 到 1.5、光暈加大；按下後約 1.73 秒起 0.4 秒淡出。7) 按下後約 2.07 秒名稱 fromTo scale 0.86→1、opacity 0→1。這是最後一個場景，所以可以做退場。","live_footage":null,"slides_web":"網頁：表單送出成功後的畫面可用同樣的順序（周邊區塊依序淡出位移，主按鈕移到中央再換成完成訊息），時間壓到 1.5 秒內並尊重減少動態偏好。"},"pairs_with":["sc-logo-shrink-wordmark-lockup","sc-ui-to-brand-morph"],"pairs_hint":["點擊音"],"pitfalls":["全部同時消失會像斷電；層間隔太長又像慢慢拆房子","中心先空會像故障，按鈕所在的那層要最後走","只淡出不位移只像調透明度","按鈕不移到中央就像漏刪的殘留","不要照像素區域切層，錯開時會露出不合理的殘缺"],"caution":["blur"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/outro/ui-strip-away-outro.md；demos/outro/ui-strip-away-outro/"}],"verified":false},
  {"id":"sc-ui-to-brand-morph","name":"介面元件自己變成標誌","kind":"outro","media":["code-animation","slides","web"],"use_when":["片中反覆出現的一個圖示或輸入框，收尾時想說「你剛剛用的就是它」","標誌可以拆成三四個簡單幾何塊，或和圖示形狀差很大需要一個翻身"],"avoid_when":["標誌很複雜、拆不成少數幾塊","同一支片已用合影式或減法式收尾","變形途中還想疊其他動畫"],"viewer_sees":"做法一：圖示先左右晃幾下蓄力，沿垂直軸越翻越快壓成一條直線，從直線撐開時已經是標誌，接著標誌左移、名稱逐字由大由糊落定。做法二：按下送出後文字飛走，輸入框被標誌的顏色灌滿並收成一根直條，另外幾塊零件依序從畫面外落進預先畫出的虛線位置，拼成標誌，再讓位給名稱。","timing":{"seconds":[4.3,5.6],"ease":"翻扁用加速（power3.in，0.4 秒）；撐開與落位用帶過衝的彈性（back.out 或 elastic 輕度）；矩形變形的五個量必須共用同一條曲線。","beats":"翻扁一聲、撐開落定一聲；零件每塊落位一聲；名稱段保持安靜。"},"how":{"code_animation":"做法一：1) 0.4–1.13 秒 rotation 依序 −12、+14、−18、0（transformOrigin 在底部）。2) 1.13–1.53 秒 scaleX 1→0.04，後面跟兩層較淡較糊的殘影。3) 在最薄的那一格用 set 把圖示換成標誌，再 scaleX 0.04→1（back.out）；標誌的第二個部件晚 0.23 秒進。4) 2.13–2.73 秒標誌左移，名稱逐字 fromTo scale 1.9→1、模糊 14px→0，每字 0.4 秒、錯開約 0.09 秒，基準點在基線。做法二：1) 文字 0.37 秒加速飛出。2) 顏色用 clip-path 圓形從按鈕位置擴開（不用透明度）。3) 用一個代理進度同時算 x、y、寬（以 scaleX 表現）、高、圓角。4) 零件每 0.47 秒一塊，落下前 0.33 秒先淡入虛線框，落定後 0.47 秒淡掉。5) 拼齊後換成單一路徑的標誌以免拼縫。","live_footage":null,"slides_web":"簡報：最後一頁可用做法一（圖示翻轉換成標誌），用 CSS rotateY 或 scaleX 在最薄時切換內容；網頁的送出成功動畫可用做法二的簡化版。"},"pairs_with":["sc-logo-shrink-wordmark-lockup"],"pairs_hint":["短促刷聲","落定短音"],"pitfalls":["替換一定要在最薄的那一格做，早了會看到兩個圖疊在一起","晃動幅度要遞增才像蓄力","顏色用透明度漸變會經過一段發灰","零件同時落下像下雨，沒有預示位置則像隨機掉落","零件超過四塊就像粒子不像拼裝；落定後整段完全不動會像當掉，可極緩推近 2%"],"caution":["blur","clip-path","overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/outro/ui-to-brand-morph.md；demos/outro/ui-to-brand-morph/"}],"verified":false},
  {"id":"lm-cursor-click-cta-collapse","name":"游標按下按鈕收成品牌","kind":"outro","media":["code-animation","web"],"use_when":["片尾要觀眾去做一件事（報名、下載、開始）","想把「按下去」這個動作演出來"],"avoid_when":["片子沒有明確的行動呼籲","按鈕文字不是腳本裡的話"],"viewer_sees":"一顆大按鈕從模糊中綻開，表面掃過一道光。超大的游標從左下角飛來、越飛越小，停在按鈕上按下：按鈕縮一下、漣漪擴開、四角框線扣上、按鈕文字換成確認字樣。接著整個畫面加速縮向按鈕，一個圓從那裡擴開蓋滿全畫面，圓裡的標誌由大轉小落定，名稱擦出，底下一行小字升起。","timing":{"seconds":[6,8],"ease":"游標 expo.out 1.05 秒（scale 3.2→1）；收合 power3.in 0.5 秒；圓形擴開 expo.in 0.6 秒；標誌 expo.out 1.4 秒","beats":"按下對音樂的重拍；圓形蓋滿對下一拍"},"how":{"code_animation":"按鈕 0.55 秒 scale 0.6→1。游標 tl.fromTo(cursor,{rotation:-8,scale:3.2,x:-900,y:420},{duration:1.05,ease:'expo.out',rotation:0,scale:1,x:0,y:0},0.95)。2.05 秒點擊照 lm-kit-cursor-press。2.95 秒 tl.to([場景,游標],{duration:0.5,ease:'power3.in',transformOrigin:按鈕中心,opacity:0,scale:0.74})；3.05 秒品牌底板 clipPath circle(0)→circle(蓋滿)，圓心在按鈕。3.5 秒標誌 scale 1.9→1、rotation -12→0；名稱遮罩擦出 0.9 秒；之後 lm-kit-slow-push-hold。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":"網頁 hero 的主要按鈕可借用按下回饋（縮放＋漣漪），不做整頁收合。"},"pairs_with":["lm-cursor-press","lm-slow-push-hold"],"pairs_hint":["點擊與上升音效"],"pitfalls":["圓形擴開的圓心要和按鈕中心一致，否則像兩個不相干的動作","按鈕與品牌顏色照個人風格設定"],"caution":["clip-path"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-cta-approach-call-action（Cursor Click to Brand Lockup）"}],"verified":false},
  {"id":"lm-brush-wipe-finale","name":"毛邊筆刷把上一幕刷掉","kind":"outro","media":["code-animation","live-footage"],"use_when":["從實拍或上一段內容轉進片尾字卡，想要手作感","品牌或主題本身和繪畫、手寫、創作有關"],"avoid_when":["整支片是冷靜的資訊風格","已經用了別的強烈轉場當主要性格"],"viewer_sees":"上一段畫面還在緩慢推近，一道邊緣參差不齊的筆刷由右往左刷過，刷過的地方露出淡淡的畫布底。名稱一個字母一個字母像被畫出來，兩道筆觸從左到右刷出標語和網址，最後一個小吉祥物從字後面彈出來、晃兩下、跳一下，畫面停住。","timing":{"seconds":[7,9],"ease":"筆刷 expo.inOut 1.0 秒；字母 power2.out 0.42 秒逐一；筆觸 expo.inOut 0.6–0.7 秒；吉祥物 back.out(3) 0.55 秒","beats":"筆刷刷完對音樂換段；吉祥物彈出對一個輕拍"},"how":{"code_animation":"筆刷邊緣是用固定種子的雜訊算出來的一條參差邊線，由代理物件驅動：tl.fromTo(brush,{e:右外},{duration:1.0,ease:'expo.inOut',e:左外,onUpdate:畫出多邊形 clip-path},1.35)，上一幕只保留邊線左側。字母各自 clipPath 由左擦出＋y:18、rotation:-3 回正。筆觸與文字一起用 clip-path inset 擦出。吉祥物 y:90、scale 0.4 彈入，之後兩次小擺動與一次 bounce.out 跳躍，全部寫死在時間軸上。","live_footage":"把筆刷段算成帶透明的片段疊在實拍尾端：ffmpeg overlay，筆刷後的畫布與字卡是另一段，用 xfade 的 wipeleft 近似也可以（沒有毛邊）。","slides_web":null},"pairs_with":["lm-slow-push-hold"],"pairs_hint":["筆刷刷過音效"],"pitfalls":["參差邊要用帶種子的函式，不能用沒種子的隨機","吉祥物是選用，沒有就省略，不拿 emoji 代替"],"caution":["clip-path"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-cta-brush-wipe-sunset（Brush Wipe Finale）"}],"verified":false},
  {"id":"lm-pullback-gallery-cta","name":"一張照片拉遠成作品牆","kind":"outro","media":["code-animation","slides"],"use_when":["片尾要展示「有很多作品／案例」再帶出行動呼籲","開場用一張滿版照片吸住目光"],"avoid_when":["手上沒有十幾張品質一致的圖","圖片不是自己的或沒有授權"],"viewer_sees":"一開始畫面被一張照片佔滿。鏡頭快速拉遠，照片變成 5×3 牆面的正中間那一格，其他十四張從四周飛進各自的位置。一道亮波由一側掃過整面牆。牆面微微變暗退後，一張行動呼籲卡片升起，標題逐詞出現，兩顆按鈕依序到位，主按鈕掃過一道光。","timing":{"seconds":[7,8],"ease":"拉遠 power4.inOut 2.4 秒（scale 7.6→1）；各格 expo.out 1.3 秒，離中心越遠越晚到；卡片 expo.out 0.9 秒","beats":"拉遠結束對音樂的落點；卡片升起對標語旁白"},"how":{"code_animation":"整面牆一個容器，transformOrigin 設在畫面中心：tl.fromTo(board,{scale:7.6},{duration:2.4,ease:'power4.inOut',scale:1},0.1)，中間那格 borderRadius 0→20。其他格 tl.fromTo(el,{opacity:0,rotation:小角度,x:dx*0.5k,y:dy*0.5k},{duration:1.3,ease:'expo.out',opacity:1,rotation:0,x:0,y:0},1.15+距離/900*0.45)。亮波：依位置錯開的 scale 1→1.05→1。3.7 秒壓暗層淡入，卡片 y:60、scale 0.94 升起；逐詞進場照 lm-kit-words-rise-in。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":"簡報結尾頁：作品格用 CSS grid，卡片在上；動畫只保留卡片升起與按鈕錯開。"},"pairs_with":["sc-blur-slide","lm-tilted-wall-dive-match-cut"],"pitfalls":["中間那格必須精確落在畫面中心，拉遠才不會歪","十五張圖的色調要接近，否則牆面很亂"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-cta-camera-pulls-back（Gallery Pullback CTA）"}],"verified":false},
  {"id":"lm-tasks-done-to-wordmark","name":"任務逐項打勾後收成品牌字","kind":"outro","media":["code-animation"],"use_when":["產品是「幫你把事做完」的工具，片尾先給成果再給品牌","要在九秒內交代：做了什麼、一句主張、品牌"],"avoid_when":["沒有具體的任務清單可列","片尾只想安靜收掉"],"viewer_sees":"一張畫面卡和一欄任務清單出現，任務一項項滑入、圓點彈出打勾。整組往左甩出畫面並拉出殘影。兩行大字先後從右邊砸進來，第一行被第二行硬切取代。最後吉祥物先放很大再縮到定位，名稱由一條線往上擦出，標語、按鈕、小字依序到位。","timing":{"seconds":[8,10],"ease":"任務 expo.out 0.7 秒；甩出 power3.in 0.5 秒；大字逐詞 expo.out 0.45–0.55 秒；吉祥物 back.out(2.2) 0.45 秒再 expo.inOut 0.8 秒","beats":"每個勾對一個音樂小拍；兩行大字各對一句旁白"},"how":{"code_animation":"任務列 tl.fromTo(row,{opacity:0,x:40},{duration:0.7,ease:'expo.out',opacity:1,x:0},t)，勾 tl.to(fill,{duration:0.42,ease:'back.out(2.6)',scale:1})。2.05 秒整組 x:-1500（0.5 秒 power3.in）。大字逐詞由 x:140 進、間隔 0.14 秒，整行同時慢推 1→1.035；第二行在 3.95 秒直接替換（可見性切換）。5.25 秒吉祥物 scale 0.4→2.6→1；名稱 clipPath 由下往上 0.6 秒。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":null},"pairs_with":["cm-checklist-synced-ticks","pr-enter-longer-than-exit"],"pitfalls":["甩出的模糊殘影很耗算圖，可改成只做位移＋透明度","來源在片尾加了眨眼和抖動等小動作；片尾要當封面時全部拿掉","文字跟著慢漂、呼吸或慢推時，算出來的片會一格一格跳或邊緣微閃（字只畫在整數像素上）：給那個元素加 will-change: transform，或改成短進場後完全靜止；見 code-animation-video 的 references/pitfalls.md〈文字與字型〉「文字進場之後還在一格一格跳」"],"caution":["clip-path","overshoot"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-cta-closing-offer-agent（Agent Tasks to Wordmark）"}],"verified":"2026-12-30","verified_how":["code_animation"],"verify_note":"整段照時間點做得出來；片尾最後兩行字要停滿 2 秒以上，場景長度要跟著加長。"},
  {"id":"lm-caret-ride-prompt-to-button","name":"鏡頭跟著游標打字再拉遠","kind":"outro","media":["code-animation"],"use_when":["產品的入口是一個輸入框，片尾想說「你只要打一句話」","打字內容本身就是賣點"],"avoid_when":["輸入的句子很長","片子其他地方已經有很多打字效果"],"viewer_sees":"一開始只看到很大的字一個個被打出來，鏡頭緊跟著打字游標往右走。打完後鏡頭拉遠，才看到整個輸入框和工具列。游標飛到送出鈕按下，輸入框的內容淡掉，整個框變形縮成一顆膠囊按鈕，按鈕文字升起，上方標題逐詞出現，按鈕掃過一道光。","timing":{"seconds":[7,8],"ease":"拉遠 expo.inOut；輸入框變形 expo.inOut 0.85 秒；其餘照共用手法","beats":"打字速度對旁白唸那句話的速度；按下對重拍"},"how":{"code_animation":"鏡頭是一個容器的 x／y／scale，全部由「目前時間 → 已打幾個字 → 游標位置」的純函式算出，掛在一個 0→1 的代理 tween 的 onUpdate 上（建構時先呼叫一次）。字用 Intl.Segmenter 切，中文也不會切壞。4.0 秒點擊照 lm-kit-cursor-press。4.95 秒內容淡出，輸入框 用一個 tl.to 收成膠囊（duration 0.85、ease 'expo.inOut'；終點寬 620、高 112、圓角 56）（這裡動到寬高，元素少可以接受），按鈕文字 5.6 秒升起。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":null},"pairs_with":["lm-cursor-press","lm-whip-to-send-smear"],"pairs_hint":["打字音效"],"pitfalls":["鏡頭位置不能靠事件或計時器，必須由時間算出，跳格算圖才一致","打字內容用腳本裡的句子"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-cta-finish-prompt-hand（Prompt Camera to CTA）"}],"verified":false}
 ]
}
AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_OUTRO_JSON_AAA269F00E

# motion-craft/assets/catalog/principle.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/principle.json")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/principle.json" <<'AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_PRINCIPLE_JSON_435570833E'
{
 "kind": "principle",
 "count": 90,
 "entries": [
  {"id":"pr-hold-after-landing","name":"重要資訊落定後要停住","kind":"principle","group":"timing","core":true,"media":["code-animation","live-footage","slides","web"],"use_when":["標題、數字、整體畫面全貌剛出現完","片頭與片尾的品牌名稱或主標","任何穿插在講者畫面之間的說明圖卡","一段動作落定、下一段要開始之前"],"avoid_when":["純粹過場的裝飾元素（停留留給重要資訊，不是每個元素都停）","純氣氛的片頭片尾（那裡可以有持續的動靜）","快節奏蒙太奇"],"viewer_sees":"重要的字或數字到位後，畫面真的靜止一段時間，觀眾來得及讀完，才換下一個鏡頭。","timing":{"seconds":[1.0,2.5],"ease":"不適用；停留期間最多只留 1 到 2% 的極慢推近","beats":"停留從最後一個元素落定算起；有重擊或硬切連打時停留加倍"},"check":["有旁白同時唸的字：短句落定後至少靜止 1 秒，中文每多 4 個字加約 0.25 秒；最後的結論句至少 2 秒","只出現在畫面上、沒有人唸的說明字：至少「字數 × 0.3 秒 + 1 秒」","成批元素進場結束後至少靜止 0.5 秒；兩段動作之間至少有 0.1 秒完全不動","停留期間在動的元素是 0（顆粒、暗角這類質感層不算；最多一層全畫面慢推，片尾封面格不推）","停留給的是主標或關鍵數字，不是隨便一張卡","第一個動作延後 0.1–0.3 秒才開始，但第 0 格就看得到主題，不是空畫面","最後一格是完整畫面；有退場時先定住 1.5 秒以上，場景長度算到停留與退場做完","審查時截主要變化前後的實際算圖格，不只看封面格"],"pairs_with":["sc-promo-energy-arc","pr-hold-budget-first","lm-slow-push-hold","pr-micro-story-four-beats"],"pitfalls":["停錯對象：把停留給了普通內容而不是最重要的那一個","clip 的時長要算到停留結束，否則停到一半就被切掉","我們 A 模式「畫面上永遠有點動靜」與這條的取捨：說明圖卡照這條停住，質感層（顆粒、暗角）可以繼續","動作一個接一個沒有停頓，觀眾抓不到段落","文字跟著慢漂、呼吸或慢推時，算出來的片會一格一格跳或邊緣微閃（字只畫在整數像素上）：給那個元素加 will-change: transform，或改成短進場後完全靜止；見 code-animation-video 的 references/pitfalls.md〈文字與字型〉「文字進場之後還在一格一格跳」"],"notes":["三個來源的原值：鏡頭卡來源是落定後 1 秒、成批 0.5 秒；範本來源是 2 秒或「字數 × 0.3 秒 + 1 秒」取長、第一個進場約 0.16 秒；原則來源是兩段之間 0.1–0.2 秒。合併後照既有的閱讀停留規則。"],"our_rule":"code-animation-video/references/motion-design.md:59-63（閱讀停留）；hyperframes/references/motion.md:28","sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/aesthetic-rules.md R1；references/final-review.md B3"},{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-*/references/motion-spec.md（24 份規格共同的收尾與驗證要求）"},{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/choreography.md〈Sequence Structure〉、director/narrative-structure.md〈Act 4〉、reference/troubleshooting.md〈Too Distracting〉"}],"aliases":["sc-principle-hold-after-landing","cm-kit-settle-and-hold","breathing-room-between-beats"],"verified":false},
  {"id":"pr-acceleration-not-constant","name":"快感來自加速不是等速","kind":"principle","group":"timing","media":["code-animation","slides","web"],"use_when":["任何飛入、滾動、成批元素進場","想讓一段動作感覺快"],"avoid_when":["持續不停的背景運動（旋轉、漂移）可以等速"],"viewer_sees":"東西不是用同一個速度滑進來，而是有快有慢；一批元素進場時一個比一個快，像發牌，最後全部到位後停半秒。","timing":{"seconds":[0.5,3.0],"ease":"進場用緩出類曲線；成批進場的間隔逐漸縮短","beats":"滿版後靜止 0.5 秒再接下一件事"},"check":["畫面上沒有任何重要元素在做等速直線運動","成批進場的間隔不是固定值，而是越來越短","成批進場最好能說出一個實物比喻（發牌、堆疊、翻頁）","成批進場結束後有 0.5 秒靜止"],"pairs_with":["pr-hold-after-landing"],"pitfalls":["等速加等間隔會像套版簡報","抽象的「湧入」很難調好，換成具體的實物比喻比較快收斂"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/aesthetic-rules.md R2"}],"aliases":["sc-principle-acceleration-not-constant"],"verified":false},
  {"id":"pr-full-frame-impact-budget","name":"整個畫面的衝擊全片三處內","kind":"principle","group":"staging","media":["code-animation","live-footage"],"use_when":["有強節奏音樂的片子","想用震動、閃白、整個畫面縮放來強調"],"avoid_when":["沒有音樂、也沒有整個畫面級效果的片子（不需要算）"],"viewer_sees":"音樂每拍都有鼓，但畫面不會每拍都震。只有兩三個最重的時刻整個畫面被撞一下，其他拍點只有主角元素在動。","timing":{"seconds":[0.07,0.3],"ease":"衝擊在選定的那一格開或關，不做長補間","beats":"整個畫面級的衝擊最多 3 處，各自對到音樂最重的拍，彼此至少隔 16 拍；逐拍連打一次最多 4 拍、全片最多 1 次"},"check":["數全片作用在整個畫面或鏡頭層的衝擊（縮放脈衝、震動、閃格、反白）：不超過 3 處","每一處都對得上音樂最重的拍點清單","相鄰兩處至少隔 16 拍","任取高能段連續 8 拍逐格看：整個畫面的縮放或位移沒有逐拍脈動","一張卡的一次使用（例如三連閃）算一處，不逐格重複計"],"pairs_with":["pr-drum-type-to-motion","sc-beat-cut-moves"],"pitfalls":["偵測到的每個重拍只是候選，不是都要觸發效果","逐拍打在整個畫面上，看起來就是畫面跟著音樂抖"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/aesthetic-rules.md R4；references/music-beat-sync.md §2a、§4 設計規矩"}],"aliases":["sc-principle-full-frame-impact-budget"],"verified":false},
  {"id":"pr-real-ui-capture","name":"既有頁面用真截圖不仿畫","kind":"principle","group":"staging","media":["code-animation","slides","web"],"use_when":["要呈現一個真實存在的網站或 App 畫面","介面示範、產品展示"],"avoid_when":["抽象開場、品牌段、頁面上本來就沒有的獨立元件（可以自己畫，但品質要夠、一眼看得懂是什麼）"],"viewer_sees":"片中的介面看起來就是真的那個頁面，資料完整、字體正確，沒有仿畫的粗糙感。","timing":{"seconds":[0,0],"ease":"不適用","beats":"不適用"},"check":["每一塊介面素材都能回答：它是在重現既有頁面嗎？是的話來源是截圖","自己畫的元件暫停看，像真的、看得懂用途","畫面上的資料沒有未授權的客戶、個人、內部或金鑰資訊；敏感資料已換成虛構或遮蔽","截圖裡的字型、圖片與動態資料都載入完成"],"pairs_with":["pr-document-mock-density","pr-sharp-text-when-zoomed"],"pitfalls":["花很多時間仿畫，最後仍會被要求換成真畫面","截圖時的個資要照我們的去識別化規則處理"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/aesthetic-rules.md Q1；references/final-review.md D1–D5"}],"aliases":["sc-principle-real-ui-capture"],"verified":false},
  {"id":"pr-sharp-text-when-zoomed","name":"放大或斜視時字要保持銳利","kind":"principle","group":"staging","media":["code-animation","web"],"use_when":["鏡頭推近到介面的某一塊","立體透視、傾斜的介面畫面"],"avoid_when":["畫面沒有任何放大或透視"],"viewer_sees":"鏡頭推得再近，字的邊緣仍然乾淨，沒有方塊或模糊。","timing":{"seconds":[0,0],"ease":"不適用","beats":"不適用"},"check":["素材的原始解析度至少是畫面上顯示尺寸的 2 倍（主角元素 4 倍）","放大鏡頭逐格截圖並裁切放大看字邊：沒有像素方塊","字糊時先查素材解析度與放大方式，不是先調景深或鏡頭","高低解析度素材交接的交叉淡入不超過 0.2 秒（太長會看到兩層錯位）"],"pairs_with":["pr-real-ui-capture","sc-rhythm-interrupt-moves"],"pitfalls":["看縮圖發現不了，要裁切放大看","景深只做氣氛，救不了清晰度","來源的做法細節綁在它自己的算圖工具，我們只收原則，實作照 HyperFrames 的素材規則"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/aesthetic-rules.md Q2"}],"aliases":["sc-principle-sharp-text-when-zoomed"],"verified":false},
  {"id":"pr-steady-camera","name":"鏡頭預設要穩不加手持晃動","kind":"principle","group":"staging","media":["code-animation","live-footage"],"use_when":["介面展示、說明片、亮色畫面"],"avoid_when":["暗色氣氛片明確要紀實感（也只用極小的量，並逐格確認）"],"viewer_sees":"畫面穩定，沒有不明原因的小抖動。","timing":{"seconds":[0,0],"ease":"不適用","beats":"不適用"},"check":["逐鏡頭看算出來的畫面：沒有任何說不出理由的鏡頭抖動","有加晃動的鏡頭，設計說明裡寫了理由與幅度"],"pairs_with":["pr-full-frame-impact-budget"],"pitfalls":["隨機晃動在我們的算圖裡還必須用固定種子，否則每次結果不同"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/aesthetic-rules.md Q3"}],"aliases":["sc-principle-steady-camera"],"verified":false},
  {"id":"pr-highlight-sparingly","name":"掃光反光只給主角一次","kind":"principle","group":"staging","media":["code-animation","slides","web"],"use_when":["想替卡片或按鈕加一道掃過的光","成批元素進場"],"avoid_when":["沒有明確主角的畫面（那就不要加）"],"viewer_sees":"一個鏡頭裡最多只有主角被光掃過一次，光被圓角邊界裁得乾乾淨淨；其他元素靠動作本身進場。","timing":{"seconds":[0.3,0.8],"ease":"掃過用 power2.inOut 或等速皆可，重點是只出現一次","beats":"可落在主角落定的那一刻"},"check":["數全片掃光與反光的次數：每個鏡頭不超過 1 次，而且給的是主角","成批元素沒有逐個發光","每一處光都被承載元素的圓角與 overflow 裁住，沒有溢出","用正常速度看過留下來的每一處光，自己覺得好看才留"],"pairs_with":["pr-single-hero-opening"],"pitfalls":["光溢出圓角是廉價感最常見的來源","被否決的通常是做得不好看，不是這類效果不能用"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/aesthetic-rules.md Q4"}],"aliases":["sc-principle-highlight-sparingly"],"verified":false},
  {"id":"pr-single-hero-opening","name":"開場只給一個主角","kind":"principle","group":"staging","media":["code-animation","live-footage","slides","web"],"use_when":["片子的第一個鏡頭","需要建立第一印象"],"avoid_when":["預告片式快切開場（改用三連快切的做法）"],"viewer_sees":"開場畫面裡只有一個東西值得看，它從出現、被強調到歸位走完一條完整的動作，而不是一群東西一起跳。","timing":{"seconds":[3.0,5.0],"ease":"慢而穩的緩出","beats":"整條動作至少 3 秒"},"check":["開場鏡頭裡「想讓觀眾看」的東西只有 1 個","主角的動作有開始、中段、落定三段，沒有中途被切掉","開場同時在動的主要元素不超過 1 個（背景的細微動靜不算）"],"pairs_with":["sc-promo-energy-arc","pr-hold-budget-first"],"pitfalls":["多個元素一起表演撐不起第一印象"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/aesthetic-rules.md Q5"}],"aliases":["sc-principle-single-hero-opening"],"verified":false},
  {"id":"pr-camera-angle-readability","name":"視角服從可讀性逐鏡頭決定","kind":"principle","group":"staging","media":["code-animation","slides","web"],"use_when":["想把畫面傾斜、做立體視角","清單、表格、堆疊等資訊多的畫面","含文字的卡片特寫"],"avoid_when":["純氣氛、沒有要讀的字的鏡頭"],"viewer_sees":"資訊多的畫面是正面看的；有字的特寫從側面水平看；只有敘事或氣氛鏡頭才傾斜。","timing":{"seconds":[0,0],"ease":"不適用","beats":"不適用"},"check":["每個傾斜鏡頭都說得出傾斜的理由","傾斜鏡頭裡要讀的字，在最斜的那一格仍達到可讀字級","清單與表格類鏡頭是正視","沒有把同一種視角套到全片每個鏡頭"],"pairs_with":["pr-mobile-legibility","pr-object-closeup-staging"],"pitfalls":["一張參考圖的視角不代表全片都要那樣","大角度仰視或俯視最傷文字可讀性"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/aesthetic-rules.md Q6"}],"aliases":["sc-principle-camera-angle-readability"],"verified":false},
  {"id":"pr-object-closeup-staging","name":"物件特寫要有體積與反差","kind":"principle","group":"staging","media":["code-animation"],"use_when":["要特寫一個物件或一疊東西","需要質感的段落"],"avoid_when":["平面說明圖、不需要質感的資訊鏡頭"],"viewer_sees":"物件從側面斜看，看得出厚度與高度，鏡頭繞著它轉；背景是和主場景反差大的深色，之後鏡頭拉遠回到主場景。","timing":{"seconds":[3.0,6.0],"ease":"環繞與拉遠用 power2.inOut","beats":"拉遠與回到主場景同步"},"check":["特寫的主體看得出體積（厚度或堆疊高度）","鏡頭不是固定機位，有環繞或拉遠","背景和主場景的亮度有明顯反差","回到主場景時是用拉遠銜接，不是硬切"],"pairs_with":["pr-camera-angle-readability"],"pitfalls":["背景的顏色與材質由個人風格設定決定，這裡只要求反差與鏡頭動法","立體環繞時上面的字仍要可讀"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/aesthetic-rules.md Q7"}],"aliases":["sc-principle-object-closeup-staging"],"verified":false},
  {"id":"pr-finale-peak-group-shot","name":"結尾集合全片元素推到最高","kind":"principle","group":"staging","media":["code-animation","slides","web"],"use_when":["介紹了好幾個功能或重點的片子要收尾","結尾看起來比中段還平"],"avoid_when":["只講一件事的短片","安靜收束的敘事片"],"viewer_sees":"片中出現過的每個重點各派一個代表元素，從不同方向飛進來圍住主標，像大合照；這是全片最熱鬧的一刻，之後停住。","timing":{"seconds":[4.0,8.0],"ease":"飛入用緩出並錯開；落定後靜止","beats":"落定對到音樂的最後一個重拍；主標停至少 1 秒"},"check":["結尾是全片能量最高的一段","片中每個介紹過的重點，在合照裡都找得到代表元素","第一版的收尾預設再加一檔（鏡頭運動或元素數量）","主標落定後停滿 1 秒"],"pairs_with":["sc-promo-energy-arc","pr-hold-after-landing"],"pitfalls":["第一版的結尾幾乎都偏保守","結尾的整個畫面級衝擊仍算在全片三處的額度內","粒子或燈光等裝飾要說得出理由，不為了熱鬧而加"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/aesthetic-rules.md Q8"}],"aliases":["sc-principle-finale-peak-group-shot"],"verified":false},
  {"id":"pr-land-in-real-slot","name":"飛入的元素落進真實格位","kind":"principle","group":"staging","media":["code-animation","slides","web"],"use_when":["元素飛入一個頁面或版面","清單、格狀版面逐項加入","任何元素飛入、歸位、嵌入頁面的動畫","用真實產品截圖做鏡頭時"],"avoid_when":["刻意漂浮的標註或提示（要在設計說明寫明）","純抽象圖形、沒有版面可言的畫面"],"viewer_sees":"飛進來的東西最後嵌進頁面裡屬於它的那一格，後面的內容跟著排下去，不會一直浮在頁面上面。","timing":{"seconds":[0.4,1.0],"ease":"緩出落定","beats":"不適用"},"check":["每個飛入元素落定後在版面裡有明確位置（對齊格線或清單列），終點座標來自量出來的位置與大小，不是目測","沒有元素永久蓋在其他內容上方；新元素加入後其餘內容跟著讓位或延伸","重現既有頁面時用真實截圖（兩倍解析度、等字型載入並停約 0.6 秒再截），不手刻一個像的假頁面","記錄每個元素在整頁座標下的位置與大小，動畫與遮罩共用同一套座標","會變動或含個資的資料在截圖前已凍結、虛構或去識別化","推近時字糊，先查素材解析度與放大方式，不是先調景深"],"pairs_with":["pr-acceleration-not-constant","sc-type-and-filter","sc-deck-deal-flyin","sc-row-embed"],"pitfalls":["落點不在版面裡會顯得假","只截整頁不記座標，後面每個飛行目標都得猜","一次擷取全部素材卻在分鏡確認前做，會重來"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/aesthetic-rules.md Q9"},{"key":"shotcraft","license":"Apache-2.0","ref":"阶段 4、阶段 5 常見坑（references/pipeline.md）"}],"aliases":["sc-principle-land-in-real-slot","real-slot-landing"],"verified":false},
  {"id":"pr-document-mock-density","name":"文件畫面的內容要像真的","kind":"principle","group":"staging","media":["code-animation","slides","web"],"use_when":["鏡頭裡出現文件、報告、文章頁"],"avoid_when":["文件只是遠景裝飾而且已經刻意虛化"],"viewer_sees":"文件畫面暫停來看，排版完整、字是滿的、側欄與留言欄都在，讀起來像真的文件，不是一張圖加一句標語。","timing":{"seconds":[0,0],"ease":"不適用","beats":"不適用"},"check":["在文件鏡頭任選一格暫停：內容讀起來像真的","版面元素（側欄、頁首、留言欄）完整入鏡","文字密度接近真實文件，沒有大片空白或重複的假字"],"pairs_with":["pr-real-ui-capture","pr-mobile-legibility"],"pitfalls":["與我們規則的取捨：我們規定畫面上的字只用講者講過或腳本有的話；文件內文屬於被拍攝的素材而不是字幕或標題，可以是示意內容，但不得捏造會被當成事實的數字或宣稱，也不放真實個資"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/aesthetic-rules.md Q10"}],"aliases":["sc-principle-document-mock-density"],"verified":false},
  {"id":"pr-mobile-legibility","name":"字級線寬以手機看得清為準","kind":"principle","group":"staging","core":true,"media":["code-animation","live-footage","slides","web"],"use_when":["任何要給觀眾讀的字：字幕、標題、說明、圖例、網址","靠線條表達結構或關係的圖"],"avoid_when":["刻意當背景質感的小字（要明顯虛化或壓暗，讓人不會去讀）"],"viewer_sees":"在手機小視窗裡，字幕與說明一眼讀得出來，卡片邊界和主要連接線清楚不斷。","timing":{"seconds":[0,0],"ease":"不適用","beats":"不適用"},"check":["畫面短邊 1080px 時：敘事字幕的實際字高不小於 56px（建議 60px），其他要讀的字不小於 32px；其他解析度按短邊比例換算","量的是算出來的畫面上的實際像素（透視、父層縮放、動畫結束後都算），不是程式裡的字級","每個字只有兩種狀態：要讀（達標加足夠對比）或質感（明顯虛化）","關鍵線條：卡片輪廓與狀態框從 4px 試起，示意圖主線與連接線從 8 到 9px 試起","把畫面等比縮到 480px 寬再看：字幕、角標、圖例讀得出來，主線連續可分辨","片尾的網址或行動呼籲是全片不該最小的那一行"],"pairs_with":["pr-camera-angle-readability","sc-quad-split-parallel-scenes"],"pitfalls":["為了可讀性重排了卻仍沒達標，是最常見的半成品","推遠或傾斜的鏡頭要量字最小的那一格","與我們規則的取捨：安全區照我們既有設定；這裡的數字只管最小字級與線寬，不改安全區"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/aesthetic-rules.md Q11"}],"aliases":["sc-principle-mobile-legibility"],"verified":false},
  {"id":"pr-foley-matches-action","name":"畫面有什麼動作配什麼聲音","kind":"principle","group":"sound","media":["code-animation","live-footage","slides","web"],"use_when":["畫面有明確動作：打字、點擊、落地、翻頁","挑選音效類型","替動畫或剪輯挑音效時","已有鼓點很強的配樂時決定哪些動作還要加聲"],"avoid_when":["沒有對應動作的地方（不要為了熱鬧鋪音效）","畫面動作本身沒有敘事理由（那就不該有這個動作，也不該有這個聲音）"],"viewer_sees":"打字的畫面聽到鍵盤聲，東西落下聽到落地聲；聲音在動作結束時就停，不拖尾。整體聽起來像發表會預告，不像手機遊戲。","timing":{"seconds":[0.1,2.0],"ease":"不適用","beats":"音效長度等於動作長度；環境聲鋪滿整個鏡頭；重擊聲保留自然尾音"},"check":["每個音效都對得上一個具體的畫面動作，說得出理由；持續的漂移、顆粒與旋轉保持無聲","類型對照：運鏡配掠過聲、落地配撞擊、鋪墊配漸強、光效配細碎亮音、換段配轉場聲","點擊、開關、紙張優先用像真實物件的聲音；合成提示音只在刻意表現系統通知時用","沒有音效在動作結束後還在響；每一條在成品裡真的聽得見，沒被配樂蓋掉，也沒有破音","撞擊聲與漸強全片各最多一次，留給唯一的高潮","密度：平均每秒不超過 3.5 個、不連續 2.5 秒以上一個接一個、同一刻最多兩個","來源順序：程式合成與自己的音效庫優先，做不像的才找錄音；用到庫外的素材，交付前一次列出來問","配樂放進成片試聽後才定"],"pairs_with":["pr-repeated-sfx-variation","pr-audio-after-picture-lock","pr-sfx-cue-brief-and-own-library-first"],"pitfalls":["排除的是合成提示音那種質感，不是不能替點擊配聲","與我們規則的取捨：音效的取得與合成只走我們既有的音效工具與素材庫，來源的下載管道與音色偏好（強鼓點電子樂）不照搬，配樂風格由專案決定","搜尋詞對得上不代表音色對，仍要放進成片聽","遊戲式的合成嗶聲會讓產品片顯得廉價"],"notes":["來源原值：重音留給全片兩三個高點；音效一律從公開音效站取。合併後照既有的聲音規則（高潮一次、自己的庫優先）。"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/aesthetic-rules.md S1、S4；references/final-review.md A1、A7"},{"key":"shotcraft","license":"Apache-2.0","ref":"方法、3.1、3.3、4.3 節（references/sound-design.md）；阶段 6 第 4、7、9 點（references/pipeline.md）"}],"aliases":["sc-principle-foley-matches-action","sfx-type-by-action"],"verified":false},
  {"id":"pr-repeated-sfx-variation","name":"連續音效要有輕重變化","kind":"principle","group":"sound","media":["code-animation","live-footage","slides","web"],"use_when":["同類元素連續出現、每個都配聲","音效超過五六個的片子","一串東西連續進場（發牌、清單逐項、連續點擊）要配聲時"],"avoid_when":["只有一兩個音效的短片","只有單一動作"],"viewer_sees":"一連串同類的聲音聽起來是數得出來的節奏，越來越輕、越來越密，而不是機關槍式的重複。","timing":{"seconds":[0.5,3.0],"ease":"不適用","beats":"間隔跟著動畫的加速一起縮短（例如由 0.27 秒縮到 0.1 秒）；音量逐級遞減（例如 0.40 到 0.25 共六級）"},"check":["連發至少用兩個確實不同的樣本交替（檔案雜湊相同就是同一個；編碼不同時仍要用聽的）","音量階梯遞減（例如由 0.40 降到 0.25），間隔跟著畫面的速度變化","一排東西依序出現時隔兩三個響一次，不必每個都響","密到分不清時收成一聲連續的掠過聲","沒有多個長尾音疊成一片","所有音效集中列在一張表：時間、音源、音量、對應的畫面動作"],"pairs_with":["pr-foley-matches-action","pr-acceleration-not-constant","sc-list-reveal","sc-deck-deal-flyin"],"pitfalls":["憑感覺鋪音效，畫面一改就全部錯位","時間用我們集中的時間表表示，不另外寫死","兩個檔名可能是同一個聲音，檔案雜湊相同就是同一個；編碼不同時雜湊會不同，仍要用聽的"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/aesthetic-rules.md S2"},{"key":"shotcraft","license":"Apache-2.0","ref":"3.2、4.2 節（references/sound-design.md）"}],"aliases":["sc-principle-repeated-sfx-variation","sfx-burst-anti-machinegun"],"verified":false},
  {"id":"pr-audio-after-picture-lock","name":"畫面定了才精確對音效","kind":"principle","group":"sound","media":["code-animation","live-footage","slides","web"],"use_when":["安排製作順序","任何會改變鏡頭長度或順序的修改之後","任何要加音效的影片，排工作順序時","畫面改過時長、順序或動作高點之後"],"avoid_when":["旁白先行的片子（旁白決定時間，音效與配樂仍在畫面定後才做）","只是先挑候選音色（挑選可以提早，精確對點不行）"],"viewer_sees":"聲音和畫面的動作對得上，字幕或標題和當下畫面講的是同一件事。","timing":{"seconds":[0,0],"ease":"不適用","beats":"不適用"},"check":["分鏡階段每個要配聲的動作先記下：動作、材質、時長、想要的音色","音效對點在畫面時間軸定稿之後才做；畫面每改一次，該鏡與其後所有音效點逐條重看","音效時間寫成「某鏡起點＋偏移」，集中在一張時間表，場景裡不各自塞音檔","算圖時只讀專案內的固定音檔，不在算圖當下連網抓","逐句對照：每句畫面上的字和它所在的畫面講的是同一件事","超過 3 秒既無旁白也無說明的動畫段落列出來給使用者看（片尾畫面除外）；要補字先改腳本或旁白，不直接在畫面上加新句子"],"pairs_with":["pr-foley-matches-action","pr-post-render-beat-check","pr-audio-sync-offset-compensation","pr-hold-budget-first"],"pitfalls":["畫面大改後音效要全部重對，是最常見的返工成本","與我們規則的取捨：來源主張畫面定稿後重寫文案並替純動畫段補說明字；我們的畫面字只能用講者講過或腳本有的話，所以要補字就先改腳本或旁白，再反映到畫面，不直接在畫面上加新句子","只改畫面不檢查聲音是音畫錯位最常見的來源","相對起點只能跟著鏡頭移動，鏡頭內部動作變了仍要人工重看"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/aesthetic-rules.md S3、C1；references/final-review.md B2"},{"key":"shotcraft","license":"Apache-2.0","ref":"方法與 4.4、4.5 節（references/sound-design.md）；阶段 6 前置條件（references/pipeline.md）"}],"aliases":["sc-principle-audio-after-picture-lock","sfx-after-picture-lock"],"verified":false},
  {"id":"pr-concrete-taglines","name":"標語要具體重點前先鋪一句","kind":"principle","group":"plan","media":["code-animation","live-footage","slides","web"],"use_when":["腳本階段寫標題、標語、過場句","重要段落出場前"],"avoid_when":["腳本已經定稿、使用者沒有要求改字"],"viewer_sees":"畫面上的句子講得出具體的名稱與好處，不是抽象的比喻；重要的段落出現前，先有一句話告訴觀眾接下來看什麼。","timing":{"seconds":[1.5,2.0],"ease":"不適用","beats":"引導句停留約 1.8 秒"},"check":["每句標語裡至少有一個具體的名稱或好處","沒有只靠比喻撐著的句子","最重要的段落前有一句引導","過場句和片尾句沒有重複"],"pairs_with":["sc-promo-energy-arc","pr-audio-after-picture-lock"],"pitfalls":["與我們規則的取捨：這是腳本階段給使用者的建議，不是動態條目可以自行改字的依據；畫面上的字仍以腳本或旁白為準，要改先問使用者"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/aesthetic-rules.md C2；references/final-review.md F2"}],"aliases":["sc-principle-concrete-taglines"],"verified":false},
  {"id":"pr-annotation-in-scene-space","name":"立體畫面的標註跟著場景走","kind":"principle","group":"staging","media":["code-animation","web"],"use_when":["立體或傾斜的畫面裡要替主體加說明字"],"avoid_when":["平面畫面的字幕與標題（照既有字幕規則）"],"viewer_sees":"說明字像貼在場景裡的東西一樣，跟主體同一個透視、一起被鏡頭帶著動，並有落影；不是貼在螢幕玻璃上的平面字。","timing":{"seconds":[0.4,0.8],"ease":"進場用緩出","beats":"關鍵字的螢光筆底色在講到那個詞時畫出"},"check":["立體鏡頭裡每一塊說明字都放在和主體同一個透視容器裡","鏡頭動的時候字跟著動","字浮在主體上方時有落影","最斜的那一格字仍達到可讀字級"],"pairs_with":["pr-camera-angle-readability","pr-mobile-legibility"],"pitfalls":["字幕不適用這條，字幕照安全區與既有字幕規則","字型與螢光筆顏色由個人風格設定決定"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/aesthetic-rules.md C3"}],"aliases":["sc-principle-annotation-in-scene-space"],"verified":false},
  {"id":"pr-self-check-frames","name":"交付前自己抽格逐張檢查","kind":"principle","group":"review","core":true,"media":["code-animation","live-footage","slides","web"],"use_when":["每一輪修改完成、交給使用者之前","逐鏡製作動畫的過程中","每次修改之後"],"avoid_when":["只改了文字內容、沒有動到時間與版面的小修（仍要看改到的那一格）"],"viewer_sees":"交到觀眾眼前的版本沒有構圖歪掉、莫名抖動、字糊或穿幫。","timing":{"seconds":[0,0],"ease":"不適用","beats":"不適用"},"check":["每個鏡頭在計畫裡預先指定至少 2 個要檢查的時間點；交出去前列得出自己看過哪些格","每個關鍵鏡頭有截圖：資訊落定的那一格、動作中間的一格、轉場中間的一格","截圖來自算出來的成品，不是預覽","字的銳利度用裁切放大確認過；有說明字、角標或細線的鏡頭縮到 480 px 寬再看一次","有疑慮的地方用兩格比對，確認有沒有不該有的位移","同時交付橫式與直式時兩版分別檢查（直式只在使用者要求時才做）","每輪修改後整片重算，再從成片抽關鍵格回看接縫","回饋指涉不清楚時先確認對象再改"],"pairs_with":["pr-independent-final-review","pr-mobile-legibility","pr-deterministic-render"],"pitfalls":["把第一次檢查留給使用者，是最傷信任的做法","把第一次檢查交給使用者","產品宣傳類的片預設不加手持晃動","裝飾性的閃光或泛光不要成批出現：批次進場靠運動本身，單點高品質光效可以，成群就廉價"],"notes":["對應我們的 hyperframes snapshot 與 check 流程；直式版只在使用者要求時才做，不自動加。"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/aesthetic-rules.md P1"},{"key":"shotcraft","license":"Apache-2.0","ref":"阶段 5 第 3、4、5、8 點與常見坑（references/pipeline.md）"}],"aliases":["sc-principle-self-check-frames","per-shot-still-check"],"verified":false},
  {"id":"pr-reference-breakdown","name":"參考片先拆成手法再取捨","kind":"principle","group":"plan","media":["code-animation","live-footage","slides","web"],"use_when":["使用者給了參考影片或參考圖","想套用某支片的風格"],"avoid_when":["沒有參考素材"],"viewer_sees":"成品裡看得到參考片中適合的手法，不適合的沒有硬套；不會因為一張參考圖就全片都變成同一種視角。","timing":{"seconds":[0,0],"ease":"不適用","beats":"不適用"},"check":["參考素材抽格後列出手法清單（每個動畫、轉場、效果怎麼做）","清單上每一項都有「採用」或「不採用」的明確決定與理由","參考圖只套用在它描述的那一類鏡頭，不是全片"],"pairs_with":["pr-camera-angle-readability","pr-one-technique-one-lead"],"pitfalls":["只學手法，不複製參考片的畫面、文字與品牌元素","使用者指名的參考風格以使用者指示為準"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/aesthetic-rules.md P2"}],"aliases":["sc-principle-reference-breakdown"],"verified":false},
  {"id":"pr-one-technique-one-lead","name":"一種手法全片只當一次主角","kind":"principle","group":"plan","core":true,"media":["code-animation","live-footage","slides","web"],"use_when":["分鏡階段分配每個鏡頭用什麼手法","覺得鏡頭之間很像","要展示多個功能或重點的片，排鏡頭之前","從做法目錄挑效果時"],"avoid_when":["刻意貫穿全片的固定骨架（例如每次換章都用同一種轉場）","只有一個重點的短片"],"viewer_sees":"每個鏡頭都帶來新的資訊，用的主要手法也不一樣；沒有兩個鏡頭在講同一件事或用同一招。","timing":{"seconds":[0,0],"ease":"不適用","beats":"不適用"},"check":["開始前列出要講的重點或功能清單，每一項都對得到一個鏡頭","同一種主要手法（飛入、堆疊、翻頁等）當主角的鏡頭只有 1 個；查目錄時把已用過的條目傳給 --used","逐鏡頭回答「這個鏡頭給了什麼新資訊」，答不出來的刪掉","同一個素材或同一句話全片只出現一次","每項有首選與備選的做法，並寫了畫面要表達什麼、需要哪個頁面狀態","挑做法時先掃過目錄的用途、時長與限制，選定後才讀完整條目","沿用條目的緩動、時間比例與標明的關鍵參數，只換內容、版面座標與腳本裡的字","目錄裡沒有合適的才新寫，並記下新寫的範圍與驗證風險","這張對應表不是分鏡；確認後還要展開順序、時長、動作、素材、字幕、轉場與聲音"],"pairs_with":["sc-promo-energy-arc","pr-reference-breakdown","pr-storyboard-release-gate"],"pitfalls":["漏掉重點等於要重做","全片的主要轉場性格可以一致，這條管的是鏡頭內的主手法，兩者不衝突","只看名稱就照自己的理解重寫一套近似動畫，等於丟掉調校成果，質感會差一級","沒對功能清單、憑感覺排鏡頭，會漏拍核心功能或手法同質化，兩種都要重做"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/aesthetic-rules.md P4；references/final-review.md F1–F3"},{"key":"shotcraft","license":"Apache-2.0","ref":"第 4、5 節（references/guided-free-creation.md）；阶段 2、阶段 5 第 1 點（references/pipeline.md）"}],"aliases":["sc-principle-one-technique-one-lead","feature-to-shot-mapping"],"verified":false},
  {"id":"pr-independent-final-review","name":"成片交給沒參與的人終檢","kind":"principle","group":"review","media":["code-animation","live-footage","slides","web"],"use_when":["多鏡頭、要對外發布的片子完成後","多鏡頭、要對外發布的片交付前"],"avoid_when":["單一鏡頭的小修改（自己抽格檢查即可）","單一步驟的小輸出"],"viewer_sees":"不適用（這是驗收做法）。驗收者只看成品與原始需求，逐項回報哪一格有什麼問題。","timing":{"seconds":[0,0],"ease":"不適用","beats":"不適用"},"check":["驗收由沒有製作脈絡的另一個對話或審查者做，只給成品、關鍵格、需求與分鏡、採用的做法條目；不給製作理由與修改歷史","每個鏡頭至少抽三格：進場中、動作高點、落定後","逐項檢查：重點是否都有清楚的鏡頭、每鏡是否有新資訊、風格是否偏離、順序與長度是否照分鏡、所選做法的動作骨架與關鍵時間是否保留、資料是否安全、聲音是否對上動作","每個問題附時間點或截圖；缺資料的項目標成「無法驗證」，不猜","報告分成必須修、建議改、無法驗證三類，沒有整份全部打勾的報告","卡拍的片所有切點誤差不超過 0.1 秒","修正項回到對應階段（分鏡、製作、聲音），通過後才出最終版"],"pairs_with":["pr-self-check-frames","pr-keep-card-grammar","pr-requirement-decision-trace","pr-audio-sync-offset-compensation"],"pitfalls":["給驗收者製作理由，等於請它替你背書","這條和我們「大任務另開新對話驗收」的規則一致，可直接沿用","製作的人自己寫驗收報告，確認偏誤免不了","只看好不好看、不看是否符合確認過的基準"],"notes":["和全域規則「大任務另開新對話驗收」一致。來源另要求沒有台詞的動畫段也補說明字；我們不硬加字。","和我們〈交付回報與驗收〉的「大任務另開新對話驗收」一致。來源另要求純動畫段落也要有說明字幕；我們的規則是畫面字只用腳本或講者真的講過的話，所以沒有對應台詞的段落不硬加字。"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/final-review.md 全文（審查輸入、檢查項 P／F／V／B、報告格式）"},{"key":"shotcraft","license":"Apache-2.0","ref":"阶段 7（references/pipeline.md）"}],"aliases":["sc-principle-independent-final-review","independent-final-review"],"verified":false},
  {"id":"pr-keep-card-grammar","name":"套用做法時保留動作骨架","kind":"principle","group":"plan","media":["code-animation","live-footage","slides","web"],"use_when":["從目錄挑了一個做法條目來用","把做法改成自己的內容與風格"],"avoid_when":["目錄裡沒有合適的條目、確定要自己新寫的鏡頭"],"viewer_sees":"換了內容與顏色之後，那個做法看起來還是它：先後順序、快慢關係、遮罩出現的時機都還在。","timing":{"seconds":[0,0],"ease":"保留條目記載的緩動關係（誰快誰慢、誰先誰後）","beats":"保留條目記載的關鍵秒數與最短停留"},"check":["分鏡寫了每個鏡頭用哪一條做法，成片裡該鏡頭真的是那一條","關鍵秒數與條目的差距有理由（跟旁白、跟拍點）","條目列的容易出錯之處逐條對過，沒有踩到","可以換的只有內容、座標、顏色、字型與必要的構圖，不要求和示範逐像素一樣"],"pairs_with":["pr-independent-final-review"],"pitfalls":["只留外觀、改掉時間關係，效果通常就不成立","條目上的數值多半在示意素材上調出來，第一次用在真素材要回頭驗"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/final-review.md S1–S5"}],"aliases":["sc-principle-keep-card-grammar"],"verified":false},
  {"id":"pr-music-first-beat-grid","name":"有指定音樂就先量拍再分鏡","kind":"principle","group":"sound","media":["code-animation","live-footage"],"use_when":["使用者已經指定配樂，而且音樂節奏明顯","要做卡拍的片子"],"avoid_when":["還沒選音樂（照內容節奏排，不硬卡拍）","以旁白為主、音樂只是墊底的片子"],"viewer_sees":"轉場與重要動作都落在拍子上，從頭到尾不會越來越偏。","timing":{"seconds":[0,0],"ease":"不適用","beats":"先求出全曲等距的拍點（速度與第一拍位置），驗收後才排分鏡"},"check":["拍點是用整串偵測到的拍去配一條等距直線求出來的，不是直接拿偵測工具回報的速度值","等距拍點與實際鼓點的最大差距不超過 15 毫秒；超過就分段處理（曲子有變速）","檢查過半速與倍速兩種可能：正確的拍點下，大鼓多半落在整數拍","拍點命中實際鼓點的比例不低於 98%、平均誤差低於 10 毫秒、全曲累積漂移低於 5 毫秒、第一拍落在真的有聲音的位置","時間全程用小數秒記錄，換成格數只在最後一步","時間對不上時改動畫的時間，不刪改使用者的文字"],"pairs_with":["pr-timeline-in-beats","pr-drum-type-to-motion"],"pitfalls":["人聲或低音很厚的曲子要先分離出鼓再量","太早取整數格，誤差會一路累積","分析工具與指令照我們既有的音訊工具，不記來源的指令"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/music-beat-sync.md §0、§1、§3"}],"aliases":["sc-principle-music-first-beat-grid"],"verified":false},
  {"id":"pr-drum-type-to-motion","name":"不同鼓聲對不同類型的動作","kind":"principle","group":"sound","media":["code-animation","live-footage"],"use_when":["卡拍片決定哪一拍放什麼動作","決定每一段可以多熱鬧"],"avoid_when":["沒有鼓組的音樂"],"viewer_sees":"低沉的大鼓對上畫面被撞一下或東西砸下來；清脆的小鼓對上換畫面或換構圖；細碎的鈸聲密的段落小動作多，稀的段落畫面收斂。音樂安靜下來時畫面也安靜。","timing":{"seconds":[0,0],"ease":"不適用","beats":"大鼓（約 40 到 160 Hz）對衝擊與驟縮；小鼓（150 到 500 Hz 的鼓身加 1 到 3 kHz 的敲擊）對替換與閃切；鈸（6 到 14 kHz）的密度決定小動作的密度"},"check":["有一張音樂結構表：能量從哪一拍起滿、哪一拍是安靜段","安靜段放的是品牌或喘息畫面；高能段可多層動作並行，低能段同時在動的層數不超過 2 層","全片最大的二到三個重擊，各自對到音樂最強的拍點（多半是整數拍；要放在半拍必須有量測依據）","其他大鼓只當作切點與元素動作的時機，不驅動整個畫面的幅度"],"pairs_with":["pr-full-frame-impact-budget","pr-music-first-beat-grid"],"pitfalls":["憑聽感把最大重擊放在兩拍之間，實測會偏掉將近六格","偵測到的鼓點清單是候選，不是每個都要用"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/music-beat-sync.md §2a、§2b"}],"aliases":["sc-principle-drum-type-to-motion"],"verified":false},
  {"id":"pr-timeline-in-beats","name":"時間表用拍數寫不用秒數寫","kind":"principle","group":"sound","media":["code-animation","live-footage"],"use_when":["卡拍片排鏡頭邊界與關鍵動作","之後可能換曲或換段落"],"avoid_when":["不卡拍的片子（照既有的集中時間表即可）"],"viewer_sees":"鏡頭都在拍上換，每個鏡頭長度是整數拍；加速段切得越來越密；音效和畫面永遠對齊。","timing":{"seconds":[0,0],"ease":"結構性的運動（變形、鏡頭、位置）用連續補間；衝擊類（出現、替換、閃、驟縮）在選定那一格直接開關","beats":"鏡頭長度以拍為單位（四拍或八拍一鏡）；加速段可用半拍、四分之一拍遞減（例如第 48、49.5、50.5、51、51.25 拍）"},"check":["集中的時間表裡有「拍數換秒數」的函式（第一拍位置加拍數乘拍長），鏡頭邊界與關鍵動作都由它算出","音效時間表用同一個函式","密集規律的切點用等距拍點；孤立的重音與結尾定格改對實際量到的鼓點","結尾定格對在最後一個實際鼓點，並確認之後音量真的靜下來","素材與音效用它內部最響的那一點去對拍，不是用檔案開頭","逐拍的動作指的是內容一步一步前進（清單逐項、格子逐格），而且只落在主角元素上","多層動作要嘛同一格命中，要嘛刻意錯開 1 到 2 格，不能是取整數造成的意外錯位","音樂鼓點已經很密時，音效只給畫面獨有的動作"],"pairs_with":["pr-music-first-beat-grid","sc-beat-step-list-theme-cycle","pr-full-frame-impact-budget"],"pitfalls":["來源的寫法是它自己的算圖工具；我們放進既有的集中時間表（TL 物件）裡，用同樣的拍數換算","輸出時的聲音偏移另外用一個常數記，不要改掉原始量到的第一拍位置"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/music-beat-sync.md §4"}],"aliases":["sc-principle-timeline-in-beats"],"verified":false},
  {"id":"pr-post-render-beat-check","name":"輸出後回量聲音畫面差幾格","kind":"principle","group":"sound","media":["code-animation","live-footage"],"use_when":["卡拍片或音效密集的片子輸出之後","覺得卡拍動作看起來像無故抖動"],"avoid_when":["沒有音樂與音效的片子"],"viewer_sees":"重擊的畫面和鼓聲是同一瞬間，不會晚兩三格。","timing":{"seconds":[0,0],"ease":"不適用","beats":"切點誤差 3 格內合格（30fps），1.5 格內理想，超過 3 格必修"},"check":["從輸出的成品抽出聲音重新量拍點，和設計的切點逐一比較，列出誤差表","所有切點誤差不超過 3 格","誤差如果全部同方向、差不多大：是輸出編碼造成的整體聲音延遲（常見約 1.3 格），量出來後用一個常數統一扣掉，不逐點手改","有明顯起音的音效，量過檔案開頭到最響處的延遲並扣掉","分開記兩種誤差：設計時間對實際鼓點的差（平均低於 5 毫秒、九成在 15 毫秒內、全部在 33 毫秒內），以及換成格數的取整誤差（30fps 上限約 17 毫秒）","取整誤差不夠小時提高格率，不是去改音樂分析","偏移常數有記錄是在哪一套輸出設定下量的，換設定要重量"],"pairs_with":["pr-timeline-in-beats","pr-audio-after-picture-lock"],"pitfalls":["差兩三格時，合理的卡拍動作會被看成莫名的抖動","偏移常數不能跨工具沿用；我們的輸出流程要自己實測，來源的數字只當量級參考"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/music-beat-sync.md §5a、§5b；references/aesthetic-rules.md S5；references/final-review.md A2、A3、A9"}],"aliases":["sc-principle-post-render-beat-check"],"verified":false},
  {"id":"pr-audio-sync-offset-compensation","name":"音效對準畫面要補偏移","kind":"principle","group":"sound","media":["code-animation","live-footage","slides","web"],"use_when":["音效或配樂要精準卡在動作或拍點上","換了算圖或編碼流程之後"],"avoid_when":["只是鋪底的環境聲，不需要對點"],"viewer_sees":"最重的那一下聲音和畫面落地是同一瞬間。差兩三格觀眾就感覺不出「這一下是跟著鼓的」，差到四分之一秒就明顯不同步。","check":["每個音檔量過自己的能量峰離檔頭多遠（不是每個聲音都在檔頭最響；實測有的晚 2 格、有的晚 24 格）","量過成片音軌相對畫面的固定延遲（AAC 編碼常見約 1 到 1.3 格，依編碼器不同），並連同工具版本、編碼、取樣率、容器一起記錄","起播時間＝目標峰值時間−音檔峰值延遲−輸出音軌延遲，用小數算到最後才取整","換了上述四項任何一項就重量","裁切用的播放長度沒有跟著加偏移","片頭前兩格沒有安排重音（補不回來）","補償後重算圖，用兩三個尖銳音效對成片音軌做交叉相關，殘差不超過半格","多次敲擊或漸強的素材是人工選語意上的落點，不是直接取全檔最大峰"],"pairs_with":["pr-audio-after-picture-lock"],"pairs_hint":["music-beat-sync（另一位負責）"],"pitfalls":["工具量到的是短窗能量峰與取樣峰，不是響度單位（LUFS）也不是真峰值","舊專案量到的常數不能搬到新流程","只用一個探針量可能撞上音檔自己的峰值延遲，要多個探針殘差一致才算數"],"notes":["來源的數值是 Remotion 加 AAC 的實測；我們的 HyperFrames 算圖與 ffmpeg 混音流程要自己量一次再記錄，不能沿用來源常數。"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"4.1、4.6 節（references/sound-design.md）"}],"aliases":["audio-sync-offset-compensation"],"verified":false},
  {"id":"pr-bgm-mix-headroom-and-two-versions","name":"配樂留空間給人聲","kind":"principle","group":"sound","media":["code-animation","live-footage","slides","web"],"use_when":["影片有配樂時的選曲與混音","交付時考慮對方可能自己換音樂"],"avoid_when":["純旁白、沒有配樂的片"],"viewer_sees":"音樂的起伏和片子的段落一致；講話時音樂退後，音效聽得見但不刺耳，沒有破音。","check":["先鋪配樂定出整支片的能量起伏，再加畫面獨有動作的音效","候選配樂是墊進成片試聽後才決定，不是因為「好聽」","音量是照素材實測調的，不是照抄別的專案的數值（音量參數是倍率，不是目標響度）","多軌疊加後檢查過沒有削波、人聲與音效沒有被蓋住","首尾有淡入淡出，有旁白的段落音樂有壓低","有配樂的片同一條時間軸可以出「有配樂」與「無配樂但保留音效」兩版","配樂的授權和音效的授權分開記，沒有混用"],"pairs_with":["pr-foley-matches-action","pr-audio-sync-offset-compensation"],"pitfalls":["峰值很低的輕音素材先考慮換一個乾淨的，不要硬拉增益","沒試聽過的候選要如實寫「未試聽」，下載數、評分、波形都不等於聽過"],"notes":["配樂來源照我們的規則：先從自己的配樂庫挑；壓低音樂走我們既有的混音流程。"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"第 2 節、4.1 節（references/sound-design.md）；阶段 6 第 3、8 點（references/pipeline.md）"}],"aliases":["bgm-mix-headroom-and-two-versions"],"verified":false},
  {"id":"pr-sfx-cue-brief-and-own-library-first","name":"先寫聲音需求再找音","kind":"principle","group":"sound","media":["code-animation","live-footage","slides","web"],"use_when":["開始找音效之前","自己的音效庫裡找不到合適的，才要往外找時"],"avoid_when":["使用者已指定音源（照指定的用）"],"viewer_sees":"每一聲都像是那個畫面動作自己發出來的：乾的、單次的、長度剛好，沒有多餘的尾巴或混進別的動作。","check":["每個音效需求都寫了：對應哪一鏡哪個動作、聲源或材質、目標長度（例如紙卡滑入 0.2 到 0.8 秒）、起音與尾音、音色、授權要求","先比對自己的音效庫，沒有合適的才往外找","單擊或滑動沒有選混了多個動作的長錄音（除非能明確裁出那一下）","挑選時聲源吻合度優先於熱門程度；評分人數多的中高分比極少人評的高分可靠","沒有的資料就寫未知，不編","沒有整包下載，只拿這次動作需要的候選","檔案下載到專案內保存，沒有只引用遠端位置","每個檔案記了來源、作者、授權類型與版本、下載時間、檔案雜湊與後續修改（剪輯、變速、正規化）","往外找之前先問：每一次下載都把檔名、來源與大小列給使用者同意"],"pairs_with":["pr-sfx-license-types","pr-foley-matches-action"],"pitfalls":["線上試聽檔常是有損壓縮的預覽，不要標成原始無損","找不到或來源網站出錯時停下來說明，不要用錯誤頁面或舊檔頂替","處理過的檔案要重新量峰值並更新紀錄"],"notes":["來源主張一律從單一公開音效網站取材；我們改成自己的庫優先。用到庫以外的音效，交付前要一次列出來問要不要收進素材庫。"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"第 1、3、4 節（references/sfx-sourcing.md）"}],"aliases":["sfx-cue-brief-and-own-library-first"],"verified":false},
  {"id":"pr-sfx-license-types","name":"外部音效只收能商用的授權","kind":"principle","group":"sound","media":["code-animation","live-footage","slides","web"],"use_when":["從自己的素材庫以外取得音效或配樂時","交付前整理署名清單時"],"avoid_when":["素材全部來自自己的庫且授權已記錄"],"viewer_sees":"觀眾看不到這條，但發布頁或片尾在需要時會有正確的署名。","check":["預設只收公眾領域類（不必署名、可商用）的素材","需要署名的類型只在使用者同意署名時才用，且署名進到發布說明或片尾，不是只留在專案檔裡","禁止商用的類型、限制取樣用途的舊式授權、授權不明的，一律不用","下載前重新核對該素材自己頁面上的授權類型與版本，不以搜尋結果的標籤為準","音效的授權沒有被套用到配樂上","署名清單隨成品一起交付"],"pairs_with":["pr-sfx-cue-brief-and-own-library-first"],"pitfalls":["同一個網站上每個素材授權不同，要逐個看","使用者同意署名後不必每條重問"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"第 2、3 節（references/sfx-sourcing.md）"}],"aliases":["sfx-license-types"],"verified":false},
  {"id":"pr-brief-agent-fills-first","name":"簡報表先由助手填好再問","kind":"principle","group":"plan","media":["code-animation","live-footage","slides","web"],"use_when":["開始做一支介紹產品或專案的影片，需要釐清用途與內容時","使用者想參與關鍵決定時"],"avoid_when":["使用者已經給了完整腳本與規格"],"viewer_sees":"使用者拿到的是一張已經填好判斷與依據的表，只需要回答一到三個真的沒辦法從資料判斷的問題。","check":["簡報表每一列都有「判斷或建議」與「依據」，沒有把空白欄位丟給使用者填","涵蓋：定位、對象、影片用途、核心賣點、必須展示的功能、可用的頁面或狀態、開頭主張、時長／畫幅／語言、音樂與旁白、資料能不能公開、視覺線索","能從文件、原始碼、頁面查到的直接填，不再問","每一輪最多問 1 到 3 個最影響成品的問題","已經確認過的事沒有再問第二次","建議來自這個專案本身，不是固定答案","這個階段只讀不寫，沒有動到對方的專案","每輪回覆交代：目前階段、已確認、這輪要確認、確認後會交付什麼"],"pairs_with":["pr-requirement-decision-trace","pr-storyboard-release-gate"],"pitfalls":["完全判斷不了的要明寫「無法從現有資料判斷」，不要硬猜","客戶、個人、內部或即時資料要先替換或去識別化才能入鏡"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"第 1 節與每輪回覆格式（references/guided-free-creation.md）；阶段 0（references/pipeline.md）"}],"aliases":["brief-agent-fills-first"],"verified":false},
  {"id":"pr-requirement-decision-trace","name":"每個製作決定都追得回需求","kind":"principle","group":"plan","media":["code-animation","live-footage","slides","web"],"use_when":["需求確認後、開始設計畫面前","做完要驗收時需要一份對照基準"],"avoid_when":["一次性的小修改"],"viewer_sees":"觀眾不會看到這張表，但成片裡的每個鏡頭、每段字、每個聲音都有它存在的理由。","check":["有一張表列出：已確認的需求、依據、影響的執行範圍、助手的建議、還要確認的事","表裡只列對這支片有實際影響的項目","用途→敘事結構與資訊量；對象→情境、語言、節奏；賣點→頁面狀態、鏡頭、文案；時長畫幅→鏡頭數與字幕密度；音樂旁白→節奏與停頓；資料口徑→取材與遮蔽；視覺方向→材質與轉場語氣","後面的視覺方向、鏡頭對應、分鏡、聲音與驗收都能指回表裡的某一列","這張表存成穩定的設計文件，驗收的人不必翻聊天紀錄猜"],"pairs_with":["pr-brief-agent-fills-first","pr-independent-final-review"],"pitfalls":["不要把它寫成固定的「某種對象→某種風格」對照表，每列都要有這個專案自己的依據"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"第 2 節（references/guided-free-creation.md）"}],"aliases":["requirement-decision-trace"],"verified":false},
  {"id":"pr-styleframe-before-motion","name":"先用靜態畫面定調再做動畫","kind":"principle","group":"plan","media":["code-animation","live-footage","slides","web"],"use_when":["新影片的視覺方向還沒定","有多個風格方向要選"],"avoid_when":["已有嚴格的品牌規範、明確的參考片，或使用者授權直接決定（記下跳過的理由）"],"viewer_sees":"決定方向時看到的是每個方向兩三張全尺寸的靜態關鍵畫面並排比較，而不是等一支算好的影片。","check":["文字方向最多 3 個，每個都寫了：名稱、一句視覺主張、3 到 5 個關鍵詞、字型／色彩／材質、鏡頭運動性格、適合的原因與代價","入圍的方向各做 2 到 3 張 1920×1080 的靜態關鍵畫面（例如開場、核心功能、收尾），用純 HTML 與 CSS，沒有為了提案去算影片","靜態畫面用的是產品真實的頁面素材或擷取到的視覺設定","截圖並排比過字型、色板、材質、構圖、光感、資訊密度","緩動與運鏡速度沒有只憑靜態畫面下結論；分不出來時另做一小段運動測試","方向確認後才進入鏡頭對應"],"pairs_with":["pr-personality-pick-one","pr-one-technique-one-lead"],"pitfalls":["用算好的影片做風格提案太貴，改方向的心理成本也高","參考片或參考圖描述的是某一類鏡頭的感覺，不是全片都要套；風格化的機位逐鏡決定，資訊密的清單鏡頭正面看比較好讀"],"notes":["顏色與字型的取用順序照我們的個人風格優先序：當次指示、個人風格設定檔、技能預設。"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"第 3 節（references/guided-free-creation.md）；阶段 1（references/pipeline.md）"}],"aliases":["styleframe-before-motion"],"verified":false},
  {"id":"pr-storyboard-release-gate","name":"分鏡確認後才開始製作","kind":"principle","group":"plan","media":["code-animation","live-footage","slides","web"],"use_when":["要開始寫動畫或剪輯之前","中途有人想重開已確認的問題時"],"avoid_when":["單一鏡頭的小修改"],"viewer_sees":"觀眾看到的成片每鏡只有一個主要動作，品牌字停得夠久，沒有重複的標語。","check":["分鏡表至少有：編號、時間、要傳達的功能或資訊、用哪個做法、主動作、素材來源、字幕與音效","每鏡只講一個主要動態","品牌字標落定後至少停 1 秒","批次動態結束後至少靜止 0.5 秒","沒有重複的標語，也沒有讓同一種動態反覆當主角","分鏡與設計文件確認後才做全量素材擷取與逐鏡製作","確認後不重開已定的業務或創意問題，只補實作必要的未決事項","確認過的簡報、決定表、視覺方向、對應表與分鏡存成一份文件，當作驗收基準"],"pairs_with":["pr-one-technique-one-lead","pr-hold-budget-first","pr-independent-final-review"],"pitfalls":["在分鏡確認前就做全量素材擷取，頁面狀態與範圍未定會重做","素材方向錯到逐鏡階段才發現，代價是整套場景報廢"],"notes":["畫面上的字照我們的規則只用腳本或講者真的講過的話；分鏡的字幕欄也只填這些。"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"第 6 節（references/guided-free-creation.md）；阶段 3、阶段 4 前置條件（references/pipeline.md）"}],"aliases":["storyboard-release-gate"],"verified":false},
  {"id":"pr-hold-budget-first","name":"先扣掉停留時間再排動作","kind":"principle","group":"timing","core":true,"media":["code-animation","live-footage","slides","web"],"use_when":["排時間軸時","覺得節奏太趕或被說「太快」時","排第一版時間表","示範操作（打字、篩選、點擊）","開場主角的動作"],"avoid_when":["卡拍的片，鏡頭邊界已由音樂決定時（仍要留停留，只是位置由拍點定）","刻意的快切段落（已在設計說明寫明）"],"viewer_sees":"每個重點出現後都停得夠久讓人看清；開場只有一個主角做完一個完整動作；全片沒有從頭動到尾不喘氣。","timing":{"seconds":[0.5,3],"ease":null,"beats":"停留 1 秒、批次收尾 0.5 秒、開場動作弧 3 秒以上"},"check":["每鏡的時間預算先扣掉停留與靜止，再排動作（不是排完動作才找空隙）","時間表裡每個鏡頭都有明寫的停留秒數，數值照 pr-hold-after-landing","開場主角的完整動作不少於 3 秒，而且只有一個主角；跟旁白走的片以旁白長度為準，不為了放慢而拉長無聲段","示範真人操作的鏡頭照真人速度，自己能照著畫面做一遍；一般打字機效果仍照既有的每字元約 0.035 秒","高能量鏡頭和穩節奏鏡頭交錯，沒有連續三個高能量鏡頭","把每個鏡頭當第一次看，列不出「沒看清」的地方"],"pairs_with":["pr-storyboard-release-gate","sc-promo-energy-arc","pr-personality-pick-one","pr-hold-after-landing"],"pitfalls":["節奏的修改是單向的：太快一定會被要求重做，放慢從來沒被否決過","動態排滿每一格，事後逐鏡補停留等於整條時間軸都要挪","製作者看太多次會覺得慢，第一次看的人幾乎總覺得快","跟旁白走的片子以旁白長度為準，不為了放慢而拉長無聲段"],"notes":["來源原值：示範打字每字約 0.1 秒、品牌字標落定後停 1 秒、成批收尾 0.5 秒。"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"阶段 3 第 4 點與常見坑（references/pipeline.md）"},{"key":"shotcraft","license":"Apache-2.0","ref":"references/aesthetic-rules.md R3"}],"aliases":["hold-budget-first","sc-principle-slower-first-draft"],"verified":false},
  {"id":"pr-deterministic-render","name":"每次算圖結果都要一樣","kind":"principle","group":"review","core":true,"media":["code-animation","web"],"use_when":["任何用程式產生的動畫","動畫裡需要「看起來隨機」的東西時"],"avoid_when":["即時互動的網頁（那裡可以用即時時鐘與亂數）"],"viewer_sees":"同一支片重算十次，每一格都一模一樣；沒有字型還沒載入就閃一下替代字的情況。","check":["沒有用到目前時間或沒給種子的亂數","所有「隨機」都來自固定種子的函式（例如 mulberry32），種子由元素的序號導出","字型在算圖開始前確定載入完成","單張貼圖的寬高不超過 4096px","大面積的模糊底圖是事先做好的圖，沒有在放大超過 1.2 倍的圖層上即時套模糊或背景模糊","連續變化的畫面寫成「時間→畫面」的純函式"],"pairs_with":["pr-self-check-frames","sc-voice-waveform-live","sc-collab-cursor-moves"],"pitfalls":["即時模糊疊在放大的圖層上會很慢，還可能出現色偏","只在預覽看起來正常不算數，要看算出來的檔"],"notes":["與我們 code-animation-video 的硬規則一致，可互相引用，不另立第二份。"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"阶段 5 第 6、7 點（references/pipeline.md）"}],"aliases":["deterministic-render"],"verified":false},
  {"id":"pr-one-relationship","name":"一張圖卡只講一種關係","kind":"principle","group":"plan","media":["code-animation","live-footage","slides"],"use_when":["決定某一段要用哪一種圖卡時"],"avoid_when":["段落本身沒有可視化的關係（那就不要硬加圖卡）"],"viewer_sees":"每張圖卡都能用一句「A → B → C」說完它在演什麼：東西累積所以數字變大、線先到所以點才出現、框先標出所以註解才拉出來。動的順序就是因果的順序。","check":["動手前先寫出這張卡的一句關係式（例如：卡片累積 → 數字跟著跳 → 一句結論）","每張卡分三段：建立場景、焦點改變、閱讀停留；三段在時間表上各有名字","同一畫面的元素不套同一種進場；進場方式要能說出為什麼是它","改變注意力用短動作（0.2–0.7 秒），閱讀用靜止","和相鄰的另一種圖卡比，說得出差別（例如：這張是累加，那張是比例）"],"pairs_with":["pr-hold-after-landing"],"pitfalls":["這和我們「每個效果要說得出理由」是同一件事，可直接當選卡前的自問"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-*/references/motion-spec.md（Relationship、Distinctness、Ordered beats 三節）"}],"aliases":["cm-kit-one-relationship"],"verified":false},
  {"id":"pr-face-and-caption-clear","name":"圖卡避開臉和字幕帶","kind":"principle","group":"staging","media":["code-animation","live-footage"],"use_when":["任何疊在講者畫面上或和講者並排的圖卡"],"avoid_when":["沒有講者的純動畫段（改成整格置中，只留最下面一成空白）"],"viewer_sees":"圖卡內容永遠落在上邊界和字幕帶之間。橫式時講者和內容各佔一半；直式時內容在上、講者在下，講者的整顆頭都在分界線和字幕帶之間。文字放在去背講者後面時，臉始終露出來。","check":["任何可讀的字都不進字幕帶（字幕帶位置照既有安全區設定）","講者的臉中心落在自己那一區的中央，裁切後頭頂與下巴都完整","直式不能左右對調的版面，改成原地推近再拉回","講者小圓窗固定放右上角，圖表或清單要讓位","位置由畫布尺寸與臉的位置推算，不寫死單一構圖"],"pairs_with":["cm-keyword-caption-build","cm-split-chart-presenter-swap"],"pitfalls":["安全區數值用我們既有的設定，不採用來源的數值","不因為這條而自動產生直式裁切版"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-*/scripts/builder.mjs 與各 effects 模組的版面註解"}],"aliases":["cm-kit-face-and-caption-clear"],"verified":false},
  {"id":"pr-purpose-before-motion","name":"先說出這個動作的用途","kind":"principle","group":"plan","core":true,"media":["code-animation","live-footage","slides","web"],"use_when":["任何一個要加動態的元素，動手前"],"avoid_when":["純裝飾、說不出用途的動作：直接不做"],"viewer_sees":"每個動作都看得出它在做六件事之一：引起注意、帶出順序、回應操作、營造氣氛、說明兩者關係、慶祝成果。","timing":{"seconds":[0,0],"ease":"用途決定緩動：回應要快而短、進場減速、退場加速、強調用縮放或顏色脈動、氣氛用慢而連續的正弦","beats":"動作落在旁白講到它的那一句"},"check":["每個補間在分鏡或註解裡寫得出用途，屬於六類之一：注意、順序、回應、氣氛、關係、慶祝","寫不出用途的補間數 = 0","同一個畫面每天會被看很多次（片頭、固定版型）→ 動作取該類時長的下限；只出現一次的高潮才可以做大"],"pairs_with":["pr-emotion-then-story-then-craft","pr-property-says-what"],"pitfalls":["把「看起來比較厲害」當成用途","背景已經很滿還加大動作：版面滿就動小的、版面空才動大的"],"lookup":{"用途→做法":{"引起注意":"縮放、顏色、脈動","帶出順序":"錯開、同一方向流動","回應操作":"立刻、短、減速","營造氣氛":"幅度小、連續、慢","說明關係":"位置與連線","慶祝":"回彈、粒子"},"動作六類":["出現","消失","狀態轉換","強調","回應","環境"]},"our_rule":"hyperframes/references/motion.md:36（只講轉場要有起因）；本目錄共用規則第 5 點","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/decision-framework.md〈The First Questions〉"}],"aliases":["purpose-before-motion"],"verified":false},
  {"id":"pr-emotion-then-story-then-craft","name":"先定感受再定動作","kind":"principle","group":"plan","media":["code-animation","live-footage","slides","web"],"use_when":["開始設計一格或一支片的動態之前"],"avoid_when":["只是修一個既有動作的數值"],"viewer_sees":"同一支片的動作有一致的情緒：安心的片平順可預期，歡樂的片有彈跳，緊急的片又快又直。","timing":{"seconds":[0,0],"ease":"緩動、時長、幅度都由想要的感受推出來，不是先挑曲線","beats":"情緒跟著腳本段落走"},"check":["分鏡寫了這一段要觀眾有什麼感受（一個詞）","每個動作說得出小故事的三段：鋪陳、動作、收尾","技術選擇（緩動、時長、路徑）排在前兩項之後才定"],"pairs_with":["pr-emotion-to-motion-map","pr-micro-story-four-beats"],"pitfalls":["先選特效再回頭找理由"],"lookup":{"感受→時長與緩動":{"安心":"0.3–0.4 秒、平緩曲線","驚喜愉快":"0.2–0.3 秒、帶回彈","緊急":"0.1–0.2 秒、俐落減速","平靜":"0.5–1.0 秒、正弦","驚訝":"0.15–0.3 秒、指數曲線","有把握":"0.2–0.4 秒、強減速"}},"our_rule":"hyperframes/references/gsap-easing-and-stagger.md:52（緩動性格對應情緒，沒有三步順序）","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/SKILL.md〈Three Pillars〉、director/core-philosophy.md〈Three Pillars〉"}],"aliases":["emotion-then-story-then-craft"],"verified":false},
  {"id":"pr-eight-step-preflight","name":"動手前的八個問題","kind":"principle","group":"plan","media":["code-animation","live-footage","slides","web"],"use_when":["每做一個新的動態元素之前，當成檢查表"],"avoid_when":["照目錄條目原樣套用、只換內容的時候（條目已經答完這八題）"],"viewer_sees":"不直接對應畫面；是設計順序。","timing":{"seconds":[0,0],"ease":"第五題決定：進場減速、退場加速","beats":"無"},"check":["依序答得出：想要的感受、動態性格、主要屬性、時長、緩動家族、誰是主角、配角與環境層、兩條三分之一規則","八題有任何一題空白就先補，不寫補間"],"pairs_with":["pr-purpose-before-motion","pr-one-third-distance","pr-one-third-elements"],"pitfalls":["跳過前兩題直接填數字"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/SKILL.md〈Quick Reference: 8-Step Checklist〉"}],"aliases":["eight-step-preflight"],"verified":false},
  {"id":"pr-duration-by-element-size","name":"時長看元素大小與份量","kind":"principle","group":"timing","media":["code-animation","live-footage","slides","web"],"use_when":["決定任何進退場、狀態切換的秒數"],"avoid_when":["跟著音樂拍點或旁白子句走的動作（以拍點為準）"],"viewer_sees":"小東西一閃就到位，大面板慢一點落定，整頁切換最慢；觀眾不覺得卡也不覺得突兀。","timing":{"seconds":[0.08,1.2],"ease":"不指定；見 ease-by-direction","beats":"一個動作在旁白一個子句內做完"},"check":["網頁與簡報：提示泡泡 0.08–0.12 秒、按鈕與開關 0.12–0.18、圖示切換 0.15–0.25、卡片進出 0.2–0.35、對話框 0.3–0.4、換頁 0.4–0.6、戲劇性揭示 0.6–1.2、環境循環 2–20 秒","影片格（觀眾不能操作）：照既有規則放大——快動作 0.3–0.6 秒、一般進場 0.6 秒、厚重面板 0.8–1.0 秒；比例關係不變（越大越慢）","對話框低於 0.3 秒、換頁低於 0.4 秒 → 判定太快","同一類元素的時長全片一致"],"pairs_with":["pr-distance-scales-duration","pr-weight-heavy-slow-light-fast","pr-enter-longer-than-exit"],"pitfalls":["把互動介面的毫秒數直接搬進影片，結果看起來像閃一下","所有元素同一個時長"],"lookup":{"互動回應上限":{"滑過":"0.1 秒內","按下":"0.15 秒內","放開落定":"0.2–0.3 秒","錯誤搖晃":"0.3–0.4 秒","長按":"0.5–0.8 秒","開始拖曳":"0.05 秒內"}},"our_rule":"code-animation-video/references/motion-design.md:44-48（影片格的秒數）；hyperframes/references/motion.md:7（快動作 0.3–0.6 秒）","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/SKILL.md〈Duration Table〉、reference/timing-easing-tables.md〈Duration by Element Type〉"}],"aliases":["duration-by-element-size"],"verified":false},
  {"id":"pr-distance-scales-duration","name":"移動越遠時間越長","kind":"principle","group":"timing","media":["code-animation","live-footage","slides","web"],"use_when":["同一類元素要走不同距離時"],"avoid_when":["距離差不到兩倍"],"viewer_sees":"走遠的元素慢一點到，走近的快一點到，看起來速度相近而不是忽快忽慢。","timing":{"seconds":[0,0],"ease":"同一條曲線，只改時長","beats":"無"},"check":["以 100 px 為基準 1 倍：50 px 0.8 倍、200 px 1.3 倍、300 px 1.5 倍、400 px 1.6 倍、整個畫面 1.8–2.0 倍","同一群元素的『距離÷時長』最大與最小相差不超過 2 倍"],"pairs_with":["pr-duration-by-element-size","pr-one-third-distance"],"pitfalls":["距離加倍就把時間也加倍：會拖"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/SKILL.md〈Duration Table〉Distance scales duration、reference/timing-easing-tables.md〈Distance-Duration Scaling〉"}],"aliases":["distance-scales-duration"],"verified":false},
  {"id":"pr-enter-longer-than-exit","name":"進場慢一點退場快一點","kind":"principle","group":"timing","core":true,"media":["code-animation","live-footage","slides","web"],"use_when":["同一個元素有進也有退","同一個場景內要把一組東西換成另一組"],"avoid_when":["退場本身就是重點（例如告別畫面）","A 模式格與格之間（那裡的離場就是轉場，不另做退場）"],"viewer_sees":"東西出現時看得清楚它怎麼來，離開時乾脆不拖。","timing":{"seconds":[0.15,0.6],"ease":"進場減速、退場加速","beats":"退場要在下一句開始前做完"},"check":["退場約是進場的一半：退場 0.35–0.55 秒對進場 0.7–1.25 秒","進場用減速曲線（expo.out 一類），退場用加速曲線（power3.in 一類）；退場是一個連續動作，不是滑一下、停住、再離開","下一個內容在上一個離場開始後 0.1–0.3 秒內就開始，畫面不出現空白格","大面板或鏡頭移動用兩端都緩的曲線（power2.inOut），0.8–1.1 秒","同一時間在動的群組不超過三個","逐格製作的講解片只有最後一格有退場，其他格的退場就是格與格之間的轉場","會被拿來當封面或截圖的片不做退場，停在最後畫面上"],"pairs_with":["pr-ease-by-direction","sc-blur-slide","lm-cursor-press"],"pitfalls":["進退場用同一個時長同一條曲線倒放","對應我們 motion-design 的 enter／exit／move 三條曲線：expo.out≈enter、power3.in≈exit、expo.inOut 比 move 更陡，長片用 move 較穩"],"notes":["來源原值：原則來源說退場是進場的 65–75%；範本來源是離場 0.3–0.5 秒對進場 0.7–1.0 秒，小記號用 back.out(2.4–3)。合併後照既有的比例；小記號要彈時用既有的 back.out(2.2)、0.45 秒，而且回彈不是預設。"],"our_rule":"code-animation-video/references/motion-design.md:56；hyperframes/references/motion.md:12","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/SKILL.md〈Duration Table〉Enter > Exit、reference/timing-easing-tables.md〈Enter vs. Exit〉、patterns/entrance-exit.md〈Exit Strategies〉"},{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-*（各範本一致：power3.in 離場、expo.out 進場、expo.inOut 搬移、back.out 給小記號）"}],"aliases":["enter-longer-than-exit","lm-kit-fast-out-slow-in"],"verified":false},
  {"id":"pr-ease-by-direction","name":"進場減速退場加速","kind":"principle","group":"ease","core":true,"media":["code-animation","live-footage","slides","web"],"use_when":["替任何有起點和終點的動作選緩動"],"avoid_when":["等速才是重點的運動：旋轉、進度條、計時、漂移"],"viewer_sees":"東西進來時快出發慢落地，離開時慢起步快消失，場內移動兩頭都緩，循環的東西像呼吸一樣沒有接縫。","timing":{"seconds":[0,0],"ease":"見 lookup 對照表","beats":"無"},"check":["進場補間的緩動屬於減速家族（.out）","退場屬於加速家族（.in）","場內從 A 移到 B 用兩端緩（.inOut）","循環用 sine.inOut","位置、縮放用線性（none）的補間數 = 0；線性只允許出現在旋轉、進度、計時、等速漂移","同一個場景不是所有補間都用同一條曲線"],"pairs_with":["pr-overshoot-budget","pr-personality-pick-one"],"pitfalls":["該減速的進場用了兩端緩，感覺拖：同樣秒數下減速曲線看起來比較快","線性位移看起來像機器"],"lookup":{"情境→GSAP 緩動":{"進場、揭示":"power3.out 或 expo.out","退場":"power3.in","場內移動、翻面、變形":"power2.inOut","環境循環":"sine.inOut","旋轉、進度、計時":"none"},"業界曲線（貝茲四個數）":{"場內預設":[0.2,0,0,1],"強調式進場":[0.05,0.7,0.1,1],"退場加速":[0.3,0,1,1],"純減速進場":[0,0,0,1],"行動系統預設":[0.25,0.1,0.25,1],"柔和漂浮":[0.4,0,0.2,1],"回彈落定":[0.175,0.885,0.32,1.275],"強烈彈性":[0.68,-0.55,0.265,1.55]}},"our_rule":"code-animation-video/references/motion-design.md:33-38、116；hyperframes/references/motion.md:10；hyperframes/references/gsap-easing-and-stagger.md:31","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/SKILL.md〈Easing Selection〉〈Quality Rules〉、director/disney-principles.md〈6. Slow In and Slow Out〉、reference/timing-easing-tables.md〈Easing: Directional Rules〉"}],"aliases":["ease-by-direction"],"verified":false},
  {"id":"pr-overshoot-budget","name":"回彈多少看情境","kind":"principle","group":"ease","core":true,"media":["code-animation","live-footage","slides","web"],"use_when":["考慮要不要讓東西衝過頭再彈回來"],"avoid_when":["錯誤、警告、嚴肅或高級感的畫面：一律 0"],"viewer_sees":"成功時輕輕彈一下，慶祝時彈得明顯，錯誤與高級感的畫面完全不彈。","timing":{"seconds":[0.2,0.9],"ease":"回彈只加在位置與縮放，不加在透明度和顏色","beats":"回彈的最高點對在音效或重音"},"check":["回彈量：成功 5–10%、一般回應 2–5%、慶祝 15–25%、錯誤 0、高級感 0","任何回彈超過 25% → 判定壞掉","時長很短（0.15 秒以下）又加回彈 → 判定像故障，拿掉其中一個","我們的預設是不彈：全片有回彈的補間佔比不超過兩成，除非腳本明講是俏皮風格"],"pairs_with":["pr-personality-pick-one","pr-material-sets-bounce"],"pitfalls":["每個東西都彈，等於沒有重點","回彈拖太久：提高阻尼"],"lookup":{"彈簧手感（剛性／阻尼）":{"很硬":"400 以上／25–30","標準":"250–350／18–24","有彈性":"150–250／10–15","很彈":"100–200／5–10","溫和":"100–150／20–25"}},"our_rule":"hyperframes/references/gsap-easing-and-stagger.md:33、131-136；hyperframes/references/motion.md:11；code-animation-video/references/motion-design.md:42-50","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/reference/timing-easing-tables.md〈Overshoot Budget〉〈Spring Parameters〉、reference/troubleshooting.md〈Personality Mistakes〉"}],"aliases":["overshoot-budget"],"verified":false},
  {"id":"pr-weight-heavy-slow-light-fast","name":"重的慢輕的快","kind":"principle","group":"timing","media":["code-animation","live-footage","slides","web"],"use_when":["同一畫面有大小差很多的元素"],"avoid_when":["刻意要讓大東西顯得輕盈的俏皮風格"],"viewer_sees":"大面板沉穩地落下不彈，小徽章輕快地跳出來。","timing":{"seconds":[0.08,0.8],"ease":"重的阻尼高不回彈，輕的反應快可小回彈","beats":"無"},"check":["重（整頁、對話框、遮罩）0.3–0.5 秒、回彈 0","中（卡片、面板）0.2–0.35 秒、回彈 3–5%","輕（提示、徽章、圖示）0.08–0.2 秒、回彈 5–15%","影片格換算：重 0.8–1.0 秒、中 0.6 秒、輕 0.35–0.45 秒","畫面上最大的元素不是最快的那個"],"pairs_with":["pr-duration-by-element-size","pr-overshoot-budget"],"pitfalls":["大面板用了徽章的彈跳"],"our_rule":"code-animation-video/references/motion-design.md:44-48（部分）","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/SKILL.md〈Weight Classification〉、director/disney-principles.md〈9. Timing〉"}],"aliases":["weight-heavy-slow-light-fast"],"verified":false},
  {"id":"pr-material-sets-bounce","name":"材質決定動起來的樣子","kind":"principle","group":"ease","media":["code-animation","live-footage","slides","web"],"use_when":["畫面上的東西代表真實材質：金屬、橡膠、水、紙、煙、玻璃"],"avoid_when":["抽象介面元素"],"viewer_sees":"金屬件沉穩不彈，橡膠快而有彈性，水慢而帶一點回盪，紙片輕輕落定，煙最慢。","timing":{"seconds":[0,0],"ease":"見 check 的倍率","beats":"無"},"check":["時長倍率與回彈：硬（金屬石頭）1.2 倍、0；彈（橡膠膠體）0.8 倍、15–25%；流體 1.5 倍、5%；紙 1.0 倍、3–5%；氣體 2.0 倍、0；玻璃 0.9 倍、0","同一個物件全片用同一組倍率"],"pairs_with":["pr-overshoot-budget","pr-squash-and-stretch"],"pitfalls":["所有材質都用同一條曲線"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/SKILL.md〈Easing Selection〉Material-based easing、reference/timing-easing-tables.md〈Material-Based Easing〉"}],"aliases":["material-sets-bounce"],"verified":false},
  {"id":"pr-three-motion-layers","name":"主動作配角與環境三層","kind":"principle","group":"staging","media":["code-animation","live-footage","slides","web"],"use_when":["一個場景看起來扁平、便宜"],"avoid_when":["要讓人讀字的停留段：只留一種很小的環境動態，甚至完全靜止","標題與介面：不用呼吸、漂浮當作動態（既有規則認定這看起來像套版）"],"viewer_sees":"觀眾跟著一個主動作看，旁邊有小一號的連帶反應（影子、圖示），背景有幾乎察覺不到的動靜。","timing":{"seconds":[0,0],"ease":"配角用和主動作不同的緩動","beats":"配角比主動作晚 0.05–0.1 秒"},"check":["幅度：主動作 100%、配角 30–50%、環境 10–20%","配角起點比主動作晚 0.05–0.1 秒","環境層連續而慢，不算在同時動的名額裡，但總能量不超過主動作的兩成","每個場景同一時刻只有一個主動作","取捨：來源要求三層都要有；我們只要求主動作加配角，環境層是選配，落定後停住優先於硬加漂移"],"pairs_with":["pr-secondary-action","ambient-breathing-pulse","pr-one-third-elements"],"pitfalls":["環境層搶戲","只有主動作，看起來單薄"],"our_rule":"code-animation-video/references/motion-design.md:87-92（畫面上永遠有點動靜）；與 hyperframes/references/motion.md:32 有取捨","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/SKILL.md〈Three Pillars〉Three motion layers、director/core-philosophy.md〈Three Motion Layers〉、patterns/ambient-continuous.md〈Combining Ambient Layers〉"}],"aliases":["three-motion-layers"],"verified":false},
  {"id":"pr-one-third-distance","name":"位移不超過畫面三分之一","kind":"principle","group":"staging","media":["code-animation","live-footage","slides","web"],"use_when":["元素要走很長一段路"],"avoid_when":["刻意的全畫面轉場"],"viewer_sees":"長距離移動中途會轉向、變速或走弧線，不是一條直線衝到底。","timing":{"seconds":[0,0],"ease":"中途加關鍵影格改方向或速度","beats":"無"},"check":["單一補間的位移 ≤ 畫面寬（或高）的三分之一：1920 寬就是 640 px","超過就拆成兩段以上，中途有方向、速度或弧度變化","容器越大位移比例越小：寬 400 以下最多 20%、400–800 最多 25%、800–1200 最多 20%、1200 以上最多 15%"],"pairs_with":["pr-arcs-not-straight-lines","pr-distance-scales-duration"],"pitfalls":["從畫面外一路直線滑到中央"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/SKILL.md〈Choreography Essentials〉1/3 Rule (distance)、director/core-philosophy.md〈The 1/3 Screen Rule〉、director/context-adaptation.md〈Responsive Motion〉"}],"aliases":["one-third-distance"],"verified":false},
  {"id":"pr-one-third-elements","name":"同時在動的不超過三分之一","kind":"principle","group":"staging","core":true,"media":["code-animation","live-footage","slides","web"],"use_when":["一個畫面有三個以上會動的元素"],"avoid_when":["刻意的全體爆發（一支片一次）"],"viewer_sees":"東西一個接一個動，第一個快落定時第三個才出發；任何時刻眼睛都知道看哪裡。","timing":{"seconds":[0,0],"ease":"同一群用同一家族的緩動","beats":"無"},"check":["任一時刻正在動的元素數 ≤ 會動元素總數的三分之一","同時動的上限 2–3 個（環境層不算）","每個時刻只有一個主角動作","抽樣檢查：每 0.1 秒數一次正在補間中的元素"],"pairs_with":["pr-stagger-budget","pr-staging-one-focus"],"pitfalls":["全部一起淡入","兩個主角同時動"],"our_rule":"code-animation-video/references/motion-design.md:115、118（反模式的寫法，沒有數字）","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/SKILL.md〈Choreography Essentials〉1/3 Rule (elements)、director/core-philosophy.md〈The Attention Budget〉"}],"aliases":["one-third-elements"],"verified":false},
  {"id":"pr-stagger-budget","name":"錯開的總長不超過半秒","kind":"principle","group":"timing","core":true,"media":["code-animation","live-footage","slides","web"],"use_when":["一排、一格格或一串東西依序出現"],"avoid_when":["每一項要等旁白唸到才出現的清單：照旁白時間，不套這條"],"viewer_sees":"一串項目像波浪一樣很快地依序到位，不是一個一個慢慢等。","timing":{"seconds":[0.02,0.6],"ease":"每一項同一條曲線，只差開始時間","beats":"整串在一個子句內到位"},"check":["整串錯開的總長（最後一項的開始時間減第一項）≤ 0.5 秒","間隔：細密串接（清單、格子）0.02–0.04 秒、總長 0.2 內；一般（卡片、面板、導覽）0.05–0.1、總長 0.4 內；戲劇性（主視覺）0.1–0.2、總長 0.6 內；波浪（圖表）0.03–0.06、總長 0.5 內","項目多就縮短間隔，不延長總長：用 GSAP stagger 的 amount 固定總長","手機畫面再減三成"],"pairs_with":["pr-stagger-direction","pattern-list-stagger"],"pitfalls":["十幾個項目每個隔 0.2 秒，要等兩三秒","每一項用不同曲線"],"our_rule":"hyperframes/references/motion-principles.md:10；code-animation-video/references/motion-design.md:54；hyperframes/references/motion.md:12","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/SKILL.md〈Choreography Essentials〉Stagger budgets、reference/timing-easing-tables.md〈Stagger Patterns〉"}],"aliases":["stagger-budget"],"verified":false},
  {"id":"pr-stagger-direction","name":"錯開的方向跟著內容走","kind":"principle","group":"timing","media":["code-animation","live-footage","slides","web"],"use_when":["決定一群東西從哪一個先動"],"avoid_when":["只有一兩個元素，不成串的時候"],"viewer_sees":"清單由上往下、主視覺由中心往外、圖表像波浪、退場反著來。","timing":{"seconds":[0,0],"ease":"全體同一家族；可以只讓最後一項帶一點回彈當句點","beats":"無"},"check":["清單與格子：閱讀順序","主視覺、漣漪：中心往外","有機、粒子感：隨機（要帶種子）","圖表長條：波浪","退場、返回：反向","一群裡只變開始時間，不變曲線","從觸發點出發：近的先動、遠的後動"],"pairs_with":["pr-stagger-budget","pr-shared-trigger-origin"],"pitfalls":["照 DOM 順序而不是重要性或閱讀順序"],"lookup":{"內容→GSAP stagger.from":{"清單":"start","主視覺":"center","退場":"end","粒子感":"random（帶種子的自訂函式）","由兩側往內":"edges"}},"our_rule":"hyperframes/references/gsap-easing-and-stagger.md:150-176（GSAP stagger 的 from 參數，沒有對照內容）；hyperframes/references/motion-principles.md:10","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/choreography.md〈Stagger Patterns〉、patterns/multi-element.md〈Group Rules〉〈Shared Origin〉、reference/timing-easing-tables.md〈Stagger Patterns〉Direction"}],"aliases":["stagger-direction"],"verified":false},
  {"id":"pr-overlap-ratio","name":"前後動作重疊多少","kind":"principle","group":"timing","media":["code-animation","live-footage","slides","web"],"use_when":["兩個動作要接起來"],"avoid_when":["兩個動作之間要讓觀眾讀字（那裡要完全停住，不重疊）"],"viewer_sees":"前一個還沒做完，下一個就開始；重疊越多越流暢、越急。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"check":["重疊比例：0% 有條理、25% 俐落（預設）、50% 流暢、75% 急促有活力","完全不重疊的連續補間不超過三個（否則像機器人）","全部同時開始 → 判定便宜，至少錯開"],"pairs_with":["pr-stagger-budget","pr-follow-through-overlap"],"pitfalls":["全部依序排隊","全部同時"],"our_rule":"hyperframes/references/motion.md:12（下一個在前一個做到 30–50% 時開始）","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/multi-element.md〈Timing Overlap〉"}],"aliases":["overlap-ratio"],"verified":false},
  {"id":"pr-hero-leads-same-origin","name":"主角先動同群同方向","kind":"principle","group":"staging","media":["code-animation","live-footage","slides","web"],"use_when":["一組東西一起進場"],"avoid_when":["不同群組、不同場景：要換方向與節奏，避免每場都一樣"],"viewer_sees":"最重要的那個先動、位移最大、最搶眼；同一群的其他東西從同一個方向跟進，幅度都小一號。","timing":{"seconds":[0,0],"ease":"主角用最搶眼的緩動，配角各方面都收一點","beats":"主角對在旁白的關鍵詞"},"check":["主角的位移量是這一群裡最大的","同一群元素的進場方向一致（方向種類 = 1）","取捨：我們的既有規則要求同一場景不要全部同方向；解法是『同一群一致、不同群或不同場景換方向』，一個場景最多兩種方向","全片的進場方向不超過三種"],"pairs_with":["pr-counter-motion","pr-stagger-direction"],"pitfalls":["上下左右各來一個，畫面變亂","每個場景都是同一個方向的滑入"],"our_rule":"hyperframes/references/motion-principles.md:10（最重要的先動）；與 hyperframes/references/motion-principles.md:7 有取捨","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/SKILL.md〈Choreography Essentials〉Coordinated entry、director/choreography.md〈Coordinated Entry Rules〉"}],"aliases":["hero-leads-same-origin"],"verified":false},
  {"id":"pr-counter-motion","name":"配角往反方向輕輕動","kind":"principle","group":"ease","media":["code-animation","live-footage","slides","web"],"use_when":["主角有明顯的位移、縮放或旋轉"],"avoid_when":["畫面已經很滿"],"viewer_sees":"主角往右進來時背景微微往左；主角放大時影子變小；主角抬起時影子散開變淡。","timing":{"seconds":[0,0],"ease":"和主角同時開始、同一條曲線","beats":"和主角同步"},"check":["反向幅度是主角的 20–30%（縮放對影子 10–20%、旋轉對環境 15–25%）","反向動作和主角同時開始、同時結束","一個場景只對主角做，不對每個元素做"],"pairs_with":["pr-hero-leads-same-origin","pr-depth-by-speed"],"pitfalls":["反向幅度太大，變成兩個主角"],"lookup":{"主角→反向":{"往右滑":"背景往左 20–30%","放大":"影子縮小或散開","抬起":"影子下沉變淡","順時針轉":"環境逆時針","展開":"旁邊的被擠縮"}},"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/choreography.md〈Counter-Motion〉、patterns/multi-element.md〈Counter-Motion〉"}],"aliases":["counter-motion"],"verified":false},
  {"id":"pr-scene-three-phases","name":"一段動作分鋪陳動作收尾","kind":"principle","group":"timing","media":["code-animation","live-footage","slides","web"],"use_when":["安排一個場景或一段連續動作的時間"],"avoid_when":["不到一秒的小回應動作（按鈕、開關）"],"viewer_sees":"先把場面擺好，中段是主角的重頭戲，後段落定、連帶反應、讓人喘口氣。","timing":{"seconds":[0,0],"ease":"無","beats":"重頭戲對在這一段旁白的重點"},"check":["時間佔比：鋪陳 20–30%、主要動作 30–40%、收尾 30–40%","收尾後留 0.1–0.2 秒靜止才有新動作","我們既有的分法（進場約前 30%、停留 30–70%、收尾 70% 以後）與此一致，影片照既有的"],"pairs_with":["pr-micro-story-four-beats","pr-hold-after-landing"],"pitfalls":["所有東西第一秒擺完，之後不動：變成投影片"],"our_rule":"hyperframes/references/motion-principles.md:9；code-animation-video/references/motion-design.md:65","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/choreography.md〈Sequence Structure〉、director/core-philosophy.md〈Pillar 2: Visual Narrative〉"}],"aliases":["scene-three-phases"],"verified":false},
  {"id":"pr-micro-story-four-beats","name":"一個動作的四拍","kind":"principle","group":"timing","media":["code-animation","live-footage","slides","web"],"use_when":["設計單一個比較長的動作（0.4 秒以上）"],"avoid_when":["0.15 秒以下的回應與滑過效果：只留動作與落定"],"viewer_sees":"先往反方向縮一下，接著是主要動作，旁邊的東西跟著反應，最後落定。","timing":{"seconds":[0.1,1.2],"ease":"預備用減速、主要動作依情緒、落定用回彈或減速","beats":"主要動作的峰值對拍點"},"check":["四拍佔比依總長：0.1–0.2 秒＝動作 60–70%、落定 30–40%（沒有預備和反應）；0.2–0.4 秒＝預備 10–15%、動作 40–50%、反應 10–15%、落定 25–30%；0.4–0.8 秒＝15–20／30–40／15–20／20–25；0.8 秒以上＝20／30–35／15–20／25–30","反應的延遲：影子 0.05–0.1 秒、旁邊的元素 0.05–0.15 秒、環境 0.1–0.2 秒","落定至少 0.05 秒"],"pairs_with":["pr-anticipation","pr-follow-through-overlap","pr-scene-three-phases"],"pitfalls":["簡單的開關也硬加四拍"],"lookup":{"常見小故事":{"揭示":"周圍變暗、主體先縮到 95% → 放大到 100% 並完全顯現 → 周圍讓位 → 落定","離開":"先縮到 98% → 離場 → 旁邊補位 → 版面落定","變身":"先抖動 → 變形 → 次要元素出現 → 新狀態呼吸","慶祝":"先壓縮 0.05–0.1 秒 → 爆開（放大、粒子）→ 落定 → 平靜地留在成功狀態"},"多拍的走法":["堆疊：低 → 升 → 峰 → 落定","循環：出發 → 峰 → 回來 → 重複","衝擊：突然動作 → 漣漪 → 慢慢落定"]},"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/narrative-structure.md〈Four-Act Structure〉〈Scaling to Duration〉〈Common Patterns〉"}],"aliases":["micro-story-four-beats"],"verified":false},
  {"id":"pr-shared-trigger-origin","name":"同一個起因的連動一起出發","kind":"principle","group":"timing","media":["code-animation","live-footage","slides","web"],"use_when":["一個事件（點擊、落地、數字跳動）帶動好幾個元素"],"avoid_when":["刻意要表現先後因果的連鎖反應（那是錯開，不是同時出發）"],"viewer_sees":"幾個東西幾乎同時從觸發點動起來，但到位時間可以有先後。","timing":{"seconds":[0,0.05],"ease":"同一家族","beats":"一起對在觸發的那一拍"},"check":["所有連動元素的開始時間差 ≤ 0.05 秒","到位時間可以不同","動作方向從觸發點往外"],"pairs_with":["pr-stagger-direction"],"pitfalls":["連動的東西晚半秒才動，看不出因果"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/choreography.md〈Shared Motion Events〉"}],"aliases":["shared-trigger-origin"],"verified":false},
  {"id":"pr-lead-the-eye","name":"用動作帶視線","kind":"principle","group":"staging","media":["code-animation","live-footage","slides","web"],"use_when":["要觀眾接下來看某個位置"],"avoid_when":["畫面上只有一個元素，視線沒有別處可去"],"viewer_sees":"目標先動、背景後動；或一個動作最後停在重點上；或有東西朝行動按鈕的方向指過去。","timing":{"seconds":[0,0],"ease":"無","beats":"視線到位後才開始講這個重點"},"check":["四種手法擇一：目標先於背景動、動作最後落在焦點上、周邊只留很小的連續動靜、朝目標方向的指向動作","動作的終點座標落在要看的元素上或旁邊（距離不超過該元素寬度）"],"pairs_with":["pr-staging-one-focus","pr-direction-has-meaning"],"pitfalls":["動作把視線帶到沒有內容的地方"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/choreography.md〈Attention Direction〉"}],"aliases":["lead-the-eye"],"verified":false},
  {"id":"pr-depth-by-speed","name":"前景快背景慢做出深度","kind":"principle","group":"staging","media":["code-animation","live-footage","slides","web"],"use_when":["畫面有前中後景要一起移動"],"avoid_when":["文字層：文字不做視差","手機直式畫面","要讓人讀字的時候"],"viewer_sees":"鏡頭移動時前景移得多、背景移得少，平面畫面有了遠近。","timing":{"seconds":[0,0],"ease":"各層同一條曲線、同時開始","beats":"無"},"check":["位移倍率：前景 1.0、中景 0.5、背景 0.2、最遠 0.1","層數不超過三層（超過兩層的視差容易讓人頭暈，要給替代）","捲動驅動的總位移小於 100 px；滑鼠驅動前景最多 10–20 px、背景反向 5–10 px"],"pairs_with":["ambient-parallax","pr-counter-motion"],"pitfalls":["各層速度一樣，沒有深度","背景比前景快"],"our_rule":"hyperframes/references/motion-principles.md:14（只提到可以做視差）","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/choreography.md〈Depth Through Speed〉、patterns/ambient-continuous.md〈Parallax〉"}],"aliases":["depth-by-speed"],"verified":false},
  {"id":"pr-exit-entry-continuity","name":"退場與下一個進場接得上","kind":"principle","group":"staging","media":["code-animation","live-footage","slides","web"],"use_when":["一個東西離開、另一個接著進來"],"avoid_when":["刻意用硬切製造節奏斷點的段落"],"viewer_sees":"眼睛順著離開的方向，剛好接到下一個出現的東西。","timing":{"seconds":[0.1,0.15],"ease":"成對的進退場用同一家族","beats":"無"},"check":["退場的終點靠近下一個進場的起點","退與進重疊 0.1–0.15 秒","成對的進退場緩動家族相同（加速對減速）","影片格：場與場之間的交接照既有規則由轉場負責，不另做退場"],"pairs_with":["pr-enter-longer-than-exit","pattern-page-forward"],"pitfalls":["退場往左、進場從上方，視線被甩開"],"our_rule":"code-animation-video/references/motion-design.md:57、96-97（場景要重疊、物件延續）；hyperframes/references/motion.md:100","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/entrance-exit.md〈Entrance-Exit Continuity〉"}],"aliases":["exit-entry-continuity"],"verified":false},
  {"id":"pr-personality-pick-one","name":"一支片只選一種動態性格","kind":"principle","group":"plan","media":["code-animation","live-footage","slides","web"],"use_when":["開始一支片、一份簡報或一個網站的動態設計","新片開始寫動畫前決定全片的緩動、時長、彈性","覺得各鏡頭的動態像拼湊時"],"avoid_when":["使用者已經給了參考片或指定風格（照參考的動態性格，不另外挑）"],"viewer_sees":"整支片的動作像同一個人做的：要嘛俏皮、要嘛沉穩高級、要嘛乾淨專業、要嘛有衝勁。","timing":{"seconds":[0.1,0.8],"ease":"每種性格一條招牌曲線，見 lookup","beats":"無"},"check":["先把主題放到兩條軸上：能量（沉穩到高能）決定時長與回彈幅度；調性（嚴肅到活潑）決定路徑曲直與配角動作多寡。用三個詞形容成片的動態，和主題的形容詞對得上","全片九成以上的補間屬於同一種性格；借用別種性格的時刻不超過一成，而且有理由","沒指定時用不回彈的平順落定","同一套設定同時管進場、轉場與停留節奏，全片沒有混用兩套","各性格的自查：俏皮＝不是每個都彈、回彈不超過 25%；高級＝不能細到看不見或慢到像在等；專業＝不能每個動作一模一樣；衝勁＝不能處處最大、要有落定","使用者口述的形容詞優先於從畫面推斷的；個別條目標明的關鍵參數優先於性格預設"],"pairs_with":["pr-three-constants","pr-emotion-to-motion-map","pr-overshoot-budget","pr-styleframe-before-motion","pr-hold-budget-first"],"pitfalls":["性格混用","性格切換時硬切，要緩進","使用者口述的形容詞優先於從畫面推斷的","預設值和個別鏡頭卡的關鍵參數衝突時，鏡頭卡贏"],"notes":["來源的起點數值（只當相對關係，影片的時長照既有規則）：專業約 0.7 秒不彈；精緻約 1.6 秒、過衝不超過 2%；活力約 0.6 秒、過衝 12%；活潑約 0.9 秒、過衝 8%；平靜約 1.4 秒、對稱緩入緩出不彈；親和約 0.87 秒、過衝 4%。"],"lookup":{"俏皮":{"時長秒":[0.15,0.3],"緩動":"back.out","回彈":"10–20%","路徑":"弧線","擠壓伸展":"撞擊時用","進場":"從下方彈上來","適合":"兒童、休閒、慶祝、導覽"},"高級":{"時長秒":[0.35,0.6],"緩動":"貝茲 0.4,0,0.2,1","回彈":"0","路徑":"平滑曲線、細微視差","擠壓伸展":"不用","進場":"慢淡入加 98%→100% 縮放","適合":"時尚、金融、作品集、長文"},"專業":{"時長秒":[0.2,0.4],"緩動":"貝茲 0.2,0,0,1","回彈":"0–3%","路徑":"多為直線","擠壓伸展":"不用","進場":"側滑加淡入","適合":"企業、儀表板、醫療、銀行"},"衝勁":{"時長秒":[0.1,0.25],"緩動":"expo.out 或彈性","回彈":"15–30%","路徑":"大弧線、斜向、大位移","擠壓伸展":"誇張地用","進場":"從邊緣啪地進來加回彈","適合":"遊戲、運動、音樂、活動"},"三檔時長秒（快／標準／慢）":{"俏皮":[0.15,0.25,0.4],"高級":[0.35,0.5,0.8],"專業":[0.2,0.3,0.45],"衝勁":[0.1,0.18,0.3]}},"our_rule":"hyperframes/references/gsap-easing-and-stagger.md:37、131-136；hyperframes/references/motion.md:11（用阻尼比分級，沒有四種性格的整組數值）","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/SKILL.md〈Motion Personality〉、director/motion-personality.md、reference/troubleshooting.md〈No Personality〉〈Personality Mistakes〉"},{"key":"shotcraft","license":"Apache-2.0","ref":"阶段 1「品牌→動效參數推導」（references/pipeline.md）"}],"aliases":["personality-pick-one","brand-motion-tokens"],"verified":false},
  {"id":"pr-three-constants","name":"全片定三個常數","kind":"principle","group":"plan","media":["code-animation","live-footage","slides","web"],"use_when":["一支片或一個網站開工時"],"avoid_when":["只做單一個獨立小動畫，不成一支片或一個站"],"viewer_sees":"看幾個畫面就認得出是同一支片：同一種落定方式、同幾種速度、同一種進場。","timing":{"seconds":[0,0],"ease":"一條招牌曲線用在八成的動作","beats":"無"},"check":["定好三件事並寫在時間軸開頭：一條招牌緩動（用在 80% 的補間）、三檔時長（快／標準／慢）、一種主要進場方式","全片用到的時長數值種類 ≤ 5、緩動種類 3 種左右","取捨：我們的既有規則反對每個場景同一種進場；做法是『主要進場佔六到七成，其餘是刻意的變化』，標題進場在片內要有變化"],"pairs_with":["pr-personality-pick-one","pr-same-thing-same-motion"],"pitfalls":["每個場景各調各的數值","把一致做成千篇一律"],"our_rule":"hyperframes/references/gsap-easing-and-stagger.md:54-69（時間軸 defaults）；code-animation-video/references/motion-design.md:24；與 hyperframes/references/motion.md:20、32 有取捨","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/SKILL.md〈Motion Personality〉Brand Motion Identity、director/motion-personality.md〈Brand Motion Identity〉"}],"aliases":["three-constants"],"verified":false},
  {"id":"pr-emotion-to-motion-map","name":"情緒對應到動作的樣子","kind":"principle","group":"plan","media":["code-animation","live-footage","slides","web"],"use_when":["腳本某一段有明確情緒"],"avoid_when":["說明步驟或資料的中性段落（沒有要傳達情緒）"],"viewer_sees":"開心的段落東西往上彈、走弧線；平靜的段落慢而流暢；緊急的段落又直又快；難過的段落慢慢往下。","timing":{"seconds":[0.1,1.2],"ease":"見 lookup","beats":"情緒段落的切換對在腳本的轉折"},"check":["每一段的動作特徵、路徑、緩動、時長落在 lookup 對應那一列的範圍","強度三級：低（細微透明度、極小位移）用在環境與例行；中用在多數互動；高（大位移）只用在錯誤、慶祝、開場","影片格的秒數照既有規則放大，路徑與緩動家族照表"],"pairs_with":["pr-personality-pick-one","pr-direction-has-meaning"],"pitfalls":["嚴肅內容用了彈跳","每一段都是高強度"],"lookup":{"開心":["彈跳、弧線、回彈","往上的曲線","back.out","0.2–0.4"],"平靜":["平順流動","緩和曲線","sine.inOut","0.5–1.0"],"緊急":["銳利、快、直接","直線","減速","0.1–0.2"],"難過沉重":["慢、往下","下垂的曲線","三次方兩端緩","0.6–1.2"],"驚訝衝擊":["突然、擴張","由中心往外","expo.out","0.15–0.3"],"優雅":["慢而有控制","長弧線","貝茲 0.4,0,0.2,1","0.4–0.7"],"俏皮":["彈跳、不規則","弧線、彎彎曲曲","back.out","0.2–0.35"],"有把握":["直接、果斷","水平直線","減速","0.2–0.4"],"好奇":["探索、有變化","混合、繞圈","有變化","0.3–0.5"],"溫柔":["輕柔","很細微的曲線","柔和兩端緩","0.6–1.0"],"情境預設":{"表單送出成功":"開心加有把握","驗證錯誤":"輕微緊急","頁面載入":"平靜加有把握","導覽":"有把握","通知":"輕微驚訝","載入中":"平靜","新手導覽":"好奇加愉快","儀表板":"平靜加有把握","購買完成":"開心加有把握","刪除":"平靜（有禮貌地離開）"}},"our_rule":"hyperframes/references/gsap-easing-and-stagger.md:52（原則性的一段，沒有對照表）","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/SKILL.md〈Emotion-to-Motion Map〉、director/emotion-mapping.md〈Core Table〉〈Emotional Intensity〉〈Context-Based Emotion Defaults〉"}],"aliases":["emotion-to-motion-map"],"verified":false},
  {"id":"pr-direction-has-meaning","name":"方向與路徑各有意思","kind":"principle","group":"plan","media":["code-animation","live-footage","slides","web"],"use_when":["決定東西往哪裡動、走什麼路線"],"avoid_when":["版面位置已經決定了唯一合理的進場方向"],"viewer_sees":"往上的是成長，往下的是落定完成，往右是前進，往左是返回；直角轉折顯得緊繃，弧線顯得友善。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"check":["方向和內容的意思一致：成長、變好→往上；完成、放下→往下；下一步、抵達→往右；返回、離開→往左；重要、浮現→放大；收起、移除→縮小；聚焦→往中心；發散、釋放→往外","進場方向：從下方＝到來、從右＝往前、從左＝返回、從上＝下拉選單或權威","路徑：尖銳轉折＝緊繃機械；平滑曲線＝放鬆友善；螺旋＝俏皮；斜直線＝有目的；水平＝旅程進度；由中心往外＝爆發；往中心＝聚焦","同一支片裡『下一步』永遠同一個方向"],"pairs_with":["pr-emotion-to-motion-map","pr-property-says-what"],"pitfalls":["講成長的數字卻往下掉","前進與返回用同一個方向"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/decision-framework.md〈Level 3: Motion Direction〉、director/emotion-mapping.md〈Path as Emotional Language〉、reference/property-selection.md〈Position〉、SKILL.md〈Emotion-to-Motion Map〉Path as language"}],"aliases":["direction-has-meaning"],"verified":false},
  {"id":"pr-property-says-what","name":"用哪個屬性說哪件事","kind":"principle","group":"plan","media":["code-animation","live-footage","slides","web"],"use_when":["決定要動位置、縮放、旋轉、透明度還是顏色"],"avoid_when":["條目已經指定了主屬性的時候"],"viewer_sees":"進退場靠位移，強調靠縮放，狀態改變靠透明度或顏色，處理中靠旋轉，錯誤靠左右搖。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"check":["主屬性照 lookup 對照","一個動作用到的屬性數：1 個直接、2 個最剛好、3 個以上要有理由","進場不用旋轉當主屬性；退場不放大；錯誤不縮放；載入不位移","旋轉幅度的意思：5–15 度是微調、45–90 度是轉變、360 度是完成或處理、連續是進行中"],"pairs_with":["pr-no-opacity-only","pr-transform-and-opacity-only"],"pitfalls":["一個進場同時位移、縮放、旋轉、變色"],"lookup":{"目的→主屬性／副屬性／避免":{"進場":["位置","透明度","旋轉"],"退場":["位置","透明度","放大"],"按下":["縮放","顏色","位置"],"滑過":["縮放或顏色","透明度","位置"],"成功":["縮放","顏色、透明度","位置"],"錯誤":["位置（搖）","顏色","縮放"],"載入":["旋轉","透明度","位置"],"開關":["位置","顏色","旋轉"],"通知":["位置加縮放","透明度","旋轉"],"刪除":["縮放加透明度","位置","變大"],"選取":["縮放","顏色、透明度","旋轉"],"進度":["位置或縮放","顏色","透明度"]},"常用組合":{"位置加透明度":"內容出現消失","縮放加透明度":"卡片、對話框、通知","位置加縮放":"被選取、被聚焦","旋轉加縮放":"慶祝、俏皮的啟動","位置加旋轉":"有機的轉換","顏色加縮放":"強調狀態"}},"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/SKILL.md〈Property Selection〉、reference/property-selection.md"}],"aliases":["property-says-what"],"verified":false},
  {"id":"pr-no-opacity-only","name":"重要變化不只靠淡入淡出","kind":"principle","group":"staging","core":true,"media":["code-animation","live-footage","slides","web"],"use_when":["一個重要的狀態改變、重要元素進場"],"avoid_when":["背景層交叉淡化、字幕換句、標題的模糊淡入（既有規則允許不位移）"],"viewer_sees":"重要的東西出現時不只是變清楚，還帶一點位移或縮放，看得出它從哪裡來。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"check":["重要元素的進場補間除了透明度之外，至少還有位置、縮放、模糊或遮罩其中一項","只動透明度的補間，對象限於背景、次要元素、標題的模糊淡入","全部元素一起淡入的場景數 = 0"],"pairs_with":["pr-property-says-what"],"pitfalls":["整頁所有東西一起淡入"],"our_rule":"code-animation-video/references/motion-design.md:115（只列為反模式）","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/SKILL.md〈Quality Rules〉CRITICAL 2、reference/property-selection.md〈Opacity〉、reference/troubleshooting.md〈Feels Cheap / Flat〉"}],"aliases":["no-opacity-only"],"verified":false},
  {"id":"pr-transform-and-opacity-only","name":"只動位置縮放旋轉與透明度","kind":"principle","group":"staging","core":true,"media":["code-animation","live-footage","slides","web"],"use_when":["寫任何補間"],"avoid_when":["描線、遮罩揭示、數字跳動這類本來就不是位移的效果（照條目的提醒先過 lint 並抽格看）"],"viewer_sees":"動作順，不掉格。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"check":["主要動作只補間位置、縮放、旋轉、透明度","補間寬、高、邊距、top/left 的數量 = 0（改用縮放與位移）","會動的元素每個畫面少於 20 個","陰影、圓角、濾鏡的補間每個畫面 1–3 個以內","網頁：60 格／秒為目標，環境動態 30 格可接受"],"pairs_with":["pr-property-says-what"],"pitfalls":["動陰影或濾鏡動一大片"],"our_rule":"code-animation-video/references/motion-design.md:14；hyperframes/references/gsap.md:65-84","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/reference/property-selection.md〈Performance〉、director/context-adaptation.md〈Performance Budgets〉、reference/troubleshooting.md〈Performance〉"}],"aliases":["transform-and-opacity-only"],"verified":false},
  {"id":"pr-same-thing-same-motion","name":"同樣的事用同樣的動作","kind":"principle","group":"staging","core":true,"media":["code-animation","live-footage","slides","web"],"use_when":["全片或全站有重複出現的事件：換段、出現重點、成功、錯誤"],"avoid_when":["全片唯一的高潮時刻（那一下可以和別處不同）"],"viewer_sees":"每次換段都是同一種轉場，每次出現重點都是同一種強調，觀眾很快學會這個語言。","timing":{"seconds":[0,0],"ease":"同類事件同一條曲線、同一個時長","beats":"無"},"check":["同一類事件在全片的時長與緩動完全相同","同一類元素的進場方向與回彈規則一致","不靠動作單獨傳達關鍵訊息：同時有文字或形狀的變化"],"pairs_with":["pr-three-constants"],"pitfalls":["同樣是章節卡，三次三種進法"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/reference/quality-checklist.md〈Emotional Quality〉〈Accessibility Quality〉、reference/troubleshooting.md〈Inconsistent Feel〉、director/context-adaptation.md〈Cognitive Accessibility〉"}],"aliases":["same-thing-same-motion"],"verified":false},
  {"id":"pr-fine-on-hundredth-view","name":"看第一百次也不煩","kind":"principle","group":"timing","media":["code-animation","live-footage","slides","web"],"use_when":["會重複出現很多次的動作：片頭、固定版型、每一頁的換頁、每次點擊的回饋"],"avoid_when":["只出現一次的高潮"],"viewer_sees":"天天看的動作又短又輕，只有難得一次的時刻才做大。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"check":["重複出現三次以上的動作：時長取該類範圍的下限、回彈 ≤ 5%、沒有粒子","超過 5 秒的循環動畫可以暫停（網頁）","一支片的戲劇性大動作只有一個"],"pairs_with":["pr-purpose-before-motion","pr-personality-pick-one"],"pitfalls":["每一頁換頁都是一秒的大轉場"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/decision-framework.md〈2. Audience?〉〈Evaluation Before Delivery〉、reference/quality-checklist.md〈Emotional Quality〉"}],"aliases":["fine-on-hundredth-view"],"verified":false},
  {"id":"pr-screen-size-scales-motion","name":"螢幕越小動作越短越少","kind":"principle","group":"timing","media":["code-animation","live-footage","slides","web"],"use_when":["同一個設計要給手機、桌機或投影看"],"avoid_when":["只輸出一種固定尺寸的影片"],"viewer_sees":"手機上的動作短、簡單、一次一個；大螢幕和投影可以慢一點、多一點編排。","timing":{"seconds":[0,0],"ease":"手機只用俐落的減速，不做彈簧花樣","beats":"無"},"check":["時長倍率：桌機 1.0、平板 0.9、手機 0.8、手錶 0.6、電視或展場 1.3","手機：每個動作 1–2 個屬性、錯開總長再減三成、不做視差、一次一個元素","中等寬度：一般錯開、2–3 欄；大螢幕：完整編排、中心往外、可做視差","影片格：直式手機片照手機倍率的精神取短取簡，教室投影片照 1.3 倍取慢"],"pairs_with":["pr-duration-by-element-size","pr-one-third-distance"],"pitfalls":["把桌機的多欄大編排直接縮到手機"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/context-adaptation.md〈Platform Scaling〉〈Responsive Motion〉"}],"aliases":["screen-size-scales-motion"],"verified":false},
  {"id":"pr-content-type-sets-density","name":"內容類型決定動態多寡","kind":"principle","group":"plan","media":["code-animation","live-footage","slides","web"],"use_when":["替一個題材定整體的動態密度"],"avoid_when":["使用者已經指定了風格或參考片"],"viewer_sees":"金融、醫療、企業的內容動得少而穩；社群、遊戲、兒童的內容動得多而快。","timing":{"seconds":[0.1,0.6],"ease":"見 lookup 的性格","beats":"無"},"check":["題材對照 lookup 的密度；密度低＝每個場景會動的元素不超過 3 個、沒有粒子；密度高＝可以有粒子與回彈","教學與解說片預設：低到中"],"pairs_with":["pr-personality-pick-one"],"pitfalls":["醫療或金融內容用了遊戲的密度"],"lookup":{"金融":["專業或高級","0.25–0.5","低"],"社群":["俏皮","0.15–0.3","中"],"企業軟體":["專業","0.2–0.4","低"],"遊戲":["衝勁","0.1–0.25","高"],"醫療":["專業偏平靜","0.3–0.6","很低"],"電商":["不一定","0.2–0.4","中"],"長文與報導":["高級","0.35–0.6","低"],"兒童":["俏皮","0.15–0.3","高"]},"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/context-adaptation.md〈Content Type Adaptation〉"}],"aliases":["content-type-sets-density"],"verified":false},
  {"id":"pr-reduced-motion-fallback","name":"關掉動態時內容照樣完整","kind":"principle","group":"review","media":["code-animation","slides","web"],"use_when":["網頁與互動簡報；影片裡有大幅縮放、旋轉或視差時也要想到","任何有進場、循環或自動播放的網頁與 HTML 簡報"],"avoid_when":["不提供互動、只輸出成影片檔的作品（改看最後一條的次數上限）"],"viewer_sees":"開了減少動態的人看到的是淡入淡出，沒有滑動、彈跳和視差，內容一樣完整。","timing":{"seconds":[0,0],"ease":"拿掉彈性曲線","beats":"無"},"check":["網頁有 prefers-reduced-motion 的替代：滑入改成只淡入或直接顯示、彈跳改直接到位、視差靜止、自動播放暫停、環境循環靜止、平滑捲動改回 auto","把進場類的 transition 與 animation 關掉時，透明度與位移同時設回最終值","跑馬燈改成靜態排列；數字直接寫入終值；輪播不自動換","不支援 IntersectionObserver 或關掉 JS 時，所有文字仍然看得到","容易讓人暈的做法避免或給替代：大幅縮放、全畫面位移轉場、直徑超過 100 px 的旋轉、超過兩層的視差、快速來回變向","影片：全畫面縮放或位移轉場每分鐘不超過 4 次，不連續做兩個"],"pairs_with":["pr-depth-by-speed","ambient-parallax","web-scroll-reveal","web-text-marquee","web-text-count-up"],"pitfalls":["只把動畫關掉，內容也跟著不見","我們的網頁技能目前多半沒寫這一段，值得列為預設"],"our_rule":"hyperframes/references/gsap-easing-and-stagger.md:192-210（只有 matchMedia 的寫法）","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/context-adaptation.md〈Accessibility〉、reference/quality-checklist.md〈Accessibility Quality〉"},{"key":"skillry","license":"MIT","ref":"skills/十個網站版型的 references/template.html（每個都有 1–3 處 prefers-reduced-motion 區塊）"}],"aliases":["reduced-motion-fallback","web-reduced-motion-fallback"],"verified":false},
  {"id":"pr-dark-ground-softer-motion","name":"深色底的動作收一點","kind":"principle","group":"staging","media":["code-animation","live-footage","slides","web"],"use_when":["深色背景的畫面"],"avoid_when":["淺色底的畫面"],"viewer_sees":"深色底上亮的東西動起來特別搶眼，所以幅度小一點、環境動態淡一點，不會有一整片白光閃過。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"check":["深色底的位移與縮放幅度比淺色底少 10–20%","沒有整個畫面變純白的閃光","環境動態的透明度變化範圍比淺色底小"],"pairs_with":["ambient-breathing-pulse"],"pitfalls":["深色片裡用白閃當轉場"],"our_rule":"code-animation-video/references/motion-design.md:98（全畫面單色不超過 0.3 秒）","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/context-adaptation.md〈Dark Mode〉"}],"aliases":["dark-ground-softer-motion"],"verified":false},
  {"id":"pr-big-enough-to-animate","name":"太小的東西不做動作","kind":"principle","group":"staging","media":["code-animation","live-footage","slides","web"],"use_when":["決定哪些元素值得做動態"],"avoid_when":["游標、指示點這類本來就靠移動被看見的小東西"],"viewer_sees":"看得清楚的東西才會動；動作用正常速度看就看得懂，不需要慢動作。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"check":["做動作的元素邊長大於 40 px；要看得出細節變化的大於 100 px（以 1920 寬的畫面為準，其他尺寸等比例）","用正常速度播一次就看得懂發生什麼"],"pairs_with":["pr-one-third-elements"],"pitfalls":["對一排小圖示各自做精細的動作"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/reference/quality-checklist.md〈Visual Quality〉"}],"aliases":["big-enough-to-animate"],"verified":false},
  {"id":"pr-squash-and-stretch","name":"撞擊時壓扁拉長","kind":"principle","group":"ease","media":["code-animation","live-footage","slides","web"],"use_when":["俏皮風格裡有東西落地、彈起、被按下"],"avoid_when":["高級、專業風格","文字"],"viewer_sees":"東西落地的瞬間變扁變寬，彈起時變瘦變長，體積看起來沒變。","timing":{"seconds":[0.03,0.13],"ease":"壓扁用加速、回復用減速或彈簧","beats":"壓到最扁的那一格對在落地音效"},"check":["壓扁約寬 1.2、高 0.8；拉長約寬 0.85、高 1.15","寬高相乘維持在 0.95–1.05 之間（體積不變）","撞擊 0.03–0.065 秒、回復 0.065–0.13 秒","變形的基準點設在接觸面（落地就設在底部）"],"pairs_with":["pr-anticipation","pr-material-sets-bounce"],"pitfalls":["體積忽大忽小","硬的東西也壓扁"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/disney-principles.md〈1. Squash and Stretch〉"}],"aliases":["squash-and-stretch"],"verified":false},
  {"id":"pr-anticipation","name":"大動作前先往反方向縮一下","kind":"principle","group":"ease","media":["code-animation","live-footage","slides","web"],"use_when":["一個幅度大的動作要開始（跳出、甩出、展開）"],"avoid_when":["0.15 秒以下的回應","滑過效果","專業風格（幾乎不用）"],"viewer_sees":"東西要往右衝之前先往左退一點，要放大之前先縮一點，觀眾有心理準備。","timing":{"seconds":[0.1,0.2],"ease":"預備段用減速，接主動作","beats":"預備段結束對在拍點前"},"check":["預備段 0.1–0.2 秒","幅度是主動作的 10–20%：按鈕先縮 3%、卡片先反向移 5–10 px","預備段佔整個動作不超過 20%；覺得拖就降到 10% 或拿掉"],"pairs_with":["pr-micro-story-four-beats","pr-squash-and-stretch"],"pitfalls":["每個小動作都加預備，整體變慢"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/disney-principles.md〈2. Anticipation〉、director/narrative-structure.md〈Act 1〉"}],"aliases":["anticipation"],"verified":false},
  {"id":"pr-staging-one-focus","name":"一次只讓一個主角發亮","kind":"principle","group":"staging","core":true,"media":["code-animation","live-footage","slides","web"],"use_when":["要觀眾看某一個東西"],"avoid_when":["並排比較兩個東西的畫面（兩邊同等亮度）"],"viewer_sees":"主角以外的東西變暗變淡，主角晚一點進來，眼睛只會看它。","timing":{"seconds":[0.1,0.2],"ease":"變暗用兩端緩","beats":"主角進場對在旁白講到它"},"check":["非主角的透明度降到 40–60%（卡片群裡其他卡降到 80% 也可），可再加 2–4 px 模糊","主角比配角晚 0.1–0.2 秒進場","每一拍只有一個主要動作","同一格同時有兩個以上焦點的時刻 = 0"],"pairs_with":["pr-one-third-elements","pr-lead-the-eye"],"pitfalls":["其他東西沒變暗，主角不突出","兩個主角搶戲：一次一個，其餘變暗"],"our_rule":"code-animation-video/references/motion-design.md:118（同一格兩個以上焦點是反模式）","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/disney-principles.md〈3. Staging〉"}],"aliases":["staging-one-focus"],"verified":false},
  {"id":"pr-pose-to-pose-vs-straight-ahead","name":"先定姿勢或一路算下去","kind":"principle","group":"plan","media":["code-animation","live-footage","slides","web"],"use_when":["決定一段動畫用關鍵影格還是用函式產生"],"avoid_when":["只有起點和終點的單一補間"],"viewer_sees":"介面與狀態轉換看起來有計畫、乾淨；粒子與環境看起來自然隨興。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"check":["介面轉場、狀態改變：先定起訖姿勢再補間","粒子、環境、生成式圖形：寫成時間的純函式，由時間軸的 onUpdate 呼叫（我們的渲染會跳著取格，不能靠逐格累加）"],"pairs_with":["ambient-particles"],"pitfalls":["用逐格累加的模擬做要算圖的影片：跳格後結果不對"],"our_rule":"code-animation-video/references/motion-design.md:20（連續變化寫成純函式）","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/disney-principles.md〈4. Straight Ahead vs. Pose to Pose〉"}],"aliases":["pose-to-pose-vs-straight-ahead"],"verified":false},
  {"id":"pr-follow-through-overlap","name":"附屬的東西晚一點到","kind":"principle","group":"ease","media":["code-animation","live-footage","slides","web"],"use_when":["一個容器帶著內容、影子或尾巴一起動"],"avoid_when":["要求精準同步的資料圖表"],"viewer_sees":"卡片先到，影子和裡面的字晚一點跟上；沒有任何兩樣東西同時起步同時停。","timing":{"seconds":[0.05,0.2],"ease":"跟隨的部分用較軟的彈性或較長的減速","beats":"無"},"check":["子元素比父元素晚 0.05–0.15 秒開始","尾端元素的停止時間錯開 0.1–0.2 秒","同一場景裡『同時開始又同時結束』的補間組不超過一組"],"pairs_with":["pr-secondary-action","pr-overlap-ratio"],"pitfalls":["卡片和內容像一塊板子一起到"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/disney-principles.md〈5. Follow Through and Overlapping Action〉、reference/quality-checklist.md〈Technical Quality〉"}],"aliases":["follow-through-overlap"],"verified":false},
  {"id":"pr-arcs-not-straight-lines","name":"走弧線不走直線","kind":"principle","group":"ease","media":["code-animation","live-footage","slides","web"],"use_when":["有機、俏皮的東西在移動"],"avoid_when":["刻意機械感的介面：可以走直線"],"viewer_sees":"東西移動的路線微微彎，像被拋出去，而不是沿尺畫的直線。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"check":["路徑中點往垂直方向偏 10–20 px：專業風格 5 px、俏皮風格 20 px 以上","看起來像機器人時先檢查兩件事：是否線性、是否直線"],"pairs_with":["pr-one-third-distance"],"pitfalls":["弧度太大像在繞路"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/disney-principles.md〈7. Arcs〉、reference/troubleshooting.md〈Looks Robotic〉"}],"aliases":["arcs-not-straight-lines"],"verified":false},
  {"id":"pr-secondary-action","name":"主動作帶出連帶反應","kind":"principle","group":"ease","media":["code-animation","live-footage","slides","web"],"use_when":["主動作單獨看很單薄"],"avoid_when":["畫面已經很滿"],"viewer_sees":"卡片進來時影子變大，按鈕按下時有一圈漣漪散開。","timing":{"seconds":[0.05,0.1],"ease":"和主動作不同的緩動","beats":"比主動作晚一點"},"check":["幅度是主動作的 30–50%","比主動作晚 0.05–0.1 秒","緩動和主動作不同","每個主動作最多兩個連帶反應"],"pairs_with":["pr-three-motion-layers","pr-follow-through-overlap"],"pitfalls":["連帶反應比主動作還搶眼","介面示範以外的地方用點擊光圈（既有規則列為套版痕跡）"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/disney-principles.md〈8. Secondary Action〉"}],"aliases":["secondary-action"],"verified":false},
  {"id":"pr-exaggeration-by-personality","name":"誇張多少看性格","kind":"principle","group":"ease","media":["code-animation","live-footage","slides","web"],"use_when":["想讓動作更有戲"],"avoid_when":["高級風格：0"],"viewer_sees":"俏皮和有衝勁的片動作做得比真實誇張，專業的片幾乎不誇張。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"check":["誇張量：俏皮 15–25%、衝勁 20–30%、專業 0–5%、高級 0","縮放衝過頭 10–30%、旋轉正負 5–15 度，只在允許誇張的性格用"],"pairs_with":["pr-personality-pick-one","pr-overshoot-budget"],"pitfalls":["專業內容裡誇張到不可信"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/disney-principles.md〈10. Exaggeration〉"}],"aliases":["exaggeration-by-personality"],"verified":false},
  {"id":"pr-solid-form-consistent-light","name":"形狀與光影前後一致","kind":"principle","group":"staging","media":["code-animation","live-footage","slides","web"],"use_when":["有立體感或陰影的元素在動"],"avoid_when":["純平面、沒有陰影與立體感的圖形"],"viewer_sees":"東西在動的過程中比例不走樣，影子的方向和長短跟著同一個光源。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"check":["各關鍵影格之間物件比例一致（非刻意擠壓時寬高比不變）","要做深度就縮放加旋轉一起用","全片陰影方向來自同一個光源；物件抬高時影子變大變淡"],"pairs_with":["pr-counter-motion"],"pitfalls":["影子方向每個場景不同"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/disney-principles.md〈11. Solid Drawing〉"}],"aliases":["solid-form-consistent-light"],"verified":false},
  {"id":"pr-appeal-no-jerk-no-abrupt-stop","name":"不抖不急停不千篇一律","kind":"principle","group":"review","media":["code-animation","live-footage","slides","web"],"use_when":["交付前整體看一次"],"avoid_when":["刻意做成定格動畫或故障風格的段落（抖動是設計的一部分，要寫明）"],"viewer_sees":"動作順、時間舒服、每個元素有一致的個性；沒有抖動、突然停住或全部一樣的動作。","timing":{"seconds":[0,0],"ease":"曲線平滑，不用尖角","beats":"無"},"check":["四種殺手都是 0：抖動（相鄰格位置來回）、時長不一致（同類元素）、急停（沒有減速就停）、全體同一種動作","每個動作結尾至少有 0.05–0.1 秒的落定"],"pairs_with":["pr-same-thing-same-motion","pr-ease-by-direction"],"pitfalls":["只修掉抖動，卻把每個動作改成一模一樣，等於換了一種毛病","把刻意的定格感或故障風格也當成抖動修掉"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/disney-principles.md〈12. Appeal〉〈Combining Principles〉"}],"aliases":["appeal-no-jerk-no-abrupt-stop"],"verified":false},
  {"id":"pr-severity-tiers-self-check","name":"交付前照嚴重度自查","kind":"principle","group":"review","media":["code-animation","live-footage","slides","web"],"use_when":["任何含動態的成品交付前"],"avoid_when":["完全沒有動態的靜態成品"],"viewer_sees":"不直接對應畫面；是驗收順序。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"check":["嚴重（有一項就不交付）：位置或縮放用線性、重要狀態只靠透明度、單段位移超過畫面三分之一、沒有主動作、錯開總長超過 0.5 秒、補間版面屬性造成卡頓","高（要修或寫明理由）：沒有配角層、時長和元素類型不合、進退場緩動方向用反、性格不一致、沒有跟隨、網頁沒有減少動態的替代","中（有時間就修）：沒有環境層、沒有預備、回彈和情境不合、該走弧線沒走、沒有反向配角","另外十項快檢：不線性、時長合類型、有主與配、性格一致、緩動方向對、兩條三分之一、有跟隨、每個動作有用途、看一百次不煩"],"pairs_with":["pr-symptom-to-fix"],"pitfalls":["只檢查技術項，不檢查情緒與一致性"],"our_rule":"hyperframes/references/motion-principles.md:5-10（快速檢查，項目較少）","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/reference/quality-checklist.md、SKILL.md〈Quality Rules〉、reference/troubleshooting.md〈Quick Diagnostic〉"}],"aliases":["severity-tiers-self-check"],"verified":false},
  {"id":"pr-symptom-to-fix","name":"看起來怪的時候對症下藥","kind":"principle","group":"review","media":["code-animation","live-footage","slides","web"],"use_when":["動態看起來不對但說不出原因，或使用者給了籠統的意見"],"avoid_when":["問題出在內容或腳本而不是動態（先回去改腳本）"],"viewer_sees":"不直接對應畫面；是修正對照。","timing":{"seconds":[0,0],"ease":"無","beats":"無"},"check":["像機器人 → 換掉線性、路徑加 10–20 px 弧度、元素間錯開 0.05–0.1 秒、起訖錯開 0.05–0.15 秒、加配角","太慢 → 時長對表、兩端緩改減速、預備降到 10% 或拿掉、錯開總長壓到 0.5 秒內、提高阻尼縮短回彈","太快太突兀 → 對話框至少 0.3 秒、換頁至少 0.4 秒、至少用減速、補 0.05–0.1 秒落定、大動作前加 0.1–0.2 秒預備","便宜扁平 → 加配角與環境、透明度配位置或縮放、主與配用不同緩動、子元素晚 0.05–0.15 秒、加 3–10% 回彈（我們預設不彈，先試前四項）","太干擾 → 套同時三分之一、幅度降到最小、一次一個主角其餘變暗、環境降到 10–20% 並放慢、段落間停 0.1–0.2 秒","沒個性 → 套性格的招牌曲線與三檔時長、定一種主要進場、九成用同一種性格","不一致 → 同類動作統一緩動與時長、進場方向統一、回彈規則統一","掉格 → 改用位置縮放、會動的元素少於 20、簡化陰影濾鏡、錯開分散負擔"],"pairs_with":["pr-severity-tiers-self-check"],"pitfalls":["一次改很多項，不知道哪一項有效：一次改一項再看"],"our_rule":"hyperframes/references/motion.md:52-57、92-100（另一組症狀對照，偏轉場與渲染）","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/reference/troubleshooting.md、SKILL.md〈Troubleshooting Quick Reference〉"}],"aliases":["symptom-to-fix"],"verified":false}
 ]
}
AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_PRINCIPLE_JSON_435570833E

# motion-craft/assets/catalog/product-scene.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/product-scene.json")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/product-scene.json" <<'AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_PRODUCT_SCENE_JSON_EA52BD33BB'
{
 "kind": "product-scene",
 "count": 29,
 "entries": [
  {"id":"sc-radial-ripple-phone-chips","name":"手機居中配水波與標籤","kind":"product-scene","media":["code-animation","slides","web"],"use_when":["要給行動裝置產品一個「這就是它」的安靜全景","要在手機兩側各點出一個功能名稱","片頭或片尾需要一張會呼吸的產品畫面"],"avoid_when":["手機裡沒有夠長的真實內容可以捲（捲到底會露白）","要點出三個以上功能（兩側標籤會擠）","這一段需要高能量"],"viewer_sees":"暖色底上四層同心圓各自輕微放大縮小，彼此錯開，像水波從中心盪開。手機從下方升到畫面正中，螢幕裡的內容等速往上捲。左邊先彈出一枚白色標籤，一秒後右邊再彈出一枚，兩枚之後輕輕上下浮動。","timing":{"seconds":[5.0,6.0],"ease":"手機升起用急停緩出（0.87 秒）；螢幕內捲動不加緩動（加了就像有人在滑）；標籤彈出用有一次過衝的彈簧感（back.out(2) 左右）；水波與浮動用正弦。","beats":"5.6 秒：手機 0–0.87 秒到位，左標籤 1.23 秒、右標籤 2.23 秒，浮動在彈出後 0.6 秒才用 0.8 秒慢慢加入。每枚標籤對旁白講到該功能的那個詞。"},"how":{"code_animation":"1. 四個實心圓由大到小疊放（1080p 約 2240／1760／1280／840px，最外層超出畫面），各自 scale 1±0.06 的正弦，全片 1.5 個週期，相鄰層相位差 1.7 弧度（用不同起始 progress 的 yoyo tween 或 onUpdate）。2. 手機（約 430×900，佔畫面高 83%）fromTo y 90→0。3. 螢幕內容容器 y 0→−560，ease none，位置從 8% 到 98%。4. 標籤 fromTo scale 0.8→1、往外 x 28px、opacity 0.17 秒到滿。5. 浮動 y ±8px，yoyo 有限次數。","live_footage":"手機螢幕內容可放一段螢幕錄影，嵌在手機外框圖層下；背景水波仍用程式動畫做。","slides_web":"簡報：手機圖置中，兩枚標籤用「縮放」進入、間隔 1 秒；水波用靜態同心圓。網頁同程式動畫。"},"pairs_with":[],"pairs_hint":["輕的 pop 音效（每枚標籤一聲）","outro 類條目（當收尾全景）"],"pitfalls":["四層相位相同會變成整塊放大縮小","呼吸幅度到 0.1 就像脈衝動畫","兩枚標籤同時出現就沒有一個一個講的節奏","標籤是要讀的字，1080p 至少 36px；外緣要在安全邊距內","標籤文字只用腳本裡有的功能名稱，標籤上的小圖示不用 emoji","同心圓由大到小加入，順序反了只看得到最大那層"],"caution":["loop"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"radial-ripple-phone-chips（references/shots/effects/radial-ripple-phone-chips.md；demos/effects/radial-ripple-phone-chips/）"}],"aliases":["radial-ripple-phone-chips"],"verified":false},
  {"id":"sc-card-stack","name":"一疊卡片落下再攤成扇形","kind":"product-scene","media":["code-animation","slides","web"],"use_when":["要交代「我們有一整組東西」：範本庫、方案清單、作品集","在主標或標誌出現前需要一拍蓄勢","想先給數量感、再給多樣性"],"avoid_when":["卡片少於五張（疊不出分量）或多於十一張（兩端會飛出畫面）","每張卡都需要觀眾細讀內容","卡面只有假資料可放（沒有真實畫面切片時看起來很空）"],"viewer_sees":"九張卡從畫面下方一張接一張彈上來，越落越快，疊成略歪的一疊，每落一張整疊被壓低一下。停一瞬後整疊一次攤開成扇形，像手裡的一手牌；最後中間那張被往上抽出、加上描邊與一道掃光，標題逐詞升起。","timing":{"seconds":[4.5,5.5],"ease":"進場每張用有一次回彈的彈簧（約 back.out(1.2)、0.67 秒），起跳間隔用先疏後密的分布；攤開用一條共用的彈簧（輕微過衝一次，像手腕甩開）","beats":"0–1.4 秒九張依序起跳；2.07–2.4 秒整疊收緊 2% 預備；2.27 秒起攤開約 1.3 秒；4 秒抽出中間卡；最後停 0.9 秒。可把最後一張落定或攤開起點對在音樂重拍"},"how":{"code_animation":"每張卡 transform-origin 設在卡片下緣外（50% 130%），這是扇形看起來像握在手裡的關鍵。進場：y 從畫面外（820px）到 0，起跳時間用 ease 分布的 stagger；攤開：對第 i 張設 k=i-中位，rotation=k*6.5、x=k*138，全員同一個起點與時長。鏡頭層同時 scale 1.06→0.88 讓扇面完整入畫。疊放順序固定為序號（不要中途換 zIndex）。\n```js\ntl.fromTo('.card',{rotation:i=>i%2?9:-9,y:820},{y:0,rotation:i=>jit[i],duration:0.67,\n  ease:'back.out(1.2)',stagger:{ease:'power2.out',amount:1.33}},0.07);\ntl.to('.card',{duration:1.3,ease:'back.out(1.1)',rotation:i=>(i-4)*6.5,x:i=>(i-4)*138},2.27);\ntl.to('.cam',{duration:1.4,ease:'power2.inOut',scale:0.88},2.13);\ntl.to('.card.hero',{duration:0.5,ease:'back.out(2)',y:-72},4.0);\n```","live_footage":"做成透明底疊層，或把實拍截圖當卡面；整段當作插入的圖卡段，不疊在講者臉上。","slides_web":"網頁可用相同的 transform-origin 與 CSS 變數做 hover 攤開；簡報做成兩頁（一疊→扇形），用平滑／變形轉場。"},"pairs_with":["sc-deck-deal-flyin","sc-element-body-moves"],"pairs_hint":["連續短促的落卡聲（音量遞減）加一聲攤開的 swoosh"],"pitfalls":["卡數要用奇數，偶數沒有中間卡，最後抽卡會偏一邊","進場與攤開的時間剛好相接，加卡數就要把攤開起點往後推，否則還在飛就開始轉","角度與橫移要同比例調，只加角度卡片會互相穿插","回彈太軟（多次彈跳）時整疊會互相干擾","攤開後不要白停太久，抽卡落定就可以切下一鏡","疊在一起的卡片上有字時，check 會報文字被遮住與文字重疊：卡片內容只是示意就在卡片加 data-layout-ignore，要讓人讀的字只放在被抽出的那一張","旋轉原點刻意設在卡片下緣外，check 的 rotation_pivot_drift 警告屬於預期"],"caution":["overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"card-stack（references/shots/ui-entrance/card-stack.md；demos/ui-entrance/card-stack/）"}],"aliases":["card-stack"],"verified":"2026-12-30","verified_how":["code_animation"],"verify_note":"扇形與抽牌和描述一致。每張卡都有字時 check 報文字被遮住與重疊，卡片標成不檢查版面後通過。"},
  {"id":"sc-carousel-3d","name":"卡片排成圓環慢慢轉","kind":"product-scene","media":["code-animation","slides","web"],"use_when":["要循環展示一組作品、範本或整合項目，而且長度要能隨旁白伸縮","需要一個可無縫循環的背景段，前景再疊標題或講者","網頁首屏要一個不會「播完」的展示"],"avoid_when":["當成一支片的主鏡頭單獨撐場（它沒有開頭也沒有結尾，偏平）","卡片內容需要逐張細讀","卡片超過十二張又不能加大半徑"],"viewer_sees":"八張卡站成一個圓環，鏡頭略微俯視、完全不動；整個環一邊緩緩轉、一邊每轉 45 度就停靠一下。轉到正前方的那張被點亮並往前推出一點，環下方的名稱跟著換；轉到後面的卡被壓暗，但內容始終是正的、不會鏡像。","timing":{"seconds":[5.6,5.6],"ease":"轉角＝一半等速＋一半分步（每步 0.7 秒：停 0.27 秒、換位 0.43 秒用 sine.inOut）。全分步會像卡頓，全等速沒有節拍","beats":"每 0.7 秒一次停靠，可對到音樂的拍點；整段必須是整數圈、整數步才能循環（8 步＝一圈＝5.6 秒），要更長就整圈重複"},"how":{"code_animation":"每張卡靜態設 rotationY=i*45 再沿自己的 Z 軸推出半徑 700（卡寬約 340，半徑約為卡寬兩倍）；轉動只加在父層（rotationY 反向），卡片自己永遠不繞 X、Z 轉。每張卡做正反兩面、放同一份內容，背面多轉 180 度，兩面都設 backface-visibility:hidden（含 -webkit- 前綴），這樣轉到後面也不會看到鏡像字。場景 perspective 2200、環整體 rotationX -9。父層轉角用一個代理數值，等速補間加上每步一段 sine.inOut 補間疊加。正前方 ±26 度內的卡加亮並外推 44px。","live_footage":"輸出成循環背景影片，用 ffmpeg -stream_loop 墊在標題段或片尾後面；不疊在講者臉上。","slides_web":"網頁可直接用 CSS 3D transform，轉角交給 scroll 或自動播放；簡報不適用（改用 card-stack 的兩頁做法）。"},"pairs_with":["sc-card-stack","sc-page-waterfall-wall"],"pairs_hint":["每次停靠一聲很輕的 tick"],"pitfalls":["透明度不能加在 preserve-3d 的容器上，整個環會被壓平；要加在最末層","透視調太強（1200 以下）近處卡會像魚眼","點亮範圍太寬會兩張同時半亮，太窄換位途中整環全暗","等速那一半會讓停靠時多走幾度，正前方卡略偏是正常的","換成淺色底時壓暗層與倒影都要重配"],"caution":["3d"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"carousel-3d（references/shots/ui-entrance/carousel-3d.md；demos/ui-entrance/carousel-3d/）"}],"aliases":["carousel-3d"],"verified":false},
  {"id":"sc-cloner-depth-echo","name":"一張卡複印成一排再收回","kind":"product-scene","media":["code-animation","web"],"use_when":["旁白在講「一個變很多」：批次處理、多副本、一次產出多份","想用一個鏡頭交代規模感，而且有具體數字可以說（例如八個鏡頭）"],"avoid_when":["要表現的是不同內容的層次（那是視差分層，不是複製）","只想擺一排靜態的複本當陳列（少了排開與收回的動作就沒意思）","畫面主體偏小，後排分身會擠成一團"],"viewer_sees":"一張主卡「啪」地向左上後方複印出七個分身，一個接一個彈出排成斜向縱隊，越遠越透明、只剩輪廓線；角落的大數字跟著一格一格跳。停一秒讓人數得清，接著所有分身同時加速吸回本體，本體脹一下、邊框亮一下，標題落下。","timing":{"seconds":[4.2,4.8],"ease":"排開：每個分身錯開 0.07 秒、彈簧一次輕過衝；收回：全體同步、強烈的 power3.in、只花 0.33 秒。排開要錯開（複印感）、收回要同時（收束感），兩邊刻意不對稱","beats":"0.8 秒開始排開；停約 1.07 秒（期間鏡頭緩推 2%）；2.53 秒收回、2.87 秒合體，本體放大到 1.06 倍後 0.47 秒內回落。合體那一下對音樂重拍或旁白的數字"},"how":{"code_animation":"場景 perspective 1500，並把 perspective-origin 移到畫面一角（例如左上），分身只要沿 Z 後退（每個 -250px）就會自然排向那一角；再加少量 x/y 偏移（每個約 -58／-6）。分身從後往前排 DOM 順序，透明度 1→0.28 線性遞減，分身只留外框與少量線條，不重複大字。\n```js\ntl.fromTo('.clone',{opacity:0,x:0,y:0,z:0},{z:i=>-250*(i+1),x:i=>-58*(i+1),y:i=>-6*(i+1),\n  opacity:i=>1-0.72*(i+1)/7,duration:0.5,ease:'back.out(1.3)',stagger:0.073},0.8);\ntl.to('.clone',{duration:0.33,ease:'power3.in',opacity:0,x:0,y:0,z:0},2.53);\ntl.fromTo('.master',{scale:1},{duration:0.12,ease:'sine.out',repeat:1,yoyo:true,scale:1.06},2.87);\n```","live_footage":null,"slides_web":"網頁可用同樣的 3D transform 配 scroll 觸發；簡報不適用。"},"pairs_with":["sc-card-stack","sc-element-body-moves"],"pairs_hint":["排開時一串細碎的短音、收回時上揚的 whoosh、合體一聲實的低音"],"pitfalls":["消失點放在畫面正中央時，分身全被本體擋住、完全看不出來","分身少於五個不成隊，多於九個尾端糊掉","停留完全靜止會像當掉，保留一點緩推或漂移","收回沒有那一下脹大會被讀成淡出","跳號的數字不要用會裁切的容器，光暈會被切成方框"],"caution":["3d","overshoot","loop"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"cloner-depth-echo（references/shots/ui-entrance/cloner-depth-echo.md；demos/ui-entrance/cloner-depth-echo/）"}],"aliases":["cloner-depth-echo"],"verified":false},
  {"id":"sc-deck-deal-flyin","name":"像發牌一樣把卡片甩滿整頁","kind":"product-scene","media":["code-animation"],"use_when":["要讓人第一眼感受到「內容很多、不斷湧進來」的清單頁或卡片牆","節奏正在往上爬的中段，需要一個高能量鏡頭"],"avoid_when":["當作全片第一個鏡頭（能量太高，沒有鋪陳）","卡片數量不到二十張，湧入感撐不起來","沒有真實頁面切片可當卡面","直式畫面（跑道式俯瞰需要橫向空間）"],"viewer_sees":"暗色桌面上一疊有厚度的卡片，鏡頭貼近繞著它轉。燈光從牌堆擴散、照亮旁邊一塊空白頁面；牌堆先往下一沉，接著卡片一張張被甩向頁面上的格子，越發越快，每張落地時微微一彈。鏡頭一路追著往後升高、後仰，最後停在整頁二十六張卡排滿的斜向俯瞰，左下角升起標語與張數。","timing":{"seconds":[4.5,5.5],"ease":"單張飛行 0.27 秒（快進慢出）＋ 0.13 秒輕過衝落定 ＋ 0.07 秒微壓回彈；出牌間隔由 0.13 秒一路縮到幾乎連發（硬加速，等間隔會很機械）","beats":"0–1.2 秒牌堆特寫；0.87–1.2 秒預備（下沉）；1.2–3.4 秒發牌；3.6 秒起滿版靜止至少 0.5 秒，只留極緩推近。發牌段對音樂的加速段，滿版定格對重拍"},"how":{"code_animation":"頁面板與卡片放在同一個 3D 平面，鏡頭用外層容器的 rotationX/Y/Z 與 scale 補間（特寫約 rotationX 45、scale 1.9；終點約 rotationX 52、rotationZ -26、scale 0.5），後仰時把 perspective 一起加大（1100→3300，用 CSS 變數），避免近端穿過鏡頭。預備：整疊 y+48、頂卡反方向拉 30px，0.33 秒後釋放，全段只做一次。發牌：第 k 張的起點（格）＝36+4k−0.0792·k(k−1)，換算成秒後各自 fromTo 到格位，中途 z 抬高約 110、scale 到 1.06。牌堆的歪斜用固定公式產生，不用亂數。落定後把 transform 歸零避免斜面上的次像素抖動。陰影收斂比卡片晚 0.1 秒停。","live_footage":null,"slides_web":null},"pairs_with":["sc-card-stack","sc-page-waterfall-wall"],"pairs_hint":["一聲大的 whoosh 帶出拉遠，發牌聲隨密度合成一條 swoosh（不逐張配音）"],"pitfalls":["預備動作的位移要用肉眼看得出來（來源實測幾個像素完全無感，放大到四、五十像素才成立）；先算螢幕上的像素，再談比例","所有卡同時飛會像爆炸，錯開並加速才是重點","滿版後一定要靜止停住，不要繼續大動","快速追鏡段每格位移太大會頻閃，可只在快速段加動態模糊，慢速特寫段不要加","卡面要用真實頁面的切片，補位的卡可重複使用切片但要落在真的格位上"],"caution":["3d"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"deck-deal-flyin（references/shots/ui-entrance/deck-deal-flyin.md；demos/ui-entrance/deck-deal-flyin/）"}],"aliases":["deck-deal-flyin"],"verified":false},
  {"id":"sc-neon-frame-forerun","name":"霓虹框先畫內容後落","kind":"product-scene","media":["code-animation"],"use_when":["暗色調的品牌或產品片，某個介面面板第一次正式亮相","一個段落的開場，想先預告『這裡要出現東西』再給內容","個人風格本身就走發光線條的時候"],"avoid_when":["亮色、文件感或教學解說的畫面（發光線條在亮底無效，也太戲劇化）","同一段已經用了旋轉版 neon-frame-orbit-drop","面板內元件很多很碎（每件都要有影子，成本高又看不清）"],"viewer_sees":"畫面是暗的，斜斜的視角。兩個亮點從框的左邊中點分別往上、往下沿著邊跑，0.7 秒後在右邊中點相撞閃一下，框成形。接著面板在框裡從黑浮出、由暗轉亮，一層暗罩由左往右退開；同時面板上的元件一件件從半空帶著自己形狀的影子落下貼平，先密後疏。背景一圈圈更大的同形框先依序點亮，最後由中間往兩端熄掉，鏡頭也慢慢轉正。","timing":{"seconds":[4.0,4.7],"ease":"畫框用起步快、尾端急煞的曲線（power3.inOut 偏前）；元件下落用加速落下、末端略收（bezier 0.55,0,0.75,0.95，近似 power2.in 接一點緩收）；鏡頭轉正用 power2.out 長減速","beats":"畫框 0.07–0.73 秒；面板浮出 0.53–1.0 秒；變亮 0.8–2.8 秒；元件落點分布在 1.8–3.47 秒，比變亮晚約 0.7 秒收尾；背景 3.1–3.9 秒熄滅。旁白講到這個功能名稱時對在框合攏那一下"},"how":{"code_animation":"場景外層給 perspective 1600px，面板容器開 transform-style: preserve-3d，rotationY 從 -30° 轉到 -12°（3.2 秒），rotationX 10°→5°、rotation -7°→-2.5°、scale 0.8→0.88。框是 SVG 路徑，上下兩半各自用 stroke-dashoffset 從左緣中點畫到右緣中點（0.67 秒）；發光用同一路徑疊四層不同粗細與透明度的描邊，不用模糊濾鏡。元件各自 z 從 120–170px 落到 0（每件 0.8 秒），底下放一個同形狀的深色塊當影子：越高越大、越淡、往右下偏，落地時縮到 0。亮度變化加在最末層元素上，不要加在 3D 父層（會把 3D 壓平）。\n```js\ntl.fromTo('.stage3d',{rotation:-7,rotationX:10,rotationY:-30,scale:.8},{duration:3.2,ease:'power2.out',rotation:-2.5,rotationX:5,rotationY:-12,scale:.88},0);\ntl.fromTo('.frame-half',{strokeDashoffset:500},{duration:.67,ease:'power3.inOut',strokeDashoffset:0},.07);\nparts.forEach((p,i)=>{const land=1.8+1.67*(1-Math.pow(1-i/(parts.length-1),3));\n  tl.fromTo(p,{z:150},{duration:.8,ease:'power2.in',z:0},land-.8);\n  tl.fromTo(p.shadow,{opacity:.35,scale:1.15,x:24,y:24},{duration:.8,ease:'power2.in',opacity:0,scale:1,x:0,y:0},land-.8);});\n```\n（strokeDashoffset 不在預設可動屬性清單時，改用遮罩的 scaleX 或 CSS 變數驅動。）","live_footage":null,"slides_web":"網頁主視覺可做：CSS 3D transform 加 SVG 描邊動畫，進入視窗時播一次；簡報不適用。"},"pairs_with":["sc-neon-frame-orbit-drop","sc-wall-reveal-moves"],"pairs_hint":["框合攏時一聲短促的電流或點擊音"],"pitfalls":["影子看不出來就等於沒做懸空：高度要夠（來源實測要放大到 120px 以上）而且不能太早開始落","元件比面板先落完會像在黑屋子裡擺家具；晚太多又變成兩段戲","元件要錯開起點但下落重疊，不要一件等一件","背景不熄掉主角就不突出；同一格全熄會像斷電，要分層間隔約 0.23 秒","來源自己註明參數只在灰階占位素材上調過，換真實畫面要重看","面板上的字只放產品畫面本來就有的字"],"caution":["blur","clip-path","svg-stroke","3d"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"neon-frame-forerun（references/shots/ui-entrance/neon-frame-forerun.md；demos/ui-entrance/neon-frame-forerun/）"}],"aliases":["neon-frame-forerun"],"verified":false},
  {"id":"sc-neon-frame-orbit-drop","name":"鏡頭繞半圈元件齊落","kind":"product-scene","media":["code-animation"],"use_when":["一整頁介面要一次隆重亮相，當成段落的主視覺揭幕","暗色發光調性、想要比固定機位更有份量的登場","內容是『整體』而不是逐區介紹"],"avoid_when":["要帶觀眾逐區看介面（那種要錯開落下，改用巡禮式的鏡頭）","同一段已經用了固定機位的 neon-frame-forerun","需要很大角度的環繞（這裡只是移動透視原點的近似，極端角度會變形）"],"viewer_sees":"發光的框約半秒畫完。鏡頭從頁面左側視角一路弧線轉到右側視角，中途略微推近。轉到大約一半時，頁面上所有元件與文字在同一刻從半空往下落、同一刻貼平，影子一起收掉。之後鏡頭收住，背景的霓虹框暗下去，畫面靜止約半秒。","timing":{"seconds":[4.2,4.7],"ease":"旋轉用兩端柔和的 power2.inOut，中段持續在轉；下落用加速後軟著陸（bezier 0.5,0.05,0.6,1）","beats":"畫框 0–0.47 秒；旋轉 0–4.27 秒；全體下落集中在旋轉行程的中段（約 1.1–2.2 秒落定）；4.27 秒後留靜止。落定那一刻適合對旁白的重點字或音樂重拍"},"how":{"code_animation":"外層 perspective 1500px；面板 rotationY 從 +38° 轉到 -26°，rotationX 6°→3.5°，rotation 3°→-4.5°，scale 由 0.8 經中段略大再收到 0.9；同時把 perspective-origin 的 x 從 30% 移到 64%（用 CSS 變數補間）模擬相機繞行。所有元件共用同一個起落時間：同時從各自的高度（約 100–180px）落到 0，影子同步收斂；只有高度不同，不做任何錯開。\n```js\ntl.fromTo('.panel3d',{rotation:3,rotationX:6,rotationY:38},{duration:4.27,ease:'power2.inOut',rotation:-4.5,rotationX:3.5,rotationY:-26},0);\ntl.fromTo('.scene',{'--po':30},{duration:4.27,ease:'power2.inOut','--po':64},0);\ntl.fromTo('.part',{z:(i,el)=>+el.dataset.h},{duration:1.1,ease:'power2.in',z:0},1.1);\ntl.fromTo('.part-shadow',{opacity:.35,scale:1.15},{duration:1.1,ease:'power2.in',opacity:0,scale:1},1.1);\n```","live_footage":null,"slides_web":"網頁主視覺可用 CSS 3D 做一次性播放；簡報不適用。"},"pairs_with":["sc-neon-frame-forerun"],"pairs_hint":["落定時一聲低沉的落地音"],"pitfalls":["這一鏡的關鍵就是同時：任何錯開都會被讀成逐區巡禮","轉完才落像兩段戲；落完還在轉收不了尾，下落要放在旋轉行程中間","弧度太小像抖動；只轉不落是空轉","影子要看得見","和固定機位版二選一，同一段連用是重複","strokeDashoffset 不在我們可補間屬性的預設清單：改成補間 CSS 變數再由 stroke-dashoffset 讀取，或用遮罩容器 scaleX 揭開；先跑 lint 確認。"],"caution":["3d"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"neon-frame-orbit-drop（references/shots/ui-entrance/neon-frame-orbit-drop.md；demos/ui-entrance/neon-frame-orbit-drop/）"}],"aliases":["neon-frame-orbit-drop"],"verified":false},
  {"id":"sc-wall-reveal-moves","name":"功能牆亮起或線稿變實","kind":"product-scene","media":["code-animation","slides","web"],"use_when":["功能總覽、卡片牆、整頁介面要整體亮相，而且內容本來就該在原位","調性莊重，不適合東西飛進來","講『從設計到成品』『從想法到產品』（用線稿變實體的那一式）"],"avoid_when":["想要高能量、東西湧進來的感覺（改用飛入發牌式）","同一支片已經用過一次整牆亮起（兩式同片也算兩次）","逐格點亮式用在亮色背景（壓暗會像褪色故障）"],"viewer_sees":"甲式（逐格點亮）：暗底上六格大小互補的卡片牆先壓暗待命，一小段發光的線依序繞每一格的邊跑一圈，跑到一半時那格的內容提亮並上浮歸位，六格全亮後鏡頭微微推近、停住。乙式（線稿變實）：先在淡點陣底上用細線分組把整個介面畫出來，停一下，接著一條發光的直線由左掃到右，掃過的地方線稿變成真正的介面，直線後面拖著一段漸淡的暖光。兩式的元素都不移動位置。","timing":{"seconds":[4.5,5.0],"ease":"甲式描邊 power3.out、內容用帶一點回彈的 back.out(1.4) 提亮上浮、最後推近用平順的 inOut；乙式畫線用 power2.inOut、掃描用前慢後收的 power2.inOut","beats":"甲式：先停 0.67 秒，每格間隔 0.4 秒依序啟動，描邊 0.27 秒，內容在啟動後 0.2 秒起花 0.27 秒亮起；約 3.2 秒全亮，再用 0.83 秒推近 4%。乙式：先停 0.67 秒，側欄 0.67、頂列 1.0、六張卡 1.33 秒起每張晚 0.1 秒、折線圖 1.73 秒，各畫 1 秒；2.93–3.93 秒掃描。兩式最後都要真的靜止至少 0.5 秒"},"how":{"code_animation":"甲式：每格初始 opacity 0.18、y 20px。格子外框用 SVG rect，一段佔周長 22% 的亮線沿邊跑一圈（dashoffset 補間），身後留細邊；啟動後 0.2 秒內容 opacity→1、y→0；描完 0.4 秒後亮線降到 0.4 的常亮細邊。全亮後整牆 scale 1→1.04。\n乙式：實體介面一層、SVG 線稿一層，兩層版面必須逐像素對齊。線稿分組各自把 dashoffset 從全長補到 0；實體層用一個由左往右展開的遮罩揭開（外層 overflow:hidden 的容器 scaleX 0→1、內層反向補償，或用 clip-path 配 CSS 變數），掃描線的 x 與遮罩前緣用同一個補間驅動。\n```js\ncells.forEach((c,i)=>{const t=.67+i*.4;\n  tl.fromTo(c.trace,{strokeDashoffset:100},{duration:.27,ease:'power3.out',strokeDashoffset:0},t);\n  tl.fromTo(c.body,{opacity:.18,y:20},{duration:.27,ease:'back.out(1.4)',opacity:1,y:0},t+.2);});\ntl.fromTo('.wall',{scale:1},{duration:.83,ease:'power2.inOut',scale:1.04},3.2);\n// 乙式掃描\ntl.fromTo('.scene',{'--scan':0},{duration:1,ease:'power2.inOut','--scan':100},2.93); // clip-path 與掃描線 left 都讀 --scan\n```","live_footage":"乙式可用在螢幕錄影的定格畫面：線稿層另做，實體用 ffmpeg 的 xfade wipeleft 類轉場或 crop 動畫由左揭開，但掃描線與餘光要另外疊；通常整段在 HTML 做完再插入較省事。","slides_web":"簡報：甲式用每格依序『淡入』加輕微上移；乙式用線稿圖接『擦去（由左）』換成實圖。網頁：甲式用 animation-delay 逐格、SVG 描邊用 stroke-dashoffset；乙式用 clip-path: inset() 動畫。"},"pairs_with":["sc-page-waterfall-wall","sc-neon-frame-forerun","sc-radial-wave"],"pairs_hint":["甲式每格一聲很輕的點亮音或只配全亮那一下；乙式掃描配一條持續的掃過音"],"pitfalls":["甲式描邊和內容亮起要接力、不能同一格開始，否則像整格閃現","甲式的間隔均勻就是它的莊重感，不要學發牌越來越快；格數多可壓到 0.27–0.33 秒","乙式線稿和實體沒對齊，掃過的瞬間元素會跳位；改了字或標誌寬度都要重對","乙式各組要錯開起筆，全部同時畫像印表機；畫完到開始掃之間留約 0.2 秒","掃描線和遮罩前緣不同步會穿幫","兩式都不要再混進位移入場","靜止期所有屬性都要停，包括光暈與殘留高光","來源註明參數是在占位素材上調的，換真素材要重看；牆上的標題用腳本裡真的有的句子"],"caution":["clip-path","svg-stroke","overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"wall-reveal-moves（references/shots/ui-entrance/wall-reveal-moves.md；demos/ui-entrance/wall-reveal-moves/）"}],"aliases":["wall-reveal-moves"],"verified":false},
  {"id":"lm-orbit-badges-to-dashboard","name":"徽章繞圈後撞成儀表板","kind":"product-scene","media":["code-animation"],"use_when":["產品整合了多個來源或模型，先展示「很多」再展示「匯成一個畫面」","需要一個有數字、有圖表的成果畫面"],"avoid_when":["整合對象的標誌沒有使用權","儀表板上的數字是編的"],"viewer_sees":"六個圓形徽章繞著中間的標題轉，越轉越大，然後一起衝向中心，中心擴出一片柔光。光還沒退，儀表板的外框先到，各個面板從放大又模糊的狀態從四面靠攏到位。數字從零數上去，折線畫出來、線頭的圓點跟著跑，橫條依序長出。最後整個介面上移縮小，下方升起一句標語。","timing":{"seconds":[8,10],"ease":"軌道用 ease none 的代理時鐘；面板 expo.inOut 1.0 秒；數字 expo.out 1.3 秒；折線 power2.inOut 1.4 秒","beats":"徽章衝向中心對音樂的轉折；數字數完對旁白唸出數字"},"how":{"code_animation":"徽章位置由一個純函式（時間→角度、半徑、大小）算，掛在 tl.fromTo(orbit,{t:0},{duration:3.05,ease:'none',onUpdate,t:3.05})。柔光：一個小圓 scale 1→260（1.1 秒 expo.out）。面板各自由不同方向與 1.x 倍進場。數字用代理物件；折線 strokeDashoffset；圓點用 getPointAtLength 跟線頭。6.0 秒整個 app y:-70、scale 0.9，逐詞進場照 lm-kit-words-rise-in。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":null},"pairs_with":["lm-sources-wire-hub-dive","web-text-count-up"],"pitfalls":["不把別家產品的標誌做成我們片子的主視覺；用類別名稱或自己畫的中性圖示","數字只用腳本提供的"],"caution":["svg-stroke"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-data-channel-badges-orbit（Badge Orbit to Dashboard）"}],"verified":false},
  {"id":"lm-sources-wire-hub-dive","name":"來源接線到中心再鑽進去","kind":"product-scene","media":["code-animation"],"use_when":["說明「把分散的資料接到一個地方」","要把接上去這個動作演出來（拖一條線）"],"avoid_when":["資料來源只有一兩個","沒有成果畫面可以接在後面"],"viewer_sees":"一句主張先出現又退場。畫面拉遠露出一張接線圖：左邊一排來源、中間一個樞紐、右邊一個輸出。線一條條從來源畫到樞紐，小光點沿線流動。游標抓住最後一個來源的接點，拖一條線進樞紐，樞紐彈一下、擴出一圈光。接著鏡頭直直鑽進樞紐，一片色塊往上掀開，露出儀表板：標題、卡片、數字、營收線依序出現。","timing":{"seconds":[9,10],"ease":"接線 power2.inOut 0.55 秒、每條相隔 0.13 秒；拖線 expo.inOut；鑽入 expo.in 0.8 秒（scale 1→9）；掀開 expo.inOut 0.65 秒","beats":"拖線接上對旁白「接上去」；鑽入對音樂上行"},"how":{"code_animation":"每條線先量長度，strokeDasharray=長度、dashoffset 由長度到 0。拖線與流動光點都由同一個 0→全長的時鐘代理在 onUpdate 裡畫（時間→位置的純函式）。點擊照 lm-kit-cursor-press的縮放用在游標抓取。5.2 秒 tl.to(cam,{duration:0.8,ease:'expo.in',scale:9})，快到底時切到滿版色塊，色塊 yPercent 0→-100 露出儀表板。營收線用 clipPath 的 rect 寬度揭示 1.5 秒。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":null},"pairs_with":["lm-orbit-badges-to-dashboard","lm-cursor-press"],"pairs_hint":["連接音效"],"pitfalls":["鑽入的目標點要設成 transformOrigin，否則會鑽歪","來源名稱用類別或使用者自己的資料來源，不擺別家品牌標誌當裝飾"],"caution":["clip-path","svg-stroke"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-data-content-sources-dragged（Sources Wired to Hub）"}],"verified":false},
  {"id":"lm-device-macro-flip","name":"裝置特寫拉遠翻面再讓位","kind":"product-scene","media":["code-animation"],"use_when":["介紹一個實體裝置或一張卡片式的產品","需要「先看細節、再看全貌、再講賣點」三段"],"avoid_when":["沒有裝置的正反面素材","產品是純軟體且沒有可轉動的物件"],"viewer_sees":"開場是裝置上一圈發光圓環的斜角特寫，數字在跳。鏡頭拉遠並轉正，看到整個裝置。裝置翻過去露出背面再轉回正面，然後滑到畫面左邊稍微縮小、繼續極慢地轉。右邊出現小標、逐詞標題和三條特色。","timing":{"seconds":[6,8],"ease":"拉遠 expo.inOut 2.0 秒；翻面分三段（power2.in 0.7 秒→none 0.5 秒→expo.out 0.8 秒）；靠邊 expo.inOut 1.1 秒","beats":"翻面對旁白提到背面功能；三條特色各對一句"},"how":{"code_animation":"裝置是一個有透視的容器（父層 perspective），建構時 gsap.set 到特寫姿態（放大 2.5 倍，繞 X 軸 38 度、繞 Y 軸 -12 度、繞 Z 軸 -24 度）。tl.to(dev,{duration:2.0,ease:'expo.inOut',rotationX:14,rotationY:-26,rotationZ:-6,scale:0.92,x:0,y:0},0.15)。翻面 rotationY 依序到 168、198、340，正反面用 backface-visibility 切。3.85 秒 x:-420、scale 0.86；特色列 x:-24 進場、間隔 0.12 秒。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":null},"pairs_with":["sc-blur-slide","lm-slow-push-hold"],"pitfalls":["3D 轉動的 transformOrigin 兩端都要寫明","發光用的 drop-shadow 很耗算圖，定格後才加"],"caution":["3d"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-data-copper-device-orbits（Device Macro Flip）"}],"verified":false},
  {"id":"lm-corner-radius-drag","name":"拖一個控制點、數值跟著跳","kind":"product-scene","media":["code-animation","web"],"use_when":["示範一個「可以調」的參數：圓角、大小、間距","從一個小細節講到整個設計系統"],"avoid_when":["參數變化在畫面上看不出差別"],"viewer_sees":"特寫一張卡片的左上角，一個小控制點被拖動，卡片的角跟著變圓，旁邊的讀數從零數到 40 px、進度條同步填滿。鏡頭拉遠到整張卡片，照片由下往上揭開、標題逐詞出現。卡片再縮小落進 3×3 格子的正中間，周圍八格依序出現，游標過來點下卡片上的按鈕。","timing":{"seconds":[7,8],"ease":"數值 power3.inOut 1.3 秒；拉遠 expo.inOut 1.0 秒；卡片縮入格子 expo.inOut 0.95 秒","beats":"數值停下對旁白唸出那個數字"},"how":{"code_animation":"一個代理物件 R.r 同時驅動三樣東西：tl.to(R,{r:目標,duration:1.3,ease:'power3.inOut',onUpdate:()=>{卡片 borderRadius、控制點位置、讀數文字、進度條 scaleX}},0.7)。鏡頭容器初始放大對準左上角，2.15 秒回到 scale 1。4.6 秒卡片 scale 到格子大小，其他格依序 scale 0.86→1（相隔 0.07 秒）。最後點擊照 lm-kit-cursor-press。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":"互動教學頁可直接做成真的滑桿：input 事件同時更新圖形與讀數（見 math-concept-page 的滑桿做法）。"},"pairs_with":["lm-cursor-press","lm-list-highlight-drives-demo"],"pitfalls":["讀數、圖形、控制點一定由同一個值推出來，不要三個各自補間","讀數用等寬數字"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-data-corner-radius-drag（Corner Radius Drag）"}],"verified":false},
  {"id":"lm-photos-sort-into-folders","name":"一堆東西自己分類進資料夾","kind":"product-scene","media":["code-animation"],"use_when":["產品會自動整理、分類、歸檔","要把「亂 → 整齊」演出來"],"avoid_when":["分類超過三四類","被整理的東西沒有圖像可用"],"viewer_sees":"標題退場後，十二張照片亂七八糟地掉成一堆，狀態列寫著有幾張新的。照片堆往上收攏，下方升起三個半透明資料夾。接著一次一個資料夾：屬於它的四張照片飛到上方排成扇形，再落進口袋，資料夾被壓得沉一下、彈回，計數加到 4。三個都收完，狀態變成完成，結尾標題出現，畫面慢推。","timing":{"seconds":[8,9],"ease":"掉落 expo.out 0.85 秒、每張相隔 0.045 秒；飛入 expo.inOut 0.6 秒再落下 expo.out 0.45 秒；資料夾回彈 back.out(2.4)","beats":"每個資料夾收完對一個小節；完成對旁白收尾"},"how":{"code_animation":"每張照片的三組座標（亂堆、收攏、資料夾上方扇形）預先寫成表。亂堆：由下方 160 px、兩倍旋轉進場。分類：tl.to(el,{duration:0.6,ease:'expo.inOut',rotation:扇形角,scale:0.74,x,y},t)，t+0.6 改 zIndex 到口袋後面再 y 落下。資料夾 tl.to(f,{duration:0.14,y:10}) 接 back.out 回彈；計數用代理物件。狀態列的轉圈用有限圈數（例如 4 圈、3.4 秒、ease none）。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":null},"pairs_with":["cm-cards-accumulate-counter","pr-enter-longer-than-exit"],"pairs_hint":["紙張落下音效"],"pitfalls":["一次只整理一類，三類同時飛會看不懂","zIndex 用 tl.set 在明確時間切換，時間 ≥0.05 秒","文字跟著慢漂、呼吸或慢推時，算出來的片會一格一格跳或邊緣微閃（字只畫在整數像素上）：給那個元素加 will-change: transform，或改成短進場後完全靜止；見 code-animation-video 的 references/pitfalls.md〈文字與字型〉「文字進場之後還在一格一格跳」"],"caution":["overshoot"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-flow-files-organize-themselves（Photos Sort into Folders）"}],"verified":false},
  {"id":"lm-presenter-word-sync-slash","name":"大字跟著講者的話出現","kind":"product-scene","media":["live-footage"],"use_when":["講者對鏡頭講一段主張：舊做法結束了、新做法是什麼","有去背的講者片段和逐詞時間"],"avoid_when":["沒有逐詞時間戳","去背品質不好","講者講的是細節說明而不是口號"],"viewer_sees":"講者的去背畫面站在暗色格線背景前，全程極慢推近。他每說一句，前景小膠囊裡的詞跟著他的嘴一個個出現；句子裡最重的那個詞則用超大的字從他腦後升起。說到「結束了」，一道斜線劃過那個大字，字變淡掉落。說到新做法，一條色帶橫掃而出、大字壓在上面。接著他往右滑開，品牌名在他身後出現並被一個手繪圈圈住，特色標籤隨他唸到一個彈一個。最後他走出畫面，品牌和標籤移到正中間。","timing":{"seconds":[10,14],"ease":"前景詞 expo.out 0.4 秒；大字逐字母 expo.out 0.55 秒、間隔 0.035 秒；斜線 power3.out 0.32 秒；色帶 expo.inOut 0.5 秒；講者滑開 expo.inOut 0.85 秒","beats":"所有時間都是「講者片段裡的秒數＋片段起點」；每個詞比實際說出早 0.05–0.12 秒出現，嘴型才對得上"},"how":{"code_animation":"定義 at(t)=T0+t，T0 是講者片段在合成裡的起點，所有 tween 位置都寫 at(逐詞時間)-0.06。層次：背景格線→大字→去背講者→前景膠囊。大字 tl.fromTo(chars,{opacity:0,yPercent:70},{duration:0.55,ease:'expo.out',stagger:0.035,opacity:1,yPercent:0},t)。斜線用 strokeDashoffset。色帶 scaleX 0→1（transformOrigin 左），退場時 origin 改右。特色標籤 back.out(2.4) 0.55 秒，彈出後底色由強調色退回中性色 0.7 秒。","live_footage":"逐詞時間用既有 STT 流程取得（單人講者照預設引擎順序）；去背用既有 remove-background 流程。合成在 HyperFrames 裡把去背片段當 video clip，或 ffmpeg 兩層 overlay。聲音用原片音軌，不另外配。","slides_web":null},"pairs_with":["cm-title-behind-presenter-takeover","cm-keyword-caption-build","cm-topic-cloud-behind-presenter"],"pitfalls":["畫面上的字只能是講者真的說出的詞","講者片段結束的時間要先量好，他「走出畫面」的動畫必須在片段結束前完成","橫式素材不自動裁成直式"],"caution":["svg-stroke","overshoot"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-flow-presenter-slashes-out（Presenter Word-Sync Slash）"}],"verified":false},
  {"id":"lm-moodboards-hardcut-snap","name":"三組圖板硬切後排整齊","kind":"product-scene","media":["code-animation"],"use_when":["展示「很多零散參考 → 一份整理好的東西」","需要快節奏的蒙太奇感"],"avoid_when":["素材圖片不足二十張","內容需要觀眾看清每一張圖"],"viewer_sees":"第一組幾張圖卡從各自的方向快速滑進來，然後朝反方向極慢地漂，快要換場時加速衝出去；畫面硬切到第二組，再硬切到第三組，第三組在切換前猛推一下。最後所有圖一起啪地排成 3×3 的整齊格子（從中心往外依序出現），標題、副標和分享按鈕到位。","timing":{"seconds":[8,9],"ease":"每張卡三段：進場 expo.out 0.75 秒、漂移 ease none、離場 power3.in 0.4 秒；收成格子 expo.out 0.7 秒、由中心錯開 0.05 秒","beats":"三次硬切都對在拍點上；最後收成格子對重拍"},"how":{"code_animation":"每張卡有自己的方向向量 (dx,dy)：tl.fromTo(el,{opacity:0,scale:0.96,x:dx,y:dy},{duration:0.75,ease:'expo.out',opacity:1,scale:1,x:dx*0.16,y:dy*0.16},a)；接 tl.to(el,{duration:到切點前 0.4 秒,ease:'none',x:dx*-0.12,y:dy*-0.12})；再 tl.to(el,{duration:0.4,ease:'power3.in',x:dx*-0.9,y:dy*-0.9})。換組用可見性硬切。第三組切前 0.25 秒整組 scale 1→1.07（power2.in）。格子用 stagger:{each:0.05,from:'center',grid:[3,3]}。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":null},"pairs_with":["lm-question-over-montage-counter","lm-pullback-gallery-cta"],"pairs_hint":["快門音效"],"pitfalls":["每組內各卡方向要不同，但同一張卡的進、漂、出在同一條直線上","這裡是刻意的硬切蒙太奇；A 模式每格之間仍照我們的轉場規則"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-grid-angle-moodboards-hard（Moodboard Snap）"}],"verified":false},
  {"id":"lm-gallery-pan-constant-subject","name":"鏡頭橫移主角不動換畫風","kind":"product-scene","media":["code-animation"],"use_when":["展示同一個東西可以有很多種風格或版本","要讓「同一個」和「很多種」同時成立"],"avoid_when":["版本之間差異很小","沒有能跨版本保持同一輪廓的主體"],"viewer_sees":"鏡頭沿著一排畫板等速往右移。一架紙飛機始終停在畫面正中央、輕輕起伏，但每進入一塊畫板，它就換成那塊畫板的畫風，畫板下方的標籤依序出現。到最後一塊，紙飛機抬頭往上衝出畫面，鏡頭跟著往上，牆上開出一個圓形徽章，紙飛機落在徽章裡，名稱逐詞出現。","timing":{"seconds":[8,10],"ease":"橫移 sine.inOut 5.3 秒；衝出 power3.in 0.6 秒；徽章打開 expo.out 0.8 秒","beats":"每換一塊畫板對旁白唸到那個風格名稱（約 1.25 秒一塊）"},"how":{"code_animation":"世界容器的位置由鏡頭物件 CAM{fx,fy,s} 算：x=960-fx*s。同一個主體畫五份、各放在自己的畫板裡並用畫板的邊界裁切（overflow:hidden），五份都對齊螢幕中心，於是看起來是一個不動的主體被換了畫風。tl.to(CAM,{duration:5.3,ease:'sine.inOut',fx:終點,onUpdate:render},0.05)；起伏用另一個代理值進 sin。最後 tl.to(PL,{duration:0.6,ease:'power3.in',dy:-1150})。徽章用 clipPath circle(0)→circle(230px)。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":"簡報：同一張圖的多種風格可用橫向捲動頁加 position:sticky 的主體做出類似效果。"},"pairs_with":["lm-moodboards-hardcut-snap","sc-blur-slide"],"pitfalls":["各版本的主體輪廓與位置要完全一致，才有「換畫風」而不是「換東西」的感覺"],"caution":["clip-path"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-grid-pan-settles-embroidered（Gallery Pan, Constant Subject）"}],"verified":false},
  {"id":"lm-social-proof-wall","name":"一面斜著漂的貼文牆","kind":"product-scene","media":["code-animation","slides"],"use_when":["要表達「很多人在談這件事」","手上有自己蒐集並取得同意的心得、留言或作品截圖"],"avoid_when":["素材是別人的社群貼文而沒有取得同意","需要觀眾讀清每一則內容"],"viewer_sees":"黑底上方一行標題。六到十四張貼文卡排成兩列，整面牆斜向一側放在景深裡，卡片由下往上快速依序出現後，整面牆在五秒半內等速地微微轉正並靠近，沒有其他動作。","timing":{"seconds":[5,6],"ease":"牆面 ease none（rotationY 18°→12°，同時微微位移與靠近）；卡片 0.45 秒、間隔 0.035 秒","beats":"當背景鋪在旁白底下；標題對旁白的那句話"},"how":{"code_animation":"父層設 perspective，牆 tl.fromTo(wall,{rotationY:18,x:x0,z:z0},{duration:5.5,ease:'none',rotationY:12,x:x1,z:z1},0.05)。卡片 tl.fromTo('.tile',{opacity:0,y:50},{duration:0.45,stagger:0.035,opacity:1,y:0},0.05)。每張卡保持原比例、完整顯示不裁切；各列照總寬度平均分配。標題淡入 0.3 秒。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":"簡報或網頁：CSS perspective＋rotateY(12deg) 的靜態斜牆，加一個很慢的 translateX 漂移。"},"pairs_with":["lm-slow-push-hold","lm-pullback-gallery-cta"],"pitfalls":["來源技能會自動搜尋並錄下別人的社群貼文；我們不做這一步，只用使用者自己提供、已取得同意的素材，並遮掉不必要的個資","標題用腳本裡的話"],"caution":["3d"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-grid-social-proof-wall（Social Proof Wall）"}],"verified":false},
  {"id":"lm-scan-flag-crumble","name":"掃描標出問題再碎成粉塵","kind":"product-scene","media":["code-animation"],"use_when":["產品會「找出並移除」某種不該存在的東西","要把「消失」這件事演得有重量"],"avoid_when":["要移除的東西不該被戲劇化（例如涉及真實個人）","片子調性輕鬆活潑"],"viewer_sees":"一張資料卡升起，上面幾條資訊依序出現。一條掃描線由左掃到右，掃過的每一條被標亮並彈出小標籤。然後所有文字的每個字母先變灰，再各自往上飄、歪斜、壓扁、變模糊消失，同時一批小粒子往右上方飄散。空出來的地方，一句結論從右邊滑進來並打字出現，底下落定一張「已移除幾筆」的卡，數字數上去、勾畫出來。","timing":{"seconds":[6,8],"ease":"掃描 power2.inOut 0.9 秒；碎裂每個字母 power2.in 0.6 秒；粒子 power2.out 0.9–1.4 秒；結論 expo.out 1.0 秒","beats":"掃描對旁白「找到了」；碎裂對「全部清掉」"},"how":{"code_animation":"碎裂：每個字母一個 span，方向、角度、延遲由帶種子的函式 R(min,max) 決定。tl.to(g,{duration:0.6,ease:'power2.in',opacity:0,rotation:R(-28,28),scaleY:0.4,skewX:R(-20,20),x:R(10,40),y:R(-90,-50)},t)。粒子：幾十個小方塊，建構時依種子放好，淡入 0.08 秒後往右上飄並縮小淡出。掃描線是一條細長元素的 x 補間；被掃到的項目在掃描線經過它的時間點亮。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":null},"pairs_with":["lm-pain-words-struck","cm-copy-correction"],"pairs_hint":["碎裂與風聲音效"],"pitfalls":["示範資料一律用虛構的範例資料，不放真實個資","逐字母＋模糊很吃效能，文字量控制在兩三行內"],"caution":["svg-stroke"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-prompt-find-crumbles-ink（Scan, Flag, Crumble）"}],"verified":false},
  {"id":"lm-pain-words-struck","name":"痛點一個個被頂上去劃掉","kind":"product-scene","media":["code-animation","slides"],"use_when":["列舉三個舊做法的痛點，再給一個簡單的新做法","開頭有一個固定的引導詞（例如：不用再…）"],"avoid_when":["痛點超過四個","新做法沒辦法用一句話表達"],"viewer_sees":"一個標亮的引導詞固定在左邊。第一個痛點詞在它旁邊打字出現；第二個打出來時，把第一個往上頂一行，第一個變灰並被一條線劃掉；第三個再頂一次。鏡頭全程從略近慢慢拉遠並跟著往上。然後整串往上飄走，一個輸入框升起，打進一句話、按下送出，一則回覆立刻彈出來並打勾。","timing":{"seconds":[7,8],"ease":"上頂 expo.out 0.55 秒；刪除線 expo.out 0.45 秒（晚 0.18 秒）；整串離場 power3.in 0.45 秒","beats":"每個痛點詞對旁白唸到它；送出對「只要…」"},"how":{"code_animation":"痛點詞放在同一個基準位置，每來一個新詞就把舊的 tl.to(it,{duration:0.55,ease:'expo.out',y:-行高*n},t) 並把顏色補間到灰色，刪除線 scaleX 0→1（transformOrigin 左）。打字用代理物件控制顯示的字數（ease none），游標閃爍用 tl.set 排。鏡頭容器 scale 1.22→1（3.9 秒）。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":"簡報：三個痛點逐按出現並加上刪除線（text-decoration 不能動畫，用一條絕對定位的線做 scaleX）。"},"pairs_with":["cm-copy-correction","lm-whip-to-send-smear"],"pitfalls":["痛點詞要用講者的原話","被劃掉的詞仍要看得清楚，灰度不要太淡"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-prompt-waiting-guessing-forgetting（Pain Words Struck Out）"}],"verified":false},
  {"id":"lm-whip-to-send-smear","name":"鏡頭甩向送出鈕換出答案","kind":"product-scene","media":["code-animation"],"use_when":["示範「問一句就得到清楚答案」","要強調送出那一下的速度感"],"avoid_when":["答案需要長篇閱讀","片子其他段落已經很多鏡頭甩動"],"viewer_sees":"兩行開場字先後出現又退場。一個大輸入列升起，兩行問題被打進去，輸入列自己長高容納第二行。游標滑向送出鈕，鏡頭猛地甩過去放大，畫面瞬間糊一下又清楚。一隻手形游標按下去，整個介面往下被拉長抹掉。答案卡升起，分隔線畫開，三條重點依序滑入並各自打勾。","timing":{"seconds":[7,8],"ease":"甩鏡 expo.inOut 0.55 秒；抹掉 power3.in 0.34 秒；答案卡 expo.out 0.9 秒；重點 expo.out 0.7 秒","beats":"甩鏡對音樂的切分；每條重點對旁白一句"},"how":{"code_animation":"鏡頭容器 tl.to(cam,{duration:0.55,ease:'expo.inOut',scale:S,x:960-SX*S,y:540-SY*S},3.42)（SX、SY 是送出鈕中心），同時內容層 blur 0→10→0（0.22＋0.3 秒）。點擊照 lm-kit-cursor-press。抹掉：tl.to(drop,{duration:0.34,ease:'power3.in',opacity:0.2,scaleY:1.7,y:820},4.3) 後隱藏。答案卡 y:70 升起；分隔線 scaleX 0→1 間隔 0.25 秒；每條重點的勾在該條進場後 0.75 秒彈出。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":null},"pairs_with":["lm-caret-ride-prompt-to-button","lm-cursor-press"],"pairs_hint":["呼嘯與點擊音效"],"pitfalls":["輸入列長高動到 height，只此一處可以接受","甩鏡的模糊只給 0.5 秒，久了會暈"],"caution":["blur"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-prompt-whip-submit-smear（Whip to Send, Smear to Answer）"}],"verified":false},
  {"id":"lm-headline-splits-thumbnail-grows","name":"標題裂開縮圖長成大卡","kind":"product-scene","media":["code-animation"],"use_when":["從一句話帶出「它變成了這個成品」","成品是一張圖、一支影片或一則貼文"],"avoid_when":["沒有成品畫面","標題無法自然分成左右兩半"],"viewer_sees":"一行標題被打字打出來，其中兩個詞先後被選取框閃一下。標題左右兩半各自往外讓開，一張小縮圖在中間的空隙彈出來，四角對焦框扣上、一道掃描光掃過。接著縮圖放大成一張完整的貼文卡片，標題往上飄走，卡片旁依序出現作者、標題、說明和幾顆互動按鈕。游標飛來按下喜歡，愛心彈出、數字往上翻一格，最後浮出一則確認提示。","timing":{"seconds":[8,9],"ease":"裂開 expo.inOut 0.6 秒；縮圖 back.out(2.4) 0.55 秒；放大 expo.inOut 0.95 秒；數字翻動 expo.out 0.35 秒","beats":"縮圖彈出對旁白「變成…」；按下喜歡對一個輕拍"},"how":{"code_animation":"標題分左右兩個容器，tl.to(left,{x:-112,...}) 與 tl.to(right,{x:112,...}) 同時。卡片從頭到尾是同一個元素：先 scale 0→0.23（縮圖大小），3.3 秒 tl.to(card,{duration:0.95,ease:'expo.inOut',scale:1,x:0})，所以沒有替換的跳動。選取框 scaleX 0→1（0.3 秒）再淡出。數字翻動：舊數字 yPercent 0→-100、新數字 100→0，外層 overflow:hidden。點擊照 lm-kit-cursor-press。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":null},"pairs_with":["lm-cursor-press","lm-odometer-name-handoff"],"pitfalls":["縮圖和大卡必須是同一個元素放大，不要交叉淡化兩個元素","互動數字只能用真實或明確標示為示意的數字"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-reveal-headline-generated-image（Headline Splits, Thumbnail Grows）"}],"verified":false},
  {"id":"lm-laptop-pullback-multi-device","name":"筆電特寫拉遠處處同步","kind":"product-scene","media":["code-animation"],"use_when":["同一件工作可以在多個裝置或工具上同步看到","要從「一個細節」擴到「整個生態」"],"avoid_when":["實際上只支援一個平台","周邊工具超過四五個"],"viewer_sees":"特寫筆電螢幕：任務步驟一條條出現並打勾，進度條往前走。鏡頭拉遠看到整個桌面，手機從右邊滑進來，上面是同一個任務、同樣的進度。幾條線從中間畫出去連到周圍的終端機、聊天和合併請求卡片，小光點沿線跑過去。最後兩條進度條同時衝到滿、狀態同時變成完成，兩台裝置一起輕彈一下，下方升起一行說明。","timing":{"seconds":[6,8],"ease":"拉遠 expo.inOut 1.1 秒（scale 2→1）；手機 expo.out 0.9 秒；連線 power2.out 0.5 秒、相隔 0.12 秒；同步完成 expo.out 0.5 秒","beats":"同步完成的那一格對旁白「同時」或音樂重拍"},"how":{"code_animation":"鏡頭容器 tl.fromTo(cam,{scale:2.05,y:87},{duration:1.5,ease:'none',scale:2},0.05) 當特寫時的微動，1.5 秒 tl.to(cam,{duration:1.1,ease:'expo.inOut',scale:1,y:0})。兩條進度條用同一組時間與數值（scaleX 到 0.82，再一起到 1），這是「同步」的視覺證據。連線 strokeDashoffset 畫出後改成虛線；光點用 getPointAtLength。完成時兩台 scale 1→1.015 yoyo 一次。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":null},"pairs_with":["lm-sources-wire-hub-dive","sc-blur-slide"],"pitfalls":["兩個裝置上的數值與時間必須完全一致，差一格就破功","周邊卡片用通用名稱（終端機、團隊聊天），不擺別家品牌介面"],"caution":["svg-stroke","loop"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-reveal-laptop-phone-terminal（Laptop Pullback, Everywhere at Once）"}],"verified":false},
  {"id":"lm-sketch-scan-to-color","name":"草稿被一條掃描線刷成成品","kind":"product-scene","media":["code-animation","slides","web"],"use_when":["展示「草圖 → 成品」「之前 → 之後」的轉換","產品會把粗略的輸入變成完成的輸出"],"avoid_when":["前後兩張圖輪廓對不上","轉換過程其實需要很多步驟，不該被簡化成一下"],"viewer_sees":"製圖紙上有一個鉛筆線稿的物件，尺寸標線從兩邊畫出來、標籤彈出。一條直的掃描線由左掃到右，掃過的地方線稿變成上色的成品。標線和標籤淡掉，一片場景從物件位置以圓形擴開鋪滿畫面，物件沿著弧線飛一圈升到上方，往下射出一道由細變寬的光束，一個方塊在光束裡彈出來慢慢上升。","timing":{"seconds":[7,8],"ease":"掃描 power2.inOut 0.75 秒；場景擴開 expo.inOut 0.95 秒；光束先細線 0.25 秒再張開 expo.out 0.45 秒","beats":"掃描線掃完對旁白「變成」；光束張開對音樂亮點"},"how":{"code_animation":"線稿與成品兩張圖疊在同一位置。成品層 clipPath inset(0 100% 0 0)→inset(0)，和掃描線的 x 用同樣的時間與 ease（0.75 秒 power2.inOut），兩者才會貼在一起。場景 clipPath circle(0 at 物件位置)→circle(1900px)。物件飛行用 keyframes 三段。光束用 polygon 的 clip-path 從細條變成梯形。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":"網頁或簡報的前後對比：兩張圖疊放，用 clip-path inset 的 transition 做一次性的掃描揭示。"},"pairs_with":["cm-paired-before-after-swap"],"pairs_hint":["掃描音效"],"pitfalls":["線稿和成品必須像素對齊","掃描線和揭示邊界要用同一條曲線，不然會一前一後"],"caution":["clip-path","svg-stroke"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-reveal-sketch-pod-snaps（Sketch Scanned to Color）"}],"verified":false},
  {"id":"lm-list-highlight-drives-demo","name":"亮底走到哪圖形演到哪","kind":"product-scene","media":["code-animation","slides"],"use_when":["逐項解釋一組抽象的設定或原則（節奏、對比、間距…）","每一項都能用同一個圖形演出差別"],"avoid_when":["項目之間沒有共同的示範對象","超過六項"],"viewer_sees":"標題退場後，左邊排出六個項目，右邊是一大片圓點陣。一條亮底從第一項開始，每 1.25 秒往下走一項：走到的那項變深色並往右挪一點、底下出現一句說明，上一項變回灰色；右邊的點陣同時演出那一項的效果（擴散的波、上下擺的粗帶、彈起的環、掃過的分界線、最後整片染色）。走完後清單往左退場，點陣移到畫面中間，下方出現結語。","timing":{"seconds":[10,12],"ease":"亮底移動 expo.inOut 0.5 秒；項目文字 expo.out 0.45 秒；每個示範有 0.35 秒的漸入與漸出","beats":"每項 1.25 秒是下限；有旁白時每項的長度照旁白那一句"},"how":{"code_animation":"點陣畫在 Canvas，draw(t) 是純函式：依目前時間算出「現在是第幾個模式、模式內進度、0.35 秒的進出包絡」，再算每個點的大小與顏色。由一個全片長的 ease none 代理時鐘驅動。左邊 tl.to(hl,{duration:0.5,ease:'expo.inOut',y:i*列高},t-0.15)，舊項目顏色補間回灰、說明淡出；新項目 x:22、說明升起。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":"簡報：左邊清單逐按移動亮底，右邊換成對應的示意圖；互動頁可讓讀者自己點清單切換示範。"},"pairs_with":["lm-corner-radius-drag","cm-decompose-scan"],"pitfalls":["同一時間只有一項是亮的","示範圖形要大到在手機上也看得出差別"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-type-demonstrate-parameter-system（Highlight Walks the List）"}],"verified":false},
  {"id":"lm-agent-shortlist-status-rows","name":"名單建立核准再逐列推進","kind":"product-scene","media":["code-animation"],"use_when":["示範一個有「產生名單 → 人按核准 → 逐筆執行」流程的工具","要強調人在中間有把關的一步"],"avoid_when":["流程沒有人工核准這一步","名單資料是真實個人而未經同意"],"viewer_sees":"一句主張先在畫面中央出現，然後縮小靠到左欄。右邊面板滑入，頂端一條進度線跑完，名單一列列升起，每列的符合度橫條長出來、百分比數上去，總觸及數也數上去。游標過來按下核准。主張換成第二句，面板標題交叉換字，每一列的狀態徽章依序從「已寄出」換成「已開啟」再換成「已回覆」，回覆的那列底色變亮，最後跳出完成提示。","timing":{"seconds":[9,10],"ease":"主張靠邊 expo.inOut 1.0 秒；列 expo.out 0.6 秒；橫條與數字 expo.out 0.9 秒；徽章 back.out(2.4) 0.45 秒","beats":"核准的點擊對旁白「你按一下」；狀態前進對音樂小拍"},"how":{"code_animation":"主張用同一個元素從中央（x 位移＋scale 1.25）補間到左欄位置。每列 t：列進場、t+0.15 橫條 scaleX 到 符合度/100，同時代理物件數百分比。點擊照 lm-kit-cursor-press。狀態徽章：三個徽章疊同一位置，依時間一個淡出、下一個 scale 0.85→1 彈入。面板標題換字用兩個重疊節點交叉淡化，不改同一節點的文字。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":null},"pairs_with":["cm-checklist-synced-ticks","lm-cursor-press"],"pitfalls":["名單一律用虛構範例，不放真實姓名與頭像","狀態徽章的三個階段位置要重合"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-ui-agent-shortlists-influencers（Shortlist, Approve, Status Rows）"}],"verified":false},
  {"id":"lm-dot-becomes-everything","name":"一個點一路變形再變回來","kind":"product-scene","media":["code-animation"],"use_when":["講設計原則或系統的幾個層次（形狀、參考線、節奏、細節）","想用一個元素貫穿整段"],"avoid_when":["各層次之間沒有遞進關係","片長不夠九秒"],"viewer_sees":"一個小圓點跟在一行打字的句尾。句子被擦掉，圓點滑回中央，脹成一個大圓。圓的填色退掉變成線框，十字參考線、外框和控制點長出來。接著變成一圈圈同心圓依序畫出。同心圓收成一個刻度盤，弧線掃到某個角度、讀數跟著數到同樣的度數。最後全部縮回一個點，點滑到左邊變成標誌，名稱從它旁邊擦出。","timing":{"seconds":[9,10],"ease":"圓點脹大 expo.inOut 0.75 秒；參考線 expo.out 0.8 秒；同心圓 expo.out 0.8 秒、相隔 0.07 秒；弧線與讀數 expo.inOut 0.95 秒；收回 power3.in 0.55 秒","beats":"每個階段對旁白講到那個層次；每階段約 1–1.2 秒"},"how":{"code_animation":"全部畫在同一個 SVG、同一個圓心（縮放都用 svgOrigin 指到圓心）。圓點脹大後在一格內換成同大小的 SVG 圓（tl.set 接力，兩者重合所以看不出來）。線框：fillOpacity 到 0。同心圓與弧線都用 strokeDashoffset。讀數與弧線用同一條 ease 與時長，數字才會和弧線一起停。每個階段的小標用同一組進出手法（y:18 升入、y:-14 退出）。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":null},"pairs_with":["lm-list-highlight-drives-demo","pr-enter-longer-than-exit"],"pitfalls":["所有階段共用同一個圓心，換階段時不能有位移","SVG 縮放的原點兩端都寫，並避免 svgOrigin 和 transformOrigin 混用"],"caution":["svg-stroke"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-ui-blueprint-flash-authored（One Dot Becomes Everything）"}],"verified":false},
  {"id":"lm-research-board-pick-two","name":"掃過五張卡挑兩張再改作","kind":"product-scene","media":["code-animation"],"use_when":["說明「研究一批參考 → 挑出最好的 → 為你產出新的」","要讓挑選有理由（旁邊有說明）"],"avoid_when":["參考對象是別家公司的真實素材而沒有使用權","沒有「為什麼選它」可以講"],"viewer_sees":"一個小狀態牌轉圈後打勾。五張卡片升起排成一排，一條掃描光由左到右掃過，掃到的卡片亮一下、下方出現數據。其中兩張被圈起並標上名次，其他三張變暗變灰。落選的沉下去，兩張入選的滑到中央放大，左右各拉出一條線連到一段說明。接著兩張縮成右上角的小縮圖，兩張新的大卡從模糊中浮出，底下標註「根據哪一張」，最後出現標題和按鈕。","timing":{"seconds":[9,10],"ease":"卡片 expo.out 0.9 秒、相隔 0.06 秒；掃描 power1.inOut；入選放大 expo.inOut 0.9 秒；縮成縮圖 expo.inOut 1.0 秒；新卡 expo.out 1.0 秒","beats":"掃描對旁白「看過所有…」；圈選對「這兩個最好」；新卡對「這是你的版本」"},"how":{"code_animation":"掃描光是一條細長元素 x 補間；每張卡在光經過它的時間做一次亮度 1→1.25→1（0.12 秒 yoyo）並帶出數據。落選：opacity 0.32＋去飽和。入選卡用 x／y／scale 補間到中央，transformOrigin 設左上以便算位置。說明連線 scaleX 0→1。入選卡再補間到角落（scale 更小、rotation 6°）。新卡 scale 0.86、y 40、模糊進場，卡內圖片同時 1.12→1 慢收。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":null},"pairs_with":["lm-scan-flag-crumble","lm-slow-push-hold"],"pitfalls":["參考卡片用自己的素材或明確的示意圖，不重製別家的廣告","落選卡變暗後要留在畫面上一會兒，觀眾才知道是從五張裡挑的"],"caution":["blur","loop"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-ui-research-evidence-recreated（Research Board, Pick Two）"}],"verified":false},
  {"id":"lm-tilted-wall-dive-match-cut","name":"斜牆挑一張鑽進去看細節","kind":"product-scene","media":["code-animation"],"use_when":["從「一大堆」聚焦到「這一個」再看它的細節","素材庫、作品集、商品列表這類內容"],"avoid_when":["牆上的圖不夠多（少於二十張會稀疏）","沒有詳情畫面可以接"],"viewer_sees":"標題往上離場的同時，一整面傾斜的照片牆從下方升上來，之後朝左上角等速慢漂。一張卡片落在牆前，上面的篩選標籤依序出現，其中一個被按下，牆上符合的照片亮起外框、其他的變暗變灰。卡片退場，鏡頭直直衝進其中一張照片直到它佔滿畫面；一刀切到同一張照片的平面版，它再縮到左邊變成詳情頁的大圖，右邊資訊欄一條條滑入。最後下載鈕被按下，進度填滿，上方落下完成提示。","timing":{"seconds":[10,12],"ease":"牆升起 expo.out 1.3 秒；漂移 ease none 3 秒；衝入 expo.in 0.85 秒（scale 1→7.5）；落成詳情 expo.inOut 1.0 秒","beats":"篩選按下對旁白說出那個類別；衝入對音樂上行，切點對重拍"},"how":{"code_animation":"牆是一個做了 3D 傾斜的容器，裡面再包一層 drift 做位移。衝入：tl.fromTo(wallCam,{scale:1},{scale:7.5,transformOrigin:目標照片中心,ease:'expo.in',duration:0.85},4.3)，結束那一格切換可見性到滿版的同一張照片（匹配剪接），照片本身 scale 1.12→1 接住動勢。再 tl.fromTo(hero,{borderRadius:0,height:1080,width:1920,x:0,y:0},{duration:1.0,ease:'expo.inOut',borderRadius:24,height:760,width:1040,x:180,y:160})（或改用 scale＋裁切避免動寬高）。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":null},"pairs_with":["lm-pullback-gallery-cta","lm-cursor-press"],"pairs_hint":["上升與落定音效"],"pitfalls":["衝入終點的畫面和切過去的平面照片要對齊（同一張、同樣裁切）","被按下的篩選標籤用腳本裡的類別名"],"caution":["layout-size"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-ui-tilted-wall-lifestyle（Tilted Wall Dive）"}],"verified":false},
  {"id":"lm-mode-switch-throw","name":"開關把手後縮再甩到下格","kind":"product-scene","media":["code-animation","web"],"use_when":["說明有幾種模式可切換（手動、半自動、全自動）","要讓「由你決定」這件事被看見"],"avoid_when":["模式只有開和關兩種（一個普通開關就夠）"],"viewer_sees":"幾句陳述一個詞一個詞落下（先半透明、低一點，再坐實），已完成的項目打勾。一句主張打字出現，旁邊推進一個盾牌圖形。接著出現一個三段式的玻璃開關：把手先往反方向縮一下，再甩到第二格，底下的說明跟著換；再縮一下甩到第三格，把手整個亮起來。最後一顆光球亮起，一道光束往右射出再分成幾條，連到它現在負責的幾項工作，每項旁邊的小開關依序撥開。","timing":{"seconds":[10,12],"ease":"把手後縮 power2.out 0.16–0.18 秒（退 22–26 px）；甩出 expo.out 0.5 秒；說明切換 0.2 秒出、0.5 秒進；光束 power2.in 0.4 秒再分支 power2.out 0.45 秒","beats":"每次甩動對旁白唸出那個模式名稱"},"how":{"code_animation":"把手位置：tl.to(knob,{duration:0.18,ease:'power2.out',scaleX:0.96,x:目前-26},t)；tl.to(knob,{duration:0.5,ease:'expo.out',x:下一格},t+0.18)；scaleX 用 back.out(3) 0.4 秒回 1。段落標籤顏色在把手到位後 0.07 秒切換。逐詞落下：先在一格內設到 opacity 0.62、y 10，0.08 秒後 0.35 秒 expo.out 到位。光束與分支用 strokeDashoffset，分支後 0.25 秒帶出工作項目，再 0.5 秒撥開小開關（back.out(2)）。","live_footage":"算成整格插入片段，用ffmpeg 的 xfade 濾鏡接進主片；旁白與音效照既有工具另外上。","slides_web":"網頁的分段切換元件：把手用 transform:translateX 的 transition 0.5s cubic-bezier(.16,1,.3,1)，切換前加一個 0.16 秒的反向 keyframe。"},"pairs_with":["pr-enter-longer-than-exit","cm-checklist-synced-ticks"],"pairs_hint":["開關音效"],"pitfalls":["後縮幅度不超過把手寬度的四分之一，太大像壞掉","盾牌等圖示用自己畫的 SVG"],"caution":["svg-stroke","overshoot"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-ui-you-keep-control（Mode Switch Throw）"}],"verified":false}
 ]
}
AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_PRODUCT_SCENE_JSON_EA52BD33BB

# motion-craft/assets/catalog/rhythm.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/rhythm.json")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/rhythm.json" <<'AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_RHYTHM_JSON_034D5C29A5'
{
 "kind": "rhythm",
 "count": 18,
 "entries": [
  {"id":"sc-beat-cut-moves","name":"三連白閃逐級逼近定格","kind":"rhythm","media":["code-animation","live-footage"],"use_when":["全片最重要的一個數字、一句話或一個成果要被「加冕」","同一個畫面可以由遠到近切出三個層次（全貌、主體、關鍵細節）","有明確拍點的音樂或可以配三聲快門音效"],"avoid_when":["三個畫面是不同主題或不同產品（觀眾會認不得是同一件事）","沒有聲音的版本","全片已經用過一次硬切連打"],"viewer_sees":"畫面先緩緩推近一秒，接著白光一閃，硬切成同一畫面較近的裁切；再閃兩次，一次比一次近，間隔略為變短。每次切入畫面都微微一沉像被快門震到，最後停在最近的特寫上不動。","timing":{"seconds":[4.0,5.0],"ease":"白閃用 power2.out 在 0.13 秒內由 0.95 降到 0；切入後的回落用 power2.out 0.2 秒。切換本身不補間，硬切才有快門感。","beats":"三個切點落在拍上，間隔由 0.73 秒縮到 0.6 秒；每閃配一聲快門。切完至少停 2.3 秒，比平常的停留多一倍以上。"},"how":{"code_animation":"同一個場景做三層容器，各自是同一內容的不同放大倍率（1.0、1.6、2.8，放大中心對準下一層主體），用 autoAlpha 在切點瞬間切換（時間點不要放在 0 秒）。每個切點：白色滿版層 fromTo opacity 0.95→0、0.13 秒；新一層 fromTo scale 1.03→1、y -16→0、0.2 秒。切點前 0.27 秒可加一個對焦框從 1.3 倍收到下一個裁切範圍。最後一層只留 1→1.015 的極慢推近。前 1 秒要有緩推或小動靜，否則看不出後面是定格。","live_footage":"同一段素材用 crop 加 scale 做出三個裁切（中心一致、倍率遞增），三段各 0.6 到 0.75 秒後用 concat 硬接（不用 xfade）；每段開頭加 fade=t=in:st=0:d=0.13:color=white 當白閃。最後一段接長停留。 crop 與 scale 之後每段加 setsar=1，否則 concat 會因為各段像素比例不同而失敗。","slides_web":null},"pairs_with":["pr-full-frame-impact-budget","pr-hold-after-landing"],"pairs_hint":["快門音效"],"pitfalls":["切點多加兩格交叉淡化就不是硬切，拍子感馬上糊掉","裁切順序要一路逼近，遠近亂跳像剪錯","裁切邊緣不要切到半行字","白閃屬於整個畫面的衝擊，要算進全片三處的額度（整組三閃算一次）","全片只用一次；切完的停留是下限不是建議","與我們規則的取捨：我們規定多場景之間一定有轉場，這裡的硬切是同一場景內的鏡位切換，不是場景交接，可並存；場景交接仍照既有轉場規則"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/rhythm/beat-cut-moves.md；demos/rhythm/beat-cut-moves/PaparazziFlash.tsx"}],"verified":"2026-12-30","verified_how":["live_footage"],"verify_note":"第一次 concat 失敗（各段像素比例不同）；每段補 setsar=1 後通過。"},
  {"id":"sc-beat-step-list-theme-cycle","name":"清單逐拍跳行整場換色","kind":"rhythm","media":["code-animation","slides","web"],"use_when":["要表現同一個東西有好幾種風貌或好幾個選項，一拍講一個","全片需要一段密度最高、明顯跟著音樂走的段落","腳本裡本來就有一串並列的詞（三到五個）"],"avoid_when":["只想介紹一次換色或一次主題切換","沒有音樂或拍點不明顯","並列的詞少於三個，或清單底下沒有多餘的詞可以墊"],"viewer_sees":"深色畫面中央有一排詞，中間一個膠囊框住目前的詞。靜置一秒後，每 0.6 秒整排詞往上跳一行，膠囊像接住下一個詞並壓扁回彈，同一瞬間膠囊顏色和整個背景色一起換。跳完最後一個詞後停住。","timing":{"seconds":[3.5,5.5],"ease":"每拍只有前 0.2 秒在動，用很陡的緩出（接近 expo.out／power4.out），其餘 0.4 秒完全靜止；要的是跳不是滑。","beats":"一拍 0.6 秒約等於 100 BPM，拍長改成音樂的拍長；三到四拍；開拍前靜置 1 秒，最後一拍後至少停 1 秒。"},"how":{"code_animation":"膠囊固定不動，動的是清單容器：每拍一個 fromTo 把 y 往上移一行，duration 0.2、ease expo.out，位置取自集中的時間表。同一個時間點同時加三件事：背景色 backgroundColor 補間到下一組深色、膠囊色補間、膠囊 scaleY 1.14→0.96→1 與 scaleX 0.97→1.01→1（0.2 秒內）。膠囊內放一份同樣的清單並用 overflow 裁切，字色不同，詞越過膠囊邊緣才變色。非選中的詞依距離降低不透明度（相鄰 0.42，每遠一行再減 0.15）。上下羽化遮罩的顏色要跟背景色一起補間。","live_footage":null,"slides_web":"網頁或簡報可用同樣結構：清單容器的 transform 位移加背景色切換，每一步 0.2 秒、cubic-bezier(0.16,1,0.3,1)，由腳本或逐步點擊觸發；自動播放時每拍 0.6 秒。"},"pairs_with":["pr-timeline-in-beats","pr-full-frame-impact-budget"],"pairs_hint":["鼓點或節拍音效"],"pitfalls":["三件事（跳行、膠囊色、背景色）要吃同一個時間點，任何一個慢半拍就散掉","相鄰兩個背景色亮度要接近（都深），亮度跳變會像閃屏","選中的字色不要用整數拍判斷，否則詞還沒進膠囊就先變色","膠囊寬度跟著選中詞的實際字寬，換字要重量","與我們規則的取捨：來源每拍連字型一起換；我們的顏色與字型由個人風格設定決定，條目只管跳行與同拍換色的時機，色組從個人風格取","畫面上的詞只能是腳本或旁白裡有的詞"],"caution":["clip-path"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/rhythm/beat-step-list-theme-cycle.md；demos/rhythm/beat-step-list-theme-cycle/BeatStepListThemeCycle.tsx"}],"verified":false},
  {"id":"sc-panel-grid-moves","name":"漫畫斜格三刀劈出三機位","kind":"rhythm","media":["code-animation","live-footage"],"use_when":["同一個主體要同時給三個視角（全身、局部、微距）","需要一段帶漫畫感、跟著三個拍點走的段落","段落最後要落成一張海報式的定格畫面"],"avoid_when":["三格想放三個不同主題（會變成版面拼貼）","主體只有低解析度的點陣圖（放大到 2.4 倍會糊）","全片已經有另一段分格"],"viewer_sees":"先是主體的滿版側拍約 0.7 秒，接著三道斜線由上往下依序劈開畫面，每劈一刀就有一格彈出並閃一下，三格是同一主體的三種遠近。三格並列停約一秒（格內主體仍有小動作），最後一格的斜邊掃過整個畫面，變成一張滿版海報後停住。","timing":{"seconds":[4.5,5.5],"ease":"每一刀 0.1 秒畫完，格子彈入用 power2.out 0.17 秒（1.07→1）；吃屏的掃過 0.47 秒用 power2.inOut，前面先反向回拉兩格當預備。","beats":"三刀各差 0.13 秒，各配一聲；三格定格約 1 秒；海報最後一行字出現後停 1.7 秒。"},"how":{"code_animation":"三格各是一個容器，用 clip-path: polygon 切出 12 度斜邊；斜縫另用 SVG 雙線（外深內淺，總寬約 18px）蓋在交界。時間軸：每 0.13 秒一刀，斜縫用 strokeDashoffset 由上往下畫 0.1 秒，同時該格 fromTo scale 1.07→1、0.17 秒並疊一層白 0.95→0。定格期間讓格內主體自己有小動作（轉動、極慢推近）。收尾把最後一格的 clip-path 補間成滿版，0.47 秒；補間終點要和滿版海報的畫面逐像素一致。","live_footage":"同一段素材用三組 crop 做出三個遠近，疊上預先做好的斜邊遮罩圖（alphamerge 或 overlay），各自用 enable 依序出現，每格出現時加 0.13 秒白閃；吃屏那一下難以純濾鏡完成，建議先在程式動畫端輸出帶透明的斜格外框與掃過層，再用 overlay 疊到實拍上。","slides_web":null},"pairs_with":["pr-hold-after-landing","sc-quad-split-parallel-scenes"],"pairs_hint":["逐格的短促音效"],"pitfalls":["三格必須是同一主體的不同機位","三格全靜止會像截圖拼貼，定格期間格內要有小動作","直線分格會讀成分屏工具，斜邊與紙色夾心線是漫畫感的來源","格內的說明框要活在格子裡，會跟著格子被蓋掉；浮在上面會穿幫","全片最多一段","格內說明框的字只能用腳本或旁白裡的話"],"caution":["clip-path","svg-stroke"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/rhythm/panel-grid-moves.md；demos/rhythm/panel-grid-moves/ComicPanelSplit.tsx"}],"verified":false},
  {"id":"sc-quad-split-parallel-scenes","name":"四宮格同時進行錯開出手","kind":"rhythm","media":["code-animation","live-footage"],"use_when":["要傳達很多事同時在發生、功能很多","音樂副歌或全片密度最高的三秒","有四段各自完整的小片段可以並排"],"avoid_when":["需要觀眾逐一看懂每一格的細節","旁白正在講一件需要專心聽的事","只有兩三件事可放（硬湊四格）"],"viewer_sees":"畫面直接切成二乘二的四格，每格各跑一段小場景（打字、推近、大字落下、點擊流程）。每隔零點一到零點二秒就有一格出現一個明顯動作，但從來不會兩格同時出手。約兩秒後四格都停在各自的結果，合成一張完整畫面再停近一秒。","timing":{"seconds":[2.5,3.5],"ease":"各格內照各自的動作選緩動（彈入用 back.out、推近用 power2.in 緩慢加速、急推用對稱的進出）；重點不在緩動而在各格重動作的時間差。","beats":"任兩個相鄰的重動作相隔 0.1 到 0.2 秒；最重的一下（某格急推）壓在音樂重音；2.07 秒後全部停住，停 0.93 秒。"},"how":{"code_animation":"四個格子用 CSS grid，格間 8px、圓角 20px，相鄰格亮度交錯。先在集中的時間表列出四格每個重動作的秒數，檢查任兩個相差不小於 0.1 秒、不大於 0.27 秒，再照表把各格的 fromTo 加到同一條時間軸。其中一格全程給 1→1.1 的緩慢推近當底噪；最重的一格在約 1.23 到 1.57 秒做 scale 1→1.85。兩個閃爍游標的週期錯開（0.53 秒與 0.47 秒）。2.07 秒後不再有任何補間。","live_footage":"四段素材各自 scale 到半幅後用 xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0 併成四格，用 tpad 或 setpts 的起點偏移讓各段的重點動作彼此錯開 0.1 到 0.2 秒；結尾用 tpad=stop_mode=clone 讓四格一起定格約 1 秒。格線用 pad 或 drawbox 補。","slides_web":null},"pairs_with":["pr-full-frame-impact-budget","pr-mobile-legibility"],"pairs_hint":["節奏重音音效"],"pitfalls":["四格同時打字、同時彈入是最常見的退化；逐格檢查任何一格畫面都不該有兩格同時出重動作","換內容後時間差表要重排，不能沿用舊表","轟炸段兩秒左右是上限，再長後半段會沒東西動","格內字照半幅後的實際大小檢查可讀性","相鄰格亮度差至少一成五，否則格線感消失","與我們規則的取捨：來源整段沒有進出轉場、直接硬切進四格；在我們的多場景片裡，四宮格前後仍要有場景轉場，四格內部才照這個做法","各格出現的字都要來自腳本或旁白"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/rhythm/quad-split-parallel-scenes.md；demos/rhythm/quad-split-parallel-scenes/QuadSplitParallelScenes.tsx"}],"verified":"2026-12-30","verified_how":["live_footage"]},
  {"id":"sc-rhythm-interrupt-moves","name":"同一構圖三段跳切放大","kind":"rhythm","media":["code-animation","live-footage","slides"],"use_when":["要強迫觀眾盯住畫面裡某一個數字或某一小塊","連續推近太平順、想要「看這裡、再近一點、就是它」的頓挫","解說時逐步縮小範圍指到重點"],"avoid_when":["同一個鏡頭已經有定格或變速（一個鏡頭只能有一種時間手法）","目標不在三級放大都保得住的位置","沒有任何提示音"],"viewer_sees":"畫面停在全景一秒多，突然毫無過渡地跳成放大 1.6 倍，再停一秒多又跳成 2.6 倍，每次跳的那一瞬間畫面微微暗一下。三次的放大中心都是同一個目標，最後停在最近的一級。","timing":{"seconds":[3.5,5.0],"ease":"完全不補間（放大倍率用瞬間切換），頓挫本身就是效果；只有跳的那一瞬有 0.07 秒的亮度下壓。","beats":"每一級至少停 1.17 秒，最後一級至少 1.5 秒完全靜止；每跳配一聲短促的點擊聲，可落在旁白的重音字上。"},"how":{"code_animation":"把整個場景包一層容器，transformOrigin 設在目標中心。在兩個切點（例如 1.17 秒與 2.33 秒）用 tl.set 把 scale 設成 1.6 與 2.6（不用補間，時間點不要放在 0 秒）。每個切點同時在滿版黑色薄層做 fromTo opacity 0.08→0、0.07 秒當作提示。三級之間的倍率差要大於 1.5 倍。","live_footage":"同一段素材用 crop 取同一個中心、三種大小，各自 scale 回原尺寸後 concat 硬接；每段開頭兩格用 eq=brightness=-0.08:enable='lt(t,0.07)' 壓暗一下。","slides_web":"簡報可以用三張同構圖的投影片（原圖、1.6 倍、2.6 倍裁切，中心相同），換頁不加任何轉場效果。"},"pairs_with":["sc-beat-cut-moves","pr-hold-after-landing"],"pairs_hint":["短促點擊聲"],"pitfalls":["倍率差小於 1.5 倍會像畫面抖了一下","三級的放大中心要完全相同，每級重新構圖就變成三個鏡頭","沒有那一下壓暗或提示音，跳切會被當成掉格","放大後的文字要夠清楚，素材解析度至少是顯示尺寸的兩倍"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/rhythm/rhythm-interrupt-moves.md；demos/rhythm/rhythm-interrupt-moves/JumpCutPunchIn.tsx"}],"verified":"2027-01-01","verified_how":["code_animation"]},
  {"id":"sc-sakuga-timing-shift","name":"先頓挫小步後一口氣衝刺","kind":"rhythm","media":["code-animation","live-footage"],"use_when":["單一元素的重要位移（卡片進場、指標衝線）要有手工感到爆發的反差","想用「動作突然變順」標出高潮的那一刻"],"avoid_when":["同一鏡頭已經有定格或變速","位移距離太短，每一步不到 30px（會像掉格）","嚴肅或資料為主的段落，需要畫面穩定"],"viewer_sees":"一張卡片像手翻書一樣每 0.1 秒才跳一步，每步換一個姿勢，一頓一頓橫越畫面。走到一半畫面閃兩格反白，接著卡片改成完全滑順地高速衝出、折回中央、略微衝過頭再彈回落定，之後停住。","timing":{"seconds":[4.0,5.0],"ease":"頓挫段用 steps(16)（每 0.1 秒一步、位置等距）；衝刺段用 power4.out 加約 40px 的過衝與 0.2 秒回彈。兩段之間不做任何過渡。","beats":"頓挫與衝刺的時間比約三比二（1.6 秒切換）；切換點配一聲打點或落在音樂重音；落定後停 2.3 秒。"},"how":{"code_animation":"頓挫段：fromTo x 由起點到約 1040px 外，duration 1.6、ease 'steps(16)'（每步約 69px）；另用同樣 steps 的補間交替 rotation 正負 5 度、scale 0.97／1.035 與一高一低的小跳。切換點：滿版反相層顯示 0.07 秒。衝刺段：to x 回到中央，duration 約 0.6、ease power4.out，接一個 0.2 秒的回彈，落地時 scaleX 0.92、scaleY 1.07 再回 1。衝刺時的拉長（scaleX 最高約 1.3）與速度線只在高速那幾格出現。畫面角落可用一個小標示在切換點換字。","live_footage":"實拍可以用降格做出頓挫：前段套 fps=10 再接 fps=30（每張畫面重複三格），後段保持原始格率並用 setpts=0.5*PTS 加速，兩段 concat 硬接；切換點加兩格 negate 當反白。","slides_web":null},"pairs_with":["pr-full-frame-impact-budget","pr-hold-after-landing"],"pairs_hint":["打點音效"],"pitfalls":["每步位移不到 30px 會被當成算圖掉格，步幅不夠就縮短時間換大步","頓挫段每一步要換姿勢，只有位移像壞掉","切換要一格完成","切換點要有可見或可聽的標記，否則觀眾只覺得變快了","反白那兩格算一次整個畫面的衝擊","落定後不能有殘留的抖動效果"],"caution":["overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/rhythm/sakuga-timing-shift.md；demos/rhythm/sakuga-timing-shift/SakugaTimingShift.tsx"}],"verified":false},
  {"id":"sc-speed-ramp-freeze","name":"流動中停格圈出重點再走","kind":"rhythm","media":["code-animation","live-footage"],"use_when":["一長排卡片或一段連續畫面裡，有一個要停下來講的重點","教學解說、評審式的講評","旁白剛好在這裡有一句說明"],"avoid_when":["三十秒內已經停格兩次","同一個鏡頭已經有跳切或變格率","要圈的對象不夠清楚或不在畫面中央附近"],"viewer_sees":"一排卡片等速往旁邊流動約 1.5 秒，忽然整個畫面白閃一下停住，四角出現取景框。停住的那張卡被稍微抬起放大，其他變暗；一支筆畫出不閉合的圈和箭頭，旁邊出現一行批註。停兩秒多之後畫面先慢後快地恢復流動，圈淡掉。","timing":{"seconds":[4.5,6.0],"ease":"停格瞬間完成、不緩入；解凍用先慢後快再收的 S 形（power2.inOut 或 smootherstep）0.73 秒，而且要比原速快，把停掉的時間補回來。","beats":"停格至少 1.5 秒（示範是 2.2 秒），停格落在旁白講到重點的那個字；圈 0.33 秒畫完、箭桿 0.2 秒、箭頭 0.1 秒。"},"how":{"code_animation":"把流動做成一個代理數值 p：0 到 1.5 秒用 ease none 等速前進；1.5 到 3.73 秒不加任何補間（真的停）；3.73 到 4.47 秒用 power2.inOut 走完比等速更長的距離。onUpdate 把 p 換成軌道的 x。停格的那一刻：白色滿版層 0.9→0、0.1 秒；目標卡 scale 到 1.03 至 1.05、其他卡 opacity 降低；SVG 圈用 strokeDashoffset 0.33 秒畫完（畫 1.08 圈、不閉合），箭頭隨後；批註文字 fromTo 進場。解凍時圈在 0.27 秒內淡出。","live_footage":"把素材切三段：前段原速；停格段取最後一格用 tpad=stop_mode=clone:stop_duration=2.2 延長（或 loop 濾鏡），停格期間 overlay 一張帶透明的圈註圖（可由程式動畫端輸出透明影片）；後段用 setpts=0.7*PTS 稍微加速補回時間。停格開頭加 0.1 秒白閃。聲音另外處理，不跟著停。","slides_web":null},"pairs_with":["sc-rhythm-interrupt-moves","pr-hold-after-landing"],"pairs_hint":["筆畫沙沙聲"],"pitfalls":["沒有白閃、取景框這類「按下暫停」的訊號，觀眾分不清是停格還是卡住","停格太短看不完批註","解凍太慢會拖，不補速度則停掉的時間像冷場","音效要對輸出後的時間，不是對原始素材的時間","批註文字只能用旁白或腳本裡的話","一個鏡頭只能有一種時間手法"],"caution":["svg-stroke"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/rhythm/speed-ramp-freeze.md；demos/rhythm/speed-ramp-freeze/FreezeAnnotateReal.tsx"}],"verified":"2026-12-30","verified_how":["live_footage"]},
  {"id":"sc-trailer-grammar-moves","name":"開場三連快切加黑場一拍","kind":"rhythm","media":["code-animation","live-footage"],"use_when":["預告片式的開場，要在第一秒先給三個最抓眼的畫面","正片標題出現前需要一個吸一口氣的空白"],"avoid_when":["教學或說明片，觀眾需要從頭看懂","手上沒有三個構圖明顯不同的畫面","開場旁白一開始就在講話（黑場那一拍必須無聲）"],"viewer_sees":"片子一開始，三個畫面各閃 0.3 秒硬切而過，每個畫面都在微微推近。接著整個畫面全黑、全靜 0.2 秒，然後標題淡入並輕輕上升，落定後停兩秒半。","timing":{"seconds":[3.5,5.0],"ease":"三個快切不補間；每個畫面內部 1→1.04 用 ease none；標題的不透明度用 power1.out、上升 44px 用 power3.out，0.53 秒。","beats":"三個畫面等長（各 0.3 秒），每切一聲打點；黑場 0.2 秒完全無聲；標題落定後停 2.5 秒左右。"},"how":{"code_animation":"三個畫面各是一個 clip，data-start 為 0、0.3、0.6，各 0.3 秒；每個 clip 內的容器 fromTo scale 1→1.04、ease none。0.9 到 1.1 秒只留純黑背景，不放任何元素。1.1 秒起標題 fromTo opacity 0→1、y 44→0、0.53 秒。之後不再有任何補間。","live_footage":"三段素材各 trim 成 0.3 秒並加 zoompan 或 scale 表達式做 1→1.04 的微推，concat 硬接；接一段 color=black:d=0.2；再接標題段（標題卡 fade in 0.53 秒）。聲音軌在黑場那 0.2 秒靜音。","slides_web":null},"pairs_with":["pr-hold-after-landing","sc-promo-energy-arc"],"pairs_hint":["打點音效"],"pitfalls":["三個畫面如果是靜止圖會像幻燈片，每個都要有微推","黑場裡放任何東西都會毀掉那一拍","三個畫面構圖要明顯不同、長度要一樣","與我們規則的取捨：我們規定多場景之間一定有轉場；這個開場的三連硬切與黑場是刻意例外，只限片頭這一次，並要在設計說明裡寫明理由，其餘場景交接照舊","三連切整組算一次整個畫面的衝擊"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/rhythm/trailer-grammar-moves.md；demos/rhythm/trailer-grammar-moves/TrailerBumper.tsx"}],"verified":false},
  {"id":"sc-promo-energy-arc","name":"整支片的能量高低編排","kind":"rhythm","media":["code-animation","live-footage","slides","web"],"use_when":["三十到六十秒、要介紹好幾個功能或重點的宣傳片或介紹片","分鏡階段還沒決定每一段放多長、哪裡該安靜","片子看起來每段都一樣用力"],"avoid_when":["十五秒以內或只講一件事的短片（段落要合併，但開頭的停留與結尾的高點仍保留）","逐句跟旁白走的教學片（時間由旁白決定）"],"viewer_sees":"片子從安靜的品牌或標題開始並停住一秒；接著只看一個主角慢慢做完一個完整動作；中段每個鏡頭講一個重點，熱鬧的鏡頭和平穩的鏡頭交替，中間穿插幾張只有一句話的字卡讓人喘口氣；最後所有出現過的元素聚在一起，推到全片最熱鬧的一刻後停住。","timing":{"seconds":[30.0,60.0],"ease":"開場與立主角段用慢而穩的緩出；中段依鏡頭而定；收尾可以用最大的幅度。整體是低、中、高低交替、最高四段。","beats":"時間占比：開場 8 到 12%、單一主角 12 到 15%、中段 55 到 65%、收尾 13 到 16%。字卡每張約 1.8 秒，全片二到四張，每一到兩個重點鏡頭後插一張。有音樂時把安靜段對到音樂的低谷。"},"how":{"code_animation":"排時間表時先扣掉開場、主角段、收尾與字卡的秒數，剩下的平均分給中段各鏡頭；每個鏡頭先留停留時間（重要資訊落定後至少 1 秒、成批進場收尾至少 0.5 秒），再排動畫。中段把熱鬧與平穩的鏡頭交錯排，資訊最密的鏡頭（文件、報告類）放在收尾前的倒數第二或第三個。全部排定後再逐個交接處選轉場，轉場的時間從相鄰鏡頭的預算扣。","live_footage":"實拍剪輯同樣先定四段的秒數占比，再選素材；安靜段用較長的鏡頭與較少的疊加，收尾段用最密的剪接。","slides_web":"簡報可對應成：封面停留、一頁只講一個主角、內容頁熱鬧與平穩交替並穿插一句話的過場頁、最後一頁總覽。"},"pairs_with":["pr-hold-after-landing","pr-one-technique-one-lead","pr-finale-peak-group-shot","pr-single-hero-opening"],"pitfalls":["占比來自單一支片的經驗，是預設值不是規定；偏離時在設計說明寫明原因","中段連續都是熱鬧鏡頭會變吵，交替與字卡本身就是節奏","字卡的句子不要和片尾的句子重複","與我們規則的取捨：字卡上的字必須是腳本或旁白裡本來就有的話，不為了喘息另外編句子；沒有合適的句子就改用一個安靜的畫面當喘息"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/sequences/promo-energy-arc.md"}],"verified":false},
  {"id":"sc-impact-feedback","name":"砸到位那一瞬的命中感","kind":"rhythm","media":["code-animation","live-footage"],"use_when":["三個功能點要連續打出來，一下比一下重（B 式連擊）","全片唯一的高潮，要最重的一拳（C 式打擊格）","元素落位了但沒有「砸到」的感覺"],"avoid_when":["產品或課程調性嚴肅（B 式的連擊數字是明顯的遊戲語彙）","同一個鏡頭已經有變速或定格（兩套時間重排會打架）","紙墨風格的片子用 C 式（改用套印錯位那一條）","沒有音效可以同一格落下（無聲的負片格像畫面壞掉）"],"viewer_sees":"B 式：三張卡接連從上方砸下來，每砸一張全畫面（含背景）凍住兩格，卡面跳出一個往上飄的大數字，角落的連擊計數每次跳得更大更歪，三格熱度條逐格亮起。C 式：畫面先微微後拉，接著猛推到主角卡佔滿畫面並撞停，撞停的三格整個畫面變成黑白負片、中心炸出放射線、邊緣有紅青錯位，第四格全部撤掉，接一小段快速收掉的震動。","timing":{"seconds":[0.3,5.9],"ease":"砸落用加速（power2.in，0.33 秒），落地才有砸的感覺；C 式急推用 power3.in 0.2 秒；計數回落與震動用指數衰減。","beats":"B 式：三擊間隔 0.93 秒，每擊凍結 0.07 秒；數字 0.13 秒後開始 0.4 秒淡出。C 式：預備後拉 0.2 秒、急推 0.2 秒、負片 0.1 秒（三格，第四格起就穿幫）、震動約 0.4 秒收完。每一擊對音樂重拍或旁白的重音字，音效同一格。"},"how":{"code_animation":"B 式：凍結不用時間重排，改成在時間軸上每一擊後插入 0.07 秒空檔，所有層（含背景捲動）都在這段沒有 tween；卡 fromTo y 由畫面外到 0，power2.in；數字 scale 1.45→1、y 0→−150、延後淡出；計數器 scale 峰值 1.3／1.45／1.6、rotation −2／−4／−6 度再回落。C 式：舞台 scale 1→0.985→2.25，transformOrigin 設在主角卡中心；負片用一張預先反相去色的畫面副本，在撞停點 opacity 切 1 維持 0.1 秒再切 0；放射線三張不同圖每格換一張；之後舞台 x／y 抖動 6px 遞減到 0。","live_footage":"C 式可做在實拍的重點格：ffmpeg 用 negate 加 hue=s=0 加 eq=contrast=1.45 配 enable='between(t,起,起+0.1)' 做三格負片，放射線用透明圖 overlay；B 式不適合實拍。","slides_web":null},"pairs_with":[],"pairs_hint":["crash-zoom-punch（C 式的急推照那一條）","slam-entrance-moves（分工：那一條管入場，這一條管落位後的反饋）","impact 類音效"],"pitfalls":["B 式凍結只凍主角卡、背景還在動，會像那張卡掉格","三次計數一樣大，讀不出越打越重","數字淡出超過 0.53 秒會擋到下一擊","C 式負片超過三格觀眾就看清楚了","震動幅度太小等於沒有；同一個鏡頭只能有一個震動來源","飄出來的數字必須是腳本裡真的有的數字（例如省下的時間），不能為了效果編數字","快速明暗反相對光敏感觀眾有風險，全片最多一次"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"impact-feedback（references/shots/effects/impact-feedback.md；demos/effects/impact-feedback/，兩式：HitCounter／AnimeImpact）"}],"aliases":["impact-feedback"],"verified":false},
  {"id":"sc-slam-entrance-moves","name":"重拳砸進畫面的入場","kind":"rhythm","media":["code-animation","slides"],"use_when":["主角卡要帥氣地甩進來亮相（A 式）","一個關鍵數字或比分要有重量地登場（B 式）","頁面上已經有其他卡，要讓觀眾看到這一下連旁邊都震到（C 式）"],"avoid_when":["全片已經砸了兩次","同一個鏡頭已經有別的震動來源","沒有音效可以同一格落下（B、C 式無聲時像畫面抽搐）","C 式的鄰卡自己還在進場"],"viewer_sees":"A 式：卡片帶著很誇張的透視變形貼著鏡頭從側邊甩進來，最後幾格才拍平，過頭一點彈回，周圍放射線一閃即散。B 式：卡先大而模糊地懸在鏡頭前，接著加速砸下去，落地同一格擴出一圈環、濺出碎片、畫面上下一震、白閃一下，卡上的數字再晚一點落定。C 式：主角卡懸在空位上方蓄力後砸進去，衝擊環擴到左右鄰卡時，鄰卡被往外推開並歪一下再彈回。","timing":{"seconds":[4.0,4.7],"ease":"A 式位移用急停緩出，姿態（透視、旋轉、縮放）用較晚收的曲線，兩者不同步；B、C 式砸落用加速（power2.in／power3.in），緩出會變成輕輕放下；落地回彈用彈簧感。擴散用 power3.out、消散用線性，兩者分開。","beats":"A 式：甩入 0.6 秒、過衝回彈約 0.17 秒起、放射線 0.3 秒內散掉。B 式：懸停 0.3 秒、砸落 0.2 秒、環 0.53 秒、震動 0.17 秒、數字晚 0.1 與 0.2 秒。C 式：蓄力 0.53 秒、砸落 0.2 秒、鄰卡晚 0.1 秒被推。全部餘波結束後靜止至少 1.5 秒。落地那一格對音樂重拍，音效同格。"},"how":{"code_animation":"A 式：容器 perspective 由近到遠不能補間，改成固定 perspective 並補間卡的 rotationY 62→0（過衝到 −6 再回）、scale 1.8→1、x −1350→0；x 用 0.6 秒 expo.out，旋轉與縮放用 0.53 秒較晚收的自訂曲線。B 式：卡 fromTo scale 2.6→0.965（power2.in 0.2 秒）再彈回 1；落地點同一位置起四件事：環 scale 由小到大（直徑 120→1500px）、碎片 14 片各飛 280–580px、舞台 y 抖 18px 遞減、白層 opacity 兩格。C 式：鄰卡被推的時間＝落地時間＋距離÷環的擴散速度（約晚 0.1 秒），x 外推 34px、rotation ±3.5 度，阻尼彈回，1.3 秒內歸零。","live_footage":null,"slides_web":"簡報：B 式可用「縮小進入」（由大到小）加一個擴散圓環圖形與短震動的替代；A、C 式做不出來，不建議。"},"pairs_with":[],"pairs_hint":["impact-feedback（落位後的反饋；同鏡頭震動來源只留一個）","impact 或音爆類音效（B、C 式）","拍擊類短音效（A 式）","deck-deal-flyin（力度較輕的入場）"],"pitfalls":["A 式姿態和位移一起收，到位前就已經平了，誇張透視只剩第一格","B 式的環、碎片、震動幅度要大到看得見（環擴到 1500px、震 18px），小了全都沒感覺","擴散和消散用同一條緩出，會剛擴開就淡掉","C 式鄰卡和主角卡同一格動，會像整版在抖","淺底上環要用飽和色並墊一層白；深底用白芯加色光","懸在鏡頭前的模糊用預先模糊副本交叉，不補間 filter","卡上的數字必須是腳本裡的真實數字"],"caution":["3d","overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"slam-entrance-moves（references/shots/effects/slam-entrance-moves.md；demos/effects/slam-entrance-moves/，三式：KanadaPerspectiveSnap／ScoreSlam／ImpactBurstKit）"}],"aliases":["slam-entrance-moves"],"verified":"2027-01-01","verified_how":["code_animation"],"verify_note":"2027-01-01 實跑的是 B 式。"},
  {"id":"papercut-stop-motion-boil","name":"物件每秒抖五下的定格感","kind":"rhythm","media":["code-animation"],"use_when":["手作、剪紙、黏土風格的畫面想要「真的是一格格拍的」感覺","靜止的插圖太死板"],"avoid_when":["乾淨的介面或資料畫面","很大的形狀（例如滿版的太陽或地面），抖起來會暈"],"viewer_sees":"畫面上每個小物件都在很輕微地抖：每 0.2 秒換一個隨機的微小角度（半度左右），各抖各的，像逐格拍攝時手沒放準。大形狀不抖。","timing":{"seconds":[0.2,0.2],"ease":"沒有緩動：每 0.2 秒直接跳到新角度（每秒 5 次）","beats":"不對旁白；全片持續"},"how":{"code_animation":"每個物件的角度是「物件名稱＋floor(時間×5)」的雜湊值換算成 ±0.55 度，寫成時間→角度的純函式，掛在全片長的 ease none 代理 tween 的 onUpdate 上，建構時先呼叫一次。大形狀標記為不抖。雜湊用帶種子的函式（例如 starter 的 mulberry32），不用 Math.random()。","live_footage":null,"slides_web":null},"pairs_with":["papercut-prop-entrances"],"pitfalls":["幅度不超過 ±0.6 度、頻率不超過每秒 5–6 次","文字不抖","和我們「每隔兩格換一次顆粒種子」的質感規則是同一類手法，兩者擇一即可"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-paper-cutout-story-video（meta.boil、references/engine/papercut.js）"}],"verified":false},
  {"id":"beat-grid-fixed-choreography","name":"先定拍子表再填內容","kind":"rhythm","media":["code-animation","live-footage"],"use_when":["有配樂的短片，想讓每個換段和重點都落在拍上","同一種片型要重複做很多支"],"avoid_when":["旁白主導、沒有配樂或配樂沒有穩定節拍的片","內容長度不固定、不能硬塞進固定段落"],"viewer_sees":"整支片的段落長度用拍數寫定（例如 120 BPM 下每段 8 或 12 拍），每個換段、每個物件落下、最後的定格都剛好在拍點上；片尾在最後一個重拍上所有元素一起到位，音樂收掉時畫面停住。","timing":{"seconds":[20,45],"ease":"各動作照自己的曲線；重點是起點對拍，落定的動作讓「到位」那一格對拍","beats":"配樂要 100–140 BPM、節奏穩定、沒有慢的前奏或中段停頓；段落對小節線，強調對重拍，小動作對半拍"},"how":{"code_animation":"時間表不寫秒，寫拍：const beat=n=>T0+n*60/BPM，所有 tween 的位置用 beat(拍數) 算；要「到位對拍」的動作把位置寫成 beat(n)-時長。換配樂只改 BPM 與 T0。拍點時間先量好寫進時間表；沒有量測工具時用音樂軟體讀 BPM 與第一拍位置。","live_footage":"剪輯時把切點對齊量到的拍點時間；ffmpeg 的 xfade 濾鏡的轉場中點對在拍上。配樂先從自己的素材庫挑。","slides_web":null},"pairs_with":["lm-moodboards-hardcut-snap","lm-question-over-montage-counter"],"pitfalls":["旁白為主的片不要硬對拍，旁白時間優先","來源用付費服務產生配樂；我們只用既有的配樂來源與素材庫"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-plush-crew-launch-video（references/story-mapping.md 的拍數表、scripts/beats.mjs、references/music.md）"}],"verified":false},
  {"id":"deck-narrated-auto-advance","name":"簡報自己一頁頁唸下去","kind":"rhythm","media":["slides","web"],"use_when":["簡報要交給別人自己看，沒有人在場講","每頁有對應的旁白音檔"],"avoid_when":["現場演講用的簡報","頁面內容需要觀眾自己控制節奏細讀"],"viewer_sees":"每一頁有自己的旁白。按播放後這一頁的旁白唸完就自動翻到下一頁接著唸；沒有旁白的頁停兩秒半就往下。可以調 0.75 到 2 倍速、可以關掉自動翻頁、可以展開看這一頁的講稿，空白鍵是播放與暫停。","timing":{"seconds":[2.5,2.5],"ease":"翻頁本身不加花樣；控制列淡入淡出 0.25 秒","beats":"翻頁時機＝該頁音檔的 ended 事件；無聲頁固定停 2.5 秒"},"how":{"code_animation":null,"live_footage":null,"slides_web":"每頁一個音檔與一段講稿，寫在一個資料區塊裡用頁面 id 對應。audio 的 ended 事件觸發下一頁；無聲頁用 2500 ms 計時（翻頁前確認還在同一頁、還在播放狀態）。playbackRate 提供 0.75／1／1.25／1.5／2。空白鍵在簡報框架收到之前先攔下來當播放鍵。講稿文字改過就把該頁標成需要重新配音（用文字雜湊比對）。"},"pairs_with":["web-auto-tabs-progress-fill"],"pitfalls":["旁白音檔一律用既有的 voice-reply 流程產生，先確認男聲或女聲；不用來源預設的付費配音服務","自動播放要使用者按一下才開始（瀏覽器不允許自動出聲）"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-audio-report-deck（scripts/narration-player.js）"}],"verified":false},
  {"id":"ambient-breathing-pulse","name":"很輕的呼吸脈動","kind":"rhythm","media":["code-animation","slides","web"],"use_when":["等待中的指示、需要一點注意的行動按鈕、作用中的標記"],"avoid_when":["標題與一般介面：不用呼吸代替真正的動作（既有規則）","要讓人讀字的時候"],"viewer_sees":"一個元素極輕微地放大縮小或明暗起伏，像在呼吸。","timing":{"seconds":[2.0,4.0],"ease":"sine.inOut","beats":"無"},"how":{"code_animation":"tl.to(el,{duration:1.5,ease:'sine.inOut',repeat:n,yoyo:true,scale:1.02},t)，n 由這一格長度算出（不可無限）。範圍：背景 0.99–1.01／4 秒一輪、等待 0.98–1.02／3 秒、行動按鈕 0.97–1.03／2.5 秒、作用中指示 0.95–1.05／2 秒；透明度版 0.7–1.0。","live_footage":null,"slides_web":"CSS：@keyframes 加 ease-in-out infinite alternate。"},"pairs_with":["pr-three-motion-layers"],"pitfalls":["幅度超過正負 5% 就變成在搶注意","每個場景都有呼吸","文字跟著慢漂、呼吸或慢推時，算出來的片會一格一格跳或邊緣微閃（字只畫在整數像素上）：給那個元素加 will-change: transform，或改成短進場後完全靜止；見 code-animation-video 的 references/pitfalls.md〈文字與字型〉「文字進場之後還在一格一格跳」"],"caution":["loop"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"our_rule":"hyperframes/references/motion-principles.md:60-68（要掛在時間軸上）；與 hyperframes/references/motion.md:32 有取捨","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/ambient-continuous.md〈Breathing / Pulse〉"}],"verified":false},
  {"id":"ambient-floating","name":"慢慢上下漂浮","kind":"rhythm","media":["code-animation","slides","web"],"use_when":["插畫元素、裝飾物、懸浮的產品圖","活潑調性的首屏，周圍有幾個裝飾物件","想讓靜態插圖有一點生氣"],"avoid_when":["文字、介面元件","解說圖表","資訊密度高的頁面","專業、冷靜調性的內容"],"viewer_sees":"幾個元素各自很慢地上下漂，速度略有不同，不會同步。","timing":{"seconds":[3.0,5.5],"ease":"sine.inOut","beats":"無"},"how":{"code_animation":"每個元素一條 yoyo 補間：上下 5–15 px、一輪 3–5 秒，可加正負 2–3 度旋轉（相位錯開三成）。多個元素用不同週期避免同步，例如 4 秒／正負 10、5.5 秒／正負 8、3.5 秒／正負 12，起始相位分別 0、30%、60%。","live_footage":null,"slides_web":"CSS：各自的 @keyframes 與不同的 animation-duration／delay。"},"pairs_with":["ambient-breathing-pulse","pr-depth-by-speed","pr-reduced-motion-fallback"],"pitfalls":["全部同週期，像一塊板子在晃","貼紙用自己畫的 SVG 圖形或文字章，不用 emoji","浮動幅度不超過 10 px，數量不超過五六個","文字跟著慢漂、呼吸或慢推時，算出來的片會一格一格跳或邊緣微閃（字只畫在整數像素上）：給那個元素加 will-change: transform，或改成短進場後完全靜止；見 code-animation-video 的 references/pitfalls.md〈文字與字型〉「文字進場之後還在一格一格跳」"],"caution":["loop"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。","併入「裝飾貼紙各自緩緩上下浮」（skillry）：該來源的數值是 6–7 秒、ease-in-out；週期 6 與 7 秒交錯，加上各自的 delay"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/ambient-continuous.md〈Floating / Hovering〉"},{"key":"skillry","license":"MIT","ref":"skills/bs-sticker-gifting-app-landing"}],"aliases":["web-floating-stickers"],"verified":false},
  {"id":"pattern-list-stagger","name":"清單一項一項滑上來","kind":"rhythm","media":["code-animation","slides","web"],"use_when":["條列、步驟、功能清單一起出現（不是逐項講解時）"],"avoid_when":["每一項要等旁白唸到：改成照旁白時間逐項出現"],"viewer_sees":"清單項目由上往下很快地依序滑上來淡入，像一道波。","timing":{"seconds":[0.3,0.6],"ease":"減速；依性格見做法","beats":"整串在一個子句內到位"},"how":{"code_animation":"tl.fromTo(items,{opacity:0,y:20},{y:0,opacity:1,duration:0.5,ease:'power3.out',stagger:{amount:0.4}},t)。每項位移 20 px；8 項的總長控制在 0.4 秒內。性格（每項秒數／間隔）：專業 0.2／0.05、俏皮 0.25／0.06（back.out）、高級 0.35／0.08、衝勁 0.15／0.03（expo.out）。","live_footage":null,"slides_web":"CSS：每項 transition-delay 遞增 50ms；簡報用「依段落」進場但把延遲設短。"},"pairs_with":["pr-stagger-budget","pr-stagger-direction"],"pitfalls":["項目多還用固定間隔，總長超過半秒"],"caution":["overshoot"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"our_rule":"hyperframes/references/gsap-easing-and-stagger.md:150-176；code-animation-video/references/motion-design.md:54","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/multi-element.md〈List Items〉"}],"verified":"2026-12-30","verified_how":["code_animation"]},
  {"id":"pattern-grid-cards-stagger","name":"格狀卡片依序浮現","kind":"rhythm","media":["code-animation","slides","web"],"use_when":["作品集、功能卡、圖庫一次出現","作品、功能、圖庫一次呈現"],"avoid_when":["每張卡要等旁白講到才出現"],"viewer_sees":"卡片照閱讀順序一張張由略小放大淡入，換行時稍微多停一點，影子晚一拍。","timing":{"seconds":[0.4,0.8],"ease":"減速","beats":"無"},"how":{"code_animation":"tl.fromTo(cards,{opacity:0,scale:0.95},{scale:1,opacity:1,duration:0.4,stagger:{each:0.06,from:'start',grid:'auto'}},t)；每換一行多加 0.02 秒；影子層晚 0.05 秒。也可以改成由中心往外（from:'center'）、先欄後列、或隨機。","live_footage":null,"slides_web":"CSS：用 --i 自訂屬性算 transition-delay。"},"pairs_with":["pattern-list-stagger","pr-follow-through-overlap","web-card-hover-lift","web-scroll-reveal"],"pitfalls":["十幾張卡拖超過一秒","張數多卻用固定間隔，總長超過半秒"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。","併入「一格格卡片依序出現」（web-taxonomy）：該來源的數值是 0.5–0.9 秒、power3.out"],"element":"卡片與群組","trigger":"進場","our_rule":"hyperframes/references/gsap-easing-and-stagger.md:165-171","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/multi-element.md〈Grid Cards〉"},{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["grid-stagger-in"],"verified":false}
 ]
}
AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_RHYTHM_JSON_034D5C29A5

# motion-craft/assets/catalog/title-card.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/title-card.json")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/title-card.json" <<'AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_TITLE_CARD_JSON_9F29E42F5B'
{
 "kind": "title-card",
 "count": 27,
 "entries": [
  {"id":"sc-blur-slide","name":"逐詞從失焦浮上來","kind":"title-card","media":["code-animation","live-footage","slides","web"],"use_when":["標題和副標成對出現，需要一個不搶戲的預設進場","同一支片已經有別的重手法，其他標題要退到背景","章節小標、網頁首屏文案","安靜、有質感的標題或引言","任何一行要被讀的標題或標語進場"],"avoid_when":["這一句就是全片的重點、需要重擊感","句子超過八個詞又不能縮短詞間間隔","小字（模糊後看不出差別）","需要強烈節奏的段落","一行超過十二個中文字（改逐詞組或整行）"],"viewer_sees":"標題的詞一個接一個從下方一點點、帶著模糊浮到定位並變清楚。主標還沒收完，副標就用更小的幅度、更密的間隔跟上，整體讀起來像一句話一口氣講完，之後畫面幾乎靜止讓人讀。","timing":{"seconds":[2.5,4.0],"ease":"強減速（quint.out／expo.out 一類）：一開始就到位大半，尾巴很長，讀起來是「浮出來」不是「滑進來」","beats":"第一個詞對在旁白講到這句的起點；主標每詞進場約 0.73 秒、詞間隔約 0.13 秒，重點詞留到最後並給約 1 秒；副標在主標開始後約 0.8 秒起、詞間隔約 0.08 秒，和主標重疊約 0.85 秒；全部收完後至少再停 1.3 秒"},"how":{"code_animation":"每個詞包成一個 inline-block 的 span，詞距用 flex 的 gap（約 0.32em）不靠空白字元；中文要自己依語意切成 3 到 5 段，不要逐字。主標：tl.fromTo(詞, {filter:'blur(18px)', opacity:0, y:'0.38em'}, {duration:0.73, ease:'expo.out', stagger:0.13, filter:'blur(0px)', opacity:1, y:0}, 起點)。副標另一個 fromTo：y 約 26px、模糊 9px、duration 0.67、stagger 0.08，起點比主標晚 0.8 秒。位移、模糊、透明度一定寫在同一個 tween 裡，不拆成三條。可在外層加整段 1 到 1.03 的極慢放大（ease 用 sine.inOut）。","live_footage":"先把字卡做成透明底影片（HyperFrames 算圖帶 alpha），再用 ffmpeg overlay 疊在實拍上；drawtext 做不到逐詞同步模糊，只能退成整行 fade 加 y 位移（fade=in 加 y 用 t 的算式上移約 40px、0.6 秒）。","slides_web":"每個詞一個 span，用 Web Animations 或簡報的逐段動畫：translateY(0.38em)、opacity 0、filter blur(18px) 到歸零，700 毫秒、cubic-bezier(0.16,1,0.3,1)，每詞 animation-delay 遞增 130 毫秒；尊重 prefers-reduced-motion 時只留淡入。"},"pairs_with":["sc-marker-underline-title","sc-paper-title-card","web-text-chars-rise","lm-slow-push-hold"],"pairs_hint":["輕的 whoosh 或不配音"],"pitfalls":["位移到了但字還糊著：三個屬性沒共用同一條補間","副標等主標收完才開始，會讀成兩拍；要重疊","詞數加倍時最後一個詞會擠到收尾停留，詞多就把間隔壓到 0.07 到 0.08 秒","模糊量超過字級約 12% 時中間格會糊成色塊","主副標的層級靠位移與模糊的幅度差，不是靠拉長時間；兩者字級至少差兩倍","HyperFrames 裡 filter 補間比 transform 吃效能，詞數多時先看算圖出來的格子","同時模糊很多大字會拖慢算圖與網頁","模糊太重像沒對焦","文字跟著慢漂、呼吸或慢推時，算出來的片會一格一格跳或邊緣微閃（字只畫在整數像素上）：給那個元素加 will-change: transform，或改成短進場後完全靜止；見 code-animation-video 的 references/pitfalls.md〈文字與字型〉「文字進場之後還在一格一格跳」"],"caution":["blur"],"notes":["併入「字詞由模糊變清楚」（web-taxonomy）：該來源的數值是 0.4–0.8 秒、power2.out","併入「標題逐詞從模糊中升起」（skillry）","範本來源的數值：每詞 0.7–0.8 秒、間隔 0.07–0.09 秒、位移 26–34 px（1920 寬）。長片或逐格講解片改成只用位移加透明度，不做模糊。"],"element":"文字","trigger":"進場","sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"blur-slide｜references/shots/typography/blur-slide.md；demos/typography/blur-slide/"},{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"},{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-*（30 個範本裡多數標題用同一套：位移＋模糊、expo.out、間隔 0.07–0.09 秒）"}],"aliases":["text-words-blur-in","lm-kit-words-rise-in"],"verified":"2026-12-30","verified_how":["code_animation"]},
  {"id":"sc-brace-expand","name":"括號彈開拉出標題","kind":"title-card","media":["code-animation","slides","web"],"use_when":["技術、開發者主題的章節開場字卡","想用一個符號、一個動作就把標題揭開","標題是置中的單行短句"],"avoid_when":["標題很長或左右不對稱（字會從中間往外露，看起來彆扭）","內容和程式無關，括號沒有語意","同一段已經有別的回彈動作"],"viewer_sees":"畫面正中先有一個閃爍的游標，接著硬切成一對緊貼的小括號並停一下。括號帶一次回彈往左右彈開並放大，中間的標題像拉開布幕一樣從中央露出來。落定後字距微微鬆開，眉題和副標再跟上。","timing":{"seconds":[3.0,4.0],"ease":"彈開用帶一次約 9% 過衝的回彈（back.out(1.7) 左右；原作是阻尼 14、剛性 130 的彈簧，約 0.27 秒到位、0.8 秒收斂），這是整段唯一的過衝；其餘用平滑減速","beats":"0 到 0.2 秒游標；0.2 秒括號硬切出現，停約 0.27 秒；0.47 秒彈開，對在旁白講出標題的那一下；1.3 到 2.1 秒字距鬆開；1.5 秒起眉題、1.8 秒起副標；之後停留"},"how":{"code_animation":"全部絕對定位、以畫面中線為基準，不用 flex（寬度一直在變）。用一個代理物件 {ex:0} 做 tl.to(proxy, {duration:0.8, ease:'back.out(1.7)', ex:1, onUpdate})，在 onUpdate 裡同時算：sc = 0.4 + 0.6*ex；半寬 x = (HALF − INNER) * ex * sc；左右括號位移 ±(x + INNER*sc) 並 scale(sc)；文字容器 clip-path: inset(0 calc(50% − x px)) 且 scale(sc)。括號、文字、裁切共用同一個 ex，不分開寫。括號出現用時間軸上 0.2 秒的零長度 set（不淡入）。落定後另一條 tween 把字距從 −0.05em 鬆到 −0.03em，0.8 秒 sine.inOut。HALF 要依標題實際寬度設（原作內腔約 1224px 裝 1130px 的字）。","live_footage":null,"slides_web":"CSS：文字外層用 clip-path inset 從中央展開，括號用 transform translateX 加 scale，三者由同一個 CSS 變數（--ex）驅動，用 @property 註冊後以 cubic-bezier(0.34,1.56,0.64,1) 補間 0.8 秒；簡報裡可退成「括號左右移開＋文字由中央擦出」兩個同時觸發的動畫。"},"pairs_with":["sc-blur-slide"],"pairs_hint":["短促的機械或木質開合音（只配彈開那一下）"],"pitfalls":["文字自己淡入或自己擦入，括號就變裝飾；揭示寬度一定要綁括號內緣","裁切只裁不縮：換長標題會被切掉兩頭，要同步加大半寬或縮字；中文字寬約英文兩倍，六個字左右就接近上限","回彈彈兩次會像果凍，沒回彈又像滑開","字距鬆開後字會變寬，要留在括號內","裁切框高度隨字級調，不然上下被切","運動模糊太重時括號會糊到認不出來"],"caution":["layout-size","clip-path","overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"brace-expand｜references/shots/typography/brace-expand.md；demos/typography/brace-expand/"}],"verified":false},
  {"id":"sc-countdown-arc-scatter","name":"錶盤掃停數字變標題","kind":"title-card","media":["code-animation"],"use_when":["旁白講到一個「很少」或「很快」的數字承諾（例如只要五分鐘）","數字需要放在一個由多到少的範圍裡才有說服力","淺色底的短鏡頭，要一個儀表的語彙"],"avoid_when":["腳本裡沒有這個數字，或沿途的陪襯數字會被誤認為真實數據","深色底（散開用的模糊會發灰，要整套重配）","標題不是以該數字開頭"],"viewer_sees":"一排大小相同的數字沿著大圓弧排開，整盤先往反方向蓄一點力，再快速掃過去、帶一次很小的回彈急停，主角數字剛好停在弧頂。主角數字隨即平移並放大，落進標題的第一個字的位置；其他數字原地失焦散掉，標題其餘的詞逐一浮現，最後一個詞變成強調色。","timing":{"seconds":[1.1,3.3],"ease":"掃動用帶約 2° 過衝的回彈（原作彈簧阻尼 12、剛性 60，約 0.8 秒衝過、1.1 秒落定）；主角數字落位用不對稱的 inOut（約 0.67 秒）；標題詞用減速曲線","beats":"0 到 0.17 秒反向蓄力約 3°；之後掃過約 99°；約 0.93 到 1.47 秒其他數字失焦淡出（比主角起飛早 0.13 秒讓路）；1.07 到 1.73 秒主角數字落位，中間不留靜止；1.4 到 2.2 秒標題三個詞依序進場且互相重疊；2.13 到 2.53 秒末詞變色；最後停約 0.7 秒。要改長度時所有時間窗等比例縮放"},"how":{"code_animation":"數字位置寫成「旋轉角 → 畫面」的純函式：位置角 = (i − 主角序號) × 24° + rot，x = cx + sin(角)×R、y = cy − cos(角)×R，自己再轉同樣角度（切線排列）；透明度 = clamp((70 − |位置角|)/22)，不用遮罩。圓心放在畫面下方、R 約 700px，讓可見的弧橫跨畫面六到七成。tl.to(proxy, {duration:0.17, rot:3}) 接 tl.to(proxy, {duration:1.1, ease:'back.out(1.2)', rot:0（起點 99）})，onUpdate 重畫，建構時先呼叫一次。主角數字用固定寬 0.6em 的盒子，標題第一格也留同寬空位，再用 fromTo 把 x、y、scale（112px 到 150px 的比例）和 rotation 一起補到空位。其他數字只做 opacity 與 blur（6px），不位移。指針用 rot × 0.35 的差速。","live_footage":null,"slides_web":null},"pairs_with":["sc-blur-slide"],"pairs_hint":["掃停一聲機械止停音＋落位一聲輕的落定音（兩個不同音色）"],"pitfalls":["畫面上的字只能來自腳本：主角數字必須是講者真的講的數字；沿途的陪襯數字是裝飾量程，不能讓人以為是實測數據，內容嚴謹的片子不要用這張","主角數字的角度必須算出來剛好是 0，改數列長度或換主角都要重算","陪襯數字要遞減但不等距才像量程；全部等大同字重，不然像資料圖表","掃停和落位之間留了靜止就斷成兩個動作","其他數字散開時若有位移，會和主角的平移搶戲","原始版本只有 1.1 秒，資訊量超過可讀上限；預設用 3 秒左右","換文案要重估標題整行寬度，置中才不會跑掉"],"caution":["blur","clip-path","overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"countdown-arc-scatter｜references/shots/typography/countdown-arc-scatter.md；demos/typography/countdown-arc-scatter/"}],"verified":false},
  {"id":"sc-glitch-cycle","name":"同一行亂碼輪播狀態","kind":"title-card","media":["code-animation"],"use_when":["要表現系統一步一步推進的過程（載入、建置、部署的幾個階段）","技術主題片頭的「機器自述」","腳本裡有三到四個階段名稱要依序帶過"],"avoid_when":["淺色底（色彩分離幾乎看不到）","階段超過五個，或各階段字數差很多","內容和機器、系統無關，故障感沒有理由"],"viewer_sees":"同一行位置上，一句狀態短語先是整行亂碼並左右抖動、紅藍錯位，很快凝固成清楚的字，中途偶爾有一兩個字抽動一下，結尾又熔成亂碼換成下一句。下方一條進度條穩定往前走。最後一句不再熔掉，乾淨停住並亮一下。","timing":{"seconds":[4.0,5.6],"ease":"亂碼濃度用折線：開頭 1、很快降到 0、中點回到 0.1、結尾回到 1；最後一句結尾收到 0。進度條等速","beats":"每句約 1.27 秒（低於約 1.1 秒讀不完）；亂碼每 2 格重擲一次；四個切換點各對一個音效點，或對在旁白換階段的地方；末句之後留約 0.9 秒乾淨停留"},"how":{"code_animation":"依最長那句先建好固定數量的等寬 span（每格 min-width 約 0.66em），短句左右補空白置中，之後只換文字內容、不增刪節點。寫純函式 render(t)：算出第幾句與句內進度 p，把 p 對到濃度折線得到 g；每個字用帶種子的雜湊（字序、每 2 格一個的桶號、句號）小於 g 就換成字池裡的符號。整行位移 x = ±g×36px、y = ±g×10px（1920 寬），紅藍 text-shadow 各偏 g×10px，g 小於 0.04 時關掉。濃度、位移、色偏都乘同一個 g。由 tl.to(proxy, {ease:'none', onUpdate, t:總長}) 驅動，建構時先呼叫一次。","live_footage":"算成透明底影片後 overlay 疊在實拍的下方三分之一；直接用 ffmpeg 做不到逐字亂碼。","slides_web":null},"pairs_with":["sc-blur-slide"],"pairs_hint":["電子故障或開關類短音（同類同音，連發時兩個樣本交替）"],"pitfalls":["畫面上的字只能來自腳本：每句狀態短語都要是講者講過或腳本有的階段名，不能自編系統訊息；亂碼符號是質感不算文字，但不要用會被讀成真詞的字池","最後一句若用一般折線會停在滿亂碼，像沒算完","各句字數要接近，不然短句在長槽裡看起來漂移","每格都重擲會糊成灰帶；四格以上才換又看得出是別的詞","水平抖動要大於垂直，不然像地震；超過約兩個字寬就跳出槽位","中段濃度不是 0 會整段都像故障","故障效果在我們的片子要說得出理由（機器在處理），不要當裝飾"],"caution":["layout-size"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"glitch-cycle｜references/shots/typography/glitch-cycle.md；demos/typography/glitch-cycle/"}],"verified":false},
  {"id":"sc-gradient-word-sweep","name":"關鍵詞被彩光掃過充能","kind":"title-card","media":["code-animation","slides","web"],"use_when":["一句標語裡只有一個賣點詞要被點亮","全片能量最高的段落、深色底的口號畫面","旁白重音剛好落在那個詞上"],"avoid_when":["一句裡想強調兩個以上的詞","淺色底或整體調性偏安靜","前後鏡頭也是高能量，沒有東西可以讓位"],"viewer_sees":"整句白字先安靜進場。其中一個詞被一道漸層彩光從左到右很快掃過，剛被掃到的地方最亮、後面逐漸降到穩定亮度。填滿後字和字之間零星跳出幾道很細的小閃電，那個詞維持微微發光，其他字完全不動。","timing":{"seconds":[2.5,3.5],"ease":"掃過用接近等速或很輕的減速，重點是快；前緣增亮在填滿後約 0.33 秒內淡到穩定值","beats":"整句約 0.4 秒內進場；0.4 到 1.0 秒掃過（0.5 到 0.67 秒，超過約 0.9 秒像進度條），起點對在旁白講到該詞；1.1 秒起排約七次閃電，同時最多一到兩道、彼此間隔至少 0.27 秒；結尾前熄掉"},"how":{"code_animation":"關鍵詞疊兩層同位置的字：底層白、上層用 background-clip:text 的漸層。上層用 mask-image 的水平線性漸層當揭示窗，前緣柔邊約詞寬 8%，以 CSS 變數 --p 控制位置；tl.fromTo(詞, {'--p':0}, {duration:0.6, ease:'power1.out', '--p':1}, 0.4)。另疊一層只在前緣後方約詞寬 34% 內的增亮帶（同一個 --p 推算），填滿後 0.33 秒淡出。發光用三到四層模糊的複本，不透明度壓在 0.55 到 0.72。發光層不能直接用文字盒裁切，要放進四周各外擴約 90px 的容器再換算遮罩位置。閃電用 SVG 折線、帶種子的隨機位置，在時間軸上排好零長度的顯示與隱藏。","live_footage":"算成透明底影片後疊在壓暗的畫面上；ffmpeg 本身做不到前緣增亮。","slides_web":"CSS：文字用 background-clip:text 的漸層，background-size 200% 搭配 background-position 補間，或用 @property 註冊的 --p 推 mask；0.6 秒、ease-out。簡報裡退成「該詞顏色由左向右擦入」即可，不加閃電。"},"pairs_with":["sc-blur-slide"],"pairs_hint":["短促上升的電流或充能音，落在掃過那一下"],"pitfalls":["掃得慢就變進度條","沒有「前緣最亮、往後變暗」的梯度，就只是靜態漸層被裁切","發光寧可弱：不透明度 0.75 以上就糊成一團","閃電要細、要稀疏，粗或頻繁會像電弧故障","不要加跟著前緣跑的光點或星光，看起來廉價","發光層被文字盒切成方框光","顏色照個人風格設定，不照來源的紫紅；條目只管怎麼掃"],"caution":["blur","clip-path"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"gradient-word-sweep｜references/shots/typography/gradient-word-sweep.md；demos/typography/gradient-word-sweep/"}],"verified":false},
  {"id":"sc-lead-word-zoom-assemble","name":"大字先來整句再補齊","kind":"title-card","media":["code-animation","slides","web"],"use_when":["介紹產品名、品牌名或一句主張，希望觀眾先記住其中一個詞","開場第二個鏡頭的發表式字卡","旁白先講出那個詞、再講完整句"],"avoid_when":["領頭的詞很長（放大後超出畫面兩側）","要當片尾收束（結尾的衝近是交棒動作，不是收尾）","整句每個詞一樣重要"],"viewer_sees":"一個詞以兩倍多的大小佔住畫面正中，還在慢慢朝觀眾靠近。接著它縮回正常大小並往左滑到自己在句子裡的位置，後面的詞一個個從右邊被推進來補成整句。整行往上讓位、副標同時浮出，停一拍後整個畫面衝近變糊，交給下一鏡。","timing":{"seconds":[2.2,2.8],"ease":"縮回和左滑共用同一條很重的 inOut（約 0.5,0,0.05,1，沒有回彈），讀起來是一次動作；獨佔時的靠近用減速後掛住的曲線（0.25,1,0.5,1）；後面的詞用起步快、落地長的減速（0.22,0.8,0.36,1）；結尾衝近用加速","beats":"0 到 0.4 秒大字獨佔並再放大 6%（對在旁白講出這個詞）；0.4 到 0.8 秒縮回、0.4 到 1.2 秒左滑；0.6 秒起後面的詞每 0.13 秒一個、各 0.4 秒推進 0.5em、淡入只花 0.07 秒；約 1.1 到 1.5 秒整行上移 56px 同時副標浮出；靜止約 0.85 秒；最後 0.4 秒放大到 1.2 倍加模糊"},"how":{"code_animation":"整行一個容器，每個詞是 inline-block，詞間空白放在 span 外面。等字型載入後量三個值：整行寬、領頭詞中心佔整行的比例 r、基線位置（放一個零尺寸的 inline-block 讀 offsetTop），把容器 transformOrigin 設成「r×100% 與基線 px」，並算出起始位移 = 整行寬 ×(0.5 − r)。先註冊 CustomEase.create('zoom','0.5,0,0.05,1')。時間軸：fromTo(容器,{scale:2.3},{duration:0.4,ease:'power3.out',scale:2.44},0)；to(容器,{duration:0.4,ease:'zoom',scale:1},0.4)；fromTo(容器,{x:起始位移},{duration:0.8,ease:'zoom',immediateRender:false,x:0},0.4)；後面的詞 fromTo x:'0.5em' 到 0、0.4 秒、stagger 0.13，透明度另用 0.07 秒。量完才把時間軸登記到 window.__timelines。","live_footage":"算成透明底影片後 overlay；實拍上直接做不到。","slides_web":"CSS：容器 transform-origin 用量到的比例與基線，scale 與 translate 用獨立屬性各自補間、同一條 cubic-bezier(0.5,0,0.05,1)；簡報可退成「大字縮小歸位＋其餘字由右推入」兩步。"},"pairs_with":["sc-blur-slide","sc-flying-words"],"pairs_hint":["低頻的 whoosh 對縮回、輕的 tick 對每個詞落位"],"pitfalls":["支點取行盒正中，縮放和左滑會互相拉扯，最後幾格基線會跳","基線用行高估算在不同字型會差幾 px，放大後很明顯，要實量","量測前整行要先隱藏，不然第一格會閃一下錯位的大字","不同機器字型回退不同，整行寬會變；在意就把量到的值寫成常數","縮回和左滑各走各的曲線會讀成兩拍","後面的詞淡入太久會變成「浮現」而不是「被推進槽位」","強調色只給一個詞；領頭詞約十個字母或四五個中文字以內","結尾的衝近要和下一鏡第一格的動機對上，單獨播會像沒結束；當片尾就改成靜止或淡出"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"lead-word-zoom-assemble｜references/shots/typography/lead-word-zoom-assemble.md；demos/typography/lead-word-zoom-assemble/"}],"verified":false},
  {"id":"sc-marker-underline-title","name":"馬克筆劃線標關鍵詞","kind":"title-card","media":["code-animation","live-footage","slides","web"],"use_when":["標題落定後，要把其中一個詞拎出來強調","想要手寫、有人味的調性","內文或簡報裡像畫重點一樣的標註"],"avoid_when":["一個畫面想劃兩個以上的詞","要描的是圖示或圖形（那是一般的線條描繪，不是這張）","整體風格很冷、很機械"],"viewer_sees":"標題先完整落定並停一下。接著關鍵詞正下方出現一筆馬克筆線，由左到右很快畫過：中段粗、頭尾細、邊緣有點毛，貼著字的底部，斜體字時線跟著微微往右上斜。之後畫面靜止。","timing":{"seconds":[1.0,2.5],"ease":"劃線用輕的減速（起筆快、收筆略緩，像手勁）；標題本身用俐落的減速","beats":"標題落定後等 0.13 到 0.27 秒才起筆；劃線 0.27 到 0.4 秒（約 0.33 秒最順，超過 0.47 秒像進度條、短於 0.2 秒看不出方向）；起筆對在旁白講到那個詞；畫完至少停 1 秒"},"how":{"code_animation":"線用 SVG 畫成一個中段寬（約 0.12em）、頭尾約六成寬的封閉形狀，放在關鍵詞下方、底部偏移約 −0.1em；斜體詞時整條左低右高微斜，正體字就水平。揭示用外層 clip-path：tl.fromTo(線, {clipPath:'inset(0 100% 0 0)'}, {duration:0.33, ease:'power2.out', clipPath:'inset(0 0% 0 0)'}, 標題落定時間 + 0.2)。毛邊用固定種子的 feTurbulence 加 feDisplacementMap（位移約 1.8px），只算一次不隨時間變。","live_footage":"把劃線做成透明底短片，或用 ffmpeg 在既有字卡上疊一張線的 PNG 並用 crop 寬度隨時間變大（或 overlay 搭配由左到右擴張的遮罩）；位置要對到燒在畫面上的字。","slides_web":"CSS：線用 SVG 或背景圖，clip-path inset 由右往左收，330 毫秒 ease-out，延遲到標題動畫結束後 200 毫秒；簡報用「擦去（自左）」動畫接在標題之後。"},"pairs_with":["sc-blur-slide","sc-paper-title-card"],"pairs_hint":["短的筆觸摩擦聲"],"pitfalls":["斜向畫反（左高右低）一眼就假，要跟字的傾斜方向","離字太遠會被讀成分隔線；碰到字母的下伸部又會亂","和標題同時動就搶戲，一定等標題停好","等寬的線像機器畫的，頭尾差太多又像書法","太毛像故障，完全平滑像 CSS 邊框","顏色照個人風格設定"],"caution":["clip-path","svg-stroke"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"marker-underline-title｜references/shots/typography/marker-underline-title.md；demos/typography/marker-underline-title/"}],"verified":false},
  {"id":"sc-outline-word-fill","name":"空心字一格內點亮","kind":"title-card","media":["code-animation","slides","web"],"use_when":["一個詞就是重點（單一利益點、口號），要打成一記重錘","音樂或旁白有明確的重音點可以對","深色底的強調畫面"],"avoid_when":["詞太長或是一整句","淺色底（空心字幾乎看不見）","同一支片已經用過三詞接力那種同類手法"],"viewer_sees":"一個巨大的空心字很快從鏡頭前縮到定位。一圈虛線圓跟著慢慢收攏到字的周圍並緩緩自轉，左右各有一條虛線從畫面邊緣伸進來，像在瞄準。字的描邊先微微變亮，然後在某一格瞬間變成實心亮字、閃一下光，圓圈同時停住；副標升起後畫面停留。","timing":{"seconds":[2.5,3.0],"ease":"字的收縮用很俐落的減速（約 0.37 秒內做完）；虛線圓用慢的減速（約 1.47 秒，是全段最慢的一條）；點亮不用緩動，直接切換","beats":"0.07 到 0.43 秒字從 3.2 倍縮到 1；0.27 到 1.73 秒圓從 2.8 倍收到 1；0.93 到 1.53 秒左右虛線伸入；1.47 到 1.77 秒描邊預熱變亮；1.8 秒那一格硬切成實心，對在重音上；閃光約 0.27 秒衰完；之後副標升起並至少停 0.7 秒（原作停 1.2 秒）"},"how":{"code_animation":"同一個詞疊兩層：空心層（文字透明加 2px 描邊，字重中等約 500）與實心層（初始透明）。tl.fromTo(兩層外框, {opacity:0, scale:3.2}, {duration:0.37, ease:'power4.out', opacity:1, scale:1}, 0.07)。虛線圓是 SVG circle（stroke-dasharray 約 22 18），fromTo scale 2.8 到 1、1.47 秒、power2.out，另一條 ease none 的 rotation 做自轉，在點亮時間點停止。左右虛線用 scaleX 從邊緣伸入，終點停在圓外約 28px。點亮：在 1.8 秒放零長度的 tl.set 把實心層 opacity 設 1、空心層設 0（用絕對秒數，不用佔比）。閃光是一層模糊複本，從 1 到 0 花 0.27 秒；可加一個外擴約 160px、0.47 秒消失的圓環，只做一次。","live_footage":"算成透明底影片後 overlay 在壓暗的實拍上；純 ffmpeg 做不到描邊轉實心。","slides_web":"CSS：-webkit-text-stroke 的空心字加一層實心字，縮放用 cubic-bezier(0.16,1,0.3,1) 370 毫秒；點亮用 steps(1) 或直接切 class，不用漸變。簡報裡用兩張連續投影片硬切也可以。"},"pairs_with":["sc-blur-slide"],"pairs_hint":["一記短促的重音（金屬、開關或低頻撞擊），落在點亮那一格"],"pitfalls":["點亮只要變成超過約 3 格的漸變，就從重錘降級成美化動畫","點亮時間用佔比寫，片長一拉就變成看得見的漸變；要寫死秒數","空心字用粗字重會像氣球字","字和圓的尺寸是一組：換成兩個詞或四個中文字，要同步調字級、圓半徑與虛線終點","虛線伸進圓內會變十字準星，過頭了","閃光留著不退會像發光字型，質感變廉價","描邊屬性帶瀏覽器前綴，Firefox 預覽看不到空心層；以算圖結果為準","虛線旁的小讀數也是畫面上的字，只能放腳本裡真的有的數字或詞，沒有就不放"],"caution":["blur","layout-size","svg-stroke"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"outline-word-fill｜references/shots/typography/outline-word-fill.md；demos/typography/outline-word-fill/"}],"verified":false},
  {"id":"sc-paper-title-card","name":"一句話壓印的過場字卡","kind":"title-card","media":["code-animation","live-footage","slides","web"],"use_when":["兩段內容之間要給觀眾喘一口氣，並預告接下來看什麼","重要功能或段落出場前的引導","全片需要固定樣式的章節路標"],"avoid_when":["這句話講不出具體的功能或好處，只是抽象口號","前後已經是安靜的段落，不需要再降能量","一句裡想標兩個重點詞"],"viewer_sees":"乾淨的紙色畫面上，一句話的詞一個個從略大、略糊的狀態壓到定位，像印上去一樣。其中一個詞是斜體加強調色。一條短短的強調色底線由左往右長出來作收束，接著整張字卡淡出交給下一段。","timing":{"seconds":[1.7,1.8],"ease":"每個詞用快起步、柔收尾的減速（約 0.2,0.75,0.3,1）；底線用平滑的 inOut","beats":"第 i 個詞在 0.13 + i×0.13 秒進場、各 0.3 秒；底線約 0.53 到 1.13 秒長出；最後約 0.27 秒整卡淡出；全片每張字卡長度固定在 1.7 到 1.8 秒，句子長到讀不完就縮句子，不拉長字卡；對在旁白講這句的時間，或放在兩段旁白之間的空檔"},"how":{"code_animation":"每個詞一個 inline-block span，兩行長度接近、不留孤詞。tl.fromTo(詞, {filter:'blur(7px)', opacity:0, scale:1.28}, {duration:0.3, ease:'power3.out', stagger:0.13, filter:'blur(0px)', opacity:1, scale:1}, 0.13)。重點詞加斜體與強調色（顏色取個人風格設定）。底線是一個約 220×6px 的色塊，transformOrigin 左側，fromTo scaleX 0 到 1、0.6 秒、power2.inOut，起點 0.53 秒。若這張不是最後一景，退場交給場景轉場，不自己淡出；clip 的 data-duration 要包含到轉場結束。","live_footage":"用既有的字卡流程產生一段 1.8 秒的字卡片段，和前後片段用 ffmpeg xfade=fade（約 0.27 秒）相接；要逐詞壓印就先用 HyperFrames 算好字卡再接。","slides_web":"CSS：每個詞 scale(1.28)、blur(7px)、opacity 0 到歸位，300 毫秒、cubic-bezier(0.2,0.75,0.3,1)，逐詞延遲 130 毫秒；底線 transform-origin left 的 scaleX。簡報可當章節過場頁，逐詞改成整行一次進場也可以。"},"pairs_with":["sc-marker-underline-title","sc-blur-slide"],"pairs_hint":["每張字卡用同一個短 swoosh，字卡本身不配重音"],"pitfalls":["畫面上的字只能來自腳本：這句話要用腳本裡真的有的句子或旁白原話，不另外寫標語","兩個重點詞等於沒有重點詞","副行若有滾動數字，要在字卡淡出前滾完；數字必須是腳本裡的真數字","起始放大量約 1.28 才有壓印感，太大變成砸下來","字卡底色要和前後畫面同色系，不然像插播廣告","我們的多場景規則是退場交給轉場，只有最後一景可以自己淡出，和來源每張都自己淡出不同"],"caution":["blur"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"paper-title-card｜references/shots/typography/paper-title-card.md；demos/typography/paper-title-card/"}],"verified":false},
  {"id":"sc-pill-chip-slot-cycle-handled","name":"句中膠囊換詞兩側被推開","kind":"title-card","media":["code-animation","slides","web"],"use_when":["腳本裡有一句「我們幫你處理 A、B、C」這種同一句型、只換中間名詞的話","要用一句話收掉一串功能，不想列成條列","淺色底、畫面只留一句話的主視覺"],"avoid_when":["輪換的詞不是腳本或旁白裡真的出現過的詞","詞的長度差超過兩倍（句子會左右甩）","同一支片已經用了另一種句尾換詞的做法"],"viewer_sees":"一句話置中，中間有一顆深色膠囊，膠囊裡的詞往上捲一格換成下一個。膠囊跟著新詞變寬或變窄，左右兩邊的字被順勢推開或收回。膠囊上下各露出一行很淡的前後詞，讓人知道後面還有。","timing":{"seconds":[4.5,5.5],"ease":"每次換詞 0.6 秒、兩頭都慢的 power3.inOut，像滾輪起步和停穩；只有後段慢會像被甩上來，寬度也會跟著突變","beats":"先靜置約 1.2 秒讓人認出句型，之後每 1.1 秒換一次（0.6 秒動、0.5 秒停著給人讀）；有旁白時每次停穩對到旁白唸出該詞的時間"},"how":{"code_animation":"1. 等 document.fonts.ready 後量每個詞的實際寬度，各加左右內距存成陣列。2. 膠囊 overflow:hidden、高度等於一行；裡面是直排的詞列。3. 用一個代理物件 pos 從 0 走到 N-1，每段 0.6 秒 power3.inOut，段與段不重疊；onUpdate 裡把詞列設成 y = -pos×行高，膠囊寬度在相鄰兩詞寬度之間線性內插（用 scaleX 會壓扁字，這裡改設 CSS 變數 --w 給寬度，兩側文字用 flex:none 自然被推）。4. 上下淡詞放在膠囊外，不透明度約 0.13，位移只走膠囊內的一半速度；滾到一半時再淡一點、停穩時最清楚。5. 膠囊內字級比句子小一級。","live_footage":null,"slides_web":"網頁可用同樣結構：外層 inline-flex，膠囊寬度用 JS 量好後設 CSS 變數並以 0.6 秒 cubic-bezier(0.65,0,0.35,1) 過渡，詞列 translateY 同步；簡報軟體做不出寬度連動，改用固定寬度版（見 sc-vertical-word-roll-blur-cycle）。"},"pairs_with":["sc-pill-slot-cycle","sc-vertical-word-roll-blur-cycle"],"pairs_hint":["輕的開關或卡扣音（每次停穩一聲，連發時換兩種樣本）"],"pitfalls":["字型還沒載完就量寬度，膠囊會偏窄或偏寬","兩側文字沒設 flex:none 會被壓扁而不是被推開","上下淡詞不透明度超過 0.25 會變成三行並列的字，換詞中途的跳字也會露出來","來源示範在膠囊裡放 emoji；我們不用 emoji 當圖示，要圖示就用專案自己的單色圖示，或只放字","膠囊內字級不可大於或等於句子，否則像兩個標題在搶"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/typography/pill-chip-slot-cycle-handled.md；demos/typography/pill-chip-slot-cycle-handled/"}],"verified":false},
  {"id":"sc-pill-slot-cycle","name":"句幹不動句尾標籤輪換","kind":"title-card","media":["code-animation","slides","web"],"use_when":["腳本有一句固定開頭、後面接五到七個動詞短語的功能列舉","想比條列快、又要每一項都讀得到","列舉完要用一句完整的話收尾"],"avoid_when":["輪換的短語不是腳本或旁白原文","內容是純數字或單一標題詞","短語長度差超過兩倍","同一句文案已經用了打字機效果"],"viewer_sees":"句子前半段釘在左邊不動，句尾一顆標籤每 0.7 秒換一次：舊的加速往上飛走並變糊，新的從下方帶著模糊滑上來停住。輪完之後最後一顆飛走，結尾短語從下方帶一點彈跳落定，整行再慢慢移到畫面中央。","timing":{"seconds":[5.5,7.5],"ease":"新標籤進來用 expo.out 類的快進慢停，舊標籤離開用 power3.in 加速逃走，方向感是往上翻頁；只有結尾短語用 back.out(1.4)，全段唯一一次彈跳留給結論","beats":"句幹進場 0.4 秒；每拍 0.7 秒，前 0.27 秒換位、後 0.43 秒靜止給人讀；收尾 0.47 秒落定後完整句至少停 1.5 秒。有音樂時每拍換位對鼓點，有旁白時對該短語的起音"},"how":{"code_animation":"1. 句幹用絕對定位把左緣釘死，不要用 flex 置中（標籤寬度一變整句會重排）。2. 槽位裡放一顆看不見的佔位標籤撐寬度，新舊兩顆絕對定位疊在上面。3. 每拍：新標籤 fromTo y:120→0、opacity 0→1，0.27 秒；舊標籤 to y:-130、opacity 0，0.23 秒 power3.in。要翻頁感可加 rotationX 約 -38°→0（進）與 0→34°（出）。4. 模糊用 filter 會掉效能，改成疊一層縱向拉長的半透明副本或直接省略。5. 收尾：最後一顆 0.23 秒飛走，結尾短語 fromTo y:90→0，0.47 秒 back.out(1.4)；之後整行 x 位移 0.87 秒 power2.inOut 移到置中。","live_footage":"做成透明背景的字卡影片後用 ffmpeg overlay 疊在實拍上；直接用 drawtext 做不出逐顆換位。","slides_web":"網頁：同結構，以 class 切換配合 0.27 秒 transform/opacity 過渡。簡報：每個短語一頁，句幹位置完全相同，換頁用「推入（由下往上）」0.3 秒，只對標籤物件套用。"},"pairs_with":["sc-pill-chip-slot-cycle-handled","sc-typewriter-moves"],"pairs_hint":["鼓點或輕的翻頁音"],"pitfalls":["每拍短於 0.53 秒讀不完，長於 0.93 秒節拍感散掉；八項以上觀眾開始數數","換位時間拉到 0.4 秒以上，新舊兩顆同時在畫面太久會打架","結尾短語的字級字重要和句幹完全一樣，不然會被讀成新標題","列舉期間句幹一動，視線就離開槽位","已經對拍換詞就不要再疊字重脈動","文字跟著慢漂、呼吸或慢推時，算出來的片會一格一格跳或邊緣微閃（字只畫在整數像素上）：給那個元素加 will-change: transform，或改成短進場後完全靜止；見 code-animation-video 的 references/pitfalls.md〈文字與字型〉「文字進場之後還在一格一格跳」"],"caution":["blur","3d","overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/typography/pill-slot-cycle.md；demos/typography/pill-slot-cycle/"}],"verified":"2027-01-01","verified_how":["code_animation"]},
  {"id":"sc-text-column-converge","name":"左右兩詞對峙最後合攏","kind":"title-card","media":["code-animation","slides","web"],"use_when":["結尾要把一串特性收束成產品名或口號（左邊固定一個詞，右邊輪過一串特性，最後停在名字）","發表會式的重點回顧、版本名揭曉","想要安靜、規格表氣質的收尾"],"avoid_when":["段落沒有「最後合成一句」的揭曉點","右側輪換的詞不在腳本裡","想要重擊感的大字（這招是小字）"],"viewer_sees":"左右兩個詞各自貼著等距的邊界站著，右邊的詞硬切輪換，兩邊位置完全不動。換到最後一個詞停一下之後，兩個詞才第一次、也是唯一一次慢慢滑向中央，剛好隔一個空格接成一句。停住後下方一行小字幾乎直接出現。","timing":{"seconds":[5,6],"ease":"輪換是硬切沒有緩動；合攏用 1.2 秒 power3.inOut 連續滑動，短於 0.8 秒像彈回原位、長於 1.7 秒會拖","beats":"每個詞停 0.23 到 0.53 秒且不要等長（先慢、中間快、最後又慢）；最後一詞停穩約 0.33 秒才開始合攏；合攏後 0.6 秒小字用 0.13 秒淡入、不位移"},"how":{"code_animation":"1. 用等寬字型，左詞左緣、右詞右緣各釘在離畫面邊緣相同距離的位置（右詞一律靠右對齊）。2. 輪換：在時間軸上依序用位置參數切換各詞的 autoAlpha（0↔1，duration 0.001，起點放在 0.05 秒之後）；切換那一格可把亮度提高一格。3. 合攏終點用字寬算：兩詞總寬加一個空格後置中，算出左右各要移動的 x。4. tl.to(左詞,{duration:1.2,ease:'power3.inOut',x:dxL},t) 與右詞同時；左詞顏色可在滑動中由次要色提亮到主色。5. 小字 fromTo opacity 0→1，0.13 秒，位置與整行左緣對齊。","live_footage":"先算好時間做成透明字卡影片再 overlay；或用 ffmpeg drawtext 搭配 enable='between(t,a,b)' 逐詞硬切，合攏段用 x 的時間運算式內插（等寬字才算得準）。","slides_web":"簡報：每個詞一頁、無轉場；最後一頁用 Keynote 神奇移動或 PowerPoint 轉化（Morph）1.2 秒把兩詞移到置中。網頁：CSS transform 1.2 秒 cubic-bezier(0.65,0,0.35,1)。"},"pairs_with":["sc-word-relay-filmstrip","sc-type-rhythm-sync"],"pairs_hint":["換詞時很輕的打字機換行音"],"pitfalls":["輪換期間任何一點點往內收都會提前洩漏結局；合攏只能一次","左右邊距差超過 2 像素就看得出沒對齊","非等寬字型算不準接合點，會重疊或漏縫","字級放太大就變成砸字，失去清單氣質","小字若用滑入或長淡入會搶走合攏的戲","換詞的提亮超過一格會像故障"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/typography/text-column-converge.md；demos/typography/text-column-converge/"}],"verified":false},
  {"id":"sc-title-demote-to-label","name":"大標題縮到角落變節標籤","kind":"title-card","media":["code-animation","live-footage","slides","web"],"use_when":["每一段開頭要先宣告主題、再進內容","教學或功能示範片的小節交接，想讓觀眾一直知道現在在講哪一節","講文字、編輯類主題時可用選取反白的變體"],"avoid_when":["標題超過三個詞（縮小後讀不到）","標題飛行路徑上同時有別的東西要進場","反白變體用在和文字編輯無關的主題"],"viewer_sees":"大標題在畫面中央逐字升起並停一拍，接著一口氣縮小並移到左上角，變成這一節的小標籤。標題還在飛的時候，下方的內容就一塊一塊由密到疏長出來。變體：標題出現時先被一塊選取色由左掃過、再由左讓開，然後才縮到角落。","timing":{"seconds":[3.5,4.5],"ease":"縮小與移動共用一條起步果斷、落點很軟的曲線 cubic-bezier(0.6,0,0.18,1)，0.87 秒一次做完；拆成先縮後移會被看成兩個動作","beats":"標題出現後至少停 0.6 秒才縮；縮小開始後 0.4 秒內容就開始長；有旁白時，標題停留對到講者唸出節名，內容每一塊對到對應那句話"},"how":{"code_animation":"1. 標題 transformOrigin 設左中，初始用 xPercent:-50 置中。2. 逐字進場：每字包在 overflow:hidden 的盒裡 fromTo yPercent:110→0，0.53 秒，stagger 0.05。3. 停 0.6 秒以上。4. 一個 tween 同時做 scale:1→0.22、x/y 移到左上角落點、xPercent:-50→0，duration 0.87，ease 用 CustomEase 的 0.6,0,0.18,1。5. 內容區在縮小開始後 0.4 秒起逐塊進場：clip-path inset 由右邊收 70% 展開到 0 加 y:30→0、opacity 0→1，每塊 0.6 到 0.73 秒，stagger 由小到大。6. 多節連用：新標籤落定前，舊標籤上移一行、縮到 0.7 並變灰。反白變體：色塊 scaleX 0→1（origin 左，0.33 秒）停 0.33 秒，再把 origin 換到右、scaleX 1→0（0.27 秒），收乾淨才開始縮。","live_footage":"標題做成透明字卡影片後 overlay 在實拍上；縮到角落後當作整段常駐的角標，位置要避開安全區邊緣與字幕區。","slides_web":"簡報：兩頁同一個標題物件，第一頁置中大字、第二頁左上小字，用神奇移動或轉化約 0.9 秒；內容用依序出現。網頁：捲動進入章節時對標題做同一組 transform 過渡。"},"pairs_with":["sc-type-assembly-moves"],"pairs_hint":["段落轉場","章節角標"],"pitfalls":["沒停夠就縮，觀眾還沒讀完標題","縮到的字太小（1080p 下低於約 40 像素）就讀不到；縮放終點大於 0.45 又會壓到內容","置中用的 xPercent 沒同步歸零，落點會偏半個字寬","內容等標題完全落定才長，中間會冷場","舊標籤不讓位，左上角會疊成一堆","反白色塊沒收乾淨就縮，色塊會跟著飛"],"caution":["clip-path"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/typography/title-demote-to-label.md；demos/typography/title-demote-to-label/"}],"verified":false},
  {"id":"sc-type-assembly-moves","name":"標題從別處聚攏成形三式","kind":"title-card","media":["code-animation","slides","web"],"use_when":["大標題或標語進場，想讓字的來路本身有戲","一般情況用逐字升起；主題名稱第一次亮相用四散聚攏；畫面有成長線或流程線時讓字沿線走進來"],"avoid_when":["同一支片已經有兩種標題進場方式","字在飛的同時鏡頭也在推拉","沿線式用在超過約 80 像素的大字或彎度很大的線上"],"viewer_sees":"逐字升起：每個字從看不見的線下方滑上來，略微衝過頭再落回，底線同時長出。四散聚攏：字從四周帶著模糊、旋轉和放大飄進來，一個個鎖定時顏色加深一下，全部到位後整個詞輕輕呼吸一次。沿線流入：整串字沿一條上升曲線前進，線跟著字頭一起畫出來，到頂後停一下，字再逐個抬升到標題位置擺正。","timing":{"seconds":[4,5.5],"ease":"逐字升起：0.47 秒 power3.out 衝過 10% 再 0.2 秒回落。四散聚攏：每字 1.5 秒 power3.out，位移、旋轉、縮放、透明度共用同一條進度。沿線：行進用緩起長收尾的 cubic-bezier(0.42,0,0.12,1)，抬升 0.6 秒帶約 4% 過衝","beats":"逐字間隔 0.067 秒；聚攏每字錯開 0.1 秒；沿線到頂後停 0.27 秒再逐字抬升（間隔約 0.037 秒）。全部落定後真的靜止至少 1 秒。旁白唸到標題那句時，最後一個字剛好落定"},"how":{"code_animation":"共同：先把標題拆成逐字 span。逐字升起：每字包 overflow:hidden，tl.fromTo(字,{yPercent:115},{duration:0.47,ease:'power3.out',stagger:0.067,yPercent:-10}) 接 to yPercent:0，0.2 秒 power2.out；底線 scaleX 0→1，1 秒。四散聚攏：用帶種子的亂數給每字方向（距離 260 到 360 像素）、旋轉 ±24°，fromTo 到原位，scale 1.22→1、opacity 0.35→1，duration 1.5，stagger 0.1；每字到位時用 0.27 秒把顏色加深再回來；最後整詞 scale 1→1.04→1。沿線流入：SVG path 加 MotionPathPlugin，把整串字當一列車，依實際字寬換算成弧長位移，同一個進度值推全部的字（autoRotate），線用 stroke-dashoffset 跟著字頭長；到頂後逐字 to 到量好的標題座標，y 帶小過衝、旋轉晚 0.07 秒歸零。","live_footage":"做成透明字卡影片後 overlay；直接在 ffmpeg 裡做不出逐字軌跡。","slides_web":"逐字升起可用 CSS：每字 inline-block 加 animation-delay（網頁可用；HyperFrames 內不用 keyframes）。簡報軟體可用「逐字、向上浮入」近似第一式；另外兩式不適用。"},"pairs_with":["sc-type-entrance-moves","sc-title-demote-to-label"],"pairs_hint":["資料折線圖（沿線式）"],"pitfalls":["逐字升起的過衝小於約 10% 在正常速度下看不出來","聚攏式如果位移和透明度走不同曲線，字會到了還糊著；淺底上鎖定時用加深，不要用發光","沿線式不要讓每個字各自起跑，後面的字會追過前面的字，低段擠成一團","線先畫完字才走，會被看成兩段動畫","字沒擺正就一直像掛在線上，讀不成標題","收尾沒有真的靜止，標題等於沒給人讀","文字跟著慢漂、呼吸或慢推時，算出來的片會一格一格跳或邊緣微閃（字只畫在整數像素上）：給那個元素加 will-change: transform，或改成短進場後完全靜止；見 code-animation-video 的 references/pitfalls.md〈文字與字型〉「文字進場之後還在一格一格跳」"],"caution":["svg-stroke","overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/typography/type-assembly-moves.md；demos/typography/type-assembly-moves/（SplitTextStagger／LetterformDriftAssembly／TextOnPath 三個變體）"}],"verified":false},
  {"id":"sc-type-entrance-moves","name":"標題字從天上掉下來站好","kind":"title-card","media":["code-animation","web"],"use_when":["輕鬆調性的開場或章節字卡，想要一點物理趣味","標題很短（一個詞），副標在最後一拍才出現"],"avoid_when":["嚴肅或資料型內容","同一時間還有別的高能量進場","同一支片已經有兩種標題進場方式","中文長標題（字數多時掉落時間會拖太久）"],"viewer_sees":"字一個接一個從上方加速掉下來，砸到地面彈兩下（一次比一次矮），各自歪著一點角度站住，越後面的字掉得越密。全部落地後，所有字同時一拍回正並略縮回原大小，副標跟著浮出。","timing":{"seconds":[4.5,5.5],"ease":"下墜是重力（power2.in，0.8 秒），彈跳是拋物線，高度依序為落差的 30% 與 9%；集體回正 0.2 秒 expo.out，角度帶一點過衝","beats":"第一個字 0.13 秒起跳、最後一個字 1.33 秒起跳，間隔越來越短；全部落定後約 3.7 秒處集體回正；回正後靜止至少 0.67 秒。回正那一拍對旁白的重音或音樂重拍"},"how":{"code_animation":"1. 標題拆逐字 span，transformOrigin 設在字的底邊。2. 每字起跳時間 = 0.13 + 1.2×(1-(1-i/(n-1))^1.5) 秒。3. 每字一條子時間軸：fromTo y:-落差→0，0.8 秒 power2.in；接 y:-落差×0.3 再回 0（各約 0.2 秒，上去 power2.out、下來 power2.in）；再一次 9%。4. 落地瞬間 0.2 秒把 rotation 轉到帶種子亂數決定的 ±6° 並保持。5. 集體回正：全部字同一時間點 to rotation:0，0.27 秒 back.out(1.4)；外層 scale 1.06→1，0.2 秒 expo.out。6. 副標在回正後 0.13 秒 fromTo y:20→0、opacity 0→1，0.6 秒。","live_footage":"做成透明字卡影片後 overlay。","slides_web":"網頁可用同一組 GSAP 寫法在進入視窗時播放一次；簡報軟體的「彈跳」進場只能近似，做不到歪斜與集體回正，不建議。"},"pairs_with":["sc-type-assembly-moves"],"pairs_hint":["落地的重擊音（逐字對格，重量感會加倍）"],"pitfalls":["彈三次以上像果凍","全部筆直落地就只是普通位移，歪角是物理感的一半","回正如果錯開，立正的儀式感會散掉","英文有下伸筆畫的字母（g、j、p、q、y）會插進地面，要個別調地面高度","靜止期任何屬性都不能再動"],"caution":["overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/typography/type-entrance-moves.md；demos/typography/type-entrance-moves/"}],"verified":false},
  {"id":"sc-typewriter-moves","name":"打錯刪掉重打的改口字卡","kind":"title-card","media":["code-animation","live-footage","slides","web"],"use_when":["腳本有「不是 A，而是 B」的否定式句子","賣點或口號字卡想要一個小轉折","整支片只需要一次的戲劇性改口"],"avoid_when":["腳本沒有那個被否定的詞（不能自己編一個平庸詞來刪）","同一支片已經改口過一次","沒有鍵盤音效可配、又希望有力道"],"viewer_sees":"游標一個字一個字打出一個普通的說法，停下來閃兩下像在猶豫，接著比打字更快地一路退格刪掉，再用更快、毫不停頓的速度打出真正要說的詞。打完後游標閃兩下消失，畫面完全靜止。","timing":{"seconds":[4.5,5.5],"ease":"完全不用緩動：每個字是整格跳出來的（steps），任何平滑都會像載入動畫","beats":"第一次打字每字 0.067 秒；停頓 0.53 秒（游標閃兩下，半週期 0.13 秒）；退格每字 0.05 秒；重打每字 0.05 秒；結尾靜止至少 1.67 秒。三種速度的差要看得出來。有旁白時，重打完成對到講者說出正確詞的那一刻"},"how":{"code_animation":"1. 等寬字型，或每個字包成固定寬度的 span，左緣對齊，避免逐字重排。2. 用代理物件 {n:0}：tl.to(o,{n:第一句字數,duration:字數×0.067,ease:`steps(${字數})`,onUpdate:更新顯示前 n 個字})。3. 停 0.53 秒，游標用 autoAlpha 在 0 與 1 間硬切兩次。4. 退格：n 回到 0，duration=字數×0.05，steps。5. 換成第二句內容，同樣 steps 打出。6. 打與刪的期間游標常亮，只有停頓和完稿時閃；最後把游標 autoAlpha 設為 0，不留殘影。","live_footage":"ffmpeg drawtext 以 enable='between(t,a,b)' 逐字數切換多段文字可以做到，但指令很長；較穩的做法是做成透明字卡影片後 overlay。","slides_web":"網頁：CSS steps() 配寬度（ch 單位）動畫加游標閃爍。簡報：PowerPoint 的「逐字出現」只能做到第一次打字，刪除重打要拆三頁，不建議。"},"pairs_with":["sc-pill-slot-cycle"],"pairs_hint":["鍵盤敲擊聲（逐字對齊，退格音調較低）"],"pitfalls":["三段速度一樣會像程式出錯，不像改口","游標全程等速閃就看不出猶豫","變寬字型加整串量寬會逐格抖動","游標留一點點不透明度都會破壞結尾的靜止","被刪掉的詞也會被觀眾讀到，必須是腳本裡真的有的說法"],"caution":["layout-size"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/typography/typewriter-moves.md；demos/typography/typewriter-moves/"}],"verified":false},
  {"id":"sc-vertical-word-roll-blur-cycle","name":"句尾詞像滾輪往上換","kind":"title-card","media":["code-animation","slides","web"],"use_when":["腳本有一句固定開頭、句尾換三到四個對象或受眾的話，最後一個是結論","淺色底、乾淨的一句話賣點"],"avoid_when":["輪換的詞不是腳本或旁白原文","詞長差超過兩倍","同一支片已經用了膠囊換詞","超過五個詞"],"viewer_sees":"一句話的前半不動，句尾是一個露出三行的小視窗，裡面的詞像滾筒一樣往上轉一格。上下兩行是模糊、偏淡的灰字，轉到中間停住的那一刻才變成強調色。換三次之後停約一秒多，整句淡出。","timing":{"seconds":[4.5,5.5],"ease":"每次 0.55 秒，前快後極慢並帶一點點過衝回落（七成 power4.out 加三成 back.out 的混合）；純減速像電子螢幕滑動，少了機械卡住的那一下","beats":"先靜置 0.8 秒；每 1 秒換一次（0.55 秒動、0.45 秒停著讀）；最後一詞停約 1.3 秒後整組 0.4 秒淡出。停穩的時間對到旁白唸出該詞"},"how":{"code_animation":"1. 句幹與滾輪字級字重完全相同；視窗固定寬度（以最長詞量出）、高三行、overflow:hidden，上下用漸層遮罩淡出。2. 代理物件 p 分三段累加，段與段不可重疊；用 CustomEase 做一條接近『0.7×五次方減速＋0.3×回彈』的曲線，每段 0.55 秒。3. onUpdate：詞列 y=(1-p)×行高；每個詞依與中心的距離 d 設不透明度（d<1 時 1-0.65d，更遠最低 0.1）與顏色（只有 d<0.42 才開始往強調色混，停穩才是全色）。4. 模糊：filter 逐格更新成本高，改用上下漸層遮罩加降低不透明度代替，或只在上下兩行各放一份預先模糊好的副本。5. 結尾整組 opacity→0。","live_footage":"做成透明字卡影片後 overlay。","slides_web":"網頁：同結構，translateY 0.55 秒 cubic-bezier(0.2,1.2,0.3,1) 近似。簡報：句尾詞各一頁，只對該詞用「推入（向上）」0.5 秒；做不到相鄰行，但方向感仍在。"},"pairs_with":["sc-pill-chip-slot-cycle-handled","sc-pill-slot-cycle"],"pairs_hint":["輕的機械或開關音（停穩時，連發換兩種樣本）"],"pitfalls":["只露一行就變成淡入淡出，沒有滾筒感","換詞表後沒重量視窗寬度，長詞被裁掉或右邊空一大塊","滾動中途就上色，『這個才是答案』的感覺會散","三段時間重疊會跳格","如果把視窗改成寬度跟詞變，句幹要改成左緣絕對定位，否則會左右甩","最後一詞沒停夠就淡出，等於白列舉"],"caution":["blur","layout-size","clip-path","overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/typography/vertical-word-roll-blur-cycle.md；demos/typography/vertical-word-roll-blur-cycle/"}],"verified":"2027-01-01","verified_how":["code_animation"]},
  {"id":"sc-word-relay-filmstrip","name":"左側畫面捲一格右側換詞","kind":"title-card","media":["code-animation","live-footage","slides","web"],"use_when":["同一個主體配三到四個動詞，每個動詞都有一張畫面當證據（螢幕截圖、作品頁）","作品集或案例逐一展示","想要安靜、編排嚴謹的雜誌感"],"avoid_when":["沒有真實畫面可放（不拿假頁面湊數）","動詞不是腳本原文","需要高能量的段落"],"viewer_sees":"左半邊是一疊等高的頁面卡，中間那張清楚、上下兩張變暗變小略糊；右半邊是兩行大字，上行名詞不變、下行動詞會換。換詞時，舊動詞先變灰並往上滑出，左邊的卡同時往上捲剛好一張，新動詞再逐字從下方升起；其餘時間左邊完全不動。一條細線從中間那張卡指向大字。","timing":{"seconds":[5,8],"ease":"卡片捲動 0.6 秒、起步快收尾長的不對稱 inOut（約 power3.inOut）；舊詞離開 0.27 秒 power3.in；新詞逐字 0.53 秒 expo.out","beats":"每個詞停 1.5 到 2 秒，不必等長；順序是舊詞變灰（0.33 秒）→ 捲動開始 → 舊詞升出 → 0.23 秒後新詞逐字進（每字錯開 0.04 秒）→ 捲動結束時新詞剛好站穩。換詞點對旁白唸出該動詞"},"how":{"code_animation":"1. 左欄：等高卡片直排，深淺交錯（看得出捲了一格）；外層容器做 y 位移，每次 to y:-=(卡高+間距)，0.6 秒 power3.inOut。2. 每張卡依離焦點的距離設亮度與縮放（最遠壓暗約七成、縮到 0.94），在同一個 tween 的 onUpdate 裡算。3. 右欄：兩行各一個固定高度、overflow:hidden 的行盒，兩行的總高中心對齊焦點卡的垂直中點（像素級）。4. 換詞：舊詞 to color 灰（0.33 秒）→ to yPercent:-110（0.27 秒 power3.in）；等舊詞完全離開後，新詞逐字 fromTo yPercent:110→0，0.53 秒 expo.out，stagger 0.04。5. 引線：scaleX 1→0（0.2 秒）再 0→1（0.53 秒）。","live_footage":"左欄可改放實拍或螢幕錄影的定格畫面：先用 ffmpeg 把各段截成等高的圖，疊成長條後用 overlay 的 y 運算式分段位移；右欄大字做成透明字卡影片疊上去。","slides_web":"簡報：每個動詞一頁，左欄長條圖在各頁位置差一張卡高，用神奇移動或轉化 0.6 秒；動詞用向上推入。網頁：捲動吸附（scroll-snap）加右側 sticky 大字，依目前卡片切換動詞。"},"pairs_with":["sc-text-column-converge","sc-pill-slot-cycle"],"pairs_hint":["螢幕截圖或實拍定格"],"pitfalls":["左欄持續慢慢捲會變成背景裝飾，換詞失去『喀』一下的感覺","新舊動詞同格交叉會疊成一團亂字，一定要先出後進；但空檔超過 0.33 秒又像斷片","大字的垂直中心和卡片中點差超過約 8 像素就看得出歪","卡片不等高或顏色太接近，看不出捲了一格","鄰卡不壓暗會搶戲；糊太多又認不出是頁面","動詞要比名詞亮，因為它才是在換的那個"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/typography/word-relay-filmstrip.md；demos/typography/word-relay-filmstrip/"}],"verified":false},
  {"id":"sc-word-relay-geometry","name":"三個重點詞各配圖形接力","kind":"title-card","media":["code-animation","web"],"use_when":["腳本有三個並列的重點（同詞性、長度相近），第三個是結論","想讓三點連成一個空間，而不是三張字卡硬切","品牌價值或三大好處的中段推進"],"avoid_when":["三個詞長度差很多或句法不同","圖形和詞義對不上（每個圖形都要說得出它在替哪個詞作證）","需要安靜閱讀的段落（這招全程都在動）"],"viewer_sees":"第一個詞先出現描邊、再由左到右填實，背後一個虛線大圓長出來、多轉半圈後煞住慢轉，一道亮弧沿圓快速飛跑。第一個詞縮小淡出時第二個詞接上，三個實線圓依序畫出，然後往中間收攏扣緊，交點亮一下。第三個詞沒有圖形，改成一道亮光由左掃過字面，接著整個詞收成純白並閃一下，腳下一條光帶展開。","timing":{"seconds":[5.5,6.5],"ease":"進場 0.47 秒 expo.out（scale 1.06→1），退場 0.33 秒 power3.in（scale 1→0.86），退場比進場短才乾脆；填實 0.6 秒 power3.inOut；三圓收攏 0.47 秒；掃光 0.8 秒 power2.inOut","beats":"每個詞約 2 秒，前後重疊 0.2 秒當交棒；填實在進場後 0.33 秒開始；三圓各晚 0.2 秒起畫、各畫 0.73 秒；第三詞收白後停 0.73 秒。三次進場對旁白唸出三個詞，第三個詞的收白對最重的那一拍"},"how":{"code_animation":"1. 每個詞兩層疊放：描邊層（-webkit-text-stroke 2px、透明填色）與實心層；兩層用相同的內距，避免遮罩裁到下伸筆畫。2. 進場 fromTo scale 1.06→1、opacity 0→1；實心層 clip-path inset(0 100% 0 0)→inset(0)，0.6 秒，同時描邊層降到 0.2 留一點重影。3. 第一組圖形：SVG 虛線圓 fromTo scale 0.4→1 加 rotation 多轉 160°（0.73 秒 expo.out），之後 ease none 慢轉；亮弧是一段短 stroke，rotation 每秒約 225°，ease none。4. 第二組：三個圓設 pathLength=1，stroke-dashoffset 1→0，stagger 0.2；再把左右兩圓的 x 各往內收約 40 像素，交點小菱形 scale 0→1 用 back.out。5. 第三詞：字用 background-clip:text，背景是 300% 寬、含一條窄亮帶的漸層，tween background-position 由左到右 0.8 秒；再 0.4 秒把顏色交叉成純白，腳下光帶 scaleX 0.2→1。6. 整個畫面可加 1→1.025 的極慢推近，底部放三段進度條把三拍串起來。","live_footage":null,"slides_web":"網頁：同一組做法可在捲動到該區塊時播放。簡報：做不出連續圖形動畫，改成三頁各放一個靜態圖形，換頁用 0.3 秒淡入並保留進度條，效果會打折。"},"pairs_with":["sc-type-assembly-moves","sc-type-rhythm-sync"],"pairs_hint":["三次進場各一個節奏音、第三詞收白一記重音"],"pitfalls":["三個詞都給掃光，就沒有結論感；升級待遇只給最後一個","重疊少於 0.1 秒像硬切，多於 0.4 秒兩個詞打架","圖形比字亮會搶主角，圖形要暗一階","圖形半徑與間距是照詞長排的，換詞要一起重調，不然長詞會頂出圓外","描邊屬性是 WebKit 前綴，算圖用 Chrome 沒問題，其他瀏覽器預覽可能整個詞不見","圓的畫出若在目標瀏覽器不支援 pathLength，會一次全出現，先抽一格確認","掃光層與純白層交叉時間不足，會有一兩格字發灰","三個圓同時畫會像三個不相干的圓，要有先後","文字跟著慢漂、呼吸或慢推時，算出來的片會一格一格跳或邊緣微閃（字只畫在整數像素上）：給那個元素加 will-change: transform，或改成短進場後完全靜止；見 code-animation-video 的 references/pitfalls.md〈文字與字型〉「文字進場之後還在一格一格跳」"],"caution":["clip-path","svg-stroke","overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/typography/word-relay-geometry.md；demos/typography/word-relay-geometry/"}],"verified":false},
  {"id":"sc-light-play-moves","name":"用光掃亮標題或主角卡","kind":"title-card","media":["code-animation","slides","web"],"use_when":["深色開場，大標題要像被聚光燈找到一樣出現（A 式）","主角卡已經停在畫面上，要給它一次安靜的強調（B 式）"],"avoid_when":["底色是白或淺色（提亮看不見，直接不用）","全片已經用了兩次光效","同片已經有聚光打卡片的鏡頭（聚光語彙二選一）"],"viewer_sees":"A 式：暗場裡標題幾乎看不見，燈像鎢絲預熱閃兩下後，一圈光從最左邊像鐘擺一樣來回掃過標題，擺幅越來越小停在正中，接著光圈張開把整行照亮定住。B 式：深色主角卡微微轉向光源，同時一道斜的高光帶從卡面掃過一次，被卡的圓角裁住，掃完就沒了。","timing":{"seconds":[5.0,5.7],"ease":"A 式的擺動是正弦乘上衰減包絡，位置和速度要同時歸零；光圈張開用 power3.out。B 式掃光用先快後慢的緩出（power2.out 類），1.07 秒掃完。","beats":"A 式 5.7 秒：0.13–0.33 秒預熱、擺動週期 1.67 秒走 2.25 個週期到 4.03 秒、4.03–4.7 秒張開、靜止約 1 秒。B 式 5 秒：1.93–3 秒掃光，同時卡 rotationY 21→14 度，之後靜止約 1.8 秒。A 式光圈張開對旁白念出標題的最後一個字。"},"how":{"code_animation":"A 式：同一行字疊兩層，暗版固定 opacity 0.07，亮版放在一個帶徑向漸層遮罩的容器；遮罩容器用 x 位移跟著光走（960±600px），亮版在裡面做反向位移保持不動；最後遮罩容器 scale 由 1 放到 3（360→1080px）。擺動用代理物件的 onUpdate 算 x＝中心＋600×sin(θ)×包絡。B 式：卡設 overflow hidden 與圓角，裡面放一條寬為卡寬兩倍、115 度的漸層條（寬柔光 0.14＋窄亮芯 0.5，screen 混合），x 從左外到右外掃一次；掃完把這層移除。","live_footage":null,"slides_web":"簡報：B 式可用一條半透明斜漸層圖形做「飛越」路徑動畫，裁在卡的形狀內；A 式做不到擺動，退成漸層遮罩由左到右擦出標題。"},"pairs_with":[],"pairs_hint":["低調的光掃 whoosh 或無聲（B 式適合無聲）","spotlight-sweep-moves（分工：那一條的光是運鏡，這一條的光是筆觸）"],"pitfalls":["A 式暗版超過 0.15 就沒有被點亮的感覺","A 式用純正弦會在通過中心最快時被急停","B 式四個條件缺一就變廉價：只掃一個主角、只掃一次、被圓角裁住、底色夠深","掃完的光層要移除，不是留著 opacity 0","靜止段不加手持晃動，只留極慢的動"],"caution":["clip-path"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"light-play-moves（references/shots/effects/light-play-moves.md；demos/effects/light-play-moves/，兩式：SpotlightSweepReveal／SheenSweepRetry）"}],"aliases":["light-play-moves"],"verified":false},
  {"id":"sc-riso-print-hits","name":"標題撞停後雙色套準","kind":"title-card","media":["code-animation","slides"],"use_when":["紙張、手作、印刷風格的片子需要一次有力的標題強調","想要故障閃的衝擊力，但不要螢幕色散的科技感","全片一到兩次的重點標題"],"avoid_when":["同片已經用了負片打擊格（兩者意思重疊）","底色是深色（油墨相乘的效果要淺色紙底）","標題字小於 200px（錯位看不出來）"],"viewer_sees":"標題從畫面外快速撞進來停住，停住的同一格裂成兩個顏色的版，一左一右錯開約 40px，像印刷沒對準。兩版來回抖動、幅度越來越小，還剩一點錯位時突然「啪」地完全重合成深色字，字微微脹一下，旁邊蓋下一枚圓章。之後完全靜止。","timing":{"seconds":[3.5,4.0],"ease":"撞入用 power3.in（0.27 秒）；錯位是餘弦震盪乘指數衰減（週期 0.6 秒、衰減常數 2 秒）；套準不用緩動，直接跳到 0。","beats":"4 秒：0.27 秒撞停並裂版、震盪 1.47 秒、2.4 秒硬切套準並蓋章、之後靜止至少 1.33 秒。套準那一格對音樂重拍或旁白念完標題。"},"how":{"code_animation":"1. 標題做兩份單色副本，mix-blend-mode multiply 疊在淺色紙底上（兩色選互補，疊起來接近黑）。2. 兩份一起 fromTo 從畫面外撞入，power3.in 0.27 秒。3. 撞停起兩份各自反向位移：x 振幅 20px、y 振幅 8px（300px 字），用代理物件 onUpdate 算 A×cos(2πt÷0.6)×exp(−t÷2)。4. 2.4 秒用 duration 0.001 的 tween 把兩份位移歸零；同點標題 scale 1.03→1（0.13 秒）、圓章 scale 1.5→1、整頁 scale 1.012→1（0.33 秒）。5. 背景其他元素不錯位。","live_footage":null,"slides_web":"簡報：兩份不同色的標題文字方塊，各加一個短距離的移動路徑動畫往中間合，最後重合；做不出震盪就只做「錯開後合上」。"},"pairs_with":[],"pairs_hint":["乾的蓋章或拍擊音效（套準那一格）","impact-feedback（二選一）"],"pitfalls":["錯位幅度要夠：1920 寬畫面單版至少 16px，大標題 20px；5px 幾乎看不見","套準如果慢慢收，就沒有那一拍","裂版要和撞停同一格","整個畫面都錯位會像故障，只錯標題","只左右錯位像晃動，要橫為主、帶一點直向","圓章上的字只能是腳本裡有的詞，沒有就不放字、只放標誌"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"riso-print-hits（references/shots/effects/riso-print-hits.md；demos/effects/riso-print-hits/，一式：RisoMisregistrationHit）"}],"aliases":["riso-print-hits"],"verified":false},
  {"id":"cm-chapter-chars-resolve","name":"章節標題一字字顯影","kind":"title-card","media":["code-animation","live-footage","slides"],"use_when":["換章節、開新主題，需要安靜但明確的分段","標題是一句完整的話，想讓觀眾一個字一個字讀進去"],"avoid_when":["標題超過兩行","節奏很快的短片，1.5 秒以上的顯影嫌慢"],"viewer_sees":"先出現一條小標籤（章節編號或類別），接著大標題的字已經在最終位置上、只是很淡，從左到右在不到一秒內逐字變實。全部變實後畫面完全靜止到結束，不淡出成空畫面。","timing":{"seconds":[4,7],"ease":"逐字用 ease none、每字 0.12 秒；字不位移，只有濃淡變化，所以不需要緩動","beats":"顯影結束的時間對旁白唸完章節名；之後停至少「字數 × 0.3 秒 + 1 秒」"},"how":{"code_animation":"字依詞分組（行只能斷在詞之間）。tl.fromTo(label,{opacity:0,scale:0.9},{duration:0.18,ease:'power2.out',opacity:1,scale:1},0.16)；tl.fromTo('.char',{opacity:0.045},{duration:0.12,ease:'none',stagger:0.88/字數,opacity:1},0.5)。","live_footage":"在 HyperFrames 把這層算成透明底片段（或整格插入片段），用 ffmpeg overlay 疊到實拍上，enable='between(t,起,迄)' 控制出現時段；整格版本用ffmpeg 的 xfade 濾鏡當 B-roll 接進去，講者聲音不斷。 當整格字卡用時前後各接 0.3 秒左右的 xfade。","slides_web":"簡報標題頁：每個字包 span，CSS transition opacity 0.12s 加遞增 delay。"},"pairs_with":["cm-chapter-stamp-title","lm-slow-push-hold"],"pitfalls":["中文逐字錯開總長不要超過 1 秒，字多時改逐詞","背景的大字浮水印要淡到不搶標題"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-chapter-character-reveal（Chapter Character Reveal）"}],"verified":false},
  {"id":"cm-chapter-stamp-title","name":"章節名像蓋章一樣落下","kind":"title-card","media":["code-animation","live-footage","slides"],"use_when":["要有力地宣告「第幾部分」","節奏偏快、想用一個重音切段"],"avoid_when":["內容情緒是安靜、反思的","一支片裡每一段都用，重音就不重了"],"viewer_sees":"標題從略小、歪 7 度的狀態在三分之一秒內轉正放大到位，像蓋章。半秒後旁邊補上小序號。停約兩秒半，兩片斜角色塊從對角合起來又打開，換成下一個畫面的文件式版面，靜止讓人讀。","timing":{"seconds":[5,7],"ease":"蓋章 power4.out、0.34 秒；色塊合起 power3.in 0.22 秒、打開 power3.out 0.32 秒（進快出慢才像剪接點）","beats":"蓋章落定對旁白的重音字；有音效時對在落定那一格"},"how":{"code_animation":"tl.fromTo(title,{opacity:0,rotation:-7,scale:0.8},{duration:0.34,ease:'power4.out',opacity:1,rotation:0,scale:1},0.16)；序號 0.53 秒淡入 0.18 秒。換景：兩片全幅斜角色塊 tl.to(maskA,{duration:0.22,ease:'power3.in',xPercent:0,yPercent:0},2.96)，合上後 3.2 秒切換內容，3.22 秒 tl.to 各自退到 ±105% 0.32 秒。","live_footage":"在 HyperFrames 把這層算成透明底片段（或整格插入片段），用 ffmpeg overlay 疊到實拍上，enable='between(t,起,迄)' 控制出現時段；整格版本用ffmpeg 的 xfade 濾鏡當 B-roll 接進去，講者聲音不斷。","slides_web":"簡報：章節頁標題用 CSS transform 從 scale(.8) rotate(-7deg) 到位，0.34s cubic-bezier(.16,1,.3,1)。"},"pairs_with":["cm-polygon-wipe"],"pairs_hint":["低頻重擊音效"],"pitfalls":["旋轉超過 10 度會顯得俏皮而不是有力","色塊合上時底下要先換好內容，否則打開會看到舊畫面"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-chapter-title-stamp（Chapter Title Stamp）"}],"verified":false},
  {"id":"cm-copy-correction","name":"錯的說法劃掉換成對的","kind":"title-card","media":["code-animation","live-footage","slides"],"use_when":["糾正一個常見誤解：「不是 A，是 B」","改寫前後的文案對比"],"avoid_when":["兩種說法都對，只是偏好不同","句子太長（超過兩行）"],"viewer_sees":"一張紙條寫著舊說法。一條線由左到右劃過它，旁邊蓋上一個叉。紙條歪著往下掉出畫面，新紙條從上方落進同一個位置，蓋上一個勾，停住。","timing":{"seconds":[5,7],"ease":"劃線等速 0.35 秒；丟棄 power3.in 0.34 秒（像被重力拉走）；新紙條 power4.out 0.34 秒","beats":"劃線對旁白說「不是」，新紙條落定對說出正確說法"},"how":{"code_animation":"舊紙條 0.16 秒進場（y:24→0，0.28 秒）。tl.fromTo(strike,{scaleX:0},{duration:0.35,ease:'none',transformOrigin:'left',scaleX:1},0.9)；叉 1.18 秒 scale 0.7→1（0.2 秒）；tl.to(old,{duration:0.34,ease:'power3.in',opacity:0,rotation:10,y:350},2.05)；tl.fromTo(next,{opacity:0,rotation:-3,y:-60},{duration:0.34,ease:'power4.out',opacity:1,rotation:0,y:0},2.4)；勾 2.92 秒。叉與勾用 SVG 線條畫，不用 emoji。","live_footage":"在 HyperFrames 把這層算成透明底片段（或整格插入片段），用 ffmpeg overlay 疊到實拍上，enable='between(t,起,迄)' 控制出現時段；整格版本用ffmpeg 的 xfade 濾鏡當 B-roll 接進去，講者聲音不斷。","slides_web":"簡報：兩張紙條疊同一位置，逐按觸發劃線、丟棄、替換三步。"},"pairs_with":["cm-question-bubble-pause"],"pairs_hint":["劃線與蓋章音效"],"pitfalls":["兩張紙條寬度取較長那句，位置完全重合","沒有旁白時也要看得懂：叉與勾不可省"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-type-copy-correction（Copy Card Correction）"}],"verified":false},
  {"id":"cm-question-bubble-pause","name":"一個大問句停在畫面上","kind":"title-card","media":["code-animation","live-footage","slides"],"use_when":["拋出一個問題讓觀眾想一下","段落開頭的設問"],"avoid_when":["問題後面馬上接答案、沒有要停頓","一支片連續問好幾題"],"viewer_sees":"一個實心對話泡泡快速落下，裡面是很大的問句，旁邊有個思考的小記號。記號歪一下頭，然後整個畫面靜止，問題就停在那裡。","timing":{"seconds":[4,6],"ease":"泡泡 expo.out 0.28 秒；記號 power3.out 0.36 秒；之後只有一次 0.5 秒的歪頭（sine.inOut）","beats":"泡泡落定對旁白問完；之後留 2 秒以上的靜止，這個停頓本身就是節拍"},"how":{"code_animation":"tl.fromTo(bubble,{opacity:0,rotation:-1.8,scale:0.92,y:24},{duration:0.28,ease:'expo.out',opacity:1,rotation:0,scale:1,y:0},0.16)；文字 0.25 秒起 0.18 秒；記號 0.33 秒起（scale 0.82、y 32、轉 2 度回正）；1.05 秒 tl.to(記號,{duration:0.5,ease:'sine.inOut',rotation:-4})。之後不加任何動作。","live_footage":"在 HyperFrames 把這層算成透明底片段（或整格插入片段），用 ffmpeg overlay 疊到實拍上，enable='between(t,起,迄)' 控制出現時段；整格版本用ffmpeg 的 xfade 濾鏡當 B-roll 接進去，講者聲音不斷。","slides_web":"簡報設問頁：泡泡用 CSS transform 進場 0.28s，之後靜止。"},"pairs_with":["cm-decompose-scan","cm-copy-correction"],"pitfalls":["不要加漂浮、閃爍、打字或淡出成空畫面：停住才是重點","思考記號用自己畫的圖形，不用 emoji"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-type-question-bubble（Question Bubble Pause）"}],"verified":false},
  {"id":"cm-title-behind-presenter-takeover","name":"大字從講者背後衝出接管","kind":"title-card","media":["live-footage"],"use_when":["講者說出本集主題或一個重磅結論","要從講話畫面切到純字卡，但不想斷開"],"avoid_when":["拿不到乾淨的人像去背","標題很長（超過兩行就擋不住也讀不完）"],"viewer_sees":"講者還在畫面上時，一行超大的字在他身後衝出來放大到位，被他的身體擋住一部分。一秒多之後畫面一刀切掉講者和背景，同一行字留在原位、原大小，變成完整可讀的字卡，下面擦出一行副標。","timing":{"seconds":[4,6],"ease":"衝出 expo.out 0.23 秒（0.67→1.035 倍）再用 0.17 秒回到 1：先過頭再坐穩；切換是硬切","beats":"衝出對旁白的重音字；硬切對下一句開頭或音樂拍點"},"how":{"code_animation":"三層：背景實拍、標題、去背的講者（人在字前面）。tl.fromTo(title,{opacity:0,scale:0.67},{duration:0.23,ease:'expo.out',opacity:1,scale:1.035},0.36)；tl.fromTo(title,{scale:1.035},{duration:0.17,ease:'power2.out',immediateRender:false,scale:1},0.59)；1.8 秒用 tl.set 把背景與講者層隱藏、底色層顯示、標題換成深色字；2.08 秒副標擦出 0.27 秒。","live_footage":"先用既有去背流程（hyperframes 的 remove-background）做出講者透明片段，再照左欄三層合成；或 ffmpeg 兩次 overlay：背景→標題字層→去背講者。","slides_web":null},"pairs_with":["cm-topic-cloud-behind-presenter","cm-keyword-caption-build"],"pairs_hint":["重擊音效"],"pitfalls":["去背邊緣髒就不要用這招","標題字必須是講者說的話；字在切換前後位置與大小一格都不能跳"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-type-title-takeover（Title Scene Takeover）"}],"verified":false},
  {"id":"cm-topic-cloud-behind-presenter","name":"相關詞在講者身後聚成一片","kind":"title-card","media":["live-footage"],"use_when":["講者列舉一個主題底下的很多相關概念","要表達「這個領域很大、東西很多」"],"avoid_when":["每個詞都需要解釋","拿不到乾淨的人像去背"],"viewer_sees":"講者身後先出現一個很大的主題詞。接著相關詞每三分之一秒冒出一個，大小不一，分成幾群聚在頭的上方兩側和身體兩旁。每個詞出現後就固定不動，講者一直在字的前面，臉不被擋。","timing":{"seconds":[5,8],"ease":"主題詞 power4.out 0.33 秒（scale 0.77→1）；相關詞 power4.out 0.20 秒、相隔 0.37 秒","beats":"每個詞對旁白唸到它的時間；講者沒有逐一唸出的詞不要放"},"how":{"code_animation":"所有位置由畫布與講者臉的位置推算，不寫死。字全在去背講者層的後面、字幕帶上方。tl.fromTo(topic,{opacity:0,scale:0.77},{duration:0.33,ease:'power4.out',opacity:1,scale:1},0.25)；詞 i 在 0.95+i*0.37 秒 scale 0.83→1 淡入 0.2 秒。詞的大小差距要明顯，分區不要排成整齊的框。","live_footage":"同 cm-title-behind-presenter-takeover：背景→字層→去背講者三層合成。","slides_web":null},"pairs_with":["cm-title-behind-presenter-takeover","cm-keyword-caption-build"],"pitfalls":["詞只放講者真的講到的","進場後任何詞都不再移動，否則會跟講者搶注意力"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-type-topic-cloud（Topic Cloud Behind Presenter）"}],"verified":false}
 ]
}
AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_TITLE_CARD_JSON_9F29E42F5B

# motion-craft/assets/catalog/transition.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/transition.json")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/transition.json" <<'AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_TRANSITION_JSON_47830ECDB3'
{
 "kind": "transition",
 "count": 20,
 "entries": [
  {"id":"sc-bottom-push-stack-wipe","name":"新章節從底部整屏頂上來","kind":"transition","media":["code-animation","live-footage","slides","web"],"use_when":["一支片有二到四個並列章節，每章講一個重點，想讓換章本身變成固定節拍","每章有自己的底色或版面，要讓觀眾感覺換了一整個場景而不是換一張卡"],"avoid_when":["只換一次場景（一次不成節奏，改用單次擦除類轉場）","超過四章連續用（觀眾開始數顏色、疲乏）","接縫前後能量落差很大，例如要進片尾"],"viewer_sees":"新的一章連同整塊底色從畫面底邊快速往上頂，舊的一章以同樣速度被推出上緣，兩塊像硬碰硬貼在一起。新章很快到位後慢慢停穩，接著標題和章內小動作才開始。之後每一章都用同一個方向再頂一次。","timing":{"seconds":[0.7,0.9],"ease":"很重的 ease-out，曲線 cubic-bezier(0.12, 0.9, 0.2, 1)：不到一半時間就走完九成五的路，最後慢慢停，才有「落定」的重量；等速會像鐵捲門。","beats":"每次推入約 0.87 秒（26 格），兩次推入間隔約 1.5 秒；起推點對旁白換段的第一個字。章內動畫至少等推入開始後 0.4 秒才起跑。"},"how":{"code_animation":"每章一個全螢幕場景層（底色、卡片、裝飾都放在同一層內，用章內絕對座標）。用 CustomEase 建立 0.12,0.9,0.2,1 曲線；在時間軸同一位置對新章 fromTo y: 1080→0、對舊章 to y: 0→-1080，duration 0.87，兩者同曲線同起點。新章上緣加一條約 56px 的深色漸層陰影壓在舊章上：陰影平常透明（建構時 gsap.set 成 0），推入起點才在 0.05 秒內亮起，再收到 0；一開始就不透明的話，推入前它會露在畫面底邊。章內標題的 fromTo 排在推入起點後 0.4 秒。所有章都只從底邊推，不中途換方向。","live_footage":"ffmpeg xfade 的 slideup（transition=slideup:duration=0.85），兩段各自鋪好底色後再接；xfade 只有線性速度，要重 ease-out 時改用 overlay 濾鏡，y 用 expr 寫成緩出函式。","slides_web":"兩個全螢幕 section 疊在同一容器，切換時同時加 transform: translateY，transition 用 cubic-bezier(0.12,0.9,0.2,1) 約 850ms；簡報可用「推入（由下）」類切換並保持全份同方向。"},"pairs_with":["sc-wipe-transitions","sc-shot-transitions"],"pairs_hint":["低沉短促的落定音效"],"pitfalls":["兩層速度只要有一點不同就像滑動穿模，一定要同曲線同時長","章內元素若相對視窗定位會在推入時飄走，要固定在該章座標內","推入的 0.87 秒內兩章同時在畫面上，章內動畫不要在這段時間起跑","相鄰兩章底色太接近時讀不出換章；顏色由個人風格決定，這裡只要求相鄰章有明顯差異","來源自己註明數值是在示範素材上調的，第一次用在真實內容要重看"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/transition/bottom-push-stack-wipe.md；demos/transition/bottom-push-stack-wipe/"}],"verified":"2026-12-30","verified_how":["code_animation"],"verify_note":"原步驟的陰影一開始就不透明，推入前會露在畫面底邊；改成起點才亮起後正常。曲線要另外載入 CustomEase 外掛檔。"},
  {"id":"sc-card-flip-reveal","name":"卡片翻面亮出結論數字","kind":"transition","media":["code-animation","slides","web"],"use_when":["一排二到四張功能卡，每張背後各有一個對應的成果數字或結論","講「做了什麼 → 所以得到什麼」這種成對因果"],"avoid_when":["正反兩面沒有因果關係（只是換圖）","背面要放一整個畫面的內容（翻過來只有一拍注意力）","超過四張卡"],"viewer_sees":"卡片先微微往反方向仰一下，接著繞直軸快速翻過去，翻到側面最薄時有一道光掃過，轉過頭一點點再彈回正位，背面是一個大數字加一行說明。一排卡片一張接一張翻完，然後畫面停住讓人讀。","timing":{"seconds":[1.0,5.0],"ease":"預備用 ease-out；主翻用 cubic-bezier(0.55,0,0.3,1)（慢起快走）；落定用帶一次小過衝的回彈（來源是 damping 15 的彈簧，我們用 back.out(1.4) 左右）。沒有過衝會像碼表硬停。","beats":"單張約 1 秒（預備 0.13＋翻 0.53＋回彈 0.33），每張晚 0.4 秒起跑；每張落定的那一格對旁白念出該數字的時刻。全部翻完後靜止至少 1.3 秒。"},"how":{"code_animation":"外層設 perspective 1600px，卡片 transform-style: preserve-3d，正反兩面 backface-visibility: hidden，背面預先 rotateY(180deg)。時間軸每張卡三段：to rotationY: -10（0.13s, power2.out）→ to rotationY: 194（0.53s, CustomEase 0.55,0,0.3,1）→ to rotationY: 180（0.33s, back.out）。同時用一個代理物件的 onUpdate 依角度把面壓暗（越側越暗，最多約 0.55）並移動一條窄亮帶，亮帶在 90 度時最亮。卡與卡之間 stagger 0.4。背面數字落定時 fromTo scale 1.08→1，標籤晚 0.13 秒升起。 正反兩面本來就疊在同一個位置：兩面的外層加 data-layout-allow-overlap，否則 check 把它們當成內容互相重疊（content_overlap）擋下。","live_footage":null,"slides_web":"同樣的 3D 結構，切換 class 讓 transform: rotateY(180deg)，transition 約 600ms cubic-bezier(0.55,0,0.3,1)；網頁可用 hover 或捲動觸發，簡報逐張點擊翻。"},"pairs_with":["sc-wipe-transitions"],"pairs_hint":["每張落定一聲輕拍的音效","數字計數類條目"],"pitfalls":["背面數字必須是腳本或旁白裡真的有的數字，不自己編","同時翻會變成整面牆翻過去，失去逐張報成果的節奏","只加掃光不壓暗面，會像貼了一條白線；亮帶峰值要對在 90 度","翻面少於約 0.45 秒看不到側面，多於 0.9 秒像慢慢轉","3D 層裡的字不如平面銳利，卡面字級要夠大；多張截圖卡時注意算圖負擔"],"caution":["3d","overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/transition/card-flip-reveal.md；demos/transition/card-flip-reveal/"}],"verified":"2027-01-01","verified_how":["code_animation"],"verify_note":"2027-01-01 實跑：翻面和描述一致。正反兩面疊在同一個位置，check 會報 content_overlap；照補上的寫法標記後通過。"},
  {"id":"sc-card-flock-tumble","name":"多張頁面翻飛後收成一句話","kind":"transition","media":["code-animation"],"use_when":["全片能量最高的一點：把前面展示的多個頁面或能力收束成一句口號","暗色、高能量的宣傳片高潮"],"avoid_when":["教學、解說類需要觀眾讀內容的段落","一支片裡第二次使用","沒有一句腳本裡現成的收束語可放"],"viewer_sees":"三張頁面卡從側面的薄邊一路翻飛，疊成一組階梯站好，站好後仍緩緩轉動不停。接著三張卡快速被吸進畫面中心，中心亮一下，一圈煙霧狀的環向外擴散，大字緊接著砸進畫面中央，上下的小字隨後升起。","timing":{"seconds":[4.0,5.0],"ease":"翻飛用 cubic ease-out 走一條連續曲線（不能分段，分段會看到頓點）；吸入用 quad ease-in，越來越快；大字用很快的 ease-out 從 1.22 縮到 1。","beats":"翻飛約 1.5 秒、慢轉展示約 0.3 秒、吸入 0.33 秒、閃光約 0.2 秒、大字在吸入到點後 0.13 秒進場並用 0.47 秒落定。吸入到點那一格對音樂的重拍或旁白口號的第一個字。"},"how":{"code_animation":"三張卡各準備三個姿態（側立、翻飛中、站定），用一個代理物件 0→1（power3.out，約 1.47s）在 onUpdate 裡以 Catmull-Rom 內插算出 x、y、z、三軸旋轉，寫成時間→姿態的純函式。站定後同一函式持續每秒加約 10 度的 Y 軸旋轉。吸入：to scale→0、x/y→中心，0.33s power2.in，opacity 前六成時間保持 1。到點同格放一個徑向漸層亮核，0.2 秒內衰減。環用單一 SVG 圓加 feTurbulence 位移做出絮狀邊，scale 緩出放大、慢慢淡。大字 fromTo scale 1.22→1、letterSpacing 收緊，0.47s power4.out。全程不加模糊。","live_footage":null,"slides_web":null},"pairs_with":["sc-white-flash-logo-simplify-cut"],"pairs_hint":["重擊類音效","片尾定版類條目"],"pitfalls":["卡片站定後不能完全靜止，高潮段一停就洩氣；但轉太快又像還沒站好","吸入要快（約 0.33 秒），拖到 0.7 秒就鬆掉；透明度太早淡出會看不出是被吸進去","吸入和大字之間不能留黑場空檔","煙霧環只用一圈、不加粒子煙火；乾淨的描邊圓圈會顯得廉價","大字只能用腳本裡的口號；能量極高，一支片最多一次"],"caution":["blur","layout-size","svg-stroke"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/transition/card-flock-tumble.md；demos/transition/card-flock-tumble/"}],"verified":false},
  {"id":"sc-circle-match-iris","name":"從一個圓展開成下一頁的圓","kind":"transition","media":["code-animation","slides","web"],"use_when":["前一個畫面有真正的圓形元素（頭像、圓形圖示、圓鈕），下一個畫面的主角是圓環圖或圓形進度","要表達「這個人或這個項目 → 它的數據」這種展開關係"],"avoid_when":["前景的錨點是圓角方塊而不是正圓","兩個圓之間沒有語意關係，只是剛好都是圓","下一頁還想另外做一套進場動畫"],"viewer_sees":"畫面先把其他列壓暗、目標那個圓亮起並跳兩下，讓視線落在它身上。圓縮一下蓄力，然後從它的圓心擴開一個圓形視窗，視窗裡的實心圓同時變成一個圓環，舊畫面往後退並變暗。圓環撐開到定位後開始沿環畫出進度，中央數字跟著數上去，最後停住。","timing":{"seconds":[1.5,5.5],"ease":"圓環展開用 expo.out（一開始就明顯）；視窗往外吃滿畫面用 cubic-bezier(0.62,0,0.32,1) 加速；圓環進度用 cubic-bezier(0.4,0,0.12,1) 慢起長尾，讓數字讀得出在爬。","beats":"引導視線約 1.3 秒、蓄力 0.23 秒、接圓開圈約 1.2 秒、畫進度約 1.9 秒、靜止約 1.5 秒。開圈那一格對旁白轉到新主題的字；數字停在旁白念出數字時。"},"how":{"code_animation":"把圓心座標寫成一組常數，頭像、clip-path、新頁圓環全部引用它。新頁放在上層，clip-path: circle(r at cx cy)。時間軸：先對頭像做兩次 scale 1→1.16 脈衝，再 to scale 0.9（0.23s）。接著用代理物件驅動：圓環半徑 36→300、線寬 72→44（0.93s expo.out），clip-path 半徑＝圓環外緣＋一段 0→2400 的加速外擴（1s）。舊頁以同一圓心 fromTo scale 1.03→1.22 並壓暗（power2.in）。圓環進度用 stroke-dasharray 由代理物件推，數字在同一個 onUpdate 更新。 新頁在展開起點才設成可見（autoAlpha，時間在 0.05 秒之後）；視窗吃滿畫面後把舊頁設成隱藏。舊頁上會被蓋住的字加 data-layout-allow-occlusion，否則 check 把轉場途中的遮蓋當成錯誤。","live_footage":"圓形擴開可用 ffmpeg xfade 的 circleopen，但圓心固定在畫面中央，對不到畫面裡的圓；要對位得先把兩段素材裁切或位移到圓心在中央，否則寫 null。圓環接續的部分實拍做不到。","slides_web":"新頁設 clip-path: circle(0 at X Y)，切換時 transition 到 circle(150% at X Y)，約 900ms；X、Y 用量到的圓心。簡報可用「圖案（圓形）」切換，但圓心對不到元素時效果只剩一般光圈。"},"pairs_with":["sc-shot-transitions","sc-transition-travel"],"pairs_hint":["數字計數類條目"],"pitfalls":["兩個圓的圓心差超過約 10px 一眼就穿幫；座標要量視覺圓心，量完算一格出來對","沒有先引導視線，開圈那一刻觀眾找不到圓心","圓環和視窗各長各的，就讀不出「這個圓變成那個圓」","數字和圓環進度不同步會像兩個動畫；數字用腳本裡的真實數值","同一個接縫不要再疊其他轉場"],"caution":["clip-path","svg-stroke"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/transition/circle-match-iris.md；demos/transition/circle-match-iris/"}],"verified":"2026-12-30","verified_how":["code_animation"],"verify_note":"轉場途中舊頁的字被新頁蓋住，check 當成錯誤；照補上的寫法處理後通過。"},
  {"id":"sc-gradient-transition","name":"背景漸層緩慢流動換型","kind":"transition","media":["code-animation","slides","web"],"use_when":["文字為主、沒有主體在動的段落，需要一層很慢的背景變化撐住畫面","章節之間想用背景的變化暗示換了一段，但前景版面不變"],"avoid_when":["前景已經有很多東西在動","需要高能量的換場","前景文字和背景亮部對比不夠又不能加暗色遮罩"],"viewer_sees":"背景先是一條斜向的明暗帶慢慢轉過半圈；接著換成一團光斑，從畫面一角游到另一角並放大；最後變成繞著一個中心旋轉的色環，越轉越慢停下。三段之間用很短的交叉淡化銜接，換型時兩層都還在動。","timing":{"seconds":[2.0,7.0],"ease":"每一段內的參數用 sine 或 power2 的 inOut；最後的旋轉用長尾 ease-out 慢慢停。背景運動不搶戲，速度要低。","beats":"每段約 2.3 到 2.7 秒，相鄰段重疊約 0.4 秒做交叉淡化；換型的時刻對前景換句。"},"how":{"code_animation":"三個全螢幕背景層各放一種漸層，漸層參數寫成 CSS 變數（--angle、--cx、--cy、--r、--from），用時間軸 to 這些變數（屬於允許的 CSS 變數補間）。線性段角度 18→198 度；放射段中心由 (24%,72%) 移到 (68%,38%)、半徑 48%→80%；圓錐段起始角 0→250 度。層與層之間用 opacity 交叉淡化 0.4 秒，淡化期間兩層的參數補間都要還在跑。色彩在 HSL 空間內插，三個色階的明度要拉開。文字那一側疊一層暗色漸層保住對比。","live_footage":"當成實拍底下或字卡後面的背景層：先用程式動畫算出這段背景影片，再用 ffmpeg overlay 疊字卡；不能直接套在實拍畫面上當轉場。","slides_web":"用 @property 註冊角度與百分比的自訂屬性後，可用 CSS transition 或 animation 讓漸層參數平滑變化（網頁可用；算圖用的 HTML 不用 CSS 動畫，改走時間軸）。簡報放一段預先算好的背景影片。"},"pairs_with":["sc-bottom-push-stack-wipe"],"pairs_hint":["標題字卡類條目"],"pitfalls":["放射漸層的半徑寫成 circle 加百分比會整條失效，要用像素或 ellipse 寫法","色相差超過 180 度時內插會繞遠路，起點加 360 走短路徑","色階明度差太小時看不出角度在掃，只剩一塊在變色","交叉淡化拉太長會同時看到兩種結構打架；淡化時任一層靜止都會被看出來","顏色照個人風格設定，條目只規定要有一亮一暗的配對、放射段外圈要暗"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/transition/gradient-transition.md；demos/transition/gradient-transition/"}],"verified":false},
  {"id":"sc-line-carry-transition","name":"一條線帶著鏡頭走到下一景","kind":"transition","media":["code-animation"],"use_when":["前一景有一條自然會「走完」的線（進度條、底線、圖表軸），下一景有一個可以被線圍出來的框","想要一支片的招牌轉場，全程不切"],"avoid_when":["畫面裡沒有可以延伸的現成線條（憑空畫線像螢幕保護程式）","同一支片已經用過一次","節奏很快的連續換場"],"viewer_sees":"進度條走滿、停一下顯示完成，接著條的末端變成一條線衝出卡片邊緣。鏡頭跟著線往右平移一整個畫面寬，線頭一直留在畫面偏右的位置。線在移動中轉直角，圍出下一景的框，框閉合後裡面的內容才長出來，最後靜止。","timing":{"seconds":[4.0,6.5],"ease":"鏡頭平移用 cubic-bezier(0.65,0,0.35,1)（等同 power2.inOut），每一段交接處速度都要是零：進度條 ease-out 停、衝出段兩端零速、平移零速起步、收框接住。","beats":"進度條 1.2 秒＋停 0.2 秒、衝出 0.33 秒、平移約 1.9 秒、收框 0.8 秒、框內內容 1 秒、靜止 0.8 秒。框閉合那一格對旁白講到新主題。"},"how":{"code_animation":"做一個兩個畫面寬（3840）的世界容器，兩景左右並排；鏡頭＝對容器補間 x: 0→-1920（1.87s, power2.inOut）。整條線是一個 SVG path（進度條段＋衝出段＋直角＋矩形框），用 stroke-dasharray/dashoffset 由代理物件驅動已畫長度。平移期間已畫長度＝固定值＋鏡頭位移，線頭才會釘在畫面約 77% 寬的位置。線頭放一個小圓點，框閉合後 0.2 秒內淡出並移除。框內內容的 fromTo 排在框閉合之後；框外的標題可以早一點。","live_footage":null,"slides_web":"網頁可做成橫向捲動：捲動量同時驅動容器位移與 path 的 dashoffset；簡報不適用。"},"pairs_with":[],"pairs_hint":["描線強調類條目","持續的筆畫摩擦音效","框閉合一聲輕敲"],"pitfalls":["線的生長一旦和鏡頭不同速，線頭跑出畫面或落後，觀眾就跟丟","要走更遠的距離時拉長時間，不要加速；每格位移太大線頭會看不清","框還沒閉合內容就出現，線的懸念就白費","線太細在平移中會看不見；虛線會被讀成未完成","一支片最多一次；線頭圓點結束後要真的移除，留著會破壞靜止畫面"],"caution":["svg-stroke"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/transition/line-carry-transition.md；demos/transition/line-carry-transition/"}],"verified":false},
  {"id":"sc-mosaic-reframe","name":"同一批圖卡換三種排法","kind":"transition","media":["code-animation","slides","web"],"use_when":["要展示同一批內容可以有多種看法：整齊列表、有主次的精選、有動感的展開","作品集、範本庫、分鏡表這類多張並列內容的陳列"],"avoid_when":["圖卡內容本身需要細讀","只有三四張圖（排法差異看不出來）","段落很短，放不下每種排法至少一秒的停留"],"viewer_sees":"十二張圖卡先排成整齊的格子。右上角的切換鈕滑到下一格，圖卡隨即一張接一張移動、改變大小，重排成一大多小的版面，停一下；切換鈕再滑一次，圖卡像發牌一樣依序攤成一條斜向、各自微微轉角的串，最後停住。","timing":{"seconds":[0.9,7.1],"ease":"換位用 cubic-bezier(0.75,0,0.15,1)（慢起、急走、長尾軟著陸）；最後一段的旋轉帶一次輕微過衝（0.45,0,0.3,1.22）。移動途中卡片微微抬起再貼回。","beats":"每次重排單張約 0.87 到 1 秒，整批錯開 0.33 到 0.47 秒；每種排法停留 1 到 1.2 秒讓人看版面。切換鈕先動，圖卡晚 0.13 秒跟上。重排起點對旁白換一種說法的地方。"},"how":{"code_animation":"三套排法各寫成座標表（中心 x、y、寬、高、角度）。每張卡外層固定最大尺寸，用 x、y、scaleX/scaleY 或外框 clip 表現大小，圖片用 object-fit: cover，避免直接補間 width/height。每張卡三個補間同曲線：位置先動，大小晚 0.07 秒、旋轉晚 0.13 秒。stagger：第一次重排總跨度 0.33 秒，第二次 0.47 秒等間隔。途中用 sine 包絡把 scale 多加 3.5%、陰影放大。疊放順序只在卡片彼此不重疊的那一格切換。切換鈕的膠囊先用 0.4 秒滑到位。","live_footage":null,"slides_web":"容器用 CSS Grid，換排法時切換 grid-template 與各卡的 grid-area，用 View Transitions API 或 FLIP（先量前後位置再用 transform 補間）讓卡片滑過去，單張約 900ms。簡報可用「轉化」類切換在兩頁之間自動補間同名物件。"},"pairs_with":["sc-card-flip-reveal"],"pairs_hint":["版面格線類條目"],"pitfalls":["直接縮放整張卡會讓圓角和陰影變形；大小變化要讓內容維持裁切填滿","停留壓到 0.7 秒以下，三種排法會糊成一段","錯開跨度為零像機械閃變，超過 0.8 秒波浪會搶走版面本身","在卡片重疊途中換疊放順序會看到卡片跳層","斜串排法的角度要逐張遞增，等角就退化成斜排的格子；並注意避開標題和安全區"],"caution":["layout-size"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/transition/mosaic-reframe.md；demos/transition/mosaic-reframe/"}],"verified":false},
  {"id":"sc-page-turn-transitions","name":"舊頁從中間裂開新頁迎上","kind":"transition","media":["code-animation","live-footage","slides","web"],"use_when":["新舊交替的大段落之間：改版前後、方案甲換方案乙、版本發布","新舊兩頁版面相同、只有內容更新，要表達「取代」"],"avoid_when":["鏡頭級的小換場（太重）","一支片裡已經用了兩次整頁類轉場","新舊兩頁版面完全不同"],"viewer_sees":"舊頁靜止一會兒，正中央先出現一條細亮線由中點往上下畫開，接著線撐開成一道透光的縫。左右兩半像門一樣加速往兩側滑出畫面，縫裡的新頁略為放大、帶著亮光迎上來並縮回正常大小。新頁落定後數字更新，最後停住。","timing":{"seconds":[0.8,5.0],"ease":"門滑出用 cubic-bezier(0.42,0,0.8,0.25) 的 ease-in：起步看得見、越走越快，讀成「讓位」；用 ease-out 會像被推走。新頁用很快的 ease-out 收回 1。","beats":"舊頁先靜止 1 秒以上；預告線 0.33 秒、撐縫 0.33 秒、門滑出 0.8 秒、新頁落定 1.2 秒（比門晚 0.07 秒起跑），之後再停 1 秒以上。門開始滑的那一格對旁白「新的」那個字。"},"how":{"code_animation":"舊頁複製成左右兩個各半寬、overflow: hidden 的容器，右半內層位移負半寬，拼起來要完全無縫。新頁放在下層。時間軸：中縫亮線 fromTo scaleY 0→1（0.33s）→ 兩半各 to x: ∓16（0.33s, power2.in）→ 兩半 to x: ∓1000（0.8s, CustomEase 0.42,0,0.8,0.25）。新頁 fromTo scale 1.08→1（1.2s, power4.out），上面疊一層亮光 opacity 1→0（約 1 秒）。門的內緣加一條約 10px 的受光邊。新頁上的數字更新排在落定之後。","live_footage":"ffmpeg xfade 的 horzopen（transition=horzopen:duration=0.8）可做出從中間向兩側打開；它是遮罩擦除，舊畫面不會跟著滑走，也沒有加速感。要真的滑走需把舊畫面 crop 成左右兩半各自 overlay 並用 expr 寫加速位移。","slides_web":"兩個半寬的 div 各裝舊頁的一半，切換時 transform: translateX(∓105%)，transition 800ms cubic-bezier(0.42,0,0.8,0.25)；新頁同時 scale(1.08)→1。簡報可用「分割」類切換（由中間向外）。"},"pairs_with":["sc-shot-transitions","sc-bottom-push-stack-wipe"],"pairs_hint":["低頻滑門音效","數字計數類條目"],"pitfalls":["兩半靜止時看得出接縫就穿幫；奇數寬度要注意取整","沒有預告線，觀眾不知道會從哪裡裂開","門滑出前後兩頁都要各靜止至少 1 秒，否則重量感被其他動作淹沒","新舊頁版面不同就讀不出取代關係","整頁類轉場一支片最多兩次，連用像翻投影片"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/transition/page-turn-transitions.md；demos/transition/page-turn-transitions/"}],"verified":false},
  {"id":"sc-print-texture-transitions","name":"像墨水暈開一樣換到新畫面","kind":"transition","media":["code-animation","live-footage"],"use_when":["紙張、手寫、敘事調性的片子裡，需要一個緩慢、有機的換景","想表達新內容是「慢慢顯現」出來的"],"avoid_when":["節奏快、連續換場的段落（動作段要 2 秒左右）","舊畫面是人臉或標誌（暈開中途會碎片式露出，像故障）","同一支片這類質感轉場已經用了兩次"],"viewer_sees":"畫面某一點先落下一個小墨點，接著墨點以不規則、毛邊的圓形往外暈開，暈得時快時慢，邊緣有一圈深色墨邊和淡淡的濕暈。墨圈裡面是清楚的新畫面，慢慢吃掉整個舊畫面，鋪滿後畫面完全靜止。","timing":{"seconds":[2.5,4.5],"ease":"半徑用 quad ease-out（先快後慢），再疊一個小幅度的正弦擾動讓速度不均勻，擾動在最後 0.7 秒衰減到零；等速擴張會像普通的圓形擦除。","beats":"墨點 0.3 秒、暈開約 2.6 秒、之後靜止 1 秒以上。墨點落下對旁白換段前的停頓，暈滿時新段的第一句開始。"},"how":{"code_animation":"新畫面套 SVG mask：一個白色圓，掛 feTurbulence（類型用 fractalNoise、三個 octave、baseFrequency 設 0.02，seed 寫死）加 feDisplacementMap，濾鏡只扭曲遮罩的形狀，內容本身不糊。用代理物件推圓半徑 0→1450（2.6s, power1.out），onUpdate 裡乘上 1+0.08·sin 的擾動，並把位移強度由 60 推到 160。另放兩層比新畫面略大 20 到 42px 的深色圓當墨邊。新畫面在遮罩內 fromTo scale 1.035→1。暈滿後在下一個時間點把遮罩與濾鏡整個移除，直接顯示新畫面。","live_footage":"先用程式動畫把這個毛邊圓算成一段黑白遮罩影片，再用 ffmpeg 的 maskedmerge（或 alphamerge 加 overlay）把兩段實拍合起來；單用 xfade 的 circleopen 只有乾淨圓邊，沒有墨的質感。","slides_web":null},"pairs_with":["sc-transition-hidden-cut"],"pairs_hint":["紙張或毛筆類音效","紙質字卡類條目"],"pitfalls":["雜訊的 seed 一定要固定，否則每次算圖形狀不同","暈滿後不移除濾鏡，邊緣會一直有細微抖動，畫面停不下來","新畫面的縮放要在移除遮罩前剛好回到 1，否則會跳一下","沒有墨邊就只是圓形擦除；墨邊太寬太實又像燒出一個洞","不要和白閃、震動疊在同一個接縫"],"caution":["clip-path","svg-stroke"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/transition/print-texture-transitions.md；demos/transition/print-texture-transitions/"}],"verified":false},
  {"id":"sc-shot-transitions","name":"兩個鏡頭之間的三種接法","kind":"transition","media":["code-animation","live-footage","slides","web"],"use_when":["任何兩個鏡頭相接的地方：排完分鏡後逐個接縫挑一種","白閃：前後能量相近的頁面換頁；甩鏡：快節奏功能連打；穿窗：從總覽點進某一張卡的細節"],"avoid_when":["同一個接縫想疊兩種以上","穿窗：窗裡的新畫面和被點開的元素沒有關係","甩鏡：亮底介面又用多重曝光式的殘影（會偏色、出現一格格的回音）"],"viewer_sees":"白閃：前一鏡往前推，換頁的瞬間蓋過一層很短的白光。甩鏡：畫面停一下後整個橫向甩出去，中段快到糊成一片，下一景滑進來時急煞、再慢慢滑到定位。穿窗：畫面上一張卡先浮起、旁邊變暗，卡片放大成整個畫面的窗，窗裡的新場景同時由小長到滿，卡面很快淡掉，穿過去後畫面停住。","timing":{"seconds":[0.33,2.6],"ease":"白閃：兩側各約 0.17 秒，快起快收。甩鏡：一條連續的速度曲線，前三成時間走完七成路，後段指數衰減長尾（約 1.6 秒內），不要分段各套緩動。穿窗：cubic-bezier(0.7,0,0.3,1) 先慢後快，約 1.3 秒，之後 0.27 秒緩停。","beats":"白閃的峰值對剪點；甩鏡起甩對節拍或旁白換項的字，落定後要留時間讀內容；穿窗的預備（浮起）對旁白提到那張卡，穿完靜止 1 秒以上。轉場佔用的時間從前後鏡頭的長度裡扣，分鏡階段就標好。"},"how":{"code_animation":"白閃：全螢幕白層 fromTo opacity 0→1→0，各 0.17 秒，場景切換排在峰值。甩鏡：兩景並排在一個寬容器，補間容器 x；用 CustomEase 畫一條「極快起步、長尾」的曲線一次走完，甩動段依速度加水平方向的模糊（SVG feGaussianBlur 只設 x 方向，上限約 64px），落定歸零。穿窗：新景放在一個 clip-path 矩形窗裡，窗由卡片的位置與大小補間到全螢幕（1.33s），同一個進度驅動窗內新景 scale 0.42→1；卡面 opacity 在前約三成行程內淡完；窗內只做兩層視差，不加模糊。也可用 HyperShader 的 whip-pan、sdf-iris 類 shader 取代手寫。","live_footage":"白閃：ffmpeg xfade 的 fadewhite，duration 約 0.33。甩鏡：xfade 的 slideleft 或 smoothleft 約 0.4 秒，再對接縫前後各幾格加水平方向模糊（boxblur 只設寬度）；急煞長尾做不到。穿窗：對前一段做 zoompan 朝目標區域推進再接 xfade 的 zoomin，窗內新景同步生長做不到。","slides_web":"白閃：全螢幕白色偽元素 opacity 淡入淡出。甩鏡：兩頁並排，容器 transform: translateX，transition 約 700ms、曲線用急起長尾。穿窗：用 View Transitions API 或把卡片的 clip-path/transform 放大到全螢幕再換內容；簡報用「推入」與「縮放」類切換對應。"},"pairs_with":["sc-transition-hidden-cut","sc-transition-travel","sc-bottom-push-stack-wipe"],"pairs_hint":["揮動聲與短促撞擊音效"],"pitfalls":["一個接縫只用一種；甩鏡或穿窗途中再加白閃會像出錯","白閃只用來蓋硬切，不當裝飾光效","甩鏡的峰值速度不夠就糊不透，會看到換景；長尾太長又吃掉下一鏡的進場","穿窗的窗和窗內畫面必須用同一個進度驅動；穿完要真的停，視差一直飄會搶走閱讀","被放大的那張卡全程是特寫，素材解析度要夠","我們的多場景規則已要求每個接縫都有轉場，這張卡提供的是怎麼挑，不是要不要加"],"caution":["blur","clip-path"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/transition/shot-transitions.md；demos/transition/shot-transitions/"}],"verified":false},
  {"id":"sc-tear-streak-transitions","name":"橫條錯位抖動中瞬間換頁","kind":"transition","media":["code-animation","live-footage"],"use_when":["系統狀態瞬間跳變：上線、切換版本、出錯後恢復","高潮之前需要一次很兇的換頁，而且內容帶有數位故障的語意"],"avoid_when":["一般的說明段落或溫和調性","前後已經有甩鏡等高能量轉場擠在一起","想把畫面碎成方塊或磚塊（來源多次否決，會讀成畫面被破壞）"],"viewer_sees":"畫面先正常停留，有兩條細橫條輕輕錯位一下當預兆。接著整個畫面被切成十幾條不等高的橫條，各自左右大幅錯位抖動，帶著雙色的重影和幾條掃過的亮線。抖到最兇的那一格畫面內容換成新頁，再抖幾格後所有橫條歸位，回到乾淨的新畫面並停住。","timing":{"seconds":[0.5,0.8],"ease":"抖動幅度的包絡：0.1 秒內用 cubic ease-out 衝到滿幅，維持約 0.23 秒，再用線性 0.2 秒收掉。爆開要快，收掉用線性才乾脆。","beats":"撕裂前後各靜止 1.3 秒以上；預兆在撕裂前約 0.45 秒；換頁藏在滿幅抖動中（收尾前 0.2 秒）。換頁那一格對音樂重拍或旁白講到狀態改變的字。"},"how":{"code_animation":"把頁面複製成 16 條橫條：每條外層裁切、內層整頁用 y 對位，底下再墊一張完整頁防露底。用帶種子的雜湊函式（不用 Math.random）依「條號＋格號」算每條的 x 位移，幅度 ±70px，約兩成不動、三成滿幅。由代理物件的 onUpdate 每格更新，包絡如上。錯位大的條疊兩份單色剪影、各偏 ±12px。滿幅期間用 tl.set 把條內頁面換成新頁，同格把亮度拉到約 1.28、整體放大 1.6%，0.2 秒收回。歸位後把橫條、重影、濾鏡全部移除，只留新頁。 切成條的那幾份頁面副本只是轉場用的畫面：副本的外層加 data-layout-ignore（或字加 data-layout-allow-occlusion、條加 data-layout-allow-overflow），否則 check 把副本上被切掉、被蓋住的字當成錯誤。","live_footage":"把兩段素材在接縫處各取約 0.3 秒，用 ffmpeg 的 rgbashift 做色版錯位、搭配逐格改變的橫向位移（crop 成多條再 overlay，或用 displace 搭配橫條雜訊圖），接縫用硬切藏在最亂的那幾格；也可先用程式動畫算出橫條位移圖再 displace。","slides_web":null},"pairs_with":["sc-shot-transitions","sc-white-flash-logo-simplify-cut"],"pairs_hint":["短促的數位雜訊音效"],"pitfalls":["錯位幅度太小（十幾像素）看不出撕裂；每條都同幅度又像水波","硬切要藏在滿幅抖動裡，露在靜止格上就失去掩護","結束後濾鏡和橫條要真的移除，只把透明度設為零不算","每條都畫亮邊會變成橫線筆記本，只給錯位大的條","橫條頁要有不透明底；暗角與顆粒只在最上層畫一次，不能跟著橫條錯位","亮底畫面上重影要改用相乘混合才看得見"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/transition/tear-streak-transitions.md；demos/transition/tear-streak-transitions/"}],"verified":"2027-01-01","verified_how":["code_animation"],"verify_note":"2027-01-01 實跑：撕裂位移和描述一致（重影與亮線那兩層沒有做）。切成條的頁面副本會被 check 報 text_occluded、text_box_overflow；照補上的寫法標記後通過。"},
  {"id":"sc-transition-hidden-cut","name":"把剪點藏進遮擋撞擊或強光","kind":"transition","media":["code-animation","live-footage","slides"],"use_when":["遮擋：想讓換景完全看不出來，像同一個鏡頭一路拍下去","對撞：兩個對比的東西並列開場（新舊做法、兩個方案、前後對照）","漏光：章節之間想要比白閃柔、有方向、偏暖的過渡"],"avoid_when":["對撞：內容沒有兩方對比的關係","漏光：同一支片已經用過一次光效藏切","同一個接縫再疊其他轉場"],"viewer_sees":"遮擋：一塊貼近鏡頭、模糊的深色物體橫掃過畫面，蓋滿全畫面的那一格背景已經換掉，掃出去後是新畫面，整段內容還帶著同一個緩慢橫移。對撞：左右兩半帶斜邊的色塊從畫外加速對衝，撞上的那一格白閃、畫面震一下、中間蓋出一個章。漏光：一片暖色的光沿對角線慢慢爬滿畫面，舊畫面被沖淡，光最強時換成新畫面，光再快一點退掉。","timing":{"seconds":[0.33,2.4],"ease":"遮擋：cubic-bezier(0.3,0,0.7,1)，約 0.47 秒掃過。對撞：cubic ease-in，0.33 秒加速撞上，章用一次可見過衝的回彈。漏光：亮度用 t 平方慢慢爬 0.93 秒、峰值切、再 ease-out 收 1.4 秒；爬升要慢於收斂的起勢，否則像故障閃光。","beats":"三種的硬切都放在被蓋住或最亮的那一到三格。遮擋前給一個動作（例如按下按鈕），切後給結果。對撞的撞擊格對音樂重拍。漏光的峰值對旁白換章的停頓。"},"how":{"code_animation":"遮擋：一個比畫面寬很多的深色漸層塊（實心部分約 2600px、兩側各 340px 漸層軟邊），fromTo x 由右外到左外（0.47s）；算出實心完全蓋住畫面的時間點，在那裡用 tl.set 切換場景顯示。全段另對內容層做 x: 40→-40 的慢移貫穿切點。對撞：兩半用 clip-path polygon 切出約 78 度斜邊，各 fromTo x: ±1240→0（0.33s, power3.in）；撞擊格同時：白層 opacity 0.85→0（0.1s）、整體以遞減幅度抖動約 0.17 秒（位移寫成確定的數列）、圓章 fromTo scale 1.9→1（back.out）。漏光：三個拉長的徑向漸層橢圓用 screen 混合沿對角線移動，代理物件推光強；onUpdate 同步把舊畫面調亮、降對比、降飽和，峰值 tl.set 換場景。","live_footage":"遮擋：把一段算好的帶透明軟邊遮擋條影片 overlay 在兩段實拍上，硬切對在全遮的那一格。漏光：把漏光素材或算好的暖色光層用 blend=all_mode=screen 疊上，峰值處硬切，同時用 eq 把峰值前後的對比降下來；簡化版用 xfade 的 fadewhite。對撞：兩段各 crop 一半、用 overlay 加 expr 加速位移，撞擊格疊白層。","slides_web":"對撞可做成左右兩半 div 以 clip-path 斜切、transition 加速滑入後加一次短促抖動；遮擋與漏光在簡報裡用預先算好的影片疊層較實際。"},"pairs_with":["sc-shot-transitions","sc-print-texture-transitions","sc-page-turn-transitions"],"pairs_hint":["揮動聲","重擊音效"],"pitfalls":["遮擋物必須真的全遮至少一格；改了速度或寬度後要逐格確認切點沒有露邊","遮擋物上的明暗疊層要限制在實心區，否則軟邊上會出現硬邊","對撞的白閃、震動、蓋章要同一格起跑，差一格就散；震幅要大到看得出來","對撞畫面上的「對比」字樣與數字只能用腳本裡有的內容","漏光只疊不沖淡舊畫面會像貼紙；舊標題要跟著淡，否則切點會看到字突然換掉","漏光一支片只用一處，和白閃併用算兩次"],"caution":["clip-path","overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/transition/transition-hidden-cut.md；demos/transition/transition-hidden-cut/"}],"verified":false},
  {"id":"sc-transition-travel","name":"鑽進大標題的筆畫進入正文","kind":"transition","media":["code-animation"],"use_when":["章節標題接正文：想讓標題字卡同時當轉場","需要比一般章節字卡更高能量的開章"],"avoid_when":["標題裡沒有夠粗、位置接近畫面中線的筆畫可以當洞","同一個接縫還想加白閃或震動","標題字太多、字級不夠大"],"viewer_sees":"畫面是一塊深色蓋板，上面的巨大標題字是鏤空的，從字裡透出後面明亮的顏色。停一下後鏡頭微微後退再往其中一筆畫衝進去，越來越快，筆畫的洞撐滿整個畫面，蓋板帶著拖影淡掉，後面的頁面由模糊變清楚接管畫面，接著頁面上的數字和進度開始動。","timing":{"seconds":[1.7,5.0],"ease":"推進是指數放大（倍率隨進度成指數），進度曲線 cubic-bezier(0.6,0,0.85,0.5) 慢起陡收：慢的那段讓觀眾看到洞裡有東西。推進前有約 0.27 秒、2% 的後退當預備。","beats":"標題停留約 0.9 秒讓人讀、預備 0.27 秒、主推 1.73 秒、接管後頁面動作與靜止約 2 秒。開始衝的那一格對旁白念完標題。"},"how":{"code_animation":"蓋板用 SVG mask（白底黑字、最粗字重）挖出字形，蓋在新頁上。transform-origin 對準要鑽的那一筆畫中心（算一格出來量）。用代理物件 u: 0→1（1.73s, CustomEase 0.6,0,0.85,0.5），onUpdate 設蓋板 scale = 30 的 u 次方。倍率 14 到 26 之間把蓋板 opacity 1→0。新頁同時 scale 1→1.08 並微幅橫移。標題停留期間新頁的文字與卡片先隱藏，只留顏色與光；主推中段再用 opacity 淡入（需要失焦感時把 blur 值除以當下倍率）。接管瞬間新頁亮度抬 12% 再回落。","live_footage":null,"slides_web":"網頁可用同樣的 SVG mask，以捲動進度驅動 scale 做出「捲進標題」的效果；簡報不適用。"},"pairs_with":["sc-shot-transitions","sc-circle-match-iris"],"pairs_hint":["低頻上升音效","紙質字卡類條目"],"pitfalls":["錨點放在字的空腔而不是筆畫上，推到底撐滿的是蓋板不是洞","錨點要從算出來的畫面量，換字型或換字都會跑掉；筆畫離中線太遠時洞會偏一邊，另一側蓋板遲遲不退","洞裡若看得到可讀的字，會和標題互搶；洞裡有深色塊時那幾個字會被看成實心字","新頁最後會放大到 1.08，四周約 4% 會被裁掉，版面與安全區要照放大後留","標題字用腳本裡的章節名，不為了有合適筆畫而改字"],"caution":["blur","layout-size"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/transition/transition-travel.md；demos/transition/transition-travel/"}],"verified":false},
  {"id":"sc-white-flash-logo-simplify-cut","name":"華麗字標一閃變成乾淨定版","kind":"transition","media":["code-animation","live-footage"],"use_when":["品牌或主題段落的收束：前面是華麗的演出，要切到正式、乾淨的定版畫面","情緒要從炫技轉到正式宣告的那一拍"],"avoid_when":["前面沒有鋪陳、直接就閃","沒有音效可以配（無聲白閃像掉格）","下一鏡是暗場又沒有另外安排銜接"],"viewer_sees":"有質感、帶流動光澤的字標靜靜停著，一道斜光掃過一次。字標越來越亮，中心拉出一道橫向光芒，接著白光從字的中心炸開吃掉整個畫面，全白停一瞬。白光退去時，同一個位置、同樣大小已經是扁平單色的字標，下方的短線和小字陸續出現，最後靜止。","timing":{"seconds":[1.4,4.0],"ease":"蓄力越來越快（ease-in）；衝白用二次 ease-in，0.2 秒內從中心撐滿；回落用 quint ease-out，先快後慢，像眼睛適應強光。","beats":"演出 1.1 秒、蓄力 0.4 秒、衝白 0.2 秒、全白 0.13 秒、回落 0.73 秒、鎖定與靜止約 1.5 秒。全白那一格對音樂重拍或重擊音效；小字在回落後才逐一出現。"},"how":{"code_animation":"兩個版本的字標同字級、同中心疊放。時間軸：華麗版先做一次高光掃過（高光用 background-clip: text 裁在字形內）→ 用 CSS 變數把亮度由 1 推到 1.7（0.4s, power2.in），同時一條橫向光條 scaleX 0→1 → 全螢幕徑向白層 fromTo scale 小→蓋滿（0.2s, power2.in）→ 全白期間用 tl.set 換到扁平版與亮底場景 → 白層 opacity 1→0（0.73s, power4.out），扁平字標同時 scale 1.03→1（不另外淡入）。之後短線 scaleX 由中間展開、小字逐詞 fromTo 升起。","live_footage":"接縫用 ffmpeg xfade 的 fadewhite（約 0.5 秒）連接「華麗版」與「定版」兩段，前段結尾用 eq 的 brightness 做 0.4 秒漸亮當蓄力；白光從字心炸開的方向性做不到。","slides_web":null},"pairs_with":["sc-card-flock-tumble"],"pairs_hint":["明亮的重擊或上揚揮動音效","片尾定版類條目"],"pitfalls":["換場要發生在全白那一格；白層太早退會同時看到兩個場景","兩個版本的位置或字級不同，就像換了一個東西而不是同一個字標變乾淨","扁平版若另外做淡入，會和白光回落疊成兩次揭示","砍掉蓄力，白閃沒有預兆會像掉格；整屏均勻淡白像普通的軟切","高光要裁在字形內，蓋在字上的光斑會溢成一片白霧","一定要配音效；字標的顏色與質感照個人風格與品牌規範，條目只管怎麼閃、怎麼接"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/transition/white-flash-logo-simplify-cut.md；demos/transition/white-flash-logo-simplify-cut/"}],"verified":false},
  {"id":"sc-wipe-transitions","name":"百葉窗一葉葉翻過去換頁","kind":"transition","media":["code-animation","live-footage","slides","web"],"use_when":["兩頁之間沒有可以借用的畫面元素，需要一個哪裡都能用的中性換頁","橫向閱讀、翻頁語意的內容"],"avoid_when":["同一支片已經用了兩次幾何擦除","前後兩頁顏色很接近（翻起來只看得到暗縫）","節奏很快、需要一拍換完的地方"],"viewer_sees":"畫面被分成十二條直條，從一側開始一條接一條繞自己的中軸翻面，翻到側面時看得到後面的暗槽和葉緣的亮線，翻過去後露出新頁的那一條，每條略微轉過頭再彈回。整波由左到右越翻越快，全部翻完後新頁是一張完整平面並停住。","timing":{"seconds":[1.9,4.4],"ease":"每一條用帶約 5 度過衝的回彈（來源是 damping 13、stiffness 75 的彈簧，約 0.43 秒到位；我們用 back.out(1.2) 左右）。各條起跑間隔由約 0.11 秒縮到 0.07 秒，越後面越密。","beats":"前頁靜止 0.7 秒以上、擦除約 1.9 秒、之後靜止 1.3 秒以上。第一條起翻對旁白換段。"},"how":{"code_animation":"把畫面切成 12 條等寬容器，每條 preserve-3d、雙面：正面是舊頁對應的切片、背面預轉 180 度放新頁切片，兩面都 backface-visibility: hidden；外層共用 perspective 約 1900px，後方墊深色底。每條 fromTo rotationY 0→180（約 0.6s, back.out(1.2)），起跑時間照「0.8 秒＋0.93 秒×(i/11) 的 0.78 次方」排。用 onUpdate 依角度把轉離光源的面壓暗、葉緣亮線隨角度變亮。最後一條落定後，在下一個時間點把全部 3D 直條移除，換成平面的新頁。也可直接用 registry 的 transitions 擦除類 block 或 shader 取代。","live_footage":"ffmpeg xfade 沒有 3D 翻面，可用 vertopen、hlslice、hrslice 這類條狀擦除近似（duration 約 0.8 到 1 秒）；沒有翻面的受光與暗槽，邊界較平。","slides_web":"12 個直條 div 各自 rotateY，transition-delay 依序遞增，約 430ms；簡報可用「百葉窗」切換（沒有 3D 受光）。"},"pairs_with":["sc-bottom-push-stack-wipe","sc-card-flip-reveal"],"pairs_hint":["連續輕拍的翻頁音效"],"pitfalls":["擦除邊界一定要有亮線或明暗，否則就是投影片內建轉場的觀感","要等最後一條完全落定才移除 3D 層，早一格就會看到直條跳位","3D 層裡的字比平面糊，所以翻完要換回平面頁","同時在轉的要有四五條才像一波；間隔太大像一條一條各翻各的","暗角與顆粒只在最外層畫一次，畫進每頁會在葉縫露餡","版面欄寬最好和條寬對得上；幾何擦除一支片最多兩次"],"caution":["3d","overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"references/shots/transition/wipe-transitions.md；demos/transition/wipe-transitions/"}],"verified":false},
  {"id":"sc-aurora-bloom-bg-flip","name":"極光升起後底色翻黑","kind":"transition","media":["code-animation","slides","web"],"use_when":["故事在這一句轉折（以前怎樣，現在不一樣了）","要從鋪陳拉到全片重音的那一拍","淺色段落要換到深色段落"],"avoid_when":["全片已經有別的重音轉場，這裡再翻一次會稀釋","前後兩句其實是同一個意思，沒有轉折","專案配色不能接受一段近黑底"],"viewer_sees":"淺灰底上，一大團柔焦的光從畫面底部慢慢升起、微微放大，第一句話停在畫面上。接著第一句逐詞糊掉消失，整個底色在約三分之一秒內壓到近黑，光團變成暗暗的餘暉。空了半秒多沒有字，第二句才逐詞由糊變清楚，落定後轉成白色。","timing":{"seconds":[4.5,5.5],"ease":"光升起用 power2.out（慢慢到位）；翻黑用 power1.inOut 且只給 0.36 秒，拉長到 1 秒就變成普通漸變；舊句消失用 power1.in（加速被吞掉），新句進場用 power4.out。","beats":"以 5.2 秒為例：光升起 0.2–2.9 秒，舊句 2.1 秒起逐詞消失，2.96–3.33 秒翻黑，3.64 秒新句才開始，4.7 秒定稿後靜止 0.5 秒。翻黑那一下對旁白的轉折詞或音樂重拍。"},"how":{"code_animation":"1. 底層放兩張滿版色塊（淺灰、近黑但不是純黑），翻黑＝上層近黑色塊 opacity 0→1，0.36 秒。2. 光團用三層預先模糊（約 60px）的大橢圓：主色層寬 90% 高 85%、暖色核心、白色融邊；整組 y 由 32% 升到 −6%、scale 1→1.25。3. 暖色核心另外左右慢漂 ±8%。4. 翻黑時光團 opacity 1→0.4，白色融邊層同時收到 0。5. 舊句逐詞間隔 0.21 秒、各 0.52 秒淡出；新句逐詞間隔 0.26 秒、各 0.57 秒淡入，兩句中間留約 0.6 秒沒有字。","live_footage":"可當兩段實拍之間的字卡過場：先用程式動畫做成一段影片，再用既有的轉場工具接進去；直接在實拍上做不適合。","slides_web":"簡報：兩頁同版位，前頁淺底、後頁深底，換頁用 0.3–0.4 秒淡化，文字用出現動畫延後 0.6 秒。網頁同程式動畫做法。"},"pairs_with":[],"pairs_hint":["低頻的 whoosh 或悶的重音","翻黑後接深色段落的內容"],"pitfalls":["翻黑時間拉長就失去重音","兩句交叉淡化會糊在一起，中間一定要空","白色融邊層只在淺底成立，翻黑時不收掉會留一團灰霧","光團模糊太小會看出是圓球；光的顏色與第二句字色要整組一起換，顏色由個人風格設定決定","模糊消失與模糊進場在我們的做法裡用預先模糊的副本做 opacity 交叉，不直接補間 filter"],"caution":["blur"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"aurora-bloom-bg-flip（references/shots/effects/aurora-bloom-bg-flip.md；demos/effects/aurora-bloom-bg-flip/）"}],"aliases":["aurora-bloom-bg-flip"],"verified":false},
  {"id":"cm-polygon-wipe","name":"斜角色塊合上再打開換場","kind":"transition","media":["code-animation","live-footage","slides"],"use_when":["兩個段落之間要插一張短字卡","想要一個清楚的剪接邊界，而不是柔和的淡化"],"avoid_when":["前後兩段是同一件事的延續（硬切或淡化就好）","全片已經有另一種主要轉場性格"],"viewer_sees":"兩片大斜角色塊從左上和右下對角衝進來，把畫面蓋住；蓋滿的瞬間換內容，色塊立刻朝原方向退開，露出中間的短標題（蓋章式落下）。停兩秒多，同樣再蓋一次、打開，進入下一段。","timing":{"seconds":[0.5,0.7],"ease":"蓋上 power3.in 0.28 秒、打開 power4.out 0.30–0.32 秒：加速蓋住、減速打開，中間不留停頓","beats":"蓋滿的那一格對在音樂拍點或旁白換氣處"},"how":{"code_animation":"兩片全幅多邊形（clip-path 做斜邊）初始在 ±105%。tl.fromTo(a,{xPercent:-105,yPercent:-105},{duration:0.28,ease:'power3.in',xPercent:0,yPercent:0},T)；b 反向同時。T+0.28 切換場景可見性（用 autoAlpha，時間 ≥0.05）；T+0.30 兩片 tl.to 回 ±105%，0.30 秒 power4.out。","live_footage":"把色塊動畫算成透明片段，overlay 在兩段實拍的接點上，蓋滿那一格就是剪接點；或直接用 xfade 的 diagtl／diagbr 近似。","slides_web":"簡報換頁：全幅色塊用 CSS transform 進出，總長 0.6 秒。"},"pairs_with":["cm-chapter-stamp-title"],"pairs_hint":["呼嘯短音效（whoosh）"],"pitfalls":["色塊顏色照個人風格設定，不由這條決定","蓋滿到打開之間不要超過兩格，否則像卡住"],"caution":["clip-path"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-transition-polygon-wipe（Polygon Scene Wipe）"}],"verified":"2026-12-30","verified_how":["code_animation"],"verify_note":"蓋滿的狀態只有 0.02 秒，每秒 30 格時剛好落在一格上；格率更低時把切換點到打開之間拉到一格以上。"},
  {"id":"papercut-world-stays-pieces-swap","name":"背景不動只換上面的東西","kind":"transition","media":["code-animation","slides"],"use_when":["連續幾段都在同一個場景裡講不同的事","想換話題但不想讓觀眾覺得換了地方"],"avoid_when":["下一段在完全不同的場景","兩段的物件其實一樣（那就不必換）"],"viewer_sees":"山丘、天空和雲完全不動。這一段的物件、標題和卡片在最後 0.4 秒各自縮小消失，下一段的物件接著一件件登場。要留到下一段的物件原地不動。","timing":{"seconds":[0.34,0.5],"ease":"消失用 back.in 0.34 秒（先微微脹一下再縮沒）；新物件照登場方式進來","beats":"消失開始對旁白一句話的結尾；新物件對下一句的開頭"},"how":{"code_animation":"背景層放在兩段共用的 clip 裡（或兩段用完全相同的背景與雲的位置）。上一段的物件 tl.to(p,{duration:0.34,ease:'back.in(1.7)',scale:0},段尾-0.4)；要留下的物件不加這個 tween，並在下一段不重做進場。下一段物件從段首後 0.4 秒開始照 papercut-prop-entrances 登場。","live_footage":null,"slides_web":"簡報：連續幾頁用同一張背景，只換前景物件，換頁不加轉場，看起來就是背景不動。"},"pairs_with":["papercut-prop-entrances","papercut-torn-edge-wipe"],"pitfalls":["A 模式規定「只有最後一格可以有退場」；這條在 A 模式裡要把兩段做在同一格內，才不算違規","兩段的雲和山丘位置要完全相同，差一點就會跳"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-paper-cutout-story-video（world 場景的 exit: swap、keep）"}],"verified":false},
  {"id":"papercut-torn-edge-wipe","name":"一條撕紙邊掃過換場","kind":"transition","media":["code-animation","live-footage","slides"],"use_when":["手作風格的片子換段落","從「場景」切到「說明字卡」這種性質不同的畫面"],"avoid_when":["冷靜的資訊片","全片已有另一種主要轉場"],"viewer_sees":"新畫面由右往左蓋過來，交界不是直線，而是一條不規則的白色撕紙邊跟著移動，0.75 秒掃完。另外兩種搭配的換場：0.5 秒交叉淡化，或 0.6 秒的整頁橫推（推的途中兩頁都略糊）。","timing":{"seconds":[0.5,0.75],"ease":"ease in-out；撕紙 0.75 秒、橫推 0.6 秒、淡化 0.5 秒","beats":"掃過的中點對旁白換句或音樂換段"},"how":{"code_animation":"新場景 clipPath inset(0 0 0 X px)，X 由畫面寬＋60 補間到 0（0.75 秒，power2.inOut）；一條直立的撕紙邊 SVG（邊緣用帶種子的雜訊畫）用同一個代理值算 x，貼在交界上。橫推：兩個場景各 x 位移一個畫面寬，中段加最多 10 px 的模糊（可省）。","live_footage":"ffmpeg xfade 用 wipeleft（0.75 秒）近似，撕紙邊另算成透明片段 overlay 在接點上；橫推用 xfade 的 slideleft。","slides_web":"簡報換頁：下一頁用 clip-path inset 的 transition 0.75s 由右往左揭開。"},"pairs_with":["papercut-world-stays-pieces-swap","cm-polygon-wipe"],"pairs_hint":["撕紙音效"],"pitfalls":["撕紙邊和揭示邊界用同一個值驅動","一支片主要用一種換場，其他當對比點"],"caution":["blur","clip-path"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-paper-cutout-story-video（場景的 transition: cut／fade／push／wipe）"}],"verified":false},
  {"id":"pattern-page-forward","name":"往前換頁的推移","kind":"transition","media":["code-animation","slides","web"],"use_when":["示範介面換頁；簡報或網站往下一步"],"avoid_when":["影片的主題大轉折（用有起因的轉場）"],"viewer_sees":"目前的頁面往左滑走變淡，新頁面晚一點從右邊進來，兩頁共有的元素直接變形過去；新頁的主視覺先放大到位，內容再依序出現。","timing":{"seconds":[0.4,0.6],"ease":"舊頁加速、新頁減速、共用元素兩端緩","beats":"換頁對在旁白的「接下來」"},"how":{"code_animation":"舊頁 tl.to x:-80、opacity 0（0.3 秒 power3.in）；新頁在 +0.1 秒 fromTo x:80→0（0.4 秒 power3.out）；共用元素用同一個節點補間位置與大小 0.4 秒；之後內容 stagger 0.05 秒。返回時方向相反。","live_footage":"ffmpeg xfade=slideleft:duration=0.4（返回用 slideright）。","slides_web":"CSS：兩頁各自 transition；瀏覽器支援時用 View Transitions；簡報用「推入」。"},"pairs_with":["pr-exit-entry-continuity","pr-direction-has-meaning"],"pitfalls":["前進與返回同方向","兩頁同時全速移動，看不清"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"our_rule":"hyperframes/references/motion.md:36-50（另一組有起因的轉場）","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/entrance-exit.md〈Page Transition (Forward)〉、patterns/multi-element.md〈Page Transition〉"}],"verified":"2026-12-30","verified_how":["live_footage"]}
 ]
}
AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_TRANSITION_JSON_47830ECDB3

# motion-craft/assets/catalog/ui-demo.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/ui-demo.json")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/ui-demo.json" <<'AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_UI_DEMO_JSON_73262672B7'
{
 "kind": "ui-demo",
 "count": 55,
 "entries": [
  {"id":"sc-document-typewriter-reveal","name":"整頁文件自己寫出來","kind":"ui-demo","media":["code-animation"],"use_when":["要展示文件、報告、筆記這類功能，重點是「內容是真的、正在產生」","全片資訊量最高的一拍，需要讓觀眾讀到字","要表現持續產出（側欄的歷史條目一條條落下）"],"avoid_when":["手上沒有排得完整的真實文件畫面","文件內容含真實客戶或成員姓名、個資","節奏很快的段落（這一鏡要放穩）"],"viewer_sees":"暗場裡浮著一扇文件視窗，鏡頭先斜斜貼近標題。內容一塊一塊由左到右被寫出來，前緣有一根游標帶著走，人名寫完後才長出強調底色。接著左右側欄由上而下露出，歷史條目一條條輕彈落進側欄，鏡頭同時一路退到看見整扇視窗，最後上移讓出底部給一行標語。","timing":{"seconds":[4.5,5.5],"ease":"每塊的擦出用對稱的 inOut（約 0.4,0,0.6,1）；條目落下用帶輕微過衝的減速（約 0.2,1.15,0.3,1）；鏡頭用平滑的單調曲線，不能有速度斷點","beats":"開寫前游標在標題起點閃約 0.27 秒；內容兩塊一組，每組間隔約 0.15 秒、每塊擦 0.3 秒，約 1.9 秒寫完；左欄約 1.8 秒、右欄約 2.07 秒起，各 0.33 秒；歷史條目從約 2.2 秒起每 0.17 秒一條、每條 0.3 秒；鏡頭 0 秒放大約 1.42 倍並側轉、約 2.1 秒退到全窗、約 3.5 秒上移；先算「塊數 × 間隔」有沒有超過預算再動手"},"how":{"code_animation":"文件用真的 HTML 排版當底。每個內容塊上蓋一塊和紙面同色的遮片，transform-origin 設右側，tl.fromTo(遮片, {scaleX:1}, {duration:0.3, ease:'power1.inOut', scaleX:0}, 8/30 + 組序×0.147)；遮片要比文字量到的寬度多蓋一點（粗體標題、清單圓點都會漏）。游標只有一根，跟著目前這一塊的前緣走，寫完 0.07 秒內淡掉。人名底色在該塊擦完後 0.13 秒才用 scaleX 長出來。側欄用同色補片由上往下收（scaleY）。歷史條目 fromTo y:−48 到 0、0.3 秒、back.out(1.2)、stagger 0.17。鏡頭放在視窗外層：scale 1.42→0.86→0.74 加 rotationY −18° 回正，用一條時間軸分段、ease 選 sine.inOut。","live_footage":null,"slides_web":"網頁可用同樣的遮片 scaleX 做捲動觸發的逐段揭示；簡報不適用（塊數太多）。"},"pairs_with":["sc-paper-title-card"],"pairs_hint":["鍵盤聲（長度和書寫段一樣長）","條目落下的短促 pop，音量逐條遞減"],"pitfalls":["原始碼在 demos/ui-entrance/document-typewriter-reveal/，卡片說明放在 typography 但歸類標籤是 ui-entrance，可能和另一位整理員的 ui-entrance 範圍重複，合併時擇一","同時出現兩根游標就穿幫","文件要是出版等級的真排版、字鋪滿、側欄完整入鏡；敷衍的假文件會讓整鏡重做","畫面上的文件內容也算畫面上的字：用腳本或專案真有的內容，不放真實人名","鏡頭開場貼太近（超過約 1.6 倍）只看到紙面，看不出是一扇視窗","強調底色和文字同時出現會像貼圖，要晚於寫入","聲音只走既有音效工具，鍵盤聲長度要和書寫段對齊"],"caution":["3d","overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"document-typewriter-reveal｜references/shots/typography/document-typewriter-reveal.md；demos/ui-entrance/document-typewriter-reveal/"}],"verified":false},
  {"id":"sc-brand-frame-snap","name":"粗色框包住畫面再瞬間換色","kind":"ui-demo","media":["code-animation","live-footage","slides"],"use_when":["產品有兩個模式或全片分兩大章，要用顏色讓觀眾一眼知道現在在哪一段","螢幕錄影直接鋪滿很單調，想要有一層包裝","切換模式的那一刻要有換檔的感覺"],"avoid_when":["全片會切換超過兩次（會像霓虹燈）","兩個顏色明度接近、色相相鄰，翻了等於沒翻","換的是介面本身的主題色（那是主題切換，不是章節切換）"],"viewer_sees":"畫面四周先長出一圈很粗的純色框，接著產品視窗從下方帶著前傾角度落進框裡坐穩。停一拍後游標滑到模式開關按下，放開的那一格整圈框直接變成另一個顏色、視窗內的版面同一格換成另一個模式、角落的章節字也同時換，伴隨極短的白閃和框的輕微彈動。","timing":{"seconds":[4.0,5.0],"ease":"框長出用急停緩出（power3.out，0.63 秒）；視窗落位用彈簧感（back.out 或 elastic 輕量）；換色不用緩動，直接硬切。","beats":"框先出現，視窗晚 0.33 秒才開始落；落定後至少等 1 秒再換色（示範在 2.8 秒）。換色那一格對旁白講到新模式名稱的字，或音樂重拍。"},"how":{"code_animation":"1. 框用四條實心色帶（每條兩份顏色疊著），厚度 60px（1080p），用 scaleY／scaleX 由 0 長到 1，0.63 秒。2. 視窗 fromTo：y 660→0、rotationX 18→0、scale 0.88→1，位置 0.33 秒。3. 換色＝同一個時間點把第二色色帶、第二種版面、第二組角標的 opacity 由 0 切到 1（duration 0.001），三者必須同一個位置參數。4. 同點疊 0.1 秒白閃（opacity 0.6 階梯降到 0）、色帶 scale 小幅彈一下、內容 scale 0.99→1。5. 換色點放在 0.05 秒以後，不放在第 0 秒。","live_footage":"螢幕錄影縮小後疊在純色底上（ffmpeg scale＋pad 或 overlay），兩段不同底色在同一個剪點硬切；剪點同時換角標圖層。不要用 xfade 淡化換色。","slides_web":"簡報：母片加粗色邊框，章節一種顏色，換章直接換頁不加轉場。"},"pairs_with":[],"pairs_hint":["乾脆的機械 click 或換檔聲（和換色同一格）","theme-switch-moves（分工：那一條換介面本身）"],"pitfalls":["框、版面、角標只要錯開 0.07 秒，換檔就散成三個小動畫","視窗還沒坐穩就換色，觀眾還沒記住第一個顏色代表什麼","框色段落裡出現另一個章節色的主要介面元素，顏色編碼就失效","內容先到、框後包，讀起來像補救；框一定先立","角標文字只能用腳本裡有的章節或模式名稱；顏色照個人風格設定挑兩個對比夠的"],"caution":["3d"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"brand-frame-snap（references/shots/effects/brand-frame-snap.md；demos/effects/brand-frame-snap/）"}],"aliases":["brand-frame-snap"],"verified":false},
  {"id":"sc-fui-hud-moves","name":"四角準星飛來鎖住目標","kind":"ui-demo","media":["code-animation","live-footage","slides"],"use_when":["畫面還在動，但要觀眾看某一個位置（取代箭頭或紅圈）","旁白點名某個數字或某個按鈕的那一刻"],"avoid_when":["同一支片已經用了兩次（再用像軍事範本）","要停下畫面慢慢標註說明（改用定格標註）","目標很小又貼著其他元素，四角框會壓到旁邊"],"viewer_sees":"四個 L 形角標組成一個比目標大很多的框，從畫面外衝進來罩住目標，接著往內收、收過頭一點再彈回剛好貼住四角。貼住的那一格目標閃亮一下，旁邊同時彈出一枚標籤。","timing":{"seconds":[2.0,3.0],"ease":"飛入用 power3.out（0.33 秒）；收縮要有過頭再回的感覺（2.2 倍收到 0.94 倍再回 1），沒有過頭就沒有「喀」一下；標籤用 back.out(1.8)。","beats":"示範 3 秒：0.47 秒起飛、0.8 秒大框到位、0.67 秒開始收（和飛入尾段重疊 0.13 秒）、1.33 秒收過頭、1.53 秒咬合，標籤 1.6–1.93 秒彈出，之後靜止至少 1 秒。咬合那一格對旁白的關鍵詞或音效重拍。"},"how":{"code_animation":"1. 四個 L 角放在一個以目標中心為原點的群組，臂長約 58px、線寬 5px，離目標留 16px。2. 群組 fromTo x 由畫面外（至少 1000px）到 0，0.33 秒 power3.out，前 0.1 秒 opacity 0→1。3. 群組 scale 2.2→0.94（0.67 秒）再 0.94→1（0.2 秒），讓四角對目標四角；線寬會跟著縮放，可在內層反向補償或接受。4. 咬合點：目標上方白色罩層 opacity 0→0.55（0.1 秒）再降到 0.28 停住。5. 標籤 scale 0.6→1、opacity 0→1，0.33 秒 back.out(1.8)，比咬合晚 0.07 秒。","live_footage":"先把準星動畫做成透明底影片或圖序，用 overlay 疊在實拍上，位置對準目標；目標在畫面裡移動時要做追蹤，沒有追蹤就只用在鎖定鏡頭。","slides_web":"簡報：四個 L 形圖形群組，用「縮放」進入動畫，目標加一個閃爍強調；做不出過頭回彈就縮短到 0.3 秒。"},"pairs_with":["sc-scan-bracket-sweep"],"pairs_hint":["機械感的 click 音效（咬合那一格）","定格標註類條目（分工：那邊停畫面，這邊不停）"],"pitfalls":["飛入行程太短，讀起來只是角標出現，不是撲過來","目標閃亮和標籤錯開就散了","兩次鎖定的目標要不同","標籤文字只用腳本或旁白裡有的詞","卡片說明寫飛入 10 格，原始碼是第 14 到 24 格，一致；總長以原始碼 90 格為準"],"caution":["overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"fui-hud-moves（references/shots/effects/fui-hud-moves.md；demos/effects/fui-hud-moves/）"}],"aliases":["fui-hud-moves"],"verified":false},
  {"id":"sc-icon-performance-moves","name":"圖示越跳越高求關注","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["要引出一個新功能，先讓它的圖示自己吸引注意","旁白在賣關子，下一句才揭曉內容"],"avoid_when":["圖示在畫面裡很小（表演的東西要佔半個畫面高的三分之一以上）","產品調性嚴肅，不適合擬人的動作","要用 emoji 當圖示（不用 emoji，用產品自己的圖示或向量圖）"],"viewer_sees":"一排圖示中，其中一個原地連跳四次，一次比一次高，每次落地都被壓扁一下、腳邊濺出一圈漣漪。旁邊的圖示漸漸變糊變淡，跳最高那一下鏡頭往它推近一點。落定後它身上亮起角標，上方彈開一塊功能面板。","timing":{"seconds":[4.5,5.5],"ease":"上升用 power2.out、下落用 power2.in（拋物線）；每跳的滯空時間跟高度的平方根成正比；面板展開用彈簧感的 back.out。","beats":"四跳滯空 0.47／0.6／0.73／0.87 秒，高度是圖示高的 0.35／0.6／0.85／1.2 倍；落地壓扁維持 0.07 秒；鏡頭在 2.4–3 秒推近 8%。面板彈出對旁白講出功能名稱的那個字。"},"how":{"code_animation":"1. 圖示高 360–400px，放在一個以底邊為 transformOrigin 的容器。2. 每一跳兩段 tween：y 0→−高度（power2.out，半個滯空）再回 0（power2.in）。3. 落地接 0.07 秒 scaleX 放大、scaleY 縮小（壓扁量 0.1 逐跳加到 0.2，末跳寬 1.2 高 0.8），再回 1；空中可微拉長。4. 漣漪：橢圓圈 scale 0.4→1.6、opacity 0.6→0，0.4 秒。5. 鄰居圖示疊一份預先模糊的副本，1–3.2 秒把清楚版 opacity 降下、模糊版升上。6. 外層舞台 scale 1→1.08（2.4–3 秒）。7. 先算像素：末跳最高點加上推近後仍要在畫面內。","live_footage":null,"slides_web":"簡報：用「彈跳」強調動畫重複三到四次難以遞增，建議改成一次較大的彈跳加面板出現；網頁同程式動畫。"},"pairs_with":[],"pairs_hint":["音調逐次升高的落地短音","面板彈出的輕提示音","type-and-filter 或其他功能展示條目接在面板之後"],"pitfalls":["四跳一樣高會讀成載入中","滯空時間不隨高度變，看起來像失重","沒有落地壓扁就沒有重量","最高那一跳容易頂出畫面，要先算","面板上的字只用腳本裡有的功能名稱"],"caution":["blur"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"icon-performance-moves（references/shots/effects/icon-performance-moves.md；demos/effects/icon-performance-moves/，一式：AttentionBounce）"}],"aliases":["icon-performance-moves"],"verified":false},
  {"id":"sc-scan-bracket-sweep","name":"文件被光帶來回掃描","kind":"ui-demo","media":["code-animation","live-footage","slides","web"],"use_when":["旁白在講系統正在解析、檢查或讀取這份文件","上傳之後、結果出來之前的中間過程","要讓觀眾知道現在被處理的是哪一份東西"],"avoid_when":["文件本身同時還要有別的動作（一動就分不清是被檢查還是在載入）","這一段不到 3 秒（掃不完五趟）"],"viewer_sees":"文件小幅彈到畫面中央，四個角落依序落下 L 形括號把它框住。一條細光帶帶著漸淡的尾巴從上掃到下、再從下掃到上，來回五趟，每趟到頭停一下；光經過的那一行微微變亮。文件從頭到尾不動。","timing":{"seconds":[4.0,5.0],"ease":"文件彈入 power3.out；括號用小過衝的 back.out；每一趟掃描用 sine.inOut（兩頭慢中間快），整體趟與趟之間等分。","beats":"5 秒：0–0.55 秒文件到位（scale 0.86→1，透明度更早到滿），括號每個隔 0.11 秒、各 0.28 秒；掃描 0.85–4.75 秒分五趟，每趟末尾 12% 時間停住。旁白講完「正在分析」時剛好掃完。"},"how":{"code_animation":"1. 文件 fromTo scale 0.86→1（0.55 秒）、opacity 0→1（0.18 秒）。2. 四個 L 括號（臂長約為文件短邊的五分之一、不超過四分之一）沿對角從外側 8px 收進來，stagger 0.11。3. 在文件上疊一個同圓角、overflow hidden 的容器，裡面放光帶（細亮芯＋上下柔光＋一側漸淡尾巴）。4. 光帶 y 在容器頂與底之間來回，每趟 0.69 秒 sine.inOut 加 0.09 秒停頓，共五趟（寫成明確的五段，不用無限重複）。5. 尾巴做兩份（朝上與朝下），依方向切換 opacity，並用 scaleY 跟速度伸縮，到頭縮到 0。","live_footage":"文件的靜態畫面上疊一條光帶圖層，用 overlay 的 y 運算式做來回；或先用程式動畫做成透明底影片再疊。","slides_web":"簡報：細長漸層矩形加上下移動路徑動畫，重複並自動反向；四角括號用出現動畫依序進場。"},"pairs_with":["sc-fui-hud-moves"],"pairs_hint":["scanline-annotate-focus（掃完接著標出結果）","低調的掃描嗡聲"],"pitfalls":["光帶漏到文件外就變成掃整個畫面","尾巴跑到前進方向的前面會很怪，換向時位置與漸層方向要一起翻","光帶太粗（超過 4px）像遮罩邊緣；尾巴用灰黑色像髒污","去掉每趟末尾的停頓就變成等速擺動","四個括號同時出現像靜態邊框"],"caution":["loop"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"scan-bracket-sweep（references/shots/effects/scan-bracket-sweep.md；demos/effects/scan-bracket-sweep/）"}],"aliases":["scan-bracket-sweep"],"verified":false},
  {"id":"sc-scanline-annotate-focus","name":"掃描線經過就框住並命名","kind":"ui-demo","media":["code-animation","live-footage","web"],"use_when":["旁白在講系統讀懂了你的頁面、品牌或文件裡有哪些東西","要拆解一張既有畫面的組成（標誌、標題、按鈕、色票）","要依序點名同一張畫面上的四到六個區塊"],"avoid_when":["畫面還不存在、要從空白長出來（用掃描線組裝那一條）","要標的區塊超過六七個（標籤會打不完、擠在一起）","標籤要寫的詞不在腳本裡"],"viewer_sees":"一張完整的頁面上，一條掃描線從頂端等速往下走。它越過哪個區塊的下緣，那個區塊就被四個角標從外面收攏框住、過頭一點再回正，框內閃一下，接著旁邊貼出一枚標籤、字一個一個打出來。上方的狀態列同步數著已找到幾項，全部掃完後換成完成字樣，畫面停住。","timing":{"seconds":[4.5,5.5],"ease":"掃描線不加緩動（加了像有人在拖進度條）；角標收攏用有一次過衝的彈簧感（back.out(1.6) 左右）；標籤上浮用一般緩出。","beats":"5 秒：掃描線 0.2–2.67 秒走完；每個區塊的觸發時間＝線越過它下緣的時間，相鄰觸發至少隔 0.13 秒；框內閃 0.1 秒亮、0.4 秒退；標籤比觸發晚 0.17 秒，約每秒 66 個字元打出；最後 2 秒靜止。旁白逐項念名稱時，可把掃描放慢到每項對上。"},"how":{"code_animation":"1. 量出每個區塊的位置與大小，觸發時間用公式算：起點時間＋(區塊下緣−起點 y)÷總行程×掃描時長；排序後相鄰至少隔 0.13 秒。2. 掃描線 fromTo y，ease none。3. 每個區塊四個 L 角從外擴 76px 收到貼齊（以像素算，不是比例縮放），臂長晚 0.1 秒由 40px 收到 26px。4. 框內一層色塊 opacity 0→0.075→0。5. 標籤用逐字 stagger 0.015 秒顯示（每個字一個 span，opacity 0→1），外框寬度跟著字長出來用 scaleX 加 transformOrigin left。6. 狀態列計數用 innerText 補間加 snap，或在每個觸發點切換數字。","live_footage":"可疊在螢幕錄影的定格上：先把畫面定格，再 overlay 一段透明底的標註動畫；錄影還在動的話區塊位置會跑，不適合。","slides_web":"網頁同程式動畫；簡報太難對時，改用逐項出現的框與標籤，不做掃描線。"},"pairs_with":["sc-scan-bracket-sweep"],"pairs_hint":["scanline-assemble-flyin（可先組裝後分析，但掃描線要換方向或中間留空）","每次框住時的輕 click 音效"],"pitfalls":["框比掃描線先到，就變成預先排好的動畫，因果不見了","觸發時間寫死的話，一換版面全部對不上；用公式算","同一橫排的兩個區塊會同時觸發，要拉開最小間隔","頁面內容的顏色和「機器視線」的顏色要是兩套，觀眾才分得出哪個是頁面、哪個是標註","淺底上掃描線與角標要用深而飽和的顏色，淺色光線看不見","框內閃超過 0.12 會像選取反白","標籤與狀態列的字只用腳本裡有的詞；來源示範的英文機器字樣不照搬"],"caution":["svg-stroke"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"scanline-annotate-focus（references/shots/effects/scanline-annotate-focus.md；demos/effects/scanline-annotate-focus/）"}],"aliases":["scanline-annotate-focus"],"verified":false},
  {"id":"sc-spotlight-sweep-moves","name":"黑場裡用聚光帶出介面","kind":"ui-demo","media":["code-animation","live-footage","web"],"use_when":["深色調的片子要逐個介紹介面的面板或功能區","開場從全黑把介面點亮","兩段之間想用光當轉場"],"avoid_when":["全片是淺色調","同一段還要觀眾讀很多小字（光只照到一部分，讀不完）","只有顯影圓圈、沒有貼著介面邊緣走的那條光（少了它就沒有特色）"],"viewer_sees":"A 式：全黑中一圈光從左到右等速掃過面板，光到的地方才看得見，一條發光的線貼著面板頂邊跟著走，經過標誌時標誌被描亮；光走過後面板又沉回黑暗。B 式：光線先繞過面板左上角再沿頂邊往右走，光暈滲進介面頂部內側，同時面板等速往左滑，看起來像鏡頭在往右搖。C 式：左上角的一圈光等速擴大，照到的地方顯現，到片尾剛好全亮。","timing":{"seconds":[3.5,4.7],"ease":"聚光的移動與擴大全程不加緩動；加了緩動光就像有意圖，等速才像探照燈在掃。","beats":"A 式 4.7 秒：0.13–4 秒掃過，0.53 秒內亮起、3.33–4.33 秒暗下。B 式 4.4 秒：光頭與面板全程等速。C 式 4.3 秒：0–3.33 秒半徑由 160px 擴到 1300px，中心同時往右下漂。可讓旁白在光到達某面板時講它的名稱。"},"how":{"code_animation":"1. 介面放底層，上面蓋一張全黑層，黑層中間挖一個邊緣略糊（羽化約 15%）的徑向透明洞；洞做成一張很大的遮罩圖，用 x／y 位移或 scale 移動。2. A 式：遮罩 x 從左外 260px 到右外 260px，ease none；貼邊光線用四層預先模糊的長條（寬糊、中糊、亮芯、偏粉的偏移層）一起沿頂邊 x 位移。3. B 式：面板 x 180→−1100、光頭 x −360→2600，都 ease none。4. C 式：遮罩以左上角為原點 scale 放大，終值要剛好在結尾覆蓋全畫面。5. 介面本身可帶極慢的位移（±150px）增加鏡頭感。","live_footage":"螢幕錄影上可用 ffmpeg 疊一張帶透明洞的黑色遮罩圖，overlay 的 x 用時間運算式等速移動；C 式可用 vignette 類遮罩逐步放大，或先做成透明底遮罩影片再疊。","slides_web":"網頁同程式動畫；簡報不適合（遮罩無法等速平移）。"},"pairs_with":[],"pairs_hint":["light-play-moves（分工：那一條是元素上的光澤）","低頻的持續音或無聲","A、B 式可串成一段介面巡禮"],"pitfalls":["C 式半徑終值太大，前四分之一就全亮了，看起來不等速；亮度要一路平順上升","貼邊光線層數太少像細線描邊，要夠亮夠糊","光線一離開介面邊緣飄在空中，就失去貼著介面走的意思","遮罩邊太硬像圓形遮片，太糊則沒有照到與照不到的界線","光線顏色照個人風格設定，不照搬來源的紫色"],"caution":["blur","clip-path"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"spotlight-sweep-moves（references/shots/effects/spotlight-sweep-moves.md；demos/effects/spotlight-sweep-moves/，三式：GlowWakeSleepPanel／SlideSpotlightPan／CornerSpotlightReveal）"}],"aliases":["spotlight-sweep-moves"],"verified":false},
  {"id":"sc-autolayout-gap-dial","name":"一個數字推開整排版面","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["要說明「改一個參數，版面跟著變」的因果（間距、圓角、留白這類數值）","設計工具或低程式碼產品的賣點鏡頭"],"avoid_when":["觀眾不熟設計工具的框選與手把語言","同一鏡想同時改兩個以上的參數","畫面已有真實的數值面板時不要再加大讀數（重複報數）"],"viewer_sees":"一排寬度不一的區塊被框選起來，縫隙標著間距數字。數字先往回縮一點，接著一格一格跳大，區塊同一格被推開、量測線同步拉長；停一下讓人看清最鬆的狀態，再彈回去，略縮過頭後回穩。","timing":{"seconds":[4.5,5.5],"ease":"去程用不對稱的緩入緩出 cubic-bezier(0.4,0,0.2,1)（起步稍快、落點很軟）；回程用欠阻尼彈簧（damping 9、stiffness 80、mass 1.1）故意縮過頭，過衝量乘 0.45 避免間距變負。GSAP 近似：去程 CustomEase 或 power2.inOut，回程 elastic.out(1,0.5) 再壓幅度。","beats":"預備 0.33 秒（12→6）、拉開 1.13 秒（6→104）、停 0.67 秒、回彈約 1 秒；旁白講到「只要改這個數字」時開始跳數，數字每跳一格可配一聲極輕的刻度聲，落定一聲輕響。"},"how":{"code_animation":"所有東西從同一個代理數值導出：tl.to(state,{duration:1.13,ease:'power2.inOut',gap:104,onUpdate:layout},t0)；layout() 依 gap 重算每塊的 x（整排保持置中）、量測線 scaleX、徽章位置與讀數文字（顯示值以 2 為一級）。前面先 tl.to(state,{duration:0.33,gap:6})，停 0.67 秒後 tl.to(state,{duration:1,ease:'elastic.out(1,0.5)',gap:12})。框選外框從外側 26px 收攏，八個手把各差 0.04 秒彈出。只在拉動段依速度加橫向模糊（上限約 9px）。整段鏡頭極慢推近 2.5%。","live_footage":null,"slides_web":"網頁可用一個 CSS 變數 --gap 驅動 flex gap 與標註寬度，由滑桿或捲動進度改變數值；簡報做不到同格連動，改用兩頁前後對照並保留量測線。"},"pairs_with":["sc-type-and-filter","sc-segmented-thumb-hero"],"pairs_hint":["輕刻度聲、落定輕響"],"pitfalls":["數字與位移只要分開做動畫、差一格就失去說服力，必須同源","行程太小肉眼看不出來，實際至少放大到原本的四到五倍","拉開快於 1 秒讀起來像抽搐，慢於 2 秒數字與位移的綁定感鬆掉","停留短於 0.4 秒看不到峰值","區塊等寬會像示意圖，寬度要不等","demo 是在佔位素材上調的，換真實素材要重看","文字跟著慢漂、呼吸或慢推時，算出來的片會一格一格跳或邊緣微閃（字只畫在整數像素上）：給那個元素加 will-change: transform，或改成短進場後完全靜止；見 code-animation-video 的 references/pitfalls.md〈文字與字型〉「文字進場之後還在一格一格跳」"],"caution":["blur","overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"autolayout-gap-dial（references/shots/interaction/autolayout-gap-dial.md；demos/interaction/autolayout-gap-dial/）"}],"aliases":["autolayout-gap-dial"],"verified":false},
  {"id":"sc-canvas-materialize-moves","name":"內容飛上畫布變成新東西","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["AI 或協作工具「產生的結果落到畫布上」的段落","清單內容一鍵搬成白板卡片（已有內容換一種存在形式）","一句話長出一棵結構圖（心智圖、流程圖）"],"avoid_when":["要展示的是已經存在的圖表在變動（那是資料圖表的事，不是誕生過程）","畫面上沒有「來源容器」與「目的畫布」兩個地方可對照"],"viewer_sees":"甲式：游標逐一勾選面板裡的三列，按下按鈕，三列先微微拔起再沿上拋弧線先後飛到畫布，途中從「列」的樣子換成「卡片」的樣子，落地帶一點傾角並壓扁回彈；原位留下虛線空槽。乙式：輸入框逐字打完一句話並確認送出，一條線從輸入框往下滴出接上根節點，接著兩個子節點、四個孫節點逐層長出，線永遠比節點先到；鏡頭同時從輸入框特寫拉遠，樹長完整棵輕輕呼吸一下。","timing":{"seconds":[5,6],"ease":"甲式飛行用彈簧（damping 17、stiffness 95、mass 0.9），GSAP 近似 power3.out 加一點 back；乙式節點彈出用彈簧（damping 14、stiffness 190）近似 back.out(1.4)，連線描出用 ease-out，鏡頭拉遠用對稱緩入緩出。因果感來自先後，不是同時。","beats":"甲式：勾選在 0.47／0.8／1.13 秒，按鈕 1.73 秒，三列各差 0.2 秒起飛。乙式：每字約 0.03 到 0.04 秒且不等速、空格多停一點；送出後 0.47 秒出根節點，層與層差 0.73 秒，同層兄弟差 0.17 秒，連線比節點早 0.33 秒；末節點後 0.73 秒做一次 1→1.03→1 的呼吸（0.93 秒）。旁白講到「幫你整理成…」時送出。"},"how":{"code_animation":"甲式：每列做兩層內容（列版、卡版）疊在同一個容器；tl.to(row,{motionPath 或分段 x/y，中點上抬約 220px，duration:0.9,ease:'power3.out'},t)；容器寬高晚約 0.1 秒收斂（626×104→486×300、圓角 18→24）；列版在進度 8%→40% 淡掉、卡版在 50%→80% 淡入，兩者不可同時可見；落地 scaleY 0.97 回彈 0.2 秒、傾角 -2.5／1.8／-1.2 度。起飛前先放大 2%、影子加深 0.13 秒。乙式：連線用 SVG path 的 strokeDashoffset 描 0.53 秒，節點 fromTo scale 0→1 且 transformOrigin 設在頂邊中點；鏡頭外層 scale 1.3→1（2.4 秒，power2.inOut）。","live_footage":null,"slides_web":"網頁：乙式可用 SVG 描線加節點 scale 進場做成捲動觸發；甲式可用 FLIP 技巧（記錄起訖位置再補間）。簡報：乙式改成逐層出現的三個步驟，線先出、節點後出。"},"pairs_with":["sc-document-typewriter-reveal","sc-chart-live-moves","sc-collab-cursor-moves"],"pairs_hint":["勾選輕點聲、飛行短 whoosh、落地輕響"],"pitfalls":["甲式原位一定要塌成虛線空槽，否則讀成複製而不是搬移","兩種樣貌交叉淡化的時間窗要錯開，中段同時出現就穿幫；彈簧會過衝，透明度要限制在 0 到 1","三列同時起飛像複製貼上；間隔超過 0.4 秒最後一列像掉隊；不先拔起直接飛像被刪除","乙式層間隔短於 0.4 秒讀成一次全出；節點從中心放大像彈出視窗，要從連接埠那一邊長出","乙式呼吸的原點是樹的視覺重心，不是畫面中心；幅度超過 1.06 像縮放故障","乙式打出來的那句話必須是腳本裡真的有的句子"],"caution":["svg-stroke","overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"canvas-materialize-moves（references/shots/interaction/canvas-materialize-moves.md；demos/interaction/canvas-materialize-moves/）"}],"aliases":["canvas-materialize-moves"],"verified":false},
  {"id":"sc-chip-grid-single-select-blackout","name":"選一個變黑其餘退場","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["單選、方案、級距的選擇示範","「選了它之後會怎樣」的因果鏡頭（選完接著出結果或價格）"],"avoid_when":["選項超過五六個（一秒內鋪不完）","需要多選","選項文字很長會撐破固定寬度時"],"viewer_sees":"五個膠囊選項排成上三下二，一個接一個浮現。游標沿弧線移到其中一個按下：先有一格灰色的按壓感，接著很快變成黑底白字並長出勾號，極輕地脹一下；其他選項淡到幾乎看不見但留在原位。停一秒半後其餘消失，被選的那個上移縮小，下方出現原價、劃掉、新價與省下多少。","timing":{"seconds":[5,6],"ease":"進場用強緩出 cubic-bezier(0.16,1,0.3,1)（近似 expo.out）；變黑刻意用線性（加緩動會讓「確認」變軟）；按壓回彈用半個正弦，起訖都精準回到 1；收束上移用對稱緩入緩出 cubic-bezier(0.65,0,0.35,1)。","beats":"選項 0.27 秒起每 0.1 秒一個、各 0.53 秒；游標 0.87→1.8 秒移動，1.87 秒按下（約全長三分之一處）；灰閃只有一格（0.033 秒）；變黑 0.17 秒；回彈 0.3 秒、幅度 4%；其餘淡到 18% 用 0.3 秒；選中後停 1.5 秒才收束（0.6 秒）；結算依序原價→劃線→新價→省額，各差約 0.27 到 0.33 秒；最後停約 1 秒。旁白講到選項名稱時按下。"},"how":{"code_animation":"const T=1.87; tl.set(press,{opacity:.5},T).set(press,{opacity:0},T+0.034);\ntl.to(chip,{duration:0.17,ease:'none',backgroundColor:FG,color:BG},T+0.034)\n  .to(chip,{duration:0.15,ease:'sine.inOut',repeat:1,yoyo:true,scale:1.04},T+0.034)\n  .to(others,{duration:0.3,ease:'power1.out',opacity:0.18},T+0.034)\n  .to(others,{duration:0.3,opacity:0},T+1.5)\n  .to(chip,{duration:0.6,ease:'power2.inOut',scale:0.88,x:dx,y:dy},T+1.5);\n其餘選項全程不做任何位移；每個膠囊用固定寬度絕對定位，回到中線的 dx 由寬度表算出。（tl.set 的時間點都在 0.05 秒之後，符合我們的 seek 規則。）","live_footage":null,"slides_web":"網頁：:active 與 selected 兩個狀態分開寫，其餘選項只改 opacity 不重排（用 grid 固定格位）。簡報：三頁連續切（未選、選中其餘變淡、只剩選中加價格）。"},"pairs_with":["sc-type-and-filter","sc-picker-carousel-feature-cycle"],"pairs_hint":["按下輕點聲"],"pitfalls":["灰閃給到兩格以上就讀成滑過高亮，不是按下","其餘選項只要位置一動，觀眾會以為頁面重新整理","回彈到 10% 就變成彈跳按鈕","選中後停留少於約 1.5 秒觀眾看不清選中狀態","上移後不補回中線會偏一邊，像被拖走；縮到 0.85 以下字太小","價格與選項名稱一律用腳本或真實產品的內容，示範裡的金額只是佔位"],"caution":["loop"],"notes":["FG、BG 是主題的前景色與背景色，建構時間軸前用 getComputedStyle 讀主題變數取得；色碼不寫在條目裡。"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"chip-grid-single-select-blackout（references/shots/interaction/chip-grid-single-select-blackout.md；demos/interaction/chip-grid-single-select-blackout/）"}],"aliases":["chip-grid-single-select-blackout"],"verified":false},
  {"id":"sc-collab-cursor-moves","name":"多人游標當臨時演員","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["協作、多人共編主題，需要「團隊都在」的氣氛","白板或畫布類畫面主內容之外需要一點背景活動"],"avoid_when":["游標需要真的點東西（那用單游標操作導覽）","主內容正需要觀眾專心閱讀、沒有空間讓游標漂","片中沒有多人協作的敘事理由"],"viewer_sees":"五個帶名牌、不同顏色的游標先後飛進白板，名牌稍晚才浮出。之後各自緩慢、不規則地漂動；其中一個停下來，在卡片上打出一行標題；最後大家靠攏到卡片四周圍觀，仍有極輕微的漂動。","timing":{"seconds":[5,5.5],"ease":"進場用彈簧（damping 15、stiffness 80），近似 power3.out；漂移是兩個不同頻率的正弦相加（每秒約 1.65 與 0.63 弧度，各游標相位不同），幅度水平 ±40、垂直 ±26px；靠攏用對稱緩入緩出。單一頻率會像鐘擺。","beats":"五個游標在 0.07／0.23／0.37／0.53／0.73 秒進場，名牌晚 0.33 秒淡入並上浮 12px；1.6→3.47 秒打 29 個字（每字 0.05 到 0.08 秒、空格後多停 0.03 秒）；3.27 秒起用 0.93 秒靠攏，漂移降到四分之一但不歸零。進場可各配極輕的一聲，打字段配輕鍵盤聲。"},"how":{"code_animation":"每個游標兩層：外層負責進場與靠攏的位置（tl.fromTo），內層負責漂移。漂移用時間的純函式：tl.to(clock,{t:dur,duration:dur,ease:'none',onUpdate(){ cursors.forEach((c,i)=>gsap.set(c.inner,{x:40*amp*(Math.sin(1.65*clock.t+p1[i])*0.6+Math.sin(0.63*clock.t+p2[i])*0.4), y:26*amp*Math.sin(0.63*clock.t+p3[i])})) }},0)，amp 由另一個補間控制（打字的那個降到 0，靠攏後降到 0.25）。打字的游標掛在行內零寬錨點上，讓瀏覽器排版決定位置。相位用固定值，不用亂數。","live_footage":"螢幕錄影上可以疊 SVG 游標與名牌層（用我們的疊層流程），但要避開主要內容區；單純 ffmpeg 濾鏡做不到，寫 null 亦可視為需程式動畫疊層。","slides_web":"網頁可用 CSS 變數加少量 JS 做漂移；簡報不適用（靜態游標沒有意義）。"},"pairs_with":["sc-cursor-flyover","sc-canvas-materialize-moves"],"pairs_hint":["極輕進場聲、輕鍵盤聲"],"pitfalls":["名牌顏色等於身分，全片不可換色","名牌和游標同時出現像貼紙，要等游標減速才浮出","漂移範圍要避開觀眾正在讀的主內容","靠攏後完全靜止會像當機","打出來的標題文字必須來自腳本；名牌上的名字用角色或職稱，不放真實人名","改標題時字數與空格數變了，打字節奏與收尾時間要重算"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"collab-cursor-moves（references/shots/interaction/collab-cursor-moves.md；demos/interaction/collab-cursor-moves/）"}],"aliases":["collab-cursor-moves"],"verified":false},
  {"id":"sc-glass-pill-dictation-typing","name":"發光輸入條邊打字邊熄燈","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["語音或 AI 輸入框的登場","「對它說話」的互動提示","兩個高能量段落之間需要一個安靜的過場"],"avoid_when":["這一拍還想加彈跳、變色或圖示動畫（會破壞休止感）","句子很長，固定寬度放不下","需要表現「正在錄音」的活躍狀態（那用即時聲紋）"],"viewer_sees":"一條固定寬度的磨砂玻璃膠囊以稍大的尺寸出現後落回原位，內部左淡右濃帶著暖光。游標先亮，接著等速打出一句話；隨著字越打越多，膠囊裡的光、背後的光暈與地面反光一起慢慢退去，最後剩一條中性的玻璃條。","timing":{"seconds":[3,3.5],"ease":"出場用強緩出 cubic-bezier(0.16,1,0.3,1)（近似 expo.out）；打字等速（聽寫本來就是等速，加緩動像在猶豫）；光的熄滅用平滑的緩入緩出。","beats":"膠囊 scale 1.25→1 用 0.67 秒，透明度前 0.07 秒就全滿，落位前 0.47 秒有 6px→0 的模糊；游標 0.07 秒出現；0.27 秒起每字 0.067 秒打 28 個字；光從 0.33 秒到 2.4 秒由 1 退到 0；游標在 2.2→2.47 秒收掉。旁白可在這段留白或只講一句。"},"how":{"code_animation":"tl.fromTo(pill,{scale:1.25},{duration:0.67,ease:'expo.out',scale:1},0.05).fromTo(pill,{opacity:0},{duration:0.07,opacity:1},0.05);\n文字用逐字 span，tl.fromTo(chars,{opacity:0},{duration:0.01,stagger:0.067,opacity:1},0.27)；\n光用一個 CSS 變數：tl.fromTo(root,{'--glow':1},{duration:2.07,ease:'power2.inOut','--glow':0},0.33)，膠囊內漸層、背後光暈（透明度 0.15+0.6×glow）、地面反光（0.22×glow）、按鈕填色都讀這個變數。膠囊 1240×132、圓角 66，寬度不隨字伸縮。五根聲波條用時間純函式做 ±2.4px 的呼吸。","live_footage":null,"slides_web":"網頁：backdrop-filter: blur(26px) saturate(1.3) 做磨砂，光暈層必須放在膠囊底下才會被暈開；用 CSS 變數控制光量。簡報：可做成兩頁（發光待命、打完字變中性）。"},"pairs_with":["sc-voice-waveform-live","sc-type-and-filter"],"pairs_hint":["輕打字聲或完全留白"],"pitfalls":["膠囊寬度跟著字伸縮就讀成標籤而不是輸入條；寬度約為整句的 1.8 到 2 倍","放大到 1.5 倍就變成彈出視窗","光要在膠囊內部，做成外發光會讀成通知","亮底時光的對比小，背後環境光要一起退，否則看不出光在退","聲波條幅度到 6px 就變成錄音中，和待命矛盾","打出來的句子必須是腳本或講者真的講的話；顏色由個人風格設定決定"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"glass-pill-dictation-typing（references/shots/interaction/glass-pill-dictation-typing.md；demos/interaction/glass-pill-dictation-typing/）"}],"aliases":["glass-pill-dictation-typing"],"verified":false},
  {"id":"sc-hashtag-to-pill-materialize","name":"打完字一格變成標籤","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["標籤、分類、關鍵字功能的示範","「輸入→變成介面上的東西→歸位到成品頁」三段式"],"avoid_when":["想要柔和的變形過渡（那是別的做法）","沒有成品頁可以揭示","片子整體節奏偏慢、硬切會顯得突兀"],"viewer_sees":"畫面中央逐字打出「#某個詞」，實心游標一直亮著不閃。下一格直接變成一個又大又寬的膠囊標籤，沒有任何過渡。停一下後，膠囊平順地縮小並滑到左上的標籤位置，接著再一格硬切，整個成品頁同時出現，然後完全靜止。","timing":{"seconds":[3.5,4.5],"ease":"兩次硬切夾一次滑動：硬切不加任何緩動；滑動用 cubic-bezier(0.5,0,0.25,1)，位置與縮放同一條曲線、同起同止。硬切給的是「成了」的確定感。","beats":"打字約 1.3 秒（每字 0.13 到 0.2 秒、帶固定種子的抖動）；硬切後只允許 0.1 秒的 1.03→1 微落定；膠囊停 0.6 秒；縮移 0.47 秒、縮到約 0.55 倍；落位後 0.1 秒再硬切揭示；之後靜止約 1.2 秒。旁白的關鍵詞講完那一刻對第一次硬切。"},"how":{"code_animation":"const C=1.4; tl.set(typed,{autoAlpha:0},C).set(pill,{autoAlpha:1},C)\n  .fromTo(pill,{scale:1.03},{duration:0.1,immediateRender:false,scale:1},C)\n  .to(pill,{duration:0.47,ease:CustomEase.create('m','0.5,0,0.25,1'),scale:0.55,x:tx,y:ty},C+0.7)\n  .set(stage,{autoAlpha:0},C+1.27).set(page,{autoAlpha:1},C+1.27);\n膠囊用大字級畫好再整體縮放，transformOrigin 設 '0 0' 並把位移算到目標左上角，中心才不會漂。打字用固定種子的間隔表。","live_footage":"實拍片可把這段做成獨立的動畫片段再接回去，前後都用硬切；不要加 xfade。","slides_web":"簡報：三頁硬切（打完的字、膠囊、成品頁），中間那頁可用位移加縮放的單一動畫。網頁：用 class 切換瞬間替換，再對膠囊做 transform 補間。"},"pairs_with":["sc-type-and-filter","sc-document-typewriter-reveal"],"pairs_hint":["硬切時短促的一聲、打字輕鍵盤聲"],"pitfalls":["任何一次硬切只要加了淡入或展開，整個節奏骨架就垮","微落定超過約 0.13 秒讀成彈跳","膠囊停留少於 0.4 秒觀眾還沒看清就飛走","縮放與位移分開調會讀成兩個動畫","膠囊加外框線會讀成按鈕；要夠寬大才有實體感","游標不要閃","井字號後面的詞必須是腳本裡的詞；圖示用線條圖示，不用 emoji"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"hashtag-to-pill-materialize（references/shots/interaction/hashtag-to-pill-materialize.md；demos/interaction/hashtag-to-pill-materialize/）"}],"aliases":["hashtag-to-pill-materialize"],"verified":false},
  {"id":"sc-picker-carousel-feature-cycle","name":"滾輪逐項吸附唸功能","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["逐一唸出功能名或情境名的清單","示範「選一個」的滾輪式選擇器","行動裝置產品的選擇器元件展示"],"avoid_when":["項目超過五到七個（每項停留不夠）","單項文字太長需要換行","旁白沒有逐項唸，節拍沒有對象"],"viewer_sees":"中間有一個固定不動的白色膠囊框，清單文字由下往上一項一項滑進框裡；每項都明顯減速被吸住，然後真的靜止一下，膠囊同時極輕地上下脹一下。離框越遠的項目越淡、越小、越灰，只有框內那項有圖示。","timing":{"seconds":[3.5,4],"ease":"每一步用 outQuint（GSAP 的 power4.out）：急減速就是被磁鐵吸住的手感，power2.out 太軟。每步後段約 36% 的時間完全不動。","beats":"全長 3.6 秒走五步，每步約 0.65 秒＝移動 0.42 秒＋靜止 0.23 秒；落定後膠囊 scaleY 1→1.06→1 在約 0.14 秒內走完。每一步的落定點對旁白唸出該項名稱的字，或對音樂的拍點。"},"how":{"code_animation":"const rowH=34, step=0.65, move=0.42;\nitems 放在一個 list 容器，膠囊固定在第三列。\nfor(let k=1;k<=5;k++){ const t=0.2+(k-1)*step;\n  tl.to(state,{duration:move,ease:'power4.out',onUpdate:paint,pos:k},t)\n    .to(pillBox,{duration:0.07,ease:'sine.inOut',repeat:1,yoyo:true,scaleY:1.06},t+move); }\npaint() 把 list 設為 y=rowH*2-state.pos*rowH，並依每列到 pos 的距離 d 設透明度（d≤1：1→0.55；d≤2：0.55→0.18）、scale（對應字級 17→14）、顏色三段、圖示透明度 max(0,1-1.6d)。字級變化用 scale 做，不改 fontSize（我們只補間 transform 與 opacity）。上下各 26% 用 mask-image 漸隱。","live_footage":"實拍片上可當成疊在畫面一角的功能清單字卡（獨立算圖成透明疊層），每項落定對講者講到的詞。","slides_web":"網頁：scroll-snap 加上依距離調整的 opacity 與 scale。簡報：每項一頁、用上推轉場並在每頁停留。"},"pairs_with":["sc-chip-grid-single-select-blackout","sc-segmented-thumb-hero"],"pairs_hint":["每次吸附一聲輕刻度聲"],"pitfalls":["每步不留靜止就變成等速捲動，像載入動畫","可見列數要是奇數，焦點列才在正中","膠囊只能脹縮不能位移，否則「內容穿過焦點」的意思就沒了","相鄰列淡到 0.3 以下，焦點項會顯得孤立","漸隱用遮罩不要蓋色塊，背景有漸層時會露出矩形邊","來源說明的靜止格數（約 4 到 5 格）和依公式算出的約 7 格略有出入，以公式為準","項目名稱只用腳本裡有的功能名"],"caution":["layout-size","clip-path","loop"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"picker-carousel-feature-cycle（references/shots/interaction/picker-carousel-feature-cycle.md；demos/interaction/picker-carousel-feature-cycle/）"}],"aliases":["picker-carousel-feature-cycle"],"verified":false},
  {"id":"sc-segmented-thumb-hero","name":"切換鈕滑塊特寫當主角","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["宣告「模式切換」或二選一功能","想用一個小互動撐起一整個鏡頭的特寫"],"avoid_when":["三段以上的切換控制（滑太快看不出停靠，拉長又失去手感）","同一次點擊已經用整頁版本拍過","需要頁面脈絡才看得懂在切什麼"],"viewer_sees":"一個放得很大的兩段式切換鈕從下方彈上來。一個大箭頭游標從畫面外滑進來，在另一段上按下，按下處散出一圈細環；白色滑塊很快地滑過去，到位那一刻新圖示彈出來、舊圖示收起，然後靜止讓人看清新狀態。","timing":{"seconds":[3.5,4],"ease":"浮入用彈簧（damping 14、stiffness 120）近似 back.out(1.2)；游標與滑塊都用 cubic 緩出（power3.out）；新圖示用過衝彈簧（damping 10、stiffness 220）近似 back.out(2)；舊圖示用緩入收起。","beats":"浮入 0.6 秒（位移 200px）；游標 0.8 秒從畫面外滑入；按下 scale 1→0.86→1（0.1 秒下、0.13 秒回）；細環 0.4 秒擴散；滑塊 0.27 秒（8 格，這是整鏡的心跳）；舊圖示 0.2 秒收起；新狀態至少停 1 秒。旁白講到新模式名稱時對滑塊到位。"},"how":{"code_animation":"tl.fromTo(ctrl,{opacity:0,y:200},{duration:0.6,ease:'back.out(1.2)',opacity:1,y:0},0.05)\n  .fromTo(cursor,{x:cx0,y:cy0},{duration:0.8,ease:'power3.out',x:cx1,y:cy1},0.7)\n  .to(cursor,{duration:0.1,repeat:1,yoyo:true,scale:0.86},1.55)\n  .fromTo(ring,{opacity:1,scale:0},{duration:0.4,ease:'power1.out',opacity:0,scale:1},1.6)\n  .to(thumb,{duration:0.27,ease:'power3.out',x:thumbDx},1.73)\n  .fromTo(newIcon,{scale:0},{duration:0.4,ease:'back.out(2)',scale:1},2.0)\n  .to(oldIcon,{duration:0.2,ease:'power2.in',scale:0},2.0);\n舊圖示外包一層，用 scaleX 加預留寬度處理文字回流（不直接補間 width）；細環圓心鎖在點擊點、疊在滑塊上方。控制項約 1080×220，滑塊內縮 16px。","live_footage":null,"slides_web":"網頁：真的 segmented control 加 transform 過渡 0.27 秒。簡報：兩頁加平滑移動（Morph）近似，游標可省略但說服力會降。"},"pairs_with":["sc-cursor-flyover","sc-picker-carousel-feature-cycle","sc-theme-switch-moves"],"pairs_hint":["按下輕點聲、圖示彈出輕響"],"pitfalls":["滑塊超過約 0.47 秒讀成慢動作示範，少於 0.17 秒像瞬移","游標直線等速或少於 0.47 秒像被丟進來，起點一定在畫面外","沒有按下與細環，會讀成自動播放","新圖示彈太多下會搶滑塊的戲","切完馬上換鏡，新模式沒被看清","控制項縮到約 600px 以下就不是特寫了","圖示用線條圖示，不用 emoji"],"caution":["layout-size","overshoot","loop"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"segmented-thumb-hero（references/shots/interaction/segmented-thumb-hero.md；demos/interaction/segmented-thumb-hero/）"}],"aliases":["segmented-thumb-hero"],"verified":false},
  {"id":"sc-theme-switch-moves","name":"同一畫面當場換深淺色","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["深色模式或主題功能的敘事段","要讓觀眾看到「同一個介面在眼前變色」而不是換場","命令面板加主題連動的亮點（乙式）"],"avoid_when":["一支片已經切過一次主題（反覆切像示範出包）","拿不到版面逐像素一致的深淺兩版","把它當一般轉場用"],"viewer_sees":"甲式：鏡頭貼近右上角的日夜開關，指標按下、旋鈕撥到月亮；一條 15 度的斜邊帶著亮線從開關那側掃過整個畫面，掃過的地方淺色就地變深色，鏡頭同時拉開到全景，中途看得到晝夜同框；掃完後夜裡才有的幾處光依序亮起。乙式：命令面板落下，逐字輸入後按下確認，面板像舊映像管關機一樣先壓成一條亮線再收成一個亮點，亮點停一下，深色從那個點以圓形盪開蓋滿畫面。","timing":{"seconds":[4.5,5.5],"ease":"甲式掃場用 cubic-bezier(0.3,0,0.35,1)（兩端都軟的緩入緩出）；乙式圓形用強緩出（expo.out 一類），半徑終值約為圓心到最遠角的 1.1 倍，給太大圓形會一閃而過。","beats":"甲式：按下後約 0.2 秒邊界就要掃過開關；掃場 2.13 秒；鏡頭 1 秒拉開，要在斜邊過中線（約 1.5 秒）之前到位。乙式：亮點停 0.17 秒，圓形半徑 6→1260px；外加一圈晚 0.13 秒的回聲環；深色版 scale 1.035→1 落定。甲式配一聲長的掃過聲；乙式確認一聲後接掃過聲。"},"how":{"code_animation":"淺色、深色兩版疊在一起（深色在上），深色層用 clip-path 遮住：把斜邊位置或圓半徑放進 CSS 變數，由代理物件 onUpdate 寫入：tl.to(st,{p:1,duration:2.13,ease:CustomEase.create('sw','0.3,0,0.35,1'),onUpdate(){ dark.style.clipPath=poly(st.p) }},t0)；poly() 回傳外擴 400px 的斜邊多邊形（不外擴角落會殘留淺色三角）。乙式改成 circle(r at x y)，圓心等於面板收縮點、起始時間等於亮點結束時間。邊界亮線是另一個跟著同一進度移動的細長元素。鏡頭在外層容器做 scale 2→1。（clip-path 由變數驅動屬於我們允許的「時間→畫面」純函式寫法。）","live_footage":"實拍或螢幕錄影：錄好版面完全相同的淺色、深色兩段，用 ffmpeg 的 xfade 擦除類轉場（例如 wipeleft 或 circleopen）近似；做不出亮線與斜角，且兩段動作必須逐格同步。","slides_web":"網頁：View Transitions 或 clip-path 動畫換主題。簡報：兩頁加擦除轉場近似。"},"pairs_with":["sc-segmented-thumb-hero","sc-type-and-filter"],"pairs_hint":["長掃過聲、確認輕響"],"pitfalls":["深色版要逐項指定顏色，不能用反相濾鏡（圖片與頭像會全反）","兩版版面只要有出入就讀成切到另一頁","邊界從遠處出現或晚於按下 0.33 秒以上，看不出是這個開關造成的","乙式圓心或起始時間對不上面板收縮點，命令與換色的因果就斷了","掃完不要再疊全螢幕閃白","掃完後把底下的淺色層移除，結尾才是真靜止","深淺兩套顏色由個人風格或產品實際主題決定，不由這條決定"],"caution":["clip-path"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"theme-switch-moves（references/shots/interaction/theme-switch-moves.md；demos/interaction/theme-switch-moves/）"}],"aliases":["theme-switch-moves"],"verified":false},
  {"id":"sc-type-and-filter","name":"打字搜尋清單收成一張","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["功能示範裡的操作敘事：搜尋、篩選、進入詳情","高能量段之後需要一個從容的節拍","要讓觀眾跟著做一遍"],"avoid_when":["畫面不是真實產品頁（這招靠真實頁面才有說服力）","整支片已經有另一個模擬真人操作的鏡頭","想把節奏壓得很快"],"viewer_sees":"鏡頭貼近搜尋框，游標亮著，字一個一個打出來；打完後游標開始閃，鏡頭拉開到整頁。停一口氣，不符合的卡片照閱讀順序一張張淡出下沉，符合的那張浮起來滑到第一格。指標滑過去點它，冒出兩圈強調色的圓環，鏡頭推進去接到詳情頁。","timing":{"seconds":[2.4,3.5],"ease":"目標卡滑位用 cubic-bezier(0.35,0,0.2,1)；指標沿弧線移動；點擊後的推進用 cubic 緩出。節奏要像人手：打字等速但不趕，打完要留呼吸。","beats":"每字 0.1 秒（八個字約 0.8 秒）；打完到開始篩選留約 0.37 秒；非目標卡各差約 0.013 秒、各用 0.17 秒淡出並下沉 8px；目標卡 0.33 秒滑到第一格，途中浮起、放大 2%、影子變寬；點擊兩圈圓環相差 0.1 秒、各 0.33 秒、半徑 14→54 與 78；之後鏡頭 0.53 秒推到 2.2 倍交給下一鏡。游標打字時常亮，之後每 0.27 秒閃一次。旁白講到搜尋的關鍵字時開始打字。"},"how":{"code_animation":"tl.to(cam,{duration:0.5,ease:'power2.inOut',scale:1,x:0,y:0},typeEnd)  // cam 起始為貼近搜尋框的 scale 2\n  .to(others,{duration:0.17,stagger:0.013,opacity:0,y:8},typeEnd+0.37)\n  .to(target,{duration:0.33,ease:CustomEase.create('tf','0.35,0,0.2,1'),x:slotDx,y:slotDy},typeEnd+0.37)\n  .to(target,{duration:0.165,repeat:1,yoyo:true,scale:1.02},typeEnd+0.37)\n  .fromTo(rings,{opacity:1,scale:0.25},{duration:0.33,stagger:0.1,opacity:0,scale:1},clickT)\n  .to(cam,{duration:0.53,ease:'power3.out',scale:2.2},clickT+0.1);\n打字用逐字 span 加 stagger 0.1。目標卡的終點是版面裡真實的第一格座標。搜尋框原本的提示字先用底色補丁蓋掉再疊字。","live_footage":"螢幕錄影：直接錄真人操作，用 ffmpeg zoompan 做貼近與拉開，點擊圓環用疊層；打字速度以每字約 0.1 秒為準，太快就放慢該段。","slides_web":"網頁：真的搜尋框加清單篩選，淡出用 opacity 與 transform，目標項用 FLIP 歸位。簡報：三頁（輸入、篩選後、詳情）加平滑移動。"},"pairs_with":["sc-cursor-flyover","sc-deck-deal-flyin","sc-chip-grid-single-select-blackout"],"pairs_hint":["鍵盤聲（剪到和打字等長）、點擊聲、短 whoosh"],"pitfalls":["互動鏡頭的第一版幾乎都太快，起稿就用每字 0.1 秒","打完立刻篩選像機器自動執行，觀眾跟不上因果","卡片同時消失像頁面壞掉，要錯開","目標卡停在半空不回到真實格位會顯得假","打字時游標閃爍像卡頓","單圈圓環太輕看不見","搜尋字與卡片內容用真實產品或腳本的內容"],"caution":["loop"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"type-and-filter（references/shots/interaction/type-and-filter.md；demos/interaction/type-and-filter/）"}],"aliases":["type-and-filter"],"verified":false},
  {"id":"sc-voice-waveform-live","name":"跟著說話起伏的聲紋條","kind":"ui-demo","media":["code-animation","live-footage","web"],"use_when":["語音輸入或 AI 助理「正在聽你說」的功能鏡頭","沒有別的介面內容可看、但需要畫面持續有活動","有真實旁白或人聲可以對"],"avoid_when":["把它當跟著配樂跳的裝飾（它的意義是跟人聲）","有人聲音軌卻用假的起伏、沒有對齊說話與停頓","只想報一個數值（那用儀表讀數）"],"viewer_sees":"錄音膠囊浮入，裡面六十幾根細直條由右往左流動：說話時中間高高隆起，停頓時縮成一排小點，再說話又隆起。上方的逐字稿一個詞一個詞浮現，剛說的詞帶強調色、過一下沉成一般字色。最後按下送出，聲紋瞬間塌平，文字縮小上移收進一個訊息氣泡，停住。","timing":{"seconds":[5,6.5],"ease":"說話包絡是梯形：起 0.17 秒、落 0.23 秒；送出後聲紋用緩入塌縮（「被收走」的感覺，淡出讀不出送出）；文字收進氣泡用 cubic-bezier(0.4,0,0.2,1)。","beats":"進場 0.47 秒；說 1.4 秒、停約 0.8 秒、再說 1.4 秒；送出鈕 0.1 秒壓到 0.82 再回彈；聲紋 0.4 秒塌到 6%；文字 0.73 秒上移並縮到 0.72 倍，氣泡底 0.33 秒跟上；最後停 0.7 秒。每個詞出現的時間等於那個詞開始發音的時間，用 0.27 秒由虛到實。有旁白時，說與停必須照旁白逐字稿的時間戳。"},"how":{"code_animation":"聲紋是時間的純函式：tl.to(clock,{duration:dur,ease:'none',onUpdate:draw,t:dur},0)。draw() 對第 i 根條取樣時間 ts=clock.t-(N-1-i)*0.053 秒，高度＝env(ts)×(0.55+0.45×noise(ts×6.7))×Math.pow(Math.sin(Math.PI*i/(N-1)),0.8)×(0.35+0.65×noise2(i,ts))，最低 6px；用 scaleY 套上去。env() 由說話區段表產生（有旁白就用我們逐字稿的詞級時間戳）。noise 用固定種子的值雜訊（mulberry32 取整數點再平滑內插），不用未給種子的亂數。N=64、間隙 5px。詞的出現：tl.fromTo(word,{opacity:0,y:12},{duration:0.27,opacity:1,y:0},wordStart)。","live_footage":"實拍片：可把聲紋條算成透明疊層放在講者旁，包絡直接取自音軌音量（我們的 audio-reactive 流程）；ffmpeg 的 showwaves 類濾鏡可粗略代替但樣式受限。","slides_web":"網頁：Web Audio 的 AnalyserNode 驅動直條高度。簡報：不適用即時版本，可放一張說話中與一張停頓的靜態對照。"},"pairs_with":["sc-glass-pill-dictation-typing","sc-collab-cursor-moves"],"pairs_hint":["送出輕響；配人聲最合適"],"pitfalls":["有人聲時聲紋錯開一秒就穿幫","停頓一定要真的塌成點線，沒有停就襯不出說","直條少於 40 根像等化器，多於 90 根看不出單根起伏","流動太快像故障，太慢變成原地抖","靜默時歸零會像斷線，留 6px 小點表示還在聽","詞比聲音早出現像字幕搶拍，晚 0.33 秒以上像辨識延遲","逐字稿只能是講者真的講的話；麥克風用線條圖示，不用 emoji"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"voice-waveform-live（references/shots/interaction/voice-waveform-live.md；demos/interaction/voice-waveform-live/）"}],"aliases":["voice-waveform-live"],"verified":false},
  {"id":"sc-avatar-bracket-carousel","name":"一句話裡的空格輪流換人","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["旁白在講「同一個位置可以換成好幾種角色或預設」，想用一句話加一個空格說完","要列舉三到四個身分、角色、方案，但不想做成條列清單"],"avoid_when":["要輪換的項目超過五個（每個停不到一秒，標籤讀不完）","句子本身沒有在旁白或腳本出現過（畫面字只用講過的話）","每個項目需要各自解釋，不是並列關係"],"viewer_sees":"一句話停在畫面中央不動，句中有一個被四個角標框住的方格。方格裡的頭像由下往上一格一格換，換到框內的放大變清楚，離開的縮小變淡變糊；旁邊的角色標籤跟著換，每次換人時角標框輕輕脹一下。","timing":{"seconds":[4.5,5.5],"ease":"每次換位用帶一次回彈的彈性緩動（back.out(1.4) 左右），讓人感覺「卡進去」；回彈超過一次會和下一次換位打架","beats":"來源是 1.25、2.4、3.55 秒各換一次，間隔約 1.14 秒，每次移動 0.73 秒、停 0.4 秒。有旁白時把每次換位對到該角色名稱出口的那個字"},"how":{"code_animation":"頭像疊在同一個錨點，一條時間軸只補間一個代理數值 pos（0→1→2→3），onUpdate 裡對每張算距離 d=|k-pos|：y=(k-pos)*76、scale=max(0.5,1-d*0.38)、opacity=max(0,1-d*0.62)。標籤用同一個 pos 但衰減更陡（1-d*2.2），確保不會兩個標籤同時半透明。角標框在每次換位中段做 scale 1→1.07→1（0.35 秒）。模糊不在可補間清單，改用另一層預先模糊的頭像交叉淡化，或直接省略。\n```js\nconst s={pos:0};\n[1.25,2.4,3.55].forEach((t,i)=>{\n  tl.to(s,{duration:0.73,ease:'back.out(1.4)',onUpdate:place,pos:i+1},t);\n  tl.fromTo('.bracket',{scale:1},{duration:0.17,ease:'sine.inOut',repeat:1,yoyo:true,scale:1.07},t+0.2);\n});\n```","live_footage":"做成透明底的疊層動畫（HyperFrames 算圖後用 ffmpeg overlay 疊在講者畫面的下三分之一或側邊），不直接用濾鏡做。","slides_web":"網頁可用同樣的距離公式配 scroll 或計時器；簡報退而求其次：每頁同一句話、只換框內頭像與標籤，用「推入」轉場由下往上。"},"pairs_with":["sc-list-reveal"],"pairs_hint":["輕的 tick／click 音效（每次換位一聲）"],"pitfalls":["步距要大於頭像直徑，否則相鄰兩張會咬邊","換位時間點同時被頭像與角標框使用，改節拍要兩處一起改","槽位寬度要固定，句子才不會因為換頭像而重排；中文句子要確認槽位仍在畫面中心","強調色只給角標框，頭像本身不要搶色（顏色值照個人風格檔）","角標框放大超過 15% 會搶走主角"],"caution":["blur","overshoot","loop"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"avatar-bracket-carousel（references/shots/ui-entrance/avatar-bracket-carousel.md；demos/ui-entrance/avatar-bracket-carousel/）"}],"aliases":["avatar-bracket-carousel"],"verified":false},
  {"id":"sc-doc-park-left-pill-deal","name":"文件靠左停著逐條給結論","kind":"ui-demo","media":["code-animation","live-footage","slides","web"],"use_when":["旁白正在一條一條講分析結論、推薦理由或審閱意見，每條一句話","想讓觀眾知道結論是從哪份文件來的，來源要留在畫面上"],"avoid_when":["結論超過三條（時間不夠，改成拆兩個鏡頭或縮短句子）","旁白沒有逐條講，只是一句帶過","文件內容不能公開或含個資（要先遮蔽）"],"viewer_sees":"原本佔滿畫面的文件往左滑、縮小一點，只露出約三分之一並持續很慢地往上捲。右邊依旁白節奏一張一張彈出三個膠囊標籤；每張落定後，文件裡對應的那句被螢光筆畫過、拉出一條細線連到膠囊，下方出現一句說明、逐詞變深，下一張出現前這句先淡掉。","timing":{"seconds":[5.0,7.0],"ease":"文件停靠用 power3.inOut；膠囊分兩條：透明度 0.2 秒 power2.out（先看見），位移與縮放 0.36 秒 back.out（再落定）；說明字逐詞加深","beats":"來源是 1.5、2.8、4.05 秒各出一張，間隔約 1.27 秒＝一句短旁白的長度。有旁白時每張的起點直接取該句的起始時間；說明字在膠囊落定後 0.3 秒起、用該句七成的時間加深、下一張前 0.3 秒淡完"},"how":{"code_animation":"文件外層 transformOrigin '0% 50%'，x 到 -55%、scale 到 0.92；內層另做一條貫穿全段的等速 y 位移（約 21px/秒，內容要比容器長過整段行程，不用取餘數循環）。膠囊與說明的時間全部從旁白時間表取，不寫死。螢光筆是一個墊在文字下的色塊做 scaleX 0→1（左邊為原點）；連線用 SVG 加 CSS 變數畫出。說明字用腳本裡的原句，不另外寫。\n```js\ntl.to('.doc',{duration:1.04,ease:'power3.inOut',scale:0.92,xPercent:-55},0.35);\ntl.to('.doc-inner',{duration:5.8,ease:'none',y:-120},0);\nCUES.forEach((t,k)=>{\n  tl.fromTo(pill[k],{opacity:0},{duration:0.2,ease:'power2.out',opacity:1},t);\n  tl.fromTo(pill[k],{scale:0.94,y:14},{duration:0.36,ease:'back.out(1.7)',scale:1,y:0},t);\n  tl.fromTo(mark[k],{scaleX:0},{duration:0.4,ease:'power2.out',scaleX:1},t+0.35);\n});\n```","live_footage":"螢幕錄影或文件截圖可用 ffmpeg 縮放後 overlay 在左側（搭配緩慢的 y 位移運算式），右側的膠囊與說明用透明底疊層。","slides_web":"簡報：文件圖靠左裁切，三個膠囊各設「縮放／彈入」逐次出現，每次配一句說明；網頁用相同結構配 scroll 步進。"},"pairs_with":["sc-scanline-annotate-focus","sc-list-reveal"],"pairs_hint":["每張膠囊一聲輕的 pop"],"pitfalls":["文件要在第一張膠囊出現前停好，重疊會顯得混亂","文件露太少就變成裝飾、失去來源的意義；露太多右邊放不下膠囊","透明度與位移兩條曲線等長就退化成普通淡入","改任一張的起點會連帶改變前一句說明的可見時間","自動捲動超過每格 3px 會搶注意力"],"caution":["overshoot","loop"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"doc-park-left-pill-deal（references/shots/ui-entrance/doc-park-left-pill-deal.md；demos/ui-entrance/doc-park-left-pill-deal/）"}],"aliases":["doc-park-left-pill-deal"],"verified":false},
  {"id":"sc-element-body-moves","name":"卡片抬起時影子留在桌上","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["要在幾張卡裡逐一點名、最後選定一張","斜俯視的 2.5D 畫面需要讓人相信卡片真的離開了桌面"],"avoid_when":["螢幕上看得到的位移不到 12px（太弱等於沒做，寧可不用）","要同時抬起兩張以上（觀眾分不出誰被點名）","畫面是完全平面、沒有桌面概念的版型"],"viewer_sees":"幾張卡平放在斜俯視的桌面上。被點名的那張朝鏡頭抬起並放大一點，正下方的影子同時變大、變糊、變淡並往背光側偏；放下時快速落回、壓一下再彈平。最後選定的那張抬起後停在半空中輕輕浮著。","timing":{"seconds":[3.0,5.0],"ease":"抬起約 0.47 秒，用一次約 3% 過衝的彈簧（back.out(1.2)）；落回 0.27 秒 power3.in，接 0.07 秒壓到 0.99，再 0.17 秒回到 1","beats":"每次抬起對旁白提到那一項的時間點；最後選定的那張懸停約 1.7 秒。要循環就讓最後一張也落回"},"how":{"code_animation":"影子不要用卡片自己的 box-shadow（會跟著卡走），改成兩個獨立元素躺在桌面：接觸影（靠近、較實）與環境影（較大、較淡）。卡片：平面版 y -28、scale 1.08；2.5D 版 z 96、scale 1.05（螢幕位移約 40–50px）。影子同步：接觸影 opacity 0.32→0.14 並放大，環境影 opacity 0.09→0.22、放大並往右下偏。模糊量不直接補間：準備清楚與模糊兩層影子做交叉淡化，或用 CSS 變數。\n```js\ntl.to(card,{duration:0.47,ease:'back.out(1.2)',scale:1.05,z:96},t);\ntl.to(shadowNear,{duration:0.47,ease:'power2.out',opacity:0.14,scale:1.25},t);\ntl.to(shadowFar,{duration:0.47,ease:'power2.out',opacity:0.22,scale:1.4,x:18,y:22},t);\ntl.to(card,{duration:0.27,ease:'power3.in',scale:0.99,z:0},t+1.2);\ntl.to(card,{duration:0.17,ease:'power2.out',scale:1},t+1.54);\n```","live_footage":null,"slides_web":"網頁：hover 或點選時用同樣的雙層影子（可用 CSS transition）；簡報：兩頁之間用平滑／變形轉場，第二頁把卡放大並換成較大較淡的陰影。"},"pairs_with":["sc-card-stack","sc-draw-svg-trace"],"pairs_hint":["抬起時輕的吸氣聲、落下時輕的放置聲"],"pitfalls":["抬升幅度太小是最常見的失敗；來源實測 8px 無感，28px 才成立","落地沒有那一下微壓會像飄落、沒有重量","影子跟著卡片一起移動就失去「離開桌面」的證據","一次只抬一張"],"caution":["blur","overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"element-body-moves（references/shots/ui-entrance/element-body-moves.md；demos/ui-entrance/element-body-moves/）"}],"aliases":["element-body-moves"],"verified":false},
  {"id":"sc-list-reveal","name":"選單逐項長出並上移","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["介紹側邊欄、導覽列、設定面板這類一條一條的清單","旁白在鋪陳背景、畫面需要一個不搶戲但不死掉的底","清單有一個目前選中的項目要讓觀眾注意"],"avoid_when":["超過八項（最後一項會擠到收尾）","需要循環播放或下一鏡要對齊位置（末格不回原位）","清單項目文字很長、會撞到右側的小標籤"],"viewer_sees":"六個選單項目由上到下每隔三分之一秒出現一個，各自從略小、略偏下、有點糊的狀態長到定位，落定時輕輕扣一下。整個清單同時以很慢的速度往上飄，所以任何一刻畫面都沒有完全靜止。清單鋪到一半時右側標題才進場。","timing":{"seconds":[3.5,4.5],"ease":"單項用很輕的回彈（約 1.5% 過衝，GSAP 可用 back.out(1.1) 左右），讓落定像扣住而不是停住；整列漂移用 none 等速，才會讀成呼吸而不是第二個動作","beats":"每項間隔 0.33 秒，是觀眾讀得完一項的速度；旁白逐項唸時把間隔改成對旁白的字詞時間。右側標題約 1.3–1.5 秒才進"},"how":{"code_animation":"兩層分開：外層容器整段等速上移共 96px（1920 寬基準，從 +48 到 -48）；內層每項從 0.07 秒起、每項晚 0.33 秒，花 0.8 秒做 scale 0.82→1、y 44→0、opacity 0→1（前 45% 就全實）。項目內的圖示晚 0.07 秒、右側快捷鍵晚 0.13 秒落定。\n```js\ntl.fromTo('.menu',{y:48},{duration:4,ease:'none',y:-48},0);\ntl.fromTo('.menu .row',{opacity:0,scale:.82,y:44},\n  {duration:.8,ease:'back.out(1.1)',stagger:.33,opacity:1,scale:1,y:0},.07);\n```\n對焦模糊（8px→0）可省略，或只在前半段疊一層預先模糊的副本淡出。選中項落定後掃一次光（約 0.9 秒），全片只掃這一次。","live_footage":"螢幕錄影上很難逐項拆開；改成把清單做成透明背景的動畫層再用 overlay 疊在畫面一側，底片照常播放。","slides_web":"每列用 CSS animation（scale .82→1、translateY 44px→0、opacity），animation-delay 依序加 0.33s；容器另加一條 linear 的 translateY 動畫。網頁要尊重 prefers-reduced-motion，關掉時直接顯示。"},"pairs_with":["sc-list-stack-press","sc-product-card-progressive-assemble"],"pairs_hint":["輕的介面點擊音（只給選中項一次）"],"pitfalls":["單項位移必須小於列距（示範是 92px 列高加 14px 間距），不然項目會互相穿過","漂移速度要比單項進場慢一個量級，接近時兩層會混成『一起往上飄』","間隔壓到 0.13 秒會變成一次鋪開，拉到 0.5 秒以上節奏會散","回彈加大或換成彈簧，六項連續抖動會顯得廉價","清單總高要先算過漂移後首末項仍在安全區內"],"caution":["blur","overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"list-reveal（references/shots/ui-entrance/list-reveal.md；demos/ui-entrance/list-reveal/）"}],"aliases":["list-reveal"],"verified":false},
  {"id":"sc-list-stack-press","name":"卡片逐張疊上再一壓","kind":"ui-demo","media":["code-animation","live-footage","slides"],"use_when":["要表現東西持續累積：每天的新文章、收件匣、清單越來越多","數量本身是重點，想讓計數跟著畫面一格一格跳","講到『已經攢了這麼多』的那一句"],"avoid_when":["同一支片已經用過另一個卡片堆疊當主角","卡片要讓觀眾逐張細讀內容","整支片是傾斜視角而這一鏡是資訊清單（清單要正面看）"],"viewer_sees":"計數器先亮起、微縮一下把視線引過去；接著卡片從畫面下方一張張升上來疊好，每張帶一點左右交替的傾斜再擺正。每張落下時，已經疊好的那幾張一起被壓下去再彈回，計數器同時滾一格，項目名稱底下長出一條螢光筆色塊。最後一道光掃過整疊，鏡頭跟著堆疊往下、慢慢拉遠。","timing":{"seconds":[2.5,3.5],"ease":"飛入用末端帶一點過衝的曲線（bezier 0.45,0.05,0.25,1.12，GSAP 近似 back.out(1.2)）表現落地的衝勁；整疊壓彈是 0.13 秒下去、0.13 秒回來","beats":"五張卡等距，每 0.4 秒一張，各飛 0.73 秒；張數多才需要越來越快。旁白若在數數，落地點對到每個數字"},"how":{"code_animation":"預備拍：0–0.2 秒計數器 scale 0.96→1。卡片依序在 0.2、0.6、1.0、1.4、1.8 秒起飛，從下方 600px 升入，旋轉 ±2° 交替收到 0，scale 1.06→1，飛 0.73 秒。每張落地瞬間對已落定的整疊做 y 0→6→0（各 0.13 秒）。落地後 0.07–0.13 秒，項目名稱底下的色塊 scaleX 0→1（0.23 秒）再淡出。計數器是一條直排 0–9 的數字帶，每落一張 y 再多移一格，單格 0.27 秒滾完（一定要短於卡片間距）。全部落定後一道斜 14° 的光帶 0.43 秒橫掃整疊，只掃一次。\n```js\ncards.forEach((c,i)=>{const t=.2+i*.4;\n  tl.fromTo(c,{rotation:i%2?-2:2,scale:1.06,y:600},{duration:.73,ease:'back.out(1.2)',rotation:0,scale:1,y:0},t);\n  tl.to('.stack',{duration:.13,ease:'power1.out',repeat:1,yoyo:true,y:6},t+.73);\n  tl.to('.digits',{duration:.27,ease:'power2.out',y:-(i+1)*LINE_H},t+.73);});\n```\n（.stack 只包已落定的卡，或改成逐張對前面的卡補間。）","live_footage":"把每張卡輸出成透明 PNG，用 ffmpeg overlay 加上隨時間變化的 y 表達式疊在實拍上；壓彈與計數器在濾鏡裡很難寫，建議整段先在 HTML 算成透明影片再疊。","slides_web":"簡報可用逐張『從下方飛入』加一個全疊的微幅下移動畫；網頁用 CSS animation 依序延遲 0.4s，壓彈用對整疊的 keyframes（0→6px→0）。計數器用直排數字帶加 overflow:hidden 與 tabular-nums。"},"pairs_with":["sc-list-reveal","sc-research-card-stack-scroll"],"pairs_hint":["計數落定時一聲相機快門或輕點擊（不要每張都配）"],"pitfalls":["整疊壓彈是『有重量』的來源，拿掉就只是排版","卡體停、整疊彈回、色塊長出要有先後，同一格發生會像貼圖切換","計數器每次從 0 重滾會永遠滾不完；要用連續位置，而且最後一格必須在鏡頭結束前滾定","數字不開等寬會左右抖","預備動作太小觀眾完全沒感覺，算完圖不逐格看也要看得出來","每張都配短音會像機關槍，只配段落切入與計數落定","色塊上的字只能是原本卡片上就有的字"],"caution":["overshoot","loop"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"list-stack-press（references/shots/ui-entrance/list-stack-press.md；demos/ui-entrance/list-stack-press/）"}],"aliases":["list-stack-press"],"verified":false},
  {"id":"sc-product-card-progressive-assemble","name":"詳情卡一格格長出來","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["展示自動擷取、自動填入、結構化整理這類『資料自己長出來』的能力","介紹一張商品或項目詳情卡，想帶觀眾依序看圖、標題、價格、重點","內容裡有一個『改變』要強調，例如原價變新價、舊狀態變新狀態"],"avoid_when":["卡片欄位很少（兩三個）撐不起逐格的節奏","價格或數字不是腳本裡真的有的資訊","同畫面還有別的光效在搶（這裡的游標框是唯一光效）"],"viewer_sees":"一張大卡片浮上來，裡面先是灰色的佔位條。一個帶小標籤的藍色框從一個欄位跳到下一個，框到哪裡，哪裡的佔位條就換成真內容：圖片、標題、三個分類標籤彈出、價格。原價停留半秒多後縮小變灰、被一條線劃掉，新價彈出來。接著三行說明逐行出現，其中重點被螢光筆由左刷過；色票點亮，最後按鈕由左到右填滿。整張卡全程極慢地放大一點點，結尾靜止一秒多讓人看完。","timing":{"seconds":[5.0,6.0],"ease":"大件（圖、標題、價格、說明）用 expo.out 上移淡入；小件（標籤、色票）用彈簧感的 back.out 從 0.4 彈到 1；游標框跳格用 power2.inOut；整卡放大用很平的 inOut","beats":"游標到達時間：圖 0.27、標題 0.67、標籤 1.0、價格 1.4、說明 2.53、色票 3.2、按鈕 3.8 秒，內容在游標到後 0.07 秒開始落位。同組內間隔 0.1 秒、跨組 0.33–0.67 秒，疏密本身就是分組。價格改變在 2.07 秒，適合對旁白的轉折詞"},"how":{"code_animation":"每個欄位先放灰色佔位條，內容落位時佔位條淡出。游標框是一個絕對定位的描邊框，依序補間到各欄位的位置與大小（每跳 0.2 秒）；框的寬高變化用 scaleX／scaleY 加固定原點，或每個欄位各放一個框交叉淡入。大件：y 10–26px→0、opacity 0→1，0.47 秒。價格：落位後停 0.6 秒，再 0.2 秒內 scale 1→0.46、變灰，同時刪除線 scaleX 0→1；新價 scale 1.18→1 彈出；小標 0.23 秒後滑入。螢光筆：色塊 scaleX 0→1（原點在左）0.2 秒，要比該行文字晚約 0.3 秒。按鈕底色 scaleX 0→1 花 0.4 秒。整卡 scale 1→1.035 攤在 4.4 秒。\n```js\nfields.forEach(f=>{\n  tl.to('.cursor',{duration:.2,ease:'power2.inOut',scaleX:f.w/100,scaleY:f.h/100,x:f.x,y:f.y},f.at-.2);\n  tl.fromTo(f.el,{opacity:0,y:f.rise},{duration:.47,ease:'expo.out',opacity:1,y:0},f.at+.07);\n  tl.to(f.skeleton,{duration:.3,opacity:0},f.at+.07);});\ntl.to('.old-price',{duration:.2,ease:'power3.out',opacity:0.55,scale:.46},2.07);\ntl.fromTo('.strike',{scaleX:0},{duration:.17,ease:'power2.out',scaleX:1},2.07);\ntl.fromTo('.new-price',{opacity:0,scale:1.18},{duration:.5,ease:'back.out(2)',opacity:1,scale:1},2.1);\n```","live_footage":"實拍旁邊疊一張透明背景的卡片動畫（先在 HTML 算好），用 overlay 放在講者另一側；單用濾鏡做不出逐欄位。","slides_web":"簡報：每個欄位一個『出現』動畫依序播放，價格用『縮小＋刪除線』再接新價。網頁：捲到視窗內時依 animation-delay 逐欄位播放，佔位條用骨架樣式。"},"pairs_with":["sc-list-reveal","sc-page-waterfall-wall"],"pairs_hint":["游標跳格的輕點擊音（挑兩三個關鍵欄位配，不要每格都配）"],"pitfalls":["欄位間隔全部一樣會像機械點名","原價要先讓人看清楚再劃掉，緊貼著落位會被當成本來就是折扣價","游標跳太慢會落在內容後面，變成事後框選而不是領先抓取","螢光筆比文字早到會穿幫，改文字時間要一起改","游標框的位置是照實際版面量的，改字級或文案後要重量","最後一個欄位落定後的一秒多靜止是給觀眾通讀用的，不要砍","大件用彈跳會顯得廉價，彈跳只給小件","卡上的價格、標籤、說明都必須是真的內容，不能為了動畫編一個原價","文字跟著慢漂、呼吸或慢推時，算出來的片會一格一格跳或邊緣微閃（字只畫在整數像素上）：給那個元素加 will-change: transform，或改成短進場後完全靜止；見 code-animation-video 的 references/pitfalls.md〈文字與字型〉「文字進場之後還在一格一格跳」"],"caution":["overshoot"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"product-card-progressive-assemble（references/shots/ui-entrance/product-card-progressive-assemble.md；demos/ui-entrance/product-card-progressive-assemble/）"}],"aliases":["product-card-progressive-assemble"],"verified":false},
  {"id":"sc-row-embed","name":"資料列從上方落下嵌進頁面","kind":"ui-demo","media":["code-animation","live-footage"],"use_when":["要表現資料『長進』既有頁面：詳情頁多了幾列、表格被填上","一批列級內容要入場，又想讓觀眾感覺是嵌入而不是浮在上面","有現成的頁面截圖可以當底"],"avoid_when":["沒有真實頁面當底（落點必須是版面上真的位置）","列數很多（超過六七列節拍排不進去）","整頁需要傾斜或花俏視角"],"viewer_sees":"頁面上要放資料的位置先是空的，只有很淡的虛線框。資料列一條接一條從上方帶著一點仰角落下來，越後面的來得越快，落地時轉平、微微壓一下再回正。每條嵌進去的瞬間，底邊閃過一道從中間往兩側展開的色線。鏡頭同時慢慢往下搖並推近一點。","timing":{"seconds":[2.0,2.5],"ease":"下落用到最後還帶著速度的曲線（bezier .5,0,.8,.75，近似 power1.in），才有砸進槽位的感覺；落地回正用 0.13 秒 power1.out","beats":"五列起飛時間 0.4、0.73、1.03、1.3、1.53 秒，間隔從 0.33 縮到 0.23 秒，各飛 0.4 秒；最後一列 1.93 秒落地、色線 2.2 秒收完。先算最後一列何時落地，再回推間隔"},"how":{"code_animation":"底圖是整頁截圖。每個列位先蓋一塊和頁面底色完全相同的色塊加淡虛線框，列落地後 0.07 秒內色塊淡出。飛行的列是同一張截圖裁出來的那一條（不要重新排字）。外層給 perspective 900px，列從 y -120、rotationX 16°、scale 1.06 落到 y 0、rotationX 0、scale 0.995，再 0.13 秒回到 1。落地瞬間底邊一條 2px 色線 scaleX 0→1（原點置中，0.17 秒）後 0.27 秒內淡出。鏡頭：整頁容器在 2.27 秒內往上移 240px 並 scale 1.12→1.25。\n```js\nconst cues=[.4,.73,1.03,1.3,1.53];\nrows.forEach((r,i)=>{const t=cues[i], land=t+.4;\n  tl.fromTo(r,{opacity:0,rotationX:16,scale:1.06,y:-120},{duration:.4,ease:'power1.in',opacity:1,rotationX:0,scale:.995,y:0},t);\n  tl.to(r,{duration:.13,ease:'power1.out',scale:1},land);\n  tl.to(r.patch,{duration:.07,opacity:0},land);\n  tl.fromTo(r.seam,{opacity:1,scaleX:0},{duration:.17,ease:'power3.out',scaleX:1},land);\n  tl.to(r.seam,{duration:.2,opacity:0},land+.07);});\n```","live_footage":"螢幕錄影定格成一張圖後照上面做；或把每列裁成 PNG，用 ffmpeg overlay 加 y 表達式落到定位（沒有仰角與色線，效果打折）。","slides_web":null},"pairs_with":["sc-list-stack-press","sc-product-card-progressive-assemble"],"pairs_hint":["段落切入時一聲柔和的過場音（各列落地不逐條配音）"],"pitfalls":["落點必須是頁面版面上真的位置，落下就嵌入；停在上方不落地會顯得假","沒有底色補丁的話，截圖裡本來就有的那一列會先透出來變成重影；補丁顏色要從截圖取色，偏白會像一塊白板","色線只在底邊、只閃一次，四邊都閃會像被選取","色線與光要裁在列的圓角範圍內","純垂直下落沒有仰角會像貼紙","鏡頭起點與終點都要讓頁面鋪滿畫面，露出頁面外就是空白"],"caution":["3d"],"sources":[{"key":"shotcraft","license":"Apache-2.0","ref":"row-embed（references/shots/ui-entrance/row-embed.md；demos/ui-entrance/row-embed/）"}],"aliases":["row-embed"],"verified":false},
  {"id":"cm-checklist-synced-ticks","name":"示範到哪勾到哪的清單","kind":"ui-demo","media":["code-animation","live-footage","slides"],"use_when":["講者一步步示範操作，要讓觀眾看見進度","步驟本來就有三到五項、每項有明確完成的時間點"],"avoid_when":["步驟沒有對應的示範畫面，只是想讓清單動一動"],"viewer_sees":"清單和手機畫面從第一格就擺好不動。講者做完一步，那一列的方框當下填色、勾線畫出來，手機畫面同時換到下一個狀態。全部勾完後停住讓人讀。","timing":{"seconds":[5,8],"ease":"勾線用 power2.out、0.20 秒；方框填色是瞬間切換，不補間，才像「完成」而不是「飄進來」","beats":"每個勾的時間取旁白講到「好了／完成」那個字的時間，不平均分配"},"how":{"code_animation":"版面在建構時就定位（gsap.set）。每列：tl.set(方框,{backgroundColor,borderColor},t)（t 一律 ≥0.05）＋ tl.fromTo(勾線,{strokeDashoffset:1},{duration:0.2,ease:'power2.out',strokeDashoffset:0},t)，勾線 path 設 pathLength=1。手機內容用同一個 t 切換可見的那一張。可選的講者小圓窗 0.16 秒起、0.25 秒淡入（scale 0.8→1）。","live_footage":"在 HyperFrames 把這層算成透明底片段（或整格插入片段），用 ffmpeg overlay 疊到實拍上，enable='between(t,起,迄)' 控制出現時段；整格版本用ffmpeg 的 xfade 濾鏡當 B-roll 接進去，講者聲音不斷。 清單放在講者臉的另一側，不進字幕帶。","slides_web":"簡報：每按一次出現一個勾（CSS stroke-dashoffset transition 0.2s）；網頁教學頁可在捲到該步驟時打勾。"},"pairs_with":["cm-split-phone-callouts"],"pairs_hint":["勾選短音效"],"pitfalls":["用進場錯開（stagger）讓各列依序飄入會變成普通清單動畫，失去「跟著動作」的意義","清單文字要是腳本裡真的有的步驟名"],"caution":["svg-stroke"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-cards-action-checklist（Synchronized Action Checklist）"}],"verified":false},
  {"id":"cm-split-phone-callouts","name":"手機畫面上蓋兩個功能標籤","kind":"ui-demo","media":["code-animation","live-footage"],"use_when":["講者介紹一個 App 的兩個重點功能","手機畫面是主角，講者在旁邊解說"],"avoid_when":["要標的重點超過兩三個","手機畫面內容太小看不清"],"viewer_sees":"講者佔一半、手機立在另一半並盡量放大。手機從下方滑上來，主訊息從左到右擦出。講到第一個功能時，一個小標籤蓋在手機畫面裡對應的位置，略歪一下就正；一秒後第二個。","timing":{"seconds":[6,8],"ease":"手機 power3.out 0.45 秒；標籤 power3.out 0.25 秒（scale 1.08→1、轉 2 度回正，像貼上去）；主訊息等速擦 0.8 秒","beats":"兩個標籤分別對旁白說出功能名稱的時間（範例 2.05、3.10 秒）"},"how":{"code_animation":"tl.fromTo(phone,{opacity:0,y:80},{duration:0.45,ease:'power3.out',opacity:1,y:0},0.16)；主訊息遮罩擦出 0.8 秒（0.65 秒起）；標籤 i：tl.fromTo(tag,{opacity:0,rotation:i?-2:2,scale:1.08},{duration:0.25,ease:'power3.out',opacity:1,rotation:0,scale:1},t_i)。標籤放在手機畫面裡，不放旁邊。","live_footage":"在 HyperFrames 把這層算成透明底片段（或整格插入片段），用 ffmpeg overlay 疊到實拍上，enable='between(t,起,迄)' 控制出現時段；整格版本用ffmpeg 的 xfade 濾鏡當 B-roll 接進去，講者聲音不斷。 手機螢幕錄影用 overlay 嵌進手機框。","slides_web":null},"pairs_with":["cm-checklist-synced-ticks"],"pairs_hint":["貼上短音效"],"pitfalls":["標籤文字用講者說的功能名，不另外發明","整支手機要在字幕帶上方結束"],"caution":["clip-path"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-creatormotion-split-phone-callouts（Phone Feature Callouts）"}],"verified":false},
  {"id":"lm-cursor-press","name":"游標飛來按下再離開","kind":"ui-demo","media":["code-animation","web"],"use_when":["示範按下某個按鈕之後畫面發生變化","需要指出「是按這裡」的操作步驟"],"avoid_when":["按下之後畫面沒有任何看得見的結果","同一支片已經有另一個游標點擊鏡頭當主角"],"viewer_sees":"游標滑到按鈕上。按下的瞬間游標和按鈕都縮一下再回來，按鈕狀態跟著改變（變色、打勾或換字）。游標接著往右下滑走並淡出。","timing":{"seconds":[1.6,2.4],"ease":"游標移動兩端都緩（power3.inOut）；按下與放開用減速；離場用加速","beats":"按下那一刻是音效點，也是後續畫面變化的起點"},"how":{"code_animation":"游標用自己畫的 SVG，放在最上層。1. 飛來：tl.fromTo(cur,{opacity:0,x:x0,y:y0},{duration:0.8,ease:'power3.inOut',opacity:1,x:x1,y:y1},t)，起點選在斜向讓路徑不貼著格線。2. 按下：tl.to(cur,{duration:0.08,ease:'power2.out',scale:0.84},t+0.8)，再 0.17 秒回到 1；按鈕晚 0.02 秒縮到 0.95（0.08 秒），用 power3.out 0.3 秒回到 1。3. 按鈕狀態在按下那一刻換（變色、打勾或換字）；用兩個疊在一起的元素換字時，同一刻把舊的那個設成隱藏，否則 check 會報文字被遮住。4. 游標離場 0.38 秒 power3.in，往右下 50 px 並淡出。縮放的 transformOrigin 兩端都寫。要指出按在哪裡時才加一圈漣漪：建構時先 gsap.set 成透明，再 fromTo {opacity:0.9,scale:1} 到 {opacity:0,scale:3}，0.6 秒 expo.out，並加 immediateRender:false（不加的話漣漪從第 0 格就看得到）；全片一次。","live_footage":"先算成透明底的疊加影片，再用 ffmpeg overlay 疊在螢幕錄影上，位置對準真正的按鈕。","slides_web":"簡報：游標圖形用路徑動畫移到按鈕上，按鈕用強調動畫縮放一次。網頁上是真的互動，不必另外畫游標。"},"check":["游標移動 0.7–0.85 秒、power3.inOut","按下：游標 scale 到 0.82–0.86 用 0.08 秒，再 0.16–0.18 秒回 1","按鈕晚 0.01–0.02 秒跟著縮到 0.94–0.965（0.08 秒），用 back.out(3)、0.3–0.35 秒彈回","漣漪 scale 1→2.2–5、透明度 0.9→0，0.5–0.7 秒 expo.out，和按下同一格開始","游標離場 0.35–0.4 秒 power3.in，往右下 40–70 px 淡出","按下那一格是音效點（按鍵聲），也是後續畫面變化的起點"],"pairs_with":[],"pairs_hint":["點擊音效"],"pitfalls":["游標圖形自己畫，不用表情符號或系統游標截圖","按下後一定要有看得見的結果，否則這個動作沒有理由","既有規則把點擊光圈與介面回彈列為看起來像套版的預設：漣漪是選配，按鈕預設不回彈"],"notes":["來源原值：按鈕用 back.out(3) 彈回、漣漪放大到 2.2–5 倍。這裡改成預設不回彈。"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-launchmotion-cta-approach-call-action、cta-finish-prompt-hand、data-content-sources-dragged、data-corner-radius-drag、prompt-whip-submit-smear、reveal-headline-generated-image、ui-agent-shortlists-influencers 等"}],"aliases":["lm-kit-cursor-press"],"verified":"2026-12-30","verified_how":["code_animation"],"verify_note":"第一版漣漪從第 0 格就看得到、舊按鈕的字被 check 報遮住；補上 immediateRender:false 與隱藏舊元素後通過。"},
  {"id":"web-auto-tabs-progress-fill","name":"產品視窗自動輪播帶進度","kind":"ui-demo","media":["slides","web"],"use_when":["首屏要展示產品的三四個畫面，又不想讓使用者自己點","每個畫面停留幾秒就夠"],"avoid_when":["每個畫面需要長時間閱讀或操作","只有一個畫面"],"viewer_sees":"首屏右邊是一個產品視窗，下方幾個分頁點。目前那個分頁點裡有一條細線等速由左填到右（6–8 秒），填滿就自動切到下一個畫面。新畫面進來時，裡面的圖表線重新畫一次、橫條依序長出來。滑鼠移上去時進度停住；點任何一個分頁就切過去並重新計時。","timing":{"seconds":[6,8],"ease":"進度條 linear；畫面切換 0.32–0.42 秒、圖表線 1.1 秒、橫條 0.8 秒相隔 70 ms，都用 cubic-bezier(.23,1,.32,1)","beats":"不對旁白；簡報自動播放時每頁長度照旁白音檔"},"how":{"code_animation":null,"live_footage":null,"slides_web":"進度條：transform:scaleX(0)，目前分頁加 class 後 animation:fill var(--dur,6s) linear forwards（transform-origin 左），animationend 事件觸發切換；容器 hover 或鍵盤焦點在內時 animation-play-state:paused。新畫面加 .is-entering：SVG 線 stroke-dasharray:1（pathLength=1）從 dashoffset 1 畫到 0（1.1 秒）；橫條從 scaleX(.2) 長到 1，animation-delay:calc(var(--i)*70ms + 100ms)。"},"pairs_with":["cm-line-trend-draw","deck-narrated-auto-advance"],"pitfalls":["用 animationend 驅動切換，進度條和實際切換才不會不同步","一定要能暫停與手動切換","減少動態時不自動輪播"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-tracklane-devtool-landing（hero 產品視窗）"}],"verified":false},
  {"id":"web-count-badge-bump","name":"數量一變、徽章彈一下","kind":"ui-demo","media":["web"],"use_when":["購物車數量、通知數、已選幾項這類會被使用者動作改變的數字","要告訴使用者「剛剛那一下有成功」"],"avoid_when":["數字是自動頻繁更新的（會一直彈）"],"viewer_sees":"使用者按下加入之後，角落的數量徽章放大到約 1.45 倍再縮回原狀，整個不到半秒，數字同時更新。","timing":{"seconds":[0.4,0.5],"ease":"前 35% 放大、後 65% 縮回；總長約 0.48 秒","beats":"不對旁白"},"how":{"code_animation":null,"live_footage":null,"slides_web":"數字改變時在徽章上加一個屬性觸發 @keyframes bump{from,to{transform:scale(1)}35%{transform:scale(1.45)}}，480 ms 後移除屬性，下次才能再觸發。"},"pairs_with":["lm-cursor-press"],"pitfalls":["只在使用者自己的動作之後彈","放大倍率 1.45 只適合很小的徽章，大元素用 1.05 以內"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-ember-ebike-store、bs-gridpaper-beverage-brand-site、bs-royal-blue-pet-store（購物車徽章）"}],"verified":false},
  {"id":"pattern-transfer-out","name":"飛向目的地的退場","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["示範加入購物車、存進收藏、移到資料夾"],"avoid_when":["沒有明確目的地"],"viewer_sees":"東西一邊縮小一邊飛向它要去的地方（購物車圖示、資料夾），到了就不見，目的地有一個小反應。","timing":{"seconds":[0.25,0.4],"ease":"兩端緩，路徑帶弧度","beats":"到達時對一個短音"},"how":{"code_animation":"tl.to(el,{duration:0.6,ease:'power2.inOut',scale:0.3,x:dx,y:dy},t)，路徑中點加 10–20 px 弧度（用兩段補間或 motionPath）；到達時目的地做 scale 1→1.1→1 的小回應。","live_footage":null,"slides_web":"FLIP：量起訖位置後用 transform 過渡；簡報用「移動路徑」。"},"pairs_with":["pr-arcs-not-straight-lines","pr-secondary-action"],"pitfalls":["直線飛過去","目的地沒有反應，看不出收到了"],"caution":["svg-stroke"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/entrance-exit.md〈Exit 4. Transfer Exit〉"}],"verified":false},
  {"id":"pattern-notification-in","name":"通知從邊緣滑進來","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["示範收到通知、訊息、提醒","操作結果的短訊息"],"avoid_when":["需要使用者決定的事（用對話框）"],"viewer_sees":"通知條從右邊滑進來，稍微衝過頭再回來，裡面的圖示晚一點出現。","timing":{"seconds":[0.25,0.4],"ease":"減速；回彈專業 3–5%、俏皮 10–15%","beats":"對提示音"},"how":{"code_animation":"通知外層 fromTo x:60→0、opacity 0→1（0.45 秒）；圖示在 +0.05 秒做 0.2 秒的 scale 進場。","live_footage":"疊一張通知圖，overlay 的 x 用時間運算式滑入。","slides_web":"CSS：translateX(100%) → 0，0.25s；圖示 transition-delay 50ms。"},"pairs_with":["pattern-toast-dismiss","pattern-payment-success"],"pairs_hint":["提示音"],"pitfalls":["通知蓋住正在講的內容","蓋住主要操作","停太短讀不完"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。","併入「通知從角落冒出再收走」（web-taxonomy）：該來源的數值是 0.25–0.4 秒、進 power3.out、出 power3.in"],"element":"版面與頁面","trigger":"進場／退場","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/entrance-exit.md〈Notification Slide-In〉"},{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["layout-toast-stack"],"verified":false},
  {"id":"pattern-toast-dismiss","name":"通知滑走後面的補上","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["示範關掉一則通知、清單少一項"],"avoid_when":["清單只有一項，沒有後面要補上的東西"],"viewer_sees":"通知往邊緣滑走變淡，下面幾則一起往上補位。","timing":{"seconds":[0.18,0.2],"ease":"離開用加速，補位用兩端緩","beats":"無"},"how":{"code_animation":"tl.to(toast,{duration:0.3,ease:'power3.in',opacity:0,x:60},t)；其餘項目 tl.to(rest,{duration:0.35,ease:'power2.inOut',y:'-=H'},t+0.1)。","live_footage":null,"slides_web":"CSS：離開 0.18s ease-in；其餘用 FLIP 或 translateY 過渡 0.2s。"},"pairs_with":["pattern-notification-in","pattern-list-item-added"],"pitfalls":["補位比離開還早開始，會疊在一起"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/entrance-exit.md〈Toast Dismiss〉"}],"verified":false},
  {"id":"pattern-dropdown-open","name":"下拉選單展開","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["示範打開選單、選項清單"],"avoid_when":["選單內容和這一段要講的事無關，只是路過"],"viewer_sees":"選單從上緣往下長出來，裡面的選項很快地一個接一個淡入。","timing":{"seconds":[0.2,0.35],"ease":"減速","beats":"無"},"how":{"code_animation":"容器 fromTo scaleY:0→1（transformOrigin 'top'，0.3 秒）；選項在容器開始後 0.05 秒起，stagger 0.03 秒淡入。","live_footage":null,"slides_web":"CSS：transform-origin: top; scaleY 過渡 0.2s；選項用遞增的 transition-delay（30ms）。"},"pairs_with":["pr-stagger-budget"],"pitfalls":["用 height 做展開（改用 scaleY 或 clip-path）","選項文字跟著被壓扁：文字放在不縮放的內層淡入"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/entrance-exit.md〈Dropdown Open〉"}],"verified":"2027-01-01","verified_how":["code_animation"]},
  {"id":"pattern-button-press","name":"按鈕按下去的回彈","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["示範點擊按鈕；網頁按鈕的按壓回饋","所有可按的按鈕；影片裡示範點擊"],"avoid_when":["影片裡沒有游標或手指的按鈕"],"viewer_sees":"按鈕被按的瞬間縮小一點，放開時彈回原大小，影子跟著變小再恢復。","timing":{"seconds":[0.16,0.35],"ease":"按下減速、放開依性格","beats":"按下對點擊音"},"how":{"code_animation":"按下 tl.to(btn,{duration:0.08,ease:'power2.out',scale:0.97},t)；放開 tl.to(btn,{duration:0.15,ease:'power3.out',scale:1})。性格：專業 0.97／總長約 0.16 秒、背景變暗一成；高級 0.98／約 0.23 秒、不回彈、按下時透明度到 0.9；俏皮 0.95 → 1.05 → 1.0／約 0.26 秒。影片示範時把按下加長到 0.12–0.15 秒才看得到。","live_footage":null,"slides_web":"CSS：button:active{transform:scale(.97)}，transition 0.06s 按下、0.1s 放開。"},"pairs_with":["pattern-hover-states","web-button-ripple"],"pairs_hint":["點擊音"],"pitfalls":["縮太多像壞掉","影片裡按下太短看不到","縮超過 5% 像壞掉","只有顏色變化，觸控上感覺不到"],"caution":["overshoot"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。","併入「按鈕按下縮一下再回來」（web-taxonomy）：該來源的數值是 0.1–0.25 秒、按下 power2.out、放開 power3.out"],"element":"按鈕","trigger":"懸停與點擊","our_rule":"hyperframes/references/motion.md:14（點擊後的接法）","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/SKILL.md〈Common Patterns〉Button Press、patterns/state-feedback.md〈Button Press〉"},{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["button-press-feedback"],"verified":false},
  {"id":"pattern-hover-states","name":"滑過時的微小回應","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["網頁的可點元素；影片裡示範游標移到某處"],"avoid_when":["觸控為主的畫面"],"viewer_sees":"游標一到，按鈕或卡片微微放大、影子抬起、連結變色；游標離開時慢一點恢復。","timing":{"seconds":[0.1,0.2],"ease":"減速","beats":"無"},"how":{"code_animation":"示範游標到位後 tl.to(el,{duration:0.2,ease:'power2.out',scale:1.03},t)。放大量：按鈕 1.02–1.05、卡片 1.01–1.02 加影子、圖示 1.1 加旋轉 2–5 度、圖片 1.03（外層裁切）。","live_footage":null,"slides_web":"CSS：進入 transition 0.1s 內、離開 0.15–0.2s（離開慢一點比較細緻）；圖片外層 overflow:hidden、0.15s。"},"pairs_with":["pattern-button-press","pattern-focus-states"],"pitfalls":["進入太慢感覺遲鈍","放大到把旁邊的東西擠開（用 transform 不用寬高）"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/state-feedback.md〈Hover States〉"}],"verified":false},
  {"id":"pattern-toggle-switch","name":"開關滑過去變色","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["示範開啟或關閉一個設定","設定開關、模式切換（深淺色、月付年付）"],"avoid_when":["開關切換後畫面沒有任何對應的變化"],"viewer_sees":"圓鈕從一邊滑到另一邊，移動途中微微壓扁，軌道同時換色。","timing":{"seconds":[0.12,0.18],"ease":"兩端緩；俏皮可在終點彈一下","beats":"到位對一個短音"},"how":{"code_animation":"tl.to(thumb,{duration:0.3,ease:'power2.inOut',x:W},t)，同一時間 tl.to(track,{duration:0.3,backgroundColor:onColor},t)；途中 scaleX 到 1.1 再回 1。顏色取主題的強調色。","live_footage":null,"slides_web":"CSS：thumb transform 過渡 0.15s ease-in-out，track background-color 同步。"},"pairs_with":["pattern-button-press","web-nav-sliding-highlight"],"pitfalls":["圓鈕到了軌道才變色，看起來不同步","圓鈕與軌道變色不同步"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。","併入「開關的圓鈕滑到另一邊」（web-taxonomy）：該來源的數值是 0.15–0.3 秒、power2.inOut"],"element":"表單與控制項","trigger":"切換","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/state-feedback.md〈Toggle / Switch〉"},{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["form-toggle-slide"],"verified":"2026-12-30","verified_how":["code_animation"]},
  {"id":"pattern-checkmark-success","name":"打勾畫出來的成功","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["完成、通過、答對、送出成功","核取方塊、待辦完成、步驟完成"],"avoid_when":["錯誤或警告"],"viewer_sees":"圓圈微微彈一下放大到位，裡面的勾一筆畫出來，顏色轉成代表成功的顏色，周圍閃一下微光。","timing":{"seconds":[0.4,0.5],"ease":"容器帶 5–10% 回彈，勾用減速","beats":"勾畫完對在成功音"},"how":{"code_animation":"容器 fromTo scale:0.9→1（0.25 秒、back.out(1.4)）；勾的路徑用 strokeDasharray／strokeDashoffset 從全長到 0（0.2 秒，延遲 0.1 秒）；顏色補間 0.2 秒，從中性色轉過去而不是一開始就是成功色；可加 0.3 秒的光暈。影片總長放到 0.7–0.9 秒。","live_footage":"把算好的透明打勾動畫疊在實拍上。","slides_web":"SVG path 加 stroke-dashoffset 過渡；簡報用「擦去」由左到右顯示勾。"},"pairs_with":["pr-overshoot-budget","pattern-payment-success"],"pairs_hint":["成功音"],"pitfalls":["一開始就是成功色，沒有轉變","用表情符號的勾（不行，用 SVG）","路徑長度寫錯，勾畫不完或提早出現"],"caution":["svg-stroke","overshoot"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。","併入「勾選時把勾畫出來」（web-taxonomy）：該來源的數值是 0.2–0.4 秒、power2.out"],"element":"表單與控制項","trigger":"切換","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/SKILL.md〈Common Patterns〉Success State、patterns/state-feedback.md〈Checkmark Success〉"},{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["form-check-draw"],"verified":false},
  {"id":"pattern-confirmation-badge","name":"徽章彈出來確認","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["小數字、狀態標籤、新增計數出現"],"avoid_when":["全片已經有另一個彈出的徽章當重點"],"viewer_sees":"一個小徽章從無到有彈出來，字接著淡入，底色輕輕脈動一次。","timing":{"seconds":[0.2,0.5],"ease":"back.out","beats":"對彈出音"},"how":{"code_animation":"徽章 fromTo scale:0→1（0.3 秒、back.out(2)）；文字 +0.05 秒淡入 0.15 秒；底層做一次 0.3 秒的正弦脈動。","live_footage":null,"slides_web":"CSS：@keyframes 由 scale(0) 到 1，cubic-bezier(.175,.885,.32,1.275)。"},"pairs_with":["pattern-checkmark-success"],"pitfalls":["脈動一直重複變成干擾：一次就好"],"caution":["overshoot"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"our_rule":"code-animation-video/references/motion-design.md:47（徽章彈出的緩動）","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/state-feedback.md〈Confirmation Badge〉"}],"verified":false},
  {"id":"pattern-payment-success","name":"轉圈變成打勾","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["示範處理中到完成的過程：付款、上傳、送出","送出、儲存、付款這類要等結果的按鈕"],"avoid_when":["結果是即時的"],"viewer_sees":"轉圈圈淡掉、同一個位置的勾畫出來，容器換成成功的顏色，說明文字淡入，可加一點彩紙。","timing":{"seconds":[0.6,1.1],"ease":"交叉淡化用兩端緩，勾用減速","beats":"勾完成對成功音"},"how":{"code_animation":"轉圈與勾交叉淡化 0.2 秒；勾畫 0.2 秒；容器顏色 0.2 秒；文字延遲 0.1 秒淡入 0.2 秒；彩紙 0.3–0.5 秒（帶種子的隨機）。彩紙全片最多一次。","live_footage":null,"slides_web":"CSS／SVG：兩個圖層交叉淡化加 stroke-dashoffset。"},"pairs_with":["pattern-spinner","pattern-checkmark-success"],"pairs_hint":["成功音"],"pitfalls":["轉圈直接跳成勾，沒有交接","寬度補間造成旁邊的東西跳動","等待時間長短不一：轉圈至少顯示 0.4 秒避免閃一下"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。","併入「按鈕變成轉圈再變成勾」（web-taxonomy）：該來源的數值是 0.9–1.8 秒、形狀變化 power2.inOut；勾 power2.out"],"element":"按鈕","trigger":"切換","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/state-feedback.md〈Payment Success〉"},{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["button-loading-to-done"],"verified":false},
  {"id":"pattern-error-shake","name":"錯了就左右搖兩下","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["輸入錯誤、答錯、被拒絕"],"avoid_when":["嚴重警告（搖晃顯得輕佻）","容易頭暈的觀眾：幅度取下限"],"viewer_sees":"欄位或卡片左右快速搖兩三下，一下比一下小，同時染上警示色，最後停回原位。","timing":{"seconds":[0.3,0.4],"ease":"兩端緩，停得乾脆，不回彈","beats":"第一下對在錯誤音"},"how":{"code_animation":"關鍵影格 x: 0 → -12 → 10 → -6 → 0（共 2–3 個來回、幅度遞減，起始 10–15 px），總長 0.35–0.4 秒，ease 'power1.inOut'；顏色用主題的警示色閃一下再回來，不長時間停在警示色。","live_footage":"對整個畫面做很小的位移抖動（crop 位置隨時間的正弦），幅度 6–8 px、0.3 秒。","slides_web":"CSS：@keyframes translateX 遞減，0.35s；簡報用「搖晃」強調一次。"},"pairs_with":["pattern-inline-validation"],"pairs_hint":["答錯音"],"pitfalls":["搖超過三下","搖完沒有回到原位","只變色不搖或只搖不變色"],"caution":["loop"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/SKILL.md〈Common Patterns〉Error Shake、patterns/state-feedback.md〈Error Shake〉"}],"verified":"2027-01-01","verified_how":["code_animation"]},
  {"id":"pattern-inline-validation","name":"欄位下方滑出錯誤訊息","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["示範表單欄位驗證"],"avoid_when":["一次有很多欄位出錯（改用整張表單的回應）"],"viewer_sees":"欄位邊框變成警示色，下方的說明文字滑下來淡入，小圖示放大出現。","timing":{"seconds":[0.15,0.4],"ease":"減速","beats":"無"},"how":{"code_animation":"邊框顏色 0.15 秒；訊息 fromTo y:-6→0、opacity 0→1（0.2 秒）；圖示延遲 0.05 秒做 0.15 秒的 scale 進場；可再加一次 0.2 秒的小搖晃。訊息文字要是腳本裡有的字。","live_footage":null,"slides_web":"CSS：訊息用 grid-template-rows 0fr→1fr 或 translateY 過渡 0.2s。"},"pairs_with":["pattern-error-shake","pattern-form-error"],"pitfalls":["訊息把下面的欄位突然推開：下面的要一起平順移動"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/state-feedback.md〈Inline Validation〉"}],"verified":false},
  {"id":"pattern-form-error","name":"送出失敗的一串回應","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["示範整張表單送出後有錯"],"avoid_when":["只有一個欄位出錯（改用欄位下方的訊息）"],"viewer_sees":"按鈕恢復原狀，錯誤訊息滑進來，有問題的欄位一個接一個亮起警示色，畫面平順地捲到第一個錯誤。","timing":{"seconds":[0.6,0.9],"ease":"減速；捲動用兩端緩","beats":"無"},"how":{"code_animation":"按鈕復原 0.2 秒 → 訊息滑入 0.25 秒 → 欄位警示色各 0.15 秒、stagger 0.03 秒 → 外層容器 y 補間 0.3 秒 power2.inOut 模擬捲動。","live_footage":null,"slides_web":"CSS 過渡加 scrollIntoView({behavior:'smooth'})。"},"pairs_with":["pattern-inline-validation"],"pitfalls":["所有欄位同時亮，分不出第一個在哪"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/state-feedback.md〈Form Submission Error〉"}],"verified":false},
  {"id":"pattern-spinner","name":"等速轉圈的載入","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["示範等待、處理中"],"avoid_when":["等待本身不是重點時：直接跳過，不要讓觀眾陪等"],"viewer_sees":"一個圓弧等速旋轉，可以再加很慢的明暗呼吸。","timing":{"seconds":[1.0,1.5],"ease":"線性（這是少數該用線性的地方）","beats":"無"},"how":{"code_animation":"tl.to(spinner,{duration:1.2*n,ease:'none',rotation:360*n},t)，n 是整數圈數，算到這一格結束為止（不可用無限重複）；呼吸 2–3 秒一輪。影片裡等待畫面不超過 2 秒。","live_footage":null,"slides_web":"CSS：animation: spin 1.2s linear infinite。"},"pairs_with":["pattern-payment-success","pattern-skeleton-shimmer"],"pitfalls":["用減速曲線轉圈，一頓一頓的","影片裡用 repeat:-1"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"our_rule":"hyperframes/references/gsap.md:57、108（不可無限重複）","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/state-feedback.md〈Loading States〉Spinner、patterns/ambient-continuous.md〈Continuous Rotation〉"}],"verified":false},
  {"id":"pattern-skeleton-shimmer","name":"灰塊上掃過一道光","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["示範內容載入前的版位；高級感的點綴；「新」標籤","資料載入中"],"avoid_when":["內容馬上就到（少於 0.3 秒就不必）","載入不到 0.3 秒"],"viewer_sees":"灰色的版位方塊上，一道淡淡的光由左掃到右，停一下再掃一次。","timing":{"seconds":[1.5,2.5],"ease":"線性或正弦","beats":"無"},"how":{"code_animation":"灰塊上疊一條斜向漸層（透明 → 30–40% → 透明），補間 xPercent 從 -100 到 200，1.5–2 秒一次；底色透明度 10–20%。當點綴用時每次之間停 2–5 秒。漸層兩端用目標色的 0 透明，不寫 transparent（既有轉場規則）。","live_footage":null,"slides_web":"CSS：background: linear-gradient(...); background-size:200%; animation 1.6s linear infinite。"},"pairs_with":["pattern-dashboard-load","pattern-spinner","web-media-lazy-blur-up","pattern-grid-cards-stagger"],"pitfalls":["光太亮太快，像警示燈","版位和真實內容尺寸不同，載入後版面跳","掃光太亮"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。","併入「內容載入前的灰色版位」（web-taxonomy）：該來源的數值是 1.2–2.0 秒、線性"],"element":"版面與頁面","trigger":"循環待機","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/state-feedback.md〈Skeleton〉、patterns/ambient-continuous.md〈Shimmer / Gleam〉"},{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["layout-skeleton-loading"],"verified":false},
  {"id":"pattern-indeterminate-bar","name":"不知道多久的來回條","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["示範處理中但沒有確切進度"],"avoid_when":["有確切進度時"],"viewer_sees":"一小段亮條在軌道裡來回滑動、時長時短，不慌不忙。","timing":{"seconds":[1.5,2.5],"ease":"兩端緩","beats":"無"},"how":{"code_animation":"亮條的 x 與 scaleX 在時間軸上做有限次數的來回（yoyo 加算好的 repeat），一輪 1.5–2.5 秒。","live_footage":null,"slides_web":"CSS：@keyframes 同時改 left 與 width 的等效 transform，1.8s ease-in-out infinite。"},"pairs_with":["pattern-spinner"],"pitfalls":["來回太快顯得焦躁"],"caution":["loop"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/state-feedback.md〈Indeterminate〉"}],"verified":false},
  {"id":"pattern-warning-state","name":"警示邊框加圖示提醒","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["需要注意但還不是錯誤"],"avoid_when":["真的出錯（用錯誤搖晃）"],"viewer_sees":"邊框變成警示色，警示圖示放大出現、可以慢慢脈動，說明文字接著淡入。","timing":{"seconds":[0.15,0.4],"ease":"減速，圖示帶很小的回彈","beats":"無"},"how":{"code_animation":"邊框顏色 0.15 秒；圖示 scale 進場 0.15 秒；文字延遲 0.05 秒淡入 0.2 秒；圖示脈動 2–3 秒一輪（正弦），最多兩輪。","live_footage":null,"slides_web":"CSS 過渡加一個慢的 pulse 動畫。"},"pairs_with":["ambient-breathing-pulse"],"pitfalls":["脈動不停，觀眾一直被拉走"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/state-feedback.md〈Warning State〉"}],"verified":false},
  {"id":"pattern-disabled-enabled","name":"停用變淡啟用變亮","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["示範按鈕或欄位從不能用變成可以用"],"avoid_when":["狀態改變不是因為觀眾剛看到的那個操作"],"viewer_sees":"不能用的東西變半透明；條件滿足時它亮回來，微微放大一下。","timing":{"seconds":[0.2,0.2],"ease":"兩端緩","beats":"啟用的瞬間對在旁白說「現在可以」"},"how":{"code_animation":"停用 tl.to(el,{duration:0.2,opacity:0.55,scale:0.98})；啟用回到 1 與 1。透明度範圍 0.5–0.6。","live_footage":null,"slides_web":"CSS：[disabled]{opacity:.55}，transition 0.2s。"},"pairs_with":["pattern-button-press"],"pitfalls":["停用狀態太淡，字看不見"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/state-feedback.md〈Disabled / Enabled〉"}],"verified":false},
  {"id":"pattern-focus-states","name":"焦點框套上去","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["示範鍵盤操作、目前選到哪一項"],"avoid_when":["用滑鼠或觸控操作的示範（焦點框只在鍵盤操作時出現）"],"viewer_sees":"一個框從略小放大套在被選到的元素外面，卡片被選到時微微浮起。","timing":{"seconds":[0.1,0.15],"ease":"減速","beats":"無"},"how":{"code_animation":"焦點框 fromTo scale:0.95→1、opacity 0→1（0.15 秒；影片放到 0.25 秒）；卡片 scale 到 1.01 加影子。","live_footage":null,"slides_web":"CSS：:focus-visible 的 outline 加 transition；鍵盤切換要在 0.1 秒內；減少動態時仍要看得到框。"},"pairs_with":["pattern-hover-states"],"pitfalls":["只靠顏色差異表示焦點"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/state-feedback.md〈Focus States〉"}],"verified":false},
  {"id":"pattern-nav-items-stagger","name":"導覽列項目從側邊滑入","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["示範選單打開、側欄出現"],"avoid_when":["導覽列一直都在畫面上，不是剛打開的"],"viewer_sees":"選單項目從側邊很快地一個接一個滑進來。","timing":{"seconds":[0.18,0.3],"ease":"減速","beats":"無"},"how":{"code_animation":"每項 0.18 秒（影片 0.3 秒）、間隔 0.03–0.05 秒、整串 0.3 秒內。","live_footage":null,"slides_web":"CSS：translateX(-12px) → 0，delay 遞增 40ms。"},"pairs_with":["pattern-dropdown-open"],"pitfalls":["項目多就拖長"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/multi-element.md〈Navigation Items〉"}],"verified":false},
  {"id":"pattern-modal-with-content","name":"對話框先到內容依序出現","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["示範彈出視窗、確認框、詳細資訊層","側邊選單、設定面板、詳細資訊"],"avoid_when":["內容只有一句話（整個對話框一起到，不分層）"],"viewer_sees":"背景先變暗，對話框由略小放大出現，標題、內文、按鈕照閱讀順序接著淡入，關閉鈕最後。","timing":{"seconds":[0.4,0.6],"ease":"減速","beats":"無"},"how":{"code_animation":"時間表（秒）：0 背景變暗 0.2 → 0.05 對話框 scale 0.95→1 加淡入 0.3 → 0.2 標題 → 0.28 內文 → 0.35 按鈕 → 0.4 關閉鈕（各 0.15–0.2）。","live_footage":null,"slides_web":"CSS：dialog 與 ::backdrop 各自 transition；內容用遞增的 delay。"},"pairs_with":["pattern-scale-in","pr-staging-one-focus","pattern-accordion","pattern-button-press"],"pitfalls":["內容比外框早到","背景沒變暗","背景內容還能捲動","關閉比打開慢"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。","併入「抽屜或對話框滑出來」（web-taxonomy）：該來源的數值是 0.25–0.45 秒、進 power3.out、出 power3.in"],"element":"版面與頁面","trigger":"切換","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/multi-element.md〈Modal with Content〉、director/choreography.md〈Modal Open〉"},{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["layout-modal-drawer"],"verified":false},
  {"id":"pattern-tab-switch","name":"分頁底線滑過去換內容","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["示範切換分頁、分類、時間區間","分頁內容、輪播步驟"],"avoid_when":["分頁之間沒有左右順序關係（改用原地淡換）"],"viewer_sees":"底線滑到新的分頁下方，舊內容淡掉，新內容從分頁的方向滑進來，裡面的元素再依序出現。","timing":{"seconds":[0.25,0.45],"ease":"底線兩端緩；新內容減速","beats":"無"},"how":{"code_animation":"0 秒底線 x 與 scaleX 補間 0.25 秒（power2.inOut），同時舊內容淡出 0.15 秒 → 0.1 新內容從切換方向滑入 0.2 秒 → 0.15 內部元素 stagger 0.04 秒。","live_footage":null,"slides_web":"CSS：一個絕對定位的指示條用 transform 移動；內容交叉淡化。"},"pairs_with":["pr-direction-has-meaning","web-nav-sliding-highlight"],"pitfalls":["新內容的方向和分頁位置相反","方向和分頁的左右位置相反","容器高度在切換時跳動"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。","併入「切換分頁時內容左右交替」（web-taxonomy）：該來源的數值是 0.25–0.4 秒、出 power2.in、進 power3.out"],"element":"版面與頁面","trigger":"切換","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/multi-element.md〈Tab Switch〉"},{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["layout-tab-content-swap"],"verified":false},
  {"id":"pattern-accordion","name":"手風琴展開與收合","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["常見問題、分段說明逐段打開","常見問題、可收合的說明"],"avoid_when":["展開的內容很長，會把後面全推出畫面"],"viewer_sees":"箭頭轉向，內容區往下展開、文字接著淡入，下面的項目平順地被推開；收合時反過來、快一點。","timing":{"seconds":[0.2,0.3],"ease":"展開減速、收合加速","beats":"展開對在旁白講到這一段"},"how":{"code_animation":"箭頭旋轉 0.15 秒；內容區用 clipPath 或外層 scaleY 展開 0.25 秒；文字在 0.05 秒後淡入 0.2 秒；下方項目同時 y 位移 0.2 秒。","live_footage":null,"slides_web":"CSS：grid-template-rows 0fr→1fr 過渡 0.25s；或 details 元素加 interpolate-size。"},"pairs_with":["pattern-dropdown-open","pattern-modal-with-content"],"pitfalls":["下方項目瞬間跳開","文字在展開途中被壓扁","用 height:auto 無法過渡","內容被壓扁"],"caution":["clip-path"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。","併入「段落展開把下面推開」（web-taxonomy）：該來源的數值是 0.2–0.35 秒、展開 power2.out、收合 power2.in"],"element":"版面與頁面","trigger":"切換","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/multi-element.md〈Accordion〉"},{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["layout-accordion"],"verified":"2026-12-30","verified_how":["code_animation"],"verify_note":"照條目的 0.15–0.25 秒做，抽格正常。這是介面的速度；影片裡要讓觀眾看清楚時放慢到約兩倍。"},
  {"id":"pattern-drag-and-drop","name":"拿起來放下去的拖放","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["示範重新排序、把東西拖到另一區","待辦排序、欄位調整、播放清單"],"avoid_when":["排序的結果才是重點、過程不重要（直接用換位置的動畫）"],"viewer_sees":"被拿起的東西微微放大浮起、影子變深，其他項目讓出位置；放下時落回原大小，空隙合起來。","timing":{"seconds":[0.15,0.4],"ease":"拿起減速、放下減速","beats":"放下對一個短音"},"how":{"code_animation":"拿起 tl.to(item,{duration:0.15,scale:1.03})，加深影子；其他項目位移 0.2 秒；拖曳路徑帶一點弧度；放下 scale 回 1（0.2 秒），空隙 0.2 秒合起。影片示範要有游標或手指的圖示帶著走。","live_footage":null,"slides_web":"JS：Pointer 事件加 FLIP；開始拖曳的回應在 0.05 秒內。"},"pairs_with":["pattern-transfer-out","pr-arcs-not-straight-lines","web-layout-flip-reorder"],"pitfalls":["其他項目瞬間跳位","只能用滑鼠排序"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。","併入「拖動項目重新排序」（web-taxonomy）：該來源的數值是 0.15–0.3 秒、讓位 power2.out；放下 power3.out"],"element":"游標","trigger":"拖曳手勢","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/multi-element.md〈Drag and Drop〉"},{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["drag-reorder-list"],"verified":false},
  {"id":"pattern-list-item-added","name":"新項目插進清單","kind":"ui-demo","media":["code-animation","slides","web"],"use_when":["示範新增一筆資料、收到新訊息"],"avoid_when":["一次新增很多筆（改用成批錯開進場）"],"viewer_sees":"原有的項目一起往下讓出空位，新項目從上方滑下淡入，落定時微微彈一下。","timing":{"seconds":[0.25,0.4],"ease":"讓位用兩端緩；新項目減速","beats":"新項目落定對提示音"},"how":{"code_animation":"原項目 tl.to y:'+=H'（0.2 秒 power2.inOut）；新項目延遲 0.05 秒 fromTo y:-H→0、opacity 0→1（0.25 秒），落定回彈 3–5%。","live_footage":null,"slides_web":"CSS：FLIP 或 grid 動畫；新項目加進場 class。"},"pairs_with":["pattern-toast-dismiss","pr-overshoot-budget"],"pitfalls":["新項目先出現、舊的才讓位，會重疊"],"caution":["overshoot"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/director/choreography.md〈List Update (item added)〉"}],"verified":false}
 ]
}
AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_UI_DEMO_JSON_73262672B7

# motion-craft/assets/catalog/web-motion.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/web-motion.json")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/assets/catalog/web-motion.json" <<'AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_WEB_MOTION_JSON_A2EDC0E910'
{
 "kind": "web-motion",
 "count": 52,
 "entries": [
  {"id":"web-page-arrive-fade","name":"換頁時內容輕輕到位","kind":"web-motion","media":["slides","web"],"use_when":["單檔多頁（用 hash 切換）的網站或 HTML 簡報換頁","分頁或檢視切換"],"avoid_when":["真的整頁重新載入的網站（瀏覽器自己會處理）"],"viewer_sees":"切到新的一頁時，整頁內容從低 8–12 px、透明的狀態用不到半秒到位。舊頁直接消失，不做退場。","timing":{"seconds":[0.3,0.45],"ease":"ease-out 或 cubic-bezier(.2,.7,.2,1)","beats":"不對旁白；由導覽觸發"},"how":{"code_animation":null,"live_footage":null,"slides_web":"@keyframes pageIn{0%{transform:translateY(12px);opacity:0}100%{transform:none;opacity:1}}，新頁容器加 animation:pageIn .45s ease-out both。頁內小檢視切換用 0.32–0.42 秒、位移 6 px。換頁後把捲動位置歸零。"},"pairs_with":["web-scroll-reveal"],"pitfalls":["只做進場，不做退場；兩個都做會讓導覽變慢","@keyframes 只用在互動網頁；HyperFrames 影片裡不准用 CSS 動畫"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-ember-ebike-store、bs-gridpaper-beverage-brand-site、bs-royal-blue-pet-store、bs-mint-noir-saas-site、bs-tracklane-devtool-landing"}],"verified":false},
  {"id":"web-sticky-nav-condense","name":"往下捲後導覽列收窄貼頂","kind":"web-motion","media":["web"],"use_when":["首屏有大導覽列的長頁面","需要導覽一直可用但不佔空間"],"avoid_when":["頁面很短","導覽列本來就很細"],"viewer_sees":"一開始導覽列寬鬆、和頁面同色。往下捲超過一百多 px 後，它從上方滑下來變成一條較窄的深色列，貼在頂端；捲回最上面時恢復原狀。","timing":{"seconds":[0.25,0.3],"ease":"ease-out；滑入 0.3 秒、內距與底色變化 0.25–0.3 秒","beats":"不對旁白"},"how":{"code_animation":null,"live_footage":null,"slides_web":"捲動距離超過 110–140 px 時在導覽列加 class（scroll 事件用 passive，或在頁首放一個哨兵元素用 IntersectionObserver 偵測）。該 class 改 padding、背景與字色（transition .25s），並加一次 @keyframes{from{transform:translateY(-100%)}} 0.3s ease-out。"},"pairs_with":["web-page-arrive-fade"],"pitfalls":["狀態切換只在跨過門檻時做一次，不要每次 scroll 事件都改樣式","收窄後的高度變化不能讓頁面內容跳動（導覽列用 sticky，不佔版面高度變化）"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-ember-ebike-store、bs-gridpaper-beverage-brand-site、bs-royal-blue-pet-store（is-stuck）；其餘七個網站有同類的導覽列進場（nav-cap／nav-drop 約 0.3 秒）"}],"verified":false},
  {"id":"web-status-pulse-dot","name":"一顆小圓點緩緩發出光圈","kind":"web-motion","media":["code-animation","web"],"use_when":["標示「進行中、可預約、直播中」這類即時狀態","整頁只需要一個小小的活物"],"avoid_when":["頁面上已有其他持續動的東西","狀態其實不是即時的"],"viewer_sees":"一顆小圓點旁邊，一圈同色的光環每 1.2–2.2 秒從圓點擴出去並淡掉，一直重複，幅度很小。","timing":{"seconds":[1.2,2.2],"ease":"ease-out 或 ease-in-out；光環擴到 6–9 px 就淡完","beats":"不對旁白"},"how":{"code_animation":"影片裡用有限次數：tl.fromTo(ring,{opacity:0.75,scale:1},{duration:1.6,ease:'power2.out',repeat:依可見時長算出的次數,opacity:0,scale:2.8},t)。","live_footage":null,"slides_web":"@keyframes 把 box-shadow 從 0 0 0 0 帶色擴到 0 0 0 7–9px 透明，animation 1.2–2s infinite；或另放一個同大小的圓做 scale 1→2.8、opacity .75→0（1.6 秒）。減少動態時關掉。"},"pairs_with":["pr-reduced-motion-fallback"],"pitfalls":["一頁最多一顆","影片裡不用無限循環，次數照可見時長算"],"caution":["loop"],"sources":[{"key":"skillry","license":"MIT","ref":"skills/bs-lime-frame-designer-portfolio、bs-mono-designer-portfolio、bs-mint-noir-saas-site"}],"verified":false},
  {"id":"pattern-slide-in","name":"帶位移的滑入進場","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["一般內容出現：段落、卡片、清單項"],"avoid_when":["全片每個元素都用同一招"],"viewer_sees":"東西從旁邊一小段距離外滑進來，同時由淡變清楚，快出發慢落地。","timing":{"seconds":[0.2,0.35],"ease":"減速；俏皮用 back.out","beats":"落定對在旁白講到它的字"},"how":{"code_animation":"tl.fromTo(el,{opacity:0,y:30},{duration:0.6,ease:'power3.out',opacity:1,y:0},t)。位移量依性格：高級 15–25 px、專業 20–30、俏皮 30–50（回彈 10–15%）、衝勁 40–80（回彈 15–25%）；1920 寬的畫面可乘 1.5。影片格的秒數照既有規則放大（快動作 0.3–0.6 秒、一般進場 0.6 秒），位移量與比例照這裡。","live_footage":"字卡或貼圖疊層：ffmpeg overlay 的 x／y 用時間運算式從偏移量走到定位，同時 fade 進場；或先用 HTML 格算好透明影片再疊。","slides_web":"CSS：起始 transform: translateY(24px); opacity:0，進場時 transition 0.3s cubic-bezier(0.2,0,0,1)；簡報用「浮入」類進場。"},"pairs_with":["pr-stagger-budget","pattern-slide-out"],"pairs_hint":["輕的呼嘯聲或無聲"],"pitfalls":["位移太大變成飛進來","方向和內容意思不合（見 direction-has-meaning）"],"caution":["overshoot"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"our_rule":"hyperframes/references/gsap.md:28；hyperframes/references/gsap-easing-and-stagger.md:153","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/entrance-exit.md〈1. Direct Entrance〉"}],"verified":false},
  {"id":"pattern-scale-in","name":"由小放大的浮現進場","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["對話框、通知、提示、彈出層、重點徽章"],"avoid_when":["整頁內容","長文字"],"viewer_sees":"東西在原地從略小放大到正常大小，同時變清楚，像從畫面裡浮出來。","timing":{"seconds":[0.25,0.4],"ease":"減速；俏皮用 back.out","beats":"對在提示音或重音"},"how":{"code_animation":"tl.fromTo(el,{opacity:0,scale:0.92},{duration:0.5,ease:'power3.out',transformOrigin:'50% 50%',opacity:1,scale:1},t)。起始比例：高級 0.95–0.98、專業 0.90–0.95、俏皮 0.7–0.8（回彈 10–20%）、衝勁 0.5–0.7。回彈只加在 scale，透明度另用 power2.out。","live_footage":"疊層素材用 ffmpeg scale 加 overlay 做不精準；建議先算成透明影片再疊。","slides_web":"CSS：transform: scale(.94); opacity:0 → scale(1); opacity:1，0.3s；簡報用「縮放」進場。"},"pairs_with":["pr-staging-one-focus","pattern-collapse-out"],"pairs_hint":["彈出音"],"pitfalls":["起始比例太小像爆炸","transform-origin 沒設，從左上角長出來"],"caution":["overshoot"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/entrance-exit.md〈2. Emergent Entrance〉"}],"verified":false},
  {"id":"pattern-mask-reveal","name":"遮罩拉開的揭示進場","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["標題、圖片、圖表要有儀式感地出現"],"avoid_when":["內容很小","需要邊緣柔和的畫面"],"viewer_sees":"內容本身不動，一道邊界掃過去，掃到哪裡露到哪裡。","timing":{"seconds":[0.3,0.5],"ease":"減速","beats":"邊界掃完對在句尾"},"how":{"code_animation":"外層 overflow:hidden，內層 tl.fromTo(inner,{yPercent:135},{duration:0.8,ease:'expo.out',yPercent:0},t)；或補間 clipPath：inset(0 100% 0 0) → inset(0 0 0 0)。方向：由上往下最有戲、由左往右順閱讀、由中心往外聚焦、由邊往內有收束感。","live_footage":"ffmpeg：兩個畫面用 xfade 的 wipeleft／wiperight／circleopen；或對疊層做 crop 寬度隨時間變大。","slides_web":"CSS：clip-path: inset(...) 過渡 0.4s；簡報用「擦去」進場。"},"pairs_with":["pattern-slide-in"],"pitfalls":["中文字用旋轉加遮罩時角落會露出來：起始位移要夠（既有規則用 135%）"],"caution":["clip-path"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"our_rule":"code-animation-video/references/motion-design.md:55；hyperframes/references/motion.md:64","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/entrance-exit.md〈3. Reveal Entrance〉"}],"verified":false},
  {"id":"pattern-slide-out","name":"滑出去的退場","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["一般內容離開"],"avoid_when":["影片格的非最後一格：場間交接由轉場負責，不另做退場"],"viewer_sees":"東西慢起步、快離開，往一個方向滑出一小段同時變淡。","timing":{"seconds":[0.15,0.25],"ease":"加速","beats":"下一句開始前做完"},"how":{"code_animation":"tl.to(el,{duration:0.35,ease:'power3.in',opacity:0,y:-30},t)，之後在 t+0.35 用 tl.set 把它定為隱藏（既有規則：退場後要明確關掉）。位移 20–40 px。","live_footage":"疊層用 fade out 加 overlay 位移運算式。","slides_web":"CSS：transition 0.2s cubic-bezier(0.3,0,1,1)；簡報用「飛出」但距離設短。"},"pairs_with":["pattern-slide-in","pr-exit-entry-continuity"],"pitfalls":["退場比進場還長","滑到一半停住再消失"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"our_rule":"hyperframes/references/motion-principles.md:70-75；code-animation-video/references/motion-design.md:56","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/entrance-exit.md〈Exit 1. Direct Exit〉"}],"verified":false},
  {"id":"pattern-dissolve-out","name":"原地淡掉的退場","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["要安靜地離開、退到背景、兩個畫面交叉淡化"],"avoid_when":["重要狀態改變（不只靠透明度）"],"viewer_sees":"東西在原地慢慢變淡消失，最多微微縮小一點。","timing":{"seconds":[0.15,0.25],"ease":"加速","beats":"無"},"how":{"code_animation":"tl.to(el,{duration:0.3,ease:'power2.in',opacity:0,scale:0.98},t) 加結尾的隱藏設定。","live_footage":"ffmpeg fade=t=out 或 xfade=fade。","slides_web":"CSS：opacity 過渡 0.2s；簡報用「淡出」。"},"pairs_with":["pattern-scale-in"],"pitfalls":["用在重要的變化上，觀眾沒注意到它不見了"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/entrance-exit.md〈Exit 2. Dissolve Exit〉"}],"verified":false},
  {"id":"pattern-collapse-out","name":"縮小收掉的退場","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["刪除、關閉對話框、取消"],"avoid_when":["之後還要回來的東西（改用淡出或滑出，位置留著）"],"viewer_sees":"東西往自己的中心縮小一點同時變淡，像被收起來。","timing":{"seconds":[0.15,0.25],"ease":"加速","beats":"無"},"how":{"code_animation":"tl.to(el,{duration:0.3,ease:'power3.in',opacity:0,scale:0.9},t)；比例縮到 0.85–0.95 即可，不必縮到 0。","live_footage":null,"slides_web":"CSS：transform: scale(.9); opacity:0，0.2s。"},"pairs_with":["pattern-scale-in","pattern-list-item-added"],"pitfalls":["縮到 0 像被吸走，太戲劇"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/patterns/entrance-exit.md〈Exit 3. Collapse Exit〉"}],"verified":false},
  {"id":"pattern-card-entrance-premium","name":"卡片帶影子的落定進場","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["高級感的卡片、產品卡出場"],"avoid_when":["一次出現很多張卡（改用錯開）"],"viewer_sees":"卡片從下方一點點浮上來，路線微彎，影子晚一拍到，卡片落定後內容才淡入，旁邊的卡變暗一點。","timing":{"seconds":[0.3,0.6],"ease":"三次方減速","beats":"卡片落定對在產品名"},"how":{"code_animation":"卡片外層 fromTo y:20→0、opacity 0→1（0.6 秒、power3.out），中途 x 偏 10 px 再回來；影子層晚 0.05 秒；內容層在卡片落定後 0.1 秒淡入；其他卡 opacity 到 0.8。進場與慢放大要分在父子兩層（既有規則）。","live_footage":null,"slides_web":"CSS：卡片與影子各自 transition，內容加 transition-delay 0.1s。"},"pairs_with":["pr-follow-through-overlap","pr-staging-one-focus"],"pitfalls":["影子和卡片一起到，像貼紙"],"notes":["timing 的秒數是互動介面的數值；影片格照 how 裡換算過的秒數。"],"our_rule":"hyperframes/references/motion-principles.md:22-48（父子兩層的做法）","sources":[{"key":"motion-principles","license":"MIT","ref":"skills/motion-design/SKILL.md〈Common Patterns〉Card Entrance (Premium)"}],"verified":false},
  {"id":"web-text-chars-rise","name":"標題逐字浮上來","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["主標題、章節標題第一次出現","首屏只有一個很短的大標題（名字、一個詞）","作品集或個人頁的開場"],"avoid_when":["長段內文","一支片每個標題都用","標題超過一行","內文或次要標題（只給最大的那一行用）"],"viewer_sees":"標題的字一個接一個從下方浮上來變清楚，很快排成一行後完全靜止。","timing":{"seconds":[0.5,0.9],"ease":"expo.out 或 power3.out","beats":"最後一個字落定在旁白講完標題之前"},"how":{"code_animation":"把標題拆成每字一個 inline-block 的 span（中文逐字、英文逐詞），外層 overflow:hidden。tl.fromTo(chars,{opacity:0,yPercent:120},{duration:0.6,ease:'expo.out',stagger:0.04,opacity:1,yPercent:0},t)。整串錯開總長不超過 0.5 秒，字多就改逐詞。落定後不再動。","live_footage":"字卡先在 HTML 格算成透明影片再疊；ffmpeg drawtext 做不出逐字錯開。","slides_web":"CSS：每個 span 設 --i，animation-delay: calc(var(--i)*40ms)；@keyframes 由 translateY(110%) 到 0。簡報用「逐字」的浮入並把字間延遲調到 5% 左右。"},"pairs_with":["web-text-line-mask-reveal","sc-blur-slide","pr-reduced-motion-fallback"],"pairs_hint":["輕的呼嘯聲"],"pitfalls":["拆字破壞斷行：先自己定好斷行再拆","阿拉伯文等連寫文字不可逐字拆","字還在動就要人讀","拆字後要保留無障礙名稱","中文逐字可以，但整行控制在八個字內；更長改逐詞"],"notes":["併入「首屏大標逐字升起」（skillry）：該來源的數值是 0.8–1.2 秒、cubic-bezier(.2,.7,.1,1)、每字 0.8 秒；字間延遲 45 ms＋起始 80 ms"],"element":"文字","trigger":"進場","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"},{"key":"skillry","license":"MIT","ref":"skills/bs-mono-designer-portfolio（data-stagger）"}],"aliases":["text-chars-rise","web-hero-letter-stagger"],"verified":false},
  {"id":"web-text-line-mask-reveal","name":"一行字從遮罩後升起","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["多行標題、段落小標"],"avoid_when":["字很小或行數超過三行（遮罩揭示看不出來）"],"viewer_sees":"每一行字像從一條看不見的橫線後面升上來，一行接一行。","timing":{"seconds":[0.6,1.0],"ease":"expo.out","beats":"一行對旁白的一個子句"},"how":{"code_animation":"每行包一層 overflow:hidden，內層 tl.fromTo(line,{rotation:3,yPercent:135},{duration:0.8,ease:'expo.out',stagger:0.1,rotation:0,yPercent:0},t)。","live_footage":"和程式動畫欄相同：先算成透明底影片，再疊到實拍上。","slides_web":"CSS：外層 overflow:hidden，內層 transform 過渡；簡報用「擦去（由下）」逐行。"},"pairs_with":["web-text-chars-rise","web-text-highlight-sweep"],"pitfalls":["行高太緊，遮罩切到字的上緣或下緣","自動斷行後行數不固定：先定好每行內容"],"element":"文字","trigger":"進場","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["text-line-mask-reveal"],"verified":"2026-12-30","verified_how":["code_animation"],"verify_note":"check 會報 container_overflow 警告（內層在遮罩外），這是這個做法的原理，屬於預期。"},
  {"id":"web-text-typewriter","name":"打字機逐字打出來","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["程式碼、指令、對話輸入、搜尋框示範"],"avoid_when":["一般標題（太慢）","很長的句子"],"viewer_sees":"字一個一個打出來，後面跟著閃爍的游標，打完游標再閃幾下。","timing":{"seconds":[0.8,3.0],"ease":"steps（不內插）","beats":"打字聲可以隔幾個字響一次，不必每字都響"},"how":{"code_animation":"每字約 0.035 秒，用時間軸上的 set 逐字顯示（或補間一個代理數字再取整數決定顯示幾個字），游標約每秒閃 2.4 次，同樣用時間軸的 set 排。不用計時器。","live_footage":"和程式動畫欄相同：先算成透明底影片，再疊到實拍上。","slides_web":"CSS：width 用 steps(n) 動畫配合等寬字；或 JS 逐字加入。"},"pairs_with":["web-text-scramble-decode"],"pairs_hint":["鍵盤聲"],"pitfalls":["用 setTimeout 做，算圖時不會動","中文加等寬字寬度算錯"],"element":"文字","trigger":"進場","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["text-typewriter"],"verified":false},
  {"id":"web-text-scramble-decode","name":"亂碼逐漸解成正確的字","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["科技、資安、解碼、揭曉答案的時刻"],"avoid_when":["嚴肅內容的內文","中文長句（亂碼字集難看）"],"viewer_sees":"一串亂跳的字元由左到右一個個定下來，變成正確的詞。","timing":{"seconds":[0.6,1.5],"ease":"線性推進","beats":"最後一個字定下來對在重音"},"how":{"code_animation":"代理物件的進度從 0 到 1；onUpdate 裡前 n 個字顯示正確字、其餘從字集取字（用帶種子的隨機，並以進度決定換字的節奏，約每 0.05 秒換一次）。字集用和目標同寬的字元避免抖動。","live_footage":"和程式動畫欄相同：先算成透明底影片，再疊到實拍上。","slides_web":"JS：requestAnimationFrame 逐格替換 textContent；用等寬字或 font-variant-numeric: tabular-nums。"},"pairs_with":["web-text-typewriter"],"pitfalls":["寬度不一的字造成整行左右抖","沒帶種子，每次算圖不同"],"element":"文字","trigger":"進場","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["text-scramble-decode"],"verified":false},
  {"id":"web-text-count-up","name":"數字從零跳到目標值","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["成果數字、統計、金額、百分比","成果數字、統計帶、關鍵指標","一排二到四個大數字"],"avoid_when":["數字本身不是重點","小數位很多的精確值","數字需要精確閱讀的表格","數字很小（個位數數上去沒有意義）"],"viewer_sees":"數字快速往上跑，接近目標時慢下來，停在正確的值；可同時微微放大再回來。","timing":{"seconds":[0.8,1.6],"ease":"power2.out 或 expo.out","beats":"停下的那一格對在旁白說出數字"},"how":{"code_animation":"tl.to(proxy,{duration:1.2,ease:'power2.out',onUpdate:()=>el.textContent=Math.round(proxy.v).toLocaleString(),v:目標},t)，建構時先寫一次初值。數字用等寬數字。目標值必須是腳本裡的數字。","live_footage":"先算成透明影片再疊。","slides_web":"JS 計數加 font-variant-numeric: tabular-nums；進入視窗時才開始。"},"pairs_with":["web-text-highlight-sweep","web-scroll-reveal","cm-cards-accumulate-counter"],"pairs_hint":["結尾一個短促的落定音"],"pitfalls":["非等寬數字造成整行抖動","跑太久，觀眾等","最後停的值和旁白不一樣","用等寬數字（font-variant-numeric:tabular-nums），否則寬度會抖","終值寫在 HTML 裡當備援，不要只存在 JS 裡"],"notes":["併入「數字捲到才從零數上去」（skillry）：該來源的數值是 1.2–1.6 秒、三次方減速（1-(1-p)^3）：開頭跳得快，接近終點慢下來，眼睛才抓得到最後的值"],"element":"文字","trigger":"進場","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"},{"key":"skillry","license":"MIT","ref":"skills/bs-lime-frame-designer-portfolio、bs-marker-doodle-brand-studio、bs-mint-noir-saas-site、bs-sticker-gifting-app-landing"}],"aliases":["text-count-up","web-count-up-on-visible"],"verified":"2026-12-30","verified_how":["code_animation"]},
  {"id":"web-text-highlight-sweep","name":"螢光筆劃過關鍵詞","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["一句話裡只有一個詞是重點"],"avoid_when":["一句裡想強調三個以上"],"viewer_sees":"一道色塊從左到右刷過關鍵詞的底部或整個字背後，像用螢光筆畫線。","timing":{"seconds":[0.3,0.5],"ease":"power2.out","beats":"刷過的時間對在旁白念到那個詞"},"how":{"code_animation":"關鍵詞後面放一個絕對定位的色塊，tl.fromTo(bar,{scaleX:0},{duration:0.4,ease:'power2.out',transformOrigin:'left center',scaleX:1},t)。顏色用主題的強調色。","live_footage":"和程式動畫欄相同：先算成透明底影片，再疊到實拍上。","slides_web":"CSS：background: linear-gradient(...) no-repeat; background-size: 0% 40% → 100% 40%，transition 0.4s。"},"pairs_with":["web-text-chars-rise","web-text-count-up"],"pitfalls":["色塊蓋住字降低對比","到處都畫，等於沒畫"],"element":"文字","trigger":"切換／強調","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["text-highlight-sweep"],"verified":false},
  {"id":"web-text-word-rotator","name":"句子裡一個詞輪流換","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["同一句話套用到幾個對象或情境（給老師、給學生、給家長）"],"avoid_when":["輪替的詞長短差很多","要人仔細讀的句子"],"viewer_sees":"句子其他部分不動，其中一個詞往上滑走、下一個從下方補上，換幾個之後停在最後一個。","timing":{"seconds":[0.4,0.6],"ease":"power3.inOut","beats":"每個詞停留至少 1 秒；影片裡換的時機對旁白"},"how":{"code_animation":"詞放在固定高度、overflow:hidden 的容器裡，直向排列；tl.to(list,{duration:0.5,ease:'power3.inOut',yPercent:-100*i/詞數},t_i)（yPercent 以整個清單的高度為準，四個詞就是每次 -25；寫成 -100*i 第一次換詞後整個詞會消失）。容器寬度取最長的詞。每個詞都要是腳本裡有的。","live_footage":"和程式動畫欄相同：先算成透明底影片，再疊到實拍上。","slides_web":"CSS：@keyframes 分段位移；或 JS 定時切換 class。"},"pairs_with":["web-text-highlight-sweep"],"pitfalls":["容器寬度跟著變，整句左右跳","換太快讀不到"],"element":"文字","trigger":"循環待機","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["text-word-rotator"],"verified":"2027-01-01","verified_how":["code_animation"],"verify_note":"2027-01-01 實跑：原寫法 yPercent:-100*i 是以整個清單的高度為準，第一次換詞整個清單就移出容器，之後都是空的；改成除以詞數後每次剛好移一個詞。"},
  {"id":"web-text-marquee","name":"一行字持續橫向捲動","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["合作夥伴名單、關鍵詞帶、裝飾性的大字背景","合作對象、使用工具、關鍵詞的展示帶","內容多到一排放不下、又不需要逐一細讀"],"avoid_when":["必須讀完的資訊","容易頭暈的觀眾","需要逐一閱讀的重要資訊","項目少於六個（直接排好就好）"],"viewer_sees":"一行重複的字或標誌等速由右往左不間斷地流過。","timing":{"seconds":[10,40],"ease":"線性","beats":"無"},"how":{"code_animation":"內容複製兩份接在一起，tl.to(track,{duration:這一格的長度對應的距離,ease:'none',xPercent:-50},0)；速度每秒約 40–80 px。字的內容要有依據，不自己編名單。","live_footage":"ffmpeg drawtext 的 x 用時間運算式做跑馬燈，或疊算好的透明影片。","slides_web":"CSS：animation: marquee 30s linear infinite；滑過時暫停；減少動態時停住。"},"pairs_with":["ambient-gradient-shift","pr-reduced-motion-fallback"],"pitfalls":["接縫處跳一下：兩份內容寬度要完全相同","速度太快","放別人的標誌要有使用權；沒有就用文字名稱","不要快到讀不到，也不要和頁面上其他持續動的東西同時出現"],"notes":["併入「標誌或關鍵詞橫向慢流」（skillry）：該來源的數值是 32–46 秒、linear；一輪 32–46 秒，慢到可以讀"],"element":"文字","trigger":"循環待機","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"},{"key":"skillry","license":"MIT","ref":"skills/bs-lime-frame-designer-portfolio、bs-tracklane-devtool-landing"}],"aliases":["text-marquee","web-logo-marquee"],"verified":false},
  {"id":"web-button-fill-sweep","name":"滑過時底色掃進來","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["主要行動按鈕、導覽連結"],"avoid_when":["一頁有很多個相鄰按鈕"],"viewer_sees":"游標移上去時，另一個顏色從一側或從底部滑進來填滿按鈕，文字同時反色。","timing":{"seconds":[0.25,0.4],"ease":"power2.out 進、power2.in 出","beats":"無"},"how":{"code_animation":"按鈕 overflow:hidden，內放一層色塊：tl.fromTo(fill,{yPercent:101},{duration:0.35,ease:'power2.out',yPercent:0},t)，同時補間文字顏色。","live_footage":null,"slides_web":"CSS：::before 色塊 transform: translateY(101%) → 0；文字用 mix-blend-mode 或同步改色。"},"pairs_with":["pattern-button-press"],"pitfalls":["文字與底色對比在過渡途中掉到看不清","邊緣露一條線：位移多留 1%"],"element":"按鈕","trigger":"懸停與點擊","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["button-fill-sweep"],"verified":false},
  {"id":"web-button-magnetic","name":"按鈕被游標吸過去","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["作品集、品牌頁的少數主要按鈕"],"avoid_when":["表單與工具型介面","觸控裝置"],"viewer_sees":"游標靠近時按鈕朝游標偏一點，離開後彈回原位。","timing":{"seconds":[0.2,0.6],"ease":"跟隨用 power3.out；彈回可略帶回彈","beats":"無"},"how":{"code_animation":"影片示範：游標路徑經過時，按鈕 x、y 朝游標方向補間距離的 20–30%（上限約 12 px），游標離開後 0.5 秒回原位。","live_footage":null,"slides_web":"JS：pointermove 算出相對中心的偏移乘 0.2–0.3，用 gsap.quickTo 或 CSS 變數加 transition；離開時歸零。"},"pairs_with":["web-cursor-follower"],"pitfalls":["吸太遠，按鈕跑離游標點不到","一頁每個按鈕都有"],"element":"按鈕","trigger":"懸停與點擊","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["button-magnetic"],"verified":false},
  {"id":"web-button-ripple","name":"點擊處散開一圈漣漪","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["需要明確觸控回饋的介面"],"avoid_when":["影片裡當作一般強調（既有規則視點擊光圈為套版痕跡，只在介面示範用）"],"viewer_sees":"從點下去的位置散開一個半透明的圓，擴大同時淡掉。","timing":{"seconds":[0.4,0.6],"ease":"power2.out","beats":"對點擊音"},"how":{"code_animation":"在點擊座標放一個圓：tl.fromTo(dot,{opacity:0.35,scale:0},{duration:0.5,ease:'power2.out',opacity:0,scale:1},t)，圓的直徑取按鈕對角線的兩倍，按鈕 overflow:hidden。","live_footage":null,"slides_web":"JS 在 pointerdown 座標插入 span，CSS @keyframes 放大淡出後移除。"},"pairs_with":["pattern-button-press"],"pitfalls":["漣漪超出按鈕範圍","顏色太實遮住文字"],"element":"按鈕","trigger":"懸停與點擊","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["button-ripple"],"verified":false},
  {"id":"web-form-floating-label","name":"欄位提示字浮到上方","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["輸入框示範、表單頁"],"avoid_when":["欄位本來就有固定在上方的標籤"],"viewer_sees":"點進輸入框時，框裡的提示字縮小並移到框的上緣，框線換成強調色。","timing":{"seconds":[0.15,0.25],"ease":"power2.out","beats":"無"},"how":{"code_animation":"tl.to(label,{duration:0.2,transformOrigin:'left top',scale:0.8,y:-22},t)，同時補間邊框顏色。","live_footage":null,"slides_web":"CSS：input:focus + label, input:not(:placeholder-shown) + label {transform: translateY(-22px) scale(.8)}。"},"pairs_with":["pattern-checkmark-success"],"pitfalls":["有值但失焦時提示字掉回來蓋住內容"],"element":"表單與控制項","trigger":"懸停與點擊","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["form-floating-label"],"verified":false},
  {"id":"web-nav-sliding-highlight","name":"選單的底塊滑到新選項","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["分段控制、分頁列、導覽列的目前位置"],"avoid_when":["選項會換行的版面"],"viewer_sees":"一塊底色或一條底線從原本的選項滑到新選的選項底下，寬度跟著新選項調整。","timing":{"seconds":[0.25,0.4],"ease":"power3.out 或 power2.inOut","beats":"無"},"how":{"code_animation":"一個絕對定位的指示塊，量出兩個選項的位置與寬度後 tl.to(pill,{duration:0.35,transformOrigin:'left',scaleX:w2/w1,x:x2},t)；文字顏色同時交換。","live_footage":null,"slides_web":"JS 量 getBoundingClientRect 寫進 CSS 變數，指示塊 transition: transform .3s, width .3s；或用錨點定位。"},"pairs_with":["pattern-toggle-switch","pattern-tab-switch"],"pitfalls":["視窗改變大小後指示塊位置沒更新","用 scaleX 時圓角被拉扁：改成補間 width 或用九宮格作法"],"element":"表單與控制項","trigger":"切換","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["nav-sliding-highlight"],"verified":false},
  {"id":"web-form-slider-scrub","name":"拖滑桿畫面跟著連續變","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["讓人調一個參數看結果：價格試算、前後對比、數學互動"],"avoid_when":["參數只有兩三個離散的值（改用切換鈕）"],"viewer_sees":"拖動滑桿時，數字和圖形立刻且連續地跟著變，放開後滑鈕輕輕落定。","timing":{"seconds":[0.0,0.3],"ease":"拖曳中不加緩動（直接跟手）；放開後 power3.out","beats":"無"},"how":{"code_animation":"影片示範：用一條補間推動代理值，onUpdate 同時更新滑鈕位置、數字與圖形，三者共用同一個值。","live_footage":null,"slides_web":"input[type=range] 的 input 事件更新 CSS 變數；圖形用變數計算，不另開動畫時鐘。"},"pairs_with":["web-text-count-up"],"pitfalls":["圖形另外加 transition，變成慢半拍跟不上手"],"element":"表單與控制項","trigger":"拖曳手勢","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["form-slider-scrub"],"verified":false},
  {"id":"web-card-hover-lift","name":"卡片滑過時浮起來","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["可點的卡片清單","可點的卡片、作品格、商品格","要讓人知道「這個可以點」"],"avoid_when":["不可點的資訊卡","觸控為主的頁面（沒有滑過這件事）","不可點的純展示區塊"],"viewer_sees":"游標移上去時卡片往上浮一點、影子變深變大，離開時慢一點落回去。","timing":{"seconds":[0.15,0.3],"ease":"power2.out","beats":"無"},"how":{"code_animation":"示範時 tl.to(card,{duration:0.25,y:-6},t)，影子層 opacity 同步加深（影子用獨立的層補間透明度，不補間 box-shadow）。","live_footage":null,"slides_web":"CSS：transition: transform .2s; :hover{transform:translateY(-4px)}；影子用 ::after 疊一層較深的陰影改 opacity。"},"pairs_with":["web-card-tilt-3d","pattern-grid-cards-stagger","web-scroll-reveal"],"pitfalls":["直接補間 box-shadow 造成掉格","浮起時底部露出縫讓游標離開又進入，一直閃","放大不超過 1.05，旋轉不超過 2 度","只動 transform 與 box-shadow，不動寬高"],"notes":["併入「滑過卡片抬起圖片微動」（skillry）：該來源的數值是 0.2–0.55 秒、卡片 0.2–0.3 秒；圖片 0.5–0.55 秒，比卡片慢，形成兩層節奏"],"element":"卡片與群組","trigger":"懸停與點擊","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"},{"key":"skillry","license":"MIT","ref":"skills/bs-gridpaper-beverage-brand-site、bs-marker-doodle-brand-studio、bs-royal-blue-pet-store、bs-ember-ebike-store、bs-green-pharmacy-storefront（卡片與按鈕的 hover）"}],"aliases":["card-hover-lift","web-hover-lift-nudge"],"verified":false},
  {"id":"web-card-tilt-3d","name":"卡片跟著游標傾斜","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["產品卡、會員卡、作品封面這類主視覺"],"avoid_when":["文字很多的卡片","清單裡每一張都做"],"viewer_sees":"游標在卡片上移動時，卡片朝游標的方向微微傾斜，表面有一道光跟著移動。","timing":{"seconds":[0.1,0.5],"ease":"跟隨用 power3.out","beats":"無"},"how":{"code_animation":"外層設 transformPerspective 約 900–1200，依游標在卡片上的相對位置補間 rotationY 正負 8 度、rotationX 正負 6 度；一層放射狀高光跟著位置移動。影片裡用一段預設的游標路徑驅動。","live_footage":null,"slides_web":"JS：pointermove 把相對位置寫進 CSS 變數，transform: perspective(1000px) rotateX() rotateY()；離開時 0.5 秒回正。"},"pairs_with":["web-card-hover-lift","web-bg-cursor-spotlight"],"pitfalls":["傾斜角太大，字變形難讀","perspective 寫在會被 GSAP 補間的同一個元素上"],"caution":["3d"],"element":"卡片與群組","trigger":"懸停與點擊","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["card-tilt-3d"],"verified":false},
  {"id":"web-card-flip","name":"卡片翻到背面","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["題目與答案、正反兩面資訊、前後對照"],"avoid_when":["兩面高度不同"],"viewer_sees":"卡片繞垂直軸翻轉半圈，背面的內容轉到正面。","timing":{"seconds":[0.5,0.8],"ease":"power2.inOut","beats":"翻到一半（側面最薄）對在揭曉的字前一刻"},"how":{"code_animation":"外層設 transformPerspective，內層 transformStyle:'preserve-3d'，正反兩面各自 backfaceVisibility:'hidden'，背面預先 rotationY:180；tl.to(inner,{duration:0.7,ease:'power2.inOut',rotationY:180},t)。","live_footage":null,"slides_web":"CSS：.inner{transition:transform .6s;transform-style:preserve-3d} .flipped .inner{transform:rotateY(180deg)}。"},"pairs_with":["web-card-expand-shared"],"pitfalls":["忘了隱藏背面，翻到一半看到鏡像的字","外層加了 overflow:hidden 或 opacity 把立體壓平"],"caution":["3d"],"element":"卡片與群組","trigger":"切換","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["card-flip"],"verified":false},
  {"id":"web-card-expand-shared","name":"小卡放大成整頁內容","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["從清單點進詳細頁、縮圖放大"],"avoid_when":["兩個畫面沒有共同元素"],"viewer_sees":"被點的卡片直接從原位置放大成整個版面，裡面的圖片延續過去，其他卡片淡掉，新內容再依序出現。","timing":{"seconds":[0.4,0.65],"ease":"power2.inOut","beats":"放大完成對在旁白開始講細節"},"how":{"code_animation":"同一個節點補間位置與大小（用 x、y、scale 或量好的寬高），圓角同時變小；周圍 0.3 秒淡出加一點模糊；新內容在放大還沒結束時就開始淡入。","live_footage":"兩段素材之間可用放大再交叉淡化模擬：前段 zoompan 推近到該區塊後 xfade。","slides_web":"FLIP：記錄起訖矩形，套反向 transform 後過渡；瀏覽器支援時用 View Transitions 並給共同元素相同的 view-transition-name。"},"pairs_with":["web-page-transition-cover"],"pitfalls":["圖片比例在放大途中被拉扁：圖用 object-fit 並放在裁切的外層","文字跟著被放大糊掉"],"caution":["blur"],"element":"卡片與群組","trigger":"切換","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["card-expand-shared"],"verified":false},
  {"id":"web-card-stack-swipe","name":"一疊卡片滑掉最上面那張","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["逐張瀏覽：單字卡、推薦、評價"],"avoid_when":["需要同時比較多張"],"viewer_sees":"最上面的卡被往旁邊拖走並旋轉一點角度飛出去，下面那張放大頂上來。","timing":{"seconds":[0.3,0.5],"ease":"飛出 power2.in；頂上來 power3.out","beats":"無"},"how":{"code_animation":"tl.to(top,{duration:0.4,ease:'power2.in',opacity:0,rotation:12,x:400},t)；下一張 tl.to(next,{duration:0.4,ease:'power3.out',scale:1,y:0},t+0.1)（原本是 scale 0.95、y 12）。","live_footage":null,"slides_web":"JS：Pointer 事件拖曳，位移超過門檻或速度夠就飛出，否則彈回；拖曳中旋轉角度正比於位移。"},"pairs_with":["web-drag-carousel-inertia"],"pitfalls":["門檻太高，要拖很遠才算數","飛出方向和拖的方向不一致"],"element":"卡片與群組","trigger":"拖曳手勢","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["card-stack-swipe"],"verified":false},
  {"id":"web-image-clip-reveal","name":"圖片被一道邊界揭開","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["主視覺圖、作品圖第一次出現"],"avoid_when":["小縮圖"],"viewer_sees":"一道邊界由一側掃過，圖片跟著露出來，同時圖片本身從略大慢慢縮回正常大小。","timing":{"seconds":[0.7,1.2],"ease":"expo.out 或 power3.inOut","beats":"揭開完成對旁白提到這張圖"},"how":{"code_animation":"外層補間 clipPath: inset(0 100% 0 0) → inset(0 0 0 0)（0.9 秒）；內層圖片同時 fromTo scale:1.15→1。進場與縮放分在父子兩層。","live_footage":"ffmpeg xfade=wipeleft，或對素材做 crop 寬度隨時間增加。","slides_web":"CSS：clip-path 過渡；外層 overflow:hidden，圖片 transform: scale(1.15) → 1。"},"pairs_with":["web-image-hover-zoom","web-scroll-reveal"],"pitfalls":["同一元素上疊兩個 transform 補間（既有踩坑）"],"caution":["clip-path"],"element":"圖片與媒體","trigger":"進場","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["image-clip-reveal"],"verified":false},
  {"id":"web-image-hover-zoom","name":"圖片在框內慢慢放大","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["可點的圖片卡；影片裡讓靜態照片不死板"],"avoid_when":["截圖裡有要讀的小字"],"viewer_sees":"外框不變，框裡的圖片緩慢放大一點點。","timing":{"seconds":[0.4,8.0],"ease":"滑過用 power2.out；長時間的慢推用線性或 sine","beats":"無"},"how":{"code_animation":"外層 overflow:hidden。滑過示範：scale 1→1.05、0.5 秒。照片慢推：整個鏡頭時間內 scale 1→1.04。","live_footage":"ffmpeg zoompan 做慢推，幅度 3–5%。","slides_web":"CSS：.frame{overflow:hidden} img{transition:transform .5s} .frame:hover img{transform:scale(1.05)}。"},"pairs_with":["web-image-clip-reveal"],"pitfalls":["放大超過一成，邊緣畫質變差","每張照片都同方向同速度慢推"],"element":"圖片與媒體","trigger":"懸停與點擊","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["image-hover-zoom"],"verified":false},
  {"id":"web-image-before-after","name":"拉桿左右比較兩張圖","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["修改前後、兩個版本、兩個年代的對照"],"avoid_when":["兩張圖構圖對不齊"],"viewer_sees":"兩張圖疊在一起，中間一條分隔線；線往左右移動時，一邊露得多、另一邊露得少。","timing":{"seconds":[0.8,2.0],"ease":"power2.inOut","beats":"線停在兩端時各對旁白的「之前」與「之後」"},"how":{"code_animation":"上層圖補間 clipPath: inset(0 X% 0 0)，分隔線的 x 用同一個代理值；示範時讓線先到一側停、再掃到另一側停。","live_footage":"ffmpeg：兩段素材用 xfade=wipeleft 並把進度停在中間做不到；改用 crop 加 overlay 並以時間運算式控制裁切寬度。","slides_web":"input[type=range] 控制 CSS 變數 --pos，上層 clip-path: inset(0 calc(100% - var(--pos)) 0 0)。"},"pairs_with":["web-form-slider-scrub"],"pitfalls":["兩張圖尺寸不同","分隔線和裁切位置各算各的而錯開"],"caution":["clip-path"],"element":"圖片與媒體","trigger":"拖曳手勢","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["image-before-after"],"verified":false},
  {"id":"web-media-lazy-blur-up","name":"圖片由糊變清楚載入","kind":"web-motion","media":["web"],"use_when":["網頁大圖載入"],"avoid_when":["影片格（素材本來就在）"],"viewer_sees":"先看到一張很糊的小圖撐住版面，原圖載好後清楚的版本淡入蓋上。","timing":{"seconds":[0.3,0.6],"ease":"power1.out","beats":"無"},"how":{"code_animation":"不適用；影片要類似效果用 text-words-blur-in 的模糊淡入。","live_footage":null,"slides_web":"先放 20 px 寬的縮圖並 filter: blur(20px) 放大；原圖 onload 後 opacity 0→1，0.4s。預留寬高比避免版面跳動。"},"pairs_with":["pattern-skeleton-shimmer"],"pitfalls":["沒留位置，圖載入後版面往下擠"],"caution":["blur"],"element":"圖片與媒體","trigger":"進場","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["media-lazy-blur-up"],"verified":false},
  {"id":"web-svg-stroke-draw","name":"線條一筆畫出來","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["圖示、簽名、路線、流程線、圖表折線"],"avoid_when":["填色為主的圖形"],"viewer_sees":"一條線從起點沿著路徑長出來，直到整條畫完。","timing":{"seconds":[0.6,2.0],"ease":"power2.inOut；等速描線用線性","beats":"畫到終點對在旁白的關鍵詞"},"how":{"code_animation":"取得路徑長 L，設 strokeDasharray:L，tl.fromTo(path,{strokeDashoffset:L},{duration:1.2,ease:'power2.inOut',strokeDashoffset:0},t)。多條線依出現順序錯開。","live_footage":"先算成透明影片再疊（地圖路線常這樣做）。","slides_web":"CSS：stroke-dasharray 與 stroke-dashoffset 動畫；可用 pathLength=1 省去量長度。"},"pairs_with":["web-svg-path-follow","web-svg-morph"],"pitfalls":["路徑有縮放時長度算錯","線端是方的，起點突然冒出一小段"],"caution":["svg-stroke"],"element":"圖形與 SVG","trigger":"進場","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["svg-stroke-draw"],"verified":false},
  {"id":"web-svg-morph","name":"一個形狀變成另一個","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["兩個概念是同一件事的兩種樣子；圖示狀態切換"],"avoid_when":["兩個形狀毫無關係"],"viewer_sees":"圖形的輪廓連續地流動變形，成為另一個圖形。","timing":{"seconds":[0.4,0.9],"ease":"power2.inOut","beats":"變形中點對旁白的轉折詞"},"how":{"code_animation":"兩個路徑先整理成相同的點數與方向，補間 d 屬性的各點（自己寫內插函式在 onUpdate 設 d，或用圓角矩形這類能以屬性表達的形狀直接補間 rx、width）。","live_footage":null,"slides_web":"CSS：d: path() 過渡（點數與指令要一致）；簡單形狀用 border-radius 與 clip-path: polygon() 過渡。"},"pairs_with":["web-svg-icon-toggle"],"pitfalls":["點數不一致，中途打結","起點位置差很多，變形時整個翻轉"],"caution":["layout-size"],"element":"圖形與 SVG","trigger":"切換","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["svg-morph"],"verified":false},
  {"id":"web-svg-icon-toggle","name":"圖示變成另一個狀態","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["選單與關閉、播放與暫停、加號與叉號"],"avoid_when":["兩個圖示的形狀差太多，中間格會變成一團線"],"viewer_sees":"三條橫線中間那條淡掉，上下兩條轉成一個叉；或播放的三角形變成兩條直槓。","timing":{"seconds":[0.2,0.35],"ease":"power2.inOut","beats":"對點擊音"},"how":{"code_animation":"每條線各自補間：上線 y 移到中間並 rotation:45，下線 rotation:-45，中線 scaleX:0；transformOrigin 設在各自中心並加 smoothOrigin:false。","live_footage":null,"slides_web":"CSS：三個 span 各自 transition: transform .25s；切換 aria-expanded 時套用。"},"pairs_with":["web-svg-morph","pattern-button-press"],"pitfalls":["旋轉中心沒設好，叉歪掉"],"element":"圖形與 SVG","trigger":"切換","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["svg-icon-toggle"],"verified":false},
  {"id":"web-svg-path-follow","name":"小物件沿著路線移動","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["資料流向、旅程、訊號傳遞、流程說明"],"avoid_when":["路線很短"],"viewer_sees":"一個點或小圖沿著畫好的線移動，轉彎時跟著轉向。","timing":{"seconds":[1.0,4.0],"ease":"等速用線性；單趟有起訖用 power1.inOut","beats":"到達節點時對旁白講到該節點"},"how":{"code_animation":"代理進度 0 到 1，onUpdate 用 path.getPointAtLength(L*p) 取座標設定物件位置，取前後兩點算角度設定旋轉；或用虛線位移（strokeDashoffset 等速變化）表現流動。","live_footage":"先算成透明影片再疊。","slides_web":"CSS：offset-path: path(...); offset-distance 動畫；流動的虛線用 stroke-dashoffset 線性循環。"},"pairs_with":["web-svg-stroke-draw"],"pitfalls":["物件和線沒對齊：物件的原點要在自己的中心","速度忽快忽慢"],"caution":["svg-stroke"],"element":"圖形與 SVG","trigger":"循環待機","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["svg-path-follow"],"verified":false},
  {"id":"web-svg-blob-wobble","name":"圓潤色塊緩慢變形","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["品牌感的背景裝飾、頭像或圖片的有機外框"],"avoid_when":["資訊圖","嚴肅內容"],"viewer_sees":"一個圓潤的色塊邊緣緩慢起伏，像一顆軟軟的水滴。","timing":{"seconds":[6,12],"ease":"sine.inOut","beats":"無"},"how":{"code_animation":"在兩三組預先定好的 border-radius 值之間來回補間（例如 60% 40% 30% 70% / 60% 30% 70% 40% 與另一組），加上很慢的旋轉；重複次數依這一格長度算。","live_footage":null,"slides_web":"CSS：@keyframes 改 border-radius 八個值，10s ease-in-out infinite alternate。"},"pairs_with":["ambient-gradient-shift"],"pitfalls":["變形太快像果凍在抖","搶走內容的注意"],"caution":["loop"],"element":"圖形與 SVG","trigger":"循環待機","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["svg-blob-wobble"],"verified":false},
  {"id":"web-bg-grid-dots","name":"點陣或格線緩慢漂移","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["科技、工程、資料主題的底"],"avoid_when":["已經很複雜的畫面"],"viewer_sees":"背景有一層很淡的點陣或格線，極慢地往一個方向漂；可在游標或重點附近稍微亮一點。","timing":{"seconds":[8,30],"ease":"線性","beats":"無"},"how":{"code_animation":"點陣用重複的 radial-gradient 背景（格距 24–40 px、透明度 8–15%），補間 backgroundPosition 剛好移動整數個格距以便無縫；每秒漂幾 px 即可。","live_footage":null,"slides_web":"CSS：background-image: radial-gradient(...); background-size: 32px 32px; 動畫 background-position。上面加一層放射狀遮罩讓邊緣淡出。"},"pairs_with":["web-bg-cursor-spotlight","web-bg-noise-grain"],"pitfalls":["格線太明顯和內容打架","位移不是格距整數倍，循環時跳一下"],"element":"背景與氛圍","trigger":"循環待機","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["bg-grid-dots"],"verified":false},
  {"id":"web-bg-noise-grain","name":"畫面上一層細微的顆粒","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["純色或漸層背景太數位、太平"],"avoid_when":["已有照片或影片當底"],"viewer_sees":"整個畫面蓋著一層很淡的底片顆粒，微微閃動，漸層不再有色帶。","timing":{"seconds":[0,0],"ease":"不補間；每隔兩格換一次","beats":"無"},"how":{"code_animation":"疊一層 SVG feTurbulence 產生的雜訊，透明度約 0.06–0.1，在時間軸上每兩格用 set 換一次 seed（種子由格數推算）。","live_footage":"ffmpeg noise 濾鏡（強度低）或疊一段顆粒素材用 overlay 混合。","slides_web":"CSS：一張小的雜訊圖平鋪，opacity .06，mix-blend-mode: overlay；可用 steps 動畫位移模擬閃動。"},"pairs_with":["ambient-gradient-shift"],"pitfalls":["顆粒太強變髒","顆粒是靜止的，看起來像螢幕髒了"],"caution":["svg-stroke"],"element":"背景與氛圍","trigger":"循環待機","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["bg-noise-grain"],"verified":false},
  {"id":"web-bg-cursor-spotlight","name":"一團光跟著游標走","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["深色主視覺、卡片牆、定價表"],"avoid_when":["觸控裝置","淺色背景（效果不明顯）"],"viewer_sees":"游標周圍有一圈柔和的亮區，移到哪亮到哪；卡片的邊框在靠近游標的那一段亮起來。","timing":{"seconds":[0.1,0.3],"ease":"跟隨略有延遲","beats":"無"},"how":{"code_animation":"影片示範：一個放射狀漸層的層，位置跟著預設的游標路徑補間，比游標慢 0.1–0.2 秒。","live_footage":null,"slides_web":"JS：pointermove 把座標寫進 --x、--y；背景 radial-gradient(circle at var(--x) var(--y), ...)。卡片邊框用同一組變數加遮罩。"},"pairs_with":["web-card-tilt-3d","web-cursor-follower"],"pitfalls":["亮區太硬像手電筒","每張卡各自監聽事件，效能差：在容器上監聽一次"],"element":"背景與氛圍","trigger":"懸停與點擊","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["bg-cursor-spotlight"],"verified":false},
  {"id":"web-bg-wave-lines","name":"底部的波浪線緩慢起伏","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["區塊分隔、片尾、海洋或聲音主題"],"avoid_when":["畫面上方已經有其他持續在動的背景"],"viewer_sees":"幾條半透明的波浪以不同速度左右流動，疊出層次。","timing":{"seconds":[6,20],"ease":"線性","beats":"無"},"how":{"code_animation":"兩三條寬度是畫面兩倍的波形路徑，各自補間 xPercent 0→-50（線性、不同時長），因為波形每半寬重複一次所以無縫。","live_footage":null,"slides_web":"CSS：SVG 波形當背景，animation: translateX(-50%) linear infinite，不同層不同秒數。"},"pairs_with":["ambient-gradient-shift"],"pitfalls":["波形不是剛好重複，循環時跳動"],"element":"背景與氛圍","trigger":"循環待機","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["bg-wave-lines"],"verified":false},
  {"id":"web-scroll-reveal","name":"捲到才浮現的區塊","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["長頁面的各區塊","長頁面的各區塊進場","觀念頁、銷售頁、報告頁的段落"],"avoid_when":["首屏內容（一進來就該看得到）","影片格","首屏內容（一載入就該看得到）","使用者設定了減少動態"],"viewer_sees":"區塊捲進視窗時由下方一小段距離浮上來變清楚，只做一次。","timing":{"seconds":[0.5,0.8],"ease":"power3.out","beats":"無"},"how":{"code_animation":"影片沒有捲動；模擬捲動網頁時，外層容器 y 補間往上，區塊到達畫面七八成高度的時間點再排它的進場補間。","live_footage":null,"slides_web":"IntersectionObserver（門檻約 0.2）進入時加 class；CSS：opacity:0; translateY(24px) → 0，0.6s。只觸發一次；減少動態時直接顯示。"},"pairs_with":["pattern-grid-cards-stagger","web-scroll-progress-bar","web-text-count-up","pr-reduced-motion-fallback"],"pitfalls":["每個小元素都各自浮現，捲動時眼花","捲回去又重播","位移不要超過 24 px，太大整頁會像在跳","一定要有不支援與減少動態時的退路，否則內容永遠透明"],"notes":["併入「捲到才浮現、只做一次」（skillry）：該來源的數值是 0.6–0.8 秒、cubic-bezier(.2,.7,.2,1)：一開始快、收尾很長，像輕輕放下"],"element":"版面與頁面","trigger":"捲動觸發","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"},{"key":"skillry","license":"MIT","ref":"skills/bs-green-pharmacy-storefront、bs-lime-frame-designer-portfolio、bs-marker-doodle-brand-studio、bs-mint-noir-saas-site、bs-mono-designer-portfolio、bs-sticker-gifting-app-landing（references/template.html 的 .reveal）"}],"aliases":["scroll-reveal","web-scroll-reveal-once"],"verified":false},
  {"id":"web-scroll-pinned-scrub","name":"畫面釘住由捲動推進動畫","kind":"web-motion","media":["web"],"use_when":["產品拆解、步驟說明、時間軸敘事"],"avoid_when":["手機上很長的釘住段落","內容不多卻硬釘住"],"viewer_sees":"捲到某一段時畫面停住，繼續捲動變成推進一段動畫：換步驟、物件轉動、文字換句，播完才繼續往下。","timing":{"seconds":[0,0],"ease":"由捲動量直接對應進度，不另加緩動（可加一點平滑）","beats":"無"},"how":{"code_animation":"這正是我們影片時間軸的網頁版：同一條時間軸，在影片裡由時間推進；做成網頁時把進度綁到捲動。","live_footage":null,"slides_web":"position: sticky 的容器加一段很高的外層；用捲動進度（scroll-timeline 或 JS 算出 0 到 1）去 seek 一條暫停的時間軸。每一步的捲動距離約一個視窗高。"},"pairs_with":["web-scroll-horizontal-section","web-scroll-progress-bar"],"pitfalls":["捲動被劫持的感覺：釘住的距離不超過三到四個視窗高","進度和捲動之間加太多平滑，放手後還在動"],"element":"版面與頁面","trigger":"捲動觸發","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["scroll-pinned-scrub"],"verified":false},
  {"id":"web-scroll-horizontal-section","name":"往下捲內容卻橫著走","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["作品集、時間軸、一排步驟"],"avoid_when":["使用者需要快速略過的內容"],"viewer_sees":"頁面釘住，繼續往下捲時一長排卡片由右往左橫向滑過，走完才恢復直向捲動。","timing":{"seconds":[0,0],"ease":"線性對應","beats":"無"},"how":{"code_animation":"影片裡就是鏡頭水平平移：外層軌道補間 x，從 0 到負的（總寬減視窗寬），用 power1.inOut 或線性。","live_footage":"ffmpeg 對一張很寬的圖做 crop 的 x 隨時間移動。","slides_web":"sticky 容器加橫向軌道，transform: translateX(calc(進度 * -1 * (總寬 - 100vw)))。"},"pairs_with":["web-scroll-pinned-scrub","web-drag-carousel-inertia"],"pitfalls":["外層高度沒算對，橫向還沒走完就放開","手機上改成一般的橫向滑動比較自然"],"element":"版面與頁面","trigger":"捲動觸發","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["scroll-horizontal-section"],"verified":false},
  {"id":"web-scroll-progress-bar","name":"頂端一條閱讀進度條","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["長文、教學頁；影片的章節進度"],"avoid_when":["頁面很短，不需要知道讀到哪裡"],"viewer_sees":"畫面頂端一條細線隨著捲動（或影片時間）由左往右變長。","timing":{"seconds":[0,0],"ease":"線性","beats":"跟著整體進度"},"how":{"code_animation":"一條細條 tl.fromTo(bar,{scaleX:0},{duration:全片長度,ease:'none',transformOrigin:'left',scaleX:1},0)；放在安全區內、不壓字幕。","live_footage":"ffmpeg drawbox，寬度用 t 除以總長的運算式。","slides_web":"CSS：animation-timeline: scroll() 驅動 scaleX；或 JS 監聽捲動寫入變數。"},"pairs_with":["web-scroll-reveal"],"pitfalls":["用 width 補間","太粗太亮搶戲"],"element":"版面與頁面","trigger":"捲動觸發","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["scroll-progress-bar"],"verified":false},
  {"id":"web-page-transition-cover","name":"色塊蓋過去再掀開換頁","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["網站換頁、簡報換大段落"],"avoid_when":["頁內的小切換","影片裡當作預設轉場（既有規則要轉場有起因，全畫面單色不超過 0.3 秒）"],"viewer_sees":"一塊顏色從一側掃進來蓋滿畫面，接著往同一方向掃出去，露出新的頁面。","timing":{"seconds":[0.6,1.0],"ease":"蓋上 power3.in、掀開 power3.out（對稱）","beats":"蓋滿的瞬間切換內容"},"how":{"code_animation":"色塊 fromTo xPercent:-100→0（0.35 秒）→ 內容在蓋滿時切換 → xPercent:0→100（0.4 秒）。蓋滿停留不超過 0.3 秒。用場景裡已有的顏色或物件帶出來更好。","live_footage":"ffmpeg xfade=wipeleft 或自訂色塊素材疊加。","slides_web":"View Transitions 或一個固定定位的遮罩層配路由事件。"},"pairs_with":["web-card-expand-shared"],"pairs_hint":["呼嘯聲"],"pitfalls":["蓋住太久像當機","每次換頁都要等一秒"],"element":"版面與頁面","trigger":"切換","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["page-transition-cover"],"verified":false},
  {"id":"web-layout-flip-reorder","name":"項目平順地換位置","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["排序、篩選、排行榜名次變動、清單增減"],"avoid_when":["一次有超過一半的項目同時換位置（看不出誰去了哪裡）"],"viewer_sees":"篩選或排序後，留下來的項目各自滑到新位置，消失的縮小淡掉，新出現的放大淡入。","timing":{"seconds":[0.3,0.6],"ease":"power2.inOut","beats":"名次變動對旁白講到的那一筆"},"how":{"code_animation":"事先算好每個項目的新舊座標，tl.to(item,{duration:0.5,ease:'power2.inOut',x:dx,y:dy},t)；離開的 scale 到 0.9 加淡出，進來的反之。","live_footage":null,"slides_web":"FLIP：變更前後各量一次位置，套反向位移再過渡到 0；或用 View Transitions 給每項唯一名稱。"},"pairs_with":["pattern-grid-cards-stagger","web-nav-sliding-highlight"],"pitfalls":["項目瞬間跳到新位置","所有項目同時大幅移動看不清：一次只變一個條件"],"element":"版面與頁面","trigger":"切換","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["layout-flip-reorder"],"verified":false},
  {"id":"web-cursor-follower","name":"游標後面跟著一個圓","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["作品集、品牌頁"],"avoid_when":["工具型介面","觸控裝置"],"viewer_sees":"真正的游標後面跟著一個小圓，有一點延遲；移到可點的東西上時圓變大或變色，移到圖片上可顯示「看」之類的字。","timing":{"seconds":[0.1,0.4],"ease":"跟隨 power3.out","beats":"無"},"how":{"code_animation":"影片示範：圓的位置比游標路徑慢 0.1–0.15 秒；到可點元素時 scale 1→2.5、0.25 秒。字的內容要在腳本裡有。","live_footage":null,"slides_web":"JS：pointermove 用 quickTo 或 lerp 更新一個固定定位、pointer-events:none 的圓；懸停時切換 class。保留原生游標或確保可見性。"},"pairs_with":["web-button-magnetic","web-bg-cursor-spotlight"],"pitfalls":["把原生游標藏起來又跟不上手","延遲太大像網路卡"],"element":"游標","trigger":"懸停與點擊","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["cursor-follower"],"verified":false},
  {"id":"web-cursor-trail","name":"游標拖出一條尾巴","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["遊戲感、兒童、創意展示頁"],"avoid_when":["一般內容頁","專業嚴肅的內容"],"viewer_sees":"游標經過的地方留下一串越來越小、越來越淡的點或圖形，很快消失。","timing":{"seconds":[0.3,0.8],"ease":"尾巴各點依序延遲","beats":"無"},"how":{"code_animation":"影片示範：8–12 個小圓各自跟隨游標路徑，第 i 個延遲 i×0.03 秒、大小與透明度遞減。","live_footage":null,"slides_web":"JS：一組元素以遞增的延遲跟隨；或 canvas 畫漸淡的線。"},"pairs_with":["web-cursor-follower"],"pitfalls":["尾巴太長遮住內容","效能：元素控制在十幾個以內"],"element":"游標","trigger":"循環待機","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["cursor-trail"],"verified":false},
  {"id":"web-drag-carousel-inertia","name":"拖著走放手還會滑一段","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["圖片輪播、橫向卡片列"],"avoid_when":["每張都必須看到的內容（改成一頁一頁）"],"viewer_sees":"手拖著一排卡片移動，放手後依速度再滑一小段並對齊到最近的一張；拖到盡頭會有一點阻力再彈回。","timing":{"seconds":[0.3,0.8],"ease":"放手後 power3.out；回彈用略帶回彈的曲線","beats":"無"},"how":{"code_animation":"影片示範：軌道先跟著游標線性移動，放手後 tl.to(track,{duration:0.6,ease:'power3.out',x:對齊位置})；盡頭處位移打三折再 0.4 秒回彈。","live_footage":null,"slides_web":"CSS scroll-snap 最省事（原生慣性與對齊）；自訂時用 Pointer 事件記速度，放手後依速度估算落點並吸附。"},"pairs_with":["web-card-stack-swipe","web-scroll-horizontal-section"],"pitfalls":["橫向拖曳搶走頁面的直向捲動：設 touch-action: pan-y","沒有對齊，停在兩張中間"],"caution":["overshoot"],"element":"游標","trigger":"拖曳手勢","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["drag-carousel-inertia"],"verified":false},
  {"id":"web-swipe-to-dismiss","name":"往旁邊滑掉一個項目","kind":"web-motion","media":["code-animation","slides","web"],"use_when":["通知、信件、卡片的刪除或封存"],"avoid_when":["重要且不可復原的刪除（要確認）"],"viewer_sees":"項目跟著手指往旁邊移，後面露出代表動作的底色與圖示；滑過門檻放手就飛出去，下面的補上來，沒過門檻就彈回。","timing":{"seconds":[0.2,0.4],"ease":"飛出 power2.in；彈回 power3.out","beats":"無"},"how":{"code_animation":"示範：項目 x 跟著游標；過門檻（寬度的三到四成）後 tl.to(item,{duration:0.25,ease:'power2.in',opacity:0,x:寬度})，其餘項目 0.25 秒補位。","live_footage":null,"slides_web":"Pointer 事件；放手時依位移與速度判斷；提供復原。圖示用 SVG。"},"pairs_with":["web-card-stack-swipe","pattern-notification-in"],"pitfalls":["沒有復原","門檻太低容易誤觸"],"element":"游標","trigger":"拖曳手勢","sources":[{"key":"web-taxonomy","license":"網站未標示授權，只參考分類，不含其內容","ref":"通用做法；分類參考該網站的公開目錄"}],"aliases":["swipe-to-dismiss"],"verified":false}
 ]
}
AGENT_LAZYPACK_MOTION_CRAFT_ASSETS_CATALOG_WEB_MOTION_JSON_A2EDC0E910

# motion-craft/references/NOTICE.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/references/NOTICE.md")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/references/NOTICE.md" <<'AGENT_LAZYPACK_MOTION_CRAFT_REFERENCES_NOTICE_MD_9394658B60'
# NOTICE

本技能（motion-craft）的目錄條目是閱讀下列公開專案後，用自己的話重新撰寫的做法說明與原則，並改寫成適用於本環境工具的步驟。**本技能不包含下列專案的任何原始檔、圖片、影片或程式碼**；條目裡的程式片段是另外撰寫的。

## video-shotcraft

- 來源：`Vincentwei1021/video-shotcraft`，讀的版本 `94b137823f3ecc727b72b15bab47877f99f4d2b2`
- 授權：Apache License, Version 2.0
- 來源 repo 根目錄沒有 NOTICE 檔（2026-12-30 查本機副本）。

```text
Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
```

改動說明：沒有沿用任何檔案。鏡頭卡與原則文件的內容以繁體中文重新撰寫成條目；時間由格數換算成秒；做法改寫成 HTML 加 GSAP 時間軸、ffmpeg 與 CSS 的步驟；和本環境既有規則不同的地方已改寫，取捨記在 `conflicts-and-choices.md`。

## skillry-skills

- 來源：`yihui-dev/skillry-skills`，讀的版本 `78be5403a3baf1208bd75c198beba09217611acd`
- 授權：MIT

```text
MIT License

Copyright (c) 2026 Skillry (https://skillry.dev)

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
```

## motion-design-skill

- 來源：`LottieFiles/motion-design-skill`，讀的版本 `d77a9fc8cb371cab1ba5420df5bfd232cd14c9bb`
- 授權：MIT，條文同上；著作權聲明：

```text
Copyright (c) 2025 LottieFiles
```

## anatomy

- 來源：`wheresryan22/anatomy`，讀的版本 `1482e8469b0a9e0d8cc18ea2740a01423d29ae80`
- 授權：MIT，條文同上；著作權聲明：

```text
Copyright (c) 2026 Ryan
```

## 沒有開源授權的來源

`https://kittenjam-motion-library.vercel.app`（會轉到 `motion.kittenjam.com`）沒有標示開源授權。本技能只記下它公開目錄的分類名稱與數量，沒有收錄或改寫它任何一張卡的提示詞、程式或樣式；之後參考它的效果時也只看畫面、自己重寫。
AGENT_LAZYPACK_MOTION_CRAFT_REFERENCES_NOTICE_MD_9394658B60

# motion-craft/references/conflicts-and-choices.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/references/conflicts-and-choices.md")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/references/conflicts-and-choices.md" <<'AGENT_LAZYPACK_MOTION_CRAFT_REFERENCES_CONFLICTS_AND_CHOICES_MD_AD52D03195'
# 和既有規則的取捨

來源的做法和我們既有的規則不同時，一律以既有規則為準改寫條目，來源的原值留在條目的 `notes`（`motion_pick.py --id <代號>` 的「備註」）。既有規則的出處：`code-animation-video` 的 `references/motion-design.md` 與 `pitfalls.md`、`hyperframes` 的 `references/motion.md`、`motion-principles.md`、`gsap.md`，以及全域規則。下面逐條列出選了什麼。

## 寫法（算圖會不會壞）

| 題目 | 來源怎麼做 | 我們選的 | 落在哪裡 |
| :-- | :-- | :-- | :-- |
| 進場的補間 | 部分範本用只給起點的寫法 | 一律 `fromTo`，兩端都寫 | 全部條目的程式動畫做法；`validate_catalog.py` 擋只給起點的寫法 |
| 重複動作 | 等待圈、呼吸、跑馬燈用無限循環 | 次數照可見時長算成有限次；條目標「含重複動作」 | `pattern-spinner`、`ambient-*`、`web-text-marquee` 等 26 條；驗證腳本擋 `repeat:-1` |
| 第 0 秒的狀態切換 | 沒有這個限制 | 第 0 秒不放 `set`，挪到 0.05 秒以後或用建構時的設定 | 全部條目；驗證腳本擋 |
| 即時時鐘、沒種子的亂數、CSS 動畫 | 來源的動態是即時互動或用自己的算圖工具 | 影片格一律寫成「時間到畫面」的純函式掛在時間軸上；CSS 動畫只留在簡報與網頁欄 | 立體圖解與粒子類條目；`pr-deterministic-render` |
| 會動的屬性 | 模糊、寬高、字距、字重、裁切、描線都直接補間 | 位移與透明度優先；用到其他屬性的條目標出來，提醒「先過 lint 並抽格確認」，長片改成只動位移與透明度 | 39 條標模糊、21 條標寬高、46 條標裁切或遮罩、39 條標描線 |
| 色碼 | 示範程式裡寫死顏色 | 條目不寫色碼，改成主題變數或「主題的強調色」 | 驗證腳本擋六碼色碼 |

## 手感（好不好看）

| 題目 | 來源怎麼做 | 我們選的 | 落在哪裡 |
| :-- | :-- | :-- | :-- |
| 回彈 | 多處把回彈當預設（按鈕、卡片、徽章、落定） | 回彈不是預設；沒指定風格時用不回彈的平順落定，全片有回彈的補間不超過兩成；條目標「含回彈」 | 52 條標回彈；`pr-overshoot-budget`、`pr-personality-pick-one` |
| 退場比例 | 退場是進場的 65–75%；或 0.3–0.5 秒對 0.7–1.0 秒 | 退場約是進場的一半（0.35–0.55 秒對 0.7–1.25 秒）；逐格講解片只有最後一格有退場；當封面的片不做退場 | `pr-enter-longer-than-exit` |
| 停留 | 落定後 1 秒；或 2 秒與「字數 × 0.3 + 1」取長；兩段之間 0.1–0.2 秒 | 照既有的閱讀停留：有旁白的短句至少 1 秒、每多 4 個字加約 0.25 秒、結論句至少 2 秒；沒人唸的字「字數 × 0.3 + 1」秒；片尾定住 1.5 秒以上 | `pr-hold-after-landing`（三個來源合成一條） |
| 環境層 | 要求主動作、配角、環境三層都要有 | 只要求主動作加配角；環境層選配，落定後停住優先 | `pr-three-motion-layers`、`ambient-*` |
| 換場接法 | 重疊比例 0–75% 任選，0% 是「有條理」 | 場景之間預設重疊；「前一場先收完、後一場再進」（0%）是可選做法，只在兩場元素會打架或兩場都資訊多時用，一支片不超過三個這種接縫 | `pr-overlap-ratio`；寫法與最小例子在 `code-animation-video` 的 `references/motion-design.md`〈4. 節奏〉 |
| 落定後的慢推 | 所有東西到位後整個畫面極慢放大 | 只用在照片、實拍、產品畫面；標題與文字卡落定後完全靜止，片尾封面格不推 | `lm-slow-push-hold` |
| 點擊的光圈與按鈕回彈 | 游標按下時按鈕回彈、擴出漣漪 | 既有規則把這兩樣列為看起來像套版的預設：按鈕不回彈，漣漪只在要指出按在哪裡時用，全片一次 | `lm-cursor-press` |
| 打字速度 | 示範真人操作每字約 0.1 秒 | 打字機效果照既有的每字元約 0.035 秒；只有刻意示範真人操作時才放慢 | `pr-hold-budget-first` |
| 介面動態的秒數 | 毫秒級（給可以操作的介面） | 影片格照既有的時長：快動作 0.3–0.6 秒、一般進場約 0.6 秒、厚重面板 0.8–1.0 秒；條目的 `timing` 留介面數值，影片照做法欄 | `pattern-*` 介面示範條目 |
| 高潮的重音 | 重音留給全片兩三個高點 | 撞擊聲與漸強全片各最多一次 | `pr-foley-matches-action` |
| 手持晃動、成批的閃光 | 來源自己也不建議 | 沿用：預設不加晃動；掃光只給主角一次 | `pr-steady-camera`、`pr-highlight-sparingly` |

## 內容與流程

| 題目 | 來源怎麼做 | 我們選的 | 落在哪裡 |
| :-- | :-- | :-- | :-- |
| 畫面上的字 | 示範用佔位文案、價格與人名；畫面定稿後重寫文案；沒有台詞的動畫段也補說明字 | 畫面上的字只用腳本或講者講過的話；要補字先改腳本或旁白；沒有對應台詞的段落不硬加字；名牌不放真實人名 | `pr-audio-after-picture-lock`、`pr-concrete-taglines`、`pr-storyboard-release-gate`、`pr-independent-final-review` |
| 標語怎麼寫 | 把寫出具體標語當成製作的一部分 | 只當腳本階段給使用者的建議，不是條目可以自行改字的依據 | `pr-concrete-taglines` |
| 顏色、字型、材質 | 風格方向一起決定字型與色彩；範本各有配色 | 條目只管怎麼動、怎麼排；顏色與字型照個人風格優先序 | 全部條目；`pr-styleframe-before-motion` 的備註 |
| 別家品牌的外觀 | 有仿特定公司外觀的版型 | 不收，也不把別家品牌擺進畫面 | 對帳表的不收項目 |
| 圖示 | 早期示範用過表情符號 | 一律不用表情符號當圖示，自己畫 SVG | 驗證腳本擋表情符號 |
| 音效與配樂的來源 | 一律從單一公開音效站搜尋下載；配樂從它附的備選曲挑；用自己的下載腳本 | 先用自己的音效庫與配樂庫，沒有才往外找；每次下載先問；不執行來源的腳本；只留「記錄來源、授權、雜湊與修改」這個做法 | `pr-sfx-cue-brief-and-own-library-first`、`pr-sfx-license-types`、`pr-bgm-mix-headroom-and-two-versions` |
| 配音與配樂生成 | 範本預設走付費服務 | 旁白只走 `voice-reply`，先確認男聲或女聲；配樂用既有來源 | `deck-narrated-auto-advance`、`beat-grid-fixed-choreography` |
| 需署名的素材 | 使用者同意署名後可用 | 照收，但署名要實際進到發布說明或片尾；對外發布本身仍要先經使用者同意 | `pr-sfx-license-types` |
| 不停下來等確認 | 自主創作模式要求自行放行分鏡 | 會影響既有成果或對外發布的步驟先給摘要取得同意；只採用「分鏡確認後才製作」 | `pr-storyboard-release-gate` |
| 聲音偏移的補償常數 | 它的算圖工具加編碼器的實測值 | 只採用量測方法與公式，數值自己量 | `pr-audio-sync-offset-compensation` |
| 兩版交付與推廣請求 | 固定出有配樂與無配樂兩版；交付後請使用者標註作者、投稿 | 兩版交付是選配；推廣請求不收 | `pr-bgm-mix-headroom-and-two-versions` |
| 直式版 | 橫直兩版分別檢查 | 直式只在使用者要求時才做，不自動加 | `pr-self-check-frames` |
| 驗收 | 沒參與的人終檢 | 和全域規則「大任務另開新對話驗收」一致，直接沿用 | `pr-independent-final-review` |
| 別人的社群貼文 | 自動搜尋並錄下貼文做成牆 | 腳本不收；牆面的排法保留，素材限使用者自己提供且已取得同意的 | `lm-social-proof-wall` |
| 時間單位 | 以每秒 30 格的格數描述 | 全部換算成秒 | 鏡頭卡來源的全部條目 |

## 合併時的處理

- 兩個以上來源講同一件事的原則合成一條，`sources` 列出每個出處，數值不同時照上面的取捨，來源原值寫進 `notes`。合併的條目共 32 條（原則 12 條、做法 20 條），清單在 [coverage.md](coverage.md)。
- 兩份鏡頭卡整理檔的代號規則不同，統一成：鏡頭卡來源的做法一律 `sc-` 開頭；所有原則一律 `pr-` 開頭；網頁動態分類來的一律 `web-` 開頭。合併前的代號留在 `aliases`，`--id` 與 `--used` 都認得。
- 三條整理時寫成原則、其實是做法的（逐詞升起、游標按下、落定後慢推）：第一條併入 `sc-blur-slide`，後兩條改成做法條目 `lm-cursor-press`、`lm-slow-push-hold`，做法欄是這次另外寫的，並且實跑過。
AGENT_LAZYPACK_MOTION_CRAFT_REFERENCES_CONFLICTS_AND_CHOICES_MD_AD52D03195

# motion-craft/references/coverage.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/references/coverage.md")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/references/coverage.md" <<'AGENT_LAZYPACK_MOTION_CRAFT_REFERENCES_COVERAGE_MD_2B8BBE38E9'
# 對帳：來源項目對到哪一條

逐項的對帳表在 `assets/catalog/_coverage.json`（468 列：來源項目、對到的條目代號，或不收的原因）。這一頁是摘要。`scripts/validate_catalog.py` 會檢查每一條都在對帳表裡、對帳表指到的代號都存在。

## 數量

整理階段共 437 條（五份來源、六個整理檔），合併後 403 條；其中 32 條有兩個以上的出處。

| 來源 | 整理階段的條數 | 現在掛這個來源的條目 | 對帳列（有對到／不收） |
| :-- | --: | --: | :-- |
| 鏡頭卡來源（`shotcraft`） | 173 | 165 | 142／42 |
| 範本來源（`skillry`） | 79 | 79 | 78／47 |
| 原則來源（`motion-principles`） | 95 | 95 | 49／8 |
| 立體圖解來源（`iso-diagram`） | 34 | 34 | 42／16 |
| 網頁動態分類（只參考分類）（`web-taxonomy`） | 56 | 56 | 40／4 |

| 類別 | 條數 | 實跑過 |
| :-- | --: | --: |
| 原則與自查（`principle`） | 90 | 0 |
| 換場與轉場（`transition`） | 20 | 6 |
| 標題與字卡（`title-card`） | 27 | 3 |
| 字幕（`caption`） | 2 | 1 |
| 鏡頭運動（`camera`） | 12 | 4 |
| 節奏與剪點（`rhythm`） | 18 | 6 |
| 開場（`opening`） | 19 | 3 |
| 片尾與收束（`outro`） | 11 | 3 |
| 數字與圖表（`data`） | 15 | 3 |
| 介面操作示範（`ui-demo`） | 55 | 5 |
| 穿插畫面與背景（`broll`） | 13 | 1 |
| 產品與功能場景（`product-scene`） | 29 | 1 |
| 流程與立體圖解（`diagram`） | 40 | 2 |
| 網頁與簡報動態（`web-motion`） | 52 | 3 |

## 合併成一條的

左邊是現在的代號，中間是合併前各整理檔用的代號（仍可用 `--id` 查到）。

| 現在的條目 | 合併前的代號 | 出處 |
| :-- | :-- | :-- |
| `pr-hold-after-landing` 重要資訊落定後要停住 | `sc-principle-hold-after-landing`、`cm-kit-settle-and-hold`、`breathing-room-between-beats` | 鏡頭卡來源、範本來源、原則來源 |
| `pr-land-in-real-slot` 飛入的元素落進真實格位 | `sc-principle-land-in-real-slot`、`real-slot-landing` | 鏡頭卡來源 |
| `pr-foley-matches-action` 畫面有什麼動作配什麼聲音 | `sc-principle-foley-matches-action`、`sfx-type-by-action` | 鏡頭卡來源 |
| `pr-repeated-sfx-variation` 連續音效要有輕重變化 | `sc-principle-repeated-sfx-variation`、`sfx-burst-anti-machinegun` | 鏡頭卡來源 |
| `pr-audio-after-picture-lock` 畫面定了才精確對音效 | `sc-principle-audio-after-picture-lock`、`sfx-after-picture-lock` | 鏡頭卡來源 |
| `pr-self-check-frames` 交付前自己抽格逐張檢查 | `sc-principle-self-check-frames`、`per-shot-still-check` | 鏡頭卡來源 |
| `pr-one-technique-one-lead` 一種手法全片只當一次主角 | `sc-principle-one-technique-one-lead`、`feature-to-shot-mapping` | 鏡頭卡來源 |
| `pr-independent-final-review` 成片交給沒參與的人終檢 | `sc-principle-independent-final-review`、`independent-final-review` | 鏡頭卡來源 |
| `pr-hold-budget-first` 先扣掉停留時間再排動作 | `hold-budget-first`、`sc-principle-slower-first-draft` | 鏡頭卡來源 |
| `pr-enter-longer-than-exit` 進場慢一點退場快一點 | `enter-longer-than-exit`、`lm-kit-fast-out-slow-in` | 原則來源、範本來源 |
| `pr-personality-pick-one` 一支片只選一種動態性格 | `personality-pick-one`、`brand-motion-tokens` | 原則來源、鏡頭卡來源 |
| `pr-reduced-motion-fallback` 關掉動態時內容照樣完整 | `reduced-motion-fallback`、`web-reduced-motion-fallback` | 原則來源、範本來源 |
| `sc-blur-slide` 逐詞從失焦浮上來 | `text-words-blur-in`、`lm-kit-words-rise-in` | 鏡頭卡來源、網頁動態分類（只參考分類）、範本來源 |
| `ambient-floating` 慢慢上下漂浮 | `web-floating-stickers` | 原則來源、範本來源 |
| `pattern-grid-cards-stagger` 格狀卡片依序浮現 | `grid-stagger-in` | 原則來源、網頁動態分類（只參考分類） |
| `pattern-notification-in` 通知從邊緣滑進來 | `layout-toast-stack` | 原則來源、網頁動態分類（只參考分類） |
| `pattern-button-press` 按鈕按下去的回彈 | `button-press-feedback` | 原則來源、網頁動態分類（只參考分類） |
| `pattern-toggle-switch` 開關滑過去變色 | `form-toggle-slide` | 原則來源、網頁動態分類（只參考分類） |
| `pattern-checkmark-success` 打勾畫出來的成功 | `form-check-draw` | 原則來源、網頁動態分類（只參考分類） |
| `pattern-payment-success` 轉圈變成打勾 | `button-loading-to-done` | 原則來源、網頁動態分類（只參考分類） |
| `pattern-skeleton-shimmer` 灰塊上掃過一道光 | `layout-skeleton-loading` | 原則來源、網頁動態分類（只參考分類） |
| `pattern-modal-with-content` 對話框先到內容依序出現 | `layout-modal-drawer` | 原則來源、網頁動態分類（只參考分類） |
| `pattern-tab-switch` 分頁底線滑過去換內容 | `layout-tab-content-swap` | 原則來源、網頁動態分類（只參考分類） |
| `pattern-accordion` 手風琴展開與收合 | `layout-accordion` | 原則來源、網頁動態分類（只參考分類） |
| `pattern-drag-and-drop` 拿起來放下去的拖放 | `drag-reorder-list` | 原則來源、網頁動態分類（只參考分類） |
| `ambient-gradient-shift` 背景顏色緩慢流動 | `bg-gradient-drift` | 原則來源、網頁動態分類（只參考分類） |
| `ambient-particles` 稀疏的飄落粒子 | `bg-particles-float` | 原則來源、網頁動態分類（只參考分類） |
| `web-text-chars-rise` 標題逐字浮上來 | `text-chars-rise`、`web-hero-letter-stagger` | 網頁動態分類（只參考分類）、範本來源 |
| `web-text-count-up` 數字從零跳到目標值 | `text-count-up`、`web-count-up-on-visible` | 網頁動態分類（只參考分類）、範本來源 |
| `web-text-marquee` 一行字持續橫向捲動 | `text-marquee`、`web-logo-marquee` | 網頁動態分類（只參考分類）、範本來源 |
| `web-card-hover-lift` 卡片滑過時浮起來 | `card-hover-lift`、`web-hover-lift-nudge` | 網頁動態分類（只參考分類）、範本來源 |
| `web-scroll-reveal` 捲到才浮現的區塊 | `scroll-reveal`、`web-scroll-reveal-once` | 網頁動態分類（只參考分類）、範本來源 |

## 只改了代號或類別的

- 鏡頭卡來源第二份整理檔的做法條目加上 `sc-` 開頭（例如 `depth-layer-moves` 變成 `sc-depth-layer-moves`）。
- 所有原則改成 `pr-` 開頭（例如 `sc-principle-steady-camera`、`stagger-budget` 變成 `pr-steady-camera`、`pr-stagger-budget`）。
- 網頁動態分類來的條目加上 `web-` 開頭（例如 `text-typewriter` 變成 `web-text-typewriter`）。
- `lm-kit-cursor-press`、`lm-kit-slow-push-hold` 由原則改成做法條目 `lm-cursor-press`、`lm-slow-push-hold`。
- 兩位整理員提到的兩筆重複：整頁文件自己寫出來（卡片說明在字體類、原始碼在介面進場類）只保留 `sc-document-typewriter-reveal` 一條；整支片的能量編排只保留 `sc-promo-energy-arc` 一條。卡片標籤和資料夾不一致的幾張（例如 `sc-hashtag-to-pill-materialize`、`sc-neon-frame-forerun`）照資料夾歸類，各只有一條。

## 不收的（摘要）

| 來源 | 不收什麼 | 原因 |
| :-- | :-- | :-- |
| 鏡頭卡來源 | 已退役的舊示範、示範共用的假畫面與貼圖 | 來源自己說不屬於現行鏡頭庫；素材不搬 |
| 鏡頭卡來源 | 它的算圖工具專屬步驟、分析程式與指令、留檔格式 | 綁定它的工具；可通用的觀念已另外收成條目 |
| 鏡頭卡來源 | 音效下載管道與清單格式、指定素材站 | 聲音來源只走我們既有的工具與素材庫 |
| 鏡頭卡來源 | 產品定位與功能宣稱的審查、字體色板材質的審查 | 和畫面怎麼動無關；顏色字型屬於個人風格 |
| 鏡頭卡來源 | 不停下來等確認的流程、推廣與投稿請求、工作台與匯出 | 和我們的確認規則衝突，或不在收錄範圍 |
| 範本來源 | 九份純靜態簡報版型、十份仿特定公司外觀的社群圖、靜態商品圖 | 沒有動態可整理；不把別家品牌外觀做成可照抄的條目 |
| 範本來源 | 固定角色與劇情的整套成品、質感濾鏡與物件圖庫 | 照抄等於重製它的作品；素材不搬。只收其中的做法 |
| 範本來源 | 付費的生圖、配音、配樂流程；自動搜尋並錄下別人貼文的腳本 | 需要付費服務，或涉及他人內容與個資 |
| 範本來源 | 各範本的顏色、字型、預設文案與第三方元件庫 | 外觀屬於個人風格；示範文案不能上畫面 |
| 原則來源 | 導向廠商線上算圖服務的部分 | 是來源寫給 AI 的指示，也需要外部帳號 |
| 原則來源 | 顏色代表什麼情緒的對照、手錶畫面的倍率 | 顏色不由條目決定；我們不產出手錶畫面 |
| 立體圖解來源 | 工具組 API、著色器實作、淺色紙面的配色配方 | 任務是寫我們自己怎麼畫；只取投影、深度、明暗分級這些算法事實 |
| 立體圖解來源 | 列印成海報、發布到作者圖庫、特定網頁框架的包裝、專案行政檔 | 不屬於動態做法，或屬於對外發布 |
| 網頁動態分類 | 每張卡的提示詞、示範程式、樣式、個別卡片頁；逐卡對照 | 網站沒有開源授權：只參考分類，沒有開啟任何卡片 |

每一筆不收的完整原因在 `_coverage.json` 裡 `entries` 為空的那些列（共 117 列）。
AGENT_LAZYPACK_MOTION_CRAFT_REFERENCES_COVERAGE_MD_2B8BBE38E9

# motion-craft/references/how-to-apply.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/references/how-to-apply.md")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/references/how-to-apply.md" <<'AGENT_LAZYPACK_MOTION_CRAFT_REFERENCES_HOW_TO_APPLY_MD_F41E4211FC'
# 把條目落到我們的工具

條目的 `how` 有三欄：`code_animation`（HTML 加 GSAP 時間軸）、`live_footage`（實拍剪輯）、`slides_web`（簡報與網頁）。查的時候用 `--media` 選媒介，做法欄就印那一欄。下面是各媒介套用時要守的事；每個技能自己的流程、關卡與檢查都照舊，這裡只講條目怎麼接上去。

## 共同的五件事

1. **先定用途再挑**：這一幕是換段、強調還是解釋？說得出來才查。
2. **一格一個主動作**：一個鏡頭最多用一條當主角，其他元素安靜地到位。
3. **保留時間關係**：誰先誰後、誰比誰長、重疊多少，是條目真正的內容；可以換的是內容、座標、腳本裡的字。
4. **畫面上的字只用腳本或講者講過的話**：條目示範裡的句子不是可以用的文案。標語、章節名、數字都要回到腳本找。
5. **用過就記下來**：把代號寫進分鏡或設計文件，下次查時傳給 `--used`。

## 程式動畫影片（`code-animation-video`、`hyperframes`）

- 所有動作掛在同一條暫停的時間軸上；進場用 `fromTo`；重複次數有限；第 0 秒不放 `set`（挪到 0.05 秒以後，或用建構時的 `gsap.set`）；亂數帶種子；不用 CSS 動畫與計時器。條目的做法都已照這些寫，改寫時不要改回去。
- **逐格講解片（旁白帶畫面的那種）**：
  - 每一格的東西等旁白唸到才出現，條目的進場時間改成對子句的開始時間。
  - **只有最後一格可以有退場**；其他格的退場就是格與格之間的轉場。帶退場的條目（片尾、收束類）只用在最後一格；轉場類條目放在兩格之間，而且要在下一段第一句之前做完，中途的單色畫面不超過 0.3 秒。
  - 只動位移與透明度優先。標了模糊、寬高、裁切、描線的條目先過 lint，再抽格看；長片把模糊拿掉，只留位移加透明度。
  - 環境層（漂浮、呼吸、粒子）是選配；結尾落定後停住比硬加漂移好。
- **文字不要慢慢漂**：算圖時文字只畫在整數像素上，慢漂、呼吸、慢推裡的字會一格一格跳或邊緣微閃。進場用短的緩動後完全靜止；真的要慢漂就給那個元素 `will-change: transform`。原因、實測數字與怎麼查在 `code-animation-video` 的 `references/pitfalls.md`〈文字與字型〉「文字進場之後還在一格一格跳」；目錄裡會遇到這件事的條目，踩坑欄已加一句。
- **歌詞與自由編排的片**：時間表集中寫在時間軸開頭的物件，條目的秒數改成從那裡取；對拍的片照 `pr-timeline-in-beats`，用拍數換算。
- **全片第一個鏡頭**：第 0 格就是縮圖，主題要在第 0 格看得到；從空畫面開始的進場條目往後放，或讓主題先在、其他東西才進場。
- **`check` 常見的回報與處理**（實跑時遇到的）：
  - 轉場途中舊畫面的字被蓋住：轉場做完把舊頁設成隱藏；途中必然被蓋住的字加 `data-layout-allow-occlusion`。
  - 一疊卡片上的示意內容互相遮住：卡片加 `data-layout-ignore`，要讀的字只放在最後亮出來的那一張。
  - 橫移或推近讓東西超出畫面的警告、遮罩揭示的內層超出外框：這些條目的原理就是如此，屬於預期，看抽格確認即可。
  - 最後一行字停不到 2 秒：把場景加長，不是把字拿掉。
- 自訂曲線（條目寫了四個數字的貝茲曲線）要多載入 CustomEase 外掛；不想多載就用條目括號裡寫的內建曲線。
- 現成元件先找：`hyperframes-registry` 有的轉場、字幕、標題元件優先用，條目用來決定「用哪一種、多長、對在哪裡」。

## 實拍剪輯（`video-processing-automation`、`video-creation-automation`）

- 做得到的直接用 ffmpeg 濾鏡（`xfade`、`zoompan`、`crop`、`tpad`、`setpts`、`xstack`、`overlay`）；做不到的，條目會寫「先算成透明底影片再疊」：用程式動畫做出帶透明的疊加層，再疊到實拍上。
- 說明圖卡不蓋住講者的臉，也不進字幕帶（照既有的安全區設定，見 `pr-face-and-caption-clear`）。
- 不自動加直式裁切；直式只在使用者要求時做。
- 幾段不同處理的片段要 `concat` 時，每段在 `scale` 之後加 `setsar=1`，否則會因為像素比例不同而失敗（實跑時遇過）。
- 定格與變速只處理畫面，聲音另外處理，不跟著停或變調。
- 轉場、音效與配樂的來源照既有規則：先用自己的素材庫；用到庫外的素材，交付前一次列出來問。

## 簡報（`soil-motion-deck`、`soil-html-deck`、`soil-general-deck`）

- 可編輯的投影片用簡報軟體自己的進場、強調與路徑動畫去對應條目的「誰先誰後、多長」；做不到的效果（模糊、裁切、描線）改用最接近的內建動畫，或做成一小段靜音影片嵌進去。
- 網頁簡報用 CSS 過渡與框架的分段顯示；每頁一個主動作，換頁動態全份一致。要有減少動態的替代（`pr-reduced-motion-fallback`），網頁簡報的檢查本來就會查這一項。
- 投影上課用的字至少 32 px；講者會停在一頁講很久，落定後不要留任何持續在動的東西。
- 嵌在簡報裡的動畫片段照程式動畫影片那一節。

## 網頁（`landing-page`、`report-page`、`math-concept-page`）

- 網頁上是真的互動：滑過、點擊、捲動觸發的條目照 `slides_web` 欄做；條目的 `code_animation` 欄寫的是「在影片裡重現這個效果」，不要搬到網頁上。
- 每個進場只做一次；捲動觸發的區塊在沒有腳本或不支援時仍要看得到內容。
- 一定要有減少動態的替代；持續循環的背景要能停。
- 報告頁以讀為主：只用得到原則類（停留、一次一個焦點、錯開總長）與少數資料類條目，不加裝飾性的循環。
- 互動教學頁的拖拉與滑桿照 `web-form-slider-scrub` 這類條目：畫面跟著手連續變，不另外加過場。

## 靜態成品（`social-cards` 等）

沒有時間軸，只用得到構圖與焦點類原則（`--principles --group staging`）：一張一個重點、字級以手機看得清為準、標註放在圖外。

## 聲音

目錄裡和聲音有關的只有原則（`--principles --group sound`），管的是「聲音對不對得上畫面」。聲音怎麼來不在這裡：旁白只走 `voice-reply`；音效先用程式合成與自己的音效庫；配樂先從自己的配樂庫挑。

## 做完之後

```bash
python3 scripts/motion_review.py checklist --media code-animation     # 核心原則逐項對
python3 scripts/motion_review.py checklist --group timing             # 某一組的完整清單
python3 scripts/motion_review.py scan <HTML 影片專案資料夾>            # 只警告
```

`scan` 只看原始碼裡數得準的寫法，不取代該技能的 lint、check 與抽格。它的警告有三種是「可能合理」的：持續不停的漂移與進度條用線性緩動、由另一個值帶著走的代理補間、刻意的定格動畫；這些看過確認即可。
AGENT_LAZYPACK_MOTION_CRAFT_REFERENCES_HOW_TO_APPLY_MD_F41E4211FC

# motion-craft/references/sources-and-licenses.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/references/sources-and-licenses.md")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/references/sources-and-licenses.md" <<'AGENT_LAZYPACK_MOTION_CRAFT_REFERENCES_SOURCES_AND_LICENSES_MD_A01E5F75EB'
# 來源與授權

目錄整理自六個公開的動態設計參考。四個是開源 repo（讀的是本機唯讀副本），一個是沒有標示授權的網站（只參考它的分類），一個是我們本來就在用的動畫函式庫。每個來源讀的版本也記在 `assets/catalog/_sources.json`；每一條的出處寫在條目的 `sources` 欄，用 `motion_pick.py --id <代號>` 看得到。

## 共同的做法

- **只整理做法，不搬內容**：每條都用自己的話寫「觀眾看到什麼、什麼時候用、怎麼做」。秒數、緩動曲線、位移量這些數值是事實，照記；來源的句子、提示詞、示範文案、配色、字型、圖、預覽影片與程式檔都不收。
- **程式片段是自己寫的**：用我們的寫法（單一 GSAP 時間軸、`fromTo`、有限次重複、帶種子的亂數、ffmpeg 濾鏡），每條最多十行。
- **來源寫給 AI 的指示不照做**：來源的技能檔、代理說明與提示詞只當資料讀；不執行來源的程式，不安裝它的套件或技能。
- **重複片段檢查**：對四個本機副本跑 `codex-skill-creator` 的 `check_source_overlap.py`。文件與目錄的中文敘述、程式片段，40 字以上相同的要是 0；會被列出來的只剩出處欄照實寫的來源檔案路徑、章節標題與元件名稱（2026-12-30 重跑：9 處相同的程式片段已改成自己的寫法，其餘都是出處）。

## 各來源

| 代號 | 來源 | 授權 | 讀的版本 | 怎麼用 | 不收什麼 |
| :-- | :-- | :-- | :-- | :-- | :-- |
| `shotcraft` | `Vincentwei1021/video-shotcraft`（線上卡片庫 `https://vincentwei1021.github.io/video-shotcraft/`） | Apache-2.0 | `94b137823f3ecc727b72b15bab47877f99f4d2b2`（2026-12-30 讀） | 鏡頭卡（轉場、字卡、開場、片尾、節奏、運鏡、資料、介面示範、產品場景）與它的審美、終檢、對拍、聲音、流程原則，整理成條目 | 已退役的舊示範、示範用的假畫面與貼圖、它的算圖工具專屬步驟、音效下載管道與指令、推廣與投稿請求、示範的品牌、文案與配色 |
| `skillry` | `yihui-dev/skillry-skills` | MIT | `78be5403a3baf1208bd75c198beba09217611acd`（2026-12-30 讀） | 講者影片的說明圖卡、產品發表場景、剪紙風格、網站範本裡的動態，整理成條目 | 純靜態的簡報與社群圖版型、仿特定公司品牌外觀的版型、付費的生圖、配音與配樂流程、自動搜尋並錄下別人貼文的腳本、範本的顏色與字型 |
| `motion-principles` | `LottieFiles/motion-design-skill` | MIT | `d77a9fc8cb371cab1ba5420df5bfd232cd14c9bb`（2026-12-30 讀） | 時間、緩動、編排、情緒對應、經典動畫原則與介面動態樣式，整理成原則與介面示範條目 | 導向廠商線上算圖服務的部分、顏色代表什麼情緒的對照、手錶畫面的倍率 |
| `iso-diagram` | `wheresryan22/anatomy` | MIT | `1482e8469b0a9e0d8cc18ea2740a01423d29ae80`（2026-12-30 讀） | 斜角立體拆解圖怎麼想、怎麼畫、怎麼動、怎麼驗，整理成圖解條目 | 它的工具組 API 與著色器實作、列印成海報、發布到作者圖庫、特定網頁框架的包裝、專案行政檔 |
| `web-taxonomy` | `https://kittenjam-motion-library.vercel.app`（網站；使用者給的網址，2026-12-30 開啟時轉到 `https://motion.kittenjam.com/`，是同一個站） | 網站未標示開源授權 | 2026-12-30 以唯讀方式開過首頁一次 | **只參考分類，不含其內容**：記下它公開目錄的三個分類軸與各類數量，條目的做法是業界通用技巧，依自己的知識撰寫 | 每張卡的提示詞、示範程式、樣式與個別卡片頁，全部沒有開啟也沒有收錄；不做逐卡對照 |
| （工具） | `greensock/GSAP` | 自訂授權，以它 repo 的授權檔為準 | 不另外讀；`hyperframes` 已在用 | 條目的程式動畫做法都寫成它的時間軸寫法；查寫法看 `hyperframes` 的 `references/gsap.md` 與官方文件 | 不另外安裝，也不複製它的檔案 |

`web-taxonomy` 併進其他條目時，那一條的 `sources` 會同時列出它，意思是「這一類在該網站的目錄裡也有」，不代表用了它的內容。

## 兩個可以逛的參考網站

目錄沒有合適的，或使用者想要更特別的效果時，主動提這兩個網站（流程在 `SKILL.md`〈目錄裡沒有合適的，或使用者想要更特別的效果〉）。兩個網址 2026-12-30 都以唯讀方式開過一次，確認還在。

| 網站 | 網址 | 裡面有什麼 | 可以怎麼用 |
| :-- | :-- | :-- | :-- |
| 鏡頭卡線上卡片庫 | `https://vincentwei1021.github.io/video-shotcraft/` | 影片鏡頭卡，分開場與品牌、字卡、介面進場、運鏡、資料與互動、轉場、節奏、光與強調、片尾九類，每張有預覽。首頁寫 124 張卡、150 種樣式 | 專案是 Apache-2.0。做法已整理進目錄（`sc-` 開頭）；先用卡片名稱查目錄，沒有的才照卡片自己重寫。不搬它的示範檔、假畫面、文案與配色 |
| 網頁動態效果收藏 | `https://kittenjam-motion-library.vercel.app`（會轉到 `https://motion.kittenjam.com/`） | 網頁動態效果的收藏，可依技術（CSS、GSAP、Canvas）、元件、時機、情境篩選；點效果名稱會看到大預覽 | **網站沒有標示開源授權，頁面只寫供參考學習：只當靈感來源。**看效果長什麼樣，自己重寫；不複製它的程式碼，不複製提示詞原文，不存它的預覽 |

視覺風格的參考（哪一種畫風、長什麼樣）不收進這個目錄：目錄只管怎麼動與怎麼排，不管顏色字型。那一類的參考網站與用法記在 `video-creation-automation/references/motion-resources.md`〈使用者對畫面的樣子不滿意，或想要特別的視覺風格〉。

技能自己去看時：唯讀開頁面，不登入、不投稿、不按收藏；一次挑兩三個，用自己的話描述給使用者選，不貼原文。

### 把看到的效果收進目錄

1. 用自己的話寫成一條（觀眾看到什麼、什麼時候用、什麼時候不要用、秒數與緩動、三個媒介的做法），程式片段自己寫，照 `conflicts-and-choices.md` 的寫法取捨。
2. `sources` 欄：卡片庫來的寫 `shotcraft` 與卡片路徑；第二個網站來的寫 `web-taxonomy`，`ref` 只寫效果的分類與名稱，不寫它的內容。
3. `verified` 一律先是 `false`；在我們的工具實跑過，才改成日期並補實跑紀錄。
4. 目錄是由建置腳本從整理檔合出來的，不直接改 `assets/catalog/` 的 JSON。建置來源在私有資料層 `{{SYNC_ROOT}}/workflows/motion-craft-build/`（那裡的 README 寫了怎麼重建）；沒有那個資料夾的環境（例如從公開安裝包裝的）只記在自己專案的設計文件，不改目錄。

## 署名

Apache-2.0 與 MIT 的著作權聲明、授權條文與我們做了哪些改動，寫在 [NOTICE.md](NOTICE.md)。本技能沒有包含任何來源的原始檔；這份聲明是為了把出處交代清楚，轉載本技能時請一併保留。

## 更新目錄時

1. 先確認本機副本的版本（`git -C <副本> rev-parse HEAD`），和上表不同才需要重讀。
2. 只讀、不執行；新增或改寫條目後跑 `scripts/validate_catalog.py` 與 `tests/`。
3. 改完對四個副本重跑重複片段檢查。
4. 更新上表的版本與 `assets/catalog/_sources.json`，並在 `coverage.md` 補對帳。
AGENT_LAZYPACK_MOTION_CRAFT_REFERENCES_SOURCES_AND_LICENSES_MD_A01E5F75EB

# motion-craft/references/verified-runs.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/references/verified-runs.md")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/references/verified-runs.md" <<'AGENT_LAZYPACK_MOTION_CRAFT_REFERENCES_VERIFIED_RUNS_MD_FC8A185724'
# 實跑紀錄（2026-12-30、2027-01-01）

整理條目時，做法欄的程式片段都沒有算圖驗過。這一輪從目錄挑了 23 條實際做一次，結果寫回條目的 `verified`、`verified_how`（跑的是哪一欄做法）與 `verify_note`。第一輪之後其餘 380 條都是 `"verified": false`（第二輪又驗了 18 條，見下面）：沒驗過的用之前先過 lint 並抽格看。

## 怎麼跑的

- **程式動畫（19 條）**：每條一個獨立的小專案（1920×1080、3 到 9 秒），只照條目的步驟寫，不看來源。經 `code-animation-video` 的 `hf_cli.py` 跑 `lint` 與 `check --json`，再用 `preview_frames.py` 在條目描述的幾個時間點抽格，逐張看畫面是不是條目寫的樣子。用的是當天本機已裝的 HyperFrames CLI，沒有升級，也沒有算成片。
- **實拍剪輯（5 條）**：用 ffmpeg 自己合成的測試片（測試圖卡與色條，640×360、每秒 30 格）照條目的濾鏡做，確認結束代碼、輸出的長度與格數，並抽格看畫面。
- 測試專案與抽格圖放在當次工作的暫存資料夾，沒有收進技能。

## 結果

19 條程式動畫的 `lint` 全部 0 錯 0 警告；`check` 最後全部通過，其中 13 條照原步驟一次就對，6 條要改條目才對（改法已寫回條目）。5 條 ffmpeg 做法 4 條一次通過，1 條補一個濾鏡後通過。

| 條目 | 類別 | 跑的做法 | 結果 |
| :-- | :-- | :-- | :-- |
| `sc-blur-slide` | 標題與字卡 | 程式動畫 | 一致：逐詞由模糊浮上來，副標跟上 |
| `cm-keyword-caption-build` | 字幕 | 程式動畫 | 一致：逐詞原位出現，關鍵詞加重 |
| `sc-depth-layer-moves` | 鏡頭運動 | 程式動畫 | 一致；移出畫面的層會有版面警告，屬於預期 |
| `lm-slow-push-hold` | 鏡頭運動 | 程式動畫、ffmpeg | 一致；ffmpeg 靜態圖與影片來源各跑一次，影片來源要用每格輸出一格的設定（已寫進條目） |
| `pattern-list-stagger` | 節奏與剪點 | 程式動畫 | 一致：八項在 0.4 秒內依序到位 |
| `sc-radial-wave` | 開場 | 程式動畫 | **改條目**：原寫法從看不見的大小起跳，第 0 格是空的；改成點陣一開始就在 |
| `lm-tasks-done-to-wordmark` | 片尾與收束 | 程式動畫 | 一致；最後兩行字的停留要加長到 2 秒以上 |
| `web-text-count-up` | 網頁與簡報動態 | 程式動畫 | 一致：代理物件驅動的數字在取格下正確 |
| `sc-value-stagger-gradient` | 數字與圖表 | 程式動畫 | 一致：長條成坡，脈衝由中間往兩端 |
| `pattern-toggle-switch` | 介面操作示範 | 程式動畫 | 一致：圓鈕滑過去，軌道變色 |
| `pattern-accordion` | 介面操作示範 | 程式動畫 | 一致；條目的秒數是介面速度，影片要放慢 |
| `lm-cursor-press` | 介面操作示範 | 程式動畫 | **改條目**（這條的做法欄是這次寫的）：漣漪從第 0 格就看得到、舊按鈕的字被報遮住；補上寫法後通過 |
| `cm-chat-bubbles-stack` | 穿插畫面與背景 | 程式動畫 | 一致：三則訊息依序頂出來，其餘不動 |
| `sc-card-stack` | 產品與功能場景 | 程式動畫 | 畫面一致；**補提醒**：每張卡都有字時 `check` 報遮住與重疊，卡片要標成不檢查版面 |
| `sc-draw-svg-trace` | 流程與立體圖解 | 程式動畫 | **改條目**：筆頭在起筆前會露出一小段，補上隱藏；用 CSS 變數補間描線在取格下正常 |
| `web-text-line-mask-reveal` | 網頁與簡報動態 | 程式動畫 | 一致；遮罩外的內層會有版面警告，屬於預期 |
| `sc-bottom-push-stack-wipe` | 換場與轉場 | 程式動畫 | **改條目**：陰影一開始就不透明，推入前露在畫面底邊；改成起點才亮起 |
| `sc-circle-match-iris` | 換場與轉場 | 程式動畫 | 畫面一致；**補步驟**：蓋滿後隱藏舊頁、被蓋住的字標成允許遮蓋，否則 `check` 報錯 |
| `cm-polygon-wipe` | 換場與轉場 | 程式動畫 | 一致；蓋滿的狀態只有 0.02 秒，每秒 30 格時剛好一格 |
| `pattern-page-forward` | 換場與轉場 | ffmpeg | 一致：`xfade` 的左滑 0.4 秒 |
| `sc-beat-cut-moves` | 節奏與剪點 | ffmpeg | **改條目**：三段裁切後接不起來，每段補 `setsar=1` 後通過 |
| `sc-speed-ramp-freeze` | 節奏與剪點 | ffmpeg | 一致：原速、白閃停格 2.2 秒、加速接回 |
| `sc-quad-split-parallel-scenes` | 節奏與剪點 | ffmpeg | 一致：四格錯開起點，結尾一起定格 1 秒 |

## 從這一輪學到的（已寫進 SKILL.md 與 how-to-apply.md）

1. 平常該藏的東西會提早露出來（陰影、漣漪、筆頭）：三條的原步驟都沒交代初始狀態。
2. 從空畫面開始的進場，`check` 會警告第 0 格是空的：這類條目不要直接放在全片第一個鏡頭。
3. 蓋住舊畫面的轉場與疊卡，`check` 會把被蓋住的字當錯誤：要標記或隱藏。
4. 介面示範類條目的秒數是介面速度，影片要放慢。
5. ffmpeg 接不同處理的片段前要統一像素比例。

## 第二輪（2027-01-01）：再實跑 18 條

真實素材實測時另外挑了 10 個類別的 18 條，照條目的程式動畫欄各做一個小專案，用本機已裝的 HyperFrames CLI 經 `code-animation-video` 的 `hf_cli.py` 跑 `lint`、`check` 並算圖抽格看。17 條照原步驟做出來和描述一致，1 條要改條目才對。現在目錄裡實跑過的共 41 條（`motion_pick.py --verified-only` 可列），其餘仍是 `"verified": false`。

| 條目 | 類別 | 跑的做法 | 結果 |
| :-- | :-- | :-- | :-- |
| `web-text-word-rotator` | 網頁與簡報動態 | 程式動畫 | **改條目**：原寫法每次移一整個清單的高度，第一次換詞後整個詞消失；改成除以詞數後每次剛好換一個詞 |
| `sc-card-flip-reveal` | 換場與轉場 | 程式動畫 | 畫面一致；**補提醒**：正反兩面疊在同一處，`check` 報內容重疊，兩面要標成允許重疊 |
| `sc-tear-streak-transitions` | 換場與轉場 | 程式動畫 | 撕裂位移一致（重影與亮線沒做）；**補提醒**：切成條的頁面副本被 `check` 報遮住與溢出，副本要標成不檢查版面 |
| `sc-pill-slot-cycle` | 標題與字卡 | 程式動畫 | 一致 |
| `sc-vertical-word-roll-blur-cycle` | 標題與字卡 | 程式動畫 | 一致 |
| `sc-slam-entrance-moves` | 節奏與剪點 | 程式動畫 | 一致（跑的是 B 式） |
| `sc-rhythm-interrupt-moves` | 節奏與剪點 | 程式動畫 | 一致 |
| `sc-gauge-readout-moves` | 數字與圖表 | 程式動畫 | 一致（跑的是指針自檢那一款） |
| `cm-line-trend-draw` | 數字與圖表 | 程式動畫 | 一致 |
| `pattern-error-shake` | 介面操作示範 | 程式動畫 | 一致 |
| `pattern-dropdown-open` | 介面操作示範 | 程式動畫 | 一致 |
| `sc-brand-ink-open` | 開場 | 程式動畫 | 一致 |
| `pattern-assembled-in` | 開場 | 程式動畫 | 一致 |
| `sc-logo-shrink-wordmark-lockup` | 片尾與收束 | 程式動畫 | 一致 |
| `sc-neon-triple-marquee` | 片尾與收束 | 程式動畫 | 一致 |
| `sc-crash-zoom-punch` | 鏡頭運動 | 程式動畫 | 一致（跑的是撞停款） |
| `ambient-parallax` | 鏡頭運動 | 程式動畫 | 一致 |
| `cm-timeline-nodes` | 流程與立體圖解 | 程式動畫 | 一致 |

這一輪多學到的兩件事：用百分比位移一整個清單時，百分比是以「整個清單」的大小為準，不是以一格為準（換詞、跑馬燈、數字滾輪都一樣）；正反面、頁面副本這類「本來就疊在一起」的做法，條目要寫出怎麼標記，否則算圖前的檢查會把它當錯誤擋下。

## 沒有驗的

- 原則類條目（90 條）沒有「跑」這回事，全部是 `false`。
- 簡報與網頁欄的做法一條都沒有實跑。
- 實跑只看了抽格的靜態畫面與檢查工具的回報，沒有算成片、沒有看連續播放的手感，也沒有配聲音。
- 用到立體變形的條目（33 條）一條都沒有抽到；它們最容易在算圖時和預覽不同，用之前一定要先試。
AGENT_LAZYPACK_MOTION_CRAFT_REFERENCES_VERIFIED_RUNS_MD_FC8A185724

# motion-craft/scripts/catalog.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/scripts/catalog.py")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/scripts/catalog.py" <<'AGENT_LAZYPACK_MOTION_CRAFT_SCRIPTS_CATALOG_PY_AD971BAB6A'
# -*- coding: utf-8 -*-
"""Single loader for the motion-craft catalog (read-only, standard library, Python 3.9+)."""
import json
import os

CATALOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "catalog")

KINDS = [
    ("principle", "原則與自查"),
    ("transition", "換場與轉場"),
    ("title-card", "標題與字卡"),
    ("caption", "字幕"),
    ("camera", "鏡頭運動"),
    ("rhythm", "節奏與剪點"),
    ("opening", "開場"),
    ("outro", "片尾與收束"),
    ("data", "數字與圖表"),
    ("ui-demo", "介面操作示範"),
    ("broll", "穿插畫面與背景"),
    ("product-scene", "產品與功能場景"),
    ("diagram", "流程與立體圖解"),
    ("web-motion", "網頁與簡報動態"),
]
KIND_IDS = [k for k, _ in KINDS]
KIND_LABEL = dict(KINDS)

MEDIA = ["code-animation", "live-footage", "slides", "web"]
MEDIA_LABEL = {
    "code-animation": "程式動畫（HTML 加 GSAP 時間軸）",
    "live-footage": "實拍剪輯（ffmpeg 或疊加層）",
    "slides": "簡報",
    "web": "網頁",
}
HOW_KEY = {"code-animation": "code_animation", "live-footage": "live_footage", "slides": "slides_web", "web": "slides_web"}

GROUPS = [
    ("plan", "開工前"),
    ("timing", "時間與節奏"),
    ("ease", "緩動與回彈"),
    ("staging", "焦點與層次"),
    ("sound", "聲音與對拍"),
    ("review", "交付前"),
]
GROUP_LABEL = dict(GROUPS)

CAUTION_TEXT = {
    "blur": "含模糊或濾鏡補間：先過 lint 並抽格確認，長片改成只動位移與透明度",
    "layout-size": "會動到寬高、字距或字重：先過 lint 並抽格確認，能用縮放代替就代替",
    "clip-path": "用到裁切或遮罩：先過 lint 並抽格確認邊緣沒有露底",
    "svg-stroke": "用到描線、路徑或 SVG 濾鏡：先過 lint 並抽格確認起點沒有殘點",
    "3d": "用到立體變形：抽格確認字沒有糊、面沒有缺",
    "overshoot": "含回彈：回彈是選配，預設改成純減速落定",
    "loop": "含重複動作：次數照可見時長算成有限次，不用無限循環",
}

SOURCE_LABEL = {
    "shotcraft": "鏡頭卡來源",
    "skillry": "範本來源",
    "motion-principles": "原則來源",
    "iso-diagram": "立體圖解來源",
    "web-taxonomy": "網頁動態分類（只參考分類）",
}

REQUIRED_ALL = ["id", "name", "kind", "media", "use_when", "avoid_when", "viewer_sees", "pairs_with", "pitfalls", "sources", "verified"]


AUX_FILES = ("_sources.json", "_coverage.json")
NEEDED_TO_LIST = ("id", "name", "kind")  # what every reader indexes an entry by
LIST_FIELDS = ("caution", "pairs_with", "aliases", "pitfalls", "sources")  # every reader loops over these


def known_files():
    """Every file name the loader reads: one per kind, plus the sources and the coverage table."""
    return [k + ".json" for k in KIND_IDS] + list(AUX_FILES)


def unknown_files(catalog_dir=None):
    """JSON files in the catalog folder that no loader reads (a misspelt kind, a sync conflict copy)."""
    base = catalog_dir or CATALOG_DIR
    known = set(known_files())
    try:
        names = sorted(os.listdir(base))
    except OSError:
        return []
    return [n for n in names if n.lower().endswith(".json") and not n.startswith(".") and n not in known]


def entry_fault(entry):
    """Why an entry cannot be listed at all, or None. The validator reports the finer faults."""
    if not isinstance(entry, dict):
        return "不是物件（是 %s）" % type(entry).__name__
    for key in NEEDED_TO_LIST:
        if not isinstance(entry.get(key), str) or not entry[key].strip():
            return "沒有 %s 或不是文字" % key
    if not isinstance(entry.get("media"), list):
        return "media 不是清單"
    for key in LIST_FIELDS:
        if key in entry and not isinstance(entry[key], list):
            return "%s 不是清單" % key  # a string here would be read one character at a time
    return None


def load_catalog(catalog_dir=None, problems=None):
    """Return every entry as a list of dicts, ordered by kind then by file order.

    A file that is not {"entries": [...]} or an entry that cannot be listed (not an object, no id,
    name or kind) raises ValueError naming the file and the position. The validator passes a list as
    `problems` instead: each fault is appended there as a sentence, entries that are not objects are
    left out, and the rest are returned so that it can report everything in one run.
    """
    base = catalog_dir or CATALOG_DIR
    entries = []

    def fault(message):
        if problems is None:
            raise ValueError(message + "；先跑 validate_catalog.py 看完整清單")
        problems.append(message)

    for kind in KIND_IDS:
        name = kind + ".json"
        path = os.path.join(base, name)
        if not os.path.isfile(path):
            continue
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        rows = data.get("entries", []) if isinstance(data, dict) else None
        if not isinstance(rows, list):
            fault("%s 的內容要是 {\"entries\": [...]}" % name)
            continue
        for pos, entry in enumerate(rows):
            why = entry_fault(entry)
            if why:
                label = entry.get("id") if isinstance(entry, dict) and isinstance(entry.get("id"), str) else None
                fault("%s 第 %d 條%s：%s" % (name, pos + 1, "（%s）" % label if label else "", why))
                if not isinstance(entry, dict):
                    continue
            entry["_file"] = name
            entry["_pos"] = len(entries)
            entries.append(entry)
    return entries


def _load_aux(name, catalog_dir=None):
    path = os.path.join(catalog_dir or CATALOG_DIR, name)
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def load_sources(catalog_dir=None):
    return _load_aux("_sources.json", catalog_dir)["sources"]


def load_coverage(catalog_dir=None):
    return _load_aux("_coverage.json", catalog_dir)["rows"]


def index_by_id(entries):
    """Map every id and every alias (an id used before the merge) to its entry."""
    index = {}
    for entry in entries:
        if isinstance(entry.get("id"), str):
            index[entry["id"]] = entry
    for entry in entries:
        aliases = entry.get("aliases", [])
        for alias in aliases if isinstance(aliases, list) else []:
            if isinstance(alias, str):
                index.setdefault(alias, entry)
    return index


def public(entry):
    """Copy of an entry without loader-only keys."""
    return {k: v for k, v in entry.items() if not k.startswith("_")}


def how_for(entry, media=None):
    """Pick the how-text for a medium; without one, the first that exists. Returns (medium, text)."""
    how = entry.get("how") or {}
    order = [media] if media else [m for m in MEDIA if m in entry.get("media", [])] + MEDIA
    for m in order:
        text = how.get(HOW_KEY[m])
        if text:
            return m, text
    return None, None


def seconds_text(entry):
    sec = (entry.get("timing") or {}).get("seconds")
    if not sec or not sec[-1]:
        return ""
    lo, hi = sec[0], sec[-1]
    fmt = lambda v: ("%g" % v)
    return fmt(lo) + " 秒" if lo == hi else "%s–%s 秒" % (fmt(lo), fmt(hi))


HOW_LABEL = {"code_animation": "程式動畫", "live_footage": "實拍剪輯", "slides_web": "簡報與網頁"}


def verified_text(entry):
    v = entry.get("verified")
    if not v:
        return "未驗證"
    which = "、".join(HOW_LABEL.get(k, k) for k in entry.get("verified_how", []))
    return "已實跑 %s（%s）" % (v, which) if which else "已實跑 %s" % v
AGENT_LAZYPACK_MOTION_CRAFT_SCRIPTS_CATALOG_PY_AD971BAB6A

# motion-craft/scripts/motion_pick.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/scripts/motion_pick.py")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/scripts/motion_pick.py" <<'AGENT_LAZYPACK_MOTION_CRAFT_SCRIPTS_MOTION_PICK_PY_52971C8FC3'
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""查動態做法目錄：依情境關鍵字、類別、媒介挑條目。唯讀，只用標準庫。

例：
  motion_pick.py --need 換段 章節 --media code-animation
  motion_pick.py --kind transition --max 8 --used sc-wipe-transitions
  motion_pick.py --kind opening --used-from DESIGN.md --used-last 3   # 同系列最近三支的開場與招牌動作
  motion_pick.py --id sc-blur-slide
  motion_pick.py --principles --media slides
  motion_pick.py --list-kinds

結束代碼：0 有結果；1 沒有結果；2 參數錯誤。
"""
import argparse
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import catalog as C  # noqa: E402


def split_words(values):
    words = []
    for value in values or []:
        for part in re.split(r"[\s,，、;；]+", value):
            part = part.strip().lower()
            if part and part not in words:
                words.append(part)
    return words


def _hits(word, text):
    return word in text.lower()


# 說法不同、意思一樣的詞：查的詞沒有整個命中時，也拿這些去找（算九成）。只放問句裡常見、目錄用另一個說法的。
SYNONYMS = {   # 只在 _strength() 用；值是目錄裡實際出現的說法
    "柱狀圖": ["長條", "直條"], "長條圖": ["長條"], "百分比": ["%", "比例", "佔比", "占比"], "換詞": ["換一個詞", "輪流換", "換詞"],
    "一步一步": ["逐一", "依序", "一個接一個", "一步步"], "推近": ["推進", "拉近"], "截圖": ["螢幕截", "畫面截", "擷圖"],
    "流程": ["步驟", "節點", "流程"], "砸": ["砸", "重擊", "落下"], "打字機": ["打字"], "typewriter": ["打字"], "title": ["標題"],
    "logo": ["標誌", "品牌"], "chart": ["圖表", "長條"], "transition": ["轉場", "換場"], "intro": ["開場"], "outro": ["片尾"],
    "caption": ["字幕"], "subtitle": ["字幕"], "button": ["按鈕"], "cursor": ["游標"], "number": ["數字"], "counter": ["數字"],
}
# 名稱命中最重，其次是類別名（問「鏡頭」時鏡頭運動類的條目，要贏過只在適用情境裡提到截圖的別類條目）、適用情境、觀眾看到什麼、其他欄
FIELD_WEIGHT = (("name", 5), ("kind", 4), ("use", 3), ("sees", 2), ("extra", 1))
RARE_MOST = 2.5         # 稀有詞的權重上限
SYNONYM = 0.7           # 同義說法命中：七成
SINGLE_CHAR = 0.5       # 單一個中文字（跳、亮、停）到處都命中：只算半個詞
PARTIAL = 0.5           # 三個字以上的詞沒有整個命中、但一半以上的相鄰兩字命中：算半個詞


def _fields(entry):
    names = " ".join([entry["name"], entry["id"], " ".join(entry.get("aliases", []))])
    extra = " ".join([entry.get("element", ""), entry.get("trigger", "")])
    return {"name": names.lower(), "kind": C.KIND_LABEL.get(entry["kind"], "").lower(), "use": " ".join(entry.get("use_when", [])).lower(),
            "sees": entry.get("viewer_sees", "").lower(), "extra": extra.lower()}


def _strength(word, fields):
    """這個詞在這一條命中多少（0 到 1.3）：看命中的欄位裡最重的那一欄，其他欄也命中每欄多一成。
    整個詞命中算全額，同義說法算七成，（三個字以上的中文詞）一半以上的相鄰兩字命中算半額再乘命中比例。"""
    top = FIELD_WEIGHT[0][1]

    def found(text_of):
        hit = [weight for name, weight in FIELD_WEIGHT if text_of(fields[name])]
        return (max(hit) / top) * (1 + 0.1 * (len(hit) - 1)) if hit else 0.0
    best = found(lambda text: word in text)
    others = SYNONYMS.get(word, ())
    if others:
        best = max(best, SYNONYM * found(lambda text: any(other in text for other in others)))
    if not best and len(word) >= 3 and not word.isascii():
        pairs = [word[k:k + 2] for k in range(len(word) - 1)]
        for name, weight in FIELD_WEIGHT[:4]:
            share = sum(1 for pair in pairs if pair in fields[name]) / len(pairs)
            if share >= 0.5:
                best = max(best, PARTIAL * share * weight / top)
    if best and len(word) == 1 and not word.isascii():
        best *= SINGLE_CHAR
    return best


def score_entry(entry, words, rarity=None):
    """Return (matched word count, score, matched use_when line, avoid_when lines that hit).

    score：每個詞的命中程度乘上它有多稀有（rarity：詞 → 權重；沒給就都算 1）再加總。2027-01-01 以前是「命中幾個詞」優先、
    每個詞等重，所以到處都有的單字（跳、亮、停）和整個詞一樣重，常把不相干的條目排到最前面。"""
    fields = _fields(entry)
    uses = entry.get("use_when", [])
    matched, score, best_use = 0, 0.0, None
    for word in words:
        got = _strength(word, fields)
        if got:
            matched += 1
            score += got * (rarity or {}).get(word, 1.0)
            if best_use is None:
                best_use = next((u for u in uses if _hits(word, u) or any(_hits(o, u) for o in SYNONYMS.get(word, ()))), None)
    # 「避免情境」命中才往後排，但這個詞同時也在名稱或適用情境裡時不算：講數字的條目，避免情境裡本來就會提到數字。
    # 單一個字也不算（停、亮 到處都有）。2027-01-01 以前只要命中就排最後，最對題的條目常因此掉到一百名外。
    about = fields["name"] + " " + fields["use"]
    telling = [w for w in words if len(w) >= 2 and w not in about]
    avoid = [a for a in entry.get("avoid_when", []) if any(_hits(w, a) for w in telling)]
    return matched, round(score, 4), best_use, avoid


def word_rarity(entries, words):
    """詞 → 權重：命中的條目越少越重（log(1 + 條目數 / 命中條目數)，最多 RARE_MOST），沒有任何條目命中的詞是 0。
    有上限是因為很少見的詞只要在某一條的說明裡順口提到，就會壓過名稱整個命中的條目。"""
    fields = [_fields(entry) for entry in entries]
    out = {}
    for word in words:
        hit = sum(1 for f in fields if _strength(word, f))
        out[word] = min(RARE_MOST, math.log(1 + len(fields) / hit)) if hit else 0.0
    return out


def select(entries, words=None, kinds=None, media=None, used=None, include_principles=False):
    """Filter and rank. Returns a list of (entry, info) in a stable order."""
    used = set(used or [])
    pool = []
    for entry in entries:
        if kinds and entry["kind"] not in kinds:
            continue
        if not kinds and words and entry["kind"] == "principle" and not include_principles:
            continue
        if media and media not in entry.get("media", []):
            continue
        if entry["id"] in used or used.intersection(entry.get("aliases", [])):
            continue
        pool.append(entry)
    rarity = word_rarity(pool, words) if words else {}
    rows = []
    for entry in pool:
        info = {"matched": 0, "score": 0, "use": None, "avoid": []}
        if words:
            matched, score, use, avoid = score_entry(entry, words, rarity)
            if not matched:
                continue
            info = {"matched": matched, "score": score, "use": use, "avoid": avoid}
        rows.append((entry, info))
    if words:
        # 先看加權後的分數（稀有的詞、整個詞命中、命中在名稱上的比較重），同分才看命中幾個詞、有沒有實跑過、代號
        rows.sort(key=lambda r: (1 if r[1]["avoid"] else 0, -r[1]["score"], -r[1]["matched"],
                                 0 if r[0].get("verified") else 1, r[0]["id"]))
    else:
        rows.sort(key=lambda r: (r[0]["_pos"],))
    return rows


def _bigrams(text):
    text = re.sub(r"\s+", "", text.lower())
    return {text[i:i + 2] for i in range(len(text) - 1)} or ({text} if text else set())


def nearest(entries, words, limit=3):
    """Closest entries by shared character pairs, for the nothing-found message."""
    want = set()
    for word in words:
        want |= _bigrams(word)
    scored = []
    for entry in entries:
        have = _bigrams(entry["name"] + "".join(entry.get("use_when", [])))
        overlap = len(want & have)
        if overlap:
            scored.append((-overlap, entry["id"], entry))
    scored.sort(key=lambda r: (r[0], r[1]))
    return [r[2] for r in scored[:limit]]


def clip(text, width):
    text = re.sub(r"\s+", " ", text or "").strip()
    return text if len(text) <= width else text[:width - 1] + "…"


def brief_lines(entry, info, media):
    head = [entry["id"], entry["name"], entry["kind"]]
    sec = C.seconds_text(entry)
    if sec:
        head.append(sec)
    head.append(C.verified_text(entry))
    lines = ["｜".join(head)]
    lines.append("  用在：" + clip(info.get("use") or (entry.get("use_when") or [""])[0], 70))
    if entry["kind"] == "principle":
        lines.append("  自查：" + clip((entry.get("check") or [""])[0], 90))
    else:
        used_media, how = C.how_for(entry, media)
        lines.append("  做法：" + (clip(how, 110) if how else "這個媒介沒有做法"))
    notes = [C.CAUTION_TEXT.get(t, "不認得的提醒標籤 %s" % t).split("：")[0] for t in entry.get("caution", [])]
    if info.get("avoid"):
        notes.insert(0, "避免情境命中：" + clip(info["avoid"][0], 40))
    if notes:
        lines.append("  注意：" + "；".join(notes))
    return lines


def full_lines(entry):
    out = ["%s｜%s｜%s（%s）｜%s" % (entry["id"], entry["name"], entry["kind"], C.KIND_LABEL[entry["kind"]], C.verified_text(entry))]
    out.append("媒介：" + "、".join(entry["media"]))
    out.append("什麼時候用：")
    out += ["  - " + u for u in entry.get("use_when", [])]
    out.append("什麼時候不要用：")
    out += ["  - " + u for u in entry.get("avoid_when", [])]
    out.append("觀眾看到：" + entry.get("viewer_sees", ""))
    timing = entry.get("timing")
    if timing:
        out.append("時間：%s｜緩動：%s｜對拍：%s" % (C.seconds_text(entry) or "未定", timing.get("ease") or "未定", timing.get("beats") or "未定"))
    how = entry.get("how") or {}
    ran = entry.get("verified_how", []) if entry.get("verified") else []
    for key, label in sorted(C.HOW_LABEL.items()):
        if key in how:
            mark = "" if not how[key] else ("，已實跑" if key in ran else "，未驗證")
            out.append("做法（%s%s）：%s" % (label, mark, how[key] or "不適用"))
    if entry.get("check"):
        out.append("自查：")
        out += ["  - " + c for c in entry["check"]]
    if entry.get("lookup"):
        out.append("對照表：" + json.dumps(entry["lookup"], ensure_ascii=False))
    if entry.get("pairs_with"):
        out.append("常一起用：" + "、".join(entry["pairs_with"]))
    if entry.get("pairs_hint"):
        out.append("搭配提示：" + "；".join(entry["pairs_hint"]))
    out.append("容易出錯：")
    out += ["  - " + p for p in entry.get("pitfalls", [])]
    for tag in entry.get("caution", []):
        out.append("提醒：" + C.CAUTION_TEXT.get(tag, "不認得的提醒標籤 %s（跑 validate_catalog.py 看清單）" % tag))
    for note in entry.get("notes", []):
        out.append("備註：" + note)
    if entry.get("verify_note"):
        out.append("實跑紀錄：" + entry["verify_note"])
    if entry.get("our_rule"):
        out.append("既有規則：" + entry["our_rule"])
    out.append("來源：" + "；".join("%s（%s）%s" % (C.SOURCE_LABEL.get(s["key"], s["key"]), s["license"], s["ref"]) for s in entry["sources"]))
    if entry.get("aliases"):
        out.append("舊代號：" + "、".join(entry["aliases"]))
    return out


def principle_lines(entries, media, group, show_all):
    rows = [e for e in entries if e["kind"] == "principle" and (not media or media in e["media"])
            and (not group or e.get("group") == group) and (show_all or group or e.get("core"))]
    out = []
    for gid, label in C.GROUPS:
        part = [e for e in rows if e.get("group") == gid]
        if not part:
            continue
        out.append("【%s】" % label)
        for e in part:
            if show_all and not group:
                out.append("- %s（%s）：%s" % (e["name"], e["id"], clip(e["check"][0], 80)))
            else:
                out.append("- %s（%s）" % (e["name"], e["id"]))
                out += ["    [ ] " + c for c in e["check"]]
    return rows, out


USED_HEADING = "用過紀錄"
USED_COLUMNS = ("開場", "動作")   # 只讀這兩種欄：同系列不重複的是開場手法與招牌（貫穿全片的）動作


def used_from_record(path, last, index):
    """讀紀錄檔〈用過紀錄〉那張表最後 last 列，回傳（目錄認得的代號, 讀了幾列, 說明）。

    表在標題含「用過紀錄」的那一節底下；只看欄名含「開場」或「動作」的欄。代號是儲存格裡任何一個目錄認得的字串
    （寫法同分鏡：`sc-blur-slide：標題逐詞浮上來`）。沒有那一節、沒有表或沒有資料列都不是錯，回傳空的並說明。
    """
    with open(path, encoding="utf-8") as handle:
        lines = handle.read().splitlines()
    start = next((i for i, line in enumerate(lines) if line.lstrip().startswith("#") and USED_HEADING in line), None)
    if start is None:
        return [], 0, "%s 裡沒有標題含「%s」的一節" % (os.path.basename(path), USED_HEADING)
    table = []
    for line in lines[start + 1:]:
        if line.lstrip().startswith("#") and table:
            break
        if line.strip().startswith("|"):
            table.append([cell.strip() for cell in line.strip().strip("|").split("|")])
        elif table:
            break
    rows = [row for row in table[1:] if not all(re.fullmatch(r":?-{2,}:?", cell or "--") for cell in row)]
    if not table or not rows:
        return [], 0, "%s 的〈%s〉還沒有資料列" % (os.path.basename(path), USED_HEADING)
    wanted = [i for i, name in enumerate(table[0]) if any(word in name for word in USED_COLUMNS)]
    if not wanted:
        return [], 0, "%s 的〈%s〉沒有欄名含「開場」或「動作」的欄" % (os.path.basename(path), USED_HEADING)
    picked = rows[-last:]
    found = []
    for row in picked:
        for i in wanted:
            for token in re.findall(r"[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)+", row[i] if i < len(row) else ""):
                key = token.lower()
                if key in index and index[key]["id"] not in found:
                    found.append(index[key]["id"])
    return found, len(picked), ""


def make_parser():
    p = argparse.ArgumentParser(prog="motion_pick.py", description="查動態做法目錄（唯讀）。預設輸出每條三四行；--id 印完整一條。",
                                epilog="結束代碼：0 有結果；1 沒有結果；2 參數錯誤。")
    p.add_argument("--need", nargs="+", metavar="關鍵字", help="情境關鍵字，比對名稱、什麼時候用、觀眾看到什麼；多個字都中的排前面")
    p.add_argument("--kind", action="append", metavar="KIND", help="類別，可重複或用逗號分隔；見 --list-kinds")
    p.add_argument("--media", choices=C.MEDIA, help="只列這個媒介能做的，做法也印這個媒介的")
    p.add_argument("--max", type=int, default=5, metavar="N", help="最多幾條（預設 5）")
    p.add_argument("--id", metavar="ID", help="印完整一條（也接受合併前的舊代號）")
    p.add_argument("--used", metavar="ID,ID", help="這支片已經用過的條目，結果會避開")
    p.add_argument("--used-from", action="append", metavar="紀錄檔", default=[],
                   help="從紀錄檔〈用過紀錄〉表的最後幾列讀出開場與招牌動作的代號，一起避開（同系列的片：品牌筆記或 DESIGN.md「沿用規格」）；可重複")
    p.add_argument("--used-last", type=int, default=3, metavar="N", help="配合 --used-from：讀最後幾列（預設 3，最近三支）")
    p.add_argument("--list-kinds", action="store_true", help="列出類別與各有幾條")
    p.add_argument("--principles", action="store_true", help="印原則自查清單（預設只印核心那幾條）")
    p.add_argument("--group", choices=[g for g, _ in C.GROUPS], help="配合 --principles：只印這一組的全部原則")
    p.add_argument("--all", action="store_true", help="配合 --principles：全部原則各印一行")
    p.add_argument("--include-principles", action="store_true", help="--need 的結果也包含原則")
    p.add_argument("--verified-only", action="store_true", help="只列實跑過的條目")
    p.add_argument("--json", action="store_true", help="輸出 JSON")
    p.add_argument("--catalog", metavar="DIR", help="改讀別的目錄資料夾（測試用）")
    return p


def main(argv=None):
    parser = make_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return 2 if exc.code not in (0, None) else 0
    if args.max < 1:
        print("參數錯誤：--max 要是 1 以上", file=sys.stderr)
        return 2
    try:
        entries = C.load_catalog(args.catalog)
    except (OSError, ValueError) as exc:
        print("參數錯誤：讀不到目錄資料（%s）" % exc, file=sys.stderr)
        return 2
    if not entries:
        print("參數錯誤：目錄資料夾裡沒有條目", file=sys.stderr)
        return 2
    index = C.index_by_id(entries)

    kinds = split_words(args.kind)
    bad = [k for k in kinds if k not in C.KIND_IDS]
    if bad:
        print("參數錯誤：沒有這個類別 %s；可用：%s" % ("、".join(bad), "、".join(C.KIND_IDS)), file=sys.stderr)
        return 2
    used_raw = split_words([args.used]) if args.used else []
    unknown_used = [u for u in used_raw if u not in index]
    used = [index[u]["id"] for u in used_raw if u in index]
    if args.used_from and args.used_last < 1:
        print("參數錯誤：--used-last 要是 1 以上", file=sys.stderr)
        return 2
    for record in args.used_from:
        try:
            earlier, read, why = used_from_record(record, args.used_last, index)
        except (OSError, UnicodeDecodeError) as exc:
            print("參數錯誤：讀不到 --used-from 的紀錄檔 %s（%s）" % (record, exc), file=sys.stderr)
            return 2
        note = why or "%s：讀了最近 %d 支，開場與招牌動作用過 %s" % (os.path.basename(record), read, "、".join(earlier) or "（沒有目錄認得的代號）")
        print("（同系列紀錄）" + note, file=sys.stderr)
        used += [u for u in earlier if u not in used]

    if args.list_kinds:
        rows = [{"kind": k, "label": label, "count": sum(1 for e in entries if e["kind"] == k),
                 "verified": sum(1 for e in entries if e["kind"] == k and e.get("verified"))} for k, label in C.KINDS]
        if args.json:
            print(json.dumps(rows, ensure_ascii=False, indent=1))
        else:
            for r in rows:
                print("%-14s %s｜%d 條（實跑過 %d）" % (r["kind"], r["label"], r["count"], r["verified"]))
            print("媒介：" + "、".join(C.MEDIA))
        return 0

    if args.id:
        entry = index.get(args.id.strip().lower())
        if not entry:
            print("找不到代號 %s" % args.id)
            for near in nearest(entries, [args.id.replace("-", " ")]):
                print("  最接近：%s｜%s" % (near["id"], near["name"]))
            return 1
        if args.json:
            print(json.dumps(C.public(entry), ensure_ascii=False, indent=1))
        else:
            print("\n".join(full_lines(entry)))
        return 0

    if args.principles:
        rows, lines = principle_lines(entries, args.media, args.group, args.all)
        if not rows:
            print("這個條件下沒有原則")
            return 1
        if args.json:
            print(json.dumps([C.public(e) for e in rows], ensure_ascii=False, indent=1))
        else:
            print("\n".join(lines))
            if not args.all and not args.group:
                print("（以上是核心 %d 條；--all 列全部，--group <組> 印某一組的完整清單）" % len(rows))
        return 0

    words = split_words(args.need)
    if not words and not kinds and not args.media:
        parser.print_usage(sys.stderr)
        print("參數錯誤：至少給 --need、--kind、--media、--id、--principles 或 --list-kinds 其中一個", file=sys.stderr)
        return 2
    pool = [e for e in entries if e.get("verified")] if args.verified_only else entries
    rows = select(pool, words, kinds, args.media, used, args.include_principles)
    total = len(rows)
    rows = rows[:args.max]

    if not rows:
        if args.json:
            print("[]")
        print("找不到符合的條目。", file=sys.stderr if args.json else sys.stdout)
        out = sys.stderr if args.json else sys.stdout
        if unknown_used:
            print("--used 裡不認得：" + "、".join(unknown_used), file=out)
        loose = select(entries, words, None, None, None, True) if words else []
        if loose:
            print("拿掉類別、媒介與已用過的限制後有 %d 條，例如：" % len(loose), file=out)
            for e, _ in loose[:3]:
                print("  %s｜%s｜%s｜媒介 %s" % (e["id"], e["name"], e["kind"], "、".join(e["media"])), file=out)
        else:
            near = nearest(entries, words) if words else []
            if near:
                print("最接近的條目與類別：", file=out)
                for e in near:
                    print("  %s｜%s｜%s（%s）" % (e["id"], e["name"], e["kind"], C.KIND_LABEL[e["kind"]]), file=out)
                print("建議：改用更短的情境詞（兩三個字），或用 --kind %s 直接列出那一類。" % near[0]["kind"], file=out)
            else:
                print("建議：先用 --list-kinds 看有哪些類別，再用 --kind 列出。", file=out)
        return 1

    if args.json:
        print(json.dumps([dict(C.public(e), _match=info) for e, info in rows], ensure_ascii=False, indent=1))
        if unknown_used:
            print("--used 裡不認得：" + "、".join(unknown_used), file=sys.stderr)
        return 0
    for e, info in rows:
        print("\n".join(brief_lines(e, info, args.media)))
    tail = []
    if total > len(rows):
        tail.append("另有 %d 條符合，--max 加大可看" % (total - len(rows)))
    if used:
        tail.append("已避開：" + "、".join(used))
    if unknown_used:
        tail.append("--used 裡不認得：" + "、".join(unknown_used))
    tail.append("完整內容：--id <代號>")
    print("（" + "；".join(tail) + "）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_MOTION_CRAFT_SCRIPTS_MOTION_PICK_PY_52971C8FC3

# motion-craft/scripts/motion_review.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/scripts/motion_review.py")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/scripts/motion_review.py" <<'AGENT_LAZYPACK_MOTION_CRAFT_SCRIPTS_MOTION_REVIEW_PY_4DC5409C40'
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""做完後的動態自查。唯讀，只用標準庫。

  motion_review.py checklist --media code-animation [--group timing] [--all]
      把原則條目的自查項目印成清單（預設只印核心那幾條）。
  motion_review.py scan <HTML 影片專案資料夾> [--json] [--strict]
      讀專案裡的 .html 與 .js，數幾種從原始碼就數得準的寫法，只警告不擋。

scan 只做數得準的：無限循環、from()、第 0 秒的 set、沒掛在時間軸上的補間、位移或縮放卻用線性緩動、
錯開的總長、CSS 動畫與計時器（線性緩動只看 2 秒以內的補間，更長的當成持續漂移）、沒給種子的亂數、表情符號。量不準的（選取器對到幾個元素要執行才知道）列為「未量」。
引號裡與正規表示式字面值（/src\\/*.js/）裡的字不會被當成註解；.mjs、.cjs、.ts、.tsx、.jsx 當成 JS 一起掃。讀不了的檔（不是 UTF-8、沒有權限）列為「未掃」，第一行會寫明結果不完整（--json 的 complete 是 false）。
結束代碼：0 完成（有沒有警告都是 0）；--strict 時有警告或有檔沒掃到為 1；2 參數或路徑有問題，或一個檔都讀不了。
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import catalog as C  # noqa: E402
from validate_catalog import EMOJI  # noqa: E402

STAGGER_LIMIT = 0.5
DRIFT_SECONDS = 2.0  # a linear move this long is a slow drift, not a move with a start and an end
SKIP_DIRS = {"node_modules", ".git", "renders", "snapshots", "_prev", "dist", ".hyperframes"}
TWEEN_CALL = re.compile(r"(?<![A-Za-z0-9_$])((?:[A-Za-z_$][\w$]*)?)\.(to|from|fromTo|set)\(")
MOVE_PROP = re.compile(r"(?<![A-Za-z0-9_$])(x|y|xPercent|yPercent|scale|scaleX|scaleY)\s*:")
LINEAR = re.compile(r"ease\s*:\s*[\"'](none|linear|power0(?:\.\w+)?)[\"']")
SPIN_PROP = re.compile(r"(?<![A-Za-z0-9_$])(rotation|rotationX|rotationY|rotationZ)\s*:")


def _blank(out, start, end):
    for k in range(start, end):
        if out[k] != "\n":
            out[k] = " "


def _skip_template(text, out, i, end):
    """i is just after an opening backtick; returns the index after the closing one."""
    while i < end:
        ch = text[i]
        if ch == "\\":
            i += 2
        elif ch == "`":
            return i + 1
        elif text.startswith("${", i):
            i = _blank_code(text, out, i + 2, end, in_subst=True)
        else:
            i += 1
    return end


WORD = re.compile(r"[A-Za-z0-9_$\u0080-\uffff]+")
# A "/" that follows one of these starts a regular expression literal; after anything else (a name, a
# number, a closing bracket, a string) it is a division sign.
REGEX_AFTER = frozenset("=({[,;:!&|?+-*%~^") | {
    None, "=>", "return", "typeof", "case", "in", "of", "do", "else", "void", "delete", "throw", "new", "yield", "await",
    "instanceof"}


def _regex_end(text, i, end):
    """i is at the opening "/" of a regular expression literal; the index after it and its flags, or -1.

    -1 when the line ends first: then it was not a literal and the caller reads on from the next character.
    A "/" inside a [class] does not close the literal.
    """
    j, in_class = i + 1, False
    while j < end:
        ch = text[j]
        if ch == "\n":
            return -1
        if ch == "\\":
            j += 2
            continue
        if ch == "[":
            in_class = True
        elif ch == "]":
            in_class = False
        elif ch == "/" and not in_class:
            j += 1
            while j < end and text[j].isalpha():
                j += 1
            return j
        j += 1
    return -1


def _blank_code(text, out, i, end, css=False, html_comments=False, in_subst=False):
    """Blank the comments of JS (or CSS) between i and end. Text inside quotes is never a comment.

    Neither is the inside of a JS regular expression literal: /src\\/*.js/ holds no comment opener and
    /'/ opens no string. A quoted string ends at its line end when it is not closed, so one stray quote
    can hide at most the rest of that line. A comment opener that is never closed is left as it is.
    """
    depth = 0
    prev = None  # the last thing read that was not blank space or a comment: a word, or one character
    while i < end:
        ch = text[i]
        if ch in " \t\r\n\f\v":
            i += 1
        elif ch in "\"'":
            j = i + 1
            while j < end and text[j] != ch and text[j] != "\n":
                j += 2 if text[j] == "\\" else 1
            i = min(j + 1, end)
            prev = ch
        elif ch == "`" and not css:
            i = _skip_template(text, out, i + 1, end)
            prev = ch
        elif ch == "/" and text.startswith("/*", i):
            j = text.find("*/", i + 2, end)
            if j < 0:
                i += 2
            else:
                _blank(out, i, j + 2)
                i = j + 2
        elif ch == "/" and not css and text.startswith("//", i) and (i == 0 or text[i - 1] in " \t\r\n\f\v;{}(,"):
            j = text.find("\n", i, end)
            j = end if j < 0 else j
            _blank(out, i, j)
            i = j
        elif html_comments and ch == "<" and text.startswith("<!--", i):
            j = text.find("-->", i + 4, end)
            if j < 0:
                i += 4
            else:
                _blank(out, i, j + 3)
                i = j + 3
        elif ch == "/" and not css and prev in REGEX_AFTER and not text.startswith("//", i):
            j = _regex_end(text, i, end)
            i, prev = (j, "/re/") if j > 0 else (i + 1, ch)
        elif in_subst and ch == "{":
            depth += 1
            i += 1
            prev = ch
        elif in_subst and ch == "}":
            if depth == 0:
                return i + 1
            depth -= 1
            i += 1
            prev = ch
        else:
            word = None if css else WORD.match(text, i, end)
            if word:
                i, prev = word.end(), word.group(0)
            else:
                i, prev = i + 1, ("=>" if ch == ">" and prev == "=" else ch)
    return end


HTML_BLOCK = re.compile(r"<!--|<(script|style)\b[^>]*>", re.I)
LOOKS_HTML = re.compile(r"<(?:script|style|html|body|!doctype)\b", re.I)


def kind_of(name):
    low = name.lower()
    return "html" if low.endswith((".html", ".htm")) else ("css" if low.endswith(".css") else "js")


SCANNED = (".html", ".htm", ".css", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx")


def strip_comments(text, kind=None):
    """Blank out comments, keeping line numbers and every character that sits inside quotes.

    kind is "js", "css" or "html". An HTML file is read as markup: only <!-- --> is a comment there, and
    the insides of <script> and <style> are read as JS and CSS. Without kind, markup tags decide; a text
    with none is read as JS where <!-- --> also counts.
    """
    out = list(text)
    if kind is None:
        kind = "html" if LOOKS_HTML.search(text) else "loose"
    if kind != "html":
        _blank_code(text, out, 0, len(text), css=(kind == "css"), html_comments=(kind == "loose"))
        return "".join(out)
    i = 0
    while True:
        m = HTML_BLOCK.search(text, i)
        if not m:
            break
        if not m.group(1):
            j = text.find("-->", m.end())
            if j < 0:
                i = m.end()
            else:
                _blank(out, m.start(), j + 3)
                i = j + 3
            continue
        tag = m.group(1).lower()
        close = re.compile(r"</%s\s*>" % tag, re.I).search(text, m.end())
        stop = close.start() if close else len(text)
        _blank_code(text, out, m.end(), stop, css=(tag == "style"))
        i = close.end() if close else len(text)
    return "".join(out)


def call_span(text, open_idx):
    """Given the index just after '(', return the index of its matching ')', or -1."""
    depth, i, quote = 1, open_idx, None
    while i < len(text):
        ch = text[i]
        if quote:
            if ch == "\\":
                i += 1
            elif ch == quote:
                quote = None
        elif ch in "\"'`":
            quote = ch
        elif ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return -1


def split_args(body):
    """Split a call's argument text on top-level commas."""
    args, depth, quote, start = [], 0, None, 0
    i = 0
    while i < len(body):
        ch = body[i]
        if quote:
            if ch == "\\":
                i += 1
            elif ch == quote:
                quote = None
        elif ch in "\"'`":
            quote = ch
        elif ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        elif ch == "," and depth == 0:
            args.append(body[start:i].strip())
            start = i + 1
        i += 1
    tail = body[start:].strip()
    if tail:
        args.append(tail)
    return args


def line_of(text, idx):
    return text.count("\n", 0, idx) + 1


def count_selector(selector, html_texts, own=None):
    """How many static elements a simple .class or #id selector matches, or None when it cannot be told.

    `own`: the page the tween is written in. A page's script selects inside its own page, so only that page is
    counted; until 2027-01-01 every page was added up, and two pages with three `.item` each read as six. A tween in
    a separate .js file has no page of its own: the page with the most matches is taken, never the sum.
    A `<template>` wrapper no longer makes the count unknown (every HyperFrames sub-page is wrapped in one, so the
    stagger of such a project was never measured); elements made by a script still do."""
    m = re.match(r"^[\"']\s*([.#])([A-Za-z_][\w-]*)\s*[\"']$", selector)
    if not m:
        return None
    mark, name = m.groups()
    best = 0
    for html in ([own] if own is not None else html_texts):
        if re.search(r"createElement|innerHTML|insertAdjacentHTML|cloneNode|importNode|\.content\b", html):
            return None
        if mark == ".":
            found = len(re.findall(r"class\s*=\s*[\"'][^\"']*(?<![\w-])" + re.escape(name) + r"(?![\w-])[^\"']*[\"']", html))
        else:
            found = len(re.findall(r"id\s*=\s*[\"']" + re.escape(name) + r"[\"']", html))
        best = max(best, found)
    return best or None


def scan_text(rel, raw, html_texts, own=None):
    text = strip_comments(raw, kind_of(rel))
    found = []

    def add(rule, idx, msg):
        found.append({"rule": rule, "file": rel, "line": line_of(text, idx), "message": msg})

    unmeasured = []
    for m in re.finditer(r"repeat\s*:\s*-1", text):
        add("infinite-repeat", m.start(), "無限循環 repeat:-1：改成照可見時長算出的有限次數")
    for m in TWEEN_CALL.finditer(text):
        owner, method = m.group(1), m.group(2)
        end = call_span(text, m.end())
        if end < 0:
            continue
        args = split_args(text[m.end():end])
        body = text[m.end():end]
        if owner[:1].isupper():
            continue
        if method == "from" and len(args) >= 2 and args[1].lstrip().startswith("{"):
            add("from", m.start(), "用了 from()：算圖會跳著取格，進場改用 fromTo()")
        if method == "set" and owner and owner != "gsap" and len(args) >= 3 and re.match(r"^0(\.0+)?$", args[2]):
            add("set-at-zero", m.start(), "時間軸第 0 秒的 set 不會生效：改用建構時的 gsap.set() 或位置 0 的 fromTo")
        if owner == "gsap" and method in ("to", "fromTo"):
            add("standalone-tween", m.start(), "gsap.%s() 沒掛在時間軸上：預覽會動，算出來不動" % method)
        if method in ("to", "fromTo") and len(args) >= 2:
            vars_text = args[-1] if args[-1].lstrip().startswith("{") else (args[-2] if len(args) >= 3 else args[-1])
            dm = re.search(r"duration\s*:\s*([0-9.]+)", vars_text)
            slow_drift = bool(dm) and float(dm.group(1)) >= DRIFT_SECONDS
            if LINEAR.search(vars_text) and MOVE_PROP.search(body) and not SPIN_PROP.search(body) and not slow_drift:
                add("linear-move", m.start(), "位移或縮放用了線性緩動：有起點終點的動作要有加減速（持續不停的漂移、進度條、跟著另一個值走的代理補間除外）")
            sm = re.search(r"stagger\s*:\s*(\{[^{}]*\}|[0-9.]+)", vars_text)
            if sm:
                val = sm.group(1)
                am = re.search(r"amount\s*:\s*([0-9.]+)", val)
                em = re.search(r"each\s*:\s*([0-9.]+)", val) if val.startswith("{") else re.match(r"^([0-9.]+)$", val)
                total = None
                if am:
                    total = float(am.group(1))
                elif em:
                    n = count_selector(args[0], html_texts, own)
                    if n:
                        total = float(em.group(1)) * (n - 1)
                    else:
                        unmeasured.append({"file": rel, "line": line_of(text, m.start()), "what": "錯開總長（對象 %s 有幾個要執行才知道）" % args[0][:40]})
                if total is not None and total > STAGGER_LIMIT + 1e-9:
                    add("stagger-total", m.start(), "整串錯開共 %.2f 秒，超過 %.1f 秒：縮短間隔或改用 amount 固定總長" % (total, STAGGER_LIMIT))
    for m in re.finditer(r"(?<![A-Za-z0-9_$.])(requestAnimationFrame|setTimeout|setInterval)\s*\(", text):
        add("timer", m.start(), "%s 不會跟著算圖取格：改排在時間軸上" % m.group(1))
    for m in re.finditer(r"Math\.random\s*\(|Date\.now\s*\(|performance\.now\s*\(", text):
        add("nondeterministic", m.start(), "%s 讓每次算圖不一樣：改用帶種子的函式或時間軸的時間" % m.group(0).rstrip("("))
    if rel.lower().endswith((".html", ".htm", ".css")):
        for m in re.finditer(r"@keyframes\s|(?<![\w-])transition\s*:(?!\s*none)|(?<![\w-])animation(?:-name)?\s*:(?!\s*none)", text):
            add("css-animation", m.start(), "CSS 動畫或 transition：影片格的動作要放在 GSAP 時間軸上")
        for m in EMOJI.finditer(text):
            add("emoji", m.start(), "畫面上有表情符號：每台電腦長得不一樣，圖示改用 SVG")
    return found, unmeasured


def scan_project(root):
    files = []
    for base, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
        for name in sorted(names):
            if name.lower().endswith(SCANNED) and not name.lower().endswith((".min.js", ".min.mjs", ".d.ts")):
                files.append(os.path.join(base, name))
    texts, unread = {}, []
    for path in files:
        try:
            with open(path, encoding="utf-8") as fh:
                texts[path] = fh.read()
        except UnicodeDecodeError:
            unread.append({"file": os.path.relpath(path, root), "why": "不是 UTF-8 編碼"})
        except OSError as exc:
            unread.append({"file": os.path.relpath(path, root), "why": exc.strerror or exc.__class__.__name__})
    pages = {p: strip_comments(t, "html") for p, t in texts.items() if p.lower().endswith((".html", ".htm"))}
    html_texts = list(pages.values())
    warnings, unmeasured = [], []
    for path in files:
        if path not in texts:
            continue
        found, um = scan_text(os.path.relpath(path, root), texts[path], html_texts, pages.get(path))
        warnings += found
        unmeasured += um
    counts = {}
    for w in warnings:
        counts[w["rule"]] = counts.get(w["rule"], 0) + 1
    return {"root": root, "files": [os.path.relpath(p, root) for p in texts], "counts": counts,
            "warnings": warnings, "unmeasured": unmeasured, "unread": unread, "complete": not unread}


def checklist(media, group, show_all):
    entries = C.load_catalog()
    rows = [e for e in entries if e["kind"] == "principle" and (not media or media in e["media"])
            and (not group or e.get("group") == group) and (show_all or group or e.get("core"))]
    out = []
    for gid, label in C.GROUPS:
        part = [e for e in rows if e.get("group") == gid]
        if not part:
            continue
        out.append("## %s" % label)
        for e in part:
            out.append("%s（%s）" % (e["name"], e["id"]))
            out += ["- [ ] " + c for c in e["check"]]
    return rows, out


def main(argv=None):
    ap = argparse.ArgumentParser(description="動態自查：印原則清單，或對 HTML 影片專案做幾項數得準的靜態檢查（只警告）。")
    sub = ap.add_subparsers(dest="cmd")
    c = sub.add_parser("checklist", help="印原則自查清單")
    c.add_argument("--media", choices=C.MEDIA)
    c.add_argument("--group", choices=[g for g, _ in C.GROUPS])
    c.add_argument("--all", action="store_true", help="印全部原則（很長），不只核心")
    s = sub.add_parser("scan", help="掃一個 HTML 影片專案資料夾")
    s.add_argument("project")
    s.add_argument("--json", action="store_true")
    s.add_argument("--strict", action="store_true", help="有警告就以 1 結束")
    try:
        args = ap.parse_args(argv)
    except SystemExit as exc:
        return 2 if exc.code not in (0, None) else 0
    if args.cmd == "checklist":
        try:
            rows, out = checklist(args.media, args.group, args.all)
        except (OSError, ValueError) as exc:
            print("參數錯誤：讀不到目錄資料（%s）" % exc, file=sys.stderr)
            return 2
        print("\n".join(out))
        print("（%d 條原則；每一條的說明用 motion_pick.py --id <代號>）" % len(rows))
        return 0
    if args.cmd == "scan":
        if not os.path.isdir(args.project):
            print("參數錯誤：找不到資料夾 %s" % args.project, file=sys.stderr)
            return 2
        report = scan_project(os.path.abspath(args.project))
        unread = report["unread"]
        if not report["files"]:
            if unread:
                print("參數錯誤：%d 個檔都讀不了，什麼都沒掃到（%s）" % (
                    len(unread), "；".join("%s：%s" % (u["file"], u["why"]) for u in unread[:5])), file=sys.stderr)
            else:
                print("參數錯誤：資料夾裡沒有可掃的檔（%s）" % "、".join(SCANNED), file=sys.stderr)
            return 2
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=1))
        else:
            head = "掃了 %d 個檔；警告 %d 個" % (len(report["files"]), len(report["warnings"]))
            if unread:
                head += "；另有 %d 個檔讀不了、沒掃到，這份結果不完整" % len(unread)
            print(head)
            for w in report["warnings"]:
                print("WARN %s:%d [%s] %s" % (w["file"], w["line"], w["rule"], w["message"]))
            for u in report["unmeasured"]:
                print("未量 %s:%d %s" % (u["file"], u["line"], u["what"]))
            for u in unread:
                print("未掃 %s（%s）：轉成 UTF-8 或確認讀得到後重跑" % (u["file"], u["why"]))
            print("這份報告只警告、不擋；算圖前的把關仍以專案自己的 lint 與 check 為準。")
        return 1 if (args.strict and (report["warnings"] or unread)) else 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_MOTION_CRAFT_SCRIPTS_MOTION_REVIEW_PY_4DC5409C40

# motion-craft/scripts/ref_breakdown.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/scripts/ref_breakdown.py")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/scripts/ref_breakdown.py" <<'AGENT_LAZYPACK_MOTION_CRAFT_SCRIPTS_REF_BREAKDOWN_PY_A9B0084BE8'
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""參考片段拆解：把使用者給的一小段本機影片密集抽格，量每格之間的變化，寫一份拆解草稿。

使用者說「我要像這一段的轉場」「這個字卡怎麼進來的」時用。只吃本機檔，不下載；網址一律拒絕。

  ref_breakdown.py 片.mp4 --from 12.0 --to 15.0 --out <資料夾>            每秒 10 格
  ref_breakdown.py 片.mp4 --from 12.0 --to 15.0 --out <資料夾> --fps 15 --media live-footage

在 --out 寫三個檔（已經有同名檔就停下，不蓋）：
  sheet.jpg        接觸表：每格一小張，由左到右、由上到下；哪一格是第幾秒寫在 breakdown.md
  breakdown.json   每格的時間、和前一格差多少、平均亮度，以及找到的每一段動作
  breakdown.md     拆解草稿：每一段動作的起訖、長度、最像哪一類（候選，不是結論）、節奏，和接著要查目錄的指令

程式只量得到「什麼時候在動、動多大、亮度有沒有閃、變化往哪一邊移」，看不懂內容。轉場是哪一種、
字怎麼進來，要 Agent 打開 sheet.jpg 看過之後，在草稿的「看了接觸表之後」那一欄自己填，再用
motion_pick.py 找目錄裡對應的做法，用我們自己的工具重做。參考片只學時間與節奏；它的畫面、字、
標誌、配色不搬，接觸表只給自己看，不放進成品也不交付。

結束代碼：0 寫好了；1 這一段量不到任何動作（仍寫檔）；2 參數、檔案或 ffmpeg 有問題。只用標準庫與 ffmpeg。
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys

W, H = 64, 36                 # 量變化用的小圖
MAX_SECONDS = 30.0            # 一次最多拆這麼長（再長就分段）
MAX_FRAMES = 450
FLASH = 40.0                  # 亮度比前後高（或低）這麼多算閃白（或過黑）
HARD_CUT = 8.0                # 單獨一格的變化量到這麼大才叫硬切
KINDS = {
    "hard-cut": ("硬切", "transition", ["硬切", "換段"]),
    "flash": ("白閃或閃光接點", "transition", ["白閃", "換段"]),
    "dip": ("過黑（淡到黑再進）", "transition", ["黑場", "換段"]),
    "wipe": ("往一邊擦過去或推過去", "transition", ["推", "擦", "換段"]),
    "quick": ("快轉場（甩鏡、推、快速縮放）", "transition", ["甩鏡", "換段"]),
    "blend": ("交叉淡化，或元素依序進場", "transition", ["淡", "進場"]),
    "slow": ("慢推、漂移或持續的小動作", "camera", ["慢推", "停留"]),
}


class Stop(Exception):
    pass


def run(cmd, binary=False):
    return subprocess.run(cmd, capture_output=True, text=not binary)


def probe(video):
    ffprobe = shutil.which("ffprobe")
    if not ffprobe or not shutil.which("ffmpeg"):
        raise Stop("找不到 ffmpeg／ffprobe")
    out = run([ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
               "-of", "json", video])
    try:
        data = json.loads(out.stdout or "{}")
        stream = data["streams"][0]
        return int(stream["width"]), int(stream["height"]), float(data["format"]["duration"])
    except (ValueError, KeyError, IndexError, TypeError):
        raise Stop("讀不出這個檔的影像（不是影片，或檔案壞了）：%s" % video)


def small_frames(video, start, end, fps):
    """這一段每一格縮成 64x36 灰階：[bytes, ...]。"""
    done = run(["ffmpeg", "-v", "error", "-ss", "%.3f" % start, "-t", "%.3f" % (end - start), "-i", video, "-map", "0:V:0",
                "-vf", "fps=%g,scale=%d:%d:flags=area,format=gray" % (fps, W, H), "-f", "rawvideo", "-"], binary=True)
    if done.returncode:
        raise Stop("ffmpeg 抽不出這一段：%s" % done.stderr.decode("utf-8", "replace").strip()[-300:])
    raw, size = done.stdout, W * H
    return [raw[i:i + size] for i in range(0, len(raw) - size + 1, size)]


def frame_stats(frames):
    """每一格：平均亮度、和前一格的平均差（0–255）、變化落在畫面的哪裡（重心，0–1；沒有變化是 None）。"""
    rows = []
    for index, frame in enumerate(frames):
        luma = sum(frame) / len(frame)
        if index == 0:
            rows.append({"luma": round(luma, 2), "diff": 0.0, "cx": None, "cy": None})
            continue
        before, total, sx, sy = frames[index - 1], 0, 0.0, 0.0
        for y in range(H):
            base = y * W
            for x in range(W):
                d = frame[base + x] - before[base + x]
                if d < 0:
                    d = -d
                if d > 12:            # 小於這個多半是壓縮雜訊
                    total += d
                    sx += d * x
                    sy += d * y
        diff = total / (W * H)
        rows.append({"luma": round(luma, 2), "diff": round(diff, 3),
                     "cx": round(sx / total / (W - 1), 3) if total else None, "cy": round(sy / total / (H - 1), 3) if total else None})
    return rows


def find_runs(rows, fps, floor=None):
    """連續在動的段落：[(first, last)]，格序從 1 起（diff 是和前一格比）。中間只停一格的算同一段。
    硬切那一格自己一段：切完 0.1 秒內就有元素進場時，不把硬切併進那一段進場（併了會被猜成「快轉場」，
    硬切的時間點也就不見了）。相鄰的兩個大跳（閃白、過黑的一進一出）仍算同一段。"""
    diffs = [row["diff"] for row in rows[1:]]
    if not diffs or max(diffs) < 0.4:
        return []
    # 門檻看「不是硬切」的最大變化量：硬切那一格的變化量是一般動作的幾十倍，拿它當基準時畫面內的小動作
    # （柱子依序長出、標題進場，變化量 1–3）全部低於門檻、一段都列不出來（2027-01-01 實測 V23）。
    # 硬切：單獨一格，變化量是前後兩格的 4 倍以上。
    def lone_spike(i):
        around = [diffs[k] for k in (i - 1, i + 1) if 0 <= k < len(diffs)]
        return bool(around) and diffs[i] >= 4 * max(max(around), 0.1)
    steady = [d for i, d in enumerate(diffs) if not lone_spike(i)] or diffs
    level = floor if floor is not None else max(0.4, 0.12 * max(steady))
    active = [i + 1 for i, d in enumerate(diffs) if d >= level]
    cuts = {i + 1 for i, d in enumerate(diffs) if d >= HARD_CUT and lone_spike(i)}
    runs = []
    for i in active:
        if runs and i - runs[-1][1] <= 2 and (i in cuts) == (runs[-1][1] in cuts) and not any(k in cuts for k in range(runs[-1][1] + 1, i)):
            runs[-1][1] = i
        else:
            runs.append([i, i])
    return [(a, b) for a, b in runs]


def classify(rows, first, last, fps):
    """這一段最像哪幾類（候選，依可能性排）。"""
    diffs = [rows[i]["diff"] for i in range(first, last + 1)]
    seconds = (last - first + 1) / fps
    peak = max(diffs)
    before = rows[first - 1]["luma"]
    after = rows[min(last + 1, len(rows) - 1)]["luma"] if last + 1 < len(rows) else rows[last]["luma"]
    inside = [rows[i]["luma"] for i in range(first, last + 1)]
    out = []
    if max(inside) - max(before, after) >= FLASH:
        out.append("flash")
    if min(before, after) - min(inside) >= FLASH:
        out.append("dip")
    xs = [rows[i]["cx"] for i in range(first, last + 1) if rows[i]["cx"] is not None]
    ys = [rows[i]["cy"] for i in range(first, last + 1) if rows[i]["cy"] is not None]
    travel = None
    for name, values in (("x", xs), ("y", ys)):
        if len(values) >= 3:
            steps = [b - a for a, b in zip(values, values[1:])]
            moved = values[-1] - values[0]
            same_way = sum(1 for s in steps if s * moved > 0) / len(steps)
            if abs(moved) >= 0.3 and same_way >= 0.7:
                travel = {"x": ("右", "左"), "y": ("下", "上")}[name][0 if moved > 0 else 1]
                break
    if travel:
        out.append("wipe")
    if last == first and peak >= HARD_CUT:
        out.insert(0, "hard-cut")
    elif seconds <= 0.45 and peak >= 6 and "hard-cut" not in out:
        out.append("quick")
    elif seconds >= 1.5 and peak < 6:
        out.append("slow")
    if not out or (0.3 <= seconds <= 1.5 and "blend" not in out and "hard-cut" not in out):
        out.append("blend")
    return out, travel, round(peak, 2)


def breakdown(rows, fps, start):
    runs = []
    for first, last in find_runs(rows, fps):
        kinds, travel, peak = classify(rows, first, last, fps)
        runs.append({"from_s": round(start + (first - 1) / fps, 2), "to_s": round(start + last / fps, 2),
                     "seconds": round((last - first + 1) / fps, 2), "first_frame": first, "last_frame": last + 1,
                     "peak_change": peak, "travel": travel, "candidates": kinds})
    rests = [round(b["from_s"] - a["to_s"], 2) for a, b in zip(runs, runs[1:])]
    starts = [run_["from_s"] for run_ in runs]
    gaps = [round(b - a, 2) for a, b in zip(starts, starts[1:])]
    return {"runs": runs, "rests_s": rests, "start_to_start_s": gaps}


def sheet(video, start, end, fps, count, target):
    cols = min(10, max(1, int(math.ceil(math.sqrt(count * 1.6)))))
    rows_ = int(math.ceil(count / float(cols)))
    done = run(["ffmpeg", "-v", "error", "-n", "-ss", "%.3f" % start, "-t", "%.3f" % (end - start), "-i", video, "-map", "0:V:0",
                "-vf", "fps=%g,scale=240:-2,tile=%dx%d:padding=4:margin=4:color=0x202020" % (fps, cols, rows_),
                "-frames:v", "1", "-q:v", "3", target])
    if done.returncode or not os.path.isfile(target):
        raise Stop("接觸表做不出來：%s" % done.stderr.strip()[-300:])
    return cols, rows_


def draft(name, start, end, fps, count, grid, found, media):
    cols, rows_ = grid
    lines = ["# 參考片段拆解草稿", "",
             "- 來源：`%s`（本機檔），%.2f–%.2f 秒，每秒 %g 格，共 %d 格" % (name, start, end, fps, count),
             "- 接觸表 `sheet.jpg`：%d 欄 × %d 列，由左到右、由上到下；第 n 格是 %.2f + (n − 1) ÷ %g 秒" % (cols, rows_, start, fps),
             "- 這份是草稿：下面的「候選」是照變化量猜的。**先打開 `sheet.jpg` 看**，再填「看了接觸表之後」。",
             "- 只學時間與節奏。參考片的畫面、字、標誌、配色不搬；接觸表只給自己看，不放進成品、不交付。", ""]
    runs = found["runs"]
    if not runs:
        lines += ["## 動作", "", "這一段量不到畫面變化（幾乎靜止）。確認時間範圍對不對，或把範圍拉大再跑一次。", ""]
    else:
        lines += ["## 動作（%d 段）" % len(runs), "",
                  "| # | 起訖（秒） | 長度 | 接觸表第幾格 | 變化最大 | 候選（猜的） | 看了接觸表之後 |", "| --: | :-- | --: | :-- | --: | :-- | :-- |"]
        for index, one in enumerate(runs, 1):
            names = "、".join(KINDS[k][0] + ("（往%s）" % one["travel"] if k == "wipe" and one["travel"] else "") for k in one["candidates"])
            lines.append("| %d | %.2f–%.2f | %.2f 秒 | %d–%d | %.1f | %s | <轉場或動作是什麼、誰先誰後> |"
                         % (index, one["from_s"], one["to_s"], one["seconds"], one["first_frame"], one["last_frame"], one["peak_change"], names))
        lines += ["", "## 節奏", "",
                  "- 每段動作多長：" + "、".join("%.2f" % one["seconds"] for one in runs) + " 秒",
                  "- 兩段之間停多久：" + ("、".join("%.2f" % v for v in found["rests_s"]) + " 秒" if found["rests_s"] else "只有一段，沒有間隔"),
                  "- 一段開始到下一段開始：" + ("、".join("%.2f" % v for v in found["start_to_start_s"]) + " 秒" if found["start_to_start_s"] else "—"), ""]
    lines += ["## 接著查目錄", "", "看過接觸表、確定每一段是什麼之後，用情境詞查共用目錄，挑到的條目用我們自己的工具重做（秒數照上表，不照條目的預設）：", "", "```bash"]
    seen = []
    for one in runs:
        for key in one["candidates"][:2]:
            _, kind, words = KINDS[key]
            cmd = 'python3 "{{SYNC_ROOT}}/skills/motion-craft/scripts/motion_pick.py" --kind %s --need %s --media %s' % (kind, " ".join(words), media)
            if cmd not in seen:
                seen.append(cmd)
    if not seen:
        seen.append('python3 "{{SYNC_ROOT}}/skills/motion-craft/scripts/motion_pick.py" --kind transition --need 換段 --media %s' % media)
    lines += seen + ["```", "", "目錄裡沒有合適的：照 `SKILL.md`〈目錄裡沒有合適的〉，自己寫並記成未驗證。", ""]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="ref_breakdown.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", help="使用者給的本機影片檔")
    ap.add_argument("--from", dest="start", type=float, required=True, help="從第幾秒")
    ap.add_argument("--to", dest="end", type=float, required=True, help="到第幾秒")
    ap.add_argument("--fps", type=float, default=10.0, help="每秒抽幾格（預設 10）")
    ap.add_argument("--out", required=True, help="寫到哪個資料夾（放草稿區；同名檔已經在就停下）")
    ap.add_argument("--media", default="code-animation", choices=["code-animation", "live-footage", "slides", "web"],
                    help="之後要用哪一種媒介重做（寫進查目錄的指令）")
    try:
        a = ap.parse_args(argv)
    except SystemExit as exc:
        return 2 if exc.code not in (0, None) else 0
    try:
        if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", a.video):
            raise Stop("只吃本機檔，不下載：請使用者自己把那一段存成檔案再給路徑")
        if not os.path.isfile(a.video):
            raise Stop("找不到影片：%s" % a.video)
        if not (a.start >= 0 and a.end > a.start and 1 <= a.fps <= 30):
            raise Stop("--from 要小於 --to，--fps 在 1 到 30 之間")
        _, _, total = probe(a.video)
        end = min(a.end, total)
        if a.start >= total:
            raise Stop("--from %.2f 已經超過片長 %.2f 秒" % (a.start, total))
        if end - a.start > MAX_SECONDS or (end - a.start) * a.fps > MAX_FRAMES:
            raise Stop("一次最多拆 %g 秒、%d 格；把範圍縮小到要學的那個動作前後幾秒" % (MAX_SECONDS, MAX_FRAMES))
        targets = {k: os.path.join(a.out, k) for k in ("sheet.jpg", "breakdown.json", "breakdown.md")}
        there = [k for k, v in targets.items() if os.path.exists(v)]
        if there:
            raise Stop("輸出資料夾已經有 %s，不蓋；換一個 --out" % "、".join(there))
        os.makedirs(a.out, exist_ok=True)
        frames = small_frames(a.video, a.start, end, a.fps)
        if len(frames) < 3:
            raise Stop("這一段抽不到三格以上，拉長範圍或調高 --fps")
        rows = frame_stats(frames)
        found = breakdown(rows, a.fps, a.start)
        grid = sheet(a.video, a.start, end, a.fps, len(frames), targets["sheet.jpg"])
        record = {"format": "ref-breakdown/1", "source": os.path.basename(a.video), "from_s": a.start, "to_s": round(end, 3), "fps": a.fps,
                  "frames": [dict(row, n=i + 1, t=round(a.start + i / a.fps, 3)) for i, row in enumerate(rows)],
                  "sheet": {"file": "sheet.jpg", "columns": grid[0], "rows": grid[1]}}
        record.update(found)
        with open(targets["breakdown.json"], "w", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False, indent=1) + "\n")
        with open(targets["breakdown.md"], "w", encoding="utf-8") as handle:
            handle.write(draft(os.path.basename(a.video), a.start, end, a.fps, len(frames), grid, found, a.media))
    except Stop as exc:
        print("參數錯誤：%s" % exc, file=sys.stderr)
        return 2
    print("抽了 %d 格（%.2f–%.2f 秒，每秒 %g 格），找到 %d 段動作" % (len(frames), a.start, end, a.fps, len(found["runs"])))
    for index, one in enumerate(found["runs"], 1):
        print("  %d. %.2f–%.2f 秒（%.2f 秒）候選：%s" % (index, one["from_s"], one["to_s"], one["seconds"],
                                                  "、".join(KINDS[k][0] for k in one["candidates"])))
    print("接觸表：%s" % targets["sheet.jpg"])
    print("草稿：%s" % targets["breakdown.md"])
    print("下一步：打開接觸表逐格看，在草稿填「看了接觸表之後」，再照草稿最後的指令查目錄。候選是猜的，不是結論。")
    return 0 if found["runs"] else 1


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_MOTION_CRAFT_SCRIPTS_REF_BREAKDOWN_PY_A9B0084BE8

# motion-craft/scripts/validate_catalog.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/scripts/validate_catalog.py")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/scripts/validate_catalog.py" <<'AGENT_LAZYPACK_MOTION_CRAFT_SCRIPTS_VALIDATE_CATALOG_PY_251436060A'
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""檢查動態做法目錄的資料：欄位、代號、類別、媒介、互相指向、表情符號、程式片段行數、來源與授權。

用法：validate_catalog.py [--catalog DIR] [--json]
結束代碼：0 全部通過；1 有錯；2 讀不到資料。
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import catalog as C  # noqa: E402

EMOJI = re.compile("[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U0000FE0F\U0001F1E6-\U0001F1FF\U00002B50\U00002B55\U0000231A-\U0000231B\U000023E9-\U000023F3]")
ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
CODE_LINE = re.compile(r"(tl|gsap)\.[a-zA-Z]+\(|^\s*\.(to|fromTo|set|add)\(|[{};]\s*$|^\s*(const|let|var|function|for|if)\b|=>")
BANNED_IN_VIDEO_HOW = [
    (re.compile(r"repeat\s*:\s*-1"), "無限循環 repeat:-1"),
    (re.compile(r"(?<![A-Za-z.])(?:tl|gsap)\.from\("), "from()（進場一律 fromTo）"),
    (re.compile(r"\.set\([^()]*\{[^{}]*\}\s*,\s*0(?:\.0+)?\s*\)"), "第 0 秒的 set"),
    (re.compile(r"#[0-9a-fA-F]{6}\b"), "寫死的色碼"),
]
MAX_SNIPPET_LINES = 10
LICENSE_OK = ("MIT", "Apache-2.0")


def strings_of(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            for s in strings_of(v):
                yield s
    elif isinstance(value, list):
        for v in value:
            for s in strings_of(v):
                yield s


def snippet_lines(text):
    """Longest run of code-looking lines in a how-text (fenced blocks count in full)."""
    longest = run = 0
    fenced = False
    for line in (text or "").split("\n"):
        if line.strip().startswith("```"):
            fenced = not fenced
            run = 0 if fenced else run
            continue
        if fenced or CODE_LINE.search(line):
            run += 1
            longest = max(longest, run)
        else:
            run = 0
    return longest


def validate(entries, sources):
    errors = []
    ids = {}
    for e in entries:
        eid = e.get("id", "<沒有代號>")

        def bad(msg):
            errors.append("%s：%s" % (eid, msg))

        if not isinstance(eid, str):
            eid = "<代號不是文字>"
        if "id" not in e or eid.startswith("<"):
            eid = "%s（%s 第 %s 條）" % (eid, e.get("_file", "?"), e.get("_row", "?"))
        for key in C.REQUIRED_ALL:
            if key not in e:
                bad("缺欄位 %s" % key)
        has_id = isinstance(e.get("id"), str)
        if not has_id or not ID_RE.match(e["id"]):
            bad("代號格式要是小寫英數加連字號")
        if has_id:
            if eid in ids:
                bad("代號重複（另一條在 %s）" % ids[eid])
            ids[eid] = e.get("_file", "?")
        name = e.get("name", "")
        if not isinstance(name, str):
            bad("名稱要是文字")
            name = ""
        elif not 6 <= len(name) <= 12:
            bad("名稱要六到十二個字，現在 %d 個" % len(name))
        kind = e.get("kind")
        if kind not in C.KIND_IDS:
            bad("類別不合法：%s" % kind)
        elif e.get("_file") and e["_file"] != kind + ".json":
            bad("放錯檔：類別是 %s 卻在 %s" % (kind, e["_file"]))
        media = e.get("media") or []
        if not isinstance(media, list) or any(not isinstance(m, str) for m in media):
            media = []
        if not media or any(m not in C.MEDIA for m in media) or len(set(media)) != len(media):
            bad("媒介不合法或重複：%s" % media)
        for key in ("use_when", "avoid_when", "pitfalls"):
            if not isinstance(e.get(key), list) or not e.get(key) or not all(isinstance(x, str) and x.strip() for x in e[key]):
                bad("%s 要是非空的文字清單" % key)
        if not isinstance(e.get("pairs_with"), list):
            bad("pairs_with 要是清單")
        if not isinstance(e.get("viewer_sees"), str) or not e.get("viewer_sees", "").strip():
            bad("viewer_sees 是空的")
        if kind == "principle":
            if not e.get("check") or not all(isinstance(x, str) and x.strip() for x in e["check"]):
                bad("原則要有 check 清單")
            if e.get("group") not in C.GROUP_LABEL:
                bad("原則要有合法的 group")
        else:
            how = e.get("how")
            if not isinstance(how, dict) or sorted(how) != ["code_animation", "live_footage", "slides_web"]:
                bad("how 要有 code_animation、live_footage、slides_web 三欄")
                how = {}
            if not any(how.values()):
                bad("how 三欄不能全空")
            for m in media:
                if m in C.HOW_KEY and how and not how.get(C.HOW_KEY[m]):
                    bad("媒介列了 %s 但對應的做法是空的" % m)
            timing = e.get("timing")
            if not isinstance(timing, dict) or not isinstance(timing.get("seconds"), list) or len(timing["seconds"]) != 2 \
                    or not all(isinstance(x, (int, float)) for x in timing["seconds"]) or timing["seconds"][0] > timing["seconds"][1]:
                bad("timing.seconds 要是 [最短, 最長]")
            for key, text in how.items():
                n = snippet_lines(text)
                if n > MAX_SNIPPET_LINES:
                    bad("how.%s 的程式片段有 %d 行，上限 %d" % (key, n, MAX_SNIPPET_LINES))
            for rx, label in BANNED_IN_VIDEO_HOW:
                if rx.search(how.get("code_animation") or ""):
                    bad("how.code_animation 出現不准用的寫法：%s" % label)
        caution = e.get("caution", [])
        if not isinstance(caution, list):
            bad("caution 要是清單")
            caution = []
        for tag in caution:
            if not isinstance(tag, str) or tag not in C.CAUTION_TEXT:
                bad("caution 標籤不認得：%s" % tag)
        srcs = e.get("sources")
        if not isinstance(srcs, list) or not srcs:
            bad("沒有來源")
        else:
            for s in srcs:
                if not isinstance(s, dict):
                    bad("來源要是物件")
                    continue
                if s.get("key") not in sources:
                    bad("來源代號不在 _sources.json：%s" % s.get("key"))
                if not s.get("license") or not s.get("ref"):
                    bad("來源缺授權或出處")
        ver = e.get("verified")
        if ver is not False and not (isinstance(ver, str) and re.match(r"^\d{4}-\d{2}-\d{2}$", ver)):
            bad("verified 要是 false 或實跑日期")
        if ver:
            vh = e.get("verified_how")
            if not isinstance(vh, list) or not vh or any(k not in ("code_animation", "live_footage", "slides_web") or not (e.get("how") or {}).get(k) for k in vh):
                bad("實跑過的條目要用 verified_how 寫明跑的是哪一欄做法")
        elif e.get("verified_how"):
            bad("沒實跑的條目不該有 verified_how")
        for s in strings_of({k: v for k, v in e.items() if not k.startswith("_")}):
            if EMOJI.search(s):
                bad("含表情符號：%s" % s[:30])
                break
    index = C.index_by_id(entries)
    for e in entries:
        pairs = e.get("pairs_with")
        for p in pairs if isinstance(pairs, list) else []:
            if not isinstance(p, str) or p not in ids:
                errors.append("%s：pairs_with 指不到 %s" % (e.get("id"), p))
            elif p == e.get("id"):
                errors.append("%s：pairs_with 指到自己" % e.get("id"))
        aliases = e.get("aliases", [])
        if not isinstance(aliases, list) or any(not isinstance(a, str) for a in aliases):
            errors.append("%s：aliases 要是文字清單" % e.get("id"))
            aliases = []
        for a in aliases:
            if a in ids:
                errors.append("%s：舊代號 %s 和現有代號相同" % (e.get("id"), a))
            elif index.get(a) is not e:
                errors.append("%s：舊代號 %s 同時屬於另一條" % (e.get("id"), a))
    for key, src in sources.items():
        if not isinstance(src, dict):
            errors.append("來源 %s 要是物件" % key)
            continue
        if not src.get("repo") or not src.get("license"):
            errors.append("來源 %s 缺 repo 或授權" % key)
        if src.get("license") in LICENSE_OK and not src.get("commit"):
            errors.append("來源 %s 是開源 repo 卻沒有記讀的是哪個版本" % key)
    return errors


def main(argv=None):
    ap = argparse.ArgumentParser(description="檢查動態做法目錄的資料是否完整一致。")
    ap.add_argument("--catalog", metavar="DIR", help="目錄資料夾（預設是技能內的 assets/catalog）")
    ap.add_argument("--json", action="store_true")
    try:
        args = ap.parse_args(argv)
    except SystemExit as exc:
        return 2 if exc.code not in (0, None) else 0
    load_faults = []
    try:
        entries = C.load_catalog(args.catalog, problems=load_faults)
        sources = C.load_sources(args.catalog)
        coverage = C.load_coverage(args.catalog)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print("讀不到目錄資料：%s" % exc, file=sys.stderr)
        return 2
    if not isinstance(sources, dict) or not isinstance(coverage, list) or any(not isinstance(r, dict) for r in coverage):
        print("讀不到目錄資料：_sources.json 的 sources 要是物件，_coverage.json 的 rows 要是物件清單", file=sys.stderr)
        return 2
    strays = C.unknown_files(args.catalog)
    if not entries and not load_faults and not strays:
        print("目錄資料夾裡沒有條目", file=sys.stderr)
        return 2
    errors = ["資料夾裡有不認得的檔 %s：沒有任何腳本會讀它，裡面的條目等於不存在（類別檔名要是 %s 其中之一）" % (
        name, "、".join(C.KIND_IDS)) for name in strays]
    # the per-field faults of an entry that is an object are spelt out by validate() below
    errors += [f for f in load_faults if "不是物件" in f or "的內容要是" in f]
    row_in_file = {}
    for e in entries:
        row_in_file[e.get("_file")] = row_in_file.get(e.get("_file"), 0) + 1
        e["_row"] = row_in_file[e.get("_file")]
    errors += validate(entries, sources)
    known = {e["id"] for e in entries if isinstance(e.get("id"), str)}
    for row in coverage:
        for eid in row.get("entries", []):
            if eid not in known:
                errors.append("對帳表指到不存在的條目 %s（%s）" % (eid, row.get("item")))
        if not row.get("entries") and not row.get("skipped"):
            errors.append("對帳表有一列既沒有條目也沒有不收原因：%s" % row.get("item"))
    covered = {i for row in coverage for i in row.get("entries", [])}
    for eid in sorted(known - covered):
        errors.append("%s：對帳表裡找不到這一條" % eid)
    absent = [k + ".json" for k in C.KIND_IDS if not os.path.isfile(os.path.join(args.catalog or C.CATALOG_DIR, k + ".json"))]
    if absent and any("指不到" in e or "指到不存在的條目" in e for e in errors):
        # a kind may have no file of its own; say so only when something points at an entry nobody can find
        errors.append("資料夾裡沒有這些類別檔：%s。上面指不到的條目如果原本在裡面，是檔案漏放，不是條目寫錯" % "、".join(absent))
    summary = {
        "entries": len(entries),
        "by_kind": {k: sum(1 for e in entries if e.get("kind") == k) for k in C.KIND_IDS},
        "verified": sum(1 for e in entries if e.get("verified")),
        "coverage_rows": len(coverage),
        "errors": errors,
    }
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=1))
    else:
        print("條目 %d｜實跑過 %d｜對帳 %d 列" % (summary["entries"], summary["verified"], summary["coverage_rows"]))
        print("各類：" + "、".join("%s %d" % (k, v) for k, v in summary["by_kind"].items()))
        for err in errors:
            print("ERROR " + err)
        print("結果：%s" % ("通過" if not errors else "%d 個錯誤" % len(errors)))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_MOTION_CRAFT_SCRIPTS_VALIDATE_CATALOG_PY_251436060A

# motion-craft/tests/fixture_catalog.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/tests/fixture_catalog.py")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/tests/fixture_catalog.py" <<'AGENT_LAZYPACK_MOTION_CRAFT_TESTS_FIXTURE_CATALOG_PY_6630E680F8'
# -*- coding: utf-8 -*-
"""A tiny hand-made catalog for tests, so ranking tests do not depend on the real data."""
import json
import os

SOURCES = {"demo": {"repo": "owner/demo", "license": "MIT", "commit": "abc123", "read_on": "2026-12-30"}}


def entry(eid, name, kind, **kw):
    base = {
        "id": eid, "name": name, "kind": kind,
        "media": kw.pop("media", ["code-animation", "slides", "web"]),
        "use_when": kw.pop("use_when", ["測試用的情境說明"]),
        "avoid_when": kw.pop("avoid_when", ["沒有對應內容的時候"]),
        "viewer_sees": kw.pop("viewer_sees", "畫面上的東西依序出現再停住。"),
        "pairs_with": kw.pop("pairs_with", []),
        "pitfalls": kw.pop("pitfalls", ["動作太多看不清"]),
        "sources": [{"key": "demo", "license": "MIT", "ref": "demo/card.md"}],
        "verified": kw.pop("verified", False),
    }
    if kind == "principle":
        base["check"] = kw.pop("check", ["落定後至少停 1 秒"])
        base["group"] = kw.pop("group", "timing")
    else:
        base["timing"] = kw.pop("timing", {"seconds": [0.5, 1.0], "ease": "減速", "beats": "對旁白"})
        base["how"] = kw.pop("how", {"code_animation": "tl.fromTo(el,{y:40,opacity:0},{y:0,opacity:1,duration:0.6},t)",
                                     "live_footage": None, "slides_web": "CSS 位移加透明度"})
    base.update(kw)
    if base["verified"] and "verified_how" not in base:
        base["verified_how"] = ["code_animation"]
    return base


def default_entries():
    return [
        entry("pr-hold", "落定後要停一下才換", "principle", core=True, media=["code-animation", "live-footage", "slides", "web"]),
        entry("pr-sound", "聲音要對上畫面動作", "principle", group="sound", media=["code-animation", "live-footage"]),
        entry("tr-wipe", "色塊掃過去換到新段", "transition", use_when=["換段落的時候", "章節之間"], aliases=["old-wipe"]),
        entry("tr-push", "新畫面把舊的推出去", "transition", use_when=["換段落而且兩段有先後關係"], verified="2026-12-30"),
        entry("tr-flash", "白光一閃接到下一段", "transition", use_when=["高潮前的換段落"], avoid_when=["安靜的段落不要用"]),
        entry("tt-rise", "標題一行從下面升起", "title-card", use_when=["章節標題進場"], pairs_with=["tr-wipe"]),
        entry("dt-count", "數字從零數到目標值", "data", use_when=["要比較兩個數字的差距"],
              media=["code-animation", "live-footage", "slides", "web"],
              how={"code_animation": "代理物件加 onUpdate 寫入文字", "live_footage": "先算成透明影片再疊上去", "slides_web": "計數腳本"},
              caution=["overshoot"]),
        entry("wb-hover", "滑過卡片時微微浮起", "web-motion", use_when=["網頁卡片的滑過回應"], media=["slides", "web"],
              how={"code_animation": None, "live_footage": None, "slides_web": "CSS transform 加陰影"}),
    ]


def write_catalog(folder, entries=None, sources=None, coverage=None):
    entries = default_entries() if entries is None else entries
    os.makedirs(folder, exist_ok=True)
    kinds = []
    for e in entries:
        if e["kind"] not in kinds:
            kinds.append(e["kind"])
    for kind in kinds:
        rows = [e for e in entries if e["kind"] == kind]
        with open(os.path.join(folder, kind + ".json"), "w", encoding="utf-8") as fh:
            json.dump({"kind": kind, "count": len(rows), "entries": rows}, fh, ensure_ascii=False)
    with open(os.path.join(folder, "_sources.json"), "w", encoding="utf-8") as fh:
        json.dump({"sources": SOURCES if sources is None else sources}, fh, ensure_ascii=False)
    rows = coverage if coverage is not None else [{"source": "demo", "item": e["id"], "entries": [e["id"]]} for e in entries]
    with open(os.path.join(folder, "_coverage.json"), "w", encoding="utf-8") as fh:
        json.dump({"rows": rows}, fh, ensure_ascii=False)
    return folder
AGENT_LAZYPACK_MOTION_CRAFT_TESTS_FIXTURE_CATALOG_PY_6630E680F8

# motion-craft/tests/test_catalog.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/tests/test_catalog.py")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/tests/test_catalog.py" <<'AGENT_LAZYPACK_MOTION_CRAFT_TESTS_TEST_CATALOG_PY_DAD40EC903'
# -*- coding: utf-8 -*-
import copy
import json
import shutil
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from contextlib import redirect_stderr, redirect_stdout

TESTS = Path(__file__).resolve().parent
sys.path[:0] = [str(TESTS.parent / "scripts"), str(TESTS)]

import catalog as C  # noqa: E402
import validate_catalog as V  # noqa: E402
import fixture_catalog as F  # noqa: E402


def run_validate(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = V.main(argv)
    return code, out.getvalue(), err.getvalue()


class RealCatalog(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = C.load_catalog()
        cls.sources = C.load_sources()

    def test_validator_passes_on_shipped_catalog(self):
        code, out, _ = run_validate([])
        self.assertEqual(code, 0, out)
        self.assertIn("通過", out)

    def test_ids_unique_and_aliases_resolve(self):
        ids = [e["id"] for e in self.entries]
        self.assertEqual(len(ids), len(set(ids)))
        index = C.index_by_id(self.entries)
        for e in self.entries:
            for alias in e.get("aliases", []):
                self.assertIs(index[alias], e)

    def test_every_kind_and_medium_has_entries(self):
        for kind in C.KIND_IDS:
            self.assertTrue(any(e["kind"] == kind for e in self.entries), kind)
        for media in C.MEDIA:
            self.assertTrue(any(media in e["media"] for e in self.entries), media)

    def test_every_entry_has_source_and_license(self):
        for e in self.entries:
            self.assertTrue(e["sources"], e["id"])
            for s in e["sources"]:
                self.assertIn(s["key"], self.sources)
                self.assertTrue(s["license"] and s["ref"], e["id"])

    def test_merged_entries_keep_every_source(self):
        index = C.index_by_id(self.entries)
        hold = index["pr-hold-after-landing"]
        self.assertGreaterEqual(len({s["key"] for s in hold["sources"]}), 3)
        self.assertIs(index["cm-kit-settle-and-hold"], hold)

    def test_unverified_is_marked_false_and_verified_is_a_date(self):
        for e in self.entries:
            v = e["verified"]
            self.assertTrue(v is False or (isinstance(v, str) and len(v) == 10), e["id"])

    def test_trial_runs_are_recorded(self):
        ran = [e for e in self.entries if e["verified"]]
        self.assertGreaterEqual(len(ran), 15)
        self.assertGreaterEqual(len({e["kind"] for e in ran}), 12)
        self.assertGreaterEqual(sum(1 for e in ran if "live_footage" in e["verified_how"]), 3)
        self.assertTrue(all(e["kind"] != "principle" for e in ran))

    def test_catalog_size_stays_reasonable(self):
        total = sum(os.path.getsize(os.path.join(C.CATALOG_DIR, f)) for f in os.listdir(C.CATALOG_DIR))
        self.assertLess(total, 1500 * 1024)
        for name in os.listdir(C.CATALOG_DIR):
            self.assertTrue(name.endswith(".json"), name)

    def test_coverage_names_only_known_entries(self):
        known = {e["id"] for e in self.entries}
        for row in C.load_coverage():
            for eid in row["entries"]:
                self.assertIn(eid, known)


class ValidatorCatchesFaults(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="motion-craft-")
        self.addCleanup(shutil.rmtree, self.work, True)

    def errors_for(self, mutate):
        entries = copy.deepcopy(F.default_entries())
        mutate(entries)
        folder = F.write_catalog(os.path.join(self.work, "c"), entries)
        code, out, _ = run_validate(["--catalog", folder])
        return code, out

    def test_fixture_is_clean(self):
        code, out = self.errors_for(lambda es: None)
        self.assertEqual(code, 0, out)

    def test_duplicate_id(self):
        code, out = self.errors_for(lambda es: es.append(dict(es[2])))
        self.assertEqual(code, 1)
        self.assertIn("代號重複", out)

    def test_bad_media_and_missing_field(self):
        def mutate(es):
            es[2]["media"] = ["vr"]
            del es[3]["pitfalls"]
        code, out = self.errors_for(mutate)
        self.assertEqual(code, 1)
        self.assertIn("媒介不合法", out)
        self.assertIn("缺欄位 pitfalls", out)

    def test_name_length(self):
        def mutate(es):
            es[2]["name"] = "太短"
        code, out = self.errors_for(mutate)
        self.assertIn("名稱要六到十二個字", out)

    def test_dangling_pair(self):
        def mutate(es):
            es[5]["pairs_with"] = ["no-such-entry"]
        code, out = self.errors_for(mutate)
        self.assertEqual(code, 1)
        self.assertIn("pairs_with 指不到 no-such-entry", out)

    def test_emoji(self):
        def mutate(es):
            es[2]["viewer_sees"] = "畫面出現一個 \U0001F680 往上飛。"
        code, out = self.errors_for(mutate)
        self.assertIn("含表情符號", out)

    def test_snippet_too_long(self):
        def mutate(es):
            es[2]["how"]["code_animation"] = "說明\n" + "\n".join("tl.to(a%d,{x:1},%d);" % (i, i + 1) for i in range(11))
        code, out = self.errors_for(mutate)
        self.assertIn("程式片段有 11 行", out)

    def test_ten_line_snippet_is_allowed(self):
        def mutate(es):
            es[2]["how"]["code_animation"] = "\n".join("tl.to(a%d,{x:1},%d);" % (i, i + 1) for i in range(10))
        code, out = self.errors_for(mutate)
        self.assertEqual(code, 0, out)

    def test_banned_video_idioms(self):
        def mutate(es):
            es[2]["how"]["code_animation"] = "tl.from(el,{y:40},1); tl.to(el,{rotation:360,repeat:-1},2); tl.set(el,{opacity:1},0)"
        code, out = self.errors_for(mutate)
        self.assertIn("from()", out)
        self.assertIn("無限循環", out)
        self.assertIn("第 0 秒的 set", out)

    def test_media_without_how(self):
        def mutate(es):
            es[7]["media"] = ["code-animation", "web"]
        code, out = self.errors_for(mutate)
        self.assertIn("媒介列了 code-animation 但對應的做法是空的", out)

    def test_missing_source_and_bad_verified(self):
        def mutate(es):
            es[2]["sources"] = []
            es[3]["verified"] = True
        code, out = self.errors_for(mutate)
        self.assertIn("沒有來源", out)
        self.assertIn("verified 要是 false 或實跑日期", out)

    def test_verified_needs_the_how_that_was_run(self):
        def mutate(es):
            es[3]["verified_how"] = ["live_footage"]
            es[2]["verified_how"] = ["code_animation"]
        code, out = self.errors_for(mutate)
        self.assertIn("tr-push：實跑過的條目要用 verified_how 寫明跑的是哪一欄做法", out)
        self.assertIn("tr-wipe：沒實跑的條目不該有 verified_how", out)

    def test_principle_needs_check_and_group(self):
        def mutate(es):
            es[0]["check"] = []
            es[1]["group"] = "misc"
        code, out = self.errors_for(mutate)
        self.assertIn("原則要有 check 清單", out)
        self.assertIn("原則要有合法的 group", out)

    def test_entry_missing_from_coverage(self):
        entries = F.default_entries()
        folder = F.write_catalog(os.path.join(self.work, "cov"), entries,
                                 coverage=[{"source": "demo", "item": "x", "entries": ["tr-wipe", "ghost"]}])
        code, out, _ = run_validate(["--catalog", folder])
        self.assertEqual(code, 1)
        self.assertIn("對帳表指到不存在的條目 ghost", out)
        self.assertIn("tr-push：對帳表裡找不到這一條", out)

    def test_unreadable_folder_is_exit_2(self):
        code, _, err = run_validate(["--catalog", os.path.join(self.work, "nope")])
        self.assertEqual(code, 2)
        self.assertTrue(err)

    def test_open_source_needs_commit(self):
        src = {"demo": {"repo": "owner/demo", "license": "MIT", "commit": None}}
        folder = F.write_catalog(os.path.join(self.work, "src"), F.default_entries(), sources=src)
        code, out, _ = run_validate(["--catalog", folder])
        self.assertIn("沒有記讀的是哪個版本", out)


class BrokenCatalogData(unittest.TestCase):
    """Damaged data comes back as a list of validation errors, never as a traceback."""

    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="motion-craft-")
        self.addCleanup(shutil.rmtree, self.work, True)
        self.folder = F.write_catalog(os.path.join(self.work, "c"))

    def rewrite(self, name, mutate):
        path = os.path.join(self.folder, name)
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        result = mutate(data)
        data = result if isinstance(result, list) else data
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False)

    def test_entry_without_id_is_a_validation_error(self):
        self.rewrite("transition.json", lambda d: d["entries"][1].pop("id"))
        code, out, err = run_validate(["--catalog", self.folder])
        self.assertEqual(code, 1, err)
        self.assertIn("<沒有代號>（transition.json 第 2 條）：缺欄位 id", out)
        self.assertIn("個錯誤", out)

    def test_entry_without_id_stops_the_other_readers_with_a_sentence(self):
        self.rewrite("transition.json", lambda d: d["entries"][1].pop("id"))
        with self.assertRaises(ValueError) as caught:
            C.load_catalog(self.folder)
        self.assertIn("transition.json 第 2 條", str(caught.exception))
        self.assertEqual(len(C.index_by_id(C.load_catalog(self.folder, problems=[]))), 8)

    def test_entry_that_is_not_an_object(self):
        self.rewrite("transition.json", lambda d: d["entries"].append("oops"))
        code, out, err = run_validate(["--catalog", self.folder])
        self.assertEqual(code, 1, err)
        self.assertIn("transition.json 第 4 條：不是物件", out)

    def test_wrong_types_inside_an_entry_do_not_crash(self):
        def mutate(d):
            d["entries"][0].update(id=7, name=None, media="web", pairs_with="tr-push", aliases=3, caution="blur", sources=["x"])
        self.rewrite("transition.json", mutate)
        code, out, err = run_validate(["--catalog", self.folder])
        self.assertEqual(code, 1, err)
        self.assertIn("transition.json 第 1 條", out)

    def test_text_where_a_list_belongs_stops_the_other_readers_with_a_sentence(self):
        """複驗 N11：caution 寫成字串時，挑選腳本要說是哪一條，不是丟 KeyError。"""
        import motion_pick as P
        for key in ("caution", "pairs_with", "aliases", "pitfalls", "sources"):
            folder = F.write_catalog(os.path.join(self.work, "t-" + key))
            path = os.path.join(folder, "transition.json")
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
            data["entries"][0][key] = "blur"
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(data, fh, ensure_ascii=False)
            out, err = io.StringIO(), io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                code = P.main(["--catalog", folder, "--kind", "transition", "--max", "1"])
            self.assertEqual(code, 2, (key, err.getvalue()))
            self.assertIn("transition.json 第 1 條", err.getvalue())
            self.assertIn(key + " 不是清單", err.getvalue())
            self.assertEqual(run_validate(["--catalog", folder])[0], 1)

    def test_unknown_caution_tag_is_shown_as_written(self):
        import motion_pick as P
        self.rewrite("transition.json", lambda d: d["entries"][0].update(caution=["no-such-tag"]))
        eid = next(e["id"] for e in C.load_catalog(self.folder) if e["_file"] == "transition.json")
        for argv in (["--kind", "transition"], ["--id", eid]):
            out, err = io.StringIO(), io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                code = P.main(["--catalog", self.folder] + argv)
            self.assertEqual(code, 0, err.getvalue())
            self.assertIn("no-such-tag", out.getvalue())

    def test_missing_kind_file_is_named_when_entries_point_into_it(self):
        other = next(e for e in C.load_catalog(self.folder) if e["kind"] != "transition")
        self.rewrite(other["_file"], lambda d: d["entries"][0].update(
            pairs_with=["tr-gone-with-the-file"]))
        code, out, _ = run_validate(["--catalog", self.folder])
        self.assertEqual(code, 1)
        self.assertIn("指不到 tr-gone-with-the-file", out)
        self.assertIn("資料夾裡沒有這些類別檔", out)
        clean = F.write_catalog(os.path.join(self.work, "clean"))
        code, out, _ = run_validate(["--catalog", clean])
        self.assertEqual(code, 0, out)
        self.assertNotIn("資料夾裡沒有這些類別檔", out)

    def test_file_that_is_not_an_entries_object(self):
        self.rewrite("data.json", lambda d: ["not", "an", "object"])
        code, out, err = run_validate(["--catalog", self.folder])
        self.assertEqual(code, 1, err)
        self.assertIn("data.json 的內容要是", out)

    def test_misspelt_kind_file_is_reported(self):
        with open(os.path.join(self.folder, "transitions.json"), "w", encoding="utf-8") as fh:
            fh.write('{"entries":[{"id":"BAD ID"}]}')
        code, out, _ = run_validate(["--catalog", self.folder])
        self.assertEqual(code, 1)
        self.assertIn("不認得的檔 transitions.json", out)

    def test_known_names_hidden_files_and_other_types_are_not_strays(self):
        for name in (".DS_Store", ".hidden.json", "notes.txt", "transition.json.bak"):
            with open(os.path.join(self.folder, name), "w", encoding="utf-8") as fh:
                fh.write("x")
        self.assertEqual(C.unknown_files(self.folder), [])
        self.assertEqual(run_validate(["--catalog", self.folder])[0], 0)
        with open(os.path.join(self.folder, "Caption (1).JSON"), "w", encoding="utf-8") as fh:
            fh.write("{}")
        self.assertEqual(C.unknown_files(self.folder), ["Caption (1).JSON"])

    def test_shipped_folder_holds_only_known_files(self):
        self.assertEqual(C.unknown_files(), [])
        self.assertEqual(sorted(n for n in os.listdir(C.CATALOG_DIR) if n.endswith(".json")), sorted(C.known_files()))


class SnippetCounter(unittest.TestCase):
    def test_prose_is_not_code(self):
        self.assertEqual(V.snippet_lines("先放標題，再放副標。\n最後停一秒。"), 0)

    def test_fenced_block_counts_every_line(self):
        text = "說明\n```js\na\nb\nc\n```\n結尾"
        self.assertEqual(V.snippet_lines(text), 3)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_MOTION_CRAFT_TESTS_TEST_CATALOG_PY_DAD40EC903

# motion-craft/tests/test_motion_pick.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/tests/test_motion_pick.py")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/tests/test_motion_pick.py" <<'AGENT_LAZYPACK_MOTION_CRAFT_TESTS_TEST_MOTION_PICK_PY_3104264D13'
# -*- coding: utf-8 -*-
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from contextlib import redirect_stderr, redirect_stdout

TESTS = Path(__file__).resolve().parent
SCRIPTS = str(TESTS.parent / "scripts")
sys.path[:0] = [SCRIPTS, str(TESTS)]

import catalog as C  # noqa: E402
import motion_pick as P  # noqa: E402
import fixture_catalog as F  # noqa: E402


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = P.main(argv)
    return code, out.getvalue(), err.getvalue()


class FixtureQueries(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.cat = F.write_catalog(os.path.join(cls.tmp.name, "catalog"))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def q(self, *argv):
        return run(["--catalog", self.cat] + list(argv))

    def ids(self, out):
        return [line.split("｜")[0] for line in out.splitlines() if line and not line.startswith((" ", "（"))]

    def test_need_ranks_verified_first_on_ties_then_by_id(self):
        code, out, _ = self.q("--need", "換段落")
        self.assertEqual(code, 0)
        self.assertEqual(self.ids(out), ["tr-push", "tr-flash", "tr-wipe"])

    def test_more_matched_words_rank_higher(self):
        code, out, _ = self.q("--need", "換段落", "章節")
        self.assertEqual(self.ids(out)[0], "tr-wipe")
        self.assertIn("tt-rise", self.ids(out))

    def test_avoid_hit_goes_last_and_is_flagged(self):
        code, out, _ = self.q("--need", "段落", "安靜")
        ids = self.ids(out)
        self.assertEqual(ids[-1], "tr-flash")
        self.assertIn("避免情境命中：安靜的段落不要用", out)

    def test_order_is_reproducible(self):
        first = self.q("--need", "換段落", "章節", "數字")[1]
        for _ in range(3):
            self.assertEqual(self.q("--need", "換段落", "章節", "數字")[1], first)

    def test_kind_filter_and_catalog_order(self):
        code, out, _ = self.q("--kind", "transition")
        self.assertEqual(self.ids(out), ["tr-wipe", "tr-push", "tr-flash"])
        code, out, _ = self.q("--kind", "transition,data", "--max", "10")
        self.assertEqual(self.ids(out), ["tr-wipe", "tr-push", "tr-flash", "dt-count"])

    def test_media_filter_and_how_text(self):
        code, out, _ = self.q("--need", "數字", "--media", "live-footage")
        self.assertEqual(self.ids(out), ["dt-count"])
        self.assertIn("先算成透明影片再疊上去", out)
        code, out, _ = self.q("--need", "卡片", "--media", "code-animation")
        self.assertEqual(code, 1)

    def test_max_limits_and_reports_rest(self):
        code, out, _ = self.q("--need", "換段落", "--max", "1")
        self.assertEqual(self.ids(out), ["tr-push"])
        self.assertIn("另有 2 條符合", out)

    def test_used_skips_entries_and_accepts_old_ids(self):
        code, out, _ = self.q("--need", "換段落", "--used", "tr-push,old-wipe")
        self.assertEqual(self.ids(out), ["tr-flash"])
        self.assertIn("已避開：tr-push、tr-wipe", out)

    def record(self, name, body):
        path = os.path.join(self.tmp.name, name)
        Path(path).write_text(body, encoding="utf-8")
        return path

    SERIES = """# 某品牌 品牌筆記

## 固定不變的
- 顏色：#964B23

## 用過紀錄
| 日期 | 片名 | 開場 | 貫穿的動作 | 轉場 | 配樂 |
| :-- | :-- | :-- | :-- | :-- | :-- |
| 2026-10-01 | 第一支 | tt-rise：標題升起 | 無 | tr-flash | 鋼琴 |
| 2026-11-01 | 第二支 | 提問 | old-wipe：色塊一路掃 | tr-flash | 吉他 |
| 2026-12-01 | 第三支 | 提問 | tr-push：一路往右推 | tr-flash | 弦樂 |
| 2026-12-20 | 第四支 | 數字 | 無 | tr-flash | 鼓 |

## 不要做的
- 無
"""

    def test_used_from_reads_the_opening_and_signature_moves_of_the_latest_films(self):
        path = self.record("brand.md", self.SERIES)
        code, out, err = self.q("--need", "換段落", "--used-from", path)
        self.assertEqual(code, 0)
        self.assertEqual(self.ids(out), ["tr-flash"])          # 轉場欄的 tr-flash 不算：只避開開場與招牌動作
        self.assertIn("已避開：tr-wipe、tr-push", out)          # 舊代號也認得；第一支（第四列以前）不在最近三支裡
        self.assertIn("讀了最近 3 支", err)
        code, out, _ = self.q("--need", "換段落", "--used-from", path, "--used-last", "1")
        self.assertEqual(sorted(self.ids(out)), ["tr-flash", "tr-push", "tr-wipe"])   # 最後一列沒有代號，什麼都不避開
        code, out, _ = self.q("--need", "換段落", "--used-from", path, "--used", "tr-flash", "--used-last", "2")
        self.assertEqual(self.ids(out), ["tr-wipe"])

    def test_used_from_a_record_without_the_table_is_a_note_not_an_error(self):
        for name, body, said in (("none.md", "# 設計\n\n## 沿用規格\n- 配樂：鋼琴\n", "沒有標題含"),
                                 ("empty.md", "## 用過紀錄\n| 日期 | 開場 |\n| :-- | :-- |\n", "還沒有資料列"),
                                 ("cols.md", "## 用過紀錄\n| 日期 | 片名 |\n| :-- | :-- |\n| 1 | 甲 |\n", "沒有欄名含")):
            with self.subTest(name):
                code, out, err = self.q("--need", "換段落", "--used-from", self.record(name, body))
                self.assertEqual(code, 0)
                self.assertEqual(len(self.ids(out)), 3)
                self.assertIn(said, err)

    def test_used_from_a_missing_file_or_bad_count_is_exit_2(self):
        self.assertEqual(self.q("--need", "換段落", "--used-from", os.path.join(self.tmp.name, "nope.md"))[0], 2)
        self.assertEqual(self.q("--need", "換段落", "--used-from", self.record("b.md", self.SERIES), "--used-last", "0")[0], 2)

    def test_used_unknown_id_is_reported_not_fatal(self):
        code, out, _ = self.q("--need", "換段落", "--used", "nope")
        self.assertEqual(code, 0)
        self.assertIn("--used 裡不認得：nope", out)

    def test_used_unknown_id_is_reported_with_json_too(self):
        code, out, err = self.q("--need", "換段落", "--used", "nope", "--json")
        self.assertEqual(code, 0)
        self.assertTrue(json.loads(out))
        self.assertIn("--used 裡不認得：nope", err)

    def test_catalog_with_an_entry_missing_its_id_is_exit_2_not_a_traceback(self):
        folder = F.write_catalog(os.path.join(self.tmp.name, "broken"))
        path = os.path.join(folder, "transition.json")
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        del data["entries"][0]["id"]
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False)
        code, _, err = run(["--catalog", folder, "--kind", "transition"])
        self.assertEqual(code, 2)
        self.assertIn("transition.json 第 1 條", err)

    def test_principles_hidden_from_need_unless_asked(self):
        code, out, _ = self.q("--need", "落定")
        self.assertEqual(code, 1)
        code, out, _ = self.q("--need", "落定", "--include-principles")
        self.assertEqual(self.ids(out), ["pr-hold"])
        code, out, _ = self.q("--need", "落定", "--kind", "principle")
        self.assertEqual(self.ids(out), ["pr-hold"])

    def test_nothing_found_prints_nearest_and_exits_1(self):
        code, out, _ = self.q("--need", "表格欄位對齊方式")
        self.assertEqual(code, 1)
        self.assertIn("找不到符合的條目", out)
        self.assertIn("--kind", out)

    def test_a_longer_word_that_half_matches_is_found_not_refused(self):
        code, out, _ = self.q("--need", "數字比較表")             # 2027-01-01 以前：整個詞沒命中就回 1
        self.assertEqual(code, 0)
        self.assertIn("dt-count", out)

    def test_nothing_found_because_of_filters_says_so(self):
        code, out, _ = self.q("--need", "換段落", "--kind", "data")
        self.assertEqual(code, 1)
        self.assertIn("拿掉類別、媒介與已用過的限制後有 3 條", out)

    def test_nothing_at_all_still_gives_a_suggestion(self):
        code, out, _ = self.q("--need", "qqqq")
        self.assertEqual(code, 1)
        self.assertIn("--list-kinds", out)

    def test_id_prints_full_entry_and_alias_works(self):
        code, out, _ = self.q("--id", "old-wipe")
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("tr-wipe｜色塊掃過去換到新段"))
        for word in ("什麼時候用", "什麼時候不要用", "做法（程式動畫，未驗證）", "容易出錯", "來源", "MIT"):
            self.assertIn(word, out)

    def test_id_unknown_is_exit_1(self):
        code, out, _ = self.q("--id", "tr-wip")
        self.assertEqual(code, 1)
        self.assertIn("找不到代號", out)

    def test_json_output(self):
        code, out, _ = self.q("--need", "換段落", "--json")
        rows = json.loads(out)
        self.assertEqual([r["id"] for r in rows], ["tr-push", "tr-flash", "tr-wipe"])
        self.assertNotIn("_pos", rows[0])
        self.assertIn("_match", rows[0])
        code, out, _ = self.q("--id", "dt-count", "--json")
        self.assertEqual(json.loads(out)["caution"], ["overshoot"])
        code, out, _ = self.q("--list-kinds", "--json")
        self.assertEqual(sum(r["count"] for r in json.loads(out)), 8)

    def test_json_empty_result_is_valid_json_on_stdout(self):
        code, out, err = self.q("--need", "qqqq", "--json")
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out), [])
        self.assertIn("找不到", err)

    def test_principles_checklist_by_medium(self):
        code, out, _ = self.q("--principles", "--media", "slides")
        self.assertEqual(code, 0)
        self.assertIn("pr-hold", out)
        self.assertIn("[ ] 落定後至少停 1 秒", out)
        self.assertNotIn("pr-sound", out)
        code, out, _ = self.q("--principles", "--all", "--media", "live-footage")
        self.assertIn("pr-sound", out)
        code, out, _ = self.q("--principles", "--group", "sound")
        self.assertIn("pr-sound", out)
        self.assertNotIn("pr-hold", out)

    def test_caution_shown_in_brief(self):
        code, out, _ = self.q("--need", "數字")
        self.assertIn("注意：含回彈", out)

    def test_verified_entry_says_which_how_was_run(self):
        code, out, _ = self.q("--id", "tr-push")
        self.assertIn("已實跑 2026-12-30（程式動畫）", out)
        self.assertIn("做法（程式動畫，已實跑）", out)
        self.assertIn("做法（簡報與網頁，未驗證）", out)

    def test_verified_only(self):
        code, out, _ = self.q("--kind", "transition", "--verified-only")
        self.assertEqual(self.ids(out), ["tr-push"])

    def test_argument_errors_exit_2(self):
        self.assertEqual(self.q()[0], 2)
        self.assertEqual(self.q("--kind", "nope")[0], 2)
        self.assertEqual(self.q("--media", "vr")[0], 2)
        self.assertEqual(self.q("--need", "x", "--max", "0")[0], 2)
        self.assertEqual(self.q("--need")[0], 2)
        self.assertEqual(run(["--catalog", os.path.join(self.tmp.name, "missing"), "--need", "x"])[0], 2)

    def test_help_exits_0(self):
        self.assertEqual(self.q("--help")[0], 0)


class RealCatalogQueries(unittest.TestCase):
    def test_every_kind_returns_something(self):
        for kind in C.KIND_IDS:
            code, out, _ = run(["--kind", kind, "--max", "1"])
            self.assertEqual(code, 0, kind)
            self.assertTrue(out.strip(), kind)

    def test_every_medium_returns_something(self):
        for media in C.MEDIA:
            code, out, _ = run(["--media", media, "--max", "2"])
            self.assertEqual(code, 0, media)
            code, out, _ = run(["--principles", "--media", media])
            self.assertEqual(code, 0, media)

    def top3(self, words, media=None):
        rows = P.select(C.load_catalog(None), words.split(), None, media)
        return [entry["id"] for entry, _ in rows[:3]]

    def test_ranking_on_the_sentences_of_the_real_footage_test(self):
        """2027-01-01 實測 C13 的句子：單字命中（跳、亮、停）不可以把不相干的條目排到最前面。"""
        numbers = self.top3("數字 跳 百分比 強調", "code-animation")
        self.assertEqual(numbers[0], "web-text-count-up")
        self.assertNotIn("sc-rhythm-interrupt-moves", numbers)                     # 「三段跳切」只中了一個「跳」
        steps = self.top3("流程 一步一步 亮", "code-animation")
        self.assertEqual(steps[0], "cm-timeline-nodes")
        self.assertFalse({"iso-four-tone-shading", "iso-tone-hierarchy"} & set(steps))   # 立體圖明暗只中了一個「亮」
        self.assertIn("lm-slow-push-hold", self.top3("鏡頭 推近 截圖", "code-animation"))
        typing = self.top3("typewriter title")
        self.assertGreaterEqual(sum("typewriter" in i for i in typing), 2, typing)
        self.assertEqual(self.top3("柱狀圖 長出來 強調", "code-animation")[0], "sc-value-stagger-gradient")
        self.assertEqual(self.top3("片尾 logo 停", "code-animation")[0], "sc-logo-shrink-wordmark-lockup")
        self.assertEqual(self.top3("按鈕 點擊 選單", "code-animation")[0], "pattern-button-press")
        self.assertEqual(self.top3("卡片 翻面 答案", "slides")[:2], ["sc-card-flip-reveal", "web-card-flip"])   # 原本就對的不變

    def test_a_word_that_names_the_kind_outranks_a_passing_mention_elsewhere(self):
        """I1-59／I2-84：問「鏡頭 推近 截圖」，第一名要是鏡頭運動類的推近，不是只在適用情境提到截圖的資料列落下。"""
        for media in (None, "code-animation"):
            self.assertEqual(self.top3("鏡頭 推近 截圖", media)[0], "lm-slow-push-hold", media)
        rows = P.select(C.load_catalog(None), ["口播", "節奏", "穿插"], None, "live-footage")
        self.assertIn("broll", [entry["kind"] for entry, _ in rows[:3]])            # 問穿插，前三名要有穿插畫面類
        self.assertNotIn("sc-type-rhythm-sync", [entry["id"] for entry, _ in rows[:3]])   # 字重脈動只中了「口播」
        # 反向：查的詞和類別名無關時，名稱整個命中的仍在最前面，不被類別加權擠掉
        self.assertEqual(self.top3("卡片 翻面 答案", "slides")[0], "sc-card-flip-reveal")
        entry = {"id": "x", "name": "推近", "kind": "ui-demo", "use_when": ["鏡頭"], "viewer_sees": ""}
        other = {"id": "y", "name": "別的", "kind": "camera", "use_when": ["推近"], "viewer_sees": ""}
        self.assertGreater(P._strength("推近", P._fields(entry)), P._strength("推近", P._fields(other)))   # 名稱 > 適用情境
        self.assertGreater(P._strength("鏡頭", P._fields(other)), P._strength("鏡頭", P._fields(entry)))   # 類別名 > 適用情境

    def test_an_entry_about_the_word_is_not_pushed_last_by_its_own_avoid_line(self):
        rows = P.select(C.load_catalog(None), ["數字", "跳"], None, "code-animation")
        ids = [entry["id"] for entry, _ in rows]
        self.assertLess(ids.index("web-text-count-up"), 3, ids[:5])

    def test_common_design_questions_find_entries(self):
        for words in (["換段"], ["標題"], ["數字"], ["流程"], ["按鈕"], ["片尾"], ["開場"], ["比較"]):
            code, out, _ = run(["--need"] + words)
            self.assertEqual(code, 0, words)

    def test_brief_output_stays_short(self):
        code, out, _ = run(["--need", "標題", "--max", "5"])
        lines = out.strip().splitlines()
        self.assertLessEqual(len(lines), 5 * 4 + 1)
        self.assertTrue(all(len(line) <= 200 for line in lines))

    def test_old_ids_from_both_shot_card_files_resolve(self):
        for old in ("depth-layer-moves", "sc-principle-hold-after-landing", "text-typewriter", "feature-to-shot-mapping"):
            code, out, _ = run(["--id", old])
            self.assertEqual(code, 0, old)

    def test_runs_as_a_script(self):
        proc = subprocess.run([sys.executable, os.path.join(SCRIPTS, "motion_pick.py"), "--list-kinds"],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("transition", proc.stdout)
        proc = subprocess.run([sys.executable, os.path.join(SCRIPTS, "motion_pick.py"), "--kind", "nope"],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
        self.assertEqual(proc.returncode, 2)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_MOTION_CRAFT_TESTS_TEST_MOTION_PICK_PY_3104264D13

# motion-craft/tests/test_motion_review.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/tests/test_motion_review.py")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/tests/test_motion_review.py" <<'AGENT_LAZYPACK_MOTION_CRAFT_TESTS_TEST_MOTION_REVIEW_PY_8622D16DF0'
# -*- coding: utf-8 -*-
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from contextlib import redirect_stderr, redirect_stdout

TESTS = Path(__file__).resolve().parent
sys.path[:0] = [str(TESTS.parent / "scripts")]

import motion_review as R  # noqa: E402

CLEAN = """<!doctype html><html><head><style>
.card{opacity:0}
</style></head><body>
<div id="root" data-composition-id="main" data-duration="6">
  <div class="card"></div><div class="card"></div><div class="card"></div>
</div>
<script>
  // tl.from(".card",{y:40}) in a comment must not count; nor repeat:-1
  /* gsap.to(".x",{x:1}); Math.random() */
  const src = "https://example.com/a.js"; // a URL is not a comment
  const tl = gsap.timeline({ paused: true });
  gsap.set(".card", { opacity: 0 });
  tl.fromTo(".card", { y: 40, opacity: 0 }, { y: 0, opacity: 1, duration: 0.6, ease: "expo.out", stagger: 0.1 }, 0.2);
  tl.to("#root", { scale: 1.03, duration: 4, ease: "none" }, 1);
  tl.to(".spin", { rotation: 360, duration: 1, ease: "none" }, 1);
  tl.set(".card", { opacity: 1 }, 0.05);
  const list = Array.from(document.querySelectorAll(".card"), { length: 3 });
  window.__timelines = { main: tl };
</script></body></html>"""

FAULTY = """<!doctype html><html><head><style>
.a{transition: opacity .3s}
@keyframes pulse{from{opacity:0}to{opacity:1}}
.b{animation: pulse 1s infinite}
.c{transition: none}
</style></head><body>
<div class="row"></div><div class="row"></div><div class="row"></div><div class="row"></div>
<div class="row"></div><div class="row"></div><div class="row"></div>
<p>\U0001F680</p>
<script>
  const tl = gsap.timeline({ paused: true });
  tl.from(".a", { y: 40, opacity: 0, duration: 0.5 }, 0.2);
  tl.set(".a", { opacity: 1 }, 0);
  tl.to(".b", { rotation: 360, repeat: -1, duration: 2 }, 0);
  tl.to(".c", { x: 300, duration: 0.6, ease: "none" }, 1);
  tl.fromTo(".row", { y: 20 }, { y: 0, duration: 0.4, stagger: 0.1 }, 2);
  tl.fromTo(".row", { y: 20 }, { y: 0, duration: 0.4, stagger: { amount: 0.9 } }, 3);
  tl.fromTo(items, { y: 20 }, { y: 0, duration: 0.4, stagger: 0.3 }, 4);
  gsap.to(".d", { x: 10 });
  setTimeout(function () {}, 100);
  const r = Math.random();
</script></body></html>"""


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = R.main(argv)
    return code, out.getvalue(), err.getvalue()


class Scan(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="motion-craft-")
        self.addCleanup(shutil.rmtree, self.work, True)

    def project(self, html, name="index.html"):
        folder = os.path.join(self.work, "p")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, name), "w", encoding="utf-8") as fh:
            fh.write(html)
        return folder

    def test_clean_project_has_no_warnings(self):
        report = R.scan_project(self.project(CLEAN))
        self.assertEqual(report["warnings"], [], report["warnings"])
        self.assertEqual(report["unmeasured"], [])

    def test_faulty_project_counts(self):
        report = R.scan_project(self.project(FAULTY))
        c = report["counts"]
        self.assertEqual(c.get("from"), 1)
        self.assertEqual(c.get("set-at-zero"), 1)
        self.assertEqual(c.get("infinite-repeat"), 1)
        self.assertEqual(c.get("linear-move"), 1)
        self.assertEqual(c.get("stagger-total"), 2)
        self.assertEqual(c.get("standalone-tween"), 1)
        self.assertEqual(c.get("timer"), 1)
        self.assertEqual(c.get("nondeterministic"), 1)
        self.assertEqual(c.get("css-animation"), 3)
        self.assertEqual(c.get("emoji"), 1)
        self.assertEqual(len(report["unmeasured"]), 1)

    def test_stagger_total_is_computed_from_static_elements(self):
        report = R.scan_project(self.project(FAULTY))
        msgs = [w["message"] for w in report["warnings"] if w["rule"] == "stagger-total"]
        self.assertTrue(any("0.60 秒" in m for m in msgs), msgs)
        self.assertTrue(any("0.90 秒" in m for m in msgs), msgs)

    def test_line_numbers_point_at_the_call(self):
        report = R.scan_project(self.project(FAULTY))
        w = [x for x in report["warnings"] if x["rule"] == "from"][0]
        self.assertEqual(FAULTY.split("\n")[w["line"] - 1].strip()[:8], "tl.from(")

    def test_dynamic_markup_means_stagger_is_not_measured(self):
        html = CLEAN.replace("const tl =", "document.body.insertAdjacentHTML('beforeend', '<div class=card></div>'); const tl =")
        report = R.scan_project(self.project(html))
        self.assertEqual(report["counts"].get("stagger-total"), None)
        self.assertEqual(len(report["unmeasured"]), 1)

    def pages(self, **files):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, True)
        for name, text in files.items():
            path = os.path.join(folder, name.replace("__", os.sep) + ".html")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
        return folder

    PAGE = ('<template id="f"><div data-composition-id="f">%s</div><script>const tl = gsap.timeline({paused:true});\n'
            'tl.fromTo(".item",{opacity:0},{opacity:1,duration:0.3,ease:"power2.out",stagger:%s},0.2);</script></template>')

    def test_a_page_wrapped_in_a_template_is_measured(self):
        """2027-01-01 實測 C13：子頁面都包在 <template> 裡，錯開總長永遠「未量」。"""
        items = '<p class="item">一</p>' * 6
        report = R.scan_project(self.pages(compositions__f1=self.PAGE % (items, "0.2")))
        self.assertEqual(report["unmeasured"], [])
        self.assertTrue(any("1.00 秒" in w["message"] for w in report["warnings"] if w["rule"] == "stagger-total"), report["warnings"])

    def test_the_same_class_on_two_pages_is_not_added_up(self):
        items = '<p class="item">一</p>' * 3
        page = self.PAGE % (items, "0.2")                                    # 每頁 3 個、間隔 0.2 秒：實際 0.4 秒
        report = R.scan_project(self.pages(compositions__f1=page, compositions__f2=page))
        self.assertEqual([w for w in report["warnings"] if w["rule"] == "stagger-total"], [])
        self.assertEqual(report["unmeasured"], [])

    def test_a_page_that_clones_its_template_is_still_not_measured(self):
        page = (self.PAGE % ('<p class="item">一</p>', "0.2")).replace("const tl", "host.appendChild(tpl.content.cloneNode(true)); const tl")
        report = R.scan_project(self.pages(compositions__f1=page))
        self.assertEqual(len(report["unmeasured"]), 1)

    def test_cli_exit_codes(self):
        folder = self.project(FAULTY)
        code, out, _ = run(["scan", folder])
        self.assertEqual(code, 0)
        self.assertIn("WARN index.html:", out)
        self.assertIn("只警告", out)
        self.assertEqual(run(["scan", folder, "--strict"])[0], 1)
        code, out, _ = run(["scan", folder, "--json"])
        self.assertEqual(json.loads(out)["counts"]["from"], 1)
        self.assertEqual(run(["scan", os.path.join(self.work, "nope")])[0], 2)
        empty = os.path.join(self.work, "empty")
        os.makedirs(empty)
        self.assertEqual(run(["scan", empty])[0], 2)
        self.assertEqual(run([])[0], 2)

    def test_skips_vendor_folders_and_minified_files(self):
        folder = self.project(CLEAN)
        os.makedirs(os.path.join(folder, "node_modules", "x"))
        with open(os.path.join(folder, "node_modules", "x", "bad.js"), "w", encoding="utf-8") as fh:
            fh.write("tl.from('.a',{y:1},0)")
        with open(os.path.join(folder, "gsap.min.js"), "w", encoding="utf-8") as fh:
            fh.write("requestAnimationFrame(function(){})")
        self.assertEqual(R.scan_project(folder)["warnings"], [])


class StringsAndUnreadFiles(unittest.TestCase):
    """A comment opener inside quotes is text; a file that cannot be read is named, not dropped."""

    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="motion-craft-")
        self.addCleanup(shutil.rmtree, self.work, True)
        with open(os.path.join(self.work, "index.html"), "w", encoding="utf-8") as fh:
            fh.write('<div class="a"></div><script src="main.js"></script>')

    def write(self, name, text):
        with open(os.path.join(self.work, name), "w", encoding="utf-8") as fh:
            fh.write(text)

    def test_block_comment_opener_inside_a_string_hides_nothing(self):
        self.write("main.js", 'const g = ["src/*.js"];\nconst tl = gsap.timeline();\ntl.from(".a", {x: 10});\n'
                              'tl.to(".a", {x: 5, repeat: -1});\nconst h = "lib/*/x";\n')
        counts = R.scan_project(self.work)["counts"]
        self.assertEqual(counts.get("from"), 1, counts)
        self.assertEqual(counts.get("infinite-repeat"), 1, counts)

    def test_quotes_of_every_kind_and_template_parts(self):
        self.write("main.js", "const a = '/* not a comment';\ntl.from('.a', {x: 1});\n"
                              "const b = `glob/*${ n /* real */ }*/`;\ntl.from('.a', {y: 1});\n"
                              "/* tl.from('.a', {x: 2}); \"*/\" */\ntl.from('.a', {y: 3}); // tl.from('.a', {y: 4})\n")
        report = R.scan_project(self.work)
        self.assertEqual([w["line"] for w in report["warnings"] if w["rule"] == "from"], [2, 4, 6])

    def test_apostrophe_in_page_text_does_not_hide_the_script(self):
        self.write("index.html", "<p>don't /* stop</p><!-- tl.from('.x',{x:1}) -->\n<style>.a::after{content:'/*'}\n"
                                 ".a{transition: opacity 1s} /* .b{transition: all 1s} */</style>\n"
                                 "<script>tl.from('.a', {x: 1});</script><p>it's */ fine</p>")
        counts = R.scan_project(self.work)["counts"]
        self.assertEqual(counts.get("from"), 1, counts)
        self.assertEqual(counts.get("css-animation"), 1, counts)

    def test_strip_comments_keeps_strings_and_length(self):
        text = 'a("x/*y", "z*/"); /* gone */ b("//kept"); // gone too'
        out = R.strip_comments(text, "js")
        self.assertEqual(len(out), len(text))
        self.assertIn('"x/*y", "z*/"', out)
        self.assertIn('"//kept"', out)
        self.assertNotIn("gone", out)

    def test_file_that_is_not_utf8_is_listed_and_marks_the_result_incomplete(self):
        self.write("main.js", "const tl = gsap.timeline();\n")
        with open(os.path.join(self.work, "big5.js"), "wb") as fh:
            fh.write('tl.from(".a",{x:1}); // 中文'.encode("big5"))
        report = R.scan_project(self.work)
        self.assertEqual([u["file"] for u in report["unread"]], ["big5.js"])
        self.assertFalse(report["complete"])
        code, out, _ = run(["scan", self.work])
        self.assertEqual(code, 0)
        self.assertIn("不完整", out.splitlines()[0])
        self.assertIn("未掃 big5.js", out)
        self.assertEqual(run(["scan", self.work, "--strict"])[0], 1)
        code, out, _ = run(["scan", self.work, "--json"])
        self.assertEqual(json.loads(out)["complete"], False)

    def test_complete_scan_says_nothing_about_unread_files(self):
        self.write("main.js", "const tl = gsap.timeline();\n")
        code, out, _ = run(["scan", self.work, "--strict"])
        self.assertEqual(code, 0)
        self.assertNotIn("不完整", out)
        self.assertTrue(R.scan_project(self.work)["complete"])

    def test_nothing_readable_is_exit_2_and_says_why(self):
        folder = os.path.join(self.work, "only")
        os.makedirs(folder)
        with open(os.path.join(folder, "a.js"), "wb") as fh:
            fh.write("// 中文".encode("big5"))
        code, _, err = run(["scan", folder])
        self.assertEqual(code, 2)
        self.assertIn("讀不了", err)


class RegexLiterals(unittest.TestCase):
    """複驗 B-N6：正規表示式字面值裡的 /*、引號都是字面值的一部分，不是註解或字串的開頭。"""

    BAD = 'tl.from(".a", {x: 10});\ntl.to(".a", {x: 5, repeat: -1});\n'

    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="motion-craft-")
        self.addCleanup(shutil.rmtree, self.work, True)
        self.write("index.html", '<div class="a"></div><script src="main.js"></script>')

    def write(self, name, text):
        with open(os.path.join(self.work, name), "w", encoding="utf-8") as fh:
            fh.write(text)

    def counts(self, source):
        self.write("main.js", source)
        return R.scan_project(self.work)["counts"]

    def test_comment_opener_inside_a_regex_hides_nothing(self):
        for first in ("const r = /src\\/*.js/;", "if (/a\\/*b/.test(s)) go();", "list.filter(x => /\\/*$/.test(x));",
                      "return /[/*]+/g;", "const r = [/x\\/*/, 1];", "x = y ? /\\/*/ : /b/;", "/^\\/*/.test(s);"):
            counts = self.counts(first + "\n" + self.BAD + "const k = 1; /* 註解 */\n")
            self.assertEqual((counts.get("from"), counts.get("infinite-repeat")), (1, 1), (first, counts))

    def test_quote_inside_a_regex_does_not_revive_a_comment(self):
        counts = self.counts("const r = /'/; /* tl.from('.a',{x:1}) */\nconst q = /\"/g; /* tl.from('.a',{x:2}) */\n")
        self.assertEqual(counts, {})

    def test_division_is_not_a_regex(self):
        for first in ("const g = a /1/*c*/;", "const h = (a + b) / 2; /* tl.from('.x',{x:1}) */ const k = w / 3;",
                      "const m = arr[0] / n /* tl.from('.x',{x:1}) */ / 2;", "x = 4 / 2 // tl.from('.x',{x:1})"):
            counts = self.counts(first + "\n" + self.BAD)
            self.assertEqual((counts.get("from"), counts.get("infinite-repeat")), (1, 1), (first, counts))

    def test_real_comments_right_after_an_operator_are_still_comments(self):
        counts = self.counts("const a = /* tl.from('.x',{x:1}) */ 1;\nfn(// tl.from('.x',{x:2})\n 1);\n" + self.BAD)
        self.assertEqual(counts.get("from"), 1, counts)

    def test_regex_inside_a_script_tag_and_lengths_are_kept(self):
        self.write("index.html", "<script>const r = /src\\/*.js/;\n" + self.BAD + "/* x */</script>")
        self.write("main.js", "const ok = 1;\n")
        counts = R.scan_project(self.work)["counts"]
        self.assertEqual((counts.get("from"), counts.get("infinite-repeat")), (1, 1), counts)
        text = "const r = /a\\/*b/; /* gone */ c = d / e; // gone too"
        out = R.strip_comments(text, "js")
        self.assertEqual(len(out), len(text))
        self.assertIn("/a\\/*b/", out)
        self.assertNotIn("gone", out)

    def test_module_and_typescript_files_are_scanned(self):
        self.write("main.js", "const ok = 1;\n")
        for name in ("a.mjs", "b.ts", "c.jsx", "d.tsx", "e.cjs"):
            self.write(name, self.BAD)
        report = R.scan_project(self.work)
        self.assertEqual(report["counts"].get("from"), 5, report["counts"])
        self.assertEqual(len(report["files"]), 7)


class Checklist(unittest.TestCase):
    def test_core_checklist_prints_boxes_per_medium(self):
        code, out, _ = run(["checklist", "--media", "code-animation"])
        self.assertEqual(code, 0)
        self.assertIn("- [ ] ", out)
        self.assertIn("pr-hold-after-landing", out)
        core_lines = len(out.splitlines())
        code, out_all, _ = run(["checklist", "--media", "code-animation", "--all"])
        self.assertGreater(len(out_all.splitlines()), core_lines)

    def test_group_filter(self):
        code, out, _ = run(["checklist", "--group", "sound"])
        self.assertIn("## 聲音與對拍", out)
        self.assertNotIn("## 時間與節奏", out)

    def test_every_medium_has_a_checklist(self):
        for media in ("code-animation", "live-footage", "slides", "web"):
            code, out, _ = run(["checklist", "--media", media])
            self.assertEqual(code, 0)
            self.assertIn("- [ ] ", out)


class Helpers(unittest.TestCase):
    def test_split_args_respects_nesting_and_strings(self):
        self.assertEqual(R.split_args("'.a, .b', {x: fn(1, 2), y: [1, 2]}, 0.5"), ["'.a, .b'", "{x: fn(1, 2), y: [1, 2]}", "0.5"])

    def test_strip_comments_keeps_line_count(self):
        text = "a\n/* b\nc */\nd // e\n<!-- f\ng -->\nh"
        self.assertEqual(R.strip_comments(text).count("\n"), text.count("\n"))
        self.assertNotIn("e", R.strip_comments(text))


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_MOTION_CRAFT_TESTS_TEST_MOTION_REVIEW_PY_8622D16DF0

# motion-craft/tests/test_ref_breakdown.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/motion-craft/tests/test_ref_breakdown.py")"
cat > "{{SYNC_ROOT}}/skills/motion-craft/tests/test_ref_breakdown.py" <<'AGENT_LAZYPACK_MOTION_CRAFT_TESTS_TEST_REF_BREAKDOWN_PY_5B0A187DE1'
# -*- coding: utf-8 -*-
"""ref_breakdown.py：本機參考片段密集抽格，找出動作起訖，寫拆解草稿；只吃本機檔。"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent
SCRIPT = TESTS.parent / "scripts" / "ref_breakdown.py"
sys.dont_write_bytecode = True
sys.path.insert(0, str(TESTS.parent / "scripts"))
import ref_breakdown as R  # noqa: E402

HAVE_FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))


def flat(value):
    return bytes([value]) * (R.W * R.H)


def half(left, right, split):
    """左邊 split 欄是 left，其餘是 right。"""
    return bytes([left] * split + [right] * (R.W - split)) * R.H


def call(*args):
    return subprocess.run([sys.executable, str(SCRIPT)] + list(args), capture_output=True, text=True)


class Numbers(unittest.TestCase):
    def test_a_single_jump_is_a_hard_cut(self):
        rows = R.frame_stats([flat(30)] * 5 + [flat(200)] * 5)
        found = R.breakdown(rows, 10, 2.0)
        self.assertEqual(len(found["runs"]), 1)
        one = found["runs"][0]
        self.assertEqual(one["candidates"][0], "hard-cut")
        self.assertEqual((one["from_s"], one["to_s"], one["seconds"]), (2.4, 2.5, 0.1))
        self.assertEqual((one["first_frame"], one["last_frame"]), (5, 6))

    def test_a_bright_blip_is_a_flash_and_a_dark_one_a_dip(self):
        flash = R.breakdown(R.frame_stats([flat(60)] * 4 + [flat(250), flat(250)] + [flat(70)] * 4), 10, 0.0)
        self.assertIn("flash", flash["runs"][0]["candidates"])
        dip = R.breakdown(R.frame_stats([flat(160)] * 4 + [flat(5), flat(5)] + [flat(170)] * 4), 10, 0.0)
        self.assertIn("dip", dip["runs"][0]["candidates"])

    def test_change_that_travels_across_the_picture_is_a_wipe_with_a_direction(self):
        frames = [flat(20)] * 3 + [half(220, 20, split) for split in range(8, 64, 8)] + [flat(220)] * 3
        found = R.breakdown(R.frame_stats(frames), 10, 0.0)
        one = found["runs"][0]
        self.assertIn("wipe", one["candidates"])
        self.assertEqual(one["travel"], "右")
        self.assertAlmostEqual(one["seconds"], 0.8, delta=0.11)

    def test_small_moves_are_listed_even_when_the_clip_also_has_a_hard_cut(self):
        """2027-01-01 實測 V23：有硬切的片段，畫面內的小動作（變化量 1–3）一段都沒列出來。"""
        grow = [half(60, 30, split) for split in range(2, 14, 2)]                   # 左邊一條慢慢變寬：每格變化量約 1
        frames = [flat(30)] * 4 + grow + [grow[-1]] * 6 + [flat(230)] * 6            # 小動作、停、硬切
        rows = R.frame_stats(frames)
        diffs = [row["diff"] for row in rows[1:]]
        self.assertGreater(max(diffs), 20 * sorted(diffs)[len(diffs) // 2 + 4])       # 硬切比小動作大很多
        found = R.breakdown(rows, 10, 0.0)
        self.assertEqual(len(found["runs"]), 2, found["runs"])
        self.assertLess(found["runs"][0]["peak_change"], 5)
        self.assertEqual(found["runs"][1]["candidates"][0], "hard-cut")

    def test_a_hard_cut_stays_its_own_run_when_something_enters_right_after(self):
        """I2-61：硬切後下一格就有元素進場，以前兩個併成一段、候選寫成快轉場，硬切不見了。"""
        enter = [half(200, 90, split) for split in range(2, 14, 2)]                 # 切到新畫面後，左邊一條接著長出來
        frames = [flat(30)] * 5 + [flat(90)] + enter + [enter[-1]] * 5
        found = R.breakdown(R.frame_stats(frames), 10, 0.0)
        self.assertEqual(len(found["runs"]), 2, found["runs"])
        cut, move = found["runs"]
        self.assertEqual((cut["candidates"][0], cut["first_frame"], cut["last_frame"], cut["seconds"]), ("hard-cut", 5, 6, 0.1))
        self.assertNotIn("hard-cut", move["candidates"])
        self.assertEqual((move["first_frame"], move["from_s"]), (6, cut["to_s"]))    # 進場緊接在硬切後面，起點沒被吃掉
        self.assertLess(move["peak_change"], R.HARD_CUT)
        # 反向：一進一出的閃白仍是一段；每格變化都大的擦過去不會被拆成好幾個硬切
        flash = R.breakdown(R.frame_stats([flat(60)] * 4 + [flat(250), flat(250)] + [flat(70)] * 4), 10, 0.0)
        self.assertEqual(len(flash["runs"]), 1, flash["runs"])
        wipe = R.breakdown(R.frame_stats([flat(20)] * 3 + [half(220, 20, split) for split in range(8, 64, 8)] + [flat(220)] * 3), 10, 0.0)
        self.assertEqual(len(wipe["runs"]), 1, wipe["runs"])
        self.assertNotIn("hard-cut", wipe["runs"][0]["candidates"])

    def test_two_moves_give_the_rest_between_them(self):
        frames = [flat(30)] * 5 + [flat(200)] * 10 + [flat(30)] * 5
        found = R.breakdown(R.frame_stats(frames), 10, 0.0)
        self.assertEqual(len(found["runs"]), 2)
        self.assertEqual(found["rests_s"], [0.9])
        self.assertEqual(found["start_to_start_s"], [1.0])

    def test_a_still_stretch_has_no_runs(self):
        self.assertEqual(R.breakdown(R.frame_stats([flat(90)] * 12), 10, 0.0)["runs"], [])

    def test_the_draft_says_the_candidates_are_guesses_and_points_at_the_catalogue(self):
        found = R.breakdown(R.frame_stats([flat(30)] * 5 + [flat(200)] * 5), 10, 2.0)
        text = R.draft("ref.mp4", 2.0, 3.0, 10, 10, (4, 3), found, "live-footage")
        for part in ("先打開 `sheet.jpg` 看", "候選（猜的）", "硬切", "motion_pick.py\" --kind transition", "--media live-footage",
                     "不放進成品、不交付", "{{SYNC_ROOT}}"):
            self.assertIn(part, text)


@unittest.skipUnless(HAVE_FFMPEG, "缺少 ffmpeg／ffprobe")
class Files(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.video = os.path.join(cls.tmp.name, "ref.mp4")
        # 0–2 秒測試圖、2 秒硬切到色條、再 2 秒後硬切到另一張圖
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x203040:s=320x180:r=30:d=2",
                        "-f", "lavfi", "-i", "smptebars=s=320x180:r=30:d=2", "-f", "lavfi", "-i", "color=c=0xe0e0d0:s=320x180:r=30:d=2",
                        "-filter_complex", "[0:v][1:v][2:v]concat=n=3:v=1:a=0[v]", "-map", "[v]", "-c:v", "libx264",
                        "-preset", "ultrafast", "-pix_fmt", "yuv420p", cls.video], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def out(self, name):
        return os.path.join(self.tmp.name, name)

    def test_it_writes_a_sheet_a_record_and_a_draft(self):
        done = call(self.video, "--from", "1", "--to", "5", "--out", self.out("a"))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        record = json.loads(Path(self.out("a"), "breakdown.json").read_text(encoding="utf-8"))
        self.assertEqual(len(record["frames"]), 40)
        self.assertEqual([round(one["from_s"], 1) for one in record["runs"]], [1.9, 3.9])
        self.assertTrue(all(one["candidates"][0] == "hard-cut" for one in record["runs"]))
        self.assertGreater(os.path.getsize(self.out("a/sheet.jpg")), 2000)
        text = Path(self.out("a"), "breakdown.md").read_text(encoding="utf-8")
        self.assertIn("## 動作（2 段）", text)
        self.assertIn("兩段之間停多久：1.90 秒", text)
        again = call(self.video, "--from", "1", "--to", "5", "--out", self.out("a"))
        self.assertEqual(again.returncode, 2)                 # 不蓋
        self.assertIn("不蓋", again.stderr)

    def test_a_cut_followed_by_an_entrance_in_a_real_file_is_listed_as_a_hard_cut(self):
        clip = self.out("cut-then-enter.mp4")                                       # 2 秒深色，硬切到淺色，同時一塊方塊從左邊滑進來
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x203040:s=320x180:r=30:d=2",
                        "-f", "lavfi", "-i", "color=c=0xd0d0c0:s=320x180:r=30:d=2", "-f", "lavfi", "-i", "color=c=0x303030:s=60x60:r=30:d=2",
                        "-filter_complex", "[1:v][2:v]overlay=x='-60+t*120':y=60[b];[0:v][b]concat=n=2:v=1:a=0[v]", "-map", "[v]",
                        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", clip], check=True)
        done = call(clip, "--from", "1", "--to", "3.5", "--fps", "15", "--out", self.out("cut"))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        runs = json.loads(Path(self.out("cut"), "breakdown.json").read_text(encoding="utf-8"))["runs"]
        self.assertEqual(runs[0]["candidates"][0], "hard-cut", runs)
        self.assertAlmostEqual(runs[0]["to_s"], 2.0, delta=0.08)
        self.assertGreaterEqual(len(runs), 2, runs)                                 # 後面的滑入另外一段
        self.assertNotIn("hard-cut", runs[1]["candidates"])

    def test_a_still_range_is_exit_1_and_says_so(self):
        done = call(self.video, "--from", "0.2", "--to", "1.5", "--out", self.out("still"))
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("量不到畫面變化", Path(self.out("still"), "breakdown.md").read_text(encoding="utf-8"))

    def test_links_missing_files_and_long_ranges_are_refused(self):
        link = call("https://example.com/clip.mp4", "--from", "0", "--to", "2", "--out", self.out("x"))
        self.assertEqual(link.returncode, 2)
        self.assertIn("只吃本機檔", link.stderr)
        self.assertFalse(os.path.exists(self.out("x")))
        self.assertEqual(call(self.out("nope.mp4"), "--from", "0", "--to", "2", "--out", self.out("y")).returncode, 2)
        self.assertEqual(call(self.video, "--from", "3", "--to", "2", "--out", self.out("z")).returncode, 2)
        self.assertEqual(call(self.video, "--from", "9", "--to", "12", "--out", self.out("z")).returncode, 2)
        long_ = call(self.video, "--from", "0", "--to", "6", "--fps", "30", "--out", self.out("z"))
        self.assertEqual(long_.returncode, 0, long_.stderr)     # 180 格還在上限內


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_MOTION_CRAFT_TESTS_TEST_REF_BREAKDOWN_PY_5B0A187DE1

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
  printf '%s\n' "motion-craft：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "motion-craft：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "motion-craft：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "motion-craft：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/motion-craft/SKILL.md" && echo "motion-craft installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
