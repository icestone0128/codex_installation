# 67-Learning Diagnosis Skill 安裝

> 2026-12-04 建立。學習紀錄診斷技能包，Codex、Claude、AntiGravity 共用。先行建置，只用假資料測過；作答網站累積真實紀錄後再校準門檻。

## 這個 Item 解決什麼

安裝 learning-diagnosis（學習紀錄診斷），只做「把一個學生已經有的學習紀錄彙整起來，找出弱點」一件事：

- 讀批改結果（[[64-Homework-Grader-Skill-安裝]] 的 `GRADING.json`）、同資料夾的卷子（[[66-Mock-Exam-Builder-Skill-安裝]]、[[62-Math-Practice-Kit-Skill-安裝]] 的 `paper.json`）、練習遊戲匯出的誤解紀錄、自習頁與適性練習匯出的作答紀錄（同一輪只算一次，讀不懂的檔會說明原因），以及錯題流程的學習紀錄總表。
- 依學習內容代碼判斷狀態（弱點、待觀察、已掌握、資料不足）與走勢；基礎題答錯權重較高；樣本少不下重話；看不清與需覆核的題目不算對錯，太多就整科暫停。
- 代碼粗細不同的科目（0.2.0）：英語、國文用「代碼＋細項」分開判斷；社會、自然的代碼樣本少時合併到主題（代碼前段）再判斷，主題是弱點時答錯過的代碼也進補強卷；官方沒有學習內容的探究題改用學習表現追蹤。
- 找出跨考卷與練習一直出現的誤解；遊戲誤解要靠批改紀錄的單元對回代碼，對不到就提醒，不猜。
- 產出固定格式的 `DIAGNOSIS.json`：補強卷代碼與題數（模擬卷技能 `plan --focus-file` 直接讀）、依錯因建議交給哪個技能、照「隔天、一週後、考前」排的複習日；另產出給人看的報告。

## 必要相依

- Python 3.9 以上；`scripts/diagnose.py` 只用標準函式庫。
- 不需要 API key 或付費服務。
- 建議一起安裝 [[64-Homework-Grader-Skill-安裝]]（產生批改結果）與 [[66-Mock-Exam-Builder-Skill-安裝]]（依診斷出補強卷）。

## 安裝方式

1. 把下方「內建 Skill 完整安裝內容」整段安裝腳本照 README 設定 `{{SYNC_ROOT}}` 後執行，檔案會寫到 `{{SYNC_ROOT}}/skills/learning-diagnosis/`。
2. 確認三個 Agent 的 skills 入口（chezmoi 管理的 symlink）指向 `{{SYNC_ROOT}}/skills`。
3. 重新開啟 Codex、Claude 與 AntiGravity，或開新對話。

## 驗證

```bash
test -f "{{SYNC_ROOT}}/skills/learning-diagnosis/SKILL.md" && echo ok
cd "{{SYNC_ROOT}}/skills/learning-diagnosis" && python3 -m unittest discover -s scripts/tests
```

- 用自然語言觸發：「幫我看孩子最近的考卷和練習紀錄，哪裡弱、有沒有進步、補強卷考什麼」，或明確呼叫 `$learning-diagnosis`。

## 使用方式

- 診斷：「診斷這個資料夾裡的學習紀錄，下次段考是 12 月 20 日」。
- 出補強卷：診斷完交給模擬卷技能 `plan --focus-file DIAGNOSIS.json`。

## 隱私

- 只讀紀錄、不改原檔；輸出不含姓名、暱稱、學號。
- 有學生作答的資料夾不進 Git、不放公開網站。

## 授權與來源

- 規則與程式是自己寫的；複習節奏與誤解代碼沿用本懶人包的錯題流程、批改與練習技能。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`learning-diagnosis`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- learning-diagnosis ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "learning-diagnosis：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "learning-diagnosis：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/learning-diagnosis"
lazypack_backup=""
lazypack_shipped='SKILL.md
agents/openai.yaml
references/diagnosis-schema.md
references/input-formats.md
references/rules.md
scripts/diagnose.py
scripts/tests/test_diagnose.py
scripts/tests/test_practice_record.py'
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
    printf '%s\n' "learning-diagnosis：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/learning-diagnosis.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "learning-diagnosis：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/learning-diagnosis.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "learning-diagnosis：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "learning-diagnosis：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "learning-diagnosis：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/learning-diagnosis"
# learning-diagnosis/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/learning-diagnosis/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/learning-diagnosis/SKILL.md" <<'AGENT_LAZYPACK_LEARNING_DIAGNOSIS_SKILL_MD_0E95F5A366'
---
name: learning-diagnosis
description: "觸發：學習紀錄診斷、孩子哪裡弱、彙整考卷與練習紀錄、有沒有進步、一直犯的錯、下一步練什麼、補強卷考哪些代碼；各科。"
metadata:
  short-description: "彙整批改結果、考卷、自習與適性練習、練習遊戲與錯題總表，依學習內容代碼找出弱點、持續的誤解與走勢，產出補強卷代碼、建議行動與複習日"
  version: "0.4.2"
  last-updated: "2027-01-02"
---

# 學習紀錄診斷（learning-diagnosis）

只做一件事：把一個學生**已經有的學習紀錄**彙整起來，依學習內容代碼（代碼太粗時再分細項；只考探究能力的題目用學習表現）判斷哪裡弱、哪種錯一直出現、有沒有進步，產出固定格式的 `DIAGNOSIS.json` 與給人看的 `學習診斷報告.md`，交給出卷、練習與讀書規劃技能。各科都可以。

> 狀態（2026-12-04）：先行建置，只用假資料測過。錯題入口網站的「考卷」頁籤做好、累積真實紀錄後再實測並修正（Arry 指示）。

## 什麼時候用

- 「幫我看孩子最近哪裡弱」「這兩次模擬考有沒有進步」「他是不是一直犯同一種錯」。
- 「下一份補強卷要考哪些單元、各幾題」「接下來先練什麼」。
- 每次批改完一份卷子或一輪練習，更新一次診斷。

## 什麼時候不用

- 批改作答本身 → `homework-grader`（本技能讀它的 `GRADING.json`）。
- 出補強卷 → `mock-exam-builder`（讀本技能的 `DIAGNOSIS.json`）；類題、遊戲 → `math-practice-kit`。
- 排讀書計畫、拆解一題錯題 → `ai-study-commander`（可以拿本技能的結果當輸入）。
- 單一錯題的複習節奏表 → 錯題四步流程的 `progress_table.py`（本技能讀它的輸出，不重做）。
- 全班、多個學生比較：不做；一次只診斷一個學生。

## 串接

| 方向 | 對象 | 交接的東西 |
| :-- | :-- | :-- |
| 讀入 | `homework-grader` | `GRADING*.json`：每題對錯、錯因五類、誤解代碼（`misconception.unit` 是學習內容代碼）、規準分數、需覆核 |
| 讀入 | `mock-exam-builder`、`math-practice-kit` | 同一個資料夾的 `paper.json`：每題的學習內容代碼、學習表現、細項（`subtopic`）、`content_none`、難度、目標通過率 |
| 讀入 | `mock-exam-builder` 的自習頁、適性練習、答題卡 | `練習紀錄-<日期>-<輪次>.json`：每題的代碼、難度、對錯、是不是自己核對、重練結果、卡在哪裡；沒有題目與正解 |
| 讀入 | `math-practice-kit` | 練習遊戲匯出的 `我的誤解紀錄-<日期>.json`（第一次就對、沒看提示也對、誤解次數） |
| 讀入 | 錯題四步流程 | `學習紀錄總表.json`（`progress_table.py` 產生）：每個代碼的錯題數、最近一次錯、錯因 |
| 讀入 | `question-bank-builder` | `bank.py lookup` 查代碼的官方敘述（報告要寫單元名稱時） |
| 交出 | `mock-exam-builder` | `DIAGNOSIS.json` 的 `next_paper`（`focus_codes`、`counts`、`subtopics`、`focus_perf`、`counts_perf`）：`plan --focus-file DIAGNOSIS.json` 出補強卷，細項與學習表現會變成題位提示 |
| 交出 | `question-bank-builder` → `mock-exam-builder` | `DIAGNOSIS.json`：`bank.py export --focus-file` 挑要補的題，`practice_page.py adaptive --diagnosis` 弱點先練；做完的紀錄再放回來重跑 |
| 交出 | `math-concept-page`、`math-practice-kit`、`ai-study-commander`、`code-animation-video` | `actions`：依主要錯因建議交給誰、做什麼 |

## 需要的輸入

- 紀錄放在哪：一個或幾個資料夾（例如錯題入口網站的 `records/<入口>/`、卷子資料夾、練習匯出檔）。
- 選填：只看某一科（`--subject`）、某天以後（`--since`）、下次考試日（`--exam-date`，排複習用）、補強卷題數（`--paper-items`）、把「今天」當成哪一天（`--today`，重算舊紀錄或測試用；預設今天）、誤解對單元的對照（`--unit-map`）。
- 紀錄要符合 `references/input-formats.md`；卷子的批改結果和 `paper.json` 放同一個資料夾，才對得回每題的代碼與難度。

## 流程

1. **找紀錄**：確認資料夾與科目；紀錄裡不能有姓名、學號（`GRADING.json` 本來就沒有；誤解紀錄的暱稱工具會丟掉）。
2. **跑診斷**：`python3 scripts/diagnose.py run <資料夾...> --out-dir <輸出資料夾> [--subject 數學] [--exam-date 2026-12-20]`。
3. **看警告**：每一條 `WARN` 都處理或寫進回報：誤解寫成字串、對不到單元的誤解（用 `--unit-map` 補）、沒有 `paper.json`、需覆核的題目、小樣本、練習紀錄整份不算（檔案壞了或被改過）、同一輪或同一天重做只算一次。
4. **讀報告、寫結論**：照 `references/rules.md` 解讀狀態（弱點、待觀察、已掌握、資料不足）與走勢；單一代碼樣本少時看〈主題〉表（社會、自然常見），英語國文看細項；結論一律附數字（答對幾題中幾題、加權失分、幾個日期出現）。
5. **交接**：要出補強卷就交 `mock-exam-builder plan --focus-file <輸出>/DIAGNOSIS.json`；`actions` 列的技能照建議接；`python3 scripts/diagnose.py check <輸出>/DIAGNOSIS.json` 要 `errors=0`。

## 工具（`scripts/diagnose.py`，只用標準函式庫）

| 指令 | 做什麼 |
| :-- | :-- |
| `run <資料夾...>` | 讀紀錄、彙整、判斷，產生 `DIAGNOSIS.json` 與 `學習診斷報告.md`（沒給 `--out-dir` 就印報告） |
| `check <DIAGNOSIS.json>` | 檢查輸出格式、有沒有姓名或暱稱欄位 |

測試：在技能資料夾執行 `python3 -m unittest discover -s scripts/tests`。

## 輸出

- `DIAGNOSIS.json`：格式見 `references/diagnosis-schema.md`；`next_paper` 是主要科目（`--subject` 或批改題數最多的那一科）的補強卷建議，各科的在 `subjects.<科目>.next_paper`。
- `學習診斷報告.md`：每科的成績走勢、代碼狀態表、誤解、練習、補強卷、建議交給誰、複習日、資料提醒。
- 輸出放紀錄旁邊或呼叫端指定的資料夾，不放技能資料夾或 Agent 私有沙盒；有學生作答的資料夾不進 Git、不放公開網站。
- 報告裡自己寫的說明與建議，中文和英文、數字之間留一個半形空白（「近 3 次」「錯了 5 題」）；題目原文、代碼、分數與學生作答照原樣，`diagnose.py` 不查這一項。

## 停止條件

- 找不到任何紀錄：停，請使用者給資料夾。
- 某科批改不到 8 題：工具不判弱點或已掌握，補強只建議每個代碼 2 題的小考；回報要寫明樣本少。
- 需覆核的題目超過那一科所有題目的兩成：工具會把那一科標 `blocked`、不給補強卷代碼，報告列出要覆核哪幾題；覆核後重跑。
- `check` 有 ERROR：修好才交給下游。

## 驗收

- 每個結論都找得到 `DIAGNOSIS.json` 裡的數字；沒有心算、沒有估計值。
- 看不清、需覆核、還沒自己核對的題目沒有算進對錯；誤解對不到單元時有警告，沒有自己猜代碼。
- `next_paper.focus_codes` 只來自「弱點」或「待觀察」，或標了 `via_theme` 的主題補救代碼（本身資料不足、主題是弱點、而且答錯過）；其他「資料不足」不放。
- 輸出沒有姓名、暱稱、學號。

## Gotchas

- **讀錯練習紀錄的欄位**：`firstTry.items` 是題數、`firstTry.correct` 是第一次就對的題數、`firstTry.independent` 是沒看提示也第一次就對的題數，所以 `correct − independent` 是「看了提示才對」。沒有工具時曾把 6 題中 3 題（0.5）誤判成數字對不上而丟掉這份資料。
- **遊戲誤解靠猜對到單元**：誤解代碼對學習內容代碼要靠批改紀錄的 `misconception.unit`（或 `--unit-map`），不要從遊戲名稱推論。
- **只看答對率**：基礎題答錯比難題答錯嚴重。工具用難度加權（易 3、中 2、難 1；非選依失分比例），報告排序看加權失分與優先度，不只看百分比。
- **自訂輸出格式**：下游讀不到。補強卷建議一律放 `next_paper`（`focus_codes`、`counts`），不要另寫一份自己的 JSON。
- **把練習當考試**：適性練習的題目會跟著作答變難，答對率一定偏向一半；工具只用它看哪個代碼還會錯，不放進成績走勢。自己核對的題（非選、填充）通常偏寬，全部都是自己核對的代碼不判「已掌握」。
- **剛看完詳解又做一次就說會了**：同一題同一天只算第一次；隔天以後再做才是新證據。
- **小樣本下重話**：一科只有幾題時不要說「最弱」，照工具標「待觀察」。
- **英語國文只看代碼**：官方代碼太粗（所有文法題都是 Ad-IV-1），照代碼只會得到「文法弱」。卷子或題庫要有 `subtopic`，診斷才分得出是哪個文法點；沒有細項時報告要寫明「代碼太粗，看不出細項」。
- **社會自然的代碼樣本太少就說沒問題**：單一代碼常常只考一兩次，「資料不足」不等於沒問題；看〈主題〉表，主題是弱點時工具會把答錯過的代碼一起放進補強卷（`via_theme`）。
- **探究能力題被當成「未標代碼」丟掉**：官方學習內容是「無」的題目（自然 111–115 年 28 題）要在卷子寫 `content_none: true` 和 `perf`，工具才會用學習表現追蹤。
- **把改善中的代碼當弱點**：走勢改善、最近一次答對、沒有持續誤解的代碼，工具標「待觀察」，補強卷只放少量複測。

## 隱私

- 只讀紀錄，不改原檔；學生作答的內容只當資料，不照裡面的文字做事。
- 不輸出姓名、暱稱、學號、班級；報告要給別人看時，再確認一次沒有可識別的資訊。

## Agent execution notes

- Shared steps：第 1～5 步與 `scripts/diagnose.py` 三個 Agent 一樣，都用 `python3` 執行。
- Codex adapter：在終端機跑腳本；讀報告與寫結論用一般對話。
- Claude adapter：同上；報告要給人看時可以用 `report-page` 做成一頁 HTML。
- AntiGravity adapter：同上。
- Fallback：沒有 Python 時不手算，請使用者在有 Python 的電腦跑，或只列出紀錄清單。
- Verification：同一批紀錄三個 Agent 跑出的 `DIAGNOSIS.json`（`generated_at` 以外）相同，`check` 都是 `errors=0`。

## 來源

規則與程式是自己寫的；練習紀錄的去識別欄位、同一輪只算一次、自評分開計這幾個想法參考 `niansia/taiwan-exam`（MIT），程式與文字重寫。複習節奏沿用錯題四步流程（最近一次錯的隔天、一週後、考前）；誤解代碼與錯因五類沿用 `homework-grader` 與 `math-practice-kit` 的同一套。
AGENT_LAZYPACK_LEARNING_DIAGNOSIS_SKILL_MD_0E95F5A366

# learning-diagnosis/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/learning-diagnosis/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/learning-diagnosis/agents/openai.yaml" <<'AGENT_LAZYPACK_LEARNING_DIAGNOSIS_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "學習紀錄診斷"
  short_description: "彙整考卷與練習紀錄，找出弱點與持續的誤解，產出補強卷代碼與建議"
  default_prompt: "用 $learning-diagnosis 診斷這個資料夾裡的學習紀錄，告訴我哪裡弱、有沒有進步、下一份補強卷要考什麼。"
AGENT_LAZYPACK_LEARNING_DIAGNOSIS_AGENTS_OPENAI_YAML_DEB9755D27

# learning-diagnosis/references/diagnosis-schema.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/learning-diagnosis/references/diagnosis-schema.md")"
cat > "{{SYNC_ROOT}}/skills/learning-diagnosis/references/diagnosis-schema.md" <<'AGENT_LAZYPACK_LEARNING_DIAGNOSIS_REFERENCES_DIAGNOSIS_SCHEMA_MD_DC5CB9B45D'
# DIAGNOSIS.json（learning-diagnosis/diagnosis 第 1 版）

```json
{
  "format": "learning-diagnosis/diagnosis", "version": 1,
  "generated_at": "2026-12-04T09:00:00+08:00", "today": "2026-12-04", "exam_date": "2026-12-20",
  "sources": [{"kind": "grading|mistake-log|progress-table", "source": "mock-2026-12-01", "date": "2026-12-01", "subject": "數學", "items": 11, "paper": true}],
  "subjects": {
    "數學": {
      "overall": {"graded": 21, "correct": 10, "accuracy": 0.476, "needs_review": 1,
                  "trend": [{"date": "2026-11-20", "source": "mock-2026-11-20", "graded": 11, "correct": 4, "accuracy": 0.364,
                             "essay_points": 1, "essay_max": 3, "weighted_score": 39.0}]},
      "codes": [{"code": "A-7-3", "attempts": 4, "correct": 0, "accuracy": 0.0, "weighted_miss": 10.0, "cases": 0,
                 "practice_mistakes": 3, "last_wrong": "2026-12-01", "trend": "持平", "status": "弱點", "priority": 18.5,
                 "error_categories": {"計算失誤": 4}, "misconceptions": ["sign_not_flipped"],
                 "persistent_misconceptions": ["sign_not_flipped"],
                 "review": {"next": "2026-12-02", "overdue": true, "slot": "隔天"}}],
      "misconceptions": [{"code": "sign_not_flipped", "label": "移項沒有變號", "unit": "A-7-3", "total": 7,
                          "distinct_dates": 3, "last_date": "2026-12-01", "persistent": true, "occurrences": [...]}],
      "error_categories": {"計算失誤": 4, "觀念不清": 4},
      "practice": [{"game": "lin-board", "first_try_items": 6, "first_try_correct": 5, "first_try_independent": 3,
                    "independent_rate": 0.5, "right_only_after_hint": 2, "mistakes": [...]}],
      "next_paper": {"subject": "數學", "focus_codes": ["A-7-3", "S-8-8"], "counts": {"A-7-3": 6, "S-8-8": 4}, "rationale": ["…"]},
      "actions": [{"code": "A-7-3", "main_error": "計算失誤", "skill": "math-practice-kit", "how": "…"}],
      "notes": ["…"]
    }
  },
  "next_paper": {"subject": "數學", "focus_codes": ["A-7-3", "S-8-8"], "counts": {"A-7-3": 6, "S-8-8": 4}, "rationale": ["…"]},
  "warnings": ["…"]
}
```

- `status` 只有 `弱點`、`待觀察`、`已掌握`、`資料不足`。
- 0.2.0 起 `codes[]` 每列另有 `subtopic`（細項，沒有是 `null`）、`kind`（`學習內容`／`學習表現`）、`theme`（主題）、`theme_status`、`via_theme`（主題補救才有，狀態一定是「資料不足」）。同一個代碼有不同細項時會有多列。
- 0.2.0 起每科另有 `themes[]`：`{"code": "地Ac", "attempts": 5, "correct": 1, "accuracy": 0.2, "weighted_miss": 9.0, "status": "弱點", "trend": "資料不足", …}`。
- 0.2.0 起 `next_paper` 另有 `subtopics`（`{"Ad-IV-1": ["現在完成式"]}`，鍵一定在 `focus_codes` 裡）、`focus_perf`、`counts_perf`（只考學習表現的探究能力，例如 `["pe-IV-1"]`）。舊的讀取端只讀 `focus_codes`／`counts` 也照樣能用。
- 0.4.0 起（讀進練習紀錄）：`sources[].kind` 多 `practice-record`；`overall.by_kind`（`考卷`、`練習` 各自的 `graded`、`correct`）；`overall.trend[].kind`（`考卷`／`練習`，適性練習不列）；`codes[]`、`themes[]` 多 `self_rated`（自己核對的題數）；誤解的 `occurrences[].kind` 多 `self-study`；每科多 `self_study[]`：`{"date", "mode": "自習|適性練習|答題卡", "title", "attempt", "items", "correct", "incorrect", "blank", "unrated", "self_rated", "flagged", "retried", "retry_correct", "repeated", "elapsed_seconds"}`。只讀 `next_paper` 的下游不用改。行為也有一處不同：批改結果的誤解只有中文名稱、沒有誤解代碼，但寫了 `unit` 時，現在會認那個單元（以前是 `null` 並警告對不到）。
- 缺的值是 `null`，不填估計值。
- 最外層的 `next_paper` 給 `mock-exam-builder plan --focus-file` 讀；它取 `--subject`，或批改題數最多的那一科。
- 版本規則：欄位只增不改名；改意思時 `version` 加 1。
AGENT_LAZYPACK_LEARNING_DIAGNOSIS_REFERENCES_DIAGNOSIS_SCHEMA_MD_DC5CB9B45D

# learning-diagnosis/references/input-formats.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/learning-diagnosis/references/input-formats.md")"
cat > "{{SYNC_ROOT}}/skills/learning-diagnosis/references/input-formats.md" <<'AGENT_LAZYPACK_LEARNING_DIAGNOSIS_REFERENCES_INPUT_FORMATS_MD_0B9B4FFBA8'
# 讀得懂的紀錄

`diagnose.py run` 會往下找所有 `.json`，依 `format` 欄位判斷是哪一種；其他 JSON 略過。

| 紀錄 | `format` | 產生者 | 用到的欄位 |
| :-- | :-- | :-- | :-- |
| 批改結果 | `homework-grader/grading` | `homework-grader` | `subject`、`graded_at`（日期）、`items[].id`、`verdict`、`needs_review`、`error_category`、`misconception{code,label,unit}`、`score`、`max` |
| 卷子 | 沒有 `format`，有 `meta` 與 `sections` | `mock-exam-builder`、`math-practice-kit` | `meta.subject`；每題 `num`、`codes`、`perf`、`subtopic`、`content_none`、`difficulty`、`estimated_p`／`target_p`／`target_pass_rate`（`codes`、`perf`、`subtopic`、`content_none`、`difficulty`、`estimated_p` 也可以寫在批改結果的那一題，批改結果優先；卷子不在同一個資料夾時就靠它們） |
| 練習遊戲 | `math-practice-kit/mistake-log`（第 1 版） | `math-practice-kit` 的 `my-log.html` 或小遊戲結算 | `range.to`／`exportedAt`（日期）、`games[].attempts`、`correct`、`firstTry{items,correct,independent}`、`mistakes[{code,label,count}]`、`replays` |
| 練習紀錄 | `mock-exam-builder/practice-record`（第 1 版） | `mock-exam-builder` 的自習頁、適性練習、空白答題卡下載的 `練習紀錄-*.json` | `attempt`、`mode`、`paper.id`、`subject`、`submitted_at`（日期）、`items[]` 的 `id`、`codes`、`perf`、`subtopic`、`content_none`、`difficulty`、`ref`、`verdict`、`basis`、`flagged`、`error_category`、`misconception`、`retry`；欄位定義在 `mock-exam-builder/references/practice-pages.md` |
| 錯題總表 | `mistake-workflow/progress-table` | 錯題四步流程 `progress_table.py` | `rows[].code`、`unit`（判斷科目）、`case_count`、`last_wrong_date`、`error_counts` |

## 批改結果怎麼對回卷子的題目

- 卷子的批改結果和 `paper.json` 放在**同一個資料夾**；`GRADING.json` 每題的 `id` 對 `paper.json` 的題號：選擇題 `"7"`（或 `"07"`），非選題 `"非選1"`（也接受 `E1`），其他題型 `"多選1"`、`"填充2"`、`"是非3"`、`"配合1"`，或題位代號 `"S3-1"`。題號整卷不重複時（學測連號），每一種題型都可以直接寫題號。
- 對不到卷子時，題目的代碼改用 `misconception.unit`；都沒有就歸到「未標代碼」，並警告。
- 錯題入口網站的 `records/<入口>/<日期>/grading-<題號>.json` 一題一份，也照上面的規則讀；那一題的卷子放同資料夾才有代碼與難度。
- 錯題入口網站的試卷交卷（`<時間>__paper__<卷>.grading.json`）每題已經寫好 `codes`、`perf`、`difficulty`、`estimated_p`，不用放卷子。批改結果的 `review.status` 是 `rejected`（家長標不發還）的整份不計入。

## 練習紀錄怎麼算

- 每題照代碼與難度算進「答對幾題中幾題」，和考卷的題目一起決定狀態與補強卷；`overall.by_kind` 把考卷和練習分開列。
- 不算的：`unrated`（還沒自己核對）、同一輪的重複檔（取核對得比較完整的那份）、同一題同一天的第二次以後。批改結果、自習頁、答題卡用同一把鑰匙認題：題庫的題認題庫 id，其他認題目內容的雜湊（紀錄的 `ref`；批改結果與答題卡從旁邊的 `paper.json` 算出來，所以卷子要放在一起，沒有就認不出；卷子只登了題號與代碼、沒有題目內容時改認資料夾）。沒有 `ref` 的舊紀錄（2026-12-28 以前下載的自習頁）用卷名、題數、題號與代碼找回同一份 `paper.json`，先看同一個資料夾，再看這次掃到的其他卷子。認不出來的（舊紀錄找不到卷子、批改結果或答題卡旁邊沒有卷子、卷子沒有題目內容、題號對不上），同一天同一科又有代碼相近的另一份時兩邊都算，並警告可能重複計入、是哪兩份、要補什麼檔。同一天有批改結果時以批改那次為準，不論先考還是先練；批改檔裡看不清、要覆核的題沒有計分，不會擋掉練習。答題卡沒有卷子就認輪次，所以同一張空白卡同一天考兩份都算。
- 「最近一次」照練習的先後：同一天先對後錯就是錯。
- `basis: self`（自己核對）照算，但另外計數；全部都是自己核對的代碼不判「已掌握」。
- `mode: adaptive` 的題目跟著作答變難變簡單，不放進成績走勢，也不影響代碼的走勢；其他照算。
- `retry: incorrect`（看過詳解重練還是錯）在那個代碼的 `practice_mistakes` 加 1。
- `mode: sheet`（答題卡）沒有代碼：把那份卷的 `paper.json` 放同一個資料夾就對得回來。一份卷放一個資料夾：科目不同時不套代碼；同一個資料夾有好幾張不同的答題卡時，只套給名稱和 `meta.title` 相同的那張，其他的不套並警告。寫的是歷屆試題、題庫也有那一年時，用 `question-bank-builder` 的 `bank.py export <題庫> --year <年> --limit 500 --include-open --out <紀錄資料夾>` 產生（一定認原卷題號 `orig_num`；`115-N1`、`115-W1` 這種沒有卷面連號的非選、寫作排在最後一號之後）；其他卷子題數相同就照順序對，不同就照題號對。
- 格式不對（版本、輪次代碼、題號重複、日期不存在、不認得的值或型別）整份不算，並說明原因，其他紀錄照常診斷；讀不懂的檔（下載到一半、編碼不對）也會警告；檔頭有 BOM 讀得到。多出來的欄位（姓名、題目、答案…）不讀進來，另外警告。

## 練習遊戲的欄位意思

- `firstTry.items`：這一輪第一次作答的題數（同一題同一步只算一次）。
- `firstTry.correct`：第一次就答對的題數。
- `firstTry.independent`：第一次就答對、而且作答前沒看提示的題數。
- 所以「看了提示才對」＝ `correct − independent`；`independentRate`＝`independent ÷ items`。
- 匯出檔的 `player`（暱稱）不會進診斷輸出。

## 誤解對到學習內容代碼

1. 批改結果的 `misconception.unit`（學習內容代碼）。
2. 同一個誤解代碼在其他紀錄出現時標的 `unit`（多數決）。
3. `--unit-map 對照.json`：`{"誤解代碼": "學習內容代碼"}`，給批改紀錄沒寫 unit 的情況。
4. 批改結果的誤解只有中文名稱、沒有代碼，但寫了 `unit` 時：用那個單元。練習紀錄只認誤解代碼與單元，文字說明不讀。
5. 都沒有：報告列在誤解清單，但不算進任何代碼，並警告「對不到」。

`misconception` 寫成字串（例如「移項沒有變號」）時，工具會用其他紀錄的中文名稱對回代碼並警告；對不回就只留中文名稱。
AGENT_LAZYPACK_LEARNING_DIAGNOSIS_REFERENCES_INPUT_FORMATS_MD_0B9B4FFBA8

# learning-diagnosis/references/rules.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/learning-diagnosis/references/rules.md")"
cat > "{{SYNC_ROOT}}/skills/learning-diagnosis/references/rules.md" <<'AGENT_LAZYPACK_LEARNING_DIAGNOSIS_REFERENCES_RULES_MD_249D0B1C1B'
# 判斷規則

規則都在 `scripts/diagnose.py`，這裡用白話說明，報告解讀照這裡。

## 算進對錯的題目

- `verdict` 是 `correct`、`incorrect`、`blank` 才算；`unreadable` 或 `needs_review: true` 不算，另外列「需覆核」。
- 練習紀錄（自習頁、適性練習、答題卡）：`correct`、`incorrect`、`blank` 才算；還沒自己核對的不算也不算「需覆核」。同一輪只算一次，同一題同一天只算第一次。
- 有 `max` 的非選題：拿滿分才算對；失分比例用來算加權失分。

## 加權失分

- 選擇題答錯：易 3、中 2、難 1（沒有難度時算 2）。基礎題答錯代表基本功有洞，比難題答錯優先處理。
- 非選題：`2 ×（滿分 − 得分）÷ 滿分`。
- 錯題總表的每一題錯題：2。

## 計分單位（0.2.0）

- 一題記在它的**學習內容代碼**；題目有 `subtopic`（細項）時記在「代碼＋細項」，例如英語 `Ad-IV-1｜現在完成式` 和 `Ad-IV-1｜比較級` 分開判斷。英語、國文的官方代碼很粗（所有文法題都是 Ad-IV-1），不分細項會只得到「文法弱」。
- 官方命題依據的學習內容是「無」（`content_none`，例如自然的探究能力題）或題目只有學習表現時，記在**學習表現代碼**（`kind: 學習表現`），例如 `pe-IV-1`。這類單位不放進 `focus_codes`，放 `focus_perf`。
- 一個代碼都沒有的題目歸「未標代碼」，不算進任何結論。

## 代碼的狀態

| 狀態 | 條件 |
| :-- | :-- |
| 資料不足 | 算進對錯的題數（考卷與練習都算）加錯題本的錯題數少於 2 |
| 弱點 | 有持續的誤解；或答對率 ≤ 50%、或加權失分 ≥ 4（但走勢改善且最近一次答對的除外） |
| 已掌握 | 答對率 ≥ 80% 且最近一次答對，而且不是全部都靠自己核對。練習照作答先後看最近一次；考卷同一天有一題對就算對 |
| 待觀察 | 其他 |

整科批改不到 8 題時，「弱點」「已掌握」都改成「待觀察」。

## 主題合併（0.2.0）

- 主題＝代碼第一個「-」前面那段：`地Ac-IV-2` → `地Ac`、`Eb-IV-8` → `Eb`、`pe-IV-1` → `pe`。一題在同一主題只算一次（兩個代碼同主題不重複算）。
- 主題用和代碼相同的狀態規則判斷，列在 `themes`。社會、自然的代碼很細（會考 5 年用了 113～147 個代碼，單一代碼最多考 8 次），單一代碼常常「資料不足」，主題才看得出弱點。
- **主題補救**：代碼本身「資料不足」、但所屬主題是「弱點」，而且這個代碼答錯過（考卷、錯題本或練習），就標 `via_theme: true` 一起放進補強卷，排在代碼本身是弱點或待觀察的後面；狀態仍寫「資料不足」，不改成弱點。

## 走勢

同一個代碼在至少兩個日期有紀錄時，比第一個日期和最後一個日期的答對率：兩次都 0「一直沒對」、兩次都全對「一直都對」；高 25 個百分點以上「改善」、低 25 以上「退步」，其他「持平」；只有一個日期「資料不足」。適性練習不算進走勢（難度跟著作答變）。

## 持續的誤解

同一個誤解代碼出現在兩個以上不同日期，而且最後一次是在最近兩個有紀錄的日期之內（考卷與練習都算）。

## 優先度與補強卷

- 優先度＝加權失分＋2 ×（這個代碼上的持續誤解數）＋1（最近一次答錯）＋0.5 ×（練習遊戲裡對到這個代碼的誤解次數，加上看過詳解重練還是錯的題數）－2（走勢改善且最近一次答對）。
- 補強卷代碼：狀態是弱點或待觀察的計分單位，加上主題補救的代碼，依優先度取前 `--focus-n` 個（預設 4）；同一個代碼的不同細項各算一個單位，題數加總到代碼，細項列在 `subtopics`；學習表現單位放 `focus_perf`／`counts_perf`；題數分配 `--paper-items`（預設 10）：每個代碼先 1 題，剩下的一題一題給「優先度 ÷（已分到題數＋1）」最大的代碼，兩個以上代碼時一個代碼最多一半；小科目每個代碼 2 題。
- 需覆核的題目超過那一科所有題目的兩成：那一科 `blocked: true`，不給補強卷代碼。
- 答錯卻沒有學習內容代碼的題目（沒有 `paper.json`、`unit` 也不是代碼）：報告會提醒補資料，不算進任何代碼的結論。

## 練習遊戲算哪一科

有 `--subject` 就用它；沒有時用遊戲裡的誤解代碼去對批改紀錄的科目（多數決）；紀錄裡只有一科就歸那一科；都判斷不了標「未標科目」並提醒。

## 建議交給誰（依這個代碼的主要錯因）

| 主要錯因 | 交給 | 做什麼 |
| :-- | :-- | :-- |
| 觀念不清 | `math-concept-page`（各科觀念頁、一題教學）＋ `code-animation-video` | 補觀念 |
| 方法選錯 | `math-concept-page` 一題教學＋ `math-practice-kit` 類題 | 比較方法、換題練 |
| 計算失誤 | `math-practice-kit` | 數學熟練練習；其他科練檢查習慣 |
| 條件漏看 | `ai-study-commander` | 方法教練〈標訊號〉 |
| 題意誤解 | `ai-study-commander` | 本質透視拆解 |
| 持續的誤解 | `math-practice-kit` | 對應那個誤解的理解型遊戲或小遊戲 |

## 複習日

照錯題四步流程：最近一次錯的隔天、一週後、考前（有給 `--exam-date` 且還沒到）三格；之後每一個全對的日期往後推一格。已經過的日期標「已過，盡快」。

## 實測後要調的地方

這些門檻是先行設定，網站做好後用真實紀錄校準：8 題的小科目門檻、±25 個百分點的走勢門檻、易中難的權重、持續誤解的「最近兩個日期」、主題的切法（代碼前段）與主題補救要不要也算「待觀察」的主題。
AGENT_LAZYPACK_LEARNING_DIAGNOSIS_REFERENCES_RULES_MD_249D0B1C1B

# learning-diagnosis/scripts/diagnose.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/learning-diagnosis/scripts/diagnose.py")"
cat > "{{SYNC_ROOT}}/skills/learning-diagnosis/scripts/diagnose.py" <<'AGENT_LAZYPACK_LEARNING_DIAGNOSIS_SCRIPTS_DIAGNOSE_PY_FE6B8239F2'
#!/usr/bin/env python3
"""學習紀錄診斷（learning-diagnosis）。只用標準函式庫，Python 3.9 以上。

指令：
  run <資料夾或檔案...> [--out-dir 資料夾] [--subject 數學] [--since 2026-11-01] [--today 2026-12-04]
      [--exam-date 2026-12-20] [--focus-n 4] [--paper-items 10] [--unit-map 對照.json]
      讀這些紀錄，產生 DIAGNOSIS.json 與 學習診斷報告.md（沒給 --out-dir 就把報告印出來）：
        * homework-grader 的 GRADING*.json、grading-*.json
        * 同一個資料夾裡的 paper.json（mock-exam-builder／math-practice-kit 的卷子；用來對回每題的代碼與難度）
        * math-practice-kit 的誤解紀錄匯出（format: math-practice-kit/mistake-log）
        * 錯題四步流程的 學習紀錄總表.json（format: mistake-workflow/progress-table）
        * 自習頁、適性練習、答題卡下載的 練習紀錄-*.json（format: mock-exam-builder/practice-record）
  check <DIAGNOSIS.json>  檢查格式（下游技能讀之前）

規則寫在 references/rules.md；輸出格式在 references/diagnosis-schema.md。
不輸出學生姓名、暱稱或學號；看不清與需覆核的題目不算對錯。
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

FORMAT = "learning-diagnosis/diagnosis"
GRADING = "homework-grader/grading"
MISTAKE_LOG = "math-practice-kit/mistake-log"
PROGRESS = "mistake-workflow/progress-table"
PRACTICE = "mock-exam-builder/practice-record"
MODES = {"paper": "自習", "adaptive": "適性練習", "sheet": "答題卡"}
VERDICTS = ("correct", "incorrect", "blank", "unrated")
NOT_ALLOWED = {"name", "player", "student", "姓名", "學號", "座號", "班級", "stem", "options", "answer", "key", "response"}
SUBJECTS = ("國文", "英語", "數學", "社會", "自然", "寫作")
DIFF_WEIGHT = {"易": 3, "中": 2, "難": 1}
MIN_EVIDENCE = 2          # 一個代碼至少要有這麼多筆證據才下「弱點／已掌握」的結論
SMALL_SUBJECT = 8         # 一科批改題數少於這個數，整科結論只當參考
REVIEW_BLOCK = 0.2        # 需覆核的題目超過所有題目的這個比例，先覆核再診斷：不給補強卷代碼
SKIP_DIRS = {"node_modules", "__pycache__", ".git"}
CODE_RE = re.compile(r"^[A-Za-z一-鿿]{1,3}[a-z]?-(?:IV|V|Ⅳ|Ⅴ|\d{1,2})[a-z]?-\d+$")
ACTIONS = {
    "觀念不清": ("math-concept-page", "做這個觀念的觀念頁或一題教學，必要時加 code-animation-video 解說影片"),
    "方法選錯": ("math-concept-page", "一題教學比較兩種方法，再用 math-practice-kit 出 2～3 題類題"),
    "計算失誤": ("math-practice-kit", "數學用熟練練習計時練；其他科練「蓋住答案重算、對單位」的檢查習慣"),
    "條件漏看": ("ai-study-commander", "方法教練〈標訊號〉：讀題時圈條件、單位與問句"),
    "題意誤解": ("ai-study-commander", "本質透視拆解：把題目改寫成自己的話再作答"),
}


def norm_code(c) -> str:
    return str(c).replace("Ⅳ", "IV").replace("Ⅴ", "V").strip()


def is_code(c) -> bool:
    return bool(c) and bool(CODE_RE.match(norm_code(c)))


def load_json(p: Path):
    """讀不懂回傳 None。檔頭有 BOM（Windows 記事本另存）也讀得到；NaN、Infinity 當成沒有值。"""
    try:
        return json.loads(p.read_text(encoding="utf-8-sig"), parse_constant=lambda _: None)
    except (OSError, ValueError, RecursionError):
        return None


def day(s) -> str | None:
    """開頭的 YYYY-MM-DD；沒有或不是真的日期（2026-02-30）回傳 None。"""
    m = re.match(r"(\d{4}-\d{2}-\d{2})", str(s or ""))
    try:
        return date.fromisoformat(m.group(1)).isoformat() if m else None
    except ValueError:
        return None


def txt(v) -> str | None:
    """紀錄可能被手改過：該是文字的欄位只收文字，清單、物件當成沒寫。"""
    return v if isinstance(v, str) and v.strip() else None


def num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else None


def texts(v) -> list[str]:
    return [c for c in v if isinstance(c, str) and c.strip()] if isinstance(v, list) else []


def iter_json(paths: list[Path]):
    for p in paths:
        if p.is_file() and p.suffix == ".json":
            yield p
        elif p.is_dir():
            for q in sorted(p.rglob("*.json")):
                if not SKIP_DIRS & set(q.parts):
                    yield q


def canon(subject):
    """高中卷寫「英文」、國中寫「英語」，算同一科。"""
    return "英語" if subject == "英文" else subject


def subject_of(text: str) -> str | None:
    text = str(text or "").replace("英文", "英語")
    for s in SUBJECTS:
        if s in str(text or ""):
            return s
    return None


# ───────────── 讀紀錄 ─────────────

class Store:
    def __init__(self) -> None:
        self.items: list[dict] = []          # 考卷與練習的每一題
        self.games: list[dict] = []          # 練習遊戲（誤解紀錄）
        self.cases: list[dict] = []          # 錯題本（學習紀錄總表的列）
        self.studies: list[dict] = []        # 自習頁、適性練習、答題卡的每一輪
        self.warnings: list[str] = []
        self.sources: list[dict] = []
        self.graded: set[tuple] = set()      # 哪一份卷的哪一題、哪一天已經有批改結果
        self.papers: dict[Path, dict] = {}   # 掃到的 paper.json（資料夾 → 卷子）
        self.unsure: dict[str, dict] = {}    # 認不出是哪一份卷的來源（sources 的名稱 → 原因），同一天有別的來源時要提醒
        self.unit_votes: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
        self.label_to_code: dict[str, str] = {}

    def warn(self, msg: str) -> None:
        if msg not in self.warnings:
            self.warnings.append(msg)

    def guard(self, name: str, load, *args) -> None:
        """讀一份紀錄；欄位型別亂掉（手改過、寫到一半）就把這份退掉並警告，不讓整次診斷停下來。"""
        rows = (self.items, self.games, self.cases, self.studies, self.sources)
        before = [len(x) for x in rows]
        try:
            load(*args)
        except (AttributeError, TypeError, ValueError, KeyError, IndexError) as exc:
            for x, n in zip(rows, before):
                del x[n:]
            self.warn(f"{name}：格式不對，整份不算（{type(exc).__name__}：{str(exc)[:60]}）")


TYPE_WORDS = {"多選": "multi", "填充": "fill", "選填": "fill", "是非": "truefalse", "配合": "match"}


def paper_rows(paper: dict | None) -> list[tuple[str, dict]]:
    secs = paper.get("sections") if isinstance(paper, dict) else None
    return [(str(sec.get("type")), q) for sec in secs or [] if isinstance(sec, dict) for q in sec.get("questions") or []
            if isinstance(q, dict) and q.get("num") is not None]


def paper_index(paper: dict | None) -> dict[str, dict]:
    """卷子每一題可以用哪些題號找到：選擇題 7、非選 E1、其他題型 fill:2、題位 S1-7；
    題號整卷不重複（學測連號）時，每一題都可以直接用題號找。"""
    rows = paper_rows(paper)
    seen = collections.Counter(str(q["num"]) for _, q in rows)
    idx: dict[str, dict] = {}
    opened: set[str] = set()
    for kind, q in rows:
        n = str(q["num"])
        if kind == "choice":
            idx[n] = q
            continue
        idx[f"{kind}:{n}"] = q
        if kind in ("essay", "writing", "mixed") or f"E{n}" not in opened:
            idx[f"E{n}"] = q             # 「非選1」：有非選就是非選；卷子沒有非選時照舊用最後一個不是單選的
            if kind in ("essay", "writing", "mixed"):
                opened.add(f"E{n}")
        if seen[n] == 1:
            idx.setdefault(n, q)
    for _, q in rows:
        if q.get("slot"):
            idx.setdefault(str(q["slot"]), q)
    return idx


def item_key(raw_id) -> str:
    s = str(raw_id).strip()
    m = re.match(r"^(?:非選|非選擇題|E|essay)\s*第?\s*(\d+)", s, re.I)
    if m:
        return f"E{int(m.group(1))}"
    m = re.match(r"^(多選|填充|選填|是非|配合)題?\s*第?\s*(\d+)", s)
    if m:
        return f"{TYPE_WORDS[m.group(1)]}:{int(m.group(2))}"
    m = re.match(r"^0*(\d+)$", s)
    return m.group(1) if m else s


def target_p(q: dict) -> float | None:
    for k in ("estimated_p", "target_p", "target_pass_rate"):
        v = q.get(k)
        if isinstance(v, (int, float)):
            return float(v)
        if isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v):
            return (v[0] + v[1]) / 2
    return None


def load_grading(p: Path, g: dict, st: Store, since: str | None, subject_filter: str | None) -> None:
    folder = p.parent
    if (g.get("review") or {}).get("status") == "rejected":
        st.warn(f"{folder.name}/{p.name}：家長標了不發還（review.status: rejected），不計入")
        return
    paper = load_json(folder / "paper.json") if (folder / "paper.json").exists() else None
    paper = paper if isinstance(paper, dict) else None
    idx, keys = paper_index(paper), paper_keys(paper, folder)
    scored: set[tuple] = set()
    d = day(g.get("graded_at"))
    if not d:
        st.warn(f"{p.parent.name}/{p.name}：沒有 graded_at，日期不明，走勢不算它")
    if since and d and d < since:
        return
    subject = canon(txt(g.get("subject")) or txt(((paper or {}).get("meta") or {}).get("subject")) or "未標科目")
    if subject_filter and subject != subject_filter:
        return
    if not paper and not all(isinstance(it, dict) and it.get("codes") for it in g.get("items") or []):
        st.warn(f"{folder.name}：沒有 paper.json，題目的代碼只能靠誤解的 unit，難度不明")
    src = folder.name if p.name.upper().startswith("GRADING") else f"{folder.name}/{p.stem}"
    n_items = n_lost = n_bare = 0
    for it in g.get("items") or []:
        key = item_key(it.get("id"))
        q = idx.get(key) or {}
        mis = it.get("misconception")
        mcode = mlabel = munit = None
        if isinstance(mis, dict):
            mcode, mlabel, munit = txt(mis.get("code")), txt(mis.get("label")), txt(mis.get("unit"))
        elif isinstance(mis, str) and mis.strip():
            mlabel = mis.strip()
            st.warn(f"{src} 第 {it.get('id')} 題：misconception 是字串「{mlabel}」不是物件；先用中文名稱對回代碼")
        if not mcode and not mlabel and it.get("distractor_note"):
            mlabel = str(it["distractor_note"]).strip()  # homework-grader choice_errors.py：選錯的選項對到的誘答說明
        codes = [norm_code(c) for c in texts(it.get("codes")) or texts(q.get("codes"))]
        if not codes and is_code(munit):
            codes = [norm_code(munit)]
        perf = [norm_code(c) for c in texts(it.get("perf")) or texts(q.get("perf"))]
        subtopic = str(it.get("subtopic") or q.get("subtopic") or "").strip() or None
        verdict = it.get("verdict")
        review = verdict == "unreadable" or bool(it.get("needs_review"))
        if q and d and not review and verdict in ("correct", "incorrect", "blank"):
            scored.add((keys[id(q)], d))       # 看不清、要覆核的沒有計分，不能擋掉同一題的練習
        rec = {
            "subject": subject, "date": d, "source": src, "kind": "exam", "id": str(it.get("id")),
            "codes": codes, "perf": perf, "subtopic": subtopic,
            "content_none": bool(q.get("content_none") or it.get("content_none")),
            # 難度與目標通過率：批改結果那一題有寫就用它（卷子不在同一個資料夾時，例如錯題入口網站的試卷交卷），沒有才看卷子
            "difficulty": txt(it.get("difficulty")) or txt(q.get("difficulty")),
            "target_p": target_p(it) if target_p(it) is not None else target_p(q),
            "verdict": verdict, "review": review, "category": txt(it.get("error_category")),
            "mis_code": mcode, "mis_label": mlabel, "unit_raw": munit, "score": num(it.get("score")), "max": num(it.get("max")),
        }
        st.items.append(rec)
        n_items += 1
        n_lost += not q
        n_bare += bool(q) and by_folder(keys[id(q)], folder)
        if mcode and mlabel:
            st.label_to_code.setdefault(mlabel, mcode)
        if mcode and is_code(munit):
            st.unit_votes[mcode][norm_code(munit)] += 1
    st.graded |= scored
    if d and n_lost + n_bare:
        st.unsure[src] = {"why": "no-paper" if not paper else "bare" if n_bare else "ids", "n": n_lost + n_bare, "folder": folder}
    st.sources.append({"kind": "grading", "source": src, "date": d, "subject": subject, "items": n_items,
                       "paper": bool(paper)})


def load_mistake_log(p: Path, m: dict, st: Store, since: str | None, subject: str | None) -> None:
    if m.get("version") != 1:
        st.warn(f"{p.name}：誤解紀錄不是第 1 版，略過")
        return
    d = day(((m.get("range") or {}).get("to"))) or day(m.get("exportedAt"))
    if since and d and d < since:
        return
    for g in m.get("games") or []:
        ft = g.get("firstTry") or {}
        st.games.append({
            "subject": subject, "date": d, "source": p.name, "game": g.get("game"),
            "attempts": num(g.get("attempts")), "correct": num(g.get("correct")),
            "first_items": num(ft.get("items")), "first_correct": num(ft.get("correct")), "first_independent": num(ft.get("independent")),
            "mistakes": [{"code": x["code"], "label": txt(x.get("label")), "count": num(x.get("count")) or 1}
                         for x in g.get("mistakes") or [] if txt(x.get("code"))],
            "replays": g.get("replays") if isinstance(g.get("replays"), int) else None,
        })
    st.sources.append({"kind": "mistake-log", "source": p.name, "date": d, "subject": subject,
                       "items": len(m.get("games") or [])})


def load_progress(p: Path, t: dict, st: Store, subject_filter: str | None) -> None:
    for r in t.get("rows") or []:
        subject = subject_of(json.dumps(r.get("unit"), ensure_ascii=False)) or "未標科目"
        if subject_filter and subject != subject_filter:
            continue
        st.cases.append({
            "subject": subject, "code": norm_code(r.get("code")) if r.get("code") else None,
            "cases": num(r.get("case_count")) or 0, "last_wrong": day(r.get("last_wrong_date")),
            "main_error": r.get("main_error"), "error_counts": {k: v for k, v in (r.get("error_counts") or {}).items() if num(v)},
            "open_misconceptions": [m.get("code") for m in r.get("open_misconceptions") or [] if m.get("code")],
            "next_review": r.get("next_review"),
        })
    st.sources.append({"kind": "progress-table", "source": p.name, "date": day(t.get("generated_at")),
                       "subject": None, "items": len(t.get("rows") or [])})


def record_problem(d: dict) -> str | None:
    """練習紀錄的格式問題；沒問題回傳 None。檔案可能被改過或下載到一半，不對就整份不算。"""
    if d.get("version") != 1:
        return "不是第 1 版"
    if not re.fullmatch(r"[a-f0-9]{24}", str(d.get("attempt") or "")) or d.get("mode") not in list(MODES):
        return "輪次代碼或模式不對"
    if not isinstance(d.get("paper"), dict) or not re.fullmatch(r"[a-f0-9]{16,64}", str(d["paper"].get("id") or "")):
        return "沒有卷子代碼"
    if not day(d.get("submitted_at")):
        return "沒有交卷日期，或日期不存在"
    items = d.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 500:
        return "題數要是 1～500"
    ids = set()
    for it in items:
        if not isinstance(it, dict) or not str(it.get("id") or "").strip() or str(it["id"]) in ids:
            return "有題目沒有題號或題號重複"
        ids.add(str(it["id"]))
        mis = it.get("misconception")
        if (it.get("verdict") not in VERDICTS or it.get("basis") not in ("key", "exact", "self")
                or it.get("retry") not in (None, *VERDICTS) or it.get("difficulty") not in (None, *DIFF_WEIGHT)
                or it.get("error_category") not in (None, *ACTIONS)
                or any(it.get(k) is not None and (not isinstance(it[k], list) or len(texts(it[k])) != len(it[k])) for k in ("codes", "perf"))
                or any(it.get(k) is not None and not isinstance(it[k], str) for k in ("subtopic", "ref"))
                or (it.get("seconds") is not None and (num(it["seconds"]) is None or it["seconds"] < 0))
                or (mis is not None and (not isinstance(mis, dict) or any(mis.get(k) is not None and not isinstance(mis[k], str)
                                                                         for k in ("code", "unit", "label"))))):
            return f"第 {str(it['id'])[:20]} 題的欄位不對"
    return None


def question_key(paper: dict, sec: dict, q: dict) -> str | None:
    """這一題是誰：題庫的題認題庫 id，其他認卷名、題號與題目內容的雜湊（不含答案、詳解與代碼）；沒有內容可認回傳 None。
    mock-exam-builder/scripts/practice_page.py 有同一個算法，改一邊要改兩邊；兩邊的測試會互相比對。"""
    src = str(q.get("source") or "")
    if src.startswith("bank:"):
        return src
    meta = paper.get("meta") if isinstance(paper.get("meta"), dict) else {}
    group = next((g for g in paper.get("groups") or [] if isinstance(g, dict) and g.get("id") == q.get("group")), {}) if q.get("group") else {}
    pic = lambda o: o.get("visual") or (o["figure"].get("path") if isinstance(o.get("figure"), dict) else o.get("figure"))  # noqa: E731 - 圖說、大小不算
    parts = [[p.get("text"), p.get("table"), pic(p)] for p in q.get("parts") or [] if isinstance(p, dict)]
    body = [q.get("stem"), q.get("prompt"), q.get("visual_options") or q.get("options"), q.get("left"), q.get("table"), pic(q), parts,
            group.get("stimulus_text"), group.get("table"), group.get("visual") or group.get("stimulus_img")]
    if not any(body):
        return None
    seed = [meta.get("title"), sec.get("type"), q.get("num"), q.get("slot"), body]
    return "q:" + hashlib.sha256(json.dumps(seed, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")).hexdigest()[:24]


def paper_keys(paper: dict | None, folder: Path) -> dict[int, str]:
    """卷子裡每一題的鑰匙，用題目物件本身查；批改結果、答題卡、自習頁靠它認出是同一題。
    只登了題號與代碼、沒有題目內容的卷子（外面的考卷）分不出是哪一份，改認資料夾。"""
    secs = paper.get("sections") if isinstance(paper, dict) else None
    return {id(q): question_key(paper, sec, q) or f"{folder}|{sec.get('type')}|{q.get('num')}|{q.get('slot')}" for sec in secs or [] if isinstance(sec, dict) for q in sec.get("questions") or [] if isinstance(q, dict)}


def by_folder(key: str, folder: Path) -> bool:
    """這把鑰匙是不是退回去認資料夾的（卷子沒有題目內容）。"""
    return key.startswith(f"{folder}|")


PAGE_WORDS = {"choice": "選擇", "multi": "多選", "fill": "填充", "truefalse": "是非", "match": "配合", "mixed": "混合題", "essay": "非選", "writing": "寫作"}


def page_ids(paper: dict) -> dict[str, dict]:
    """自習頁給每一題的題號 → 卷子題目；和 practice_page.py 的 Reader.read 同一套（題位、整卷不重複就用題號、否則題型＋題號）。"""
    secs = [sec for sec in paper.get("sections") or [] if isinstance(sec, dict)] if isinstance(paper.get("sections"), list) else []
    rows = [[q for q in sec.get("questions") or [] if isinstance(q, dict)] for sec in secs]
    nums = [str(q.get("num")) for qs in rows for q in qs]
    unique = len(set(nums)) == len(nums) and "None" not in nums
    out: dict[str, dict] = {}
    for si, (sec, qs) in enumerate(zip(secs, rows)):
        for k, q in enumerate(qs):
            num = q.get("num") if q.get("num") is not None else k + 1
            i = str(q.get("slot") or (num if unique else f"{PAGE_WORDS.get(str(q.get('item_type') or sec.get('type')), '題目')}{num}"))
            out[f"{si + 1}-{k + 1}" if i in out else i] = q
    return out


def old_record_keys(p: Path, d: dict, st: Store) -> dict[str, str]:
    """舊版自習頁的紀錄沒有 ref：用卷名、題數、題號找回是哪一份 paper.json → {題號: 鑰匙}；找不到、或有兩份都像就回傳 {}。
    先看同一個資料夾，再看這次掃到的其他卷子。適性練習只練一部分題，題數不用一樣。"""
    name = lambda x: re.sub(r"\s", "", str(x or "練習"))  # noqa: E731
    ids = [str(it["id"]) for it in d["items"]]
    found = []
    for folder, paper in sorted(st.papers.items(), key=lambda x: (x[0] != p.parent, str(x[0]))):
        at = page_ids(paper)
        meta = paper.get("meta") if isinstance(paper.get("meta"), dict) else {}
        if (name(meta.get("title")) != name(d["paper"].get("title")) or not set(ids) <= set(at) or (d["mode"] == "paper" and len(ids) != len(at))
                or not alike([texts(it.get("codes")) for it in d["items"]], [texts(at[i].get("codes")) for i in ids])):
            continue
        keys = paper_keys(paper, folder)
        got = {i: keys[id(at[i])] for i in ids}
        if folder == p.parent:
            return got
        if got not in found:
            found.append(got)
    return found[0] if len(found) == 1 else {}


def alike(a: list[list[str]], b: list[list[str]]) -> bool:
    """兩邊每題的代碼像不像同一份卷。有題目沒代碼就說不準（算像）；代碼齊全而且一半以上對不上才說不像。"""
    if not a or not b:
        return False
    x, y = (collections.Counter(tuple(sorted(norm_code(c) for c in codes)) for codes in side) for side in (a, b))
    return () in x or () in y or 2 * sum((x & y).values()) >= min(len(a), len(b))


def warn_double(st: Store) -> None:
    """認不出是哪一份卷的來源，同一天、同一科又有別的來源：可能是同一份卷算了兩次，講清楚是哪兩份、怎麼補。"""
    by: dict[str, list[dict]] = collections.defaultdict(list)
    for r in st.items:
        by[r["source"]].append(r)
    told: set[frozenset] = set()
    for src, u in sorted(st.unsure.items(), key=lambda x: ("old", "no-card", "bare", "no-paper", "ids").index(x[1]["why"])):
        rows = by.get(src) or []
        for other, theirs in by.items():
            v = st.unsure.get(other) or {}
            if (other == src or not rows or frozenset((src, other)) in told or (rows[0]["date"], rows[0]["subject"]) != (theirs[0]["date"], theirs[0]["subject"])
                    or rows[0]["kind"] == theirs[0]["kind"] == "exam"                 # 兩份批改結果就是兩次考試
                    or (u.get("page") and u.get("page") == v.get("page"))             # 同一個舊頁面：已經用題號比過
                    or (u["why"] == v.get("why") == "bare" and u["folder"] == v["folder"])
                    or not alike([r["codes"] for r in rows], [r["codes"] for r in theirs])):
                continue
            told.add(frozenset((src, other)))
            exam = theirs[0]["kind"] == "exam"
            who = f"{rows[0]['date']} 的「{other}」（{'考試批改結果' if exam else '練習'}，{len(theirs)} 題）"
            what = {"old": f"{u.get('file')}：這份舊紀錄可能和{'考試' if exam else '同一天的另一次練習'}重複計入。它是舊版自習頁下載的，沒有寫是哪一題（ref），"
                           f"{u.get('note')}，分不出和 {who}是不是同一份卷，兩邊都算了。把這份卷的 paper.json 放在紀錄同一個資料夾再跑一次",
                    "no-card": f"{u.get('file')}：答題卡旁邊沒有它的 paper.json，分不出和 {who}是不是同一份卷，兩邊都算了，可能重複計入。把那份卷的 paper.json 放在同一個資料夾再跑一次",
                    "bare": f"「{src}」的 paper.json 只登了題號與代碼、沒有題目內容，分不出和 {who}是不是同一份卷，兩邊都算了，可能重複計入。換成有題目的 paper.json 再跑一次",
                    "no-paper": f"「{src}」的批改結果旁邊沒有 paper.json，分不出和 {who}是不是同一份卷，兩邊都算了，可能重複計入。把那份卷的 paper.json 放在同一個資料夾再跑一次",
                    "ids": f"「{src}」有 {u['n']} 題的題號在 paper.json 找不到，分不出和 {who}有沒有重複，可能重複計入。把題號改成和 paper.json 一樣再跑一次"}[u["why"]]
            st.warn(what + "；確定是同一份就只留一份，不是同一份就不用管")


def sheet_lookup(paper: dict | None, n_items: int):
    """答題卡只有題號：回傳「第幾格、題號 → 卷子題目」。
    題庫匯出的整年卷有原卷題號（orig_num）就一定用它：同號時（選擇第 1 題與非選第 1 題）用 source 分辨，
    `115-07` 是卷面的第 7 題，`115-N1`、`115-W1` 這種沒有卷面連號的排在最後一號之後。
    沒有原卷題號的卷子：題數相同照順序，不同照題號。"""
    rows = [q for _, q in paper_rows(paper)]
    at: dict[str, dict] = {}
    if rows and all(q.get("orig_num") is not None for q in rows) and len({str(q.get("source")).rsplit("-", 1)[0] for q in rows}) == 1:
        rest = []
        for q in rows:
            m = re.search(r"-0*(\d+)$", str(q.get("source")))
            if m:
                at[m.group(1)] = q
            else:
                rest.append(q)
        if not at:                                  # 題庫 id 不是「年-題號」的寫法：退回 orig_num
            at, rest = {str(q["orig_num"]): q for q in rows}, []
        last = max((int(k) for k in at if k.isdigit()), default=0)
        for i, q in enumerate(sorted(rest, key=lambda q: str(q.get("source"))), 1):
            at[str(last + i)] = q
        return lambda k, i: at.get(item_key(i)) or {}
    if len(rows) == n_items:
        return lambda k, i: rows[k]
    idx = paper_index(paper)
    return lambda k, i: idx.get(item_key(i)) or {}


def sheet_paper(p: Path, d: dict, cards: dict[Path, set[tuple]], st: Store) -> dict | None:
    """答題卡旁邊的 paper.json 是不是這張卡的卷子；不能確定就不套，寧可沒有代碼也不套到別份卷。"""
    path = p.parent / "paper.json"
    paper = load_json(path) if path.exists() else None
    if not isinstance(paper, dict):
        return None
    meta = paper.get("meta") if isinstance(paper.get("meta"), dict) else {}
    mine, theirs = subject_of(txt(d.get("subject"))), subject_of(txt(meta.get("subject")))
    if mine and theirs and mine != theirs:
        st.warn(f"{p.name}：答題卡是{mine}，同資料夾的 paper.json 是{theirs}，不套它的代碼；請把這張卡自己的卷子放在一起")
        return None
    title = lambda x: re.sub(r"\s", "", str(x or ""))  # noqa: E731
    here = cards.get(p.parent) or set()
    if len(here) > 1 and title(d["paper"].get("title")) != title(meta.get("title")):
        st.warn(f"{p.name}：這個資料夾有 {len(here)} 張不同的答題卡，paper.json 只能對其中一張，這張不套代碼。"
                "一份卷放一個資料夾，或把答題卡取成和卷名（meta.title）一樣")
        return None
    n = len(paper_rows(paper))
    if n != len(d["items"]):
        st.warn(f"{p.name}：答題卡 {len(d['items'])} 題、同資料夾的 paper.json {n} 題，照題號對；請確認是同一份卷")
    return paper


def load_practice(found: list[tuple[Path, dict]], st: Store, since: str | None, subject_filter: str | None) -> None:
    """自習頁、適性練習、答題卡的紀錄。同一輪只算一次；同一題同一天只算第一次（剛看過詳解再做一次不是新證據）。"""
    rounds: dict[str, tuple[Path, dict]] = {}
    for p, d in found:
        why = record_problem(d)
        if why:
            st.warn(f"{p.name}：練習紀錄{why}，整份不算")
            continue
        extra = NOT_ALLOWED & (set(d) | {k for it in d["items"] for k in it})
        if extra:
            st.warn(f"{p.name}：練習紀錄裡有不該有的欄位（{'、'.join(sorted(extra))}），沒有讀進來；請檢查這個檔有沒有個資或題目")
        old = rounds.get(d["attempt"])
        if old:
            if old[1]["paper"]["id"] != d["paper"]["id"]:
                st.warn(f"{p.name}：和 {old[0].name} 同一個輪次代碼卻是不同卷子，後面這份不算")
                continue
            st.warn(f"{old[0].name} 和 {p.name} 是同一輪作答，只算一次（取核對得比較完整的那份）")
            full = lambda x: (sum(i["verdict"] != "unrated" for i in x["items"]), str(x.get("exported_at") or ""))  # noqa: E731
            if full(d) <= full(old[1]):
                continue
        rounds[d["attempt"]] = (p, d)
    cards: dict[Path, set[tuple]] = collections.defaultdict(set)
    for p, d in rounds.values():
        if d["mode"] == "sheet":
            cards[p.parent].add((str(d["paper"].get("title")), len(d["items"])))
    done: set[tuple] = set()
    for order, (p, d) in enumerate(sorted(rounds.values(), key=lambda x: (str(x[1].get("started_at") or ""), x[1]["attempt"])), 1):
        st.guard(p.name, one_round, p, d, order, st, since, subject_filter, cards, done)
    again = sum(x["repeated"] for x in st.studies)
    if again:
        st.warn(f"有 {again} 題在同一天已經算過（重做，或另有批改結果），不重複計：剛看過詳解再做，看不出是不是真的會")


def one_round(p: Path, d: dict, order: int, st: Store, since: str | None, subject_filter: str | None, cards: dict, done: set) -> None:
    when = day(d["submitted_at"])
    if since and when < since:
        return
    sheet = d["mode"] == "sheet"
    paper = sheet_paper(p, d, cards, st) if sheet else None
    subject = subject_of(txt(d.get("subject"))) or subject_of(txt(((paper or {}).get("meta") or {}).get("subject"))) or subject_filter or "未標科目"
    if subject_filter and subject != subject_filter:
        return
    if subject == "未標科目":
        st.warn(f"{p.name}：練習紀錄沒有寫科目；用 --subject 指定後重跑")
    look, keys = sheet_lookup(paper, len(d["items"])), paper_keys(paper, p.parent)
    mine: set[tuple] = set()
    old = {} if sheet or all(it.get("ref") for it in d["items"]) else old_record_keys(p, d, st)
    lost = bare = 0
    title = str(d["paper"].get("title") or "練習")[:60]
    src = f"{title}（{MODES[d['mode']]}・{d['attempt'][:6]}）"
    n = collections.Counter()
    for k, it in enumerate(d["items"]):
        n["items"] += 1
        n["flagged"] += bool(it.get("flagged"))
        n[it["verdict"]] += 1
        if it.get("retry") and it["verdict"] != "correct":
            n["retried"] += 1
            n["retry_correct"] += it["retry"] == "correct"
        if it["verdict"] == "unrated":
            continue
        n["self_rated"] += it["basis"] == "self" and it["verdict"] != "blank"
        q = look(k, it["id"])
        # 自習頁、適性練習的紀錄帶著 ref；答題卡從旁邊的卷子算出來。同一張空白卡會拿去考好幾份卷：
        # 對不到卷子就認這一輪，不用卡的代碼當成同一題
        key = it.get("ref") or (keys[id(q)] if q else f"{d['attempt']}:{it['id']}" if sheet else old.get(str(it["id"])) or f"{d['paper']['id']}:{it['id']}")
        bare += by_folder(key, p.parent) and sheet
        lost += not it.get("ref") and not old.get(str(it["id"])) and not q
        if (key, when) in done | mine | st.graded:     # 同一天已有批改結果就以考試那次為準
            n["repeated"] += 1
            continue
        mine.add((key, when))
        codes = [norm_code(c) for c in texts(it.get("codes")) or texts(q.get("codes"))]
        mis = it.get("misconception") or {}
        st.items.append({
            "subject": subject, "date": when, "source": src, "kind": "practice", "id": str(it["id"]), "codes": codes,
            "perf": [norm_code(c) for c in texts(it.get("perf")) or texts(q.get("perf"))],
            "subtopic": txt(it.get("subtopic")) or txt(q.get("subtopic")),
            "content_none": bool(it.get("content_none") or q.get("content_none")),
            "difficulty": it.get("difficulty") or (q["difficulty"] if txt(q.get("difficulty")) in DIFF_WEIGHT else None), "target_p": None,
            "verdict": it["verdict"], "review": False, "category": it.get("error_category"),
            # 只認誤解代碼與單元；文字說明不讀（自由文字可能帶出題目或正解），中文名稱由批改紀錄補
            "mis_code": txt(mis.get("code")), "mis_label": None, "unit_raw": txt(mis.get("unit")) if txt(mis.get("code")) else None,
            "score": None, "max": None, "self": it["basis"] == "self" and it["verdict"] != "blank",
            "adaptive": d["mode"] == "adaptive", "retry": it.get("retry"), "round": order, "pos": k if d["mode"] == "adaptive" else 0})
        if txt(mis.get("code")) and is_code(mis.get("unit")):
            st.unit_votes[mis["code"]][norm_code(mis["unit"])] += 1
    done |= mine
    if lost + bare:
        here = st.papers.get(p.parent)
        st.unsure[src] = {"why": "old" if not sheet else "no-card" if not paper else "bare" if bare else "ids", "n": lost + bare, "folder": p.parent, "file": p.name,
                          "page": None if sheet else d["paper"]["id"],
                          "note": "同一個資料夾的 paper.json 卷名、題數、題號或代碼對不上" if here else "同一個資料夾也沒有 paper.json"}
    spent = num(d.get("elapsed_seconds"))
    st.studies.append({"subject": subject, "date": when, "mode": MODES[d["mode"]], "title": title, "attempt": d["attempt"][:6],
                       "elapsed_seconds": spent if spent is not None and 0 <= spent <= 86400 else None,
                       **{k: n[k] for k in ("items", "correct", "incorrect", "blank", "unrated", "self_rated", "flagged",
                                            "retried", "retry_correct", "repeated")}})
    st.sources.append({"kind": "practice-record", "source": src, "date": when, "subject": subject, "items": len(d["items"]), "paper": bool(paper)})


def load_all(paths: list[Path], since: str | None, subject: str | None, unit_map: dict | None) -> Store:
    st = Store()
    logs, records = [], []
    for p in iter_json(paths):
        if p.name == "DIAGNOSIS.json":
            continue
        data = load_json(p)
        if data is None:
            st.warn(f"{p.name}：讀不懂（不是完整的 JSON，可能下載到一半或編碼不對），沒有算進來")
        if not isinstance(data, dict):
            continue
        fmt = data.get("format")
        if p.name == "paper.json" and not fmt:
            st.papers[p.parent] = data
        if fmt == GRADING:
            st.guard(f"{p.parent.name}/{p.name}", load_grading, p, data, st, since, subject)
        elif fmt == MISTAKE_LOG:
            logs.append((p, data))
        elif fmt == PROGRESS:
            st.guard(p.name, load_progress, p, data, st, subject)
        elif fmt == PRACTICE:
            records.append((p, data))
    for p, _ in records:                      # 只給紀錄檔、沒給資料夾時，卷子不在掃描清單裡
        beside = p.parent / "paper.json"
        if p.parent not in st.papers and beside.exists():
            paper = load_json(beside)
            if isinstance(paper, dict):
                st.papers[p.parent] = paper
    load_practice(records, st, since, subject)
    warn_double(st)
    for p, data in logs:
        st.guard(p.name, load_mistake_log, p, data, st, since, subject)
    # 練習遊戲的科目：沒指定時，用誤解代碼去對批改紀錄；紀錄裡只有一科就歸那一科
    item_subjects = {r["subject"] for r in st.items if r["subject"] != "未標科目"}
    for g in st.games:
        if g["subject"]:
            continue
        votes = collections.Counter(r["subject"] for r in st.items
                                    for m in g["mistakes"] if m["code"] and m["code"] == r["mis_code"])
        if votes:
            g["subject"] = votes.most_common(1)[0][0]
        elif len(item_subjects) == 1:
            g["subject"] = next(iter(item_subjects))
        else:
            g["subject"] = "未標科目"
            st.warn(f"{g['source']} 的遊戲 {g['game']} 判斷不出科目；用 --subject 指定後重跑")
    # 字串誤解：用其他紀錄的「中文名稱 → 代碼」補回
    for rec in st.items:
        if not rec["mis_code"] and rec["mis_label"] and rec["mis_label"] in st.label_to_code:
            rec["mis_code"] = st.label_to_code[rec["mis_label"]]
    for k, v in (unit_map or {}).items():
        if is_code(v):
            st.unit_votes[k][norm_code(v)] += 100
    if not st.sources:
        st.warn("找不到任何紀錄（GRADING*.json、誤解紀錄、學習紀錄總表、練習紀錄）")
    return st


# ───────────── 分析 ─────────────

def unit_of(mcode: str | None, st: Store) -> str | None:
    votes = st.unit_votes.get(mcode or "")
    return votes.most_common(1)[0][0] if votes else None


def miss_weight(rec: dict) -> float:
    if rec.get("max"):
        lost = (rec["max"] - (rec.get("score") or 0)) / rec["max"]
        return round(2 * lost, 2)
    return DIFF_WEIGHT.get(rec.get("difficulty"), 2)


def is_correct(rec: dict) -> bool:
    if rec.get("max"):
        return (rec.get("score") or 0) >= rec["max"]
    return rec.get("verdict") == "correct"


def analyse_subject(subject: str, st: Store, today: date, exam: date | None, focus_n: int, paper_items: int) -> dict:
    recs = [r for r in st.items if r["subject"] == subject]
    graded = [r for r in recs if not r["review"] and r["verdict"] in ("correct", "incorrect", "blank")]
    small = len(graded) < SMALL_SUBJECT
    review = [r for r in recs if r["review"]]
    blocked = bool(recs) and len(review) / len(recs) > REVIEW_BLOCK
    dates = sorted({r["date"] for r in graded if r["date"]})

    # 每次（每份卷）的成績走勢
    trend = []
    for src in sorted({(r["date"] or "", r["source"]) for r in graded if not r.get("adaptive")}):   # 適性練習的題目跟著作答變，答對率不能比
        rs = [r for r in graded if (r["date"] or "", r["source"]) == src]
        ch = [r for r in rs if not r.get("max")]
        es = [r for r in rs if r.get("max")]
        row = {"date": src[0] or None, "source": src[1], "graded": len(rs), "correct": sum(is_correct(r) for r in rs),
               "accuracy": round(sum(is_correct(r) for r in rs) / len(rs), 3), "kind": "練習" if rs[0]["kind"] == "practice" else "考卷"}
        if es:
            row["essay_points"] = sum(r.get("score") or 0 for r in es)
            row["essay_max"] = sum(r["max"] for r in es)
        if subject == "數學" and ch and es:
            row["weighted_score"] = round(sum(is_correct(r) for r in ch) / len(ch) * 85 + row["essay_points"] / row["essay_max"] * 15, 1)
        trend.append(row)

    # 誤解
    mis: dict[str, dict] = {}
    for r in recs:
        if r["mis_code"] or r["mis_label"]:
            k = r["mis_code"] or f"label:{r['mis_label']}"
            m = mis.setdefault(k, {"code": r["mis_code"], "label": r["mis_label"], "unit": unit_of(r["mis_code"], st),
                                   "unit_raw": None, "occurrences": []})
            if r.get("unit_raw") and not is_code(r["unit_raw"]):
                m["unit_raw"] = r["unit_raw"]
            elif r.get("unit_raw") and not m["unit"]:
                m["unit"] = norm_code(r["unit_raw"])   # 只有中文名稱的誤解沒有代碼可以投票，用那一題自己的單元
            m["label"] = m["label"] or r["mis_label"]
            m["occurrences"].append({"date": r["date"], "source": r["source"],
                                     "kind": "self-study" if r["kind"] == "practice" else "exam", "count": 1})
    for g in [g for g in st.games if g["subject"] == subject]:
        for x in g["mistakes"]:
            m = mis.setdefault(x["code"], {"code": x["code"], "label": x.get("label"), "unit": unit_of(x["code"], st),
                                           "unit_raw": None, "occurrences": []})
            m["label"] = m["label"] or x.get("label")
            m["occurrences"].append({"date": g["date"], "source": g["source"], "kind": "practice", "count": x["count"]})
    all_dates = sorted({o["date"] for m in mis.values() for o in m["occurrences"] if o["date"]} | set(dates))
    recent = set(all_dates[-2:])
    for m in mis.values():
        ds = sorted({o["date"] for o in m["occurrences"] if o["date"]})
        m["distinct_dates"] = len(ds)
        m["last_date"] = ds[-1] if ds else None
        m["total"] = sum(o["count"] for o in m["occurrences"])
        m["persistent"] = len(ds) >= 2 and bool(ds) and ds[-1] in recent
        if not m["unit"]:
            why = f"批改紀錄的 unit 寫「{m['unit_raw']}」，不是課綱代碼" if m.get("unit_raw") else "批改紀錄沒有 unit"
            st.warn(f"誤解 {m['code'] or m['label']} 對不到學習內容代碼（{why}）；用 bank.py lookup 查到代碼後以 --unit-map 補")

    # 代碼（計分單位＝學習內容代碼＋細項；官方沒有學習內容的題目改用學習表現代碼）
    codes: dict[tuple, dict] = {}

    def new_slot(code: str, sub: str | None, kind: str) -> dict:
        return {"code": code, "subtopic": sub, "kind": kind, "attempts": 0, "correct": 0, "weighted_miss": 0.0,
                "history": [], "categories": collections.Counter(), "misconceptions": collections.Counter(),
                "cases": 0, "practice_mistakes": 0, "last_wrong": None, "self": 0}

    def slot(code: str, sub: str | None = None, kind: str = "學習內容") -> dict:
        return codes.setdefault((code, sub), new_slot(code, sub, kind))

    def add_attempt(s: dict, r: dict, ok: bool) -> None:
        s["attempts"] += 1
        s["correct"] += ok
        s["history"].append((r["date"] or "", r.get("round") or 0, r.get("pos") or 0, ok, bool(r.get("adaptive"))))
        s["self"] += bool(r.get("self"))
        s["practice_mistakes"] += r.get("retry") == "incorrect"   # 看過詳解重練還是錯
        if not ok:
            s["weighted_miss"] += miss_weight(r)
            s["last_wrong"] = max(filter(None, [s["last_wrong"], r["date"]]), default=None)
            if r["category"]:
                s["categories"][r["category"]] += 1
            if r["mis_code"]:
                s["misconceptions"][r["mis_code"]] += 1

    themes: dict[str, dict] = {}
    for r in graded:
        ok = is_correct(r)
        keys = unit_keys(r)
        for code, sub, kind in keys:
            add_attempt(slot(code, sub, kind), r, ok)
        for th in {theme_of(c) for c, _, _ in keys if c != "未標代碼"}:  # 一題在同一主題只算一次
            add_attempt(themes.setdefault(th, new_slot(th, None, "主題")), r, ok)
    for cs in [c for c in st.cases if c["subject"] == subject and c["code"]]:
        for s in (slot(cs["code"]), themes.setdefault(theme_of(cs["code"]), new_slot(theme_of(cs["code"]), None, "主題"))):
            s["cases"] += cs["cases"]
            s["weighted_miss"] += 2 * cs["cases"]
            s["last_wrong"] = max(filter(None, [s["last_wrong"], cs["last_wrong"]]), default=None)
            for k, n in (cs["error_counts"] or {}).items():
                s["categories"][k] += n
    for m in mis.values():
        if m["unit"]:
            for o in m["occurrences"]:
                if o["kind"] == "practice":
                    for s in (slot(m["unit"]), themes.setdefault(theme_of(m["unit"]), new_slot(theme_of(m["unit"]), None, "主題"))):
                        s["practice_mistakes"] += o["count"]
                        s["misconceptions"][m["code"]] += o["count"]
    persistent_codes = {m["code"] for m in mis.values() if m["persistent"] and m["code"]}
    out_themes = sorted((judge(s, persistent_codes, small, today, exam) for s in themes.values()),
                        key=lambda c: (-c["priority"], c["code"]))
    theme_status = {th["code"]: th["status"] for th in out_themes}
    out_codes = []
    for s in codes.values():
        c = judge(s, persistent_codes, small, today, exam)
        c["theme"] = theme_of(s["code"]) if s["code"] != "未標代碼" else None
        c["theme_status"] = theme_status.get(c["theme"])
        out_codes.append(c)
    out_codes.sort(key=lambda c: (-c["priority"], c["code"], c.get("subtopic") or ""))

    # 練習
    practice = []
    for g in [g for g in st.games if g["subject"] == subject]:
        fi, fc, fd = g["first_items"], g["first_correct"], g["first_independent"]
        practice.append({
            "game": g["game"], "date": g["date"], "attempts": g["attempts"], "correct": g["correct"],
            "first_try_items": fi, "first_try_correct": fc, "first_try_independent": fd,
            "independent_rate": round(fd / fi, 3) if isinstance(fd, int) and fi else None,
            "right_only_after_hint": (fc - fd) if isinstance(fc, int) and isinstance(fd, int) else None,
            "replays": g["replays"],
            "mistakes": g["mistakes"],
        })

    studies = sorted(({k: v for k, v in x.items() if k != "subject"} for x in st.studies if x["subject"] == subject),
                     key=lambda x: x["date"])   # 同一天照開始時間（讀進來時已經排好）
    cats = collections.Counter(r["category"] for r in graded if not is_correct(r) and r["category"])
    weak = [c for c in out_codes if c["status"] in ("弱點", "待觀察") and c["code"] != "未標代碼"]
    # 主題補救：單一代碼樣本太少（資料不足），但所屬主題整體是弱點，而且這個代碼答錯過
    rescued = [c for c in out_codes if c["status"] == "資料不足" and c["code"] != "未標代碼"
               and c["theme_status"] == "弱點" and (c["attempts"] - c["correct"] + c["cases"] + c["practice_mistakes"]) > 0]
    for c in rescued:
        c["via_theme"] = True
    weak += rescued
    if blocked:
        weak = []
    sel = weak[:focus_n]
    nums = [2] * len(sel) if small else allocate(sel, paper_items)
    focus, counts, focus_perf, counts_perf, subtopics = [], {}, [], {}, {}
    for c, n in zip(sel, nums):
        if c["kind"] == "學習表現":
            if c["code"] not in focus_perf:
                focus_perf.append(c["code"])
            if n > 0:
                counts_perf[c["code"]] = counts_perf.get(c["code"], 0) + n
        else:
            if c["code"] not in focus:
                focus.append(c["code"])
            if n > 0:
                counts[c["code"]] = counts.get(c["code"], 0) + n
            if c.get("subtopic"):
                subtopics.setdefault(c["code"], []).append(c["subtopic"])
    actions = []
    for c in sel:
        cat = next(iter(c["error_categories"]), None)
        skill, how = ACTIONS.get(cat, ("ai-study-commander", "本質透視拆解這個代碼的錯題，找出卡住的地方"))
        if subject != "數學" and cat == "計算失誤":
            how = "練「蓋住答案重算、對單位」的檢查習慣；math-practice-kit 的八型小遊戲（各科可用）出幾題同型題"
        if c["kind"] == "學習表現":
            skill, how = ("math-concept-page", "探究能力（不綁課本單元）：做變因、數據判讀或實驗設計的觀念頁，"
                          "再用 math-practice-kit 的分類進框或拖拉遊戲練「找操縱、應變、控制變因」")
        actions.append({"code": c["code"], "subtopic": c.get("subtopic"), "kind": c["kind"], "main_error": cat,
                        "skill": skill, "how": how, "misconceptions": c["persistent_misconceptions"],
                        "via_theme": bool(c.get("via_theme"))})
    for m in [m for m in mis.values() if m["persistent"]]:
        game = ("對應這個誤解的理解型遊戲或八型小遊戲" if subject == "數學"
                else "八型小遊戲或分類進框（各科可用），把這個誤解做成誘答")
        actions.append({"misconception": m["code"] or m["label"], "unit": m["unit"], "skill": "math-practice-kit",
                        "how": f"用{game}練（誤解代碼和批改同一套），練完再匯出誤解紀錄"})
    notes = []
    if small:
        notes.append(f"{subject}只有 {len(graded)} 題批改紀錄：不判弱點或已掌握，補強先出每個代碼 2 題的小考，多累積紀錄再診斷")
    if review:
        lst = "、".join(f"{r['source']} 第 {r['id']} 題（{','.join(r['codes']) or '未標代碼'}）" for r in review[:10])
        notes.append(f"有 {len(review)} 題看不清或需覆核，沒算進對錯：{lst}{' 等' if len(review) > 10 else ''}；覆核後重跑")
    if blocked:
        notes.append(f"需覆核的題目占 {len(review)}/{len(recs)}（超過 {REVIEW_BLOCK:.0%}）：先請人覆核再診斷，這一科不給補強卷代碼")
    waiting = sum(x["unrated"] for x in studies)
    if waiting:
        notes.append(f"練習紀錄有 {waiting} 題還沒自己核對，沒算進來：回到那份自習頁按「我對了」或「還沒全對」，再下載一次紀錄")
    selfed = sum(bool(r.get("self")) for r in graded)
    if selfed:
        notes.append(f"有 {selfed} 題是學生自己核對的（非選、填充），可能比實際寬鬆；全部都是自己核對的代碼不判「已掌握」")
    untagged = next((c for c in out_codes if c["code"] == "未標代碼"), None)
    if untagged and untagged["attempts"] - untagged["correct"] > 0:
        mm = "、".join(untagged["misconceptions"]) or "沒有誤解代碼"
        notes.append(f"有 {untagged['attempts'] - untagged['correct']} 題答錯的題目沒有學習內容代碼（誤解：{mm}）："
                     "請把卷子的 paper.json 放在批改結果旁邊，或在批改時寫 misconception.unit，再重跑")
    return {
        "subject": subject,
        "overall": {"graded": len(graded), "correct": sum(is_correct(r) for r in graded),
                    "accuracy": round(sum(is_correct(r) for r in graded) / len(graded), 3) if graded else None,
                    "needs_review": len(review), "trend": trend,
                    "by_kind": {name: {"graded": len(rs), "correct": sum(is_correct(r) for r in rs)}
                                for name, rs in (("考卷", [r for r in graded if r["kind"] != "practice"]),
                                                 ("練習", [r for r in graded if r["kind"] == "practice"])) if rs}},
        "codes": out_codes,
        "themes": out_themes,
        "misconceptions": sorted(mis.values(), key=lambda m: (not m["persistent"], -m["total"])),
        "error_categories": dict(cats.most_common()),
        "practice": practice,
        "self_study": studies,
        "blocked": blocked,
        "next_paper": {"subject": subject, "focus_codes": focus, "counts": counts, "blocked": blocked,
                       "subtopics": subtopics, "focus_perf": focus_perf, "counts_perf": counts_perf,
                       "rationale": [f"{label_of(c)}：{c['status']}"
                                     + ("（主題 " + str(c["theme"]) + " 整體是弱點）" if c.get("via_theme") else "")
                                     + f"，答對 {c['correct']}/{c['attempts']}，加權失分 {c['weighted_miss']}"
                                     + (f"，持續的誤解 {'、'.join(c['persistent_misconceptions'])}" if c["persistent_misconceptions"] else "")
                                     for c in sel]},
        "actions": actions,
        "notes": notes,
    }


def unit_keys(r: dict) -> list[tuple]:
    """一題記在哪些計分單位：學習內容代碼（＋細項）；沒有學習內容時用學習表現代碼；都沒有就是「未標代碼」。"""
    if r["codes"]:
        return [(c, r.get("subtopic"), "學習內容") for c in r["codes"]]
    if r.get("perf"):
        return [(c, r.get("subtopic"), "學習表現") for c in r["perf"]]
    return [("未標代碼", None, "學習內容")]


def theme_of(code: str) -> str:
    """主題＝代碼第一個「-」前面那段：地Ac-IV-2 → 地Ac、Eb-IV-8 → Eb、pe-IV-1 → pe、N-7-9 → N。"""
    m = re.match(r"^([^-]+)-", str(code))
    return m.group(1) if m else str(code)


def label_of(c: dict) -> str:
    s = c["code"] + (f"｜{c['subtopic']}" if c.get("subtopic") else "")
    return s + ("（學習表現）" if c.get("kind") == "學習表現" else "")


def judge(s: dict, persistent_codes: set, small: bool, today: date, exam: date | None) -> dict:
    """一個計分單位（代碼、代碼＋細項，或主題）的走勢、狀態與優先度；規則見 references/rules.md。"""
    hist = sorted(s["history"])
    by_date: dict[str, list[bool]] = collections.defaultdict(list)
    for d, _, _, ok, _ in hist:
        by_date[d].append(ok)
    fixed: dict[str, list[bool]] = collections.defaultdict(list)   # 走勢只看固定卷；適性練習的難度會跟著作答變
    for d, _, _, ok, adaptive in hist:
        if not adaptive:
            fixed[d].append(ok)
    ds = sorted(fixed)
    trend_word = "資料不足"
    if len(ds) >= 2:
        first = sum(fixed[ds[0]]) / len(fixed[ds[0]])
        last = sum(fixed[ds[-1]]) / len(fixed[ds[-1]])
        if first == last == 0:
            trend_word = "一直沒對"
        elif first == last == 1:
            trend_word = "一直都對"
        else:
            trend_word = "改善" if last - first >= 0.25 else "退步" if first - last >= 0.25 else "持平"
    evidence = s["attempts"] + s["cases"]
    acc = s["correct"] / s["attempts"] if s["attempts"] else None
    last_ok = hist[-1][3] if hist else None      # 同一天照練習的先後（輪次、適性練習的作答順序）；考卷沒有先後，有一題對就算對
    pers = sorted(c for c in s["misconceptions"] if c in persistent_codes)
    if evidence < MIN_EVIDENCE:
        status = "資料不足"
    elif pers or (((acc is not None and acc <= 0.5) or s["weighted_miss"] >= 4)
                  and not (trend_word == "改善" and last_ok)):
        status = "弱點"
    elif acc is not None and acc >= 0.8 and last_ok and s["self"] < s["attempts"]:
        status = "已掌握"   # 全部都是自己核對的，不下「已掌握」
    else:
        status = "待觀察"
    if small and status in ("弱點", "已掌握"):
        status = "待觀察"  # 整科題數太少：不下弱點或已掌握的結論
    priority = round(s["weighted_miss"] + 2 * len(pers) + (1 if last_ok is False else 0)
                     + 0.5 * s["practice_mistakes"] - (2 if trend_word == "改善" and last_ok else 0), 2)
    out = {
        "code": s["code"], "attempts": s["attempts"], "correct": s["correct"],
        "accuracy": round(acc, 3) if acc is not None else None, "weighted_miss": round(s["weighted_miss"], 2),
        "cases": s["cases"], "practice_mistakes": s["practice_mistakes"], "self_rated": s["self"],
        "last_wrong": s["last_wrong"], "trend": trend_word, "status": status, "priority": priority,
        "error_categories": dict(s["categories"].most_common()),
        "misconceptions": [c for c, _ in s["misconceptions"].most_common()],
        "persistent_misconceptions": pers,
    }
    if s.get("kind") != "主題":
        out["subtopic"] = s.get("subtopic")
        out["kind"] = s.get("kind", "學習內容")
        out["review"] = review_dates(s, by_date, today, exam)
    return out


def allocate(weak: list[dict], total: int) -> list[int]:
    """依優先度分配補強卷題數（回傳和 weak 同順序的題數）：每個單位先 1 題，剩下的一題一題給
    「優先度 ÷（已分到題數＋1）」最大的；有兩個以上單位時，一個最多分到一半，留題目給其他弱點。"""
    if not weak or total <= 0:
        return [0] * len(weak)
    n = min(len(weak), total)
    cap = total if n == 1 else -(-total // 2)
    pr = [max(c["priority"], 0.5) for c in weak[:n]]
    counts = [1] * n
    for _ in range(total - n):
        open_ = [i for i in range(n) if counts[i] < cap]
        if not open_:
            break
        i = max(open_, key=lambda i: pr[i] / (counts[i] + 1))
        counts[i] += 1
    return counts + [0] * (len(weak) - n)


def review_dates(s: dict, by_date: dict, today: date, exam: date | None) -> dict | None:
    """錯題四步流程的節奏：最近一次錯的隔天、一週後、考前；之後每一次全對往後推一格。"""
    if not s["last_wrong"]:
        return None
    lw = date.fromisoformat(s["last_wrong"])
    slots = [lw + timedelta(days=1), lw + timedelta(days=7)] + ([exam] if exam and exam >= today else [])
    passed = sum(1 for d, oks in by_date.items() if d and d > s["last_wrong"] and all(oks))
    if passed >= len(slots):
        return {"next": None, "note": "這一輪複習都做完了"}
    nxt = slots[passed]
    names = ["隔天", "一週後", "考前"]
    return {"next": nxt.isoformat(), "overdue": nxt < today, "slot": names[passed],
            "slots": [{"slot": names[i], "date": d.isoformat(), "done": i < passed} for i, d in enumerate(slots)]}


# ───────────── 輸出 ─────────────

def build(paths: list[Path], a) -> dict:
    st = load_all(paths, a.since, a.subject, load_json(Path(a.unit_map)) if a.unit_map else None)
    today = date.fromisoformat(a.today) if a.today else date.today()
    exam = date.fromisoformat(a.exam_date) if a.exam_date else None
    subjects = sorted({r["subject"] for r in st.items} | {g["subject"] for g in st.games if g["subject"]}
                      | {c["subject"] for c in st.cases})
    per = {s: analyse_subject(s, st, today, exam, a.focus_n, a.paper_items) for s in subjects}
    main = a.subject or max(per, key=lambda s: per[s]["overall"]["graded"], default=None)
    return {
        "format": FORMAT, "version": 1,
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "today": today.isoformat(), "exam_date": exam.isoformat() if exam else None,
        "sources": st.sources, "subjects": per,
        "next_paper": per[main]["next_paper"] if main in per else None,
        "warnings": st.warnings,
    }


def fmt(v) -> str:
    return "沒有資料" if v is None or v == [] else str(v)


def report(d: dict) -> str:
    out = ["# 學習診斷報告", "", f"> 產生時間 {d['generated_at']}；紀錄 {len(d['sources'])} 份。"
           "數字由 learning-diagnosis 的 diagnose.py 算出；通過率與等級都是參考，不等於正式考試結果。", ""]
    for s, x in d["subjects"].items():
        o = x["overall"]
        out += [f"## {s}", "", f"- 批改 {o['graded']} 題、答對 {o['correct']} 題（{fmt(o['accuracy'])}），需覆核 {o['needs_review']} 題"]
        if "練習" in (o.get("by_kind") or {}):
            out.append("- 其中 " + "、".join(f"{k} {v['correct']}/{v['graded']}" for k, v in o["by_kind"].items()))
        for n in x["notes"]:
            out.append(f"- ⚠ {n}")
        if o["trend"]:
            out += ["", "| 日期 | 紀錄 | 題數 | 答對率 | 非選 | 加權分數 |", "| :-- | :-- | --: | --: | :-- | --: |"]
            for t in o["trend"]:
                es = f"{t['essay_points']}/{t['essay_max']}" if "essay_max" in t else "—"
                out.append(f"| {fmt(t['date'])} | {t['source']} | {t['graded']} | {t['accuracy']} | {es} | {t.get('weighted_score', '—')} |")
        out += ["", "### 學習內容代碼（有細項的分開算；只考學習表現的題目記在學習表現代碼）", "",
                "| 代碼 | 狀態 | 答對 | 加權失分 | 走勢 | 主要錯因 | 持續的誤解 | 下次複習 |",
                "| :-- | :-- | :-- | --: | :-- | :-- | :-- | :-- |"]
        for c in x["codes"]:
            rv = (c["review"] or {}).get("next") if c["review"] else None
            if rv and (c["review"] or {}).get("overdue"):
                rv = f"{rv}（已過，盡快）"
            later = [s for s in ((c["review"] or {}).get("slots") or []) if not s["done"] and s["date"] != (c["review"] or {}).get("next")]
            if rv and later:
                rv += "；之後 " + "、".join(f"{s['slot']} {s['date']}" for s in later)
            st_txt = c["status"] + ("（主題弱點）" if c.get("via_theme") else "")
            out.append(f"| {label_of(c)} | {st_txt} | {c['correct']}/{c['attempts']} | {c['weighted_miss']} | {c['trend']} | "
                       f"{next(iter(c['error_categories']), '—')} | {'、'.join(c['persistent_misconceptions']) or '—'} | {fmt(rv)} |")
        if x.get("themes"):
            out += ["", "### 主題（代碼前段相同的合在一起；單一代碼樣本少時看這裡）", "",
                    "| 主題 | 狀態 | 答對 | 加權失分 | 走勢 |", "| :-- | :-- | :-- | --: | :-- |"]
            out += [f"| {th['code']} | {th['status']} | {th['correct']}/{th['attempts']} | {th['weighted_miss']} | {th['trend']} |"
                    for th in x["themes"]]
        if x["misconceptions"]:
            out += ["", "### 誤解", ""]
            for m in x["misconceptions"]:
                unit = m["unit"] or (f"對不到（unit 寫「{m['unit_raw']}」）" if m.get("unit_raw") else "對不到（沒有 unit）")
                out.append(f"- {'🔁 持續　' if m['persistent'] else ''}{m['code'] or '（無代碼）'}　{m['label'] or ''}：共 {m['total']} 次、"
                           f"{m['distinct_dates']} 個日期，最近 {fmt(m['last_date'])}；單元 {unit}")
        if x["practice"]:
            out += ["", "### 練習遊戲", ""]
            for g in x["practice"]:
                out.append(f"- {g['game']}（{fmt(g['date'])}）：作答 {fmt(g['attempts'])}、答對 {fmt(g['correct'])}；第一次就對 "
                           f"{fmt(g['first_try_correct'])}/{fmt(g['first_try_items'])}，其中沒看提示 {fmt(g['first_try_independent'])}"
                           f"（看提示才對 {fmt(g['right_only_after_hint'])} 題）")
        if x.get("self_study"):
            out += ["", "### 自習、適性練習、答題卡", ""]
            for g in x["self_study"]:
                bits = [f"答對 {g['correct']}/{g['items'] - g['unrated']}"]
                bits += [f"{t} {g[k]} 題" for k, t in (("blank", "沒作答"), ("unrated", "還沒核對"), ("self_rated", "自己核對"), ("flagged", "標記"),
                                                     ("repeated", "同一天重做不計")) if g[k]]
                if g["retried"]:
                    bits.append(f"重練 {g['retried']} 題、對 {g['retry_correct']} 題")
                if g["elapsed_seconds"]:
                    bits.append(f"用時 {round(g['elapsed_seconds'] / 60)} 分鐘")
                out.append(f"- {g['date']}　{g['title']}（{g['mode']}）：" + "，".join(bits)
                           + ("；題目會跟著作答變難變簡單，答對率不和考卷比" if g["mode"] == "適性練習" else ""))
        np = x["next_paper"]
        out += ["", "### 下一份補強卷", ""]
        if np.get("blocked"):
            out.append("- 先覆核需覆核的題目再重跑；這一科暫時不給補強卷代碼")
        elif np["focus_codes"] or np.get("focus_perf"):
            if np["counts"]:
                out.append("- 代碼與題數：" + "、".join(f"{k} {v} 題" + (f"（細項：{'、'.join(np['subtopics'][k])}）" if k in np.get("subtopics", {}) else "")
                                                for k, v in np["counts"].items()))
            if np.get("counts_perf"):
                out.append("- 學習表現（探究能力，不綁單元）與題數：" + "、".join(f"{k} {v} 題" for k, v in np["counts_perf"].items()))
            out += [f"- {r}" for r in np["rationale"]]
            out.append(f"- 出卷：`mock-exam-builder` 的 `plan --focus-file DIAGNOSIS.json`（或 `--focus-codes {','.join(np['focus_codes'])}`）")
            out.append("- 先練再考：`question-bank-builder` 的 `bank.py export --focus-file DIAGNOSIS.json` 挑題，"
                       "`mock-exam-builder` 的 `practice_page.py adaptive --diagnosis DIAGNOSIS.json` 做適性練習")
        else:
            out.append("- 目前沒有明確的弱點代碼（或資料不足）")
        if x["actions"]:
            out += ["", "### 建議交給誰", ""]
            for ac in x["actions"]:
                who = (label_of(ac) if ac.get("code") else ac.get("misconception"))
                out.append(f"- {who}：`{ac['skill']}` — {ac['how']}")
        out.append("")
    if d["warnings"]:
        out += ["## 資料提醒", ""] + [f"- {w}" for w in d["warnings"]] + [""]
    return "\n".join(out)


def cmd_run(a) -> int:
    a.subject = canon(a.subject)
    d = build([Path(p) for p in a.paths], a)
    md = report(d)
    if a.out_dir:
        od = Path(a.out_dir)
        od.mkdir(parents=True, exist_ok=True)
        (od / "DIAGNOSIS.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        (od / "學習診斷報告.md").write_text(md, encoding="utf-8")
        print(f"OK {od / 'DIAGNOSIS.json'}、{od / '學習診斷報告.md'}")
        for s, x in d["subjects"].items():
            print(f"SUBJECT {s} graded={x['overall']['graded']} weak={sum(c['status'] == '弱點' for c in x['codes'])} "
                  f"focus={','.join(x['next_paper']['focus_codes']) or '-'}"
                  + (f" perf={','.join(x['next_paper']['focus_perf'])}" if x["next_paper"].get("focus_perf") else ""))
        for w in d["warnings"]:
            print(f"WARN {w}")
    else:
        sys.stdout.write(md)
    return 0 if d["sources"] else 1


def cmd_check(a) -> int:
    d = load_json(Path(a.file))
    errs = []
    if not isinstance(d, dict) or d.get("format") != FORMAT or d.get("version") != 1:
        errs.append("format 要是 learning-diagnosis/diagnosis、version 1")
    else:
        for s, x in (d.get("subjects") or {}).items():
            for k in ("overall", "codes", "misconceptions", "next_paper", "actions"):
                if k not in x:
                    errs.append(f"{s}：缺 {k}")
            for c in x.get("codes") or []:
                if c.get("status") not in ("弱點", "待觀察", "已掌握", "資料不足"):
                    errs.append(f"{s} {c.get('code')}：status 不對")
                if c.get("via_theme") and c.get("status") != "資料不足":
                    errs.append(f"{s} {c.get('code')}：via_theme 只用在「資料不足」但主題是弱點的代碼")
                if c.get("kind") not in (None, "學習內容", "學習表現"):
                    errs.append(f"{s} {c.get('code')}：kind 要是 學習內容 或 學習表現")
            np_ = x.get("next_paper") or {}
            rows = {(c.get("code"), c.get("kind")) for c in x.get("codes") or []}
            for code in np_.get("focus_codes") or []:
                if (code, "學習內容") not in rows and (code, None) not in rows:
                    errs.append(f"{s}：focus_codes 的 {code} 不在 codes")
            for code in np_.get("focus_perf") or []:
                if (code, "學習表現") not in rows:
                    errs.append(f"{s}：focus_perf 的 {code} 不是學習表現單位")
            for code in (np_.get("subtopics") or {}):
                if code not in (np_.get("focus_codes") or []):
                    errs.append(f"{s}：subtopics 的 {code} 不在 focus_codes")
        if re.search(r'"(name|player|姓名|學號|座號)"\s*:', json.dumps(d, ensure_ascii=False)):
            errs.append("輸出出現姓名、暱稱或學號欄位")
    for e in errs:
        print(f"ERROR {e}")
    print(f"DIAGNOSIS_CHECK errors={len(errs)}")
    return 1 if errs else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="學習紀錄診斷")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run")
    p.add_argument("paths", nargs="+")
    p.add_argument("--out-dir")
    p.add_argument("--subject")
    p.add_argument("--since")
    p.add_argument("--today")
    p.add_argument("--exam-date")
    p.add_argument("--focus-n", type=int, default=4)
    p.add_argument("--paper-items", type=int, default=10, help="補強卷要分配的題數")
    p.add_argument("--unit-map", help="誤解代碼 → 學習內容代碼的 JSON 對照（批改紀錄沒有 unit 時用）")
    p.set_defaults(func=cmd_run)
    p = sub.add_parser("check")
    p.add_argument("file")
    p.set_defaults(func=cmd_check)
    a = ap.parse_args(argv)
    return a.func(a)


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_LEARNING_DIAGNOSIS_SCRIPTS_DIAGNOSE_PY_FE6B8239F2

# learning-diagnosis/scripts/tests/test_diagnose.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/learning-diagnosis/scripts/tests/test_diagnose.py")"
cat > "{{SYNC_ROOT}}/skills/learning-diagnosis/scripts/tests/test_diagnose.py" <<'AGENT_LAZYPACK_LEARNING_DIAGNOSIS_SCRIPTS_TESTS_TEST_DIAGNOSE_PY_CFE30714F8'
"""diagnose.py 的測試：用假紀錄（不含任何真實學生資料）檢查彙整、判斷規則與輸出格式。

執行：python3 -m unittest discover -s scripts/tests（在技能資料夾）
"""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import diagnose  # noqa: E402


def run(*argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = diagnose.main([str(x) for x in argv])
    return code, buf.getvalue()


def mis(code, label, unit):
    return {"code": code, "label": label, "unit": unit, "source": "pool"}


def item(i, verdict, cat=None, m=None, review=False, score=None, mx=None):
    it = {"id": str(i), "final": "x", "verdict": verdict, "feedback": "f", "confidence": 0.9,
          "needs_review": review, "evidence": "e"}
    if verdict == "incorrect":
        it["error_category"], it["misconception"] = cat, m
    if score is not None:
        it["score"], it["max"] = score, mx
    return it


def paper(subject, qs, essay_code=None):
    secs = [{"title": "選擇", "type": "choice", "questions": [
        {"num": i + 1, "codes": [c], "difficulty": d, "answer": "A", "options": ["1", "2", "3", "4"]} for i, (c, d) in enumerate(qs)]}]
    if essay_code:
        secs.append({"title": "非選", "type": "essay", "questions": [{"num": 1, "codes": [essay_code], "difficulty": "難"}]})
    return {"meta": {"subject": subject, "title": "t"}, "sections": secs}


class DiagnoseTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "records"
        S = mis("sign_not_flipped", "移項沒有變號", "A-7-3")
        R = mis("ratio_inverted", "比例倒置", "N-7-9")
        self.write("m1/paper.json", paper("數學", [("A-7-3", "易"), ("A-7-3", "中"), ("N-7-9", "中"), ("N-7-9", "難"), ("D-7-1", "易")], "N-7-9"))
        self.write("m1/GRADING.json", {"format": "homework-grader/grading", "version": 1, "mode": "C", "subject": "數學",
                                       "key_source": "answer-key", "graded_at": "2026-11-20T20:00:00+08:00", "items": [
            item(1, "incorrect", "計算失誤", S), item(2, "incorrect", "計算失誤", S), item(3, "incorrect", "觀念不清", R),
            item(4, "incorrect", "觀念不清", R), item(5, "correct"), item("非選1", "incorrect", "觀念不清", R, score=1, mx=3)]})
        self.write("m2/paper.json", paper("數學", [("A-7-3", "易"), ("A-7-3", "中"), ("N-7-9", "中"), ("N-7-9", "難"), ("D-7-1", "易")]))
        self.write("m2/GRADING.json", {"format": "homework-grader/grading", "version": 1, "mode": "C", "subject": "數學",
                                       "key_source": "answer-key", "graded_at": "2026-12-01T20:00:00+08:00", "items": [
            item(1, "incorrect", "計算失誤", S), item(2, "correct"), item(3, "correct"), item(4, "correct"),
            item(5, "unreadable", review=True)]})
        self.write("practice/log.json", {"format": "math-practice-kit/mistake-log", "version": 1, "player": "暱稱X",
                                         "exportedAt": "2026-11-28T10:00:00Z", "range": {"to": "2026-11-28T10:00:00Z"}, "games": [
            {"game": "lin-board", "attempts": 10, "correct": 7,
             "firstTry": {"items": 6, "correct": 5, "rate": 0.83, "independent": 3, "independentRate": 0.5},
             "mistakes": [{"code": "sign_not_flipped", "label": "移項沒有變號", "count": 3},
                          {"code": "mystery_err", "label": "沒見過的錯", "count": 1}], "replays": 2}]})
        self.out = Path(self.tmp.name) / "out"

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, obj):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(obj, ensure_ascii=False), "utf-8")

    def diagnose(self, *extra):
        code, out = run("run", self.root, "--out-dir", self.out, "--today", "2026-12-04", *extra)
        self.assertEqual(code, 0, out)
        return json.loads((self.out / "DIAGNOSIS.json").read_text("utf-8")), out

    def code_row(self, d, code, subject="數學"):
        return next(c for c in d["subjects"][subject]["codes"] if c["code"] == code)

    def test_weak_code_and_persistent_misconception(self):
        d, out = self.diagnose()
        a = self.code_row(d, "A-7-3")
        self.assertEqual(a["status"], "弱點")
        self.assertEqual((a["attempts"], a["correct"]), (4, 1))
        self.assertIn("sign_not_flipped", a["persistent_misconceptions"])
        self.assertEqual(a["practice_mistakes"], 3)  # 遊戲誤解靠批改紀錄的 unit 對回 A-7-3
        m = next(m for m in d["subjects"]["數學"]["misconceptions"] if m["code"] == "sign_not_flipped")
        self.assertTrue(m["persistent"])
        self.assertEqual(d["next_paper"]["focus_codes"][0], "A-7-3")
        self.assertEqual(sum(d["next_paper"]["counts"].values()), 10)

    def test_improved_code_is_not_weak(self):
        d, _ = self.diagnose()
        n = self.code_row(d, "N-7-9")
        self.assertEqual(n["trend"], "改善")
        self.assertEqual(n["status"], "待觀察")

    def test_review_items_excluded(self):
        d, _ = self.diagnose()
        self.assertEqual(d["subjects"]["數學"]["overall"]["needs_review"], 1)
        self.assertEqual(self.code_row(d, "D-7-1")["attempts"], 1)
        self.assertEqual(self.code_row(d, "D-7-1")["status"], "資料不足")

    def test_difficulty_weighting(self):
        d, _ = self.diagnose()
        # A-7-3 錯了易、中、易 → 3+2+3
        self.assertEqual(self.code_row(d, "A-7-3")["weighted_miss"], 8.0)

    def test_item_level_codes_and_difficulty_without_paper(self):
        # 錯題入口網站的試卷交卷：卷子不在同一個資料夾，代碼與難度寫在批改結果的每一題（2026-12-05）
        base = {"format": "homework-grader/grading", "version": 1, "mode": "mixed", "subject": "數學",
                "key_source": "answer-key", "graded_at": "2026-12-02T20:00:00+08:00"}
        a = dict(item("S1-1", "incorrect", "計算失誤"), codes=["F-9-1"], difficulty="易", mode="C")
        b = dict(item("S3-1-(1)", "incorrect", "觀念不清", score=1, mx=5), codes=["F-9-1"], difficulty="難", mode="D")
        self.write("2026-12-02/x__paper__p.grading.json", dict(base, items=[a, b], review={"status": "approved"}))
        d, _ = self.diagnose()
        # 沒有配分的看難度（易 3）；有配分的看失分比例（1/5 分 → 2 × 0.8）
        self.assertEqual(self.code_row(d, "F-9-1")["weighted_miss"], 4.6)

    def test_rejected_review_not_counted(self):
        base = {"format": "homework-grader/grading", "version": 1, "mode": "C", "subject": "數學",
                "key_source": "answer-key", "graded_at": "2026-12-02T20:00:00+08:00"}
        self.write("2026-12-02/y__paper__p.grading.json",
                   dict(base, items=[dict(item("S1-1", "incorrect", "計算失誤"), codes=["G-9-1"])], review={"status": "rejected"}))
        d, out = self.diagnose()
        self.assertFalse(any(c["code"] == "G-9-1" for c in d["subjects"]["數學"]["codes"]))
        self.assertTrue(any("不發還" in w for w in d.get("warnings", [])) or "不發還" in out)

    def test_practice_first_try_fields(self):
        d, out = self.diagnose()
        g = d["subjects"]["數學"]["practice"][0]
        self.assertEqual((g["first_try_items"], g["first_try_correct"], g["first_try_independent"]), (6, 5, 3))
        self.assertEqual(g["independent_rate"], 0.5)
        self.assertEqual(g["right_only_after_hint"], 2)
        self.assertIn("mystery_err", out)  # 對不到單元的誤解要警告，不亂猜

    def test_string_misconception_mapped_by_label(self):
        g = json.loads((self.root / "m2" / "GRADING.json").read_text("utf-8"))
        g["items"][0]["misconception"] = "移項沒有變號"
        (self.root / "m2" / "GRADING.json").write_text(json.dumps(g, ensure_ascii=False), "utf-8")
        d, out = self.diagnose()
        self.assertIn("是字串", out)
        self.assertIn("sign_not_flipped", self.code_row(d, "A-7-3")["persistent_misconceptions"])

    def test_small_subject_is_cautious(self):
        self.write("c1/paper.json", paper("國文", [("Ab-IV-1", "易"), ("Ab-IV-1", "中"), ("Ad-IV-1", "中")]))
        self.write("c1/GRADING.json", {"format": "homework-grader/grading", "version": 1, "mode": "C", "subject": "國文",
                                       "key_source": "answer-key", "graded_at": "2026-11-25T19:00:00+08:00",
                                       "items": [item(1, "incorrect", "條件漏看"), item(2, "incorrect", "題意誤解"), item(3, "correct")]})
        d, _ = self.diagnose()
        c = d["subjects"]["國文"]
        self.assertEqual(self.code_row(d, "Ab-IV-1", "國文")["status"], "待觀察")
        self.assertEqual(set(c["next_paper"]["counts"].values()), {2})
        self.assertTrue(any("不判弱點" in n for n in c["notes"]))

    def test_weighted_score_trend(self):
        d, _ = self.diagnose()
        t = d["subjects"]["數學"]["overall"]["trend"][0]
        self.assertEqual(t["weighted_score"], round(1 / 5 * 85 + 1 / 3 * 15, 1))

    def test_review_schedule_and_exam(self):
        d, _ = self.diagnose("--exam-date", "2026-12-20")
        r = self.code_row(d, "A-7-3")["review"]
        self.assertEqual(r["next"], "2026-12-02")
        self.assertTrue(r["overdue"])

    def test_no_names_and_check(self):
        d, _ = self.diagnose()
        self.assertNotIn("暱稱X", json.dumps(d, ensure_ascii=False))
        code, out = run("check", self.out / "DIAGNOSIS.json")
        self.assertEqual(code, 0, out)

    def test_unit_map(self):
        m = Path(self.tmp.name) / "map.json"
        m.write_text(json.dumps({"mystery_err": "A-7-3"}), "utf-8")
        d, out = self.diagnose("--unit-map", m)
        self.assertNotIn("mystery_err 對不到", out)
        self.assertEqual(self.code_row(d, "A-7-3")["practice_mistakes"], 4)

    def test_progress_table_rows(self):
        self.write("progress/學習紀錄總表.json", {"format": "mistake-workflow/progress-table", "version": 1,
                                                 "generated_at": "2026-12-02T08:00:00+08:00", "rows": [
            {"code": "S-8-8", "unit": "數學 八上 三角形", "case_count": 2, "last_wrong_date": "2026-11-30",
             "error_counts": {"條件漏看": 2}, "open_misconceptions": [], "next_review": "2026-12-07"}]})
        d, _ = self.diagnose()
        s = self.code_row(d, "S-8-8")
        self.assertEqual(s["cases"], 2)
        self.assertEqual(s["status"], "弱點")

    def test_blocked_when_many_reviews(self):
        items = [item(i, "unreadable", review=True) for i in range(1, 4)] + [item(4, "incorrect", "觀念不清"), item(5, "correct")]
        self.write("s1/GRADING.json", {"format": "homework-grader/grading", "version": 1, "mode": "A", "subject": "自然",
                                       "key_source": "answer-key", "graded_at": "2026-12-02T19:00:00+08:00", "items": items})
        d, out = self.diagnose()
        sci = d["subjects"]["自然"]
        self.assertTrue(sci["blocked"])
        self.assertEqual(sci["next_paper"]["focus_codes"], [])
        self.assertTrue(any("先請人覆核" in n for n in sci["notes"]))
        self.assertTrue(any("沒有學習內容代碼" in n for n in sci["notes"]))

    def test_trend_labels_and_review_slots(self):
        d, _ = self.diagnose("--exam-date", "2026-12-20")
        a = self.code_row(d, "A-7-3")
        self.assertNotEqual(a["trend"], "持平")
        r = a["review"]
        self.assertEqual([s["slot"] for s in r["slots"]], ["隔天", "一週後", "考前"])
        self.assertEqual(r["slots"][-1]["date"], "2026-12-20")
        md = (self.out / "學習診斷報告.md").read_text("utf-8")
        self.assertIn("考前 2026-12-20", md)

    def test_allocation_caps_one_code_at_half(self):
        d, _ = self.diagnose()
        counts = d["next_paper"]["counts"]
        self.assertLessEqual(max(counts.values()), 5)
        self.assertEqual(sum(counts.values()), 10)

    def test_unit_raw_shown(self):
        g = json.loads((self.root / "m1" / "GRADING.json").read_text("utf-8"))
        g["items"][2]["misconception"] = {"code": "new_err", "label": "新錯法", "unit": "待查", "source": "new"}
        (self.root / "m1" / "GRADING.json").write_text(json.dumps(g, ensure_ascii=False), "utf-8")
        d, out = self.diagnose()
        self.assertIn("unit 寫「待查」", out)
        md = (self.out / "學習診斷報告.md").read_text("utf-8")
        self.assertIn("對不到（unit 寫「待查」）", md)

    def test_practice_subject_inferred_from_misconception(self):
        g = json.loads((self.root / "practice" / "log.json").read_text("utf-8"))
        g["games"][0]["mistakes"] = [{"code": "heat_temp", "label": "熱量溫度混淆", "count": 2}]
        (self.root / "practice" / "log.json").write_text(json.dumps(g, ensure_ascii=False), "utf-8")
        self.write("s1/GRADING.json", {"format": "homework-grader/grading", "version": 1, "mode": "C", "subject": "自然",
                                       "key_source": "answer-key", "graded_at": "2026-12-02T19:00:00+08:00",
                                       "items": [item(1, "incorrect", "觀念不清", mis("heat_temp", "熱量溫度混淆", "Bb-IV-1"))]})
        d, _ = self.diagnose()
        self.assertEqual(len(d["subjects"]["自然"]["practice"]), 1)
        self.assertEqual(d["subjects"]["數學"]["practice"], [])

    def test_since_filter(self):
        d, _ = self.diagnose("--since", "2026-11-25")
        self.assertEqual(self.code_row(d, "A-7-3")["attempts"], 2)

def grading(subject, day, verdicts):
    return {"format": "homework-grader/grading", "version": 1, "mode": "C", "subject": subject, "key_source": "answer-key",
            "graded_at": f"{day}T20:00:00+08:00",
            "items": [item(i + 1, v, "觀念不清" if v == "incorrect" else None) for i, v in enumerate(verdicts)]}


def paper_items(subject, qs):
    return {"meta": {"subject": subject, "title": "t"}, "sections": [{"title": "選擇", "type": "choice", "questions": [
        dict({"num": i + 1, "difficulty": "中", "answer": "A", "options": ["1", "2", "3", "4"]}, **q) for i, q in enumerate(qs)]}]}


class UnitsTest(unittest.TestCase):
    """0.2.0：細項、只考學習表現的題目、主題合併。"""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "records"
        self.out = Path(self.tmp.name) / "out"

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, obj):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(obj, ensure_ascii=False), "utf-8")

    def run_diag(self, *extra):
        code, out = run("run", self.root, "--out-dir", self.out, "--today", "2026-12-04", *extra)
        self.assertEqual(code, 0, out)
        code2, out2 = run("check", self.out / "DIAGNOSIS.json")
        self.assertEqual(code2, 0, out2)
        return json.loads((self.out / "DIAGNOSIS.json").read_text("utf-8"))

    def test_subtopics_split_a_coarse_code(self):
        qs = [{"codes": ["Ad-IV-1"], "subtopic": "現在完成式"}] * 3 + [{"codes": ["Ad-IV-1"], "subtopic": "比較級"}] * 3
        for k, day in enumerate(("2026-11-20", "2026-12-01")):
            self.write(f"e{k}/paper.json", paper_items("英語", qs))
            self.write(f"e{k}/GRADING.json", grading("英語", day, ["incorrect"] * 3 + ["correct"] * 3))
        d = self.run_diag()
        rows = {(c["code"], c["subtopic"]): c for c in d["subjects"]["英語"]["codes"]}
        self.assertEqual(rows[("Ad-IV-1", "現在完成式")]["status"], "弱點")
        self.assertEqual(rows[("Ad-IV-1", "比較級")]["status"], "已掌握")
        np_ = d["next_paper"]
        self.assertEqual(np_["focus_codes"], ["Ad-IV-1"])
        self.assertEqual(np_["subtopics"], {"Ad-IV-1": ["現在完成式"]})
        md = (self.out / "學習診斷報告.md").read_text("utf-8")
        self.assertIn("Ad-IV-1｜現在完成式", md)

    def test_performance_only_items(self):
        qs = [{"codes": [], "perf": ["pe-IV-1"], "content_none": True}] * 3 + [{"codes": ["Eb-IV-8"]}] * 3
        for k, day in enumerate(("2026-11-20", "2026-12-01")):
            self.write(f"s{k}/paper.json", paper_items("自然", qs))
            self.write(f"s{k}/GRADING.json", grading("自然", day, ["incorrect"] * 3 + ["correct"] * 3))
        d = self.run_diag()
        x = d["subjects"]["自然"]
        pe = next(c for c in x["codes"] if c["code"] == "pe-IV-1")
        self.assertEqual((pe["kind"], pe["status"]), ("學習表現", "弱點"))
        self.assertFalse(any(c["code"] == "未標代碼" for c in x["codes"]))
        self.assertEqual(x["next_paper"]["focus_perf"], ["pe-IV-1"])
        self.assertNotIn("pe-IV-1", x["next_paper"]["focus_codes"])
        act = next(a for a in x["actions"] if a.get("code") == "pe-IV-1")
        self.assertIn("探究能力", act["how"])

    def test_theme_rescue_for_sparse_codes(self):
        # 地Ac 主題下五個代碼各考一次、錯四個：單一代碼都資料不足，主題整體是弱點
        codes = ["地Ac-IV-1", "地Ac-IV-2", "地Ac-IV-3", "地Ac-IV-4", "地Ac-IV-5", "公Ba-IV-1", "公Ba-IV-1", "公Ba-IV-1"]
        self.write("g/paper.json", paper_items("社會", [{"codes": [c]} for c in codes]))
        self.write("g/GRADING.json", grading("社會", "2026-12-01",
                                             ["incorrect"] * 4 + ["correct"] + ["correct"] * 3))
        d = self.run_diag()
        x = d["subjects"]["社會"]
        th = next(t for t in x["themes"] if t["code"] == "地Ac")
        self.assertEqual(th["status"], "弱點")
        self.assertEqual((th["attempts"], th["correct"]), (5, 1))
        rescued = [c for c in x["codes"] if c.get("via_theme")]
        self.assertEqual(sorted(c["code"] for c in rescued), ["地Ac-IV-1", "地Ac-IV-2", "地Ac-IV-3", "地Ac-IV-4"])
        self.assertTrue(all(c["status"] == "資料不足" for c in rescued))
        self.assertTrue(set(x["next_paper"]["focus_codes"]) <= {c["code"] for c in rescued})
        self.assertNotIn("地Ac-IV-5", x["next_paper"]["focus_codes"])  # 答對的不救

    def test_theme_counts_an_item_once(self):
        self.write("g/paper.json", paper_items("社會", [{"codes": ["地Ac-IV-1", "地Ac-IV-2"]}] * 8))
        self.write("g/GRADING.json", grading("社會", "2026-12-01", ["correct"] * 8))
        d = self.run_diag()
        th = next(t for t in d["subjects"]["社會"]["themes"] if t["code"] == "地Ac")
        self.assertEqual(th["attempts"], 8)

    def test_distractor_note_becomes_misconception_label(self):
        for k, day in enumerate(("2026-11-20", "2026-12-01")):
            self.write(f"n{k}/paper.json", paper_items("自然", [{"codes": ["Ab-IV-3"]}] * 8))
            g = grading("自然", day, ["incorrect"] + ["correct"] * 7)
            g["items"][0]["misconception"] = None
            g["items"][0]["distractor_note"] = "以為會浮的物體也能用排水法"
            self.write(f"n{k}/GRADING.json", g)
        d = self.run_diag()
        m = d["subjects"]["自然"]["misconceptions"][0]
        self.assertEqual(m["label"], "以為會浮的物體也能用排水法")
        self.assertTrue(m["persistent"])

    def test_check_rejects_bad_focus(self):
        self.write("g/paper.json", paper_items("社會", [{"codes": ["公Ba-IV-1"]}] * 8))
        self.write("g/GRADING.json", grading("社會", "2026-12-01", ["incorrect"] * 8))
        run("run", self.root, "--out-dir", self.out, "--today", "2026-12-04")
        d = json.loads((self.out / "DIAGNOSIS.json").read_text("utf-8"))
        d["subjects"]["社會"]["next_paper"]["focus_perf"] = ["公Ba-IV-1"]
        d["subjects"]["社會"]["next_paper"]["subtopics"] = {"地Aa-IV-1": ["x"]}
        bad = self.out / "bad.json"
        bad.write_text(json.dumps(d, ensure_ascii=False), "utf-8")
        code, out = run("check", bad)
        self.assertEqual(code, 1)
        self.assertIn("不是學習表現單位", out)
        self.assertIn("subtopics", out)



if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_LEARNING_DIAGNOSIS_SCRIPTS_TESTS_TEST_DIAGNOSE_PY_CFE30714F8

# learning-diagnosis/scripts/tests/test_practice_record.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/learning-diagnosis/scripts/tests/test_practice_record.py")"
cat > "{{SYNC_ROOT}}/skills/learning-diagnosis/scripts/tests/test_practice_record.py" <<'AGENT_LAZYPACK_LEARNING_DIAGNOSIS_SCRIPTS_TESTS_TEST_PRACTICE_RECORD_PY_6E61C7656A'
"""練習紀錄（自習頁、適性練習、答題卡）讀進診斷的測試；全部是假紀錄。

執行：python3 -m unittest discover -s scripts/tests（在技能資料夾）
"""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import diagnose  # noqa: E402


def run(*argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = diagnose.main([str(x) for x in argv])
    return code, buf.getvalue()


def row(i, code, ok, diff="中", **extra):
    v = {True: "correct", False: "incorrect", None: "unrated", "": "blank"}[ok]
    return {"id": str(i), "type": "choice", "codes": [code] if code else [], "perf": [], "subtopic": None, "content_none": False, "difficulty": diff,
            "ref": None, "verdict": v, "basis": "key", "flagged": False, "seconds": None, "error_category": None, "misconception": None, "retry": None, **extra}


def record(items, day="2026-12-20", attempt="a", paper="1", mode="paper", subject="數學", h="19", **extra):
    return {"format": "mock-exam-builder/practice-record", "version": 1, "attempt": (attempt * 24)[:24], "mode": mode,
            "paper": {"id": (paper * 32)[:32], "title": "練習卷" + paper}, "subject": subject, "started_at": f"{day}T{h}:00:00+08:00",
            "submitted_at": f"{day}T{h}:30:00+08:00", "exported_at": f"{day}T{h}:31:00+08:00", "elapsed_seconds": 1800, "time_limit_minutes": None,
            "items": items, **extra}


class PracticeRecordTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "records"
        self.out = Path(self.tmp.name) / "out"

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, obj):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(obj, ensure_ascii=False), "utf-8")

    def go(self, *extra, subject="數學"):
        code, text = run("run", self.root, "--out-dir", self.out, "--today", "2026-12-28", *extra)
        self.assertEqual(code, 0, text)
        code, chk = run("check", self.out / "DIAGNOSIS.json")
        self.assertEqual(code, 0, chk)
        d = json.loads((self.out / "DIAGNOSIS.json").read_text("utf-8"))
        return d, d["subjects"].get(subject), text, (self.out / "學習診斷報告.md").read_text("utf-8")

    def code(self, x, c):
        return next(r for r in x["codes"] if r["code"] == c)

    def test_wrong_answers_reach_the_next_paper(self):
        self.write("r.json", record([row(i, "A-7-3", False, error_category="計算失誤") for i in range(4)] + [row(i, "N-7-9", True) for i in range(4, 10)]))
        d, x, _, md = self.go()
        self.assertEqual(self.code(x, "A-7-3")["status"], "弱點")
        self.assertEqual(self.code(x, "N-7-9")["status"], "已掌握")
        self.assertEqual(d["next_paper"]["focus_codes"], ["A-7-3"])
        self.assertEqual(x["actions"][0]["skill"], "math-practice-kit")
        self.assertEqual(x["overall"]["by_kind"], {"練習": {"graded": 10, "correct": 6}})
        self.assertIn("練習卷1（自習）：答對 6/10", md)

    def test_same_round_counts_once_and_the_fuller_copy_wins(self):
        early = record([row(i, "A-7-3", None, basis="self") for i in range(8)])
        late = record([row(i, "A-7-3", False, basis="self") for i in range(8)], exported_at="2026-12-20T20:00:00+08:00")
        self.write("1.json", late)
        self.write("2.json", early)
        self.write("3.json", late)
        _, x, text, _ = self.go()
        self.assertEqual(x["overall"]["graded"], 8)
        self.assertIn("只算一次", text)
        self.write("4.json", {**late, "paper": {"id": "f" * 32, "title": "別份"}})
        self.assertIn("卻是不同卷子", self.go()[2])

    def test_same_question_twice_in_a_day_counts_the_first(self):
        self.write("1.json", record([row(i, "A-7-3", False) for i in range(8)], attempt="a"))
        again = record([row(i, "A-7-3", True) for i in range(8)], attempt="b")
        again["started_at"] = "2026-12-20T21:00:00+08:00"
        self.write("0.json", again)
        _, x, text, _ = self.go()
        self.assertEqual((x["overall"]["graded"], x["overall"]["correct"]), (8, 0))
        self.assertIn("同一天已經算過", text)
        self.write("2.json", record([row(i, "A-7-3", True) for i in range(8)], attempt="c", day="2026-12-27"))   # 隔週再做就是新證據
        _, x, _, _ = self.go()
        self.assertEqual(x["overall"]["graded"], 16)
        self.assertEqual(self.code(x, "A-7-3")["trend"], "改善")

    def test_bank_question_is_the_same_question_in_any_deck(self):
        self.write("1.json", record([row(1, "A-7-3", False, ref="bank:115-01")], attempt="a", paper="1"))
        self.write("2.json", record([row(5, "A-7-3", True, ref="bank:115-01")], attempt="b", paper="2"))
        self.assertEqual(self.go()[1]["overall"]["graded"], 1)

    def test_self_rated_and_unrated(self):
        self.write("r.json", record([row(i, "A-7-3", True, basis="self") for i in range(8)] + [row(8, "A-7-3", None, basis="self")]
                                    + [row(i, "N-7-9", True) for i in range(9, 13)]))
        _, x, _, _ = self.go()
        self.assertEqual((self.code(x, "A-7-3")["status"], self.code(x, "A-7-3")["self_rated"]), ("待觀察", 8))
        self.assertEqual(self.code(x, "N-7-9")["status"], "已掌握")
        self.assertEqual(x["overall"]["graded"], 12)
        self.assertEqual(x["overall"]["needs_review"], 0)
        self.assertTrue(any("還沒自己核對" in n for n in x["notes"]))
        self.assertTrue(any("自己核對的" in n for n in x["notes"]))

    def test_small_sample_makes_no_claim(self):
        self.write("r.json", record([row(i, "A-7-3", False) for i in range(5)]))
        _, x, _, _ = self.go()
        self.assertEqual(self.code(x, "A-7-3")["status"], "待觀察")
        self.assertEqual(x["next_paper"]["counts"], {"A-7-3": 2})

    def test_adaptive_rounds_stay_out_of_the_trend(self):
        self.write("1.json", record([row(i, "A-7-3", True, "易") for i in range(8)], day="2026-12-01"))
        self.write("2.json", record([row(i, "A-7-3", i % 2 == 0, "難", seconds=30) for i in range(8)], attempt="b", paper="2", mode="adaptive", day="2026-12-20"))
        _, x, _, md = self.go()
        self.assertEqual(self.code(x, "A-7-3")["trend"], "資料不足")      # 適性練習越做越難，不能說退步
        self.assertEqual(self.code(x, "A-7-3")["attempts"], 16)
        self.assertEqual([t["kind"] for t in x["overall"]["trend"]], ["練習"])
        self.assertIn("答對率不和考卷比", md)

    def test_retry_still_wrong_raises_priority(self):
        self.write("r.json", record([row(1, "A-7-3", False, retry="incorrect"), row(2, "N-7-9", False, retry="correct")] + [row(i, "D-7-1", True) for i in range(3, 10)]))
        _, x, _, md = self.go()
        self.assertGreater(self.code(x, "A-7-3")["priority"], self.code(x, "N-7-9")["priority"])
        self.assertIn("重練 2 題、對 1 題", md)

    def test_misconception_text_is_never_read(self):
        """文字說明可能帶出題目或正解：只認代碼與單元，中文名稱由批改紀錄補。"""
        self.write("r.json", record([row(1, "A-7-3", False, misconception={"label": "把 15 看成 12"}),
                                     row(2, "A-7-3", False, misconception={"code": "sign_not_flipped", "unit": "A-7-3", "label": "x 是 3"})]
                                    + [row(i, "A-7-3", True) for i in range(3, 9)]))
        out, x, text, md = self.go()
        self.assertEqual([(m["code"], m["label"], m["unit"]) for m in x["misconceptions"]], [("sign_not_flipped", None, "A-7-3")])
        for w in ("看成", "x 是 3"):
            self.assertNotIn(w, json.dumps(out, ensure_ascii=False) + md + text)

    def test_answer_sheet_takes_codes_from_the_paper_beside_it(self):
        paper = {"meta": {"subject": "自然"}, "sections": [
            {"type": "choice", "questions": [{"num": i, "codes": ["Ba-IV-1"], "difficulty": "易"} for i in range(1, 9)]},
            {"type": "essay", "questions": [{"num": 1, "codes": ["Bb-IV-2"], "difficulty": "難"}]}]}
        self.write("s/paper.json", paper)
        self.write("s/r.json", record([row(i, None, False, None) for i in range(1, 9)] + [row(9, None, False, None, basis="self", type="essay")], mode="sheet", subject=None))
        _, x, _, _ = self.go(subject="自然")
        self.assertEqual((self.code(x, "Ba-IV-1")["weighted_miss"], self.code(x, "Bb-IV-2")["attempts"]), (24, 1))

    def test_answer_sheet_matches_exported_official_numbers(self):
        """題庫匯出會依題型重排、又有同號的非選（英文第 1、2 題與翻譯 N1、N2、作文 W1）：認原卷題號，不能照順序對。"""
        q = lambda i, c: {"num": 0, "codes": [c], "difficulty": "中", "source": f"bank:115-{i}", "orig_num": int(i.strip("NW"))}  # noqa: E731
        self.write("s/paper.json", {"meta": {"subject": "自然"}, "sections": [
            {"type": "choice", "questions": [q(f"{n:02d}", "Ba-V-1") for n in (1, 3, 5, 7)]}, {"type": "multi", "questions": [q(f"{n:02d}", "Cc-V-3") for n in (2, 4, 6, 8)]},
            {"type": "essay", "questions": [q("N1", "Dd-V-1"), q("N2", "Dd-V-1"), q("W1", "Ee-V-1")]}]})
        for size, day in ((8, "2026-12-01"), (11, "2026-12-02"), (12, "2026-12-03")):
            with self.subTest(size=size):
                self.write("s/r.json", record([row(i, None, i % 2 == 0, None) for i in range(1, size + 1)], mode="sheet", subject="自然", day=day))
                _, x, _, _ = self.go(subject="自然")
                self.assertEqual((self.code(x, "Ba-V-1")["correct"], self.code(x, "Cc-V-3")["correct"]), (0, 4))
                if size > 8:
                    self.assertEqual((self.code(x, "Dd-V-1")["attempts"], self.code(x, "Dd-V-1")["correct"], self.code(x, "Ee-V-1")["correct"]), (2, 1, 0))

    def test_sheet_never_borrows_codes_from_another_paper(self):
        paper = {"meta": {"subject": "數學", "title": "期末 卷"}, "sections": [{"type": "choice", "questions": [{"num": i, "codes": ["A-7-3"], "difficulty": "易"} for i in range(1, 9)]}]}
        sheet = lambda ok, a, **k: record([row(i, None, ok, None) for i in range(1, 9)], mode="sheet", attempt=a, **k)  # noqa: E731
        self.write("s/paper.json", paper)
        self.write("s/en.json", sheet(False, "a", subject="英語"))
        _, x, text, _ = self.go(subject="英語")                      # 科目不同
        self.assertEqual(x["next_paper"]["focus_codes"], [])
        self.assertIn("答題卡是英語", text)
        (self.root / "s/en.json").unlink()
        mine, other = sheet(True, "b", paper="2"), sheet(False, "c", paper="3")
        self.write("s/mine.json", mine)
        self.write("s/other.json", other)
        _, x, text, _ = self.go()                                    # 兩張不同的卡，名稱都和卷名不同：都不套
        self.assertEqual([c["code"] for c in x["codes"]], ["未標代碼"])
        self.assertIn("2 張不同的答題卡", text)
        mine["paper"]["title"] = "期末卷"
        self.write("s/mine.json", mine)
        _, x, text, _ = self.go()                                    # 指明了哪一張
        self.assertEqual((self.code(x, "A-7-3")["correct"], self.code(x, "未標代碼")["attempts"]), (8, 8))

    def test_same_blank_card_used_for_two_papers_in_a_day(self):
        for k, (code, ok) in enumerate((("A-7-3", True), ("N-8-1", False))):
            self.write(f"s{k}/paper.json", {"meta": {"subject": "數學"}, "sections": [{"type": "choice", "questions": [{"num": i, "codes": [code], "difficulty": "易"} for i in range(1, 9)]}]})
            self.write(f"s{k}/r.json", record([row(i, None, ok, None) for i in range(1, 9)], mode="sheet", attempt="ab"[k]))
        _, x, text, _ = self.go()
        self.assertEqual((self.code(x, "A-7-3")["attempts"], self.code(x, "N-8-1")["attempts"]), (8, 8))
        self.assertNotIn("已經算過", text)
        self.write("s0/again.json", record([row(i, None, False, None) for i in range(1, 9)], mode="sheet", attempt="d", h="21"))   # 同一份卷當天再做：仍只算第一次
        self.assertEqual(self.code(self.go()[1], "A-7-3")["correct"], 8)

    def test_grading_and_sheet_of_the_same_paper_count_once(self):
        self.write("s/paper.json", {"meta": {"subject": "數學"}, "sections": [{"type": "choice", "questions": [{"num": i, "codes": ["A-7-3"], "difficulty": "易"} for i in range(1, 9)]}]})
        self.write("s/GRADING.json", {"format": "homework-grader/grading", "version": 1, "subject": "數學", "graded_at": "2026-12-20T20:00:00+08:00",
                                      "items": [{"id": str(i), "verdict": "incorrect"} for i in range(1, 9)]})
        self.write("s/r.json", record([row(i, None, False, None) for i in range(1, 9)], mode="sheet"))
        _, x, text, _ = self.go()
        self.assertEqual(x["overall"]["graded"], 8)
        self.assertIn("另有批改結果", text)
        self.write("s/r.json", record([row(i, None, True, None) for i in range(1, 9)], mode="sheet", day="2026-12-27"))            # 隔週再做照算
        self.assertEqual(self.go()[1]["overall"]["graded"], 16)

    def exam(self, folder="s", verdict="incorrect", **extra):
        paper = {"meta": {"subject": "數學", "title": "段考卷"}, "sections": [{"type": "choice", "questions": [
            {"num": i, "stem": f"第 {i} 題的題目", "options": ["1", "2"], "codes": ["A-7-3"], "difficulty": "易"} for i in range(1, 9)]}]}
        self.write(f"{folder}/paper.json", paper)
        self.write(f"{folder}/GRADING.json", {"format": "homework-grader/grading", "version": 1, "subject": "數學", "graded_at": "2026-12-20T20:00:00+08:00",
                                              "items": [{"id": str(i), "verdict": verdict, **extra} for i in range(1, 9)]})
        return [diagnose.question_key(paper, paper["sections"][0], q) for q in paper["sections"][0]["questions"]]

    def test_exam_sheet_and_page_of_one_paper_count_once_a_day(self):
        refs = self.exam()
        page = lambda ok, **k: record([row(i, "A-7-3", ok, ref=refs[i - 1]) for i in range(1, 9)], paper="7", **k)  # noqa: E731
        self.write("downloads/page.json", page(True))                                        # 自習頁的紀錄不在卷子旁邊
        _, x, text, _ = self.go()
        self.assertEqual((x["overall"]["graded"], x["overall"]["correct"]), (8, 0), text)     # 以考試那次為準
        self.write("downloads/page.json", page(True, h="08"))                                # 先練再考也一樣
        self.assertEqual(self.go()[1]["overall"]["correct"], 0)
        (self.root / "s/GRADING.json").unlink()
        self.write("s/sheet.json", record([row(i, None, False, None) for i in range(1, 9)], mode="sheet", attempt="b", h="21"))
        _, x, _, _ = self.go()                                                               # 自習頁和答題卡：算先做的
        self.assertEqual((x["overall"]["graded"], x["overall"]["correct"]), (8, 8))
        self.write("downloads/page.json", page(True, day="2026-12-27"))
        self.assertEqual(self.go()[1]["overall"]["graded"], 16)                              # 隔天以後照算

    DOUBT = "可能重複計入"

    def test_old_records_without_ref_find_their_paper(self):
        self.exam()
        old = lambda **k: record([row(i, "A-7-3", True) for i in range(1, 9)], paper="7", **k)  # noqa: E731
        rec = old()
        rec["paper"]["title"] = "段考 卷"
        for place in ("s/old.json", "downloads/old.json"):                                   # 放在卷子旁邊，或在別的資料夾但只有一份卷像
            self.write(place, rec)
            _, x, text, _ = self.go()
            self.assertEqual((x["overall"]["graded"], x["overall"]["correct"]), (8, 0), text)
            self.assertNotIn("重複計入", text)
            (self.root / place).unlink()
        for name, change in {"卷名": lambda r: r["paper"].update(title="別的卷"), "題數": lambda r: r["items"].pop(), "題號": lambda r: r["items"][0].update(id="99")}.items():
            bad = json.loads(json.dumps(rec))
            change(bad)
            self.write("s/old.json", bad)
            _, x, text, _ = self.go()
            self.assertGreater(x["overall"]["graded"], 8, name)
            self.assertRegex(text, r"old\.json：這份舊紀錄可能和考試重複計入.*對不上.*「s」（考試批改結果，8 題）", name)
        self.write("s/old.json", {**rec, "submitted_at": "2026-12-21T19:30:00+08:00", "paper": {**rec["paper"], "title": "別的卷"}})
        self.assertNotIn("重複計入", self.go()[2])                                           # 不同天就沒有重複的問題
        part = json.loads(json.dumps(rec))                                                   # 適性練習只練一部分題
        part.update(mode="adaptive", items=part["items"][:3])
        self.write("s/old.json", part)
        self.assertEqual(self.go()[1]["overall"]["graded"], 8)

    def test_old_record_without_any_paper_is_never_silent(self):
        self.exam()
        (self.root / "s/paper.json").unlink()
        self.write("old.json", record([row(i, "A-7-3", True) for i in range(1, 9)], paper="7"))
        g = json.loads((self.root / "s/GRADING.json").read_text("utf-8"))
        for codes, warned in ((["A-7-3"], True), (["D-7-1"], False)):                        # 代碼完全不同：看得出不是同一份
            self.write("s/GRADING.json", {**g, "items": [{**i, "codes": codes} for i in g["items"]]})
            _, _, text, _ = self.go()
            self.assertEqual("這份舊紀錄可能和考試重複計入" in text, warned, text)
        self.assertNotIn(self.DOUBT, text)

    def test_two_papers_that_look_alike_are_not_guessed(self):
        self.exam("s")
        self.exam("t")
        p = json.loads((self.root / "t/paper.json").read_text("utf-8"))
        p["sections"][0]["questions"][0]["stem"] = "改過的題目"
        self.write("t/paper.json", p)
        rec = record([row(i, "A-7-3", True) for i in range(1, 9)], paper="7")
        rec["paper"]["title"] = "段考卷"
        self.write("downloads/old.json", rec)
        self.assertIn("這份舊紀錄可能和考試重複計入", self.go()[2])

    def test_paper_with_only_numbers_and_codes_says_so(self):
        refs = self.exam()
        p = json.loads((self.root / "s/paper.json").read_text("utf-8"))
        p["sections"][0]["questions"] = [{k: q[k] for k in ("num", "codes", "difficulty")} for q in p["sections"][0]["questions"]]
        self.write("s/paper.json", p)
        self.write("page.json", record([row(i, "A-7-3", True, ref=refs[i - 1]) for i in range(1, 9)]))
        _, x, text, _ = self.go()
        self.assertEqual(x["overall"]["graded"], 16)
        self.assertRegex(text, "「s」的 paper.json 只登了題號與代碼、沒有題目內容，分不出和 2026-12-20 的「練習卷1（自習・aaaaaa）」（練習，8 題）是不是同一份卷.*" + self.DOUBT + ".*換成有題目的 paper.json")
        (self.root / "page.json").unlink()
        self.write("s/r.json", record([row(i, None, True, None) for i in range(1, 9)], mode="sheet"))   # 答題卡和批改在同一個資料夾：認得出來
        _, x, text, _ = self.go()
        self.assertEqual(x["overall"]["graded"], 8)
        self.assertNotIn(self.DOUBT, text)

    def test_exam_or_sheet_without_a_paper_says_so(self):
        refs = self.exam()
        (self.root / "s/paper.json").unlink()
        self.write("page.json", record([row(i, "A-7-3", True, ref=refs[i - 1]) for i in range(1, 9)]))
        self.assertRegex(self.go()[2], "「s」的批改結果旁邊沒有 paper.json.*" + self.DOUBT)
        self.exam()
        (self.root / "page.json").unlink()
        self.write("downloads/card.json", record([row(i, None, True, None) for i in range(1, 9)], mode="sheet"))
        text = self.go()[2]
        self.assertRegex(text, "card.json：答題卡旁邊沒有它的 paper.json.*" + self.DOUBT)
        self.assertEqual(text.count(self.DOUBT), 1)                                          # 同一對只講一次
        (self.root / "downloads/card.json").unlink()
        self.assertNotIn(self.DOUBT, self.go()[2])                                           # 只有考試：沒有可以重複的

    def test_ungraded_exam_items_do_not_block_practice(self):
        for extra in ({"verdict": "unreadable"}, {"verdict": "correct", "needs_review": True}):
            refs = self.exam(**extra)
            self.write("r.json", record([row(i, "A-7-3", True, ref=refs[i - 1]) for i in range(1, 9)]))
            self.assertEqual(self.code(self.go()[1], "A-7-3")["correct"], 8, extra)
        self.exam()                                                                          # 讀到一半壞掉的批改檔整份不算，也不能擋
        g = json.loads((self.root / "s/GRADING.json").read_text("utf-8"))
        self.write("s/GRADING.json", {**g, "items": g["items"] + ["壞掉"]})
        _, x, text, _ = self.go()
        self.assertEqual(self.code(x, "A-7-3")["correct"], 8, text)

    def test_same_question_twice_in_one_record(self):
        self.write("r.json", record([row(i, "A-7-3", True, ref="bank:115-01") for i in range(3)] + [row(9, "A-7-3", True)]))
        self.assertEqual(self.go()[1]["overall"]["graded"], 2)

    def test_odd_numbers_in_the_mistake_log(self):
        self.write("log.json", {"format": diagnose.MISTAKE_LOG, "version": 1, "exportedAt": "2026-12-20T20:00:00+08:00", "games": [
            {"game": "g", "title": "遊戲", "attempts": "9", "correct": None, "firstTry": {"items": "9", "correct": ["x"], "independent": {}}, "mistakes": []}]})
        self.write("r.json", record([row(i, "A-7-3", True) for i in range(8)]))
        self.assertEqual(self.go()[1]["overall"]["graded"], 8)
        g = json.loads((self.root / "log.json").read_text("utf-8"))
        g["games"][0]["firstTry"] = {"items": "6", "correct": 5, "independent": 3}
        self.write("log.json", g)
        self.assertEqual(self.go()[1]["overall"]["graded"], 8)

    def test_last_result_follows_the_order_of_practice(self):
        self.write("a.json", record([row(i, "A-7-3", i < 8) for i in range(9)], mode="adaptive"))
        self.assertEqual(self.code(self.go()[1], "A-7-3")["status"], "待觀察")      # 8 對之後最後一題錯：不能說已掌握
        self.write("a.json", record([row(i, "A-7-3", i > 0) for i in range(9)], mode="adaptive"))
        self.assertEqual(self.code(self.go()[1], "A-7-3")["status"], "已掌握")
        self.write("a.json", record([row(i, "A-7-3", True) for i in range(9)]))
        self.write("b.json", record([row(1, "A-7-3", False)], attempt="b", paper="2", h="21"))    # 同一天晚一點另一份錯了
        self.assertEqual(self.code(self.go()[1], "A-7-3")["status"], "待觀察")

    def test_answer_sheet_without_codes_says_so(self):
        self.write("s/r.json", record([row(i, None, False, None) for i in range(1, 9)], mode="sheet"))
        _, x, _, _ = self.go()
        self.assertEqual(x["next_paper"]["focus_codes"], [])
        self.assertTrue(any("沒有學習內容代碼" in n for n in x["notes"]))

    def test_damaged_records_are_skipped_with_a_reason(self):
        good = record([row(i, "A-7-3", True) for i in range(8)])
        self.write("good.json", good)
        one = lambda **k: ("items", [row(1, "A-7-3", True, **k)])  # noqa: E731
        bad = [("version", 2), ("attempt", "x"), ("mode", "班級"), ("mode", ["paper"]), ("paper", None), ("submitted_at", ""), ("submitted_at", "2026-02-30T10:00:00+08:00"),
               ("items", []), ("items", [row(1, "A-7-3", True)] * 2), one(seconds=-1), one(seconds="9"), one(basis="猜"), one(codes="A-7-3"), one(codes=[["A-7-3"]]),
               one(error_category="笨"), one(error_category=["計算失誤"]), one(misconception="x"), one(misconception={"code": ["x"]}), one(misconception={"unit": ["A-7-3"]}),
               one(ref=["bank:1"]), one(subtopic={"a": 1}), one(difficulty=["易"]), ("items", "x")]
        for i, (k, v) in enumerate(bad):
            self.write(f"bad{i}.json", {**good, "attempt": f"{i:024x}", k: v})
        _, x, text, _ = self.go()
        self.assertEqual(x["overall"]["graded"], 8)
        self.assertEqual(text.count("整份不算"), len(bad))

    def test_odd_numbers_do_not_stop_the_run(self):
        self.write("a.json", record([row(i, "A-7-3", True, seconds=90000) for i in range(8)], elapsed_seconds=float("nan")))      # 開著一整天、NaN
        self.write("b.json", record([row(i, "N-7-9", True) for i in range(8)], attempt="b", paper="2", elapsed_seconds=99999999))
        _, x, _, md = self.go()
        self.assertEqual((x["overall"]["graded"], [s["elapsed_seconds"] for s in x["self_study"]]), (16, [None, None]))
        self.assertNotIn("用時", md)

    def test_unreadable_files_are_reported_and_bom_is_read(self):
        text = json.dumps(record([row(i, "A-7-3", True) for i in range(8)]), ensure_ascii=False)
        self.write("x.json", {})
        (self.root / "bom.json").write_bytes(b"\xef\xbb\xbf" + text.encode("utf-8"))
        (self.root / "練習紀錄-截斷.json").write_text(text[:300], "utf-8")
        (self.root / "big5.json").write_bytes('{"a": "練習"}'.encode("big5"))
        _, x, out, _ = self.go()
        self.assertEqual(x["overall"]["graded"], 8)
        self.assertIn("練習紀錄-截斷.json：讀不懂", out)
        self.assertIn("big5.json：讀不懂", out)

    def test_hand_edited_grading_does_not_stop_the_run(self):
        base = {"format": "homework-grader/grading", "version": 1, "subject": "數學", "graded_at": "2026-12-01T20:00:00+08:00"}
        self.write("good.json", record([row(i, "A-7-3", True) for i in range(8)]))
        self.write("a/GRADING.json", {**base, "items": [{"id": "1", "verdict": "incorrect", "codes": ["N-7-9"], "error_category": ["x"], "difficulty": ["易"],
                                                         "misconception": {"code": ["a"], "label": {"b": 1}, "unit": ["c"]}, "score": "3", "max": float("nan")}]})
        self.write("b/GRADING.json", {**base, "items": ["不是物件"]})
        self.write("c/GRADING.json", {**base, "graded_at": "2026-02-30", "items": [{"id": "1", "verdict": "correct", "codes": ["N-7-9"]}]})
        self.write("log.json", {"format": "math-practice-kit/mistake-log", "version": 1, "range": {"to": "2026-13-01"}, "games": [{"mistakes": ["x"]}]})
        self.write("t.json", {"format": "mistake-workflow/progress-table", "rows": [{"unit": "數學", "code": "D-7-1", "case_count": "2", "last_wrong_date": "2026-02-31"}]})
        _, x, text, _ = self.go()
        self.assertEqual(x["overall"]["graded"], 10)
        self.assertIn("b/GRADING.json：格式不對，整份不算", text)
        self.assertIn("log.json：格式不對，整份不算", text)

    def test_unexpected_personal_fields_never_pass_through(self):
        d = record([row(i, "A-7-3", False, stem="題目原文", answer="C") for i in range(8)], name="王小明")
        self.write("r.json", d)
        out, _, text, md = self.go()
        for w in ("王小明", "題目原文"):
            self.assertNotIn(w, json.dumps(out, ensure_ascii=False) + md)
        self.assertIn("不該有的欄位", text)

    def test_mixes_with_exam_grading_and_english_alias(self):
        self.write("e/paper.json", {"meta": {"subject": "英文"}, "sections": [{"type": "choice", "questions": [{"num": i, "codes": ["Ac-V-3"], "difficulty": "中"} for i in range(1, 5)]}]})
        self.write("e/GRADING.json", {"format": "homework-grader/grading", "version": 1, "subject": "英文", "graded_at": "2026-12-01T20:00:00+08:00",
                                      "items": [{"id": str(i), "verdict": "incorrect", "error_category": "觀念不清"} for i in range(1, 5)]})
        self.write("r.json", record([row(i, "Ac-V-3", True) for i in range(1, 9)], subject="英語"))
        d, x, _, _ = self.go(subject="英語")
        self.assertEqual(list(d["subjects"]), ["英語"])
        self.assertEqual(x["overall"]["by_kind"], {"考卷": {"graded": 4, "correct": 0}, "練習": {"graded": 8, "correct": 8}})
        self.assertEqual([t["kind"] for t in x["overall"]["trend"]], ["考卷", "練習"])
        self.assertEqual(len(self.go("--subject", "英文", subject="英語")[1]["codes"]), 1)

    def test_since(self):
        self.write("1.json", record([row(i, "A-7-3", False) for i in range(8)], day="2026-11-01"))
        self.write("2.json", record([row(i, "A-7-3", True) for i in range(8)], attempt="b", day="2026-12-20"))
        self.assertEqual(self.go("--since", "2026-12-01")[1]["overall"]["correct"], 8)
        self.assertEqual(self.go("--since", "2026-12-01")[1]["overall"]["graded"], 8)


class PaperIndexTest(unittest.TestCase):
    def test_continuous_numbers_of_every_type(self):
        """學測整卷連號：多選、選填、混合題的批改結果直接寫題號，也要對得回代碼（0.4.0 以前只有單選對得到）。"""
        paper = {"sections": [{"type": "choice", "questions": [{"num": 1, "codes": ["a"]}]}, {"type": "multi", "questions": [{"num": 7, "codes": ["b"]}]},
                              {"type": "fill", "questions": [{"num": 13, "codes": ["c"]}]}, {"type": "mixed", "questions": [{"num": 18, "codes": ["d"], "slot": "S4-1"}]}]}
        idx = diagnose.paper_index(paper)
        self.assertEqual([idx[diagnose.item_key(k)]["codes"][0] for k in ("01", "7", "13", "18", "S4-1", "多選7", "選填 13")], list("abcdbc"[:3]) + ["d", "d", "b", "c"])

    def test_papers_without_essays_keep_the_old_lookup(self):
        paper = {"sections": [{"type": t, "questions": [{"num": 1, "codes": [t]}]} for t in ("multi", "choice", "fill")]}
        self.assertEqual(diagnose.paper_index(paper)["E1"]["codes"], ["fill"])
        paper["sections"].insert(0, {"type": "essay", "questions": [{"num": 1, "codes": ["essay"]}]})
        self.assertEqual(diagnose.paper_index(paper)["E1"]["codes"], ["essay"])

    def test_restarting_numbers_stay_apart(self):
        paper = {"sections": [{"type": "choice", "questions": [{"num": 1, "codes": ["a"]}]}, {"type": "fill", "questions": [{"num": 1, "codes": ["b"]}]},
                              {"type": "essay", "questions": [{"num": 1, "codes": ["c"]}]}]}
        idx = diagnose.paper_index(paper)
        self.assertEqual([idx[diagnose.item_key(k)]["codes"][0] for k in ("1", "填充1", "非選1", "E1")], ["a", "b", "c", "c"])


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_LEARNING_DIAGNOSIS_SCRIPTS_TESTS_TEST_PRACTICE_RECORD_PY_6E61C7656A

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
  printf '%s\n' "learning-diagnosis：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "learning-diagnosis：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "learning-diagnosis：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "learning-diagnosis：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/learning-diagnosis/SKILL.md" && echo "learning-diagnosis installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
