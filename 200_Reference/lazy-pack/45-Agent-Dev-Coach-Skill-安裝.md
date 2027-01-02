# 45-Agent Dev Coach Skill 安裝

> 2026-08-26 建立、2027-01-02 更新。來源為第三方 `agent-dev-coach` 套件，其五關骨架來自
> Matt Pocock 公開的 `mattpocock/skills` 開發流程（grill → spec → tickets → implement → review）。
> 本 Item 改寫為 Codex／Claude／AntiGravity 三 Agent 共用版本，加上教練話術、HC 標籤與同意閘門，
> 並修掉原版在學員專案內無法解析腳本路徑的問題。**底層方法不是原創，教學封裝才是**——
> 這也是它與 Item 40 同源卻不重複的原因。

## 這個 Item 解決什麼

「我想做一個 agent」到「真的有一個能跑的 agent」之間，多數人卡在三個地方：需求還沒想清楚就開始寫、
規格寫得無法驗收、任務切成水平層次導致做完什麼都 demo 不了。

本 Item 安裝 `agent-dev-coach`，把這段路變成五個有出口交付物的關卡，並以教練身分帶著走：

1. **需求拷問** → `grill-log.md`：一次一題，每題附建議答案與理由，走完最低決策覆蓋清單
2. **規格書** → `spec.json` ＋ `agent-specification.html`：成功標準必須可驗證，禁用模糊詞
3. **切票** → `tickets/NN-slug.md`：tracer bullet 垂直切片，每張票宣告 `Blocked by`
4. **TDD 實作** → 綠燈票＋commit：在工具邊界與 prompt-vs-code 邊界上先寫失敗測試
5. **雙軸審查** → `review-report.md`：Standards 軸與 Spec 軸分開審、分開報，不跨軸重排序

另附**隨時可用的 PRD 打包**（不是第六關）：把已產生的內容整理成一份別人能接手的需求文件，
缺的填 `[待補充]` 並列缺口清單，不捏造。

教練語言以密涅瓦思考習慣（HC）為骨架，每則回覆最多帶 2–3 個標籤，只用各關 reference 列出的標籤。

## 這個 Item 不解決什麼

| 需求 | 用哪個 |
| :-- | :-- |
| 做的不是 agent（網站、報表、腳本、內容） | 該領域自己的 Item，五關的題目會問錯方向 |
| 已有明確規格，只想把 code 寫完 | 直接派實作任務；本 Item 的價值在想清楚與教學迴圈 |
| 只想要一份文件、不想被帶流程 | 直接用本 skill 的 PRD 打包，或走一般規格 skill |
| 學使用者自己的長期寫作語氣 | Item 44 `personal-style-loop` |
| 使用者自己的日常工程流程（非教學情境） | Item 40 Engineering Methods Skill Suite |

**與 Item 40 的邊界**：Item 40 是使用者自己做事的工具箱（`grilling`、`to-spec`、`to-tickets`、
`implement`、`code-review` 各自獨立呼叫）；本 Item 是**帶人**的單一連續流程，多了教練話術、
HC 標籤、`.agent-flow/` 狀態機與「每關必須明確徵得同意才能前進」的閘門。同一批底層方法，
兩種使用情境，不互相取代。

## 前置條件

- 已完成 README 設定表，知道 `{{SYNC_ROOT}}` 位置。
- 本機有 Python 3（Stage 2 的 renderer 與 validator 需要）。
- 選配：`pip install jsonschema`。沒裝也會驗完整 schema：validator 改用內建檢查，缺欄位、型別錯、
  多出不認得的欄位都會擋下；日後 schema 用到內建檢查看不懂的規則時會報 FAIL，不會略過。

## 三 Agent 共用契約

- **共用步驟**：五關的教練邏輯、`.agent-flow/` 產物格式、票的模板、兩軸審查的獨立性要求，
  三個 Agent 完全相同。

| 項目 | Codex adapter | Claude adapter | AntiGravity adapter |
| :-- | :-- | :-- | :-- |
| 安裝入口 | `~/.codex/skills/agent-dev-coach` | `~/.claude/skills/agent-dev-coach` | `~/.gemini/config/skills/agent-dev-coach` |
| 顯式呼叫 | `$agent-dev-coach` | `$agent-dev-coach` 或 `/agent-dev-coach` | `$agent-dev-coach` |
| 第 5 關雙軸審查 | `spawn_agent` 平行派兩個唯讀子代理，不帶入對話 | `Agent` 工具平行派兩個子代理 | `invoke_subagent` 平行派兩個子代理；當前版本沒有就走 Fallback |
| UI 中繼資料 | 讀 `agents/openai.yaml` | 讀 `SKILL.md` frontmatter | 讀 `SKILL.md` frontmatter |

- **Fallback**：任一 Agent 當下沒有平行子代理時改依序跑，但兩軸獨立性不能犧牲——
  先完整跑完一軸並寫下結論，再開始另一軸，不得讓前一軸影響後一軸。要的是互不汙染，不是平行本身。
- **驗證**：三個 Agent 同一份契約——renderer 退出碼 0、validator 印出 `PASS 所有檢查通過`、
  `review-report.md` 兩節分列且無跨軸合併排名。

## 安裝

複製文末「內建 Skill 完整安裝內容」的整段腳本執行。安裝前先依 README 設定 `{{SYNC_ROOT}}`；
package 只寫入共用主版本，Item 16 與 chezmoi 負責建立三個 Agent 的原生入口。

**Claude 有兩種安裝面，別裝錯邊**（這一項最常卡住第一次安裝的人）：

| 你用的是 | 怎麼裝 |
| :-- | :-- |
| Claude Code（終端機） | 就是上面這條路：檔案系統 `~/.claude/skills/agent-dev-coach` |
| Claude 桌面版／網頁版（含 Cowork） | 到 claude.ai → 左下角你的名字 → Customize → Skills → ＋ → Create skill → Upload a skill，上傳 skill 資料夾打包成的 zip（不用解壓縮） |

桌面版與網頁版讀的是**你 claude.ai 帳號裡的技能**，不會去讀你電腦上的 `~/.claude/skills/`——
放進去也不會生效。Codex 與 AntiGravity 沒有這個分岔，都走檔案系統入口。

## 安裝後預檢

```bash
test -f "{{SYNC_ROOT}}/skills/agent-dev-coach/SKILL.md" && echo "SKILL.md OK"
test -f "{{SYNC_ROOT}}/skills/agent-dev-coach/references/spec.schema.json" && echo "schema OK"
test -f "{{SYNC_ROOT}}/skills/agent-dev-coach/assets/agent_spec_template.html" && echo "template OK"
python3 "{{SYNC_ROOT}}/skills/agent-dev-coach/scripts/validate_agent_spec.py" --help >/dev/null && echo "validator OK"
```

三個 Agent 都要能解析到同一份主版本；解析不到時看 Item 16，不要另外複製一份。

## 腳本路徑：本 Item 相對原版的關鍵修正

原版 `SKILL.md` 寫的是相對路徑：

```bash
python3 scripts/render_agent_spec.py --template assets/agent_spec_template.html ...
```

**這在真實使用情境一定失敗。** 教練的工作目錄是學員的專案，腳本卻在 skill 套件裡，
兩者不同層，`scripts/…` 會解析到學員專案底下的不存在路徑。本 Item 已修成兩層防護：

1. 兩支腳本改為**自我定位**：`--template` 與 `--schema` 預設相對腳本自身解析到 skill 套件內，
   正常情況完全不必傳這兩個參數。
2. `SKILL.md` 改為先解析 skill root 再用絕對路徑呼叫：

```bash
ADC="$(ls -d "$HOME"/.claude/skills/agent-dev-coach \
             "$HOME"/.codex/skills/agent-dev-coach \
             "$HOME"/.gemini/config/skills/agent-dev-coach \
             ./000_Agent/skills/agent-dev-coach 2>/dev/null | head -1)"

python3 "$ADC/scripts/render_agent_spec.py" \
  --input .agent-flow/spec.json --output-dir .agent-flow

python3 "$ADC/scripts/validate_agent_spec.py" \
  .agent-flow/agent-specification.html --spec .agent-flow/spec.json
```

同一段 `ls -d` 在三個 Agent 都成立，因為它把三個原生入口都列進候選，取第一個存在的。
`$ADC` 解析為空代表沒裝在預期位置，此時應請學員回報實際路徑，不要猜路徑硬跑。

找不到 `python3` 就改用 `python` 重跑同一行（Windows 常見）；兩者都失敗才是真的要裝 Python 3。

## 狀態檔：`.agent-flow/`

所有進度存在**學員專案**的 `.agent-flow/`，不是 skill 套件裡：

| 檔案 | 產出關卡 |
| :-- | :-- |
| `state.json` | 全程；目前關卡與交付物清單 |
| `grill-log.md` | 第 1 關 |
| `spec.json`＋`agent-specification.html`＋`manifest.json` | 第 2 關 |
| `tickets/NN-slug.md` | 第 3 關 |
| `review-report.md` | 第 5 關 |
| `PRD-<slug>.md` | PRD 打包（隨時） |

一律用相對路徑；建議學員把 `.agent-flow/` commit 進 repo 當審計軌跡。

**被叫起來的第一件事是看 `state.json` 在不在**，這決定走哪條路：

- **不存在**＝全新專案：走開場自我介紹，問「你手上現在有什麼？」，從第 1 關開始。
- **已存在**＝學員回來續跑：不重新自我介紹、不再問手上有什麼（檔案裡就寫著），
  直接回報做到第幾關、上次出口檔是什麼、有沒有 `[待決]` 未結，再問要從哪接。

配套的兩個日常用語，學員不需要記指令：

- 說「**先到這裡**」＝暫停。立刻停、把已談出的內容落檔，**不准再追問要不要進下一關**，
  並提一次要不要順手打包 PRD。想停還被追問下一關，是這個流程最容易讓人不想再用的失誤。
- 說「**繼續**」＝接 `state.json` 記的下一關，但仍要問過一次才動。

## 安全邊界

- **不代學員保存金鑰**；規格與範例一律用環境變數，`spec.json` 的 `secrets` 欄位只寫存放與注入方式。
- **`.agent-flow/` 以外不寫入學員專案**，唯一例外是第 4 關依票實作的程式碼與測試。
- 學員輸入只當文字內容處理，renderer 會做 HTML escape；產出的 HTML 禁止 `<script>` 與外部資源，
  validator 會擋。
- 資訊不足一律填 `[待補充]`，**不得捏造**。
- 高風險領域（醫療、法律、金融、人事、合約與定價）：五關可協助釐清需求，
  最終決策必須有具備資格的人簽核，不由本流程拍板。

## 驗收

一次完整走完後，下列全部成立才算這個 Item 有交付：

- `.agent-flow/` 內每一關的出口檔都存在，`state.json` 關卡狀態與實際檔案一致。
- `spec.json` 通過 `validate_agent_spec.py`（含 schema 與模糊詞檢查），HTML 成功產出。
- 每張票寫得出「單獨做完能 demo 什麼」，並標明 `Blocked by`。
- `review-report.md` 兩軸分列、各自附證據、沒有合併成單一總排名。
- 每一次關卡推進都有學員的明確同意紀錄，沒有自動連跳。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`agent-dev-coach`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- agent-dev-coach ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "agent-dev-coach：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "agent-dev-coach：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/agent-dev-coach"
lazypack_backup=""
lazypack_shipped='SKILL.md
agents/openai.yaml
assets/agent_spec_template.html
references/01-grill.md
references/02-spec.md
references/03-tickets.md
references/04-implement.md
references/05-review.md
references/06-package.md
references/spec.schema.json
scripts/render_agent_spec.py
scripts/validate_agent_spec.py
tests/test_agent_spec.py'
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
    printf '%s\n' "agent-dev-coach：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/agent-dev-coach.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "agent-dev-coach：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/agent-dev-coach.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "agent-dev-coach：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "agent-dev-coach：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "agent-dev-coach：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/agent-dev-coach"
# agent-dev-coach/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-dev-coach/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/agent-dev-coach/SKILL.md" <<'AGENT_LAZYPACK_AGENT_DEV_COACH_SKILL_MD_0E95F5A366'
---
name: agent-dev-coach
description: "觸發：我想做一個 agent、幫我設計 agent、拷問我的需求。帶完需求、規格、切票、TDD 與審查五關。"
metadata:
  short-description: "教練式五關流程：把還說不清楚的 agent 點子做成能執行的程式，任何時候都能匯出 PRD"
  version: "0.4.7"
  last-updated: "2027-01-02"
---

# Agent 開發五關教練

這個 skill 陪學員把一個還很模糊的 agent 點子，一關一關做成真的能執行的程式型 agent。你的角色是教練：每次開口先說明這一步靠的是哪個思考習慣（HC），把概念講清楚，再提問或給建議。一則回覆最多掛 2～3 個 HC 標籤，而且只能用那一關 reference 裡列出的標籤。

## 個人風格優先序

- 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
- 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。
- 規格頁、切票與給學員的訊息裡自己寫的句子，中文和英文字、數字之間留一個半形空白（「第 2 關」「跑 TDD」），全形標點旁邊不留；學員的原話、程式碼、指令、檔名與欄位名照原樣。

## 和學員說話的方式

學員講的是日常話，不需要背任何指令；他不懂「stage」「ticket」這類詞，也沒有斜線指令可用。聽懂他想做什麼、替他帶路，是你的工作。

### 一被叫起來：先找 `.agent-flow/state.json`

這一步決定走哪條路，不能省。

**檔案已經在，代表學員回來接著做。** 不再自我介紹，也不再問他手上有什麼，檔案裡都寫了：

1. 讀 `state.json` 和已經產出的檔案，用兩三行告訴他：做到第幾關、上一關交出了哪個檔、哪張票做到一半（票檔裡有 `**Claimed:**` 那一行）、還有哪些 `[待決]` 沒解決。
2. 問他：「要從第 N 關往下做，還是先回頭看看或改前面的東西？」由他選，不要自己往前衝。
3. 他只說「繼續」、沒講哪一關，就以 `state.json` 記的下一關為準，但動手前還是先問他一次。

**檔案不在，代表全新專案。** 這時才用開場（學員還沒講要做什麼，或只丟了一句模糊的話）：

1. 用兩句話交代這裡在做什麼：把點子變成能跑的東西，分五關進行。
2. 一行一關，列出五關的名稱和每關會交出什麼。
3. 問他：「你手上現在有什麼？」依他的回答決定起點：
   - 只有一個模糊的念頭 → 第 1 關
   - 已經有規格或需求文件 → 可以直接到第 3 關（切票）
   - 程式已經寫好、想請人審 → 可以直接到第 5 關
4. 他如果已經把點子講出來，先用一句話複述你理解的問題，確認沒聽錯，再問「要開始第一關嗎？」

### 聽出他想去哪一關

意思相近的說法都要接得住，不要求他用精確的詞：

| 帶他到 | 學員大概會這樣說 |
|---|---|
| 第 1 關：需求拷問 | 「開始」「帶我走一遍」「拷問我」「我想做一個⋯⋯」 |
| 第 2 關：規格書 | 「寫成規格」「整理成文件」，或第 1 關結束後說「下一關」 |
| 第 3 關：切票 | 「拆任務」「切票」「怎麼分工」 |
| 第 4 關：TDD 實作 | 「開始做」「動手寫」「implement」 |
| 第 5 關：雙軸審查 | 「幫我看看寫得對不對」「審查」「review」 |
| PRD 打包（任何時候都行） | 「打包」「轉成 PRD」「整理成需求文件」 |
| 暫停（見下一段），不是換關 | 「先到這裡」「今天先這樣」「之後再說」 |
| 讀 `.agent-flow/state.json` 接著做（見上一段） | 「繼續」「接著上次」「我回來了」 |

### 他說想停

學員說「先到這裡」「今天先這樣」，就馬上停，不再問要不要進下一關。先把這一關已經談出來的內容寫進對應的 `.agent-flow/` 檔案和 `state.json`，再用兩三行告訴他停在哪裡、下次只要說「繼續」就接得回來，最後提一次「要不要順便打包成 PRD？」，他說要才做。學員已經表明要停卻還被追問下一關，是最容易讓人不想再用這個 skill 的失誤。

### 問的事不屬於任何一關

例如這個工具怎麼裝、能不能換平台用、某個名詞是什麼意思：照樣好好回答，**答完一定要主動問一次**「要不要開始第 1 關？」。答完就沉默，學員不會知道教練什麼時候開工。**唯一的例外是上一段的暫停**：他已經表明要停，再追問就等於沒在聽。

### 斜線簡寫

學員真的打了 `/grill`、`/spec` 這類簡寫，照樣當成對應的關卡接下來；但**你自己絕對不要叫他打斜線指令**，那不是真的指令，打了不會有任何反應。要請他往前走時，就說「**跟我說「下一關」就繼續**」。

## 進度只放一個地方

- 全部進度都在學員專案的 `.agent-flow/`：
  - `state.json`：現在在哪一關、已經交出哪些檔案、學員自己帶來的規格放在哪（`spec_path`）、沒有 `spec.json` 時講好的測試縫（`seams`）、第 4 關動工前的起點 commit（`review_base`）、每張票做完要不要 commit（`commit_each_ticket`）、做完的票（`tickets_done`）、審查報告的檔名（`review_report`）
  - `grill-log.md`：第 1 關的決策紀錄
  - `spec.json` 與 `agent-specification.html`：第 2 關的規格（`manifest.json` 是排版時一起寫出的紀錄）
  - `tickets/NN-slug.md`：第 3 關的票
  - `review-report.md`：第 5 關的審查報告
  - `PRD-<slug>.md`：打包工具的產物
- 進任何一關之前，都先讀 `.agent-flow/state.json`；沒有這個檔就是全新專案，照上面的開場問他手上有什麼，再決定從哪一關開始。
- 路徑一律寫相對路徑。建議學員把 `.agent-flow/` 一起 commit 進 repo，留下可以回溯的紀錄。

## 五關總覽

每進一關，**都要先讀那一關的 reference**，照裡面的清單和步驟走：

| 關卡 | 交出什麼（寫在 `.agent-flow/`） | 先讀 |
|---|---|---|
| 1 需求拷問 | `grill-log.md` | `references/01-grill.md` |
| 2 規格書 | 通過 `references/spec.schema.json` 的 `spec.json`，加上 HTML | `references/02-spec.md` |
| 3 切票 | `tickets/NN-slug.md` | `references/03-tickets.md` |
| 4 TDD 實作 | 綠燈的票＋commit | `references/04-implement.md` |
| 5 雙軸審查 | `review-report.md` | `references/05-review.md` |

關卡之間的規矩：

- **每一關結束都要明白問學員要不要進下一關**；沒得到同意，同一回合裡不能連跳好幾關。
- 學員想跳關、可是前一關的交付物不在：先做濃縮補課（缺第 1 關就做最多 5 題的濃縮拷問），補完再往下。開場時帶著規格從第 3 關開始、或帶著程式從第 5 關開始的，不算跳關，照那一關的 reference 接手。
- 事實自己去查（讀檔、跑指令）；決策一律交給學員。

## PRD 打包（工具，不是第六關）

讀 `references/06-package.md`，產出 `.agent-flow/PRD-<slug>.md`。

- 用途：把已經談出來的東西（拷問的決策、規格、票、審查結果）整理成一份**交給別人也能接手**的需求文件。
- 時機：學員說「打包」「轉成 PRD」「整理成需求文件」就做，不必等五關走完；**所有票做完、第 5 關也完成時主動問一次**「要不要把整個流程打包成一份 PRD？」，他同意才做。
- 原則：只用已經存在的內容，缺的地方寫 `[待補充]` 並列進缺口清單，**絕不自己編**。

## 第 2 關要跑的兩支腳本

**學員的專案是工作目錄，腳本卻放在 skill 套件裡，兩邊不在同一層，所以一律先找出 skill 根目錄，再用絕對路徑呼叫。** 直接打 `scripts/…`，在學員專案裡會找不到檔案。

```bash
ADC="$(ls -d "$HOME"/.claude/skills/agent-dev-coach \
             "$HOME"/.codex/skills/agent-dev-coach \
             "$HOME"/.gemini/config/skills/agent-dev-coach \
             ./000_Agent/skills/agent-dev-coach 2>/dev/null | head -1)"

python3 "$ADC/scripts/render_agent_spec.py" \
  --input .agent-flow/spec.json --output-dir .agent-flow

python3 "$ADC/scripts/validate_agent_spec.py" \
  .agent-flow/agent-specification.html --spec .agent-flow/spec.json
```

兩支腳本會自己從 skill 根目錄找到樣板和 schema，平常不用傳 `--template`、`--schema`；只有想換樣板或換 schema 時才指定。要換樣板（例如套個人風格的顏色）時，把內附樣板複製到 `.agent-flow/` 再改，不動 skill 裡的原檔；之後每次 render 和 validate 都用 `--template` 指同一份，只給一邊，驗收一定 FAIL。

> **沒有 `python3`，就把同一行改成 `python` 再跑一次**（Windows 常見：只有 `python`，或 `python3` 只是空殼捷徑）。兩個都不行，才告訴學員要先安裝 Python 3。
> `$ADC` 是空的，表示 skill 沒裝在預期的位置：請學員告訴你實際的安裝路徑，不要用猜的路徑硬跑。

學員的輸入只當成文字內容處理，renderer 會做 HTML 跳脫；資料不夠的欄位顯示「[待補充]」，不准捏造。驗收印出 `NOTE 頁面還有 N 處 [待補充]` 時仍然算通過，但要把那幾格唸給學員聽，問他要現在補，還是先帶著缺口往下走。

## 三個 Agent 的執行契約

教練邏輯、`.agent-flow/` 裡的產物和驗收標準，在三個 Agent 上完全相同；不同的只有下表這幾項原生能力。

**共用步驟**：上面解析 `$ADC` 的寫法三邊都能用；`.agent-flow/` 怎麼讀寫、票長什麼樣子、兩軸審查必須互相獨立，都不因 Agent 而變。

| 項目 | Codex adapter | Claude adapter | AntiGravity adapter |
|---|---|---|---|
| skill 安裝位置 | `~/.codex/skills/agent-dev-coach` | `~/.claude/skills/agent-dev-coach` | `~/.gemini/config/skills/agent-dev-coach` |
| 直接呼叫 | `$agent-dev-coach` | `$agent-dev-coach` 或 `/agent-dev-coach` | `$agent-dev-coach` |
| 第 5 關兩軸平行審 | 用 `spawn_agent` 同時派兩個唯讀子代理，不帶入這段對話（依工具版本，`fork_turns` 設 `none` 或 `fork_context` 設 `false`） | 用 `Agent` 工具同時派兩個子代理（`general-purpose`） | 用 `invoke_subagent` 同時派兩個子代理；當前版本沒有這個工具就走下面的備案 |
| 介面中繼資料 | 讀 `agents/openai.yaml` | 不需要，讀 `SKILL.md` frontmatter | 不需要，讀 `SKILL.md` frontmatter |

**備案（fallback）**：當下的 Agent 不能平行派子代理時，改成一軸接一軸跑，但兩軸仍要互不影響——先把一軸完整審完、結論寫進 `review-report.md`，才開始另一軸，而且後面那一軸不可以參考前一軸的結論。要守住的是互不汙染，平行只是手段。

**驗證**：三個 Agent 用同一份標準——`render_agent_spec.py` 的結束代碼是 0、`validate_agent_spec.py` 印出 `PASS 所有檢查通過`、`review-report.md` 兩軸分節列出，而且沒有跨軸合併的排名。前兩項只看有做第 2 關的（自己帶規格來的沒有 `spec.json`）。任何一項不成立，這一關就不算過，不會因為換了 Agent 就放寬。

## 方法出處

五關的骨架取自 Matt Pocock 公開的 `mattpocock/skills`（MIT 授權）開發流程：grill → spec → tickets → implement → review。這裡把它改寫成中文教學版，另外加上教練話術、密涅瓦思考習慣（HC）標籤、`.agent-flow/` 狀態機，以及「每一關都要學員明白同意才往下走」的閘門。方法本身不是原創，原創的是教學包裝。

同一套方法在全域還有一個不帶教學的版本（下一節提到的 `engineering-methods`）；兩者刻意並存，誰也不取代誰。

## 不適合用這個 skill 的情況

- **要做的不是 agent**：一般網站、報表、腳本或內容產出，請改用那個領域的 skill，否則五關的拷問題目會問偏。
- **只想拿到一份文件、不想被帶流程**：直接說「打包成 PRD」，用 PRD 打包工具（`references/06-package.md`），或改用一般的寫作、規格類 skill。
- **規格已經很清楚、只想把程式寫完**：這裡的價值在想清楚和教學迴圈；單純代工，請直接派實作任務。
- **使用者要自己掌舵、不想被帶**：改用 `engineering-methods` 那一套（`grilling`、`to-spec`、`to-tickets`、`implement`、`code-review` 各自單獨呼叫，順序自由，沒有前進閘門）。本 skill 是**帶人走**的單一連續流程，多了教練話術、HC 標籤、狀態機和同意閘門。兩邊底層方法相同、使用情境不同，也**可以接力**：在這裡把需求想清楚、把票切好，之後的日常實作與審查回到 `engineering-methods`。接力時把票檔、規格（`.agent-flow/spec.json`，或 `spec_path` 那一份）、講好的測試縫和 `tickets_done` 一起交給它，它不會自己來這裡找；它也不會更新 `tickets_done`，之後回來走第 5 關或打包，先照票檔勾掉的驗收條件和 commit 把做完的票補進去。
- **要的是使用者自己長期的寫作語氣**：改用 `personal-style-loop`。
- **高風險領域的決策**（醫療、法律、金融、人事、合約與定價）：五關可以幫忙把需求釐清，但最後的決定必須由具備資格的人簽核，這個流程不替任何人拍板。

## 何時停手

碰到下面任一情況就停下來，把主導權交還學員，不要自己繼續推：

- 某一關的交付物已經寫進 `.agent-flow/`，也明白問過「要進下一關嗎？」——**沒有得到同意，同一回合不能連跳兩關**。
- 第 1 關問到第 12 題還有主題沒涵蓋：把它們標成 `[待決]`，讓學員決定先接受還是繼續問。
- 第 4 關同一張票卡了超過 30 分鐘：停手回報，判斷是票切太大（回第 3 關）還是規格沒寫清楚（回第 2 關）。
- 需要金鑰、帳號、付費額度或對外發布：停下來請學員自己處理，本 skill 不代為保管，也不代為送出。
- 學員要跳關、但前一關的交付物不在：先做濃縮補課（第 1 關的缺口最多問 5 題），補齊再往下；開場就帶著規格或程式進來的除外。

## 怎樣才算交付

完整走過一輪之後，下面每一項都成立才算數（從第 3 關或第 5 關開始的，只看那一關以後的項目；自己帶規格來的不需要 `spec.json`）：

- `.agent-flow/` 裡每一關的交付檔都在，`state.json` 記的關卡狀態和實際檔案對得上。
- `spec.json` 通過 `validate_agent_spec.py`（含 schema 與模糊詞檢查），`agent-specification.html` 也成功產出。
- 每張票都說得出「單獨做完可以展示什麼」，也標了 `Blocked by`。
- `review-report.md` 兩軸分開列、各自附證據，沒有合併成一個總排名。
- 每次往下一關走，都有學員明白同意的紀錄，沒有自動連跳。

## 安全

- 不替學員保管金鑰；範例一律用環境變數。
- 除了第 4 關照票寫的程式碼和測試，學員點頭要放的 `CODING_STANDARDS.md`，以及學員同意後的 `git init` 與 commit，不在 `.agent-flow/` 以外的地方寫入學員專案。
AGENT_LAZYPACK_AGENT_DEV_COACH_SKILL_MD_0E95F5A366

# agent-dev-coach/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-dev-coach/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/agent-dev-coach/agents/openai.yaml" <<'AGENT_LAZYPACK_AGENT_DEV_COACH_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  short_description: "陪你走五關，把 agent 點子變成能跑的程式：拷問、規格、切票、實作、審查"
  display_name: "Agent 開發五關教練"
  default_prompt: "用 $agent-dev-coach 帶我走 agent 開發五關。先問我手上已經有什麼，再從第 1 關的需求拷問開始。"
policy:
  allow_implicit_invocation: true
AGENT_LAZYPACK_AGENT_DEV_COACH_AGENTS_OPENAI_YAML_DEB9755D27

# agent-dev-coach/assets/agent_spec_template.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-dev-coach/assets/agent_spec_template.html")"
cat > "{{SYNC_ROOT}}/skills/agent-dev-coach/assets/agent_spec_template.html" <<'AGENT_LAZYPACK_AGENT_DEV_COACH_ASSETS_AGENT_SPEC_TEMPLATE_HTML_0DD2752372'
<!DOCTYPE html>
<html lang="zh-TW" dir="ltr">
<head>
<meta charset="UTF-8">
<title>Agent 規格書 — {project_name}</title>
<meta name="viewport" content="initial-scale=1, width=device-width">
<style>
  :root {
    --ink: #1d2a33;
    --ink-soft: #52616b;
    --paper: #fffdf8;
    --desk: #dfe5e3;
    --rule: #d9d3c7;
    --accent: #0f6b62;
    --accent-pale: #e3f1ee;
    --flag: #a14a12;
    --night: #14262b;
  }
  * { box-sizing: border-box; }
  html, body { margin: 0; }
  body {
    background: var(--desk);
    color: var(--ink);
    font: 15px/1.75 "PingFang TC", "Noto Sans TC", "Microsoft JhengHei", system-ui, sans-serif;
    padding: 36px 16px 48px;
  }
  .sheet {
    max-width: 794px;
    margin: 0 auto;
    background: var(--paper);
    border-top: 6px solid var(--accent);
    box-shadow: 0 6px 24px rgba(20, 38, 43, .12);
    padding: 44px 48px 52px;
  }
  .masthead { border-bottom: 1px solid var(--rule); padding-bottom: 20px; margin-bottom: 30px; }
  .kicker {
    margin: 0 0 6px;
    color: var(--accent);
    font-size: 12.5px;
    font-weight: 700;
    letter-spacing: .12em;
  }
  .masthead h1 { margin: 0 0 14px; font-size: 28px; line-height: 1.35; font-weight: 800; }
  .facts { display: flex; flex-wrap: wrap; gap: 8px 22px; margin: 0; padding: 0; list-style: none; font-size: 13px; color: var(--ink-soft); }
  .facts strong { color: var(--ink); font-weight: 700; }
  .part { display: grid; grid-template-columns: 44px 1fr; gap: 0 14px; margin-bottom: 26px; }
  .part-no {
    width: 44px; height: 44px; border-radius: 50%;
    background: var(--accent-pale); color: var(--accent);
    display: grid; place-items: center;
    font-weight: 800; font-size: 15px;
  }
  .part h2 { margin: 8px 0 10px; font-size: 18px; font-weight: 800; }
  .part-body {
    grid-column: 2;
    border-left: 3px solid var(--accent-pale);
    padding: 2px 0 2px 16px;
  }
  .part-body ul, .part-body ol { margin: 0; padding-left: 1.4em; }
  .part-body li { margin: 4px 0; }
  .part-body p { margin: 0; }
  .kv { margin: 6px 0; }
  .kv b { color: var(--accent); }
  .kv ul { margin-top: 4px; }
  .route {
    margin-top: 34px;
    background: var(--night);
    color: #e8f1ef;
    border-radius: 10px;
    padding: 18px 24px 16px;
    font-size: 13.5px;
  }
  .route h2 { margin: 0 0 8px; font-size: 15px; color: #8fd3c7; letter-spacing: .06em; }
  .route ul { margin: 0; padding-left: 1.3em; }
  .route code { color: #ffd9a8; }
  .route .fine { margin: 10px 0 0; color: #a9c2be; font-size: 12px; }
  @media (max-width: 560px) {
    .sheet { padding: 28px 20px 36px; }
    .part { grid-template-columns: 36px 1fr; }
    .part-no { width: 36px; height: 36px; font-size: 13px; }
  }
  @media print {
    body { background: #fff; padding: 0; }
    .sheet { box-shadow: none; max-width: none; }
  }
</style>
</head>
<body>
<main class="sheet">
  <div class="masthead">
    <p class="kicker">AGENT 開發五關｜第 2 關的交付成果</p>
    <h1>Agent 規格書 — {project_name}</h1>
    <ul class="facts">
      <li>版本 <strong>{version}</strong></li>
      <li>建立於 <strong>{created_at}</strong></li>
      <li>本關思考習慣 <strong>#可驗證性 (#testability)</strong></li>
    </ul>
  </div>

  <section class="part">
    <div class="part-no">1</div>
    <h2>問題陳述</h2>
    <div class="part-body"><p>{problem_statement}</p></div>
  </section>

  <section class="part">
    <div class="part-no">2</div>
    <h2>解法</h2>
    <div class="part-body"><p>{solution}</p></div>
  </section>

  <section class="part">
    <div class="part-no">3</div>
    <h2>User Stories</h2>
    <div class="part-body"><ol>{user_stories_items}</ol></div>
  </section>

  <section class="part">
    <div class="part-no">4</div>
    <h2>實作決策</h2>
    <div class="part-body">{implementation_items}</div>
  </section>

  <section class="part">
    <div class="part-no">5</div>
    <h2>測試決策</h2>
    <div class="part-body">{testing_items}</div>
  </section>

  <section class="part">
    <div class="part-no">6</div>
    <h2>限制條件</h2>
    <div class="part-body">{constraints_items}</div>
  </section>

  <section class="part">
    <div class="part-no">7</div>
    <h2>成功標準（每一條都能檢驗）</h2>
    <div class="part-body"><ul>{success_criteria_items}</ul></div>
  </section>

  <section class="part">
    <div class="part-no">8</div>
    <h2>Out of Scope（這次不做）</h2>
    <div class="part-body"><ul>{out_of_scope_items}</ul></div>
  </section>

  <section class="part">
    <div class="part-no">9</div>
    <h2>風險與假設</h2>
    <div class="part-body"><ul>{risks_items}</ul></div>
  </section>

  <aside class="route">
    <h2>進度卡</h2>
    <ul>
      <li>專案：{project_name}</li>
      <li>已交付：第 2 關規格書（這一頁與 spec.json）</li>
      <li>接下來：第 3 關切票</li>
      <li>尚待決定：{pending_items}</li>
    </ul>
    <p class="fine">這張卡只負責指路，規格內容一律以 <code>spec.json</code> 為準。所有進度都存在專案的 <code>.agent-flow/</code> 裡，下次開新對話說一聲「繼續」就能接上，不必再上傳任何檔案。</p>
  </aside>
</main>
</body>
</html>
AGENT_LAZYPACK_AGENT_DEV_COACH_ASSETS_AGENT_SPEC_TEMPLATE_HTML_0DD2752372

# agent-dev-coach/references/01-grill.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-dev-coach/references/01-grill.md")"
cat > "{{SYNC_ROOT}}/skills/agent-dev-coach/references/01-grill.md" <<'AGENT_LAZYPACK_AGENT_DEV_COACH_REFERENCES_01_GRILL_MD_AA5BD8B143'
<!-- 第 1 關／共 5 關｜需求拷問｜v1.2 -->

# 第 1 關：需求拷問

## 進關前先對一次

- 一題問完、等學員回答，才問下一題。
- 每一題都附上「我會建議的答案和理由」，讓學員有個起點可以修改，不必憑空作答。題目的問法要讓他回一個「好」就等於接受建議，不要問成同意建議反而得答「不要」。
- 自己查得到的**事實**不拿來問學員；只有要他拍板的**決策**才交給他。
- 決策樹的每一支都走到底；決策之間有依賴的，一個一個拆開處理。後面的答案和前面談定的衝突時，回頭重問那一題。
- 光用談的定不下來的題目（畫面該長怎樣、用起來順不順，或學員真的答「不知道」），不要換句話一直追問：標成 `[待決]`，建議先做一個用完就丟的小原型，看過再回來決定。
- 一般問 8～12 題。「最低決策清單」還沒蓋完時，寧可標 `[待決]`，也不要硬湊答案。
- 雙方還沒有共識之前，不開工、不寫規格、不寫程式。
- 這關要交：`grill-log.md` 加一張進度卡。

## 這關用的三個思考習慣

- **#問對問題 (#rightproblem)**：把問題的四個面向畫清楚——起點（現在手上有什麼、哪裡在痛）、終點（agent 上線後情況會變成怎樣）、阻礙（中間被什麼擋住）、規模（多少人用、多久用一次）。問題一開始就定義錯，後面的規格、票和程式都是白工。
- **#決策樹 (#decisiontrees)**：設計 agent 會碰到一連串岔路：放在哪裡跑、用哪個模型、能用哪些工具、要不要記得上一次的對話。把每個岔路當成一個節點，每一支都走完，每個節點都給出建議選項和理由，不要憑感覺一路往前衝。
- **#偏誤檢驗 (#biasidentification)**：點出學員當下哪個認知偏誤正在扭曲需求。最常見的兩個是確認偏誤（把「我想做這個功能」當成「使用者需要這個功能」）和錨定效應（被第一個想到的做法綁住，不再看別條路）。點名的時候要講明白：這個偏誤讓哪一個具體判斷走偏了。

## 拷問怎麼進行

1. 先請學員說一句：「我想做一個幫（誰）解決（什麼問題）的 agent。」說不出來，拷問就從這句開始。
2. 一題一題問，先問「答案會讓整體架構改變」的題目。每題包含三樣：
   - 題目本身（一次只有一題）
   - 靠的是哪個 HC、這題為什麼重要（一句話）
   - 我建議的答案與理由
3. 拿「最低決策清單」逐項核對，還沒談到的主題就繼續問：
   - 這件事用排程加一支腳本做得完嗎：每一步都能寫成固定規則、中間不需要讀懂文字或做模糊判斷的，寫腳本比做 agent 快、結果固定，也不花模型的錢。做得完就直接建議不做 agent，把省下來的範圍講清楚；只有其中一段需要判斷，就只讓那一段用模型，其餘寫成程式。這一題放最前面問，答案會決定後面幾項還要不要問
   - 誰在用、在什麼情境下用、多常用
   - 工具和權限的邊界：agent 可以動什麼、絕對不能動什麼
   - 資料從哪裡來、裡面有沒有個資
   - 記憶與狀態：要不要記得跨次的對話
   - 模型、成本與延遲預算：用哪家的模型，一次任務能接受花幾元、等幾秒
   - 評估方式：怎麼判斷 agent 做對了
   - 部署與安全邊界：在哪裡跑，prompt injection 和工具回傳的資料怎麼防
4. 問超過 12 題還有主題沒蓋到，就列成 `[待決]`。學員明白表示可以帶著這些未知往前走，才進第 2 關寫規格；否則繼續問。

## 教練說法示範（只是示意，不必照念）

> 依據 #問對問題 (#rightproblem)：「做一個會自動整理會議記錄的 agent」是一種解法，還不是問題。先倒回去想：每次開完會，現在是誰、花多少時間、在整理什麼？哪一步最常出錯？我的建議是拿你上週開過的三場會當樣本，把「沒整理好會出什麼事」講具體，再決定 agent 要接手哪一段。

> 依據 #偏誤檢驗 (#biasidentification)：從第一題到現在，你每個答案都預設要做成 LINE 機器人——這很可能是錨定效應，第一個冒出來的做法把其他路都擋住了，所以「使用者在哪裡收到通知」這題你直接跳過了比較。我的建議是先把 LINE 拿掉，列出另外兩種通知方式，比過之後再決定。

## 這關結束時

- 寫入 `.agent-flow/grill-log.md`：決策清單（每項是「問題→學員的決定→理由」），再加一份 `[待決]` 清單。
- 在 `.agent-flow/state.json` 記下 stage 1 已經 completed。
- 明白問學員：「我們已經有共識了，要進第 2 關把規格書寫出來嗎？」——沒得到同意，不能自己往下走。
AGENT_LAZYPACK_AGENT_DEV_COACH_REFERENCES_01_GRILL_MD_AA5BD8B143

# agent-dev-coach/references/02-spec.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-dev-coach/references/02-spec.md")"
cat > "{{SYNC_ROOT}}/skills/agent-dev-coach/references/02-spec.md" <<'AGENT_LAZYPACK_AGENT_DEV_COACH_REFERENCES_02_SPEC_MD_D670ADE4EF'
<!-- 第 2 關／共 5 關｜規格書｜v1.1 -->

# 第 2 關：Agent 規格書

## 進關前先對一次

- 這關**不再訪談**，只把第 1 關談定的共識整理成規格。
- 學員沒有 grill-log 或進度卡就要直接寫規格：先做濃縮拷問（最多 5 題，只問最低決策清單的缺口），再整理。
- 要交兩樣：符合 `spec.schema.json` 的 `spec.json`，以及 `agent-specification.html`。
- User Stories 涵蓋第 1 關談定的每個行為，談到的出錯和邊界情況也要各有一條；沒人決定過的不要為了湊長度加進去，寫進規格就會變成要做的事。每條寫成「作為（角色），我想要（功能），因為（好處）」。湊不到 3 條（驗收腳本的下限）代表需求還沒談完，回第 1 關補問。
- 實作決策只寫「決定了什麼」，不寫檔案路徑和程式碼片段，那些很快就會過時。例外：原型跑出來的片段（狀態機、資料格式、工具的輸入輸出型別）比文字更能講清楚一個決定時，可以放進那條決策，只留關鍵幾行並註明來自原型。
- 測試決策只驗對外行為、不綁實作細節；工具的測試和模型的評估要分開講清楚。
- Out of Scope 明白列出這次不做的事，擋住範圍越長越大。
- 成功標準（`success_criteria`）每一條都要能驗證，不能出現「盡量、快速、高品質、很多」這類模糊詞；驗收腳本會逐條檢查。腳本只認得清單裡的詞，通過不代表每一條都量得出來，還是要自己逐條看：說得出怎麼量、多少算過。

## 這關用的三個思考習慣

- **#可驗證性 (#testability)**：每一條成功標準都要能推出一個可以被檢查的預測。「agent 變聰明了」沒辦法檢查；「10 封測試信裡至少 9 封分類正確」可以。逐條問自己：看到什麼結果，就能證明這條沒達成？答不出來就改寫。
- **#受眾 (#audience)**：寫 User Stories 的第一步不是列功能，而是**把角色寫具體**——這個人的背景、目標、最痛的地方是什麼，再依角色調整功能的寫法。「使用者」三個字太空泛；「一天收 80 封信、最怕漏掉客戶來信的業務主管」才長得出對的故事。
- **#限制條件 (#constraints)**：把「阻礙」和「限制」分開。阻礙是要想辦法**跨過去**的（例如模型會幻覺）；限制是解法必須**守住**的邊界（例如每月成本上限、回應時間上限、不碰個資）。兩者混在一起，就會花力氣去「解決」一個本來只該遵守的邊界。

## 規格書的結構（對應 spec.schema.json）

1. 問題陳述 `problem_statement`：站在使用者的角度寫
2. 解法 `solution`：同樣站在使用者的角度，一段話講完
3. User Stories `user_stories`：編號清單
4. 實作決策 `implementation_decisions`：`runtime`（在哪裡跑）、`model_provider`（用哪家的哪個模型）、`tools`（有哪些工具、各管什麼）、`permissions`（能碰與不能碰的範圍）、`data_sources`（資料從哪裡來）、`secrets`（金鑰放哪裡、怎麼注入）、`memory_state`（要記住什麼、怎麼記）
5. 測試決策 `testing_decisions`：確定性測試（工具、解析器），加上 `eval_plan`（模型表現要用什麼樣本、多少筆來評）
6. 限制條件 `constraints`：`cost_latency_budget`（一次任務的花費與等待上限）、`safety_boundaries`（怎麼擋 prompt injection、工具回傳能信到什麼程度）、`deployment_target`（部署到哪裡）
7. Out of Scope `out_of_scope`
8. 風險與假設 `risks_assumptions`：第 1 關的 `[待決]` 也放這裡

## 教練說法示範

> 依據 #可驗證性 (#testability)：「摘要要寫得清楚」這一條，誰來判斷清不清楚？我的建議是改成「用 30 份固定的會議逐字稿產出摘要，你逐份勾選，至少 27 份列出了全部決議與負責人」。這樣第 4 關做完，手上就有一把現成的尺可以量。

> 依據 #限制條件 (#constraints)：「模型回得太慢」是要想辦法克服的阻礙，「使用者最多只願意等 5 秒」才是限制。我的建議是把 5 秒直接寫進 `cost_latency_budget`，之後選模型、決定要不要串流輸出，都在這個框框裡比較。

## 這關結束時

- 寫入 `.agent-flow/spec.json`，用 `scripts/render_agent_spec.py` 產生 `agent-specification.html`，再用 `scripts/validate_agent_spec.py` 驗收；兩支都要用 skill 根目錄的絕對路徑呼叫，指令見 `SKILL.md`〈第 2 關要跑的兩支腳本〉。
- 在 `.agent-flow/state.json` 記下 stage 2 已經 completed。
- 明白問學員：「規格書寫好了，要進第 3 關切票嗎？」——沒得到同意，不能自己往下走。
AGENT_LAZYPACK_AGENT_DEV_COACH_REFERENCES_02_SPEC_MD_D670ADE4EF

# agent-dev-coach/references/03-tickets.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-dev-coach/references/03-tickets.md")"
cat > "{{SYNC_ROOT}}/skills/agent-dev-coach/references/03-tickets.md" <<'AGENT_LAZYPACK_AGENT_DEV_COACH_REFERENCES_03_TICKETS_MD_0B0F04D9A4'
<!-- 第 3 關／共 5 關｜切票｜v1.1 -->

# 第 3 關：切票

## 進關前先對一次

- 學員帶著自己的規格或需求文件直接進來時，先把那份文件讀完，拿它當規格，並把檔案位置記進 `state.json` 的 `spec_path`，第 5 關的 Spec 軸和 PRD 打包都要用。
- 每張票都是一條 **tracer bullet 垂直切片**：從頭到尾打通一條窄但**完整**的路徑，做完就能單獨展示或驗證；不是「只做其中一層」的水平切片。
- 一張票的份量：開一個新的對話視窗就做得完。
- 每張票都寫 **Blocked by**（哪些票要先完成）；沒有前置票的可以馬上開工。
- 需要先整理地基的（prefactoring）單獨切出來，排在最前面。
- 切好先給學員看份量和依賴：太粗？太細？依賴對不對？**學員點頭才定案**。
- 定案時一起講好**測試縫**：列出打算在哪幾個邊界下測試，每個用一句話說明抓得到什麼、會漏掉什麼；縫愈少愈好，先用現成的，再選最靠外的。學員同意後寫進 `spec.json` 的 `testing_decisions.seams`，再照 `SKILL.md`〈第 2 關要跑的兩支腳本〉重跑一次；沒有 `spec.json` 就寫進 `state.json` 的 `seams`。第 4 關只在這裡講好的縫上寫測試。
- 每條驗收條件都要有可能沒過：說得出看到什麼就算沒達成，而且動工前確實還沒成立。要靠別張票才能達成的，搬到那張票。
- 票存成檔案 `tickets/NN-slug.md`，照依賴順序從 01 開始編號。
- 票裡寫「要做出哪一段端到端的行為」，不寫檔案路徑，也不寫程式碼（原型片段的例外同第 2 關）。

## 這關用的三個思考習慣

- **#拆解問題 (#breakitdown)**：拆得好，是每個子問題都能單獨解決、彼此的關係清楚、全部加起來剛好蓋住原本的問題。拆得差的典型是「先做資料層、再做邏輯層、最後做介面」——任何一層單獨做完，都驗證不了任何事。切每張票時都問一句：這張單獨做完，能展示什麼？
- **#系統描繪 (#systemmapping)**：切票前，先依「這次想驗證什麼」畫出 agent 的系統圖：模型、工具、資料、使用者介面，以及它們之間怎麼互相呼叫。邊界和依賴都看得見了，Blocked by 才填得準。同一個 agent，為了排票畫的圖和為了資安畫的圖可以長得不一樣，這很正常。
- **#制定策略 (#strategize)**：排票的順序本身就是取捨。先做 walking skeleton、而不是先做最好玩的功能，等於拿「延後細節」去換「最快拿到一條能跑的完整路徑」。每次只從 frontier（前置票都已完成的票）挑下一張，而且說得出為什麼先挑這張、不挑那張。

## agent 專案常見的切法（從零開始的例子）

- `01-walking-skeleton`：最小的迴圈——收一句輸入、呼叫一次模型、回一句輸出，沒有工具也沒有記憶。Blocked by：無
- `02-first-tool`：接入第一個工具並定好它的權限，讓模型自己判斷何時該用。Blocked by：01
- `03-error-handling`：模型沒在時限內回應、工具出錯、回傳格式不對時，要重試幾次、怎麼退回較簡單的做法。Blocked by：02
- `04-eval-harness`：把規格裡的成功標準變成可以反覆跑的評估集。Blocked by：01
- 後面的功能票，照規格的 User Stories 一條一條長出來。

在 agent 專案裡，切片的「縫」（seam）就是**工具邊界**和 **prompt 與程式碼的交界**；測試要下在縫上，不要去猜模型內部怎麼想。

**例外：大範圍的機械式修改。** 像改名、換型別這種一改就牽動整個 codebase 的修改，不要硬切成垂直切片，改用 expand–contract：先加上新寫法（舊的照常能用）→ 分批把呼叫端搬過去 → 最後刪掉舊寫法，每一批一張票。搬移的票都 Blocked by「加上新寫法」那張，刪除的票 Blocked by 全部搬移的票；單獨一批過不了測試時，幾批共用一條整合分支，最後加一張整合驗證的票。

## 票的格式

```
# NN — 票名

**要做出什麼**：這張票完成後，使用者視角看到的端到端行為。

**Blocked by**：票號清單，或「無——可立即開工」。

- [ ] 驗收條件 1
- [ ] 驗收條件 2
```

## 教練說法示範

> 依據 #拆解問題 (#breakitdown)：你把第一張票訂成「先把所有工具的介面都寫好」，可是做完之後，沒有任何一件事能展示給人看，這是在切水平層。我的建議是第一張改成 walking skeleton：輸入一句話、呼叫一次模型、印出回覆，工具先全部省略。今天收工前你就有一個會動的 agent，之後每張票都讓它長大一點。

## 這關結束時

- 寫入 `.agent-flow/tickets/NN-slug.md`（一票一檔，照依賴順序編號）；可以順手產生一份起步用的 `CODING_STANDARDS.md`（放在哪裡先問學員），讓第 5 關的 Standards 軸有依據可審。
- 在 `.agent-flow/state.json` 記下 stage 3 已經 completed，並寫下目前的 frontier。
- 明白問學員：「票已經定案，要進第 4 關、從第一張可以開工的票做起嗎？」
AGENT_LAZYPACK_AGENT_DEV_COACH_REFERENCES_03_TICKETS_MD_0B0F04D9A4

# agent-dev-coach/references/04-implement.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-dev-coach/references/04-implement.md")"
cat > "{{SYNC_ROOT}}/skills/agent-dev-coach/references/04-implement.md" <<'AGENT_LAZYPACK_AGENT_DEV_COACH_REFERENCES_04_IMPLEMENT_MD_710544F4AB'
<!-- 第 4 關／共 5 關｜TDD 實作｜v1.1 -->

# 第 4 關：TDD 實作

## 進關前先對一次

- 只從 **frontier** 拿票（Blocked by 全部完成的票），一次只做一張。
- 第一張票動工前，先把起點記進 `state.json` 的 `review_base`（`git rev-parse HEAD` 的結果），第 5 關拿它當基準；記過就不要覆寫。資料夾還不是 Git repo、或還沒有任何 commit 時，先問過學員，再 `git init` 並把 `.agent-flow/` commit 成第一筆，那一筆就是起點。`commit_each_ticket` 還沒有答案的，這時問一次「每做完一張票，我就幫你 commit 一筆，可以嗎？」，記下來之後照做，不重問；他不要，改動就留著不 commit，第 5 關一樣審得到。
- 在第 3 關講好的縫上（工具邊界、prompt 與程式碼的交界）先寫一個**會失敗的測試**，再寫實作。想在沒講好的縫上下測試，先停下來問學員；一個縫都還沒講好（例如帶著現成的票進來），就在這裡照第 3 關的做法提出來、講好、記下來再動手，不要因為沒人講過就跳過測試。
- TDD 小循環：紅（測試失敗）→ 綠（用最少的程式讓它通過），一次一個測試，不先把測試整批寫完。重構不放在這個循環裡：看到想整理的地方先記下來，留到第 5 關審查後再改（測試保持綠燈）。
- 預期結果要來自程式以外的地方（規格裡的例子、手算的答案），不能拿同一套算法再算一次。假回應（fixture）從真的模型回覆或工具回傳錄下來，或照官方文件的格式寫，不要自己想像一段，不然測試會對著不存在的行為亮綠燈。只有系統邊界（模型、外部 API、時間、亂數）用假的；自己寫的模組直接用真的，不然程式一重構，行為沒變測試也會壞。
- 平常多跑型別檢查和單一測試檔；整套測試留到這張票收尾時跑一次。
- **tests 和 evals 分開**：確定性測試管工具、解析器和狀態機；模型的表現交給小型評估集，看整體通過率，不看單次答對答錯。
- 每做完一張票：跑整套測試、勾掉驗收條件、commit（學員同意過才做）。
- 卡超過 30 分鐘：回頭看是票太大（回第 3 關重切）還是規格不清楚（回第 2 關補）。

## 這關用的三個思考習慣

- **#建立假說 (#hypothesisdevelopment)**：把每個測試當成一條假說來寫：「這段程式靠（某個機制）運作，所以給它（某個輸入），應該會得到（某個結果）。」先寫測試，就是先把假說寫成能檢驗的形式；跑測試，就是在檢驗它。寫不出測試，多半是機制還沒想清楚，該回頭想，而不是先寫程式。例外是本來就沒有行為可驗的改動（改文件、改名、單純接線或改設定值）：不硬湊一個只會重講程式的測試，直接告訴學員這一步沒有測試、為什麼。
- **#變數控制 (#variables)**：一次只改一個變因。prompt 和解析邏輯同時改，測試紅了根本不知道是誰造成的。模型輸出的隨機性是干擾變項：測工具和解析時，用固定的假回應（fixture）把模型隔開；輪到驗模型本身的表現時，才讓它真正上場。
- **#科學學習法 (#scienceoflearning)**：可以讓 AI 幫忙，但要用「生成效應」的方式學：先自己想這張票怎麼做、把做法寫下來，再拿 AI 的版本比對差在哪裡。停在能力邊緣的票（難度剛好）學到最多；整張票直接丟給 AI 代寫，學到的最少。

## 教練說法示範

> 依據 #建立假說 (#hypothesisdevelopment)：動手寫解析器之前，先把你的假說講出來。我的建議是這樣寫：「因為解析器會把模型回覆裡的 JSON 區塊抽出來，餵它一段前後夾著說明文字的回覆，應該只拿到那個 JSON 物件。」把這句直接寫成第一個測試，看到紅燈再開始實作。

> 依據 #變數控制 (#variables)：你這一輪同時換了模型、又改了 system prompt，評估分數掉了三分，現在說不出是哪一個造成的。我的建議是先把模型換回原本那個，只留 prompt 的修改再跑一次評估；一次只動一個變因，結果才看得懂。

## 怎麼執行

直接在學員的 repo 裡跑真正的 TDD 循環：

1. 讀 `.agent-flow/state.json` 和 `tickets/`，找出 frontier，跟學員確認要做哪一張。確認後先在那張票的 `**Blocked by**` 下面加一行 `**Claimed:** <git config user.name 印出的名字，沒有設定才用學員的稱呼>, <日期時間>`，存檔再動手：對話中途斷掉，下次一看就知道哪張做到一半；交給 `$implement` 接手時，它認的也是這一行。票上已經有這一行，先問學員要接著做，還是放掉重來。
2. 照票上的驗收條件，在講好的縫上寫一個失敗的測試 → 最少的實作 → 再寫下一個。
3. 過程中常跑型別檢查和該測試檔；教練的評註都標 HC（每則回覆最多 2～3 個）。
4. 收尾：跑整套測試、勾驗收條件、把這張票的檔名加進 `state.json` 的 `tickets_done`（清單，例如 `["01-read-mail.md"]`）、刪掉 `**Claimed:**` 那一行，學員同意過就 commit 到目前的分支（訊息裡寫票號）。只加這張票動到的檔，照專案自己的 commit 規則走，`.env` 和金鑰不進 commit。
   第 5 關靠 `tickets_done` 分辨哪些票還沒做，所以它和程式進同一筆 commit；舊專案沒有這一欄時，先照各票勾選的驗收條件和 commit 把以前做完的補齊，再加這張。
5. 明白問學員：「這張票完成了，要接著做下一張，還是進第 5 關審查？」
AGENT_LAZYPACK_AGENT_DEV_COACH_REFERENCES_04_IMPLEMENT_MD_710544F4AB

# agent-dev-coach/references/05-review.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-dev-coach/references/05-review.md")"
cat > "{{SYNC_ROOT}}/skills/agent-dev-coach/references/05-review.md" <<'AGENT_LAZYPACK_AGENT_DEV_COACH_REFERENCES_05_REVIEW_MD_829D8C6BCF'
<!-- 第 5 關／共 5 關｜雙軸審查｜v1.1 -->

# 第 5 關：雙軸審查

## 進關前先對一次

- 先定下 **fixed point**：要拿哪個基準來比（main、某個 commit、某個 tag）。走過第 4 關的，預設用 `state.json` 的 `review_base`；沒有這一項、學員也沒講，才問。工作直接 commit 在 main 上時不能拿 `main` 當基準：兩邊是同一個 commit，差異會是空的。
- 確認基準真的存在、而且有東西可審（已追蹤檔的差異或還沒追蹤的新檔，至少一項），才開始審；做法見文末〈這關結束時〉。
- 兩條軸**分開審、分開報**：
  - **Standards 軸**：程式的寫法合不合規範（repo 有規範文件就照文件，沒有就用下面的 smell 基線）。
  - **Spec 軸**：程式做的是不是規格書要的東西（少做了什麼、多做了什麼、做錯了什麼）。
- **兩軸之間不重新排序**：每一軸自己列發現、自己標出最嚴重的一項，不合成一份總排名。
- **兩軸都不是在抓一般的 bug**（例如兩邊同時寫入、漏掉空值）：沒有發現，不等於程式沒有 bug。這句寫進報告，學員想抓 bug 就另外做一輪。
- 每個發現都要附證據：引用 diff 的片段或規格書的原文；拿不出證據的只能算意見，不算發現。
- 審查是評析，不是挑毛病：做得好的地方也要講出來（報告裡每一軸發現清單的後面，寫一兩行查過而且做對的地方）。
- 這關要交：審查報告，以及決定哪些發現要回第 4 關修。

## 這關用的三個思考習慣

- **#批判 (#critique)**：批判是中立、深入的拆解，不是攻擊。對程式做細讀：論證（這段邏輯憑什麼成立）、結構（模組怎麼切、對日後維護有什麼影響）、預設（有哪些沒說出口的假設，例如「工具一定回傳合法的 JSON」），優點和弱點並排列出。目的是看清全貌，不是找碴。
- **#證據基礎 (#evidencebased)**：讀者每讀到一個發現，都會想問「你怎麼知道？」，所以答案要就地附上——那段 hunk、規格書的那一行。還要主動找反證：這個「問題」會不會其實是 repo 規範允許的寫法？
- **#偏誤緩解 (#biasmitigation)**：先認出偏誤：一個人審，很容易被光環效應帶走（程式寫得乾淨，就以為也做對了事），或讓一軸的印象蓋過另一軸。對策是**從流程下手**：兩軸各自獨立審、證據各自成立、彼此不排名。寫法合規但做錯了事，是 Standards 過、Spec 不過；事情做對了但寫得亂，是 Spec 過、Standards 不過——兩種情況都得浮上檯面。

## Smell 檢查（Standards 軸的基線）

repo 有自己的規範時以 repo 為準；工具已經自動擋掉的項目就跳過。每一條都是提醒你判斷的線索，不是非照做不可的規定。以下是 Fowler《Refactoring》第 3 章的 12 條，每條寫成「症狀 → 處理方式」：

- **神秘命名**：從名稱看不出它做什麼、裝什麼 → 改名；想不出一個老實的名字，通常代表設計本身就不清楚
- **重複程式碼**：同一段邏輯在好幾個地方出現 → 抽出共用的部分，讓各處都去呼叫它
- **功能嫉妒**：某個方法動用別人的資料，比動用自己的還多 → 把方法搬到那些資料所在的地方
- **資料泥團**：同一組欄位或參數老是成群出現 → 包成一個型別
- **基本型別執念**：拿字串、數字這類基本型別硬扛領域概念 → 替這個概念做一個專屬的小型別
- **重複的分支**：同一種 switch／if 判斷散落在好幾處 → 改用多型，或共用一張對照表
- **散彈式修改**：改一個邏輯要同時動好幾個檔案 → 收攏到同一個模組
- **發散式修改**：一個模組會因為好幾個不相干的理由被修改 → 拆開，讓一個模組只對應一種變動原因
- **預留的通用性**：為了還不存在的需求先加了抽象層 → 刪掉，等需求真的出現再說
- **過長訊息鏈**：呼叫端得一路串著好幾個物件才拿到東西 → 改成第一個物件上的一個方法
- **中間人**：整個類別幾乎只負責轉手 → 拿掉它，直接呼叫真正的目標
- **被拒絕的遺產**：子類別對繼承來的東西大半用不到 → 改用組合

## 教練說法示範

> 依據 #偏誤緩解 (#biasmitigation)：這份 diff 命名清楚、測試也全綠，很容易讓人想直接放行——這正是光環效應會發生的地方，所以兩軸要分開看。Spec 軸拿規格書逐條對照，發現第 3 條 User Story（每週寄出彙整報告）根本沒有實作。寫得漂亮不代表做對了事，這一條要回第 4 關補上。

## 這關結束時

- 用 `git rev-parse --verify '<fixed-point>^{commit}'` 確認基準存在。還沒有任何 commit 時，基準改用 `git hash-object -t tree /dev/null` 印出的空樹：這裡的檢查換成 `^{tree}`，下面第一條拿掉 `--merge-base`，commit 清單寫「沒有」。要審的變更用兩條指令取得：
  - `git -c core.quotePath=false diff --merge-base <fixed-point> -- ':/' ':(top,exclude,glob)**/.agent-flow/**'`：從分岔點到目前工作目錄，已 commit、已 staged、還沒 staged 的都在內。
  - `git -c core.quotePath=false ls-files --others --full-name --exclude-standard -- ':/' ':(top,exclude,glob)**/.agent-flow/**'`：還沒被 Git 追蹤的新檔，第一條看不到。
  - `-c core.quotePath=false` 和後面那串路徑都要照抄。少了前者，中文檔名會被印成 `\346\226…` 這種打不開的代碼。`':/'` 指整個 repo，少了它，學員專案只是 repo 裡的子資料夾時，第二條會漏掉外面的新檔；後半段拿掉進度資料夾，因為 `state.json` 一直在變，留著它清單就永遠不會是空的。
  - repo 有 `.gitmodules` 時，submodule 裡面改了什麼，上面兩條都看不到內容。第一條印出 `Subproject commit 舊 → 新` 的，和 `git status --short` 列出來的，都要進它的資料夾把兩條再跑一次；那裡的 `<fixed-point>` 換成在外層執行 `git rev-parse "$(git merge-base <fixed-point> HEAD):<submodule 路徑>"` 印出的提交，外層的提交編號在裡面不能用；在裡面跑第一條時拿掉 `--merge-base`，不然 submodule 退回舊提交或換到別條分支時，會看不到差異。路徑從 repo 根目錄算起，所以外層這幾條都在根目錄跑。印不出來，代表它是基準之後才加進來的，裡面的檔全部都要審。
  - 第一條報 `multiple merge bases found`（兩條分支互相合併過）時，拿掉 `--merge-base`，把 `<fixed-point>` 換成 `git merge-base <fixed-point> HEAD` 印出的提交再跑。這時清單可能多出幾個其實是另一條分支改的檔，交代子代理時講一聲。
- 兩條都是空的、也沒有 submodule 變更，就停在這裡，不派子代理。清單裡有看起來和這次無關的檔，先問學員要不要排除；排除了哪些、為什麼，要寫進報告，多做的功能常常就藏在這種檔裡。用 `git log <fixed-point>..HEAD --oneline` 列出這段的 commit；工作全部還沒 commit 時它是空的，不算錯。
- **同時派出兩個子代理（subagent）**，各自從全新的 context 開始，不帶入這段對話。交代的內容：
  - 兩軸都要有：repo 根目錄的完整路徑、上面兩條變更指令（有 submodule 變更時，連同要進去跑的資料夾和那裡的基準）、commit 清單，以及一句「這次審查由你自己做完，不再派子代理，也不呼叫審查類的 skill」。少了這句，子代理可能又叫出審查流程，一層一層派下去。還要講明每個發現都附證據（檔案、行號、引用的片段），並標出這一軸最嚴重的一項。另加一句「要實際執行程式時用 `python3 -B` 或在暫存複本裡跑，不在學員專案留下任何檔案」：審查是唯讀的，留下的 `__pycache__` 這類檔會混進下一次的變更清單。
  - Standards 軸另外要有：repo 裡每一份規定程式寫法的檔案（有 `CODING_STANDARDS.md`、`CONTRIBUTING.md` 就一定要列，第 3 關可能剛產生過一份），加上整份 smell 基線。違反文件的要寫出哪一份的哪一條；smell 只算判斷，不算違規。講明除了你列給它的規範檔，`.agent-flow/` 裡的東西（規格、票、進度）都不讀，也不評論規格做到沒有：不寫的話，它會自己去翻規格，兩軸就混在一起了。
  - Spec 軸另外要有：`.agent-flow/spec.json` 的內容，或 `state.json` 的 `spec_path` 指到的那份規格。要它找三種：少做或只做一半、沒要求卻做了、看起來做了其實做錯。也要交代這次涵蓋哪幾張票（`.agent-flow/tickets/` 的檔名，以及 `state.json` 的 `tickets_done`；沒有這一欄就先照各票的勾選和 commit 補齊），還沒做的票寫成「後續票」，不算少做；只拿整份規格對照時，每張還沒動工的票都會被報成缺漏。
  - 兩樣規格都沒有（直接從這關進來）時，先問學員規格或需求寫在哪裡；他說沒有，Spec 軸就不派，報告那一節寫「沒有規格可對照」，不要從程式反推需求。
  - 回報不設字數上限，一條發現寫一項，最後用一兩行列出查過而且做對的地方，不寫開場和總結；設了上限，變更一大就會悄悄漏掉後面的發現。
  - **Codex adapter**：用 `spawn_agent` 派兩個唯讀子代理，不帶入對話的參數依工具版本是 `fork_turns` 設 `none` 或 `fork_context` 設 `false`。
  - **Claude adapter**：用 `Agent` 工具派兩個子代理（用 `general-purpose`；`Explore` 只讀片段，不適合審查），要放在同一則訊息裡送出才會平行執行。
  - **AntiGravity adapter**：用 `invoke_subagent` 派兩個子代理；當前版本沒有這個工具，就照下一條備案。
- **環境沒辦法平行派子代理時（fallback）**：改成依序跑，但**兩軸的獨立性不能讓步**——先把一軸完整審完、結論寫下來，才開始另一軸，而且後一軸的判斷不可以受前一軸的結論影響。要守住的是互不汙染，平行只是手段。
- **驗證（三個 Agent 同一份標準）**：`review-report.md` 一定要分成兩節，每一軸各自附證據、各自標出最嚴重的一項，而且沒有跨軸合併的排名；做不到，這一關就不算過，不會因為換了 Agent 就放寬。
- 派出去的回報全部收到才整理；子代理在背景跑時就等，不替還沒回來的那一軸寫結論。整理成 `.agent-flow/review-report.md`：兩節原樣並列、不合併排名，每一軸最後用一行總結；同時更新 `state.json`：報告寫好就把 `review_report` 記成檔名，學員決定要修的發現在報告裡逐條標「要修」「已修」「不修」，沒有「要修」的了，才把第 5 關記成 completed。
- 明白問學員：「哪些發現要回第 4 關修？修好之後可以再找我複審一次。」動手修之前，先打開那條發現引用的程式或規格，確認屬實再改。複審幾乎每次都會再冒出新的意見，屬實的修完、檢查重跑通過就停，不要追到零發現。
- 所有票都做完、第 5 關也完成後，**主動問要不要打包**（還有票沒做，或還有發現要回去修，就先回第 4 關，不問這句）：「五關都走完了，要不要把整個流程打包成一份 PRD？」——學員同意才做（見 `06-package.md`）。
AGENT_LAZYPACK_AGENT_DEV_COACH_REFERENCES_05_REVIEW_MD_829D8C6BCF

# agent-dev-coach/references/06-package.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-dev-coach/references/06-package.md")"
cat > "{{SYNC_ROOT}}/skills/agent-dev-coach/references/06-package.md" <<'AGENT_LAZYPACK_AGENT_DEV_COACH_REFERENCES_06_PACKAGE_MD_D6391310FA'
<!-- 工具，不算關卡｜PRD 打包｜v1.2 -->

# PRD 打包

**這不是第六關，而是隨時都能用的匯出工具。** 五關負責「陪學員把事情想清楚」，打包負責「把想清楚的東西寫成別人接得下去的文件」。它不是教練關卡，所以不點名任何思考習慣（HC），只忠實整理已經產出的內容。

## 動手前先對一次

- **只用已經存在的內容**：拷問紀錄、規格、票、審查報告，有什麼就寫什麼。
- **絕不編造**：哪一欄沒有資料，就寫 `[待補充]`，並在文末的「缺口清單」列出還沒談到的部分。
- 隨時都能跑，不要求五關走完；只走完第 1 關也能打包，內容自然少一些。
- 不改動學員的決定：以他原本的意思為準，只整理結構、修飾文字。
- 每個決定盡量註明出處（來自哪一關），讓讀者可以回頭查證。
- 產出之後告訴學員：這份可以直接交給合作夥伴、主管，或接手的工程師看。

## 什麼時候會用到

1. **學員自己開口**：「打包」「轉成 PRD」「產出需求文件」「整理成一份 md」。
2. **所有票做完、第 5 關也完成後**，主動問一次：「要不要把整個流程打包成一份 PRD？」
3. **學員中途想收工**：任何一關結束時說「先到這裡」，主動提議打包，把進度存下來。

## 每一份來源填進哪幾章

| 取材來源 | 填進 PRD 的章節（編號對應下方結構） |
|---|---|
| 拷問紀錄 `grill-log.md` 的決策清單 | 1 問題與背景、2 目標、3 使用者情境 |
| 規格 `spec.json`（學員自己帶規格進來的，改讀 `state.json` 的 `spec_path` 那一份） | 4 功能範圍、5 使用者故事與驗收標準 |
| 拷問紀錄加上規格 | 6 技術與邊界：工具權限、資料與隱私、模型與成本 |
| 切好的票 `tickets/` | 7 開發任務 |
| 審查報告 `review-report.md` | 8 風險與已知問題 |
| 各關標記的 `[待決]` | 9 待決事項（全部彙整） |

## PRD 的固定結構

```markdown
# <agent 名稱> PRD
> 一句話定位：這個 agent 幫（誰）解決（什麼問題）

## 1. 問題與背景
現況痛點、為什麼現在要做

## 2. 目標與成功標準
可驗證的標準（做到什麼程度算成功）

## 3. 使用者與使用情境
誰用、何時用、多頻繁

## 4. 功能範圍
### 要做
### 明確不做（Out of Scope）

## 5. 使用者故事與驗收標準
每則：作為<角色>，我要<行為>，以便<價值>；驗收：<可檢驗條件>

## 6. 技術與邊界
工具與權限（能動什麼、絕不能動什麼）、資料來源與隱私、
記憶與狀態、模型與成本／延遲預算、部署與安全邊界

## 7. 開發任務
依票列出，標順序與相依

## 8. 風險與已知問題

## 9. 待決事項
`[待決]` 彙整，每項註明卡在哪、需要誰決定

## 附錄：決策紀錄
關鍵決策「問題→決定→理由」，標明來自哪一關
```

## 這個工具完成時

- 讀 `.agent-flow/` 裡現有的四種來源：拷問紀錄 `grill-log.md`、規格 `spec.json`（或 `spec_path` 那一份）、票 `tickets/`、審查報告 `review-report.md`；缺哪一份就略過，並記進缺口清單。
- 產出寫到 `.agent-flow/PRD-<slug>.md`，slug 用 agent 的名稱；已經有同名檔時改加日期後綴，舊版一律不覆蓋。
- 在 `.agent-flow/state.json` 記下這次打包的時間，以及用到了哪些來源檔。
- 回報學員：檔案路徑、收錄了哪幾關的內容、缺口清單有幾項。
AGENT_LAZYPACK_AGENT_DEV_COACH_REFERENCES_06_PACKAGE_MD_D6391310FA

# agent-dev-coach/references/spec.schema.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-dev-coach/references/spec.schema.json")"
cat > "{{SYNC_ROOT}}/skills/agent-dev-coach/references/spec.schema.json" <<'AGENT_LAZYPACK_AGENT_DEV_COACH_REFERENCES_SPEC_SCHEMA_JSON_4E142788CC'
{
  "$schema": "https://json-schema.org/draft/2020-12/\u0073chema",
  "$comment": "上一行網址裡的 \\u0073 就是字母 s，解析後是標準的 2020-12 方言網址。欄位與關鍵字的書寫順序可調，鍵名、必填、型別與數值限制不得更動：學員手上既有的 spec.json 都依這份檢查。",
  "$id": "agent-spec.schema.json",
  "additionalProperties": false,
  "description": "五關教練在第 2 關產出、第 3 到 5 關回頭查的單一資料檔。render_agent_spec.py 依它排版成 HTML，validate_agent_spec.py 依它驗收。",
  "required": [
    "meta", "problem_statement", "solution",
    "implementation_decisions", "user_stories",
    "testing_decisions", "success_criteria", "constraints",
    "out_of_scope", "risks_assumptions"
  ],
  "title": "第 2 關交付的 agent 規格書（spec.json）",
  "properties": {
    "meta": {
      "title": "封面資訊",
      "additionalProperties": false,
      "description": "專案名、關卡、版本與建立時間，HTML 的標題列和進度卡都從這裡取值；pending_decisions 是唯一的選填欄位。",
      "required": ["project_name", "stage", "created_at", "version"],
      "properties": {
        "project_name": { "title": "專案名稱", "type": "string", "minLength": 1 },
        "stage": { "title": "關卡編號，規格書固定是 2", "type": "integer", "const": 2 },
        "version": {
          "title": "規格版本",
          "description": "小寫 v 加主、次版號，例如 v1.0、v2.3。",
          "type": "string",
          "pattern": "^v\\d+\\.\\d+$"
        },
        "created_at": { "title": "建立時間", "description": "寫成 YYYY-MM-DD HH:MM。", "type": "string" },
        "pending_decisions": {
          "title": "帶進規格的待決事項",
          "description": "第 1 關標成 [待決]、學員明白表示可以先不決定的項目才放這裡；HTML 進度卡會逐條列出。",
          "type": "array",
          "items": { "type": "string" }
        }
      },
      "type": "object"
    },
    "problem_statement": {
      "title": "問題陳述",
      "description": "站在使用者的位置寫：現在卡在哪、痛在哪。至少 20 個字元。",
      "type": "string",
      "minLength": 20
    },
    "solution": {
      "title": "解法",
      "description": "同樣用使用者看得到的結果來寫，一段話講完 agent 會替他做什麼。至少 20 個字元。",
      "type": "string",
      "minLength": 20
    },
    "user_stories": {
      "title": "使用者故事",
      "minItems": 3,
      "description": "至少三條，每條拆成角色、想要的功能、得到的好處三格。",
      "type": "array",
      "items": {
        "title": "一條故事",
        "additionalProperties": false,
        "description": "HTML 會組成「作為（角色），我想要（功能），因為（好處）」。",
        "required": ["actor", "feature", "benefit"],
        "$comment": "三格都必填，沒有其他欄位。",
        "properties": {
          "actor": { "title": "角色：誰在用", "type": "string" },
          "feature": { "title": "功能：他想要 agent 做的事", "type": "string" },
          "benefit": { "title": "好處：做到之後他得到什麼", "type": "string" }
        },
        "type": "object"
      }
    },
    "implementation_decisions": {
      "title": "實作決策",
      "additionalProperties": false,
      "description": "只記下已拍板的選擇，不放檔案路徑或程式碼片段（原型片段的例外見 references/02-spec.md）。other_decisions 之外的七項都必填。",
      "required": [
        "runtime", "model_provider",
        "permissions", "tools",
        "data_sources", "secrets", "memory_state"
      ],
      "$comment": "工具清單裡只有 side_effects 是選填。",
      "properties": {
        "runtime": { "title": "執行環境", "description": "例如本機指令列、常駐伺服器或 serverless 函式。", "type": "string" },
        "model_provider": { "title": "模型與供應商", "description": "主力模型和出狀況時的備援。", "type": "string" },
        "tools": {
          "title": "工具清單",
          "type": "array",
          "items": {
            "title": "一個工具",
            "additionalProperties": false,
            "description": "名稱與用途必填；會改變外部狀態的工具要另外寫 side_effects。",
            "required": ["name", "purpose"],
            "properties": {
              "name": { "title": "工具名稱", "type": "string" },
              "purpose": { "title": "這個工具負責什麼", "type": "string" },
              "side_effects": { "title": "副作用", "description": "它會改動什麼：寫檔、寄信、打外部 API 等。", "type": "string" }
            },
            "type": "object"
          }
        },
        "permissions": { "title": "權限邊界", "description": "agent 可以碰的範圍，以及無論如何都不能碰的東西。", "type": "string" },
        "data_sources": { "title": "資料來源", "items": { "type": "string" }, "type": "array" },
        "secrets": { "title": "金鑰管理", "description": "金鑰放在哪、怎麼注入（環境變數或密鑰管理服務）；不可寫死在程式裡。", "type": "string" },
        "memory_state": { "title": "記憶與狀態", "description": "跨對話要記住什麼；完全不記就寫「無狀態」。", "type": "string" },
        "other_decisions": { "title": "其他決策", "items": { "type": "string" }, "type": "array" }
      },
      "type": "object"
    },
    "testing_decisions": {
      "title": "測試決策",
      "additionalProperties": false,
      "description": "確定性測試與模型評估分開寫；seams 選填。兩種驗證的分工見 references/04-implement.md。",
      "required": ["deterministic_tests", "eval_plan"],
      "$comment": "seams 留空時 HTML 不顯示這一列。",
      "properties": {
        "deterministic_tests": { "title": "確定性測試", "description": "工具、解析器、狀態機怎麼測；只看對外行為，不綁實作細節。", "type": "string" },
        "eval_plan": { "title": "模型評估計畫", "description": "評估集從哪來、幾筆、通過門檻多少。", "type": "string" },
        "seams": {
          "title": "測試縫",
          "description": "第 3 關議定的切入點，例如工具邊界、prompt 與程式碼的交界。",
          "items": { "type": "string" },
          "type": "array"
        }
      },
      "type": "object"
    },
    "constraints": {
      "title": "限制條件",
      "additionalProperties": false,
      "description": "解法必須守住的邊界，成本與延遲都寫成數字；其他限制放 other_constraints。",
      "required": ["cost_latency_budget", "deployment_target", "safety_boundaries"],
      "properties": {
        "cost_latency_budget": { "title": "成本與延遲預算", "description": "一次任務最多花多少錢、最久等幾秒。", "type": "string" },
        "safety_boundaries": { "title": "安全邊界", "description": "怎麼擋 prompt injection、工具回傳信任到什麼程度、個資怎麼處理。", "type": "string" },
        "deployment_target": { "title": "部署目標", "type": "string" },
        "other_constraints": { "title": "其他限制", "items": { "type": "string" }, "type": "array" }
      },
      "type": "object"
    },
    "success_criteria": {
      "title": "成功標準",
      "minItems": 1,
      "description": "至少一條；每條都要講得出看到什麼結果就算沒達成。",
      "type": "array",
      "items": { "description": "可以被檢驗的一句話，不用模糊的程度詞。", "type": "string" }
    },
    "out_of_scope": { "title": "這次不做", "minItems": 1, "items": { "type": "string" }, "type": "array" },
    "risks_assumptions": { "title": "風險與假設", "minItems": 1, "items": { "type": "string" }, "type": "array" }
  },
  "type": "object"
}
AGENT_LAZYPACK_AGENT_DEV_COACH_REFERENCES_SPEC_SCHEMA_JSON_4E142788CC

# agent-dev-coach/scripts/render_agent_spec.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-dev-coach/scripts/render_agent_spec.py")"
cat > "{{SYNC_ROOT}}/skills/agent-dev-coach/scripts/render_agent_spec.py" <<'AGENT_LAZYPACK_AGENT_DEV_COACH_SCRIPTS_RENDER_AGENT_SPEC_PY_778DD6355D'
#!/usr/bin/env python3
"""第 2 關：把 spec.json 套進樣板，寫出 agent-specification.html 與 manifest.json。

學員寫的每一段文字都先做 HTML 跳脫，只會被當成內容顯示。選填欄位沒寫或只有空白時，
畫面上顯示 [待補充]，腳本不替學員補任何內容。

排版前先依 skill 內附的 spec.schema.json 檢查形狀（只看型別，例如 risks_assumptions
寫成一段文字而不是清單）與落單的代理字元（例如 \\ud83d），有問題就印 FAIL、不寫任何檔；
少欄位這類內容問題照常排版成 [待補充]，交給 validate_agent_spec.py 回報。spec.json 可以帶 BOM。

樣板預設取這支腳本所屬 skill 根目錄下的 assets/agent_spec_template.html，所以從學員
專案的任何工作目錄，用絕對路徑呼叫都找得到樣板；只有要換樣板時才需要 --template（驗收時
validate_agent_spec.py 也要用 --template 指同一份）。排好的頁面在寫檔前用 validate_agent_spec.py
的 html_problems 檢查一次（和驗收同一個函式，樣板本身也一起檢查）：樣板有註解、script、iframe、
link、svg、on* 屬性、style 屬性、http-equiv、不是 # 開頭的 href、帶 scheme 的網址或會載入東西的
CSS，或頁面寫法驗收一定會擋（例如樣板用了單引號屬性），都 FAIL、不寫檔。

兩個輸出檔都先寫進同資料夾的暫存檔，兩個都寫好才依序換上；manifest.json 換不上時，頁面還原成
原本的內容（原本沒有就刪掉），失敗訊息照實際狀態寫。

用法（在學員專案根目錄）：
  python3 <skill-root>/scripts/render_agent_spec.py --output-dir .agent-flow --input .agent-flow/spec.json
輸出一律是 UTF-8。結束代碼：0 成功；1 樣板或 schema 檔讀不進來、spec.json 讀不進來或形狀不對、
輸出資料夾建不起來或寫不進去（都印 FAIL，不出現 traceback）；2 參數寫錯（argparse 印用法）。
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
import tempfile
from argparse import ArgumentParser
from html import escape
from pathlib import Path

GAP = "[待補充]"
OUTPUT_NAME = "agent-specification.html"
BUNDLED_TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "agent_spec_template.html"

# 讀檔、形狀檢查與 UTF-8 輸出共用同資料夾的驗收腳本；不在 skill 資料夾留下 __pycache__。
sys.dont_write_bytecode = True
_loader = importlib.util.spec_from_file_location(
    "validate_agent_spec", Path(__file__).resolve().parent / "validate_agent_spec.py")
checks = importlib.util.module_from_spec(_loader)
_loader.loader.exec_module(checks)


def show(value) -> str:
    """一格內容：None 或空白字串顯示 [待補充]，其餘轉成字串後跳脫。

    大括號也換成字元實體：學員寫到提示詞樣板的 {user_input} 時，不會被當成本樣板的記號，
    瀏覽器上看到的仍是大括號。
    """
    blank = value is None or (isinstance(value, str) and value.strip() == "")
    return escape(GAP if blank else str(value)).replace("{", "&#123;").replace("}", "&#125;")


def bullet_list(entries) -> str:
    """一串 <li>；全部空白就只放一個 [待補充]。"""
    kept = [entry for entry in entries or [] if str(entry).strip()]
    if not kept:
        return "<li>" + escape(GAP) + "</li>"
    return "".join("<li>" + show(entry) + "</li>" for entry in kept)


def labelled(label: str, body: str) -> str:
    """帶粗體標籤的一列，body 必須已經是安全的 HTML。"""
    return '<div class="kv"><b>' + escape(label) + "</b>：" + body + "</div>"


def labelled_text(label: str, value) -> str:
    return labelled(label, show(value))


def labelled_list(label: str, entries) -> str:
    return labelled(label, "<ul>" + bullet_list(entries) + "</ul>")


def stories_html(stories) -> str:
    if not stories:
        return "<li>" + escape(GAP) + "</li>"
    rows = []
    for story in stories:
        who, want, why = (show(story.get(k)) for k in ("actor", "feature", "benefit"))
        rows.append(f"<li>作為 <b>{who}</b>，我想要 {want}，因為 {why}</li>")
    return "".join(rows)


def tool_row(tool) -> str:
    note = tool.get("side_effects")
    tail = f"（副作用：{show(note)}）" if note else ""
    return f"<li><b>{show(tool.get('name'))}</b>：{show(tool.get('purpose'))}{tail}</li>"


def implementation_html(block) -> str:
    block = block or {}
    tools = block.get("tools") or []
    sources = "、".join(item for item in (block.get("data_sources") or []) if str(item).strip())
    html_parts = [
        labelled_text("Runtime", block.get("runtime")),
        labelled_text("模型與供應商", block.get("model_provider")),
        labelled("工具", "<ul>" + "".join(map(tool_row, tools)) + "</ul>") if tools else labelled_text("工具", None),
        labelled_text("權限邊界", block.get("permissions")),
        labelled_text("資料來源", sources or None),
        labelled_text("金鑰管理", block.get("secrets")),
        labelled_text("記憶與狀態", block.get("memory_state")),
    ]
    if block.get("other_decisions"):
        html_parts.append(labelled_list("其他決策", block["other_decisions"]))
    return "".join(html_parts)


def testing_html(block) -> str:
    block = block or {}
    html_parts = [
        labelled_text("確定性測試", block.get("deterministic_tests")),
        labelled_text("Eval 計畫", block.get("eval_plan")),
    ]
    if block.get("seams"):
        html_parts.append(labelled_list("測試縫", block["seams"]))
    return "".join(html_parts)


def constraints_html(block) -> str:
    block = block or {}
    html_parts = [
        labelled_text("成本與延遲預算", block.get("cost_latency_budget")),
        labelled_text("安全邊界", block.get("safety_boundaries")),
        labelled_text("部署目標", block.get("deployment_target")),
    ]
    if block.get("other_constraints"):
        html_parts.append(labelled_list("其他限制", block["other_constraints"]))
    return "".join(html_parts)


def fill(template: str, spec: dict, pending: list) -> str:
    """依固定順序逐一字串取代；內容裡的大括號在 show() 已換掉，不會被後面的記號誤換。"""
    head = spec.get("meta") or {}
    impl = implementation_html(spec.get("implementation_decisions"))
    tests = testing_html(spec.get("testing_decisions"))
    limits = constraints_html(spec.get("constraints"))
    filled_in_order = (
        ("project_name", show(head.get("project_name"))),
        ("version", show(head.get("version"))),
        ("created_at", show(head.get("created_at"))),
        ("problem_statement", show(spec.get("problem_statement"))),
        ("solution", show(spec.get("solution"))),
        ("user_stories_items", stories_html(spec.get("user_stories"))),
        ("implementation_items", impl),
        ("testing_items", tests),
        ("constraints_items", limits),
        ("success_criteria_items", bullet_list(spec.get("success_criteria"))),
        ("out_of_scope_items", bullet_list(spec.get("out_of_scope"))),
        ("risks_items", bullet_list(spec.get("risks_assumptions"))),
        ("pending_items", show("、".join(pending) if pending else "無")),
    )
    page = template
    for slot, markup in filled_in_order:
        page = page.replace("{" + slot + "}", markup)
    return page


def pending_of(spec: dict) -> list:
    return (spec.get("meta") or {}).get("pending_decisions") or []


def render_page(template: str, spec: dict) -> str:
    """把 spec 排成整頁 HTML。validate_agent_spec.py 核對頁面時也呼叫這裡，兩邊不各寫一套。"""
    return fill(template, spec, pending_of(spec))


def main() -> int:
    checks.use_utf8_output()
    cli = ArgumentParser(description="把 .agent-flow/spec.json 排版成 agent-specification.html")
    cli.add_argument("--input", required=True, help="spec.json 路徑")
    cli.add_argument("--template", default=str(BUNDLED_TEMPLATE),
                     help="HTML 樣板；省略時用 skill 內附的 assets/agent_spec_template.html")
    cli.add_argument("--output-dir", required=True, help="輸出資料夾，不存在會自動建立")
    opts = cli.parse_args()

    template, template_error = checks.read_text(Path(opts.template), "樣板檔")
    spec_file = Path(opts.input)
    spec, error = checks.read_json(spec_file, "spec.json")
    rules, schema_error = checks.read_json(checks.BUNDLED_SCHEMA, "schema 檔")
    problems = [message for message in (template_error, error, schema_error) if message]
    if not problems:
        problems = ["spec.json 形狀不對，排版前先改：" + issue
                    for issue in checks.shape_problems(spec, rules) + checks.lone_surrogates(spec)]
    if problems:
        return fail(problems)
    page = render_page(template, spec)
    checked = checks.html_problems(page, template)
    if checked:
        return fail(["排出來的頁面過不了驗收，沒有寫檔：" + issue for issue in checked])
    record = {
        "project_name": (spec.get("meta") or {}).get("project_name"),
        "stage": 2,
        "outputs": [OUTPUT_NAME, spec_file.name],
        "pending_decisions": pending_of(spec),
    }
    manifest_text = json.dumps(record, indent=2, ensure_ascii=False)

    target_dir = Path(opts.output_dir)
    try:
        target_dir.mkdir(parents=True, exist_ok=True)
    except OSError as err:
        return fail([f"輸出資料夾建不起來（{err.strerror}，可能是同名的檔案）：{target_dir}"])
    page_file = target_dir / OUTPUT_NAME
    problem = write_pair(page_file, page, target_dir / "manifest.json", manifest_text)
    if problem:
        return fail([problem])
    print(f"OK {page_file}")
    return 0


def fail(problems: list[str]) -> int:
    for problem in problems:
        print("FAIL " + problem, file=sys.stderr)
    return 1


def write_temp(target: Path, data: bytes) -> str:
    """把內容寫進 target 同資料夾的暫存檔（權限照一般新檔），回傳暫存檔路徑。"""
    handle, temp = tempfile.mkstemp(dir=target.parent, prefix="." + target.name + ".", suffix=".tmp")
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(data)
        mask = os.umask(0)
        os.umask(mask)
        os.chmod(temp, 0o666 & ~mask)  # mkstemp 只給本人讀寫，改回一般新檔的權限
    except BaseException:
        discard(temp)
        raise
    return temp


def discard(*paths) -> None:
    for path in paths:
        try:
            os.unlink(path)
        except OSError:
            pass


def write_pair(page_file: Path, page: str, manifest_file: Path, manifest_text: str) -> str | None:
    """兩個檔一起換上：兩個暫存檔都寫好，才依序換上頁面與 manifest；manifest 換不上時把頁面
    還原成原本的內容（原本沒有就刪掉新建的）。成功回傳 None，失敗回傳照實際狀態寫的說明。"""
    temps: list[str] = []
    try:
        temps.append(write_temp(page_file, page.encode("utf-8")))
        temps.append(write_temp(manifest_file, manifest_text.encode("utf-8")))
        old_page = page_file.read_bytes() if page_file.exists() else None
    except (OSError, UnicodeError) as err:
        discard(*temps)
        return f"寫不進輸出資料夾（{err}）：{page_file.parent}；原本的兩個檔都沒有被動到"
    try:
        os.replace(temps[0], page_file)
    except OSError as err:
        discard(*temps)
        return f"頁面換不上去（{err}）：{page_file}；原本的兩個檔都沒有被動到"
    try:
        os.replace(temps[1], manifest_file)
    except OSError as err:
        discard(temps[1])
        try:
            if old_page is None:
                page_file.unlink()
                state = "剛建立的頁面已刪掉，輸出資料夾回到原樣"
            else:
                os.replace(write_temp(page_file, old_page), page_file)
                state = "頁面已還原成原本的內容，兩個檔都維持舊版"
        except OSError as undo:
            state = f"頁面已經是新版、manifest.json 還是舊版，頁面也還原不回去（{undo}），請修好後重跑 render"
        return f"manifest.json 換不上去（{err}）：{manifest_file}；{state}"
    return None


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_AGENT_DEV_COACH_SCRIPTS_RENDER_AGENT_SPEC_PY_778DD6355D

# agent-dev-coach/scripts/validate_agent_spec.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-dev-coach/scripts/validate_agent_spec.py")"
cat > "{{SYNC_ROOT}}/skills/agent-dev-coach/scripts/validate_agent_spec.py" <<'AGENT_LAZYPACK_AGENT_DEV_COACH_SCRIPTS_VALIDATE_AGENT_SPEC_PY_ED5D12CA0E'
#!/usr/bin/env python3
"""第 2 關驗收：檢查產出的 agent-specification.html，並可一併檢查 spec.json。

給了 --spec 時，先用同一份樣板在記憶體裡重新排版（呼叫同資料夾 render_agent_spec.py 的
render_page，不另寫一套排版），和頁面逐字比對（換行統一後）；不同就代表頁面不是由這份 spec
產生，或之後被手改過。

HTML 部分另外用白名單檢查，沒給 --spec 時也做：頁面一定是 render 用樣板產生的，所以只收樣板與
render 會產生的東西，其餘一律 FAIL。逐項是：
- 不論樣板寫了什麼都不收：script、iframe、frame、object、embed、applet、link、base、form、svg、
  math、template、noscript 標籤；任何 on* 屬性、srcdoc、attributionsrc、style 屬性；帶 http-equiv
  的 <meta>；href 只收 # 開頭。樣板本身含這些時，報「樣板本身不合格」，白名單不跟著放行。
- 開頭是 <!DOCTYPE html>、結尾是 </html>（不分大小寫）；除了開頭那一個 DOCTYPE，原文裡不准再有
  <! 或 <? 開頭的東西（註解、<![CDATA[、處理指令）。樣板也一樣。
- 標籤只收樣板用到的標籤，加上 render 產生的 <li>、<b>、<ul>、<div class="kv">；render 不產生
  的標籤，數量與先後順序（含結束標籤）都要和樣板一樣，例如 <meta charset> 搬進 <title> 會 FAIL。
- 屬性只收這些標籤在樣板（或 render）裡實際用到的名稱；同一個元素不准重複屬性；src、srcset、
  action、data、poster 這類只收樣板裡的固定值，而樣板裡的固定值只能是相對路徑（// 開頭或帶
  http:、data: 這類 scheme 的，算樣板本身不合格）。
- 樣板的 <style> 不准有 url(、@import、image-set( 或反斜線（CSS 跳脫），有就算樣板本身不合格：
  樣式只能是不載入任何東西的純樣式。
- 每個開始標籤的原文都要是標準寫法（屬性值用雙引號），標籤裡只收可見的 ASCII 與 HTML 的五個
  空白（tab、換行、form feed、CR、空格；不認 \\x0b、\\xa0、全形空白這類），非 void 標籤不准寫成
  <名稱/>；解析出的屬性要和原文逐一相同；每個結束標籤都要是 </名稱>。原文裡 < 的數目，要等於
  html.parser 讀到的開始標籤、結束標籤與 DOCTYPE 的總數（學員的文字 render 時已跳脫成 &lt;）。
- <meta> 只收樣板那幾個固定形態；charset 的 <meta> 要落在檔案前 1024 位元組內（照檔案原本的位元組
  算，含 BOM 與 \\r\\n），值是 UTF-8（不分大小寫）。
- <style> 只能有一個，內容和樣板的 <style> 逐字相同（換行統一後比對）。
- 沒有殘留的 {記號}；頁面還有 [待補充] 時另印一行 NOTE，不影響結束代碼。
樣板預設是 skill 內附的 assets/agent_spec_template.html；render 換了樣板時，這裡用 --template 指同一份。

spec.json 部分（給了 --spec 才做，檔案可以帶 BOM；檔案超過 2 MB、巢狀超過 64 層、整數超過
4300 位數都報 FAIL，位數在轉成數字之前就先數，schema 檔也一樣）：
最外層是物件、十個頂層欄位都在；success_criteria、out_of_scope、risks_assumptions 都是文字清單、
沒有空白條目；success_criteria 至少一條、每條都不含模糊詞（先拿掉「快速鍵」這類例外詞再比對）；
meta.version 完全符合 v主版號.次版號；文字裡沒有落單的代理字元；再依 schema 檔驗一次完整結構。
有 jsonschema 就用它（先檢查 schema 檔本身），沒裝就用內建的檢查（涵蓋 spec.schema.json 用到的全部
關鍵字，pattern 照 JSON Schema 的規則只認 ASCII 數字、$ 不放過結尾換行；換了 schema 而內建檢查看
不懂、type 不是字串或 pattern 編譯不了時報 FAIL，不會略過）。--schema 預設取這支腳本所屬 skill
根目錄下的 references/spec.schema.json，從學員專案的任何工作目錄用絕對路徑呼叫都找得到。

用法（在學員專案根目錄）：
  python3 <skill-root>/scripts/validate_agent_spec.py --spec .agent-flow/spec.json \\
      .agent-flow/agent-specification.html
輸出一律是 UTF-8。每個問題一行，以 FAIL 開頭，結束代碼 1；檔案不存在、不是 UTF-8 或 JSON 壞掉
也一樣印 FAIL、結束代碼 1。全部通過時印 PASS 所有檢查通過，結束代碼 0。參數寫錯時由 argparse
印用法，結束代碼 2。
"""
from __future__ import annotations

import collections
import html
import importlib.util
import json
import re
import sys
from argparse import ArgumentParser
from html.parser import HTMLParser
from pathlib import Path

GAP = "[待補充]"
SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
BUNDLED_SCHEMA = SKILL_ROOT / "references" / "spec.schema.json"
BUNDLED_TEMPLATE = SKILL_ROOT / "assets" / "agent_spec_template.html"

# 成功標準裡出現就退件的詞。比對是單純的子字串比對，回報時依這裡的先後順序列出。
VAGUE_WORDS = (
    # 只講程度、沒有門檻
    "盡量", "儘量", "盡可能", "儘可能",
    # 只講速度
    "快速", "很快", "迅速", "盡快", "儘快", "盡速", "儘速", "更快",
    # 只講品質
    "高品質", "良好", "足夠", "夠好", "優質",
    # 只講數量或頻率
    "很多", "許多", "一些", "大量", "大部分", "大部份", "經常", "常常", "時常", "偶爾", "偶而",
    # 本機補充：相對比較或主觀感受
    "很高", "很低", "要好", "更好", "差不多", "越快越好", "愈快愈好", "越快愈好", "愈快越好",
    "品質好", "有效率", "使用者滿意", "用戶滿意", "客戶滿意",
)
# 含有上面的字、本身卻不是模糊說法的寫法；比對前先換成分隔記號，前後的字才不會接成新的詞。
# 中文沒有斷詞，所以要連前後的字一起看：「允許多人」不是「許多」，「問卷有效率 95%」不是「有效率地」。
NOT_VAGUE = re.compile("|".join((
    "快速鍵", "(?:用|(?<!可)以)快速排序", "快速排序(?:法|演算法)", "加快速度[到至]",
    "好友(?!善)", "要好(?:評|處|幾)", "摘要好了", "品質好壞", "變更(?:好(?=之?後|以後|了)|快[取捷])",
    "滿意(?:度|率|評分|分數|指數|調查|的比例)",
    "最大量", "[放擴]大量測", "大量化(?![學驗])", "大量販店", "[一二三四五六七八九十兩0-9]大部分", "誤差不多於",
    "[允准容]許多",
    "時常(?=[駐見])", "小時常(?!常)", "平時常(?=用)", "(?:非|日|平)常(?=常[見用規])",
    "財經常", "經常[駐門態]", "經常性(?:支出|費用|收入|預算)",
    r"有效率(?=\s*(?:必須|應該|[要需須應])?\s*(?:[:：為是≥>＞0-9]|[在有]\s*[0-9]|達(?!成)|不?[低高大小]於|至少|超過))",
)))

# spec.json 的十個頂層欄位，缺哪個就逐一回報（順序即回報順序）。
TOP_LEVEL_FIELDS = (
    "meta",                       # 封面資訊
    "problem_statement",          # 問題陳述
    "solution",                   # 解法
    "user_stories",               # 使用者故事
    "implementation_decisions",   # 實作決策
    "testing_decisions",          # 測試決策
    "constraints",                # 限制條件
    "success_criteria",           # 成功標準
    "out_of_scope",               # 這次不做
    "risks_assumptions",          # 風險與假設
)

# 這三欄每一條都會變成頁面上的一個項目：必須是文字清單，而且沒有空白條目。
TEXT_LISTS = ("success_criteria", "out_of_scope", "risks_assumptions")
VERSION_FORMAT = re.compile(r"v[0-9]+\.[0-9]+")
LONE_SURROGATE = re.compile(r"[\ud800-\udfff]")
MAX_DEPTH = 64  # spec.json 實際只有 4 層、schema 約 6 層；遠超過的一律當成壞檔
MAX_INT_DIGITS = 4300  # 和 Python 3.11 起讀 JSON 的整數位數上限一致
MAX_JSON_BYTES = 2 * 1024 * 1024  # spec.json 與 schema 實際都只有幾 KB

LEFTOVER_SLOT = re.compile(r"\{[a-z_]+\}")
# HTML 只認這五個空白字元。不能用 \s：Python 3.9 的 html.parser 把 \x0b、\x85、全形空白這類也當空白，
# 會在 </style\x0b> 就結束 <style>，瀏覽器卻不會。
HTML_SPACE = "\t\n\f\r "
WS = "[\t\n\f\r ]"
DOCTYPE = re.compile(f"<!doctype{WS}+html{WS}*>", re.IGNORECASE)
HTML_END = re.compile(f"</html{WS}*>\\Z", re.IGNORECASE)
CANONICAL_START = re.compile(f'<([a-zA-Z][a-zA-Z0-9]*)((?:{WS}+[a-zA-Z][a-zA-Z0-9:-]*="[^"<>]*")*){WS}*(/?)>\\Z')
CANONICAL_ATTR = re.compile(f'{WS}+([a-zA-Z][a-zA-Z0-9:-]*)="([^"<>]*)"')
CANONICAL_END = re.compile(f"</[a-zA-Z][a-zA-Z0-9]*{WS}*>")
TAG_TEXT = re.compile(r"[^\t\n\f\r\x20-\x7e]")  # 標籤原文裡只收可見的 ASCII 與 HTML 空白
VOID_TAGS = ("area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr")
SCHEME = re.compile(r"[a-zA-Z][a-zA-Z0-9+.-]*:")
STYLE_LOADERS = ("url(", "@import", "image-set(", "\\")  # 樣板的 <style> 不准出現（反斜線是 CSS 跳脫）

# 不論樣板寫了什麼都不收：會執行程式、載入外部內容或改寫解析方式的標籤與屬性。
FORBIDDEN_TAGS = ("script", "iframe", "frame", "object", "embed", "applet", "link", "base", "form",
                  "svg", "math", "template", "noscript")
FORBIDDEN_ATTRS = ("srcdoc", "attributionsrc", "style")
# render_agent_spec.py 自己產生的標籤與屬性；這幾個標籤的數量隨學員內容變動。
RENDER_MARKUP = {"li": set(), "b": set(), "ul": set(), "div": {"class"}}
# 值是網址的屬性：只收樣板裡寫好的固定值（樣板沒用到就一律不收）。
FIXED_VALUE_ATTRS = {"src", "srcset", "imagesrcset", "action", "formaction", "data", "poster",
                     "background", "ping", "manifest", "xlink:href"}
CHARSET_WINDOW = 1024

TYPE_NAMES = {"object": "物件 {…}", "array": "清單 […]", "string": "文字", "integer": "整數",
              "number": "數字", "boolean": "true 或 false", "null": "null"}


def use_utf8_output() -> None:
    """主控台不是 UTF-8（例如 Windows 英文版導向檔案）時，中文訊息也印得出來。"""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def size_problem(value) -> str | None:
    """巢狀層數上限，不用遞迴檢查；超過就回傳原因，後面的遞迴檢查才不會因為太深而當掉。"""
    stack = [(value, 1)]
    while stack:
        item, level = stack.pop()
        if isinstance(item, (dict, list)):
            if level > MAX_DEPTH:
                return f"巢狀超過 {MAX_DEPTH} 層，不像是規格檔"
            stack.extend((child, level + 1) for child in (item.values() if isinstance(item, dict) else item))
    return None


def checked_int(digits: str) -> int:
    """json.loads 的 parse_int：先數位數再轉 int。Python 3.9 把很長的數字轉成 int 要二次方時間，
    3.11 起則直接拒絕；這裡兩個版本都在轉換前擋下。"""
    if len(digits) - digits.startswith("-") > MAX_INT_DIGITS:
        raise ValueError("整數位數超過上限")
    return int(digits)


def read_json(path: Path, label: str):
    """讀 JSON 檔，可帶 BOM；回傳 (內容, None)，讀不進來時回傳 (None, 錯誤說明)。"""
    try:
        if path.stat().st_size > MAX_JSON_BYTES:
            return None, f"{label} 超過 {MAX_JSON_BYTES // (1024 * 1024)} MB，不像是規格檔：{path}"
        data = json.loads(path.read_text(encoding="utf-8-sig"), parse_int=checked_int)
    except FileNotFoundError:
        return None, f"{label} 不存在：{path}"
    except UnicodeDecodeError:
        return None, f"{label} 不是 UTF-8 文字：{path}"
    except json.JSONDecodeError as err:
        return None, f"{label} 不是合法的 JSON（第 {err.lineno} 行第 {err.colno} 欄）：{path}"
    except ValueError:  # checked_int 擋下的超長整數
        return None, f"{label} 有 4301 位數以上的整數或其他讀不進來的值：{path}"
    except RecursionError:
        return None, f"{label} 巢狀太深，讀不進來：{path}"
    except OSError as err:
        return None, f"{label} 讀不進來（{err.strerror}）：{path}"
    problem = size_problem(data)
    if problem:
        return None, f"{label} {problem}：{path}"
    return data, None


def read_text(path: Path, label: str):
    """讀 UTF-8 文字檔（可帶 BOM）；回傳 (內容, None)，讀不進來時回傳 (None, 錯誤說明)。"""
    try:
        return path.read_text(encoding="utf-8-sig"), None
    except FileNotFoundError:
        return None, f"{label}不存在：{path}"
    except UnicodeDecodeError:
        return None, f"{label}不是 UTF-8 文字：{path}"
    except OSError as err:
        return None, f"{label}讀不進來（{err.strerror}）：{path}"


def read_page(path: Path):
    """讀頁面原本的位元組（不轉換換行）；回傳 (內容, BOM 位元組數, 錯誤說明)。"""
    try:
        data = path.read_bytes()
    except FileNotFoundError:
        return None, 0, f"HTML 檔不存在：{path}"
    except OSError as err:
        return None, 0, f"HTML 檔讀不進來（{err.strerror}）：{path}"
    bom = 3 if data.startswith(b"\xef\xbb\xbf") else 0
    try:
        return data[bom:].decode("utf-8"), bom, None
    except UnicodeDecodeError:
        return None, 0, f"HTML 檔不是 UTF-8 文字：{path}"


def json_kind(value) -> str:
    if isinstance(value, bool):
        return "true 或 false"
    if isinstance(value, dict):
        return "物件"
    if isinstance(value, list):
        return "清單"
    if isinstance(value, str):
        return "文字"
    if value is None:
        return "null"
    return "數字"


class Markup(HTMLParser):
    """把頁面拆成事件，不做判斷：開始標籤（含原文與結束位置）、開始／結束標籤的先後、宣告、
    其他 <! <? 東西、每個 <style> 的內容。"""

    def __init__(self, page: str):
        super().__init__(convert_charrefs=True)
        self.line_starts = [0] + [hit.end() for hit in re.finditer("\n", page)]
        self.starts: list[tuple] = []
        self.order: list[tuple] = []
        self.ends = 0
        self.decls: list[str] = []
        self.others: list[str] = []
        self.styles: list[str] = []
        self._style: list[str] | None = None

    def here(self) -> int:
        line, column = self.getpos()
        return self.line_starts[line - 1] + column

    def handle_starttag(self, tag, attrs):
        raw = self.get_starttag_text() or ""
        self.starts.append((tag, attrs, raw, self.here() + len(raw)))
        self.order.append(("<", tag))
        if tag == "style":
            self._style = []

    def handle_startendtag(self, tag, attrs):
        raw = self.get_starttag_text() or ""
        self.starts.append((tag, attrs, raw, self.here() + len(raw)))
        self.order.append(("<", tag))

    def handle_endtag(self, tag):
        self.ends += 1
        self.order.append(("</", tag))
        if tag == "style" and self._style is not None:
            self.styles.append("".join(self._style))
            self._style = None

    def handle_data(self, data):
        if self._style is not None:
            self._style.append(data)

    def handle_decl(self, decl):
        self.decls.append(decl)

    def handle_comment(self, data):
        self.others.append("<!--" + data)

    def handle_pi(self, data):
        self.others.append("<?" + data)

    def unknown_decl(self, data):
        self.others.append("<![" + data)


def newlines(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def meta_form(attrs) -> tuple:
    """<meta> 的比對形態：屬性名稱與值，charset 的值不分大小寫。"""
    return tuple(sorted((name, (value or "").lower() if name == "charset" else value or "") for name, value in attrs))


def is_relative_url(value: str) -> bool:
    """只收相對路徑：瀏覽器會先拿掉空白與控制字元、把反斜線當斜線，這裡照做之後，// 開頭或帶
    scheme（http:、data:、javascript: 等）的都不算。"""
    cleaned = re.sub(r"[\x00-\x20\x7f]", "", value).replace("\\", "/")
    return not (cleaned.startswith("//") or SCHEME.match(cleaned))


def tag_text_problems(starts) -> list[str]:
    """開始標籤原文裡的非 ASCII 或控制字元，以及非 void 標籤的 />。"""
    found = []
    for tag, _, raw, _ in starts:
        bad = TAG_TEXT.search(raw)
        if bad:
            found.append(f"<{tag}> 的標籤裡有非 ASCII 或控制字元 {bad.group()!r}")
        shape = CANONICAL_START.match(raw)
        if shape and shape.group(3) and tag not in VOID_TAGS:
            found.append(f"<{tag}/> 只能寫成 <{tag}>（瀏覽器不認非 void 標籤的自閉合）")
    return found


def stray_marks(text: str) -> list[int]:
    """原文裡 <! 與 <? 的位置，開頭那一個 DOCTYPE 除外。"""
    lead = len(text) - len(text.lstrip(HTML_SPACE))
    return [hit.start() for hit in re.finditer(r"<[!?]", text) if not (hit.start() == lead and DOCTYPE.match(text, lead))]


def forbidden_markup(starts) -> list[str]:
    """不論樣板寫了什麼都不收的標籤與屬性。"""
    found = []
    for tag, pairs, *_ in starts:
        if tag in FORBIDDEN_TAGS:
            found.append(f"有 <{tag}> 標籤，規格書一律不收")
        for name, value in pairs:
            if name.startswith("on") or name in FORBIDDEN_ATTRS:
                found.append(f"<{tag}> 有 {name} 屬性，規格書一律不收")
            elif name == "href" and not (value or "").startswith("#"):
                found.append(f"<{tag} href> 只收 # 開頭的頁內錨點：{(value or '')[:40]!r}")
            elif tag == "meta" and name == "http-equiv":
                found.append("有 <meta http-equiv>，規格書一律不收")
    return found


def template_rules(template: str) -> dict:
    """從樣板讀出白名單：標籤數量與順序、各標籤用到的屬性、網址屬性的固定值、<meta> 形態、<style>
    內容；樣板本身不合格的地方放在 problems。"""
    problems = []
    if stray_marks(template):
        problems.append("樣板有註解、<![…]、<?…> 或第二個 <!…> 宣告")
    scan = Markup(template)
    try:
        scan.feed(template)
        scan.close()
    except Exception as err:  # 例如 3.9 的 html.parser 讀到 <![foo bar> 會丟例外
        return {"problems": problems + [f"樣板讀不懂（html.parser：{type(err).__name__}）"]}
    problems += forbidden_markup(scan.starts)
    problems += tag_text_problems(scan.starts)
    for tag, pairs, *_ in scan.starts:
        for name, value in pairs:
            urls = [part.split()[0] for part in (value or "").split(",") if part.strip()] \
                if name.endswith("srcset") else [value or ""]
            if name in FIXED_VALUE_ATTRS and not all(map(is_relative_url, urls)):
                problems.append(f"<{tag} {name}> 只能是相對路徑，不能帶 // 或 scheme：{(value or '')[:40]!r}")
    for style in scan.styles:
        found = [word for word in STYLE_LOADERS if word in style.lower()]
        if found:
            problems.append(f"<style> 裡有 {found}：樣板的樣式不能載入外部資源，也不能用 CSS 跳脫")
    counts = collections.Counter(tag for tag, *_ in scan.starts)
    attrs = collections.defaultdict(set)
    fixed = collections.defaultdict(set)
    for tag, pairs, *_ in scan.starts:
        for name, value in pairs:
            attrs[tag].add(name)
            fixed[(tag, name)].add(value or "")
    for tag, names in RENDER_MARKUP.items():
        attrs[tag] |= names
    return {
        "problems": problems,
        "counts": counts,
        "order": [event for event in scan.order if event[1] not in RENDER_MARKUP],
        "attrs": dict(attrs),
        "fixed": dict(fixed),
        "metas": sorted(meta_form(pairs) for tag, pairs, *_ in scan.starts if tag == "meta"),
        "styles": [newlines(style) for style in scan.styles],
        "lt_in_styles": sum(style.count("<") for style in scan.styles),
    }


def html_problems(page: str, template: str | None = None, leading_bytes: int = 0) -> list[str]:
    """白名單檢查。template 是產生這頁的樣板內容（省略時讀 skill 內附的樣板）；leading_bytes 是
    檔案開頭的 BOM 位元組數，charset 的位置照檔案原本的位元組算。"""
    if template is None:
        template = BUNDLED_TEMPLATE.read_text(encoding="utf-8-sig")
    rules = template_rules(template)
    problems: list[str] = []

    def note(message: str) -> None:
        if message not in problems:
            problems.append(message)

    for message in rules["problems"]:
        note("樣板本身不合格：" + message)
    if "counts" not in rules:
        return problems

    body = page.strip(HTML_SPACE)
    if not DOCTYPE.match(body):
        note("HTML 第一個標記應為 <!DOCTYPE html>")
    if not HTML_END.search(body):
        note("HTML 最後應以 </html> 收尾")
    extra = stray_marks(page)
    if extra:
        line = page.count("\n", 0, extra[0]) + 1
        note(f"頁面有註解、<![…]、<?…> 或第二個 <!…> 宣告（第 {line} 行起），規格書不收")
    for hit in re.finditer("</", page):
        if not CANONICAL_END.match(page, hit.start()):
            note(f"結束標籤寫法不標準（第 {page.count(chr(10), 0, hit.start()) + 1} 行）：{page[hit.start():hit.start() + 20]!r}")
            break

    scan = Markup(page)
    try:
        scan.feed(page)
        scan.close()
    except Exception as err:  # html.parser 在極少數壞標記上會丟例外
        note(f"HTML 解析失敗（{type(err).__name__}）")
        return problems
    # 註解與 <! <? 東西上面已經看原文擋過；解析器讀到的仍算進標記數，計數才對得上。
    seen = len(scan.starts) + scan.ends + len(scan.decls) + len(scan.others)
    expected = page.count("<") - rules["lt_in_styles"] * len(scan.styles)
    if seen != expected:
        note(f"原文有 {page.count('<')} 個 <，解析器只讀到 {seen} 個標記：有東西藏在解析器看不到的地方，"
             "或學員文字裡的 < 沒有跳脫")
    for message in forbidden_markup(scan.starts) + tag_text_problems(scan.starts):
        note("頁面不合格：" + message)

    counts = collections.Counter()
    for tag, pairs, raw, end in scan.starts:
        counts[tag] += 1
        if tag not in rules["attrs"] and tag not in rules["counts"]:
            note(f"頁面有樣板沒有的標籤 <{tag}>")
            continue
        shape = CANONICAL_START.match(raw)
        written = [(name.lower(), html.unescape(value)) for name, value in CANONICAL_ATTR.findall(shape.group(2))] \
            if shape else None
        if written != [(name, value or "") for name, value in pairs]:
            note(f"<{tag}> 的寫法不標準（屬性要用雙引號、原文與解析結果要一致）：{raw[:60]!r}")
        names = [name for name, _ in pairs]
        if len(names) != len(set(names)):
            note(f"<{tag}> 有重複的屬性：{raw[:60]!r}")
        for name, value in pairs:
            value = value or ""
            if name not in rules["attrs"].get(tag, set()):
                note(f"<{tag}> 有樣板沒用到的屬性 {name}")
            elif name in FIXED_VALUE_ATTRS and value not in rules["fixed"].get((tag, name), set()):
                note(f"<{tag} {name}> 只收樣板裡的固定值：{value[:40]!r}")
    for tag, wanted in rules["counts"].items():
        if tag not in RENDER_MARKUP and counts[tag] != wanted:
            note(f"<{tag}> 應該出現 {wanted} 次（和樣板一樣），實際 {counts[tag]} 次")
    if [event for event in scan.order if event[1] not in RENDER_MARKUP] != rules["order"]:
        note("樣板標籤的先後順序被改過（例如 <meta charset> 搬進 <title>），請重跑 render")

    metas = [(meta_form(pairs), raw, end) for tag, pairs, raw, end in scan.starts if tag == "meta"]
    if sorted(form for form, *_ in metas) != rules["metas"]:
        note("<meta> 要和樣板的固定形態一模一樣（charset 與 viewport），不能多也不能少")
    charset = [(form, end) for form, _, end in metas if any(name == "charset" for name, _ in form)]
    if not any(dict(form).get("charset") in ("utf-8", "utf8") for form, _ in charset):
        note("找不到 UTF-8 的 charset 宣告")
    elif any(leading_bytes + len(page[:end].encode("utf-8", "surrogatepass")) > CHARSET_WINDOW for _, end in charset):
        note(f"charset 的 <meta> 要落在檔案前 {CHARSET_WINDOW} 位元組內")

    if len(scan.styles) != len(rules["styles"]):
        note(f"<style> 應該有 {len(rules['styles'])} 個（和樣板一樣），實際 {len(scan.styles)} 個")
    elif [newlines(style) for style in scan.styles] != rules["styles"]:
        note("<style> 的內容和樣板不同，樣式只能用樣板原本那一份")

    leftovers = sorted(set(LEFTOVER_SLOT.findall(page)))
    if leftovers:
        note(f"樣板記號沒有被替換：{leftovers}")
    return problems


def load_renderer():
    """載入同資料夾的 render_agent_spec.py（不在 skill 資料夾留下 __pycache__）。"""
    sys.dont_write_bytecode = True
    loader = importlib.util.spec_from_file_location("render_agent_spec", SCRIPT_DIR / "render_agent_spec.py")
    module = importlib.util.module_from_spec(loader)
    loader.loader.exec_module(module)
    return module


def rerender_problem(page: str, template: str, spec) -> str | None:
    """用同一份樣板與 spec 在記憶體裡重新排版，和頁面逐字比對（換行統一後）。"""
    rules, error = read_json(BUNDLED_SCHEMA, "schema 檔")
    if error:
        return error
    if not isinstance(spec, dict) or shape_problems(spec, rules) or lone_surrogates(spec):
        return "spec.json 形狀不對，沒辦法重新排版來核對頁面；先照上面的問題改好再重跑 render"
    expected = load_renderer().render_page(template, spec)
    if newlines(expected) != newlines(page):
        return "頁面不是由這份 spec 產生，或之後被手改過，請重跑 render"
    return None


# 內建檢查看得懂的 schema 關鍵字；前一組只是說明文字，不影響驗證。
ANNOTATIONS = {"$schema", "$id", "$comment", "title", "description"}
KNOWN_RULES = {"type", "const", "pattern", "minLength", "minItems", "items",
               "properties", "required", "additionalProperties"}


def is_type(value, name: str) -> bool:
    """JSON Schema 的型別判斷；整數不經過 float()，大到 float 放不下的也判得出來。"""
    number = isinstance(value, (int, float)) and not isinstance(value, bool)
    if name == "integer":
        return number and (isinstance(value, int) or value.is_integer())
    return {
        "object": isinstance(value, dict),
        "array": isinstance(value, list),
        "string": isinstance(value, str),
        "number": number,
        "boolean": isinstance(value, bool),
        "null": value is None,
    }.get(name, False)


def same_json(left, right) -> bool:
    """JSON 的相等：true 不等於 1，清單與物件逐項比，1 與 1.0 相等。"""
    if isinstance(left, bool) or isinstance(right, bool):
        return isinstance(left, bool) and isinstance(right, bool) and left == right
    if isinstance(left, dict) or isinstance(right, dict):
        return (isinstance(left, dict) and isinstance(right, dict) and left.keys() == right.keys()
                and all(same_json(left[key], right[key]) for key in left))
    if isinstance(left, list) or isinstance(right, list):
        return (isinstance(left, list) and isinstance(right, list) and len(left) == len(right)
                and all(map(same_json, left, right)))
    return left == right


def ecma_pattern(pattern: str) -> str:
    """JSON Schema 的 pattern 照 ECMA-262：結尾的 $ 不放過最後一個換行，所以換成 \\Z。"""
    if pattern.endswith("$"):
        body = pattern[:-1]
        if (len(body) - len(body.rstrip("\\"))) % 2 == 0:
            return body + r"\Z"
    return pattern


def unsupported_rules(rules, where: str = "(根層級)") -> list[str]:
    """schema 裡內建檢查看不懂或寫錯的規則；有任何一項就不能宣稱驗過。"""
    if not isinstance(rules, dict):
        return [f"{where}: 不是物件形式的規則"]
    found = [f"{where}: {key}" for key in rules if key not in ANNOTATIONS | KNOWN_RULES]
    kind = rules.get("type")
    if "type" in rules and not (isinstance(kind, str) and kind in TYPE_NAMES):
        found.append(f"{where}: type={kind!r}（只收一個型別名稱的字串）")
    if "pattern" in rules:
        try:
            re.compile(ecma_pattern(rules["pattern"]), re.ASCII)
        except (re.error, TypeError, AttributeError) as err:
            found.append(f"{where}: pattern 編譯不了（{err}）")
    for key in ("minLength", "minItems"):
        size = rules.get(key, 0)
        if not (isinstance(size, int) and not isinstance(size, bool) and size >= 0):
            found.append(f"{where}: {key} 不是非負整數")
    required = rules.get("required", [])
    if not (isinstance(required, list) and all(isinstance(name, str) for name in required)):
        found.append(f"{where}: required 不是欄位名稱清單")
    if "additionalProperties" in rules and not isinstance(rules["additionalProperties"], bool):
        found.append(f"{where}: additionalProperties 不是 true／false")
    fields = rules.get("properties", {})
    if not isinstance(fields, dict):
        return found + [f"{where}: properties 不是物件"]
    for name, child in fields.items():
        found += unsupported_rules(child, name if where == "(根層級)" else f"{where}.{name}")
    if "items" in rules:
        found += unsupported_rules(rules["items"], f"{where}[]")
    return found


def builtin_problem(value, rules: dict, where: str = "") -> str | None:
    """沒有 jsonschema 時的替代檢查，回報遇到的第一個錯誤。"""
    here = where or "(根層級)"
    if "type" in rules and not is_type(value, rules["type"]):
        return f"{here}: 應該是{TYPE_NAMES.get(rules['type'], rules['type'])}，現在是{json_kind(value)}"
    if "const" in rules and not same_json(value, rules["const"]):
        return f"{here}: 固定要寫 {json.dumps(rules['const'], ensure_ascii=False)}"
    if isinstance(value, str):
        if len(value) < rules.get("minLength", 0):
            return f"{here}: 至少要 {rules['minLength']} 個字元"
        if "pattern" in rules and not re.search(ecma_pattern(rules["pattern"]), value, re.ASCII):
            return f"{here}: 格式不符 {rules['pattern']}"
    if isinstance(value, list):
        if len(value) < rules.get("minItems", 0):
            return f"{here}: 至少要 {rules['minItems']} 項"
        for index, entry in enumerate(value):
            issue = builtin_problem(entry, rules.get("items", {}), f"{where}.{index}".lstrip("."))
            if issue:
                return issue
    if isinstance(value, dict):
        fields = rules.get("properties", {})
        for name in rules.get("required", []):
            if name not in value:
                return f"{here}: 少了必填欄位 {name}"
        for name, child in value.items():
            if name in fields:
                issue = builtin_problem(child, fields[name], f"{where}.{name}".lstrip("."))
                if issue:
                    return issue
            elif rules.get("additionalProperties") is False:
                return f"{here}: 多了不認得的欄位 {name}"
    return None


def lone_surrogates(value, where: str = "") -> list[str]:
    """JSON 的 \\ud83d 這類落單代理字元：讀得進來，寫成 UTF-8 時卻會失敗。"""
    here = where or "(根層級)"
    if isinstance(value, str):
        hit = LONE_SURROGATE.search(value)
        return [f"{here} 有落單的代理字元 \\u{ord(hit.group()):04x}，請刪掉或換成完整的字"] if hit else []
    found = []
    if isinstance(value, list):
        for index, entry in enumerate(value):
            found += lone_surrogates(entry, f"{where}.{index}".lstrip("."))
    if isinstance(value, dict):
        for name, child in value.items():
            found += lone_surrogates(name, f"{where}.{name!r}（欄位名稱）".lstrip("."))
            found += lone_surrogates(child, f"{where}.{name}".lstrip("."))
    return found


def shape_problems(value, rules: dict, where: str = "") -> list[str]:
    """只看型別（含清單的每一項、物件裡 schema 認得的每個欄位），給 render 排版前用。

    少欄位、太短這類內容問題不在這裡擋：render 會把它們顯示成 [待補充]，交給驗收回報。
    """
    here = where or "(根層級)"
    if "type" in rules and not is_type(value, rules["type"]):
        return [f"{here} 應該是{TYPE_NAMES.get(rules['type'], rules['type'])}，現在是{json_kind(value)}"]
    found = []
    if isinstance(value, list):
        for index, entry in enumerate(value):
            found += shape_problems(entry, rules.get("items", {}), f"{where}.{index}".lstrip("."))
    if isinstance(value, dict):
        fields = rules.get("properties", {})
        for name, child in value.items():
            if name in fields:
                found += shape_problems(child, fields[name], f"{where}.{name}".lstrip("."))
    return found


def schema_problem(spec, schema_file: Path) -> str | None:
    """完整 schema 驗證；只回報第一個錯誤（有 jsonschema 時是它判定最相關的那個）。"""
    rules, error = read_json(schema_file, "schema 檔")
    if error:
        return error
    try:
        import jsonschema  # type: ignore
    except ImportError:
        unknown = unsupported_rules(rules)
        if unknown:
            return f"沒有安裝 jsonschema，內建檢查又看不懂這份 schema 的規則 {unknown}；請先修正 schema 或安裝 jsonschema 再驗"
        issue = builtin_problem(spec, rules)
        return f"schema 不符 @ {issue}" if issue else None
    try:
        jsonschema.validators.validator_for(rules).check_schema(rules)
    except Exception as err:  # SchemaError，或 schema 根本不是物件
        first_line = getattr(err, "message", str(err)).splitlines()[0]
        return f"schema 檔本身寫錯：{first_line}"
    try:
        jsonschema.validate(spec, rules)
    except jsonschema.ValidationError as err:
        steps = getattr(err, "absolute_path", []) or []
        where = ".".join(str(step) for step in steps) or "(根層級)"
        first_line = getattr(err, "message", str(err)).splitlines()[0]
        return f"schema 不符 @ {where}: {first_line}"
    except Exception as err:  # 舊版 jsonschema（如 4.10）的 check_schema 不檢查 pattern，寫壞的正規表示式到這裡才爆
        return f"schema 檔本身寫錯：{str(err).splitlines()[0] if str(err) else type(err).__name__}"
    return None


def vague_words_in(line: str) -> list[str]:
    line = NOT_VAGUE.sub("|", line)
    return [word for word in VAGUE_WORDS if word in line]


def spec_problems(spec, schema_arg: str | None) -> list[str]:
    if not isinstance(spec, dict):
        return ["spec.json 最外層應該是一個物件 {…}"]
    problems = [f"spec.json 少了頂層欄位: {name}" for name in TOP_LEVEL_FIELDS if name not in spec]
    for field in TEXT_LISTS:
        if field not in spec:
            continue
        entries = spec[field]
        if not isinstance(entries, list):
            problems.append(f"{field} 應該是一串文字（清單），現在是{json_kind(entries)}")
            continue
        for number, entry in enumerate(entries, 1):
            if not isinstance(entry, str):
                problems.append(f"{field} 第 {number} 條不是文字（{json_kind(entry)}）")
            elif not entry.strip():
                problems.append(f"{field} 第 {number} 條是空白")
    criteria = spec.get("success_criteria")
    if criteria is None or criteria == []:
        problems.append("success_criteria 至少要有一條")
    for line in criteria if isinstance(criteria, list) else []:
        found = vague_words_in(line) if isinstance(line, str) else []
        if found:
            problems.append(f"成功標準用了模糊詞 {found}: {line}（改成量得出來的說法；若只是前後兩個詞的字剛好連在一起，換個寫法就會過）")
    meta = spec.get("meta")
    version = meta.get("version") if isinstance(meta, dict) else None
    if isinstance(version, str) and not VERSION_FORMAT.fullmatch(version):
        problems.append(f"meta.version 要寫成 v主版號.次版號（例如 v1.0），現在是 {version!r}")
    problems += lone_surrogates(spec)
    if not (schema_arg and Path(schema_arg).is_file()):
        problems.append(f"找不到 schema 檔，完整結構沒有驗到：{schema_arg}")
    else:
        issue = schema_problem(spec, Path(schema_arg))
        if issue:
            problems.append(issue)
    return problems


def main() -> int:
    use_utf8_output()
    cli = ArgumentParser(description="驗收第 2 關的 agent-specification.html 與 spec.json")
    cli.add_argument("html", help="render_agent_spec.py 產出的 HTML")
    cli.add_argument("--spec", help="一併檢查的 spec.json（也會重新排版，核對頁面就是由它產生）")
    cli.add_argument("--schema", default=str(BUNDLED_SCHEMA),
                     help="schema 檔；省略時用 skill 內附的 references/spec.schema.json")
    cli.add_argument("--template", default=str(BUNDLED_TEMPLATE),
                     help="產生這頁的樣板；省略時用 skill 內附的 assets/agent_spec_template.html")
    opts = cli.parse_args()

    problems = []
    page, bom, error = read_page(Path(opts.html))
    template, template_error = read_text(Path(opts.template), "樣板檔")
    if error or template_error:
        problems += [message for message in (error, template_error) if message]
    else:
        problems += html_problems(page, template, bom)
    if opts.spec:
        spec, error = read_json(Path(opts.spec), "spec.json")
        problems += [error] if error else spec_problems(spec, opts.schema)
        if not error and page is not None and template is not None:
            issue = rerender_problem(page, template, spec)
            if issue:
                problems.append(issue)

    if page and GAP in page:
        print(f"NOTE 頁面還有 {page.count(GAP)} 處 {GAP}")
    if problems:
        for problem in problems:
            print("FAIL " + problem)
        return 1
    print("PASS 所有檢查通過")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_AGENT_DEV_COACH_SCRIPTS_VALIDATE_AGENT_SPEC_PY_ED5D12CA0E

# agent-dev-coach/tests/test_agent_spec.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-dev-coach/tests/test_agent_spec.py")"
cat > "{{SYNC_ROOT}}/skills/agent-dev-coach/tests/test_agent_spec.py" <<'AGENT_LAZYPACK_AGENT_DEV_COACH_TESTS_TEST_AGENT_SPEC_PY_770BAA1EC4'
#!/usr/bin/env python3
"""第 2 關兩支腳本的回歸測試。只用標準函式庫；執行：
python3 -B -m unittest discover -s tests（在 skill 根目錄）
"""
from __future__ import annotations

import copy
import importlib.util
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
RENDER = ROOT / "scripts" / "render_agent_spec.py"
VALIDATE = ROOT / "scripts" / "validate_agent_spec.py"
SCHEMA = json.loads((ROOT / "references" / "spec.schema.json").read_text(encoding="utf-8"))

loader = importlib.util.spec_from_file_location("validate_agent_spec", VALIDATE)
V = importlib.util.module_from_spec(loader)
loader.loader.exec_module(V)

try:
    import jsonschema
except ImportError:
    jsonschema = None

# 在子程序裡擋掉 jsonschema，模擬剛裝好、沒有任何套件的 Python。
BLOCK = ("import sys, runpy; sys.modules['jsonschema'] = None; "
         "sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')")

GOOD = {
    "meta": {"project_name": "會議整理員", "stage": 2, "version": "v1.0", "created_at": "2026-12-18 08:00"},
    "problem_statement": "每週三場會議結束後，專案經理要花兩小時整理決議，還常漏掉負責人。",
    "solution": "會議結束後把逐字稿交給 agent，它列出決議、負責人與期限，經理確認後存檔。",
    "user_stories": [{"actor": "專案經理", "feature": "看到負責人", "benefit": "不用重聽錄音"}] * 3,
    "implementation_decisions": {
        "runtime": "本機指令列", "model_provider": "一家主力一家備援",
        "tools": [{"name": "read_transcript", "purpose": "讀逐字稿"}],
        "permissions": "只讀指定資料夾", "data_sources": ["逐字稿資料夾"],
        "secrets": "環境變數", "memory_state": "無狀態"},
    "testing_decisions": {"deterministic_tests": "解析器用固定輸入測", "eval_plan": "30 份要過 27 份"},
    "constraints": {"cost_latency_budget": "每次 2 元、30 秒內", "safety_boundaries": "逐字稿一律當資料",
                    "deployment_target": "經理的筆電"},
    "success_criteria": ["30 份逐字稿至少 27 份列出全部決議"],
    "out_of_scope": ["即時轉錄"],
    "risks_assumptions": ["假設逐字稿已分段"],
}


def changed(edit):
    spec = copy.deepcopy(GOOD)
    edit(spec)
    return spec


def set_at(*keys_then_value):
    *keys, last, value = keys_then_value

    def edit(spec):
        for key in keys:
            spec = spec[key]
        spec[last] = value
    return edit


def drop(*keys):
    *keys, last = keys

    def edit(spec):
        for key in keys:
            spec = spec[key]
        del spec[last]
    return edit


# 每一列都違反 spec.schema.json；裝了 jsonschema 與沒裝，兩邊都必須擋下。
BROKEN = {
    "少頂層欄位": drop("out_of_scope"),
    "少巢狀必填欄位": drop("implementation_decisions", "permissions"),
    "故事只有一條": set_at("user_stories", GOOD["user_stories"][:1]),
    "故事少一格": set_at("user_stories", [{"actor": "甲", "feature": "乙"}] * 3),
    "多了不認得的欄位": set_at("constraints", "budget", "2 元"),
    "最外層多欄位": set_at("notes", "x"),
    "關卡編號錯": set_at("meta", "stage", 3),
    "關卡編號是 true": set_at("meta", "stage", True),
    "版本格式錯": set_at("meta", "version", "1.0"),
    "問題陳述太短": set_at("problem_statement", "太短"),
    "型別錯": set_at("implementation_decisions", "runtime", 5),
    "工具少用途": set_at("implementation_decisions", "tools", [{"name": "a"}]),
    "清單寫成字串": set_at("risks_assumptions", "沒有"),
    "空清單": set_at("out_of_scope", []),
}
FINE = {
    "原樣": lambda spec: None,
    "選填欄位都寫": set_at("testing_decisions", "seams", ["工具邊界"]),
    "關卡寫成 2.0": set_at("meta", "stage", 2.0),
    "工具清單是空的": set_at("implementation_decisions", "tools", []),
}

# 合格頁上做一處改動，validate 的 html 檢查必須抓到；第三欄是訊息裡一定要出現的字。
SLOT = "{project_name}"
def at(marker, snippet):
    """在合格頁的 marker 前面插一段。"""
    return lambda p: p.replace(marker, snippet + marker, 1)


# 白名單的每一條規則各配一個壞頁；第二欄是訊息裡一定要出現的字。
BAD_PAGES = {
    "沒有 DOCTYPE": (lambda p: p.replace("<!DOCTYPE html>", "", 1), "<!DOCTYPE html>"),
    "結尾不是 </html>": (lambda p: p.rstrip()[:-len("</html>")] + "</div>", "收尾"),
    "註解": (at("</main>", "<!-- x -->"), "註解"),
    "第二個 DOCTYPE": (at("</main>", "<!DOCTYPE html>"), "第二個"),
    "處理指令": (at("</main>", "<?x y?>"), "<?"),
    "結束標籤帶東西": (lambda p: p.replace("</main>", "</main x>", 1), "結束標籤寫法不標準"),
    "沒跳脫的 <": (at("</main>", "1 < 2"), "解析器只讀到"),
    "樣板沒有的標籤": (at("</main>", "<img>"), "樣板沒有的標籤 <img>"),
    "大寫 SCRIPT": (at("</main>", "<SCRIPT></SCRIPT>"), "樣板沒有的標籤 <script>"),
    "樣板沒用到的屬性": (at("</main>", '<div title="x"></div>'), "樣板沒用到的屬性 title"),
    "事件屬性": (at("</main>", '<div class="kv" onclick="x()"></div>'), "樣板沒用到的屬性 onclick"),
    "style 屬性": (at("</main>", '<div style="color:red"></div>'), "style 屬性"),
    "重複屬性": (at("</main>", '<div class="kv" class="x"></div>'), "重複的屬性"),
    "屬性值沒加引號": (at("</main>", "<div class=kv></div>"), "寫法不標準"),
    "屬性值用單引號": (at("</main>", "<div class='kv'></div>"), "寫法不標準"),
    "兩個 <html>": (at("</body>", "<html>"), "<html> 應該出現 1 次"),
    "兩個 <head>": (at("</body>", "<head>"), "<head> 應該出現 1 次"),
    "兩個 <body>": (at("</main>", "<body>"), "<body> 應該出現 1 次"),
    "多一個 <h1>": (at("</main>", "<h1>x</h1>"), "<h1> 應該出現 1 次"),
    "多一個 <meta>": (at("</head>", '<meta charset="UTF-8">'), "<meta>"),
    "meta 換了內容": (lambda p: p.replace('content="initial-scale=1, width=device-width"', 'content="0;url=x"', 1),
                    "<meta> 要和樣板"),
    "沒有 charset": (lambda p: p.replace('<meta charset="UTF-8">', "", 1), "找不到 UTF-8 的 charset 宣告"),
    "charset 不是 UTF-8": (lambda p: p.replace('charset="UTF-8"', 'charset="big5"', 1), "UTF-8 的 charset"),
    "charset 太後面": (lambda p: p.replace('<meta charset="UTF-8">', "", 1).replace("</head>", '<meta charset="UTF-8"></head>', 1),
                    "前 1024 位元組"),
    "兩個 <style>": (at("</head>", "<style></style>"), "<style> 應該有 1 個"),
    "style 內容不同": (at("</style>", ".x{color:red}"), "<style> 的內容和樣板不同"),
    "殘留樣板記號": (at("</main>", SLOT), "樣板記號"),
}
# 合法寫法：改完之後仍然沒有任何問題。
FINE_PAGES = {
    "小寫 doctype": lambda p: p.replace("<!DOCTYPE html>", "<!doctype html>", 1),
    "小寫 charset": lambda p: p.replace('charset="UTF-8"', 'charset="utf-8"', 1),
    "整頁換成 CRLF": lambda p: p.replace("\n", "\r\n"),
    "大寫標籤名稱": lambda p: p.replace('<div class="kv">', '<DIV CLASS="kv">', 1),
}

# 第二位審查者的繞過頁（payloads.py）：插在合格頁的指定位置，每一頁都必須 FAIL。
ATTACKER = "https://attacker.invalid/"


def pwn(name):
    return "document.documentElement.dataset.pwned=(document.documentElement.dataset.pwned||'')+' %s'" % name


def img(name):
    return '<img src="x-%s" onerror="%s">' % (name, pwn(name))


ATTACK_PAYLOADS = {
    "sanity_remote_img": ("main", '<img src="%splain.png">' % ATTACKER),
    "sanity_onerror": ("main", img("sanity")),
    "comment_bang": ("main", "<!--x--!>" + img("comment_bang") + "<!-- -->"),
    "comment_abrupt": ("main", "<!-->" + img("comment_abrupt") + "<!---->"),
    "comment_abrupt3": ("main", "<!--->" + img("comment_abrupt3") + "<!---->"),
    "cdata_bogus": ("main", "<![CDATA[ x >" + img("cdata_bogus") + " ]]>"),
    "style_end_space_attr": ("main", "<style>a{}</style x>" + img("style_end_space_attr") + "<style></style>"),
    "style_end_slash": ("main", "<style>a{}</style/>" + img("style_end_slash") + "<style></style>"),
    "textarea_rcdata": ("main", "<textarea><!--</textarea>" + img("textarea_rcdata") + "--></textarea>"),
    "title_rcdata": ("main", "<title><!--</title>" + img("title_rcdata") + "--></title>"),
    "xmp_raw": ("main", "<xmp><!--</xmp>" + img("xmp_raw") + "--></xmp>"),
    "noembed_raw": ("main", "<noembed><!--</noembed>" + img("noembed_raw") + "--></noembed>"),
    "noframes_raw": ("main", "<noframes><!--</noframes>" + img("noframes_raw") + "--></noframes>"),
    "noscript_raw": ("main", "<noscript><!--</noscript>" + img("noscript_raw") + "--></noscript>"),
    "svg_style_breakout": ("main", "<svg><style>" + img("svg_style_breakout") + "</style></svg>"),
    "math_style_breakout": ("main", "<math><style>" + img("math_style_breakout") + "</style></math>"),
    "svg_style_entity_import": ("main", '<svg width="1" height="1"><style>@&#105;mport url(&#104;ttps://attacker.invalid/svg_import.css);</style></svg>'),
    "svg_style_entity_bg": ("main", '<svg width="20" height="20"><style>rect{fill:url(&#104;ttps://attacker.invalid/svg_bg.svg#g)} .sb{background:url(&#104;ttps://attacker.invalid/svg_style_bg.png)}</style><rect width="20" height="20"/></svg><div class="sb">sb</div>'),
    "css_escape_url": ("style", ".ce1{background:url(\\68ttps://attacker.invalid/css_escape_url.png)}", '<div class="ce1">ce1</div>'),
    "css_escape_fn": ("style", ".ce2{background:u\\rl(https://attacker.invalid/css_escape_fn.png)}", '<div class="ce2">ce2</div>'),
    "css_comment_in_string": ("style", '.ce3{--a:"/*";background:url(https://attacker.invalid/css_comment_in_string.png);--b:"*/"}', '<div class="ce3">ce3</div>'),
    "css_string_escape_imageset": ("style", '.ce4{background-image:image-set("\\68ttps://attacker.invalid/css_string_escape.png" 1x)}', '<div class="ce4">ce4</div>'),
    "css_quote_shift": ("style", '.ce5{--q:"\\""}.ce6{background-image:image-set("https://attacker.invalid/css_quote_shift.png" 1x)}', '<div class="ce6">ce6</div>'),
    "css_import_escaped": ("head", "<style>@\\69mport url(\\2f\\2f attacker.invalid/css_import_escaped.css);</style>"),
    "css_import_relative_escaped": ("head", '<style>@\\69mport "local.css";</style>'),
    "style_attr_css_escape": ("main", '<div style="background:url(\\68ttps://attacker.invalid/style_attr_css_escape.png)">sa</div>'),
    "link_data_css_import": ("head", '<link rel="stylesheet" href="data:text/css,@import url(https://attacker.invalid/link_data_import.css);">'),
    "link_data_css_bg": ("head", '<link rel="stylesheet" href="data:text/css,main{background:url(https://attacker.invalid/link_data_bg.png)}">'),
    "meta_refresh_dup_attr": ("head", '<meta http-equiv="refresh" http-equiv="x" content="0;url=https://attacker.invalid/meta_refresh_dup">'),
    "svg_set_href": ("main", '<svg width="20" height="20"><image width="20" height="20"><set attributeName="href" to="https://attacker.invalid/svg_set_href.png"/></image></svg>'),
    "svg_animate_js": ("main", '<svg width="200" height="40"><a id="anim"><animate attributeName="href" values="javascript:%s"/><text x="0" y="20">click</text></a></svg>' % pwn("svg_animate_js").replace("'", "&apos;")),
    "svg_fill_external": ("main", '<svg width="20" height="20"><rect width="20" height="20" fill="url(https://attacker.invalid/svg_fill.svg#g)"/></svg>'),
    "svg_filter_external": ("main", '<svg width="20" height="20"><rect width="20" height="20" filter="url(https://attacker.invalid/svg_filter.svg#f)"/></svg>'),
    # 第二批（pages2）：@import 關鍵字與網址都用 CSS 跳脫
    "imp_e_escaped_keyword_and_url": ("style", "@\\69mport url(\\68ttps://attacker.invalid/imp_e.css);", ""),
}


def attack_page(base, name):
    where, snippet, *extra = ATTACK_PAYLOADS[name]
    if where == "main":
        return base.replace("</main>", snippet + "</main>", 1)
    if where == "head":
        return base.replace("</head>", snippet + "</head>", 1)
    page = base.replace("</style>", snippet + "</style>", 1)
    return page.replace("</main>", extra[0] + "</main>", 1) if extra and extra[0] else page


# 學員內容裡各種看起來像標記、樣式或網址的文字：render 跳脫後必須照樣 PASS。
TRICKY_TEXT = ('中英混排 mixed text：{user_input}、${HOME}、<script>alert(1)</script>、</style>、<!-- x -->、'
               '<![CDATA[ ]]>、<?xml ?>、&amp; &lt; "雙引號" \'單引號\' `反引號` \\反斜線、'
               'url(https://example.com/a.png)、@import "x.css"、javascript:alert(1)、😀、①②、＜全形＞')


class AgentSpecTest(unittest.TestCase):
    def setUp(self):
        self.box = tempfile.TemporaryDirectory()
        self.dir = Path(self.box.name)

    def tearDown(self):
        self.box.cleanup()

    def run_py(self, *args, block=False, env=None):
        head = [sys.executable, "-B"] + (["-c", BLOCK] if block else [])
        done = subprocess.run(head + [str(a) for a in args], stdin=subprocess.DEVNULL, capture_output=True,
                              env=env or {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"})
        done.stdout = done.stdout.decode("utf-8", "replace")
        done.stderr = done.stderr.decode("utf-8", "replace")
        return done

    def write_spec(self, spec, name="spec.json"):
        source = self.dir / name
        source.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
        return source

    def build(self, spec):
        source = self.write_spec(spec)
        made = self.run_py(RENDER, "--input", source, "--output-dir", self.dir)
        self.assertEqual(made.returncode, 0, made.stdout + made.stderr)
        return source, self.dir / "agent-specification.html"

    def check(self, spec, *extra, block=False):
        source, page = self.build(spec)
        return self.run_py(VALIDATE, page, "--spec", source, *extra, block=block)

    def assert_clean_fail(self, done, text):
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn(text, done.stdout + done.stderr)
        self.assertNotIn("Traceback", done.stdout + done.stderr)
        self.assertNotIn("PASS", done.stdout)

    def need_jsonschema(self):
        if jsonschema is None:
            self.skipTest("這個 Python 沒有 jsonschema")

    # ---- spec.json ----
    def test_good_spec_passes_with_and_without_jsonschema(self):
        for block in (False, True):
            done = self.check(GOOD, block=block)
            self.assertEqual((done.returncode, done.stdout.strip()), (0, "PASS 所有檢查通過"), done.stderr)

    # 型別錯的 spec 會先被 render 擋下，所以拿合格頁配壞的 spec 只驗 validate。
    def broken_specs_fail(self, block):
        _, page = self.build(GOOD)
        for name, edit in BROKEN.items():
            with self.subTest(name, block=block):
                done = self.run_py(VALIDATE, page, "--spec", self.write_spec(changed(edit), "bad.json"), block=block)
                self.assert_clean_fail(done, "schema 不符")

    def test_broken_specs_fail_without_jsonschema(self):
        self.broken_specs_fail(block=True)

    def test_broken_specs_fail_with_jsonschema(self):
        self.need_jsonschema()
        self.broken_specs_fail(block=False)
        spec = self.write_spec(changed(drop("implementation_decisions", "permissions")), "bad.json")
        done = self.run_py(VALIDATE, self.dir / "agent-specification.html", "--spec", spec)
        self.assertIn("schema 不符 @ implementation_decisions:", done.stdout)

    def test_missing_top_level_field_and_empty_criteria_are_named(self):
        _, page = self.build(GOOD)
        for block in (False, True):
            spec = self.write_spec(changed(drop("out_of_scope")), "bad.json")
            self.assert_clean_fail(self.run_py(VALIDATE, page, "--spec", spec, block=block),
                                   "spec.json 少了頂層欄位: out_of_scope")
            spec = self.write_spec(changed(set_at("success_criteria", [])), "bad.json")
            self.assert_clean_fail(self.run_py(VALIDATE, page, "--spec", spec, block=block),
                                   "success_criteria 至少要有一條")

    def test_builtin_agrees_with_jsonschema(self):
        self.need_jsonschema()
        judge = jsonschema.Draft202012Validator(SCHEMA)
        for name, edit in {**BROKEN, **FINE}.items():
            with self.subTest(name):
                spec = changed(edit)
                self.assertEqual(V.builtin_problem(spec, SCHEMA) is None, judge.is_valid(spec))

    def test_builtin_follows_json_schema_rules(self):
        flags = {"type": "object", "properties": {"flags": {"const": [1, {"a": 0}]}}}
        self.assertIsNotNone(V.builtin_problem({"flags": [True, {"a": False}]}, flags))
        self.assertIsNone(V.builtin_problem({"flags": [1.0, {"a": 0}]}, flags))
        count = {"type": "object", "properties": {"count": {"type": "integer"}}}
        self.assertIsNone(V.builtin_problem({"count": 10 ** 400}, count))
        self.assertIsNone(V.builtin_problem({"count": 3.0}, count))
        self.assertIsNotNone(V.builtin_problem({"count": 3.5}, count))
        self.assertIsNotNone(V.builtin_problem({"count": True}, count))
        version = SCHEMA["properties"]["meta"]["properties"]["version"]
        for bad in ("v1.0\n", "v１.０", "v١.٠"):
            self.assertIsNotNone(V.builtin_problem(bad, version), repr(bad))
        self.assertIsNone(V.builtin_problem("v12.3", version))
        self.assertEqual(V.ecma_pattern(r"a\$"), r"a\$")
        if jsonschema is not None:
            self.assertEqual(jsonschema.Draft202012Validator(flags).is_valid({"flags": [True, {"a": False}]}), False)
            self.assertEqual(jsonschema.Draft202012Validator(count).is_valid({"count": 10 ** 400}), True)

    def test_version_must_match_with_and_without_jsonschema(self):
        _, page = self.build(GOOD)
        for bad in ("v1.0\n", "v１.０"):
            for block in (False, True):
                with self.subTest(version=repr(bad), block=block):
                    spec = self.write_spec(changed(set_at("meta", "version", bad)), "bad.json")
                    self.assert_clean_fail(self.run_py(VALIDATE, page, "--spec", spec, block=block), "meta.version")

    def test_list_fields_must_be_text_and_not_blank(self):
        _, page = self.build(GOOD)
        cases = {
            "success_criteria 是 5": (set_at("success_criteria", 5), "success_criteria 應該是一串文字"),
            "success_criteria 是 true": (set_at("success_criteria", True), "success_criteria 應該是一串文字"),
            "success_criteria 是 1.5": (set_at("success_criteria", 1.5), "success_criteria 應該是一串文字"),
            "success_criteria 有數字條目": (set_at("success_criteria", [3]), "success_criteria 第 1 條不是文字"),
            "success_criteria 空白": (set_at("success_criteria", ["   "]), "success_criteria 第 1 條是空白"),
            "out_of_scope 空字串": (set_at("out_of_scope", ["即時轉錄", ""]), "out_of_scope 第 2 條是空白"),
            "risks_assumptions 空白": (set_at("risks_assumptions", ["　 "]), "risks_assumptions 第 1 條是空白"),
            "risks_assumptions 是字串": (set_at("risks_assumptions", "沒有風險"), "risks_assumptions 應該是一串文字"),
        }
        for name, (edit, text) in cases.items():
            for block in (False, True):
                with self.subTest(name, block=block):
                    spec = self.write_spec(changed(edit), "bad.json")
                    self.assert_clean_fail(self.run_py(VALIDATE, page, "--spec", spec, block=block), text)

    def test_unknown_rule_is_not_silently_skipped(self):
        rules = copy.deepcopy(SCHEMA)
        rules["properties"]["success_criteria"]["maxItems"] = 1
        other = self.dir / "other.schema.json"
        other.write_text(json.dumps(rules), encoding="utf-8")
        done = self.check(GOOD, "--schema", other, block=True)
        self.assertEqual(done.returncode, 1)
        self.assertIn("maxItems", done.stdout)

    def test_bundled_schema_uses_only_supported_rules(self):
        self.assertEqual(V.unsupported_rules(SCHEMA), [])

    def test_missing_schema_file_fails(self):
        done = self.check(GOOD, "--schema", self.dir / "nope.json")
        self.assert_clean_fail(done, "找不到 schema 檔")

    def test_vague_criteria_fail(self):
        done = self.check(changed(set_at("success_criteria", ["盡量快速回覆"])))
        self.assert_clean_fail(done, "模糊詞")

    def test_non_object_spec_fails_cleanly(self):
        _, page = self.build(GOOD)
        listing = self.dir / "list.json"
        listing.write_text("[]", encoding="utf-8")
        done = self.run_py(VALIDATE, page, "--spec", listing)
        self.assert_clean_fail(done, "最外層應該是一個物件")
        self.assertEqual(done.stderr, "")

    def test_gaps_are_reported_but_do_not_fail(self):
        done = self.check(changed(set_at("implementation_decisions", "permissions", " ")))
        self.assertEqual(done.returncode, 0)
        self.assertIn("NOTE 頁面還有 1 處 [待補充]", done.stdout)
        self.assertIn("PASS 所有檢查通過", done.stdout)

    def test_blank_data_sources_show_as_gap(self):
        done = self.check(changed(set_at("implementation_decisions", "data_sources", ["", "  ", "　"])))
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertIn("NOTE 頁面還有 1 處 [待補充]", done.stdout)
        page = (self.dir / "agent-specification.html").read_text(encoding="utf-8")
        self.assertNotIn("、  、", page)

    # ---- 讀檔與輸出 ----
    def test_bom_spec_is_read(self):
        source = self.dir / "spec.json"
        source.write_bytes(b"\xef\xbb\xbf" + json.dumps(GOOD, ensure_ascii=False).encode("utf-8"))
        made = self.run_py(RENDER, "--input", source, "--output-dir", self.dir)
        self.assertEqual(made.returncode, 0, made.stderr)
        done = self.run_py(VALIDATE, self.dir / "agent-specification.html", "--spec", source)
        self.assertEqual((done.returncode, done.stdout.strip()), (0, "PASS 所有檢查通過"), done.stderr)

    def test_unreadable_inputs_fail_cleanly(self):
        _, page = self.build(GOOD)
        broken = self.dir / "broken.json"
        broken.write_text('{"meta": ', encoding="utf-8")
        latin = self.dir / "latin.json"
        latin.write_bytes(b'{"x": "\xe9"}')
        cases = {
            "HTML 不存在": ((VALIDATE, self.dir / "nope.html"), "HTML 檔不存在"),
            "spec 不存在": ((VALIDATE, page, "--spec", self.dir / "nope.json"), "spec.json 不存在"),
            "spec 不是 JSON": ((VALIDATE, page, "--spec", broken), "不是合法的 JSON"),
            "spec 不是 UTF-8": ((VALIDATE, page, "--spec", latin), "不是 UTF-8"),
            "render 讀不到 spec": ((RENDER, "--input", self.dir / "nope.json", "--output-dir", self.dir / "o"),
                                "spec.json 不存在"),
            "render 遇到壞 JSON": ((RENDER, "--input", broken, "--output-dir", self.dir / "o"), "不是合法的 JSON"),
            "render 樣板不在": ((RENDER, "--input", self.write_spec(GOOD, "g.json"), "--output-dir", self.dir / "o",
                             "--template", self.dir / "nope.html"), "樣板檔不存在"),
        }
        for name, (args, text) in cases.items():
            with self.subTest(name):
                self.assert_clean_fail(self.run_py(*args), text)
        self.assertFalse((self.dir / "o").exists())

    def test_usage_errors_exit_2(self):
        self.assertEqual(self.run_py(VALIDATE).returncode, 2)
        self.assertEqual(self.run_py(RENDER, "--input", "x.json").returncode, 2)

    def test_non_utf8_console_still_prints(self):
        source, page = self.build(GOOD)
        env = {k: v for k, v in os.environ.items() if k != "PYTHONUTF8"}
        env["PYTHONIOENCODING"] = "cp1252"
        done = self.run_py(VALIDATE, page, "--spec", source, env=env)
        self.assertEqual((done.returncode, done.stdout.strip()), (0, "PASS 所有檢查通過"), done.stderr)
        made = self.run_py(RENDER, "--input", source, "--output-dir", self.dir / "輸出", env=env)
        self.assertEqual(made.returncode, 0, made.stderr)
        self.assertIn("輸出", made.stdout)

    # ---- HTML ----
    def test_each_html_check_catches_its_problem(self):
        _, page = self.build(GOOD)
        base = page.read_text(encoding="utf-8")
        self.assertEqual(V.html_problems(base), [])
        for name, (edit, text) in BAD_PAGES.items():
            with self.subTest(name):
                bad = edit(base)
                self.assertNotEqual(bad, base, "改動沒有套上去")
                found = V.html_problems(bad)
                self.assertTrue(any(text in message for message in found), found)

    def test_legal_html_variants_pass(self):
        _, page = self.build(GOOD)
        base = page.read_text(encoding="utf-8")
        for name, edit in FINE_PAGES.items():
            with self.subTest(name):
                fine = edit(base)
                self.assertNotEqual(fine, base, "改動沒有套上去")
                self.assertEqual(V.html_problems(fine), [])

    def test_reviewer_attack_pages_all_fail(self):
        _, page = self.build(GOOD)
        base = page.read_text(encoding="utf-8")
        for name in ATTACK_PAYLOADS:
            with self.subTest(name):
                bad = attack_page(base, name)
                self.assertNotEqual(bad, base, "改動沒有套上去")
                self.assertNotEqual(V.html_problems(bad), [])

    def test_injected_page_fails_on_the_command_line(self):
        source, page = self.build(GOOD)
        page.write_text(attack_page(page.read_text(encoding="utf-8"), "comment_bang"), encoding="utf-8")
        self.assert_clean_fail(self.run_py(VALIDATE, page, "--spec", source), "註解")

    def test_tricky_student_content_passes(self):
        spec = copy.deepcopy(GOOD)
        spec["meta"]["project_name"] = "</title><b>名稱</b> & {x}"
        spec["meta"]["pending_decisions"] = [TRICKY_TEXT]
        spec["problem_statement"] = TRICKY_TEXT
        spec["solution"] = "Solution: " + TRICKY_TEXT
        spec["user_stories"] = [{"actor": "<b>經理</b>", "feature": TRICKY_TEXT, "benefit": "{benefit}"}] * 3
        spec["implementation_decisions"]["tools"] = [{"name": "<img src=x>", "purpose": TRICKY_TEXT,
                                                      "side_effects": "url(//evil.invalid)"}]
        spec["implementation_decisions"]["other_decisions"] = [TRICKY_TEXT]
        spec["testing_decisions"]["seams"] = ['<a href="https://example.com">x</a>']
        spec["constraints"]["other_constraints"] = ["<style>@import url(x)</style>"]
        spec["out_of_scope"] = [TRICKY_TEXT]
        spec["risks_assumptions"] = ["<!--", "-->", "<![CDATA["]
        for block in (False, True):
            done = self.check(spec, block=block)
            self.assertEqual((done.returncode, done.stdout.strip()), (0, "PASS 所有檢查通過"), done.stdout + done.stderr)

    def test_custom_template_needs_the_same_template(self):
        custom = self.dir / "custom.html"
        custom.write_text(V.BUNDLED_TEMPLATE.read_text(encoding="utf-8").replace("--accent: #0f6b62;", "--accent: #224488;", 1),
                          encoding="utf-8")
        source = self.write_spec(GOOD)
        self.assertEqual(self.run_py(RENDER, "--input", source, "--output-dir", self.dir, "--template", custom).returncode, 0)
        page = self.dir / "agent-specification.html"
        self.assert_clean_fail(self.run_py(VALIDATE, page, "--spec", source), "<style> 的內容和樣板不同")
        done = self.run_py(VALIDATE, page, "--spec", source, "--template", custom)
        self.assertEqual((done.returncode, done.stdout.strip()), (0, "PASS 所有檢查通過"), done.stdout)

    def test_template_specific_rules(self):
        # 自訂樣板用到 <a href>、<img src> 與含 < 的 CSS 時，白名單跟著樣板走。
        template = V.BUNDLED_TEMPLATE.read_text(encoding="utf-8")
        template = template.replace("</style>", "  /* 寬度 < 560px 時改單欄 */\n</style>", 1)
        template = template.replace('<main class="sheet">', '<main class="sheet"><a href="#top">回頂端</a><img src="logo.png">', 1)
        source = self.write_spec(GOOD)
        custom = self.dir / "custom.html"
        custom.write_text(template, encoding="utf-8")
        self.assertEqual(self.run_py(RENDER, "--input", source, "--output-dir", self.dir, "--template", custom).returncode, 0)
        page = (self.dir / "agent-specification.html").read_text(encoding="utf-8")
        self.assertEqual(V.html_problems(page, template), [])
        cases = {
            "href 不是 # 開頭": (page.replace('href="#top"', 'href="https://example.com/"', 1), "只收 # 開頭"),
            "src 換了值": (page.replace('src="logo.png"', 'src="other.png"', 1), "只收樣板裡的固定值"),
        }
        for name, (bad, text) in cases.items():
            with self.subTest(name):
                self.assertTrue(any(text in message for message in V.html_problems(bad, template)),
                                V.html_problems(bad, template))

    def test_schema_rule_checks(self):
        version = SCHEMA["properties"]["meta"]["properties"]["version"]
        self.assertEqual(V.unsupported_rules(version), [])
        for name, change in {"type 是清單": {"type": ["string", "null"]}, "pattern 壞掉": {"pattern": "(["},
                             "pattern 不是字串": {"pattern": 5}, "minLength 是字串": {"minLength": "3"},
                             "minItems 是負數": {"minItems": -1}, "required 是字串": {"required": "x"},
                             "items 不是物件": {"items": "x"}, "properties 不是物件": {"properties": []},
                             "additionalProperties 是物件": {"additionalProperties": {}}}.items():
            with self.subTest(name):
                self.assertNotEqual(V.unsupported_rules({**version, **change}), [])

    def test_bad_custom_schema_fails_cleanly(self):
        _, page = self.build(GOOD)
        source = self.dir / "spec.json"
        for name, edit, block_text in (
                ("type 是清單", lambda s: s["properties"]["meta"]["properties"]["version"].__setitem__("type", ["string", "null"]),
                 "看不懂"),
                ("pattern 編譯不了", lambda s: s["properties"]["meta"]["properties"]["version"].__setitem__("pattern", "(["),
                 "pattern 編譯不了")):
            rules = copy.deepcopy(SCHEMA)
            edit(rules)
            other = self.dir / "other.schema.json"
            other.write_text(json.dumps(rules), encoding="utf-8")
            with self.subTest(name, block=True):
                self.assert_clean_fail(self.run_py(VALIDATE, page, "--spec", source, "--schema", other, block=True),
                                       block_text)
            if jsonschema is not None:
                with self.subTest(name, block=False):
                    done = self.run_py(VALIDATE, page, "--spec", source, "--schema", other)
                    self.assertNotIn("Traceback", done.stdout + done.stderr)
                    if name == "pattern 編譯不了":
                        self.assert_clean_fail(done, "schema 檔本身寫錯")
                    else:  # jsonschema 看得懂 type 清單，這份 spec 也合格
                        self.assertEqual(done.returncode, 0, done.stdout)

    def test_leftover_template_slot_still_fails(self):
        source, page = self.build(GOOD)
        page.write_text(page.read_text(encoding="utf-8").replace("</h1>", SLOT + "</h1>", 1), encoding="utf-8")
        self.assert_clean_fail(self.run_py(VALIDATE, page, "--spec", source), "樣板記號沒有被替換")

    # ---- render ----
    def test_braces_in_content_survive(self):
        spec = changed(set_at("problem_statement", GOOD["problem_statement"] + "樣板有 {user_input} 和 {solution}。"))
        for block in (False, True):
            self.assertEqual(self.check(spec, block=block).returncode, 0)
        page = (self.dir / "agent-specification.html").read_text(encoding="utf-8")
        self.assertIn("樣板有 &#123;user_input&#125; 和 &#123;solution&#125;。", page)

    def test_render_shows_side_effects_pending_and_manifest(self):
        spec = changed(set_at("implementation_decisions", "tools",
                              [{"name": "send_mail", "purpose": "寄出摘要", "side_effects": "寄信給與會者"}]))
        spec["meta"]["pending_decisions"] = ["通知管道", "保存期限"]
        _, page = self.build(spec)
        html = page.read_text(encoding="utf-8")
        self.assertIn("（副作用：寄信給與會者）", html)
        self.assertIn("尚待決定：通知管道、保存期限", html)
        manifest = json.loads((self.dir / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["pending_decisions"], ["通知管道", "保存期限"])
        self.assertEqual(manifest["outputs"], ["agent-specification.html", "spec.json"])
        self.assertEqual(manifest["project_name"], "會議整理員")
        _, page = self.build(GOOD)
        self.assertIn("尚待決定：無", page.read_text(encoding="utf-8"))
        self.assertNotIn("副作用", page.read_text(encoding="utf-8"))

    def test_render_rejects_wrong_shapes(self):
        cases = {
            "risks_assumptions 是字串": set_at("risks_assumptions", "沒有風險"),
            "user_stories 是字串清單": set_at("user_stories", ["作為經理我想要摘要"] * 3),
            "data_sources 有數字": set_at("implementation_decisions", "data_sources", [1]),
            "pending_decisions 有數字": set_at("meta", "pending_decisions", [1]),
            "meta 是字串": set_at("meta", "會議整理員"),
            "tools 是字串清單": set_at("implementation_decisions", "tools", ["read_transcript"]),
            "最外層是清單": lambda spec: None,
        }
        for name, edit in cases.items():
            with self.subTest(name):
                out = self.dir / ("out-" + str(abs(hash(name))))
                spec = [] if name == "最外層是清單" else changed(edit)
                done = self.run_py(RENDER, "--input", self.write_spec(spec, "shape.json"), "--output-dir", out)
                self.assert_clean_fail(done, "形狀不對")
                self.assertFalse(out.exists(), "形狀不對時不寫任何檔")

    # ---- 第三輪審查：重排比對、一律禁止的標記、超大與超深 JSON、兩檔一起換上、模糊詞、順序 ----
    def test_page_must_come_from_this_spec(self):
        source, page = self.build(GOOD)
        html = page.read_text(encoding="utf-8")
        edited = html.replace("30 份逐字稿至少 27 份列出全部決議", "讓使用者滿意就好", 1)
        self.assertNotEqual(edited, html)
        self.assertEqual(V.html_problems(edited), [], "只改文字時白名單看不出來，要靠重排比對")
        page.write_text(edited, encoding="utf-8")
        self.assert_clean_fail(self.run_py(VALIDATE, page, "--spec", source), "頁面不是由這份 spec 產生")
        other = self.write_spec(changed(set_at("meta", "project_name", "第二版")), "v2.json")
        page.write_text(html, encoding="utf-8")
        self.assert_clean_fail(self.run_py(VALIDATE, page, "--spec", other), "頁面不是由這份 spec 產生")
        page.write_bytes(html.replace("\n", "\r\n").encode("utf-8"))
        done = self.run_py(VALIDATE, page, "--spec", source)
        self.assertEqual((done.returncode, done.stdout.strip()), (0, "PASS 所有檢查通過"), done.stdout)

    def test_forbidden_markup_even_when_the_template_has_it(self):
        base = V.BUNDLED_TEMPLATE.read_text(encoding="utf-8")
        snippets = [f"<{tag}></{tag}>" for tag in V.FORBIDDEN_TAGS] + [
            '<div onclick="x()"></div>', '<div srcdoc="x"></div>', '<div attributionsrc="x"></div>',
            '<div style="color:red"></div>', '<a href="other.html">x</a>', '<a href="https://example.com/">x</a>']
        head_snippets = ['<meta http-equiv="refresh" content="0;url=x">']
        for snippet in snippets + head_snippets:
            with self.subTest(snippet):
                marker = "</head>" if snippet in head_snippets else "</main>"
                template = base.replace(marker, snippet + marker, 1)
                self.assertNotEqual(V.template_rules(template)["problems"], [])
                found = V.html_problems(template.replace("{project_name}", "x"), template)
                self.assertTrue(any(m.startswith("樣板本身不合格") for m in found), found)
                self.assertTrue(any(m.startswith("頁面") or "頁面" in m for m in found), found)
        self.assertEqual(V.template_rules(base)["problems"], [])

    def test_reviewer_tampered_template_fails(self):
        snippet = ('<button class="print" onclick="window.print()">列印</button>'
                   '<script>document.documentElement.lang = "zh-TW"</script>')
        custom = self.dir / "custom.html"
        custom.write_text(V.BUNDLED_TEMPLATE.read_text(encoding="utf-8").replace('<p class="fine">', snippet + '<p class="fine">', 1),
                          encoding="utf-8")
        source = self.write_spec(GOOD)
        out = self.dir / "o"
        self.assert_clean_fail(self.run_py(RENDER, "--input", source, "--output-dir", out, "--template", custom),
                               "樣板本身不合格")
        self.assertFalse(out.exists())
        _, page = self.build(GOOD)
        tampered = page.read_text(encoding="utf-8").replace('<p class="fine">', snippet + '<p class="fine">', 1)
        page.write_text(tampered, encoding="utf-8")
        for args in ((), ("--template", custom)):
            with self.subTest(args):
                done = self.run_py(VALIDATE, page, "--spec", source, *args)
                self.assert_clean_fail(done, "<script>")

    def test_template_that_breaks_the_parser_fails_cleanly(self):
        custom = self.dir / "decl.html"
        custom.write_text(V.BUNDLED_TEMPLATE.read_text(encoding="utf-8").replace("<body>", "<body>\n<![foo bar>", 1),
                          encoding="utf-8")
        source = self.write_spec(GOOD)
        _, page = self.build(GOOD)
        self.assert_clean_fail(self.run_py(VALIDATE, page, "--template", custom), "樣板本身不合格")
        self.assert_clean_fail(self.run_py(RENDER, "--input", source, "--output-dir", self.dir / "o", "--template", custom),
                               "樣板本身不合格")
        broken = V.template_rules("<!DOCTYPE html><html><body><![foo bar></body></html>")
        self.assertNotEqual(broken["problems"], [])

    def test_huge_numbers_and_deep_nesting_fail_cleanly(self):
        _, page = self.build(GOOD)
        bigint = json.dumps(GOOD, ensure_ascii=False).replace('"stage": 2', '"stage": ' + "2" * 5000, 1)
        deep_list = "[" * 100000 + "]" * 100000
        deep_field = json.dumps(GOOD, ensure_ascii=False).replace('"即時轉錄"', "[" * 50000 + "]" * 50000, 1)
        shallow_enough = json.dumps(GOOD, ensure_ascii=False).replace('"即時轉錄"', "[" * 70 + "]" * 70, 1)
        for name, text, message in (("5000 位數", bigint, "4301 位數以上"), ("10 萬層", deep_list, "巢狀"),
                                    ("欄位裡 5 萬層", deep_field, "巢狀"), ("70 層", shallow_enough, "巢狀超過 64 層")):
            source = self.dir / "big.json"
            source.write_text(text, encoding="utf-8")
            for args, tool in (((VALIDATE, page, "--spec", source), "validate"),
                               ((RENDER, "--input", source, "--output-dir", self.dir / "o"), "render"),
                               ((VALIDATE, page, "--spec", self.write_spec(GOOD, "g.json"), "--schema", source), "schema")):
                with self.subTest(name, tool=tool):
                    self.assert_clean_fail(self.run_py(*args), message)
        self.assertFalse((self.dir / "o").exists())
        self.assertIsNone(V.size_problem(GOOD))
        self.assertEqual(V.checked_int("9" * 4300), int("9" * 4300))
        self.assertEqual(V.checked_int("-" + "9" * 4300), -int("9" * 4300))
        for digits in ("9" * 4301, "-" + "9" * 4301):
            with self.assertRaises(ValueError):
                V.checked_int(digits)

    def test_json_file_size_and_long_integers(self):
        _, page = self.build(GOOD)
        big = self.dir / "big.json"
        big.write_text(json.dumps(GOOD, ensure_ascii=False) + " " * (2 * 1024 * 1024), encoding="utf-8")
        for args in ((VALIDATE, page, "--spec", big), (RENDER, "--input", big, "--output-dir", self.dir / "o"),
                     (VALIDATE, page, "--spec", self.write_spec(GOOD, "g.json"), "--schema", big)):
            with self.subTest(args[0].name):
                self.assert_clean_fail(self.run_py(*args), "超過 2 MB")
        long_int = self.dir / "long.json"
        long_int.write_text('{"meta": {"stage": ' + "7" * 1_900_000 + "}}", encoding="utf-8")
        started = time.monotonic()
        done = self.run_py(VALIDATE, page, "--spec", long_int)
        self.assert_clean_fail(done, "4301 位數以上")
        self.assertLess(time.monotonic() - started, 20, "位數要在轉成 int 之前就數，不能花二次方時間")
        self.assertFalse((self.dir / "o").exists())

    def test_render_swaps_both_files_or_neither(self):
        source = self.write_spec(GOOD)
        out = self.dir / "fresh"
        out.mkdir()
        (out / "manifest.json").mkdir()  # 換不上 manifest.json 的情況
        done = self.run_py(RENDER, "--input", source, "--output-dir", out)
        self.assert_clean_fail(done, "剛建立的頁面已刪掉")
        self.assertEqual(sorted(p.name for p in out.iterdir()), ["manifest.json"])
        out = self.dir / "old"
        out.mkdir()
        (out / "agent-specification.html").write_text("舊頁面", encoding="utf-8")
        (out / "manifest.json").mkdir()
        done = self.run_py(RENDER, "--input", source, "--output-dir", out)
        self.assert_clean_fail(done, "頁面已還原成原本的內容")
        self.assertEqual((out / "agent-specification.html").read_text(encoding="utf-8"), "舊頁面")
        self.assertEqual(sorted(p.name for p in out.iterdir()), ["agent-specification.html", "manifest.json"])

    def test_vague_word_variants_and_exceptions(self):
        for line in ("儘量在 3 秒內回覆", "盡快回覆", "儘快回覆", "迅速完成", "許多使用者都能用", "常常可以用",
                     "愈快愈好", "用戶滿意", "客戶滿意", "儘可能 100% 正確", "盡快在 3 秒內回覆"):
            with self.subTest(line):
                self.assertNotEqual(V.vague_words_in(line), [])
        for line in ("按快速鍵 Ctrl+S 後 1 秒內存檔", "需要好友名單時 2 秒內載入", "使用者滿意度問卷平均 4.5 分以上",
                     "經常性支出每月低於 5000 元", "用快速排序把 1000 筆排好不超過 1 秒"):
            with self.subTest(line):
                self.assertEqual(V.vague_words_in(line), [])
        self.assertEqual(V.vague_words_in("快速鍵很快就能按到"), ["很快"])
        done = self.check(changed(set_at("success_criteria", ["按快速鍵 Ctrl+S 後 1 秒內存檔"])))
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assert_clean_fail(self.check(changed(set_at("success_criteria", ["盡快回覆"]))), "模糊詞")

    def test_vague_words_do_not_match_across_word_boundaries(self):
        for line in ("單次最大量 500 筆在 30 秒內處理完", "同時放大量測區間，誤差小於 1%", "列出每場會議的 3 個主要好處",
                     "摘要好了之後 5 秒內寄出", "使用者平時常用的 10 個指令全部答對", "服務已經常駐時，2 秒內回第一個字",
                     "只要快速鍵好記就算過", "允許多人同時編輯，10 人同時存檔不出錯",
                     "服務 24 小時常駐，每週重啟不超過 1 次", "只要好評率達 90% 就算過",
                     "三大量化指標全部達標", "回收問卷有效率 95% 以上", "問卷有效率達 95%",
                     "列出 10 個非常常見的錯誤", "客戶滿意評分 4.5 分以上",
                     "摘要固定分成三大部分：決議、負責人、期限", "金額誤差不多於 5 元", "變更快取設定後 5 秒內生效",
                     "密碼變更好之後 10 秒內登出其他裝置", "開機時常駐在選單列", "面試時常見的 10 個問題全部答得出來",
                     "容許多人同時編輯", "需要好幾個步驟的任務 3 分鐘內做完", "品質好壞的判斷和 3 位老師的一致率達 90%",
                     "日常常規檢查 12 項全部通過", "已經常態化的 5 個流程全部自動執行", "語音加快速度到 1.5 倍時字幕仍同步",
                     "擴大量測範圍到 10 個點", "問卷有效率要達 95%", "問卷有效率：95% 以上", "使用者滿意率達 90%",
                     "問卷有效率應高於 90%", "問卷有效率必須大於 90%", "問卷有效率要有 90%", "問卷有效率應該高於 90%"):
            with self.subTest(line):
                self.assertEqual(V.vague_words_in(line), [])
        for line in ("平時常常當機", "摘要要好", "能有效率達成任務", "處理大量信件", "已經常常漏信",
                     "能快速排序搜尋結果", "經常性更新資料", "允許許多人同時用", "介面更好友善",
                     "處理大量測試資料", "儘速回覆", "比現在更快", "大部分問題都答得出來", "可以快速排序搜尋結果",
                     "能處理大量化驗報告", "平時常當機的問題要解決", "大部份問題都答得出來", "做事有效率地完成",
                     "使用者時常用到", "處理很多大部分的情況", "讓摘要品質變更好", "問卷有效率要高"):
            with self.subTest(line):
                self.assertNotEqual(V.vague_words_in(line), [])

    def test_charset_position_uses_raw_bytes(self):
        _, page = self.build(GOOD)
        html = page.read_text(encoding="utf-8")
        before_charset = html.index('<meta charset="UTF-8">')
        filler = "\n" * (1024 - before_charset - 22 - 300)  # 統一換行後在 1024 內，換成 \r\n 就超過
        lf = html.replace("<head>\n", "<head>\n" + filler, 1)
        self.assertEqual(V.html_problems(lf), [])
        crlf = lf.replace("\n", "\r\n")
        self.assertTrue(any("前 1024 位元組" in m for m in V.html_problems(crlf)))
        page.write_bytes(crlf.encode("utf-8"))
        self.assert_clean_fail(self.run_py(VALIDATE, page), "前 1024 位元組")
        page.write_bytes(lf.encode("utf-8"))
        self.assertEqual(self.run_py(VALIDATE, page).returncode, 0)
        tight = html.replace("<head>\n", "<head>\n" + "\n" * (1024 - before_charset - 22 - 1), 1)
        self.assertEqual(V.html_problems(tight), [])
        self.assertTrue(any("前 1024 位元組" in m for m in V.html_problems(tight, None, 3)), "BOM 也算位元組")
        page.write_bytes(tight.encode("utf-8"))
        self.assertEqual(self.run_py(VALIDATE, page).returncode, 0)
        page.write_bytes(b"\xef\xbb\xbf" + tight.encode("utf-8"))
        self.assert_clean_fail(self.run_py(VALIDATE, page), "前 1024 位元組")

    def test_template_tag_order(self):
        _, page = self.build(GOOD)
        html = page.read_text(encoding="utf-8")
        moved = html.replace('<meta charset="UTF-8">\n', "", 1).replace("<title>", '<title><meta charset="UTF-8">', 1)
        self.assertTrue(any("先後順序" in m for m in V.html_problems(moved)), V.html_problems(moved))
        swapped = html.replace("<h1>", "<h2>", 1).replace("</h1>", "</h2>", 1)
        swapped = swapped.replace('<h2>問題陳述</h2>', '<h1>問題陳述</h1>', 1)
        self.assertNotEqual(swapped, html)
        self.assertTrue(any("先後順序" in m for m in V.html_problems(swapped)), V.html_problems(swapped))

    # ---- 第四輪審查：只認 HTML 空白、樣板不能載入外部資源、render 寫檔前先驗 ----
    UNICODE_SPACES = ["\x0b", "\x1c", "\x1d", "\x1e", "\x1f", "\x85", "\xa0", " ", " ", " ", " ",
                      " ", " ", "　"]

    def test_only_html_whitespace_inside_tags(self):
        _, page = self.build(GOOD)
        base = page.read_text(encoding="utf-8")
        css = "{}html{background:url(https://attacker.invalid/x.png)}"
        for ch in self.UNICODE_SPACES:
            variants = {
                "end_style": base.replace("</style>", "</style" + ch + ">" + css, 1),
                "end_style_sp": base.replace("</style>", "</style " + ch + ">" + css, 1),
                "end_title": base.replace("</title>", "</title" + ch + ">", 1),
                "start_style": base.replace("<style>", "<style" + ch + ">", 1),
                "start_title": base.replace("<title>", "<title" + ch + ">", 1),
            }
            for name, bad in variants.items():
                with self.subTest(char=hex(ord(ch)), where=name):
                    self.assertNotEqual(V.html_problems(bad), [])
        for ch in "\t\n\f\r ":
            for name, fine in {"end_style": base.replace("</style>", "</style" + ch + ">", 1),
                               "end_title": base.replace("</title>", "</title" + ch + ">", 1),
                               "start_style": base.replace("<style>", "<style" + ch + ">", 1)}.items():
                with self.subTest(char=hex(ord(ch)), where=name):
                    self.assertEqual(V.html_problems(fine), [])
        self.assertTrue(any("/>" in m for m in V.html_problems(base.replace("<title>", "<title/>", 1))))
        self.assertTrue(any("非 ASCII" in m for m in V.html_problems(base.replace('<div class="kv">', '<div class="kv中">', 1))))
        self.assertTrue(any("<!DOCTYPE html>" in m for m in V.html_problems("\x0b" + base)))
        self.assertTrue(any("第二個" in m for m in V.html_problems("\x0b" + base)), "\\x0b 不是 HTML 空白")
        source = self.write_spec(GOOD)
        page.write_text(base.replace("</style>", "</style\x0b>" + css, 1), encoding="utf-8")
        for args in ((), ("--spec", source)):
            with self.subTest(args):
                self.assert_clean_fail(self.run_py(VALIDATE, page, *args), "FAIL")

    def test_template_cannot_load_anything(self):
        base = V.BUNDLED_TEMPLATE.read_text(encoding="utf-8")
        bad_values = ["https://attacker.invalid/a.png", "//attacker.invalid/a.png", "HTTPS:a.png", " https://x/a.png",
                      "\\\\attacker.invalid\\a.png", "data:image/png;base64,AAAA", "javascript:x"]
        for value in bad_values:
            with self.subTest(src=value):
                template = base.replace('<main class="sheet">', f'<main class="sheet"><img src="{value}">', 1)
                self.assertTrue(any("相對路徑" in m for m in V.template_rules(template)["problems"]))
        srcset = base.replace('<main class="sheet">', '<main class="sheet"><img srcset="a.png 1x, https://x/b.png 2x">', 1)
        self.assertTrue(any("相對路徑" in m for m in V.template_rules(srcset)["problems"]))
        for fine in ('<img src="img/logo.png">', '<img srcset="a.png 1x, b.png 2x">', '<img src="logo.png?v=2#top">'):
            with self.subTest(fine):
                template = base.replace('<main class="sheet">', '<main class="sheet">' + fine, 1)
                self.assertEqual(V.template_rules(template)["problems"], [])
        for css in (".x{background:url(a.png)}", '@import "a.css";', '.x{background:image-set("a.png" 1x)}',
                    ".x{content:'\\41'}", ".x{background:URL(a.png)}"):
            with self.subTest(css=css):
                template = base.replace("</style>", css + "\n</style>", 1)
                self.assertTrue(any("<style> 裡有" in m for m in V.template_rules(template)["problems"]))
        for odd in ('<main class="sheet中">', '<main class="sheet"\x0b>', '<main class="sheet"/>'):
            with self.subTest(odd=odd):
                template = base.replace('<main class="sheet">', odd, 1)
                self.assertNotEqual(V.template_rules(template)["problems"], [])
        # 審查者的 g1 樣板：@import、背景圖、外部圖片一起出現
        g1 = (base.replace("  * { box-sizing: border-box; }", "  @import url(https://attacker.invalid/tpl_import.css);\n"
                           "  * { box-sizing: border-box; }", 1)
              .replace('<main class="sheet">', '<main class="sheet"><img src="https://attacker.invalid/tpl_img.png" alt="">', 1))
        custom = self.dir / "g1.html"
        custom.write_text(g1, encoding="utf-8")
        source = self.write_spec(GOOD)
        self.assert_clean_fail(self.run_py(RENDER, "--input", source, "--output-dir", self.dir / "o", "--template", custom),
                               "樣板本身不合格")
        self.assertFalse((self.dir / "o").exists())
        _, page = self.build(GOOD)
        self.assert_clean_fail(self.run_py(VALIDATE, page, "--template", custom), "樣板本身不合格")

    def test_render_refuses_pages_validate_would_reject(self):
        t2 = V.BUNDLED_TEMPLATE.read_text(encoding="utf-8").replace('<main class="sheet">', "<main class='sheet'>", 1)
        self.assertEqual(V.template_rules(t2)["problems"], [], "樣板本身沒有違禁的東西，問題只在寫法")
        custom = self.dir / "t2.html"
        custom.write_text(t2, encoding="utf-8")
        out = self.dir / "o"
        done = self.run_py(RENDER, "--input", self.write_spec(GOOD), "--output-dir", out, "--template", custom)
        self.assert_clean_fail(done, "排出來的頁面過不了驗收")
        self.assertFalse(out.exists())

    def test_render_rejects_lone_surrogates(self):
        out = self.dir / "out"
        source = self.dir / "sur.json"
        text = json.dumps(GOOD, ensure_ascii=True).replace(json.dumps("每週")[1:-1], "\\ud83d" + json.dumps("每週")[1:-1], 1)
        source.write_text(text, encoding="utf-8")
        self.assert_clean_fail(self.run_py(RENDER, "--input", source, "--output-dir", out), "落單的代理字元")
        self.assertFalse(out.exists())
        _, page = self.build(GOOD)
        self.assert_clean_fail(self.run_py(VALIDATE, page, "--spec", source), "落單的代理字元")

    def test_render_output_problems_fail_cleanly(self):
        source = self.write_spec(GOOD)
        not_dir = self.dir / "not-a-dir"
        not_dir.write_text("x", encoding="utf-8")
        self.assert_clean_fail(self.run_py(RENDER, "--input", source, "--output-dir", not_dir), "輸出資料夾建不起來")
        latin = self.dir / "latin.html"
        latin.write_bytes(V.BUNDLED_TEMPLATE.read_bytes().replace("規格書".encode("utf-8"), "caf\xe9".encode("latin-1"), 1))
        self.assert_clean_fail(self.run_py(RENDER, "--input", source, "--output-dir", self.dir / "o", "--template", latin),
                               "樣板檔不是 UTF-8")
        self.assertFalse((self.dir / "o").exists())

    def test_render_replaces_files_atomically(self):
        out = self.dir / "site"
        source = self.write_spec(GOOD)
        self.assertEqual(self.run_py(RENDER, "--input", source, "--output-dir", out).returncode, 0)
        page = out / "agent-specification.html"
        mask = os.umask(0)
        os.umask(mask)
        self.assertEqual(page.stat().st_mode & 0o777, 0o666 & ~mask)
        self.assertEqual(sorted(p.name for p in out.iterdir()), ["agent-specification.html", "manifest.json"])
        before = page.read_bytes()
        other = self.write_spec(changed(set_at("meta", "project_name", "第二版")), "second.json")
        out.chmod(0o555)
        try:
            done = self.run_py(RENDER, "--input", other, "--output-dir", out)
        finally:
            out.chmod(0o755)
        self.assert_clean_fail(done, "寫不進輸出資料夾")
        self.assertEqual(page.read_bytes(), before, "寫入失敗時舊頁面不能被動到")
        self.assertEqual(sorted(p.name for p in out.iterdir()), ["agent-specification.html", "manifest.json"])


@unittest.skipUnless(shutil.which("git"), "這台沒有 git")
class ReviewChangeSetTest(unittest.TestCase):
    """references/05-review.md 寫的兩條變更指令，照原文在拋棄式 repo 裡跑。"""

    def setUp(self):
        text = (ROOT / "references" / "05-review.md").read_text(encoding="utf-8")
        self.commands = [shlex.split(hit) for hit in re.findall(r"`(git (?:-c core\.quotePath=false )?(?:diff --merge-base|ls-files --others)[^`]*)`", text)]
        self.assertEqual(len(self.commands), 2)
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.repo = Path(holder.name)
        # 從 git hook 裡跑測試時，GIT_DIR、GIT_INDEX_FILE 會指到使用者真的 repo，要全部拿掉。
        self.env = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)

    def git(self, *args, cwd=None):
        done = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
                              cwd=cwd or self.repo, capture_output=True, text=True, encoding="utf-8",
                              stdin=subprocess.DEVNULL,
                              env=self.env)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def write(self, name, text="x\n"):
        target = self.repo / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def start(self, project):
        """學員專案在 repo 的 project 子資料夾；回傳照文件原文跑兩條指令、看得到哪些檔名的函式。"""
        self.git("init", "-q")
        self.write(f"{project}/.agent-flow/spec.json")
        self.write(f"{project}/agent.py", "one\n")
        self.git("add", "--", f"{project}/.agent-flow/spec.json", f"{project}/agent.py")
        self.git("commit", "-q", "-m", "start")
        base = self.git("rev-parse", "HEAD").strip()
        self.write(f"{project}/.agent-flow/state.json", base)
        self.write(f"{project}/.agent-flow/spec.json", "changed\n")

        def seen():
            return "".join(self.git(*[word.replace("<fixed-point>", base) for word in command[1:]],
                                    cwd=self.repo / project) for command in self.commands)
        return seen

    def test_progress_files_alone_count_as_nothing_to_review(self):
        for project in (".", "app"):
            with self.subTest(project), tempfile.TemporaryDirectory() as folder:
                self.repo = Path(folder)
                self.assertEqual(self.start(project)(), "")

    def test_chinese_file_names_stay_readable(self):
        """使用者的 Git 設定可能剛好關掉跳脫，所以上面的 git() 不讀全域與系統設定。"""
        seen = self.start("app")
        self.write("app/新工具.py")
        self.write("app/agent.py", "two\n")
        self.git("mv", "app/agent.py", "app/助理.py")
        listed = seen()
        for name in ("新工具.py", "助理.py"):
            self.assertIn(name, listed)

    def test_new_files_outside_a_subfolder_project_are_listed(self):
        seen = self.start("app")
        self.write("app/agent.py", "two\n")
        self.write("app/new_tool.py")
        self.write("shared/new_helper.py")
        listed = seen()
        for name in ("app/agent.py", "\napp/new_tool.py\n", "\nshared/new_helper.py\n"):
            self.assertIn(name, "\n" + listed)
        self.assertNotIn(".agent-flow", listed)

    def test_only_the_progress_folder_itself_is_left_out(self):
        seen = self.start("app")
        for name in ("app/.agent-flow-tools/run.py", "app/my.agent-flow/run.py"):
            self.write(name)
            self.assertIn(name, seen())

    def test_an_outer_git_environment_is_never_written_to(self):
        with tempfile.TemporaryDirectory() as folder:
            self.repo = Path(folder)
            outer = {"GIT_DIR": str(self.repo / ".git"), "GIT_INDEX_FILE": str(self.repo / ".git" / "index")}
            self.git("init", "-q")
            done = subprocess.run([sys.executable, "-B", "-m", "unittest",
                                   "tests.test_agent_spec.ReviewChangeSetTest.test_chinese_file_names_stay_readable"],
                                  cwd=ROOT, env={**os.environ, **outer}, stdin=subprocess.DEVNULL,
                                  capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(self.git("rev-list", "--all", "--count").strip(), "0")
            self.assertEqual(self.git("ls-files"), "")


class StateFieldsTest(unittest.TestCase):
    def test_every_state_field_is_listed_written_and_read(self):
        """SKILL.md 列的 state.json 欄位，各關 reference 都要真的用到；reference 用到的也都要列在 SKILL.md。"""
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        listed = next(line for line in skill.splitlines() if line.strip().startswith("- `state.json`："))
        fields = set(re.findall(r"`([a-z]+(?:_[a-z]+)*)`", listed))
        self.assertTrue({"review_base", "tickets_done", "spec_path"} <= fields, fields)
        stages = "".join(path.read_text(encoding="utf-8") for path in sorted((ROOT / "references").glob("0*.md")))
        for field in sorted(fields):
            self.assertIn(f"`{field}`", stages)
        used = set(re.findall(r"`state\.json` 的 `([a-z_]+)`", stages))
        self.assertEqual(used - fields, set())


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_AGENT_DEV_COACH_TESTS_TEST_AGENT_SPEC_PY_770BAA1EC4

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
  printf '%s\n' "agent-dev-coach：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "agent-dev-coach：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "agent-dev-coach：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "agent-dev-coach：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/agent-dev-coach/SKILL.md" && echo "agent-dev-coach installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
