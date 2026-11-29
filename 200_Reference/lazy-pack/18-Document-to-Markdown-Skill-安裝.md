# 18-Document-to-Markdown-Skill-安裝

> 版本：2026-10-28 三 Agent 共用版
> 用途：把 doc-to-md 文件轉 Markdown 流程安裝成 Codex、Claude、AntiGravity 共用全域 Skill，用於 PDF、EPUB、TXT、Word（.docx）、掃描 PDF、圖片型 PDF、圖表、截圖、圖片資料夾與整個文件資料夾轉換；支援自動 Doc/OCR/VLM 分流、逐頁校對與原文保護、PDF 單一 page-adjacent 圖文 Markdown、manifest、完成度驗證與安全打包。
> 成品：下載者可直接使用本文文末「內建 Skill 完整安裝內容」建立 `{{SYNC_ROOT}}/skills/doc-to-md/`，不需要額外的 `skills/` 子目錄。

## 來源與歷史紀錄

- 初次同步日期：2026-05-10。
- 原始來源包：`skill.zip`。
- 重新提供並核對的完整安裝包：`doc-to-md-安裝包_v1.4.6.zip`。
- 完整安裝包外層包含：`README.md`、`USAGE.md`、`install.sh`、`install.bat`、`skill.zip`。
- 後續補齊：`installer-readme.md`、`full-usage.md`、`install.sh`、`install.bat`。
- 2026-05-31 補充來源：`vlm-to-md-安裝包_v1.2.0.zip`，已將 `vlm_prep.py`、`package_kb.py`、VLM 使用說明與設計筆記併入 `doc-to-md`。
- 2026-08-01 再比對：`doc-vlm-to-md-安裝包_v1.2.0.zip`（SHA-256 `d13a693a8241d786bc73a73c8dedc6eee14596fdeeb128df7abecd63756c111e`）。只吸收單一圖文輸出、manifest、Windows UTF-8 與完成度關卡；不另建 skill、不另建 per-session venv、不宣稱依 PDF 座標精準定位。
- Codex 全域 skill：`{{SYNC_ROOT}}/skills/doc-to-md/SKILL.md`。
- Obsidian 全域索引已記錄用途：依文件型態自動分流文字轉 Markdown、掃描 PDF 視覺謄寫、圖表/表格/框架圖解讀與 Obsidian-ready Markdown。

## 這版和來源工具文件的差異

| 原始取向 | 三 Agent 共用版 |
|---|---|
| 舊版來源可能保留單一工具路徑範例 | 本版已改為 `{{SYNC_ROOT}}/skills/doc-to-md` 共用主版本、三 Agent 通用語意與 adapter 註記 |
| 轉換器與 skill 安裝容易混在一起 | 本文同時內嵌 skill package 與本機轉換器安裝腳本 |
| 只安裝 `SKILL.md` 會缺功能 | 必須包含 `references/` 與 `scripts/` |
| PDF 解析可能被誤認為某 Agent 內建 PDF 工具 | `doc-to-md` 是三 Agent 共用的自訂轉檔 skill，不等於任一原生 PDF plugin |
| `doc-to-md` 與 `vlm-to-md` 原本分成兩包 | 本版合併成同一個 `doc-to-md` skill，由 `doc_md_router.py` 自動判斷是否呼叫 VLM |
| VLM 來源可能被理解成外部 API | 本版只使用本地 Python 前處理與助手內建視覺能力，不需要 API key 或本地大模型 |
| 圖文輸出要人工合併 | 保留 `separate` 預設，新增 PDF-only `--output-mode combined`，圖像放在來源頁文字之後並附 manifest |
| 未填完 placeholder 也能打包 | `validate_kb.py` 與 `package_kb.py` 預設拒絕殘留摘要、`⬜ 未檢視`、圖片斷鏈與越界路徑 |
| Codex 執行時可能臨時建立 Python 環境 | 本版優先呼叫共用中立入口 `doc-to-md`、`vlm-to-md`；內建腳本固定使用 `{{CODEX_HOME}}/doc-to-md/venv/bin/python3`，不為單次轉換建立臨時 venv |

## 安裝方式

Document to MD 有兩層安裝。Codex、Claude、AntiGravity 實際轉檔時都呼叫同一個本機 runtime 與中立入口；不要為單次轉換建立 `/tmp` 或 `/private/tmp` 的臨時 Python 環境。

1. **三 Agent 共用 Skill 安裝**：使用本文文末「內建 Skill 完整安裝內容」寫入 `{{SYNC_ROOT}}/skills/doc-to-md`。
2. **本機轉換器確認**：優先確認 `doc-to-md`、`vlm-to-md` 中立入口可執行；內建腳本的依賴完整 runtime 固定在 `{{CODEX_HOME}}/doc-to-md/venv/bin/python3`，不要假設通用 `python-tools-python` 已含文件轉換依賴。
3. **fallback 才用內建腳本**：若固定轉換器不存在，才使用 skill 內建 `scripts/`；不要臨時建立 Python 環境。

### Mac / Linux：固定本機轉換器確認

開啟 Terminal，執行：

```bash
command -v doc-to-md
command -v vlm-to-md
test -x "{{CODEX_HOME}}/doc-to-md/venv/bin/python3"
```

Codex 自動路由時，可用已安裝的文字轉檔 Python 執行 router，router 會優先呼叫上述兩個固定轉換器：

```bash
doc-to-md "input.pdf" -o "output/"
doc-to-md "input.pdf" -o "output/" --output-mode combined
```

### Mac / Linux：固定本機轉換器安裝

第一次安裝，或要替既有轉換器補上本機 OCR，請執行：

```bash
bash "{{SYNC_ROOT}}/skills/doc-to-md/scripts/install.sh" --with-ocr
```

這個安裝程式會自動：

- 使用 Python 3.10 以上版本；優先選 uv 管理的 Python 3.12 相容系列，再尋找系統可用的 Python。
- 若找不到相容 Python，提示安裝 uv 或支援的 Python；不使用 macOS 內建的舊 Python。
- 建立固定的 `{{CODEX_HOME}}/doc-to-md/venv/`。
- 用 pip 安裝 `PyMuPDF`、`ebooklib`、`beautifulsoup4`、`chardet`、`opencc-python-reimplemented`、`lxml`、`Pillow`。
- 複製 `doc_md_router.py`、`doc_to_md.py`、`combined_kb.py`、`vlm_prep.py`、`validate_kb.py`、`package_kb.py` 與 `requirements.txt` 到 `{{CODEX_HOME}}/doc-to-md/`。
- 複製 OCR 轉換／校對腳本與 `requirements-ocr.txt`；`--with-ocr` 會安裝 RapidOCR／ONNX Runtime 並暖機下載公開模型。
- 建立 router、text、VLM、validator 與 packager 啟動器；router 呼叫內層 `doc-to-md-text`，避免遞迴呼叫自己。

只需要文字擷取與 VLM 時，可省略 `--with-ocr`；要具備本版完整 OCR 能力則必須保留。Python 套件與模型由安裝器下載，不把 venv 或模型權重內嵌到 Markdown。

### Windows：安裝 Python 轉換器

在命令提示字元執行（保留 `--with-ocr` 才會安裝 OCR）：

```text
"{{SYNC_ROOT}}\skills\doc-to-md\scripts\install.bat" --with-ocr
```

Windows 若跳出 SmartScreen，選「其他資訊」再選「仍要執行」。若找不到 Python，請到 python.org 安裝 Python 3.12 或更新版本，且安裝時務必勾選 `Add Python to PATH`，安裝完關閉命令提示字元或 PowerShell 後重開。

### 本機轉換器驗證

Mac / Linux：

```bash
{{CODEX_HOME}}/doc-to-md/doc-to-md --help
```

Windows：

```text
%USERPROFILE%\.codex\doc-to-md\doc-to-md.bat --help
```

合理結果是看到 `doc_md_router.py` 的自動路由參數說明。

## 驗證

```bash
test -f "{{SYNC_ROOT}}/skills/doc-to-md/SKILL.md" && echo "doc-to-md SKILL.md ok"
test -f "{{SYNC_ROOT}}/skills/doc-to-md/scripts/doc_md_router.py" && echo "router script ok"
test -f "{{SYNC_ROOT}}/skills/doc-to-md/scripts/doc_to_md.py" && echo "converter script ok"
test -f "{{SYNC_ROOT}}/skills/doc-to-md/scripts/vlm_prep.py" && echo "vlm prep script ok"
test -f "{{SYNC_ROOT}}/skills/doc-to-md/scripts/combined_kb.py" && echo "combined script ok"
test -f "{{SYNC_ROOT}}/skills/doc-to-md/scripts/validate_kb.py" && echo "validator script ok"
test -f "{{SYNC_ROOT}}/skills/doc-to-md/scripts/package_kb.py" && echo "package script ok"
test -f "{{SYNC_ROOT}}/skills/doc-to-md/scripts/requirements.txt" && echo "requirements ok"
test -f "{{SYNC_ROOT}}/skills/doc-to-md/references/combined-routing-guide.md" && echo "routing guide ok"
test -f "{{SYNC_ROOT}}/skills/doc-to-md/references/full-usage.md" && echo "full usage ok"
```

合理結果是每一行都顯示 `ok`。

## 使用方式

安裝後可用下列語句觸發：

- 「使用 doc-to-md 把這個 PDF 轉成 Markdown」
- 「把這本 EPUB 轉成 Obsidian 筆記」
- 「把這份掃描 PDF 轉成 Markdown」
- 「把 PDF 裡面的圖表也解讀成文字」
- 「這份文件請自動判斷需不需要 VLM」
- 「把 TXT 整理成帶 YAML frontmatter 的 Markdown」
- 「把這份 Word 報告轉成知識庫」
- 「把這個資料夾裡的文件全部轉成 Markdown」
- 「轉成繁體中文 Markdown 並加章節摘要」
- 「圖文合併成一個 Markdown，並附 manifest」

## 預設工作流程

1. 確認來源格式是 PDF、EPUB、TXT、Word（.docx）、圖片檔、圖片資料夾或文件資料夾；舊版 .doc、PowerPoint、Excel 等其他 Office 檔改用 anydoc。
2. 優先使用 `scripts/doc_md_router.py` 做自動路由。
3. EPUB/TXT/DOCX 或純文字 PDF：使用 `doc_to_md.py` 轉出文字 Markdown。Word 依標題樣式切章節、表格轉 Markdown 表格；圖片與文字方塊不轉入，會印出數量提醒。
4. 掃描或混合 PDF：有選用 OCR 時先本機辨識並保留原生文字頁；缺 OCR 時沿用 VLM。圖片與圖片資料夾維持 `vlm_prep.py`。
5. 文字 PDF 但含嵌入圖表、向量圖表頁或 Exhibit/Figure caption：先跑 `doc_to_md.py`，再跑 `vlm_prep.py --mode figures`。
6. 使用者要單一 PDF 圖文檔時，加 `--output-mode combined`；這是 page-adjacent，不宣稱依 PDF 座標精準定位。
7. 轉出後補 YAML frontmatter、章節摘要 callout、關鍵字、圖像解讀與 Obsidian-friendly 結構。
8. 先用 `validate_kb.py` 驗證，再用 `package_kb.py` 原子打包 Markdown 與實際引用的 assets。

## 踩坑紀錄

### 1. 只裝 SKILL.md 不夠

`doc-to-md` 必須包含 `scripts/doc_md_router.py`、`scripts/doc_to_md.py`、`scripts/combined_kb.py`、`scripts/vlm_prep.py`、`scripts/validate_kb.py`、`scripts/package_kb.py`、`requirements.txt`、`install.sh`、`install.bat`、`tests/` 與 `references/`。

### 2. 轉換器 runtime 和共用 skill 主版本位置不同

共用 skill 放在 `{{SYNC_ROOT}}/skills/doc-to-md/`；本機轉換器預設安裝到 `{{CODEX_HOME}}/doc-to-md/` 或 Windows 的 `%USERPROFILE%\.codex\doc-to-md\`。後者是三 Agent 共用的本機 runtime 習慣路徑，不代表只能由 Codex 執行。

### 2.1 外層安裝包和內嵌 Skill 路徑不同

原始 `doc-to-md-安裝包_v1.4.6.zip` 的 `install.sh` / `install.bat` 假設旁邊有 `skill.zip`。本懶人包改成自含式有序號文件後，installer 會被放在 `{{SYNC_ROOT}}/skills/doc-to-md/scripts/`，所以內嵌版本已調整為：優先讀取上一層 `{{SYNC_ROOT}}/skills/doc-to-md/scripts/requirements.txt` 與 `doc_to_md.py`；若找不到，才退回原始安裝包的 `skill.zip` 模式。

### 3. PDF 系統能力和 doc-to-md 不同

Codex 的文件 / PDF 系統能力可用於解析或視覺 QA；`doc-to-md` 是自訂轉 Markdown workflow。不要把它當成系統 PDF plugin 的替代品。

### 4. 掃描版 PDF 不再只提示 OCR

本版 `doc_md_router.py` 逐頁判斷掃描內容。有選用 RapidOCR 依賴時，先產生本機 OCR 草稿和可疑頁紀錄；沒有 OCR 時保留 VLM。機器未發現疑點不代表內容一定正確，仍須依校對流程驗收。

### 5. 舊來源文件殘留單一工具路徑

部分 reference 內可能保留 `{{SYNC_ROOT}}/skills/...` 作為來源範例。正式安裝與使用請以 `{{SYNC_ROOT}}/skills/doc-to-md/` 與本文指令為準。

### 6. 搬移過的 venv 可能保留舊 pip shebang

舊 runtime 若從 `~/.doc-to-md` 搬到 `~/.codex/doc-to-md`，`venv/bin/pip` 可能仍指向舊路徑而回傳 exit 126。v1.6.0 安裝器一律使用 `venv/bin/python3 -m pip`，不依賴可漂移的 pip shebang。

### 7. Router 不可回頭呼叫自己

`doc-to-md` 是 router 啟動器；文字分流必須呼叫 `doc-to-md-text`，否則安裝後會無限遞迴。本版有公開契約測試防止回歸。

## 最終檢查清單

- [ ] `{{SYNC_ROOT}}/skills/doc-to-md/SKILL.md` 存在。
- [ ] `references/full-usage.md`、`references/installer-readme.md`、`references/usage-guide.md`、`references/combined-routing-guide.md`、`references/vlm-usage-guide.md`、`references/vlm-design-notes.md` 存在。
- [ ] `scripts/doc_md_router.py`、`scripts/doc_to_md.py`、`scripts/combined_kb.py`、`scripts/vlm_prep.py`、`scripts/validate_kb.py`、`scripts/package_kb.py`、`scripts/tests/`、`scripts/requirements.txt`、`scripts/install.sh`、`scripts/install.bat` 存在。
- [ ] `doc-to-md --help` 有 `--output-mode {separate,combined}`。
- [ ] `{{CODEX_HOME}}/doc-to-md/doc-to-md-text --help`、`{{CODEX_HOME}}/doc-to-md/vlm-to-md --help`、`{{CODEX_HOME}}/doc-to-md/doc-to-md-validate --help` 可正常顯示。
- [ ] `{{CODEX_HOME}}/doc-to-md/venv/bin/python3 -m unittest discover -s "{{SYNC_ROOT}}/skills/doc-to-md/scripts/tests" -v` 通過。
- [ ] Codex、Claude、AntiGravity 重載後，都可用「doc-to-md」、「PDF 轉 Markdown」、「掃描 PDF 轉 Markdown」、「VLM to MD」或「圖表解讀」觸發。

## 本機 OCR 擴充與校對

沿用本項完整內嵌安裝與同一個 `doc-to-md` skill。選用依賴以安裝當下最新相容套件為準，不另建 OCR skill、Agent 專屬 runtime 或桌面安裝器。

```bash
# Mac／Linux，首次需要網路下載依賴與公開模型；文件不會上傳給 OCR 服務
bash "{{SYNC_ROOT}}/skills/doc-to-md/scripts/install.sh" --with-ocr
# Windows：在命令提示字元執行同目錄的 install.bat --with-ocr

doc-to-md "scan.pdf" -o "100_Todo/projects/doc-to-md/scan/"
doc-to-md "mixed.pdf" -o "<out>" --output-mode combined
doc-to-md "scan.pdf" -o "<out>" --ocr force --pages 1-5
doc-to-md "scan.pdf" -o "<out>" --ocr off
```

- 每次 OCR 建立獨立執行目錄，不覆寫既有校對成果；保留原始文字、頁圖、manifest 和確認紀錄。
- 註記與正文分開。可疑頁先看圖再改字；原先鎖定頁發現錯誤時，先以 `ocr_review.py reopen` 留下看圖依據。
- 校對後逐頁 `approve`、整份 `finish`，再執行既有 validator 與 packager；缺頁、重複頁碼、來源毀損及轉換錯誤均不放行。
- 單一知識庫輸出仍是頁面相鄰，不宣稱依座標重建版面。表格、公式、手寫及複雜多欄需要助手或人工看圖。
- 完整指令、三 Agent adapter、模型快取與資料處理界線見內嵌 `references/ocr-workflow.md`。
- 新增檔案：`scripts/ocr_to_md.py`、`scripts/ocr_review.py`、`scripts/requirements-ocr.txt`、`scripts/tests/test_ocr_workflow.py`、`references/ocr-workflow.md`。已更新 router、combined、驗證／打包、Mac／Windows 安裝器與使用說明。

### 2026-11-30 更新：Word 與資料夾批次（doc-to-md 1.8.0）

- `doc-to-md "<報告>.docx" -o "<out>"`：用 python-docx 讀 Word，依標題樣式（或有大綱層級的自訂樣式）切章節，前兩層加摘要 callout；清單、表格（含合併儲存格）保留，自動目錄略過。安裝器會裝上 `python-docx`，既有安裝要重跑一次 `install.sh`／`install.bat`。
- `doc-to-md "<資料夾>"`：遞迴轉換底下所有 PDF、EPUB、TXT、DOCX，每個檔案各自走原本的分流，輸出到 `<資料夾>_md/<相對路徑>/<檔名>_<副檔名>/`；重跑會略過已轉過的檔案，加 `--overwrite` 才重轉。影像、其他 Office 檔與不支援的格式列出略過，`~$` 鎖定檔與隱藏檔忽略。
- 重新轉檔時，舊的知識庫會先備份成 `.bak-<時間>`。
- 簡轉繁只在原文確實是簡體時才做；繁體原文不再被改詞（例如「項目」變「專案」）。
- OCR 結束時「需看圖」頁超過三成，會說明比較像掃描太差（建議重掃）還是表格、圖片頁多（正常）。

### 2026-11-30 更新：OCR 只補文字層沒有的部分（doc-to-md 1.8.1）

- 文字層頁上若有文字層沒涵蓋的圖片，只把圖片區交給 OCR（先把原生文字塗白），方法記為 `mixed`、狀態 `需看圖`；圖中文字接在原生文字後面，位置要看圖調整。
- 掃描頁上看得見的數位文字（頁碼、戳記、頁首）照原樣保留、不經 OCR，避免 I／l／1、O／0 被猜錯；manifest 的 `native_lines` 列出保留的行。轉向的頁面座標也已換算。
- 文字層兩成以上是 U+FFFD、私用區或控制字元時視為亂碼，路由改送 OCR、整頁重新辨識。
- 所有選取頁都抽不到文字時整份失敗（結束代碼 1、manifest 記錄原因、不能確認或打包），改走 `--ocr off` 的看圖流程；只有一頁讀不到字則照常產生草稿並在報告標出。
- 引擎載入後用已安裝 RapidOCR 自帶的模型表核對模型 SHA-256（不鎖版本），`--doctor` 也會檢查；結果寫進 manifest 與報告。
- `doc-to-md` 新增 `--max-side`（頁圖長邊，預設 2400），和 `--pages` 一樣要搭配 `--ocr force`。
- 既有安裝要重跑一次 `install.sh --with-ocr`（Windows：`install.bat --with-ocr`）才會換上新腳本。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`doc-to-md`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- doc-to-md ----
mkdir -p "{{SYNC_ROOT}}/skills/doc-to-md"
# doc-to-md/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/SKILL.md" <<'AGENT_LAZYPACK_DOC_TO_MD_SKILL_MD_0E95F5A366'
---
name: doc-to-md
description: "要把 PDF、EPUB、Word／Office、掃描檔、截圖、圖片或整個資料夾轉成 Markdown，或用本機 OCR 校對掃描 PDF 時使用。"
metadata:
  version: "1.8.2"
  last-updated: "2026-11-30"
---

# doc-to-md Skill

Convert PDF / TXT / EPUB / Word (.docx) / other Office documents / scanned
PDFs / image-heavy PDFs / images, one file or a whole folder, to clean
Markdown. The skill combines the original text-first `doc-to-md` workflow with
the VLM-to-MD visual workflow, plus an `anydoc` route for the Office formats it
does not read itself.

**Routing model:**
- `doc_to_md.py` handles text-first PDFs, EPUB, TXT, and Word `.docx` (Word
  heading styles become the sections; tables become Markdown tables).
- `doc_md_router.py` given a folder converts every document in it, each through
  the same routing, into one output folder per file.
- `ocr_to_md.py` handles scanned/mixed PDFs with optional local RapidOCR;
  `ocr_review.py` protects original text and verifies page-level review.
- `vlm_prep.py` handles the scanned-PDF fallback, screenshots/photos, and visual content
  such as charts, tables, framework diagrams, vector exhibits, and image-only
  pages.
- `doc_md_router.py` is the default entrypoint. It inspects the input and calls
  the right script automatically.
- `combined_kb.py` creates one PDF Markdown file with visuals placed after the
  text from their source page, plus a deterministic manifest. It does not claim
  PDF-coordinate placement.
- `validate_kb.py` rejects unfinished summaries, unchecked visual placeholders,
  broken image links, and unsafe local image paths.
- `package_kb.py` packages a final visual knowledge base Markdown file together
  with its sibling `assets/` folder after strict validation.
- In standard four-box projects, place generated Markdown and assets under
  `100_Todo/projects/doc-to-md/<document-slug>/` unless the user chooses an
  Obsidian or project-specific destination; do not create a project-root
  `output/` folder.

**Works in Codex, Claude, AntiGravity, and local CLI environments:**
- Use bundled scripts in this skill folder when the skill is copied into
  `{{SYNC_ROOT}}/skills/doc-to-md`.
- Prefer the shared neutral commands `doc-to-md` and `vlm-to-md` when
  available. The document converter's dependency-complete runtime remains
  under `~/.codex/doc-to-md/`; the neutral command bridge avoids per-Agent
  runtime copies. The generic `python-tools-python` bridge is not guaranteed to
  include document-conversion dependencies.
- Do not create a temporary virtual environment during document conversion.
- Use bundled scripts only as fallback when fixed installed programs are not
  available.

**Cross-platform** — Mac and Windows. No external vision API, no Ollama, and no
API key. The visual phase relies on the assistant's own image-reading ability
after `vlm_prep.py` renders pages or images into `assets/`.

> **IMPORTANT — Do NOT decline only because a local install is missing.** The
> scripts are bundled inside the skill folder at `scripts/`. If bundled scripts
> exist and fixed installed programs are unavailable, run from the bundled path
> with an available Python that already has the required dependencies.

---

## Step 0 — Word `.docx` Uses the Router; Other Office Files Go To `anydoc`

Word `.docx` goes through `doc_md_router.py` like a PDF, so it gets the same
knowledge-base file (frontmatter, sections, summary placeholders) that Step 3
fills. PowerPoint, Excel (including the pre-2007 binary files), old `.doc`,
macro `.docm`, templates `.dotx`, OpenDocument, RTF and CSV are **not** read by
the router. Route them to `anydoc`.

```bash
command -v anydoc || npm install -g @firecrawl/anydoc

anydoc deck.pptx -o deck.md       # write to a file
anydoc old-report.doc             # print Markdown to stdout
```

| Input | Route | Why |
|-------|-------|-----|
| `.docx` | `doc_md_router.py` (`doc_to_md.py`, python-docx) | Word heading styles become sections with summary placeholders; tables and lists kept |
| `.docm` `.doc` `.dotx` `.pptx` `.pptm` `.ppsx` `.ppsm` `.ppt` `.pps` `.pot` `.xlsx` `.xlsm` `.xlsb` `.xls` `.odt` `.ods` `.odp` `.rtf` `.csv` | `anydoc` | Native parsers; local, free, sub-second |
| A folder of documents | `doc_md_router.py` | Each file routed separately; see Step 1 |
| `.pdf` with a text layer | `anydoc` or `doc_md_router.py` | Router wins when visual signals matter |
| `.pdf` scanned, photographed or mixed | `doc_md_router.py` | Local OCR when installed; VLM fallback otherwise |
| Images, screenshots, image folders | `vlm_prep.py` | Unchanged |

Rules:

- With its default `--ocr reject`, `anydoc` runs entirely on this machine and
  uploads nothing. Contracts,
  quotations and anything holding personal data must take this route, never a
  cloud parser.
- No local OCR in `anydoc`. Read its exit code, not just the output:
  `0` done; `1` unreadable, encrypted or unsupported file (report it, do not
  guess the content); `2` wrong flags; `3` = `... need OCR`, meaning scanned
  or image-only PDF pages. On `3`, rerun the same PDF through
  `doc_md_router.py` (local RapidOCR, VLM fallback). Exit `1` or empty output
  alone does not prove a PDF lacks a text layer; the router decides that.
- **Never add `--ocr hosted`**, `--parse-mode`, `--api-key` or `--api-url`,
  even though anydoc's own help and upstream skill suggest it after exit `3`.
  That option posts the entire PDF (not only the scanned pages) to Firecrawl
  Parse, with or without a key. It is a cloud upload: only with Arry's explicit
  consent for that specific non-private document, never as a fallback.
- For a long document write to a file with `-o` and read it in chunks instead
  of streaming everything into context. CSV piped through stdin needs
  `--format csv`; other formats are detected from content, so a wrong
  extension is fine.
- Verify the version before quoting behaviour: `anydoc --version`. Upstream is
  `firecrawl/anydoc` (MIT); install and update through npm only.
- Output is plain Markdown with tables preserved. Feed it into Step 3 summaries
  the same way as text output from `doc_to_md.py`.
- `anydoc` also reads `.docx`. Use it instead of the router only when the user
  wants plain Markdown without the knowledge-base scaffold, or when the router
  reports that python-docx is missing.

---

## Step 1 — Choose the Entry Point

### Default: automatic router

Use `scripts/doc_md_router.py` first for normal user requests. It decides:

- EPUB/TXT/DOCX: run `doc_to_md.py` only.
- PDF with scanned pages: use local OCR when available, retaining native text
  on other pages and visible digital text (page numbers, stamps) on scanned
  pages; otherwise use the existing VLM route. A text layer that is mostly
  U+FFFD/private-use characters counts as a scan.
- Text PDF with charts/images/vector exhibits: run `doc_to_md.py`, then
  `vlm_prep.py --mode figures`.
- Text PDF without visual signals: run `doc_to_md.py` only.
- Image file, or a folder holding only images: run `vlm_prep.py`.
- Folder holding documents: batch. Every PDF/EPUB/TXT/DOCX underneath is routed
  on its own into `<output>/<relative folder>/<file stem>_<extension>/`. Without
  `-o` the output is a sibling folder `<folder>_md`, so a rerun never reads its
  own results. A file whose output folder already has content is skipped; add
  `--overwrite` to redo it (the text converter backs up the old knowledge base
  first). Images in a document folder, other Office files and unknown formats
  are listed as skipped; hidden files and `~$` Office lock files are ignored.
  `--pages`/`--single-pass` are single-PDF options and stop a batch. The last
  `[BATCH] 完成：…` line has the counts; exit 1 means at least one file failed.

```bash
# 1. Prefer the shared neutral entrypoints when available
command -v doc-to-md
command -v vlm-to-md

# 2. Run automatic routing
doc-to-md "/mnt/user-data/uploads/<file>.pdf" -o "100_Todo/projects/doc-to-md/<document-slug>/"

# 3. Optional: one page-adjacent PDF Markdown plus manifest
doc-to-md "/mnt/user-data/uploads/<file>.pdf" -o "<out>" --output-mode combined

# 4. Word file, or a whole folder of documents
doc-to-md "<report>.docx" -o "100_Todo/projects/doc-to-md/<document-slug>/"
doc-to-md "<project folder>" -o "100_Todo/projects/doc-to-md/<batch-slug>/"
```

If the current system `python3` cannot import PyMuPDF for PDF routing, run the
router with the Python from the fixed text converter install:

```bash
~/.codex/doc-to-md/venv/bin/python3 scripts/doc_md_router.py "<file>.pdf" -o "<out>" --bundled-only
```

This uses the already installed Terminal environment. Do not create a one-off
`/tmp` or `/private/tmp` Python environment just to run this skill.

If `scripts/doc_md_router.py` is not at the expected relative path, search the
Skill folder:
```bash
find . -name doc_md_router.py 2>/dev/null | head -3
```

### Manual override

Use direct scripts only when the user explicitly asks for a specific path:

- Text only: `python3 scripts/doc_to_md.py --auto "<input>" -o "<out>"`
- Visual only: `python3 scripts/vlm_prep.py --mode auto "<input>" -o "<out>"`
- Force visual on a text PDF: `python3 scripts/doc_md_router.py "<input.pdf>" -o "<out>" --visual force`
- Disable visual pass: `python3 scripts/doc_md_router.py "<input.pdf>" -o "<out>" --visual off`
- Higher visual DPI: `python3 scripts/doc_md_router.py "<input.pdf>" -o "<out>" --dpi 200`
- One page-adjacent PDF Markdown: `python3 scripts/doc_md_router.py "<input.pdf>" -o "<out>" --output-mode combined --bundled-only`

### Fixed Terminal installs

Prefer these neutral commands after installation:

- **Router:** `doc-to-md`
- **VLM:** `vlm-to-md`
- **Bundled-script Python:** `~/.codex/doc-to-md/venv/bin/python3`
- **Direct fallback:** `~/.codex/doc-to-md/doc-to-md`

These are stable user-level tools, not temporary environments. Use them before
attempting dependency installation.

Detect OS:
```bash
python3 -c "import platform; print(platform.system())"
```

If neither Option A nor Option B is available, instruct the user to install using the bundled local installers:

- Mac/Linux installer: `scripts/install.sh`
- Windows installer: `scripts/install.bat`
- Full installation guide: `references/installer-readme.md`
- Text usage guide: `references/full-usage.md`
- VLM usage guide: `references/vlm-usage-guide.md`

The local installers create `~/.codex/doc-to-md/` (Mac/Linux) or
`%USERPROFILE%\.codex\doc-to-md\` (Windows), install Python dependencies in a venv,
copy all Python scripts, and create command-line launchers.

---

## Step 2 — Interpret the Routing Result

For local OCR, `[ROUTE] Local OCR selected` prints the candidate page numbers.
Each `[OCR]` line records the page, method, and review status. When more than
30% of pages need visual review, a final `[OCR]` line (also in `報告.txt`) says
whether that looks like a poor scan worth rescanning or simply pages full of
tables, columns and pictures. If no selected page yields any text, the run exits
1 with `[ERROR]` and cannot be approved or packaged; send photos and handwriting
through `--ocr off` instead. Read
`references/ocr-workflow.md` before editing an OCR draft: this output has
protected body ranges and a separate review ledger. It must not be edited
using the VLM placeholder workflow below.

The router prints `[ROUTE]` lines before running scripts. Use them to explain
what happened:

| Signal | Meaning | Route |
|--------|---------|-------|
| `scanned: true` | Sample has little extractable text | OCR candidates are checked across all pages; VLM is fallback |
| `embedded_figures_sample > 0` | Text PDF contains extractable figures | Text + VLM figures |
| `vector_pages_sample > 0` | Text PDF likely has vector charts | Text + VLM figures |
| `caption_pages_sample > 0` | Text PDF has Exhibit/Figure labels | Text + VLM figures |
| no visual signals | Mostly text | Text only |

**Common router flags:**
| Flag | Effect |
|------|--------|
| `--visual auto` | Auto-detect VLM need |
| `--visual force` | Run VLM wherever supported |
| `--visual off` | Skip VLM for PDFs |
| `--vlm-mode pages` | Render full pages |
| `--vlm-mode figures` | Extract figures/charts |
| `--vlm-mode both` | Full pages plus figures |
| `--dpi 200` | Increase visual render quality |
| `--vector-threshold 20` | A page with at least this many drawn vector objects is rendered as a chart page (default 25); lower it when vector charts are missed |
| `--no-vector-pages` | Embedded images only: skip drawn-chart pages and the Exhibit/Figure caption backfill |
| `--raw-figures` | Take embedded images as stored (transparent ones may turn black); default re-renders on white |
| `--no-convert-chinese` | Skip Simplified→Traditional conversion |
| `--output-mode separate` | Preserve separate text and visual outputs; default behavior |
| `--output-mode combined` | PDF only: create one page-adjacent Markdown plus manifest |
| `--bundled-only` | Ignore fixed installers and run the bundled scripts with the current Python |
| `-o DIR` | Output directory (default: same folder as input) |
| `--ocr auto\|force\|off` | Auto-select local OCR, require OCR, or keep existing VLM behavior |
| `--pages 1-5,8` | OCR page subset; requires `--ocr force` |
| `--single-pass` | Skip the scale-comparison pass; requires `--ocr force` |
| `--max-side 3200` | OCR page-image long side (default 2400, 600–5000) for small print; requires `--ocr force` |
| `--overwrite` | Folder batch: redo files that already have output |

**Supported formats:** `.pdf` `.epub` `.txt` `.docx` plus images
(`.png`, `.jpg`, `.jpeg`, `.webp`, `.bmp`, `.tif`, `.tiff`, `.gif`), image
folders, and folders of documents.

**Simplified → Traditional:** the text converter converts only when the text is
actually Simplified (2% or more of its Han characters exist only in Simplified
form). Word-level conversion would otherwise rewrite a Traditional document
(項目 → 專案, 信息 → 訊息). A Traditional file that quotes Simplified passages
keeps them as written; `doc_to_md.py --force-convert-chinese` converts anyway.
OCR output stays character-level (`s2t`) as before.

**Word specifics:** sections come from Word heading styles (Heading 1–9, or any
style with an outline level), renumbered so the top level is `##`; the top two
levels get summary placeholders, deeper headings stay plain. A file without
heading styles falls back to the text patterns used for TXT. The Title-style
paragraph, else the file name, is the document title; the file's stored title
property is ignored because it is often a template leftover such as
`Word Document`. A generated table of contents is skipped. Images, text boxes,
headers, footers, footnotes and comments are **not** converted: the run prints
`[WARN]` with the number of images and text boxes, and their content must be
checked visually or through `anydoc` before the knowledge base is called
complete. Encrypted or damaged files stop with an error instead of an empty
result.

After running:

- Text output path is printed as `[DONE] Markdown saved to: ...`.
- VLM scaffold path is printed as `[DONE] scaffold saved to: ...`.
- Combined output paths are printed as `[DONE] Combined Markdown: ...` and
  `[DONE] Manifest: ...`.

---

## Step 3 — Fill Text Summaries and Visual Placeholders

### OCR output

Use [OCR workflow](references/ocr-workflow.md). Read the report and immutable
manifest; view the source image before changing a flagged page. Add headings
and summaries in `doc-md-notes` ranges, never inside protected body ranges.
If a supposedly clean page is wrong, view its image and use `ocr_review.py reopen`
with a reason before correcting it. Do not edit the original snapshot or manifest.
Approve each completed page, run `finish`, then the same validator and packager.
Do not label an unreviewed draft final or guess illegible characters.

### Text output from `doc_to_md.py`

Read the output Markdown file and fill every `> [!note] 章節摘要` callout block.
Each placeholder looks like:

```
> [!note] 章節摘要
> **摘要**：（AI 助手將在此填入本節摘要）
> **關鍵字**：（AI 助手將在此填入關鍵字）
```

Replace with real content based on the section text below each heading, e.g.:

```
> [!note] 章節摘要
> **摘要**：本章探討習慣的神經學基礎，說明「提示—慣性—獎勵」迴路如何在大腦中形成…
> **關鍵字**：習慣迴路、基底核、自動化行為、獎勵系統
```

**Annotation rules:**
- 摘要：2–4 句話，涵蓋本節核心論點（繁體中文）
- 關鍵字：4–8 個詞，逗號分隔
- Do NOT change any other content — only replace the placeholder lines inside the callout
- Keep all `^anchor-id` tags intact
- If a section is very short (<200 chars), write 摘要：「本節內容過短，請參閱原文。」

**Reading large files:** Use offset+limit to read in 300-line chunks. Process all `> [!note]` blocks across the entire file.

### Visual output from `vlm_prep.py`

The VLM scaffold file is named `*_VLM待解讀.md` and contains `assets/.../*.png`
links. For each image item:

- Open the referenced PNG before writing any description. Change `⬜ 未檢視` to
  `✅ 已檢視` only after that image was actually opened in this session; text from
  the PDF body or memory does not count, and no chart may be left at `⬜`.
- For charts, tables, framework diagrams, and vector exhibits, read title,
  labels, axes, numbers, and source lines from the image. If unreadable, write
  `圖中未能辨識`; do not invent values or sources.
- For scanned/image-only PDF pages, transcribe visible page text into Markdown
  and add a short visual description when useful.
- For decorative photos, write a concise one-sentence description.
- Replace only the placeholder block. Do not change image links, headings, or
  anchors.
- Process large visual sets in batches of 5-10 images.

If final delivery needs to preserve images, run:

```bash
python3 scripts/validate_kb.py "<final_visual.md>"
python3 scripts/package_kb.py "<final_visual.md>"
```

Packaging is strict by default: unresolved AI summary markers, `⬜ 未檢視`,
broken image links, or unsafe paths stop before any existing zip is replaced.
Use `--allow-incomplete` only when the user explicitly wants a draft package;
broken links and unsafe paths still fail.

---

## Step 4 — Save and Merge When Both Pipelines Run

After filling text callouts and VLM placeholders, overwrite the generated files
in place.

When both pipelines run on the same PDF in the default `separate` mode:

1. Keep the `doc_to_md.py` Markdown as the main text knowledge base.
2. Use the VLM scaffold as a visual companion knowledge base, or paste each
   chart/table description back near the corresponding chapter or page in the
   text Markdown when the location is clear.
3. If exact placement is uncertain, keep a separate `視覺知識庫` section instead
   of guessing.
4. Package visual Markdown with `assets/` when delivering or moving the file.

When the user wants one file, use `--output-mode combined`. The resulting
`*_完整知識庫.md` places each extracted visual after the text from its
source page and records `layout: page-adjacent`; it does not infer exact bounding
box placement. A short line that starts with a numbered label such as
`Exhibit 3`, `Figure 2.1`, `Table 4`, `圖 3` or `表二` becomes a `###` heading, so
English reports without 第X章 markers still get an outline. Fill all summary and
visual placeholders before strict packaging.

**Text final filename format:** `{Author}_{Title}_知識庫.md`

**Visual final filename format:** `{Title}_視覺知識庫.md`

**Combined filename format:** `{Title}_完整知識庫.md` plus `{Title}_manifest.json`

---

## Agent Adapters and Verification

- **共用步驟:** Use the same router flags, output contracts, completeness
  validation, and packaging behavior in all three Agents.
- **Codex adapter:** Use local shell commands and the shared neutral runtime;
  inspect rendered images with Codex image tools before replacing placeholders.
- **Claude adapter:** Use the same shared scripts and runtime bridge; use Claude's
  native image-reading tool for the visual pass.
- **AntiGravity adapter:** Use the same shared scripts and runtime bridge; use
  AntiGravity's native image-reading adapter for the visual pass.
- **Fallback:** If a native image tool is unavailable, keep placeholders and do
  not package as final. Missing optional OCR dependencies fall back to VLM in
  `--ocr auto`; `--ocr force` reports an error. Native image review follows the
  same authorization for document content as the current assistant session;
  local OCR alone does not upload content. Never invent unreadable values or sources.
- **驗證:** Run `validate_kb.py`, then `package_kb.py`; for code changes also
  run `python3 -m unittest discover -s scripts/tests -v` with the installed
  doc-to-md Python.

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `No module named 'fitz'` with system or generic shared Python | Use `doc-to-md`, or run the bundled router with the dependency-complete `~/.codex/doc-to-md/venv/bin/python3`; do not assume `python-tools-python` contains document dependencies |
| Fixed text converter missing | Re-run the `doc-to-md` Terminal installer |
| Fixed VLM converter missing | Re-run the `vlm-to-md` Terminal installer |
| Garbled characters | Try `--no-convert-chinese`. A layer of mostly U+FFFD/private-use characters already goes to OCR. Normal-looking but wrong characters are not detected; a scan with such an old text layer shows as `需看圖`, so correct it from the page image |
| `MODEL_SHA256=mismatch` from `--doctor` | Delete the named model file, then rerun `ocr_to_md.py --doctor --warmup` to download it again |
| `.docx` says python-docx is missing | Re-run the installer (`scripts/install.sh` or `install.bat`), or use `anydoc` for plain Markdown |
| `.docx` output lacks pictures or text-box text | Expected; the `[WARN]` line counts them. Check them visually or with `anydoc` |
| Word sections look wrong | The file has no heading styles; output falls back to text patterns. Ask the author for a styled copy or fix headings after conversion |
| Folder batch skipped everything | Every file already had output; add `--overwrite`, or pick a new `-o` |
| Batch output names all look alike | Each file has its own `<stem>_<extension>` folder; do not flatten them into one folder |
| Scanned PDF warning | Use the router; enable optional OCR with `scripts/install.sh --with-ocr` or `scripts/install.bat --with-ocr`, or keep VLM fallback |
| Text PDF has charts not in Markdown | Use the router default or `--visual force --vlm-mode figures`; vector charts still missed → `--vector-threshold 20`, blurry → `--dpi 200` |
| VLM scaffold has many images | Fill in batches of 5-10 images |
| Image links break after moving Markdown | Run `package_kb.py` and move the resulting zip |
| Packaging says knowledge base is incomplete | Fill all summary/visual placeholders; use `--allow-incomplete` only for an explicitly requested draft |
| 0 sections detected | Unusual headings — output still usable, no chapter splits |
| EPUB shows empty chapters | Some DRM-protected EPUBs block extraction; remove DRM first |
| Skill tries to create a temporary venv | **Wrong** — call the fixed Terminal installs first; use bundled scripts only as fallback |
| Skill says "this requires local install" | **Wrong** — prefer fixed installs when present, but bundled scripts are still a fallback |

Do not use OCR to bypass DRM, infer missing text, or silently rewrite an author's
wording. If a page conversion fails, its image is unreadable, or a review gate
fails, retain the draft and report the unresolved page. Final acceptance requires
successful page conversion, per-page review, intact sources, summaries and keywords,
`ocr_review.py finish`, `validate_kb.py`, and portable packaging without errors.
AGENT_LAZYPACK_DOC_TO_MD_SKILL_MD_0E95F5A366

# doc-to-md/references/combined-routing-guide.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/references/combined-routing-guide.md")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/references/combined-routing-guide.md" <<'AGENT_LAZYPACK_DOC_TO_MD_REFERENCES_COMBINED_ROUTING_GUIDE_MD_54C5AB0C8B'
# doc-to-md Combined Routing Guide

This guide defines the unified text/VLM router, the optional one-file PDF mode,
and the final validation boundary.

## Bundled Scripts

| Script | Role |
|---|---|
| `scripts/doc_md_router.py` | Default entrypoint and format/visual-signal router. |
| `scripts/doc_to_md.py` | Text-first PDF / EPUB / TXT converter. |
| `scripts/vlm_prep.py` | Scanned-page, image, chart, table, diagram, and vector-exhibit preprocessor. |
| `scripts/combined_kb.py` | Creates one page-adjacent PDF Markdown plus a JSON manifest. |
| `scripts/validate_kb.py` | Rejects unfinished placeholders, broken links, and unsafe image paths. |
| `scripts/package_kb.py` | Strictly validates, then atomically packages Markdown and referenced assets. |

## Default Decision Rules

1. EPUB or TXT runs the text converter only.
2. An image or image folder runs visual preprocessing and requires an Agent
   image-reading pass.
3. A low-text-density PDF renders full pages.
4. A text PDF with embedded figures, vector-heavy pages, or Exhibit/Figure
   captions runs text conversion plus visual extraction.
5. A text PDF without visual signals runs text conversion only.

The default `--output-mode separate` preserves independent text and visual
files. `--output-mode combined` is PDF-only and produces:

- `{stem}_完整知識庫.md`
- `{stem}_manifest.json`
- `assets/{stem}/...` when visuals are found

Combined layout is `page-adjacent`: each image follows the text extracted from
its source page. It is not PDF-coordinate or bounding-box placement.

## Commands

Prefer the shared neutral entrypoints; do not create a temporary environment
for a single conversion.

```bash
command -v doc-to-md
command -v vlm-to-md
```

Automatic separate output:

```bash
doc-to-md "input.pdf" -o "100_Todo/projects/doc-to-md/<document-slug>/"
```

One page-adjacent PDF Markdown plus manifest:

```bash
doc-to-md "input.pdf" \
  -o "100_Todo/projects/doc-to-md/<document-slug>/" \
  --output-mode combined
```

Bundled fallback with the fixed document-converter Python:

```bash
~/.codex/doc-to-md/venv/bin/python3 scripts/doc_md_router.py "input.pdf" \
  -o "100_Todo/projects/doc-to-md/<document-slug>/" \
  --output-mode combined \
  --bundled-only
```

The generic `python-tools-python` bridge is not the document converter's
dependency boundary and may omit packages such as PyMuPDF, EbookLib, or
chardet.

Force visual rendering or disable it:

```bash
doc-to-md "input.pdf" -o "<out>" --visual force
doc-to-md "input.pdf" -o "<out>" --visual off
```

Validate and package a completed knowledge base:

```bash
python3 scripts/validate_kb.py "<out>/input_完整知識庫.md"
python3 scripts/package_kb.py "<out>/input_完整知識庫.md"
```

The packager refuses unresolved summary markers, `⬜ 未檢視`, broken
image links, and paths outside the package boundary. `--allow-incomplete` is an
explicit draft-only override for placeholders; it never bypasses link or path
safety checks.

## Visual Accuracy Rules

- Open every referenced image before replacing its placeholder.
- Read numbers, labels, titles, and sources directly from the image.
- If unreadable, write `圖中未能辨識`; never invent values or sources.
- For scanned pages, transcribe visible text into Markdown.
- Preserve source-page comments, image links, headings, and anchors.

## Agent Contract

Codex, Claude, and AntiGravity use the same scripts, arguments, output layout,
validation, and packaging rules. Only the native image-reading adapter differs.
If an Agent cannot inspect the images, leave the placeholders unresolved and do
not present the package as final.
AGENT_LAZYPACK_DOC_TO_MD_REFERENCES_COMBINED_ROUTING_GUIDE_MD_54C5AB0C8B

# doc-to-md/references/full-usage.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/references/full-usage.md")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/references/full-usage.md" <<'AGENT_LAZYPACK_DOC_TO_MD_REFERENCES_FULL_USAGE_MD_7426916E96'
# doc-to-md 使用說明

> 把 PDF / EPUB / TXT 轉成 Markdown 知識庫，搭配 AI 助手自動寫章節摘要

---

## 運作原理

doc-to-md 分成兩個階段，各自負責不同的事：

```
┌─────────────────────────────┐     ┌─────────────────────────────┐
│  Phase 1：本地轉換（免費）    │     │  Phase 2：AI 助手摘要        │
│  ─────────────────────────  │     │  ─────────────────────────  │
│  你的電腦上執行              │ ──→ │  當前 Agent 執行              │
│  不花任何 token              │     │  消耗 模型 token           │
│  不需要網路                  │     │  需要 AI 助手帳號            │
│                             │     │                             │
│  • PDF/EPUB/TXT 文字提取     │     │  • 讀取轉好的 Markdown       │
│  • 章節結構偵測              │     │  • 為每個章節寫摘要           │
│  • 簡體→繁體中文轉換         │     │  • 填入關鍵字                │
│  • 頁首頁尾去除              │     │  • 存檔                     │
│  • 斷行合併                  │     │                             │
│  • YAML frontmatter 生成     │     │                             │
│  • Obsidian 錨點標記         │     │                             │
└─────────────────────────────┘     └─────────────────────────────┘
      Python 腳本（本地）                  AI 助手（雲端）
```

**重點：Phase 1 完全免費、離線、不花 token。** 即使你沒有 AI 助手帳號，Phase 1 產出的 Markdown 也已經是可用的知識庫——只是少了章節摘要。

---

## 哪些功能在本地運行（不花 token）

| 功能 | 在哪裡執行 | 花 token 嗎 |
|------|-----------|------------|
| PDF 文字提取 | 本地（PyMuPDF） | 不花 |
| EPUB 內容提取 | 本地（ebooklib） | 不花 |
| TXT 編碼偵測 | 本地（chardet） | 不花 |
| 簡體→繁體轉換 | 本地（OpenCC） | 不花 |
| 章節標題偵測 | 本地（正則比對） | 不花 |
| 頁首頁尾去除 | 本地（統計分析） | 不花 |
| 斷行合併 | 本地（規則判斷） | 不花 |
| YAML frontmatter | 本地（自動生成） | 不花 |
| Obsidian 錨點 | 本地（自動編號） | 不花 |
| **章節摘要撰寫** | **AI 助手** | **花 token** |
| **關鍵字提取** | **AI 助手** | **花 token** |

**結論：90% 的工作在本地完成，只有「寫摘要」這一步用到 AI 助手。**

---

## Token 消耗估算

AI 助手在 Phase 2 需要讀取整份 Markdown 並填寫摘要。消耗量取決於檔案大小：

| 原始檔案大小 | 轉換後 Markdown | 模型 token 估算 | 免費帳號夠用嗎 |
|------------|----------------|-------------------|--------------|
| < 1 MB（短文/報告） | ~50 KB | ~20K tokens | 輕鬆夠用 |
| 1-5 MB（一般書籍） | 100-300 KB | 50-100K tokens | 夠用 |
| 5-20 MB（大部頭）| 300 KB - 1 MB | 100-300K tokens | 可能需分次 |
| > 20 MB（超大檔） | > 1 MB | > 300K tokens | 需要 Pro 帳號或分次處理 |

> **省 token 技巧**：Phase 1 轉換完之後，你可以只讓 AI 助手處理「你需要的章節」，不必一次處理整本書。

---

## Context 限制與解決方案

### 什麼是 Context 限制？

AI 助手每次對話能處理的文字量有上限（稱為 context window）。如果你的 Markdown 檔案太大，AI 助手可能無法一次讀完。

### 會遇到限制嗎？

| 情境 | 會遇到嗎 | 說明 |
|------|---------|------|
| 一般書籍（200-400 頁） | 通常不會 | 轉換後約 100-200 KB，AI 助手可以處理 |
| 大部頭（500+ 頁） | 可能會 | 轉換後可能超過 300 KB |
| 多本書一次處理 | 一定會 | 請一本一本處理 |

### 如果遇到了怎麼辦？

**方法 1：分段處理（推薦）**

跟 AI 助手說：
```
幫我處理這個 Markdown 的前 300 行摘要：/path/to/file.md
```
完成後再說：
```
繼續處理第 301 行到第 600 行
```

**方法 2：只處理需要的章節**

跟 AI 助手說：
```
幫我只寫第 3 章到第 5 章的摘要：/path/to/file.md
```

**方法 3：跳過 Phase 2**

Phase 1 的輸出本身就是完整的 Markdown 知識庫，只是沒有摘要。如果你只需要全文搜尋，Phase 1 就夠了。

---

## 使用方式

### 方式 A：跟 AI 助手說（最簡單）

打開 Codex、Claude 或 AntiGravity，直接說：

**Mac：**
```
幫我把這個 PDF 轉成 Markdown：{{HOME}}/Desktop/書名.pdf
```

**Windows：**
```
幫我把這個 PDF 轉成 Markdown：C:\Users\你的名字\Desktop\書名.pdf
```

AI 助手會自動執行 Phase 1 + Phase 2。

**其他說法也行：**
- 「轉換這個 EPUB 成知識庫」
- 「把這份 TXT 轉成 Markdown 格式」
- 「幫我處理這本電子書」

### 方式 B：自己跑 Phase 1，AI 助手跑 Phase 2

適合大檔案或想省 token 的情境：

**Step 1**：在 Terminal / PowerShell 手動執行轉換

Mac：
```bash
~/.codex/doc-to-md/doc-to-md --auto ~/Desktop/書名.pdf -o ~/Desktop/
```

Windows：
```
%USERPROFILE%\.codex\doc-to-md\doc-to-md.bat --auto C:\Users\你的名字\Desktop\書名.pdf -o C:\Users\你的名字\Desktop\
```

**Step 2**：把轉好的 .md 檔案路徑給 AI 助手
```
幫我為這個 Markdown 填寫章節摘要：{{HOME}}/Desktop/作者_書名_知識庫.md
```

### 方式 C：純本地使用（完全不花 token）

只跑 Phase 1，不讓 AI 助手寫摘要：

Mac：
```bash
~/.codex/doc-to-md/doc-to-md --auto ~/Desktop/書名.pdf -o ~/Desktop/
```

Windows：
```
%USERPROFILE%\.codex\doc-to-md\doc-to-md.bat --auto C:\Users\你的名字\Desktop\書名.pdf -o C:\Users\你的名字\Desktop\
```

輸出的 Markdown 有完整的章節結構、錨點、YAML metadata，只是摘要欄位是空的 placeholder。你可以：
- 直接丟進 Obsidian 使用
- 自己手動填摘要
- 之後有空再讓 AI 助手補

---

## 輸出檔案說明

轉換後的 Markdown 結構：

```markdown
---
title: "原子習慣"          ← 書名（自動從 PDF metadata 提取）
author: "James Clear"       ← 作者
format: PDF                 ← 原始格式
pages: 320                  ← 頁數
converted_at: "2026-04-25"  ← 轉換日期
---

# 原子習慣

## 第1章 微小習慣的驚人力量 ^ch-01    ← 章節標題 + Obsidian 錨點

> [!note] 章節摘要                    ← AI 助手會填寫這裡
> **摘要**：本章說明每天進步 1% 的複利效應…
> **關鍵字**：複利效應、1% 法則、習慣系統

英國自行車隊在 Dave Brailsford…       ← 原文內容（完整保留）
```

**檔名格式**：`{作者}_{書名}_知識庫.md`

**Obsidian 友善**：
- `^ch-01` 錨點可在 Obsidian 中跨檔案連結
- `> [!note]` callout 在 Obsidian 中會顯示為美觀的摘要卡片
- YAML frontmatter 可被 Obsidian Dataview 查詢

---

## 支援的檔案格式

| 格式 | 副檔名 | 適合 | 注意事項 |
|------|--------|------|---------|
| PDF | `.pdf` | 電子書、報告、論文 | 使用 router 的本機 OCR／VLM 分流 |
| EPUB | `.epub` | 電子書 | 有 DRM 的需先移除 |
| TXT | `.txt` | 逐字稿、純文字 | 自動偵測編碼 |

### 不支援（需要先轉檔）

| 格式 | 建議做法 |
|------|---------|
| Word (.docx) | 先「另存為 PDF」 |
| Google Docs | 先「下載為 PDF」 |
| 網頁 | 先「列印為 PDF」或用瀏覽器存成 PDF |
| 掃描圖片 PDF | 使用 `doc-to-md`，依 [OCR 工作流](ocr-workflow.md) 安裝選用 OCR 或保留 VLM |

---

## 常用參數

| 參數 | 效果 | 什麼時候用 |
|------|------|-----------|
| `--auto` | 自動偵測檔案格式 | 永遠都加（預設行為） |
| `--no-convert-chinese` | 不做簡→繁轉換 | 原文就是繁體、或轉換後亂碼時 |
| `-o 目錄` | 指定輸出位置 | 想存到特定資料夾時 |

---

## 常見問題

| 問題 | 原因 | 解法 |
|------|------|------|
| 「Python 3.10+ required」 | Python 太舊 | Mac 先 `brew install uv` 再重跑安裝器；或到 python.org 下載最新版 |
| Windows 顯示「已保護您的電腦」 | Windows SmartScreen | 點「其他資訊」→「仍要執行」 |
| 「No module named fitz」 | 沒裝好依賴 | 重跑安裝程式 |
| 轉出來是亂碼 | OpenCC 轉換問題 | 加 `--no-convert-chinese` |
| 「0 sections detected」 | 書的標題格式特殊 | 仍可使用，只是沒有章節分割 |
| AI 助手說檔案太大 | 超過 context 限制 | 分段處理（見上方說明） |
| EPUB 章節是空的 | DRM 保護 | 需先移除 DRM |
| PDF 只有圖片沒有文字 | 掃描版 PDF | 使用 router 的 OCR／VLM 路線；詳見 [OCR 工作流](ocr-workflow.md) |
| AI 助手沒有自動執行 | Skill 入口或本機 runtime 沒裝好 | 確認 `{{SYNC_ROOT}}/skills/doc-to-md`、當前 Agent 原生入口與 `~/.codex/doc-to-md/doc-to-md --help` |
| Windows 找不到 Python | 安裝時沒勾 PATH | 重新安裝 Python，勾選「Add Python to PATH」 |

---

## 解除安裝

**Mac：**
```bash
rm -rf ~/.codex/doc-to-md
```

**Windows（PowerShell）：**
```powershell
Remove-Item -Recurse -Force "$env:USERPROFILE\.codex\doc-to-md"
```

若還要移除共享 skill，刪除 `{{SYNC_ROOT}}/skills/doc-to-md` 後用 Item 16 重建三個 Agent 入口；本機 converter runtime 可獨立保留或依上方指令移除。

## Agent Execution Notes

- **Shared steps**：三個 Agent 呼叫同一固定 converter、讀取同一 Markdown、填寫相同摘要與關鍵字格式。
- **Codex adapter**：在已授權 workspace 呼叫本機 wrapper；需要視覺解讀時使用 native image tool。
- **Claude adapter**：有 terminal 時直接呼叫 wrapper；沒有 terminal 時由共享 launcher 執行 Phase 1，再把輸出交給 Claude 完成 Phase 2。
- **AntiGravity adapter**：以本機 shell 呼叫相同 wrapper；需要視覺解讀時使用 Gemini／AntiGravity image input。
- **Verification**：執行 `doc-to-md --help`、確認輸出檔存在、摘要 placeholder 已完成且來源文字未被改寫。
AGENT_LAZYPACK_DOC_TO_MD_REFERENCES_FULL_USAGE_MD_7426916E96

# doc-to-md/references/installer-readme.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/references/installer-readme.md")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/references/installer-readme.md" <<'AGENT_LAZYPACK_DOC_TO_MD_REFERENCES_INSTALLER_README_MD_B3AEC3B4EC'
# doc-to-md 安裝與使用說明

> 把 PDF / EPUB / TXT 檔案轉成乾淨的 Markdown 知識庫，搭配 AI 助手自動寫章節摘要

---

## 安裝（只需做一次，約 2 分鐘）

### Step 1：解壓縮

雙擊下載的 `doc-to-md-安裝包.zip`，解壓縮到任意資料夾。

### Step 2：執行安裝程式

#### Mac 用戶

按 `⌘ + 空白鍵` → 輸入 `Terminal` → 按 Enter。

在 Terminal 中輸入 `bash `（注意 bash 後面有一個空格），然後**把 `install.sh` 檔案拖進 Terminal 視窗**，按 Enter：

```
bash {{SYNC_ROOT}}/skills/doc-to-md/scripts/install.sh
```

> 不用手動打路徑！直接從 Finder 拖檔案進 Terminal 就好。

#### Windows 用戶

在解壓縮的資料夾中，**雙擊 `install.bat`** 即可自動安裝。

> 如果出現「Windows 已保護您的電腦」提示，點「其他資訊」→「仍要執行」。

安裝程式會自動：
- 檢查你的 Python 版本
- 建立獨立的虛擬環境（不影響你電腦其他程式）
- 安裝所有需要的套件
- 驗證安裝是否成功

**如果出現「找不到 Python 3.10+」**：

Mac 最簡單的做法是先 `brew install uv`，安裝器會自動取用 uv 管理的 Python 3.12。或者：
1. 安裝程式會自動打開 Python 下載頁面
2. 下載安裝最新版 Python（點網頁上的大黃色按鈕）
3. **Windows 用戶：安裝時務必勾選「Add Python to PATH」**
4. 安裝完成後，**關閉 Terminal / 命令提示字元 重新開啟**
5. 再次執行安裝程式

### Step 3：讓三個 Agent 共用 skill

1. LazyPack 安裝版會把完整 package 放到 `{{SYNC_ROOT}}/skills/doc-to-md`。
2. 執行 Item 16 的 chezmoi bootstrap，建立 Codex、Claude、AntiGravity 的原生 skills 入口。
3. 重新開啟三個 Agent，確認它們都能讀到 `doc-to-md`。
4. 若是單獨下載的 `skill.zip`，先解壓到共享主版本，再套用 Item 16；不要分別維護三份 package。

---

## 使用方式

### 方式 A：直接跟 AI 助手說（推薦）

在 Codex、Claude 或 AntiGravity 的對話框中輸入：

**Mac：**
```
幫我把這個 PDF 轉成 Markdown：{{HOME}}/Desktop/書名.pdf
```

**Windows：**
```
幫我把這個 PDF 轉成 Markdown：C:\Users\你的名字\Desktop\書名.pdf
```

AI 助手會自動：
1. 執行轉換腳本
2. 讀取輸出的 Markdown
3. 為每個章節填寫摘要和關鍵字
4. 儲存完成的知識庫

### 方式 B：手動在 Terminal 執行

**Mac：**
```bash
doc-to-md ~/Desktop/書名.pdf -o ~/Desktop/
doc-to-md ~/Desktop/書名.pdf -o ~/Desktop/ --output-mode combined
```

**Windows（PowerShell 或命令提示字元）：**
```
%USERPROFILE%\.codex\doc-to-md\doc-to-md.bat --auto C:\Users\你的名字\Desktop\書名.pdf -o C:\Users\你的名字\Desktop\
```

轉換完成後，把輸出的 `.md` 檔案丟給 AI 助手填寫摘要。

---

## 輸出範例

轉換後的 Markdown 長這樣：

```markdown
---
title: "原子習慣"
author: "James Clear"
format: PDF
pages: 320
converted_at: "2026-04-25 17:00"
---

# 原子習慣

## 第1章 微小習慣的驚人力量 ^ch-01

> [!note] 章節摘要
> **摘要**：本章說明為什麼每天進步 1% 的複利效應遠超預期…
> **關鍵字**：複利效應、1% 法則、習慣系統、長期思維

英國自行車隊在 Dave Brailsford 的帶領下，採用了「邊際增益」策略…
```

---

## 常見問題

| 問題 | 解法 |
|------|------|
| 安裝時說「Python 版本太舊」 | Mac 先 `brew install uv`，或到 python.org 下載最新版 Python，安裝後重開 Terminal 再試。既有的舊版 venv 會在重跑安裝器時自動重建 |
| Windows 顯示「已保護您的電腦」 | 點「其他資訊」→「仍要執行」 |
| AI 助手說找不到轉換器 | 確認有執行過安裝程式，Mac 試 `~/.codex/doc-to-md/doc-to-md --help`，Windows 試 `%USERPROFILE%\.codex\doc-to-md\doc-to-md.bat --help` |
| 轉出來是亂碼 | 加上 `--no-convert-chinese` 參數再試一次 |
| PDF 內容是掃描圖片 | 使用 doc-to-md 自動分流；本機 OCR 安裝與校對見 [OCR 工作流](ocr-workflow.md) |
| EPUB 章節是空的 | 可能有 DRM 保護，需先移除 |
| Windows 安裝 Python 後仍找不到 | 確認安裝時有勾選「Add Python to PATH」，若沒勾要重新安裝 |
| 打包時顯示知識庫未完成 | 先補完章節摘要與圖像解讀；只有草稿交付才用 `--allow-incomplete` |

---

## 解除安裝

**Mac：**
```bash
rm -rf ~/.codex/doc-to-md
```

**Windows（PowerShell）：**
```powershell
Remove-Item -Recurse -Force "$env:USERPROFILE\.codex\doc-to-md"
```

若還要移除共享 skill，刪除 `{{SYNC_ROOT}}/skills/doc-to-md` 後用 Item 16 重建三個 Agent 入口；本機 converter runtime 可獨立保留或移除。

## Agent Execution Notes

- **Codex**：從 `{{CODEX_HOME}}/skills` 原生入口載入；sandbox 需授權來源檔與輸出資料夾。
- **Claude**：從 `{{CLAUDE_HOME}}/skills` 原生入口載入；有 terminal 時直接呼叫固定 converter，否則先由共享 launcher 產生 Markdown。
- **AntiGravity**：從 `{{GEMINI_CONFIG}}/skills` 原生入口載入；通常可由本機 shell 呼叫相同 converter。
- **共同驗證**：三個入口解析到 `{{SYNC_ROOT}}/skills`，`doc-to-md --help` 含 `--output-mode`，且 `~/.codex/doc-to-md/doc-to-md-validate --help` 成功。`~/.codex` 只是既有共享 runtime 實體路徑，不代表限定 Codex。

---

## 技術資訊（給老師看的）

| 項目 | Mac | Windows |
|------|-----|---------|
| 安裝位置 | `~/.codex/doc-to-md/` | `%USERPROFILE%\.codex\doc-to-md\` |
| 虛擬環境 | `~/.codex/doc-to-md/venv/` | `%USERPROFILE%\.codex\doc-to-md\venv\` |
| 啟動器 | `~/.codex/doc-to-md/doc-to-md`（bash） | `%USERPROFILE%\.codex\doc-to-md\doc-to-md.bat` |
| Python 需求 | 3.10 以上（有 uv 時自動用 3.12） | 3.10 以上 |
| 套件依賴 | 以 `scripts/requirements.txt` 為準：PDF 解析、EPUB、HTML 解析、編碼偵測、簡繁轉換、Word、影像處理 | 同左 |
| 支援格式 | PDF、EPUB、TXT、Word（.docx）、圖片與圖片資料夾 | 同左 |
| 輸出格式 | 分離圖文或 PDF 單一 page-adjacent Markdown + manifest + assets | 同左 |
AGENT_LAZYPACK_DOC_TO_MD_REFERENCES_INSTALLER_README_MD_B3AEC3B4EC

# doc-to-md/references/ocr-workflow.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/references/ocr-workflow.md")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/references/ocr-workflow.md" <<'AGENT_LAZYPACK_DOC_TO_MD_REFERENCES_OCR_WORKFLOW_MD_ABAEE428A8'
# 掃描 PDF 的 OCR 與校對

## 入口與安裝

`doc-to-md` 沿用同一個文件轉換 runtime。OCR 是選用的 CPU 依賴，不需要另外安裝 skill 或雲端 API。

```bash
bash "{{SYNC_ROOT}}/skills/doc-to-md/scripts/install.sh" --with-ocr
# Windows：執行同目錄的 install.bat --with-ocr
doc-to-md "scan.pdf" -o "100_Todo/projects/doc-to-md/scan/"
doc-to-md "scan.pdf" -o "<out>" --ocr force --pages 1-5
doc-to-md "mixed.pdf" -o "<out>" --output-mode combined
doc-to-md "scan.pdf" -o "<out>" --ocr off
doc-to-md "small-print.pdf" -o "<out>" --ocr force --max-side 3200
```

依賴採安裝當下最新相容版本。首次暖機會下載公開模型到本機 `$AGENT_DATA_HOME/doc-to-md/ocr-models/`（未設定時位於 `~/.local/share/agent-tools/`）；文件不會傳給 OCR 服務。暖機完成後可離線辨識。

模型檔每次載入引擎後都會核對 SHA-256，對照的是已安裝 RapidOCR 自帶的模型表，所以升級後跟著新表走，不在這裡寫死某一版。RapidOCR 只檢查已存在的快取檔，重新下載的檔案它不檢查，這一步補上；雜湊不符就停止並說明要刪哪個檔重抓。核對結果寫進 manifest 的 `engine_models` 和 `報告.txt`。

頁圖長邊預設 2400 px，可設 600～5000。小字、密集表格可以調高（例如 3200）；經 `doc-to-md` 時和 `--pages`、`--single-pass` 一樣要加 `--ocr force`，避免在非 OCR 路線被默默忽略。引擎設定已關掉 RapidOCR 自己縮到 2000 px 的預設，雙尺寸比對才有意義。

Mac／Linux 的腳本 Python 為 `~/.codex/doc-to-md/venv/bin/python3`；Windows 為 `%USERPROFILE%\.codex\doc-to-md\venv\Scripts\python.exe`。下列 `<python>` 和 `<scripts>` 分別指這個固定 Python 和同層的已安裝腳本目錄。

```bash
<python> <scripts>/ocr_to_md.py --doctor
<python> <scripts>/ocr_to_md.py --doctor --warmup
```

`--doctor` 查依賴並核對已下載模型的 SHA-256（`MODEL_SHA256=ok`；還沒暖機時是 `not-checked`，不符時結束代碼 2），`--warmup` 才預載模型並測試辨識。沒有 OCR 依賴時，自動模式保留既有 VLM 路線；強制 OCR 模式報錯。明確視覺覆寫優先於自動 OCR，與強制 OCR 同時指定則拒絕，避免默默忽略參數。

## 轉換與檔案契約

每次執行建立獨立的 `<文件名>_ocr_<時間>_<識別碼>/`，保留以前的校對成果。

- `*_知識庫.md` 或 `*_完整知識庫.md`：依來源頁排列的草稿，圖像相鄰而非精確依 PDF 座標放置。
- `*_manifest.json`：來源雜湊、引擎與 onnxruntime 版本、模型雜湊、頁碼、處理方法、原始 OCR 行、保留的原生行、信心分數與可疑行；整份失敗時 `error` 寫明原因。產生後不改寫。
- `review/original.md`：原始比較副本，不可修改。
- `review/review.json`：助手透過校對 CLI 更新的確認紀錄；與 manifest 分開。
- `assets/ocr/`：各頁來源影像，讓需要複查的頁有依據；保存影像不代表已讓 AI 看過。
- `報告.txt`：每頁結果、保留幾行原生文字、圖片區辨識、讀不到字的頁、模型核對與錯誤。

原始 OCR 保留在 manifest；預設正文僅用 OpenCC `s2t` 轉換字形，不套用台灣詞彙替換，避免把原稿的「文件」「保存」改成其他詞。需逐字保留辨識字形時加 `--no-convert-chinese`。轉換字形不表示已校對正確。

每頁分開判斷，原則是「文字層有的字照原樣用，只把它沒有的部分交給 OCR」：

- **文字層頁**（方法 `text`）直接擷取。若頁上有文字層沒涵蓋的圖片（面積至少佔頁面 2%，圖內的文字層少於 40 字），只把那幾塊圖交給 OCR，送進去前先把原生文字塗白，避免重讀；方法記為 `mixed`。圖中文字接在原生文字後面，實際位置要看圖調整，所以這種頁一律 `需看圖`。
- **掃描頁**（方法 `ocr`；大圖蓋住半頁以上而文字層不到 80 字，或完全沒有文字層）以兩種尺寸辨識。頁上看得見的數位文字（頁碼、戳記、頁首）原樣保留、不經 OCR，否則 I／l／1、O／0 這類字會被猜錯；這些行列在 manifest 的 `native_lines`，依高度插進 OCR 行之間。看不見的舊 OCR 文字層不保留，整頁重新辨識。
- **亂碼文字層**：兩成以上是替代字元（U+FFFD）、私用區或控制字元時，路由會把整份 PDF 送進 OCR，該頁丟掉文字層、整頁辨識（`signals.unusable_text_layer`）。字形正常但內容錯的舊文字層偵測不到，靠 `需看圖` 頁的看圖校對把關。

掃描與圖片區都用行級信心、雙尺寸差異與版面線索分流。`未見疑點`、`文字層`、`空白頁`的正文先鎖定；`請檢查`與`需看圖`需要對照來源影像。這是啟發式分流，沒有疑點仍可能有錯。

**失敗政策**：頁碼格式錯、0、範圍反向或超出頁數，在建立輸出前就報錯。所有選取頁都抽不到文字（照片、手寫、太淡或全是空白頁）時整份失敗：結束代碼 1，manifest 的 `error` 寫明原因，`ocr_review.py` 不能確認，驗證與打包（含 `--allow-incomplete`）都拒絕；這類檔案改走 `--ocr off` 的看圖流程。只有某一頁讀不到字（例如文件裡的照片頁）不會讓整份失敗，報告標出「沒有辨識出任何文字」，看圖後在註記區說明該頁是什麼。

手寫、直排、表格、公式、印章遮字、低解析影像和複雜多欄內容不能靠這個 OCR 保證正確。表格與閱讀順序要由助手看圖確認；遇到無法辨識的內容，在註記區保留 `<!-- 待確認：原因 -->`，並停止最終交付。

## 校對步驟

1. 先讀報告與 manifest，按原頁碼處理；長文件先選 5～10 頁試跑，再按批次校對。
2. 可疑頁先開來源影像，才修正 `doc-md-body` 範圍內的錯字、斷行或表格；不可自行改數字、人名或語意。只修有依據的內容。
3. 標題、章節摘要與關鍵字寫進該頁的 `doc-md-notes` 範圍。保留來源影像連結。每頁註記包含 `**摘要**` 與 `**關鍵字**`，空白頁可簡述無內容。
4. 若未見疑點頁其實有錯，先看圖並執行以下指令留下升級校對的原因，再改正文；不修改 manifest 裡的原始狀態。

```bash
<python> <scripts>/ocr_review.py reopen "<md>" --page 2 --image-viewed --note "看圖發現數字有誤，升級人工校對"
```

5. 完成一頁後，用 CLI 記錄確認。只有實際看過來源影像才加 `--image-viewed`；可疑頁與重新開放的頁必填此旗標。一般鎖定頁完成摘要檢查即可確認。

```bash
<python> <scripts>/ocr_review.py approve "<md>" --page 2 --image-viewed --note "已對照頁圖校正並檢查摘要"
<python> <scripts>/ocr_review.py approve "<md>" --page 1 --note "原文保留，已檢查摘要與關鍵字"
```

6. 所有選取頁完成後：

```bash
<python> <scripts>/ocr_review.py finish "<md>"
<python> <scripts>/validate_kb.py "<md>"
<python> <scripts>/package_kb.py "<md>"
```

確認紀錄綁定當時正文與註記雜湊，後續改字要重新確認。`finish` 是驗證動作，不是單改一個完成旗標。缺頁、重複頁碼、順序變動、未允許的正文修改、來源影像缺失或單頁錯誤，都不能當完成品。原始資料被改動時不可重建 baseline 來掩蓋差異。

草稿打包可明確使用 `--allow-incomplete`；完整性檢查仍會執行，單頁失敗不因草稿旗標而放行。ZIP 包含校對紀錄、manifest、原始比較副本與來源影像，解壓後可繼續驗證；不接受用 `--assets` 置換 OCR 資產。

## 三 Agent 與驗證

- 共用步驟：同一個本機 Python、CLI、頁碼／雜湊契約與完成度關卡。
- Codex adapter：終端機呼叫共用腳本，以原生圖片工具讀取頁圖。
- Claude adapter：同一組腳本，以 Claude 原生視覺工具檢閱來源影像。
- AntiGravity adapter：同一組腳本，以 AntiGravity 原生影像介面檢閱來源影像。
- Fallback：OCR 依賴不足時保留 VLM；沒有看圖能力或沒有素材上傳授權時維持草稿，由人工／可用 adapter 校對。不要把「OCR 本機執行」說成雲端助手校對也全程離線。
- 驗證：跑 `scripts/tests/`、真實引擎的繁中掃描與混合 PDF、故意破壞頁碼／正文／來源影像的案例，以及 ZIP 搬移後的驗證。

新增腳本不要求 Agent 專屬模型；三個 Agent 開新對話會讀到更新後的 skill。已載入舊版技能的對話需重新載入或開新對話。
AGENT_LAZYPACK_DOC_TO_MD_REFERENCES_OCR_WORKFLOW_MD_ABAEE428A8

# doc-to-md/references/usage-guide.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/references/usage-guide.md")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/references/usage-guide.md" <<'AGENT_LAZYPACK_DOC_TO_MD_REFERENCES_USAGE_GUIDE_MD_08E0917ECC'
# doc-to-md Usage Guide

Detailed examples, edge cases, and advanced usage for the `doc-to-md` skill.

---

## Installation Walkthrough

### Shared default: neutral local entrypoints

For Codex, Claude, or AntiGravity document-conversion runs, prefer the neutral
commands backed by the shared local tool bridge. Do not create a temporary
virtual environment for a one-off conversion.

```bash
command -v doc-to-md
command -v vlm-to-md
doc-to-md "book.pdf" -o ./100_Todo/projects/doc-to-md/book/
```

The installed router calls its inner `doc-to-md-text` and `vlm-to-md`
launchers. A bundled run should use `--bundled-only` to avoid runtime ambiguity.
Use `~/.codex/doc-to-md/venv/bin/python3` for bundled scripts; the generic
`python-tools-python` bridge is not guaranteed to include document-conversion
dependencies.

### macOS fixed converter check
```bash
~/.codex/doc-to-md/doc-to-md --help
~/.codex/vlm-to-md/vlm-to-md --help
```

### Windows fixed converter check
```powershell
%USERPROFILE%\.codex\doc-to-md\doc-to-md.bat --help
%USERPROFILE%\.codex\vlm-to-md\vlm-to-md.bat --help
```

### Linux fixed converter check
```bash
~/.codex/doc-to-md/doc-to-md --help
~/.codex/vlm-to-md/vlm-to-md --help
```

### Persistent virtual environment (optional)

Use this only for a deliberate, persistent user-level install. It is not the
default three-Agent workflow and should not be created temporarily per conversion.

```bash
python3 -m venv doc-env
source doc-env/bin/activate        # macOS/Linux
# doc-env\Scripts\activate.bat     # Windows
pip install PyMuPDF ebooklib beautifulsoup4 chardet opencc-python-reimplemented lxml
python3 {{SYNC_ROOT}}/skills/doc-to-md/scripts/doc_to_md.py book.pdf
```

---

## Usage Examples

### Automatic routing (recommended)
```bash
python3 {{SYNC_ROOT}}/skills/doc-to-md/scripts/doc_md_router.py \
  "report.pdf" \
  -o ./100_Todo/projects/doc-to-md/book/
```

The router decides whether to run text conversion, VLM visual preparation, or
both. Use this for ordinary `doc-to-md` requests.

### One page-adjacent PDF Markdown plus manifest

```bash
doc-to-md "report.pdf" \
  -o ./100_Todo/projects/doc-to-md/book/ \
  --output-mode combined
```

This PDF-only mode produces `*_完整知識庫.md`, a manifest, and any
referenced assets. Images follow the text from their source page; the mode does
not infer PDF coordinates.

### Force visual pass for a text PDF with charts
```bash
python3 {{SYNC_ROOT}}/skills/doc-to-md/scripts/doc_md_router.py \
  "consulting_report.pdf" \
  -o ./100_Todo/projects/doc-to-md/book/ \
  --visual force \
  --vlm-mode figures
```

### Basic PDF conversion
```bash
python3 {{SYNC_ROOT}}/skills/doc-to-md/scripts/doc_to_md.py "Atomic Habits.pdf"
# Output: Atomic_Habits_知識庫.md  (same folder)
```

### PDF to specific output folder
```bash
python3 {{SYNC_ROOT}}/skills/doc-to-md/scripts/doc_to_md.py \
  "第一性原理.pdf" \
  -o ~/Documents/Obsidian/original/ebook/
```

### EPUB book
```bash
python3 {{SYNC_ROOT}}/skills/doc-to-md/scripts/doc_to_md.py \
  --auto "deep_work.epub" \
  -o ./100_Todo/projects/doc-to-md/book/
```

### TXT transcript (no Chinese conversion)
```bash
python3 {{SYNC_ROOT}}/skills/doc-to-md/scripts/doc_to_md.py \
  --auto "lecture_transcript.txt" \
  --no-convert-chinese \
  -o ./100_Todo/projects/doc-to-md/book/
```

---

## Output Format

### YAML Frontmatter
```yaml
---
title: "原子習慣"
author: "詹姆斯·克利爾"
source: "atomic-habits-zh.pdf"
format: PDF
pages: 320
converted_at: "2026-04-14 10:30"
---
```

### Section Heading with Anchor
```markdown
## 第1章 微小改變帶來的驚人力量 ^ch-01
```

### Section Placeholder (before AI 助手fills it)
```markdown
> [!note] 章節摘要
> **摘要**：（AI 助手將在此填入本節摘要）
> **關鍵字**：（AI 助手將在此填入關鍵字）
```

### After AI 助手Annotation
```markdown
> [!note] 章節摘要
> **摘要**：本章介紹「1%法則」——每天微小的改善，一年後會帶來37倍的複利效果。作者以英國自行車隊為例，說明累積優勢如何創造非凡成果。
> **關鍵字**：1%法則、複利效應、累積優勢、邊際增益、習慣系統
```

---

## Section Detection Patterns

The script detects sections matching these patterns (auto-detected):

### Books
| Pattern | Example | Type |
|---------|---------|------|
| `第N章 Title` | `第三章 習慣的科學` | chapter |
| `Chapter N: Title` | `Chapter 3: The Science of Habits` | chapter |
| `第N部 Title` | `第二部 行為改變的四個法則` | part |
| `Part N: Title` | `Part II: The Four Laws` | part |
| `N. Title` | `3. Building Better Habits` | numbered |

### Transcripts / Lectures
| Pattern | Example | Type |
|---------|---------|------|
| `第N講 Title` | `第五講 決策思考框架` | lecture |
| `第N課 Title` | `第一課 課程介紹` | lesson |
| `Lecture N: Title` | `Lecture 5: Decision Frameworks` | lecture |
| `HH:MM:SS Text` | `00:32:15 今天我們來談...` | timestamp |

---

## Handling Problematic Files

### Scanned / Image-only PDFs

**Symptom:** Script warns `Low text density (X chars/page avg)`

**Recommended solution:** Use the combined router or VLM preprocessor:
```bash
python3 {{SYNC_ROOT}}/skills/doc-to-md/scripts/doc_md_router.py \
  "scan.pdf" \
  -o ./100_Todo/projects/doc-to-md/book/
```

The router will choose `vlm_prep.py --mode pages` when the PDF has too little
extractable text. Then the assistant opens the generated PNG pages and
transcribes visible text into Markdown.

**Alternative:** Pre-process with OCR first:
```bash
# Using tesseract (free)
tesseract input.pdf output_base pdf

# Using ocrmypdf (recommended)
pip install ocrmypdf
ocrmypdf input.pdf input_ocr.pdf
python3 doc_to_md.py input_ocr.pdf
```

### Garbled Chinese Text

**Symptom:** Output shows `□□□` or `???` characters

**Cause:** Encoding mismatch (Big5, GB2312, etc.)

**Solution 1:** Script auto-detects encoding for TXT files. Try:
```bash
python3 doc_to_md.py file.txt  # chardet handles it automatically
```

**Solution 2:** Manually specify by converting file first:
```bash
iconv -f big5 -t utf-8 input.txt > input_utf8.txt
python3 doc_to_md.py input_utf8.txt
```

### No Sections Detected

**Symptom:** Output has no `## Chapter` headings, only one big block

**Cause:** File uses non-standard heading format

**Solution:** After conversion, manually add headings in the Markdown, or ask AI 助手 to detect and insert headings based on content flow.

### DRM-Protected EPUBs

**Symptom:** EPUB extracts but chapters are empty

**Cause:** Adobe DRM or other encryption

**Solution:** Use Calibre to remove DRM (only for books you own), then reconvert.

---

## Chinese Conversion Details

The script uses `opencc` with `s2twp` profile (Simplified → Traditional Taiwan):

| Input | Output |
|-------|--------|
| 软件 | 軟體 |
| 程序 | 程式 |
| 互联网 | 網際網路 |
| 视频 | 影片 |
| 文件 | 檔案 |

To skip conversion (e.g., book is already Traditional):
```bash
python3 doc_to_md.py book.pdf --no-convert-chinese
```

---

## AI 助手Annotation — Prompt Template

When AI 助手fills in the summaries, it uses this internal logic:

```
For each section in the Markdown file:
1. Read the heading and all body text until the next ## heading
2. Write a 2-4 sentence 摘要 in Traditional Chinese (Taiwan terms)
3. Extract 4-8 關鍵字 (single words or 2-4 char phrases)
4. Replace only the placeholder lines inside the > [!note] callout
5. Preserve all ^anchor tags and other content unchanged
```

**Example sections AI 助手handles well:**
- Dense academic text: extracts core arguments
- Narrative examples: identifies the principle being illustrated  
- Step-by-step instructions: summarizes the procedure
- Timestamp-based transcripts: captures main topic discussed

---

## File Naming Convention

| Condition | Output Filename |
|-----------|----------------|
| Author known | `{Author}_{Title}_知識庫.md` |
| Author unknown | `{Title}_知識庫.md` |
| Title has special chars | Special chars stripped, spaces → underscores |
| Title > 50 chars | Truncated to 50 chars |

**Examples:**
- `詹姆斯_克利爾_原子習慣_知識庫.md`
- `Cal_Newport_Deep_Work_知識庫.md`
- `第一性原理思考_知識庫.md`

---

## Integration with Obsidian

For direct Obsidian Vault integration:

```bash
python3 doc_to_md.py "book.pdf" -o ~/Documents/Obsidian/original/ebook/
```

The `^anchor-id` tags on headings are Obsidian block references, enabling:
```markdown
[[書名_知識庫#^ch-03|查看第3章]]
```

---

## Limitations

| Limitation | Details |
|-----------|---------|
| Scanned PDFs | No OCR — must pre-process |
| Images/charts | Not extracted (text-only output) |
| Complex PDF layouts | Tables, columns may merge incorrectly |
| DRM EPUB | Cannot decrypt |
| Very long TXT | No page count in metadata |
| Timestamp sections | Only detected if format is `HH:MM:SS` or `MM:SS` |

The limitations above apply to `doc_to_md.py` alone. The combined skill now
bundles `vlm_prep.py` for scanned PDFs, images, charts, tables, and diagrams.
See `references/combined-routing-guide.md` and `references/vlm-usage-guide.md`.

Before final delivery, run `validate_kb.py` and `package_kb.py`. Final packaging
rejects unresolved summaries, unchecked visual placeholders, broken image
links, and unsafe paths. Use `--allow-incomplete` only for an explicitly
requested draft.
AGENT_LAZYPACK_DOC_TO_MD_REFERENCES_USAGE_GUIDE_MD_08E0917ECC

# doc-to-md/references/vlm-design-notes.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/references/vlm-design-notes.md")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/references/vlm-design-notes.md" <<'AGENT_LAZYPACK_DOC_TO_MD_REFERENCES_VLM_DESIGN_NOTES_MD_03EE9EF755'
# vlm-to-md 設計思考筆記

> 這份筆記不是教你「怎麼用」，而是記錄「我是怎麼想的」。
> 每一個設計決策，背後都先問了一個對的問題。這也是社群直播要帶大家練的事。

來源思考習慣：密涅瓦 76 個 Habits of Mind，本案主用 #問對問題（#rightproblem）。

---

## 決策 1：先問「真正的問題是什麼？」而不是「VLM 怎麼接？」

**直覺答案**：要做 VLM，就去接 GPT-4o / Gemini 的視覺 API。
**問對問題**：使用者真正卡住的是什麼？

退一步用 5 Whys：
- 為什麼要 VLM？→ 因為 doc-to-md 處理不了掃描 PDF 和圖表。
- 為什麼處理不了？→ 因為那些內容是「圖」，抽不出文字。
- 為什麼一定要外部 VLM？→ ……其實不一定。**AI 助手本身就看得懂圖。**

**根本洞察**：問題不是「去哪找 VLM」，而是「怎麼把圖餵到一個我們已經有的 VLM 面前」。
那個 VLM 就是當前 Codex、Claude 或 AntiGravity 已提供的原生視覺能力。

→ 對應思考題：**你是在解決問題，還是在重複別人的解法？**

---

## 決策 2：限制 vs 障礙——分清楚才不會做白工

用「100 倍資源測試」拆解：

| 項目 | 100 倍資源能解決嗎？ | 結論 |
|------|---------------------|------|
| 新手不會設定 API key | 能（給錢請人代設） | 障礙 → 可繞過 |
| 新手不想付費 | 不能（這是前提） | **限制 → 必須遵守** |
| 沒有顯卡跑本地模型 | 能（買硬體） | 障礙，但對新手＝限制 |

「免費」是**限制**，不是障礙。所以不能用付費 API、也不能要新手裝 Ollama。
同時滿足「不另裝模型 + 視覺」的路線，是優先使用當前 Agent 已包含的視覺能力；若某個 Agent 沒有此能力，改用其 plugin、經核准 API 或另一個已啟用視覺 adapter 的 Agent，但產出契約不變。

→ 對應思考題：**這條路上，哪些是搬得動的石頭，哪些是搬不動的牆？**

---

## 決策 3：沿用「兩階段」而不是重新發明

doc-to-md 已經驗證過一個好用的分工：本地做粗活（免費、0 token），AI 助手做細活。
VLM 直接套同一個骨架——本地渲染圖，AI 助手看圖。

好處：學過 doc-to-md 的人，心智模型直接遷移，學習成本接近零。

→ 對應思考題：**新東西能不能掛在大家已經懂的舊東西上？**

---

## 決策 4：保留 v7.0 已驗證的細節，丟掉用不到的

v7.0 經 14 個 HBS/Ivey/IMD/INSEAD 案例實測過。哪些值得留？

留下（已被驗證有效）：
- 圖片篩選門檻（250x200px、80K area、aspect<8）→ 濾掉 logo 與裝飾條
- blockquote 描述格式（類型 + 2-3 句內容）→ 對 RAG 檢索友善

丟掉（這次的限制下用不到）：
- OpenRouter / Kimi / Qwen fallback → 要 API key，違反「免費」限制
- 拒絕重試機制 → AI 助手自己不會拒絕描述自己看的圖

→ 對應思考題：**哪些是「驗證過的資產」值得繼承，哪些是「為了舊限制」該放掉？**

---

## 決策 5：怎麼知道「做對了」？——先想驗證，再寫程式

動手前先定義成功標準（可量測，不是「效果好」）：
- 掃描 PDF：每頁都渲染成圖、骨架頁數 = PDF 頁數
- 文字 PDF：只抽出符合尺寸的圖表，不混入 logo
- 圖片資料夾：每張都進 assets、骨架條目數 = 圖片數
- 全程不需要任何 API key 或網路

→ 對應思考題：**在你動手之前，你能說出「怎樣才算成功」嗎？**

---

## 一句話總結

> 最好的 VLM 工具，可能不是「再接一個 VLM」，
> 而是「想清楚你手上已經有一個，只是還沒把圖餵給它」。
AGENT_LAZYPACK_DOC_TO_MD_REFERENCES_VLM_DESIGN_NOTES_MD_03EE9EF755

# doc-to-md/references/vlm-usage-guide.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/references/vlm-usage-guide.md")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/references/vlm-usage-guide.md" <<'AGENT_LAZYPACK_DOC_TO_MD_REFERENCES_VLM_USAGE_GUIDE_MD_25FB40AE57'
# vlm-to-md 使用說明

> 用 AI 助手自己的眼睛，把「看得到、抽不出文字」的內容變成知識庫。

---

## 運作原理：AI 助手就是那個 VLM

很多人以為「VLM（視覺語言模型）」一定要另外接付費 API。
其實 **當前 Agent 只要有原生視覺能力就能完成 Phase 2**。Codex、Claude、AntiGravity 共用同一份待解讀檔，差別只在視覺工具入口：

```
┌─────────────────────────────┐     ┌─────────────────────────────┐
│  Phase 1：本地渲染（免費）    │     │  Phase 2：AI 助手看圖填字     │
│  ─────────────────────────  │     │  ─────────────────────────  │
│  你的電腦上執行              │ ──→ │  當前 Agent 執行              │
│  不花任何 token              │     │  用 AI 助手內建視覺          │
│  不需要網路、不需 API key     │     │  不需要 API key              │
│                             │     │                             │
│  • PDF 整頁渲染成 PNG        │     │  • 逐張開圖                  │
│  • 智能提取嵌入圖表          │     │  • 判斷類型（表格/圖表…）     │
│  • 圖片資料夾整理            │     │  • 寫 2-3 句內容描述         │
│  • 產出 Markdown 骨架        │     │  • 補可檢索關鍵字            │
│  • 掃描 PDF 偵測             │     │  • 掃描頁→逐字謄寫           │
└─────────────────────────────┘     └─────────────────────────────┘
      Python（本地）                      Codex／Claude／AntiGravity
```

**重點：Phase 1 只是「把圖準備好」，完全不做 AI 判讀。** 真正的「看圖說話」是 AI 助手在 Phase 2 做的，用的是你現有的 AI 助手（免費版也能用）。

---

## 哪些在本地、哪些用 AI 助手

| 功能 | 在哪裡 | 花 token 嗎 |
|------|--------|------------|
| PDF 整頁渲染 PNG | 本地（PyMuPDF） | 不花 |
| 嵌入圖表提取 + 篩選 | 本地（PyMuPDF） | 不花 |
| 掃描 PDF 偵測 | 本地（文字密度） | 不花 |
| 圖片資料夾整理 | 本地（Pillow） | 不花 |
| Markdown 骨架生成 | 本地 | 不花 |
| **看圖、寫描述** | **AI 助手視覺** | **花 token** |
| **掃描頁逐字謄寫** | **AI 助手視覺** | **花 token** |

---

## 三種典型情境

### 情境 1：掃描版 PDF（doc-to-md 處理不了的那種）

doc-to-md 的 README 寫得很清楚：掃描版 PDF「需要先 OCR」。vlm-to-md 就是來補這個洞。

```
auto 模式會偵測到「抽不出文字」→ 自動整頁渲染 → AI 助手逐頁謄寫
```

跟 AI 助手說：「幫我把這份掃描 PDF 轉成文字知識庫：/path/scan.pdf」

### 情境 2：文字型 PDF 裡的圖表

文字交給 doc-to-md，圖表交給這裡：

```bash
vlm-to-md --mode figures /path/report.pdf -o /path/out/
```

AI 助手會把每張圖表寫成「類型 + 內容 + 關鍵字」，貼回知識庫對應位置。

### 情境 3：一疊截圖／照片／手寫筆記

把它們丟進一個資料夾，指向那個資料夾即可：

```bash
vlm-to-md /path/screenshots_folder/ -o /path/out/
```

---

## 使用方式

### 方式 A：跟 AI 助手說（最簡單）

打開 Codex、Claude 或 AntiGravity：

```
幫我把這個 PDF 用視覺轉成 Markdown：/Users/你的名字/Desktop/掃描檔.pdf
```

AI 助手會自動跑 Phase 1 + Phase 2。

### 方式 B：自己跑 Phase 1，AI 助手跑 Phase 2（省 token / 大檔）

```bash
# Mac
~/.codex/vlm-to-md/vlm-to-md --auto ~/Desktop/掃描檔.pdf -o ~/Desktop/
# Windows
%USERPROFILE%\.codex\vlm-to-md\vlm-to-md.bat --auto C:\Users\你\Desktop\掃描檔.pdf -o C:\Users\你\Desktop\
```

然後把 `*_VLM待解讀.md` 路徑給 AI 助手：「幫我用視覺完成這份待解讀檔」。

### 方式 C：純本地（完全不花 token）

只跑 Phase 1，得到圖檔 + 骨架。骨架的 placeholder 留著空，之後有空再讓 AI 助手補，或自己手填。

---

## 常用參數

| 參數 | 效果 | 什麼時候用 |
|------|------|-----------|
| `--auto` | 自動判定掃描/文字 | 預設、最省事 |
| `--mode pages` | 每頁渲染成圖 | 掃描版、投影片、資訊圖 |
| `--mode figures` | 只抽嵌入圖表 | 文字 PDF（搭 doc-to-md） |
| `--mode both` | 整頁 + 圖表 | 要最完整視覺備份 |
| `--dpi 200` | 提高渲染解析度 | 圖太糊、字看不清 |
| `-o 目錄` | 指定輸出位置 | 想存到特定資料夾 |

---

## 支援格式

| 輸入 | 說明 |
|------|------|
| PDF | 掃描版、圖文混排、純文字皆可（auto 自動分流） |
| 圖片 | png, jpg, jpeg, webp, bmp, tif, gif |
| 圖片資料夾 | 整個資料夾批次處理 |

---

## 常見問題

| 問題 | 原因 | 解法 |
|------|------|------|
| 「Python 3.10+ required」 | Python 太舊 | Mac 先 `brew install uv` 再重跑安裝器；或到 python.org 下載最新版 |
| Windows「已保護您的電腦」 | SmartScreen | 點「其他資訊」→「仍要執行」 |
| 「No module named fitz」 | 沒裝好依賴 | 重跑安裝程式 |
| 文字 PDF 抽不到圖 | 本來沒嵌圖／圖被濾掉 | 文字改用 doc-to-md |
| 渲染出來糊 | DPI 太低 | 加 `--dpi 200` |
| 圖太多很慢 | 一次太多 | Phase 2 分批，每次 5-10 張 |
| AI 助手說不能看圖 | 原生視覺工具未啟用 | 依下方 Agent adapter 使用 image／vision tool，或把同一待解讀檔交給已啟用視覺能力的 Agent |
| 當前 Agent 沒有視覺工具 | 原生能力或權限未提供 | 改用該 Agent 的 image／vision plugin、經核准 API，或把同一份待解讀檔交給另一個已啟用視覺 adapter 的 Agent |

---

## 解除安裝

```bash
# Mac
rm -rf ~/.codex/vlm-to-md
# Windows (PowerShell)
Remove-Item -Recurse -Force "$env:USERPROFILE\.vlm-to-md"
```

若還要移除 skill，刪除共享來源 `{{SYNC_ROOT}}/skills/doc-to-md` 後，用 Item 16 重新套用三個 Agent 入口；不要只在單一 Agent UI 移除入口而留下漂移狀態。

## Agent Execution Notes

- **Shared steps**：三個 Agent 都先跑相同 Phase 1，讀取相同 PNG 與 `*_VLM待解讀.md`，並回寫同一格式。
- **Codex adapter**：使用可用的 native image tool／Read image 能力；受 sandbox 限制時把輸出放在已授權 workspace。
- **Claude adapter**：使用 Claude 當前環境提供的 vision／image tool；無本機 shell 時由使用者或共享 launcher 先跑 Phase 1。
- **AntiGravity adapter**：使用 Gemini／AntiGravity 的 image input 能力；本機 shell 可直接呼叫固定 converter。
- **Verification**：確認每個 placeholder 都被取代、引用的圖檔存在、掃描頁文字未遺漏，並保留原始 Markdown 結構。
AGENT_LAZYPACK_DOC_TO_MD_REFERENCES_VLM_USAGE_GUIDE_MD_25FB40AE57

# doc-to-md/scripts/combined_kb.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/combined_kb.py")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/scripts/combined_kb.py" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_COMBINED_KB_PY_753200849B'
#!/usr/bin/env python3
"""Build one PDF knowledge-base Markdown with visuals placed after source-page text."""

from __future__ import annotations  # "X | None" hints on Python 3.9 tooling

import sys
import os
import re
import json
import argparse
import datetime
import tempfile
from pathlib import Path

import doc_to_md
import vlm_prep


def _console_to_utf8() -> None:
    """Print Chinese safely even when Windows or a pipe starts in a legacy code page."""
    for out in (sys.stdout, sys.stderr):
        if not hasattr(out, "reconfigure"):
            continue
        try:
            out.reconfigure(errors="replace", encoding="utf-8")
        except Exception:  # keep the stream's own encoding
            continue


_console_to_utf8()


def _atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    handle = tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=path.parent,
        prefix=f".{path.name}.",
        suffix=".tmp",
        delete=False,
    )
    temp_path = Path(handle.name)
    try:
        with handle:
            handle.write(content)
        os.replace(temp_path, path)
    finally:
        temp_path.unlink(missing_ok=True)


def _collect_visual_items(
    pdf_path: Path,
    assets_dir: Path,
    dpi: int,
    visual: str,
    vlm_mode: str | None,
    vector_threshold: int = vlm_prep.VECTOR_DRAW_THRESHOLD,
    vector_pages: bool = True,
    raw_figures: bool = False,
) -> tuple[list[dict], bool, float]:
    doc = vlm_prep.fitz.open(str(pdf_path))
    try:
        scanned, avg_chars = vlm_prep.is_scanned_pdf(doc)
        if visual == "off":
            return [], scanned, avg_chars

        stem = vlm_prep.safe_stem(str(pdf_path))
        if scanned or vlm_mode == "pages" or (visual == "force" and vlm_mode is None):
            return vlm_prep.render_pages(doc, stem, str(assets_dir), dpi), scanned, avg_chars

        assets = str(assets_dir)
        items = vlm_prep.extract_figures(doc, stem, assets, raw=raw_figures)
        if vector_pages:
            # Charts drawn as vectors have no embedded image; render those pages, then
            # any page whose text carries an Exhibit/Figure caption but still has no image.
            find_drawn = vlm_prep.extract_vector_chart_pages
            backfill = vlm_prep.render_caption_pages
            seen = {item["page"] - 1 for item in items}
            drawn = find_drawn(doc, stem, assets, dpi, vector_threshold, seen)
            items.extend(drawn)
            seen.update(item["page"] - 1 for item in drawn)
            captioned = vlm_prep.exhibit_caption_pages(doc)
            items.extend(backfill(doc, stem, assets, dpi, captioned, seen))

        if vlm_mode == "both":
            items.extend(vlm_prep.render_pages(doc, stem, str(assets_dir), dpi))
        return sorted(items, key=lambda item: (item["page"], item["filename"])), scanned, avg_chars
    finally:
        doc.close()


def _frontmatter(meta: dict, visual_items: int) -> str:
    lines = doc_to_md.make_yaml_frontmatter(meta).splitlines()
    lines[-1:-1] = [
        "output_mode: combined",
        "layout: page-adjacent",
        f"visual_items: {visual_items}",
    ]
    return "\n".join(lines)


# A short line that opens with a numbered exhibit/figure label is a caption: promote it to a
# heading so English reports (which have no 第X章 markers) still get a navigable outline.
CAPTION_LINE = re.compile(
    r"^(?:exhibit|figure|fig\.|box|table|chart)\s*\d+(?:\.\d+)*[a-z]?(?!\w)"
    r"|^(?:圖表|圖|表)\s*[0-9０-９一二三四五六七八九十]+(?![0-9０-９])",
    re.IGNORECASE,
)


def _is_caption(line: str) -> bool:
    text = line.strip()
    if not text or len(text) > 60 or text.endswith(("。", ".", "？", "?")):
        return False
    return bool(CAPTION_LINE.match(text)) and not any(q in text for q in '"“”')


def _page_markdown(page_text: str, page_number: int, convert_chinese: bool) -> list[str]:
    cleaned = doc_to_md.clean_text_block(page_text)
    cleaned = doc_to_md.merge_broken_paragraphs(cleaned)
    if convert_chinese and doc_to_md.OPENCC_AVAILABLE:
        cleaned = doc_to_md.convert_to_tw(cleaned)

    if not cleaned.strip():
        return [">本頁沒有可擷取文字，請依下方頁面影像逐字謄寫。"]

    sections = doc_to_md.detect_sections(cleaned)
    section_map: dict[int, dict] = {}
    for index, section in enumerate(sections, 1):
        section["anchor"] = f"p{page_number:03d}-s{index:02d}"
        if convert_chinese and doc_to_md.OPENCC_AVAILABLE:
            section["title"] = doc_to_md.convert_to_tw(section["title"])
        section_map[section["line_index"]] = section

    output: list[str] = []
    for line_index, line in enumerate(cleaned.splitlines()):
        if line_index in section_map:
            section = section_map[line_index]
            output.extend(
                [
                    doc_to_md.make_section_heading(section),
                    "",
                    doc_to_md.section_placeholder(section["anchor"]),
                    "",
                ]
            )
        elif _is_caption(line):
            output.extend([f"### {line.strip()}", ""])
        else:
            output.append(line)
    return output


def build_combined(
    pdf_path: Path,
    out_dir: Path,
    dpi: int,
    visual: str,
    vlm_mode: str | None,
    convert_chinese: bool,
    vector_threshold: int = vlm_prep.VECTOR_DRAW_THRESHOLD,
    vector_pages: bool = True,
    raw_figures: bool = False,
) -> tuple[Path, Path]:
    raw_meta, pages = doc_to_md.extract_pdf(str(pdf_path))
    pages = doc_to_md.strip_repeated_headers_footers(list(pages))  # drop running heads and page numbers
    meta = doc_to_md.pdf_meta_to_dict(raw_meta, str(pdf_path))
    meta["pages"] = len(pages)
    if convert_chinese and doc_to_md.simplified_share("\n".join(pages)) < doc_to_md.SIMPLIFIED_SHARE:
        convert_chinese = False  # already Traditional: s2twp would rewrite wording
        print("[INFO] 原文已是繁體，不做簡轉繁。", flush=True)
    if convert_chinese and doc_to_md.OPENCC_AVAILABLE:
        meta["title"] = doc_to_md.convert_to_tw(meta["title"])
        meta["author"] = doc_to_md.convert_to_tw(meta["author"])

    assets_dir = out_dir / "assets"
    visual_items, scanned, avg_chars = _collect_visual_items(
        pdf_path,
        assets_dir,
        dpi,
        visual,
        vlm_mode,
        vector_threshold=vector_threshold,
        vector_pages=vector_pages,
        raw_figures=raw_figures,
    )
    by_page: dict[int, list[dict]] = {}
    for item in visual_items:
        by_page.setdefault(int(item["page"]), []).append(item)

    parts = [
        _frontmatter(meta, len(visual_items)),
        "",
        f"# {meta['title']}",
        "",
        "> 圖像以「來源頁文字之後」的頁面相鄰方式排列，並非依 PDF 座標定位。",
        "",
    ]
    for page_number, page_text in enumerate(pages, 1):
        parts.extend([f"<!-- source-page: {page_number} -->", f"## 來源第 {page_number} 頁", ""])
        parts.extend(_page_markdown(page_text, page_number, convert_chinese))
        parts.append("")
        for item in by_page.get(page_number, []):
            kind = "數據圖表" if item["kind"] == "chart_page" else "圖像"
            parts.extend(
                [
                    f"### {kind}｜來源第 {page_number} 頁",
                    "",
                    f"![來源第 {page_number} 頁 {kind}]({item['rel_path']})",
                    "",
                    vlm_prep.PLACEHOLDER,
                    "",
                ]
            )

    stem = vlm_prep.safe_stem(str(pdf_path))
    md_path = out_dir / f"{stem}_完整知識庫.md"
    manifest_path = out_dir / f"{stem}_manifest.json"
    manifest_items = [
        {key: value for key, value in item.items() if key != "img_path"}
        for item in visual_items
    ]
    manifest = {
        "source": pdf_path.name,
        "combined_markdown": md_path.name,
        "output_mode": "combined",
        "layout": "page-adjacent",
        "pages": len(pages),
        "scanned": scanned,
        "average_sample_chars_per_page": round(avg_chars, 1),
        "visual_items": len(visual_items),
        "items": manifest_items,
        "generated_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
    }
    _atomic_write(md_path, "\n".join(parts).rstrip() + "\n")
    _atomic_write(manifest_path, json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    return md_path, manifest_path


def main() -> int:
    parser = argparse.ArgumentParser(description="產生圖文依來源頁相鄰的單一 PDF 知識庫 Markdown")
    parser.add_argument("input", help="PDF 路徑")
    parser.add_argument("-o", "--output", help="輸出資料夾", default=None)
    parser.add_argument("--dpi", type=int, default=150, help="視覺頁面渲染 DPI")
    parser.add_argument("--visual", choices=["auto", "force", "off"], default="auto")
    parser.add_argument("--vlm-mode", choices=["auto", "pages", "figures", "both"], default=None)
    gate = vlm_prep.VECTOR_DRAW_THRESHOLD
    parser.add_argument("--vector-threshold", metavar="N", type=int, default=gate,
                        help=f"一頁向量線條數到 N 就當圖表頁整頁存圖（預設 {gate}）")
    parser.add_argument("--no-vector-pages", help="只抽內嵌圖片，不偵測向量圖表頁、不依圖表標題補抓",
                        action="store_true")
    parser.add_argument("--raw-figures", help="內嵌圖片直接取原檔（透明背景可能變黑）",
                        action="store_true")
    parser.add_argument("--no-convert-chinese", help="不做簡轉繁，保留原文用字",
                        action="store_true")
    parser.add_argument("--ocr", default="off", choices=["auto", "force", "off"],
                        help="直接呼叫 combined 時預設沿用舊流程；一般使用 doc-to-md 自動分流")
    args = parser.parse_args()

    pdf_path = Path(args.input).expanduser().resolve()
    if not pdf_path.is_file() or pdf_path.suffix.lower() != ".pdf":
        print(f"[ERROR] combined mode 目前僅支援 PDF：{pdf_path}", file=sys.stderr)
        return 2
    out_dir = Path(args.output).expanduser().resolve() if args.output else pdf_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    if args.ocr != "off":
        if args.visual != "auto" or args.vlm_mode is not None:
            parser.error("OCR 不可與明確視覺覆寫同時使用")
        from ocr_to_md import convert, engine_available, scan_pages
        if scan_pages(pdf_path) or args.ocr == "force":
            available, reason = engine_available()
            if available:
                md_path, manifest_path, ok = convert(pdf_path, out_dir, output_mode="combined",
                                                     convert_chinese=not args.no_convert_chinese)
                print(f"[DONE] Combined Markdown: {md_path}\n[DONE] Manifest: {manifest_path}")
                return 0 if ok else 1
            if args.ocr == "force":
                print(f"[ERROR] OCR unavailable: {reason}", file=sys.stderr)
                return 2
    md_path, manifest_path = build_combined(
        pdf_path,
        out_dir,
        args.dpi,
        args.visual,
        args.vlm_mode,
        not args.no_convert_chinese,
        vector_threshold=args.vector_threshold,
        vector_pages=not args.no_vector_pages,
        raw_figures=args.raw_figures,
    )
    print(f"[DONE] Combined Markdown: {md_path}")
    print(f"[DONE] Manifest: {manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_COMBINED_KB_PY_753200849B

# doc-to-md/scripts/doc_md_router.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/doc_md_router.py")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/scripts/doc_md_router.py" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_DOC_MD_ROUTER_PY_07D0C45883'
#!/usr/bin/env python3
"""
doc_md_router.py — unified Doc/VLM to Markdown router.

This script does not replace doc_to_md.py or vlm_prep.py. It decides which
pipeline is appropriate for an input file and calls the bundled scripts:

- doc_to_md.py for text-first PDF / EPUB / TXT / DOCX conversion.
- vlm_prep.py for scanned PDFs, visual PDFs, images, and chart extraction.

A folder that contains documents is converted file by file (each through the
same routing); a folder holding only images keeps the visual route.
"""

from __future__ import annotations

# Converters run as subprocesses, so only the standard library is needed here.
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Optional


IMG_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff", ".gif"}
DOC_EXTS = {".pdf", ".epub", ".txt", ".docx"}
# Office formats this router does not read; anydoc handles them (SKILL.md Step 0).
ANYDOC_EXTS = {
    ".doc", ".docm", ".dotx", ".pptx", ".pptm", ".ppsx", ".ppsm", ".ppt", ".pps", ".pot",
    ".xlsx", ".xlsm", ".xlsb", ".xls", ".odt", ".ods", ".odp", ".rtf", ".csv",
}
SCANNED_CHARS_PER_PAGE = 80
VECTOR_DRAW_THRESHOLD = 25
# An embedded image smaller than this, or stretched thinner than 1:8, is treated as decoration.
MIN_IMG_WIDTH, MIN_IMG_HEIGHT = 250, 200
MIN_IMG_AREA = 80000
MAX_ASPECT_RATIO = 8
INSTALLED_DOC_TO_MD = Path.home() / ".codex" / "doc-to-md" / "doc-to-md-text"
INSTALLED_VLM_TO_MD = Path.home() / ".codex" / "doc-to-md" / "vlm-to-md"
LEGACY_VLM_TO_MD = Path.home() / ".codex" / "vlm-to-md" / "vlm-to-md"


def script_dir() -> Path:
    return Path(__file__).resolve().parent


def run(cmd: list[str]) -> int:
    print("[RUN] " + " ".join(str(x) for x in cmd), flush=True)
    return subprocess.call(cmd)


def vision_flags(args: argparse.Namespace) -> list[str]:
    """Chart-detection switches shared by vlm_prep.py and combined_kb.py."""
    flags: list[str] = []
    if args.vector_threshold is not None:
        flags += ["--vector-threshold", str(args.vector_threshold)]
    if args.no_vector_pages:
        flags.append("--no-vector-pages")
    if args.raw_figures:
        flags.append("--raw-figures")
    return flags


def installed_or_script(installed: tuple[Path, ...], script: Path) -> Optional[list[str]]:
    """Prefer user's fixed Terminal install, fall back to bundled script."""
    for candidate in installed:
        if candidate.exists() and os.access(candidate, os.X_OK):
            return [str(candidate)]
    if script.exists():
        return [sys.executable, str(script)]
    return None


def import_fitz():
    try:
        import pymupdf as fitz  # type: ignore
        return fitz
    except ImportError:
        try:
            import fitz  # type: ignore  # legacy name, deprecated since PyMuPDF 1.28
            return fitz
        except ImportError:
            print(
                "[ERROR] PyMuPDF is required for PDF routing. "
                "Run this router with the fixed install Python, for example: "
                "~/.codex/doc-to-md/venv/bin/python3 scripts/doc_md_router.py",
                file=sys.stderr,
            )
            return None


def pdf_signals(path: Path) -> dict:
    fitz = import_fitz()
    if fitz is None:
        return {"error": "missing_pymupdf"}

    doc = fitz.open(str(path))
    sample = min(len(doc), 10)
    total_chars = 0
    embedded_figures = 0
    vector_pages = 0
    caption_pages = 0
    caption_re = re.compile(r"^(?:exhibit|figure|圖表?|表)\s*\w", re.I)

    for i in range(sample):
        page = doc[i]
        text = page.get_text("text").strip()
        total_chars += len(text)

        for img_info in page.get_images(full=True):
            try:
                width, height = int(img_info[2]), int(img_info[3])
            except Exception:
                continue
            area = width * height
            aspect = max(width, height) / max(min(width, height), 1)
            if (
                width >= MIN_IMG_WIDTH
                and height >= MIN_IMG_HEIGHT
                and area >= MIN_IMG_AREA
                and aspect <= MAX_ASPECT_RATIO
            ):
                embedded_figures += 1

        try:
            if len(page.get_drawings()) >= VECTOR_DRAW_THRESHOLD:
                vector_pages += 1
        except Exception:
            pass

        if any(caption_re.match(line.strip()) for line in text.splitlines()):
            caption_pages += 1

    pages = len(doc)
    doc.close()
    avg_chars = total_chars / max(sample, 1)
    scanned = avg_chars < SCANNED_CHARS_PER_PAGE
    visual = scanned or embedded_figures > 0 or vector_pages > 0 or caption_pages > 0

    return {
        "pages": pages,
        "sample_pages": sample,
        "avg_chars_per_sample_page": round(avg_chars, 1),
        "scanned": scanned,
        "embedded_figures_sample": embedded_figures,
        "vector_pages_sample": vector_pages,
        "caption_pages_sample": caption_pages,
        "visual_needed": visual,
    }


def print_signals(signals: dict) -> None:
    print("[ROUTE] PDF signals:", flush=True)
    for key, value in signals.items():
        print(f"  - {key}: {value}", flush=True)


def scan_folder(folder: Path, exclude: Optional[Path]) -> tuple[list[Path], list[Path], list[Path]]:
    """Split a folder's files into documents, images and everything else."""
    documents: list[Path] = []
    images: list[Path] = []
    others: list[Path] = []
    for path in sorted(folder.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(folder)
        if any(part.startswith(".") for part in rel.parts):
            continue  # hidden files and folders such as .git or .DS_Store
        if path.name.startswith("~$"):
            continue  # Office lock file left while the document is open
        if exclude is not None and (path == exclude or exclude in path.parents):
            continue  # never feed earlier output back in
        ext = path.suffix.lower()
        if ext in DOC_EXTS:
            documents.append(path)
        elif ext in IMG_EXTS:
            images.append(path)
        else:
            others.append(path)
    return documents, images, others


def run_batch(args: argparse.Namespace, folder: Path, out_dir: Path,
              documents: list[Path], images: list[Path], others: list[Path]) -> int:
    """Route every document in a folder separately; one output folder per file."""
    print(f"[BATCH] {folder} -> {out_dir}", flush=True)
    print(f"[BATCH] 文件 {len(documents)}、影像 {len(images)}、其他 {len(others)}", flush=True)
    router = Path(__file__).resolve()
    done = skipped = failed = 0
    for doc in documents:
        rel = doc.relative_to(folder)
        ext = doc.suffix.lower()
        # Per-file folder keeps report.pdf and report.docx apart, and lets a rerun
        # tell which files are already done.
        dest = out_dir / rel.parent / f"{rel.stem}_{ext[1:]}"
        if dest.is_dir() and any(dest.iterdir()) and not args.overwrite:
            skipped += 1
            print(f"[SKIP] 已轉過（要重轉加 --overwrite）：{rel}", flush=True)
            continue
        cmd = [sys.executable, str(router), str(doc), "-o", str(dest),
               "--visual", args.visual, "--dpi", str(args.dpi)]
        if ext == ".pdf":
            cmd += ["--ocr", args.ocr]
            if args.output_mode == "combined":
                cmd += ["--output-mode", "combined"]
            if args.vlm_mode:
                cmd += ["--vlm-mode", args.vlm_mode]
            cmd += vision_flags(args)
        if args.no_convert_chinese:
            cmd.append("--no-convert-chinese")
        if args.bundled_only:
            cmd.append("--bundled-only")
        print(f"[BATCH] {rel}", flush=True)
        code = run(cmd)
        if code == 0:
            done += 1
        else:
            failed += 1
            print(f"[FAIL] {rel}（結束代碼 {code}）", file=sys.stderr, flush=True)
    for img in images:
        print(f"[SKIP] 影像不在批次裡處理：{img.relative_to(folder)}", flush=True)
    if images:
        print("[HINT] 影像要對所在資料夾另跑一次（視覺流程，要看圖）。", flush=True)
    for other in others:
        print(f"[SKIP] 不支援的格式（{other.suffix.lower() or '無副檔名'}）：{other.relative_to(folder)}", flush=True)
    if any(o.suffix.lower() in ANYDOC_EXTS for o in others):
        print("[HINT] 舊版 Word（.doc）、PowerPoint、Excel 等 Office 檔請改用 anydoc。", flush=True)
    print(f"[BATCH] 完成：成功 {done}、已轉過略過 {skipped}、失敗 {failed}、"
          f"影像另處理 {len(images)}、不支援 {len(others)}", flush=True)
    return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Auto-route PDF/EPUB/TXT/DOCX/images (or a whole folder) to doc_to_md.py and/or vlm_prep.py."
    )
    parser.add_argument("input", help="PDF, EPUB, TXT, DOCX, image file, image folder, or a folder of documents")
    parser.add_argument("--ocr", choices=["auto", "force", "off"], default="auto",
                        help="掃描／混合 PDF 優先本機 OCR；force 缺引擎時報錯；off 沿用 VLM")
    parser.add_argument("--pages", help="OCR 選頁，例如 1-5,8；須搭配 --ocr force")
    parser.add_argument("--max-side", help="OCR 頁圖長邊像素（預設 2400，可用 600–5000）；須搭配 --ocr force", type=int)
    parser.add_argument("--single-pass", help="OCR 只辨識一次；須搭配 --ocr force", action="store_true")
    parser.add_argument("-o", "--output", default=None, help="Output directory")
    parser.add_argument(
        "--visual",
        choices=["auto", "force", "off"],
        default="auto",
        help="auto=detect VLM need; force=always run VLM where supported; off=text only",
    )
    parser.add_argument(
        "--vlm-mode",
        choices=["auto", "pages", "figures", "both"],
        default=None,
        help="Override VLM mode when VLM is used",
    )
    parser.add_argument("--dpi", type=int, default=150, help="VLM page render DPI")
    parser.add_argument("--vector-threshold", metavar="N", type=int, default=None,
                        help="圖表頁判定門檻：一頁的向量線條數到 N 就整頁存圖（預設 25；漏抓圖表時調低到 20）")
    parser.add_argument("--no-vector-pages", help="不偵測向量畫成的圖表頁，也不依 Exhibit／Figure 標題補抓，只抽內嵌圖片",
                        action="store_true")
    parser.add_argument("--raw-figures", help="內嵌圖片直接取原檔（透明背景可能變黑）；預設改用白底重繪",
                        action="store_true")
    parser.add_argument(
        "--no-convert-chinese",
        help="Pass through to doc_to_md.py",
        action="store_true",
    )
    parser.add_argument(
        "--bundled-only",
        action="store_true",
        help="Ignore fixed Terminal installs and run bundled scripts with the current Python.",
    )
    parser.add_argument(
        "--output-mode",
        choices=["separate", "combined"],
        default="separate",
        help="separate=preserve text/VLM outputs; combined=one page-adjacent PDF Markdown plus manifest",
    )
    parser.add_argument("--overwrite",
                        help="資料夾批次：已轉過的檔案預設略過，加這個才重轉（文字知識庫會先備份舊檔）",
                        action="store_true")
    args = parser.parse_args()

    if args.ocr == "force" and (args.visual != "auto" or args.vlm_mode is not None):
        parser.error("--ocr force 不可與明確視覺覆寫同時使用")
    if (args.pages or args.single_pass or args.max_side) and args.ocr != "force":
        parser.error("--pages／--single-pass／--max-side 須搭配 --ocr force，避免在其他路線被忽略")

    input_path = Path(args.input).expanduser().resolve()
    if not input_path.exists():
        print(f"[ERROR] Input not found: {input_path}", file=sys.stderr)
        return 1

    if input_path.is_dir():
        # Default output sits beside the folder, so a rerun never reads its own results.
        batch_out = Path(args.output).expanduser().resolve() if args.output else (
            input_path.parent / f"{input_path.name}_md"
        )
        documents, images, others = scan_folder(input_path, batch_out)
        if documents:
            if args.pages or args.single_pass or args.max_side:
                parser.error("資料夾批次不支援 --pages／--single-pass／--max-side；請對單一 PDF 使用")
            batch_out.mkdir(parents=True, exist_ok=True)
            return run_batch(args, input_path, batch_out, documents, images, others)
        if not images:
            print(f"[ERROR] 資料夾裡沒有可轉的文件或影像：{input_path}", file=sys.stderr)
            return 2
        # Images only: fall through to the existing image-folder visual route.

    out_dir = Path(args.output).expanduser().resolve() if args.output else (
        input_path if input_path.is_dir() else input_path.parent
    )
    out_dir.mkdir(parents=True, exist_ok=True)

    scripts = script_dir()
    doc_script = scripts / "doc_to_md.py"
    vlm_script = scripts / "vlm_prep.py"
    doc_base = [sys.executable, str(doc_script)] if args.bundled_only else installed_or_script((INSTALLED_DOC_TO_MD,), doc_script)
    vlm_base = [sys.executable, str(vlm_script)] if args.bundled_only else installed_or_script((INSTALLED_VLM_TO_MD, LEGACY_VLM_TO_MD), vlm_script)

    ext = input_path.suffix.lower()
    is_image_input = input_path.is_dir() or ext in IMG_EXTS
    is_pdf = ext == ".pdf"
    is_text_doc = ext in {".epub", ".txt", ".docx"}

    if args.ocr == "force" and not is_pdf:
        parser.error("--ocr force 僅支援 PDF")

    if args.output_mode == "combined" and not is_pdf:
        print("[ERROR] --output-mode combined currently supports PDF input only.", file=sys.stderr)
        return 2

    exit_codes: list[int] = []

    if is_image_input:
        if args.visual == "off":
            print("[ERROR] Image inputs require visual routing; remove --visual off.", file=sys.stderr)
            return 2
        if not vlm_base:
            print(f"[ERROR] Missing VLM converter. Checked {INSTALLED_VLM_TO_MD} and {vlm_script}", file=sys.stderr)
            return 1
        mode = args.vlm_mode or "auto"
        exit_codes.append(run(vlm_base + ["--mode", mode, "--dpi", str(args.dpi), *vision_flags(args), str(input_path), "-o", str(out_dir)]))
        return max(exit_codes)

    if is_text_doc:
        if not doc_base:
            print(f"[ERROR] Missing text converter. Checked {INSTALLED_DOC_TO_MD} and {doc_script}", file=sys.stderr)
            return 1
        cmd = doc_base + ["--auto", str(input_path), "-o", str(out_dir)]
        if args.no_convert_chinese:
            cmd.insert(1, "--no-convert-chinese")
        exit_codes.append(run(cmd))
        return max(exit_codes)

    if not is_pdf:
        print(f"[ERROR] Unsupported input format: {ext or '(none)'}", file=sys.stderr)
        if ext in ANYDOC_EXTS:
            print("[HINT] 這類 Office 檔請改用 anydoc（SKILL.md Step 0）。", file=sys.stderr)
        return 2

    signals = pdf_signals(input_path)
    if signals.get("error"):
        return 1
    print_signals(signals)

    # Respect explicit visual overrides; normal PDFs keep the existing converters.
    if args.ocr != "off" and args.visual == "auto" and args.vlm_mode is None:
        from ocr_to_md import engine_available, scan_pages
        candidates = scan_pages(input_path)
        if candidates or args.ocr == "force":
            available, reason = engine_available()
            if available:
                cmd = [sys.executable, str(scripts / "ocr_to_md.py"), str(input_path),
                       "-o", str(out_dir), "--output-mode", args.output_mode]
                if args.pages:
                    cmd.extend(["--pages", args.pages])
                if args.single_pass:
                    cmd.append("--single-pass")
                if args.max_side:
                    cmd.extend(["--max-side", str(args.max_side)])
                if args.no_convert_chinese:
                    cmd.append("--no-convert-chinese")
                print(f"[ROUTE] Local OCR selected; scan pages={candidates}", flush=True)
                return run(cmd)
            if args.ocr == "force":
                print(f"[ERROR] OCR unavailable: {reason}", file=sys.stderr)
                return 2
            print(f"[ROUTE] OCR unavailable; using existing VLM fallback: {reason}", flush=True)

    scanned = bool(signals["scanned"])
    visual_needed = bool(signals["visual_needed"])
    if args.visual == "force":
        visual_needed = True
    elif args.visual == "off":
        visual_needed = False

    if args.output_mode == "combined":
        combined_script = scripts / "combined_kb.py"
        if not combined_script.is_file():
            print(f"[ERROR] Missing combined converter: {combined_script}", file=sys.stderr)
            return 1
        print("[ROUTE] Combined page-adjacent PDF output selected.", flush=True)
        combined_cmd = [
            sys.executable,
            str(combined_script),
            str(input_path),
            "-o",
            str(out_dir),
            "--dpi",
            str(args.dpi),
            "--visual",
            args.visual,
        ]
        if args.vlm_mode:
            combined_cmd.extend(["--vlm-mode", args.vlm_mode])
        combined_cmd.extend(vision_flags(args))
        if args.no_convert_chinese:
            combined_cmd.append("--no-convert-chinese")
        return run(combined_cmd)

    if scanned:
        print("[ROUTE] Scanned/image PDF detected: VLM pages pipeline only.", flush=True)
        if not vlm_base:
            print(f"[ERROR] Missing VLM converter. Checked {INSTALLED_VLM_TO_MD} and {vlm_script}", file=sys.stderr)
            return 1
        mode = args.vlm_mode or "pages"
        exit_codes.append(run(vlm_base + ["--mode", mode, "--dpi", str(args.dpi), *vision_flags(args), str(input_path), "-o", str(out_dir)]))
        return max(exit_codes)

    if not doc_base:
        print(f"[ERROR] Missing text converter. Checked {INSTALLED_DOC_TO_MD} and {doc_script}", file=sys.stderr)
        return 1
    print("[ROUTE] Text PDF detected: running doc_to_md.py.", flush=True)
    doc_cmd = doc_base + ["--auto", str(input_path), "-o", str(out_dir)]
    if args.no_convert_chinese:
        doc_cmd.insert(1, "--no-convert-chinese")
    exit_codes.append(run(doc_cmd))

    if visual_needed:
        if not vlm_base:
            print(f"[ERROR] Missing VLM converter. Checked {INSTALLED_VLM_TO_MD} and {vlm_script}", file=sys.stderr)
            return 1
        mode = args.vlm_mode or "figures"
        print(f"[ROUTE] Visual/chart signals detected: running vlm_prep.py --mode {mode}.", flush=True)
        exit_codes.append(run(vlm_base + ["--mode", mode, "--dpi", str(args.dpi), *vision_flags(args), str(input_path), "-o", str(out_dir)]))
    else:
        print("[ROUTE] No visual/chart signals detected: VLM skipped.", flush=True)

    return max(exit_codes) if exit_codes else 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_DOC_MD_ROUTER_PY_07D0C45883
chmod +x "{{SYNC_ROOT}}/skills/doc-to-md/scripts/doc_md_router.py"

# doc-to-md/scripts/doc_to_md.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/doc_to_md.py")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/scripts/doc_to_md.py" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_DOC_TO_MD_PY_66D9C3786D'
#!/usr/bin/env python3
"""
doc_to_md.py — Student-friendly document to Markdown converter
Supports: PDF, EPUB, TXT, DOCX (Word; needs python-docx)
Output: Clean Markdown with YAML frontmatter + section anchors for AI 助手 to annotate
"""

import sys
import os
import re
import shutil
import argparse
import datetime
from pathlib import Path
from collections import Counter

def _utf8_console():
    """Windows and redirected shells may start in cp1252; switch stdout/stderr to UTF-8.

    A stream that cannot be switched (no reconfigure, already detached) keeps its
    default rather than stopping the conversion.
    """
    for console in (sys.stdout, sys.stderr):
        switch = getattr(console, 'reconfigure', None)
        if switch is None:
            continue
        try:
            switch(errors='replace', encoding='utf-8')
        except Exception:  # noqa: BLE001 - any failure leaves the old encoding
            continue


_utf8_console()

# ── Dependency checks ──────────────────────────────────────────────────────────

def check_deps():
    missing = []
    for pkg, import_name in [
        ("PyMuPDF", "pymupdf"),
        ("ebooklib", "ebooklib"),
        ("beautifulsoup4", "bs4"),
        ("chardet", "chardet"),
        ("opencc-python-reimplemented", "opencc"),
    ]:
        try:
            __import__(import_name)
        except ImportError:
            missing.append(pkg)
    if missing:
        print(f"[ERROR] Missing packages: {', '.join(missing)}")
        print("Install with:")
        print(f"  pip install {' '.join(missing)} --break-system-packages")
        sys.exit(1)

check_deps()

import chardet
try:
    import pymupdf as fitz  # PyMuPDF
except ImportError:
    import fitz  # legacy name, deprecated since PyMuPDF 1.28
from bs4 import BeautifulSoup
import ebooklib
import ebooklib.epub as epub

try:
    import opencc
    OPENCC_AVAILABLE = True
except ImportError:
    OPENCC_AVAILABLE = False

# ── Section detection patterns ─────────────────────────────────────────────────

BOOK_SECTION_PATTERNS = [
    # Chinese book chapters (both Traditional 節 and Simplified 节 forms)
    (r'^第\s*([零一二三四五六七八九十百千\d]+)\s*章\s*(.{0,60})', 'chapter'),
    (r'^第\s*([零一二三四五六七八九十百千\d]+)\s*部\s*(.{0,60})', 'part'),
    (r'^第\s*([零一二三四五六七八九十百千\d]+)\s*[節节]\s*(.{0,60})', 'section'),
    # English book chapters
    (r'^Chapter\s+(\d+|[IVXLCDM]+)[:\.\s]\s*(.{0,60})', 'chapter'),
    (r'^Part\s+(\d+|[IVXLCDM]+)[:\.\s]\s*(.{0,60})', 'part'),
    (r'^Section\s+(\d+\.?\d*)[:\.\s]\s*(.{0,60})', 'section'),
    # Numbered headings like "1. Introduction" or "1.1 Overview"
    (r'^(\d+)\.\s+([A-Z\u4e00-\u9fff].{0,60})', 'numbered'),
]

TRANSCRIPT_SECTION_PATTERNS = [
    # Chinese lecture/course (both Traditional 講/課 and Simplified 讲/课 forms)
    (r'^第\s*([零一二三四五六七八九十百千\d]+)\s*[講讲]\s*(.{0,60})', 'lecture'),
    (r'^第\s*([零一二三四五六七八九十百千\d]+)\s*[課课]\s*(.{0,60})', 'lesson'),
    (r'^第\s*([零一二三四五六七八九十百千\d]+)\s*單元\s*(.{0,60})', 'unit'),
    (r'^第\s*([零一二三四五六七八九十百千\d]+)\s*单元\s*(.{0,60})', 'unit'),
    # English lecture
    (r'^Lecture\s+(\d+)[:\.\s]\s*(.{0,60})', 'lecture'),
    (r'^Lesson\s+(\d+)[:\.\s]\s*(.{0,60})', 'lesson'),
    (r'^Module\s+(\d+)[:\.\s]\s*(.{0,60})', 'module'),
    # Timestamps (transcript style)
    (r'^(\d{1,2}:\d{2}(?::\d{2})?)\s+(.{0,80})', 'timestamp'),
]

ALL_SECTION_PATTERNS = BOOK_SECTION_PATTERNS + TRANSCRIPT_SECTION_PATTERNS

# ── Chinese number conversion ──────────────────────────────────────────────────

ZH_DIGITS = {'零':0,'一':1,'二':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9,'十':10,'百':100,'千':1000}

def zh_num_to_int(s):
    """Convert Chinese number string to integer (best-effort)."""
    if s.isdigit():
        return int(s)
    result, current = 0, 0
    for ch in s:
        if ch in ZH_DIGITS:
            val = ZH_DIGITS[ch]
            if val >= 10:
                if current == 0:
                    current = 1
                result += current * val
                current = 0
            else:
                current = val
    return result + current

# ── OpenCC conversion ──────────────────────────────────────────────────────────

_converter = None

def get_converter():
    global _converter
    if _converter is None and OPENCC_AVAILABLE:
        try:
            _converter = opencc.OpenCC('s2twp')
        except Exception:
            _converter = None
    return _converter

def convert_to_tw(text: str) -> str:
    conv = get_converter()
    if conv is None:
        return text
    try:
        return conv.convert(text)
    except Exception:
        return text


SIMPLIFIED_SHARE = 0.02  # share of Han characters that only exist in Simplified form


def simplified_share(text: str) -> float:
    """Share of Han characters a character-level s2t conversion would change.

    s2twp also swaps whole words (項目 -> 專案, 信息 -> 訊息), which rewrites a
    document that is already Traditional, so conversion only runs when the
    text is actually Simplified.
    """
    if not OPENCC_AVAILABLE:
        return 0.0
    han = re.findall(r'[一-鿿]', text)
    if not han:
        return 0.0
    try:
        chars_only = opencc.OpenCC('s2t')
    except Exception:
        return 1.0  # cannot measure: keep the old behaviour
    sample = ''.join(han[:20000])
    converted = chars_only.convert(sample)
    changed = sum(1 for a, b in zip(sample, converted) if a != b)
    return changed / len(sample)

# ── Text cleaning utilities ────────────────────────────────────────────────────

def detect_encoding(raw: bytes) -> str:
    result = chardet.detect(raw)
    enc = result.get('encoding') or 'utf-8'
    # Normalize common aliases
    enc = enc.lower().replace('-', '').replace('_', '')
    mapping = {'big5hkscs': 'big5', 'gb2312': 'gb18030', 'gbk': 'gb18030', 'gb18030': 'gb18030'}
    return mapping.get(enc, enc)

def clean_text_block(text: str) -> str:
    """Remove common PDF artifacts and normalize whitespace."""
    lines = text.splitlines()
    cleaned = []
    for line in lines:
        # Strip leading/trailing whitespace
        line = line.strip()
        # Skip very short lines that are likely page numbers or artifacts
        if re.match(r'^\d+$', line) and len(line) <= 4:
            continue
        # Skip lines that are only punctuation/symbols (common PDF artifacts)
        if line and all(c in '─━—–-=~·•◆▪□■○●※★☆†‡§¶' for c in line):
            continue
        cleaned.append(line)
    return '\n'.join(cleaned)

def merge_broken_paragraphs(text: str) -> str:
    """
    Merge lines that were broken mid-sentence (soft line breaks in PDFs).
    Heuristic: if a line does NOT end with sentence-ending punctuation
    and the next line does NOT start with a capital letter or Chinese char at start of sentence,
    merge them.
    """
    lines = text.splitlines()
    result = []
    i = 0
    while i < len(lines):
        line = lines[i]
        # Check if this line should be merged with next
        while (i + 1 < len(lines)
               and line
               and lines[i + 1]
               and not re.search(r'[。！？!?\.…]\s*$', line)
               and not re.match(r'^[A-Z\u4e00-\u9fff#\-\*]', lines[i + 1])
               and not re.match(r'^\s*$', lines[i + 1])
               and len(line) > 40):  # Only merge reasonably long lines
            i += 1
            line = line.rstrip() + ' ' + lines[i].lstrip()
        result.append(line)
        i += 1
    return '\n'.join(result)

def strip_repeated_headers_footers(pages_text: list[str]) -> list[str]:
    """
    Detect lines appearing on >50% of pages and remove them
    (these are likely headers/footers).
    """
    if len(pages_text) < 4:
        return pages_text

    # Count line frequency across pages
    all_lines = []
    for page in pages_text:
        # Only check first 3 and last 3 lines of each page
        lines = [l.strip() for l in page.splitlines() if l.strip()]
        all_lines.extend(lines[:3] + lines[-3:])

    line_counts = Counter(all_lines)
    threshold = max(3, len(pages_text) * 0.5)
    repeated = {line for line, count in line_counts.items() if count >= threshold and len(line) > 3}

    if not repeated:
        return pages_text

    cleaned = []
    for page in pages_text:
        lines = page.splitlines()
        filtered = [l for l in lines if l.strip() not in repeated]
        cleaned.append('\n'.join(filtered))
    return cleaned

# ── PDF extraction ─────────────────────────────────────────────────────────────

def extract_pdf(path: str) -> tuple[dict, list[str]]:
    """Returns (metadata, pages_text_list)."""
    doc = fitz.open(path)
    meta = doc.metadata or {}

    # Check for image-only PDF
    total_chars = sum(len(page.get_text()) for page in doc)
    avg_chars = total_chars / max(len(doc), 1)
    if avg_chars < 80:
        print(f"[WARN] Low text density ({avg_chars:.0f} chars/page avg). This may be a scanned PDF.")
        print("[WARN] OCR not included — consider using Adobe Acrobat, tesseract, or MinerU first.")

    pages = []
    for page in doc:
        text = page.get_text("text")
        pages.append(text)

    doc.close()
    return meta, pages

def pdf_meta_to_dict(raw_meta: dict, path: str) -> dict:
    title = raw_meta.get('title') or Path(path).stem
    author = raw_meta.get('author') or 'Unknown'
    total_pages = raw_meta.get('page_count') or 0
    return {
        'title': title.strip(),
        'author': author.strip(),
        'source': Path(path).name,
        'pages': total_pages,
        'format': 'PDF',
    }

# ── EPUB extraction ────────────────────────────────────────────────────────────

EPUB_NON_TEXT_TAGS = ['head', 'nav', 'script', 'style']


def extract_epub(path: str) -> tuple[dict, list[str]]:
    """Returns (metadata, chapters_text_list)."""
    book = epub.read_epub(path)

    meta = {}
    for key in ['title', 'creator', 'language', 'identifier']:
        items = book.get_metadata('DC', key)
        if items:
            meta[key] = items[0][0] if isinstance(items[0], tuple) else str(items[0])

    chapters = []
    for item in book.get_items_of_type(ebooklib.ITEM_DOCUMENT):
        try:
            content = item.get_content()
            soup = BeautifulSoup(content, 'lxml')
            # Page chrome and code are not chapter text.
            for unwanted in soup.find_all(EPUB_NON_TEXT_TAGS):
                unwanted.decompose()
            text = soup.get_text(separator='\n')
            text = re.sub(r'\n{3,}', '\n\n', text)
            if text.strip():
                chapters.append(text.strip())
        except Exception:
            continue

    return meta, chapters

def epub_meta_to_dict(raw_meta: dict, path: str) -> dict:
    return {
        'title': (raw_meta.get('title') or Path(path).stem).strip(),
        'author': (raw_meta.get('creator') or 'Unknown').strip(),
        'source': Path(path).name,
        'pages': len([]),  # Will be updated later
        'format': 'EPUB',
    }

# ── TXT extraction ─────────────────────────────────────────────────────────────

def extract_txt(path: str) -> tuple[dict, list[str]]:
    """Returns (metadata, [full_text])."""
    raw = Path(path).read_bytes()
    enc = detect_encoding(raw)
    try:
        text = raw.decode(enc, errors='replace')
    except (LookupError, UnicodeDecodeError):
        text = raw.decode('utf-8', errors='replace')

    meta = {'title': Path(path).stem, 'author': 'Unknown', 'format': 'TXT'}
    return meta, [text]

def txt_meta_to_dict(raw_meta: dict, path: str) -> dict:
    return {
        'title': raw_meta.get('title', Path(path).stem).strip(),
        'author': raw_meta.get('author', 'Unknown').strip(),
        'source': Path(path).name,
        'pages': 0,
        'format': 'TXT',
    }

# ── DOCX extraction ────────────────────────────────────────────────────────────
# Word already knows its structure, so headings come from paragraph styles and
# outline levels instead of the text patterns used for PDF/EPUB/TXT.

DOCX_HEADING_NAME = re.compile(r'^(?:heading|標題|标题)\s*([1-9])$', re.IGNORECASE)
# Author values written by tools or shared accounts rather than a person.
GENERIC_DOCX_AUTHORS = {'python-docx', 'unknown', 'author', 'user', 'admin', 'administrator',
                        'windows user', 'microsoft office user', 'microsoft office 使用者'}
# str.splitlines() also breaks on these; keep one Word line on one Markdown line.
LINE_SEPARATORS = re.compile(r'[\r\x0b\x0c\x1c-\x1e\x85  ]')


def _single_line(text: str) -> str:
    return ' '.join(LINE_SEPARATORS.sub(' ', text).split())


def _outline_level(p_pr):
    """0-based outline level stored in a w:pPr element; None for body text."""
    if p_pr is None:
        return None
    from docx.oxml.ns import qn
    node = p_pr.find(qn('w:outlineLvl'))
    if node is None:
        return None
    try:
        value = int(node.get(qn('w:val')))
    except (TypeError, ValueError):
        return None
    return value if 0 <= value <= 8 else None  # 9 marks body text


def docx_heading_depth(paragraph):
    """1-based heading depth, 'title' for the Title style, or None.

    Built-in heading styles keep English names such as "Heading 1" even when
    Word runs in Chinese; the outline level catches custom heading styles.
    """
    style = paragraph.style
    name = (style.name or '').strip() if style is not None else ''
    if name.lower() == 'title':
        return 'title'
    match = DOCX_HEADING_NAME.match(name)
    if match:
        return int(match.group(1))
    level = _outline_level(paragraph._p.pPr)
    hops = 0
    while level is None and style is not None and hops < 10:
        level = _outline_level(style.element.pPr)
        style = style.base_style
        hops += 1
    return level + 1 if level is not None else None


def docx_list_level(paragraph):
    """Indent level for a bulleted or numbered paragraph, else None."""
    p_pr = paragraph._p.pPr
    if p_pr is not None and p_pr.numPr is not None:
        ilvl = p_pr.numPr.ilvl
        try:
            return int(ilvl.val) if ilvl is not None and ilvl.val is not None else 0
        except (TypeError, ValueError):
            return 0
    name = paragraph.style.name if paragraph.style is not None else ''
    return 0 if name and name.lower().startswith('list') else None


def docx_table_lines(table) -> list[str]:
    """Render a Word table as a Markdown table; the first row is the header."""
    rows = []
    for row in table.rows:
        cells, previous = [], None
        for cell in row.cells:
            if previous is not None and cell._tc is previous:
                cells.append('')  # merged cell: text once, keep the other columns aligned
                continue
            previous = cell._tc
            parts = [_single_line(p) for p in cell.text.split('\n')]
            cells.append('<br>'.join(p for p in parts if p).replace('|', '\\|'))
        if any(cells):
            rows.append(cells)
    if not rows:
        return []
    width = max(len(r) for r in rows)
    rows = [r + [''] * (width - len(r)) for r in rows]
    lines = ['| ' + ' | '.join(rows[0]) + ' |', '|' + ' --- |' * width]
    lines.extend('| ' + ' | '.join(r) + ' |' for r in rows[1:])
    return lines


def iter_docx_blocks(document):
    """Yield body paragraphs and tables in reading order.

    Content controls (w:sdt) are opened, except a generated table of contents,
    which would only repeat the headings as body text.
    """
    import docx.table
    import docx.text.paragraph
    from docx.oxml.ns import qn

    wrap_as = {qn('w:p'): docx.text.paragraph.Paragraph, qn('w:tbl'): docx.table.Table}
    control_tag, inner_tag = qn('w:sdt'), qn('w:sdtContent')
    gallery_path, value_attr = './/' + qn('w:docPartGallery'), qn('w:val')

    def is_generated_toc(control) -> bool:
        gallery = control.find(gallery_path)
        return gallery is not None and 'contents' in (gallery.get(value_attr) or '').lower()

    def walk(container):
        for node in container.iterchildren():
            wrapper = wrap_as.get(node.tag)
            if wrapper is not None:
                yield wrapper(node, document)
            elif node.tag == control_tag and not is_generated_toc(node):
                inner = node.find(inner_tag)
                if inner is not None:
                    yield from walk(inner)

    yield from walk(document.element.body)


def extract_docx(path: str) -> tuple[dict, str, list[dict], list[str]]:
    """Returns (metadata, full_text, style-based sections, warnings)."""
    try:
        import docx  # python-docx
        from docx.table import Table
    except ImportError:
        print("[ERROR] Word (.docx) 需要 python-docx：重跑 doc-to-md 安裝程式，或改用 anydoc。")
        sys.exit(1)
    try:
        document = docx.Document(path)
    except Exception as exc:  # encrypted, damaged, or not a .docx package
        print(f"[ERROR] 無法開啟這個 Word 檔：{exc}")
        print("[ERROR] 加密或損壞的檔案要先處理；舊版 .doc、.docm 與範本 .dotx 請改用 anydoc。")
        sys.exit(1)

    # The file's stored title is often a template leftover ("Word Document"),
    # which would give every converted file the same name; use the Title-style
    # paragraph, else the file name.
    title = ''
    author = _single_line(document.core_properties.author or '')
    if author.lower() in GENERIC_DOCX_AUTHORS:
        author = ''
    lines: list[str] = []
    sections: list[dict] = []
    last_kind = None

    def add(block_lines: list[str], kind: str) -> None:
        nonlocal last_kind
        if lines and not (kind == 'list' and last_kind == 'list'):
            lines.append('')  # blank line between blocks; list items stay together
        lines.extend(block_lines)
        last_kind = kind

    for block in iter_docx_blocks(document):
        if isinstance(block, Table):
            table_lines = docx_table_lines(block)
            if table_lines:
                add(table_lines, 'table')
            continue
        parts = [_single_line(p) for p in block.text.split('\n')]
        parts = [p for p in parts if p]
        if not parts:
            continue
        depth = docx_heading_depth(block)
        if depth == 'title':
            if not title:
                title = ' '.join(parts)
                continue
            depth = 1
        if depth:
            heading = ' '.join(parts)
            add([heading], 'heading')
            sections.append({
                'line_index': len(lines) - 1,
                'level': 'heading',
                'depth': depth,
                'num': '',
                'title': heading,
                'original_line': heading,
            })
            continue
        list_level = docx_list_level(block)
        if list_level is not None:
            add(['  ' * min(list_level, 8) + '- ' + ' '.join(parts)], 'list')
        else:
            add(parts, 'paragraph')

    warnings = []
    body_xml = document.element.body.xml
    pictures = body_xml.count('<pic:pic')
    text_boxes = body_xml.count('<w:txbxContent')
    if pictures:
        warnings.append(f"Word 檔有 {pictures} 張圖片沒有轉入 Markdown。")
    if text_boxes:
        warnings.append(f"Word 檔有 {text_boxes} 個文字方塊沒有轉入 Markdown，裡面的字要另外核對。")

    meta = {
        'title': title or Path(path).stem,
        'author': author or 'Unknown',
        'source': Path(path).name,
        'pages': 0,
        'format': 'DOCX',
    }
    return meta, '\n'.join(lines), sections, warnings

# ── Section detection ──────────────────────────────────────────────────────────

def detect_sections(text: str) -> list[dict]:
    """
    Detect section boundaries. Returns list of:
    {'index': int, 'level': 'chapter'|'part'|..., 'num': str, 'title': str, 'line': str}
    """
    sections = []
    lines = text.splitlines()

    for i, line in enumerate(lines):
        stripped = line.strip()
        if not stripped or len(stripped) < 2:
            continue
        for pattern, level in ALL_SECTION_PATTERNS:
            m = re.match(pattern, stripped, re.IGNORECASE)
            if m:
                num_raw = m.group(1)
                title_raw = m.group(2).strip() if len(m.groups()) >= 2 else ''
                # Clean title (remove trailing punctuation)
                title_raw = re.sub(r'[：:。\s]+$', '', title_raw)
                sections.append({
                    'line_index': i,
                    'level': level,
                    'num': num_raw,
                    'title': title_raw,
                    'original_line': stripped,
                })
                break  # Only match first pattern per line

    return sections

def assign_anchors(sections: list[dict]) -> list[dict]:
    """Assign Obsidian-compatible anchor IDs to each section."""
    chapter_count = 0
    heading_count = 0
    for sec in sections:
        level = sec['level']
        if level == 'heading':
            heading_count += 1
            sec['anchor'] = f"h-{heading_count:02d}"
        elif level in ('chapter', 'lecture', 'lesson', 'unit', 'module', 'numbered'):
            chapter_count += 1
            sec['anchor'] = f"ch-{chapter_count:02d}"
        elif level == 'part':
            sec['anchor'] = f"part-{sec['num']}"
        elif level == 'timestamp':
            sec['anchor'] = f"ts-{sec['num'].replace(':', '-')}"
        else:
            sec['anchor'] = f"sec-{sec['num']}"
    return sections

# ── Markdown assembly ──────────────────────────────────────────────────────────

def make_yaml_frontmatter(meta: dict) -> str:
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    lines = [
        '---',
        f"title: \"{meta.get('title', 'Unknown').replace(chr(34), chr(39))}\"",
        f"author: \"{meta.get('author', 'Unknown').replace(chr(34), chr(39))}\"",
        f"source: \"{meta.get('source', '')}\"",
        f"format: {meta.get('format', 'Unknown')}",
        f"pages: {meta.get('pages', 0)}",
        f"converted_at: \"{now}\"",
        '---',
    ]
    return '\n'.join(lines)

def make_section_heading(sec: dict) -> str:
    """Generate heading with anchor for a detected section."""
    level = sec['level']
    num = sec['num']
    title = sec['title']
    anchor = sec.get('anchor', '')

    if level in ('chapter',):
        prefix = f"第{num}章"
        if title:
            heading = f"## {prefix} {title}"
        else:
            heading = f"## {prefix}"
    elif level == 'part':
        prefix = f"第{num}部"
        heading = f"# {prefix} {title}" if title else f"# {prefix}"
    elif level in ('lecture',):
        prefix = f"第{num}講"
        heading = f"## {prefix} {title}" if title else f"## {prefix}"
    elif level in ('lesson',):
        prefix = f"第{num}課"
        heading = f"## {prefix} {title}" if title else f"## {prefix}"
    elif level == 'unit':
        prefix = f"第{num}單元"
        heading = f"## {prefix} {title}" if title else f"## {prefix}"
    elif level == 'timestamp':
        heading = f"### {num} {title}" if title else f"### {num}"
    elif level == 'numbered':
        heading = f"## {num}. {title}"
    elif level == 'heading':
        # H1 is the document title, so Word heading 1 becomes ##.
        heading = f"{'#' * min(sec.get('depth', 1) + 1, 6)} {title}"
    else:
        # Fallback: use original line as heading
        heading = f"## {sec['original_line']}"

    if anchor:
        heading += f" ^{anchor}"
    return heading

def section_placeholder(anchor: str) -> str:
    """Generate the placeholder callout block the AI assistant will fill in."""
    return (
        f"> [!note] 章節摘要\n"
        f"> **摘要**：（AI 助手將在此填入本節摘要）\n"
        f"> **關鍵字**：（AI 助手將在此填入關鍵字）"
    )

def build_markdown(meta: dict, full_text: str, sections: list[dict], convert_chinese: bool) -> str:
    """Assemble the final Markdown document."""
    if convert_chinese and OPENCC_AVAILABLE:
        full_text = convert_to_tw(full_text)
        for sec in sections:
            sec['title'] = convert_to_tw(sec['title'])

    frontmatter = make_yaml_frontmatter(meta)
    lines = full_text.splitlines()

    # Build a map: line_index → section
    sec_map = {sec['line_index']: sec for sec in sections}

    output_parts = [frontmatter, '']

    # If no sections detected, add a single placeholder
    if not sections:
        # Add a generic document intro callout
        output_parts.append(f"# {meta.get('title', 'Document')}")
        output_parts.append('')
        output_parts.append(section_placeholder('doc-main'))
        output_parts.append('')
        output_parts.append(full_text)
        return '\n'.join(output_parts)

    # Add document title
    output_parts.append(f"# {meta.get('title', 'Document')}")
    output_parts.append('')

    current_section_lines = []
    current_anchor = None
    in_section = False

    for i, line in enumerate(lines):
        if i in sec_map:
            # Flush previous section content
            if in_section and current_section_lines:
                content = '\n'.join(current_section_lines).strip()
                if content:
                    output_parts.append(content)
                output_parts.append('')

            # Emit new section heading
            sec = sec_map[i]
            output_parts.append(make_section_heading(sec))
            output_parts.append('')
            if sec.get('callout', True):
                output_parts.append(section_placeholder(sec.get('anchor', '')))
                output_parts.append('')

            current_section_lines = []
            current_anchor = sec.get('anchor')
            in_section = True
        else:
            if in_section:
                current_section_lines.append(line)
            else:
                # Pre-section content (intro, preface, etc.)
                output_parts.append(line)

    # Flush last section
    if in_section and current_section_lines:
        content = '\n'.join(current_section_lines).strip()
        if content:
            output_parts.append(content)

    return '\n'.join(output_parts)

# ── Main pipeline ──────────────────────────────────────────────────────────────

def process_file(input_path: str, output_dir: str, convert_chinese: bool,
                 force_convert: bool = False) -> str:
    """Full pipeline. Returns path to output Markdown file."""
    path = Path(input_path)
    ext = path.suffix.lower()

    print(f"[INFO] Processing: {path.name} ({ext.upper()[1:]})")

    # 1. Extract text and metadata
    style_sections = None
    if ext == '.docx':
        meta, full_text, style_sections, notes = extract_docx(input_path)
        for note in notes:
            print(f"[WARN] {note}")
    elif ext == '.pdf':
        raw_meta, pages = extract_pdf(input_path)
        meta = pdf_meta_to_dict(raw_meta, input_path)
        meta['pages'] = len(pages)
        pages = strip_repeated_headers_footers(pages)
        full_text = '\n'.join(pages)
    elif ext == '.epub':
        raw_meta, chapters = extract_epub(input_path)
        meta = epub_meta_to_dict(raw_meta, input_path)
        meta['pages'] = len(chapters)
        full_text = '\n\n'.join(chapters)
    elif ext == '.txt':
        raw_meta, parts = extract_txt(input_path)
        meta = txt_meta_to_dict(raw_meta, input_path)
        full_text = parts[0]
    else:
        print(f"[ERROR] Unsupported format: {ext}")
        sys.exit(1)

    print(f"[INFO] Extracted ~{len(full_text):,} characters")

    if convert_chinese and not force_convert:
        share = simplified_share(full_text)
        if share < SIMPLIFIED_SHARE:
            convert_chinese = False
            print(f"[INFO] 原文已是繁體（簡體字 {share:.1%}），不做簡轉繁，避免改到用詞；"
                  "夾雜的簡體段落維持原樣，要轉加 --force-convert-chinese。")

    # 2. Clean text. Word paragraphs are already whole, and the PDF clean-up
    #    would strip list indentation and drop short numeric paragraphs.
    if ext != '.docx':
        full_text = clean_text_block(full_text)
        full_text = merge_broken_paragraphs(full_text)

    # 3. Detect sections: Word heading styles first, text patterns otherwise
    if style_sections:
        sections = style_sections
        top = min(sec['depth'] for sec in sections)
        for sec in sections:
            # A file whose outline starts at heading 2 still starts at ## here.
            sec['depth'] = sec['depth'] - top + 1
            # Summaries for the top two heading levels; deeper ones stay plain headings.
            sec['callout'] = sec['depth'] <= 2
        print("[INFO] Sections taken from Word heading styles")
    else:
        if ext == '.docx':
            print("[WARN] Word 檔沒有用標題樣式，改用文字樣式（第一章、1. 等）判斷章節。")
        sections = detect_sections(full_text)
    sections = assign_anchors(sections)
    print(f"[INFO] Detected {len(sections)} sections")

    # 4. Build Markdown
    md_content = build_markdown(meta, full_text, sections, convert_chinese)

    # 5. Determine output filename (also apply opencc to title/author)
    raw_title = meta.get('title', path.stem)
    raw_author = meta.get('author', 'Unknown')
    if convert_chinese and OPENCC_AVAILABLE:
        raw_title = convert_to_tw(raw_title)
        raw_author = convert_to_tw(raw_author)
        # Also fix YAML frontmatter inside md_content
        md_content = md_content.replace(
            f'title: "{meta.get("title", "")}"',
            f'title: "{raw_title}"', 1)
        md_content = md_content.replace(
            f'author: "{meta.get("author", "")}"',
            f'author: "{raw_author}"', 1)
        # Fix H1 line
        md_content = md_content.replace(
            f'# {meta.get("title", "")}',
            f'# {raw_title}', 1)
    title = re.sub(r'[^\w\s\u4e00-\u9fff-]', '', raw_title)
    title = re.sub(r'\s+', '_', title.strip())[:50]
    author = re.sub(r'[^\w\s\u4e00-\u9fff-]', '', raw_author)
    author = re.sub(r'\s+', '_', author.strip())[:20]

    if author and author != 'Unknown':
        out_name = f"{author}_{title}_知識庫.md"
    else:
        out_name = f"{title}_知識庫.md"

    out_path = Path(output_dir) / out_name
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists():
        # A rerun must not silently replace summaries someone already filled in.
        stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
        backup = out_path.with_name(f"{out_path.name}.bak-{stamp}")
        shutil.copyfile(out_path, backup)
        print(f"[WARN] 已有同名知識庫，舊檔先備份到：{backup}")
    out_path.write_text(md_content, encoding='utf-8')

    print(f"[INFO] Output: {out_path}")
    print(f"[INFO] Size: {out_path.stat().st_size:,} bytes")
    print(f"[INFO] Sections with placeholders: {sum(1 for s in sections if s.get('callout', True))}")

    return str(out_path)

# ── CLI ────────────────────────────────────────────────────────────────────────

CLI_EXAMPLES = """
Examples:
  python3 doc_to_md.py book.pdf
  python3 doc_to_md.py --auto lecture.txt -o ./100_Todo/projects/doc-to-md/lecture/
  python3 doc_to_md.py report.docx -o ./100_Todo/projects/doc-to-md/report/
  python3 doc_to_md.py --no-convert-chinese ebook.epub -o ./100_Todo/projects/doc-to-md/ebook/
        """

# On/off switches, in the order --help lists them.
CLI_SWITCHES = (
    ('--auto', 'Auto-detect format (default behavior, kept for compatibility)'),
    ('--no-convert-chinese', 'Skip Simplified → Traditional Chinese conversion'),
    ('--force-convert-chinese', 'Convert even when the text is already mostly Traditional'),
)


def main():
    cli = argparse.ArgumentParser(
        epilog=CLI_EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description='Convert PDF/EPUB/TXT/DOCX to clean Markdown with section anchors',
    )
    cli.add_argument('input', help='Input file (PDF, EPUB, TXT, or DOCX)')
    for switch, explanation in CLI_SWITCHES:
        cli.add_argument(switch, help=explanation, action='store_true')
    cli.add_argument('-o', '--output-dir', default=None,
                     help='Output directory (default: same directory as input file)')

    args = cli.parse_args()

    # Resolve paths
    input_path = os.path.expanduser(args.input)
    if not os.path.isfile(input_path):
        print(f"[ERROR] File not found: {input_path}")
        sys.exit(1)

    if args.output_dir:
        output_dir = os.path.expanduser(args.output_dir)
    else:
        output_dir = str(Path(input_path).parent)

    convert_chinese = not args.no_convert_chinese
    if convert_chinese and not OPENCC_AVAILABLE:
        print("[WARN] opencc not available, skipping Chinese conversion")
        convert_chinese = False

    if args.no_convert_chinese and args.force_convert_chinese:
        cli.error('--no-convert-chinese 與 --force-convert-chinese 不能同時使用')

    # Run pipeline
    out_path = process_file(input_path, output_dir, convert_chinese, args.force_convert_chinese)
    print(f"\n[DONE] Markdown saved to:\n  {out_path}")
    print("\nNext step: Ask AI 助手 to read this file and fill in the 章節摘要 callouts.")

if __name__ == '__main__':
    main()
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_DOC_TO_MD_PY_66D9C3786D

# doc-to-md/scripts/install.bat
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/install.bat")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/scripts/install.bat" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_INSTALL_BAT_63EC789819'
@echo off
setlocal EnableDelayedExpansion EnableExtensions
rem Switch the console to UTF-8 so the Chinese messages below display correctly.
chcp 65001 >nul 2>nul
title doc-to-md 安裝程式

echo.
echo ============================================================
echo   doc-to-md 安裝程式
echo ============================================================
echo.

set "INSTALL_DIR=%USERPROFILE%\.codex\doc-to-md"
set "SCRIPT_DIR=%~dp0"
set "SKILL_SRC=%SCRIPT_DIR%skill"
set "EXTRACT_DIR="
set "VENV_PY=%INSTALL_DIR%\venv\Scripts\python.exe"
set "WITH_OCR=0"
if "%~1"=="--with-ocr" set "WITH_OCR=1"
if not "%~1"=="" if not "%~1"=="--with-ocr" (
    echo Usage: install.bat [--with-ocr]
    exit /b 2
)

:: This installer supports both the original outer installer folder
:: and the LazyPack embedded location: skills\doc-to-md\scripts\install.bat.
if not exist "%SKILL_SRC%\scripts\requirements.txt" (
    for %%I in ("%SCRIPT_DIR%..") do set "SKILL_SRC=%%~fI"
)

:: If the original package only contains skill.zip, extract it first.
if not exist "%SKILL_SRC%\scripts\requirements.txt" (
    if not exist "%SCRIPT_DIR%skill.zip" (
        echo 找不到 requirements.txt 或 skill.zip，請確認安裝包已完整解壓縮，或已先安裝三 Agent 共用 skill。
        pause
        exit /b 1
    )

    set "EXTRACT_DIR=%TEMP%\doc-to-md-skill-%RANDOM%%RANDOM%"
    set "DOC_TO_MD_SKILL_ZIP=%SCRIPT_DIR%skill.zip"
    set "DOC_TO_MD_EXTRACT_DIR=!EXTRACT_DIR!"

    echo [準備] 解壓縮技能檔...
    powershell -ExecutionPolicy Bypass -NoProfile -Command "Expand-Archive -LiteralPath $env:DOC_TO_MD_SKILL_ZIP -DestinationPath $env:DOC_TO_MD_EXTRACT_DIR -Force" >nul
    if errorlevel 1 (
        echo 解壓縮 skill.zip 失敗，請先將整個安裝包解壓縮後再執行 install.bat。
        pause
        exit /b 1
    )
    set "SKILL_SRC=!EXTRACT_DIR!\skill"
)

if not exist "%SKILL_SRC%\scripts\requirements.txt" (
    echo 找不到 %SKILL_SRC%\scripts\requirements.txt
    echo 請確認安裝包內容完整，或重新下載安裝包。
    pause
    exit /b 1
)

:: Step 1: Find a real Python 3.10+ (3.9 is end-of-life and unsupported by current PyMuPDF). Avoid the Microsoft Store WindowsApps alias.
echo [Step 1/3] 檢查 Python 版本...
set "PY_CMD="
set "PY_VER="

rem Newest launcher versions first; the first real 3.10+ interpreter wins.
for %%C in ("py -3.14" "py -3.13" "py -3.12" "py -3.11" "py -3.10" "py -3" "python" "python3") do (
    if not defined PY_CMD call :probe_python %%~C
)

if "%PY_CMD%"=="" (
    echo.
    echo 找不到可用的 Python 3.10 以上版本。
    echo.
    echo 請先安裝 Python：
    echo 1. 前往 https://www.python.org/downloads/
    echo 2. 下載安裝 Python 3.12 或更新版本
    echo 3. Windows 安裝時務必勾選 Add Python to PATH
    echo 4. 安裝完成後，關閉此視窗重新執行 install.bat
    echo.
    start "" https://www.python.org/downloads/
    echo 已在瀏覽器開啟 Python 下載頁。
    pause
    exit /b 1
)

echo    找到 Python %PY_VER%：%PY_CMD%

:: Step 2: Create or repair venv.
echo.
echo [Step 2/3] 建立虛擬環境...

if not exist "%INSTALL_DIR%" md "%INSTALL_DIR%"

if exist "%VENV_PY%" (
    rem Exit code 1 means the venv interpreter is older than 3.10 or broken.
    "%VENV_PY%" -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>nul
    if errorlevel 1 (
        echo    偵測到舊的虛擬環境已失效，重新建立...
        rmdir /S /Q "%INSTALL_DIR%\venv" >nul 2>nul
    ) else (
        echo    虛擬環境已存在，跳過建立
    )
)

if not exist "%VENV_PY%" (
    %PY_CMD% -m venv "%INSTALL_DIR%\venv"
    if errorlevel 1 (
        echo    建立虛擬環境失敗，請截圖回報老師。
        pause
        exit /b 1
    )
    echo    虛擬環境建立在 %INSTALL_DIR%\venv
)

:: Step 3: Install dependencies and copy scripts.
echo.
echo [Step 3/3] 安裝 Python 套件（可能需要 1-2 分鐘）...

"%VENV_PY%" -m pip install --quiet --upgrade pip
"%VENV_PY%" -m pip install --quiet --upgrade -r "%SKILL_SRC%\scripts\requirements.txt"

if errorlevel 1 (
    echo    安裝失敗，請截圖錯誤訊息回報老師。
    pause
    exit /b 1
)
echo    所有套件安裝完成

for %%F in (ocr_to_md.py ocr_review.py requirements-ocr.txt) do (
    copy /Y "%SKILL_SRC%\scripts\%%F" "%INSTALL_DIR%\" >nul
    if errorlevel 1 exit /b 1
)
if "%WITH_OCR%"=="1" (
    "%VENV_PY%" -m pip install --upgrade -r "%INSTALL_DIR%\requirements-ocr.txt"
    if errorlevel 1 exit /b 1
    "%VENV_PY%" "%INSTALL_DIR%\ocr_to_md.py" --doctor --warmup
    if errorlevel 1 exit /b 1
)

copy /Y "%SKILL_SRC%\scripts\doc_to_md.py" "%INSTALL_DIR%\" >nul
if errorlevel 1 (
    echo    複製 doc_to_md.py 失敗。
    echo    來源：%SKILL_SRC%\scripts\doc_to_md.py
    echo    目的：%INSTALL_DIR%\
    pause
    exit /b 1
)
copy /Y "%SKILL_SRC%\scripts\doc_md_router.py" "%INSTALL_DIR%\" >nul
if errorlevel 1 (
    echo    複製 doc_md_router.py 失敗。
    echo    來源：%SKILL_SRC%\scripts\doc_md_router.py
    echo    目的：%INSTALL_DIR%\
    pause
    exit /b 1
)
copy /Y "%SKILL_SRC%\scripts\combined_kb.py" "%INSTALL_DIR%\" >nul
if errorlevel 1 (
    echo    複製 combined_kb.py 失敗。
    pause
    exit /b 1
)
copy /Y "%SKILL_SRC%\scripts\vlm_prep.py" "%INSTALL_DIR%\" >nul
if errorlevel 1 (
    echo    複製 vlm_prep.py 失敗。
    echo    來源：%SKILL_SRC%\scripts\vlm_prep.py
    echo    目的：%INSTALL_DIR%\
    pause
    exit /b 1
)
copy /Y "%SKILL_SRC%\scripts\validate_kb.py" "%INSTALL_DIR%\" >nul
if errorlevel 1 (
    echo    複製 validate_kb.py 失敗。
    pause
    exit /b 1
)
copy /Y "%SKILL_SRC%\scripts\package_kb.py" "%INSTALL_DIR%\" >nul
if errorlevel 1 (
    echo    複製 package_kb.py 失敗。
    echo    來源：%SKILL_SRC%\scripts\package_kb.py
    echo    目的：%INSTALL_DIR%\
    pause
    exit /b 1
)
copy /Y "%SKILL_SRC%\scripts\requirements.txt" "%INSTALL_DIR%\" >nul
if errorlevel 1 (
    echo    複製 requirements.txt 失敗。
    echo    來源：%SKILL_SRC%\scripts\requirements.txt
    echo    目的：%INSTALL_DIR%\
    pause
    exit /b 1
)

if not exist "%INSTALL_DIR%\doc_to_md.py" (
    echo    找不到已安裝的 doc_to_md.py，請截圖回報老師。
    pause
    exit /b 1
)
if not exist "%INSTALL_DIR%\doc_md_router.py" (
    echo    找不到已安裝的 doc_md_router.py，請截圖回報老師。
    pause
    exit /b 1
)

(
echo @echo off
echo "%VENV_PY%" "%INSTALL_DIR%\doc_md_router.py" %%*
) > "%INSTALL_DIR%\doc-to-md.bat"

(
echo @echo off
echo "%VENV_PY%" "%INSTALL_DIR%\doc_to_md.py" %%*
) > "%INSTALL_DIR%\doc-to-md-text.bat"

(
echo @echo off
echo "%VENV_PY%" "%INSTALL_DIR%\vlm_prep.py" %%*
) > "%INSTALL_DIR%\vlm-to-md.bat"

(
echo @echo off
echo "%VENV_PY%" "%INSTALL_DIR%\package_kb.py" %%*
) > "%INSTALL_DIR%\doc-to-md-package.bat"

(
echo @echo off
echo "%VENV_PY%" "%INSTALL_DIR%\validate_kb.py" %%*
) > "%INSTALL_DIR%\doc-to-md-validate.bat"

echo.
echo 驗證安裝...
"%VENV_PY%" -c "import sys; print('Python OK:', sys.version.split()[0])"
if errorlevel 1 (
    echo    Python 執行失敗，請截圖回報老師。
    pause
    exit /b 1
)

"%VENV_PY%" -c "import fitz, ebooklib, bs4, chardet, opencc, lxml; print('套件匯入 OK')"
if errorlevel 1 (
    echo.
    echo    套件匯入失敗。上方會顯示真正錯誤原因，請截圖回報老師。
    echo    常見原因：Python 版本/架構不相容，或 Windows 缺少必要執行環境。
    pause
    exit /b 1
)

"%VENV_PY%" "%INSTALL_DIR%\doc_md_router.py" --help
if errorlevel 1 (
    echo.
    echo    doc_md_router.py 驗證失敗。上方會顯示真正錯誤原因，請截圖回報老師。
    pause
    exit /b 1
)

"%VENV_PY%" "%INSTALL_DIR%\combined_kb.py" --help
if errorlevel 1 (
    echo    combined_kb.py 驗證失敗。
    pause
    exit /b 1
)

"%VENV_PY%" "%INSTALL_DIR%\doc_to_md.py" --help

if errorlevel 1 (
    echo.
    echo    doc_to_md.py 驗證失敗。上方會顯示真正錯誤原因，請截圖回報老師。
    pause
    exit /b 1
)

"%VENV_PY%" "%INSTALL_DIR%\validate_kb.py" --help
if errorlevel 1 (
    echo    validate_kb.py 驗證失敗。
    pause
    exit /b 1
)

"%VENV_PY%" "%INSTALL_DIR%\vlm_prep.py" --help
if errorlevel 1 (
    echo    vlm_prep.py 驗證失敗。
    pause
    exit /b 1
)

"%VENV_PY%" "%INSTALL_DIR%\package_kb.py" --help
if errorlevel 1 (
    echo    package_kb.py 驗證失敗。
    pause
    exit /b 1
)

if defined EXTRACT_DIR rmdir /S /Q "%EXTRACT_DIR%" >nul 2>nul

echo    驗證通過！
echo.
echo ============================================================
echo   安裝完成！
echo ============================================================
echo.
echo 本機 Python 轉換器已安裝完成。
echo 若你是照 LazyPack 文件操作，共用 skill 應已位於：
echo %SKILL_SRC%
echo 請重新開啟 Codex、Claude 與 AntiGravity，讓 skill metadata 重新載入。
echo.
echo 手動使用：
echo "%INSTALL_DIR%\doc-to-md.bat" C:\Users\你的名字\Desktop\mybook.pdf -o C:\Users\你的名字\Desktop\
echo.
pause
exit /b 0

:probe_python
if defined PY_CMD exit /b 0
rem The arguments form one launcher command such as "py -3.12". Skip the Microsoft Store alias in WindowsApps.
for /f "usebackq tokens=1,2 delims=|" %%a in (`%* -c "import sys; v=sys.version_info; p=sys.executable; print(f'{v[0]}.{v[1]}|{p}' if v >= (3, 10) and 'WindowsApps' not in p else '')" 2^>nul`) do (
    set "PY_VER=%%a"
    set "PY_CMD=%*"
)
exit /b 0
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_INSTALL_BAT_63EC789819

# doc-to-md/scripts/install.sh
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/install.sh")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/scripts/install.sh" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_INSTALL_SH_E076E43CB8'
#!/bin/bash
# ╔════════════════════════════════════════════╗
# ║   doc-to-md 一鍵安裝器（Mac / Linux）      ║
# ║   把 PDF/EPUB/TXT 轉成 Markdown 知識庫     ║
# ╚════════════════════════════════════════════╝
#
# 使用方式：打開 Terminal → 拖入此檔案 → 按 Enter

set -e
WITH_OCR=0
case "${1:-}" in
    --with-ocr) WITH_OCR=1 ;;
    "") ;;
    *) echo "用法：bash install.sh [--with-ocr]"; exit 2 ;;
esac
trap 'if [ -n "${EXTRACT_DIR:-}" ]; then rm -rf "$EXTRACT_DIR"; fi' EXIT

INSTALL_DIR="$HOME/.codex/doc-to-md"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SKILL_SRC="$SCRIPT_DIR/skill"
EXTRACT_DIR=""

# This installer supports both the original outer installer folder
# and the LazyPack embedded location: skills/doc-to-md/scripts/install.sh.
if [ ! -f "$SKILL_SRC/scripts/requirements.txt" ]; then
    SKILL_SRC="$(cd "$SCRIPT_DIR/.." && pwd)"
fi

if [ ! -f "$SKILL_SRC/scripts/requirements.txt" ]; then
    if [ ! -f "$SCRIPT_DIR/skill.zip" ]; then
        echo "找不到 requirements.txt 或 skill.zip，請確認安裝包已完整解壓縮，或已先安裝三 Agent 共用 skill。"
        exit 1
    fi
    EXTRACT_DIR="$(mktemp -d "${TMPDIR:-/tmp}/doc-to-md-skill.XXXXXX")"
    echo "📦 解壓縮技能檔..."
    unzip -q "$SCRIPT_DIR/skill.zip" -d "$EXTRACT_DIR"
    SKILL_SRC="$EXTRACT_DIR/skill"
fi

if [ ! -f "$SKILL_SRC/scripts/requirements.txt" ]; then
    echo "找不到 $SKILL_SRC/scripts/requirements.txt"
    echo "請確認安裝包內容完整，或重新下載安裝包。"
    exit 1
fi

echo ""
echo "╔════════════════════════════════════════════╗"
echo "║   doc-to-md 安裝程式                       ║"
echo "╚════════════════════════════════════════════╝"
echo ""

# ── Step 1: 找到可用的 Python 3.10+ ─────────────────────────────────────────
# 優先用 uv 管理的 Python 3.12（與三 Agent 共用 Python 工具包同一個直譯器系列）；
# 3.12 是相容上限而非版本鎖定，沒有 uv 時才依序找系統上較新的 Python。
# macOS 內建的 /usr/bin/python3（3.9）已停止維護，最新版 PyMuPDF 也不再支援，故最低需求為 3.10。

MIN_MINOR=10
echo "🔍 Step 1/3：檢查 Python 版本..."
PY=""
if command -v uv &>/dev/null; then
    uv python install 3.12 --quiet 2>/dev/null || true
    UV_PY="$(uv python find 3.12 2>/dev/null || true)"
    if [ -n "$UV_PY" ] && [ -x "$UV_PY" ]; then
        PY="$UV_PY"
        echo "   ✅ 使用 uv 管理的 Python：$UV_PY"
    fi
fi
if [ -z "$PY" ]; then
    for candidate in python3.14 python3.13 python3.12 python3.11 python3.10 python3; do
        # 沒裝的就換下一個；裝了就問它自己的主、次版本號
        command -v "$candidate" >/dev/null 2>&1 || continue
        ver=$("$candidate" -c 'import sys; v = sys.version_info; print("%d.%d" % (v[0], v[1]))' 2>/dev/null || true)
        major=${ver%%.*}
        minor=${ver#*.}
        if [ "$major" -eq 3 ] 2>/dev/null && [ "$minor" -ge "$MIN_MINOR" ] 2>/dev/null; then
            PY="$candidate"
            echo "   ✅ 找到 $candidate (Python $ver)"
            break
        fi
        echo "   ⏭️  $candidate 版本 $ver 太舊，跳過"
    done
fi

if [ -z "$PY" ]; then
    echo ""
    echo "   ❌ 找不到 Python 3.10 以上版本"
    echo ""
    echo "   建議先安裝 uv（會自動下載合適的 Python）："
    echo "   👉 brew install uv"
    echo "   或前往 https://www.python.org/downloads/ 下載最新版 Python"
    echo "   安裝完成後，關閉 Terminal 重新開啟，再次拖入此檔案執行"
    echo ""
    if [ "$(uname -s)" = "Darwin" ]; then open "https://www.python.org/downloads/" || true; fi
    exit 1
fi

# ── Step 2: 建立安裝目錄和 venv ─────────────────────────────────────────────

echo ""
echo "📦 Step 2/3：建立虛擬環境..."

mkdir -p "$INSTALL_DIR"

if [ -d "$INSTALL_DIR/venv" ]; then
    # 既有 venv 若壞掉或低於最低需求，就重建；否則沿用並在 Step 3 升級套件。
    if "$INSTALL_DIR/venv/bin/python3" -c "import sys; sys.exit(0 if sys.version_info >= (3, $MIN_MINOR) else 1)" 2>/dev/null; then
        echo "   ⏭️  虛擬環境已存在（$("$INSTALL_DIR/venv/bin/python3" -V 2>&1)），沿用"
    else
        echo "   ♻️  既有虛擬環境太舊或無法執行，重建中..."
        rm -rf "$INSTALL_DIR/venv"
        "$PY" -m venv "$INSTALL_DIR/venv"
        echo "   ✅ 虛擬環境重建在 $INSTALL_DIR/venv（$("$INSTALL_DIR/venv/bin/python3" -V 2>&1)）"
    fi
else
    "$PY" -m venv "$INSTALL_DIR/venv"
    echo "   ✅ 虛擬環境建立在 $INSTALL_DIR/venv"
fi

# ── Step 3: 安裝 Python 依賴 + 複製腳本 ─────────────────────────────────────

echo ""
echo "📥 Step 3/3：安裝 Python 套件（可能需要 1-2 分鐘）..."

"$INSTALL_DIR/venv/bin/python3" -m pip install --upgrade pip --quiet 2>/dev/null
"$INSTALL_DIR/venv/bin/python3" -m pip install --upgrade -r "$SKILL_SRC/scripts/requirements.txt" --quiet

if [ $? -eq 0 ]; then
    echo "   ✅ 所有套件安裝完成"
else
    echo "   ❌ 安裝失敗，請截圖錯誤訊息回報老師"
    exit 1
fi

# 複製轉換腳本到安裝目錄
cp "$SKILL_SRC/scripts/doc_to_md.py" "$INSTALL_DIR/"
cp "$SKILL_SRC/scripts/doc_md_router.py" "$INSTALL_DIR/"
cp "$SKILL_SRC/scripts/combined_kb.py" "$INSTALL_DIR/"
cp "$SKILL_SRC/scripts/vlm_prep.py" "$INSTALL_DIR/"
cp "$SKILL_SRC/scripts/validate_kb.py" "$INSTALL_DIR/"
cp "$SKILL_SRC/scripts/package_kb.py" "$INSTALL_DIR/"
cp "$SKILL_SRC/scripts/requirements.txt" "$INSTALL_DIR/"
cp "$SKILL_SRC/scripts/ocr_to_md.py" "$INSTALL_DIR/"
cp "$SKILL_SRC/scripts/ocr_review.py" "$INSTALL_DIR/"
cp "$SKILL_SRC/scripts/requirements-ocr.txt" "$INSTALL_DIR/"
if [ "$WITH_OCR" -eq 1 ]; then
    "$INSTALL_DIR/venv/bin/python3" -m pip install --upgrade -r "$INSTALL_DIR/requirements-ocr.txt"
    "$INSTALL_DIR/venv/bin/python3" "$INSTALL_DIR/ocr_to_md.py" --doctor --warmup
fi

# 建立全域啟動器
cat > "$INSTALL_DIR/doc-to-md" << 'LAUNCHER'
#!/bin/bash
DIR="$HOME/.codex/doc-to-md"
"$DIR/venv/bin/python3" "$DIR/doc_md_router.py" "$@"
LAUNCHER
chmod +x "$INSTALL_DIR/doc-to-md"

cat > "$INSTALL_DIR/doc-to-md-text" << 'LAUNCHER'
#!/bin/bash
DIR="$HOME/.codex/doc-to-md"
"$DIR/venv/bin/python3" "$DIR/doc_to_md.py" "$@"
LAUNCHER
chmod +x "$INSTALL_DIR/doc-to-md-text"

cat > "$INSTALL_DIR/vlm-to-md" << 'LAUNCHER'
#!/bin/bash
DIR="$HOME/.codex/doc-to-md"
"$DIR/venv/bin/python3" "$DIR/vlm_prep.py" "$@"
LAUNCHER
chmod +x "$INSTALL_DIR/vlm-to-md"

cat > "$INSTALL_DIR/doc-to-md-package" << 'LAUNCHER'
#!/bin/bash
DIR="$HOME/.codex/doc-to-md"
"$DIR/venv/bin/python3" "$DIR/package_kb.py" "$@"
LAUNCHER
chmod +x "$INSTALL_DIR/doc-to-md-package"

cat > "$INSTALL_DIR/doc-to-md-validate" << 'LAUNCHER'
#!/bin/bash
DIR="$HOME/.codex/doc-to-md"
"$DIR/venv/bin/python3" "$DIR/validate_kb.py" "$@"
LAUNCHER
chmod +x "$INSTALL_DIR/doc-to-md-validate"

# 加入 PATH
SHELL_RC=""
if [ -f "$HOME/.zshrc" ]; then
    SHELL_RC="$HOME/.zshrc"
elif [ -f "$HOME/.bash_profile" ]; then
    SHELL_RC="$HOME/.bash_profile"
elif [ -f "$HOME/.bashrc" ]; then
    SHELL_RC="$HOME/.bashrc"
fi

if [ -n "$SHELL_RC" ]; then
    if ! grep -q "doc-to-md" "$SHELL_RC" 2>/dev/null; then
        echo "" >> "$SHELL_RC"
        echo '# doc-to-md converter' >> "$SHELL_RC"
        echo 'export PATH="$HOME/.codex/doc-to-md:$PATH"' >> "$SHELL_RC"
    fi
fi

# ── 驗證 ────────────────────────────────────────────────────────────────────

echo ""
echo "🧪 驗證安裝..."
VERIFY_OK=1
for verify_script in doc_md_router.py combined_kb.py doc_to_md.py vlm_prep.py validate_kb.py package_kb.py ocr_to_md.py ocr_review.py; do
    if ! "$INSTALL_DIR/venv/bin/python3" "$INSTALL_DIR/$verify_script" --help >/dev/null 2>&1; then
        echo "   ❌ $verify_script --help 驗證失敗"
        VERIFY_OK=0
    fi
done

if [ "$VERIFY_OK" -eq 1 ]; then
    echo "   ✅ 驗證通過！"
    echo ""
    echo "╔══════════════════════════════════════════════════════════════╗"
    echo "║                      🎉 安裝完成！                          ║"
    echo "╠══════════════════════════════════════════════════════════════╣"
    echo "║                                                            ║"
    echo "║  本機 Python 轉換器已安裝完成。                              ║"
    echo "║  若你是照 LazyPack 文件操作，共用 skill 應已位於：            ║"
    echo "║  $SKILL_SRC"
    echo "║  請重新開啟 Codex、Claude 與 AntiGravity。                   ║"
    echo "║                                                            ║"
    echo "╚══════════════════════════════════════════════════════════════╝"
    echo ""
    echo "  🔧 也可以手動在 Terminal 使用自動路由："
    echo "     $INSTALL_DIR/doc-to-md ~/Desktop/mybook.pdf -o ~/Desktop/"
    echo "     $INSTALL_DIR/doc-to-md ~/Desktop/report.pdf -o ~/Desktop/"
    echo ""
    echo "  ℹ️  重新開啟 Terminal 後也可以直接輸入："
    echo "     doc-to-md ~/Desktop/report.pdf -o ~/Desktop/"
    echo ""
else
    echo "   ❌ 驗證失敗，請截圖回報老師"
    exit 1
fi
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_INSTALL_SH_E076E43CB8
chmod +x "{{SYNC_ROOT}}/skills/doc-to-md/scripts/install.sh"

# doc-to-md/scripts/ocr_review.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/ocr_review.py")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/scripts/ocr_review.py" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_OCR_REVIEW_PY_1CFBE53AA2'
#!/usr/bin/env python3
"""Validate page-preserving OCR edits and record image-based review decisions."""
from __future__ import annotations

# Standard library only: the review gate must run without the OCR extras.
import argparse
import hashlib
import json
import re
from pathlib import Path

PAGE = re.compile(r"^<!-- doc-md-page: (\d+) -->$", re.M)
MANIFEST = re.compile(r"^ocr_manifest: (.+)$", re.M)
DIGEST = re.compile(r"^ocr_manifest_sha256: ([a-f0-9]{64})$", re.M)
UNRESOLVED = ("<!-- 待確認", "<!-- 待校對", "⬜ 未檢視", "AI 助手將在此填入", "<!-- TODO")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def local_file(root: Path, rel: str) -> Path:
    """All manifest paths must stay inside this portable output directory."""
    if not isinstance(rel, str) or not rel or "\\" in rel or ":" in rel:
        raise ValueError(f"無效的相對路徑：{rel!r}")
    candidate = (root / rel).resolve()
    if Path(rel).is_absolute() or candidate == root.resolve():
        raise ValueError(f"不允許此路徑：{rel}")
    try:
        candidate.relative_to(root.resolve())
    except ValueError as exc:
        raise ValueError(f"路徑越界：{rel}") from exc
    if not candidate.is_file():
        raise ValueError(f"缺少檔案：{rel}")
    return candidate


def blocks(text: str) -> list[dict]:
    """Do not strip lines: Markdown-like source text is still protected text."""
    matches = list(PAGE.finditer(text))
    if not matches:
        raise ValueError("缺少來源頁標記")
    result = []
    for i, match in enumerate(matches):
        n = int(match.group(1))
        chunk = text[match.end():matches[i + 1].start() if i + 1 < len(matches) else len(text)]
        values = {}
        for kind in ("body", "notes"):
            start, end = f"<!-- doc-md-{kind}: {n} -->\n", f"<!-- /doc-md-{kind}: {n} -->"
            if chunk.count(start) != 1 or chunk.count(end) != 1:
                raise ValueError(f"第 {n} 頁的 {kind} 邊界缺失或重複")
            a = chunk.index(start) + len(start)
            b = chunk.index(end)
            if b < a:
                raise ValueError(f"第 {n} 頁的 {kind} 順序錯誤")
            values[kind] = chunk[a:b]
        # Only the generated heading may be outside the two editable ranges.
        remainder = chunk
        for kind in ("body", "notes"):
            remainder = re.sub(
                rf"<!-- doc-md-{kind}: {n} -->\n.*?<!-- /doc-md-{kind}: {n} -->",
                "", remainder, flags=re.S,
            )
        if remainder.strip() != f"## 來源第 {n} 頁":
            raise ValueError(f"第 {n} 頁有區塊外文字或被修改的頁標題")
        result.append({"page": n, **values})
    if len({p["page"] for p in result}) != len(result):
        raise ValueError("來源頁碼重複")
    return result


def load_bundle(md: Path) -> tuple[dict, list[dict], dict, list[tuple[str, Path]]]:
    text = md.read_text(encoding="utf-8")
    m, digest = MANIFEST.findall(text), DIGEST.findall(text)
    if len(m) != 1 or len(digest) != 1:
        raise ValueError("OCR manifest 指標缺失或重複")
    manifest_path = local_file(md.parent, m[0])
    if sha(manifest_path.read_bytes()) != digest[0]:
        raise ValueError("OCR manifest 雜湊不符；不可改寫原始紀錄")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("schema") != "doc-md-ocr/1" or manifest.get("markdown") != md.name:
        raise ValueError("OCR manifest 格式或目標檔名不符")
    pages = blocks(text)
    expected = manifest["page_results"]
    if not expected or [p["page"] for p in pages] != [p["page"] for p in expected]:
        raise ValueError("來源頁碼、順序或頁數不符")
    original_path = local_file(md.parent, manifest["original"])
    if sha(original_path.read_bytes()) != manifest["original_sha256"]:
        raise ValueError("原始辨識副本被改動")
    original = blocks(original_path.read_text(encoding="utf-8"))
    if [p["page"] for p in original] != [p["page"] for p in pages]:
        raise ValueError("原始辨識副本的頁碼不符")
    artifacts = [(m[0], manifest_path), (manifest["original"], original_path)]
    state_path = local_file(md.parent, manifest["review_state"])
    state = json.loads(state_path.read_text(encoding="utf-8"))
    if not isinstance(state, dict) or not isinstance(state.get("pages"), dict) or not isinstance(state.get("unlocked", {}), dict):
        raise ValueError("校對紀錄格式錯誤")
    for current, before, record in zip(pages, original, expected):
        n = current["page"]
        if sha(before["body"].encode()) != record["body_sha256"]:
            raise ValueError(f"第 {n} 頁原始正文雜湊不符")
        reopening = state.get("unlocked", {}).get(str(n), {})
        unlocked = reopening.get("image_viewed") is True and bool(reopening.get("note", "").strip())
        if record["locked"] and not unlocked and current["body"] != before["body"]:
            raise ValueError(f"第 {n} 頁受保護正文被改動")
        image = local_file(md.parent, record["image"])
        if sha(image.read_bytes()) != record["image_sha256"]:
            raise ValueError(f"第 {n} 頁來源影像被改動")
        if f"]({record['image']})" not in current["notes"]:
            raise ValueError(f"第 {n} 頁來源影像連結被移除")
        artifacts.append((record["image"], image))
    artifacts.append((manifest["review_state"], state_path))
    return manifest, pages, state, artifacts


def inspect_ocr(md: Path, allow_incomplete: bool = False) -> tuple[list[str], list[tuple[str, Path]]]:
    try:
        manifest, pages, state, artifacts = load_bundle(md)
        issues = []
        if manifest.get("error"):
            # Checked even for drafts, like a failed page: there is nothing to review.
            issues.append(f"整份轉換失敗：{manifest['error']}；不可交付")
        for page, record in zip(pages, manifest["page_results"]):
            n = page["page"]
            if record.get("error"):
                issues.append(f"第 {n} 頁轉換失敗：必須重跑成功，不可交付")
            reviewed = state["pages"].get(str(n), {})
            if not allow_incomplete:
                if any(token in page["body"] + page["notes"] for token in UNRESOLVED):
                    issues.append(f"第 {n} 頁仍有待處理標記")
                if not reviewed.get("note") or reviewed.get("body_sha256") != sha(page["body"].encode()) or reviewed.get("notes_sha256") != sha(page["notes"].encode()):
                    issues.append(f"第 {n} 頁未確認，或確認後又有變更")
                if (not record["locked"] or str(n) in state.get("unlocked", {})) and reviewed.get("image_viewed") is not True:
                    issues.append(f"第 {n} 頁缺少看圖校對確認")
        if not allow_incomplete and state.get("complete") is not True:
            issues.append("OCR 第二階段尚未完成")
        return issues, artifacts
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError) as exc:
        return [f"OCR 完整性驗證失敗：{exc}"], []


def save_state(md: Path, manifest: dict, state: dict) -> None:
    path = local_file(md.parent, manifest["review_state"])
    # State is intentionally separate from the immutable manifest and baseline.
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def main() -> int:
    ap = argparse.ArgumentParser(description="OCR 原文保護、逐頁校對紀錄與完成度驗證")
    ap.add_argument("action", choices=["check", "reopen", "approve", "finish"])
    ap.add_argument("md", type=Path)
    ap.add_argument("--page", type=int)
    ap.add_argument("--image-viewed", action="store_true", help="僅在確實開啟該頁來源影像後使用")
    ap.add_argument("--note", help="本頁校對或摘要檢查結果")
    ap.add_argument("--allow-incomplete", action="store_true")
    a = ap.parse_args()
    try:
        if a.action == "check":
            issues, _ = inspect_ocr(a.md, a.allow_incomplete)
        else:
            manifest, pages, state, _ = load_bundle(a.md)
            if manifest.get("error") and a.action != "finish":
                raise ValueError(f"整份轉換失敗，不能確認：{manifest['error']}")
            if a.action in ("approve", "reopen"):
                if not a.note or not a.note.strip() or a.page not in [p["page"] for p in pages]:
                    raise ValueError("approve 需要有效的 --page 與非空白 --note")
                i = [p["page"] for p in pages].index(a.page)
                page, record = pages[i], manifest["page_results"][i]
                if record.get("error"):
                    raise ValueError("失敗頁不能確認；請重跑轉換")
                if (a.action == "reopen" or not record["locked"] or str(a.page) in state.get("unlocked", {})) and not a.image_viewed:
                    raise ValueError("可疑頁須先看圖，再明確加 --image-viewed")
                if a.action == "reopen":
                    state.setdefault("unlocked", {})[str(a.page)] = {"note": a.note.strip(), "image_viewed": True}
                    state["pages"].pop(str(a.page), None)
                    state["complete"] = False
                    save_state(a.md, manifest, state)
                    print(f"[OK] OCR reopen page={a.page}")
                    return 0
                if any(t in page["notes"] + page["body"] for t in UNRESOLVED):
                    raise ValueError("本頁仍有待處理標記")
                if "**摘要**" not in page["notes"] or "**關鍵字**" not in page["notes"]:
                    raise ValueError("本頁註記須含摘要與關鍵字")
                state["complete"] = False
                state["pages"][str(a.page)] = {
                    "note": a.note.strip(), "image_viewed": a.image_viewed,
                    "body_sha256": sha(page["body"].encode()),
                    "notes_sha256": sha(page["notes"].encode()),
                }
                save_state(a.md, manifest, state)
                issues = []
            else:
                # Never leave a complete flag behind when validation fails.
                state["complete"] = True
                save_state(a.md, manifest, state)
                issues, _ = inspect_ocr(a.md)
                if issues:
                    state["complete"] = False
                    save_state(a.md, manifest, state)
        if issues:
            for issue in issues:
                print(f"[ERROR] {issue}")
            return 2
        print(f"[OK] OCR {a.action}")
        return 0
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError) as exc:
        print(f"[ERROR] {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_OCR_REVIEW_PY_1CFBE53AA2

# doc-to-md/scripts/ocr_to_md.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/ocr_to_md.py")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/scripts/ocr_to_md.py" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_OCR_TO_MD_PY_5B7A62380E'
#!/usr/bin/env python3
"""Local CPU OCR for scanned/mixed PDFs, with a portable review audit trail."""
from __future__ import annotations

# Pillow, rapidocr and onnxruntime are imported lazily so --doctor runs without them.
import argparse
import datetime
import json
import math
import os
import re
import sys
import unicodedata
import uuid
from importlib.metadata import version
from pathlib import Path
from time import monotonic

import pymupdf as fitz

from ocr_review import sha

for stream in (sys.stdout, sys.stderr):
    try:
        stream.reconfigure(errors="replace", encoding="utf-8")
    except (AttributeError, ValueError):
        pass

TEXT_THRESHOLD = 80
MAX_SIDE_RANGE = (600, 5000)
ORT = "EngineConfig.onnxruntime."  # RapidOCR parameter prefix
JUNK_SHARE = 0.2          # replacement/private-use share that makes a text layer noise
MIN_PICTURE_SHARE = 0.02  # smaller pictures are logos and icons, not text to read
READ_ALREADY = 40         # text-layer characters inside a picture meaning it was transcribed


def model_dir() -> Path:
    root = Path(os.environ.get("AGENT_DATA_HOME", Path.home() / ".local/share/agent-tools"))
    return root / "doc-to-md" / "ocr-models"


def model_table() -> dict[str, set[str]]:
    """File name -> SHA-256 values that the installed RapidOCR publishes for it.

    The table ships with whichever RapidOCR the installer fetched, so the check
    follows upgrades instead of pinning one model release here.
    """
    try:
        import rapidocr
        import yaml
        listing = Path(rapidocr.__file__).with_name("default_models.yaml")
        data = yaml.safe_load(listing.read_text(encoding="utf-8"))
    except Exception:
        return {}
    table: dict[str, set[str]] = {}
    pending = [data]
    while pending:
        node = pending.pop()
        if isinstance(node, dict):
            url, digest = node.get("model_dir"), node.get("SHA256")
            if isinstance(url, str) and isinstance(digest, str):
                table.setdefault(url.rsplit("/", 1)[-1], set()).add(digest.lower())
            pending.extend(node.values())
        elif isinstance(node, list):
            pending.extend(node)
    return table


def verify_models(root: Path) -> list[dict]:
    """Hash every cached model RapidOCR knows; refuse one that differs.

    RapidOCR re-downloads a cached file whose hash is wrong but never hashes the
    new download, so the check runs after the engine has loaded. Files the
    table does not name are leftovers it would not load and are skipped.
    """
    table = model_table()
    checked = []
    for path in sorted(Path(root).glob("*.onnx")):
        expected = table.get(path.name)
        if not expected:
            continue
        actual = sha(path.read_bytes())
        if actual not in expected:
            raise RuntimeError(f"OCR 模型 {path.name} 的 SHA-256 和 RapidOCR 公布的不同；"
                               f"刪除 {path} 後重跑 --doctor --warmup 重新下載")
        checked.append({"file": path.name, "sha256": actual})
    return checked


def engine_available() -> tuple[bool, str]:
    """Report whether the optional OCR packages import, and why not."""
    for package in ("rapidocr", "onnxruntime"):
        try:
            __import__(package)
        except Exception as exc:
            return False, f"{type(exc).__name__}: {exc}"
    return True, ""


def ocr_ready(image):
    """Hand RapidOCR plain 8-bit RGB or grayscale pixels on white paper.

    rapidocr 3.10.0 reads a palette ("P") image as its index numbers and a CMYK
    image as ink values, and then finds no text; an empty result makes
    ``suspicious`` mark the page "需看圖" instead of returning its words.
    Upstream fixed this after 3.10.0, so keep converting regardless of the
    installed version.

    - "RGB" and "L" without a ``transparency`` key are returned unchanged.
    - "P", "RGBA", "LA", "PA" and any image carrying ``transparency`` (including
      "L"/"RGB" with a tRNS colour) are composited onto white, then made RGB.
    - 16-bit and 32-bit grey ("I;16*", "I", "F") are stretched from their own
      min..max to 0..255 and returned as "L"; a plain ``convert`` would clip
      everything above 255 and give an almost white page. A flat image becomes
      white.
    - Everything else (e.g. CMYK, YCbCr) goes through Pillow's RGB conversion.
    """
    from PIL import Image
    if isinstance(image, (str, Path)):
        with Image.open(image) as opened:
            opened.load()
            image = opened.copy()
    if not isinstance(image, Image.Image):
        return image
    if image.mode in ("RGB", "L") and "transparency" not in image.info:
        return image
    if image.mode.startswith("I;16") or image.mode in ("I", "F"):
        wide = image.convert("F") if image.mode == "F" else image.convert("I").convert("F")
        low, high = wide.getextrema()
        if high <= low:
            return Image.new("L", image.size, 255)
        scale = 255.0 / (high - low)
        return wide.point(lambda v: (v - low) * scale).convert("L")
    if image.mode == "P":
        image = image.convert("RGBA")
    if image.mode in ("RGBA", "LA", "PA") or "transparency" in image.info:
        rgba = image.convert("RGBA")
        paper = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        return Image.alpha_composite(paper, rgba).convert("RGB")
    return image.convert("RGB")


class Engine:
    def __init__(self) -> None:
        from rapidocr import RapidOCR
        root = model_dir()
        root.mkdir(parents=True, exist_ok=True)
        self.engine = RapidOCR(params={
            "Global.model_root_dir": str(root), "Global.log_level": "error",
            # RapidOCR shrinks anything over 2000 px by default, which would
            # undo --max-side and make the 0.8x second pass nearly the same size.
            "Global.max_side_len": MAX_SIDE_RANGE[1],
            # Two threads each keep a laptop usable while a long scan runs.
            f"{ORT}intra_op_num_threads": 2, f"{ORT}inter_op_num_threads": 2,
        })
        self.models = verify_models(root)

    def recognize(self, image) -> list[dict]:
        # Pillow input avoids color-order ambiguity and never uploads the image.
        result = self.engine(ocr_ready(image))
        if result.boxes is None or result.txts is None:
            return []
        return [
            {"text": str(text), "score": float(score),
             "box": [[float(x), float(y)] for x, y in box]}
            for box, text, score in zip(result.boxes, result.txts, result.scores)
        ]


def render(page, max_side: int):
    """Rasterise the page so its longer side is ``max_side`` pixels."""
    from PIL import Image
    longest = max(page.rect.width, page.rect.height)
    zoom = max_side / longest
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), colorspace=fitz.csRGB, alpha=False)
    size = (pix.width, pix.height)
    return Image.frombytes("RGB", size, pix.samples)


def layer_usable(text: str) -> bool:
    """False when the text layer is mostly U+FFFD, private-use or control characters.

    Broken font encodings extract that way, and such a layer is noise rather than
    the author's words. A layer of valid but wrong characters looks normal and
    cannot be caught here; visual review of the page image is the safeguard.
    """
    marks = [c for c in text if not c.isspace()]
    if not marks:
        return True
    junk = sum(c == "�" or unicodedata.category(c) in ("Co", "Cc") for c in marks)
    return junk / len(marks) < JUNK_SHARE


def page_bounds(page):
    """Text and image positions are reported on the unrotated page."""
    return page.rect * page.derotation_matrix


def text_lines(page, visible_only: bool = False) -> list[tuple[str, "fitz.Rect"]]:
    """Text-layer lines with their boxes; ``visible_only`` drops invisible (OCR-layer) spans."""
    found = []
    layout = page.get_text("dict")
    for block in layout["blocks"]:
        for line in block.get("lines") or ():
            spans = [s for s in line.get("spans", [])
                     if not visible_only or s.get("alpha", 255) > 0]
            text = "".join(s["text"] for s in spans)
            if not text.strip():
                continue
            box = fitz.Rect(spans[0]["bbox"])
            for span in spans[1:]:
                box |= fitz.Rect(span["bbox"])
            found.append((text, box))
    return found


def page_has_scan(page) -> bool:
    """A small header is not a usable text layer over a full-page scan."""
    text = page.get_text("text").strip()
    if not layer_usable(text):
        return True
    bounds = page_bounds(page)
    area = bounds.get_area()
    for image in page.get_image_info():
        box = fitz.Rect(image["bbox"]) & bounds
        if box.get_area() >= area * 0.5:
            # A complete hidden OCR layer should still go through text extraction.
            return len(text) < TEXT_THRESHOLD
    return not text


def uncovered_pictures(page) -> list:
    """Pictures on a text page whose words the text layer does not already hold."""
    bounds = page_bounds(page)
    area = bounds.get_area()
    lines = text_lines(page)
    found = []
    for info in page.get_image_info():
        box = fitz.Rect(info["bbox"]) & bounds
        if box.is_empty or box.get_area() < area * MIN_PICTURE_SHARE:
            continue
        # The same picture placed twice (e.g. a mask and its image) is read once.
        if any((box & seen).get_area() > 0.9 * min(box.get_area(), seen.get_area()) for seen in found):
            continue
        inside = sum(len(t.strip()) for t, r in lines if box.contains((r.tl + r.br) / 2))
        if inside < READ_ALREADY:
            found.append(box)
    return found


def pixel_box(page, rect, scale: float) -> tuple[int, int, int, int]:
    """Map a text/image position to pixels of the rendered (rotated) page image."""
    shown = fitz.Rect(rect) * page.rotation_matrix
    return (math.floor(shown.x0 * scale), math.floor(shown.y0 * scale),
            math.ceil(shown.x1 * scale), math.ceil(shown.y1 * scale))


def blank_out(image, page, rects, scale: float):
    """Paint text-layer lines white so OCR never re-reads (and mis-reads) exact text."""
    from PIL import ImageDraw
    masked = image.copy()
    draw = ImageDraw.Draw(masked)
    for rect in rects:
        x0, y0, x1, y1 = pixel_box(page, rect, scale)
        draw.rectangle((x0 - 2, y0 - 2, x1 + 2, y1 + 2), fill="white")
    return masked


def read_twice(engine, image, two_pass: bool):
    first = engine.recognize(image)
    second = None
    if two_pass:
        from PIL import Image
        small = image.resize((max(1, round(image.width * 0.8)), max(1, round(image.height * 0.8))),
                             Image.Resampling.LANCZOS)
        second = engine.recognize(small)
    return first, second


def read_pictures(engine, masked, page, boxes, scale: float, two_pass: bool):
    """OCR each uncovered picture; line boxes are returned in page-image pixels."""
    lines, flagged, texts, empty = [], [], [], 0
    for box in boxes:
        x0, y0, x1, y1 = pixel_box(page, box, scale)
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(masked.width, x1), min(masked.height, y1)
        if x1 - x0 < 8 or y1 - y0 < 8:
            continue
        crop = masked.crop((x0, y0, x1, y1))
        first, second = read_twice(engine, crop, two_pass)
        _, marks, _ = suspicious(first, second, crop.width, crop.height)
        flagged.extend(dict(m, line=m["line"] + len(lines)) for m in marks)
        lines.extend(dict(line, box=[[x + x0, y + y0] for x, y in line["box"]]) for line in first)
        if first:
            texts.append("\n".join(line["text"] for line in first))
        else:
            empty += 1
    return lines, flagged, texts, empty


def interleave(ocr_lines: list[dict], kept: list, page, scale: float) -> list[str]:
    """Slot kept text-layer lines among OCR lines by height; OCR order is untouched."""
    waiting = sorted(((sum(pixel_box(page, rect, scale)[1::2]) / 2, text) for text, rect in kept),
                     key=lambda item: item[0])
    ordered = []
    for line in ocr_lines:
        middle = sum(p[1] for p in line["box"]) / len(line["box"])
        while waiting and waiting[0][0] < middle:
            ordered.append(waiting.pop(0)[1])
        ordered.append(line["text"])
    ordered.extend(text for _, text in waiting)
    return ordered


def page_notes(record: dict) -> list[str]:
    signals, notes = record["signals"], []
    if signals.get("unusable_text_layer"):
        notes.append("文字層是亂碼，已改用 OCR")
    if signals.get("native_lines"):
        notes.append(f"保留 {signals['native_lines']} 行原生文字，不經 OCR")
    if record["method"] == "mixed":
        notes.append(f"另辨識 {signals['image_regions']} 個圖片區，圖中文字接在原生文字後面，位置要看圖調整")
    if signals.get("regions_without_text"):
        notes.append(f"{signals['regions_without_text']} 個圖片區沒有辨識出文字")
    if signals.get("no_text_found"):
        notes.append("沒有辨識出任何文字，可能是照片、手寫或字太淡，要看圖")
    return notes


def scan_pages(path: Path) -> list[int]:
    with fitz.open(path) as doc:
        return [i + 1 for i, page in enumerate(doc) if page_has_scan(page)]


def choose_pages(spec: str | None, count: int) -> list[int]:
    if not spec:
        return list(range(1, count + 1))
    selected = set()
    for part in spec.split(","):
        if not re.fullmatch(r"\d+(?:-\d+)?", part.strip()):
            raise ValueError("頁碼格式須為 1-5,8")
        values = [int(x) for x in part.strip().split("-")]
        a, b = values[0], values[-1]
        if a < 1 or b < a or b > count:
            raise ValueError("頁碼超出範圍或範圍反向")
        selected.update(range(a, b + 1))
    if not selected:
        raise ValueError("沒有選到頁面")
    return sorted(selected)


def suspicious(first: list[dict], second: list[dict] | None, width: int, height: int) -> tuple[str, list[dict], dict]:
    """Use confidence, scale disagreement and layout as review hints, not accuracy."""
    flagged = []
    for i, line in enumerate(first):
        reasons = []
        if line["score"] < 0.97:
            reasons.append("low-confidence")
        if second is not None:
            ax = sum(p[0] for p in line["box"]) / 4 / width
            ay = sum(p[1] for p in line["box"]) / 4 / height
            nearby = [b for b in second if
                      abs(sum(p[0] for p in b["box"]) / 4 / (width * 0.8) - ax) < 0.08 and
                      abs(sum(p[1] for p in b["box"]) / 4 / (height * 0.8) - ay) < 0.025]
            # Punctuation remains significant; a missing symbol may change a number.
            if not any(re.sub(r"\s", "", b["text"]) == re.sub(r"\s", "", line["text"]) for b in nearby):
                reasons.append("scale-disagreement")
        if reasons:
            flagged.append({"line": i + 1, "text": line["text"], "reasons": reasons})
    short = sum(len(x["text"].strip()) <= 8 for x in first) / max(1, len(first))
    # Any material amount of low confidence or a compact grid merits whole-page review.
    ratio = len(flagged) / max(1, len(first))
    grid = len(first) >= 6 and short > 0.45
    # Parallel boxes may be columns or table cells. Keep their order auditable
    # and ask for visual reconstruction instead of guessing column semantics.
    column_pairs = 0
    for i, left in enumerate(first):
        lx = [p[0] for p in left["box"]]
        ly = [p[1] for p in left["box"]]
        for right in first[i + 1:]:
            rx = [p[0] for p in right["box"]]
            ry = [p[1] for p in right["box"]]
            vertical = max(0, min(max(ly), max(ry)) - max(min(ly), min(ry)))
            separated = min(max(lx), max(rx)) + width * 0.02 < max(min(lx), min(rx))
            if separated and vertical > min(max(ly) - min(ly), max(ry) - min(ry)) * 0.5:
                column_pairs += 1
    columns = column_pairs >= 2
    status = "需看圖" if not first or ratio >= 0.25 or grid or columns else "請檢查" if flagged else "未見疑點"
    return status, flagged, {"flagged_ratio": round(ratio, 3), "grid_hint": grid,
                            "columns_hint": columns, "two_pass": second is not None}


REVIEW_LOAD_LIMIT = 0.30  # share of 需看圖 pages that is worth a remark


def review_load_advice(records: list[dict]) -> str:
    """Explain a high share of 需看圖 pages: a poor scan, or pages that are mostly visuals.

    Rescanning only helps the first kind; tables, columns and illustrations
    need visual review however clean the scan is.
    """
    look = [r for r in records if r["status"] == "需看圖"]
    if not records or len(look) / len(records) <= REVIEW_LOAD_LIMIT:
        return ""
    unclear = [r for r in look if r["method"] == "ocr"
               and r["signals"].get("flagged_ratio", 0) >= 0.25
               and not r["signals"].get("grid_hint") and not r["signals"].get("columns_hint")]
    share = len(look) / len(records)
    if len(unclear) * 2 >= len(look):
        return (f"有 {share:.0%} 的頁面要看圖，多半是辨識信心低或兩次辨識不一致，"
                "通常代表掃描太模糊、歪斜或有陰影；用掃描器 300 DPI 重掃會省下很多校對時間。")
    return (f"有 {share:.0%} 的頁面要看圖，多半是表格、分欄或插圖頁，不是掃描品質問題；"
            "圖文書、簡報與報表常見這種比例，照常逐頁看圖即可。")


def convert(pdf: Path, out: Path, *, output_mode: str = "separate", pages: str | None = None,
            max_side: int = 2400, two_pass: bool = True, convert_chinese: bool = True,
            engine=None) -> tuple[Path, Path, bool]:
    if not MAX_SIDE_RANGE[0] <= max_side <= MAX_SIDE_RANGE[1]:
        raise ValueError(f"--max-side 須介於 {MAX_SIDE_RANGE[0]} 與 {MAX_SIDE_RANGE[1]}")
    started = monotonic()
    with fitz.open(pdf) as doc:
        selected = choose_pages(pages, len(doc))
        needs_ocr = any(page_has_scan(doc[n - 1]) or uncovered_pictures(doc[n - 1]) for n in selected)
        if needs_ocr and engine is None:
            engine = Engine()
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        stem = re.sub(r"[^\w\-]+", "_", pdf.stem, flags=re.UNICODE).strip("_") or "document"
        # mkdir with a random suffix prevents every rerun from overwriting human edits.
        run_dir = out / f"{stem}_ocr_{stamp}_{uuid.uuid4().hex[:8]}"
        run_dir.mkdir(parents=True, exist_ok=False)
        (run_dir / "assets/ocr").mkdir(parents=True)
        (run_dir / "review").mkdir()
        converter = None
        if convert_chinese:
            from opencc import OpenCC
            # Character conversion only: vocabulary rewriting can alter the author.
            converter = OpenCC("s2t")
        records = []
        page_blocks = []
        for n in selected:
            page = doc[n - 1]
            error = ""
            raw_lines, flags, signals = [], [], {}
            kept = []
            method = "text"
            raw = ""
            image_path = run_dir / f"assets/ocr/page_{n:04d}.jpg"
            try:
                image = render(page, max_side)
                image.save(image_path, quality=90)
                scale = image.width / page.rect.width
                native_text = page.get_text("text").strip()
                # A tiny page number or decimal is still content. Never use an
                # area ratio/downsampled preview to classify a page as empty.
                no_marks = image.convert("L").getextrema()[0] == 255
                if not native_text and no_marks:
                    status, method = "空白頁", "blank"
                elif not page_has_scan(page):
                    status, method, raw = "文字層", "text", native_text
                    pictures = uncovered_pictures(page)
                    if pictures:
                        # Text-layer words stay exact; only the pictures go to OCR.
                        method = "mixed"
                        masked = blank_out(image, page, [r for _, r in text_lines(page)], scale)
                        raw_lines, flags, texts, empty = read_pictures(engine, masked, page, pictures, scale, two_pass)
                        if texts:
                            raw = "\n\n".join([native_text, *texts])
                        signals = {"image_regions": len(pictures), "regions_without_text": empty,
                                   "two_pass": two_pass}
                    # Text pages with illustrations still need native visual interpretation.
                    if page.get_images() or len(page.get_drawings()) >= 25 or len(page.find_tables().tables):
                        status = "需看圖"
                else:
                    method = "ocr"
                    usable = layer_usable(native_text)
                    # Visible digital text on a scan (stamp, header, page number) is exact:
                    # keep it and hide it from OCR, which would read I/l/1 or O/0 at random.
                    # Invisible spans are an older OCR guess and are re-read instead.
                    kept = text_lines(page, visible_only=True) if usable else []
                    target = blank_out(image, page, [r for _, r in kept], scale) if kept else image
                    raw_lines, second = read_twice(engine, target, two_pass)
                    status, flags, signals = suspicious(raw_lines, second, target.width, target.height)
                    raw = "\n".join(interleave(raw_lines, kept, page, scale))
                    if kept:
                        signals["native_lines"] = len(kept)
                    if not usable:
                        signals["unusable_text_layer"] = True
                    if not raw.strip():
                        signals["no_text_found"] = True
                    # Preserve a potentially missed illustration rather than declaring it text-only.
                    if len(page.find_tables().tables) or len(page.get_drawings()) >= 25:
                        status = "需看圖"
                body = converter.convert(raw) if converter else raw
                body = body.rstrip("\n") + ("\n" if body else "")
            except Exception as exc:
                error = f"{type(exc).__name__}: {exc}"
                status, body = "失敗", ""
            notes = f"![來源第 {n} 頁](assets/ocr/page_{n:04d}.jpg)\n\n<!-- 待校對：填寫本頁摘要、關鍵字，必要時看圖修正正文。 -->\n"
            block = (f"<!-- doc-md-page: {n} -->\n## 來源第 {n} 頁\n\n"
                     f"<!-- doc-md-body: {n} -->\n{body}<!-- /doc-md-body: {n} -->\n\n"
                     f"<!-- doc-md-notes: {n} -->\n{notes}<!-- /doc-md-notes: {n} -->\n")
            page_blocks.append(block)
            record = {
                "page": n, "method": method, "status": status,
                "locked": status in ("未見疑點", "文字層", "空白頁"),
                "raw_text": raw, "raw_lines": raw_lines, "flagged_lines": flags,
                "signals": signals, "error": error, "body_sha256": sha(body.encode()),
                "image": image_path.relative_to(run_dir).as_posix(),
                "image_sha256": sha(image_path.read_bytes()) if image_path.is_file() else "",
            }
            if kept:
                record["native_lines"] = [text for text, _ in kept]
            records.append(record)
            print(f"[OCR] page={n} method={method} status={status}", flush=True)
        # Nothing to proofread is not a draft: photos, handwriting or blank pages
        # belong to the visual route, so the run fails instead of handing over an empty file.
        run_error = "" if any(r["raw_text"].strip() for r in records) else (
            "選取頁都沒有抽到文字（可能是照片、手寫、太淡或空白頁）；不適合當 OCR 草稿，"
            "請改走看圖流程（doc-to-md 加 --ocr off）")
        models = getattr(engine, "models", None)
        used = needs_ocr and engine is not None
        title = json.dumps(pdf.stem, ensure_ascii=False)
        suffix = "完整知識庫" if output_mode == "combined" else "知識庫"
        md = run_dir / f"{stem}_{suffix}.md"
        manifest_path = run_dir / f"{stem}_manifest.json"
        original = f"---\ntitle: {title}\n---\n\n" + "\n".join(page_blocks)
        (run_dir / "review/original.md").write_text(original, encoding="utf-8", newline="\n")
        (run_dir / "review/review.json").write_text('{"complete": false, "pages": {}}\n', encoding="utf-8")
        manifest = {
            "schema": "doc-md-ocr/1", "source": pdf.name, "source_sha256": sha(pdf.read_bytes()),
            "markdown": md.name, "pages": len(doc), "converted": selected,
            "output_mode": output_mode, "layout": "page-adjacent", "engine": "RapidOCR/ONNX Runtime CPU",
            "engine_version": version("rapidocr") if used else "not-used",
            "onnxruntime_version": version("onnxruntime") if used else "not-used",
            "engine_models": models or [], "error": run_error,
            "converted_to_tc": convert_chinese, "original": "review/original.md",
            "original_sha256": sha((run_dir / "review/original.md").read_bytes()),
            "review_state": "review/review.json", "page_results": records,
            "seconds": round(monotonic() - started, 3),
        }
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        frontmatter = (f"---\ntitle: {title}\nocr_pipeline: true\nocr_manifest: {manifest_path.name}\n"
                       f"ocr_manifest_sha256: {sha(manifest_path.read_bytes())}\nlayout: page-adjacent\n---\n\n")
        md.write_text(frontmatter + "\n".join(page_blocks), encoding="utf-8", newline="\n")
        report = ["OCR 草稿與校對紀錄", f"來源：{pdf.name}", f"選取頁碼：{selected}",
                  "未見疑點不保證辨識正確；看不清的文字不可猜測。"]
        for r in records:
            extra = page_notes(r) + ([r["error"]] if r["error"] else [])
            report.append(f"第 {r['page']} 頁：{r['method']}／{r['status']}" + "".join(f"／{x}" for x in extra))
        if models is not None:
            report.append(f"OCR 模型 SHA-256：已和 RapidOCR 公布值核對 {len(models)} 個檔案" if models
                          else "OCR 模型 SHA-256：沒有核對到（讀不到 RapidOCR 的模型雜湊表）")
        advice = "" if run_error else review_load_advice(records)
        if advice:
            print(f"[OCR] {advice}", flush=True)
            report.append(advice)
        if run_error:
            print(f"[ERROR] {run_error}", file=sys.stderr, flush=True)
            report.append(f"整份失敗：{run_error}")
        (run_dir / "報告.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    return md, manifest_path, not any(r["error"] for r in records) and not run_error


def doctor(warmup: bool = False) -> int:
    ok, reason = engine_available()
    print(f"OCR_DEPENDENCIES={'ok' if ok else 'missing'}")
    print(f"MODEL_CACHE={model_dir()}")
    if reason:
        print(reason)
    if ok:
        try:
            checked = verify_models(model_dir())
        except RuntimeError as exc:
            print("MODEL_SHA256=mismatch")
            print(exc)
            return 2
        # Nothing checked before the first warm-up download, or if the table is unreadable.
        print(f"MODEL_SHA256={'ok' if checked else 'not-checked'} files={len(checked)}")
    if ok and warmup:
        from PIL import Image, ImageDraw
        image = Image.new("RGB", (600, 120), "white")
        ImageDraw.Draw(image).text((20, 35), "MODEL READINESS 123", fill="black", font_size=32)
        lines = Engine().recognize(image)
        if not lines:
            raise RuntimeError("模型暖機沒有辨識結果")
        print("MODEL_WARMUP=ok")
    return 0 if ok else 2


def main() -> int:
    ap = argparse.ArgumentParser(description="把掃描或混合 PDF 交給本機 OCR，產生草稿與逐頁校對紀錄")
    ap.add_argument("input", nargs="?", type=Path)
    ap.add_argument("-o", "--output", type=Path)
    ap.add_argument("--pages")
    ap.add_argument("--max-side", help=f"頁圖長邊像素，{MAX_SIDE_RANGE[0]}–{MAX_SIDE_RANGE[1]}",
                    type=int, default=2400)
    ap.add_argument("--single-pass", help="只辨識一次，不做縮小比對", action="store_true")
    ap.add_argument("--no-convert-chinese", help="正文保留辨識字形，不轉繁體字形", action="store_true")
    ap.add_argument("--output-mode", choices=["separate", "combined"], default="separate")
    ap.add_argument("--doctor", action="store_true")
    ap.add_argument("--warmup", action="store_true", help="預先載入模型；首次可能下載公開模型，無文件上傳")
    a = ap.parse_args()
    try:
        if a.doctor:
            return doctor(a.warmup)
        if not a.input or not a.input.is_file() or a.input.suffix.lower() != ".pdf":
            ap.error("需要存在的 PDF")
        md, manifest, ok = convert(a.input.resolve(), (a.output or a.input.parent).resolve(),
                                   output_mode=a.output_mode, pages=a.pages, max_side=a.max_side,
                                   two_pass=not a.single_pass, convert_chinese=not a.no_convert_chinese)
        if ok:
            print(f"[DONE] OCR Markdown: {md}\n[DONE] Manifest: {manifest}")
            return 0
        # Files stay for inspection, but a failed run must not read as finished.
        print(f"[FAIL] 未完成、不可交付；檔案留著供檢查：{md}\n[FAIL] Manifest: {manifest}")
        return 1
    except Exception as exc:
        print(f"[ERROR] OCR 失敗：{type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_OCR_TO_MD_PY_5B7A62380E

# doc-to-md/scripts/package_kb.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/package_kb.py")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/scripts/package_kb.py" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_PACKAGE_KB_PY_3F28BCD803'
#!/usr/bin/env python3
"""
package_kb.py — 把「最終知識庫 md + assets/」打包成單一 zip，內含一個資料夾。
解壓後打開資料夾裡的 md（如 Typora），縮圖會用標準相對連結自動顯示。

解決「只交付一個 md → 縮圖全斷、學員以為壞掉」的問題：交付這個 zip 即可。

用法：
    python3 package_kb.py <最終.md> [--assets <assets目錄>] [-o <輸出.zip>] [--allow-incomplete]

行為：
    - 只打包 md 實際引用到的圖（![](...) 相對連結），順便當「斷鏈檢查」。
    - 任一連結找不到圖檔 → 非 0 退出並列出，提醒你「補圖」或「移除該圖片行」。
"""
import argparse
import os
import re
import sys
import tempfile
import zipfile

from pathlib import Path

from validate_kb import inspect_markdown

def _console_to_utf8() -> None:
    """Print Chinese safely even when Windows or a pipe starts in a legacy code page."""
    for out in (sys.stdout, sys.stderr):
        if not hasattr(out, "reconfigure"):
            continue
        try:
            out.reconfigure(errors="replace", encoding="utf-8")
        except Exception:  # keep the stream's own encoding
            continue


_console_to_utf8()

SUFFIX = re.compile(r"(_完整知識庫|_視覺知識庫|_知識庫)?\.md$")


def main():
    """CLI entry: check the Markdown first, then zip it with the images it links."""
    ap = argparse.ArgumentParser(description="把知識庫 md + assets 打包成可攜 zip（縮圖自動連結）")
    ap.add_argument("md", help="最終知識庫 md 路徑")
    ap.add_argument("--assets", default=None, help="assets 目錄（預設：md 同層 assets/）")
    ap.add_argument("-o", "--output", default=None, help="輸出 zip（預設：md 同層 {stem}_知識庫.zip）")
    ap.add_argument(
        "--allow-incomplete",
        action="store_true",
        help="允許摘要或圖像占位符；圖片斷鏈仍會失敗",
    )
    args = ap.parse_args()

    md = os.path.abspath(args.md)
    if not os.path.isfile(md):
        print(f"❌ 找不到 md：{md}", file=sys.stderr)
        sys.exit(1)
    base = os.path.dirname(md)
    md_name = os.path.basename(md)
    stem = SUFFIX.sub("", md_name)
    folder = f"{stem}_知識庫"
    out_zip = args.output or os.path.join(base, f"{folder}.zip")

    assets_dir = Path(args.assets).expanduser().resolve() if args.assets else None
    issues, images = inspect_markdown(Path(md), assets_dir, args.allow_incomplete)
    if issues:
        print(f"❌ 知識庫尚未完成或不可安全打包，共 {len(issues)} 項：", file=sys.stderr)
        for issue in issues:
            print(f"   - {issue}", file=sys.stderr)
        print("   → 請先補完摘要／圖像解讀與斷鏈；只有草稿交付才使用 --allow-incomplete。", file=sys.stderr)
        sys.exit(2)

    packed = 0
    out_zip = os.path.abspath(out_zip)
    os.makedirs(os.path.dirname(out_zip), exist_ok=True)
    temp_handle = tempfile.NamedTemporaryFile(
        dir=os.path.dirname(out_zip),
        prefix=f".{os.path.basename(out_zip)}.",
        suffix=".tmp",
        delete=False,
    )
    temp_zip = temp_handle.name
    temp_handle.close()
    try:
        with zipfile.ZipFile(temp_zip, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.write(md, f"{folder}/{md_name}")
            for rel, src in images:
                zf.write(src, f"{folder}/{rel}")
                packed += 1
        os.replace(temp_zip, out_zip)
    finally:
        if os.path.exists(temp_zip):
            os.remove(temp_zip)

    print(f"✅ 已打包：{out_zip}")
    print(f"   結構：{folder}/{md_name} ＋ {packed} 個隨附檔（圖片與校對紀錄）")
    print(f"   📂 解壓後打開 {folder}/{md_name}（Typora 等）縮圖會自動顯示，0 斷鏈。")


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_PACKAGE_KB_PY_3F28BCD803
chmod +x "{{SYNC_ROOT}}/skills/doc-to-md/scripts/package_kb.py"

# doc-to-md/scripts/requirements-ocr.txt
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/requirements-ocr.txt")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/scripts/requirements-ocr.txt" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_REQUIREMENTS_OCR_TXT_8B53C4652F'
# Optional CPU OCR layer; install the newest compatible packages.
rapidocr
onnxruntime
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_REQUIREMENTS_OCR_TXT_8B53C4652F

# doc-to-md/scripts/requirements.txt
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/requirements.txt")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/scripts/requirements.txt" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_REQUIREMENTS_TXT_7A3CE58E94'
PyMuPDF>=1.23.0
ebooklib>=0.18
beautifulsoup4>=4.12.0
chardet>=5.0.0
opencc-python-reimplemented>=0.1.7
lxml>=4.9.0
Pillow>=10.0.0
python-docx>=1.1.0
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_REQUIREMENTS_TXT_7A3CE58E94

# doc-to-md/scripts/validate_kb.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/validate_kb.py")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/scripts/validate_kb.py" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_VALIDATE_KB_PY_D059EB2E0B'
#!/usr/bin/env python3
"""Validate a final knowledge-base Markdown file before portable packaging."""

from __future__ import annotations  # "X | None" hints on Python 3.9 tooling

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote


def _console_to_utf8() -> None:
    """Print Chinese safely even when Windows or a pipe starts in a legacy code page."""
    for out in (sys.stdout, sys.stderr):
        if not hasattr(out, "reconfigure"):
            continue
        try:
            out.reconfigure(errors="replace", encoding="utf-8")
        except Exception:  # keep the stream's own encoding
            continue


_console_to_utf8()


IMAGE_LINK = re.compile(r"!\[[^]]*\]\(([^)]+)\)")
REMOTE_PREFIXES = ("http://", "https://", "data:")
INCOMPLETE_MARKERS = (
    "AI 助手將在此填入",
    "⬜ 未檢視",
    "（2-3 句：顯示什麼",
    "（4-8 個詞，逗號分隔）",
    "（表格／圖表／流程圖／框架圖／截圖／照片／文字頁）",
)


def _resolve_local_image(md_dir: Path, rel: str, assets_dir: Path | None) -> tuple[Path | None, str | None]:
    clean = unquote(rel.strip().strip("<>")).split("#", 1)[0]
    if not clean or clean.startswith(REMOTE_PREFIXES):
        return None, None

    rel_path = Path(clean)
    if rel_path.is_absolute():
        return None, f"不允許絕對圖片路徑：{rel}"

    if assets_dir is not None and rel_path.parts and rel_path.parts[0] == "assets":
        root = assets_dir.resolve()
        candidate = root.joinpath(*rel_path.parts[1:]).resolve()
    else:
        root = md_dir.resolve()
        candidate = root.joinpath(rel_path).resolve()

    try:
        candidate.relative_to(root)
    except ValueError:
        return None, f"圖片路徑超出打包範圍：{rel}"
    return candidate, None


def inspect_markdown(
    md_path: Path,
    assets_dir: Path | None = None,
    allow_incomplete: bool = False,
) -> tuple[list[str], list[tuple[str, Path]]]:
    """Return issues and portable local assets, including OCR review records."""
    text = md_path.read_text(encoding="utf-8")
    issues: list[str] = []

    if not allow_incomplete:
        for marker in INCOMPLETE_MARKERS:
            if marker in text:
                issues.append(f"未完成內容仍存在：{marker}")

    images: list[tuple[str, Path]] = []
    # A sidecar also detects an accidentally deleted OCR frontmatter/marker.
    sidecar_name = re.sub(r"_(?:完整)?知識庫$", "", md_path.stem) + "_manifest.json"
    sidecar = md_path.parent / sidecar_name
    is_ocr = "ocr_pipeline:" in text or "doc-md-page:" in text
    if sidecar.is_file():
        try:
            import json
            is_ocr = is_ocr or json.loads(sidecar.read_text(encoding="utf-8")).get("schema") == "doc-md-ocr/1"
        except (ValueError, OSError, AttributeError):
            if is_ocr:
                issues.append("OCR manifest 無法讀取")
    if is_ocr:
        from ocr_review import inspect_ocr
        if assets_dir is not None:
            issues.append("OCR 知識庫須保持整個執行資料夾，不能用 --assets 置換資產")
        ocr_issues, artifacts = inspect_ocr(md_path, allow_incomplete)
        issues.extend(ocr_issues)
        images.extend(artifacts)
    seen: set[str] = {rel for rel, _ in images}
    for rel in IMAGE_LINK.findall(text):
        if rel.startswith(REMOTE_PREFIXES) or rel in seen:
            continue
        seen.add(rel)
        resolved, path_issue = _resolve_local_image(md_path.parent, rel, assets_dir)
        if path_issue:
            issues.append(path_issue)
        elif resolved is not None and not resolved.is_file():
            issues.append(f"圖片斷鏈：{rel}")
        elif resolved is not None:
            images.append((rel, resolved))

    return issues, images


def main() -> int:
    parser = argparse.ArgumentParser(description="驗證知識庫 Markdown 的完整度與圖片連結")
    parser.add_argument("md", help="最終知識庫 Markdown")
    parser.add_argument("--assets", default=None, help="可選：取代 Markdown 同層 assets/ 的資料夾")
    parser.add_argument(
        "--allow-incomplete",
        action="store_true",
        help="允許摘要或圖像占位符；圖片斷鏈仍會失敗",
    )
    args = parser.parse_args()

    md_path = Path(args.md).expanduser().resolve()
    if not md_path.is_file():
        print(f"❌ 找不到 md：{md_path}", file=sys.stderr)
        return 1
    assets = Path(args.assets).expanduser().resolve() if args.assets else None
    issues, images = inspect_markdown(md_path, assets, args.allow_incomplete)
    if issues:
        print(f"❌ 驗證失敗，共 {len(issues)} 項：", file=sys.stderr)
        for issue in issues:
            print(f"   - {issue}", file=sys.stderr)
        return 2
    print(f"✅ 驗證通過：{md_path.name}（{len(images)} 個本地資產）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_VALIDATE_KB_PY_D059EB2E0B

# doc-to-md/scripts/vlm_prep.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/vlm_prep.py")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/scripts/vlm_prep.py" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_VLM_PREP_PY_DD87F2EB0F'
#!/usr/bin/env python3
"""
vlm_prep.py  v1.0.3
─────────────────────────────────────────────────────────────────────────────
VLM-to-MD｜Phase 1：本地視覺前處理（免費、離線、0 token）

這支腳本「不做 AI 判讀」。它只負責一件事：
把任何視覺輸入（掃描 PDF / 圖表 PDF / 一疊圖片 / 單張截圖）
變成「AI 助手看得懂的圖檔」＋「一份留好空格的 Markdown 骨架」。

真正的「看圖說話」交給當前 Codex、Claude 或 AntiGravity 的視覺 adapter（Phase 2）。

設計沿襲使用者 v7.0 RAG 流程的兩個核心：
  1. 智能圖片篩選（MIN 250x200px, 80K area, aspect<8）— 濾掉 logo / 裝飾條
  2. blockquote 圖表描述格式（類型 + 2-3 句內容）

v1.0.1 變更（重要）：
  修正「向量圖表被漏掉」的破口。get_images() 只抓得到「嵌入的點陣圖」，
  但麥肯錫／顧問報告的 Exhibit 多是「用向量畫出來」的圖表，會被靜默漏掉。
  新增 extract_vector_chart_pages()：用 get_drawings() 的向量物件數偵測「圖表頁」，
  整頁渲染補回。figures / auto(文字型) 模式預設啟用；--no-vector-pages 可關閉。

v1.0.2 變更（重要）：
  修正「圖變黑底」的破口。透明 PNG 被 PDF flatten 成黑底，舊的 extract_image() 照單全收。
  extract_figures() 預設改用 page.get_image_rects(xref)+get_pixmap(clip=rect) 白底渲染
  （模擬 PDF viewer，黑底/alpha 問題消失，解析度可調）；需原始 bitmap 用 --raw-figures。

與 doc-to-md 的分工：
  • doc-to-md  → 文字型 PDF/EPUB/TXT 的「文字」
  • vlm-to-md  → 掃描 PDF / 圖片 / 圖表 的「視覺」
  兩者合起來＝完整的 RAG 知識庫進料管線。
─────────────────────────────────────────────────────────────────────────────
"""

import argparse
import datetime
import json
import os
import re
import sys

# === Windows 中文輸出修正（v: cp1252 fix）===
# Windows 預設 stdout 編碼為 cp1252，輸出中文（argparse --help / log 進度）會 UnicodeEncodeError。
# 強制 stdout/stderr 改 UTF-8（被導向 >/dev/null 或檔案時尤其重要）。
def _console_to_utf8() -> None:
    """Print Chinese safely even when Windows or a pipe starts in a legacy code page."""
    for out in (sys.stdout, sys.stderr):
        if not hasattr(out, "reconfigure"):
            continue
        try:
            out.reconfigure(errors="replace", encoding="utf-8")
        except Exception:  # keep the stream's own encoding
            continue


_console_to_utf8()

# ── PyMuPDF（PDF 渲染與圖片提取）──────────────────────────────────────────────
try:
    import pymupdf as fitz  # PyMuPDF
    HAS_FITZ = True
except ImportError:
    try:
        import fitz  # legacy name, deprecated since PyMuPDF 1.28
        HAS_FITZ = True
    except ImportError:
        HAS_FITZ = False

# ── Pillow（讀取獨立圖片尺寸，選用）────────────────────────────────────────────
try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False


# ════════════════════════════════════════════════════════════════════════════
#  常數（沿襲 v7.0 圖片篩選門檻）
# ════════════════════════════════════════════════════════════════════════════
MIN_IMG_WIDTH = 250
MIN_IMG_HEIGHT = 200
MIN_IMG_AREA = 80000
MAX_ASPECT_RATIO = 8          # 過濾極端長寬比（橫幅 / 分隔線 / logo）

PAGE_RENDER_DPI = 150         # 整頁渲染解析度（掃描頁 / 投影片 / 資訊圖）
SCANNED_CHARS_PER_PAGE = 60   # 平均每頁可抽取文字 < 此值 → 判定為掃描/圖像 PDF
VECTOR_DRAW_THRESHOLD = 25    # v1.2.0：40→25，補回較簡單的向量圖表（實測麥肯錫漏抽 6 張靠 25 補回）

IMG_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff", ".gif"}


# ════════════════════════════════════════════════════════════════════════════
#  小工具
# ════════════════════════════════════════════════════════════════════════════
def safe_stem(path: str) -> str:
    """檔名 → 檔案系統安全字串（給 assets 子資料夾用）"""
    stem = os.path.splitext(os.path.basename(path))[0]
    stem = re.sub(r"[^\w一-鿿\-]+", "_", stem).strip("_")
    return stem or "vlm"


def log(msg: str):
    print(msg, flush=True)


# ════════════════════════════════════════════════════════════════════════════
#  PDF：判斷掃描 vs 文字
# ════════════════════════════════════════════════════════════════════════════
def is_scanned_pdf(doc) -> tuple:
    """回傳 (是否掃描, 平均每頁字數)。
    掃描/圖像 PDF 抽不出文字 → 走整頁渲染；文字 PDF → 只抽圖表。"""
    total_chars = 0
    sample = min(len(doc), 10)
    for i in range(sample):
        total_chars += len(doc[i].get_text("text").strip())
    avg = total_chars / max(sample, 1)
    return avg < SCANNED_CHARS_PER_PAGE, avg


# ════════════════════════════════════════════════════════════════════════════
#  PDF：整頁渲染成 PNG（掃描頁 / 投影片 / 資訊圖）
# ════════════════════════════════════════════════════════════════════════════
def render_pages(doc, stem: str, assets_dir: str, dpi: int) -> list:
    out_dir = os.path.join(assets_dir, stem)
    os.makedirs(out_dir, exist_ok=True)
    items = []
    zoom = dpi / 72.0
    matrix = fitz.Matrix(zoom, zoom)
    for i in range(len(doc)):
        pix = doc[i].get_pixmap(matrix=matrix)
        fn = f"page_{i + 1:03d}.png"
        fp = os.path.join(out_dir, fn)
        pix.save(fp)
        items.append({
            "kind": "page",
            "page": i + 1,
            "filename": fn,
            "img_path": fp,
            "rel_path": f"assets/{stem}/{fn}",
            "size": f"{pix.width}x{pix.height}",
        })
        log(f"   🖼️  渲染第 {i + 1}/{len(doc)} 頁 → {fn}")
    return items


# ════════════════════════════════════════════════════════════════════════════
#  PDF：智能提取嵌入圖表（沿襲 v7.0 extract_figures）
# ════════════════════════════════════════════════════════════════════════════
def extract_figures(doc, stem: str, assets_dir: str,
                    raw: bool = False, render_scale: float = 2.0) -> list:
    """抽嵌入圖表。
    預設（raw=False，v1.0.2 新做法）：用 page.get_image_rects(xref) 找到圖在頁面上的位置，
      再 page.get_pixmap(clip=rect) **渲染該區域**——頁面白底會一起合成，修正
      「透明 PNG 被 PDF flatten 成黑底（alpha 損壞）」的問題，呈現與 Preview/Adobe Reader 一致；
      解析度可由 render_scale 調（如 2x）。
    raw=True（舊做法）：直接取原始內嵌 bitmap（可能黑底），用於需要原始圖檔時。
    篩選一律用內嵌圖的原始尺寸（濾掉 logo / 裝飾條）。"""
    out_dir = os.path.join(assets_dir, stem)
    os.makedirs(out_dir, exist_ok=True)
    figures = []
    count = 0
    for page_num in range(len(doc)):
        page = doc[page_num]
        for img_info in page.get_images(full=True):
            xref = img_info[0]
            try:
                # 用內嵌圖原始尺寸做篩選（get_images full=True：index 2,3 = width,height）
                w0, h0 = int(img_info[2]), int(img_info[3])
                if w0 < MIN_IMG_WIDTH or h0 < MIN_IMG_HEIGHT or w0 * h0 < MIN_IMG_AREA:
                    continue
                if max(w0, h0) / max(min(w0, h0), 1) > MAX_ASPECT_RATIO:
                    continue
                count += 1
                fn = f"fig_{count:02d}_p{page_num + 1}.png"
                fp = os.path.join(out_dir, fn)

                rects = [] if raw else page.get_image_rects(xref)
                if rects:
                    # 白底渲染：模擬 PDF viewer，透明/alpha 損壞的黑底問題消失
                    pix = page.get_pixmap(matrix=fitz.Matrix(render_scale, render_scale),
                                          clip=rects[0])
                    note = "，白底渲染"
                else:
                    # raw 或找不到圖在頁面的位置 → 退回直接取內嵌 bitmap
                    pix = fitz.Pixmap(doc, xref)
                    if pix.colorspace and pix.colorspace.n > 3:   # CMYK → RGB
                        pix = fitz.Pixmap(fitz.csRGB, pix)
                    note = ""
                pix.save(fp)
                size = f"{pix.width}x{pix.height}"
                figures.append({
                    "kind": "figure",
                    "page": page_num + 1,
                    "filename": fn,
                    "img_path": fp,
                    "rel_path": f"assets/{stem}/{fn}",
                    "size": size,
                })
                log(f"   📊 提取圖表 {fn}（{size}{note}）")
            except Exception:
                pass
    if not figures:
        try:
            os.rmdir(out_dir)
        except OSError:
            pass
    return figures


# ════════════════════════════════════════════════════════════════════════════
#  PDF：偵測「向量圖表頁」並整頁渲染（v1.0.1 新增）
#  ── get_images() 只抓得到「嵌入的點陣圖」；像麥肯錫 Exhibit 這種「用向量畫出來」
#     的圖表（線、面積、長條…）會被漏掉。這裡用 get_drawings() 的向量物件數偵測
#     「圖表頁」，把整頁渲染補回，讓真正的數據圖表不會在 figures 模式下消失。
# ════════════════════════════════════════════════════════════════════════════
def extract_vector_chart_pages(doc, stem: str, assets_dir: str, dpi: int,
                               threshold: int, skip_pages: set) -> list:
    out_dir = os.path.join(assets_dir, stem)
    os.makedirs(out_dir, exist_ok=True)
    items = []
    zoom = dpi / 72.0
    matrix = fitz.Matrix(zoom, zoom)
    for i in range(len(doc)):
        if i in skip_pages:               # 已被 extract_figures 以點陣圖抓走的頁，不重複
            continue
        try:
            n_draw = len(doc[i].get_drawings())
        except Exception:
            n_draw = 0
        if n_draw < threshold:            # 向量物件太少 → 多半是純文字頁，跳過
            continue
        try:
            pix = doc[i].get_pixmap(matrix=matrix)
        except Exception:
            continue
        fn = f"chart_p{i + 1:03d}.png"
        fp = os.path.join(out_dir, fn)
        pix.save(fp)
        items.append({
            "kind": "chart_page",
            "page": i + 1,
            "filename": fn,
            "img_path": fp,
            "rel_path": f"assets/{stem}/{fn}",
            "size": f"{pix.width}x{pix.height}",
            "drawings": n_draw,
        })
        log(f"   📈 偵測到向量圖表頁 第 {i + 1} 頁（向量物件 {n_draw}）→ {fn}")
    return items


# ════════════════════════════════════════════════════════════════════════════
#  v1.2.0：caption 驅動補抓 — 確保每個「Exhibit／Figure／圖表」標題頁都有圖
#  （向量物件數低於門檻、但內文有 Exhibit 標題的頁，也整頁渲染，避免「有描述沒圖」）
# ════════════════════════════════════════════════════════════════════════════
_EXHIBIT_HEAD = re.compile(r"^(exhibit|figure|圖表?|表)\s*\w", re.IGNORECASE)


def exhibit_caption_pages(doc) -> set:
    """回傳『文字含 Exhibit/Figure/圖表 標題行』的頁索引（0-based）。"""
    pages = set()
    for i in range(len(doc)):
        try:
            for line in doc[i].get_text("text").splitlines():
                if _EXHIBIT_HEAD.match(line.strip()):
                    pages.add(i)
                    break
        except Exception:
            pass
    return pages


def render_caption_pages(doc, stem: str, assets_dir: str, dpi: int,
                         pages: set, skip_pages: set) -> list:
    """把『有 Exhibit 標題但尚未被抽到圖』的頁整頁渲染補回。"""
    out_dir = os.path.join(assets_dir, stem)
    os.makedirs(out_dir, exist_ok=True)
    items = []
    zoom = dpi / 72.0
    matrix = fitz.Matrix(zoom, zoom)
    for i in sorted(pages):
        if i in skip_pages:
            continue
        try:
            pix = doc[i].get_pixmap(matrix=matrix)
        except Exception:
            continue
        fn = f"chart_p{i + 1:03d}.png"
        fp = os.path.join(out_dir, fn)
        pix.save(fp)
        items.append({
            "kind": "chart_page",
            "page": i + 1,
            "filename": fn,
            "img_path": fp,
            "rel_path": f"assets/{stem}/{fn}",
            "size": f"{pix.width}x{pix.height}",
            "via": "caption",
        })
        log(f"   📑 caption 補抓 Exhibit 頁 第 {i + 1} 頁 → {fn}")
    return items


# ════════════════════════════════════════════════════════════════════════════
#  圖片資料夾 / 單張圖片
# ════════════════════════════════════════════════════════════════════════════
def collect_images(input_path: str, stem: str, assets_dir: str) -> list:
    """把一張圖或一個資料夾的圖整理進 assets，回傳清單。"""
    import shutil
    out_dir = os.path.join(assets_dir, stem)
    os.makedirs(out_dir, exist_ok=True)

    srcs = []
    if os.path.isdir(input_path):
        for name in sorted(os.listdir(input_path)):
            if os.path.splitext(name)[1].lower() in IMG_EXTS:
                srcs.append(os.path.join(input_path, name))
    else:
        srcs = [input_path]

    items = []
    for idx, src in enumerate(srcs, 1):
        ext = os.path.splitext(src)[1].lower()
        fn = f"img_{idx:03d}{ext}"
        fp = os.path.join(out_dir, fn)
        shutil.copy2(src, fp)
        size = "?"
        if HAS_PIL:
            try:
                with Image.open(fp) as im:
                    size = f"{im.width}x{im.height}"
            except Exception:
                pass
        items.append({
            "kind": "image",
            "page": idx,
            "filename": fn,
            "img_path": fp,
            "rel_path": f"assets/{stem}/{fn}",
            "size": size,
            "orig_name": os.path.basename(src),
        })
        log(f"   🖼️  收錄圖片 {os.path.basename(src)} → {fn}")
    return items


# ════════════════════════════════════════════════════════════════════════════
#  產出 Markdown 骨架（留好 placeholder，給 AI 助手視覺填寫）
# ════════════════════════════════════════════════════════════════════════════
PLACEHOLDER = (
    "> **🖼 圖像解讀**　｜　檢視狀態：⬜ 未檢視（實際開圖看過後改成 ✅ 已檢視）\n"
    "> - **類型**：（表格／圖表／流程圖／框架圖／截圖／照片／文字頁）\n"
    "> - **內容**：（2-3 句：顯示什麼、關鍵數據、主要結論。數字一律從圖上讀，勿憑印象）\n"
    "> - **原文出處（逐字）**：（把圖上印的標題與 Source／來源 行逐字抄下；看不清寫「圖中未能辨識」，**禁止杜撰來源或數據**）\n"
    "> - **可檢索關鍵字**：（4-8 個詞，逗號分隔）"
)


def build_scaffold(title: str, source: str, kind_label: str,
                   items: list, scanned: bool) -> str:
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    yaml = (
        "---\n"
        f'title: "{title}"\n'
        f'source: "{source}"\n'
        "type: VLM-pending\n"
        f"items: {len(items)}\n"
        f"mode: {kind_label}\n"
        f'generated_at: "{now}"\n'
        "language: zh-TW\n"
        "---\n\n"
    )

    head = f"# {title}｜視覺知識庫\n\n"
    head += (
        "> **ℹ️ 這份檔案還沒完成——它在等 AI 助手的眼睛**\n"
        "> 以下每張圖下方都有「圖像解讀」空格。請讓當前 Codex、Claude 或 AntiGravity 使用可用的視覺 adapter\n"
        "> **逐張開圖**填寫（📊 數據圖表務必細看、抄出處；🖼 裝飾照可簡述）。完全免費、不需 API key。\n\n"
    )
    if scanned:
        head += (
            "> **⚠️ 偵測到掃描／圖像型 PDF**\n"
            "> 這份 PDF 抽不出文字（內容是圖片）。每一頁都已渲染成圖檔，\n"
            "> 請 AI 助手不只描述、還要把整頁的**文字內容逐字謄寫**成 Markdown。\n\n"
        )

    body = ""
    for i, it in enumerate(items, 1):
        if it["kind"] == "chart_page":
            loc = f"第 {it['page']} 頁（向量圖表）"; tag = "📊 數據圖表（必須開圖細看、抄出處）"
        elif it["kind"] in ("page", "figure"):
            loc = f"第 {it['page']} 頁"; tag = "🖼 圖片（開圖判斷：是圖表就細看、是裝飾照可簡述）"
        else:
            loc = it.get("orig_name", f"圖片 {it['page']}"); tag = "🖼 圖片"
        body += f"## 圖像 {i:02d} — {loc}（{it['size']}）｜{tag}\n\n"
        body += f"![圖像 {i:02d}]({it['rel_path']})\n\n"
        body += PLACEHOLDER + "\n\n"

    return yaml + head + body


# ════════════════════════════════════════════════════════════════════════════
#  主流程
# ════════════════════════════════════════════════════════════════════════════
def process(input_path: str, out_dir: str, mode: str, dpi: int,
            detect_vector_pages: bool = True,
            vector_threshold: int = VECTOR_DRAW_THRESHOLD,
            raw_figures: bool = False) -> int:
    if not os.path.exists(input_path):
        log(f"❌ 找不到輸入：{input_path}")
        return 1

    os.makedirs(out_dir, exist_ok=True)
    assets_dir = os.path.join(out_dir, "assets")
    stem = safe_stem(input_path)

    ext = os.path.splitext(input_path)[1].lower()
    is_pdf = ext == ".pdf"
    is_img = ext in IMG_EXTS
    is_dir = os.path.isdir(input_path)

    items = []
    scanned = False
    kind_label = mode

    if is_pdf:
        if not HAS_FITZ:
            log("❌ 需要 PyMuPDF。請使用固定安裝的 VLM 轉換器：~/.codex/vlm-to-md/vlm-to-md")
            return 1
        doc = fitz.open(input_path)
        log(f"📄 開啟 PDF：{os.path.basename(input_path)}（{len(doc)} 頁）")

        scanned, avg = is_scanned_pdf(doc)
        log(f"🔍 平均每頁可抽取文字：{avg:.0f} 字 → "
            f"{'掃描／圖像型 PDF' if scanned else '文字型 PDF'}")

        use_mode = mode
        if mode == "auto":
            use_mode = "pages" if scanned else "figures"
            kind_label = use_mode
            log(f"🧭 auto 模式判定：採用「{use_mode}」")

        if use_mode in ("pages", "both"):
            items += render_pages(doc, stem, assets_dir, dpi)
        if use_mode in ("figures", "both"):
            figs = extract_figures(doc, stem, assets_dir,
                                    raw=raw_figures, render_scale=dpi / 72.0)
            items += figs
            # v1.0.1：補抓「向量圖表頁」（get_images 漏掉的那種，如麥肯錫 Exhibit）
            if use_mode == "figures" and detect_vector_pages and not scanned:
                skip = {it["page"] - 1 for it in figs}
                vpages = extract_vector_chart_pages(
                    doc, stem, assets_dir, dpi, vector_threshold, skip)
                items += vpages
                if vpages:
                    kind_label = "figures+charts"
                    log(f"   ✅ v1.0.1 補抓向量圖表頁 {len(vpages)} 頁"
                        f"（嵌入點陣圖抽不到的數據圖表）")
                # v1.2.0：caption 驅動補抓——確保每個 Exhibit 標題頁都有圖
                captured = {it["page"] - 1 for it in items}
                cpages = render_caption_pages(
                    doc, stem, assets_dir, dpi, exhibit_caption_pages(doc), captured)
                items += cpages
                if cpages:
                    log(f"   ✅ v1.2.0 caption 補抓 Exhibit 頁 {len(cpages)} 頁")
            if not items and use_mode == "figures":
                log("   ⚠ 沒有符合條件的嵌入圖表或向量圖表頁。"
                    "若這是掃描 PDF，請改用 --mode pages")

        if use_mode == "figures" and not scanned:
            log("   💡 這是文字型 PDF：文字部分建議交給 doc-to-md，"
                "本工具只負責其中的圖表視覺解讀（含向量 Exhibit）。")
        doc.close()

    elif is_img or is_dir:
        items = collect_images(input_path, stem, assets_dir)
        kind_label = "images"
    else:
        log(f"❌ 不支援的輸入格式：{ext or '(資料夾?)'}。"
            f"支援：PDF、圖片（{', '.join(sorted(IMG_EXTS))}）、圖片資料夾。")
        return 1

    if not items:
        log("❌ 沒有產生任何圖像，請檢查輸入內容。")
        return 1

    title = stem.replace("_", " ")
    md = build_scaffold(title, os.path.basename(input_path.rstrip("/")),
                        kind_label, items, scanned)

    md_name = f"{stem}_VLM待解讀.md"
    md_path = os.path.join(out_dir, md_name)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md)

    # manifest 方便程式化追蹤
    manifest = {
        "source": input_path,
        "mode": kind_label,
        "scanned": scanned,
        "item_count": len(items),
        "md_file": md_name,
        "items": [{k: v for k, v in it.items() if k != "img_path"} for it in items],
    }
    manifest_text = json.dumps(manifest, indent=2, ensure_ascii=False)
    with open(os.path.join(out_dir, f"{stem}_manifest.json"), "w", encoding="utf-8") as handle:
        handle.write(manifest_text)

    log("")
    log("✅ Phase 1 完成（本地、0 token）")
    log(f"   • 圖像數量：{len(items)}")
    log(f"   • 圖檔位置：{os.path.join(assets_dir, stem)}/")
    log(f"   • 待解讀檔：{md_path}")
    log("")
    log("👉 下一步（Phase 2）：在 Codex、Claude 或 AntiGravity 中說")
    log(f'   「幫我用視覺能力完成這份 VLM 待解讀檔：{md_path}」')
    log(f"[DONE] scaffold saved to: {md_path}")
    return 0


def main():
    """CLI entry: parse flags, then hand off to the scaffold builder."""
    ap = argparse.ArgumentParser(
        description="VLM-to-MD Phase 1：把 PDF／圖片轉成圖檔 + Markdown 骨架（本地、免費、0 token）"
    )
    ap.add_argument("input", help="PDF 檔、單張圖片，或圖片資料夾")
    ap.add_argument("-o", "--output", default=None,
                    help="輸出資料夾（預設：輸入檔所在目錄）")
    ap.add_argument("--mode", choices=["auto", "pages", "figures", "both"],
                    default="auto",
                    help="auto=自動判定；pages=整頁渲染；figures=只抽圖表；both=兩者")
    ap.add_argument("--auto", action="store_true",
                    help="等同 --mode auto（與 doc-to-md 一致的便捷旗標）")
    ap.add_argument("--dpi", type=int, default=PAGE_RENDER_DPI,
                    help=f"整頁渲染解析度（預設 {PAGE_RENDER_DPI}）")
    ap.add_argument("--vector-threshold", type=int, default=VECTOR_DRAW_THRESHOLD,
                    help=f"向量圖表頁偵測門檻：單頁向量物件數 ≥ 此值即整頁渲染"
                         f"（預設 {VECTOR_DRAW_THRESHOLD}，v1.0.1）")
    ap.add_argument("--no-vector-pages", action="store_true",
                    help="關閉向量圖表頁偵測（只抽嵌入點陣圖，回到 v1.0.0 行為）")
    ap.add_argument("--raw-figures", action="store_true",
                    help="圖表用『直接取原始內嵌 bitmap』舊法（可能黑底）；"
                         "預設用白底渲染修正透明 PNG 黑底問題（v1.0.2）")
    args = ap.parse_args()

    if args.auto:
        args.mode = "auto"

    out_dir = args.output or (
        os.path.dirname(os.path.abspath(args.input))
        if not os.path.isdir(args.input) else args.input
    )
    sys.exit(process(args.input, out_dir, args.mode, args.dpi,
                     detect_vector_pages=not args.no_vector_pages,
                     vector_threshold=args.vector_threshold,
                     raw_figures=args.raw_figures))


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_VLM_PREP_PY_DD87F2EB0F
chmod +x "{{SYNC_ROOT}}/skills/doc-to-md/scripts/vlm_prep.py"

# doc-to-md/scripts/tests/test_doc_to_md.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/tests/test_doc_to_md.py")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/scripts/tests/test_doc_to_md.py" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_TESTS_TEST_DOC_TO_MD_PY_C55D405844'
#!/usr/bin/env python3
"""Public-contract tests for the portable doc-to-md skill package."""

from __future__ import annotations

import json
import os
import subprocess  # each script runs as a separate CLI process
import sys
import tempfile
import unittest
from pathlib import Path

import fitz


SCRIPTS_DIR = Path(__file__).resolve().parents[1]
SKILL_DIR = SCRIPTS_DIR.parent
ROUTER = SCRIPTS_DIR / "doc_md_router.py"
TEXT_CONVERTER = SCRIPTS_DIR / "doc_to_md.py"
PACKAGER = SCRIPTS_DIR / "package_kb.py"


def run_script(script: Path, *args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(script), *args],
        env=env,
        check=False,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        text=True,
    )


class DocToMdContractTests(unittest.TestCase):
    def test_combined_mode_creates_page_adjacent_markdown_and_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pdf = root / "sample.pdf"
            out = root / "out"

            doc = fitz.open()
            first = doc.new_page()
            first.insert_text(
                (72, 72),
                "Chapter 1 Overview PAGE_ONE_TEXT " + "A" * 180,
            )
            for index in range(30):
                y = 120 + index * 3
                first.draw_line((72, y), (300, y))
            second = doc.new_page()
            second.insert_text(
                (72, 72),
                "Chapter 2 Follow-up PAGE_TWO_TEXT " + "B" * 180,
            )
            doc.save(pdf)
            doc.close()

            result = run_script(
                ROUTER,
                "--bundled-only",
                "--output-mode",
                "combined",
                str(pdf),
                "-o",
                str(out),
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

            markdown_files = list(out.glob("*_\u5b8c\u6574\u77e5\u8b58\u5eab.md"))
            manifest_files = list(out.glob("*_manifest.json"))
            self.assertEqual(len(markdown_files), 1)
            self.assertEqual(len(manifest_files), 1)

            markdown = markdown_files[0].read_text(encoding="utf-8")
            first_pos = markdown.index("PAGE_ONE_TEXT")
            image_pos = markdown.index("![", first_pos)
            second_pos = markdown.index("PAGE_TWO_TEXT")
            self.assertLess(first_pos, image_pos)
            self.assertLess(image_pos, second_pos)
            self.assertIn("layout: page-adjacent", markdown)
            self.assertNotIn("exact original position", markdown.lower())

            manifest = json.loads(manifest_files[0].read_text(encoding="utf-8"))
            self.assertEqual(manifest["output_mode"], "combined")
            self.assertEqual(manifest["layout"], "page-adjacent")
            self.assertGreaterEqual(manifest["visual_items"], 1)

    def test_packager_rejects_incomplete_markdown_unless_explicitly_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            assets = root / "assets"
            assets.mkdir()
            (assets / "figure.png").write_bytes(b"not-a-real-image-but-present")
            markdown = root / "draft_\u5b8c\u6574\u77e5\u8b58\u5eab.md"
            markdown.write_text(
                "# Draft\n\n![figure](assets/figure.png)\n\n"
                "> **\u6458\u8981**\uff1a\uff08AI \u52a9\u624b\u5c07\u5728\u6b64\u586b\u5165\u672c\u7bc0\u6458\u8981\uff09\n"
                "> \u6aa2\u8996\u72c0\u614b\uff1a\u2b1c \u672a\u6aa2\u8996\n",
                encoding="utf-8",
            )
            archive = root / "draft_\u77e5\u8b58\u5eab.zip"
            archive.write_bytes(b"existing-archive")

            strict = run_script(PACKAGER, str(markdown))
            self.assertNotEqual(strict.returncode, 0)
            self.assertIn("\u672a\u5b8c\u6210", strict.stdout + strict.stderr)
            self.assertEqual(archive.read_bytes(), b"existing-archive")

            override = run_script(PACKAGER, str(markdown), "--allow-incomplete")
            self.assertEqual(override.returncode, 0, override.stdout + override.stderr)
            self.assertTrue(archive.is_file())
            self.assertNotEqual(archive.read_bytes(), b"existing-archive")

    def test_text_converter_forces_utf8_when_stdio_encoding_is_legacy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "\u6e2c\u8a66.txt"
            source.write_text("\u7b2c1\u7ae0 \u6e2c\u8a66\n\u9019\u662f\u4e00\u6bb5\u6587\u5b57\u3002\n", encoding="utf-8")
            out = root / "out"
            env = os.environ.copy()
            env["PYTHONIOENCODING"] = "cp1252"

            result = run_script(
                TEXT_CONVERTER,
                "--auto",
                str(source),
                "-o",
                str(out),
                env=env,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(len(list(out.glob("*.md"))), 1)

    def test_router_uses_inner_text_launcher_instead_of_recursing_into_itself(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            install = root / ".codex" / "doc-to-md"
            install.mkdir(parents=True)
            outer = install / "doc-to-md"
            outer.write_text("#!/bin/sh\nexit 91\n", encoding="utf-8")
            outer.chmod(0o755)
            inner = install / "doc-to-md-text"
            inner.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            inner.chmod(0o755)
            source = root / "sample.txt"
            source.write_text("hello", encoding="utf-8")
            env = os.environ.copy()
            env["HOME"] = str(root)

            result = run_script(ROUTER, str(source), "-o", str(root / "out"), env=env)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_skill_docs_do_not_advertise_removed_ocr_flags(self) -> None:
        skill_text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("--ocr-classify", skill_text)
        self.assertNotIn("--no-ocr-classify", skill_text)

    def test_rerun_backs_up_existing_knowledge_base(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "note.txt"
            source.write_text("第一章 開始\n內容。\n", encoding="utf-8")
            for _ in range(2):
                result = run_script(TEXT_CONVERTER, str(source), "-o", str(root / "out"))
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(len(list((root / "out").glob("note_知識庫.md.bak-*"))), 1)


try:
    import docx  # python-docx, installed by requirements.txt
except ImportError:  # pragma: no cover - reported as skipped
    docx = None


def make_docx(path: Path, *, headings: bool = True, traditional_only: bool = False) -> None:
    from docx.enum.style import WD_STYLE_TYPE
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    document = docx.Document()
    if traditional_only:
        document.add_heading("第一章 專案項目管理", level=1)
        document.add_paragraph("本章說明項目清單與資訊流程。")
        document.save(path)
        return
    if not headings:
        document.add_paragraph("第一章 開始")
        document.add_paragraph("沒有用標題樣式的正文。")
        document.save(path)
        return
    document.add_paragraph("測試手冊", style="Title")
    document.add_heading("第一章 緒論", level=1)
    document.add_paragraph("2024")
    document.add_heading("1.1 背景", level=2)
    document.add_paragraph("甲", style="List Bullet")
    document.add_paragraph("乙", style="List Bullet")
    document.add_heading("細節", level=3)
    table = document.add_table(rows=2, cols=3)
    table.cell(0, 0).merge(table.cell(0, 1))
    table.cell(0, 0).text = "合併標題"
    table.cell(0, 2).text = "欄C"
    table.cell(1, 0).text = "a|b"
    table.cell(1, 1).text = "第一行\n第二行"
    table.cell(1, 2).text = "3"
    style = document.styles.add_style("自訂標題", WD_STYLE_TYPE.PARAGRAPH)
    outline = OxmlElement("w:outlineLvl")
    outline.set(qn("w:val"), "0")
    style.element.get_or_add_pPr().append(outline)
    document.add_paragraph("第二章 自訂樣式", style="自訂標題")
    document.save(path)


@unittest.skipIf(docx is None, "python-docx is not installed in this Python")
class DocxAndBatchTests(unittest.TestCase):
    def test_docx_keeps_heading_styles_tables_and_lists(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "manual.docx"
            make_docx(source)
            result = run_script(TEXT_CONVERTER, str(source), "-o", str(root / "out"))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            text = next((root / "out").glob("*_知識庫.md")).read_text(encoding="utf-8")
            self.assertIn("format: DOCX", text)
            self.assertIn("# 測試手冊", text)
            self.assertIn("## 第一章 緒論 ^h-01", text)
            self.assertIn("### 1.1 背景 ^h-02", text)
            self.assertIn("#### 細節 ^h-03", text)
            self.assertIn("## 第二章 自訂樣式 ^h-04", text)
            self.assertEqual(text.count("> [!note] 章節摘要"), 3)  # heading 3 gets no summary
            self.assertIn("| 合併標題 |  | 欄C |", text)
            self.assertIn("| a\\|b | 第一行<br>第二行 | 3 |", text)
            self.assertIn("- 甲\n- 乙", text)
            self.assertIn("\n2024\n", text)

    def test_traditional_text_is_not_rewritten(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "trad.docx"
            make_docx(source, traditional_only=True)
            result = run_script(TEXT_CONVERTER, str(source), "-o", str(root / "out"))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            text = next((root / "out").glob("*_知識庫.md")).read_text(encoding="utf-8")
            self.assertIn("專案項目管理", text)
            self.assertIn("項目清單與資訊流程", text)
            self.assertIn("原文已是繁體", result.stdout)

    def test_docx_without_heading_styles_falls_back_to_text_patterns(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "plain.docx"
            make_docx(source, headings=False)
            result = run_script(TEXT_CONVERTER, str(source), "-o", str(root / "out"))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            text = next((root / "out").glob("*_知識庫.md")).read_text(encoding="utf-8")
            self.assertIn("^ch-01", text)

    def test_docx_opens_content_controls_but_drops_generated_toc(self) -> None:
        from docx.oxml import parse_xml
        from docx.oxml.ns import nsdecls

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            document = docx.Document()
            document.add_heading("第一章 開始", level=1)
            body = document.element.body
            for gallery, words in (("Table of Contents", "目錄行不該出現"), ("", "控制項裡的段落要保留")):
                props = f'<w:docPartObj><w:docPartGallery w:val="{gallery}"/></w:docPartObj>' if gallery else ""
                body.insert(len(body) - 1, parse_xml(  # before the trailing sectPr
                    f'<w:sdt {nsdecls("w")}><w:sdtPr>{props}</w:sdtPr><w:sdtContent>'
                    f'<w:p><w:r><w:t>{words}</w:t></w:r></w:p></w:sdtContent></w:sdt>'))
            source = root / "controls.docx"
            document.save(source)
            result = run_script(TEXT_CONVERTER, str(source), "-o", str(root / "out"))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            text = next((root / "out").glob("*_知識庫.md")).read_text(encoding="utf-8")
            self.assertIn("控制項裡的段落要保留", text)
            self.assertNotIn("目錄行不該出現", text)

    def test_router_batch_converts_documents_and_skips_the_rest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "project"
            (folder / "sub").mkdir(parents=True)
            make_docx(folder / "manual.docx")
            (folder / "sub" / "note.txt").write_text("第一章 開始\n內容。\n", encoding="utf-8")
            pdf = fitz.open()
            pdf.new_page().insert_text((72, 72), "Chapter 1 Intro " * 10)
            pdf.save(folder / "paper.pdf")
            pdf.close()
            (folder / "~$manual.docx").write_bytes(b"lock")
            (folder / "broken.docx").write_bytes(b"not a zip")
            (folder / "data.json").write_text("{}", encoding="utf-8")
            (folder / "old.doc").write_bytes(b"binary")

            result = run_script(ROUTER, str(folder), "--bundled-only")
            output = result.stdout + result.stderr
            self.assertEqual(result.returncode, 1, output)  # broken.docx fails
            self.assertIn("成功 3、已轉過略過 0、失敗 1", output)
            self.assertIn("不支援 2", output)
            self.assertIn("anydoc", output)
            self.assertNotIn("~$manual", output)
            out = root / "project_md"
            self.assertTrue(list((out / "manual_docx").glob("*_知識庫.md")))
            self.assertTrue(list((out / "sub" / "note_txt").glob("*_知識庫.md")))
            self.assertTrue(list((out / "paper_pdf").glob("*_知識庫.md")))

            rerun = run_script(ROUTER, str(folder), "--bundled-only")
            self.assertIn("已轉過略過 3", rerun.stdout + rerun.stderr)


class EpubTests(unittest.TestCase):
    def test_epub_keeps_chapter_text_and_drops_page_chrome(self) -> None:
        import ebooklib.epub as epub

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            book = epub.EpubBook()
            book.set_identifier("chrome-test")
            book.set_title("Chrome Test")
            book.set_language("zh-Hant")
            chapter = epub.EpubHtml(title="一", file_name="one.xhtml", lang="zh-Hant")
            chapter.content = (
                "<html><head><title>標頭文字</title><style>p{color:red}</style></head><body>"
                "<nav>導覽文字</nav><script>var leak = '腳本文字';</script>"
                "<h1>第一章 開始</h1><p>正文段落留下來。</p></body></html>")
            book.add_item(chapter)
            book.spine = [chapter]
            book.add_item(epub.EpubNcx())
            source = root / "chrome.epub"
            epub.write_epub(str(source), book)
            result = run_script(TEXT_CONVERTER, str(source), "-o", str(root / "out"))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            text = next((root / "out").glob("*_知識庫.md")).read_text(encoding="utf-8")
            self.assertIn("正文段落留下來", text)
            for chrome in ("標頭文字", "導覽文字", "腳本文字", "color:red"):
                self.assertNotIn(chrome, text)



class ChartSwitchTests(unittest.TestCase):
    """Chart-detection switches reach combined mode through the router; captions become headings."""

    def _pdf(self, root: Path, lines: int) -> Path:
        pdf = root / "report.pdf"
        doc = fitz.open()
        page = doc.new_page()
        page.insert_text((72, 60), "Quarterly review PAGE_TEXT " + "C" * 120)
        page.insert_text((72, 90), "Exhibit 3: Revenue by region")
        for index in range(lines):
            y = 130 + index * 3
            page.draw_line((72, y), (300, y))
        doc.save(pdf)
        doc.close()
        return pdf

    def _combined(self, pdf: Path, out: Path, *flags: str) -> tuple[str, dict]:
        result = run_script(ROUTER, "--bundled-only", "--output-mode", "combined", *flags,
                            str(pdf), "-o", str(out))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        markdown = next(out.glob("*_\u5b8c\u6574\u77e5\u8b58\u5eab.md")).read_text(encoding="utf-8")
        manifest = json.loads(next(out.glob("*_manifest.json")).read_text(encoding="utf-8"))
        return markdown, manifest

    def test_caption_line_becomes_heading(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            markdown, manifest = self._combined(self._pdf(Path(tmp), 30), Path(tmp) / "out")
            self.assertIn("### Exhibit 3: Revenue by region", markdown)
            self.assertGreaterEqual(manifest["visual_items"], 1)

    def test_no_vector_pages_skips_drawn_charts_and_caption_backfill(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            _, manifest = self._combined(self._pdf(Path(tmp), 30), Path(tmp) / "out", "--no-vector-pages")
            self.assertEqual(manifest["visual_items"], 0)

    def test_vector_threshold_is_forwarded(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pdf = self._pdf(root, 10)  # 10 drawn lines: under the default 25
            _, default = self._combined(pdf, root / "a")
            _, lowered = self._combined(pdf, root / "b", "--vector-threshold", "5")
            # Default: only the Exhibit caption pulls the page in. Lowered: the drawing itself does.
            self.assertEqual([item.get("via") for item in default["items"]], ["caption"])
            self.assertEqual(len(lowered["items"]), 1)
            self.assertNotEqual(lowered["items"][0].get("via"), "caption")


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_TESTS_TEST_DOC_TO_MD_PY_C55D405844

# doc-to-md/scripts/tests/test_ocr_workflow.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/tests/test_ocr_workflow.py")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/scripts/tests/test_ocr_workflow.py" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_TESTS_TEST_OCR_WORKFLOW_PY_29A37EBDD1'
"""Public-contract tests for OCR routing, immutable pages and portable packaging."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zipfile

import pymupdf as fitz

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
import ocr_review
import ocr_to_md
import doc_md_router
from validate_kb import inspect_markdown


class FakeEngine:
    def recognize(self, image):
        w, h = image.size
        return [{"text": "掃描測試文字，數量為 123。", "score": 1.0,
                 "box": [[w * .1, h * .1], [w * .8, h * .1], [w * .8, h * .15], [w * .1, h * .15]]}]


def fixture(path: Path):
    with fitz.open() as image_source:
        page = image_source.new_page()
        page.insert_text((72, 100), "掃描測試文字，數量為 123。", fontname="china-t", fontsize=20)
        raster = page.get_pixmap(matrix=fitz.Matrix(2, 2)).tobytes("png")
    with fitz.open() as doc:
        page = doc.new_page()
        page.insert_text((72, 72), "Native text page 2026.")
        scan = doc.new_page()
        scan.insert_image(scan.rect, stream=raster)
        doc.new_page()  # actual blank page
        doc.save(path)


class OCRContracts(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.pdf = self.root / "mixed.pdf"
        fixture(self.pdf)
        with patch.object(ocr_to_md, "version", return_value="test-engine"):
            self.md, self.manifest, ok = ocr_to_md.convert(self.pdf, self.root, engine=FakeEngine(), max_side=800)
        self.assertTrue(ok)

    def write(self, text):
        self.md.write_text(text, encoding="utf-8", newline="\n")

    def test_per_page_routing_and_draft_validation(self):
        data = json.loads(self.manifest.read_text())
        self.assertEqual([p["method"] for p in data["page_results"]], ["text", "ocr", "blank"])
        self.assertEqual([p["page"] for p in data["page_results"]], [1, 2, 3])
        issues, _ = inspect_markdown(self.md)
        self.assertTrue(issues)
        self.assertEqual(inspect_markdown(self.md, allow_incomplete=True)[0], [])

    def test_deleted_or_duplicate_pages_are_rejected_even_for_draft(self):
        text = self.md.read_text()
        self.write(text[:text.index("<!-- doc-md-page: 3 -->")])
        self.assertTrue(inspect_markdown(self.md, allow_incomplete=True)[0])
        self.write(text + text[text.index("<!-- doc-md-page: 2 -->"):text.index("<!-- doc-md-page: 3 -->")])
        self.assertTrue(inspect_markdown(self.md, allow_incomplete=True)[0])

    def test_locked_body_including_markdown_characters_is_exact(self):
        text = self.md.read_text()
        self.write(text.replace("Native text page 2026.", "# Native text page 2027."))
        self.assertTrue(inspect_markdown(self.md, allow_incomplete=True)[0])

    def test_deleted_metadata_and_baseline_are_rejected(self):
        text = self.md.read_text()
        self.write(text[text.index("<!-- doc-md-page: 1 -->"):])
        self.assertTrue(inspect_markdown(self.md, allow_incomplete=True)[0])
        self.write(text)
        baseline = self.md.parent / "review/original.md"
        baseline.write_text(baseline.read_text() + "tamper", encoding="utf-8")
        self.assertTrue(inspect_markdown(self.md, allow_incomplete=True)[0])

    def test_missing_image_and_changed_manifest_fail(self):
        image = self.md.parent / "assets/ocr/page_0002.jpg"
        image.unlink()
        self.assertTrue(inspect_markdown(self.md, allow_incomplete=True)[0])
        self.manifest.write_text(self.manifest.read_text() + " ")
        self.assertTrue(inspect_markdown(self.md, allow_incomplete=True)[0])

    def test_completion_is_bound_to_reviewed_content_and_portable(self):
        text = self.md.read_text()
        text = text.replace("<!-- 待校對：填寫本頁摘要、關鍵字，必要時看圖修正正文。 -->",
                            "> [!note] 章節摘要\n> **摘要**：本頁測試文字。\n> **關鍵字**：測試、文字")
        self.write(text)
        manifest, pages, state, _ = ocr_review.load_bundle(self.md)
        for page in pages:
            state["pages"][str(page["page"])] = {
                "note": "fixture reviewed", "image_viewed": True,
                "body_sha256": ocr_review.sha(page["body"].encode()),
                "notes_sha256": ocr_review.sha(page["notes"].encode()),
            }
        state["complete"] = True
        ocr_review.save_state(self.md, manifest, state)
        self.assertEqual(inspect_markdown(self.md)[0], [])
        result = subprocess.run([sys.executable, str(SCRIPTS / "package_kb.py"), str(self.md)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        archive = next(self.md.parent.glob("*.zip"))
        with zipfile.ZipFile(archive) as z:
            z.extractall(self.root / "moved")
        moved = next((self.root / "moved").glob("*/*.md"))
        self.assertEqual(inspect_markdown(moved)[0], [])
        self.write(text.replace("本頁測試文字", "事後改寫"))
        self.assertTrue(inspect_markdown(self.md)[0])

    def test_rerun_does_not_overwrite_first_run(self):
        self.write(self.md.read_text() + "human work")
        with patch.object(ocr_to_md, "version", return_value="test-engine"):
            second, _, _ = ocr_to_md.convert(self.pdf, self.root, engine=FakeEngine(), max_side=800)
        self.assertNotEqual(second.parent, self.md.parent)
        self.assertTrue(self.md.read_text().endswith("human work"))

    def test_invalid_page_selection_and_conflicting_flags(self):
        for spec in ("0", "3-1", "1-9", "oops"):
            with self.assertRaises(ValueError):
                ocr_to_md.choose_pages(spec, 3)
        result = subprocess.run([sys.executable, str(SCRIPTS / "doc_md_router.py"), str(self.pdf), "--ocr", "force", "--visual", "force"], capture_output=True)
        self.assertEqual(result.returncode, 2)

    def test_missing_optional_engine_falls_back_but_force_errors(self):
        for mode, expected in (("auto", 0), ("force", 2)):
            with patch.object(sys, "argv", ["doc-to-md", str(self.pdf), "--ocr", mode, "--bundled-only"]), \
                 patch.object(ocr_to_md, "engine_available", return_value=(False, "simulated unavailable")), \
                 patch.object(doc_md_router, "run", return_value=0) as run:
                self.assertEqual(doc_md_router.main(), expected)
                if mode == "auto":
                    self.assertTrue(any("vlm_prep.py" in x for x in run.call_args.args[0]))
                else:
                    run.assert_not_called()

    def test_reopen_requires_image_evidence_and_keeps_original(self):
        original = (self.md.parent / "review/original.md").read_bytes()
        result = subprocess.run([sys.executable, str(SCRIPTS / "ocr_review.py"), "reopen", str(self.md), "--page", "1", "--note", "source discrepancy"], capture_output=True)
        self.assertEqual(result.returncode, 2)
        result = subprocess.run([sys.executable, str(SCRIPTS / "ocr_review.py"), "reopen", str(self.md), "--page", "1", "--image-viewed", "--note", "source discrepancy"], capture_output=True)
        self.assertEqual(result.returncode, 0)
        self.write(self.md.read_text().replace("Native text page 2026.", "Corrected text 2026."))
        self.assertEqual(inspect_markdown(self.md, allow_incomplete=True)[0], [])
        self.assertEqual((self.md.parent / "review/original.md").read_bytes(), original)
        self.assertTrue(inspect_markdown(self.md)[0])

    def test_sparse_visible_number_is_not_classified_as_blank(self):
        with fitz.open() as source:
            page = source.new_page()
            page.insert_text((72, 72), "789", fontsize=8)
            raster = page.get_pixmap(matrix=fitz.Matrix(2, 2)).tobytes("png")
        pdf = self.root / "sparse.pdf"
        with fitz.open() as doc:
            page = doc.new_page()
            page.insert_image(page.rect, stream=raster)
            doc.save(pdf)
        with patch.object(ocr_to_md, "version", return_value="test-engine"):
            _, manifest, ok = ocr_to_md.convert(pdf, self.root, engine=FakeEngine(), max_side=800)
        self.assertTrue(ok)
        self.assertEqual(json.loads(manifest.read_text())["page_results"][0]["method"], "ocr")

    def test_parallel_columns_require_visual_reading_order_review(self):
        lines = []
        for y in (100, 150, 200):
            for x in (50, 550):
                lines.append({"text": "這是一行超過八個字的欄位文字。", "score": 1.0,
                              "box": [[x, y], [x + 350, y], [x + 350, y + 20], [x, y + 20]]})
        status, _, signals = ocr_to_md.suspicious(lines, None, 1000, 1400)
        self.assertEqual(status, "需看圖")
        self.assertTrue(signals["columns_hint"])

    def test_failure_cannot_be_approved_or_packaged(self):
        class Broken:
            def recognize(self, image):
                raise RuntimeError("simulated recognition failure")
        with patch.object(ocr_to_md, "version", return_value="test-engine"):
            md, _, ok = ocr_to_md.convert(self.pdf, self.root, engine=Broken(), max_side=800)
        self.assertFalse(ok)
        self.assertTrue(inspect_markdown(md, allow_incomplete=True)[0])


def row(img):
    return [img.getpixel((x, 0)) for x in range(img.width)]


class OCRInputColours(unittest.TestCase):
    """rapidocr 3.10.0 reads palette indices and CMYK ink as pixels; we convert first."""

    def test_palette_becomes_its_colours(self):
        from PIL import Image
        swatch = Image.new("P", (3, 1))
        swatch.putpalette([12, 34, 56, 250, 250, 250, 90, 160, 20])
        swatch.putdata([1, 0, 2])
        out = ocr_to_md.ocr_ready(swatch)
        self.assertEqual(out.mode, "RGB")
        self.assertEqual(row(out), [(250, 250, 250), (12, 34, 56), (90, 160, 20)])

    def test_transparent_palette_entry_is_white_paper(self):
        from PIL import Image
        ink = Image.new("P", (2, 1))
        ink.putpalette([40, 40, 40, 40, 40, 40])
        ink.putdata([1, 0])
        ink.info["transparency"] = 1
        self.assertEqual(row(ocr_to_md.ocr_ready(ink)), [(255, 255, 255), (40, 40, 40)])

    def test_cmyk_file_path_and_rgba_are_converted(self):
        from PIL import Image
        cmyk = Image.new("CMYK", (3, 1))
        cmyk.putdata([(0, 0, 0, 0), (0, 0, 0, 255), (0, 255, 255, 0)])
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "cmyk.tif"
            cmyk.save(path)
            out = ocr_to_md.ocr_ready(path)
        self.assertEqual(row(out), [(255, 255, 255), (0, 0, 0), (255, 0, 0)])
        rgba = Image.new("RGBA", (1, 1), (0, 0, 0, 0))
        self.assertEqual(row(ocr_to_md.ocr_ready(rgba)), [(255, 255, 255)])

    def test_rgb_and_gray_pass_through_untouched(self):
        from PIL import Image
        for mode in ("RGB", "L"):
            img = Image.new(mode, (2, 2))
            self.assertIs(ocr_to_md.ocr_ready(img), img)

    def test_gray_and_rgb_with_trns_colour_become_white_paper(self):
        from PIL import Image
        gray = Image.new("L", (2, 1))
        gray.putdata([200, 10])
        gray.info["transparency"] = 200
        self.assertEqual(row(ocr_to_md.ocr_ready(gray)), [(255, 255, 255), (10, 10, 10)])
        rgb = Image.new("RGB", (2, 1))
        rgb.putdata([(200, 0, 0), (10, 10, 10)])
        rgb.info["transparency"] = (200, 0, 0)
        self.assertEqual(row(ocr_to_md.ocr_ready(rgb)), [(255, 255, 255), (10, 10, 10)])

    def test_trns_survives_png_round_trip(self):
        from PIL import Image
        gray = Image.new("L", (2, 1))
        gray.putdata([200, 10])
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "gray_trns.png"
            gray.save(path, transparency=200)
            out = ocr_to_md.ocr_ready(path)
        self.assertEqual(row(out), [(255, 255, 255), (10, 10, 10)])

    def test_high_bit_gray_is_stretched_not_clipped_white(self):
        from PIL import Image
        cases = {"I;16": [0, 32768, 65535], "I": [-5, 35000, 70000], "F": [0.0, 0.5, 1.0]}
        for mode, values in cases.items():
            with self.subTest(mode=mode):
                img = Image.new(mode, (3, 1))
                img.putdata(values)
                out = ocr_to_md.ocr_ready(img)
                self.assertEqual(out.mode, "L")
                pixels = row(out)
                self.assertEqual(pixels[0], 0)
                self.assertEqual(pixels[2], 255)
                self.assertTrue(100 < pixels[1] < 160, pixels)

    def test_flat_high_bit_image_is_white(self):
        from PIL import Image
        out = ocr_to_md.ocr_ready(Image.new("I;16", (2, 2), 1234))
        self.assertEqual(out.mode, "L")
        self.assertEqual(out.getextrema(), (255, 255))

    def test_engine_converts_before_calling_rapidocr(self):
        from PIL import Image
        seen = []

        class Result:
            boxes = txts = scores = None

        engine = ocr_to_md.Engine.__new__(ocr_to_md.Engine)
        engine.engine = lambda image: seen.append(image.mode) or Result()
        self.assertEqual(engine.recognize(Image.new("CMYK", (4, 4))), [])
        self.assertEqual(seen, ["RGB"])

    def test_engine_does_not_shrink_below_max_side(self):
        import types
        captured = {}
        fake = types.ModuleType("rapidocr")
        fake.RapidOCR = lambda params: captured.update(params) or object()
        with TemporaryDirectory() as tmp, \
                patch.dict(sys.modules, {"rapidocr": fake}), \
                patch.dict("os.environ", {"AGENT_DATA_HOME": tmp}):
            ocr_to_md.Engine()
        self.assertGreaterEqual(captured["Global.max_side_len"], ocr_to_md.MAX_SIDE_RANGE[1])
        with self.assertRaises(ValueError):
            ocr_to_md.convert(Path("unused.pdf"), Path("."), max_side=ocr_to_md.MAX_SIDE_RANGE[1] + 1)


def scan_raster(lines, size=(600, 840)) -> bytes:
    """A page picture of real glyphs, as a scanner would hand it over."""
    with fitz.open() as source:
        page = source.new_page(width=size[0], height=size[1])
        y = 60
        for text in lines:
            page.insert_text((40, y), text, fontname="china-t", fontsize=28)
            y += 50
        return page.get_pixmap(matrix=fitz.Matrix(2, 2)).tobytes("png")


def private_use_layer():
    """A one-page PDF whose hidden text extracts as Private Use characters.

    Glyph names such as /uniE000 are what broken or symbol font encodings
    leave behind; PyMuPDF reports them as U+E000... instead of words.
    """
    doc = fitz.open()
    page = doc.new_page()
    font = doc.get_new_xref()
    names = " ".join(f"/uniE0{i:02X}" for i in range(10))
    doc.update_object(font, "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica "
                            f"/Encoding << /Type /Encoding /Differences [65 {names}] >> >>")
    doc.xref_set_key(page.xref, "Resources", f"<< /Font << /FX {font} 0 R >> >>")
    content = doc.get_new_xref()
    doc.update_object(content, "<< >>")
    codes = "".join(chr(65 + i % 10) for i in range(120))
    doc.update_stream(content, f"BT /FX 8 Tf 3 Tr 30 760 Td ({codes}) Tj ET".encode())
    doc.xref_set_key(page.xref, "Contents", f"{content} 0 R")
    return doc


class RecordingEngine:
    """Remembers every picture it is given and answers with fixed lines."""

    def __init__(self, text="掃描正文第一行", top=0.08):
        self.text, self.top, self.seen = text, top, []

    def recognize(self, image):
        self.seen.append(image.copy())
        w, h = image.size
        y = h * self.top
        return [{"text": self.text, "score": 1.0,
                 "box": [[w * .1, y], [w * .6, y], [w * .6, y + 20], [w * .1, y + 20]]}]


class SilentEngine:
    def recognize(self, image):
        return []


class NoCallEngine:
    def recognize(self, image):
        raise AssertionError("OCR should not run on this page")


PARAGRAPH = ("本研究調查國中學生的閱讀習慣，資料蒐集期間為二〇二六年九月至十一月，"
             "共發出問卷三百份，回收有效問卷二百八十份，回收率約百分之九十三。")


class OCRPageRoutes(unittest.TestCase):
    """Native text stays exact; only what the text layer lacks goes to OCR."""

    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def convert(self, pdf, engine, **kw):
        with patch.object(ocr_to_md, "version", return_value="test-engine"):
            return ocr_to_md.convert(pdf, self.root, engine=engine, max_side=800, **kw)

    @staticmethod
    def results(manifest):
        return json.loads(manifest.read_text(encoding="utf-8"))

    def test_text_page_keeps_native_text_and_reads_an_uncovered_picture(self):
        pdf = self.root / "same_page.pdf"
        with fitz.open() as doc:
            page = doc.new_page()
            page.insert_textbox(fitz.Rect(72, 60, 520, 200), PARAGRAPH, fontname="china-t", fontsize=14)
            page.insert_image(fitz.Rect(72, 260, 520, 480), stream=scan_raster(["樣本數 280 人"], (600, 300)))
            native = page.get_text("text").strip()
            doc.save(pdf)
        engine = RecordingEngine("樣本數 280 人", top=0.2)
        _, manifest, ok = self.convert(pdf, engine, two_pass=False)
        self.assertTrue(ok)
        record = self.results(manifest)["page_results"][0]
        self.assertEqual(record["method"], "mixed")
        self.assertEqual(record["status"], "需看圖")
        self.assertTrue(record["raw_text"].startswith(native), record["raw_text"])
        self.assertTrue(record["raw_text"].endswith("樣本數 280 人"))
        self.assertEqual(record["signals"]["image_regions"], 1)
        # Only the picture is read, not the whole page with its exact text.
        self.assertEqual(len(engine.seen), 1)
        page_px = ocr_to_md.render(fitz.open(pdf)[0], 800).size
        self.assertLess(engine.seen[0].width * engine.seen[0].height, page_px[0] * page_px[1] * 0.4)
        report = (manifest.parent / "報告.txt").read_text(encoding="utf-8")
        self.assertIn("圖中文字接在原生文字後面", report)

    def test_picture_whose_words_are_already_in_the_text_layer_is_not_reread(self):
        pdf = self.root / "covered.pdf"
        with fitz.open() as doc:
            page = doc.new_page()
            page.insert_image(page.rect, stream=scan_raster(["舊掃描"]))
            page.insert_textbox(fitz.Rect(60, 100, 540, 400), PARAGRAPH * 2, fontname="china-t",
                                fontsize=12, render_mode=3)
            doc.save(pdf)
        _, manifest, ok = self.convert(pdf, NoCallEngine())
        self.assertTrue(ok)
        record = self.results(manifest)["page_results"][0]
        self.assertEqual(record["method"], "text")

    def test_scan_page_keeps_visible_digital_text_exactly_and_hides_it_from_ocr(self):
        for rotation in (0, 90):
            with self.subTest(rotation=rotation):
                pdf = self.root / f"stamp_{rotation}.pdf"
                with fitz.open() as doc:
                    page = doc.new_page()
                    page.insert_image(page.rect, stream=scan_raster(["第一章 資料整理", "每週閱讀時數"]))
                    page.insert_text((380, 820), "Il1O0 p.3", fontsize=14)
                    stamp = page.search_for("Il1O0 p.3")[0]
                    page.set_rotation(rotation)
                    doc.save(pdf)
                engine = RecordingEngine()
                _, manifest, ok = self.convert(pdf, engine, two_pass=False)
                self.assertTrue(ok)
                record = self.results(manifest)["page_results"][0]
                self.assertEqual(record["method"], "ocr")
                self.assertEqual(record["native_lines"], ["Il1O0 p.3"])
                lines = record["raw_text"].split("\n")
                self.assertIn("Il1O0 p.3", lines)
                self.assertIn("掃描正文第一行", lines)
                if rotation == 0:
                    self.assertEqual(lines, ["掃描正文第一行", "Il1O0 p.3"])
                with fitz.open(pdf) as doc:
                    page = doc[0]
                    scale = engine.seen[0].width / page.rect.width
                    area = stamp * page.rotation_matrix
                    box = tuple(round(v * scale) for v in (area.x0, area.y0, area.x1, area.y1))
                saved = ocr_to_md.ocr_ready(manifest.parent / record["image"]).convert("L")
                self.assertLess(saved.crop(box).getextrema()[0], 128, "the stamp is visible in the page image")
                self.assertEqual(engine.seen[0].convert("L").crop(box).getextrema(), (255, 255),
                                 "the stamp is masked before OCR")

    def test_layer_usable_spots_broken_encodings_only(self):
        self.assertTrue(ocr_to_md.layer_usable(""))
        self.assertTrue(ocr_to_md.layer_usable(PARAGRAPH))
        self.assertTrue(ocr_to_md.layer_usable(" " + PARAGRAPH))  # one symbol-font bullet
        self.assertFalse(ocr_to_md.layer_usable("" * 20 + "abc"))
        self.assertFalse(ocr_to_md.layer_usable("�" * 30 + "正常"))

    def test_unusable_text_layer_is_routed_to_ocr_and_dropped(self):
        pdf = self.root / "garbled.pdf"
        with fitz.open() as doc:
            page = doc.new_page()
            page.insert_image(page.rect, stream=scan_raster(["期末報告摘要"]))
            page.show_pdf_page(page.rect, private_use_layer(), 0)
            doc.save(pdf)
        self.assertEqual(ocr_to_md.scan_pages(pdf), [1])
        _, manifest, ok = self.convert(pdf, RecordingEngine("期末報告摘要"), two_pass=False)
        self.assertTrue(ok)
        record = self.results(manifest)["page_results"][0]
        self.assertEqual(record["method"], "ocr")
        self.assertTrue(record["signals"]["unusable_text_layer"])
        self.assertEqual(record["raw_text"], "期末報告摘要")
        self.assertNotIn("native_lines", record)

    def photo_pdf(self, name, extra_text_page=False):
        from PIL import Image
        noise = Image.effect_noise((200, 200), 40).convert("RGB")
        png = self.root / f"{name}.png"
        noise.save(png)
        pdf = self.root / f"{name}.pdf"
        with fitz.open() as doc:
            if extra_text_page:
                doc.new_page().insert_text((72, 72), "Native text page 2026.")
            doc.new_page().insert_image(fitz.Rect(0, 0, 595, 842), filename=str(png))
            doc.save(pdf)
        return pdf

    def test_run_without_any_text_fails_and_cannot_be_approved_or_packaged(self):
        md, manifest, ok = self.convert(self.photo_pdf("photo"), SilentEngine())
        self.assertFalse(ok)
        data = self.results(manifest)
        self.assertTrue(data["error"])
        self.assertTrue(data["page_results"][0]["signals"]["no_text_found"])
        self.assertTrue(inspect_markdown(md, allow_incomplete=True)[0])
        result = subprocess.run([sys.executable, str(SCRIPTS / "ocr_review.py"), "approve", str(md),
                                 "--page", "1", "--image-viewed", "--note", "looked"], capture_output=True)
        self.assertEqual(result.returncode, 2)
        report = (manifest.parent / "報告.txt").read_text(encoding="utf-8")
        self.assertIn("沒有抽到文字", report)
        self.assertNotIn("頁面要看圖", report)  # no rescan advice for a run that failed outright

    def test_failed_run_is_not_announced_as_done(self):
        import io
        from contextlib import redirect_stdout
        pdf = self.photo_pdf("cli")
        out = io.StringIO()
        with patch.object(sys, "argv", ["ocr_to_md.py", str(pdf), "-o", str(self.root)]), \
                patch.object(ocr_to_md, "convert", return_value=(pdf, pdf, False)), redirect_stdout(out):
            self.assertEqual(ocr_to_md.main(), 1)
        self.assertNotIn("[DONE]", out.getvalue())
        self.assertIn("[FAIL]", out.getvalue())

    def test_blank_only_selection_also_fails(self):
        pdf = self.root / "blank.pdf"
        with fitz.open() as doc:
            doc.new_page()
            doc.save(pdf)
        _, manifest, ok = self.convert(pdf, NoCallEngine())
        self.assertFalse(ok)
        self.assertTrue(self.results(manifest)["error"])

    def test_one_photo_page_in_a_text_document_is_flagged_not_failed(self):
        md, manifest, ok = self.convert(self.photo_pdf("album", extra_text_page=True), SilentEngine())
        self.assertTrue(ok)
        data = self.results(manifest)
        self.assertFalse(data["error"])
        photo = data["page_results"][1]
        self.assertEqual(photo["status"], "需看圖")
        self.assertTrue(photo["signals"]["no_text_found"])
        self.assertIn("沒有辨識出任何文字", (manifest.parent / "報告.txt").read_text(encoding="utf-8"))
        self.assertEqual(inspect_markdown(md, allow_incomplete=True)[0], [])


class ModelIntegrity(unittest.TestCase):
    """RapidOCR checks a cached model before reuse but not a fresh download."""

    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "det.onnx").write_bytes(b"detector weights")
        (self.root / "old_unused.onnx").write_bytes(b"left over from an older release")
        self.table = {"det.onnx": {ocr_review.sha(b"detector weights")}}

    def test_known_model_is_checked_and_unknown_file_ignored(self):
        with patch.object(ocr_to_md, "model_table", return_value=self.table):
            checked = ocr_to_md.verify_models(self.root)
        self.assertEqual(checked, [{"file": "det.onnx", "sha256": ocr_review.sha(b"detector weights")}])

    def test_changed_model_is_refused(self):
        (self.root / "det.onnx").write_bytes(b"tampered weights")
        with patch.object(ocr_to_md, "model_table", return_value=self.table), \
                self.assertRaises(RuntimeError):
            ocr_to_md.verify_models(self.root)

    def test_missing_table_checks_nothing(self):
        with patch.object(ocr_to_md, "model_table", return_value={}):
            self.assertEqual(ocr_to_md.verify_models(self.root), [])

    def test_installed_rapidocr_table_is_readable(self):
        try:
            import rapidocr  # noqa: F401
        except ImportError:
            self.skipTest("rapidocr not installed")
        table = ocr_to_md.model_table()
        self.assertTrue(table)
        for digests in table.values():
            self.assertTrue(all(len(d) == 64 for d in digests))

    def test_engine_records_verified_models_and_doctor_reports_mismatch(self):
        import io
        import types
        from contextlib import redirect_stdout
        fake = types.ModuleType("rapidocr")
        fake.RapidOCR = lambda params: object()
        models = self.root / "doc-to-md" / "ocr-models"
        models.mkdir(parents=True)
        (models / "det.onnx").write_bytes(b"detector weights")
        with patch.dict(sys.modules, {"rapidocr": fake}), \
                patch.dict("os.environ", {"AGENT_DATA_HOME": str(self.root)}), \
                patch.object(ocr_to_md, "model_table", return_value=self.table):
            engine = ocr_to_md.Engine()
            self.assertEqual([m["file"] for m in engine.models], ["det.onnx"])
            (models / "det.onnx").write_bytes(b"tampered weights")
            out = io.StringIO()
            with patch.object(ocr_to_md, "engine_available", return_value=(True, "")), redirect_stdout(out):
                code = ocr_to_md.doctor()
        self.assertEqual(code, 2)
        self.assertIn("MODEL_SHA256=mismatch", out.getvalue())


class RouterMaxSide(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.pdf = Path(self.tmp.name) / "scan.pdf"
        fixture(self.pdf)

    def test_max_side_reaches_ocr_only_with_force(self):
        with patch.object(sys, "argv", ["doc-to-md", str(self.pdf), "--ocr", "force", "--max-side", "3200", "--bundled-only"]), \
                patch.object(ocr_to_md, "engine_available", return_value=(True, "")), \
                patch.object(doc_md_router, "run", return_value=0) as run:
            self.assertEqual(doc_md_router.main(), 0)
        cmd = run.call_args.args[0]
        self.assertEqual(cmd[cmd.index("--max-side") + 1], "3200")
        result = subprocess.run([sys.executable, str(SCRIPTS / "doc_md_router.py"), str(self.pdf),
                                 "--max-side", "3200"], capture_output=True)
        self.assertEqual(result.returncode, 2)


class ReviewLoadAdvice(unittest.TestCase):
    @staticmethod
    def page(status: str, method: str = "ocr", **signals) -> dict:
        return {"status": status, "method": method, "signals": signals}

    def test_low_share_gives_no_advice(self) -> None:
        records = [self.page("未見疑點")] * 8 + [self.page("需看圖", flagged_ratio=0.6)] * 2
        self.assertEqual(ocr_to_md.review_load_advice(records), "")

    def test_unclear_scan_suggests_rescanning(self) -> None:
        records = [self.page("未見疑點")] * 4 + [self.page("需看圖", flagged_ratio=0.6)] * 6
        self.assertIn("重掃", ocr_to_md.review_load_advice(records))

    def test_tables_and_columns_are_not_blamed_on_the_scan(self) -> None:
        records = ([self.page("未見疑點")] * 4 + [self.page("需看圖", grid_hint=True)] * 4
                   + [self.page("需看圖", "text")] * 2)
        advice = ocr_to_md.review_load_advice(records)
        self.assertIn("不是掃描品質問題", advice)
        self.assertNotIn("重掃", advice)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_TESTS_TEST_OCR_WORKFLOW_PY_29A37EBDD1

test -f "{{SYNC_ROOT}}/skills/doc-to-md/SKILL.md" && echo "doc-to-md installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
