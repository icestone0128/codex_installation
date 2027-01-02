# 44-Personal Style Loop Skill 安裝

> 2026-08-25 建立。以校準題與保留題的迴圈萃取個人寫作風格，三 Agent 共用版本。

## 這個 Item 解決什麼

「用我的語氣寫」是最常見、也最難驗收的要求。多數做法是把一疊舊文章丟給 AI 說「學這個」，
結果得到一個平均值，而且沒有任何方式判斷它到底有沒有變好。

本 Item 安裝 `personal-style-loop`，把「像不像我」變成可驗證的迴圈：

- **校準題**給 AI 的是當年的**點子或提綱**，真實發布的完整版本由使用者保留當對照。
  AI 拿到題目但拿不到答案，所以不能靠換句話說蒙混。
- **保留題**是還沒寫過的新點子，測規則能不能遷移到新情境，而不是只會仿寫看過的內容。
- **收斂式回饋**：先三選一（開場與口吻／結構與推進／用詞與觀點）→ 再二選一 →
  只追問一個具體句子 → 轉成可驗證規則。不問開放式的「哪裡不像」。

## 前置條件

- 已完成 README 設定表，知道 `{{SYNC_ROOT}}` 位置。
- **2～3 篇可完整閱讀的代表作品**。這是硬門檻，不是建議：沒有作品就跑不動，
  skill 本身會停下來要求補齊，不會用猜的開始。
- 素材放該專案本地的 `200_Reference/writing-samples/`，不集中到全域層。

## 三 Agent 共用契約

- **共用步驟**：全程是對話、閱讀與寫檔，三個 Agent 行為一致。
- **Codex adapter**：`$personal-style-loop`。不在規劃模式時，只提醒一次怎麼切過去（確切操作以當下介面為準），不重複催；使用者不切也可以繼續訪談，但在他確認計畫之前不寫任何檔。規劃模式只訪談、試寫與整理，不寫檔。
- **Claude adapter**：`/personal-style-loop`。使用原生選項式提問工具做收斂式追問。
- **AntiGravity adapter**：以自然語言觸發。
- **Fallback**：沒有選項式提問工具時改用編號純文字選項，不因此跳過收斂步驟。
- **驗證**：三個 Agent 共用 `SKILL.md` 的〈驗收標準〉作為唯一驗證契約。

## 安裝

複製文末「內建 Skill 完整安裝內容」的整段腳本執行。安裝前先依 README 設定 `{{SYNC_ROOT}}`；
package 只寫入共用主版本，Item 16 與 chezmoi 負責建立三個 Agent 的原生入口。

## 安裝後預檢

```bash
test -f "{{SYNC_ROOT}}/skills/personal-style-loop/SKILL.md" && echo "SKILL.md OK"
test -f "{{SYNC_ROOT}}/skills/personal-style-loop/references/style-library-schema.md" && echo "reference OK"
```

三個 Agent 都要能解析到同一份主版本；解析不到時看 Item 16，不要另外複製一份。

## 完整情境式提問

安裝後 skill 會自己跑這套分流，但先讀一遍能知道要準備什麼。
**一次只問一題，每題 2～3 個互斥選項，每個選項附一句白話說明，推薦項放第一個。**
已能從對話或檔案得到的答案不要重問。

### 入口：先確認要的是風格，不是工作方法

```text
你現在最想讓 AI 學會什麼？

1. 我的長期寫作風格 —— 讓 AI 用你的語氣寫，可持續校準
2. 一套會重複使用的工作方法 —— 判斷、步驟與停止條件
3. 我不確定，先描述問題
```

- 選 1 → 留在本 skill。
- 選 2 → 轉交 Item 11 `codex-skill-creator`，本 skill 不處理非寫作類工作方法。
  它會再往下問「我自己／身邊高手或團隊／公開專家」，選「身邊高手或團隊」時
  還會再問是「一位具體高手」還是「團隊共同流程」。
- 選 3 → 用**一句話**描述最近卡住的真實工作，再由 AI 推薦一條請你確認。
  若只是一次性潤稿或代寫，兩條都不走，直接把那件事做完。
- 回答的其實是「想讓 AI 知道我做過什麼、怎麼想」或「想把文章整理成查得到的資料」（不是語氣，也不是工作方法）
  → 轉交 Item 56 `personal-wiki`。同一批素材兩邊都想做時，第一輪先選一件。

### 第一層：這次要訓練哪一類寫作

```text
1. 社群貼文
2. 長篇內容
3. 工作溝通
```

### 第二層：依第一層答案再分一次

| 第一層 | 第二層 |
| :-- | :-- |
| 社群貼文 | 觀點型／故事型 |
| 長篇內容 | 電子報／教學文章 |
| 工作溝通 | 課程或社群公告／其他工作文字 |

同時想做很多類型時先選一種。不同任務的語氣與結構不同，混在第一輪會拉低判斷品質；
第一類穩定後再開第二類，規則可以複用大半。

### 素材盤點時的分類提問

每篇作品要確認兩件事——**角色**與**用途邊界**：

```text
這篇的角色是？

1. 學自己的聲音 —— 個人語氣、故事、觀點與常用結構的證據
2. 借鏡特定技法 —— 只拆可移植的結構、節奏或解釋方法
```

```text
這篇要怎麼歸類？

1. 代表現在的我 —— 收進素材庫
2. 有參考價值但已過時 —— 收進來但標「僅學結構」
3. 私密、臨時或不想被學 —— 排除
```

### Feedback Loop 的收斂式追問

**不要開放式問「哪裡不像」**，那會得到「就是感覺不對」。三層收斂：

```text
第一層 —— 這一版最不像你的是哪一塊？

1. 開場與口吻
2. 結構與推進
3. 用詞與觀點
```

| 第一層選了 | 第二層二選一 |
| :-- | :-- |
| 開場與口吻 | 開場方式／整體語氣 |
| 結構與推進 | 段落順序／觀點轉折 |
| 用詞與觀點 | 用字遣詞／立場強度 |

第三層只追問**一個**具體句子：「哪一句最明顯？你原本會怎麼寫？」
再把回饋轉成可驗證規則：

| 使用者回饋 | 可更新的規則 |
| :-- | :-- |
| 「這段讀起來像新聞稿。」 | 開頭改用自己碰到的具體場景，不先下結論。 |
| 「我平常不會用『值得注意的是』。」 | 把這類書面轉場詞列入禁用清單，改用口語接續。 |
| 「一段裡塞了三個專有名詞。」 | 每段最多留一個專有名詞，出現時緊接一句白話解釋。 |

不要把一次回饋直接升格成長期規則，先在下一輪校準或保留題驗證過再定案。

## 安全邊界

- 素材放進風格庫**之前**先去識別化：私人訊息、客戶資料、聯絡方式、付款與未公開價格、
  合約條款、未經同意的他人內容、公司機密。無法安全去識別化的作品就不要收。
- **校準題的正解不得放進風格庫或提示**。風格庫是 AI 讀得到的；正解一旦進去，
  校準題就失去驗證力。
- 本 skill 只學使用者自己的聲音。想借鏡他人技法時，只拆解可移植的結構、節奏與解釋方法，
  **不得宣稱能模仿該創作者，不得照抄原句**，不把對方身份寫進個人風格規則。
- **不得替使用者宣告觀點**。要判斷某段內容是不是他的真實立場時，停下來問他。
- 不承諾百分之百像本人。目標是在已定義情境下，穩定少犯使用者明確指出過的錯。

## 與既有 Item 的邊界

| 需求 | 用哪個 |
| :-- | :-- |
| 學使用者自己的寫作風格 | **本 Item**（`personal-style-loop`） |
| 去除 AI 腔、校正中國用語與半形標點 | Item 42 `speak-human-tw`。兩個都要跑時順序固定：先照個人風格寫完整篇，再跑它檢查 AI 腔；兩邊衝突時個人規則優先（個人規則明定要用的詞、句型或標點列進它的保護清單）。完整規則在內嵌 `SKILL.md`〈交稿順序〉 |
| 整理經歷、作品與觀點，做成可查的個人百科 | Item 56 `personal-wiki`。風格規則只管怎麼說，不存經歷與事實；寫稿需要一段經歷或一個數字時先查 Wiki，查不到就問本人 |
| 建立非寫作類的工作方法 skill | Item 11 `codex-skill-creator` |
| 單次潤稿或代寫 | 直接寫，不要為了產出 skill 而硬做 skill |

## 驗收

- 校準題的正解全程沒有進入 AI 的可見範圍。
- 每條規則都能指回某篇作品或某次使用者回饋；推測項標為待確認。
- 至少 1 題校準題通過使用者檢查、1 題保留題試寫並評估過。
- 使用者能說出「這一輪改了哪些規則、為什麼」。
- 進到建檔階段時，實際 `SKILL.md` 已寫入且能在新對話呼叫成功；否則明確標示尚未建檔。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`personal-style-loop`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- personal-style-loop ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "personal-style-loop：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "personal-style-loop：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/personal-style-loop"
lazypack_backup=""
lazypack_shipped='SKILL.md
agents/openai.yaml
references/style-library-schema.md'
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
    printf '%s\n' "personal-style-loop：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/personal-style-loop.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "personal-style-loop：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/personal-style-loop.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "personal-style-loop：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "personal-style-loop：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "personal-style-loop：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/personal-style-loop"
# personal-style-loop/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/personal-style-loop/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/personal-style-loop/SKILL.md" <<'AGENT_LAZYPACK_PERSONAL_STYLE_LOOP_SKILL_MD_0E95F5A366'
---
name: personal-style-loop
description: "想讓 AI 學你的語氣、訓練個人寫作風格，或覺得「這篇不像我」時使用。用校準題與保留題迴圈萃取。"
metadata:
  short-description: 訓練個人寫作風格迴圈
  version: "0.2.4"
  last-updated: "2027-01-01"
---

# 個人風格訓練迴圈（Personal Style Loop）

把「像不像我」從主觀感覺變成可驗證的迴圈：用你當年的點子當校準題、你手上的真實成品當答案，
比對落差、轉成規則、再測一次。目標不是百分之百像你，是讓 AI 在**已定義的情境**下，
穩定少犯你明確指出過的錯。

## 使用時機

- 想讓 AI 用你的語氣寫社群貼文、長文、電子報、講稿或工作溝通。
- AI 寫出來「就是不像你」，但你說不清楚差在哪。
- 你的 `200_Reference/writing-samples/` 需要建立可重複使用的規則，而不是每次臨場翻範例。
- 已經有個人寫作規則，想用新的落差再迭代一輪。

## 不適用情境

- **單次潤稿或代寫**：直接寫就好，不要為了產出 skill 而硬做 skill。
- **去除 AI 腔**：那是 `speak-human-tw` 的工作。本 skill 加的是你的聲音，不是移除 AI 味；
  兩者一起用時的順序見下面〈交稿順序〉。
- **模仿特定創作者或品牌 voice**：本 skill 只學使用者自己的聲音。想借鏡他人技法時，
  只能拆解可移植的結構、節奏與解釋方法，不得宣稱能模仿該創作者，也不得照抄原句。
- **建立非寫作類的工作方法 skill**：改用 `codex-skill-creator`。
- **整理經歷、作品與觀點，或做成可查的個人百科**：改用 `personal-wiki`。

## 和個人 Wiki 的分工

同一批素材可以拿去做兩件事，各有各的技能，第一輪只選一件：

| | 本 skill | `personal-wiki` |
| :-- | :-- | :-- |
| 管什麼 | 怎麼說：開場、結構、節奏、用詞 | 有哪些可查的經歷、作品、決定與當時的理由 |
| 產出 | 風格規則與個人寫作 skill | 第三人稱條目，標明公開或私人 |

- 風格規則不存經歷與事實。規則裡的例句只示範寫法，不當成事實來源。
- 試寫或正式寫稿需要一段經歷、一個數字或一個決定時：有 Wiki 就先查條目（私人條目的內容不寫進要公開的稿子）；查不到就問本人，不自己編，也不拿風格範例裡的舊事湊。
- Wiki 建好後，個人寫作 skill 的參考可以加一行指到 Wiki 的入口檔，不把條目內容抄進風格規則。

## 交稿順序

個人寫作 skill 和 `speak-human-tw` 都要跑的稿子，順序固定：

1. 先照個人風格寫完整篇。
2. 再跑 `speak-human-tw` 檢查 AI 腔。不能反過來，也不能只跑它就當成有了自己的聲音。
3. 兩邊衝突時，個人規則優先：個人規則明定要用的詞、句型或標點，即使在通用的 AI 腔清單上，也不改。交給 `speak-human-tw` 時把這些列進它的保護清單，並在它列出的修改清單裡逐項確認沒有被改掉。
4. 個人規則沒有提到的地方，照 `speak-human-tw` 的判斷。中文和英文字、數字之間留一個半形空白（「寫了 3 篇」「用 Notion」）也屬於這一類：個人規則沒有另外規定就留；使用者的素材原文、校準題與保留題的原稿不改。

這一節是這條順序的主版本；`speak-human-tw`〈邊界提醒〉只有一行指過來。

## 必要輸入

**啟動硬門檻：2～3 篇可完整閱讀的代表作品。** 沒有就不要開始。

- 不接受用三句話描述自己的風格代替作品——那不足以判斷開場、結構、節奏與用詞。
- 不接受只有摘要、標題或社群匯出 ZIP。要能完整讀到正文。
- 素材不足時，明說「目前做不出可信的版本」，請使用者先補齊，**不要用猜的開始**。

另外需要：

- 2～3 組校準題：當年的原始點子或提綱（給 AI）＋ 當年真的發布的完整版本（**你保留，不給 AI**）。
  手上只有 1 組時可以先跑，但要明說這一輪只是試跑：一題分不出「規則對了」和「剛好這一題像」，規則先不定案。
- 1～2 個保留題：還沒寫成完整內容的新點子，用來確認規則能帶到新情境。

## 判斷與工作流程

### 0. 入口分流：確認要的是風格，不是工作方法

被觸發時先確認方向。**一次只問一題，每題 2～3 個互斥選項，選項附一句白話說明。**

```text
你現在最想讓 AI 學會什麼？

1. 我的長期寫作風格 —— 讓 AI 用你的語氣寫，可持續校準
2. 一套會重複使用的工作方法 —— 判斷、步驟與停止條件
3. 我不確定，先描述問題
```

- 選 1 → 留在本 skill。
- 選 2 → 轉交 `codex-skill-creator`，本 skill 不處理非寫作類工作方法。
- 使用者回答的其實是「想讓 AI 知道我做過什麼、怎麼想」或「想把文章整理成查得到的資料」（不是語氣，也不是工作方法）
  → 轉交 `personal-wiki`，見〈和個人 Wiki 的分工〉。同一批素材兩邊都想做時，請他先選一件。
- 選 3 → 請使用者用**一句話**描述最近卡住的真實工作，再推薦其中一條並請他確認。
  若只是一次性潤稿或代寫，兩條都不走，直接把那件事做完。

### 1. 先確認目標情境

確認留在本 skill 後，往下分兩層。同樣一次一題。

```text
第一層 —— 這次要訓練哪一類寫作？

1. 社群貼文
2. 長篇內容
3. 工作溝通
```

第二層依第一層的答案問，每題只放 2 個選項：

| 第一層 | 第二層 |
| :-- | :-- |
| 社群貼文 | 觀點型／故事型 |
| 長篇內容 | 電子報／教學文章 |
| 工作溝通 | 課程或社群公告／其他工作文字 |

若工具會自動提供「其他」選項，不要再手動加一個同名的。

同時想做很多類型時，建議先選一種。不同任務的語氣與結構不同，混在第一輪會拉低判斷品質；
第一類穩定後再開第二類，規則可以複用大半。

### 2. 盤點並去噪素材

先請使用者移除私人訊息、客戶資料、電話、地址、付款資訊與未經同意的他人內容，再開始。
想保留、但裡面有個資的素材，先用 `deid` 在本機換成代號再放進素材庫；Agent 不讀原檔。

舊貼文散在社群平台上時，先用平台的官方匯出拿回自己的貼文，再從裡面挑 2～3 篇；
匯出時怎麼設定見 `{{SYNC_ROOT}}/knowledge/facebook-post-scraping.md`〈先試官方匯出〉。
匯出檔仍然不能整包當素材（見〈必要輸入〉）。

素材分類與 `use_for` / `do_not_use_for` 標註的完整 schema 見
`references/style-library-schema.md`。素材放該專案的 `200_Reference/writing-samples/`。

### 3. 建立 Style Harness

- 校準題 = 當年的點子／提綱。這一份交給 AI。
- 正解 = 當年真的發布的版本。**由使用者保留，絕對不得放進本輪 `references`、提示或對話。**
  AI 看過答案後只會換句話說，校準題就失效了。
- 保留題 = 沒有標準答案的新點子，測規則能不能遷移。
- 一輪只訓練一類寫作，但同一類裡的校準題要取不同題材或不同切入方式（例如一題講親身經歷、
  一題講對某件事的看法、一題教一個做法）。幾題都是同一種，規則只會在那一種場合像你。

### 4. 整理初版規則並試寫

只根據 `references` 整理規則草案，至少涵蓋：常見開場與敘事視角、段落推進與觀點轉折、
用詞語氣與節奏、適合與不適合的表達、**仍缺證據需要確認的地方**。另外看三個容易漏的面向，
作品裡看得出來才寫，看不出來就列進待確認，不猜：

- **幽默**：用不用、用哪一種（自嘲、反差、冷的），通常放在哪裡；完全不用也是一條規則。
- **確定程度**：講看法時多肯定——直接下結論、先講條件再下結論，還是常留餘地；哪些題目他會明說不確定。
- **引用習慣**：引不引別人的話或數據、怎麼帶出來（先講自己的再引、還是用引文開場）、標不標出處。

規則草案另開一欄「**從不用的詞**」：作品裡一次都沒出現、而 AI 常寫的詞與句型，以及使用者明說不用的。
這一欄只收有證據的（整批作品都沒出現，或他親口說過），和 `speak-human-tw` 的通用清單分開記。

用校準題試寫。每篇草稿後列出：用了哪些規則、哪裡仍不確定。

### 5. 跑 Feedback Loop

請使用者把草稿與他保留的真實版本左右對照。**收斂式追問，不要開放式問「哪裡不像」**：

1. **先三選一**：

   ```text
   這一版最不像你的是哪一塊？

   1. 開場與口吻
   2. 結構與推進
   3. 用詞與觀點
   ```

2. **再二選一**，縮小到該組其中一項：

   | 選了 | 二選一 |
   | :-- | :-- |
   | 開場與口吻 | 開場方式／整體語氣 |
   | 結構與推進 | 段落順序／觀點轉折 |
   | 用詞與觀點 | 用字遣詞／立場強度 |

3. **只追問一個**具體句子或段落：「哪一句最明顯？你原本會怎麼寫？」
4. 把回饋轉成可驗證規則，寫進規則草案。例如：

   | 使用者回饋 | 可更新的規則 |
   | :-- | :-- |
   | 「這段讀起來像新聞稿。」 | 開頭改用自己碰到的具體場景，不先下結論。 |
   | 「我平常不會用『值得注意的是』。」 | 把這類書面轉場詞列入禁用清單，改用口語接續。 |
   | 「一段裡塞了三個專有名詞。」 | 每段最多留一個專有名詞，出現時緊接一句白話解釋。 |

規則必須來自作品或使用者明確回饋。沒有證據的推測標成待確認，不要當成已定案。
**不要把一次回饋直接升格成長期規則**，先在下一輪校準或保留題驗證過再定案。

每輪都要說清楚本輪改了哪些規則，不要默默改稿。更新後用同一批校準題重寫。

### 6. 用保留題驗證

校準題通過後，先把 `references` 擴充到 5～10 篇、累積至少 3 個校準題，再用保留題試寫。
擴充後可以選做一次計數，當成規則的佐證：從作品裡抽二十段左右，數平均句長與問句比例，寫進規則草案並註明是從哪幾篇數的；試寫稿差太多時就有數字可以對。數字只當佐證，不當成要湊到的目標。

- 保留題反覆出錯 → 找出原因，回到步驟 5。
- 保留題也符合期待 → 才整理成第一版個人寫作 skill。

### 7. 建檔，不要停在 brief

先把驗證過的規則寫成一份寫作 brief 給使用者確認，段落固定，缺哪一段就寫「還沒有」，不省略：

1. 寫哪一種稿、給誰看（步驟 1 選的那一類）。
2. 什麼時候用這份規則、什麼時候不用。
3. 參考清單：每篇 `references` 的來源位置與「可以學什麼／不要學什麼」，只列位置，不貼原文。
4. 規則：開場、結構、節奏、用詞，各條附出處（哪篇作品或哪次回饋）。
5. 不用的說法：〈從不用的詞〉那一欄，加上使用者明說要避免的句型。
6. 交稿前自查：每次寫完要逐項對的短清單（從規則裡挑最常犯的幾條）。
7. 還沒驗證的假設：只出現過一次的回饋、看不出來而列為待確認的面向。

brief 確認後交給 `codex-skill-creator` 建立實際的個人寫作 skill，並依它的流程完成命名與驗證。
使用者只想要 brief 時可以停，但必須明說「尚未建立可調用的 skill」，不得回報完成。交接時注意三件事：

- **不重跑訪談，直接跑基準。** 路線已經定了（學的是使用者自己），brief 也確認過，所以跳過它的來源分流與首次訪談，從 `codex-skill-creator/SKILL.md`〈Baseline And Harness〉開始：拿一題校準題，先不帶規則寫一次當基準，再帶規則寫一次，兩份交給使用者和他保留的正解對照。保留題當它的第二個測試。
- **技能裡只放規則與索引，作品原文留在素材資料夾。** 個人寫作 skill 的 `references/` 放規則、不用的說法與「哪一篇在哪裡、學什麼」的索引；完整作品、未發表的草稿與校準題的正解留在專案的 `200_Reference/writing-samples/` 或使用者手上，不整包複製進技能。
- **個人寫作 skill 算個人專用，不進公開安裝包。** 它帶著個人的語氣與身份，和其他個人專用技能同一類：建好後不加進同步腳本的 `SECTIONS`，也就不會做成 LazyPack 內嵌。依據與 `references/`、`assets/` 逐檔判斷能不能公開的做法，在 `codex-skill-creator/SKILL.md`〈Workflow〉第 8 步「Before that sync, go through `references/` and `assets/` file by file」那一條；Obsidian 的鏡像照它的流程。

建檔前若還在規劃模式，brief 最後附上交接紀錄（格式見
`../cross-device-sync/references/agent-execution-compatibility.md`〈Plan-Mode Handoff〉），
另外列出每篇 `references` 的來源位置與 Style Harness 的題目。**使用者保留的正解不得寫進交接紀錄。**
只貼在對話裡的作品，若新對話裡找不到，請使用者重新提供，不要憑摘要重建原文。

## 輸出格式

每輪交付：

1. `references` 清單，每篇標註可以學什麼／不要學什麼。
2. Style Harness：校準題與保留題清單。
3. 個人風格規則草案，含「仍待驗證」區。
4. Feedback Loop 紀錄：AI 的落差 → 使用者的修正 → 規則怎麼更新。
5. 下一輪最值得處理的一個落差。

草稿寫進該專案的 `100_Todo/drafts/` 對應子資料夾，不要只留在對話裡。

跨專案共用的那一份不另開新位置：個人寫作規則的主版本在 `{{SYNC_ROOT}}/knowledge/`（檔名查 `agent-execution-strategy.md`〈主題主版本表〉的「個人寫作風格」列；沒有這一列才新建並登記），歸納過程與各輪草稿放同資料夾的 `personal-style-drafts/`。已有主版本時這一輪是改它，不是再寫一份；它屬於個人內容，不進公開安裝包。

## 停止條件

- **代表作品不足 2 篇，或只有摘要**：停止，說明做不出可信版本，請使用者補素材。
- **使用者想用「描述風格」取代作品**：停止並說明為什麼不夠。
- **素材含未去識別化的個資、客戶資料、未公開價格或合約**：停止，先匿名化。
- **使用者要求模仿特定創作者或品牌**：停止，說明本 skill 只學他自己的聲音。
- **要判斷某段內容是不是使用者的真實觀點**：停止並問他。**你不能替他宣告觀點。**
- **規則之間互相矛盾**：停止並把矛盾攤開讓使用者裁決，不要自己選一邊。

## 驗收標準

- 校準題的正解全程沒有進入 AI 的可見範圍。
- 每一條規則都能指回某篇作品或某次使用者回饋；推測項明確標為待確認。
- 至少 1 題校準題通過使用者檢查；這一輪只跑了 1 題校準題時，回報標明是試跑，規則沒有定案。
- 至少 1 題保留題試寫過，且結果有被評估。
- 使用者能說出「這一輪改了哪些規則、為什麼」。
- 若已進到步驟 7，實際 `SKILL.md` 已寫入且能在新對話呼叫成功；否則明確標示尚未建檔。

## 三 Agent 執行

- **共用步驟**：本 skill 全程是對話、閱讀與寫檔，三個 Agent 行為一致。
- **Codex adapter**：`$personal-style-loop`。Codex 不在規劃模式時，提醒使用者一次怎麼切到規劃模式（用 Codex 的模式切換；確切操作以當下介面為準），不重複催；使用者不切也可以繼續訪談，但在使用者確認計劃之前不寫任何檔。規劃模式只訪談、試寫與整理，不寫檔。brief 確認後把它連同交接紀錄當作最終方案送出，請使用者按「是，執行此計劃」開始建檔，不用手動切換模式；收到執行訊息先照交接紀錄重讀原檔。
- **Claude adapter**：`/personal-style-loop`。使用原生選項式提問工具進行收斂式追問。若在 Claude Code 規劃模式中核准時選了清除上下文，同樣先照交接紀錄重讀原檔。
- **AntiGravity adapter**：以自然語言觸發。無選項式提問時，改列編號選項請使用者回覆編號。
- **Fallback**：任何 Agent 沒有選項式提問時，一律改用編號純文字選項，不因此改變流程或跳過收斂步驟。
- **驗證**：三個 Agent 都以本檔的〈驗收標準〉為唯一驗證契約。
AGENT_LAZYPACK_PERSONAL_STYLE_LOOP_SKILL_MD_0E95F5A366

# personal-style-loop/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/personal-style-loop/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/personal-style-loop/agents/openai.yaml" <<'AGENT_LAZYPACK_PERSONAL_STYLE_LOOP_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "Personal Style Loop"
  short_description: "Train and calibrate the user's own writing voice"
  default_prompt: "Use $personal-style-loop to extract and calibrate my personal writing style from real samples."
AGENT_LAZYPACK_PERSONAL_STYLE_LOOP_AGENTS_OPENAI_YAML_DEB9755D27

# personal-style-loop/references/style-library-schema.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/personal-style-loop/references/style-library-schema.md")"
cat > "{{SYNC_ROOT}}/skills/personal-style-loop/references/style-library-schema.md" <<'AGENT_LAZYPACK_PERSONAL_STYLE_LOOP_REFERENCES_STYLE_LIBRARY_SCHEMA_MD_850A5E2B7B'
# 風格素材庫 schema 與去噪規則

`200_Reference/writing-samples/` 的檔案格式與篩選規則。素材放**該專案本地**的
`200_Reference/writing-samples/`，不集中到全域層——不同專案的語域不同。

## 素材分類

第一輪只收 2～3 篇。校準通過、方向確認後，才擴充到 5～10 篇。
寧可少量高品質，不要把整包歷史貼文直接交給 AI。

| 類別 | 處理方式 |
| :-- | :-- |
| 仍然像現在的自己 | 列為 `references` 候選 |
| 寫法值得學、內容已過期 | 收進來但標「只借結構」，時效資訊與行動呼籲都不學 |
| 私人、一次性、純通知，或本人不希望被模仿 | 不收進素材庫 |

挑代表作不只看互動數。按讚、分享最多的那幾篇，常常是題目剛好碰上時事，或寫法迎合了平台，
不一定是最像本人的。優先挑本人覺得「這篇最能說明我怎麼想、怎麼講」的；互動數只在兩篇
難以取捨時當參考。

## 每篇的角色標註

| 角色 | 用法 | 邊界 |
| :-- | :-- | :-- |
| `學自己的聲音` | 個人語氣、故事、觀點與常用結構的證據 | 無 |
| `借鏡特定技法` | 只拆解可移植的結構、節奏或解釋方法 | **不宣稱能模仿該創作者，不照抄原句，不把對方身份寫進個人風格規則** |

## 檔案格式

每篇作品一個 `.md`，命名 `YYYY-MM-DD_簡短主題.md`，開頭加 frontmatter：

```markdown
---
role: 學自己的聲音        # 或：借鏡特定技法
type: 故事型觀點          # 貼文／電子報／教學文／講稿／工作溝通…
source: 已發布            # 已發布／草稿／內部文件
use_for:
  - 用親身經歷當開頭的方式
  - 把失敗經驗整理成步驟的寫法
do_not_use_for:
  - 文中已失效的日期、價格與活動
  - 當時的報名或購買呼籲
---

（作品全文）
```

`use_for` 與 `do_not_use_for` 都要寫。只寫「這篇很好」對規則萃取沒有幫助——
要說清楚**這篇證明了什麼**，以及**哪部分不該被一起學走**。

## 去識別化

放進素材庫**之前**移除：

- 私人訊息與對話紀錄
- 客戶名稱、聯絡方式、地址、電話
- 付款、報價、未公開價格與合約條款
- 未經同意的他人內容與可識別資訊
- 公司機密與尚未公開的計畫

無法安全去識別化的作品就不要收。素材庫會被反覆讀取，一次疏漏會長期存在。

## 校準題的隔離

校準題的**正解**（當年真的發布的完整版本）**不得放進素材庫**。

素材庫是 AI 讀得到的；正解一旦進去，AI 就是在換句話說已知答案，校準題失去驗證力。
正解由使用者自己保留，只在 Feedback Loop 的人工對照時使用。

同理，保留題的任何草稿或半成品也不要放進素材庫。

## 維護

- 素材過時或不再代表使用者時，改標「僅學結構」或移除，不要放著累積。
- 新增素材後，下一輪要重跑校準題——素材變了，規則可能要跟著變。
- 素材庫與規則不一致時，以素材為準：規則來自作品，不是反過來。
AGENT_LAZYPACK_PERSONAL_STYLE_LOOP_REFERENCES_STYLE_LIBRARY_SCHEMA_MD_850A5E2B7B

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
  printf '%s\n' "personal-style-loop：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "personal-style-loop：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "personal-style-loop：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "personal-style-loop：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/personal-style-loop/SKILL.md" && echo "personal-style-loop installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
