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

## 2026-12-21 深度核對後的改動

- `pack_pptx.py`：WebP 另存 PNG 再放進簡報；plate 檢查顏色寫法與 palette 名稱，用到內建深色預設時警告；
  `title_font`、`body_font` 與框裡的 `font` 要和本機字族名稱完全相同。
- `render_check.py`：字型名稱只認完全相同的字族；轉完讀 PDF 內嵌字型，被換字就判失敗；結果另存 `render_check.txt`。
- `verify_images.py`：`style_lock: golden_sample` 時，第 2 頁起每張圖的 AI 紀錄都要附目前的樣張（比對雜湊）。
- `validate_spec.py`：接受 `visual_intent`；`source_refs` 要對到根層 `sources`；共用 11 個 `semantic_structure` 以外的值印警告。
  範本第 3 頁的 `semantic_structure` 與 `layout_router` 由 `action` 改成共用詞 `decision`。
- `SKILL.md`：接手 `soil-general-deck`／`soil-html-deck` 規格時教學欄位照搬；要成品時做到轉圖複查才算完成；
  中文字多或要逐字正確的頁選 plate 的判斷（另參考同作者 `opencode-presentation-skills` 的 soil-image-deck 變體，自己改寫）。

- 獨立審查後（同日）：`pack_pptx.py` 的字型偏好只認完全相同或「spec 名稱是字族名稱開頭」並算替換、核對字型涵蓋框裡的字、
  數值欄位與 align／anchor／bold 的寫法、字數估算改成字型行高與照單字換行、`--mode` 要和 spec 一致、暫存不放圖片資料夾、
  舊 PPTX 移到 `_prev/`、Windows 字型名稱整理；`render_check.py` 核對不了時回 `UNVERIFIED`（結束代碼 3）、PDF 多出未指定
  字型時 WARN、崩潰也寫紀錄、上一次輸出移到 `_prev/`；`verify_images.py` 擋過期的 AI 紀錄；`validate_spec.py` 擋沒有 `id`
  的版型、空白必填欄位、格式錯的 spec。
- 第二次獨立審查後（同日）：形狀框不套用 `font`、數值欄位的 null 當成沒寫並寫回預設值、`--output` 要是一般 `.pptx`、
  baked 遇到 `overlay_blocks` 就停、`validate_spec.py` 要求 `output_mode` 與 `soil_image_deck_v2`、`render_check.py`
  用 `--allow-missing-fonts` 時判 `UNVERIFIED` 並把判決放在最後一行、紀錄檔名不符與雜湊不符分開報、CMYK 圖可裁切、
  fc-list 列不出字型時改讀字型檔、先存檔再清暫存。
- 最終審查後（同日）：選填欄位空字串當成沒寫；缺字檢查略過格式字元並附 U+XXXX；字族名稱換寫時印出；多頁與樣張同圖報重複；
  `validate_spec.py` 擋空 `deck`、baked 帶 `overlay_blocks`、非對照表的 `palette`。沒有 fontconfig 時，`render_check.py`
  用 fontTools 讀字型檔核對 PDF 字型（可變字型每個具名樣式的 PostScript 名稱都收進來）；fontconfig 與 fontTools 都沒有、
  或指定的字型在字型檔裡找不到時判 `UNVERIFIED`。有 fontconfig 時也併入字型檔讀到的具名樣式名稱（fontconfig 把可變字型的
  預設字重記成 nameID 6，例如 OpenSans-Regular，LibreOffice 嵌的是 OpenSansRoman-Regular）。讀字型檔時照 fontconfig 只收
  Windows、Mac Roman 與 Unicode 平台的家族名；fvar 壞掉只略過具名樣式；缺 nameID 6 時照 fontconfig 的寫法補。
  `requirements.txt` 加上 fonttools。尚未做：Windows 實機的字族名稱、Windows 以捷徑安裝的字型、字重比對。
- 另參考同作者 `mathruffian-dot/codex-presentation-skills` 的 `image-poster-deck` 與 `image-editable-deck`（MIT），只取想法、
  自己改寫：baked 每頁畫進圖的字最多 20 字（`validate_spec.py` 擋）、中文畫錯不反覆重生、plate 底圖不畫假圖表、
  成段文字與小字標籤不交給生圖。

## 刻意不跟

- 上游 plate 舊格式的局部擺圖（每頁 `img_x`、`img_y`、`img_w`、`img_h`、`no_crop`）：本技能的 plate 底圖一律滿版，
  要局部配圖的頁改用 `soil-general-deck`。上游這段讀的是 `pages`／`style`／`blocks` 舊欄位，和它自己的 v2 範本對不上。
- `opencode-presentation-skills` 變體的三處：plate 沒有粗圓字時可改用「穩重」的非圓字（本技能照主 repo 與
  `soil-deck-skills`：沒有粗圓字就停）；生圖改走 OpenCode 的 `draw` 技能（本技能照 `image-generator`）；
  繁中教學簡報一律預設 plate（本技能不改範本預設，改成依每頁的字量判斷，見 `SKILL.md`〈兩種輸出〉）。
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
| `output_mode` | `baked`、`plate` | 一定要寫，依需求選（見〈兩種輸出〉）；`validate_spec.py` 沒看到就擋 |
| `planning_mode` | `quick`、`yaml_spec` | `yaml_spec` |
| `generation_strategy` | `sequential`、`subagents` | `sequential`；使用者明確要求平行、環境也允許才用 `subagents` |
| `style_lock` | `none`、`golden_sample` | `golden_sample` |

`quick` 是本機補上的定義（上游只列名稱）：使用者已經給了逐頁內容，或只是 5 頁以內的試做時，引擎 1–4 不另寫書面規劃，
直接把頁面填進 `spec.yaml`；spec 仍要過 `validate_spec.py`，仍要做黃金樣張。內容還沒想清楚時不用 `quick`。

## 生圖路線（照 `image-generator`）

- 每一頁的圖都經 `image-generator`：Codex 用原生生圖；Claude 沒有內建生圖工具，用 `codex_image.py`，這就是 Claude
  的正式路線，照用不必另外問；AntiGravity 用原生生圖。不寫 API 程式，也不要求 API key。
- 不拿 Pillow、CSS、SVG、程式畫的形狀、通用漸層底、假截圖或佔位圖充當投影片的圖。
- 換到下一個引擎（Gemini、本機 Qwen）之前一律先問使用者，見〈中途換引擎與授權〉。
- 收下的圖存進專案的 `slides/images/`，檔名就是 spec 那頁的 `output`。退件的舊版連同紀錄移到 `slides/rejected/`，
  不留在 images 資料夾（`verify_images.py` 會擋）。
- 每張圖都寫 AI 圖紀錄（格式見 `image-generator/references/ai-image-record.md`）：Claude 加 `--record`；原生工具生完用
  `ai_image_record.py write` 補寫，並用 `--ref` 記下樣張。

## 黃金樣張要真的送進引擎

1. 先生一張有代表性的內容頁（不是封面）當樣張，檢查教學清楚度、主體數量、閱讀動線、版型、文字、粗圓字、
   safe area 與風格，通過後把路徑寫進 `design_system.style_reference`。使用者說要先看樣張時，停下給他看，同意再往下。
2. 後面每一頁都把樣張「當成圖」帶進生圖，不能只在 YAML 寫路徑。各路線帶法與提示詞寫法見
   `image-generator/references/series-consistency.md`（Codex、AntiGravity 原生附圖尚未實測，第一次先試一頁比對）。
   Claude 的指令：

   ```bash
   G="{{SYNC_ROOT}}/skills/image-generator/scripts"
   python3 "$G/codex_image.py" --prompt prompts/page_03.txt --ref slides/images/page_02.png \
     --shape landscape --size 1920x1080 --out slides/images/page_03.png --record
   ```

3. 本機 Qwen 不能帶參考圖；換過去前問使用者時要先講風格可能漂移。
4. `verify_images.py` 會核對除了樣張本身以外每一頁（封面也算）的 AI 紀錄：紀錄要是這張圖現在的版本（檔名與雜湊對得上，
   圖重生過卻沒重寫紀錄會報 stale），`references` 裡要有「目前這張」樣張；樣張重生過，之前用舊樣張畫的頁要重畫。
   只有使用者同意改用不能帶參考圖的引擎時，才加 `--allow-missing-style-ref` 放行，回報要寫明。
   `validate_spec.py` 在生圖前就要 `style_reference`：先填好樣張要存的路徑（範本是 `slides/images/page_02.png`），
   樣張生好後檔名要一致。
5. 簡報要剛好 16:9：引擎的橫圖多半不是 16:9，`--size 1920x1080` 會置中裁掉邊緣，重要內容要在 safe area 內。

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
- plate 另外指定的 `title_font`、`body_font` 與框裡的 `font`，要和本機字族名稱完全相同（`Yuanti TC` 或 `圓體-繁` 可以，
  `Yuanti` 不行：轉檔程式與 PowerPoint 照名稱找字，差一點就換成尖角字）；`--check-only` 會擋，並提示本機有的名稱。
- `plate_font_preferences` 先找名稱完全相同的字族；找不到時只接受「spec 寫的名稱是本機字族名稱的開頭」
  （`jf open 粉圓` → `jf open 粉圓 2.1`），而且當成替換印出 `[font] … 改用 …`；`PingFang TC Rounded` 不會落到 `PingFang TC`。
- `--check-only` 也核對字型涵蓋框裡每個字（讀字型的字表）；缺字時 PowerPoint 會拿別的字補，常是尖角黑體，所以擋下。
  字表讀不到會印 `[warn]`，那就靠轉圖複查。
- `render_check.py` 轉完會讀 PDF 內嵌的字型，PPTX 指定的字沒出現在 PDF 就判失敗（代表轉檔時被換字）；PDF 另外多了
  PPTX 沒指定的字型時印 `WARN`（多半是缺字被補），要看 montage 那幾個字。字型名稱查不到、核對不了時最後一行是
  `UNVERIFIED`、結束代碼 3，不算通過。沒有 fontconfig 時改用 fontTools 讀字型檔核對（可變字型的每個具名樣式都算；
  有 fontconfig 時也會併入這些名稱，因為 fontconfig 把預設字重記成另一個名字）；
  兩個都沒有、或指定的字型在字型檔裡找不到時判 `UNVERIFIED`，補裝 fontconfig 或 fontTools 後重跑；讀不到 PDF 字型時補裝 poppler。加了 `--allow-missing-fonts`
  照轉時，只要有字型沒裝或被換掉，判決也是 `UNVERIFIED`。螢幕上第一行印 `report=` 紀錄位置，最後一行是判決
  （`PASS`／`FAIL`／`UNVERIFIED`），`render_check.txt` 的最後一行也是。LibreOffice
  轉出的粗體可能是合成粗體，總覽的字重會和 PowerPoint 略有差別，不算失敗。
- PPTX 不內嵌字型：plate 簡報要在別台電腦（特別是 Windows）打開時，對方也要有那套字，否則 PowerPoint 會換字；交付時寫明。

## SOIL 六引擎

1. **概念定位**：一個大概念、三個子概念、常見誤解、學生要帶走的一句話、最少的事實包，並分清楚哪些上投影片、哪些用講的。
2. **脈絡定位**：排成引起動機 → 維持注意 → 喚起行動；10 頁大約 2／6／2。
3. **頁面架構**：每頁只有一個角色、一個核心觀點、一個學習任務、一種語意關係、一個 `layout.id`、最少的可見文字和一段畫面描述。
4. **認知編修**：逐頁檢查降雜訊、區塊化、增資訊、結構化、順脈絡、步驟化。
5. **風格建構**：從 `assets/soil-spec-template.yaml` 建 `spec.yaml`，寫定色票、固定外框、粗圓字、版型路由、safe area、圖像規則與驗收規則。
6. **製作**：照下一節的流程。

使用者交來的 SOIL YAML 已驗證、而且概念、流程、頁面角色與視覺系統都寫清楚時，才可以略過引擎 1–5。

### 接手 `soil-general-deck`、`soil-html-deck` 的規格

- 拿到 `<slug>.soil.yaml`（`soil_core_v1`）或 HTML 簡報規格時，教學欄位照搬：`learning_task`、`core_point`、
  `visible_text`、`speaker_only`、`source_refs` 與根層 `sources` 不改寫；只補本技能的欄位（`deck` 的四個設定軸、
  `canvas`、`design_system`、每頁 `output`、plate 的 `overlay_blocks`）。`visual_intent` 可以代替 `visual`。
- 發現教學上的問題要改字或改學習任務時，先回報，改核心那份，再同步進 `spec.yaml`，兩份不各改各的。
- `semantic_structure` 用三種 SOIL 簡報共用的 11 個值（清單在 `soil-general-deck/references/soil-deck-core.md`）；
  `validate_spec.py` 遇到舊詞（例如 `action`）會印 `WARN`，之後要轉 HTML 前先換掉。

## 製作流程與指令

先設兩個變數（`{{SYNC_ROOT}}` 換成本機的同步根目錄）。`python-tools-python` 是三個 Agent 共用、已裝 PyYAML、Pillow、
python-pptx 的 Python；沒有它時改用裝了這三個套件的 `python3`。Windows PowerShell 寫成
`$S = "<同步根目錄>\skills\soil-image-deck\scripts"`，再用 `py -3 "$S\validate_spec.py" --spec spec.yaml`。

```bash
S="{{SYNC_ROOT}}/skills/soil-image-deck/scripts"
G="{{SYNC_ROOT}}/skills/image-generator/scripts"
python-tools-python "$S/validate_spec.py" --spec spec.yaml                                   # 1. 生圖前
python-tools-python "$S/verify_images.py" --spec spec.yaml --images-dir slides/images         # 5. 缺檔、多餘檔、16:9、樣張
python3 "$G/ai_image_record.py" check slides/images                                          # 6. 收費課程加 --commercial
python-tools-python "$S/pack_pptx.py" --mode baked --spec spec.yaml --images-dir slides/images --output slides/deck.pptx
python-tools-python "$S/pack_pptx.py" --mode plate --spec spec.yaml --images-dir slides/images --check-only   # plate 先檢查
python-tools-python "$S/render_check.py" --pptx slides/deck.pptx --out-dir slides/render --spec spec.yaml      # 8. 轉圖複查
```

1. `validate_spec.py` 要 `VALID` 才開始生圖。YAML 語法寫壞時，訊息會寫停在第幾行；先看那行，再往上找沒關的引號或括號。少一個引號而吃掉下一行、顏色沒加引號變成註解、同一頁同一個欄位寫兩次、雙引號裡的 `\theta` 這類公式，也會擋。印出 `WARN` 時仍是 `VALID`，但那一行 YAML 讀到的可能和寫的不同（`#` 後面被丟掉、`3.10` 變 3.1、`NO` 變 False…）：逐條看過，不是故意的就加引號，再重跑。
2. 生黃金樣張並驗收，路徑寫回 spec。
3. 逐頁生圖：帶樣張、寫紀錄。平行生成先讀 `references/subagent-batching.md`，每個 worker 拿同一份 spec 與樣張。
4. 逐張看原圖；只重生沒過的頁，舊版移到 `slides/rejected/`。檢查項目見 `references/validation.md`。整份的總覽是第 8 步
   `render_check.py` 拼的 `montage.png`，在那裡看出風格不一致的頁，一樣只重生那幾頁再重新打包。
5. `verify_images.py` 要 `VALID`：每頁的圖都在、資料夾裡沒有 spec 沒列的圖、比例是 16:9，除了樣張本身每一頁都附了樣張。
6. `ai_image_record.py check` 要 `PASS`；最後一行的各引擎張數照抄進回報。
7. 打包（見下一節）。
8. `render_check.py` 要 `PASS`（結果另存在 `slides/render/render_check.txt`；上一次的總覽與紀錄移到 `slides/render/_prev/`），
   再打開 `slides/render/montage.png` 逐頁看。
9. 回報 PPTX、模式、圖資料夾、spec、AI 紀錄摘要、plate 實際用的字型、`montage.png` 與 `render_check.txt`，全部寫絕對路徑。

使用者要的是成品時，做到第 9 步才算完成，不停在提示詞或大綱。中途只在使用者要求逐步確認，或要換引擎（見〈中途換引擎與授權〉）時停下問。

## 打包：三個 Agent 都用本機 `pack_pptx.py`

- 不用 Codex 的 Presentations 外掛：它預設把簡報放到雲端並回傳連結，投影片圖會上傳。三個 Agent 一律在本機打包，成品留在專案。
- baked 一律給 `--spec`：只打包 spec 列出的頁，缺圖就停，資料夾裡多出來的圖列為「略過」；有 `speaker_only` 就寫進備忘稿。
  不給 `--spec` 時只收嚴格命名的 `page_NN.png`，頁碼要從 1 連續，也不會有備忘稿。
- plate：每頁的 `overlay_blocks` 寫法見 `references/plate-overlay.md`。先跑 `--check-only`：字型與缺字、底圖、顏色、
  數值欄位、文字框有沒有超出投影片、估算字數放不放得下。字數是估算，轉圖複查為準；轉圖目視確認沒溢出後才可以加 `--allow-overflow`。
- `--mode` 要和 spec 的 `deck.output_mode` 一樣，不一樣就停（plate 的 spec 用 baked 打包會做出沒字的簡報）；baked 打包時
  只要有一頁寫了 `overlay_blocks` 也停。`--output` 要是 `.pptx`，已存在時要是一般檔案，不是就停、什麼都不搬。
- 打包時的裁切與轉檔暫存放在輸出檔旁邊、用完就清，圖片資料夾不會多東西；同名 PPTX 已存在時，舊檔先移到同資料夾的
  `_prev/`（檔名加時間戳），會印出位置。
- 轉圖複查用 `render_check.py`：先列出 PPTX 用到的字型、沒裝就停（LibreOffice 無頭模式只讀它自己的字型資料夾，
  見全域〈文件轉圖字型〉），再用 LibreOffice 轉 PDF、轉成每頁 PNG，核對頁數、空白頁與 PDF 內嵌的字型，拼出 `montage.png`。
  LibreOffice 用自己的設定檔（`$AGENT_DATA_HOME/render-check/lo-profile`，字型資料夾連到平常那個），不碰平常的設定檔，
  所以已經開著的 LibreOffice 不會被牽動；同時跑第二份時改用暫存資料夾裡的一次性設定檔（Windows 沒有這種檔案鎖，
  每次都用一次性設定檔）。做不出連結時（Windows 沒有建立
  連結的權限）退回平常的設定檔，這時要先關掉 LibreOffice 視窗。

## 兩種輸出

- `baked`：短文字直接畫在圖裡。適合示範、社群分享、開場與視覺敘事。
- `plate`：生無字底圖、留好文字區，打包時疊上可編輯文字。適合要長期使用、會再修改、有公式或精確數據的教材。

使用者沒指定時看每頁的字：中文超過一句短標題、或每個字都要對（定義、步驟、題目）的頁，選 plate。生圖引擎常把中文畫錯、
多畫或少畫字，baked 只放短句，而且每張都要逐字核對。公式、精確幾何、圖表、表格、數據與引用出處要正確時，
用 plate 疊原生文字或另做可編輯頁，不交給生圖畫。

- baked 每頁要畫進圖裡的字（`visible_text`）最多 20 個中文字（英數算半個、標點不算），`validate_spec.py` 會擋；
  多的放進 `speaker_only`，或改用 plate。成段文字、表格、長公式與小字標籤都不交給生圖。
- 中文字畫錯時，只針對那個問題重生一次；還是錯就縮短字，或把這份改成 plate，不要一直重生同一張。
- plate 的底圖只管氣氛、情境與視覺比喻：提示詞要排除假圖表、假公式與要讀數字的圖，數字與圖表標籤放進可編輯的框。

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
  改名後要用 `ai_image_record.py write` 重寫紀錄（紀錄裡記的是舊檔名，`verify_images.py` 會報「the record names …」）。
- 只在 YAML 寫 `style_reference`、生圖時沒附樣張：每頁只收到文字描述，風格會漂移。
- Claude 路線沒加 `--size`：Codex 多半回 1672×941（`verify_images.py` 會過，但不是精確的 16:9），有時回 3:2，會判不是 16:9。
- 用 Homebrew 的 `python3` 跑打包：它沒有 python-pptx，改用 `python-tools-python`。
- 在 zsh 照抄 Windows 寫法 `.\scripts\x.py`：反斜線會被吃掉，找不到檔。
- plate 的顏色名稱打錯（例如 `txet`）或寫成三碼 `#FFF`：`--check-only` 會擋（以前會悄悄變成白字或打包到一半中斷）。
  `card`、`muted` 沒寫進 palette 時用的是內建深色主題的值，淺色底會看不清楚，檢查會印 `[warn]`，照提示補上。
- 樣張驗收後又重生：舊樣張畫的頁 `verify_images.py` 會報「older version」，要用新樣張重畫，不是改紀錄。

## 停止條件

- `validate_spec.py` 沒過不生圖；`verify_images.py` 或 AI 圖紀錄檢查沒過不打包；`render_check.py` 沒過不交付
  （`UNVERIFIED`／結束代碼 3 也不算過：補工具重跑，補不了就在回報寫明字型沒核對到）。
- 使用者不同意換引擎：停下回報已完成與待補頁。
- plate 找不到任何粗圓字型：停下回報缺字型。

## 驗收

- 每頁一個學習任務與核心觀點，節奏照引起動機 → 維持注意 → 喚起行動（`references/validation.md`）。
- 除了樣張本身，每張圖的紀錄都帶著目前的樣張；收費課程的 `--commercial` 檢查通過。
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
fonttools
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
  decision: "action_next_step"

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
    semantic_structure: "decision"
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
- 底圖不畫假圖表、假公式或要讀數字的圖；圖表數字、標籤與成段說明都寫成這裡的框。

## 欄位

| 欄位 | 說明 |
| :-- | :-- |
| `type` | `title`、`subtitle`、`body`、`highlight`、`muted`、`badge`（圓角色塊加字）、`card`（只有色塊）、`bar`（細橫條）、`progress`（進度條） |
| `text` | 文字類必填；`\n` 換行 |
| `x`、`y`、`w`、`h` | 英吋，必填 |
| `size` | 字級（pt）；不填用下表預設 |
| `bold`、`color`、`align`、`anchor` | 粗體、顏色（色票名稱或 `#RRGGBB`）、水平對齊 `left／center／right`、垂直對齊 `top／middle／bottom` |
| `font` | 只有這個框要用別的字型時才填；平常用 spec 的字型。要和本機字族名稱完全相同 |
| `bg`、`border`、`border_width` | `badge`、`card` 的底色與框線 |
| `line_spacing` | 行距倍數，預設 1.2 |
| `current`、`total`、`track` | `progress` 用：0 ≤ current ≤ total；`track` 是底條顏色（預設 `card`），`color` 是已完成段（預設 `primary`） |

每一頁（和 `overlay_blocks` 同一層）也可以寫 `bg`：底圖後面墊的底色，預設 `bg`。

數值與選項的寫法（`--check-only` 會擋）：`x`、`y`、`w`、`h`、`size`、`line_spacing`、`border_width` 要是數字，寫成 `"30"`
這種數字字串也收（會轉成數字）；`border_width` 不能小於 0，`size`、`line_spacing` 要大於 0；`current`、`total` 要是整數；
`bold` 寫 `true` 或 `false`（不加引號）；`align` 只能 `left／center／right`，`anchor` 只能 `top／middle／bottom`；
`text` 要是文字，純數字請加引號（`"2026"`）；`type` 要是文字。寫成 `null` 的數值欄位當成沒寫，用預設值（行距 1.2、框線 1.5 pt、
進度 1／10）。`card`、`bar`、`progress` 沒有文字，寫了 `text` 或 `font` 會印 `[warn]` 並略過。

| 類型 | 預設字級 | 預設粗細 | 預設顏色 |
| :-- | --: | :-- | :-- |
| `title` | 72 | 粗 | `text` |
| `subtitle` | 34 | 粗 | `primary` |
| `highlight` | 26 | 粗 | `highlight` |
| `body` | 21 | 一般 | `text` |
| `badge` | 18 | 粗 | `bg` |
| `muted` | 14 | 一般 | `muted` |

顏色名稱來自 `design_system.palette`：`background`（也可寫 `bg`）、`primary`、`highlight`、`text`，另可加 `card`、`muted`。
顏色要寫 `#RRGGBB` 六碼或 palette 裡的名稱，其他寫法檢查不過。palette 沒寫 `card`、`muted` 時用的是內建的深色主題值
（`card` 深藍、`muted` 淺灰藍），淺色底會看不清楚，檢查會印 `[warn]`；用到就補進 palette。
字型取 `design_system.typography.plate_font_preferences` 第一個本機有裝的；也可以加 `title_font`、`body_font` 分開指定，
這兩個與框裡的 `font` 不做近似比對，名稱要和本機字族完全相同（`Yuanti TC`、`圓體-繁` 可以，`Yuanti` 不行），
而且字型要有框裡的每個字（例如 `Arial Rounded MT Bold` 沒有中文，放中文標題會被擋）。

## 範例

```yaml
deck:
  output_mode: "plate"
slides:
  - page: 2
    output: "slides/images/page_02.png"
    overlay_blocks:
      - {type: "title", text: "三層一起工作", x: 0.8, y: 0.5, w: 7.2, h: 1.8, color: "text"}
      - {type: "badge", text: "概念", x: 0.8, y: 2.5, w: 1.6, h: 0.6, bg: "primary"}
      - {type: "body", text: "先定學習任務，再決定畫面。", x: 0.8, y: 3.4, w: 6.0, h: 0.9}
```

## 檢查

```bash
python-tools-python "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/pack_pptx.py" --mode plate \
  --spec spec.yaml --images-dir slides/images --check-only
```

會檢查：字型（spec 指定的優先，沒有才換本機最接近的粗圓字，並印出用了哪一套；`title_font`、`body_font`、`font`
要完全相同）、字型有沒有框裡的字、每頁底圖在不在、`type` 與數值欄位、顏色寫法、框有沒有超出投影片，以及估算的行數放不放得進框高。

估算的算法：中文全形字 1 個字寬、英數約 0.68 個字寬，英文照單字換行、中文任兩字之間都能斷；每行高度是
字級 × `line_spacing` × 字型自己的行高（字型 hhea 的 ascent＋descent，至少 1.2，讀不到時用 1.25）。72 pt 的標題用
圓體-繁大約要 1.7 吋高。這是估算，轉圖複查為準；轉圖後確認沒有溢出，才可以在打包時加 `--allow-overflow`
放行估算超框的那幾個框。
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
本機改動（2026-12-21 深度核對與獨立審查，實測重現後修正）：
7. WebP 這類 PowerPoint 不收的格式另存 PNG 再放進簡報（原本剛好 16:9 的 WebP 會讓打包整個中斷）。
8. plate 檢查顏色：color、bg、border、track 要是 #RRGGBB 或 palette 裡的名稱；原本打錯字會悄悄變成白字。
   用到 spec 沒定義、改用內建深色主題預設的名稱（常見是 card、muted）時印出警告。
9. 字型名稱：title_font、body_font 與框的 font 要和本機字族名稱完全相同；plate_font_preferences 先找完全相同的，
   再只接受「spec 名稱是本機字族名稱的前段」（例如 jf open 粉圓 → jf open 粉圓 2.1），而且算替換、會印出來。
   原本雙向子字串比對，PingFang TC Rounded 會被當成已指定的 PingFang TC（尖角字）。
10. 指定的字型要涵蓋框裡每個字（讀字型的字表），缺字時 PowerPoint 會拿別的字補，常是尖角黑體。
11. 數值欄位：數字字串轉成數字寫回框；其他型別、範圍不對、bold 不是真假值、align／anchor 不在允許值都擋下
    （原本 --check-only 通過、正式打包才當掉，或打錯字悄悄靠上靠左）。
12. 字數估算：行高 = 字級 × 行距 × 字型行高（hhea 的 ascent＋descent，至少 1.2，讀不到用 1.25）；英數字寬 0.68
    並照單字換行。這是估算，轉圖複查為準。
13. --mode 和 spec 的 deck.output_mode 不同就停（原本 plate 的 spec 用 baked 打包會做出沒字的簡報）。
14. 裁切與轉檔的暫存放在 --output 旁邊、用完即清；不在使用者的圖片資料夾建 cropped/。
15. 輸出檔已存在時先移到同資料夾的 _prev/（檔名加時間戳）再寫新檔。
16. Windows 登錄檔的字型名稱去掉 (TrueType)／(OpenType)、拆開「A & B」、去掉字重字尾後才當字族名稱（只模擬測試）。
本機改動（2026-12-21 第二次獨立審查後）：
17. 只有文字類框套用 font；card、bar、progress 寫了 font 會在檢查時警告並略過（原本打包時 KeyError）。
18. 數值欄位寫 null 當成沒寫：把預設值寫回框，檢查估算與打包用同一個值（原本 null 打包當掉，line_spacing 變單倍）。
19. --output 要是 .pptx，已存在時要是一般檔案；不是就停、什麼都不搬（原本會把整個資料夾或圖檔搬進 _prev/）。
20. baked 打包遇到有 overlay_blocks 的頁就停（plate 的字會整個不見）。
21. type 不是文字、CMYK 圖要裁切、fc-list 列不出字型、可變字型的序號高位元、長英文字先換行再斷，都照實處理。
22. 先存檔再清暫存；暫存清不掉只警告。
本機改動（2026-12-21 最終審查後）：
23. 比對到的字族名稱和 spec 寫的不同時（例如 圓體-繁 → Yuanti TC、Hiragino Sans W8 → Hiragino Sans）印 [font] … 改用 …。
24. 選填的 font、size、align、anchor 寫空字串，比照 null 當成沒寫。
25. 缺字檢查略過 Unicode 格式字元（Cf，例如零寬空白），缺的字附 U+XXXX。
26. palette 不是對照表時當成沒寫，不當掉（validate_spec.py 會擋）。
27. 沒有 fc-list 時用 fontTools 讀字型檔，可變字型的每個具名樣式也收進字型清單：PostScript 名稱用 fvar 的
    postscriptNameID，沒有就用 nameID 25（或家族名，去掉空白與符號）加「-」加子家族名（去掉空白）。這是轉檔程式嵌進
    PDF 的名稱；fontconfig 對落在預設位置的那個樣式改列 nameID 6，所以 render_check.py 有 fc-list 時也會併入這些名稱。
28. 讀字型檔時只收 Windows 平台（platformID 3）的家族名，和 fontconfig 一致；沒有才用 Mac 平台的。名稱表缺 nameID 6 時，
    照 fontconfig 的寫法用家族名（去掉空白）加「-」加樣式名。fvar 壞掉時只略過具名樣式，這套字本身照收。
"""
from __future__ import annotations

import argparse
import datetime
import functools
import math
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from spec_yaml import read_spec  # noqa: E402

SLIDE_W_IN = 13.333
SLIDE_H_IN = 7.5
SUPPORTED_SCHEMAS = {"soil_image_deck_v2", "yaml_image_deck_v1"}
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}
STRICT_NAME = re.compile(r"^page_(\d{2,3})\.png$")
# python-pptx 放得進簡報的點陣格式（Pillow 的格式名）；其餘（例如 WebP）先另存 PNG。
PPTX_IMAGE_FORMATS = {"PNG", "JPEG", "GIF", "BMP", "TIFF"}
HEX_COLOR = re.compile(r"^#[0-9A-Fa-f]{6}$")
FONT_FILE_SUFFIXES = {".ttf", ".otf", ".ttc", ".otc"}
# LibreOffice 與 PowerPoint 的單倍行高約為字級的 1.2 倍（2026-12-21 用 LibreOffice 實轉量過四種字型都一樣）。
MIN_LINE_RATIO = 1.2
FALLBACK_LINE_RATIO = 1.25
NARROW_EM = 0.68
SPACE_EM = 0.3


def crop_to_ratio(src_path: str, target_w_in: float, target_h_in: float, cache_dir: Path) -> str:
    """依目標寬高比中央裁切，避免 python-pptx 強制拉伸變形；PowerPoint 不收的格式另存 PNG。

    新檔寫進 cache_dir（打包用的暫存資料夾），原圖與圖片資料夾都不動。
    """
    target_ratio = target_w_in / target_h_in
    with Image.open(src_path) as source:
        w, h = source.size
        current_ratio = w / h
        if abs(current_ratio - target_ratio) < 0.01:
            if source.format in PPTX_IMAGE_FORMATS:
                return src_path
            img = source.copy()
        elif current_ratio > target_ratio:
            new_w = int(h * target_ratio)
            left = (w - new_w) // 2
            img = source.crop((left, 0, left + new_w, h))
        else:
            new_h = int(w / target_ratio)
            top = (h - new_h) // 2
            img = source.crop((0, top, w, top + new_h))
    if img.mode not in ("1", "L", "LA", "P", "RGB", "RGBA", "I;16"):  # CMYK, YCbCr… cannot be written as PNG
        img = img.convert("RGBA" if "A" in img.mode else "RGB")
    out = Path(cache_dir) / f"{Path(src_path).stem}__{target_w_in:.2f}x{target_h_in:.2f}.png"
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


def font_dirs() -> list[Path]:
    system = platform.system()
    if system == "Darwin":
        dirs = MAC_FONT_DIRS
    elif system == "Windows":
        dirs = [os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts"),
                os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts")]
    else:
        dirs = ["/usr/share/fonts", "/usr/local/share/fonts", "~/.fonts", "~/.local/share/fonts"]
    return [Path(d).expanduser() for d in dirs]


def _face(families: list[str], ps: str = "", style: str = "", file: str = "", index: int = 0,
          source: str = "file", instance: bool = False) -> dict:
    """One installed face. source: "fc-list" or "file"; instance: a named style of a variable font read from the file."""
    return {"families": families, "ps": ps, "style": style, "file": file, "index": index,
            "source": source, "instance": instance}


def _faces_from_fc_list() -> list[dict] | None:
    """Every face fontconfig knows; None when fc-list is missing, fails or lists nothing (then font files are read)."""
    try:
        done = subprocess.run(
            ["fc-list", "--format=%{family}|%{style}|%{postscriptname}|%{index}|%{file}\n"],
            capture_output=True, text=True, check=False)
    except OSError:
        return None
    if done.returncode != 0:
        return None
    listing = done.stdout
    faces = []
    for line in listing.splitlines():
        parts = line.split("|", 4)
        if len(parts) < 5:
            continue
        families = [p.strip().replace("\\-", "-") for p in parts[0].split(",") if p.strip()]
        if families:
            # fontconfig puts a variable font's named-instance number in the high 16 bits; the face is the low part.
            index = int(parts[3]) & 0xFFFF if parts[3].strip().isdigit() else 0
            faces.append(_face(families, parts[2].strip(), parts[1].split(",")[0].strip(), parts[4].strip(), index,
                               source="fc-list"))
    return faces or None  # an fc-list that lists nothing (broken config) is treated like a missing one


def _ttc_count(path: Path) -> int:
    try:
        with open(path, "rb") as handle:
            head = handle.read(12)
    except OSError:
        return 0
    return int.from_bytes(head[8:12], "big") if head[:4] == b"ttcf" else 1


def _name_strings(table, ids: tuple) -> list[str]:
    """The font's names with these nameIDs, in that order, English first.

    Read like fontconfig: Windows-platform (platformID 3), Mac Roman (platformID 1, encoding 0) and Unicode-platform
    records. Other Mac encodings are left out: Apple LiGothic's Big5 record 蘋果儷中黑 is not a name fontconfig
    lists or LibreOffice finds, while Al Bayan's Mac Roman name is.
    """
    records = [r for r in table.names if r.nameID in ids
               and (r.platformID in (0, 3) or (r.platformID == 1 and r.platEncID == 0))]
    records.sort(key=lambda r: (ids.index(r.nameID), r.langID not in (0x409, 0), r.platformID != 3))
    found: list[str] = []
    for record in records:
        try:
            text = record.toUnicode().strip()
        except Exception:
            continue
        if text and text not in found:
            found.append(text)
    return found


def _faces_with_fonttools(path: Path) -> list[dict]:
    from fontTools.ttLib import TTFont

    faces = []
    for index in range(_ttc_count(path)):
        font = None
        try:
            font = TTFont(str(path), fontNumber=index, lazy=True)
            table = font["name"]
            families = _name_strings(table, (16, 1))
            styles = _name_strings(table, (17, 2))
            style = styles[0] if styles else ""
            ps = table.getDebugName(6) or ""
            if not ps and families:  # fontconfig's rule when the font has no PostScript name
                ps = "-".join(part for part in (re.sub(r"\s", "", families[0]), re.sub(r"\s", "", style)) if part)
            instances = _named_instances(font, table, families, ps)
        except Exception:
            continue
        finally:
            if font is not None:
                font.close()
        if families:
            faces.append(_face(families, ps, style, str(path), index))
            faces += [_face(families, instance_ps, instance_style, str(path), index, instance=True)
                      for instance_ps, instance_style in instances]
    return faces


def _named_instances(font, table, families: list, default_ps: str) -> list[tuple[str, str]]:
    """(PostScript name, style) of every named style of a variable font; [] for a static font or a broken fvar.

    The PostScript name is the instance's own postscriptNameID; without one, the usual construction (the
    variations prefix nameID 25, else the family name, without spaces or punctuation, else the part of nameID 6
    before "-"; then "-", then the style name without spaces). These are the names converters embed in a PDF.
    """
    try:
        if "fvar" not in font:
            return []
        instances = list(font["fvar"].instances)
    except Exception:
        return []
    prefix = re.sub(r"[^A-Za-z0-9]", "", table.getDebugName(25) or (families[0] if families else ""))
    prefix = prefix or default_ps.split("-")[0]
    found = []
    for instance in instances:
        try:
            style = table.getDebugName(instance.subfamilyNameID) or ""
            ps_id = getattr(instance, "postscriptNameID", 0xFFFF)
            ps = table.getDebugName(ps_id) if ps_id not in (None, 0xFFFF) else None
        except Exception:
            continue
        if not ps and prefix and style:
            ps = f"{prefix}-{re.sub(r'[^A-Za-z0-9]', '', style)}"
        if ps:
            found.append((ps, style))
    return found


def _faces_with_pillow(path: Path) -> list[dict]:
    from PIL import ImageFont

    faces = []
    for index in range(max(1, _ttc_count(path))):
        try:
            name, style = ImageFont.truetype(str(path), size=12, index=index).getname()
        except Exception:
            break
        if name:
            faces.append(_face([name], "", style or "", str(path), index))
    return faces


def _faces_from_files() -> list[dict]:
    """Without fc-list: read the fonts' name tables (fontTools; family names only through Pillow without it)."""
    try:
        import fontTools.ttLib  # noqa: F401
        reader = _faces_with_fonttools
    except ImportError:
        reader = _faces_with_pillow
    faces = []
    for base in font_dirs():
        if not base.is_dir():
            continue
        pattern = "com_apple_MobileAsset_Font*/*/AssetData/*" if base.name == "AssetsV2" else "**/*"
        for path in base.glob(pattern):
            if path.suffix.lower() in FONT_FILE_SUFFIXES:
                faces += reader(path)
    return faces


@functools.lru_cache(maxsize=1)
def file_faces() -> tuple:
    """Every face read from the font files (cached; see _faces_from_files)."""
    return tuple(_faces_from_files())


def clear_font_caches() -> None:
    for cached in (font_faces, file_faces, font_tables):
        cached.cache_clear()


@functools.lru_cache(maxsize=1)
def font_faces() -> tuple:
    """Installed faces: families (every name), ps (PostScript name), style, file, index."""
    faces = _faces_from_fc_list()
    if faces is None:
        faces = list(file_faces())
    return tuple(faces)


WIN_SUFFIX = re.compile(r"\s*\((?:TrueType|OpenType|All res|VGA res)[^)]*\)\s*$", re.IGNORECASE)
WIN_WEIGHT = re.compile(
    r"\s+(?:Thin|Hairline|ExtraLight|UltraLight|Light|SemiLight|Regular|Normal|Book|Medium|SemiBold|DemiBold|"
    r"Bold|ExtraBold|UltraBold|Heavy|ExtraBlack|Italic|Oblique|EL|XL|UL|L|R|M|SB|DB|B|EB|XB|H|W[1-9])$",
    re.IGNORECASE)


def windows_family_names(display_name: str) -> list[list[str]]:
    """A Windows registry font entry -> family name lists.

    "GenSenRounded TW R (OpenType)" -> [["GenSenRounded TW"], ["GenSenRounded TW R"]];
    "Microsoft JhengHei & Microsoft JhengHei UI (TrueType)" -> [["Microsoft JhengHei"], ["Microsoft JhengHei UI"]].
    The name before stripping stays as its own entry, because some weights are separate families in Windows
    (for example "Segoe UI Light").
    """
    result: list[list[str]] = []
    for part in WIN_SUFFIX.sub("", display_name).split("&"):
        part = part.strip()
        family = part
        while True:
            stripped = WIN_WEIGHT.sub("", family).strip()
            if stripped == family or not stripped:
                break
            family = stripped
        for name in dict.fromkeys([family, part]):
            if name and [name] not in result:
                result.append([name])
    return result


def _windows_registry_names() -> list[str]:
    import winreg

    names = []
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
                    names.append(display_name)
                    index += 1
        except OSError:
            continue
    return names


def installed_font_families() -> list[list[str]]:
    """Installed fonts as name lists (the first name is the one written into the PPTX)."""
    if platform.system() == "Windows":
        families: list[list[str]] = []
        try:
            for display_name in _windows_registry_names():
                for names in windows_family_names(display_name):
                    if names not in families:
                        families.append(names)
        except Exception:
            pass
        return families
    seen: dict[tuple, None] = {}
    for face in font_faces():
        seen.setdefault(tuple(face["families"]), None)
    return [list(names) for names in seen]


def _norm_font(value: str) -> str:
    return "".join(value.casefold().split())


TRADITIONAL_MARK = re.compile(r"tc|tw|hk|繁")


def find_font(candidate: str, families: list[list[str]], exact: bool = False, prefix: bool = False) -> str | None:
    """The PPTX name of the installed font matching candidate, or None.

    exact=True only accepts one of the family's own names (spaces and case ignored): PowerPoint and LibreOffice
    look a family up by its full name, so "Yuanti" does not reach "Yuanti TC" there.
    prefix=True also accepts a family whose name starts with candidate ("jf open 粉圓" -> "jf open 粉圓 2.1");
    when several do, a Traditional Chinese one (TC/TW/HK/繁) and then the shortest name wins.
    Neither flag: the old two-way substring match, kept only for "did you mean" hints.
    """
    wanted = _norm_font(candidate)
    for names in families:
        if any(_norm_font(name) == wanted for name in names):
            return names[0]
    if exact:
        return None
    if prefix:
        if len(wanted) < 4:
            return None
        hits = [(names[0], _norm_font(alias)) for names in families for alias in names
                if _norm_font(alias).startswith(wanted)]
        if not hits:
            return None
        hits.sort(key=lambda hit: (not TRADITIONAL_MARK.search(hit[1][len(wanted):]), len(hit[1])))
        return hits[0][0]
    for names in families:
        for name in names:
            have = _norm_font(name)
            shorter = min(have, wanted, key=len)
            if len(shorter) >= 4 and (wanted in have or have in wanted):
                return names[0]
    return None


def resolve_rounded_font(preferences, families: list[list[str]] | None = None) -> tuple[str, bool]:
    """(font name, substituted): a spec font with exactly that family name, else a family the spec name is the
    start of, else the built-in rounded list. Never an angular default."""
    if isinstance(preferences, str):
        preferences = [preferences]
    preferences = [p for p in (preferences or []) if isinstance(p, str) and p.strip()]
    families = installed_font_families() if families is None else families
    for candidate in preferences:
        found = find_font(candidate, families, exact=True)
        if found:
            return found, False
    for candidate in preferences + [c for c in ROUNDED_FONT_CANDIDATES if c not in preferences]:
        found = find_font(candidate, families, exact=True) or find_font(candidate, families, prefix=True)
        if found:
            return found, True
    raise SystemExit(
        "plate 模式需要繁體中文粗圓字型，但 spec 指定的與內建候選都沒有安裝："
        + "、".join(dict.fromkeys([*preferences, *ROUNDED_FONT_CANDIDATES]))
        + "。macOS 可在「字體簿」下載「圓體-繁」；本技能不會默默換成尖角字型。"
    )


def resolve_named_font(name, families: list[list[str]]) -> tuple[str | None, str | None]:
    """(PPTX name, problem) for a font the spec names directly: title_font, body_font or a block's font."""
    if not isinstance(name, str) or not name.strip():
        return None, f"字型名稱要是文字：{name!r}"
    found = find_font(name, families, exact=True)
    if found:
        return found, None
    wanted = _norm_font(name)
    near = list(dict.fromkeys(names[0] for names in families for alias in names
                              if len(min(wanted, _norm_font(alias), key=len)) >= 4
                              and (wanted in _norm_font(alias) or _norm_font(alias) in wanted)))
    hint = f"；本機相近的有「{'」「'.join(near[:4])}」，要用就照字族名稱寫" if near else ""
    return None, f"字型「{name}」沒裝（要和字族名稱完全相同{hint}）"


def face_of(family: str) -> dict | None:
    """The installed face of family that a normal-weight run would use (Regular when there is one)."""
    wanted = _norm_font(family)
    matches = [face for face in font_faces() if any(_norm_font(n) == wanted for n in face["families"])]
    regular = [face for face in matches if re.search(r"regular|normal|book|roman|標準|常规|^w4$|^r$", face["style"].casefold())]
    return (regular or matches or [None])[0]


@functools.lru_cache(maxsize=None)
def font_tables(family: str) -> tuple[float | None, frozenset | None]:
    """(hhea ascent+descent per em, characters in the cmap) of the family; (None, None) when unreadable."""
    face = face_of(family)
    if not face or not face["file"]:
        return None, None
    try:
        from fontTools.ttLib import TTFont

        font = TTFont(face["file"], fontNumber=face["index"], lazy=True)
        upm = font["head"].unitsPerEm
        ratio = (font["hhea"].ascent - font["hhea"].descent) / upm
        cmap = frozenset(font.getBestCmap() or {})
        font.close()
    except Exception:
        return None, None
    return ratio, cmap


def line_ratio(family: str) -> float:
    """Line height per font size for the overflow estimate: the font's own, at least 1.2; 1.25 when unknown."""
    ratio = font_tables(family)[0]
    return max(MIN_LINE_RATIO, ratio) if ratio else FALLBACK_LINE_RATIO


def font_coverage(family: str) -> frozenset | None:
    return font_tables(family)[1]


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
ALIGNS = {"left", "center", "right"}
ANCHORS = {"top", "middle", "bottom"}


def block_colors(block: dict) -> list[tuple[str, object]]:
    """(field, value) for every colour this block paints with, defaults included (same as add_textbox)."""
    btype = block.get("type", "body")
    if btype == "badge":
        return [("color", block.get("color") or TYPE_DEFAULTS["badge"]["color"]), ("bg", block.get("bg") or "primary")]
    if btype == "card":
        pairs = [("bg", block.get("bg") or "card")]
        if block.get("border"):
            pairs.append(("border", block["border"]))
        return pairs
    if btype == "bar":
        return [("color", block.get("color") or TYPE_DEFAULTS["body"]["color"])]
    if btype == "progress":
        return [("track", block.get("track") or "card"), ("color", block.get("color") or "primary")]
    return [("color", block.get("color") or TYPE_DEFAULTS[btype]["color"])]


def color_problem(value, palette: dict) -> str | None:
    """Why value cannot be painted (None when it can): a #RRGGBB code or a palette name with a valid code."""
    if isinstance(value, str) and value.startswith("#"):
        return None if HEX_COLOR.match(value) else f"顏色 {value} 要寫成 #RRGGBB（六碼）"
    if isinstance(value, str) and value in palette:
        code = palette[value]
        return None if isinstance(code, str) and HEX_COLOR.match(code) else f"palette 的 {value} 是 {code!r}，要寫成 #RRGGBB"
    return f"顏色 {value!r} 不是 #RRGGBB，也不是 palette 裡的名稱（{', '.join(sorted(palette))}）"


def char_em(ch: str) -> float:
    if ch.isspace():
        return SPACE_EM
    return 1.0 if unicodedata.east_asian_width(ch) in ("W", "F", "A") else NARROW_EM


def wrapped_lines(paragraph: str, em_in: float, box_w_in: float) -> float:
    """Lines one paragraph takes: Chinese breaks between any two characters, other text only between words.

    math.inf when a single character is wider than the box.
    """
    tokens: list[str] = []  # a line may break before any token
    word = ""
    for ch in paragraph:
        if ch.isspace() or char_em(ch) == 1.0:
            if word:
                tokens.append(word)
                word = ""
            tokens.append(ch)
        else:
            word += ch
    if word:
        tokens.append(word)
    lines, used = 1, 0.0
    for text in tokens:
        if text.isspace():
            used += char_em(text) * em_in  # a space at the end of a line may hang past the edge
            continue
        width = sum(char_em(ch) for ch in text) * em_in
        if width <= box_w_in:
            if used > 0 and used + width > box_w_in + 1e-9:
                lines, used = lines + 1, 0.0
            used += width
            continue
        if used > 0:  # a word longer than the box starts on a new line, then breaks between characters
            lines, used = lines + 1, 0.0
        for ch in text:
            w = char_em(ch) * em_in
            if w > box_w_in:
                return math.inf
            if used > 0 and used + w > box_w_in + 1e-9:
                lines, used = lines + 1, 0.0
            used += w
    return lines


def estimate_height_in(text: str, size_pt: float, box_w_in: float, line_spacing: float = 1.2,
                       ratio: float = FALLBACK_LINE_RATIO) -> float:
    """Estimated height of the wrapped text (an estimate: the rendered deck is what counts)."""
    if box_w_in <= 0:
        return math.inf
    lines = 0.0
    for paragraph in text.split("\n"):
        lines += wrapped_lines(paragraph, size_pt / 72, box_w_in)
        if lines == math.inf:
            return math.inf
    return lines * size_pt * line_spacing * ratio / 72


def _number(block: dict, key: str, where: str, errors: list[str], *, default=None, integer: bool = False,
            minimum: float | None = None, above: float | None = None, blank_is_missing: bool = False):
    """The number in block[key] (a numeric string is converted and written back); None after an error.

    A missing key gives default. A key written as null counts as not written: default is written back into the
    block (when there is one), so the overflow estimate and the packed PPTX use the same value.
    """
    value = block.get(key)
    if value is None or (blank_is_missing and isinstance(value, str) and not value.strip()):
        if key in block and default is not None:
            block[key] = default
        return default
    if isinstance(value, str):
        try:
            value = float(value.strip())
        except ValueError:
            errors.append(f"{where}: {key} 要是數字，現在是 {block[key]!r}")
            return None
        if integer and value.is_integer():
            value = int(value)
        block[key] = value
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        errors.append(f"{where}: {key} 要是數字，現在是 {value!r}")
        return None
    if integer and not float(value).is_integer():
        errors.append(f"{where}: {key} 要是整數，現在是 {value!r}")
        return None
    if minimum is not None and value < minimum:
        errors.append(f"{where}: {key} 不能小於 {minimum:g}，現在是 {value!r}")
        return None
    if above is not None and value <= above:
        errors.append(f"{where}: {key} 要大於 {above:g}，現在是 {value!r}")
        return None
    return int(value) if integer else value


def _unset(value) -> bool:
    """An optional field left out: missing, null or an empty string (add_textbox treats all three as not given)."""
    return value is None or (isinstance(value, str) and not value.strip())


def check_block(block, where: str, allow_overflow: bool, palette: dict | None = None,
                ratio: float = FALLBACK_LINE_RATIO) -> tuple[list[str], list[str]]:
    """(errors, warnings) for one overlay block; numeric strings are normalised in place.

    palette is the merged plate palette (default: built-in); ratio is the font's line height per size.
    """
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(block, dict):
        return [f"{where}: 要是對照表（type、x、y、w、h…）"], warnings
    btype = block.get("type", "body")
    if not isinstance(btype, str) or btype not in BLOCK_TYPES:
        return [f"{where}: type={btype!r} 不支援，可用 {', '.join(sorted(BLOCK_TYPES))}"], warnings
    for field, value in block_colors(block):
        problem = color_problem(value, DEFAULT_PALETTE if palette is None else palette)
        if problem:
            errors.append(f"{where}: {field} 的{problem}")
    box = [_number(block, key, where, errors) for key in ("x", "y", "w", "h")]
    if any(block.get(key) is None for key in ("x", "y", "w", "h")):
        errors.append(f"{where}: x、y、w、h 都要填（PowerPoint 英吋，投影片 {SLIDE_W_IN}×{SLIDE_H_IN}）")
    if None in box:
        return errors, warnings
    x, y, w, h = box
    if min(x, y) < 0 or w <= 0 or h <= 0:
        errors.append(f"{where}: 位置不能是負的，寬高要大於 0")
    if x + w > SLIDE_W_IN + 0.01 or y + h > SLIDE_H_IN + 0.01:
        errors.append(f"{where}: 超出投影片（{x + w:.2f}×{y + h:.2f} > {SLIDE_W_IN}×{SLIDE_H_IN}）")
    _number(block, "border_width", where, errors, default=1.5, minimum=0)  # same default as add_textbox
    if btype == "progress":
        total = _number(block, "total", where, errors, default=10, integer=True, above=0)
        current = _number(block, "current", where, errors, default=1, integer=True, minimum=0)
        if total is not None and current is not None and current > total:
            errors.append(f"{where}: progress 要 0 ≤ current ≤ total（現在 {current}／{total}）")
    if "bold" in block and block["bold"] is not None and not isinstance(block["bold"], bool):
        errors.append(f"{where}: bold 要寫 true 或 false（不加引號），現在是 {block['bold']!r}")
    for key, allowed in (("align", ALIGNS), ("anchor", ANCHORS)):
        value = block.get(key)
        if not _unset(value) and (not isinstance(value, str) or value.strip().lower() not in allowed):
            errors.append(f"{where}: {key} 只能是 {'／'.join(sorted(allowed))}，現在是 {value!r}")
    if btype in SHAPE_TYPES:
        if block.get("text"):
            warnings.append(f"{where}: {btype} 不顯示 text，這段字會被略過；要字請另加文字框")
        if not _unset(block.get("font")):
            warnings.append(f"{where}: {btype} 沒有文字，不用 font，已略過")
        return errors, warnings
    text = block.get("text")
    if text is None or (isinstance(text, str) and not text.strip()):
        errors.append(f"{where}: {btype} 要有 text")
        return errors, warnings
    if not isinstance(text, str):
        errors.append(f"{where}: text 要是文字，現在是 {type(text).__name__}（數字請加引號，例如 \"2026\"）")
        return errors, warnings
    size = _number(block, "size", where, errors, default=TYPE_DEFAULTS[btype]["size"], above=0, blank_is_missing=True)
    spacing = 1.2 if btype == "badge" else _number(block, "line_spacing", where, errors, default=1.2, above=0)
    if size is None or spacing is None:
        return errors, warnings
    width = w - BADGE_MARGIN_IN if btype == "badge" else w
    need = estimate_height_in(text, size, width, spacing, ratio)
    if need > h + 0.02:
        message = (f"{where}: 「{text[:16]}」估計需要高 {need:.2f} 吋，框只有 {h:.2f} 吋（估算，轉圖複查為準）"
                   if need != math.inf else f"{where}: 框寬 {w:.2f} 吋放不下單一個 {size:g} pt 的字")
        if allow_overflow:
            warnings.append(message + "（已用 --allow-overflow 放行，轉圖後要目視確認）")
        else:
            errors.append(message)
    return errors, warnings


def block_font(block: dict, default_font: str, title_font: str | None, body_font: str | None) -> str:
    """The font a text block is written with: its own font, else title or body font by type, else the default."""
    return block.get("font") or (title_font if block.get("type", "body") in TITLE_TYPES else body_font) or default_font


def add_textbox(slide, block: dict, palette: dict, default_font: str, title_font: str | None = None,
                body_font: str | None = None) -> str | None:
    """依 block 規格在 slide 上加一個文字框或形狀；回傳文字用的字型（形狀回 None）。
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
    align_name = (block.get("align") or "left").strip().lower()
    align_map = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}
    anchor_map = {"top": MSO_ANCHOR.TOP, "middle": MSO_ANCHOR.MIDDLE, "bottom": MSO_ANCHOR.BOTTOM}
    anchor_name = (block.get("anchor") or "top").strip().lower()

    d = TYPE_DEFAULTS.get(btype, TYPE_DEFAULTS["body"])
    size = size or d["size"]
    bold = d["bold"] if bold is None else bold
    color_name = color_name or d["color"]
    font_name = block_font(block, default_font, title_font, body_font)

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
        return font_name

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
        return None

    # bar = 細橫條
    if btype == "bar":
        shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
        shape.fill.solid()
        shape.fill.fore_color.rgb = _resolve_color(color_name, palette)
        shape.line.fill.background()
        return None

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
        return None

    # 一般文字框
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor_map.get(anchor_name, MSO_ANCHOR.TOP)
    tf.margin_left = tf.margin_right = Emu(0)
    tf.margin_top = tf.margin_bottom = Emu(0)
    line_spacing = block.get("line_spacing", 1.2)  # 行距倍數，乘在單倍行高上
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
    return font_name


def load_spec(spec_path: Path) -> dict:
    spec, problem = read_spec(spec_path)
    if problem:
        raise SystemExit(f"規格讀不出來：{problem}")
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


def check_output(output: Path) -> None:
    """Stop unless output is a .pptx path that is free or an existing regular file (never a folder, link or image)."""
    if output.suffix.lower() != ".pptx":
        raise SystemExit(f"--output 要是 .pptx 檔，現在是 {output}；沒有打包，也沒有搬動任何檔案")
    if output.is_symlink() or (output.exists() and not output.is_file()):
        raise SystemExit(f"--output {output} 已存在，但不是一般檔案（資料夾或連結）；換一個檔名，沒有搬動任何東西")


def remove_temp(work: Path) -> None:
    """Delete this script's own scratch folder; a failure (for example on a cloud drive) is only a warning."""
    try:
        shutil.rmtree(work)
    except OSError as error:
        print(f"  [warn] 打包暫存 {work} 沒清掉（{error}）；簡報已經存好，這個資料夾可以自己移到垃圾桶")


def keep_previous(output: Path) -> Path | None:
    """Move an existing output into _prev/ next to it (time-stamped name) before a new one is written."""
    check_output(output)
    if not output.exists():
        return None
    folder = output.parent / "_prev"
    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    target = folder / f"{output.stem}-{stamp}{output.suffix}"
    count = 1
    while target.exists():
        target = folder / f"{output.stem}-{stamp}-{count}{output.suffix}"
        count += 1
    shutil.move(str(output), str(target))
    print(f"  [prev] 原本的 {output.name} 移到 {target}")
    return target


def register_notes_master(prs) -> None:
    """python-pptx 建了備註母片卻沒有在 presentation.xml 登記；PowerPoint 會自己補，Keynote 打不開。"""
    from pptx.opc.constants import RELATIONSHIP_TYPE as RT
    from pptx.oxml import parse_xml
    main = "http://schemas.openxmlformats.org/presentationml/2006/main"
    part = prs.part
    relation = next((rel.rId for rel in part.rels.values() if rel.reltype == RT.NOTES_MASTER), None)
    if relation and part._element.find(f"{{{main}}}notesMasterIdLst") is None:
        part._element.sldMasterIdLst.addnext(parse_xml(
            f'<p:notesMasterIdLst xmlns:p="{main}" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            f'<p:notesMasterId r:id="{relation}"/></p:notesMasterIdLst>'))


def save_presentation(prs, output: Path) -> None:
    keep_previous(output)
    register_notes_master(prs)
    prs.save(output)


def pack_baked(images_dir: Path, output: Path, spec: dict | None = None):
    if spec is not None:
        pages = planned_pages(spec)
        with_text = [page for page, _, slide in pages if slide.get("overlay_blocks")]
        if with_text:
            raise SystemExit(f"spec 第 {'、'.join(str(n) for n in with_text)} 頁有 overlay_blocks（plate 的可編輯字），"
                             "用 baked 打包這些字會整個不見；拿掉 overlay_blocks，或把 spec 改成 plate 並重生無字底圖")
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

    check_output(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    prs, blank = new_presentation()
    work = Path(tempfile.mkdtemp(dir=output.parent, prefix=".pack_pptx_"))
    try:
        for path, slide_def in entries:
            png = crop_to_ratio(str(path), SLIDE_W_IN, SLIDE_H_IN, work)
            slide = prs.slides.add_slide(blank)
            slide.shapes.add_picture(png, 0, 0, prs.slide_width, prs.slide_height)
            add_notes(slide, slide_def.get("speaker_only"))
            print(f"  [baked] {path.name}  <-  {Path(png).name}")
        save_presentation(prs, output)
    finally:
        remove_temp(work)
    print(f"[OK] {output.resolve()}  ({len(entries)} 頁)")


def _given_palette(spec: dict) -> dict:
    """design_system.palette when it is a mapping; anything else counts as not written (validate_spec.py reports it)."""
    design = spec.get("design_system")
    palette = design.get("palette") if isinstance(design, dict) else None
    return dict(palette) if isinstance(palette, dict) else {}


def plate_palette(spec: dict) -> dict:
    given = _given_palette(spec)
    if "background" in given and "bg" not in given:
        given["bg"] = given["background"]
    return {**DEFAULT_PALETTE, **given}


def spec_palette_names(spec: dict) -> set[str]:
    """Colour names the spec itself defines (background also counts as bg, as in plate_palette)."""
    given = set(_given_palette(spec))
    return given | {"bg"} if "background" in given else given


def pack_plate(images_dir: Path, output: Path, spec: dict, check_only: bool = False,
               allow_overflow: bool = False, families: list[list[str]] | None = None,
               coverage=font_coverage, ratio_of=line_ratio):
    """Check, then pack a plate deck. coverage(font) -> characters or None; ratio_of(font) -> line height per size."""
    if not check_only:
        check_output(output)
    families = installed_font_families() if families is None else families
    typography = (spec.get("design_system") or {}).get("typography") or {}
    preferences = typography.get("plate_font_preferences") or []
    if isinstance(preferences, str):
        preferences = [preferences]
    elif not isinstance(preferences, list):
        raise SystemExit("design_system.typography.plate_font_preferences 要是字型名稱的清單")
    default_font, substituted = resolve_rounded_font(preferences, families)
    if substituted:
        listed = "、".join(p for p in preferences if isinstance(p, str)) or "（spec 沒指定）"
        print(f"[font] spec 指定的字型 {listed} 本機都沒有完全相同的字族，改用 {default_font}")
    else:
        asked = next((p for p in preferences if isinstance(p, str)
                      and find_font(p, families, exact=True) == default_font), default_font)
        if _norm_font(asked) != _norm_font(default_font):
            print(f"[font] spec 指定的字型「{asked}」改用本機的字族名稱「{default_font}」寫進簡報")
        else:
            print(f"[font] 使用 spec 指定的字型：{default_font}")
    palette = plate_palette(spec)
    defined = spec_palette_names(spec)

    errors: list[str] = []
    warnings: list[str] = []
    fallbacks: set[str] = set()
    unread: set[str] = set()
    named_fonts: dict[str, str | None] = {}

    def use_font(name, where: str) -> str | None:
        key = name if isinstance(name, str) else repr(name)
        if key not in named_fonts:
            found, problem = resolve_named_font(name, families)
            if problem:
                errors.append(f"{where}: {problem}")
            elif _norm_font(found) != _norm_font(name):
                print(f"[font] {where} 寫的「{name}」改用本機的字族名稱「{found}」寫進簡報")
            named_fonts[key] = found
        return named_fonts[key]

    def note_fallback(value) -> None:
        if isinstance(value, str) and not value.startswith("#") and value not in defined and value in palette:
            fallbacks.add(value)

    title_font = (use_font(typography["title_font"], "design_system.typography.title_font")
                  if typography.get("title_font") else default_font)
    body_font = (use_font(typography["body_font"], "design_system.typography.body_font")
                 if typography.get("body_font") else default_font)
    fonts_used: set[str] = set()
    pages = planned_pages(spec)
    for page, name, slide_def in pages:
        if not (images_dir / name).is_file():
            errors.append(f"page {page}: 找不到底圖 {name}")
        slide_bg = slide_def.get("bg") or "bg"
        problem = color_problem(slide_bg, palette)
        if problem:
            errors.append(f"page {page} bg: {problem}")
        note_fallback(slide_bg)
        blocks = slide_def.get("overlay_blocks")
        if not isinstance(blocks, list) or not blocks:
            errors.append(f"page {page}: plate 模式每頁要有非空的 overlay_blocks")
            continue
        for index, block in enumerate(blocks, 1):
            where = f"page {page} overlay_blocks[{index}]"
            btype = block.get("type", "body") if isinstance(block, dict) else None
            if not isinstance(btype, str) or btype not in BLOCK_TYPES:
                errors += check_block(block, where, allow_overflow, palette)[0]
                continue
            font = None
            if btype in TEXT_TYPES:
                own = use_font(block["font"], where) if not _unset(block.get("font")) else None
                font = own or (None if not _unset(block.get("font"))
                               else block_font({**block, "font": None}, default_font, title_font, body_font))
            found, warned = check_block(block, where, allow_overflow, palette,
                                        ratio_of(font) if font else FALLBACK_LINE_RATIO)
            errors += found
            warnings += warned
            for _, value in block_colors(block):
                note_fallback(value)
            text = block.get("text")
            if font and isinstance(text, str):
                fonts_used.add(font)
                chars = coverage(font)
                if chars is None:
                    unread.add(font)
                else:
                    missing = list(dict.fromkeys(ch for ch in text if not ch.isspace()
                                                 and unicodedata.category(ch) != "Cf" and ord(ch) not in chars))
                    if missing:
                        listed = "、".join(f"{ch} U+{ord(ch):04X}" for ch in missing[:20])
                        errors.append(f"{where}: 字型「{font}」沒有這些字：{listed}（PowerPoint 與轉檔程式會拿別的字型補，"
                                      "常是尖角黑體；換一套有這些字的圓體，或改字）")
    for message in warnings:
        print(f"  [warn] {message}")
    for color in sorted(fallbacks):
        print(f"  [warn] design_system.palette 沒有 {color}，用內建預設 {palette[color]}（內建值配深色底；"
              f"淺色底請在 palette 加 {color}）")
    for font in sorted(unread):
        print(f"  [warn] 讀不到字型「{font}」的字表，沒核對缺字；轉圖後看 montage 與 render_check 的字型結果")
    if errors:
        raise SystemExit("plate 檢查沒過，沒有打包：\n- " + "\n- ".join(errors))
    font_summary = "、".join(sorted(fonts_used)) or default_font
    if check_only:
        print(f"[OK] plate 檢查通過：{len(pages)} 頁，字型 {font_summary}")
        return

    output.parent.mkdir(parents=True, exist_ok=True)
    prs, blank = new_presentation()
    written: set[str] = set()
    work = Path(tempfile.mkdtemp(dir=output.parent, prefix=".pack_pptx_"))
    try:
        for page, name, slide_def in pages:
            slide = prs.slides.add_slide(blank)
            bg_shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
            bg_shape.fill.solid()
            bg_shape.fill.fore_color.rgb = _resolve_color(slide_def.get("bg") or "bg", palette)
            bg_shape.line.fill.background()
            img_path = crop_to_ratio(str(images_dir / name), SLIDE_W_IN, SLIDE_H_IN, work)
            slide.shapes.add_picture(img_path, 0, 0, prs.slide_width, prs.slide_height)
            for block in slide_def["overlay_blocks"]:
                btype = block.get("type", "body")
                if btype in SHAPE_TYPES:
                    block = {key: value for key, value in block.items() if key != "font"}  # shapes have no text
                elif not _unset(block.get("font")):
                    block = {**block, "font": named_fonts[block["font"]]}
                elif "font" in block:  # an empty font means not given
                    block = {key: value for key, value in block.items() if key != "font"}
                font = add_textbox(slide, block, palette, default_font, title_font, body_font)
                if font:
                    written.add(font)
            add_notes(slide, slide_def.get("speaker_only"))
            print(f"  [plate] page {page}  img={name}  blocks={len(slide_def['overlay_blocks'])}")
        save_presentation(prs, output)
    finally:
        remove_temp(work)
    print(f"[OK] {output.resolve()}  ({len(pages)} 頁，字型 {'、'.join(sorted(written)) or default_font})")


def main(argv: list[str] | None = None):
    p = argparse.ArgumentParser(description="soil-image-deck／yaml-image-deck 打包 pptx（本機，不上傳）")
    p.add_argument("--images-dir", default="slides/images", help="圖片目錄")
    p.add_argument("--output", default="slides/output.pptx",
                   help="輸出 pptx；同名檔已存在時先移到同資料夾的 _prev/（檔名加時間戳）")
    p.add_argument("--mode", choices=["baked", "plate"], default="baked",
                   help="baked=圖內含文字；plate=底圖+可編輯文字框；要和 spec 的 deck.output_mode 相同")
    p.add_argument("--spec", default=None, help="spec.yaml；plate 必填，baked 也應給（只打包 spec 列出的頁）")
    p.add_argument("--check-only", action="store_true", help="plate：只檢查字型、缺字、底圖與 overlay_blocks，不輸出")
    p.add_argument("--allow-overflow", action="store_true",
                   help="plate：字數估算超框時只警告（估算，轉圖目視確認沒溢出才用）")
    args = p.parse_args(argv)

    images_dir = Path(args.images_dir)
    if not images_dir.is_dir():
        raise SystemExit(f"找不到圖片目錄：{images_dir}")
    output = Path(args.output)
    if not args.check_only:
        check_output(output)
    spec = load_spec(Path(args.spec)) if args.spec else None
    if spec is not None:
        declared = (spec.get("deck") or {}).get("output_mode") if isinstance(spec.get("deck"), dict) else None
        if declared is not None and declared != args.mode:
            raise SystemExit(f"spec 的 deck.output_mode 是 {declared}，--mode 卻是 {args.mode}；兩者要一致"
                             "（plate 的 spec 用 baked 打包會做出沒有文字的簡報）")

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
2. Converts with LibreOffice (headless) to PDF, then to one PNG per page with pdftoppm (PyMuPDF when pdftoppm is
   missing). (2026-12-21 acceptance) LibreOffice runs with its own profile, not the normal one, so a LibreOffice that is
   already running (it holds the normal profile and takes over the conversion, then quits) is left alone. Headless
   LibreOffice reads fonts only from its bundled set and the profile's user/fonts folder, so that folder is a link to the
   normal profile's one: the same fonts and fc_local.conf are used. The profile lives at a fixed path,
   $AGENT_DATA_HOME/render-check/lo-profile (default ~/.local/share/agent-tools), because fontconfig keys its cache by
   folder path: a new path per run left about 8 MB of cache behind and rescanned every font each time. A file lock keeps
   two runs off it; a run that finds it busy, or cannot lock (Windows has no fcntl), uses a one-off profile in its
   temporary folder. When the
   link cannot be made at all (Windows without the right to make links), it falls back to the normal profile.
3. Compares the page count with the spec (or the PPTX), flags blank pages, and writes montage.png.
4. (2026-12-21) Reads the fonts embedded in the PDF (pdffonts, or PyMuPDF) and fails when a font the PPTX
   names is not among them, i.e. the converter swapped it. Font names must match an installed family
   exactly: a near name such as "Yuanti" for "Yuanti TC" passed the old check and rendered in Hiragino Sans.
5. Writes everything it printed to render_check.txt in --out-dir, so the QA result stays with the render.
6. (2026-12-21 review) PostScript names come from fc-list; without a working fontconfig, from the font files read
   with fontTools (pack_pptx.font_faces, cached). With fontTools the named styles of variable fonts read from the
   files are always added: fontconfig lists the style at the default position under nameID 6 (OpenSans-Regular),
   while LibreOffice embeds the style's own name (OpenSansRoman-Regular). With neither source, or when a named
   font is in none of the sources used, the last line is UNVERIFIED and the exit code 3, never PASS. A font in the PDF that
   the PPTX does not name is a WARN (usually a missing glyph filled from another font). The report is written
   even when the check crashes; the previous montage, report, PDF and page images move to _prev/<time>/.
7. (2026-12-21 second review) --allow-missing-fonts still converts, but a missing or swapped font makes the
   verdict UNVERIFIED (exit 3), never PASS. The report path is printed first and the verdict is the last line,
   on screen and in render_check.txt.
Nothing is uploaded. Exit 0 PASS, 1 FAIL, 3 UNVERIFIED.
"""
from __future__ import annotations

import argparse
import contextlib
import datetime
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pack_pptx import file_faces, find_font, font_faces, installed_font_families  # noqa: E402
from spec_yaml import read_spec  # noqa: E402

THEME_FONT = re.compile(r"^\+(mn|mj)-")
SOFFICE_CANDIDATES = ["soffice", "libreoffice", "/Applications/LibreOffice.app/Contents/MacOS/soffice"]
SUBSET_PREFIX = re.compile(r"^[A-Z]{6}\+")


def _norm_ps(value: str) -> str:
    return re.sub(r"[^0-9a-z]", "", value.casefold())


NO_FONT_TABLE = "這台沒有 fontconfig 也沒有 fontTools，轉檔字型無法核對；補裝 fontconfig 或 fontTools 後重跑"


def fonttools_available() -> bool:
    try:
        import fontTools.ttLib  # noqa: F401
    except ImportError:
        return False
    return True


def name_sources() -> tuple[bool, bool]:
    """(fc-list listed the fonts, fontTools can read the font files)."""
    return any(face.get("source") == "fc-list" for face in font_faces()), fonttools_available()


def postscript_names() -> dict[str, set[str]] | None:
    """Installed family name (normalised, every alias) -> PostScript names of its faces.

    From fc-list, plus the named styles of variable fonts read from the files when fontTools is there; without
    fontconfig, from the font files alone. None when neither is available: the caller then reports UNVERIFIED.
    A family with no PostScript name here cannot be checked either; the caller reports it as UNVERIFIED.
    """
    listed, readable = name_sources()
    if not listed and not readable:
        return None
    faces = list(font_faces())
    if listed and readable:
        faces += [face for face in file_faces() if face.get("instance")]
    table: dict[str, set[str]] = {}
    for face in faces:
        if not face["ps"]:
            continue
        for family in face["families"]:
            table.setdefault("".join(family.casefold().split()), set()).add(_norm_ps(face["ps"]))
    return table


def pdf_fonts(pdf: Path) -> list[str] | None:
    """Base names of the fonts embedded in pdf (subset prefix removed); None when no reader is available."""
    if shutil.which("pdffonts"):
        done = subprocess.run(["pdffonts", str(pdf)], capture_output=True, text=True)
        if done.returncode == 0:
            names = []
            for line in done.stdout.splitlines()[2:]:
                parts = line.split()
                if parts and parts[0] != "[none]":
                    names.append(SUBSET_PREFIX.sub("", parts[0]))
            return names
    try:
        import pymupdf as fitz
    except ImportError:
        try:
            import fitz  # older PyMuPDF
        except ImportError:
            return None
    names = []
    with fitz.open(pdf) as document:
        for page in document:
            for font in page.get_fonts():
                if font[3]:
                    names.append(SUBSET_PREFIX.sub("", font[3]))
    return names


def swapped_fonts(used: list[str], embedded: list[str], table: dict[str, set[str]]) -> tuple[list[str], list[str]]:
    """(fonts the PDF does not contain, fonts that could not be checked) for the families named in the PPTX."""
    have = {_norm_ps(name) for name in embedded}
    swapped, unknown = [], []
    for family in used:
        faces = table.get("".join(family.casefold().split()))
        if not faces:
            unknown.append(family)
        elif not faces & have:
            swapped.append(family)
    return swapped, unknown


def extra_fonts(used: list[str], embedded: list[str], table: dict[str, set[str]]) -> list[str]:
    """Fonts in the PDF that belong to none of the families the PPTX names (a missing glyph was filled)."""
    expected: set[str] = set()
    for family in used:
        expected |= table.get("".join(family.casefold().split()), set())
    return sorted({name for name in embedded if _norm_ps(name) not in expected})


def keep_previous_render(out_dir: Path, keep: set[Path]) -> Path | None:
    """Move the last run's montage, report, PDF and page images into _prev/<time>/ (nothing is deleted)."""
    old = [path for path in [out_dir / "montage.png", out_dir / "render_check.txt", out_dir / "deck.pdf",
                             *sorted(out_dir.glob("page-*.png"))]
           if path.is_file() and path.resolve() not in keep]
    if not old:
        return None
    target = out_dir / "_prev" / datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    count = 1
    while target.exists():
        target = target.with_name(f"{target.name.split('-v')[0]}-v{count}")
        count += 1
    target.mkdir(parents=True)
    for path in old:
        shutil.move(str(path), str(target / path.name))
    return target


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


def libreoffice_font_folder() -> Path | None:
    """The normal profile's user/fonts folder: headless LibreOffice reads fonts only from there and its bundled set."""
    candidates = [Path.home() / "Library" / "Application Support" / "LibreOffice" / "4" / "user" / "fonts",
                  Path.home() / ".config" / "libreoffice" / "4" / "user" / "fonts"]
    if os.environ.get("APPDATA"):
        candidates.append(Path(os.environ["APPDATA"]) / "LibreOffice" / "4" / "user" / "fonts")
    return next((folder for folder in candidates if folder.is_dir()), None)


def profile_home() -> Path:
    """Where the shared profile lives (local data that can be rebuilt; nothing personal is kept there)."""
    base = os.environ.get("AGENT_DATA_HOME")
    return (Path(base) if base else Path.home() / ".local" / "share" / "agent-tools") / "render-check"


def prepare_profile(profile: Path, fonts: Path | None) -> bool:
    """Make profile/user/fonts a link to fonts (no link when there is no font folder); False when it cannot."""
    try:
        link = profile / "user" / "fonts"
        link.parent.mkdir(parents=True, exist_ok=True)
        if link.is_symlink() and (fonts is None or os.readlink(link) != str(fonts)):
            link.unlink()  # the font folder moved or went away
        if fonts is not None and not link.is_symlink():
            os.symlink(fonts, link, target_is_directory=True)  # fails when a real folder is in the way
        (profile / ".lock").unlink(missing_ok=True)  # LibreOffice's own lock, left by a run that was killed
    except OSError:
        return False
    return True


@contextlib.contextmanager
def libreoffice_profile(work: Path):
    """Yield (the -env option, a note for errors). The shared profile while this run holds its lock; otherwise a one-off
    profile under work; ([], ...) keeps the normal profile when the font link cannot be made."""
    fonts = libreoffice_font_folder()
    lock = None
    try:
        import fcntl

        home = profile_home()
        home.mkdir(parents=True, exist_ok=True)
        lock = open(home / "lock", "w")
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except (ImportError, OSError):  # no fcntl (Windows), not writable, or another run holds it
        if lock is not None:
            lock.close()
        lock = None
    try:
        shared = profile_home() / "lo-profile"
        if lock is not None and prepare_profile(shared, fonts):
            yield ["-env:UserInstallation=" + shared.resolve().as_uri()], f"（還是不行就刪掉 {shared} 再試，下次會重建）"
        elif prepare_profile(work / "lo-profile", fonts):
            yield ["-env:UserInstallation=" + (work / "lo-profile").resolve().as_uri()], ""
        else:
            yield [], "（用的是平常的設定檔，開著 LibreOffice 視窗時會這樣；先關掉再試）"
    finally:
        if lock is not None:
            lock.close()


def to_pdf(pptx: Path, work: Path) -> Path:
    soffice = find_soffice()
    if not soffice:
        raise RuntimeError("找不到 LibreOffice（soffice）；先安裝，或在 PowerPoint／Keynote 匯出 PDF 後用 --pdf 給它")
    with libreoffice_profile(work) as (profile, hint):
        try:
            done = subprocess.run([soffice, *profile, "--headless", "--convert-to", "pdf", "--outdir", str(work), str(pptx)],
                                  capture_output=True, text=True, timeout=600)
        except subprocess.TimeoutExpired:
            raise RuntimeError("LibreOffice 10 分鐘內沒轉完" + hint)
    pdf = work / (pptx.stem + ".pdf")
    if done.returncode != 0 or not pdf.is_file():
        raise RuntimeError("LibreOffice 轉 PDF 失敗" + hint + "：" + (done.stderr or done.stdout)[-300:])
    return pdf


def pdf_to_pngs(pdf: Path, out_dir: Path, dpi: int) -> list[Path]:
    if shutil.which("pdftoppm"):
        subprocess.run(["pdftoppm", "-png", "-r", str(dpi), str(pdf), str(out_dir / "page")], check=True)
    else:
        try:
            import pymupdf as fitz
        except ImportError:
            try:
                import fitz  # older PyMuPDF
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


def check(a: argparse.Namespace, say) -> int:
    if not a.pptx.is_file():
        say(f"FAIL：找不到 {a.pptx}")
        return 1
    unverified: list[str] = []
    fonts = fonts_used(a.pptx)
    families = installed_font_families() if fonts else []
    # 轉檔程式照名稱找字族，差一點就會換字，所以這裡只認完全相同的字族名稱（不分大小寫與空白）。
    missing = [name for name in fonts if not find_font(name, families, exact=True)]
    say(f"fonts_used={', '.join(fonts) or '（沒有指定，baked 圖片頁）'} missing={', '.join(missing) or '無'}")
    if missing and not a.allow_missing_fonts:
        say("FAIL：上面這些字型沒裝（名稱要和字族完全相同），轉檔程式會悄悄換字。先裝字型（LibreOffice 無頭模式只讀"
            "它自己的字型資料夾，見全域〈文件轉圖字型〉），或改 spec 的字型名稱重新打包。")
        return 1
    if missing:
        unverified.append(f"{', '.join(missing)} 沒裝，用 --allow-missing-fonts 照轉，畫面上的字型不對")

    expected = slide_count(a.pptx)
    if a.spec:
        spec, problem = read_spec(a.spec)
        if problem or not isinstance(spec, dict) or not isinstance(spec.get("slides"), list):
            say(f"FAIL：規格讀不出來或沒有 slides 清單：{problem or a.spec}")
            return 1
        expected_spec = len(spec["slides"])
        if expected_spec != expected:
            say(f"FAIL：PPTX 有 {expected} 頁，spec 有 {expected_spec} 頁")
            return 1

    try:
        if a.pdf:
            pdf = a.pdf
            pages = pdf_to_pngs(pdf, a.out_dir, a.dpi)
        else:
            with tempfile.TemporaryDirectory(prefix="render_check_") as work:
                converted = to_pdf(a.pptx, Path(work))
                pdf = a.out_dir / "deck.pdf"
                shutil.copyfile(converted, pdf)
            pages = pdf_to_pngs(pdf, a.out_dir, a.dpi)
    except (RuntimeError, subprocess.CalledProcessError, OSError) as error:
        say(f"FAIL：{error}")
        return 1
    problems = []
    if len(pages) != expected:
        problems.append(f"轉出 {len(pages)} 頁，PPTX 有 {expected} 頁")
    blank = [p.name for p in pages if is_blank(p)]
    if blank:
        problems.append("空白頁：" + "、".join(blank))
    if fonts:
        embedded = pdf_fonts(pdf)
        table = postscript_names() if embedded is not None else None
        if embedded is not None:
            say(f"pdf_fonts={', '.join(sorted(set(embedded))) or '無'}")
        if embedded is None:
            unverified.append("讀不到 PDF 內嵌的字型（沒有 pdffonts 也沒有 PyMuPDF；裝 Homebrew 的 poppler 後重跑）")
        elif table is None:
            unverified.append(NO_FONT_TABLE)
        else:
            swapped, unknown = swapped_fonts(fonts, embedded, table)
            unknown_installed = [name for name in unknown if name not in missing]
            if unknown_installed:
                listed, readable = name_sources()
                where = ("fc-list 與字型檔都" if listed and readable else "fc-list " if listed else "字型檔裡")
                unverified.append(f"{where}查不到 {', '.join(unknown_installed)} 的 PostScript 名稱，轉檔字型無法核對")
            if swapped:
                message = f"轉出的 PDF 沒有用到 {', '.join(swapped)}，轉檔時被換成別的字"
                if a.allow_missing_fonts:
                    say(f"WARN：{message}（已用 --allow-missing-fonts 放行，畫面不能當成品樣子）")
                    unverified.append(message)
                else:
                    problems.append(message + "；確認轉檔程式看得到這套字（全域〈文件轉圖字型〉）")
            extra = extra_fonts(fonts, embedded, table) if not unknown else []
            if extra:
                say(f"WARN：PDF 另外用到 PPTX 沒指定的字型 {', '.join(extra)}：多半是指定的字型缺字、被別的字補上，"
                    "看 montage 確認那些字的字形")
    if pages:
        sheet = montage(pages, a.out_dir / "montage.png")
        say(f"montage={sheet.resolve()}")
    for problem in problems:
        say(f"FAIL：{problem}")
    if problems:
        return 1
    if unverified:
        say("UNVERIFIED：字型沒有核對到（" + "；".join(unverified) + "）。這不算通過")
        return 3
    say(f"PASS：{len(pages)} 頁都轉出來了；打開 montage.png 逐頁看文字、裁切與字型，plate 再看文字有沒有溢出框")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pptx", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True,
                    help="轉出的 page-N.png、montage.png 與 render_check.txt（這次的檢查紀錄）放這裡")
    ap.add_argument("--spec", type=Path, help="spec.yaml：頁數要和 slides 一致")
    ap.add_argument("--pdf", type=Path, help="已經匯出的 PDF（不用 LibreOffice 轉）")
    ap.add_argument("--dpi", type=int, default=72)
    ap.add_argument("--allow-missing-fonts", action="store_true",
                    help="字型沒裝或轉檔時被換掉也照轉（轉出的畫面字型不對，不能當成品樣子）")
    a = ap.parse_args(argv)

    lines: list[str] = []

    def say(line: str) -> None:
        print(line)
        lines.append(line)

    a.out_dir.mkdir(parents=True, exist_ok=True)
    report = a.out_dir / "render_check.txt"
    print(f"report={report.resolve()}")  # first, so the last line printed is always the verdict
    code = 1
    try:
        previous = keep_previous_render(a.out_dir, {a.pdf.resolve()} if a.pdf else set())
        if previous:
            say(f"previous={previous.resolve()}（上一次的總覽與紀錄）")
        code = check(a, say)
    except Exception as error:  # the report must not keep the last run's PASS
        say(f"FAIL：{type(error).__name__}: {error}")
        code = 1
    finally:
        report.write_text(f"pptx={a.pptx.resolve()}\nexit={code}\n" + "\n".join(lines) + "\n", encoding="utf-8")
    return code


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):   # a console that cannot show a character still gets the line number
        sys.stdout.reconfigure(errors="backslashreplace")
    sys.exit(main())
AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_RENDER_CHECK_PY_AB5E4B3FDA

# soil-image-deck/scripts/spec_yaml.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/spec_yaml.py")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/scripts/spec_yaml.py" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_SPEC_YAML_PY_D602488380'
"""Read spec.yaml for the scripts in this folder: the data, or one message that names the line to fix.

yaml-image-deck and soil-image-deck carry the same file; keep the two in step (soil-image-deck's tests compare them).
"""
from pathlib import Path
import re

import yaml

HINT = ("Usual causes: text that contains ': ' or ' #', or starts with a quote, [, {, *, & or @, without quotes around the whole "
        "value; a quote or bracket that is never closed; no space after the colon, or a full-width one (：); a backslash inside "
        "double quotes (use single quotes); a tab, or lines of one block that do not start in the same column.")


class _Loader(yaml.SafeLoader):
    def construct_object(self, node, deep=False):
        try:
            return super().construct_object(node, deep)
        except (ValueError, KeyError, IndexError, AttributeError) as error:   # not what it looks like (2026-02-30) or is tagged (!!bool 對)
            raise yaml.constructor.ConstructorError(
                None, None, f"this value cannot be read as {node.tag.rsplit(':', 1)[-1]} ({error}); put quotes around it when it is meant as text",
                node.start_mark) from error


def _place(mark, text):
    """Counted the way editors do; PyYAML also breaks lines at U+0085, U+2028 and U+2029."""
    line = len(re.findall("\r\n?|\n", text[:mark.index]))
    shown = re.split("\r\n?|\n", text)[line].strip()
    return f"line {line + 1}, column {mark.column + 1}: " + (shown[:80] or "(nothing left on this line)")


COLOUR = re.compile(r"\s*(#(?:[0-9A-Fa-f]{8}|[0-9A-Fa-f]{6}))(?!\w)")   # "notes: #123 ..." is a remark; validate_spec.py finds an empty palette entry
ENTRY = re.compile(r"(?:-\s+)?[\w.-]+\s*:(?:\s|$)|[^\"'#:,]{1,30}:\s+[\"'#]|-\s")   # "key: ...", "my key: "..." or "- item"
SPACED_KEY = re.compile(r"[^\"'#:,，。；]{1,12}:\s+\S")   # "主 色: 深藍": taken for a key only in the very column of the one above
# 深藍" is a slip. After a number, a Latin letter or a blank (27", 5cm", 按 "), or with more quotes in the text, it may be meant.
STRAY_QUOTE = re.compile(r"^[^\"]*[\u3000-\u303f\u3400-\u9fff\uff01-\uff0f\uff1a-\uff20]\"$")
MAYBE_STRAY = re.compile(r"\"$|[\u3400-\u9fff.!?…]'$")
# In double quotes "\theta" is a tab and "heta", without a word. No text on a slide holds the other control characters, so
# \a \b \e \f before a letter are always LaTeX; \t \r \n, and \v \L \N \P (line breaks in text taken from PowerPoint), are when
# they spell a command.
LATEX = re.compile(
    r"(?<!\\)(?:\\\\)*\\([abef][A-Za-z]+|(?:v(?:ec|ar[a-z]+|ar[A-Z][a-z]+|ert|dots|ee|Dash|dash)|Lambda|Leftarrow|Leftrightarrow|Longrightarrow|Longleftrightarrow|Pi|Phi|Psi|Pr"
    r"|rho|right[a-z]*|rvert|rVert|rangle|rceil|rfloor|rm|theta|times|text[a-z]*|tau|triangle[a-z]*|therefore|tfrac|tilde|tanh"
    r"|nabla|notin|newline|nonumber|nleq|ngeq|nmid|nparallel|nexists|tbinom|tiny)(?![A-Za-z]))")
MAYBE_LATEX = re.compile(r"(?<!\\)(?:\\\\)*\\(neq?|nu|not|neg|tan|to|top)(?![A-Za-z])|(?<![A-Za-z])[C-Fc-f]:\\[a-z]")   # \ne-mail is a new line and e-mail
ANOTHER_COLOUR = re.compile(r"\s*#[0-9A-Fa-f]{3,8}\s*,\s*[^,，:：#]{1,30}:\s*[\"']?#")
# Only here is 3.10 or NO worth a word; x: 0.50 and bold: yes are what they look like.
TEXT_KEY = re.compile(r"text|title|point|label|name|caption|note|head|content|message|foot|quote|bullet|version|[\u3400-\u9fff]", re.I)

def lost_text(text):
    """PyYAML reads some slips without a word and drops what follows; say where, or return None.

    background: "#F5F1E8      <- not closed: this value swallows the next line
    primary: "#176B87"        <- and this key is gone
    text: #173042             <- not quoted: everything after # is a comment, so the value is empty
    target_ratio: 16:9        <- not quoted: read as 16 x 60 + 9
    core_point: 甲            <- written twice on one page: only the last one stays
    {title:"設計"}            <- no space after the colon: a key named title:"設計" with nothing in it
    formula: "\\times"        <- in double quotes \\t is a tab
    """
    seen = set()

    def broken_keys(node):
        keys, before = {}, None
        for key, value in node.value:
            if isinstance(key, yaml.ScalarNode) and key.value != "<<":
                name = (key.tag, key.value)   # 1 and "1" are two keys
                if name in keys:
                    return (f"{key.value} is written twice, so the first one is dropped: {_place(keys[name], text)}\n"
                            f"  and again at {_place(key.start_mark, text)}")
                keys[name] = key.start_mark
                if node.flow_style and not key.style and isinstance(value, yaml.ScalarNode) and not value.value and not value.style \
                        and ":" not in text[key.end_mark.index:value.end_mark.index]:   # no value at all
                    joined = re.match(r"([^\s:]+?)\s*:(.+)", key.value, re.S)
                    if joined:
                        return f"there is no space after the colon at {_place(key.start_mark, text)}\n  write {joined[1]}: {joined[2][:40]}"
                    if isinstance(before, yaml.ScalarNode) and before.value and not before.style and before.tag.endswith(":str"):
                        return (f"the comma cuts the text at {_place(before.start_mark, text)}\n  \"{key.value[:40]}\" is read as a key of its own; "
                                "put the whole text in quotes")
            before = value
        return None

    def scalar(node, column, item):
        start, end = node.start_mark.index, node.end_mark.index
        if node.style in ("'", '"'):
            for found in re.finditer("\r\n?|\n", text[start:end]) if column is not None else ():
                line = re.split("[\r\n]", text[start + found.end():], maxsplit=1)[0]
                # YAML wants the rest of a quoted text further in than the key it belongs to
                indent = len(line) - len(line.lstrip())
                if (ENTRY.match(line.strip()) and indent <= column) or (indent == column and SPACED_KEY.match(line.strip())):
                    return f"the quoted text at {_place(node.start_mark, text)}\n  is not closed and swallows: {line.strip()[:80]}"
            spoiled = LATEX.search(text[start:end]) if node.style == '"' else None
            if spoiled:
                return (f"\\{spoiled[1]} inside double quotes is not kept (\\{spoiled[1][0]} means a control character) at {_place(node.start_mark, text)}\n"
                        f"  use single quotes, or write \\\\{spoiled[1]}")
            if text[end:end + 1] == "#":
                return f"text right after the closing quote is dropped at {_place(node.end_mark, text)}\n  an earlier quote may not be closed; a comment needs a space before #"
        elif not node.value and not node.style:
            behind = re.split("[\r\n]", text[end:], maxsplit=1)[0]
            colour = COLOUR.match(behind)
            if colour:
                return f"the colour is read as a comment at {_place(node.start_mark, text)}\n  put it in quotes: \"{colour[1]}\""
            if item and re.match(r"\s*#\S", behind):
                return f"the list item is read as a comment and is empty at {_place(node.start_mark, text)}\n  put the text in quotes"
        elif not node.style and STRAY_QUOTE.search(node.value):
            return (f"the text ends with a quote that never opened at {_place(node.start_mark, text)}\n  add the quote in front, or take this one away "
                    "(when it belongs to the text, put single quotes around the whole value)")
        elif not node.style and ":" in node.value and node.tag in ("tag:yaml.org,2002:int", "tag:yaml.org,2002:float"):
            return f"{node.value} is read as a number (base 60) at {_place(node.start_mark, text)}\n  put it in quotes: \"{node.value}\""
        return None

    def walk(node, column, item=False):
        if node is None or id(node) in seen:
            return None
        seen.add(id(node))
        if isinstance(node, yaml.ScalarNode):
            return scalar(node, column, item)
        if isinstance(node, yaml.SequenceNode):
            inside = None if node.flow_style else node.start_mark.column
            return next(filter(None, (walk(part, inside, True) for part in node.value)), None)
        found = broken_keys(node)
        if found:
            return found
        for key, value in node.value:
            if node.flow_style and isinstance(value, yaml.ScalarNode) and ANOTHER_COLOUR.match(value.value):
                return f"the value holds another colour at {_place(value.start_mark, text)}\n  a quote before the comma is missing"
            found = walk(key, None) or walk(value, None if node.flow_style else key.start_mark.column)
            if found:
                return found
        return None

    return walk(yaml.compose(text, Loader=_Loader), None)


def _doubt(node, text, alone, wording):
    """Why this value may not be what was meant, or None. wording: it is a text on the slide, not a size or a switch."""
    behind = text[node.end_mark.index:]
    if node.style:
        odd = MAYBE_LATEX.search(text[node.start_mark.index:node.end_mark.index]) if node.style == '"' else None
        return (f"{odd[0]} in double quotes is read as a new line or a tab and the rest; use single quotes if it is a formula or a path"
                if odd else None)
    if not node.value:
        if re.match(r"[ \t]*#+[^\s#]", behind) or re.match(r"[ \t]*(?:\r\n?|\n)[ \t]+#+[^\s#]", behind):
            return "empty, because an unquoted # starts a comment; put the text in quotes if it is meant as the value"
        return None
    kind, raw = node.tag.rsplit(":", 1)[-1], node.value
    if kind == "str" and re.match(r"[ \t]#[^\s#!]", behind):
        return "everything after the unquoted # is dropped; put the whole text in quotes if it belongs to it"
    if wording and kind == "bool" and raw.lower() not in ("true", "false"):
        return f"{raw} is read as {raw.lower() in ('yes', 'on', 'y')}; put it in quotes if it is meant as text"
    if wording and kind in ("int", "float") and not raw.lstrip("+-").startswith("."):
        value = _Loader("").construct_object(node)
        if str(value) != raw.lstrip("+"):
            return f"{raw} is read as {value}; put it in quotes if it is meant as text"
    if kind == "str":
        if alone and "，" in raw:
            return "one item only: a full-width comma (，) does not separate items; use a half-width one if these are several"
        if MAYBE_STRAY.search(raw) and raw.count(raw[-1]) % 2:
            return "ends with a quote that never opened; fine when it belongs to the text (27\"), otherwise add the one in front"
        if re.search(r"[\r\n][ \t]*-[ \t]", text[node.start_mark.index:node.end_mark.index]):
            return "a line that starts with - is read as part of the item above, because it stands further in"
    return None


def doubtful_values(path):
    """Values YAML reads otherwise than they look, though they may be meant that way (a real remark #待補, a size 27"),
    so the caller only warns. Call it after read_spec has accepted the file."""
    text = Path(path).read_text(encoding="utf-8")
    found, seen = [], set()

    def walk(node, alone=False, wording=False):
        if node is None or id(node) in seen:
            return
        seen.add(id(node))
        if isinstance(node, yaml.ScalarNode):
            why = _doubt(node, text, alone, wording)
            if why:
                found.append(f"{why}: {_place(node.start_mark, text)}")
        elif isinstance(node, yaml.SequenceNode):
            wording = wording or any(part.tag.endswith(":str") for part in node.value)
            for part in node.value:
                walk(part, node.flow_style and len(node.value) == 1, wording)
        else:
            for key, value in node.value:
                if isinstance(key, yaml.ScalarNode) and not key.style and key.tag.endswith(":bool"):
                    found.append(f"the key {key.value} is read as true or false, not as text; put it in quotes: {_place(key.start_mark, text)}")
                walk(value, wording=isinstance(key, yaml.ScalarNode) and bool(TEXT_KEY.search(key.value)))

    walk(yaml.compose(text, Loader=_Loader))
    return found


def read_spec(path):
    """(data, None), or (None, why it cannot be read)."""
    try:
        text = Path(path).read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return None, f"{path} is not UTF-8 text: save it again as UTF-8"
    except OSError as error:
        return None, f"cannot read {path}: {error.strerror or error}"
    try:
        data = yaml.load(text, Loader=_Loader)
        lost = lost_text(text)
        return (None, f"{path}: {lost}") if lost else (data, None)
    except yaml.reader.ReaderError as error:   # it has a position but no line
        line = text.count("\n", 0, error.position) + 1
        return None, (f"{path} is not valid YAML\n"
                      f"  line {line}: the invisible character U+{error.character:04X} is not allowed; delete it")
    except yaml.MarkedYAMLError as error:
        context, begun, stop = error.context or "", error.context_mark, error.problem_mark
        if context.startswith("found duplicate anchor"):   # the problem only says "second occurrence"
            why, context = context.split(";")[0], "the same anchor"
        else:
            why = f"{context} {error.problem}" if context.startswith("expected") else error.problem
        out = [f"{path} is not valid YAML: {why}"]
        if stop:
            out.append(f"stopped at {_place(stop, text)}")
        if begun and not context.startswith("expected") and (not stop or begun.line != stop.line):
            out.append(f"{context}, begun at {_place(begun, text)}")
            if context.startswith("while parsing a block"):
                out.append("look at the line it stopped at, then upwards to where that block begins: "
                           "a quote that is never closed can be many lines above")
        elif stop:
            out.append("the mistake is on that line or just above it")
        return None, "\n  ".join(out + [HINT])
    except RecursionError:
        return None, f"{path} is nested too deeply to read"
AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_SPEC_YAML_PY_D602488380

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
Local changes (2026-12-21):
- a slide may carry visual_intent instead of visual (specs handed over from soil-general-deck or soil-html-deck);
- source_refs must be a list of IDs that exist in the root sources mapping with a location (same rule as
  soil-general-deck's validate_core.py);
- a semantic_structure outside the 11 values shared by the three SOIL deck skills is a warning (exit 0):
  this deck does not route on it, but soil-html-deck rejects it if the plan is turned into HTML later.
Local changes (2026-12-21 review):
- layout must be a mapping with an id from the 12 shared layouts (a string or a missing id used to skip
  both the layout check and the repeat check);
- required page fields must have content, not just a key ("" / null / {} fail); speaker_only may be empty;
- output must name an image file (.png/.jpg/.jpeg/.webp);
- a malformed spec (slides: null, design_system as text, slide_count as text) is reported, not a crash;
- baked: the words to be drawn into one image (visible_text) may not exceed 20 characters (a Latin letter or
  digit counts half, punctuation is not counted). Longer text is shortened or the deck goes plate, because
  image engines get long Chinese wrong (idea from mathruffian-dot/codex-presentation-skills image-poster-deck).
Local changes (2026-12-21 second review):
- deck.output_mode must be written (a plate spec without it used to be packed as baked, every word lost);
- schema_version must be soil_image_deck_v2 (pack_pptx.py refuses anything else after the images are made);
- output must be a text path.
Local changes (2026-12-21 final review):
- deck must be a non-empty mapping when it is there, and output_mode is required whatever deck holds;
- baked pages may not carry overlay_blocks (that text would be dropped by pack_pptx.py);
- visual or visual_intent: either one with content is enough;
- design_system.palette must be a mapping.
Local changes (2026-12-26):
- a spec that cannot be read (broken YAML, not UTF-8, missing) is INVALID with the line to fix, not a traceback
  (spec_yaml.py); so is text YAML drops without a word (a colour with no closing quote hides the next key);
- a palette colour that is a number or an incomplete #code is an error.
"""
import argparse
from pathlib import Path
import re
import sys
import unicodedata

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from spec_yaml import read_spec, doubtful_values
except ImportError as error:
    raise SystemExit(f"PyYAML is required: run this with python-tools-python, or pip install PyYAML ({error})")


ALLOWED_PHASES = {"hook", "attention", "action"}
ALLOWED_LAYOUTS = {
    "cover_hero", "question_focus", "misconception_dual", "comparison_split",
    "process_timeline", "classification_grid", "case_scene_analysis",
    "relationship_map", "data_focus", "summary_three", "action_next_step",
    "section_divider",
}
# Shared with soil-general-deck/scripts/deck_checks.py SEMANTIC_STRUCTURES (tests compare them when installed).
SEMANTIC_STRUCTURES = (
    "focus", "contrast", "sequence", "classification", "causality", "hierarchy",
    "scenario", "data", "decision", "practice", "synthesis",
)
OLD_SEMANTIC = {"comparison": "contrast", "process": "sequence", "case": "scenario", "summary": "synthesis",
                "action": "decision or practice"}
SCHEMA_VERSION = "soil_image_deck_v2"
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}
BAKED_TEXT_LIMIT = 20
CONTENT_KEYS = ("role", "learning_task", "core_point", "semantic_structure", "visible_text", "output")
DECK_ENUMS = {
    "output_mode": {"baked", "plate"},
    "planning_mode": {"quick", "yaml_spec"},
    "generation_strategy": {"sequential", "subagents"},
    "style_lock": {"none", "golden_sample"},
}


def _has_content(value) -> bool:
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (dict, list)):
        return any(_has_content(item) for item in (value.values() if isinstance(value, dict) else value))
    return value is not None and not isinstance(value, bool)


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _strings(item)
    elif isinstance(value, (int, float)) and not isinstance(value, bool):
        yield str(value)


def drawn_length(visible_text) -> float:
    """Characters an image engine has to draw: a Chinese character 1, a Latin letter or digit 0.5,
    spaces and punctuation 0."""
    total = 0.0
    for text in _strings(visible_text):
        for ch in text:
            if ch.isspace() or unicodedata.category(ch).startswith("P"):
                continue
            total += 1.0 if unicodedata.east_asian_width(ch) in ("W", "F") else 0.5
    return total


def _mapping(data, key, errors):
    value = data.get(key) if isinstance(data, dict) else None
    if value is None:
        return {}
    if not isinstance(value, dict):
        errors.append(f"root: {key} must be a mapping, not {type(value).__name__}")
        return {}
    return value


def palette_errors(palette):
    """A colour may be described in words (暖米白, "#F5F1E8 暖米白"); a code must be a complete one."""
    errors = []
    for name, value in (palette.items() if isinstance(palette, dict) else ()):
        code = re.match(r"\s*#([0-9A-Za-z]*)", value) if isinstance(value, str) else None
        if value is None or value == "":
            errors.append(f"design_system.palette.{name} is empty: write the colour in quotes, such as \"#173042\" (an unquoted # starts a comment)")
        elif isinstance(value, (int, float)) and not isinstance(value, bool):
            errors.append(f"design_system.palette.{name} is the number {value}: write the colour in quotes, such as \"#173042\"")
        elif code and not re.fullmatch(r"[0-9A-Fa-f]{3,4}|[0-9A-Fa-f]{6}|[0-9A-Fa-f]{8}", code[1]):
            errors.append(f"design_system.palette.{name} is {value!r}, not a complete colour code such as \"#173042\"")
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--spec", required=True)
    args = parser.parse_args(argv)
    path = Path(args.spec)
    data, problem = read_spec(path)
    if problem:
        print(f"INVALID\n- {problem}")
        return 1
    errors = []
    warnings = []

    required_root = ("schema_version", "deck", "canvas", "soil_flow", "design_system", "layout_router", "slides", "validation")
    for key in required_root:
        if not isinstance(data, dict) or key not in data:
            errors.append(f"root: missing {key}")
    if isinstance(data, dict) and "schema_version" in data and data["schema_version"] != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION}, not {data['schema_version']!r}")
    deck = _mapping(data, "deck", errors)
    design = _mapping(data, "design_system", errors)
    rhythm = _mapping(data, "rhythm_policy", errors)
    sources = data.get("sources") if isinstance(data, dict) else None
    if sources is None:
        sources = {}
    elif not isinstance(sources, dict):
        errors.append("root: sources must be a mapping of source ID to {location: ...}")
        sources = {}

    slides = data.get("slides") if isinstance(data, dict) else None
    if not isinstance(slides, list) or not slides:
        errors.append("root: slides must be a non-empty list")
        slides = slides if isinstance(slides, list) else []
    if isinstance(data, dict) and "deck" in data and (data["deck"] is None or data["deck"] == {}):
        errors.append("root: deck must be a non-empty mapping (output_mode and the other deck settings)")
    if isinstance(data, dict) and "output_mode" not in deck:
        errors.append("deck.output_mode is required: baked (text drawn into the image) or plate (editable text on top)")
    baked = deck.get("output_mode") == "baked"
    pages = []
    layout_ids = []
    for index, slide in enumerate(slides, 1):
        where = f"slides[{index}]"
        if not isinstance(slide, dict):
            errors.append(f"{where}: must be a mapping of page fields")
            layout_ids.append(None)
            continue
        for key in ("page", "soil_phase", "role", "learning_task", "core_point", "semantic_structure", "layout", "visible_text", "speaker_only", "output"):
            if key not in slide:
                errors.append(f"{where}: missing {key}")
        for key in CONTENT_KEYS:
            if key in slide and not _has_content(slide[key]):
                errors.append(f"{where}: {key} is empty")
        if "visual" not in slide and "visual_intent" not in slide:
            errors.append(f"{where}: missing visual (or visual_intent)")
        elif not (_has_content(slide.get("visual")) or _has_content(slide.get("visual_intent"))):
            errors.append(f"{where}: visual is empty")
        output = slide.get("output")
        if "output" in slide and output is not None and not isinstance(output, str):
            errors.append(f"{where}: output must be a file path written as text, not {output!r}")
        elif isinstance(output, str) and output.strip() and Path(output).suffix.lower() not in IMAGE_SUFFIXES:
            errors.append(f"{where}: output {output!r} must be an image file ({', '.join(sorted(IMAGE_SUFFIXES))})")
        semantic = slide.get("semantic_structure")
        if "semantic_structure" in slide and semantic not in SEMANTIC_STRUCTURES:
            hint = f"; the shared value is {OLD_SEMANTIC[semantic]}" if isinstance(semantic, str) and semantic in OLD_SEMANTIC else ""
            warnings.append(f"{where}: semantic_structure {semantic!r} is not one of the shared values "
                            f"({', '.join(SEMANTIC_STRUCTURES)}){hint}")
        refs = slide.get("source_refs")
        refs = [] if refs is None else refs
        if not isinstance(refs, list) or not all(isinstance(ref, str) for ref in refs):
            errors.append(f"{where}: source_refs must be a list of source IDs")
        else:
            for ref in refs:
                entry = sources.get(ref)
                if not isinstance(entry, dict) or not str(entry.get("location") or "").strip():
                    errors.append(f"{where}: source {ref!r} needs an entry with a location in the root sources")
        pages.append(slide.get("page"))
        if not isinstance(slide.get("soil_phase"), str) or slide["soil_phase"] not in ALLOWED_PHASES:
            errors.append(f"{where}: invalid soil_phase")
        layout = slide.get("layout")
        layout_id = layout.get("id") if isinstance(layout, dict) else None
        if "layout" in slide and not isinstance(layout, dict):
            errors.append(f"{where}: layout must be a mapping such as {{id: question_focus, variant: ...}}, not {layout!r}")
        elif isinstance(layout, dict) and not layout_id:
            errors.append(f"{where}: layout needs an id")
        elif isinstance(layout, dict) and (not isinstance(layout_id, str) or layout_id not in ALLOWED_LAYOUTS):
            errors.append(f"{where}: unsupported layout id {layout_id}")
        layout_ids.append(layout_id if isinstance(layout_id, str) else None)
        if baked and "visible_text" in slide:
            length = drawn_length(slide["visible_text"])
            if length > BAKED_TEXT_LIMIT:
                errors.append(f"{where}: baked visible_text has {length:g} characters to draw (limit {BAKED_TEXT_LIMIT}); "
                              "shorten it, move the rest to speaker_only, or use plate")

    try:
        duplicate_pages = len(pages) != len(set(pages))
    except TypeError:
        duplicate_pages = False
        errors.append("slides: page must be a number")
    if duplicate_pages:
        errors.append("slides: duplicate page numbers")
    if pages and pages != list(range(1, len(pages) + 1)):
        errors.append("slides: page numbers must be sequential from 1")

    expected = deck.get("slide_count")
    if expected is not None:
        if isinstance(expected, bool) or not isinstance(expected, int):
            errors.append(f"deck.slide_count must be an integer, not {expected!r}")
        elif expected != len(slides):
            errors.append(f"deck.slide_count={expected}, but slides has {len(slides)} entries")

    if "palette" in design and not isinstance(design["palette"], dict):
        errors.append("design_system.palette must be a mapping of colour name to #RRGGBB")
    errors += palette_errors(design.get("palette"))
    typography = design.get("typography") if isinstance(design.get("typography"), dict) else {}
    font_feel = typography.get("font_feel", "")
    if not any(token in str(font_feel).lower() for token in ("圓", "round")):
        errors.append("design_system.typography.font_feel must require rounded typography")

    phases = {slide["soil_phase"] for slide in slides if isinstance(slide, dict) and isinstance(slide.get("soil_phase"), str)}
    if slides and not ALLOWED_PHASES <= phases:
        errors.append("slides must include hook, attention, and action phases")

    for key, allowed in DECK_ENUMS.items():
        if key in deck and (not isinstance(deck[key], str) or deck[key] not in allowed):
            errors.append(f"deck.{key} must be one of {', '.join(sorted(allowed))}")
    if deck.get("style_lock", "golden_sample") == "golden_sample" and not str(design.get("style_reference") or "").strip():
        errors.append("style_lock golden_sample needs design_system.style_reference (the approved sample's path)")

    names = [Path(str(slide.get("output"))).name for slide in slides if isinstance(slide, dict) and slide.get("output")]
    if len(names) != len(set(names)):
        errors.append("slides: output file names must be unique")

    limit = rhythm.get("max_same_layout_in_row", 2)
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        errors.append("rhythm_policy.max_same_layout_in_row must be a positive integer")
        limit = 2
    run, previous = 0, None
    for page_index, layout_id in enumerate(layout_ids, 1):
        run = run + 1 if layout_id is not None and layout_id == previous else 1
        previous = layout_id
        if run > limit:
            errors.append(f"page {page_index}: layout {layout_id} repeats more than {limit} times in a row")

    if baked:
        for slide in slides:
            if isinstance(slide, dict) and slide.get("overlay_blocks"):
                errors.append(f"page {slide.get('page')}: baked pages cannot carry overlay_blocks (pack_pptx.py refuses "
                              "them, that text would be lost); remove them, or switch the spec to plate and redraw "
                              "text-free plates")

    if deck.get("output_mode") == "plate":
        for slide in slides:
            if isinstance(slide, dict) and (not isinstance(slide.get("overlay_blocks"), list) or not slide["overlay_blocks"]):
                errors.append(f"page {slide.get('page')}: plate mode needs a non-empty overlay_blocks list")

    for warning in warnings + doubtful_values(path):
        print(f"WARN {warning}")
    if errors:
        print("INVALID")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"VALID: {path} ({len(slides)} SOIL slides)")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):   # a console that cannot show a character still gets the line number
        sys.stdout.reconfigure(errors="backslashreplace")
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
Local changes (2026-12-21):
- style_lock golden_sample: every page other than the sample itself must have an AI image record
  (<image>.ai.json, image-generator's ai-image-record-v1) whose references include the current sample,
  matched by sha256. Writing style_reference into the YAML alone does not send the sample to the engine;
  this is how the deck proves each page was drawn with it. --allow-missing-style-ref turns these into
  warnings for a route that cannot take a reference image (local Qwen, after the user agreed).
- (2026-12-21 review) the record must belong to the image as it is now: its image name and sha256 must match,
  otherwise the record is stale (the picture was redrawn without rewriting the record) and fails. A wrong name
  and a wrong sha256 are reported separately (a renamed picture keeps its sha256 but needs a new record).
- (2026-12-21 second review) an output that is not a text path is reported instead of crashing.
- (2026-12-21 final review) a spec that is not a mapping is INVALID; only one page may be the golden sample
  itself (same sha256), every further page with that picture is reported as a duplicate.
- (2026-12-26) so is a spec that cannot be read; the message names the line to fix (spec_yaml.py).
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from spec_yaml import read_spec
    from PIL import Image
except ImportError as error:
    raise SystemExit(f"PyYAML and Pillow are required: run this with python-tools-python, or pip install PyYAML Pillow ({error})")

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def find_reference(value, spec_path, folder):
    """The golden sample file: as written, then relative to the spec, the working folder, the images folder."""
    given = Path(str(value)).expanduser()
    candidates = [given] if given.is_absolute() else [spec_path.parent / given, Path.cwd() / given, folder / given.name]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


def style_reference_problems(spec, spec_path, folder, names):
    """Pages whose AI record does not show the current golden sample among its reference images."""
    deck = spec.get("deck") if isinstance(spec.get("deck"), dict) else {}
    if deck.get("style_lock", "golden_sample") != "golden_sample":
        return []
    design = spec.get("design_system") if isinstance(spec.get("design_system"), dict) else {}
    value = str(design.get("style_reference") or "").strip()
    if not value:
        return ["style_lock golden_sample needs design_system.style_reference (the approved sample's path)"]
    sample = find_reference(value, spec_path, folder)
    if sample is None:
        return [f"golden sample not found: {value} (checked next to the spec, the working folder and the images folder)"]
    sample_sha = sha256(sample)
    problems = []
    # The sample may sit in the deck (one of the pages) or elsewhere; either way only one page may be that picture.
    sample_pages = 1 if any((folder / name).resolve() == sample.resolve() for name in names) else 0
    for name in names:
        image = folder / name
        if not image.is_file():
            continue
        image_sha = sha256(image)
        if image.resolve() == sample.resolve():
            continue
        if image_sha == sample_sha:
            if sample_pages == 0:
                sample_pages = 1  # the first page holding the sample picture is the sample
            else:
                problems.append(f"{name}: the same picture as the golden sample {sample.name} (a duplicate page)")
            continue
        record = folder / f"{name}.ai.json"
        if not record.is_file():
            problems.append(f"{name}: no AI image record ({record.name}), so nothing shows the golden sample was attached")
            continue
        try:
            data = json.loads(record.read_text(encoding="utf-8"))
            refs = data.get("references") or []
        except (ValueError, AttributeError):
            problems.append(f"{name}: {record.name} is not a valid record")
            continue
        if data.get("image") != name:
            problems.append(f"{name}: the record names {data.get('image')!r}, not {name!r}; after renaming a picture, "
                            "rewrite its record (image-generator ai_image_record.py write)")
        if data.get("sha256") != image_sha:
            problems.append(f"{name}: the record is stale (its sha256 belongs to another picture); "
                            "the picture was redrawn or replaced without rewriting its record")
        if data.get("image") != name or data.get("sha256") != image_sha:
            continue
        if not isinstance(refs, list):
            refs = []
        shas = {ref.get("sha256") for ref in refs if isinstance(ref, dict)}
        files = {Path(str(ref.get("file", ""))).name for ref in refs if isinstance(ref, dict)}
        if sample_sha in shas:
            continue
        if sample.name in files:
            problems.append(f"{name}: drawn with an older version of the golden sample {sample.name}; redraw it with the current sample")
        else:
            problems.append(f"{name}: the golden sample {sample.name} was not attached as a reference image")
    return problems


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--spec", required=True)
    parser.add_argument("--images-dir", required=True)
    parser.add_argument("--ratio-tolerance", type=float, default=0.01)
    parser.add_argument("--allow-missing-style-ref", action="store_true",
                        help="golden-sample problems become warnings (only for an engine that cannot take a "
                             "reference image, after the user agreed; say so in the delivery report)")
    args = parser.parse_args(argv)
    spec_path = Path(args.spec)
    spec, problem = read_spec(spec_path)
    if problem:
        print(f"INVALID\n- {problem}")
        return 1
    if not isinstance(spec, dict):
        print(f"INVALID\n- {spec_path} is not a YAML mapping (run validate_spec.py first)")
        return 1
    folder = Path(args.images_dir)
    errors = []
    if not folder.is_dir():
        print(f"INVALID\n- images folder not found: {folder}")
        return 1

    expected_names = []
    for index, slide in enumerate(spec.get("slides") or [], 1):
        if not isinstance(slide, dict) or not isinstance(slide.get("output"), str) or not slide["output"].strip():
            errors.append(f"slides[{index}]: output must be a file path written as text (run validate_spec.py first)")
            continue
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

    style_problems = style_reference_problems(spec, spec_path, folder, expected_names)
    if args.allow_missing_style_ref:
        for problem in style_problems:
            print(f"WARN {problem} (allowed by --allow-missing-style-ref; report it)")
    else:
        errors += style_problems

    if errors:
        print("INVALID")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"VALID: exactly the {len(expected_names)} planned images exist and match the target ratio"
          + ("" if style_problems or (spec.get("deck") if isinstance(spec.get("deck"), dict) else {}).get(
              "style_lock", "golden_sample") != "golden_sample"
             else "; every page other than the golden sample was drawn with it"))
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):   # a console that cannot show a character still gets the line number
        sys.stdout.reconfigure(errors="backslashreplace")
    sys.exit(main())
AGENT_LAZYPACK_SOIL_IMAGE_DECK_SCRIPTS_VERIFY_IMAGES_PY_D0F52176BC

# soil-image-deck/tests/test_scripts.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-image-deck/tests/test_scripts.py")"
cat > "{{SYNC_ROOT}}/skills/soil-image-deck/tests/test_scripts.py" <<'AGENT_LAZYPACK_SOIL_IMAGE_DECK_TESTS_TEST_SCRIPTS_PY_77D9A7B274'
"""Tests for the soil-image-deck scripts. Run with the shared runtime (it has python-pptx):

    python-tools-python -m unittest discover -s tests
    RUN_RENDER_TEST=1 python-tools-python -m unittest discover -s tests   # also converts with LibreOffice

Under a Python without python-pptx the packing and render tests are skipped, the rest still run.
"""
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

import yaml
from PIL import Image

SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module  # render_check's "from pack_pptx import ..." then shares PACK, so one patch covers both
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
# Names the review found being matched the wrong way round (installed name inside the spec name).
NEAR_FAMILIES = [["PingFang TC"], ["Noto Sans TC"], ["Heiti TC"], ["Arial"], ["Yuanti SC", "圓體-簡"],
                 ["Yuanti TC", "圓體-繁"], ["jf open 粉圓 2.1"], ["Arial Rounded MT Bold"]]
EVERYTHING = None  # coverage stub: unreadable font table


def no_table(_font):
    return EVERYTHING


@contextlib.contextmanager
def font_sources(fc=mock.DEFAULT, files=mock.DEFAULT, tools=None):
    """Replace where fonts are listed: fc (fc-list faces, None = no fontconfig), files (faces read from font files),
    tools (whether fontTools is there for render_check). The font caches are cleared before and after."""
    with contextlib.ExitStack() as stack:
        if fc is not mock.DEFAULT:
            stack.enter_context(mock.patch.object(PACK, "_faces_from_fc_list", return_value=fc))
        if files is not mock.DEFAULT:
            stack.enter_context(mock.patch.object(PACK, "_faces_from_files", return_value=files))
        if tools is not None:
            stack.enter_context(mock.patch.object(RENDER, "fonttools_available", return_value=tools))
        PACK.clear_font_caches()
        try:
            yield
        finally:
            PACK.clear_font_caches()


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_record(image, refs=()):
    """A minimal ai-image-record-v1 sidecar like image-generator writes (only the fields read here)."""
    record = {"schema": "ai-image-record-v1", "image": image.name, "sha256": digest(image),
              "references": [{"file": Path(ref).name, "sha256": digest(ref)} for ref in refs]}
    Path(f"{image}.ai.json").write_text(json.dumps(record), encoding="utf-8")


def quiet(function, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        result = function(*args, **kwargs)
    return result, out.getvalue()


def exit_message(test, function, *args, **kwargs):
    """Run function, require SystemExit, return its message."""
    with test.assertRaises(SystemExit) as caught:
        quiet(function, *args, **kwargs)
    return str(caught.exception)


# How a hand-written spec breaks: (what replaces page 1's core_point line, what the message must name; {n} is that line).
BROKEN_YAML = (
    ("      core_point: 光: 折射的方向", "stopped at line {n}, column 18: core_point: 光: 折射的方向"),
    ('      core_point: [一, 二', "while parsing a flow sequence, begun at line {n}, column 17: core_point: [一, 二"),
    ('      core_point: "沒有關引號', "stopped at line {after}, "),
    ("\t core_point: 光", "stopped at line {n}, column 1"),
    ("      core_point 光", "while scanning a simple key, begun at line {n}, column "),
    ("      core_point: 2026-02-30", "stopped at line {n}, column "),
    ("      core_point: 光\x07", "line {n}: the invisible character U+0007"),
    ("      core_point: {{重點}}", "stopped at line {n}, column "),
    ("      core_point: !!bool 對", "this value cannot be read as bool"),
    ("      core_point: [&a 1, &a 2]", "found duplicate anchor 'a'"),
    ("---", "expected a single document in the stream but found another document"),
)


def broken_specs(template):
    """(file bytes, the text its message must contain) for every way in BROKEN_YAML, a non-UTF-8 file and endless nesting."""
    lines = template.read_text(encoding="utf-8").splitlines()
    at = next(index for index, line in enumerate(lines) if "core_point:" in line)
    indent = lines[at][:len(lines[at]) - len(lines[at].lstrip())]
    for line, wanted in BROKEN_YAML:
        line = indent + line.strip(" ") if line.startswith("  ") else line
        text = "\n".join(lines[:at] + [line] + lines[at + 1:])
        yield text.encode("utf-8"), wanted.replace("{n}", str(at + 1)).replace("{after}", str(at + 2)).replace("column 18", f"column {len(indent) + 14}").replace("column 17", f"column {len(indent) + 13}")
    yield "標題: 中文".encode("big5"), "is not UTF-8 text"
    yield b"[" * 5000, "nested too deeply"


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
                {"type": "title", "text": slide["visible_text"]["title"], "x": 0.8, "y": 0.5, "w": 11.5, "h": 1.8},
                {"type": "body", "text": "一句說明", "x": 0.8, "y": 2.6, "w": 6, "h": 0.8},
            ]
        return spec


class ValidateSpecTests(DeckCase):
    def _validate_quiet(self, spec):
        return quiet(self._validate, spec)

    def test_template_is_valid(self):
        code, out = self._validate_quiet(self.spec)
        self.assertEqual(code, 0, out)

    # 2026-12-26: broken YAML used to end in a traceback
    def test_unreadable_spec_names_the_line_to_fix(self):
        path = self.root / "broken.yaml"
        for data, wanted in broken_specs(SKILL / "assets" / "soil-spec-template.yaml"):
            path.write_bytes(data)
            for main, extra in ((VALIDATE.main, []), (VERIFY.main, ["--images-dir", str(self.images)])):
                with self.subTest(wanted=wanted, main=main.__module__):
                    code, out = quiet(main, ["--spec", str(path), *extra])
                    self.assertEqual(code, 1)
                    self.assertTrue(out.startswith("INVALID\n- "), out)
                    self.assertIn(wanted, out)
        # a quote closed only by a later one: the block it began in is named, not just the line where reading stopped
        path.write_text("slides:\n  - page: 1\n    core_point: '光\n    role: hook\n    title: 折射\n    note: 'x'\n", encoding="utf-8")
        out = quiet(VALIDATE.main, ["--spec", str(path)])[1]
        self.assertIn("stopped at line 6, ", out)
        self.assertIn("while parsing a block mapping, begun at line 2, ", out)
        # U+2028 is a line end for PyYAML, not for editors
        path.write_text('a: "一\u2028二"\nb: c: d\n', encoding="utf-8")
        out = quiet(VALIDATE.main, ["--spec", str(path)])[1]
        self.assertIn("stopped at line 2, column 5: b: c: d", out)
        self.assertIn("on that line or just above it", out)
        # a Windows console that cannot show a character still gets the line number
        path.write_text("a: 💬: b\n", encoding="utf-8")
        for script, extra in (("validate_spec.py", []), ("verify_images.py", ["--images-dir", str(self.images)])):
            result = subprocess.run([sys.executable, str(SCRIPTS / script), "--spec", str(path), *extra], capture_output=True,
                                    env={**os.environ, "PYTHONIOENCODING": "cp950"})
            self.assertEqual((result.returncode, result.stderr), (1, b""))
            self.assertIn(b"stopped at line 1, ", result.stdout)
        path.unlink()
        self.assertIn("cannot read", quiet(VALIDATE.main, ["--spec", str(path)])[1])

    # 2026-12-26: PyYAML reads these without a word; the key or the colour was simply gone and the spec was VALID
    def test_text_that_yaml_drops_is_reported(self):
        path = self.root / "lost.yaml"
        template = (SKILL / "assets" / "soil-spec-template.yaml").read_text(encoding="utf-8")
        for old, new, wanted in (
                ('background: "#F5F1E8"', 'background: "#F5F1E8', 'is not closed and swallows: primary: "#176B87"'),
                ('primary: "#176B87"', "primary: '#176B87", "INVALID"),
                ('background: "#F5F1E8"', "background: #F5F1E8", 'put it in quotes: "#F5F1E8"'),
                ('text: "#173042"', 'text: ""#173042', "a comment needs a space before #"),
                ('text: "#173042"', "text: 173042", "design_system.palette.text is the number 173042"),
                ('text: "#173042"', "text: #333", "palette.text is empty"), ('text: "#173042"', "text: #173042FF", 'put it in quotes: "#173042FF"'),
                ('text: "#173042"', "text: null", "palette.text is empty"), ('text: "#173042"', "text: #深藍", "palette.text is empty"),
                ('target_ratio: "16:9"', "target_ratio: 16:9", 'put it in quotes: "16:9"'),
                ('text: "#173042"', 'text: 深藍"', "the text ends with a quote that never opened"),
                ('text: "#173042"', 'text: "#173042\n    主 色: "#176B87"', 'is not closed and swallows: 主 色: "#176B87"'),
                ('text: "#173042"', 'text: "#17304"', "not a complete colour code")):
            with self.subTest(new=new):
                self.assertEqual(template.count(old), 1)
                path.write_text(template.replace(old, new), encoding="utf-8")
                code, out = quiet(VALIDATE.main, ["--spec", str(path)])
                self.assertEqual(code, 1, out)
                self.assertIn(wanted, out)
        for old, new in (('text: "#173042"', 'text: "深藍（#173042）"'), ('text: "#173042"', 'text: "#173042" # 內文'), ('text: "#173042"', "text: '#173042FF'"), ('text: "#173042"', 'text: "深藍\n      備註: 內文用"'),
                         ('text: "#173042"', 'text: "#173042 深藍"'), ('text: "#173042"', 'text: "#173042（深藍）"'), ('text: "#173042"', 'text: "#173042, #FFFFFF"'), ('text: "#173042"', 'text: "#FFF8"'),
                         ('text: "#173042"', 'text: "深\u2028藍"'), ('text: "#173042"', 'text: "深\u0085藍"'),
                         ("palette:", "palette: # #F5F1E8 系列"), ("palette:", "palette: #F5F1E8")):
            with self.subTest(new=new):
                path.write_text(template.replace(old, new), encoding="utf-8")
                self.assertEqual(quiet(VALIDATE.main, ["--spec", str(path)])[0], 0)

    def test_an_unquoted_hash_is_a_reminder(self):
        path = self.root / "hash.yaml"
        template = (SKILL / "assets" / "soil-spec-template.yaml").read_text(encoding="utf-8")
        for new, count in (("deck:\n  note: #1 重點", 1), ("deck:\n  note: # 待補", 0), ("deck:  # 說明", 0), ("deck:\n  note: '#1 重點'", 0)):
            path.write_text(template.replace("deck:", new, 1), encoding="utf-8")
            code, out = quiet(VALIDATE.main, ["--spec", str(path)])
            self.assertEqual((code, out.count("an unquoted # starts a comment")), (0, count), new)

    def test_text_yaml_would_change_is_blocked_or_pointed_out(self):
        spec_yaml, path = sys.modules["spec_yaml"], self.root / "slip.yaml"

        def result(text):
            path.write_text(text, encoding="utf-8")
            problem = spec_yaml.read_spec(path)[1]
            return "blocked" if problem else "warned" if spec_yaml.doubtful_values(path) else "fine"

        for wanted, texts in (
                ("blocked", ("p: {a: \"#173042, 主 色: '#176B87'\"}\n", 's: {title: Hello, world}\n', 's: {title:設計}\n', 's: {left:6, right:6}\n', 's: {title :"設計"}\n',
                             'a: "\\Phi 與 \\ell"\n', 'a: "\\varphi"\n', 'a: "a \\nmid b"\n', 'a: "\\arctan x"\n', 'a: 1\nb: 2\na: 3\n', 's:\n- {title:"設計", b: 1}\n', '底 色: "暖米白\n主 色: 深藍"\n', 'a: "\\theta"\n', 'a: "3 \\times 4"\n',
                             'a: "\\frac{1}{2}"\n', 'a: "\\right)"\n')),
                ("warned", ('a: 重點 #1 光\n', 'a: ##標題\n', 'a:\n  #1 重點\nb: 1\n', 'title: NO\n', 'title: on\n', 'title: 3.10\n', 'title: 007\n', 'a: [甲, 3.10]\n', 'NO: x\n', 'a: "C:\\new"\n', 'a: "x \\neq y"\n', 'a: 約 5cm"\n', "a: Close with…'\n", 'a: [骨架，版型，內容]\n',
                            'a: Q3 2026"\n', 'a: 27"\n', 'a: 寬 5½"\n', 'a: 尺寸 N"\n', 'a: 鍵盤上的 "\n', "a: 折射'\n", 'a:\n- 甲\n  - 乙\n')),
                ("fine", ("a: '\\theta'\n", 'a: \\theta\n', 'a: "\\\\theta"\n', 'a: "第一行\\n第二行"\n', 'a: "\\nto be"\n', 'a: true\n', 'a: 3.5\n', 'x: 0.50\nbold: yes\nbox: [0.50, 1.20]\n', 'a: "Steps:\\nopen the box"\n', 'a: "step one\\vline two"\n', 'a: "one\\Ltwo"\n', 'show: on    #預設\n', 'a: "聯絡\\n電話"\n', '1: a\n"1": b\n', 'p: "#F5F1E8, hover: #EEE8DC"\n', 's: {a: , b: 1}\n', 's: {title: "Hello, world"}\n', 'a: 2026-12-26\n', 'a: 重點 # 說明\n',
                          'a: ["骨架，版型"]\n', "a: students'\n", 'a: "第一行\n  主 色: 深藍"\n', 'a: "3.10"\n', 'a: &x {c: 1}\nb:\n  <<: *x\n  c: 2\n', 'a:\n#待辦\nb: 1\n'))):
            for text in texts:
                with self.subTest(text=text):
                    self.assertEqual(result(text), wanted)

    def test_a_palette_colour_may_be_described_with_others(self):
        path = self.root / "palette.yaml"
        template = (SKILL / "assets" / "soil-spec-template.yaml").read_text(encoding="utf-8")
        for text in ("漸層，起點: #F5F1E8，終點: #FFFFFF", "暖米白, 點綴: #F4A261", "light: #FFF, dark: #111"):
            path.write_text(template.replace('text: "#173042"', f'text: "{text}"'), encoding="utf-8")
            code, out = quiet(VALIDATE.main, ["--spec", str(path)])
            self.assertEqual(code, 0, out)

    def test_lost_text_leaves_correct_yaml_alone(self):
        read = sys.modules["spec_yaml"].read_spec
        path = self.root / "fine.yaml"
        for text in ('a: "第一行\n  第二行: 說明"\nb: 1\n', 'a: "注意\n    重點: 要寫\n    - 列點"\n', 'a: |\n  x: "y\n  #F5F1E8\n', "a: >\n  k: v\n", 'a: "x" # note\nb: # 說明\n  c: 1\n', "a:\nb: ~\n", "a: # 還沒定\n",
                     'a: ["#111111", "#222222"]\nb: {c: "x: y"}\n', 'a: [\n"x: 1",\n"b"\n]\n', 'a: "C#: 語言"\nb: x#y\n', "a: 主色 #F5F1E8\n", 'a: "上\u2028下"\nb: "x: y"\n', "a: #待補\nb: 1\n", 'a: 寬 5"\nb: 他說"好"\n', "a: 老師說: 好\n".replace(": 好", "：好"), "a: #123 之後補\nb: #add 之後\n", 't: "12:30"\nu: 2026-12-26 12:30:00\n', "c:\n  - # 說明\n    x: 1\n", 'a: &x {c: "#111111"}\nb: *x\nd:\n  <<: *x\n', 'a: "第一行\n第二行"\n', "", "- a\n"):
            path.write_text(text, encoding="utf-8")
            self.assertEqual(read(path), (yaml.safe_load(text), None), text)
        for text in ("s:\n  - t: '甲\n  - t: '乙'\n".replace("'乙'", "乙'"), 'c:\n  - "#F5F1E8\n  - "#176B87"\n', "c:\n  - #F5F1E8\n", "c:\n  - #不要未指定文字\n  - b\n", "t: 12:30\n", 'a: 深藍"\n', 'a: "光\nb: 折射"\n'):
            path.write_text(text, encoding="utf-8")
            self.assertIsNotNone(read(path)[1], text)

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
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("deck.planning_mode must be one of", out)

    def test_template_has_no_warnings(self):
        self.assertNotIn("WARN", self._validate_quiet(self.spec)[1])

    def test_visual_intent_counts_as_visual(self):
        spec = copy.deepcopy(self.spec)
        brief = spec["slides"][0].pop("visual")
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("missing visual", out)
        spec["slides"][0]["visual_intent"] = {"mode": "plate", "brief": brief}
        self.assertEqual(self._validate_quiet(spec)[0], 0)

    def test_old_semantic_value_only_warns(self):
        spec = copy.deepcopy(self.spec)
        spec["slides"][2]["semantic_structure"] = "action"
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 0)
        self.assertIn("WARN", out)
        self.assertIn("decision or practice", out)
        spec["slides"][2]["semantic_structure"] = {"not": "a string"}
        self.assertEqual(self._validate_quiet(spec)[0], 0)

    def test_source_refs_need_a_located_source(self):
        spec = copy.deepcopy(self.spec)
        spec["slides"][1]["source_refs"] = ["S1"]
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("'S1'", out)
        spec["sources"] = {"S1": {"location": ""}}
        self.assertEqual(self._validate_quiet(spec)[0], 1)
        spec["sources"] = {"S1": {"location": "textbook vol. 3 p.42"}}
        self.assertEqual(self._validate_quiet(spec)[0], 0)
        spec["slides"][1]["source_refs"] = "S1"
        self.assertEqual(self._validate_quiet(spec)[0], 1)
        spec["slides"][1]["source_refs"] = None  # null means none
        self.assertEqual(self._validate_quiet(spec)[0], 0)

    def test_semantic_values_match_soil_general_deck(self):
        shared = SKILL.parent / "soil-general-deck" / "scripts" / "deck_checks.py"
        if not shared.is_file():
            self.skipTest("soil-general-deck not installed next to this skill")
        import ast
        tree = ast.parse(shared.read_text(encoding="utf-8"))
        values = next(ast.literal_eval(node.value) for node in tree.body if isinstance(node, ast.Assign)
                      and any(getattr(target, "id", None) == "SEMANTIC_STRUCTURES" for target in node.targets))
        self.assertEqual(tuple(values), VALIDATE.SEMANTIC_STRUCTURES)

    # review #8
    def test_layout_must_be_a_mapping_with_an_id(self):
        for layout, expected in (("made_up_layout", "layout must be a mapping"), ({"variant": "x"}, "layout needs an id"),
                                 ({"id": "made_up"}, "unsupported layout id made_up")):
            spec = copy.deepcopy(self.spec)
            for slide in spec["slides"]:
                slide["layout"] = copy.deepcopy(layout)
            code, out = self._validate_quiet(spec)
            self.assertEqual(code, 1, layout)
            self.assertIn(expected, out)

    # review #12
    def test_malformed_spec_is_reported_not_crashed(self):
        spec = copy.deepcopy(self.spec)
        spec["slides"] = None
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("slides must be a non-empty list", out)
        spec = copy.deepcopy(self.spec)
        spec["design_system"] = "warm"
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("design_system must be a mapping", out)
        spec = copy.deepcopy(self.spec)
        spec["deck"]["slide_count"] = "3"
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("slide_count must be an integer", out)
        spec = copy.deepcopy(self.spec)
        spec["slides"][0]["soil_phase"] = ["hook"]
        self.assertEqual(self._validate_quiet(spec)[0], 1)

    # review #13
    def test_required_fields_need_content(self):
        for key, value in (("learning_task", ""), ("core_point", None), ("visual", ""), ("visible_text", {}),
                           ("output", "  ")):
            spec = copy.deepcopy(self.spec)
            spec["slides"][0][key] = value
            code, out = self._validate_quiet(spec)
            self.assertEqual(code, 1, key)
            self.assertIn("is empty", out)
        spec = copy.deepcopy(self.spec)
        spec["slides"][0]["speaker_only"] = ""
        self.assertEqual(self._validate_quiet(spec)[0], 0)
        spec["slides"][0]["output"] = "slides/images/page_01"
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("must be an image file", out)

    # second review #4, #13, #14
    def test_output_mode_schema_and_output_type(self):
        spec = copy.deepcopy(self.plate_spec())
        del spec["deck"]["output_mode"]
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("deck.output_mode is required", out)
        spec = copy.deepcopy(self.spec)
        spec["schema_version"] = "soil_image_deck_v1"
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("schema_version must be soil_image_deck_v2", out)
        for value in (1, {"path": "slides/images/page_01.png"}):
            spec = copy.deepcopy(self.spec)
            spec["slides"][0]["output"] = value
            code, out = self._validate_quiet(spec)
            self.assertEqual(code, 1, value)
            self.assertIn("output must be a file path written as text", out)

    # final review #2, #8, #12, #13
    def test_final_review_spec_rules(self):
        spec = copy.deepcopy(self.spec)
        spec["deck"] = None
        spec["slides"][1]["visible_text"] = {"title": "這是一段超過二十個中文字的標題文字會被畫進圖片裡面嗎"}
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("deck must be a non-empty mapping", out)
        self.assertIn("deck.output_mode is required", out)
        spec = self.plate_spec()
        spec["deck"]["output_mode"] = "baked"
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("baked pages cannot carry overlay_blocks", out)
        spec = copy.deepcopy(self.spec)
        spec["slides"][0]["visual"] = ""
        spec["slides"][0]["visual_intent"] = {"brief": "一個具體的衝突"}
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 0, out)
        spec = copy.deepcopy(self.spec)
        spec["design_system"]["palette"] = ["#FFFFFF"]
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("design_system.palette must be a mapping", out)

    # codex-presentation-skills image-poster-deck: at most 20 characters drawn into one image
    def test_baked_text_is_limited_to_twenty_characters(self):
        spec = copy.deepcopy(self.spec)
        spec["slides"][1]["visible_text"] = {"title": "三層一起工作", "labels": ["概念定位與誤解", "脈絡與節奏安排", "頁面架構"]}
        code, out = self._validate_quiet(spec)
        self.assertEqual(code, 1)
        self.assertIn("characters to draw (limit 20)", out)
        self.assertEqual(VALIDATE.drawn_length({"title": "SOIL 為什麼？"}), 5.0)  # 4 letters = 2, 3 Chinese, no "？"
        plate = self.plate_spec()
        plate["slides"][1]["visible_text"] = spec["slides"][1]["visible_text"]
        self.assertEqual(self._validate_quiet(plate)[0], 0)


class SkillFilesTests(unittest.TestCase):
    def test_frontmatter_and_codex_prompt(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\nname: soil-image-deck\n"))
        prompt = yaml.safe_load((SKILL / "agents" / "openai.yaml").read_text(encoding="utf-8"))["interface"]["default_prompt"]
        self.assertIn("$soil-image-deck", prompt)

    def test_spec_reader_is_the_same_file_in_yaml_image_deck(self):
        other = SKILL.parent / "yaml-image-deck" / "scripts" / "spec_yaml.py"
        if not other.is_file():
            self.skipTest("yaml-image-deck not installed next to this skill")
        self.assertEqual((SCRIPTS / "spec_yaml.py").read_bytes(), other.read_bytes())
        import inspect
        theirs = (other.parent / "validate_spec.py").read_text(encoding="utf-8")
        self.assertIn(inspect.getsource(VALIDATE.palette_errors), theirs)

    def test_verify_helpers_match_yaml_image_deck(self):
        other = SKILL.parent / "yaml-image-deck" / "scripts" / "verify_images.py"
        if not other.is_file():
            self.skipTest("yaml-image-deck not installed next to this skill")
        import ast

        def functions(path):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            return {node.name: ast.dump(node) for node in tree.body if isinstance(node, ast.FunctionDef)}
        mine, theirs = functions(SCRIPTS / "verify_images.py"), functions(other)
        for name in ("sha256", "find_reference", "style_reference_problems"):
            self.assertEqual(mine[name], theirs[name], f"{name} differs between the two verify_images.py")

    # review #17
    def test_skill_describes_the_sample_check_like_the_program(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("第 2 頁起", text)
        self.assertIn("除了樣張本身", text)


class VerifyImagesTests(DeckCase):
    def setUp(self):
        super().setUp()
        sample = self.images / "page_02.png"  # the template's style_reference
        write_record(sample)
        for page in (1, 3):
            write_record(self.images / f"page_{page:02d}.png", [sample])

    def run_verify(self, *extra, spec=None):
        path = self.write_spec(spec)
        return quiet(VERIFY.main, ["--spec", str(path), "--images-dir", str(self.images), *extra])

    def test_clean_folder_passes(self):
        code, out = self.run_verify()
        self.assertEqual(code, 0, out)
        self.assertIn("drawn with it", out)

    def test_leftover_and_missing_are_reported(self):
        Image.new("RGB", (192, 108)).save(self.images / "page_02_bad.png")
        (self.images / "page_03.png").unlink()
        code, out = self.run_verify()
        self.assertEqual(code, 1)
        self.assertIn("extra page_02_bad.png", out)
        self.assertIn("missing page_03.png", out)

    def test_record_sidecars_are_not_extra(self):
        self.assertTrue((self.images / "page_01.png.ai.json").is_file())
        self.assertEqual(self.run_verify()[0], 0)

    def test_page_without_golden_sample_fails(self):
        write_record(self.images / "page_03.png")
        code, out = self.run_verify()
        self.assertEqual(code, 1)
        self.assertIn("page_03.png: the golden sample page_02.png was not attached", out)

    def test_missing_record_fails(self):
        (self.images / "page_01.png.ai.json").unlink()
        code, out = self.run_verify()
        self.assertEqual(code, 1)
        self.assertIn("page_01.png: no AI image record", out)

    def test_older_sample_is_reported(self):
        Image.new("RGB", (192, 108), "red").save(self.images / "page_02.png")  # sample redrawn afterwards
        write_record(self.images / "page_02.png")
        code, out = self.run_verify()
        self.assertEqual(code, 1)
        self.assertIn("older version of the golden sample", out)

    # review #7
    def test_stale_record_fails(self):
        Image.new("RGB", (192, 108), "blue").save(self.images / "page_03.png")  # redrawn, record not rewritten
        code, out = self.run_verify()
        self.assertEqual(code, 1)
        self.assertIn("page_03.png: the record is stale", out)

    # second review #15
    def test_renamed_picture_and_redrawn_picture_are_told_apart(self):
        Image.new("RGB", (192, 108), "green").save(self.images / "page_03_v2.png")
        write_record(self.images / "page_03_v2.png", [self.images / "page_02.png"])
        (self.images / "page_03.png").unlink()
        (self.images / "page_03_v2.png").rename(self.images / "page_03.png")
        (self.images / "page_03_v2.png.ai.json").rename(self.images / "page_03.png.ai.json")
        code, out = self.run_verify()
        self.assertEqual(code, 1)
        self.assertIn("the record names 'page_03_v2.png', not 'page_03.png'", out)
        self.assertNotIn("stale", out)

    # final review #7
    def test_second_copy_of_the_sample_is_a_duplicate(self):
        (self.images / "page_03.png").write_bytes((self.images / "page_02.png").read_bytes())
        (self.images / "page_03.png.ai.json").unlink()
        code, out = self.run_verify()
        self.assertEqual(code, 1)
        self.assertIn("page_03.png: the same picture as the golden sample page_02.png (a duplicate page)", out)
        self.assertNotIn("drawn with it", out)

    # final review #11
    def test_spec_that_is_not_a_mapping_is_invalid(self):
        path = self.root / "list.yaml"
        path.write_text("- a\n- b\n", encoding="utf-8")
        code, out = quiet(VERIFY.main, ["--spec", str(path), "--images-dir", str(self.images)])
        self.assertEqual(code, 1)
        self.assertIn("is not a YAML mapping", out)

    # second review #14
    def test_non_text_output_is_reported(self):
        spec = copy.deepcopy(self.spec)
        spec["slides"][0]["output"] = 1
        code, out = self.run_verify(spec=spec)
        self.assertEqual(code, 1)
        self.assertIn("slides[1]: output must be a file path written as text", out)

    def test_allow_flag_and_style_lock_none(self):
        write_record(self.images / "page_03.png")
        code, out = self.run_verify("--allow-missing-style-ref")
        self.assertEqual(code, 0, out)
        self.assertIn("WARN", out)
        spec = copy.deepcopy(self.spec)
        spec["deck"]["style_lock"] = "none"
        self.assertEqual(self.run_verify(spec=spec)[0], 0)

    def test_missing_sample_file_fails(self):
        spec = copy.deepcopy(self.spec)
        spec["design_system"]["style_reference"] = "slides/images/sample_gone.png"
        code, out = self.run_verify(spec=spec)
        self.assertEqual(code, 1)
        self.assertIn("golden sample not found", out)


@unittest.skipUnless(PACK, "python-pptx not installed; run with python-tools-python")
class PackTests(DeckCase):
    def slides_of(self, path):
        from pptx import Presentation
        return list(Presentation(str(path)).slides)

    def plate(self, spec, **kwargs):
        kwargs.setdefault("families", FAMILIES)
        kwargs.setdefault("coverage", no_table)
        kwargs.setdefault("ratio_of", lambda font: 1.25)
        return quiet(PACK.pack_plate, self.images, self.root / "plate.pptx", spec, **kwargs)

    def test_baked_with_spec_ignores_leftovers_and_writes_notes(self):
        Image.new("RGB", (192, 108)).save(self.images / "page_02_bad.png")
        out = self.root / "deck.pptx"
        _, text = quiet(PACK.pack_baked, self.images, out, self.spec)
        slides = self.slides_of(out)
        self.assertEqual(len(slides), 3)
        self.assertIn("page_02_bad.png", text)
        self.assertEqual(slides[0].notes_slide.notes_text_frame.text, self.spec["slides"][0]["speaker_only"])
        with zipfile.ZipFile(out) as archive:   # without it Keynote cannot open a deck that has notes
            self.assertIn(b"notesMasterIdLst", archive.read("ppt/presentation.xml"))

    def test_baked_without_spec_uses_strict_names_only(self):
        Image.new("RGB", (192, 108)).save(self.images / "page_02_v1.png")
        out = self.root / "deck.pptx"
        quiet(PACK.pack_baked, self.images, out, None)
        self.assertEqual(len(self.slides_of(out)), 3)

    def test_baked_without_spec_stops_on_gap(self):
        (self.images / "page_02.png").unlink()
        message = exit_message(self, PACK.pack_baked, self.images, self.root / "deck.pptx", None)
        self.assertIn("頁碼要從 1 連續", message)

    def test_baked_missing_planned_page_stops(self):
        (self.images / "page_03.png").unlink()
        message = exit_message(self, PACK.pack_baked, self.images, self.root / "deck.pptx", self.spec)
        self.assertIn("缺少 spec 列出的圖", message)
        self.assertIn("page_03.png", message)
        self.assertFalse((self.root / "deck.pptx").exists())

    def test_font_resolution(self):
        self.assertEqual(PACK.resolve_rounded_font(["Yuanti TC"], FAMILIES), ("Yuanti TC", False))
        self.assertEqual(PACK.resolve_rounded_font(["jf open 粉圓 2.1"], FAMILIES), ("Yuanti TC", True))
        self.assertEqual(PACK.resolve_rounded_font(["圓體-繁"], FAMILIES), ("Yuanti TC", False))
        message = exit_message(self, PACK.resolve_rounded_font, ["jf open 粉圓 2.1"], [["Helvetica"]])
        self.assertIn("不會默默換成尖角字型", message)

    # review #1
    def test_preferences_never_fall_to_a_shorter_family(self):
        for wanted in (["PingFang TC Rounded"], ["Noto Sans TC Rounded"], ["Heiti TC Rounded"], ["Arial Rounded"]):
            found, substituted = PACK.resolve_rounded_font(wanted, NEAR_FAMILIES)
            self.assertNotIn(found, {"PingFang TC", "Noto Sans TC", "Heiti TC", "Arial"}, wanted)
            self.assertTrue(substituted, wanted)
        self.assertEqual(PACK.resolve_rounded_font(["Yuanti"], NEAR_FAMILIES), ("Yuanti TC", True))  # not SC
        self.assertEqual(PACK.resolve_rounded_font(["jf open 粉圓"], NEAR_FAMILIES), ("jf open 粉圓 2.1", True))
        spec = self.plate_spec()
        spec["design_system"]["typography"]["plate_font_preferences"] = ["PingFang TC Rounded"]
        _, text = self.plate(spec, check_only=True, families=NEAR_FAMILIES)
        self.assertIn("沒有完全相同的字族，改用", text)
        self.assertNotIn("使用 spec 指定的字型", text)

    def test_plate_writes_east_asian_font(self):
        spec = self.plate_spec()
        spec["design_system"]["typography"]["plate_font_preferences"] = ["jf open 粉圓 2.1"]
        out = self.root / "plate.pptx"
        _, text = self.plate(spec)
        self.assertIn("改用 Yuanti TC", text)
        with zipfile.ZipFile(out) as archive:
            xml = archive.read("ppt/slides/slide1.xml").decode("utf-8")
        self.assertIn('<a:ea typeface="Yuanti TC"', xml)
        self.assertIn('<a:latin typeface="Yuanti TC"', xml)
        self.assertEqual(RENDER.fonts_used(out), ["Yuanti TC"])

    def test_plate_check_only_and_missing_image(self):
        out = self.root / "plate.pptx"
        self.plate(self.plate_spec(), check_only=True)
        self.assertFalse(out.exists())
        (self.images / "page_02.png").unlink()
        message = exit_message(self, PACK.pack_plate, self.images, out, self.plate_spec(), families=FAMILIES,
                               coverage=no_table)
        self.assertIn("page 2: 找不到底圖 page_02.png", message)

    # review #4 and #19
    def test_overflow_and_bounds(self):
        long_text = {"type": "body", "text": "這是一段很長的說明文字" * 6, "x": 1, "y": 1, "w": 2, "h": 0.5}
        errors, warnings = PACK.check_block(dict(long_text), "b", allow_overflow=False)
        self.assertTrue(any("估算，轉圖複查為準" in e for e in errors))
        errors, warnings = PACK.check_block(dict(long_text), "b", allow_overflow=True)
        self.assertEqual(errors, [])
        self.assertTrue(any("--allow-overflow" in w for w in warnings))
        outside = {"type": "title", "text": "標題", "x": 12, "y": 1, "w": 3, "h": 1.8}
        self.assertTrue(any("超出投影片" in e for e in PACK.check_block(outside, "b", False)[0]))
        # 72 pt in 1.4 inch: LibreOffice needs about 1.44 inch (review #19)
        tight = {"type": "title", "text": "為什麼要學？", "x": 0.8, "y": 0.6, "w": 11.5, "h": 1.4}
        self.assertTrue(PACK.check_block(dict(tight), "b", False)[0])
        self.assertEqual(PACK.check_block(dict(tight, h=1.6), "b", False), ([], []))

    def test_estimate_covers_the_rendered_heights(self):
        # Heights LibreOffice drew for the review's three boxes (Yuanti TC, 144 dpi): 1.25, 1.44 and 0.97 inch.
        yuanti = 1.4  # hhea ascent+descent of Yuanti TC
        self.assertGreaterEqual(PACK.estimate_height_in("第一行說明\n第二行說明\n第三行說明", 21, 6, 1.2, yuanti), 1.25)
        self.assertGreaterEqual(PACK.estimate_height_in("三層一起工作", 72, 11.5, 1.2, yuanti), 1.44)
        self.assertGreaterEqual(PACK.estimate_height_in("MMMM WWWW MMMM WWWW", 26, 3.6, 1.2, yuanti), 0.97)
        self.assertEqual(PACK.wrapped_lines("MMMM WWWW MMMM WWWW", 26 / 72, 3.6), 2)  # breaks between words
        self.assertEqual(PACK.wrapped_lines("一二三四五六", 1.0, 3.0), 2)  # Chinese breaks anywhere
        self.assertEqual(PACK.wrapped_lines("", 1.0, 3.0), 1)
        self.assertEqual(PACK.estimate_height_in("字", 72, 0.5), float("inf"))

    # review #3 and #14
    def test_numeric_strings_are_converted_and_bad_values_stop(self):
        block = {"type": "body", "text": "一句", "x": "0.8", "y": 1, "w": 6, "h": "1.0", "size": "30",
                 "line_spacing": "1.5", "align": "Center", "anchor": "middle"}
        self.assertEqual(PACK.check_block(block, "b", False)[0], [])
        self.assertEqual((block["x"], block["size"], block["line_spacing"]), (0.8, 30.0, 1.5))
        card = {"type": "card", "x": 1, "y": 1, "w": 2, "h": 1, "border": "primary", "border_width": "2"}
        self.assertEqual(PACK.check_block(card, "b", False)[0], [])
        self.assertEqual(card["border_width"], 2.0)
        bad = [({"border_width": -3, "type": "card", "border": "primary"}, "border_width 不能小於 0"),
               ({"bold": "false"}, "bold 要寫 true 或 false"),
               ({"align": 1}, "align 只能是"), ({"align": "centre"}, "align 只能是"),
               ({"anchor": "center"}, "anchor 只能是"),
               ({"size": "big"}, "size 要是數字"), ({"size": True}, "size 要是數字"),
               ({"type": "progress", "current": 1, "total": 3.5}, "total 要是整數"),
               ({"type": "progress", "current": 4, "total": 3}, "0 ≤ current ≤ total"),
               ({"text": 2026}, "text 要是文字"), ({"x": None}, "x、y、w、h 都要填")]
        for change, expected in bad:
            case = {"type": "body", "text": "一句", "x": 1, "y": 1, "w": 6, "h": 1, **change}
            errors = PACK.check_block(case, "b", False)[0]
            self.assertTrue(any(expected in e for e in errors), (change, errors))
        shape_text = PACK.check_block({"type": "bar", "x": 1, "y": 1, "w": 2, "h": 0.1, "text": "略過"}, "b", False)
        self.assertEqual(shape_text[0], [])
        self.assertTrue(any("不顯示 text" in w for w in shape_text[1]))

    def test_numeric_strings_pack_without_crashing(self):
        spec = self.plate_spec()
        spec["slides"][0]["overlay_blocks"].append({"type": "card", "x": "1", "y": "4", "w": "3", "h": "1",
                                                     "border": "primary", "border_width": "2"})
        spec["slides"][0]["overlay_blocks"][1].update(size="24", line_spacing="1.5")
        self.plate(spec)
        self.assertEqual(len(self.slides_of(self.root / "plate.pptx")), 3)

    def test_webp_is_converted_for_powerpoint(self):
        spec = copy.deepcopy(self.spec)
        for slide in spec["slides"]:
            name = Path(slide["output"]).stem
            Image.open(self.images / f"{name}.png").save(self.images / f"{name}.webp")
            slide["output"] = f"slides/images/{name}.webp"
        out = self.root / "deck.pptx"
        quiet(PACK.pack_baked, self.images, out, spec)
        self.assertEqual(len(self.slides_of(out)), 3)

    # review #15
    def test_nothing_is_left_in_the_image_folder(self):
        for page in (1, 2, 3):  # 3:2 images force a crop
            Image.new("RGB", (300, 200), (60 * page, 90, 90)).save(self.images / f"page_{page:02d}.png")
        before = sorted(p.name for p in self.images.iterdir())
        out_dir = self.root / "slides" / "out"
        quiet(PACK.pack_baked, self.images, out_dir / "deck.pptx", self.spec)
        self.assertEqual(sorted(p.name for p in self.images.iterdir()), before)
        self.assertEqual(sorted(p.name for p in out_dir.iterdir()), ["deck.pptx"])

    # review #16
    def test_existing_output_moves_to_prev(self):
        out = self.root / "deck.pptx"
        out.write_bytes(b"old deck")
        _, text = quiet(PACK.pack_baked, self.images, out, self.spec)
        kept = list((self.root / "_prev").glob("deck-*.pptx"))
        self.assertEqual(len(kept), 1)
        self.assertEqual(kept[0].read_bytes(), b"old deck")
        self.assertIn(str(kept[0]), text)
        self.assertEqual(len(self.slides_of(out)), 3)

    def test_colour_names_are_checked(self):
        typo = {"type": "title", "text": "標題", "x": 0.8, "y": 0.6, "w": 11.5, "h": 1.8, "color": "txet"}
        self.assertTrue(any("txet" in e for e in PACK.check_block(dict(typo), "b", False)[0]))
        short = dict(typo, color="#FFF")
        self.assertTrue(any("#RRGGBB" in e for e in PACK.check_block(short, "b", False)[0]))
        card = {"type": "card", "x": 1, "y": 1, "w": 2, "h": 1, "bg": "nope"}
        self.assertTrue(any("nope" in e for e in PACK.check_block(card, "b", False)[0]))
        palette = PACK.plate_palette({"design_system": {"palette": {"primary": "blue"}}})
        self.assertTrue(any("要寫成 #RRGGBB" in e for e in PACK.check_block(dict(typo, color="primary"), "b", False, palette)[0]))
        self.assertEqual(PACK.check_block(dict(typo, color="#173042"), "b", False)[0], [])

    def test_plate_rejects_typo_and_warns_on_builtin_fallback(self):
        spec = self.plate_spec()
        spec["slides"][0]["overlay_blocks"][0]["color"] = "txet"
        message = exit_message(self, PACK.pack_plate, self.images, self.root / "p.pptx", spec, check_only=True,
                               families=FAMILIES, coverage=no_table)
        self.assertIn("txet", message)
        spec = self.plate_spec()
        spec["slides"][0]["overlay_blocks"].append({"type": "muted", "text": "註", "x": 0.8, "y": 6, "w": 4, "h": 0.5})
        _, text = self.plate(spec, check_only=True)
        self.assertIn("palette 沒有 muted", text)
        self.assertNotIn("palette 沒有 bg", text)

    def test_named_fonts_must_match_exactly(self):
        spec = self.plate_spec()
        spec["design_system"]["typography"]["title_font"] = "GenSenRounded TW"
        spec["slides"][1]["overlay_blocks"][1]["font"] = "Yuanti"
        message = exit_message(self, PACK.pack_plate, self.images, self.root / "p.pptx", spec, check_only=True,
                               families=FAMILIES, coverage=no_table)
        self.assertIn("title_font: 字型「GenSenRounded TW」沒裝", message)
        self.assertIn("字型「Yuanti」沒裝", message)
        self.assertIn("Yuanti TC", message)  # the near name is offered as a hint, not used
        spec = self.plate_spec()
        spec["design_system"]["typography"]["title_font"] = "圓體-繁"
        self.plate(spec)
        self.assertEqual(RENDER.fonts_used(self.root / "plate.pptx"), ["Yuanti TC"])

    # review #6
    def test_font_must_cover_the_text(self):
        spec = self.plate_spec()
        spec["design_system"]["typography"]["title_font"] = "Arial Rounded MT Bold"
        families = FAMILIES + [["Arial Rounded MT Bold"]]
        latin_only = frozenset(range(32, 127))
        message = exit_message(self, PACK.pack_plate, self.images, self.root / "p.pptx", spec, check_only=True,
                               families=families,
                               coverage=lambda font: latin_only if font == "Arial Rounded MT Bold" else None)
        self.assertIn("字型「Arial Rounded MT Bold」沒有這些字：為 U+70BA、什 U+4EC0、麼 U+9EBC、要 U+8981、學 U+5B78", message)
        _, text = self.plate(self.plate_spec(), check_only=True)
        self.assertIn("讀不到字型「Yuanti TC」的字表", text)

    # review #11
    def test_summary_names_the_fonts_actually_written(self):
        spec = self.plate_spec()
        spec["design_system"]["typography"]["title_font"] = "Helvetica"
        _, text = self.plate(spec)
        self.assertIn("字型 Helvetica、Yuanti TC", text.splitlines()[-1])
        self.assertEqual(RENDER.fonts_used(self.root / "plate.pptx"), ["Helvetica", "Yuanti TC"])

    # review #2
    def test_mode_must_match_the_spec(self):
        path = self.write_spec(self.plate_spec())
        message = exit_message(self, PACK.main, ["--images-dir", str(self.images), "--mode", "baked", "--spec", str(path),
                                                 "--output", str(self.root / "x.pptx")])
        self.assertIn("deck.output_mode 是 plate", message)
        self.assertFalse((self.root / "x.pptx").exists())

    # review #9 (simulated; not run on Windows)
    def test_windows_registry_names(self):
        self.assertEqual(PACK.windows_family_names("GenSenRounded TW R (OpenType)"),
                         [["GenSenRounded TW"], ["GenSenRounded TW R"]])
        self.assertEqual(PACK.windows_family_names("Microsoft JhengHei & Microsoft JhengHei UI (TrueType)"),
                         [["Microsoft JhengHei"], ["Microsoft JhengHei UI"]])
        self.assertEqual(PACK.windows_family_names("Microsoft JhengHei Bold & Microsoft JhengHei UI Bold (TrueType)"),
                         [["Microsoft JhengHei"], ["Microsoft JhengHei Bold"], ["Microsoft JhengHei UI"],
                          ["Microsoft JhengHei UI Bold"]])
        self.assertEqual(PACK.windows_family_names("Noto Sans TC (TrueType)"), [["Noto Sans TC"]])
        with mock.patch.object(PACK.platform, "system", return_value="Windows"), \
                mock.patch.object(PACK, "_windows_registry_names",
                                  return_value=["GenSenRounded TW R (OpenType)", "Segoe UI Light (TrueType)",
                                                "Microsoft JhengHei & Microsoft JhengHei UI (TrueType)"]):
            families = PACK.installed_font_families()
        self.assertEqual(PACK.resolve_rounded_font(["GenSenRounded TW"], families), ("GenSenRounded TW", False))
        self.assertEqual(PACK.find_font("Microsoft JhengHei", families, exact=True), "Microsoft JhengHei")
        self.assertEqual(PACK.find_font("Segoe UI Light", families, exact=True), "Segoe UI Light")

    # second review #1
    def test_shapes_ignore_font(self):
        spec = self.plate_spec()
        spec["slides"][0]["overlay_blocks"].append({"type": "card", "x": 1, "y": 4, "w": 3, "h": 1, "font": "Yuanti TC"})
        _, text = self.plate(copy.deepcopy(spec), check_only=True)
        self.assertIn("card 沒有文字，不用 font，已略過", text)
        self.plate(spec)
        self.assertEqual(len(self.slides_of(self.root / "plate.pptx")), 3)

    # second review #2
    def test_null_numbers_mean_not_written(self):
        spec = self.plate_spec()
        extra = [{"type": "progress", "x": 1, "y": 7, "w": 3, "h": 0.2, "current": None, "total": 3},
                 {"type": "progress", "x": 5, "y": 7, "w": 3, "h": 0.2, "current": 1, "total": None},
                 {"type": "card", "x": 1, "y": 4, "w": 3, "h": 1, "border": "primary", "border_width": None}]
        spec["slides"][0]["overlay_blocks"] += extra
        body = spec["slides"][0]["overlay_blocks"][1]
        body.update(text="第一行\n第二行", h=1.5, line_spacing=None)
        self.plate(spec)
        self.assertEqual((extra[0]["current"], extra[1]["total"], extra[2]["border_width"], body["line_spacing"]),
                         (1, 10, 1.5, 1.2))
        with zipfile.ZipFile(self.root / "plate.pptx") as archive:
            xml = archive.read("ppt/slides/slide1.xml").decode("utf-8")
        # every paragraph of the title and of the two-line body carries the 1.2 spacing the estimate used
        self.assertEqual(xml.count('<a:spcPct val="120000"/>'), 3)

    # second review #3
    def test_output_must_be_a_pptx_file(self):
        folder = self.root / "slides"
        message = exit_message(self, PACK.pack_baked, self.images, folder, self.spec)
        self.assertIn(".pptx", message)
        self.assertTrue((self.images / "page_01.png").is_file())
        picture = self.images / "page_01.png"
        message = exit_message(self, PACK.pack_baked, self.images, picture, self.spec)
        self.assertIn(".pptx", message)
        self.assertEqual(Image.open(picture).format, "PNG")
        odd = self.root / "deck.pptx"
        odd.mkdir()
        message = exit_message(self, PACK.main, ["--images-dir", str(self.images), "--spec", str(self.write_spec()),
                                                 "--output", str(odd)])
        self.assertIn("不是一般檔案", message)
        self.assertTrue(odd.is_dir())
        self.assertFalse((self.root / "_prev").exists())

    # second review #4
    def test_baked_stops_on_overlay_blocks(self):
        spec = self.plate_spec()
        spec["deck"]["output_mode"] = "baked"
        message = exit_message(self, PACK.pack_baked, self.images, self.root / "deck.pptx", spec)
        self.assertIn("overlay_blocks", message)
        self.assertFalse((self.root / "deck.pptx").exists())

    # second review #6, #9
    def test_list_type_and_single_string_preferences(self):
        spec = self.plate_spec()
        spec["slides"][0]["overlay_blocks"].append({"type": ["title"], "text": "x", "x": 1, "y": 4, "w": 3, "h": 1})
        message = exit_message(self, PACK.pack_plate, self.images, self.root / "p.pptx", spec, check_only=True,
                               families=FAMILIES, coverage=no_table)
        self.assertIn("type=['title'] 不支援", message)
        spec = self.plate_spec()
        spec["design_system"]["typography"]["plate_font_preferences"] = "jf open 粉圓"
        _, text = self.plate(spec, check_only=True, families=[["Yuanti TC"], ["jf open 粉圓 2.1"]])
        self.assertIn("spec 指定的字型 jf open 粉圓 本機", text)

    # second review #7
    def test_cmyk_images_are_cropped(self):
        spec = copy.deepcopy(self.spec)
        for page, slide in enumerate(spec["slides"], 1):
            Image.new("CMYK", (300, 200), (10 * page, 20, 30, 0)).save(self.images / f"page_{page:02d}.jpg")
            (self.images / f"page_{page:02d}.png").unlink()
            slide["output"] = f"slides/images/page_{page:02d}.jpg"
        quiet(PACK.pack_baked, self.images, self.root / "cmyk.pptx", spec)
        self.assertEqual(len(self.slides_of(self.root / "cmyk.pptx")), 3)

    # second review #8 and #11
    def test_fc_list_that_lists_nothing_falls_back_and_index_low_bits(self):
        for code, out in ((0, ""), (1, "")):
            done = subprocess.CompletedProcess(["fc-list"], code, out, "Fontconfig error")
            with mock.patch.object(PACK.subprocess, "run", return_value=done):
                self.assertIsNone(PACK._faces_from_fc_list())
        line = "Some Var,Some Var Bold|Bold|SomeVar-Bold|22675456|/fonts/SomeVar.ttc\n"
        with mock.patch.object(PACK.subprocess, "run", return_value=subprocess.CompletedProcess(["fc-list"], 0, line, "")):
            faces = PACK._faces_from_fc_list()
        self.assertEqual(faces[0]["index"], 22675456 & 0xFFFF)

    # second review #10
    def test_long_word_starts_a_new_line(self):
        self.assertEqual(PACK.wrapped_lines("一二三四五六" + "A" * 20, 20 / 72, 3.0), 3)
        blk = {"type": "body", "text": "一二三四五六" + "A" * 20, "x": 1, "y": 1, "w": 3.0, "h": 0.8, "size": 20,
               "line_spacing": 1.0}
        self.assertTrue(PACK.check_block(blk, "b", False, None, 1.4)[0])

    # final review #4
    def test_matched_alias_is_reported_as_replaced(self):
        spec = self.plate_spec()
        spec["design_system"]["typography"]["title_font"] = "圓體-繁"
        _, text = self.plate(copy.deepcopy(spec), check_only=True)
        self.assertIn("title_font 寫的「圓體-繁」改用本機的字族名稱「Yuanti TC」", text)
        spec["design_system"]["typography"]["plate_font_preferences"] = ["圓體-繁"]
        _, text = self.plate(spec, check_only=True)
        self.assertIn("spec 指定的字型「圓體-繁」改用本機的字族名稱「Yuanti TC」", text)

    # final review #5
    def test_empty_optional_fields_mean_not_written(self):
        spec = self.plate_spec()
        spec["slides"][0]["overlay_blocks"][1].update(font="", size="", align="", anchor="")
        spec["slides"][1]["overlay_blocks"][1].update(font="  ")
        spec["slides"][2]["overlay_blocks"].append({"type": "card", "x": 1, "y": 4, "w": 3, "h": 1, "font": ""})
        _, text = self.plate(copy.deepcopy(spec), check_only=True)
        self.assertNotIn("card 沒有文字", text)
        self.plate(spec)
        self.assertEqual(RENDER.fonts_used(self.root / "plate.pptx"), ["Yuanti TC"])
        self.assertEqual(spec["slides"][0]["overlay_blocks"][1]["size"], 21)

    # final review #6
    def test_format_characters_are_not_missing_glyphs(self):
        spec = self.plate_spec()
        spec["slides"][0]["overlay_blocks"][1]["text"] = "一句\u200b說明\ufeff"
        chars = frozenset(ord(c) for c in "為什麼要學？三層一起工作先決定學習任務一句說明")
        self.plate(copy.deepcopy(spec), check_only=True, coverage=lambda font: chars)
        spec["slides"][0]["overlay_blocks"][1]["text"] = "一句說明囧"
        message = exit_message(self, PACK.pack_plate, self.images, self.root / "p.pptx", spec, check_only=True,
                               families=FAMILIES, coverage=lambda font: chars)
        self.assertIn("沒有這些字：囧 U+56E7", message)

    # final review #8 (message) and #13
    def test_baked_overlay_message_and_palette_list(self):
        spec = self.plate_spec()
        spec["deck"]["output_mode"] = "baked"
        message = exit_message(self, PACK.pack_baked, self.images, self.root / "deck.pptx", spec)
        self.assertIn("把 spec 改成 plate 並重生無字底圖", message)
        spec = self.plate_spec()
        spec["design_system"]["palette"] = ["#FFFFFF"]
        _, text = self.plate(spec, check_only=True)
        self.assertIn("plate 檢查通過", text)

    # suggestion: save first, then clean; a cleanup failure only warns
    def test_temp_cleanup_failure_only_warns(self):
        with mock.patch.object(PACK.shutil, "rmtree", side_effect=OSError("drive busy")):
            _, text = quiet(PACK.pack_baked, self.images, self.root / "deck.pptx", self.spec)
        self.assertIn("沒清掉（drive busy）", text)
        self.assertEqual(len(self.slides_of(self.root / "deck.pptx")), 3)
        for leftover in self.root.glob(".pack_pptx_*"):  # the test's own leftover from the simulated failure
            for item in leftover.iterdir():
                item.unlink()
            leftover.rmdir()

    def test_cli_rejects_legacy_schema(self):
        legacy = self.root / "legacy.yaml"
        legacy.write_text("pages: []\nstyle: {}\n", encoding="utf-8")
        message = exit_message(self, PACK.main, ["--images-dir", str(self.images), "--mode", "plate", "--spec", str(legacy)])
        self.assertIn("schema_version", message)

    def test_unreadable_spec_stops_with_the_line(self):
        path = self.root / "broken.yaml"
        path.write_text("slides:\n  - output: a: b\n", encoding="utf-8")
        message = exit_message(self, PACK.main, ["--images-dir", str(self.images), "--mode", "plate", "--spec", str(path)])
        self.assertIn("規格讀不出來", message)
        self.assertIn("line 2, column 14", message)


@unittest.skipUnless(RENDER, "python-pptx not installed; run with python-tools-python")
class RenderTests(DeckCase):
    def test_unreadable_spec_is_a_fail_with_the_line(self):
        path = self.root / "broken.yaml"
        for text, wanted in (("slides:\n  - output: a: b\n", "line 2, column 14"), ("- a\n", "沒有 slides 清單"), ("slides:\n", "沒有 slides 清單")):
            path.write_text(text, encoding="utf-8")
            with mock.patch.object(RENDER, "installed_font_families", return_value=FAMILIES):
                code, out = quiet(RENDER.main, ["--pptx", str(self.plate_deck()), "--spec", str(path), "--out-dir", str(self.root / "render"), "--allow-missing-fonts"])
            self.assertEqual(code, 1)
            self.assertIn(wanted, out)
            self.assertNotIn("Traceback", out)

    def plate_deck(self):
        out = self.root / "plate.pptx"
        quiet(PACK.pack_plate, self.images, out, self.plate_spec(), families=FAMILIES, coverage=no_table)
        return out

    def run_mocked(self, pptx_path, embedded, table, families=FAMILIES):
        """render_check.main with LibreOffice and the font lookups replaced (no conversion is run)."""
        dummy = self.root / "converted.pdf"
        dummy.write_bytes(b"%PDF-1.4\n")
        pages = sorted(self.images.glob("page_*.png"))
        with mock.patch.object(RENDER, "to_pdf", return_value=dummy), \
                mock.patch.object(RENDER, "pdf_to_pngs", return_value=pages), \
                mock.patch.object(RENDER, "pdf_fonts", return_value=embedded), \
                mock.patch.object(RENDER, "postscript_names", return_value=table), \
                mock.patch.object(RENDER, "installed_font_families", return_value=families):
            return quiet(RENDER.main, ["--pptx", str(pptx_path), "--out-dir", str(self.root / "render")])

    def test_swapped_fonts(self):
        table = {"yuantitc": {"styuantitcregular", "styuantitcbold"}}
        self.assertEqual(RENDER.swapped_fonts(["Yuanti TC"], ["STYuanti-TC-Regular"], table), ([], []))
        self.assertEqual(RENDER.swapped_fonts(["Yuanti TC"], ["HiraginoSans-W7"], table), (["Yuanti TC"], []))
        self.assertEqual(RENDER.swapped_fonts(["Other"], [], table), ([], ["Other"]))

    def test_mocked_render_pass_fail_and_extra_font(self):
        deck = self.plate_deck()
        table = {"yuantitc": {"styuantitcregular"}}
        code, text = self.run_mocked(deck, ["STYuanti-TC-Regular"], table)
        self.assertEqual(code, 0, text)
        lines = text.splitlines()
        self.assertTrue(lines[0].startswith("report="), lines[0])  # second review #12
        self.assertTrue(lines[-1].startswith("PASS"), lines[-1])
        report = (self.root / "render" / "render_check.txt").read_text(encoding="utf-8").splitlines()
        self.assertTrue(report[-1].startswith("PASS"))
        code, text = self.run_mocked(deck, ["HiraginoSans-W7"], table)
        self.assertEqual(code, 1)
        self.assertIn("沒有用到 Yuanti TC", text)
        # review #6: part of the text came from another font
        code, text = self.run_mocked(deck, ["STYuanti-TC-Regular", "HiraginoSans-W7"], table)
        self.assertEqual(code, 0, text)
        self.assertIn("WARN：PDF 另外用到 PPTX 沒指定的字型 HiraginoSans-W7", text)

    # review #5 and #18
    def test_unverifiable_fonts_are_not_a_pass(self):
        deck = self.plate_deck()
        code, text = self.run_mocked(deck, ["STYuanti-TC-Regular"], {})
        self.assertEqual(code, 3, text)
        self.assertTrue(text.splitlines()[-1].startswith("UNVERIFIED"))
        self.assertNotIn("PASS", text)
        code, text = self.run_mocked(deck, None, {"yuantitc": {"styuantitcregular"}})
        self.assertEqual(code, 3, text)
        self.assertIn("exit=3", (self.root / "render" / "render_check.txt").read_text(encoding="utf-8"))

    # second review #5
    def test_allow_missing_fonts_is_never_a_pass(self):
        deck = self.plate_deck()
        table = {"yuantitc": {"styuantitcregular"}}
        with mock.patch.object(RENDER, "installed_font_families", return_value=[["Helvetica"]]):
            code, text = self.run_mocked_allow(deck, ["HiraMaruPro-W4"], table)
        self.assertEqual(code, 3, text)
        self.assertTrue(text.splitlines()[-1].startswith("UNVERIFIED"))
        self.assertIn("Yuanti TC 沒裝", text)
        code, text = self.run_mocked_allow(deck, ["HiraginoSans-W7"], table)  # installed but swapped
        self.assertEqual(code, 3, text)
        self.assertIn("WARN", text)
        code, text = self.run_mocked(deck, ["HiraginoSans-W7"], table)  # without the flag it fails
        self.assertEqual(code, 1, text)

    def run_mocked_allow(self, pptx_path, embedded, table):
        dummy = self.root / "converted.pdf"
        dummy.write_bytes(b"%PDF-1.4\n")
        pages = sorted(self.images.glob("page_*.png"))
        families = RENDER.installed_font_families() if isinstance(RENDER.installed_font_families, mock.Mock) else FAMILIES
        with mock.patch.object(RENDER, "to_pdf", return_value=dummy), \
                mock.patch.object(RENDER, "pdf_to_pngs", return_value=pages), \
                mock.patch.object(RENDER, "pdf_fonts", return_value=embedded), \
                mock.patch.object(RENDER, "postscript_names", return_value=table), \
                mock.patch.object(RENDER, "installed_font_families", return_value=families):
            return quiet(RENDER.main, ["--pptx", str(pptx_path), "--out-dir", str(self.root / "render"),
                                       "--allow-missing-fonts"])

    def test_font_files_are_read_without_fc_list(self):
        """The real fallback (no mock): reads the font files with fontTools and finds what fc-list finds."""
        try:
            import fontTools  # noqa: F401
        except ImportError:
            self.skipTest("fontTools not installed; the fallback then only reads family names with Pillow")
        listed = PACK._faces_from_fc_list() or []
        reference = [face for face in listed if "Yuanti TC" in face["families"] and face["ps"]]
        if not reference:
            self.skipTest("this computer has no Yuanti TC (圓體-繁) known to fc-list to compare against")
        faces = PACK._faces_from_files()
        found = {face["ps"] for face in faces if "Yuanti TC" in face["families"]}
        self.assertIn(reference[0]["ps"], found)
        self.assertTrue(any("圓體-繁" in face["families"] for face in faces))

    def test_postscript_names_fall_back_to_font_files(self):
        listed = [PACK._face(["Yuanti TC", "圓體-繁"], "STYuanti-TC-Regular", source="fc-list"),
                  PACK._face(["Nameless"], "", source="fc-list")]
        read = [PACK._face(["Yuanti TC", "圓體-繁"], "STYuanti-TC-Regular")]
        expected = {"yuantitc": {"styuantitcregular"}, "圓體-繁": {"styuantitcregular"}}
        with font_sources(fc=listed, files=[], tools=True):
            self.assertEqual(RENDER.postscript_names(), expected)
        with font_sources(fc=None, files=read, tools=True):
            self.assertEqual(RENDER.postscript_names(), expected)  # no fontconfig: the font files
        with font_sources(fc=None, files=read, tools=False):
            self.assertIsNone(RENDER.postscript_names())  # neither: nothing to check against

    # review 5 #1: fontconfig names the default style of a variable font by nameID 6
    def test_named_styles_from_files_are_merged_into_fc_list(self):
        listed = [PACK._face(["Open Sans"], "OpenSans-Regular", source="fc-list"),
                  PACK._face(["Open Sans"], "OpenSansRoman-Bold", source="fc-list")]
        read = [PACK._face(["Open Sans"], "OpenSans-Regular"),
                PACK._face(["Open Sans"], "OpenSansRoman-Regular", instance=True),
                PACK._face(["Open Sans"], "OpenSansRoman-Bold", instance=True)]
        with font_sources(fc=listed, files=read, tools=True):
            table = RENDER.postscript_names()
        self.assertEqual(table["opensans"], {"opensansregular", "opensansromanregular", "opensansromanbold"})
        self.assertEqual(RENDER.swapped_fonts(["Open Sans"], ["OpenSansRoman-Regular"], table), ([], []))
        with font_sources(fc=listed, files=read, tools=False):
            self.assertNotIn("opensansromanregular", RENDER.postscript_names()["opensans"])

    def test_variable_font_named_styles_are_read_from_the_file(self):
        """No mock: every PostScript name fc-list lists for a real variable font comes out of the file reader too."""
        if not RENDER.fonttools_available():
            self.skipTest("fontTools not installed")
        listed = PACK._faces_from_fc_list()
        if listed is None:
            self.skipTest("no fc-list on this computer to compare the file reader against")
        from fontTools.ttLib import TTFont

        def variable(path):
            try:
                font = TTFont(path, lazy=True, fontNumber=0)
                found = "fvar" in font
                font.close()
                return found
            except Exception:
                return False
        files = sorted({face["file"] for face in listed if face["index"] == 0 and face["file"].lower().endswith((".ttf", ".otf"))})
        preferred = [f for f in files if "OpenSans" in f] + files
        target = next((f for f in preferred if variable(f)), None)
        if target is None:
            self.skipTest("no variable font installed on this computer")
        norm = lambda name: re.sub(r"[^0-9a-z]", "", name.casefold())  # noqa: E731
        expected = {norm(face["ps"]) for face in listed if face["file"] == target and face["ps"]}
        read = {norm(face["ps"]) for face in PACK._faces_with_fonttools(Path(target)) if face["ps"]}
        self.assertGreater(len(expected), 1, target)
        self.assertLessEqual(expected, read, target)

    def test_open_sans_named_style_without_fontconfig(self):
        """No mock of the font files: only fontconfig is hidden; the reviewer's Open Sans PDF name must be known."""
        if not RENDER.fonttools_available():
            self.skipTest("fontTools not installed")
        if not any("Open Sans" in face["families"] for face in (PACK._faces_from_fc_list() or [])):
            self.skipTest("Open Sans (variable) is not installed on this computer")
        with font_sources(fc=None, tools=True):  # only fontconfig is hidden; the files are read for real
            table = RENDER.postscript_names()
        self.assertIn("opensansromanbold", table["opensans"])
        swapped, unknown = RENDER.swapped_fonts(["Open Sans"], ["OpenSansRoman-Bold"], table)
        self.assertEqual((swapped, unknown), ([], []))
        self.assertEqual(RENDER.extra_fonts(["Open Sans"], ["OpenSansRoman-Bold"], table), [])

    # final review #1: neither fontconfig nor fontTools
    def test_no_font_table_is_unverified_not_fail(self):
        deck = self.plate_deck()
        dummy = self.root / "converted.pdf"
        dummy.write_bytes(b"%PDF-1.4\n")
        pages = sorted(self.images.glob("page_*.png"))
        with mock.patch.object(RENDER, "to_pdf", return_value=dummy), \
                mock.patch.object(RENDER, "pdf_to_pngs", return_value=pages), \
                mock.patch.object(RENDER, "pdf_fonts", return_value=["STYuanti-TC-Regular"]), \
                mock.patch.object(RENDER, "installed_font_families", return_value=FAMILIES), \
                font_sources(fc=None, files=[PACK._face(["Yuanti TC"])], tools=False):
            code, text = quiet(RENDER.main, ["--pptx", str(deck), "--out-dir", str(self.root / "render")])
        self.assertEqual(code, 3, text)
        self.assertIn("這台沒有 fontconfig 也沒有 fontTools，轉檔字型無法核對；補裝 fontconfig 或 fontTools 後重跑",
                      text.splitlines()[-1])
        self.assertNotIn("FAIL", text)

    def test_font_missing_from_the_files_is_unverified(self):
        deck = self.plate_deck()
        dummy = self.root / "converted.pdf"
        dummy.write_bytes(b"%PDF-1.4\n")
        pages = sorted(self.images.glob("page_*.png"))
        with mock.patch.object(RENDER, "to_pdf", return_value=dummy), \
                mock.patch.object(RENDER, "pdf_to_pngs", return_value=pages), \
                mock.patch.object(RENDER, "pdf_fonts", return_value=["STYuanti-TC-Regular"]), \
                mock.patch.object(RENDER, "installed_font_families", return_value=FAMILIES), \
                font_sources(fc=None, files=[PACK._face(["Other"], "Other-Regular")], tools=True):
            code, text = quiet(RENDER.main, ["--pptx", str(deck), "--out-dir", str(self.root / "render")])
        self.assertEqual(code, 3, text)
        # review 5 #5: the message names the source that was actually searched
        self.assertIn("字型檔裡查不到 Yuanti TC 的 PostScript 名稱", text.splitlines()[-1])
        self.assertNotIn("fc-list", text.splitlines()[-1])

    # final review #3
    def test_previous_render_that_cannot_move_is_a_fail_record(self):
        out_dir = self.root / "render"
        out_dir.mkdir()
        (out_dir / "_prev").write_text("a file, not a folder", encoding="utf-8")
        (out_dir / "render_check.txt").write_text("pptx=old\nexit=0\nPASS\n", encoding="utf-8")
        code, text = quiet(RENDER.main, ["--pptx", str(self.root / "missing.pptx"), "--out-dir", str(out_dir)])
        self.assertEqual(code, 1)
        self.assertTrue(text.splitlines()[0].startswith("report="))
        report = (out_dir / "render_check.txt").read_text(encoding="utf-8").splitlines()
        self.assertIn("exit=1", report)
        self.assertTrue(report[-1].startswith("FAIL"))

    def test_pack_reads_font_files_without_fc_list(self):
        faces = (PACK._face(["Yuanti TC", "圓體-繁"], "STYuanti-TC-Regular"),)
        with font_sources(fc=None, files=list(faces)):
            self.assertEqual(PACK.font_faces(), faces)

    # review 5 #2, #4, #6, #8: small fonts built here, independent of the fonts on this computer
    def build_font(self, path, names, instances=None, ps_names=None, mac_family=None, drop_ps=False):
        from fontTools.fontBuilder import FontBuilder
        from fontTools.pens.ttGlyphPen import TTGlyphPen

        pen = TTGlyphPen(None)
        pen.moveTo((0, 0)); pen.lineTo((0, 500)); pen.lineTo((500, 500)); pen.closePath()  # noqa: E702
        builder = FontBuilder(1000, isTTF=True)
        builder.setupGlyphOrder([".notdef", "A"])
        builder.setupCharacterMap({0x41: "A"})
        builder.setupGlyf({".notdef": pen.glyph(), "A": pen.glyph()})
        builder.setupHorizontalMetrics({".notdef": (500, 0), "A": (500, 0)})
        builder.setupHorizontalHeader(ascent=800, descent=-200)
        builder.setupNameTable(names, mac=False)
        builder.setupOS2()
        builder.setupPost()
        if instances:
            styles = []
            for number, (style, weight) in enumerate(instances):
                entry = {"location": {"wght": weight}, "stylename": style}
                if ps_names and ps_names[number]:
                    entry["postscriptfontname"] = ps_names[number]
                styles.append(entry)
            builder.setupFvar([("wght", 100, 400, 900, "Weight")], styles)
        for text, encoding, language in mac_family or ():
            builder.font["name"].setName(text, 1, 1, encoding, language)
        if drop_ps:
            builder.font["name"].removeNames(nameID=6)
        builder.font.save(path)
        return path

    def synthetic(self):
        try:
            import fontTools.fontBuilder  # noqa: F401
        except ImportError:
            self.skipTest("fontTools not installed")
        folder = self.root / "fonts"
        folder.mkdir(exist_ok=True)
        return folder

    def ps_of(self, path):
        return [face["ps"] for face in PACK._faces_with_fonttools(path)]

    def test_named_styles_of_synthetic_variable_fonts(self):
        folder = self.synthetic()
        own = self.build_font(folder / "own.ttf", {"familyName": "Synth Own", "styleName": "Regular",
                                                    "psName": "SynthOwn-Regular"},
                              [("Light", 300), ("Bold", 700)], ["SynthOwnPS-Light", "SynthOwnPS-Bold"])
        self.assertEqual(self.ps_of(own), ["SynthOwn-Regular", "SynthOwnPS-Light", "SynthOwnPS-Bold"])
        prefixed = self.build_font(folder / "prefix.ttf", {"familyName": "Synth Prefix", "styleName": "Regular",
                                                            "psName": "SynthPrefix-Regular"},
                                   [("Semi Bold", 600)])
        from fontTools.ttLib import TTFont
        font = TTFont(prefixed)
        font["name"].setName("SynthPrefixRoman", 25, 3, 1, 0x409)
        font.save(prefixed)
        self.assertEqual(self.ps_of(prefixed), ["SynthPrefix-Regular", "SynthPrefixRoman-SemiBold"])
        family = self.build_font(folder / "family.ttf", {"familyName": "Synth Var Sans", "styleName": "Regular",
                                                          "psName": "SynthVarSans-Regular"},
                                 [("Light", 300), ("Regular", 400)])
        self.assertEqual(self.ps_of(family), ["SynthVarSans-Regular", "SynthVarSans-Light", "SynthVarSans-Regular"])
        faces = PACK._faces_with_fonttools(family)
        self.assertEqual([face["instance"] for face in faces], [False, True, True])

    def test_variable_font_second_in_a_collection(self):
        folder = self.synthetic()
        from fontTools.ttLib import TTCollection, TTFont
        static = self.build_font(folder / "s.ttf", {"familyName": "Synth Static", "styleName": "Regular",
                                                     "psName": "SynthStatic-Regular"})
        variable = self.build_font(folder / "v.ttf", {"familyName": "Synth Coll", "styleName": "Regular",
                                                       "psName": "SynthColl-Regular"}, [("Black", 900)])
        collection = TTCollection()
        collection.fonts = [TTFont(static), TTFont(variable)]
        collection.save(folder / "both.ttc")
        faces = PACK._faces_with_fonttools(folder / "both.ttc")
        self.assertEqual([(face["ps"], face["index"]) for face in faces],
                         [("SynthStatic-Regular", 0), ("SynthColl-Regular", 1), ("SynthColl-Black", 1)])

    def test_broken_fvar_keeps_the_font(self):
        folder = self.synthetic()
        from fontTools.ttLib import TTFont
        from fontTools.ttLib.tables.DefaultTable import DefaultTable
        path = self.build_font(folder / "broken.ttf", {"familyName": "Synth Broken", "styleName": "Regular",
                                                        "psName": "SynthBroken-Regular"}, [("Bold", 700)])
        font = TTFont(path)
        table = DefaultTable("fvar")
        table.data = font.getTableData("fvar")[:18]
        font["fvar"] = table
        font.save(path)
        faces = PACK._faces_with_fonttools(path)
        self.assertEqual([(face["families"], face["ps"]) for face in faces], [(["Synth Broken"], "SynthBroken-Regular")])

    def test_missing_postscript_name_and_mac_only_names(self):
        folder = self.synthetic()
        path = self.build_font(folder / "nops.ttf", {"familyName": "Synth No PS", "styleName": "Regular"}, drop_ps=True)
        self.assertEqual(self.ps_of(path), ["SynthNoPS-Regular"])  # fontconfig's rule
        # like fontconfig: Windows and Mac Roman names count, other Mac encodings (Big5 here) do not
        path = self.build_font(folder / "mac.ttf", {"familyName": "Synth Win", "styleName": "Regular",
                                                     "psName": "SynthWin-Regular"},
                               mac_family=[("Synth Mac Roman", 0, 0), ("蘋果測試黑", 2, 19)])
        from fontTools.ttLib import TTFont
        records = TTFont(path)["name"].names
        self.assertTrue(any(r.platformID == 1 and r.platEncID == 2 and r.toUnicode() == "蘋果測試黑" for r in records))
        self.assertEqual(PACK._faces_with_fonttools(path)[0]["families"], ["Synth Win", "Synth Mac Roman"])

    def test_near_font_name_fails_before_converting(self):
        from pptx import Presentation
        from pptx.util import Inches
        prs = Presentation()
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        run = slide.shapes.add_textbox(0, 0, Inches(4), Inches(1)).text_frame.paragraphs[0].add_run()
        run.text = "標題"
        PACK.set_run_font(run, "Yuanti")  # an installed family is called "Yuanti TC", never just "Yuanti"
        pptx_path = self.root / "near.pptx"
        prs.save(pptx_path)
        out_dir = self.root / "render"
        code, text = quiet(RENDER.main, ["--pptx", str(pptx_path), "--out-dir", str(out_dir)])
        self.assertEqual(code, 1)
        self.assertIn("missing=Yuanti", text)
        report = (out_dir / "render_check.txt").read_text(encoding="utf-8")
        self.assertIn("exit=1", report)
        self.assertIn("missing=Yuanti", report)

    # review #10
    def test_crash_rewrites_report_and_keeps_previous_render(self):
        out_dir = self.root / "render"
        out_dir.mkdir()
        (out_dir / "render_check.txt").write_text("pptx=old\nexit=0\nPASS\n", encoding="utf-8")
        (out_dir / "montage.png").write_bytes(b"old montage")
        broken = self.root / "broken.pptx"
        broken.write_text("not a zip", encoding="utf-8")
        code, text = quiet(RENDER.main, ["--pptx", str(broken), "--out-dir", str(out_dir)])
        self.assertEqual(code, 1)
        report = (out_dir / "render_check.txt").read_text(encoding="utf-8")
        self.assertIn("exit=1", report)
        self.assertIn("BadZipFile", report)
        kept = list((out_dir / "_prev").glob("*/montage.png"))
        self.assertEqual(len(kept), 1)
        self.assertEqual(kept[0].read_bytes(), b"old montage")
        self.assertFalse((out_dir / "montage.png").exists())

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

    @unittest.skipUnless(os.environ.get("RUN_RENDER_TEST") == "1", "set RUN_RENDER_TEST=1 to run LibreOffice")
    def test_full_render_of_variable_fonts_without_fontconfig(self):
        """LibreOffice converts for real; only fontconfig is hidden, so the font files are read with fontTools."""
        listed = PACK._faces_from_fc_list() or []
        if not RENDER.fonttools_available():
            self.skipTest("fontTools not installed")
        if not any("Open Sans" in face["families"] for face in listed):
            self.skipTest("Open Sans (variable) is not installed on this computer")
        spec = self.plate_spec()
        spec["design_system"]["typography"]["title_font"] = "Open Sans"
        for slide in spec["slides"]:
            slide["overlay_blocks"][0]["text"] = "Three Layers"
            slide["overlay_blocks"][1]["text"] = "One idea"
        out = self.root / "variable.pptx"
        quiet(PACK.pack_plate, self.images, out, spec)
        with font_sources(fc=None, tools=True):  # pack_pptx and render_check both lose fontconfig
            code, text = quiet(RENDER.main, ["--pptx", str(out), "--out-dir", str(self.root / "render")])
        self.assertEqual(code, 0, text)
        self.assertNotIn("WARN", text)
        self.assertIn("OpenSansRoman-Bold", text)

    @unittest.skipUnless(os.environ.get("RUN_RENDER_TEST") == "1", "set RUN_RENDER_TEST=1 to run LibreOffice")
    def test_full_render_of_variable_default_style_with_fontconfig(self):
        """Review 5 #1: with fontconfig, the regular (default) style of a variable font used to FAIL."""
        listed = PACK._faces_from_fc_list() or []
        if listed == []:
            self.skipTest("no fc-list on this computer")
        if not RENDER.fonttools_available():
            self.skipTest("fontTools not installed")
        checked = 0
        for family in ("Open Sans", "STIX Two Text"):
            if not any(family in face["families"] for face in listed):
                continue
            spec = self.plate_spec()
            spec["design_system"]["typography"]["body_font"] = family
            spec["design_system"]["typography"]["title_font"] = family
            for slide in spec["slides"]:
                slide["overlay_blocks"][0].update(text="Three Layers", bold=False)
                slide["overlay_blocks"][1]["text"] = "One idea"
            out = self.root / f"{family}.pptx"
            quiet(PACK.pack_plate, self.images, out, spec)
            code, text = quiet(RENDER.main, ["--pptx", str(out), "--out-dir", str(self.root / f"render-{family}")])
            self.assertEqual(code, 0, text)
            self.assertNotIn("WARN", text)
            self.assertIn("Roman-Regular", text)
            checked += 1
        if not checked:
            self.skipTest("neither Open Sans nor STIX Two Text (variable) is installed")

    @unittest.skipUnless(os.environ.get("RUN_RENDER_TEST") == "1", "set RUN_RENDER_TEST=1 to run LibreOffice")
    def test_full_plate_render_checks_embedded_fonts(self):
        out = self.root / "plate.pptx"
        quiet(PACK.pack_plate, self.images, out, self.plate_spec())
        code, text = quiet(RENDER.main, ["--pptx", str(out), "--out-dir", str(self.root / "render")])
        self.assertEqual(code, 0, text)  # UNVERIFIED would be 3
        fonts_line = next(line for line in text.splitlines() if line.startswith("pdf_fonts="))
        embedded = [name.strip() for name in fonts_line.split("=", 1)[1].split(",") if name.strip()]
        table = RENDER.postscript_names()
        allowed = set()
        for family in RENDER.fonts_used(out):
            allowed |= table.get("".join(family.casefold().split()), set())
        self.assertTrue(embedded)
        for name in embedded:  # every embedded font belongs to a family the PPTX names
            self.assertIn(re.sub(r"[^0-9a-z]", "", name.casefold()), allowed, name)
        self.assertNotIn("UNVERIFIED", text)
        self.assertIn("exit=0", (self.root / "render" / "render_check.txt").read_text(encoding="utf-8"))



@unittest.skipIf(RENDER is None, "python-pptx is not installed")
class LibreOfficeProfileTests(unittest.TestCase):
    """12-21 acceptance: a running LibreOffice holds the normal profile, so convert with an own profile whose user/fonts
    links to the normal font folder (headless LibreOffice reads no other user fonts). Review: keep that profile at a
    fixed path, because fontconfig keys its cache by folder path and a new path per run left ~8 MB behind each time."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.fonts = self.root / "fonts"
        self.fonts.mkdir()
        self.work = self.root / "work"
        self.work.mkdir()
        self.home = self.root / "data" / "render-check"
        self.original_profile_home = RENDER.profile_home
        patcher = mock.patch.object(RENDER, "profile_home", return_value=self.home)
        patcher.start()
        self.addCleanup(patcher.stop)

    def tearDown(self):
        self.tmp.cleanup()

    def convert(self, fonts, returncode=0):
        seen = {}

        def fake_run(argv, **_kwargs):
            seen["argv"] = list(argv)
            if returncode == 0:
                (self.work / "deck.pdf").write_bytes(b"%PDF-1.4\n")
            return subprocess.CompletedProcess(argv, returncode, "", "locked")

        with mock.patch.object(RENDER, "find_soffice", return_value="soffice"), \
                mock.patch.object(RENDER, "libreoffice_font_folder", return_value=fonts), \
                mock.patch.object(RENDER.subprocess, "run", side_effect=fake_run):
            try:
                return RENDER.to_pdf(self.root / "deck.pptx", self.work), seen["argv"]
            except RuntimeError as error:
                return error, seen["argv"]

    def profile_of(self, argv):
        import urllib.parse
        import urllib.request

        option = [item for item in argv if item.startswith("-env:UserInstallation=")]
        self.assertEqual(len(option), 1, argv)
        self.assertEqual(argv.index(option[0]), 1, argv)
        return Path(urllib.request.url2pathname(urllib.parse.urlparse(option[0].split("=", 1)[1]).path))

    def test_shared_profile_at_a_fixed_path_links_the_font_folder(self):
        pdf, argv = self.convert(self.fonts)
        self.assertEqual(pdf, self.work / "deck.pdf")
        profile = self.profile_of(argv)
        self.assertEqual(profile, (self.home / "lo-profile").resolve())
        link = profile / "user" / "fonts"
        self.assertTrue(link.is_symlink())
        self.assertEqual(link.resolve(), self.fonts.resolve())
        _, again = self.convert(self.fonts)
        self.assertEqual(self.profile_of(again), profile)  # same path every run, so fontconfig reuses its cache

    def test_a_run_that_finds_the_profile_busy_uses_a_one_off_profile(self):
        import fcntl

        self.home.mkdir(parents=True)
        with open(self.home / "lock", "w") as holder:
            fcntl.flock(holder, fcntl.LOCK_EX | fcntl.LOCK_NB)
            _, argv = self.convert(self.fonts)
        profile = self.profile_of(argv)
        self.assertEqual(profile.parent, self.work.resolve())
        self.assertEqual((profile / "user" / "fonts").resolve(), self.fonts.resolve())

    def test_an_unwritable_data_folder_uses_a_one_off_profile(self):
        self.home.parent.mkdir(parents=True)
        self.home.write_text("a file where the folder should be", encoding="utf-8")
        _, argv = self.convert(self.fonts)
        self.assertEqual(self.profile_of(argv).parent, self.work.resolve())

    def test_moved_font_folder_is_relinked_and_stale_lock_removed(self):
        self.convert(self.fonts)
        moved = self.root / "fonts2"
        moved.mkdir()
        lock = self.home / "lo-profile" / ".lock"
        lock.write_text("killed run", encoding="utf-8")
        _, argv = self.convert(moved)
        self.assertEqual((self.profile_of(argv) / "user" / "fonts").resolve(), moved.resolve())
        self.assertFalse(lock.exists())

    def test_without_a_font_folder_the_profile_is_still_separate(self):
        _, argv = self.convert(None)
        profile = self.profile_of(argv)
        self.assertTrue((profile / "user").is_dir())
        self.assertFalse((profile / "user" / "fonts").exists())

    def test_without_the_right_to_link_the_normal_profile_is_kept(self):
        with mock.patch.object(RENDER.os, "symlink", side_effect=OSError("no rights")):
            error, argv = self.convert(self.fonts, returncode=1)
        self.assertFalse(any(item.startswith("-env:") for item in argv), argv)
        self.assertIn("平常的設定檔", str(error))

    def test_a_failed_conversion_with_the_shared_profile_says_how_to_reset_it(self):
        error, argv = self.convert(self.fonts, returncode=1)
        self.assertIsInstance(error, RuntimeError)
        self.assertNotIn("視窗", str(error))
        self.assertIn(str(self.home / "lo-profile"), str(error))

    def test_lock_is_released_after_the_run(self):
        import fcntl

        self.convert(self.fonts)
        with open(self.home / "lock", "w") as other:
            fcntl.flock(other, fcntl.LOCK_EX | fcntl.LOCK_NB)  # raises if the run kept it

    def test_font_folder_candidates(self):
        home = self.root / "home"
        mac = home / "Library" / "Application Support" / "LibreOffice" / "4" / "user" / "fonts"
        with mock.patch.object(RENDER.Path, "home", return_value=home), mock.patch.dict(os.environ, {"APPDATA": ""}):
            self.assertIsNone(RENDER.libreoffice_font_folder())
            mac.mkdir(parents=True)
            self.assertEqual(RENDER.libreoffice_font_folder(), mac)

    def test_profile_home_follows_agent_data_home(self):
        with mock.patch.dict(os.environ, {"AGENT_DATA_HOME": str(self.root / "agent")}):
            self.assertEqual(self.original_profile_home(), self.root / "agent" / "render-check")
        with mock.patch.dict(os.environ), mock.patch.object(RENDER.Path, "home", return_value=self.root / "home"):
            os.environ.pop("AGENT_DATA_HOME", None)
            self.assertEqual(self.original_profile_home(),
                             self.root / "home" / ".local" / "share" / "agent-tools" / "render-check")


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_SOIL_IMAGE_DECK_TESTS_TEST_SCRIPTS_PY_77D9A7B274

test -f "{{SYNC_ROOT}}/skills/soil-image-deck/SKILL.md" && echo "soil-image-deck installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
