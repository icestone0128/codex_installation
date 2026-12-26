# 38-YAML-Image-Deck-Skill-安裝

> 版本：2026-07-13 三 Agent 共用版
> 用途：建立通用 YAML-controlled image-first deck，不限定 SOIL；用固定視覺語法、受控版型、黃金樣張與逐頁 YAML 內容產生 NotebookLM-style 圖片式簡報。
> 成品：下載者可直接使用本文文末「內建 Skill 完整安裝內容」建立 `{{SYNC_ROOT}}/skills/yaml-image-deck/`，不需要取得原作者本機資料夾。

## 來源與歷史紀錄

- 初次同步日期：2026-07-13。
- 來源 repo：`mathruffian-dot/yaml-image-deck`。
- 來源 commit：`8fd0e1e feat: add YAML-driven image deck skill`。
- Codex 全域 skill：`{{SYNC_ROOT}}/skills/yaml-image-deck/SKILL.md`。
- 適用場景：NotebookLM-style image presentation、非 SOIL 的全圖片 PPTX、固定視覺語法的 batch image slides、baked 或 plate 模式。

## 和 SOIL Deck Skills 的分工

| 需求 | 使用 |
|---|---|
| 通用 YAML 圖片式簡報，不限定教學法 | `yaml-image-deck` |
| 需要 SOIL 教學節奏、六引擎、引起動機 / 維持注意 / 喚起行動 | `soil-image-deck` |
| 需要互動網頁簡報 | `soil-html-deck` |
| 需要可編輯 PowerPoint 文字與物件 | `soil-general-deck` |
| NotebookLM 風格 YAML 規劃與反覆修改 | `presentation-workflow`；必要時轉給 `yaml-image-deck` 產出可控圖片式 deck |

## 這版和來源工具文件的差異

| 項目 | 三 Agent 共用版調整 |
|---|---|
| 1 | 保留 `yaml-image-deck` 為獨立全域 skill，不併入 SOIL 三 skill，避免模糊通用圖片簡報與 SOIL 教學簡報的邊界。 |
| 2 | 正式安裝路徑統一為 `{{SYNC_ROOT}}/skills/yaml-image-deck/`。 |
| 3 | 保留來源 package 的 `assets/spec-template.yaml`、layout / prompting / schema / validation / subagent references，以及 `validate_spec.py`、`verify_images.py`。 |
| 4 | Codex 預設使用內建 image generation，不要求 API key；本機腳本只做 YAML 檢查、圖片比例檢查與包裝前驗收輔助。 |

## 安裝方式

1. 打開本文文末「內建 Skill 完整安裝內容」。
2. 把整段安裝腳本複製到自己的環境執行。
3. 執行前先把 `{{CODEX_HOME}}` 替換成自己的 Codex 設定資料夾，例如 `{{HOME}}/.codex`。
4. 若要使用內建 Python helpers，安裝依賴：

```bash
python3 -m pip install -r "{{SYNC_ROOT}}/skills/yaml-image-deck/requirements.txt"
```

裝過 Item 34 共用工具包的電腦，改用 `python-tools-python -m pip install -r "{{SYNC_ROOT}}/skills/yaml-image-deck/requirements.txt"`，之後的腳本也用 `python-tools-python` 執行；Windows 用 `py -3`。

打包 PPTX 用 Item 20 `soil-image-deck` 的 `scripts/pack_pptx.py`（三個 Agent 都在本機打包，不用 Codex 的 Presentations 外掛），所以要先裝 Item 20。

依賴包含 `PyYAML` 與 `Pillow`，供 `validate_spec.py` 與 `verify_images.py` 使用。

5. 安裝後對 Codex、Claude、AntiGravity 分別重載 skill 清單。

## 驗證

```bash
test -f "{{SYNC_ROOT}}/skills/yaml-image-deck/SKILL.md" && echo "yaml-image-deck SKILL.md ok"
test -f "{{SYNC_ROOT}}/skills/yaml-image-deck/assets/spec-template.yaml" && echo "spec template ok"
test -d "{{SYNC_ROOT}}/skills/yaml-image-deck/references" && echo "references ok"
test -d "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts" && echo "scripts ok"
python3 -m pip install -r "{{SYNC_ROOT}}/skills/yaml-image-deck/requirements.txt"
python3 "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts/validate_spec.py" --spec "{{SYNC_ROOT}}/skills/yaml-image-deck/assets/spec-template.yaml"
```

合理結果是每一行都顯示 `ok`，且 validator 顯示 `VALID`。

## 使用方式

安裝後可用下列語句觸發：

- 「使用 yaml-image-deck 幫我做圖片式簡報」
- 「把這份內容做成 YAML 控制版型的圖片簡報」
- 「做一份 NotebookLM-style 全圖片 PPTX」
- 「固定視覺語法，用黃金樣張批次生圖」
- 「我要 baked / plate 模式的圖片 deck」

觸發語意包含：YAML image deck, NotebookLM-style image presentation, full-image PPTX, fixed visual grammar, controlled layouts, golden-sample style locking, batch image slides, baked slides, text-free plates。

## 預設工作流程

1. 確認簡報工作、受眾、中心 takeaway、頁數與語言。
2. 從 `assets/spec-template.yaml` 建立或整理 `spec.yaml`。
3. 為每頁指定 `semantic_structure` 與固定 `layout.id`。
4. 先跑 `validate_spec.py`。
5. 產生一張代表性內容頁作為黃金樣張，確認後寫入 `design_system.style_reference`。
6. 使用當前 Agent 的原生 image generation 逐頁生成圖片；若缺少，改走已核准 API／CLI／手動 fallback，保存到專案資料夾。
7. 用 `verify_images.py` 檢查圖片存在與 16:9 比例。
8. 交給目前可用的簡報工作流打包 PPTX；交付時回報 PPTX 路徑、圖片資料夾、spec 路徑與模式。

## 踩坑紀錄

### 1. YAML 是設計契約，不是像素渲染程式

YAML 固定視覺語法、版型路由與逐頁內容；真正的投影片圖像由當前 Agent 原生 image generation 或已核准 fallback 產生。不要用 Pillow／CSS／SVG 假圖取代圖片生成。

### 2. 通用圖片 deck 不等於 SOIL 教學 deck

`yaml-image-deck` 不要求 SOIL 六引擎。若使用者要求教學節奏、引起動機、維持注意與喚起行動，應改用 `soil-image-deck`。

### 3. Plate 模式必須先確認繁中粗圓字型

如果輸出 text-free plates 後要疊可編輯文字，打包前需確認本機有適合的繁中粗圓字型；不要默默使用尖角、機械感或不可讀的預設字型。

## 最終檢查清單

- [ ] `{{SYNC_ROOT}}/skills/yaml-image-deck/SKILL.md` 存在。
- [ ] `assets/spec-template.yaml` 存在。
- [ ] references / scripts / agents 依本 skill package 實際內容存在。
- [ ] `validate_spec.py` 可通過內建 `assets/spec-template.yaml`。
- [ ] package 共用核心沒有來源工具專屬路徑或單一 Agent frontmatter；差異均有 adapter 註記。
- [ ] Codex、Claude、AntiGravity 重載後，都可用 `yaml-image-deck` 或 YAML 圖片簡報相關語句觸發。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`yaml-image-deck`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- yaml-image-deck ----
mkdir -p "{{SYNC_ROOT}}/skills/yaml-image-deck"
# yaml-image-deck/LICENSE
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/LICENSE")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/LICENSE" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_LICENSE_C693279643'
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
AGENT_LAZYPACK_YAML_IMAGE_DECK_LICENSE_C693279643

# yaml-image-deck/NOTICE.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/NOTICE.md")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/NOTICE.md" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_NOTICE_MD_53337BF7EA'
# 第三方來源說明

## 改寫來源

本技能的工作流程與部分腳本改寫自 [mathruffian-dot/yaml-image-deck](https://github.com/mathruffian-dot/yaml-image-deck)
（Copyright (c) 2026 三師爸 Sense Bar，MIT License）。上游授權全文見同資料夾的 `LICENSE`。

## 本機和上游的差別

- `SKILL.md` 與 `references/schema.md` 以繁體中文重寫：生圖改走 `image-generator`、黃金樣張要當參考圖送進引擎、
  中途換引擎先問、收費課程不用只能非商業使用的引擎、每張 AI 圖寫紀錄；三個 Agent 都用 `soil-image-deck` 的本機
  `pack_pptx.py` 打包、`render_check.py` 轉圖複查（需要一起安裝 `soil-image-deck`）。
- `scripts/validate_spec.py`、`scripts/verify_images.py` 已有本機改動，檔頭逐項列出；上游更新時逐段合併，不直接覆蓋。
- `tests/` 是本機新增；`assets/spec-template.yaml` 的字型候選加上 macOS 內建的圓體-繁。
- 其餘 `references/`、`agents/openai.yaml` 維持上游內容。

## 2026-12-21

- `scripts/verify_images.py` 加上黃金樣張核對：除了樣張本身，每一頁的 AI 紀錄要是這張圖現在的版本（檔名與雜湊對得上），
  而且 `references` 有目前樣張的雜湊；和 `soil-image-deck/scripts/verify_images.py` 的同名函式逐字相同，改一邊就改另一邊。
- 本技能沒有版本號或 CHANGELOG，改動記在這裡。
AGENT_LAZYPACK_YAML_IMAGE_DECK_NOTICE_MD_53337BF7EA

# yaml-image-deck/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/SKILL.md" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_SKILL_MD_0E95F5A366'
---
name: yaml-image-deck
description: "觸發：YAML 圖像簡報、NotebookLM／Gemini Notebook 風格圖像簡報、全圖 PPTX、固定視覺語法、黃金樣張、批次圖卡。用 YAML 設計系統產生風格一致的圖像簡報。"
---

# YAML Image Deck

把結構化內容做成一份每頁都是整張 AI 圖、風格一致的簡報。YAML 是設計契約，也是組提示詞的材料，不是逐像素排版的程式。

## 個人風格優先序

- 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
- 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。

## 什麼時候用、什麼時候不用

- 用：YAML 圖像簡報、Gemini Notebook（原 NotebookLM）風格的圖片式簡報、全圖 PPTX、固定視覺語法加受控版型、黃金樣張鎖風格、任何主題的批次圖片頁。
- 不用：要 SOIL 教學節奏與六引擎 → `soil-image-deck`；以可編輯文字與物件為主 → `soil-general-deck`；
  互動網頁 → `soil-html-deck`；單張資訊圖 → `visual-prompt-kit` 的 infographic 版位。
- 打包與轉圖複查用 `soil-image-deck` 的腳本，兩個技能要一起安裝。

## 設定軸

| 欄位（`deck.`） | 可選值 | 預設 |
| :-- | :-- | :-- |
| `output_mode` | `baked`、`plate` | 沒有預設、一定要寫（見〈兩種輸出〉） |
| `planning_mode` | `quick`、`yaml_spec` | `yaml_spec` |
| `generation_strategy` | `sequential`、`subagents` | `sequential`；使用者明確要求平行、環境也允許才用 `subagents` |
| `style_lock` | `none`、`golden_sample` | `golden_sample` |

`quick` 是本機補上的定義（上游只列名稱）：使用者已給逐頁內容，或只是 5 頁以內的試做時，不另寫溝通任務與頁面規劃的書面稿，
直接把頁面填進 `spec.yaml`；spec 仍要過 `validate_spec.py`，仍要做黃金樣張。

## 硬性規則

- 每一頁的圖都經 `image-generator`：Codex 用原生生圖；Claude 沒有內建生圖工具，用 `codex_image.py`，這就是 Claude
  的正式路線，照用不必另外問；AntiGravity 用原生生圖。不寫 API 程式、不要求 API key；換到下一個引擎前先問（見〈中途換引擎與授權〉）。
- 每頁的圖都由 AI 生成；本機工具只負責裁切、檢查、拼總覽與打包，不拿程式畫的圖代替。
- 一頁一個核心主張，畫面上的中文要短。
- 畫布 16:9，重要內容放在 YAML 的 safe area 內。
- 收下的圖存進專案 `slides/images/`，檔名照 spec 的 `output`；不要只留在生圖工具的預設資料夾。退件的版本連同紀錄移到 `slides/rejected/`。
- 每張圖寫 AI 圖紀錄（`image-generator/references/ai-image-record.md`）。
- 交付前逐頁看原圖，也看整份總覽。

## 字型

- baked：每頁提示詞都重複 `references/prompting.md` 的粗圓繁中字體段，排除尖角、窄長、高反差與模板字。
- plate：照全域字型規則，先用 spec `design_system.typography.plate_font_preferences` 指定的字型；都沒裝才由
  `soil-image-deck` 的 `pack_pptx.py` 依內建候選挑本機有的粗圓字（jf open 粉圓、GenSenRounded TW、源柔ゴシック／GenJyuuGothic，
  最後是 macOS 內建「圓體-繁」Yuanti TC），並印出實際用的字型；全都沒有就停下回報，不換成尖角字。PPTX 不內嵌字型，
  別台電腦沒有那套字時會被換掉，交付時寫明。

## 工作流程

```bash
S="{{SYNC_ROOT}}/skills/yaml-image-deck/scripts"
P="{{SYNC_ROOT}}/skills/soil-image-deck/scripts"     # 打包與轉圖
G="{{SYNC_ROOT}}/skills/image-generator/scripts"
python-tools-python "$S/validate_spec.py" --spec spec.yaml
python-tools-python "$S/verify_images.py" --spec spec.yaml --images-dir slides/images
python3 "$G/ai_image_record.py" check slides/images            # 收費課程加 --commercial
python-tools-python "$P/pack_pptx.py" --mode baked --spec spec.yaml --images-dir slides/images --output slides/deck.pptx
python-tools-python "$P/render_check.py" --pptx slides/deck.pptx --out-dir slides/render --spec spec.yaml
```

`python-tools-python` 是三個 Agent 共用、裝好 PyYAML、Pillow、python-pptx 的 Python；沒有它時用裝了這些套件的 `python3`。
Windows PowerShell 寫成 `$S = "<同步根目錄>\skills\yaml-image-deck\scripts"`，再用 `py -3 "$S\validate_spec.py" --spec spec.yaml`。

1. 定下溝通任務、受眾、核心結論與頁數。
2. 從 `assets/spec-template.yaml` 建立或整理 `spec.yaml`。
3. 每頁指定語意關係與固定的 `layout.id`（先讀 `references/layout-library.md`）。
4. 跑 `validate_spec.py`，要 `VALID` 才生圖（沒寫 `output_mode`，或 `baked` 的頁帶著 `overlay_blocks`，都不會過；YAML 語法寫壞時，訊息會寫停在第幾行；少一個引號而吃掉下一行、顏色沒加引號變成註解、同一頁同一個欄位寫兩次、雙引號裡的 `\theta` 這類公式，也會擋）。印出 `WARN` 時仍是 `VALID`，但那一行 YAML 讀到的可能和寫的不同（`#` 後面被丟掉、`3.10` 變 3.1、`NO` 變 False…）：逐條看過，不是故意的就加引號，再重跑。這一步與第 9 步都是必跑的檢查，不是選用。
5. 每頁提示詞照這個順序組：畫布與 safe area、版型、畫面內容、逐字文字、共用風格、字體、參考圖、排除條件（`references/prompting.md`）。
6. 先生一張有代表性的內容頁，驗收後當黃金樣張，路徑寫進 `design_system.style_reference`。
7. 其餘頁一頁一次生圖，每次都把樣張當參考圖送進引擎（見〈黃金樣張〉）。使用者明確要求平行時讀 `references/subagent-batching.md`，
   每個 worker 拿同一份 YAML 與樣張。
8. 檢查逐字文字、版型、主體數量、safe area、粗圓字與風格一致性，只重生沒過的頁（退件條件見 `references/validation.md`）。
9. 跑 `verify_images.py`，要 `VALID`：每頁的圖都在、資料夾裡沒有 spec 沒列的圖、比例是 16:9；`style_lock: golden_sample` 時，
   除了樣張本身每一頁的 AI 紀錄都要是這張圖現在的版本，而且附了目前的樣張（比對雜湊；只有使用者同意改用不能帶參考圖的
   引擎時才加 `--allow-missing-style-ref`，回報寫明）。再跑 `ai_image_record.py check`。
10. 打包與轉圖複查（見〈打包〉）。
11. 回報 PPTX、模式、圖資料夾、spec、AI 紀錄摘要（各引擎張數）與每頁最終提示詞的位置，全部寫絕對路徑。

## 黃金樣張

只在 YAML 寫路徑不夠，每次生圖都要把樣張當成圖附上。各路線怎麼帶、提示詞怎麼寫，以 `image-generator/references/series-consistency.md`
為準：Claude 用 `codex_image.py --ref slides/images/page_02.png --shape landscape --size 1920x1080 --record`；Codex 與 AntiGravity
原生附圖尚未實測，第一次先試一頁比對；本機 Qwen 不能帶參考圖，換過去前要先講風格可能漂移。`--size` 會裁掉邊緣，重要內容放 safe area 內。

## 中途換引擎與授權

- 照 `image-generator`〈Core Rule〉每次換引擎都先問；要講的內容見 `series-consistency.md` 第 3 節。
- 使用者不同意就停下，回報已完成與待補的頁碼與檔名。這份簡報每頁都是圖，沒有「無圖可編輯版」可交，也不自己換引擎。
- 收費課程的簡報不用本機 Qwen 的圖；交付前跑 `ai_image_record.py check slides/images --commercial`。

## 打包

- 三個 Agent 都用 `soil-image-deck` 的本機 `pack_pptx.py`，不用 Codex 的 Presentations 外掛（預設放到雲端並回傳連結，圖會上傳）。
- baked 一律給 `--spec`：只打包 spec 列出的頁，缺圖就停，資料夾裡多出來的圖列為「略過」。
- plate：每頁在 `overlay_blocks` 寫可編輯文字，欄位見 `soil-image-deck/references/plate-overlay.md`；先跑
  `pack_pptx.py --mode plate --spec spec.yaml --images-dir slides/images --check-only`，通過再打包。
- 打包後跑 `render_check.py`：先查 PPTX 用到的字型都有裝，再轉成每頁 PNG 與 `montage.png`，核對頁數與空白頁；打開總覽逐頁看，
  plate 另外看文字有沒有溢出框。

## 兩種輸出

- `baked`：文字直接畫進圖裡。適合快速示範、社群分享與視覺敘事。
- `plate`：生無字底圖並留好文字區，打包時疊上可編輯文字。適合要再修改、中文多、有公式或精確數據、要長期使用的簡報。

公式、精確幾何、圖表與數據要正確時保持可編輯，不交給生圖畫。

## Agent 執行

- 共用步驟：同一份 spec、同一張樣張、同一套提示詞順序、同一組本機腳本與驗收。
- Codex adapter：原生生圖並附上樣張（未實測，第一次先試一頁），生完補寫紀錄；本機打包與轉圖，不用 Presentations 外掛。
- Claude adapter：`codex_image.py --ref <樣張> --size 1920x1080 --record`；用 Bash 跑腳本，用 Read 看原圖與 `montage.png`。
- AntiGravity adapter：原生生圖並附上樣張（未實測，第一次先試一頁），生完補寫紀錄；本機打包與轉圖。
- Fallback：引擎不能用時先問使用者；不同意就停下回報已完成與待補頁。
- 驗證：`validate_spec.py`、`verify_images.py` 都 `VALID`，紀錄檢查 `PASS`，`pack_pptx.py` 印 `[OK]`，`render_check.py` 為 `PASS`，看過總覽。

## 常見錯誤

- 重生的圖另存成 `page_02_v2.png`：`verify_images.py` 會報 `extra`。新圖改用 spec 的檔名，舊版移到 `rejected/`。
- 生圖時沒附樣張，只寫「照樣張風格」：引擎看不到樣張，風格漂移。
- Claude 路線沒加 `--size`：Codex 多半回 1672×941，接近但不是精確的 16:9；有時回 3:2，不能用。
- 用沒有 python-pptx 的 `python3` 打包：改用 `python-tools-python`。

## 停止條件

- `validate_spec.py` 沒過不生圖；`verify_images.py` 或紀錄檢查沒過不打包；`render_check.py` 沒過不交付。
- 使用者不同意換引擎：停下回報。
- plate 找不到任何粗圓字型：停下回報。

## 參考檔

- `references/schema.md`：新增或修改 YAML 欄位時。
- `references/layout-library.md`：分配版型前。
- `references/prompting.md`：生圖前。
- `references/subagent-batching.md`：使用者要求平行生成時。
- `references/validation.md`：打包與交付前。
- `LICENSE`、`NOTICE.md`：上游 MIT 授權與本機改動說明。
AGENT_LAZYPACK_YAML_IMAGE_DECK_SKILL_MD_0E95F5A366

# yaml-image-deck/requirements.txt
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/requirements.txt")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/requirements.txt" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_REQUIREMENTS_TXT_4D7C51B1EF'
PyYAML
Pillow
AGENT_LAZYPACK_YAML_IMAGE_DECK_REQUIREMENTS_TXT_4D7C51B1EF

# yaml-image-deck/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/agents/openai.yaml" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "YAML Image Deck"
  short_description: "以 YAML 規格鎖定風格與版型，批次生成一致的圖片式簡報"
  default_prompt: "Use $yaml-image-deck to turn this topic into a consistent YAML-driven image deck."
AGENT_LAZYPACK_YAML_IMAGE_DECK_AGENTS_OPENAI_YAML_DEB9755D27

# yaml-image-deck/assets/spec-template.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/assets/spec-template.yaml")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/assets/spec-template.yaml" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_ASSETS_SPEC_TEMPLATE_YAML_88748454DC'
schema_version: "yaml_image_deck_v1"

deck:
  title: "Example image deck"
  audience: "General audience"
  purpose: "Explain one idea clearly"
  takeaway: "Consistency comes from visual grammar"
  language: "zh-TW"
  output_mode: "baked"
  planning_mode: "yaml_spec"
  generation_strategy: "sequential"
  style_lock: "golden_sample"
  slide_count: 3

canvas:
  target_ratio: "16:9"
  safe_area_pct: {left: 6, right: 6, top: 10, bottom: 10}

design_system:
  visual_direction: "Warm editorial educational infographic"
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
    - "不要螢幕、投影幕或簡報 mockup"

layout_router:
  focus: "cover_hero"
  hierarchy: "relationship_map"
  synthesis: "summary_three"

slides:
  - page: 1
    role: "cover"
    core_point: "Introduce the central idea"
    semantic_structure: "focus"
    layout: {id: "cover_hero", variant: "left_title_right_visual"}
    visible_text: {title: "設計先有語法"}
    visual: "A visual system blueprint unfolding into several coordinated slides"
    output: "slides/images/page_01.png"
  - page: 2
    role: "relationship"
    core_point: "Show the system layers"
    semantic_structure: "hierarchy"
    layout: {id: "relationship_map", variant: "three_layer_stack"}
    visible_text: {title: "三層一起工作", labels: ["骨架", "版型", "內容"]}
    visual: "Three tactile layers connected into one finished slide"
    output: "slides/images/page_02.png"
  - page: 3
    role: "summary"
    core_point: "Close with a reusable principle"
    semantic_structure: "synthesis"
    layout: {id: "summary_three", variant: "center_statement"}
    visible_text: {title: "一致但不重複"}
    visual: "Different slide silhouettes connected by one shared visual grammar"
    output: "slides/images/page_03.png"

validation:
  regenerate_on:
    - "文字錯誤"
    - "字體不夠粗圓"
    - "版型或風格漂移"
AGENT_LAZYPACK_YAML_IMAGE_DECK_ASSETS_SPEC_TEMPLATE_YAML_88748454DC

# yaml-image-deck/references/layout-library.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/references/layout-library.md")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/references/layout-library.md" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_REFERENCES_LAYOUT_LIBRARY_MD_E28FD81A25'
# Controlled Layout Library

Route by information relationship, not by decoration.

| Relationship | Layout ID | Composition |
|---|---|---|
| focus | `cover_hero`, `question_focus` | One dominant claim and one focal visual |
| contrast | `misconception_dual`, `comparison_split` | Two balanced or weighted sides |
| sequence | `process_timeline` | Three to five ordered steps |
| classification | `classification_grid` | 2x2 or 2x3 groups |
| scenario | `case_scene_analysis` | Situation plus interpretation |
| hierarchy | `relationship_map` | Layered, tree, or center-and-branches |
| causal | `relationship_map` | Cause-to-effect chain |
| metric | `data_focus` | One number or one chart plus conclusion |
| synthesis | `summary_three` | Three takeaways and one core sentence |
| action | `action_next_step` | Clear next move or checklist |
| section | `section_divider` | Full-bleed transition with one line |

Rules:

- Do not repeat the same layout more than twice in a row.
- Use full-bleed compositions mainly for cover, section, and closing pages.
- Split content when a layout exceeds its item budget.
- Alternate left/right visual weight without changing the fixed visual grammar.
AGENT_LAZYPACK_YAML_IMAGE_DECK_REFERENCES_LAYOUT_LIBRARY_MD_E28FD81A25

# yaml-image-deck/references/prompting.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/references/prompting.md")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/references/prompting.md" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_REFERENCES_PROMPTING_MD_F5263C9E0F'
# Prompt Compilation

Compile every slide prompt in this order:

1. Full 16:9 slide image and safe area.
2. Layout zones and reading order.
3. Visual subject, action, and relationship.
4. Exact visible text.
5. Shared style tokens and golden-sample reference.
6. Rounded typography policy.
7. Negative constraints.

Use this typography block for baked slides:

```text
Typography: bold rounded Traditional Chinese display lettering, thick even strokes,
soft terminals, generous counters, friendly proportions, low corner sharpness.
Avoid angular geometric Chinese type, condensed type, techno stencil forms,
sharp wedges, thin strokes, or high-contrast calligraphic forms.
Render the quoted text verbatim and add no other characters.
```

For `plate`, generate no text and reserve a calm text zone. Apply a verified installed rounded Chinese font during packaging.

Always state that the output is the slide itself, not a monitor, projector, laptop, or mockup.
AGENT_LAZYPACK_YAML_IMAGE_DECK_REFERENCES_PROMPTING_MD_F5263C9E0F

# yaml-image-deck/references/schema.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/references/schema.md")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/references/schema.md" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_REFERENCES_SCHEMA_MD_A0DB303F38'
# spec.yaml 的結構

分四層，由上往下越來越接近單頁內容：

1. `deck`：受眾、目的、輸出模式、頁數與四個設定軸（`output_mode`、`planning_mode`、`generation_strategy`、`style_lock`）。
2. `canvas` 與 `design_system`：固定比例與 safe area、色票、整體視覺方向、粗圓字型規則、排除條件、黃金樣張路徑（`style_reference`）。
3. `layout_router`（加上 `references/layout-library.md` 的版型清單）：哪種語意關係用哪個版型。
4. `slides`：每一頁的內容。

頂層一定要有的鍵：

```yaml
schema_version: "yaml_image_deck_v1"
deck: {output_mode: "baked"}   # 或 plate
canvas: {}
design_system: {}
layout_router: {}
slides: []
validation: {}
```

每一頁一定要有的鍵：

```yaml
- page: 1
  role: "cover"
  core_point: "One claim"
  semantic_structure: "focus"
  layout: {id: "cover_hero", variant: "left_title_right_visual"}
  visible_text: {title: "Short title"}
  visual: "Concrete image brief"
  output: "slides/images/page_01.png"
```

- 頁碼從 1 連續；`output` 的檔名不可重複，打包與檢查都靠它對應頁面。
- 生圖提示詞裡的位置一律用百分比版位。PowerPoint 英吋座標只出現在 plate 模式每頁的 `overlay_blocks`，
  欄位定義見 `soil-image-deck/references/plate-overlay.md`；`output_mode` 一定要寫：`plate` 時每頁都要有非空的 `overlay_blocks`，`baked` 的頁不能有（打包會停）。
- 選用：`speaker_only`（講稿，打包時寫進備忘稿）、`rhythm_policy.max_same_layout_in_row`（同版型連續上限，預設 2）。
- 鍵名與列舉值用英文；內容可以用受眾的語言。
AGENT_LAZYPACK_YAML_IMAGE_DECK_REFERENCES_SCHEMA_MD_A0DB303F38

# yaml-image-deck/references/subagent-batching.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/references/subagent-batching.md")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/references/subagent-batching.md" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_REFERENCES_SUBAGENT_BATCHING_MD_3439466C63'
# Subagent Batching

Use only when the user explicitly requests parallel generation and subagents are available.

1. Generate and approve one representative golden sample sequentially.
2. Save it in the project and write its path to `design_system.style_reference`.
3. Split non-overlapping page ranges across workers.
4. Give every worker the same `spec.yaml`, golden sample, prompt contract, output directory, and typography policy.
5. Require one image call per slide, local persistence, visual inspection, and a separate prompt log.
6. Do not let workers modify the same files.
7. The primary agent must inspect the final montage and regenerate drifted pages.

Parallel workers reduce waiting time; they do not increase image quota or guarantee style consistency.
AGENT_LAZYPACK_YAML_IMAGE_DECK_REFERENCES_SUBAGENT_BATCHING_MD_3439466C63

# yaml-image-deck/references/validation.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/references/validation.md")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/references/validation.md" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_REFERENCES_VALIDATION_MD_13ED9B90BE'
# Validation

Reject or regenerate a page when any of these occur:

- Exact text is wrong, missing, duplicated, or supplemented.
- Typography is angular, narrow, mechanical, or inconsistent with the rounded policy.
- Layout differs materially from `layout.id`.
- Critical content crosses the safe area.
- Subject count or step count is wrong.
- Palette, material, lighting, or recurring motif drifts from the golden sample.
- The image depicts a screen or slide mockup instead of the slide itself.

Before delivery:

1. Validate YAML.
2. Verify file count, names, dimensions, and ratio.
3. Inspect every source image and a contact sheet.
4. Package the PPTX.
5. Render the exported PPTX again.
6. Inspect the rendered montage and run overflow checks.
AGENT_LAZYPACK_YAML_IMAGE_DECK_REFERENCES_VALIDATION_MD_13ED9B90BE

# yaml-image-deck/scripts/spec_yaml.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts/spec_yaml.py")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts/spec_yaml.py" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_SCRIPTS_SPEC_YAML_PY_D602488380'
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
AGENT_LAZYPACK_YAML_IMAGE_DECK_SCRIPTS_SPEC_YAML_PY_D602488380

# yaml-image-deck/scripts/validate_spec.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts/validate_spec.py")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts/validate_spec.py" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_SCRIPTS_VALIDATE_SPEC_PY_95CCEC28C1'
#!/usr/bin/env python3
"""Validate a YAML image-deck spec.yaml before any image is generated.

Source: mathruffian-dot/yaml-image-deck scripts/validate_spec.py (commit 8fd0e1e, MIT License,
Copyright (c) 2026 三師爸 Sense Bar; full text in the skill folder's LICENSE).
Local changes (2026-11-28; no longer byte-identical, merge upstream updates by hand):
- deck modes must be known values; style_lock golden_sample needs design_system.style_reference;
- output file names must be unique (pack_pptx.py and verify_images.py match pages by them);
- no layout may repeat more than twice in a row (rhythm_policy.max_same_layout_in_row overrides);
- output_mode plate needs a non-empty overlay_blocks list on every slide
  (soil-image-deck's pack_pptx.py --mode plate --check-only checks the blocks themselves).
Local changes (2026-12-26, the same rules and words as soil-image-deck's validator):
- deck.output_mode must be written, and deck must be a non-empty mapping: a spec without it used to be VALID, though
  nothing says whether the text is drawn into the images or laid on top;
- baked pages may not carry overlay_blocks (pack_pptx.py refuses them after every image is made);
- a section, slide, page, layout or slide_count of the wrong type is an error, not a traceback;
- what pack_pptx.py would only refuse once every image is made is refused here: another schema_version, an output that
  is empty, not text or not an image file, a layout without an id;
- a spec that cannot be read (broken YAML, not UTF-8, missing) is INVALID with the line to fix, not a traceback; so is
  text YAML drops without a word (a colour with no closing quote hides the next key, see spec_yaml.lost_text);
- a palette colour that is a number or an incomplete #code is an error.
"""
import argparse
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from spec_yaml import read_spec, doubtful_values
except ImportError as error:
    raise SystemExit(f"PyYAML is required: run this with python-tools-python, or pip install PyYAML ({error})")


ALLOWED_LAYOUTS = {
    "cover_hero", "question_focus", "misconception_dual", "comparison_split",
    "process_timeline", "classification_grid", "case_scene_analysis",
    "relationship_map", "data_focus", "summary_three", "action_next_step",
    "section_divider",
}
SCHEMA_VERSION = "yaml_image_deck_v1"
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}   # what verify_images.py and pack_pptx.py look for
DECK_ENUMS = {
    "output_mode": {"baked", "plate"},
    "planning_mode": {"quick", "yaml_spec"},
    "generation_strategy": {"sequential", "subagents"},
    "style_lock": {"none", "golden_sample"},
}


def section(data, key, errors, where="root"):
    """data[key] as a mapping; {} when it is missing or empty, and an error when it is something else."""
    value = data.get(key) if isinstance(data, dict) else None
    if value is None or isinstance(value, dict):
        return value or {}
    errors.append(f"{where}: {key} must be a mapping, not {type(value).__name__}")
    return {}


def require(mapping, key, where, errors):
    if not isinstance(mapping, dict) or key not in mapping:
        errors.append(f"{where}: missing {key}")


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

    for key in ("schema_version", "deck", "canvas", "design_system", "layout_router", "slides", "validation"):
        require(data, key, "root", errors)
    deck = section(data, "deck", errors)
    design = section(data, "design_system", errors)
    typography = section(design, "typography", errors, "design_system")
    rhythm = section(data, "rhythm_policy", errors)
    errors += palette_errors(design.get("palette"))
    if isinstance(data, dict) and "schema_version" in data and data["schema_version"] != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION}, not {data['schema_version']!r}")
    if isinstance(data, dict) and "deck" in data and data["deck"] in (None, {}):
        errors.append("root: deck must be a non-empty mapping (output_mode and the other deck settings)")
    if isinstance(data, dict) and "output_mode" not in deck:
        errors.append("deck.output_mode is required: baked (text drawn into the image) or plate (editable text on top)")

    slides = data.get("slides", []) if isinstance(data, dict) else []
    if not isinstance(slides, list) or not slides:
        errors.append("root: slides must be a non-empty list")
        slides = []

    pages = []
    for index, slide in enumerate(slides, 1):
        where = f"slides[{index}]"
        if not isinstance(slide, dict):
            errors.append(f"{where}: must be a mapping of page fields")
            continue
        for key in ("page", "role", "core_point", "semantic_structure", "layout", "visible_text", "visual", "output"):
            require(slide, key, where, errors)
        pages.append(slide.get("page"))
        layout = slide.get("layout")
        layout_id = layout.get("id") if isinstance(layout, dict) else None
        if "layout" in slide and not isinstance(layout, dict):
            errors.append(f"{where}: layout must be a mapping such as {{id: question_focus, variant: ...}}, not {layout!r}")
        elif isinstance(layout, dict) and not layout_id:
            errors.append(f"{where}: layout needs an id")
        elif isinstance(layout, dict) and (not isinstance(layout_id, str) or layout_id not in ALLOWED_LAYOUTS):
            errors.append(f"{where}: unsupported layout id {layout_id}")
        output = slide.get("output")
        if "output" in slide and (not isinstance(output, str) or not output.strip()):
            errors.append(f"{where}: output must be a file path written as text, not {output!r}")
        elif isinstance(output, str) and Path(output).suffix.lower() not in IMAGE_SUFFIXES:
            errors.append(f"{where}: output {output!r} must be an image file ({', '.join(sorted(IMAGE_SUFFIXES))})")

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
    if expected is not None and (isinstance(expected, bool) or not isinstance(expected, int)):
        errors.append(f"deck.slide_count must be an integer, not {expected!r}")
    elif expected is not None and expected != len(slides):
        errors.append(f"deck.slide_count={expected}, but slides has {len(slides)} entries")

    if not any(token in str(typography.get("font_feel", "")).lower() for token in ("圓", "round")):
        errors.append("design_system.typography.font_feel must require rounded typography")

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
    for slide in slides:
        layout = slide.get("layout") if isinstance(slide, dict) else None
        layout_id = layout.get("id") if isinstance(layout, dict) and isinstance(layout.get("id"), str) else None
        run = run + 1 if layout_id is not None and layout_id == previous else 1
        previous = layout_id
        if run > limit:   # layout_id is not None here, so slide is a mapping
            errors.append(f"page {slide.get('page')}: layout {layout_id} repeats more than {limit} times in a row")

    if deck.get("output_mode") == "baked":
        for slide in slides:
            if isinstance(slide, dict) and slide.get("overlay_blocks"):
                errors.append(f"page {slide.get('page')}: baked pages cannot carry overlay_blocks (pack_pptx.py refuses "
                              "them, that text would be lost); remove them, or switch the spec to plate and redraw "
                              "text-free plates")
    if deck.get("output_mode") == "plate":
        for slide in slides:
            if isinstance(slide, dict) and (not isinstance(slide.get("overlay_blocks"), list) or not slide["overlay_blocks"]):
                errors.append(f"page {slide.get('page')}: plate mode needs a non-empty overlay_blocks list")

    for remark in doubtful_values(path):
        print(f"WARN {remark}")
    if errors:
        print("INVALID")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"VALID: {path} ({len(slides)} slides)")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):   # a console that cannot show a character still gets the line number
        sys.stdout.reconfigure(errors="backslashreplace")
    sys.exit(main())
AGENT_LAZYPACK_YAML_IMAGE_DECK_SCRIPTS_VALIDATE_SPEC_PY_95CCEC28C1

# yaml-image-deck/scripts/verify_images.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts/verify_images.py")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/scripts/verify_images.py" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_SCRIPTS_VERIFY_IMAGES_PY_D0F52176BC'
#!/usr/bin/env python3
"""Check the generated slide images against spec.yaml before packaging.

Source: mathruffian-dot/yaml-image-deck scripts/verify_images.py (commit 8fd0e1e, MIT License,
Copyright (c) 2026 三師爸 Sense Bar; full text in the skill folder's LICENSE).
Local changes (2026-11-28; no longer byte-identical, merge upstream updates by hand):
- also reports image files in the folder that the spec does not list (for example page_02_bad.png
  left over from a regeneration) and fails, so the folder holds exactly the planned pages;
- reports every missing page at once; duplicate output names fail.
Local changes (2026-12-21, same check as soil-image-deck/scripts/verify_images.py; keep the two in step):
- style_lock golden_sample: every page other than the sample itself must have an AI image record
  (<image>.ai.json, image-generator's ai-image-record-v1) that belongs to the image as it is now (name and
  sha256 match, otherwise it is stale) and lists the current sample among its references (by sha256).
  A wrong name and a wrong sha256 are reported separately (a renamed picture needs a new record).
  Only one page may be the golden sample picture itself; further pages with it are duplicates.
- a spec that is not a mapping, or a page whose output is not a text path, is INVALID instead of a crash.
  --allow-missing-style-ref turns these into warnings for an engine that cannot take a reference image.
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
    target_ratio = 16 / 9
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
            if abs(ratio - target_ratio) > args.ratio_tolerance:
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
AGENT_LAZYPACK_YAML_IMAGE_DECK_SCRIPTS_VERIFY_IMAGES_PY_D0F52176BC

# yaml-image-deck/tests/test_scripts.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/yaml-image-deck/tests/test_scripts.py")"
cat > "{{SYNC_ROOT}}/skills/yaml-image-deck/tests/test_scripts.py" <<'AGENT_LAZYPACK_YAML_IMAGE_DECK_TESTS_TEST_SCRIPTS_PY_77D9A7B274'
"""Tests for the yaml-image-deck scripts: python3 -m unittest discover -s tests (needs PyYAML and Pillow).

Packing is soil-image-deck's pack_pptx.py; the last test checks that it accepts this skill's spec
when soil-image-deck sits next to this skill and python-pptx is installed.
"""
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml
from PIL import Image

SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
PACK_PATH = SKILL.parent / "soil-image-deck" / "scripts" / "pack_pptx.py"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


VALIDATE = load(SCRIPTS / "validate_spec.py", "yaml_validate_spec")
VERIFY = load(SCRIPTS / "verify_images.py", "yaml_verify_images")
try:
    import pptx  # noqa: F401
    PACK = load(PACK_PATH, "soil_pack_pptx") if PACK_PATH.is_file() else None
except ImportError:
    PACK = None


def write_record(image, refs=()):
    """A minimal ai-image-record-v1 sidecar like image-generator writes (only the fields read here)."""
    def digest(path):
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()
    record = {"schema": "ai-image-record-v1", "image": image.name, "sha256": digest(image),
              "references": [{"file": Path(ref).name, "sha256": digest(ref)} for ref in refs]}
    Path(f"{image}.ai.json").write_text(json.dumps(record), encoding="utf-8")


def quiet(function, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        result = function(*args, **kwargs)
    return result, out.getvalue()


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


class YamlDeckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.images = self.root / "slides" / "images"
        self.images.mkdir(parents=True)
        self.spec = yaml.safe_load((SKILL / "assets" / "spec-template.yaml").read_text(encoding="utf-8"))
        for page in (1, 2, 3):
            image = Image.new("RGB", (192, 108), (30 * page, 90, 140))
            image.paste((250, 250, 250), (20, 20, 120, 60))
            image.save(self.images / f"page_{page:02d}.png")
        sample = self.images / "page_02.png"  # the template's style_reference
        write_record(sample)
        for page in (1, 3):
            write_record(self.images / f"page_{page:02d}.png", [sample])

    def write(self, spec=None):
        path = self.root / "spec.yaml"
        path.write_text(yaml.safe_dump(spec or self.spec, allow_unicode=True), encoding="utf-8")
        return path

    def validate(self, spec):
        return quiet(VALIDATE.main, ["--spec", str(self.write(spec))])

    def test_template_is_valid(self):
        self.assertEqual(self.validate(self.spec)[0], 0)

    # 2026-12-26: broken YAML used to end in a traceback
    def test_unreadable_spec_names_the_line_to_fix(self):
        path = self.root / "broken.yaml"
        for data, wanted in broken_specs(SKILL / "assets" / "spec-template.yaml"):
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
        template = (SKILL / "assets" / "spec-template.yaml").read_text(encoding="utf-8")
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
        template = (SKILL / "assets" / "spec-template.yaml").read_text(encoding="utf-8")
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
        template = (SKILL / "assets" / "spec-template.yaml").read_text(encoding="utf-8")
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

    def test_plate_needs_overlay_blocks(self):
        spec = copy.deepcopy(self.spec)
        spec["deck"]["output_mode"] = "plate"
        code, out = self.validate(spec)
        self.assertEqual(code, 1)
        self.assertIn("overlay_blocks", out)

    # 2026-12-26: the same answers as soil-image-deck's validator
    def test_output_mode_must_be_written(self):
        def without(spec):
            del spec["deck"]["output_mode"]

        def overlay(spec):
            for slide in spec["slides"]:
                slide["overlay_blocks"] = [{"type": "title", "text": "標題", "x": 1, "y": 1, "w": 5, "h": 1}]

        for change, words in (((without,), "deck.output_mode is required"),
                              ((without, overlay), "deck.output_mode is required"),
                              ((overlay,), "baked pages cannot carry overlay_blocks"),
                              ((lambda spec: spec.update(deck=None),), "deck must be a non-empty mapping"),
                              ((lambda spec: spec.update(deck={}),), "deck.output_mode is required")):
            with self.subTest(words=words):
                spec = copy.deepcopy(self.spec)
                for one in change:
                    one(spec)
                code, out = self.validate(spec)
                self.assertEqual(code, 1, out)
                self.assertIn(words, out)

    def test_only_the_page_that_carries_overlay_text_is_named(self):
        for page in (1, 3):
            spec = copy.deepcopy(self.spec)
            spec["slides"][page - 1]["overlay_blocks"] = [{"type": "title", "text": "標題"}]
            code, out = self.validate(spec)
            self.assertEqual((code, out.count("baked pages cannot carry")), (1, 1), out)
            self.assertIn(f"page {page}: baked", out)
        spec = copy.deepcopy(self.spec)
        for slide in spec["slides"]:
            slide["overlay_blocks"] = []   # as the packer: nothing to lose
        self.assertEqual(self.validate(spec)[0], 0)

    def test_what_the_packer_refuses_is_refused_before_any_image_is_made(self):
        def first(**fields):
            return lambda spec: spec["slides"][0].update(fields)

        for change, words in ((first(output=None), "output must be a file path"), (first(output=5), "output must be a file path"),
                              (first(output=["a.png"]), "output must be a file path"), (first(output="  "), "output must be a file path"),
                              (first(output="slides/images/page_01"), "must be an image file"),
                              (first(layout="cover_hero"), "layout must be a mapping"), (first(layout={}), "layout needs an id"),
                              (first(layout={"id": ["cover_hero"]}), "unsupported layout id"),
                              (first(layout={"id": "no_such"}), "unsupported layout id"),
                              (first(page=[1]), "page must be a number"), (first(page={"n": 1}), "page must be a number"),
                              (lambda spec: spec.update(schema_version="v9"), "schema_version must be yaml_image_deck_v1"),
                              (lambda spec: spec["deck"].update(slide_count="3"), "slide_count must be an integer"),
                              (lambda spec: spec["slides"].__setitem__(1, "page two"), "slides[2]: must be a mapping")):
            with self.subTest(words=words):
                spec = copy.deepcopy(self.spec)
                change(spec)
                code, out = self.validate(spec)
                self.assertEqual(code, 1, out)
                self.assertIn(words, out)

    def test_a_section_of_the_wrong_type_is_named(self):
        for change, words in ((lambda s: s.update(deck="baked"), "deck must be a mapping, not str"),
                              (lambda s: s["deck"].update(output_mode=["baked"]), "deck.output_mode must be one of"),
                              (lambda s: s["deck"].update(output_mode=None), "deck.output_mode must be one of"),
                              (lambda s: s.update(design_system=["x"]), "design_system must be a mapping, not list"),
                              (lambda s: s["design_system"].update(typography="圓"), "typography must be a mapping"),
                              (lambda s: s.update(rhythm_policy=2), "rhythm_policy must be a mapping, not int")):
            with self.subTest(words=words):
                spec = copy.deepcopy(self.spec)
                change(spec)
                code, out = self.validate(spec)
                self.assertEqual(code, 1, out)
                self.assertIn(words, out)
        path = self.root / "list.yaml"
        path.write_text("- not a spec\n", encoding="utf-8")
        code, out = quiet(VALIDATE.main, ["--spec", str(path)])
        self.assertEqual(code, 1)
        self.assertIn("root: missing deck", out)

    @unittest.skipUnless((SKILL.parent / "soil-image-deck/scripts/validate_spec.py").is_file(), "needs soil-image-deck next door")
    def test_both_validators_say_the_same_about_output_mode(self):
        theirs = (SKILL.parent / "soil-image-deck/scripts/validate_spec.py").read_text(encoding="utf-8")
        mine = (SCRIPTS / "validate_spec.py").read_text(encoding="utf-8")
        for words in ("deck.output_mode is required: baked (text drawn into the image) or plate (editable text on top)",
                      "root: deck must be a non-empty mapping (output_mode and the other deck settings)",
                      "baked pages cannot carry overlay_blocks (pack_pptx.py refuses "):
            self.assertIn(words, theirs)
            self.assertIn(words, mine)

    def test_repeated_layout_and_duplicate_output_fail(self):
        spec = copy.deepcopy(self.spec)
        for slide in spec["slides"]:
            slide["layout"] = {"id": "cover_hero", "variant": "x"}
        spec["slides"][1]["output"] = spec["slides"][0]["output"]
        code, out = self.validate(spec)
        self.assertEqual(code, 1)
        self.assertIn("repeats", out)
        self.assertIn("unique", out)

    def test_golden_sample_needs_reference(self):
        spec = copy.deepcopy(self.spec)
        spec["design_system"]["style_reference"] = ""
        self.assertEqual(self.validate(spec)[0], 1)

    def test_verify_reports_leftovers(self):
        Image.new("RGB", (192, 108)).save(self.images / "page_01_old.png")
        code, out = quiet(VERIFY.main, ["--spec", str(self.write()), "--images-dir", str(self.images)])
        self.assertEqual(code, 1)
        self.assertIn("extra page_01_old.png", out)
        (self.images / "page_01_old.png").unlink()
        self.assertEqual(quiet(VERIFY.main, ["--spec", str(self.write()), "--images-dir", str(self.images)])[0], 0)

    def verify(self, *extra, spec=None):
        return quiet(VERIFY.main, ["--spec", str(self.write(spec)), "--images-dir", str(self.images), *extra])

    def test_verify_checks_golden_sample_records(self):
        code, out = self.verify()
        self.assertEqual(code, 0, out)
        self.assertIn("drawn with it", out)
        write_record(self.images / "page_03.png")  # drawn without the sample
        code, out = self.verify()
        self.assertEqual(code, 1)
        self.assertIn("page_03.png: the golden sample page_02.png was not attached", out)
        code, out = self.verify("--allow-missing-style-ref")
        self.assertEqual(code, 0, out)
        self.assertIn("WARN", out)
        (self.images / "page_01.png.ai.json").unlink()
        code, out = self.verify()
        self.assertIn("page_01.png: no AI image record", out)
        spec = copy.deepcopy(self.spec)
        spec["deck"]["style_lock"] = "none"
        self.assertEqual(self.verify(spec=spec)[0], 0)

    def test_verify_reports_stale_record_and_older_sample(self):
        Image.new("RGB", (192, 108), "blue").save(self.images / "page_03.png")  # redrawn, record not rewritten
        code, out = self.verify()
        self.assertEqual(code, 1)
        self.assertIn("page_03.png: the record is stale", out)
        write_record(self.images / "page_03.png", [self.images / "page_02.png"])
        Image.new("RGB", (192, 108), "red").save(self.images / "page_02.png")  # sample redrawn afterwards
        write_record(self.images / "page_02.png")
        code, out = self.verify()
        self.assertEqual(code, 1)
        self.assertIn("older version of the golden sample", out)

    # final review #7, #10, #11
    def test_verify_duplicate_sample_and_malformed_spec(self):
        (self.images / "page_03.png").write_bytes((self.images / "page_02.png").read_bytes())
        code, out = self.verify()
        self.assertEqual(code, 1)
        self.assertIn("page_03.png: the same picture as the golden sample page_02.png (a duplicate page)", out)
        listed = self.root / "list.yaml"
        listed.write_text("- a\n", encoding="utf-8")
        code, out = quiet(VERIFY.main, ["--spec", str(listed), "--images-dir", str(self.images)])
        self.assertEqual(code, 1)
        self.assertIn("is not a YAML mapping", out)
        spec = copy.deepcopy(self.spec)
        spec["slides"][0]["output"] = None
        code, out = self.verify(spec=spec)
        self.assertEqual(code, 1)
        self.assertIn("slides[1]: output must be a file path written as text", out)

    def test_verify_helpers_match_soil_image_deck(self):
        other = SKILL.parent / "soil-image-deck" / "scripts" / "verify_images.py"
        if not other.is_file():
            self.skipTest("soil-image-deck not installed next to this skill")
        import ast

        def functions(path):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            return {node.name: ast.dump(node) for node in tree.body if isinstance(node, ast.FunctionDef)}
        mine, theirs = functions(SCRIPTS / "verify_images.py"), functions(other)
        for name in ("sha256", "find_reference", "style_reference_problems"):
            self.assertEqual(mine[name], theirs[name], f"{name} differs between the two verify_images.py")

    @unittest.skipUnless(PACK, "needs soil-image-deck next to this skill and python-pptx (python-tools-python)")
    def test_soil_packer_accepts_this_schema_in_plate_mode(self):
        spec = copy.deepcopy(self.spec)
        spec["deck"]["output_mode"] = "plate"
        for slide in spec["slides"]:
            slide["overlay_blocks"] = [{"type": "title", "text": "標題", "x": 0.8, "y": 0.5, "w": 11.5, "h": 1.8},
                                       {"type": "body", "text": "一句說明", "x": 0.8, "y": 2.6, "w": 6, "h": 0.8}]
        self.assertEqual(self.validate(spec)[0], 0)
        self.assertEqual(spec["schema_version"], "yaml_image_deck_v1")
        out = self.root / "plate.pptx"
        quiet(PACK.pack_plate, self.images, out, spec, families=[["Yuanti TC", "圓體-繁"]],
              coverage=lambda font: None, ratio_of=lambda font: 1.25)
        from pptx import Presentation
        slides = list(Presentation(str(out)).slides)
        self.assertEqual(len(slides), 3)
        self.assertIn("標題", [shape.text_frame.text for shape in slides[0].shapes if shape.has_text_frame])

    @unittest.skipUnless(PACK, "needs soil-image-deck next to this skill and python-pptx (python-tools-python)")
    def test_soil_packer_accepts_this_schema(self):
        out = self.root / "deck.pptx"
        Image.new("RGB", (192, 108)).save(self.images / "page_02_bad.png")
        quiet(PACK.pack_baked, self.images, out, self.spec)
        from pptx import Presentation
        self.assertEqual(len(Presentation(str(out)).slides), 3)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_YAML_IMAGE_DECK_TESTS_TEST_SCRIPTS_PY_77D9A7B274

test -f "{{SYNC_ROOT}}/skills/yaml-image-deck/SKILL.md" && echo "yaml-image-deck installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
