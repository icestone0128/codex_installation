# 20-SOIL-Image-Deck-Skill-安裝

> 版本：2026-07-20 三 Agent 共用 v2 版
> 用途：建立 SOIL 風格 image-first 簡報，每頁以 AI 生成全頁圖像為核心，再打包成 .pptx，支援 baked 與 plate 模式。
> 成品：下載者可直接使用本文文末「內建 Skill 完整安裝內容」建立 `{{SYNC_ROOT}}/skills/soil-image-deck/`，不需要取得原作者本機資料夾。

## 來源與歷史紀錄

- 初次同步日期：2026-05-25。
- v2 更新日期：2026-07-13。
- 原始來源包：使用者提供的 SOIL Deck skills package；本版已整理為 `soil-image-deck`。
- v2 來源：`mathruffian-dot/soil-image-deck`，讀取 commit `a4da933 feat: add shared SOIL deck core`。
- 2026-07-13 補入 `yaml-image-deck` 路由：通用 YAML 圖片式簡報改用 LazyPack Item 38；需要 SOIL 六引擎才使用本 skill。
- 三 Agent 共用全域 skill：`{{SYNC_ROOT}}/skills/soil-image-deck/SKILL.md`。
- Obsidian 全域索引已記錄用途：SOIL 全圖像 PPTX；以 Codex 影像生成建立每頁全版圖，再用打包腳本輸出 baked 或可疊 editable text 的 plate 模式。

## 這版和來源工具文件的差異

| 項目 | 三 Agent 共用版調整 |
|---|---|
| 1 | 將 Windows-only 範例改為跨平台 `python` / `python3` 指令，避免限定單一終端環境。 |
| 2 | v2 改為完整 SOIL image deck package，包含 `assets/soil-spec-template.yaml`、`references/soil-deck-core.md`、YAML profile、prompt contract、layout recipes、validation 與 subagent batching 指引。 |
| 3 | 新增 `scripts/validate_spec.py` 與 `scripts/verify_images.py`，並更新 `scripts/pack_pptx.py`：baked 模式先裁切 16:9；plate 模式要求繁中粗圓字型，不再默默退回尖角預設字型。 |
| 4 | 正式安裝路徑統一為 `{{SYNC_ROOT}}/skills/soil-image-deck/`。 |
| 5 | 補入分流規則：`yaml-image-deck` 處理非 SOIL 的 NotebookLM-style / YAML-controlled image deck，本 skill 專注 SOIL 教學圖片式 PPTX。 |

## 安裝方式

1. 打開本文文末「內建 Skill 完整安裝內容」。
2. 把整段安裝腳本複製到自己的環境執行。
3. 執行前先把 `{{CODEX_HOME}}` 替換成自己的 Codex 設定資料夾，例如 `{{HOME}}/.codex`。
4. 若要使用內建 Python helpers，安裝依賴：

```bash
python3 -m pip install -r "{{SYNC_ROOT}}/skills/soil-image-deck/requirements.txt"
```

裝過 Item 34 共用工具包的電腦，改用 `python-tools-python -m pip install -r "{{SYNC_ROOT}}/skills/soil-image-deck/requirements.txt"`，之後的腳本也用 `python-tools-python` 執行；Windows 用 `py -3`。

依賴包含 `PyYAML`、`Pillow` 與 `python-pptx`，供 `validate_spec.py`、`verify_images.py` 與 `pack_pptx.py` 使用。

5. 安裝後依 Item 16 確認三 Agent 原生入口，分別重載 skill 清單。

## 驗證

```bash
test -f "{{SYNC_ROOT}}/skills/soil-image-deck/SKILL.md" && echo "soil-image-deck SKILL.md ok"
test -f "{{SYNC_ROOT}}/skills/soil-image-deck/assets/soil-spec-template.yaml" && echo "soil spec template ok"
test -d "{{SYNC_ROOT}}/skills/soil-image-deck/references" && echo "references ok"
test -d "{{SYNC_ROOT}}/skills/soil-image-deck/scripts" && echo "scripts ok"
python3 -m pip install -r "{{SYNC_ROOT}}/skills/soil-image-deck/requirements.txt"
python3 "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/validate_spec.py" --spec "{{SYNC_ROOT}}/skills/soil-image-deck/assets/soil-spec-template.yaml"
```

合理結果是每一行都顯示 `ok`。

## 使用方式

安裝後可用下列語句觸發：

- 「使用 soil-image-deck 幫我做簡報」
- 「用 SOIL 架構做一份教學簡報」
- 「幫我把這份教材轉成 SOIL 風格 slides」
- 「幫我檢查這份 SOIL deck 的教學流與認知負荷」

觸發語意包含：pure image deck, all-image slides, AI-generated poster-like slides, visual-impact teaching slides, livestream opening slides, social sharing slides, 不需要後續文字編輯的簡報。

## 預設工作流程

1. 讀取使用者提供的主題、素材、教學目標、受眾與輸出格式。
2. 先完成 SOIL 六引擎：概念定位、脈絡定位、頁面架構、認知編修、風格建構、生產驗證。
3. 先做 renderer-neutral SOIL Core，保留 `learning_task`、`semantic_structure`、`layout.id`、`visible_text` 與 `speaker_only`，YAML 最後才出場。
4. 建立或更新 `spec.yaml`，先跑 `validate_spec.py`，再生成黃金樣張並鎖定風格。
5. 若需要 bitmap 視覺，使用當前 Agent 的原生生圖能力；若缺少，改走已核准 API／CLI／手動流程，不用本機假圖替代。
6. 以 `verify_images.py` 檢查圖片存在與 16:9 比例，打包後再檢查 PPTX 可開啟、文字可讀、版面不溢出、引用資源可攜。

## 踩坑紀錄

### 1. 不要把來源工具專用路徑帶進正式安裝

正式版使用三 Agent 共用主版本 `{{SYNC_ROOT}}/skills/soil-image-deck/`。來源工具專用命令改寫為共用工作流與三個 adapter，不複製來源作者的本機路徑。

### 2. AI 圖像規則不能用本機假圖替代

這三組 SOIL skills 的品質前提是視覺素材由當前 Agent 可用的高品質影像生成路線產生。只有精準幾何、數學圖或明確 prototype 需求可使用 deterministic SVG／Python 圖形。

### 3. 可攜式 package 要包含 assets / references / scripts / agents

只複製 `SKILL.md` 不夠。本文內嵌完整 v2 package，包含來源 package 中必要的 `assets/`、`references/`、`scripts/` 與 `agents/openai.yaml`。

### 4. YAML 不是第一步

v2 的重點是先完成概念、脈絡、頁面架構與認知編修，再把決策寫進 YAML。不要一開始就把任務變成填表，否則簡報會格式正確但教學意圖不清楚。

### 5. Plate 模式必須守住繁中粗圓字體

新版 `pack_pptx.py` 會尋找 `jf open 粉圓 2.1`、`GenSenRounded TW` 或 `GenJyuuGothic` 等繁中粗圓字型。找不到時會停止，避免輸出尖角、機械感或不符合樣張風格的文字。

## 最終檢查清單

- [ ] `{{SYNC_ROOT}}/skills/soil-image-deck/SKILL.md` 存在。
- [ ] assets / references / scripts / agents 依本 skill package 實際內容存在。
- [ ] `validate_spec.py` 可通過內建 `assets/soil-spec-template.yaml`。
- [ ] package 共用核心沒有來源工具專屬路徑或單一 Agent frontmatter；差異均有 adapter 註記。
- [ ] Codex、Claude、AntiGravity 重載後，都可用 `soil-image-deck` 或 SOIL 簡報相關語句觸發。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`soil-image-deck`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- soil-image-deck ----
mkdir -p "{{SYNC_ROOT}}/skills/soil-image-deck"
# soil-image-deck/LICENSE
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/LICENSE")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/LICENSE" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_LICENSE_C693279643'
MIT License

Copyright (c) 2026 三師爸 Sense Bar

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
AGENT_LAZYPACK_SOIL_IMAGE_DECK_LICENSE_C693279643

# soil-image-deck/NOTICE.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/NOTICE.md")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/NOTICE.md" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_NOTICE_MD_53337BF7EA'
# 第三方來源說明

## 改寫來源

本技能的工作流程與部分腳本改寫自 [mathruffian-dot/soil-image-deck](https://github.com/mathruffian-dot/soil-image-deck)
（Copyright (c) 2026 三師爸 Sense Bar，MIT License）。上游授權全文見同資料夾的 `LICENSE`。

## 本機和上游的差別

- `SKILL.md` 與 `references/plate-overlay.md` 以繁體中文重寫：生圖改走 `image-generator`（三個 Agent 各自的路線），
  黃金樣張要當參考圖送進引擎、中途換引擎先問、收費課程不用只能非商業使用的引擎、每張 AI 圖寫紀錄，
  三個 Agent 都用本機 `pack_pptx.py` 打包並用 `render_check.py` 轉圖複查。
- `scripts/pack_pptx.py`、`scripts/validate_spec.py`、`scripts/verify_images.py` 已有本機改動，檔頭逐項列出；
  上游更新時逐段合併，不直接覆蓋。
- `scripts/render_check.py` 與 `tests/` 是本機新增。
- `assets/soil-spec-template.yaml`：同版型連續上限改成 2（與 `references/layout-recipes.md` 一致），字型候選加上 macOS 內建的圓體-繁。
- 其餘 `references/`、`agents/openai.yaml` 維持上游內容。
AGENT_LAZYPACK_SOIL_IMAGE_DECK_NOTICE_MD_53337BF7EA

# soil-image-deck/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/SKILL.md" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_SKILL_MD_0E95F5A366'
---
name: soil-image-deck
description: "觸發：SOIL 圖像簡報、純圖教學投影片、YAML 驅動 SOIL deck。每頁由 AI 生成整頁視覺驅動。"
---

# SOIL Image Deck

用 SOIL 教學設計（引起動機 → 維持注意 → 喚起行動，加上六引擎）規劃一份「每頁都是一張 AI 整頁圖」的教學簡報。
順序固定：先寫頁面規劃與 YAML 設計契約，再用黃金樣張鎖住風格，然後逐頁生圖、檢查、在本機打包成 PPTX、轉圖複查。

規劃層不綁輸出格式：同一份 SOIL 核心之後也能交給 `soil-html-deck` 做互動網頁，只有出圖相關欄位屬於本技能。
寫或搬移 YAML 前先讀 `references/soil-deck-core.md`。

## 個人風格優先序

- 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
- 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。

## 什麼時候用、什麼時候不用

- 用：SOIL 圖像簡報、純圖教學投影片、YAML 驅動的 SOIL deck、要 baked 或 plate 的 PPTX。
- 不用：不需要 SOIL 教學節奏或六引擎的一般圖像簡報 → `yaml-image-deck`；以可編輯文字與物件為主 →
  `soil-general-deck`；互動網頁簡報 → `soil-html-deck`；單張資訊圖 → `visual-prompt-kit` 的 infographic 版位。

## 設定軸

| 欄位（`deck.`） | 可選值 | 預設 |
| :-- | :-- | :-- |
| `output_mode` | `baked`、`plate` | 依需求（見〈兩種輸出〉） |
| `planning_mode` | `quick`、`yaml_spec` | `yaml_spec` |
| `generation_strategy` | `sequential`、`subagents` | `sequential`；使用者明確要求平行、環境也允許才用 `subagents` |
| `style_lock` | `none`、`golden_sample` | `golden_sample` |

`quick` 是本機補上的定義（上游只列名稱）：使用者已經給了逐頁內容，或只是 5 頁以內的試做時，引擎 1–4 不另寫書面規劃，
直接把頁面填進 `spec.yaml`；spec 仍要過 `validate_spec.py`，仍要做黃金樣張。內容還沒想清楚時不用 `quick`。

## 生圖路線（照 `image-generator`）

- 每一頁的圖都經 `image-generator`：Codex 用原生生圖；Claude 沒有內建生圖工具，用 `codex_image.py`，這就是 Claude
  的正式路線，照用不必另外問；AntiGravity 用原生生圖。不寫 API 程式，也不要求 API key。
- 不拿 Pillow、CSS、SVG、程式畫的形狀或佔位圖充當投影片的圖。
- 換到下一個引擎（Gemini、本機 Qwen）之前一律先問使用者，見〈中途換引擎與授權〉。
- 收下的圖存進專案的 `slides/images/`，檔名就是 spec 那頁的 `output`。退件的舊版連同紀錄移到 `slides/rejected/`，
  不留在 images 資料夾（`verify_images.py` 會擋）。
- 每張圖都寫 AI 圖紀錄（格式見 `image-generator/references/ai-image-record.md`）：Claude 加 `--record`；原生工具生完用
  `ai_image_record.py write` 補寫，並用 `--ref` 記下樣張。

## 黃金樣張要真的送進引擎

1. 先生一張有代表性的內容頁（不是封面）當樣張，檢查教學清楚度、版型、文字、粗圓字與風格，通過後把路徑寫進
   `design_system.style_reference`。
2. 後面每一頁都把樣張「當成圖」帶進生圖，不能只在 YAML 寫路徑。各路線帶法與提示詞寫法見
   `image-generator/references/series-consistency.md`（Codex、AntiGravity 原生附圖尚未實測，第一次先試一頁比對）。
   Claude 的指令：

   ```bash
   G="{{SYNC_ROOT}}/skills/image-generator/scripts"
   python3 "$G/codex_image.py" --prompt prompts/page_03.txt --ref slides/images/page_02.png \
     --shape landscape --size 1920x1080 --out slides/images/page_03.png --record
   ```

3. 本機 Qwen 不能帶參考圖；換過去前問使用者時要先講風格可能漂移。
4. 簡報要剛好 16:9：引擎的橫圖多半不是 16:9，`--size 1920x1080` 會置中裁掉邊緣，重要內容要在 safe area 內。

## 中途換引擎與授權

- 額度用完、登入失效或被擋時，照 `image-generator`〈Core Rule〉每次換引擎都先問。問的內容（已完成頁、待補頁、換到哪、
  會上傳到哪、風格風險）見 `series-consistency.md` 第 3 節。
- 使用者不同意就停下，回報已完成與待補的頁碼與檔名，等使用者決定。圖像簡報每一頁都是圖，沒有「先交無圖可編輯版」
  這個選項；也不自己換引擎、不把半套當完成交付。
- 收費課程的簡報不用本機 Qwen 的圖（只能非商業使用）；交付前跑 `ai_image_record.py check slides/images --commercial`。

## 字型

- baked：每一頁的提示詞都重複 `references/prompting.md` 的粗圓繁中字體段，排除尖角、窄長、機械感與模板字。
- plate：照全域〈文件轉圖、截圖與列印的字型〉先用文件指定的字型，也就是 spec 的
  `design_system.typography.plate_font_preferences`；都沒裝才由 `pack_pptx.py` 依內建候選挑本機有的粗圓字
  （jf open 粉圓、GenSenRounded TW、GenJyuuGothic／源柔ゴシック，最後是 macOS 內建的「圓體-繁」Yuanti TC），
  並印出實際用了哪一套。全都沒有就停下回報，不換成尖角字。
- PPTX 不內嵌字型：plate 簡報要在別台電腦（特別是 Windows）打開時，對方也要有那套字，否則 PowerPoint 會換字；交付時寫明。

## SOIL 六引擎

1. **概念定位**：一個大概念、三個子概念、常見誤解、學生要帶走的一句話、最少的事實包，並分清楚哪些上投影片、哪些用講的。
2. **脈絡定位**：排成引起動機 → 維持注意 → 喚起行動；10 頁大約 2／6／2。
3. **頁面架構**：每頁只有一個角色、一個核心觀點、一個學習任務、一種語意關係、一個 `layout.id`、最少的可見文字和一段畫面描述。
4. **認知編修**：逐頁檢查降雜訊、區塊化、增資訊、結構化、順脈絡、步驟化。
5. **風格建構**：從 `assets/soil-spec-template.yaml` 建 `spec.yaml`，寫定色票、固定外框、粗圓字、版型路由、safe area、圖像規則與驗收規則。
6. **製作**：照下一節的流程。

使用者交來的 SOIL YAML 已驗證、而且概念、流程、頁面角色與視覺系統都寫清楚時，才可以略過引擎 1–5。

## 製作流程與指令

先設兩個變數（`{{SYNC_ROOT}}` 換成本機的同步根目錄）。`python-tools-python` 是三個 Agent 共用、已裝 PyYAML、Pillow、
python-pptx 的 Python；沒有它時改用裝了這三個套件的 `python3`。Windows PowerShell 寫成
`$S = "<同步根目錄>\skills\soil-image-deck\scripts"`，再用 `py -3 "$S\validate_spec.py" --spec spec.yaml`。

```bash
S="{{SYNC_ROOT}}/skills/soil-image-deck/scripts"
G="{{SYNC_ROOT}}/skills/image-generator/scripts"
python-tools-python "$S/validate_spec.py" --spec spec.yaml                                   # 1. 生圖前
python-tools-python "$S/verify_images.py" --spec spec.yaml --images-dir slides/images         # 5. 缺檔、多出來的檔、16:9
python3 "$G/ai_image_record.py" check slides/images                                          # 6. 收費課程加 --commercial
python-tools-python "$S/pack_pptx.py" --mode baked --spec spec.yaml --images-dir slides/images --output slides/deck.pptx
python-tools-python "$S/pack_pptx.py" --mode plate --spec spec.yaml --images-dir slides/images --check-only   # plate 先檢查
python-tools-python "$S/render_check.py" --pptx slides/deck.pptx --out-dir slides/render --spec spec.yaml      # 8. 轉圖複查
```

1. `validate_spec.py` 要 `VALID` 才開始生圖。
2. 生黃金樣張並驗收，路徑寫回 spec。
3. 逐頁生圖：帶樣張、寫紀錄。平行生成先讀 `references/subagent-batching.md`，每個 worker 拿同一份 spec 與樣張。
4. 看每一張原圖和總覽；只重生沒過的頁，舊版移到 `slides/rejected/`。檢查項目見 `references/validation.md`。
5. `verify_images.py` 要 `VALID`：每頁的圖都在、資料夾裡沒有 spec 沒列的圖、比例是 16:9。
6. `ai_image_record.py check` 要 `PASS`；最後一行的各引擎張數照抄進回報。
7. 打包（見下一節）。
8. `render_check.py` 要 `PASS`，再打開 `slides/render/montage.png` 逐頁看。
9. 回報 PPTX、模式、圖資料夾、spec、AI 紀錄摘要、plate 實際用的字型，全部寫絕對路徑。

## 打包：三個 Agent 都用本機 `pack_pptx.py`

- 不用 Codex 的 Presentations 外掛：它預設把簡報放到雲端並回傳連結，投影片圖會上傳。三個 Agent 一律在本機打包，成品留在專案。
- baked 一律給 `--spec`：只打包 spec 列出的頁，缺圖就停，資料夾裡多出來的圖列為「略過」；有 `speaker_only` 就寫進備忘稿。
  不給 `--spec` 時只收嚴格命名的 `page_NN.png`，頁碼要從 1 連續，也不會有備忘稿。
- plate：每頁的 `overlay_blocks` 寫法見 `references/plate-overlay.md`。先跑 `--check-only`：字型、底圖、文字框有沒有超出
  投影片、估算字數放不放得下。估算偏保守，轉圖目視確認沒溢出後才可以加 `--allow-overflow`。
- 轉圖複查用 `render_check.py`：先列出 PPTX 用到的字型、沒裝就停（LibreOffice 無頭模式只讀它自己的字型資料夾，
  見全域〈文件轉圖字型〉），再用 LibreOffice 轉 PDF、轉成每頁 PNG，核對頁數、空白頁，拼出 `montage.png`。

## 兩種輸出

- `baked`：短文字直接畫在圖裡。適合示範、社群分享、開場與視覺敘事。
- `plate`：生無字底圖、留好文字區，打包時疊上可編輯文字。適合要長期使用、會再修改、有公式或精確數據的教材。

公式、精確幾何、圖表與數據要正確時，用 plate 疊原生文字或另做可編輯頁，不交給生圖畫。

## Agent 執行

- 共用步驟：同一份 spec、同一張樣張、同一套提示詞規則、同一組本機腳本與驗收。
- Codex adapter：原生生圖並附上樣張（未實測，第一次先試一頁）；生完補寫 AI 圖紀錄；打包與轉圖用本機腳本，不用 Presentations 外掛。
- Claude adapter：`codex_image.py --ref <樣張> --size 1920x1080 --record`；用 Bash 跑腳本，用 Read 看原圖與 `montage.png`。
- AntiGravity adapter：原生生圖並附上樣張（未實測，第一次先試一頁）；生完補寫紀錄；打包與轉圖用本機腳本。
- Fallback：目前的引擎不能用時先問使用者要不要換；不同意就停下，回報已完成與待補頁。
- 驗證：`validate_spec.py` 與 `verify_images.py` 都 `VALID`、`ai_image_record.py check` 為 `PASS`、`pack_pptx.py` 印 `[OK]`、
  `render_check.py` 為 `PASS`，而且看過 `montage.png`。

## 常見錯誤

- 重生的圖存成 `page_02_v2.png`，spec 還指著舊的 `page_02.png`：`verify_images.py` 會報 `extra`。新圖改成 spec 的檔名，舊版移到 `rejected/`。
- 只在 YAML 寫 `style_reference`、生圖時沒附樣張：每頁只收到文字描述，風格會漂移。
- Claude 路線沒加 `--size`：Codex 常回 3:2，`verify_images.py` 判不是 16:9。
- 用 Homebrew 的 `python3` 跑打包：它沒有 python-pptx，改用 `python-tools-python`。
- 在 zsh 照抄 Windows 寫法 `.\scripts\x.py`：反斜線會被吃掉，找不到檔。

## 停止條件

- `validate_spec.py` 沒過不生圖；`verify_images.py` 或 AI 圖紀錄檢查沒過不打包；`render_check.py` 沒過不交付。
- 使用者不同意換引擎：停下回報已完成與待補頁。
- plate 找不到任何粗圓字型：停下回報缺字型。

## 驗收

- 每頁一個學習任務與核心觀點，節奏照引起動機 → 維持注意 → 喚起行動（`references/validation.md`）。
- 第 2 頁起每張圖的紀錄都帶著樣張；收費課程的 `--commercial` 檢查通過。
- PPTX 頁數等於 spec 頁數；`montage.png` 看過，文字正確、沒有裁到重點、沒有螢幕或 mockup、plate 文字沒有溢出。

## 參考檔

- `references/soil-engines.md`：六引擎各自要交出的規劃。
- `references/soil-deck-core.md`：同一份規劃也要做互動網頁時。
- `references/yaml-profile.md`：寫 `spec.yaml` 前。
- `references/plate-overlay.md`：plate 模式的 `overlay_blocks` 欄位與打包檢查。
- `references/layout-recipes.md`：分配版型前。
- `references/prompting.md`：生圖前。
- `references/subagent-batching.md`：使用者要求平行生成時。
- `references/validation.md`：打包與交付前。
- `LICENSE`、`NOTICE.md`：上游 MIT 授權與本機改動說明。
AGENT_LAZYPACK_SOIL_IMAGE_DECK_SKILL_MD_0E95F5A366

# soil-image-deck/requirements.txt
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/requirements.txt")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/requirements.txt" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_REQUIREMENTS_TXT_4D7C51B1EF'
PyYAML
Pillow
python-pptx
AGENT_LAZYPACK_SOIL_IMAGE_DECK_REQUIREMENTS_TXT_4D7C51B1EF

# soil-image-deck/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/agents/openai.yaml" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "SOIL Image Deck"
  short_description: "用 SOIL 六引擎、黃金樣張與 YAML 生成一致的教學圖片簡報"
  default_prompt: "Use $soil-image-deck to turn this teaching topic into a SOIL image-first deck."
AGENT_LAZYPACK_SOIL_IMAGE_DECK_AGENTS_OPENAI_YAML_DEB9755D27

# soil-image-deck/assets/soil-spec-template.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/assets/soil-spec-template.yaml")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/assets/soil-spec-template.yaml" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_ASSETS_SOIL_SPEC_TEMPLATE_YAML_117B91FFD2'
schema_version: "soil_image_deck_v2"

deck:
  title: "SOIL image deck"
  audience: "Teachers"
  purpose: "Teach one concept clearly"
  takeaway: "One sentence students should retain"
  language: "zh-TW"
  output_mode: "baked"
  planning_mode: "yaml_spec"
  generation_strategy: "sequential"
  style_lock: "golden_sample"
  slide_count: 3

canvas:
  target_ratio: "16:9"
  safe_area_pct: {left: 6, right: 6, top: 10, bottom: 10}

soil_flow:
  sequence: [hook, attention, action]
  suggested_ratio: {hook: 0.2, attention: 0.6, action: 0.2}

design_system:
  visual_direction: "Warm educational editorial infographic"
  palette:
    background: "#F5F1E8"
    primary: "#176B87"
    highlight: "#F4A261"
    text: "#173042"
  typography:
    font_feel: "粗圓、飽滿、低稜角的繁體中文無襯線字"
    avoid: "尖角、窄長、機械感、科技模板字"
    plate_font_preferences:
      - "jf open 粉圓 2.1"
      - "GenSenRounded TW"
      - "GenJyuuGothic"
      - "Yuanti TC"
  style_reference: "slides/images/page_02.png"
  negative_prompt:
    - "不要 Logo 或浮水印"
    - "不要未指定文字"
    - "不要螢幕、投影幕或 mockup"

rhythm_policy:
  max_same_layout_in_row: 2
  alternate_visual_direction: true

layout_router:
  focus: "question_focus"
  hierarchy: "relationship_map"
  action: "action_next_step"

slides:
  - page: 1
    soil_phase: "hook"
    role: "question"
    learning_task: "Care about the problem"
    core_point: "The topic matters"
    semantic_structure: "focus"
    layout: {id: "question_focus", variant: "single_focal"}
    visible_text: {title: "為什麼要學？"}
    speaker_only: "Connect the question to the audience"
    visual: "One concrete tension or question"
    output: "slides/images/page_01.png"
  - page: 2
    soil_phase: "attention"
    role: "relationship"
    learning_task: "See how the parts relate"
    core_point: "Three parts work together"
    semantic_structure: "hierarchy"
    layout: {id: "relationship_map", variant: "three_layer_stack"}
    visible_text: {title: "三層一起工作", labels: ["概念", "脈絡", "頁面"]}
    speaker_only: "Explain one layer at a time"
    visual: "Three tactile layers connected into one teaching page"
    output: "slides/images/page_02.png"
  - page: 3
    soil_phase: "action"
    role: "action"
    learning_task: "Apply the method"
    core_point: "Start with the learning task"
    semantic_structure: "action"
    layout: {id: "action_next_step", variant: "center_statement"}
    visible_text: {title: "先決定學習任務"}
    speaker_only: "Ask the audience to apply the method"
    visual: "A teacher placing the final card into a coherent deck"
    output: "slides/images/page_03.png"

validation:
  regenerate_on:
    - "文字錯誤"
    - "字體不夠粗圓"
    - "教學任務或版型不清楚"
AGENT_LAZYPACK_SOIL_IMAGE_DECK_ASSETS_SOIL_SPEC_TEMPLATE_YAML_117B91FFD2

# soil-image-deck/references/layout-recipes.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/references/layout-recipes.md")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/references/layout-recipes.md" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_LAYOUT_RECIPES_MD_3B74F384E1'
# SOIL Controlled Layouts

| Teaching job | Layout ID | Budget |
|---|---|---|
| 封面 | `cover_hero` | One title, one visual idea |
| 問題引入 | `question_focus` | One large question |
| 迷思澄清 | `misconception_dual` | Two sides |
| 比較 | `comparison_split` | Two options |
| 流程 | `process_timeline` | Three to five steps |
| 分類 | `classification_grid` | Four or six groups |
| 案例 | `case_scene_analysis` | Scenario plus interpretation |
| 關係 | `relationship_map` | Hierarchy or causal chain |
| 數據 | `data_focus` | One number or chart |
| 總結 | `summary_three` | Three takeaways |
| 行動 | `action_next_step` | One next step |
| 過渡 | `section_divider` | One line, full bleed |

Do not repeat one layout more than twice in a row. Alternate visual weight while preserving title anchor, palette, rounded typography, material, and recurring motif.
AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_LAYOUT_RECIPES_MD_3B74F384E1

# soil-image-deck/references/plate-overlay.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/references/plate-overlay.md")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/references/plate-overlay.md" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_PLATE_OVERLAY_MD_18A5D95147'
# plate 模式的疊字欄位（overlay_blocks）

plate 模式的每一頁是「無字底圖＋可編輯文字」。底圖照一般流程生成（提示詞要求不畫任何字、留出安靜的文字區），
文字寫在該頁的 `overlay_blocks`，由 `scripts/pack_pptx.py --mode plate` 疊上去。`yaml-image-deck` 也用同一份欄位定義。

## 規則

- `deck.output_mode: plate` 時，每一頁都要有非空的 `overlay_blocks` 清單（`validate_spec.py` 會擋）。
- 底圖就是該頁 `output` 指的圖，滿版鋪在 13.333 × 7.5 吋的投影片上；不是 16:9 會置中裁切。找不到底圖就停，不會只剩底色。
- 座標與尺寸用 PowerPoint 英吋：`x`、`y` 是左上角，`w`、`h` 是寬高，整個框要在投影片內。
  生圖提示詞用的是百分比版位；換算是 `x = 百分比 ÷ 100 × 13.333`、`y = 百分比 ÷ 100 × 7.5`。
- 文字框要落在底圖預留的安靜區；轉圖後在 `montage.png` 看文字有沒有壓到圖案。

## 欄位

| 欄位 | 說明 |
| :-- | :-- |
| `type` | `title`、`subtitle`、`body`、`highlight`、`muted`、`badge`（圓角色塊加字）、`card`（只有色塊）、`bar`（細橫條）、`progress`（進度條） |
| `text` | 文字類必填；`\n` 換行 |
| `x`、`y`、`w`、`h` | 英吋，必填 |
| `size` | 字級（pt）；不填用下表預設 |
| `bold`、`color`、`align`、`anchor` | 粗體、顏色（色票名稱或 `#RRGGBB`）、水平對齊 `left／center／right`、垂直對齊 `top／middle／bottom` |
| `font` | 只有這個框要用別的字型時才填；平常用 spec 的字型 |
| `bg`、`border`、`border_width` | `badge`、`card` 的底色與框線 |
| `line_spacing` | 行距倍數，預設 1.2 |
| `current`、`total` | `progress` 用，0 ≤ current ≤ total |

| 類型 | 預設字級 | 預設粗細 | 預設顏色 |
| :-- | --: | :-- | :-- |
| `title` | 72 | 粗 | `text` |
| `subtitle` | 34 | 粗 | `primary` |
| `highlight` | 26 | 粗 | `highlight` |
| `body` | 21 | 一般 | `text` |
| `badge` | 18 | 粗 | `bg` |
| `muted` | 14 | 一般 | `muted` |

顏色名稱來自 `design_system.palette`：`background`（也可寫 `bg`）、`primary`、`highlight`、`text`，另可加 `card`、`muted`。
字型取 `design_system.typography.plate_font_preferences` 第一個本機有裝的；也可以加 `title_font`、`body_font` 分開指定。

## 範例

```yaml
deck:
  output_mode: "plate"
slides:
  - page: 2
    output: "slides/images/page_02.png"
    overlay_blocks:
      - {type: "title", text: "三層一起工作", x: 0.8, y: 0.6, w: 7.2, h: 1.4, color: "text"}
      - {type: "badge", text: "概念", x: 0.8, y: 2.5, w: 1.6, h: 0.6, bg: "primary"}
      - {type: "body", text: "先定學習任務，再決定畫面。", x: 0.8, y: 3.4, w: 6.0, h: 0.9}
```

## 檢查

```bash
python-tools-python "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/pack_pptx.py" --mode plate \
  --spec spec.yaml --images-dir slides/images --check-only
```

會檢查：字型（spec 指定的優先，沒有才換本機最接近的粗圓字，並印出用了哪一套）、每頁底圖在不在、`type` 與座標合不合法、
框有沒有超出投影片，以及依字級、框寬估算的行數放不放得進框高。估算把中文全形字當 1 個字寬、英數當約半個字寬，偏保守；
轉圖後確認沒有溢出，才可以在打包時加 `--allow-overflow` 放行估算超框的那幾個框。
AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_PLATE_OVERLAY_MD_18A5D95147

# soil-image-deck/references/prompting.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/references/prompting.md")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/references/prompting.md" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_PROMPTING_MD_F5263C9E0F'
# SOIL Image Prompt Contract

Compile prompts in this order:

1. Full 16:9 slide image and safe area.
2. Controlled layout and reading path.
3. Teaching visual and information relationship.
4. Exact visible text for baked mode.
5. Shared style and golden-sample reference.
6. Rounded Traditional Chinese typography.
7. Negative prompt.

Rounded typography block:

```text
Typography: bold rounded Traditional Chinese display lettering with thick even
strokes, soft terminals, generous counters, friendly proportions, and low corner
sharpness. Avoid angular geometric Chinese type, condensed mechanical forms,
sharp wedges, thin strokes, or techno-stencil lettering. Render only the quoted
text, exactly once, with no extra characters.
```

State that the output is the slide itself, not a screen, projector, or mockup.

For plate mode, prohibit all text and generate calm reserved zones around the final overlay layout.
AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_PROMPTING_MD_F5263C9E0F

# soil-image-deck/references/soil-deck-core.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/references/soil-deck-core.md")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/references/soil-deck-core.md" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_SOIL_DECK_CORE_MD_6359B215C1'
# SOIL Deck Core

Use one renderer-neutral planning model for Image, PowerPoint, and HTML outputs.

Core fields cover audience, purpose, SOIL flow, design system, page role, learning task, core point, semantic structure, visible copy, speaker-only content, and visual intent. Keep renderer-specific coordinates and behaviors outside the core.

```yaml
- page: 1
  soil_phase: "hook"
  role: "cover"
  learning_task: "Know why the topic matters"
  core_point: "One teachable claim"
  semantic_structure: "focus"
  layout: {id: "cover_hero", variant: "left_title_right_visual"}
  visible_text: {title: "Short title"}
  speaker_only: "What the teacher explains aloud"
  visual: {brief: "Concrete visual intent"}
```

## Renderer mapping

| Core field | Image/PPTX | Interactive HTML |
|---|---|---|
| `visible_text` | baked or plate overlay | live DOM text |
| `visual` | full slide or plate | hero/supporting asset |
| `layout.id` | image composition | responsive component |
| `semantic_structure` | visual relationship | interaction routing |
| `speaker_only` | notes or talk track | optional speaker mode |

When upgrading an Image Deck to HTML, preserve the core and add HTML-only `interaction`, `accessibility`, responsive behavior, and static fallback fields. Do not restart concept planning unless the existing core is incomplete.
AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_SOIL_DECK_CORE_MD_6359B215C1

# soil-image-deck/references/soil-engines.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/references/soil-engines.md")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/references/soil-engines.md" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_SOIL_ENGINES_MD_355967CF80'
# SOIL Planning Outputs

## Engine 1: Concept

- One central idea.
- Three supporting ideas.
- Three likely misunderstandings.
- One takeaway sentence.
- Minimal fact pack.
- Slide-visible content versus oral-only content.

## Engine 2: Context

- 引起動機: pain, curiosity, or a relevant question.
- 維持注意: explain, compare, classify, visualize, and practice.
- 喚起行動: synthesize, decide, apply, or take the next step.

## Engine 3: Page Architecture

For every page specify page number, SOIL phase, role, core point, learning task, semantic relationship, layout ID, visible text, oral-only content, visual brief, and output path.

## Engine 4: Cognitive Editing

- 降雜訊: remove decoration and repeated content.
- 區塊化: group related information.
- 增資訊: add labels, arrows, examples, or contrast only when helpful.
- 結構化: expose hierarchy and relationships.
- 順脈絡: place prerequisite ideas first.
- 步驟化: turn procedures into visible stages.

## Engines 5–6

Write the YAML design contract only after engines 1–4. Then generate and validate the deck; do not use YAML as a substitute for teaching judgment.
AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_SOIL_ENGINES_MD_355967CF80

# soil-image-deck/references/subagent-batching.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/references/subagent-batching.md")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/references/subagent-batching.md" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_SUBAGENT_BATCHING_MD_3439466C63'
# SOIL Subagent Batching

Use only when the user explicitly requests parallel generation and subagents are available.

1. Generate one representative content slide sequentially.
2. Review teaching clarity, layout, exact text, rounded typography, and style.
3. Save the approved golden sample and write its path into YAML.
4. Assign non-overlapping page ranges.
5. Give every worker the same spec, golden sample, output folder, and prompt contract.
6. Require separate prompt logs and visual inspection.
7. The primary agent reviews the final montage and selectively regenerates failures.

Parallel generation shares quota and does not guarantee consistency without the golden sample.
AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_SUBAGENT_BATCHING_MD_3439466C63

# soil-image-deck/references/validation.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/references/validation.md")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/references/validation.md" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_VALIDATION_MD_13ED9B90BE'
# SOIL Deck Validation

Validate teaching quality and artifact quality.

Teaching checks:

- The deck follows 引起動機 → 維持注意 → 喚起行動.
- Every page has one learning task and one core point.
- The layout exposes the intended relationship.
- Oral-only explanations are not crammed into the image.

Image checks:

- Exact text is correct and no extra text appears.
- Chinese display type is visibly bold and rounded, not angular or condensed.
- Safe area, subject count, layout, palette, material, and golden-sample style pass.
- No screen mockup, logo, watermark, or accidental UI appears.

Delivery checks:

1. Validate YAML and image count/ratio.
2. Inspect every source image and a montage.
3. Package the deck.
4. Render the exported PPTX and inspect the rendered montage.
5. Run overflow checks and report final absolute paths.
AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_VALIDATION_MD_13ED9B90BE

# soil-image-deck/references/yaml-profile.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/references/yaml-profile.md")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/references/yaml-profile.md" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_YAML_PROFILE_MD_92303F5525'
# SOIL YAML Profile

Use these top-level sections:

```yaml
schema_version: "soil_image_deck_v2"
deck: {}
canvas: {}
soil_flow: {}
design_system: {}
rhythm_policy: {}
layout_router: {}
slides: []
validation: {}
```

The fixed layer belongs in `design_system`; controlled layout choices belong in `layout_router`; page teaching data belongs in `slides`.

Required per-slide fields:

```yaml
- page: 1
  soil_phase: "hook"
  role: "cover"
  learning_task: "Know why this topic matters"
  core_point: "One teachable claim"
  semantic_structure: "focus"
  layout: {id: "cover_hero", variant: "left_title_right_visual"}
  visible_text: {title: "Short title"}
  speaker_only: "What the teacher explains aloud"
  visual: "Concrete image brief"
  output: "slides/images/page_01.png"
```

Use percentage zones for image prompts. Use PowerPoint coordinates only in `plate` overlay blocks.
AGENT_LAZYPACK_SOIL_IMAGE_DECK_REFERENCES_YAML_PROFILE_MD_92303F5525

# soil-image-deck/scripts/pack_pptx.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/pack_pptx.py")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/pack_pptx.py" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_PACK_PPTX_PY_51D5CCA4D8'
"""
soil-image-deck 打包腳本（Codex、Claude、AntiGravity 共用的本機 PPTX 打包路線；yaml-image-deck 也用這支）

兩種模式：
- baked：圖裡已含文字，每頁一張滿版圖。
- plate：圖是無字底圖，依 spec 每頁的 overlay_blocks 疊可編輯文字框。

來源：mathruffian-dot/soil-image-deck 的 scripts/pack_pptx.py（commit b139032，MIT License，
Copyright (c) 2026 三師爸 Sense Bar；授權全文見技能資料夾的 LICENSE）。
本機改動（2026-11-28，已不和上游逐位元相同；上游更新時逐段合併，不直接覆蓋）：
1. baked 只打包 spec 列出的頁（照 slides 的頁碼與各頁 output 檔名），缺檔就停；沒給 --spec 時只收嚴格命名
   page_NN.png 且頁碼要連續。重生留下的 page_02_bad.png 之類不會變成多一頁，會列為「略過」。
2. plate 改讀本技能自己的 v2 欄位：slides、design_system.palette、design_system.typography.plate_font_preferences、
   每頁 overlay_blocks；底圖用每頁 output，找不到就停（原本會悄悄只剩底色）。
3. 字型：spec 指定的字型優先；都沒裝才改用內建候選（含 macOS 內建「圓體-繁」Yuanti TC），並印出實際用的字型。
   東亞字型（a:ea）也一起寫入；原本只寫拉丁字型，中文會落回主題預設字。
4. plate 疊字前先檢查：文字框不得超出投影片、估算字數放不放得下；--check-only 只檢查不輸出。
5. spec 有 speaker_only 時寫進每頁備忘稿。
6. 字級註解改成中性描述；schema_version 也接受 yaml_image_deck_v1。
"""
from __future__ import annotations

import argparse
import math
import platform
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

import yaml
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

SLIDE_W_IN = 13.333
SLIDE_H_IN = 7.5
SUPPORTED_SCHEMAS = {"soil_image_deck_v2", "yaml_image_deck_v1"}
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}
STRICT_NAME = re.compile(r"^page_(\d{2,3})\.png$")


def crop_to_ratio(src_path: str, target_w_in: float, target_h_in: float,
                  images_dir: Path = None) -> str:
    """依目標寬高比中央裁切，避免 python-pptx 強制拉伸變形。"""
    if not src_path:
        return src_path
    target_ratio = target_w_in / target_h_in
    with Image.open(src_path) as source:
        w, h = source.size
        current_ratio = w / h
        if abs(current_ratio - target_ratio) < 0.01:
            return src_path
        if current_ratio > target_ratio:
            new_w = int(h * target_ratio)
            left = (w - new_w) // 2
            img = source.crop((left, 0, left + new_w, h))
        else:
            new_h = int(w / target_ratio)
            top = (h - new_h) // 2
            img = source.crop((0, top, w, top + new_h))
    cache_dir = (images_dir or Path(src_path).parent) / "cropped"
    cache_dir.mkdir(parents=True, exist_ok=True)
    out = cache_dir / f"{Path(src_path).stem}__{target_w_in:.2f}x{target_h_in:.2f}.png"
    img.save(out)
    return str(out)


DEFAULT_PALETTE = {
    "bg": "#0D1B2A",
    "primary": "#00C6FF",
    "highlight": "#FFD700",
    "card": "#1E3A5F",
    "text": "#FFFFFF",
    "muted": "#A5B4CB",
}

# 內建候選：spec 指定的字型都沒裝時才用。最後兩個是 macOS 內建的「圓體-繁」（同一套字的英文與中文名）。
ROUNDED_FONT_CANDIDATES = [
    "jf open 粉圓 2.1",
    "jf open 粉圓",
    "GenSenRounded TW",
    "GenJyuuGothic",
    "源柔ゴシック",
    "Yuanti TC",
    "圓體-繁",
]

MAC_FONT_DIRS = [
    "/System/Library/Fonts",
    "/Library/Fonts",
    "~/Library/Fonts",
    "/System/Library/AssetsV2",
]


def _families_from_files() -> list[list[str]]:
    """Fallback when fc-list is missing (plain macOS): read family names from font files with Pillow."""
    from PIL import ImageFont

    families: list[list[str]] = []
    for root in MAC_FONT_DIRS:
        base = Path(root).expanduser()
        if not base.is_dir():
            continue
        pattern = "com_apple_MobileAsset_Font*/*/AssetData/*" if base.name == "AssetsV2" else "**/*"
        for path in base.glob(pattern):
            if path.suffix.lower() not in {".ttf", ".otf", ".ttc"}:
                continue
            for index in range(8 if path.suffix.lower() == ".ttc" else 1):
                try:
                    name = ImageFont.truetype(str(path), size=12, index=index).getname()[0]
                except Exception:
                    break
                if name:
                    families.append([name])
    return families


def installed_font_families() -> list[list[str]]:
    """Installed fonts as name lists (the first name is the one written into the PPTX)."""
    families: list[list[str]] = []
    if platform.system() == "Windows":
        try:
            import winreg

            key_path = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts"
            for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
                try:
                    with winreg.OpenKey(hive, key_path) as key:
                        index = 0
                        while True:
                            try:
                                display_name, _, _ = winreg.EnumValue(key, index)
                            except OSError:
                                break
                            families.append([display_name.replace(" (TrueType)", "").strip()])
                            index += 1
                except OSError:
                    continue
        except Exception:
            pass
        return families
    try:
        result = subprocess.run(["fc-list", "--format=%{family}\n"], capture_output=True, text=True, check=False)
        for line in result.stdout.splitlines():
            names = [part.strip().replace("\\-", "-") for part in line.split(",") if part.strip()]
            if names:
                families.append(names)
    except OSError:
        if platform.system() == "Darwin":
            families = _families_from_files()
    return families


def _norm_font(value: str) -> str:
    return "".join(value.casefold().split())


def find_font(candidate: str, families: list[list[str]]) -> str | None:
    """The PPTX name of the installed font matching candidate, or None."""
    wanted = _norm_font(candidate)
    for names in families:
        if any(_norm_font(name) == wanted for name in names):
            return names[0]
    for names in families:
        for name in names:
            have = _norm_font(name)
            shorter = min(have, wanted, key=len)
            if len(shorter) >= 4 and (wanted in have or have in wanted):
                return names[0]
    return None


def resolve_rounded_font(preferences, families: list[list[str]] | None = None) -> tuple[str, bool]:
    """(font name, substituted) — spec fonts first, then the built-in rounded list; never an angular default."""
    if isinstance(preferences, str):
        preferences = [preferences]
    preferences = [p for p in (preferences or []) if isinstance(p, str) and p.strip()]
    families = installed_font_families() if families is None else families
    for candidate in preferences:
        found = find_font(candidate, families)
        if found:
            return found, False
    for candidate in ROUNDED_FONT_CANDIDATES:
        if candidate in preferences:
            continue
        found = find_font(candidate, families)
        if found:
            return found, True
    raise SystemExit(
        "plate 模式需要繁體中文粗圓字型，但 spec 指定的與內建候選都沒有安裝："
        + "、".join(dict.fromkeys([*preferences, *ROUNDED_FONT_CANDIDATES]))
        + "。macOS 可在「字體簿」下載「圓體-繁」；本技能不會默默換成尖角字型。"
    )


def hex_to_rgb(h: str) -> RGBColor:
    h = h.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _resolve_color(name_or_hex: str, palette: dict) -> RGBColor:
    if not name_or_hex:
        return hex_to_rgb("#FFFFFF")
    if name_or_hex.startswith("#"):
        return hex_to_rgb(name_or_hex)
    hex_v = palette.get(name_or_hex, "#FFFFFF")
    return hex_to_rgb(hex_v)


def set_run_font(run, name: str) -> None:
    """Write the font as Latin, East Asian and complex-script typeface, so Chinese text uses it too."""
    run.font.name = name  # <a:latin>
    rpr = run._r.get_or_add_rPr()
    anchor = rpr.find(qn("a:latin"))
    for tag in ("a:ea", "a:cs"):
        element = rpr.find(qn(tag))
        if element is None:
            element = rpr.makeelement(qn(tag), {})
            anchor.addnext(element)
        element.set("typeface", name)
        anchor = element


# 類型預設值：字級沿用來源的 55／34／21／13 黃金比例階層，標題放大到 72 pt 增加海報感。
TYPE_DEFAULTS = {
    "title":     {"size": 72, "bold": True,  "color": "text"},
    "subtitle":  {"size": 34, "bold": True,  "color": "primary"},
    "body":      {"size": 21, "bold": False, "color": "text"},
    "badge":     {"size": 18, "bold": True,  "color": "bg"},
    "highlight": {"size": 26, "bold": True,  "color": "highlight"},
    "muted":     {"size": 14, "bold": False, "color": "muted"},
}
TEXT_TYPES = set(TYPE_DEFAULTS)
SHAPE_TYPES = {"card", "bar", "progress"}
BLOCK_TYPES = TEXT_TYPES | SHAPE_TYPES
TITLE_TYPES = {"title", "subtitle", "badge", "highlight"}
BADGE_MARGIN_IN = 2 * 30000 / 914400


def char_em(ch: str) -> float:
    if ch.isspace():
        return 0.3
    return 1.0 if unicodedata.east_asian_width(ch) in ("W", "F", "A") else 0.55


def estimate_height_in(text: str, size_pt: float, box_w_in: float, line_spacing: float = 1.2) -> float:
    """Rough height a wrapped text needs; math.inf when one character is wider than the box."""
    em_in = size_pt / 72
    lines = 0
    for paragraph in text.split("\n"):
        widths = [char_em(ch) * em_in for ch in paragraph]
        if widths and max(widths) > box_w_in:
            return math.inf
        lines += max(1, math.ceil(sum(widths) / box_w_in)) if box_w_in > 0 else 1
    return lines * size_pt * line_spacing / 72


def check_block(block, where: str, allow_overflow: bool) -> tuple[list[str], list[str]]:
    """(errors, warnings) for one overlay block."""
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(block, dict):
        return [f"{where}: 要是對照表（type、x、y、w、h…）"], warnings
    btype = block.get("type", "body")
    if btype not in BLOCK_TYPES:
        return [f"{where}: type={btype} 不支援，可用 {', '.join(sorted(BLOCK_TYPES))}"], warnings
    try:
        x, y, w, h = (float(block[k]) for k in ("x", "y", "w", "h"))
    except (KeyError, TypeError, ValueError):
        return [f"{where}: x、y、w、h 要是數字（PowerPoint 英吋，投影片 {SLIDE_W_IN}×{SLIDE_H_IN}）"], warnings
    if min(x, y) < 0 or w <= 0 or h <= 0:
        errors.append(f"{where}: 位置不能是負的，寬高要大於 0")
    if x + w > SLIDE_W_IN + 0.01 or y + h > SLIDE_H_IN + 0.01:
        errors.append(f"{where}: 超出投影片（{x + w:.2f}×{y + h:.2f} > {SLIDE_W_IN}×{SLIDE_H_IN}）")
    if btype == "progress":
        try:
            current, total = int(block.get("current", 1)), int(block.get("total", 10))
            if total <= 0 or not 0 <= current <= total:
                raise ValueError
        except (TypeError, ValueError):
            errors.append(f"{where}: progress 要有 0 ≤ current ≤ total、total > 0")
    if btype in TEXT_TYPES:
        text = block.get("text")
        if not isinstance(text, str) or not text.strip():
            errors.append(f"{where}: {btype} 要有 text")
        else:
            size = float(block.get("size") or TYPE_DEFAULTS[btype]["size"])
            width = w - BADGE_MARGIN_IN if btype == "badge" else w
            spacing = 1.2 if btype == "badge" else float(block.get("line_spacing", 1.2))
            need = estimate_height_in(text, size, width, spacing)
            if need > h + 0.02:
                message = (f"{where}: 「{text[:16]}」估計需要高 {need:.2f} 吋，框只有 {h:.2f} 吋"
                           if need != math.inf else f"{where}: 框寬 {w:.2f} 吋放不下單一個 {size:g} pt 的字")
                (warnings if allow_overflow else errors).append(message)
    return errors, warnings


def add_textbox(slide, block: dict, palette: dict, default_font: str, title_font: str | None = None, body_font: str | None = None):
    """依 block 規格在 slide 上加一個文字框或形狀。
    block keys: type, text, x, y, w, h, size, bold, color, align, anchor, font, bg, border, line_spacing
    """
    btype = block.get("type", "body")
    x = Inches(float(block["x"]))
    y = Inches(float(block["y"]))
    w = Inches(float(block["w"]))
    h = Inches(float(block["h"]))
    text = block.get("text", "")
    size = block.get("size")
    bold = block.get("bold")
    color_name = block.get("color")
    align_name = (block.get("align") or "left").lower()
    align_map = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}
    anchor_map = {"top": MSO_ANCHOR.TOP, "middle": MSO_ANCHOR.MIDDLE, "bottom": MSO_ANCHOR.BOTTOM}
    anchor_name = (block.get("anchor") or "top").lower()

    d = TYPE_DEFAULTS.get(btype, TYPE_DEFAULTS["body"])
    size = size or d["size"]
    bold = d["bold"] if bold is None else bold
    color_name = color_name or d["color"]

    # 決定字型：block.font > 類型配對 > default_font
    font_name = block.get("font")
    if not font_name:
        font_name = (title_font if btype in TITLE_TYPES else body_font) or default_font

    # badge = 先畫圓角矩形底色，再放文字
    if btype == "badge":
        bg_color_name = block.get("bg") or "primary"
        shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
        shape.fill.solid()
        shape.fill.fore_color.rgb = _resolve_color(bg_color_name, palette)
        shape.line.fill.background()
        tf = shape.text_frame
        tf.margin_left = tf.margin_right = Emu(30000)
        tf.margin_top = tf.margin_bottom = Emu(20000)
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        p.text = text
        for run in p.runs:
            run.font.size = Pt(size)
            run.font.bold = True
            run.font.color.rgb = _resolve_color(color_name, palette)
            set_run_font(run, font_name)
        return

    # card = 矩形卡片底，無文字（僅背景）
    if btype == "card":
        card_color = block.get("bg") or "card"
        border_color = block.get("border")
        shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
        shape.fill.solid()
        shape.fill.fore_color.rgb = _resolve_color(card_color, palette)
        if border_color:
            shape.line.color.rgb = _resolve_color(border_color, palette)
            shape.line.width = Pt(block.get("border_width", 1.5))
        else:
            shape.line.fill.background()
        return

    # bar = 細橫條
    if btype == "bar":
        shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
        shape.fill.solid()
        shape.fill.fore_color.rgb = _resolve_color(color_name, palette)
        shape.line.fill.background()
        return

    # progress = 進度條（current／total）
    if btype == "progress":
        current = int(block.get("current", 1))
        total = int(block.get("total", 10))
        track_color = block.get("track") or "card"
        fill_color = block.get("color") or "primary"
        track = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
        track.fill.solid()
        track.fill.fore_color.rgb = _resolve_color(track_color, palette)
        track.line.fill.background()
        ratio = max(0.0, min(1.0, current / total))
        fill_w = int(w * ratio)
        if fill_w > 0:
            fill = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, Emu(fill_w), h)
            fill.fill.solid()
            fill.fill.fore_color.rgb = _resolve_color(fill_color, palette)
            fill.line.fill.background()
        return

    # 一般文字框
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor_map.get(anchor_name, MSO_ANCHOR.TOP)
    tf.margin_left = tf.margin_right = Emu(0)
    tf.margin_top = tf.margin_bottom = Emu(0)
    line_spacing = block.get("line_spacing", 1.2)  # 行距約為字高的 1.2 倍
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align_map.get(align_name, PP_ALIGN.LEFT)
        p.line_spacing = line_spacing
        p.text = line
        for run in p.runs:
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.color.rgb = _resolve_color(color_name, palette)
            set_run_font(run, font_name)


def load_spec(spec_path: Path) -> dict:
    spec = yaml.safe_load(Path(spec_path).read_text(encoding="utf-8"))
    if not isinstance(spec, dict):
        raise SystemExit(f"{spec_path} 不是 YAML 對照表")
    if spec.get("schema_version") not in SUPPORTED_SCHEMAS:
        raise SystemExit(f"schema_version 要是 {' 或 '.join(sorted(SUPPORTED_SCHEMAS))}；"
                         "舊的 pages／style／blocks 格式已不支援，請改用 slides 與 overlay_blocks")
    slides = spec.get("slides")
    if not isinstance(slides, list) or not slides:
        raise SystemExit("spec.yaml 的 slides 要是非空清單")
    return spec


def planned_pages(spec: dict) -> list[tuple[int, str, dict]]:
    """(page, image file name, slide) in page order; stops on duplicates or a missing output."""
    pages = []
    for index, slide in enumerate(spec["slides"], 1):
        if not isinstance(slide, dict) or not slide.get("output"):
            raise SystemExit(f"slides[{index}] 缺少 output")
        pages.append((int(slide.get("page", index)), Path(slide["output"]).name, slide))
    pages.sort(key=lambda item: item[0])
    names = [name for _, name, _ in pages]
    if len(set(names)) != len(names):
        raise SystemExit("slides 有重複的 output 檔名")
    return pages


def image_files(images_dir: Path) -> list[Path]:
    return sorted(p for p in images_dir.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES)


def strict_pages(images_dir: Path) -> tuple[list[Path], list[Path]]:
    """(page_NN.png files in order, ignored files) for packing without a spec."""
    numbered, ignored = [], []
    for path in image_files(images_dir):
        match = STRICT_NAME.match(path.name)
        (numbered.append((int(match.group(1)), path)) if match else ignored.append(path))
    numbered.sort()
    numbers = [n for n, _ in numbered]
    if numbers != list(range(1, len(numbers) + 1)):
        raise SystemExit(f"嚴格命名的頁碼要從 1 連續：找到 {numbers}。請給 --spec，或把多出來的檔移出資料夾")
    return [p for _, p in numbered], ignored


def add_notes(slide, text) -> None:
    if isinstance(text, str) and text.strip():
        slide.notes_slide.notes_text_frame.text = text.strip()


def new_presentation():
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W_IN)
    prs.slide_height = Inches(SLIDE_H_IN)
    return prs, prs.slide_layouts[6]


def pack_baked(images_dir: Path, output: Path, spec: dict | None = None):
    if spec is not None:
        pages = planned_pages(spec)
        missing = [name for _, name, _ in pages if not (images_dir / name).is_file()]
        if missing:
            raise SystemExit("缺少 spec 列出的圖，沒有打包：" + "、".join(missing))
        planned = {name for _, name, _ in pages}
        ignored = [p for p in image_files(images_dir) if p.name not in planned]
        entries = [(images_dir / name, slide) for _, name, slide in pages]
    else:
        files, ignored = strict_pages(images_dir)
        if not files:
            raise SystemExit(f"錯誤：{images_dir} 找不到 page_NN.png")
        print("[warn] 沒給 --spec：只打包嚴格命名的 page_NN.png，也不會寫備忘稿")
        entries = [(path, {}) for path in files]
    for path in ignored:
        print(f"  [略過] {path.name}（不在打包清單；退件的圖請移到 rejected/）")

    prs, blank = new_presentation()
    for path, slide_def in entries:
        png = crop_to_ratio(str(path), SLIDE_W_IN, SLIDE_H_IN, images_dir)
        slide = prs.slides.add_slide(blank)
        slide.shapes.add_picture(png, 0, 0, prs.slide_width, prs.slide_height)
        add_notes(slide, slide_def.get("speaker_only"))
        print(f"  [baked] {path.name}  <-  {Path(png).name}")

    output.parent.mkdir(parents=True, exist_ok=True)
    prs.save(output)
    print(f"[OK] {output.resolve()}  ({len(entries)} 頁)")


def plate_palette(spec: dict) -> dict:
    given = dict(((spec.get("design_system") or {}).get("palette") or {}))
    if "background" in given and "bg" not in given:
        given["bg"] = given["background"]
    return {**DEFAULT_PALETTE, **given}


def pack_plate(images_dir: Path, output: Path, spec: dict, check_only: bool = False,
               allow_overflow: bool = False, families: list[list[str]] | None = None):
    typography = (spec.get("design_system") or {}).get("typography") or {}
    preferences = typography.get("plate_font_preferences") or []
    default_font, substituted = resolve_rounded_font(preferences, families)
    if substituted:
        listed = "、".join(preferences) if preferences else "（spec 沒指定）"
        print(f"[font] spec 指定的字型 {listed} 都沒裝，改用本機有的最接近字型：{default_font}")
    else:
        print(f"[font] 使用 spec 指定的字型：{default_font}")
    title_font = typography.get("title_font") or default_font
    body_font = typography.get("body_font") or default_font
    palette = plate_palette(spec)

    errors: list[str] = []
    warnings: list[str] = []
    pages = planned_pages(spec)
    for page, name, slide_def in pages:
        if not (images_dir / name).is_file():
            errors.append(f"page {page}: 找不到底圖 {name}")
        blocks = slide_def.get("overlay_blocks")
        if not isinstance(blocks, list) or not blocks:
            errors.append(f"page {page}: plate 模式每頁要有非空的 overlay_blocks")
            continue
        for index, block in enumerate(blocks, 1):
            found, warned = check_block(block, f"page {page} overlay_blocks[{index}]", allow_overflow)
            errors += found
            warnings += warned
    for message in warnings:
        print(f"  [warn] {message}（已用 --allow-overflow 放行，轉圖後要目視確認）")
    if errors:
        raise SystemExit("plate 檢查沒過，沒有打包：\n- " + "\n- ".join(errors))
    if check_only:
        print(f"[OK] plate 檢查通過：{len(pages)} 頁，字型 {default_font}")
        return

    prs, blank = new_presentation()
    for page, name, slide_def in pages:
        slide = prs.slides.add_slide(blank)
        bg_shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        bg_shape.fill.solid()
        bg_shape.fill.fore_color.rgb = _resolve_color(slide_def.get("bg") or "bg", palette)
        bg_shape.line.fill.background()
        img_path = crop_to_ratio(str(images_dir / name), SLIDE_W_IN, SLIDE_H_IN, images_dir)
        slide.shapes.add_picture(img_path, 0, 0, prs.slide_width, prs.slide_height)
        for block in slide_def["overlay_blocks"]:
            add_textbox(slide, block, palette, default_font, title_font, body_font)
        add_notes(slide, slide_def.get("speaker_only"))
        print(f"  [plate] page {page}  img={name}  blocks={len(slide_def['overlay_blocks'])}")

    output.parent.mkdir(parents=True, exist_ok=True)
    prs.save(output)
    print(f"[OK] {output.resolve()}  ({len(pages)} 頁，字型 {default_font})")


def main(argv: list[str] | None = None):
    p = argparse.ArgumentParser(description="soil-image-deck／yaml-image-deck 打包 pptx（本機，不上傳）")
    p.add_argument("--images-dir", default="slides/images", help="圖片目錄")
    p.add_argument("--output", default="slides/output.pptx", help="輸出 pptx")
    p.add_argument("--mode", choices=["baked", "plate"], default="baked",
                   help="baked=圖內含文字；plate=底圖+可編輯文字框")
    p.add_argument("--spec", default=None, help="spec.yaml；plate 必填，baked 也應給（只打包 spec 列出的頁）")
    p.add_argument("--check-only", action="store_true", help="plate：只檢查字型、底圖與 overlay_blocks，不輸出")
    p.add_argument("--allow-overflow", action="store_true",
                   help="plate：字數估算超框時只警告（估算偏保守；轉圖目視確認過才用）")
    args = p.parse_args(argv)

    images_dir = Path(args.images_dir)
    if not images_dir.is_dir():
        raise SystemExit(f"找不到圖片目錄：{images_dir}")
    output = Path(args.output)
    spec = load_spec(Path(args.spec)) if args.spec else None

    if args.mode == "baked":
        if args.check_only:
            raise SystemExit("--check-only 只用在 plate")
        pack_baked(images_dir, output, spec)
    else:
        if spec is None:
            raise SystemExit("plate 模式需要 --spec <spec.yaml>")
        pack_plate(images_dir, output, spec, args.check_only, args.allow_overflow)


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_PACK_PPTX_PY_51D5CCA4D8

# soil-image-deck/scripts/render_check.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/render_check.py")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/render_check.py" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_RENDER_CHECK_PY_AB5E4B3FDA'
#!/usr/bin/env python3
"""Render a packed deck back to images and build a contact sheet, after checking its fonts.

Written for soil-image-deck and yaml-image-deck (2026-11-28); not from upstream.

  python-tools-python render_check.py --pptx slides/output.pptx --out-dir slides/render [--spec spec.yaml]

1. Lists every font the PPTX names (Latin and East Asian) and stops when one is not installed,
   because the converter would silently swap it (global rule: check the document's fonts first).
2. Converts with LibreOffice (headless, the user's normal profile so its font folder is used) to PDF,
   then to one PNG per page with pdftoppm (PyMuPDF when pdftoppm is missing).
3. Compares the page count with the spec (or the PPTX), flags blank pages, and writes montage.png.
Nothing is uploaded. Exit 1 on any failure.
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pack_pptx import find_font, installed_font_families  # noqa: E402

THEME_FONT = re.compile(r"^\+(mn|mj)-")
SOFFICE_CANDIDATES = ["soffice", "libreoffice", "/Applications/LibreOffice.app/Contents/MacOS/soffice"]


def fonts_used(pptx: Path) -> list[str]:
    """Typefaces named in the slides (theme references such as +mn-lt are skipped)."""
    names: set[str] = set()
    with zipfile.ZipFile(pptx) as archive:
        for member in archive.namelist():
            if re.fullmatch(r"ppt/slides/slide\d+\.xml", member):
                xml = archive.read(member).decode("utf-8", errors="replace")
                for tag, face in re.findall(r"<a:(latin|ea|cs)\b[^>]*\btypeface=\"([^\"]*)\"", xml):
                    if face and not THEME_FONT.match(face):
                        names.add(face)
    return sorted(names)


def slide_count(pptx: Path) -> int:
    with zipfile.ZipFile(pptx) as archive:
        return sum(1 for m in archive.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", m))


def find_soffice() -> str | None:
    for candidate in SOFFICE_CANDIDATES:
        found = shutil.which(candidate) or (candidate if Path(candidate).is_file() else None)
        if found:
            return found
    return None


def to_pdf(pptx: Path, work: Path) -> Path:
    soffice = find_soffice()
    if not soffice:
        raise RuntimeError("找不到 LibreOffice（soffice）；先安裝，或在 PowerPoint／Keynote 匯出 PDF 後用 --pdf 給它")
    try:
        done = subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", str(work), str(pptx)],
                              capture_output=True, text=True, timeout=600)
    except subprocess.TimeoutExpired:
        raise RuntimeError("LibreOffice 10 分鐘內沒轉完；先關掉開著的 LibreOffice 視窗再試")
    pdf = work / (pptx.stem + ".pdf")
    if done.returncode != 0 or not pdf.is_file():
        raise RuntimeError("LibreOffice 轉 PDF 失敗（開著 LibreOffice 視窗時會這樣）：" + (done.stderr or done.stdout)[-300:])
    return pdf


def pdf_to_pngs(pdf: Path, out_dir: Path, dpi: int) -> list[Path]:
    for old in out_dir.glob("page-*.png"):
        old.unlink()
    if shutil.which("pdftoppm"):
        subprocess.run(["pdftoppm", "-png", "-r", str(dpi), str(pdf), str(out_dir / "page")], check=True)
    else:
        try:
            import fitz  # PyMuPDF
        except ImportError:
            raise RuntimeError("需要 pdftoppm（poppler）或 PyMuPDF 才能把 PDF 轉成圖")
        with fitz.open(pdf) as document:
            for index, page in enumerate(document, 1):
                page.get_pixmap(dpi=dpi).save(str(out_dir / f"page-{index:02d}.png"))
    return sorted(out_dir.glob("page-*.png"), key=lambda p: int(re.findall(r"\d+", p.stem)[-1]))


def is_blank(png: Path) -> bool:
    from PIL import Image

    with Image.open(png) as image:
        low, high = image.convert("L").getextrema()
    return high - low < 8


def montage(pages: list[Path], target: Path, columns: int = 4, width: int = 480) -> Path:
    from PIL import Image, ImageDraw

    thumbs = []
    for page in pages:
        with Image.open(page) as image:
            image = image.convert("RGB")
            height = round(image.height * width / image.width)
            thumbs.append(image.resize((width, height)))
    gap = 16
    rows = (len(thumbs) + columns - 1) // columns
    cell_h = max(t.height for t in thumbs) + gap + 18
    sheet = Image.new("RGB", (columns * (width + gap) + gap, rows * cell_h + gap), "white")
    draw = ImageDraw.Draw(sheet)
    for index, thumb in enumerate(thumbs):
        x = gap + (index % columns) * (width + gap)
        y = gap + (index // columns) * cell_h
        sheet.paste(thumb, (x, y + 18))
        draw.text((x, y), f"{index + 1}", fill="black")
    sheet.save(target)
    return target


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pptx", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True, help="轉出的 page-N.png 與 montage.png 放這裡")
    ap.add_argument("--spec", type=Path, help="spec.yaml：頁數要和 slides 一致")
    ap.add_argument("--pdf", type=Path, help="已經匯出的 PDF（不用 LibreOffice 轉）")
    ap.add_argument("--dpi", type=int, default=72)
    ap.add_argument("--allow-missing-fonts", action="store_true",
                    help="字型沒裝也照轉（轉出的畫面字型會被換掉，不能當成品樣子）")
    a = ap.parse_args(argv)

    if not a.pptx.is_file():
        print(f"FAIL：找不到 {a.pptx}")
        return 1
    fonts = fonts_used(a.pptx)
    families = installed_font_families() if fonts else []
    missing = [name for name in fonts if not find_font(name, families)]
    print(f"fonts_used={', '.join(fonts) or '（沒有指定，baked 圖片頁）'} missing={', '.join(missing) or '無'}")
    if missing and not a.allow_missing_fonts:
        print("FAIL：上面這些字型沒裝，轉檔程式會悄悄換字。先裝字型（LibreOffice 無頭模式只讀它自己的字型資料夾，"
              "見全域〈文件轉圖字型〉），或改 spec 的 plate_font_preferences 重新打包。")
        return 1

    expected = slide_count(a.pptx)
    if a.spec:
        import yaml

        expected_spec = len((yaml.safe_load(a.spec.read_text(encoding="utf-8")) or {}).get("slides") or [])
        if expected_spec != expected:
            print(f"FAIL：PPTX 有 {expected} 頁，spec 有 {expected_spec} 頁")
            return 1

    a.out_dir.mkdir(parents=True, exist_ok=True)
    try:
        if a.pdf:
            pdf = a.pdf
        else:
            work = Path(tempfile.mkdtemp(prefix="render_check_"))
            pdf = to_pdf(a.pptx, work)
            shutil.copyfile(pdf, a.out_dir / "deck.pdf")
        pages = pdf_to_pngs(pdf, a.out_dir, a.dpi)
    except (RuntimeError, subprocess.CalledProcessError, OSError) as error:
        print(f"FAIL：{error}")
        return 1
    problems = []
    if len(pages) != expected:
        problems.append(f"轉出 {len(pages)} 頁，PPTX 有 {expected} 頁")
    blank = [p.name for p in pages if is_blank(p)]
    if blank:
        problems.append("空白頁：" + "、".join(blank))
    if pages:
        sheet = montage(pages, a.out_dir / "montage.png")
        print(f"montage={sheet.resolve()}")
    for problem in problems:
        print(f"FAIL：{problem}")
    if problems:
        return 1
    print(f"PASS：{len(pages)} 頁都轉出來了；打開 montage.png 逐頁看文字、裁切與字型，plate 再看文字有沒有溢出框")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_RENDER_CHECK_PY_AB5E4B3FDA

# soil-image-deck/scripts/validate_spec.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/validate_spec.py")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/validate_spec.py" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_VALIDATE_SPEC_PY_95CCEC28C1'
#!/usr/bin/env python3
"""Validate a SOIL image-deck spec.yaml before any image is generated.

Source: mathruffian-dot/soil-image-deck scripts/validate_spec.py (commit b139032, MIT License,
Copyright (c) 2026 三師爸 Sense Bar; full text in the skill folder's LICENSE).
Local changes (2026-11-28; no longer byte-identical, merge upstream updates by hand):
- deck modes must be known values; style_lock golden_sample needs design_system.style_reference;
- output file names must be unique (pack_pptx.py and verify_images.py match pages by them);
- no layout may repeat more than rhythm_policy.max_same_layout_in_row times in a row (default 2);
- output_mode plate needs a non-empty overlay_blocks list on every slide
  (pack_pptx.py --mode plate --check-only checks the blocks themselves).
"""
import argparse
from pathlib import Path
import sys

try:
    import yaml
except ImportError:
    raise SystemExit("PyYAML is required: run this with python-tools-python, or pip install PyYAML")


ALLOWED_PHASES = {"hook", "attention", "action"}
ALLOWED_LAYOUTS = {
    "cover_hero", "question_focus", "misconception_dual", "comparison_split",
    "process_timeline", "classification_grid", "case_scene_analysis",
    "relationship_map", "data_focus", "summary_three", "action_next_step",
    "section_divider",
}
DECK_ENUMS = {
    "output_mode": {"baked", "plate"},
    "planning_mode": {"quick", "yaml_spec"},
    "generation_strategy": {"sequential", "subagents"},
    "style_lock": {"none", "golden_sample"},
}


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--spec", required=True)
    args = parser.parse_args(argv)
    path = Path(args.spec)
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    errors = []

    required_root = ("schema_version", "deck", "canvas", "soil_flow", "design_system", "layout_router", "slides", "validation")
    for key in required_root:
        if not isinstance(data, dict) or key not in data:
            errors.append(f"root: missing {key}")

    slides = data.get("slides", []) if isinstance(data, dict) else []
    pages = []
    for index, slide in enumerate(slides, 1):
        where = f"slides[{index}]"
        for key in ("page", "soil_phase", "role", "learning_task", "core_point", "semantic_structure", "layout", "visible_text", "speaker_only", "visual", "output"):
            if not isinstance(slide, dict) or key not in slide:
                errors.append(f"{where}: missing {key}")
        if not isinstance(slide, dict):
            continue
        pages.append(slide.get("page"))
        if slide.get("soil_phase") not in ALLOWED_PHASES:
            errors.append(f"{where}: invalid soil_phase")
        layout_id = (slide.get("layout") or {}).get("id") if isinstance(slide.get("layout"), dict) else None
        if layout_id and layout_id not in ALLOWED_LAYOUTS:
            errors.append(f"{where}: unsupported layout id {layout_id}")

    if not slides:
        errors.append("root: slides must be a non-empty list")
    if len(pages) != len(set(pages)):
        errors.append("slides: duplicate page numbers")
    if pages and pages != list(range(1, len(pages) + 1)):
        errors.append("slides: page numbers must be sequential from 1")

    expected = (data.get("deck") or {}).get("slide_count") if isinstance(data, dict) else None
    if expected is not None and expected != len(slides):
        errors.append(f"deck.slide_count={expected}, but slides has {len(slides)} entries")

    font_feel = (((data.get("design_system") or {}).get("typography") or {}).get("font_feel", ""))
    if not any(token in str(font_feel).lower() for token in ("圓", "round")):
        errors.append("design_system.typography.font_feel must require rounded typography")

    phases = {slide.get("soil_phase") for slide in slides if isinstance(slide, dict)}
    if slides and phases != ALLOWED_PHASES:
        errors.append("slides must include hook, attention, and action phases")

    deck = (data.get("deck") or {}) if isinstance(data, dict) else {}
    for key, allowed in DECK_ENUMS.items():
        if key in deck and deck[key] not in allowed:
            errors.append(f"deck.{key} must be one of {', '.join(sorted(allowed))}")
    design = (data.get("design_system") or {}) if isinstance(data, dict) else {}
    if deck.get("style_lock", "golden_sample") == "golden_sample" and not str(design.get("style_reference") or "").strip():
        errors.append("style_lock golden_sample needs design_system.style_reference (the approved sample's path)")

    names = [Path(str(slide.get("output"))).name for slide in slides if isinstance(slide, dict) and slide.get("output")]
    if len(names) != len(set(names)):
        errors.append("slides: output file names must be unique")

    rhythm = (data.get("rhythm_policy") or {}) if isinstance(data, dict) else {}
    limit = rhythm.get("max_same_layout_in_row", 2)
    if not isinstance(limit, int) or limit < 1:
        errors.append("rhythm_policy.max_same_layout_in_row must be a positive integer")
        limit = 2
    run, previous = 0, None
    for slide in slides:
        layout = slide.get("layout") if isinstance(slide, dict) else None
        layout_id = layout.get("id") if isinstance(layout, dict) else None
        run = run + 1 if layout_id is not None and layout_id == previous else 1
        previous = layout_id
        if run > limit:
            errors.append(f"page {slide.get('page')}: layout {layout_id} repeats more than {limit} times in a row")

    if deck.get("output_mode") == "plate":
        for slide in slides:
            if isinstance(slide, dict) and (not isinstance(slide.get("overlay_blocks"), list) or not slide["overlay_blocks"]):
                errors.append(f"page {slide.get('page')}: plate mode needs a non-empty overlay_blocks list")

    if errors:
        print("INVALID")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"VALID: {path} ({len(slides)} SOIL slides)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_VALIDATE_SPEC_PY_95CCEC28C1

# soil-image-deck/scripts/verify_images.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/verify_images.py")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/verify_images.py" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_VERIFY_IMAGES_PY_D0F52176BC'
#!/usr/bin/env python3
"""Check the generated slide images against spec.yaml before packaging.

Source: mathruffian-dot/soil-image-deck scripts/verify_images.py (commit b139032, MIT License,
Copyright (c) 2026 三師爸 Sense Bar; full text in the skill folder's LICENSE).
Local changes (2026-11-28; no longer byte-identical, merge upstream updates by hand):
- also reports image files in the folder that the spec does not list (for example page_02_bad.png
  left over from a regeneration) and fails, so the folder holds exactly the planned pages;
- reports every missing page at once; duplicate output names fail.
"""
import argparse
from pathlib import Path
import sys

try:
    import yaml
    from PIL import Image
except ImportError:
    raise SystemExit("PyYAML and Pillow are required: run this with python-tools-python, or pip install PyYAML Pillow")

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--spec", required=True)
    parser.add_argument("--images-dir", required=True)
    parser.add_argument("--ratio-tolerance", type=float, default=0.01)
    args = parser.parse_args(argv)
    spec = yaml.safe_load(Path(args.spec).read_text(encoding="utf-8"))
    folder = Path(args.images_dir)
    errors = []
    if not folder.is_dir():
        print(f"INVALID\n- images folder not found: {folder}")
        return 1

    expected_names = []
    for slide in spec.get("slides", []):
        expected = Path(slide["output"]).name
        expected_names.append(expected)
        path = folder / expected
        if not path.exists():
            errors.append(f"missing {expected}")
            continue
        with Image.open(path) as image:
            ratio = image.width / image.height
            if abs(ratio - 16 / 9) > args.ratio_tolerance:
                errors.append(f"{expected}: ratio {ratio:.4f} is not 16:9")
            print(f"{expected}: {image.width}x{image.height} ratio={ratio:.4f}")

    if len(expected_names) != len(set(expected_names)):
        errors.append("spec lists the same output file name more than once")
    extra = sorted(p.name for p in folder.iterdir()
                   if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES and p.name not in expected_names)
    for name in extra:
        errors.append(f"extra {name}: not in the spec; move rejected versions to a rejected/ folder")

    if errors:
        print("INVALID")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"VALID: exactly the {len(expected_names)} planned images exist and match the target ratio")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_VERIFY_IMAGES_PY_D0F52176BC

# soil-image-deck/tests/test_scripts.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/tests/test_scripts.py")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/tests/test_scripts.py" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_TESTS_TEST_SCRIPTS_PY_77D9A7B274'
"""Tests for the soil-image-deck scripts. Run with the shared runtime (it has python-pptx):

    python-tools-python -m unittest discover -s tests

Under a Python without python-pptx the packing and render tests are skipped, the rest still run.
"""
import contextlib
import copy
import importlib.util
import io
import os
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

import yaml
from PIL import Image

SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


VALIDATE = load("validate_spec")
VERIFY = load("verify_images")
try:
    import pptx  # noqa: F401
    PACK = load("pack_pptx")
    RENDER = load("render_check")
except ImportError:
    PACK = RENDER = None

FAMILIES = [["Yuanti TC", "圓體-繁", "圆体-繁"], ["Helvetica"]]


def quiet(function, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        result = function(*args, **kwargs)
    return result, out.getvalue()


class DeckCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.images = self.root / "slides" / "images"
        self.images.mkdir(parents=True)
        self.spec = yaml.safe_load((SKILL / "assets" / "soil-spec-template.yaml").read_text(encoding="utf-8"))
        for page in (1, 2, 3):
            image = Image.new("RGB", (192, 108), (40 * page, 80, 120))
            image.paste((250, 250, 250), (20, 20, 120, 60))
            image.save(self.images / f"page_{page:02d}.png")

    def write_spec(self, spec=None):
        path = self.root / "spec.yaml"
        path.write_text(yaml.safe_dump(spec or self.spec, allow_unicode=True), encoding="utf-8")
        return path

    def _validate(self, spec):
        return VALIDATE.main(["--spec", str(self.write_spec(spec))])

    def plate_spec(self):
        spec = copy.deepcopy(self.spec)
        spec["deck"]["output_mode"] = "plate"
        for slide in spec["slides"]:
            slide["overlay_blocks"] = [
                {"type": "title", "text": slide["visible_text"]["title"], "x": 0.8, "y": 0.6, "w": 11.5, "h": 1.4},
                {"type": "body", "text": "一句說明", "x": 0.8, "y": 2.4, "w": 6, "h": 0.8},
            ]
        return spec


class ValidateSpecTests(DeckCase):
    def test_template_is_valid(self):
        code, _ = self._validate_quiet(self.spec)
        self.assertEqual(code, 0)

    def _validate_quiet(self, spec):
        return quiet(self._validate, spec)

    def test_three_same_layouts_in_a_row_fail(self):
        spec = copy.deepcopy(self.spec)
        for slide in spec["slides"]:
            slide["layout"] = {"id": "question_focus", "variant": "x"}
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("repeats more than 2", out)

    def test_plate_without_overlay_blocks_fails(self):
        spec = copy.deepcopy(self.spec)
        spec["deck"]["output_mode"] = "plate"
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("overlay_blocks", out)
        self.assertEqual(self._validate_quiet(self.plate_spec())[0], 0)

    def test_duplicate_output_and_missing_style_reference_fail(self):
        spec = copy.deepcopy(self.spec)
        spec["slides"][2]["output"] = spec["slides"][1]["output"]
        del spec["design_system"]["style_reference"]
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("unique", out)
        self.assertIn("style_reference", out)

    def test_unknown_mode_fails(self):
        spec = copy.deepcopy(self.spec)
        spec["deck"]["planning_mode"] = "fast"
        self.assertEqual(self._validate_quiet(spec)[0], 1)


class VerifyImagesTests(DeckCase):
    def run_verify(self):
        path = self.write_spec()
        return quiet(VERIFY.main, ["--spec", str(path), "--images-dir", str(self.images)])

    def test_clean_folder_passes(self):
        code, out = self.run_verify()
        self.assertEqual(code, 0, out)

    def test_leftover_and_missing_are_reported(self):
        Image.new("RGB", (192, 108)).save(self.images / "page_02_bad.png")
        (self.images / "page_03.png").unlink()
        code, out = self.run_verify()
        self.assertEqual(code, 1)
        self.assertIn("extra page_02_bad.png", out)
        self.assertIn("missing page_03.png", out)

    def test_record_sidecars_are_not_extra(self):
        (self.images / "page_01.png.ai.json").write_text("{}", encoding="utf-8")
        self.assertEqual(self.run_verify()[0], 0)


@unittest.skipUnless(PACK, "python-pptx not installed; run with python-tools-python")
class PackTests(DeckCase):
    def slides_of(self, path):
        from pptx import Presentation
        return list(Presentation(str(path)).slides)

    def test_baked_with_spec_ignores_leftovers_and_writes_notes(self):
        Image.new("RGB", (192, 108)).save(self.images / "page_02_bad.png")
        out = self.root / "deck.pptx"
        _, text = quiet(PACK.pack_baked, self.images, out, self.spec)
        slides = self.slides_of(out)
        self.assertEqual(len(slides), 3)
        self.assertIn("page_02_bad.png", text)
        self.assertEqual(slides[0].notes_slide.notes_text_frame.text, self.spec["slides"][0]["speaker_only"])

    def test_baked_without_spec_uses_strict_names_only(self):
        Image.new("RGB", (192, 108)).save(self.images / "page_02_v1.png")
        out = self.root / "deck.pptx"
        quiet(PACK.pack_baked, self.images, out, None)
        self.assertEqual(len(self.slides_of(out)), 3)

    def test_baked_without_spec_stops_on_gap(self):
        (self.images / "page_02.png").unlink()
        with self.assertRaises(SystemExit):
            quiet(PACK.pack_baked, self.images, self.root / "deck.pptx", None)

    def test_baked_missing_planned_page_stops(self):
        (self.images / "page_03.png").unlink()
        with self.assertRaises(SystemExit):
            quiet(PACK.pack_baked, self.images, self.root / "deck.pptx", self.spec)

    def test_font_resolution(self):
        self.assertEqual(PACK.resolve_rounded_font(["Yuanti TC"], FAMILIES), ("Yuanti TC", False))
        self.assertEqual(PACK.resolve_rounded_font(["jf open 粉圓 2.1"], FAMILIES), ("Yuanti TC", True))
        self.assertEqual(PACK.resolve_rounded_font(["圓體-繁"], FAMILIES), ("Yuanti TC", False))
        with self.assertRaises(SystemExit):
            PACK.resolve_rounded_font(["jf open 粉圓 2.1"], [["Helvetica"]])

    def test_plate_writes_east_asian_font(self):
        spec = self.plate_spec()
        spec["design_system"]["typography"]["plate_font_preferences"] = ["jf open 粉圓 2.1"]
        out = self.root / "plate.pptx"
        _, text = quiet(PACK.pack_plate, self.images, out, spec, families=FAMILIES)
        self.assertIn("改用本機有的最接近字型：Yuanti TC", text)
        with zipfile.ZipFile(out) as archive:
            xml = archive.read("ppt/slides/slide1.xml").decode("utf-8")
        self.assertIn('<a:ea typeface="Yuanti TC"', xml)
        self.assertIn('<a:latin typeface="Yuanti TC"', xml)
        self.assertEqual(RENDER.fonts_used(out), ["Yuanti TC"])

    def test_plate_check_only_and_missing_image(self):
        out = self.root / "plate.pptx"
        quiet(PACK.pack_plate, self.images, out, self.plate_spec(), check_only=True, families=FAMILIES)
        self.assertFalse(out.exists())
        (self.images / "page_02.png").unlink()
        with self.assertRaises(SystemExit):
            quiet(PACK.pack_plate, self.images, out, self.plate_spec(), families=FAMILIES)

    def test_overflow_and_bounds(self):
        long_text = {"type": "body", "text": "這是一段很長的說明文字" * 6, "x": 1, "y": 1, "w": 2, "h": 0.5}
        errors, warnings = PACK.check_block(long_text, "b", allow_overflow=False)
        self.assertTrue(errors)
        errors, warnings = PACK.check_block(long_text, "b", allow_overflow=True)
        self.assertEqual(errors, [])
        self.assertTrue(warnings)
        outside = {"type": "title", "text": "標題", "x": 12, "y": 1, "w": 3, "h": 1.4}
        self.assertTrue(PACK.check_block(outside, "b", False)[0])
        fits = {"type": "title", "text": "為什麼要學？", "x": 0.8, "y": 0.6, "w": 11.5, "h": 1.4}
        self.assertEqual(PACK.check_block(fits, "b", False), ([], []))

    def test_cli_rejects_legacy_schema(self):
        legacy = self.root / "legacy.yaml"
        legacy.write_text("pages: []\nstyle: {}\n", encoding="utf-8")
        with self.assertRaises(SystemExit):
            quiet(PACK.main, ["--images-dir", str(self.images), "--mode", "plate", "--spec", str(legacy)])


@unittest.skipUnless(RENDER, "python-pptx not installed; run with python-tools-python")
class RenderTests(DeckCase):
    def test_montage_and_blank_detection(self):
        pages = sorted(self.images.glob("page_*.png"))
        sheet = RENDER.montage(pages, self.root / "montage.png")
        self.assertTrue(sheet.is_file())
        blank = self.root / "blank.png"
        Image.new("RGB", (100, 60), "white").save(blank)
        self.assertTrue(RENDER.is_blank(blank))
        self.assertFalse(RENDER.is_blank(pages[0]))

    @unittest.skipUnless(os.environ.get("RUN_RENDER_TEST") == "1", "set RUN_RENDER_TEST=1 to run LibreOffice")
    def test_full_render(self):
        out = self.root / "deck.pptx"
        quiet(PACK.pack_baked, self.images, out, self.spec)
        code, text = quiet(RENDER.main, ["--pptx", str(out), "--out-dir", str(self.root / "render"),
                                         "--spec", str(self.write_spec())])
        self.assertEqual(code, 0, text)
        self.assertTrue((self.root / "render" / "montage.png").is_file())


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_SOIL_IMAGE_DECK_TESTS_TEST_SCRIPTS_PY_77D9A7B274

test -f "{{SYNC_ROOT}}/skills/soil-image-deck/SKILL.md" && echo "soil-image-deck installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
