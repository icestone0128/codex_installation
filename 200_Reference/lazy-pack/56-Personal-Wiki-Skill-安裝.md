# 56-Personal Wiki Skill 安裝

> 2026-10-17 建立。依外部教材描述的「個人 Wiki」能力，以自己的話重寫成三 Agent 共用的 `personal-wiki`；
> 預設放進使用者的 Obsidian vault，預覽腳本自行撰寫、不含任何第三方品牌，另外支援只輸出公開條目的版本。

## 這個 Item 解決什麼

想讓 Agent 更了解「你是誰、為什麼這樣選」，又希望內容攤開來自己看得到、改得動。

本 Item 安裝 `personal-wiki`：把 2～3 份個人素材（文章、貼文、逐字稿、筆記、日記）整理成第三人稱的 Markdown 百科，每篇標明 `public` 或 `private`，公開條目附行內引用，並產生離線可開的本機預覽。分工：**Agent 負責讀、分類、連結與維護；你決定收什麼、什麼能公開、哪些判斷代表自己。**

## 這個 Item 不解決什麼

| 需求 | 用哪個 |
| :-- | :-- |
| 讓 AI 學你的寫作語氣 | Item 44 `personal-style-loop` |
| 整理研究資料或外部知識 | Item 05 `secondbrain-research-digest` |
| 給 Agent 的協作偏好與長期記憶 | Item 09 助手資料層 |
| 部署成公開網站 | 不在本 skill；要另外同意並走部署流程 |

## 前置條件

- 已完成 README 設定表，知道 `{{SYNC_ROOT}}` 位置。
- Python 3（預覽腳本只用標準函式庫）。
- 選配但推薦：Obsidian vault（Item 04／05），Wiki 放在 vault 裡 `[[連結]]` 直接能用。

## 安裝方式

複製文末「內建 Skill 完整安裝內容」的整段腳本執行。package 只寫入共用主版本，Item 16 與 chezmoi 負責三個 Agent 的原生入口。

## 安裝後的第一次試跑

1. 對 Agent 說「幫我做個人 Wiki」。它應該先問三件事：哪 2～3 份素材、Wiki 放哪裡、每份素材是否公開。
2. 它先交「盤點報告」（素材、分類、建議的第一批條目、排除與待確認），**你確認前不寫任何條目**。
3. 確認後它建立 `INDEX.md`、`_sources.md`、`_pending.md`、`entries/`，再產生預覽：

   ```bash
   python3 "{{SYNC_ROOT}}/skills/personal-wiki/scripts/build_preview.py" "<Wiki 根目錄>"
   python3 "{{SYNC_ROOT}}/skills/personal-wiki/scripts/build_preview.py" "<Wiki 根目錄>" --public-only
   ```

## 驗證

- 混合或不確定來源的條目是 `private`；沒有任何條目被自動改成 `public`。
- 公開條目的關鍵日期、數字、引文與決定都有行內引用。
- `preview.html` 頂端標明含私人條目；`preview-public.html` 只含公開條目，連到私人條目的連結變成純文字。
- `--public-only` 遇到下列任一情況會拒絕產生（結束碼 1）：沒有 `_sources.md`、公開條目沒寫 `source_ids`、引用了沒登錄的 ID、引用的來源「已公開？」欄不是單純的「是」。

## 踩坑修正

- **`_sources.md` 欄位順序要照「ID｜位置｜已公開？｜公開網址」**，第三欄只有單純的「是」才算公開，「否（日記）」或空白都算私人。
- **`preview.html` 不能上傳**：它包含私人條目。要分享只用 `--public-only` 的版本，而且上傳前仍要逐篇看過。
- **Wiki 放在 Obsidian vault 時，改既有條目前先備份**。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`personal-wiki`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- personal-wiki ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "personal-wiki：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "personal-wiki：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/personal-wiki"
lazypack_backup=""
lazypack_shipped='SKILL.md
agents/openai.yaml
references/entry-format.md
references/intake-and-upkeep.md
scripts/build_preview.py
tests/test_build_preview.py'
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
    printf '%s\n' "personal-wiki：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/personal-wiki.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "personal-wiki：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/personal-wiki.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "personal-wiki：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "personal-wiki：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "personal-wiki：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/personal-wiki"
# personal-wiki/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/personal-wiki/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/personal-wiki/SKILL.md" <<'AGENT_LAZYPACK_PERSONAL_WIKI_SKILL_MD_0E95F5A366'
---
name: personal-wiki
description: "觸發：做個人 Wiki、把素材整理成百科、更新／健檢 Wiki、讓 AI 更認識我。輸出第三人稱條目與本機預覽。"
metadata:
  short-description: 把個人素材整理成有公開／私人標記的第三人稱 Wiki
  version: "0.2.6"
  last-updated: "2027-01-02"
---

# 個人 Wiki（personal-wiki）

把散在文章、貼文、逐字稿、筆記與日記裡的自己，整理成一座看得見、改得動、帶得走的 Markdown 百科。

分工只有一條：**Agent 負責讀、分類、交叉連結與維護；使用者決定收什麼、什麼能公開、哪些判斷代表自己。**

第一次只做一個小版本：2～3 份素材、3～6 篇條目。先能用，再擴大；不要第一次就掃整顆硬碟或整個雲端硬碟。

## 個人風格優先序

- 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
- 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。
- 條目的標題與內文，中文和英文、數字之間留一個半形空白（「2019 年加入」「用 Obsidian 寫筆記」），全形標點旁邊不留；引用素材的原話、檔名、網址與 `[[連結]]` 指到的檔名照原樣。

## 何時使用

- 想讓 Agent 更了解「我是誰、為什麼這樣選」，又希望內容攤開來自己看得到、改得動。
- 手上有幾篇代表性的文章、訪談逐字稿或筆記，想整理成條目並互相連結。
- 已經有 Wiki，要收進新素材、問問題、例行維護或健檢。

## 何時不要用

- 要 Agent 學你的寫作語氣：用 `personal-style-loop`。兩者怎麼分工、寫稿時怎麼從 Wiki 拿事實，見那個技能的〈和個人 Wiki 的分工〉。
- 整理研究資料或外部知識：用 `secondbrain-research-digest` 或筆記庫流程。
- 要給 Agent 的協作偏好或長期記憶：寫進助手資料層（`arry-assistant` 的 `MEMORY.md` 與記憶分層），Wiki 不取代它。
- 要把 Wiki 部署成公開網站：本 skill 只產生本機檔案，部署交給部署流程，而且要使用者另外同意。

## 必要輸入

- **2～3 份素材**：檔案或資料夾位置、貼上的內容，已公開的附上公開網址。只讀使用者明確指定的位置。素材是自己在社群平台上的舊貼文時，先用平台的官方匯出拿回來再挑，設定見 `{{SYNC_ROOT}}/knowledge/facebook-post-scraping.md`〈先試官方匯出〉；匯出檔不整包當素材。
- **素材有輕重**：本人寫的長文當骨幹，短貼文同主題成群才用，收藏與剪藏只算興趣訊號，對話紀錄最挑。對照表見 `references/intake-and-upkeep.md`〈素材的輕重〉。
- **Wiki 放哪裡**：有 Obsidian vault 時推薦放在 vault 裡的 `個人Wiki/`，`[[連結]]` 直接能用；沒有 vault 就放目前專案的 `200_Reference/personal-wiki/`。先問，不要自己決定。
- **每份素材是否公開**：一般人不用登入就讀得到才算公開。會員或付費內容、私人社群、Email、私訊、會議紀錄、日記一律算未公開。

## 檔案結構

```text
<Wiki 根目錄>/
├── INDEX.md              # 入口：開頭是設定、先讀這幾篇、最近更新，再依分類列出標題、公開與否、一句話摘要
├── _sources.md           # 來源登錄（ID｜位置｜已公開？｜公開網址），永遠視為私人
├── _pending.md           # 等使用者裁決的事：新條目、改寫、改公開、矛盾
├── entries/<分類>/<條目>.md
├── preview.html          # 本機預覽，含私人條目，不能上傳
└── preview-public.html   # 選配：只含公開條目
```

分類從素材裡長出來，不要先複製一整套龐大的目錄。這座 Wiki 自己的決定（分類怎麼定、自動維護有沒有同意過與日期、健檢的門檻）記在 `INDEX.md` 開頭的〈這座 Wiki 的設定〉，不另開設定檔或紀錄檔；格式見 `references/entry-format.md`〈`INDEX.md` 的格式〉。

## 使用方式

| 使用者說 | 做什麼 |
| :-- | :-- |
| 建立個人 Wiki | 問素材與位置 → 交盤點報告 → 等確認 → 才寫入 |
| 把這些新素材收進 Wiki | 先交增量盤點（會新增或更新哪些條目），確認後才寫。一次收一類；改既有條目前先重讀、新內容織進對的段落；收完回答三問。見 `references/intake-and-upkeep.md` |
| 更正一件事實（「不是那一年」「名字寫錯了」） | 先搜出整座 Wiki 帶到這件事的每一處列給本人看，確認後才改，並登一筆「本人口述」來源。見 `references/intake-and-upkeep.md`〈本人口頭更正〉 |
| 用 Wiki 回答某個問題 | 只讀 `INDEX.md` 與相關條目；資料不夠就說不知道，不去翻原始私人素材補猜。回答是跨條目的整理時，問一句要不要列進 `_pending.md` 當候選條目，不自動寫 |
| 新對話先認識我／幫我寫自介、簡歷、提案裡的個人介紹 | 讀 `INDEX.md`，先讀它〈先讀這幾篇〉列的條目，再挑和這次工作有關的幾篇，不整座讀完；寫給別人看的內容只用 `public` 條目，要用到私人條目的事實先問 |
| 把 Wiki 給合作對象看 | 只給公開版預覽（見〈預覽〉），逐篇確認過才交出去 |
| 例行維護 | 依〈維護分級〉處理，需要確認的列進 `_pending.md` |
| Wiki 健檢 | 只產出檢查報告，見 `references/entry-format.md`〈健檢清單〉。Wiki 放在 Obsidian vault 時，每週知識重整（`obsidian-weekly-knowledge-refresh-secondbrain`）會順帶跑一次，結果寫進那一週的週報，同樣只報告不改條目 |
| Wiki 狀態 | 回報條目數、公開／私人、分類分布、有行內引用的公開條目數、孤兒與斷鏈、待確認數、最近一次預覽（`preview.html` 的修改時間，沒有就寫「尚未產生」），附檔名與數字；最後給 1～3 個建議下一步（例如先清 `_pending.md`、補哪類素材、重建預覽） |
| 打開 Wiki | 重建預覽並用本機瀏覽器打開 |

## 第一次建立

1. **先問**：要拿哪 2～3 份素材、Wiki 放哪裡、每份是否公開。使用者只說「資料都在某個硬碟」時，請他縮小到 2～3 份代表作，不要自己全碟掃描。
2. **先交盤點報告，不寫條目**：在對話裡列出每份素材（ID、名稱、是否公開、公開網址、建議用途、預設公開與否）、看到的分類與判斷依據、建議的第一批條目（每篇用哪些來源、為什麼值得獨立成篇），以及排除或待確認的內容（重複、臨時公告、資料不足、牽涉第三人隱私）。素材互相矛盾時列進待確認，不要自己挑一個版本。素材裡有圖時先讀文字，再只看帶資訊的那幾張。
3. **收到確認才寫**：建立上面的結構與條目，再跑預覽。`INDEX.md` 開頭寫好〈這座 Wiki 的設定〉：問一次「〈維護分級〉左欄那些小修，以後要不要不先問就做」，把答案與日期寫進去；沒回答就寫「否」。〈先讀這幾篇〉請本人指定，還沒指定就照實寫。
4. **讓其他技能找得到它**：建好後向使用者提議兩處登記，他同意才寫（都是改既有檔，照全域規則先備份）：`{{SYNC_ROOT}}/knowledge/個人資產索引.md` 加一列（Wiki 位置、哪些技能可以讀、私人條目不外送）；Wiki 在 Obsidian vault 裡而且不是放在 `個人Wiki/` 時，位置寫進 vault 的 `AGENTS.md`，每週知識重整才找得到。沒登記就在交付時寫明「其他技能還不知道這座 Wiki」。

## 公開與私人

| 情況 | `visibility` |
| :-- | :-- |
| 條目的實質內容全部來自使用者已公開、一般人可直接讀到的來源，且關鍵主張有公開網址 | `public` |
| 任何實質內容來自日記、私訊、Email、內部文件、會員或付費內容、私人社群，或沒有公開網址的來源 | `private` |
| 同一篇混用兩種來源 | `private` |

- 題材敏感不代表不能公開；題材普通也不代表能公開。看的是**來源**是否已公開。
- **絕不自動把 `private` 改成 `public`**。想公開混合來源的條目，另寫一版只引用公開來源的內容，列出刪改差異，逐篇等使用者確認。
- 私人來源只在 frontmatter 用 `_sources.md` 的 ID 指向，不在正文寫出本機路徑，也不捏造網址。

條目格式、常見類型與各類的段落順序、時間軸與數字速查、別名、`INDEX.md` 的格式、第三人稱百科體、行內引用與健檢清單見 `references/entry-format.md`。收素材與日常維護的細則見 `references/intake-and-upkeep.md`。

## 維護分級

| 可以直接做，做完列一行 | 一定先列進 `_pending.md` 等確認 |
| :-- | :-- |
| 修斷掉或漏掉的 `[[連結]]` | 新增、合併、拆分、刪除或改名條目 |
| 重建 `INDEX.md` 與預覽檔 | 改寫既有條目的論點、因果、人物評價或人生敘事 |
| 為公開條目補上已確認的公開網址 | 把任何條目改成 `public` |
| 修錯字、日期格式、frontmatter 欄位順序 | 使用私人素材，或寫到家人、同事、客戶等在世第三人 |
| | 新來源和舊條目互相矛盾 |

「可以直接做」只在使用者第一次設定時同意過才自動執行，否則全部先回報再寫；有沒有同意過，看 `INDEX.md`〈這座 Wiki 的設定〉的「自動維護」，那一行不存在或不是「是」就當沒同意。改任何既有條目之前先重讀那一篇的現況，新內容織進對的段落、不堆在文末。Wiki 放在 Obsidian vault 時，改既有檔案前先備份（全域規則的 B 級）。每次只收能讓條目多一個面向的內容；重複觀點、只有互動數字或臨時公告不要硬塞。

## 預覽

條目寫好後執行：

```bash
python3 scripts/build_preview.py "<Wiki 根目錄>"                 # preview.html，含私人條目
python3 scripts/build_preview.py "<Wiki 根目錄>" --public-only   # preview-public.html，只含公開條目
```

單一檔案、離線可開、深淺色都能看，沒有任何第三方品牌。完整預覽頂端會標明含私人條目。公開版把每一種指到私人條目的寫法換成「〔未公開條目〕」，顯示文字與檔名都不留：`[[…]]` 與 `![[…]]`（用檔名、路徑、標題、內文第一個大標或 `aliases` 別名都算）、Markdown 連結與圖片（帶 `"提示文字"`、用角括號、參考式 `[字][代號]` 都算）、`<路徑>`，以及直接寫成文字或程式碼的條目檔路徑；草稿資料夾（`_`、`.` 開頭）裡的檔比照辦理。其他指到 Wiki 資料夾內檔案的相對連結只留顯示文字，`%%註解%%` 與 `<!-- 註解 -->` 不印。寫檔前還會把整頁再搜一次，仍有私人條目的檔名或路徑就以 1 結束、不產生檔案（`STOP`）。同一篇的 `visibility` 寫了兩次時，每一行都是 `public` 才算公開。腳本不會改的只有一種：公開條目的內文自己用一般文字寫出私人條目的標題或別名（「我和某某去爬山」），那是作者寫的句子，照印並在終端機印 `WARN` 指出是哪一篇、哪個詞，交付前逐條看過。此外遇到下列任一情況就拒絕產生：沒有 `_sources.md`；某篇公開條目沒寫 `source_ids`；引用了 `_sources.md` 沒登錄的 ID；引用的來源在「已公開？」欄不是單純的「是」（例如「否（日記）」「部分」或空白都算私人；同一個 ID 登錄了兩列而答案不一樣時當成私人，腳本會印出是哪個 ID）。交付時說清楚哪個檔案不能上傳。

兩個版本共同的處理：條目文字先跳脫（含引號）才變成網頁，條目裡寫的 HTML 會照字面顯示；連結只有 `http`、`https`、`mailto` 與 Wiki 內的相對連結可以點，往 Wiki 資料夾外面指的相對路徑（`../../../../…`、`/` 開頭）改成純文字，其他協定（例如 `javascript:`、`data:`）改成純文字；圖片不載入，只留成一個連結。`entries/` 底下任何一段以 `_` 或 `.` 開頭的路徑（草稿資料夾、工具資料夾）不收進預覽，腳本會印出略過幾個檔。不同資料夾有同名檔時，後面那篇的頁內位置會帶上資料夾名，`[[檔名]]` 連到第一篇，要連另一篇就寫 `[[資料夾/檔名]]`。兩版都帶「不被搜尋引擎收錄」的標記，它只對守規矩的爬蟲有用，不算保護：不是給所有人看的版本照 `security-review-checklist.md`〈9.1 部署前自查（每次部署都做）〉加登入或密碼。頁尾分列公開與私人篇數（公開版只寫公開篇數）。測試在 `tests/test_build_preview.py`。

公開版要交給別人或放上網之前，條目裡的截圖、照片與附件逐張看過：有別人的姓名、帳號、信箱、頭像、訂單編號或內部網址就換成示範資料重截或遮掉，回報寫看了幾張。主版本是 `{{SYNC_ROOT}}/knowledge/security-review-checklist.md`〈9.2 公開頁的資料最小化〉，整節一起照做；`build_preview.py` 只看來源登錄，不看圖片內容。

## 停止條件

- 素材少於 2 份，或使用者想用一句話描述自己代替素材：說明做不出可信的條目，請他補素材。
- 素材含他人個資、客戶資料或未公開的金額與合約：先去識別化（`deid`），或排除那部分。
- 要判斷某段話是不是使用者真正的立場：停下來問他，不替他宣告。
- 要把任何條目改成公開、對外分享或部署：逐篇等使用者確認。
- 原始素材只讀：不修改、不搬移、不改名、不刪除使用者提供的素材檔；需要整理素材本身時停下來，請使用者自己處理或另外明確同意。

## 驗收標準

- 一開始有問素材在哪、放哪裡、是否公開，且只讀了指定的素材；讀之前先記下每份素材檔的修改時間（或雜湊值），交付前用來比對。
- 原始素材沒有被修改、搬移或刪除（交付前比對素材檔的修改時間或雜湊值與開始時相同）。
- 先交盤點報告，收到確認後才寫條目。
- 每篇都有 `visibility`，混合或不確定的來源是 `private`。
- 來源裡只說「目前」「先這樣」的想法，條目寫的是帶日期的當時想法，沒有寫成原則。
- 條目是第三人稱百科體；公開條目的關鍵日期、數字、引文與決定都有行內引用。
- 私人內容沒有出現在公開條目、`INDEX.md` 的公開摘要或預覽公開版裡；公開版裡的圖片逐張看過，沒有別人的個資。
- `INDEX.md`、`_sources.md`、`_pending.md`、`preview.html` 都存在，預覽能在本機打開；`INDEX.md` 開頭有〈這座 Wiki 的設定〉，「自動維護」寫的是本人回答過的答案。
- 收新素材的回報裡有收完一批的三問；沒有不先問就做的維護，除非設定寫了「是」。
- 沒有部署、推送，也沒有把私人條目送到外部服務。

## 三 Agent 執行

- 共用步驟：同一套檔案結構與 `scripts/build_preview.py`，三個 Agent 讀寫的是同一個資料夾。
- Codex adapter：`$personal-wiki`；Wiki 放在 vault 時，確認沙盒的可寫路徑包含 vault。
- Claude adapter：`/personal-wiki` 或自然語言觸發；有內建瀏覽器時用它開預覽。
- AntiGravity adapter：自然語言觸發；用內建瀏覽器或系統瀏覽器開預覽。
- Fallback：不能跑 Python 時照樣寫 Markdown 條目，跳過預覽並在回報中寫明；Obsidian 本身就能閱讀這些條目。
- 驗證：三個 Agent 產生的條目都符合 `references/entry-format.md`，預覽檔數量與 `INDEX.md` 一致。
AGENT_LAZYPACK_PERSONAL_WIKI_SKILL_MD_0E95F5A366

# personal-wiki/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/personal-wiki/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/personal-wiki/agents/openai.yaml" <<'AGENT_LAZYPACK_PERSONAL_WIKI_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "個人 Wiki"
  short_description: "把 2～3 份個人素材整理成有公開／私人標記的第三人稱 Wiki"
  default_prompt: "Use $personal-wiki to turn two or three of my source materials into a small personal wiki with public/private labels and a local preview."
AGENT_LAZYPACK_PERSONAL_WIKI_AGENTS_OPENAI_YAML_DEB9755D27

# personal-wiki/references/entry-format.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/personal-wiki/references/entry-format.md")"
cat > "{{SYNC_ROOT}}/skills/personal-wiki/references/entry-format.md" <<'AGENT_LAZYPACK_PERSONAL_WIKI_REFERENCES_ENTRY_FORMAT_MD_1C9BEF808F'
# 條目格式與寫法

## Frontmatter

```markdown
---
title: 條目標題
type: decision        # 見下面〈常見類型〉
aliases:              # 選填：別的叫法，讓不同說法都找得到這一篇
  - 另一個叫法
visibility: public    # public 或 private，沒寫一律當 private
source_ids:
  - src-001
created: YYYY-MM-DD
updated: YYYY-MM-DD
---

# 條目標題

第一段直接說這件事在這個人的生活或工作裡扮演什麼角色。

## 依主題下的小標

依意義與因果整理，不照素材日期逐則抄。真正相關的概念用 [[其他條目]] 連起來。

[^label]: [讀得懂的來源名稱](https://example.com)；這個來源支持哪個關鍵事實。
```

`_sources.md` 用表格登錄來源，欄位依序是「ID｜位置或名稱｜已公開？｜公開網址」。預覽腳本只把第三欄寫成單純「是」（或 yes、public、公開）的來源當成公開，其他寫法一律當私人；ID 外面的反引號會自動去掉。`source_ids` 可以寫成 YAML 清單、`[src-001, src-002]` 或單一值。

`aliases` 是 Obsidian 原生認得的屬性（官方說明 2026-12-30 讀）：值要寫成 YAML 清單；在 Obsidian 裡打別名會跳出這一篇，選了之後連結寫成 `[[條目標題|別名]]`，反向連結面板也找得到還沒連上的別名。欄位名用複數；單數的 `alias` 已被 Obsidian 停用，不要用。預覽腳本不讀這一欄，連結仍然以條目標題為目標。

## 常見類型（參考，不預先建）

`type` 從素材裡長出來，用到才建；下面是常用的幾種與建議的段落順序，不是要填滿的清單。其中「兩難」與「行為模式」最能讓 Agent 理解本人怎麼選，素材裡有就優先收。

| `type` | 是什麼 | 建議段落（依序） |
| :-- | :-- | :-- |
| `person` | 對本人重要的人 | 怎麼認識；依關係的階段分段；現在的關係 |
| `project` | 做過或正在做的事 | 為什麼開始；做了什麼；結果；留下什麼 |
| `decision` | 一次選擇 | 處境；當時的選項；理由；選了什麼；後來 |
| `belief` | 一個主張 | 主張；怎麼形成；在哪裡成立；在哪裡失靈 |
| `habit` | 固定的做法 | 做什麼；什麼時候開始；為什麼留著 |
| `turning-point` | 一次轉折 | 之前；發生什麼；之後不一樣的地方 |
| `era` | 一段有頭有尾的時期 | 起訖與背景；主要在做什麼；怎麼結束 |
| `transition` | 兩個時期中間的過渡 | 離開什麼；中間怎麼過；走到哪裡 |
| `setback` | 一次失敗或打擊 | 發生什麼；當時怎麼處理；留下什麼 |
| `dilemma` | 還沒選邊的兩難 | 兩邊各是什麼；各自的理由與出處；目前怎麼處理（標日期） |
| `pattern` | 反覆出現的反應 | 什麼會觸發；怎麼循環；試過怎麼打破 |
| `identity` | 自稱或被稱的身分 | 什麼時候開始用；對他代表什麼；連到哪些條目 |
| `influence` | 影響他的人、書或事件 | 影響了哪個想法或決定（連到條目）；不介紹那個來源本身 |
| `timeline` | 時間軸，全站只有一篇 | 見〈時間軸與數字速查〉 |
| `facts` | 對外數字速查，全站只有一篇 | 見〈時間軸與數字速查〉 |

**介紹一件作品的 `project` 條目**（做完、拿得出來給人看的成品）多注意四件事，寫法仍是第三人稱、每句有出處：

- 標題用別人會拿來找的說法（作品是什麼、給誰用），不用內部代號或檔名。
- 「做了什麼」寫前後的差別：原本怎麼做、花多久或卡在哪，做完之後變成怎樣；素材裡有數字才寫數字。
- 「結果」之前加一段關鍵決定：兩三個當時可以走別條路的地方、選了什麼、為什麼（夠完整的另外開 `decision` 條目再連過來）。
- 成品在哪裡、現在還在不在用，各寫一句；連結只放本人確認可以公開的。

## 時間軸與數字速查

兩種特別的條目，各只有一篇，都是選配：

- **時間軸（`type: timeline`）**：全站唯一照年份排的地方。每個節點只放日期、一句話、連到主題條目的 `[[連結]]`，不寫細節。有了它，其他條目就不必為了交代先後寫成流水帳。
- **對外數字速查（`type: facts`）**：會被拿去引用的數字（訂閱數、場次、年資、作品數）集中在這一篇，每個數字附出處與「截至哪一天」。其他條目要用這些數字時連過來，不各寫一份；數字更新時只改這一篇。

兩篇的公開與否照一般規則判斷：只要有一個節點或數字來自私人來源，整篇就是 `private`；要公開就另做一版只含公開來源的。

## `INDEX.md` 的格式

`INDEX.md` 開頭固定三段，之後才是依分類的條目清單。

```markdown
## 這座 Wiki 的設定

- 分類怎麼定：<一兩句，例如「依人生階段與工作主題分，不依素材來源分」>
- 自動維護：否
- 未再確認門檻：6 個月
- 過長門檻：正文 150 行
- 設定最後確認：YYYY-MM-DD

## 先讀這幾篇

- [[條目標題]]：為什麼先讀它（一句）

## 最近更新

- YYYY-MM-DD [[條目標題]]
```

- **這座 Wiki 的設定**：這是唯一記這些決定的地方，不另開設定檔。
  - 「自動維護」寫「是（YYYY-MM-DD 同意；範圍：…）」或「否」。寫「是」才可以不先問就做〈維護分級〉左欄的事；範圍可以只限其中幾項。這一段不存在、這一行空白或看不懂，一律當「否」。
  - 「未再確認門檻」是健檢「很久沒有新來源」那一項用的月數；「過長門檻」是健檢「太長」那一項用的行數。沒寫就用上面的預設值。
  - 這一段只在本人說了才改，改完更新「設定最後確認」。既有的 Wiki 還沒有這一段時，下次動到 `INDEX.md` 前向本人提議補上（改既有檔，照〈維護分級〉備份）。
- **先讀這幾篇**：三到五篇，由本人指定；新對話要快速認識本人時先讀這幾篇。本人還沒指定就寫「（尚未指定）」，可以提議人選，不替他決定。
- **最近更新**：最近改過的三篇與日期，重建 `INDEX.md` 時依各條目的 `updated` 重排。

分類清單每列的格式是「`[[條目標題]]`｜公開或私人｜一句話摘要」；條目有別名時，摘要後面接「又稱：甲、乙」，只看 `INDEX.md` 的人才找得到。公開版預覽不含私人條目的標題與摘要，這一點不變。

## 第三人稱百科體

- 用姓名、稱謂或「他／她／對方」，不用「我」。
- 語氣中立、可查證：先寫事實，再寫有出處的本人說法，不替當事人揣測動機。
- 一句只放一個主張。用日期、選項和行動取代「傳奇」「顛覆」「深刻」「非常成功」這類空話。
- 依主題分段，不要預設寫成「三月發生什麼、四月發生什麼」。
- 每篇直接引用最多兩句，讓引文承擔情緒，正文維持百科語氣。
- 回答的是「這件事對這個人代表什麼」，不是介紹那個外部人事物的一般知識。
- 寫不出至少三句有意義的內容，就先放進 `_pending.md`，不要做空殼頁。
- **暫時的想法標日期，不寫成定論。** 來源裡用「目前」「先」「暫時」「也許」「這陣子」「試試看」講的事，條目寫成「2026 年 3 月時，他打算先……」並掛那份來源，不寫成「他的原則是……」「他一向……」。同一件事在不同時間有不同說法時，照時間各寫一句，不挑一個當結論；要判定哪個才是現在的立場，放進 `_pending.md` 問本人。

## 行內引用

公開條目在三種地方掛註腳：

1. 關鍵日期、金額、比例等硬資訊。
2. 第一手的直接引文。
3. 重大決定、轉折或因果主張。

通常每篇 1～4 條。同一來源在支持某段主張時掛一次就好，不要每句都掛，也不要只在 frontmatter 列一串來源，讓讀者看不出哪個來源撐哪句話。私人條目沒有公開網址時，只在 frontmatter 留 `source_ids`。

## 健檢清單

健檢只產出報告，分成「可以直接修」與「要你決定」兩區，套用前照〈維護分級〉處理。至少看：

- 第一人稱、宣傳口吻、空泛形容詞與流水帳結構。
- 公開條目有沒有混進私人來源 ID、本機路徑或未公開細節。
- 關鍵日期、數字、引文有沒有行內來源。
- 斷掉的 `[[連結]]`、沒有任何條目連進來的孤兒條目、重複的條目。
- 漏掉的連結：正文提到另一篇條目的標題或別名，卻沒有連過去。逐篇拿全部標題與別名比對，列出檔名與那個詞。
- 被好幾篇提到、卻沒有自己條目的人事物：依被提到的篇數排成候選表（兩篇以上才列），通用的工具名與地名不算。結果放「要你決定」。
- 可數的長短：正文不到三句的空殼；正文超過「過長門檻」的（門檻見 `INDEX.md`〈這座 Wiki 的設定〉，預設 150 行）；直接引文超過兩句的。各列檔名與數到的數字。
- 同一件事在不同條目裡是否互相矛盾。先比數字與日期（同一個訂閱數、年份、場次在兩篇寫得不一樣），再比說法；有數字速查條目時以它為準列出不一致的地方。
- 過期：條目內容和較新的素材或其他條目對不上，或 `updated` 日期、正文裡的「目前」「今年」等時間說法已經明顯過舊；列出檔名與對不上的較新來源，交給使用者決定要不要改寫。
- 很久沒有新來源：條目裡講現況的關鍵主張（現在在做什麼、目前的立場、習慣），撐它的來源都早於半年前、之後也沒有新素材提到，就列成「未再確認」並寫最後一份來源的日期。半年是預設，使用者可以改，改的值記在 `INDEX.md`〈這座 Wiki 的設定〉的「未再確認門檻」；講過去事件的條目不算。
- 把暫時的想法寫成了定論：抽查用「原則是」「一向」「總是」「堅持」下結論的句子，回頭看它的來源是不是只說了「目前」「先這樣」；是的話列出來，建議照〈第三人稱百科體〉最後一條改寫。
- 找不找得到：挑 5～10 個使用者真的會問的問題（從他最近問過的、或條目標題反推），只靠 `INDEX.md` 的標題與一句話摘要去找該讀哪一篇。找不到、或要翻三篇以上才找到的，列出問題與實際答案所在的條目，建議補別名（frontmatter 的 `aliases` 與 `INDEX.md` 的「又稱」）、改摘要或調整分類。有收錄不等於找得到。
- `INDEX.md` 有沒有漏列條目；開頭三段（設定、先讀這幾篇、最近更新）在不在，〈最近更新〉和各條目的 `updated` 對不對得上。

不要寫「內容品質良好」這種無法驗證的結論，一律附檔名與數量。
AGENT_LAZYPACK_PERSONAL_WIKI_REFERENCES_ENTRY_FORMAT_MD_1C9BEF808F

# personal-wiki/references/intake-and-upkeep.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/personal-wiki/references/intake-and-upkeep.md")"
cat > "{{SYNC_ROOT}}/skills/personal-wiki/references/intake-and-upkeep.md" <<'AGENT_LAZYPACK_PERSONAL_WIKI_REFERENCES_INTAKE_AND_UPKEEP_MD_5604B87F10'
# 收素材與日常維護的細則

`personal-wiki` 的參考檔。收新素材、改既有條目、本人口頭更正、回答後想留存時讀。條目長什麼樣、`INDEX.md` 怎麼寫、健檢看什麼，在 `entry-format.md`。

## 素材的輕重

素材不是每一則都一樣重。盤點報告的「建議用途」照這張表寫：

| 素材 | 怎麼用 |
| :-- | :-- |
| 本人寫的長文、講稿、完整訪談 | 當骨幹：條目的主張與因果從這裡來 |
| 本人的短貼文、短筆記 | 同一主題有好幾則才用；單獨一則不撐一篇條目 |
| 收藏、剪藏、轉貼的別人內容 | 只算「他對什麼有興趣」的訊號；不為單一則建條目，也不把別人的觀點寫成他的 |
| 對話紀錄、訊息 | 最挑：只收反覆出現的，或明顯重要的那幾次；一律算私人來源 |

Obsidian vault 裡的 `Clippings/` 屬於第三列。

素材裡有圖（截圖、照片、手寫筆記）時，先讀文字，再只看帶資訊的那幾張；圖裡讀到的內容照樣登記來源，圖裡有別人的個資就照〈停止條件〉處理。

## 一次收一類

一次只收一類素材（例如先收長文，下一次才收貼文）。收完先跑一次健檢，看過報告再收下一類；不要幾類一起倒進來。

## 改既有條目之前

- **先重讀那一篇的現況**，不拿先前讀過的內容直接改。每週知識重整或另一個 Agent 可能剛讀寫過同一個資料夾，重讀才不會蓋掉別人剛寫的。
- **新內容織進對的段落**，不加在文末。文末一直長出「補充」「更新」小節，就是在堆。
- 同一個子題在一篇裡寫到第三段，就該提議拆成獨立條目；拆分仍然先列進 `_pending.md`。

## 收完一批的三問

每收完一批，交付前回答三題，寫進回報：

1. 這一批有沒有長出新條目？一篇都沒有，多半是一直往既有的大條目塞。
2. 改得最多的三篇，整篇重讀一次：還是一篇講一件事嗎？
3. 有沒有變得太長、該拆的？有沒有建了卻寫不滿三句的空殼？

第 3 題的結果列進 `_pending.md`，不自己拆、不自己刪。

## 本人口頭更正

本人在對話裡更正一件事實（在哪裡認識、哪一年、名字怎麼寫）時：

1. 先搜出整座 Wiki 帶到這件事的每一處（條目正文、`INDEX.md` 的摘要、時間軸與數字速查），列給本人看。
2. 本人確認後才改，改之前照〈維護分級〉備份。
3. 在 `_sources.md` 登一筆「本人口述（YYYY-MM-DD）」，「已公開？」欄寫否。只靠這筆來源撐的內容算私人。
4. 更正的是看法或人生敘事而不是事實時，不當成更正處理：照〈維護分級〉右欄，先列進 `_pending.md`。

## 回答過的好答案可以列為候選

用 Wiki 回答問題時仍然只讀不寫。回答如果是跨好幾篇條目整理出來的比較或分析，結尾問一句要不要把它列進 `_pending.md` 當候選條目；本人說要才列，列的是候選，不直接寫成條目。

## 操作紀錄放哪裡

不另開紀錄檔。要知道最近動過什麼，看 `INDEX.md` 的〈最近更新〉、各條目的 `updated`，以及 `_sources.md` 新登的來源；待處理的事在 `_pending.md`。
AGENT_LAZYPACK_PERSONAL_WIKI_REFERENCES_INTAKE_AND_UPKEEP_MD_5604B87F10

# personal-wiki/scripts/build_preview.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/personal-wiki/scripts/build_preview.py")"
cat > "{{SYNC_ROOT}}/skills/personal-wiki/scripts/build_preview.py" <<'AGENT_LAZYPACK_PERSONAL_WIKI_SCRIPTS_BUILD_PREVIEW_PY_66737A9965'
#!/usr/bin/env python3
"""Build a single-file HTML preview of a personal wiki.

Reads <wiki>/entries/**/*.md (frontmatter: title, type, visibility, source_ids, updated),
renders a small Markdown subset (headings, paragraphs, lists, quotes, bold, italic, code,
links, [[wikilinks]], [^footnotes]) and writes one offline HTML file with an index by
category, a filter box and light/dark themes. No network, no third-party branding.

  build_preview.py <wiki-root>                 -> <wiki-root>/preview.html (public + private)
  build_preview.py <wiki-root> --public-only   -> <wiki-root>/preview-public.html (public only)

Entry text is escaped (quotes included) before it becomes HTML, so nothing in an entry can
add markup or attributes. Links stay clickable only for http, https, mailto and links inside
the wiki; any other scheme is printed as plain text. Images are shown as a link, never loaded.
Files under a path part starting with "_" or "." (drafts, tool folders) are left out. Both
outputs carry a robots noindex tag, which keeps honest crawlers away and protects nothing.

The full preview shows private entries and carries a banner saying so; never upload it.
The public-only file drops every entry whose visibility is not exactly "public" (a
visibility key written more than once counts as public only when every line says so) and
replaces every reference to a dropped entry with a neutral placeholder that shows neither
the label nor the file name: [[wikilinks]] and ![[embeds]] by file name, path, title, H1 or
alias, Markdown links and images (with a "title", in <angle brackets>, reference-style),
<autolinks>, and the file's path written as plain words or code. Drafts and other skipped
files are treated the same way. Any other link to a file path is printed as its label only;
%%comments%% and <!-- comments --> are left out. Before writing, the finished page is
searched once more for the file name and path of every dropped entry, and the build stops
(exit 1, nothing written) if one is still there. A dropped entry's title or alias written
as ordinary words in a public entry is the author's own sentence: it is kept and reported
as a WARN on stderr, to be read before sharing. It also refuses to build when _sources.md
is missing, or when any public entry has no source_ids, cites an ID that _sources.md does
not list, or cites an ID whose "public?" column is anything but a plain yes. An ID listed
on more than one row is public only when every row says yes; the conflict is printed.
Two entries with the same file name in different folders get different page anchors.
source_ids may be a YAML list, an inline [a, b] list, a single value or comma-separated.
Standard library only; Python 3.9 compatible.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import re
import sys
import urllib.parse
from pathlib import Path

FRONT = re.compile(r"\A---\s*\n(.*?)\n---\s*\n?", re.S)
WIKI = re.compile(r"(!?)\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|([^\]]+))?\]\]")
# Runs on escaped text, so quotes and angle brackets are entities here. The address may be bare or in
# <angle brackets>; an optional "title", 'title' or (title) after it is read and never printed.
LINK = re.compile(
    r"(!?)\[([^\]]*)\]\(\s*(?:&lt;([^\n]*?)&gt;|([^\s)]+))"
    r"(?:\s+(?:&quot;[^\n]*?&quot;|&#x27;[^\n]*?&#x27;|\([^()\n]*\)))?\s*\)")
AUTOLINK = re.compile(r"&lt;([^\s&;<>]+)&gt;")
# [id]: address "title" on its own line. The address must look like one, so "[注意]: 一句話" stays text.
REFDEF = re.compile(
    r"^\s{0,3}\[([^\]\[^][^\]\[]*)\]:\s*(?:<([^<>\n]+)>|(\S+))"
    r"(?:\s+(?:\"[^\n]*\"|'[^\n]*'|\([^\n]*\)))?\s*$")
REFUSE = re.compile(r"(!?)\[([^\]\[]+)\]\[([^\]\[]*)\]")
REFSHORT = re.compile(r"(?<![\]\\!])\[([^\]\[^][^\]\[]*)\](?![\[(:])")
COMMENT = re.compile(r"%%.*?(?:%%|\Z)|<!--.*?(?:-->|\Z)", re.S)
ENTRY_SUFFIXES = (".md", ".markdown")
SCHEME = re.compile(r"^([A-Za-z][A-Za-z0-9+.-]*):")
LINK_SCHEMES = {"http", "https", "mailto"}
IMAGE_SCHEMES = {"http", "https"}
FOOTREF = re.compile(r"\[\^([^\]]+)\]")
FOOTDEF = re.compile(r"^\[\^([^\]]+)\]:\s*(.*)$")


def parse_front(text: str) -> tuple[dict, str]:
    m = FRONT.match(text)
    if not m:
        return {}, text
    meta: dict = {}
    key = None
    for line in m.group(1).splitlines():
        if re.match(r"^\s+-\s+", line) and key:
            meta.setdefault(key, [])
            if isinstance(meta[key], list):
                meta[key].append(line.split("-", 1)[1].strip().strip("\"'"))
            continue
        if ":" in line and not line.startswith(" "):
            key, value = line.split(":", 1)
            key, value = key.strip(), value.strip().strip("\"'")
            if key.lower() == "visibility":
                # Written twice (any letter case): public only when every line says public.
                key = "visibility"
                meta["visibility_lines"] = meta.get("visibility_lines", 0) + 1
                if key in meta and str(meta[key]).strip().lower() != "public":
                    key = None
                    continue
            meta[key] = value if value else []
    return meta, text[m.end():]


def name_list(value) -> list:
    """aliases as a YAML list, an inline [a, b] list, a single value or a comma list."""
    items = value if isinstance(value, list) else [value or ""]
    out = []
    for item in items:
        for part in re.split(r"[,，]", str(item).strip().strip("[]")):
            part = part.strip().strip("\"'").strip()
            if part:
                out.append(part)
    return out


def slug(name: str) -> str:
    return "e-" + re.sub(r"[^\w一-鿿-]+", "-", name.strip().lower()).strip("-")


HIDDEN = "〔未公開條目〕"
HIDDEN_TARGETS: set = set()  # lower-cased stems, paths, titles and aliases left out of a public-only build
HIDDEN_TEXT = None  # public-only build: matches a dropped entry's file name or path written as plain words
PUBLIC_BUILD = False  # set by main(); a public-only build never prints a path into the wiki folder
TAG = re.compile(r"(<[^>]*>)")


def local_target(escaped: str):
    """For a link without a scheme: (path with no .md and no query, lower-cased; its last part).

    None for #anchors, scheme links and anything that is not a path inside the wiki.
    """
    url = html.unescape(escaped).strip()
    head = re.split(r"[/?#]", url, maxsplit=1)[0]
    if not url or url.startswith(("#", "//")) or SCHEME.match(head) or ":" in head:
        return None
    path = urllib.parse.unquote(re.split(r"[?#]", url, maxsplit=1)[0]).replace("\\", "/")
    parts = [part for part in path.split("/") if part not in ("", ".", "..")]
    if not parts:
        return None
    if parts[-1].lower().endswith(ENTRY_SUFFIXES):
        parts[-1] = parts[-1].rsplit(".", 1)[0]
    return "/".join(parts).lower(), parts[-1].lower()


def leaves_the_wiki(escaped: str) -> bool:
    """Does a link without a scheme point outside the wiki folder?

    An entry sits at most two folders below the wiki root (entries/<category>/), so a path may climb
    two levels and no further; a path that starts at the disk root is outside as well.
    """
    url = urllib.parse.unquote(html.unescape(escaped).strip()).replace("\\", "/")
    head = re.split(r"[/?#]", url, maxsplit=1)[0]
    if not url or url.startswith(("#", "//")) or SCHEME.match(head) or ":" in head:
        return False
    if url.startswith("/"):
        return True
    depth = 2
    for part in re.split(r"[?#]", url, maxsplit=1)[0].split("/"):
        if part == "..":
            depth -= 1
            if depth < 0:
                return True
        elif part not in ("", "."):
            depth += 1
    return False


def verdict_for(path: str, known: dict):
    """The most specific tail of a path that names an entry: ("known", anchor), ("hidden", None) or None.

    A name that also belongs to a public entry is not hidden.
    """
    for n in range(path.count("/") + 1):
        tail = path.split("/", n)[-1]
        if tail in known:
            return "known", known[tail]
        if tail in HIDDEN_TARGETS:
            return "hidden", None
    return None


def expand_refs(text: str, refs: dict) -> str:
    """Rewrite [label][id], [id][] and a bare [id] as inline links, so one code path decides what is shown."""
    if not refs:
        return text

    def full(m):
        url = refs.get((m.group(3) or m.group(2)).strip().lower())
        return f"{m.group(1)}[{m.group(2)}](<{url}>)" if url else m.group(0)

    def short(m):
        url = refs.get(m.group(1).strip().lower())
        return f"[{m.group(1)}](<{url}>)" if url else m.group(0)

    return REFSHORT.sub(short, REFUSE.sub(full, text))


def safe_url(escaped: str, schemes: set) -> str:
    """Return an attribute-safe URL, or "" when the link must not be clickable.

    Allowed: the listed schemes and links inside the wiki (#anchor, relative paths). The caller
    checks separately that a relative path does not climb out of the wiki folder.
    Anything else (javascript:, data:, file:, //host, backslashes, control characters)
    is refused, and the caller prints the label as plain text.
    """
    url = html.unescape(escaped).strip()
    if not url or any(ord(ch) < 33 or ord(ch) == 127 for ch in url) or "\\" in url:
        return ""
    head = re.split(r"[/?#]", url, maxsplit=1)[0]
    m = SCHEME.match(head)
    if m:
        if m.group(1).lower() not in schemes:
            return ""
    elif ":" in head or url.startswith("//"):
        return ""
    return html.escape(url, quote=True)


def inline(text: str, known: dict, notes: dict) -> str:
    # quote=True: every value below may end up inside an HTML attribute.
    out = html.escape(text, quote=True)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"(?<![*\w])\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", out)

    hidden = f'<span class="dead">{HIDDEN}</span>'

    def wiki(m):
        target, label = html.unescape(m.group(2)).strip(), (m.group(3) or m.group(2)).strip()
        anchor = known.get(target.lower())
        if anchor:
            return f'<a href="#{anchor}">{label}</a>'
        if target.lower() in HIDDEN_TARGETS:
            return hidden
        # [[folder/name.md]], [[name.md]], [[./name]]: read it as a path as well.
        local = local_target(html.escape(target, quote=True))
        verdict = verdict_for(local[0], known) if local else None
        if verdict and verdict[0] == "known":
            return f'<a href="#{verdict[1]}">{label}</a>'
        if verdict:
            return hidden
        if PUBLIC_BUILD and not m.group(3) and ("/" in target or target.lower().endswith(ENTRY_SUFFIXES)):
            return hidden  # a path into the wiki folder with no label of its own: do not print the path
        return f'<span class="dead" title="還沒有這個條目">{label}</span>'

    out = WIKI.sub(wiki, out)

    def link(m):
        image, label = bool(m.group(1)), m.group(2).strip()
        address = m.group(3) if m.group(3) is not None else m.group(4)
        local = local_target(address)
        if local:
            verdict = verdict_for(local[0], known)
            if verdict and verdict[0] == "hidden":
                return hidden  # neither the label nor the file name
            anchor = verdict[1] if verdict else None
            if anchor and not image and label:
                return f'<a href="#{anchor}">{label}</a>'
            if PUBLIC_BUILD:
                # A path into the wiki folder that is not a public entry: keep the words, drop the path.
                return ("〔圖：" + (label or "未命名") + "〕") if image else (label or hidden)
        url = "" if leaves_the_wiki(address) else safe_url(address, IMAGE_SCHEMES if image else LINK_SCHEMES)
        if image:
            # Images are never loaded: the preview stays offline and opening it calls no one.
            text = "〔圖：" + (label or "未命名") + "〕"
            return f'<a href="{url}" rel="noopener noreferrer">{text}</a>' if url else text
        if not label:
            return hidden if PUBLIC_BUILD and local else m.group(0)
        if not url:
            return f'<span class="dead" title="這個連結的網址不在允許範圍，已改成純文字">{label}</span>'
        return f'<a href="{url}" rel="noopener noreferrer">{label}</a>'

    out = LINK.sub(link, out)

    def autolink(m):
        local = local_target(m.group(1))
        if not local:
            return m.group(0)
        verdict = verdict_for(local[0], known)
        if verdict and verdict[0] == "hidden":
            return hidden
        if not verdict and html.unescape(m.group(1)).lower().endswith(ENTRY_SUFFIXES):
            return hidden  # an entry file that is not a public entry
        return m.group(0)

    if PUBLIC_BUILD:
        out = "".join(piece if piece.startswith("<") else AUTOLINK.sub(autolink, piece) for piece in TAG.split(out))
        if HIDDEN_TEXT is not None:
            # The file name or path of a dropped entry written as plain words or inside `code`.
            out = "".join(piece if piece.startswith("<") else HIDDEN_TEXT.sub(HIDDEN, piece) for piece in TAG.split(out))

    def ref(m):
        key = m.group(1)
        notes.setdefault(key, len(notes) + 1)
        return f'<sup class="fn">[{notes[key]}]</sup>'

    # Footnote marks are replaced in the text between tags only: a "[^k]" that is part of a link
    # address stays inside its href instead of cutting the attribute open.
    return "".join(piece if piece.startswith("<") else FOOTREF.sub(ref, piece) for piece in TAG.split(out))


def render(body: str, known: dict) -> str:
    notes: dict = {}
    defs: dict = {}
    refs: dict = {}
    lines = []
    if PUBLIC_BUILD:
        body = COMMENT.sub("", body)
    for line in body.splitlines():
        m = FOOTDEF.match(line.strip())
        r = None if m else REFDEF.match(line)
        address = (r.group(2) or r.group(3) or "").strip() if r else ""
        if m:
            defs[m.group(1)] = m.group(2)
        elif r and re.search(r"[/.:#]", address):
            refs.setdefault(r.group(1).strip().lower(), address)  # the definition line itself is not printed
        else:
            lines.append(line)
    lines = [expand_refs(line, refs) for line in lines]
    defs = {key: expand_refs(value, refs) for key, value in defs.items()}
    parts, para, items, kind = [], [], [], None

    def flush():
        nonlocal para, items, kind
        if para:
            parts.append("<p>" + inline(" ".join(para), known, notes) + "</p>")
        if items:
            tag = "ol" if kind == "ol" else "ul"
            parts.append(f"<{tag}>" + "".join(f"<li>{inline(i, known, notes)}</li>" for i in items) + f"</{tag}>")
        para, items, kind = [], [], None

    for raw in lines:
        line = raw.rstrip()
        if not line.strip():
            flush()
            continue
        h = re.match(r"^(#{1,4})\s+(.*)$", line)
        if h:
            flush()
            level = min(len(h.group(1)) + 1, 5)  # the entry title is the page h2
            if level == 2:
                continue  # skip the in-body H1; the card header already shows it
            parts.append(f"<h{level}>{inline(h.group(2), known, notes)}</h{level}>")
            continue
        li = re.match(r"^\s*(?:[-*]|(\d+)\.)\s+(.*)$", line)
        if li:
            new_kind = "ol" if li.group(1) else "ul"
            if para or (items and kind != new_kind):
                flush()
            kind = new_kind
            items.append(li.group(2))
            continue
        if line.startswith(">"):
            flush()
            parts.append("<blockquote>" + inline(line.lstrip("> "), known, notes) + "</blockquote>")
            continue
        para.append(line.strip())
    flush()
    if notes:
        ordered = sorted(notes.items(), key=lambda kv: kv[1])
        parts.append('<ol class="notes">' + "".join(
            f"<li>{inline(defs.get(k, '（來源未寫出）'), known, {})}</li>" for k, _ in ordered) + "</ol>")
    return "\n".join(parts)


PUBLIC_YES = re.compile(r"^(是|yes|y|public|公開|已公開)$", re.I)


def clean_id(value: str) -> str:
    return value.strip().strip("`*\"' ").lower()


def source_list(value) -> list:
    """Accept a YAML list, an inline [a, b] list, a single value or a comma list."""
    items = value if isinstance(value, list) else [value or ""]
    out = []
    for item in items:
        for part in re.split(r"[,，]", str(item).strip().strip("[]")):
            if clean_id(part):
                out.append(clean_id(part))
    return out


def source_registry(wiki: Path, conflicts=None):
    """Map source ID -> True when the third column says plainly that it is public.

    Returns None when _sources.md does not exist. Anything other than a plain yes
    (for example "否（日記）", "partly", or an empty cell) counts as private. An ID on
    several rows is public only when every one of its rows says yes; such IDs with
    mixed answers are appended to ``conflicts`` when a list is given.
    """
    f = wiki / "_sources.md"
    if not f.is_file():
        return None
    registry = {}
    for line in f.read_text(encoding="utf-8-sig").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3 or not re.match(r"^src-[\w-]+$", clean_id(cells[0])):
            continue
        key, public = clean_id(cells[0]), bool(PUBLIC_YES.match(clean_id(cells[2])))
        if key in registry and registry[key] != public and conflicts is not None and key not in conflicts:
            conflicts.append(key)
        registry[key] = public and registry.get(key, True)
    return registry


def public_leaks(entries: list, dropped: list, wiki: Path) -> bool:
    """Last check of a public-only build, run on the finished HTML of every public entry.

    True (after printing STOP lines) when the file name or path of a dropped entry is still there, in
    any of three readings: as written, with entities decoded, with %xx decoded. A dropped entry's
    title or alias in the visible words only gets a WARN: that is the author's own sentence.
    """
    public_names = set()
    for e in entries:
        public_names.update(name.lower() for name in [e["stem"], str(e["title"]), *e["aliases"]] if name)
    public_rels = {e["rel"] for e in entries}
    stop = False
    for e in entries:
        shown = e["html"] + "\n" + html.escape(str(e["title"]), quote=True)
        plain = html.unescape(shown)
        readings = (shown.lower(), plain.lower(), urllib.parse.unquote(plain).lower())
        words = html.unescape(re.sub(r"<[^>]*>", "", shown)).lower()
        path = e["file"].relative_to(wiki)
        for d in dropped:
            needles = []
            if d["stem"].lower() not in public_names:
                needles += [d["stem"].lower() + ".md", d["stem"].lower() + ".markdown"]
            if "/" in d["rel"] and d["rel"] not in public_rels:
                needles.append(d["rel"])
            hit = next((n for n in needles if any(n in reading for reading in readings)), None)
            if hit:
                print(f"STOP public entry {path} would still show the file name of a non-public entry "
                      f"({d['file'].relative_to(wiki)}); nothing was written. Rewrite that line or link",
                      file=sys.stderr)
                stop = True
                continue
            for name in dict.fromkeys([str(d["title"]), d["h1"], *d["aliases"], d["stem"]]):
                if len(name) >= 2 and name.lower() not in public_names and name.lower() in words:
                    print(f"WARN public entry {path} mentions 「{name}」 in its own words, which is the title, "
                          f"alias or file name of a non-public entry ({d['file'].relative_to(wiki)}); "
                          "it is kept as written, read it before sharing", file=sys.stderr)
    return stop


PAGE = """<!doctype html>
<!-- personal-wiki local preview -->
<html lang="zh-Hant" dir="ltr"><head><meta charset="utf-8">
<meta name="robots" content="noindex, nofollow, noarchive">
<meta name="color-scheme" content="light dark">
<meta name="viewport" content="initial-scale=1, width=device-width">
<title>{title}</title>
<style>
:root{{--bg:#f6f5f1;--card:#fff;--text:#23241f;--muted:#686961;--rule:rgba(0,0,0,.12);--accent:#1f6f78;--soft:rgba(31,111,120,.1);--priv:#8a4b1c;color-scheme:light}}
@media screen and (prefers-color-scheme: dark){{:root:not([data-theme="light"]){{--bg:#161714;--card:#1f201c;--text:#e8e7e1;--muted:#a3a39a;--rule:rgba(255,255,255,.13);--accent:#6cc3cb;--soft:rgba(108,195,203,.13);--priv:#e3a46d;color-scheme:dark}}}}
:root[data-theme="dark"]{{--bg:#161714;--card:#1f201c;--text:#e8e7e1;--muted:#a3a39a;--rule:rgba(255,255,255,.13);--accent:#6cc3cb;--soft:rgba(108,195,203,.13);--priv:#e3a46d;color-scheme:dark}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--text);font:16px/1.8 -apple-system,BlinkMacSystemFont,"PingFang TC","Noto Sans TC","Microsoft JhengHei",sans-serif}}
.layout{{display:grid;grid-template-columns:240px 1fr;gap:28px;max-width:1120px;margin:0 auto;padding:28px 16px 64px}}
nav{{position:sticky;top:16px;align-self:start;max-height:calc(100vh - 32px);overflow:auto;font-size:.9rem}}
nav h3{{font-size:.8rem;color:var(--muted);margin:16px 0 4px;letter-spacing:.04em}} nav a{{display:block;color:var(--text);text-decoration:none;padding:2px 0}}
nav a:hover{{color:var(--accent)}} input{{width:100%;font:inherit;padding:6px 10px;border:1px solid var(--rule);border-radius:8px;background:var(--card);color:var(--text)}}
.banner{{border:1px solid var(--priv);color:var(--priv);border-radius:10px;padding:8px 12px;margin-bottom:18px;font-size:.9rem}}
article{{margin-bottom:18px;padding:18px 20px;border:1px solid var(--rule);border-radius:14px;background:var(--card)}}
article h2{{margin:0 0 4px;font-size:1.25rem}} .meta{{color:var(--muted);font-size:.82rem;margin-bottom:10px}}
.tag{{display:inline-block;font-size:.75rem;border:1px solid currentColor;border-radius:999px;padding:0 8px;margin-right:6px}}
.tag.private{{color:var(--priv)}} .tag.public{{color:var(--accent)}}
a{{color:var(--accent)}} .dead{{color:var(--muted);text-decoration:underline dotted}} code{{background:var(--soft);padding:0 4px;border-radius:4px}}
blockquote{{margin:10px 0;padding:4px 14px;border:1px solid var(--rule);border-radius:10px;color:var(--muted)}}
.notes{{font-size:.84rem;color:var(--muted);border-top:1px solid var(--rule);padding-top:8px}} .fn{{color:var(--accent)}}
.theme{{position:fixed;top:12px;right:12px;width:34px;height:34px;border-radius:50%;border:1px solid var(--rule);background:var(--card);color:var(--text);cursor:pointer}}
footer{{color:var(--muted);font-size:.8rem;margin-top:24px}}
@media (max-width:760px){{.layout{{grid-template-columns:1fr}} nav{{position:static;max-height:none}} nav input{{width:calc(100% - 48px)}}}}
</style></head><body>
<button class="theme" type="button" data-theme-toggle aria-label="切換淺色或深色">◐</button>
<div class="layout">
<nav><input id="q" type="search" placeholder="篩選條目" aria-label="篩選條目">{nav}</nav>
<main><div class="banner">{banner}</div>{articles}
<footer>產生於 {built}｜{count}｜由 personal-wiki 的 build_preview.py 產生</footer></main>
</div>
<script>
(function(){{"use strict";var root=document.documentElement,K="wiki-theme";
function load(){{try{{return localStorage.getItem(K);}}catch(err){{return null;}}}}
function keep(v){{try{{localStorage.setItem(K,v);}}catch(err){{}}}}
function now(){{if(root.hasAttribute("data-theme"))return root.getAttribute("data-theme");var mq=window.matchMedia?window.matchMedia("(prefers-color-scheme: dark)"):null;return mq&&mq.matches?"dark":"light";}}
var first=load();if(first)root.setAttribute("data-theme",first);
document.querySelector("[data-theme-toggle]").onclick=function(){{var next=now()==="dark"?"light":"dark";root.setAttribute("data-theme",next);keep(next);}};
document.getElementById("q").oninput=function(){{var q=this.value.trim().toLowerCase();document.querySelectorAll("article").forEach(function(a){{a.style.display=!q||a.textContent.toLowerCase().indexOf(q)>=0?"":"none";}});document.querySelectorAll("nav a").forEach(function(a){{var t=document.getElementById(a.getAttribute("href").slice(1));a.style.display=!t||t.style.display!=="none"?"":"none";}});}};}})();
</script></body></html>
"""


def main() -> int:
    ap = argparse.ArgumentParser(description="Build an offline HTML preview of a personal wiki.")
    ap.add_argument("wiki", help="wiki root folder (holds INDEX.md and entries/)")
    ap.add_argument("--public-only", action="store_true", help="drop every entry that is not public")
    ap.add_argument("--out", help="output file (default preview.html or preview-public.html in the wiki root)")
    args = ap.parse_args()
    wiki = Path(args.wiki).expanduser().resolve()
    entries_dir = wiki / "entries"
    if not entries_dir.is_dir():
        print(f"STOP no entries/ folder under {wiki}", file=sys.stderr)
        return 2

    global PUBLIC_BUILD, HIDDEN_TEXT
    PUBLIC_BUILD = bool(args.public_only)
    HIDDEN_TARGETS.clear()
    HIDDEN_TEXT = None
    entries = []
    left_out_files = []  # drafts, tool folders, unreadable files: never shown, and never named in a public build
    skipped = 0
    # Any letter case of the suffix: "note.MD" is an entry too, not a file that silently drops out.
    for f in sorted(p for p in entries_dir.rglob("*") if p.suffix.lower() == ".md" and p.is_file()):
        # Drafts and tool folders (_drafts/, .obsidian/, _note.md) never reach a preview.
        if any(part.startswith(("_", ".")) for part in f.relative_to(entries_dir).parts):
            skipped += 1
            left_out_files.append(f)
            continue
        try:
            # utf-8-sig: a byte-order mark in front of the frontmatter must not hide it.
            meta, body = parse_front(f.read_text(encoding="utf-8-sig"))
        except UnicodeDecodeError:
            print(f"SKIP {f.relative_to(wiki)} is not UTF-8 text; it is left out of the preview", file=sys.stderr)
            skipped += 1
            left_out_files.append(f)
            continue
        if meta.get("visibility_lines", 0) > 1:
            print(f"WARN {f.relative_to(wiki)} writes visibility more than once; it counts as public only when "
                  "every line says public", file=sys.stderr)
        h1 = re.search(r"^#\s+(.+)$", body, re.M)
        title = meta.get("title") or (h1.group(1).strip() if h1 else f.stem)
        visibility = str(meta.get("visibility") or "private").strip().lower()
        category = f.parent.name if f.parent != entries_dir else "未分類"
        entries.append({"file": f, "stem": f.stem, "title": title, "visibility": visibility,
                        "rel": f.relative_to(entries_dir).with_suffix("").as_posix().lower(),
                        "category": category, "type": meta.get("type", ""), "updated": meta.get("updated", ""),
                        "aliases": name_list(meta.get("aliases")) + name_list(meta.get("alias")),
                        "h1": h1.group(1).strip() if h1 else "",
                        "sources": source_list(meta.get("source_ids")), "body": body})

    if args.public_only:
        conflicts: list = []
        registry = source_registry(wiki, conflicts)
        for src in conflicts:
            print(f"WARN _sources.md lists {src} on more than one row and the rows disagree about public?; "
                  "it is treated as private until the rows agree", file=sys.stderr)
        if registry is None:
            print("STOP _sources.md is missing; a public-only build cannot check where entries come from", file=sys.stderr)
            return 1
        problems = []
        for e in entries:
            if e["visibility"] != "public":
                continue
            path = e["file"].relative_to(wiki)
            if not e["sources"]:
                problems.append(f"public entry {path} lists no source_ids")
            for src in e["sources"]:
                if src not in registry:
                    problems.append(f"public entry {path} cites {src}, which _sources.md does not list")
                elif not registry[src]:
                    problems.append(f"public entry {path} cites private source {src}")
        if problems:
            for line in problems:
                print(f"STOP {line}", file=sys.stderr)
            return 1
        dropped = [e for e in entries if e["visibility"] != "public"]
        for f in left_out_files:
            dropped.append({"file": f, "stem": f.stem, "title": f.stem, "aliases": [], "h1": "",
                            "rel": f.relative_to(entries_dir).with_suffix("").as_posix().lower()})
        for e in dropped:
            HIDDEN_TARGETS.update(name.lower() for name in
                                  [e["stem"], e["rel"], str(e["title"]), e["h1"], *e["aliases"]] if name)
        private_total = sum(1 for e in entries if e["visibility"] != "public")
        entries = [e for e in entries if e["visibility"] == "public"]
        # A public entry that shares a file name or title with a private one keeps its own links.
        HIDDEN_TARGETS.difference_update({e["rel"] for e in entries})
        public_stems = {e["stem"].lower() for e in entries}
        folder = r"(?:[A-Za-z0-9_.%~-]*/)*"
        shapes = set()
        for e in dropped:
            rel, stem = html.escape(e["rel"], quote=True), html.escape(e["stem"], quote=True)
            if "/" in rel and e["rel"] not in {p["rel"] for p in entries}:
                shapes.add(folder + re.escape(rel) + r"(?:\.(?:md|markdown))?(?!\w)")
            if e["stem"].lower() not in public_stems:
                shapes.add(folder + re.escape(stem) + r"\.(?:md|markdown)(?!\w)")
        if shapes:
            HIDDEN_TEXT = re.compile("|".join(sorted(shapes, key=len, reverse=True)), re.I)
        if HIDDEN_TARGETS:
            print(f"NOTE links to {private_total} non-public entr(ies) shown as {HIDDEN}; "
                  "check that the public text around them reveals nothing private", file=sys.stderr)

    known = {}
    taken: set = set()
    for e in entries:
        # Same file name in two folders: the later one gets its folder in the anchor, so no id repeats.
        anchor = slug(e["stem"])
        if anchor in taken or anchor == "e-":
            anchor = slug(e["rel"].replace("/", "-"))
            print(f"NOTE {e['file'].relative_to(wiki)} shares its file name with another entry; "
                  f"[[{e['stem']}]] points to the first one, write [[{e['rel']}]] for this one", file=sys.stderr)
        base, n = anchor, 2
        while anchor in taken or anchor == "e-":
            anchor, n = f"{base}-{n}", n + 1
        taken.add(anchor)
        known.setdefault(e["stem"].lower(), anchor)
        known.setdefault(str(e["title"]).lower(), anchor)
        known[e["rel"]] = anchor
        e["anchor"] = anchor
    for e in entries:
        # After every file name and title, so an alias never takes a name that belongs to another entry.
        for alias in e["aliases"]:
            known.setdefault(alias.lower(), e["anchor"])

    for e in entries:
        e["html"] = render(e["body"], known)
    if args.public_only and public_leaks(entries, dropped, wiki):
        return 1

    by_cat: dict = {}
    for e in entries:
        by_cat.setdefault(e["category"], []).append(e)
    nav = "".join(
        f"<h3>{html.escape(cat)}</h3>" + "".join(
            f'<a href="#{e["anchor"]}">{html.escape(str(e["title"]))}'
            f'{"" if e["visibility"] == "public" else "（私人）"}</a>' for e in items)
        for cat, items in sorted(by_cat.items()))
    articles = "".join(
        f'<article id="{e["anchor"]}"><h2>{html.escape(str(e["title"]))}</h2>'
        f'<div class="meta"><span class="tag {"public" if e["visibility"] == "public" else "private"}">'
        f'{"公開" if e["visibility"] == "public" else "私人"}</span>'
        f'{html.escape(e["category"])}{"｜" + html.escape(str(e["type"])) if e["type"] else ""}'
        f'{"｜更新 " + html.escape(str(e["updated"])) if e["updated"] else ""}</div>'
        f'{e["html"]}</article>'
        for e in entries)
    n_public = sum(1 for e in entries if e["visibility"] == "public")
    if args.public_only:
        count = f"公開 {n_public} 篇（私人條目不在這一版）"
    else:
        count = f"共 {len(entries)} 篇：公開 {n_public}、私人 {len(entries) - n_public}"
    banner = ("只含公開條目，連到私人條目的連結已改成純文字；上傳前仍請逐篇看過。" if args.public_only
              else "本機預覽：包含私人條目，不要上傳或分享這個檔案。")
    page = PAGE.format(title="個人 Wiki 預覽" + ("（公開版）" if args.public_only else ""), nav=nav,
                       banner=banner, articles=articles or "<p>還沒有條目。</p>",
                       built=dt.datetime.now().strftime("%Y-%m-%d %H:%M"), count=count)
    out = Path(args.out).expanduser() if args.out else wiki / ("preview-public.html" if args.public_only else "preview.html")
    out.write_text(page, encoding="utf-8")
    left_out = f", {private_total} private left out" if args.public_only else ""
    print(f"wrote {out} ({len(entries)} entries: {n_public} public, {len(entries) - n_public} private{left_out}; "
          f"{skipped} file(s) under _ or . paths skipped)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_PERSONAL_WIKI_SCRIPTS_BUILD_PREVIEW_PY_66737A9965
chmod +x "{{SYNC_ROOT}}/skills/personal-wiki/scripts/build_preview.py"

# personal-wiki/tests/test_build_preview.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/personal-wiki/tests/test_build_preview.py")"
cat > "{{SYNC_ROOT}}/skills/personal-wiki/tests/test_build_preview.py" <<'AGENT_LAZYPACK_PERSONAL_WIKI_TESTS_TEST_BUILD_PREVIEW_PY_477D46423D'
#!/usr/bin/env python3
"""Tests for build_preview.py: escaping, link schemes, skipped paths, robots tag, counts."""
from __future__ import annotations

import html
import re
import subprocess
import sys
import tempfile
import unittest
import urllib.parse
from html.parser import HTMLParser
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
SCRIPT = SCRIPTS / "build_preview.py"
sys.path.insert(0, str(SCRIPTS))
import build_preview as bp  # noqa: E402


ALLOWED_ATTRS = {"href", "rel", "class", "title", "id"}


class Tags(HTMLParser):
    """Collect every tag with its attributes, the way a browser would read them."""

    def __init__(self):
        super().__init__()
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


def tags_of(markup: str) -> list:
    parser = Tags()
    parser.feed(markup)
    return parser.tags


def entry(title: str, visibility: str, body: str, sources: str = "src-001") -> str:
    return (f"---\ntitle: {title}\ntype: 人物\nvisibility: {visibility}\n"
            f"source_ids: [{sources}]\nupdated: 2026-01-01\n---\n# {title}\n\n{body}\n")


def make_wiki(root: Path) -> Path:
    wiki = root / "wiki"
    (wiki / "entries" / "人物").mkdir(parents=True)
    (wiki / "entries" / "_drafts").mkdir()
    (wiki / "entries" / ".tool").mkdir()
    (wiki / "_sources.md").write_text(
        "| ID | 來源 | public? |\n|---|---|---|\n| src-001 | 公開文章 | 是 |\n| src-002 | 日記 | 否 |\n",
        encoding="utf-8")
    (wiki / "entries" / "人物" / "公開甲.md").write_text(
        entry("公開甲", "public", "見 [[私人乙]] 與 [站](https://example.com/a)。"), encoding="utf-8")
    (wiki / "entries" / "人物" / "私人乙.md").write_text(
        entry("私人乙", "private", "只給自己看。", "src-002"), encoding="utf-8")
    (wiki / "entries" / "_drafts" / "草稿丙.md").write_text(
        entry("草稿丙", "public", "還沒寫完的草稿內容。"), encoding="utf-8")
    (wiki / "entries" / ".tool" / "工具丁.md").write_text(
        entry("工具丁", "public", "工具資料夾裡的檔。"), encoding="utf-8")
    (wiki / "entries" / "人物" / "_備忘.md").write_text(
        entry("備忘戊", "public", "底線開頭的檔。"), encoding="utf-8")
    return wiki


def build(wiki: Path, *flags: str):
    return subprocess.run([sys.executable, str(SCRIPT), str(wiki), *flags],
                          capture_output=True, text=True)


class InlineEscaping(unittest.TestCase):
    def render(self, text: str) -> str:
        return bp.inline(text, {}, {})

    def test_quote_in_url_cannot_add_an_attribute(self):
        out = self.render('[x](https://e.com/"onmouseover="alert(1))')
        for tag, attrs in tags_of(out):
            self.assertLessEqual(set(attrs), ALLOWED_ATTRS, out)
        self.assertNotIn('"onmouseover="', out)

    def test_single_quote_and_angle_bracket_in_url_are_escaped(self):
        out = self.render("[x](https://e.com/'><script>alert(1)</script>)")
        self.assertEqual([t for t, _ in tags_of(out) if t == "script"], [], out)
        self.assertNotIn("'>", out)

    def test_quote_in_plain_text_is_escaped(self):
        out = self.render('他說 "好" 與 <b>')
        self.assertNotIn('"', out)
        self.assertNotIn("<b>", out)

    def test_script_and_data_schemes_become_plain_text(self):
        for url in ("javascript:alert(1)", "JaVaScRiPt:alert(1)", "data:text/html,x",
                    "vbscript:x", "file:///etc/hosts", "//evil.example/x"):
            out = self.render(f"[點我]({url})")
            self.assertEqual([a for t, a in tags_of(out) if t == "a"], [], f"{url} -> {out}")
            self.assertIn("點我", out)

    def test_allowed_schemes_and_internal_links_stay_clickable(self):
        for url in ("https://example.com/a?b=1&c=2", "http://example.com", "mailto:a@example.com",
                    "#e-abc", "notes/page.md", "./page.md#part"):
            out = self.render(f"[連結]({url})")
            hrefs = [a.get("href") for t, a in tags_of(out) if t == "a"]
            self.assertEqual(hrefs, [url], f"{url} -> {out}")

    def test_image_is_never_loaded_and_follows_the_same_rules(self):
        ok = self.render("![圖說](https://example.com/p.png)")
        self.assertEqual([t for t, _ in tags_of(ok) if t == "img"], [], ok)
        self.assertEqual([a.get("href") for t, a in tags_of(ok) if t == "a"], ["https://example.com/p.png"])
        for url in ("javascript:alert(1)", "data:image/svg+xml,<svg/onload=alert(1)>",
                    'https://e.com/"onerror="alert(1)'):
            out = self.render(f"![圖說]({url})")
            for tag, attrs in tags_of(out):
                self.assertNotEqual(tag, "img", out)
                self.assertEqual([k for k in attrs if k.startswith("on")], [], out)
                self.assertFalse(str(attrs.get("href", "")).lower().startswith(("javascript", "data")), out)

    def test_raw_html_in_entry_text_is_shown_as_text(self):
        out = bp.render('<img src=x onerror="alert(1)">\n\n# 標\n\n## <script>x</script>\n\n- <i>a</i>\n\n> <u>q</u>',
                        {})
        self.assertEqual([t for t, _ in tags_of(out) if t in ("img", "script", "i", "u")], [], out)

    def test_wikilink_to_a_title_with_quotes_still_resolves(self):
        out = bp.inline('[["引號" & 條目]]', {'"引號" & 條目': "e-x"}, {})
        self.assertEqual([a.get("href") for t, a in tags_of(out) if t == "a"], ["#e-x"], out)


class BuildOutput(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.wiki = make_wiki(Path(self.tmp.name))

    def tearDown(self):
        self.tmp.cleanup()

    def test_underscore_and_dot_paths_are_left_out_of_both_previews(self):
        for flags, name in (((), "preview.html"), (("--public-only",), "preview-public.html")):
            result = build(self.wiki, *flags)
            self.assertEqual(result.returncode, 0, result.stderr)
            page = (self.wiki / name).read_text(encoding="utf-8")
            for leaked in ("草稿丙", "還沒寫完的草稿內容", "工具丁", "備忘戊"):
                self.assertNotIn(leaked, page, f"{name} shows {leaked}")
            self.assertIn("公開甲", page)

    def test_both_previews_ask_crawlers_not_to_index(self):
        for flags, name in (((), "preview.html"), (("--public-only",), "preview-public.html")):
            self.assertEqual(build(self.wiki, *flags).returncode, 0)
            metas = [a for t, a in tags_of((self.wiki / name).read_text(encoding="utf-8")) if t == "meta"]
            robots = [a.get("content", "") for a in metas if a.get("name") == "robots"]
            self.assertEqual(len(robots), 1, name)
            self.assertIn("noindex", robots[0])

    def test_footer_counts_public_and_private_separately(self):
        self.assertEqual(build(self.wiki).returncode, 0)
        footer = re.search(r"<footer>(.*?)</footer>", (self.wiki / "preview.html").read_text(encoding="utf-8"), re.S)
        self.assertIn("共 2 篇：公開 1、私人 1", footer.group(1))

    def test_public_footer_counts_only_public_and_hides_private_entry(self):
        result = build(self.wiki, "--public-only")
        self.assertEqual(result.returncode, 0, result.stderr)
        page = (self.wiki / "preview-public.html").read_text(encoding="utf-8")
        footer = re.search(r"<footer>(.*?)</footer>", page, re.S).group(1)
        self.assertIn("公開 1 篇", footer)
        self.assertNotIn("私人 1", footer)
        self.assertNotIn("只給自己看", page)
        self.assertNotIn("私人乙", page)

    def test_dirty_link_in_an_entry_reaches_the_page_escaped(self):
        (self.wiki / "entries" / "人物" / "公開甲.md").write_text(
            entry("公開甲", "public", '[x](https://e.com/"onmouseover="alert(1)) 和 [y](javascript:alert(2))'),
            encoding="utf-8")
        for flags, name in (((), "preview.html"), (("--public-only",), "preview-public.html")):
            self.assertEqual(build(self.wiki, *flags).returncode, 0)
            page = (self.wiki / name).read_text(encoding="utf-8")
            article = re.search(r"<article.*?</article>", page, re.S).group(0)
            for tag, attrs in tags_of(article):
                self.assertLessEqual(set(attrs), ALLOWED_ATTRS, article)
                self.assertFalse(str(attrs.get("href", "")).lower().startswith("javascript"), article)


class ReviewFindings(unittest.TestCase):
    """2026-12-30 獨立審查重現的公開版漏洞：每一項在修之前都會失敗。"""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.wiki = make_wiki(Path(self.tmp.name))
        self.people = self.wiki / "entries" / "人物"

    def tearDown(self):
        self.tmp.cleanup()

    def public_page(self):
        result = build(self.wiki, "--public-only")
        self.assertEqual(result.returncode, 0, result.stderr)
        return (self.wiki / "preview-public.html").read_text(encoding="utf-8"), result

    def test_source_listed_twice_is_private_when_any_row_says_no(self):
        for rows in ("| src-001 | 日記 | 否 |\n| src-001 | 公開文章 | 是 |\n",
                     "| src-001 | 公開文章 | 是 |\n| src-001 | 日記 | 否 |\n",
                     "| src-001 | 公開文章 | 是 |\n| `SRC-001` | 日記 |  |\n"):
            (self.wiki / "_sources.md").write_text("| ID | 來源 | public? |\n|---|---|---|\n" + rows, encoding="utf-8")
            result = build(self.wiki, "--public-only")
            self.assertEqual(result.returncode, 1, rows)
            self.assertIn("cites private source src-001", result.stderr)
            self.assertIn("WARN _sources.md lists src-001 on more than one row", result.stderr)
            self.assertFalse((self.wiki / "preview-public.html").exists())

    def test_source_listed_twice_with_the_same_answer_is_fine(self):
        (self.wiki / "_sources.md").write_text(
            "| ID | 來源 | public? |\n|---|---|---|\n| src-001 | a | 是 |\n| src-001 | b | yes |\n", encoding="utf-8")
        _, result = self.public_page()
        self.assertNotIn("WARN", result.stderr)
        conflicts = []
        self.assertEqual(bp.source_registry(self.wiki, conflicts), {"src-001": True})
        self.assertEqual(conflicts, [])

    def test_markdown_link_to_a_private_entry_shows_no_file_name(self):
        (self.people / "公開甲.md").write_text(entry(
            "公開甲", "public",
            "見 [他的病歷](私人乙.md)、[另一種](人物/私人乙.md)、[第三種](../人物/%E7%A7%81%E4%BA%BA%E4%B9%99.md#段落)"
            "、![照片](私人乙.png) 與 [草稿](_drafts/草稿丙.md)、[自己](公開甲.md)。"), encoding="utf-8")
        page, _ = self.public_page()
        for leaked in ("私人乙", "他的病歷", "另一種", "第三種", "%E7%A7%81", "草稿丙", "_drafts", ".md", ".png"):
            self.assertNotIn(leaked, page, leaked)
        # 草稿（_drafts/ 底下的檔）和私人條目一樣處理：連結的字和檔名都不印。
        self.assertEqual(page.count(bp.HIDDEN), 4)
        self.assertIn('<a href="#e-公開甲">自己</a>', page)
        self.assertIn("〔圖：照片〕", page)
        self.assertNotIn("草稿", page)
        hrefs = [a.get("href", "") for t, a in tags_of(re.search(r"<article.*?</article>", page, re.S).group(0))
                 if t == "a"]
        self.assertEqual(hrefs, ["#e-公開甲"])

    def test_full_preview_keeps_local_links_and_resolves_entries(self):
        (self.people / "公開甲.md").write_text(
            entry("公開甲", "public", "見 [乙](私人乙.md) 與 [檔](附件/表.pdf)。"), encoding="utf-8")
        self.assertEqual(build(self.wiki).returncode, 0)
        page = (self.wiki / "preview.html").read_text(encoding="utf-8")
        self.assertIn('<a href="#e-私人乙">乙</a>', page)
        self.assertIn('<a href="附件/表.pdf" rel="noopener noreferrer">檔</a>', page)

    def test_same_file_name_in_two_folders_gets_two_ids(self):
        (self.wiki / "entries" / "概念").mkdir()
        (self.wiki / "entries" / "概念" / "公開甲.md").write_text(
            entry("同名的概念", "public", "見 [[人物/公開甲]] 與 [[概念/公開甲]]、[[公開甲]]。"), encoding="utf-8")
        for flags, name in (((), "preview.html"), (("--public-only",), "preview-public.html")):
            result = build(self.wiki, *flags)
            self.assertEqual(result.returncode, 0, result.stderr)
            page = (self.wiki / name).read_text(encoding="utf-8")
            ids = [a["id"] for t, a in tags_of(page) if t == "article"]
            self.assertEqual(len(ids), len(set(ids)), ids)
            self.assertIn("e-公開甲", ids)
            self.assertIn("e-概念-公開甲", ids)
            nav = [a["href"][1:] for t, a in tags_of(page.split("<nav>")[1].split("</nav>")[0]) if t == "a"]
            self.assertEqual(sorted(nav), sorted(ids))
            self.assertIn('<a href="#e-公開甲">人物/公開甲</a>', page)
            self.assertIn('<a href="#e-概念-公開甲">概念/公開甲</a>', page)
            self.assertIn("shares its file name", result.stderr)

    def test_footnote_mark_inside_a_link_address_stays_in_the_address(self):
        out = bp.inline("[x](http://a.example/[^k]) 與註腳[^n]", {}, {})
        links = [a for t, a in tags_of(out) if t == "a"]
        self.assertEqual(links, [{"href": "http://a.example/[^k]", "rel": "noopener noreferrer"}])
        self.assertIn('與註腳<sup class="fn">[1]</sup>', out)
        self.assertEqual(out.count("<sup"), 1)
        for tag, attrs in tags_of(out):
            self.assertLessEqual(set(attrs), ALLOWED_ATTRS, out)

    def test_footnotes_in_text_and_titles_still_work(self):
        out = bp.render("第一[^a]，第二[^b]，再一次[^a]。\n\n[^a]: 甲\n[^b]: 乙 [站](https://e.com/[^a])\n", {})
        self.assertEqual(re.findall(r'<sup class="fn">\[(\d)\]</sup>', out), ["1", "2", "1"])
        self.assertIn('<a href="https://e.com/[^a]" rel="noopener noreferrer">站</a>', out)

    def test_entry_with_a_byte_order_mark_keeps_its_frontmatter(self):
        (self.people / "有標記.md").write_bytes(b"\xef\xbb\xbf" + entry("有標記", "public", "內文在這。").encode("utf-8"))
        page, _ = self.public_page()
        self.assertIn("內文在這", page)
        self.assertIn("公開 2 篇", page)

    def test_entry_that_is_not_utf8_is_skipped_with_a_message(self):
        (self.people / "壞檔.md").write_bytes("---\ntitle: 壞檔\n---\n內容\n".encode("big5"))
        result = build(self.wiki)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("not UTF-8", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


SECRETS = {"file": "zqfilename9", "alias": "ZQALIAS7別名", "alias2": "ZQSECOND8代號", "title": "ZQTITLE5標題",
           "body": "ZQBODY3內文", "heading": "ZQHEAD4段落", "h1": "ZQHONE6大標", "draft": "zqdraft2", "upper": "zqupper1"}

EVERY_WAY_TO_LINK = """[[zqfilename9]] [[ZQTITLE5標題]] [[people/zqfilename9]] [[ZQALIAS7別名]] [[ZQSECOND8代號|看這裡]]
[[zqfilename9#ZQHEAD4段落]] [[ZQFILENAME9|別名X]] [[zqfilename9.md]] [[people/zqfilename9.md|字]] [[ZQHONE6大標]]
![[zqfilename9]] ![[zqfilename9.md]] ![[people/zqfilename9#ZQHEAD4段落]] ![[ZQALIAS7別名]]
[m1](people/zqfilename9.md) [m2](./zqfilename9.md) [m3](../people/zqfilename9.md#ZQHEAD4段落) [m4](zqfilename9)
[m5](people/zqfilename9.md "提示 ZQTITLE5標題") [m6](<people/zqfilename9.md>) [m7](people/ZQFILENAME9.MD)
[m8](people/zqfilename9.md?x=1) [m9](people/%7Aqfilename9.md) [m10](entries/people/zqfilename9.md)
[m11](/entries/people/zqfilename9.md) [m12](people/zqfilename9) [m13](<people/zqfilename9.md> 'ZQALIAS7別名')
[m14](people/zqfilename9.md (ZQALIAS7別名)) [ZQTITLE5標題](people/zqfilename9.md) [m15]( people/zqfilename9.md )
![ZQALIAS7別名](people/zqfilename9.md) ![圖](<people/zqfilename9.md> "ZQTITLE5標題")
自動連結 <people/zqfilename9.md> 與 <zqfilename9.md>；參考式 [參考][r1]、[r2][]、[r3] 與 ![圖][r1]。
純文字提到 people/zqfilename9.md、entries/people/zqfilename9.md 與 `people/zqfilename9.md`、`zqfilename9.md`。
<a href="people/zqfilename9.md">原生連結</a> 草稿 [[zqdraft2]] [d](_drafts/zqdraft2.md) <_drafts/zqdraft2.md>
大寫副檔名 [[zqupper1]] [u](people/zqupper1.MD) 註腳[^fn1]

# 標題裡的 [[zqfilename9]]

## 小標 [m](people/zqfilename9.md "ZQTITLE5標題")

- 清單 [[ZQALIAS7別名]] 與 <people/zqfilename9.md>
1. 編號 [x][r2]

> 引言 [[ZQTITLE5標題|ZQALIAS7別名]]

%% Obsidian 註解 [[zqfilename9]] ZQALIAS7別名 %%
<!-- HTML 註解 people/zqfilename9.md
跨行 ZQTITLE5標題 -->

[r1]: people/zqfilename9.md
[r2]: <people/zqfilename9.md> "ZQTITLE5標題"
[r3]: people/zqfilename9.md 'ZQALIAS7別名'
[^fn1]: 註腳 [[zqfilename9]] 與 [連結](people/zqfilename9.md) 與 people/zqfilename9.md
"""


def secret_wiki(root: Path) -> Path:
    wiki = root / "wiki"
    (wiki / "entries" / "people").mkdir(parents=True)
    (wiki / "entries" / "_drafts").mkdir()
    (wiki / "_sources.md").write_text(
        "| ID | 來源 | public? |\n|---|---|---|\n| src-001 | 公開文章 | 是 |\n| src-002 | 日記 | 否 |\n", encoding="utf-8")
    (wiki / "entries" / "people" / "zqfilename9.md").write_text(
        "---\ntitle: ZQTITLE5標題\ntype: 人物\nvisibility: private\naliases: [ZQALIAS7別名, \"ZQSECOND8代號\"]\n"
        "source_ids: [src-002]\n---\n# ZQHONE6大標\n\nZQBODY3內文\n\n## ZQHEAD4段落\n\n見 [[b]]。\n", encoding="utf-8")
    (wiki / "entries" / "people" / "zqupper1.MD").write_text(
        "---\ntitle: 大寫檔\nvisibility: private\nsource_ids: [src-002]\n---\nZQBODY3內文\n", encoding="utf-8")
    (wiki / "entries" / "_drafts" / "zqdraft2.md").write_text(entry("草稿", "public", "ZQBODY3內文"), encoding="utf-8")
    (wiki / "entries" / "people" / "b.md").write_text(
        "---\ntitle: 公開乙\ntype: 人物\nvisibility: public\nsource_ids: [src-001]\n---\n" + EVERY_WAY_TO_LINK,
        encoding="utf-8")
    return wiki


def forms(text: str) -> list:
    """The page as written, with entities decoded, and with %xx decoded: a secret must be in none."""
    plain = html.unescape(text)
    return [text.lower(), plain.lower(), urllib.parse.unquote(plain).lower()]


class NothingPrivateInThePublicBuild(unittest.TestCase):
    """複驗 B-N5：私人條目的檔名、別名、標題、內文在公開版的整個輸出資料夾裡都不能出現。"""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.wiki = secret_wiki(Path(self.tmp.name))
        self.out = Path(self.tmp.name) / "out"
        self.out.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def build_public(self):
        return build(self.wiki, "--public-only", "--out", str(self.out / "public.html"))

    def test_output_folder_holds_no_private_string_at_all(self):
        result = self.build_public()
        self.assertEqual(result.returncode, 0, result.stderr)
        files = [f for f in self.out.rglob("*") if f.is_file()]
        self.assertEqual([f.name for f in files], ["public.html"])
        for f in files:
            for form in forms(f.read_text(encoding="utf-8")):
                for kind, secret in SECRETS.items():
                    self.assertNotIn(secret.lower(), form, (kind, f.name))
        page = files[0].read_text(encoding="utf-8")
        self.assertIn("公開乙", page)
        self.assertIn("〔未公開條目〕", page)
        self.assertIn("純文字提到", page)
        for text in ("Obsidian 註解", "HTML 註解", "提示", "看這裡", "別名X"):
            self.assertNotIn(text, page)
        ids = [a["id"] for t, a in tags_of(page) if t == "article"]
        self.assertEqual(ids, ["e-b"])
        hrefs = [a.get("href", "") for t, a in tags_of(page.split("</nav>")[1]) if t == "a"]
        self.assertEqual(hrefs, [])

    def test_full_preview_still_shows_everything_and_resolves_the_same_links(self):
        result = build(self.wiki, "--out", str(self.out / "full.html"))
        self.assertEqual(result.returncode, 0, result.stderr)
        page = (self.out / "full.html").read_text(encoding="utf-8")
        for secret in ("ZQTITLE5標題", "ZQBODY3內文", "ZQHEAD4段落"):
            self.assertIn(secret, page)
        self.assertIn('<a href="#e-zqfilename9">m5</a>', page)
        self.assertIn('<a href="#e-zqfilename9">m6</a>', page)
        self.assertIn('<a href="#e-zqfilename9">參考</a>', page)
        self.assertIn('<a href="#e-zqfilename9">ZQALIAS7別名</a>', page)
        self.assertIn('<a href="#e-zqfilename9">zqfilename9.md</a>', page)
        self.assertIn("大寫檔", page)
        self.assertNotIn("提示 ZQTITLE5", page)

    def test_a_private_name_written_as_plain_words_is_reported_not_hidden(self):
        (self.wiki / "entries" / "people" / "b.md").write_text(
            entry("公開乙", "public", "我和 ZQALIAS7別名 去爬山。"), encoding="utf-8")
        result = self.build_public()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("WARN", result.stderr)
        self.assertIn("ZQALIAS7別名", result.stderr)
        self.assertIn("ZQALIAS7別名", (self.out / "public.html").read_text(encoding="utf-8"))

    def test_a_file_name_that_survives_rendering_stops_the_build(self):
        (self.wiki / "entries" / "people" / "b.md").write_text(
            entry("公開乙", "public", "寫成 people/%7Aqfilename9.md 的純文字。"), encoding="utf-8")
        result = self.build_public()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("STOP", result.stderr)
        self.assertFalse((self.out / "public.html").exists())

    def test_public_entry_with_the_same_file_name_keeps_its_links(self):
        (self.wiki / "entries" / "concepts").mkdir()
        (self.wiki / "entries" / "concepts" / "zqupper1.md").write_text(
            entry("同名公開", "public", "見 [[b]]。"), encoding="utf-8")
        (self.wiki / "entries" / "people" / "b.md").write_text(
            entry("公開乙", "public", "見 [[concepts/zqupper1]]、[x](concepts/zqupper1.md) 與 [y](people/zqupper1.MD)。"),
            encoding="utf-8")
        result = self.build_public()
        self.assertEqual(result.returncode, 0, result.stderr)
        page = (self.out / "public.html").read_text(encoding="utf-8")
        self.assertIn('<a href="#e-zqupper1">concepts/zqupper1</a>', page)
        self.assertIn('<a href="#e-zqupper1">x</a>', page)
        self.assertNotIn(">y<", page)

    def test_visibility_written_twice_is_public_only_when_every_line_says_so(self):
        people = self.wiki / "entries" / "people"
        for name, lines in (("v3", "visibility: private\nvisibility: public\n"), ("v4", "visibility: public\nvisibility: private\n"),
                            ("v5", "Visibility: private\nvisibility: public\n"), ("v6", "visibility: public\nVISIBILITY: public\n")):
            (people / (name + ".md")).write_text(
                f"---\ntitle: T{name}\n{lines}source_ids: [src-001]\n---\nBODY-{name}\n", encoding="utf-8")
        (people / "b.md").write_text(entry("公開乙", "public", "內文。"), encoding="utf-8")
        result = self.build_public()
        self.assertEqual(result.returncode, 0, result.stderr)
        page = (self.out / "public.html").read_text(encoding="utf-8")
        for name in ("v3", "v4", "v5"):
            self.assertNotIn("BODY-" + name, page)
        self.assertIn("BODY-v6", page)
        self.assertIn("more than once", result.stderr)

    def test_reference_links_and_titles_work_in_ordinary_text(self):
        out = bp.render('見 [站][s] 與 [t](https://e.com/a "標題") 與 [u](<https://e.com/b c>)。\n\n'
                        '[s]: https://e.com/ref "說明"\n[注意]: 這一行是內文\n', {})
        self.assertIn('<a href="https://e.com/ref" rel="noopener noreferrer">站</a>', out)
        self.assertIn('<a href="https://e.com/a" rel="noopener noreferrer">t</a>', out)
        self.assertIn("這一行是內文", out)
        self.assertNotIn("說明", out)
        self.assertNotIn("標題", out)
        for tag, attrs in tags_of(out):
            self.assertLessEqual(set(attrs), ALLOWED_ATTRS, out)


class LinksOutOfTheWiki(unittest.TestCase):
    """2027-01-01 實測：完整版裡往 Wiki 資料夾外面指的相對連結不該留成可以點的連結。"""

    def test_relative_link_that_climbs_out_of_the_wiki_is_plain_text(self):
        for address in ("../../../../etc/passwd", "../../../secret.txt", "/etc/passwd", "..%2F..%2F..%2Fetc/passwd",
                        "a/../../../../etc/passwd", "./../../../x"):
            out = bp.inline(f"[文字]({address}) 與 ![圖]({address})", {}, {})
            self.assertEqual([a for t, a in tags_of(out) if t == "a"], [], address)
            self.assertIn("文字", out)
            self.assertNotIn("etc/passwd", out.replace("&#x2F;", "/"))

    def test_links_that_stay_inside_the_wiki_are_kept(self):
        for address in ("附件/表.pdf", "../概念/圖.png", "../../assets/a.pdf", "./b.md", "#段落", "https://example.com/a/../b"):
            out = bp.inline(f"[文字]({address})", {}, {})
            self.assertEqual(len([a for t, a in tags_of(out) if t == "a"]), 1, address)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_PERSONAL_WIKI_TESTS_TEST_BUILD_PREVIEW_PY_477D46423D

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
  printf '%s\n' "personal-wiki：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "personal-wiki：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "personal-wiki：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "personal-wiki：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/personal-wiki/SKILL.md" && echo "personal-wiki installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
