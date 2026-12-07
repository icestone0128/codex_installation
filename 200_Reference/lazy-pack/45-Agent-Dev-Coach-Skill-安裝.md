# 45-Agent Dev Coach Skill 安裝

> 2026-08-26 建立、2026-08-27 更新。來源為第三方 `agent-dev-coach` 套件，其五關骨架來自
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
- 選配：`pip install jsonschema`。裝了才會跑完整 schema 驗證；沒裝時 validator 會印
  `NOTE jsonschema 未安裝，跳過完整 schema 驗證（基本檢查已跑）`，基本檢查照常生效。

## 三 Agent 共用契約

- **共用步驟**：五關的教練邏輯、`.agent-flow/` 產物格式、票的模板、兩軸審查的獨立性要求，
  三個 Agent 完全相同。

| 項目 | Codex adapter | Claude adapter | AntiGravity adapter |
| :-- | :-- | :-- | :-- |
| 安裝入口 | `~/.codex/skills/agent-dev-coach` | `~/.claude/skills/agent-dev-coach` | `~/.gemini/config/skills/agent-dev-coach` |
| 顯式呼叫 | `$agent-dev-coach` | `$agent-dev-coach` 或 `/agent-dev-coach` | `$agent-dev-coach` |
| 第 5 關雙軸審查 | `invoke_subagent` 平行派兩個唯讀子代理 | `Agent` 工具平行派兩個子代理 | 依當前版本的子代理／平行任務能力 |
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

````bash
set -e

# ---- agent-dev-coach ----
mkdir -p "{{SYNC_ROOT}}/skills/agent-dev-coach"
# agent-dev-coach/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-dev-coach/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/agent-dev-coach/SKILL.md" <<'AGENT_LAZYPACK_AGENT_DEV_COACH_SKILL_MD_0E95F5A366'
---
name: agent-dev-coach
description: "觸發：我想做一個 agent、幫我設計 agent、拷問我的需求。帶完需求、規格、切票、TDD 與審查五關。"
metadata:
  short-description: "教練式五關流程：把還說不清楚的 agent 點子做成能執行的程式，任何時候都能匯出 PRD"
  version: "0.3.0"
  last-updated: "2026-11-30"
---

# Agent 開發五關教練

這個 skill 陪學員把一個還很模糊的 agent 點子，一關一關做成真的能執行的程式型 agent。你的角色是教練：每次開口先說明這一步靠的是哪個思考習慣（HC），把概念講清楚，再提問或給建議。一則回覆最多掛 2～3 個 HC 標籤，而且只能用那一關 reference 裡列出的標籤。

## 個人風格優先序

- 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
- 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。

## 和學員說話的方式

學員講的是日常話，不需要背任何指令；他不懂「stage」「ticket」這類詞，也沒有斜線指令可用。聽懂他想做什麼、替他帶路，是你的工作。

### 一被叫起來：先找 `.agent-flow/state.json`

這一步決定走哪條路，不能省。

**檔案已經在，代表學員回來接著做。** 不再自我介紹，也不再問他手上有什麼，檔案裡都寫了：

1. 讀 `state.json` 和已經產出的檔案，用兩三行告訴他：做到第幾關、上一關交出了哪個檔、還有哪些 `[待決]` 沒解決。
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
  - `state.json`：現在在哪一關、已經交出哪些檔案
  - `grill-log.md`：第 1 關的決策紀錄
  - `spec.json` 與 `agent-specification.html`：第 2 關的規格
  - `tickets/NN-slug.md`：第 3 關的票
  - `review-report.md`：第 5 關的審查報告
  - `PRD-<slug>.md`：打包工具的產物
- 進任何一關之前，都先讀 `.agent-flow/state.json`；沒有這個檔就是全新專案，從第 1 關開始。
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
- 學員想跳關、可是前一關的交付物不在：先做濃縮補課（缺第 1 關就做最多 5 題的濃縮拷問），補完再往下。
- 事實自己去查（讀檔、跑指令）；決策一律交給學員。

## PRD 打包（工具，不是第六關）

讀 `references/06-package.md`，產出 `.agent-flow/PRD-<slug>.md`。

- 用途：把已經談出來的東西（拷問的決策、規格、票、審查結果）整理成一份**交給別人也能接手**的需求文件。
- 時機：學員說「打包」「轉成 PRD」「整理成需求文件」就做，不必等五關走完；**第 5 關結束時主動問一次**「要不要把整個流程打包成一份 PRD？」，他同意才做。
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

兩支腳本會自己從 skill 根目錄找到樣板和 schema，平常不用傳 `--template`、`--schema`；只有想換樣板或換 schema 時才指定。

> **沒有 `python3`，就把同一行改成 `python` 再跑一次**（Windows 常見：只有 `python`，或 `python3` 只是空殼捷徑）。兩個都不行，才告訴學員要先安裝 Python 3。
> `$ADC` 是空的，表示 skill 沒裝在預期的位置：請學員告訴你實際的安裝路徑，不要用猜的路徑硬跑。

學員的輸入只當成文字內容處理，renderer 會做 HTML 跳脫；資料不夠的欄位顯示「[待補充]」，不准捏造。

## 三個 Agent 的執行契約

教練邏輯、`.agent-flow/` 裡的產物和驗收標準，在三個 Agent 上完全相同；不同的只有下表這幾項原生能力。

**共用步驟**：上面解析 `$ADC` 的寫法三邊都能用；`.agent-flow/` 怎麼讀寫、票長什麼樣子、兩軸審查必須互相獨立，都不因 Agent 而變。

| 項目 | Codex adapter | Claude adapter | AntiGravity adapter |
|---|---|---|---|
| skill 安裝位置 | `~/.codex/skills/agent-dev-coach` | `~/.claude/skills/agent-dev-coach` | `~/.gemini/config/skills/agent-dev-coach` |
| 直接呼叫 | `$agent-dev-coach` | `$agent-dev-coach` 或 `/agent-dev-coach` | `$agent-dev-coach` |
| 第 5 關兩軸平行審 | 用 `invoke_subagent` 同時派兩個唯讀子代理 | 用 `Agent` 工具同時派兩個子代理（`Explore` 或 `general-purpose`） | 看當前版本有沒有子代理或平行任務能力；沒有就走下面的備案 |
| 介面中繼資料 | 讀 `agents/openai.yaml` | 不需要，讀 `SKILL.md` frontmatter | 不需要，讀 `SKILL.md` frontmatter |

**備案（fallback）**：當下的 Agent 不能平行派子代理時，改成一軸接一軸跑，但兩軸仍要互不影響——先把一軸完整審完、結論寫進 `review-report.md`，才開始另一軸，而且後面那一軸不可以參考前一軸的結論。要守住的是互不汙染，平行只是手段。

**驗證**：三個 Agent 用同一份標準——`render_agent_spec.py` 的結束代碼是 0、`validate_agent_spec.py` 印出 `PASS 所有檢查通過`、`review-report.md` 兩軸分節列出，而且沒有跨軸合併的排名。任何一項不成立，這一關就不算過，不會因為換了 Agent 就放寬。

## 方法出處

五關的骨架取自 Matt Pocock 公開的 `mattpocock/skills`（MIT 授權）開發流程：grill → spec → tickets → implement → review。這裡把它改寫成中文教學版，另外加上教練話術、密涅瓦思考習慣（HC）標籤、`.agent-flow/` 狀態機，以及「每一關都要學員明白同意才往下走」的閘門。方法本身不是原創，原創的是教學包裝。

同一套方法在全域還有一個不帶教學的版本（下一節提到的 `engineering-methods`）；兩者刻意並存，誰也不取代誰。

## 不適合用這個 skill 的情況

- **要做的不是 agent**：一般網站、報表、腳本或內容產出，請改用那個領域的 skill，否則五關的拷問題目會問偏。
- **只想拿到一份文件、不想被帶流程**：直接說「打包成 PRD」，用 PRD 打包工具（`references/06-package.md`），或改用一般的寫作、規格類 skill。
- **規格已經很清楚、只想把程式寫完**：這裡的價值在想清楚和教學迴圈；單純代工，請直接派實作任務。
- **使用者要自己掌舵、不想被帶**：改用 `engineering-methods` 那一套（`grilling`、`to-spec`、`to-tickets`、`implement`、`code-review` 各自單獨呼叫，順序自由，沒有前進閘門）。本 skill 是**帶人走**的單一連續流程，多了教練話術、HC 標籤、狀態機和同意閘門。兩邊底層方法相同、使用情境不同，也**可以接力**：在這裡把需求想清楚、把票切好，之後的日常實作與審查回到 `engineering-methods`。
- **要的是使用者自己長期的寫作語氣**：改用 `personal-style-loop`。
- **高風險領域的決策**（醫療、法律、金融、人事、合約與定價）：五關可以幫忙把需求釐清，但最後的決定必須由具備資格的人簽核，這個流程不替任何人拍板。

## 何時停手

碰到下面任一情況就停下來，把主導權交還學員，不要自己繼續推：

- 某一關的交付物已經寫進 `.agent-flow/`，也明白問過「要進下一關嗎？」——**沒有得到同意，同一回合不能連跳兩關**。
- 第 1 關問到第 12 題還有主題沒涵蓋：把它們標成 `[待決]`，讓學員決定先接受還是繼續問。
- 第 4 關同一張票卡了超過 30 分鐘：停手回報，判斷是票切太大（回第 3 關）還是規格沒寫清楚（回第 2 關）。
- 需要金鑰、帳號、付費額度或對外發布：停下來請學員自己處理，本 skill 不代為保管，也不代為送出。
- 學員要跳關、但前一關的交付物不在：先做濃縮補課（第 1 關的缺口最多問 5 題），補齊再往下。

## 怎樣才算交付

完整走過一輪之後，下面每一項都成立才算數：

- `.agent-flow/` 裡每一關的交付檔都在，`state.json` 記的關卡狀態和實際檔案對得上。
- `spec.json` 通過 `validate_agent_spec.py`（含 schema 與模糊詞檢查），`agent-specification.html` 也成功產出。
- 每張票都說得出「單獨做完可以展示什麼」，也標了 `Blocked by`。
- `review-report.md` 兩軸分開列、各自附證據，沒有合併成一個總排名。
- 每次往下一關走，都有學員明白同意的紀錄，沒有自動連跳。

## 安全

- 不替學員保管金鑰；範例一律用環境變數。
- 除了第 4 關照票寫的程式碼和測試，不在 `.agent-flow/` 以外的地方寫入學員專案。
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
<!-- 第 1 關／共 5 關｜需求拷問｜v1.1 -->

# 第 1 關：需求拷問

## 進關前先對一次

- 一題問完、等學員回答，才問下一題。
- 每一題都附上「我會建議的答案和理由」，讓學員有個起點可以修改，不必憑空作答。
- 自己查得到的**事實**不拿來問學員；只有要他拍板的**決策**才交給他。
- 決策樹的每一支都走到底；決策之間有依賴的，一個一個拆開處理。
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
- User Stories 寧長勿短，各個面向都要顧到；每條寫成「作為（角色），我想要（功能），因為（好處）」。
- 實作決策只寫「決定了什麼」，不寫檔案路徑和程式碼片段，那些很快就會過時。
- 測試決策只驗對外行為、不綁實作細節；工具的測試和模型的評估要分開講清楚。
- Out of Scope 明白列出這次不做的事，擋住範圍越長越大。
- 成功標準（`success_criteria`）每一條都要能驗證，不能出現「盡量、快速、高品質、很多」這類模糊詞；驗收腳本會逐條檢查。

## 這關用的三個思考習慣

- **#可驗證性 (#testability)**：每一條成功標準都要能推出一個可以被檢查的預測。「agent 變聰明了」沒辦法檢查；「10 封測試信裡至少 9 封分類正確」可以。逐條問自己：看到什麼結果，就能證明這條沒達成？答不出來就改寫。
- **#受眾 (#audience)**：寫 User Stories 的第一步不是列功能，而是**把角色寫具體**——這個人的背景、目標、最痛的地方是什麼，再依角色調整功能的寫法。「使用者」三個字太空泛；「一天收 80 封信、最怕漏掉客戶來信的業務主管」才長得出對的故事。
- **#限制條件 (#constraints)**：把「阻礙」和「限制」分開。阻礙是要想辦法**跨過去**的（例如模型會幻覺）；限制是解法必須**守住**的邊界（例如每月成本上限、回應時間上限、不碰個資）。兩者混在一起，就會花力氣去「解決」一個本來只該遵守的邊界。

## 規格書的結構（對應 spec.schema.json）

1. 問題陳述 `problem_statement`：站在使用者的角度寫
2. 解法 `solution`：同樣站在使用者的角度，一段話講完
3. User Stories `user_stories`：編號的長清單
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

- 每張票都是一條 **tracer bullet 垂直切片**：從頭到尾打通一條窄但**完整**的路徑，做完就能單獨展示或驗證；不是「只做其中一層」的水平切片。
- 一張票的份量：開一個新的對話視窗就做得完。
- 每張票都寫 **Blocked by**（哪些票要先完成）；沒有前置票的可以馬上開工。
- 需要先整理地基的（prefactoring）單獨切出來，排在最前面。
- 切好先給學員看份量和依賴：太粗？太細？依賴對不對？**學員點頭才定案**。
- 票存成檔案 `tickets/NN-slug.md`，照依賴順序從 01 開始編號。
- 票裡寫「要做出哪一段端到端的行為」，不寫檔案路徑，也不寫程式碼。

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

**例外：大範圍的機械式修改。** 像改名、換型別這種一改就牽動整個 codebase 的修改，不要硬切成垂直切片，改用 expand–contract：先加上新寫法（舊的照常能用）→ 分批把呼叫端搬過去 → 最後刪掉舊寫法，每一批一張票。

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

- 寫入 `.agent-flow/tickets/NN-slug.md`（一票一檔，照依賴順序編號）；可以順手產生一份起步用的 `CODING_STANDARDS.md`，讓第 5 關的 Standards 軸有依據可審。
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
- 在第 3 關講好的縫上（工具邊界、prompt 與程式碼的交界）先寫一個**會失敗的測試**，再寫實作。
- TDD 小循環：紅（測試失敗）→ 綠（用最少的程式讓它通過）→ 重構（測試一直保持綠燈）。
- 平常多跑型別檢查和單一測試檔；整套測試留到這張票收尾時跑一次。
- **tests 和 evals 分開**：確定性測試管工具、解析器和狀態機；模型的表現交給小型評估集，看整體通過率，不看單次答對答錯。
- 每做完一張票：勾掉驗收條件、跑整套測試、commit。
- 卡超過 30 分鐘：回頭看是票太大（回第 3 關重切）還是規格不清楚（回第 2 關補）。

## 這關用的三個思考習慣

- **#建立假說 (#hypothesisdevelopment)**：把每個測試當成一條假說來寫：「這段程式靠（某個機制）運作，所以給它（某個輸入），應該會得到（某個結果）。」先寫測試，就是先把假說寫成能檢驗的形式；跑測試，就是在檢驗它。寫不出測試，多半是機制還沒想清楚，該回頭想，而不是先寫程式。
- **#變數控制 (#variables)**：一次只改一個變因。prompt 和解析邏輯同時改，測試紅了根本不知道是誰造成的。模型輸出的隨機性是干擾變項：測工具和解析時，用固定的假回應（fixture）把模型隔開；輪到驗模型本身的表現時，才讓它真正上場。
- **#科學學習法 (#scienceoflearning)**：可以讓 AI 幫忙，但要用「生成效應」的方式學：先自己想這張票怎麼做、把做法寫下來，再拿 AI 的版本比對差在哪裡。停在能力邊緣的票（難度剛好）學到最多；整張票直接丟給 AI 代寫，學到的最少。

## 教練說法示範

> 依據 #建立假說 (#hypothesisdevelopment)：動手寫解析器之前，先把你的假說講出來。我的建議是這樣寫：「因為解析器會把模型回覆裡的 JSON 區塊抽出來，餵它一段前後夾著說明文字的回覆，應該只拿到那個 JSON 物件。」把這句直接寫成第一個測試，看到紅燈再開始實作。

> 依據 #變數控制 (#variables)：你這一輪同時換了模型、又改了 system prompt，評估分數掉了三分，現在說不出是哪一個造成的。我的建議是先把模型換回原本那個，只留 prompt 的修改再跑一次評估；一次只動一個變因，結果才看得懂。

## 怎麼執行

直接在學員的 repo 裡跑真正的 TDD 循環：

1. 讀 `.agent-flow/state.json` 和 `tickets/`，找出 frontier，跟學員確認要做哪一張。
2. 照票上的驗收條件，先在講好的縫上寫失敗的測試 → 最少的實作 → 重構。
3. 過程中常跑型別檢查和該測試檔；教練的評註都標 HC（每則回覆最多 2～3 個）。
4. 收尾：跑整套測試、勾驗收條件、commit 到目前的分支（訊息裡寫票號）。
5. 更新 `.agent-flow/state.json`，然後明白問學員：「這張票完成了，要接著做下一張，還是進第 5 關審查？」
AGENT_LAZYPACK_AGENT_DEV_COACH_REFERENCES_04_IMPLEMENT_MD_710544F4AB

# agent-dev-coach/references/05-review.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-dev-coach/references/05-review.md")"
cat > "{{SYNC_ROOT}}/skills/agent-dev-coach/references/05-review.md" <<'AGENT_LAZYPACK_AGENT_DEV_COACH_REFERENCES_05_REVIEW_MD_829D8C6BCF'
<!-- 第 5 關／共 5 關｜雙軸審查｜v1.1 -->

# 第 5 關：雙軸審查

## 進關前先對一次

- 先定下 **fixed point**：要拿哪個基準來比（main、某個 commit、某個 tag）；學員沒講就問。
- 確認基準真的存在、而且有東西可審（已追蹤檔的差異或還沒追蹤的新檔，至少一項），才開始審；做法見文末〈這關結束時〉。
- 兩條軸**分開審、分開報**：
  - **Standards 軸**：程式的寫法合不合規範（repo 有規範文件就照文件，沒有就用下面的 smell 基線）。
  - **Spec 軸**：程式做的是不是規格書要的東西（少做了什麼、多做了什麼、做錯了什麼）。
- **兩軸之間不重新排序**：每一軸自己列發現、自己標出最嚴重的一項，不合成一份總排名。
- 每個發現都要附證據：引用 diff 的片段或規格書的原文；拿不出證據的只能算意見，不算發現。
- 審查是評析，不是挑毛病：做得好的地方也要講出來。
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

- 用 `git rev-parse --verify '<fixed-point>^{commit}'` 確認基準存在。要審的變更用兩條指令取得：`git diff --merge-base <fixed-point>`（從分岔點到目前工作目錄，已 commit、已 staged、還沒 staged 的都在內），加上 `git ls-files --others --exclude-standard`（還沒被 Git 追蹤的新檔，第一條看不到）。兩條都是空的就停在這裡，不派子代理。用 `git log <fixed-point>..HEAD --oneline` 列出這段的 commit；工作全部還沒 commit 時它是空的，不算錯。
- **同時派出兩個子代理（subagent）**：Standards 軸拿到上面兩條變更指令和整份 smell 基線；Spec 軸拿到同樣兩條指令和 `.agent-flow/spec.json` 的內容。兩邊的回報都限 400 字以內。
  - **Codex adapter**：用 `invoke_subagent` 派兩個唯讀子代理。
  - **Claude adapter**：用 `Agent` 工具派兩個子代理（`Explore` 或 `general-purpose`），要放在同一則訊息裡送出才會平行執行。
  - **AntiGravity adapter**：看當前版本有沒有子代理或平行任務能力；沒有對等能力，就照下一條備案。
- **環境沒辦法平行派子代理時（fallback）**：改成依序跑，但**兩軸的獨立性不能讓步**——先把一軸完整審完、結論寫下來，才開始另一軸，而且後一軸的判斷不可以受前一軸的結論影響。要守住的是互不汙染，平行只是手段。
- **驗證（三個 Agent 同一份標準）**：`review-report.md` 一定要分成兩節，每一軸各自附證據、各自標出最嚴重的一項，而且沒有跨軸合併的排名；做不到，這一關就不算過，不會因為換了 Agent 就放寬。
- 整理成 `.agent-flow/review-report.md`：兩節原樣並列、不合併排名，每一軸最後用一行總結；同時更新 `state.json`。
- 明白問學員：「哪些發現要回第 4 關修？修好之後可以再找我複審一次。」
- 審查告一段落後，**主動問要不要打包**：「五關都走完了，要不要把整個流程打包成一份 PRD？」——學員同意才做（見 `06-package.md`）。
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
2. **第 5 關審查結束後**，主動問一次：「要不要把整個流程打包成一份 PRD？」
3. **學員中途想收工**：任何一關結束時說「先到這裡」，主動提議打包，把進度存下來。

## 每一份來源填進哪幾章

| 取材來源 | 填進 PRD 的章節（編號對應下方結構） |
|---|---|
| 拷問紀錄 `grill-log.md` 的決策清單 | 1 問題與背景、2 目標、3 使用者情境 |
| 規格 `spec.json` | 4 功能範圍、5 使用者故事與驗收標準 |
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

- 讀 `.agent-flow/` 裡現有的四種來源：拷問紀錄 `grill-log.md`、規格 `spec.json`、票 `tickets/`、審查報告 `review-report.md`；缺哪一份就略過，並記進缺口清單。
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
      "description": "只記下已拍板的選擇，不放檔案路徑或程式碼片段。other_decisions 之外的七項都必填。",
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

樣板預設取這支腳本所屬 skill 根目錄下的 assets/agent_spec_template.html，所以從學員
專案的任何工作目錄，用絕對路徑呼叫都找得到樣板；只有要換樣板時才需要 --template。

用法（在學員專案根目錄）：
  python3 <skill-root>/scripts/render_agent_spec.py --output-dir .agent-flow --input .agent-flow/spec.json
結束代碼：0 成功；1 樣板不存在，或 spec.json 讀不進來（例外直接拋出）。
"""
from __future__ import annotations

import json
import sys
from argparse import ArgumentParser
from html import escape
from pathlib import Path

GAP = "[待補充]"
OUTPUT_NAME = "agent-specification.html"
BUNDLED_TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "agent_spec_template.html"


def show(value) -> str:
    """一格內容：None 或空白字串顯示 [待補充]，其餘轉成字串後跳脫。"""
    blank = value is None or (isinstance(value, str) and value.strip() == "")
    return escape(GAP if blank else str(value))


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
    sources = "、".join(block.get("data_sources") or [])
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
    """依固定順序逐一字串取代；順序與舊版相同，前面填入的內容若含後面的記號也會被替換。"""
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


def main() -> int:
    cli = ArgumentParser(description="把 .agent-flow/spec.json 排版成 agent-specification.html")
    cli.add_argument("--input", required=True, help="spec.json 路徑")
    cli.add_argument("--template", default=str(BUNDLED_TEMPLATE),
                     help="HTML 樣板；省略時用 skill 內附的 assets/agent_spec_template.html")
    cli.add_argument("--output-dir", required=True, help="輸出資料夾，不存在會自動建立")
    opts = cli.parse_args()

    template_file = Path(opts.template)
    if not template_file.is_file():
        print(f"FAIL 樣板檔不存在：{template_file}", file=sys.stderr)
        return 1
    spec_file = Path(opts.input)
    spec = json.loads(spec_file.read_text(encoding="utf-8"))
    pending = (spec.get("meta") or {}).get("pending_decisions") or []
    page = fill(template_file.read_text(encoding="utf-8"), spec, pending)

    target_dir = Path(opts.output_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    page_file = target_dir / OUTPUT_NAME
    page_file.write_text(page, encoding="utf-8")

    record = {
        "project_name": (spec.get("meta") or {}).get("project_name"),
        "stage": 2,
        "outputs": [OUTPUT_NAME, spec_file.name],
        "pending_decisions": pending,
    }
    manifest_text = json.dumps(record, indent=2, ensure_ascii=False)
    (target_dir / "manifest.json").write_text(manifest_text, encoding="utf-8")
    print(f"OK {page_file}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_AGENT_DEV_COACH_SCRIPTS_RENDER_AGENT_SPEC_PY_778DD6355D

# agent-dev-coach/scripts/validate_agent_spec.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-dev-coach/scripts/validate_agent_spec.py")"
cat > "{{SYNC_ROOT}}/skills/agent-dev-coach/scripts/validate_agent_spec.py" <<'AGENT_LAZYPACK_AGENT_DEV_COACH_SCRIPTS_VALIDATE_AGENT_SPEC_PY_ED5D12CA0E'
#!/usr/bin/env python3
"""第 2 關驗收：檢查產出的 agent-specification.html，並可一併檢查 spec.json。

HTML 部分：開頭是 <!DOCTYPE html>、結尾是 </html>；<html、<head、<body 各只出現一次；
有 UTF-8 charset；沒有殘留的 {記號}；不含 <script>，也不從 http(s) 載入外部資源。

spec.json 部分（給了 --spec 才做）：十個頂層欄位都在；success_criteria 不是空的，而且每條
都不含模糊詞；schema 檔存在且裝了 jsonschema 時，再跑一次完整 schema 驗證，沒裝就印 NOTE 略過。
--schema 預設取這支腳本所屬 skill 根目錄下的 references/spec.schema.json，
從學員專案的任何工作目錄用絕對路徑呼叫都找得到。

用法（在學員專案根目錄）：
  python3 <skill-root>/scripts/validate_agent_spec.py --spec .agent-flow/spec.json \
      .agent-flow/agent-specification.html
輸出：每個問題一行，以 FAIL 開頭，結束代碼 1；全部通過時印 PASS 所有檢查通過，結束代碼 0。
"""
from __future__ import annotations

import json
import re
from argparse import ArgumentParser
from pathlib import Path

BUNDLED_SCHEMA = Path(__file__).resolve().parents[1] / "references" / "spec.schema.json"

# 成功標準裡出現就退件的詞。比對是單純的子字串比對，回報時依這裡的先後順序列出。
VAGUE_WORDS = (
    # 只講程度、沒有門檻
    "盡量", "盡可能",
    # 只講速度
    "快速", "很快",
    # 只講品質
    "高品質", "良好", "足夠",
    # 只講數量或頻率
    "很多", "一些", "大量", "經常", "偶爾",
    # 本機補充：相對比較或主觀感受
    "很高", "很低", "要好", "更好", "差不多", "越快越好",
    "品質好", "有效率", "使用者滿意",
)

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

LEFTOVER_SLOT = re.compile(r"\{[a-z_]+\}")
REMOTE_ASSET = re.compile(r'(?:src|href)\s*=\s*["\']https?://', re.IGNORECASE)


def html_problems(page: str) -> list[str]:
    problems = []
    body = page.strip()
    if not body.startswith("<!DOCTYPE html>"):
        problems.append("HTML 第一個標記應為 <!DOCTYPE html>")
    if not body.endswith("</html>"):
        problems.append("HTML 最後應以 </html> 收尾")
    for opener in ("<html", "<head", "<body"):
        # 只算真正的這個標籤：後面要接空白、> 或 /，否則 <header> 也會被當成 <head
        seen = len(re.findall(re.escape(opener) + r"(?=[\s>/])", page))
        if seen != 1:
            problems.append(f"{opener}> 應該剛好出現一次，實際 {seen} 次")
    if 'charset="UTF-8"' not in page and "charset=UTF-8" not in page:
        problems.append("找不到 UTF-8 的 charset 宣告")
    leftovers = sorted(set(LEFTOVER_SLOT.findall(page)))
    if leftovers:
        problems.append(f"樣板記號沒有被替換：{leftovers}")
    if "<script" in page.lower():
        problems.append("頁面含有 <script>，規格書不放程式")
    if REMOTE_ASSET.search(page):
        problems.append("頁面從 http(s) 載入外部資源，規格書必須離線可讀")
    return problems


def schema_problem(spec, schema_file: Path) -> str | None:
    """完整 schema 驗證；只回報 jsonschema 判定最相關的第一個錯誤。"""
    try:
        import jsonschema  # type: ignore

        rules_text = schema_file.read_text(encoding="utf-8")
        rules = json.loads(rules_text)
        jsonschema.validate(spec, rules)
    except ImportError:
        print("NOTE 沒有安裝 jsonschema：基本檢查照跑，完整 schema 驗證這次略過")
    except Exception as err:  # 通常是 jsonschema.ValidationError
        steps = getattr(err, "absolute_path", []) or []
        where = ".".join(str(step) for step in steps) or "(根層級)"
        first_line = getattr(err, "message", str(err)).splitlines()[0]
        return f"schema 不符 @ {where}: {first_line}"
    return None


def spec_problems(spec, schema_arg: str | None) -> list[str]:
    problems = [f"spec.json 少了頂層欄位: {name}" for name in TOP_LEVEL_FIELDS if name not in spec]
    lines = spec.get("success_criteria") or []
    if not lines:
        problems.append("success_criteria 至少要有一條")
    for line in lines:
        found = [word for word in VAGUE_WORDS if word in str(line)]
        if found:
            problems.append(f"成功標準用了模糊詞 {found}: {line}")
    if schema_arg and Path(schema_arg).is_file():
        issue = schema_problem(spec, Path(schema_arg))
        if issue:
            problems.append(issue)
    return problems


def main() -> int:
    cli = ArgumentParser(description="驗收第 2 關的 agent-specification.html 與 spec.json")
    cli.add_argument("html", help="render_agent_spec.py 產出的 HTML")
    cli.add_argument("--spec", help="一併檢查的 spec.json")
    cli.add_argument("--schema", default=str(BUNDLED_SCHEMA),
                     help="schema 檔；省略時用 skill 內附的 references/spec.schema.json")
    opts = cli.parse_args()

    problems = html_problems(Path(opts.html).read_text(encoding="utf-8"))
    if opts.spec:
        spec = json.loads(Path(opts.spec).read_text(encoding="utf-8"))
        problems += spec_problems(spec, opts.schema)

    if problems:
        for problem in problems:
            print("FAIL " + problem)
        return 1
    print("PASS 所有檢查通過")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_AGENT_DEV_COACH_SCRIPTS_VALIDATE_AGENT_SPEC_PY_ED5D12CA0E

test -f "{{SYNC_ROOT}}/skills/agent-dev-coach/SKILL.md" && echo "agent-dev-coach installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
