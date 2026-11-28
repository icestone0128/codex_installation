# 62-Math Practice Kit Skill 安裝

> 2026-11-28 建立。以自己的話整合 MIT 授權的國中數學出題技能集、數學遊戲模板與數學課堂套件，只保留單人、離線、不需要 API key 的部分，提供 Codex、Claude、AntiGravity 共用的完整技能包。

## 這個 Item 解決什麼

安裝 math-practice-kit，處理兩類國中數學工作：

- **出題**：段考或小考題目卷、答案卷（含詳解）與雙向細目表，輸出 Word，數學式是 Word 原生方程式；選擇題用 SymPy 自動驗答案；Bloom 四級或六級；也能出生活情境非選題、分析題與平行卷。
- **單人練習與理解遊戲**：八型小遊戲（選擇、填充、配對、是非、排序、翻牌，以及暖身「哪一個不一樣」「估一估」，單一 HTML 檔、雙擊就能玩），以及六款理解型遊戲：拖拉解題板（可先選規則）、連線消除、坐標平面（含單人座標軍艦棋）、十字交乘、根式湊數、數學密碼關（本機模式，不連任何後端，可打包成單檔）。
- **練習 → 診斷**：遊戲把作答寫進本機紀錄，`my-log.html` 匯出「我的誤解紀錄」JSON，交回診斷流程。

## 必要相依

- **Item 61（math-concept-page）必須一起安裝**：幾何配圖與教材查詢工具只在 Item 61 有一份，本技能以相對路徑 `../math-concept-page/scripts/` 呼叫。缺少時技能會停下來提示，不會自行複製。
- 不需要任何 API key、付費服務、Wayground、雲端部署或 GitHub token。要上線分享時才用 Item 28（netlify-deploy），而且要先經使用者同意。

## 執行環境

- Python 3.10 以上；出題腳本用 Item 34 共用 Python 工具包裡的 `python-docx`、`lxml` 與 `sympy`（`python-tools-python`）。舊版 Item 34 沒有 `sympy`，請重跑 Item 34 的安裝腳本；沒有它時出題腳本會停下來報錯。
- Node.js（跑遊戲內容包的 `node --test` 測試）。
- LibreOffice（`soffice`）與 Poppler（`pdftoppm`）：把 Word 轉 PDF 再轉圖檢查。Item 34 預設會裝 Poppler；LibreOffice 要用 `INSTALL_OFFICE_TOOLS=1` 重跑一次。
- 遊戲的瀏覽器實測可以用 Item 34 的 `playwright` 與 Chromium，或各 Agent 自己的瀏覽器工具。
- 題目卷的中文字型預設「標楷體」；macOS 沒有這個字型，轉圖檢查時會換成替代字型，正式檔保留原字型名。

## 教材與題庫（選用）

出題與遊戲會優先從你自己的教材 repo 找同課綱代碼的題目、題庫的 `trap` 欄位與觀念補強筆記，來設計誘答選項與遊戲的誤解回饋；課綱代碼一律查 `curriculum_108.json`。設定方式見 Item 61〈教材與題庫〉。沒有教材 repo 時，技能改用你提供的教材。

## 安裝方式

1. 先完成 Item 61。
2. 把下方「內建 Skill 完整安裝內容」的每個檔案，照標示路徑寫到 `{{SYNC_ROOT}}/skills/math-practice-kit/`。
3. 確認三個 Agent 的 skills 入口（chezmoi 管理的 symlink）指向 `{{SYNC_ROOT}}/skills`，並且 `math-concept-page` 與 `math-practice-kit` 在同一層。
4. 重新開啟 Codex、Claude 與 AntiGravity，或開新對話。

## 驗證

```bash
SK={{SYNC_ROOT}}/skills/math-practice-kit
source ~/.config/agent-tools/python-tools.env
cd "$SK" && python-tools-python scripts/make_exam_docx.py assets/exam-sample.json --check --verify-codes
cd "$SK/assets/games" && node --test tests/step-board/ tests/chain-match/
python3 "$SK/scripts/new_game.py" --list
```

- 出題腳本印出 `OK 檢查完成`；`--verify-codes` 需要 Item 61 與教材 repo，沒有教材 repo 時拿掉這個旗標。
- 遊戲測試全部通過；`new_game.py --list` 列出 14 種範本（6 款理解型遊戲＋8 型小遊戲）。
- 用自然語言觸發：「出一份七上一元一次方程式 5 題小考，附雙向細目表」，或明確呼叫 `$math-practice-kit`。

## 使用方式

- 出題：「出（年級、單元）的（題數）題小考，附雙向細目表，輸出 Word 題目卷和答案卷」。
- 情境題：「出 5 題生活情境非選題，各兩小題，含詳解」。
- 小遊戲：「把這份講義每個重點做成一個小遊戲」。
- 理解遊戲：「做一個一步一步拖卡片解方程式的遊戲，做錯要告訴我錯在哪」。

## 授權與來源

出題、情境題與小遊戲流程改寫自 MIT 授權的 `mathruffian-dot/teaching-exam-skills`；拖拉解題板與連線消除的學生端程式與測試來自 MIT 授權的 `mathruffian-dot/math-game-templates`（只保留單人本機模式）；`check_items.py`、十字交乘、根式湊數改寫自 MIT 授權的 `mathruffian-dot/math-classroom-kit`（著作權人為 Health Classroom Kit / Math Classroom Kit contributors，授權全文在技能內的 `LICENSE-math-classroom-kit`）。坐標平面、密碼關與分數鷹架只參考沒有授權檔的上游想法，程式重寫。分享遊戲時要附上授權檔，`new_game.py` 與 `bundle_single.py` 會自動帶上。完整聲明見技能內的 `NOTICE.md`。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`math-practice-kit`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- math-practice-kit ----
mkdir -p "{{SYNC_ROOT}}/skills/math-practice-kit"
# math-practice-kit/LICENSE
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/LICENSE")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/LICENSE" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_LICENSE_C693279643'
MIT License

Copyright (c) 2026 mathruffian-dot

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
AGENT_LAZYPACK_MATH_PRACTICE_KIT_LICENSE_C693279643

# math-practice-kit/LICENSE-math-classroom-kit
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/LICENSE-math-classroom-kit")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/LICENSE-math-classroom-kit" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_LICENSE_MATH_CLASSROOM_KIT_7314DDA0AE'
MIT License

Copyright (c) 2026 Health Classroom Kit / Math Classroom Kit contributors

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
AGENT_LAZYPACK_MATH_PRACTICE_KIT_LICENSE_MATH_CLASSROOM_KIT_7314DDA0AE

# math-practice-kit/NOTICE.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/NOTICE.md")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/NOTICE.md" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_NOTICE_MD_53337BF7EA'
# Third-party notices

## Adapted sources (MIT)

Both sources are Copyright (c) 2026 mathruffian-dot and licensed under the MIT License; the license text is included as `LICENSE` (and again as `assets/games/LICENSE`, which `new_game.py` copies into every new game folder).

- `mathruffian-dot/math-game-templates` — `assets/games/` keeps the student side of the T3 step-board and T7 chain-match games with their content packs and tests. Local changes: `site/shared/backend.js` is reduced to its local (browser storage) mode with no cloud backend, rooms or health probe; both `app.js` and `index.html` files drop room, waiting and class-end screens; the teacher pages, analytics, QR and CSV helpers, the T1 battle game, the Cloudflare worker, migrations and deploy files are not included. The design rules, template catalogue, T5 design card and per-game guides are rewritten in `references/`. Later local changes: step-board `engine.js` adds `uiPlacementForRule`; both games default to nickname login, add `errLabel` to answer events and debug hooks; step-board adds a choose-the-rule-first mode (`?mode=rule`) with `rules`／`ruleOf` in the three content packs; the start-screen radio width bug is fixed; chain-match's replay link uses the current URL; `_suite.mjs` only uses placements the UI allows and rejects distractors equal in value to a correct card. `my-log.html` and `shared/mylog.js` are rewritten from the idea of its data-and-report guide (download pattern after `csv.js`); the single-player coordinate battleship in `coord-plane` takes the idea of its T4 design card with new code. Each copied file starts with a one-line source note.
- `mathruffian-dot/teaching-exam-skills` — the exam, context-question and mini-game workflows (`jh-math-exam`, `jh-math-context-questions`, `teaching-minigames`) are rewritten in `references/`. `scripts/make_exam_docx.py` turns the source's per-run document instructions into one reusable generator with a recursive OMML parser and added checks. The `assets/minigames/` templates (six basic types plus two warm-ups) are rewritten from scratch. Removed: image generation that needs an API key, GitHub token publishing and the external QR service. The geometry renderer from the same repository lives in the companion `math-concept-page` skill and is called from there.
- `mathruffian-dot/math-game-templates` (2026-11-28, commit `2962322`) — the misconception code pools for polynomial division and ratio in `references/game-design.md` §5 come from the tug-of-war sample banks `site/games/tug-of-war/bank.js` and `bank-ratio.js`; the code identifiers are kept so logs stay comparable, the Chinese descriptions are rewritten, and no questions are copied.

## Adapted source with a different copyright holder (MIT)

- `mathruffian-dot/math-classroom-kit` — Copyright (c) 2026 Health Classroom Kit / Math Classroom Kit contributors, MIT License; full text in `LICENSE-math-classroom-kit`. `scripts/check_items.py` re-implements the answer-checking rules of its `scripts/quiz-src/quizlib.py` (`check_item`); `references/diagnosis-items.md` rewrites its analysis-item types, confidence check, 0–3 essay rubric and spaced-review ideas in our own words. Further single-player game logic adapted from it is noted in the header of each game file.

## Ideas only, no code or text copied

- `mathruffian-dot/math-classroom-kit` (MIT, see `LICENSE-math-classroom-kit`) — the two warm-up mini-games follow the idea of `scripts/lessons-src/warmups.mjs`; the step-board rule-first mode follows the idea of `shared/duel.ts` (no duel or multiplayer). Code and items are new.
- `mathruffian-dot/math-7b-ch2-games`, `mathruffian-dot/math-cockpit`, `mathruffian-dot/2026-fraction-cooking-rescue` (no license files) — only the level ideas of the coordinate-plane games and the "assign roles before writing the equation" scaffold; no code or text is used.
- `mathruffian-dot/2026-kh-puzzle` (no license file) — only the idea of the four cipher locks in `cipher-quest`; puzzles are generated by new code and no text is used.

## Source URLs

```text
https://github.com/mathruffian-dot/math-game-templates
https://github.com/mathruffian-dot/teaching-exam-skills
https://github.com/mathruffian-dot/math-classroom-kit
https://github.com/mathruffian-dot/math-7b-ch2-games
https://github.com/mathruffian-dot/math-cockpit
https://github.com/mathruffian-dot/2026-fraction-cooking-rescue
https://github.com/mathruffian-dot/2026-kh-puzzle
```
AGENT_LAZYPACK_MATH_PRACTICE_KIT_NOTICE_MD_53337BF7EA

# math-practice-kit/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/SKILL.md" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_SKILL_MD_0E95F5A366'
---
name: math-practice-kit
description: "觸發：國中數學段考或小考出題、雙向細目表、生活情境題、把教材做成練習小遊戲、拖拉解題遊戲。"
metadata:
  short-description: "國中數學出題（Word 題目卷＋答案卷＋雙向細目表）與單人練習／理解小遊戲"
  version: "0.1.0"
  last-updated: "2026-11-28"
---

# 國中數學出題與單人練習遊戲（math-practice-kit）

兩類工作放在同一個 skill，但各有自己的模式，接到任務先判斷是哪一種，只讀那個模式的 references：

| 模式 | 觸發例 | 讀 | 主要工具 |
| :-- | :-- | :-- | :-- |
| A 段考／小考出題 | 「出一份七上一元一次方程式 10 題小考，附雙向細目表」 | `references/exam-paper.md` | `scripts/make_exam_docx.py`（JSON 規格 → 題目卷＋答案卷；`meta.bloom_levels` 4 或 6、`blueprint_rows: codes` 用學習內容當列、`time_minutes`；小題可各自標 `codes`；`--check --verify-codes` 先檢查） |
| B 生活情境非選題 | 「出 5 題跟時事有關的情境題，含詳解」 | `references/context-questions.md` | `scripts/make_exam_docx.py` |
| C 重點小遊戲 | 「把這份講義每個重點做成一個小遊戲」「上課前來個暖身」 | `references/minigames.md` | `assets/minigames/` 八型單檔：選擇、填充、配對、是非、排序、翻牌，以及暖身兩型「哪一個不一樣」「估一估」；雙擊就能玩 |
| D 理解型單人遊戲 | 「做一個一步一步拖卡片解方程式的遊戲」「做比例式連線消除」「坐標平面描點、畫直線的遊戲」「十字交乘練習」「做一個單人闖關解謎」 | `references/game-design.md`，再看 `step-board.md`（T3 拖拉解題板，`?mode=rule` 先選規則再填下一行）／`chain-match.md`（T7 連線消除）／`coord-plane.md`（坐標平面 10 關＋單人座標軍艦棋）／`cross-factor.md`（八上十字交乘）／`solo-puzzle.md`（T5 闖關，範例 `radical-make.md` 根式湊數、`cipher-quest.md` 數學密碼關） | `assets/games/`（本機模式，不連任何後端）、`scripts/new_game.py`、`scripts/check_game.py`、`scripts/bundle_single.py` |

`python3 scripts/new_game.py --list` 列出所有範本；`new_game.py <範本> <目的地> --slug <代碼>` 複製一份新的（目的地已存在就停，不覆寫）；同一個網站再加遊戲用 `--add`，共用同一份 `my-log.html`。

- 需求和內建題型一致時（例如七上一元一次方程式用拖拉解題板內建的 `linear-equation`），從內建內容改，不要重寫。
- 無法問使用者「要練習還是理解」時，照需求判斷，並在回報寫明判斷與理由（`references/game-design.md` 第 1 節）。
- 每個遊戲完成後都要跑 `node --test` 與 `python-tools-python scripts/check_game.py`，看過截圖才回報；`check_game.py` 需要 Python 的 playwright 與 Chromium，不會自動安裝。
- 要讓學生雙擊就能玩：`scripts/bundle_single.py` 把遊戲打包成單一 HTML，再對單檔跑一次 `check_game.py`；伺服器版改了要重新打包，打包檔不手改。

## 練習 → 診斷閉環

遊戲把每次作答寫進瀏覽器的本機紀錄；遊戲網站根目錄的 `my-log.html` 依遊戲與誤解代碼統計，匯出 `我的誤解紀錄-<日期>.json`，八型小遊戲結算時也能下載同格式。格式（`math-practice-kit/mistake-log` 第 1 版）見 `references/mistake-log.md`。把這份 JSON 交給負責診斷的人或流程（老師、家長，或讀書規劃的工具），決定下一輪要補什麼，就完成「練習 → 診斷 → 再練習」。

## 什麼時候不用

- 觀念教學頁、一題教學、單純畫幾何圖 → `math-concept-page`。
- 對戰、全班同步、老師開房間的多人遊戲：這個 skill 只做單人版。
- 需要 API key、Wayground、雲端部署或 GitHub token 的流程：不走這些路線。要上線分享屬於對外發布，先問使用者，再交給 `netlify-deploy`。
- 自動批改學生作答、成績分析：不在範圍內，也不讀任何學生資料。

## 相依：math-concept-page

幾何配圖與教材查詢的唯一版本在 `math-concept-page`，本 skill 用相對路徑呼叫：

```bash
# 以下相對路徑在本 skill 資料夾內執行；在別處執行時改用完整路徑 {{SYNC_ROOT}}/skills/math-concept-page/scripts/…
python3 ../math-concept-page/scripts/content_repo.py path            # 教材 repo 在不在
python3 ../math-concept-page/scripts/content_repo.py questions --code A-7-3 --json
python3 ../math-concept-page/scripts/classroom_kit.py homework --code A-8-4 --json   # 第二來源（選用）：作業與選擇題，含課綱代碼、詳解、SVG 圖
python-tools-python ../math-concept-page/scripts/geometry_renderer.py spec.json out/fig/
```

`content_repo.py`、`new_game.py`、`bundle_single.py` 只用標準函式庫，`python3` 就能跑；`make_exam_docx.py`、`check_items.py`、`check_game.py` 需要 python-docx、SymPy、playwright，一律用 `python-tools-python`。

找不到 `../math-concept-page/` 時停下來，請使用者先安裝它（LazyPack Item 61），不要自己複製一份幾何腳本。Python 用三個 Agent 共用的 `python-tools-python`（shell 沒載入時先 `source ~/.config/agent-tools/python-tools.env`）。

## 需要的輸入

- 年級、冊別、單元或教材檔；出題還要題數、題型、時間、配分或難度分布。缺了就問一句，不猜。
- 對象：自己練習、小考、段考。遊戲要問清楚是「練習（評量）」還是「理解（發展活動）」。
- 產出位置：預設放目前專案的 `100_Todo/projects/<任務名>/`；使用者指定別處就照指定。

## 自動驗答案與分析題

- 選擇題加 `check` 欄位（`value`／`form`／`statement`／`relation`），`make_exam_docx.py` 每次執行（含 `--check`）都會呼叫 `scripts/check_items.py` 用 SymPy 驗答案，驗不過就一個檔都不寫；沒有 `check` 的題目會警告「未自動驗證」。格式見 `references/exam-paper.md`〈自動驗答案〉。
- 同一題位用 `variants` 放三題同型換數字，`--variant K` 產生平行卷，給複習與變形測試用。
- 找錯、判斷＋理由、反推缺少的條件、多步推理這四種分析題，以及信心勾選（`layout.confidence_boxes`）、會考非選 0～3 分自評（小題的 `rubric`）、間隔複習，讀 `references/diagnosis-items.md`；它也說明怎麼從學生實際的錯挑題型。


## 共用流程

1. **範圍與課綱**：用 `content_repo.py curriculum --code …` 查學習內容與學習表現的實際代碼與敘述，不憑記憶寫代碼。
2. **找真實素材**：`questions` 找同代碼的題目（例題、難度參考）、`concepts` 與 `notes` 找這個單元學生真的會犯的錯（`trap`、觀念補強的審題筆記）。誘答選項、遊戲的誤解代碼都從這裡來。引用題庫題目時寫題號，不改寫成自己出的。有裝第二來源 `math-classroom-kit` 時，八上根式到十字交乘、九上相似應用與圓這幾節再用 `classroom_kit.py quiz`／`homework`／`rubrics` 找換數字題、作業與 0～3 分評分範例（`../math-concept-page/references/content-sources.md`〈第二來源〉）。
3. **做**：照該模式的 reference。
4. **自己驗算**：每一題答案、每一條詳解、遊戲裡每一條判斷規則，都用 Python（sympy）或第二種解法驗一次；遊戲內容包要跑它的自動測試。
5. **看成品**：Word 轉 PDF 再轉圖逐頁看；遊戲用本機伺服器在瀏覽器實際玩一輪（見下方三個 Agent 做法）。
6. **交付**：說清楚檔案在哪、怎麼開、題數與配分（或遊戲玩法）、引用了哪些題號、還沒驗到的部分。

## 瀏覽器與文件實測的三個 Agent 做法

- 共用步驟：遊戲用 `python3 -m http.server --directory <遊戲資料夾>` 開本機網址，玩完一輪並刻意犯每一種錯；Word 用 `soffice --headless --convert-to pdf` 再 `pdftoppm -png -r 80` 轉圖逐頁看。
- Codex adapter：用 `playwright` CLI 或 Codex 的瀏覽器能力操作本機網址；文件檢查同共用步驟。
- Claude adapter：可用桌面版內建瀏覽器（Browser pane）開本機網址實際操作，或用 `python-tools-python` 的 playwright 寫小腳本。
- AntiGravity adapter：用 AntiGravity 的瀏覽器工具開同一個本機網址；文件檢查同共用步驟。
- Fallback：沒有瀏覽器自動化時，請使用者打開網址玩一題，並在回報寫明「未經自動瀏覽器驗證」。
- Verification：遊戲沒有 console error、能完成一輪、每種誤解都會出現對應回饋；Word 的數學式是原生方程式、沒有方框缺字。

## Gotchas

各模式自己的坑寫在對應 reference 的 Gotchas／踩坑段落；以下是跨模式都會踩的。

- 課綱代碼不要憑記憶：這個版本的二次函數在九下（B6），和很多人的印象不同。實測時連根式的學習表現都曾被記錯（是 n-IV-5 不是 n-IV-2）。`make_exam_docx.py --verify-codes` 會逐一核對。
- 使用者說「修訂版 Bloom」或「六個層次」就用 `bloom_levels: 6`（記憶、理解、應用、分析、評鑑、創造）；沒指定時用台灣段考常見的四級（評鑑、創造併入分析），並在回報說明用了哪一種。
- 題目卷不能洩題：不出現答案、詳解、認知層次名稱；雙向細目表放答案卷。腳本會掃描，但題幹正常用到「分析」「理解」這類字也會被警告，要人工判斷。
- OMML 方程式片段不能以 `=`、`<`、`>`、`×` 這類符號開頭或結尾，LibreOffice 會多畫一個「¿」並吃掉符號；括號不要用 Word 的分隔符號物件，會被畫成細直線。`make_exam_docx.py` 已處理，自己寫 OMML 時要注意。
- 六款理解型遊戲（拖拉解題板、連線消除、坐標平面、十字交乘、根式湊數、密碼關）是 ES modules，雙擊 `index.html`（`file://`）打不開：起本機伺服器，或用 `bundle_single.py` 打包成單檔（會自動附上授權聲明）；八型小遊戲是單檔，雙擊就能玩。
- 遊戲預設用暱稱登入；要「班級-座號」才加 `?ns=class`。遊戲和 `my-log.html` 要用同一個網址與連接埠開（`localhost` 和 `127.0.0.1` 算不同來源，紀錄會讀不到）。
- 設計誘答時比「值」不比「文字」：「15」和「+15」文字不同但值相同，放進某一格可能反而成立；內容包測試會檢查。
- 複製遊戲範本做新遊戲時要改 `GAME_ID`，否則會和範本共用瀏覽器裡的進度資料；一律用 `new_game.py`，它也會改測試的路徑。
- 排序與配對不要用 HTML5 拖放：iPhone、iPad 的觸控不支援；範本已改成點選交換。
- `check_items.py` 用 SymPy 讀算式（內部會 eval），腳本已限制只收數字、字母與運算符號；規格檔若不是自己寫的，先人工看過再跑。找錯題只能驗「改完的答案代回原式成立」，錯在第幾步要人工逐步核對。
- Mac 沒有標楷體；轉圖檢查時用替代字型（見 `{{SYNC_ROOT}}/knowledge/文件轉圖字型.md`），正式檔保留原字型名。沒有 Word 的電腦只能用 LibreOffice 轉圖檢查，Word 裡的實際樣子要請使用者打開確認一次。

## 停止條件

- 範圍、題數或用途不明，使用者也沒回答：停在問題。
- 任一題答案驗算不一致、題目有歧義：修好或刪掉該題，不交出有疑問的題目。
- 遊戲測試沒過、瀏覽器有錯誤：修到通過，修不好照實回報。
- `../math-concept-page/` 不存在、或教材 repo 找不到又無法 clone：照實回報，改用使用者給的教材，不編造題庫內容或課綱代碼。
- 要上線、寄出、上傳到任何平台：先取得使用者同意。

## 驗收

- 出題：題目卷與答案卷都打開看過；每題答案驗算過；雙向細目表的代碼來自 `curriculum_108.json`，配分加總正確；題目卷不洩題。
- 遊戲：本機伺服器下能玩完一輪、沒有 console error；每條誤解規則都能被觸發並顯示錯在哪；隨機題的自動測試通過。
- 回報寫明產出位置、開啟方式、引用的題號、仍未驗證的部分。

## 授權與來源

出題流程、小遊戲範本與單人遊戲引擎改寫自 MIT 授權的 `teaching-exam-skills` 與 `math-game-templates`（作者 mathruffian-dot）；`check_items.py`、十字交乘、根式湊數改寫自 MIT 授權的 `math-classroom-kit`（著作權人不同，見 `LICENSE-math-classroom-kit`）。詳見 `NOTICE.md`、`LICENSE` 與 `LICENSE-math-classroom-kit`。分享遊戲或教學頁時，旁邊要附上這些授權檔（`new_game.py` 與 `bundle_single.py` 會自動帶上）。
AGENT_LAZYPACK_MATH_PRACTICE_KIT_SKILL_MD_0E95F5A366

# math-practice-kit/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/agents/openai.yaml" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "國中數學出題與單人練習遊戲"
  short_description: "國中數學段考出題（Word＋雙向細目表）、情境題、重點小遊戲、拖拉解題與連線消除"
  default_prompt: "用 $math-practice-kit 幫我出國中數學（年級、單元）的小考，或把教材做成單人練習小遊戲。"
AGENT_LAZYPACK_MATH_PRACTICE_KIT_AGENTS_OPENAI_YAML_DEB9755D27

# math-practice-kit/assets/exam-sample-check-fail.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/exam-sample-check-fail.json")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/exam-sample-check-fail.json" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_EXAM_SAMPLE_CHECK_FAIL_JSON_B3BF972D31'
{
  "meta": {"school_year": "115", "semester": "一", "grade": "八年級", "exam_name": "驗答案負例",
           "scope": "check 欄位故意寫錯的三題，用來確認會被擋下（預期 exit 1）", "total_points": 15,
           "file_stem": "exam-sample-check-fail"},
  "sections": [
    {
      "title": "一、選擇題", "type": "choice", "points_each": 5,
      "questions": [
        {"unit": "平方根與根式", "bloom": "應用", "codes": ["N-8-1"], "source": "負例：答案字母標錯",
         "stem": "計算 {sqrt(12)+sqrt(27)} 之值為何？",
         "options": ["{5sqrt(3)}", "{sqrt(39)}", "{6sqrt(3)}", "{5sqrt(6)}"], "answer": "C",
         "solution": "正解其實是 A", "check": {"kind": "value", "expect": "sqrt(12)+sqrt(27)"}},
        {"unit": "平方根與根式", "bloom": "應用", "codes": ["N-8-1"], "source": "負例：正解不是最簡根式",
         "stem": "把 {sqrt(72)} 化成最簡根式，結果為何？",
         "options": ["{6sqrt(2)}", "{3sqrt(8)}", "{36sqrt(2)}", "{6sqrt(3)}"], "answer": "B",
         "solution": "正解其實是 A", "check": {"kind": "form", "expect": "sqrt(72)"}},
        {"unit": "平方根與根式", "bloom": "理解", "codes": ["N-8-1"], "source": "負例：兩個敘述為真",
         "stem": "下列敘述何者正確？",
         "options": ["{sqrt(2) times sqrt(8)=4}", "{sqrt(8)=2sqrt(2)}", "{sqrt(2)+sqrt(8)=sqrt(10)}", "{3sqrt(2)<2sqrt(3)}"],
         "answer": "A", "solution": "A、B 都對，題目有兩個正解",
         "check": {"kind": "statement", "claims": [["sqrt(2)*sqrt(8)", "4"], "sqrt(8) = 2sqrt(2)", "sqrt(2)+sqrt(8) = sqrt(10)", "3sqrt(2) < 2sqrt(3)"]}}
      ]
    }
  ]
}
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_EXAM_SAMPLE_CHECK_FAIL_JSON_B3BF972D31

# math-practice-kit/assets/exam-sample-fig1.png
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/exam-sample-fig1.png")"
python3 - "{{SYNC_ROOT}}/skills/math-practice-kit/assets/exam-sample-fig1.png" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_EXAM_SAMPLE_FIG1_PNG_7908F4A926'
import base64
from pathlib import Path
import sys
payload = """iVBORw0KGgoAAAANSUhEUgAAAwwAAAKUCAIAAAAmXyi2AAAQAElEQVR4nOzdeZCUhYH38QccEUWI
LrqwQUuSIDoqo65jKbIy8ShNmdW465GUisCCERFBGSJ44OIRjQoKaBTwINGsm6yaENnyiAcRF0UX
gisih5rFIBQksFwiN/M+oX3btueZYY7u6af7+Xz+SD39TGOqLGfmy/P8uruspqYmAADgq1oHAADU
IpIAACKIJACACCIJACCCSAIAiCCSAAAiiCQAgAgiCQAggkgCAIggkgAAIogkAIAIIgkAIIJIAgCI
IJIAACKIJACACCIJACCCSAIAiCCSAAAiiCQAgAgiCQAggkgCAIggkgAAIogkAIAIIgkAIIJIAgCI
IJIAACKIJACACCIJACCCSAIAiCCSAAAiiCQAgAgiCQAggkgCAIggkgAAIogkAIAIIgkAIIJIAgCI
IJIAACKIJACACGUB5Nry5csvvvjiep7Qtm3bb37zm926dTvssMO6du1aWVlZVuY/RQDipVVNTU0A
ObV169aFCxcuW7Zs/PjxS5cuzfxSGEYHH3zwp59+Gn418+TYsWN79OgRAEBsiCTy6Pnnn7/mmmvS
Dy+66KKf/OQnqeOwk8aNG/fcc8+lHrZr1+7Xv/51WEsBAMSDTRJ51L59+8yHl112Wfr4kEMOueee
e0444YTUw02bNoWXnQIAiA2RRB7NmzcvfRxeKzrqqKMyv7r33nuff/756YcvvPDC9u3bAwCIB5FE
Hr322mvp4+985zutW2f/99apU6fMh3/+858DAIgHLykiX9auXTt//vz0w1NPPbX2cxYtWpT5sG3b
tgEAxINIIl9mz56d+fCUU06p/Zy5c+emj7t169axY8cAAOJBJJEvb7zxRvq4R48etQPoL3/5y5w5
c9IPe/fuHQBAbNgkkRc1NTWvvPJK+uHpp5+e9YTly5dfdNFFmzZtSj087rjjhg4dGgBAbIgk8mLJ
kiVr1qxJP+zVq1f6ePPmza+++uo//dM/pd9PsrKy8mc/+1nW+wUAQGG53UZevPnmm5kPn3322WnT
poXZtHr16swd0mmnnXbZZZeFN9pqv/ANAApLJJEXmYOk0K9+9avazznvvPOqq6sPOeSQAADix8eS
kHvhDbVjjjkm/fCmm276h3/4h02bNq1du/b9999/8cUXFy9enP7q5MmTzzzzzAAAYkYkkXuzZs26
/PLL0w/Dq0pf//rX0w+3bNkyZMiQGTNmpM+8/vrrricBEDeGIOTef/3Xf6WPu3btmllIwe53jHzo
oYfatWuXPjNmzJgAAGJGJJF7v/vd79LHZ5xxRu0ntGnT5qSTTko/DK8q7dq1KwCAOBFJ5NiKFSuW
Ll2afhj5aSSho48+OvNh+u0AACAmvLqNHMt68f8JJ5wQ+bTMd1EKbdy4MQCAOBFJ5Fjmi/979eq1
3377RT7tgw8+yHzYvXv3AADiRCSRSzt27Mh82VpVVVXk0/74xz++++676Yc9e/Zs06ZNAABxIpLI
pQULFqQ/ji346qeRZMp6Odt5550XAEDMiCRy6aWXXsp8WPsm2rZt2yZMmDBr1qz0mf79+1988cUB
AMSMV7eRM+vXr//FL36ReebDDz9MH3/++edvv/32ueeeO2nSpPTJc84554YbbggAIH684zY5EObR
okWL7rvvvjlz5mR96eijj+7QocOSJUuyXs7Ws2fPwYMHn3LKKQEAxJJIIgfuvffezOtDkTp37nzY
YYcdeuihXbp0OfXUU48//vgAAGJMJAEARLBJAgCIIJIAACKIJACACCIJACCCSAIAiCCSAAAiiCQA
gAgiCQAggkgCAIggkgAAIogkAIAIIgkAIIJIAgCIIJIAACKIJACACCIJACCCSAIAiCCSAAAiiCQA
gAgiCQAggkgCAIggkgAAIogkAIAIIgkAIIJIAgCIIJIAACKIJACACCIJACCCSAIAiCCSAAAiiCQA
gAgiCQAggkgCAIggkgAAIogkAIAIIgkAIIJIAgCIIJIAACKIJACACGUBxNvGjRsXLly4ZMmS8Lh7
9+7l5eXt27cPACDPRBLxtX379rvvvnvq1KlZ5wcOHDhixIi99947AIC8aVVTUxNA/Hz00UfXXXfd
Bx98EPnVY445ZuLEiYcddlgAAPkhkoijbdu2nX/++YsXL67nOUceeeT06dNbt7arAyAv/IIhjh5+
+OH6Cym0aNGiKVOmBACQH64kETu7du068cQT161bt8dnduzYcfbs2S4mAZAPfrsQO+ElooYUUmjN
mjX/+7//GwBAHogkYmfevHl5ejIANJy3AKC4bd26NQCAPBBJxM5RRx2VpycDQMO53UbsHHnkka1a
tWrIM8OnlZeXBwCQByKJ2Nl333379u3bkGdecsklbdu2DQAgD0QScTRy5Mju3bvX/5yampoVK1YE
AJAfIok4atOmzfjx48NLSnU9IfX+XjNmzKj9yW4AkBPeTJL42r59+9ixYx955JHMiVL6v9jUyb32
2uuZZ56pqKgIACCnRBJx169fv5kzZ6YfduzY8f/+7/8yn9CpU6cXX3yxQ4cOAQDkjtttxF1ZWVmr
DD169OjSpUvmE1atWjVs2LAAAHJKJFFkwvtrkydPDssp82R4qSm8KxcAQO6IJIpPeXn56NGjs07e
e++97733XgAAOSKSKEqXXXbZmWeemXlm586dgwYN2rBhQwAAuSCSKFbjxo2LHCd5LQIAOSGSKFb7
779/5Dhp0qRJAQA0m0iiiJWXl998881ZJ8MrTHPmzAkAoHlEEsWtT58+WeOk8Hbb4MGD165dGwBA
M4gkil7tcdKaNWuGDBlinARAc4gkil7kOGn27NkPPPBAAABNJZIoBeXl5TfddFPWyYkTJxonAdBk
IokScfnll0eOk1avXh0AQOOJJEpH5Dgp7KRdu3YFANBIIonSETlOmjt37oQJEwIAaCSRREkpLy+/
8cYbs04++OCDb731VgAAjSGSKDV9+/bNGieFhgwZYpwEQKOIJEpQ7XHSunXrjJMAaBSRRAmqa5wU
xlMAAA0jkihNkeOkSZMmvf766wEANIBIomRFjpOGDRu2cuXKAAD2RCRRymqPkzZu3Dho0KAdO3YE
AFAvkUQpixwnzZ8//5577gkAoF4iiRJXXl5+ww03ZJ187LHHjJMAqJ9IovT169cvcpy0YcOGAADq
IJJIhLFjx9YeJ4WdFABAHUQSidC+ffva46SZM2dOnTo1AIAoIomkKC8vHzVqVNbJu+6667333gsA
oBaRRIL0798/a5y0c+fOQYMGGScBUJtIIlnGjRvXqVOnzDOrVq0yTgKgNpFEsuy///6TJk3aa6+9
Mk/OnDnz8ccfDwAgg0gicSoqKmq/c9JPfvIT4yQAMokkkqh///69e/fOPLNz586rr77aOAmANJFE
Qk2YMKF9+/aZZ1asWGGcBECaSCKhOnToEHZS1knjJADSRBLJVVVVFd53yzppnARAikgi0UaNGtWj
R4/MM945CYAUkUSilZWVTZo0KWuc5J2TAAhEEnTu3DlynPTYY48FACSYSILocdLdd99tnASQZCIJ
/so4CYAsIgn+yjgJgCwiCb5gnARAJpEEXzJOAiBNJMFXGCcBkCKS4CuMkwBIEUmQra5x0qOPPhoA
kBgiCSJEjpPuuece4ySA5BBJEM04CSDhRBJEM04CSDiRBHUyTgJIMpEE9amqqvqXf/mXrJPGSQBJ
IJJgD0aOHGmcBJBAIgn2wDgJIJlEEuxZXeOkRx55JACgRIkkaJDIcdK9995rnARQqkQSNJRxEkCi
iCRoKOMkgEQRSdAIxkkAySGSoHGqqqoGDBiQddI4CaD0iCRotOuvv944CaDkiSRoNOMkgCQQSdAU
dY2TpkyZEgBQEkQSNFHkOGns2LHGSQClQSRB0xknAZQwkQRNZ5wEUMJEEjRLXeOkyZMnBwAUM5EE
zRU5Tho3bpxxEkBRE0mQA8ZJAKVHJEEOGCcBlB6RBLlhnARQYkQS5ExVVdXAgQOzThonARQpkQS5
9KMf/cg4CaA0iCTIJeMkgJIhkiDH6honhfEUAFA8RBLkXuQ46b777jNOAigiIgnywjgJoNiJJMgL
4ySAYieSIF+MkwCKmkiCPKqqqrriiiuyThonARQFkQT5NWLEiMhx0tq1awMAYkwkQX7VNU4aMmRI
TU1NAEBciSTIu8hx0uzZs32sG0CciSRoCZHjpLFjx86ZMycAIJZEErSQ2uOk8Hbb4MGDjZMA4kkk
QQuJHCetWbPGOAkgnkQStBzjJIAiIpKgRVVVVf3whz/MOmmcBBBDIglaWnV1tXESQPyJJGhpxkkA
RUEkQQHUNU7ysW4A8SGSoDAix0njxo0zTgKICZEEBWOcBBBnIgkKxjgJIM5EEhRSXeOkhx9+OACg
oEQSFFhVVdWVV16ZdfK+++4zTgIoLJEEhTd8+HDjJIC4EUlQeMZJADEkkiAWjJMA4kYkQVwYJwHE
ikiCGDFOAogPkQQxYpwEEB8iCeKlrnHSQw89FADQgkQSxE5VVdWgQYOyTt5///3GSQAtSSRBHFVX
V59wwgmZZ4yTAFqYSII4at26dXh/7YADDsg8aZwE0JJEEsTUQQcd9OCDD2adNE4CaDEiCeKrZ8+e
xkkAhSKSINaMkwAKRSRBrBknARSKSIK4q2uc9NOf/jQAIG9EEhSByHHS+PHjjZMA8kckQXEwTgJo
YSIJioNxEkALE0lQNIyTAFqSSIJiYpwE0GJEEhQZ4ySAliGSoMgYJwG0DJEExaeucVLtkwA0mUiC
ohQ5TpowYYJxEkCuiCQoVsZJAHklkqBYGScB5JVIgiJmnASQPyIJilvPnj2vuuqqrJPGSQDNJ5Kg
6A0fPtw4CSDnRBIUPeMkgHwQSVAK6honPfDAAwEATSKSoEREjpMmTpxonATQNCIJSodxEkAOiSQo
HcZJADkkkqCkGCcB5IpIglLTs2fP8BZb1knjJIDGEklQgq677jrjJIBmEklQgoyTAJpPJEFpqmuc
FN53CwBoAJEEJatnz57XXHNN1skHHnjgrbfeCgDYE5EEpWzo0KG1x0nDhg1bvXp1AEC9RBKUsrrG
SWEn7dq1KwCgbiIJSpx3TgJoGpEEpc84CaAJRBIkgnESQGOJJEgE4ySAxhJJkBTGSQCNIpIgQYyT
ABpOJEGyGCcBNJBIgmQxTgJoIJEEiWOcBNAQIgmSyDgJYI9EEiSUcRJA/UQSJJRxEkD9RBIkl3ES
QD1EEiSacRJAXUQSJJ1xEkAkkQRJZ5wEEEkkAcZJABFEEvBXxkkAWUQS8AXjJIBMIgn4gnESQCaR
BHzJOAkgTSQBX2GcBJAikoBsxkkAgUgCajNOAghEEhDJOAlAJAHRjJOAhBNJQJ2Mk4AkE0lAnYyT
gCQTSUB9jJOAxBJJwB4YJwHJJJKAPTNOAhJIJAF7ZpwEJJBIAhrEOAlIGpEENJRxEpAoIgloBOMk
IDlEEtAIxklAcogkoHGMk4CEEElAoxknAUkgkoCmME4C140H0wAAEABJREFUSp5IAprCOAkoeSIJ
aCLjJKC0iSSg6YyTgBImkoBmMU4CSpVIAprFOAkoVSIJaC7jJKAkiSQgB4yTgNIjkoDcME4CSoxI
AnLDOAkoMSIJyBnjJKCUiCQgl4yTgJIhkoAcM04CSoNIAnLMOAkoDSIJyD3jJKAEiCQgL4yTgGJX
FkC9FixYEF4A+Pjjj//85z8fcsgh3/jGN84888wuXboEsCdDhw598803586dmz6TGic9//zz4aWm
ACDeXEmiTmEVVVdXn3feeXfeeeef/vSnTp06LVy48Lbbbuvdu/fo0aM3btwYQL2Mk4CiJpKI9vnn
n/fr12/atGnt2rX71a9+9Ytf/OLHP/5xePDoo4+GX33qqaeuvvrqbdu2BVAv4ySgeIkkoo0ZM2bx
4sXhwahRoyorK9PnTzvttBEjRoQHs2bNmjp1agB7YpwEFCmRRIQdO3Y8++yzqeMzzjgj66sXXnhh
6uDtt98OoAG8cxJQjEQSET788MP0catWrbK+mp7czpkzJ4AGME4CipFIIsI+++yTPn7nnXeyvrpy
5crUwXHHHRdAwxgnAUVHJBHhm9/8ZufOnVPH999//+bNmzO/+pvf/CZ1UFVVFUCDGScBxUUkEe30
009PHSxdujTzhWxvvvnmuHHjwoNevXpdcsklATSGcRJQREQS0QYMGJA+fv3114cPH75q1ao77rij
T58+4Zmzzjpr8uTJ++67bwCNYZwEFBGRRLSuXbveeuut6YcvvPDCKaecMnXq1DPPPPPf/u3fHn74
YYVE0xgnAcVCJFGnyy67LH3TLeXss88OLwOcfPLJATSDcRJQFEQSEXbu3PnMM8+cc845r732Wrt2
7dLnX3rppVtuuaWmpiaA5jFOAuJPJJHtww8/vOCCC0aOHBn+ugpvq/3hD3+4+uqr01/95S9/Gd5u
C6B5jJOA+BNJfMWKFSsuvfTS+fPnh3/Lf/75588666yysrLhw4eHv7rSz/nXf/3Xjz76KIDmMU4C
Yk4k8aUNGzb0798//Nt8x44dH3nkkfQ7awe7b46E8ZR+GF5hCqDZjJOAOBNJfOnJJ59MXSIaM2bM
1772tayv3nLLLd26dUsdT5s27fPPPw+g2YyTgNgSSXwp/YG1tT/UNhTed6uurk4/XLZsWQDNZpwE
xJZI4gvbtm2bNWtWsPsdkjI/uy3TiSeemD52JYlcMU4C4kkk8YX0B4/Uo0OHDunj7t27B5AjxklA
DIkkvrD//vuH15CC3R/Wtn379sjnpG+xdevWLfP9k6D5jJOAuBFJfKmqqip18MILL0Q+Yfr06amD
zHcEgJwwTgLiRiTxpWuvvbZz587hwc0331x7l/3mm2+OHz8+PPj+979/zjnnBJBrxklArIgkvtSh
Q4cpU6YceuihmzZt+va3vz1p0qRFixatX7/+/fffHzNmTJ8+fcLn9O/ff/To0QHkh3ESEB+tfA4X
WbZu3Tp16tQnn3xy5cqV6ZPt2rWrrKwcPnz4McccE7SsgQMHzpgxI/3w9NNPf+SRRwJKV3hz7Qc/
+MHcuXMzT3bs2PH555/PfINTgHwTSdRpy5Ytn3766WeffRZeWwp/RQUFIpISaPXq1Wefffa6desy
T5588slhu7du7fo30EL8uKFObdu27dat23HHHVfAQiKZjJOAOBBJQBwZJwEFJ5KAmPLOSUBhiSQg
prxzElBYIgmIL+MkoIBEEhBrxklAoYgkIO6Mk4CCEElA3BknAQUhkoAiYJwEtDyRBBQH4ySghYkk
oGgYJwEtSSQBRcM4CWhJIgkoJsZJQIsRSUCRMU4CWoZIAoqPcRLQAkQSUHyMk4AWIJKAomScBOSb
SAKKlXESkFciCShixklA/ogkoIgZJwH5I5KA4macBOSJSAKKnnESkA8iCSgFxklAzokkoBQYJwE5
J5KAEmGcBOSWSAJKh3ESkEMiCSgpxklArogkoKQYJwG5IpKAUmOcBOSESAJKkHES0HwiCShNxklA
M4kkoDQZJwHNJJKAkmWcBDSHSAJKmXES0GQiCShxxklA04gkoMQZJwFNI5KA0mecBDSBSAISwTgJ
aCyRBCSFcRLQKCIJSArjJKBRRBKQIMZJQMOJJCBZjJOABhJJQOIYJwENIZKAxDFOAhpCJAFJZJwE
7JFIAhLKOAmon0gCkss4CaiHSAKSyzgJqIdIAhLNOAmoi0gCks44CYgkkgCMk4AIIgnAOAmIIJIA
/so4CcgikgC+YJwEZBJJAF8yTgLSRBLAl4yTgDSRBPAVxklAikgCyGacBAQiCSCScRIgkgAiGCcB
IgkgmnESJJxIAqiTcRIkmUgCqI9xEiSWSAKoj3ESJJZIAtgD4yRIJpEEsGfGSZBAIgmgQYyTIGlE
EkCDGCdB0ogkgIYyToJEEUkAjWCcBMkhkgAaxzgJEkIkATSOcRIkhEgCaDTjJEgCkQTQFMZJUPJE
EkATGSdBaRNJAE1knASlTSQBNJ1xEpQwkQTQLMZJUKpEEkBzGSdBSRJJAM1lnAQlSSQB5IBxEpQe
kQSQG8ZJUGJEEkDOGCdBKRFJADljnASlRCQB5JJxEpQMkQSQY8ZJUBpEEkDuGSdBCRBJALlnnAQl
QCQB5IVxEhQ7kQSQL8ZJUNREEkAeGSdB8RJJAHlknATFSyQB5JdxEhQpkQSQd8ZJUIxEEkBLME6C
oiOSAFqCcRIUHZEE0EKMk6C4iCSAlmOcBEVEJAG0KOMkKBYiCaBFGSdBsRBJAC3NOAmKgkgCKADj
JIg/kQRQGMZJEHMiCaAwjJMg5kQSQMEYJ0GciSSAQjJOgtgSSQAFZpwE8SSSAArMOAniSSQBFJ5x
EsSQSAKIBeMkiBuRBBAXxkkQKyIJIC6MkyBWRBJAjBgnQXyIJIB4MU6CmBBJALFjnARxIJIAYsc4
CeJAJAHEkXESFJxIAogp4yQoLJEEEF/GSVBAIgkgvoyToIBEEkCsGSdBoYgkgLgzToKCEEkARcA4
CVqeSAIoAsZJ0PJEEkBxME6CFiaSAIqGcRK0JJEEUEyMk6DFiCSAYmKcBC1GJAEUGeMkaBkiCaD4
GCdBCxBJAEXJOAnyTSQBFCXjJMg3kQRQrIyTIK9EEkARM06C/BFJAMXNOAnyRCQBFDfjJMgTkQRQ
9IyTIB9EEkApME6CnBNJACXCOAlySyQBlAjjJMgtkQRQOoyTIIdEEkBJMU6CXBFJAKXGOAlyQiQB
lBrjJMgJkQQUh3Xr1gU0mHESNJ9IAmJq/fr106ZNu/POOy+77LKKioqzzjoroDHqGie9/vrrAdAA
ZQFAnOzcufPtt99+9tlnw0IKH7Zr1+573/vegAEDTj755IBGuvbaa8N/me+88076TGqc9OKLL3bu
3DkA6iWSgBhZtGjRqFGj5s+fn3pYXV0d5tE+++wT0FThpaOzzz4782blxo0bBw0a9Mwzz5SV+RUA
9XG7DYiFLVu23H///d/97ndThXT66afPnDlz8ODBCqmZIsdJ4b/ku+++OwDqJZKAwtuwYcOll16a
/l1+0UUXTZo0qUuXLgG5EDlOevzxx42ToH4iCSiwsJAuv/zyd999N/XwkksuufPOO/faa6+A3Kn9
zkmhYcOGrVy5MgDqIJKAQtq4cWNYSOkRUp8+fW699dbWrf1oyrHId05KjZN27NgRAFH8JAIKacyY
MelC6tWr180336yQ8qSucdK4ceMCIIofRkDBTJ8+PfU6/2D3S/379esXPpw6derLL7+8fPnygFyL
HCdNmTLFOAkief0nUBjr16+/6aab0g83bdp0xRVXZD7hvPPOCy8sdezYMSB3hg4d+j//8z8zZ87M
POmdkyCSK0lAYTzxxBNhGKUfhhc5xo8f/9hjj11//fXhVaXwzHPPPXfaaaetWLEiIHfCu5kTJkzo
1KlT5knjJIgkkoACCH8rP/LII+mHQ4YMefLJJ88999xvf/vbV155ZXi77dBDDw12X14aNWqUz2TN
rQ4dOkyaNCnr9YPz58+/7777AiCDSAIKYNasWenLSL169Qpv97Rq1Sr91fA6R3ijLf3MGTNmBORU
RUXFiBEjsk5Onjz5rbfeCoD/TyQBBfD73/8+fTx06NDar2gLLymljxcsWBCQaz/84Q979+6ddTK8
pLd69eoA2E0kAQXwxhtvpA66detWWVlZ+wllZWWpO26hJUuWBORB7XHSunXrBg8e7P4mpIgkoKWF
v4PTb/Rc+2JG2rJly1IHf/nLXwLyIDVOyrzRGZo7d653ToIUkQS0tMxPpD/ppJMin7NmzZr0cffu
3QPyo6Kiorq6OutkWE7GSRCIJKDlZb7U/LDDDot8zscff5w+Fkl5NWjQoJNPPjnrpHESBCIJaHkH
HXRQ+vjAAw+MfM5vf/vb9PGRRx4ZkDfh7bYHH3ww6007jZMgEElAy2vdunXXrl3recJnn332y1/+
MnXco0ePyGU3ORSm6kMPPVR7nDR+/PgAEkwkAQVwxBFHpA6WLl1a+6vPP/98+nj06NFZv7zJh7BE
hw0blnXypz/9qXESSSaSgALo379/6mDx4sVZX1q/fv0dd9yROj7nnHNOOOGEgBYxZMgQ4yTIJJKA
AjjxxBNPO+20YPdb9WS+wn/z5s3h9YzUm3GHN9ruuuuugJaSGicdcMABmSeNk0gykQQUxu233x5m
0Jo1awYMGPD0008vWLBg+vTp559/fup9Js8666yf//zn+++/f0ALOvDAA8NOyjo5d+7ciRMnBpA8
ZQFAIfzd3/3df/zHf4RXkqZNmzZq1Kj0+VNPPfWSSy4JIymgEHr27BneYstKpQceeOCkk04KvxRA
krSqqakJIMYGDhyY+fmmp59+euanx1Mawns6f/rTnzp06PC3f/u3++23X0BBhTfX+vTpM3v27MyT
HTt2fOmll+p6ywYoSW63AYV3wAEHVFRUdO3aVSHFQevWrWu/c1J4YzS8wuTv1SSKK0nEXdaVpHwL
f0nPnz8/gMSbM2fOD37wg6zfEddee+0111wTQDK4kgRAhMrKyqFDh2adnDBhQhhPASSDSAIgWnjR
KOudk8ILS4MHD167dm0ACSCSAIgW+bFuxkkkh7cAoMjk6dVtxxxzzObNmwPgq1If65Y1Tpo9e3Z4
8uqrrw6gpLmSBEB9Kisrr7vuuqyT999/v3ESJU8kAbAHgwcPNk4igUQSAHtgnEQyiSQA9iw1Tgpr
KfPk7NmzJ0+eHECJEkkANEhlZWV1dXXWybFjx7733nsBlCKRBEBDDRo0qPY4KTy5YcOGAEqOSAKg
oVLjpE6dOmWeXLVq1bBhwwIoOSIJgEY48MADJ02atNdee2WenDlz5pQpUwIoLSIJgMapqKgYPnx4
1knjJEqPSAKg0QYNGtS7d+/MMzt37jROosSIJACaYsKECcZJlDaRBEBTdOjQIXKc9OijjwZQEkQS
AE1UUVHxox/9KOvkPffcY5xEaRBJADTdFVdcYZxEqRJJADSLcSjous0AAArASURBVBKlSiQB0Cx1
jZOmTp0aQDETSQA0V0VFxciRI7NO3nXXXQsXLgygaIkkAHJgwIABtcdJV1555WeffRZAcRJJAORG
7XHS8uXLq6urAyhOIgmA3IgcJ73yyis///nPAyhCIgmAnKmoqLjhhhuyTt55553GSRQjkQRALvXv
3//MM8/MPLNjxw7jJIpRWQDxFv54rampyXwYAPE2bty4c845Z/ny5ekz4fGwYcPCVFqyZEn4sHv3
7uXl5e3btw8gxlpl/vqBWNm+ffvdd9/9+OOPt2rVKn0y/C/2iiuuGDFixN577x3kzjHHHLN58+bw
YL/99ps/f34ANE94f+38889P/a0m/Ysm83s5NHDgwJx/L0MOud1GTH300Uf//M//PHXq1KyfquHD
Rx999MILL/zkk08CIK7CC0U33nhj8P8LqdVuWc/xvUzMiSTiaNu2bUOHDv3ggw/qesL7778/ePDg
Xbt2BUBc9e3b97TTTgtqXUDK5HuZOBNJxNHDDz+8ePHi+p+zaNGiKVOmBECMHXHEEfUUUorvZWLL
JonYCf9OeeKJJ65bt26PzywrKzv++OP3+CO4Lpl/8L//+79Tf5dt3bp1+P8eQOlqsR/74f/RH/7w
h507d+7xmR07dpw9e3b43RdAnIgkYie8y3buuec28Mnhf8BNjqTIf06u/oFAo76bfve7333rW98K
IE5kO7Ezb968AEgY3/jEkPdJgr9K/33XZSQoiK1btwYQMyKJ2DnqqKMCIGF84xNDIonYOfLII8PL
OQ1cy1VWVmZ9mmbDuWhEMrXYFHXnzp1z585tyDPDb8by8vIAYkYkETv77rtv3759f/azn+3xmf36
9Rs9enQAxNXtt9/ekO/l8Fu+bdu2AcSMV7cRR9u2bfve976X+oynuhx++OHPPfdcmzZtAiCufC9T
1Ly6jTgKf1yOHz8+vKRU1xPCv3ROnDjRT1WIOd/LFDWRREwdccQR8+bNGzhwYO0v9e/f/9133+3e
vXsAxJ7vZYqX223E3caNGxcuXJi6XB/+MC0vL2/fvn0AFBvfyxQdkQQAEMHtNgCACCIJACCCSAIA
iCCSAAAiiCQAgAgiCQAggkgCgC/s3LnziSeemDdvXgAiCQDSfvOb39x6661PP/10AEFQFgAAQbBh
w4bbbrstPPjggw8CcCUJAFIefPDBTZs2hQfz58/ftWtXQOKJJAAIPvroo8ceeyz9cPny5QGJJ5IA
ILjjjjsyH3788ccBiSeSAEi6V1999Y033sg8E15YCkg8kQRAom3duvX2228PD44++uj0ySVLlgQk
nkgCINGmTp26bNmy4447bvjw4emTixYtCki8VjU1NQEAJNLKlSt79eoVHvz6178++OCDTz311PSX
Fi9eXFbmjXISzZUkAJLr3nvvDf/3ggsuOPbYYzt37pz5pU8//TQg2UQSAAk1d+7cadOmhQfV1dXh
/7Zu3Tq86Zb+qu02IgmAJNq5c+ett94aHowYMaJTp06pk0cddVT6CSIJd1sBSKJnn312wYIF4S22
fv36pU927949fbx48eKAZBNJACTO+vXrU+8eefPNN++7777p89/61rfSxz7BDZFEc23evHnVqlWr
V6/euHFjTU3NwQcf/PWvf/1v/uZvWrVqlXrCG2+8Ef7cCU8GAPHwwAMPbNq0qbKy8jvf+U7m+cxI
Cm+3bdu2rU2bNgFJJZJoog0bNsyYMeM///M/X3vttcgnnHDCCRUVFeHTwmvat91226WXXhoAxMCH
H344derU1PFNN92U+aWsz7X95JNPDj/88ICkEkk02o4dO/793/99zJgx6TMdO3YM/0LWtWvX8ErS
3N2C3S8bSR0EX73ND1BYqffXDs3ZrZ5nfvzxxyIpyUQSjbNo0aLrr79+wYIFqYdHHHHEVVdddfbZ
Z2dekQ4vUN9yyy1PP/10+oyfMkBMvPzyy7NmzQoPnnnmmcw1UtrDDz8cXiNPHYfXnLLux5EoIolG
CK8M9e/fP7yRn3p4ySWXjB49uvYN+/DMj3/847333vupp54Kdl9nOuCAAwKAQtuyZUvqKvg111xz
/PHHRz7nuOOOS0eSF7glnPdJoqHCv3tdfPHF6UK68cYbw0vWdU0a99prr/An0aGHHhoe1/WTCKCF
PfrooytXrmzXrl349726nvONb3wjfbxw4cKABBNJNEh4f+3yyy9PP7zooosGDBhQ/x8JOym81BR8
9YO1AQrlk08+uf/++8ODq6666mtf+1pdT+vatWv6eOnSpZs3bw5IKpHEnm3cuPHqq69OPwyjJ3O1
XY+///u/D3bvlgKAQkvttcPLSH369KnnaV26dMl8+Mc//jEgqUQSexYm0bJly9IPR44c2bZt24b8
wW67HXnkkQFAQU2fPn3GjBnhQXijbf/996/nmXvvvXdqKpAyf/78gKQSSexB+AMi9QGQKeFlpFNO
OaWBf/aAAw546aWXDjvssACgcMK7Zun3Qzr22GPrf3JNTc3nn3+efphKK5JJJLEHqVv4aYMGDUq/
lTZAzG3evHnixIlnnHFG+kUnTz311DvvvLNx48baT165cuXs2bPDi+Vr1qxJn3zllVfCf8LChQt3
7NgRkDCtwmQOoA6LFi367ne/m34YXoIOf16UlXnnCKA4zJs378ILL6x9/pZbbunbt2/WybClwmtO
df2jXn311cxNN0ngtx31+f3vf5/5cODAgQoJKCLHH3/8xx9/3MAnhxkUQAa/8KjPyy+/nPnQi/kB
SA6RRJ3CG/Dvvvtu5pnMV3wAQGkTSdRp7dq1WWcOOuigAACSQSRRp8zXd4R69OgRAEBiiCTqlPV6
V/faAEgUkUSdst4EMuvCEgCUNm8mSZ3at2/fuXPn9MOPPvooAIDEEEnU56ijjkofh1eStm7d2sA/
WFNT46OzAShqIon69O7dO/Ph9OnTG/Kntm/fPnLkyKqqqm3btgUAUJxEEvX5/ve/n/k2/Pfcc8+W
LVvq/yOfffbZVVdd9eyzz/bv379NmzYBABQnkUR9wsoZM2ZM+mF4x23s2LH1fMrjggUL/vEf/3HG
jBlXXnllmEoBABQtH3DLnlVXV0+bNi39sGfPnuPGjevUqVPmc+bMmfPUU0/99re/DY+HDRt2zTXX
tGrVKgCAoiWS2LPwP5Innnjitttuyzx59NFHH3vssfvss88nn3zy4YcfLlu2LDzZsWPHhx56qLKy
MgCAIieSaKjwVtrQoUOXLl0a+dVDDz20b9++F1xwQYcOHQIAKH4iicZZuXJleN1oyZIlixcv3rx5
c9hGXbp0Ofzww8OrR61bm7gBUDpEEgBABH/1BwCIIJIAACKIJACACCIJACCCSAIAiCCSAAAiiCQA
gAgiCQAggkgCAIggkgAAIogkAIAIIgkAIIJIAgCIIJIAACKIJACACCIJACCCSAIAiCCSAAAiiCQA
gAgiCQAggkgCAIggkgAAIogkAIAIIgkAIIJIAgCIIJIAACKIJACACCIJACCCSAIAiCCSAAAiiCQA
gAgiCQAggkgCAIggkgAAIogkAIAIIgkAIIJIAgCIIJIAACKIJACACCIJACCCSAIAiCCSAAAiiCQA
gAgiCQAggkgCAIggkgAAIogkAIAIIgkAIIJIAgCIIJIAACKIJACACCIJACCCSAIAiCCSAAAiiCQA
gAj/DwAA//+i3dT5AAAABklEQVQDAHXsWojpTKzIAAAAAElFTkSuQmCC"""
Path(sys.argv[1]).write_bytes(base64.b64decode(payload))
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_EXAM_SAMPLE_FIG1_PNG_7908F4A926

# math-practice-kit/assets/exam-sample-geometry.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/exam-sample-geometry.json")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/exam-sample-geometry.json" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_EXAM_SAMPLE_GEOMETRY_JSON_41A9DA52C6'
{
  "figures": [
    {"id": "exam-sample-fig1", "type": "triangle",
     "config": {"subtype": "right", "vertex_labels": ["A", "B", "C"], "right_angle_at": "C",
                "vertices": {"A": [6, 8], "B": [0, 0], "C": [0, 8]},
                "side_labels": {"AC": "6", "BC": "8"}},
     "canvas": {"width": 260, "height": 220}}
  ],
  "options": {"format": "svg"}
}
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_EXAM_SAMPLE_GEOMETRY_JSON_41A9DA52C6

# math-practice-kit/assets/exam-sample.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/exam-sample.json")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/exam-sample.json" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_EXAM_SAMPLE_JSON_C7472F6688'
{
  "meta": {
    "school_year": "115",
    "semester": "一",
    "grade": "八年級",
    "subject": "數學",
    "exam_name": "範例試卷",
    "scope": "乘法公式、根式、分數與指數、二元一次聯立方程式、畢氏定理（範例）",
    "total_points": 100,
    "time_minutes": 45,
    "bloom_levels": 4,
    "blueprint_rows": "unit",
    "file_stem": "exam-sample"
  },
  "layout": {
    "font_cjk": "標楷體",
    "font_latin": "Times New Roman",
    "font_size": 12,
    "margin_cm": 1.8,
    "space_lines": 5
  },
  "sections": [
    {
      "title": "一、選擇題",
      "type": "choice",
      "points_each": 5,
      "questions": [
        {
          "unit": "乘法公式與多項式",
          "bloom": "記憶",
          "codes": [
            "A-8-1"
          ],
          "perf": [
            "a-IV-5"
          ],
          "stem": "下列哪一個式子是 {(a+b)^2} 的展開式？",
          "options": [
            "{a^2+b^2}",
            "{a^2+2ab+b^2}",
            "{a^2+ab+b^2}",
            "{2a+2b}"
          ],
          "answer": "B",
          "solution": "和的平方公式：{(a+b)^2=a^2+2ab+b^2}\n(A) 漏掉中間項 {2ab}；(C) 中間項少乘 2；(D) 把平方當成乘以 2",
          "topic": "和的平方公式",
          "check": {
            "kind": "value",
            "expect": "(a+b)^2"
          }
        },
        {
          "unit": "平方根與根式",
          "bloom": "應用",
          "codes": [
            "N-8-1"
          ],
          "perf": [
            "n-IV-5"
          ],
          "stem": "計算 {sqrt(12)+sqrt(27)} 之值為何？",
          "options": [
            "{5sqrt(3)}",
            "{sqrt(39)}",
            "{6sqrt(3)}",
            "{5sqrt(6)}"
          ],
          "answer": "A",
          "solution": "先化簡：{sqrt(12)=2sqrt(3)}，{sqrt(27)=3sqrt(3)}\n同類根式才能相加：{2sqrt(3)+3sqrt(3)=5sqrt(3)}\n(B) 根號內直接相加是常見錯誤",
          "source": "自編（誘答參考 114-08 的 trap）",
          "topic": "根式加減",
          "check": {
            "kind": "value",
            "expect": "sqrt(12)+sqrt(27)"
          },
          "variants": [
            {
              "stem": "計算 {sqrt(8)+sqrt(18)} 之值為何？",
              "options": [
                "{5sqrt(2)}",
                "{sqrt(26)}",
                "{6sqrt(2)}",
                "{5sqrt(4)}"
              ],
              "answer": "A",
              "solution": "先化簡：{sqrt(8)=2sqrt(2)}，{sqrt(18)=3sqrt(2)}\n同類根式才能相加：{2sqrt(2)+3sqrt(2)=5sqrt(2)}\n(B) 根號內直接相加；(C) 係數相乘；(D) 根號內也相加",
              "check": {
                "kind": "value",
                "expect": "sqrt(8)+sqrt(18)"
              }
            },
            {
              "stem": "計算 {sqrt(20)+sqrt(45)} 之值為何？",
              "options": [
                "{5sqrt(5)}",
                "{sqrt(65)}",
                "{6sqrt(5)}",
                "{5sqrt(10)}"
              ],
              "answer": "A",
              "solution": "先化簡：{sqrt(20)=2sqrt(5)}，{sqrt(45)=3sqrt(5)}\n同類根式才能相加：{2sqrt(5)+3sqrt(5)=5sqrt(5)}\n(B) 根號內直接相加；(C) 係數相乘；(D) 根號內也相加",
              "check": {
                "kind": "value",
                "expect": "sqrt(20)+sqrt(45)"
              }
            }
          ]
        },
        {
          "unit": "分數與指數的運算",
          "bloom": "應用",
          "codes": [
            "N-7-3"
          ],
          "perf": [
            "n-IV-2"
          ],
          "stem": "計算 {frac(2,3)-frac(3,4) div frac(9,8)} 之值為何？",
          "options": [
            "{-frac(17,96)}",
            "{-frac(2,27)}",
            "0",
            "{frac(4,3)}"
          ],
          "answer": "C",
          "solution": "先乘除後加減：{frac(3,4) div frac(9,8)=frac(3,4) times frac(8,9)=frac(2,3)}\n{=frac(2,3)-frac(2,3)}\n{=0}\n(A) 除法沒有倒數；(B) 由左往右先算減法",
          "topic": "分數四則",
          "check": {
            "kind": "value",
            "expect": "frac(2,3)-frac(3,4) div frac(9,8)"
          }
        },
        {
          "unit": "分數與指數的運算",
          "bloom": "理解",
          "codes": [
            "N-7-7"
          ],
          "perf": [
            "n-IV-3"
          ],
          "stem": "小明化簡 {2^10 times 2^3 div 2^5} 的過程如下：\n第一步：{=2^30 div 2^5}\n第二步：{=2^6}\n關於他的作法，下列敘述何者正確？",
          "options": [
            "第一步錯，應為 {2^13 div 2^5}，結果是 {2^8}",
            "第二步錯，應為 {2^25}",
            "兩步都正確",
            "第一步錯，應為 {2^7 div 2^5}，結果是 {2^2}"
          ],
          "answer": "A",
          "solution": "同底數相乘，指數相加：{2^10 times 2^3=2^(10+3)=2^13}\n同底數相除，指數相減：{2^13 div 2^5=2^(13-5)=2^8}\n小明把相乘誤做成指數相乘；(D) 是把指數相減當成相乘的規則",
          "source": "自編",
          "topic": "指數律找錯",
          "check": {
            "kind": "statement",
            "claims": [
              "2^10*2^3 = 2^13",
              "2^10*2^3 = 2^30",
              "2^10*2^3/2^5 = 2^6",
              "2^10*2^3 = 2^7"
            ]
          }
        },
        {
          "unit": "二元一次聯立方程式",
          "bloom": "分析",
          "codes": [
            "A-7-5"
          ],
          "perf": [
            "a-IV-4"
          ],
          "stem": "若二元一次聯立方程式 {cases(ax+by=7; bx+ay=8)} 的解為 {x=2}、{y=1}，則 {a+b} 之值為何？",
          "options": [
            "{-1}",
            "5",
            "6",
            "15"
          ],
          "answer": "B",
          "solution": "把 {x=2}、{y=1} 代入：{cases(2a+b=7; a+2b=8)}\n兩式相加：{3a+3b=15}，所以 {a+b=5}\n(A) 是 {a-b}；(C) 是 {ab}；(D) 忘了除以 3",
          "bloom_reason": "要由已知的解反推係數，並看出兩式相加可直接得到 a+b",
          "topic": "聯立方程式反推係數",
          "check": {
            "kind": "value",
            "expect": "a+b",
            "solve": [
              "2a+b=7",
              "a+2b=8"
            ]
          }
        },
        {
          "unit": "畢氏定理",
          "bloom": "應用",
          "codes": [
            "S-8-6"
          ],
          "perf": [
            "s-IV-7"
          ],
          "stem": "如圖(一)，直角三角形 ABC 中，{angle C=90deg}，{bar(AC)=6}，{bar(BC)=8}，則 {tri ABC} 的周長為何？",
          "figure": {
            "path": "exam-sample-fig1.png",
            "width_cm": 4.5,
            "caption": "圖(一)"
          },
          "options": [
            "14",
            "{14+sqrt(14)}",
            "{14+2sqrt(7)}",
            "24"
          ],
          "answer": "D",
          "solution": "畢氏定理：{bar(AB)^2=6^2+8^2=100}，{bar(AB)=10}\n周長 {=6+8+10=24}\n(A) 漏算斜邊；(B) 先加再開根號；(C) 把平方相減",
          "topic": "畢氏定理求周長",
          "check": {
            "kind": "value",
            "expect": "6+8+sqrt(6^2+8^2)"
          }
        },
        {
          "unit": "平方根與根式",
          "topic": "化最簡根式",
          "bloom": "應用",
          "codes": [
            "N-8-1"
          ],
          "perf": [
            "n-IV-5"
          ],
          "source": "自編",
          "stem": "把 {sqrt(72)} 化成最簡根式，結果為何？",
          "options": [
            "{3sqrt(8)}",
            "{2sqrt(18)}",
            "{6sqrt(2)}",
            "{36sqrt(2)}"
          ],
          "answer": "C",
          "solution": "{72=36 times 2}，所以 {sqrt(72)=sqrt(36)sqrt(2)=6sqrt(2)}\n(A)(B) 值相同，但根號內還有平方因數 4、9，不是最簡；(D) 36 沒有開根號就拿到外面",
          "check": {
            "kind": "form",
            "expect": "sqrt(72)"
          }
        },
        {
          "unit": "平方根與根式",
          "topic": "根式比大小",
          "bloom": "理解",
          "codes": [
            "N-8-1"
          ],
          "perf": [
            "n-IV-5"
          ],
          "source": "自編",
          "stem": "比較 {3sqrt(2)} 與 {2sqrt(3)} 的大小，下列何者正確？",
          "options": [
            "{3sqrt(2)<2sqrt(3)}",
            "{3sqrt(2)=2sqrt(3)}",
            "無法比較",
            "{3sqrt(2)>2sqrt(3)}"
          ],
          "answer": "D",
          "solution": "把係數放進根號：{3sqrt(2)=sqrt(18)}，{2sqrt(3)=sqrt(12)}\n{18>12}，所以 {3sqrt(2)>2sqrt(3)}\n(A) 只看根號內的 2 和 3",
          "check": {
            "kind": "relation",
            "a": "3sqrt(2)",
            "b": "2sqrt(3)",
            "means": [
              "<",
              "=",
              "無法比較",
              ">"
            ]
          }
        }
      ]
    },
    {
      "title": "二、非選擇題",
      "type": "essay",
      "questions": [
        {
          "unit": "二元一次聯立方程式",
          "codes": [
            "A-7-5"
          ],
          "perf": [
            "a-IV-4"
          ],
          "stem": "某飲料店的大杯飲料每杯 {x} 元、中杯每杯 {y} 元。下表是兩位客人的購買紀錄：",
          "table": [
            [
              "客人",
              "大杯（杯）",
              "中杯（杯）",
              "付款（元）"
            ],
            [
              "小華",
              "2",
              "3",
              "205"
            ],
            [
              "小美",
              "3",
              "1",
              "185"
            ]
          ],
          "parts": [
            {
              "label": "(1)",
              "bloom": "理解",
              "points": 15,
              "text": "依表格列出 {x}、{y} 的二元一次聯立方程式。",
              "answer": "{cases(2x+3y=205; 3x+y=185)}",
              "solution": "小華：2 杯大杯加 3 杯中杯共 205 元 → {2x+3y=205}\n小美：3 杯大杯加 1 杯中杯共 185 元 → {3x+y=185}",
              "space_lines": 4,
              "codes": [
                "A-7-4"
              ]
            },
            {
              "label": "(2)",
              "bloom": "應用",
              "points": 15,
              "text": "承(1)，大杯與中杯飲料各一杯多少元？",
              "answer": "大杯 50 元，中杯 35 元",
              "solution": "由 {3x+y=185} 得 {y=185-3x}\n代入 {2x+3y=205}：{2x+3(185-3x)=205}，{-7x=-350}，{x=50}\n{y=185-150=35}\n驗算：{2 times 50+3 times 35=205}，{3 times 50+35=185}",
              "codes": [
                "A-7-5"
              ]
            }
          ],
          "source": "自編（情境為自編）"
        },
        {
          "unit": "平方根與根式",
          "codes": [
            "N-8-1",
            "S-8-6"
          ],
          "perf": [
            "n-IV-5",
            "s-IV-7"
          ],
          "stem": "一個正方形花圃的面積是 98 平方公尺。阿傑想沿著花圃的一條對角線，拉直一條長 {frac(29,2)} 公尺的彩帶。",
          "parts": [
            {
              "label": "(1)",
              "bloom": "應用",
              "points": 12,
              "text": "花圃的邊長是多少公尺？請用最簡根式表示。",
              "answer": "{7sqrt(2)} 公尺",
              "solution": "邊長 {=sqrt(98)=sqrt(49 times 2)=7sqrt(2)}（公尺）",
              "space_lines": 4
            },
            {
              "label": "(2)",
              "bloom": "分析",
              "points": 18,
              "text": "彩帶的長度夠不夠從一個頂點拉到對角的頂點？請說明理由。",
              "answer": "夠",
              "solution": "對角線長 {=sqrt((7sqrt(2))^2+(7sqrt(2))^2)=sqrt(196)=14}（公尺）\n彩帶長 {frac(29,2)=14.5} 公尺\n{14.5>14}，所以彩帶夠長",
              "bloom_reason": "要先把情境轉成對角線長度，再和彩帶比較並說明理由",
              "rubric": [
                "算出對角線 14 公尺，和彩帶 14.5 公尺比較後寫出「夠」",
                "方法正確，但計算有小錯，或少了結論",
                "只算出邊長或對角線，沒有和彩帶比較",
                "空白、只寫「夠」沒有理由，或方法錯誤"
              ]
            }
          ],
          "topic": "根式應用判斷"
        }
      ]
    }
  ]
}
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_EXAM_SAMPLE_JSON_C7472F6688

# math-practice-kit/assets/games/LICENSE
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/LICENSE")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/LICENSE" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_LICENSE_BDEA4CC483'
MIT License

Copyright (c) 2026 mathruffian-dot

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
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_LICENSE_BDEA4CC483

# math-practice-kit/assets/games/site/my-log.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/my-log.html")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/my-log.html" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_MY_LOG_HTML_8AC1819032'
<!doctype html>
<html lang="zh-Hant">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>我的誤解紀錄</title>
  <meta name="description" content="整理這台裝置上所有遊戲的作答紀錄：每個遊戲最常犯的錯、各步驟第一次就做對的比例，並匯出 JSON 給下一步診斷用。">
  <link rel="stylesheet" href="shared/base.css">
  <style>
    h1 { font-size: 26px; margin: 0 0 4px; }
    h2 { font-size: 20px; margin: 0 0 8px; }
    .bar { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin: 12px 0; }
    .bar label { display: flex; gap: 6px; align-items: center; font-size: 16px; }
    .games { display: grid; gap: 12px; }
    .kpis { display: flex; flex-wrap: wrap; gap: 8px; margin: 8px 0; }
    .kpi { padding: 6px 12px; border-radius: 10px; background: var(--bg); font-size: 15px; }
    .kpi b { font-size: 20px; }
    table { width: 100%; border-collapse: collapse; font-size: 15px; }
    th, td { text-align: left; padding: 6px 4px; border-bottom: 1px solid var(--line); vertical-align: top; }
    th { color: var(--muted); font-weight: 600; }
    .n { text-align: right; white-space: nowrap; }
    code { font-size: 13px; color: var(--muted); }
    .scroll { overflow-x: auto; }
    .empty { text-align: center; padding: 32px 16px; }
  </style>
</head>
<body>
  <main class="wrap">
    <section class="panel">
      <h1>我的誤解紀錄</h1>
      <p class="muted" id="where"></p>
      <div class="bar">
        <label>誰：<select id="player"><option value="">全部</option></select></label>
        <label>期間：<select id="since">
          <option value="">全部</option><option value="1">今天</option><option value="7">最近 7 天</option><option value="30">最近 30 天</option>
        </select></label>
        <button type="button" id="refresh">重新整理</button>
        <button type="button" class="primary" id="download">下載 JSON</button>
      </div>
      <p class="muted">分群只看誤解代碼；「第一次就對」是每一題的每一步第一次作答就成立的比例。</p>
    </section>
    <div class="games" id="games"></div>
  </main>
  <script src="shared/mylog.js"></script>
  <script>
    (function () {
      const $ = (s) => document.querySelector(s);
      const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
      const pct = (r) => (r == null ? '—' : Math.round(r * 100) + '%');
      const when = (iso) => (iso ? new Date(iso).toLocaleString('zh-TW', { hour12: false }) : '—');
      let current = null;
      const labelCache = {};

      // 遊戲若在 games/<代碼>/content/index.js 匯出 kindLabel(代碼, 內容id)，就拿來顯示中文名稱。
      // 只有用 http 伺服器開時做得到（file:// 不能載入模組），失敗就只顯示代碼。
      async function labelsFor(summary) {
        if (location.protocol === 'file:') return;
        for (const g of summary.games) {
          if (!(g.game in labelCache)) {
            try { labelCache[g.game] = await import('./games/' + encodeURIComponent(g.game) + '/content/index.js'); }
            catch (e) { labelCache[g.game] = null; }
          }
          const mod = labelCache[g.game];
          if (!mod || typeof mod.kindLabel !== 'function') continue;
          for (const m of g.mistakes) {
            if (m.label) continue;
            const hint = m.items[0] && m.items[0].example && m.items[0].example.content;
            const name = mod.kindLabel(m.code, hint);
            if (name && name !== m.code) m.label = name;
          }
        }
      }

      function filters() {
        const days = Number($('#since').value || 0);
        let since = null;
        if (days) { const d = new Date(); d.setHours(0, 0, 0, 0); d.setDate(d.getDate() - (days - 1)); since = d.toISOString(); }
        return { player: $('#player').value || null, since };
      }

      async function load() {
        const events = MyLog.readEvents(localStorage);
        const players = [...new Set(events.map((e) => e.player).filter(Boolean))].sort();
        const sel = $('#player');
        const keep = sel.value;
        sel.innerHTML = '<option value="">全部</option>' + players.map((p) => `<option>${esc(p)}</option>`).join('');
        if (players.includes(keep)) sel.value = keep;
        const f = filters();
        const attempts = MyLog.collect(localStorage, f);
        current = MyLog.summarize(attempts, { source: 'my-log', player: f.player });
        await labelsFor(current);
        $('#where').textContent = `讀取這個瀏覽器在 ${location.protocol === 'file:' ? '本機檔案（file://）' : location.origin} 底下的遊戲紀錄：共 ${events.length} 筆事件、${attempts.length} 次作答。換瀏覽器或清除網站資料後就看不到。`;
        render(current);
      }

      function render(s) {
        const box = $('#games');
        if (!s.games.length) {
          box.innerHTML = '<section class="panel empty"><p>還沒有作答紀錄。先去玩遊戲，再回來看。</p></section>';
          $('#download').disabled = true;
          return;
        }
        $('#download').disabled = false;
        box.innerHTML = s.games.map((g) => `
          <section class="panel">
            <h2>${esc(g.game)}</h2>
            <div class="kpis">
              <span class="kpi">作答 <b>${g.attempts}</b> 次</span>
              <span class="kpi">答對 <b>${g.correct}</b></span>
              <span class="kpi">第一次就對 <b>${pct(g.firstTry.rate)}</b>（${g.firstTry.correct}/${g.firstTry.items}）</span>
              <span class="kpi">${esc(when(g.range.from))} ～ ${esc(when(g.range.to))}</span>
            </div>
            ${g.mistakes.length ? `<div class="scroll"><table>
              <thead><tr><th>最常犯的錯</th><th class="n">次數</th><th>最近一次</th></tr></thead>
              <tbody>${g.mistakes.map((m) => `<tr><td>${esc(m.label || m.code)}<br><code>${esc(m.code)}</code></td><td class="n">${m.count}</td><td>${esc(when(m.last))}</td></tr>`).join('')}</tbody>
            </table></div>` : '<p class="muted">這個遊戲目前沒有錯誤紀錄。</p>'}
            ${g.steps.length > 1 ? `<div class="scroll"><table>
              <thead><tr><th>步驟</th><th class="n">題數</th><th class="n">第一次就對</th></tr></thead>
              <tbody>${g.steps.map((st) => `<tr><td>${esc(st.step ?? '（不分步驟）')}</td><td class="n">${st.items}</td><td class="n">${pct(st.rate)}</td></tr>`).join('')}</tbody>
            </table></div>` : ''}
          </section>`).join('');
      }

      $('#refresh').addEventListener('click', load);
      $('#player').addEventListener('change', load);
      $('#since').addEventListener('change', load);
      $('#download').addEventListener('click', () => current && MyLog.download(current));
      window.addEventListener('storage', (e) => { if (e.key === 'mg-local-db-v1') load(); });
      load();
    })();
  </script>
</body>
</html>
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_MY_LOG_HTML_8AC1819032

# math-practice-kit/assets/games/site/games/chain-match/app.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/chain-match/app.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/chain-match/app.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CHAIN_MATCH_APP_JS_57A115D900'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
// T7 盤面連線消除：學生端（單人離線版）
// 網址參數：?content=math/ratio|chinese/idiom|english/affix（指定內容包）、?ns=class（改用班級-座號，預設暱稱）、?debug=1（自動化測試用）
// 改寫自 math-game-templates（MIT, mathruffian-dot）：拿掉老師開房（?room=）的等待、同步計時、斷線續玩，只留 3 分鐘自主練習。
// 操作：桌機／Android 預設拖曳（Pointer Events，rAF 節流、格子座標快取）；
//       iOS／iPadOS 預設點選模式（依序點格子、點最後一格取消、按「判定」），避免連續觸控拖曳讓 WebKit 記憶體爆掉。
import { getBackend, logEvent } from '../../shared/backend.js';
import { parsePlayer, remember, recall, queryParam } from '../../shared/identity.js';
import {
  GAME_ID, mulberry32, newSeed, createBoard, canAppend, areAdjacent, judge, removeAndRefill, findMove,
  applyResult, newStats, tilesOf, packDefaults,
} from './engine.js';
import { PACKS, getPack, DEFAULT_PACK } from './content/index.js';

const PRACTICE_SEC = 180;
const $ = (s) => document.querySelector(s);
const ns = queryParam('ns') === 'class' ? 'class' : 'demo'; // 自己在家玩：預設暱稱
const fixedPack = getPack(queryParam('content')) ? queryParam('content') : null;

// iOS／iPadOS（iPadOS 13 起會偽裝成 Mac，用觸控點數辨認）。不用螢幕寬度判斷。
const UA = navigator.userAgent || '';
const COARSE = typeof matchMedia === 'function' && matchMedia('(any-pointer: coarse)').matches;
const IS_IOS = /iPad|iPhone|iPod/.test(UA) || (/Macintosh/.test(UA) && (navigator.maxTouchPoints || 0) > 1 && COARSE);
const DEFAULT_MODE = IS_IOS ? 'tap' : 'drag';

const S = {
  be: null, player: null, packId: fixedPack || DEFAULT_PACK, pack: null,
  started: false, ended: false,
  rng: null, board: null, chain: [], stats: newStats(), startedAt: 0, endsAt: 0, lastOpAt: 0,
  busy: false, failPath: [], hintLevel: 0, hintPath: null, noCombo: false, hints: 0, shuffles: 0,
  mode: recall(GAME_ID, 'input-mode') === 'tap' || recall(GAME_ID, 'input-mode') === 'drag' ? recall(GAME_ID, 'input-mode') : DEFAULT_MODE,
  cells: [], prevIds: [],
};

// ---------- 小工具 ----------
function toast(msg, ms = 2000) {
  const t = $('#toast');
  t.textContent = msg;
  t.classList.remove('hidden');
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => t.classList.add('hidden'), ms);
}
function show(id) {
  for (const el of document.querySelectorAll('.screen')) el.classList.toggle('hidden', el.id !== id);
}
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const mmss = (ms) => {
  const s = Math.max(0, Math.ceil(ms / 1000));
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
};
const log = (kind, payload) => logEvent({ game: GAME_ID, room: null, player: S.player, kind, payload: { v: 1, content: S.packId, ...payload } });

// 窄螢幕（手機直拿）把橫長盤面轉成直長，讓每格維持 ≥ 48px；8 方向相鄰不受影響
function packForScreen(packIn) {
  const p = packDefaults(packIn);
  let { cols, rows } = p.board;
  if (window.innerWidth < 560 && cols > rows) [cols, rows] = [rows, cols];
  return { ...p, board: { cols, rows } };
}

// ---------- 開始畫面 ----------
function initStart() {
  $('#ns-badge').textContent = ns === 'demo' ? '暱稱登入' : '班級版';
  $('#id-label').textContent = ns === 'demo' ? '暱稱（1～12 字，不要用真實姓名）' : '班級-座號（例：715-08）';
  $('#player-input').placeholder = ns === 'demo' ? '例：連線小高手' : '715-08';
  $('#player-input').value = recall(GAME_ID, `player:${ns}`) || '';
  const box = $('#pack-picker');
  if (fixedPack) {
    const p = getPack(fixedPack);
    box.innerHTML = `<p>練習內容：<b>${esc(p.subject)}｜${esc(p.title)}</b>　<span class="muted">${esc(p.unit)}</span></p>`;
  } else {
    box.innerHTML = '<p class="muted">選一個內容包：</p>' + PACKS.map((p) => `
      <label class="pick"><input type="radio" name="pack" value="${esc(p.id)}" ${p.id === S.packId ? 'checked' : ''}>
        <span><b>${esc(p.subject)}｜${esc(p.title)}</b><br><small class="muted">${esc(p.unit)}</small></span></label>`).join('');
    box.addEventListener('change', (e) => { if (e.target.name === 'pack') S.packId = e.target.value; });
  }
  $('#start-note').textContent = `自主練習：${PRACTICE_SEC / 60} 分鐘拚分數。`;
  $('#start-form').addEventListener('submit', (e) => { e.preventDefault(); start(); });
  show('screen-start');
}

async function start() {
  const player = parsePlayer($('#player-input').value, ns);
  if (!player) { toast(ns === 'demo' ? '暱稱要 1～12 個字' : '請輸入 班級-座號，例如 715-08'); return; }
  S.player = player;
  remember(GAME_ID, `player:${ns}`, player);
  $('#who').textContent = player;
  $('#start-btn').disabled = true;
  try {
    S.be = await getBackend();
    $('#mode-badge').classList.toggle('hidden', S.be.mode !== 'local');
    log('join', { ns, mode: 'practice' });
    startGame(Date.now() + PRACTICE_SEC * 1000);
  } catch (err) {
    console.error(err);
    toast('連線失敗：' + (err.message || err));
    $('#start-btn').disabled = false;
  }
}

// ---------- 遊戲 ----------
function startGame(endsAt) {
  S.pack = packForScreen(getPack(S.packId));
  S.rng = mulberry32(newSeed());
  S.board = createBoard(S.pack, S.rng);
  S.chain = []; S.failPath = []; S.hintPath = null; S.hintLevel = 0; S.noCombo = false;
  S.stats = newStats(); S.hints = 0; S.shuffles = 0;
  S.started = true; S.ended = false;
  S.startedAt = Date.now(); S.lastOpAt = Date.now(); S.endsAt = endsAt;
  $('#st-title').textContent = S.pack.title;
  $('#rule').textContent = S.pack.instructions;
  buildBoard();
  renderBoard(false);
  renderChain();
  setMode(S.mode);
  setFeedback(null);
  updateStatus();
  show('screen-play');
}
const playing = () => S.started && !S.ended && !S.busy;

function updateStatus() {
  $('#st-score').textContent = S.stats.score;
  $('#st-combo').textContent = S.stats.combo;
  const sub = $('#submit-btn');
  const n = S.chain.length;
  sub.disabled = !playing() || n < Math.max(2, S.pack?.minLen || 2);
  $('#undo-btn').disabled = !playing() || n === 0;
  $('#clear-btn').disabled = !playing() || n === 0;
  $('#hint-btn').textContent = `提示 ${S.hintLevel}/3`;
  $('#hint-btn').disabled = !playing();
}

// ---------- 盤面繪製 ----------
function buildBoard() {
  const { cols, rows } = S.board;
  const el = $('#board');
  el.style.setProperty('--cols', cols);
  el.style.setProperty('--rows', rows);
  $('#board-wrap').style.setProperty('--cols', cols);
  $('#board-wrap').style.setProperty('--rows', rows);
  el.innerHTML = '';
  S.cells = [];
  S.prevIds = [];
  for (let y = 0; y < rows; y++) {
    for (let x = 0; x < cols; x++) {
      const c = document.createElement('div');
      c.className = 'cell';
      c.setAttribute('role', 'gridcell');
      c.dataset.x = x; c.dataset.y = y;
      c.innerHTML = '<span class="tile"></span><i class="ord"></i>';
      el.appendChild(c);
      S.cells.push(c);
      S.prevIds.push(null);
    }
  }
}
function renderBoard(animate = true) {
  const { cols, rows, grid } = S.board;
  for (let y = 0; y < rows; y++) {
    for (let x = 0; x < cols; x++) {
      const i = y * cols + x;
      const t = grid[y][x];
      const c = S.cells[i];
      if (!t) { c.querySelector('.tile').textContent = ''; S.prevIds[i] = null; continue; }
      if (S.prevIds[i] !== t.id) {
        const span = c.querySelector('.tile');
        span.textContent = t.text;
        // 依字元寬度調字級：中文字與 1～2 位數字最大；英文詞素越長越小（不換行）
        const len = [...t.text].reduce((a, ch) => a + (/[⺀-鿿]/.test(ch) ? 1.6 : 1), 0);
        c.classList.toggle('l3', len > 2.5 && len < 5);
        c.classList.toggle('l5', len >= 5 && len < 8);
        c.classList.toggle('l8', len >= 8);
        c.classList.remove('tag-prefix', 'tag-root', 'tag-suffix');
        if (t.tag === 'prefix' || t.tag === 'root' || t.tag === 'suffix') c.classList.add('tag-' + t.tag);
        c.setAttribute('aria-label', t.text);
        if (animate) {
          c.classList.remove('drop');
          void c.offsetWidth; // 重新觸發動畫
          c.classList.add('drop');
        }
        S.prevIds[i] = t.id;
      }
    }
  }
}
const key = (p) => p.y * S.board.cols + p.x;
function renderChain() {
  if (!S.board) return;
  const sel = new Map(S.chain.map((p, i) => [key(p), i + 1]));
  const bad = new Set(S.failPath.map(key));
  const hint = new Map((S.hintLevel >= 3 && S.hintPath ? S.hintPath : S.hintLevel === 2 && S.hintPath ? S.hintPath.slice(0, 1) : []).map((p, i) => [key(p), i + 1]));
  S.cells.forEach((c, i) => {
    c.classList.toggle('sel', sel.has(i));
    c.classList.toggle('bad', bad.has(i));
    c.classList.toggle('hint', hint.has(i));
    c.querySelector('.ord').textContent = sel.has(i) ? sel.get(i) : hint.has(i) && S.hintLevel >= 3 ? hint.get(i) : '';
  });
  const { cols, rows } = S.board;
  const line = S.chain.length ? S.chain : S.failPath;
  const pts = line.map((p) => `${((p.x + 0.5) / cols) * 100},${((p.y + 0.5) / rows) * 100}`).join(' ');
  $('#chain-line').innerHTML = line.length > 1 ? `<polyline points="${pts}" class="${S.chain.length ? '' : 'bad'}"/>` : '';
  // 即時預覽目前串出的關係
  const pv = $('#preview');
  if (S.chain.length) {
    const tiles = tilesOf(S.board, S.chain);
    const text = S.pack.preview ? S.pack.preview(tiles) : tiles.map((t) => t.text).join(' ');
    const need = S.pack.minLen - S.chain.length;
    pv.innerHTML = `<b>${esc(text)}</b>${need > 0 ? `<span class="muted">　還要 ${need} 格</span>` : ''}`;
  } else {
    pv.innerHTML = `<span class="muted">${S.mode === 'tap' ? '依序點相鄰方塊，按「判定」送出；點最後一格可取消' : '按住方塊拖過相鄰方塊，放開就判定；往回拖可取消'}</span>`;
  }
  updateStatus();
}
function setFeedback(fb) {
  const el = $('#feedback');
  if (!fb) { el.className = 'feedback empty'; el.innerHTML = '&nbsp;'; return; }
  el.className = `feedback ${fb.type}`;
  el.innerHTML = fb.html;
}

// ---------- 輸入：點選與拖曳 ----------
function setMode(mode) {
  S.mode = mode;
  remember(GAME_ID, 'input-mode', mode);
  $('#mode-btn').textContent = mode === 'tap' ? '點選模式' : '拖曳模式';
  $('#mode-btn').title = mode === 'tap' ? '目前：點選模式（按一下改成拖曳）' : '目前：拖曳模式（按一下改成點選）';
  $('#board').classList.toggle('drag-mode', mode === 'drag');
  cancelDrag();
  renderChain();
}
function clearMarks() {
  if (S.failPath.length) { S.failPath = []; }
  const fb = $('#feedback');
  if (fb.classList.contains('err')) fb.classList.add('stale');
}

// 格子座標快取：只在按下時量一次盤面位置（不在每次移動時 getBoundingClientRect）
let rectCache = null;
function cacheRect() {
  const r = $('#board').getBoundingClientRect();
  rectCache = { left: r.left, top: r.top, w: r.width / S.board.cols, h: r.height / S.board.rows };
}
function cellFromPoint(x, y, strict) {
  if (!rectCache) cacheRect();
  const { left, top, w, h } = rectCache;
  const cx = Math.floor((x - left) / w), cy = Math.floor((y - top) / h);
  if (cx < 0 || cy < 0 || cx >= S.board.cols || cy >= S.board.rows) return null;
  if (strict) {
    // 拖斜角時不要誤抓到旁邊的格子：要靠近格子中心
    const dx = x - (left + (cx + 0.5) * w), dy = y - (top + (cy + 0.5) * h);
    const r = Math.min(w, h) * 0.42;
    if (dx * dx + dy * dy > r * r) return null;
  }
  return { x: cx, y: cy };
}

function tapCell(c) {
  const chain = S.chain;
  const last = chain[chain.length - 1];
  if (!last) { S.chain = [c]; }
  else if (last.x === c.x && last.y === c.y) { chain.pop(); }
  else if (chain.some((p) => p.x === c.x && p.y === c.y)) { toast('這格已經在鏈裡了；點最後一格可以取消'); return; }
  else if (chain.length >= S.pack.maxLen) { toast(`一條鏈最多 ${S.pack.maxLen} 格，按「判定」送出`); return; }
  else if (!areAdjacent(last, c)) { toast('只能接在最後一格旁邊（上下左右或斜角）'); return; }
  else chain.push(c);
  renderChain();
}

let dragging = false, activePointer = null, pending = null, rafQueued = false;
function dragTo(c) {
  const chain = S.chain;
  const last = chain[chain.length - 1];
  if (!last || (last.x === c.x && last.y === c.y)) return;
  const prev = chain[chain.length - 2];
  if (prev && prev.x === c.x && prev.y === c.y) { chain.pop(); renderChain(); return; } // 往回拖＝取消最後一格
  if (canAppend(S.board, chain, c, S.pack.maxLen)) { chain.push(c); renderChain(); }
}
function cancelDrag() {
  rafQueued = false;   // 分頁在背景時 rAF 不會執行，取消時一併重設，回來後才能繼續拖
  if (!dragging) return;
  dragging = false; activePointer = null; pending = null;
  S.chain = [];
  renderChain();
}
function onPointerDown(e) {
  if (!playing()) return;
  cacheRect();
  const loose = cellFromPoint(e.clientX, e.clientY, false);
  clearMarks();
  if (S.mode === 'tap') {
    if (loose) tapCell(loose);
    return;
  }
  if (e.cancelable) e.preventDefault();
  if (!loose) return;
  dragging = true; activePointer = e.pointerId;
  try { $('#board').setPointerCapture(e.pointerId); } catch {}
  S.chain = [loose];
  renderChain();
}
function onPointerMove(e) {
  if (!dragging || e.pointerId !== activePointer) return;
  if (e.cancelable) e.preventDefault();
  pending = { x: e.clientX, y: e.clientY };
  if (rafQueued) return;
  rafQueued = true;
  requestAnimationFrame(() => {   // rAF 節流：最多每幀處理一次
    rafQueued = false;
    const p = pending; pending = null;
    if (!p || !dragging) return;
    const c = cellFromPoint(p.x, p.y, true);
    if (c) dragTo(c);
  });
}
function onPointerUp(e) {
  if (!dragging || e.pointerId !== activePointer) return;
  dragging = false; activePointer = null; pending = null;
  try { $('#board').releasePointerCapture(e.pointerId); } catch {}
  if (S.chain.length >= 2) submit();
  else { S.chain = []; renderChain(); }
}

// ---------- 判定 ----------
function submit() {
  if (!playing() || !S.chain.length) return;
  const path = S.chain.slice();
  S.chain = [];
  const tiles = tilesOf(S.board, path);
  const texts = tiles.map((t) => t.text);
  const res = judge(S.pack, S.board, path);
  const now = Date.now();
  const ms = now - S.lastOpAt;
  S.lastOpAt = now;
  const noCombo = S.noCombo && res.ok;
  const { stats, points, mult } = applyResult(S.stats, res, { noCombo });
  S.stats = stats;
  if (res.ok) {
    S.noCombo = false; S.hintLevel = 0; S.hintPath = null;
    log('chain_ok', { tiles: texts, len: path.length, gain: res.gain ?? path.length - 2, points, combo: stats.combo, score: stats.score, summary: res.summary, ms });
    const comboTxt = stats.combo >= 2 ? `　連擊 ${stats.combo}${mult > 1 ? `（×${mult.toFixed(1)}）` : ''}` : '';
    setFeedback({ type: 'ok', html: `✓ ${esc(res.summary)}　<b>+${points}</b>${comboTxt}${noCombo ? '<span class="muted">（用了示範提示，這次不加倍率）</span>' : ''}` });
    celebrate(path, points);
  } else {
    log('chain_fail', { tiles: texts, len: path.length, kind: res.kind, counted: !!res.counted, score: stats.score, ms, errLabel: S.pack.misconceptions?.[res.kind] || null });
    S.failPath = path;
    const cost = res.counted ? (points < 0 ? '（−1 分，連擊歸零）' : '（連擊歸零）') : '（這次不扣分）';
    setFeedback({ type: 'err', html: `✗ ${esc(res.reason)}<span class="muted">${cost}</span>` });
    renderChain();
  }
  updateStatus();
}

function celebrate(path, points) {
  S.busy = true;
  for (const p of path) S.cells[key(p)].classList.add('ok');
  const fg = $('#float-gain');
  fg.textContent = `+${points}`;
  fg.classList.remove('hidden', 'go');
  void fg.offsetWidth;
  fg.classList.add('go');
  renderChain();
  setTimeout(() => {
    for (const p of path) S.cells[key(p)].classList.remove('ok');
    const r = removeAndRefill(S.pack, S.board, path, S.rng);
    S.board = r.board;
    if (r.info.shuffled || r.info.replanted) {
      S.shuffles++;
      log('shuffle', { reason: 'no_move', shuffled: r.info.shuffled, replanted: r.info.replanted });
      toast('盤面上找不到成立的組合了，自動洗牌');
    }
    renderBoard(true);
    S.busy = false;
    renderChain();
    fg.classList.add('hidden');
    if (S.endsAt && Date.now() >= S.endsAt) finish();
  }, 420);
}

// ---------- 提示（三層） ----------
function hint() {
  if (!playing()) return;
  S.hintLevel = Math.min(3, S.hintLevel + 1);
  S.hints++;
  if (!S.hintPath) S.hintPath = findMove(S.pack, S.board, { rng: mulberry32(newSeed()) });
  log('hint', { level: S.hintLevel });
  S.chain = [];
  if (S.hintLevel === 1) {
    setFeedback({ type: 'info', html: `提示 1／3（策略）：${esc(S.pack.instructions)}${S.pack.hintStrategy ? '<br>' + esc(S.pack.hintStrategy) : ''}` });
  } else if (S.hintLevel === 2) {
    setFeedback({ type: 'info', html: '提示 2／3：從<b>閃爍的方塊</b>開始，看看旁邊能接什麼。' });
  } else {
    S.noCombo = true;
    setFeedback({ type: 'info', html: '提示 3／3（示範）：照閃爍的編號順序串一次。<span class="muted">這次成功不加連擊倍率。</span>' });
  }
  renderChain();
}

// ---------- 計時與結束 ----------
function tick() {
  if (!S.started || S.ended) return;
  const left = S.endsAt - Date.now();
  const t = $('#st-time');
  t.textContent = mmss(left);
  t.parentElement.classList.toggle('urgent', left <= 15000);
  if (left <= 0 && !S.busy) finish();
}
setInterval(tick, 250);

async function finish() {
  if (S.ended || !S.started) return;
  S.ended = true;
  cancelDrag();
  S.chain = [];
  const durationSec = Math.round((Math.min(Date.now(), S.endsAt) - S.startedAt) / 1000);
  const st = S.stats;
  log('game_end', { score: st.score, matches: st.matches, tries: st.tries, fails: st.fails, maxCombo: st.maxCombo, hints: S.hints, shuffles: S.shuffles, durationSec, mode: 'practice' });
  showEnd();
  try {
    await S.be.submitScore({ game: GAME_ID, name: S.player, score: st.score, meta: { content: S.packId, matches: st.matches, maxCombo: st.maxCombo, tries: st.tries, room: null, ns, durationSec } });
  } catch (err) { console.warn('成績上傳失敗', err); }
  loadLeaderboard();
}

function showEnd() {
  const pack = getPack(S.packId);
  const st = S.stats;
  $('#end-title').textContent = '時間到！';
  $('#end-summary').innerHTML = `<div class="kpis">
        <div class="kpi"><b>${st.score}</b><span>分數</span></div>
        <div class="kpi"><b>${st.matches}</b><span>成立的關係</span></div>
        <div class="kpi"><b>${st.tries ? Math.round((st.matches / st.tries) * 100) + '%' : '—'}</b><span>成立率</span></div>
        <div class="kpi"><b>${st.maxCombo}</b><span>最高連擊</span></div>
      </div>
      <p class="muted">想一想：哪一種錯最常出現？下一局先避開它。</p>`;
  $('#board-pack').textContent = `${pack.subject}｜${pack.title}`;
  // 用目前的網址（不用 './'）：打包成單一 HTML、用 file:// 開時，'./' 會指到資料夾而不是這個檔案
  const u = new URL(location.href);
  u.search = ''; u.hash = '';
  u.searchParams.set('content', S.packId);
  if (ns === 'class') u.searchParams.set('ns', 'class');
  $('#again-link').href = u.pathname + u.search;
  show('screen-end');
}

async function loadLeaderboard() {
  const ol = $('#leader');
  try {
    const be = S.be || await getBackend();
    // API 只能依 game 取前 N 名，依內容包在前端篩選
    const rows = (await be.topScores(GAME_ID, 200)).filter((r) => (r.meta?.content || '') === S.packId).slice(0, 10);
    ol.innerHTML = rows.length
      ? rows.map((r) => `<li class="${r.name === S.player ? 'me' : ''}"><span>${esc(r.name)}</span><b>${r.score}</b><small class="muted">${r.meta?.matches ?? 0} 組・連擊 ${r.meta?.maxCombo ?? 0}</small></li>`).join('')
      : '<li class="muted">還沒有成績</li>';
  } catch {
    ol.innerHTML = '<li class="muted">排行榜讀取失敗</li>';
  }
}

// ---------- 啟動 ----------
function bind() {
  const board = $('#board');
  board.addEventListener('pointerdown', onPointerDown);
  board.addEventListener('pointermove', onPointerMove);
  board.addEventListener('pointerup', onPointerUp);
  board.addEventListener('pointercancel', cancelDrag);
  board.addEventListener('lostpointercapture', (e) => { if (dragging && e.pointerId === activePointer) onPointerUp(e); });
  board.addEventListener('contextmenu', (e) => e.preventDefault());
  window.addEventListener('blur', cancelDrag);
  window.addEventListener('resize', () => { rectCache = null; });
  window.addEventListener('scroll', () => { rectCache = null; }, { passive: true });
  document.addEventListener('visibilitychange', () => { if (document.visibilityState !== 'visible') cancelDrag(); });
  $('#submit-btn').addEventListener('click', submit);
  $('#undo-btn').addEventListener('click', () => { if (!playing()) return; S.chain.pop(); renderChain(); });
  $('#clear-btn').addEventListener('click', () => { if (!playing()) return; S.chain = []; renderChain(); });
  $('#hint-btn').addEventListener('click', hint);
  $('#mode-btn').addEventListener('click', () => setMode(S.mode === 'tap' ? 'drag' : 'tap'));
}
bind();
// ?debug=1：把狀態與引擎函式掛到 window.__chainMatch，供瀏覽器自動化測試（本 skill 新增）
if (queryParam('debug') === '1') window.__chainMatch = { S, judge, findMove, tilesOf, submit, tapCell, setMode, mulberry32 };
initStart();
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CHAIN_MATCH_APP_JS_57A115D900

# math-practice-kit/assets/games/site/games/chain-match/engine.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/chain-match/engine.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/chain-match/engine.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CHAIN_MATCH_ENGINE_JS_D4C3778501'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
// T7 盤面連線消除：共用盤面引擎（純邏輯，不碰 DOM，可用 node:test 測試）
// 每個科目只提供「內容包」（content/<科目>/<主題>.js），引擎負責：
//   盤面生成（種入保證成立的鏈）、相鄰與鏈的合法性、有界搜尋 hasMove、洗牌、消除後掉落補位、計分。
// 所有亂數都從參數 rng 來（mulberry32），測試可以固定種子重現。

export const GAME_ID = 'chain-match';

export const NEIGHBOR8 = [
  [-1, -1], [0, -1], [1, -1],
  [-1, 0], [1, 0],
  [-1, 1], [0, 1], [1, 1],
];

export function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export const newSeed = () => (Math.random() * 2 ** 32) >>> 0;
export const pick = (rng, arr) => arr[Math.floor(rng() * arr.length)];
export function shuffleInPlace(rng, arr) {
  for (let i = arr.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [arr[i], arr[j]] = [arr[j], arr[i]];
  }
  return arr;
}
// 依權重抽：items = [[值, 權重], …]
export function weighted(rng, items) {
  let total = 0;
  for (const [, w] of items) total += w;
  let r = rng() * total;
  for (const [v, w] of items) { r -= w; if (r < 0) return v; }
  return items[items.length - 1][0];
}

// ---------- 內容包 ----------
export const packDefaults = (pack) => ({
  minLen: 2, maxLen: 8, lenRule: null, board: { cols: 8, rows: 6 }, plants: [2, 3],
  refillPlantProb: 0.4, ...pack,
});

// 驗證內容包介面（老師／Agent 新增內容包時，測試會跑這支）
export function validatePack(pack) {
  const issues = [];
  for (const k of ['id', 'subject', 'title', 'unit', 'instructions']) if (!pack[k]) issues.push(`缺少 ${k}`);
  for (const k of ['makeTile', 'plant', 'check']) if (typeof pack[k] !== 'function') issues.push(`${k} 必須是函式`);
  if (!pack.misconceptions || typeof pack.misconceptions !== 'object') issues.push('缺少 misconceptions');
  const p = packDefaults(pack);
  if (!(p.minLen >= 2 && p.maxLen >= p.minLen)) issues.push('minLen／maxLen 不合理');
  if (!(p.board.cols >= 3 && p.board.rows >= 3)) issues.push('board 太小');
  return issues;
}

// ---------- 盤面 ----------
let uid = 0;
export const makeId = () => ++uid;
const wrapTile = (t) => ({ id: makeId(), text: String(t.text), ...(t.value !== undefined ? { value: t.value } : {}), ...(t.tag ? { tag: t.tag } : {}) });

export function emptyBoard(cols, rows) {
  return { cols, rows, grid: Array.from({ length: rows }, () => Array(cols).fill(null)) };
}
export const inBounds = (b, x, y) => x >= 0 && y >= 0 && x < b.cols && y < b.rows;
export const tileAt = (b, p) => (inBounds(b, p.x, p.y) ? b.grid[p.y][p.x] : null);
export const cloneBoard = (b) => ({ cols: b.cols, rows: b.rows, grid: b.grid.map((r) => r.slice()) });
export const tilesOf = (b, path) => path.map((p) => tileAt(b, p));

export function areAdjacent(a, b) {
  const dx = Math.abs(a.x - b.x), dy = Math.abs(a.y - b.y);
  return dx <= 1 && dy <= 1 && dx + dy > 0;
}

// 鏈的合法性：在盤面內、有方塊、不重複、依序相鄰
export function validatePath(b, path) {
  const seen = new Set();
  for (let i = 0; i < path.length; i++) {
    const p = path[i];
    if (!inBounds(b, p.x, p.y)) return { ok: false, why: 'out' };
    if (!b.grid[p.y][p.x]) return { ok: false, why: 'empty' };
    const k = p.y * b.cols + p.x;
    if (seen.has(k)) return { ok: false, why: 'repeat' };
    seen.add(k);
    if (i > 0 && !areAdjacent(path[i - 1], p)) return { ok: false, why: 'not_adjacent' };
  }
  return { ok: true };
}

// 能不能把 cell 接在目前的鏈後面（UI 用）
export function canAppend(b, path, cell, maxLen = Infinity) {
  if (!inBounds(b, cell.x, cell.y) || !b.grid[cell.y][cell.x]) return false;
  if (path.length >= maxLen) return false;
  if (path.some((p) => p.x === cell.x && p.y === cell.y)) return false;
  return path.length === 0 || areAdjacent(path[path.length - 1], cell);
}

// 在允許的格子集合中找一條長度 len 的隨機相鄰路徑（不重複）；找不到回傳 null
export function randomPath(rng, b, len, allowed = null) {
  const ok = (x, y) => inBounds(b, x, y) && (!allowed || allowed.has(y * b.cols + x));
  const starts = [];
  for (let y = 0; y < b.rows; y++) for (let x = 0; x < b.cols; x++) if (ok(x, y)) starts.push({ x, y });
  shuffleInPlace(rng, starts);
  let budget = 4000;
  const path = [];
  const used = new Set();
  const dfs = (p) => {
    if (--budget < 0) return false;
    path.push(p); used.add(p.y * b.cols + p.x);
    if (path.length === len) return true;
    const nbs = shuffleInPlace(rng, NEIGHBOR8.slice());
    for (const [dx, dy] of nbs) {
      const q = { x: p.x + dx, y: p.y + dy };
      if (ok(q.x, q.y) && !used.has(q.y * b.cols + q.x) && dfs(q)) return true;
    }
    path.pop(); used.delete(p.y * b.cols + p.x);
    return false;
  };
  for (const s of starts) if (dfs(s)) return path.slice();
  return null;
}

// 把一組方塊沿隨機路徑放進盤面；回傳路徑或 null
export function plantTiles(rng, b, tiles, allowed = null) {
  const path = randomPath(rng, b, tiles.length, allowed);
  if (!path) return null;
  path.forEach((p, i) => { b.grid[p.y][p.x] = wrapTile(tiles[i]); });
  return path;
}

// 生成新盤面：先種 2～3 條成立的鏈（＋1 條誘答鏈），其餘 makeTile 填滿，最後確保有解
export function createBoard(packIn, rng) {
  const pack = packDefaults(packIn);
  const { cols, rows } = pack.board;
  const b = emptyBoard(cols, rows);
  const free = new Set();
  for (let i = 0; i < cols * rows; i++) free.add(i);
  const [lo, hi] = pack.plants;
  const nPlants = lo + Math.floor(rng() * (hi - lo + 1));
  const plantOne = (tiles) => {
    const path = plantTiles(rng, b, tiles, free);
    if (path) path.forEach((p) => free.delete(p.y * cols + p.x));
    return path;
  };
  for (let i = 0; i < nPlants; i++) plantOne(pack.plant(rng));
  if (typeof pack.plantTrap === 'function') plantOne(pack.plantTrap(rng));
  const ctx = { cols, rows };
  for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) if (!b.grid[y][x]) b.grid[y][x] = wrapTile(pack.makeTile(rng, ctx));
  ensureMove(pack, b, rng);
  return b;
}

// ---------- 搜尋：有沒有可消除的鏈 ----------
// 有界 DFS：長度 minLen～searchMaxLen（預設 maxLen），用內容包的 canExtend(tiles) 剪枝。
// 回傳第一條找到的路徑（陣列）或 null。
export function findMove(packIn, b, { maxNodes = 400000, rng = null } = {}) {
  const pack = packDefaults(packIn);
  const maxL = Math.min(pack.maxLen, pack.searchMaxLen || pack.maxLen);
  const canExtend = pack.canExtend || (() => true);
  const lenOk = (n) => n >= pack.minLen && (pack.lenRule !== 'even' || n % 2 === 0);
  let nodes = 0;
  const path = [];
  const used = new Set();
  const tiles = [];
  const dfs = (p) => {
    if (++nodes > maxNodes) return false;
    path.push(p); used.add(p.y * b.cols + p.x); tiles.push(b.grid[p.y][p.x]);
    let found = false;
    if (lenOk(path.length) && pack.check(tiles.slice()).ok) found = true;
    else if (path.length < maxL && canExtend(tiles.slice())) {
      for (const [dx, dy] of NEIGHBOR8) {
        const q = { x: p.x + dx, y: p.y + dy };
        if (!inBounds(b, q.x, q.y) || !b.grid[q.y][q.x] || used.has(q.y * b.cols + q.x)) continue;
        if (dfs(q)) { found = true; break; }
      }
    }
    if (found) return true;
    path.pop(); used.delete(p.y * b.cols + p.x); tiles.pop();
    return false;
  };
  const starts = [];
  for (let y = 0; y < b.rows; y++) for (let x = 0; x < b.cols; x++) if (b.grid[y][x]) starts.push({ x, y });
  if (rng) shuffleInPlace(rng, starts);
  for (const s of starts) if (dfs(s)) return path.slice();
  return null;
}
export const hasMove = (pack, b, opts) => !!findMove(pack, b, opts);

// 洗牌：打亂所有方塊的位置（不換內容）
export function shuffleBoard(rng, b) {
  const cells = [];
  const tiles = [];
  for (let y = 0; y < b.rows; y++) for (let x = 0; x < b.cols; x++) if (b.grid[y][x]) { cells.push({ x, y }); tiles.push(b.grid[y][x]); }
  shuffleInPlace(rng, tiles);
  cells.forEach((c, i) => { b.grid[c.y][c.x] = tiles[i]; });
  return b;
}

// 確保有解：先洗牌最多 maxShuffles 次，仍無解就種入一條新鏈（保證有路）
export function ensureMove(packIn, b, rng, { maxShuffles = 12 } = {}) {
  const pack = packDefaults(packIn);
  if (hasMove(pack, b)) return { shuffled: 0, replanted: false };
  let n = 0;
  while (n < maxShuffles) {
    shuffleBoard(rng, b); n++;
    if (hasMove(pack, b)) return { shuffled: n, replanted: false };
  }
  plantTiles(rng, b, pack.plant(rng));
  return { shuffled: n, replanted: true };
}

// 消除＋掉落＋補位（不自動連鎖）。回傳 { board, newCells, info }
// newCells：補進來的新方塊位置；info：ensureMove 的結果（有洗牌時 shuffled > 0）
export function removeAndRefill(packIn, b0, path, rng) {
  const pack = packDefaults(packIn);
  const b = cloneBoard(b0);
  for (const p of path) b.grid[p.y][p.x] = null;
  const newCells = [];
  for (let x = 0; x < b.cols; x++) {
    const col = [];
    for (let y = b.rows - 1; y >= 0; y--) if (b.grid[y][x]) col.push(b.grid[y][x]);
    for (let y = b.rows - 1, i = 0; y >= 0; y--, i++) b.grid[y][x] = col[i] || null;
    for (let y = 0; y < b.rows; y++) if (!b.grid[y][x]) newCells.push({ x, y });
  }
  const allowed = new Set(newCells.map((p) => p.y * b.cols + p.x));
  const ctx = { cols: b.cols, rows: b.rows };
  const fillNew = (forcePlant) => {
    for (const p of newCells) b.grid[p.y][p.x] = null;
    if (newCells.length && (forcePlant || rng() < pack.refillPlantProb)) {
      const tiles = pack.plant(rng);
      if (!plantTiles(rng, b, tiles, allowed)) {
        // 新格不夠連成一條路：把成立鏈的片段放進新格（可能和既有方塊接成關係）
        const spots = shuffleInPlace(rng, newCells.slice());
        tiles.slice(0, spots.length).forEach((t, i) => { b.grid[spots[i].y][spots[i].x] = wrapTile(t); });
      }
    }
    for (const p of newCells) if (!b.grid[p.y][p.x]) b.grid[p.y][p.x] = wrapTile(pack.makeTile(rng, ctx));
  };
  fillNew(false);
  // 無解時先只重抽「新補進來的格子」（舊方塊不動，學生不會迷路）；仍無解才洗整盤
  for (let k = 0; k < 6 && newCells.length && !hasMove(pack, b); k++) fillNew(true);
  const info = ensureMove(pack, b, rng);
  return { board: b, newCells, info };
}

// ---------- 判定與計分 ----------
// 送出一條鏈：先檢查路徑，再交給內容包判定。回傳內容包的結果（加上 len）
export function judge(packIn, b, path) {
  const pack = packDefaults(packIn);
  const v = validatePath(b, path);
  if (!v.ok) return { ok: false, kind: 'invalid_path', reason: '這條鏈的格子沒有依序相鄰', counted: false, len: path.length };
  const res = pack.check(tilesOf(b, path).map((t) => ({ ...t })));
  return { ...res, len: path.length };
}

export const SCORING = { comboStep: 0.5, failPenalty: 1 };
export const newStats = () => ({ score: 0, combo: 0, maxCombo: 0, matches: 0, tries: 0, fails: 0 });

// 套用一次判定結果到統計（純函式）。opts.noCombo：用了第 3 層提示，這次不加連擊倍率
export function applyResult(stats, res, { noCombo = false } = {}) {
  const s = { ...stats };
  if (res.ok) {
    const base = res.gain ?? Math.max(1, (res.len || 0) - 2);
    const mult = noCombo ? 1 : 1 + s.combo * SCORING.comboStep;
    const points = Math.max(1, Math.round(base * mult));
    s.score += points; s.combo += 1; s.maxCombo = Math.max(s.maxCombo, s.combo);
    s.matches += 1; s.tries += 1;
    return { stats: s, points, mult };
  }
  if (!res.counted) return { stats: s, points: 0, mult: 1 };
  s.tries += 1; s.fails += 1; s.combo = 0;
  const before = s.score;
  s.score = Math.max(0, s.score - SCORING.failPenalty);
  return { stats: s, points: s.score - before, mult: 1 };
}
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CHAIN_MATCH_ENGINE_JS_D4C3778501

# math-practice-kit/assets/games/site/games/chain-match/index.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/chain-match/index.html")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/chain-match/index.html" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CHAIN_MATCH_INDEX_HTML_D3D099AEFF'
<!doctype html>
<!-- 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md -->
<html lang="zh-Hant">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>盤面連線消除</title>
  <meta name="description" content="T7 盤面連線消除：在盤面上串出一組成立的學科關係就消除。數學比例式、國文成語、英文構詞共用同一個引擎。">
  <link rel="stylesheet" href="../../shared/base.css">
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <!-- 浮動狀態列：內容包、分數、連擊、時間（單人離線版：3 分鐘自主練習） -->
  <header class="statusbar" aria-live="polite">
    <span class="brand" id="st-title">盤面連線消除</span>
    <span class="chip">分數 <b id="st-score">0</b></span>
    <span class="chip">連擊 <b id="st-combo">0</b></span>
    <span class="chip time">時間 <b id="st-time">—</b></span>
    <span class="chip who" id="who"></span>
    <span class="mode-badge hidden" id="mode-badge" title="資料只存在這台裝置的瀏覽器">本機模式</span>
  </header>

  <main class="wrap">
    <!-- 開始 -->
    <section id="screen-start" class="screen panel narrow">
      <h1>盤面連線消除 <span class="mode-badge" id="ns-badge"></span></h1>
      <p class="muted">依序串起相鄰的方塊，串出一組<b>成立的關係</b>就消除。串錯會告訴你錯在哪裡。</p>
      <form id="start-form">
        <label for="player-input" id="id-label">班級-座號</label>
        <div class="row"><input id="player-input" autocomplete="off" maxlength="12" required></div>
        <div id="pack-picker" class="picker"></div>
        <p class="muted small" id="start-note"></p>
        <button class="primary" id="start-btn" type="submit">開始</button>
      </form>
    </section>

    <!-- 遊戲 -->
    <section id="screen-play" class="screen hidden">
      <div class="play">
        <div class="rule" id="rule"></div>
        <div class="preview" id="preview" aria-live="polite">&nbsp;</div>
        <div class="feedback empty" id="feedback" role="status">&nbsp;</div>
        <div class="board-wrap" id="board-wrap">
          <div class="board" id="board" role="grid" aria-label="盤面"></div>
          <svg class="chain-line" id="chain-line" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"></svg>
          <div class="float-gain hidden" id="float-gain"></div>
        </div>
        <div class="controls">
          <button type="button" id="undo-btn">退一格</button>
          <button type="button" id="clear-btn">清除</button>
          <button type="button" id="hint-btn">提示</button>
          <button type="button" id="mode-btn" title="切換拖曳／點選">點選模式</button>
          <button type="button" id="submit-btn" class="primary">判定</button>
        </div>
      </div>
    </section>

    <!-- 結算 -->
    <section id="screen-end" class="screen panel narrow hidden">
      <h2 id="end-title">時間到！</h2>
      <div id="end-summary"></div>
      <h3>排行榜 <small class="muted" id="board-pack"></small></h3>
      <ol class="leader" id="leader"><li class="muted">讀取中…</li></ol>
      <div class="row">
        <a class="btn" id="again-link" href="./">再玩一次（自主練習）</a>
      </div>
    </section>
  </main>

  <div class="toast hidden" id="toast" role="alert"></div>
  <script type="module" src="app.js"></script>
</body>
</html>
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CHAIN_MATCH_INDEX_HTML_D3D099AEFF

# math-practice-kit/assets/games/site/games/chain-match/style.css
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/chain-match/style.css")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/chain-match/style.css" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CHAIN_MATCH_STYLE_CSS_3784DB5CB6'
/* 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md */
/* T7 盤面連線消除：iPad 優先；色彩用 base.css 的 token（含深色模式） */

/* 浮動狀態列 */
.statusbar {
  position: sticky; top: 0; z-index: 20;
  display: flex; flex-wrap: wrap; gap: 6px 8px; align-items: center;
  padding: 6px 16px; background: var(--panel); border-bottom: 1px solid var(--line); box-shadow: var(--shadow);
}
.statusbar .brand { font-weight: 700; margin-right: 4px; }
.chip { display: inline-flex; align-items: center; gap: 4px; padding: 2px 12px; border-radius: 999px; background: var(--bg); font-size: 15px; }
.chip b { font-size: 18px; font-variant-numeric: tabular-nums; }
.chip.urgent { background: var(--red-soft); color: var(--red); }
.chip.who:empty { display: none; }

.narrow { max-width: 560px; margin: 24px auto; }
h1 { font-size: 26px; margin: 0 0 8px; }
h2 { font-size: 22px; margin: 0 0 12px; }
h3 { font-size: 18px; margin: 20px 0 8px; }
.small { font-size: 14px; }
#start-form { display: grid; gap: 12px; }
#start-form #player-input { width: 100%; }  /* 只撐滿暱稱欄；原本寫 #start-form input 會把單選鈕也撐滿一整列 */
.picker { display: grid; gap: 8px; }
.pick { display: flex; gap: 12px; align-items: center; min-height: 56px; padding: 8px 12px; border: 1px solid var(--line); border-radius: 12px; cursor: pointer; }
.pick input { min-height: 24px; width: 24px; height: 24px; }
.btn { display: inline-flex; align-items: center; justify-content: center; text-decoration: none; }

/* 遊戲區：規則、即時預覽、回饋、盤面、按鈕集中在同一欄 */
.wrap:has(#screen-play:not(.hidden)) { padding-top: 8px; padding-bottom: 8px; }
.play { display: grid; gap: 8px; max-width: 980px; margin: 0 auto; }
.rule { font-size: 15px; color: var(--muted); }
.preview { min-height: 32px; font-size: 20px; text-align: center; overflow-wrap: anywhere; }
.feedback { padding: 8px 12px; border-radius: 12px; font-size: 17px; min-height: 44px; }
.feedback.empty { visibility: hidden; }   /* 保留高度，回饋出現時盤面不跳動（避免誤點） */
.feedback.ok { background: var(--ok-soft); color: var(--ok); }
.feedback.err { background: var(--red-soft); color: var(--red); }
.feedback.err.stale { opacity: .6; }
.feedback.info { background: var(--blue-soft); color: var(--blue); }
.feedback .muted { margin-left: 6px; }

/* 盤面：依欄列比例縮放，每格至少約 48px；放不下高度時改以寬度為準（可捲動） */
.board-wrap {
  --cols: 8; --rows: 6;
  position: relative; margin: 0 auto; container-type: inline-size;
  width: max(min(100%, calc(var(--cols) * 52px)), min(100%, calc((100dvh - 270px) * var(--cols) / var(--rows))));
  aspect-ratio: var(--cols) / var(--rows);
}
.board {
  display: grid; width: 100%; height: 100%; gap: 4px;
  grid-template-columns: repeat(var(--cols), 1fr); grid-template-rows: repeat(var(--rows), 1fr);
  user-select: none; -webkit-user-select: none; -webkit-touch-callout: none; touch-action: manipulation;
}
.board.drag-mode { touch-action: none; }
.cell {
  position: relative; display: grid; place-items: center; min-width: 0; min-height: 0;
  border-radius: 10px; border: 2px solid var(--line); background: var(--panel); cursor: pointer;
  font-weight: 700; font-size: 22px; font-size: calc(100cqw / var(--cols) * .42); line-height: 1;
  font-variant-numeric: tabular-nums; transition: background .12s, border-color .12s, transform .12s;
}
.cell.l3 { font-size: 17px; font-size: calc(100cqw / var(--cols) * .3); }
.cell.l5 { font-size: 14px; font-size: calc(100cqw / var(--cols) * .23); }
.cell.l8 { font-size: 12px; font-size: calc(100cqw / var(--cols) * .18); }
.cell .tile { pointer-events: none; padding: 0 2px; white-space: nowrap; text-align: center; }
.cell .ord { position: absolute; top: 2px; left: 4px; font-style: normal; font-size: 12px; font-weight: 700; color: var(--accent); pointer-events: none; }
/* 構詞：字首、字根、字尾用底色區分位置（不標示對錯） */
.cell.tag-prefix { background: var(--blue-soft); }
.cell.tag-suffix { background: var(--warn-soft); }
.cell.sel { border-color: var(--accent); background: color-mix(in srgb, var(--accent) 18%, var(--panel)); transform: scale(.95); }
.cell.bad { border-color: var(--red); background: var(--red-soft); }
.cell.ok { border-color: var(--ok); background: var(--ok-soft); animation: pop .4s ease-out; }
.cell.hint { animation: blink 1s ease-in-out infinite; border-color: var(--warn); }
.cell.drop { animation: drop .28s ease-out; }
@keyframes pop { 0% { transform: scale(1); } 50% { transform: scale(1.12); } 100% { transform: scale(.2); opacity: .2; } }
@keyframes blink { 50% { background: var(--warn-soft); } }
@keyframes drop { from { transform: translateY(-40%); opacity: .2; } to { transform: none; opacity: 1; } }
@media (prefers-reduced-motion: reduce) { .cell.ok, .cell.hint, .cell.drop { animation: none; } }

.chain-line { position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; }
.chain-line polyline { fill: none; stroke: var(--accent); stroke-width: 5; stroke-linecap: round; stroke-linejoin: round; opacity: .55; vector-effect: non-scaling-stroke; }
.chain-line polyline.bad { stroke: var(--red); }
.float-gain { position: absolute; left: 50%; top: 40%; transform: translate(-50%, 0); font-size: 40px; font-weight: 800; color: var(--ok); pointer-events: none; text-shadow: 0 2px 8px var(--panel); }
.float-gain.go { animation: rise .7s ease-out forwards; }
@keyframes rise { from { transform: translate(-50%, 0); opacity: 1; } to { transform: translate(-50%, -60px); opacity: 0; } }

.controls { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 8px; max-width: 900px; width: 100%; margin: 0 auto; }
.controls button { padding: 8px 6px; white-space: nowrap; }
.preview .muted { font-size: 15px; }
@media (max-width: 560px) {
  .rule { font-size: 13px; line-height: 1.4; }
  .preview { font-size: 17px; min-height: 28px; }
  .preview .muted { font-size: 13px; }
  .feedback { font-size: 15px; padding: 6px 10px; }
  .controls { gap: 6px; }
  .controls button { font-size: 15px; padding: 6px 2px; }
  .statusbar { padding: 4px 12px; }
  .chip { font-size: 13px; padding: 2px 8px; }
}

/* 結算 */
.kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(110px, 1fr)); gap: 8px; margin-bottom: 8px; }
.kpi { display: grid; text-align: center; padding: 10px; border-radius: 12px; background: var(--bg); }
.kpi b { font-size: 28px; }
.kpi span { font-size: 14px; color: var(--muted); }
.leader { padding-left: 28px; margin: 0 0 16px; }
.leader li { padding: 6px 0; border-bottom: 1px solid var(--line); }
.leader li > * { margin-right: 12px; }
.leader li.me { font-weight: 700; color: var(--accent); }
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CHAIN_MATCH_STYLE_CSS_3784DB5CB6

# math-practice-kit/assets/games/site/games/chain-match/content/index.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/chain-match/content/index.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/chain-match/content/index.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CHAIN_MATCH_CONTENT_INDEX_JS_11D83F77C7'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
// 內容包清單：新增一個內容包後，在這裡加一行 import 並放進 PACKS。
// 網址 ?content=<id>（例 math/ratio）只接受這裡登記的 id；老師端下拉選單也讀這裡。
import ratio from './math/ratio.js';
import idiom from './chinese/idiom.js';
import affix from './english/affix.js';

export const PACKS = [ratio, idiom, affix];
export const DEFAULT_PACK = PACKS[0].id;

export const getPack = (id) => PACKS.find((p) => p.id === id) || null;

// 誤解代碼的中文說明（老師端用；找不到就顯示代碼本身）
export function kindLabel(kind, packId) {
  const p = getPack(packId);
  if (p?.misconceptions?.[kind]) return p.misconceptions[kind];
  for (const x of PACKS) if (x.misconceptions?.[kind]) return x.misconceptions[kind];
  return kind;
}
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CHAIN_MATCH_CONTENT_INDEX_JS_11D83F77C7

# math-practice-kit/assets/games/site/games/chain-match/content/chinese/idiom.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/chain-match/content/chinese/idiom.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/chain-match/content/chinese/idiom.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CHAIN_MATCH_CONTENT_CHINESE_IDIOM_JS_C5A1E1C66F'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
// 國文內容包：成語（國中常用）
// 規則：依序點選 4 個相鄰的字，組成正確的成語。
// kind：typo（錯別字，登記過的常見錯字）／order（字對、順序錯）／not_idiom（其他）／short（不足 4 字，不計）
// 誠實定位：偏「記憶提取＋辨別錯別字」，屬建構拼寫，但認知層次低於數學包（見 DESIGN.md）。
import { pick } from '../../engine.js';

// w：正確成語；typos：[位置, 常見錯字, 正確字的字義提示]
// 只收確定的正確寫法與常見錯字；有異體爭議的（如 莫名其妙／莫明其妙）不收。
export const IDIOMS = [
  { w: '再接再厲', typos: [[3, '勵', '厲，同「礪」，磨利；比喻一次又一次繼續努力']] },
  { w: '迫不及待', typos: [[2, '急', '及，趕上、來得及；急迫得等不及']] },
  { w: '一籌莫展', typos: [[1, '愁', '籌，計策、辦法；一點辦法也想不出來']] },
  { w: '按部就班', typos: [[0, '安', '按，依照；依照次序做事'], [1, '步', '部，門類、部署；依照門類次序']] },
  { w: '墨守成規', typos: [[0, '默', '墨，指墨子（善於守城）；比喻固守舊規']] },
  { w: '走投無路', typos: [[1, '頭', '投，投奔、投靠；無處可以投奔']] },
  { w: '一鼓作氣', typos: [[1, '股', '鼓，擊鼓；第一次擊鼓時士氣最旺盛']] },
  { w: '濫竽充數', typos: [[0, '爛', '濫，不實在、虛假；不會吹竽的人混在樂隊裡湊數']] },
  { w: '名列前茅', typos: [[3, '矛', '茅，茅草；古代行軍時前哨拿茅草當旗號']] },
  { w: '金榜題名', typos: [[2, '提', '題，題寫；名字被寫在考試錄取的榜上']] },
  { w: '世外桃源', typos: [[3, '園', '源，水源；出自〈桃花源記〉，沿著溪水找到源頭']] },
  { w: '談笑風生', typos: [[3, '聲', '生，產生；談笑時自然產生風趣']] },
  { w: '不假思索', typos: [[1, '加', '假，借助；不必借助思考就能回應']] },
  { w: '甘拜下風', typos: [[1, '敗', '拜，敬佩、拜服；真心佩服、自認不如']] },
  { w: '變本加厲', typos: [[3, '勵', '厲，猛烈、嚴重；比原本更加嚴重']] },
  { w: '破釜沉舟', typos: [[1, '斧', '釜，古代的鍋子；打破鍋子、弄沉船隻，表示決一死戰']] },
  { w: '守株待兔', typos: [[1, '珠', '株，露出地面的樹根；守著樹根等兔子撞上來']] },
  { w: '循序漸進', typos: [[0, '尋', '循，依照、順著；依照次序逐步前進']] },
  { w: '全神貫注', typos: [[2, '灌', '貫，貫穿、集中；全部精神集中在一點']] },
  { w: '不可思議', typos: [[3, '義', '議，議論、想像；無法想像、無法議論']] },
  { w: '川流不息', typos: [[0, '穿', '川，河流；像河水一樣流個不停']] },
  { w: '出類拔萃', typos: [[3, '粹', '萃，草叢生，引申為聚在一起的人或物；超出同類']] },
  { w: '汗流浹背', typos: [[2, '夾', '浹，濕透；汗水濕透了背']] },
  { w: '鍥而不捨', typos: [[0, '契', '鍥，雕刻；不停地雕刻，比喻堅持不放棄']] },
  { w: '一視同仁', typos: [] },
  { w: '畫蛇添足', typos: [] },
  { w: '爭先恐後', typos: [] },
  { w: '自相矛盾', typos: [] },
  { w: '亡羊補牢', typos: [] },
  { w: '刻不容緩', typos: [] },
];

const WORDS = IDIOMS.map((i) => i.w);
const CHAR_POOL = IDIOMS.flatMap((i) => [...i.w]);
const DECOY_POOL = IDIOMS.flatMap((i) => i.typos.map((t) => t[1]));
const PREFIXES = new Set(WORDS.flatMap((w) => [1, 2, 3, 4].map((n) => w.slice(0, n))));
const sortChars = (s) => [...s].sort().join('');

const textOf = (tiles) => tiles.map((t) => t.text).join('');

export default {
  id: 'chinese/idiom',
  subject: '國文',
  title: '成語連線',
  unit: '國中　常用成語與錯別字',
  grade: 7,
  board: { cols: 8, rows: 6 },
  minLen: 4,
  maxLen: 4,
  plants: [3, 3],
  refillPlantProb: 0.7,
  instructions: '依序串起 4 個相鄰的字，組成正確的成語。小心長得像或同音的錯別字！',
  misconceptions: {
    typo: '錯別字：同音或形近字混用（如 再接再「勵」、走「頭」無路），不了解關鍵字的字義',
    order: '字序錯：記得是哪幾個字，但順序記錯',
    not_idiom: '不是成語：隨意拼湊，或同時有錯字與字序錯誤',
    short: '不足 4 字（可能手滑，不計入）',
  },
  makeTile(rng) {
    if (rng() < 0.12) return { text: pick(rng, DECOY_POOL), tag: 'decoy' };
    return { text: pick(rng, CHAR_POOL) };
  },
  plant(rng) {
    return [...pick(rng, WORDS)].map((c) => ({ text: c }));
  },
  // 誘答鏈：一個登記過的錯別字版本
  plantTrap(rng) {
    const item = pick(rng, IDIOMS.filter((i) => i.typos.length));
    const [pos, wrong] = pick(rng, item.typos);
    return [...item.w].map((c, i) => (i === pos ? { text: wrong, tag: 'decoy' } : { text: c }));
  },
  canExtend(tiles) {
    return PREFIXES.has(textOf(tiles));
  },
  check(tiles) {
    const s = textOf(tiles);
    if (tiles.length < 4) return { ok: false, kind: 'short', counted: false, reason: `成語是 4 個字，你選了 ${tiles.length} 個` };
    if (WORDS.includes(s)) return { ok: true, gain: 3, summary: `「${s}」` };
    const chars = [...s];
    // 錯別字：和某成語只差一字，且那個字是登記過的常見錯字
    for (const item of IDIOMS) {
      const w = [...item.w];
      if (w.length !== chars.length) continue;
      const diff = w.map((c, i) => (c === chars[i] ? -1 : i)).filter((i) => i >= 0);
      if (diff.length !== 1) continue;
      const pos = diff[0];
      const t = item.typos.find(([p, wrong]) => p === pos && wrong === chars[pos]);
      if (t) {
        return { ok: false, kind: 'typo', counted: true, correct: item.w, wrongChar: chars[pos], rightChar: w[pos],
          reason: `「${s}」的「${chars[pos]}」應為「${w[pos]}」——${t[2]}。正確寫法：「${item.w}」` };
      }
    }
    // 字序錯：字都對，只是順序不對
    const hit = IDIOMS.find((i) => sortChars(i.w) === sortChars(s));
    if (hit) return { ok: false, kind: 'order', counted: true, correct: hit.w, reason: `這 4 個字可以組成「${hit.w}」，但順序不對（成語的字序是固定的）` };
    const near = IDIOMS.find((i) => [...i.w].filter((c, k) => c === chars[k]).length === 3);
    return { ok: false, kind: 'not_idiom', counted: true,
      reason: near ? `「${s}」不是成語——差一個字，想想看是哪一個成語？` : `「${s}」不是本遊戲收錄的成語` };
  },
  preview(tiles) {
    return textOf(tiles);
  },
};
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CHAIN_MATCH_CONTENT_CHINESE_IDIOM_JS_C5A1E1C66F

# math-practice-kit/assets/games/site/games/chain-match/content/english/affix.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/chain-match/content/english/affix.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/chain-match/content/english/affix.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CHAIN_MATCH_CONTENT_ENGLISH_AFFIX_JS_4330C9EC86'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
// 英文內容包：構詞（字首＋字根＋字尾）
// 規則：依序點選 2～3 個相鄰的詞素，組成合法單字（例 un + happy、care + ful、un + kind + ness）。
// kind：wrong_prefix（否定字首用錯）／order（字首不在前或字尾不在後）／not_a_word（其他）／short（只選 1 塊，不計）
// 只收國中常見、拼字「不需變形」的組合（happy → happiness 要把 y 改 i，不收）。
// 為了不把真的單字判錯，下面列出這些詞素能拼出的所有常見合法字（不只 40 個核心字），
// 其中 coincidence 標記的是「剛好拼成另一個字」（career、display、singly），可以消除但不會被種入盤面。
import { pick, weighted } from '../../engine.js';

export const PREFIXES = ['un', 're', 'dis', 'im', 'in'];
export const NEG = ['un', 'dis', 'im', 'in'];
export const SUFFIXES = ['ful', 'less', 'ness', 'ment', 'ly', 'er'];

// 'parts|中文'；coincidence 用 '!' 開頭
const RAW = `
un+happy|不快樂的
un+kind|不仁慈的
kind+ness|仁慈
kind+ly|親切地
kind+er|更親切的，比較級
un+kind+ness|不仁慈
un+kind+ly|不友善地
un+fair|不公平的
fair+ness|公平
fair+ly|公平地；相當
fair+er|更公平的，比較級
un+fair+ness|不公平
un+fair+ly|不公平地
un+usual|不尋常的
usual+ly|通常
un+usual+ly|異常地
un+lucky|不幸運的
im+polite|不禮貌的
polite+ly|有禮貌地
polite+ness|禮貌
im+polite+ly|無禮地
im+polite+ness|無禮
im+patient|不耐煩的
patient+ly|耐心地
im+patient+ly|不耐煩地
im+possible|不可能的
in+correct|不正確的
correct+ly|正確地
correct+ness|正確性
in+correct+ly|不正確地
in+correct+ness|不正確
in+complete|不完整的
complete+ly|完全地
complete+ness|完整
in+complete+ly|不完整地
in+complete+ness|不完整
dis+honest|不誠實的
honest+ly|誠實地
dis+honest+ly|不誠實地
dark+ness|黑暗
dark+ly|陰暗地
dark+er|更暗的，比較級
sad+ness|悲傷
sad+ly|悲傷地
dis+agree|不同意
agree+ment|協議；同意
dis+agree+ment|意見不合
dis+appear|消失
re+appear|再出現
dis+obey|不服從
re+use|再利用
dis+use|廢棄不用
use+ful|有用的
use+less|沒用的
use+ful+ly|有用地
use+less+ly|無用地
use+ful+ness|有用
use+less+ness|無用
re+play|重播
!dis+play|展示；巧合：不是 play 加否定字首
play+er|玩家
play+ful|愛玩的
play+ful+ly|愛玩地
play+ful+ness|頑皮
re+read|重讀
read+er|讀者
un+read|未讀的
re+write|改寫
help+ful|有幫助的
help+less|無助的
help+er|幫手
un+help+ful|沒有幫助的
help+ful+ly|有幫助地
help+less+ly|無助地
help+ful+ness|樂於助人
help+less+ness|無助
care+ful|小心的
care+less|粗心的
care+ful+ly|小心地
care+less+ly|粗心地
care+ful+ness|謹慎
care+less+ness|粗心
!care+er|職業；巧合：剛好拼成另一個字
hope+ful|有希望的
hope+less|沒希望的
hope+ful+ly|有希望地
hope+less+ly|絕望地
hope+ful+ness|抱持希望
hope+less+ness|絕望
pain+ful|痛苦的
pain+less|無痛的
pain+ful+ly|痛苦地
pain+less+ly|無痛地
pain+ful+ness|痛苦
pain+less+ness|無痛
thank+ful|感謝的
thank+less|吃力不討好的
thank+ful+ly|幸好；感謝地
thank+less+ly|不領情地
thank+ful+ness|感激
un+thank+ful|不知感恩的
teach+er|老師
re+teach|重新教
sing+er|歌手
!sing+ly|個別地；巧合：來自 single，不是 sing
farm+er|農夫
enjoy+ment|樂趣
ill+ness|疾病
`;

export const WORDS = RAW.trim().split('\n').map((line) => {
  const coincidence = line.startsWith('!');
  const [p, zh] = line.replace(/^!/, '').split('|');
  const parts = p.split('+');
  return { parts, word: parts.join(''), zh, coincidence, neg: !coincidence && NEG.includes(parts[0]) };
});
const BY_KEY = new Map(WORDS.map((w) => [w.parts.join('+'), w]));
const PREFIX_KEYS = new Set(WORDS.flatMap((w) => w.parts.map((_, i) => w.parts.slice(0, i + 1).join('+'))));
export const ROOTS = [...new Set(WORDS.flatMap((w) => w.parts.filter((x) => !PREFIXES.includes(x) && !SUFFIXES.includes(x))))];
const PLANTABLE = WORDS.filter((w) => !w.coincidence);

// 否定字首的用法提示
export const PREFIX_TIP = {
  un: 'un- 是最常見的否定字首，多接形容詞（unhappy、unkind）',
  im: 'im- 接在 p、m、b 開頭的字前面（impossible、impolite、impatient）',
  in: 'in- 接在許多其他形容詞前（incorrect、incomplete）',
  dis: 'dis- 常接動詞，表示「相反的動作」（disagree、disappear），也接 honest',
};

export const tagOf = (m) => (PREFIXES.includes(m) ? 'prefix' : SUFFIXES.includes(m) ? 'suffix' : 'root');
export const tileText = (m) => (tagOf(m) === 'prefix' ? `${m}-` : tagOf(m) === 'suffix' ? `-${m}` : m);
const tile = (m) => ({ text: tileText(m), value: m, tag: tagOf(m) });
const valOf = (t) => t.value ?? String(t.text).replace(/-/g, '');

// 依詞素在合法字中出現的次數加權（讓盤面容易組出字）
const freq = new Map();
for (const w of PLANTABLE) for (const m of w.parts) freq.set(m, (freq.get(m) || 0) + 1);
const POOL = {
  prefix: PREFIXES.map((m) => [m, 1 + (freq.get(m) || 0)]),
  root: ROOTS.map((m) => [m, 2 + (freq.get(m) || 0)]),
  suffix: SUFFIXES.map((m) => [m, 1 + (freq.get(m) || 0)]),
};

const rank = { prefix: 0, root: 1, suffix: 2 };
const join = (ms) => ms.map(tileText).join(' ');

export default {
  id: 'english/affix',
  subject: '英文',
  title: '構詞連線',
  unit: '國中　字首字根字尾',
  grade: 8,
  board: { cols: 7, rows: 6 },
  minLen: 2,
  maxLen: 3,
  plants: [3, 3],
  refillPlantProb: 0.6,
  instructions: '依序串起 2～3 個相鄰的詞素，組成合法單字：字首在前、字根在中、字尾在後（例 un- → kind → -ness）。',
  misconceptions: {
    wrong_prefix: '否定字首用錯：un-／im-／in-／dis- 混用（如 un-possible，應為 impossible）',
    order: '詞素位置錯：字首放到後面，或字尾放到前面',
    not_a_word: '不是單字：隨意拼湊，或需要改拼字（如 happy + ness）',
    short: '只選 1 塊（可能手滑，不計入）',
  },
  makeTile(rng) {
    const group = weighted(rng, [['root', 6], ['prefix', 2], ['suffix', 3]]);
    return tile(weighted(rng, POOL[group]));
  },
  plant(rng) {
    return pick(rng, PLANTABLE).parts.map(tile);
  },
  // 誘答鏈：把否定字首換成錯的（例 un + possible）
  plantTrap(rng) {
    const w = pick(rng, PLANTABLE.filter((x) => x.neg));
    const wrongs = NEG.filter((n) => n !== w.parts[0] && !BY_KEY.has([n, ...w.parts.slice(1)].join('+')));
    return [pick(rng, wrongs), ...w.parts.slice(1)].map(tile);
  },
  canExtend(tiles) {
    return PREFIX_KEYS.has(tiles.map(valOf).join('+'));
  },
  check(tiles) {
    const ms = tiles.map(valOf);
    if (ms.length < 2) return { ok: false, kind: 'short', counted: false, reason: '單字至少要 2 塊（字首＋字根，或字根＋字尾）' };
    const hit = BY_KEY.get(ms.join('+'));
    if (hit) {
      const gain = ms.length >= 3 ? 4 : 2;
      return { ok: true, gain, word: hit.word, summary: `${join(ms)} → ${hit.word}（${hit.zh}）` };
    }
    const tags = ms.map(tagOf);
    const word = ms.join('');
    // 位置錯：字首不在最前、或字尾在字根前面
    const outOfOrder = tags.some((t, i) => i > 0 && rank[t] < rank[tags[i - 1]]);
    if (outOfOrder) {
      const sorted = ms.map((m, i) => [m, i]).sort((a, b) => rank[tagOf(a[0])] - rank[tagOf(b[0])] || a[1] - b[1]).map((x) => x[0]);
      const fix = BY_KEY.get(sorted.join('+'));
      const p = ms.find((m) => tagOf(m) === 'prefix');
      const s = ms.find((m) => tagOf(m) === 'suffix');
      const rule = p && tags.indexOf('prefix') > 0 ? `字首 ${p}- 要放在最前面` : `字尾 -${s} 要接在字根後面`;
      return { ok: false, kind: 'order', counted: true, correct: fix?.word,
        reason: fix ? `${rule}：${join(sorted)} = ${fix.word}（${fix.zh}）` : `${rule}（字首在前、字根在中、字尾在後）` };
    }
    // 否定字首用錯：換成另一個否定字首就是合法字
    if (NEG.includes(ms[0])) {
      for (const n of NEG) {
        if (n === ms[0]) continue;
        const alt = BY_KEY.get([n, ...ms.slice(1)].join('+'));
        if (alt && alt.neg) {
          return { ok: false, kind: 'wrong_prefix', counted: true, correct: alt.word, wrongPrefix: ms[0], rightPrefix: n,
            reason: `${word} 不對：${ms.slice(1).join('')} 的否定要用 ${n}-（${alt.word}，${alt.zh}）。${PREFIX_TIP[n]}` };
        }
      }
    }
    const roots = tags.filter((t) => t === 'root').length;
    let why = '不在本遊戲收錄的單字表裡';
    if (roots === 0) why = '只有字首或字尾，缺少字根';
    else if (roots > 1) why = '兩個字根直接接在一起，不是構詞';
    else if (tags.filter((t) => t === 'prefix').length > 1) why = '用了兩個字首';
    else if (/y$/.test(ms[tags.indexOf('root')]) && tags.includes('suffix')) why = '字根結尾是 y，接字尾通常要改拼字（本遊戲不收）';
    return { ok: false, kind: 'not_a_word', counted: true, reason: `${word}：${why}` };
  },
  preview(tiles) {
    const ms = tiles.map(valOf);
    return `${join(ms)} → ${ms.join('')}`;
  },
};
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CHAIN_MATCH_CONTENT_ENGLISH_AFFIX_JS_4330C9EC86

# math-practice-kit/assets/games/site/games/chain-match/content/math/ratio.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/chain-match/content/math/ratio.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/chain-match/content/math/ratio.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CHAIN_MATCH_CONTENT_MATH_RATIO_JS_1566752E1D'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
// 數學內容包：比例式（完整移植「比例消除」diagnoseNums 規則）
// 規則：鏈長 ≥ 4 且為偶數；依序兩兩配成比 (n1:n2), (n3:n4)…；每組 a ≠ b（禁 1:1）；
//       所有比的最簡比相同才成立；順序敏感（2:3 ≠ 3:2）。
// kind：short（不計）／odd／one_to_one／reversed／mismatch。reason 帶實際數字，只給學生看。
import { weighted, pick } from '../../engine.js';

// 15 個候選數字與權重（沿用比例消除：依「參與比例式能成立的總次數」正規化）
export const NUMBER_WEIGHTS = {
  1: 5, 2: 7, 3: 7, 4: 8, 5: 6, 6: 10,
  8: 6, 9: 6, 10: 7, 12: 9, 15: 5, 18: 7,
  20: 5, 24: 6, 36: 6,
};
const POOL = Object.entries(NUMBER_WEIGHTS).map(([n, w]) => [Number(n), w]);
const NUMS = POOL.map(([n]) => n);

export const gcd = (a, b) => (b === 0 ? a : gcd(b, a % b));
export const normalizeKey = (a, b) => { const g = gcd(a, b); return `${a / g}:${b / g}`; };

// 候選數字中「同一最簡比」的所有 (a, b)，用來種入保證成立的鏈
const FAMILIES = (() => {
  const m = new Map();
  for (const a of NUMS) for (const b of NUMS) {
    if (a === b) continue;
    const k = normalizeKey(a, b);
    if (!m.has(k)) m.set(k, []);
    m.get(k).push([a, b]);
  }
  return [...m.values()].filter((f) => f.length >= 2);
})();

// a:b 本身已是最簡時不重複說「化簡是…」
const simplifiedAs = (a, b, k) => (`${a}:${b}` === k ? '' : `（化簡是 ${k}）`);

export function diagnoseNums(nums) {
  if (nums.length < 4) return { ok: false, kind: 'short', counted: false, reason: `只選了 ${nums.length} 格，至少要 4 格（兩組比）` };
  if (nums.length % 2 !== 0) return { ok: false, kind: 'odd', counted: true, reason: `選了 ${nums.length} 格是奇數——比例式要兩兩成對（4、6、8… 格）` };
  let key = null;
  const pairs = [];
  for (let i = 0; i < nums.length; i += 2) {
    const a = nums[i], b = nums[i + 1];
    pairs.push(`${a}:${b}`);
    if (a === b) return { ok: false, kind: 'one_to_one', counted: true, reason: `${a}:${b} 化簡後是 1:1，不能當比例式的一項` };
    const k = normalizeKey(a, b);
    if (key === null) { key = k; continue; }
    if (k === key) continue;
    // 順序顛倒是本單元最常見的誤解，要跟「比值不同」分開
    if (normalizeKey(b, a) === key) {
      return { ok: false, kind: 'reversed', counted: true, reason: `${a}:${b}${simplifiedAs(a, b, k)} 順序反了——前面是 ${key}（比有順序，${key} ≠ ${k}）` };
    }
    return { ok: false, kind: 'mismatch', counted: true, reason: `${a}:${b}${simplifiedAs(a, b, k)} 和前面的 ${key} 不相等` };
  }
  return { ok: true, key, pairs };
}

const numsOf = (tiles) => tiles.map((t) => (typeof t.value === 'number' ? t.value : Number(t.text)));

export default {
  id: 'math/ratio',
  subject: '數學',
  title: '比例式連線',
  unit: '七年級　比與比例式',
  grade: 7,
  board: { cols: 8, rows: 6 },
  minLen: 4,
  maxLen: 12,
  lenRule: 'even',
  searchMaxLen: 4,          // 任何成立的長鏈，前 4 格本身就成立，搜尋 4 格即可
  instructions: '依序串起相鄰數字，兩兩成比：所有的比化簡後要相等（例 2→3→4→6 是 2:3 = 4:6）。比有順序，不能 1:1。',
  misconceptions: {
    reversed: '比的順序顛倒：把 3:2 當成和 2:3 相等（不知道比有前後項順序）',
    mismatch: '比值不相等：不會化簡，或誤判兩個比相等',
    one_to_one: '用 a:a（1:1）湊比例式：沒有理解比是兩個不同量的關係',
    odd: '格數是奇數：沒有理解比例式由兩兩成對的比組成',
    short: '只選不到 4 格（可能手滑，不計入）',
  },
  makeTile(rng) {
    const n = weighted(rng, POOL);
    return { text: String(n), value: n };
  },
  plant(rng) {
    const fam = pick(rng, FAMILIES);
    const p1 = pick(rng, fam);
    let p2 = pick(rng, fam);
    for (let i = 0; i < 4 && p2 === p1; i++) p2 = pick(rng, fam);
    return [...p1, ...p2].map((n) => ({ text: String(n), value: n }));
  },
  // 誘答鏈：後一組順序顛倒（例 2,3,6,4）
  plantTrap(rng) {
    const fam = pick(rng, FAMILIES);
    const [a, b] = pick(rng, fam);
    const [c, d] = pick(rng, fam);
    return [a, b, d, c].map((n) => ({ text: String(n), value: n }));
  },
  canExtend(tiles) {
    const nums = numsOf(tiles);
    let key = null;
    for (let i = 0; i + 1 < nums.length; i += 2) {
      if (nums[i] === nums[i + 1]) return false;
      const k = normalizeKey(nums[i], nums[i + 1]);
      if (key === null) key = k; else if (k !== key) return false;
    }
    return true;
  },
  check(tiles) {
    const nums = numsOf(tiles);
    const d = diagnoseNums(nums);
    if (!d.ok) return d;
    return { ok: true, gain: nums.length - 2, summary: `${d.pairs.join(' = ')}（最簡比 ${d.key}）` };
  },
  // 串的過程中的即時預覽
  preview(tiles) {
    const nums = numsOf(tiles);
    const parts = [];
    for (let i = 0; i < nums.length; i += 2) parts.push(i + 1 < nums.length ? `${nums[i]}:${nums[i + 1]}` : `${nums[i]}:？`);
    return parts.join(' = ');
  },
};
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CHAIN_MATCH_CONTENT_MATH_RATIO_JS_1566752E1D

# math-practice-kit/assets/games/site/games/cipher-quest/app.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cipher-quest/app.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cipher-quest/app.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CIPHER_QUEST_APP_JS_B1F7783595'
// 數學密碼關（T5 單人闖關，離線版）：畫面與操作
// 網址參數：?ns=class（改用班級-座號，預設暱稱）、?room=1～4（直接進某一道鎖）、?seed=數字（固定題目，測試用）、
//          ?debug=1（把狀態與操作掛到 window.__cipherQuest）
// 全部用點選（不用 HTML5 拖放、不跳出系統鍵盤）；座標圖用 SVG 畫，不用任何圖片。本檔為本 skill 自寫。
import { getBackend, logEvent } from '../../shared/backend.js';
import { parsePlayer, remember, recall, queryParam } from '../../shared/identity.js';
import { GAME_ID, ROOMS, GRAPH_KEY, getRoom, makeRoom, newSeed, checkRow, hintFor, levelScore, SCORING, LETTERS, RANGE } from './engine.js';
import { kindLabel } from './rooms.js';

const $ = (s) => document.querySelector(s);
const ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ESC[c]);
const num = (n) => (n < 0 ? `−${-n}` : String(n));
const ns = queryParam('ns') === 'class' ? 'class' : 'demo'; // 自己在家玩：預設暱稱，?ns=class 才改班級-座號

const S = {
  be: null, player: null, progress: { unlocked: 1, best: {}, attempts: 0 },
  room: 1, seed: 0, P: null, answers: [], solved: [], results: [], active: 0,
  errors: 0, hints: 0, hintTexts: [], glow: null, drawLine: null, typedNum: '', typedWord: '', start: 0, step: 0, feedback: null,
};

// ---------- 小工具 ----------
function toast(msg, ms = 2200) {
  const t = $('#toast');
  t.textContent = msg;
  t.classList.remove('hidden');
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => t.classList.add('hidden'), ms);
}
function show(id) { for (const el of document.querySelectorAll('.screen')) el.classList.toggle('hidden', el.id !== id); }
const log = (kind, payload) => logEvent({ game: GAME_ID, room: null, player: S.player, kind, payload: { level: S.room, problemId: S.P ? `R${S.room}:${S.seed}` : undefined, ...payload } });
const progKey = () => `progress:${S.player}`;
const saveProgress = () => remember(GAME_ID, progKey(), S.progress);
const score = () => levelScore({ errors: S.errors, hints: S.hints });
function eqHtml(text) {
  const m = /^\((.+)\)\/(\d+) = (.+)$/.exec(text);
  return m ? `<span class="frac"><span>${esc(m[1])}</span><span>${esc(m[2])}</span></span> = ${esc(m[3])}` : esc(text);
}

// 座標平面（SVG）：line = {A, B, C}，points = [{letter, x, y}]
function planeSvg({ line = null, points = [], R = RANGE, size = 300, glow = null, labels = true, cls = 'plane' }) {
  const pad = labels ? 1.1 : 0.8, cell = size / (2 * (R + pad)); // 留白放得下邊緣的字母標籤
  const X = (x) => ((x + R + pad) * cell).toFixed(1), Y = (y) => ((R + pad - y) * cell).toFixed(1);
  let g = '';
  for (let k = -R; k <= R; k++) {
    g += `<line class="${k === 0 ? 'axis' : 'grid'}" x1="${X(k)}" y1="${Y(-R - pad)}" x2="${X(k)}" y2="${Y(R + pad)}"/>`;
    g += `<line class="${k === 0 ? 'axis' : 'grid'}" x1="${X(-R - pad)}" y1="${Y(k)}" x2="${X(R + pad)}" y2="${Y(k)}"/>`;
    if (labels && k && k % 2 === 0) g += `<text class="tick" x="${X(k)}" y="${(+Y(0) + cell * 0.7).toFixed(1)}">${num(k)}</text><text class="tick" x="${(+X(0) - cell * 0.45).toFixed(1)}" y="${(+Y(k) + cell * 0.2).toFixed(1)}">${num(k)}</text>`;
  }
  if (line) {
    const { A, B, C } = line, E = R + pad;
    const pts = B !== 0 ? [[-E, (C + A * E) / B], [E, (C - A * E) / B]] : [[C / A, -E], [C / A, E]];
    g += `<line class="the-line" x1="${X(pts[0][0])}" y1="${Y(pts[0][1])}" x2="${X(pts[1][0])}" y2="${Y(pts[1][1])}"/>`;
  }
  for (const p of points) {
    g += `<circle class="pt ${glow === p.letter ? 'glow' : ''}" cx="${X(p.x)}" cy="${Y(p.y)}" r="${(cell * 0.2).toFixed(1)}"/>`;
    g += `<text class="pt-label" x="${(+X(p.x) + cell * 0.28).toFixed(1)}" y="${(+Y(p.y) - cell * 0.22).toFixed(1)}">${esc(p.letter)}</text>`;
  }
  return `<svg class="${cls}" viewBox="0 0 ${size} ${size}" role="img" aria-label="座標平面">${g}</svg>`;
}
const SAMPLE = { '+0': [-1, 1, 0], '++': [-1, 1, 1.5], '+-': [-1, 1, -1.5], '-0': [1, 1, 0], '-+': [1, 1, 1.5], '--': [1, 1, -1.5], 'h+': [0, 1, 1.5], 'h-': [0, 1, -1.5], 'v+': [1, 0, 1.5], 'v-': [1, 0, -1.5] };
const keyIcon = (k) => { const [A, B, C] = SAMPLE[k.dir + k.side]; return planeSvg({ line: { A, B, C }, R: 3, size: 56, labels: false, cls: 'icon' }); };

// ---------- 開始、選關 ----------
function initStart() {
  $('#ns-badge').textContent = ns === 'demo' ? '試玩版（暱稱）' : '班級版';
  $('#id-label').textContent = ns === 'demo' ? '暱稱（1～12 字，不要用真實姓名）' : '班級-座號（例：815-08）';
  $('#player-input').placeholder = ns === 'demo' ? '例：解碼特務' : '815-08';
  $('#player-input').value = recall(GAME_ID, `player:${ns}`) || '';
  $('#start-form').addEventListener('submit', (e) => { e.preventDefault(); start(); });
  show('screen-start');
}
async function start() {
  const player = parsePlayer($('#player-input').value, ns);
  if (!player) { toast(ns === 'demo' ? '暱稱要 1～12 個字' : '請輸入 班級-座號，例如 815-08'); return; }
  S.player = player;
  remember(GAME_ID, `player:${ns}`, player);
  $('#who').textContent = player;
  S.be = await getBackend();
  $('#mode-badge').classList.toggle('hidden', S.be.mode !== 'local');
  S.progress = { unlocked: 1, best: {}, attempts: 0, ...(recall(GAME_ID, progKey()) || {}) };
  S.progress.attempts++;
  saveProgress();
  log('session_start', { attempt: S.progress.attempts, mode: 'solo', ns });
  const R = getRoom(queryParam('room'));
  if (R) startRoom(R.id, queryParam('seed') ? Number(queryParam('seed')) : undefined);
  else showMap();
}
function showMap() {
  $('#rooms').innerHTML = ROOMS.map((R) => {
    const open = R.id <= S.progress.unlocked;
    const best = S.progress.best[R.id];
    return `<button type="button" class="room ${open ? '' : 'locked'}" data-room="${R.id}" ${open ? '' : 'disabled'}>
      <b>第 ${R.id} 道　${esc(R.title)}</b><small>${esc(R.unit)}</small><small>${esc(R.note)}</small>
      <span class="lv-meta">${open ? (best != null ? `最佳 ${best} 分` : '還沒打開') : '未解鎖'}</span></button>`;
  }).join('');
  updateStatus();
  show('screen-map');
}

// ---------- 一道鎖 ----------
function startRoom(id, seed = newSeed()) {
  S.room = id;
  S.seed = seed >>> 0;
  S.P = makeRoom(id, S.seed);
  const n = S.P.rows.length;
  Object.assign(S, { answers: Array(n).fill(null), solved: Array(n).fill(false), results: Array(n).fill(null), active: 0,
    errors: 0, hints: 0, hintTexts: [], glow: null, drawLine: null, typedNum: '', typedWord: '', start: Date.now(), step: 0, feedback: null });
  log('level_start', { seed: S.seed, params: S.P.key === 'shift' ? { eq: S.P.eq.text, cipher: S.P.cipher } : { rows: S.P.rows.map((r) => r.text || r.nums) } });
  render();
  show('screen-room');
}
function setAnswer(i, value) {
  if (!S.P || S.solved[i] || i < 0 || i >= S.P.rows.length) return;
  S.answers[i] = value;
  S.results[i] = null;
  S.step++;
  log('move', { step: S.step, op: 'set', arg: { row: i, value }, valid: true });
  // 自動跳到下一個還沒填的列
  const next = S.answers.findIndex((a, k) => k > i && !S.solved[k] && (a === null || a === ''));
  if (S.P.key === 'graph' || S.P.key === 'intercept') S.active = next >= 0 ? next : i;
  render();
}
function check() {
  if (!S.P) return;
  if (S.P.key === 'shift') {
    S.answers[0] = S.solved[0] ? S.answers[0] : (S.typedNum === '' || S.typedNum === '−' ? null : Number(S.typedNum.replace('−', '-')));
    S.answers[1] = S.solved[1] ? S.answers[1] : S.typedWord || null;
  }
  const todo = S.P.rows.map((_, i) => i).filter((i) => !S.solved[i] && S.answers[i] !== null && S.answers[i] !== '');
  if (!todo.length) { toast('先作答，再按開鎖'); return; }
  const errs = [];
  let incomplete = 0;
  for (const i of todo) {
    const r = checkRow(S.P, i, S.answers[i]);
    S.results[i] = r;
    if (r.ok) S.solved[i] = true;
    else if (r.kind === 'incomplete') incomplete++;
    else { S.errors++; errs.push({ i, ...r }); }
    // 每一列各記一筆（my-log 用 correct 與單一的 err 統計誤解）
    if (r.kind !== 'incomplete') log('check', { step: i, row: i, answer: S.answers[i], correct: r.ok, ...(r.ok ? {} : { err: r.kind }), diff: r.ok ? 0 : 1 });
  }
  S.glow = null;
  S.drawLine = null;
  if (S.solved.every(Boolean)) return finish();
  if (S.P.key === 'shift' && S.solved[0] && todo.includes(0)) S.active = 1;
  if (errs.length) {
    const label = S.P.key === 'shift' ? (i) => (i === 0 ? '解 x' : '解碼') : S.P.key === 'intercept' ? (i) => `第 ${i + 1} 個字母` : (i) => `第 ${i + 1} 列`;
    S.feedback = { type: 'err', html: errs.map((e) => `<p><b>${label(e.i)}：${esc(kindLabel(e.kind))}</b>　${esc(e.feedback)}</p>`).join('') };
  } else if (incomplete) S.feedback = { type: 'info', html: esc(S.results.find((r) => r?.kind === 'incomplete').feedback) };
  else S.feedback = { type: 'ok', html: '檢查的都對了！繼續解開剩下的。' };
  render();
}
function useHint() {
  if (!S.P) return;
  const tier = Math.min(S.hints + 1, 3);
  const h = hintFor(S.P, S.solved, tier);
  S.hints++;
  S.hintTexts.push(h.text);
  S.glow = h.glow !== undefined ? { row: h.row, value: h.glow } : null;
  S.drawLine = h.drawLine ? { row: h.row, line: h.drawLine } : null;
  if (h.row >= 0) S.active = h.row;
  log('hint', { tier, row: h.row });
  render();
}
function clearUnsolved() {
  S.P.rows.forEach((_, i) => { if (!S.solved[i]) { S.answers[i] = null; S.results[i] = null; } });
  if (!S.solved[0]) S.typedNum = '';
  if (!S.solved[1]) S.typedWord = '';
  S.feedback = null;
  log('undo', { step: S.step, all: true });
  render();
}
function finish() {
  const sc = score();
  const firstTry = S.errors === 0 && S.hints === 0;
  log('level_done', { score: sc, errors: S.errors, hints: S.hints, steps: S.step, firstTry, ms: Date.now() - S.start, seed: S.seed, code: S.P.code });
  const p = S.progress;
  p.best[S.room] = Math.max(p.best[S.room] ?? 0, sc);
  p.unlocked = Math.max(p.unlocked, Math.min(ROOMS.length, S.room + 1));
  saveProgress();
  const R = getRoom(S.room);
  $('#done').innerHTML = `<h2>第 ${R.id} 道「${esc(R.title)}」打開了！</h2>
    <p class="big-code">密碼 <b>${esc(S.P.code)}</b></p>
    <p class="rv-total">本關 <b>${sc}</b> 分（錯 ${S.errors} 列、提示 ${S.hints} 次）${firstTry ? '　一次打開！' : ''}</p>
    ${S.room < ROOMS.length ? `<p class="muted">下一道：${esc(getRoom(S.room + 1).title)}（${esc(getRoom(S.room + 1).unit)}）</p>` : '<p class="muted">四道鎖全部打開了！可以再玩一次，每次的題目都不一樣。</p>'}`;
  $('#next-btn').classList.toggle('hidden', S.room >= ROOMS.length);
  updateStatus();
  show('screen-done');
}

// ---------- 畫面 ----------
function rowCls(i) {
  return ['row-btn', S.active === i ? 'active' : '', S.solved[i] ? 'solved' : '', S.results[i] && !S.results[i].ok && S.results[i].kind !== 'incomplete' ? 'wrong' : ''].filter(Boolean).join(' ');
}
function renderGraph() {
  const rows = S.P.rows.map((r, i) => `
    <button type="button" class="${rowCls(i)}" data-row="${i}" ${S.solved[i] ? 'aria-disabled="true"' : ''}>
      <span class="rn">第 ${i + 1} 列</span><span class="eq">${eqHtml(r.text)}</span><span class="ans">${S.answers[i] ?? '?'}</span></button>
    ${S.drawLine?.row === i ? `<div class="drawn">${planeSvg({ line: S.drawLine.line, size: 220 })}</div>` : ''}`).join('');
  const key = GRAPH_KEY.map((k) => `<button type="button" class="key" data-key="${k.digit}">${keyIcon(k)}<b>${k.digit}</b><span>${esc(k.label)}</span></button>`).join('');
  return `<div class="rows">${rows}</div><p class="sub">對照表：先點上面一列，再點下面的圖形，數字就會填進去。</p><div class="keygrid">${key}</div>`;
}
function renderIntruder() {
  return `<div class="rows">${S.P.rows.map((r, i) => `
    <div class="seq ${S.solved[i] ? 'solved' : ''} ${rowCls(i).includes('wrong') ? 'wrong' : ''}">
      <span class="rn">第 ${i + 1} 列　密碼第 ${i + 1} 位：<b>${S.solved[i] ? r.digit : '?'}</b></span>
      <div class="nums">${r.nums.map((n, k) => `<button type="button" class="n ${S.answers[i] === k ? 'picked' : ''} ${S.glow?.row === i && S.glow.value === k ? 'glow' : ''}" data-row="${i}" data-idx="${k}" ${S.solved[i] ? 'disabled' : ''}>${num(n)}</button>`).join('')}</div>
    </div>`).join('')}</div><p class="sub">每一列點一個你認為是入侵者的數，再按開鎖。入侵者的值就是那一位的密碼。</p>`;
}
function renderIntercept() {
  const pts = S.P.points;
  const rows = S.P.rows.map((r, i) => `<button type="button" class="${rowCls(i)}" data-row="${i}" ${S.solved[i] ? 'aria-disabled="true"' : ''}>
    <span class="rn">第 ${i + 1} 個字母</span><span class="eq">${eqHtml(r.text)}</span><span class="ans">${S.answers[i] ?? '?'}</span></button>`).join('');
  const letters = pts.map((p) => `<button type="button" class="letter ${S.glow?.value === p.letter ? 'glow' : ''}" data-letter="${p.letter}"><b>${p.letter}</b><small>(${num(p.x)}, ${num(p.y)})</small></button>`).join('');
  return `<div class="intercept"><div class="map">${planeSvg({ points: pts, line: S.drawLine?.line, glow: S.glow?.value })}</div>
    <div><div class="rows">${rows}</div><p class="sub">先點一條直線，再點它穿過的字母。</p><div class="letters">${letters}</div></div></div>`;
}
function renderShift() {
  const P = S.P;
  const xText = S.solved[0] ? String(P.eq.x) : S.typedNum || '?';
  let html = `<div class="shift"><div class="eq big">${eqHtml(P.eq.text)}</div>
    <div class="phase ${S.solved[0] ? 'solved' : ''} ${rowCls(0).includes('wrong') ? 'wrong' : ''}"><span class="rn">第 1 步　解出 x（偏移量）</span><b class="typed">x = ${esc(xText)}</b></div>`;
  if (!S.solved[0]) {
    html += `<div class="pad">${['1', '2', '3', '4', '5', '6', '7', '8', '9', '−', '0', '⌫'].map((k) => `<button type="button" class="pk" data-num="${k}">${k}</button>`).join('')}</div>`;
  } else {
    const w = P.word.length;
    const typed = S.solved[1] ? P.word : S.typedWord;
    html += `<div class="phase ${S.solved[1] ? 'solved' : ''} ${rowCls(1).includes('wrong') ? 'wrong' : ''}"><span class="rn">第 2 步　解碼：密文每個字母往 Z 的方向數 x 格</span>
      <div class="cipher">${[...P.cipher].map((c) => `<span>${c}</span>`).join('')}</div>
      <div class="cipher typed-word">${Array.from({ length: w }, (_, k) => `<span>${typed[k] ?? '_'}</span>`).join('')}</div></div>
      <div class="strip" aria-label="字母順序">${[...LETTERS].map((c, k) => `<span><b>${c}</b><small>${k + 1}</small></span>`).join('')}</div>`;
    if (!S.solved[1]) html += `<div class="abc">${[...LETTERS].map((c) => `<button type="button" class="ak" data-abc="${c}">${c}</button>`).join('')}<button type="button" class="ak wide" data-abc="⌫">⌫</button></div>`;
  }
  return html + '</div>';
}
function render() {
  if (!S.P) return;
  const R = getRoom(S.room);
  $('#r-unit').textContent = `第 ${R.id} 道　${R.unit}`;
  $('#r-title').textContent = R.title;
  $('#r-note').textContent = R.note;
  const code = S.P.key === 'intruder' ? S.P.rows.map((r, i) => (S.solved[i] ? r.digit : '_'))
    : S.P.key === 'graph' ? S.P.rows.map((r, i) => (S.solved[i] ? r.answer : '_'))
      : S.P.key === 'intercept' ? S.P.rows.map((r, i) => (S.solved[i] ? r.answer : '_'))
        : [...S.P.word].map((c) => (S.solved[1] ? c : '_'));
  $('#code').innerHTML = code.map((c) => `<span>${esc(c)}</span>`).join('');
  $('#room-body').innerHTML = S.P.key === 'graph' ? renderGraph() : S.P.key === 'intruder' ? renderIntruder() : S.P.key === 'intercept' ? renderIntercept() : renderShift();
  const fb = $('#feedback');
  if (S.feedback) { fb.className = `feedback ${S.feedback.type}`; fb.innerHTML = S.feedback.html; } else fb.className = 'feedback hidden';
  $('#hints').innerHTML = S.hintTexts.map((h, i) => `<li><b>提示 ${i + 1}</b>　${esc(h)}</li>`).join('');
  $('#hint-btn').textContent = `提示（−${SCORING.hint} 分）`;
  updateStatus();
}
function updateStatus() {
  $('#st-score').textContent = S.P ? score() : SCORING.full;
  $('#st-cleared').textContent = Object.keys(S.progress.best).length;
}

// ---------- 綁定 ----------
document.addEventListener('click', (e) => {
  const room = e.target.closest('[data-room]');
  if (room && !room.disabled) return startRoom(Number(room.dataset.room));
  if (!S.P || $('#screen-room').classList.contains('hidden')) return;
  const idx = e.target.closest('[data-idx]');
  if (idx && !idx.disabled) return setAnswer(Number(idx.dataset.row), Number(idx.dataset.idx));
  const row = e.target.closest('[data-row]');
  if (row) { const i = Number(row.dataset.row); if (!S.solved[i]) { S.active = i; render(); } return; }
  const key = e.target.closest('[data-key]');
  if (key) {
    if (S.solved[S.active]) { toast('先點一列還沒解開的'); return; }
    return setAnswer(S.active, Number(key.dataset.key));
  }
  const letter = e.target.closest('[data-letter]');
  if (letter) {
    if (S.solved[S.active]) { toast('先點一條還沒解開的直線'); return; }
    return setAnswer(S.active, letter.dataset.letter);
  }
  const pk = e.target.closest('[data-num]');
  if (pk) {
    const k = pk.dataset.num;
    if (k === '⌫') S.typedNum = S.typedNum.slice(0, -1);
    else if (k === '−') S.typedNum = S.typedNum.startsWith('−') ? S.typedNum.slice(1) : '−' + S.typedNum;
    else if (S.typedNum.replace('−', '').length < 3) S.typedNum += k;
    S.results[0] = null;
    return render();
  }
  const ak = e.target.closest('[data-abc]');
  if (ak) {
    const k = ak.dataset.abc;
    if (k === '⌫') S.typedWord = S.typedWord.slice(0, -1);
    else if (S.typedWord.length < S.P.word.length) S.typedWord += k;
    S.results[1] = null;
    return render();
  }
});
$('#check-btn').addEventListener('click', check);
$('#hint-btn').addEventListener('click', useHint);
$('#clear-btn').addEventListener('click', clearUnsolved);
$('#map-btn').addEventListener('click', showMap);
$('#map2-btn').addEventListener('click', showMap);
$('#again-btn').addEventListener('click', () => startRoom(S.room));
$('#next-btn').addEventListener('click', () => startRoom(Math.min(ROOMS.length, S.room + 1)));

if (queryParam('debug') === '1') {
  window.__cipherQuest = {
    S, startRoom, setAnswer, check, useHint, clearUnsolved, showMap, checkRow, hintFor,
    typeNumber(v) { S.typedNum = String(v).replace('-', '−'); render(); },
    typeWord(w) { S.typedWord = String(w).toUpperCase(); render(); },
  };
}
initStart();
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CIPHER_QUEST_APP_JS_B1F7783595

# math-practice-kit/assets/games/site/games/cipher-quest/engine.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cipher-quest/engine.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cipher-quest/engine.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CIPHER_QUEST_ENGINE_JS_8BF8AC150B'
// 數學密碼關（T5 單人闖關的第二個範例）：純邏輯，沒有 DOM，可以用 node --test 測試。
// 四道鎖：圖形鎖（直線特徵 → 數字）、數列鎖（等差數列裡的入侵者）、攔截鎖（直線穿過的字母）、偏移鎖（解方程式得偏移量再解碼）。
// 每一關的題目都由程式依種子隨機產生，產生後立刻驗證「答案唯一」，不唯一就重抽。不用任何圖片或生圖。
// 想法參考 2026-kh-puzzle（無授權檔），本檔全部自行撰寫；亂數 mulberry32 與 shuffle 沿用本 skill step-board/engine.js（MIT, mathruffian-dot）。

import { ROOMS, GRAPH_KEY, KINDS, EXPLAIN } from './rooms.js';
import { WORDS } from './words.js';

export const GAME_ID = 'cipher-quest';

// ---------- 亂數 ----------
export function mulberry32(seed) {
  let a = seed >>> 0;
  return function rng() {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export const newSeed = () => (Math.random() * 2 ** 32) >>> 0;
const randInt = (rng, lo, hi) => lo + Math.floor(rng() * (hi - lo + 1));
const pick = (rng, arr) => arr[Math.floor(rng() * arr.length)];
const sign = (rng) => (rng() < 0.5 ? -1 : 1);
export function shuffle(arr, rng = Math.random) {
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}
const gcd = (a, b) => { a = Math.abs(a); b = Math.abs(b); while (b) [a, b] = [b, a % b]; return a; };
export const getRoom = (id) => ROOMS.find((r) => r.id === Number(id)) || null;

// ---------- 方程式的文字 ----------
const MINUS = '−';
// terms：[[係數, 'x'|'y'|'']]，回傳一邊的文字
export function sideText(terms) {
  const ts = terms.filter(([c]) => c !== 0);
  if (!ts.length) return '0';
  return ts.map(([c, v], i) => {
    const mag = Math.abs(c);
    const body = v ? (mag === 1 ? v : `${mag}${v}`) : String(mag);
    return i === 0 ? (c < 0 ? MINUS : '') + body : (c < 0 ? ` ${MINUS} ` : ' + ') + body;
  }).join('');
}
const eqText = (L, R) => `${sideText(L)} = ${sideText(R)}`;
// Ax + By = C 的幾種寫法（都是同一條線）
function lineForms(A, B, C) {
  const f = [];
  if (A === 0) {
    f.push(eqText([[B, 'y']], [[C, '']]));
    if (C) f.push(eqText([[B, 'y'], [-C, '']], [[0, '']]));
    if (C % B === 0 && Math.abs(B) !== 1) f.push(eqText([[1, 'y']], [[C / B, '']]));
  } else if (B === 0) {
    f.push(eqText([[A, 'x']], [[C, '']]));
    if (C) f.push(eqText([[A, 'x'], [-C, '']], [[0, '']]));
    if (C % A === 0 && Math.abs(A) !== 1) f.push(eqText([[1, 'x']], [[C / A, '']]));
  } else {
    f.push(eqText([[A, 'x'], [B, 'y']], [[C, '']]));
    f.push(eqText([[B, 'y']], [[-A, 'x'], [C, '']]));
    f.push(eqText([[A, 'x']], [[-B, 'y'], [C, '']]));
    if (C) f.push(eqText([[A, 'x'], [B, 'y'], [-C, '']], [[0, '']]));
    if (A % B === 0 && C % B === 0) f.push(eqText([[1, 'y']], [[-A / B, 'x'], [C / B, '']]));
  }
  return f;
}

// ---------- 第 1 關：圖形鎖 ----------
export function classifyLine(A, B, C) {
  const sg = (n) => (n > 0 ? '+' : n < 0 ? '-' : '0');
  let dir, side;
  if (A === 0) { dir = 'h'; side = sg(C / B); }
  else if (B === 0) { dir = 'v'; side = sg(C / A); }
  else { dir = sg(-A / B); side = sg(C / B); }
  return GRAPH_KEY.find((k) => k.dir === dir && k.side === side)?.digit ?? null;
}
function lineFor(rng, digit) {
  const k = GRAPH_KEY[digit];
  let A, B, C;
  const sd = k.side === '+' ? 1 : k.side === '-' ? -1 : 0;
  if (k.dir === 'h') { A = 0; B = sign(rng) * randInt(rng, 1, 5); C = B * sd * randInt(rng, 1, 6); }
  else if (k.dir === 'v') { B = 0; A = sign(rng) * randInt(rng, 1, 5); C = A * sd * randInt(rng, 1, 6); }
  else {
    const s = k.dir === '+' ? 1 : -1;
    B = sign(rng) * randInt(rng, 1, 5);
    A = -s * Math.sign(B) * randInt(rng, 1, 5);
    C = sd * Math.sign(B) * randInt(rng, 1, 12);
  }
  return { A, B, C };
}
export function diagnoseGraph(trueDigit, chosen) {
  const T = GRAPH_KEY[trueDigit], D = GRAPH_KEY[chosen];
  if (!D || T === D) return 'ok';
  const hv = (x) => x.dir === 'h' || x.dir === 'v';
  if (hv(T) && hv(D)) return T.dir !== D.dir ? 'horiz_vert' : 'intercept_sign';
  if (!hv(T) && !hv(D)) {
    if (T.dir !== D.dir && T.side === D.side) return 'slope_sign';
    if (T.dir === D.dir && T.side !== D.side) return 'intercept_sign';
  }
  return 'other';
}
function makeGraph(rng) {
  const digits = shuffle([0, 1, 2, 3, 4, 5, 6, 7, 8, 9], rng).slice(0, 4);
  const rows = digits.map((d) => {
    for (let t = 0; t < 50; t++) {
      const { A, B, C } = lineFor(rng, d);
      if (classifyLine(A, B, C) !== d) continue;
      const text = pick(rng, lineForms(A, B, C));
      return { A, B, C, text, answer: d };
    }
    throw new Error('圖形鎖出題失敗');
  });
  return { rows, code: digits.join('') };
}

// ---------- 第 2 關：數列鎖 ----------
export const isArithmetic = (list) => list.length >= 3 && list.every((v, i) => i < 2 || v - list[i - 1] === list[1] - list[0]);
export function intruderPositions(nums) {
  return nums.map((_, i) => i).filter((i) => isArithmetic(nums.filter((_, j) => j !== i)));
}
const look = (n) => `${n < 0 ? 'neg' : 'pos'}${String(Math.abs(n)).length}`;
export function uniqueLook(nums, i) {
  const k = look(nums[i]);
  return nums.filter((n) => look(n) === k).length === 1;
}
export function diagnoseIntruder(row, chosen) {
  if (chosen === row.answer) return 'ok';
  if (Math.abs(chosen - row.answer) === 1) return 'neighbor_pick';
  if (uniqueLook(row.nums, chosen)) return 'looks_odd';
  return 'other';
}
function makeIntruderRow(rng, D) {
  for (let t = 0; t < 400; t++) {
    const d = sign(rng) * randInt(rng, 2, 9);
    const a0 = randInt(rng, -25, 30);
    const terms = Array.from({ length: 6 }, (_, k) => a0 + k * d);
    const lo = Math.min(...terms), hi = Math.max(...terms);
    if (!(D > lo && D < hi) || terms.includes(D)) continue;
    if (!terms.some((v) => v >= 0 && v <= 9)) continue; // 入侵者不能是唯一的一位數
    if (terms.some((v) => Math.abs(v) > 60)) continue;
    const pos = d > 0 ? terms.filter((v) => v < D).length : terms.filter((v) => v > D).length;
    const nums = [...terms.slice(0, pos), D, ...terms.slice(pos)];
    const where = intruderPositions(nums);
    if (where.length !== 1 || where[0] !== pos) continue;
    if (uniqueLook(nums, pos)) continue; // 外觀不能洩漏答案
    return { nums, answer: pos, digit: D, d };
  }
  throw new Error('數列鎖出題失敗');
}
function makeIntruder(rng) {
  const digits = Array.from({ length: 4 }, () => randInt(rng, 0, 9));
  return { rows: digits.map((D) => makeIntruderRow(rng, D)), code: digits.join('') };
}

// ---------- 第 3 關：攔截鎖 ----------
export const LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
export const RANGE = 6;
export function diagnoseIntercept(row, point) {
  const { A, B, C } = row;
  if (A * point.x + B * point.y === C) return point.letter === row.answer ? 'ok' : 'other';
  if (A * point.y + B * point.x === C) return 'xy_swapped';
  if (-A * point.x + B * point.y === C || A * point.x - B * point.y === C) return 'sign_slip';
  if (A * point.x + B * point.y === -C) return 'constant_sign';
  return 'other';
}
export const onLine = (row, p) => row.A * p.x + row.B * p.y === row.C;
function makeIntercept(rng) {
  for (let tries = 0; tries < 200; tries++) {
    const word = pick(rng, WORDS.filter((w) => w.length >= 3 && w.length <= 5));
    const own = [...new Set(word)];
    const taken = new Set();
    const key = (x, y) => `${x},${y}`;
    const points = [];
    for (const letter of own) {
      let x, y;
      do { x = randInt(rng, -RANGE, RANGE); y = randInt(rng, -RANGE, RANGE); } while (taken.has(key(x, y)) || (x === 0 && y === 0));
      taken.add(key(x, y));
      points.push({ letter, x, y });
    }
    const at = (letter) => points.find((p) => p.letter === letter);
    const rows = [];
    let okRows = true;
    for (const letter of word) {
      const T = at(letter);
      let row = null;
      for (let t = 0; t < 60 && !row; t++) {
        const A = sign(rng) * randInt(rng, 1, 5), B = sign(rng) * randInt(rng, 1, 5);
        if (gcd(A, B) !== 1) continue;
        const C = A * T.x + B * T.y;
        if (Math.abs(C) > 40 || rows.some((r) => r.A === A && r.B === B && r.C === C)) continue;
        if (points.some((p) => p !== T && A * p.x + B * p.y === C)) continue;
        const forms = lineForms(A, B, C).slice(0, 3);
        row = { A, B, C, text: pick(rng, forms), answer: letter };
      }
      if (!row) { okRows = false; break; }
      rows.push(row);
    }
    if (!okRows) continue;
    const free = shuffle([...LETTERS].filter((l) => !own.includes(l)), rng);
    const fits = (x, y) => Math.abs(x) <= RANGE && Math.abs(y) <= RANGE && !taken.has(key(x, y)) && !rows.some((r) => onLine(r, { x, y }));
    // 陷阱字母：放在「犯了某種錯就會選到」的位置
    for (const row of shuffle(rows, rng)) {
      const T = at(row.answer);
      const traps = shuffle([[T.y, T.x, 'xy_swapped'], [-T.x, T.y, 'sign_slip'], [T.x, -T.y, 'sign_slip'], [-T.x, -T.y, 'constant_sign']], rng);
      let added = 0;
      for (const [x, y, kind] of traps) {
        if (added >= 2 || points.length >= 11) break;
        if (!fits(x, y) || diagnoseIntercept(row, { x, y, letter: '?' }) !== kind) continue;
        taken.add(key(x, y));
        points.push({ letter: free.pop(), x, y, trap: kind });
        added++;
      }
    }
    while (points.length < 12) {
      const x = randInt(rng, -RANGE, RANGE), y = randInt(rng, -RANGE, RANGE);
      if (!fits(x, y)) continue;
      taken.add(key(x, y));
      points.push({ letter: free.pop(), x, y });
    }
    // 驗證：每條線剛好穿過一個字母，而且就是答案
    if (!rows.every((r) => { const hit = points.filter((p) => onLine(r, p)); return hit.length === 1 && hit[0].letter === r.answer; })) continue;
    points.sort((a, b) => a.letter.localeCompare(b.letter));
    return { rows, points, word, code: word };
  }
  throw new Error('攔截鎖出題失敗');
}

// ---------- 第 4 關：偏移鎖 ----------
export const shiftWord = (w, k) => [...w].map((ch) => LETTERS[(((LETTERS.indexOf(ch) + k) % 26) + 26) % 26]).join('');
function makeEquation(rng) {
  for (let t = 0; t < 200; t++) {
    const x = randInt(rng, 1, 12);
    const form = pick(rng, ['ax+b=c', 'a(x+b)=c', '(x+b)/a=c', 'ax+b=cx+d']);
    let text, wrong;
    if (form === 'ax+b=c') {
      const a = randInt(rng, 2, 9), b = sign(rng) * randInt(rng, 1, 20), c = a * x + b;
      text = eqText([[a, 'x'], [b, '']], [[c, '']]);
      wrong = [['move_sign', (c + b) / a], ['inverse_op', c - b - a], ['inverse_op', (c - b) * a]];
    } else if (form === 'a(x+b)=c') {
      const a = randInt(rng, 2, 6), b = sign(rng) * randInt(rng, 1, 9), c = a * (x + b);
      if (x + b === 0) continue;
      text = `${a}(${sideText([[1, 'x'], [b, '']])}) = ${sideText([[c, '']])}`;
      wrong = [['move_sign', c / a + b], ['distribute_partial', (c - b) / a], ['inverse_op', c - a - b], ['inverse_op', c * a - b]];
    } else if (form === '(x+b)/a=c') {
      const a = randInt(rng, 2, 6), c = randInt(rng, 1, 9), b = a * c - x;
      if (b === 0 || Math.abs(b) > 30) continue;
      text = `(${sideText([[1, 'x'], [b, '']])})/${a} = ${c}`;
      wrong = [['move_sign', a * c + b], ['inverse_op', c + a - b], ['inverse_op', c / a - b]];
    } else {
      const a = randInt(rng, 3, 9), c = randInt(rng, 1, a - 1), b = sign(rng) * randInt(rng, 1, 15), d = (a - c) * x + b;
      text = eqText([[a, 'x'], [b, '']], [[c, 'x'], [d, '']]);
      wrong = [['move_sign', (d + b) / (a - c)], ['move_sign', (d - b) / (a + c)], ['inverse_op', d - b - (a - c)], ['inverse_op', (d - b) * (a - c)]];
    }
    const traps = wrong.filter(([, v]) => Number.isInteger(v) && v !== x);
    if (!traps.length) continue; // 至少要有一個「整數的錯答案」能被打出來
    return { x, form, text, wrong };
  }
  throw new Error('偏移鎖出題失敗');
}
export function diagnoseSolve(eq, v) {
  if (v === eq.x) return 'ok';
  const hit = eq.wrong.find(([, w]) => Math.abs(w - v) < 1e-9);
  return hit ? hit[0] : 'other';
}
export function diagnoseDecode(puzzle, typed) {
  const w = String(typed || '').toUpperCase();
  if (w === puzzle.word) return 'ok';
  const { cipher, eq } = puzzle;
  if (w === shiftWord(cipher, -eq.x)) return 'shift_direction';
  if (w === shiftWord(cipher, eq.x - 1) || w === shiftWord(cipher, eq.x + 1)) return 'count_start';
  return 'other';
}
function makeShift(rng) {
  const eq = makeEquation(rng);
  for (let t = 0; t < 50; t++) {
    const word = pick(rng, WORDS);
    const cipher = shiftWord(word, -eq.x);
    const decoys = [shiftWord(cipher, -eq.x), shiftWord(cipher, eq.x - 1), shiftWord(cipher, eq.x + 1)];
    if (decoys.includes(word) || cipher === word) continue;
    return { eq, word, cipher, code: word, rows: [{ type: 'solve', answer: eq.x }, { type: 'decode', answer: word }] };
  }
  throw new Error('偏移鎖出題失敗');
}

// ---------- 出題入口與判定 ----------
const MAKERS = { graph: makeGraph, intruder: makeIntruder, intercept: makeIntercept, shift: makeShift };
export function makeRoom(roomId, seed) {
  const room = getRoom(roomId) || ROOMS[0];
  const rng = mulberry32((seed ^ Math.imul(room.id, 0x9e3779b1)) >>> 0);
  return { room: room.id, key: room.key, seed, ...MAKERS[room.key](rng) };
}
// 判定一列：value 是孩子的答案（圖形鎖：數字；數列鎖：第幾個數；攔截鎖：字母；偏移鎖：x 或單字）
// 回傳 {ok, kind, feedback}；沒有作答回傳 kind 'incomplete'（不算錯）
export function checkRow(puzzle, i, value) {
  const row = puzzle.rows[i];
  if (value === null || value === undefined || value === '') return { ok: false, kind: 'incomplete', feedback: '這一列還沒有作答。' };
  let kind;
  if (puzzle.key === 'graph') kind = diagnoseGraph(row.answer, Number(value));
  else if (puzzle.key === 'intruder') kind = diagnoseIntruder(row, Number(value));
  else if (puzzle.key === 'intercept') {
    const p = puzzle.points.find((q) => q.letter === value);
    kind = p ? diagnoseIntercept(row, p) : 'other';
  } else if (row.type === 'solve') kind = diagnoseSolve(puzzle.eq, Number(value));
  else {
    if (String(value).length !== puzzle.word.length) return { ok: false, kind: 'incomplete', feedback: `要打滿 ${puzzle.word.length} 個字母。` };
    kind = diagnoseDecode(puzzle, value);
  }
  if (kind === 'ok') return { ok: true, kind, feedback: '正確！' };
  return { ok: false, kind, feedback: EXPLAIN[kind] || '再檢查一次這一列。' };
}

// ---------- 提示（①策略 ②指出關鍵 ③幾乎給答案；都針對第一個還沒解開的列） ----------
export function hintFor(puzzle, solved, tier) {
  const room = getRoom(puzzle.room);
  const i = puzzle.rows.findIndex((_, k) => !solved[k]);
  if (tier === 1 || i < 0) return { tier, text: room.strategy, row: i };
  const row = puzzle.rows[i];
  const n = i + 1;
  if (puzzle.key === 'graph') {
    const k = GRAPH_KEY[row.answer];
    if (tier === 2) {
      return { tier, row: i, text: k.dir === 'h' || k.dir === 'v' ? `第 ${n} 列只剩一個變數：想想「x = 常數」和「y = 常數」各是哪一種線。` : `第 ${n} 列整理成 y = mx + b 之後，m 是${k.dir === '+' ? '正' : '負'}的；再看 b。` };
    }
    return { tier, row: i, text: `第 ${n} 列的直線畫出來了（看灰色座標圖）。`, drawLine: row };
  }
  if (puzzle.key === 'intruder') {
    if (tier === 2) {
      const diffs = row.nums.slice(1).map((v, k) => v - row.nums[k]);
      return { tier, row: i, text: `第 ${n} 列相鄰兩數的差：${diffs.map((d) => (d < 0 ? MINUS + -d : '+' + d)).join('、')}。找出被打亂的地方。` };
    }
    return { tier, row: i, text: `第 ${n} 列發亮的就是入侵者。`, glow: row.answer };
  }
  if (puzzle.key === 'intercept') {
    if (tier === 2) return { tier, row: i, text: `第 ${n} 條直線畫在地圖上了：看它穿過哪一個字母，再代入確認。`, drawLine: row };
    return { tier, row: i, text: `第 ${n} 條直線穿過發亮的字母，把它的座標代進去驗算看看。`, glow: row.answer };
  }
  // 偏移鎖
  const eq = puzzle.eq;
  if (row.type === 'solve') {
    const steps = {
      'ax+b=c': '先把常數移到右邊（記得變號），再兩邊同除以 x 的係數。',
      'a(x+b)=c': '可以先兩邊同除以括號外的數，或先去括號（括號裡每一項都要乘）。',
      '(x+b)/a=c': '先兩邊同乘以分母，去掉分數，再移項。',
      'ax+b=cx+d': '先把含 x 的項移到左邊、常數移到右邊（都要變號），再合併。',
    };
    if (tier === 2) return { tier, row: i, text: steps[eq.form] };
    return { tier, row: i, text: `代進去檢查：x = ${eq.x} 時，等號兩邊相等。` };
  }
  if (tier === 2) return { tier, row: i, text: `偏移量是 ${eq.x}：密文第一個字母 ${puzzle.cipher[0]} 往 Z 的方向數 ${eq.x} 格。` };
  return { tier, row: i, text: `第一個字母是 ${puzzle.word[0]}，其他字母照同樣的格數往後推。` };
}

// ---------- 計分（每關 100；錯一列 −5、提示一次 −10；最低 40） ----------
export const SCORING = { full: 100, error: 5, hint: 10, min: 40 };
export const levelScore = ({ errors = 0, hints = 0 } = {}, S = SCORING) => Math.max(S.min, S.full - errors * S.error - hints * S.hint);

export { ROOMS, GRAPH_KEY, KINDS, EXPLAIN };
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CIPHER_QUEST_ENGINE_JS_8BF8AC150B

# math-practice-kit/assets/games/site/games/cipher-quest/index.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cipher-quest/index.html")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cipher-quest/index.html" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CIPHER_QUEST_INDEX_HTML_F31CC47740'
<!doctype html>
<html lang="zh-Hant">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>數學密碼關</title>
  <meta name="description" content="四道數學密碼鎖：直線圖形、等差數列入侵者、直線攔截、方程式偏移鎖。題目由程式產生，離線可玩。">
  <link rel="stylesheet" href="../../shared/base.css">
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <header class="statusbar" aria-live="polite">
    <span class="brand">數學密碼關</span>
    <span class="chip">本關 <b id="st-score">100</b> 分</span>
    <span class="chip">已開 <b id="st-cleared">0</b> 道鎖</span>
    <span class="chip who" id="who"></span>
    <span class="mode-badge hidden" id="mode-badge" title="資料只存在這台裝置的瀏覽器">本機模式</span>
  </header>

  <main class="wrap">
    <section id="screen-start" class="screen panel narrow">
      <h1>數學密碼關 <span class="mode-badge" id="ns-badge"></span></h1>
      <p class="muted">四道鎖，一道比一道難。每道鎖的密碼都藏在數學題裡：算對了，密碼才會一格一格亮起來。</p>
      <form id="start-form">
        <label for="player-input" id="id-label">暱稱（1～12 字，不要用真實姓名）</label>
        <input id="player-input" autocomplete="off" inputmode="text" maxlength="12" required>
        <button class="primary" id="start-btn" type="submit">開始解鎖</button>
      </form>
    </section>

    <section id="screen-map" class="screen panel hidden">
      <h2>選一道鎖</h2>
      <p class="muted">開了一道鎖，下一道才會打開；開過的鎖可以重玩，每次的題目都不一樣。</p>
      <div class="rooms" id="rooms"></div>
    </section>

    <section id="screen-room" class="screen hidden">
      <div class="panel">
        <div class="r-head">
          <div><div class="p-title" id="r-unit"></div><h2 id="r-title"></h2></div>
          <div class="code" id="code" aria-label="密碼"></div>
        </div>
        <p class="muted" id="r-note"></p>
        <div id="room-body"></div>
        <div class="feedback hidden" id="feedback" role="status"></div>
        <ol class="hints" id="hints"></ol>
        <div class="actions">
          <button type="button" class="primary" id="check-btn">開鎖（檢查）</button>
          <button type="button" id="hint-btn">提示</button>
          <button type="button" id="clear-btn">清除沒解開的</button>
          <button type="button" id="map-btn">選關</button>
        </div>
      </div>
    </section>

    <section id="screen-done" class="screen panel hidden">
      <div id="done"></div>
      <div class="row end">
        <button type="button" id="again-btn">再玩一次</button>
        <button type="button" id="map2-btn">選關</button>
        <button type="button" class="primary" id="next-btn">下一道鎖</button>
      </div>
    </section>
  </main>

  <div class="toast hidden" id="toast" role="alert"></div>
  <script type="module" src="app.js"></script>
</body>
</html>
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CIPHER_QUEST_INDEX_HTML_F31CC47740

# math-practice-kit/assets/games/site/games/cipher-quest/rooms.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cipher-quest/rooms.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cipher-quest/rooms.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CIPHER_QUEST_ROOMS_JS_391E1A5EFD'
// 數學密碼關的關卡資料（邏輯在 engine.js）。
// 想法參考自 2026-kh-puzzle 的公開教案構想（圖形特徵、等差入侵者、直線攔截、偏移鎖）；
// 該 repo 沒有授權檔，所以這裡的對照表、文字、出題與判定都是本 skill 自己設計與撰寫，沒有複製任何程式或文字。

export const ROOMS = [
  { id: 1, key: 'graph', title: '圖形鎖', unit: '七下 二元一次方程式的圖形（A-7-6）', note: '看方程式判斷直線的樣子，對照表換成數字',
    strategy: '把式子整理成 y = mx + b：m 的正負決定往右上還是右下，b 的正負決定 y 截距；只剩 x 或只剩 y 的是鉛垂線或水平線。' },
  { id: 2, key: 'intruder', title: '數列鎖', unit: '八下 等差數列（N-8-4）', note: '每一列藏了一個不屬於等差數列的數',
    strategy: '算出相鄰兩數的差：等差數列的差都一樣，入侵者會讓它左右兩邊的差同時變怪。' },
  { id: 3, key: 'intercept', title: '攔截鎖', unit: '七下 二元一次方程式的解（A-7-4）', note: '每條直線只穿過地圖上的一個字母',
    strategy: '把字母的座標 (x, y) 代進方程式，左邊算出來剛好等於右邊的，就是直線穿過的字母。' },
  { id: 4, key: 'shift', title: '偏移鎖', unit: '七上 一元一次方程式（A-7-3）', note: '解出 x，再把密文每個字母往後推 x 格',
    strategy: '先解方程式：去括號、移項（變號）、兩邊同除以 x 的係數。解出 x 後，密文每個字母往 Z 的方向數 x 格。' },
];

// 圖形鎖的對照表（本 skill 自訂的編號）：dir 是 '+'（往右上）、'-'（往右下）、'h'（水平）、'v'（鉛垂）；
// side 是截距的正負：斜線看 y 截距，水平線看 y 等於多少，鉛垂線看 x 等於多少；'0' 表示通過原點。
export const GRAPH_KEY = [
  { digit: 0, dir: '+', side: '0', label: '往右上斜，通過原點' },
  { digit: 1, dir: 'v', side: '+', label: '鉛垂線，在 y 軸右邊' },
  { digit: 2, dir: 'h', side: '+', label: '水平線，在 x 軸上方' },
  { digit: 3, dir: '+', side: '+', label: '往右上斜，y 截距是正的' },
  { digit: 4, dir: '+', side: '-', label: '往右上斜，y 截距是負的' },
  { digit: 5, dir: 'v', side: '-', label: '鉛垂線，在 y 軸左邊' },
  { digit: 6, dir: 'h', side: '-', label: '水平線，在 x 軸下方' },
  { digit: 7, dir: '-', side: '+', label: '往右下斜，y 截距是正的' },
  { digit: 8, dir: '-', side: '-', label: '往右下斜，y 截距是負的' },
  { digit: 9, dir: '-', side: '0', label: '往右下斜，通過原點' },
];

// 誤解代碼 → 中文（留痕、結算都只用代碼分群）
export const KINDS = {
  slope_sign: '斜率的正負判斷錯',
  intercept_sign: '截距（線在軸的哪一邊）判斷錯',
  horiz_vert: '水平線和鉛垂線弄反',
  neighbor_pick: '選到入侵者隔壁的數',
  looks_odd: '只看數字外觀（正負、位數），沒有算差',
  xy_swapped: '代入時 x、y 對調',
  sign_slip: '代入負數時正負號出錯',
  constant_sign: '等號右邊常數的正負號弄反',
  move_sign: '移項沒有變號',
  distribute_partial: '去括號只乘了第一項',
  inverse_op: '消去係數時用錯運算',
  shift_direction: '解碼方向反了',
  count_start: '數格子時多數或少數一格',
};
export const kindLabel = (k) => KINDS[k] || (k === 'other' ? '其他（未歸類）' : k);

// 每種誤解的說明（只說錯在哪一類，不直接給答案）
export const EXPLAIN = {
  slope_sign: '往哪邊斜判斷錯了：把式子整理成 y = mx + b，看 m 是正還是負（移項時記得變號）。',
  intercept_sign: '線在軸的哪一邊判斷錯了：斜線令 x = 0 算出 y；水平線看 y 等於多少；鉛垂線看 x 等於多少。',
  horiz_vert: '水平線和鉛垂線弄反了：只剩 y 的式子（y = 常數）是水平線，只剩 x 的式子（x = 常數）是鉛垂線。',
  neighbor_pick: '選到入侵者隔壁的數了：入侵者會讓它左右兩邊的差同時不對，找「兩邊的差都怪」的那一個。',
  looks_odd: '這個數只是看起來特別（正負號或位數不一樣），它其實在等差數列裡；請用相鄰兩數的差判斷。',
  xy_swapped: '代入時 x 和 y 對調了：座標 (a, b) 的第一個數是 x、第二個數是 y。',
  sign_slip: '代入負數時正負號出錯了：負數代進去要加括號，例如 3 × (−2) = −6、−2 × (−3) = 6。',
  constant_sign: '算出來的左邊和右邊差了一個負號：等號右邊的常數正負號要看清楚。',
  move_sign: '移項沒有變號：把一項從等號一邊搬到另一邊，加變減、減變加。',
  distribute_partial: '去括號時只乘了第一項：a(x + b) 要乘開成 ax + ab，括號裡每一項都要乘到。',
  inverse_op: '消去 x 的係數時用錯運算：乘在 x 上的係數要兩邊同除；分母要兩邊同乘。',
  shift_direction: '解碼方向反了：加密時是往 A 的方向推，解碼要往 Z 的方向數 x 個字母。',
  count_start: '數格子時多數或少數了一格：從密文字母的「下一個」字母開始數 1。',
};
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CIPHER_QUEST_ROOMS_JS_391E1A5EFD

# math-practice-kit/assets/games/site/games/cipher-quest/style.css
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cipher-quest/style.css")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cipher-quest/style.css" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CIPHER_QUEST_STYLE_CSS_7AC912C01F'
/* 數學密碼關：手機 390px 不橫向捲動、觸控目標約 48px；色彩用 base.css 的 token（含深色模式） */
.statusbar {
  position: sticky; top: 0; z-index: 20; display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
  padding: 8px 16px; background: var(--panel); border-bottom: 1px solid var(--line); box-shadow: var(--shadow);
}
.statusbar .brand { font-weight: 700; margin-right: 4px; }
.chip { display: inline-flex; align-items: center; gap: 4px; padding: 4px 12px; border-radius: 999px; background: var(--bg); font-size: 15px; }
.chip b { font-size: 18px; }
.chip.who:empty { display: none; }
.narrow { max-width: 560px; margin: 24px auto; }
h1 { font-size: 26px; margin: 0 0 8px; }
h2 { font-size: 22px; margin: 0 0 4px; }
#start-form { display: grid; gap: 12px; }
#player-input { width: 100%; }
.row.end { justify-content: flex-end; margin-top: 12px; }

/* 選關 */
.rooms { display: grid; gap: 10px; grid-template-columns: repeat(auto-fill, minmax(min(100%, 240px), 1fr)); }
.room { display: grid; gap: 2px; text-align: left; padding: 12px 14px; min-height: 96px; }
.room small { color: var(--muted); font-weight: 400; }
.lv-meta { font-size: 14px; color: var(--ok); font-weight: 600; }
.room.locked .lv-meta { color: var(--muted); }

/* 關卡頂部與密碼 */
.r-head { display: flex; justify-content: space-between; gap: 12px; align-items: flex-start; flex-wrap: wrap; }
.p-title { font-size: 14px; color: var(--muted); }
.code { display: flex; gap: 4px; flex-wrap: wrap; }
.code span { min-width: 34px; height: 42px; display: inline-grid; place-items: center; border-radius: 8px; background: var(--ink); color: var(--bg); font-size: 22px; font-weight: 700; font-family: ui-monospace, Menlo, monospace; }
.sub { font-size: 15px; color: var(--muted); margin: 12px 0 8px; }

/* 一列一列的題目 */
.rows { display: grid; gap: 8px; }
.row-btn { display: grid; grid-template-columns: auto 1fr auto; gap: 10px; align-items: center; text-align: left; font-weight: 500; padding: 8px 12px; }
.row-btn .rn { font-size: 14px; color: var(--muted); white-space: nowrap; }
.row-btn .eq { font-size: 20px; overflow-wrap: anywhere; }
.row-btn .ans { min-width: 40px; height: 40px; display: inline-grid; place-items: center; border-radius: 8px; background: var(--bg); font-size: 22px; font-weight: 700; }
.row-btn.active { border-color: var(--accent); box-shadow: 0 0 0 2px var(--accent); }
.row-btn.solved, .seq.solved, .phase.solved { border-color: var(--ok); background: var(--ok-soft); }
.row-btn.solved .ans { background: var(--ok); color: #fff; }
.row-btn.wrong, .seq.wrong, .phase.wrong { border-color: var(--red); background: var(--red-soft); }
.drawn { display: flex; justify-content: center; }
.eq.big { font-size: 26px; font-weight: 700; text-align: center; margin: 8px 0 12px; }
.frac { font-size: .9em; }

/* 圖形鎖對照表 */
.keygrid { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 150px), 1fr)); gap: 8px; }
.key { display: grid; grid-template-columns: 56px auto; grid-template-rows: auto auto; column-gap: 8px; align-items: center; text-align: left; padding: 6px 8px; font-weight: 500; }
.key svg { grid-row: span 2; }
.key b { font-size: 22px; }
.key span { font-size: 13px; line-height: 1.3; color: var(--muted); }

/* 座標平面 */
.plane { width: 100%; max-width: 340px; height: auto; display: block; margin: 0 auto; background: var(--panel); border-radius: 10px; }
.icon { width: 56px; height: 56px; }
.plane .grid, .icon .grid { stroke: var(--line); stroke-width: 1; }
.plane .axis, .icon .axis { stroke: var(--muted); stroke-width: 1.6; }
.plane .the-line, .icon .the-line { stroke: var(--accent); stroke-width: 3; }
.plane .tick { font-size: 10px; fill: var(--muted); text-anchor: middle; }
.plane .pt { fill: var(--blue); }
.plane .pt.glow { fill: var(--warn); stroke: var(--warn); stroke-width: 6; stroke-opacity: .4; }
.plane .pt-label { font-size: 15px; font-weight: 700; fill: var(--ink); }

/* 數列鎖 */
.seq { border: 1px solid var(--line); border-radius: 12px; padding: 8px; }
.seq .rn { font-size: 14px; color: var(--muted); }
.nums { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 4px; margin-top: 6px; }
.n { min-width: 0; min-height: 52px; padding: 4px 0; font-size: 18px; }
.n.picked { background: var(--accent); border-color: var(--accent); color: #fff; }

/* 攔截鎖 */
.intercept { display: grid; gap: 12px; }
@media (min-width: 820px) { .intercept { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); align-items: start; } }
.letters { display: grid; grid-template-columns: repeat(auto-fill, minmax(84px, 1fr)); gap: 6px; }
.letter { display: grid; padding: 4px; min-height: 52px; }
.letter b { font-size: 20px; }
.letter small { font-size: 13px; color: var(--muted); font-weight: 500; }

/* 偏移鎖 */
.phase { border: 1px solid var(--line); border-radius: 12px; padding: 10px 12px; margin-bottom: 10px; display: grid; gap: 6px; }
.phase .rn { font-size: 14px; color: var(--muted); }
.typed { font-size: 24px; }
.pad { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 6px; max-width: 320px; margin: 0 auto 10px; }
.pk { font-size: 22px; min-height: 52px; }
.cipher { display: flex; gap: 4px; flex-wrap: wrap; }
.cipher span { width: 40px; height: 44px; display: inline-grid; place-items: center; border-radius: 8px; background: var(--bg); font-size: 22px; font-weight: 700; font-family: ui-monospace, Menlo, monospace; }
.typed-word span { background: var(--blue-soft); }
.strip { display: grid; grid-template-columns: repeat(13, minmax(0, 1fr)); gap: 2px; margin-bottom: 10px; }
.strip span { display: grid; text-align: center; background: var(--bg); border-radius: 6px; padding: 2px 0; }
.strip b { font-size: 15px; }
.strip small { font-size: 11px; color: var(--muted); }
.abc { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 4px; }
.ak { min-width: 0; min-height: 48px; padding: 4px 0; font-size: 18px; }
.ak.wide { grid-column: span 2; }

/* 共用：發亮、回饋、提示、按鈕 */
.glow { animation: pulse 1s ease-in-out infinite; outline: 3px solid var(--warn); outline-offset: 2px; }
@keyframes pulse { 50% { outline-color: transparent; } }
.feedback { margin-top: 12px; padding: 10px 14px; border-radius: 12px; font-size: 16px; }
.feedback p { margin: 4px 0; }
.feedback.ok { background: var(--ok-soft); color: var(--ok); }
.feedback.err { background: var(--red-soft); color: var(--red); }
.feedback.info { background: var(--warn-soft); color: var(--warn); }
.hints { margin: 12px 0 0; padding-left: 0; list-style: none; display: grid; gap: 6px; font-size: 16px; }
.hints li { padding: 8px 12px; border-radius: 10px; background: var(--bg); }
.hints:empty { display: none; }
.actions { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 8px; margin-top: 12px; }
.actions button { min-height: 52px; padding: 8px 6px; }
.big-code { font-size: 22px; }
.big-code b { font-size: 34px; letter-spacing: .15em; font-family: ui-monospace, Menlo, monospace; }
.rv-total { font-size: 18px; }

@media (max-width: 520px) {
  .wrap { padding: 12px; }
  .panel { padding: 12px; }
  .actions { grid-template-columns: 1fr 1fr; }
  .row-btn { grid-template-columns: 1fr auto; }
  .row-btn .rn { grid-column: span 2; }
  .strip { grid-template-columns: repeat(9, minmax(0, 1fr)); }
}
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CIPHER_QUEST_STYLE_CSS_7AC912C01F

# math-practice-kit/assets/games/site/games/cipher-quest/words.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cipher-quest/words.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cipher-quest/words.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CIPHER_QUEST_WORDS_JS_75F3FDAF7D'
// 密碼關用的英文單字（本 skill 自編：國中常見、3～6 個字母、全大寫）。
// 新增單字直接加在陣列裡；攔截鎖只用 3～5 個字母的字（地圖上點太多會擠）。
export const WORDS = [
  'MATH', 'LINE', 'GRAPH', 'SLOPE', 'POINT', 'ANGLE', 'PRIME', 'RATIO', 'EQUAL', 'PLANE',
  'CUBE', 'AREA', 'SOLVE', 'PROOF', 'SHAPE', 'CHORD', 'VALUE', 'AXIS', 'ROOT', 'SUM',
  'MEAN', 'GRID', 'STEP', 'KEY', 'DOOR', 'LOCK', 'CODE', 'GATE', 'STAR', 'MOON',
  'SUN', 'TREE', 'BOOK', 'PEN', 'MAP', 'SHIP', 'GOLD', 'LAMP', 'BELL', 'FISH',
  'BIRD', 'WIND', 'RAIN', 'SNOW', 'LEAF', 'ROSE', 'KITE', 'CAKE', 'MILK', 'BEAR',
  'WOLF', 'LION', 'FROG', 'DUCK', 'FACTOR', 'SQUARE', 'CIRCLE', 'RADIUS', 'NUMBER', 'PUZZLE',
];
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CIPHER_QUEST_WORDS_JS_75F3FDAF7D

# math-practice-kit/assets/games/site/games/cipher-quest/content/index.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cipher-quest/content/index.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cipher-quest/content/index.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CIPHER_QUEST_CONTENT_INDEX_JS_961A2E7DEB'
// 給共用頁面（例如 my-log.html）查誤解代碼的中文名稱：它會載入 games/<代碼>/content/index.js 並呼叫 kindLabel。
// 關卡與代碼的主版本在 ../rooms.js，這裡只轉出去，不要另寫一份。
export { kindLabel, KINDS, ROOMS } from '../rooms.js';
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CIPHER_QUEST_CONTENT_INDEX_JS_961A2E7DEB

# math-practice-kit/assets/games/site/games/coord-plane/app.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/coord-plane/app.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/coord-plane/app.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_COORD_PLANE_APP_JS_E9650E86A1'
// 坐標平面單人範本：學生端（本 skill 自行撰寫，共用 shared/ 的本機紀錄與身分工具）
// 網址參數：?level=<關卡 id>（直接進某一關）、?ns=class（改用班級-座號，預設暱稱）、?debug=1（自動化測試用）
// 操作：先點格點（出現圈圈、不顯示坐標），再按「確定」；選擇題直接點選項。不用拖曳。
import { getBackend, logEvent } from '../../shared/backend.js';
import { parsePlayer, remember, recall, queryParam } from '../../shared/identity.js';
import {
  GAME_ID, RANGE, mulberry32, newSeed, num, pt, samePt, inRange, clipLine, quadrantOf, taskScore,
  fire, lineAttack, won, sunk, slopeLine, lineText, BATTLE,
} from './engine.js';
import { LEVELS, getLevel, DEFAULT_LEVEL, kindLabel } from './content/index.js';

const $ = (s) => document.querySelector(s);
const ns = queryParam('ns') === 'class' ? 'class' : 'demo';
const fixedLevel = getLevel(queryParam('level')) ? queryParam('level') : null;
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

const S = {
  be: null, player: null, levelId: fixedLevel || DEFAULT_LEVEL, level: null,
  seed: 0, task: null, item: '', taskNo: 0, score: 0, results: [], tally: {},
  errors: 0, hints: 0, hintShown: false, done: false, sel: null, picks: [], wrongPts: [], drawLine: null,
  matchEq: null, matched: new Set(), revealQuad: false, feedback: null,
  bs: { mode: 'coord', x: 0, y: 0, m: 1, k: 0, turns: 0, coordErrors: 0 },
};

function toast(msg, ms = 2200) {
  const t = $('#toast');
  t.textContent = msg;
  t.classList.remove('hidden');
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => t.classList.add('hidden'), ms);
}
function show(id) { for (const el of document.querySelectorAll('.screen')) el.classList.toggle('hidden', el.id !== id); }
const log = (kind, payload) => logEvent({ game: GAME_ID, room: null, player: S.player, kind, payload: { v: 1, level: S.levelId, ...payload } });

// ---------- 開始畫面 ----------
function initStart() {
  $('#ns-badge').textContent = ns === 'demo' ? '暱稱' : '班級版';
  $('#id-label').textContent = ns === 'demo' ? '暱稱（1～12 字，不要用真實姓名）' : '班級-座號（例：715-08）';
  $('#player-input').placeholder = ns === 'demo' ? '例：坐標小達人' : '715-08';
  $('#player-input').value = recall(GAME_ID, `player:${ns}`) || '';
  const box = $('#level-picker');
  if (fixedLevel) box.innerHTML = `<p>關卡：<b>${esc(getLevel(fixedLevel).title)}</b></p>`;
  else {
    const best = recall(GAME_ID, 'best') || {};
    box.innerHTML = LEVELS.map((l, i) => `<label class="pick"><input type="radio" name="level" value="${l.id}" ${l.id === S.levelId ? 'checked' : ''}>
      <span><b>${i + 1}. ${esc(l.title)}</b>${best[l.id] != null ? `<br><small class="muted">最佳 ${best[l.id]} 分</small>` : ''}</span></label>`).join('');
    box.addEventListener('change', (e) => { if (e.target.name === 'level') S.levelId = e.target.value; });
  }
  $('#start-form').addEventListener('submit', (e) => { e.preventDefault(); start(); });
  show('screen-start');
}
async function start() {
  const player = parsePlayer($('#player-input').value, ns);
  if (!player) { toast(ns === 'demo' ? '暱稱要 1～12 個字' : '請輸入 班級-座號，例如 715-08'); return; }
  S.player = player;
  remember(GAME_ID, `player:${ns}`, player);
  $('#who').textContent = player;
  S.be = await getBackend();
  $('#mode-badge').classList.toggle('hidden', S.be.mode !== 'local');
  startLevel(S.levelId);
}

// ---------- 關卡與題目 ----------
function startLevel(id) {
  S.levelId = id;
  S.level = getLevel(id);
  S.taskNo = 0; S.score = 0; S.results = []; S.tally = {};
  log('level_start', { ns });
  show('screen-play');
  newTask();
}
function newTask() {
  S.seed = newSeed();
  S.task = S.level.make(mulberry32(S.seed));
  S.item = `${S.level.id}:${S.seed}`;
  Object.assign(S, { errors: 0, hints: 0, hintShown: false, done: false, sel: null, picks: [], wrongPts: [], drawLine: null, matchEq: null, matched: new Set(), revealQuad: false, feedback: null });
  S.bs = { ...S.bs, mode: 'coord', x: 0, y: 0, turns: 0, coordErrors: 0 };
  render();
}
const setFeedback = (type, html) => { S.feedback = { type, html }; };
const errHtml = (r) => `<span class="tag">${esc(kindLabel(r.err))}</span>${esc(r.msg)}`;

// 記一次作答（my-log.html 依 payload.ok／err／item／step 統計）
function record(r, item, answer) {
  log('answer', { item, step: S.level.id, ok: r.ok, err: r.ok ? null : r.err, errLabel: r.ok ? null : kindLabel(r.err), answer });
  if (!r.ok) { S.errors++; S.tally[r.err] = (S.tally[r.err] || 0) + 1; }
}

// ---------- 操作（畫面點擊與 debug 掛勾走同一條路） ----------
function pickPoint(p) {
  if (S.done || !inRange(p)) return;
  const type = S.level.type;
  if (type === 'choice') return;
  if (type === 'match') {
    const j = S.task.points.findIndex((q) => samePt(q, p));
    if (j < 0) { toast('請點圖上的 A、B、C'); return; }
    S.sel = j;
  } else S.sel = { x: p.x, y: p.y };
  render();
}
function choose(i) {
  if (S.done) return;
  if (S.level.type === 'match') {
    if (S.matched.has(i)) return;
    S.matchEq = S.matchEq === i ? null : i;
    render();
    return;
  }
  const t = S.task;
  const o = t.options[i];
  if (!o || o.disabled) return;
  const r = S.level.check(t, i);
  record(r, S.item, o.text);
  if (r.ok) { o.correct = true; if (t.revealPoint) S.revealQuad = true; finishTask(r.msg); return; }
  o.disabled = true;
  setFeedback('err', errHtml(r));
  render();
}
function confirm() {
  if (S.done) return;
  const type = S.level.type, t = S.task;
  if (type === 'choice') { toast('直接點選一個答案'); return; }
  if (type === 'battle') return battleConfirm();
  if (type === 'match') {
    if (S.matchEq == null || S.sel == null) { toast('先點一個方程式，再點它的解'); return; }
    const r = S.level.check(t, { eq: S.matchEq, point: S.sel });
    record(r, `${S.item}:eq${S.matchEq + 1}`, `${t.points[S.sel].label}${pt(t.points[S.sel])}`);
    if (r.ok) {
      S.matched.add(S.matchEq);
      S.matchEq = null; S.sel = null;
      if (S.matched.size === t.eqs.length) { finishTask('三組都配好了！'); return; }
      setFeedback('ok', esc(r.msg));
    } else setFeedback('err', errHtml(r));
    render();
    return;
  }
  if (!S.sel) { toast('先在坐標平面上點一個格點'); return; }
  const p = S.sel;
  if (type === 'twopoint' && S.picks.some((q) => samePt(q, p))) { toast('兩個點要不一樣'); return; }
  const r = S.level.check(t, p);
  record(r, type === 'twopoint' ? `${S.item}:p${S.picks.length + 1}` : S.item, pt(p));
  if (!r.ok) {
    S.wrongPts.push(p);
    setFeedback('err', errHtml(r));
    // 錯兩次自動附上提示（不扣分），但保留這次的錯誤說明
    if (S.errors >= 2 && !S.hintShown) {
      S.hintShown = true;
      S.feedback.html += `<br>提示：${esc(S.level.hint)}`;
      log('hint', { item: S.item, cost: false });
    }
    render();
    return;
  }
  if (type === 'twopoint') {
    S.picks.push(p);
    S.sel = null;
    if (S.picks.length < 2) { setFeedback('ok', `${esc(r.msg)} 再點一個不同的點。`); render(); return; }
    S.drawLine = t.line;
    finishTask(`${r.msg} 兩點連起來，就是 ${lineText(t.line, t.axis ? 'slope' : 'std')} 的圖形。`);
    return;
  }
  finishTask(r.msg);
}
function showHint(cost = true) {
  if (S.done) return;
  if (cost) S.hints++;
  S.hintShown = true;
  setFeedback('info', `提示：${esc(S.level.hint)}${S.task.show?.linesOnHint ? '（已把兩條線畫出來）' : ''}`);
  log('hint', { item: S.item, cost });
  render();
}
function finishTask(msg) {
  S.done = true;
  const sc = S.level.type === 'battle'
    ? Math.max(10, 100 - 4 * Math.max(0, S.bs.turns - BATTLE.ships.reduce((a, b) => a + b, 0)))
    : taskScore({ errors: S.errors, hints: S.hints });
  S.score += sc;
  S.results.push({ errors: S.errors, hints: S.hints, score: sc });
  log('task_done', { item: S.item, errors: S.errors, hints: S.hints, score: sc });
  setFeedback('ok', `${esc(msg)}　+${sc} 分`);
  render();
}
function next() {
  S.taskNo++;
  if (S.taskNo < S.level.tasks) newTask();
  else showResult();
}

// ---------- 軍艦棋 ----------
function battleConfirm() {
  const b = S.task.battle;
  if (S.bs.mode === 'eq') {
    if (b.eqLeft <= 0) { toast('方程式攻擊用完了'); return; }
    const res = lineAttack(b, S.bs.m, S.bs.k);
    S.bs.turns++;
    log('eq_attack', { item: S.item, m: S.bs.m, k: S.bs.k, cells: res.cells, hits: res.hits });
    S.drawLine = slopeLine(S.bs.m, S.bs.k);
    if (res.win) { finishTask(`方程式攻擊命中 ${res.hits} 格，全部擊沉！`); return; }
    setFeedback(res.hits ? 'ok' : 'info', `${lineText(slopeLine(S.bs.m, S.bs.k))} 經過 ${res.cells} 個格點，命中 ${res.hits} 格${res.sunkNow ? '，擊沉一艘！' : '。'}`);
    if (b.eqLeft <= 0) S.bs.mode = 'coord';
    render();
    return;
  }
  if (!S.sel) { toast('先在盤面點想打的格子'); return; }
  const entered = { x: S.bs.x, y: S.bs.y };
  const r = S.level.check(S.task, { intended: S.sel, entered });
  S.bs.turns++;
  record(r, `${S.item}:t${S.bs.turns}`, pt(entered));
  if (!r.ok) { S.bs.coordErrors++; setFeedback('err', errHtml(r)); render(); return; }
  const f = fire(b, entered);
  S.drawLine = null;
  if (f.win) { finishTask(`${pt(entered)} 命中！三艘船全部擊沉，用了 ${S.bs.turns} 回合。`); return; }
  setFeedback(f.hit ? 'ok' : 'info', f.already ? `${pt(entered)} 已經打過了。` : f.hit ? `${pt(entered)} 命中${f.sunkNow ? '，擊沉一艘！' : '！'}` : `${pt(entered)} 沒打中。`);
  S.sel = null;
  render();
}
function step(field, d) {
  const bs = S.bs;
  if (field === 'x' || field === 'y') bs[field] = Math.max(-RANGE, Math.min(RANGE, bs[field] + d));
  if (field === 'k') bs.k = Math.max(-RANGE, Math.min(RANGE, bs.k + d));
  if (field === 'm') { let m = bs.m + d; if (m === 0) m += d; bs.m = Math.max(-3, Math.min(3, m)); }
  render();
}
function setBattleInput(o) { Object.assign(S.bs, o); render(); }
function setMode(mode) { if (mode === 'eq' && S.task.battle.eqLeft <= 0) { toast('方程式攻擊用完了'); return; } S.bs.mode = mode; render(); }

// ---------- 結算 ----------
function showResult() {
  const max = S.level.type === 'battle' ? 100 : S.level.tasks * 10;
  const best = recall(GAME_ID, 'best') || {};
  best[S.level.id] = Math.max(best[S.level.id] || 0, S.score);
  remember(GAME_ID, 'best', best);
  log('level_done', { score: S.score, max, tally: S.tally });
  const errs = Object.entries(S.tally).sort((a, b) => b[1] - a[1]);
  $('#res-title').textContent = `${S.level.title}：完成！`;
  $('#res-body').innerHTML = `
    <p class="big-score"><b>${S.score}</b> / ${max} 分　<span class="muted">最佳 ${best[S.level.id]} 分</span></p>
    ${errs.length ? `<div class="errs"><b>這一關最常卡住的地方</b><ul>${errs.map(([k, n]) => `<li>${esc(kindLabel(k))}（${n} 次）</li>`).join('')}</ul></div>` : '<p>全部一次就對，太厲害了！</p>'}
    <ol class="res-list">${S.results.map((r, i) => `<li>第 ${i + 1} 題 +${r.score} 分${r.errors ? `（錯 ${r.errors} 次）` : ''}${r.hints ? `（提示 ${r.hints} 次）` : ''}</li>`).join('')}</ol>
    <p class="muted">所有遊戲的誤解統計與匯出，在網站根目錄的「我的誤解紀錄」頁面。</p>`;
  show('screen-result');
}

// ---------- 繪圖 ----------
const U = 40, W = (2 * RANGE + 2) * U;
const X = (x) => (x + RANGE + 1) * U, Y = (y) => (RANGE + 1 - y) * U;
function lineSvg(L, cls, label) {
  const seg = clipLine(L);
  if (!seg) return '';
  const [p, q] = seg;
  const lab = label ? `<text class="line-label ${cls}" x="${Math.min(X(q.x), W - 70)}" y="${Math.max(Y(q.y) + (Y(q.y) < 30 ? 18 : -6), 16)}">${esc(label)}</text>` : '';
  return `<line class="line ${cls}" x1="${X(p.x)}" y1="${Y(p.y)}" x2="${X(q.x)}" y2="${Y(q.y)}"/>${lab}`;
}
function planeSvg() {
  const t = S.task, R = RANGE, lo = -R - 0.5, hi = R + 0.5;
  let s = '';
  if (S.revealQuad && t.target) {
    const q = quadrantOf(t.target);
    const box = { I: [0, hi, 0, hi], II: [lo, 0, 0, hi], III: [lo, 0, lo, 0], IV: [0, hi, lo, 0] }[q];
    if (box) s += `<rect class="quad" x="${X(box[0])}" y="${Y(box[3])}" width="${X(box[1]) - X(box[0])}" height="${Y(box[2]) - Y(box[3])}"/>`;
  }
  for (let i = -R; i <= R; i++) {
    s += `<line class="${i === 0 ? 'axis' : 'grid'}" x1="${X(i)}" y1="${Y(hi)}" x2="${X(i)}" y2="${Y(lo)}"/>`;
    s += `<line class="${i === 0 ? 'axis' : 'grid'}" x1="${X(lo)}" y1="${Y(i)}" x2="${X(hi)}" y2="${Y(i)}"/>`;
    if (i !== 0) {
      s += `<text class="tick" x="${X(i)}" y="${Y(0) + 16}" text-anchor="middle">${num(i)}</text>`;
      s += `<text class="tick" x="${X(0) - 6}" y="${Y(i) + 5}" text-anchor="end">${num(i)}</text>`;
    }
  }
  s += `<text class="tick" x="${X(0) - 6}" y="${Y(0) + 16}" text-anchor="end">O</text>`;
  s += `<text class="axis-name" x="${X(hi) + 4}" y="${Y(0) - 6}">x</text><text class="axis-name" x="${X(0) + 8}" y="${Y(hi) + 4}">y</text>`;
  const lines = t.show?.lines || [];
  if (!t.show?.linesOnHint || S.hintShown || S.done) lines.forEach((l, i) => { s += lineSvg(l.line, i ? 'second' : '', l.label); });
  if (S.drawLine) s += lineSvg(S.drawLine, S.level.type === 'battle' ? 'preview' : '', '');
  if (S.level.type === 'battle' && S.bs.mode === 'eq' && !S.done) s += lineSvg(slopeLine(S.bs.m, S.bs.k), 'preview', '');
  if (S.level.type === 'battle') {
    const b = t.battle;
    for (const ship of b.ships) if (sunk(b, ship) || S.done) {
      const xs = ship.cells.map((c) => X(c.x)), ys = ship.cells.map((c) => Y(c.y));
      s += `<rect class="ship ${sunk(b, ship) ? 'sunk' : ''}" x="${Math.min(...xs) - 14}" y="${Math.min(...ys) - 14}" width="${Math.max(...xs) - Math.min(...xs) + 28}" height="${Math.max(...ys) - Math.min(...ys) + 28}" rx="12"/>`;
    }
    for (const sh of b.shots) s += sh.hit ? `<circle class="hit" cx="${X(sh.x)}" cy="${Y(sh.y)}" r="9"/>` : `<circle class="miss" cx="${X(sh.x)}" cy="${Y(sh.y)}" r="5"/>`;
  }
  for (const p of t.show?.points || []) {
    s += `<circle class="pt" cx="${X(p.x)}" cy="${Y(p.y)}" r="7"/>`;
    if (p.label) s += `<text class="pt-label" x="${X(p.x) + 9}" y="${Y(p.y) - 9}">${esc(p.label)}</text>`;
  }
  if (S.revealQuad && t.target) s += `<circle class="pt" cx="${X(t.target.x)}" cy="${Y(t.target.y)}" r="7"/>`;
  for (const p of S.wrongPts) s += `<path class="pick-bad" d="M${X(p.x) - 7} ${Y(p.y) - 7}L${X(p.x) + 7} ${Y(p.y) + 7}M${X(p.x) + 7} ${Y(p.y) - 7}L${X(p.x) - 7} ${Y(p.y) + 7}"/>`;
  for (const p of S.picks) s += `<circle class="pick-ok" cx="${X(p.x)}" cy="${Y(p.y)}" r="8"/>`;
  if (S.done && (S.level.type === 'point') && S.task.target) s += `<circle class="pick-ok" cx="${X(S.task.target.x)}" cy="${Y(S.task.target.y)}" r="8"/>`;
  const sel = S.level.type === 'match' ? (S.sel != null ? S.task.points[S.sel] : null) : S.sel;
  if (sel && !S.done) s += `<circle class="sel" cx="${X(sel.x)}" cy="${Y(sel.y)}" r="15"/>`;
  return s;
}

function render() {
  const t = S.task, type = S.level.type;
  $('#st-level').textContent = S.level.title;
  $('#st-score').textContent = S.score;
  $('#st-task').textContent = `${S.taskNo + 1}/${S.level.tasks}`;
  $('#prompt').textContent = t.prompt;
  $('#plane').innerHTML = planeSvg();
  const ch = $('#choices');
  if (type === 'choice') ch.innerHTML = t.options.map((o, i) => `<button type="button" class="choice ${o.correct ? 'correct' : ''} ${o.disabled ? 'wrong' : ''}" data-i="${i}" ${o.disabled || S.done ? 'disabled' : ''}>${esc(o.text)}</button>`).join('');
  else if (type === 'match') ch.innerHTML = t.eqs.map((L, i) => `<button type="button" class="choice ${S.matched.has(i) ? 'done' : ''} ${S.matchEq === i ? 'sel' : ''}" data-i="${i}" ${S.matched.has(i) || S.done ? 'disabled' : ''}>${esc(lineText(L))}${S.matched.has(i) ? `　✓ ${esc(t.points.find((p) => p.eq === i).label)}` : ''}</button>`).join('');
  else ch.innerHTML = '';
  const bsOn = type === 'battle';
  $('#bs-panel').classList.toggle('hidden', !bsOn);
  if (bsOn) {
    const b = t.battle;
    $('#bs-mode-coord').classList.toggle('on', S.bs.mode === 'coord');
    $('#bs-mode-eq').classList.toggle('on', S.bs.mode === 'eq');
    $('#bs-mode-eq').disabled = b.eqLeft <= 0;
    $('#bs-eq-left').textContent = b.eqLeft;
    $('#bs-coord').classList.toggle('hidden', S.bs.mode !== 'coord');
    $('#bs-eq').classList.toggle('hidden', S.bs.mode !== 'eq');
    $('#bs-x').textContent = num(S.bs.x); $('#bs-y').textContent = num(S.bs.y);
    $('#bs-m').textContent = num(S.bs.m); $('#bs-k').textContent = num(S.bs.k);
    $('#bs-eq-text').textContent = lineText(slopeLine(S.bs.m, S.bs.k));
    $('#bs-turns').textContent = S.bs.turns;
    $('#bs-hits').textContent = b.shots.filter((x) => x.hit).length;
  }
  const fb = $('#feedback');
  fb.className = 'feedback' + (S.feedback ? ' ' + S.feedback.type : ' hidden');
  fb.innerHTML = S.feedback?.html || '';
  $('#confirm-btn').classList.toggle('hidden', S.done || type === 'choice');
  $('#confirm-btn').textContent = bsOn ? (S.bs.mode === 'eq' ? '方程式攻擊' : '開火') : '確定';
  $('#hint-btn').disabled = S.done;
  const nx = $('#next-btn');
  nx.classList.toggle('hidden', !S.done);
  nx.textContent = S.taskNo + 1 < S.level.tasks ? '下一題' : '看結果';
}

// ---------- 綁定 ----------
$('#plane').addEventListener('click', (e) => {
  const r = $('#plane').getBoundingClientRect();
  const ux = ((e.clientX - r.left) / r.width) * W / U, uy = ((e.clientY - r.top) / r.height) * W / U;
  pickPoint({ x: Math.round(ux - RANGE - 1), y: Math.round(RANGE + 1 - uy) });
});
$('#choices').addEventListener('click', (e) => { const b = e.target.closest('[data-i]'); if (b) choose(Number(b.dataset.i)); });
$('#confirm-btn').addEventListener('click', confirm);
$('#hint-btn').addEventListener('click', () => showHint(true));
$('#next-btn').addEventListener('click', next);
$('#bs-panel').addEventListener('click', (e) => { const b = e.target.closest('[data-step]'); if (!b) return; const [f, d] = b.dataset.step.split(':'); step(f, Number(d)); });
$('#bs-mode-coord').addEventListener('click', () => setMode('coord'));
$('#bs-mode-eq').addEventListener('click', () => setMode('eq'));
$('#again-btn').addEventListener('click', () => startLevel(S.levelId));
$('#menu-btn').addEventListener('click', () => { const u = new URL(location.href); u.searchParams.delete('level'); location.href = u.pathname + u.search; });

// ?debug=1：把狀態與操作掛到 window.__coordPlane（和畫面點擊走同一段程式），供瀏覽器自動化測試
if (queryParam('debug') === '1') window.__coordPlane = { S, LEVELS, startLevel, pickPoint, choose, confirm, showHint, next, setBattleInput, setMode };
initStart();
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_COORD_PLANE_APP_JS_E9650E86A1

# math-practice-kit/assets/games/site/games/coord-plane/engine.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/coord-plane/engine.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/coord-plane/engine.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_COORD_PLANE_ENGINE_JS_66D3171247'
// 坐標平面單人範本：純邏輯（沒有 DOM，可用 node:test 測試）
// 本 skill 自行撰寫；關卡安排的想法參考了公開的七年級坐標遊戲與座標軍艦棋設計卡（math-game-templates T4，MIT），程式與文字為重寫。
//
// 直線一律用 {a, b, c} 表示 a·x + b·y = c（整數係數）：y = mx + k → {a: -m, b: 1, c: k}；x = h → {a: 1, b: 0, c: h}。

export const GAME_ID = 'coord-plane';
export const RANGE = 5;               // 盤面 x、y 都在 −RANGE～RANGE

// ---------- 亂數 ----------
export function mulberry32(seed) {
  let a = seed >>> 0;
  return function rng() {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export const newSeed = () => (Math.random() * 2 ** 32) >>> 0;
export const randInt = (rng, lo, hi) => lo + Math.floor(rng() * (hi - lo + 1));
export const pick = (rng, arr) => arr[Math.floor(rng() * arr.length)];
export function shuffle(arr, rng = Math.random) {
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}
export const nonzero = (rng, lo, hi) => { for (;;) { const v = randInt(rng, lo, hi); if (v !== 0) return v; } };

// ---------- 點與文字 ----------
export const num = (n) => (n < 0 ? `−${-n}` : String(n));
export const pt = (p) => `(${num(p.x)}, ${num(p.y)})`;
export const samePt = (p, q) => !!p && !!q && p.x === q.x && p.y === q.y;
export const inRange = (p, R = RANGE) => Math.abs(p.x) <= R && Math.abs(p.y) <= R;
export function lattice(R = RANGE) {
  const out = [];
  for (let y = R; y >= -R; y--) for (let x = -R; x <= R; x++) out.push({ x, y });
  return out;
}

// 點錯位置時的診斷：x、y 對調、單一正負號錯、兩個正負號都錯；都不是就回傳 fallback
export function diagnosePoint(target, p, fallback = 'misplot') {
  if (samePt(target, p)) return null;
  if (target.x !== target.y && p.x === target.y && p.y === target.x) return 'xy_swap';
  if (target.x !== 0 && p.x === -target.x && p.y === target.y) return 'x_sign';
  if (target.y !== 0 && p.x === target.x && p.y === -target.y) return 'y_sign';
  if (target.x !== 0 && target.y !== 0 && p.x === -target.x && p.y === -target.y) return 'both_sign';
  return fallback;
}

// ---------- 象限 ----------
// 回傳 'I'、'II'、'III'、'IV'、'x-axis'、'y-axis'、'origin'
export function quadrantOf(p) {
  if (p.x === 0 && p.y === 0) return 'origin';
  if (p.y === 0) return 'x-axis';
  if (p.x === 0) return 'y-axis';
  if (p.x > 0) return p.y > 0 ? 'I' : 'IV';
  return p.y > 0 ? 'II' : 'III';
}
const QSIGN = { I: [1, 1], II: [-1, 1], III: [-1, -1], IV: [1, -1] };
export function diagnoseQuadrant(correct, picked) {
  if (correct === picked) return null;
  const axis = (q) => q === 'x-axis' || q === 'y-axis' || q === 'origin';
  if (axis(correct) || axis(picked)) {
    if (axis(correct) && axis(picked)) return 'axis_swap';
    return 'axis_point';
  }
  if ((correct === 'II' && picked === 'IV') || (correct === 'IV' && picked === 'II')) return 'quadrant_order';
  const [cx, cy] = QSIGN[correct], [px, py] = QSIGN[picked];
  if (cx !== px && cy === py) return 'x_sign';
  if (cx === px && cy !== py) return 'y_sign';
  return 'both_sign';
}

// ---------- 直線 ----------
export const onLine = (L, p) => L.a * p.x + L.b * p.y === L.c;
export const slopeLine = (m, k) => ({ a: -m, b: 1, c: k });
export const vline = (h) => ({ a: 1, b: 0, c: h });
export const hline = (h) => ({ a: 0, b: 1, c: h });
export const latticeOn = (L, R = RANGE) => lattice(R).filter((p) => onLine(L, p));
export const sameLine = (L, M) => L.a * M.b === L.b * M.a && L.a * M.c === L.c * M.a && L.b * M.c === L.c * M.b;

// 方程式文字。form：'slope'（y = mx + k）、'std'（ax + by = c）；水平、鉛垂線自動寫成 y = h、x = h
export function lineText(L, form = 'slope') {
  if (L.b === 0) return `x = ${num(L.c / L.a)}`;
  if (L.a === 0) return `y = ${num(L.c / L.b)}`;
  const term = (c, v, first) => {
    const s = c < 0 ? (first ? '−' : ' − ') : first ? '' : ' + ';
    const a = Math.abs(c);
    return s + (a === 1 ? '' : a) + v;
  };
  if (form === 'slope' && L.b === 1) {
    const m = -L.a, k = L.c;
    return `y = ${term(m, 'x', true)}${k === 0 ? '' : k < 0 ? ` − ${-k}` : ` + ${k}`}`;
  }
  return `${term(L.a, 'x', true)}${term(L.b, 'y', false)} = ${num(L.c)}`;
}
// 把直線裁到盤面範圍內（多留半格），回傳兩個端點，畫圖用
export function clipLine(L, R = RANGE + 0.5) {
  const pts = [];
  const add = (x, y) => { if (Math.abs(x) <= R + 1e-9 && Math.abs(y) <= R + 1e-9 && !pts.some((q) => Math.abs(q.x - x) < 1e-9 && Math.abs(q.y - y) < 1e-9)) pts.push({ x, y }); };
  if (L.b !== 0) { add(-R, (L.c + L.a * R) / L.b); add(R, (L.c - L.a * R) / L.b); }
  if (L.a !== 0) { add((L.c + L.b * R) / L.a, -R); add((L.c - L.b * R) / L.a, R); }
  return pts.length >= 2 ? [pts[0], pts[pts.length - 1]] : null;
}

// ---------- 計分 ----------
// 每題 10 分；錯一次扣 3、用提示扣 2；答對時最低 4 分
export const SCORING = { base: 10, error: 3, hint: 2, min: 4 };
export const taskScore = ({ errors = 0, hints = 0 } = {}, S = SCORING) => Math.max(S.min, S.base - errors * S.error - hints * S.hint);

// ---------- 單人座標軍艦棋 ----------
// 電腦把船放在格點上（水平或鉛垂、不重疊）；學生先點想打的格子，再輸入它的坐標，輸入對了才開火。
// 方程式攻擊：輸入 y = mx + k（m ≠ 0，不能是水平或鉛垂線），整條線上的格點一次打完；每局限用 3 次。
export const BATTLE = { ships: [3, 2, 2], eqAttacks: 3 };
export function placeShips(rng, lengths = BATTLE.ships, R = RANGE) {
  for (let tries = 0; tries < 1000; tries++) {
    const used = new Set();
    const ships = [];
    let ok = true;
    for (const len of lengths) {
      let placed = false;
      for (let k = 0; k < 200 && !placed; k++) {
        const horiz = rng() < 0.5;
        const x0 = randInt(rng, -R, horiz ? R - len + 1 : R), y0 = randInt(rng, horiz ? -R : -R + len - 1, R);
        const cells = Array.from({ length: len }, (_, i) => (horiz ? { x: x0 + i, y: y0 } : { x: x0, y: y0 - i }));
        if (cells.every((c) => inRange(c, R) && !used.has(`${c.x},${c.y}`))) {
          cells.forEach((c) => used.add(`${c.x},${c.y}`));
          ships.push({ len, cells });
          placed = true;
        }
      }
      if (!placed) { ok = false; break; }
    }
    if (ok) return ships;
  }
  throw new Error('placeShips：放不下');
}
export const newBattle = (rng) => ({ ships: placeShips(rng), shots: [], eqLeft: BATTLE.eqAttacks });
const key = (p) => `${p.x},${p.y}`;
export const isHit = (b, p) => b.ships.some((s) => s.cells.some((c) => samePt(c, p)));
export const shotAt = (b, p) => b.shots.find((s) => samePt(s, p));
export const sunk = (b, ship) => ship.cells.every((c) => shotAt(b, c));
export const won = (b) => b.ships.every((s) => sunk(b, s));
// 對一個格點開火；回傳 {hit, already, sunkNow, win}
export function fire(b, p) {
  if (shotAt(b, p)) return { hit: isHit(b, p), already: true, sunkNow: false, win: won(b) };
  const before = b.ships.filter((s) => sunk(b, s)).length;
  const hit = isHit(b, p);
  b.shots.push({ x: p.x, y: p.y, hit });
  const after = b.ships.filter((s) => sunk(b, s)).length;
  return { hit, already: false, sunkNow: after > before, win: won(b) };
}
// 方程式攻擊：線上每個還沒打過的格點都開火
export function lineAttack(b, m, k) {
  if (!Number.isInteger(m) || m === 0 || b.eqLeft <= 0) return null;
  b.eqLeft--;
  const cells = latticeOn(slopeLine(m, k));
  let hits = 0, sunkNow = 0;
  for (const c of cells) { const r = fire(b, c); if (!r.already && r.hit) hits++; if (r.sunkNow) sunkNow++; }
  return { cells: cells.length, hits, sunkNow, win: won(b) };
}
// 瞄準的格子和輸入的坐標不同時，診斷是哪一種讀錯
export const diagnoseCoord = (intended, entered) => diagnosePoint(intended, entered, 'coord_mismatch');
export const battleKey = key;
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_COORD_PLANE_ENGINE_JS_66D3171247

# math-practice-kit/assets/games/site/games/coord-plane/index.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/coord-plane/index.html")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/coord-plane/index.html" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_COORD_PLANE_INDEX_HTML_2010901B57'
<!doctype html>
<html lang="zh-Hant">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>坐標平面</title>
  <meta name="description" content="在坐標平面上直接點選：描點、讀坐標、象限、方程式的解、畫直線、交點、看圖猜方程式，還有單人座標軍艦棋。答錯會說出是哪一種誤解。">
  <link rel="stylesheet" href="../../shared/base.css">
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <header class="statusbar" aria-live="polite">
    <span class="brand">坐標平面</span>
    <span class="chip">關卡 <b id="st-level">—</b></span>
    <span class="chip">分數 <b id="st-score">0</b></span>
    <span class="chip">題目 <b id="st-task">—</b></span>
    <span class="chip who" id="who"></span>
    <span class="mode-badge hidden" id="mode-badge" title="資料只存在這台裝置的瀏覽器">本機模式</span>
  </header>

  <main class="wrap">
    <section id="screen-start" class="screen panel narrow">
      <h1>坐標平面 <span class="mode-badge" id="ns-badge"></span></h1>
      <p class="muted">在坐標平面上點一點、選一選。先點格點（會出現圈圈），確認沒點錯再按「確定」。</p>
      <form id="start-form">
        <label for="player-input" id="id-label">暱稱</label>
        <div class="row"><input id="player-input" autocomplete="off" maxlength="12" required></div>
        <div id="level-picker" class="picker"></div>
        <button class="primary" id="start-btn" type="submit">開始</button>
      </form>
    </section>

    <section id="screen-play" class="screen hidden">
      <div class="work">
        <div class="panel col-plane">
          <div class="prompt" id="prompt"></div>
          <svg id="plane" viewBox="0 0 480 480" role="img" aria-label="坐標平面"></svg>
        </div>
        <div class="panel col-side">
          <div class="choices" id="choices"></div>
          <div class="bs hidden" id="bs-panel">
            <div class="seg-row">
              <button type="button" class="seg on" id="bs-mode-coord">坐標攻擊</button>
              <button type="button" class="seg" id="bs-mode-eq">方程式攻擊（剩 <b id="bs-eq-left">3</b>）</button>
            </div>
            <div id="bs-coord">
              <p class="muted small">先在盤面點想打的格子，再輸入那一格的坐標：</p>
              <div class="stepper"><span>x</span><button type="button" data-step="x:-1" aria-label="x 減 1">−</button><b id="bs-x">0</b><button type="button" data-step="x:1" aria-label="x 加 1">＋</button></div>
              <div class="stepper"><span>y</span><button type="button" data-step="y:-1" aria-label="y 減 1">−</button><b id="bs-y">0</b><button type="button" data-step="y:1" aria-label="y 加 1">＋</button></div>
            </div>
            <div id="bs-eq" class="hidden">
              <p class="muted small">y = mx + k（m 不能是 0）：整條線上的格點一次全打。</p>
              <div class="stepper"><span>m</span><button type="button" data-step="m:-1" aria-label="m 減 1">−</button><b id="bs-m">1</b><button type="button" data-step="m:1" aria-label="m 加 1">＋</button></div>
              <div class="stepper"><span>k</span><button type="button" data-step="k:-1" aria-label="k 減 1">−</button><b id="bs-k">0</b><button type="button" data-step="k:1" aria-label="k 加 1">＋</button></div>
              <p class="eq-text" id="bs-eq-text"></p>
            </div>
            <p class="muted small">已用 <b id="bs-turns">0</b> 回合、命中 <b id="bs-hits">0</b> 格</p>
          </div>
          <div class="feedback hidden" id="feedback" role="status"></div>
          <div class="actions">
            <button type="button" id="hint-btn">提示</button>
            <button type="button" class="primary" id="confirm-btn">確定</button>
            <button type="button" class="primary hidden" id="next-btn">下一題</button>
          </div>
        </div>
      </div>
    </section>

    <section id="screen-result" class="screen panel narrow hidden">
      <h2 id="res-title"></h2>
      <div id="res-body"></div>
      <div class="row end">
        <button type="button" id="menu-btn">選別的關卡</button>
        <button type="button" class="primary" id="again-btn">再玩這一關</button>
      </div>
    </section>
  </main>

  <div class="toast hidden" id="toast" role="alert"></div>
  <script type="module" src="app.js"></script>
</body>
</html>
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_COORD_PLANE_INDEX_HTML_2010901B57

# math-practice-kit/assets/games/site/games/coord-plane/style.css
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/coord-plane/style.css")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/coord-plane/style.css" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_COORD_PLANE_STYLE_CSS_CC2BCEBADE'
/* 坐標平面：手機優先；色彩用 base.css 的 token（含深色模式） */
.statusbar { position: sticky; top: 0; z-index: 20; display: flex; flex-wrap: wrap; gap: 6px 8px; align-items: center; padding: 6px 16px; background: var(--panel); border-bottom: 1px solid var(--line); box-shadow: var(--shadow); }
.statusbar .brand { font-weight: 700; margin-right: 4px; }
.chip { display: inline-flex; align-items: center; gap: 4px; padding: 2px 12px; border-radius: 999px; background: var(--bg); font-size: 15px; }
.chip b { font-size: 17px; }
.chip.who:empty { display: none; }
.narrow { max-width: 600px; margin: 24px auto; }
h1 { font-size: 26px; margin: 0 0 8px; }
h2 { font-size: 22px; margin: 0 0 12px; }
.small { font-size: 14px; }
#start-form { display: grid; gap: 12px; }
#start-form #player-input { width: 100%; }
.picker { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 8px; }
.pick { display: flex; gap: 10px; align-items: center; min-height: 56px; padding: 8px 12px; border: 1px solid var(--line); border-radius: 12px; cursor: pointer; }
.pick input { min-height: 24px; width: 24px; height: 24px; flex: none; }
.row.end { justify-content: flex-end; margin-top: 12px; }

.work { display: grid; gap: 12px; }
@media (min-width: 900px) { .work { grid-template-columns: minmax(0, 1.2fr) minmax(300px, 1fr); align-items: start; } .col-side { position: sticky; top: 64px; } }
.col-plane { padding: 10px; }
.prompt { font-size: 20px; font-weight: 600; margin: 2px 4px 8px; }
#plane { display: block; width: 100%; max-width: 560px; margin: 0 auto; touch-action: manipulation; user-select: none; -webkit-user-select: none; cursor: crosshair; }
#plane .grid { stroke: var(--line); stroke-width: 1; }
#plane .axis { stroke: var(--ink); stroke-width: 2; }
#plane .tick { fill: var(--muted); font-size: 13px; font-family: var(--font); }
#plane .axis-name { fill: var(--ink); font-size: 16px; font-style: italic; font-family: var(--font); }
#plane .quad { fill: var(--ok-soft); opacity: .8; }
#plane .line { stroke: var(--blue); stroke-width: 3; fill: none; }
#plane .line.second { stroke: var(--warn); }
#plane .line.preview { stroke: var(--accent); stroke-dasharray: 8 6; }
#plane .line-label { fill: var(--blue); font-size: 14px; font-family: var(--font); }
#plane .line-label.second { fill: var(--warn); }
#plane .pt { fill: var(--blue); }
#plane .pt-label { fill: var(--ink); font-size: 16px; font-weight: 700; font-family: var(--font); }
#plane .pick-ok { fill: var(--ok); }
#plane .pick-bad { stroke: var(--red); stroke-width: 3; }
#plane .sel { fill: none; stroke: var(--accent); stroke-width: 4; }
#plane .hit { fill: var(--red); }
#plane .miss { fill: var(--muted); }
#plane .ship { fill: none; stroke: var(--red); stroke-width: 2; stroke-dasharray: 4 3; }
#plane .ship.sunk { stroke-dasharray: none; }

.choices { display: grid; gap: 8px; }
.choices:empty { display: none; }
.choice { text-align: left; font-size: 19px; }
.choice.correct { border-color: var(--ok); background: var(--ok-soft); color: var(--ok); }
.choice.wrong { border-color: var(--red); background: var(--red-soft); color: var(--red); }
.choice.sel { border-color: var(--accent); background: var(--blue-soft); }
.choice.done { border-color: var(--ok); color: var(--ok); }
.feedback { margin-top: 10px; padding: 10px 14px; border-radius: 12px; font-size: 17px; }
.feedback.ok { background: var(--ok-soft); color: var(--ok); }
.feedback.err { background: var(--red-soft); color: var(--red); }
.feedback.info { background: var(--warn-soft); color: var(--warn); }
.feedback .tag { display: inline-block; font-size: 13px; padding: 1px 8px; border-radius: 999px; background: var(--panel); margin-right: 6px; }
.actions { display: grid; grid-template-columns: 1fr 1.6fr; gap: 8px; margin-top: 10px; }
.actions button { min-height: 56px; }

.bs { display: grid; gap: 8px; }
.seg-row { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
.seg { font-size: 15px; padding: 8px 6px; }
.seg.on { border-color: var(--accent); background: var(--blue-soft); }
.stepper { display: grid; grid-template-columns: 32px 56px 1fr 56px; align-items: center; gap: 8px; }
.stepper span { font-style: italic; font-size: 20px; text-align: center; }
.stepper b { text-align: center; font-size: 24px; font-variant-numeric: tabular-nums; }
.eq-text { font-size: 20px; text-align: center; margin: 4px 0; }

.res-list { padding-left: 22px; }
.res-list li { margin-bottom: 6px; }
.errs { margin: 12px 0; padding: 10px 14px; border-radius: 12px; background: var(--warn-soft); color: var(--warn); }
.errs ul { margin: 4px 0 0; padding-left: 20px; }
@media (max-width: 520px) { .prompt { font-size: 18px; } .chip { font-size: 13px; padding: 2px 8px; } }
.big-score { font-size: 18px; } .big-score b { font-size: 34px; }
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_COORD_PLANE_STYLE_CSS_CC2BCEBADE

# math-practice-kit/assets/games/site/games/coord-plane/content/index.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/coord-plane/content/index.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/coord-plane/content/index.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_COORD_PLANE_CONTENT_INDEX_JS_8662234232'
// 坐標平面的關卡清單與誤解代碼（本 skill 自行撰寫）。
// 每一關：{ id, title, intro, hint, type, tasks, make(rng), check(task, answer), solve(task), wrong(task) }
//   type：'point' 點一個格點；'twopoint' 點兩個格點（逐點驗）；'choice' 選一個選項；'match' 方程式配點；'battle' 軍艦棋
//   check 回傳 { ok, err, msg }；wrong(task) 回傳畫面上做得到、會觸發各種誤解的答案（測試與瀏覽器檢查用）
import {
  RANGE, randInt, pick, shuffle, nonzero, num, pt, samePt, inRange, lattice, diagnosePoint, quadrantOf, diagnoseQuadrant,
  onLine, slopeLine, vline, hline, latticeOn, lineText, newBattle, diagnoseCoord,
} from '../engine.js';

export const kinds = {
  xy_swap: 'x、y 坐標對調',
  x_sign: 'x 坐標（左右）正負號錯',
  y_sign: 'y 坐標（上下）正負號錯',
  both_sign: 'x、y 的正負號都錯',
  misplot: '點的位置不對（不是對調或變號）',
  quadrant_order: '象限順序記錯（第二、第四象限搞反）',
  axis_point: '坐標軸上的點不屬於任何象限',
  axis_swap: 'x 軸、y 軸搞反',
  not_solution: '代入後不成立（不是方程式的解）',
  hv_swap: '水平線與鉛垂線搞反（x = h 和 y = h）',
  not_on_line: '點不在這條直線上',
  slope_sign: '傾斜方向（x 的係數）正負號錯',
  intercept_error: '常數項錯（直線和 y 軸的交點）',
  one_line_only: '只滿足其中一條方程式',
  not_intersection: '不是兩條直線的交點',
  coord_mismatch: '輸入的坐標和瞄準的格子不一樣',
};
export const kindLabel = (code) => kinds[code] || code;

const swap = (p) => ({ x: p.y, y: p.x });
const evalText = (L, p) => {
  const parts = [];
  if (L.a) parts.push(`${L.a === 1 ? '' : L.a === -1 ? '−' : num(L.a) + '×'}(${num(p.x)})`);
  if (L.b) parts.push(`${L.b === 1 ? '' : L.b === -1 ? '−' : num(L.b) + '×'}(${num(p.y)})`);
  return `${parts.join(' + ')} = ${num(L.a * p.x + L.b * p.y)}`;
};
const ok = (msg) => ({ ok: true, err: null, msg });
const bad = (err, msg) => ({ ok: false, err, msg });
const firstOther = (cands, test) => cands.find(test) || null;

// ---------- 點的位置類 ----------
function pointMsg(t, p, err) {
  const where = `你點的是 ${pt(p)}`;
  if (err === 'xy_swap') return `${where}：x、y 對調了。先看 x（左右），再看 y（上下）。`;
  if (err === 'x_sign') return `${where}：x 是 ${num(t.x)}，要往${t.x > 0 ? '右' : '左'}走。`;
  if (err === 'y_sign') return `${where}：y 是 ${num(t.y)}，要往${t.y > 0 ? '上' : '下'}走。`;
  if (err === 'both_sign') return `${where}：兩個正負號都反了。`;
  return `${where}，不是 ${pt(t)}。從原點出發，先左右走 x，再上下走 y。`;
}
const plot = {
  id: 'plot', title: '描點', type: 'point', tasks: 5,
  intro: '在坐標平面上點出指定的點，按「確定」。',
  hint: '從原點出發：先依 x 左右走，再依 y 上下走。',
  make(rng) {
    let x, y;
    if (rng() < 0.15) { x = 0; y = nonzero(rng, -RANGE, RANGE); if (rng() < 0.5) [x, y] = [y, x]; }
    else do { x = nonzero(rng, -RANGE, RANGE); y = nonzero(rng, -RANGE, RANGE); } while (Math.abs(x) === Math.abs(y));
    const target = { x, y };
    return { prompt: `點出 ${pt(target)}`, target, show: { points: [] } };
  },
  check(t, p) { const err = diagnosePoint(t.target, p); return err ? bad(err, pointMsg(t.target, p, err)) : ok(`對！${pt(p)}`); },
  solve: (t) => t.target,
  wrong(t) {
    const { x, y } = t.target;
    const out = [{ answer: swap(t.target), err: 'xy_swap' }];
    if (x) out.push({ answer: { x: -x, y }, err: 'x_sign' });
    if (y) out.push({ answer: { x, y: -y }, err: 'y_sign' });
    if (x && y) out.push({ answer: { x: -x, y: -y }, err: 'both_sign' });
    const m = firstOther(lattice(), (p) => diagnosePoint(t.target, p) === 'misplot');
    if (m) out.push({ answer: m, err: 'misplot' });
    return out;
  },
};

const choiceCheck = (t, i) => {
  const o = t.options[i];
  if (!o) return bad('other', '請選一個選項');
  return o.err ? bad(o.err, o.why || `不是「${o.text}」。`) : ok(o.why || '答對了！');
};
const choiceWrong = (t) => t.options.map((o, i) => ({ answer: i, err: o.err })).filter((w) => w.err);

const read = {
  id: 'read', title: '讀坐標', type: 'choice', tasks: 5,
  intro: '看點 P 的位置，選出它的坐標。',
  hint: '先看點在原點的左邊還是右邊（x 的正負），再看上面還是下面（y 的正負）。',
  make(rng) {
    let x, y;
    do { x = nonzero(rng, -RANGE, RANGE); y = nonzero(rng, -RANGE, RANGE); } while (Math.abs(x) === Math.abs(y));
    const P = { x, y };
    const options = shuffle([
      { text: pt(P), err: null, why: `對！P 在 ${pt(P)}。` },
      { text: pt(swap(P)), err: 'xy_swap', why: `${pt(swap(P))} 把 x、y 對調了：括號裡先寫左右（x），再寫上下（y）。` },
      { text: pt({ x: -x, y }), err: 'x_sign', why: `P 在原點的${x > 0 ? '右' : '左'}邊，x 是${x > 0 ? '正' : '負'}的。` },
      { text: pt({ x, y: -y }), err: 'y_sign', why: `P 在原點的${y > 0 ? '上' : '下'}方，y 是${y > 0 ? '正' : '負'}的。` },
    ], rng);
    return { prompt: '點 P 的坐標是？', target: P, options, show: { points: [{ ...P, label: 'P' }] } };
  },
  check: choiceCheck,
  solve: (t) => t.options.findIndex((o) => !o.err),
  wrong: choiceWrong,
};

const QNAMES = { I: '第一象限', II: '第二象限', III: '第三象限', IV: '第四象限', 'x-axis': 'x 軸上', 'y-axis': 'y 軸上' };
const quadrant = {
  id: 'quadrant', title: '象限判別', type: 'choice', tasks: 5,
  intro: '這個點在哪一個象限？還是在坐標軸上？',
  hint: '第一象限在右上，從那裡逆時針數：二、三、四。坐標軸上的點不屬於任何象限。',
  make(rng) {
    let P;
    if (rng() < 0.25) { const v = nonzero(rng, -RANGE, RANGE); P = rng() < 0.5 ? { x: v, y: 0 } : { x: 0, y: v }; }
    else P = { x: nonzero(rng, -RANGE, RANGE), y: nonzero(rng, -RANGE, RANGE) };
    const correct = quadrantOf(P);
    const options = Object.entries(QNAMES).map(([id, text]) => {
      const err = diagnoseQuadrant(correct, id);
      return { id, text, err, why: err ? `${pt(P)} 在${QNAMES[correct]}${correct.includes('axis') ? '' : `（x ${P.x > 0 ? '正' : '負'}、y ${P.y > 0 ? '正' : '負'}）`}。` : `對！${pt(P)} 在${QNAMES[correct]}。` };
    });
    return { prompt: `點 ${pt(P)} 在哪裡？`, target: P, options, show: { points: [] }, revealPoint: true };
  },
  check: choiceCheck,
  solve: (t) => t.options.findIndex((o) => !o.err),
  wrong: choiceWrong,
};

// ---------- 方程式與直線類 ----------
function stdLine(rng, minSolutions) {
  for (;;) {
    const a = randInt(rng, 1, 3), b = nonzero(rng, -3, 3);
    const p0 = { x: randInt(rng, -4, 4), y: randInt(rng, -4, 4) };
    const L = { a, b, c: a * p0.x + b * p0.y };
    if (Math.abs(L.c) <= 12 && latticeOn(L).length >= minSolutions) return L;
  }
}
function solutionCheck(L, p) {
  if (onLine(L, p)) return ok(`對！代入 ${pt(p)}：${evalText(L, p)}，成立。`);
  if (onLine(L, swap(p))) return bad('xy_swap', `代入 ${pt(p)} 不成立；把 x、y 對調的 ${pt(swap(p))} 才成立。括號裡先寫 x。`);
  return bad('not_solution', `代入 x = ${num(p.x)}、y = ${num(p.y)}：${evalText(L, p)}，不等於 ${num(L.c)}。`);
}
function solutionWrong(L) {
  const out = [];
  const s = firstOther(lattice(), (p) => !onLine(L, p) && onLine(L, swap(p)));
  if (s) out.push({ answer: s, err: 'xy_swap' });
  const n = firstOther(lattice(), (p) => !onLine(L, p) && !onLine(L, swap(p)));
  if (n) out.push({ answer: n, err: 'not_solution' });
  return out;
}
const solution = {
  id: 'solution', title: '方程式的解', type: 'point', tasks: 5,
  intro: '點出一個方程式的解（x、y 都是整數的格點）。',
  hint: '先挑一個 x，代進方程式算出 y；算出來是整數，那個點就是解。',
  make(rng) { const L = stdLine(rng, 2); return { prompt: `點出一個 ${lineText(L, 'std')} 的解`, line: L, show: { points: [] } }; },
  check: (t, p) => solutionCheck(t.line, p),
  solve: (t) => latticeOn(t.line)[0],
  wrong: (t) => solutionWrong(t.line),
};
const line2 = {
  id: 'line2', title: '畫直線圖形', type: 'twopoint', tasks: 4,
  intro: '點兩個不同的格點，每一點都要是方程式的解；兩點連起來就是它的圖形。',
  hint: '找兩個解：例如先令 x = 0 算 y，再令 y = 0 算 x（算不出整數就換別的 x）。',
  make(rng) { const L = stdLine(rng, 3); return { prompt: `點兩個格點，畫出 ${lineText(L, 'std')} 的圖形`, line: L, show: { points: [] } }; },
  check: (t, p) => solutionCheck(t.line, p),
  solve: (t) => latticeOn(t.line).slice(0, 2),
  wrong: (t) => solutionWrong(t.line),
};
const hv = {
  id: 'hv', title: '水平線與鉛垂線', type: 'twopoint', tasks: 4,
  intro: '點兩個格點，畫出指定的水平線或鉛垂線。',
  hint: 'x = h 上每一點的 x 都是 h（鉛垂線）；y = h 上每一點的 y 都是 h（水平線）。',
  make(rng) {
    const axis = rng() < 0.5 ? 'x' : 'y', h = nonzero(rng, -4, 4);
    const L = axis === 'x' ? vline(h) : hline(h);
    return { prompt: `點兩個格點，畫出直線 ${lineText(L)}`, line: L, axis, h, show: { points: [] } };
  },
  check(t, p) {
    if (onLine(t.line, p)) return ok(`對！${pt(p)} 的 ${t.axis} 是 ${num(t.h)}。`);
    const other = t.axis === 'x' ? 'y' : 'x';
    if ((t.axis === 'x' ? p.y : p.x) === t.h) return bad('hv_swap', `${pt(p)} 在 ${other} = ${num(t.h)} 上。${t.axis} = ${num(t.h)} 是${t.axis === 'x' ? '鉛垂線（上下直的）' : '水平線（左右橫的）'}，上面每一點的 ${t.axis} 都是 ${num(t.h)}。`);
    return bad('not_on_line', `${pt(p)} 的 ${t.axis} 是 ${num(t.axis === 'x' ? p.x : p.y)}，不是 ${num(t.h)}。`);
  },
  solve: (t) => latticeOn(t.line).slice(0, 2),
  wrong(t) {
    const out = [];
    const s = firstOther(lattice(), (p) => !onLine(t.line, p) && (t.axis === 'x' ? p.y : p.x) === t.h);
    if (s) out.push({ answer: s, err: 'hv_swap' });
    const n = firstOther(lattice(), (p) => !onLine(t.line, p) && (t.axis === 'x' ? p.y : p.x) !== t.h);
    if (n) out.push({ answer: n, err: 'not_on_line' });
    return out;
  },
};

// 直線選項：正解 y = mx + k，加上斜率變號、常數項錯、x 與 y 對調三種誘答
const swapText = (m, k) => `x = ${m === 1 ? '' : m === -1 ? '−' : num(m)}y${k === 0 ? '' : k < 0 ? ` − ${-k}` : ` + ${k}`}`;
function slopeTask(rng) {
  for (;;) {
    const m = pick(rng, [-3, -2, -1, 1, 2, 3]), k = randInt(rng, -4, 4);
    // y = −x + k 和 x = −y + k 是同一條線（y = x 也一樣），「x、y 對調」的誘答會變成另一個正解，排除
    if (m === -1 || (m === 1 && k === 0)) continue;
    const pts = latticeOn(slopeLine(m, k));
    if (pts.length < 2) continue;
    const [A, B] = shuffle(pts, rng).slice(0, 2).sort((p, q) => p.x - q.x);
    const k2 = k !== 0 ? -k : pick(rng, [-1, 1]);
    const right = lineText(slopeLine(m, k));
    const options = shuffle([
      { text: right, err: null, line: slopeLine(m, k), why: `對！A、B 代入 ${right} 都成立。` },
      { text: lineText(slopeLine(-m, k)), err: 'slope_sign', line: slopeLine(-m, k), why: `${lineText(slopeLine(-m, k))} 的傾斜方向相反：從 A 到 B，x 變大時 y 是${m > 0 ? '變大' : '變小'}。` },
      { text: lineText(slopeLine(m, k2)), err: 'intercept_error', line: slopeLine(m, k2), why: `${lineText(slopeLine(m, k2))} 的常數項不對：代入 x = 0，直線和 y 軸交在 (0, ${num(k)})。` },
      { text: swapText(m, k), err: 'xy_swap', line: { a: 1, b: -m, c: k }, why: `${swapText(m, k)} 把 x、y 寫反了：代入 A${pt(A)} 試試看。` },
    ], rng);
    return { m, k, line: slopeLine(m, k), A, B, options };
  }
}
const twoPoints = {
  id: 'two_points', title: '兩點求方程式', type: 'choice', tasks: 5,
  intro: '一條直線通過 A、B 兩點，選出它的方程式。',
  hint: '把 A、B 的坐標代進每個選項，兩點都成立的才是答案。',
  make(rng) { const s = slopeTask(rng); return { ...s, prompt: `直線通過 A${pt(s.A)} 和 B${pt(s.B)}，方程式是？`, show: { points: [{ ...s.A, label: 'A' }, { ...s.B, label: 'B' }] } }; },
  check: choiceCheck,
  solve: (t) => t.options.findIndex((o) => !o.err),
  wrong: choiceWrong,
};
const guessEq = {
  id: 'guess_eq', title: '看圖猜方程式', type: 'choice', tasks: 5,
  intro: '看圖上的直線，選出它的方程式。',
  hint: '從圖上讀出直線經過的兩個格點，代進選項檢查。',
  make(rng) { const s = slopeTask(rng); return { ...s, prompt: '圖上這條直線的方程式是？', show: { points: [{ ...s.A }, { ...s.B }], lines: [{ line: s.line }] } }; },
  check: choiceCheck,
  solve: (t) => t.options.findIndex((o) => !o.err),
  wrong: choiceWrong,
};

const intersection = {
  id: 'intersection', title: '聯立方程式的交點', type: 'point', tasks: 4,
  intro: '點出兩條直線的交點（交點就是聯立方程式的解）。',
  hint: '交點要同時滿足兩條方程式。看提示會把兩條線畫出來。',
  make(rng) {
    for (;;) {
      const P = { x: randInt(rng, -4, 4), y: randInt(rng, -4, 4) };
      const m1 = pick(rng, [-3, -2, -1, 1, 2, 3]);
      const m2 = pick(rng, [-3, -2, -1, 0, 1, 2, 3].filter((v) => v !== m1));
      const L1 = slopeLine(m1, P.y - m1 * P.x), L2 = slopeLine(m2, P.y - m2 * P.x);
      if (Math.abs(L1.c) > 9 || Math.abs(L2.c) > 9) continue;
      if (latticeOn(L1).length < 2 || latticeOn(L2).length < 2) continue;
      return { prompt: `點出交點：${lineText(L1)} 和 ${lineText(L2)}`, target: P, lines: [L1, L2], show: { points: [], lines: [{ line: L1, label: lineText(L1) }, { line: L2, label: lineText(L2) }], linesOnHint: true } };
    }
  },
  check(t, p) {
    const [L1, L2] = t.lines;
    const on1 = onLine(L1, p), on2 = onLine(L2, p);
    if (on1 && on2) return ok(`對！${pt(p)} 同時在兩條線上。`);
    if (onLine(L1, swap(p)) && onLine(L2, swap(p))) return bad('xy_swap', `${pt(p)} 把 x、y 對調了；交點是 ${pt(swap(p))}。`);
    if (on1 || on2) return bad('one_line_only', `${pt(p)} 只在 ${lineText(on1 ? L1 : L2)} 上，代入另一條不成立。`);
    return bad('not_intersection', `${pt(p)} 代入兩條方程式都不成立。`);
  },
  solve: (t) => t.target,
  wrong(t) {
    const [L1, L2] = t.lines;
    const out = [];
    const s = swap(t.target);
    if (!samePt(s, t.target) && inRange(s) && !onLine(L1, s) && !onLine(L2, s)) out.push({ answer: s, err: 'xy_swap' });
    const one = firstOther(latticeOn(L1), (p) => !samePt(p, t.target) && !(onLine(L1, swap(p)) && onLine(L2, swap(p))));
    if (one) out.push({ answer: one, err: 'one_line_only' });
    const none = firstOther(lattice(), (p) => !onLine(L1, p) && !onLine(L2, p) && !samePt(swap(p), t.target));
    if (none) out.push({ answer: none, err: 'not_intersection' });
    return out;
  },
};

const match = {
  id: 'match', title: '解對配對', type: 'match', tasks: 2,
  intro: '先點一個方程式，再點它的解（圖上的 A、B、C）。三組都配好就過關。',
  hint: '把點的坐標代進方程式，左右相等才配得起來。',
  make(rng) {
    for (;;) {
      const P = [];
      while (P.length < 3) { const p = { x: randInt(rng, -4, 4), y: randInt(rng, -4, 4) }; if (!P.some((q) => samePt(q, p) || samePt(q, swap(p)))) P.push(p); }
      const L = P.map((p) => { const m = pick(rng, [-2, -1, 1, 2]); return slopeLine(m, p.y - m * p.x); });
      if (L.some((l) => Math.abs(l.c) > 9)) continue;
      if (L.some((l, i) => P.some((p, j) => i !== j && onLine(l, p)))) continue;
      const labels = shuffle(['A', 'B', 'C'], rng);
      const points = P.map((p, i) => ({ ...p, label: labels[i], eq: i }));
      return { prompt: '方程式和它的解配成對', eqs: L, points, show: { points: points.map((p) => ({ x: p.x, y: p.y, label: p.label })) } };
    }
  },
  check(t, ans) {
    const L = t.eqs[ans.eq], p = t.points[ans.point];
    if (!L || !p) return bad('other', '先選方程式，再點一個點');
    if (onLine(L, p)) return ok(`對！${p.label}${pt(p)} 代入 ${lineText(L)} 成立。`);
    if (onLine(L, swap(p))) return bad('xy_swap', `${p.label}${pt(p)} 代入不成立；你可能把 x、y 對調了。`);
    return bad('not_solution', `${p.label}${pt(p)} 代入 ${lineText(L)}：${evalText(L, p)}，不等於 ${num(L.c)}。`);
  },
  solve: (t) => t.eqs.map((_, i) => ({ eq: i, point: t.points.findIndex((p) => p.eq === i) })),
  wrong: (t) => t.eqs.map((_, i) => ({ answer: { eq: i, point: t.points.findIndex((p) => p.eq !== i) }, err: null }))
    .map((w) => ({ ...w, err: match.check(t, w.answer).err })),
};

const battle = {
  id: 'battle', title: '座標軍艦棋', type: 'battle', tasks: 1,
  intro: '電腦藏了 3 艘船（3、2、2 格）。先點想打的格子，再輸入它的坐標開火；也可以用方程式攻擊一整條斜線（限 3 次）。',
  hint: '輸入的坐標要和你點的格子一樣才會開火。方程式 y = mx + k 的 m 不能是 0。',
  make: (rng) => ({ prompt: '找出並擊沉 3 艘船', battle: newBattle(rng), show: { points: [] } }),
  check(t, { intended, entered }) {
    const err = diagnoseCoord(intended, entered);
    if (!err) return ok(`坐標正確：${pt(entered)}，開火！`);
    const msg = { xy_swap: '你輸入的坐標把 x、y 對調了：先寫左右（x），再寫上下（y）。', x_sign: '你輸入的 x 正負號反了。', y_sign: '你輸入的 y 正負號反了。', both_sign: '你輸入的兩個正負號都反了。' }[err]
      || `你瞄準的格子不是 ${pt(entered)}。`;
    return bad(err, msg + '這一砲沒有發射。');
  },
  solve: (t) => t.battle.ships[0].cells[0],
  wrong: () => [
    { answer: { intended: { x: 2, y: 3 }, entered: { x: 3, y: 2 } }, err: 'xy_swap' },
    { answer: { intended: { x: 2, y: 3 }, entered: { x: -2, y: 3 } }, err: 'x_sign' },
    { answer: { intended: { x: 2, y: 3 }, entered: { x: 4, y: 1 } }, err: 'coord_mismatch' },
  ],
};

export const LEVELS = [plot, read, quadrant, solution, line2, hv, twoPoints, intersection, guessEq, match, battle];
export const DEFAULT_LEVEL = LEVELS[0].id;
export const getLevel = (id) => LEVELS.find((l) => l.id === id) || null;
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_COORD_PLANE_CONTENT_INDEX_JS_8662234232

# math-practice-kit/assets/games/site/games/cross-factor/LICENSE-math-classroom-kit.txt
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cross-factor/LICENSE-math-classroom-kit.txt")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cross-factor/LICENSE-math-classroom-kit.txt" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CROSS_FACTOR_LICENSE_MATH_CLASSROOM_KIT_TXT_9489D055E7'
MIT License

Copyright (c) 2026 Health Classroom Kit / Math Classroom Kit contributors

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
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CROSS_FACTOR_LICENSE_MATH_CLASSROOM_KIT_TXT_9489D055E7

# math-practice-kit/assets/games/site/games/cross-factor/app.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cross-factor/app.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cross-factor/app.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CROSS_FACTOR_APP_JS_CDCFDFBEC5'
// 十字交乘（單人離線版）：畫面與操作
// 網址參數：?ns=class（改用班級-座號，預設暱稱）、?level=1～4（指定關卡）、?debug=1（把狀態掛到 window.__crossFactor）
// 操作規則改寫自 math-classroom-kit 的 src/cross-pad.ts（MIT, Health Classroom Kit / Math Classroom Kit contributors）：
//   x 係數卡只能放左欄、常數卡只能放右欄；可以拖，也可以先點卡片再點格子；點格子裡的卡片放回卡片匣；
//   先提公因數（選對才出現卡片）、首項為負時再提出負號；四格放滿就判定；即時顯示欄乘積與交叉相乘和。
//   拿掉老師大板、雙人對戰、答錯凍結與 KaTeX；改成單人計分、三層提示與本機留痕。
// 拖曳寫法（Pointer Events、拖影清除、放開後補發的 click）沿用 step-board/app.js（MIT, mathruffian-dot）。
import { getBackend, logEvent } from '../../shared/backend.js';
import { parsePlayer, remember, recall, queryParam } from '../../shared/identity.js';
import {
  GAME_ID, LEVELS, getLevel, makeItem, newSeed, judgeK, signOptions, needsSign, judgeCross, hintFor,
  SLOTS, slotKind, cardText, polyText, numText, signed, leadText, divideBy, outerText, factoredText,
  stepScore, problemScore, K_OPTIONS,
} from './engine.js';
import { kindLabel, STAGE_LABELS } from './levels.js';

const $ = (s) => document.querySelector(s);
const ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ESC[c]);
const ns = queryParam('ns') === 'class' ? 'class' : 'demo'; // 自己在家玩：預設暱稱，?ns=class 才改班級-座號
const fixedLevel = getLevel(queryParam('level')) ? Number(queryParam('level')) : null;

const S = {
  be: null, player: null, levelId: fixedLevel || 1, playing: false,
  score: 0, streak: 0, problemsDone: 0, stepsDone: 0,
  item: null, seed: 0, uid: '', problemNo: 0, problemStart: 0,
  stage: 'cross', stageStart: 0, stageErrors: 0, hintLevel: 0, hints: [], results: [],
  kChosen: null, kTried: [], signTried: [],
  placed: { lead0: null, lead1: null, const0: null, const1: null },
  selected: null, lastJudged: '', wrong: new Set(), glow: new Set(), glowK: null, glowSign: null, reveal: null,
  feedback: null,
};

// ---------- 小工具 ----------
function toast(msg, ms = 2200) {
  const t = $('#toast');
  t.textContent = msg;
  t.classList.remove('hidden');
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => t.classList.add('hidden'), ms);
}
function show(id) {
  for (const el of document.querySelectorAll('.screen')) el.classList.toggle('hidden', el.id !== id);
}
const log = (kind, payload) => logEvent({ game: GAME_ID, room: null, player: S.player, kind, payload });
const progKey = () => `prog:L${S.levelId}:${S.player}`;
const saveProgress = () => remember(GAME_ID, progKey(), { score: S.score, streak: S.streak, problemsDone: S.problemsDone, stepsDone: S.stepsDone });
const cardOf = (id) => S.item.cards.find((c) => c.id === id) || null;
const whereIs = (id) => SLOTS.find((s) => S.placed[s] === id) || null;
const fillValues = () => Object.fromEntries(SLOTS.map((s) => [s, S.placed[s] ? cardOf(S.placed[s]).value : null]));

// ---------- 開始 ----------
function initStart() {
  $('#ns-badge').textContent = ns === 'demo' ? '試玩版（暱稱）' : '班級版';
  $('#id-label').textContent = ns === 'demo' ? '暱稱（1～12 字，不要用真實姓名）' : '班級-座號（例：915-08）';
  $('#player-input').placeholder = ns === 'demo' ? '例：交乘小高手' : '915-08';
  $('#player-input').value = recall(GAME_ID, `player:${ns}`) || '';
  const box = $('#level-picker');
  if (fixedLevel) {
    const L = getLevel(fixedLevel);
    box.innerHTML = `<p>關卡：<b>${esc(L.title)}</b>　<span class="muted">${esc(L.note)}</span></p>`;
  } else {
    box.innerHTML = '<p class="muted">選一個關卡：</p>' + LEVELS.map((L) => `
      <label class="pick"><input type="radio" name="level" value="${L.id}" ${L.id === S.levelId ? 'checked' : ''}>
        <span><b>${L.id}. ${esc(L.title)}</b><br><small class="muted">${esc(L.note)}</small></span></label>`).join('');
    box.addEventListener('change', (e) => { if (e.target.name === 'level') S.levelId = Number(e.target.value); });
  }
  $('#start-form').addEventListener('submit', (e) => { e.preventDefault(); start(); });
  show('screen-start');
}
async function start() {
  const player = parsePlayer($('#player-input').value, ns);
  if (!player) { toast(ns === 'demo' ? '暱稱要 1～12 個字' : '請輸入 班級-座號，例如 915-08'); return; }
  S.player = player;
  remember(GAME_ID, `player:${ns}`, player);
  $('#who').textContent = player;
  S.be = await getBackend();
  $('#mode-badge').classList.toggle('hidden', S.be.mode !== 'local');
  const p = recall(GAME_ID, progKey());
  if (p) Object.assign(S, { score: p.score || 0, streak: p.streak || 0, problemsDone: p.problemsDone || 0, stepsDone: p.stepsDone || 0 });
  log('join', { level: S.levelId, ns, mode: 'practice' });
  newProblem();
}

// ---------- 出題與步驟 ----------
function newProblem(seed = newSeed()) {
  S.seed = seed >>> 0;
  S.item = makeItem(S.seed, S.levelId);
  S.uid = `L${S.levelId}:${S.seed}`;
  S.problemNo = S.problemsDone + 1;
  S.problemStart = Date.now();
  S.results = [];
  S.kChosen = null;
  S.kTried = [];
  S.signTried = [];
  S.playing = true;
  S.feedback = null;
  enterStage(S.item.gcfStep ? 'gcf' : 'cross');
  show('screen-play');
}
function enterStage(stage) {
  S.stage = stage;
  S.stageStart = Date.now();
  S.stageErrors = 0;
  S.hintLevel = 0;
  S.hints = [];
  S.placed = { lead0: null, lead1: null, const0: null, const1: null };
  S.selected = null;
  S.lastJudged = '';
  S.wrong = new Set();
  clearGlow();
  render();
}
function clearGlow() { S.glow = new Set(); S.glowK = null; S.glowSign = null; S.reveal = null; }
function finishStage() {
  const sc = stepScore({ errors: S.stageErrors, hintLevel: S.hintLevel });
  S.results.push({ stage: S.stage, errors: S.stageErrors, hintLevel: S.hintLevel, score: sc, ms: Date.now() - S.stageStart });
  S.score += sc;
  S.stepsDone++;
  S.streak = S.stageErrors === 0 && S.hintLevel === 0 ? S.streak + 1 : 0;
  saveProgress();
  return sc;
}
function wrongAnswer(kind, feedback) {
  S.stageErrors++;
  S.streak = 0;
  S.feedback = { type: 'err', html: `<b>${esc(kindLabel(kind))}</b>　${esc(feedback)}` };
  saveProgress();
}
const baseLog = () => ({ level: S.levelId, problemId: S.uid, problemNo: S.problemNo, poly: S.item.poly, stage: S.stage, hintLevel: S.hintLevel, errorsBefore: S.stageErrors, ms: Date.now() - S.stageStart });

// 第 1 步：公因數
function chooseK(k) {
  if (!S.playing || S.stage !== 'gcf' || !K_OPTIONS.includes(k)) return;
  const res = judgeK(S.item, k);
  log('step_check', { ...baseLog(), choice: k, ok: res.ok, kind: res.kind });
  if (!res.ok) {
    if (!S.kTried.includes(k)) S.kTried.push(k);
    wrongAnswer(res.kind, res.feedback);
    render();
    return;
  }
  const sc = finishStage();
  S.kChosen = k;
  enterStage(res.needSign ? 'sign' : 'cross');
  S.feedback = { type: 'ok', html: `${esc(res.feedback)}（+${sc} 分）` };
  render();
}
// 第 2 步：提出負號
function chooseSign(i) {
  if (!S.playing || S.stage !== 'sign') return;
  const o = signOptions(S.item.poly, S.kChosen, S.item.seed)[i];
  if (!o) return;
  log('step_check', { ...baseLog(), choice: outerText(o.outer, o.inner), ok: o.ok, kind: o.kind });
  if (!o.ok) {
    if (!S.signTried.includes(i)) S.signTried.push(i);
    wrongAnswer(o.kind, o.feedback);
    render();
    return;
  }
  const sc = finishStage();
  enterStage('cross');
  S.feedback = { type: 'ok', html: `${esc(o.feedback)}（+${sc} 分）` };
  render();
}

// 第 3 步：十字交乘
function placeCard(cardId, slot) {
  if (!S.playing || S.stage !== 'cross' || !SLOTS.includes(slot)) return;
  const card = cardOf(cardId);
  if (!card) return;
  if (S.item.leadLocked && slotKind(slot) === 'lead') { toast('這題左欄固定是 x，只要放常數卡'); return; }
  if (card.kind !== slotKind(slot)) { toast(card.kind === 'lead' ? 'x 係數卡要放左欄' : '常數卡要放右欄'); return; }
  const from = whereIs(cardId);
  if (from === slot) return;
  const occupant = S.placed[slot];
  if (from) S.placed[from] = occupant || null; // 從另一格搬過來：兩格交換
  S.placed[slot] = cardId;
  S.selected = null;
  S.wrong.clear();
  S.reveal = null;
  log('card_move', { problemId: S.uid, slot, card: cardText(card), action: 'in', from: from || undefined, replaced: occupant ? cardText(cardOf(occupant)) : undefined });
  afterChange();
}
function removeCard(slot) {
  const id = S.placed[slot];
  if (!id || !S.playing) return;
  S.placed[slot] = null;
  S.wrong.clear();
  log('card_move', { problemId: S.uid, slot, card: cardText(cardOf(id)), action: 'out' });
  afterChange();
}
function afterChange() {
  const fill = fillValues();
  const j = judgeCross(S.item, fill);
  if (!j.complete) { S.lastJudged = ''; S.feedback = null; render(); return; }
  const key = JSON.stringify(fill);
  if (key === S.lastJudged) { render(); return; }
  S.lastJudged = key;
  log('step_check', { ...baseLog(), fill, ok: j.ok, kind: j.kind, products: j.products, sum: j.sum, target: j.target, wrongSlots: j.wrongSlots });
  if (!j.ok) {
    S.wrong = new Set(j.wrongSlots);
    wrongAnswer(j.kind, j.feedback);
    render();
    document.querySelector('#cross')?.classList.add('shake');
    return;
  }
  finishStage();
  finishProblem();
}
function finishProblem() {
  const ps = problemScore(S.results);
  S.score += ps.bonus;
  S.problemsDone++;
  S.playing = false;
  const errors = S.results.reduce((a, r) => a + r.errors, 0);
  const hints = S.results.reduce((a, r) => a + r.hintLevel, 0);
  log('problem_done', { level: S.levelId, problemId: S.uid, problemNo: S.problemNo, poly: S.item.poly, stages: S.results.map((r) => r.stage), errors, hints, ms: Date.now() - S.problemStart, score: ps.total, bonus: ps.bonus });
  saveProgress();
  renderReview(ps, errors, hints);
  show('screen-review');
  updateStatus();
}

// 提示
function useHint() {
  if (!S.playing || S.hintLevel >= 3) return;
  S.hintLevel++;
  const h = hintFor(S.item, S.stage, S.hintLevel, { kChosen: S.kChosen, placedValues: fillValues() });
  S.hints.push(h.text);
  clearGlow();
  S.glow = new Set(h.glowCards);
  S.glowK = h.glowK;
  S.glowSign = h.glowSign;
  S.reveal = h.revealSlot;
  log('hint', { level: S.levelId, problemId: S.uid, stage: S.stage, tier: S.hintLevel });
  render();
}

// ---------- 點選與拖曳 ----------
function tapCard(id) {
  if (!S.playing || S.stage !== 'cross') return;
  const at = whereIs(id);
  if (at) {
    if (S.selected && S.selected !== id) placeCard(S.selected, at);
    else removeCard(at);
    return;
  }
  S.selected = S.selected === id ? null : id;
  render();
}
function tapSlot(slot) {
  if (!S.playing || S.stage !== 'cross') return;
  if (S.item.leadLocked && slotKind(slot) === 'lead') return;
  if (S.selected) placeCard(S.selected, slot);
  else if (S.placed[slot]) removeCard(slot);
  else toast('先點一張卡片，再點這一格；也可以直接把卡片拖進來');
}
let drag = null;
let suppressClick = false;
let suppressTimer = 0;
document.addEventListener('pointerdown', () => { suppressClick = false; }, true);
function slotAt(x, y) {
  const hit = document.elementFromPoint(x, y)?.closest('#cross [data-slot]');
  if (hit) return hit;
  let best = null, bestD = 28;
  for (const el of document.querySelectorAll('#cross [data-slot]')) {
    const r = el.getBoundingClientRect();
    const d = Math.hypot(Math.max(r.left - x, 0, x - r.right), Math.max(r.top - y, 0, y - r.bottom));
    if (d < bestD) { bestD = d; best = el; }
  }
  return best;
}
function endDrag() {
  if (!drag) return;
  drag.ghost?.remove();
  drag.el?.classList.remove('dragging');
  document.querySelectorAll('.slot.over').forEach((el) => el.classList.remove('over'));
  try { drag.el?.releasePointerCapture?.(drag.pid); } catch {}
  drag = null;
}
document.addEventListener('pointerdown', (e) => {
  if (!S.playing || S.stage !== 'cross' || drag) return;
  const el = e.target.closest('#screen-play [data-card]');
  if (!el) return;
  if (e.pointerType === 'mouse' && e.button !== 0) return;
  drag = { id: el.dataset.card, el, x0: e.clientX, y0: e.clientY, pid: e.pointerId, moved: false, ghost: null, over: null };
  try { el.setPointerCapture(e.pointerId); } catch {}
  e.preventDefault();
});
document.addEventListener('pointermove', (e) => {
  if (!drag || e.pointerId !== drag.pid) return;
  if (!drag.moved) {
    if (Math.hypot(e.clientX - drag.x0, e.clientY - drag.y0) < 8) return;
    drag.moved = true;
    const g = drag.el.cloneNode(true);
    g.className = 'card ghost';
    g.removeAttribute('data-card');
    document.body.appendChild(g);
    drag.ghost = g;
    drag.el.classList.add('dragging');
  }
  const g = drag.ghost;
  g.style.transform = `translate(${e.clientX - g.offsetWidth / 2}px, ${e.clientY - g.offsetHeight / 2}px)`;
  const over = slotAt(e.clientX, e.clientY);
  if (over !== drag.over) { drag.over?.classList.remove('over'); over?.classList.add('over'); drag.over = over; }
  e.preventDefault();
}, { passive: false });
document.addEventListener('pointerup', (e) => {
  if (!drag || e.pointerId !== drag.pid) return;
  const d = { ...drag };
  endDrag();
  suppressClick = true;
  clearTimeout(suppressTimer);
  suppressTimer = setTimeout(() => { suppressClick = false; }, 400);
  if (d.moved) {
    const target = slotAt(e.clientX, e.clientY);
    const from = whereIs(d.id);
    if (target) placeCard(d.id, target.dataset.slot);
    else if (from) removeCard(from); // 從格子拖出去＝放回卡片匣
  } else tapCard(d.id);
});
document.addEventListener('pointercancel', endDrag);
window.addEventListener('blur', endDrag);
document.addEventListener('visibilitychange', () => { if (document.hidden) endDrag(); });
document.addEventListener('click', (e) => {
  if (suppressClick) { suppressClick = false; e.preventDefault(); return; }
  if (!S.playing) return;
  const k = e.target.closest('[data-k]');
  if (k) { chooseK(Number(k.dataset.k)); return; }
  const sg = e.target.closest('[data-sign]');
  if (sg) { chooseSign(Number(sg.dataset.sign)); return; }
  const cardEl = e.target.closest('#screen-play [data-card]');
  if (cardEl && e.detail === 0) { tapCard(cardEl.dataset.card); return; } // 鍵盤
  const slotEl = e.target.closest('#cross [data-slot]');
  if (slotEl && !cardEl) tapSlot(slotEl.dataset.slot);
});
document.addEventListener('keydown', (e) => {
  const slotEl = e.target.closest?.('#cross [data-slot]');
  if (slotEl && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); tapSlot(slotEl.dataset.slot); }
});

// ---------- 畫面 ----------
function cardHtml(c, inSlot) {
  const cls = ['card', c.kind];
  if (inSlot) cls.push('in-slot');
  if (!inSlot && S.selected === c.id) cls.push('selected');
  if (S.glow.has(c.id) && !inSlot) cls.push('glow');
  if (S.reveal?.cardId === c.id && !inSlot) cls.push('reveal');
  return `<button type="button" class="${cls.join(' ')}" data-card="${c.id}" aria-label="${c.kind === 'lead' ? 'x 係數卡' : '常數卡'} ${esc(cardText(c))}${inSlot ? '（點一下放回）' : ''}">${esc(cardText(c))}</button>`;
}
function renderGcf() {
  const box = $('#gcf-step');
  const it = S.item;
  box.classList.toggle('hidden', !it.gcfStep);
  if (!it.gcfStep) return;
  const head = `<div class="stage-head">第 1 步　提出公因數${it.poly.a < 0 ? '（首項是負的：可以連負號一起提）' : '（沒有公因數就選 1）'}</div>`;
  if (S.stage === 'gcf') {
    box.innerHTML = head + `<div class="kopts" role="group" aria-label="選出要提出的公因數">${K_OPTIONS.map((k) => {
      const cls = ['kbtn'];
      if (S.kTried.includes(k)) cls.push('tried');
      if (S.glowK === k) cls.push('reveal');
      return `<button type="button" class="${cls.join(' ')}" data-k="${k}" aria-label="提出 ${numText(k)}">${numText(k)}</button>`;
    }).join('')}</div>`;
  } else {
    const k = S.kChosen;
    box.innerHTML = head + `<div class="eq done">${esc(polyText(it.poly))} = ${k === 1 ? esc(polyText(it.poly)) : esc(outerText(k, divideBy(it.poly, k)))}</div>`;
  }
}
function renderSign() {
  const box = $('#sign-step');
  const it = S.item;
  const need = S.kChosen !== null && needsSign(it.poly, S.kChosen);
  box.classList.toggle('hidden', !need);
  if (!need) return;
  const head = '<div class="stage-head">第 2 步　提出負號（括號裡的首項要變成正的）</div>';
  if (S.stage === 'sign') {
    const opts = signOptions(it.poly, S.kChosen, it.seed);
    box.innerHTML = head + `<div class="signopts" role="group" aria-label="選出正確的式子">${opts.map((o, i) => {
      const cls = ['signbtn'];
      if (S.signTried.includes(i)) cls.push('tried');
      if (S.glowSign === i) cls.push('reveal');
      return `<button type="button" class="${cls.join(' ')}" data-sign="${i}">${esc(outerText(o.outer, o.inner))}</button>`;
    }).join('')}</div>`;
  } else box.innerHTML = head + `<div class="eq done">${esc(polyText(it.poly))} = ${esc(outerText(it.k, it.inner))}</div>`;
}
function renderCross() {
  const it = S.item;
  const active = S.stage === 'cross';
  const cross = $('#cross');
  cross.classList.toggle('locked', !active);
  $('#cross-lock').textContent = S.stage === 'gcf' ? '先選出公因數' : S.stage === 'sign' ? '先提出負號' : '';
  for (const slot of SLOTS) {
    const el = cross.querySelector(`[data-slot="${slot}"]`);
    const fixed = active && it.leadLocked && slotKind(slot) === 'lead';
    const id = S.placed[slot];
    el.className = ['slot', slotKind(slot), fixed ? 'fixed' : '', id ? 'filled' : '', S.wrong.has(slot) ? 'wrong' : '', S.reveal?.slot === slot ? 'reveal' : ''].filter(Boolean).join(' ');
    el.innerHTML = id ? cardHtml(cardOf(id), true) : `<span class="empty">${fixed ? 'x' : slotKind(slot) === 'lead' ? '?x' : '?'}</span>`;
    el.setAttribute('aria-disabled', String(!active || fixed));
  }
  const fill = fillValues();
  const j = judgeCross(it, fill);
  const show = (n) => (n === null ? '?' : numText(n));
  if (!active) {
    for (const id of ['#ro-ps', '#ro-rq', '#ro-sum']) $(id).textContent = '?';
    $('#ro-target').textContent = '目標 ?';
    $('#ro-factors').textContent = '(?x ?)(?x ?)';
    $('#leadprod').textContent = '';
    $('#constprod').textContent = '';
    $('#ro-sumrow').className = 'ro-row sum';
    $('#tray').innerHTML = `<p class="muted tray-wait">${S.stage === 'gcf' ? '選對公因數之後，數字卡才會出現。' : '提出負號之後，數字卡才會出現。'}</p>`;
    return;
  }
  $('#ro-ps').textContent = show(j.products[0]);
  $('#ro-rq').textContent = show(j.products[1]);
  $('#ro-sum').textContent = j.sum === null ? '?' : signed(j.sum);
  $('#ro-target').textContent = `目標 ${signed(j.target)}`;
  $('#ro-sumrow').className = 'ro-row sum' + (j.sum === null ? '' : j.sum === j.target ? ' good' : ' bad');
  const colProd = (el, n, want, okFlag, lead) => {
    el.textContent = n === null ? `相乘要 = ${lead ? (want === 1 ? 'x²' : numText(want) + 'x²') : numText(want)}` : `相乘 ${lead ? (n === 1 ? 'x²' : numText(n) + 'x²') : numText(n)} ${okFlag ? '✓' : '✗'}`;
    el.className = 'colprod' + (okFlag === true ? ' good' : okFlag === false ? ' bad' : '');
  };
  colProd($('#leadprod'), it.leadLocked ? 1 : j.leadProduct, it.inner.a, it.leadLocked ? true : j.leadOk, true);
  colProd($('#constprod'), j.constProduct, it.inner.c, j.constOk, false);
  const lead = (s) => (it.leadLocked ? 1 : fill[s]);
  const factor = (a, b) => `(${a == null ? '?x' : leadText(a)} ${b == null ? '?' : (b < 0 ? '− ' + -b : '+ ' + b)})`;
  $('#ro-factors').textContent = factor(lead('lead0'), fill.const0) + factor(lead('lead1'), fill.const1);
  $('#tray').innerHTML = it.cards.map((c) => (whereIs(c.id) ? `<span class="card used ${c.kind}" aria-hidden="true">${esc(cardText(c))}</span>` : cardHtml(c, false))).join('');
}
function render() {
  if (!S.item) return;
  const it = S.item;
  const L = getLevel(S.levelId);
  $('#p-title').textContent = `${L.title}　第 ${S.problemNo} 題`;
  $('#p-poly').textContent = polyText(it.poly);
  renderGcf();
  renderSign();
  renderCross();
  const fb = $('#feedback');
  if (S.feedback) {
    fb.className = `feedback ${S.feedback.type}`;
    fb.innerHTML = S.feedback.html;
  } else {
    fb.className = 'feedback info';
    fb.textContent = S.stage === 'gcf' ? '三項的係數先看有沒有公因數：選出要提出的數。' : S.stage === 'sign' ? '首項是負的：把負號提到括號外，選出正確的式子。'
      : it.leadLocked ? '把常數卡放進右欄兩格（拖曳，或先點卡片再點格子）。' : '把 x 係數卡放進左欄、常數卡放進右欄。';
  }
  $('#hints').innerHTML = S.hints.map((h, i) => `<li><b>提示 ${i + 1}</b>　${esc(h)}</li>`).join('');
  $('#hint-btn').disabled = S.hintLevel >= 3 || !S.playing;
  $('#hint-btn').textContent = S.hintLevel >= 3 ? '提示已用完' : `提示（${S.hintLevel}/3）`;
  $('#clear-btn').disabled = S.stage !== 'cross';
  updateStatus();
}
function renderReview(ps, errors, hints) {
  const it = S.item;
  const lines = S.results.map((r, i) => {
    const tag = [r.errors ? `錯 ${r.errors} 次` : '一次成立', r.hintLevel ? `提示 ${r.hintLevel} 層` : ''].filter(Boolean).join('、');
    return `<li><span>${i + 1}. ${esc(STAGE_LABELS[r.stage])}</span><span class="rv-meta">+${r.score} 分（${tag}）</span></li>`;
  }).join('');
  const fill = fillValues();
  const p = it.leadLocked ? 1 : fill.lead0, r = it.leadLocked ? 1 : fill.lead1;
  $('#review').innerHTML = `
    <h2>完成！</h2>
    <p class="rv-eq">${esc(polyText(it.poly))} = ${esc(factoredText(it.k, p, fill.const0, r, fill.const1))}</p>
    <p class="muted">驗算：把右邊乘開，會回到左邊的式子。</p>
    <ol class="rv-list">${lines}</ol>
    <p class="rv-total">本題 <b>${ps.total}</b> 分${ps.bonus ? `（含零錯誤零提示加成 +${ps.bonus}）` : ''}　錯誤 ${errors} 次、提示 ${hints} 層</p>`;
}
function updateStatus() {
  $('#st-score').textContent = S.score;
  $('#st-streak').textContent = S.streak;
  $('#st-done').textContent = S.problemsDone;
}

// ---------- 綁定 ----------
$('#hint-btn').addEventListener('click', useHint);
$('#clear-btn').addEventListener('click', () => {
  for (const s of SLOTS) if (S.placed[s]) removeCard(s);
});
$('#next-btn').addEventListener('click', () => newProblem());
document.addEventListener('animationend', (e) => e.target.classList?.remove('shake'));

if (queryParam('debug') === '1') {
  window.__crossFactor = { S, newProblem, chooseK, chooseSign, placeCard, removeCard, useHint, judgeCross, signOptions, fillValues };
}
initStart();
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CROSS_FACTOR_APP_JS_CDCFDFBEC5

# math-practice-kit/assets/games/site/games/cross-factor/engine.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cross-factor/engine.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cross-factor/engine.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CROSS_FACTOR_ENGINE_JS_22B90C9EAC'
// 十字交乘（單人版）：純邏輯，沒有 DOM，可以用 node --test 測試。
//
// 出處與授權
//   出題（範圍、三種等級、本原三項式）、卡片產生（正解＋干擾）、四格判定、
//   「先提公因數」與「提出負號」的規則，改寫自 math-classroom-kit 的 shared/cross.ts
//   （MIT License, Copyright (c) 2026 Health Classroom Kit / Math Classroom Kit contributors；
//    https://github.com/mathruffian-dot/math-classroom-kit ，commit 98cdfba550322f3d8e414460f237cc2506a4775a）。
//   授權全文見同資料夾的 LICENSE-math-classroom-kit.txt。
//   本機改動：TypeScript 改成 JS；判定除了原因之外再回傳誤解代碼 kind 與回饋句；
//   提出負號的三個干擾各自有回饋句；公因數判定改成回傳誤解代碼；
//   拿掉全班連線、雙人對戰、混合順序雜湊、題池與 LaTeX 輸出。
//   亂數 mulberry32 與 shuffle 沿用本 skill step-board/engine.js（MIT, mathruffian-dot）。
//
// 題目：原式 ax²+bx+c = k(px+q)(rx+s)。十字交乘做在提出 k 之後的本原三項式 a'x²+b'x+c'
// （a' > 0、gcd(a',b',c') = 1）。十字圖左欄放 x 係數（上 p、下 r，只用正數），右欄放常數（上 q、下 s），
// 每一列是一個因式；交叉相乘 p·s + r·q 要等於 b'。成立的填法只有標準答案與「上下兩列整列對調」。

import { LEVELS, KINDS } from './levels.js';

export const GAME_ID = 'cross-factor';

// ---------- 亂數（可重現） ----------
export function mulberry32(seed) {
  let a = seed >>> 0;
  return function rng() {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export const newSeed = () => (Math.random() * 2 ** 32) >>> 0;
export const pick = (rng, arr) => arr[Math.floor(rng() * arr.length)];
export function shuffle(arr, rng = Math.random) {
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}
export function gcd(x, y) {
  x = Math.abs(x);
  y = Math.abs(y);
  while (y) [x, y] = [y, x % y];
  return x;
}
const nonzero = (lo, hi) => Array.from({ length: hi - lo + 1 }, (_, i) => lo + i).filter((v) => v !== 0);

// ---------- 範圍 ----------
export const LIMITS = { maxA: 12, maxB: 30, maxC: 60, maxConst: 12, maxLead: 6 };
const CONSTS = nonzero(-LIMITS.maxConst, LIMITS.maxConst);
const SMALL_CONSTS = nonzero(-9, 9);
const LEAD_SPLITS = [];
for (let p = 1; p <= LIMITS.maxLead; p++)
  for (let r = p; r <= LIMITS.maxLead * 2; r++) if (p * r >= 2 && p * r <= LIMITS.maxA) LEAD_SPLITS.push([p, r]);

function innerOk(p, q, r, s, maxA, maxB, maxC) {
  const a = p * r, b = p * s + r * q, c = q * s;
  if (b === 0 || c === 0) return false;
  if (a > maxA || Math.abs(b) > maxB || Math.abs(c) > maxC) return false;
  if (q === s) return false; // 完全平方與重複的常數卡不出
  return gcd(gcd(a, b), c) === 1;
}
function makeInner(rng, leadOne, maxA, maxB, maxC) {
  for (let tries = 0; tries < 500; tries++) {
    let p = 1, r = 1;
    if (!leadOne) {
      [p, r] = pick(rng, LEAD_SPLITS.filter(([x, y]) => x * y <= maxA));
      if (rng() < 0.5) [p, r] = [r, p];
    }
    const q = pick(rng, leadOne ? CONSTS : SMALL_CONSTS);
    const s = pick(rng, leadOne ? CONSTS : SMALL_CONSTS);
    if (innerOk(p, q, r, s, maxA, maxB, maxC)) return [p, q, r, s];
  }
  const spare = leadOne ? [[1, 7, 1, -2], [1, 2, 1, -1]] : [[2, -1, 3, 2], [1, -1, 2, 1], [1, 2, 1, -1]];
  return spare.find(([p, q, r, s]) => innerOk(p, q, r, s, maxA, maxB, maxC)) || [1, 2, 1, -1];
}

// ---------- 出題 ----------
export const getLevel = (id) => LEVELS.find((l) => l.id === Number(id)) || null;

export function makeItem(seed, levelId) {
  const level = getLevel(levelId) || LEVELS[0];
  const rng = mulberry32(seed);
  const sub = level.subs.length > 1 ? pick(rng, level.subs) : level.subs[0];
  let k = 1, leadOne = sub === 1, maxA = LIMITS.maxA, maxB = LIMITS.maxB, maxC = LIMITS.maxC;
  if (sub === 3) {
    k = pick(rng, [2, 3, 4, 5, -1, -1, -2, -3]);
    leadOne = rng() < 0.5;
    maxA = Math.floor(LIMITS.maxA / Math.abs(k));
    maxB = Math.floor(LIMITS.maxB / Math.abs(k));
    maxC = Math.floor(LIMITS.maxC / Math.abs(k));
    if (maxA < 2) leadOne = true;
  }
  const [p, q, r, s] = makeInner(rng, leadOne, maxA, maxB, maxC);
  const inner = { a: p * r, b: p * s + r * q, c: q * s };
  const poly = { a: k * inner.a, b: k * inner.b, c: k * inner.c };
  const leadLocked = inner.a === 1;
  const cards = makeCards(rng, inner, p, q, r, s, leadLocked);
  return { key: `L${level.id}:${poly.a},${poly.b},${poly.c}`, seed, level: level.id, sub, poly, k, inner, p, q, r, s, leadLocked, gcfStep: level.gcfStep, cards };
}

// ---------- 卡片（正解＋干擾） ----------
function divisorPairs(n) {
  const out = [];
  for (let d = 1; d <= Math.abs(n); d++) if (n % d === 0) out.push([d, n / d], [-d, -n / d]);
  return out;
}
function makeCards(rng, inner, p, q, r, s, leadLocked) {
  const used = new Set([q, s]);
  const consts = [];
  const add = (v) => {
    if (v !== 0 && Math.abs(v) <= LIMITS.maxC && !used.has(v)) { used.add(v); consts.push(v); }
  };
  add(-q); // 正負號放反的誘答
  add(-s);
  const flips = consts.length;
  const others = shuffle(divisorPairs(inner.c).filter(([x, y]) => !((x === q && y === s) || (x === s && y === q))).flat(), rng);
  for (const v of others.sort((x, y) => Math.abs(x) - Math.abs(y)).slice(0, 8)) add(v);
  const leads = [];
  if (!leadLocked) {
    const lu = new Set([p, r]);
    const pool = [...new Set(divisorPairs(inner.a).filter(([x]) => x > 0).flat())].filter((v) => !lu.has(v));
    for (const v of shuffle(pool, rng)) if (leads.length < 2) { lu.add(v); leads.push(v); }
    for (const v of shuffle([1, 2, 3, 4, 5, 6], rng)) if (leads.length < 1 && !lu.has(v)) { lu.add(v); leads.push(v); }
  }
  const fixed = leadLocked ? 2 : 4 + leads.length;
  const room = (leadLocked ? 6 : 8) - fixed;
  for (const v of shuffle([q + 1, q - 1, s + 1, s - 1, 2 * q, 2 * s, -(q + 1), -(s - 1)], rng)) if (consts.length < room) add(v);
  for (let d = 1; consts.length < room && d <= 20; d++) { add(d); add(-d); }
  const constDistract = [...consts.slice(0, flips), ...shuffle(consts.slice(flips), rng)].slice(0, Math.max(room, flips));
  const list = [
    ...(leadLocked ? [] : [p, r, ...leads].map((value) => ({ kind: 'lead', value }))),
    ...[q, s, ...constDistract].map((value) => ({ kind: 'const', value })),
  ];
  return shuffle(list, rng).map((c, i) => ({ id: `c${i}`, ...c }));
}

// ---------- 文字 ----------
const MINUS = '−';
export const numText = (n) => (n < 0 ? `${MINUS}${-n}` : String(n));
export const signed = (n) => (n < 0 ? `${MINUS}${-n}` : n === 0 ? '0' : `+${n}`);
export const leadText = (n) => (n === 1 ? 'x' : n === -1 ? `${MINUS}x` : `${numText(n)}x`);
export const cardText = (c) => (c.kind === 'lead' ? leadText(c.value) : signed(c.value));
export function polyText(t) {
  const term = (coef, x, first) => {
    if (coef === 0) return '';
    const sign = coef < 0 ? (first ? MINUS : ` ${MINUS} `) : first ? '' : ' + ';
    const mag = Math.abs(coef);
    return `${sign}${mag === 1 && x ? '' : mag}${x}`;
  };
  return `${term(t.a, 'x²', true)}${term(t.b, 'x', false)}${term(t.c, '', false)}`;
}
export const factorText = (p, q) => `(${p === 1 ? '' : p}x ${q < 0 ? MINUS : '+'} ${Math.abs(q)})`;
export const outerText = (outer, inner) => `${outer === 1 ? '' : outer === -1 ? MINUS : numText(outer)}(${polyText(inner)})`;
export function factoredText(k, p, q, r, s) {
  const lead = k === 1 ? '' : k === -1 ? MINUS : numText(k);
  return `${lead}${factorText(p, q)}${factorText(r, s)}`;
}

// ---------- 第 1 步：提出公因數 ----------
export const K_OPTIONS = Object.freeze([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5]);
export function divides(poly, d) {
  return Number.isSafeInteger(d) && d !== 0 && poly.a % d === 0 && poly.b % d === 0 && poly.c % d === 0;
}
export const divideBy = (poly, d) => ({ a: poly.a / d, b: poly.b / d, c: poly.c / d });
// 選了 chosen 之後要不要再「提出負號」：首項是負的、chosen 是正的公因數
export const needsSign = (poly, chosen) => poly.a < 0 && chosen > 0 && divides(poly, chosen);

// 回傳 {ok, kind, feedback, needSign}；ok 時 kind = 'ok'
export function judgeK(item, chosen) {
  const { poly, k } = item;
  const coefs = `${numText(poly.a)}、${numText(poly.b)}、${numText(poly.c)}`;
  if (chosen === k) {
    return { ok: true, kind: 'ok', needSign: false, feedback: k === 1 ? '三個係數沒有大於 1 的公因數，直接十字交乘。' : `提出 ${numText(k)}，括號裡就是要交乘的式子。` };
  }
  if (!divides(poly, chosen)) {
    const bad = [poly.a, poly.b, poly.c].filter((x) => x % chosen !== 0).map(numText);
    return { ok: false, kind: 'gcf_not_divisor', needSign: false, feedback: `${numText(chosen)} 不能整除 ${bad.join('、')}，它不是三個係數 ${coefs} 的公因數。` };
  }
  if (poly.a < 0 && chosen === -k) {
    return { ok: true, kind: 'ok', needSign: true, feedback: `先提出 ${numText(chosen)}；括號裡首項還是負的，下一步把負號提出來。` };
  }
  if (poly.a > 0 && chosen < 0) {
    return { ok: false, kind: 'neg_sign_extract', needSign: false, feedback: '首項是正的：提出負號會讓括號裡的首項變成負的，這題不用提出負號。' };
  }
  if (Math.abs(chosen) === 1) {
    return { ok: false, kind: 'gcf_forgot', needSign: false, feedback: `三個係數 ${coefs} 還有大於 1 的公因數，先提出來，括號裡的數字才會變小。` };
  }
  return { ok: false, kind: 'gcf_forgot', needSign: false, feedback: `${numText(chosen)} 是公因數，但提出後括號裡的係數還有公因數：要提出最大公因數。` };
}

// ---------- 第 2 步：提出負號（四個選項只差正負號） ----------
// 回傳 [{outer, inner, ok, kind, feedback}]，順序由 salt 決定（同一題固定）
export function signOptions(poly, chosen, salt) {
  const t = divideBy(poly, chosen);
  const neg = (x) => ({ a: -x.a, b: -x.b, c: -x.c });
  const list = [
    { outer: -chosen, inner: neg(t), kind: 'ok', feedback: '負號提出去了，括號裡每一項都變號。' },
    { outer: -chosen, inner: { a: -t.a, b: t.b, c: t.c }, kind: 'neg_sign_extract', feedback: '括號裡只有首項變號；負號提出去之後，後面的項也都要變號。' },
    { outer: -chosen, inner: { ...t }, kind: 'neg_sign_extract', feedback: '括號外加了負號，括號裡的每一項都要跟著變號。' },
    { outer: chosen, inner: neg(t), kind: 'neg_sign_extract', feedback: '括號裡變號了，括號外也要補上負號，乘回去才會等於原式。' },
  ];
  return shuffle(list.map((o) => ({ ...o, ok: o.kind === 'ok' })), mulberry32(salt >>> 0));
}

// ---------- 第 3 步：十字交乘 ----------
export const SLOTS = ['lead0', 'lead1', 'const0', 'const1'];
export const slotKind = (slot) => (slot.startsWith('lead') ? 'lead' : 'const');

// fill：{lead0, lead1, const0, const1}，值是整數或 null。leadLocked 時左欄可省略（視為 1）。
// 回傳 {complete, ok, kind, feedback, wrongSlots, products, sum, target, leadProduct, constProduct, leadOk, constOk}
export function judgeCross(item, fill = {}) {
  const locked = (slot) => item.leadLocked && slotKind(slot) === 'lead';
  let invalid = false;
  const v = (slot) => {
    const x = fill[slot];
    if (x === undefined || x === null) return locked(slot) ? 1 : null;
    if (!Number.isSafeInteger(x)) { invalid = true; return null; }
    return x;
  };
  const p = v('lead0'), r = v('lead1'), q = v('const0'), s = v('const1');
  const { a, b, c } = item.inner;
  const ps = p !== null && s !== null ? p * s : null;
  const rq = r !== null && q !== null ? r * q : null;
  const sum = ps !== null && rq !== null ? ps + rq : null;
  const leadProduct = p !== null && r !== null ? p * r : null;
  const constProduct = q !== null && s !== null ? q * s : null;
  const complete = !invalid && p !== null && r !== null && q !== null && s !== null;
  const out = {
    complete, ok: false, kind: 'incomplete', feedback: '', wrongSlots: [], products: [ps, rq], sum, target: b,
    leadProduct, constProduct, leadOk: leadProduct === null ? null : leadProduct === a, constOk: constProduct === null ? null : constProduct === c,
  };
  const set = (kind, feedback, wrongSlots) => Object.assign(out, { kind, feedback, wrongSlots });
  if (invalid) return set('other', '這個填法不成立，清空再試一次。', SLOTS);
  if (!complete) return set('incomplete', '還有格子是空的。', SLOTS.filter((sl) => fill[sl] == null && !locked(sl)));
  if (p <= 0 || r <= 0) return set('other', '左欄的 x 係數用正數，正負號放在常數。', ['lead0', 'lead1']);
  if (leadProduct !== a) return set('product_mismatch', `左欄相乘 = ${numText(leadProduct)}，要等於 x² 的係數 ${numText(a)}。`, ['lead0', 'lead1']);
  if (constProduct !== c) {
    if (constProduct === -c) {
      return set('sign_mismatch', `右欄相乘 = ${numText(constProduct)}，常數項是 ${numText(c)}：${c < 0 ? '常數項是負的，兩個常數要一正一負。' : '常數項是正的，兩個常數要同號。'}`, ['const0', 'const1']);
    }
    return set('product_mismatch', `右欄相乘 = ${numText(constProduct)}，要等於常數項 ${numText(c)}。`, ['const0', 'const1']);
  }
  if (sum === b) {
    out.ok = true;
    return set('ok', '交叉相乘的和等於一次項係數，成立！', []);
  }
  const swapped = p * q + r * s;
  if (sum === -b) return set('sign_mismatch', `交叉相乘和 = ${signed(sum)}，目標 ${signed(b)}：大小對了、正負號相反，檢查哪一個常數該是負的。`, ['const0', 'const1']);
  if (swapped === b) return set('row_order_swapped', `四張卡都選對了，但交叉相乘和 = ${signed(sum)}，目標 ${signed(b)}：交叉是「左上×右下」加「左下×右上」，常數放上面還是下面，要看它跟哪個 x 係數配。`, ['const0', 'const1']);
  if (swapped === -b) return set('sign_mismatch', `交叉相乘和 = ${signed(sum)}，目標 ${signed(b)}：正負號配錯了，上下位置也要再看一次。`, ['const0', 'const1']);
  return set('sum_mismatch', `兩欄相乘都對，但交叉相乘和 = ${signed(sum)}，目標 ${signed(b)}，差 ${Math.abs(sum - b)}：常數項換另一種拆法。`, ['const0', 'const1']);
}

export const crossAnswer = (item) => ({ lead0: item.p, lead1: item.r, const0: item.q, const1: item.s });

// ---------- 提示（每一步三層：方向 → 關鍵關係 → 幾乎給出一格） ----------
// 回傳 {text, glowCards: [卡片 id], glowK: 數字|null, glowSign: 選項 index|null, revealSlot: {slot, cardId}|null}
export function hintFor(item, stage, tier, ctx = {}) {
  const out = { text: '', glowCards: [], glowK: null, glowSign: null, revealSlot: null };
  const { poly, inner } = item;
  if (stage === 'gcf') {
    const g = Math.abs(item.k);
    if (tier === 1) out.text = '先看三個係數有沒有同一個大於 1 的數可以整除；有的話先提出來，括號裡的數字才會變小。';
    else if (tier === 2) out.text = `三個係數是 ${numText(poly.a)}、${numText(poly.b)}、${numText(poly.c)}：找出三個都整除的最大正整數。${poly.a < 0 ? '首項是負的：可以連負號一起提，也可以先提正的再提負號。' : ''}`;
    else {
      out.glowK = item.k;
      out.text = g === 1 ? (item.k === 1 ? '這題的三個係數沒有大於 1 的公因數：選 1。' : '首項是負的：提出 −1（只提負號）。') : `最大公因數是 ${g}${poly.a < 0 ? `，首項是負的，可以直接提出 ${numText(item.k)}` : ''}。`;
    }
    return out;
  }
  if (stage === 'sign') {
    if (tier === 1) out.text = '提出負號後，括號裡的首項要變成正的。';
    else if (tier === 2) out.text = '括號外多一個負號，括號裡「每一項」都要變號：正變負、負變正。';
    else {
      const opts = signOptions(poly, ctx.kChosen, item.seed);
      out.glowSign = opts.findIndex((o) => o.ok);
      out.text = '發亮的選項乘回去會等於原式，而且括號裡首項是正的。';
    }
    return out;
  }
  // stage === 'cross'
  const byValue = (kind, value, skip = new Set()) => item.cards.find((c) => c.kind === kind && c.value === value && !skip.has(c.id));
  const leadCards = [];
  if (!item.leadLocked) {
    const a1 = byValue('lead', item.p);
    const a2 = byValue('lead', item.r, new Set([a1?.id]));
    leadCards.push(a1?.id, a2?.id);
  }
  const q1 = byValue('const', item.q), s1 = byValue('const', item.s);
  if (tier === 1) {
    out.text = item.leadLocked
      ? `右欄兩個常數相乘要等於 ${numText(inner.c)}，而且交叉相乘的和（左上×右下 + 左下×右上）要等於 ${signed(inner.b)}。`
      : `左欄兩張 x 係數卡相乘要等於 ${numText(inner.a)}，右欄兩個常數相乘要等於 ${numText(inner.c)}，交叉相乘的和要等於 ${signed(inner.b)}。`;
  } else if (tier === 2) {
    out.glowCards = [...leadCards, q1?.id, s1?.id].filter(Boolean);
    const signs = inner.c < 0 ? '一正一負' : inner.b < 0 ? '兩個都是負的' : '兩個都是正的';
    out.text = `發亮的就是要用的卡。常數項 ${numText(inner.c)} 的兩個因數${signs}；接下來想想哪個常數放上面。`;
  } else {
    out.glowCards = [...leadCards, q1?.id, s1?.id].filter(Boolean);
    const placed = ctx.placedValues || {};
    const ans = crossAnswer(item);
    const order = item.leadLocked ? ['const0', 'const1'] : ['lead0', 'const0', 'lead1', 'const1'];
    const slot = order.find((sl) => placed[sl] !== ans[sl]) || order[0];
    const id = slotKind(slot) === 'lead' ? (slot === 'lead0' ? leadCards[0] : leadCards[1]) : slot === 'const0' ? q1?.id : s1?.id;
    out.revealSlot = { slot, cardId: id };
    const where = { lead0: '左上', lead1: '左下', const0: '右上', const1: '右下' }[slot];
    const text = slotKind(slot) === 'lead' ? leadText(ans[slot]) : signed(ans[slot]);
    out.text = `${where}放 ${text}（閃爍的卡片與格子），其他格照交叉相乘的和去配。`;
  }
  return out;
}

// ---------- 計分（每一步 10 分；錯一次 −1，最多 −3；提示累計 −2／−4／−6；每步最低 3；整題零錯零提示 +5） ----------
export const SCORING = { stepBase: 10, hintCost: [0, 2, 4, 6], errorCost: 1, errorCap: 3, stepMin: 3, cleanBonus: 5 };
export function stepScore({ errors = 0, hintLevel = 0 } = {}, S = SCORING) {
  const hint = S.hintCost[Math.min(hintLevel, S.hintCost.length - 1)];
  return Math.max(S.stepMin, S.stepBase - hint - Math.min(errors * S.errorCost, S.errorCap));
}
export function problemScore(results, S = SCORING) {
  const steps = results.map((r) => stepScore(r, S));
  const clean = results.length > 0 && results.every((r) => !r.errors && !r.hintLevel);
  const bonus = clean ? S.cleanBonus : 0;
  return { steps, bonus, total: steps.reduce((x, y) => x + y, 0) + bonus };
}

export { LEVELS, KINDS };
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CROSS_FACTOR_ENGINE_JS_22B90C9EAC

# math-practice-kit/assets/games/site/games/cross-factor/index.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cross-factor/index.html")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cross-factor/index.html" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CROSS_FACTOR_INDEX_HTML_143675EC80'
<!doctype html>
<html lang="zh-Hant">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>十字交乘</title>
  <meta name="description" content="八上因式分解（A-8-5 十字交乘法）：把卡片放進十字圖，先提公因數、再交叉相乘，系統指出錯在哪一類。">
  <link rel="stylesheet" href="../../shared/base.css">
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <header class="statusbar" aria-live="polite">
    <span class="brand">十字交乘</span>
    <span class="chip">分數 <b id="st-score">0</b></span>
    <span class="chip">連續一次成立 <b id="st-streak">0</b></span>
    <span class="chip">完成 <b id="st-done">0</b> 題</span>
    <span class="chip who" id="who"></span>
    <span class="mode-badge hidden" id="mode-badge" title="資料只存在這台裝置的瀏覽器">本機模式</span>
  </header>

  <main class="wrap">
    <section id="screen-start" class="screen panel narrow">
      <h1>十字交乘 <span class="mode-badge" id="ns-badge"></span></h1>
      <p class="muted">把 x 係數卡放進左欄、常數卡放進右欄（可以拖，也可以先點卡片再點格子）。四格放滿就會檢查：左欄相乘、右欄相乘、交叉相乘的和都要對。</p>
      <form id="start-form">
        <label for="player-input" id="id-label">暱稱（1～12 字，不要用真實姓名）</label>
        <input id="player-input" autocomplete="off" inputmode="text" maxlength="12" required>
        <div id="level-picker" class="picker"></div>
        <button class="primary" id="start-btn" type="submit">開始</button>
      </form>
    </section>

    <section id="screen-play" class="screen hidden">
      <div class="work">
        <div class="panel col-q">
          <div class="p-title" id="p-title"></div>
          <div class="p-poly"><span class="muted">因式分解</span> <b id="p-poly"></b></div>
          <div id="gcf-step" class="stage hidden"></div>
          <div id="sign-step" class="stage hidden"></div>
          <div class="cross-wrap">
            <div class="cross" id="cross" aria-label="十字圖">
              <div class="colhead">x 係數</div><div></div><div class="colhead">常數</div>
              <div class="slot lead" data-slot="lead0" role="button" tabindex="0" aria-label="左欄上格"></div>
              <svg class="xlines" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><line class="d1" x1="6" y1="10" x2="94" y2="90"/><line class="d2" x1="6" y1="90" x2="94" y2="10"/></svg>
              <div class="slot const" data-slot="const0" role="button" tabindex="0" aria-label="右欄上格"></div>
              <div class="slot lead" data-slot="lead1" role="button" tabindex="0" aria-label="左欄下格"></div>
              <div class="slot const" data-slot="const1" role="button" tabindex="0" aria-label="右欄下格"></div>
              <div class="colprod" id="leadprod"></div><div></div><div class="colprod" id="constprod"></div>
              <div class="lock" id="cross-lock"></div>
            </div>
            <div class="readout" aria-label="交叉相乘">
              <div class="ro-row"><span>因式</span><b id="ro-factors"></b></div>
              <div class="ro-row d1"><span>左上 × 右下</span><b id="ro-ps">?</b></div>
              <div class="ro-row d2"><span>左下 × 右上</span><b id="ro-rq">?</b></div>
              <div class="ro-row sum" id="ro-sumrow"><span>交叉相乘和</span><b id="ro-sum">?</b><em id="ro-target"></em></div>
            </div>
          </div>
        </div>
        <div class="panel col-cards">
          <div class="feedback hidden" id="feedback" role="status"></div>
          <div class="tray" id="tray" aria-label="數字卡"></div>
          <ol class="hints" id="hints"></ol>
          <div class="actions">
            <button type="button" id="hint-btn">提示（0/3）</button>
            <button type="button" id="clear-btn">清空十字</button>
          </div>
        </div>
      </div>
    </section>

    <section id="screen-review" class="screen panel hidden">
      <div id="review"></div>
      <div class="row end"><button type="button" class="primary" id="next-btn">下一題</button></div>
    </section>
  </main>

  <div class="toast hidden" id="toast" role="alert"></div>
  <script type="module" src="app.js"></script>
</body>
</html>
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CROSS_FACTOR_INDEX_HTML_143675EC80

# math-practice-kit/assets/games/site/games/cross-factor/levels.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cross-factor/levels.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cross-factor/levels.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CROSS_FACTOR_LEVELS_JS_F79FEA6577'
// 十字交乘的關卡與誤解代碼（資料檔；邏輯在 engine.js）。
// 新增關卡：在 LEVELS 加一筆，sub 是 engine.js 出題規則的等級（1 首項係數 1、2 首項係數不是 1、3 要先提公因數），
// mix: true 代表每題從 subs 裡隨機挑一種；gcfStep: true 代表每題都先問「要提出哪個公因數」（沒有公因數就選 1）。

export const LEVELS = [
  { id: 1, title: 'x² 係數是 1', note: '例：x² + 5x + 6', subs: [1], gcfStep: false },
  { id: 2, title: 'x² 係數不是 1', note: '例：2x² − 5x − 3', subs: [2], gcfStep: false },
  { id: 3, title: '先提公因數', note: '例：2x² + 10x + 12、−x² + x + 6', subs: [3], gcfStep: true },
  { id: 4, title: '混合：自己判斷要不要先提', note: '每題先選公因數，沒有就選 1', subs: [1, 2, 3], gcfStep: true },
];

// 誤解代碼 → 中文（留痕、結算都只用代碼分群）
export const KINDS = {
  gcf_forgot: '忘了先提公因數（或沒提乾淨）',
  gcf_not_divisor: '選的數不是三個係數的公因數',
  neg_sign_extract: '提出負號時正負號處理錯',
  product_mismatch: '拆成兩數相乘時乘積不對',
  sign_mismatch: '數字對了，正負號配錯',
  row_order_swapped: '數字對了，上下排列順序錯',
  sum_mismatch: '乘積都對，但交叉相乘的和不對',
};

export const STAGE_LABELS = { gcf: '提出公因數', sign: '提出負號', cross: '十字交乘' };

export const kindLabel = (kind) => KINDS[kind] || (kind === 'other' ? '其他（未歸類）' : kind);
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CROSS_FACTOR_LEVELS_JS_F79FEA6577

# math-practice-kit/assets/games/site/games/cross-factor/style.css
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cross-factor/style.css")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cross-factor/style.css" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CROSS_FACTOR_STYLE_CSS_45D498FCCF'
/* 十字交乘：iPad 優先、手機 390px 不橫向捲動；色彩用 base.css 的 token（含深色模式） */
.statusbar {
  position: sticky; top: 0; z-index: 20; display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
  padding: 8px 16px; background: var(--panel); border-bottom: 1px solid var(--line); box-shadow: var(--shadow);
}
.statusbar .brand { font-weight: 700; margin-right: 4px; }
.chip { display: inline-flex; align-items: center; gap: 4px; padding: 4px 12px; border-radius: 999px; background: var(--bg); font-size: 15px; }
.chip b { font-size: 18px; }
.chip.who:empty { display: none; }
.narrow { max-width: 560px; margin: 24px auto; }
h1 { font-size: 26px; margin: 0 0 8px; }
h2 { font-size: 22px; margin: 0 0 12px; }
#start-form { display: grid; gap: 12px; }
#start-form input[type="text"], #player-input { width: 100%; }
.picker { display: grid; gap: 8px; }
.pick { display: flex; gap: 12px; align-items: center; min-height: 56px; padding: 8px 12px; border: 1px solid var(--line); border-radius: 12px; cursor: pointer; }
.pick input { min-height: 24px; width: 24px; height: 24px; flex: none; }
.row.end { justify-content: flex-end; margin-top: 12px; }

.work { display: grid; gap: 12px; }
@media (min-width: 900px) {
  .work { grid-template-columns: minmax(0, 1.2fr) minmax(320px, 1fr); align-items: start; }
  .col-cards { position: sticky; top: 72px; }
}
.p-title { font-size: 14px; color: var(--muted); }
.p-poly { font-size: 24px; margin: 4px 0 12px; overflow-wrap: anywhere; }
.p-poly b { white-space: nowrap; }

/* 第 1、2 步 */
.stage { margin: 8px 0 12px; padding: 10px 12px; border-radius: 12px; background: var(--bg); }
.stage-head { font-size: 15px; color: var(--muted); margin-bottom: 8px; }
.kopts { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 8px; }
.kbtn { padding: 8px 4px; font-size: 20px; min-width: 0; }
.signopts { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; }
.signbtn { font-size: 17px; padding: 8px 6px; min-width: 0; overflow-wrap: anywhere; }
.kbtn.tried, .signbtn.tried { border-color: var(--red); background: var(--red-soft); color: var(--red); }
.eq { font-size: 19px; overflow-wrap: anywhere; }
.eq.done { color: var(--ok); font-weight: 600; }

/* 十字圖 */
.cross-wrap { display: grid; gap: 12px; }
@media (min-width: 560px) { .cross-wrap { grid-template-columns: auto 1fr; align-items: center; } }
.cross {
  position: relative; display: grid; grid-template-columns: minmax(84px, 110px) 64px minmax(84px, 110px);
  grid-template-rows: auto 64px 64px auto; gap: 6px 4px; justify-content: center; align-items: center; justify-items: center;
}
.colhead { font-size: 13px; color: var(--muted); }
.xlines { grid-column: 2; grid-row: 2 / span 2; width: 64px; height: 134px; }
.xlines line { stroke-width: 3; vector-effect: non-scaling-stroke; }
.xlines .d1 { stroke: var(--blue); }
.xlines .d2 { stroke: var(--warn); }
.colprod { font-size: 13px; color: var(--muted); text-align: center; min-height: 20px; }
.colprod.good { color: var(--ok); }
.colprod.bad { color: var(--red); }
.slot {
  width: 100%; height: 60px; display: flex; align-items: center; justify-content: center;
  border: 2px dashed var(--muted); border-radius: 12px; background: var(--panel); cursor: pointer; touch-action: manipulation;
}
.slot .empty { color: var(--muted); font-size: 20px; }
.slot.filled { border-style: solid; border-color: var(--blue); }
.slot.fixed { border-style: solid; background: var(--bg); cursor: default; }
.slot.fixed .empty { color: var(--ink); font-weight: 700; }
.slot.over { border-color: var(--accent); background: var(--blue-soft); }
.slot.wrong { border-color: var(--red); background: var(--red-soft); border-style: solid; }
.cross.locked .slot { opacity: .45; cursor: not-allowed; }
.lock { display: none; }
.cross.locked .lock {
  display: flex; position: absolute; inset: 24px 0 24px 0; align-items: center; justify-content: center;
  font-weight: 700; color: var(--muted); background: color-mix(in srgb, var(--panel) 70%, transparent); border-radius: 12px;
}
.cross.ok .slot { border-color: var(--ok); }

/* 讀數 */
.readout { display: grid; gap: 6px; font-size: 16px; }
.ro-row { display: flex; gap: 8px; align-items: baseline; justify-content: space-between; padding: 6px 10px; border-radius: 10px; background: var(--bg); flex-wrap: wrap; }
.ro-row span { color: var(--muted); font-size: 14px; }
.ro-row b { font-size: 19px; }
.ro-row.d1 b { color: var(--blue); }
.ro-row.d2 b { color: var(--warn); }
.ro-row em { font-style: normal; font-size: 14px; color: var(--muted); }
.ro-row.sum.good { background: var(--ok-soft); }
.ro-row.sum.bad { background: var(--red-soft); }

/* 卡片 */
.tray { display: flex; flex-wrap: wrap; gap: 10px; padding: 12px; margin: 12px 0; border-radius: 12px; background: var(--bg); min-height: 80px; }
.tray-wait { margin: 0; }
.card {
  display: inline-flex; align-items: center; justify-content: center; min-width: 64px; min-height: 52px; padding: 6px 12px;
  border: 2px solid var(--line); border-radius: 12px; background: var(--panel); color: var(--ink);
  font: inherit; font-size: 21px; font-weight: 600; box-shadow: 0 2px 0 var(--line);
  cursor: grab; touch-action: none; user-select: none; -webkit-user-select: none; -webkit-touch-callout: none;
}
.card.lead { border-color: color-mix(in srgb, var(--accent) 45%, var(--line)); }
.card.in-slot { min-width: 0; min-height: 48px; width: calc(100% - 6px); box-shadow: none; border-color: transparent; background: var(--blue-soft); }
.card.selected { border-color: var(--accent); background: var(--blue-soft); transform: translateY(-3px); box-shadow: 0 4px 0 var(--accent); }
.card.used { opacity: .25; cursor: default; box-shadow: none; border-style: dashed; }
.card.dragging { opacity: .35; }
.card.ghost { position: fixed; left: 0; top: 0; z-index: 100; pointer-events: none; opacity: .92; box-shadow: 0 8px 20px rgba(0,0,0,.25); border-color: var(--accent); }
.card.glow { border-color: var(--warn); box-shadow: 0 0 0 3px var(--warn-soft); }
.reveal { animation: pulse 1s ease-in-out infinite; outline: 3px solid var(--warn); outline-offset: 2px; }
@keyframes pulse { 50% { outline-color: transparent; } }

.feedback { margin-top: 0; padding: 10px 14px; border-radius: 12px; font-size: 17px; }
.feedback.ok { background: var(--ok-soft); color: var(--ok); }
.feedback.err { background: var(--red-soft); color: var(--red); }
.feedback.info { background: var(--warn-soft); color: var(--warn); }
.hints { margin: 0 0 12px; padding-left: 0; list-style: none; display: grid; gap: 6px; font-size: 16px; }
.hints li { padding: 8px 12px; border-radius: 10px; background: var(--bg); }
.hints:empty { display: none; }
.actions { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
.actions button { min-height: 56px; }
.shake { animation: shake .35s; }
@keyframes shake { 25% { transform: translateX(-6px); } 75% { transform: translateX(6px); } }

/* 回顧 */
.rv-eq { font-size: 22px; font-weight: 700; overflow-wrap: anywhere; }
.rv-list { display: grid; gap: 8px; padding-left: 0; list-style: none; }
.rv-list li { display: flex; justify-content: space-between; gap: 8px; flex-wrap: wrap; padding: 10px 12px; border-radius: 12px; background: var(--bg); }
.rv-meta { font-size: 14px; color: var(--ok); }
.rv-total { font-size: 18px; }

@media (max-width: 520px) {
  .wrap { padding: 12px; }
  .p-poly { font-size: 21px; }
  .card { font-size: 19px; min-width: 56px; padding: 6px 10px; }
  .kbtn { font-size: 18px; }
}
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CROSS_FACTOR_STYLE_CSS_45D498FCCF

# math-practice-kit/assets/games/site/games/cross-factor/content/index.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cross-factor/content/index.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/cross-factor/content/index.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CROSS_FACTOR_CONTENT_INDEX_JS_F073E0A00B'
// 給共用頁面（例如 my-log.html）查誤解代碼的中文名稱：它會載入 games/<代碼>/content/index.js 並呼叫 kindLabel。
// 關卡與代碼的主版本在 ../levels.js，這裡只轉出去，不要另寫一份。
export { kindLabel, KINDS, LEVELS } from '../levels.js';
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_CROSS_FACTOR_CONTENT_INDEX_JS_F073E0A00B

# math-practice-kit/assets/games/site/games/radical-make/LICENSE-math-classroom-kit.txt
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/radical-make/LICENSE-math-classroom-kit.txt")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/radical-make/LICENSE-math-classroom-kit.txt" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_RADICAL_MAKE_LICENSE_MATH_CLASSROOM_KIT_TXT_005AEF7FCC'
MIT License

Copyright (c) 2026 Health Classroom Kit / Math Classroom Kit contributors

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
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_RADICAL_MAKE_LICENSE_MATH_CLASSROOM_KIT_TXT_005AEF7FCC

# math-practice-kit/assets/games/site/games/radical-make/app.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/radical-make/app.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/radical-make/app.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_RADICAL_MAKE_APP_JS_92EDB0CFE1'
// 根式湊數（T5 單人闖關，離線版）：畫面與操作
// 網址參數：?ns=class（改用班級-座號，預設暱稱）、?level=1～6（直接進某一關）、?seed=數字（固定題目，測試用）、
//          ?debug=1（把狀態與操作掛到 window.__radicalMake）
// 操作全部用點選（不用 HTML5 拖放）：點一張卡 → 點運算 → 點另一張卡；有誤解選項時再點出這一步的結果。
// 作答鍵盤的想法（數字卡＋運算鍵）來自 math-classroom-kit 的 src/main.ts makeFormHtml（MIT），畫面與流程為本 skill 重寫。
import { getBackend, logEvent } from '../../shared/backend.js';
import { parsePlayer, remember, recall, queryParam } from '../../shared/identity.js';
import {
  GAME_ID, LEVELS, getLevel, makePuzzle, newSeed, newState, resultOptions, combine, undo, reset, finalCheck,
  hintFor, levelScore, solutions, explain, OP_TEXT, SCORING,
} from './engine.js';
import * as Rad from './radical.js';
import { kindLabel } from './levels.js';

const $ = (s) => document.querySelector(s);
const ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ESC[c]);
const ns = queryParam('ns') === 'class' ? 'class' : 'demo'; // 自己在家玩：預設暱稱，?ns=class 才改班級-座號

const S = {
  be: null, player: null, progress: { unlocked: 1, best: {}, attempts: 0 },
  level: 1, seed: 0, puzzle: null, st: null, steps: [],
  sel: { a: null, op: null, b: null }, pending: null,
  errors: 0, deadEnds: 0, hints: 0, hintTexts: [], glow: new Set(), glowOp: null, start: 0, feedback: null,
};

// ---------- 小工具 ----------
function toast(msg, ms = 2200) {
  const t = $('#toast');
  t.textContent = msg;
  t.classList.remove('hidden');
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => t.classList.add('hidden'), ms);
}
function show(id) { for (const el of document.querySelectorAll('.screen')) el.classList.toggle('hidden', el.id !== id); }
const log = (kind, payload) => logEvent({ game: GAME_ID, room: null, player: S.player, kind, payload: { level: S.level, problemId: S.puzzle ? `L${S.level}:${S.seed}` : undefined, ...payload } });
const progKey = () => `progress:${S.player}`;
const saveProgress = () => remember(GAME_ID, progKey(), S.progress);
const itemHtml = (it) => (it.card ? Rad.cardHtml(it.text) : Rad.html(it.value));
const item = (id) => S.st.items.find((x) => x.id === id) || null;
const score = () => levelScore({ errors: S.errors, deadEnds: S.deadEnds, hints: S.hints });

// ---------- 開始、選關 ----------
function initStart() {
  $('#ns-badge').textContent = ns === 'demo' ? '試玩版（暱稱）' : '班級版';
  $('#id-label').textContent = ns === 'demo' ? '暱稱（1～12 字，不要用真實姓名）' : '班級-座號（例：815-08）';
  $('#player-input').placeholder = ns === 'demo' ? '例：根號偵探' : '815-08';
  $('#player-input').value = recall(GAME_ID, `player:${ns}`) || '';
  $('#start-form').addEventListener('submit', (e) => { e.preventDefault(); start(); });
  show('screen-start');
}
async function start() {
  const player = parsePlayer($('#player-input').value, ns);
  if (!player) { toast(ns === 'demo' ? '暱稱要 1～12 個字' : '請輸入 班級-座號，例如 815-08'); return; }
  S.player = player;
  remember(GAME_ID, `player:${ns}`, player);
  $('#who').textContent = player;
  S.be = await getBackend();
  $('#mode-badge').classList.toggle('hidden', S.be.mode !== 'local');
  S.progress = { unlocked: 1, best: {}, attempts: 0, ...(recall(GAME_ID, progKey()) || {}) };
  S.progress.attempts++;
  saveProgress();
  log('session_start', { attempt: S.progress.attempts, mode: 'solo', ns });
  const L = getLevel(queryParam('level'));
  if (L) startLevel(L.id, queryParam('seed') ? Number(queryParam('seed')) : undefined);
  else showMap();
}
function showMap() {
  $('#levels').innerHTML = LEVELS.map((L) => {
    const open = L.id <= S.progress.unlocked;
    const best = S.progress.best[L.id];
    return `<button type="button" class="level ${open ? '' : 'locked'}" data-level="${L.id}" ${open ? '' : 'disabled'}>
      <b>${L.id}. ${esc(L.title)}</b><small>${esc(L.note)}</small>
      <span class="lv-meta">${open ? (best != null ? `最佳 ${best} 分` : '還沒過關') : '未解鎖'}</span></button>`;
  }).join('');
  updateStatus();
  show('screen-map');
}

// ---------- 一關 ----------
function startLevel(id, seed = newSeed()) {
  S.level = id;
  S.seed = seed >>> 0;
  S.puzzle = makePuzzle(id, S.seed);
  S.st = newState(S.puzzle);
  S.steps = [];
  Object.assign(S, { errors: 0, deadEnds: 0, hints: 0, hintTexts: [], pending: null, feedback: null, start: Date.now() });
  clearSel();
  log('level_start', { seed: S.seed, params: { cards: S.puzzle.cards, target: S.puzzle.target } });
  render();
  show('screen-play');
}
function clearSel() { S.sel = { a: null, op: null, b: null }; S.glow = new Set(); S.glowOp = null; }

function tapItem(id) {
  if (!S.st || S.st.done) return;
  if (S.pending) { toast('先選出這一步的結果，或按「換一組」'); return; }
  if (S.st.dead) { toast('剩下的卡湊不出目標了：按「退一步」或「重來這一關」'); return; }
  const { a, op } = S.sel;
  if (!a) S.sel.a = id;
  else if (a === id) S.sel = { a: null, op: null, b: null };
  else if (!op) S.sel.a = id;
  else { S.sel.b = id; return tryCombine(); }
  render();
}
function tapOp(op) {
  if (!S.st || S.st.done || S.pending || S.st.dead) return;
  if (!S.sel.a) { toast('先點一張數字卡，再點運算'); return; }
  S.sel.op = op;
  render();
}
function tryCombine() {
  const { a, op, b } = S.sel;
  const ro = resultOptions(S.st, a, op, b);
  if (!ro) return;
  if (ro.error === 'div_zero') {
    log('move', { step: S.st.step + 1, op, arg: { a: item(a).text, b: item(b).text }, valid: false, err: 'div_zero' });
    S.sel.b = null;
    toast('不能除以 0');
    render();
    return;
  }
  if (ro.options) { S.pending = { a, op, b, options: ro.options, tried: [] }; S.feedback = null; render(); return; }
  applyMove(a, op, b, true);
}
function pick(i) {
  const P = S.pending;
  if (!P) return;
  const o = P.options[i];
  if (!o || P.tried.includes(i)) return;
  const A = item(P.a), B = item(P.b);
  log('move', { step: S.st.step + 1, op: 'pick', arg: { a: A.text, opr: P.op, b: B.text, choice: o.text }, valid: o.kind === 'ok', correct: o.kind === 'ok', ...(o.kind === 'ok' ? {} : { err: o.kind }) });
  if (o.kind !== 'ok') {
    S.errors++;
    P.tried.push(i);
    S.feedback = { type: 'err', html: `<b>${esc(kindLabel(o.kind))}</b>　${esc(explain(o.kind))}` };
    render();
    return;
  }
  applyMove(P.a, P.op, P.b, false);
}
function applyMove(a, op, b, auto) {
  const A = item(a), B = item(b);
  const res = combine(S.st, a, op, b);
  if (res.error) { toast('這一步不能做'); return; }
  S.st = res.state;
  const made = S.st.items.find((x) => x.id === `r${S.st.next - 1}`);
  S.steps.push({ a: A, op, b: B, r: made });
  log('move', { step: S.st.step, op, arg: { a: A.text, b: B.text, result: made.text }, valid: true, auto });
  S.pending = null;
  clearSel();
  S.feedback = { type: 'ok', html: `${itemHtml(A)} ${OP_TEXT[op]} ${itemHtml(B)} = ${Rad.html(made.value)}${auto ? '（這一步系統算好了）' : '　算對了！'}` };
  if (S.st.done) return finish();
  if (S.st.dead) {
    S.deadEnds++;
    const left = S.st.items.map((x) => (x.card ? x.text : Rad.text(x.value))).join('、');
    log('dead_end', { step: S.st.step, left });
    if (S.st.items.length === 1) log('check', { correct: false, err: 'not_target', diff: 1, step: S.st.step, counted: false }); // 不是誤解，卡死另外記
    S.feedback = { type: 'warn', html: `卡住了：剩下的 ${esc(left)} 已經湊不出目標 ${Rad.html(S.puzzle.targetValue)}。按「退一步」換一組卡，或「重來這一關」。` };
  }
  render();
}
function doUndo() {
  if (!S.st.history.length) { toast('已經回到一開始了'); return; }
  S.st = undo(S.st);
  S.steps.pop();
  S.pending = null;
  clearSel();
  S.feedback = { type: 'info', html: '退回上一步了。' };
  log('undo', { step: S.st.step });
  render();
}
function doReset() {
  S.st = reset(S.st);
  S.steps = [];
  S.pending = null;
  clearSel();
  S.feedback = { type: 'info', html: '重來這一關（題目一樣）。' };
  log('undo', { step: 0, all: true });
  render();
}
function useHint() {
  if (!S.st || S.st.done) return;
  const tier = Math.min(S.hints + 1, 3);
  const h = hintFor(S.st, tier);
  S.hints++;
  S.hintTexts.push(h.text);
  S.pending = null;
  clearSel();
  S.glow = new Set(h.glow);
  S.glowOp = h.op;
  log('hint', { tier, step: S.st.step });
  render();
}
function finish() {
  const fc = finalCheck(S.st);
  const sc = score();
  const firstTry = S.errors === 0 && S.deadEnds === 0 && S.hints === 0;
  log('check', { correct: fc.ok, err: fc.ok ? null : fc.error || 'mismatch', diff: fc.ok ? 0 : 1, step: S.st.step });
  log('level_done', { score: sc, errors: S.errors, hints: S.hints, deadEnds: S.deadEnds, steps: S.st.step, firstTry, ms: Date.now() - S.start, seed: S.seed });
  const p = S.progress;
  p.best[S.level] = Math.max(p.best[S.level] ?? 0, sc);
  p.unlocked = Math.max(p.unlocked, Math.min(LEVELS.length, S.level + 1));
  saveProgress();
  const ways = solutions(S.puzzle.cards, S.puzzle.targetValue).length;
  $('#done').innerHTML = `
    <h2>過關！第 ${S.level} 關</h2>
    <p class="rv-eq">${Rad.cardHtml(fc.text)} = ${Rad.html(S.puzzle.targetValue)}</p>
    <p class="muted">${fc.ok ? '用原本的卡片把整條算式重新算過一次，結果等於目標。' : '驗算沒有通過，請回報這一題的種子：' + S.seed}</p>
    <ol class="rv-list">${S.steps.map((s) => `<li>${itemHtml(s.a)} ${OP_TEXT[s.op]} ${itemHtml(s.b)} = ${Rad.html(s.r.value)}</li>`).join('')}</ol>
    <p class="rv-total">本關 <b>${sc}</b> 分（錯 ${S.errors} 次、卡住 ${S.deadEnds} 次、提示 ${S.hints} 次）${firstTry ? '　一次過關！' : ''}</p>
    <p class="muted">這組卡一共有 ${ways} 種湊法（只交換順序的不算），換一種想法再玩一次看看。</p>`;
  $('#next-btn').classList.toggle('hidden', S.level >= LEVELS.length);
  updateStatus();
  show('screen-done');
}

// ---------- 畫面 ----------
function render() {
  if (!S.st) return;
  const L = getLevel(S.level);
  $('#p-title').textContent = `第 ${S.level} 關　${L.title}`;
  $('#target').innerHTML = Rad.html(S.puzzle.targetValue);
  $('#items').innerHTML = S.st.items.map((it) => {
    const cls = ['item', it.card ? 'is-card' : 'is-result'];
    if (S.sel.a === it.id) cls.push('sel-a');
    if (S.sel.b === it.id) cls.push('sel-b');
    if (S.glow.has(it.id)) cls.push('glow');
    return `<button type="button" class="${cls.join(' ')}" data-item="${it.id}" aria-label="${esc(it.card ? it.text : Rad.text(it.value))}">${itemHtml(it)}</button>`;
  }).join('');
  const A = S.sel.a && item(S.sel.a), B = S.sel.b && item(S.sel.b);
  $('#build').innerHTML = `<span class="bslot ${A ? 'on' : ''}">${A ? itemHtml(A) : '卡'}</span><span class="bslot bop ${S.sel.op ? 'on' : ''}">${S.sel.op ? OP_TEXT[S.sel.op] : '運算'}</span><span class="bslot ${B ? 'on' : ''}">${B ? itemHtml(B) : '卡'}</span><span>=</span><span class="bslot">?</span>`;
  document.querySelectorAll('.ops .op').forEach((b) => {
    b.classList.toggle('on', S.sel.op === b.dataset.op);
    b.classList.toggle('glow', S.glowOp === b.dataset.op);
    b.disabled = !!S.pending || S.st.dead;
  });
  const ch = $('#choices');
  if (S.pending) {
    const P = S.pending, PA = item(P.a), PB = item(P.b);
    ch.innerHTML = `<p class="q">${itemHtml(PA)} ${OP_TEXT[P.op]} ${itemHtml(PB)} = ？　<span class="muted">選出這一步的結果</span></p>
      <div class="opts">${P.options.map((o, i) => `<button type="button" class="opt ${P.tried.includes(i) ? 'tried' : ''}" data-opt="${i}" ${P.tried.includes(i) ? 'disabled' : ''}>${Rad.html(o.value)}</button>`).join('')}</div>
      <button type="button" class="cancel" id="cancel-btn">換一組</button>`;
    ch.classList.remove('hidden');
  } else ch.classList.add('hidden');
  const fb = $('#feedback');
  if (S.feedback) { fb.className = `feedback ${S.feedback.type}`; fb.innerHTML = S.feedback.html; } else fb.className = 'feedback hidden';
  $('#hints').innerHTML = S.hintTexts.map((h, i) => `<li><b>提示 ${i + 1}</b>　${esc(h)}</li>`).join('');
  $('#hint-btn').textContent = `提示（−${SCORING.hint} 分）`;
  $('#undo-btn').disabled = !S.st.history.length;
  $('#steps').innerHTML = S.steps.map((s) => `<li>${itemHtml(s.a)} ${OP_TEXT[s.op]} ${itemHtml(s.b)} = ${Rad.html(s.r.value)}</li>`).join('');
  updateStatus();
}
function updateStatus() {
  $('#st-score').textContent = S.st ? score() : SCORING.full;
  $('#st-cleared').textContent = Object.keys(S.progress.best).length;
}

// ---------- 綁定（全部用 click：滑鼠、觸控、鍵盤都會觸發） ----------
document.addEventListener('click', (e) => {
  const lv = e.target.closest('[data-level]');
  if (lv && !lv.disabled) return startLevel(Number(lv.dataset.level));
  const it = e.target.closest('[data-item]');
  if (it) return tapItem(it.dataset.item);
  const op = e.target.closest('[data-op]');
  if (op && !op.disabled) return tapOp(op.dataset.op);
  const opt = e.target.closest('[data-opt]');
  if (opt) return pick(Number(opt.dataset.opt));
  if (e.target.closest('#cancel-btn')) { S.pending = null; clearSel(); S.feedback = null; render(); }
});
$('#undo-btn').addEventListener('click', doUndo);
$('#reset-btn').addEventListener('click', doReset);
$('#hint-btn').addEventListener('click', useHint);
$('#map-btn').addEventListener('click', showMap);
$('#map2-btn').addEventListener('click', showMap);
$('#again-btn').addEventListener('click', () => startLevel(S.level));
$('#next-btn').addEventListener('click', () => startLevel(Math.min(LEVELS.length, S.level + 1)));

if (queryParam('debug') === '1') {
  window.__radicalMake = { S, startLevel, tapItem, tapOp, pick, doUndo, doReset, useHint, showMap, resultOptions, combine, Rad };
}
initStart();
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_RADICAL_MAKE_APP_JS_92EDB0CFE1

# math-practice-kit/assets/games/site/games/radical-make/engine.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/radical-make/engine.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/radical-make/engine.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_RADICAL_MAKE_ENGINE_JS_CBAACACB1A'
// 根式湊數（T5 單人闖關）：純邏輯，沒有 DOM，可以用 node --test 測試。
//
// 出處與授權
//   遊戲規則（每張數字卡各用一次、＋ − × ÷ 和括號、湊出目標）、算式記法 [0]、[1]…（makeTokens、makeCheck、makeText），
//   以及窮舉所有湊法的解題器（solutions），改寫自 math-classroom-kit 的 shared/make.ts、shared/expr.ts 與
//   scripts/lessons-src/make-puzzles.mjs（MIT License, Copyright (c) 2026 Health Classroom Kit / Math Classroom Kit contributors；
//   https://github.com/mathruffian-dot/math-classroom-kit ，commit 98cdfba550322f3d8e414460f237cc2506a4775a）。
//   授權全文見同資料夾的 LICENSE-math-classroom-kit.txt。
//   本機改動：判定改用 radical.js 的精確根式運算（原本是浮點數）；解題器多記下每一步，用來判斷卡死與給提示；
//   固定關卡改成「模板＋固定種子」出題；新增「兩張合成一張、選出結果」的操作與誤解選項；拿掉全班作答與教師備註。
//   亂數 mulberry32 與 shuffle 沿用本 skill step-board/engine.js（MIT, mathruffian-dot）。
//
// 玩法（單人闖關的核心循環）：選關 → 讀題 → 點兩張卡和一個運算合成一張新卡（有誤解選項時要自己選出結果）
// → 程式驗證 → 卡死（剩下的卡已經湊不出目標）就說明原因並提供退一步、重來 → 剩一張且等於目標就過關。

import * as Rad from './radical.js';
import { LEVELS, KINDS } from './levels.js';

export const GAME_ID = 'radical-make';

// ---------- 亂數 ----------
export function mulberry32(seed) {
  let a = seed >>> 0;
  return function rng() {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export const newSeed = () => (Math.random() * 2 ** 32) >>> 0;
export function shuffle(arr, rng = Math.random) {
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}
const hash = (s) => { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 0x01000193) >>> 0; return h; };

// ---------- 算式記法（改寫自 shared/make.ts） ----------
export const OPS = ['+', '-', '*', '/'];
export const OP_TEXT = { '+': '+', '-': '−', '*': '×', '/': '÷' };
const MAX_TOKENS = 40;
export function makeTokens(src) {
  const s = String(src ?? '').replace(/\s+/g, '');
  const out = [];
  const re = /\[(\d)\]|([-+*/()])/y;
  let i = 0;
  while (i < s.length) {
    re.lastIndex = i;
    const m = re.exec(s);
    if (!m) throw new Error('算式格式不正確');
    out.push(m[1] !== undefined ? Number(m[1]) : m[2]);
    i = re.lastIndex;
  }
  if (out.length > MAX_TOKENS) throw new Error('算式太長');
  return out;
}
// 精確求值（遞迴下降：先乘除後加減、括號優先）
function evalTokens(tokens, values) {
  let p = 0;
  const expr = () => {
    let v = term();
    while (tokens[p] === '+' || tokens[p] === '-') { const op = tokens[p++]; v = op === '+' ? Rad.add(v, term()) : Rad.sub(v, term()); }
    return v;
  };
  const term = () => {
    let v = factor();
    while (tokens[p] === '*' || tokens[p] === '/') { const op = tokens[p++]; v = op === '*' ? Rad.mul(v, factor()) : Rad.div(v, factor()); }
    return v;
  };
  const factor = () => {
    const t = tokens[p++];
    if (typeof t === 'number') return values[t];
    if (t === '(') { const v = expr(); if (tokens[p++] !== ')') throw new Error('括號沒有配對'); return v; }
    throw new Error('算式不完整');
  };
  const v = expr();
  if (p !== tokens.length) throw new Error('多出的符號');
  return v;
}
// 判定一個算式：{ok, complete, value, error, used}
export function makeCheck(src, cards, target) {
  const used = cards.map(() => 0);
  let tokens;
  try { tokens = makeTokens(src); } catch (e) { return { ok: false, complete: false, error: e.message, used }; }
  let operand = true, depth = 0;
  for (const t of tokens) {
    if (operand) {
      if (typeof t === 'number') {
        if (t >= cards.length) return { ok: false, complete: false, error: '沒有這張卡片', used };
        used[t]++;
        operand = false;
      } else if (t === '(') depth++;
      else return { ok: false, complete: false, error: '運算符號前面要先放數字卡', used };
    } else if (t === ')') {
      if (!depth) return { ok: false, complete: false, error: '括號沒有配對', used };
      depth--;
    } else if (OPS.includes(t)) operand = true;
    else return { ok: false, complete: false, error: '兩張數字卡中間要放運算符號', used };
  }
  if (used.some((n) => n > 1)) return { ok: false, complete: false, error: '每張卡片只能用一次', used };
  const complete = tokens.length > 0 && !operand && depth === 0;
  if (!complete) return { ok: false, complete: false, used };
  let value;
  try { value = evalTokens(tokens, cards.map(Rad.parse)); } catch (e) { return { ok: false, complete: true, error: e.message === '不能除以 0' ? '不能除以 0' : '算不出來', used }; }
  const all = used.every((n) => n === 1);
  const ok = all && Rad.eq(value, typeof target === 'string' ? Rad.parse(target) : target);
  return { ok, complete: true, value, used, ...(all ? {} : { error: '每張卡片都要用到' }) };
}
// 顯示用：卡片換回原本寫法，運算換成 × ÷ −
export function makeText(src, cards) {
  try {
    return makeTokens(src).map((t) => (typeof t === 'number' ? cards[t] ?? '?' : t === '*' ? ' × ' : t === '/' ? ' ÷ ' : t === '-' ? ' − ' : t === '+' ? ' + ' : t)).join('').trim();
  } catch { return ''; }
}

// ---------- 解題器（浮點數窮舉，改寫自 make-puzzles.mjs 的 solutions） ----------
const close = (a, b) => Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(a), Math.abs(b));
// items：[{id, v}]；回傳第一條可行路徑的第一步 {a, op, b}（id），或 null
export function firstMove(items, target) {
  let found = null;
  const walk = (list, first) => {
    if (found) return;
    if (list.length === 1) { if (close(list[0].v, target)) found = first; return; }
    for (let i = 0; i < list.length && !found; i++) for (let j = 0; j < list.length && !found; j++) {
      if (i === j) continue;
      const a = list[i], b = list[j];
      const rest = list.filter((_, k) => k !== i && k !== j);
      for (const op of OPS) {
        if (op === '/' && Math.abs(b.v) < 1e-12) continue;
        if ((op === '+' || op === '*') && i > j) continue; // 交換律：同一組只試一次
        const v = op === '+' ? a.v + b.v : op === '-' ? a.v - b.v : op === '*' ? a.v * b.v : a.v / b.v;
        walk([...rest, { id: `${a.id}${op}${b.id}`, v }], first || { a: a.id, op, b: b.id });
        if (found) return;
      }
    }
  };
  walk(items, null);
  return found;
}
export const canReach = (values, target) => !!firstMove(values.map((v, i) => ({ id: `v${i}`, v })), target);
// 所有不同的湊法（＋、× 兩邊排序，只交換順序的不重複算）
export function solutions(cards, target) {
  const want = typeof target === 'number' ? target : Rad.toNumber(target);
  const out = new Set();
  const walk = (items) => {
    if (items.length === 1) { if (close(items[0].v, want)) out.add(items[0].s); return; }
    for (let i = 0; i < items.length; i++) for (let j = 0; j < items.length; j++) {
      if (i === j) continue;
      const a = items[i], b = items[j], rest = items.filter((_, k) => k !== i && k !== j);
      const [p, q] = [a.s, b.s].sort();
      const next = [{ v: a.v + b.v, s: `(${p}+${q})` }, { v: a.v - b.v, s: `(${a.s}-${b.s})` }, { v: a.v * b.v, s: `(${p}*${q})` }];
      if (Math.abs(b.v) > 1e-12) next.push({ v: a.v / b.v, s: `(${a.s}/${b.s})` });
      for (const n of next) walk([...rest, n]);
    }
  };
  walk(cards.map((c, i) => ({ v: Rad.toNumber(Rad.parse(c)), s: `[${i}]` })));
  return [...out];
}

// ---------- 出題 ----------
export const getLevel = (id) => LEVELS.find((l) => l.id === Number(id)) || null;
// 目標要「漂亮」：正的整數、k√m，或 a ± b√m（係數都是整數、不太大）
export function niceTarget(v) {
  if (!v.length || v.some((t) => t.d !== 1)) return false;
  if (Rad.toNumber(v) <= 0) return false;
  if (v.length > 2 || (v.length === 2 && v[0].m !== 1)) return false;
  return v.every((t) => Math.abs(t.n) <= 40 && t.m <= 99);
}
const radicandsOk = (cards) => cards.every((c) => { const n = Rad.writtenRadicand(c); return n === null || n <= 99; });

export function makePuzzle(levelId, seed) {
  const level = getLevel(levelId) || LEVELS[0];
  const rng = mulberry32((seed ^ Math.imul(level.id, 0x9e3779b1)) >>> 0); // 不同關卡用同一個種子也會出不同題
  let fallback = null;
  for (let tries = 0; tries < 300; tries++) {
    const tpl = level.templates[Math.floor(rng() * level.templates.length)];
    const raw = tpl(rng);
    if (!raw || !radicandsOk(raw.cards)) continue;
    const perm = shuffle(raw.cards.map((_, i) => i), rng); // 新位置 k 放原本第 perm[k] 張
    const cards = perm.map((i) => raw.cards[i]);
    const where = Object.fromEntries(perm.map((orig, k) => [orig, k]));
    const answer = raw.answer.replace(/\[(\d)\]/g, (_, i) => `[${where[i]}]`);
    const chk = makeCheck(answer, cards, Rad.ZERO);
    if (!chk.complete || chk.error) continue;
    const target = chk.value;
    if (!niceTarget(target)) continue;
    const values = cards.map(Rad.parse);
    if (values.some((v) => Rad.eq(v, target))) continue; // 目標不能直接就是某張卡
    const puzzle = { level: level.id, seed, cards, target: Rad.text(target), targetValue: target, answer };
    // 優先挑「第一步就可能踩到本關誤解」的牌組（最多再試幾次）
    if (level.focus.length && tries < 40 && !firstStepKinds(puzzle).some((k) => level.focus.includes(k))) { fallback ||= puzzle; continue; }
    return puzzle;
  }
  if (fallback) return fallback;
  throw new Error(`第 ${level.id} 關出題失敗（seed ${seed}）`);
}

// ---------- 遊戲狀態（不可變；每一步回傳新狀態） ----------
export function newState(puzzle) {
  const items = puzzle.cards.map((text, i) => ({ id: `c${i}`, text, value: Rad.parse(text), expr: `[${i}]`, card: true }));
  return { puzzle, items, next: 0, history: [], dead: false, done: false, step: 0 };
}
const itemById = (state, id) => state.items.find((x) => x.id === id) || null;
export function compute(a, op, b) {
  if (op === '/' && Rad.isZero(b)) return null;
  return op === '+' ? Rad.add(a, b) : op === '-' ? Rad.sub(a, b) : op === '*' ? Rad.mul(a, b) : Rad.div(a, b);
}

// 誤解選項：這一步「常見的錯誤結果」，每個只對準一個誤解代碼
const pureRadicand = (it) => {
  if (it.card) return Rad.writtenRadicand(it.text);
  const v = it.value;
  return v.length === 1 && v[0].n === 1 && v[0].d === 1 && v[0].m > 1 ? v[0].m : null;
};
const singleRadical = (v) => (v.length === 1 && v[0].m > 1 ? v[0] : null);
const posInt = (v) => (Rad.isInteger(v) && v.length === 1 && v[0].n >= 2 ? v[0].n : null);
const gcd = (a, b) => (b ? gcd(b, a % b) : Math.abs(a));
export function distractors(A, op, B) {
  const out = [];
  const add = (kind, value) => { if (value) out.push({ kind, value }); };
  const a = A.value, b = B.value;
  if (op === '+' || op === '-') {
    const ra = pureRadicand(A), rb = pureRadicand(B);
    if (ra && rb) { const n = op === '+' ? ra + rb : ra - rb; if (n > 0) add('radicand_add', Rad.root(n)); }
    // 整數 ± k√m 被寫成 (整數 ± k)√m
    const radA = singleRadical(a), radB = singleRadical(b);
    const intA = Rad.isInteger(a) && a.length ? a[0].n : null;
    const intB = Rad.isInteger(b) && b.length ? b[0].n : null;
    let merged = null;
    if (radA && radA.d === 1 && intB !== null) merged = { m: radA.m, c: op === '+' ? radA.n + intB : radA.n - intB };
    else if (radB && radB.d === 1 && intA !== null) merged = { m: radB.m, c: op === '+' ? intA + radB.n : intA - radB.n };
    if (merged && merged.c) add('unlike_terms_merged', Rad.scale(Rad.root(merged.m), merged.c));
  }
  if (op === '*') {
    const n = posInt(a) ?? posInt(b);
    const rb = posInt(a) ? pureRadicand(B) : posInt(b) ? pureRadicand(A) : null;
    if (n && rb) add('coef_into_root', Rad.root(n * rb));
    if (a.length === 2 && b.length === 2) add('cross_term_missing', Rad.add(Rad.mul([a[0]], [b[0]]), Rad.mul([a[1]], [b[1]])));
  }
  if (op === '/') {
    const d = singleRadical(b);
    const aRad = singleRadical(a);
    if (d && a.length && (Rad.isRational(a) || (aRad && a.length === 1 && gcd(aRad.m, d.m) === 1))) {
      add('rationalize_forget', Rad.scale(Rad.mul(a, Rad.root(d.m)), d.d, d.n));
    }
  }
  // 去掉和正解相同、彼此重複的；最多 3 個
  const right = compute(a, op, b);
  const uniq = [];
  for (const x of out) if (right && !Rad.eq(x.value, right) && !uniq.some((u) => Rad.eq(u.value, x.value))) uniq.push(x);
  return uniq.slice(0, 3);
}
// 選錯時的說明（只說錯在哪一類，不直接給答案）
export function explain(kind) {
  return {
    radicand_add: '根號裡的數不能直接相加減：先把兩個根式化成最簡根式，根號裡一樣（同類方根）才能把前面的係數相加減。',
    unlike_terms_merged: '整數和根式不是同類項，不能併成一項；它們相加減後還是兩項。',
    coef_into_root: '整數要搬進根號裡，得先平方：n√m = √(n²×m)，不是 √(n×m)。',
    rationalize_forget: '分母有理化：分子、分母同乘 √m 之後，分母變成 m，記得要除以 m。',
    cross_term_missing: '兩個括號相乘，前面括號的每一項都要乘到後面括號的每一項，一共 4 個乘積，不能只乘「對應」的兩項。',
  }[kind] || '這個結果不對，再算一次。';
}
// 這一步要不要讓孩子選結果；要的話回傳選項（正解＋誤解，順序固定由狀態決定）
export function resultOptions(state, aId, op, bId) {
  const A = itemById(state, aId), B = itemById(state, bId);
  if (!A || !B || A === B || !OPS.includes(op)) return null;
  const right = compute(A.value, op, B.value);
  if (!right) return { error: 'div_zero' };
  const ds = distractors(A, op, B);
  if (!ds.length) return { right, options: null };
  const list = [{ kind: 'ok', value: right }, ...ds].map((o) => ({ ...o, text: Rad.text(o.value) }));
  return { right, options: shuffle(list, mulberry32(hash(`${state.puzzle.seed}|${A.expr}${op}${B.expr}`))) };
}
export function firstStepKinds(puzzle) {
  const st = newState(puzzle);
  const kinds = new Set();
  for (const A of st.items) for (const B of st.items) if (A !== B) for (const op of OPS) for (const d of distractors(A, op, B)) kinds.add(d.kind);
  return [...kinds];
}

// 合成一步：A op B → 新卡放在 A 的位置、B 拿掉。回傳 {state, error?}
export function combine(state, aId, op, bId) {
  if (state.dead || state.done) return { state, error: 'locked' };
  const A = itemById(state, aId), B = itemById(state, bId);
  if (!A || !B || A === B || !OPS.includes(op)) return { state, error: 'bad_move' };
  const value = compute(A.value, op, B.value);
  if (!value) return { state, error: 'div_zero' };
  const item = { id: `r${state.next}`, text: Rad.text(value), value, expr: `(${A.expr}${op}${B.expr})`, card: false, from: [A.text, op, B.text] };
  const items = state.items.flatMap((x) => (x === A ? [item] : x === B ? [] : [x]));
  const target = state.puzzle.targetValue;
  const done = items.length === 1 && Rad.eq(value, target);
  const dead = !done && !canReach(items.map((x) => Rad.toNumber(x.value)), Rad.toNumber(target));
  return { state: { ...state, items, next: state.next + 1, history: [...state.history, state], dead, done, step: state.step + 1 } };
}
export const undo = (state) => (state.history.length ? state.history[state.history.length - 1] : state);
export const reset = (state) => newState(state.puzzle);
// 過關時用原始卡片重新驗算整條算式
export function finalCheck(state) {
  if (state.items.length !== 1) return { ok: false, complete: false };
  const src = state.items[0].expr.replace(/^\((.*)\)$/, '$1');
  return { ...makeCheck(src, state.puzzle.cards, state.puzzle.targetValue), src, text: makeText(src, state.puzzle.cards) };
}

// ---------- 提示（①策略 ②指出位置 ③示範一步） ----------
export function hintFor(state, tier) {
  const level = getLevel(state.puzzle.level);
  if (state.dead) return { tier, text: '現在剩下的卡已經湊不出目標：先按「退一步」回到上一步，換一組卡或換一個運算。', glow: [], op: null, undo: true };
  if (tier === 1) return { tier, text: level.strategy, glow: [], op: null };
  const mv = firstMove(state.items.map((x) => ({ id: x.id, v: Rad.toNumber(x.value) })), Rad.toNumber(state.puzzle.targetValue));
  if (!mv) return { tier, text: '這一步之後找不到湊法，先退一步。', glow: [], op: null, undo: true };
  const A = itemById(state, mv.a), B = itemById(state, mv.b);
  if (tier === 2) return { tier, text: `試試把發亮的 ${A.text} 和 ${B.text} 放在一起算，想想用哪一個運算。`, glow: [A.id, B.id], op: null };
  const v = compute(A.value, mv.op, B.value);
  return { tier, text: `示範一步：${A.text} ${OP_TEXT[mv.op]} ${B.text} = ${Rad.text(v)}。`, glow: [A.id, B.id], op: mv.op, move: mv };
}

// ---------- 計分（每關 100；錯一次 −5、卡死一次 −5、提示一次 −10；最低 40） ----------
export const SCORING = { full: 100, error: 5, deadEnd: 5, hint: 10, min: 40 };
export function levelScore({ errors = 0, deadEnds = 0, hints = 0 } = {}, S = SCORING) {
  return Math.max(S.min, S.full - errors * S.error - deadEnds * S.deadEnd - hints * S.hint);
}

export { LEVELS, KINDS };
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_RADICAL_MAKE_ENGINE_JS_CBAACACB1A

# math-practice-kit/assets/games/site/games/radical-make/index.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/radical-make/index.html")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/radical-make/index.html" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_RADICAL_MAKE_INDEX_HTML_585A38EDEF'
<!doctype html>
<html lang="zh-Hant">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>根式湊數</title>
  <meta name="description" content="八上根式運算（N-8-1）的單人闖關：每張數字卡用一次，兩兩合成，湊出目標數。">
  <link rel="stylesheet" href="../../shared/base.css">
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <header class="statusbar" aria-live="polite">
    <span class="brand">根式湊數</span>
    <span class="chip">本關 <b id="st-score">100</b> 分</span>
    <span class="chip">已過 <b id="st-cleared">0</b> 關</span>
    <span class="chip who" id="who"></span>
    <span class="mode-badge hidden" id="mode-badge" title="資料只存在這台裝置的瀏覽器">本機模式</span>
  </header>

  <main class="wrap">
    <section id="screen-start" class="screen panel narrow">
      <h1>根式湊數 <span class="mode-badge" id="ns-badge"></span></h1>
      <p class="muted">每張數字卡都要用到、只能用一次。點一張卡、一個運算、再點一張卡，兩張就會合成一張新卡；最後剩下的那張等於目標就過關。</p>
      <form id="start-form">
        <label for="player-input" id="id-label">暱稱（1～12 字，不要用真實姓名）</label>
        <input id="player-input" autocomplete="off" inputmode="text" maxlength="12" required>
        <button class="primary" id="start-btn" type="submit">進入關卡</button>
      </form>
    </section>

    <section id="screen-map" class="screen panel hidden">
      <h2>選關</h2>
      <p class="muted">過了一關才會打開下一關；過過的關可以重玩，每次的數字都不一樣。</p>
      <div class="levels" id="levels"></div>
    </section>

    <section id="screen-play" class="screen hidden">
      <div class="panel">
        <div class="p-title" id="p-title"></div>
        <div class="goal">目標 <b id="target"></b></div>
        <div class="items" id="items" aria-label="數字卡"></div>
        <div class="build" id="build" aria-live="polite"></div>
        <div class="ops" role="group" aria-label="運算">
          <button type="button" class="op" data-op="+" aria-label="加">+</button>
          <button type="button" class="op" data-op="-" aria-label="減">−</button>
          <button type="button" class="op" data-op="*" aria-label="乘">×</button>
          <button type="button" class="op" data-op="/" aria-label="除">÷</button>
        </div>
        <div class="choices hidden" id="choices" role="group" aria-label="選出這一步的結果"></div>
        <div class="feedback hidden" id="feedback" role="status"></div>
        <ol class="hints" id="hints"></ol>
        <div class="actions">
          <button type="button" id="undo-btn">退一步</button>
          <button type="button" id="reset-btn">重來這一關</button>
          <button type="button" id="hint-btn">提示</button>
          <button type="button" id="map-btn">選關</button>
        </div>
        <ol class="steps" id="steps" aria-label="做過的步驟"></ol>
      </div>
    </section>

    <section id="screen-done" class="screen panel hidden">
      <div id="done"></div>
      <div class="row end">
        <button type="button" id="again-btn">再玩一次</button>
        <button type="button" id="map2-btn">選關</button>
        <button type="button" class="primary" id="next-btn">下一關</button>
      </div>
    </section>
  </main>

  <div class="toast hidden" id="toast" role="alert"></div>
  <script type="module" src="app.js"></script>
</body>
</html>
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_RADICAL_MAKE_INDEX_HTML_585A38EDEF

# math-practice-kit/assets/games/site/games/radical-make/levels.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/radical-make/levels.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/radical-make/levels.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_RADICAL_MAKE_LEVELS_JS_F9C8F582CE'
// 根式湊數的關卡（資料＋出題模板）。邏輯在 engine.js。
// 新增關卡：在 LEVELS 加一筆。templates 裡每個函式用傳進來的 rng 出一組 {cards, answer}：
//   cards：卡片寫法（整數「6」、根式「√8」「2√3」），answer：用 [i] 指卡片的算式（運算只用 + - * / 和括號）。
//   引擎會用 answer 精確算出目標數、檢查目標夠「漂亮」、再用窮舉確認可解；不合格就重抽。
// focus：這一關刻意對準的誤解代碼（出題時優先挑「第一步就可能踩到」的牌組）。

const randInt = (rng, lo, hi) => lo + Math.floor(rng() * (hi - lo + 1));
const pick = (rng, arr) => arr[Math.floor(rng() * arr.length)];
const BASES = [2, 3, 5, 6, 7];
// √(s·i²)：s 無平方因數，i = 1 時就是 √s
const r = (s, i = 1) => `√${s * i * i}`;
function twoDistinct(rng, arr) {
  const a = pick(rng, arr);
  let b = pick(rng, arr);
  while (b === a) b = pick(rng, arr);
  return [a, b];
}

export const LEVELS = [
  {
    id: 1, title: '根式乘除（3 張）', note: '例：√2、√8、3 湊出 7', focus: [],
    strategy: '先找哪兩張根式相乘或相除會變成整數，剩下的整數最後再處理。',
    templates: [
      (rng) => { const s = pick(rng, BASES); const [i, j] = twoDistinct(rng, [1, 2, 3]); return { cards: [r(s, i), r(s, j), String(randInt(rng, 1, 9))], answer: `[0]*[1]${pick(rng, ['+', '-'])}[2]` }; },
      (rng) => { const s = pick(rng, BASES); const j = randInt(rng, 1, 2), t = randInt(rng, 2, 3); return { cards: [r(s, t * j), r(s, j), String(randInt(rng, 2, 9))], answer: `[0]/[1]${pick(rng, ['+', '*'])}[2]` }; },
      (rng) => { const s = pick(rng, BASES); return { cards: [String(randInt(rng, 2, 5)), r(s, randInt(rng, 2, 4)), r(s, 1)], answer: '[0]*[1]/[2]' }; },
    ],
  },
  {
    id: 2, title: '乘除湊整數（4 張）', note: '例：√2、√8、√3、√12 湊出 6', focus: [],
    strategy: '把四張卡分成兩組：每一組相乘或相除變成整數，再把兩個整數加減。',
    templates: [
      (rng) => { const [s1, s2] = twoDistinct(rng, BASES); const [i, j] = twoDistinct(rng, [1, 2, 3]); const k = randInt(rng, 1, 2), t = randInt(rng, 2, 3); return { cards: [r(s1, i), r(s1, j), r(s2, t * k), r(s2, k)], answer: `[0]*[1]${pick(rng, ['+', '-'])}[2]/[3]` }; },
      (rng) => { const [s1, s2] = twoDistinct(rng, BASES); const j = randInt(rng, 1, 2), t = randInt(rng, 2, 3); const [i, k] = twoDistinct(rng, [1, 2, 3]); return { cards: [r(s1, t * j), r(s1, j), r(s2, i), r(s2, k)], answer: `[0]/[1]${pick(rng, ['+', '*'])}[2]*[3]` }; },
    ],
  },
  {
    id: 3, title: '化簡再合併（同類方根）', note: '例：√2、√8、√18、2 湊出 10√2', focus: ['radicand_add', 'coef_into_root'],
    strategy: '先把 √8、√18 這類根式化成最簡根式，根號裡一樣（同類方根）才能把係數相加減。',
    templates: [
      (rng) => { const s = pick(rng, [2, 3, 5]); const a = randInt(rng, 1, 3), b = randInt(rng, 1, 4), c = randInt(rng, 1, 4); return { cards: [r(s, a), r(s, b), r(s, c), String(randInt(rng, 2, 3))], answer: '[0]+[3]*([1]+[2])' }; },
      (rng) => { const s = pick(rng, [2, 3, 5, 6]); const a = randInt(rng, 1, 3), b = randInt(rng, 1, 4), c = randInt(rng, 1, 4); return { cards: [r(s, a), r(s, b), r(s, c), String(randInt(rng, 2, 4))], answer: '[3]*[0]-[1]+[2]' }; },
      (rng) => { const s = pick(rng, BASES); const [a, b] = twoDistinct(rng, [2, 3, 4]); return { cards: [r(s, a), r(s, b), r(s, 1), String(randInt(rng, 2, 3))], answer: '([0]+[1])/[2]*[3]' }; },
    ],
  },
  {
    id: 4, title: '分母有理化', note: '例：√2、√18、2、√3 湊出 4√3（÷√3 要有理化）', focus: ['rationalize_forget'],
    strategy: '除以 √m 時，分子、分母同乘 √m（分母有理化）：分母會變成 m，分子多一個 √m。',
    templates: [
      (rng) => {
        const m = pick(rng, [2, 3, 5]); const s1 = pick(rng, BASES.filter((x) => x !== m)); const [i, j] = twoDistinct(rng, [1, 2, 3]);
        const x = s1 * i * j; const qs = []; for (let q = 1; q * m < x; q++) if (x - q * m <= 9) qs.push(q);
        if (!qs.length) return null;
        const q = pick(rng, qs);
        return { cards: [r(s1, i), r(s1, j), String(x - q * m), r(m, 1)], answer: '([0]*[1]-[2])/[3]' };
      },
      (rng) => { const m = pick(rng, [2, 3, 5, 6]); const q = randInt(rng, 1, 4); return { cards: [String(q * m), r(m, 1), String(randInt(rng, 2, 3)), r(m, randInt(rng, 2, 3))], answer: `[0]/[1]${pick(rng, ['+', '-'])}[2]*[3]` }; },
    ],
  },
  {
    id: 5, title: '乘法公式', note: '例：√5、√2、√5、√2 湊出 3', focus: ['radicand_add', 'cross_term_missing'],
    strategy: '想想乘法公式：(a + b)(a − b) = a² − b²、(a + b)² = a² + 2ab + b²、(a − b)² = a² − 2ab + b²。',
    templates: [
      (rng) => { const [a, b] = twoDistinct(rng, [2, 3, 5, 6, 7, 10]); const [x, y] = a > b ? [a, b] : [b, a]; return { cards: [`√${x}`, `√${y}`, `√${x}`, `√${y}`], answer: '([0]+[1])*([2]-[3])' }; },
      (rng) => { const [a, b] = twoDistinct(rng, [2, 3, 5, 6, 7]); return { cards: [`√${a}`, `√${b}`, `√${a}`, `√${b}`], answer: '([0]+[1])*([2]+[3])' }; },
      (rng) => { const k = randInt(rng, 2, 4); const a = pick(rng, [2, 3, 5, 6, 7, 10, 11].filter((v) => v < k * k)); return { cards: [String(k), `√${a}`, String(k), `√${a}`], answer: '([0]+[1])*([2]-[3])' }; },
      (rng) => { const [a, b] = twoDistinct(rng, [2, 3, 5, 6, 7]); return { cards: [`√${a}`, `√${b}`, `√${a}`, `√${b}`], answer: '([0]-[1])*([2]-[3])' }; },
    ],
  },
  {
    id: 6, title: '綜合挑戰', note: '每次從前面幾關的題型隨機出', focus: ['radicand_add', 'rationalize_forget', 'cross_term_missing', 'unlike_terms_merged'],
    strategy: '先看目標是整數、根式，還是「整數 + 根式」，再決定要用乘除、合併還是乘法公式。',
    templates: [], // 由下面補上第 2～5 關的模板
  },
];
LEVELS[5].templates = [2, 3, 4, 5].flatMap((id) => LEVELS[id - 1].templates);

// 誤解代碼 → 中文（留痕、結算都只用代碼分群）
export const KINDS = {
  radicand_add: '根號裡直接相加減（√a + √b 當成 √(a + b)）',
  unlike_terms_merged: '整數和根式硬合併成同一項',
  coef_into_root: '整數直接乘進根號裡（沒有先平方）',
  rationalize_forget: '分母有理化時忘了除以根號裡的數',
  cross_term_missing: '兩個多項式相乘漏了交叉項',
};
export const kindLabel = (k) => KINDS[k] || (k === 'other' ? '其他（未歸類）' : k);
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_RADICAL_MAKE_LEVELS_JS_F9C8F582CE

# math-practice-kit/assets/games/site/games/radical-make/radical.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/radical-make/radical.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/radical-make/radical.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_RADICAL_MAKE_RADICAL_JS_2BCBCC36E1'
// 根式的精確運算與最簡根式寫法（純函式，沒有 DOM）。
// 一個數寫成「有理數 × √m」的和：[{m, n, d}]，m 是無平方因數的正整數（m = 1 是有理數部分），
// n/d 是最簡分數（d > 0），依 m 由小到大排列。0 是空陣列。
// 除以多項的數用共軛逐一消去根號（每次消去一個質因數），所以 (√2 + √3) ÷ (√3 − √2) 也算得精確。
// 本檔為本 skill 自寫，不是從來源 repo 改寫（來源用浮點數判定）。

const gcd = (a, b) => { a = Math.abs(a); b = Math.abs(b); while (b) [a, b] = [b, a % b]; return a; };
const safe = (x) => { if (!Number.isSafeInteger(x)) throw new RangeError('數字太大'); return x; };

// k = out² × inside，inside 無平方因數
export function squareParts(k) {
  let out = 1, n = k;
  for (let f = 2; f * f <= n; f++) while (n % (f * f) === 0) { out *= f; n /= f * f; }
  return [out, n];
}
function norm(terms) {
  const byM = new Map();
  for (const t of terms) {
    if (!t.n) continue;
    const cur = byM.get(t.m);
    if (!cur) { byM.set(t.m, { n: t.n, d: t.d }); continue; }
    const n = safe(cur.n * t.d + t.n * cur.d), d = safe(cur.d * t.d);
    byM.set(t.m, { n, d });
  }
  const out = [];
  for (const [m, { n, d }] of byM) {
    if (!n) continue;
    const g = gcd(n, d) * (d < 0 ? -1 : 1);
    out.push({ m, n: n / g, d: d / g });
  }
  return out.sort((a, b) => a.m - b.m);
}
export const ZERO = Object.freeze([]);
export const rat = (n, d = 1) => norm([{ m: 1, n, d }]);
export function root(k) {
  if (!Number.isSafeInteger(k) || k < 0) throw new RangeError('根號裡要是非負整數');
  if (k === 0) return [];
  const [o, i] = squareParts(k);
  return [{ m: i, n: o, d: 1 }];
}
export const add = (x, y) => norm([...x, ...y]);
export const neg = (x) => x.map((t) => ({ ...t, n: -t.n }));
export const sub = (x, y) => add(x, neg(y));
export function mul(x, y) {
  const out = [];
  for (const t of x) for (const u of y) {
    const [o, i] = squareParts(safe(t.m * u.m));
    out.push({ m: i, n: safe(t.n * u.n * o), d: safe(t.d * u.d) });
  }
  return norm(out);
}
export const scale = (x, n, d = 1) => mul(x, rat(n, d));
function largestPrime(m) {
  let p = 1;
  for (let f = 2; f * f <= m; f++) while (m % f === 0) { p = f; m /= f; }
  return m > 1 ? Math.max(p, m) : p;
}
export function inv(x) {
  if (!x.length) throw new RangeError('不能除以 0');
  if (x.length === 1) {
    const { m, n, d } = x[0];
    return norm([{ m, n: d * Math.sign(n), d: safe(Math.abs(n) * m) }]);
  }
  const p = Math.max(...x.map((t) => largestPrime(t.m)));
  if (p === 1) return inv(norm(x)); // 都是有理數（不會發生，norm 會合併）
  // x = A + B√p，共軛 = A − B√p，x × 共軛 = A² − pB² 不再含 √p
  const conj = norm(x.map((t) => (t.m % p === 0 ? { ...t, n: -t.n } : t)));
  return mul(conj, inv(mul(x, conj)));
}
export const div = (x, y) => mul(x, inv(y));
export const isZero = (x) => x.length === 0;
export const eq = (x, y) => isZero(sub(x, y));
export const isRational = (x) => x.every((t) => t.m === 1);
export const isInteger = (x) => isRational(x) && (x.length === 0 || x[0].d === 1);
export const toNumber = (x) => x.reduce((s, t) => s + (t.n / t.d) * Math.sqrt(t.m), 0);
export const termCount = (x) => x.length;

// 卡片寫法 → 值：整數「6」「−3」、「√8」、「2√3」、分數「3/4」
export function parse(text) {
  const s = String(text).replace(/[−–]/g, '-').replace(/\s+/g, '');
  let m = /^(-?)(\d*)√(\d+)$/.exec(s);
  if (m) {
    const c = m[2] ? Number(m[2]) : 1;
    return scale(root(Number(m[3])), m[1] ? -c : c);
  }
  m = /^(-?\d+)(?:\/(\d+))?$/.exec(s);
  if (m) return rat(Number(m[1]), m[2] ? Number(m[2]) : 1);
  throw new Error(`看不懂的數字卡：${text}`);
}

// 卡片寫成「√n」（係數是 1 的單一根號）時回傳 n，否則 null（只看寫法，不化簡）
export function writtenRadicand(text) {
  const m = /^√(\d+)$/.exec(String(text).trim());
  return m ? Number(m[1]) : null;
}

// ---------- 最簡根式寫法 ----------
const MINUS = '−';
const lcm = (a, b) => (a / gcd(a, b)) * b;
function parts(x) {
  const D = x.reduce((L, t) => lcm(L, t.d), 1);
  const terms = x.map((t) => ({ m: t.m, c: (t.n * D) / t.d }));
  // 第一項是負的、後面有正的：把第一個正項搬到最前面（√5 − √2，不寫成 −√2 + √5）
  const k = terms[0]?.c < 0 ? terms.findIndex((t) => t.c > 0) : -1;
  if (k > 0) terms.unshift(...terms.splice(k, 1));
  return { D, terms };
}
// 純文字：3√2、5 + 2√6、−√2、2/3、(√10 + √15)/5
export function text(x) {
  if (!x.length) return '0';
  const { D, terms } = parts(x);
  const one = (c, m) => `${Math.abs(c) === 1 && m > 1 ? '' : Math.abs(c)}${m > 1 ? `√${m}` : ''}`;
  let numer = '';
  terms.forEach((t, i) => { numer += (i === 0 ? (t.c < 0 ? MINUS : '') : t.c < 0 ? ` ${MINUS} ` : ' + ') + one(t.c, t.m); });
  if (D === 1) return numer;
  if (terms.length === 1) return `${terms[0].c < 0 ? MINUS : ''}${one(terms[0].c, terms[0].m)}/${D}`;
  return `(${numer})/${D}`;
}
// HTML：根號上面有橫線、分數上下排（.frac 在 shared/base.css）
export function html(x) {
  if (!x.length) return '0';
  const { D, terms } = parts(x);
  const rad = (m) => `<span class="rt">√<span class="rad">${m}</span></span>`;
  const one = (c, m) => `${Math.abs(c) === 1 && m > 1 ? '' : Math.abs(c)}${m > 1 ? rad(m) : ''}`;
  const body = (list, signFirst) => list.map((t, i) => (i === 0 ? (t.c < 0 && signFirst ? MINUS : '') : t.c < 0 ? ` ${MINUS} ` : ' + ') + one(t.c, t.m)).join('');
  if (D === 1) return body(terms, true);
  if (terms.length === 1) return `${terms[0].c < 0 ? MINUS : ''}<span class="frac"><span>${one(terms[0].c, terms[0].m)}</span><span>${D}</span></span>`;
  return `<span class="frac"><span>${body(terms, true)}</span><span>${D}</span></span>`;
}
// 卡片原本的寫法（√8 保留成 √8）轉 HTML
export function cardHtml(t) {
  const safeText = String(t).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  return safeText.replace(/-/g, MINUS).replace(/√(\d+)/g, '<span class="rt">√<span class="rad">$1</span></span>');
}
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_RADICAL_MAKE_RADICAL_JS_2BCBCC36E1

# math-practice-kit/assets/games/site/games/radical-make/style.css
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/radical-make/style.css")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/radical-make/style.css" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_RADICAL_MAKE_STYLE_CSS_8DD2931523'
/* 根式湊數：手機 390px 不橫向捲動、觸控目標 ≥ 48px；色彩用 base.css 的 token（含深色模式） */
.statusbar {
  position: sticky; top: 0; z-index: 20; display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
  padding: 8px 16px; background: var(--panel); border-bottom: 1px solid var(--line); box-shadow: var(--shadow);
}
.statusbar .brand { font-weight: 700; margin-right: 4px; }
.chip { display: inline-flex; align-items: center; gap: 4px; padding: 4px 12px; border-radius: 999px; background: var(--bg); font-size: 15px; }
.chip b { font-size: 18px; }
.chip.who:empty { display: none; }
.narrow { max-width: 560px; margin: 24px auto; }
h1 { font-size: 26px; margin: 0 0 8px; }
h2 { font-size: 22px; margin: 0 0 12px; }
#start-form { display: grid; gap: 12px; }
#player-input { width: 100%; }
.row.end { justify-content: flex-end; margin-top: 12px; }

/* 根號：√ 後面的數字上面有一條橫線 */
.rt { white-space: nowrap; display: inline-flex; align-items: flex-end; line-height: 1.1; }
.rt > .rad { display: inline-block; border-top: .08em solid currentColor; padding: .04em .1em 0 .06em; margin-left: -.06em; line-height: 1.05; }
.frac { font-size: .9em; }

/* 選關 */
.levels { display: grid; gap: 10px; grid-template-columns: repeat(auto-fill, minmax(min(100%, 240px), 1fr)); }
.level { display: grid; gap: 4px; text-align: left; padding: 12px 14px; min-height: 88px; }
.level small { color: var(--muted); font-weight: 400; }
.lv-meta { font-size: 14px; color: var(--ok); font-weight: 600; }
.level.locked .lv-meta { color: var(--muted); }

/* 作答 */
.p-title { font-size: 15px; color: var(--muted); }
.goal { font-size: 22px; margin: 4px 0 12px; }
.goal b { font-size: 30px; margin-left: 6px; }
.items { display: flex; flex-wrap: wrap; gap: 10px; padding: 12px; border-radius: 12px; background: var(--bg); min-height: 84px; }
.item { min-width: 72px; min-height: 60px; font-size: 22px; padding: 6px 14px; box-shadow: 0 2px 0 var(--line); }
.item.is-result { border-color: var(--blue); background: var(--blue-soft); }
.item.sel-a, .item.sel-b { border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent); transform: translateY(-2px); }
.item.glow, .op.glow { animation: pulse 1s ease-in-out infinite; outline: 3px solid var(--warn); outline-offset: 2px; }
@keyframes pulse { 50% { outline-color: transparent; } }
.build { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin: 12px 0; font-size: 20px; }
.bslot { min-width: 56px; min-height: 44px; display: inline-flex; align-items: center; justify-content: center; padding: 4px 10px; border: 2px dashed var(--line); border-radius: 10px; color: var(--muted); font-size: 18px; }
.bslot.on { border-style: solid; border-color: var(--accent); color: var(--ink); font-size: 20px; }
.ops { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 8px; }
.op { font-size: 26px; min-height: 56px; padding: 4px; }
.op.on { background: var(--accent); border-color: var(--accent); color: #fff; }
.choices { margin-top: 12px; padding: 12px; border-radius: 12px; background: var(--blue-soft); }
.choices .q { margin: 0 0 8px; font-size: 20px; }
.choices .q .muted { font-size: 15px; }
.opts { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 130px), 1fr)); gap: 8px; }
.opt { font-size: 21px; min-height: 56px; }
.opt.tried { border-color: var(--red); background: var(--red-soft); color: var(--red); }
.cancel { margin-top: 8px; }
.feedback { margin-top: 12px; padding: 10px 14px; border-radius: 12px; font-size: 17px; }
.feedback.ok { background: var(--ok-soft); color: var(--ok); }
.feedback.err { background: var(--red-soft); color: var(--red); }
.feedback.warn, .feedback.info { background: var(--warn-soft); color: var(--warn); }
.hints { margin: 12px 0 0; padding-left: 0; list-style: none; display: grid; gap: 6px; font-size: 16px; }
.hints li { padding: 8px 12px; border-radius: 10px; background: var(--bg); }
.hints:empty, .steps:empty { display: none; }
.actions { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 8px; margin-top: 12px; }
.actions button { min-height: 52px; padding: 8px 6px; }
.steps { margin: 12px 0 0; padding-left: 1.4em; display: grid; gap: 4px; font-size: 17px; color: var(--muted); }

/* 過關 */
.rv-eq { font-size: 21px; font-weight: 700; overflow-wrap: anywhere; }
.rv-list { display: grid; gap: 6px; padding-left: 1.4em; }
.rv-total { font-size: 18px; }

@media (max-width: 520px) {
  .wrap { padding: 12px; }
  .actions { grid-template-columns: 1fr 1fr; }
  .item { font-size: 20px; min-width: 64px; padding: 6px 10px; }
  .goal b { font-size: 26px; }
}
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_RADICAL_MAKE_STYLE_CSS_8DD2931523

# math-practice-kit/assets/games/site/games/radical-make/content/index.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/radical-make/content/index.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/radical-make/content/index.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_RADICAL_MAKE_CONTENT_INDEX_JS_02B12C4B18'
// 給共用頁面（例如 my-log.html）查誤解代碼的中文名稱：它會載入 games/<代碼>/content/index.js 並呼叫 kindLabel。
// 關卡與代碼的主版本在 ../levels.js，這裡只轉出去，不要另寫一份。
export { kindLabel, KINDS, LEVELS } from '../levels.js';
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_RADICAL_MAKE_CONTENT_INDEX_JS_02B12C4B18

# math-practice-kit/assets/games/site/games/step-board/app.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/step-board/app.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/step-board/app.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_STEP_BOARD_APP_JS_BAD9B3301E'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
// T3 拖拉解題板：學生端（單人離線版）
// 網址參數：?ns=class（改用班級-座號，預設暱稱）、?content=內容 id（指定練習內容）、
//           ?mode=rule（每一步先選規則、再填下一行）、?debug=1（自動化測試用）
// 改寫自 math-game-templates（MIT, mathruffian-dot）：拿掉老師開房（?room=）的等待、倒數、時間到流程，只留自主練習；
// 「先選規則」模式的想法來自 math-classroom-kit 的步驟格鬥（MIT, Health Classroom Kit / Math Classroom Kit contributors），程式為重寫、不含對戰。
import { getBackend, logEvent } from '../../shared/backend.js';
import { parsePlayer, remember, recall, queryParam } from '../../shared/identity.js';
import {
  GAME_ID, mulberry32, newSeed, slotIds, emptyPlacement, checkStep, revealHint,
  placementText, stepScore, problemScore, cardById, uiPlacementForRule, shuffle,
} from './engine.js';
import { renderMath, plainMath, escapeHtml } from './render-math.js';
import { CONTENTS, getContent, DEFAULT_CONTENT, kindLabel } from './content/index.js';

const $ = (s) => document.querySelector(s);
const ns = queryParam('ns') === 'class' ? 'class' : 'demo'; // 自己在家玩：預設暱稱
const RULE_MODE = queryParam('mode') === 'rule';
const fixedContent = getContent(queryParam('content')) ? queryParam('content') : null;

const S = {
  be: null,
  player: null,
  contentId: fixedContent || DEFAULT_CONTENT,
  playing: false,
  score: 0, streak: 0, problemsDone: 0, stepsDone: 0,
  problem: null, seed: 0, problemNo: 0, problemStart: 0,
  stepIndex: 0, placement: {}, stepStart: 0, stepErrors: 0, hintLevel: 0,
  results: [], history: [],
  selected: null, wrong: new Set(), reveal: null,
  feedback: null,        // {type:'ok'|'err'|'info', html}
  ruleOk: true, ruleChoices: [],   // 先選規則模式：這一步的規則選對了沒、這一步的規則選項
};

// ---------- 小工具 ----------
function toast(msg, ms = 2200) {
  const t = $('#toast');
  t.textContent = msg;
  t.classList.remove('hidden');
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => t.classList.add('hidden'), ms);
}
function show(id) {
  for (const el of document.querySelectorAll('.screen')) el.classList.toggle('hidden', el.id !== id);
}
const content = () => getContent(S.contentId);
const step = () => S.problem?.steps[S.stepIndex];
const progKey = () => `prog:practice:${S.contentId}:${S.player}`;
const saveProgress = () => remember(GAME_ID, progKey(), { score: S.score, streak: S.streak, problemsDone: S.problemsDone, stepsDone: S.stepsDone });
function log(kind, payload) {
  logEvent({ game: GAME_ID, room: null, player: S.player, kind, payload });
}

// ---------- 開始畫面 ----------
function initStart() {
  $('#ns-badge').textContent = ns === 'demo' ? '暱稱登入' : '班級版';
  $('#id-label').textContent = ns === 'demo' ? '暱稱（1～12 字，不要用真實姓名）' : '班級-座號（例：715-08）';
  $('#player-input').placeholder = ns === 'demo' ? '例：數學小隊長' : '715-08';
  $('#player-input').value = recall(GAME_ID, `player:${ns}`) || '';
  const box = $('#content-picker');
  if (fixedContent) {
    box.innerHTML = `<p>練習內容：<b>${escapeHtml(content().title)}</b>　<span class="muted">${escapeHtml(content().unit)}</span></p>`;
  } else {
    box.innerHTML = '<p class="muted">選一個練習內容：</p>' + CONTENTS.map((c) => `
      <label class="pick"><input type="radio" name="content" value="${c.id}" ${c.id === S.contentId ? 'checked' : ''}>
        <span><b>${escapeHtml(c.title)}</b><br><small class="muted">${escapeHtml(c.unit)}</small></span></label>`).join('');
    box.addEventListener('change', (e) => { if (e.target.name === 'content') S.contentId = e.target.value; });
  }
  $('#start-form').addEventListener('submit', (e) => { e.preventDefault(); start(); });
  show('screen-start');
}

async function start() {
  const player = parsePlayer($('#player-input').value, ns);
  if (!player) { toast(ns === 'demo' ? '暱稱要 1～12 個字' : '請輸入 班級-座號，例如 715-08'); return; }
  S.player = player;
  remember(GAME_ID, `player:${ns}`, player);
  $('#who').textContent = player;
  $('#start-btn').disabled = true;
  try {
    S.be = await getBackend();
    $('#mode-badge').classList.toggle('hidden', S.be.mode !== 'local');
    restoreProgress();
    log('join', { content: S.contentId, ns, mode: 'practice' });
    beginPlay();
  } catch (err) {
    console.error(err);
    toast('連線失敗：' + (err.message || err));
    $('#start-btn').disabled = false;
  }
}
function restoreProgress() {
  const p = recall(GAME_ID, progKey());
  if (p) Object.assign(S, { score: p.score || 0, streak: p.streak || 0, problemsDone: p.problemsDone || 0, stepsDone: p.stepsDone || 0 });
}

// ---------- 出題與步驟 ----------
function beginPlay() {
  S.begun = true;
  S.playing = true;
  newProblem();
}
function newProblem() {
  S.seed = newSeed();
  S.problem = content().makeProblem(mulberry32(S.seed));
  S.problem.uid = `${S.contentId}:${S.seed}`;
  S.problemNo = S.problemsDone + 1;
  S.problemStart = Date.now();
  S.stepIndex = 0;
  S.results = [];
  S.history = [];
  S.feedback = null;
  startStep();
  show('screen-play');
}
function startStep() {
  S.placement = emptyPlacement(step());
  S.stepStart = Date.now();
  S.stepErrors = 0;
  S.hintLevel = 0;
  S.selected = null;
  S.wrong = new Set();
  S.reveal = null;
  S.ruleOk = !RULE_MODE;
  S.ruleChoices = RULE_MODE ? makeRuleChoices() : [];
  render();
}

// ---------- 先選規則模式（?mode=rule） ----------
// 規則清單：內容檔的 rules（規則 id → 名稱），沒有就用 stepLabels；這一步的正解：ruleOf(step.key) → step.rule → step.key。
const ruleNames = () => content().rules || content().stepLabels || {};
const ruleOfStep = (st) => (content().ruleOf ? content().ruleOf(st.key) : st.rule || st.key);
const ruleName = (id) => ruleNames()[id] || id;
function makeRuleChoices() {
  const right = ruleOfStep(step());
  const others = shuffle(Object.keys(ruleNames()).filter((id) => id !== right)).slice(0, 3);
  return shuffle([right, ...others]);
}
function pickRule(id) {
  if (!S.playing || S.ruleOk) return;
  const st = step();
  const right = ruleOfStep(st);
  const ok = id === right;
  log('rule_pick', { content: S.contentId, problemId: S.problem.uid, stepIndex: S.stepIndex, stepKey: st.key, pick: id, expected: right, ok, err: ok ? null : 'wrong_rule', errLabel: ok ? null : '選錯這一步的規則', errorsBefore: S.stepErrors });
  if (ok) {
    S.ruleOk = true;
    S.feedback = { type: 'ok', html: `規則對了：${escapeHtml(ruleName(id))}。接著把下一行填出來。` };
  } else {
    S.stepErrors++;
    S.streak = 0;
    S.feedback = { type: 'err', html: `<b>選錯這一步的規則</b>　「${escapeHtml(ruleName(id))}」不是這一步要做的事。對照上一行，想想要先處理什麼。` };
    saveProgress();
  }
  render();
}
const ruleLocked = () => RULE_MODE && !S.ruleOk;

// ---------- 卡片操作 ----------
function slotOf(cardId) {
  return Object.keys(S.placement).find((k) => S.placement[k] === cardId) || null;
}
function placeCard(cardId, slot) {
  if (!S.playing || !(slot in S.placement)) return;
  if (ruleLocked()) { toast('先選這一步要用的規則'); return; }
  const from = slotOf(cardId);
  if (from === slot) return;
  const occupant = S.placement[slot];
  if (from) S.placement[from] = occupant || null; // 從另一格拖過來：兩格交換
  S.placement[slot] = cardId;
  S.selected = null;
  S.wrong.delete(slot);
  if (from) S.wrong.delete(from);
  S.reveal = null;
  const text = (id) => plainMath(cardById(step(), id)?.text);
  log('card_move', { problemId: S.problem.uid, stepIndex: S.stepIndex, slot, card: text(cardId), action: 'in', from: from || undefined, replaced: occupant ? text(occupant) : undefined });
  render();
}
function removeCard(slot) {
  const id = S.placement[slot];
  if (!id) return;
  S.placement[slot] = null;
  S.wrong.delete(slot);
  log('card_move', { problemId: S.problem.uid, stepIndex: S.stepIndex, slot, card: plainMath(cardById(step(), id)?.text), action: 'out' });
  render();
}
function tapCard(cardId, fromSlot) {
  if (ruleLocked()) { toast('先選這一步要用的規則'); return; }
  if (fromSlot) {
    if (S.selected && S.selected !== cardId) placeCard(S.selected, fromSlot);
    else removeCard(fromSlot);
    return;
  }
  S.selected = S.selected === cardId ? null : cardId;
  render();
}
function tapSlot(slot) {
  if (S.selected) placeCard(S.selected, slot);
  else if (S.placement[slot]) removeCard(slot);
  else toast('先點一張卡片，再點這個空格；也可以直接把卡片拖進來');
}

// ---------- 拖拉（Pointer Events，iPad 可用） ----------
let drag = null;
// 放開卡片後，瀏覽器會補發一次 click；只擋「同一次按壓」補發的那一次，下一次按下就解除
let suppressClick = false;
let suppressTimer = 0;
document.addEventListener('pointerdown', () => { suppressClick = false; }, true);
function slotAt(x, y) {
  const hit = document.elementFromPoint(x, y)?.closest('[data-slot]');
  if (hit) return hit;
  // 容許手指稍微偏出格子
  let best = null, bestD = 28;
  for (const el of document.querySelectorAll('#screen-play [data-slot]')) {
    const r = el.getBoundingClientRect();
    const dx = Math.max(r.left - x, 0, x - r.right), dy = Math.max(r.top - y, 0, y - r.bottom);
    const dist = Math.hypot(dx, dy);
    if (dist < bestD) { bestD = dist; best = el; }
  }
  return best;
}
function endDrag() {
  if (!drag) return;
  drag.ghost?.remove();
  drag.el?.classList.remove('dragging');
  document.querySelectorAll('.slot.over').forEach((el) => el.classList.remove('over'));
  try { drag.el?.releasePointerCapture?.(drag.pid); } catch {}
  drag = null;
}
document.addEventListener('pointerdown', (e) => {
  if (!S.playing || drag) return;
  const el = e.target.closest('#screen-play [data-card]');
  if (!el || el.classList.contains('used')) return;
  if (e.pointerType === 'mouse' && e.button !== 0) return;
  drag = { id: el.dataset.card, from: el.dataset.from || null, el, x0: e.clientX, y0: e.clientY, pid: e.pointerId, moved: false, ghost: null, over: null };
  try { el.setPointerCapture(e.pointerId); } catch {}
  e.preventDefault();
});
document.addEventListener('pointermove', (e) => {
  if (!drag || e.pointerId !== drag.pid) return;
  const dx = e.clientX - drag.x0, dy = e.clientY - drag.y0;
  if (!drag.moved) {
    if (Math.hypot(dx, dy) < 8) return;
    drag.moved = true;
    const g = drag.el.cloneNode(true);
    g.className = 'card ghost';
    g.removeAttribute('data-card');
    g.removeAttribute('data-from');
    document.body.appendChild(g);
    drag.ghost = g;
    drag.el.classList.add('dragging');
  }
  const g = drag.ghost;
  g.style.transform = `translate(${e.clientX - g.offsetWidth / 2}px, ${e.clientY - g.offsetHeight / 2}px)`;
  const over = slotAt(e.clientX, e.clientY);
  if (over !== drag.over) {
    drag.over?.classList.remove('over');
    over?.classList.add('over');
    drag.over = over;
  }
  e.preventDefault();
}, { passive: false });
document.addEventListener('pointerup', (e) => {
  if (!drag || e.pointerId !== drag.pid) return;
  const d = { ...drag };
  endDrag();
  suppressClick = true;
  clearTimeout(suppressTimer);
  suppressTimer = setTimeout(() => { suppressClick = false; }, 400);
  if (d.moved) {
    const target = slotAt(e.clientX, e.clientY);
    if (target) placeCard(d.id, target.dataset.slot);
    else if (d.from) removeCard(d.from); // 從格子拖出去 = 取回
  } else tapCard(d.id, d.from);
});
document.addEventListener('pointercancel', endDrag);
window.addEventListener('blur', endDrag);
document.addEventListener('visibilitychange', () => { if (document.hidden) endDrag(); });

document.addEventListener('click', (e) => {
  if (suppressClick) { suppressClick = false; e.preventDefault(); return; }
  if (!S.playing) return;
  const cardEl = e.target.closest('#screen-play [data-card]');
  if (cardEl && e.detail === 0 && !cardEl.classList.contains('used')) { // 鍵盤操作
    tapCard(cardEl.dataset.card, cardEl.dataset.from || null);
    return;
  }
  const slotEl = e.target.closest('#screen-play [data-slot]');
  if (slotEl && !cardEl) tapSlot(slotEl.dataset.slot);
});
document.addEventListener('keydown', (e) => {
  const slotEl = e.target.closest?.('[data-slot]');
  if (slotEl && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); tapSlot(slotEl.dataset.slot); }
});

// ---------- 檢查、提示 ----------
function checkCurrent() {
  if (!S.playing) return;
  if (ruleLocked()) { toast('先選這一步要用的規則'); return; }
  const st = step();
  const res = checkStep(st, S.placement);
  const ms = Date.now() - S.stepStart;
  const base = {
    content: S.contentId, problemId: S.problem.uid, problemNo: S.problemNo, params: S.problem.params,
    stepIndex: S.stepIndex, stepKey: st.key, stepCount: S.problem.steps.length,
    placement: Object.fromEntries(Object.entries(placementText(st, S.placement)).map(([k, v]) => [k, v == null ? null : plainMath(v)])),
    ok: res.ok, kind: res.kind, wrongSlots: res.wrongSlots, hintLevel: S.hintLevel, errorsBefore: S.stepErrors, ms,
    errLabel: res.ok || res.kind === 'incomplete' ? null : kindLabel(res.kind, S.contentId),   // 給「我的誤解紀錄」顯示中文（本 skill 新增）
  };
  if (res.kind === 'incomplete') {
    log('step_check', base);
    S.wrong = new Set(res.wrongSlots);
    S.feedback = { type: 'info', html: '還有空格沒有放卡片。' };
    render();
    return;
  }
  if (!res.ok) {
    S.stepErrors++;
    S.streak = 0;
    log('step_check', base);
    S.wrong = new Set(res.wrongSlots);
    S.feedback = { type: 'err', html: `<b>${escapeHtml(kindLabel(res.kind, S.contentId))}</b>　${renderMath(res.feedback)}` };
    saveProgress();
    render();
    document.querySelector('.current-line')?.classList.add('shake');
    return;
  }
  const sc = stepScore({ errors: S.stepErrors, hintLevel: S.hintLevel });
  log('step_check', { ...base, stepScore: sc });
  S.score += sc;
  S.stepsDone++;
  S.streak = S.stepErrors === 0 && S.hintLevel === 0 ? S.streak + 1 : 0;
  S.results.push({ errors: S.stepErrors, hintLevel: S.hintLevel, score: sc, ms });
  S.history.push({ ...S.placement });
  saveProgress();
  S.stepIndex++;
  if (S.stepIndex >= S.problem.steps.length) return finishProblem();
  startStep();
  S.feedback = { type: 'ok', html: `上一步成立，+${sc} 分。繼續下一步！` };
  render();
}

function useHint() {
  if (!S.playing || S.hintLevel >= 3) return;
  S.hintLevel++;
  log('hint', { content: S.contentId, problemId: S.problem.uid, stepIndex: S.stepIndex, stepKey: step().key, level: S.hintLevel });
  if (S.hintLevel === 3) S.reveal = revealHint(step(), S.placement);
  render();
}

function finishProblem() {
  const ps = problemScore(S.results);
  S.score += ps.bonus;
  S.problemsDone++;
  S.playing = false;
  const errors = S.results.reduce((a, r) => a + r.errors, 0);
  const hints = S.results.reduce((a, r) => a + r.hintLevel, 0);
  log('problem_done', {
    content: S.contentId, problemId: S.problem.uid, problemNo: S.problemNo, params: S.problem.params,
    steps: S.problem.steps.length, errors, hints, ms: Date.now() - S.problemStart, score: ps.total, bonus: ps.bonus,
  });
  saveProgress();
  renderReview(ps, errors, hints);
  show('screen-review');
  updateStatus();
}

// ---------- 畫面 ----------
function cardHtml(card, { from = null } = {}) {
  const cls = ['card'];
  if (from) cls.push('in-slot');
  if (!from && S.selected === card.id) cls.push('selected');
  if (S.reveal && S.reveal.cardId === card.id && !from) cls.push('reveal');
  const tag = from ? 'span' : 'button';
  return `<${tag} ${tag === 'button' ? 'type="button"' : ''} class="${cls.join(' ')}" data-card="${card.id}" ${from ? `data-from="${from}"` : ''} aria-label="卡片 ${escapeHtml(plainMath(card.text))}"><span class="m">${renderMath(card.text)}</span></${tag}>`;
}
function slotHtml(st, slot, placement, live) {
  const id = placement[slot];
  const card = id ? cardById(st, id) : null;
  if (!live) return `<span class="slot done"><span class="m">${card ? renderMath(card.text) : '　'}</span></span>`;
  const cls = ['slot'];
  if (card) cls.push('filled');
  if (S.wrong.has(slot)) cls.push('wrong');
  if (S.reveal && S.reveal.slot === slot) cls.push('reveal');
  return `<span class="${cls.join(' ')}" data-slot="${slot}" role="button" tabindex="0" aria-label="空格${card ? '，目前放 ' + escapeHtml(plainMath(card.text)) : ''}">${card ? cardHtml(card, { from: slot }) : ''}</span>`;
}
function lineHtml(st, placement, live) {
  const tok = (t) => {
    if (t == null) return '';
    if (typeof t === 'string') return `<span class="tok">${renderMath(t)}</span>`;
    if (t.slot) return slotHtml(st, t.slot, placement, live);
    if (t.frac) return `<span class="frac line-frac"><span>${t.frac[0].map(tok).join('')}</span><span>${t.frac[1].map(tok).join('')}</span></span>`;
    if (t.text) return `<span class="tok">${renderMath(t.text)}</span>`;
    return '';
  };
  return st.line.map(tok).join('');
}

function render() {
  if (!S.problem) return;
  const p = S.problem;
  const st = step();
  $('#p-title').textContent = `${content().title}　第 ${S.problemNo} 題`;
  $('#p-stem').innerHTML = renderMath(p.stem);
  $('#p-figure').innerHTML = p.figure || '';
  $('#p-figure').classList.toggle('hidden', !p.figure);
  $('#board').innerHTML = p.layout?.type === 'longdiv' ? longdivHtml(p) + plainLinesHtml(p, true) : plainLinesHtml(p, false);
  $('#step-no').textContent = `第 ${S.stepIndex + 1} / ${p.steps.length} 步`;
  const locked = ruleLocked();
  // 先選規則模式：規則選對之前不顯示這一步的目標與鷹架（目標文字會洩漏規則）
  $('#step-goal').innerHTML = locked ? '下一行要用哪一個規則？' : renderMath(st.goal);
  $('#step-scaffold').innerHTML = st.scaffold && !locked ? renderMath(st.scaffold) : '';
  $('#step-scaffold').classList.toggle('hidden', !st.scaffold || locked);
  const rp = $('#rule-pick');
  rp.classList.toggle('hidden', !RULE_MODE);
  rp.innerHTML = !RULE_MODE ? '' : locked
    ? S.ruleChoices.map((id) => `<button type="button" class="rule-btn" data-rule="${escapeHtml(id)}">${escapeHtml(ruleName(id))}</button>`).join('')
    : `<span class="rule-chip">規則：${escapeHtml(ruleName(ruleOfStep(st)))}</span>`;
  $('#tray').classList.toggle('locked', locked);
  const fb = $('#feedback');
  fb.className = 'feedback' + (S.feedback ? ' ' + S.feedback.type : ' hidden');
  fb.innerHTML = S.feedback?.html || '';
  $('#tray').innerHTML = st.cards.map((c) => {
    if (slotOf(c.id)) return `<span class="card used" aria-hidden="true"><span class="m">${renderMath(c.text)}</span></span>`;
    return cardHtml(c);
  }).join('');
  $('#hints').innerHTML = (locked ? [] : st.hints.slice(0, S.hintLevel)).map((h, i) => `<li><b>提示 ${i + 1}</b>　${renderMath(h)}</li>`).join('');
  $('#hint-btn').disabled = S.hintLevel >= 3 || locked;
  $('#hint-btn').textContent = S.hintLevel >= 3 ? '提示已用完' : `提示（${S.hintLevel}/3）`;
  updateStatus();
}

// 第 j 步的放法：完成的步驟從 history 取，目前步驟用 placement
const placementFor = (j) => (j < S.history.length ? S.history[j] : S.placement);
const visibleStep = (j, all) => all || j < S.stepIndex || (j === S.stepIndex && !ruleLocked());
const isLive = (j, all) => !all && j === S.stepIndex && S.playing;

// 一般算式行：完成的步驟留在上方，目前步驟在下方
function plainLinesHtml(p, onlyNonGrid, all = false) {
  const rows = [];
  p.steps.forEach((st, j) => {
    if (!visibleStep(j, all)) return;
    if (onlyNonGrid && st.grid) return;
    const live = isLive(j, all);
    const placement = placementFor(j);
    rows.push(`<div class="line ${live ? 'current-line' : 'done-line'}">
      <span class="line-no">${j + 1}</span><span class="line-body">${lineHtml(st, placement, live)}</span></div>`);
  });
  return rows.join('');
}

// 直式版面
function longdivHtml(p, all = false) {
  const L = p.layout;
  const cols = L.cols;
  const cells = new Map(); // "row:col" -> html
  const rowBar = new Set();
  const rowCurrent = new Set();
  let maxRow = 0;
  L.dividend.forEach((t, c) => { if (t != null) cells.set(`0:${c}`, `<span class="tok">${renderMath(t)}</span>`); });
  const quotient = [];
  p.steps.forEach((st, j) => {
    if (!st.grid || !visibleStep(j, all)) return;
    const live = isLive(j, all);
    const placement = placementFor(j);
    if (st.grid.row === 'q') {
      quotient.push(lineHtml(st, placement, live));
      return;
    }
    const r = st.grid.row;
    maxRow = Math.max(maxRow, r);
    if (st.grid.bar) rowBar.add(r);
    if (live) rowCurrent.add(r);
    for (const t of st.line) {
      if (t && t.col != null) cells.set(`${r}:${t.col}`, t.slot ? slotHtml(st, t.slot, placement, live) : `<span class="tok">${renderMath(t.text || '')}</span>`);
    }
  });
  let html = `<div class="longdiv" style="--cols:${cols}">`;
  html += `<div class="ld-label"></div>${L.colLabels.map((l) => `<div class="ld-colhead">${renderMath(l)}</div>`).join('')}`;
  html += `<div class="ld-label"></div><div class="ld-quot" style="grid-column: span ${cols}"><span class="muted">商：</span>${quotient.join('<span class="ld-gap"></span>') || '<span class="muted">（還沒有）</span>'}</div>`;
  for (let r = 0; r <= maxRow; r++) {
    html += `<div class="ld-label">${r === 0 ? `<span class="tok">${renderMath(L.divisor)}</span><span class="ld-bracket">)</span>` : ''}</div>`;
    for (let c = 0; c < cols; c++) {
      const cls = ['ld-cell'];
      if (r === 0) cls.push('ld-dividend');
      if (rowBar.has(r)) cls.push('ld-bar');
      if (rowCurrent.has(r)) cls.push('ld-current');
      html += `<div class="${cls.join(' ')}">${cells.get(`${r}:${c}`) || ''}</div>`;
    }
  }
  return html + '</div>';
}

function renderReview(ps, errors, hints) {
  const p = S.problem;
  const lines = p.steps.map((st, j) => {
    const r = S.results[j];
    const tag = [r.errors ? `錯 ${r.errors} 次` : '一次成立', r.hintLevel ? `提示 ${r.hintLevel} 層` : ''].filter(Boolean).join('、');
    return `<li><div class="rv-goal">${j + 1}. ${renderMath(st.goal)}</div>
      <div class="rv-line">${lineHtml(st, S.history[j], false)}</div>
      <div class="rv-meta">+${r.score} 分（${tag}）</div></li>`;
  }).join('');
  $('#review').innerHTML = `
    <h2>完成！${renderMath(p.answerText || '')}</h2>
    <p class="muted">${renderMath(p.stem)}</p>
    ${p.layout?.type === 'longdiv' ? `<div class="rv-board">${longdivHtml(p, true)}</div>` : ''}
    <ol class="rv-list">${lines}</ol>
    <p class="rv-total">本題 <b>${ps.total}</b> 分${ps.bonus ? `（含零錯誤零提示加成 +${ps.bonus}）` : ''}　錯誤 ${errors} 次、提示 ${hints} 層</p>`;
}

function updateStatus() {
  $('#st-score').textContent = S.score;
  $('#st-streak').textContent = S.streak;
  $('#st-done').textContent = S.problemsDone;
  $('#st-time').textContent = '自主練習';
}

// ---------- 綁定 ----------
$('#check-btn').addEventListener('click', checkCurrent);
$('#hint-btn').addEventListener('click', useHint);
$('#clear-btn').addEventListener('click', () => {
  for (const slot of slotIds(step())) if (S.placement[slot]) removeCard(slot);
  S.feedback = null;
  render();
});
$('#next-btn').addEventListener('click', () => {
  S.playing = true;
  newProblem();
});
document.addEventListener('animationend', (e) => e.target.classList?.remove('shake'));
$('#rule-pick').addEventListener('click', (e) => { const b = e.target.closest('[data-rule]'); if (b) pickRule(b.dataset.rule); });

// ?debug=1：把狀態掛到 window.__stepBoard，供瀏覽器自動化測試讀取（正式上課不用加）
if (queryParam('debug') === '1') window.__stepBoard = { S, checkStep, placeCard, removeCard, checkCurrent, useHint, uiPlacementForRule, pickRule, ruleOfStep, RULE_MODE };

initStart();
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_STEP_BOARD_APP_JS_BAD9B3301E

# math-practice-kit/assets/games/site/games/step-board/engine.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/step-board/engine.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/step-board/engine.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_STEP_BOARD_ENGINE_JS_B8C25479C4'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
// T3 拖拉解題板：通用引擎（純邏輯，沒有 DOM，可用 node:test 測試）
//
// 題目資料結構（content 的 makeProblem(rng) 回傳）：
// {
//   id, title, stem, figure?,            // figure：SVG 字串，可省略
//   params,                             // 產生這題的參數（留痕用）
//   answer,                             // 最後答案（測試用，獨立重算比對）
//   layout?,                            // 省略 = 一般算式行；{type:'longdiv', ...} = 直式
//   steps: [{
//     key: 'move',                      // 穩定代碼（老師端統計「卡最久的步驟」用）
//     goal: '這一步要做什麼',
//     line: ['3x', {slot:'a'}, '=', {slot:'b'}, {frac:[[{slot:'n'}],[{slot:'d'}]]}],
//     cards: [{id, text, value, trap?}], // trap = 這張卡對準的誤解代碼（誘答卡才有）
//     accept: [{a:'c1', b:'c4'}, ...],   // 可接受的組合（等價寫法各列一組）
//     diagnose: [{when:{a:'c2'}, kind:'sign_not_flipped', feedback:'…', slots?:['a']}],
//     hints: ['層1方向', '層2關鍵關係', '層3幾乎給出一個槽'],
//     scaffold?: '顯示鷹架文字',
//     grid?: {row:'q'|0|1|…, bar?:true}  // 只有直式版面使用
//   }]
// }
// 內容檔建議用 buildStep(spec, rng)：以語意 key 寫卡片與規則，引擎洗牌並換成中性 id（c1、c2…），
// 避免從 DOM 屬性看出哪張是正解。

export const GAME_ID = 'step-board';

// ---------- 亂數 ----------
export function mulberry32(seed) {
  let a = seed >>> 0;
  return function rng() {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export const randInt = (rng, lo, hi) => lo + Math.floor(rng() * (hi - lo + 1));
export const pick = (rng, arr) => arr[Math.floor(rng() * arr.length)];
export const newSeed = () => (Math.random() * 2 ** 32) >>> 0;

export function shuffle(arr, rng = Math.random) {
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}
// 洗牌卡片（保留卡片內容，只換順序）
export const shuffleCards = (cards, rng = Math.random) => shuffle(cards, rng);

// ---------- 卡槽 ----------
export function walkLine(line, visit) {
  for (const tok of line || []) {
    if (tok && typeof tok === 'object' && tok.frac) {
      walkLine(tok.frac[0], visit);
      walkLine(tok.frac[1], visit);
    } else visit(tok);
  }
}
export function slotIds(step) {
  const ids = [];
  walkLine(step.line, (t) => { if (t && typeof t === 'object' && t.slot) ids.push(t.slot); });
  return ids;
}
export const emptyPlacement = (step) => Object.fromEntries(slotIds(step).map((id) => [id, null]));
export const cardById = (step, id) => step.cards.find((c) => c.id === id) || null;

const matches = (want, got) => (Array.isArray(want) ? want.includes(got) : want === got);

// ---------- 檢查一步 ----------
// placement：{slotId: cardId|null}
// 回傳 {ok, kind, feedback, wrongSlots}；kind='incomplete' 表示還有空格（不算錯誤）
export function checkStep(step, placement = {}) {
  const ids = slotIds(step);
  const missing = ids.filter((id) => !placement[id]);
  if (missing.length) {
    return { ok: false, kind: 'incomplete', feedback: '還有空格沒有放卡片。', wrongSlots: missing };
  }
  let best = null;
  for (const ans of step.accept) {
    const wrong = ids.filter((id) => ans[id] !== placement[id]);
    if (!best || wrong.length < best.length) best = wrong;
  }
  if (!best.length) return { ok: true, kind: 'ok', feedback: '這一步成立！', wrongSlots: [] };
  for (const rule of step.diagnose || []) {
    const hit = Object.entries(rule.when).every(([slot, want]) => matches(want, placement[slot]));
    if (hit) {
      return { ok: false, kind: rule.kind, feedback: rule.feedback, wrongSlots: rule.slots || Object.keys(rule.when) };
    }
  }
  return {
    ok: false,
    kind: step.fallbackKind || 'other',
    feedback: step.fallback || '這一行還不成立，對照上一行，再檢查紅框的格子。',
    wrongSlots: best,
  };
}

// 第三層提示：找出第一個放錯或空著的槽，以及應該放的卡（以第一組 accept 為準）
export function revealHint(step, placement = {}) {
  const ans = step.accept[0];
  for (const slot of slotIds(step)) {
    if (placement[slot] !== ans[slot]) return { slot, cardId: ans[slot] };
  }
  return null;
}

// 放好卡片後，把算式行轉成純文字（留痕、回顧用）
export function placementText(step, placement = {}) {
  const out = {};
  for (const slot of slotIds(step)) out[slot] = cardById(step, placement[slot])?.text ?? null;
  return out;
}

// ---------- 計分 ----------
// 完成一步才得分；提示扣分但不歸零；錯誤扣小分（有上限）；整題零錯零提示加成。
export const SCORING = {
  stepBase: 10,
  hintCost: [0, 2, 4, 6], // 用到第 n 層提示時的累計扣分
  errorCost: 1,
  errorCap: 3,
  stepMin: 3,
  cleanBonus: 5,
};
export function stepScore({ errors = 0, hintLevel = 0 } = {}, S = SCORING) {
  const hint = S.hintCost[Math.min(hintLevel, S.hintCost.length - 1)];
  const err = Math.min(errors * S.errorCost, S.errorCap);
  return Math.max(S.stepMin, S.stepBase - hint - err);
}
// results：[{errors, hintLevel}]（每步一筆）
export function problemScore(results, S = SCORING) {
  const steps = results.map((r) => stepScore(r, S));
  const clean = results.length > 0 && results.every((r) => !r.errors && !r.hintLevel);
  const bonus = clean ? S.cleanBonus : 0;
  return { steps, bonus, total: steps.reduce((a, b) => a + b, 0) + bonus };
}

// ---------- 內容作者工具 ----------
// spec：{key, goal, line, cards:[{key, text, value, trap?}], accept:[{slot:cardKey}],
//        diagnose:[{when:{slot:cardKey|[cardKey]}, kind, feedback, slots?}], hints, scaffold?, grid?}
export function buildStep(spec, rng = Math.random) {
  const order = shuffle(spec.cards, rng);
  const idOf = new Map(order.map((c, i) => [c.key, `c${i + 1}`]));
  const map = (k) => {
    if (Array.isArray(k)) return k.map(map);
    if (!idOf.has(k)) throw new Error(`step ${spec.key}: 找不到卡片 ${k}`);
    return idOf.get(k);
  };
  const mapObj = (o) => Object.fromEntries(Object.entries(o).map(([slot, k]) => [slot, map(k)]));
  const { cards, accept, diagnose = [], ...rest } = spec;
  return {
    ...rest,
    cards: order.map(({ key, ...c }) => ({ id: idOf.get(key), ...c })),
    accept: accept.map(mapObj),
    diagnose: diagnose.map((r) => ({ ...r, when: mapObj(r.when) })),
  };
}

// 檢查一題資料是否自洽；回傳問題清單（空陣列 = 通過）。測試與新增內容時都可用。
export function validateProblem(p) {
  const issues = [];
  const say = (i, msg) => issues.push(`第 ${i + 1} 步：${msg}`);
  if (!p || !Array.isArray(p.steps) || !p.steps.length) return ['沒有步驟'];
  p.steps.forEach((s, i) => {
    const slots = slotIds(s);
    const cardIds = new Set(s.cards.map((c) => c.id));
    if (!slots.length) say(i, '沒有卡槽');
    if (slots.length > 3) say(i, `卡槽 ${slots.length} 個，超過 3 個`);
    if (new Set(slots).size !== slots.length) say(i, '卡槽 id 重複');
    if (cardIds.size !== s.cards.length) say(i, '卡片 id 重複');
    const texts = s.cards.map((c) => c.text);
    if (new Set(texts).size !== texts.length) say(i, `卡片文字重複：${texts.join('、')}`);
    if (!s.accept?.length) say(i, '沒有 accept');
    if (!s.goal) say(i, '沒有 goal');
    if (!Array.isArray(s.hints) || s.hints.length !== 3) say(i, '提示必須剛好三層');
    for (const ans of s.accept || []) {
      for (const slot of slots) if (!cardIds.has(ans[slot])) say(i, `accept 缺少槽 ${slot} 或卡片不存在`);
      const used = slots.map((sl) => ans[sl]);
      if (new Set(used).size !== used.length) say(i, 'accept 同一張卡用了兩次（卡片只能用一次）');
      for (const id of used) if (s.cards.find((c) => c.id === id)?.trap) say(i, `誘答卡 ${id} 出現在 accept`);
    }
    for (const r of s.diagnose || []) {
      if (!r.kind || !r.feedback) say(i, '診斷規則缺 kind 或 feedback');
      for (const [slot, want] of Object.entries(r.when)) {
        if (!slots.includes(slot)) say(i, `診斷規則的槽 ${slot} 不存在`);
        for (const id of [].concat(want)) if (!cardIds.has(id)) say(i, `診斷規則的卡 ${id} 不存在`);
      }
    }
  });
  return issues;
}

// 畫面上做得到的放法（本 skill 新增）：每張卡最多放一格、每格都有卡，而且 checkStep 回報的正好是這條規則的 kind。
// 規則指定的空格從 when 裡挑，其他空格優先沿用各組 accept 的卡，再試其餘卡片。找不到就回傳 null，
// 代表這條規則在畫面上觸發不了（例如要把同一張卡放兩格、或一定會被排在前面的規則搶走），要改內容。
export function uiPlacementForRule(step, rule) {
  const slots = slotIds(step);
  const fixed = Object.keys(rule.when).filter((s) => slots.includes(s));
  const free = slots.filter((s) => !fixed.includes(s));
  const order = (slot) => {
    const ids = [];
    for (const a of step.accept) if (a[slot] && !ids.includes(a[slot])) ids.push(a[slot]);
    for (const c of step.cards) if (!ids.includes(c.id)) ids.push(c.id);
    return ids;
  };
  const pl = {};
  const used = new Set();
  const fill = (k) => {
    if (k === free.length) { const r = checkStep(step, pl); return !r.ok && r.kind === rule.kind; }
    for (const id of order(free[k])) {
      if (used.has(id)) continue;
      pl[free[k]] = id; used.add(id);
      if (fill(k + 1)) return true;
      used.delete(id);
    }
    delete pl[free[k]];
    return false;
  };
  const pick = (k) => {
    if (k === fixed.length) return fill(0);
    for (const id of [].concat(rule.when[fixed[k]])) {
      if (used.has(id)) continue;
      pl[fixed[k]] = id; used.add(id);
      if (pick(k + 1)) return true;
      used.delete(id);
    }
    delete pl[fixed[k]];
    return false;
  };
  return pick(0) ? { ...pl } : null;
}

// 讓某條診斷規則成立的放法：以第一組 accept 為底，覆蓋規則指定的槽（舊版測試用；可能把同一張卡放兩格）
export function placementForRule(step, rule) {
  const base = { ...step.accept[0] };
  for (const [slot, want] of Object.entries(rule.when)) base[slot] = [].concat(want)[0];
  return base;
}
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_STEP_BOARD_ENGINE_JS_B8C25479C4

# math-practice-kit/assets/games/site/games/step-board/index.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/step-board/index.html")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/step-board/index.html" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_STEP_BOARD_INDEX_HTML_D154B2C4A9'
<!doctype html>
<!-- 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md -->
<html lang="zh-Hant">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>拖拉解題板</title>
  <meta name="description" content="T3 拖拉建構解題板：一步一步拖卡片建立等式、代入、化簡，系統即時診斷誤解。">
  <link rel="stylesheet" href="../../shared/base.css">
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <!-- 浮動狀態列：分數、連續一次成立、完成題數（單人離線版：時間欄固定顯示「自主練習」） -->
  <header class="statusbar" aria-live="polite">
    <span class="brand">拖拉解題板</span>
    <span class="chip">分數 <b id="st-score">0</b></span>
    <span class="chip">連續一次成立 <b id="st-streak">0</b></span>
    <span class="chip">完成 <b id="st-done">0</b> 題</span>
    <span class="chip time">時間 <b id="st-time">自主練習</b></span>
    <span class="chip who" id="who"></span>
    <span class="mode-badge hidden" id="mode-badge" title="資料只存在這台裝置的瀏覽器">本機模式</span>
  </header>

  <main class="wrap">
    <!-- 開始 -->
    <section id="screen-start" class="screen panel narrow">
      <h1>拖拉解題板 <span class="mode-badge" id="ns-badge"></span></h1>
      <p class="muted">把卡片拖進空格（或先點卡片、再點空格），一步一步建立算式。每一步按「檢查這一步」，成立才往下。</p>
      <form id="start-form">
        <label for="player-input" id="id-label">班級-座號</label>
        <div class="row">
          <input id="player-input" autocomplete="off" inputmode="text" maxlength="12" required>
        </div>
        <div id="content-picker" class="picker"></div>
        <button class="primary" id="start-btn" type="submit">開始</button>
      </form>
    </section>

    <!-- 作答 -->
    <section id="screen-play" class="screen hidden">
      <div class="work">
        <div class="col-left panel">
          <div class="p-title" id="p-title"></div>
          <div class="p-stem" id="p-stem"></div>
          <div class="p-figure hidden" id="p-figure"></div>
          <div class="board" id="board" aria-label="解題板：完成的步驟保留在這裡"></div>
        </div>
        <div class="col-right panel">
          <div class="goal">
            <span class="step-no" id="step-no"></span>
            <div id="step-goal"></div>
            <div class="scaffold hidden" id="step-scaffold"></div>
          </div>
          <div class="rule-pick hidden" id="rule-pick" role="group" aria-label="這一步的規則"></div>
          <div class="feedback hidden" id="feedback" role="status"></div>
          <div class="tray" id="tray" aria-label="卡片"></div>
          <ol class="hints" id="hints"></ol>
          <div class="actions">
            <button type="button" id="hint-btn">提示（0/3）</button>
            <button type="button" id="clear-btn">清空這一步</button>
            <button type="button" id="check-btn" class="primary">檢查這一步</button>
          </div>
        </div>
      </div>
    </section>

    <!-- 一題完成：整題過程回顧 -->
    <section id="screen-review" class="screen panel hidden">
      <div id="review"></div>
      <div class="row end"><button type="button" class="primary" id="next-btn">下一題</button></div>
    </section>
  </main>

  <div class="toast hidden" id="toast" role="alert"></div>
  <script type="module" src="app.js"></script>
</body>
</html>
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_STEP_BOARD_INDEX_HTML_D154B2C4A9

# math-practice-kit/assets/games/site/games/step-board/render-math.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/step-board/render-math.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/step-board/render-math.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_STEP_BOARD_RENDER_MATH_JS_A83EC65077'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
// 數學記號渲染（純函式，瀏覽器與 node 測試都可用）
// 支援的寫法（題目、卡片、回饋、提示都可以用）：
//   [frac:分子|分母]  → 分數上下排列，例：[frac:3|4]、−[frac:x+1|2]
//   x^2、x^{10}        → 上標（平方、次方）
//   [seg:AB]           → 線段上橫線 AB
//   ASCII 減號 -        → 一律換成數學減號 −（所以 renderMath 只用在數學文字上）
// 三角形 △、角 ∠ 直接寫字元即可，例：△ABC、∠ABC（頂點順序依題意）。

const ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
export const escapeHtml = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ESC[c]);

const TOKEN = /\[(frac|seg):([^\]]*)\]/g;
const SUP = /\^(?:\{([^}]*)\}|(−?\d+|[a-zA-Z]))/g;

// 一般文字：跳脫 HTML、上標、減號
function inline(s) {
  return escapeHtml(s)
    .replace(/-/g, '−')
    .replace(SUP, (_, braced, simple) => `<sup>${braced ?? simple}</sup>`);
}

// 回傳 HTML 字串
export function renderMath(text) {
  const s = String(text ?? '');
  let out = '';
  let last = 0;
  for (const m of s.matchAll(TOKEN)) {
    out += inline(s.slice(last, m.index));
    if (m[1] === 'frac') {
      const [num, den = ''] = m[2].split('|');
      out += `<span class="frac"><span>${inline(num)}</span><span>${inline(den)}</span></span>`;
    } else {
      out += `<span class="overline">${inline(m[2])}</span>`;
    }
    last = m.index + m[0].length;
  }
  return out + inline(s.slice(last));
}

// 純文字（CSV、老師報表、無障礙標籤用）：分數寫成 a/b、上標用 ²³
const SUP_CHARS = { 0: '⁰', 1: '¹', 2: '²', 3: '³', 4: '⁴', 5: '⁵', 6: '⁶', 7: '⁷', 8: '⁸', 9: '⁹', '−': '⁻', '-': '⁻' };
export function plainMath(text) {
  return String(text ?? '')
    .replace(TOKEN, (_, type, body) => {
      if (type === 'seg') return `線段${body}`;
      const [num, den = ''] = body.split('|');
      const wrap = (t) => (/[+\-−\s]/.test(t.trim().replace(/^[−-]/, '')) ? `(${t})` : t);
      return `${wrap(num)}/${wrap(den)}`;
    })
    .replace(SUP, (_, braced, simple) => [...String(braced ?? simple)].map((c) => SUP_CHARS[c] ?? c).join(''));
}
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_STEP_BOARD_RENDER_MATH_JS_A83EC65077

# math-practice-kit/assets/games/site/games/step-board/style.css
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/step-board/style.css")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/step-board/style.css" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_STEP_BOARD_STYLE_CSS_C6D62457B7'
/* 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md */
/* T3 拖拉解題板：iPad 優先；色彩用 base.css 的 token（含深色模式） */

/* 浮動狀態列 */
.statusbar {
  position: sticky; top: 0; z-index: 20;
  display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
  padding: 8px 16px; background: var(--panel); border-bottom: 1px solid var(--line); box-shadow: var(--shadow);
}
.statusbar .brand { font-weight: 700; margin-right: 4px; }
.chip { display: inline-flex; align-items: center; gap: 4px; padding: 4px 12px; border-radius: 999px; background: var(--bg); font-size: 15px; }
.chip b { font-size: 18px; }
.chip.urgent { background: var(--red-soft); color: var(--red); }
.chip.who:empty { display: none; }

.narrow { max-width: 560px; margin: 24px auto; }
h1 { font-size: 26px; margin: 0 0 8px; }
h2 { font-size: 22px; margin: 0 0 12px; }
#start-form { display: grid; gap: 12px; }
#start-form #player-input { width: 100%; }  /* 只撐滿暱稱欄；原本寫 #start-form input 會把單選鈕也撐滿一整列 */
.picker { display: grid; gap: 8px; }
.pick { display: flex; gap: 12px; align-items: center; min-height: 56px; padding: 8px 12px; border: 1px solid var(--line); border-radius: 12px; cursor: pointer; }
.pick input { min-height: 24px; width: 24px; height: 24px; }
.btn { display: inline-flex; align-items: center; justify-content: center; text-decoration: none; }
.row.end { justify-content: flex-end; margin-top: 12px; }

/* 作答工作區：寬螢幕左右兩欄（題目＋解題板｜目標＋卡片），窄螢幕上下排 */
.work { display: grid; gap: 12px; }
@media (min-width: 900px) {
  .work { grid-template-columns: minmax(0, 1.25fr) minmax(320px, 1fr); align-items: start; }
  .col-right { position: sticky; top: 72px; }
}
.p-title { font-size: 14px; color: var(--muted); }
.p-stem { font-size: 22px; font-weight: 600; margin: 4px 0 12px; }
.p-figure svg { max-width: 100%; height: auto; }

/* 解題板：算式行 */
.board { display: grid; gap: 8px; }
.line { display: flex; gap: 10px; align-items: center; padding: 8px 10px; border-radius: 12px; font-size: 22px; }
.line-no { flex: none; width: 28px; height: 28px; border-radius: 50%; display: inline-grid; place-items: center; font-size: 14px; background: var(--bg); color: var(--muted); }
.line-body { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
.done-line { background: var(--ok-soft); }
.current-line { background: var(--blue-soft); outline: 2px solid var(--blue); }
.tok { white-space: nowrap; }
.line-frac > span { display: flex; justify-content: center; padding: 3px 4px; gap: 4px; }

/* 卡槽 */
.slot {
  display: inline-flex; align-items: center; justify-content: center;
  min-width: 76px; min-height: 56px; padding: 3px; border-radius: 12px;
  border: 2px dashed var(--muted); background: var(--panel); cursor: pointer; touch-action: manipulation;
  transition: background .12s, border-color .12s;
}
.slot.filled { border-style: solid; border-color: var(--blue); padding: 2px; }
.slot.over { border-color: var(--accent); background: var(--blue-soft); transform: scale(1.06); }
.slot.wrong { border-color: var(--red); background: var(--red-soft); border-style: solid; }
.slot.done { cursor: default; border: none; background: transparent; min-width: 0; min-height: 0; padding: 0 2px; font-weight: 700; }
.slot:focus-visible { outline: 3px solid var(--accent); outline-offset: 2px; }

/* 卡片 */
.tray { display: flex; flex-wrap: wrap; gap: 10px; padding: 12px; margin: 12px 0; border-radius: 12px; background: var(--bg); min-height: 80px; }
.card {
  display: inline-flex; align-items: center; justify-content: center;
  min-width: 68px; min-height: 56px; padding: 6px 14px;
  border: 2px solid var(--line); border-radius: 12px; background: var(--panel); color: var(--ink);
  font: inherit; font-size: 22px; font-weight: 600; box-shadow: 0 2px 0 var(--line);
  cursor: grab; touch-action: none; user-select: none; -webkit-user-select: none; -webkit-touch-callout: none;
}
.card.in-slot { min-width: 66px; min-height: 48px; box-shadow: none; border-color: transparent; background: var(--blue-soft); }
.card.selected { border-color: var(--accent); background: var(--blue-soft); transform: translateY(-3px); box-shadow: 0 4px 0 var(--accent); }
.card.used { opacity: .25; cursor: default; box-shadow: none; border-style: dashed; }
.card.dragging { opacity: .35; }
.card.ghost { position: fixed; left: 0; top: 0; z-index: 100; pointer-events: none; opacity: .92; box-shadow: 0 8px 20px rgba(0,0,0,.25); border-color: var(--accent); }
.card .frac, .slot .frac { font-size: .85em; }
/* 卡片與格子是 flex 容器，數學內容包在 .m 裡，上標才會正常上移 */
.m { display: inline; white-space: nowrap; }
sup { font-size: .65em; line-height: 0; }
.reveal { animation: pulse 1s ease-in-out infinite; outline: 3px solid var(--warn); outline-offset: 2px; }
@keyframes pulse { 50% { outline-color: transparent; } }

/* 目標、鷹架、回饋、提示 */
.goal { display: grid; gap: 6px; font-size: 19px; }
.step-no { font-size: 14px; color: var(--muted); }
.scaffold { font-size: 16px; padding: 8px 12px; border-radius: 10px; background: var(--warn-soft); }
.feedback { margin-top: 12px; padding: 10px 14px; border-radius: 12px; font-size: 17px; }
.feedback.ok { background: var(--ok-soft); color: var(--ok); }
.feedback.err { background: var(--red-soft); color: var(--red); }
.feedback.info { background: var(--warn-soft); color: var(--warn); }
.hints { margin: 0 0 12px; padding-left: 0; list-style: none; display: grid; gap: 6px; font-size: 16px; }
.hints li { padding: 8px 12px; border-radius: 10px; background: var(--bg); }
.hints:empty { display: none; }
.actions { display: grid; grid-template-columns: 1fr 1fr 1.4fr; gap: 8px; }
.actions button { min-height: 56px; }
.shake { animation: shake .35s; }
@keyframes shake { 25% { transform: translateX(-6px); } 75% { transform: translateX(6px); } }

/* 直式（多項式除法） */
.longdiv {
  display: grid; grid-template-columns: auto repeat(var(--cols), minmax(80px, 1fr));
  align-items: center; justify-items: center; font-size: 22px; row-gap: 4px; margin-bottom: 8px; overflow-x: auto;
}
.ld-colhead { font-size: 13px; color: var(--muted); }
.ld-label { justify-self: end; display: flex; align-items: center; gap: 2px; padding-right: 4px; white-space: nowrap; }
.ld-bracket { font-size: 34px; line-height: 1; font-weight: 300; }
.ld-quot { justify-self: stretch; display: flex; gap: 8px; align-items: center; min-height: 60px; padding: 0 6px; }
.ld-gap { width: 4px; }
.ld-cell { justify-self: stretch; display: flex; justify-content: center; align-items: center; min-height: 60px; }
.ld-dividend { border-top: 3px solid var(--ink); }
.ld-bar { border-top: 2px solid var(--ink); }
.ld-current { background: var(--blue-soft); }

/* 回顧 */
.rv-list { display: grid; gap: 10px; padding-left: 0; list-style: none; }
.rv-list li { padding: 10px 12px; border-radius: 12px; background: var(--bg); }
.rv-goal { font-size: 15px; color: var(--muted); }
.rv-line { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; font-size: 22px; }
.rv-meta { font-size: 14px; color: var(--ok); }
.rv-total { font-size: 18px; }
.rv-board { margin: 12px 0; }
.big-stats { display: flex; gap: 16px; justify-content: center; margin: 16px 0; }
.big-stats div { display: grid; text-align: center; padding: 12px 20px; border-radius: 12px; background: var(--bg); }
.big-stats b { font-size: 34px; }

@media (max-width: 520px) {
  .line, .rv-line, .longdiv { font-size: 19px; }
  .card { font-size: 20px; min-width: 60px; }
  .slot { min-width: 64px; }
  .actions { grid-template-columns: 1fr 1fr; }
  .actions #check-btn { grid-column: span 2; }
  .longdiv { grid-template-columns: auto repeat(var(--cols), minmax(64px, 1fr)); }
}

/* 先選規則模式（本 skill 新增） */
.rule-pick { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 8px; margin-top: 10px; }
.rule-btn { min-height: 52px; font-size: 17px; }
.rule-chip { display: inline-block; padding: 6px 12px; border-radius: 999px; background: var(--ok-soft); color: var(--ok); font-size: 15px; }
.tray.locked { opacity: .45; }
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_STEP_BOARD_STYLE_CSS_C6D62457B7

# math-practice-kit/assets/games/site/games/step-board/content/format.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/step-board/content/format.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/step-board/content/format.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_STEP_BOARD_CONTENT_FORMAT_JS_61B0333C4D'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
// 內容檔共用的數字與式子格式（輸出 render-math 記號：[frac:a|b]、x^2，減號一律用 −）

export const gcd = (a, b) => { a = Math.abs(a); b = Math.abs(b); while (b) [a, b] = [b, a % b]; return a || 1; };

// 有理數（分母恆正、已約分）
export function rat(n, d = 1) {
  if (d === 0) throw new Error('分母不可為 0');
  const s = d < 0 ? -1 : 1;
  const g = gcd(n, d);
  return { n: (s * n) / g, d: (s * d) / g };
}
export const ratEq = (a, b) => a.n === b.n && a.d === b.d;

// 整數：負號用 −
export const num = (n) => (n < 0 ? `−${-n}` : String(n));
// 帶正負號的整數：+5、−5
export const sgn = (n) => (n < 0 ? `−${-n}` : `+${n}`);
// 運算式中的「＋ 5」「− 5」（前後有空白）
export const op = (n) => (n < 0 ? `− ${-n}` : `+ ${n}`);

// 負數加括號：(−6)；正數不加
export const paren = (n) => (n < 0 ? `(−${-n})` : String(n));
// 運算式中的單項式「＋ 4x」「− 4x」
export const opTerm = (c, p) => `${c < 0 ? '−' : '+'} ${term(Math.abs(c), p)}`;

// 有理數文字：整數直接寫；分數用 [frac]，負號放在分數前
export function ratText(r) {
  if (r.d === 1) return num(r.n);
  return `${r.n < 0 ? '−' : ''}[frac:${Math.abs(r.n)}|${r.d}]`;
}

// 單項式 c·x^p；signed=true 時正數也寫 +
export function term(c, p, { signed = false } = {}) {
  const sign = c < 0 ? '−' : signed ? '+' : '';
  const a = Math.abs(c);
  const coef = p > 0 && a === 1 ? '' : String(a);
  const v = p === 0 ? '' : p === 1 ? 'x' : `x^${p}`;
  return sign + coef + v;
}

// 多項式（係數由高次到低次），例：[1, 0, -9] → x^2 − 9
export function polyText(coefs) {
  const deg = coefs.length - 1;
  const parts = [];
  coefs.forEach((c, i) => {
    if (c === 0) return;
    const p = deg - i;
    const t = term(Math.abs(c), p);
    if (!parts.length) parts.push((c < 0 ? '−' : '') + t);
    else parts.push(`${c < 0 ? '−' : '+'} ${t}`);
  });
  return parts.length ? parts.join(' ') : '0';
}

// 一次式 ax + b 的文字，例：3x + 5、−x − 7
export const linText = (a, b) => `${term(a, 1)} ${op(b)}`;

export const nonzero = (rng, lo, hi) => {
  for (;;) {
    const v = lo + Math.floor(rng() * (hi - lo + 1));
    if (v !== 0) return v;
  }
};
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_STEP_BOARD_CONTENT_FORMAT_JS_61B0333C4D

# math-practice-kit/assets/games/site/games/step-board/content/index.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/step-board/content/index.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/step-board/content/index.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_STEP_BOARD_CONTENT_INDEX_JS_18EE6228FE'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
// 內容清單：新增一個 content 檔後，在這裡加一行 import 並放進 CONTENTS。
// 網址 ?content=<id> 只接受這裡登記的 id。
import linearEquation from './linear-equation.js';
import proportion from './proportion.js';
import polyDivision from './poly-division.js';

export const CONTENTS = [linearEquation, proportion, polyDivision];
export const DEFAULT_CONTENT = CONTENTS[0].id;

export const getContent = (id) => CONTENTS.find((c) => c.id === id) || null;

// 誤解代碼與步驟代碼的中文名稱（老師端用；找不到就顯示代碼本身）
export function kindLabel(kind, contentId) {
  const c = getContent(contentId);
  if (c?.kinds?.[kind]) return c.kinds[kind];
  for (const x of CONTENTS) if (x.kinds?.[kind]) return x.kinds[kind];
  return kind === 'other' ? '其他（未歸類）' : kind;
}
export const stepLabel = (key, contentId) => getContent(contentId)?.stepLabels?.[key] || key;
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_STEP_BOARD_CONTENT_INDEX_JS_18EE6228FE

# math-practice-kit/assets/games/site/games/step-board/content/linear-equation.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/step-board/content/linear-equation.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/step-board/content/linear-equation.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_STEP_BOARD_CONTENT_LINEAR_EQUATION_JS_B89336C1A0'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
// 七上 解一元一次方程式：ax + b = cx + d
// 步驟：移項（x 項到左、常數到右）→ 合併同類項 → 係數化為 1（寫成分數再約到最簡）
// 卡片 value 的意義（測試會依此獨立驗算）：
//   第 1、2 步：{x: 係數} 代表含 x 的項；{k: 數} 代表常數項
//   第 3 步：{n, d} 有理數
import { buildStep, pick } from '../engine.js';
import { rat, ratText, num, sgn, op, paren, opTerm, term, linText, nonzero } from './format.js';

export const id = 'linear-equation';
export const title = '解一元一次方程式';
export const unit = '七上 一元一次方程式（移項、合併、係數化為 1）';

// 誤解代碼 → 中文說明（老師端長條圖用）
export const kinds = {
  sign_not_flipped: '移項沒有變號',
  unlike_terms: 'x 項與常數項放錯邊',
  combine_error: '合併同類項時正負號算錯',
  frac_inverted: '分數上下顛倒（常數 ÷ 係數寫反）',
  divide_wrong_object: '除以原本的係數，不是合併後的係數',
  sign_error: '最後結果正負號錯',
};

export const stepLabels = { move: '移項', combine: '合併同類項', divide: '係數化為 1' };

function tryMake(rng) {
  const A = pick(rng, [-6, -5, -4, -3, -2, 2, 3, 4, 5, 6]); // 合併後的 x 係數 a − c
  const c = nonzero(rng, -9, 9);
  const a = c + A;
  if (a === 0 || Math.abs(a) > 12) return null;
  const b = nonzero(rng, -15, 15);
  let K; // 合併後的常數 d − b
  if (rng() < 0.6) {
    const x = pick(rng, [-9, -8, -7, -6, -5, -4, -3, -2, 2, 3, 4, 5, 6, 7, 8, 9]);
    K = A * x;
  } else {
    K = nonzero(rng, -30, 30);
    if (K % A === 0) return null; // 這一支要非整數解
  }
  const d = b + K;
  if (d === 0 || Math.abs(d) > 45) return null;
  const X = rat(K, A);
  const inv = rat(A, K);
  const neg = rat(-X.n, X.d);

  const eq = `${linText(a, b)} = ${linText(c, d)}`;
  const xs = (n) => term(n, 1, { signed: true });

  const s1 = buildStep({
    key: 'move',
    goal: '移項：把含 x 的項移到等號左邊、常數移到右邊',
    scaffold: `原式 ${eq}；左邊留下 ${term(a, 1)}，右邊留下 ${num(d)}，空格放「搬過來的項」。`,
    line: [term(a, 1), { slot: 'a' }, '=', num(d), { slot: 'b' }],
    cards: [
      { key: 'mx', text: xs(-c), value: { x: -c } },
      { key: 'px', text: xs(c), value: { x: c }, trap: 'sign_not_flipped' },
      { key: 'mb', text: sgn(-b), value: { k: -b } },
      { key: 'pb', text: sgn(b), value: { k: b }, trap: 'sign_not_flipped' },
    ],
    accept: [{ a: 'mx', b: 'mb' }],
    diagnose: [
      { when: { a: ['mb', 'pb'] }, kind: 'unlike_terms', feedback: `左邊這格要放「含 x 的項」：是右邊的 ${term(c, 1)} 要搬過來，常數留在右邊。` },
      { when: { b: ['mx', 'px'] }, kind: 'unlike_terms', feedback: `右邊這格要放常數：是左邊的 ${sgn(b)} 要搬過去，x 項留在左邊。` },
      { when: { a: 'px' }, kind: 'sign_not_flipped', feedback: `右邊的 ${term(c, 1)} 移到左邊要變號，變成 ${xs(-c)}（等號兩邊同時${c > 0 ? '減' : '加'} ${term(Math.abs(c), 1)}）。` },
      { when: { b: 'pb' }, kind: 'sign_not_flipped', feedback: `左邊的 ${sgn(b)} 移到右邊要變號，變成 ${sgn(-b)}（等號兩邊同時${b > 0 ? '減' : '加'} ${Math.abs(b)}）。` },
    ],
    hints: [
      '把含 x 的項都搬到等號左邊、常數都搬到右邊。',
      '移項就是等號兩邊同時加上或減去同一個數，所以搬過去的項要變號。',
      `右邊的 ${term(c, 1)} 搬到左邊，會變成 ${xs(-c)}。`,
    ],
  }, rng);

  const wrongCoef = a + c;
  const cards2 = [
    { key: 'ca', text: term(A, 1), value: { x: A } },
    { key: 'ka', text: num(K), value: { k: K } },
    { key: 'kw', text: num(d + b), value: { k: d + b }, trap: 'combine_error' },
  ];
  if (wrongCoef !== 0) cards2.push({ key: 'cw', text: term(wrongCoef, 1), value: { x: wrongCoef }, trap: 'combine_error' });
  const s2 = buildStep({
    key: 'combine',
    goal: '合併同類項：左邊合成一個 x 項，右邊合成一個數',
    line: [{ slot: 'a' }, '=', { slot: 'b' }],
    cards: cards2,
    accept: [{ a: 'ca', b: 'ka' }, { a: 'ka', b: 'ca' }],
    diagnose: [
      ...(wrongCoef !== 0 ? [
        { when: { a: 'cw' }, kind: 'combine_error', feedback: `${term(a, 1)} ${opTerm(-c, 1)} 要連同正負號一起算：${num(a)} ${op(-c)} = ${num(A)}，不是 ${num(wrongCoef)}。` },
        { when: { b: 'cw' }, kind: 'combine_error', feedback: `${term(a, 1)} ${opTerm(-c, 1)} 要連同正負號一起算：${num(a)} ${op(-c)} = ${num(A)}，不是 ${num(wrongCoef)}。` },
      ] : []),
      { when: { b: 'kw' }, kind: 'combine_error', feedback: `${num(d)} ${op(-b)} 要連同正負號一起算，等於 ${num(K)}。` },
      { when: { a: 'kw' }, kind: 'combine_error', feedback: `${num(d)} ${op(-b)} 要連同正負號一起算，等於 ${num(K)}。` },
    ],
    hints: [
      '左邊兩個 x 項合併，右邊兩個數合併。',
      `x 的係數：${num(a)} ${op(-c)}；常數：${num(d)} ${op(-b)}。`,
      `左邊合併後是 ${term(A, 1)}。`,
    ],
  }, rng);

  const s3 = buildStep({
    key: 'divide',
    goal: '係數化為 1：兩邊同除以 x 的係數，寫成分數再約到最簡',
    line: ['x', '=', { frac: [[{ slot: 'n' }], [{ slot: 'd' }]] }, '=', { slot: 'r' }],
    cards: [
      { key: 'nK', text: num(K), value: rat(K) },
      { key: 'dA', text: num(A), value: rat(A) },
      { key: 'wa', text: num(a), value: rat(a), trap: 'divide_wrong_object' },
      { key: 'r', text: ratText(X), value: X },
      { key: 'ri', text: ratText(inv), value: inv, trap: 'frac_inverted' },
      { key: 'rn', text: ratText(neg), value: neg, trap: 'sign_error' },
    ],
    accept: [{ n: 'nK', d: 'dA', r: 'r' }],
    diagnose: [
      { when: { n: 'dA', d: 'nK' }, kind: 'frac_inverted', feedback: `${term(A, 1)} = ${num(K)}，x ＝ 常數 ÷ 係數：${num(K)} 在分子、${num(A)} 在分母。` },
      { when: { d: 'wa' }, kind: 'divide_wrong_object', feedback: `要除以合併後的係數 ${num(A)}，不是原本的 ${num(a)}。` },
      { when: { n: 'wa' }, kind: 'divide_wrong_object', feedback: `分子是合併後的常數 ${num(K)}；${num(a)} 是原本的係數，已經合併掉了。` },
      { when: { r: 'ri' }, kind: 'frac_inverted', feedback: '最後結果要等於左邊的分數：分子、分母不能對調。' },
      { when: { r: 'rn' }, kind: 'sign_error', feedback: `檢查正負號：${num(K)} ÷ ${paren(A)} 是${(K < 0) === (A < 0) ? '正' : '負'}數。` },
    ],
    hints: [
      '兩邊同除以 x 的係數，x 的係數就變成 1。',
      `${term(A, 1)} = ${num(K)}，所以 x ＝ ${num(K)} ÷ ${paren(A)}，寫成分數時分子放 ${num(K)}。`,
      `分母放 x 的係數 ${num(A)}，最後約到最簡。`,
    ],
  }, rng);

  return {
    id: `le-${a}-${b}-${c}-${d}`,
    title: '解一元一次方程式',
    stem: `解方程式：${eq}`,
    params: { a, b, c, d },
    answer: X,
    answerText: `x = ${ratText(X)}`,
    steps: [s1, s2, s3],
  };
}

export function makeProblem(rng = Math.random) {
  for (let i = 0; i < 500; i++) {
    const p = tryMake(rng);
    if (p && p.steps.every((s) => new Set(s.cards.map((c) => c.text)).size === s.cards.length)) return p;
  }
  throw new Error('linear-equation：產生題目失敗');
}

// 先選規則模式（?mode=rule）用：規則 id → 名稱；步驟 key 就是規則 id（本 skill 新增）
export const rules = { move: '移項', combine: '合併同類項', divide: '兩邊同除以 x 的係數', distribute: '分配律（去括號）', cross: '外項積＝內項積' };

export default { id, title, unit, kinds, stepLabels, makeProblem, rules };
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_STEP_BOARD_CONTENT_LINEAR_EQUATION_JS_B89336C1A0

# math-practice-kit/assets/games/site/games/step-board/content/poly-division.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/step-board/content/poly-division.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/step-board/content/poly-division.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_STEP_BOARD_CONTENT_POLY_DIVISION_JS_69B5AE1435'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
// 八上 多項式除法：一次式除二次式，(Ax² + Bx + C) ÷ (ax + d)，用直式
// 每一輪：商的下一項 → 乘回 → 相減得新餘式；被除式缺 x 項時先「補 0」（約一半的題目）
// 最後寫出商式與餘式。
// 卡片 value 的意義（測試會依此獨立驗算）：
//   單項式卡：{c: 係數, p: 次方}
//   最後一步：{poly: [係數由高次到低次]}
// 版面：layout.type = 'longdiv'（直式表格），每步的 grid.row 指出填在哪一列：
//   'q' = 商（橫線上方，靠左依序寫）；0 = 被除式；1、3 = 乘回；2、4 = 相減（上方有橫線）
import { buildStep, randInt } from '../engine.js';
import { num, sgn, term, polyText, nonzero } from './format.js';

export const id = 'poly-division';
export const title = '多項式除法（直式）';
export const unit = '八上 多項式的除法（一次式除二次式）';

export const kinds = {
  missing_term_as_one: '缺項誤以為係數是 1',
  missing_term_alignment: '缺項沒補 0，後面的項往前擠',
  quotient_degree: '商的次數錯（次方沒有相減）',
  quotient_sign: '商的正負號錯',
  quotient_coef: '商的係數沒有相除',
  exponent_rule: '乘回時次方沒有相加',
  product_sign: '乘回時正負號錯',
  distribution: '乘回時沒有乘到除式的每一項',
  subtract_sign: '相減沒有變號（算成相加）',
  bring_down_sign: '拉下來的項被改了正負號',
  subtract_order: '相減時上下對調',
  remainder_degree: '餘式次數還不小於除式就停',
  quotient_remainder_swap: '商式與餘式對調',
  quotient_incomplete: '商式只寫了一項',
};

// 步驟代碼 → 中文名稱（老師端「卡最久的步驟」用）
export const stepLabels = {
  pad_zero: '缺項補 0',
  quotient_1: '第 1 輪 商',
  multiply_1: '第 1 輪 乘回',
  subtract_1: '第 1 輪 相減',
  quotient_2: '第 2 輪 商',
  multiply_2: '第 2 輪 乘回',
  subtract_2: '第 2 輪 相減得餘式',
  result: '寫出商式與餘式',
};

const T = (c, p, signed = true) => ({ text: term(c, p, { signed }), value: { c, p } });
const K = (c) => ({ text: c === 0 ? '0' : sgn(c), value: { c, p: 0 } });

// 加入誘答卡：文字或數值和既有卡重複就不加（避免兩張看起來一樣的卡）
function withTraps(cards, traps) {
  const out = [...cards];
  for (const t of traps) {
    const same = out.some((c) => c.text === t.text || JSON.stringify(c.value) === JSON.stringify(t.value));
    if (!same) out.push(t);
  }
  return out;
}
const rulesFor = (cards, slot) => cards.filter((c) => c.trap).map((c) => ({ when: { [slot]: c.key }, kind: c.trap, feedback: c.why }));

function tryMake(rng) {
  const a = rng() < 0.7 ? 1 : 2;
  const d = nonzero(rng, -6, 6);
  const q1 = rng() < 0.8 ? randInt(rng, 1, 4) : -randInt(rng, 1, 3);
  const missing = rng() < 0.5;
  let q0;
  if (missing) {
    if ((d * q1) % a !== 0) return null;
    q0 = (-d * q1) / a;
  } else q0 = nonzero(rng, -6, 6);
  const r = rng() < 0.3 ? 0 : nonzero(rng, -6, 6);
  const A2 = a * q1;
  const B1 = a * q0 + d * q1;
  const C0 = d * q0 + r;
  if (!missing && B1 === 0) return null;
  if (C0 === 0 || Math.abs(q0) > 8 || Math.abs(C0) > 40 || Math.abs(B1) > 40) return null;
  if (B1 + d * q1 === 0) return null; // 「相減沒變號」的誘答會變成 0x，看不出差別

  const divisor = polyText([a, d]);
  const dividend = polyText([A2, B1, C0]);
  const lead = term(a, 1);
  const steps = [];

  if (missing) {
    steps.push(buildStep({
      key: 'pad_zero',
      goal: '寫直式：被除式依降冪排列，缺的 x 項補 0',
      grid: { row: 0 },
      line: [{ col: 1, slot: 'z' }],
      cards: [
        { key: 'ok', ...T(0, 1) },
        { key: 't1', ...T(1, 1), trap: 'missing_term_as_one' },
        { key: 't2', ...K(C0), trap: 'missing_term_alignment' },
      ],
      accept: [{ z: 'ok' }],
      diagnose: [
        { when: { z: 't1' }, kind: 'missing_term_as_one', feedback: `${dividend} 沒有 x 項，表示 x 項的係數是 0，要寫 +0x，不是 +x。` },
        { when: { z: 't2' }, kind: 'missing_term_alignment', feedback: `${sgn(C0)} 是常數項，要留在常數那一欄；x 那一欄空著要補 +0x，同次項才會上下對齊。` },
      ],
      hints: [
        '直式要讓同次項上下對齊，被除式從最高次排到常數。',
        `${dividend} 少了哪一次的項？少的那一項係數是多少？`,
        'x 那一欄放 +0x。',
      ],
    }, rng));
  }

  // 第 1 輪：商的第一項
  const q1Cards = withTraps([{ key: 'ok', ...T(q1, 1, false) }], [
    { key: 'deg', ...T(q1, 2, false), trap: 'quotient_degree', why: `${term(A2, 2)} ÷ ${lead}：係數相除、次方相減，x² ÷ x = x，所以是 x 的一次項。` },
    { key: 'neg', ...T(-q1, 1, false), trap: 'quotient_sign', why: `${term(A2, 2)} 和 ${lead} 同號還是異號？商的正負號要和「最高次項相除」一致。` },
    ...(a !== 1 ? [{ key: 'coef', ...T(A2, 1, false), trap: 'quotient_coef', why: `係數也要相除：${num(A2)} ÷ ${a} = ${num(q1)}。` }] : []),
  ]);
  steps.push(buildStep({
    key: 'quotient_1',
    goal: '第 1 輪：決定商的第一項',
    grid: { row: 'q' },
    line: [{ slot: 'q' }],
    cards: q1Cards,
    accept: [{ q: 'ok' }],
    diagnose: rulesFor(q1Cards, 'q'),
    hints: [
      '商的這一項＝目前最高次項 ÷ 除式的最高次項。',
      `算 ${term(A2, 2)} ÷ ${lead}：係數相除、次方相減。`,
      `商的第一項是 ${term(q1, 1)}。`,
    ],
  }, rng));

  // 第 1 輪：乘回
  const prod1 = [{ key: 'p2', ...T(A2, 2, false) }, { key: 'p1', ...T(d * q1, 1) }];
  const prod1Cards = withTraps(prod1, [
    { key: 'neg', ...T(-d * q1, 1), trap: 'product_sign', why: `${term(q1, 1)} × (${sgn(d)}) = ${term(d * q1, 1)}，注意正負號。` },
    { key: 'dist', ...K(d), trap: 'distribution', why: `${term(q1, 1)} 要乘到除式的每一項：${term(q1, 1)} × (${sgn(d)}) = ${term(d * q1, 1)}，不是照抄 ${sgn(d)}。` },
    { key: 'exp', ...T(A2, 1, false), trap: 'exponent_rule', why: `${term(q1, 1)} × ${lead}：x × x = x²，次方要相加。` },
  ]);
  steps.push(buildStep({
    key: 'multiply_1',
    goal: `第 1 輪：把商 ${term(q1, 1)} 乘回整個除式`,
    grid: { row: 1 },
    line: [{ col: 0, slot: 'a' }, { col: 1, slot: 'b' }],
    cards: prod1Cards,
    accept: [{ a: 'p2', b: 'p1' }],
    diagnose: [
      ...rulesFor(prod1Cards.filter((c) => c.key !== 'exp'), 'b'),
      ...rulesFor(prod1Cards.filter((c) => c.key === 'exp'), 'a'),
    ],
    hints: [
      '商的這一項要乘到除式的每一項，寫在同次項的欄位下面。',
      `${term(q1, 1)} × (${divisor})，分別算 ${term(q1, 1)} × ${lead} 與 ${term(q1, 1)} × (${sgn(d)})。`,
      `x² 那一欄放 ${term(A2, 2)}。`,
    ],
  }, rng));

  // 第 1 輪：相減
  const B1text = term(B1, 1, { signed: true });
  const sub1Cards = withTraps([{ key: 'r1', ...T(a * q0, 1) }, { key: 'r0', ...K(C0) }], [
    { key: 'add', ...T(B1 + d * q1, 1), trap: 'subtract_sign', why: `是「減」整個乘回式：${B1text} − (${term(d * q1, 1, { signed: true })}) = ${term(a * q0, 1, { signed: true })}，減負數要變加。` },
    { key: 'neg0', ...K(-C0), trap: 'bring_down_sign', why: `常數 ${sgn(C0)} 上面沒有東西要減，直接照原樣拉下來，正負號不變。` },
  ]);
  steps.push(buildStep({
    key: 'subtract_1',
    goal: '第 1 輪：上下相減，得到新的餘式（常數項拉下來）',
    grid: { row: 2, bar: true },
    line: [{ col: 1, slot: 'a' }, { col: 2, slot: 'b' }],
    cards: sub1Cards,
    accept: [{ a: 'r1', b: 'r0' }],
    diagnose: [
      ...rulesFor(sub1Cards.filter((c) => c.key === 'add'), 'a'),
      ...rulesFor(sub1Cards.filter((c) => c.key === 'neg0'), 'b'),
    ],
    hints: [
      '同一欄上下相減：上面減下面；最高次項會消掉。',
      `x 那一欄：${B1text} − (${term(d * q1, 1, { signed: true })})，減掉一個數＝加上它的相反數。`,
      `x 那一欄的結果是 ${term(a * q0, 1, { signed: true })}；常數 ${sgn(C0)} 直接拉下來。`,
    ],
  }, rng));

  // 第 2 輪：商的第二項
  const q0Cards = withTraps([{ key: 'ok', ...K(q0) }], [
    { key: 'deg', ...T(q0, 1), trap: 'quotient_degree', why: `${term(a * q0, 1)} ÷ ${lead}：x ÷ x = 1，這一項是常數，沒有 x。` },
    { key: 'neg', ...K(-q0), trap: 'quotient_sign', why: `${term(a * q0, 1)} ÷ ${lead}，看兩個係數同號還是異號。` },
    ...(a !== 1 ? [{ key: 'coef', ...K(a * q0), trap: 'quotient_coef', why: `係數也要相除：${num(a * q0)} ÷ ${a} = ${num(q0)}。` }] : []),
  ]);
  steps.push(buildStep({
    key: 'quotient_2',
    goal: '第 2 輪：餘式次數還不小於除式，繼續決定商的下一項',
    grid: { row: 'q' },
    line: [{ slot: 'q' }],
    cards: q0Cards,
    accept: [{ q: 'ok' }],
    diagnose: rulesFor(q0Cards, 'q'),
    hints: [
      '用新餘式的最高次項 ÷ 除式的最高次項。',
      `算 ${term(a * q0, 1)} ÷ ${lead}。`,
      `商的下一項是 ${sgn(q0)}。`,
    ],
  }, rng));

  // 第 2 輪：乘回
  const prod2Cards = withTraps([{ key: 'p1', ...T(a * q0, 1) }, { key: 'p0', ...K(d * q0) }], [
    { key: 'neg', ...K(-d * q0), trap: 'product_sign', why: `(${sgn(q0)}) × (${sgn(d)}) = ${sgn(d * q0)}：同號相乘得正、異號相乘得負。` },
    { key: 'dist', ...K(d), trap: 'distribution', why: `${sgn(q0)} 要乘到除式的每一項：(${sgn(q0)}) × (${sgn(d)}) = ${sgn(d * q0)}，不是照抄 ${sgn(d)}。` },
  ]);
  steps.push(buildStep({
    key: 'multiply_2',
    goal: `第 2 輪：把商 ${sgn(q0)} 乘回整個除式`,
    grid: { row: 3 },
    line: [{ col: 1, slot: 'a' }, { col: 2, slot: 'b' }],
    cards: prod2Cards,
    accept: [{ a: 'p1', b: 'p0' }],
    diagnose: rulesFor(prod2Cards, 'b'),
    hints: [
      '商的這一項要乘到除式的每一項。',
      `(${sgn(q0)}) × ${lead} 與 (${sgn(q0)}) × (${sgn(d)})。`,
      `x 那一欄放 ${term(a * q0, 1, { signed: true })}。`,
    ],
  }, rng));

  // 第 2 輪：相減得餘式
  const remCards = withTraps([{ key: 'r', ...K(r) }], [
    { key: 'add', ...K(C0 + d * q0), trap: 'subtract_sign', why: `是「減」：${sgn(C0)} − (${sgn(d * q0)}) = ${r === 0 ? '0' : sgn(r)}，減負數要變加。` },
    ...(r !== 0 ? [{ key: 'rev', ...K(-r), trap: 'subtract_order', why: `上面減下面：${sgn(C0)} − (${sgn(d * q0)})，不是下面減上面。` }] : []),
  ]);
  steps.push(buildStep({
    key: 'subtract_2',
    goal: '第 2 輪：上下相減，得到餘式',
    grid: { row: 4, bar: true },
    line: [{ col: 2, slot: 'a' }],
    cards: remCards,
    accept: [{ a: 'r' }],
    diagnose: rulesFor(remCards, 'a'),
    hints: [
      'x 那一欄相減會消掉；只剩常數那一欄要算。',
      `常數那一欄：${sgn(C0)} − (${sgn(d * q0)})。`,
      `餘式是 ${r === 0 ? '0' : num(r)}。`,
    ],
  }, rng));

  // 寫出結果
  const Q = polyText([q1, q0]);
  const resCards = withTraps([
    { key: 'Q', text: Q, value: { poly: [q1, q0] } },
    { key: 'R', text: num(r), value: { poly: [r] } },
  ], [
    { key: 'early', text: polyText([a * q0, C0]), value: { poly: [a * q0, C0] }, trap: 'remainder_degree', why: `${polyText([a * q0, C0])} 的次數和除式一樣是 1 次，還能再除；餘式的次數要小於除式。` },
    { key: 'part', text: term(q1, 1), value: { poly: [q1, 0] }, trap: 'quotient_incomplete', why: '商式是橫線上方「所有」商項合起來，兩輪各得到一項。' },
  ]);
  steps.push(buildStep({
    key: 'result',
    goal: '寫出結果：商式與餘式',
    scaffold: `驗算關係：被除式 ＝ 除式 × 商式 ＋ 餘式，且餘式次數 < 除式次數。`,
    line: ['商式 ＝', { slot: 'Q' }, '，餘式 ＝', { slot: 'R' }],
    cards: resCards,
    accept: [{ Q: 'Q', R: 'R' }],
    diagnose: [
      { when: { Q: 'R', R: 'Q' }, kind: 'quotient_remainder_swap', slots: ['Q', 'R'], feedback: '商式寫在橫線上方，餘式是最下面相減剩下、次數小於除式的那一列。' },
      ...rulesFor(resCards.filter((c) => c.key === 'early'), 'R'),
      ...rulesFor(resCards.filter((c) => c.key === 'part'), 'Q'),
    ],
    hints: [
      '商式在橫線上方，餘式在直式的最下面。',
      '餘式的次數要比除式小，才可以停。',
      `商式是 ${Q}。`,
    ],
  }, rng));

  for (const s of steps) for (const c of s.cards) delete c.why;

  return {
    id: `pd-${A2}_${B1}_${C0}-${a}_${d}`,
    title: '多項式除法（直式）',
    stem: `用直式計算：(${dividend}) ÷ (${divisor})`,
    params: { dividend: [A2, B1, C0], divisor: [a, d] },
    answer: { quotient: [q1, q0], remainder: r },
    answerText: `商式 ${Q}，餘式 ${num(r)}`,
    layout: {
      type: 'longdiv',
      cols: 3,
      colLabels: ['x^2', 'x', '常數'],
      divisor,
      dividend: [term(A2, 2), missing ? null : B1text, sgn(C0)],
    },
    steps,
  };
}

export function makeProblem(rng = Math.random) {
  for (let i = 0; i < 500; i++) {
    const p = tryMake(rng);
    if (p && p.steps.every((s) => new Set(s.cards.map((c) => c.text)).size === s.cards.length)) return p;
  }
  throw new Error('poly-division：產生題目失敗');
}

// 先選規則模式（?mode=rule）用：規則 id → 名稱；ruleOf 把步驟 key 對到規則 id（本 skill 新增）
export const rules = { pad: '缺項補 0', quotient: '最高次項相除得商', multiply: '商乘回除式', subtract: '上下相減', result: '寫出商式與餘式' };
export const ruleOf = (key) => (key === 'pad_zero' ? 'pad' : key.replace(/_\d+$/, ''));

export default { id, title, unit, kinds, stepLabels, makeProblem, rules, ruleOf };
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_STEP_BOARD_CONTENT_POLY_DIVISION_JS_69B5AE1435

# math-practice-kit/assets/games/site/games/step-board/content/proportion.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/step-board/content/proportion.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/games/step-board/content/proportion.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_STEP_BOARD_CONTENT_PROPORTION_JS_7FC926ECA6'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
// 七上 比例式求未知數：t0 : t1 = t2 : t3（x 可能在四個位置任一個）
// 步驟：外項積＝內項積（配對）→ 代入計算兩邊乘積 → 求 x（寫成分數再算出）
// 卡片 value 的意義（測試會依此獨立驗算）：
//   第 1 步：{v: 數值, pos: 這個數在比例式中的位置 0～3}
//   第 2 步：{v: 數值}
//   第 3 步：{n, d} 有理數
import { buildStep, pick, randInt, shuffle } from '../engine.js';
import { rat, ratText, num } from './format.js';

export const id = 'proportion';
export const title = '比例式求未知數';
export const unit = '七上 比與比例式（外項積＝內項積）';

export const kinds = {
  same_ratio_product: '把同一個比的前項、後項相乘配對',
  outer_inner_mixed: '外項與內項配錯（x 配到不對的數）',
  add_not_multiply: '外項、內項用相加而不是相乘',
  side_swap: '係數與乘積放反邊',
  frac_inverted: '分數上下顛倒（乘積 ÷ 係數寫反）',
  multiply_not_divide: '該除卻用乘',
};

export const stepLabels = { cross: '外項積＝內項積', product: '代入計算乘積', solve: '求 x' };

const PARTNER = [3, 2, 1, 0]; // 外項配外項（0↔3）、內項配內項（1↔2）
const MATE = [1, 0, 3, 2];    // 同一個比的另一項

function tryMake(rng) {
  const u = randInt(rng, 0, 3);
  const x = randInt(rng, 2, 15);
  const p = randInt(rng, 2, 9);
  const P = p * x;
  const divs = [];
  for (let m = 2; m * 2 <= P; m++) if (P % m === 0 && P / m !== m && P / m >= 2) divs.push(m);
  if (!divs.length) return null;
  const m = pick(rng, divs);
  const n = P / m;
  if (m > 60 || n > 60 || m === p || n === p) return null;
  const partner = PARTNER[u];
  const mate = MATE[u];
  const cross = [0, 1, 2, 3].find((i) => i !== u && i !== partner && i !== mate);
  const [vm, vc] = shuffle([m, n], rng); // 同一個比的另一項、剩下那一項
  const t = [];
  t[u] = 'x'; t[partner] = p; t[mate] = vm; t[cross] = vc;
  const show = (v) => (v === 'x' ? 'x' : num(v));
  const stem = `${show(t[0])} : ${show(t[1])} = ${show(t[2])} : ${show(t[3])}`;
  const outer = u === 0 || u === 3;
  const role = outer ? '外項' : '內項';
  const other = outer ? '內項' : '外項';

  // 第 1 步：外項積寫左邊、內項積寫右邊；x 那一邊只留一個槽給 x 的搭檔
  const xSide = u < partner ? ['x', '×', { slot: 'p' }] : [{ slot: 'p' }, '×', 'x'];
  const otherSide = [{ slot: 'm' }, '×', { slot: 'n' }];
  const line1 = outer ? [...xSide, '=', ...otherSide] : [...otherSide, '=', ...xSide];
  const s1 = buildStep({
    key: 'cross',
    goal: '外項積＝內項積：把數字放到正確的位置',
    scaffold: `${stem}　外項是最外面的兩項，內項是中間的兩項。`,
    line: line1,
    cards: [
      { key: 'kP', text: num(p), value: { v: p, pos: partner } },
      { key: 'kM', text: num(vm), value: { v: vm, pos: mate } },
      { key: 'kC', text: num(vc), value: { v: vc, pos: cross } },
    ],
    accept: [{ p: 'kP', m: 'kM', n: 'kC' }, { p: 'kP', m: 'kC', n: 'kM' }],
    diagnose: [
      { when: { p: 'kM' }, kind: 'same_ratio_product', slots: ['p'], feedback: `x 和 ${num(vm)} 在同一個比裡，同一個比的前項、後項不能配成一組；x 是${role}，要配另一個${role}。` },
      { when: { p: 'kC' }, kind: 'outer_inner_mixed', slots: ['p'], feedback: `x 是${role}，要和另一個${role} ${num(p)} 相乘；${num(vc)} 是${other}。` },
    ],
    hints: [
      '比例式中，外項的乘積等於內項的乘積。',
      `x 是${role}，先找出另一個${role}。`,
      `和 x 相乘的是 ${num(p)}。`,
    ],
  }, rng);

  const line2 = outer ? [{ slot: 'k' }, 'x', '=', { slot: 'v' }] : [{ slot: 'v' }, '=', { slot: 'k' }, 'x'];
  const s2 = buildStep({
    key: 'product',
    goal: '代入計算：算出兩邊的乘積',
    line: line2,
    cards: [
      { key: 'kp', text: num(p), value: { v: p } },
      { key: 'vP', text: num(P), value: { v: P } },
      { key: 'vs', text: num(m + n), value: { v: m + n }, trap: 'add_not_multiply' },
      { key: 'vw', text: num(p * vm), value: { v: p * vm }, trap: 'outer_inner_mixed' },
      { key: 'vr', text: num(p * vc), value: { v: p * vc }, trap: 'same_ratio_product' },
    ],
    accept: [{ k: 'kp', v: 'vP' }],
    diagnose: [
      { when: { k: 'vP', v: 'kp' }, kind: 'side_swap', feedback: `x 那一邊是 ${num(p)} × x，係數是 ${num(p)}；另一邊 ${num(m)} × ${num(n)} 才是乘積。` },
      { when: { v: 'vs' }, kind: 'add_not_multiply', feedback: `外項積、內項積都是「相乘」：${num(m)} × ${num(n)}，不是相加。` },
      { when: { v: 'vw' }, kind: 'outer_inner_mixed', feedback: `${num(p)} × ${num(vm)} 是一個${other}乘一個${role}，不是同一組；看上一行，另一邊是 ${num(m)} × ${num(n)}。` },
      { when: { v: 'vr' }, kind: 'same_ratio_product', feedback: `${num(p)} 和 ${num(vc)} 在同一個比裡，不是一組${role}或${other}；看上一行，另一邊是 ${num(m)} × ${num(n)}。` },
    ],
    hints: [
      '把上一行兩邊的乘法算出來。',
      `x 那一邊 ${num(p)} × x 寫成 ${num(p)}x；另一邊算 ${num(m)} × ${num(n)}。`,
      `${num(m)} × ${num(n)} = ${num(P)}。`,
    ],
  }, rng);

  const inv = rat(p, P);
  const s3 = buildStep({
    key: 'solve',
    goal: '求 x：兩邊同除以 x 的係數，寫成分數再算出',
    line: ['x', '=', { frac: [[{ slot: 'n' }], [{ slot: 'd' }]] }, '=', { slot: 'r' }],
    cards: [
      { key: 'nP', text: num(P), value: rat(P) },
      { key: 'dp', text: num(p), value: rat(p) },
      { key: 'r', text: num(x), value: rat(x) },
      { key: 'ri', text: ratText(inv), value: inv, trap: 'frac_inverted' },
      { key: 'rm', text: num(P * p), value: rat(P * p), trap: 'multiply_not_divide' },
    ],
    accept: [{ n: 'nP', d: 'dp', r: 'r' }],
    diagnose: [
      { when: { n: 'dp', d: 'nP' }, kind: 'frac_inverted', slots: ['n', 'd'], feedback: `${num(p)}x = ${num(P)}，x ＝ ${num(P)} ÷ ${num(p)}：乘積在分子、係數在分母。` },
      { when: { r: 'ri' }, kind: 'frac_inverted', feedback: '最後結果要等於左邊的分數，分子、分母不能對調。' },
      { when: { r: 'rm' }, kind: 'multiply_not_divide', feedback: `x 前面乘了 ${num(p)}，要「除以」${num(p)} 才會只剩 x。` },
    ],
    hints: [
      '兩邊同除以 x 的係數。',
      `${num(p)}x = ${num(P)}，所以 x ＝ ${num(P)} ÷ ${num(p)}。`,
      `分子放 ${num(P)}、分母放 ${num(p)}，再算出結果。`,
    ],
  }, rng);

  return {
    id: `pr-${t.join('_')}`,
    title: '比例式求未知數',
    stem: `求 x：${stem}`,
    params: { terms: t.map((v) => (v === 'x' ? 'x' : v)), u },
    answer: rat(x),
    answerText: `x = ${num(x)}`,
    steps: [s1, s2, s3],
  };
}

export function makeProblem(rng = Math.random) {
  for (let i = 0; i < 500; i++) {
    const p = tryMake(rng);
    if (p && p.steps.every((s) => new Set(s.cards.map((c) => c.text)).size === s.cards.length)) return p;
  }
  throw new Error('proportion：產生題目失敗');
}

// 先選規則模式（?mode=rule）用：規則 id → 名稱；步驟 key 就是規則 id（本 skill 新增）
export const rules = { cross: '外項積＝內項積', product: '代入並算出乘積', solve: '兩邊同除以 x 的係數', move: '移項', combine: '合併同類項' };

export default { id, title, unit, kinds, stepLabels, makeProblem, rules };
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_GAMES_STEP_BOARD_CONTENT_PROPORTION_JS_7FC926ECA6

# math-practice-kit/assets/games/site/shared/backend.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/shared/backend.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/shared/backend.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_SHARED_BACKEND_JS_571F4C0711'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
// 共用後端（單人離線版）：只保留本機模式（localStorage），不連任何伺服器、不需要金鑰。
// 改寫自 math-game-templates（MIT, mathruffian-dot）的 site/shared/backend.js：
//   拿掉 Cloudflare Worker 後端與 /api/health 偵測、房間（createRoom／getRoom／transact／subscribeRoom）與 BroadcastChannel，
//   事件清單加上筆數上限，避免長期使用後 localStorage 爆量。
// 遊戲只透過這支檔案存取資料；對外介面（getBackend、logEvent、flushPending）與原版相同。

// ---------- 本機模式（資料只存在這台裝置的這個瀏覽器） ----------
function localBackend() {
  const KEY = 'mg-local-db-v1';
  const MAX_EVENTS = 3000; // 同一個網址來源（例如 localhost:8000）底下所有遊戲共用這個上限
  const load = () => {
    try { return JSON.parse(localStorage.getItem(KEY)) || { events: [], scores: [] }; }
    catch { return { events: [], scores: [] }; }
  };
  const save = (db) => localStorage.setItem(KEY, JSON.stringify(db));
  let nextId = 1;

  return {
    mode: 'local',
    async logEvent(evt) {
      const db = load();
      db.events = (db.events || []).concat({ id: Date.now() * 100 + (nextId++ % 100), created_at: new Date().toISOString(), ...evt }).slice(-MAX_EVENTS);
      save(db);
    },
    async listEvents(game, room) { return (load().events || []).filter((e) => e.game === game && (!room || e.room === room)); },
    async submitScore(row) { const db = load(); db.scores = (db.scores || []).concat({ created_at: new Date().toISOString(), ...row }); save(db); },
    async topScores(game, limit = 20) { return (load().scores || []).filter((s) => s.game === game).sort((a, b) => b.score - a.score).slice(0, limit); },
  };
}

let backendPromise;
// 永遠是本機模式（原版會先試 /api/health，連不到才改用本機模式）
export function getBackend() {
  if (!backendPromise) backendPromise = Promise.resolve(localBackend());
  return backendPromise;
}

// 留痕：寫入失敗不擋遊戲，先存本機，之後自動補送
const PENDING = 'mg-pending-events';
export async function logEvent(evt) {
  const row = { ...evt, payload: { ...(evt.payload || {}), t: Date.now() } };
  try {
    const be = await getBackend();
    await be.logEvent(row);
    flushPending();
  } catch {
    try {
      const list = JSON.parse(localStorage.getItem(PENDING) || '[]');
      list.push(row);
      localStorage.setItem(PENDING, JSON.stringify(list.slice(-500)));
    } catch {}
  }
}
let flushing = false;
export async function flushPending() {
  if (flushing) return;
  flushing = true;
  try {
    const list = JSON.parse(localStorage.getItem(PENDING) || '[]');
    if (!list.length) return;
    const be = await getBackend();
    const left = [];
    for (const row of list) { try { await be.logEvent(row); } catch { left.push(row); } }
    localStorage.setItem(PENDING, JSON.stringify(left));
  } catch {} finally { flushing = false; }
}
window.addEventListener('online', flushPending);
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_SHARED_BACKEND_JS_571F4C0711

# math-practice-kit/assets/games/site/shared/base.css
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/shared/base.css")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/shared/base.css" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_SHARED_BASE_CSS_5A73A3F2C0'
/* 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md */
/* 共用基礎樣式：iPad 優先，觸控目標 ≥ 48px */
:root {
  --bg: #f6f4ee; --panel: #ffffff; --ink: #1f2430; --muted: #6b7280; --line: #d9d4c7;
  --red: #d64545; --red-soft: #fde8e8; --blue: #2f6fd6; --blue-soft: #e5eefc;
  --ok: #1f8a4c; --ok-soft: #e3f4ea; --warn: #b7791f; --warn-soft: #fdf3e1;
  --accent: #6b4fd8; --radius: 14px; --shadow: 0 2px 10px rgba(0,0,0,.08);
  --font: "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", system-ui, sans-serif;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --bg: #15171c; --panel: #1f232b; --ink: #eef0f4; --muted: #9aa3b2; --line: #343a46;
    --red-soft: #3a2224; --blue-soft: #1d2a40; --ok-soft: #173326; --warn-soft: #3a2e17;
  }
}
* { box-sizing: border-box; }
html, body { margin: 0; background: var(--bg); color: var(--ink); font-family: var(--font); font-size: 18px; line-height: 1.5; }
body { min-height: 100dvh; padding: env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left); -webkit-tap-highlight-color: transparent; }
.wrap { max-width: 1100px; margin: 0 auto; padding: 16px; }
.panel { background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); box-shadow: var(--shadow); padding: 16px; }
button, .btn { min-height: 48px; min-width: 48px; padding: 10px 18px; border-radius: 12px; border: 1px solid var(--line); background: var(--panel); color: var(--ink); font: inherit; font-weight: 600; cursor: pointer; touch-action: manipulation; }
button.primary { background: var(--accent); border-color: var(--accent); color: #fff; }
button:disabled { opacity: .45; cursor: not-allowed; }
input, select { min-height: 48px; padding: 8px 12px; border-radius: 10px; border: 1px solid var(--line); background: var(--panel); color: var(--ink); font: inherit; font-size: 18px; }
.row { display: flex; gap: 12px; flex-wrap: wrap; align-items: center; }
.muted { color: var(--muted); }
.hidden { display: none !important; }
.toast { position: fixed; left: 50%; bottom: 24px; transform: translateX(-50%); background: var(--ink); color: var(--bg); padding: 12px 20px; border-radius: 12px; z-index: 50; max-width: 90vw; }
.mode-badge { font-size: 13px; padding: 2px 10px; border-radius: 999px; background: var(--warn-soft); color: var(--warn); }
/* 數學記號：分數上下排列 */
.frac { display: inline-flex; flex-direction: column; align-items: center; vertical-align: middle; margin: 0 .15em; line-height: 1.1; }
.frac > span:first-child { border-bottom: 2px solid currentColor; padding: 0 .2em; }
/* math-practice-kit：用上框線而不是 text-decoration，手機換行時橫線才不會飄到上一行底下 */
.overline { text-decoration: none; display: inline-block; border-top: 1.5px solid currentColor; line-height: 1.15; padding-top: 1px; }
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_SHARED_BASE_CSS_5A73A3F2C0

# math-practice-kit/assets/games/site/shared/identity.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/shared/identity.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/shared/identity.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_SHARED_IDENTITY_JS_AA937BEBD9'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
// 學生身分：班級-座號（班級版）或暱稱（試玩版）。不收真實姓名。
export const CLASS_ID = /^(\d{3})-(\d{1,2})$/;

export function normalizeClassId(raw) {
  const m = String(raw || '').trim().replace(/[－—–_\s]/g, '-').match(CLASS_ID);
  return m ? `${m[1]}-${String(Number(m[2])).padStart(2, '0')}` : null;
}

export function normalizeNickname(raw) {
  const s = String(raw || '').trim().replace(/\s+/g, ' ');
  return s.length >= 1 && s.length <= 12 ? s : null;
}

// mode: 'class' | 'demo'
export function parsePlayer(raw, mode = 'class') {
  return mode === 'class' ? normalizeClassId(raw) : normalizeNickname(raw);
}

export function remember(game, key, value) {
  try { localStorage.setItem(`mg:${game}:${key}`, JSON.stringify(value)); } catch {}
}
export function recall(game, key) {
  try { return JSON.parse(localStorage.getItem(`mg:${game}:${key}`)); } catch { return null; }
}
export function forget(game, key) {
  try { localStorage.removeItem(`mg:${game}:${key}`); } catch {}
}

export function queryParam(name) {
  return new URLSearchParams(location.search).get(name);
}
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_SHARED_IDENTITY_JS_AA937BEBD9

# math-practice-kit/assets/games/site/shared/mylog.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/shared/mylog.js")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/site/shared/mylog.js" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_SHARED_MYLOG_JS_2A278319BF'
// 我的誤解紀錄（單人離線版）：讀這個網址來源底下所有遊戲寫進本機的事件，依「遊戲 × 誤解代碼」統計，匯出 JSON。
// 統計項目（誤解分布、各步首次正確率）的想法來自 math-game-templates（MIT, mathruffian-dot）的
// docs/data-and-report.md 第三節；下載檔案的寫法參考同一個 repo 的 site/shared/csv.js。程式為重寫。
// 用一般 <script> 載入（不是 module），所以雙擊用 file:// 開也能用；node 測試用 vm 執行。
// 匯出格式見 references/mistake-log.md；八型小遊戲內嵌的是同一段「核心」（MYLOG-CORE 之間），測試會比對兩邊一字不差。
(function (root) {
  'use strict';
  /* MYLOG-CORE START */
  const MYLOG_FORMAT = 'math-practice-kit/mistake-log';
  const MYLOG_VERSION = 1;
  // 一筆本機事件 → 一次作答；不是作答（加入、提示、移動卡片…）就回傳 null
  function mylogAttempt(e) {
    const p = (e && e.payload) || {};
    let ok = null;
    if (typeof p.ok === 'boolean') ok = p.ok;
    else if (typeof p.correct === 'boolean') ok = p.correct;
    else if (/_ok$/.test(e.kind || '')) ok = true;
    else if (/_fail$/.test(e.kind || '')) ok = false;
    if (ok === null || p.counted === false || p.kind === 'incomplete') return null;
    const code = ok ? null : String(p.err || (p.kind && p.kind !== 'ok' ? p.kind : '') || 'other');
    const item = p.problemId ?? p.item ?? p.puzzle ?? (p.level != null ? 'level:' + p.level : null) ?? p.content ?? null;
    const step = p.stepKey ?? p.step ?? (p.stepIndex != null ? p.stepIndex : null);
    const detail = {};
    for (const k of ['placement', 'tiles', 'answer', 'expected', 'pick', 'content', 'question']) if (p[k] !== undefined) detail[k] = p[k];
    return {
      game: String(e.game || 'unknown'),
      player: e.player ?? null,
      item: item == null ? null : String(item),
      step: step == null ? null : String(step),
      ok,
      code,
      label: p.errLabel || null,
      at: e.created_at || (p.t ? new Date(p.t).toISOString() : null),
      detail: Object.keys(detail).length ? detail : null,
    };
  }
  const mylogRate = (n, d) => (d ? Math.round((n / d) * 1000) / 1000 : null);
  // 作答清單 → 匯出物件。labels：{ 遊戲: { 代碼: 中文 } }，可省略
  function mylogSummarize(attempts, opts) {
    const o = opts || {};
    const labels = o.labels || {};
    const byGame = new Map();
    for (const a of attempts) {
      if (!byGame.has(a.game)) byGame.set(a.game, []);
      byGame.get(a.game).push(a);
    }
    const all = [];
    const games = [...byGame.keys()].sort().map((game) => {
      const list = byGame.get(game).slice().sort((x, y) => String(x.at).localeCompare(String(y.at)));
      all.push(...list);
      const firsts = new Map();
      for (const a of list) { const k = a.item + '|' + a.step; if (!firsts.has(k)) firsts.set(k, a); }
      const mistakes = new Map();
      for (const a of list) {
        if (a.ok) continue;
        let m = mistakes.get(a.code);
        if (!m) { m = { code: a.code, label: a.label || (labels[game] && labels[game][a.code]) || null, count: 0, first: a.at, last: a.at, items: new Map() }; mistakes.set(a.code, m); }
        m.count++; m.last = a.at;
        if (!m.label && a.label) m.label = a.label;
        const ik = a.item + '|' + a.step;
        if (!m.items.has(ik)) m.items.set(ik, { item: a.item, step: a.step, count: 0, example: a.detail });
        m.items.get(ik).count++;
      }
      const steps = new Map();
      for (const a of firsts.values()) {
        const k = a.step == null ? '' : a.step;
        if (!steps.has(k)) steps.set(k, { step: a.step, items: 0, firstTryCorrect: 0 });
        const s = steps.get(k); s.items++; if (a.ok) s.firstTryCorrect++;
      }
      const f = [...firsts.values()];
      return {
        game,
        players: [...new Set(list.map((a) => a.player).filter(Boolean))].sort(),
        range: { from: list[0].at, to: list[list.length - 1].at },
        attempts: list.length,
        correct: list.filter((a) => a.ok).length,
        firstTry: { items: f.length, correct: f.filter((a) => a.ok).length, rate: mylogRate(f.filter((a) => a.ok).length, f.length) },
        mistakes: [...mistakes.values()]
          .sort((a, b) => b.count - a.count || a.code.localeCompare(b.code))
          .map((m) => ({ code: m.code, label: m.label, count: m.count, first: m.first, last: m.last,
            items: [...m.items.values()].sort((a, b) => b.count - a.count).slice(0, 20) })),
        steps: [...steps.values()]
          .sort((a, b) => String(a.step).localeCompare(String(b.step), 'en', { numeric: true }))
          .map((s) => ({ step: s.step, items: s.items, firstTryCorrect: s.firstTryCorrect, rate: mylogRate(s.firstTryCorrect, s.items) })),
      };
    });
    const ats = all.map((a) => a.at).filter(Boolean).sort();
    return {
      format: MYLOG_FORMAT,
      version: MYLOG_VERSION,
      source: o.source || 'my-log',
      exportedAt: (o.now || new Date()).toISOString(),
      player: o.player ?? null,
      range: { from: ats[0] || null, to: ats[ats.length - 1] || null },
      games,
    };
  }
  // 下載檔名用本地日期：我的誤解紀錄-2026-11-28.json
  function mylogFileName(d) {
    const t = d || new Date();
    const z = (n) => String(n).padStart(2, '0');
    return '我的誤解紀錄-' + t.getFullYear() + '-' + z(t.getMonth() + 1) + '-' + z(t.getDate()) + '.json';
  }
  /* MYLOG-CORE END */

  const DB_KEY = 'mg-local-db-v1';
  function readEvents(storage) {
    try { return (JSON.parse(storage.getItem(DB_KEY)) || {}).events || []; } catch (e) { return []; }
  }
  // 從 localStorage 收集作答；filter：{ game, player, since(ISO) }
  function collect(storage, filter) {
    const f = filter || {};
    return readEvents(storage).map(mylogAttempt).filter((a) => a
      && (!f.game || a.game === f.game)
      && (!f.player || a.player === f.player)
      && (!f.since || (a.at && a.at >= f.since)));
  }
  function download(obj, doc) {
    const d = doc || root.document;
    const blob = new Blob([JSON.stringify(obj, null, 2)], { type: 'application/json' });
    const a = d.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = mylogFileName();
    d.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }
  root.MyLog = { FORMAT: MYLOG_FORMAT, VERSION: MYLOG_VERSION, attemptOf: mylogAttempt, summarize: mylogSummarize, fileName: mylogFileName, readEvents, collect, download };
})(typeof window !== 'undefined' ? window : globalThis);
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_SITE_SHARED_MYLOG_JS_2A278319BF

# math-practice-kit/assets/games/tests/chain-match/_packs.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/chain-match/_packs.mjs")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/chain-match/_packs.mjs" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_CHAIN_MATCH_PACKS_MJS_FDDAF780EA'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
// 三個內容包共用的檢查：plant() 必成立、plantTrap() 必不成立且計入、失敗結果格式完整
import assert from 'node:assert/strict';
import { mulberry32, validatePack, packDefaults } from '../../site/games/chain-match/engine.js';

export const N = 2000;

export function commonPackChecks(pack) {
  assert.deepEqual(validatePack(pack), []);
  const p = packDefaults(pack);
  const kinds = new Set();
  for (let s = 1; s <= N; s++) {
    const rng = mulberry32(s);
    const tiles = pack.plant(rng);
    assert.ok(tiles.length >= p.minLen && tiles.length <= p.maxLen, `${pack.id} seed ${s} plant 長度 ${tiles.length}`);
    const r = pack.check(tiles);
    assert.equal(r.ok, true, `${pack.id} seed ${s} plant 不成立：${tiles.map((t) => t.text).join(',')} → ${r.reason}`);
    assert.ok(r.gain > 0 && typeof r.summary === 'string');
    if (pack.canExtend) for (let k = 1; k < tiles.length; k++) assert.ok(pack.canExtend(tiles.slice(0, k)), `${pack.id} canExtend 剪掉了成立鏈的前綴`);
    // 隨機方塊組合：失敗必附 kind／reason／counted，且 kind 有登記
    const len = p.minLen + Math.floor(rng() * (p.maxLen - p.minLen + 1));
    const rand = Array.from({ length: len }, () => pack.makeTile(rng, {}));
    const rr = pack.check(rand);
    if (!rr.ok) {
      assert.ok(pack.misconceptions[rr.kind], `${pack.id} kind ${rr.kind} 沒有登記說明`);
      assert.equal(typeof rr.reason, 'string');
      assert.equal(typeof rr.counted, 'boolean');
      kinds.add(rr.kind);
    }
    if (pack.plantTrap) {
      const trap = pack.check(pack.plantTrap(rng));
      assert.equal(trap.ok, false, `${pack.id} seed ${s} 誘答鏈竟然成立`);
      assert.equal(trap.counted, true);
      kinds.add(trap.kind);
    }
  }
  return kinds;
}
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_CHAIN_MATCH_PACKS_MJS_FDDAF780EA

# math-practice-kit/assets/games/tests/chain-match/affix.test.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/chain-match/affix.test.mjs")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/chain-match/affix.test.mjs" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_CHAIN_MATCH_AFFIX_TEST_MJS_DB0B441479'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
// 英文內容包：構詞（錯誤否定字首必被判錯，且 reason 指出正確字首）
import test from 'node:test';
import assert from 'node:assert/strict';
import pack, { WORDS, NEG, PREFIXES, SUFFIXES, tileText, tagOf } from '../../site/games/chain-match/content/english/affix.js';
import { commonPackChecks } from './_packs.mjs';

const T = (...ms) => ms.map((m) => ({ text: tileText(m), value: m, tag: tagOf(m) }));

test('共通檢查：plant 必成立、誘答鏈必不成立', () => {
  const kinds = commonPackChecks(pack);
  assert.ok(kinds.has('wrong_prefix'));
});

test('單字表：沒有重複、拼字就是詞素直接相接、核心字至少 40 個', () => {
  assert.equal(new Set(WORDS.map((w) => w.parts.join('+'))).size, WORDS.length);
  assert.equal(new Set(WORDS.map((w) => w.word)).size, WORDS.length);
  assert.ok(WORDS.filter((w) => !w.coincidence).length >= 40);
  for (const w of WORDS) {
    assert.ok(w.parts.length >= 2 && w.parts.length <= 3, w.word);
    assert.match(w.word, /^[a-z]+$/);
    assert.ok(w.zh);
    assert.equal(pack.check(T(...w.parts)).ok, true, w.word);
  }
  // 不收需要改拼字的字
  for (const bad of ['happyness', 'happyly', 'possiblely', 'writeer', 'useer', 'politeer']) {
    assert.ok(!WORDS.some((w) => w.word === bad), bad);
  }
});

test('範例：un+happy、re+write、dis+agree、im+possible、care+ful、kind+ness、un+kind+ness', () => {
  for (const ms of [['un', 'happy'], ['re', 'write'], ['dis', 'agree'], ['im', 'possible'], ['care', 'ful'], ['kind', 'ness'], ['un', 'kind', 'ness']]) {
    const r = pack.check(T(...ms));
    assert.equal(r.ok, true, ms.join('+'));
    assert.equal(r.gain, ms.length >= 3 ? 4 : 2);
  }
});

test('錯誤否定字首：判 wrong_prefix 並指出正確字首', () => {
  const cases = [
    [['un', 'possible'], 'im', 'impossible'],
    [['un', 'polite'], 'im', 'impolite'],
    [['un', 'correct'], 'in', 'incorrect'],
    [['un', 'honest'], 'dis', 'dishonest'],
    [['in', 'happy'], 'un', 'unhappy'],
    [['dis', 'kind'], 'un', 'unkind'],
    [['un', 'agree'], 'dis', 'disagree'],
    [['un', 'polite', 'ly'], 'im', 'impolitely'],
  ];
  for (const [ms, right, word] of cases) {
    const r = pack.check(T(...ms));
    assert.equal(r.kind, 'wrong_prefix', ms.join('+'));
    assert.equal(r.counted, true);
    assert.equal(r.rightPrefix, right);
    assert.ok(r.reason.includes(`${right}-`) && r.reason.includes(word), r.reason);
  }
  // 每一個否定字首開頭的合法字，換成其他否定字首（若不是合法字）都要判 wrong_prefix
  for (const w of WORDS.filter((x) => x.neg)) {
    for (const n of NEG) {
      if (n === w.parts[0]) continue;
      const alt = [n, ...w.parts.slice(1)];
      if (WORDS.some((x) => x.parts.join('+') === alt.join('+'))) continue;
      assert.equal(pack.check(T(...alt)).kind, 'wrong_prefix', alt.join('+'));
    }
  }
});

test('巧合字不會被拿來當否定字首的建議（un+play 不建議 display）', () => {
  const r = pack.check(T('un', 'play'));
  assert.equal(r.kind, 'not_a_word');
  assert.equal(pack.check(T('dis', 'play')).ok, true);
});

test('order：字首放後面、字尾放前面', () => {
  const a = pack.check(T('happy', 'un'));
  assert.equal(a.kind, 'order'); assert.match(a.reason, /un- 要放在最前面/); assert.match(a.reason, /unhappy/);
  const b = pack.check(T('ness', 'kind'));
  assert.equal(b.kind, 'order'); assert.match(b.reason, /-ness 要接在字根後面/); assert.match(b.reason, /kindness/);
  assert.equal(pack.check(T('kind', 'un', 'ness')).kind, 'order');
});

test('not_a_word 與 short', () => {
  const y = pack.check(T('happy', 'ness'));
  assert.equal(y.kind, 'not_a_word'); assert.match(y.reason, /y/);
  assert.equal(pack.check(T('ful', 'ly')).kind, 'not_a_word', '沒有字根');
  assert.equal(pack.check(T('kind', 'help')).kind, 'not_a_word');
  assert.equal(pack.check(T('re', 'kind')).kind, 'not_a_word');
  const s = pack.check(T('kind'));
  assert.equal(s.kind, 'short'); assert.equal(s.counted, false);
});

test('方塊文字標出位置：字首 un-、字尾 -ful', () => {
  assert.equal(tileText('un'), 'un-');
  assert.equal(tileText('ful'), '-ful');
  assert.equal(tileText('kind'), 'kind');
  assert.ok(PREFIXES.every((p) => tagOf(p) === 'prefix'));
  assert.ok(SUFFIXES.every((s) => tagOf(s) === 'suffix'));
  // 從文字也能判斷（沒有 value 時）
  assert.equal(pack.check([{ text: 'un-' }, { text: 'kind' }]).ok, true);
});
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_CHAIN_MATCH_AFFIX_TEST_MJS_DB0B441479

# math-practice-kit/assets/games/tests/chain-match/engine.test.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/chain-match/engine.test.mjs")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/chain-match/engine.test.mjs" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_CHAIN_MATCH_ENGINE_TEST_MJS_404CDCABD1'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
// T7 盤面連線消除：引擎測試（相鄰、重複格、掉落補位、hasMove、洗牌後必有解、計分）
import test from 'node:test';
import assert from 'node:assert/strict';
import {
  GAME_ID, mulberry32, areAdjacent, validatePath, canAppend, emptyBoard, createBoard, findMove, hasMove,
  shuffleBoard, ensureMove, removeAndRefill, judge, applyResult, newStats, validatePack, randomPath, tilesOf,
} from '../../site/games/chain-match/engine.js';
import { PACKS, getPack, kindLabel, DEFAULT_PACK } from '../../site/games/chain-match/content/index.js';

const ratio = getPack('math/ratio');
const t = (n) => ({ id: Math.random(), text: String(n), value: n });

// 手工盤面：每格放數字（null 表示空）
function boardOf(rows) {
  const b = emptyBoard(rows[0].length, rows.length);
  rows.forEach((r, y) => r.forEach((v, x) => { b.grid[y][x] = v == null ? null : t(v); }));
  return b;
}

test('game id 合法', () => {
  assert.match(GAME_ID, /^[a-z0-9-]{2,40}$/);
  assert.equal(GAME_ID, 'chain-match');
});

test('8 方向相鄰判斷', () => {
  assert.equal(areAdjacent({ x: 1, y: 1 }, { x: 2, y: 2 }), true);
  assert.equal(areAdjacent({ x: 1, y: 1 }, { x: 1, y: 0 }), true);
  assert.equal(areAdjacent({ x: 1, y: 1 }, { x: 3, y: 1 }), false);
  assert.equal(areAdjacent({ x: 1, y: 1 }, { x: 1, y: 1 }), false);
});

test('鏈的合法性：重複格、不相鄰、空格、出界', () => {
  const b = boardOf([[2, 3, 4], [6, 1, null]]);
  assert.equal(validatePath(b, [{ x: 0, y: 0 }, { x: 1, y: 0 }, { x: 2, y: 0 }, { x: 1, y: 1 }]).ok, true);
  assert.equal(validatePath(b, [{ x: 0, y: 0 }, { x: 1, y: 0 }, { x: 0, y: 0 }]).why, 'repeat');
  assert.equal(validatePath(b, [{ x: 0, y: 0 }, { x: 2, y: 0 }]).why, 'not_adjacent');
  assert.equal(validatePath(b, [{ x: 1, y: 1 }, { x: 2, y: 1 }]).why, 'empty');
  assert.equal(validatePath(b, [{ x: 0, y: 0 }, { x: -1, y: 0 }]).why, 'out');
  assert.equal(canAppend(b, [{ x: 0, y: 0 }], { x: 1, y: 1 }), true);
  assert.equal(canAppend(b, [{ x: 0, y: 0 }], { x: 0, y: 0 }), false);
  assert.equal(canAppend(b, [{ x: 0, y: 0 }], { x: 2, y: 0 }), false);
  assert.equal(canAppend(b, [{ x: 0, y: 0 }, { x: 1, y: 0 }], { x: 2, y: 0 }, 2), false, 'maxLen');
});

test('judge：比例消除範例（經過盤面）', () => {
  const b = boardOf([[2, 3, 4, 6], [3, 2, 9, 6]]);
  const row0 = [0, 1, 2, 3].map((x) => ({ x, y: 0 }));
  const r = judge(ratio, b, row0);
  assert.equal(r.ok, true); assert.equal(r.gain, 2); assert.equal(r.len, 4);
  // 2 → 3 → 3 → 2：reversed
  const rev = judge(ratio, b, [{ x: 0, y: 0 }, { x: 1, y: 0 }, { x: 0, y: 1 }, { x: 1, y: 1 }]);
  assert.equal(rev.kind, 'reversed');
  const bad = judge(ratio, b, [{ x: 0, y: 0 }, { x: 2, y: 0 }]);
  assert.equal(bad.kind, 'invalid_path'); assert.equal(bad.counted, false);
});

test('掉落補位：上方方塊往下掉，新方塊補在上方，不自動連鎖', () => {
  const b = boardOf([[1, 2, 3], [4, 5, 6], [8, 9, 10]]);
  const ids = b.grid.map((r) => r.map((x) => x.id));
  const rng = mulberry32(5);
  // 測試用內容包：任何 2 格都成立（不會觸發洗牌）、補位不種鏈
  const stub = { ...ratio, minLen: 2, maxLen: 2, lenRule: null, refillPlantProb: 0, canExtend: () => true, check: () => ({ ok: true }) };
  const { board: nb, newCells, info } = removeAndRefill(stub, b, [{ x: 0, y: 2 }, { x: 1, y: 1 }], rng);
  assert.equal(info.shuffled, 0);
  // 第 0 欄：刪掉最底的 8 → 4 掉到底、1 掉到中間、頂端新方塊
  assert.equal(nb.grid[2][0].id, ids[1][0]);
  assert.equal(nb.grid[1][0].id, ids[0][0]);
  // 第 1 欄：刪掉中間的 5 → 2 掉到中間、9 不動
  assert.equal(nb.grid[2][1].id, ids[2][1]);
  assert.equal(nb.grid[1][1].id, ids[0][1]);
  // 第 2 欄不動
  for (let y = 0; y < 3; y++) assert.equal(nb.grid[y][2].id, ids[y][2]);
  assert.deepEqual(newCells.map((p) => `${p.x},${p.y}`).sort(), ['0,0', '1,0']);
  // 所有格都有方塊，原盤面沒被改動
  assert.ok(nb.grid.flat().every(Boolean));
  assert.equal(b.grid[2][0].value, 8);
});

test('hasMove：沒有任何可消除的鏈時回傳 false；洗牌／種鏈後必有解', () => {
  // 全部是 1 → 只能湊 1:1，沒有合法鏈
  const b = boardOf(Array.from({ length: 6 }, () => Array(8).fill(1)));
  assert.equal(hasMove(ratio, b), false);
  const info = ensureMove(ratio, b, mulberry32(3));
  assert.equal(info.replanted, true, '全部相同的數字洗牌也無解，必須種入新鏈');
  assert.equal(hasMove(ratio, b), true);
  const m = findMove(ratio, b);
  assert.equal(judge(ratio, b, m).ok, true);
});

test('洗牌只換位置不換內容', () => {
  const b = createBoard(ratio, mulberry32(11));
  const before = b.grid.flat().map((x) => x.id).sort();
  shuffleBoard(mulberry32(12), b);
  assert.deepEqual(b.grid.flat().map((x) => x.id).sort(), before);
});

test('randomPath 產生相鄰、不重複、在允許集合內的路徑', () => {
  const b = emptyBoard(8, 6);
  for (let s = 1; s <= 300; s++) {
    const rng = mulberry32(s);
    const allowed = new Set([0, 1, 2, 3, 8, 9, 10, 11]);
    const p = randomPath(rng, b, 4, allowed);
    assert.ok(p);
    for (const q of p) assert.ok(allowed.has(q.y * 8 + q.x));
    for (let i = 1; i < p.length; i++) assert.ok(areAdjacent(p[i - 1], p[i]));
    assert.equal(new Set(p.map((q) => q.y * 8 + q.x)).size, 4);
  }
});

test('每個內容包：介面完整、2000 個固定種子盤面全部 hasMove 為真', () => {
  for (const pack of PACKS) {
    assert.deepEqual(validatePack(pack), [], pack.id);
    for (let s = 1; s <= 2000; s++) {
      const b = createBoard(pack, mulberry32(s));
      assert.ok(b.grid.flat().every(Boolean), `${pack.id} seed ${s} 有空格`);
      const m = findMove(pack, b);
      assert.ok(m, `${pack.id} seed ${s} 無解`);
      assert.equal(judge(pack, b, m).ok, true);
    }
  }
});

test('每個內容包：連續消除 300 次，每次補位後都仍有解', () => {
  for (const pack of PACKS) {
    const rng = mulberry32(99);
    let b = createBoard(pack, rng);
    for (let i = 0; i < 300; i++) {
      const m = findMove(pack, b, { rng });
      assert.ok(m, `${pack.id} 第 ${i} 次找不到鏈`);
      const res = judge(pack, b, m);
      assert.equal(res.ok, true);
      ({ board: b } = removeAndRefill(pack, b, m, rng));
      assert.ok(b.grid.flat().every(Boolean));
      assert.ok(hasMove(pack, b), `${pack.id} 第 ${i} 次補位後無解`);
    }
  }
});

test('計分：鏈長−2、連擊倍率、失敗 −1 不低於 0、不計入的不扣分', () => {
  let s = newStats();
  let r = applyResult(s, { ok: true, len: 4 }); s = r.stats;
  assert.equal(r.points, 2); assert.equal(s.combo, 1);
  r = applyResult(s, { ok: true, len: 6 }); s = r.stats;
  assert.equal(r.points, 6, '4 × 1.5'); assert.equal(s.score, 8); assert.equal(s.maxCombo, 2);
  r = applyResult(s, { ok: true, gain: 3 }, { noCombo: true }); s = r.stats;
  assert.equal(r.points, 3, '用第 3 層提示後不加倍率');
  r = applyResult(s, { ok: false, counted: false, kind: 'short' }); s = r.stats;
  assert.equal(s.combo, 3, '太短不斷連擊'); assert.equal(s.tries, 3);
  r = applyResult(s, { ok: false, counted: true, kind: 'mismatch' }); s = r.stats;
  assert.equal(s.combo, 0); assert.equal(s.score, 10); assert.equal(s.fails, 1); assert.equal(s.tries, 4);
  let z = newStats();
  z = applyResult(z, { ok: false, counted: true }).stats;
  assert.equal(z.score, 0, '不會變負');
});

test('內容包清單與誤解標籤', () => {
  assert.equal(getPack(DEFAULT_PACK).id, 'math/ratio');
  assert.equal(getPack('nope'), null);
  assert.deepEqual(PACKS.map((p) => p.id), ['math/ratio', 'chinese/idiom', 'english/affix']);
  assert.match(kindLabel('reversed', 'math/ratio'), /順序/);
  assert.equal(kindLabel('zzz'), 'zzz');
  for (const p of PACKS) assert.ok(p.misconceptions.short, `${p.id} 要說明 short`);
  const b = createBoard(ratio, mulberry32(1));
  assert.equal(tilesOf(b, [{ x: 0, y: 0 }])[0], b.grid[0][0]);
});
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_CHAIN_MATCH_ENGINE_TEST_MJS_404CDCABD1

# math-practice-kit/assets/games/tests/chain-match/idiom.test.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/chain-match/idiom.test.mjs")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/chain-match/idiom.test.mjs" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_CHAIN_MATCH_IDIOM_TEST_MJS_0E83E9B362'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
// 國文內容包：成語（錯別字誘答必被判錯，且 reason 指出正確寫法）
import test from 'node:test';
import assert from 'node:assert/strict';
import pack, { IDIOMS } from '../../site/games/chain-match/content/chinese/idiom.js';
import { commonPackChecks } from './_packs.mjs';

const T = (s) => [...s].map((c) => ({ text: c }));

test('共通檢查：plant 必成立、誘答鏈必不成立', () => {
  const kinds = commonPackChecks(pack);
  assert.ok(kinds.has('typo'));
});

test('內建 30 個四字成語、至少 15 個有錯別字誘答、沒有重複', () => {
  assert.equal(IDIOMS.length, 30);
  assert.equal(new Set(IDIOMS.map((i) => i.w)).size, 30);
  for (const i of IDIOMS) assert.equal([...i.w].length, 4, i.w);
  assert.ok(IDIOMS.filter((i) => i.typos.length).length >= 15);
});

test('每個登記的錯別字都被判為 typo，reason 指出應為哪個字與正確成語', () => {
  for (const item of IDIOMS) {
    assert.equal(pack.check(T(item.w)).ok, true, item.w);
    for (const [pos, wrong, hint] of item.typos) {
      const chars = [...item.w];
      assert.notEqual(chars[pos], wrong, `${item.w} 的錯字和正字一樣`);
      chars[pos] = wrong;
      const r = pack.check(T(chars.join('')));
      assert.equal(r.ok, false);
      assert.equal(r.kind, 'typo', `${chars.join('')} 應為 typo`);
      assert.equal(r.counted, true);
      assert.ok(r.reason.includes(`「${wrong}」應為「${item.w[pos]}」`), r.reason);
      assert.ok(r.reason.includes(`「${item.w}」`), r.reason);
      assert.ok(hint.length > 4);
    }
  }
});

test('具體範例：再接再勵、迫不急待、一愁莫展、安部就班、默守成規、走頭無路', () => {
  const cases = { 再接再勵: '厲', 迫不急待: '及', 一愁莫展: '籌', 安部就班: '按', 按步就班: '部', 默守成規: '墨', 走頭無路: '投' };
  for (const [s, right] of Object.entries(cases)) {
    const r = pack.check(T(s));
    assert.equal(r.kind, 'typo', s);
    assert.equal(r.rightChar, right);
  }
});

test('order／not_idiom／short 都能觸發', () => {
  const o = pack.check(T('部按就班'));
  assert.equal(o.kind, 'order'); assert.match(o.reason, /按部就班/);
  assert.equal(pack.check(T('牢補羊亡')).kind, 'order');
  const n = pack.check(T('一鼓氣作'));
  assert.equal(n.kind, 'order', '字都對只是順序錯');
  const x = pack.check(T('一二三四'));
  assert.equal(x.kind, 'not_idiom'); assert.equal(x.counted, true);
  const near = pack.check(T('畫蛇添腳'));
  assert.equal(near.kind, 'not_idiom'); assert.match(near.reason, /差一個字/);
  const s = pack.check(T('按部就'));
  assert.equal(s.kind, 'short'); assert.equal(s.counted, false);
});

test('同時錯字又錯序 → not_idiom（不誤判為 typo）', () => {
  assert.equal(pack.check(T('勵再接再')).kind, 'not_idiom');
});

test('canExtend 只讓正確成語的前綴通過', () => {
  assert.equal(pack.canExtend(T('按部')), true);
  assert.equal(pack.canExtend(T('安部')), false);
  assert.equal(pack.canExtend(T('部按')), false);
});
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_CHAIN_MATCH_IDIOM_TEST_MJS_0E83E9B362

# math-practice-kit/assets/games/tests/chain-match/ratio.test.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/chain-match/ratio.test.mjs")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/chain-match/ratio.test.mjs" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_CHAIN_MATCH_RATIO_TEST_MJS_821FFCA885'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
// 數學內容包：比例式（與比例消除原規則一致）
import test from 'node:test';
import assert from 'node:assert/strict';
import pack, { diagnoseNums, normalizeKey, NUMBER_WEIGHTS } from '../../site/games/chain-match/content/math/ratio.js';
import { commonPackChecks } from './_packs.mjs';

const T = (...ns) => ns.map((n) => ({ text: String(n), value: n }));

test('共通檢查：plant 必成立、誘答鏈必不成立', () => {
  const kinds = commonPackChecks(pack);
  assert.ok(kinds.has('reversed'), '誘答鏈應觸發 reversed');
});

test('比例消除原規則範例', () => {
  assert.equal(pack.check(T(2, 3, 4, 6)).ok, true);
  assert.equal(pack.check(T(1, 2, 3, 6)).ok, true);
  assert.equal(pack.check(T(2, 3, 4, 6, 6, 9)).ok, true);
  assert.equal(pack.check(T(2, 3, 4, 6, 6, 9)).gain, 4);
  assert.equal(pack.check(T(2, 3, 3, 2)).kind, 'reversed');
  assert.equal(pack.check(T(3, 3, 5, 5)).kind, 'one_to_one');
});

test('每個 kind 都能觸發，reason 帶實際數字', () => {
  const short = pack.check(T(2, 3, 4));
  assert.equal(short.kind, 'short'); assert.equal(short.counted, false); assert.match(short.reason, /3 格/);
  const odd = pack.check(T(2, 3, 4, 6, 8));
  assert.equal(odd.kind, 'odd'); assert.equal(odd.counted, true); assert.match(odd.reason, /5 格/);
  const one = pack.check(T(3, 3, 5, 5));
  assert.match(one.reason, /3:3/);
  const rev = pack.check(T(2, 3, 9, 6));
  assert.equal(rev.kind, 'reversed');
  assert.match(rev.reason, /9:6（化簡是 3:2）/);
  assert.match(rev.reason, /順序反了/);
  assert.match(rev.reason, /2:3/);
  const rev2 = pack.check(T(2, 3, 3, 2));
  assert.doesNotMatch(rev2.reason, /化簡是 3:2/, '已是最簡比不重複說化簡');
  const mis = pack.check(T(2, 3, 4, 5));
  assert.equal(mis.kind, 'mismatch'); assert.match(mis.reason, /4:5 和前面的 2:3 不相等/);
  for (const k of ['reversed', 'mismatch', 'one_to_one', 'odd', 'short']) assert.ok(pack.misconceptions[k]);
});

test('診斷順序：先 1:1 再判斷相等；第三組錯也會指出', () => {
  assert.equal(diagnoseNums([2, 3, 4, 4]).kind, 'one_to_one');
  const d = diagnoseNums([2, 3, 4, 6, 9, 6]);
  assert.equal(d.kind, 'reversed'); assert.match(d.reason, /9:6/);
});

test('候選數字與權重沿用原型（15 個，6 最肥沃）', () => {
  assert.equal(Object.keys(NUMBER_WEIGHTS).length, 15);
  assert.equal(Math.max(...Object.values(NUMBER_WEIGHTS)), NUMBER_WEIGHTS[6]);
  assert.equal(normalizeKey(12, 18), '2:3');
});

test('canExtend 剪枝：1:1 或前兩組不相等就不再延伸', () => {
  assert.equal(pack.canExtend(T(2, 3)), true);
  assert.equal(pack.canExtend(T(2, 2)), false);
  assert.equal(pack.canExtend(T(2, 3, 4, 5)), false);
  assert.equal(pack.canExtend(T(2, 3, 4)), true);
});
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_CHAIN_MATCH_RATIO_TEST_MJS_821FFCA885

# math-practice-kit/assets/games/tests/cipher-quest/engine.test.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/cipher-quest/engine.test.mjs")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/cipher-quest/engine.test.mjs" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_CIPHER_QUEST_ENGINE_TEST_MJS_B13594FEC7'
// 數學密碼關：固定種子大量出題，用獨立驗算器檢查（每道鎖 300 題，共 1200 題）
//  - 方程式一律從「畫面上的文字」重新解析（自己寫的解析器），不用引擎的參數，確保顯示的式子真的對
//  - 圖形鎖：每條線的特徵只對應對照表的一格；數列鎖：剛好一個位置拿掉後是等差數列；
//    攔截鎖：每條線剛好穿過地圖上一個字母；偏移鎖：方程式唯一解、解碼得到單字
//  - 13 個誤解代碼在題庫中都能觸發，而且觸發條件符合獨立的判斷
import test from 'node:test';
import assert from 'node:assert/strict';
import {
  GAME_ID, ROOMS, GRAPH_KEY, KINDS, makeRoom, checkRow, hintFor, levelScore, SCORING,
  diagnoseGraph, diagnoseIntruder, diagnoseIntercept, diagnoseSolve, diagnoseDecode,
} from '../../site/games/cipher-quest/engine.js';

const N = 300;

// ---- 獨立的有理數與線性式解析器 ----
const G = (a, b) => (b ? G(b, a % b) : Math.abs(a));
const F = (n, d = 1) => { if (d < 0) { n = -n; d = -d; } const g = G(n, d) || 1; return { n: n / g, d: d / g }; };
const fadd = (a, b) => F(a.n * b.d + b.n * a.d, a.d * b.d);
const fmul = (a, b) => F(a.n * b.n, a.d * b.d);
const fneg = (a) => F(-a.n, a.d);
const fz = (a) => a.n === 0;
const L = (x = F(0), y = F(0), c = F(0)) => ({ x, y, c });
const ladd = (p, q) => L(fadd(p.x, q.x), fadd(p.y, q.y), fadd(p.c, q.c));
const lscale = (p, k) => L(fmul(p.x, k), fmul(p.y, k), fmul(p.c, k));
function parseSide(src) {
  const toks = src.replace(/−/g, '-').match(/\d+|[xy]|[-+()/]/g);
  let i = 0;
  const peek = () => toks[i];
  const expr = () => { let v = term(); while (peek() === '+' || peek() === '-') { const op = toks[i++]; const t = term(); v = ladd(v, op === '+' ? t : lscale(t, F(-1))); } return v; };
  const term = () => {
    let v = unary();
    for (;;) {
      if (peek() === '/') { i++; const d = Number(toks[i++]); v = lscale(v, F(1, d)); continue; }
      if (peek() === 'x' || peek() === 'y' || peek() === '(') { const f = factor(); assert.ok(fz(v.x) && fz(v.y), '只允許 數 × 式子'); v = lscale(f, v.c); continue; }
      return v;
    }
  };
  const unary = () => (peek() === '-' ? (i++, lscale(unary(), F(-1))) : factor());
  const factor = () => {
    const t = toks[i++];
    if (t === 'x') return L(F(1));
    if (t === 'y') return L(F(0), F(1));
    if (t === '(') { const v = expr(); assert.equal(toks[i++], ')'); return v; }
    assert.match(t, /^\d+$/, `看不懂 ${src}`);
    return L(F(0), F(0), F(Number(t)));
  };
  const v = expr();
  assert.equal(i, toks.length, `沒讀完 ${src}`);
  return v;
}
// 「左 = 右」→ 移成 ax + by = c
function parseEq(text) {
  const [l, r] = text.split('=');
  const d = ladd(parseSide(l), lscale(parseSide(r), F(-1)));
  return { a: d.x, b: d.y, c: fneg(d.c) };
}
const val = (f) => f.n / f.d;

// 對照表（獨立寫一份）：方向與截距 → 數字
const MY_KEY = { '+0': 0, 'v+': 1, 'h+': 2, '++': 3, '+-': 4, 'v-': 5, 'h-': 6, '-+': 7, '--': 8, '-0': 9 };
function classifyText(text) {
  const { a, b, c } = parseEq(text);
  const sg = (v) => (v > 0 ? '+' : v < 0 ? '-' : '0');
  if (fz(a) && fz(b)) throw new Error('不是直線');
  if (fz(b)) return MY_KEY['v' + sg(val(c) / val(a))];
  if (fz(a)) return MY_KEY['h' + sg(val(c) / val(b))];
  const y0 = val(c) / val(b), y1 = (val(c) - val(a)) / val(b); // x = 0、x = 1 時的 y
  return MY_KEY[sg(y1 - y0) + sg(y0)];
}

test('GAME_ID、四道鎖、13 個誤解代碼、對照表 10 格各不相同', () => {
  assert.equal(GAME_ID, 'cipher-quest');
  assert.deepEqual(ROOMS.map((r) => r.key), ['graph', 'intruder', 'intercept', 'shift']);
  assert.equal(Object.keys(KINDS).length, 13);
  assert.equal(new Set(GRAPH_KEY.map((k) => k.dir + k.side)).size, 10);
  for (const k of GRAPH_KEY) assert.equal(MY_KEY[k.dir + k.side], k.digit);
});

test(`圖形鎖：${N} 題，畫面上的式子獨立分類後等於答案；三種誤解都能觸發`, () => {
  const seen = new Set();
  for (let seed = 1; seed <= N; seed++) {
    const P = makeRoom(1, seed);
    assert.equal(P.rows.length, 4);
    assert.equal(new Set(P.rows.map((r) => r.answer)).size, 4, '四列的數字不重複');
    assert.equal(P.code, P.rows.map((r) => r.answer).join(''));
    for (const [i, r] of P.rows.entries()) {
      assert.equal(classifyText(r.text), r.answer, `seed ${seed} 「${r.text}」應該是 ${r.answer}`);
      assert.equal(checkRow(P, i, r.answer).ok, true);
      const T = GRAPH_KEY[r.answer];
      for (const D of GRAPH_KEY) {
        if (D === T) continue;
        const kind = diagnoseGraph(r.answer, D.digit);
        assert.equal(checkRow(P, i, D.digit).kind, kind);
        const hv = (k) => k.dir === 'h' || k.dir === 'v';
        if (kind === 'horiz_vert') assert.ok(hv(T) && hv(D) && T.dir !== D.dir);
        if (kind === 'slope_sign') assert.ok(!hv(T) && !hv(D) && T.dir !== D.dir && T.side === D.side);
        if (kind === 'intercept_sign') assert.ok(T.dir === D.dir && T.side !== D.side);
        if (kind === 'other') assert.ok(hv(T) !== hv(D) || (T.dir !== D.dir && T.side !== D.side));
        seen.add(kind);
      }
    }
  }
  for (const k of ['slope_sign', 'intercept_sign', 'horiz_vert']) assert.ok(seen.has(k), `${k} 沒有觸發`);
});

test(`數列鎖：${N} 題，每列剛好一個入侵者；兩種誤解都能觸發`, () => {
  const seen = new Set();
  const ap = (l) => l.every((v, i) => i < 2 || v - l[i - 1] === l[1] - l[0]);
  for (let seed = 1; seed <= N; seed++) {
    const P = makeRoom(2, seed);
    assert.equal(P.rows.length, 4);
    for (const [i, r] of P.rows.entries()) {
      assert.equal(r.nums.length, 7);
      const where = r.nums.map((_, k) => k).filter((k) => ap(r.nums.filter((_, j) => j !== k)));
      assert.deepEqual(where, [r.answer], `seed ${seed} 第 ${i + 1} 列入侵者不唯一：${r.nums}`);
      const D = r.nums[r.answer];
      assert.ok(Number.isInteger(D) && D >= 0 && D <= 9);
      assert.equal(P.code[i], String(D));
      const rest = r.nums.filter((_, j) => j !== r.answer);
      assert.ok(Math.abs(rest[1] - rest[0]) >= 2, '公差至少 2');
      const inc = r.nums.every((v, k) => k === 0 || v > r.nums[k - 1]), dec = r.nums.every((v, k) => k === 0 || v < r.nums[k - 1]);
      assert.ok(inc || dec, '入侵者放在大小順序的位置，整列仍然單調');
      for (let k = 0; k < 7; k++) {
        if (k === r.answer) continue;
        const kind = diagnoseIntruder(r, k);
        if (Math.abs(k - r.answer) === 1) assert.equal(kind, 'neighbor_pick');
        seen.add(kind);
      }
    }
  }
  for (const k of ['neighbor_pick', 'looks_odd']) assert.ok(seen.has(k), `${k} 沒有觸發`);
});

test(`攔截鎖：${N} 題，每條線剛好穿過一個字母且拼出單字；三種誤解都能觸發`, () => {
  const seen = new Set();
  for (let seed = 1; seed <= N; seed++) {
    const P = makeRoom(3, seed);
    assert.ok(P.word.length >= 3 && P.word.length <= 5);
    assert.equal(P.rows.map((r) => r.answer).join(''), P.word);
    assert.equal(P.points.length, 12);
    assert.equal(new Set(P.points.map((p) => p.letter)).size, 12, '字母不重複');
    assert.equal(new Set(P.points.map((p) => `${p.x},${p.y}`)).size, 12, '座標不重複');
    assert.ok(P.points.every((p) => Math.abs(p.x) <= 6 && Math.abs(p.y) <= 6));
    for (const [i, r] of P.rows.entries()) {
      const { a, b, c } = parseEq(r.text);
      const on = (p) => fz(fadd(fadd(fmul(a, F(p.x)), fmul(b, F(p.y))), fneg(c)));
      const hit = P.points.filter(on);
      assert.equal(hit.length, 1, `seed ${seed} 「${r.text}」穿過 ${hit.length} 個字母`);
      assert.equal(hit[0].letter, r.answer);
      assert.equal(checkRow(P, i, r.answer).ok, true);
      const A = val(a), B = val(b), C = val(c);
      for (const p of P.points) {
        if (p.letter === r.answer) continue;
        const kind = diagnoseIntercept(r, p);
        // 用從文字解析出來的係數獨立確認條件（三個條件都和整條式子乘幾倍無關）
        const zero = (v) => Math.abs(v) < 1e-9;
        if (kind === 'xy_swapped') assert.ok(zero(A * p.y + B * p.x - C), `seed ${seed} ${p.letter} 不是 x、y 對調`);
        if (kind === 'sign_slip') assert.ok(zero(-A * p.x + B * p.y - C) || zero(A * p.x - B * p.y - C), `seed ${seed} ${p.letter} 不是代入負數變號`);
        if (kind === 'constant_sign') assert.ok(zero(A * p.x + B * p.y + C), `seed ${seed} ${p.letter} 不是常數變號`);
        if (kind === 'other') assert.ok(!zero(A * p.y + B * p.x - C) && !zero(A * p.x + B * p.y + C));
        seen.add(kind);
      }
    }
  }
  for (const k of ['xy_swapped', 'sign_slip', 'constant_sign']) assert.ok(seen.has(k), `${k} 沒有觸發`);
});

test(`偏移鎖：${N} 題，方程式唯一解、解碼得到單字；五種誤解都能觸發`, () => {
  const seen = new Set();
  const shift = (w, k) => [...w].map((ch) => String.fromCharCode(65 + ((((ch.charCodeAt(0) - 65 + k) % 26) + 26) % 26))).join('');
  for (let seed = 1; seed <= N; seed++) {
    const P = makeRoom(4, seed);
    const { a, c } = (() => { const e = parseEq(P.eq.text); return { a: e.a, c: e.c }; })();
    assert.ok(!fz(a), `seed ${seed} 「${P.eq.text}」不是一元一次方程式`);
    const xf = F(c.n * a.d, c.d * a.n);
    assert.equal(xf.d, 1, `seed ${seed} 「${P.eq.text}」的解不是整數`);
    const x = xf.n;
    assert.equal(x, P.eq.x, `seed ${seed} 「${P.eq.text}」的解是 ${x}，不是 ${P.eq.x}`);
    assert.ok(Number.isInteger(x) && x >= 1 && x <= 12);
    assert.equal(shift(P.cipher, x), P.word, '密文往後推 x 格要得到單字');
    assert.notEqual(P.cipher, P.word);
    assert.equal(checkRow(P, 0, x).ok, true);
    assert.equal(checkRow(P, 1, P.word).ok, true);
    // 解 x 的誤解：用題目文字獨立重算各種錯法
    const t = P.eq.text.replace(/−/g, '-');
    let m, expect = [];
    if ((m = /^(\d+)x ([+-]) (\d+) = (-?\d+)$/.exec(t))) {
      const A = +m[1], B = m[2] === '+' ? +m[3] : -m[3], C = +m[4];
      expect = [['move_sign', (C + B) / A], ['inverse_op', C - B - A], ['inverse_op', (C - B) * A]];
    } else if ((m = /^(\d+)\(x ([+-]) (\d+)\) = (-?\d+)$/.exec(t))) {
      const A = +m[1], B = m[2] === '+' ? +m[3] : -m[3], C = +m[4];
      expect = [['move_sign', C / A + B], ['distribute_partial', (C - B) / A], ['inverse_op', C - A - B], ['inverse_op', C * A - B]];
    } else if ((m = /^\(x ([+-]) (\d+)\)\/(\d+) = (\d+)$/.exec(t))) {
      const B = m[1] === '+' ? +m[2] : -m[2], A = +m[3], C = +m[4];
      expect = [['move_sign', A * C + B], ['inverse_op', C + A - B], ['inverse_op', C / A - B]];
    } else if ((m = /^(\d+)x ([+-]) (\d+) = (\d*)x ([+-]) (\d+)$/.exec(t)) || (m = /^(\d+)x ([+-]) (\d+) = (\d*)x$/.exec(t))) {
      const A = +m[1], B = m[2] === '+' ? +m[3] : -m[3], Cc = m[4] === '' ? 1 : +m[4], D = m[6] === undefined ? 0 : m[5] === '+' ? +m[6] : -m[6];
      expect = [['move_sign', (D + B) / (A - Cc)], ['move_sign', (D - B) / (A + Cc)], ['inverse_op', D - B - (A - Cc)], ['inverse_op', (D - B) * (A - Cc)]];
    } else assert.fail(`沒見過的方程式寫法：${P.eq.text}`);
    const typable = expect.filter(([, v]) => Number.isInteger(v) && v !== x);
    assert.ok(typable.length > 0, `seed ${seed} 沒有可以打出來的錯答案`);
    for (const [kind, v] of typable) {
      const got = diagnoseSolve(P.eq, v);
      assert.ok(got === kind || expect.some(([k2, v2]) => v2 === v && k2 === got), `seed ${seed} x = ${v} 應該是 ${kind}，得到 ${got}`);
      seen.add(got);
    }
    // 解碼的誤解
    assert.equal(diagnoseDecode(P, shift(P.cipher, -x)), 'shift_direction');
    assert.equal(diagnoseDecode(P, shift(P.cipher, x + 1)), 'count_start');
    assert.equal(checkRow(P, 1, shift(P.cipher, x - 1)).kind, 'count_start');
    assert.equal(checkRow(P, 1, P.word.slice(1)).kind, 'incomplete');
    seen.add('shift_direction').add('count_start');
  }
  for (const k of ['move_sign', 'distribute_partial', 'inverse_op', 'shift_direction', 'count_start']) assert.ok(seen.has(k), `${k} 沒有觸發`);
});

test('同一個種子出同一題；沒作答不算錯', () => {
  for (const r of [1, 2, 3, 4]) assert.deepEqual(makeRoom(r, 99), makeRoom(r, 99));
  assert.equal(checkRow(makeRoom(1, 5), 0, null).kind, 'incomplete');
});

test('提示：第三層指到正確答案', () => {
  for (let seed = 1; seed <= 100; seed++) {
    const p2 = makeRoom(2, seed);
    const h2 = hintFor(p2, [false, false, false, false], 3);
    assert.equal(h2.glow, p2.rows[0].answer);
    const p3 = makeRoom(3, seed);
    const h3 = hintFor(p3, p3.rows.map((_, i) => i === 0), 3);
    assert.equal(h3.glow, p3.rows[1].answer);
    const p1 = makeRoom(1, seed);
    assert.equal(hintFor(p1, [true, false, false, false], 3).drawLine, p1.rows[1]);
    const p4 = makeRoom(4, seed);
    assert.match(hintFor(p4, [false, false], 3).text, new RegExp(`x = ${p4.eq.x}`));
    assert.match(hintFor(p4, [true, false], 3).text, new RegExp(p4.word[0]));
  }
});

test('計分：錯一列 −5、提示 −10，最低 40', () => {
  assert.equal(levelScore({}), SCORING.full);
  assert.equal(levelScore({ errors: 3, hints: 2 }), 65);
  assert.equal(levelScore({ errors: 40 }), SCORING.min);
});
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_CIPHER_QUEST_ENGINE_TEST_MJS_B13594FEC7

# math-practice-kit/assets/games/tests/coord-plane/engine.test.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/coord-plane/engine.test.mjs")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/coord-plane/engine.test.mjs" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_COORD_PLANE_ENGINE_TEST_MJS_E1F7958D44'
// 坐標平面：每一關固定種子大量出題，正解一定被接受、每個誘答都回報自己的誤解代碼、每個代碼都觸發得到
import test from 'node:test';
import assert from 'node:assert/strict';
import {
  GAME_ID, RANGE, mulberry32, diagnosePoint, quadrantOf, diagnoseQuadrant, onLine, slopeLine, latticeOn, lineText, clipLine,
  taskScore, newBattle, fire, lineAttack, won, BATTLE, inRange,
} from '../../site/games/coord-plane/engine.js';
import { LEVELS, kinds, kindLabel, getLevel } from '../../site/games/coord-plane/content/index.js';

const N = 400;
// 獨立驗算：直接把點代進 a·x + b·y，不用 engine 的 onLine
const satisfies = (L, p) => L.a * p.x + L.b * p.y - L.c === 0;

test('game id、範圍與關卡清單', () => {
  assert.match(GAME_ID, /^[a-z0-9-]{2,40}$/);
  assert.equal(RANGE, 5);
  assert.deepEqual(LEVELS.map((l) => l.id), ['plot', 'read', 'quadrant', 'solution', 'line2', 'hv', 'two_points', 'intersection', 'guess_eq', 'match', 'battle']);
  assert.equal(getLevel('nope'), null);
  assert.equal(kindLabel('xy_swap'), 'x、y 坐標對調');
});

test('點的診斷與象限', () => {
  const t = { x: 2, y: -3 };
  assert.equal(diagnosePoint(t, { x: 2, y: -3 }), null);
  assert.equal(diagnosePoint(t, { x: -3, y: 2 }), 'xy_swap');
  assert.equal(diagnosePoint(t, { x: -2, y: -3 }), 'x_sign');
  assert.equal(diagnosePoint(t, { x: 2, y: 3 }), 'y_sign');
  assert.equal(diagnosePoint(t, { x: -2, y: 3 }), 'both_sign');
  assert.equal(diagnosePoint(t, { x: 0, y: 0 }), 'misplot');
  assert.equal(quadrantOf({ x: -1, y: 2 }), 'II');
  assert.equal(quadrantOf({ x: 0, y: 2 }), 'y-axis');
  assert.equal(diagnoseQuadrant('II', 'IV'), 'quadrant_order');
  assert.equal(diagnoseQuadrant('I', 'II'), 'x_sign');
  assert.equal(diagnoseQuadrant('x-axis', 'I'), 'axis_point');
  assert.equal(diagnoseQuadrant('x-axis', 'y-axis'), 'axis_swap');
});

test('直線文字、裁切、計分', () => {
  assert.equal(lineText(slopeLine(2, -3)), 'y = 2x − 3');
  assert.equal(lineText(slopeLine(-1, 0)), 'y = −x');
  assert.equal(lineText({ a: 2, b: -1, c: 4 }, 'std'), '2x − y = 4');
  assert.equal(lineText({ a: 1, b: 0, c: -2 }), 'x = −2');
  assert.equal(clipLine(slopeLine(1, 0)).length, 2);
  assert.equal(taskScore({}), 10);
  assert.equal(taskScore({ errors: 1, hints: 1 }), 5);
  assert.equal(taskScore({ errors: 9 }), 4, '答對時最低 4 分');
});

for (const level of LEVELS) {
  test(`${level.id}：${N} 個固定種子，正解被接受、每個誘答回報自己的代碼`, () => {
    const seen = new Set();
    for (let seed = 1; seed <= N; seed++) {
      const t = level.make(mulberry32(seed));
      assert.ok(t.prompt, '要有題目文字');
      for (const p of t.show?.points || []) assert.ok(inRange(p), `seed ${seed} 顯示的點超出盤面`);
      if (level.type === 'choice') {
        const texts = t.options.map((o) => o.text);
        assert.equal(new Set(texts).size, texts.length, `seed ${seed} 選項文字重複：${texts}`);
        assert.equal(t.options.filter((o) => !o.err).length, 1, `seed ${seed} 正解不是剛好一個`);
        for (const o of t.options) if (o.err) assert.ok(kinds[o.err], `代碼 ${o.err} 沒有中文`);
      }
      if (level.type === 'point' || level.type === 'twopoint') {
        const sol = level.type === 'point' ? [level.solve(t)] : level.solve(t);
        assert.ok(sol.length >= 1 && sol.every((p) => inRange(p)));
        if (level.type === 'twopoint') assert.equal(sol.length, 2, `seed ${seed} 找不到兩個不同的解`);
        for (const p of sol) assert.equal(level.check(t, p).ok, true, `seed ${seed} 正解 ${JSON.stringify(p)} 不被接受`);
        if (t.line) for (const p of sol) assert.ok(satisfies(t.line, p), '獨立驗算不成立');
        if (t.lines) for (const L of t.lines) assert.ok(satisfies(L, t.target), '交點不在兩條線上');
      }
      if (level.type === 'choice') assert.equal(level.check(t, level.solve(t)).ok, true);
      if (level.type === 'choice' && t.line) for (const p of [t.A, t.B]) assert.ok(satisfies(t.line, p), 'A、B 不在正解直線上');
      if (level.type === 'choice' && t.line) for (const o of t.options.filter((x) => x.err)) assert.ok(!(satisfies(o.line, t.A) && satisfies(o.line, t.B)), `seed ${seed} 誘答 ${o.text} 也通過 A、B，等於第二個正解`);
      if (level.type === 'match') {
        for (const a of level.solve(t)) assert.equal(level.check(t, a).ok, true);
        for (const [i, L] of t.eqs.entries()) assert.equal(t.points.filter((p) => satisfies(L, p)).length, 1, `seed ${seed} 方程式 ${i} 不是剛好配到一個點`);
      }
      for (const w of level.wrong(t)) {
        const r = level.type === 'battle' ? level.check(t, w.answer) : level.check(t, w.answer);
        assert.equal(r.ok, false, `seed ${seed} 誘答 ${JSON.stringify(w.answer)} 竟然被接受`);
        assert.equal(r.err, w.err, `seed ${seed} 誘答預期 ${w.err}，實際 ${r.err}`);
        assert.ok(kinds[r.err], `代碼 ${r.err} 沒有中文`);
        assert.ok(r.msg && r.msg.length > 4, '錯誤要有說明，不能只說答錯');
        seen.add(r.err);
      }
    }
    level.seen = seen;
  });
}

test('所有登記的誤解代碼，在各關的誘答中至少觸發一次', () => {
  const all = new Set(LEVELS.flatMap((l) => [...(l.seen || [])]));
  for (const k of Object.keys(kinds)) assert.ok(all.has(k), `代碼 ${k} 從未觸發`);
});

test('軍艦棋：船在盤面內不重疊、開火與方程式攻擊、全部擊沉才贏', () => {
  for (let s = 1; s <= 300; s++) {
    const b = newBattle(mulberry32(s));
    const cells = b.ships.flatMap((x) => x.cells);
    assert.deepEqual(b.ships.map((x) => x.len), BATTLE.ships);
    assert.equal(new Set(cells.map((c) => `${c.x},${c.y}`)).size, cells.length, '船重疊');
    assert.ok(cells.every((c) => inRange(c)));
    for (const sh of b.ships) {
      const xs = new Set(sh.cells.map((c) => c.x)), ys = new Set(sh.cells.map((c) => c.y));
      assert.ok(xs.size === 1 || ys.size === 1, '船要水平或鉛垂');
    }
  }
  const b = newBattle(mulberry32(7));
  assert.equal(lineAttack(b, 0, 1), null, 'm = 0（水平線）不能用');
  const r = lineAttack(b, 1, 0);
  assert.equal(r.cells, latticeOn(slopeLine(1, 0)).length);
  assert.equal(b.eqLeft, 2);
  lineAttack(b, 2, 1); lineAttack(b, -1, 0);
  assert.equal(lineAttack(b, 1, 1), null, '每局只有 3 次');
  for (const c of b.ships.flatMap((x) => x.cells)) fire(b, c);
  assert.equal(won(b), true);
  assert.equal(fire(b, b.ships[0].cells[0]).already, true);
});
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_COORD_PLANE_ENGINE_TEST_MJS_E1F7958D44

# math-practice-kit/assets/games/tests/cross-factor/engine.test.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/cross-factor/engine.test.mjs")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/cross-factor/engine.test.mjs" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_CROSS_FACTOR_ENGINE_TEST_MJS_2371667F53'
// 十字交乘：固定種子大量出題，用獨立驗算器檢查
//  1. 原式 = k × (px+q)(rx+s)、括號裡是本原三項式、範圍合理、各關的題型對
//  2. 窮舉所有卡片放法：引擎判定成立 ⇔ 獨立展開成立；成立的填法只有「標準答案」與「上下整列對調」
//  3. 每一種錯誤放法的誤解代碼都符合獨立條件，四種十字誤解在題庫裡都能觸發
//  4. 公因數與提出負號：每個選項的判定符合獨立規則，三種相關誤解都能觸發
import test from 'node:test';
import assert from 'node:assert/strict';
import {
  GAME_ID, LEVELS, KINDS, makeItem, judgeCross, judgeK, signOptions, K_OPTIONS, hintFor,
  stepScore, problemScore, SCORING, crossAnswer,
} from '../../site/games/cross-factor/engine.js';

const N = 1000; // 每關的題數（4 關共 4000 題）

// ---- 獨立工具（不 import 引擎的計算函式） ----
const G = (a, b) => (b === 0 ? Math.abs(a) : G(b, a % b));
const expand = (p, q, r, s) => [p * r, p * s + q * r, q * s];
const same3 = (x, y) => x[0] === y[0] && x[1] === y[1] && x[2] === y[2];
const innerOf = (it) => [it.inner.a, it.inner.b, it.inner.c];

function* placements(it) {
  const leads = it.cards.filter((c) => c.kind === 'lead');
  const consts = it.cards.filter((c) => c.kind === 'const');
  const leadPairs = it.leadLocked ? [[null, null]] : leads.flatMap((x) => leads.filter((y) => y !== x).map((y) => [x, y]));
  for (const [l0, l1] of leadPairs) for (const c0 of consts) for (const c1 of consts) {
    if (c0 === c1) continue;
    yield { lead0: l0?.value ?? null, lead1: l1?.value ?? null, const0: c0.value, const1: c1.value };
  }
}
const valuesOf = (it, f) => [it.leadLocked ? 1 : f.lead0, f.const0, it.leadLocked ? 1 : f.lead1, f.const1];

test('GAME_ID 與關卡清單', () => {
  assert.equal(GAME_ID, 'cross-factor');
  assert.deepEqual(LEVELS.map((l) => l.id), [1, 2, 3, 4]);
  for (const k of ['gcf_forgot', 'gcf_not_divisor', 'neg_sign_extract', 'product_mismatch', 'sign_mismatch', 'row_order_swapped', 'sum_mismatch']) assert.ok(KINDS[k], `缺 ${k} 的中文`);
});

test('同一個種子出同一題', () => {
  for (const L of [1, 2, 3, 4]) assert.deepEqual(makeItem(12345, L), makeItem(12345, L));
});

test(`十字交乘：每關 ${N} 題窮舉卡片放法`, () => {
  const kinds = new Set();
  const subs = new Set();
  let fills = 0;
  for (const L of [1, 2, 3, 4]) {
    for (let seed = 1; seed <= N; seed++) {
      const it = makeItem(seed, L);
      const { p, q, r, s, k } = it;
      // 1. 原式與範圍
      const inn = expand(p, q, r, s);
      assert.ok(same3(inn, innerOf(it)), `L${L} seed ${seed} inner 不等於展開`);
      assert.ok(same3([k * inn[0], k * inn[1], k * inn[2]], [it.poly.a, it.poly.b, it.poly.c]), `L${L} seed ${seed} 原式 ≠ k × 展開`);
      assert.equal(G(G(inn[0], inn[1]), inn[2]), 1, '括號裡要是本原三項式');
      assert.ok(inn[0] > 0 && p > 0 && r > 0 && inn[1] !== 0 && inn[2] !== 0 && q !== s);
      assert.ok(Math.abs(it.poly.a) <= 12 && Math.abs(it.poly.b) <= 30 && Math.abs(it.poly.c) <= 60, `L${L} seed ${seed} 數字太大`);
      const gcfPoly = G(G(it.poly.a, it.poly.b), it.poly.c);
      if (L === 1) assert.ok(it.poly.a === 1 && k === 1 && !it.gcfStep);
      if (L === 2) assert.ok(it.poly.a > 1 && k === 1 && !it.gcfStep);
      if (L === 3) assert.ok(k !== 1 && it.gcfStep && (gcfPoly > 1 || it.poly.a < 0));
      if (L === 4) { assert.ok(it.gcfStep); subs.add(k !== 1 ? 3 : it.poly.a === 1 ? 1 : 2); }
      assert.equal(it.leadLocked, inn[0] === 1);
      // 卡片：正解都在、同一欄的值不重複（左欄 p = r 時允許兩張同值）
      const consts = it.cards.filter((c) => c.kind === 'const').map((c) => c.value);
      assert.equal(new Set(consts).size, consts.length, '常數卡重複');
      assert.ok(consts.includes(q) && consts.includes(s));
      if (!it.leadLocked) {
        const leads = it.cards.filter((c) => c.kind === 'lead').map((c) => c.value);
        assert.ok(leads.every((v) => v > 0), 'x 係數卡只用正數');
        assert.ok(p === r ? leads.filter((v) => v === p).length >= 2 : leads.includes(p) && leads.includes(r));
      }
      // 2. 窮舉
      const okTuples = new Set();
      for (const f of placements(it)) {
        fills++;
        const [P, Q, R, S2] = valuesOf(it, f);
        const truly = same3(expand(P, Q, R, S2), inn);
        const j = judgeCross(it, f);
        assert.equal(j.complete, true);
        assert.equal(j.ok, truly, `L${L} seed ${seed} ${JSON.stringify(f)} 判定與獨立展開不一致`);
        if (truly) { okTuples.add(`${P},${Q},${R},${S2}`); continue; }
        // 3. 誤解代碼的獨立條件
        assert.ok(KINDS[j.kind], `L${L} seed ${seed} 錯誤放法回傳了未登記的 kind ${j.kind}`);
        assert.ok(j.feedback && j.wrongSlots.length > 0);
        const prodOk = P * R === inn[0] && Q * S2 === inn[2];
        const sum = P * S2 + R * Q, swapped = P * Q + R * S2;
        if (j.kind === 'product_mismatch') assert.ok(P * R !== inn[0] || Math.abs(Q * S2) !== Math.abs(inn[2]));
        if (j.kind === 'sign_mismatch') assert.ok(P * R === inn[0] && (Q * S2 === -inn[2] || (prodOk && (sum === -inn[1] || swapped === -inn[1]))));
        if (j.kind === 'row_order_swapped') assert.ok(prodOk && swapped === inn[1] && sum !== inn[1]);
        if (j.kind === 'sum_mismatch') assert.ok(prodOk && ![inn[1], -inn[1]].includes(sum) && ![inn[1], -inn[1]].includes(swapped));
        kinds.add(j.kind);
      }
      const want = new Set([`${p},${q},${r},${s}`, `${r},${s},${p},${q}`]);
      assert.deepEqual(okTuples, want, `L${L} seed ${seed} 成立的填法不只標準答案與上下對調：${[...okTuples]}`);
      // 正負號誘答：−q、−s 都在時，放這兩張一定是 sign_mismatch
      if (consts.includes(-q) && consts.includes(-s) && it.leadLocked) {
        assert.equal(judgeCross(it, { const0: -q, const1: -s }).kind, 'sign_mismatch');
      }
      // 引擎的答案
      assert.equal(judgeCross(it, crossAnswer(it)).ok, true);
    }
  }
  for (const kd of ['product_mismatch', 'sign_mismatch', 'row_order_swapped', 'sum_mismatch']) assert.ok(kinds.has(kd), `${kd} 在 ${4 * N} 題中從未能觸發`);
  assert.deepEqual([...subs].sort(), [1, 2, 3], '混合關要三種題型都出現');
  assert.ok(fills > 4 * N * 10);
});

test('沒放滿不算錯；左欄固定時只看右欄', () => {
  const it = makeItem(7, 1);
  assert.equal(judgeCross(it, { const0: it.q }).kind, 'incomplete');
  assert.equal(judgeCross(it, { const0: it.q, const1: it.s }).ok, true);
  const it2 = makeItem(7, 2);
  const j = judgeCross(it2, { lead0: it2.p, const0: it2.q, const1: it2.s });
  assert.equal(j.kind, 'incomplete');
  assert.deepEqual(j.wrongSlots, ['lead1']);
});

test(`公因數與提出負號：第 3、4 關各 ${N} 題的每個選項`, () => {
  const kinds = new Set();
  for (const L of [3, 4]) {
    for (let seed = 1; seed <= N; seed++) {
      const it = makeItem(seed, L);
      const { poly, k } = it;
      const g = G(G(poly.a, poly.b), poly.c);
      let accepted = 0;
      for (const c of K_OPTIONS) {
        const res = judgeK(it, c);
        const div = poly.a % c === 0 && poly.b % c === 0 && poly.c % c === 0;
        const indOk = c === k || (poly.a < 0 && c === -k);
        assert.equal(res.ok, indOk, `L${L} seed ${seed} 選 ${c}`);
        if (indOk) {
          accepted++;
          assert.equal(Math.abs(c), g, '接受的一定是最大公因數');
          assert.equal(res.needSign, poly.a < 0 && c > 0);
          continue;
        }
        if (!div) assert.equal(res.kind, 'gcf_not_divisor');
        else if (poly.a > 0 && c < 0) assert.equal(res.kind, 'neg_sign_extract');
        else { assert.equal(res.kind, 'gcf_forgot'); assert.ok(Math.abs(c) < g); }
        kinds.add(res.kind);
      }
      assert.equal(accepted, poly.a < 0 ? 2 : 1);
      if (poly.a < 0) {
        const chosen = -k;
        const opts = signOptions(poly, chosen, it.seed);
        assert.equal(opts.length, 4);
        assert.equal(opts.filter((o) => o.ok).length, 1);
        for (const o of opts) {
          const back = [o.outer * o.inner.a, o.outer * o.inner.b, o.outer * o.inner.c];
          const indOk = same3(back, [poly.a, poly.b, poly.c]) && o.inner.a > 0;
          assert.equal(o.ok, indOk, `L${L} seed ${seed} 提出負號選項 ${JSON.stringify(o)}`);
          if (!o.ok) { assert.equal(o.kind, 'neg_sign_extract'); kinds.add('neg_sign_extract_sign'); }
        }
        assert.deepEqual(signOptions(poly, chosen, it.seed), opts, '同一題的選項順序固定');
      }
    }
  }
  for (const kd of ['gcf_forgot', 'gcf_not_divisor', 'neg_sign_extract', 'neg_sign_extract_sign']) assert.ok(kinds.has(kd), `${kd} 從未觸發`);
});

test('提示：每步三層，第三層幾乎給答案', () => {
  for (let seed = 1; seed <= 200; seed++) {
    const it = makeItem(seed, 3);
    assert.equal(hintFor(it, 'gcf', 3).glowK, it.k);
    const h3 = hintFor(it, 'cross', 3, { placedValues: {} });
    const ans = crossAnswer(it);
    const card = it.cards.find((c) => c.id === h3.revealSlot.cardId);
    assert.equal(card.value, ans[h3.revealSlot.slot], '第三層提示指到的卡要是那一格的正解');
    for (const t of [1, 2, 3]) assert.ok(hintFor(it, 'cross', t, { placedValues: {} }).text.length > 5);
    if (it.poly.a < 0) {
      const hs = hintFor(it, 'sign', 3, { kChosen: -it.k });
      assert.equal(signOptions(it.poly, -it.k, it.seed)[hs.glowSign].ok, true);
    }
  }
});

test('計分：每步 10 分、錯誤與提示扣分不歸零、零錯零提示加成', () => {
  assert.equal(stepScore({}), SCORING.stepBase);
  assert.equal(stepScore({ errors: 9 }), 7);
  assert.equal(stepScore({ errors: 9, hintLevel: 3 }), SCORING.stepMin);
  assert.deepEqual(problemScore([{}, {}]), { steps: [10, 10], bonus: 5, total: 25 });
  assert.equal(problemScore([{}, { hintLevel: 1 }]).bonus, 0);
});
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_CROSS_FACTOR_ENGINE_TEST_MJS_2371667F53

# math-practice-kit/assets/games/tests/mylog/mylog.test.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/mylog/mylog.test.mjs")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/mylog/mylog.test.mjs" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_MYLOG_MYLOG_TEST_MJS_4C510FD5ED'
// 我的誤解紀錄：事件 → 作答 → 匯出格式；八型小遊戲內嵌的核心要和 shared/mylog.js 一字不差
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import vm from 'node:vm';

const here = (p) => fileURLToPath(new URL(p, import.meta.url));
const SRC = readFileSync(here('../../site/shared/mylog.js'), 'utf8');
function load(store = {}) {
  const ctx = { globalThis: null, localStorage: { getItem: (k) => store[k] ?? null }, Date, JSON, Math, Map, Set, String, Number, Object, URL, Blob: class {}, setTimeout };
  ctx.globalThis = ctx;
  vm.runInNewContext(SRC, ctx);
  return ctx.MyLog;
}
const ev = (game, kind, payload, at, player = '小明') => ({ game, room: null, player, kind, payload, created_at: at });

const EVENTS = [
  ev('lin-board', 'join', { content: 'linear-equation' }, '2026-11-01T01:00:00.000Z'),
  ev('lin-board', 'card_move', { slot: 'a' }, '2026-11-01T01:00:01.000Z'),
  ev('lin-board', 'step_check', { content: 'linear-equation', problemId: 'linear-equation:7', stepKey: 'move', ok: false, kind: 'incomplete' }, '2026-11-01T01:00:02.000Z'),
  ev('lin-board', 'step_check', { content: 'linear-equation', problemId: 'linear-equation:7', stepKey: 'move', ok: false, kind: 'sign_not_flipped', placement: { a: '+3x' } }, '2026-11-01T01:00:03.000Z'),
  ev('lin-board', 'step_check', { content: 'linear-equation', problemId: 'linear-equation:7', stepKey: 'move', ok: true, kind: 'ok' }, '2026-11-01T01:00:04.000Z'),
  ev('lin-board', 'rule_pick', { problemId: 'linear-equation:7', stepKey: 'combine', ok: false, err: 'wrong_rule', pick: 'divide' }, '2026-11-01T01:00:05.000Z'),
  ev('lin-board', 'step_check', { content: 'linear-equation', problemId: 'linear-equation:7', stepKey: 'combine', ok: true, kind: 'ok' }, '2026-11-01T01:00:06.000Z'),
  ev('lin-board', 'step_check', { content: 'linear-equation', problemId: 'linear-equation:9', stepKey: 'move', ok: false, kind: 'sign_not_flipped' }, '2026-11-02T01:00:00.000Z'),
  ev('ratio-chain', 'chain_fail', { content: 'math/ratio', kind: 'short', counted: false, tiles: ['2', '3'] }, '2026-11-01T02:00:00.000Z'),
  ev('ratio-chain', 'chain_fail', { content: 'math/ratio', kind: 'reversed', counted: true, tiles: ['2', '3', '3', '2'] }, '2026-11-01T02:00:01.000Z'),
  ev('ratio-chain', 'chain_ok', { content: 'math/ratio', tiles: ['2', '3', '4', '6'] }, '2026-11-01T02:00:02.000Z'),
  ev('coord', 'answer', { level: 'plot', item: 'plot:12', ok: false, err: 'xy_swap', errLabel: 'x、y 對調' }, '2026-11-03T02:00:00.000Z', '小華'),
  ev('coord', 'hint', { level: 'plot', item: 'plot:12' }, '2026-11-03T02:00:01.000Z', '小華'),
];

test('事件 → 作答：只收有對錯的事件，略過空格未填與不計入的太短鏈', () => {
  const M = load();
  const atts = JSON.parse(JSON.stringify(EVENTS.map(M.attemptOf).filter(Boolean)));
  assert.equal(atts.length, 8);
  assert.equal(atts.find((a) => a.game === 'lin-board' && !a.ok).code, 'sign_not_flipped');
  assert.equal(atts.find((a) => a.code === 'wrong_rule').step, 'combine');
  assert.equal(atts.filter((a) => a.game === 'ratio-chain').length, 2);
  assert.equal(atts.find((a) => a.game === 'coord').label, 'x、y 對調');
});

test('匯出格式：遊戲 × 誤解代碼、次數、首次正確率、時間範圍', () => {
  const M = load({ 'mg-local-db-v1': JSON.stringify({ events: EVENTS, scores: [] }) });
  // vm 裡建立的物件原型不同，先轉成 JSON 再比對
  const out = JSON.parse(JSON.stringify(M.summarize(M.collect({ getItem: (k) => (k === 'mg-local-db-v1' ? JSON.stringify({ events: EVENTS }) : null) }), { now: new Date('2026-11-28T00:00:00Z') })));
  assert.equal(out.format, 'math-practice-kit/mistake-log');
  assert.equal(out.version, 1);
  assert.equal(out.exportedAt, '2026-11-28T00:00:00.000Z');
  assert.deepEqual(out.range, { from: '2026-11-01T01:00:03.000Z', to: '2026-11-03T02:00:00.000Z' });
  assert.deepEqual(out.games.map((g) => g.game), ['coord', 'lin-board', 'ratio-chain']);
  const lin = out.games[1];
  assert.equal(lin.attempts, 5);
  assert.equal(lin.correct, 2);
  assert.deepEqual(lin.firstTry, { items: 3, correct: 0, rate: 0 });   // 7:move 先錯、7:combine 先選錯規則、9:move 錯
  assert.equal(lin.mistakes[0].code, 'sign_not_flipped');
  assert.equal(lin.mistakes[0].count, 2);
  assert.equal(lin.mistakes[0].items.length, 2);
  assert.deepEqual(lin.mistakes[0].items[0].example, { placement: { a: '+3x' }, content: 'linear-equation' });
  assert.deepEqual(lin.steps.map((s) => [s.step, s.items, s.firstTryCorrect]), [['combine', 1, 0], ['move', 2, 0]]);
  assert.deepEqual(lin.players, ['小明']);
  const rc = out.games[2];
  assert.equal(rc.mistakes[0].code, 'reversed');
  assert.equal(rc.mistakes.length, 1, '不計入的 short 不算錯');
  const only = JSON.parse(JSON.stringify(M.summarize(M.collect({ getItem: () => JSON.stringify({ events: EVENTS }) }, { player: '小華' }))));
  assert.deepEqual(only.games.map((g) => g.game), ['coord']);
  assert.equal(M.fileName(new Date(2026, 10, 5)), '我的誤解紀錄-2026-11-05.json');
});

test('六型以上的小遊戲內嵌的核心和 shared/mylog.js 一字不差', () => {
  const core = (t) => { const m = t.match(/\/\* MYLOG-CORE START \*\/([\s\S]*?)\/\* MYLOG-CORE END \*\//); return m && m[1].replace(/^[ \t]+/gm, ''); };
  const want = core(SRC);
  assert.ok(want && want.length > 1000);
  const dir = here('../../../minigames/');
  if (!existsSync(dir)) return; // 複製出去的遊戲資料夾沒有小遊戲範本時略過
  const files = readdirSync(dir).filter((f) => f.endsWith('.html'));
  assert.ok(files.length >= 8, `小遊戲只有 ${files.length} 個`);
  for (const f of files) assert.equal(core(readFileSync(dir + f, 'utf8')), want, `${f} 的 MYLOG-CORE 和 shared/mylog.js 不一致`);
});
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_MYLOG_MYLOG_TEST_MJS_4C510FD5ED

# math-practice-kit/assets/games/tests/radical-make/_exact.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/radical-make/_exact.mjs")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/radical-make/_exact.mjs" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_RADICAL_MAKE_EXACT_MJS_F191DE90C9'
// 測試用的獨立驗算器（不 import 遊戲的任何計算程式）：
//   - 有理數用 BigInt 分數；根式寫成 Map(無平方因數的根號內數 → 係數)
//   - 求倒數用「解線性方程組」（高斯消去），和遊戲用的共軛消去法是不同算法
//   - 算式用 shunting-yard 轉後序再求值（遊戲用遞迴下降）
//   - 可不可以湊出來用「子集合動態規劃」窮舉（遊戲用遞迴配對）

const bgcd = (a, b) => { if (a < 0n) a = -a; if (b < 0n) b = -b; while (b) [a, b] = [b, a % b]; return a; };
export class Q {
  constructor(n, d = 1n) {
    n = BigInt(n); d = BigInt(d);
    if (d === 0n) throw new Error('分母為 0');
    if (d < 0n) { n = -n; d = -d; }
    const g = bgcd(n, d) || 1n;
    this.n = n / g; this.d = d / g;
  }
  add(o) { return new Q(this.n * o.d + o.n * this.d, this.d * o.d); }
  mul(o) { return new Q(this.n * o.n, this.d * o.d); }
  neg() { return new Q(-this.n, this.d); }
  inv() { return new Q(this.d, this.n); }
  get zero() { return this.n === 0n; }
}
function factor(k) {
  const f = new Map();
  for (let p = 2; p * p <= k; p++) while (k % p === 0) { f.set(p, (f.get(p) || 0) + 1); k /= p; }
  if (k > 1) f.set(k, (f.get(k) || 0) + 1);
  return f;
}
function sqf(k) {
  let o = 1, i = 1;
  for (const [p, e] of factor(k)) { o *= p ** Math.floor(e / 2); if (e % 2) i *= p; }
  return [o, i];
}
const clean = (m) => { for (const [k, v] of m) if (v.zero) m.delete(k); return m; };
export const V = {
  rat: (n, d = 1) => clean(new Map([[1, new Q(n, d)]])),
  root(k) { const [o, i] = sqf(k); return clean(new Map([[i, new Q(o)]])); },
  add(x, y) { const m = new Map(x); for (const [k, v] of y) m.set(k, m.has(k) ? m.get(k).add(v) : v); return clean(m); },
  neg(x) { return new Map([...x].map(([k, v]) => [k, v.neg()])); },
  sub(x, y) { return V.add(x, V.neg(y)); },
  mul(x, y) {
    let m = new Map();
    for (const [a, u] of x) for (const [b, w] of y) { const [o, i] = sqf(a * b); m = V.add(m, new Map([[i, u.mul(w).mul(new Q(o))]])); }
    return clean(m);
  },
  isZero: (x) => x.size === 0,
  eq: (x, y) => V.sub(x, y).size === 0,
  // 倒數：設 y = Σ c_j √b_j（b_j 跑遍所有質因數子集合的乘積），解 x·y = 1
  inv(x) {
    if (x.size === 0) throw new Error('除以 0');
    const primes = [...new Set([...x.keys()].flatMap((m) => [...factor(m).keys()]))];
    let basis = [1];
    for (const p of primes) basis = basis.concat(basis.map((b) => b * p));
    const n = basis.length, idx = new Map(basis.map((b, i) => [b, i]));
    const M = basis.map(() => basis.map(() => new Q(0)));
    basis.forEach((bj, j) => {
      for (const [m, c] of x) { const [o, i] = sqf(m * bj); M[idx.get(i)][j] = M[idx.get(i)][j].add(c.mul(new Q(o))); }
    });
    const rhs = basis.map((b) => new Q(b === 1 ? 1 : 0));
    for (let col = 0; col < n; col++) {
      const piv = M.findIndex((row, r) => r >= col && !row[col].zero);
      if (piv < 0) throw new Error('矩陣不可逆');
      [M[col], M[piv]] = [M[piv], M[col]];
      [rhs[col], rhs[piv]] = [rhs[piv], rhs[col]];
      const iv = M[col][col].inv();
      for (let c = 0; c < n; c++) M[col][c] = M[col][c].mul(iv);
      rhs[col] = rhs[col].mul(iv);
      for (let r = 0; r < n; r++) {
        if (r === col || M[r][col].zero) continue;
        const f = M[r][col].neg();
        for (let c = 0; c < n; c++) M[r][c] = M[r][c].add(M[col][c].mul(f));
        rhs[r] = rhs[r].add(rhs[col].mul(f));
      }
    }
    return clean(new Map(basis.map((b, i) => [b, rhs[i]])));
  },
  div(x, y) { return V.mul(x, V.inv(y)); },
  num(x) { let s = 0; for (const [m, c] of x) s += (Number(c.n) / Number(c.d)) * Math.sqrt(m); return s; },
};

// 卡片寫法：「6」「√8」「2√3」
export function card(text) {
  const t = String(text).trim();
  let m = /^(\d*)√(\d+)$/.exec(t);
  if (m) return V.mul(V.rat(m[1] ? Number(m[1]) : 1), V.root(Number(m[2])));
  m = /^(\d+)$/.exec(t);
  if (m) return V.rat(Number(m[1]));
  throw new Error(`看不懂的卡片 ${text}`);
}
// 目標寫法：「12」「3√2」「5 + 2√6」「8 − 2√15」「√7」
export function targetValue(text) {
  const s = String(text).replace(/\s+/g, '').replace(/−/g, '-');
  const parts = s.match(/[+-]?[^+-]+/g);
  let v = new Map();
  for (const p of parts) {
    const sign = p.startsWith('-') ? -1 : 1;
    const body = p.replace(/^[+-]/, '');
    v = V.add(v, V.mul(V.rat(sign), card(body)));
  }
  return v;
}
// 算式 "[0]*([1]+[2])"：回傳 {value, used}；用 shunting-yard
export function evaluate(src, cards) {
  const toks = [];
  for (let i = 0; i < src.length; i++) {
    const ch = src[i];
    if (ch === '[') { const j = src.indexOf(']', i); toks.push({ k: 'n', v: Number(src.slice(i + 1, j)) }); i = j; }
    else if ('+-*/()'.includes(ch)) toks.push({ k: ch });
    else if (ch !== ' ') throw new Error(`怪字元 ${ch}`);
  }
  const prec = { '+': 1, '-': 1, '*': 2, '/': 2 };
  const out = [], ops = [];
  for (const t of toks) {
    if (t.k === 'n') out.push(t);
    else if (t.k === '(') ops.push(t);
    else if (t.k === ')') { while (ops.length && ops.at(-1).k !== '(') out.push(ops.pop()); if (!ops.length) throw new Error('括號'); ops.pop(); }
    else { while (ops.length && ops.at(-1).k !== '(' && prec[ops.at(-1).k] >= prec[t.k]) out.push(ops.pop()); ops.push(t); }
  }
  while (ops.length) { const o = ops.pop(); if (o.k === '(') throw new Error('括號'); out.push(o); }
  const st = [], used = cards.map(() => 0);
  for (const t of out) {
    if (t.k === 'n') { used[t.v]++; st.push(card(cards[t.v])); continue; }
    const b = st.pop(), a = st.pop();
    if (!a || !b) throw new Error('算式不完整');
    st.push(t.k === '+' ? V.add(a, b) : t.k === '-' ? V.sub(a, b) : t.k === '*' ? V.mul(a, b) : V.div(a, b));
  }
  if (st.length !== 1) throw new Error('算式不完整');
  return { value: st[0], used };
}
// 子集合動態規劃：values（浮點）全部用上、可不可以湊出 target；回傳湊法的「值」個數（粗估）
export function reachable(values, target) {
  const n = values.length, full = (1 << n) - 1;
  const memo = new Map();
  const close = (a, b) => Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(a), Math.abs(b));
  const get = (mask) => {
    if (memo.has(mask)) return memo.get(mask);
    const res = [];
    if ((mask & (mask - 1)) === 0) res.push(values[Math.log2(mask)]);
    else {
      for (let sub = (mask - 1) & mask; sub > 0; sub = (sub - 1) & mask) {
        const other = mask ^ sub;
        if (sub < other) continue; // 每一組只拆一次（+、× 交換，−、÷ 兩個方向都算）
        for (const a of get(sub)) for (const b of get(other)) {
          res.push(a + b, a - b, b - a, a * b);
          if (Math.abs(b) > 1e-12) res.push(a / b);
          if (Math.abs(a) > 1e-12) res.push(b / a);
        }
      }
    }
    memo.set(mask, res);
    return res;
  };
  return get(full).filter((v) => close(v, target)).length;
}
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_RADICAL_MAKE_EXACT_MJS_F191DE90C9

# math-practice-kit/assets/games/tests/radical-make/engine.test.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/radical-make/engine.test.mjs")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/radical-make/engine.test.mjs" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_RADICAL_MAKE_ENGINE_TEST_MJS_13AFFA4194'
// 根式湊數：固定種子大量出題，用 _exact.mjs 的獨立驗算器檢查
//  1. 每一關的每一題：出題答案用獨立的精確運算等於目標；目標夠漂亮；獨立窮舉也找得到湊法
//  2. 照引擎的提示一步一步走，一定走得到終點，而且整條算式獨立驗算等於目標（解可驗證）
//  3. 每一步的選項：正解的值正確、誤解選項都不等於正解，五種誤解在題庫中都能觸發
//  4. 卡死判斷和獨立窮舉一致；退一步完全回到原狀；卡死時不能再合成
import test from 'node:test';
import assert from 'node:assert/strict';
import {
  GAME_ID, LEVELS, KINDS, makePuzzle, newState, combine, undo, reset, resultOptions, finalCheck, hintFor,
  makeCheck, levelScore, SCORING, OPS, distractors,
} from '../../site/games/radical-make/engine.js';
import * as Rad from '../../site/games/radical-make/radical.js';
import { V, card, targetValue, evaluate, reachable } from './_exact.mjs';

const N = 250; // 每關題數（6 關共 1500 題）
const toV = (radValue) => { let v = new Map(); for (const t of radValue) v = V.add(v, V.mul(V.rat(t.n, t.d), V.root(t.m))); return v; };
const exprValue = (expr, cards) => evaluate(expr.replace(/^\((.*)\)$/, '$1'), cards).value;

test('GAME_ID、關卡、誤解代碼', () => {
  assert.equal(GAME_ID, 'radical-make');
  assert.deepEqual(LEVELS.map((l) => l.id), [1, 2, 3, 4, 5, 6]);
  assert.deepEqual(Object.keys(KINDS).sort(), ['coef_into_root', 'cross_term_missing', 'radicand_add', 'rationalize_forget', 'unlike_terms_merged']);
});

test(`出題：每關 ${N} 題獨立驗算有解`, () => {
  for (const L of LEVELS) {
    for (let seed = 1; seed <= N; seed++) {
      const p = makePuzzle(L.id, seed);
      if (seed <= 20) assert.deepEqual(makePuzzle(L.id, seed), p, '同一個種子要出同一題');
      assert.equal(p.cards.length, L.id === 1 ? 3 : 4);
      const target = targetValue(p.target);
      assert.ok(V.eq(target, toV(p.targetValue)), `L${L.id} seed ${seed} 目標寫法 ${p.target} 和值不一致`);
      // 出題答案：每張卡剛好用一次、獨立精確運算等於目標
      const { value, used } = evaluate(p.answer, p.cards);
      assert.deepEqual(used, p.cards.map(() => 1), `L${L.id} seed ${seed} 答案沒有每張卡各用一次`);
      assert.ok(V.eq(value, target), `L${L.id} seed ${seed} ${p.cards} 的答案 ${p.answer} ≠ ${p.target}`);
      // 目標：正的、係數都是整數、不等於任何一張卡
      assert.ok(V.num(target) > 0);
      for (const c of target.values()) assert.equal(c.d, 1n, `L${L.id} seed ${seed} 目標有分數 ${p.target}`);
      for (const c of p.cards) assert.ok(!V.eq(card(c), target), `L${L.id} seed ${seed} 目標就是卡片 ${c}`);
      // 獨立窮舉（子集合動態規劃）也找得到
      assert.ok(reachable(p.cards.map((c) => V.num(card(c))), V.num(target)) > 0, `L${L.id} seed ${seed} 獨立窮舉湊不出來`);
      // 第 5 關的目標要用到乘法公式：卡片是兩兩相同的一組
      if (L.id === 5) assert.equal(new Set(p.cards).size, 2);
    }
  }
});

test(`照提示走：每關 ${N} 題都走得到終點，整條算式獨立驗算等於目標`, () => {
  for (const L of LEVELS) {
    for (let seed = 1; seed <= N; seed++) {
      const p = makePuzzle(L.id, seed);
      let st = newState(p);
      for (let guard = 0; !st.done && guard < 5; guard++) {
        const h = hintFor(st, 3);
        assert.ok(h.move, `L${L.id} seed ${seed} 第 ${guard + 1} 步沒有提示可走`);
        const res = combine(st, h.move.a, h.move.op, h.move.b);
        assert.ok(!res.error);
        st = res.state;
        assert.equal(st.dead, false, `L${L.id} seed ${seed} 照提示走竟然卡死`);
      }
      assert.equal(st.done, true);
      const fc = finalCheck(st);
      assert.equal(fc.ok, true, `L${L.id} seed ${seed} 引擎自己的驗算沒過`);
      assert.ok(V.eq(exprValue(st.items[0].expr, p.cards), targetValue(p.target)), `L${L.id} seed ${seed} 算式 ${fc.src} 獨立驗算 ≠ 目標`);
    }
  }
});

test('每一步的選項：正解正確、誤解不等於正解；五種誤解都能觸發', () => {
  const seen = Object.fromEntries(Object.keys(KINDS).map((k) => [k, 0]));
  let checked = 0;
  const visit = (st, depth) => {
    const cards = st.puzzle.cards;
    for (const A of st.items) for (const B of st.items) {
      if (A === B) continue;
      for (const op of OPS) {
        const ro = resultOptions(st, A.id, op, B.id);
        const a = exprValue(A.expr, cards), b = exprValue(B.expr, cards);
        if (op === '/' && V.isZero(b)) { assert.equal(ro.error, 'div_zero'); continue; }
        const right = op === '+' ? V.add(a, b) : op === '-' ? V.sub(a, b) : op === '*' ? V.mul(a, b) : V.div(a, b);
        assert.ok(V.eq(toV(ro.right), right), `${A.text} ${op} ${B.text} 的正解算錯`);
        if (!ro.options) continue;
        checked++;
        assert.equal(ro.options.filter((o) => o.kind === 'ok').length, 1);
        for (const o of ro.options) {
          if (o.kind === 'ok') { assert.ok(V.eq(toV(o.value), right)); continue; }
          assert.ok(KINDS[o.kind]);
          assert.ok(!V.eq(toV(o.value), right), `${A.text} ${op} ${B.text} 的誤解選項 ${o.text} 竟然等於正解`);
          seen[o.kind]++;
          // 卡片對卡片時，用獨立公式重算誤解的值
          if (A.card && B.card) {
            const ra = /^√(\d+)$/.exec(A.text)?.[1], rb = /^√(\d+)$/.exec(B.text)?.[1];
            if (o.kind === 'radicand_add') assert.ok(V.eq(toV(o.value), V.root(op === '+' ? Number(ra) + Number(rb) : Number(ra) - Number(rb))));
            if (o.kind === 'coef_into_root') {
              const n = /^\d+$/.test(A.text) ? Number(A.text) : Number(B.text);
              assert.ok(V.eq(toV(o.value), V.root(n * Number(ra || rb))));
            }
            if (o.kind === 'rationalize_forget') {
              // b = c√m 時，忘了除以 m 的結果是 a√m / c = a·b·m / b²
              assert.equal(b.size, 1);
              const [[m]] = [...b];
              assert.ok(V.eq(V.mul(toV(o.value), V.mul(b, b)), V.mul(V.mul(a, b), V.rat(m))), `${A.text} ÷ ${B.text} 的有理化誤解值不對：${o.text}`);
            }
          }
        }
        if (depth > 0) {
          const next = combine(st, A.id, op, B.id).state;
          if (!next.done && next.items.length > 1) visit(next, depth - 1);
        }
      }
    }
  };
  // 第 5、6 關要走到第三步（兩個括號都合成好）才會出現「漏了交叉項」，所以多看一層
  for (const L of LEVELS) for (let seed = 1; seed <= 40; seed++) visit(newState(makePuzzle(L.id, seed)), L.id >= 5 ? 2 : 1);
  for (const [k, n] of Object.entries(seen)) assert.ok(n > 0, `${k} 從未出現在選項中`);
  assert.ok(checked > 1000);
});

test('卡死：和獨立窮舉一致；退一步完全回到原狀；卡死時鎖住', () => {
  let deadSeen = 0, aliveSeen = 0;
  for (const L of LEVELS) for (let seed = 1; seed <= 60; seed++) {
    const st0 = newState(makePuzzle(L.id, seed));
    for (const A of st0.items) for (const B of st0.items) {
      if (A === B) continue;
      for (const op of OPS) {
        const res = combine(st0, A.id, op, B.id);
        if (res.error) { assert.equal(res.error, 'div_zero'); continue; }
        const st = res.state;
        const vals = st.items.map((x) => V.num(exprValue(x.expr, st.puzzle.cards)));
        const can = reachable(vals, V.num(targetValue(st.puzzle.target))) > 0;
        assert.equal(st.dead, !can && !st.done, `L${L.id} seed ${seed} ${A.text}${op}${B.text} 卡死判斷和獨立窮舉不一致`);
        if (st.dead) {
          deadSeen++;
          assert.equal(combine(st, st.items[0].id, '+', st.items[1]?.id ?? st.items[0].id).error, 'locked');
          assert.equal(hintFor(st, 2).undo, true, '卡死時的提示要叫孩子退一步');
        } else aliveSeen++;
        const back = undo(st);
        assert.deepEqual(back, st0, '退一步要完全回到原狀');
      }
    }
    assert.deepEqual(reset(st0), newState(st0.puzzle));
  }
  assert.ok(deadSeen > 100 && aliveSeen > 100, `卡死 ${deadSeen}、沒卡死 ${aliveSeen}`);
});

test('makeCheck：格式錯誤、重複用卡、少用卡、除以 0', () => {
  const cards = ['√2', '√8', '3'];
  assert.equal(makeCheck('[0]*[1]+[2]', cards, '7').ok, true);
  assert.equal(makeCheck('[0]*[1]+', cards, '7').complete, false);
  assert.equal(makeCheck('[0][1]', cards, '7').error, '兩張數字卡中間要放運算符號');
  assert.equal(makeCheck('[0]+[0]+[2]', cards, '7').error, '每張卡片只能用一次');
  assert.equal(makeCheck('[0]*[1]', cards, '4').error, '每張卡片都要用到');
  assert.equal(makeCheck('[2]/([0]-[0])', ['√2', '√2', '3'], '0').error, '每張卡片只能用一次');
  assert.equal(makeCheck('[2]/([0]-[1])', ['√2', '√2', '3'], '0').error, '不能除以 0');
  assert.equal(makeCheck('([0]', cards, '7').complete, false);
});

test('精確根式運算與最簡根式寫法（抽查，和獨立驗算器比對）', () => {
  const samples = [['√2', '+', '√8', '3√2'], ['√12', '/', '√3', '2'], ['6', '/', '√3', '2√3'], ['√6', '*', '√3', '3√2']];
  for (const [a, op, b, want] of samples) {
    const x = Rad.parse(a), y = Rad.parse(b);
    const v = op === '+' ? Rad.add(x, y) : op === '/' ? Rad.div(x, y) : Rad.mul(x, y);
    assert.equal(Rad.text(v), want);
    assert.ok(V.eq(toV(v), targetValue(want)));
  }
  const s = Rad.add(Rad.parse('√2'), Rad.parse('√3'));
  const q = Rad.div(s, Rad.sub(Rad.parse('√3'), Rad.parse('√2')));
  assert.equal(Rad.text(q), '5 + 2√6');
  const big = Rad.add(s, Rad.parse('√5'));
  assert.ok(V.eq(toV(Rad.inv(big)), V.inv(toV(big))), '三項的倒數和高斯消去結果一致');
  assert.equal(Rad.text(Rad.div(Rad.parse('√2'), Rad.rat(2))), '√2/2');
});

test('誤解選項的寫法：卡片寫成 √8 時，√2 + √8 會出現 √10', () => {
  const st = newState({ level: 3, seed: 1, cards: ['√2', '√8', '2', '√18'], target: '10√2', targetValue: Rad.parse('10√2') });
  const [c0, c1, c2] = st.items;
  const ds = distractors(c0, '+', c1).map((d) => [d.kind, Rad.text(d.value)]);
  assert.deepEqual(ds, [['radicand_add', '√10']]);
  assert.deepEqual(distractors(c2, '*', c0).map((d) => [d.kind, Rad.text(d.value)]), [['coef_into_root', '2']]);
  assert.deepEqual(distractors(c2, '+', c1).map((d) => [d.kind, Rad.text(d.value)]), [['unlike_terms_merged', '4√2']]);
  assert.deepEqual(distractors(c2, '/', c0).map((d) => [d.kind, Rad.text(d.value)]), [['rationalize_forget', '2√2']]);
});

test('計分：錯誤、卡死、提示扣分，不低於最低分', () => {
  assert.equal(levelScore({}), SCORING.full);
  assert.equal(levelScore({ errors: 2, deadEnds: 1, hints: 1 }), 100 - 10 - 5 - 10);
  assert.equal(levelScore({ errors: 50 }), SCORING.min);
});
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_RADICAL_MAKE_ENGINE_TEST_MJS_13AFFA4194

# math-practice-kit/assets/games/tests/step-board/_suite.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/step-board/_suite.mjs")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/step-board/_suite.mjs" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_STEP_BOARD_SUITE_MJS_44358BC942'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
// 三個 content 共用的測試流程：固定種子跑 N 題，逐步驗證
//  1. validateProblem 無問題（卡槽 ≤3、卡片文字不重複、誘答不在 accept…）
//  2. 每組 accept 用「獨立驗算器」確認數學正確
//  3. 每張誘答卡放進任何槽，驗算器都判定不成立；且有一條同 kind 的診斷規則指到它
//  4. 每條 diagnose 規則都能用「畫面上做得到的放法」觸發出自己的 kind（同一張卡不能放兩格）
//  3b. 誘答卡的 value 不可等於任何正解卡的 value（文字不同但值相同，例如 15 與 +15，會讓誘答在某格成立）
//  5. 最後答案與獨立重算一致、數字範圍合理（由各 content 測試提供）
import assert from 'node:assert/strict';
import { isDeepStrictEqual } from 'node:util';
import { mulberry32, validateProblem, slotIds, checkStep, uiPlacementForRule, cardById } from '../../site/games/step-board/engine.js';

export const N = 2000;

export function runSuite(content, { verify, checkAnswer, checkRange }) {
  const triggered = new Set();
  const trapKinds = new Set();
  let steps = 0;
  for (let seed = 1; seed <= N; seed++) {
    const p = content.makeProblem(mulberry32(seed));
    const issues = validateProblem(p);
    assert.deepEqual(issues, [], `seed ${seed}：${issues.join('；')}`);
    checkAnswer(p, seed);
    checkRange(p, seed);
    p.steps.forEach((step, i) => {
      steps++;
      const slots = slotIds(step);
      const values = (pl) => Object.fromEntries(slots.map((s) => [s, cardById(step, pl[s])?.value]));
      for (const ans of step.accept) {
        assert.ok(verify(p, i, values(ans), step), `seed ${seed} 第${i + 1}步 accept 不成立：${JSON.stringify(ans)}`);
        assert.equal(checkStep(step, ans).ok, true);
      }
      for (const card of step.cards.filter((c) => c.trap)) {
        trapKinds.add(card.trap);
        for (const ans of step.accept) for (const s of slots) {
          const good = cardById(step, ans[s]);
          if (card.value !== undefined && good?.value !== undefined) {
            assert.ok(!isDeepStrictEqual(card.value, good.value), `seed ${seed} 第${i + 1}步 誘答 ${card.text} 和正解卡 ${good.text} 的值相同（文字不同但值一樣，誘答會在某格成立）`);
          }
        }
        assert.ok(content.kinds[card.trap], `誘答 kind ${card.trap} 沒有中文說明`);
        for (const slot of slots) {
          const pl = { ...step.accept[0], [slot]: card.id };
          assert.equal(verify(p, i, values(pl), step), false, `seed ${seed} 第${i + 1}步 誘答 ${card.text} 放在 ${slot} 竟然成立`);
          assert.equal(checkStep(step, pl).ok, false);
        }
        const rule = (step.diagnose || []).find((r) => r.kind === card.trap && Object.values(r.when).some((w) => [].concat(w).includes(card.id)));
        assert.ok(rule, `seed ${seed} 第${i + 1}步 誘答 ${card.text}（${card.trap}）沒有對應的診斷規則`);
      }
      for (const rule of step.diagnose || []) {
        const pl = uiPlacementForRule(step, rule);
        assert.ok(pl, `seed ${seed} 第${i + 1}步 規則 ${rule.kind}（${JSON.stringify(rule.when)}）在畫面上觸發不了：要把同一張卡放兩格，或一定被前面的規則搶走`);
        assert.equal(new Set(Object.values(pl)).size, Object.values(pl).length, '同一張卡不能放兩格');
        const res = checkStep(step, pl);
        assert.equal(res.ok, false, `seed ${seed} 第${i + 1}步 規則 ${rule.kind} 的放法竟然被接受`);
        assert.equal(res.kind, rule.kind, `seed ${seed} 第${i + 1}步 規則 ${rule.kind} 被前面的規則 ${res.kind} 搶走`);
        assert.ok(res.wrongSlots.length > 0);
        assert.ok(content.kinds[rule.kind], `kind ${rule.kind} 沒有中文說明`);
        triggered.add(rule.kind);
      }
    });
  }
  // 每一種登記的誤解，在 N 題中至少被某條規則觸發過
  for (const k of Object.keys(content.kinds)) assert.ok(triggered.has(k), `誤解 ${k} 在 ${N} 題中從未能觸發`);
  return { steps, triggered: triggered.size, trapKinds: trapKinds.size };
}
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_STEP_BOARD_SUITE_MJS_44358BC942

# math-practice-kit/assets/games/tests/step-board/engine.test.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/step-board/engine.test.mjs")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/step-board/engine.test.mjs" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_STEP_BOARD_ENGINE_TEST_MJS_1F1D3FBC76'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
import test from 'node:test';
import assert from 'node:assert/strict';
import {
  mulberry32, shuffle, slotIds, emptyPlacement, checkStep, revealHint, stepScore, problemScore,
  buildStep, validateProblem, placementForRule, uiPlacementForRule, SCORING,
} from '../../site/games/step-board/engine.js';
import { renderMath, plainMath } from '../../site/games/step-board/render-math.js';
import { CONTENTS, getContent, kindLabel, stepLabel } from '../../site/games/step-board/content/index.js';

// 範例步驟：3x + [a] = [b]（文件中的格式）
const step = {
  goal: '移項',
  line: ['3x', '+', { slot: 'a' }, '=', { frac: [[{ slot: 'n' }], ['2']] }],
  cards: [{ id: 'c1', text: '5' }, { id: 'c2', text: '−5', trap: 'sign_not_flipped' }, { id: 'c3', text: '7' }],
  accept: [{ a: 'c1', n: 'c3' }, { a: 'c3', n: 'c1' }],
  diagnose: [{ when: { a: 'c2' }, kind: 'sign_not_flipped', feedback: '沒變號' }],
  hints: ['一', '二', '三'],
};

test('slotIds 走訪分數內的卡槽', () => {
  assert.deepEqual(slotIds(step), ['a', 'n']);
  assert.deepEqual(emptyPlacement(step), { a: null, n: null });
});

test('checkStep：空格、正確、等價寫法、診斷、後備', () => {
  let r = checkStep(step, { a: 'c1' });
  assert.equal(r.kind, 'incomplete');
  assert.deepEqual(r.wrongSlots, ['n']);
  assert.equal(checkStep(step, { a: 'c1', n: 'c3' }).ok, true);
  assert.equal(checkStep(step, { a: 'c3', n: 'c1' }).ok, true, '等價寫法要接受');
  r = checkStep(step, { a: 'c2', n: 'c3' });
  assert.equal(r.ok, false);
  assert.equal(r.kind, 'sign_not_flipped');
  assert.deepEqual(r.wrongSlots, ['a']);
  r = checkStep(step, { a: 'c1', n: 'c2' });
  assert.equal(r.kind, 'other');
  assert.deepEqual(r.wrongSlots, ['n']);
});

test('revealHint 指出第一個錯的槽與正確卡', () => {
  assert.deepEqual(revealHint(step, { a: 'c2', n: 'c3' }), { slot: 'a', cardId: 'c1' });
  assert.equal(revealHint(step, { a: 'c1', n: 'c3' }), null);
});

test('計分：完成才得分、提示扣分不歸零、錯誤扣小分有上限、零錯零提示加成', () => {
  assert.equal(stepScore({}), SCORING.stepBase);
  assert.equal(stepScore({ hintLevel: 1 }), 8);
  assert.equal(stepScore({ hintLevel: 3 }), 4);
  assert.equal(stepScore({ errors: 1 }), 9);
  assert.equal(stepScore({ errors: 50 }), 7, '錯誤扣分有上限');
  assert.equal(stepScore({ errors: 50, hintLevel: 3 }), SCORING.stepMin, '不會歸零');
  assert.ok(stepScore({ errors: 50, hintLevel: 3 }) > 0);
  const clean = problemScore([{}, {}, {}]);
  assert.equal(clean.total, 35);
  assert.equal(clean.bonus, 5);
  assert.equal(problemScore([{}, { hintLevel: 1 }]).bonus, 0);
});

test('buildStep 洗牌並換成中性 id，規則跟著換', () => {
  const s = buildStep({
    key: 'k', goal: 'g', hints: ['1', '2', '3'],
    line: [{ slot: 'a' }],
    cards: [{ key: 'right', text: 'A' }, { key: 'wrong', text: 'B', trap: 'x' }],
    accept: [{ a: 'right' }],
    diagnose: [{ when: { a: 'wrong' }, kind: 'x', feedback: 'f' }],
  }, mulberry32(3));
  assert.ok(s.cards.every((c) => /^c\d+$/.test(c.id) && !('key' in c)));
  const right = s.cards.find((c) => c.text === 'A').id;
  const wrong = s.cards.find((c) => c.text === 'B').id;
  assert.deepEqual(s.accept, [{ a: right }]);
  assert.equal(checkStep(s, placementForRule(s, s.diagnose[0])).kind, 'x');
  assert.equal(checkStep(s, { a: wrong }).kind, 'x');
  assert.throws(() => buildStep({ key: 'k', line: [], cards: [], accept: [{ a: 'nope' }] }));
});

test('validateProblem 抓出常見錯誤', () => {
  assert.deepEqual(validateProblem({ steps: [step] }), []);
  const bad = { ...step, accept: [{ a: 'c2', n: 'c3' }], hints: ['1'] };
  const issues = validateProblem({ steps: [bad] });
  assert.ok(issues.some((s) => s.includes('誘答卡')));
  assert.ok(issues.some((s) => s.includes('三層')));
  const four = { ...step, line: [{ slot: 'a' }, { slot: 'b' }, { slot: 'c' }, { slot: 'd' }] };
  assert.ok(validateProblem({ steps: [four] }).some((s) => s.includes('超過 3')));
});

test('亂數可重現、洗牌不遺失元素', () => {
  const a = mulberry32(42), b = mulberry32(42);
  for (let i = 0; i < 5; i++) assert.equal(a(), b());
  const arr = [1, 2, 3, 4, 5, 6];
  assert.deepEqual(shuffle(arr, mulberry32(1)).sort(), arr);
});

test('renderMath：分數、上標、線段、減號、跳脫', () => {
  assert.equal(renderMath('[frac:3|4]'), '<span class="frac"><span>3</span><span>4</span></span>');
  assert.equal(renderMath('x^2 - 9'), 'x<sup>2</sup> − 9');
  assert.equal(renderMath('[seg:AB]'), '<span class="overline">AB</span>');
  assert.equal(renderMath('−[frac:x^2|2]'), '−<span class="frac"><span>x<sup>2</sup></span><span>2</span></span>');
  assert.equal(renderMath('<b>'), '&lt;b&gt;');
  assert.equal(plainMath('−[frac:3|4]'), '−3/4');
  assert.equal(plainMath('x^2 + [seg:AB]'), 'x² + 線段AB');
});

test('content 清單與中文標籤', () => {
  assert.deepEqual(CONTENTS.map((c) => c.id), ['linear-equation', 'proportion', 'poly-division']);
  for (const c of CONTENTS) {
    assert.ok(c.title && c.unit && typeof c.makeProblem === 'function');
    assert.match(c.id, /^[a-z0-9-]{2,40}$/);
  }
  assert.equal(getContent('nope'), null);
  assert.equal(kindLabel('sign_not_flipped', 'linear-equation'), '移項沒有變號');
  assert.equal(kindLabel('unknown_kind'), 'unknown_kind');
  assert.equal(stepLabel('move', 'linear-equation'), '移項');
});

test('uiPlacementForRule：只用畫面做得到的放法，做不到就回傳 null', () => {
  const s = {
    goal: 'g', hints: ['1', '2', '3'],
    line: [{ slot: 'a' }, '=', { slot: 'b' }],
    cards: [{ id: 'c1', text: '5' }, { id: 'c2', text: '7' }, { id: 'c3', text: '−5', trap: 'k' }],
    accept: [{ a: 'c1', b: 'c2' }],
    diagnose: [
      { when: { a: 'c3' }, kind: 'k', feedback: 'f' },
      { when: { a: 'c2' }, kind: 'swap', feedback: 'f' },
      { when: { a: 'c2', b: 'c2' }, kind: 'dup', feedback: '要同一張卡放兩格' },
      { when: { a: 'c3' }, kind: 'shadowed', feedback: '永遠被第一條搶走' },
    ],
  };
  const ok = uiPlacementForRule(s, s.diagnose[1]);
  assert.equal(ok.a, 'c2');
  assert.notEqual(ok.b, 'c2', '同一張卡不能放兩格');
  assert.equal(checkStep(s, ok).kind, 'swap');
  assert.equal(uiPlacementForRule(s, s.diagnose[2]), null);
  assert.equal(uiPlacementForRule(s, s.diagnose[3]), null);
  const old = placementForRule(s, s.diagnose[1]);
  assert.equal(old.a, old.b, '舊的 placementForRule 會把同一張卡放兩格，所以測試改用 uiPlacementForRule');
});

test('先選規則模式：每一步的正確規則都在 rules 裡，而且至少還有一個干擾規則', () => {
  for (const c of CONTENTS) {
    const names = c.rules || c.stepLabels;
    assert.ok(Object.keys(names).length >= 2, `${c.id} 規則太少，選規則沒有意義`);
    for (let seed = 1; seed <= 50; seed++) {
      const p = c.makeProblem(mulberry32(seed));
      for (const st of p.steps) {
        const id = c.ruleOf ? c.ruleOf(st.key) : st.rule || st.key;
        assert.ok(names[id], `${c.id} 步驟 ${st.key} 的規則 ${id} 沒有名稱`);
      }
    }
  }
});
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_STEP_BOARD_ENGINE_TEST_MJS_1F1D3FBC76

# math-practice-kit/assets/games/tests/step-board/linear-equation.test.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/step-board/linear-equation.test.mjs")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/step-board/linear-equation.test.mjs" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_STEP_BOARD_LINEAR_EQUATION_TEST_MJS_9ED9E9E567'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
import test from 'node:test';
import assert from 'node:assert/strict';
import content from '../../site/games/step-board/content/linear-equation.js';
import { runSuite, N } from './_suite.mjs';

// 獨立的有理數工具（不用 content/format.js，避免共用同一份錯誤）
const g = (a, b) => (b ? g(b, a % b) : Math.abs(a));
const R = (n, d = 1) => { const s = d < 0 ? -1 : 1, k = g(n, d) || 1; return { n: (s * n) / k, d: (s * d) / k }; };
const eq = (a, b) => a && b && a.n * b.d === b.n * a.d;
const solution = ({ a, b, c, d }) => R(d - b, a - c);

// 一行「左 = 右」：每側是 {x 係數, k 常數}；要求 x 全在一側、常數全在另一側，且被原方程式的解滿足
function holds(L, R0, X, { xLeftOnly }) {
  const pureX = (s) => s.x !== 0 && s.k === 0;
  const pureK = (s) => s.x === 0;
  const form = (pureX(L) && pureK(R0)) || (!xLeftOnly && pureK(L) && pureX(R0));
  if (!form) return false;
  const ax = L.x - R0.x, k = R0.k - L.k;
  return ax * X.n === k * X.d;
}
const side = (...vs) => vs.reduce((s, v) => ({ x: s.x + (v?.x ?? 0), k: s.k + (v?.k ?? 0) }), { x: 0, k: 0 });

function verify(p, i, v) {
  const X = solution(p.params);
  const { a, d } = p.params;
  if (i === 0) {
    if (!v.a || !v.b) return false;
    return holds(side({ x: a }, v.a), side({ k: d }, v.b), X, { xLeftOnly: true });
  }
  if (i === 1) {
    if (!v.a || !v.b) return false;
    return holds(side(v.a), side(v.b), X, { xLeftOnly: false });
  }
  // 第 3 步：x = n/d = r
  if (!v.n || !v.d || !v.r || v.d.n === 0) return false;
  const frac = R(v.n.n * v.d.d, v.n.d * v.d.n);
  return eq(frac, X) && eq(v.r, X) && v.r.n === X.n && v.r.d === X.d; // r 必須是最簡分數
}

test(`linear-equation：${N} 題逐步驗證`, () => {
  let fracCount = 0;
  const stat = runSuite(content, {
    verify,
    checkAnswer(p) {
      const X = solution(p.params);
      assert.deepEqual(p.answer, X);
      if (X.d !== 1) {
        fracCount++;
        const r = p.steps[2].cards.find((c) => c.id === p.steps[2].accept[0].r);
        assert.match(r.text, /\[frac:\d+\|\d+\]/, '非整數解要用 [frac] 呈現');
      }
    },
    checkRange(p) {
      const { a, b, c, d } = p.params;
      assert.ok(a !== c && a && b && c && d);
      assert.ok(Math.abs(a) <= 12 && Math.abs(c) <= 9 && Math.abs(b) <= 15 && Math.abs(d) <= 45);
      const X = solution(p.params);
      assert.ok(X.d <= 6 && Math.abs(X.n) <= 30 && X.n !== 0);
      assert.equal(p.steps.length, 3);
    },
  });
  assert.ok(fracCount > N * 0.2, `非整數解太少：${fracCount}`);
  assert.ok(stat.steps === N * 3);
});
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_STEP_BOARD_LINEAR_EQUATION_TEST_MJS_9ED9E9E567

# math-practice-kit/assets/games/tests/step-board/poly-division.test.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/step-board/poly-division.test.mjs")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/step-board/poly-division.test.mjs" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_STEP_BOARD_POLY_DIVISION_TEST_MJS_F58CA43369'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
import test from 'node:test';
import assert from 'node:assert/strict';
import content from '../../site/games/step-board/content/poly-division.js';
import { runSuite, N } from './_suite.mjs';

// 獨立的多項式長除法（係數以「次方 → 係數」的物件表示）
function longDivide(dividend, divisor) {
  // dividend：[x², x, 常數]；divisor：[a, d]
  let rest = { 2: dividend[0], 1: dividend[1], 0: dividend[2] };
  const [a, d] = divisor;
  const rounds = [];
  const deg = (p) => Math.max(-1, ...Object.keys(p).filter((k) => p[k] !== 0).map(Number));
  while (deg(rest) >= 1) {
    const n = deg(rest);
    const c = rest[n] / a;
    const q = { c, p: n - 1 };
    const product = { [n]: c * a, [n - 1]: c * d };
    const after = { ...rest };
    for (const k of Object.keys(product)) after[k] = (after[k] || 0) - product[k];
    rounds.push({ before: rest, q, product, after });
    rest = after;
  }
  return { rounds, quotient: rounds.map((r) => r.q), remainder: rest[0] || 0 };
}
const colPower = (step, slot) => {
  const tok = step.line.find((t) => t && t.slot === slot);
  return 2 - tok.col;
};

function verify(p, i, v, step) {
  const { rounds } = longDivide(p.params.dividend, p.params.divisor);
  const key = step.key;
  if (key === 'pad_zero') return v.z?.p === 1 && v.z.c === 0 && p.params.dividend[1] === 0;
  const k = Number(key.split('_')[1]) - 1;
  const rd = rounds[k];
  const slots = Object.keys(v);
  if (key.startsWith('quotient')) return v.q?.p === rd.q.p && v.q.c === rd.q.c;
  if (key.startsWith('multiply')) return slots.every((s) => v[s]?.p === colPower(step, s) && v[s].c === rd.product[colPower(step, s)]);
  if (key.startsWith('subtract')) return slots.every((s) => v[s]?.p === colPower(step, s) && v[s].c === (rd.after[colPower(step, s)] || 0));
  if (key === 'result') {
    const Q = v.Q?.poly, R = v.R?.poly;
    if (!Q || !R || R.length !== 1 || Q.length !== 2) return false;
    const [a, d] = p.params.divisor;
    const back = [a * Q[0], a * Q[1] + d * Q[0], d * Q[1] + R[0]];
    return back.every((c, j) => c === p.params.dividend[j]);
  }
  throw new Error('未知步驟 ' + key);
}

test(`poly-division：${N} 題逐步驗證`, () => {
  let missing = 0, withRem = 0, nonMonic = 0;
  runSuite(content, {
    verify,
    checkAnswer(p) {
      const { quotient, remainder, rounds } = longDivide(p.params.dividend, p.params.divisor);
      assert.equal(rounds.length, 2, '一次式除二次式應該剛好兩輪');
      assert.deepEqual(p.answer.quotient, quotient.map((q) => q.c));
      assert.equal(p.answer.remainder, remainder);
      quotient.forEach((q) => assert.ok(Number.isInteger(q.c), '商的係數要是整數'));
      if (p.params.dividend[1] === 0) {
        missing++;
        assert.equal(p.steps[0].key, 'pad_zero', '缺項的題目第一步要補 0');
        assert.equal(p.layout.dividend[1], null);
      }
      if (remainder !== 0) withRem++;
      if (p.params.divisor[0] !== 1) nonMonic++;
    },
    checkRange(p) {
      const all = [...p.params.dividend, ...p.params.divisor];
      all.forEach((c) => assert.ok(Number.isInteger(c) && Math.abs(c) <= 40));
      assert.ok(p.params.dividend[0] !== 0 && p.params.dividend[2] !== 0 && p.params.divisor[1] !== 0);
      assert.ok(p.steps.length === 7 || p.steps.length === 8);
      for (const s of p.steps) if (s.grid && s.grid.row !== 'q') for (const t of s.line) assert.ok(t.col >= 0 && t.col < 3);
    },
  });
  assert.ok(missing > N * 0.3, `缺項題太少：${missing}`);
  assert.ok(withRem > N * 0.4 && nonMonic > N * 0.1);
});
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_STEP_BOARD_POLY_DIVISION_TEST_MJS_F58CA43369

# math-practice-kit/assets/games/tests/step-board/proportion.test.mjs
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/step-board/proportion.test.mjs")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/games/tests/step-board/proportion.test.mjs" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_STEP_BOARD_PROPORTION_TEST_MJS_3C5AAFBE2C'
// 出處：mathruffian-dot/math-game-templates（MIT License，commit 2962322d），本 skill 的修改見 NOTICE.md
import test from 'node:test';
import assert from 'node:assert/strict';
import content from '../../site/games/step-board/content/proportion.js';
import { runSuite, N } from './_suite.mjs';

const OUTER = [0, 3], INNER = [1, 2];
const samePair = (a, b) => [OUTER, INNER].some((p) => p.includes(a) && p.includes(b) && a !== b);
// 由題目的四項獨立解 x：外項積＝內項積
function solveX(terms) {
  const u = terms.indexOf('x');
  const pair = OUTER.includes(u) ? OUTER : INNER;
  const other = pair === OUTER ? INNER : OUTER;
  const partner = pair.find((i) => i !== u);
  return (terms[other[0]] * terms[other[1]]) / terms[partner];
}

function verify(p, i, v) {
  const { terms, u } = p.params;
  const x = solveX(terms);
  if (i === 0) {
    if (!v.p || !v.m || !v.n) return false;
    // x 和 p 必須同為外項或同為內項；m、n 是另一組；數值也要相等
    if (!samePair(u, v.p.pos) || !samePair(v.m.pos, v.n.pos)) return false;
    return v.p.v * x === v.m.v * v.n.v && terms[v.p.pos] === v.p.v && terms[v.m.pos] === v.m.v && terms[v.n.pos] === v.n.v;
  }
  if (i === 1) return !!(v.k && v.v) && v.k.v * x === v.v.v && v.k.v !== v.v.v;
  if (!v.n || !v.d || !v.r || v.d.n === 0) return false;
  return v.n.n * v.d.d === x * v.n.d * v.d.n && v.r.n === x && v.r.d === 1;
}

test(`proportion：${N} 題逐步驗證`, () => {
  const positions = new Set();
  runSuite(content, {
    verify,
    checkAnswer(p) {
      const x = solveX(p.params.terms);
      assert.ok(Number.isInteger(x) && x >= 2);
      assert.deepEqual(p.answer, { n: x, d: 1 });
      positions.add(p.params.u);
    },
    checkRange(p) {
      const nums = p.params.terms.filter((t) => t !== 'x');
      assert.equal(nums.length, 3);
      assert.equal(new Set(nums).size, 3, '三個已知數要不同');
      nums.forEach((t) => assert.ok(Number.isInteger(t) && t >= 2 && t <= 60));
      assert.ok(solveX(p.params.terms) <= 15);
    },
  });
  assert.equal(positions.size, 4, 'x 應出現在四個位置');
});
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_GAMES_TESTS_STEP_BOARD_PROPORTION_TEST_MJS_3C5AAFBE2C

# math-practice-kit/assets/minigames/estimate.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/minigames/estimate.html")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/minigames/estimate.html" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_MINIGAMES_ESTIMATE_HTML_3A585DB092'
<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>估一估</title>
<!--
  單檔暖身小遊戲「估一估」：不用計算機估出數值，落在容許誤差內就算對；答完用數線畫出自己的估計和正確值差多少。
  CSS／JS 都在這個檔案裡，不連任何外部網址，可以直接雙擊開啟（file://）。
  改內容：只改下面「題目資料區」的 GAME 物件。value 是正確值、tolerance 是容許誤差（|估計 − value| ≤ tolerance 算對）；
  wrong 寫「落在某個範圍代表某種誤解」，例如把根號當成除以 2。沒有符合的範圍時，記成估太大或估太小。
  數學記號：[frac:分子|分母]、[sqrt:被開方數]、[seg:AB]、x^2、x^{10}；ASCII 減號 - 會自動顯示成 −。不支援巢狀。
  想法參考 math-classroom-kit 的暖身活動（MIT, Health Classroom Kit / Math Classroom Kit contributors），程式與題目為重寫。
-->
<style>
:root {
  --bg: #f6f4ee; --panel: #ffffff; --ink: #1f2430; --muted: #6b7280; --line: #d9d4c7;
  --accent: #6b4fd8; --accent-soft: #ece8fb; --ok: #1f8a4c; --ok-soft: #e3f4ea;
  --bad: #c53030; --bad-soft: #fde8e8; --warn: #8a5a00; --warn-soft: #fdf3e1;
  --radius: 14px; --font: "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", system-ui, sans-serif;
  color-scheme: light dark;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #15171c; --panel: #1f232b; --ink: #eef0f4; --muted: #9aa3b2; --line: #343a46;
    --accent: #9d86ff; --accent-soft: #2a2546; --ok: #4ccb84; --ok-soft: #173326;
    --bad: #ff7b7b; --bad-soft: #3a2224; --warn: #f0b85a; --warn-soft: #3a2e17;
  }
}
* { box-sizing: border-box; }
html, body { margin: 0; background: var(--bg); color: var(--ink); font-family: var(--font); font-size: 18px; line-height: 1.55; }
body { min-height: 100dvh; padding: 16px; -webkit-tap-highlight-color: transparent; }
.card { max-width: 560px; margin: 0 auto; background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 20px 16px; box-shadow: 0 2px 10px rgba(0,0,0,.08); }
h1 { font-size: 22px; margin: 0 0 4px; }
h2 { font-size: 20px; margin: 0 0 8px; }
.intro { margin: 0 0 12px; color: var(--muted); font-size: 16px; }
.bar { display: flex; justify-content: space-between; gap: 8px; font-size: 15px; color: var(--muted); margin-bottom: 12px; }
.bar b { color: var(--ink); }
button { font: inherit; min-height: 48px; min-width: 48px; padding: 10px 16px; border-radius: 12px; border: 2px solid var(--line); background: var(--panel); color: var(--ink); cursor: pointer; touch-action: manipulation; }
button.primary { background: var(--accent); border-color: var(--accent); color: #fff; font-weight: 700; }
button:disabled { cursor: default; }
button:focus-visible { outline: 3px solid var(--accent); outline-offset: 2px; }
.question { font-size: 20px; font-weight: 600; margin: 8px 0 14px; }
.feedback { margin-top: 12px; padding: 10px 14px; border-radius: 12px; font-size: 17px; }
.feedback.ok { background: var(--ok-soft); color: var(--ok); }
.feedback.bad { background: var(--bad-soft); color: var(--bad); }
.tag { display: inline-block; font-size: 13px; padding: 1px 8px; border-radius: 999px; background: var(--panel); margin-right: 6px; }
.next { width: 100%; margin-top: 12px; }
.result .big { font-size: 34px; font-weight: 800; margin: 4px 0; }
.muted { color: var(--muted); font-size: 15px; }
.errs { margin: 12px 0; padding: 10px 14px; border-radius: 12px; background: var(--warn-soft); color: var(--warn); font-size: 16px; }
.errs ul { margin: 4px 0 0; padding-left: 20px; }
.review { padding-left: 22px; font-size: 16px; }
.review li { margin-bottom: 8px; }
[hidden] { display: none !important; }
.frac { display: inline-flex; flex-direction: column; align-items: center; vertical-align: middle; margin: 0 .12em; line-height: 1.1; font-size: .92em; }
.frac > span:first-child { border-bottom: 2px solid currentColor; padding: 0 .2em; }
.sqrt { white-space: nowrap; }
.sqrt > span { display: inline-block; line-height: 1.2; border-top: .08em solid currentColor; padding: .04em .12em 0; margin-left: -.06em; }
.overline { text-decoration: overline; }
sup { font-size: .65em; line-height: 0; }
@media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
/* 估一估專用 */
.answer-row { display: flex; gap: 8px; }
.answer-row input { flex: 1; min-width: 0; min-height: 52px; font: inherit; font-size: 20px; padding: 8px 12px; border-radius: 12px; border: 2px solid var(--line); background: var(--panel); color: var(--ink); }
.answer-row input.ok { border-color: var(--ok); background: var(--ok-soft); }
.answer-row input.bad { border-color: var(--bad); background: var(--bad-soft); }
.keys { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }
.keys button { min-width: 52px; padding: 6px 10px; font-size: 19px; }
.steps { margin: 8px 0 0; padding-left: 22px; font-size: 16px; color: var(--muted); }
.nline { position: relative; height: 64px; margin: 14px 8px 4px; }
.nline .axis { position: absolute; left: 0; right: 0; top: 30px; height: 2px; background: var(--ink); }
.nline .band { position: absolute; top: 24px; height: 14px; background: var(--ok-soft); border: 1px solid var(--ok); border-radius: 4px; }
.nline .mark { position: absolute; top: 18px; width: 2px; height: 26px; transform: translateX(-1px); }
.nline .mark span { position: absolute; left: 50%; transform: translateX(-50%); white-space: nowrap; font-size: 13px; }
.nline .true { background: var(--ok); }
.nline .true span { top: 28px; color: var(--ok); }
.nline .mine { background: var(--accent); }
.nline .mine span { top: -18px; color: var(--accent); }
</style>
</head>
<body>
<main class="card">
  <h1 id="title"></h1>
  <p class="intro" id="intro"></p>
  <section id="play">
    <div class="bar"><span id="progress"></span><span id="score"></span></div>
    <div class="question" id="question"></div>
    <form id="form" autocomplete="off">
      <div class="answer-row">
        <input id="ans" inputmode="decimal" enterkeyhint="done" aria-label="你的估計" placeholder="你的估計">
        <button type="submit" class="primary" id="submit">確定</button>
      </div>
    </form>
    <div class="keys" id="keys" aria-label="符號">
      <button type="button" data-ins="−">−</button>
      <button type="button" data-ins=".">.</button>
    </div>
    <ol class="steps" id="steps" hidden></ol>
    <div class="feedback" id="feedback" role="status" hidden></div>
    <div class="nline" id="nline" hidden aria-hidden="true"></div>
    <button type="button" class="primary next" id="next" hidden>下一題</button>
  </section>
  <section id="result" class="result" hidden>
    <h2>完成！</h2>
    <p class="big" id="final"></p>
    <p class="muted" id="best"></p>
    <div class="errs" id="errs" hidden></div>
    <ol class="review" id="review" hidden></ol>
    <button type="button" class="primary next" id="replay">再玩一次</button>
    <button type="button" class="next" id="dl-log">下載本次誤解紀錄（JSON）</button>
  </section>
</main>

<script>
/* ==================== 題目資料區：複製檔案後只改這一段 ==================== */
const GAME = {
  id: 'minigame-estimate',       // 這台裝置記最佳成績用的代碼；每個遊戲檔要不同（小寫英數與連字號）
  title: '暖身：估一估',
  intro: '不用計算機，估出大約的數值。落在容許誤差內就算對。',
  misconceptions: {
    over_estimate: '估得太大',
    under_estimate: '估得太小',
    sqrt_as_half: '把開根號當成除以 2',
    multiply_makes_bigger: '以為乘法一定變大',
    unit_mm_cm: '公釐、公分沒有換算',
  },
  questions: [
    {
      q: '[sqrt:50] 大約是多少？（寫到小數點後一位）',
      value: Math.sqrt(50),
      tolerance: 0.1,
      steps: ['50 在哪兩個完全平方數之間？', '它離哪一個比較近？'],
      wrong: [{ min: 24, max: 26, err: 'sqrt_as_half', why: '開根號不是除以 2：要找哪個數自己乘自己會接近 50。' }],
      explain: '[sqrt:49] = 7，50 只比 49 大一點，所以約 7.1。',
    },
    {
      q: '[frac:2|3] × 61 大約是多少？（寫整數）',
      value: 122 / 3,
      tolerance: 1.5,
      steps: ['61 的 [frac:1|3] 大約是多少？', '再乘以 2'],
      wrong: [{ min: 61, max: 200, err: 'multiply_makes_bigger', why: '乘一個比 1 小的數，結果會比 61 小。' }],
      explain: '61 ÷ 3 約 20，再乘 2 約 40（精確值是 40.66…）。',
    },
    {
      q: '一張紙大約 0.1 公釐厚，500 張疊起來大約幾公分？',
      value: 5,
      tolerance: 1,
      steps: ['先算 500 × 0.1 公釐', '1 公分 = 10 公釐'],
      wrong: [{ min: 40, max: 60, err: 'unit_mm_cm', why: '500 × 0.1 = 50 公釐，換成公分要除以 10。' }],
      explain: '500 × 0.1 = 50 公釐 = 5 公分。',
    },
  ],
};
/* ==================== 題目資料區結束 ==================== */
</script>

<script>
/* ---------- 共用小工具（八型小遊戲都一樣） ---------- */
const $ = (s) => document.querySelector(s);
const ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ESC[c]);
const TOKEN = /\[(frac|sqrt|seg):([^\]]*)\]/g;
const SUP = /\^(?:\{([^}]*)\}|(−?\d+|[a-zA-Z]))/g;
const inline = (s) => esc(s).replace(/-/g, '−').replace(SUP, (_, a, b) => `<sup>${a ?? b}</sup>`);
// 數學記號轉成 HTML（只用在題目、選項、回饋這些數學文字上）
function m(text) {
  const s = String(text ?? '');
  let out = '', last = 0;
  for (const k of s.matchAll(TOKEN)) {
    out += inline(s.slice(last, k.index));
    if (k[1] === 'frac') { const [n, d = ''] = k[2].split('|'); out += `<span class="frac"><span>${inline(n)}</span><span>${inline(d)}</span></span>`; }
    else if (k[1] === 'sqrt') out += `<span class="sqrt">√<span>${inline(k[2])}</span></span>`;
    else out += `<span class="overline">${inline(k[2])}</span>`;
    last = k.index + k[0].length;
  }
  return out + inline(s.slice(last));
}
function shuffle(arr) {
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}
// localStorage 在私密瀏覽或某些 file:// 環境會丟錯，一律包 try/catch
const store = {
  get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} },
};
const errTally = new Map();
const noteErr = (code) => { if (code) errTally.set(code, (errTally.get(code) || 0) + 1); };
const errLabel = (code) => GAME.misconceptions?.[code] || code;
function showResult({ score, max, review = [] }) {
  const key = `minigame:${GAME.id}:best`;
  const best = Math.max(score, Number(store.get(key)) || 0);
  store.set(key, best);
  $('#final').textContent = `${score} / ${max}`;
  $('#best').textContent = `這台裝置的最佳成績：${best} / ${max}`;
  const errs = [...errTally.entries()].sort((a, b) => b[1] - a[1]);
  $('#errs').hidden = !errs.length;
  $('#errs').innerHTML = errs.length ? `<b>這一輪最常卡住的地方</b><ul>${errs.map(([k, n]) => `<li>${esc(errLabel(k))}（${n} 次）</li>`).join('')}</ul>` : '';
  $('#review').hidden = !review.length;
  $('#review').innerHTML = review.map((r) => `<li>${r}</li>`).join('');
  $('#play').hidden = true;
  $('#result').hidden = false;
  $('#replay').focus();
}
// ---------- 誤解紀錄：核心和 shared/mylog.js 一字不差，匯出格式相同（見 references/mistake-log.md） ----------
/* MYLOG-CORE START */
const MYLOG_FORMAT = 'math-practice-kit/mistake-log';
const MYLOG_VERSION = 1;
// 一筆本機事件 → 一次作答；不是作答（加入、提示、移動卡片…）就回傳 null
function mylogAttempt(e) {
  const p = (e && e.payload) || {};
  let ok = null;
  if (typeof p.ok === 'boolean') ok = p.ok;
  else if (typeof p.correct === 'boolean') ok = p.correct;
  else if (/_ok$/.test(e.kind || '')) ok = true;
  else if (/_fail$/.test(e.kind || '')) ok = false;
  if (ok === null || p.counted === false || p.kind === 'incomplete') return null;
  const code = ok ? null : String(p.err || (p.kind && p.kind !== 'ok' ? p.kind : '') || 'other');
  const item = p.problemId ?? p.item ?? p.puzzle ?? (p.level != null ? 'level:' + p.level : null) ?? p.content ?? null;
  const step = p.stepKey ?? p.step ?? (p.stepIndex != null ? p.stepIndex : null);
  const detail = {};
  for (const k of ['placement', 'tiles', 'answer', 'expected', 'pick', 'content', 'question']) if (p[k] !== undefined) detail[k] = p[k];
  return {
    game: String(e.game || 'unknown'),
    player: e.player ?? null,
    item: item == null ? null : String(item),
    step: step == null ? null : String(step),
    ok,
    code,
    label: p.errLabel || null,
    at: e.created_at || (p.t ? new Date(p.t).toISOString() : null),
    detail: Object.keys(detail).length ? detail : null,
  };
}
const mylogRate = (n, d) => (d ? Math.round((n / d) * 1000) / 1000 : null);
// 作答清單 → 匯出物件。labels：{ 遊戲: { 代碼: 中文 } }，可省略
function mylogSummarize(attempts, opts) {
  const o = opts || {};
  const labels = o.labels || {};
  const byGame = new Map();
  for (const a of attempts) {
    if (!byGame.has(a.game)) byGame.set(a.game, []);
    byGame.get(a.game).push(a);
  }
  const all = [];
  const games = [...byGame.keys()].sort().map((game) => {
    const list = byGame.get(game).slice().sort((x, y) => String(x.at).localeCompare(String(y.at)));
    all.push(...list);
    const firsts = new Map();
    for (const a of list) { const k = a.item + '|' + a.step; if (!firsts.has(k)) firsts.set(k, a); }
    const mistakes = new Map();
    for (const a of list) {
      if (a.ok) continue;
      let m = mistakes.get(a.code);
      if (!m) { m = { code: a.code, label: a.label || (labels[game] && labels[game][a.code]) || null, count: 0, first: a.at, last: a.at, items: new Map() }; mistakes.set(a.code, m); }
      m.count++; m.last = a.at;
      if (!m.label && a.label) m.label = a.label;
      const ik = a.item + '|' + a.step;
      if (!m.items.has(ik)) m.items.set(ik, { item: a.item, step: a.step, count: 0, example: a.detail });
      m.items.get(ik).count++;
    }
    const steps = new Map();
    for (const a of firsts.values()) {
      const k = a.step == null ? '' : a.step;
      if (!steps.has(k)) steps.set(k, { step: a.step, items: 0, firstTryCorrect: 0 });
      const s = steps.get(k); s.items++; if (a.ok) s.firstTryCorrect++;
    }
    const f = [...firsts.values()];
    return {
      game,
      players: [...new Set(list.map((a) => a.player).filter(Boolean))].sort(),
      range: { from: list[0].at, to: list[list.length - 1].at },
      attempts: list.length,
      correct: list.filter((a) => a.ok).length,
      firstTry: { items: f.length, correct: f.filter((a) => a.ok).length, rate: mylogRate(f.filter((a) => a.ok).length, f.length) },
      mistakes: [...mistakes.values()]
        .sort((a, b) => b.count - a.count || a.code.localeCompare(b.code))
        .map((m) => ({ code: m.code, label: m.label, count: m.count, first: m.first, last: m.last,
          items: [...m.items.values()].sort((a, b) => b.count - a.count).slice(0, 20) })),
      steps: [...steps.values()]
        .sort((a, b) => String(a.step).localeCompare(String(b.step), 'en', { numeric: true }))
        .map((s) => ({ step: s.step, items: s.items, firstTryCorrect: s.firstTryCorrect, rate: mylogRate(s.firstTryCorrect, s.items) })),
    };
  });
  const ats = all.map((a) => a.at).filter(Boolean).sort();
  return {
    format: MYLOG_FORMAT,
    version: MYLOG_VERSION,
    source: o.source || 'my-log',
    exportedAt: (o.now || new Date()).toISOString(),
    player: o.player ?? null,
    range: { from: ats[0] || null, to: ats[ats.length - 1] || null },
    games,
  };
}
// 下載檔名用本地日期：我的誤解紀錄-2026-11-28.json
function mylogFileName(d) {
  const t = d || new Date();
  const z = (n) => String(n).padStart(2, '0');
  return '我的誤解紀錄-' + t.getFullYear() + '-' + z(t.getMonth() + 1) + '-' + z(t.getDate()) + '.json';
}
/* MYLOG-CORE END */
const attempts = [];
// 記一次作答；同時寫進這個網址來源的本機紀錄（mg-local-db-v1），和遊戲放在一起時 my-log.html 也看得到
function recordAttempt({ item, step = null, ok, err = null, detail = {} }) {
  const at = new Date().toISOString();
  const code = ok ? null : (err || 'other');
  const label = code && GAME.misconceptions?.[code] ? GAME.misconceptions[code] : null;
  attempts.push({ game: GAME.id, player: null, item: String(item), step: step == null ? null : String(step), ok, code, label, at, detail });
  try {
    const KEY = 'mg-local-db-v1';
    const db = JSON.parse(localStorage.getItem(KEY)) || { events: [], scores: [] };
    const payload = { item: String(item), step, ok, err: code, errLabel: label, ...detail, t: Date.now() };
    db.events = (db.events || []).concat({ id: Date.now() * 100 + (attempts.length % 100), created_at: at, game: GAME.id, room: null, player: null, kind: 'answer', payload }).slice(-3000);
    localStorage.setItem(KEY, JSON.stringify(db));
  } catch {}
}
function downloadLog() {
  const blob = new Blob([JSON.stringify(mylogSummarize(attempts, { source: 'minigame' }), null, 2)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = mylogFileName();
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
function init(typeName) {
  document.title = `${GAME.title}｜${typeName}`;
  $('#title').innerHTML = m(GAME.title);
  $('#intro').innerHTML = m(GAME.intro);
  $('#replay').addEventListener('click', () => { attempts.length = 0; start(); });
  $('#dl-log').addEventListener('click', downloadLog);
  start();
}

/* ---------- 估一估 ---------- */
function norm(s) {
  return String(s ?? '').normalize('NFKC').replace(/[−–—]/g, '-').replace(/\s+/g, '').replace(/,/g, '');
}
function numberOf(s) {
  const t = norm(s);
  const f = t.match(/^(-?)(\d+(?:\.\d+)?)\/(\d+(?:\.\d+)?)$/);
  if (f) return Number(f[3]) === 0 ? null : (f[1] ? -1 : 1) * Number(f[2]) / Number(f[3]);
  return /^-?(\d+\.?\d*|\.\d+)$/.test(t) ? Number(t) : null;
}
const show = (x) => String(Math.round(x * 100) / 100);
let list = [], idx = 0, score = 0, review = [], done = false;
function start() {
  errTally.clear();
  list = [...GAME.questions];
  idx = 0; score = 0; review = [];
  $('#result').hidden = true;
  $('#play').hidden = false;
  showQuestion();
}
function showQuestion() {
  const q = list[idx];
  done = false;
  $('#progress').innerHTML = `第 <b>${idx + 1}</b> / ${list.length} 題`;
  $('#score').innerHTML = `答對 <b>${score}</b>`;
  $('#question').innerHTML = m(q.q);
  $('#steps').innerHTML = (q.steps || []).map((s) => `<li>${m(s)}</li>`).join('');
  $('#steps').hidden = !(q.steps || []).length;
  const inp = $('#ans');
  inp.value = ''; inp.className = ''; inp.disabled = false;
  $('#submit').disabled = false;
  $('#feedback').hidden = true;
  $('#nline').hidden = true;
  $('#next').hidden = true;
  inp.focus();
}
function drawLine(q, x) {
  const lo0 = Math.min(x, q.value - q.tolerance), hi0 = Math.max(x, q.value + q.tolerance);
  const pad = (hi0 - lo0) * 0.12 || 1;
  const lo = lo0 - pad, hi = hi0 + pad;
  const at = (v) => `${((v - lo) / (hi - lo)) * 100}%`;
  $('#nline').innerHTML = `<div class="axis"></div>
    <div class="band" style="left:${at(q.value - q.tolerance)};width:calc(${at(q.value + q.tolerance)} - ${at(q.value - q.tolerance)})"></div>
    <div class="mark true" style="left:${at(q.value)}"><span>正確 ${show(q.value)}</span></div>
    <div class="mark mine" style="left:${at(x)}"><span>你 ${show(x)}</span></div>`;
  $('#nline').hidden = false;
}
$('#keys').addEventListener('click', (e) => {
  const k = e.target.closest('[data-ins]');
  const inp = $('#ans');
  if (!k || inp.disabled) return;
  const a = inp.selectionStart ?? inp.value.length, b = inp.selectionEnd ?? a;
  inp.value = inp.value.slice(0, a) + k.dataset.ins + inp.value.slice(b);
  inp.focus();
  inp.setSelectionRange(a + k.dataset.ins.length, a + k.dataset.ins.length);
});
$('#form').addEventListener('submit', (e) => {
  e.preventDefault();
  if (done) return;
  const q = list[idx];
  const raw = $('#ans').value;
  const x = numberOf(raw);
  if (x === null) { $('#ans').focus(); $('#ans').placeholder = '請寫一個數，例如 7.1'; $('#ans').value = ''; return; }
  done = true;
  $('#ans').disabled = true;
  $('#submit').disabled = true;
  const ok = Math.abs(x - q.value) <= q.tolerance + 1e-9;
  const w = ok ? null : (q.wrong || []).find((r) => x >= r.min && x <= r.max);
  const err = ok ? null : (w?.err || (x > q.value ? 'over_estimate' : 'under_estimate'));
  recordAttempt({ item: `q${GAME.questions.indexOf(q) + 1}`, ok, err, detail: { question: q.q, answer: x, expected: Math.round(q.value * 1000) / 1000 } });
  const fb = $('#feedback');
  if (ok) {
    score++;
    $('#ans').className = 'ok';
    fb.className = 'feedback ok';
    fb.innerHTML = `估得好！在容許誤差 ±${show(q.tolerance)} 內。${m(q.explain || '')}`;
  } else {
    noteErr(err);
    $('#ans').className = 'bad';
    fb.className = 'feedback bad';
    const diff = `${x > q.value ? '多' : '少'}估了 ${show(Math.abs(x - q.value))}`;
    fb.innerHTML = `<span class="tag">${esc(errLabel(err))}</span>${w ? m(w.why) + '<br>' : ''}${diff}（容許 ±${show(q.tolerance)}）。${m(q.explain || '')}`;
    review.push(`${m(q.q)}<br><span class="muted">你估 ${show(x)}，正確約 ${show(q.value)}</span>`);
  }
  drawLine(q, x);
  fb.hidden = false;
  $('#score').innerHTML = `答對 <b>${score}</b>`;
  const next = $('#next');
  next.textContent = idx + 1 < list.length ? '下一題' : '看結果';
  next.hidden = false;
  next.focus();
});
$('#next').addEventListener('click', () => {
  idx++;
  if (idx < list.length) showQuestion();
  else showResult({ score, max: list.length, review });
});
init('估一估');
</script>
</body>
</html>
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_MINIGAMES_ESTIMATE_HTML_3A585DB092

# math-practice-kit/assets/minigames/fill.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/minigames/fill.html")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/minigames/fill.html" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_MINIGAMES_FILL_HTML_767C683CA1'
<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>填充題小遊戲</title>
<!--
  單檔填充題小遊戲：CSS／JS 都在這個檔案裡，不連任何外部網址，可以直接雙擊開啟（file://），也可以放在任何靜態伺服器。
  改內容：只改下面「題目資料區」的 GAME 物件。answers 是所有可接受的寫法；wrong 是預期的錯誤答案與診斷。
  比對前會先統一：全形轉半形、去掉空白、各種減號都當成 -、² ³ 當成 ^2 ^3、英文不分大小寫。
  numeric: true 的題目改用數值比對（12、12.0、24/2 都算對）；要求「最簡分數」的題目不要開 numeric。
  數學記號：[frac:分子|分母]、[sqrt:被開方數]、[seg:AB]、x^2、x^{10}；ASCII 減號 - 會自動顯示成 −。不支援巢狀。
  題型概念參考 teaching-minigames（MIT, mathruffian-dot），程式為重寫。
-->
<style>
:root {
  --bg: #f6f4ee; --panel: #ffffff; --ink: #1f2430; --muted: #6b7280; --line: #d9d4c7;
  --accent: #6b4fd8; --accent-soft: #ece8fb; --ok: #1f8a4c; --ok-soft: #e3f4ea;
  --bad: #c53030; --bad-soft: #fde8e8; --warn: #8a5a00; --warn-soft: #fdf3e1;
  --radius: 14px; --font: "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", system-ui, sans-serif;
  color-scheme: light dark;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #15171c; --panel: #1f232b; --ink: #eef0f4; --muted: #9aa3b2; --line: #343a46;
    --accent: #9d86ff; --accent-soft: #2a2546; --ok: #4ccb84; --ok-soft: #173326;
    --bad: #ff7b7b; --bad-soft: #3a2224; --warn: #f0b85a; --warn-soft: #3a2e17;
  }
}
* { box-sizing: border-box; }
html, body { margin: 0; background: var(--bg); color: var(--ink); font-family: var(--font); font-size: 18px; line-height: 1.55; }
body { min-height: 100dvh; padding: 16px; -webkit-tap-highlight-color: transparent; }
.card { max-width: 560px; margin: 0 auto; background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 20px 16px; box-shadow: 0 2px 10px rgba(0,0,0,.08); }
h1 { font-size: 22px; margin: 0 0 4px; }
h2 { font-size: 20px; margin: 0 0 8px; }
.intro { margin: 0 0 12px; color: var(--muted); font-size: 16px; }
.bar { display: flex; justify-content: space-between; gap: 8px; font-size: 15px; color: var(--muted); margin-bottom: 12px; }
.bar b { color: var(--ink); }
button { font: inherit; min-height: 48px; min-width: 48px; padding: 10px 16px; border-radius: 12px; border: 2px solid var(--line); background: var(--panel); color: var(--ink); cursor: pointer; touch-action: manipulation; }
button.primary { background: var(--accent); border-color: var(--accent); color: #fff; font-weight: 700; }
button:disabled { cursor: default; }
button:focus-visible { outline: 3px solid var(--accent); outline-offset: 2px; }
.question { font-size: 20px; font-weight: 600; margin: 8px 0 14px; }
.feedback { margin-top: 12px; padding: 10px 14px; border-radius: 12px; font-size: 17px; }
.feedback.ok { background: var(--ok-soft); color: var(--ok); }
.feedback.bad { background: var(--bad-soft); color: var(--bad); }
.tag { display: inline-block; font-size: 13px; padding: 1px 8px; border-radius: 999px; background: var(--panel); margin-right: 6px; }
.next { width: 100%; margin-top: 12px; }
.result .big { font-size: 34px; font-weight: 800; margin: 4px 0; }
.muted { color: var(--muted); font-size: 15px; }
.errs { margin: 12px 0; padding: 10px 14px; border-radius: 12px; background: var(--warn-soft); color: var(--warn); font-size: 16px; }
.errs ul { margin: 4px 0 0; padding-left: 20px; }
.review { padding-left: 22px; font-size: 16px; }
.review li { margin-bottom: 8px; }
[hidden] { display: none !important; }
.frac { display: inline-flex; flex-direction: column; align-items: center; vertical-align: middle; margin: 0 .12em; line-height: 1.1; font-size: .92em; }
.frac > span:first-child { border-bottom: 2px solid currentColor; padding: 0 .2em; }
.sqrt { white-space: nowrap; }
.sqrt > span { display: inline-block; line-height: 1.2; border-top: .08em solid currentColor; padding: .04em .12em 0; margin-left: -.06em; }
.overline { text-decoration: overline; }
sup { font-size: .65em; line-height: 0; }
@media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
/* 填充題專用 */
.answer-row { display: flex; gap: 8px; }
.answer-row input { flex: 1; min-width: 0; min-height: 52px; font: inherit; font-size: 20px; padding: 8px 12px; border-radius: 12px; border: 2px solid var(--line); background: var(--panel); color: var(--ink); }
.answer-row input:focus { outline: 3px solid var(--accent); outline-offset: 1px; }
.answer-row input.ok { border-color: var(--ok); background: var(--ok-soft); }
.answer-row input.bad { border-color: var(--bad); background: var(--bad-soft); }
.keys { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }
.keys button { min-width: 52px; padding: 6px 10px; font-size: 19px; }
.hint-text { margin-top: 10px; padding: 8px 12px; border-radius: 10px; background: var(--accent-soft); font-size: 16px; }
.tools { display: flex; gap: 8px; margin-top: 10px; }
</style>
</head>
<body>
<main class="card">
  <h1 id="title"></h1>
  <p class="intro" id="intro"></p>
  <section id="play">
    <div class="bar"><span id="progress"></span><span id="score"></span></div>
    <div class="question" id="question"></div>
    <form id="form" autocomplete="off">
      <div class="answer-row">
        <input id="ans" inputmode="text" enterkeyhint="done" aria-label="你的答案" placeholder="在這裡輸入答案">
        <button type="submit" class="primary" id="submit">確定</button>
      </div>
    </form>
    <div class="keys" id="keys" aria-label="數學符號">
      <button type="button" data-ins="−">−</button>
      <button type="button" data-ins="/">/</button>
      <button type="button" data-ins="²">x²</button>
      <button type="button" data-ins="√">√</button>
      <button type="button" data-ins="(">(</button>
      <button type="button" data-ins=")">)</button>
      <button type="button" data-ins="π">π</button>
    </div>
    <div class="tools"><button type="button" id="hint-btn">提示</button></div>
    <div class="hint-text" id="hint" hidden></div>
    <div class="feedback" id="feedback" role="status" hidden></div>
    <button type="button" class="primary next" id="next" hidden>下一題</button>
  </section>
  <section id="result" class="result" hidden>
    <h2>完成！</h2>
    <p class="big" id="final"></p>
    <p class="muted" id="best"></p>
    <p class="muted">每題 2 分：自己答對 2 分，看過提示才答對 1 分。</p>
    <div class="errs" id="errs" hidden></div>
    <ol class="review" id="review" hidden></ol>
    <button type="button" class="primary next" id="replay">再玩一次</button>
    <button type="button" class="next" id="dl-log">下載本次誤解紀錄（JSON）</button>
  </section>
</main>

<script>
/* ==================== 題目資料區：複製檔案後只改這一段 ==================== */
const GAME = {
  id: 'minigame-fill',           // 這台裝置記最佳成績用的代碼；每個遊戲檔要不同（小寫英數與連字號）
  title: '重點 2：平方、畢氏定理與分數加法',
  intro: '在空格填入答案，按「確定」。卡住可以先看提示。',
  shuffleQuestions: false,
  misconceptions: {
    add_legs: '把兩股直接相加',
    forgot_sqrt: '忘了開根號',
    square_sign: '負數平方的正負號錯',
    square_as_double: '把平方當成乘以 2',
    add_denominators: '分母也相加',
  },
  questions: [
    {
      q: '直角三角形的兩股長是 6 和 8，斜邊長 ＝ ___',
      answers: ['10'],
      numeric: true,
      wrong: [
        { match: '14', err: 'add_legs', why: '斜邊不是兩股相加，要算 [sqrt:6^2 + 8^2]。' },
        { match: '100', err: 'forgot_sqrt', why: '6^2 + 8^2 = 100 是斜邊的平方，還要開根號。' },
      ],
      hint: '斜邊^2 ＝ 股^2 ＋ 股^2',
      explain: '[sqrt:36 + 64] = [sqrt:100] = 10',
    },
    {
      q: '(-3)^2 ＝ ___',
      answers: ['9'],
      numeric: true,
      wrong: [
        { match: '-9', err: 'square_sign', why: '(-3)^2 是 (-3) × (-3)，負負得正。' },
        { match: '-6', err: 'square_as_double', why: '平方是自己乘自己，不是乘以 2。' },
        { match: '6', err: 'square_as_double', why: '平方是自己乘自己，不是乘以 2。' },
      ],
      hint: '把 (-3)^2 寫成兩個 (-3) 相乘。',
      explain: '(-3) × (-3) = 9',
    },
    {
      q: '[frac:2|3] + [frac:1|4] ＝ ___（寫成最簡分數，例如 3/4）',
      answers: ['11/12'],
      show: '[frac:11|12]',
      wrong: [
        { match: '3/7', err: 'add_denominators', why: '分母不能相加，要先通分成 12。' },
        { match: '22/24', why: '值對了，但還要約成最簡分數。' },
      ],
      hint: '先通分：3 和 4 的最小公倍數是 12。',
      explain: '[frac:8|12] + [frac:3|12] = [frac:11|12]',
    },
  ],
};
/* ==================== 題目資料區結束 ==================== */
</script>

<script>
/* ---------- 共用小工具（八型小遊戲都一樣） ---------- */
const $ = (s) => document.querySelector(s);
const ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ESC[c]);
const TOKEN = /\[(frac|sqrt|seg):([^\]]*)\]/g;
const SUP = /\^(?:\{([^}]*)\}|(−?\d+|[a-zA-Z]))/g;
const inline = (s) => esc(s).replace(/-/g, '−').replace(SUP, (_, a, b) => `<sup>${a ?? b}</sup>`);
// 數學記號轉成 HTML（只用在題目、選項、回饋這些數學文字上）
function m(text) {
  const s = String(text ?? '');
  let out = '', last = 0;
  for (const k of s.matchAll(TOKEN)) {
    out += inline(s.slice(last, k.index));
    if (k[1] === 'frac') { const [n, d = ''] = k[2].split('|'); out += `<span class="frac"><span>${inline(n)}</span><span>${inline(d)}</span></span>`; }
    else if (k[1] === 'sqrt') out += `<span class="sqrt">√<span>${inline(k[2])}</span></span>`;
    else out += `<span class="overline">${inline(k[2])}</span>`;
    last = k.index + k[0].length;
  }
  return out + inline(s.slice(last));
}
function shuffle(arr) {
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}
// localStorage 在私密瀏覽或某些 file:// 環境會丟錯，一律包 try/catch
const store = {
  get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} },
};
const errTally = new Map();
const noteErr = (code) => { if (code) errTally.set(code, (errTally.get(code) || 0) + 1); };
const errLabel = (code) => GAME.misconceptions?.[code] || code;
function showResult({ score, max, review = [] }) {
  const key = `minigame:${GAME.id}:best`;
  const best = Math.max(score, Number(store.get(key)) || 0);
  store.set(key, best);
  $('#final').textContent = `${score} / ${max}`;
  $('#best').textContent = `這台裝置的最佳成績：${best} / ${max}`;
  const errs = [...errTally.entries()].sort((a, b) => b[1] - a[1]);
  $('#errs').hidden = !errs.length;
  $('#errs').innerHTML = errs.length ? `<b>這一輪最常卡住的地方</b><ul>${errs.map(([k, n]) => `<li>${esc(errLabel(k))}（${n} 次）</li>`).join('')}</ul>` : '';
  $('#review').hidden = !review.length;
  $('#review').innerHTML = review.map((r) => `<li>${r}</li>`).join('');
  $('#play').hidden = true;
  $('#result').hidden = false;
  $('#replay').focus();
}
// ---------- 誤解紀錄：核心和 shared/mylog.js 一字不差，匯出格式相同（見 references/mistake-log.md） ----------
/* MYLOG-CORE START */
const MYLOG_FORMAT = 'math-practice-kit/mistake-log';
const MYLOG_VERSION = 1;
// 一筆本機事件 → 一次作答；不是作答（加入、提示、移動卡片…）就回傳 null
function mylogAttempt(e) {
  const p = (e && e.payload) || {};
  let ok = null;
  if (typeof p.ok === 'boolean') ok = p.ok;
  else if (typeof p.correct === 'boolean') ok = p.correct;
  else if (/_ok$/.test(e.kind || '')) ok = true;
  else if (/_fail$/.test(e.kind || '')) ok = false;
  if (ok === null || p.counted === false || p.kind === 'incomplete') return null;
  const code = ok ? null : String(p.err || (p.kind && p.kind !== 'ok' ? p.kind : '') || 'other');
  const item = p.problemId ?? p.item ?? p.puzzle ?? (p.level != null ? 'level:' + p.level : null) ?? p.content ?? null;
  const step = p.stepKey ?? p.step ?? (p.stepIndex != null ? p.stepIndex : null);
  const detail = {};
  for (const k of ['placement', 'tiles', 'answer', 'expected', 'pick', 'content', 'question']) if (p[k] !== undefined) detail[k] = p[k];
  return {
    game: String(e.game || 'unknown'),
    player: e.player ?? null,
    item: item == null ? null : String(item),
    step: step == null ? null : String(step),
    ok,
    code,
    label: p.errLabel || null,
    at: e.created_at || (p.t ? new Date(p.t).toISOString() : null),
    detail: Object.keys(detail).length ? detail : null,
  };
}
const mylogRate = (n, d) => (d ? Math.round((n / d) * 1000) / 1000 : null);
// 作答清單 → 匯出物件。labels：{ 遊戲: { 代碼: 中文 } }，可省略
function mylogSummarize(attempts, opts) {
  const o = opts || {};
  const labels = o.labels || {};
  const byGame = new Map();
  for (const a of attempts) {
    if (!byGame.has(a.game)) byGame.set(a.game, []);
    byGame.get(a.game).push(a);
  }
  const all = [];
  const games = [...byGame.keys()].sort().map((game) => {
    const list = byGame.get(game).slice().sort((x, y) => String(x.at).localeCompare(String(y.at)));
    all.push(...list);
    const firsts = new Map();
    for (const a of list) { const k = a.item + '|' + a.step; if (!firsts.has(k)) firsts.set(k, a); }
    const mistakes = new Map();
    for (const a of list) {
      if (a.ok) continue;
      let m = mistakes.get(a.code);
      if (!m) { m = { code: a.code, label: a.label || (labels[game] && labels[game][a.code]) || null, count: 0, first: a.at, last: a.at, items: new Map() }; mistakes.set(a.code, m); }
      m.count++; m.last = a.at;
      if (!m.label && a.label) m.label = a.label;
      const ik = a.item + '|' + a.step;
      if (!m.items.has(ik)) m.items.set(ik, { item: a.item, step: a.step, count: 0, example: a.detail });
      m.items.get(ik).count++;
    }
    const steps = new Map();
    for (const a of firsts.values()) {
      const k = a.step == null ? '' : a.step;
      if (!steps.has(k)) steps.set(k, { step: a.step, items: 0, firstTryCorrect: 0 });
      const s = steps.get(k); s.items++; if (a.ok) s.firstTryCorrect++;
    }
    const f = [...firsts.values()];
    return {
      game,
      players: [...new Set(list.map((a) => a.player).filter(Boolean))].sort(),
      range: { from: list[0].at, to: list[list.length - 1].at },
      attempts: list.length,
      correct: list.filter((a) => a.ok).length,
      firstTry: { items: f.length, correct: f.filter((a) => a.ok).length, rate: mylogRate(f.filter((a) => a.ok).length, f.length) },
      mistakes: [...mistakes.values()]
        .sort((a, b) => b.count - a.count || a.code.localeCompare(b.code))
        .map((m) => ({ code: m.code, label: m.label, count: m.count, first: m.first, last: m.last,
          items: [...m.items.values()].sort((a, b) => b.count - a.count).slice(0, 20) })),
      steps: [...steps.values()]
        .sort((a, b) => String(a.step).localeCompare(String(b.step), 'en', { numeric: true }))
        .map((s) => ({ step: s.step, items: s.items, firstTryCorrect: s.firstTryCorrect, rate: mylogRate(s.firstTryCorrect, s.items) })),
    };
  });
  const ats = all.map((a) => a.at).filter(Boolean).sort();
  return {
    format: MYLOG_FORMAT,
    version: MYLOG_VERSION,
    source: o.source || 'my-log',
    exportedAt: (o.now || new Date()).toISOString(),
    player: o.player ?? null,
    range: { from: ats[0] || null, to: ats[ats.length - 1] || null },
    games,
  };
}
// 下載檔名用本地日期：我的誤解紀錄-2026-11-28.json
function mylogFileName(d) {
  const t = d || new Date();
  const z = (n) => String(n).padStart(2, '0');
  return '我的誤解紀錄-' + t.getFullYear() + '-' + z(t.getMonth() + 1) + '-' + z(t.getDate()) + '.json';
}
/* MYLOG-CORE END */
const attempts = [];
// 記一次作答；同時寫進這個網址來源的本機紀錄（mg-local-db-v1），和遊戲放在一起時 my-log.html 也看得到
function recordAttempt({ item, step = null, ok, err = null, detail = {} }) {
  const at = new Date().toISOString();
  const code = ok ? null : (err || 'other');
  const label = code && GAME.misconceptions?.[code] ? GAME.misconceptions[code] : null;
  attempts.push({ game: GAME.id, player: null, item: String(item), step: step == null ? null : String(step), ok, code, label, at, detail });
  try {
    const KEY = 'mg-local-db-v1';
    const db = JSON.parse(localStorage.getItem(KEY)) || { events: [], scores: [] };
    const payload = { item: String(item), step, ok, err: code, errLabel: label, ...detail, t: Date.now() };
    db.events = (db.events || []).concat({ id: Date.now() * 100 + (attempts.length % 100), created_at: at, game: GAME.id, room: null, player: null, kind: 'answer', payload }).slice(-3000);
    localStorage.setItem(KEY, JSON.stringify(db));
  } catch {}
}
function downloadLog() {
  const blob = new Blob([JSON.stringify(mylogSummarize(attempts, { source: 'minigame' }), null, 2)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = mylogFileName();
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
function init(typeName) {
  document.title = `${GAME.title}｜${typeName}`;
  $('#title').innerHTML = m(GAME.title);
  $('#intro').innerHTML = m(GAME.intro);
  $('#replay').addEventListener('click', () => { attempts.length = 0; start(); });
  $('#dl-log').addEventListener('click', downloadLog);
  start();
}

/* ---------- 填充題 ---------- */
// 統一寫法：² ³ → ^2 ^3、全形轉半形、各種減號 → -、去空白、英文小寫
function norm(s) {
  return String(s ?? '').replace(/²/g, '^2').replace(/³/g, '^3').normalize('NFKC')
    .replace(/[−–—]/g, '-').replace(/\s+/g, '').toLowerCase();
}
// 整數、小數、a/b 轉成數值；其他寫法回傳 null
function numberOf(s) {
  const t = norm(s);
  const f = t.match(/^(-?)(\d+(?:\.\d+)?)\/(\d+(?:\.\d+)?)$/);
  if (f) return Number(f[3]) === 0 ? null : (f[1] ? -1 : 1) * Number(f[2]) / Number(f[3]);
  return /^-?\d+(\.\d+)?$/.test(t) ? Number(t) : null;
}
function same(q, a, b) {
  if (norm(a) === norm(b)) return true;
  if (!q.numeric) return false;
  const x = numberOf(a), y = numberOf(b);
  return x !== null && y !== null && Math.abs(x - y) < 1e-9;
}

let list = [], idx = 0, score = 0, review = [], hinted = false, done = false;
function start() {
  errTally.clear();
  list = GAME.shuffleQuestions ? shuffle(GAME.questions) : [...GAME.questions];
  idx = 0; score = 0; review = [];
  $('#result').hidden = true;
  $('#play').hidden = false;
  showQuestion();
}
function showQuestion() {
  const q = list[idx];
  hinted = false; done = false;
  $('#progress').innerHTML = `第 <b>${idx + 1}</b> / ${list.length} 題`;
  $('#score').innerHTML = `得分 <b>${score}</b>`;
  $('#question').innerHTML = m(q.q);
  const inp = $('#ans');
  inp.value = ''; inp.className = ''; inp.disabled = false;
  $('#submit').disabled = false;
  $('#hint-btn').disabled = !q.hint;
  $('#hint').hidden = true;
  $('#feedback').hidden = true;
  $('#next').hidden = true;
  inp.focus();
}
$('#keys').addEventListener('click', (e) => {
  const k = e.target.closest('[data-ins]');
  const inp = $('#ans');
  if (!k || inp.disabled) return;
  const a = inp.selectionStart ?? inp.value.length, b = inp.selectionEnd ?? a;
  inp.value = inp.value.slice(0, a) + k.dataset.ins + inp.value.slice(b);
  inp.focus();
  inp.setSelectionRange(a + k.dataset.ins.length, a + k.dataset.ins.length);
});
$('#hint-btn').addEventListener('click', () => {
  const q = list[idx];
  if (!q.hint || done) return;
  hinted = true;
  $('#hint').innerHTML = `提示：${m(q.hint)}`;
  $('#hint').hidden = false;
});
$('#form').addEventListener('submit', (e) => {
  e.preventDefault();
  if (done) return;
  const q = list[idx];
  const raw = $('#ans').value;
  if (!norm(raw)) { $('#ans').focus(); return; }
  done = true;
  const inp = $('#ans');
  inp.disabled = true;
  $('#submit').disabled = true;
  $('#hint-btn').disabled = true;
  const shown = m(q.show || q.answers[0]);
  const fb = $('#feedback');
  const right = q.answers.some((a) => same(q, raw, a));
  const w0 = right ? null : (q.wrong || []).find((x) => same(q, raw, x.match));
  recordAttempt({ item: `q${GAME.questions.indexOf(q) + 1}`, ok: right, err: w0?.err, detail: { question: q.q, answer: raw, expected: q.answers[0] } });
  if (right) {
    const got = hinted ? 1 : 2;
    score += got;
    inp.className = 'ok';
    fb.className = 'feedback ok';
    fb.innerHTML = `答對了！+${got} 分　${m(q.explain || '')}`;
  } else {
    const w = (q.wrong || []).find((x) => same(q, raw, x.match));
    if (w) noteErr(w.err);
    inp.className = 'bad';
    fb.className = 'feedback bad';
    fb.innerHTML = `${w?.err ? `<span class="tag">${esc(errLabel(w.err))}</span>` : ''}${m(w?.why || '不對喔。')}<br>正確答案：${shown}。${m(q.explain || '')}`;
    review.push(`${m(q.q)}<br><span class="muted">你寫 ${esc(raw)}，正確是 ${shown}</span>`);
  }
  fb.hidden = false;
  $('#score').innerHTML = `得分 <b>${score}</b>`;
  const next = $('#next');
  next.textContent = idx + 1 < list.length ? '下一題' : '看結果';
  next.hidden = false;
  next.focus();
});
$('#next').addEventListener('click', () => {
  idx++;
  if (idx < list.length) showQuestion();
  else showResult({ score, max: list.length * 2, review });
});
init('填充題');
</script>
</body>
</html>
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_MINIGAMES_FILL_HTML_767C683CA1

# math-practice-kit/assets/minigames/match.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/minigames/match.html")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/minigames/match.html" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_MINIGAMES_MATCH_HTML_E575E22C73'
<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>配對題小遊戲</title>
<!--
  單檔配對題小遊戲：CSS／JS 都在這個檔案裡，不連任何外部網址，可以直接雙擊開啟（file://），也可以放在任何靜態伺服器。
  操作：先點左欄一張，再點右欄一張（反過來也可以）。配對成功的兩張會鎖住。
  改內容：只改下面「題目資料區」的 GAME 物件。pairs 是正確配對；decoys 是右欄的誘答卡（不和任何左欄配對），
  每張誘答卡對準一個誤解，學生點到時顯示 why。
  數學記號：[frac:分子|分母]、[sqrt:被開方數]、[seg:AB]、x^2、x^{10}；ASCII 減號 - 會自動顯示成 −。不支援巢狀。
  題型概念參考 teaching-minigames（MIT, mathruffian-dot），程式為重寫。
-->
<style>
:root {
  --bg: #f6f4ee; --panel: #ffffff; --ink: #1f2430; --muted: #6b7280; --line: #d9d4c7;
  --accent: #6b4fd8; --accent-soft: #ece8fb; --ok: #1f8a4c; --ok-soft: #e3f4ea;
  --bad: #c53030; --bad-soft: #fde8e8; --warn: #8a5a00; --warn-soft: #fdf3e1;
  --radius: 14px; --font: "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", system-ui, sans-serif;
  color-scheme: light dark;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #15171c; --panel: #1f232b; --ink: #eef0f4; --muted: #9aa3b2; --line: #343a46;
    --accent: #9d86ff; --accent-soft: #2a2546; --ok: #4ccb84; --ok-soft: #173326;
    --bad: #ff7b7b; --bad-soft: #3a2224; --warn: #f0b85a; --warn-soft: #3a2e17;
  }
}
* { box-sizing: border-box; }
html, body { margin: 0; background: var(--bg); color: var(--ink); font-family: var(--font); font-size: 18px; line-height: 1.55; }
body { min-height: 100dvh; padding: 16px; -webkit-tap-highlight-color: transparent; }
.card { max-width: 560px; margin: 0 auto; background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 20px 16px; box-shadow: 0 2px 10px rgba(0,0,0,.08); }
h1 { font-size: 22px; margin: 0 0 4px; }
h2 { font-size: 20px; margin: 0 0 8px; }
.intro { margin: 0 0 12px; color: var(--muted); font-size: 16px; }
.bar { display: flex; justify-content: space-between; gap: 8px; font-size: 15px; color: var(--muted); margin-bottom: 12px; }
.bar b { color: var(--ink); }
button { font: inherit; min-height: 48px; min-width: 48px; padding: 10px 16px; border-radius: 12px; border: 2px solid var(--line); background: var(--panel); color: var(--ink); cursor: pointer; touch-action: manipulation; }
button.primary { background: var(--accent); border-color: var(--accent); color: #fff; font-weight: 700; }
button:disabled { cursor: default; }
button:focus-visible { outline: 3px solid var(--accent); outline-offset: 2px; }
.question { font-size: 20px; font-weight: 600; margin: 8px 0 14px; }
.feedback { margin-top: 12px; padding: 10px 14px; border-radius: 12px; font-size: 17px; }
.feedback.ok { background: var(--ok-soft); color: var(--ok); }
.feedback.bad { background: var(--bad-soft); color: var(--bad); }
.tag { display: inline-block; font-size: 13px; padding: 1px 8px; border-radius: 999px; background: var(--panel); margin-right: 6px; }
.next { width: 100%; margin-top: 12px; }
.result .big { font-size: 34px; font-weight: 800; margin: 4px 0; }
.muted { color: var(--muted); font-size: 15px; }
.errs { margin: 12px 0; padding: 10px 14px; border-radius: 12px; background: var(--warn-soft); color: var(--warn); font-size: 16px; }
.errs ul { margin: 4px 0 0; padding-left: 20px; }
.review { padding-left: 22px; font-size: 16px; }
.review li { margin-bottom: 8px; }
[hidden] { display: none !important; }
.frac { display: inline-flex; flex-direction: column; align-items: center; vertical-align: middle; margin: 0 .12em; line-height: 1.1; font-size: .92em; }
.frac > span:first-child { border-bottom: 2px solid currentColor; padding: 0 .2em; }
.sqrt { white-space: nowrap; }
.sqrt > span { display: inline-block; line-height: 1.2; border-top: .08em solid currentColor; padding: .04em .12em 0; margin-left: -.06em; }
.overline { text-decoration: overline; }
sup { font-size: .65em; line-height: 0; }
@media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
/* 配對題專用 */
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.col { display: grid; gap: 10px; align-content: start; }
.col h3 { margin: 0; font-size: 14px; color: var(--muted); font-weight: 600; }
.tile { font-size: 18px; text-align: center; padding: 10px 8px; }
.tile.sel { border-color: var(--accent); background: var(--accent-soft); }
.tile.done { border-color: var(--ok); background: var(--ok-soft); color: var(--ok); opacity: .8; }
.tile.wrong { border-color: var(--bad); background: var(--bad-soft); color: var(--bad); animation: shake .35s; }
@keyframes shake { 25% { transform: translateX(-5px); } 75% { transform: translateX(5px); } }
</style>
</head>
<body>
<main class="card">
  <h1 id="title"></h1>
  <p class="intro" id="intro"></p>
  <section id="play">
    <div class="bar"><span id="progress"></span><span id="score"></span></div>
    <div class="grid">
      <div class="col" id="left"></div>
      <div class="col" id="right"></div>
    </div>
    <div class="feedback" id="feedback" role="status" hidden></div>
  </section>
  <section id="result" class="result" hidden>
    <h2>全部配對完成！</h2>
    <p class="big" id="final"></p>
    <p class="muted" id="best"></p>
    <p class="muted">分數＝第一次就配對成功的組數。</p>
    <div class="errs" id="errs" hidden></div>
    <ol class="review" id="review" hidden></ol>
    <button type="button" class="primary next" id="replay">再玩一次</button>
    <button type="button" class="next" id="dl-log">下載本次誤解紀錄（JSON）</button>
  </section>
</main>

<script>
/* ==================== 題目資料區：複製檔案後只改這一段 ==================== */
const GAME = {
  id: 'minigame-match',          // 這台裝置記最佳成績用的代碼；每個遊戲檔要不同（小寫英數與連字號）
  title: '重點 3：乘法公式配對',
  intro: '把左邊的式子和右邊展開或分解後的結果配成一對。',
  leftHead: '式子',
  rightHead: '結果',
  misconceptions: {
    drop_middle_term: '完全平方少了中間項',
    square_vs_difference: '把完全平方和平方差搞混',
  },
  pairs: [
    { left: '(a + b)^2', right: 'a^2 + 2ab + b^2' },
    { left: '(a - b)^2', right: 'a^2 - 2ab + b^2' },
    { left: '(a + b)(a - b)', right: 'a^2 - b^2' },
    { left: 'x^2 - 9', right: '(x + 3)(x - 3)' },
  ],
  decoys: [
    { text: 'a^2 + b^2', err: 'drop_middle_term', why: '(a + b)^2 展開有中間項 2ab，不是只有 a^2 + b^2。' },
    { text: '(x - 3)^2', err: 'square_vs_difference', why: '(x - 3)^2 = x^2 - 6x + 9，不是 x^2 - 9。' },
  ],
};
/* ==================== 題目資料區結束 ==================== */
</script>

<script>
/* ---------- 共用小工具（八型小遊戲都一樣） ---------- */
const $ = (s) => document.querySelector(s);
const ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ESC[c]);
const TOKEN = /\[(frac|sqrt|seg):([^\]]*)\]/g;
const SUP = /\^(?:\{([^}]*)\}|(−?\d+|[a-zA-Z]))/g;
const inline = (s) => esc(s).replace(/-/g, '−').replace(SUP, (_, a, b) => `<sup>${a ?? b}</sup>`);
// 數學記號轉成 HTML（只用在題目、選項、回饋這些數學文字上）
function m(text) {
  const s = String(text ?? '');
  let out = '', last = 0;
  for (const k of s.matchAll(TOKEN)) {
    out += inline(s.slice(last, k.index));
    if (k[1] === 'frac') { const [n, d = ''] = k[2].split('|'); out += `<span class="frac"><span>${inline(n)}</span><span>${inline(d)}</span></span>`; }
    else if (k[1] === 'sqrt') out += `<span class="sqrt">√<span>${inline(k[2])}</span></span>`;
    else out += `<span class="overline">${inline(k[2])}</span>`;
    last = k.index + k[0].length;
  }
  return out + inline(s.slice(last));
}
function shuffle(arr) {
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}
// localStorage 在私密瀏覽或某些 file:// 環境會丟錯，一律包 try/catch
const store = {
  get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} },
};
const errTally = new Map();
const noteErr = (code) => { if (code) errTally.set(code, (errTally.get(code) || 0) + 1); };
const errLabel = (code) => GAME.misconceptions?.[code] || code;
function showResult({ score, max, review = [] }) {
  const key = `minigame:${GAME.id}:best`;
  const best = Math.max(score, Number(store.get(key)) || 0);
  store.set(key, best);
  $('#final').textContent = `${score} / ${max}`;
  $('#best').textContent = `這台裝置的最佳成績：${best} / ${max}`;
  const errs = [...errTally.entries()].sort((a, b) => b[1] - a[1]);
  $('#errs').hidden = !errs.length;
  $('#errs').innerHTML = errs.length ? `<b>這一輪最常卡住的地方</b><ul>${errs.map(([k, n]) => `<li>${esc(errLabel(k))}（${n} 次）</li>`).join('')}</ul>` : '';
  $('#review').hidden = !review.length;
  $('#review').innerHTML = review.map((r) => `<li>${r}</li>`).join('');
  $('#play').hidden = true;
  $('#result').hidden = false;
  $('#replay').focus();
}
// ---------- 誤解紀錄：核心和 shared/mylog.js 一字不差，匯出格式相同（見 references/mistake-log.md） ----------
/* MYLOG-CORE START */
const MYLOG_FORMAT = 'math-practice-kit/mistake-log';
const MYLOG_VERSION = 1;
// 一筆本機事件 → 一次作答；不是作答（加入、提示、移動卡片…）就回傳 null
function mylogAttempt(e) {
  const p = (e && e.payload) || {};
  let ok = null;
  if (typeof p.ok === 'boolean') ok = p.ok;
  else if (typeof p.correct === 'boolean') ok = p.correct;
  else if (/_ok$/.test(e.kind || '')) ok = true;
  else if (/_fail$/.test(e.kind || '')) ok = false;
  if (ok === null || p.counted === false || p.kind === 'incomplete') return null;
  const code = ok ? null : String(p.err || (p.kind && p.kind !== 'ok' ? p.kind : '') || 'other');
  const item = p.problemId ?? p.item ?? p.puzzle ?? (p.level != null ? 'level:' + p.level : null) ?? p.content ?? null;
  const step = p.stepKey ?? p.step ?? (p.stepIndex != null ? p.stepIndex : null);
  const detail = {};
  for (const k of ['placement', 'tiles', 'answer', 'expected', 'pick', 'content', 'question']) if (p[k] !== undefined) detail[k] = p[k];
  return {
    game: String(e.game || 'unknown'),
    player: e.player ?? null,
    item: item == null ? null : String(item),
    step: step == null ? null : String(step),
    ok,
    code,
    label: p.errLabel || null,
    at: e.created_at || (p.t ? new Date(p.t).toISOString() : null),
    detail: Object.keys(detail).length ? detail : null,
  };
}
const mylogRate = (n, d) => (d ? Math.round((n / d) * 1000) / 1000 : null);
// 作答清單 → 匯出物件。labels：{ 遊戲: { 代碼: 中文 } }，可省略
function mylogSummarize(attempts, opts) {
  const o = opts || {};
  const labels = o.labels || {};
  const byGame = new Map();
  for (const a of attempts) {
    if (!byGame.has(a.game)) byGame.set(a.game, []);
    byGame.get(a.game).push(a);
  }
  const all = [];
  const games = [...byGame.keys()].sort().map((game) => {
    const list = byGame.get(game).slice().sort((x, y) => String(x.at).localeCompare(String(y.at)));
    all.push(...list);
    const firsts = new Map();
    for (const a of list) { const k = a.item + '|' + a.step; if (!firsts.has(k)) firsts.set(k, a); }
    const mistakes = new Map();
    for (const a of list) {
      if (a.ok) continue;
      let m = mistakes.get(a.code);
      if (!m) { m = { code: a.code, label: a.label || (labels[game] && labels[game][a.code]) || null, count: 0, first: a.at, last: a.at, items: new Map() }; mistakes.set(a.code, m); }
      m.count++; m.last = a.at;
      if (!m.label && a.label) m.label = a.label;
      const ik = a.item + '|' + a.step;
      if (!m.items.has(ik)) m.items.set(ik, { item: a.item, step: a.step, count: 0, example: a.detail });
      m.items.get(ik).count++;
    }
    const steps = new Map();
    for (const a of firsts.values()) {
      const k = a.step == null ? '' : a.step;
      if (!steps.has(k)) steps.set(k, { step: a.step, items: 0, firstTryCorrect: 0 });
      const s = steps.get(k); s.items++; if (a.ok) s.firstTryCorrect++;
    }
    const f = [...firsts.values()];
    return {
      game,
      players: [...new Set(list.map((a) => a.player).filter(Boolean))].sort(),
      range: { from: list[0].at, to: list[list.length - 1].at },
      attempts: list.length,
      correct: list.filter((a) => a.ok).length,
      firstTry: { items: f.length, correct: f.filter((a) => a.ok).length, rate: mylogRate(f.filter((a) => a.ok).length, f.length) },
      mistakes: [...mistakes.values()]
        .sort((a, b) => b.count - a.count || a.code.localeCompare(b.code))
        .map((m) => ({ code: m.code, label: m.label, count: m.count, first: m.first, last: m.last,
          items: [...m.items.values()].sort((a, b) => b.count - a.count).slice(0, 20) })),
      steps: [...steps.values()]
        .sort((a, b) => String(a.step).localeCompare(String(b.step), 'en', { numeric: true }))
        .map((s) => ({ step: s.step, items: s.items, firstTryCorrect: s.firstTryCorrect, rate: mylogRate(s.firstTryCorrect, s.items) })),
    };
  });
  const ats = all.map((a) => a.at).filter(Boolean).sort();
  return {
    format: MYLOG_FORMAT,
    version: MYLOG_VERSION,
    source: o.source || 'my-log',
    exportedAt: (o.now || new Date()).toISOString(),
    player: o.player ?? null,
    range: { from: ats[0] || null, to: ats[ats.length - 1] || null },
    games,
  };
}
// 下載檔名用本地日期：我的誤解紀錄-2026-11-28.json
function mylogFileName(d) {
  const t = d || new Date();
  const z = (n) => String(n).padStart(2, '0');
  return '我的誤解紀錄-' + t.getFullYear() + '-' + z(t.getMonth() + 1) + '-' + z(t.getDate()) + '.json';
}
/* MYLOG-CORE END */
const attempts = [];
// 記一次作答；同時寫進這個網址來源的本機紀錄（mg-local-db-v1），和遊戲放在一起時 my-log.html 也看得到
function recordAttempt({ item, step = null, ok, err = null, detail = {} }) {
  const at = new Date().toISOString();
  const code = ok ? null : (err || 'other');
  const label = code && GAME.misconceptions?.[code] ? GAME.misconceptions[code] : null;
  attempts.push({ game: GAME.id, player: null, item: String(item), step: step == null ? null : String(step), ok, code, label, at, detail });
  try {
    const KEY = 'mg-local-db-v1';
    const db = JSON.parse(localStorage.getItem(KEY)) || { events: [], scores: [] };
    const payload = { item: String(item), step, ok, err: code, errLabel: label, ...detail, t: Date.now() };
    db.events = (db.events || []).concat({ id: Date.now() * 100 + (attempts.length % 100), created_at: at, game: GAME.id, room: null, player: null, kind: 'answer', payload }).slice(-3000);
    localStorage.setItem(KEY, JSON.stringify(db));
  } catch {}
}
function downloadLog() {
  const blob = new Blob([JSON.stringify(mylogSummarize(attempts, { source: 'minigame' }), null, 2)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = mylogFileName();
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
function init(typeName) {
  document.title = `${GAME.title}｜${typeName}`;
  $('#title').innerHTML = m(GAME.title);
  $('#intro').innerHTML = m(GAME.intro);
  $('#replay').addEventListener('click', () => { attempts.length = 0; start(); });
  $('#dl-log').addEventListener('click', downloadLog);
  start();
}

/* ---------- 配對題 ---------- */
let picked = null;            // {side:'L'|'R', key}
let matched = new Set();      // 已配對的 pair 索引
let missed = new Set();       // 配錯過的左欄 pair 索引
let score = 0, review = [], lock = false;
function start() {
  errTally.clear();
  picked = null; matched = new Set(); missed = new Set(); score = 0; review = []; lock = false;
  const lefts = shuffle(GAME.pairs.map((p, i) => ({ key: String(i), text: p.left })));
  const rights = shuffle([
    ...GAME.pairs.map((p, i) => ({ key: String(i), text: p.right })),
    ...(GAME.decoys || []).map((d, j) => ({ key: `d${j}`, text: d.text })),
  ]);
  const tile = (side, t) => `<button type="button" class="tile" data-side="${side}" data-key="${t.key}">${m(t.text)}</button>`;
  $('#left').innerHTML = `<h3>${esc(GAME.leftHead || '')}</h3>` + lefts.map((t) => tile('L', t)).join('');
  $('#right').innerHTML = `<h3>${esc(GAME.rightHead || '')}</h3>` + rights.map((t) => tile('R', t)).join('');
  $('#feedback').hidden = true;
  $('#result').hidden = true;
  $('#play').hidden = false;
  status();
}
function status() {
  $('#progress').innerHTML = `已配對 <b>${matched.size}</b> / ${GAME.pairs.length}`;
  $('#score').innerHTML = `得分 <b>${score}</b>`;
}
const tileOf = (side, key) => document.querySelector(`.tile[data-side="${side}"][data-key="${key}"]`);
function judge(lKey, rKey) {
  const fb = $('#feedback');
  const L = tileOf('L', lKey), R = tileOf('R', rKey);
  L.classList.remove('sel'); R.classList.remove('sel');
  const pair = GAME.pairs[Number(lKey)];
  const decoy0 = rKey.startsWith('d') ? GAME.decoys[Number(rKey.slice(1))] : null;
  recordAttempt({ item: `pair${Number(lKey) + 1}`, ok: lKey === rKey, err: decoy0?.err, detail: { question: pair.left, answer: decoy0 ? decoy0.text : GAME.pairs[Number(rKey)].right, expected: pair.right } });
  if (lKey === rKey) {
    matched.add(lKey);
    if (!missed.has(lKey)) score++;
    for (const el of [L, R]) { el.classList.add('done'); el.disabled = true; }
    fb.className = 'feedback ok';
    fb.innerHTML = `配對成功：${m(pair.left)} ＝ ${m(pair.right)}`;
    status();
    if (matched.size === GAME.pairs.length) setTimeout(() => showResult({ score, max: GAME.pairs.length, review }), 700);
  } else {
    if (!missed.has(lKey)) review.push(`${m(pair.left)} ＝ ${m(pair.right)}`);
    missed.add(lKey);
    const decoy = rKey.startsWith('d') ? GAME.decoys[Number(rKey.slice(1))] : null;
    if (decoy) noteErr(decoy.err);
    fb.className = 'feedback bad';
    fb.innerHTML = decoy
      ? `${decoy.err ? `<span class="tag">${esc(errLabel(decoy.err))}</span>` : ''}${m(decoy.why || '這兩個不相等。')}`
      : `${m(pair.left)} 和 ${m(GAME.pairs[Number(rKey)].right)} 不相等，再想一次。`;
    lock = true;
    for (const el of [L, R]) el.classList.add('wrong');
    setTimeout(() => { for (const el of [L, R]) el.classList.remove('wrong'); lock = false; }, 600);
  }
  fb.hidden = false;
}
$('#play').addEventListener('click', (e) => {
  const t = e.target.closest('.tile');
  if (!t || t.disabled || lock) return;
  const me = { side: t.dataset.side, key: t.dataset.key };
  if (!picked || picked.side === me.side) {
    document.querySelectorAll('.tile.sel').forEach((x) => x.classList.remove('sel'));
    if (picked && picked.side === me.side && picked.key === me.key) { picked = null; return; }
    picked = me;
    t.classList.add('sel');
    return;
  }
  const lKey = picked.side === 'L' ? picked.key : me.key;
  const rKey = picked.side === 'R' ? picked.key : me.key;
  picked = null;
  judge(lKey, rKey);
});
init('配對題');
</script>
</body>
</html>
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_MINIGAMES_MATCH_HTML_E575E22C73

# math-practice-kit/assets/minigames/mcq.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/minigames/mcq.html")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/minigames/mcq.html" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_MINIGAMES_MCQ_HTML_A4DE036F95'
<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>選擇題小遊戲</title>
<!--
  單檔選擇題小遊戲：CSS／JS 都在這個檔案裡，不連任何外部網址，可以直接雙擊開啟（file://），也可以放在任何靜態伺服器。
  改內容：只改下面「題目資料區」的 GAME 物件。每個錯誤選項寫一個誤解代碼 err 和一句診斷 why。
  數學記號：[frac:分子|分母]、[sqrt:被開方數]、[seg:AB]、x^2、x^{10}；ASCII 減號 - 會自動顯示成 −。不支援巢狀（分數裡再放根號）。
  題型概念參考 teaching-minigames（MIT, mathruffian-dot），程式為重寫。
-->
<style>
:root {
  --bg: #f6f4ee; --panel: #ffffff; --ink: #1f2430; --muted: #6b7280; --line: #d9d4c7;
  --accent: #6b4fd8; --accent-soft: #ece8fb; --ok: #1f8a4c; --ok-soft: #e3f4ea;
  --bad: #c53030; --bad-soft: #fde8e8; --warn: #8a5a00; --warn-soft: #fdf3e1;
  --radius: 14px; --font: "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", system-ui, sans-serif;
  color-scheme: light dark;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #15171c; --panel: #1f232b; --ink: #eef0f4; --muted: #9aa3b2; --line: #343a46;
    --accent: #9d86ff; --accent-soft: #2a2546; --ok: #4ccb84; --ok-soft: #173326;
    --bad: #ff7b7b; --bad-soft: #3a2224; --warn: #f0b85a; --warn-soft: #3a2e17;
  }
}
* { box-sizing: border-box; }
html, body { margin: 0; background: var(--bg); color: var(--ink); font-family: var(--font); font-size: 18px; line-height: 1.55; }
body { min-height: 100dvh; padding: 16px; -webkit-tap-highlight-color: transparent; }
.card { max-width: 560px; margin: 0 auto; background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 20px 16px; box-shadow: 0 2px 10px rgba(0,0,0,.08); }
h1 { font-size: 22px; margin: 0 0 4px; }
h2 { font-size: 20px; margin: 0 0 8px; }
.intro { margin: 0 0 12px; color: var(--muted); font-size: 16px; }
.bar { display: flex; justify-content: space-between; gap: 8px; font-size: 15px; color: var(--muted); margin-bottom: 12px; }
.bar b { color: var(--ink); }
button { font: inherit; min-height: 48px; min-width: 48px; padding: 10px 16px; border-radius: 12px; border: 2px solid var(--line); background: var(--panel); color: var(--ink); cursor: pointer; touch-action: manipulation; }
button.primary { background: var(--accent); border-color: var(--accent); color: #fff; font-weight: 700; }
button:disabled { cursor: default; }
button:focus-visible { outline: 3px solid var(--accent); outline-offset: 2px; }
.question { font-size: 20px; font-weight: 600; margin: 8px 0 14px; }
.feedback { margin-top: 12px; padding: 10px 14px; border-radius: 12px; font-size: 17px; }
.feedback.ok { background: var(--ok-soft); color: var(--ok); }
.feedback.bad { background: var(--bad-soft); color: var(--bad); }
.tag { display: inline-block; font-size: 13px; padding: 1px 8px; border-radius: 999px; background: var(--panel); margin-right: 6px; }
.next { width: 100%; margin-top: 12px; }
.result .big { font-size: 34px; font-weight: 800; margin: 4px 0; }
.muted { color: var(--muted); font-size: 15px; }
.errs { margin: 12px 0; padding: 10px 14px; border-radius: 12px; background: var(--warn-soft); color: var(--warn); font-size: 16px; }
.errs ul { margin: 4px 0 0; padding-left: 20px; }
.review { padding-left: 22px; font-size: 16px; }
.review li { margin-bottom: 8px; }
[hidden] { display: none !important; }
.frac { display: inline-flex; flex-direction: column; align-items: center; vertical-align: middle; margin: 0 .12em; line-height: 1.1; font-size: .92em; }
.frac > span:first-child { border-bottom: 2px solid currentColor; padding: 0 .2em; }
.sqrt { white-space: nowrap; }
.sqrt > span { display: inline-block; line-height: 1.2; border-top: .08em solid currentColor; padding: .04em .12em 0; margin-left: -.06em; }
.overline { text-decoration: overline; }
sup { font-size: .65em; line-height: 0; }
@media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
/* 選擇題專用 */
.options { display: grid; gap: 10px; }
.opt { text-align: left; font-size: 19px; }
.opt.correct { border-color: var(--ok); background: var(--ok-soft); color: var(--ok); }
.opt.wrong { border-color: var(--bad); background: var(--bad-soft); color: var(--bad); }
</style>
</head>
<body>
<main class="card">
  <h1 id="title"></h1>
  <p class="intro" id="intro"></p>
  <section id="play">
    <div class="bar"><span id="progress"></span><span id="score"></span></div>
    <div class="question" id="question"></div>
    <div class="options" id="options"></div>
    <div class="feedback" id="feedback" role="status" hidden></div>
    <button type="button" class="primary next" id="next" hidden>下一題</button>
  </section>
  <section id="result" class="result" hidden>
    <h2>完成！</h2>
    <p class="big" id="final"></p>
    <p class="muted" id="best"></p>
    <div class="errs" id="errs" hidden></div>
    <ol class="review" id="review" hidden></ol>
    <button type="button" class="primary next" id="replay">再玩一次</button>
    <button type="button" class="next" id="dl-log">下載本次誤解紀錄（JSON）</button>
  </section>
</main>

<script>
/* ==================== 題目資料區：複製檔案後只改這一段 ==================== */
const GAME = {
  id: 'minigame-mcq',            // 這台裝置記最佳成績用的代碼；每個遊戲檔要不同（小寫英數與連字號）
  title: '重點 1：解一元一次方程式的下一步',
  intro: '選出正確的下一步。選錯時會說明錯在哪裡。',
  shuffleQuestions: false,       // true＝題目順序隨機；選項一律隨機排列
  misconceptions: {              // 誤解代碼 → 給學生看的中文名稱（結算時統計）
    sign_not_flipped: '移項沒有變號',
    order_swap: '減法前後對調',
    sign_error: '正負號判斷錯',
    multiply_not_divide: '該除卻用乘',
    frac_inverted: '分數上下顛倒',
  },
  questions: [
    {
      q: '解 x + 5 = 12，下一步是？',
      options: [
        { text: 'x = 12 - 5', ok: true },
        { text: 'x = 12 + 5', err: 'sign_not_flipped', why: '+5 搬到等號右邊要變號，變成 -5。' },
        { text: 'x = 5 - 12', err: 'order_swap', why: '是 12 減 5，前後不能對調。' },
      ],
      explain: '等號兩邊同時減 5。',
    },
    {
      q: '解 3x = -12，x 等於多少？',
      options: [
        { text: 'x = -4', ok: true },
        { text: 'x = 4', err: 'sign_error', why: '負數除以正數，結果是負數。' },
        { text: 'x = -36', err: 'multiply_not_divide', why: '兩邊要同除以 3，不是同乘 3。' },
        { text: 'x = -[frac:1|4]', err: 'frac_inverted', why: 'x = -12 ÷ 3，不是 3 ÷ (-12)。' },
      ],
      explain: '兩邊同除以 x 的係數 3。',
    },
    {
      q: '解 2x - 7 = 3x + 1，把 x 項移到左邊、常數移到右邊，正確的是？',
      options: [
        { text: '2x - 3x = 1 + 7', ok: true },
        { text: '2x + 3x = 1 - 7', err: 'sign_not_flipped', why: '兩項搬過去都要變號：3x 變 -3x，-7 變 +7。' },
        { text: '2x - 3x = 1 - 7', err: 'sign_not_flipped', why: '-7 搬到右邊要變成 +7。' },
      ],
      explain: '合併後 -x = 8，所以 x = -8。',
    },
  ],
};
/* ==================== 題目資料區結束 ==================== */
</script>

<script>
/* ---------- 共用小工具（八型小遊戲都一樣） ---------- */
const $ = (s) => document.querySelector(s);
const ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ESC[c]);
const TOKEN = /\[(frac|sqrt|seg):([^\]]*)\]/g;
const SUP = /\^(?:\{([^}]*)\}|(−?\d+|[a-zA-Z]))/g;
const inline = (s) => esc(s).replace(/-/g, '−').replace(SUP, (_, a, b) => `<sup>${a ?? b}</sup>`);
// 數學記號轉成 HTML（只用在題目、選項、回饋這些數學文字上）
function m(text) {
  const s = String(text ?? '');
  let out = '', last = 0;
  for (const k of s.matchAll(TOKEN)) {
    out += inline(s.slice(last, k.index));
    if (k[1] === 'frac') { const [n, d = ''] = k[2].split('|'); out += `<span class="frac"><span>${inline(n)}</span><span>${inline(d)}</span></span>`; }
    else if (k[1] === 'sqrt') out += `<span class="sqrt">√<span>${inline(k[2])}</span></span>`;
    else out += `<span class="overline">${inline(k[2])}</span>`;
    last = k.index + k[0].length;
  }
  return out + inline(s.slice(last));
}
function shuffle(arr) {
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}
// localStorage 在私密瀏覽或某些 file:// 環境會丟錯，一律包 try/catch
const store = {
  get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} },
};
const errTally = new Map();
const noteErr = (code) => { if (code) errTally.set(code, (errTally.get(code) || 0) + 1); };
const errLabel = (code) => GAME.misconceptions?.[code] || code;
function showResult({ score, max, review = [] }) {
  const key = `minigame:${GAME.id}:best`;
  const best = Math.max(score, Number(store.get(key)) || 0);
  store.set(key, best);
  $('#final').textContent = `${score} / ${max}`;
  $('#best').textContent = `這台裝置的最佳成績：${best} / ${max}`;
  const errs = [...errTally.entries()].sort((a, b) => b[1] - a[1]);
  $('#errs').hidden = !errs.length;
  $('#errs').innerHTML = errs.length ? `<b>這一輪最常卡住的地方</b><ul>${errs.map(([k, n]) => `<li>${esc(errLabel(k))}（${n} 次）</li>`).join('')}</ul>` : '';
  $('#review').hidden = !review.length;
  $('#review').innerHTML = review.map((r) => `<li>${r}</li>`).join('');
  $('#play').hidden = true;
  $('#result').hidden = false;
  $('#replay').focus();
}
// ---------- 誤解紀錄：核心和 shared/mylog.js 一字不差，匯出格式相同（見 references/mistake-log.md） ----------
/* MYLOG-CORE START */
const MYLOG_FORMAT = 'math-practice-kit/mistake-log';
const MYLOG_VERSION = 1;
// 一筆本機事件 → 一次作答；不是作答（加入、提示、移動卡片…）就回傳 null
function mylogAttempt(e) {
  const p = (e && e.payload) || {};
  let ok = null;
  if (typeof p.ok === 'boolean') ok = p.ok;
  else if (typeof p.correct === 'boolean') ok = p.correct;
  else if (/_ok$/.test(e.kind || '')) ok = true;
  else if (/_fail$/.test(e.kind || '')) ok = false;
  if (ok === null || p.counted === false || p.kind === 'incomplete') return null;
  const code = ok ? null : String(p.err || (p.kind && p.kind !== 'ok' ? p.kind : '') || 'other');
  const item = p.problemId ?? p.item ?? p.puzzle ?? (p.level != null ? 'level:' + p.level : null) ?? p.content ?? null;
  const step = p.stepKey ?? p.step ?? (p.stepIndex != null ? p.stepIndex : null);
  const detail = {};
  for (const k of ['placement', 'tiles', 'answer', 'expected', 'pick', 'content', 'question']) if (p[k] !== undefined) detail[k] = p[k];
  return {
    game: String(e.game || 'unknown'),
    player: e.player ?? null,
    item: item == null ? null : String(item),
    step: step == null ? null : String(step),
    ok,
    code,
    label: p.errLabel || null,
    at: e.created_at || (p.t ? new Date(p.t).toISOString() : null),
    detail: Object.keys(detail).length ? detail : null,
  };
}
const mylogRate = (n, d) => (d ? Math.round((n / d) * 1000) / 1000 : null);
// 作答清單 → 匯出物件。labels：{ 遊戲: { 代碼: 中文 } }，可省略
function mylogSummarize(attempts, opts) {
  const o = opts || {};
  const labels = o.labels || {};
  const byGame = new Map();
  for (const a of attempts) {
    if (!byGame.has(a.game)) byGame.set(a.game, []);
    byGame.get(a.game).push(a);
  }
  const all = [];
  const games = [...byGame.keys()].sort().map((game) => {
    const list = byGame.get(game).slice().sort((x, y) => String(x.at).localeCompare(String(y.at)));
    all.push(...list);
    const firsts = new Map();
    for (const a of list) { const k = a.item + '|' + a.step; if (!firsts.has(k)) firsts.set(k, a); }
    const mistakes = new Map();
    for (const a of list) {
      if (a.ok) continue;
      let m = mistakes.get(a.code);
      if (!m) { m = { code: a.code, label: a.label || (labels[game] && labels[game][a.code]) || null, count: 0, first: a.at, last: a.at, items: new Map() }; mistakes.set(a.code, m); }
      m.count++; m.last = a.at;
      if (!m.label && a.label) m.label = a.label;
      const ik = a.item + '|' + a.step;
      if (!m.items.has(ik)) m.items.set(ik, { item: a.item, step: a.step, count: 0, example: a.detail });
      m.items.get(ik).count++;
    }
    const steps = new Map();
    for (const a of firsts.values()) {
      const k = a.step == null ? '' : a.step;
      if (!steps.has(k)) steps.set(k, { step: a.step, items: 0, firstTryCorrect: 0 });
      const s = steps.get(k); s.items++; if (a.ok) s.firstTryCorrect++;
    }
    const f = [...firsts.values()];
    return {
      game,
      players: [...new Set(list.map((a) => a.player).filter(Boolean))].sort(),
      range: { from: list[0].at, to: list[list.length - 1].at },
      attempts: list.length,
      correct: list.filter((a) => a.ok).length,
      firstTry: { items: f.length, correct: f.filter((a) => a.ok).length, rate: mylogRate(f.filter((a) => a.ok).length, f.length) },
      mistakes: [...mistakes.values()]
        .sort((a, b) => b.count - a.count || a.code.localeCompare(b.code))
        .map((m) => ({ code: m.code, label: m.label, count: m.count, first: m.first, last: m.last,
          items: [...m.items.values()].sort((a, b) => b.count - a.count).slice(0, 20) })),
      steps: [...steps.values()]
        .sort((a, b) => String(a.step).localeCompare(String(b.step), 'en', { numeric: true }))
        .map((s) => ({ step: s.step, items: s.items, firstTryCorrect: s.firstTryCorrect, rate: mylogRate(s.firstTryCorrect, s.items) })),
    };
  });
  const ats = all.map((a) => a.at).filter(Boolean).sort();
  return {
    format: MYLOG_FORMAT,
    version: MYLOG_VERSION,
    source: o.source || 'my-log',
    exportedAt: (o.now || new Date()).toISOString(),
    player: o.player ?? null,
    range: { from: ats[0] || null, to: ats[ats.length - 1] || null },
    games,
  };
}
// 下載檔名用本地日期：我的誤解紀錄-2026-11-28.json
function mylogFileName(d) {
  const t = d || new Date();
  const z = (n) => String(n).padStart(2, '0');
  return '我的誤解紀錄-' + t.getFullYear() + '-' + z(t.getMonth() + 1) + '-' + z(t.getDate()) + '.json';
}
/* MYLOG-CORE END */
const attempts = [];
// 記一次作答；同時寫進這個網址來源的本機紀錄（mg-local-db-v1），和遊戲放在一起時 my-log.html 也看得到
function recordAttempt({ item, step = null, ok, err = null, detail = {} }) {
  const at = new Date().toISOString();
  const code = ok ? null : (err || 'other');
  const label = code && GAME.misconceptions?.[code] ? GAME.misconceptions[code] : null;
  attempts.push({ game: GAME.id, player: null, item: String(item), step: step == null ? null : String(step), ok, code, label, at, detail });
  try {
    const KEY = 'mg-local-db-v1';
    const db = JSON.parse(localStorage.getItem(KEY)) || { events: [], scores: [] };
    const payload = { item: String(item), step, ok, err: code, errLabel: label, ...detail, t: Date.now() };
    db.events = (db.events || []).concat({ id: Date.now() * 100 + (attempts.length % 100), created_at: at, game: GAME.id, room: null, player: null, kind: 'answer', payload }).slice(-3000);
    localStorage.setItem(KEY, JSON.stringify(db));
  } catch {}
}
function downloadLog() {
  const blob = new Blob([JSON.stringify(mylogSummarize(attempts, { source: 'minigame' }), null, 2)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = mylogFileName();
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
function init(typeName) {
  document.title = `${GAME.title}｜${typeName}`;
  $('#title').innerHTML = m(GAME.title);
  $('#intro').innerHTML = m(GAME.intro);
  $('#replay').addEventListener('click', () => { attempts.length = 0; start(); });
  $('#dl-log').addEventListener('click', downloadLog);
  start();
}

/* ---------- 選擇題 ---------- */
let list = [], idx = 0, score = 0, review = [];
function start() {
  errTally.clear();
  list = GAME.shuffleQuestions ? shuffle(GAME.questions) : [...GAME.questions];
  idx = 0; score = 0; review = [];
  $('#result').hidden = true;
  $('#play').hidden = false;
  showQuestion();
}
function showQuestion() {
  const q = list[idx];
  $('#progress').innerHTML = `第 <b>${idx + 1}</b> / ${list.length} 題`;
  $('#score').innerHTML = `得分 <b>${score}</b>`;
  $('#question').innerHTML = m(q.q);
  const opts = shuffle(q.options.map((o, i) => ({ ...o, i })));
  $('#options').innerHTML = opts.map((o) => `<button type="button" class="opt" data-i="${o.i}">${m(o.text)}</button>`).join('');
  $('#feedback').hidden = true;
  $('#next').hidden = true;
}
$('#options').addEventListener('click', (e) => {
  const btn = e.target.closest('.opt');
  if (!btn || btn.disabled) return;
  const q = list[idx];
  const pick = q.options[Number(btn.dataset.i)];
  const right = q.options.find((o) => o.ok);
  document.querySelectorAll('.opt').forEach((b) => {
    b.disabled = true;
    if (q.options[Number(b.dataset.i)].ok) b.classList.add('correct');
  });
  recordAttempt({ item: `q${GAME.questions.indexOf(q) + 1}`, ok: !!pick.ok, err: pick.err, detail: { question: q.q, answer: pick.text, expected: right.text } });
  const fb = $('#feedback');
  if (pick.ok) {
    score++;
    fb.className = 'feedback ok';
    fb.innerHTML = `答對了！${m(q.explain || '')}`;
  } else {
    btn.classList.add('wrong');
    noteErr(pick.err);
    fb.className = 'feedback bad';
    fb.innerHTML = `${pick.err ? `<span class="tag">${esc(errLabel(pick.err))}</span>` : ''}${m(pick.why || '這個選項不對。')}<br>正確答案：${m(right.text)}。${m(q.explain || '')}`;
    review.push(`${m(q.q)}<br><span class="muted">你選 ${m(pick.text)}，正確是 ${m(right.text)}</span>`);
  }
  fb.hidden = false;
  $('#score').innerHTML = `得分 <b>${score}</b>`;
  const next = $('#next');
  next.textContent = idx + 1 < list.length ? '下一題' : '看結果';
  next.hidden = false;
  next.focus();
});
$('#next').addEventListener('click', () => {
  idx++;
  if (idx < list.length) showQuestion();
  else showResult({ score, max: list.length, review });
});
init('選擇題');
</script>
</body>
</html>
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_MINIGAMES_MCQ_HTML_A4DE036F95

# math-practice-kit/assets/minigames/memory.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/minigames/memory.html")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/minigames/memory.html" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_MINIGAMES_MEMORY_HTML_FBA89E020E'
<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>記憶翻牌小遊戲</title>
<!--
  單檔記憶翻牌小遊戲：CSS／JS 都在這個檔案裡，不連任何外部網址，可以直接雙擊開啟（file://），也可以放在任何靜態伺服器。
  操作：一次翻兩張，相等就留著，不相等會蓋回去。步數越少分數越高。
  改內容：只改下面「題目資料區」的 GAME 物件。pairs 是相等的兩張；traps 寫「很像但不相等」的兩張，
  學生翻到這組時顯示 why 並記一次 err。牌數建議 4～8 對（手機一頁放得下）。
  數學記號：[frac:分子|分母]、[sqrt:被開方數]、[seg:AB]、x^2、x^{10}；ASCII 減號 - 會自動顯示成 −。不支援巢狀。
  題型概念參考 teaching-minigames（MIT, mathruffian-dot），程式為重寫。
-->
<style>
:root {
  --bg: #f6f4ee; --panel: #ffffff; --ink: #1f2430; --muted: #6b7280; --line: #d9d4c7;
  --accent: #6b4fd8; --accent-soft: #ece8fb; --ok: #1f8a4c; --ok-soft: #e3f4ea;
  --bad: #c53030; --bad-soft: #fde8e8; --warn: #8a5a00; --warn-soft: #fdf3e1;
  --radius: 14px; --font: "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", system-ui, sans-serif;
  color-scheme: light dark;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #15171c; --panel: #1f232b; --ink: #eef0f4; --muted: #9aa3b2; --line: #343a46;
    --accent: #9d86ff; --accent-soft: #2a2546; --ok: #4ccb84; --ok-soft: #173326;
    --bad: #ff7b7b; --bad-soft: #3a2224; --warn: #f0b85a; --warn-soft: #3a2e17;
  }
}
* { box-sizing: border-box; }
html, body { margin: 0; background: var(--bg); color: var(--ink); font-family: var(--font); font-size: 18px; line-height: 1.55; }
body { min-height: 100dvh; padding: 16px; -webkit-tap-highlight-color: transparent; }
.card { max-width: 560px; margin: 0 auto; background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 20px 16px; box-shadow: 0 2px 10px rgba(0,0,0,.08); }
h1 { font-size: 22px; margin: 0 0 4px; }
h2 { font-size: 20px; margin: 0 0 8px; }
.intro { margin: 0 0 12px; color: var(--muted); font-size: 16px; }
.bar { display: flex; justify-content: space-between; gap: 8px; font-size: 15px; color: var(--muted); margin-bottom: 12px; }
.bar b { color: var(--ink); }
button { font: inherit; min-height: 48px; min-width: 48px; padding: 10px 16px; border-radius: 12px; border: 2px solid var(--line); background: var(--panel); color: var(--ink); cursor: pointer; touch-action: manipulation; }
button.primary { background: var(--accent); border-color: var(--accent); color: #fff; font-weight: 700; }
button:disabled { cursor: default; }
button:focus-visible { outline: 3px solid var(--accent); outline-offset: 2px; }
.question { font-size: 20px; font-weight: 600; margin: 8px 0 14px; }
.feedback { margin-top: 12px; padding: 10px 14px; border-radius: 12px; font-size: 17px; }
.feedback.ok { background: var(--ok-soft); color: var(--ok); }
.feedback.bad { background: var(--bad-soft); color: var(--bad); }
.tag { display: inline-block; font-size: 13px; padding: 1px 8px; border-radius: 999px; background: var(--panel); margin-right: 6px; }
.next { width: 100%; margin-top: 12px; }
.result .big { font-size: 34px; font-weight: 800; margin: 4px 0; }
.muted { color: var(--muted); font-size: 15px; }
.errs { margin: 12px 0; padding: 10px 14px; border-radius: 12px; background: var(--warn-soft); color: var(--warn); font-size: 16px; }
.errs ul { margin: 4px 0 0; padding-left: 20px; }
.review { padding-left: 22px; font-size: 16px; }
.review li { margin-bottom: 8px; }
[hidden] { display: none !important; }
.frac { display: inline-flex; flex-direction: column; align-items: center; vertical-align: middle; margin: 0 .12em; line-height: 1.1; font-size: .92em; }
.frac > span:first-child { border-bottom: 2px solid currentColor; padding: 0 .2em; }
.sqrt { white-space: nowrap; }
.sqrt > span { display: inline-block; line-height: 1.2; border-top: .08em solid currentColor; padding: .04em .12em 0; margin-left: -.06em; }
.overline { text-decoration: overline; }
sup { font-size: .65em; line-height: 0; }
@media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
/* 記憶翻牌專用 */
.cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(100px, 1fr)); gap: 8px; }
.mcard { min-height: 92px; padding: 6px; font-size: 17px; line-height: 1.3; display: grid; place-items: center; }
.mcard .face { display: none; }
.mcard .back { font-size: 28px; color: var(--muted); }
.mcard.open .face, .mcard.done .face { display: inline; }
.mcard.open .back, .mcard.done .back { display: none; }
.mcard.open { border-color: var(--accent); background: var(--accent-soft); animation: flip .2s ease-out; }
.mcard.done { border-color: var(--ok); background: var(--ok-soft); color: var(--ok); }
.mcard.miss { border-color: var(--bad); background: var(--bad-soft); }
@keyframes flip { from { transform: scaleX(.2); } to { transform: none; } }
</style>
</head>
<body>
<main class="card">
  <h1 id="title"></h1>
  <p class="intro" id="intro"></p>
  <section id="play">
    <div class="bar"><span id="progress"></span><span id="moves"></span></div>
    <div class="cards" id="cards"></div>
    <div class="feedback" id="feedback" role="status" hidden></div>
  </section>
  <section id="result" class="result" hidden>
    <h2>全部翻開了！</h2>
    <p class="big" id="final"></p>
    <p class="muted" id="best"></p>
    <p class="muted" id="move-note"></p>
    <div class="errs" id="errs" hidden></div>
    <ol class="review" id="review" hidden></ol>
    <button type="button" class="primary next" id="replay">再玩一次</button>
    <button type="button" class="next" id="dl-log">下載本次誤解紀錄（JSON）</button>
  </section>
</main>

<script>
/* ==================== 題目資料區：複製檔案後只改這一段 ==================== */
const GAME = {
  id: 'minigame-memory',         // 這台裝置記最佳成績用的代碼；每個遊戲檔要不同（小寫英數與連字號）
  title: '重點 6：因式分解翻牌',
  intro: '翻兩張牌，式子和它的因式分解相等就配成一對。',
  misconceptions: {
    sign_in_square: '完全平方的正負號錯',
    factor_sign: '因式的正負號錯',
  },
  pairs: [
    { a: 'x^2 - 9', b: '(x + 3)(x - 3)' },
    { a: 'x^2 + 6x + 9', b: '(x + 3)^2' },
    { a: 'x^2 - 6x + 9', b: '(x - 3)^2' },
    { a: 'x^2 + 5x + 6', b: '(x + 2)(x + 3)' },
    { a: 'x^2 - x - 6', b: '(x - 3)(x + 2)' },
  ],
  traps: [
    { a: 'x^2 - 6x + 9', b: '(x + 3)^2', err: 'sign_in_square', why: '(x + 3)^2 展開是 x^2 + 6x + 9，中間項是 +6x。' },
    { a: 'x^2 + 6x + 9', b: '(x - 3)^2', err: 'sign_in_square', why: '(x - 3)^2 展開是 x^2 - 6x + 9，中間項是 -6x。' },
    { a: 'x^2 - x - 6', b: '(x + 2)(x + 3)', err: 'factor_sign', why: '(x + 2)(x + 3) 的常數項是 +6，不是 -6。' },
  ],
};
/* ==================== 題目資料區結束 ==================== */
</script>

<script>
/* ---------- 共用小工具（八型小遊戲都一樣） ---------- */
const $ = (s) => document.querySelector(s);
const ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ESC[c]);
const TOKEN = /\[(frac|sqrt|seg):([^\]]*)\]/g;
const SUP = /\^(?:\{([^}]*)\}|(−?\d+|[a-zA-Z]))/g;
const inline = (s) => esc(s).replace(/-/g, '−').replace(SUP, (_, a, b) => `<sup>${a ?? b}</sup>`);
// 數學記號轉成 HTML（只用在題目、選項、回饋這些數學文字上）
function m(text) {
  const s = String(text ?? '');
  let out = '', last = 0;
  for (const k of s.matchAll(TOKEN)) {
    out += inline(s.slice(last, k.index));
    if (k[1] === 'frac') { const [n, d = ''] = k[2].split('|'); out += `<span class="frac"><span>${inline(n)}</span><span>${inline(d)}</span></span>`; }
    else if (k[1] === 'sqrt') out += `<span class="sqrt">√<span>${inline(k[2])}</span></span>`;
    else out += `<span class="overline">${inline(k[2])}</span>`;
    last = k.index + k[0].length;
  }
  return out + inline(s.slice(last));
}
function shuffle(arr) {
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}
// localStorage 在私密瀏覽或某些 file:// 環境會丟錯，一律包 try/catch
const store = {
  get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} },
};
const errTally = new Map();
const noteErr = (code) => { if (code) errTally.set(code, (errTally.get(code) || 0) + 1); };
const errLabel = (code) => GAME.misconceptions?.[code] || code;
function showResult({ score, max, review = [] }) {
  const key = `minigame:${GAME.id}:best`;
  const best = Math.max(score, Number(store.get(key)) || 0);
  store.set(key, best);
  $('#final').textContent = `${score} / ${max}`;
  $('#best').textContent = `這台裝置的最佳成績：${best} / ${max}`;
  const errs = [...errTally.entries()].sort((a, b) => b[1] - a[1]);
  $('#errs').hidden = !errs.length;
  $('#errs').innerHTML = errs.length ? `<b>這一輪最常卡住的地方</b><ul>${errs.map(([k, n]) => `<li>${esc(errLabel(k))}（${n} 次）</li>`).join('')}</ul>` : '';
  $('#review').hidden = !review.length;
  $('#review').innerHTML = review.map((r) => `<li>${r}</li>`).join('');
  $('#play').hidden = true;
  $('#result').hidden = false;
  $('#replay').focus();
}
// ---------- 誤解紀錄：核心和 shared/mylog.js 一字不差，匯出格式相同（見 references/mistake-log.md） ----------
/* MYLOG-CORE START */
const MYLOG_FORMAT = 'math-practice-kit/mistake-log';
const MYLOG_VERSION = 1;
// 一筆本機事件 → 一次作答；不是作答（加入、提示、移動卡片…）就回傳 null
function mylogAttempt(e) {
  const p = (e && e.payload) || {};
  let ok = null;
  if (typeof p.ok === 'boolean') ok = p.ok;
  else if (typeof p.correct === 'boolean') ok = p.correct;
  else if (/_ok$/.test(e.kind || '')) ok = true;
  else if (/_fail$/.test(e.kind || '')) ok = false;
  if (ok === null || p.counted === false || p.kind === 'incomplete') return null;
  const code = ok ? null : String(p.err || (p.kind && p.kind !== 'ok' ? p.kind : '') || 'other');
  const item = p.problemId ?? p.item ?? p.puzzle ?? (p.level != null ? 'level:' + p.level : null) ?? p.content ?? null;
  const step = p.stepKey ?? p.step ?? (p.stepIndex != null ? p.stepIndex : null);
  const detail = {};
  for (const k of ['placement', 'tiles', 'answer', 'expected', 'pick', 'content', 'question']) if (p[k] !== undefined) detail[k] = p[k];
  return {
    game: String(e.game || 'unknown'),
    player: e.player ?? null,
    item: item == null ? null : String(item),
    step: step == null ? null : String(step),
    ok,
    code,
    label: p.errLabel || null,
    at: e.created_at || (p.t ? new Date(p.t).toISOString() : null),
    detail: Object.keys(detail).length ? detail : null,
  };
}
const mylogRate = (n, d) => (d ? Math.round((n / d) * 1000) / 1000 : null);
// 作答清單 → 匯出物件。labels：{ 遊戲: { 代碼: 中文 } }，可省略
function mylogSummarize(attempts, opts) {
  const o = opts || {};
  const labels = o.labels || {};
  const byGame = new Map();
  for (const a of attempts) {
    if (!byGame.has(a.game)) byGame.set(a.game, []);
    byGame.get(a.game).push(a);
  }
  const all = [];
  const games = [...byGame.keys()].sort().map((game) => {
    const list = byGame.get(game).slice().sort((x, y) => String(x.at).localeCompare(String(y.at)));
    all.push(...list);
    const firsts = new Map();
    for (const a of list) { const k = a.item + '|' + a.step; if (!firsts.has(k)) firsts.set(k, a); }
    const mistakes = new Map();
    for (const a of list) {
      if (a.ok) continue;
      let m = mistakes.get(a.code);
      if (!m) { m = { code: a.code, label: a.label || (labels[game] && labels[game][a.code]) || null, count: 0, first: a.at, last: a.at, items: new Map() }; mistakes.set(a.code, m); }
      m.count++; m.last = a.at;
      if (!m.label && a.label) m.label = a.label;
      const ik = a.item + '|' + a.step;
      if (!m.items.has(ik)) m.items.set(ik, { item: a.item, step: a.step, count: 0, example: a.detail });
      m.items.get(ik).count++;
    }
    const steps = new Map();
    for (const a of firsts.values()) {
      const k = a.step == null ? '' : a.step;
      if (!steps.has(k)) steps.set(k, { step: a.step, items: 0, firstTryCorrect: 0 });
      const s = steps.get(k); s.items++; if (a.ok) s.firstTryCorrect++;
    }
    const f = [...firsts.values()];
    return {
      game,
      players: [...new Set(list.map((a) => a.player).filter(Boolean))].sort(),
      range: { from: list[0].at, to: list[list.length - 1].at },
      attempts: list.length,
      correct: list.filter((a) => a.ok).length,
      firstTry: { items: f.length, correct: f.filter((a) => a.ok).length, rate: mylogRate(f.filter((a) => a.ok).length, f.length) },
      mistakes: [...mistakes.values()]
        .sort((a, b) => b.count - a.count || a.code.localeCompare(b.code))
        .map((m) => ({ code: m.code, label: m.label, count: m.count, first: m.first, last: m.last,
          items: [...m.items.values()].sort((a, b) => b.count - a.count).slice(0, 20) })),
      steps: [...steps.values()]
        .sort((a, b) => String(a.step).localeCompare(String(b.step), 'en', { numeric: true }))
        .map((s) => ({ step: s.step, items: s.items, firstTryCorrect: s.firstTryCorrect, rate: mylogRate(s.firstTryCorrect, s.items) })),
    };
  });
  const ats = all.map((a) => a.at).filter(Boolean).sort();
  return {
    format: MYLOG_FORMAT,
    version: MYLOG_VERSION,
    source: o.source || 'my-log',
    exportedAt: (o.now || new Date()).toISOString(),
    player: o.player ?? null,
    range: { from: ats[0] || null, to: ats[ats.length - 1] || null },
    games,
  };
}
// 下載檔名用本地日期：我的誤解紀錄-2026-11-28.json
function mylogFileName(d) {
  const t = d || new Date();
  const z = (n) => String(n).padStart(2, '0');
  return '我的誤解紀錄-' + t.getFullYear() + '-' + z(t.getMonth() + 1) + '-' + z(t.getDate()) + '.json';
}
/* MYLOG-CORE END */
const attempts = [];
// 記一次作答；同時寫進這個網址來源的本機紀錄（mg-local-db-v1），和遊戲放在一起時 my-log.html 也看得到
function recordAttempt({ item, step = null, ok, err = null, detail = {} }) {
  const at = new Date().toISOString();
  const code = ok ? null : (err || 'other');
  const label = code && GAME.misconceptions?.[code] ? GAME.misconceptions[code] : null;
  attempts.push({ game: GAME.id, player: null, item: String(item), step: step == null ? null : String(step), ok, code, label, at, detail });
  try {
    const KEY = 'mg-local-db-v1';
    const db = JSON.parse(localStorage.getItem(KEY)) || { events: [], scores: [] };
    const payload = { item: String(item), step, ok, err: code, errLabel: label, ...detail, t: Date.now() };
    db.events = (db.events || []).concat({ id: Date.now() * 100 + (attempts.length % 100), created_at: at, game: GAME.id, room: null, player: null, kind: 'answer', payload }).slice(-3000);
    localStorage.setItem(KEY, JSON.stringify(db));
  } catch {}
}
function downloadLog() {
  const blob = new Blob([JSON.stringify(mylogSummarize(attempts, { source: 'minigame' }), null, 2)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = mylogFileName();
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
function init(typeName) {
  document.title = `${GAME.title}｜${typeName}`;
  $('#title').innerHTML = m(GAME.title);
  $('#intro').innerHTML = m(GAME.intro);
  $('#replay').addEventListener('click', () => { attempts.length = 0; start(); });
  $('#dl-log').addEventListener('click', downloadLog);
  start();
}

/* ---------- 記憶翻牌 ---------- */
let deck = [], open = [], done = new Set(), moves = 0, lock = false;
function start() {
  errTally.clear();
  deck = shuffle(GAME.pairs.flatMap((p, i) => [{ pair: i, text: p.a }, { pair: i, text: p.b }]));
  open = []; done = new Set(); moves = 0; lock = false;
  $('#cards').innerHTML = deck.map((c, i) => `<button type="button" class="mcard" data-i="${i}" aria-label="第 ${i + 1} 張牌"><span class="back">？</span><span class="face">${m(c.text)}</span></button>`).join('');
  $('#feedback').hidden = true;
  $('#result').hidden = true;
  $('#play').hidden = false;
  status();
}
function status() {
  $('#progress').innerHTML = `配對 <b>${done.size}</b> / ${GAME.pairs.length}`;
  $('#moves').innerHTML = `步數 <b>${moves}</b>`;
}
const cardEl = (i) => document.querySelector(`.mcard[data-i="${i}"]`);
function trapOf(x, y) {
  return (GAME.traps || []).find((t) => (t.a === x && t.b === y) || (t.a === y && t.b === x));
}
function finish() {
  const n = GAME.pairs.length;
  const score = Math.max(1, 10 - Math.max(0, moves - n));
  $('#move-note').textContent = `用了 ${moves} 步（最少 ${n} 步）。分數＝10 − 多走的步數，最低 1 分。`;
  showResult({ score, max: 10 });
}
$('#cards').addEventListener('click', (e) => {
  const btn = e.target.closest('.mcard');
  if (!btn || lock) return;
  const i = Number(btn.dataset.i);
  if (done.has(deck[i].pair) || open.includes(i)) return;
  open.push(i);
  btn.classList.add('open');
  btn.setAttribute('aria-label', `第 ${i + 1} 張牌：${btn.querySelector('.face').textContent}`);
  if (open.length < 2) return;
  moves++;
  const [a, b] = open;
  const fb = $('#feedback');
  if (deck[a].pair === deck[b].pair) {
    recordAttempt({ item: `pair${deck[a].pair + 1}`, ok: true, detail: { question: GAME.pairs[deck[a].pair].a, answer: deck[b].text, expected: GAME.pairs[deck[a].pair].b } });
    done.add(deck[a].pair);
    for (const k of [a, b]) { const el = cardEl(k); el.classList.remove('open'); el.classList.add('done'); el.disabled = true; }
    open = [];
    fb.className = 'feedback ok';
    fb.innerHTML = `相等：${m(deck[a].text)} ＝ ${m(deck[b].text)}`;
    status();
    if (done.size === GAME.pairs.length) setTimeout(finish, 600);
  } else {
    const trap = trapOf(deck[a].text, deck[b].text);
    if (trap) noteErr(trap.err);
    // 只有「很像但不相等」的陷阱組才算誤解；一般翻錯是記憶，不記
    if (trap) recordAttempt({ item: `trap${GAME.traps.indexOf(trap) + 1}`, ok: false, err: trap.err, detail: { question: deck[a].text, answer: deck[b].text } });
    fb.className = 'feedback bad';
    fb.innerHTML = trap
      ? `${trap.err ? `<span class="tag">${esc(errLabel(trap.err))}</span>` : ''}${m(trap.why || '')}`
      : '這兩張不相等，記住它們的位置。';
    lock = true;
    for (const k of [a, b]) cardEl(k).classList.add('miss');
    setTimeout(() => {
      for (const k of [a, b]) {
        const el = cardEl(k);
        el.classList.remove('open', 'miss');
        el.setAttribute('aria-label', `第 ${k + 1} 張牌`);
      }
      open = [];
      lock = false;
    }, 1100);
    status();
  }
  fb.hidden = false;
});
init('記憶翻牌');
</script>
</body>
</html>
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_MINIGAMES_MEMORY_HTML_FBA89E020E

# math-practice-kit/assets/minigames/odd.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/minigames/odd.html")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/minigames/odd.html" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_MINIGAMES_ODD_HTML_9F7A9C0811'
<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>哪一個不一樣？</title>
<!--
  單檔暖身小遊戲「哪一個不一樣？」：四張卡片，每一張都可以是答案，沒有標準答案。
  選一張之後，四張卡各自「為什麼不一樣」的理由會一起打開，讓孩子比較自己的想法和其他看法。
  CSS／JS 都在這個檔案裡，不連任何外部網址，可以直接雙擊開啟（file://）。
  改內容：只改下面「題目資料區」的 GAME 物件。每一輪剛好 4 張卡，每張都要寫一個真的成立的理由。
  數學記號：[frac:分子|分母]、[sqrt:被開方數]、[seg:AB]、x^2、x^{10}；ASCII 減號 - 會自動顯示成 −。不支援巢狀。
  想法參考 math-classroom-kit 的暖身活動（MIT, Health Classroom Kit / Math Classroom Kit contributors），程式與題目為重寫。
-->
<style>
:root {
  --bg: #f6f4ee; --panel: #ffffff; --ink: #1f2430; --muted: #6b7280; --line: #d9d4c7;
  --accent: #6b4fd8; --accent-soft: #ece8fb; --ok: #1f8a4c; --ok-soft: #e3f4ea;
  --bad: #c53030; --bad-soft: #fde8e8; --warn: #8a5a00; --warn-soft: #fdf3e1;
  --radius: 14px; --font: "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", system-ui, sans-serif;
  color-scheme: light dark;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #15171c; --panel: #1f232b; --ink: #eef0f4; --muted: #9aa3b2; --line: #343a46;
    --accent: #9d86ff; --accent-soft: #2a2546; --ok: #4ccb84; --ok-soft: #173326;
    --bad: #ff7b7b; --bad-soft: #3a2224; --warn: #f0b85a; --warn-soft: #3a2e17;
  }
}
* { box-sizing: border-box; }
html, body { margin: 0; background: var(--bg); color: var(--ink); font-family: var(--font); font-size: 18px; line-height: 1.55; }
body { min-height: 100dvh; padding: 16px; -webkit-tap-highlight-color: transparent; }
.card { max-width: 560px; margin: 0 auto; background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 20px 16px; box-shadow: 0 2px 10px rgba(0,0,0,.08); }
h1 { font-size: 22px; margin: 0 0 4px; }
h2 { font-size: 20px; margin: 0 0 8px; }
.intro { margin: 0 0 12px; color: var(--muted); font-size: 16px; }
.bar { display: flex; justify-content: space-between; gap: 8px; font-size: 15px; color: var(--muted); margin-bottom: 12px; }
.bar b { color: var(--ink); }
button { font: inherit; min-height: 48px; min-width: 48px; padding: 10px 16px; border-radius: 12px; border: 2px solid var(--line); background: var(--panel); color: var(--ink); cursor: pointer; touch-action: manipulation; }
button.primary { background: var(--accent); border-color: var(--accent); color: #fff; font-weight: 700; }
button:disabled { cursor: default; }
button:focus-visible { outline: 3px solid var(--accent); outline-offset: 2px; }
.question { font-size: 20px; font-weight: 600; margin: 8px 0 14px; }
.feedback { margin-top: 12px; padding: 10px 14px; border-radius: 12px; font-size: 17px; }
.feedback.ok { background: var(--ok-soft); color: var(--ok); }
.feedback.bad { background: var(--bad-soft); color: var(--bad); }
.tag { display: inline-block; font-size: 13px; padding: 1px 8px; border-radius: 999px; background: var(--panel); margin-right: 6px; }
.next { width: 100%; margin-top: 12px; }
.result .big { font-size: 34px; font-weight: 800; margin: 4px 0; }
.muted { color: var(--muted); font-size: 15px; }
.errs { margin: 12px 0; padding: 10px 14px; border-radius: 12px; background: var(--warn-soft); color: var(--warn); font-size: 16px; }
.errs ul { margin: 4px 0 0; padding-left: 20px; }
.review { padding-left: 22px; font-size: 16px; }
.review li { margin-bottom: 8px; }
[hidden] { display: none !important; }
.frac { display: inline-flex; flex-direction: column; align-items: center; vertical-align: middle; margin: 0 .12em; line-height: 1.1; font-size: .92em; }
.frac > span:first-child { border-bottom: 2px solid currentColor; padding: 0 .2em; }
.sqrt { white-space: nowrap; }
.sqrt > span { display: inline-block; line-height: 1.2; border-top: .08em solid currentColor; padding: .04em .12em 0; margin-left: -.06em; }
.overline { text-decoration: overline; }
sup { font-size: .65em; line-height: 0; }
@media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
/* 哪一個不一樣專用 */
.cards4 { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.ocard { min-height: 96px; font-size: 22px; display: grid; place-items: center; gap: 6px; text-align: center; padding: 10px; }
.ocard .why { display: none; font-size: 15px; line-height: 1.4; color: var(--muted); font-weight: 400; }
.revealed .ocard .why { display: block; }
.revealed .ocard { cursor: default; }
.ocard.mine { border-color: var(--accent); background: var(--accent-soft); }
.ocard .mine-tag { display: none; font-size: 13px; color: var(--accent); font-weight: 700; }
.ocard.mine .mine-tag { display: inline; }
.reason { width: 100%; margin-bottom: 12px; min-height: 48px; font: inherit; font-size: 17px; padding: 8px 12px; border-radius: 12px; border: 2px solid var(--line); background: var(--panel); color: var(--ink); }
</style>
</head>
<body>
<main class="card">
  <h1 id="title"></h1>
  <p class="intro" id="intro"></p>
  <section id="play">
    <div class="bar"><span id="progress"></span><span>沒有標準答案</span></div>
    <div class="question" id="prompt"></div>
    <input class="reason" id="reason" maxlength="60" placeholder="先想好理由再選（可以不寫）" aria-label="你的理由">
    <div class="cards4" id="cards"></div>
    <div class="feedback ok" id="feedback" role="status" hidden></div>
    <button type="button" class="primary next" id="next" hidden>下一輪</button>
  </section>
  <section id="result" class="result" hidden>
    <h2>暖身完成！</h2>
    <p class="big" id="final"></p>
    <p class="muted" id="best"></p>
    <div class="errs" id="errs" hidden></div>
    <ol class="review" id="review" hidden></ol>
    <button type="button" class="primary next" id="replay">再玩一次</button>
    <button type="button" class="next" id="dl-log">下載本次誤解紀錄（JSON）</button>
  </section>
</main>

<script>
/* ==================== 題目資料區：複製檔案後只改這一段 ==================== */
const GAME = {
  id: 'minigame-odd',            // 這台裝置記紀錄用的代碼；每個遊戲檔要不同（小寫英數與連字號）
  title: '暖身：哪一個不一樣？',
  intro: '選一張和其他三張不一樣的卡片，先想好理由。每一張都可能是答案！',
  misconceptions: {},            // 這一型沒有對錯，通常不用寫
  rounds: [
    {
      prompt: '這四個數，哪一個不一樣？',
      cards: [
        { text: '9', why: '唯一的一位數' },
        { text: '16', why: '唯一的偶數' },
        { text: '25', why: '唯一是 5 的倍數' },
        { text: '43', why: '唯一的質數，也是唯一不是完全平方數' },
      ],
    },
    {
      prompt: '這四個點，哪一個不一樣？',
      cards: [
        { text: '(2, 3)', why: '其他三點都是它變出來的：對 y 軸、對 x 軸對稱，或 x、y 對調' },
        { text: '(-2, 3)', why: '唯一在第二象限' },
        { text: '(3, 2)', why: '唯一 x 坐標比 y 坐標大' },
        { text: '(2, -3)', why: '唯一在第四象限' },
      ],
    },
    {
      prompt: '這四個式子，哪一個不一樣？',
      cards: [
        { text: 'x + x', why: '唯一用加法寫的' },
        { text: '2x', why: '唯一是最簡寫法、沒有運算符號' },
        { text: 'x^2', why: '唯一和其他三張不相等（x · x，不是 x + x）' },
        { text: 'x × 2', why: '唯一把係數寫在後面' },
      ],
    },
  ],
};
/* ==================== 題目資料區結束 ==================== */
</script>

<script>
/* ---------- 共用小工具（八型小遊戲都一樣） ---------- */
const $ = (s) => document.querySelector(s);
const ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ESC[c]);
const TOKEN = /\[(frac|sqrt|seg):([^\]]*)\]/g;
const SUP = /\^(?:\{([^}]*)\}|(−?\d+|[a-zA-Z]))/g;
const inline = (s) => esc(s).replace(/-/g, '−').replace(SUP, (_, a, b) => `<sup>${a ?? b}</sup>`);
// 數學記號轉成 HTML（只用在題目、選項、回饋這些數學文字上）
function m(text) {
  const s = String(text ?? '');
  let out = '', last = 0;
  for (const k of s.matchAll(TOKEN)) {
    out += inline(s.slice(last, k.index));
    if (k[1] === 'frac') { const [n, d = ''] = k[2].split('|'); out += `<span class="frac"><span>${inline(n)}</span><span>${inline(d)}</span></span>`; }
    else if (k[1] === 'sqrt') out += `<span class="sqrt">√<span>${inline(k[2])}</span></span>`;
    else out += `<span class="overline">${inline(k[2])}</span>`;
    last = k.index + k[0].length;
  }
  return out + inline(s.slice(last));
}
function shuffle(arr) {
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}
// localStorage 在私密瀏覽或某些 file:// 環境會丟錯，一律包 try/catch
const store = {
  get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} },
};
const errTally = new Map();
const noteErr = (code) => { if (code) errTally.set(code, (errTally.get(code) || 0) + 1); };
const errLabel = (code) => GAME.misconceptions?.[code] || code;
function showResult({ score, max, review = [] }) {
  const key = `minigame:${GAME.id}:best`;
  const best = Math.max(score, Number(store.get(key)) || 0);
  store.set(key, best);
  $('#final').textContent = `${score} / ${max}`;
  $('#best').textContent = `這台裝置的最佳成績：${best} / ${max}`;
  const errs = [...errTally.entries()].sort((a, b) => b[1] - a[1]);
  $('#errs').hidden = !errs.length;
  $('#errs').innerHTML = errs.length ? `<b>這一輪最常卡住的地方</b><ul>${errs.map(([k, n]) => `<li>${esc(errLabel(k))}（${n} 次）</li>`).join('')}</ul>` : '';
  $('#review').hidden = !review.length;
  $('#review').innerHTML = review.map((r) => `<li>${r}</li>`).join('');
  $('#play').hidden = true;
  $('#result').hidden = false;
  $('#replay').focus();
}
// ---------- 誤解紀錄：核心和 shared/mylog.js 一字不差，匯出格式相同（見 references/mistake-log.md） ----------
/* MYLOG-CORE START */
const MYLOG_FORMAT = 'math-practice-kit/mistake-log';
const MYLOG_VERSION = 1;
// 一筆本機事件 → 一次作答；不是作答（加入、提示、移動卡片…）就回傳 null
function mylogAttempt(e) {
  const p = (e && e.payload) || {};
  let ok = null;
  if (typeof p.ok === 'boolean') ok = p.ok;
  else if (typeof p.correct === 'boolean') ok = p.correct;
  else if (/_ok$/.test(e.kind || '')) ok = true;
  else if (/_fail$/.test(e.kind || '')) ok = false;
  if (ok === null || p.counted === false || p.kind === 'incomplete') return null;
  const code = ok ? null : String(p.err || (p.kind && p.kind !== 'ok' ? p.kind : '') || 'other');
  const item = p.problemId ?? p.item ?? p.puzzle ?? (p.level != null ? 'level:' + p.level : null) ?? p.content ?? null;
  const step = p.stepKey ?? p.step ?? (p.stepIndex != null ? p.stepIndex : null);
  const detail = {};
  for (const k of ['placement', 'tiles', 'answer', 'expected', 'pick', 'content', 'question']) if (p[k] !== undefined) detail[k] = p[k];
  return {
    game: String(e.game || 'unknown'),
    player: e.player ?? null,
    item: item == null ? null : String(item),
    step: step == null ? null : String(step),
    ok,
    code,
    label: p.errLabel || null,
    at: e.created_at || (p.t ? new Date(p.t).toISOString() : null),
    detail: Object.keys(detail).length ? detail : null,
  };
}
const mylogRate = (n, d) => (d ? Math.round((n / d) * 1000) / 1000 : null);
// 作答清單 → 匯出物件。labels：{ 遊戲: { 代碼: 中文 } }，可省略
function mylogSummarize(attempts, opts) {
  const o = opts || {};
  const labels = o.labels || {};
  const byGame = new Map();
  for (const a of attempts) {
    if (!byGame.has(a.game)) byGame.set(a.game, []);
    byGame.get(a.game).push(a);
  }
  const all = [];
  const games = [...byGame.keys()].sort().map((game) => {
    const list = byGame.get(game).slice().sort((x, y) => String(x.at).localeCompare(String(y.at)));
    all.push(...list);
    const firsts = new Map();
    for (const a of list) { const k = a.item + '|' + a.step; if (!firsts.has(k)) firsts.set(k, a); }
    const mistakes = new Map();
    for (const a of list) {
      if (a.ok) continue;
      let m = mistakes.get(a.code);
      if (!m) { m = { code: a.code, label: a.label || (labels[game] && labels[game][a.code]) || null, count: 0, first: a.at, last: a.at, items: new Map() }; mistakes.set(a.code, m); }
      m.count++; m.last = a.at;
      if (!m.label && a.label) m.label = a.label;
      const ik = a.item + '|' + a.step;
      if (!m.items.has(ik)) m.items.set(ik, { item: a.item, step: a.step, count: 0, example: a.detail });
      m.items.get(ik).count++;
    }
    const steps = new Map();
    for (const a of firsts.values()) {
      const k = a.step == null ? '' : a.step;
      if (!steps.has(k)) steps.set(k, { step: a.step, items: 0, firstTryCorrect: 0 });
      const s = steps.get(k); s.items++; if (a.ok) s.firstTryCorrect++;
    }
    const f = [...firsts.values()];
    return {
      game,
      players: [...new Set(list.map((a) => a.player).filter(Boolean))].sort(),
      range: { from: list[0].at, to: list[list.length - 1].at },
      attempts: list.length,
      correct: list.filter((a) => a.ok).length,
      firstTry: { items: f.length, correct: f.filter((a) => a.ok).length, rate: mylogRate(f.filter((a) => a.ok).length, f.length) },
      mistakes: [...mistakes.values()]
        .sort((a, b) => b.count - a.count || a.code.localeCompare(b.code))
        .map((m) => ({ code: m.code, label: m.label, count: m.count, first: m.first, last: m.last,
          items: [...m.items.values()].sort((a, b) => b.count - a.count).slice(0, 20) })),
      steps: [...steps.values()]
        .sort((a, b) => String(a.step).localeCompare(String(b.step), 'en', { numeric: true }))
        .map((s) => ({ step: s.step, items: s.items, firstTryCorrect: s.firstTryCorrect, rate: mylogRate(s.firstTryCorrect, s.items) })),
    };
  });
  const ats = all.map((a) => a.at).filter(Boolean).sort();
  return {
    format: MYLOG_FORMAT,
    version: MYLOG_VERSION,
    source: o.source || 'my-log',
    exportedAt: (o.now || new Date()).toISOString(),
    player: o.player ?? null,
    range: { from: ats[0] || null, to: ats[ats.length - 1] || null },
    games,
  };
}
// 下載檔名用本地日期：我的誤解紀錄-2026-11-28.json
function mylogFileName(d) {
  const t = d || new Date();
  const z = (n) => String(n).padStart(2, '0');
  return '我的誤解紀錄-' + t.getFullYear() + '-' + z(t.getMonth() + 1) + '-' + z(t.getDate()) + '.json';
}
/* MYLOG-CORE END */
const attempts = [];
// 記一次作答；同時寫進這個網址來源的本機紀錄（mg-local-db-v1），和遊戲放在一起時 my-log.html 也看得到
function recordAttempt({ item, step = null, ok, err = null, detail = {} }) {
  const at = new Date().toISOString();
  const code = ok ? null : (err || 'other');
  const label = code && GAME.misconceptions?.[code] ? GAME.misconceptions[code] : null;
  attempts.push({ game: GAME.id, player: null, item: String(item), step: step == null ? null : String(step), ok, code, label, at, detail });
  try {
    const KEY = 'mg-local-db-v1';
    const db = JSON.parse(localStorage.getItem(KEY)) || { events: [], scores: [] };
    const payload = { item: String(item), step, ok, err: code, errLabel: label, ...detail, t: Date.now() };
    db.events = (db.events || []).concat({ id: Date.now() * 100 + (attempts.length % 100), created_at: at, game: GAME.id, room: null, player: null, kind: 'answer', payload }).slice(-3000);
    localStorage.setItem(KEY, JSON.stringify(db));
  } catch {}
}
function downloadLog() {
  const blob = new Blob([JSON.stringify(mylogSummarize(attempts, { source: 'minigame' }), null, 2)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = mylogFileName();
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
function init(typeName) {
  document.title = `${GAME.title}｜${typeName}`;
  $('#title').innerHTML = m(GAME.title);
  $('#intro').innerHTML = m(GAME.intro);
  $('#replay').addEventListener('click', () => { attempts.length = 0; start(); });
  $('#dl-log').addEventListener('click', downloadLog);
  start();
}

/* ---------- 哪一個不一樣 ---------- */
let ri = 0, picks = [], revealed = false;
function start() {
  errTally.clear();
  ri = 0; picks = [];
  $('#result').hidden = true;
  $('#play').hidden = false;
  showRound();
}
function showRound() {
  const r = GAME.rounds[ri];
  revealed = false;
  $('#progress').innerHTML = `第 <b>${ri + 1}</b> / ${GAME.rounds.length} 輪`;
  $('#prompt').innerHTML = m(r.prompt);
  $('#cards').classList.remove('revealed');
  $('#cards').innerHTML = r.cards.map((c, i) => `<button type="button" class="ocard" data-i="${i}"><span class="mine-tag">你選的</span><span>${m(c.text)}</span><span class="why">${m(c.why)}</span></button>`).join('');
  $('#reason').value = '';
  $('#reason').disabled = false;
  $('#feedback').hidden = true;
  $('#next').hidden = true;
}
$('#cards').addEventListener('click', (e) => {
  const btn = e.target.closest('.ocard');
  if (!btn || revealed) return;
  revealed = true;
  const r = GAME.rounds[ri];
  const i = Number(btn.dataset.i);
  const reason = $('#reason').value.trim();
  btn.classList.add('mine');
  $('#cards').classList.add('revealed');
  $('#reason').disabled = true;
  recordAttempt({ item: `r${ri + 1}`, ok: true, detail: { question: r.prompt, pick: r.cards[i].text, answer: reason || null } });
  picks.push(`${m(r.prompt)}<br><span class="muted">你選 ${m(r.cards[i].text)}${reason ? `：${esc(reason)}` : ''}</span>`);
  const fb = $('#feedback');
  fb.innerHTML = `每一張都可以是答案。比比看：你的理由和卡片下面寫的一樣嗎？還有沒有別的理由？`;
  fb.hidden = false;
  const next = $('#next');
  next.textContent = ri + 1 < GAME.rounds.length ? '下一輪' : '看結果';
  next.hidden = false;
  next.focus();
});
$('#next').addEventListener('click', () => {
  ri++;
  if (ri < GAME.rounds.length) return showRound();
  showResult({ score: GAME.rounds.length, max: GAME.rounds.length, review: picks });
  $('#final').textContent = `完成 ${GAME.rounds.length} 輪`;
  $('#best').textContent = '這一型沒有標準答案，不計分。';
});
init('哪一個不一樣');
</script>
</body>
</html>
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_MINIGAMES_ODD_HTML_9F7A9C0811

# math-practice-kit/assets/minigames/order.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/minigames/order.html")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/minigames/order.html" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_MINIGAMES_ORDER_HTML_21CC756E4B'
<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>排序題小遊戲</title>
<!--
  單檔排序題小遊戲：CSS／JS 都在這個檔案裡，不連任何外部網址，可以直接雙擊開啟（file://），也可以放在任何靜態伺服器。
  操作：點一張、再點另一張就交換；也可以用 ▲ ▼ 移動。不用 HTML5 拖放（iPhone／iPad 觸控不支援）。
  改內容：只改下面「題目資料區」的 GAME 物件。items 依「正確順序」寫；畫面會自動打亂。
  rules 寫常見的順序錯誤：學生把 after 排在 before 前面時，顯示 why 並記一次 err。
  數學記號：[frac:分子|分母]、[sqrt:被開方數]、[seg:AB]、x^2、x^{10}；ASCII 減號 - 會自動顯示成 −。不支援巢狀。
  題型概念參考 teaching-minigames（MIT, mathruffian-dot），程式為重寫。
-->
<style>
:root {
  --bg: #f6f4ee; --panel: #ffffff; --ink: #1f2430; --muted: #6b7280; --line: #d9d4c7;
  --accent: #6b4fd8; --accent-soft: #ece8fb; --ok: #1f8a4c; --ok-soft: #e3f4ea;
  --bad: #c53030; --bad-soft: #fde8e8; --warn: #8a5a00; --warn-soft: #fdf3e1;
  --radius: 14px; --font: "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", system-ui, sans-serif;
  color-scheme: light dark;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #15171c; --panel: #1f232b; --ink: #eef0f4; --muted: #9aa3b2; --line: #343a46;
    --accent: #9d86ff; --accent-soft: #2a2546; --ok: #4ccb84; --ok-soft: #173326;
    --bad: #ff7b7b; --bad-soft: #3a2224; --warn: #f0b85a; --warn-soft: #3a2e17;
  }
}
* { box-sizing: border-box; }
html, body { margin: 0; background: var(--bg); color: var(--ink); font-family: var(--font); font-size: 18px; line-height: 1.55; }
body { min-height: 100dvh; padding: 16px; -webkit-tap-highlight-color: transparent; }
.card { max-width: 560px; margin: 0 auto; background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 20px 16px; box-shadow: 0 2px 10px rgba(0,0,0,.08); }
h1 { font-size: 22px; margin: 0 0 4px; }
h2 { font-size: 20px; margin: 0 0 8px; }
.intro { margin: 0 0 12px; color: var(--muted); font-size: 16px; }
.bar { display: flex; justify-content: space-between; gap: 8px; font-size: 15px; color: var(--muted); margin-bottom: 12px; }
.bar b { color: var(--ink); }
button { font: inherit; min-height: 48px; min-width: 48px; padding: 10px 16px; border-radius: 12px; border: 2px solid var(--line); background: var(--panel); color: var(--ink); cursor: pointer; touch-action: manipulation; }
button.primary { background: var(--accent); border-color: var(--accent); color: #fff; font-weight: 700; }
button:disabled { cursor: default; }
button:focus-visible { outline: 3px solid var(--accent); outline-offset: 2px; }
.question { font-size: 20px; font-weight: 600; margin: 8px 0 14px; }
.feedback { margin-top: 12px; padding: 10px 14px; border-radius: 12px; font-size: 17px; }
.feedback.ok { background: var(--ok-soft); color: var(--ok); }
.feedback.bad { background: var(--bad-soft); color: var(--bad); }
.tag { display: inline-block; font-size: 13px; padding: 1px 8px; border-radius: 999px; background: var(--panel); margin-right: 6px; }
.next { width: 100%; margin-top: 12px; }
.result .big { font-size: 34px; font-weight: 800; margin: 4px 0; }
.muted { color: var(--muted); font-size: 15px; }
.errs { margin: 12px 0; padding: 10px 14px; border-radius: 12px; background: var(--warn-soft); color: var(--warn); font-size: 16px; }
.errs ul { margin: 4px 0 0; padding-left: 20px; }
.review { padding-left: 22px; font-size: 16px; }
.review li { margin-bottom: 8px; }
[hidden] { display: none !important; }
.frac { display: inline-flex; flex-direction: column; align-items: center; vertical-align: middle; margin: 0 .12em; line-height: 1.1; font-size: .92em; }
.frac > span:first-child { border-bottom: 2px solid currentColor; padding: 0 .2em; }
.sqrt { white-space: nowrap; }
.sqrt > span { display: inline-block; line-height: 1.2; border-top: .08em solid currentColor; padding: .04em .12em 0; margin-left: -.06em; }
.overline { text-decoration: overline; }
sup { font-size: .65em; line-height: 0; }
@media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
/* 排序題專用 */
.steps { list-style: none; margin: 0; padding: 0; display: grid; gap: 8px; }
.steps li { display: flex; gap: 6px; align-items: stretch; }
.steps .no { flex: none; width: 32px; display: grid; place-items: center; font-size: 15px; color: var(--muted); }
.steps .item { flex: 1; text-align: left; font-size: 19px; }
.steps .item.sel { border-color: var(--accent); background: var(--accent-soft); }
.steps li.ok .item { border-color: var(--ok); background: var(--ok-soft); color: var(--ok); }
.steps li.bad .item { border-color: var(--bad); background: var(--bad-soft); color: var(--bad); }
.steps .mv { flex: none; padding: 6px; min-width: 48px; font-size: 16px; }
.check { width: 100%; margin-top: 12px; }
</style>
</head>
<body>
<main class="card">
  <h1 id="title"></h1>
  <p class="intro" id="intro"></p>
  <section id="play">
    <div class="bar"><span id="progress"></span><span id="score"></span></div>
    <div class="question" id="prompt"></div>
    <ol class="steps" id="steps"></ol>
    <button type="button" class="primary check" id="check">檢查順序</button>
    <div class="feedback" id="feedback" role="status" hidden></div>
    <button type="button" class="primary next" id="next" hidden>下一組</button>
  </section>
  <section id="result" class="result" hidden>
    <h2>完成！</h2>
    <p class="big" id="final"></p>
    <p class="muted" id="best"></p>
    <p class="muted">每組 3 分：第一次檢查就全對 3 分、第二次 2 分，之後 1 分。</p>
    <div class="errs" id="errs" hidden></div>
    <ol class="review" id="review" hidden></ol>
    <button type="button" class="primary next" id="replay">再玩一次</button>
    <button type="button" class="next" id="dl-log">下載本次誤解紀錄（JSON）</button>
  </section>
</main>

<script>
/* ==================== 題目資料區：複製檔案後只改這一段 ==================== */
const GAME = {
  id: 'minigame-order',          // 這台裝置記最佳成績用的代碼；每個遊戲檔要不同（小寫英數與連字號）
  title: '重點 5：解題步驟的順序',
  intro: '把步驟排成正確的先後順序，再按「檢查順序」。',
  misconceptions: {
    expand_first: '還沒去括號就移項',
    power_first: '沒有先算次方',
    multiply_before_add: '沒有先乘除後加減',
  },
  sets: [
    {
      prompt: '解 2(x - 3) = 10',
      items: ['2x - 6 = 10', '2x = 10 + 6', '2x = 16', 'x = 8'],
      rules: [
        { before: '2x - 6 = 10', after: '2x = 10 + 6', err: 'expand_first', why: '先去括號得到 2x - 6，才能把 -6 移到右邊。' },
      ],
      explain: '去括號 → 移項 → 合併 → 係數化為 1。',
    },
    {
      prompt: '計算 3 + 4 × 2^2',
      items: ['2^2 = 4', '4 × 4 = 16', '3 + 16 = 19'],
      rules: [
        { before: '2^2 = 4', after: '4 × 4 = 16', err: 'power_first', why: '先算次方 2^2，再算乘法。' },
        { before: '4 × 4 = 16', after: '3 + 16 = 19', err: 'multiply_before_add', why: '先乘除後加減：加 3 要放最後。' },
      ],
      explain: '次方 → 乘除 → 加減。',
    },
  ],
};
/* ==================== 題目資料區結束 ==================== */
</script>

<script>
/* ---------- 共用小工具（八型小遊戲都一樣） ---------- */
const $ = (s) => document.querySelector(s);
const ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ESC[c]);
const TOKEN = /\[(frac|sqrt|seg):([^\]]*)\]/g;
const SUP = /\^(?:\{([^}]*)\}|(−?\d+|[a-zA-Z]))/g;
const inline = (s) => esc(s).replace(/-/g, '−').replace(SUP, (_, a, b) => `<sup>${a ?? b}</sup>`);
// 數學記號轉成 HTML（只用在題目、選項、回饋這些數學文字上）
function m(text) {
  const s = String(text ?? '');
  let out = '', last = 0;
  for (const k of s.matchAll(TOKEN)) {
    out += inline(s.slice(last, k.index));
    if (k[1] === 'frac') { const [n, d = ''] = k[2].split('|'); out += `<span class="frac"><span>${inline(n)}</span><span>${inline(d)}</span></span>`; }
    else if (k[1] === 'sqrt') out += `<span class="sqrt">√<span>${inline(k[2])}</span></span>`;
    else out += `<span class="overline">${inline(k[2])}</span>`;
    last = k.index + k[0].length;
  }
  return out + inline(s.slice(last));
}
function shuffle(arr) {
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}
// localStorage 在私密瀏覽或某些 file:// 環境會丟錯，一律包 try/catch
const store = {
  get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} },
};
const errTally = new Map();
const noteErr = (code) => { if (code) errTally.set(code, (errTally.get(code) || 0) + 1); };
const errLabel = (code) => GAME.misconceptions?.[code] || code;
function showResult({ score, max, review = [] }) {
  const key = `minigame:${GAME.id}:best`;
  const best = Math.max(score, Number(store.get(key)) || 0);
  store.set(key, best);
  $('#final').textContent = `${score} / ${max}`;
  $('#best').textContent = `這台裝置的最佳成績：${best} / ${max}`;
  const errs = [...errTally.entries()].sort((a, b) => b[1] - a[1]);
  $('#errs').hidden = !errs.length;
  $('#errs').innerHTML = errs.length ? `<b>這一輪最常卡住的地方</b><ul>${errs.map(([k, n]) => `<li>${esc(errLabel(k))}（${n} 次）</li>`).join('')}</ul>` : '';
  $('#review').hidden = !review.length;
  $('#review').innerHTML = review.map((r) => `<li>${r}</li>`).join('');
  $('#play').hidden = true;
  $('#result').hidden = false;
  $('#replay').focus();
}
// ---------- 誤解紀錄：核心和 shared/mylog.js 一字不差，匯出格式相同（見 references/mistake-log.md） ----------
/* MYLOG-CORE START */
const MYLOG_FORMAT = 'math-practice-kit/mistake-log';
const MYLOG_VERSION = 1;
// 一筆本機事件 → 一次作答；不是作答（加入、提示、移動卡片…）就回傳 null
function mylogAttempt(e) {
  const p = (e && e.payload) || {};
  let ok = null;
  if (typeof p.ok === 'boolean') ok = p.ok;
  else if (typeof p.correct === 'boolean') ok = p.correct;
  else if (/_ok$/.test(e.kind || '')) ok = true;
  else if (/_fail$/.test(e.kind || '')) ok = false;
  if (ok === null || p.counted === false || p.kind === 'incomplete') return null;
  const code = ok ? null : String(p.err || (p.kind && p.kind !== 'ok' ? p.kind : '') || 'other');
  const item = p.problemId ?? p.item ?? p.puzzle ?? (p.level != null ? 'level:' + p.level : null) ?? p.content ?? null;
  const step = p.stepKey ?? p.step ?? (p.stepIndex != null ? p.stepIndex : null);
  const detail = {};
  for (const k of ['placement', 'tiles', 'answer', 'expected', 'pick', 'content', 'question']) if (p[k] !== undefined) detail[k] = p[k];
  return {
    game: String(e.game || 'unknown'),
    player: e.player ?? null,
    item: item == null ? null : String(item),
    step: step == null ? null : String(step),
    ok,
    code,
    label: p.errLabel || null,
    at: e.created_at || (p.t ? new Date(p.t).toISOString() : null),
    detail: Object.keys(detail).length ? detail : null,
  };
}
const mylogRate = (n, d) => (d ? Math.round((n / d) * 1000) / 1000 : null);
// 作答清單 → 匯出物件。labels：{ 遊戲: { 代碼: 中文 } }，可省略
function mylogSummarize(attempts, opts) {
  const o = opts || {};
  const labels = o.labels || {};
  const byGame = new Map();
  for (const a of attempts) {
    if (!byGame.has(a.game)) byGame.set(a.game, []);
    byGame.get(a.game).push(a);
  }
  const all = [];
  const games = [...byGame.keys()].sort().map((game) => {
    const list = byGame.get(game).slice().sort((x, y) => String(x.at).localeCompare(String(y.at)));
    all.push(...list);
    const firsts = new Map();
    for (const a of list) { const k = a.item + '|' + a.step; if (!firsts.has(k)) firsts.set(k, a); }
    const mistakes = new Map();
    for (const a of list) {
      if (a.ok) continue;
      let m = mistakes.get(a.code);
      if (!m) { m = { code: a.code, label: a.label || (labels[game] && labels[game][a.code]) || null, count: 0, first: a.at, last: a.at, items: new Map() }; mistakes.set(a.code, m); }
      m.count++; m.last = a.at;
      if (!m.label && a.label) m.label = a.label;
      const ik = a.item + '|' + a.step;
      if (!m.items.has(ik)) m.items.set(ik, { item: a.item, step: a.step, count: 0, example: a.detail });
      m.items.get(ik).count++;
    }
    const steps = new Map();
    for (const a of firsts.values()) {
      const k = a.step == null ? '' : a.step;
      if (!steps.has(k)) steps.set(k, { step: a.step, items: 0, firstTryCorrect: 0 });
      const s = steps.get(k); s.items++; if (a.ok) s.firstTryCorrect++;
    }
    const f = [...firsts.values()];
    return {
      game,
      players: [...new Set(list.map((a) => a.player).filter(Boolean))].sort(),
      range: { from: list[0].at, to: list[list.length - 1].at },
      attempts: list.length,
      correct: list.filter((a) => a.ok).length,
      firstTry: { items: f.length, correct: f.filter((a) => a.ok).length, rate: mylogRate(f.filter((a) => a.ok).length, f.length) },
      mistakes: [...mistakes.values()]
        .sort((a, b) => b.count - a.count || a.code.localeCompare(b.code))
        .map((m) => ({ code: m.code, label: m.label, count: m.count, first: m.first, last: m.last,
          items: [...m.items.values()].sort((a, b) => b.count - a.count).slice(0, 20) })),
      steps: [...steps.values()]
        .sort((a, b) => String(a.step).localeCompare(String(b.step), 'en', { numeric: true }))
        .map((s) => ({ step: s.step, items: s.items, firstTryCorrect: s.firstTryCorrect, rate: mylogRate(s.firstTryCorrect, s.items) })),
    };
  });
  const ats = all.map((a) => a.at).filter(Boolean).sort();
  return {
    format: MYLOG_FORMAT,
    version: MYLOG_VERSION,
    source: o.source || 'my-log',
    exportedAt: (o.now || new Date()).toISOString(),
    player: o.player ?? null,
    range: { from: ats[0] || null, to: ats[ats.length - 1] || null },
    games,
  };
}
// 下載檔名用本地日期：我的誤解紀錄-2026-11-28.json
function mylogFileName(d) {
  const t = d || new Date();
  const z = (n) => String(n).padStart(2, '0');
  return '我的誤解紀錄-' + t.getFullYear() + '-' + z(t.getMonth() + 1) + '-' + z(t.getDate()) + '.json';
}
/* MYLOG-CORE END */
const attempts = [];
// 記一次作答；同時寫進這個網址來源的本機紀錄（mg-local-db-v1），和遊戲放在一起時 my-log.html 也看得到
function recordAttempt({ item, step = null, ok, err = null, detail = {} }) {
  const at = new Date().toISOString();
  const code = ok ? null : (err || 'other');
  const label = code && GAME.misconceptions?.[code] ? GAME.misconceptions[code] : null;
  attempts.push({ game: GAME.id, player: null, item: String(item), step: step == null ? null : String(step), ok, code, label, at, detail });
  try {
    const KEY = 'mg-local-db-v1';
    const db = JSON.parse(localStorage.getItem(KEY)) || { events: [], scores: [] };
    const payload = { item: String(item), step, ok, err: code, errLabel: label, ...detail, t: Date.now() };
    db.events = (db.events || []).concat({ id: Date.now() * 100 + (attempts.length % 100), created_at: at, game: GAME.id, room: null, player: null, kind: 'answer', payload }).slice(-3000);
    localStorage.setItem(KEY, JSON.stringify(db));
  } catch {}
}
function downloadLog() {
  const blob = new Blob([JSON.stringify(mylogSummarize(attempts, { source: 'minigame' }), null, 2)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = mylogFileName();
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
function init(typeName) {
  document.title = `${GAME.title}｜${typeName}`;
  $('#title').innerHTML = m(GAME.title);
  $('#intro').innerHTML = m(GAME.intro);
  $('#replay').addEventListener('click', () => { attempts.length = 0; start(); });
  $('#dl-log').addEventListener('click', downloadLog);
  start();
}

/* ---------- 排序題 ---------- */
let sets = [], si = 0, score = 0, review = [], order = [], sel = null, tries = 0, solved = false;
function start() {
  errTally.clear();
  sets = [...GAME.sets];
  si = 0; score = 0; review = [];
  $('#result').hidden = true;
  $('#play').hidden = false;
  showSet();
}
function showSet() {
  const set = sets[si];
  const n = set.items.length;
  order = shuffle([...Array(n).keys()]);
  // 打亂後剛好是正確順序就再打亂（2 項以上才可能）
  for (let k = 0; n > 1 && k < 20 && order.every((v, i) => v === i); k++) order = shuffle(order);
  sel = null; tries = 0; solved = false;
  $('#progress').innerHTML = `第 <b>${si + 1}</b> / ${sets.length} 組`;
  $('#score').innerHTML = `得分 <b>${score}</b>`;
  $('#prompt').innerHTML = m(set.prompt);
  $('#check').hidden = false;
  $('#feedback').hidden = true;
  $('#next').hidden = true;
  renderSteps();
}
function renderSteps(marks = null) {
  const set = sets[si];
  $('#steps').innerHTML = order.map((v, pos) => `
    <li class="${marks ? (marks[pos] ? 'ok' : 'bad') : ''}">
      <span class="no">${pos + 1}</span>
      <button type="button" class="item ${sel === pos ? 'sel' : ''}" data-pos="${pos}" ${solved ? 'disabled' : ''}>${m(set.items[v])}</button>
      <button type="button" class="mv" data-up="${pos}" aria-label="往上移" ${solved || pos === 0 ? 'disabled' : ''}>▲</button>
      <button type="button" class="mv" data-down="${pos}" aria-label="往下移" ${solved || pos === order.length - 1 ? 'disabled' : ''}>▼</button>
    </li>`).join('');
}
function swap(a, b) { [order[a], order[b]] = [order[b], order[a]]; }
$('#steps').addEventListener('click', (e) => {
  if (solved) return;
  const t = e.target.closest('button');
  if (!t || t.disabled) return;
  if (t.dataset.up) { swap(Number(t.dataset.up), Number(t.dataset.up) - 1); sel = null; }
  else if (t.dataset.down) { swap(Number(t.dataset.down), Number(t.dataset.down) + 1); sel = null; }
  else {
    const pos = Number(t.dataset.pos);
    if (sel === null) sel = pos;
    else { if (sel !== pos) swap(sel, pos); sel = null; }
  }
  $('#feedback').hidden = true;
  renderSteps();
});
$('#check').addEventListener('click', () => {
  if (solved) return;
  const set = sets[si];
  tries++;
  sel = null;
  const marks = order.map((v, pos) => v === pos);
  const posOf0 = (text) => order.findIndex((v) => set.items[v] === text);
  const rule0 = marks.every(Boolean) ? null : (set.rules || []).find((r) => posOf0(r.after) < posOf0(r.before));
  recordAttempt({ item: `set${GAME.sets.indexOf(set) + 1}`, ok: marks.every(Boolean), err: rule0?.err, detail: { question: set.prompt, answer: order.map((v) => set.items[v]), expected: set.items } });
  const fb = $('#feedback');
  if (marks.every(Boolean)) {
    solved = true;
    const got = Math.max(1, 4 - tries);
    score += got;
    renderSteps(marks);
    fb.className = 'feedback ok';
    fb.innerHTML = `順序正確！+${got} 分　${m(set.explain || '')}`;
    $('#check').hidden = true;
    const next = $('#next');
    next.textContent = si + 1 < sets.length ? '下一組' : '看結果';
    next.hidden = false;
    next.focus();
  } else {
    if (tries === 1) review.push(`${m(set.prompt)}<br><span class="muted">${set.items.map((x) => m(x)).join(' → ')}</span>`);
    const posOf = (text) => order.findIndex((v) => set.items[v] === text);
    const rule = (set.rules || []).find((r) => posOf(r.after) < posOf(r.before));
    if (rule) noteErr(rule.err);
    renderSteps(marks);
    fb.className = 'feedback bad';
    fb.innerHTML = rule
      ? `${rule.err ? `<span class="tag">${esc(errLabel(rule.err))}</span>` : ''}${m(rule.why || '')}`
      : '標紅的位置不對：想一想哪一步要先做，才能接下一步。';
  }
  fb.hidden = false;
  $('#score').innerHTML = `得分 <b>${score}</b>`;
});
$('#next').addEventListener('click', () => {
  si++;
  if (si < sets.length) showSet();
  else showResult({ score, max: sets.length * 3, review });
});
init('排序題');
</script>
</body>
</html>
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_MINIGAMES_ORDER_HTML_21CC756E4B

# math-practice-kit/assets/minigames/tf.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/assets/minigames/tf.html")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/assets/minigames/tf.html" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_MINIGAMES_TF_HTML_C04055582C'
<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>是非題小遊戲</title>
<!--
  單檔是非題小遊戲：CSS／JS 都在這個檔案裡，不連任何外部網址，可以直接雙擊開啟（file://），也可以放在任何靜態伺服器。
  改內容：只改下面「題目資料區」的 GAME 物件。錯的敘述最好就是一個常見誤解：寫上 err，學生判斷錯時會記一次。
  數學記號：[frac:分子|分母]、[sqrt:被開方數]、[seg:AB]、x^2、x^{10}；ASCII 減號 - 會自動顯示成 −。不支援巢狀。
  題型概念參考 teaching-minigames（MIT, mathruffian-dot），程式為重寫。
-->
<style>
:root {
  --bg: #f6f4ee; --panel: #ffffff; --ink: #1f2430; --muted: #6b7280; --line: #d9d4c7;
  --accent: #6b4fd8; --accent-soft: #ece8fb; --ok: #1f8a4c; --ok-soft: #e3f4ea;
  --bad: #c53030; --bad-soft: #fde8e8; --warn: #8a5a00; --warn-soft: #fdf3e1;
  --radius: 14px; --font: "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", system-ui, sans-serif;
  color-scheme: light dark;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #15171c; --panel: #1f232b; --ink: #eef0f4; --muted: #9aa3b2; --line: #343a46;
    --accent: #9d86ff; --accent-soft: #2a2546; --ok: #4ccb84; --ok-soft: #173326;
    --bad: #ff7b7b; --bad-soft: #3a2224; --warn: #f0b85a; --warn-soft: #3a2e17;
  }
}
* { box-sizing: border-box; }
html, body { margin: 0; background: var(--bg); color: var(--ink); font-family: var(--font); font-size: 18px; line-height: 1.55; }
body { min-height: 100dvh; padding: 16px; -webkit-tap-highlight-color: transparent; }
.card { max-width: 560px; margin: 0 auto; background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 20px 16px; box-shadow: 0 2px 10px rgba(0,0,0,.08); }
h1 { font-size: 22px; margin: 0 0 4px; }
h2 { font-size: 20px; margin: 0 0 8px; }
.intro { margin: 0 0 12px; color: var(--muted); font-size: 16px; }
.bar { display: flex; justify-content: space-between; gap: 8px; font-size: 15px; color: var(--muted); margin-bottom: 12px; }
.bar b { color: var(--ink); }
button { font: inherit; min-height: 48px; min-width: 48px; padding: 10px 16px; border-radius: 12px; border: 2px solid var(--line); background: var(--panel); color: var(--ink); cursor: pointer; touch-action: manipulation; }
button.primary { background: var(--accent); border-color: var(--accent); color: #fff; font-weight: 700; }
button:disabled { cursor: default; }
button:focus-visible { outline: 3px solid var(--accent); outline-offset: 2px; }
.question { font-size: 20px; font-weight: 600; margin: 8px 0 14px; }
.feedback { margin-top: 12px; padding: 10px 14px; border-radius: 12px; font-size: 17px; }
.feedback.ok { background: var(--ok-soft); color: var(--ok); }
.feedback.bad { background: var(--bad-soft); color: var(--bad); }
.tag { display: inline-block; font-size: 13px; padding: 1px 8px; border-radius: 999px; background: var(--panel); margin-right: 6px; }
.next { width: 100%; margin-top: 12px; }
.result .big { font-size: 34px; font-weight: 800; margin: 4px 0; }
.muted { color: var(--muted); font-size: 15px; }
.errs { margin: 12px 0; padding: 10px 14px; border-radius: 12px; background: var(--warn-soft); color: var(--warn); font-size: 16px; }
.errs ul { margin: 4px 0 0; padding-left: 20px; }
.review { padding-left: 22px; font-size: 16px; }
.review li { margin-bottom: 8px; }
[hidden] { display: none !important; }
.frac { display: inline-flex; flex-direction: column; align-items: center; vertical-align: middle; margin: 0 .12em; line-height: 1.1; font-size: .92em; }
.frac > span:first-child { border-bottom: 2px solid currentColor; padding: 0 .2em; }
.sqrt { white-space: nowrap; }
.sqrt > span { display: inline-block; line-height: 1.2; border-top: .08em solid currentColor; padding: .04em .12em 0; margin-left: -.06em; }
.overline { text-decoration: overline; }
sup { font-size: .65em; line-height: 0; }
@media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
/* 是非題專用 */
.statement { font-size: 22px; font-weight: 600; margin: 8px 0 16px; padding: 14px; border-radius: 12px; background: var(--bg); text-align: center; }
.tf { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.tf button { min-height: 64px; font-size: 22px; font-weight: 700; }
.tf button.correct { border-color: var(--ok); background: var(--ok-soft); color: var(--ok); }
.tf button.wrong { border-color: var(--bad); background: var(--bad-soft); color: var(--bad); }
</style>
</head>
<body>
<main class="card">
  <h1 id="title"></h1>
  <p class="intro" id="intro"></p>
  <section id="play">
    <div class="bar"><span id="progress"></span><span id="score"></span></div>
    <div class="statement" id="statement"></div>
    <div class="tf" id="tf">
      <button type="button" data-v="true">○ 對</button>
      <button type="button" data-v="false">✕ 錯</button>
    </div>
    <div class="feedback" id="feedback" role="status" hidden></div>
    <button type="button" class="primary next" id="next" hidden>下一題</button>
  </section>
  <section id="result" class="result" hidden>
    <h2>完成！</h2>
    <p class="big" id="final"></p>
    <p class="muted" id="best"></p>
    <div class="errs" id="errs" hidden></div>
    <ol class="review" id="review" hidden></ol>
    <button type="button" class="primary next" id="replay">再玩一次</button>
    <button type="button" class="next" id="dl-log">下載本次誤解紀錄（JSON）</button>
  </section>
</main>

<script>
/* ==================== 題目資料區：複製檔案後只改這一段 ==================== */
const GAME = {
  id: 'minigame-tf',             // 這台裝置記最佳成績用的代碼；每個遊戲檔要不同（小寫英數與連字號）
  title: '重點 4：平方與平方根的迷思',
  intro: '判斷每一句是對還是錯。',
  shuffleQuestions: true,
  misconceptions: {
    sqrt_plus_minus: '把 √ 當成正負兩個值',
    drop_middle_term: '完全平方少了中間項',
    power_precedence: '負號與次方的先後搞錯',
    square_negative: '以為平方可能是負數',
  },
  statements: [
    { text: '[sqrt:9] = ±3', answer: false, err: 'sqrt_plus_minus', explain: '[sqrt:9] 只代表正的平方根 3；「9 的平方根」才是 ±3。' },
    { text: '任何數的平方都不會是負數。', answer: true, err: 'square_negative', explain: '正數、負數、0 的平方都大於或等於 0。' },
    { text: '(a + b)^2 = a^2 + b^2', answer: false, err: 'drop_middle_term', explain: '少了中間項：(a + b)^2 = a^2 + 2ab + b^2。' },
    { text: '-3^2 = 9', answer: false, err: 'power_precedence', explain: '-3^2 是 -(3^2) = -9；(-3)^2 才是 9。' },
  ],
};
/* ==================== 題目資料區結束 ==================== */
</script>

<script>
/* ---------- 共用小工具（八型小遊戲都一樣） ---------- */
const $ = (s) => document.querySelector(s);
const ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ESC[c]);
const TOKEN = /\[(frac|sqrt|seg):([^\]]*)\]/g;
const SUP = /\^(?:\{([^}]*)\}|(−?\d+|[a-zA-Z]))/g;
const inline = (s) => esc(s).replace(/-/g, '−').replace(SUP, (_, a, b) => `<sup>${a ?? b}</sup>`);
// 數學記號轉成 HTML（只用在題目、選項、回饋這些數學文字上）
function m(text) {
  const s = String(text ?? '');
  let out = '', last = 0;
  for (const k of s.matchAll(TOKEN)) {
    out += inline(s.slice(last, k.index));
    if (k[1] === 'frac') { const [n, d = ''] = k[2].split('|'); out += `<span class="frac"><span>${inline(n)}</span><span>${inline(d)}</span></span>`; }
    else if (k[1] === 'sqrt') out += `<span class="sqrt">√<span>${inline(k[2])}</span></span>`;
    else out += `<span class="overline">${inline(k[2])}</span>`;
    last = k.index + k[0].length;
  }
  return out + inline(s.slice(last));
}
function shuffle(arr) {
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}
// localStorage 在私密瀏覽或某些 file:// 環境會丟錯，一律包 try/catch
const store = {
  get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} },
};
const errTally = new Map();
const noteErr = (code) => { if (code) errTally.set(code, (errTally.get(code) || 0) + 1); };
const errLabel = (code) => GAME.misconceptions?.[code] || code;
function showResult({ score, max, review = [] }) {
  const key = `minigame:${GAME.id}:best`;
  const best = Math.max(score, Number(store.get(key)) || 0);
  store.set(key, best);
  $('#final').textContent = `${score} / ${max}`;
  $('#best').textContent = `這台裝置的最佳成績：${best} / ${max}`;
  const errs = [...errTally.entries()].sort((a, b) => b[1] - a[1]);
  $('#errs').hidden = !errs.length;
  $('#errs').innerHTML = errs.length ? `<b>這一輪最常卡住的地方</b><ul>${errs.map(([k, n]) => `<li>${esc(errLabel(k))}（${n} 次）</li>`).join('')}</ul>` : '';
  $('#review').hidden = !review.length;
  $('#review').innerHTML = review.map((r) => `<li>${r}</li>`).join('');
  $('#play').hidden = true;
  $('#result').hidden = false;
  $('#replay').focus();
}
// ---------- 誤解紀錄：核心和 shared/mylog.js 一字不差，匯出格式相同（見 references/mistake-log.md） ----------
/* MYLOG-CORE START */
const MYLOG_FORMAT = 'math-practice-kit/mistake-log';
const MYLOG_VERSION = 1;
// 一筆本機事件 → 一次作答；不是作答（加入、提示、移動卡片…）就回傳 null
function mylogAttempt(e) {
  const p = (e && e.payload) || {};
  let ok = null;
  if (typeof p.ok === 'boolean') ok = p.ok;
  else if (typeof p.correct === 'boolean') ok = p.correct;
  else if (/_ok$/.test(e.kind || '')) ok = true;
  else if (/_fail$/.test(e.kind || '')) ok = false;
  if (ok === null || p.counted === false || p.kind === 'incomplete') return null;
  const code = ok ? null : String(p.err || (p.kind && p.kind !== 'ok' ? p.kind : '') || 'other');
  const item = p.problemId ?? p.item ?? p.puzzle ?? (p.level != null ? 'level:' + p.level : null) ?? p.content ?? null;
  const step = p.stepKey ?? p.step ?? (p.stepIndex != null ? p.stepIndex : null);
  const detail = {};
  for (const k of ['placement', 'tiles', 'answer', 'expected', 'pick', 'content', 'question']) if (p[k] !== undefined) detail[k] = p[k];
  return {
    game: String(e.game || 'unknown'),
    player: e.player ?? null,
    item: item == null ? null : String(item),
    step: step == null ? null : String(step),
    ok,
    code,
    label: p.errLabel || null,
    at: e.created_at || (p.t ? new Date(p.t).toISOString() : null),
    detail: Object.keys(detail).length ? detail : null,
  };
}
const mylogRate = (n, d) => (d ? Math.round((n / d) * 1000) / 1000 : null);
// 作答清單 → 匯出物件。labels：{ 遊戲: { 代碼: 中文 } }，可省略
function mylogSummarize(attempts, opts) {
  const o = opts || {};
  const labels = o.labels || {};
  const byGame = new Map();
  for (const a of attempts) {
    if (!byGame.has(a.game)) byGame.set(a.game, []);
    byGame.get(a.game).push(a);
  }
  const all = [];
  const games = [...byGame.keys()].sort().map((game) => {
    const list = byGame.get(game).slice().sort((x, y) => String(x.at).localeCompare(String(y.at)));
    all.push(...list);
    const firsts = new Map();
    for (const a of list) { const k = a.item + '|' + a.step; if (!firsts.has(k)) firsts.set(k, a); }
    const mistakes = new Map();
    for (const a of list) {
      if (a.ok) continue;
      let m = mistakes.get(a.code);
      if (!m) { m = { code: a.code, label: a.label || (labels[game] && labels[game][a.code]) || null, count: 0, first: a.at, last: a.at, items: new Map() }; mistakes.set(a.code, m); }
      m.count++; m.last = a.at;
      if (!m.label && a.label) m.label = a.label;
      const ik = a.item + '|' + a.step;
      if (!m.items.has(ik)) m.items.set(ik, { item: a.item, step: a.step, count: 0, example: a.detail });
      m.items.get(ik).count++;
    }
    const steps = new Map();
    for (const a of firsts.values()) {
      const k = a.step == null ? '' : a.step;
      if (!steps.has(k)) steps.set(k, { step: a.step, items: 0, firstTryCorrect: 0 });
      const s = steps.get(k); s.items++; if (a.ok) s.firstTryCorrect++;
    }
    const f = [...firsts.values()];
    return {
      game,
      players: [...new Set(list.map((a) => a.player).filter(Boolean))].sort(),
      range: { from: list[0].at, to: list[list.length - 1].at },
      attempts: list.length,
      correct: list.filter((a) => a.ok).length,
      firstTry: { items: f.length, correct: f.filter((a) => a.ok).length, rate: mylogRate(f.filter((a) => a.ok).length, f.length) },
      mistakes: [...mistakes.values()]
        .sort((a, b) => b.count - a.count || a.code.localeCompare(b.code))
        .map((m) => ({ code: m.code, label: m.label, count: m.count, first: m.first, last: m.last,
          items: [...m.items.values()].sort((a, b) => b.count - a.count).slice(0, 20) })),
      steps: [...steps.values()]
        .sort((a, b) => String(a.step).localeCompare(String(b.step), 'en', { numeric: true }))
        .map((s) => ({ step: s.step, items: s.items, firstTryCorrect: s.firstTryCorrect, rate: mylogRate(s.firstTryCorrect, s.items) })),
    };
  });
  const ats = all.map((a) => a.at).filter(Boolean).sort();
  return {
    format: MYLOG_FORMAT,
    version: MYLOG_VERSION,
    source: o.source || 'my-log',
    exportedAt: (o.now || new Date()).toISOString(),
    player: o.player ?? null,
    range: { from: ats[0] || null, to: ats[ats.length - 1] || null },
    games,
  };
}
// 下載檔名用本地日期：我的誤解紀錄-2026-11-28.json
function mylogFileName(d) {
  const t = d || new Date();
  const z = (n) => String(n).padStart(2, '0');
  return '我的誤解紀錄-' + t.getFullYear() + '-' + z(t.getMonth() + 1) + '-' + z(t.getDate()) + '.json';
}
/* MYLOG-CORE END */
const attempts = [];
// 記一次作答；同時寫進這個網址來源的本機紀錄（mg-local-db-v1），和遊戲放在一起時 my-log.html 也看得到
function recordAttempt({ item, step = null, ok, err = null, detail = {} }) {
  const at = new Date().toISOString();
  const code = ok ? null : (err || 'other');
  const label = code && GAME.misconceptions?.[code] ? GAME.misconceptions[code] : null;
  attempts.push({ game: GAME.id, player: null, item: String(item), step: step == null ? null : String(step), ok, code, label, at, detail });
  try {
    const KEY = 'mg-local-db-v1';
    const db = JSON.parse(localStorage.getItem(KEY)) || { events: [], scores: [] };
    const payload = { item: String(item), step, ok, err: code, errLabel: label, ...detail, t: Date.now() };
    db.events = (db.events || []).concat({ id: Date.now() * 100 + (attempts.length % 100), created_at: at, game: GAME.id, room: null, player: null, kind: 'answer', payload }).slice(-3000);
    localStorage.setItem(KEY, JSON.stringify(db));
  } catch {}
}
function downloadLog() {
  const blob = new Blob([JSON.stringify(mylogSummarize(attempts, { source: 'minigame' }), null, 2)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = mylogFileName();
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
function init(typeName) {
  document.title = `${GAME.title}｜${typeName}`;
  $('#title').innerHTML = m(GAME.title);
  $('#intro').innerHTML = m(GAME.intro);
  $('#replay').addEventListener('click', () => { attempts.length = 0; start(); });
  $('#dl-log').addEventListener('click', downloadLog);
  start();
}

/* ---------- 是非題 ---------- */
let list = [], idx = 0, score = 0, review = [];
const yesNo = (v) => (v ? '對' : '錯');
function start() {
  errTally.clear();
  list = GAME.shuffleQuestions ? shuffle(GAME.statements) : [...GAME.statements];
  idx = 0; score = 0; review = [];
  $('#result').hidden = true;
  $('#play').hidden = false;
  showStatement();
}
function showStatement() {
  const s = list[idx];
  $('#progress').innerHTML = `第 <b>${idx + 1}</b> / ${list.length} 題`;
  $('#score').innerHTML = `得分 <b>${score}</b>`;
  $('#statement').innerHTML = m(s.text);
  document.querySelectorAll('#tf button').forEach((b) => { b.disabled = false; b.className = ''; });
  $('#feedback').hidden = true;
  $('#next').hidden = true;
}
$('#tf').addEventListener('click', (e) => {
  const btn = e.target.closest('button');
  if (!btn || btn.disabled) return;
  const s = list[idx];
  const said = btn.dataset.v === 'true';
  document.querySelectorAll('#tf button').forEach((b) => {
    b.disabled = true;
    if ((b.dataset.v === 'true') === s.answer) b.classList.add('correct');
  });
  recordAttempt({ item: `s${GAME.statements.indexOf(s) + 1}`, ok: said === s.answer, err: s.err, detail: { question: s.text, answer: yesNo(said), expected: yesNo(s.answer) } });
  const fb = $('#feedback');
  if (said === s.answer) {
    score++;
    fb.className = 'feedback ok';
    fb.innerHTML = `答對了！${m(s.explain || '')}`;
  } else {
    btn.classList.add('wrong');
    noteErr(s.err);
    fb.className = 'feedback bad';
    fb.innerHTML = `${s.err ? `<span class="tag">${esc(errLabel(s.err))}</span>` : ''}這句是「${yesNo(s.answer)}」的。${m(s.explain || '')}`;
    review.push(`${m(s.text)}<br><span class="muted">應該是「${yesNo(s.answer)}」</span>`);
  }
  fb.hidden = false;
  $('#score').innerHTML = `得分 <b>${score}</b>`;
  const next = $('#next');
  next.textContent = idx + 1 < list.length ? '下一題' : '看結果';
  next.hidden = false;
  next.focus();
});
$('#next').addEventListener('click', () => {
  idx++;
  if (idx < list.length) showStatement();
  else showResult({ score, max: list.length, review });
});
init('是非題');
</script>
</body>
</html>
AGENT_LAZYPACK_MATH_PRACTICE_KIT_ASSETS_MINIGAMES_TF_HTML_C04055582C

# math-practice-kit/references/chain-match.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/references/chain-match.md")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/references/chain-match.md" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_CHAIN_MATCH_MD_3553863EEB'
# T7 盤面連線消除（chain-match）：新增內容包的方法

路徑相對於 skill 資料夾。程式來自 math-game-templates（MIT, mathruffian-dot），已改成單人離線版（3 分鐘自主練習＋這台裝置的排行榜）。

## 它在做什麼

盤面每格一個方塊。孩子依序串起相鄰的方塊（上下左右與斜角），串出的組合經內容包判定「關係成立」就消除，上方方塊掉下來補位。串錯時鏈會標紅，並說出錯在哪裡。消除規則就是學科關係本身，拿掉判斷就沒有遊戲。

引擎（盤面生成、相鄰判斷、保證有解、洗牌、掉落補位、計分）是共用的；每個主題只要寫一個「內容包」：方塊長什麼樣子＋怎麼判斷成立＋失敗屬於哪一種誤解。

| 檔案（在 `assets/games/site/games/chain-match/`） | 角色 | 新增內容時要動嗎 |
|---|---|---|
| `content/<科目>/<主題>.js` | 內容包 | **要新增** |
| `content/index.js` | 內容包清單（`?content=` 只認這裡登記的） | **加一行** |
| `engine.js` | 純邏輯引擎 | 不要動（`GAME_ID` 由 `new_game.py` 改） |
| `app.js`、`index.html`、`style.css` | 畫面與操作；一局秒數是 `app.js` 的 `PRACTICE_SEC` | 通常不用動 |

內建三個內容包：數學比例式 `math/ratio`（最完整的數學範例）、國文成語、英文構詞。後兩個只是跨科示範，數學用途可以從清單拿掉（測試也要一起改，見下面）。

## 步驟

0. 需求是「比例式」就直接用內建的 `math/ratio`（`?content=math/ratio`），只改數字池或回饋；其他關係才寫新內容包。
1. `python3 scripts/new_game.py chain-match <目的地> --slug <代碼>`（加進既有網站用 `--add`），之後只改 `<目的地>/games/<代碼>/`。
2. 先列出這個單元「可以串起來判斷成立」的關係，再用 `../math-concept-page/scripts/content_repo.py` 查真實誤解（見 `references/game-design.md` 第 5 節），定 3～5 個 `kind`。
3. 新增 `content/math/<主題>.js`，在 `content/index.js` 的 `import` 與 `PACKS` 登記。
4. 寫測試、`node --test tests/<代碼>/` 全過，再用 `scripts/check_game.py` 做瀏覽器實測；要給孩子雙擊玩就用 `scripts/bundle_single.py` 打包。

## 內容包介面

| 欄位 | 必填 | 說明 |
|---|---|---|
| `id` | ✓ | `科目/主題`，只用英數、斜線、連字號 |
| `subject`、`title`、`unit`、`instructions` | ✓ | 顯示在選單與盤面上方；`instructions` 是一句規則 |
| `misconceptions` | ✓ | `kind` → 中文說明。**每個會回傳的 `kind` 都要登記，包括 `short`** |
| `makeTile(rng)` | ✓ | 抽一個方塊 `{ text, value?, tag? }`；`tag` 可為 `prefix`／`root`／`suffix`（只影響底色） |
| `plant(rng)` | ✓ | 回傳一組「一定成立」的方塊，引擎用它保證盤面有解 |
| `check(tiles)` | ✓ | 判定依序串起的方塊。成立回 `{ ok:true, gain, summary }`；不成立回 `{ ok:false, kind, reason, counted }` |
| `board` | | 預設 `{ cols: 8, rows: 6 }`；手機直拿時欄列會自動對調，讓每格維持約 48px |
| `minLen`、`maxLen`、`lenRule` | | 鏈長範圍；`lenRule: 'even'` 只收偶數長度 |
| `plantTrap(rng)` | | 一組「很像但不成立」的誘答方塊，必須回傳 `counted: true` 的失敗 |
| `canExtend(tiles)` | | 前綴剪枝：這幾塊還有沒有可能接成成立的鏈。只能剪掉一定不成立的，不能剪掉成立鏈的前綴 |
| `searchMaxLen` | | 找解時搜到幾格就停（長鏈的前綴本身也成立時用，例如比例式設 4） |
| `preview(tiles)` | | 串的過程中顯示的式子（例 `2:3 = 4:？`） |
| `hintStrategy` | | 第一層提示多加的一句策略 |

`reason` 可以帶實際數字，只給孩子看；統計一律用 `kind`。`counted: false` 留給「太短、可能手滑」這種情況：不扣分、不斷連擊。

最小骨架（等值分數，示範誘答鏈怎麼對準誤解；寫完照下面的測試驗過再用）：

```js
// content/math/equiv-frac.js
import { pick } from '../../engine.js';

const gcd = (a, b) => (b ? gcd(b, a % b) : a);
const BASE = [[1, 2], [1, 3], [2, 3], [1, 4], [3, 4], [2, 5], [3, 5]];
const K = [1, 2, 3, 4, 5];
const tile = (n, d) => ({ text: `${n}/${d}`, value: [n, d] });
const key = ([n, d]) => { const g = gcd(n, d); return `${n / g}/${d / g}`; };

export default {
  id: 'math/equiv-frac', subject: '數學', title: '等值分數連線', unit: '五年級　等值分數（複習）', grade: 5,
  board: { cols: 6, rows: 6 }, minLen: 2, maxLen: 4,
  instructions: '串起相鄰的分數，值全部相等就消除（例 1/2 → 2/4 → 3/6）。',
  misconceptions: {
    add_same: '分子分母同加一個數，以為值不變',
    inverted: '分子分母上下顛倒',
    not_equal: '值不相等',
    short: '只選 1 格（不計入）',
  },
  makeTile(rng) {
    const [n, d] = pick(rng, BASE), k = pick(rng, K);
    return rng() < 0.15 ? tile(d * k, n * k) : tile(n * k, d * k);   // 偶爾出現顛倒的分數當干擾
  },
  plant(rng) {
    const [n, d] = pick(rng, BASE), a = pick(rng, K);
    const b = a === 5 ? 2 : a + 1;
    return [tile(n * a, d * a), tile(n * b, d * b)];
  },
  plantTrap(rng) { const [n, d] = pick(rng, BASE); return [tile(n, d), tile(n + 1, d + 1)]; },
  check(tiles) {
    if (tiles.length < 2) return { ok: false, kind: 'short', counted: false, reason: '至少串 2 個分數' };
    const k0 = key(tiles[0].value);
    for (const t of tiles.slice(1)) {
      if (key(t.value) === k0) continue;
      const [n0, d0] = tiles[0].value, [n, d] = t.value;
      if (n - n0 === d - d0) return { ok: false, kind: 'add_same', counted: true, reason: `${t.text} 是分子分母各${n > n0 ? '加' : '減'} ${Math.abs(n - n0)}，值會變；要同乘或同除` };
      if (key([d, n]) === k0) return { ok: false, kind: 'inverted', counted: true, reason: `${t.text} 上下顛倒了，和 ${tiles[0].text} 不相等` };
      return { ok: false, kind: 'not_equal', counted: true, reason: `${t.text} 化簡是 ${key(t.value)}，和 ${k0} 不相等` };
    }
    return { ok: true, gain: tiles.length, summary: `${tiles.map((t) => t.text).join(' = ')}（都是 ${k0}）` };
  },
};
```

## 要寫的測試

在 `tests/<代碼>/` 複製 `ratio.test.mjs` 改寫，`_packs.mjs` 的 `commonPackChecks(pack)` 已經包好共通檢查：

- **固定種子 2000 次**：`plant()` 每次都成立、長度在範圍內；`canExtend` 不會剪掉成立鏈的前綴；`plantTrap()` 每次都不成立且 `counted: true`；隨機方塊組合失敗時一定有已登記的 `kind`、字串 `reason`、布林 `counted`。
- **每個 `kind` 都能觸發**：手寫幾組方塊，逐一觸發每個誤解，並檢查 `reason` 有指出正確寫法或實際數字。
- **獨立驗算**：用另一套寫法（例如交叉相乘比較分數，而不是約分後比字串）對一批隨機鏈重新判斷，和 `check()` 的成立與否一致。
- `engine.test.mjs` 會對 `PACKS` 裡每個內容包跑「2000 個盤面都有解」與「連續消除 300 次都還有解」。新增或刪除內容包後，同檔「內容包清單與誤解標籤」那一條的 id 陣列要改；刪掉國文、英文包時，連同 `idiom.test.mjs`、`affix.test.mjs` 一起刪。

```bash
node --check games/<代碼>/content/math/<主題>.js
node --test tests/<代碼>/
```

## 瀏覽器實測

```bash
python3 scripts/check_game.py <目的地> --game <代碼> --query "content=math/<主題>" --rounds 2 --then my-log.html --out <目的地>/check-output
python3 scripts/bundle_single.py <目的地>/games/<代碼> <目的地>/<代碼>.html && python3 scripts/check_game.py <目的地>/<代碼>.html
```

`check_game.py`（需要 Python 的 playwright 與 Chromium）會自己起伺服器、用 `?debug=1` 開頁並以暱稱開始，然後切到點選模式：先找一條相鄰但不成立、而且計入的鏈點下去，確認出現 `#feedback.err` 與診斷句；再用 `findMove` 找成立的鏈（`--rounds` 條），確認 `#feedback.ok` 與加分；最後截圖 1280 寬與 390 寬、檢查橫向捲動、「本機模式」徽章、console／page error、404 與外部網址請求。`--then my-log.html` 會接著打開誤解紀錄頁並驗證匯出的 JSON。看過截圖再回報。

`?debug=1` 會把 `{ S, judge, findMove, tilesOf, submit, tapCell, setMode, mulberry32 }` 掛在 `window.__chainMatch`；`S.board`、`S.pack` 是目前盤面與內容包。拖曳模式要另外用滑鼠按住拖過一次才算測到。一局預設 180 秒（`app.js` 的 `PRACTICE_SEC`）；要看結算與排行榜就等它結束，排行榜要看得到剛才的暱稱，事件要有 `game_end`。

## 計分與留痕

成立：內容包的 `gain`（預設鏈長 − 2）乘上連擊倍率 ×(1 + 連擊 × 0.5)，至少 1 分；用過第三層提示的那次成功不加倍率。不成立且計入：扣 1 分（不低於 0），連擊歸零。事件 `kind` 有 `join`、`chain_ok`、`chain_fail`（`payload.kind` 是誤解代碼、`errLabel` 是中文名稱，my-log 用它們統計）、`hint`、`shuffle`、`game_end`；成績寫進這台裝置的排行榜，依內容包分開排。

## 踩坑

- iPhone／iPad 連續觸控拖曳會讓 WebKit 記憶體吃緊，所以 iOS 預設點選模式。判斷 iPadOS 要看觸控點數（它會自稱 Mac），不要用螢幕寬度判斷。
- 內容包裡不要用 `Math.random()`，一律用傳進來的 `rng`，測試的固定種子才有意義。
- 不要自動連鎖：補位後剛好成立的組合不會自己消，每次消除都必須是孩子的判斷。
- `plant()` 回傳的鏈太長、或 `canExtend` 剪太兇，會讓盤面變成「找不到路」而一直洗牌；先跑 `engine.test.mjs` 的有解測試。
- 失敗要分得出原因：比例式把「順序顛倒」和「比值不相等」分成兩個 `kind`，因為前者是不知道比有順序，後者是不會化簡。新內容包也要這樣拆。
- 一條鏈超過 8 格，孩子很難在盤面上找；只能「辨認」不能「串出來」的關係（例如是非判斷）不適合這個模板。
- 雙擊伺服器版 `index.html` 會因為 ES modules 被擋而整頁空白；用伺服器開，或用打包好的單檔。
- 預設暱稱登入；要「班級-座號」加 `?ns=class`。打包成單檔時「再玩一次」連結會指回同一個檔案（已修正原本會指到資料夾的寫法）。
AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_CHAIN_MATCH_MD_3553863EEB

# math-practice-kit/references/cipher-quest.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/references/cipher-quest.md")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/references/cipher-quest.md" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_CIPHER_QUEST_MD_9ADB1E6A98'
# 數學密碼關（cipher-quest）：T5 單人闖關的第二個範例

路徑相對於 skill 資料夾。點子來自一份公開的課堂解謎構想（沒有授權檔，所以只借想法），程式、對照表、題目產生與所有文字都是本 skill 自己寫的；不用任何圖片或生圖，座標圖全部用 SVG 即時畫。

## 它在做什麼

四道鎖依序解開，每道鎖的密碼都藏在數學題裡，算對的那一列密碼才會亮：

| 道 | 鎖 | 單元 | 孩子要做的數學動作 | 密碼 |
|---|---|---|---|---|
| 1 | 圖形鎖 | 七下 二元一次方程式的圖形（A-7-6） | 看方程式判斷直線往哪邊斜、截距正負、水平或鉛垂，對照表換成數字 | 4 位數字 |
| 2 | 數列鎖 | 八下 等差數列（N-8-4） | 七個數裡找出不屬於等差數列的那一個，它的值就是密碼 | 4 位數字 |
| 3 | 攔截鎖 | 七下 二元一次方程式的解（A-7-4） | 把地圖上字母的座標代進方程式，找出直線穿過的那一個 | 英文單字 |
| 4 | 偏移鎖 | 七上 一元一次方程式（A-7-3） | 先解方程式得到 x，再把密文每個字母往 Z 的方向推 x 格 | 英文單字 |

全部用點選：圖形鎖點列再點對照表、數列鎖直接點數字、攔截鎖點直線再點字母、偏移鎖用畫面上的數字鍵與字母鍵（不跳出系統鍵盤）。按「開鎖」一次檢查所有填了的列，對的列鎖成綠色，錯的列標紅並說出是哪一種誤解。

| 檔案（`assets/games/site/games/cipher-quest/`） | 角色 | 新增內容時要動嗎 |
|---|---|---|
| `rooms.js` | 四道鎖的標題與策略、圖形鎖對照表、誤解代碼中文與說明 | **改文字、加說明** |
| `words.js` | 攔截鎖與偏移鎖的英文單字 | **加單字** |
| `engine.js` | 四種出題器（產生後立刻驗證唯一）、判定、提示、計分；`GAME_ID` | 加新的鎖才動 |
| `app.js`、`index.html`、`style.css` | 選關、四種作答畫面、SVG 座標圖、留痕 | 加新的鎖才動 |
| `content/index.js` | 把 `rooms.js` 的 `kindLabel` 轉出去，讓 `my-log.html` 顯示誤解中文 | 不用動 |

測試在 `assets/games/tests/cipher-quest/engine.test.mjs`。

## 每道鎖怎麼出題、怎麼保證答案唯一

- **圖形鎖**：從 0～9 抽 4 個不同的數字，各自依對照表的類別隨機出整數係數 A、B、C，再從幾種等價寫法挑一種顯示（Ax + By = C、By = −Ax + C、移成 = 0、能整除時寫成 y = mx + k）。分類只看斜率與截距的正負，每條線一定落在對照表的一格。
- **數列鎖**：公差 2～9（可正可負），入侵者 D 是 0～9，插在大小順序的位置，整列仍然單調、看外觀猜不到；只接受「拿掉 D 後是等差數列，拿掉其他任何一個都不是」的列，並排除入侵者是唯一一位數或唯一負數這類外觀線索。
- **攔截鎖**：每個字母放在 −6～6 的格點，每條直線只穿過自己的字母；刻意把陷阱字母放在「x、y 對調」「代入負數變號」「常數正負號弄反」會選到的位置，最後再確認每條線剛好穿過一個字母。
- **偏移鎖**：方程式有 ax + b = c、a(x + b) = c、(x + b)/a = c、ax + b = cx + d 四種，解 x 是 1～12 的整數，而且至少有一種誤解會算出可以打出來的整數；密文是單字每個字母往 A 的方向推 x 格。

新增單字直接加進 `words.js`（全大寫；攔截鎖只用 3～5 個字母的字）。要加第五道鎖：在 `rooms.js` 的 `ROOMS` 加一筆、在 `engine.js` 寫出題器並登記到 `MAKERS`、在 `checkRow` 與 `hintFor` 補一段、在 `app.js` 加一個 `renderXxx`，測試照現有四段的寫法補一段。

## 誤解代碼

| 鎖 | 代碼 | 判定方式 |
|---|---|---|
| 圖形 | `slope_sign` | 兩條都是斜線，往哪邊斜不同、截距正負相同 |
| 圖形 | `intercept_sign` | 方向相同、截距（線在軸的哪一邊）不同 |
| 圖形 | `horiz_vert` | 水平線選成鉛垂線，或反過來 |
| 數列 | `neighbor_pick` | 點了入侵者隔壁的數 |
| 數列 | `looks_odd` | 點了一個外觀獨特（唯一的負數或位數不同）但其實在數列裡的數 |
| 攔截 | `xy_swapped` | 選的點滿足 A·y + B·x = C |
| 攔截 | `sign_slip` | 選的點把 x 或 y 的正負號換掉後會在線上 |
| 攔截 | `constant_sign` | 選的點滿足 Ax + By = −C |
| 偏移 | `move_sign` | 打的 x 等於「移項沒變號」算出來的值 |
| 偏移 | `distribute_partial` | a(x + b) = c 時，打的 x 等於只乘第一項的結果 |
| 偏移 | `inverse_op` | 消去係數時用減或乘代替除（分母時用加或除代替乘） |
| 偏移 | `shift_direction` | 打的單字等於密文往反方向推 x 格 |
| 偏移 | `count_start` | 打的單字等於推 x − 1 或 x + 1 格 |

其他錯答記成 `other`。說明句在 `rooms.js` 的 `EXPLAIN`，只說錯在哪一類，不給答案。

## 計分、提示與留痕

每道鎖滿分 100；檢查時錯一列 −5、提示一次 −10；最低 40。提示永遠針對第一個還沒解開的列：①策略 ②關鍵（斜率正負、相鄰差、在地圖上畫線、解題第一步）③幾乎給答案（畫出直線、閃爍答案、代入確認的 x、第一個字母）。這一型沒有卡死：每一列隨時都能改；「清除沒解開的」會清掉錯的答案、保留已解開的。留痕事件：`session_start`、`level_start`（`seed` 與題目）、`move`（`op: 'set'`、哪一列、填了什麼）、`check`（每一列各一筆：`step` 是第幾列、`correct`、錯時 `err` 是誤解代碼）、`hint`（`tier`）、`undo`（清除）、`level_done`（含 `code`）。

## 要跑的測試

```bash
node --check assets/games/site/games/cipher-quest/engine.js
node --test assets/games/tests/cipher-quest/
```

每道鎖用種子 1～300 出題（共 1200 題）。測試自己寫了有理數與線性式解析器，一律從**畫面上的方程式文字**重新解析：圖形鎖重新分類要等於答案；攔截鎖數地圖上有幾個字母在線上，要剛好一個且拼出單字；偏移鎖精確解出 x、用自己的凱撒位移解碼要得到單字；數列鎖檢查只有一個位置拿掉後是等差數列。13 個誤解代碼都要觸發，觸發條件也逐一用解析出來的係數核對。

## 瀏覽器實測

1. `python3 -m http.server 8000 --bind 127.0.0.1 --directory <目的地>`，開 `http://127.0.0.1:8000/games/<代碼>/?ns=demo&debug=1`；`&room=3&seed=5` 可以直接進某道鎖的固定題目。
2. `debug=1` 會掛 `window.__cipherQuest`：`S`、`startRoom(道, 種子)`、`setAnswer(列, 答案)`、`check`、`useHint`、`clearUnsolved`、`showMap`、`checkRow`、`hintFor`、`typeNumber`、`typeWord`。
3. 至少做到：選關只開第 1 道；四道鎖各玩完一輪，開過之後下一道打開；用 `checkRow` 找出每種誤解的答案，用真的點擊填進去按「開鎖」，`#feedback` 出現 13 種中文；提示第二、三層會在座標圖上畫線；偏移鎖用數字鍵和字母鍵實際打字；本機事件七種都有；390×844 四道鎖都沒有橫向捲動、按鈕至少 44px。
4. 測完關掉伺服器。

## 踩坑

- 方程式的顯示文字和內部係數常常差一個倍數（例如 −y = 2x − 10），判斷與測試只能用「成立與否」比，不能直接比係數。
- 數列鎖的入侵者必須插在大小順序的位置，否則看單調性就找得到；也要排除外觀線索。
- 攔截鎖的陷阱點不能落在任何一條直線上，否則答案不唯一；出題器最後一定要重新驗證。
- 偏移鎖的「往後」統一指往 Z 的方向；加密往 A、解碼往 Z，說明文字要一致。
- 數列鎖一列七個數在 390 寬時每個約 44px 寬；再多就要換行，順序會看不清楚。
- 頁面是 ES modules，要用伺服器開。

## 出處

點子（圖形特徵對數字、等差數列入侵者、直線攔截、先解方程式得偏移量）參考 `mathruffian-dot/2026-kh-puzzle` 的公開教案；該 repo 沒有授權檔，所以本遊戲沒有複製其中任何程式、對照表或文字，對照表的編號與分類、題目產生規則、驗證與說明都是重新設計。
AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_CIPHER_QUEST_MD_9ADB1E6A98

# math-practice-kit/references/context-questions.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/references/context-questions.md")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/references/context-questions.md" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_CONTEXT_QUESTIONS_MD_3AC0E2A481'
# 生活情境非選題

這份檔案管「用真實生活素材出非選題」：找素材、設計兩階小題、寫解析、驗算，再交給 `scripts/make_exam_docx.py` 輸出 Word。整份段考卷的規劃、Bloom 判準、數學標記與版面見 `exam-paper.md`，這裡不重複。

改寫自 mathruffian-dot 的 jh-math-context-questions（MIT）。原版的 AI 情境插圖步驟（要 API key）已拿掉，圖只用幾何畫圖工具、資料表，或不放圖。

## 預設題組形狀

- 預設五大題，每大題兩小題；使用者指定題數就照指定。
- **第(1)小題**：讀懂情境或題目現場給的規則，一兩步算完，答案唯一。層次通常是理解。
- **第(2)小題**：沿用同一組情境與數據（題目寫「承(1)」），要學生把情境轉成數學、推理後下判斷。層次是應用或分析，答案常是「判斷＋理由」而不只是一個數字。用六級 Bloom 時，「是否…請說明理由」這類下判斷的小題標評鑑，要學生自己設計方案的標創造（判準見 `exam-paper.md`〈修訂版 Bloom 判準〉）。
- 五大題盡量分散在不同生活主題與不同問法，不要五題都是「求多少錢」。

## 流程

### 1. 問需求

單元（或課綱代碼）、年級、版本（選填）、題數、作答時間、要不要結合時事（不能上網就用自編情境）、要不要附評分重點、Bloom 用四級還是六級。已經講過的不重問。

### 2. 查課綱與題庫

```bash
CR=../math-concept-page/scripts/content_repo.py
python3 $CR curriculum --code A-7-5                         # 代碼敘述，一律查，不憑記憶
python3 $CR questions --code A-7-5 --type essay --json      # 同代碼的歷屆非選題（JSON 陣列，json.load 讀）
python3 $CR notes --keyword 聯立                              # 這個單元學生常錯在哪
```

repo 位置由 `content_repo.py path` 取得。下列檔案值得先翻（只看規則與骨架，不把內容貼進題目或 skill）：

- `會考題庫/命題模板/命題公式分析報告.md` 的〈核心公式〉與〈第(2)小題的六種問法〉：兩小題怎麼分工、第(2)小題有哪幾種問法可以輪替。
- `會考題庫/data/templates_essay.json` 的 `meta`：非選模板的公式、問法清單與題目角色。
- `會考題庫/data/essay_rubrics.json`：歷屆非選的官方三級分評分指引，寫評分重點時參考它的分級方式。著作權屬心測中心，只供校內教學，不對外散布。
- 不讀 `卷子存檔`、`backup`、`apps_script`、`config` 與任何學生作答資料，也不執行 repo 的腳本。

### 3. 找生活素材

**能上網時**

- 用網路搜尋工具搜 3～5 次，湊出至少五個不同主題，例如：購物與優惠、天氣與環境、交通與運動、健康與飲食、科技與理財、校園生活。
- 每則素材都要記來源：網站或機構名稱、網址、查詢日期。`source` 寫短版「自編（素材：<網站名>，查於 YYYY-MM-DD）」，完整網址寫在詳解最後一行「素材：<網址>（查於 YYYY-MM-DD）」，方便老師查核。沒有來源的數字不要用。

**不能上網時**（沒有搜尋工具、離線、或使用者不要時事）

- 改用自編情境：從學生熟悉的場景編（福利社、園遊會、校外教學、運動會、家裡買東西），數字自己定，合理就好。
- 題目情境段落最後加一句「（情境為自編）」，`source` 寫「自編（情境為自編）」，詳解最後一行也註明，不要讓人以為是真實數據。
- 回報時說明這次沒有上網找素材。

**兩種都適用**
- 數字要查證；改寫成國中生算得動的數據（取整、簡化單位），並在題目寫明「數據經簡化」。
- 避開災難傷亡、政治人物、特定學生或個資、商品廣告；時事題注意過期，素材太新或太舊都在詳解註明。

### 4. 設計題目

1. 寫情境段落：誰、在哪、要解決什麼，數據一次給齊。需要時在題目裡現場定義一條規則（計費方式、計分公式、排列規則），讓學生「讀懂規則」本身就是能力。
2. 寫第(1)小題：直接套用規則或讀表，一兩步，確認學生看懂情境。
3. 寫第(2)小題：承接(1)的結果，加上一個判斷（夠不夠、一定嗎、可能嗎、哪個比較大、至少或最早），要學生寫出理由。
4. 檢查兩小題的關係：(2) 要用到 (1) 的結果或同一個模型，但 (1) 錯了不應該讓 (2) 完全無法下筆。

### 5. 寫解析

每個小題都要有：

- `answer`：最後答案（判斷題寫結論＋一句理由）。
- `solution`：關鍵步驟，一步一行，數學式用大括號標記。
- `bloom` 與 `bloom_reason`：層次與判定理由（答案卷會印在詳解後面）。
- 要說理的小題加 `rubric`：四句話，依序寫這一題 3、2、1、0 分的具體樣子（策略對不對、說理完不完整、計算有沒有錯），答案卷會印成「評分規準（會考式 0～3 分）」，學生可以拿來自評。寫法與通則見 `diagnosis-items.md`〈會考非選 0～3 分自評〉。
- 「判斷＋理由」型的第(2)小題，判斷和理由都對才給滿分；判斷對但理由錯，最多給部分分數，把這條寫進 `rubric`。

### 6. Python 驗算（必做，寫 JSON 之前）

AI 常常「步驟描述對、最後數字錯」，所以每一小題都要實算。把題目的已知數據寫成變數，算出答案，再和 `answer` 比對；有不一致就先改題目或答案，再進下一步。驗算稿和 JSON、產出的 Word 一起放在專案的 `100_Todo/projects/<任務名>/`。

```python
# verify_context.py：每題一個函式，回傳 (算出的值, JSON 裡寫的答案)
from fractions import Fraction as F
import math

def q1():
    big, mid = 50, 35                       # (2) 的答案
    assert 2 * big + 3 * mid == 205 and 3 * big + mid == 185   # 情境條件
    return big, mid

def q2():
    side = math.sqrt(98)
    diag = side * math.sqrt(2)
    return round(diag, 6), F(29, 2) >= diag  # 對角線 14、彩帶夠長

for fn in (q1, q2):
    print(fn.__name__, fn())
```

常用的核對方式：比例式交叉相乘相等；按比例分配的各份加總等於總量；速率題逐段算時間再加總；畢氏定理檢查三邊平方關係；弧長與扇形面積用圓心角比例；預算題把數量乘單價和預算比；「至少／最多」題把臨界值前後各代一個整數確認。

### 7. 寫成 JSON

用 `make_exam_docx.py` 的非選 section（格式見腳本開頭說明與 `assets/exam-sample.json` 的「二、非選擇題」）：

```json
{
  "title": "二、非選擇題", "type": "essay",
  "questions": [
    {
      "unit": "二元一次聯立方程式", "codes": ["A-7-5"], "perf": ["a-IV-4"],
      "source": "自編（素材：<網站名>，查於 YYYY-MM-DD）",
      "stem": "情境段落，可含 {frac(1,2)} 等標記；可用 \n 換行",
      "table": [["項目", "甲", "乙"], ["價格（元）", "120", "95"]],
      "figure": null,
      "parts": [
        {"label": "(1)", "bloom": "理解", "points": 4, "codes": ["A-7-4"], "text": "…", "answer": "…",
         "solution": "…", "bloom_reason": "只需讀表套用規則", "space_lines": 5},
        {"label": "(2)", "bloom": "分析", "points": 6, "codes": ["A-7-5"], "text": "承(1)，…是否…？請說明理由。",
         "answer": "…", "solution": "…\n素材：<網址>（查於 YYYY-MM-DD）",
         "bloom_reason": "要比較兩種方案並說理",
         "rubric": ["判斷正確並列出比較的算式與結論", "判斷正確，但計算小錯或理由不完整",
                    "只算出其中一個方案，沒有比較", "空白、只寫結論沒有理由，或方法錯誤"]}
      ]
    }
  ]
}
```

- 只出非選題時，`sections` 只放這一個 section；總分寫在 `meta.total_points`，作答時間寫在 `meta.time_minutes`。
- 兩個小題考的學習內容不同時（例如 (1) 列式、(2) 求解），在小題裡各自寫 `codes`，雙向細目表會照小題歸列；細目表要用學習內容當列時設 `meta.blueprint_rows: "codes"`。
- 情境裡的數據若是表格，用 `table`（第一列當表頭），不要做成圖。
- 非選題不走 `check` 自動驗答案（那是選擇題用的），所以第 6 步的 Python 驗算一定要做；同一情境要出換數字版本時，用 `variants` 的 `parts` 覆蓋各小題文字（見 `exam-paper.md`〈一個題位、三題同型換數字〉）。

### 8. 圖

- **幾何情境**（土地、建築、路線、容器）：用 `../math-concept-page/scripts/geometry_renderer.py <spec.json> <輸出資料夾>` 畫 SVG，再用 `../math-concept-page/scripts/svg_to_image.py in.svg out.png` 轉 PNG，寫進 `figure.path`。圖形種類見 `../math-concept-page/references/geometry.md`，要和題目數據同比例時指定頂點座標。
- **數據**：用 `table`。
- **其他**（氣氛插圖、照片感圖片）：不放。題目不靠圖也要讀得懂。
- 題目寫「如圖」就一定要有 `figure`，腳本會檢查。

### 9. 產出與驗收

```bash
source ~/.config/agent-tools/python-tools.env
python-tools-python scripts/make_exam_docx.py context.json --check
python-tools-python scripts/make_exam_docx.py context.json --out-dir <輸出資料夾> --verify-codes
```

轉 PDF、轉圖與看圖的驗收步驟照 `exam-paper.md`〈驗收〉。使用者要一張可以傳 LINE 的圖時，直接把題目卷 PDF 用 `pdftoppm -png -r 150` 轉成 PNG，不另外畫圖。

## 品質判準

1. **情境真實**：數字合理（價格、速度、人數在現實範圍內），有來源可查；簡化過的有註明。
2. **不必靠外部知識**：解題需要的資訊都在題目裡，學生不用知道某個新聞的背景。
3. **數學是核心**：拿掉情境後仍是該單元的數學問題，不是閱讀測驗。
4. **(1) 保底、(2) 鑑別**：(1) 大多數學生能拿分；(2) 要建模與說理，答案可檢驗。
5. **答案唯一或判準明確**：判斷題寫清楚「怎樣的理由算完整」。
6. **單位與整數處理說清楚**：人數、張數要整數；無條件進位或捨去要明說。
7. **課綱代碼查過**，層次標得和實際動作一致。
8. **解析可以直接拿去講**：每步一行，關鍵觀念點名。

## Gotchas

- **驗算不能省**：原始流程把它列為必做，實際上數值錯最常出現在第(2)小題的最後一步。
- **素材網址會失效**：詳解記下查詢日期；正式使用前再點一次。
- **題目別洩題**：情境段落不要出現「所以答案是…」「因此可以判斷…」這類句子；腳本會掃描題目卷裡的答案、詳解與層次名稱，有就 WARN。
- **時事數字不要寫到小數點後太多位**：換算成整數或一位小數，並在題目註明「數據經簡化」，不然學生卡在計算而不是觀念。
- **不要用 AI 生成情境插圖**：會要 API key，也容易畫出和題意不符的細節；需要圖就畫幾何圖或改用表格。
- 數學標記、字型、LibreOffice 轉檔的坑都寫在 `exam-paper.md`〈Gotchas〉。
AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_CONTEXT_QUESTIONS_MD_3AC0E2A481

# math-practice-kit/references/coord-plane.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/references/coord-plane.md")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/references/coord-plane.md" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_COORD_PLANE_MD_F73B6BA53D'
# 坐標平面（coord-plane）：關卡與新增方法

路徑相對於 skill 資料夾。本範本由本 skill 自行撰寫；關卡安排參考了公開的七年級坐標遊戲（沒有授權檔，只取想法、不含其程式與文字），座標軍艦棋的規則想法來自 math-game-templates 的 T4 設計卡（MIT, mathruffian-dot）。

## 它在做什麼

孩子直接在坐標平面上作答：點一下格點會出現圈圈（不顯示坐標，免得變成對答案），確認後按「確定」；選擇類關卡直接點選項。答錯時說出是哪一種誤解，並在圖上標出點錯的位置；同一題錯兩次會自動附上提示（不扣分）。不用拖曳，觸控與滑鼠都一樣。

| 檔案（在 `assets/games/site/games/coord-plane/`） | 角色 |
|---|---|
| `engine.js` | 純邏輯：亂數、點的診斷、象限、直線 `{a, b, c}`（a·x + b·y = c）、方程式文字、計分、軍艦棋 |
| `content/index.js` | 關卡清單 `LEVELS`、誤解代碼 `kinds`、`kindLabel`（my-log 也會用它顯示中文） |
| `app.js`、`index.html`、`style.css` | 畫面：SVG 坐標平面、選項、軍艦棋面板 |

## 關卡

| id | 名稱 | 操作 | 會診斷的誤解 |
|---|---|---|---|
| `plot` | 描點 | 點格點 | `xy_swap`、`x_sign`、`y_sign`、`both_sign`、`misplot` |
| `read` | 讀坐標 | 四選一 | `xy_swap`、`x_sign`、`y_sign` |
| `quadrant` | 象限判別 | 六個選項（四個象限＋兩軸） | `quadrant_order`、`x_sign`、`y_sign`、`both_sign`、`axis_point`、`axis_swap` |
| `solution` | 方程式的解 | 點一個解 | `not_solution`、`xy_swap` |
| `line2` | 畫直線圖形 | 點兩個不同的解，逐點驗 | `not_solution`、`xy_swap` |
| `hv` | 水平線與鉛垂線 | 點兩個格點 | `hv_swap`、`not_on_line` |
| `two_points` | 兩點求方程式 | 四選一 | `slope_sign`、`intercept_error`、`xy_swap` |
| `intersection` | 聯立方程式的交點 | 點交點（提示會畫出兩條線） | `one_line_only`、`not_intersection`、`xy_swap` |
| `guess_eq` | 看圖猜方程式 | 四選一 | `slope_sign`、`intercept_error`、`xy_swap` |
| `match` | 解對配對 | 點方程式，再點它的解 A／B／C | `not_solution`、`xy_swap` |
| `battle` | 座標軍艦棋 | 先點想打的格子，再用 ± 鍵輸入它的坐標；或方程式攻擊 | `xy_swap`、`x_sign`、`y_sign`、`both_sign`、`coord_mismatch` |

網址 `?level=<id>` 直接進某一關；不加就在開始畫面選。內容對應七下第 2 章「直角坐標與二元一次方程式的圖形」，誤解可以先查：`python3 ../math-concept-page/scripts/content_repo.py slides --book B2 --ch 2 --keyword 最常錯`。

**座標軍艦棋**：電腦把 3 艘船（3、2、2 格）藏在格點上。坐標攻擊要先點想打的格子、再輸入那一格的坐標，兩者一致才開火；不一致時這一回合作廢，並診斷是 x、y 對調還是正負號錯。方程式攻擊輸入 `y = mx + k`（m 不能是 0，所以不能用水平或鉛垂線掃一整排），整條線上的格點一次打完，每局 3 次。分數＝100 減去超過 7 回合後每回合 4 分，最低 10。

## 新增或修改一關

在 `content/index.js` 加一個物件，放進 `LEVELS`：

```js
const myLevel = {
  id: 'mirror', title: '對稱點', type: 'point', tasks: 5,       // type：point｜twopoint｜choice｜match｜battle
  intro: '點出 P 對 y 軸的對稱點。', hint: 'y 坐標不變，x 坐標變號。',
  make(rng) { /* 只用 rng 出題 */ return { prompt, target, show: { points: [{ x, y, label: 'P' }] } }; },
  check(task, answer) { return { ok, err, msg }; },              // err 要登記在 kinds；msg 說明錯在哪
  solve(task) { /* 正解：point 回傳點、twopoint 回傳兩點、choice 回傳選項序號、match 回傳配對陣列 */ },
  wrong(task) { return [{ answer, err }]; },                       // 畫面上做得到、會觸發各種誤解的答案
};
```

- `choice` 類：`make` 回傳 `options: [{ text, err, why }]`，正解的 `err` 是 `null`；用 `choiceCheck`、`choiceWrong` 就好。
- 題目上要畫的東西放 `show.points`（可帶 `label`）、`show.lines`（`{ line, label }`）；`show.linesOnHint: true` 表示按提示才畫。
- 直線一律用 `{a, b, c}`；`slopeLine(m, k)`、`vline(h)`、`hline(h)` 產生，`lineText(L, 'slope'|'std')` 寫成文字，`onLine(L, p)` 判斷點在不在線上。
- 新的誤解代碼加進 `kinds`（英文蛇形命名＋中文）。
- 改了關卡數量或順序，`tests/<代碼>/engine.test.mjs` 第一條的 id 清單要跟著改。

## 要寫的測試

`tests/<代碼>/engine.test.mjs` 已經對每一關做：固定種子 400 題、顯示的點都在盤面內、選項文字不重複且正解剛好一個、正解一定被接受（點類用獨立的代入計算再驗一次）、`wrong()` 的每個答案都回報自己的代碼並附說明、所有登記的代碼至少觸發一次、軍艦棋的船不重疊且水平或鉛垂。新增一關時補上：

- 誘答不可以是另一個正解。例如 `y = −x + k` 和 `x = −y + k` 是同一條線，「x、y 對調」的誘答在 m = −1（以及 y = x）時會變成第二個正解，所以出題時排除；測試會檢查每個誘答方程式沒有同時通過 A、B 兩點。
- 需要兩個解的關卡，確認盤面內一定找得到兩個以上的格點解。

```bash
node --test tests/<代碼>/
```

## 瀏覽器實測

```bash
python3 scripts/check_game.py <目的地> --game <代碼> --then my-log.html --out <目的地>/check-output
python3 scripts/check_game.py <目的地> --game <代碼> --levels plot,battle          # 只跑幾關
python3 scripts/bundle_single.py <目的地>/games/<代碼> <目的地>/<代碼>.html && python3 scripts/check_game.py <目的地>/<代碼>.html
```

`check_game.py` 會以暱稱開始，每一關每一題先把 `wrong()` 的答案都實際點一次（點格點時真的點在 SVG 的那個位置，順便驗證點擊換算），確認出現錯誤回饋，再用 `solve()` 完成；軍艦棋把每艘船的格子打完。最後截圖 1280 寬與 390 寬、檢查橫向捲動、本機模式、console／page error 與外部請求。`?debug=1` 掛在 `window.__coordPlane` 的 `{ S, LEVELS, startLevel, pickPoint, choose, confirm, showHint, next, setBattleInput, setMode }` 和畫面點擊走同一段程式。

## 留痕

`answer` 事件帶 `item`（`關卡:種子`，兩點與配對類再加 `:p1`、`:eq1`）、`step`（關卡 id）、`ok`、`err`、`errLabel`、`answer`；另有 `level_start`、`hint`、`task_done`、`level_done`、`eq_attack`。my-log 的「步驟」表就是各關的首次正確率。每題 10 分，錯一次扣 3、看提示扣 2，答對最低 4 分。

## 踩坑

- 手機 390px 寬時格點間距大約 28px，比 48px 小。所以點擊會吸到最近的格點，並且一定要按「確定」才送出；選取的圈圈畫得比格點大。不要改成點一下就送出。
- 不要在選取的圈圈旁顯示坐標，否則描點、找解都變成試到對為止。
- 坐標軸數字只標整數；範圍固定 −5～5（`RANGE`），改大會讓手機上的格點更擠。
- 方程式文字用 `lineText` 產生，負號是 −，係數 1 不寫；自己拼字串容易出現 `1x`、`+ −3`。
- 預設暱稱登入；要「班級-座號」加 `?ns=class`。雙擊伺服器版會整頁空白，要用伺服器或打包檔。
AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_COORD_PLANE_MD_F73B6BA53D

# math-practice-kit/references/cross-factor.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/references/cross-factor.md")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/references/cross-factor.md" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_CROSS_FACTOR_MD_96DB10AC7D'
# 十字交乘（cross-factor）：八上因式分解的單人練習（A-8-5）

路徑相對於 skill 資料夾。出題、卡片與判定規則改寫自 MIT 授權的 math-classroom-kit（見最後一節），畫面重寫成單人離線版。

## 它在做什麼

孩子面前是一個十字圖：左欄兩格放 x 係數卡，右欄兩格放常數卡，每一列就是一個因式。四格放滿就自動檢查，旁邊即時算出「左上×右下」「左下×右上」與兩者的和，目標是一次項係數。要先提公因數的題目，第 1 步先從 −5～5 選出要提出的數；首項是負的、又先提了正的公因數時，第 2 步再從四個只差正負號的式子裡選出正確的那個。前面的步驟沒做對，卡片不會出現，免得從卡片反推出括號裡的式子。

| 檔案（`assets/games/site/games/cross-factor/`） | 角色 | 新增內容時要動嗎 |
|---|---|---|
| `levels.js` | 關卡清單、誤解代碼的中文、步驟名稱 | **加關卡改這裡** |
| `engine.js` | 純邏輯：出題、卡片、`judgeK`、`signOptions`、`judgeCross`、`hintFor`、計分；`GAME_ID` | 通常不動 |
| `app.js`、`index.html`、`style.css` | 畫面、拖曳與點選、留痕 | 不用動 |
| `content/index.js` | 把 `levels.js` 的 `kindLabel` 轉出去，讓 `my-log.html` 顯示誤解中文 | 不用動 |
| `LICENSE-math-classroom-kit.txt` | 上游 MIT 授權全文 | 不要刪 |

測試在 `assets/games/tests/cross-factor/engine.test.mjs`。

## 關卡與新增方法

| 關 | 題型 | 第 1 步要選公因數嗎 |
|---|---|---|
| 1 | x² 係數是 1 | 否 |
| 2 | x² 係數不是 1 | 否 |
| 3 | 三項有公因數（可能是負的） | 是 |
| 4 | 混合，每題從前三種隨機挑 | 是（沒有公因數就選 1） |

在 `levels.js` 的 `LEVELS` 加一筆：`subs` 填出題等級（1 首項係數 1、2 首項係數不是 1、3 要先提公因數），可以填多個代表混合；`gcfStep: true` 表示每題都先問公因數。數字範圍在 `engine.js` 的 `LIMITS`（原式 |a| ≤ 12、|b| ≤ 30、|c| ≤ 60）。出題規則保證括號裡是本原三項式、兩個常數不相等，所以成立的放法只有標準答案和「上下兩列整列對調」。

## 誤解代碼

| 代碼 | 什麼時候判定 | 回饋重點 |
|---|---|---|
| `gcf_forgot` | 選 ±1 或不是最大的公因數，括號裡還能再提 | 還有公因數，要提最大的 |
| `gcf_not_divisor` | 選的數不能整除三個係數 | 列出整除不了的係數 |
| `neg_sign_extract` | 首項為正卻提負號；提出負號的三個干擾（只改首項、括號裡沒變號、括號外沒加負號） | 每個干擾各有一句 |
| `product_mismatch` | 左欄相乘不是 x² 係數，或右欄相乘不是常數項（也不是只差正負號） | 寫出算出來的乘積和目標 |
| `sign_mismatch` | 右欄乘積剛好差一個負號，或交叉相乘和剛好是目標的相反數 | 指出要一正一負或同號 |
| `row_order_swapped` | 四張卡都對，但常數放錯列（把右欄上下對調就成立） | 交叉是哪兩格相乘 |
| `sum_mismatch` | 兩欄乘積都對，交叉相乘和仍不對 | 常數項換一種拆法 |

判定由上往下第一條符合的生效；回饋句帶孩子放的數字，但不直接說答案。

## 計分與留痕

每一步（公因數、提出負號、十字）各 10 分；錯一次 −1（每步最多 −3）；提示第 1／2／3 層累計 −2／−4／−6；每步最低 3 分；整題零錯零提示 +5。同一組四格只算一次錯，換一張卡才會再判。留痕事件：`join`、`card_move`、`step_check`（`payload.stage` 是 gcf／sign／cross，`kind` 是 ok、incomplete 或誤解代碼）、`hint`（`tier`）、`problem_done`。`problemId` 是 `L關卡:種子`，可以重現題目。

## 要跑的測試

```bash
node --check assets/games/site/games/cross-factor/engine.js
node --test assets/games/tests/cross-factor/
```

測試每關用種子 1～1000 出題（共 4000 題），用自己寫的展開函式驗算：原式等於 k 乘兩個因式、括號裡是本原的；窮舉所有卡片放法，引擎判定成立的放法要和獨立展開完全一致，而且只有標準答案與上下對調兩種；每一種錯誤放法的代碼都要符合表格裡的條件，四種十字誤解都要出現。公因數與提出負號的每個選項也用獨立規則核對。改了 `LEVELS` 後，測試裡「關卡清單」與第 1～4 關的題型斷言要跟著改。

## 瀏覽器實測

1. `python3 -m http.server 8000 --bind 127.0.0.1 --directory <目的地>`，開 `http://127.0.0.1:8000/games/<代碼>/?ns=demo&debug=1&level=3`。
2. `debug=1` 會掛 `window.__crossFactor`：`S`（狀態）、`newProblem(種子)`、`chooseK`、`chooseSign`、`placeCard(卡片id, 格子)`、`removeCard`、`useHint`、`judgeCross`、`signOptions`。
3. 至少做到：狀態列有「本機模式」；用 `newProblem` 找一題首項為負的題目，依序選 1（gcf_forgot）、選不能整除的數、選正的公因數，再在提出負號選錯一次；十字用滑鼠真的拖一張、用「點卡片再點格子」放一張，再用 `judgeCross` 找出每種錯誤放法放進去，`#feedback` 要出現對應中文；放對後出現回顧，「下一題」能換題；`localStorage['mg-local-db-v1']` 有五種事件；390×844、820×1180、1024×768 都沒有橫向捲動。
4. 測完關掉伺服器。

## 踩坑

- 左欄只收 x 係數卡、右欄只收常數卡；放錯欄只跳提示，不算錯。
- x² 係數是 1 時左欄固定是 x，不出 x 係數卡；判定時把空的左欄當成 1。
- 首項為負的題目有兩條對的路：直接提負的公因數，或先提正的再提負號。測試與實測兩條都要走到。
- 公因數那一步沒做完前不能顯示卡片和欄乘積，否則可以從卡片反推括號裡的式子。
- 第三層提示會閃爍一格與它的正解卡，以第一個還沒放對的格子為準。
- 頁面是 ES modules，雙擊 `file://` 會空白，要用伺服器開。

## 出處與授權

改寫自 `mathruffian-dot/math-classroom-kit`（commit 98cdfba550322f3d8e414460f237cc2506a4775a）的 `shared/cross.ts`（出題、卡片、判定、公因數與提出負號規則）與 `src/cross-pad.ts`（操作規則），MIT License，著作權人「Health Classroom Kit / Math Classroom Kit contributors」。授權全文放在遊戲資料夾的 `LICENSE-math-classroom-kit.txt`，複製遊戲時要一起帶走。拿掉的部分：老師大板、雙人對戰、全班連線、答錯凍結、題池與 KaTeX。亂數與拖曳寫法沿用本 skill 的 step-board。
AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_CROSS_FACTOR_MD_96DB10AC7D

# math-practice-kit/references/diagnosis-items.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/references/diagnosis-items.md")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/references/diagnosis-items.md" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_DIAGNOSIS_ITEMS_MD_0F85524B96'
# 診斷型題目：分析題、信心勾選、0～3 分自評、間隔複習

一般計算題只看得出「會不會算」。這份檔案管「卡在哪裡」：用四種分析題把錯誤逼出來，用信心勾選分出迷思和不穩，用 0～3 分規準讓學生自評過程，再用間隔複習把錯最多的題型排回來。題目一樣寫成 `make_exam_docx.py` 的 JSON（格式、`check`、`variants` 見 `exam-paper.md`）。

設計概念改寫自 math-classroom-kit（MIT）的課後題庫、魔王戰分析題與信心下注，這裡改成紙本與自學可用的版本。

## 從學生的錯出發

手上有學生實際的錯（作答、錯題分析、老師的觀察）時，那就是出題的原料：

| 已知的錯 | 用在哪裡 |
| :-- | :-- |
| 學生錯的那一步 | 找錯題裡「錯的那一步」原樣放進題幹，正解選項就是指出這一步並改對 |
| 錯因的類型 | 決定題型：計算失誤 → 找錯；觀念不清 → 判斷＋理由；條件漏看、題意誤解 → 反推缺少的條件；方法選錯 → 多步推理 |
| 正確解法的關鍵步驟 | 多步推理要串的步驟；反推題要藏起來的那個量 |
| 常見錯法 | 每一條做成一個干擾選項或一個錯誤理由 |
| 同觀念的題目 | 用 `content_repo.py questions` 查同代碼的題目，改寫成題位；每個題位 3 題同型換數字（`variants`） |

- 錯因是推測的（沒有學生作答）時，出完題在答案卷 `source` 註明「推測錯因」。
- 練完以後，信心勾選抓到的迷思（有把握卻答錯）要記下來，下一輪練習就從那裡出。

## 四種分析題

都做成四選一，紙本好批、學生不用寫長答案；同一題型準備 3 組數字。範圍只用已經教過的內容與用語。練習用時，在詳解第一行寫「提示：…」（點出關鍵觀念，不給答案），給卡住的學生先看提示再看詳解。

### 1. 找錯：哪一步開始錯

- 題幹逐行列出某位同學的作法（①②③…，用 `\n` 換行），或做成「步驟／算式／說明」三欄的 `table`。
- 選項把「錯在第幾步」和「該怎麼改、改完答案是多少」寫成同一句，例如「第②步錯：{-2(x-4)} 應為 {-2x+8}，答案是 {x=-6}」。只寫步驟編號的選項太好猜。
- 干擾選項：指向別的步驟、指對步驟但改法用了另一個易錯點、或「每一步都正確」。
- `check` 用 `statement`：每個選項寫成「改完的答案代回原式成立嗎」，例如 `"3(-6+1)-2(-6-4) = 5"`。SymPy 只驗得了答案，「錯在第幾步」要自己逐步核對。
- 層次：只要選出步驟算理解；要說明為什麼錯、怎麼改算評鑑（四級模式記為分析）。

### 2. 判斷＋理由

- 先下判斷（誰對、哪個大、夠不夠、可不可能），再給理由；**兩段都對才算對**。
- 選擇題寫法：選項把判斷和理由綁在一起。建議三個選項的判斷正確但只有一個理由正確，第四個選項判斷錯誤，這樣只猜判斷拿不到分。
- 非選寫法：小題直接要求「判斷並說明理由」，`rubric` 寫明理由錯最多 1 分。
- 錯誤理由要是學生真的會講的（來自易錯點、題庫 `trap`、觀念補強筆記），例如「根號相減就是根號內相減」「只看被減數比較大」。
- `check` 用 `statement`：理由能寫成算式就寫成敘述交給 SymPy；純文字理由填 `true`／`false`，並在詳解寫出判斷依據。

### 3. 反推缺少的條件

- 給出結果，反推題目少掉的那個數：{sqrt(12)+sqrt(□)=5sqrt(3)}，□ 是多少；已知方程式的解是 3，求係數。
- 強迫學生把步驟倒過來走一遍，適合「條件漏看」「題意誤解」的學生。
- `check` 用 `value` 搭配 `solve`：`{"kind":"value","expect":"k","solve":["sqrt(12)+sqrt(k)=5sqrt(3)"]}`。
- 干擾選項放「只做一半就停」「方向反了」的結果（例如 3、75）。

### 4. 多步推理

- 一題串兩個觀念：先化簡根式再代入乘法公式、先由面積求邊長再求對角線。
- 中間量不給；干擾選項放「只做完第一步」「第二步公式用錯」的結果。
- `check` 用 `value`，`expect` 寫完整計算或配 `solve`：`{"kind":"value","expect":"x^2+y^2","solve":["x=sqrt(3)+sqrt(2)","y=sqrt(3)-sqrt(2)"]}`。

## 信心勾選（有把握／沒把握）

- JSON 設 `layout.confidence_boxes: true`，題目卷每題選擇題後面多一行「□ 有把握　□ 沒把握」，學生選完答案就勾。
- 對完答案後分成四格：

| | 答對 | 答錯 |
| :-- | :-- | :-- |
| **有把握** | 已經會了 | **迷思**：心裡有一條錯的規則，自己不會發現。最優先補，記下來當下一輪的起點 |
| **沒把握** | **不穩**：會但沒信心，用同題位的變體再做一次 | 還沒學會：回觀念頁或例題，再練 |

- 練習時可以計分：有把握答對 ＋3、答錯 −2；沒把握答對 ＋1、答錯 0。誠實勾選比亂勾「有把握」划算，學生會開始注意自己到底會不會。段考正式計分不用這套。
- 給學生的一句回饋（至少 3 題才下結論）：有把握的題目答對不到七成 →「勾有把握之前先驗算一次」；沒把握的題目答對七成以上 →「你會的比自己以為的多」；有把握的題目九成以上都對 →「你很清楚自己會什麼」；其他 →「把握和結果大致一致」。

## 會考非選 0～3 分自評

非選小題加 `rubric`（四句，依序是 3、2、1、0 分），答案卷會印出來。通則：

| 分數 | 樣子 |
| :-- | :-- |
| 3 | 方法正確、過程完整、答案正確（有多個小題時每一小題都對） |
| 2 | 方法正確，過程大致完整，但有一處小錯：計算、單位、沒化成最簡，或少寫結論 |
| 1 | 只有部分關鍵步驟正確，或過程中有重大錯誤 |
| 0 | 空白、只寫答案沒有過程，或方法錯誤 |

- 每題都要把四級改寫成這一題的具體樣子（「算出對角線 14 公尺並和 14.5 比較」），不要只貼通則。
- 判斷＋理由的題目：判斷對、理由錯，最多 1 分。
- 自評流程：學生寫完 → 對照答案卷規準給自己打分，寫下卡在哪一級、為什麼 → 老師或家長覆核。自評和覆核差 2 分以上的題目，代表學生讀不懂規準，先講規準再講題。
- 已經寫好的單題規準範例（找錯、說明理由、多步計算，每級都寫成那一題的具體樣子）：有裝第二來源時用 `python3 ../math-concept-page/scripts/classroom_kit.py rubrics g8-2-2a` 看，涵蓋八上根式、畢氏與九上相似應用、圓。
- 官方的逐級評分指引在教材 repo 的 `會考題庫/data/essay_rubrics.json`（位置由 `content_repo.py path` 取得；心測中心著作，只供校內教學，不對外散布）。

## 間隔複習

- 每次練習後，依題目的 `topic` 統計每個題型錯幾題；信心勾選的迷思另外標記。
- 下一次開頭先複習**錯最多的 3 個題型**，每題換數字（用該題位的 `variants`，或 `--variant` 出的平行卷），約 3～5 分鐘，做完立刻對答案看詳解。
- 建議節奏：隔天一次、一週後一次、段考前再一次。同一題型連續兩次都對就移出清單；有迷思的題型排第一。
- 複習的成績另外記，不併進新單元的錯題統計，否則下次挑題會失真。
- 做法：從原本的 JSON 挑出那 3 個題位，存成一份小 JSON（`meta.exam_name` 寫「間隔複習」），用 `--variant` 選沒做過的那組數字，產出一頁就好。

## Gotchas

- 找錯題的題幹、表格不能先露出正確答案（例如最後一行就寫了正確的解）。
- 找錯題和判斷＋理由的選項很長，`make_exam_docx.py` 會自動排成一行一個選項；選項之間的長度差太多時，學生會用長短猜答案，盡量寫得一樣長。
- 一題只考一個卡點：找錯題的作法裡只放一個錯誤，否則「哪一步開始錯」會有兩種合理答法。
- 變體的難度要一樣：步驟數、數字大小、要不要約分都相同，不然信心勾選和間隔複習的統計會不準。
- 信心勾選只用在練習和小考；段考卷不要開 `confidence_boxes`。
AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_DIAGNOSIS_ITEMS_MD_0F85524B96

# math-practice-kit/references/exam-paper.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/references/exam-paper.md")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/references/exam-paper.md" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_EXAM_PAPER_MD_E118C9EF49'
# 段考試卷：命題、審題與 Word 輸出

這份檔案管「整份紙本考卷」：先規劃雙向細目表，再命題、驗算，最後用 `scripts/make_exam_docx.py` 一次產出題目卷與答案卷。生活情境非選題見 `context-questions.md`；找錯、判斷＋理由、反推、多步推理這類分析題，以及信心勾選、0～3 分自評、間隔複習，見 `diagnosis-items.md`。

改寫自 mathruffian-dot 的 jh-math-exam（MIT），版面與流程已改成本 skill 自己的固定腳本。

## 兩種用法

| 用法 | 什麼時候 | 產出 |
| :-- | :-- | :-- |
| 命題 | 要一份新的段考卷、複習卷、小考卷 | 題目卷＋答案卷（詳解、雙向細目表、逐題對照、答案分布） |
| 審題 | 使用者給一份現成考卷（文字、圖片或 Word） | 先在對話列逐題審查表；需要檔案時，把題目整理成同一份 JSON 再跑腳本，用答案卷後面的雙向細目表當審題結果 |

## 命題流程

1. **問清楚需求**（缺什麼就問，已講過的不重問）：年級、第幾次段考或用途、範圍（冊別與章節）、題型與題數、配分、總分、作答時間、難度或 Bloom 比例要不要自訂、用四級還是六級（見〈修訂版 Bloom 判準〉）。
2. **查課綱代碼與教材**，不憑記憶寫代碼（見〈查課綱與題庫〉）。
3. **排雙向細目表**：先決定每個章節（或學習內容）× 每個認知層次各放多少分，再開始寫題目。
4. **逐題命題**：每題同時寫好答案、詳解、單元、層次、課綱代碼。
5. **驗算每一題的答案與每個干擾項**：選擇題寫 `check` 欄位讓腳本用 SymPy 驗（見〈自動驗答案〉）；非選題和 `check` 寫不出來的題目，自己用 Python 驗算。干擾項要真的等於某個錯誤算法的結果。
6. **需要圖就畫圖**（見〈圖〉），轉成 PNG。
7. **寫 JSON**，先 `--check`，修到沒有 ERROR。
8. **產生 Word**，轉 PDF 看圖驗收（見〈驗收〉）。

## 查課綱與題庫

教材 repo 是唯讀資料；位置由 `../math-concept-page/scripts/content_repo.py path` 取得，下文的 repo 內路徑都相對於它。

```bash
CR=../math-concept-page/scripts/content_repo.py
python3 $CR curriculum --code S-8-6          # 學習內容或學習表現代碼的實際敘述
python3 $CR curriculum                       # 全部代碼與對應冊別章節
python3 $CR books                            # B1–B6 章節表
python3 $CR questions --code S-8-6 --book B3 --difficulty 中 --json   # 同代碼的題庫例題（JSON 陣列）
python3 $CR concepts --code N-8-1            # 觀念單元
python3 $CR notes --keyword 根式               # 觀念補強筆記（每單元的常見錯誤）
```

- **課綱代碼一律查表**：學習內容（如 `N-8-1`）與學習表現（如 `n-IV-5`）都要用 `curriculum --code` 確認存在，而且敘述真的對得上這一題。代碼存在不代表選對了；例如根式運算的學習表現是 `n-IV-5`，不是負數四則的 `n-IV-2`。產出時加 `--verify-codes` 讓腳本再核對一次。
- **第二來源（選用）**：`python3 ../math-concept-page/scripts/classroom_kit.py homework --code A-8-4 --json` 與 `quiz --section 3-2 --json` 找同一節的作業與選擇題（作業每題有學習內容與學習表現代碼；選擇題約一半附 SVG 圖），只涵蓋八上 1-1、2-2、2-3、3-1、3-2 與九上 1-4、2-1、2-2。一樣只當參考、換數字換情境，`source` 寫 `math-classroom-kit g8-3-2a q8` 這種小節加題位。
- **題庫只當參考**：用 `questions` 找同代碼的例題，看它考哪個觀念、難度怎麼定。`--json` 輸出一整個 JSON 陣列，用 `json.load` 一次讀完，不要逐行解析。題庫只有中繼資料與詳解，題目原文在 `img_path` 那張圖，需要時用讀檔工具看圖。命題時換情境、換數字、換問法；用到題庫時照〈出處〉寫在 `source`。
- **干擾項的來源**：題庫的 `trap` 欄位與 `notes` 列出的觀念補強筆記，記錄了學生在那個單元最常犯的錯。每個干擾項挑一種這樣的錯，算出那個錯誤答案。
- **題型骨架**：`會考題庫/data/templates_choice.json` 的 `meta` 列了選擇題的題幹骨架與選項規則；`會考題庫/命題模板/命題公式分析報告.md` 的〈八大題幹骨架〉〈選項與干擾項設計法則〉可以當選題型的選單。只看規則，不把模板內容貼進考卷或 skill。
- **不要碰**：repo 裡的 `卷子存檔`、`backup`、`apps_script`、`config`、任何學生作答或成績資料，也不要執行 repo 自己的腳本（有些要 API key）。

## 雙向細目表

- **列有兩種**，用 `meta.blueprint_rows` 切換：
  - `unit`（預設）：每題的 `unit`，也就是章節或單元名稱；有寫 `codes` 時多一欄學習內容代碼。
  - `codes`：學習內容代碼＋敘述（例如「A-7-3／一元一次方程式的解法與應用」）。敘述由腳本用 `content_repo.py curriculum` 查，要改寫列名用 `meta.code_names`。一題有好幾個代碼時歸在第一個代碼那一列，所以主要代碼放第一個。
- **非選題的小題可以各自標代碼**：在 `parts[]` 裡寫 `codes`、`perf`（例如 (1) 列式標 `A-7-2`、(2) 求解標 `A-7-3`），細目表照小題的配分歸列；小題沒寫就沿用大題的。
- 欄：目前層次模式的各層次（四級或六級），最右一欄小計。
- 格子：`分數(題數)`；非選題每個小題各算一題。最下面三列：合計、百分比、目標比例。
- 腳本自動加總，放在答案卷最後一頁（`--separate-blueprint` 則另存一份）。題目卷不出現層次與代碼。

## 修訂版 Bloom 判準（四級／六級）

修訂版 Bloom 原本是六級：記憶、理解、應用、分析、評鑑、創造。台灣國中段考的雙向細目表多半只用前四級，把評鑑、創造併進分析。

- **預設四級**（`meta.bloom_levels: 4`）。使用者明講「修訂版 Bloom」「六級」或要評鑑、創造欄時，改成 `6`，細目表的欄位跟著變成六欄。
- 四級模式下題目標了評鑑或創造，腳本會併入分析並 WARN。
- 判斷的是「學生要做什麼心智動作」，不是題目長短或難易。

| 層次 | 學生在做什麼 | 常見問法 | 例子 | 四級預設 | 六級預設 |
| :-- | :-- | :-- | :-- | :-- | :-- |
| 記憶 | 認出或說出定義、公式、名詞、符號 | 下列何者是…、寫出… | 哪一個是和的平方公式 | 10% | 10% |
| 理解 | 用自己的話說明意思、轉換表示法、比較異同、指出哪一步不一樣 | 下列敘述何者正確、依題意列式 | 把文字敘述改寫成方程式 | 20% | 20% |
| 應用 | 在熟悉的情境套用一個方法算出結果 | 求…、計算… | 給兩股長求斜邊 | 40% | 35% |
| 分析 | 拆解條件、看出量與量的關係、串起兩個以上觀念、逆向推回參數 | 若…則…之值 | 已知聯立方程式的解，反推係數關係 | 30% | 20% |
| 評鑑 | 依規則或標準下判斷，並說出理由 | 他說得對嗎？請說明、哪一個方案比較划算 | 找出別人錯在哪一步並說明理由 | （併入分析） | 10% |
| 創造 | 自己組出新的東西：題目、方程式、方案、作法 | 請設計…、寫出一個符合…的… | 自己編一個解為 −2 的方程式並驗算 | （併入分析） | 5% |

**容易混的分界**

- 記憶 vs 理解：照定義認出來（「下列何者是一元一次方程式」）是記憶；要說明為什麼、或把一種表示法換成另一種（「為什麼 √2＋√8 不能直接加成 √10」「把題意寫成算式」）是理解。
- 應用 vs 分析：題型熟、方法一看就知道是應用；要先自己拆解條件、決定用哪個關係才算得下去是分析。拿不準時問：學生只背熟公式做得出來嗎？做得出來就不是分析。
- 分析 vs 評鑑：找出條件之間的關係、推出某個值是分析；拿一個標準去判斷對錯或好壞並說明理由是評鑑。例如「小玲的過程哪一步開始錯」只要選出步驟屬理解，「找出錯在哪一步並說明理由」屬評鑑（四級模式記為分析）。
- 評鑑 vs 創造：判斷別人給的東西是評鑑；自己生出一個新的題目、方程式或方案是創造。

目標比例可在 `meta.bloom_target` 改；任一層次和目標差超過 10 個百分點，腳本會 WARN，先調題再交件。

## 題型與配分

**選擇題**

- 四個選項、只有一個正確答案；選項同型（都是數值或都是算式、單位一致）。
- 每個干擾項對應一種可預測的錯誤（符號錯、漏最後一步、定義誤用、比例倒置、單位沒換、邊界處理錯等），在詳解裡寫出每個干擾項是怎麼錯出來的。
- 數值選項由小排到大；不用「以上皆是」「以上皆非」。
- 全卷正解字母大致平均（各字母題數相差不超過 1），而且不連續兩題同一個字母。腳本會檢查並列出答案序列；要調整時連選項內容一起換位置。

**非選擇題**

- 每大題分成 (1)(2)…小題，每小題標配分，要學生寫過程。
- 小題由淺到深，後一小題可以用前一小題的結果（題目寫「承(1)」）。
- 最後一大題建議放情境應用（應用或分析層次），寫法見 `context-questions.md`。
- 要給學生自評時，小題加 `rubric`（四句，依序是 3、2、1、0 分的描述），答案卷會印出來，寫法見 `diagnosis-items.md`。

## 自動驗答案（`check` 欄位）

選擇題加 `check`，`make_exam_docx.py` 每次執行（含 `--check`）都會交給 `scripts/check_items.py` 用 SymPy 驗；驗不過就停下來，不出檔。沒有 `check` 的選擇題會 WARN「未自動驗證」，要自己驗算後才交件。四種寫法（完整說明在 `check_items.py` 開頭）：

| kind | 用在 | 寫法 | 驗什麼 |
| :-- | :-- | :-- | :-- |
| `value` | 算出一個值 | `{"kind":"value","expect":"sqrt(12)+sqrt(27)"}`；有方程組加 `"solve":["2a+b=7","a+2b=8"]` | 正解的值等於 expect，另外三個不等於，四個值兩兩不同 |
| `form` | 化成最簡根式 | `{"kind":"form","expect":"sqrt(72)"}` | 正解等於 expect 而且是最簡；誘答可以同值但不能也是最簡 |
| `statement` | 下列何者正確 | `{"kind":"statement","claims":[["sqrt(2)*sqrt(8)","4"],"sqrt(2)+sqrt(8) = sqrt(10)",…]}` | 四個敘述剛好一個為真，就是正解 |
| `relation` | 比大小 | `{"kind":"relation","a":"3sqrt(2)","b":"2sqrt(3)","means":["<","=","無法比較",">"]}` | 依真實大小，代表那個關係的選項剛好一個，就是正解 |

- `values` 省略時腳本直接把選項文字換成算式，所以印出來的和驗的是同一個東西；選項有中文時才另外寫 `"values": [...]`（照 A–D 順序）。
- 字母當未知數，所以 `(a+b)^2` 和 `a^2+2ab+b^2` 會被判定相等；找錯題的每個選項寫成一個敘述（例如「第一步應為 2^13」寫成 `"2^10*2^3 = 2^13"`）。
- 負例在 `assets/exam-sample-check-fail.json`（三題故意寫錯，跑 `--check` 應該 exit 1）。

## 一個題位、三題同型換數字

一個題位是「同一個觀念、同一種問法」；同一題位準備 3 題，只換數字（必要時換情境），干擾項沿用同一套錯法。用途：平行卷（補考、前後測）、練習、間隔複習。

- JSON 寫法：原題當第 1 題，`variants` 再放 2 題。每個變體寫自己的 `stem`、`options`、`answer`、`solution`、`check`；單元、層次、代碼、配分沿用原題。非選題的變體用 `parts` 依序覆蓋各小題的 `text`、`answer`、`solution`。
- 換數字的原則：難度相同（步驟數、數字大小、是否要約分都一樣），答案不要剛好是好認的整數而原題不是；每個變體都要有 `check`，腳本會連變體一起驗。
- `topic` 寫題型名稱（例如「根式加減」），答案卷標籤會印出來，間隔複習時用它統計哪幾個題型錯最多。
- 出平行卷：`make_exam_docx.py exam.json --variant 1`（或 2），每個題位換成第 1（或 2）個變體，檔名加「_變體1」；變體不夠的題目沿用原題並 WARN。

## 出處

`source` 只印在答案卷，寫短，讓老師一眼看出這題和題庫的關係。題號用 `content_repo.py questions` 給的 `id`：

| 寫法 | 什麼時候 |
| :-- | :-- |
| `題庫 113-05` | 原題照用（只在使用者要求用原題時） |
| `改編自 113-05` | 同一個骨架，換了數字、情境或問法 |
| `自編（誘答參考 HL112-04 的 trap）` | 題目自己出，干擾項參考題庫某題的 `trap` |
| `自編（誘答參考觀念補強：根式的運算）` | 干擾項參考觀念補強筆記 |
| `自編` | 完全自己出 |
| `自編（情境為自編）`、`自編（素材：<網站名>，查於 YYYY-MM-DD）` | 情境題，見 `context-questions.md` |

- 控制在 40 字內；超過時腳本會 WARN。答案卷裡標籤、課綱、出處各占一行，太長只會換行，不會把標籤擠爛。
- 網址等長資料寫在詳解最後一行，不放 `source`。

## 審題檢核清單

逐題確認，命自己的題和審別人的卷都用這份：

1. 答案正確，而且只有一個正確選項（每個干擾項都實算過，確定不會也對；選擇題盡量寫 `check` 交給 SymPy）。
2. 題幹不需要猜：條件夠、沒有多餘的歧義、單位清楚。
3. 題目標的層次和實際要做的事一致（照上面的判準）。
4. `unit` 與課綱代碼都查過，代碼敘述對得上。
5. 干擾項各自對應一種常見錯誤，不是隨便湊的數字。
6. 題幹說「如圖」就一定附圖，圖上的標記和題幹一致；圖不依比例時要寫明。
7. 數學式都用大括號標記，沒有直接打 ²、√ 這類字元。
8. 全卷：總分、各層次比例、各章節分量、正解字母分布都合理。
9. 題目卷沒有洩題：不能出現答案、詳解、層次名稱（腳本產出後會掃描並 WARN）。

審題時在對話先列一張表：題號、20 字內題目摘要、單元、判定層次、判定理由，表下寫統計（各章節分數、各層次占比與目標差距）和有問題的題號與原因。

## 數學標記

題目、選項、詳解、表格、圖說裡的數學式都寫在大括號中，腳本轉成 Word 原生方程式：

| 寫法 | 結果 | 寫法 | 結果 |
| :-- | :-- | :-- | :-- |
| `{frac(3,4)}` | 分數 | `{x^2}`、`{x^{n+1}}`、`{10^(-3)}` | 上標 |
| `{sqrt(12)}`、`{sqrt[3](8)}` | 根號、三次方根 | `{x_1}` | 下標 |
| `{cases(2x+y=7; x-y=1)}` | 聯立式（左大括號，分號分列） | `{abs(x-3)}` | 絕對值 |
| `{bar(AB)}` | 線段 | `{arc(AB)}` | 弧 |
| `{angle C=90deg}` | ∠C＝90° | `{tri ABC}`、`{bar(AB) perp bar(CD)}`、`{bar(AB) parallel bar(CD)}` | △、⊥、∥ |
| `{a*b}`、`{a div b}` | ×、÷ | `{x<=3}`、`{x>=3}`、`{x!=3}` | ≤ ≥ ≠ |

- 一般文字裡的簡單算式（例如 2x＋3＝7）可以不標，但變數要斜體、要和其他式子一致時就標。
- **題幹、選項、表格格子都可以用 `\n` 換行**：「找出哪一步錯」這類題目可以把步驟逐行列在題幹裡（每步一行，自動對齊題號後的縮排），或做成 `table`（步驟／算式／說明三欄）。
- 大括號裡的中文用雙引號包起來（`{"公分"}`）；純文字要印出大括號寫 `\{`、`\}`。
- 完整語法與符號名稱寫在 `scripts/make_exam_docx.py` 開頭說明。

## 圖

幾何圖用觀念教學頁的畫圖工具（主版本在那邊，這裡只呼叫）：

```bash
python3 ../math-concept-page/scripts/geometry_renderer.py fig-spec.json figs/   # 輸出 SVG 與 manifest.json
python3 ../math-concept-page/scripts/svg_to_image.py figs/q6.svg figs/q6.png
```

- 圖形種類與參數看 `../math-concept-page/references/geometry.md`；範例規格見 `assets/exam-sample-geometry.json`。
- 三角形可用 `config.vertices`（`{"A":[x,y],…}`，y 向下）指定座標，讓邊長比例和題目一致；不指定時是固定範本形狀，邊長標籤不會改變比例。
- 試卷單張圖的畫布約 280×220，兩圖並排約 200×160；放進 Word 的寬度用 `figure.width_cm`（4.5～6 公分）。
- 先開 PNG 看過標籤位置與題幹一致，再寫進 JSON。

## 產生 Word

```bash
source ~/.config/agent-tools/python-tools.env
python-tools-python scripts/make_exam_docx.py exam.json --check                 # 只檢查
python-tools-python scripts/make_exam_docx.py exam.json --out-dir <輸出資料夾> --verify-codes
python-tools-python scripts/make_exam_docx.py exam.json --out-dir <輸出資料夾> --variant 1   # 同型換數字的平行卷
python-tools-python scripts/check_items.py exam.json                             # 只驗選擇題答案
```

- JSON 格式寫在腳本開頭說明，可直接複製 `assets/exam-sample.json` 改。`figure.path` 相對於 JSON 所在資料夾。`layout.confidence_boxes: true` 會在每題選擇題後印「□ 有把握　□ 沒把握」（用法見 `diagnosis-items.md`）。
- 輸出 `<stem>_題目卷.docx`、`<stem>_答案卷.docx`；檔案已存在時腳本停下來（exit 2），確定要蓋掉才加 `--force`。
- 產出放專案 `100_Todo/projects/<任務名>/`（使用者指定別處就照指定），不要留在沙盒。

**版面規格（腳本已內建）**：A4 直式、邊界 1.8 公分、中文標楷體＋英數字 Times New Roman 12 pt、方程式 Cambria Math；第一行標題（學年度、學期、年級科目、考試名稱，太長自動縮小字級），第二行卷別（題目卷／答案卷（教師用）），第三行範圍、作答時間（`meta.time_minutes`）與滿分，題目卷另有年班、座號、姓名欄；大題標題自動寫「每題 X 分，共 Y 分」；選擇題題號懸掛縮排，選項依長度自動排成一列 4 個、2 個或 1 個；非選小題後留空白行；頁尾「第 x 頁／共 y 頁」。

## 驗收

1. 字型：轉圖前先確認 docx 用到的字型電腦上有沒有（有字型檢查工具就逐檔跑；本環境的工具與替代對照見 `video-processing-automation` 與 `{{SYNC_ROOT}}/knowledge/文件轉圖字型.md`，公開版沒有這兩個也沒關係，用 `fc-list` 查即可）。macOS 沒有標楷體，轉圖時會換成 BiauKaiTC；正式檔保留「標楷體」字型名，不改。
2. `soffice --headless --convert-to pdf <docx>`，再 `pdftoppm -png -r 80 <pdf> <前綴>`，用讀檔工具逐頁看。
3. 重點看：分數、根號、聯立式大括號、線段上橫線、括號是否正常；有沒有方框缺字或「¿」；表格有沒有被擠成好幾行；圖和題目有沒有分到兩頁。
4. 題目卷沒有答案、詳解、層次名稱；答案卷有答案表、每題詳解與雙向細目表。

## Gotchas

- 「下列何者正確」的選項如果只有字母（例如 a²＋b²＝c²），SymPy 會把字母當未知數，無法判斷真假：在 `check.claims` 改寫成一組代入真實數字的敘述（例如邊長 3、4、5），並在答案卷註明「以 3-4-5 代入驗證」。
- 字型檢查工具要逐檔執行；對整個資料夾跑時抓不到 docx，會誤報用了 0 種字型。
- **`check` 驗的是選項文字本身**：沒寫 `values` 時直接拿選項換算，選項裡有中文、單位或「無法比較」這類字就會報錯，這時要寫 `values` 或改用 `statement`／`relation`。`form` 的「最簡」也是看選項的寫法（`sqrt(72)` 不是最簡、`6sqrt(2)` 是），所以不要先把選項化簡過再填。
- **SymPy 讀算式時內部會執行 eval**：`check` 只放自己寫的算式，腳本也只允許數字、英文字母與運算符號，別把外來文字直接貼進去。

- **python-docx 的 `font.name` 只設英數字型**，中文會落到預設字型；腳本已在 docDefaults 與 Normal 樣式補 `w:eastAsia`。自己改腳本時不要拿掉。
- **固定行距會切掉分數與聯立式**；腳本用 1.2 倍行距，不要改成固定值。
- **純文字裡不要直接打 ⁴～⁹、√、∼、≈**：微軟正黑體等中文字型缺這些字，轉 PDF 會變方框。改用大括號標記，交給方程式字型畫。
- **方程式片段以 =、<、>、≤、≥、≠、×、÷ 開頭或結尾時**，LibreOffice 會在那裡畫一個「¿」並吃掉該符號（實測）。腳本會自動把這類符號移到片段外；寫詳解的連等式時照常寫 `{=frac(2,3)}` 即可。
- **括號不要用 Word 的分隔符號物件（m:d）**：LibreOffice 會把它畫成細長直線（實測）。腳本的圓括號、方括號都輸出成一般字元，只有絕對值和聯立式的大括號用 m:d，看圖時特別確認這兩種。
- **弧的記號**：用重音物件放弧字元時，LibreOffice 會畫成撇號；腳本改用 Word 的 overparen（groupChr），LibreOffice 上弧線偏小，Word 會拉長蓋住字母。
- **python-docx 不能插 SVG**：SVG 一律先用 `../math-concept-page/scripts/svg_to_image.py` 轉 PNG（依序試 cairosvg、rsvg-convert、Playwright Chromium、LibreOffice）。
- **LibreOffice 無頭模式不讀 `~/Library/Fonts`**，只讀它自己的使用者字型資料夾；標楷體能顯示是靠那裡的替代規則。轉出來的樣子以 BiauKaiTC 為準，Word 上會是真正的標楷體，排版可能略有差異。
- **LibreOffice 的方程式字型和 Word 不同**（它用自己的數學字型），字母間距、大括號粗細會略有差異；需要正式付印時在 Word 開一次確認。
- **表格要固定欄寬**，不然 LibreOffice 會把窄欄擠到一格斷成好幾行；腳本的雙向細目表、答案表、資料表都已固定欄寬，課綱代碼一格一行，避免在連字號處斷開。
- **表格裡的方程式不會折行**：LibreOffice 把每個方程式當成一個物件，欄太窄就直接截掉（實測只顯示到「3(x+1)−2(x−」）。腳本估欄寬時括號、根號、分數都照實際畫出來的寬度算，方程式欄不會小於最寬的算式；整張表放不下時會 WARN，這時把長算式拆成多列。
- **頁數不要手填**：頁尾用 PAGE／NUMPAGES 欄位，Word 與 LibreOffice 都會自己算。
- **不要事後再用文字比對去插圖**（原始做法靠段落開頭「N.」定位，題號格式一變就插錯位置）；圖寫在題目的 `figure` 裡，腳本當場插在題幹後面。
AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_EXAM_PAPER_MD_E118C9EF49

# math-practice-kit/references/game-design.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/references/game-design.md")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/references/game-design.md" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_GAME_DESIGN_MD_484771873D'
# 教學遊戲設計原則與單人模板選擇

本檔路徑一律相對於 skill 資料夾（`math-practice-kit/`）。改寫自 math-game-templates 的設計規範（MIT, mathruffian-dot），只保留單人、離線可用的部分。

## 1. 先定位：這個遊戲在教學裡做什麼

| 身分 | 什麼時候用 | 數學在遊戲裡的角色 |
|---|---|---|
| 發展活動（理解） | 正在學、剛看完例題，第一次自己做 | 數學是遊戲的引擎：不會那個數學動作，遊戲就推不動 |
| 形成性評量（練習） | 學完一段，想知道哪裡還不穩 | 數學是關卡：每一題都在收集「卡在哪」的證據 |

遊戲配合教學，不是單元結束後的獎勵，也不取代講解。做完一局，孩子和大人都要看得到「錯在哪一類」。

**沒辦法問使用者「要練習還是要理解」時**，照需求自己判斷，並在回報裡寫明判斷和理由。判斷線索：

- 需求提到「剛教」「第一次」「搞懂」「為什麼」「步驟」→ 理解，選讓孩子自己組出關係的模板（T3、T7、坐標平面）。
- 需求提到「複習」「考前」「熟練」「抓錯」「多做幾題」→ 練習，可以用小遊戲或關卡較多的模板。
- 線索互相衝突或完全沒有：先做理解用的版本，因為它同時能收集錯誤；回報時說明可以再加一個練習用的小遊戲。

## 2. 核心原則：孩子的數學動作就是遊戲操作

好的教學遊戲，孩子按下去、拖過去、串起來的那一下，本身就是一個數學判斷。

- 拖卡片進算式空格＝決定哪一項要變號、哪兩個數要相乘（step-board）。
- 在盤面串數字＝自己組出兩個相等的比（chain-match）。
- 在坐標平面點一個格點＝決定 x 往哪走、y 往哪走（coord-plane）。

反例：答對才能擲骰、開寶箱、射氣球。數學只是入場券，孩子學到的是「趕快答完去玩」。主題與獎勵要跟數學綁在一起，不用金幣、抽獎換分數。

拖拉的必須是解題過程，不只是最後答案：配置已知與未知量、列等式或比例、代入、化簡。把選擇題選項改成「拖到答案格」不算建構。每一步只留 1～3 個關鍵操作；已知數字、重複的約分可以直接顯示成鷹架，但關鍵中間量（先合成的全長、外項積那一行）不可以省掉，否則孩子得離開遊戲拿紙筆補算。

## 3. 兩問檢驗（每次設計完都要過）

1. **把數學拿掉，還玩得下去嗎？** 玩得下去，代表數學只是裝飾，回頭改機制。
2. **遊戲裡的動作，和「學會了」的證據是同一件事嗎？** 目標是「自己列出比例式」，遊戲卻只要「從四個比例式挑一個」，這是層次錯置（辨認低於建構），也要改。

例外：八型小遊戲（選擇、是非、配對、估一估…）本來就是把評量做成遊戲，第一問一定答「玩得下去」；這時第二問改成「題目和誘答是否對準學習目標與真實誤解」，定位寫「學完後的形成性檢核」。第一版被兩問擋下來很正常，改兩三輪才定案是常態。

## 4. 回推步驟：從目標往回推，不從好玩往前推

依序回答八題，寫成一頁設計說明（放專案工作資料夾，例如 `100_Todo/drafts/<任務名>/DESIGN.md`）。前四題決定遊戲對不對，後四題才是實作。

| 步 | 要回答 | 寫下來的內容 |
|---|---|---|
| 1 目標 | 孩子玩完要會什麼？ | 一句「學生將能…」；課綱代碼不確定就寫「待查」 |
| 2 證據 | 看到什麼行為才算會？記成什麼欄位？ | 可觀察的動作，各對應一個事件 `kind` 與 `payload` 欄位 |
| 3 機制 | 把那個行為直接變成遊戲操作 | 遊戲動詞、兩問檢驗的結果與理由 |
| 4 誤解 | 這個單元最常見的 3～5 種錯？ | 每種錯：英文代碼、誘答或規則、一句診斷回饋 |
| 5 回饋計分 | 對錯怎麼立刻看見？分數給什麼？ | 即時回饋、高層次行為加分、錯誤有代價但有退路 |
| 6 鷹架 | 卡住時怎麼幫？ | 表徵由具體到抽象；三層提示（方向→關鍵關係→幾乎給答案） |
| 7 使用情境 | 何時、多久、在什麼裝置上玩？ | 例如睡前 10 分鐘、iPad 直拿、一局 3～5 分鐘 |
| 8 留痕 | 玩完留下什麼？下次怎麼用？ | 本機事件、誤解次數、首次正確率；匯出給診斷（第 8 節） |

## 5. 誤解代碼怎麼設計

誤解代碼是骨架：誘答、診斷回饋、結算統計、匯出的誤解紀錄都靠它。

**先找真實的錯，不要自己想像。** 用觀念教學頁的查詢工具（唯讀）讀教材 repo 裡的教學內容：

```bash
python3 ../math-concept-page/scripts/content_repo.py concepts --keyword 畢氏 --json        # 一個 JSON 陣列：每個觀念的 brief、explain（含常見錯誤）、questions
python3 ../math-concept-page/scripts/content_repo.py notes --keyword 一元一次方程式         # 只印出觀念補強筆記的路徑，要打開那些 .md 讀
python3 ../math-concept-page/scripts/content_repo.py questions --code A-7-3 --json         # 一個 JSON 陣列，預設最多 20 題（--limit 調整）：solution、steps、trap
python3 ../math-concept-page/scripts/content_repo.py slides --book B2 --keyword 最常錯     # 找複習簡報裡「最常錯」那一頁（輸出像 複習網站/ch4.js#9），再用 content_repo.py slide 複習網站/ch4.js#9 印出那一頁的文字；不要用 require 或 node 執行教材 repo 的檔案
```

- 可以讀的是教學內容：觀念、題目與詳解、觀念補強筆記（`notes` 列出的 Markdown）、複習簡報。`books` 可以先查哪一冊、哪一章在哪個簡報資料夾。
- 不讀學生資料、作答紀錄、考卷存檔、備份、設定檔或 Apps Script；也不執行那個 repo 的腳本。
- 查到的內容只拿來設計，不要整段複製進 skill 或遊戲檔。
- 有裝第二來源 `math-classroom-kit` 時（八上根式、畢氏、因式分解、十字交乘，九上相似應用、圓），`python3 ../math-concept-page/scripts/classroom_kit.py lesson <小節>` 的「錯誤分析」頁與 `rubrics <小節>` 的評分備註，列的都是學生實際會寫錯的地方（用法見 `../math-concept-page/references/content-sources.md`〈第二來源〉）。

**代碼的寫法：**

- 穩定的英文蛇形命名，看名字就知道是哪種錯：`sign_not_flipped`、`frac_inverted`、`xy_swap`、`reversed`。
- 不放數字或題目內容；同一種錯在不同題目用同一個代碼，統計才不會碎成一堆單筆。
- 給孩子的回饋句可以帶實際數字，但分群一律用代碼。每個代碼都要有中文名稱。
- 一個誘答只對準一個誤解；隨機 ±1 的干擾沒有診斷價值。一個單元 3～5 個代碼就夠。

**兩個單元的現成代碼池**（整理自 MIT 授權的 `math-game-templates` 拔河遊戲範例題庫，說明以自己的話重寫）。一次只挑這份練習真的會考到的 3～5 個，不要整池搬進一個遊戲：

| 單元 | 代碼 | 學生做了什麼 |
| :-- | :-- | :-- |
| 八上 多項式除法 | `quotient_degree` | 商的次方沒有相減（或相加了） |
| | `partial_division` | 除以單項式時只除了其中幾項 |
| | `self_division_zero` | 同一項自己相除得 1，卻當成 0 漏掉 |
| | `subtraction_sign` | 直式相減時，乘回來的那一列沒有整列變號 |
| | `missing_zero_term` | 被除式缺的次方沒補 0，直式欄位對歪 |
| | `degree_alignment` | 降冪排列或補 0 的位置放錯 |
| | `remainder_degree` | 餘式次數還不小於除式就停了 |
| | `remainder_must_zero` | 以為一定要除到餘式是 0 |
| | `remainder_coefficient` | 用係數大小決定要不要繼續除 |
| | `remainder_divided` | 把餘式再除以除式，寫成分數掛在商後面 |
| | `quotient_coefficient` | 只除了文字部分，係數沒除 |
| | `division_sign` | 係數相除時把正負號弄反 |
| | `identity_structure` | 把「除式×商式＋餘式＝被除式」的關係寫錯 |
| | `identity_roles` | 被除式和除式放反 |
| | `remainder_as_quotient` | 把餘式直接併進商式 |
| | `expansion_error` | 驗算時乘開除式×商式，合併同類項出錯 |
| | `procedure_order` | 長除法「求商、乘回、相減」的順序亂掉 |
| 七上 比與比例式 | `ratio_reversed` | 比的前後項顛倒，把 a:b 當成 b:a |
| | `ratio_difference` | 比值用相減算 |
| | `notation_confusion` | 把「:」看成小數點或把兩數並排 |
| | `unequal_scaling` | 前項、後項乘或除了不同的數 |
| | `additive_scaling` | 前後項加減同一個數，以為比值不變 |
| | `cross_multiply_wrong` | 比例式交叉相乘配錯對 |
| | `additive_reasoning` | 用「多幾個」的加法關係取代倍數關係 |
| | `fraction_ratio` | 分數的比化簡時算錯 |
| | `part_whole` | 部分量和全部量搞混 |

原題庫的寫法也值得照做：每個誘答同時寫代碼和一句給學生看的診斷句，句子帶這一題的實際數字並指出正確的那一步（例如「第一輪相減是 5x − 2x，乘回的 +2x 要變號」）。

## 6. 回饋、計分與鷹架

- 回饋要說出「錯在哪一類、為什麼」，最好讓孩子看見數學本身：標紅錯的空格、把鏈標紅並說出哪一組比不相等、在坐標平面上標出點錯的位置。
- 分數付給高層次行為：獨立完成、長鏈、連續一次成立、少用提示；不付給手速或運氣。
- 錯誤要有小代價（扣一點分、連擊歸零），但永遠有下一步：每題有最低分、可重試、有提示。
- 三層提示：①策略方向 ②關鍵關係或位置 ③幾乎給出答案。用到哪一層要記下來。
- 區分「系統替孩子填的」和「孩子自己做的」：鷹架顯示的數字不算證據。

**設計模式：先分角色，再列式（分數與比例應用題）。** 文字題最常見的卡關是分不出誰是總量、誰是每一份。做法是把「找角色」變成第一個操作：題目裡的數字做成卡片，孩子先把它們拖到「總量」「每份量」「份數」的位置上，系統檢查角色對了，才進入列式。角色放錯本身就是一種誤解（例如 `role_swap`：把每份量當總量，會寫成除法顛倒）。這個模式可以直接用 step-board 實作：第一步的空格就是三個角色。

## 7. 單人模板怎麼選

```
這個重點的「數學動作」最像哪一種？
├─ 有固定解題步驟可拆（移項、代入、直式、約分、比例求量） ………… T3 拖拉解題板（step-board）
│     └─ 想練「這一步該用什麼規則」 ……………………………………… step-board 加 ?mode=rule（先選規則、再填下一行）
├─ 在一堆小單位裡找出並串成成立的關係（比例、等值分數、因數…） …… T7 盤面連線消除（chain-match）
├─ 坐標、描點、方程式的圖形、交點 …………………………………………… 坐標平面（coord-plane，含單人座標軍艦棋）
├─ 規則固定、解可由系統驗證、適合慢慢想（對稱、三視圖、拼圖） …… T5 單人闖關解謎（已有範例：`radical-make` 根式湊數、`cipher-quest` 密碼關；新題材照 `solo-puzzle.md` 寫）
├─ 只想快速檢核一個重點、題目量少、明天就要用 ……………………… 八型小遊戲中的六型基本題（單檔 HTML）
└─ 上課前 2～3 分鐘暖身、開放討論或估算感 ………………………………… 暖身兩型：哪一個不一樣、估一估
```

| 模板 | 適合 | 不適合 | 參考 |
|---|---|---|---|
| step-board | 例題後第一次獨立做同類題；過程比答案重要 | 沒有步驟可拆的記憶題 | `references/step-board.md` |
| chain-match | 學過一組關係後的熟練與辨別，一局 3 分鐘 | 只能辨認不能「串出來」的關係 | `references/chain-match.md` |
| coord-plane | 七下坐標與二元一次方程式的圖形；10 種關卡＋軍艦棋 | 需要畫曲線或精確作圖 | `references/coord-plane.md` |
| T5 單人闖關 | 自學、暖身、補救；有可驗證解 | 題目無法自動驗證 | `references/solo-puzzle.md`；範例 `radical-make.md`、`cipher-quest.md` |
| 十字交乘 | 八上因式分解的程序練習 | 不是二次三項式的因式分解 | `references/cross-factor.md` |
| 八型小遊戲 | 一個重點一個小遊戲；記憶、理解、迷思澄清、暖身 | 要評量建構能力 | `references/minigames.md` |

**範本已有的內容先用，不要重寫。** step-board 內建 `linear-equation`（七上一元一次方程式：移項、合併、係數化為 1）、`proportion`（比例式求未知數）、`poly-division`（八上多項式除法）；chain-match 內建 `math/ratio`（比例式）；coord-plane 的 10 關涵蓋七下第 2 章大部分內容。需求和內建題型一致時，從內建內容改（數字範圍、提示用語、誤解代碼、拿掉用不到的步驟），並在 `?content=` 指定它；只有題型不同（例如去括號、分數方程式、聯立方程式）才另寫新內容。判斷不了時，先打開內建內容檔看它的步驟拆法和 `kinds`，和需求逐條對照。

建立方式都一樣：`python3 scripts/new_game.py <範本> <目的地> --slug <代碼>`；同一個網站再加遊戲用 `--add`。目的地放專案工作資料夾（例如 `100_Todo/projects/<任務名>/`），不要放在 skill 資料夾裡。

## 8. 練習 → 診斷閉環

1. 遊戲用 `shared/backend.js` 的 `logEvent` 寫本機事件；作答事件帶 `ok`（或 `correct`）、`err`（或 `kind`）、`item`、`step`、`errLabel`。
2. 網站根目錄的 `my-log.html` 讀同一個網址來源底下所有遊戲的事件，依「遊戲 × 誤解代碼」統計次數與首次正確率，按鈕匯出 `我的誤解紀錄-<日期>.json`。
3. 八型小遊戲是單檔，結算畫面有「下載本次誤解紀錄（JSON）」，格式相同；和遊戲放在同一個網站時，my-log 也看得到它們。
4. 匯出的 JSON 交給診斷流程，決定下一輪要補的觀念與要出的題。格式與欄位定義在 `references/mistake-log.md`。

## 9. 驗證與共通踩坑

- 每個遊戲都要跑 `node --test` 與瀏覽器檢查 `scripts/check_game.py`（截圖桌機與手機寬、確認本機模式、觸發誤解）。打包單檔版也要用它檢查一次。
- step-board、chain-match、coord-plane 是 ES modules，雙擊 `file://` 開會整頁空白；用 `python3 -m http.server` 開，或用 `scripts/bundle_single.py` 打包成單一 HTML 給孩子雙擊。伺服器版改了要重新打包，打包檔不要手改。小遊戲本來就是單檔。
- 每個新遊戲都要有自己的代碼（`GAME_ID` 或 `GAME.id`），代碼相同的遊戲會共用紀錄與進度；`new_game.py` 會自動改。
- 本機資料只在那台裝置、那個瀏覽器、那個網址來源裡。`localhost:8000` 和 `127.0.0.1:8000` 是兩個來源，換連接埠也是；固定用同一個網址開遊戲和 my-log。事件最多留 3000 筆（同一個來源共用）。
- 預設用暱稱登入；要用「班級-座號」加 `?ns=class`。
- iPhone／iPad 上連續觸控拖曳會讓 WebKit 記憶體吃緊：新遊戲一律提供點選操作（chain-match 在 iOS 預設點選，step-board 拖拉與點選都行，coord-plane 只用點選）。
- 拖曳要用 Pointer Events；放開、取消、失焦、重畫都要清掉拖影；拖完瀏覽器補發的那一次 click 不能把卡片取回。
- 依資料變化重畫畫面，不要用「某區塊有沒有顯示」決定要不要重畫。藏起來的大圖仍會佔記憶體，圖片依顯示尺寸兩倍輸出就好。刪檔前先全文搜尋檔名。
- 數學記號要精確：線段上橫線、△、∠ 與頂點順序、分數上下排、平方用上標、坐標先寫 x 再寫 y。
- 需要靜態幾何圖時用 `python3 ../math-concept-page/scripts/geometry_renderer.py <spec.json> <輸出資料夾>` 產生 SVG；不要放教材原圖。遊戲裡只放改寫過的題目與必要數字；身分只用暱稱或「班級-座號」。
AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_GAME_DESIGN_MD_484771873D

# math-practice-kit/references/minigames.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/references/minigames.md")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/references/minigames.md" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_MINIGAMES_MD_11DB31D349'
# 八型小遊戲：一個重點一個單檔 HTML

路徑相對於 skill 資料夾。前六型的題型概念參考 teaching-minigames（MIT, mathruffian-dot），兩型暖身的想法參考 math-classroom-kit 的暖身活動（MIT, Health Classroom Kit / Math Classroom Kit contributors）；範本程式與範例題目都是重寫的，原本的 GitHub 發佈流程與線上 QR Code 服務都拿掉了。

範本在 `assets/minigames/`：`mcq.html`、`fill.html`、`match.html`、`tf.html`、`order.html`、`memory.html`，暖身 `odd.html`、`estimate.html`。每個都是單一檔案、CSS／JS 內嵌、不連外部網址，可以直接雙擊用 `file://` 開。手機直拿可用，按鈕至少 48px，支援深色模式。

## 流程

1. 從教材整理重點清單：一個重點＝一個可以獨立檢核的知識單元，一份教材通常 3～10 個。先給使用者確認。
2. 每個重點挑一型（下表），各做一個檔案。
3. 找真實誤解寫成代碼（`references/game-design.md` 第 5 節），例如：
   ```bash
   python3 ../math-concept-page/scripts/content_repo.py concepts --keyword 平方根 --json
   python3 ../math-concept-page/scripts/content_repo.py questions --code <課綱代碼> --json   # JSON 陣列，預設 20 題
   ```
   `trap` 欄位與詳解步驟最適合改寫成誘答；只拿來設計，不整段複製題庫或筆記。
4. 複製範本：`python3 scripts/new_game.py <型> <目的地>/<檔名>.html`（`--slug` 省略時用檔名當代碼）。
5. 只改檔案裡「題目資料區」的 `GAME` 物件。
6. 照驗收清單檢查，並跑 `python3 scripts/check_game.py <檔名>.html`。

## 怎麼挑類型

| 重點的性質 | 類型 | 檔案 | 數學上的用法 |
|---|---|---|---|
| 概念辨別、選出正確的下一步 | 選擇題 | `mcq.html` | 每個錯誤選項都是一個誤解 |
| 要自己寫出數值或式子 | 填充題 | `fill.html` | 計算結果、公式填空；可接受多種寫法 |
| 兩組東西一一對應 | 配對題 | `match.html` | 式子↔展開、圖形↔性質；加誘答卡 |
| 常見迷思要澄清 | 是非題 | `tf.html` | 錯的敘述就是迷思本身 |
| 步驟或先後順序 | 排序題 | `order.html` | 解題步驟、運算順序、作圖步驟 |
| 成對的記憶與辨識 | 記憶翻牌 | `memory.html` | 因式分解、等值寫法；加陷阱組 |
| 開放討論、看出多種性質 | 哪一個不一樣？ | `odd.html` | 四張卡每張都有成立的理由，沒有標準答案 |
| 數感、估算、單位 | 估一估 | `estimate.html` | 容許誤差的數值題，數線顯示差多少 |

前六型屬於「把評量做成遊戲」，以記憶與理解為主，適合學完後的形成性檢核；兩型暖身適合上課或寫作業前 2～3 分鐘。要練建構（自己列式、自己組關係），改用 step-board、chain-match 或 coord-plane。同一份教材可以混用不同類型。

## 資料怎麼填

共通欄位：`id`（這台裝置記紀錄用，每個檔案要不同）、`title`、`intro`、`misconceptions`（代碼→中文，結算時統計，也寫進匯出的誤解紀錄）。

| 類型 | 題目欄位 |
|---|---|
| 選擇題 | `questions: [{ q, options: [{ text, ok:true } 或 { text, err, why }], explain }]`；選項自動打亂 |
| 填充題 | `questions: [{ q, answers:[可接受寫法…], numeric?, show?, wrong:[{ match, err?, why }], hint?, explain }]` |
| 配對題 | `pairs: [{ left, right }]`、`decoys: [{ text, err, why }]`、`leftHead`、`rightHead` |
| 是非題 | `statements: [{ text, answer: true/false, err, explain }]`；`err` 在孩子判斷錯時記一次 |
| 排序題 | `sets: [{ prompt, items:[依正確順序], rules:[{ before, after, err, why }], explain }]` |
| 記憶翻牌 | `pairs: [{ a, b }]`、`traps: [{ a, b, err, why }]`；建議 4～8 對 |
| 哪一個不一樣 | `rounds: [{ prompt, cards: [{ text, why } × 4] }]`；四個 `why` 都要真的成立 |
| 估一估 | `questions: [{ q, value, tolerance, steps?, wrong:[{ min, max, err, why }], explain }]`；`\|估計 − value\| ≤ tolerance` 算對，落在 `wrong` 範圍記那個誤解，其他記 `over_estimate`／`under_estimate` |

填充題的比對：先把全形轉半形、去掉空白、各種減號當成 `-`、`²` `³` 當成 `^2` `^3`、英文不分大小寫，再和 `answers` 逐一比。`numeric: true` 改比數值（`12`、`12.0`、`24/2` 都對）；要求最簡分數的題目不要開，改把 `22/24` 放進 `wrong` 說明要約分。不要用「答案包含輸入」這種寬鬆比對：輸入 `1` 會被當成 `12` 的正確答案。

計分：選擇、是非、配對、估一估每題 1 分（配對要第一次就配對才算）；填充自己答對 2 分、看提示才答對 1 分；排序第一次全對 3 分、第二次 2 分、之後 1 分；翻牌 10 分減多走的步數（最低 1）；哪一個不一樣不計分。

## 誤解紀錄

每次作答都記一筆（作答的題目、對錯、誤解代碼、孩子的答案與正解）。結算畫面的「下載本次誤解紀錄（JSON）」匯出這一輪，格式和 my-log 完全相同（`references/mistake-log.md`）；同時寫進這個網址來源的本機紀錄，所以小遊戲和其他遊戲放在同一個網站時，`my-log.html` 也統計得到。記憶翻牌只記「配對成功」與「翻到陷阱組」，一般翻錯是記憶問題，不算誤解；哪一個不一樣只記選了哪張與理由，沒有錯。統計核心和 `assets/games/site/shared/mylog.js` 一字不差，`tests/mylog/mylog.test.mjs` 會比對；改統計方式要兩邊一起改。

## 數學式怎麼排

範本內建一支很小的轉換函式 `m()`，題目、選項、回饋、提示都會經過它：

| 寫法 | 顯示 |
|---|---|
| `[frac:3\|4]` | 分數上下排 |
| `[sqrt:x^2 + 1]` | 根號加上方橫線 |
| `[seg:AB]` | 線段上橫線 |
| `x^2`、`x^{10}` | 上標 |
| `-` | 自動顯示成數學減號 − |
| △、∠、π、≤、≠、° | 直接打字元 |

限制：不支援巢狀（分數裡放根號、根號裡放分數），標記裡不能出現 `]`；遇到就拆成兩段文字或改寫成等價的簡單寫法。

為什麼不用 KaTeX 或 MathJax：它們預設從 CDN 載入，離線或網路擋外部網址時式子會變成原始碼；要離線就得把幾百 KB 的程式與字型一起放進資料夾，單檔就不再是單檔。國中題目大多用上面的記號就夠；真的需要大量複雜排版時，才把 KaTeX 的 `katex.min.js`、`katex.min.css` 與 `fonts/` 下載到遊戲旁邊用相對路徑載入，並在交付時說明它不再是單檔。需要圖時，把 SVG 寫進題目字串，或用 `python3 ../math-concept-page/scripts/geometry_renderer.py <spec.json> <輸出資料夾>` 產生再貼進來。

## 驗收清單

- [ ] 雙擊開沒有 console error、沒有外部網址請求（`check_game.py` 會檢查並截圖手機寬）。
- [ ] 每題答案、詳解正確，而且來自教材或使用者確認過的內容。
- [ ] 每題至少一個誘答對準真實誤解，並有一句「錯在哪」；`misconceptions` 每個代碼都有中文。
- [ ] 至少 3 題（建議 4～6）；排序題至少 2 組；翻牌 4～8 對；哪一個不一樣每輪剛好 4 張。
- [ ] 實際玩完一輪：答對、答錯、看提示、重玩都試過；結算列出誤解統計；下載的 JSON 打得開。
- [ ] 手機寬度（約 390px）沒有橫向捲動；`GAME.id` 和其他小遊戲不同；數學記號顯示正確。

## 踩坑

- 雙擊開啟時，Chrome 裡所有 `file://` 頁面共用同一份 localStorage，`GAME.id` 重複會互相覆蓋紀錄。Safari 無痕模式會擋 localStorage，範本已包 try/catch，只是不記紀錄。
- HTML5 拖放在 iPhone／iPad 觸控上不會動，排序題用「點一張再點另一張交換」與 ▲▼。
- 不要答完自動跳下一題：孩子來不及讀回饋，範本都用「下一題」按鈕。
- 六型以上共用的工具區塊（樣式、`m()`、誤解紀錄）在每個檔案裡各有一份；改共用部分時八個檔案要一起改。
- 給同一個 Wi-Fi 的平板開：在檔案所在資料夾執行 `python3 -m http.server 8000`，平板開 `http://<電腦的區網 IP>:8000/<檔名>.html`。需要 QR Code 時用離線工具產生，不要用線上產生器。
AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_MINIGAMES_MD_11DB31D349

# math-practice-kit/references/mistake-log.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/references/mistake-log.md")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/references/mistake-log.md" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_MISTAKE_LOG_MD_A575E4E412'
# 我的誤解紀錄：練習 → 診斷的資料格式

路徑相對於 skill 資料夾。統計項目（誤解分布、各步首次正確率）的想法來自 math-game-templates 的資料與報告說明（MIT, mathruffian-dot），改成單人、離線、不用伺服器的版本。

## 資料怎麼流

```
遊戲（step-board、chain-match、coord-plane、其他用 logEvent 的遊戲）
  └─ shared/backend.js 的 logEvent → 瀏覽器 localStorage「mg-local-db-v1」（同一個網址來源共用，最多 3000 筆）
       └─ 網站根目錄 my-log.html（shared/mylog.js）→ 依「遊戲 × 誤解代碼」統計 → 下載 我的誤解紀錄-<日期>.json
八型小遊戲（單檔）
  ├─ 結算畫面「下載本次誤解紀錄（JSON）」→ 同一種格式，只含這一輪
  └─ 也寫進同一個 localStorage，和遊戲放在同一個網站時 my-log 一起統計
```

`my-log.html` 由 `new_game.py` 放在網站根目錄，用同一個伺服器打開：`http://127.0.0.1:8000/my-log.html`。可以依暱稱與期間（今天、7 天、30 天）篩選。打包成單檔的遊戲寫進 `file://` 的儲存區，要看它們的紀錄就把 my-log 也打包：`python3 scripts/bundle_single.py <網站>/my-log.html <輸出>/我的誤解紀錄.html`，用同一個瀏覽器雙擊打開。

## 事件怎麼變成「一次作答」

`mylog.js` 只看本機事件裡「有對錯」的那些，其他（加入、移動卡片、提示）略過：

| 判斷 | 規則 |
|---|---|
| 對錯 | `payload.ok` 是布林就用它；否則看 `payload.correct`；再不然事件名稱結尾 `_ok` 算對、`_fail` 算錯 |
| 略過 | `payload.counted === false`（太短、可能手滑）、`payload.kind === 'incomplete'`（空格沒填） |
| 誤解代碼 | 錯的時候依序取 `payload.err` → `payload.kind`（不是 `ok`）→ `other` |
| 中文名稱 | `payload.errLabel`；沒有時，my-log 用 http 開會試著呼叫 `games/<遊戲>/content/index.js` 的 `kindLabel(代碼, 內容id)` |
| 題目 | 依序取 `payload.problemId` → `item` → `puzzle` → `level:<level>` → `content` |
| 步驟 | 依序取 `payload.stepKey` → `step` → `stepIndex` |
| 例子 | `placement`、`tiles`、`answer`、`expected`、`pick`、`content`、`question` 有哪個就帶哪個 |

**新遊戲（包括之後新增的任何遊戲）照這樣記，就不用改 my-log**：每次作答呼叫 `logEvent({ game: GAME_ID, room: null, player, kind: 'answer', payload: { item, step, ok, err, errLabel, answer } })`。`item` 用可以重現題目的寫法（例如 `內容id:種子`），`err` 用穩定的英文代碼。

「第一次就對」：同一題（`item`）的同一步（`step`）第一次作答就成立，才算一次首次正確。

## 匯出格式（version 1）

```json
{
  "format": "math-practice-kit/mistake-log",
  "version": 1,
  "source": "my-log",
  "exportedAt": "2026-11-28T10:05:00.000Z",
  "player": "小明",
  "range": { "from": "2026-11-28T10:00:05.000Z", "to": "2026-11-28T10:00:40.000Z" },
  "games": [
    {
      "game": "lin-board",
      "players": ["小明"],
      "range": { "from": "2026-11-28T10:00:05.000Z", "to": "2026-11-28T10:00:40.000Z" },
      "attempts": 3,
      "correct": 2,
      "firstTry": { "items": 2, "correct": 1, "rate": 0.5 },
      "mistakes": [
        {
          "code": "sign_not_flipped",
          "label": "移項沒有變號",
          "count": 1,
          "first": "2026-11-28T10:00:05.000Z",
          "last": "2026-11-28T10:00:05.000Z",
          "items": [
            { "item": "linear-equation:2841", "step": "move", "count": 1,
              "example": { "placement": { "a": "+3x", "b": "−4" }, "content": "linear-equation" } }
          ]
        }
      ],
      "steps": [
        { "step": "combine", "items": 1, "firstTryCorrect": 1, "rate": 1 },
        { "step": "move", "items": 1, "firstTryCorrect": 0, "rate": 0 }
      ]
    }
  ]
}
```

| 欄位 | 意思 |
|---|---|
| `format`、`version` | 固定字串與版本號；讀檔前先檢查這兩個 |
| `source` | `my-log`（整個網站的紀錄）或 `minigame`（單一小遊戲這一輪） |
| `exportedAt` | 匯出時間（UTC，ISO 8601） |
| `player` | my-log 篩選的暱稱；沒篩選或小遊戲是 `null` |
| `range` | 所有作答的最早與最晚時間 |
| `games[].game` | 遊戲代碼（`GAME_ID` 或小遊戲的 `GAME.id`） |
| `games[].players` | 這個遊戲出現過的暱稱 |
| `games[].attempts`、`correct` | 作答次數、答對次數 |
| `games[].firstTry` | `items` 題步數、`correct` 第一次就對的數量、`rate` 比例（三位小數；沒有資料是 `null`） |
| `games[].mistakes[]` | 依次數由多到少：`code` 代碼、`label` 中文（可能是 `null`）、`count` 次數、`first`／`last` 時間、`items` 最多 20 筆「哪一題哪一步錯了幾次」與一個例子 |
| `games[].steps[]` | 各步驟的首次正確率；`step` 是 `null` 代表不分步驟 |

格式規則：欄位只增加不改名、不改意思；要改意思就把 `version` 加 1。讀的一方遇到不認得的欄位直接忽略。

## 拿去診斷

- 先看每個遊戲 `mistakes` 前一、兩名的 `code`，回到那個單元的觀念說明與題庫（`../math-concept-page/scripts/content_repo.py`）找對應的觀念與題目。
- `steps` 裡首次正確率最低的那一步，是下一輪要先補的步驟。
- `items[].example` 是孩子實際的答案，可以直接拿來當講解的例子。
- 次數很少（1～2 次）的代碼先觀察，不要急著下結論。

## 踩坑

- 雙擊開的打包版：不同瀏覽器在 `file://` 下存紀錄的方式不同（Chromium 多半共用，Safari、Firefox 可能每個檔案各自一份），另開的 `my-log.html` 不一定讀得到遊戲寫的紀錄。給家長看時，建議在遊戲裡直接放一塊「家長看這裡」面板（同一個檔案讀同一份紀錄、顯示各誤解次數與各步首次正確率、提供下載 JSON），另開紀錄頁當備用。
- `check_game.py` 檢查打包版紀錄頁時會開新的瀏覽器，只證明頁面能開，不證明「遊戲存的紀錄紀錄頁讀得到」；要證明這件事，用同一個瀏覽器先玩一輪再開紀錄頁（伺服器版用 `--then my-log.html`）。
- 本機資料只在那台裝置、那個瀏覽器、那個網址來源。`localhost:8000` 和 `127.0.0.1:8000` 是不同來源，換連接埠也是；遊戲和 my-log 要用同一個網址開。清除網站資料、無痕視窗都會讓紀錄消失，重要的紀錄要匯出保存。
- Chrome 的 `file://` 頁面共用一份儲存區；其他瀏覽器的 `file://` 行為不一定相同，請實際開一次確認。
- chain-match 的作答沒有題號，`item` 是內容包代碼，所以它的「第一次就對」只代表那個內容包的第一條鏈。
- 記憶翻牌只記配對成功與翻到陷阱組；哪一個不一樣沒有對錯，只記選了哪張。
- 統計核心在 `shared/mylog.js` 的 `MYLOG-CORE` 區塊，八個小遊戲裡各有一份一模一樣的；`tests/mylog/mylog.test.mjs` 會比對，改的時候要一起改。
AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_MISTAKE_LOG_MD_A575E4E412

# math-practice-kit/references/radical-make.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/references/radical-make.md")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/references/radical-make.md" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_RADICAL_MAKE_MD_AB1BA28F5E'
# 根式湊數（radical-make）：T5 單人闖關的第一個實作（八上 N-8-1）

路徑相對於 skill 資料夾。遊戲規則、算式記法與窮舉解題器改寫自 MIT 授權的 math-classroom-kit（見最後一節）；闖關流程、精確根式運算與誤解選項為本 skill 新寫。

## 它在做什麼

每一關給 3～4 張數字卡（整數、√8、2√3 這類根式）和一個目標數。孩子點一張卡、一個運算（+ − × ÷）、再點一張卡，兩張就合成一張新卡；新卡一律寫成最簡根式，等於把「化簡」這件事直接秀在畫面上。所有卡都要用到、每張只能用一次，最後剩一張而且等於目標就過關，過關時會用原本的卡片把整條算式重新精確驗算一次。

這一步如果有常見的算錯結果（例如 √2 + √8 寫成 √10），畫面不直接給答案，而是列出正解和誤解選項讓孩子自己選；選錯會說明錯在哪一類，可以再選。沒有常見錯法的步驟（例如 √2 × √8）由系統直接算好。每一步之後都用窮舉檢查剩下的卡還湊不湊得到目標，湊不到就是「卡住了」：說明原因、鎖住運算鍵，提供「退一步」與「重來這一關」。

| 檔案（`assets/games/site/games/radical-make/`） | 角色 | 新增內容時要動嗎 |
|---|---|---|
| `levels.js` | 關卡、出題模板、每關的策略提示、誤解代碼中文 | **加關卡改這裡** |
| `engine.js` | 算式記法、精確判定、窮舉解題器、出題、合成、誤解選項、卡死、提示、計分；`GAME_ID` | 通常不動 |
| `radical.js` | 精確根式運算（含多項的分母有理化）與最簡根式寫法 | 不用動 |
| `app.js`、`index.html`、`style.css` | 選關、點選操作、留痕 | 不用動 |
| `content/index.js` | 把 `levels.js` 的 `kindLabel` 轉出去，讓 `my-log.html` 顯示誤解中文 | 不用動 |
| `LICENSE-math-classroom-kit.txt` | 上游 MIT 授權全文 | 不要刪 |

測試在 `assets/games/tests/radical-make/`：`engine.test.mjs` 和獨立驗算器 `_exact.mjs`。

## 關卡與新增方法

| 關 | 主題 | 例 |
|---|---|---|
| 1 | 根式乘除（3 張，教學關） | √2、√8、3 → 7 |
| 2 | 兩組乘除各變整數再加減 | √2、√8、√3、√12 → 6 |
| 3 | 化簡後合併同類方根 | √2、√8、√18、2 → 10√2 |
| 4 | 分母有理化 | 6 ÷ √3 這類步驟 |
| 5 | 乘法公式（平方差、和與差的平方） | √5、√2、√5、√2 → 3 |
| 6 | 綜合（第 2～5 關的模板混著出） | |

每關是一個 `templates` 陣列，每個模板是 `(rng) => ({ cards, answer })`：`cards` 是卡片寫法，`answer` 用 `[0]`、`[1]` 指卡片寫出一條一定成立的算式（反向出題）。引擎拿到後會洗牌卡片順序、精確算出目標，再檢查：目標是正的且係數都是整數（整數、k√m 或 a ± b√m）、根號裡不超過 99、目標不等於任何一張卡；不合格就重抽。`focus` 填這關要對準的誤解代碼，出題時會優先挑「第一步就可能踩到」的牌組。亂數只能用傳進來的 `rng`，同一個種子一定出同一題（留痕記 `seed`）。

## 誤解代碼

| 代碼 | 出現在哪種步驟 | 誤解選項怎麼算 |
|---|---|---|
| `radicand_add` | 兩張寫成 √a、√b 的卡相加減 | √(a ± b) |
| `unlike_terms_merged` | 整數 n 與單一根式 k√m 相加減 | (n ± k)√m |
| `coef_into_root` | 整數 n 乘以寫成 √b 的卡 | √(n × b)（忘了先平方） |
| `rationalize_forget` | 除以單一根式 c√m（被除數是有理數，或根號裡和 m 互質） | 以為除以 √m 等於乘以 √m，忘了除以 m |
| `cross_term_missing` | 兩個「兩項式」相乘 | 只把對應的兩項相乘再相加 |

誤解值和正解相同時不列出（例如平方差公式漏交叉項也會碰巧對），最多同時列 3 個。

## 計分與留痕

每關滿分 100；選錯一次 −5、卡住一次 −5、提示一次 −10；最低 40（常數在 `engine.js` 的 `SCORING`）。進度用 `remember(GAME_ID, 'progress:玩家', { unlocked, best, attempts })` 存本機。留痕事件照 `references/solo-puzzle.md`：`session_start`、`level_start`（`seed`、卡片與目標）、`move`（合成記運算與結果；選結果記 `op: 'pick'` 和 `correct`，選錯時 `err` 是誤解代碼，`my-log.html` 靠這兩個欄位統計）、`dead_end`、`undo`（重來時 `all: true`）、`hint`（`tier`）、`check`、`level_done`。

## 要跑的測試

```bash
node --check assets/games/site/games/radical-make/engine.js
node --test assets/games/tests/radical-make/
```

`_exact.mjs` 是另外寫的驗算器：分數用 BigInt，倒數用高斯消去（遊戲用共軛），算式用 shunting-yard（遊戲用遞迴下降），可不可以湊出來用子集合動態規劃（遊戲用遞迴配對）。測試做的事：每關 250 題（共 1500 題）的出題答案每張卡剛好用一次、精確等於目標；照第三層提示一步一步走一定走得到終點，整條算式獨立驗算等於目標；前兩三步所有合成的正解與誤解選項都核對過，五種誤解都出現；每個第一步的卡死判斷都和獨立窮舉一致，退一步完全回到原狀。

## 瀏覽器實測

1. `python3 -m http.server 8000 --bind 127.0.0.1 --directory <目的地>`，開 `http://127.0.0.1:8000/games/<代碼>/?ns=demo&debug=1`；`&level=5&seed=3` 可以直接進固定題目。
2. `debug=1` 會掛 `window.__radicalMake`：`S`、`startLevel(關, 種子)`、`tapItem`、`tapOp`、`pick`、`doUndo`、`doReset`、`useHint`、`showMap`、`resultOptions`、`combine`。
3. 至少做到：選關只開第 1 關；照提示把第 1 關玩完，出現過關畫面且第 2 關打開；在第 3、4、5 關用 `resultOptions` 找出每種誤解的那一步，用真的點擊合成、點誤解選項，`#feedback` 出現對應中文；用 `combine` 找一步會卡住的走法，確認出現「卡住了」、運算鍵鎖住，按「退一步」回復；本機事件八種都有；390 寬沒有橫向捲動、按鈕 ≥ 48px。
4. 測完關掉伺服器。

## 踩坑

- 誤解規則看的是「卡片的寫法」：√8 寫成 √8 才會出現 √2 + √8 = √10 的選項；合成出來的新卡一律用最簡根式判斷。
- 解題器用浮點數找路（快），判定與過關一律用 `radical.js` 精確比較；兩者不一致時以精確結果為準，測試會抓。
- 多項的分母（例如 ÷(√3 − √2)）要逐一消去根號；`radical.js` 的 `inv` 已處理，不要改回只處理單一根式。
- 多項式寫法會把正的項放前面（√5 − √2，不寫成 −√2 + √5）。
- 第 5 關的「漏交叉項」要等兩個括號都合成好才會出現；測試要多看一層狀態。
- 頁面是 ES modules，要用伺服器開。

## 出處與授權

改寫自 `mathruffian-dot/math-classroom-kit`（commit 98cdfba550322f3d8e414460f237cc2506a4775a）的 `shared/make.ts`（記法、`makeTokens`、`makeCheck`、`makeText`）、`shared/expr.ts`（運算規則）與 `scripts/lessons-src/make-puzzles.mjs`（窮舉 `solutions`），MIT License，著作權人「Health Classroom Kit / Math Classroom Kit contributors」；授權全文在遊戲資料夾的 `LICENSE-math-classroom-kit.txt`。原版是課堂上全班作答、浮點數判定、固定題目；這裡改成單人闖關、精確根式、模板加種子出題。
AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_RADICAL_MAKE_MD_AB1BA28F5E

# math-practice-kit/references/solo-puzzle.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/references/solo-puzzle.md")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/references/solo-puzzle.md" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_SOLO_PUZZLE_MD_EDD97815DE'
# T5 單人闖關解謎：從零實作的做法

路徑相對於 skill 資料夾。改寫自 math-game-templates 的 T5 設計卡（MIT, mathruffian-dot）；這一型**沒有現成程式**，要自己寫，但可以重用共用模組與另外兩個模板的寫法。

## 適合什麼

- 自己的節奏：課前暖身、回家練、補救。不限時，可以一關一關慢慢想。
- 數學動作是判斷、建構、驗證，而且規則固定、答案可以由程式驗證：線對稱（判斷、畫對稱軸、補半圖）、三視圖（看立體填視圖、看視圖堆積木）、對稱消去棋、坐標拼圖。
- 不適合：需要跟別人討論的概念；題目無法自動判斷對錯。

先照 `references/game-design.md` 寫完設計說明並通過兩問檢驗，再寫程式。建議先做 3～5 關的表徵階梯：教學關（具體、有示範）→ 單人挑戰 → 計時或少提示的進階關。

## 建立骨架

```bash
mkdir -p <目的地>/games/<代碼> <目的地>/tests/<代碼>
cp -R assets/games/site/shared <目的地>/shared          # 已用 new_game.py 建過網站就不用再複製
cp assets/games/site/my-log.html assets/games/LICENSE <目的地>/
```

坐標、方程式圖形類的闖關，先看 `assets/games/site/games/coord-plane/` 能不能直接加一關（`references/coord-plane.md`），通常比從零寫快。

| 新檔案（`<目的地>/games/<代碼>/`） | 內容 |
|---|---|
| `engine.js` | 純邏輯、不碰 DOM：`GAME_ID`、亂數、出題、套用一步、驗證、是否卡死、計分 |
| `levels.js` | 每關的參數（盤面大小、反向步數、允許的操作、提示文字） |
| `app.js` | 畫面、操作、回饋動畫、留痕 |
| `index.html`、`style.css` | `index.html` 先載 `../../shared/base.css` 再載自己的 css；`<script type="module" src="app.js">` |

可以直接重用的東西：

- `shared/backend.js`：`logEvent(evt)` 寫本機事件（失敗不擋遊戲）、`getBackend()` 取得 `submitScore`／`topScores`／`listEvents`。
- `shared/identity.js`：`parsePlayer(raw, 'demo')` 驗證暱稱、`remember`／`recall`／`forget(GAME_ID, key)` 存讀進度、`queryParam`。
- `shared/base.css`：色彩變數（含深色模式）、≥ 48px 的按鈕與輸入框、`.frac` 分數、`.overline` 線段、`.toast`、`.mode-badge`。
- 從 `assets/games/site/games/step-board/engine.js` 抄 `mulberry32`、`randInt`、`shuffle`（固定種子亂數）；`render-math.js` 的數學記號寫法可以整支沿用。
- 拖曳寫法照 step-board 的 `app.js`（Pointer Events、拖影清除、點選替代）；點選／拖曳模式切換照 chain-match 的 `app.js`。

`GAME_ID` 一開始就取自己的代碼（小寫英數與連字號），不要和其他遊戲重複。

## 核心循環

```
選關（只開放已解鎖的）→ 讀題 → 操作（擺放、畫軸、堆疊、消去）
→ 程式驗證，並用畫面「秀出數學」當回饋（對摺疊合、投影比對、鏡射預覽）
→ 對：記錄、解鎖下一關、可選一句反思題
→ 錯：標出哪裡不吻合，可以重試，或花分數看提示
→ 卡死（沒有任何合法的下一步）：說明原因，提供「退一步」與重來
```

回饋的主角要是數學本身：沿對稱軸摺過去、把不重合的地方標紅；把孩子填的三視圖和正確投影疊在一起，錯的格子閃爍。只顯示「錯」沒有診斷價值。

## 出題：反向生成保證有解

正向亂數出題常常出到無解的盤面。改成**從答案倒推**：

1. 先做出一個已經解完的終局。
2. 反覆套用「合法步的反操作」k 次，得到開局。因為每一步都可以照原路走回去，這個開局一定有解。
3. k 控制難度；每關在 `levels.js` 設定。
4. 出完題再用獨立的求解器（深度優先搜尋即可）確認可解；有唯一解要求的題目，順便數解的個數。

例子：對稱消去棋從剩 1 顆棋子的終局出發，每次挑一條合法的軸，把某顆棋子的鏡像加回盤面，加 7 次就是 8 顆的開局。補半圖先畫出完整的對稱圖形再遮住一半；三視圖先隨機堆出積木，再算出三個方向的投影。

陷阱題要刻意對準誤解，例如平行四邊形（看起來對稱但不是線對稱）、長方形的對角線（不是對稱軸）。出題函式只能用傳進來的 `rng`，同一個種子出同一題，留痕裡記下種子。

## 計分、提示與卡死

- 每關滿分 100；錯一次 −5、看一次提示 −10（常數集中放在 `engine.js`，可以調）；每關設最低分，不會變成 0。
- 提示分三層：①策略（例如「先找最遠的兩顆棋子」）②指出位置（閃爍一格或一條候選軸）③示範（播放摺疊或正確投影）。記錄用到第幾層。
- 每次操作後檢查：沒解完而且沒有任何合法步，就是卡死。顯示「剩下的棋子找不到合法的軸」這類說明，並提供「退一步」（保留操作堆疊）與「重來這一關」。
- 進度存本機：`remember(GAME_ID, 'progress', { unlocked, best, attempts })`；每次開新局把 `attempts` 加 1，可看出孩子是否自願回來玩。

## 留痕事件

每筆事件都帶 `level`，`room` 一律填 `null`：

- `session_start`：開新局，記第幾次 `attempt` 與 `mode`（固定 `solo`）。
- `level_start`：進入一關，記出題用的 `seed` 與 `params`。
- `move`：每一次操作，記第幾步 `step`、操作 `op` 與對象 `arg`、是否合法 `valid`，不合法時加 `err`。
- `check`：按下驗證，記 `ok`（對或錯）、`err`、`errLabel`（中文），以及 `diff`（不吻合的格數或處數）。`ok`／`err`／`item`／`step` 這幾個欄位名稱照 `references/mistake-log.md` 寫，my-log 才統計得到。
- `hint`：看提示，記用到第幾層 `tier`。
- `undo`、`dead_end`：退一步或卡死，記當時的 `step`。
- `level_done`：過關，記 `score`、`errors`、`hints`、總步數 `steps`、是否 `firstTry`、耗時 `ms`。

誤解代碼的命名原則同 `references/game-design.md` 第 5 節，例：`diagonal_as_axis`（把對角線當對稱軸）、`parallelogram_symmetric`（以為平行四邊形線對稱）、`mirror_flip`（鏡像左右弄反）、`view_confusion`（視角混淆）。動手前先用 `../math-concept-page/scripts/content_repo.py concepts --keyword 對稱 --json` 之類的查詢找真實錯誤。

## 要寫的測試（`tests/<代碼>/*.test.mjs`）

- 每一關用固定種子連續出 300 題以上，全部被獨立求解器判定可解（求解器不准呼叫出題函式內部的工具）。
- 每個誤解代碼都能用一組手寫操作觸發，且回傳正確的 `err`。
- 套用一步再退一步，盤面完全回到原狀；卡死判斷在「真的沒有合法步」時才成立。
- 計分：錯誤與提示扣分正確、不低於最低分。

## 瀏覽器實測

1. 比照 step-board 加 `?debug=1` 掛勾：把狀態與「和畫面點擊同一段程式」的操作函式掛到 `window`（例如 `window.__puzzle = { S, applyMove, undo, check }`）。開始畫面沿用 `#player-input`、`#start-btn`、`#mode-badge` 這幾個 id，`scripts/check_game.py` 就會自動以暱稱開始並確認本機模式。
2. 寫一份步驟檔，每一關都實際玩一次、刻意犯每一種誤解、觸發一次卡死與退一步：

```json
[{"eval": "window.__puzzle.startLevel(1)"}, {"click": "#hint-btn"}, {"eval": "window.__puzzle.applyMove({op:'axis', arg:'V:0'})"},
 {"click": "#check-btn"}, {"expectText": ["#feedback", "對稱軸"]}, {"eval": "window.__puzzle.S.solved", "expect": true}]
```

3. `python3 scripts/check_game.py <目的地> --game <代碼> --actions 步驟.json --then my-log.html --out <目的地>/check-output`：會檢查 console／page error、404、外部請求，截圖 1280 寬與 390 寬並確認沒有橫向捲動。觸控目標 ≥ 48px 要看截圖確認。
4. 要給孩子雙擊玩，用 `scripts/bundle_single.py` 打包後再對單檔跑一次 `check_game.py`。

## 踩坑

- 需要精準對齊格點的盤面用 SVG 畫，不要用一堆 div 疊。
- 拖曳一定要有點選替代；iPhone／iPad 長時間連續拖曳容易出問題。
- 頁面是 ES modules，不能雙擊 `file://` 開。
- 靜態幾何底圖可以用 `python3 ../math-concept-page/scripts/geometry_renderer.py <spec.json> <輸出資料夾>` 產生 SVG；可互動的部分還是要自己畫。
AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_SOLO_PUZZLE_MD_EDD97815DE

# math-practice-kit/references/step-board.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/references/step-board.md")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/references/step-board.md" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_STEP_BOARD_MD_A3B32FD47D'
# T3 拖拉解題板（step-board）：新增內容的方法

路徑相對於 skill 資料夾。程式來自 math-game-templates（MIT, mathruffian-dot），已改成單人離線版。

## 它在做什麼

孩子把數、項或式子做成的卡片填進算式裡的空格，湊成這一步該有的關係後按「檢查這一步」。這一步成立，下一步才會出現；做完的每一行都保留在板子上，最後還能回頭看整題過程。放錯的空格會變紅，旁邊寫出是哪一種誤解，再補一句為什麼。

加 `?mode=rule` 是「先選規則」模式：每一步先從 4 個規則（移項、合併同類項、同除、分配律…）選一個，選對了才看得到這一步的目標與空格；選錯記一次 `wrong_rule`。沒加參數時行為和原版一樣。

| 檔案（在 `assets/games/site/games/step-board/`） | 角色 | 新增內容時要動嗎 |
|---|---|---|
| `content/<id>.js` | 一種題型的產生器 | **要新增或改內建的** |
| `content/index.js` | 題型清單（`?content=` 只認這裡登記的） | **加一行** |
| `content/format.js` | 數字、單項式、多項式、有理數的文字工具 | 直接用 |
| `engine.js` | 純邏輯：`buildStep`、`checkStep`、`uiPlacementForRule`、計分、`validateProblem` | 不要動（`GAME_ID` 由 `new_game.py` 改） |
| `render-math.js`、`app.js`、`index.html`、`style.css` | 數學記號與畫面 | 通常不用動 |

## 先決定：用內建內容，還是另寫

內建 `linear-equation`（ax + b = cx + d：移項 → 合併 → 係數化為 1）、`proportion`（a : b = c : d 求 x）、`poly-division`（一次式除二次式的直式）。需求和其中一個一致（例如「七上解一元一次方程式」），就用 `?content=linear-equation` 直接開，必要時改那個內容檔的數字範圍、提示、回饋或誤解代碼；不要另寫一份一樣的。題型不同（去括號、分數係數、聯立方程式、應用題分角色）才新增內容檔。

## 步驟

1. `python3 scripts/new_game.py step-board <目的地> --slug <代碼>`，之後只改 `<目的地>/games/<代碼>/`。
2. 寫設計說明，誤解先用 `../math-concept-page/scripts/content_repo.py` 查真實錯誤（`references/game-design.md` 第 5 節）。
3. 新增 `content/<id>.js`，在 `content/index.js` 的 `import` 與 `CONTENTS` 登記；用不到的內建題型可以拿掉。
4. 在 `tests/<代碼>/` 寫測試，`node --test tests/<代碼>/` 全過。
5. `scripts/check_game.py` 瀏覽器實測（第 6 節）。要給孩子雙擊玩就用 `scripts/bundle_single.py` 打包。

## 介面

內容檔匯出 `{ id, title, unit, kinds, stepLabels, makeProblem }`，先選規則模式另外用 `rules`、`ruleOf`。

- `kinds`：誤解代碼 → 中文。每個誘答卡的 `trap` 與每條診斷規則的 `kind` 都要列在這裡。
- `stepLabels`：步驟代碼 → 中文。
- `rules`（選填）：規則 id → 名稱，是先選規則模式的選項來源（至少 4 個比較好，多的會當干擾）；沒有就用 `stepLabels`。
- `ruleOf(stepKey)`（選填）：步驟代碼對到規則 id，例如直式的 `quotient_1`、`quotient_2` 都是 `quotient`；沒有就用步驟的 `rule` 或 `key`。
- `makeProblem(rng)`：回傳一題。**亂數只能用傳進來的 `rng()`**；留痕的 `problemId` 是 `內容id:種子`，靠它重現題目。

一題的欄位：`stem` 題目文字、`params` 參數（留痕與獨立驗算用）、`answer` 與 `answerText`、選填的 `figure`（SVG 字串，幾何圖用 `python3 ../math-concept-page/scripts/geometry_renderer.py <spec.json> <輸出資料夾>` 產生）、選填的 `layout`（直式，照 `poly-division.js`）、`steps`。

`buildStep(spec, rng)` 的 spec：

| 欄位 | 說明 |
|---|---|
| `key`、`goal` | 步驟代碼、給孩子看的這一步要做什麼（先選規則模式會先藏起來） |
| `line` | 字串是固定文字，`{slot:'a'}` 是空格，`{frac:[[分子…],[分母…]]}` 是可放空格的分數 |
| `cards` | `{key, text, value, trap?}`；`value` 給測試驗算，`trap` 是誘答對準的誤解代碼 |
| `accept` | 可接受的放法（空格→卡片 key），等價寫法各寫一組；第一組要是最自然的寫法 |
| `diagnose` | `{when:{空格: key 或 [key…]}, kind, feedback, slots?}`，**由上往下第一條符合的生效** |
| `hints` | 剛好三層：方向、關鍵關係、幾乎給出一格 |
| `scaffold` | 選填，顯示已知數字或上一行重點 |

數學記號：`[frac:3|4]`、`x^2`／`x^{10}`、`[seg:AB]`；△、∠ 直接寫；ASCII 減號顯示成 −。卡片文字用 `format.js` 的 `num`、`sgn`、`term`、`polyText`、`ratText` 產生，正負號才一致。

最小骨架（一步去括號，示範誘答與診斷怎麼對應）：

```js
import { buildStep, randInt } from '../engine.js';
import { num, term } from './format.js';
export const id = 'bracket-expand', title = '去括號', unit = '七上 一元一次方程式（分配律）';
export const kinds = { distribute_partial: '只乘到括號裡的第一項', distribute_sign: '乘負數時沒有變號' };
export const stepLabels = { expand: '去括號' };
export function makeProblem(rng = Math.random) {
  const a = randInt(rng, 2, 6), b = randInt(rng, 2, 9);
  const s1 = buildStep({
    key: 'expand', goal: `用分配律把 ${a}(x − ${b}) 展開`,
    line: [{ slot: 'p' }, { slot: 'q' }],
    cards: [
      { key: 'ax', text: term(a, 1), value: { x: a } },
      { key: 'mab', text: '−' + num(a * b), value: { k: -a * b } },
      { key: 'mb', text: '−' + num(b), value: { k: -b }, trap: 'distribute_partial' },
      { key: 'pab', text: '+' + num(a * b), value: { k: a * b }, trap: 'distribute_sign' },
    ],
    accept: [{ p: 'ax', q: 'mab' }],
    diagnose: [
      { when: { q: 'mb' }, kind: 'distribute_partial', feedback: `括號外的 ${a} 也要乘到 −${b}。` },
      { when: { q: 'pab' }, kind: 'distribute_sign', feedback: `${a} × (−${b}) 是負的。` },
    ],
    hints: ['括號外的數要乘到括號裡的每一項。', `先算 ${a} × x，再算 ${a} × (−${b})。`, `第一格是 ${term(a, 1)}。`],
  }, rng);
  return { id: `be-${a}-${b}`, title, stem: `展開 ${a}(x − ${b})`, params: { a, b },
           answer: { x: a, k: -a * b }, answerText: `${term(a, 1)} − ${a * b}`, steps: [s1] };
}
export default { id, title, unit, kinds, stepLabels, makeProblem };
```

## 要寫的測試

複製 `tests/<代碼>/linear-equation.test.mjs` 改寫，沿用 `_suite.mjs` 的 `runSuite(content, { verify, checkAnswer, checkRange })`，它會做這些檢查：

- **固定種子 2000 題**，`validateProblem` 不能有任何問題（空格 ≤ 3、卡片文字不重複、誘答不在 accept、提示剛好三層）。
- **獨立驗算器**：`verify(p, 步驟序號, 各空格卡片的 value)` 自己從 `params` 重算，不准 import 內容檔或 `format.js` 的計算。每組 accept 都要成立；每張誘答放進任何一格都不成立。
- **誘答的值不可等於正解卡的值**：文字不同但值一樣（`15` 與 `+15`、`0.5` 與 `[frac:1|2]`）會讓誘答在某格成立，測試直接報錯。
- **每條診斷規則都用畫面做得到的放法觸發**：`uiPlacementForRule` 只找「每張卡最多一格、每格都有卡」的放法。規則若得把同一張卡放兩格，或永遠被前面的規則搶走，測試會報錯並印出那條規則，要改規則或卡片。
- `kinds` 裡每個代碼在 2000 題中至少觸發一次；`checkAnswer` 比對答案，`checkRange` 擋掉數字太大、答案為 0 這類題。
- 改了 `CONTENTS` 或 `rules`，`engine.test.mjs` 的「content 清單」與「先選規則模式」兩條要跟著過。

```bash
node --check games/<代碼>/content/<id>.js
node --test tests/<代碼>/
```

## 瀏覽器實測

```bash
python3 scripts/check_game.py <目的地> --game <代碼> --query "content=<id>" --then my-log.html --out <目的地>/check-output
python3 scripts/check_game.py <目的地> --game <代碼> --query "content=<id>&mode=rule"     # 先選規則模式
python3 scripts/bundle_single.py <目的地>/games/<代碼> <目的地>/<代碼>.html && python3 scripts/check_game.py <目的地>/<代碼>.html
```

`check_game.py` 需要 Python 的 playwright 與 Chromium（共用環境用 `python-tools-python` 執行）。它自己起伺服器、用 `?debug=1` 開頁、以暱稱開始，然後：每一步把每條診斷規則用 `uiPlacementForRule` 的放法實際放一次並確認出現錯誤回饋；先選規則模式另外選錯一次規則；正解一張用滑鼠拖、其餘用「點卡片再點空格」；完成一題看到回顧；截圖 1280 寬與 390 寬並檢查沒有橫向捲動；確認「本機模式」徽章、沒有 console／page error、沒有 404 或外部網址請求。`--then my-log.html` 會接著打開誤解紀錄頁並下載 JSON 驗格式。結果與截圖在 `--out` 資料夾，看過截圖再回報。

`?debug=1` 會把 `{ S, placeCard, removeCard, checkCurrent, useHint, uiPlacementForRule, pickRule, ruleOfStep }` 掛在 `window.__stepBoard`，自己寫自動化時可用。其他遊戲可以用 `--actions 步驟.json`（`click`、`fill`、`wait`、`waitFor`、`eval`＋`expect`、`expectText`）。

## 計分與留痕

每步 10 分；錯一次（含選錯規則）扣 1，每步最多扣 3；提示第 1／2／3 層累計扣 2／4／6；每步最低 3 分；整題零錯零提示再加 5。事件有 `join`、`card_move`、`step_check`、`rule_pick`、`hint`、`problem_done`；`step_check` 帶 `ok`、`kind`（誤解代碼，`incomplete` 是空格沒填、不算錯）與 `errLabel`，my-log 用它們統計。

## 踩坑

- 隨機題目的附圖（例如每題不同的直角三角形）要在瀏覽器裡當場畫：在內容檔用 JS 產生 SVG（照真實比例、標直角記號），不能用 Python 的幾何配圖腳本；要好用的函式可以把 `../math-concept-page/assets/deck/svg.js` 複製進遊戲資料夾。測試要檢查圖的直角與比例。
- `stepKey` 直接用人看得懂的中文（例如「找斜邊」「列關係式」），誤解紀錄頁與匯出的 JSON 才不會出現 `find_hyp` 這種代碼；步驟會依代碼排序，要照作答順序就在前面加數字（「1 找斜邊」）。
- 題目文字已經寫出關鍵條件（例如「∠C＝90°」）時，「看圖找斜邊」那一步其實不用看圖；要練判讀就把條件只畫在圖上。
- 卡片只能用一次、文字不能重複。同一個數要出現兩次時做兩張文字不同的卡，或改成鷹架。
- 診斷只回報第一條符合的規則；比較具體的錯排前面。第三層提示以 `accept[0]` 為準。
- 不要在內容檔用 `Math.random()`；題目會重現不了。
- 先選規則模式會藏住目標文字，所以 `goal` 可以照寫；但規則名稱不要和 `goal` 用同一句話，否則選規則變成找相同字。
- 預設暱稱登入；要「班級-座號」加 `?ns=class`。雙擊伺服器版 `index.html` 會整頁空白，要用伺服器或打包檔。
AGENT_LAZYPACK_MATH_PRACTICE_KIT_REFERENCES_STEP_BOARD_MD_A3B32FD47D

# math-practice-kit/scripts/bundle_single.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/scripts/bundle_single.py")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/scripts/bundle_single.py" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_SCRIPTS_BUNDLE_SINGLE_PY_AB746C9DA1'
#!/usr/bin/env python3
"""把一個遊戲頁（ES modules＋shared/）打包成單一 HTML，雙擊用 file:// 就能玩、不需要伺服器。

用法：
  python3 bundle_single.py <遊戲頁 index.html 或遊戲資料夾> <輸出.html>
  python3 bundle_single.py <網站根目錄>/games/linear-eq-board <輸出>/解方程式.html
  python3 bundle_single.py <網站根目錄>/my-log.html <輸出>/我的誤解紀錄.html

做法：
  - <link rel="stylesheet" href="…"> 換成內嵌 <style>；<script src="…">（一般 script）換成內嵌。
  - <script type="module" src="…"> 從入口開始找出所有 import 到的檔案，每個模組包成一個函式，
    import／export 改寫成函式之間互相取值，最後放進一個一般 <script>（file:// 不允許載入模組檔，但一般 script 可以）。
  - 只支援本 skill 遊戲用到的寫法：檔案開頭的靜態 import（預設、具名、* as、只為副作用）、
    export const／let／var／function／class、export default、export { a, b as c }、export … from。
    遇到 dynamic import()、import.meta、解構的 export 或 http 網址的 import 會停下來報錯。
  - 原始的伺服器版改了之後，要重新打包；打包檔不要手改。
只用 Python 標準函式庫。輸出已存在時不覆寫，除非加 --force。
"""
from __future__ import annotations

import argparse
import json
import posixpath
import re
import sys
from pathlib import Path

IMPORT_RE = re.compile(r"^[ \t]*import\s+(?P<clause>[^;'\"]*?)\s+from\s+(?P<q>['\"])(?P<spec>[^'\"]+)(?P=q)\s*;?[ \t]*$", re.M)
IMPORT_BARE_RE = re.compile(r"^[ \t]*import\s+(?P<q>['\"])(?P<spec>[^'\"]+)(?P=q)\s*;?[ \t]*$", re.M)
EXPORT_DECL_RE = re.compile(r"^([ \t]*)export\s+(?P<kw>(?:async\s+)?function\*?|class|const|let|var)\s+(?P<name>[A-Za-z_$][\w$]*)", re.M)
EXPORT_DEFAULT_NAMED_RE = re.compile(r"^([ \t]*)export\s+default\s+(?P<kw>(?:async\s+)?function\*?|class)\s+(?P<name>[A-Za-z_$][\w$]*)", re.M)
EXPORT_DEFAULT_RE = re.compile(r"^([ \t]*)export\s+default\s+", re.M)
EXPORT_LIST_RE = re.compile(r"^[ \t]*export\s*\{(?P<list>[^}]*)\}\s*(?:from\s*(?P<q>['\"])(?P<spec>[^'\"]+)(?P=q))?\s*;?[ \t]*$", re.M)
EXPORT_STAR_RE = re.compile(r"^[ \t]*export\s*\*\s*from\s*(?P<q>['\"])(?P<spec>[^'\"]+)(?P=q)\s*;?[ \t]*$", re.M)


class BundleError(Exception):
    pass


def resolve(base: str, spec: str) -> str:
    if not (spec.startswith('./') or spec.startswith('../') or spec.startswith('/')):
        raise BundleError(f'只支援相對路徑的 import，遇到「{spec}」')
    return posixpath.normpath(posixpath.join(posixpath.dirname(base), spec)) if not spec.startswith('/') else spec.lstrip('/')


def parse_clause(clause: str):
    """回傳 (default 名稱或 None, namespace 名稱或 None, [(匯出名, 本地名)])"""
    clause = clause.strip()
    default = ns = None
    named: list[tuple[str, str]] = []
    m = re.match(r'^([A-Za-z_$][\w$]*)\s*(?:,\s*(.*))?$', clause, re.S)
    if m and not clause.startswith('{') and not clause.startswith('*'):
        default = m.group(1)
        clause = (m.group(2) or '').strip()
    if clause.startswith('*'):
        mm = re.match(r'^\*\s+as\s+([A-Za-z_$][\w$]*)$', clause)
        if not mm:
            raise BundleError(f'看不懂的 import：{clause}')
        ns = mm.group(1)
    elif clause.startswith('{'):
        body = clause.strip('{} \n\t')
        for part in [p.strip() for p in body.split(',') if p.strip()]:
            mm = re.match(r'^([A-Za-z_$][\w$]*)(?:\s+as\s+([A-Za-z_$][\w$]*))?$', part)
            if not mm:
                raise BundleError(f'看不懂的 import 名稱：{part}')
            named.append((mm.group(1), mm.group(2) or mm.group(1)))
    elif clause:
        raise BundleError(f'看不懂的 import：{clause}')
    return default, ns, named


def transform(path: str, src: str, deps: list[str]) -> str:
    if re.search(r'\bimport\s*\(', src) or 'import.meta' in src:
        raise BundleError(f'{path}：用了 dynamic import() 或 import.meta，無法打包')
    exports: list[tuple[str, str]] = []   # (匯出名, 本地運算式)
    counter = [0]

    def imp(m):
        spec = resolve(path, m.group('spec'))
        deps.append(spec)
        default, ns, named = parse_clause(m.group('clause'))
        counter[0] += 1
        tmp = f'__m{counter[0]}'
        out = [f'const {tmp} = __require({json.dumps(spec)});']
        if default:
            out.append(f'const {default} = {tmp}.default;')
        if ns:
            out.append(f'const {ns} = {tmp};')
        if named:
            out.append('const { ' + ', '.join(a if a == b else f'{a}: {b}' for a, b in named) + f' }} = {tmp};')
        return ' '.join(out)

    def imp_bare(m):
        spec = resolve(path, m.group('spec'))
        deps.append(spec)
        return f'__require({json.dumps(spec)});'

    src = IMPORT_BARE_RE.sub(imp_bare, src)   # 先處理只為副作用的 import，避免被下一行的具名 import 吃進去
    src = IMPORT_RE.sub(imp, src)

    def exp_list(m):
        items = [p.strip() for p in m.group('list').split(',') if p.strip()]
        pairs = []
        for it in items:
            mm = re.match(r'^([A-Za-z_$][\w$]*)(?:\s+as\s+([A-Za-z_$][\w$]*))?$', it)
            if not mm:
                raise BundleError(f'{path}：看不懂的 export：{it}')
            pairs.append((mm.group(1), mm.group(2) or mm.group(1)))
        if m.group('spec'):
            spec = resolve(path, m.group('spec'))
            deps.append(spec)
            counter[0] += 1
            tmp = f'__m{counter[0]}'
            for local, name in pairs:
                exports.append((name, f'{tmp}.{local}'))
            return f'const {tmp} = __require({json.dumps(spec)});'
        for local, name in pairs:
            exports.append((name, local))
        return ''

    src = EXPORT_LIST_RE.sub(exp_list, src)

    def exp_star(m):
        spec = resolve(path, m.group('spec'))
        deps.append(spec)
        return f'__star(__exports, __require({json.dumps(spec)}));'

    src = EXPORT_STAR_RE.sub(exp_star, src)

    def exp_default_named(m):
        exports.append(('default', m.group('name')))
        return f"{m.group(1)}{m.group('kw')} {m.group('name')}"

    src = EXPORT_DEFAULT_NAMED_RE.sub(exp_default_named, src)
    src = EXPORT_DEFAULT_RE.sub(lambda m: f'{m.group(1)}__exports.default = ', src)

    def exp_decl(m):
        exports.append((m.group('name'), m.group('name')))
        return f"{m.group(1)}{m.group('kw')} {m.group('name')}"

    src = EXPORT_DECL_RE.sub(exp_decl, src)
    if re.search(r'^[ \t]*export\s', src, re.M):
        line = re.search(r'^[ \t]*export\s.*$', src, re.M).group(0)
        raise BundleError(f'{path}：不支援的 export 寫法：{line.strip()}')
    # 用 getter 匯出：呼叫端讀到的是模組跑完後的值，也保留 let 的即時值
    tail = ''.join(f'\n__def(__exports, {json.dumps(name)}, () => {expr});' for name, expr in exports if name != 'default' or expr != '__exports.default')
    return src + tail


RUNTIME = """
var __modules = {}, __cache = {};
function __def(o, k, get) { Object.defineProperty(o, k, { enumerable: true, configurable: true, get: get }); }
function __star(o, m) { Object.keys(m).forEach(function (k) { if (k !== 'default' && !(k in o)) __def(o, k, function () { return m[k]; }); }); }
function __require(id) {
  if (__cache[id]) return __cache[id];
  if (!__modules[id]) throw new Error('打包檔裡沒有模組 ' + id);
  var exp = __cache[id] = {};
  __modules[id].call(undefined, exp);
  return exp;
}
"""


def bundle_modules(root: Path, entry: str) -> str:
    order: list[str] = []
    bodies: dict[str, str] = {}

    def visit(path: str, stack: tuple = ()):
        if path in bodies:
            return
        if path in stack:
            raise BundleError(f'模組循環引用：{" → ".join(stack + (path,))}')
        f = root / path
        if not f.is_file():
            raise BundleError(f'找不到模組：{path}')
        deps: list[str] = []
        body = transform(path, f.read_text(encoding='utf-8'), deps)
        for d in deps:
            visit(d, stack + (path,))
        bodies[path] = body
        order.append(path)

    visit(entry)
    parts = [RUNTIME]
    for path in order:
        parts.append(f'__modules[{json.dumps(path)}] = function (__exports) {{ "use strict";\n{bodies[path]}\n}};')
    parts.append(f'(function () {{ function run() {{ __require({json.dumps(entry)}); }} if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", run); else run(); }})();')
    return '\n'.join(parts)


def safe_inline(js: str) -> str:
    return re.sub(r'</(script)', r'<\\/\1', js, flags=re.I)


def bundle_page(html_path: Path, root: Path) -> tuple[str, list[str]]:
    html = html_path.read_text(encoding='utf-8')
    rel_dir = html_path.parent.relative_to(root).as_posix()

    def local(href: str) -> Path:
        if re.match(r'^[a-z]+:', href) or href.startswith('//'):
            raise BundleError(f'頁面引用了外部網址：{href}（離線單檔不能用）')
        p = (html_path.parent / href).resolve()
        try:
            p.relative_to(root)
        except ValueError:
            raise BundleError(f'引用的檔案在網站根目錄外面：{href}')
        if not p.is_file():
            raise BundleError(f'找不到檔案：{href}')
        return p

    def css(m):
        text = local(m.group('href')).read_text(encoding='utf-8')
        if re.search(r'url\(\s*[\'"]?(?!data:)', text) or '@import' in text:
            raise BundleError(f'{m.group("href")} 裡有 url() 或 @import，請改成內嵌或移除後再打包')
        return f'<style>\n{text}\n</style>'

    html = re.sub(r'<link\s+rel="stylesheet"\s+href="(?P<href>[^"]+)"\s*/?>', css, html)

    def module(m):
        entry = posixpath.normpath(posixpath.join(rel_dir, m.group('src')))
        local(m.group('src'))
        return '<script>\n' + safe_inline(bundle_modules(root, entry)) + '\n</script>'

    html = re.sub(r'<script\s+type="module"\s+src="(?P<src>[^"]+)"\s*>\s*</script>', module, html)

    def classic(m):
        return '<script>\n' + safe_inline(local(m.group('src')).read_text(encoding='utf-8')) + '\n</script>'

    html = re.sub(r'<script\s+src="(?P<src>[^"]+)"\s*>\s*</script>', classic, html)
    left = re.findall(r'(?:src|href)="(?!#|data:|https?:)([^"]+)"', html)
    left = [x for x in left if not x.startswith('./?') and x not in ('./',)]
    if re.search(r'<script[^>]+type="module"', html):
        raise BundleError('頁面裡還有 inline 的 type="module" script，這個腳本不處理')
    stamp = f'<!-- 由 math-practice-kit/scripts/bundle_single.py 從 {html_path.relative_to(root).as_posix()} 打包；原始檔改了要重新打包，不要手改這個檔 -->\n'
    return stamp + html, left


def find_root(page: Path) -> Path:
    for d in [page.parent, *page.parents]:
        if (d / 'shared').is_dir():
            return d
    raise BundleError('往上找不到含 shared/ 的網站根目錄')


def license_notice(page: Path, root: Path) -> str:
    """把網站根目錄與遊戲資料夾裡的 LICENSE* 全文放進一段 HTML 註解：
    MIT 要求散布時附上著作權與授權聲明，單檔版沒有旁邊的 LICENSE 檔可以帶。"""
    seen, parts = set(), []
    for d in (root, page.parent):
        for f in sorted(d.glob('LICENSE*')):
            if f.is_file() and f.resolve() not in seen:
                seen.add(f.resolve())
                text = f.read_text(encoding='utf-8', errors='replace').replace('--', '- -').strip()
                parts.append(f'===== {f.name} =====\n{text}')
    if not parts:
        return ''
    return '<!--\n第三方授權聲明（打包時自動附上）\n\n' + '\n\n'.join(parts) + '\n-->\n'


def main() -> None:
    ap = argparse.ArgumentParser(description='把遊戲頁打包成單一 HTML（file:// 可玩）。')
    ap.add_argument('page', help='遊戲的 index.html、遊戲資料夾，或 my-log.html')
    ap.add_argument('out', help='輸出的 .html 檔')
    ap.add_argument('--force', action='store_true', help='輸出已存在時覆寫')
    args = ap.parse_args()
    page = Path(args.page).expanduser().resolve()
    if page.is_dir():
        page = page / 'index.html'
    out = Path(args.out).expanduser()
    if out.suffix != '.html':
        sys.exit('錯誤：輸出請給 .html 檔名')
    if out.exists() and not args.force:
        sys.exit(f'錯誤：輸出已存在：{out}（不覆寫；要覆寫請加 --force）')
    try:
        root = find_root(page)
        html, left = bundle_page(page, root)
    except BundleError as e:
        sys.exit(f'錯誤：{e}')
    notice = license_notice(page, root)
    if notice:
        low = html.lower()
        cut = low.find('<!doctype')
        cut = html.find('>', cut) + 1 if cut != -1 else 0
        html = html[:cut] + ('\n' if cut else '') + notice + html[cut:]
    else:
        print('注意：網站根目錄與遊戲資料夾都找不到 LICENSE 檔；分享前請手動附上授權聲明。')
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding='utf-8')
    print(f'已打包：{out.resolve()}（{len(html.encode("utf-8")) // 1024} KB）')
    if left:
        print('注意：還有沒內嵌的相對路徑（連結或圖片，單檔版點下去會失效）：' + '、'.join(sorted(set(left))))
    print('雙擊這個檔案就能玩；原始的伺服器版改了之後，要重新執行這個打包。')


if __name__ == '__main__':
    main()
AGENT_LAZYPACK_MATH_PRACTICE_KIT_SCRIPTS_BUNDLE_SINGLE_PY_AB746C9DA1

# math-practice-kit/scripts/check_game.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/scripts/check_game.py")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/scripts/check_game.py" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_SCRIPTS_CHECK_GAME_PY_C661706ADC'
#!/usr/bin/env python3
"""遊戲的瀏覽器檢查：開頁、玩一輪、觸發誤解、截圖桌機與手機寬，確認沒有錯誤而且是本機模式。

需要 Python 的 playwright 套件與 Chromium（不會自動安裝；缺少時會告訴你）。

用法：
  python3 check_game.py <網站根目錄> --game <遊戲代碼> [--query "content=linear-equation"] [--rounds 1]
  python3 check_game.py <單檔.html>                     # 打包好的單檔遊戲、六型小遊戲、my-log.html，用 file:// 開
  python3 check_game.py <網站根目錄> --page my-log.html # 網站根目錄底下的其他頁面
選項：
  --actions auto（預設）  依遊戲類型自動操作：step-board、chain-match、coord-plane、八型小遊戲、my-log
  --actions none          只開頁、截圖、檢查錯誤
  --actions <檔案.json>   自己寫的步驟（給其他遊戲用），格式見 references/step-board.md「瀏覽器實測」
  --out <資料夾>          截圖與結果 JSON 放這裡（預設 ./check-output）
  --levels a,b            coord-plane 只跑這幾關（預設全部）
  --then <頁面>           玩完後在同一個瀏覽器打開另一頁再檢查，例如 --then my-log.html（驗證誤解紀錄閉環）
結束碼：0＝全部通過；1＝有錯誤（console／page error、HTTP 4xx/5xx、外部網址請求、橫向捲動、自動操作失敗）。
伺服器由本腳本自己啟動，結束時一定關掉。
"""
from __future__ import annotations

import argparse
import json
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urlencode

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sys.exit('錯誤：找不到 Python 的 playwright 套件。請用已安裝 playwright 的 Python 執行（例如 python-tools-python），'
             '或自行安裝 playwright 與 Chromium 後再試。')

DESKTOP = {'width': 1280, 'height': 800}
MOBILE = {'width': 390, 'height': 844}


def free_port() -> int:
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def serve(root: Path, port: int):
    p = subprocess.Popen([sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1', '--directory', str(root)],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(100):
        with socket.socket() as s:
            if s.connect_ex(('127.0.0.1', port)) == 0:
                return p
        time.sleep(0.1)
    p.terminate()
    raise RuntimeError('本機伺服器沒有啟動')


class Check:
    def __init__(self):
        self.notes: list[str] = []
        self.failures: list[str] = []

    def note(self, msg):
        self.notes.append(msg)
        print('  ·', msg)

    def fail(self, msg):
        self.failures.append(msg)
        print('  ✗', msg)


# ---------------- 各類遊戲的自動操作 ----------------
def start_if_needed(page, c: Check):
    if page.locator('#player-input').count() and page.locator('#player-input').is_visible():
        page.fill('#player-input', '檢查員')
        page.click('#start-btn')
        page.wait_for_timeout(300)
        c.note('已用暱稱「檢查員」按下開始')


def auto_step_board(page, c: Check, rounds: int):
    page.wait_for_selector('#screen-play:not(.hidden)')
    for r in range(rounds):
        n = page.evaluate('() => window.__stepBoard.S.problem.steps.length')
        stem = page.evaluate('() => window.__stepBoard.S.problem.stem')
        c.note(f'第 {r + 1} 題：{stem}（{n} 步）')
        for i in range(n):
            page.wait_for_function(f'() => window.__stepBoard.S.stepIndex === {i}')
            if page.evaluate('() => window.__stepBoard.RULE_MODE'):
                wrong = page.evaluate('''() => { const B = window.__stepBoard; const right = B.ruleOfStep(B.S.problem.steps[B.S.stepIndex]);
                    return B.S.ruleChoices.find((x) => x !== right) || null; }''')
                if wrong:
                    page.click(f'#rule-pick [data-rule="{wrong}"]')
                    if '選錯這一步的規則' not in page.inner_text('#feedback'):
                        c.fail(f'第 {i + 1} 步選錯規則沒有出現診斷')
                right = page.evaluate('() => { const B = window.__stepBoard; return B.ruleOfStep(B.S.problem.steps[B.S.stepIndex]); }')
                page.click(f'#rule-pick [data-rule="{right}"]')
            rules = page.evaluate('() => window.__stepBoard.S.problem.steps[window.__stepBoard.S.stepIndex].diagnose.map((r) => r.kind)')
            for k, kind in enumerate(rules):
                pl = page.evaluate(f'''() => {{ const B = window.__stepBoard; const st = B.S.problem.steps[B.S.stepIndex];
                    return B.uiPlacementForRule(st, st.diagnose[{k}]); }}''')
                if not pl:
                    c.fail(f'第 {i + 1} 步規則 {kind} 在畫面上做不到')
                    continue
                page.click('#clear-btn')
                page.evaluate('(pl) => { for (const [s, card] of Object.entries(pl)) window.__stepBoard.placeCard(card, s); }', pl)
                page.click('#check-btn')
                got = page.evaluate('() => document.querySelector("#feedback").className')
                if 'err' not in got:
                    c.fail(f'第 {i + 1} 步規則 {kind} 沒有出現錯誤回饋')
            if rules:
                c.note(f'第 {i + 1} 步觸發 {len(rules)} 條誤解規則：{", ".join(rules)}')
            page.click('#clear-btn')
            # 正解：一張用滑鼠拖、其餘用「點卡片再點空格」
            ans = page.evaluate('() => window.__stepBoard.S.problem.steps[window.__stepBoard.S.stepIndex].accept[0]')
            for j, (slot, card) in enumerate(ans.items()):
                if j == 0:
                    a = page.locator(f'#tray [data-card="{card}"]').bounding_box()
                    b = page.locator(f'[data-slot="{slot}"]').bounding_box()
                    page.mouse.move(a['x'] + a['width'] / 2, a['y'] + a['height'] / 2)
                    page.mouse.down()
                    page.mouse.move(a['x'] + a['width'] / 2 + 12, a['y'] + a['height'] / 2 + 12, steps=3)
                    page.mouse.move(b['x'] + b['width'] / 2, b['y'] + b['height'] / 2, steps=10)
                    page.mouse.up()
                else:
                    page.click(f'#tray [data-card="{card}"]')
                    page.click(f'[data-slot="{slot}"]')
            if page.evaluate('(a) => Object.entries(a).some(([s, c]) => window.__stepBoard.S.placement[s] !== c)', ans):
                c.fail(f'第 {i + 1} 步用拖曳／點選放卡沒有放進去')
            page.click('#check-btn')
        page.wait_for_selector('#screen-review:not(.hidden)')
        c.note('完成一題，出現過程回顧')
        if r + 1 < rounds:
            page.click('#next-btn')
            page.wait_for_selector('#screen-play:not(.hidden)')


def auto_chain_match(page, c: Check, rounds: int):
    page.wait_for_selector('#screen-play:not(.hidden)')
    page.evaluate("() => window.__chainMatch.setMode('tap')")

    def tap(path):
        for p in path:
            page.click(f'.cell[data-x="{p["x"]}"][data-y="{p["y"]}"]')
        page.click('#submit-btn')

    bad = page.evaluate('''() => { const M = window.__chainMatch, S = M.S, rng = M.mulberry32(11);
        const n = Math.max(2, S.pack.minLen), dirs = [[-1,-1],[0,-1],[1,-1],[-1,0],[1,0],[-1,1],[0,1],[1,1]];
        for (let k = 0; k < 3000; k++) {
          const path = [{ x: Math.floor(rng() * S.board.cols), y: Math.floor(rng() * S.board.rows) }];
          while (path.length < n) {
            const last = path[path.length - 1];
            const opts = dirs.map(([dx, dy]) => ({ x: last.x + dx, y: last.y + dy }))
              .filter((q) => q.x >= 0 && q.y >= 0 && q.x < S.board.cols && q.y < S.board.rows && !path.some((p) => p.x === q.x && p.y === q.y));
            if (!opts.length) break;
            path.push(opts[Math.floor(rng() * opts.length)]);
          }
          if (path.length === n) { const r = M.judge(S.pack, S.board, path); if (!r.ok && r.counted) return path; }
        }
        return null; }''')
    if bad:
        tap(bad)
        page.wait_for_selector('#feedback.err')
        c.note('不成立的鏈：' + page.inner_text('#feedback').replace('\n', ' ')[:70])
    else:
        c.fail('找不到一條不成立的鏈')
    for r in range(rounds):
        good = page.evaluate('() => window.__chainMatch.findMove(window.__chainMatch.S.pack, window.__chainMatch.S.board)')
        tap(good)
        page.wait_for_selector('#feedback.ok')
        c.note('成立的鏈：' + page.inner_text('#feedback').replace('\n', ' ')[:70])
        page.wait_for_timeout(600)


def auto_coord_plane(page, c: Check, levels: list[str] | None):
    page.wait_for_selector('#screen-play:not(.hidden)')
    ids = page.evaluate('() => window.__coordPlane.LEVELS.map((l) => l.id)')
    for lid in (levels or ids):
        page.evaluate(f'() => window.__coordPlane.startLevel("{lid}")')
        tasks = page.evaluate('() => window.__coordPlane.S.level.tasks')
        triggered = []
        for t in range(tasks):
            wrong = page.evaluate('() => { const P = window.__coordPlane; return P.S.level.wrong(P.S.task); }')
            ltype = page.evaluate('() => window.__coordPlane.S.level.type')
            for w in wrong:
                apply_coord_answer(page, ltype, w['answer'])
                fb = page.evaluate('() => document.querySelector("#feedback").className + "|" + document.querySelector("#feedback").innerText')
                if 'err' not in fb.split('|')[0]:
                    c.fail(f'{lid}：誘答 {w["answer"]} 沒有出現錯誤回饋')
                triggered.append(w['err'])
            if ltype == 'battle':
                cells = page.evaluate('() => window.__coordPlane.S.task.battle.ships.flatMap((s) => s.cells)')
                for cell in cells:
                    apply_coord_answer(page, ltype, {'intended': cell, 'entered': cell})
                    if page.evaluate('() => window.__coordPlane.S.done'):
                        break
            else:
                sol = page.evaluate('() => { const P = window.__coordPlane; return P.S.level.solve(P.S.task); }')
                if ltype == 'twopoint':
                    for p in sol:
                        apply_coord_answer(page, ltype, p)
                elif ltype == 'match':
                    for a in sol:
                        apply_coord_answer(page, ltype, a)
                else:
                    apply_coord_answer(page, ltype, sol)
            if not page.evaluate('() => window.__coordPlane.S.done'):
                c.fail(f'{lid} 第 {t + 1} 題用正解沒有完成')
                break
            page.click('#next-btn')
        page.wait_for_selector('#screen-result:not(.hidden)')
        c.note(f'{lid}：玩完 {tasks} 題，觸發 {sorted(set(triggered))}')


def apply_coord_answer(page, ltype, ans):
    if ltype == 'choice':
        page.click(f'#choices [data-i="{ans}"]')
    elif ltype == 'match':
        page.click(f'#choices [data-i="{ans["eq"]}"]')
        page.evaluate('(j) => { const P = window.__coordPlane; P.pickPoint(P.S.task.points[j]); }', ans['point'])
        page.click('#confirm-btn')
    elif ltype == 'battle':
        click_lattice(page, ans['intended'])
        page.evaluate('(e) => window.__coordPlane.setBattleInput({ x: e.x, y: e.y })', ans['entered'])
        page.click('#confirm-btn')
    else:
        click_lattice(page, ans)
        page.click('#confirm-btn')


def click_lattice(page, p):
    """真的點在 SVG 上那個格點的位置（驗證點擊換算）。"""
    box = page.locator('#plane').bounding_box()
    u = box['width'] / 12
    page.mouse.click(box['x'] + (p['x'] + 6) * u, box['y'] + (6 - p['y']) * u)
    got = page.evaluate('() => window.__coordPlane.S.sel')
    if isinstance(got, dict) and (got.get('x'), got.get('y')) != (p['x'], p['y']):
        raise RuntimeError(f'點擊換算錯誤：想點 {p}，得到 {got}')


def auto_minigame(page, c: Check):
    kind = page.evaluate('''() => document.querySelector('#nline') ? 'estimate' : document.querySelector('.ocard, #cards.cards4') ? 'odd'
        : document.querySelector('#options') ? 'mcq' : document.querySelector('#ans') ? 'fill' : document.querySelector('#tf') ? 'tf'
        : document.querySelector('#steps') ? 'order' : document.querySelector('#left') ? 'match' : document.querySelector('#cards') ? 'memory' : 'unknown' ''')
    c.note(f'小遊戲類型：{kind}')
    if kind == 'mcq':
        n = page.evaluate('() => GAME.questions.length')
        for i in range(n):
            pick = page.evaluate('''(i) => { const q = GAME.questions.find((x) => document.querySelector('#question').innerHTML === m(x.q));
                return i === 0 ? q.options.findIndex((o) => !o.ok) : q.options.findIndex((o) => o.ok); }''', i)
            page.click(f'.opt[data-i="{pick}"]')
            page.click('#next')
    elif kind in ('fill', 'estimate'):
        n = page.evaluate('() => GAME.questions.length')
        for i in range(n):
            q = page.evaluate(f'() => GAME.questions[{i}]')
            if kind == 'fill':
                text = (q.get('wrong') or [{'match': '0'}])[0]['match'] if i == 0 else q['answers'][0]
            else:
                text = str(q['wrong'][0]['min']) if i == 0 and q.get('wrong') else str(round(q['value'], 2))
            page.fill('#ans', text)
            page.click('#submit')
            page.click('#next')
    elif kind == 'match':
        page.click('.tile[data-side="L"][data-key="0"]')
        if page.evaluate('() => (GAME.decoys || []).length'):
            page.click('.tile[data-side="R"][data-key="d0"]')
            page.wait_for_timeout(700)
        for i in range(page.evaluate('() => GAME.pairs.length')):
            page.click(f'.tile[data-side="L"][data-key="{i}"]')
            page.click(f'.tile[data-side="R"][data-key="{i}"]')
    elif kind == 'tf':
        for i in range(page.evaluate('() => GAME.statements.length')):
            ans = page.evaluate('''(i) => { const s = GAME.statements.find((x) => document.querySelector('#statement').innerHTML === m(x.text));
                return i === 0 ? !s.answer : s.answer; }''', i)
            page.click(f'#tf button[data-v="{"true" if ans else "false"}"]')
            page.click('#next')
    elif kind == 'order':
        for k in range(page.evaluate('() => GAME.sets.length')):
            if k == 0:
                page.click('#check')
            size = page.evaluate('() => order.length')
            for pos in range(size):
                cur = page.evaluate('() => order.slice()')
                if cur[pos] == pos:
                    continue
                page.click(f'.item[data-pos="{pos}"]')
                page.click(f'.item[data-pos="{cur.index(pos)}"]')
            page.click('#check')
            page.click('#next')
    elif kind == 'memory':
        deck = page.evaluate('() => deck.map((c) => ({ pair: c.pair, text: c.text }))')
        traps = page.evaluate('() => GAME.traps || []')
        if traps:
            a = next(i for i, d in enumerate(deck) if d['text'] == traps[0]['a'])
            b = next(i for i, d in enumerate(deck) if d['text'] == traps[0]['b'])
            page.click(f'.mcard[data-i="{a}"]')
            page.click(f'.mcard[data-i="{b}"]')
            page.wait_for_timeout(1300)
        done = set()
        for i, d in enumerate(deck):
            if d['pair'] in done:
                continue
            j = next(k for k, e in enumerate(deck) if e['pair'] == d['pair'] and k != i)
            page.click(f'.mcard[data-i="{i}"]')
            page.click(f'.mcard[data-i="{j}"]')
            done.add(d['pair'])
    elif kind == 'odd':
        for i in range(page.evaluate('() => GAME.rounds.length')):
            page.fill('#reason', '檢查用的理由')
            page.click(f'.ocard[data-i="{i % 4}"]')
            page.click('#next')
    else:
        c.fail('認不出小遊戲類型')
        return
    page.wait_for_selector('#result:not([hidden])', timeout=8000)
    c.note('結算：' + page.inner_text('#final') + '；' + page.inner_text('#errs').replace('\n', ' ')[:80] if page.is_visible('#errs') else '結算：' + page.inner_text('#final'))
    check_download(page, c, '#dl-log', 'minigame')


def auto_mylog(page, c: Check):
    page.wait_for_selector('#games')
    c.note(page.inner_text('#where')[:90])
    if page.is_enabled('#download'):
        check_download(page, c, '#download', 'my-log')
    else:
        c.note('沒有紀錄可以下載（這是空的瀏覽器）')


def check_download(page, c: Check, sel, source):
    with page.expect_download() as d:
        page.click(sel)
    dl = d.value
    path = dl.path()
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    ok = data.get('format') == 'math-practice-kit/mistake-log' and data.get('version') == 1 and data.get('source') == source and isinstance(data.get('games'), list)
    if not ok:
        c.fail(f'下載的 JSON 格式不對：{str(data)[:120]}')
    else:
        g = data['games'][0] if data['games'] else {}
        c.note(f'下載 {dl.suggested_filename}：{len(data["games"])} 個遊戲；第一個 {g.get("game")} 作答 {g.get("attempts")} 次、誤解 {[m["code"] for m in g.get("mistakes", [])]}')


def run_custom(page, c: Check, steps: list):
    for s in steps:
        if 'click' in s:
            page.click(s['click'])
        elif 'fill' in s:
            page.fill(s['fill'][0], s['fill'][1])
        elif 'wait' in s:
            page.wait_for_timeout(int(s['wait']))
        elif 'waitFor' in s:
            page.wait_for_selector(s['waitFor'])
        elif 'eval' in s:
            out = page.evaluate(s['eval'])
            if s.get('expect') is not None and out != s['expect']:
                c.fail(f'eval 結果 {out!r}，預期 {s["expect"]!r}：{s["eval"][:60]}')
        elif 'expectText' in s:
            sel, text = s['expectText']
            if text not in page.inner_text(sel):
                c.fail(f'{sel} 裡沒有「{text}」')
        else:
            c.fail(f'看不懂的步驟：{s}')
    c.note(f'自訂步驟 {len(steps)} 個跑完')


# ---------------- 主流程 ----------------
def main():
    ap = argparse.ArgumentParser(description='遊戲的瀏覽器檢查（playwright）。')
    ap.add_argument('target', help='網站根目錄（含 games/ 與 shared/）或單一 .html 檔')
    ap.add_argument('--game', help='網站根目錄底下的遊戲代碼（games/<代碼>/）')
    ap.add_argument('--page', help='網站根目錄底下的其他頁面，例如 my-log.html')
    ap.add_argument('--query', default='', help='額外的網址參數，例如 "content=linear-equation&mode=rule"')
    ap.add_argument('--actions', default='auto')
    ap.add_argument('--rounds', type=int, default=1)
    ap.add_argument('--levels', default='')
    ap.add_argument('--out', default='check-output')
    ap.add_argument('--then', default='', help='玩完後接著檢查的頁面（相對網站根目錄，或 .html 路徑）')
    args = ap.parse_args()

    target = Path(args.target).expanduser().resolve()
    out = Path(args.out).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    c = Check()
    server = None
    params = {'debug': '1'}
    query = urlencode(params) + (('&' + args.query) if args.query else '')
    if target.is_dir():
        if args.page:
            rel = args.page
        elif args.game:
            rel = f'games/{args.game}/'
        else:
            sys.exit('錯誤：網站根目錄要搭配 --game 或 --page')
        port = free_port()
        server = serve(target, port)
        origin = f'http://127.0.0.1:{port}/'
        url = f'{origin}{rel}?{query}'
        name = (args.game or Path(args.page).stem)
    elif target.suffix == '.html' and target.is_file():
        origin = 'file://'
        url = f'{target.as_uri()}?{query}'
        name = target.stem
    else:
        sys.exit('錯誤：目標要是網站根目錄或 .html 檔')
    print(f'檢查 {url}')
    errors, page_errors, bad, external = [], [], [], []
    result = {'url': url, 'ok': False}
    try:
        with sync_playwright() as pw:
            try:
                browser = pw.chromium.launch()
            except Exception as e:  # 缺瀏覽器時給清楚的訊息，不自動安裝
                sys.exit(f'錯誤：無法啟動 Chromium（{str(e).splitlines()[0]}）。請先安裝 playwright 的 Chromium。')
            ctx = browser.new_context(viewport=DESKTOP, accept_downloads=True)
            page = ctx.new_page()
            page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
            page.on('pageerror', lambda e: page_errors.append(str(e)))
            page.on('response', lambda r: bad.append(f'{r.status} {r.url}') if r.status >= 400 else None)
            page.on('request', lambda r: external.append(r.url) if not (r.url.startswith(origin) or r.url.startswith('data:') or r.url.startswith('blob:')) else None)
            page.goto(url)
            page.wait_for_load_state('load')
            start_if_needed(page, c)
            kind = page.evaluate('''() => window.__stepBoard ? 'step-board' : window.__chainMatch ? 'chain-match' : window.__coordPlane ? 'coord-plane'
                : (window.MyLog && document.querySelector('#games')) ? 'my-log' : (typeof GAME !== 'undefined' && document.querySelector('#play')) ? 'minigame' : 'other' ''')
            c.note(f'頁面類型：{kind}')
            badge = page.locator('#mode-badge')
            if badge.count():
                local = badge.is_visible()
                c.note(f'本機模式徽章：{"顯示" if local else "沒顯示"}')
                if not local:
                    c.fail('沒有進入本機模式（#mode-badge 沒顯示）')
            try:
                if args.actions == 'none':
                    pass
                elif args.actions != 'auto':
                    run_custom(page, c, json.loads(Path(args.actions).read_text(encoding='utf-8')))
                elif kind == 'step-board':
                    auto_step_board(page, c, args.rounds)
                elif kind == 'chain-match':
                    auto_chain_match(page, c, args.rounds)
                elif kind == 'coord-plane':
                    auto_coord_plane(page, c, [x for x in args.levels.split(',') if x] or None)
                elif kind == 'minigame':
                    auto_minigame(page, c)
                elif kind == 'my-log':
                    auto_mylog(page, c)
                else:
                    c.note('不認得的頁面：只檢查錯誤與截圖（可用 --actions <檔案.json> 自己寫步驟）')
            except Exception as e:
                c.fail(f'自動操作失敗：{str(e).splitlines()[0][:200]}')
            events = page.evaluate('''() => { try { const ev = (JSON.parse(localStorage.getItem('mg-local-db-v1')) || {}).events || [];
                const c = {}; for (const e of ev) { const k = e.game + ':' + e.kind; c[k] = (c[k] || 0) + 1; } return c; } catch (e) { return {}; } }''')
            if events:
                c.note(f'本機事件：{events}')
            page.screenshot(path=str(out / f'{name}-desktop.png'), full_page=True)
            hs_desktop = page.evaluate('() => document.documentElement.scrollWidth <= window.innerWidth')
            page.set_viewport_size(MOBILE)
            page.wait_for_timeout(300)
            hs_mobile = page.evaluate('() => document.documentElement.scrollWidth <= window.innerWidth')
            page.screenshot(path=str(out / f'{name}-mobile.png'), full_page=True)
            if not hs_desktop:
                c.fail('桌機寬度有橫向捲動')
            if not hs_mobile:
                c.fail('手機寬度（390px）有橫向捲動')
            if args.then:
                then_url = (origin + args.then) if server else Path(args.then).expanduser().resolve().as_uri()
                c.note(f'接著打開 {then_url}')
                page.set_viewport_size(DESKTOP)
                page.goto(then_url)
                page.wait_for_load_state('load')
                try:
                    if page.evaluate("() => !!(window.MyLog && document.querySelector('#games'))"):
                        auto_mylog(page, c)
                except Exception as e:
                    c.fail(f'接續頁面檢查失敗：{str(e).splitlines()[0][:200]}')
                page.screenshot(path=str(out / f'{name}-then.png'), full_page=True)
            browser.close()
    finally:
        if server:
            server.terminate()
            server.wait(timeout=5)
    for label, items in (('console error', errors), ('page error', page_errors), ('HTTP 錯誤', bad), ('外部網址請求', external)):
        if items:
            c.fail(f'{label}：{items[:5]}')
    result.update({'ok': not c.failures, 'notes': c.notes, 'failures': c.failures,
                   'screenshots': [str(out / f'{name}-desktop.png'), str(out / f'{name}-mobile.png')]})
    (out / f'{name}-check.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(('通過' if result['ok'] else '未通過') + f'：{name}（截圖與結果在 {out}）')
    sys.exit(0 if result['ok'] else 1)


if __name__ == '__main__':
    main()
AGENT_LAZYPACK_MATH_PRACTICE_KIT_SCRIPTS_CHECK_GAME_PY_C661706ADC

# math-practice-kit/scripts/check_items.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/scripts/check_items.py")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/scripts/check_items.py" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_SCRIPTS_CHECK_ITEMS_PY_FA48F3A1E9'
#!/usr/bin/env python3
"""check_items.py — 用 SymPy 驗證選擇題的答案。輸入就是 make_exam_docx.py 的 JSON 規格。

每個選擇題（含 variants 裡的每個變體）可以加一個 `check` 欄位，說明這題要怎麼驗。
沒有 `check` 的題目列為「未自動驗證」。規則改寫自 math-classroom-kit 的 quizlib.check_item（MIT）。

執行（三 Agent 共用 Python runtime，已含 SymPy）：
  source ~/.config/agent-tools/python-tools.env
  python-tools-python scripts/check_items.py <spec.json>
make_exam_docx.py 每次執行（含 --check）都會呼叫這支，驗不過就當成 ERROR 擋下。
exit code：0 全部通過（可能有未自動驗證的題目）、1 有題目驗不過或 check 寫錯。

──────────────── check 欄位（四種） ────────────────
答案字母一律看題目的 `answer`；`values`、`claims`、`means` 都照選項 A、B、C、D 的順序寫。

1. value：算出一個值的題目。
   {"kind": "value", "expect": "sqrt(12)+sqrt(27)"}
   {"kind": "value", "expect": "a+b", "solve": ["2a+b=7", "a+2b=8"]}       # 先解方程組再代入
   {"kind": "value", "expect": "6+8+sqrt(6^2+8^2)", "values": ["14", "14+sqrt(14)", "14+2sqrt(7)", "24"]}
   規則：正解選項的值等於 expect；其他三個選項都不等於；四個選項的值兩兩不同。
   values 省略時由選項文字換算（選項必須是純數學式，例如 "{5sqrt(3)}"、"{-frac(17,96)}"、"0"）。
2. form：要求「最簡根式」的題目，誘答選項的值可以和答案相同，但寫法不是最簡。
   {"kind": "form", "expect": "sqrt(72)"}                                  # 選項 "{6sqrt(2)}"、"{sqrt(72)}"、"{3sqrt(8)}"…
   規則：正解選項等於 expect 而且是最簡根式；其他選項不能「等於 expect 又是最簡」。
   最簡的判斷：根號內是沒有平方因數的整數、分母沒有根號、分數已約分。判斷不了時用
   "simplest": [true, false, false, true] 直接指定。
3. statement：「下列何者正確」，每個選項是一個可以判斷真假的敘述。
   {"kind": "statement", "claims": [["sqrt(2)*sqrt(8)", "4"], "sqrt(2)+sqrt(8) = sqrt(10)", "3sqrt(2) < 2sqrt(3)", false]}
   每個 claim 可寫成 [左式, 右式]（相等嗎）、含一個比較符號的字串（= == != < > <= >=），
   或 true／false（純文字敘述，自己判斷後填）。規則：剛好一個為真，而且就是正解選項。
4. relation：比大小。
   {"kind": "relation", "a": "3sqrt(2)", "b": "2sqrt(3)", "means": [">", "<", "=", "無法比較"]}
   means 寫每個選項代表的關係。規則：依 a、b 的真實大小，代表那個關係的選項剛好一個，而且就是正解。

算式寫法：SymPy 語法或和題目相同的標記都可以——sqrt(2)、frac(3,4)、2^3、5sqrt(3)（可省略乘號）、
pi、√、×、÷、−；大括號當括號用。字母會當成未知數（等式恆等就算相等，例如 (a+b)^2 和 a^2+2ab+b^2）。
規格檔只放自己寫的內容：SymPy 讀算式時內部會執行 eval，所以算式只允許數字、英文字母與運算符號。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from math import gcd
from pathlib import Path

try:
    import sympy as sp
    from sympy.parsing.sympy_parser import (convert_xor, implicit_multiplication_application, parse_expr,
                                            standard_transformations)
    HAVE_SYMPY = True
except ImportError:  # pragma: no cover
    HAVE_SYMPY = False

LETTERS = "ABCD"
SAFE = re.compile(r"^[0-9A-Za-z_+\-*/^().,\s]*$")
REL = re.compile(r"(<=|>=|!=|==|=|<|>)")
KINDS = ("value", "form", "statement", "relation")


class CheckError(ValueError):
    pass


# ══════════════════════ 算式 ══════════════════════
def to_sympy_text(src) -> str:
    """把題目用的標記寫法換成 SymPy 讀得懂的字串。"""
    s = str(src).strip()
    if s.startswith("{") and s.endswith("}") and s.count("{") == 1:
        s = s[1:-1]
    for a, b in (("√", "sqrt"), ("π", "pi"), ("×", "*"), ("÷", "/"), ("−", "-"), ("≤", "<="), ("≥", ">="),
                 ("≠", "!="), ("{", "("), ("}", ")"), ("　", " ")):
        s = s.replace(a, b)
    s = re.sub(r"\b(times|cdot)\b", "*", s)
    s = re.sub(r"\bdiv\b", "/", s)
    return s


def expr(src, evaluate=True):
    s = to_sympy_text(src)
    if not s or not SAFE.match(s) or "__" in s:
        raise CheckError(f"算式「{src}」含有不允許的字元（只能有數字、英文字母、運算符號；選項有中文時請寫 values）")
    local = {"frac": lambda a, b: a / b if evaluate else sp.Mul(a, sp.Pow(b, -1, evaluate=False), evaluate=False)}
    try:
        return parse_expr(s, local_dict=local, evaluate=evaluate,
                          transformations=standard_transformations + (implicit_multiplication_application, convert_xor))
    except Exception as e:  # SymPy 的錯誤種類很多，統一轉成這支的錯誤訊息
        raise CheckError(f"SymPy 讀不懂「{src}」：{type(e).__name__}") from None


def equal(x, y) -> bool:
    d = sp.simplify(sp.nsimplify(x - y) if (x - y).has(sp.Float) else x - y)
    if d == 0:
        return True
    if d.free_symbols:
        return False
    try:
        return abs(complex(sp.N(d, 30))) < 1e-12
    except (TypeError, ValueError):
        return False


def real_number(e, what):
    if e.free_symbols:
        raise CheckError(f"{what}「{e}」含有未知數，無法比大小")
    v = sp.N(e, 30)
    if not v.is_real:
        raise CheckError(f"{what}「{e}」不是實數")
    return v


def compare(a, b) -> str:
    if equal(a, b):
        return "="
    return ">" if real_number(a - b, "差") > 0 else "<"


def is_simplest(src) -> bool:
    """最簡根式：根號（n 次方根）內是沒有 n 次方因數的整數、分母沒有根號、分數已約分。"""
    e = expr(src, evaluate=False)
    for node in sp.preorder_traversal(e):
        if not isinstance(node, sp.Pow):
            continue
        base, k = node.args
        if k.is_Rational and not k.is_Integer and k.p == 1:         # sqrt、三次方根…
            n = k.q
            if not (base.is_Integer and base > 1):
                return False
            if any(m >= n for m in sp.factorint(int(base)).values()):
                return False
        elif k.is_negative and any(isinstance(m, sp.Pow) and m.args[1].is_Rational and not m.args[1].is_Integer
                                   for m in sp.preorder_traversal(base)):
            return False                                            # 分母有根號
    text = to_sympy_text(src)
    pairs = re.findall(r"(\d+)\s*/\s*(\d+)", text) + re.findall(r"frac\(\s*(\d+)\s*,\s*(\d+)\s*\)", text)
    return all(gcd(int(a), int(b)) == 1 and int(b) != 1 for a, b in pairs)          # 分數要約分、分母不能是 1


def claim_truth(cl) -> bool:
    if isinstance(cl, bool):
        return cl
    if isinstance(cl, list) and len(cl) == 2:
        return equal(expr(cl[0]), expr(cl[1]))
    if isinstance(cl, str):
        parts = REL.split(to_sympy_text(cl))
        if len(parts) != 3:
            raise CheckError(f"敘述「{cl}」要剛好一個比較符號")
        left, op, right = expr(parts[0]), parts[1], expr(parts[2])
        if op in ("=", "=="):
            return equal(left, right)
        if op == "!=":
            return not equal(left, right)
        rel = compare(left, right)
        return {"<": rel == "<", ">": rel == ">", "<=": rel in "<=", ">=": rel in ">="}[op]
    raise CheckError(f"看不懂的敘述格式：{cl!r}")


# ══════════════════════ 單題驗證 ══════════════════════
def option_values(chk, options, evaluate=True):
    raw = chk.get("values")
    if raw is None:
        raw = options
    if len(raw) != 4:
        raise CheckError("check.values 要剛好四個（照 A–D 順序）")
    return [expr(v, evaluate=evaluate) for v in raw], [str(v) for v in raw]


def check_one(q) -> str:
    """驗一題，通過時回傳一句說明，驗不過丟 CheckError。"""
    chk = q["check"]
    kind = chk.get("kind")
    if kind not in KINDS:
        raise CheckError(f"check.kind 必須是 {'／'.join(KINDS)}，收到「{kind}」")
    options = q.get("options")
    if isinstance(options, dict):
        options = [options.get(k, "") for k in LETTERS]
    if not isinstance(options, list) or len(options) != 4:
        raise CheckError("選擇題要剛好四個選項")
    ans = re.sub(r"[()（）\s]", "", str(q.get("answer", ""))).upper()
    if ans not in LETTERS or len(ans) != 1:
        raise CheckError(f"answer 必須是 A／B／C／D，收到「{q.get('answer')}」")
    ai = LETTERS.index(ans)

    if kind in ("value", "form"):
        target = expr(chk.get("expect", ""))
        if chk.get("solve"):
            eqs = []
            for e in chk["solve"]:
                left, sep, right = to_sympy_text(e).partition("=")
                if not sep:
                    raise CheckError(f"solve 的「{e}」要是等式")
                eqs.append(sp.Eq(expr(left), expr(right)))
            sols = sp.solve(eqs, dict=True)
            if len(sols) != 1:
                raise CheckError(f"solve 的方程式解出 {len(sols)} 組解，要剛好一組")
            target = sp.simplify(target.subs(sols[0]))
        vals, texts = option_values(chk, options)
        hits = [LETTERS[i] for i, v in enumerate(vals) if equal(v, target)]
        if kind == "value":
            if not equal(vals[ai], target):
                found = f"；等於答案的是 {'、'.join(hits)}" if hits else "；四個選項都不等於答案"
                raise CheckError(f"正解 {ans}（{texts[ai]}）不等於題目要的 {target}{found}")
            if len(hits) > 1:
                raise CheckError(f"不只一個選項等於答案：{'、'.join(hits)}")
            for i in range(4):
                for j in range(i + 1, 4):
                    if equal(vals[i], vals[j]):
                        raise CheckError(f"{LETTERS[i]}（{texts[i]}）和 {LETTERS[j]}（{texts[j]}）的值相同")
            return f"value：{ans}＝{target}，其他三個選項的值都不同"
        simp = chk.get("simplest") or [is_simplest(t) for t in texts]
        if len(simp) != 4:
            raise CheckError("check.simplest 要剛好四個")
        if not (equal(vals[ai], target) and simp[ai]):
            raise CheckError(f"正解 {ans}（{texts[ai]}）要等於 {target} 而且是最簡根式"
                             f"（等於：{equal(vals[ai], target)}，最簡：{simp[ai]}）")
        for i in range(4):
            if i != ai and equal(vals[i], target) and simp[i]:
                raise CheckError(f"{LETTERS[i]}（{texts[i]}）也是答案的最簡根式")
        return f"form：{ans} 是 {target} 的最簡根式，誘答 {sum(1 for i in range(4) if i != ai and equal(vals[i], target))} 個值相同但不是最簡"

    if kind == "statement":
        claims = chk.get("claims") or []
        if len(claims) != 4:
            raise CheckError("check.claims 要剛好四個（照 A–D 順序）")
        truth = [claim_truth(c) for c in claims]
        trues = [LETTERS[i] for i, t in enumerate(truth) if t]
        if trues != [ans]:
            raise CheckError(f"為真的敘述是 {'、'.join(trues) or '（沒有）'}，正解卻是 {ans}；必須剛好一個為真")
        return f"statement：只有 {ans} 為真"

    a, b = expr(chk.get("a", "")), expr(chk.get("b", ""))
    means = [str(m).strip() for m in chk.get("means") or []]
    if len(means) != 4:
        raise CheckError("check.means 要剛好四個（照 A–D 順序）")
    rel = compare(a, b)
    match = [LETTERS[i] for i, m in enumerate(means) if m in (rel, "==" if rel == "=" else rel)]
    if match != [ans]:
        raise CheckError(f"實際上 {a} {rel} {b}，代表「{rel}」的選項是 {'、'.join(match) or '（沒有）'}，正解卻是 {ans}")
    return f"relation：{a} {rel} {b}，正解 {ans}"


# ══════════════════════ 整份規格 ══════════════════════
def merge_variant(q, v):
    """變體只沿用題位的單元、層次、代碼等設定；題幹、選項、答案、詳解、check 一律用變體自己的。"""
    keep = {k: val for k, val in q.items()
            if k not in ("variants", "stem", "options", "answer", "solution", "check", "figure", "table", "source")}
    keep.update(v)
    return keep


def iter_choice(spec):
    for sec in spec.get("sections", []):
        if sec.get("type") != "choice":
            continue
        for n, q in enumerate(sec.get("questions", []), 1):
            where = f"{sec.get('title', '選擇題')} 第 {n} 題"
            yield where, q
            for k, v in enumerate(q.get("variants") or [], 1):
                yield f"{where}（變體 {k}）", merge_variant(q, v)


def check_spec(spec):
    """回傳 [(where, 'ok'|'fail'|'skip', 說明)]。"""
    if not HAVE_SYMPY:
        raise RuntimeError("找不到 SymPy：先 source ~/.config/agent-tools/python-tools.env，再用 python-tools-python")
    out = []
    for where, q in iter_choice(spec):
        if not q.get("check"):
            out.append((where, "skip", "沒有 check 欄位，未自動驗證"))
            continue
        try:
            out.append((where, "ok", check_one(q)))
        except CheckError as e:
            out.append((where, "fail", str(e)))
    return out


def main():
    ap = argparse.ArgumentParser(description="用 SymPy 驗證選擇題答案（check 欄位格式見本檔開頭說明）。")
    ap.add_argument("spec", type=Path)
    args = ap.parse_args()
    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    try:
        results = check_spec(spec)
    except RuntimeError as e:
        sys.exit(f"ERROR {e}")
    label = {"ok": "OK  ", "fail": "FAIL", "skip": "SKIP"}
    for where, status, msg in results:
        print(f"{label[status]} {where}：{msg}")
    n = {s: sum(1 for _, st, _ in results if st == s) for s in label}
    print(f"共 {len(results)} 題：通過 {n['ok']}、驗不過 {n['fail']}、未自動驗證 {n['skip']}")
    sys.exit(1 if n["fail"] else 0)


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_MATH_PRACTICE_KIT_SCRIPTS_CHECK_ITEMS_PY_FA48F3A1E9

# math-practice-kit/scripts/make_exam_docx.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/scripts/make_exam_docx.py")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/scripts/make_exam_docx.py" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_SCRIPTS_MAKE_EXAM_DOCX_PY_6D6941D013'
#!/usr/bin/env python3
"""make_exam_docx.py — 用一份 JSON 規格產生國中數學「題目卷」與「答案卷（含詳解＋雙向細目表）」Word 檔。

數學式寫在大括號裡（例：{frac(3,4)}、{x^2}、{sqrt(2)}、{cases(x+y=7; x-y=1)}），
腳本轉成 Word 原生方程式（OMML），不是圖片也不是純文字。圖只接受 PNG／JPEG。

執行（三 Agent 共用 Python runtime，已含 python-docx 與 lxml，不需安裝任何套件）：
  source ~/.config/agent-tools/python-tools.env
  python-tools-python scripts/make_exam_docx.py <spec.json> [--out-dir DIR] [--force]
                      [--check] [--separate-blueprint] [--verify-codes] [--variant K]

  --out-dir DIR          輸出資料夾（預設：spec.json 所在資料夾）
  --force                輸出檔已存在時覆寫（沒加就停下來報錯，exit 2，一個檔都不寫）
  --check                只做檢查（數學式語法、圖檔、配分、答案分布、Bloom 比例），不寫檔
  --separate-blueprint   雙向細目表另存一份 <stem>_雙向細目表.docx，不附在答案卷後面
  --verify-codes         用 ../math-concept-page/scripts/content_repo.py curriculum 核對每個課綱代碼真的存在
  --variant K            每個題位改用第 K 個變體（variants），出一份同型換數字的平行卷，檔名加「_變體K」

每次執行（含 --check）都會用同資料夾的 check_items.py（SymPy）驗選擇題答案：有 check 欄位的題目
驗不過就是 ERROR；沒有 check 的選擇題 WARN「未自動驗證」。check 的四種寫法見 check_items.py 開頭說明。

輸出：<stem>_題目卷.docx、<stem>_答案卷.docx（詳解＋雙向細目表＋逐題對照＋答案分布），
      加 --separate-blueprint 時另有 <stem>_雙向細目表.docx。
exit code：0 成功（可能有 WARN）、1 規格有錯（ERROR）、2 輸出檔已存在。

──────────────── JSON 規格 ────────────────
{
  "meta": {
    "school": "",                      # 選填，標題最前面
    "school_year": "115",              # 學年度
    "semester": "一",                  # 學期
    "grade": "八年級",
    "subject": "數學",                 # 預設「數學」
    "exam_name": "第一次段考",
    "scope": "第三冊 第1章～第2章",     # 考試範圍
    "total_points": 100,               # 預設 100；總分不符會 WARN
    "time_minutes": 45,                # 選填：作答時間（分鐘），印在題目卷與答案卷表頭
    "title": "",                       # 選填：整個標題自己寫（不含「題目卷／答案卷」字樣）
    "file_stem": "",                   # 選填：輸出檔名前綴，預設 <grade><subject><exam_name>
    "bloom_levels": 4,                 # 4（記憶 理解 應用 分析，預設）或 6（再加 評鑑 創造）
    "bloom_target": {"記憶": 10, "理解": 20, "應用": 40, "分析": 30},  # 選填，百分比；
                                       #   6 級預設 記憶10 理解20 應用35 分析20 評鑑10 創造5
    "blueprint_rows": "unit",          # 細目表的列：unit＝單元（預設），codes＝學習內容代碼＋敘述
    "code_names": {"A-7-2": "一元一次方程式的意義"}  # 選填：覆寫 codes 模式的列名（預設查 curriculum）
  },
  "layout": {                          # 全部選填
    "font_cjk": "標楷體", "font_latin": "Times New Roman", "font_size": 12,
    "margin_cm": 1.8, "space_lines": 6, # 非選每小題預設留幾行作答空白
    "confidence_boxes": false          # true：每題選擇題後面印「□ 有把握　□ 沒把握」（信心勾選）
  },
  "sections": [
    {
      "title": "一、選擇題", "type": "choice",
      "note": "",                      # 選填；空白時自動寫「每題 X 分，共 Y 分」
      "points_each": 4,                # 每題配分（題目內 points 可覆寫）
      "questions": [
        {
          "unit": "2-1 平方根",          # unit 模式下雙向細目表的列（章節）
          "bloom": "應用",               # 層次名稱（也接受「第3級（應用）」或數字）；四級模式下評鑑、創造併入分析
          "codes": ["N-8-1"],           # 學習內容代碼，一律用 content_repo.py curriculum 查；
                                        #   codes 模式下歸在第一個代碼那一列
          "perf": ["n-IV-5"],           # 選填：學習表現代碼
          "stem": "計算 {sqrt(12)+sqrt(27)} 之值為何？",   # 可用 \n 換行（逐行列步驟）
          "options": ["{5sqrt(3)}", "{sqrt(39)}", "{6sqrt(3)}", "{13sqrt(3)}"],  # 或 {"A":…,"B":…}
          "answer": "A",
          "solution": "第一行\\n第二行",   # 字串（\\n 分行）或字串陣列；只出現在答案卷
          "figure": {"path": "fig1.png", "width_cm": 5.5, "caption": "圖(一)", "align": "center"},
          "table": [["x", "1", "2"], ["y", "3", "5"]],   # 選填：資料表，第一列當表頭；格內可用 \n
          "source": "改編自 103-03",     # 選填：只出現在答案卷；寫法見 references/exam-paper.md〈出處〉
          "bloom_reason": "給定兩股求斜邊",  # 選填：層次判定理由，印在答案卷詳解後
          "topic": "根式加減",            # 選填：題型名稱（間隔複習用），印在答案卷標籤
          "check": {"kind": "value", "expect": "sqrt(12)+sqrt(27)"},   # 選填：SymPy 驗答案
          "variants": [                   # 選填：同一題位的換數字版本，各自有 stem／options／answer／solution／check
            {"stem": "計算 {sqrt(8)+sqrt(18)} 之值為何？", "options": [...], "answer": "C",
             "solution": "…", "check": {"kind": "value", "expect": "sqrt(8)+sqrt(18)"}}
          ]
        }
      ]
    },
    {
      "title": "二、非選擇題", "type": "essay",
      "questions": [
        {
          "unit": "2-3 畢氏定理", "codes": ["S-8-6"], "source": "自編",
          "stem": "情境或題幹", "figure": {...}, "table": [...],
          "parts": [
            {"label": "(1)", "bloom": "理解", "points": 4, "text": "小題題目",
             "codes": ["A-7-2"], "perf": ["a-IV-2"],   # 選填：小題自己的代碼，沒寫就沿用大題的
             "rubric": ["3 分…", "2 分…", "1 分…", "0 分…"],  # 選填：會考式 0～3 分規準，印在答案卷
             "answer": "答案", "solution": "詳解", "bloom_reason": "選填",
             "space_lines": 5, "figure": {...}, "table": [...]}
          ]
        }
      ]
    }
  ]
}
路徑（figure.path）一律相對於 spec.json 所在資料夾。
非選題的 variants：變體裡的 parts 依序覆蓋原小題的 text／answer／solution，配分、層次、代碼沿用原小題。

──────────────── 數學標記（大括號裡面） ────────────────
  frac(a,b) 分數   sqrt(x) 根號   sqrt[3](x) 三次方根   x^2、x^{n+1}、10^(-3) 上標   x_1 下標
  cases(式1; 式2) 聯立式（左大括號）   abs(x) 絕對值   bar(AB) 線段（上橫線）   arc(AB) 弧
  "公分" 引號內是直立中文   * → ×   - → −   <= ≥ != → ≤ ≥ ≠   +- → ±
  符號名：pi π、deg °、times ×、div ÷、pm ±、cdot ·、perp ⊥、parallel ∥、angle ∠、tri △、
          cong ≅、sim ∼、therefore ∴、because ∵、theta θ、alpha α、beta β、inf ∞
  純文字裡要真的印出大括號就寫 \\{ 與 \\}。
  片段開頭或結尾若是 =、<、>、≤、≥、≠、×、÷，腳本會把它移到片段外當一般文字
  （LibreOffice 會在這種片段前面多畫一個「¿」）。
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

try:
    from docx import Document
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor
except ImportError:  # pragma: no cover
    sys.exit("ERROR 找不到 python-docx：先 source ~/.config/agent-tools/python-tools.env，再用 python-tools-python 執行")

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_items  # noqa: E402  同資料夾的 SymPy 驗答案工具（沒有 SymPy 時仍可匯入）

BLOOM4 = ["記憶", "理解", "應用", "分析"]
BLOOM6 = ["記憶", "理解", "應用", "分析", "評鑑", "創造"]
DEFAULT_TARGET = {4: {"記憶": 10, "理解": 20, "應用": 40, "分析": 30},
                  6: {"記憶": 10, "理解": 20, "應用": 35, "分析": 20, "評鑑": 10, "創造": 5}}
BLOOM_ALIAS = {"評估": "評鑑", "評價": "評鑑", "創作": "創造", "remember": "記憶", "understand": "理解",
               "apply": "應用", "analy": "分析", "evaluat": "評鑑", "creat": "創造"}
ROW_MODES = {"unit": "unit", "單元": "unit", "codes": "codes", "code": "codes", "學習內容": "codes", "content": "codes"}
LETTERS = "ABCD"
RISKY_PLAIN = set("⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉√∼≈")
FIGURE_WORDS = re.compile(r"如圖|右圖|下圖|附圖|圖\s*[(（]")
LEAK_WORDS = ["答案", "詳解", "解析", "正解"] + [f"第{i}級" for i in range(1, 7)] + BLOOM6
CODE_RE = re.compile(r"^[NASGFD]-[789]-\d{1,2}$")
PERF_RE = re.compile(r"^[nasgfd]-IV-\d{1,2}$")


class SpecError(ValueError):
    pass


# ══════════════════════ 數學標記 → OMML ══════════════════════
FUNCS = {"frac", "sqrt", "cases", "abs", "bar", "arc"}
SYMBOLS = {
    "pi": "π", "deg": "°", "times": "×", "div": "÷", "pm": "±", "cdot": "·", "perp": "⊥",
    "parallel": "∥", "angle": "∠", "tri": "△", "cong": "≅", "sim": "∼", "therefore": "∴",
    "because": "∵", "theta": "θ", "alpha": "α", "beta": "β", "inf": "∞",
}
OPS2 = {"<=": "≤", ">=": "≥", "!=": "≠", "+-": "±", "->": "→"}
OPS1 = {"*": "×", "-": "−"}
EDGE_OPS = ["<=", ">=", "!=", "=", "<", ">", "≤", "≥", "≠", "×", "÷", "*"]


class MathBuilder:
    """把大括號內的小語言解析成 OMML 元素。每個方法回傳 lxml 元素或元素清單。"""

    def __init__(self, font_cjk: str, size_pt: float):
        self.font_cjk = font_cjk
        self.sz = str(int(round(size_pt * 2)))

    # ── 元素工具 ──
    @staticmethod
    def el(tag, *children, **attrs):
        e = OxmlElement(tag)
        for k, v in attrs.items():
            e.set(qn(k), v)
        for c in children:
            if isinstance(c, list):
                for cc in c:
                    e.append(cc)
            elif c is not None:
                e.append(c)
        return e

    def run(self, text: str, normal: bool = False):
        r = OxmlElement("m:r")
        if normal:
            rpr = OxmlElement("m:rPr")
            rpr.append(OxmlElement("m:nor"))
            r.append(rpr)
        wrpr = OxmlElement("w:rPr")
        f = OxmlElement("w:rFonts")
        f.set(qn("w:ascii"), "Cambria Math")
        f.set(qn("w:hAnsi"), "Cambria Math")
        if normal:
            f.set(qn("w:eastAsia"), self.font_cjk)
        wrpr.append(f)
        sz = OxmlElement("w:sz")
        sz.set(qn("w:val"), self.sz)
        wrpr.append(sz)
        r.append(wrpr)
        t = OxmlElement("m:t")
        t.set(qn("xml:space"), "preserve")
        t.text = text
        r.append(t)
        return r

    def e(self, nodes):
        return self.el("m:e", nodes or [self.run("")])

    def frac(self, num, den):
        return self.el("m:f", self.el("m:num", num), self.el("m:den", den))

    def sup(self, base, s):
        return self.el("m:sSup", self.e(base), self.el("m:sup", s))

    def sub(self, base, s):
        return self.el("m:sSub", self.e(base), self.el("m:sub", s))

    def rad(self, x, deg=None):
        pr = self.el("m:radPr", self.el("m:degHide", **{"m:val": "0" if deg else "1"}))
        return self.el("m:rad", pr, self.el("m:deg", deg or []), self.e(x))

    def delim(self, x, beg, end):
        pr = self.el("m:dPr", self.el("m:begChr", **{"m:val": beg}), self.el("m:endChr", **{"m:val": end}))
        return self.el("m:d", pr, self.e(x))

    def cases(self, rows):
        arr = self.el("m:eqArr", [self.e(r) for r in rows])
        return self.delim([arr], "{", "")

    def bar(self, x):
        return self.el("m:bar", self.el("m:barPr", self.el("m:pos", **{"m:val": "top"})), self.e(x))

    def arc(self, x):
        # Word 的 overparen（U+23DC，會依字寬拉長）；用 m:acc 放弧字元，LibreOffice 會畫成撇號
        pr = self.el("m:groupChrPr", self.el("m:chr", **{"m:val": "⏜"}),
                     self.el("m:pos", **{"m:val": "top"}), self.el("m:vertJc", **{"m:val": "bot"}))
        return self.el("m:groupChr", pr, self.e(x))

    # ── 解析 ──
    def parse(self, src: str):
        self.s, self.i = src, 0
        nodes = self._seq("")
        if self.i < len(self.s):
            raise SpecError(f"數學式多了「{self.s[self.i]}」：{{{src}}}")
        return nodes

    def _ws(self):
        while self.i < len(self.s) and self.s[self.i] in " \t\n":
            self.i += 1

    def _peek(self, n=1):
        return self.s[self.i:self.i + n]

    def _expect(self, ch):
        self._ws()
        if self._peek() != ch:
            got = self._peek() or "結尾"
            raise SpecError(f"數學式這裡需要「{ch}」，卻遇到「{got}」：{{{self.s}}}")
        self.i += 1

    def _seq(self, stops: str):
        out = []
        while True:
            self._ws()
            if self.i >= len(self.s) or (self._peek() and self._peek() in stops):
                return out
            atoms = self._atoms()
            last = atoms.pop()
            while True:
                self._ws()
                c = self._peek()
                if c in ("^", "_"):
                    self.i += 1
                    arg = self._script_arg()
                    last = [self.sup(last, arg) if c == "^" else self.sub(last, arg)]
                else:
                    break
            for a in atoms:
                out.extend(a)
            out.extend(last)

    def _script_arg(self):
        self._ws()
        c = self._peek()
        if c == "{":
            self.i += 1
            inner = self._seq("}")
            self._expect("}")
            return inner
        if c == "(":
            self.i += 1
            inner = self._seq(")")
            self._expect(")")
            return inner
        if c == "-":
            self.i += 1
            return [self.run("−")] + self._script_arg()
        if c.isdigit():
            m = re.match(r"\d+(\.\d+)?", self.s[self.i:])
            self.i += m.end()
            return [self.run(m.group())]
        if c.isascii() and c.isalpha():
            word = re.match(r"[A-Za-z]+", self.s[self.i:]).group()
            if word not in SYMBOLS and word not in FUNCS:
                self.i += 1  # x^ab 只把 a 當上標；要整串請寫 x^{ab}
                return [self.run(c)]
        return self._atoms()[0]

    def _func_args(self, n_sep: str):
        """讀 (a , b ; c …)，回傳每個參數的節點清單。"""
        self._expect("(")
        args = []
        while True:
            args.append(self._seq(n_sep + ")"))
            c = self._peek()
            if c == ")":
                self.i += 1
                return args
            if c and c in n_sep:
                self.i += 1
                continue
            raise SpecError(f"函數括號沒有關起來：{{{self.s}}}")

    def _atoms(self):
        """回傳 atom 清單（每個 atom 是節點清單）；上下標只套在最後一個 atom。"""
        self._ws()
        s, i = self.s, self.i
        c = s[i]
        if c.isdigit() or (c == "." and i + 1 < len(s) and s[i + 1].isdigit()):
            m = re.match(r"\d*\.?\d+", s[i:])
            self.i += m.end()
            return [[self.run(m.group())]]
        if c.isascii() and c.isalpha():
            m = re.match(r"[A-Za-z]+", s[i:])
            word = m.group()
            after = s[i + m.end():].lstrip()
            if word in FUNCS and after[:1] in ("(", "["):
                self.i += m.end()
                return [[self._func(word)]]
            if word in SYMBOLS:
                self.i += m.end()
                return [[self.run(SYMBOLS[word])]]
            self.i += m.end()
            return [[self.run(ch)] for ch in word]
        if c == "(":
            self.i += 1
            inner = self._seq(")")
            self._expect(")")
            return [[self.run("(")] + inner + [self.run(")")]]
        if c == "[":
            self.i += 1
            inner = self._seq("]")
            self._expect("]")
            return [[self.run("[")] + inner + [self.run("]")]]
        if c == "{":
            self.i += 1
            inner = self._seq("}")
            self._expect("}")
            return [inner]
        if c == '"':
            j = s.find('"', i + 1)
            if j < 0:
                raise SpecError(f"引號沒有關起來：{{{s}}}")
            self.i = j + 1
            return [[self.run(s[i + 1:j], normal=True)]]
        if c in ")]}":
            raise SpecError(f"多了一個「{c}」：{{{s}}}")
        two = s[i:i + 2]
        if two in OPS2:
            self.i += 2
            return [[self.run(OPS2[two])]]
        self.i += 1
        return [[self.run(OPS1.get(c, c))]]

    def _func(self, name):
        if name == "frac":
            args = self._func_args(",")
            if len(args) != 2:
                raise SpecError(f"frac 需要兩個參數 frac(分子,分母)：{{{self.s}}}")
            return self.frac(args[0], args[1])
        if name == "sqrt":
            deg = None
            self._ws()
            if self._peek() == "[":
                self.i += 1
                deg = self._seq("]")
                self._expect("]")
            args = self._func_args("")
            return self.rad(args[0], deg)
        if name == "cases":
            rows = self._func_args(";")
            return self.cases(rows)
        args = self._func_args("")
        if name == "abs":
            return self.delim(args[0], "|", "|")
        if name == "bar":
            return self.bar(args[0])
        return self.arc(args[0])

    def omath(self, src: str):
        node = self.el("m:oMath", self.parse(src))
        self._merge_runs(node)
        return node

    MERGEABLE = re.compile(r"^[0-9A-Za-z.°\u0391-\u03c9]+$")

    def _merge_runs(self, node):
        """相鄰的英數字 m:r 併成一個（LibreOffice 會在分開的字母之間加空隙，如「2 a b」）。"""
        mt = qn("m:t")
        prev = None
        for child in list(node):
            if child.tag == qn("m:r") and child.find(qn("m:rPr")) is None \
                    and self.MERGEABLE.match(child.find(mt).text or ""):
                if prev is not None:
                    prev.find(mt).text += child.find(mt).text
                    node.remove(child)
                    continue
                prev = child
            else:
                prev = None
                self._merge_runs(child)


def split_math(text: str):
    """把字串拆成 [('text', s) | ('math', s)]；大括號可巢狀，\\{ \\} 是字面大括號。"""
    out, buf, i, n = [], [], 0, len(text)
    while i < n:
        c = text[i]
        if c == "\\" and i + 1 < n and text[i + 1] in "{}":
            buf.append(text[i + 1])
            i += 2
            continue
        if c == "{":
            depth, j = 1, i + 1
            while j < n and depth:
                depth += {"{": 1, "}": -1}.get(text[j], 0)
                j += 1
            if depth:
                raise SpecError(f"大括號沒有成對：{text}")
            if buf:
                out.append(("text", "".join(buf)))
                buf = []
            out.append(("math", text[i + 1:j - 1]))
            i = j
            continue
        if c == "}":
            raise SpecError(f"多了一個「}}」：{text}")
        buf.append(c)
        i += 1
    if buf:
        out.append(("text", "".join(buf)))
    return peel_edge_ops(out)


def peel_edge_ops(segs):
    """片段開頭／結尾的關係符號移到片段外（LibreOffice 遇到會補「¿」）。"""
    out = []
    for kind, s in segs:
        if kind != "math":
            out.append((kind, s))
            continue
        core, head, tail = s.strip(), "", ""
        changed = True
        while changed and core:
            changed = False
            for op in EDGE_OPS:
                if core.startswith(op):
                    head += OPS2.get(op, OPS1.get(op, op))
                    core = core[len(op):].lstrip()
                    changed = True
                    break
        changed = True
        while changed and core:
            changed = False
            for op in EDGE_OPS:
                if core.endswith(op):
                    tail = OPS2.get(op, OPS1.get(op, op)) + tail
                    core = core[: -len(op)].rstrip()
                    changed = True
                    break
        if head:
            out.append(("text", head))
        if core:
            out.append(("math", core))
        if tail:
            out.append(("text", tail))
    return out


# ══════════════════════ 規格正規化與檢查 ══════════════════════
def norm_bloom(v, where, levels, rep):
    """接受層次名稱、「第3級（應用）」、數字 1–6 或英文；四級模式下評鑑、創造併入分析。"""
    s = str(v if v is not None else "")
    found = next((b for b in BLOOM6 if b in s), None)
    if not found:
        found = next((b for k, b in BLOOM_ALIAS.items() if k in s.lower()), None)
    if not found:
        m = re.search(r"[1-6]", s)
        found = BLOOM6[int(m.group()) - 1] if m else None
    if not found:
        raise SpecError(f"{where}：bloom 必須是 {'／'.join(levels)}，收到「{s}」")
    if found not in levels:
        rep.warn(f"{where}：四級模式把「{found}」併入「分析」；要分開請設 meta.bloom_levels = 6")
        found = "分析"
    return found


def as_lines(v):
    if v is None:
        return []
    if isinstance(v, list):
        return [str(x) for x in v]
    return str(v).split("\n")


def as_options(v, where):
    if isinstance(v, dict):
        try:
            return [str(v[k]) for k in LETTERS]
        except KeyError:
            raise SpecError(f"{where}：options 需要 A、B、C、D 四個鍵")
    if isinstance(v, list) and len(v) == 4:
        return [str(x) for x in v]
    raise SpecError(f"{where}：選擇題要剛好四個選項")


class Report:
    def __init__(self):
        self.errors, self.warns = [], []

    def err(self, m):
        self.errors.append(m)

    def warn(self, m):
        self.warns.append(m)


def apply_variant(spec, k, rep: Report):
    """把每個有 variants 的題位換成第 k 個變體（k 從 1 起算）；變體不夠的題目沿用原題並 WARN。"""
    for sec in spec.get("sections", []):
        for n, q in enumerate(sec.get("questions", []), 1):
            vs = q.get("variants") or []
            if not vs:
                continue
            if k > len(vs):
                rep.warn(f"{sec.get('title', '')} 第 {n} 題只有 {len(vs)} 個變體，這份沿用原題")
                continue
            v = vs[k - 1]
            merged = check_items.merge_variant(q, v)
            if q.get("parts"):
                vparts = v.get("parts") or []
                merged["parts"] = [{**qp, **(vparts[i] if i < len(vparts) else {})} for i, qp in enumerate(q["parts"])]
            sec["questions"][n - 1] = merged


def check_variants(spec, mb, rep: Report):
    """--check 時把所有變體也檢查一遍：題幹、四個選項、答案字母、數學式語法。"""
    n_var = 0
    for sec in spec.get("sections", []):
        for n, q in enumerate(sec.get("questions", []), 1):
            for k, v in enumerate(q.get("variants") or [], 1):
                n_var += 1
                where = f"{sec.get('title', '')} 第 {n} 題（變體 {k}）"
                if not isinstance(v, dict):
                    rep.err(f"{where}：變體要寫成物件")
                    continue
                if sec.get("type") == "choice":
                    if not v.get("stem") or not v.get("options") or not v.get("answer"):
                        rep.err(f"{where}：選擇題變體要有自己的 stem、options、answer")
                        continue
                    try:
                        as_options(v["options"], where)
                    except SpecError as e:
                        rep.err(str(e))
                texts = [v.get("stem", "")] + list(v.get("options") or []) + as_lines(v.get("solution"))
                for part in v.get("parts") or []:
                    texts += [part.get("text", ""), str(part.get("answer", ""))] + as_lines(part.get("solution"))
                for t in texts:
                    try:
                        for kind, seg in split_math(str(t)):
                            if kind == "math":
                                mb.parse(seg)
                    except SpecError as e:
                        rep.err(f"{where}：{e}")
    return n_var


def load_spec(path: Path, rep: Report, variant: int = 0):
    spec = json.loads(path.read_text(encoding="utf-8"))
    if variant:
        apply_variant(spec, variant, rep)
    meta = spec.get("meta", {})
    meta.setdefault("subject", "數學")
    layout = {"font_cjk": "標楷體", "font_latin": "Times New Roman", "font_size": 12,
              "margin_cm": 1.8, "space_lines": 6}
    layout.update(spec.get("layout", {}))
    base = path.parent
    if not spec.get("sections"):
        rep.err("規格裡沒有 sections")
    try:
        nlev = int(meta.get("bloom_levels", 4))
    except (TypeError, ValueError):
        nlev = 0
    if nlev not in (4, 6):
        rep.err(f"meta.bloom_levels 只能是 4 或 6，收到「{meta.get('bloom_levels')}」")
        nlev = 4
    levels = BLOOM4 if nlev == 4 else BLOOM6
    meta["_levels"] = levels
    meta["_target"] = meta.get("bloom_target") or DEFAULT_TARGET[nlev]
    for k in meta["_target"]:
        if k not in levels:
            rep.warn(f"meta.bloom_target 的「{k}」不在目前的 {nlev} 級層次裡")
    mode = ROW_MODES.get(str(meta.get("blueprint_rows", "unit")))
    if not mode:
        rep.err("meta.blueprint_rows 只能是 unit（單元）或 codes（學習內容）")
        mode = "unit"
    meta["_rows"] = mode
    items = []  # 給雙向細目表用的逐題資料
    sections = []
    for si, sec in enumerate(spec.get("sections", [])):
        typ = sec.get("type")
        if typ not in ("choice", "essay"):
            rep.err(f"第 {si+1} 個 section：type 必須是 choice 或 essay")
            continue
        sec = dict(sec)
        qs = []
        for qi, q in enumerate(sec.get("questions", []), 1):
            where = f"{sec.get('title', typ)} 第 {qi} 題"
            q = dict(q)
            try:
                q["unit"] = str(q.get("unit") or "（未分章節）")
                if not q.get("stem"):
                    rep.err(f"{where}：缺 stem")
                check_figure(q.get("figure"), base, where, rep)
                src = str(q.get("source") or "")
                if len(src) > 40:
                    rep.warn(f"{where}：出處超過 40 字，建議縮短成「改編自 113-05」這類寫法（答案卷會換行顯示）")
                if typ == "choice":
                    q["bloom"] = norm_bloom(q.get("bloom"), where, levels, rep)
                    q["options"] = as_options(q.get("options"), where)
                    ans = re.sub(r"[()（）\s]", "", str(q.get("answer", ""))).upper()
                    if ans not in LETTERS or len(ans) != 1:
                        rep.err(f"{where}：answer 必須是 A／B／C／D，收到「{q.get('answer')}」")
                    q["answer"] = ans
                    pts = q.get("points", sec.get("points_each"))
                    if pts is None:
                        rep.err(f"{where}：沒有配分（points 或 section 的 points_each）")
                        pts = 0
                    q["points"] = float(pts)
                    if not as_lines(q.get("solution")):
                        rep.warn(f"{where}：沒有 solution，答案卷只會有答案")
                    if len(set(q["options"])) < 4:
                        rep.warn(f"{where}：有重複的選項")
                    for o in q["options"]:
                        if "以上皆" in o:
                            rep.warn(f"{where}：選項不要用「以上皆是／以上皆非」")
                    if FIGURE_WORDS.search(q.get("stem", "")) and not q.get("figure"):
                        rep.warn(f"{where}：題幹提到圖，但沒有 figure")
                    items.append({"label": "", "unit": q["unit"], "bloom": q["bloom"], "points": q["points"],
                                  "codes": q.get("codes", []), "perf": q.get("perf", []),
                                  "answer": ans, "kind": "choice"})
                    q["_item"] = items[-1]
                else:
                    parts = q.get("parts") or []
                    if not parts:
                        rep.err(f"{where}：非選題要有 parts")
                    q["parts"] = []
                    has_fig = bool(q.get("figure"))
                    for pi, p in enumerate(parts, 1):
                        p = dict(p)
                        pw = f"{where} 第 {pi} 小題"
                        p["label"] = p.get("label") or f"({pi})"
                        p["bloom"] = norm_bloom(p.get("bloom"), pw, levels, rep)
                        p["codes"] = list(p.get("codes") or q.get("codes") or [])   # 小題可各自標代碼
                        p["perf"] = list(p.get("perf") or q.get("perf") or [])
                        if p.get("points") is None:
                            rep.err(f"{pw}：缺 points")
                        p["points"] = float(p.get("points") or 0)
                        if not p.get("text"):
                            rep.err(f"{pw}：缺 text")
                        if not p.get("answer") and not as_lines(p.get("solution")):
                            rep.warn(f"{pw}：沒有 answer 也沒有 solution")
                        check_figure(p.get("figure"), base, pw, rep)
                        has_fig = has_fig or bool(p.get("figure"))
                        if p.get("rubric") is not None and (not isinstance(p["rubric"], list) or len(p["rubric"]) != 4):
                            rep.err(f"{pw}：rubric 要寫成 4 句，依序是 3、2、1、0 分的描述")
                        items.append({"label": "", "unit": q["unit"], "bloom": p["bloom"], "points": p["points"],
                                      "codes": p["codes"], "perf": p["perf"],
                                      "answer": "", "kind": "essay", "part": p["label"]})
                        p["_item"] = items[-1]
                        q["parts"].append(p)
                    text_all = q.get("stem", "") + "".join(p.get("text", "") for p in q["parts"])
                    if FIGURE_WORDS.search(text_all) and not has_fig:
                        rep.warn(f"{where}：題目提到圖，但沒有 figure")
                code_sets = [(q.get("codes"), q.get("perf"))] + [(p.get("codes"), p.get("perf")) for p in q.get("parts", [])]
                for codes, perf in code_sets:
                    for code in codes or []:
                        if not CODE_RE.match(str(code)):
                            rep.warn(f"{where}：學習內容代碼「{code}」格式不像 N-8-1；請用 content_repo.py curriculum 查")
                    for code in perf or []:
                        if not PERF_RE.match(str(code)):
                            rep.warn(f"{where}：學習表現代碼「{code}」格式不像 n-IV-5；請用 content_repo.py curriculum 查")
                if mode == "codes" and not all(it_codes for it_codes, _ in code_sets[1:] or code_sets[:1]):
                    rep.warn(f"{where}：細目表用學習內容當列，但這題（或某小題）沒有 codes，會歸到「未標代碼」")
            except SpecError as e:
                rep.err(str(e))
            qs.append(q)
        sec["questions"] = qs
        sections.append(sec)
    # 題號：每個 section 從 1 開始
    for sec in sections:
        for n, q in enumerate(sec["questions"], 1):
            q["_num"] = n
            if sec["type"] == "choice" and "_item" in q:
                q["_item"]["label"] = f"選{n}"
            for p in q.get("parts", []):
                if "_item" in p:
                    p["_item"]["label"] = f"非{n}{p['label']}"
    return spec, meta, layout, sections, items, base


def check_figure(fig, base, where, rep):
    if not fig:
        return
    if not isinstance(fig, dict) or not fig.get("path"):
        rep.err(f"{where}：figure 要寫成 {{\"path\": \"xxx.png\"}}")
        return
    p = (base / fig["path"])
    if not p.is_file():
        rep.err(f"{where}：找不到圖檔 {p}")
        return
    head = p.read_bytes()[:8]
    if not (head.startswith(b"\x89PNG") or head.startswith(b"\xff\xd8")):
        rep.err(f"{where}：{p.name} 不是 PNG／JPEG（SVG 先用 svg_to_image.py 轉 PNG）")


def walk_texts(sections):
    """列出規格裡所有會寫進 Word 的文字（做數學式語法與字元檢查）。"""
    for sec in sections:
        yield sec.get("title", ""), "section title"
        yield sec.get("note", ""), "section note"
        for q in sec["questions"]:
            w = f"{sec.get('title','')} 第 {q.get('_num')} 題"
            yield q.get("stem", ""), w
            for o in q.get("options", []) or []:
                yield o, w + " 選項"
            for ln in as_lines(q.get("solution")):
                yield ln, w + " 詳解"
            if q.get("figure"):
                yield q["figure"].get("caption", ""), w + " 圖說"
            for row in q.get("table") or []:
                for cell in row:
                    yield str(cell), w + " 表格"
            for p in q.get("parts", []):
                yield p.get("text", ""), w + p["label"]
                yield str(p.get("answer", "")), w + p["label"] + " 答案"
                for ln in as_lines(p.get("solution")):
                    yield ln, w + p["label"] + " 詳解"
                for ln in p.get("rubric") or []:
                    yield str(ln), w + p["label"] + " 評分規準"
                if p.get("figure"):
                    yield p["figure"].get("caption", ""), w + p["label"] + " 圖說"
                for row in p.get("table") or []:
                    for cell in row:
                        yield str(cell), w + p["label"] + " 表格"


def check_texts(sections, mb: MathBuilder, rep: Report):
    n_math = 0
    for text, where in walk_texts(sections):
        if not text:
            continue
        try:
            for kind, s in split_math(text):
                if kind == "math":
                    mb.parse(s)
                    n_math += 1
                elif RISKY_PLAIN & set(s):
                    bad = "".join(sorted(RISKY_PLAIN & set(s)))
                    rep.warn(f"{where}：純文字裡有「{bad}」，中文字型可能缺字變方框，改用 {{x^2}}、{{sqrt(…)}} 標記")
        except SpecError as e:
            rep.err(f"{where}：{e}")
    return n_math


def check_distribution(items, meta, rep: Report):
    lines = []
    choice = [it for it in items if it["kind"] == "choice"]
    if choice:
        seq = [it["answer"] for it in choice]
        counts = {k: seq.count(k) for k in LETTERS}
        lines.append("答案序列：" + "".join(seq))
        lines.append("　".join(f"{k} {counts[k]} 題" for k in LETTERS))
        if max(counts.values()) - min(counts.values()) > 1:
            rep.warn("選擇題答案分布不平均（各選項題數相差超過 1）：" + str(counts))
            lines.append("※ 各選項題數相差超過 1")
        dup = [f"{choice[i]['label']}、{choice[i+1]['label']}" for i in range(len(seq) - 1)
               if seq[i] == seq[i + 1] and seq[i] in LETTERS]
        if dup:
            rep.warn("選擇題連續兩題同答案：" + "；".join(dup))
            lines.append("※ 連續同答案：" + "；".join(dup))
        else:
            lines.append("沒有連續兩題同答案")
    total = sum(it["points"] for it in items)
    want = float(meta.get("total_points", 100))
    if abs(total - want) > 1e-6:
        rep.warn(f"總分 {fmt(total)} 分，不等於 total_points {fmt(want)} 分")
    target = meta["_target"]
    bloom_rows = []
    for b in meta["_levels"]:
        pts = sum(it["points"] for it in items if it["bloom"] == b)
        pct = 100 * pts / total if total else 0
        tgt = float(target.get(b, 0))
        flag = abs(pct - tgt) > 10
        if flag:
            rep.warn(f"Bloom「{b}」占 {pct:.0f}%，和目標 {tgt:.0f}% 差超過 10 個百分點")
        bloom_rows.append((b, pts, pct, tgt, flag))
    return lines, bloom_rows, total


def lookup_codes(codes, script_dir: Path):
    """用 content_repo.py curriculum --code 查每個代碼的敘述；回傳 {代碼: 敘述或 None}，找不到工具回傳 None。
    curriculum 的輸出是一行一個代碼：「A-7-5  [B2 第1章 …]  敘述」或「a-IV-4  敘述」。"""
    tool = script_dir.parent.parent / "math-concept-page" / "scripts" / "content_repo.py"
    if not tool.is_file():
        return None
    out = {}
    for code in codes:
        r = subprocess.run([sys.executable, str(tool), "curriculum", "--code", code], capture_output=True, text=True)
        out[code] = None
        for ln in r.stdout.splitlines():
            m = re.match(r"^(\S+)\s+(?:\[[^\]]*\]\s+)?(.*)$", ln.strip())
            if m and m.group(1) == code:
                out[code] = m.group(2).strip()
                break
    return out


def verify_codes(descs, rep: Report):
    if descs is None:
        rep.warn("找不到 ../math-concept-page/scripts/content_repo.py，略過課綱代碼核對")
        return
    for code, desc in sorted(descs.items()):
        if desc is None:
            rep.warn(f"課綱代碼「{code}」在 curriculum_108.json 查不到")
        else:
            print(f"OK 課綱代碼 {code}　{desc[:40]}")


WIDE_OPS = set("+−=×÷<>≤≥≠±→")
_WIDTH_MB = None


def char_units(text, math=False):
    n = 0.0
    for ch in text:
        if ord(ch) > 0x2E80:
            n += 2
        elif math and ch in WIDE_OPS:
            n += 2.2          # 二元運算子前後有間距
        else:
            n += 1
    return n


def omml_units(node):
    """依 OMML 結構估計方程式印出來的寬度（半形字＝1）。括號、根號、分數都照實際畫出來的算。"""
    tag = node.tag.split("}")[-1]
    if tag.endswith("Pr"):
        return 0.0
    if tag == "r":
        t = node.find(qn("m:t"))
        return char_units(t.text or "", math=True) if t is not None else 0.0

    def part(name):
        el = node.find(qn(f"m:{name}"))
        return omml_units(el) if el is not None else 0.0
    if tag == "f":
        return max(part("num"), part("den")) + 0.6
    if tag == "rad":
        return part("e") + 1.4 + 0.6 * part("deg")
    if tag in ("sSup", "sSub"):
        return part("e") + 0.7 * (part("sup") + part("sub"))
    if tag == "eqArr":
        return max((omml_units(e) for e in node.findall(qn("m:e"))), default=0.0)
    if tag == "d":
        return sum(omml_units(e) for e in node.findall(qn("m:e"))) + 1.6
    return sum(omml_units(k) for k in node)


def math_units(src):
    global _WIDTH_MB
    _WIDTH_MB = _WIDTH_MB or MathBuilder("標楷體", 12)
    try:
        return omml_units(_WIDTH_MB.el("m:oMath", _WIDTH_MB.parse(src)))
    except SpecError:
        return char_units(src, math=True)


def est_units(s):
    """估計字串印出來最長一行的寬度（半形字＝1、全形字＝2）；數學式依實際結構估。"""
    best = 0.0
    for line in str(s).split("\n"):
        n = 0.0
        for kind, seg in split_math(line):
            n += math_units(seg) if kind == "math" else char_units(seg)
        best = max(best, n)
    return best


def min_units(s):
    """這格最窄能縮到多寬：方程式和英數字串不會折行，取其中最寬的一個。"""
    best = 2.0
    for line in str(s).split("\n"):
        for kind, seg in split_math(line):
            if kind == "math":
                best = max(best, math_units(seg))
            else:
                for word in re.findall(r"[0-9A-Za-z.,%()\-]+", seg):
                    best = max(best, char_units(word))
    return best


def fmt(x):
    return str(int(x)) if float(x).is_integer() else f"{x:g}"


# ══════════════════════ Word 版面 ══════════════════════
class Writer:
    def __init__(self, meta, layout, mb: MathBuilder):
        self.meta, self.layout, self.mb = meta, layout, mb
        self.size = float(layout["font_size"])
        self.margin = float(layout["margin_cm"])
        self.ind = 0.85  # 題號懸掛縮排（公分）
        self.warnings = []
        self.doc = Document()
        self._setup()

    # ── 文件基本設定 ──
    def _setup(self):
        doc, L = self.doc, self.layout
        sec = doc.sections[0]
        sec.page_width, sec.page_height = Cm(21), Cm(29.7)
        for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
            setattr(sec, side, Cm(self.margin))
        sec.footer_distance = Cm(0.8)
        # docDefaults 與 Normal 都寫明字型（python-docx 的 font.name 不會設 eastAsia）
        rpr_default = doc.styles.element.find(qn("w:docDefaults")).find(qn("w:rPrDefault")).find(qn("w:rPr"))
        if rpr_default is None:
            rpr_default = OxmlElement("w:rPr")
            doc.styles.element.find(qn("w:docDefaults")).find(qn("w:rPrDefault")).append(rpr_default)
        self._set_fonts(rpr_default)
        lang = rpr_default.find(qn("w:lang"))
        if lang is None:
            lang = OxmlElement("w:lang")
            rpr_default.append(lang)
        lang.set(qn("w:eastAsia"), "zh-TW")
        normal = doc.styles["Normal"]
        normal.font.size = Pt(self.size)
        self._set_fonts(normal.element.get_or_add_rPr())
        pf = normal.paragraph_format
        pf.space_before, pf.space_after = Pt(0), Pt(2)
        pf.line_spacing = 1.2  # 倍數行距；固定行距會切掉分數與聯立式
        # 頁尾：第 x 頁／共 y 頁
        fp = sec.footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fp.add_run("第 ")
        self._field(fp, "PAGE")
        fp.add_run(" 頁／共 ")
        self._field(fp, "NUMPAGES")
        fp.add_run(" 頁")

    def _set_fonts(self, rpr):
        f = rpr.find(qn("w:rFonts"))
        if f is None:
            f = OxmlElement("w:rFonts")
            rpr.insert(0, f)
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            if f.get(qn(a)) is not None:
                del f.attrib[qn(a)]
        f.set(qn("w:ascii"), self.layout["font_latin"])
        f.set(qn("w:hAnsi"), self.layout["font_latin"])
        f.set(qn("w:cs"), self.layout["font_latin"])
        f.set(qn("w:eastAsia"), self.layout["font_cjk"])

    @staticmethod
    def _field(par, instr):
        for typ, text in (("begin", None), ("instr", instr), ("separate", None), ("text", "1"), ("end", None)):
            r = par.add_run()
            if typ == "instr":
                it = OxmlElement("w:instrText")
                it.set(qn("xml:space"), "preserve")
                it.text = f" {instr} "
                r._r.append(it)
            elif typ == "text":
                r.text = text
            else:
                fc = OxmlElement("w:fldChar")
                fc.set(qn("w:fldCharType"), typ)
                r._r.append(fc)

    # ── 段落與文字 ──
    def para(self, text="", *, bold=False, size=None, align=None, indent=None, hang=None,
             before=None, after=None, keep=False, color=None):
        p = self.doc.add_paragraph()
        pf = p.paragraph_format
        if align:
            p.alignment = align
        if indent is not None:
            pf.left_indent = Cm(indent)
        if hang:
            pf.first_line_indent = Cm(-hang)
            pf.tab_stops.add_tab_stop(Cm(indent or hang))
        if before is not None:
            pf.space_before = Pt(before)
        if after is not None:
            pf.space_after = Pt(after)
        pf.keep_with_next = keep
        if text:
            self.rich(p, text, bold=bold, size=size, color=color)
        return p

    def rich(self, p, text, *, bold=False, size=None, color=None):
        for kind, s in split_math(str(text)):
            if kind == "math":
                p._p.append(self.mb.omath(s))
            else:
                r = p.add_run(s)
                r.bold = bold or None
                if size:
                    r.font.size = Pt(size)
                if color:
                    r.font.color.rgb = RGBColor.from_string(color)
        return p

    def rule(self):
        p = self.doc.add_paragraph()
        ppr = p._p.get_or_add_pPr()
        bdr = OxmlElement("w:pBdr")
        b = OxmlElement("w:bottom")
        for k, v in (("w:val", "single"), ("w:sz", "8"), ("w:space", "1"), ("w:color", "000000")):
            b.set(qn(k), v)
        bdr.append(b)
        ppr.append(bdr)
        p.paragraph_format.space_after = Pt(6)

    def page_break(self):
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def text_width_cm(self):
        return 21 - 2 * self.margin

    def title_block(self, suffix, with_name_line):
        """標題一行、卷別（題目卷／答案卷（教師用））另一行，標題太長時縮小字級，不讓卷別被擠到下一行。"""
        m = self.meta
        title = m.get("title") or (f"{m.get('school','')}{m.get('school_year','')}學年度第{m.get('semester','')}學期"
                                   f"　{m.get('grade','')}{m.get('subject','數學')}科{m.get('exam_name','')}")
        size = self.size + 4
        while size > self.size and est_units(title) * size * 0.03528 / 2 * 1.1 > self.text_width_cm() - 0.5:
            size -= 1
        self.para(title, bold=True, size=size, align=WD_ALIGN_PARAGRAPH.CENTER, after=0, keep=True)
        self.para(suffix, bold=True, size=self.size + 2, align=WD_ALIGN_PARAGRAPH.CENTER, after=4, keep=True)
        info = []
        if m.get("scope"):
            info.append(f"範圍：{m['scope']}")
        if m.get("time_minutes"):
            info.append(f"作答時間：{fmt(float(m['time_minutes']))} 分鐘")
        info.append(f"滿分：{fmt(float(m.get('total_points', 100)))} 分")
        lines = ["　　".join(info)]
        if len(info) > 1 and est_units(lines[0]) * (self.size - 1) * 0.03528 / 2 * 1.1 > self.text_width_cm():
            lines = [info[0], "　　".join(info[1:])]  # 範圍太長就自己一行，不讓「分鐘」被拆開
        for k, ln in enumerate(lines):
            self.para(ln, size=self.size - 1, align=WD_ALIGN_PARAGRAPH.CENTER, after=4 if k == len(lines) - 1 else 0)
        if with_name_line:
            self.para("＿＿＿年＿＿＿班　座號＿＿＿＿　姓名＿＿＿＿＿＿＿＿", align=WD_ALIGN_PARAGRAPH.RIGHT, after=0)
        self.rule()

    def figure(self, fig, base, keep=True):
        if not fig:
            return
        align = {"left": WD_ALIGN_PARAGRAPH.LEFT, "right": WD_ALIGN_PARAGRAPH.RIGHT}.get(
            fig.get("align"), WD_ALIGN_PARAGRAPH.CENTER)
        p = self.para(align=align, before=2, after=0, keep=keep or bool(fig.get("caption")))
        p.add_run().add_picture(str(base / fig["path"]), width=Cm(float(fig.get("width_cm", 5.5))))
        if fig.get("caption"):
            self.para(fig["caption"], size=self.size - 2, align=align, after=4, keep=keep)

    def data_table(self, rows, keep=True):
        if not rows:
            return
        ncol = max(len(r) for r in rows)
        t = self.doc.add_table(rows=len(rows), cols=ncol)
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        self.fix_widths(t, self.column_widths(rows, ncol))
        for i, row in enumerate(rows):
            for j in range(ncol):
                cp = t.cell(i, j).paragraphs[0]
                cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                cp.paragraph_format.keep_with_next = keep
                self.rich(cp, str(row[j]) if j < len(row) else "", bold=(i == 0))
        self.para(after=2)

    def column_widths(self, rows, ncol, pad=0.7):
        """依內容估欄寬：放得下就一行顯示；太寬時只縮能折行的文字，方程式欄不小於最寬的算式。
        LibreOffice 的方程式物件不會折行，欄太窄會直接被截掉。"""
        cpu = self.size * 0.03528 / 2
        cells = [[str(r[j]) if j < len(r) else "" for j in range(ncol)] for r in rows]
        need = [max(est_units(c[j]) for c in cells) * cpu + pad for j in range(ncol)]
        floor = [max(1.2, max(min_units(c[j]) for c in cells) * cpu + pad) for j in range(ncol)]
        need = [max(a, b) for a, b in zip(need, floor)]
        avail = self.text_width_cm() - 0.4
        widths = list(need)
        for _ in range(8):
            if sum(widths) <= avail:
                break
            flex = [j for j in range(ncol) if widths[j] > floor[j] + 1e-6]
            if not flex:
                break
            extra = sum(widths) - avail
            room = sum(widths[j] - floor[j] for j in flex)
            for j in flex:
                widths[j] -= min(widths[j] - floor[j], extra * (widths[j] - floor[j]) / room)
        if sum(widths) > avail + 1e-6:
            self.warnings.append(f"表格太寬（約 {sum(widths):.1f} 公分），方程式可能被截斷；把長算式拆成多列或改用換行")
        return widths

    @staticmethod
    def fix_widths(table, widths_cm):
        """固定欄寬（tblLayout fixed＋gridCol＋每格 tcW），LibreOffice 與 Word 都照這個寬度。"""
        table.autofit = False
        tbl = table._tbl
        tblPr = tbl.tblPr
        lay = tblPr.find(qn("w:tblLayout"))
        if lay is None:
            lay = OxmlElement("w:tblLayout")
            tblPr.append(lay)
        lay.set(qn("w:type"), "fixed")
        tw = tblPr.find(qn("w:tblW"))
        if tw is None:
            tw = OxmlElement("w:tblW")
            tblPr.append(tw)
        tw.set(qn("w:type"), "dxa")
        tw.set(qn("w:w"), str(int(sum(widths_cm) * 567)))
        grid = tbl.tblGrid
        for gc, w in zip(grid.findall(qn("w:gridCol")), widths_cm):
            gc.set(qn("w:w"), str(int(w * 567)))
        for row in table.rows:
            for cell, w in zip(row.cells, widths_cm):
                cell.width = Cm(w)

    def option_cols(self, options):
        est = est_units
        units = (21 - 2 * self.margin - self.ind) / (self.size * 0.03528 / 2)
        longest = max(est(o) for o in options) + 5
        if longest <= units / 4 - 1:
            return 4
        if longest <= units / 2 - 1:
            return 2
        return 1

    def options(self, opts):
        cols = self.option_cols(opts)
        width = 21 - 2 * self.margin - self.ind
        step = width / cols
        for start in range(0, 4, cols):
            p = self.para(indent=self.ind, after=2, keep=start + cols < 4)
            for k in range(1, cols):
                p.paragraph_format.tab_stops.add_tab_stop(Cm(self.ind + k * step))
            for j in range(start, start + cols):
                if j > start:
                    p.add_run("\t")
                p.add_run(f"({LETTERS[j]}) ")
                self.rich(p, opts[j])

    def section_head(self, sec):
        note = sec.get("note")
        if not note:
            pts = [q["points"] if sec["type"] == "choice" else sum(p["points"] for p in q["parts"])
                   for q in sec["questions"]]
            total = sum(pts)
            if sec["type"] == "choice" and pts and len(set(pts)) == 1:
                note = f"每題 {fmt(pts[0])} 分，共 {fmt(total)} 分"
            else:
                note = f"共 {fmt(total)} 分"
        self.para(f"{sec.get('title', '')}（{note}）", bold=True, before=8, after=4, keep=True)

    def save(self, path: Path):
        self.doc.core_properties.title = path.stem
        self.doc.save(str(path))


def build_question_paper(meta, layout, sections, base, mb):
    w = Writer(meta, layout, mb)
    w.title_block("題目卷", with_name_line=True)
    for sec in sections:
        w.section_head(sec)
        for q in sec["questions"]:
            n = q["_num"]
            if sec["type"] == "choice":
                p = w.para(indent=w.ind, hang=w.ind, before=6, after=2, keep=True)
                p.add_run(f"{n}.\t")
                w.rich(p, q["stem"])
                w.figure(q.get("figure"), base)
                w.data_table(q.get("table"))
                w.options(q["options"])
                if layout.get("confidence_boxes"):
                    w.para("□ 有把握　　□ 沒把握", size=w.size - 2, align=WD_ALIGN_PARAGRAPH.RIGHT, after=2)
            else:
                p = w.para(indent=w.ind, hang=w.ind, before=8, after=2, keep=True)
                p.add_run(f"{n}.\t")
                w.rich(p, q["stem"])
                w.figure(q.get("figure"), base)
                w.data_table(q.get("table"))
                for part in q["parts"]:
                    pp = w.para(indent=w.ind + 0.9, hang=0.9, before=4, after=2, keep=True)
                    pp.add_run(f"{part['label']}\t")
                    w.rich(pp, part["text"])
                    pp.add_run(f"（{fmt(part['points'])} 分）")
                    w.figure(part.get("figure"), base)
                    w.data_table(part.get("table"))
                    for _ in range(int(part.get("space_lines", layout["space_lines"]))):
                        w.para(after=0)
    return w


def build_answer_paper(meta, layout, sections, base, mb, blueprint):
    w = Writer(meta, layout, mb)
    w.title_block("答案卷（教師用）", with_name_line=False)
    choice_secs = [s for s in sections if s["type"] == "choice"]
    for sec in choice_secs:
        w.para(f"{sec.get('title', '')}　答案", bold=True, before=6, after=4, keep=True)
        qs = sec["questions"]
        for start in range(0, len(qs), 10):
            chunk = qs[start:start + 10]
            t = w.doc.add_table(rows=2, cols=len(chunk) + 1)
            t.style = "Table Grid"
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            w.fix_widths(t, [1.6] + [1.3] * len(chunk))
            for j, label in enumerate(["題號"] + [str(q["_num"]) for q in chunk]):
                c = t.cell(0, j).paragraphs[0]
                c.alignment = WD_ALIGN_PARAGRAPH.CENTER
                c.add_run(label).bold = True
            for j, label in enumerate(["答案"] + [q["answer"] for q in chunk]):
                c = t.cell(1, j).paragraphs[0]
                c.alignment = WD_ALIGN_PARAGRAPH.CENTER
                c.add_run(label).bold = (j == 0)
            w.para(after=4)
    w.para("詳解", bold=True, size=w.size + 2, before=8, after=4, keep=True)
    for sec in sections:
        w.para(sec.get("title", ""), bold=True, before=6, after=2, keep=True)
        for q in sec["questions"]:
            n = q["_num"]
            if sec["type"] == "choice":
                w.para(f"{n}.（{q['answer']}）", bold=True, before=6, after=0, keep=True)
                meta_lines(w, q, q["bloom"], q.get("codes"), q.get("perf"), source=q.get("source"))
                for ln in as_lines(q.get("solution")):
                    w.para(ln, indent=w.ind, after=1)
                reason_line(w, q)
            else:
                w.para(f"{n}.", bold=True, before=8, after=0, keep=True)
                if q.get("source"):
                    w.para(f"出處：{q['source']}", size=w.size - 3, color="666666", indent=w.ind, after=1, keep=True)
                for part in q["parts"]:
                    lp = w.para(indent=w.ind, before=2, after=0, keep=True)
                    lp.add_run(f"{part['label']}　").bold = True
                    w.rich(lp, tag_line(q, part["bloom"], fmt(part["points"]) + " 分"), size=w.size - 3, color="666666")
                    meta_lines(w, q, None, part.get("codes"), part.get("perf"))
                    if part.get("answer"):
                        p = w.para(indent=w.ind, after=1)
                        p.add_run("答：").bold = True
                        w.rich(p, str(part["answer"]))
                    for ln in as_lines(part.get("solution")):
                        w.para(ln, indent=w.ind, after=1)
                    reason_line(w, part)
                    if part.get("rubric"):
                        w.para("評分規準（會考式 0～3 分，可給學生自評）", size=w.size - 2, bold=True, indent=w.ind,
                               before=2, after=0, keep=True)
                        for score, desc in zip((3, 2, 1, 0), part["rubric"]):
                            w.para(f"{score} 分：{desc}", size=w.size - 2, indent=w.ind + 0.4, after=0)
    if blueprint:
        w.page_break()
        add_blueprint(w, blueprint)
    return w


def reason_line(w, obj):
    if obj.get("bloom_reason"):
        w.para(f"層次判定：{obj['bloom']}，{obj['bloom_reason']}", size=w.size - 2, color="666666",
               indent=w.ind, after=2)


def tag_line(q, bloom, extra=""):
    bits = [q["unit"]] + ([str(q["topic"])] if q.get("topic") else []) + [bloom] + ([extra] if extra else [])
    return "【" + "｜".join(bits) + "】"


def meta_lines(w, q, bloom, codes, perf, source=None):
    """答案卷每題的小字說明：標籤、課綱、出處各自一行，長了就自然換行，不擠在同一個括號裡。"""
    small = dict(size=w.size - 3, color="666666", indent=w.ind, after=0, keep=True)
    if bloom:
        w.para(tag_line(q, bloom), **small)
    code_text = "；".join(x for x in ("、".join(map(str, codes or [])), "、".join(map(str, perf or []))) if x)
    if code_text:
        w.para(f"課綱：{code_text}", **small)
    if source:
        w.para(f"出處：{source}", **small)
    if bloom and q.get("check"):
        w.para(f"驗算：已用 SymPy 自動驗證（{q['check'].get('kind', '')}）", **small)


def add_blueprint(w: Writer, bp):
    meta, items, bloom_rows, dist_lines, total = bp
    w.para("雙向細目表", bold=True, size=w.size + 2, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
    head = f"{meta.get('school_year','')}學年度第{meta.get('semester','')}學期　{meta.get('grade','')}{meta.get('subject','數學')}科{meta.get('exam_name','')}"
    w.para(head, size=w.size - 2, align=WD_ALIGN_PARAGRAPH.CENTER, after=0 if meta.get("scope") else 6)
    if meta.get("scope"):
        w.para(f"範圍：{meta['scope']}", size=w.size - 2, align=WD_ALIGN_PARAGRAPH.CENTER, after=6)
    levels, mode = meta["_levels"], meta["_rows"]
    descs = meta.get("_code_desc") or {}
    names = meta.get("code_names") or {}

    def row_key(it):
        if mode == "codes":
            return str(it["codes"][0]) if it["codes"] else "（未標代碼）"
        return it["unit"]

    def row_label(key):
        if mode != "codes" or key.startswith("（"):
            return key
        name = names.get(key) or (descs.get(key) or "").split("：")[0]
        return f"{key}\n{name}" if name else key

    units = list(dict.fromkeys(row_key(it) for it in items))
    has_codes = mode == "unit" and any(it["codes"] for it in items)
    head0 = "學習內容＼認知層次" if mode == "codes" else "單元＼認知層次"
    cols = [head0] + (["學習內容"] if has_codes else []) + levels + ["小計"]
    lw = 2.0 if len(levels) == 4 else 1.6
    rest = 17.0 - lw * len(levels) - 2.0
    widths = ([rest - 2.2, 2.2] if has_codes else [rest]) + [lw] * len(levels) + [2.0]
    t = w.doc.add_table(rows=len(units) + 4, cols=len(cols))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    w.fix_widths(t, widths)

    def put(r, c, text, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER):
        put_lines(t.cell(r, c), text.split("\n"), w.size - 2, bold, align)

    for j, h in enumerate(cols):
        put(0, j, h, bold=True)
    off = 2 if has_codes else 1

    def cell(sel):
        pts = sum(it["points"] for it in sel)
        return f"{fmt(pts)}({len(sel)})" if sel else "—"

    nl = len(levels)
    for i, u in enumerate(units, 1):
        put(i, 0, row_label(u), align=WD_ALIGN_PARAGRAPH.LEFT)
        if has_codes:
            codes = list(dict.fromkeys(c for it in items if it["unit"] == u for c in it["codes"]))
            put(i, 1, "\n".join(codes))  # 一個代碼一行，避免在連字號處斷開
        for k, b in enumerate(levels):
            put(i, off + k, cell([it for it in items if row_key(it) == u and it["bloom"] == b]))
        put(i, off + nl, cell([it for it in items if row_key(it) == u]))
    r = len(units) + 1
    put(r, 0, "合計", bold=True)
    put(r + 1, 0, "百分比", bold=True)
    put(r + 2, 0, "目標比例", bold=True)
    for k, (b, pts, pct, tgt, flag) in enumerate(bloom_rows):
        put(r, off + k, cell([it for it in items if it["bloom"] == b]), bold=True)
        put(r + 1, off + k, f"{pct:.0f}%" + (" ※" if flag else ""))
        put(r + 2, off + k, f"{tgt:.0f}%")
    put(r, off + nl, f"{fmt(total)}({len(items)})", bold=True)
    put(r + 1, off + nl, "100%")
    put(r + 2, off + nl, "100%")
    rule = "一題有多個學習內容時歸在第一個代碼；" if mode == "codes" else ""
    w.para(f"格內寫法：分數(題數)；非選每個小題算一題。{rule}※ 表示和目標比例差超過 10 個百分點。",
           size=w.size - 3, color="666666", before=2, after=8)

    w.para("逐題對照", bold=True, before=6, after=4, keep=True)
    cols2 = ["題號", "單元", "認知層次", "配分", "課綱代碼", "答案"]
    t2 = w.doc.add_table(rows=len(items) + 1, cols=len(cols2))
    t2.style = "Table Grid"
    t2.alignment = WD_TABLE_ALIGNMENT.CENTER
    w.fix_widths(t2, [1.6, 4.8, 1.8, 1.3, 5.0, 1.3])
    for j, h in enumerate(cols2):
        put_lines(t2.cell(0, j), [h], w.size - 2, True, WD_ALIGN_PARAGRAPH.CENTER)
    for i, it in enumerate(items, 1):
        code_lines = [x for x in ("、".join(map(str, it["codes"] or [])), "、".join(map(str, it["perf"] or []))) if x]
        vals = [[it["label"]], [it["unit"]], [it["bloom"]], [fmt(it["points"])], code_lines or [""], [it["answer"] or "—"]]
        for j, v in enumerate(vals):
            put_lines(t2.cell(i, j), v, w.size - 2, False,
                      WD_ALIGN_PARAGRAPH.LEFT if j in (1, 4) else WD_ALIGN_PARAGRAPH.CENTER)
    if dist_lines:
        w.para("選擇題答案分布", bold=True, before=10, after=2, keep=True)
        for ln in dist_lines:
            w.para(ln, size=w.size - 1, after=1)


def put_lines(cell, lines, size, bold, align):
    """表格格子寫入多行（行間用換行，不另開段落）。"""
    p = cell.paragraphs[0]
    p.alignment = align
    for k, ln in enumerate(lines):
        run = p.add_run(ln)
        run.bold = bold or None
        run.font.size = Pt(size)
        if k < len(lines) - 1:
            run.add_break()


# ══════════════════════ 輸出後檢查 ══════════════════════
def docx_text(path: Path):
    """抽出 document.xml 的一般文字與方程式文字（方程式內的 m:t 也算）。"""
    from lxml import etree
    ns_w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    ns_m = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
    with zipfile.ZipFile(path) as z:
        parser = etree.XMLParser(resolve_entities=False, no_network=True)
        root = etree.fromstring(z.read("word/document.xml"), parser)
    n_math = len(root.findall(f".//{ns_m}oMath"))
    texts = [t.text or "" for t in root.iter() if t.tag in (ns_w + "t", ns_m + "t")]
    return "".join(texts), n_math


def leak_check(qpaper: Path, sections, rep: Report):
    text, _ = docx_text(qpaper)
    for word in LEAK_WORDS:
        for m in re.finditer(re.escape(word), text):
            ctx = text[max(0, m.start() - 12): m.end() + 12]
            rep.warn(f"題目卷出現「{word}」，確認不是洩題：…{ctx}…")
    for sec in sections:
        for q in sec["questions"]:
            for ln in as_lines(q.get("solution")):
                plain = re.sub(r"\{[^{}]*\}", "", ln).strip()
                if len(plain) >= 12 and plain in text:
                    rep.err(f"題目卷含有詳解內容：{plain[:30]}")


def run_answer_checks(raw, rep: Report):
    """用 check_items.py 驗選擇題答案：驗不過是 ERROR，沒寫 check 的題目 WARN「未自動驗證」。"""
    try:
        results = check_items.check_spec(raw)
    except RuntimeError as e:
        rep.warn(f"{e}；這次沒有自動驗答案")
        return 0
    for where, status, msg in results:
        if status == "ok":
            print(f"OK 驗答案 {where}：{msg}")
        elif status == "fail":
            rep.err(f"驗答案 {where}：{msg}")
        else:
            rep.warn(f"{where}：未自動驗證（沒有 check 欄位，請自己用 Python 驗算）")
    return sum(1 for _, st, _ in results if st == "ok")


def main():
    ap = argparse.ArgumentParser(description="用 JSON 規格產生國中數學題目卷與答案卷（Word，原生方程式）。"
                                             "JSON 格式見本檔開頭說明。")
    ap.add_argument("spec", type=Path)
    ap.add_argument("--out-dir", type=Path)
    ap.add_argument("--force", action="store_true", help="覆寫已存在的輸出檔")
    ap.add_argument("--check", action="store_true", help="只檢查不寫檔")
    ap.add_argument("--separate-blueprint", action="store_true", help="雙向細目表另存一份 docx")
    ap.add_argument("--verify-codes", action="store_true", help="用 content_repo.py 核對課綱代碼")
    ap.add_argument("--variant", type=int, default=0, help="改用每個題位的第 k 個變體出一份平行卷（k 從 1 起算）")
    args = ap.parse_args()

    rep = Report()
    try:
        raw = json.loads(args.spec.resolve().read_text(encoding="utf-8"))
        spec, meta, layout, sections, items, base = load_spec(args.spec.resolve(), rep, args.variant)
    except (OSError, json.JSONDecodeError) as e:
        sys.exit(f"ERROR 讀不到規格檔：{e}")
    mb = MathBuilder(layout["font_cjk"], float(layout["font_size"]))
    n_math = check_texts(sections, mb, rep)
    n_var = check_variants(raw, mb, rep)
    verified = run_answer_checks(raw, rep)
    dist_lines, bloom_rows, total = check_distribution(items, meta, rep)
    all_codes = sorted({str(c) for it in items for c in (it["codes"] or []) + (it["perf"] or [])})
    if args.verify_codes or (meta["_rows"] == "codes" and all_codes):
        descs = lookup_codes(all_codes, Path(__file__).resolve().parent)
        meta["_code_desc"] = descs or {}
        if args.verify_codes:
            verify_codes(descs, rep)
        elif descs is None:
            rep.warn("找不到 content_repo.py，細目表的學習內容只顯示代碼（可用 meta.code_names 補敘述）")

    out_dir = (args.out_dir or args.spec.resolve().parent).resolve()
    stem = meta.get("file_stem") or f"{meta.get('grade','')}{meta.get('subject','數學')}{meta.get('exam_name','')}"
    stem = re.sub(r'[\\/:*?"<>|\s]+', "_", stem).strip("_") or "exam"
    if args.variant:
        stem += f"_變體{args.variant}"
    targets = {"q": out_dir / f"{stem}_題目卷.docx", "a": out_dir / f"{stem}_答案卷.docx"}
    if args.separate_blueprint:
        targets["b"] = out_dir / f"{stem}_雙向細目表.docx"

    print(f"題數：{sum(len(s['questions']) for s in sections)}　計分單位：{len(items)}　"
          f"總分：{fmt(total)}　數學式片段：{n_math}　變體：{n_var}　SymPy 驗過：{verified}")
    for b, pts, pct, tgt, flag in bloom_rows:
        print(f"  {b}：{fmt(pts)} 分（{pct:.0f}%，目標 {tgt:.0f}%）{' ※' if flag else ''}")
    for ln in dist_lines:
        print("  " + ln)

    def finish(code):
        for m in rep.warns:
            print("WARN", m)
        for m in rep.errors:
            print("ERROR", m)
        sys.exit(code)

    if rep.errors:
        finish(1)
    if args.check:
        print("OK 檢查完成（--check 不寫檔）")
        finish(0)
    existing = [p for p in targets.values() if p.exists()]
    if existing and not args.force:
        for p in existing:
            print("ERROR 輸出檔已存在：", p)
        print("加 --force 才會覆寫；這次一個檔都沒有寫。")
        finish(2)
    out_dir.mkdir(parents=True, exist_ok=True)

    bp = (meta, items, bloom_rows, dist_lines, total)
    writers = [build_question_paper(meta, layout, sections, base, mb)]
    writers[0].save(targets["q"])
    writers.append(build_answer_paper(meta, layout, sections, base, mb, None if args.separate_blueprint else bp))
    writers[1].save(targets["a"])
    if args.separate_blueprint:
        w = Writer(meta, layout, mb)
        add_blueprint(w, bp)
        w.save(targets["b"])
    for msg in dict.fromkeys(m for wr in writers for m in wr.warnings):
        rep.warn(msg)
    leak_check(targets["q"], sections, rep)
    for key, p in targets.items():
        _, nm = docx_text(p)
        print(f"OK {p}（{p.stat().st_size // 1024} KB，方程式 {nm} 個）")
    finish(1 if rep.errors else 0)


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_MATH_PRACTICE_KIT_SCRIPTS_MAKE_EXAM_DOCX_PY_6D6941D013

# math-practice-kit/scripts/new_game.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/math-practice-kit/scripts/new_game.py")"
cat > "{{SYNC_ROOT}}/skills/math-practice-kit/scripts/new_game.py" <<'AGENT_LAZYPACK_MATH_PRACTICE_KIT_SCRIPTS_NEW_GAME_PY_655874801C'
#!/usr/bin/env python3
"""把 math-practice-kit 的單人遊戲範本複製到新的資料夾，準備改內容。

範本：
  step-board   T3 拖拉解題板（可加 ?mode=rule：每一步先選規則再填下一行）
  chain-match  T7 盤面連線消除
  coord-plane  坐標平面（描點、讀坐標、象限、方程式的解、畫直線、交點、看圖猜方程式、配對、座標軍艦棋）
  cross-factor 十字交乘（八上因式分解）
  radical-make 根式湊數（T5 單人闖關）
  cipher-quest 數學密碼關（T5 單人闖關）
  以上六個是 ES modules，要用 http 伺服器開；或用 bundle_single.py 打包成單一 HTML 再雙擊。
  mcq fill match tf order memory   六型單檔小遊戲；odd estimate   兩型暖身（哪一個不一樣、估一估）。都可直接雙擊開。

用法：
  python3 new_game.py step-board <新的網站資料夾> [--slug my-game]
  python3 new_game.py coord-plane <已有的網站資料夾> --add [--slug my-coord]   # 加進同一個網站，共用 shared/ 與 my-log.html
  python3 new_game.py mcq <新檔名.html 或新資料夾> [--slug my-quiz]
  python3 new_game.py --list

規則：
  - 目的地已存在就停下來報錯，不覆寫任何檔案。--add 只會新增 games/<slug>/ 與 tests/<slug>/，
    shared/、my-log.html、tests/mylog/ 已存在就沿用、不覆蓋（缺的才補）。
  - 遊戲範本會把 engine.js 的 GAME_ID 改成 slug（不改的話，同一個瀏覽器裡的紀錄與進度會和範本混在一起）；
    附帶的測試也會改成指向新資料夾。小遊戲會把資料區的 GAME.id 改成 slug。
  - slug 省略時用目的地的資料夾名或檔名；不合規則就請用 --slug 指定。
只用 Python 標準函式庫。
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
GAMES = SKILL_DIR / "assets" / "games"
MINI = SKILL_DIR / "assets" / "minigames"

BOARD_TEMPLATES = {
    "step-board": "T3 拖拉解題板：把卡片拖進算式空格，系統診斷誤解（?mode=rule 先選規則再填）",
    "chain-match": "T7 盤面連線消除：在盤面上串出成立的關係就消除（內容包制）",
    "coord-plane": "坐標平面：直接點格點作答的 10 種關卡＋單人座標軍艦棋",
    "cross-factor": "十字交乘（八上）：先提公因數再把卡片放進十字圖，診斷乘積、正負號、上下排列錯誤",
    "radical-make": "根式湊數（T5 闖關）：兩兩合成湊出目標，選結果時診斷根式誤解，可退一步",
    "cipher-quest": "數學密碼關（T5 闖關）：圖形、等差入侵者、直線攔截、偏移四道鎖，答案唯一",
}
MINI_TEMPLATES = {
    "mcq": "選擇題（每個錯誤選項對準一個誤解）",
    "fill": "填充題（可接受多種寫法、可數值比對、含符號鍵）",
    "match": "配對題（可加誘答卡）",
    "tf": "是非題（錯的敘述就是誤解）",
    "order": "排序題（點選交換或 ▲▼，不用拖放）",
    "memory": "記憶翻牌（可加「很像但不相等」的陷阱組）",
    "odd": "暖身：哪一個不一樣？（沒有標準答案，選完顯示四張卡各自的理由）",
    "estimate": "暖身：估一估（容許誤差的數值題，數線顯示差多少）",
}
SLUG_RE = re.compile(r"^[a-z0-9-]{2,40}$")


def fail(msg: str) -> None:
    print(f"錯誤：{msg}", file=sys.stderr)
    sys.exit(1)


def pick_slug(arg: str | None, dest: Path, reserved: set[str], add: bool = False) -> str:
    slug = arg if arg is not None else (None if add else (dest.stem if dest.suffix == ".html" else dest.name))
    if slug is None:
        fail("加進既有網站（--add）時請用 --slug 指定新遊戲的代碼")
    if not SLUG_RE.fullmatch(slug):
        how = "--slug 的值" if arg is not None else f"從目的地取出的名稱「{slug}」"
        fail(f"{how}不合規則：只能用小寫英文、數字與連字號，2～40 字。請用 --slug 指定，例如 --slug linear-eq-board")
    if slug in reserved:
        fail(f"slug 不可以和範本代碼「{slug}」相同（會和範本共用瀏覽器裡的紀錄）。請換一個名字。")
    return slug


def replace_once(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    n = text.count(old)
    if n != 1:
        fail(f"{path.name} 裡找到 {n} 處「{old}」，預期剛好 1 處；範本可能被改過，請人工檢查。")
    path.write_text(text.replace(old, new), encoding="utf-8")


def inside_skill(p: Path) -> bool:
    try:
        p.resolve().relative_to(SKILL_DIR)
        return True
    except ValueError:
        return False


def ensure_new(dest: Path) -> None:
    if dest.exists() or dest.is_symlink():
        fail(f"目的地已存在：{dest}\n為了不覆寫任何東西，請換一個新的路徑（要加進既有網站請用 --add）。")
    if inside_skill(dest):
        fail("不要把新遊戲建在 skill 資料夾裡面；請放到專案的工作資料夾。")


def staging_dir(dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    return Path(tempfile.mkdtemp(prefix=f".{dest.name}.tmp-", dir=dest.parent))


def finalize(tmp: Path, dest: Path) -> None:
    if dest.exists():
        shutil.rmtree(tmp, ignore_errors=True)
        fail(f"目的地在複製途中被建立了：{dest}。沒有覆寫，請重新執行。")
    os.rename(tmp, dest)


def rewrite_tests(folder: Path, template: str, slug: str) -> None:
    for t in sorted(folder.glob("*.mjs")):
        text = t.read_text(encoding="utf-8")
        text = text.replace(f"../../site/games/{template}/", f"../../games/{slug}/")
        text = text.replace("../../site/", "../../")
        text = text.replace(f"'{template}'", f"'{slug}'")
        t.write_text(text, encoding="utf-8")


def build_game(root: Path, template: str, slug: str, only_missing: bool) -> list[str]:
    """把遊戲放進 root（網站根目錄）。only_missing=True 時 shared/ 等共用檔只補缺的。回傳新增的路徑。"""
    added = []

    def copy_tree(src: Path, dst: Path):
        for f in sorted(src.rglob("*")):
            if f.is_dir():
                continue
            target = dst / f.relative_to(src)
            if target.exists():
                if not only_missing:
                    fail(f"不應該出現的既有檔案：{target}")
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, target)
            added.append(str(target.relative_to(root)))

    copy_tree(GAMES / "site" / "shared", root / "shared")
    if not (root / "my-log.html").exists():
        shutil.copy2(GAMES / "site" / "my-log.html", root / "my-log.html")
        added.append("my-log.html")
    if not (root / "LICENSE").exists():
        shutil.copy2(GAMES / "LICENSE", root / "LICENSE")
        added.append("LICENSE")
    shutil.copytree(GAMES / "site" / "games" / template, root / "games" / slug)
    shutil.copytree(GAMES / "tests" / template, root / "tests" / slug)
    added += [f"games/{slug}/", f"tests/{slug}/"]
    if not (root / "tests" / "mylog").exists():
        shutil.copytree(GAMES / "tests" / "mylog", root / "tests" / "mylog")
        rewrite_tests(root / "tests" / "mylog", "-", "-")
        added.append("tests/mylog/")
    replace_once(root / "games" / slug / "engine.js",
                 f"export const GAME_ID = '{template}';", f"export const GAME_ID = '{slug}';")
    rewrite_tests(root / "tests" / slug, template, slug)
    return added


def report_board(template: str, root: Path, slug: str, added: list[str]) -> None:
    print(f"已建立 {template} 遊戲：{root}")
    print(f"  遊戲程式：games/{slug}/（GAME_ID 已改成 {slug}）")
    print(f"  這次新增：{'、'.join(added)}")
    print()
    print("本機開啟（頁面是 ES modules，不能直接雙擊 file:// 開）：")
    print(f'  python3 -m http.server 8000 --bind 127.0.0.1 --directory "{root}"')
    print(f"  瀏覽器開 http://127.0.0.1:8000/games/{slug}/" + ("（加 ?mode=rule 是先選規則模式）" if template == "step-board" else ""))
    print(f"  誤解紀錄：http://127.0.0.1:8000/my-log.html（同一個網址與連接埠底下的所有遊戲）")
    print("  預設用暱稱登入；要用「班級-座號」加 ?ns=class。")
    print()
    print("跑測試與瀏覽器檢查：")
    print(f'  node --test "{root / "tests"}"')
    print(f'  python3 "{SKILL_DIR / "scripts" / "check_game.py"}" "{root}" --game {slug} --out "{root / "check-output"}"')
    print("打包成單一 HTML（雙擊就能玩；伺服器版改了要重新打包）：")
    print(f'  python3 "{SKILL_DIR / "scripts" / "bundle_single.py"}" "{root / "games" / slug}" "{root / (slug + ".html")}"')


def copy_board(template: str, dest: Path, slug: str, add: bool) -> None:
    for need in (GAMES / "site" / "games" / template, GAMES / "site" / "shared", GAMES / "tests" / template, GAMES / "LICENSE", GAMES / "site" / "my-log.html"):
        if not need.exists():
            fail(f"找不到範本檔案：{need}")
    if add:
        if not dest.is_dir() or not (dest / "shared").is_dir():
            fail(f"--add 的目的地要是已有 shared/ 的網站資料夾：{dest}")
        if inside_skill(dest):
            fail("不要把新遊戲建在 skill 資料夾裡面。")
        for p in (dest / "games" / slug, dest / "tests" / slug):
            if p.exists():
                fail(f"已存在：{p}（不覆寫，請換一個 slug）")
        added = build_game(dest, template, slug, only_missing=True)
        report_board(template, dest.resolve(), slug, added)
        return
    tmp = staging_dir(dest)
    try:
        added = build_game(tmp, template, slug, only_missing=False)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    finalize(tmp, dest)
    report_board(template, dest.resolve(), slug, added)


def copy_mini(template: str, dest: Path, slug: str) -> None:
    src = MINI / f"{template}.html"
    if not src.exists():
        fail(f"找不到範本檔案：{src}")
    target = dest if dest.suffix == ".html" else dest / "index.html"
    tmp = staging_dir(dest)
    try:
        staged = tmp / "index.html"
        shutil.copy2(src, staged)
        replace_once(staged, f"id: 'minigame-{template}',", f"id: '{slug}',")
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    if dest.suffix == ".html":
        if dest.exists():
            shutil.rmtree(tmp, ignore_errors=True)
            fail(f"目的地在複製途中被建立了：{dest}。沒有覆寫，請重新執行。")
        os.rename(staged, dest)
        shutil.rmtree(tmp, ignore_errors=True)
    else:
        finalize(tmp, dest)
    path = target.resolve()
    print(f"已建立 {template} 小遊戲：{path}")
    print(f"  GAME.id 已改成 {slug}；只要改檔案裡「題目資料區」的 GAME 物件。")
    print("  結算畫面有「下載本次誤解紀錄（JSON）」；和遊戲放在同一個網站時，my-log.html 也看得到。")
    print()
    print("本機開啟：單檔、不連外部網址，直接雙擊即可；或在終端機執行")
    print(f'  open "{path}"        （macOS）')
    print("要給同一個 Wi-Fi 的平板開，可以在檔案所在資料夾執行")
    print(f'  python3 -m http.server 8000 --directory "{path.parent}"')
    print(f"  再用平板開 http://<這台電腦的區網 IP>:8000/{path.name}")


def main() -> None:
    all_templates = {**BOARD_TEMPLATES, **MINI_TEMPLATES}
    ap = argparse.ArgumentParser(description="複製單人遊戲範本到新資料夾（不覆寫既有檔案）。")
    ap.add_argument("template", nargs="?", choices=sorted(all_templates), help="範本代碼")
    ap.add_argument("dest", nargs="?", help="目的地：遊戲用新資料夾（或 --add 時用既有網站資料夾）；小遊戲可給 .html 檔名或新資料夾")
    ap.add_argument("--slug", help="遊戲代碼（小寫英數與連字號，2～40 字）；省略時取目的地名稱")
    ap.add_argument("--add", action="store_true", help="把遊戲加進既有的網站資料夾（共用 shared/ 與 my-log.html）")
    ap.add_argument("--list", action="store_true", help="列出所有範本")
    args = ap.parse_args()

    if args.list:
        for k, v in all_templates.items():
            print(f"{k:12} {v}")
        print("\n打包成單一 HTML：scripts/bundle_single.py；瀏覽器檢查：scripts/check_game.py")
        return
    if not args.template or not args.dest:
        ap.error("需要 template 與 dest（或用 --list 看範本）")

    dest = Path(args.dest).expanduser()
    if args.template in BOARD_TEMPLATES:
        if not args.add:
            ensure_new(dest)
        slug = pick_slug(args.slug, dest, set(BOARD_TEMPLATES), add=args.add)
        copy_board(args.template, dest, slug, args.add)
    else:
        if args.add:
            fail("--add 只用在 step-board、chain-match、coord-plane、cross-factor、radical-make、cipher-quest；小遊戲直接給新的檔名。")
        ensure_new(dest)
        if dest.suffix != ".html" and dest.suffix:
            fail("小遊戲的目的地請給 .html 檔名，或一個沒有副檔名的新資料夾。")
        slug = pick_slug(args.slug, dest, {f"minigame-{k}" for k in MINI_TEMPLATES} | set(BOARD_TEMPLATES))
        copy_mini(args.template, dest, slug)


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_MATH_PRACTICE_KIT_SCRIPTS_NEW_GAME_PY_655874801C

test -f "{{SYNC_ROOT}}/skills/math-practice-kit/SKILL.md" && echo "math-practice-kit installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
