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
- 用 pip 安裝 `scripts/requirements.txt` 列出的套件（負責 PDF、EPUB、HTML 解析、編碼偵測、簡繁轉換、影像與 Word）。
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
- 「幫我校對這份書稿，出一份勘誤清單」
- 「對方交了新版，看有沒有照勘誤改」

後兩句走**校對模式**（和轉檔是兩件事）：不動原檔；分三趟看（字詞、讀者、版面）；每一條勘誤都有位置、原文、改法與理由，分成「一定要改／建議改／作者自己決定」，你逐條確認過才交給對方。對方交回新版時，用下面這支逐條標「有改／沒改／改錯／找不到原文」，它不改任何輸入檔：

```bash
python3 "{{SYNC_ROOT}}/skills/doc-to-md/scripts/proofread_recheck.py" <勘誤清單.md> --old <舊版.md> --new <新版.md>
```

完整做法在內嵌的 `references/proofread-rounds.md`。把文字改得自然是 Item 42 `speak-human-tw` 的事，逐字稿校對是 Item 33 `audio-to-md`，這裡不做。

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
bash "{{SYNC_ROOT}}/skills/doc-to-md/scripts/install.sh" --with-ocr

doc-to-md "scan.pdf" -o "100_Todo/projects/doc-to-md/scan/"
doc-to-md "mixed.pdf" -o "<out>" --output-mode combined
doc-to-md "scan.pdf" -o "<out>" --ocr force --pages 1-5
doc-to-md "scan.pdf" -o "<out>" --ocr off
```

第一行適用 Mac／Linux，首次需要網路下載依賴與公開模型；文件不會上傳給 OCR 服務。Windows 改在命令提示字元執行同目錄的 `install.bat --with-ocr`。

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

### 2026-11-30 更新：圖表偵測開關與英文圖表標題（doc-to-md 1.8.2）

- 自動分流（`doc-to-md`）與合併模式（`--output-mode combined`）也能調整向量圖表偵測：`--vector-threshold N`（一頁畫了 N 條以上向量線條就整頁存圖，預設 25，漏抓時調低到 20）、`--no-vector-pages`（只抽內嵌圖片）、`--raw-figures`（內嵌圖片照原檔取出）。以前只有直接跑 `vlm_prep.py` 才能用。
- 合併輸出裡，以編號開頭的短行（`Exhibit 3`、`Figure 2.1`、`Table 4`、`圖 3`、`表二`）會變成 `###` 小標，沒有「第X章」的英文報告也有大綱。
- 看圖規則補一句：`✅ 已檢視` 只代表這次真的開過那張圖，憑內文或記憶寫的不算。

### 2026-11-30 改寫：與上游逐字相同的段落清零（doc-to-md 1.8.3）

- 早期整合 vlm-to-md、doc-vlm-to-md 時沿用的程式與文件全部用自己的寫法重寫，功能、旗標、輸出檔名與格式不變；改寫前後用 30 多種輸入實跑比對，產出相同。
- `install.bat` 開頭在切換 UTF-8 之前只留英文，避免繁中 Windows 的 Big5 主控台讀錯換行。

### 2026-11-30 新增：選檔視窗與拖拉（doc-to-md 1.9.0）

- 不想打指令的人可以雙擊 `scripts/doc_md_gui.command`（Mac）或 `scripts/doc_md_gui.bat`（Windows）：選檔案或整個資料夾（也可以直接拖進視窗），勾 OCR、單一圖文檔、保留原文用字、重轉已轉過的檔案與輸出位置，按「開始轉檔」。視窗交給 `doc_md_router.py` 轉檔，結果和命令列相同；跑完可以打開輸出資料夾，第二階段仍交給 Agent。
- 拖拉靠 `tkinterdnd2`：安裝程式會用選配步驟一起裝好（`scripts/requirements-dnd.txt`），裝不起來也不影響安裝，按鈕選檔照常可用。Mac 的轉換器 venv 沒有 Tk 時，安裝程式會另建只給視窗用的 `~/.codex/doc-to-md/gui-venv`。
- 既有安裝要重跑一次 `install.sh`（Windows：`install.bat`）才會裝上拖拉功能。

### 2026-11-30 更新：圖片本機辨識、多頁 TIFF、摘要不改正文（doc-to-md 1.10.0）

- 多頁 TIFF 以前在看圖流程只會被當成一張圖，第 2 頁以後沒有警告就不見了；現在每一頁拆成一張圖。動態 GIF 只取第一格，待解讀檔會寫明。
- 截圖、照片、多頁 TIFF 加 `--ocr force` 就在本機辨識文字，不送雲端模型看圖、不花 token；圖片資料夾逐張辨識，文件資料夾批次裡的圖片也一樣。圖表、示意圖仍走看圖流程。
- `--ocr always`：舊掃描 PDF 的文字層字形正常、內容卻錯時，每頁都不採用文字層、整頁重新辨識；原本的文字層留在 manifest，結果不同的頁標「請檢查」。
- 一般兩欄頁會排成先左欄再右欄，標「請檢查」並提醒對照原圖；表格與混合版面維持原順序、標「需看圖」。
- 文字知識庫轉檔時在 frontmatter 記下正文指紋（`body_sha256`、`body_lines`）；`validate_kb.py`、`package_kb.py` 發現摘要框以外的文字被改過就停下，確定要改正文才加 `--accept-body-changes`。
- 選檔視窗的 OCR 選項改成「自動判斷／一定要本機 OCR／文字層也重新辨識／不用 OCR」。既有安裝要重跑一次 `install.sh --with-ocr`（Windows：`install.bat --with-ocr`）。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`doc-to-md`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- doc-to-md ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "doc-to-md：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "doc-to-md：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/doc-to-md"
lazypack_backup=""
lazypack_shipped='SKILL.md
references/combined-routing-guide.md
references/full-usage.md
references/installer-readme.md
references/ocr-workflow.md
references/proofread-rounds.md
references/usage-guide.md
references/vlm-design-notes.md
references/vlm-usage-guide.md
scripts/combined_kb.py
scripts/doc_md_gui.bat
scripts/doc_md_gui.command
scripts/doc_md_gui.py
scripts/doc_md_router.py
scripts/doc_to_md.py
scripts/install.bat
scripts/install.sh
scripts/ocr_review.py
scripts/ocr_to_md.py
scripts/package_kb.py
scripts/proofread_recheck.py
scripts/requirements-dnd.txt
scripts/requirements-ocr.txt
scripts/requirements.txt
scripts/tests/fixtures/README.md
scripts/tests/fixtures/recheck-handbook-errata.md
scripts/tests/fixtures/recheck-handbook-new.md
scripts/tests/fixtures/recheck-handbook-old.md
scripts/tests/test_doc_to_md.py
scripts/tests/test_ocr_vertical.py
scripts/tests/test_ocr_workflow.py
scripts/tests/test_proofread_recheck.py
scripts/validate_kb.py
scripts/vlm_prep.py'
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
    printf '%s\n' "doc-to-md：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/doc-to-md.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "doc-to-md：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/doc-to-md.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "doc-to-md：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "doc-to-md：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "doc-to-md：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/doc-to-md"
# doc-to-md/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/SKILL.md" <<'AGENT_LAZYPACK_DOC_TO_MD_SKILL_MD_0E95F5A366'
---
name: doc-to-md
description: "要把 PDF、EPUB、Word／Office、掃描檔、截圖、圖片或資料夾轉成 Markdown，或校對長文件、書稿、出勘誤清單、複查新版時使用；含本機 OCR。"
metadata:
  version: "1.11.5"
  last-updated: "2026-12-30"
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
- `ocr_to_md.py` handles scanned/mixed PDFs, and with `--ocr force` also
  screenshots, photos and multi-page TIFFs, with optional local RapidOCR;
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
  broken image links, unsafe local image paths, and text knowledge bases whose
  body changed after conversion (`doc_to_md.py` stamps `body_sha256`).
- `package_kb.py` packages a final visual knowledge base Markdown file together
  with its sibling `assets/` folder after strict validation.
- `proofread_recheck.py` belongs to the proofreading mode below, not to
  conversion: it checks an errata list against a returned version.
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
  When the router runs under a Python without RapidOCR, it switches the OCR
  step to the fixed venv by itself, or prints the install step.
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

## Proofreading Mode — Long Documents, Errata Lists, Rechecking a New Version

When the user asks to proofread a long document or manuscript (「幫我校對這份長文件／
書稿／講義」「出勘誤清單」), or to check whether a returned version took the
corrections (「對方交了新版，看有沒有照改」), read
[`references/proofread-rounds.md`](references/proofread-rounds.md) and follow it
instead of Steps 2–4. Convert the file with Step 1 first so there is text with
page markers to quote from. The fixed rules: never edit the source file; three
separate passes (wording, reader, layout); every erratum carries position,
original, correction and reason; the list is split into 一定要改／建議改／作者自己決定
and goes to the other party only after the user confirmed it line by line. When
a new version comes back, run
`python3 scripts/proofread_recheck.py <勘誤清單.md> --old <舊版.md> --new <新版.md>`;
it marks each erratum 有改／沒改／改錯／找不到原文 (plus 判斷不了 when no `--old` is given) and changes no input file.
Rewriting prose to sound natural is `speak-human-tw`; transcript proofreading is
`audio-to-md`; checking OCR output against page images stays in
`references/ocr-workflow.md`.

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
| Images, screenshots, image folders | `vlm_prep.py` (look at the image) or `doc_md_router.py --ocr force` (local OCR) | Local OCR keeps the picture on this computer |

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
- Image file, or a folder holding only images: run `vlm_prep.py`, which hands
  each picture to the assistant's own image reading (a cloud model). A
  multi-page TIFF is split into one image per page; an animated GIF, WebP or
  PNG keeps only its first frame and the scaffold says so. A picture that
  would not show as OCR sees it is saved as an upright 8-bit PNG instead of
  copied: a single TIFF or BMP (Claude's image reader rejects both), a photo
  with an EXIF rotation, transparency (put on paper), CMYK, and 16-bit grey
  (viewers show only its high byte; a plain conversion clips it to white). If
  that conversion fails, the original is copied with a note and the rest of
  the folder carries on.
- With `--ocr force` (or `always`) an image, an image folder, or the images in a
  document-folder batch go to local OCR instead: nothing is uploaded and no
  tokens are spent. Prefer this for screenshots and photos of text that show
  personal data; keep the vision route for charts, diagrams and photos whose
  meaning is not in their text.
- Folder holding documents: batch. Every PDF/EPUB/TXT/DOCX underneath is routed
  on its own into `<output>/<relative folder>/<file stem>_<extension>/`. Without
  `-o` the output is a sibling folder `<folder>_md`, so a rerun never reads its
  own results. A file whose output folder already has content is skipped; add
  `--overwrite` to redo it (the text converter backs up the old knowledge base
  first). Images in a document folder are skipped unless `--ocr force` or
  `always` sends them to local OCR; other Office files and unknown formats are
  listed as skipped; hidden files and `~$` Office lock files are ignored.
- Old scanned PDF whose text layer looks normal but holds wrong words:
  `--ocr always` re-reads every selected page and ignores the layer. The old
  layer stays in the manifest (`replaced_text_layer`); a page whose new reading
  differs from it is marked 請檢查.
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

### Picker window for people who do not use a terminal

`scripts/doc_md_gui.command` (macOS) and `scripts/doc_md_gui.bat` (Windows) open
a small window instead of a command line. The user picks files or a whole
folder, chooses OCR (自動判斷／一定要本機 OCR／文字層也重新辨識／不用 OCR; pictures
go to local OCR only with the second or third choice), whether PDFs become one
page-adjacent file, whether to keep the original wording, whether already
converted files in a folder are redone, and where output goes, then presses
「開始轉檔」. The window calls `doc_md_router.py` with the same flags the command
line uses, streams its log, and offers 「打開輸出資料夾」 at the end; Phase 2 still
belongs to the agent.

- It needs a Python with Tk. The macOS launcher tries the converter venv, the
  uv-managed 3.12, `python-tools-python`, then `/usr/bin/python3`; Windows uses
  the venv's `pythonw.exe` (python.org builds include Tk).
- Drag and drop: the installers add `tkinterdnd2` (`scripts/requirements-dnd.txt`,
  an optional step that never fails the install), so files or folders can be
  dropped on the window's drop zone, list or log. On macOS, when the converter
  venv has no Tk (for example a Homebrew Python), `install.sh` builds a small
  `~/.codex/doc-to-md/gui-venv` from a Tk-capable Python just for the window, and
  the launcher picks it first. Without the package the buttons still work.
- Agent adapters (Codex, Claude, AntiGravity alike): when the user asks for a
  window, open it for them on macOS with `open "<skill>/scripts/doc_md_gui.command"`;
  on Windows ask them to double-click `doc_md_gui.bat`. For your own runs keep
  using the router. `python3 scripts/doc_md_gui.py --plan [options] <paths>`
  prints the exact commands the window would run, and `--check` reports Tk,
  drag-and-drop and runtime status.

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
tables, columns and pictures. A plain two-column page (every line on one side
of the middle, both columns side by side, mostly prose lines) is put in reading
order, left column then right, and marked 請檢查 with a note to confirm the
order; tables and mixed layouts keep the engine's order and stay 需看圖.
RapidOCR silently drops a line it framed but returned no characters for; its
default model has no Hangul, Cyrillic or Arabic, so such lines used to vanish
from pages marked 未見疑點. A detector-only pass now catches them: the page is
需看圖, the report names how many, and the manifest lists their pixel boxes as
`unread_boxes` (a logo or very blurred text can show up there too). A line
that keeps its Latin words but loses a foreign word is flagged in two ways:
`gap-in-line` when a double space or a space at either end is left
(`TOTAL  1,000 WON`), and `ink-not-read` when the line's box still holds ink
that no recognised character accounts for (`Invoice رقم 5521` read as
`Invoice 5521` at confidence 1.0). Either way the page is at least 請檢查 and
the report quotes the line. Symbols the model does not know (○, □, ※) are
flagged the same way. Still not caught, and the page can come out 未見疑點 and
locked: a foreign word read as wrong letters with high confidence; one lost
character close to its neighbours, in Chinese text or at the end of a line too
(`王○明` read as `王明`, `30㎡` as `30`, `AB합CD` as `ABCD`), so compare masked
names and units with the picture; and lines too faint or blurred to be framed at
all. The extra pass
costs about 0.5 s per 2400 px page on this Mac: about half again on a
near-empty page, a quarter on ten lines, a tenth on a full page.
A PDF text layer with Arabic or Hebrew words is not trusted either: extraction
swaps joined letters and moves numbers within the line, so the OCR route marks
that page 需看圖 and the text route prints `[WARN]` with the page numbers.
If no selected page yields any text, the run exits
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
| `--ocr auto\|force\|always\|off` | Auto-select local OCR; require it (PDF or images, nothing uploaded); require it and also re-read text-layer pages; or keep existing VLM behavior |
| `--pages 1-5,8` | OCR page subset (PDF or multi-page TIFF); requires `--ocr force` or `always` |
| `--single-pass` | Skip the scale-comparison pass; requires `--ocr force` or `always` |
| `--max-side 3200` | OCR page-image long side (default 2400, 600–5000) for small print; requires `--ocr force` or `always` |
| `--overwrite` | Folder batch: redo files that already have output |

**Supported formats:** `.pdf` `.epub` `.txt` `.docx` plus images
(`.png`, `.jpg`, `.jpeg`, `.webp`, `.bmp`, `.tif`, `.tiff`, `.gif`), image
folders, and folders of documents. Local files only: a `file://` address on
this computer is read as the path it names; a `file://` address on another
machine, any web address and any address that cannot be parsed stop with
exit 2 and a request to copy the file here first. Nothing is downloaded, and
the message leaves out everything after `?` or `#` (signed links keep their
keys there) and everything before the last `@` (logins).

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
- 摘要與關鍵字是自己寫的：中文和英文字、數字之間留一個半形空白（「第 3 章談 Habit Loop」），全形標點旁邊不留；轉出來的正文照來源，不替它補空白，勘誤清單也不把來源沒留空白列成錯
- Do NOT change any other content — only replace the placeholder lines inside the callout,
  and keep every line of the callout starting with `>`. The converter stamped the
  body (`body_sha256`, `body_lines` in the frontmatter); `validate_kb.py` and
  `package_kb.py` stop when anything outside the summary boxes changed. Only when
  the user asked for a body correction, rerun them with `--accept-body-changes`
  and say which lines changed.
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
| `[WARN]` 由右到左的文字 (Arabic, Hebrew) | Rerun with `--ocr off --visual force --vlm-mode pages` and correct those pages from the page images; neither local OCR nor `anydoc` reads them reliably |
| `OCR_DEPENDENCIES=missing` although RapidOCR is installed | A package it needs (OpenCV, Shapely…) is missing or broken; the next line names it. Rerun `scripts/install.sh --with-ocr`. Until then `--ocr auto` uses the visual route |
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
| `scripts/ocr_to_md.py` | Optional local OCR for scanned or mixed PDFs and, with `--ocr force`, pictures. |
| `scripts/ocr_review.py` | Page-by-page review record for OCR drafts. |
| `scripts/combined_kb.py` | Creates one page-adjacent PDF Markdown plus a JSON manifest. |
| `scripts/validate_kb.py` | Rejects unfinished placeholders, broken links, and unsafe image paths. |
| `scripts/package_kb.py` | Strictly validates, then atomically packages Markdown and referenced assets. |

## Default Decision Rules

1. EPUB or TXT runs the text converter only.
2. An image or image folder runs visual preprocessing and requires an Agent
   image-reading pass.
3. A PDF with scanned pages goes to local OCR when it is installed; otherwise a
   low-text-density PDF renders full pages for the visual pass.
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

| 碰到的情形 | 背後原因 | 怎麼解決 |
| :-- | :-- | :-- |
| 出現「Python 3.10+ required」 | 電腦上的 Python 版本太舊 | Mac 先執行 `brew install uv` 再重跑安裝器；也可以到 python.org 裝最新版 |
| Windows 跳出「已保護您的電腦」 | 被 Windows SmartScreen 攔下 | 先按「其他資訊」，再按「仍要執行」 |
| 出現「No module named fitz」 | 相依套件沒裝完整 | 把安裝程式重跑一次 |
| 轉出來的字是亂碼 | OpenCC 簡繁轉換出錯 | 加上 `--no-convert-chinese` |
| 顯示「0 sections detected」 | 這本書的標題格式比較特殊 | 照樣能用，只是不會切出章節 |
| AI 助手說檔案太大 | 超出 context 上限 | 拆段處理，做法見上方說明 |
| EPUB 的章節是空的 | 有 DRM 保護 | 要先解除 DRM |
| PDF 裡只有圖片、沒有文字 | 這是掃描版 PDF | 改走 router 的 OCR／VLM 路線，細節見 [OCR 工作流](ocr-workflow.md) |
| AI 助手沒有自己開始轉 | skill 入口或本機 runtime 沒裝好 | 檢查 `{{SYNC_ROOT}}/skills/doc-to-md`、當前 Agent 的原生入口，以及 `~/.codex/doc-to-md/doc-to-md --help` 能否執行 |
| Windows 找不到 Python | 安裝 Python 時沒勾 PATH | 重新安裝 Python，並勾選「Add Python to PATH」 |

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

> 把 PDF、EPUB、TXT 整理成乾淨的 Markdown 知識庫，章節摘要再交給 AI 助手自動補上。

---

## 安裝：整台電腦只要做一次，大約兩分鐘

### 第一步：解開安裝包

找到下載好的 `doc-to-md-安裝包.zip`，雙擊解壓縮，放在哪個資料夾都可以。

### 第二步：跑安裝程式

**Mac**

1. 按 `⌘ + 空白鍵` 叫出搜尋框，輸入 `Terminal` 後按 Enter，打開終端機。
2. 先打 `bash` 再補一個空格（空格不能少），接著從 Finder 把 `install.sh` 拖進終端機視窗，路徑會自動填好，最後按 Enter：

```
bash {{SYNC_ROOT}}/skills/doc-to-md/scripts/install.sh
```

> 路徑不必自己打，用拖的最不容易出錯。

**Windows**

打開剛解壓出來的資料夾，**雙擊 `install.bat`**，它就會自己開始安裝。

> 如果畫面跳出「Windows 已保護您的電腦」，先按「其他資訊」，再按「仍要執行」。

安裝程式會依序替你做完這幾件事：

- 確認電腦上的 Python 版本夠新
- 另外建一個獨立的虛擬環境，不會動到電腦裡其他程式
- 裝好需要的全部套件
- 最後檢查安裝結果是否正常

**畫面顯示「找不到 Python 3.10+」時**

Mac 上最省事的做法是先執行 `brew install uv`，安裝程式會自動改用 uv 管理的 Python 3.12。不想裝 uv 的話，照下面做：

1. 安裝程式會自己幫你打開 Python 的下載網頁。
2. 下載並安裝最新版 Python（網頁上那顆大大的黃色按鈕）。
3. **Windows 使用者安裝時一定要勾選「Add Python to PATH」。**
4. 裝完以後，**把 Terminal 或命令提示字元整個關掉再重新打開**。
5. 重新執行一次安裝程式。

### 第三步：讓三個 Agent 共用同一份 skill

1. 用 LazyPack 安裝時，完整的 package 會放在 `{{SYNC_ROOT}}/skills/doc-to-md`。
2. 執行 Item 16 的 chezmoi bootstrap，替 Codex、Claude、AntiGravity 建好各自的原生 skills 入口。
3. 三個 Agent 都重新開啟，確認每一個都讀得到 `doc-to-md`。
4. 如果手上是單獨下載的 `skill.zip`，先解壓到共享主版本的位置，再套用 Item 16；不要三個 Agent 各自維護一份 package。

---

## 怎麼使用

### 做法 A：直接請 AI 助手轉（建議）

在 Codex、Claude 或 AntiGravity 的對話框輸入：

**Mac：**
```
幫我把這個 PDF 轉成 Markdown：{{HOME}}/Desktop/書名.pdf
```

**Windows：**
```
幫我把這個 PDF 轉成 Markdown：C:\Users\你的名字\Desktop\書名.pdf
```

接下來 AI 助手會自己依序：

1. 呼叫轉換腳本
2. 讀進轉好的 Markdown
3. 替每一章補上摘要與關鍵字
4. 把完成的知識庫存檔

### 做法 B：自己在終端機下指令

**Mac：**
```bash
doc-to-md ~/Desktop/書名.pdf -o ~/Desktop/
doc-to-md ~/Desktop/書名.pdf -o ~/Desktop/ --output-mode combined
```

**Windows（PowerShell 或命令提示字元都可以）：**
```
%USERPROFILE%\.codex\doc-to-md\doc-to-md.bat --auto C:\Users\你的名字\Desktop\書名.pdf -o C:\Users\你的名字\Desktop\
```

轉好之後，把產生的 `.md` 檔交給 AI 助手，請它把摘要補齊。

---

## 轉出來長什麼樣子

下面是一份轉換結果的開頭：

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

## 常見狀況

| 遇到的狀況 | 處理方式 |
| :-- | :-- |
| 安裝時提示「Python 版本太舊」 | Mac 先執行 `brew install uv`，或到 python.org 裝最新版 Python，裝好後重開 Terminal 再試。原本那個舊版 venv 會在重跑安裝程式時自動重建 |
| Windows 跳出「已保護您的電腦」 | 先按「其他資訊」，再按「仍要執行」 |
| AI 助手說找不到轉換器 | 先確認安裝程式真的跑過；Mac 試 `~/.codex/doc-to-md/doc-to-md --help`，Windows 試 `%USERPROFILE%\.codex\doc-to-md\doc-to-md.bat --help` |
| 轉出來的字是亂碼 | 加上 `--no-convert-chinese` 重轉一次 |
| PDF 其實是掃描的圖片 | 交給 doc-to-md 的自動分流處理；本機 OCR 的安裝與校對請看 [OCR 工作流](ocr-workflow.md) |
| EPUB 的章節內容是空的 | 檔案可能有 DRM 保護，要先解除 |
| Windows 裝了 Python 卻還是找不到 | 檢查安裝時有沒有勾「Add Python to PATH」，沒勾就重新安裝一次 |
| 打包時提示知識庫還沒完成 | 先把章節摘要和圖像解讀補完；只有交付草稿時才加 `--allow-incomplete` |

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

共享 skill 也要一起拿掉的話，刪除 `{{SYNC_ROOT}}/skills/doc-to-md` 之後，用 Item 16 重建三個 Agent 的入口；本機的 converter runtime 則可以另外決定要留還是要刪。

## Agent Execution Notes

- **Codex**：經 `{{CODEX_HOME}}/skills` 這個原生入口載入；sandbox 必須授權來源檔與輸出資料夾。
- **Claude**：經 `{{CLAUDE_HOME}}/skills` 這個原生入口載入；有 terminal 就直接呼叫固定的 converter，沒有的話先由共享 launcher 產出 Markdown。
- **AntiGravity**：經 `{{GEMINI_CONFIG}}/skills` 這個原生入口載入；一般可以透過本機 shell 呼叫同一個 converter。
- **共同驗證**：三個入口都要解析到 `{{SYNC_ROOT}}/skills`，`doc-to-md --help` 的輸出裡要有 `--output-mode`，而且 `~/.codex/doc-to-md/doc-to-md-validate --help` 能成功執行。`~/.codex` 只是沿用下來的共享 runtime 實體路徑，並不表示只限 Codex 使用。

---

## 技術資訊（老師參考用）

| 項目 | Mac | Windows |
| :-- | :-- | :-- |
| 安裝位置 | `~/.codex/doc-to-md/` | `%USERPROFILE%\.codex\doc-to-md\` |
| 虛擬環境 | `~/.codex/doc-to-md/venv/` | `%USERPROFILE%\.codex\doc-to-md\venv\` |
| 啟動器 | `~/.codex/doc-to-md/doc-to-md`（bash） | `%USERPROFILE%\.codex\doc-to-md\doc-to-md.bat` |
| Python 需求 | 3.10 以上（有 uv 時自動用 3.12） | 3.10 以上 |
| 套件依賴 | 一律以 `scripts/requirements.txt` 為準，涵蓋 PDF 解析、EPUB、HTML 解析、編碼偵測、簡繁轉換、Word 與影像處理 | 同左 |
| 支援格式 | PDF、EPUB、TXT、Word（.docx）、圖片與圖片資料夾 | 同左 |
| 輸出格式 | 圖文分離，或 PDF 專用的單一 page-adjacent Markdown，外加 manifest 與 assets | 同左 |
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
doc-to-md "screenshot.png" -o "<out>" --ocr force
doc-to-md "old-scan.pdf" -o "<out>" --ocr always
```

依賴採安裝當下最新相容版本。首次暖機會下載公開模型到本機 `$AGENT_DATA_HOME/doc-to-md/ocr-models/`（未設定時位於 `~/.local/share/agent-tools/`）；文件不會傳給 OCR 服務。暖機完成後可離線辨識。

輸入只收本機檔案。指向這台電腦的 `file://`（含 `file://localhost/`）會換成它指的路徑照常轉；指向其他電腦的 `file://主機/…`、其他網址、以及解析不了的網址，router 與 `ocr_to_md.py` 都直接停下（結束代碼 2、不印 traceback），請你先複製到這台電腦。訊息只照原字串印出協定、主機與路徑：`?`、`#` 之後的參數不印（有時效的下載連結把存取權杖放在那裡），最後一個 `@` 之前的部分換成「…」（`帳號:密碼@`；密碼裡有 `/` 時一般解析會把它當成主機，所以不靠解析結果）；解析不了的網址只印「協定://（無法解析的網址）」。工具不替你下載，也就碰不到 RapidOCR 自己抓網址圖片時的壓縮解碼與連線錯誤問題。

模型授權：用到的三個模型檔（PP-OCRv6 偵測與辨識、文字方向分類）由 RapidOCR 從它公布的來源下載，來自 PaddleOCR 官方模型，授權是 Apache-2.0，商業與非商業用途都允許，本機辨識沒有問題（2026-12-20 依 RapidOCR 的模型授權說明核對）。本技能與 LazyPack 都不附帶模型檔；哪天改成隨包附帶，要一起放 Apache-2.0 授權全文與「轉自 PaddleOCR 官方模型」的出處說明。

模型檔每次載入引擎後都會核對 SHA-256，對照的是已安裝 RapidOCR 自帶的模型表，所以升級後跟著新表走，不在這裡寫死某一版。RapidOCR 只檢查已存在的快取檔，重新下載的檔案它不檢查，這一步補上；雜湊不符就停止並說明要刪哪個檔重抓。RapidOCR 3.10.0 起改成用到哪個模型才下載、載入哪個，所以引擎一建好就先拿一張空白小圖把三個模型都用過一次，再核對雜湊：這樣當次才下載的檔案也核對得到，下載失敗也會在第一頁之前就停下（2026-12-27 之前核對跑在下載前面，當次下載的檔案沒有核對到）。核對結果寫進 manifest 的 `engine_models` 和 `報告.txt`。

不需要另外裝由右到左文字的套件（`python-bidi`）：RapidOCR 只有改用它的阿拉伯文模型時才要，本工具固定用預設模型。

## 圖片也能在本機辨識

截圖、照片、多頁 TIFF 加 `--ocr force` 就走這裡，不交給雲端模型看圖、也不花 token；有個資的截圖優先用這條。圖片會先包成每頁一張圖的 PDF 再進同一套流程，所以頁圖、校對紀錄和鎖定規則都一樣。多頁 TIFF 每頁一頁，可配 `--pages`；動態 GIF、WebP、PNG 只辨識第一格。高度超過寬度 3 倍的長圖（例如手機長截圖）會切成每段最多 2 倍寬高的幾頁，切點優先選整列同色的空白處；不切的話頁圖依長邊縮放，1170×12000 的截圖會縮到 234 px 寬、字看不清。切了之後 `--pages` 算的是切出來的頁。這兩種情況 `報告.txt` 與 manifest 的 `source_notes` 都會寫明。橫向的超寬圖不切，字太小時先自己裁成幾張。進引擎前每張圖都先整理成白底 8 位元：手機照片依 EXIF 方向轉正（不轉的話每行字讀得出來，但行序上下顛倒，還常被判成未見疑點）、帶透明的灰階或彩色圖疊在白紙上（緊貼透明處的實心筆畫偏亮時改用黑紙，免得透明底的白字消失、整頁被判空白；淡淡的半透明底不算。「實心」是不透明度達到整張最高值的四分之三、最多算到一半不透明；最不透明的像素只有極少數、而且是零散的點（任何 5×5 範圍內不到 5 顆）時，算最高值先略過它們，所以半透明的字照樣算筆畫，幾顆比字更不透明的雜點不會決定紙色；連成筆畫的就算字，例如半透明深色底板上一個小小的白色數字，仍然用黑紙。實心筆畫之外，如果還有另一種明暗、比較透明（不透明度 64 以上）、沒有貼著實心筆畫（所以不是它的陰影、光暈或底板）、粗細像字而不是一塊色塊的筆畫，就改用灰紙，兩邊都讀得到：例如實心白色標題配半透明深色內文，或不透明的亮色標誌旁邊有半透明深色字；實心筆畫偏亮時用淺灰，偏暗時用深灰。仍有的限制：不透明度相同的亮字與暗字同時貼著透明處時，照輪廓多的那一方選紙，另一方會看不見（例如透明底上不透明的白色大卡片配少量黑字）；貼著實心筆畫的另一種明暗的半透明字會被當成陰影。這兩種圖改走看圖流程）、16 位元灰階依整張的最暗到最亮拉成 0–255，但先略過最亮與最暗的極少數像素（直接轉換會把 255 以上全變白；一個 65535 的熱點也不會讓整張變黑）。TIFF 一律先讀進記憶體再解碼：Pillow 13 直接從檔案讀未壓縮、帶 5–8 方向標記的灰階 TIFF 會把像素攪亂。圖表、示意圖這類意思不在文字裡的圖，仍然走看圖流程（不加 `--ocr force`）。圖片資料夾會逐張辨識，文件資料夾批次裡的圖片也一樣。

RapidOCR 自己處理這些輸入的情況（把圖直接交給引擎、不經上面的整理；2026-12-13 用同一批自製圖核對）：RapidOCR 3.10.0 對 CMYK 的 JPG 和帶透明色的 palette PNG 都讀到 0 行、也不報錯；3.10.1 起這兩種引擎自己讀得到。但 3.10.1 對「不透明度 127 的深色字加一顆不透明度 128 的白點」（或加幾顆實心白點）讀到 0 行，經過上面的整理則讀得到。所以不論裝的是哪一版，進引擎前的整理都保留。

圖片讀不進來時，在建立任何輸出之前就停止，結束代碼 1，訊息都帶檔名：

| 訊息 | 意思 | 怎麼辦 |
| :-- | :-- | :-- |
| `讀不出圖片 <檔名>（檔案損壞、不完整或不是圖片）` | 檔案開不了，或開得了但像素解到一半就斷（下載或複製沒完成的檔常見）；副檔名是圖片、內容不是圖片也算 | 重新下載或重新匯出，再跑一次 |
| `圖片 <檔名> 的像素數超過 Pillow 的安全上限，沒有讀取；請先縮小或裁切` | 像素數超過 Pillow 預設提醒門檻的兩倍，Pillow 拒絕解碼 | 先縮小或裁成幾張 |

像素數超過提醒門檻但還沒到拒讀上限的大圖照樣讀，不會失敗：畫面印一行 `[OCR] <檔名>：這張圖有 寬×高 像素，超過 Pillow 的提醒門檻…照樣讀取`，同一句寫進 `報告.txt` 與 manifest 的 `source_notes`；Pillow 原本印在 stderr 的英文 `DecompressionBombWarning` 已關掉，改成這一行。看圖流程也一樣：大圖印一行提示後照常處理，超過上限的圖只附原檔並印出原因。

## 文字層也重新辨識

舊掃描 PDF 的文字層有時字形正常、內容卻是錯的，路由偵測不到。這時用 `--ocr always`（直接跑 `ocr_to_md.py` 是 `--ignore-text-layer`）：每個選取頁都不採用文字層、整頁重新辨識。原本的文字層存在 manifest 的 `replaced_text_layer`，新結果和它不同的頁標 `請檢查`，`報告.txt` 會註明「和原文字層不同」；完全相同就照常分流。這會讓原本精確的數位文字也經過 OCR，只在確定文字層有問題時用。

## 頁圖大小

頁圖長邊預設 2400 px，可設 600～5000。小字、密集表格可以調高（例如 3200）；經 `doc-to-md` 時和 `--pages`、`--single-pass` 一樣要加 `--ocr force`，避免在非 OCR 路線被默默忽略。引擎設定已關掉 RapidOCR 自己縮到 2000 px 的預設，雙尺寸比對才有意義。

Mac／Linux 的腳本 Python 為 `~/.codex/doc-to-md/venv/bin/python3`；Windows 為 `%USERPROFILE%\.codex\doc-to-md\venv\Scripts\python.exe`。下列 `<python>` 和 `<scripts>` 分別指這個固定 Python 和同層的已安裝腳本目錄。

```bash
<python> <scripts>/ocr_to_md.py --doctor
<python> <scripts>/ocr_to_md.py --doctor --warmup
```

`--doctor` 查依賴並核對已下載模型的 SHA-256（`MODEL_SHA256=ok`；還沒暖機時是 `not-checked`，不符時結束代碼 2），`--warmup` 才預載模型（第一次會下載）、核對剛載入的檔案，再測試辨識。查依賴時會真的載入 RapidOCR 的主類別，它底下的 OpenCV、Shapely、OmegaConf 等少一個都算 `OCR_DEPENDENCIES=missing`，並印出缺哪一個（只 `import rapidocr` 看不出來）。沒有 OCR 依賴或依賴壞掉時，自動模式保留既有 VLM 路線；強制 OCR 模式報錯。明確視覺覆寫優先於自動 OCR，與強制 OCR 同時指定則拒絕，避免默默忽略參數。

## 轉換與檔案契約

每次執行建立獨立的 `<文件名>_ocr_<時間>_<識別碼>/`，保留以前的校對成果。

- `*_知識庫.md` 或 `*_完整知識庫.md`：依來源頁排列的草稿，圖像相鄰而非精確依 PDF 座標放置。
- `*_manifest.json`：來源雜湊、引擎與 onnxruntime 版本、模型雜湊、頁碼、處理方法、原始 OCR 行、保留的原生行、信心分數、可疑行與讀不出字的區塊（`unread_boxes`）；整份失敗時 `error` 寫明原因。產生後不改寫。
- `review/original.md`：原始比較副本，不可修改。
- `review/review.json`：助手透過校對 CLI 更新的確認紀錄；與 manifest 分開。
- `assets/ocr/`：各頁來源影像，讓需要複查的頁有依據；保存影像不代表已讓 AI 看過。
- `報告.txt`：每頁結果、保留幾行原生文字、圖片區辨識、讀不到字的頁、讀不出字的區塊、模型核對與錯誤。

原始 OCR 保留在 manifest；預設正文僅用 OpenCC `s2t` 轉換字形，不套用台灣詞彙替換，避免把原稿的「文件」「保存」改成其他詞。需逐字保留辨識字形時加 `--no-convert-chinese`。轉換字形不表示已校對正確。

每頁分開判斷，原則是「文字層有的字照原樣用，只把它沒有的部分交給 OCR」：

- **文字層頁**（方法 `text`）直接擷取。若頁上有文字層沒涵蓋的圖片（面積至少佔頁面 2%，圖內的文字層少於 40 字），只把那幾塊圖交給 OCR，送進去前先把原生文字塗白，避免重讀；方法記為 `mixed`。圖中文字接在原生文字後面，實際位置要看圖調整，所以這種頁一律 `需看圖`。
- **掃描頁**（方法 `ocr`；大圖蓋住半頁以上而文字層不到 80 字，或完全沒有文字層）以兩種尺寸辨識。頁上看得見的數位文字（頁碼、戳記、頁首）原樣保留、不經 OCR，否則 I／l／1、O／0 這類字會被猜錯；這些行列在 manifest 的 `native_lines`，依高度插進 OCR 行之間。看不見的舊 OCR 文字層不保留，整頁重新辨識。
- **兩欄頁**：辨識引擎是一列一列讀，兩欄頁會左右交錯。每一行都落在頁面中線的同一側、兩邊各至少三行、兩欄高度大半重疊、而且多數是長句（不是表格的短格子）時，才排成先左欄再右欄，標 `請檢查` 並註明要對照原圖確認順序（`signals.columns_reordered`）。有跨欄標題、表格或混合版面的頁維持引擎順序、標 `需看圖`。
- **由右到左的文字層**（阿拉伯文、希伯來文等）：從 PDF 抽出來的字序不可靠，連寫字母會前後對調（`السلام` 變成 `السالم`），同一行的數字和英文會換位置（2026-12-27 用 Chrome 與 LibreOffice 產生的 PDF 實測，`anydoc` 與 `pdftotext` 也有同類問題）。文字層頁或掃描頁保留的原生行只要有這種字，就標 `需看圖`、不鎖定（`signals.rtl_text`）；不走 OCR 的文字路線改在畫面印 `[WARN]` 與頁碼。本機 OCR 也不認得阿拉伯文，這種頁用 `--ocr off --visual force --vlm-mode pages` 看圖校正。
- **亂碼文字層**：兩成以上是替代字元（U+FFFD）、私用區或控制字元時，路由會把整份 PDF 送進 OCR，該頁丟掉文字層、整頁辨識（`signals.unusable_text_layer`）。字形正常但內容錯的舊文字層偵測不到，靠 `需看圖` 頁的看圖校對把關。

**讀不出字的區塊**：RapidOCR 框到一行字、辨識卻回空字串（或信心低於它內建的 0.5）時，會把這行整個丟掉，結果裡看不出來。預設的 PP-OCRv6 模型認得中文、英文、日文與拉丁字母語言，不認得韓文、俄文（西里爾字母）與阿拉伯文，這幾種行會整行消失，頁面還可能判成未見疑點而鎖定（2026-12-20 實測）。所以第一輪辨識後再跑一次只偵測、不辨識，沒有對上任何結果行的框記在 manifest 的 `unread_boxes`（頁圖像素座標）與 `signals.unread_regions`，該頁一律 `需看圖`，報告寫明幾處、要看圖補字；標誌、圖案或糊得厲害的字也可能被框到，看圖確認即可。比對用每一行自己的四角框，不用外接矩形，掃描歪幾度時相鄰行才不會互相蓋到。這一步每頁固定多約 0.5 秒（2400 px 頁圖，這台 Mac 實測）：幾乎空白的頁約多五成、十行左右約多兩成半、滿版文字約多一成。

同一行裡夾著讀不出的外文時，英數字通常還在：外文在中間時字中間空出兩格以上（`TOTAL 합계 1,000 WON` 讀成 `TOTAL  1,000 WON`），在行首或行尾時那一端多一格空白（讀成 ` TOTAL 21,000 WON`），這兩種行都標 `gap-in-line`，該頁至少 `請檢查`，報告直接引用那一行（正文前面插了原生行時行號會對不上，所以不寫行號）。

外文也可能整個消失、連空格都沒留下，信心還是 1.0（`Invoice رقم 5521` 讀成 `Invoice 5521`、`本頁 합계` 讀成 `本頁`），所以另外比對筆畫：向 RapidOCR 要每個字的位置，行框裡有筆畫、離最近一個讀出來的字超過 0.7 個行高，就標 `ink-not-read`，處理方式和 `gap-in-line` 相同。2026-12-27 用合成圖量：整行都讀對的行，筆畫離字最遠 0.64 個行高，沒有誤標；128 行夾了七種外文的行，舊規則標出 88 行，加上這一項是 118 行。中文頁掉了 `※` 這類符號也標得出來。底線、點線、雜點這種矮於行高五分之一的筆畫不算，貼著行框的上下框線與外框左右邊也不算（加框或上下劃線的 320 行裡誤標 3 行），所以只掉一個句點或破折號看不出來。同一行裡顏色淺很多的字也算筆畫（淺藍、灰、粉紅的外文 32 行都標得出來；七種畫質下 168 行讀對的文字沒有誤標）。拿不到字的位置，或字太小、太淡的行沒有做這項檢查，報告會寫有幾行（`signals.ink_unchecked`）。

因漏字被標（上面兩種）、信心仍在 0.9 以上的行，不算進決定 `需看圖` 與「建議重掃」的比例（manifest 的 `unclear_ratio`；`flagged_ratio` 仍算全部被標的行），這種頁也不會被說成掃描模糊；信心低於 0.9 的照樣算；沒有空缺、只有沒讀到的筆畫，又同時有低信心或兩次辨識不一致的行也照樣算（外文多半被讀成了錯字）。一般文字、表格、左右對齊段落與中文段首縮排實測都沒有連續空格或首尾空白；模型不認得的項目符號（○、●、□、☐、▪、✔、◎ 等）會在行首或行尾留下一格空白，所以這類清單也會被標，看圖確認只是符號即可。外文被讀成別的字母而信心仍高（`σύνολο` 讀成 `σvoλo`），或只掉一個緊鄰其他字的字時抓不到，頁面可能照樣判 `未見疑點` 並鎖定：`AB합CD` 讀成 `ABCD`、`30㎡` 讀成 `30`、`王○明` 讀成 `王明`（信心都約 1.0，2026-12-27 實測）。遮過的姓名、單位與符號重要時，要對照頁圖。太淡或太模糊、偵測器根本沒框到的行，這一步也抓不到。希伯來文、泰文、希臘文會被讀成錯字，靠信心門檻標出來。整份都讀不出字時，失敗訊息會提到可能是模型不支援的文字或字太糊。需看圖的頁很多時，只有讀不出字或有空缺的頁其餘各行都讀得清楚、也不是表格或分欄頁，報告才說是語言問題；其餘行也模糊時，照樣建議 300 DPI 重掃。混合頁（文字層頁裡另辨識的圖片區）也算這兩個比例，圖片模糊時不會被說成語言問題。

掃描與圖片區都用行級信心、雙尺寸差異與版面線索分流。`未見疑點`、`文字層`、`空白頁`的正文先鎖定；`請檢查`與`需看圖`需要對照來源影像。這是啟發式分流，沒有疑點仍可能有錯。

**失敗政策**：頁碼格式錯、0、範圍反向或超出頁數，在建立輸出前就報錯。所有選取頁都抽不到文字（照片、手寫、太淡或全是空白頁）時整份失敗：結束代碼 1，manifest 的 `error` 寫明原因，`ocr_review.py` 不能確認，驗證與打包（含 `--allow-incomplete`）都拒絕；這類檔案改走 `--ocr off` 的看圖流程。沒有文字是因為頁面轉換失敗時，`error` 改寫第一個失敗原因，先排除再重跑。只有某一頁讀不到字（例如文件裡的照片頁）不會讓整份失敗，報告標出「沒有辨識出任何文字」，看圖後在註記區說明該頁是什麼。

**直排頁**：行框多數高大於寬（至少 3 個、占兩字以上行框的一半）時視為直排，行序改成由右到左、同一欄由上到下；上下兩段的版面先上段再下段（只看長欄的高度重疊來分段，單獨一條長框併入最近的段），落在欄區內的短框（簽名、印章旁的字）照位置插入，欄區外的橫排字（圖說、頁碼）接在最後。該頁一律不鎖定，報告的該頁備註與結尾總結句都會點名直排頁（manifest `signals.vertical_text`、`vertical_reordered`、`vertical_bands`）。直排與橫排混排、超過兩段，或直排框只占三到五成（這時不重排）時，備註寫「這一頁是直排，行序可能不對，請對照原圖」（`vertical_unsure`）。2027-01-01 用 1923 年期刊三頁與兩張手寫稿實測，重排後首行回到最右一欄；段內有插圖或欄高參差很大的版面仍可能排錯。

**繁體頁不再簡轉繁**：一頁裡「轉成簡體會變的字」比「轉成繁體會變的字」多，就當作已是繁體、整頁不轉，避免「余致力」被改成「餘致力」這類一字對多字的誤改；頁中夾的簡體字（手寫稿常見）照原樣保留，備註會寫明（`signals.kept_traditional`）。簡體頁照舊轉換。

**換直譯器**：`doc_md_router.py` 在沒有 RapidOCR 的 Python（例如共用的 `python-tools-python`）下執行時，會試 `~/.codex/doc-to-md/venv` 的直譯器，能載入引擎就改用它跑 OCR 並印出一行 `[ROUTE]`；找不到才報錯並寫出安裝步驟。不會自動安裝任何東西。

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

# doc-to-md/references/proofread-rounds.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/references/proofread-rounds.md")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/references/proofread-rounds.md" <<'AGENT_LAZYPACK_DOC_TO_MD_REFERENCES_PROOFREAD_ROUNDS_MD_CE69B3F97B'
# 長文件校對：三輪分角度、勘誤清單、對新版複查

使用者說「幫我校對這份長文件／書稿／講義」「出一份勘誤」「對方交了新版，看有沒有照改」時讀這份。長文件指一次看不完、要交給別人修改的稿子：書稿、講義、手冊、對外報告、排版後的 PDF。

不走這裡的：

- 把一段文字改得自然、去掉機器腔：`speak-human-tw`（那是改寫，這裡不改寫）。
- 錄音逐字稿的校稿：`audio-to-md` 的 Phase 2。
- 掃描檔辨識結果對照頁圖校正：`references/ocr-workflow.md`。
- 一兩頁的短文：直接在對話裡看，不必開三輪。

整件事有四條不變的規矩：

1. **不改原檔。** 產出是另一份勘誤清單；稿子由作者或排版的人改。
2. **每條勘誤都指得到位置、看得到原文、有改法、有原因。** 少一樣對方就得回頭問。
3. **分三類交出去**：一定要改／建議改／作者自己決定。不把語氣偏好和錯字混在同一堆。
4. **使用者逐條確認後才給對方。** 清單是替使用者出的，寄出屬於對外發送（`core-rules.md`〈不可逆操作邊界〉C 級）。

## 0. 先交檢查計畫

動手前用幾行告訴使用者，等他點頭：

- 這份稿子是什麼、給誰看、對方要的是哪一種回饋（只抓錯，還是也要內容建議）。
- 三輪各看什麼（見下表）、哪一輪分給誰。
- 現場限制：印刷是不是單色、版面能不能動、頁數能不能增減、哪些寫法是作者刻意的（口語、自創詞、特定譯名）。這些 Agent 不會自己知道，沒問就會出一堆作者不會採納的條目。
- 清單會存在哪裡。

## 1. 準備可以比對的文字

- PDF、Word 先用本技能轉成 Markdown。要頁碼就用 `--output-mode combined` 或本機 OCR 路線，輸出裡每頁前面有 `<!-- source-page: N -->` 或 `<!-- doc-md-page: N -->` 標記；純文字路線（EPUB、TXT、沒有圖的 PDF）不帶頁碼，位置改寫「章節＋那一段開頭幾個字」。
- 印刷頁碼和 PDF 頁碼常常不一樣（前面有封面、目錄）。兩種都寫，例如「PDF 15／印 3」；只知道一種就標明是哪一種。
- 版面那一輪要看頁面長相，不是看轉出來的文字：用 `vlm-to-md --mode pages` 把頁面轉成圖再看。
- 稿子裡有個資、客戶資料或未公開的數字時先走 `deid`。它預設不留對照表，校出來的修改要自己對回原稿再寫進清單，不拿去識別化的版本當成品；要自動換回真名時改走 `deid` 的〈可還原流程〉。
- 轉出來的 Markdown 留著，檔名帶版次（`書名_v1.md`）。對方回新版時要拿它當「舊版」。

## 2. 三輪各看一個角度

一個 Agent 一口氣看完會漏：同一份稿子每次看到的問題不一樣，而且三種問題要用三種讀法。每一輪只管自己的角度，看到別輪的問題不處理。

| 輪 | 讀法 | 抓什麼 | 不抓什麼 |
| :-- | :-- | :-- | :-- |
| 文字 | 逐句讀，不管意思通不通 | 錯別字、漏字、多字、標點、全形半形混用、數字與單位寫法、同一個詞前後寫法不一 | 語氣、結構 |
| 讀者 | 當成第一次讀這本的人，一章一章讀 | 前後說法矛盾、跳步驟、重複講、名詞沒解釋就用、圖表編號與內文對不上、內文提到卻找不到的章節 | 錯字 |
| 版面 | 看頁面圖，不讀內容 | 標題掉在頁尾、段落或表格被切壞、圖和它的說明分在兩頁、頁眉頁碼錯、字被圖蓋住、目錄頁碼和實際不合 | 用字 |

- 最好三輪交給三個不同的 Agent 或三個新對話，彼此不看對方的結果；做法照 `core-rules.md`〈三 Agent 相容性契約〉的命令列互調，模型照〈跨環境與腳本執行一致性規範〉。只有一個 Agent 時也分三次跑，每次只給那一輪的說明。
- 稿子很長時照章節切，每輪每章一份，不把整本塞進一次回覆。
- 「同一個詞寫法不一」用搜尋數，不用印象：每種寫法各出現幾次寫進原因欄（例如「冷萃 17 次、冰滴 2 次」），建議統一成多數或作者指定的那個。

## 3. 每條勘誤寫什麼

三輪都輸出同一種 Markdown 表，欄名固定，`scripts/proofread_recheck.py` 就是讀這張表：

```markdown
| 編號 | 位置 | 類型 | 原文 | 改法 | 原因 |
| :-- | :-- | :-- | :-- | :-- | :-- |
| 1 | PDF 15／印 3 | 多字 | 烘豆的的確需要 | 烘豆的確需要 | 多一個「的」 |
| 2 | PDF 15／印 3 | 漏字 | 研究顯，淺焙 | 研究顯示，淺焙 | 漏「示」 |
| 3 | PDF 16／印 4 | 語氣 | 共進 12 公斤。 | （刪除） | 進貨量對讀者沒有用 |
| 4 | PDF 16／印 4 | 版面 |  | 圖 2 移到本段後面 | 圖和說明隔了一頁 |
```

- **位置**：頁碼或章節，寫到對方翻得到。
- **類型**：漏字、多字、錯別字、標點、用詞不一致、邏輯、重複、缺漏、圖表標籤、版面……照實寫，不必硬湊分類。
- **原文**：從稿子照抄，連標點一起，不憑記憶重打。抄到「全文只對得到這一處」的長度，通常要帶前後幾個字；只抄「的的」這種兩三個字，複查時會對到別處。
- **改法**：整段寫出改完的樣子，不寫「把第二個的刪掉」這種指令。整句刪掉寫 `（刪除）`。
- **原因**：一句話。對方不同意時看這一欄就能判斷。
- 純版面的條目沒有原文可抄時，原文欄留空；複查程式會標「略過」，由人看頁面確認。
- 儲存格裡要寫直線時寫成 `\|`，要換行寫 `<br>`。

也可以用 JSON（給程式產生清單時用）：一個陣列，每筆有 `original`、`suggestion`，可加 `id`、`where`、`category`、`kind`、`reason`；整句刪除寫 `"delete": true`。欄名也接受上表的中文。

## 4. 合併、分三類、排優先

三輪的表合成一份：

1. **去重**：同一處被兩輪抓到的留一條，原因併在一起。三輪重疊通常不多，重疊很多代表各輪沒有守住自己的角度。
2. **分三類**，各一張表，上面用標題寫類別（複查程式會把標題當成類別）：
   - `## 一定要改`：確定的錯。錯字、漏字、數字或事實前後不符、圖表編號錯、連結或頁碼指錯。
   - `## 建議改`：改了比較好，不改也不算錯。用詞統一、重複的段落、拗口的句子。
   - `## 作者自己決定`：牽涉語氣、風格、內容取捨，或可能是作者刻意的寫法。
   拿不準放哪一類時往後放，不往前放。
3. **排優先**：每一類裡面，影響讀者理解或會印出去改不回來的排前面（事實與數字 → 會誤導的錯字 → 圖表與版面 → 其餘）；同等級的照頁碼排，對方才能順著改。
4. **使用者複核**：把清單給使用者逐條看。他會刪掉一些（常見是作者刻意的寫法），刪掉的不必爭。確認完重新編號，存成 `<書名>_勘誤_v1.md`，和轉出來的 `書名_v1.md` 放一起。
5. 使用者同意後才整理成給對方的版本。別人交來請你回饋的檔案也照同一套做。

## 5. 對方交回新版：逐條複查

新版一樣先轉成 Markdown（`書名_v2.md`），然後：

```bash
python3 scripts/proofread_recheck.py "<書名>_勘誤_v1.md" \
  --old "<書名>_v1.md" --new "<書名>_v2.md" --out "<書名>_複查_v2.md"
```

每條會標成：

| 結果 | 意思 | 接下來 |
| :-- | :-- | :-- |
| 有改 | 那個位置已經是清單建議的寫法 | 不用再提 |
| 沒改 | 那個位置還是原文 | 「一定要改」的再提一次；其餘先問使用者要不要再提 |
| 改錯 | 原文不見了，但換上的不是建議的寫法；或那一處的前後文整段變了 | 看「新版現在的寫法」欄。作者可能有更好的改法，也可能改出新的錯，由人判斷 |
| 找不到原文 | 清單抄的原文在舊版對不到 | 多半是清單抄錯或抄的是別的版本，回頭核對那一條 |
| 判斷不了 | 只在沒給舊版時出現：原文不見了，但改法不到 4 個字（別處出現也對得到），或新版另有一處很像原文、只差一兩個字 | 補上 `--old` 重跑；沒有舊版就人看那一處 |
| 略過 | 沒有原文（版面條目）、原文和改法相同，或那一列的欄數比表頭多（儲存格裡的 `\|` 沒跳脫，說明欄會寫第幾行） | 人看頁面確認；欄數不對的在那個直線前補上反斜線再跑 |

- 最後一行是給程式讀的：`RESULT fixed=… unchanged=… wrong=… not_found=… unsure=… skipped=… total=…`。加 `--strict` 時，只要有沒改、改錯、找不到原文、判斷不了的條目，或有欄數不對而沒比的列，就以 1 結束；`--json` 改輸出 JSON。
- 比對會把全形半形當成相同、忽略所有空白與換行，也不把頁碼標記、HTML 註解、圖片行算進內文；PDF 每一頁重複出現的頁首頁尾（每頁文字的第一行或最後一行、至少兩頁相同的短行，例如章名，以及單獨一行的頁碼）也先濾掉，所以跨行、跨頁的句子對得到。清單要改的剛好就是頁首頁尾時，那一條會改用沒濾掉的全文比。定位時先用長的前後文（兩邊夾，再來是「原文或改法加一邊的長前後文」），最後才用 3 個字的前後文去猜；猜到的位置既不是原文也不是改法、而改法其實已經出現在新版（原文一處都不剩、改法比舊版多）時，判「有改」並指到改法那一處。原文和改法只差在全形半形或空白的條目（例如半形逗號改全形）會自動改用嚴格比對，說明欄會寫。 勘誤改的就是頁首頁尾本身時照樣比；它每頁重複、各頁後半（章名）可能不同，所以原文在新版一處都不剩、改法的寫法至少有一處就算「有改」，備註會寫共幾處、幾處是別的寫法，請翻一頁確認。
- 同一段原文在舊版出現好幾處時，每一處都查，說明欄列出各有幾處有改、沒改；全部都改了才算「有改」。
- 沒給 `--old` 也能跑，但只能看新版裡還有沒有原文：分不出「改錯」和「找不到原文」，短的改法也無從確認是不是改在那一處（標「判斷不了」）。不到 4 個字的改法一律判斷不了，所以沒給 `--old` 又加 `--strict` 時，清單裡只要有這種條目就以 1 結束。所以第 1 步的舊版 Markdown 要留著。
- 有給 `--old` 時，「沒改」只在新版那個位置和舊版一字不差時才標。疊字的修正（「目的的的方法」改成「目的的方法」）改好後前一個字和改法相同，仍然判成有改。
- 它只讀 `.md` 與 `.txt`，不改任何輸入檔；`--out` 指到輸入檔會被拒絕。

複查完：

- 沒改與改錯的條目整理成下一輪清單（`_勘誤_v2.md`），編號沿用，讓對方對得上。
- 新版可能改出新的錯。改動多的章節重跑那一章的文字輪，不必整本重來。
- 版面條目和「略過」的條目，用新版的頁面圖逐條看。
- 回報使用者時照抄 `RESULT` 那一行，並列出沒改與改錯的編號。

## 容易出錯的地方

- 原文是自己重打的，不是從稿子複製的：多一個空白沒關係，錯一個字就變成「找不到原文」。
- 拿新版轉出來的文字當舊版：全部都會變成「沒改」或「找不到原文」。檔名帶版次就不會拿錯。
- 兩次轉檔走了不同路線（一次文字層、一次 OCR）：OCR 的誤認會讓沒動過的句子看起來像被改過。兩版用同一條路線轉。
- 程式說「有改」只代表那幾個字換了，不代表改完的句子通順；「一定要改」裡牽涉事實與數字的，人再看一眼。
- 把「作者自己決定」的條目當成錯來催：對方採不採納都算結案，複查結果只當紀錄。
AGENT_LAZYPACK_DOC_TO_MD_REFERENCES_PROOFREAD_ROUNDS_MD_CE69B3F97B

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

With the optional local OCR installed, the router sends scanned pages to
`ocr_to_md.py` (see `ocr-workflow.md`). Without it, or with `--ocr off`, it
runs `vlm_prep.py --mode pages`; the assistant then opens the generated PNG
pages and transcribes visible text into Markdown.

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
| Scanned PDFs | No OCR in this script; use the router |
| Arabic / Hebrew PDFs | Letters and numbers come out in the wrong order; `[WARN]` lists the pages |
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
# vlm-to-md 的設計取捨

> 操作步驟請看使用說明；這裡記下的是每個設計選擇背後的思路。
> 每做一個決定之前，都先停下來確認自己問的是不是對的問題——這也是社群直播時要和大家一起練的功夫。

本篇套用的思考習慣，出自密涅瓦（Minerva）整理的 76 個 Habits of Mind，主軸是 #問對問題（#rightproblem）。

---

## 取捨一：先找出使用者卡在哪，再談要接哪一個 VLM

第一個閃過的念頭通常是：要做 VLM 功能，就去串 GPT-4o 或 Gemini 的視覺 API。比這更早該問的是：使用者到底被什麼擋住？

借用 5 Whys 的做法，往下追三層：

1. 為何需要 VLM？因為掃描 PDF 和圖表，doc-to-md 都轉不出來。
2. 為何轉不出來？這類內容本質上是影像，裡面沒有可抽取的文字。
3. 非得另外找一個外部 VLM 嗎？未必——**AI 助手自己就讀得懂圖片。**

想通之後，題目就從「上哪找一個 VLM」換成「怎麼把圖片送到手邊現成的 VLM 眼前」。這個現成的 VLM，就是 Codex、Claude 或 AntiGravity 目前內建的原生看圖能力。

自問題：**我是在處理眼前這個問題，還是在照搬別人的答案？**

---

## 取捨二：分辨「限制」與「障礙」，免得白費力氣

判斷方式是假設資源多出一百倍，再看這件事還擋不擋得住：

| 狀況 | 資源多 100 倍能擺平嗎？ | 歸類 |
| :-- | :-- | :-- |
| 新手不會設定 API key | 可以，花錢請人代設就好 | 障礙，可以繞開 |
| 新手不打算花錢 | 不行，這是整件事的前提 | **限制，只能遵守** |
| 電腦沒有顯卡、跑不動本地模型 | 可以，買硬體即可 | 本質是障礙，但對新手而言等同限制 |

「免費」屬於限制而不是障礙，所以付費 API 不能用，也不能叫新手另外安裝 Ollama。既不多裝模型、又要有看圖能力，最合適的路線就是優先用當前 Agent 本身附帶的視覺能力。某個 Agent 若缺這項能力，就改走它的 plugin、經核准的 API，或換另一個已啟用視覺 adapter 的 Agent；無論走哪條路，產出契約都維持不變。

自問題：**這一路上，哪些石頭推得動，哪些是推不倒的牆？**

---

## 取捨三：延用兩階段分工，不另起爐灶

doc-to-md 早就證明一種分工很好用：機械性的粗重工作在本機跑（不花錢，token 用量是 0），需要判斷的細部留給 AI 助手。VLM 套用同一個架構：本機負責把圖渲染出來，AI 助手負責看圖。

這樣一來，用過 doc-to-md 的人可以直接沿用原本的理解，幾乎不必重新學。

自問題：**新功能能不能掛在大家已經熟悉的東西上？**

---

## 取捨四：v7.0 證實有用的細節留下，派不上用場的拿掉

v7.0 曾拿 14 份 HBS、Ivey、IMD、INSEAD 的個案實際跑過。從中挑出值得延續的部分：

保留，因為實測有效：

- 圖片過濾門檻：250x200px、面積 80K（area）、長寬比 aspect<8，用來排除 logo 與裝飾線條。
- 描述用 blockquote 寫：先標類型，再寫 2-3 句內容，方便 RAG 檢索。

捨棄，因為在這次的限制下用不到：

- OpenRouter、Kimi、Qwen 的 fallback：全都要 API key，牴觸「免費」這條限制。
- 被拒絕後自動重試：AI 助手描述自己看到的圖，本來就不會拒絕。

自問題：**哪些是驗證過、值得傳下去的資產，哪些只是為了舊限制才存在、可以放手？**

---

## 取捨五：先講好怎樣算成功，才開始寫程式

動工前先寫下可以量測的成功條件，「效果不錯」這種說法不算數：

- 掃描型 PDF：每一頁都轉成圖片，骨架的頁數與 PDF 頁數相同。
- 文字型 PDF：只抽出尺寸合格的圖表，logo 不會混進來。
- 圖片資料夾：每張圖都放進 assets，骨架條目數與圖片張數相同。
- 整個流程既不需要任何 API key，也不需要連網。

自問題：**還沒動手之前，說得出「做到什麼程度才算成功」嗎？**

---

## 濃縮成一句

> 好用的 VLM 工具，未必是再多串一個 VLM；
> 更可能是發現手邊早就有一個，只差把圖交給它看。
AGENT_LAZYPACK_DOC_TO_MD_REFERENCES_VLM_DESIGN_NOTES_MD_03EE9EF755

# doc-to-md/references/vlm-usage-guide.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/references/vlm-usage-guide.md")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/references/vlm-usage-guide.md" <<'AGENT_LAZYPACK_DOC_TO_MD_REFERENCES_VLM_USAGE_GUIDE_MD_25FB40AE57'
# vlm-to-md 使用說明

> 有些內容肉眼看得到、程式卻抽不出文字；這個工具借用 AI 助手本身的看圖能力，把它們整理成知識庫。

---

## 怎麼運作：負責看圖的，就是 AI 助手

常聽到的誤解是：要用 VLM（視覺語言模型），就得另外申請付費 API。實際上，**只要當前 Agent 內建看圖能力，Phase 2 就能完成**。Codex、Claude、AntiGravity 讀寫的是同一份待解讀檔，三者唯一的差別是呼叫視覺工具的入口不同。

| | Phase 1：在你的電腦上把圖準備好 | Phase 2：由 Agent 看圖寫字 |
| :-- | :-- | :-- |
| 誰來跑 | Python，本機執行 | 當前的 Codex、Claude 或 AntiGravity |
| 成本 | 0 token、不用連網、不用金鑰 | 用 Agent 本身的看圖能力，不另外申請 API |
| 做什麼 | 把 PDF 每頁轉成 PNG、挑出內嵌的圖表、整理圖片資料夾、判斷是不是掃描檔、寫好 Markdown 骨架 | 一張一張打開圖、分辨是表格還是圖表、用兩三句話描述內容、補上方便搜尋的關鍵字、掃描頁逐字抄成文字 |

**要記住的是：Phase 1 只負責把圖片備妥，本身不做任何 AI 判讀。** 讀圖、描述這些工作都在 Phase 2 由 AI 助手完成，用的就是你手上已有的 AI 助手，免費方案也可以。

---

## 分工一覽：本機做什麼、AI 助手做什麼

| 工作 | 執行位置 | 會用掉 token 嗎 |
| :-- | :-- | :-- |
| 把 PDF 每一頁渲染成 PNG | 本機，靠 PyMuPDF | 不會 |
| 抽出內嵌圖表並過濾 | 本機，靠 PyMuPDF | 不會 |
| 判斷是不是掃描 PDF | 本機，看文字密度 | 不會 |
| 整理圖片資料夾 | 本機，靠 Pillow | 不會 |
| 產生 Markdown 骨架 | 本機 | 不會 |
| **讀圖並寫描述** | **AI 助手的視覺能力** | **會** |
| **把掃描頁逐字抄成文字** | **AI 助手的視覺能力** | **會** |

---

## 三種常見用途

### 用途一：掃描版 PDF，也就是 doc-to-md 轉不動的那種

doc-to-md 的 README 已經講明，掃描版 PDF「需要先 OCR」；vlm-to-md 正是用來填這個缺口。

```
auto 模式會偵測到「抽不出文字」→ 自動整頁渲染 → AI 助手逐頁謄寫
```

對 AI 助手這樣說就可以：

```
把這份掃描 PDF 轉成文字知識庫：/path/scan.pdf
```

### 用途二：文字型 PDF 裡夾帶的圖表

內文讓 doc-to-md 處理，圖表則交給 vlm-to-md：

```bash
vlm-to-md --mode figures /path/report.pdf -o /path/out/
```

AI 助手會替每張圖表寫出「類型、內容、關鍵字」三項，再貼回知識庫裡相對應的位置。

### 用途三：一堆截圖、照片或手寫筆記

先全部放進同一個資料夾，再把那個資料夾當成輸入：

```bash
vlm-to-md /path/screenshots_folder/ -o /path/out/
```

---

## 三種用法

### 用法 A：直接請 AI 助手處理（最省事）

在 Codex、Claude 或 AntiGravity 裡輸入：

```
請用看圖的方式，把這份 PDF 整理成 Markdown：/Users/你的名字/Desktop/掃描的講義.pdf
```

Phase 1 和 Phase 2 都會由 AI 助手自動接著跑完。

### 用法 B：Phase 1 自己跑，Phase 2 交給 AI 助手（適合想省 token 或檔案很大時）

```bash
# Mac
~/.codex/vlm-to-md/vlm-to-md --auto ~/Desktop/掃描檔.pdf -o ~/Desktop/
# Windows
%USERPROFILE%\.codex\vlm-to-md\vlm-to-md.bat --auto C:\Users\你\Desktop\掃描檔.pdf -o C:\Users\你\Desktop\
```

跑完後，把產生的 `*_VLM待解讀.md` 路徑貼給 AI 助手，請它「用看圖能力把這份待解讀檔補完」。

### 用法 C：只在本機跑，一個 token 都不花

只執行 Phase 1，拿到圖檔和骨架就停。骨架裡的 placeholder 先空著，日後再請 AI 助手補上，或自己動手填寫。

---

## 常用參數

| 參數 | 作用 | 適合的時機 |
| :-- | :-- | :-- |
| `--auto` | 自己判斷是掃描檔還是文字檔 | 預設值，什麼都不想調時用 |
| `--mode pages` | 每一頁都渲染成一張圖 | 掃描版、投影片、資訊圖表 |
| `--mode figures` | 只抽出內嵌的圖表 | 文字型 PDF，內文另外交給 doc-to-md |
| `--mode both` | 整頁圖與圖表都要 | 想留下最完整的視覺備份 |
| `--dpi 200` | 把渲染解析度調高 | 圖片模糊、字看不清楚 |
| `-o 目錄` | 指定輸出放在哪裡 | 想存進某個特定資料夾 |

---

## 可以處理的輸入

| 輸入類型 | 說明 |
| :-- | :-- |
| PDF | 掃描版、圖文混排或純文字都行，auto 會自動分流 |
| 單張圖片 | `.png`、`.jpg`／`.jpeg`、`.webp`、`.gif`、`.bmp`、`.tif` |
| 圖片資料夾 | 整個資料夾一次批次處理 |

---

## 疑難排解

| 狀況 | 怎麼處理 | 原因 |
| :-- | :-- | :-- |
| 出現「Python 3.10+ required」 | Mac 先執行 `brew install uv` 再重跑安裝器；也可以到 python.org 裝最新版 | 電腦上的 Python 版本太舊 |
| Windows 跳出「已保護您的電腦」 | 先按「其他資訊」，再按「仍要執行」 | SmartScreen 攔下了不認得的程式 |
| 出現「No module named fitz」 | 把安裝程式重跑一次 | 相依套件沒有裝完整 |
| 文字型 PDF 一張圖都沒抽到 | 內文改交給 doc-to-md 處理 | 檔案原本就沒有內嵌圖片，或圖片被過濾門檻排除 |
| 渲染出來的圖很模糊 | 加上 `--dpi 200` | 解析度設得太低 |
| 圖片太多、跑得很慢 | Phase 2 拆成幾批，一批 5-10 張 | 一次塞進太多張 |
| AI 助手說它看不了圖 | 照下方各 Agent adapter 改用 image／vision tool，或把同一份待解讀檔轉給已開啟視覺能力的 Agent | 原生視覺工具沒有啟用 |
| 當前 Agent 根本沒有視覺工具 | 改用這個 Agent 的 image／vision plugin、經核准的 API，或把同一份待解讀檔交給另一個已啟用視覺 adapter 的 Agent | 原生能力或權限沒有開放 |

---

## 解除安裝

```bash
# Mac
rm -rf ~/.codex/vlm-to-md
# Windows (PowerShell)
Remove-Item -Recurse -Force "$env:USERPROFILE\.vlm-to-md"
```

如果連 skill 也要移除：先刪掉共享來源 `{{SYNC_ROOT}}/skills/doc-to-md`，再用 Item 16 重新套用三個 Agent 的入口。不要只在某一個 Agent 的介面裡拿掉入口，否則三邊狀態會不一致。

## Agent Execution Notes

- **Shared steps**：三個 Agent 都先跑同一套 Phase 1，讀同樣的 PNG 與 `*_VLM待解讀.md`，寫回時也用同一種格式。
- **Codex adapter**：用手邊可用的 native image tool 或 Read image 能力；被 sandbox 限制時，把輸出放進已授權的 workspace。
- **Claude adapter**：用 Claude 目前環境提供的 vision／image tool；沒有本機 shell 時，由使用者或共享 launcher 先把 Phase 1 跑完。
- **AntiGravity adapter**：用 Gemini／AntiGravity 的 image input 能力；本機 shell 可以直接呼叫固定的 converter。
- **Verification**：確認每個 placeholder 都已替換、引用到的圖檔確實存在、掃描頁的文字沒有漏掉，而且原本的 Markdown 結構保持不變。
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

# doc-to-md/scripts/doc_md_gui.bat
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/doc_md_gui.bat")"
python3 - "{{SYNC_ROOT}}/skills/doc-to-md/scripts/doc_md_gui.bat" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_DOC_MD_GUI_BAT_95F451D188'
import base64
from pathlib import Path
import sys
payload = """QGVjaG8gb2ZmDQpyZW0gZG9jLXRvLW1kIGZpbGUtcGlja2VyIHdpbmRvdyAoV2luZG93cykuIERv
dWJsZS1jbGljayB0byBvcGVuIGl0Lg0KcmVtIFB1cmUgQVNDSUkgb24gcHVycG9zZTogYSB6aC1U
VyBjb25zb2xlIHJlYWRzIC5iYXQgZmlsZXMgYXMgQmlnNSwgYW5kDQpyZW0gbXVsdGlieXRlIHRl
eHQgd291bGQgZGVzeW5jIHRoZSBsaW5lIHBhcnNpbmcuIFRoZSB3aW5kb3cgc2hvd3MgdGhlIENo
aW5lc2UuDQpzZXRsb2NhbCBFbmFibGVFeHRlbnNpb25zDQpzZXQgIkdVST0lfmRwMGRvY19tZF9n
dWkucHkiDQpzZXQgIlBZVz0lVVNFUlBST0ZJTEUlXC5jb2RleFxkb2MtdG8tbWRcdmVudlxTY3Jp
cHRzXHB5dGhvbncuZXhlIg0KDQppZiBub3QgZXhpc3QgIiVHVUklIiBnb3RvIG5vX2d1aQ0KaWYg
bm90IGV4aXN0ICIlUFlXJSIgZ290byB0cnlfbGF1bmNoZXINCnN0YXJ0ICIiICIlUFlXJSIgIiVH
VUklIg0KZXhpdCAvYiAwDQoNCjp0cnlfbGF1bmNoZXINCnJlbSBObyBjb252ZXJ0ZXIgdmVudiB5
ZXQ6IGFueSBQeXRob24gZnJvbSBweXRob24ub3JnIGhhcyBUaywgc28gdGhlIHdpbmRvdyBjYW4N
CnJlbSBzdGlsbCBvcGVuIGFuZCB0ZWxsIHRoZSB1c2VyIHRvIHJ1biBpbnN0YWxsLmJhdC4NCndo
ZXJlIHB5dyA+bnVsIDI+bnVsDQppZiBlcnJvcmxldmVsIDEgZ290byBub19weXRob24NCnN0YXJ0
ICIiIHB5dyAtMyAiJUdVSSUiDQpleGl0IC9iIDANCg0KOm5vX3B5dGhvbg0KZWNobyBUaGUgZG9j
LXRvLW1kIGVuZ2luZSBpcyBub3QgaW5zdGFsbGVkIHlldC4NCmVjaG8gUnVuIGluc3RhbGwuYmF0
IGluIHRoaXMgZm9sZGVyIG9uY2UsIHRoZW4gb3BlbiB0aGlzIGZpbGUgYWdhaW4uDQpwYXVzZQ0K
ZXhpdCAvYiAxDQoNCjpub19ndWkNCmVjaG8gZG9jX21kX2d1aS5weSBpcyBtaXNzaW5nIG5leHQg
dG8gdGhpcyBmaWxlOiAlfmRwMA0KcGF1c2UNCmV4aXQgL2IgMQ0K"""
Path(sys.argv[1]).write_bytes(base64.b64decode(payload))
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_DOC_MD_GUI_BAT_95F451D188

# doc-to-md/scripts/doc_md_gui.command
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/doc_md_gui.command")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/scripts/doc_md_gui.command" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_DOC_MD_GUI_COMMAND_D06A5060B7'
#!/bin/bash
# doc-to-md file-picker window (macOS). Double-click to open it.
#
# ASCII-only on purpose; the window itself shows the Chinese text. The window
# needs a Python that ships Tk; one that also has tkinterdnd2 (installed by
# install.sh into the venv or a small gui-venv) lets files be dragged in.
HERE="$(cd "$(dirname "$0")" && pwd)"
GUI="$HERE/doc_md_gui.py"

pick_python() {
    # First pass wants Tk plus tkinterdnd2 (drag and drop); second pass settles for Tk alone.
    local candidates=("$HOME/.codex/doc-to-md/gui-venv/bin/python3" "$HOME/.codex/doc-to-md/venv/bin/python3")
    if command -v uv >/dev/null 2>&1; then
        candidates+=("$(uv python find 3.12 2>/dev/null)")
    fi
    candidates+=("$HOME/.local/share/agent-tools/python-tools/bin/python-tools-python" "/usr/bin/python3")
    local probe py
    for probe in 'import tkinter, tkinterdnd2' 'import tkinter'; do
        for py in "${candidates[@]}"; do
            if [ -n "$py" ] && [ -x "$py" ] && "$py" -c "$probe" >/dev/null 2>&1; then
                echo "$py"
                return 0
            fi
        done
    done
    return 1
}

if [ ! -f "$GUI" ]; then
    echo "doc_md_gui.py is missing next to this launcher: $HERE"
    read -r -p "Press Enter to close..." _
    exit 1
fi
if ! PY="$(pick_python)"; then
    echo "No Python with Tk was found. Run install.sh in this folder once, then try again."
    read -r -p "Press Enter to close..." _
    exit 1
fi

# The window runs on its own; this Terminal window can be closed.
"$PY" "$GUI" >/dev/null 2>&1 &
disown
exit 0
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_DOC_MD_GUI_COMMAND_D06A5060B7
chmod +x "{{SYNC_ROOT}}/skills/doc-to-md/scripts/doc_md_gui.command"

# doc-to-md/scripts/doc_md_gui.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/doc_md_gui.py")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/scripts/doc_md_gui.py" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_DOC_MD_GUI_PY_4981CDF58D'
#!/usr/bin/env python3
"""doc-to-md 選檔視窗：不用打指令，選好檔案或資料夾就能跑第一階段轉檔。

視窗只負責「選什麼、怎麼轉、放哪裡」，真正的轉檔一律交給同資料夾的
doc_md_router.py（和命令列 `doc-to-md` 同一條路），所以兩邊結果不會分岔。
寫章節摘要、看圖描述這些第二階段工作，仍然交給 Codex、Claude 或 AntiGravity。

只用標準函式庫（tkinter）；有裝 tkinterdnd2 時，也能把檔案拖進清單。

不開視窗的用法（給 Agent 與測試）：
  doc_md_gui.py --check                 印出直譯器、Tk 與本機環境狀態
  doc_md_gui.py --plan [選項] 路徑…      只印出會執行的指令，不轉檔
"""
from __future__ import annotations  # lets 3.9 (the macOS system Python) read the hints

import os
import sys
import queue
import shlex
import argparse
import threading
import subprocess
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROUTER = HERE / "doc_md_router.py"
sys.path.insert(0, str(HERE))

try:  # the router is standard-library only, so any Python can read its lists
    from doc_md_router import ANYDOC_EXTS, DOC_EXTS, IMG_EXTS
except Exception:  # pragma: no cover - keeps the window usable if the router moved
    DOC_EXTS = {".pdf", ".epub", ".txt", ".docx"}
    IMG_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff", ".gif"}
    ANYDOC_EXTS = {".doc", ".pptx", ".ppt", ".xlsx", ".xls", ".rtf", ".odt"}

OCR_CHOICES = (("auto", "自動判斷"), ("force", "一定要本機 OCR"), ("always", "文字層也重新辨識"),
               ("off", "不用 OCR"))
NEXT_STEP = ("第一階段完成。下一步：把產生的 *_知識庫.md（或 *_VLM待解讀.md）交給 Codex、Claude "
             "或 AntiGravity，請它補上章節摘要與圖像解讀。")


def runtime_python() -> str:
    """The Python that has the converter's packages; falls back to this interpreter."""
    venv = Path.home() / ".codex" / "doc-to-md" / "venv"
    for candidate in (venv / "bin" / "python3", venv / "Scripts" / "python.exe"):
        if candidate.is_file():
            return str(candidate)
    return sys.executable


@dataclass
class Options:
    ocr: str = "auto"
    combined: bool = False
    keep_wording: bool = False
    overwrite: bool = False
    out_dir: str = ""            # empty: write beside each source
    bundled_only: bool = False   # tests: skip the fixed installs


@dataclass
class Job:
    source: Path
    argv: list
    result_dir: Path


def kind_of(path: Path) -> str:
    if path.is_dir():
        return "folder"
    ext = path.suffix.lower()
    if ext in DOC_EXTS or ext in IMG_EXTS:
        return "file"
    return "anydoc" if ext in ANYDOC_EXTS else "unsupported"


def plan_jobs(sources: list, opts: Options, python: str | None = None) -> tuple[list, list]:
    """Turn the chosen paths into router commands; returns (jobs, skipped messages)."""
    python = python or runtime_python()
    jobs: list[Job] = []
    skipped: list[str] = []
    files = [Path(s) for s in sources if Path(s).is_file()]
    for raw in sources:
        src = Path(raw).expanduser()
        kind = kind_of(src) if src.exists() else "missing"
        if kind == "missing":
            skipped.append(f"找不到：{src}")
            continue
        if kind == "anydoc":
            skipped.append(f"略過 {src.name}：舊版 Word（.doc）、PowerPoint、Excel 等請改用 anydoc")
            continue
        if kind == "unsupported":
            skipped.append(f"略過 {src.name}：不是可轉的文件或圖片")
            continue
        argv = [python, str(ROUTER), str(src)]
        is_pdf = src.suffix.lower() == ".pdf"
        is_picture = src.suffix.lower() in IMG_EXTS
        if kind == "folder":
            base = Path(opts.out_dir) if opts.out_dir else src.parent
            result = base / f"{src.name}_md"
            if opts.overwrite:
                argv.append("--overwrite")
        elif opts.out_dir:
            # several files into one chosen folder: one subfolder each, like the folder batch
            result = Path(opts.out_dir)
            if len(files) > 1:
                result = result / f"{src.stem}_{src.suffix[1:].lower()}"
        else:
            result = src.parent
        argv += ["-o", str(result)]
        # Pictures only go local when asked; "auto" and "off" keep the look-at-image route.
        if (kind == "folder" or is_pdf or (is_picture and opts.ocr in ("force", "always"))) \
                and opts.ocr != "auto":
            argv += ["--ocr", opts.ocr]
        if (kind == "folder" or is_pdf) and opts.combined:
            argv += ["--output-mode", "combined"]
        if opts.keep_wording:
            argv.append("--no-convert-chinese")
        if opts.bundled_only:
            argv.append("--bundled-only")
        jobs.append(Job(src, argv, result))
    return jobs, skipped


def run_jobs(jobs: list, emit, stop: threading.Event | None = None) -> list:
    """Run each job in turn, sending every output line to emit(text). Returns (job, exit code) pairs."""
    stop = stop or threading.Event()
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1")
    hidden = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # no console flashes under pythonw
    outcome = []
    for number, job in enumerate(jobs, 1):
        if stop.is_set():
            break
        emit(f"\n▶ ({number}/{len(jobs)}) {job.source.name}\n")
        proc = subprocess.Popen(job.argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                encoding="utf-8", errors="replace", env=env, creationflags=hidden)
        run_jobs.current = proc
        for line in proc.stdout:
            emit(line)
            if stop.is_set():
                proc.terminate()
                break
        code = proc.wait()
        outcome.append((job, code))
        emit("   ✅ 完成\n" if code == 0 else f"   ❌ 沒有成功（結束代碼 {code}）\n")
    run_jobs.current = None
    return outcome


run_jobs.current = None


def open_folder(folder: Path) -> None:
    if sys.platform == "darwin":
        subprocess.Popen(["open", str(folder)])
    elif os.name == "nt":
        os.startfile(str(folder))  # type: ignore[attr-defined]
    else:
        subprocess.Popen(["xdg-open", str(folder)])


# ── window ──────────────────────────────────────────────────────────────────

def launch_window(preset: list | None = None, auto_close_after_run: bool = False) -> int:
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    from tkinter.scrolledtext import ScrolledText

    try:
        from tkinterdnd2 import DND_FILES, TkinterDnD  # optional extra
        root = TkinterDnD.Tk()
    except Exception:
        DND_FILES = None
        root = tk.Tk()
    root.title("doc-to-md｜文件轉 Markdown")
    root.minsize(640, 560)

    chosen: list[Path] = []
    lines: queue.Queue = queue.Queue()
    stop = threading.Event()
    state = {"results": [], "exit": 0, "skipped": 0}

    ocr = tk.StringVar(value="auto")
    combined = tk.BooleanVar(value=False)
    keep = tk.BooleanVar(value=False)
    overwrite = tk.BooleanVar(value=False)
    where = tk.StringVar(value="beside")
    target = tk.StringVar(value="")
    status = tk.StringVar(value="選好要轉的檔案或資料夾，再按「開始轉檔」。")

    frame = ttk.Frame(root, padding=12)
    frame.pack(fill="both", expand=True)

    box = ttk.LabelFrame(frame, text="1. 要轉的檔案", padding=8)
    box.pack(fill="x")
    zone = None
    if DND_FILES:
        zone = tk.Label(box, text="把檔案或資料夾拖到這裡放開", relief="groove", bd=2, pady=10, fg="#444")
        zone.pack(fill="x", pady=(0, 6))
    listing = tk.Listbox(box, height=5, selectmode="extended")
    listing.pack(fill="x")
    hint = "支援 PDF、EPUB、TXT、Word（.docx）、圖片，也可以選整個資料夾。"
    if not DND_FILES:
        hint += "想用拖的：重新執行技能資料夾裡的安裝程式，會一起裝好拖拉功能。"
    ttk.Label(box, text=hint, foreground="#555", wraplength=600).pack(anchor="w", pady=(4, 0))
    row = ttk.Frame(box)
    row.pack(fill="x", pady=(6, 0))

    def refresh():
        listing.delete(0, "end")
        for item in chosen:
            mark = "📁 " if item.is_dir() else ""
            listing.insert("end", f"{mark}{item.name}　—　{item.parent}")

    def add(paths):
        for p in paths:
            p = Path(p)
            if p not in chosen:
                chosen.append(p)
        refresh()

    def pick_files():
        names = filedialog.askopenfilenames(title="選要轉的檔案", filetypes=[
            ("文件與圖片", "*.pdf *.epub *.txt *.docx *.png *.jpg *.jpeg *.webp *.bmp *.tif *.tiff *.gif"),
            ("所有檔案", "*")])
        add(names)

    def pick_folder():
        name = filedialog.askdirectory(title="選要整批轉的資料夾")
        if name:
            add([name])

    def remove_selected():
        for index in reversed(listing.curselection()):
            del chosen[index]
        refresh()

    ttk.Button(row, text="選檔案…", command=pick_files).pack(side="left")
    ttk.Button(row, text="選資料夾…", command=pick_folder).pack(side="left", padx=6)
    ttk.Button(row, text="移除選取的", command=remove_selected).pack(side="left")

    def on_drop(event):
        """Dropped paths arrive as one Tcl list; braces protect names with spaces."""
        if str(start_btn["state"]) == "disabled":
            status.set("正在轉檔，等這一批跑完再拖新的檔案進來。")
        else:
            dropped = [p for p in root.tk.splitlist(event.data) if Path(p).exists()]
            add(dropped)
            status.set(f"拖進 {len(dropped)} 項；選好選項後按「開始轉檔」。" if dropped
                       else "拖進來的東西不是檔案或資料夾。")
        return getattr(event, "action", None)

    root.picker_drop = on_drop  # lets tests feed a drop without a real drag

    opts_box = ttk.LabelFrame(frame, text="2. 選項", padding=8)
    opts_box.pack(fill="x", pady=(10, 0))
    ocr_row = ttk.Frame(opts_box)
    ocr_row.pack(fill="x")
    ttk.Label(ocr_row, text="本機 OCR：").pack(side="left")
    for value, label in OCR_CHOICES:
        ttk.Radiobutton(ocr_row, text=label, value=value, variable=ocr).pack(side="left", padx=(0, 8))
    ttk.Label(opts_box, foreground="#555",
              text="圖片選「一定要本機 OCR」就在這台電腦辨識，不送雲端模型看圖；"
                   "「文字層也重新辨識」用在字看起來正常、內容卻錯的舊掃描 PDF。",
              wraplength=600, justify="left").pack(anchor="w", pady=(2, 4))
    ttk.Checkbutton(opts_box, text="PDF 輸出成單一圖文檔（圖片排在該頁文字後面）", variable=combined).pack(anchor="w")
    ttk.Checkbutton(opts_box, text="保留原文用字，不做簡轉繁", variable=keep).pack(anchor="w")
    ttk.Checkbutton(opts_box, text="資料夾裡已經轉過的檔案也重新轉一次", variable=overwrite).pack(anchor="w")

    out_box = ttk.LabelFrame(frame, text="3. 輸出位置", padding=8)
    out_box.pack(fill="x", pady=(10, 0))
    ttk.Radiobutton(out_box, text="放在原檔旁邊（資料夾會放在旁邊的「資料夾名_md」）",
                    value="beside", variable=where).pack(anchor="w")
    pick_row = ttk.Frame(out_box)
    pick_row.pack(fill="x")
    ttk.Radiobutton(pick_row, text="放到指定資料夾：", value="chosen", variable=where).pack(side="left")
    ttk.Label(pick_row, textvariable=target, foreground="#555").pack(side="left", fill="x", expand=True)

    def pick_target():
        name = filedialog.askdirectory(title="輸出要放在哪個資料夾")
        if name:
            target.set(name)
            where.set("chosen")

    ttk.Button(pick_row, text="選擇…", command=pick_target).pack(side="right")

    actions = ttk.Frame(frame)
    actions.pack(fill="x", pady=(10, 0))
    start_btn = ttk.Button(actions, text="開始轉檔")
    stop_btn = ttk.Button(actions, text="停止", state="disabled")
    open_btn = ttk.Button(actions, text="打開輸出資料夾", state="disabled")
    start_btn.pack(side="left")
    stop_btn.pack(side="left", padx=6)
    open_btn.pack(side="right")
    ttk.Label(frame, textvariable=status, wraplength=600).pack(anchor="w", pady=(8, 4))
    log = ScrolledText(frame, height=12, wrap="word", state="disabled")
    log.pack(fill="both", expand=True)
    if DND_FILES:
        try:  # drop anywhere useful: the zone, the list or the log
            for widget in (zone, listing, log):
                widget.drop_target_register(DND_FILES)
                widget.dnd_bind("<<Drop>>", on_drop)
        except Exception:  # tkdnd failed to load into this Tk: buttons still work
            pass

    def write(text):
        log.configure(state="normal")
        log.insert("end", text)
        log.see("end")
        log.configure(state="disabled")

    def pump():
        try:
            while True:
                item = lines.get_nowait()
                if isinstance(item, tuple):  # ("done", results)
                    finish(item[1])
                else:
                    if item.startswith("[SKIP]"):
                        state["skipped"] += 1
                    write(item)
        except queue.Empty:
            pass
        root.after(100, pump)

    def current_options() -> Options:
        out_dir = target.get() if where.get() == "chosen" else ""
        return Options(ocr=ocr.get(), combined=combined.get(), keep_wording=keep.get(),
                       overwrite=overwrite.get(), out_dir=out_dir)

    def start():
        if not chosen:
            messagebox.showinfo("doc-to-md", "還沒有選檔案或資料夾。")
            return
        if where.get() == "chosen" and not target.get():
            messagebox.showinfo("doc-to-md", "選了「放到指定資料夾」，請先按「選擇…」挑資料夾。")
            return
        jobs, skipped = plan_jobs(list(chosen), current_options())
        for message in skipped:
            write(f"⚠️ {message}\n")
        if not jobs:
            status.set("沒有可以轉的項目。")
            return
        stop.clear()
        state["skipped"] = 0
        start_btn.configure(state="disabled")
        stop_btn.configure(state="normal")
        open_btn.configure(state="disabled")
        status.set(f"轉檔中…（共 {len(jobs)} 項，過程顯示在下方）")
        threading.Thread(target=lambda: lines.put(("done", run_jobs(jobs, lines.put, stop))),
                         daemon=True).start()

    def halt():
        stop.set()
        proc = run_jobs.current
        if proc is not None and proc.poll() is None:
            proc.terminate()
        status.set("已要求停止，等目前這一項結束…")

    def finish(results):
        state["results"] = results
        ok = sum(1 for _, code in results if code == 0)
        bad = len(results) - ok
        state["exit"] = 1 if bad else 0
        start_btn.configure(state="normal")
        stop_btn.configure(state="disabled")
        if results:
            open_btn.configure(state="normal")
        if stop.is_set():
            status.set(f"已停止：完成 {ok} 項、沒成功 {bad} 項。")
        elif bad:
            status.set(f"完成 {ok} 項、沒成功 {bad} 項；沒成功的原因在下方紀錄裡。")
        elif state["skipped"]:
            status.set(f"有 {state['skipped']} 個檔案之前轉過，這次略過；要重轉請勾「已經轉過的檔案也重新轉一次」。"
                       + ("" if state["skipped"] >= ok else NEXT_STEP))
        else:
            status.set(NEXT_STEP)
        write(f"\n— 結束：完成 {ok} 項、沒成功 {bad} 項 —\n")
        if auto_close_after_run:
            root.after(300, root.destroy)

    def open_results():
        seen = []
        for job, _ in state["results"]:
            if job.result_dir not in seen and job.result_dir.is_dir():
                seen.append(job.result_dir)
        for folder in seen[:3]:
            open_folder(folder)

    start_btn.configure(command=start)
    stop_btn.configure(command=halt)
    open_btn.configure(command=open_results)
    root.after(100, pump)

    if preset:  # used by --demo: fill the list and press start without clicks
        add(preset)
        root.after(300, start)
    root.mainloop()
    return state["exit"]


# ── command line ────────────────────────────────────────────────────────────

def check() -> int:
    print(f"gui_python={sys.executable}")
    try:
        import tkinter
        print(f"tk={tkinter.TkVersion}")
    except Exception as exc:  # noqa: BLE001
        print(f"tk=missing ({exc})")
    try:
        import tkinterdnd2  # noqa: F401
        print("drag_and_drop=yes")
    except Exception:
        print("drag_and_drop=no (pip install tkinterdnd2 to enable)")
    runtime = runtime_python()
    print(f"runtime_python={runtime}{' (fallback: this interpreter)' if runtime == sys.executable else ''}")
    print(f"router={ROUTER} exists={ROUTER.is_file()}")
    return 0


def main(argv: list | None = None) -> int:
    cli = argparse.ArgumentParser(description="不帶參數就直接開 doc-to-md 的選檔視窗。")
    cli.add_argument("paths", nargs="*", help="和 --plan 或 --demo 一起用的檔案或資料夾")
    cli.add_argument("--check", action="store_true", help="印出 Tk 與本機環境狀態後結束")
    cli.add_argument("--plan", action="store_true", help="只印出會執行的指令，不轉檔、不開視窗")
    cli.add_argument("--demo", action="store_true", help="開視窗、填好清單後自動開始，跑完自動關閉")
    cli.add_argument("--ocr", choices=[c for c, _ in OCR_CHOICES], default="auto")
    cli.add_argument("--combined", action="store_true", help="PDF 輸出成單一圖文檔")
    cli.add_argument("--keep-wording", action="store_true", help="不做簡轉繁")
    cli.add_argument("--overwrite", action="store_true", help="資料夾批次重轉已轉過的檔案")
    cli.add_argument("-o", "--out-dir", default="", help="輸出資料夾（預設放在原檔旁）")
    cli.add_argument("--bundled-only", action="store_true", help=argparse.SUPPRESS)
    args = cli.parse_args(argv)
    if args.check:
        return check()
    if args.plan:
        opts = Options(args.ocr, args.combined, args.keep_wording, args.overwrite, args.out_dir, args.bundled_only)
        jobs, skipped = plan_jobs(args.paths, opts)
        for message in skipped:
            print(f"skip: {message}")
        for job in jobs:
            print(f"run: {shlex.join(job.argv)}")
            print(f"result_dir: {job.result_dir}")
        return 0 if jobs else 2
    return launch_window(args.paths if args.demo else None, auto_close_after_run=args.demo)


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_DOC_MD_GUI_PY_4981CDF58D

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
LOCAL_OCR = ("force", "always")  # --ocr values that send work to the local engine
# A pasted web address; Path() would fold "//" and report a nonsense local path.
URL_INPUT = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]+://")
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


def local_input(text: str) -> tuple[str, str]:
    """(path to use, "") for a path or a file:// address on this computer;
    (text, printable address) for anything else that looks like an address.

    file:// and file://localhost/ become the path they name. A file:// address
    on another machine (file://server/share/...) is refused like a web
    address: some Python versions raise instead of returning a network path.
    Nothing is fetched. The printable form is built from the text itself, not
    from a parser that can raise on malformed input: everything after "?" or
    "#" is left out (signed download links keep their key there, such as
    X-Amz-Signature=...), and everything before the last "@" in front of
    them is replaced by "…", because a login (user:password@) sits there and
    a "/" inside the password moves it out of what a parser calls the host.
    An address that cannot be read at all is shown only as "<scheme>://".
    """
    if not URL_INPUT.match(text) or Path(text).expanduser().exists():
        return text, ""
    scheme, rest = text.split("://", 1)
    cut = re.split(r"[?#]", rest, maxsplit=1)
    head = cut[0]
    shown = f"{scheme}://…@{head.rsplit('@', 1)[1]}" if "@" in head else f"{scheme}://{head}"
    if len(cut) > 1:
        shown += "（? 或 # 之後的參數不顯示）"
    from urllib.parse import urlsplit
    from urllib.request import url2pathname
    try:
        parts = urlsplit(text)
        if scheme.lower() != "file":
            return text, shown
        if parts.netloc.lower() not in ("", "localhost"):
            return text, shown + "（其他電腦上的檔案，請先複製到這台電腦）"
        return url2pathname(parts.path), ""
    except Exception:  # ValueError (e.g. "http://[::1/"), URLError: not an address we can read
        return text, f"{scheme}://（無法解析的網址）"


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


def ocr_python_candidates() -> list[Path]:
    """Interpreters that may hold the optional OCR packages: the fixed install's venv."""
    venv = Path.home() / ".codex" / "doc-to-md" / "venv"
    return [venv / "bin" / "python3", venv / "bin" / "python", venv / "Scripts" / "python.exe"]


def ocr_python() -> Optional[str]:
    """Another interpreter on this computer that can import the OCR engine, or None.

    The generic shared Python has PyMuPDF but not RapidOCR, which install.sh
    --with-ocr puts only in the converter's own venv; --ocr force then stopped
    on a bare missing-module error (2027-01-01). Nothing is installed here.
    """
    # Compare paths as written: two venvs often link to the same base interpreter.
    current = os.path.abspath(sys.executable)
    home = os.path.abspath(sys.prefix)
    for candidate in ocr_python_candidates():
        try:
            if (not candidate.is_file() or os.path.abspath(candidate) == current
                    or os.path.abspath(candidate.parent.parent) == home):
                continue
            probe = subprocess.run(
                [str(candidate), "-c", "import rapidocr, onnxruntime; rapidocr.RapidOCR; onnxruntime.InferenceSession"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
        except (OSError, subprocess.SubprocessError):
            continue
        if probe.returncode == 0:
            return str(candidate)
    return None


def ocr_interpreter(reason: str) -> Optional[str]:
    """Interpreter for ocr_to_md.py when this one lacks the engine; prints what was done."""
    found = ocr_python()
    if found:
        print(f"[ROUTE] 目前的 Python 沒有 OCR 套件（{reason}），改用 {found}", flush=True)
    return found


def ocr_missing_message(reason: str) -> str:
    return (f"[ERROR] OCR unavailable: {reason}\n"
            "  本機 OCR 用的 rapidocr 只裝在轉檔工具自己的環境（~/.codex/doc-to-md/venv），這裡也找不到可用的那一份。\n"
            "  下一步：先跑 scripts/install.sh --with-ocr（Windows 用 install.bat --with-ocr）裝好，"
            "再用 doc-to-md 指令，或用 ~/.codex/doc-to-md/venv/bin/python3 執行 scripts/doc_md_router.py。")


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
    if args.ocr in LOCAL_OCR:
        for img in images:
            rel = img.relative_to(folder)
            dest = out_dir / rel.parent / f"{rel.stem}_{img.suffix[1:].lower()}"
            if dest.is_dir() and any(dest.iterdir()) and not args.overwrite:
                skipped += 1
                print(f"[SKIP] 已轉過（要重轉加 --overwrite）：{rel}", flush=True)
                continue
            cmd = [sys.executable, str(router), str(img), "-o", str(dest), "--ocr", args.ocr]
            if args.no_convert_chinese:
                cmd.append("--no-convert-chinese")
            print(f"[BATCH] {rel}（本機 OCR）", flush=True)
            if run(cmd) == 0:
                done += 1
            else:
                failed += 1
                print(f"[FAIL] {rel}", file=sys.stderr, flush=True)
        images = []
    for img in images:
        print(f"[SKIP] 影像不在批次裡處理：{img.relative_to(folder)}", flush=True)
    if images:
        print("[HINT] 影像要另跑一次：對所在資料夾走看圖流程，或加 --ocr force 在本機辨識文字（圖不離開電腦）。", flush=True)
    for other in others:
        print(f"[SKIP] 不支援的格式（{other.suffix.lower() or '無副檔名'}）：{other.relative_to(folder)}", flush=True)
    if any(o.suffix.lower() in ANYDOC_EXTS for o in others):
        print("[HINT] 舊版 Word（.doc）、PowerPoint、Excel 等 Office 檔請改用 anydoc。", flush=True)
    print(f"[BATCH] 完成：成功 {done}、已轉過略過 {skipped}、失敗 {failed}、"
          f"影像另處理 {len(images)}、不支援 {len(others)}", flush=True)
    return 1 if failed else 0


def local_ocr_images(args: argparse.Namespace, input_path: Path, out_dir: Path, scripts: Path) -> int:
    """OCR one image, or every image directly inside a folder, on this computer.

    The vision route hands pictures to a cloud model; this route keeps them
    local, which matters for screenshots and photos that show personal data.
    Each picture gets its own run folder from ocr_to_md.py.
    """
    from ocr_to_md import IMAGE_EXTS, engine_available
    available, reason = engine_available()
    python = sys.executable if available else ocr_interpreter(reason)
    if not python:
        print(ocr_missing_message(reason), file=sys.stderr)
        return 2
    if input_path.is_dir():
        pictures = sorted(p for p in input_path.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS)
        if args.pages:
            print("[ERROR] 圖片資料夾不支援 --pages；請對單一圖片（例如多頁 TIFF）使用", file=sys.stderr)
            return 2
    else:
        pictures = [input_path]
    if not pictures:
        print(f"[ERROR] 資料夾裡沒有圖片：{input_path}", file=sys.stderr)
        return 2
    codes = []
    for picture in pictures:
        cmd = [python, str(scripts / "ocr_to_md.py"), str(picture), "-o", str(out_dir),
               "--output-mode", args.output_mode]
        if args.pages:
            cmd += ["--pages", args.pages]
        if args.single_pass:
            cmd.append("--single-pass")
        if args.max_side:
            cmd += ["--max-side", str(args.max_side)]
        if args.no_convert_chinese:
            cmd.append("--no-convert-chinese")
        print(f"[ROUTE] Local OCR for image: {picture.name}", flush=True)
        codes.append(run(cmd))
    return max(codes)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Auto-route PDF/EPUB/TXT/DOCX/images (or a whole folder) to doc_to_md.py and/or vlm_prep.py."
    )
    parser.add_argument("input", help="PDF, EPUB, TXT, DOCX, image file, image folder, or a folder of documents")
    parser.add_argument("--ocr", choices=["auto", *LOCAL_OCR, "off"], default="auto",
                        help="auto：掃描／混合 PDF 優先本機 OCR；force：PDF 或圖片一定走本機 OCR，缺引擎時報錯"
                             "（圖片不送雲端）；always：同 force，而且文字層也不採用、整頁重新辨識；off：沿用 VLM")
    parser.add_argument("--pages", help="OCR 選頁，例如 1-5,8；須搭配 --ocr force 或 always")
    parser.add_argument("--max-side", help="OCR 頁圖長邊像素（預設 2400，可用 600–5000）；須搭配 --ocr force 或 always", type=int)
    parser.add_argument("--single-pass", help="OCR 只辨識一次；須搭配 --ocr force 或 always", action="store_true")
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

    if args.ocr in LOCAL_OCR and (args.visual != "auto" or args.vlm_mode is not None):
        parser.error(f"--ocr {args.ocr} 不可與明確視覺覆寫同時使用")
    if (args.pages or args.single_pass or args.max_side) and args.ocr not in LOCAL_OCR:
        parser.error("--pages／--single-pass／--max-side 須搭配 --ocr force 或 always，避免在其他路線被忽略")

    args.input, web = local_input(args.input)
    if web:
        print(f"[ERROR] 這是網址，不是本機檔案：{web}", file=sys.stderr)
        print("[HINT] doc-to-md 只轉本機檔案，不替你下載網址（下載的內容與來源要先確認）；"
              "請先存到電腦，再對存好的檔案執行。", file=sys.stderr)
        return 2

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

    if args.ocr in LOCAL_OCR and not (is_pdf or is_image_input):
        parser.error(f"--ocr {args.ocr} 只用在 PDF 與圖片")

    if args.output_mode == "combined" and not is_pdf:
        print("[ERROR] --output-mode combined currently supports PDF input only.", file=sys.stderr)
        return 2

    exit_codes: list[int] = []

    if is_image_input and args.ocr in LOCAL_OCR:
        return local_ocr_images(args, input_path, out_dir, scripts)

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
        if candidates or args.ocr in LOCAL_OCR:
            available, reason = engine_available()
            python = sys.executable if available else ocr_interpreter(reason)
            if python:
                cmd = [python, str(scripts / "ocr_to_md.py"), str(input_path),
                       "-o", str(out_dir), "--output-mode", args.output_mode]
                if args.pages:
                    cmd.extend(["--pages", args.pages])
                if args.single_pass:
                    cmd.append("--single-pass")
                if args.max_side:
                    cmd.extend(["--max-side", str(args.max_side)])
                if args.no_convert_chinese:
                    cmd.append("--no-convert-chinese")
                if args.ocr == "always":
                    cmd.append("--ignore-text-layer")
                print(f"[ROUTE] Local OCR selected; scan pages={candidates}", flush=True)
                return run(cmd)
            if args.ocr in LOCAL_OCR:
                print(ocr_missing_message(reason), file=sys.stderr)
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
doc_to_md.py：把 PDF、EPUB、TXT 與 Word（.docx）轉成乾淨的 Markdown 知識庫。

輸出帶 YAML frontmatter，章節變成 Markdown 標題並加上 Obsidian 區塊錨點
（^ch-01、^h-02 這類），主要章節下方各留一個「章節摘要」callout，等 AI
助手回頭填寫。Word 檔的章節直接取自標題樣式；其他格式用「第一章」
「Chapter 1」「1. 標題」「12:30」這類文字樣式判斷。簡體中文用 OpenCC
轉成台灣繁體；原文本來就是繁體時不轉，免得用詞被改掉。
"""

import argparse
import importlib
import os
import re
import shutil
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

# Same folder, standard library only; stamp_body marks the text validate_kb.py checks later.
from ocr_review import RTL_WORD
from validate_kb import stamp_body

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

# ── Required packages ─────────────────────────────────────────────────────────

# import name -> package to install when it is missing
REQUIRED_MODULES = {
    'pymupdf': 'PyMuPDF',
    'ebooklib': 'ebooklib',
    'bs4': 'beautifulsoup4',
    'chardet': 'chardet',
    'opencc': 'opencc-python-reimplemented',
}


# Which of them each input format needs. Checked in main() once the input is known, so that --help
# works anywhere and a PDF does not fail for want of the EPUB or TXT packages. '.docx' brings its own check.
NEEDED_BY_SUFFIX = {
    '.pdf': ('pymupdf', 'opencc'),
    '.epub': ('ebooklib', 'bs4', 'opencc'),
    '.txt': ('chardet', 'opencc'),
    '.docx': ('opencc',),
}


def check_deps(suffix: str = ''):
    """Exit with an install hint when a package this input format needs cannot be imported.

    An unknown suffix checks every package (the old behaviour); the loader then reports the format.
    """
    absent = []
    for module_name in NEEDED_BY_SUFFIX.get(suffix.lower(), tuple(REQUIRED_MODULES)):
        if module_name == 'pymupdf' and fitz is not None:
            continue
        try:
            importlib.import_module(module_name)
        except ImportError:
            absent.append(REQUIRED_MODULES[module_name])
    if not absent:
        return
    print(f"[ERROR] Missing packages: {', '.join(absent)}")
    print("Install them first, for example:")
    print(f"  pip install {' '.join(absent)} --break-system-packages")
    raise SystemExit(1)


def _optional(name: str):
    try:
        return importlib.import_module(name)
    except ImportError:
        return None


BeautifulSoup = getattr(_optional('bs4'), 'BeautifulSoup', None)
chardet = _optional('chardet')
_ebooklib = _optional('ebooklib')
epub = _optional('ebooklib.epub') if _ebooklib else None
ITEM_DOCUMENT = getattr(_ebooklib, 'ITEM_DOCUMENT', None)
fitz = _optional('pymupdf') or _optional('fitz')  # 'fitz' is the module name before PyMuPDF's rename
opencc = _optional('opencc')
OPENCC_AVAILABLE = opencc is not None

# ── Heading patterns ──────────────────────────────────────────────────────────
# The *_SECTION_PATTERNS lists hold (regex, level); in every regex group 1 is the
# number and group 2 the title text.

_HAN_NUMBER = r'[零一二三四五六七八九十百千\d]+'
_ROMAN_OR_DIGITS = r'(\d+|[IVXLCDM]+)'
_TITLE_REST = r'(.{0,60})'


def _han_heading(marker: str) -> str:
    """Pattern for '第 <number> <marker> <title>', number in Chinese numerals or digits."""
    return rf'^第\s*({_HAN_NUMBER})\s*{marker}\s*{_TITLE_REST}'


def _word_heading(word: str, number: str) -> str:
    """Pattern for '<word> <number>' followed by ':', '.' or a space, then the title."""
    return rf'^{word}\s+{number}[:\.\s]\s*{_TITLE_REST}'


# (family, regex, level). Book headings come first, transcript markers after.
_SECTION_TABLE = (
    ('book', _han_heading('章'), 'chapter'),
    ('book', _han_heading('部'), 'part'),
    ('book', _han_heading('[節节]'), 'section'),        # Traditional and Simplified forms
    ('book', _word_heading('Chapter', _ROMAN_OR_DIGITS), 'chapter'),
    ('book', _word_heading('Part', _ROMAN_OR_DIGITS), 'part'),
    ('book', _word_heading('Section', r'(\d+\.?\d*)'), 'section'),
    ('book', r'^(\d+)\.\s+([A-Z\u4e00-\u9fff].{0,60})', 'numbered'),   # "1. Introduction"
    ('transcript', _han_heading('[講讲]'), 'lecture'),
    ('transcript', _han_heading('[課课]'), 'lesson'),
    ('transcript', _han_heading('單元'), 'unit'),
    ('transcript', _han_heading('单元'), 'unit'),
    ('transcript', _word_heading('Lecture', r'(\d+)'), 'lecture'),
    ('transcript', _word_heading('Lesson', r'(\d+)'), 'lesson'),
    ('transcript', _word_heading('Module', r'(\d+)'), 'module'),
    ('transcript', r'^(\d{1,2}:\d{2}(?::\d{2})?)\s+(.{0,80})', 'timestamp'),   # time marks
)
BOOK_SECTION_PATTERNS = [(rx, level) for family, rx, level in _SECTION_TABLE if family == 'book']
TRANSCRIPT_SECTION_PATTERNS = [(rx, level) for family, rx, level in _SECTION_TABLE
                               if family == 'transcript']
ALL_SECTION_PATTERNS = [(rx, level) for _family, rx, level in _SECTION_TABLE]
# First match wins, so the order above is also the priority order.
_HEADING_RULES = [(re.compile(rx, re.IGNORECASE), level) for rx, level in ALL_SECTION_PATTERNS]

# ── Chinese numerals ──────────────────────────────────────────────────────────

ZH_DIGITS = {**dict(zip('零一二三四五六七八九', range(10))), '十': 10, '百': 100, '千': 1000}


def zh_num_to_int(s):
    """Best-effort value of a numeral such as 十二 or 一百零五; digit strings pass through."""
    if s.isdigit():
        return int(s)
    total = pending = 0
    for char in s:
        value = ZH_DIGITS.get(char)
        if value is None:
            continue
        if value < 10:
            pending = value
        else:
            total += (pending or 1) * value  # a bare 十 means ten
            pending = 0
    return total + pending

# ── Simplified -> Traditional (OpenCC) ────────────────────────────────────────

_opencc_cache = {}


def get_converter():
    """Shared OpenCC 's2twp' converter, or None when OpenCC is missing or fails to load."""
    if not OPENCC_AVAILABLE:
        return None
    if 's2twp' not in _opencc_cache:
        try:
            _opencc_cache['s2twp'] = opencc.OpenCC('s2twp')
        except Exception:
            return None
    return _opencc_cache['s2twp']


def convert_to_tw(text: str) -> str:
    """Taiwan Traditional wording for text; text unchanged when conversion is unavailable."""
    engine = get_converter()
    if engine is not None:
        try:
            return engine.convert(text)
        except Exception:
            pass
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

# ── Text clean-up ─────────────────────────────────────────────────────────────

# chardet names whose wider superset decodes more real-world files
_ENCODING_ALIASES = {'gb2312': 'gb18030', 'gbk': 'gb18030', 'big5hkscs': 'big5'}


def detect_encoding(raw: bytes) -> str:
    """Codec name guessed by chardet, folded to lower case without '-' or '_'."""
    guess = chardet.detect(raw).get('encoding') or 'utf-8'
    folded = re.sub(r'[-_]', '', guess.lower())
    return _ENCODING_ALIASES.get(folded, folded)


# Lines made only of these marks are rules and bullets left over from the layout.
_DECORATION = frozenset('─━—–-=~·•◆▪□■○●※★☆†‡§¶')


def _is_layout_debris(line: str) -> bool:
    if not line:
        return False
    if len(line) <= 4 and re.fullmatch(r'\d+', line):  # a bare page number
        return True
    return set(line) <= _DECORATION


def clean_text_block(text: str) -> str:
    """Strip every line and drop page numbers and decoration-only lines; blank lines stay."""
    stripped = (row.strip() for row in text.splitlines())
    return '\n'.join(row for row in stripped if not _is_layout_debris(row))


_ENDS_SENTENCE = re.compile(r'[。！？!?\.…]\s*$')
_STARTS_FRESH = re.compile(r'^[A-Z一-鿿#\-\*]')


def _joins_next(current: str, following: str) -> bool:
    """True when a PDF soft line break separates current from following."""
    return (len(current) > 40                     # short lines are headings or list items
            and following.strip() != ''
            and not _ENDS_SENTENCE.search(current)
            and not _STARTS_FRESH.match(following))


def merge_broken_paragraphs(text: str) -> str:
    """Re-join lines a PDF broke in mid-sentence.

    A line longer than 40 characters that does not end a sentence absorbs the
    next line, unless that one is blank or starts with a capital letter, a
    Han character, '#', '-' or '*'. Joining repeats while the rule holds.
    """
    rows = text.splitlines()
    joined = []
    cursor = 0
    while cursor < len(rows):
        line = rows[cursor]
        cursor += 1
        while cursor < len(rows) and _joins_next(line, rows[cursor]):
            line = f"{line.rstrip()} {rows[cursor].lstrip()}"
            cursor += 1
        joined.append(line)
    return '\n'.join(joined)


# ── Running heads and footers ─────────────────────────────────────────────────

def strip_repeated_headers_footers(pages_text):
    """Remove running heads and footers from a list of page texts; returns a list.

    The first and last three non-blank lines of each page are tallied; a line
    longer than three characters seen at least max(3, half the page count) times
    is dropped from every page. Fewer than four pages are returned unchanged.
    """
    if len(pages_text) < 4:
        return pages_text
    tally = Counter()
    for page in pages_text:
        visible = [row.strip() for row in page.splitlines() if row.strip()]
        tally.update(visible[:3])
        tally.update(visible[-3:])
    needed = max(3, len(pages_text) * 0.5)
    chrome = {row for row, seen in tally.items() if seen >= needed and len(row) > 3}
    if not chrome:
        return pages_text
    return ['\n'.join(row for row in page.splitlines() if row.strip() not in chrome)
            for page in pages_text]

# ── Metadata records ──────────────────────────────────────────────────────────


def _meta_record(heading: str, creator: str, path: str, kind: str, pages: int = 0) -> dict:
    """Metadata in the shape every converter returns; process_file fills pages later."""
    return dict(title=heading.strip(), author=creator.strip(), source=Path(path).name,
                pages=pages, format=kind)

# ── PDF ───────────────────────────────────────────────────────────────────────

LOW_TEXT_PER_PAGE = 80  # average characters per page below which a PDF is probably scanned


def extract_pdf(path: str) -> tuple[dict, list[str]]:
    """(metadata, text of each page) for a PDF."""
    with fitz.open(path) as pdf:
        info = pdf.metadata or {}
        texts = [page.get_text("text") for page in pdf]
    density = sum(len(t) for t in texts) / max(len(texts), 1)
    if density < LOW_TEXT_PER_PAGE:
        print(f"[WARN] Only about {density:.0f} characters per page; this PDF may be a scan.")
        print("[WARN] This converter has no OCR. Run the doc-to-md router instead so scanned "
              "pages go to local OCR or the visual pipeline.")
    rtl = [number for number, text in enumerate(texts, 1) if RTL_WORD.search(text)]
    if rtl:
        # MuPDF turns such lines round but swaps joined letters (السلام -> السالم) and
        # leaves numbers and Latin words of the same line in screen order.
        shown = ", ".join(map(str, rtl[:10])) + (" ..." if len(rtl) > 10 else "")
        print(f"[WARN] 有 {len(rtl)} 頁（第 {shown} 頁）含由右到左的文字（阿拉伯文、希伯來文等）："
              "PDF 抽出來的連寫字母可能前後對調，同一行的數字和英文也可能換了位置。")
        print("[WARN] 這些頁要對照頁圖校正：doc-to-md <pdf> --ocr off --visual force --vlm-mode pages")
    return info, texts


def pdf_meta_to_dict(raw_meta, path):
    """Title and author from the PDF info dictionary, else the file name and 'Unknown'."""
    return _meta_record(raw_meta.get('title') or Path(path).stem,
                        raw_meta.get('author') or 'Unknown',
                        path, 'PDF', raw_meta.get('page_count') or 0)

# ── EPUB ──────────────────────────────────────────────────────────────────────

EPUB_NON_TEXT_TAGS = ['head', 'nav', 'script', 'style']
EPUB_META_KEYS = ('title', 'creator', 'language', 'identifier')


def _dc_text(entry) -> str:
    """ebooklib returns (value, attributes) pairs; older builds return bare values."""
    return entry[0] if isinstance(entry, tuple) else str(entry)


def _epub_document_text(item) -> str:
    """Visible text of one EPUB document; page chrome, scripts and styles removed."""
    soup = BeautifulSoup(item.get_content(), 'lxml')
    for node in soup.find_all(EPUB_NON_TEXT_TAGS):
        node.decompose()
    flat = soup.get_text(separator='\n')
    return re.sub(r'\n{3,}', '\n\n', flat).strip()


def extract_epub(path: str) -> tuple[dict, list[str]]:
    """(Dublin Core metadata, text of each non-empty spine document)."""
    book = epub.read_epub(path)
    meta = {}
    for key in EPUB_META_KEYS:
        values = book.get_metadata('DC', key)
        if values:
            meta[key] = _dc_text(values[0])
    texts = []
    for document in book.get_items_of_type(ITEM_DOCUMENT):
        try:
            body = _epub_document_text(document)
        except Exception:
            continue  # one unreadable document should not sink the book
        if body:
            texts.append(body)
    return meta, texts


def epub_meta_to_dict(raw_meta, path):
    """Dublin Core title and creator; process_file sets pages to the chapter count."""
    return _meta_record(raw_meta.get('title') or Path(path).stem,
                        raw_meta.get('creator') or 'Unknown', path, 'EPUB')

# ── TXT ───────────────────────────────────────────────────────────────────────


def extract_txt(path: str) -> tuple[dict, list[str]]:
    """(metadata, [whole text]) with the encoding guessed by chardet."""
    data = Path(path).read_bytes()
    codec = detect_encoding(data)
    try:
        text = data.decode(codec, errors='replace')
    except (UnicodeDecodeError, LookupError):  # unknown codec name: fall back to UTF-8
        text = data.decode('utf-8', errors='replace')
    return {'title': Path(path).stem, 'author': 'Unknown', 'format': 'TXT'}, [text]


def txt_meta_to_dict(raw_meta, path):
    """Plain text has no metadata, so title and author come from extract_txt()."""
    return _meta_record(raw_meta.get('title', Path(path).stem),
                        raw_meta.get('author', 'Unknown'), path, 'TXT')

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


# ── Sections and anchors ──────────────────────────────────────────────────────

_TITLE_TRAILER = re.compile(r'[：:。\s]+$')


def _first_rule_hit(line: str):
    for rule, level in _HEADING_RULES:
        hit = rule.match(line)
        if hit:
            return hit, level
    return None, None


def detect_sections(text: str) -> list[dict]:
    """Heading lines found by the patterns above, in reading order.

    Each record holds line_index, level ('chapter', 'part', 'timestamp' ...),
    num, title (trailing colons and full stops removed) and original_line.
    """
    found = []
    for index, raw in enumerate(text.splitlines()):
        line = raw.strip()
        if len(line) < 2:
            continue
        hit, level = _first_rule_hit(line)
        if hit is None:
            continue
        title = hit.group(2).strip() if len(hit.groups()) >= 2 else ''
        found.append({
            'line_index': index,
            'level': level,
            'num': hit.group(1),
            'title': _TITLE_TRAILER.sub('', title),
            'original_line': line,
        })
    return found


# Levels numbered in one running ch-NN series; Word headings get their own h-NN series.
_CHAPTER_LIKE = frozenset({'chapter', 'lecture', 'lesson', 'unit', 'module', 'numbered'})


def assign_anchors(sections):
    """Give every section an Obsidian block id such as ch-03, h-01, part-2 or ts-12-30."""
    running = Counter()
    for sec in sections:
        level, num = sec['level'], sec['num']
        if level == 'heading' or level in _CHAPTER_LIKE:
            series = 'h' if level == 'heading' else 'ch'
            running[series] += 1
            sec['anchor'] = f"{series}-{running[series]:02d}"
        elif level == 'part':
            sec['anchor'] = f"part-{num}"
        elif level == 'timestamp':
            sec['anchor'] = "ts-" + num.replace(':', '-')
        else:
            sec['anchor'] = f"sec-{num}"
    return sections

# ── Markdown output ───────────────────────────────────────────────────────────


def _yaml_quoted(value: str) -> str:
    return '"' + value.replace('"', "'") + '"'


def make_yaml_frontmatter(meta: dict) -> str:
    stamp = datetime.now().strftime('%Y-%m-%d %H:%M')
    fields = (
        ('title', _yaml_quoted(meta.get('title', 'Unknown'))),
        ('author', _yaml_quoted(meta.get('author', 'Unknown'))),
        ('source', f'"{meta.get("source", "")}"'),
        ('format', meta.get('format', 'Unknown')),
        ('pages', meta.get('pages', 0)),
        ('converted_at', f'"{stamp}"'),
    )
    return '\n'.join(['---', *(f"{key}: {value}" for key, value in fields), '---'])


# level -> (heading marks, label); the label shows the number the way the book prints it.
_LABELLED_LEVELS = {
    'chapter': ('##', '第{}章'),
    'part': ('#', '第{}部'),
    'lecture': ('##', '第{}講'),
    'lesson': ('##', '第{}課'),
    'unit': ('##', '第{}單元'),
}


def make_section_heading(sec: dict) -> str:
    """Markdown heading line for one section, ending in its ^anchor when it has one."""
    level, num, title = sec['level'], sec['num'], sec['title']
    suffix = f" {title}" if title else ''
    if level in _LABELLED_LEVELS:
        marks, label = _LABELLED_LEVELS[level]
        line = f"{marks} {label.format(num)}{suffix}"
    elif level == 'timestamp':
        line = f"### {num}{suffix}"
    elif level == 'numbered':
        line = f"## {num}. {title}"
    elif level == 'heading':
        # The document title takes H1, so Word heading 1 starts at ##.
        line = '#' * min(sec.get('depth', 1) + 1, 6) + ' ' + title
    else:
        line = f"## {sec['original_line']}"  # no label for this level: reuse the source line
    anchor = sec.get('anchor', '')
    return f"{line} ^{anchor}" if anchor else line


# validate_kb.py treats this wording as an unfinished summary.
_FILL_IN = "（AI 助手將在此填入{}）"


def section_placeholder(anchor: str) -> str:
    """Summary callout the AI assistant fills in later; the same text for every section."""
    return "\n".join((
        "> [!note] 章節摘要",
        f"> **摘要**：{_FILL_IN.format('本節摘要')}",
        f"> **關鍵字**：{_FILL_IN.format('關鍵字')}",
    ))


def _split_at_headings(rows: list[str], by_line: dict) -> tuple[list[str], list]:
    """(lines before the first heading, [(section, its body lines), ...])."""
    preamble, chunks = [], []
    for index, row in enumerate(rows):
        sec = by_line.get(index)
        if sec is not None:
            chunks.append((sec, []))
        elif chunks:
            chunks[-1][1].append(row)
        else:
            preamble.append(row)
    return preamble, chunks


def build_markdown(meta: dict[str, object], full_text: str, sections: list[dict[str, object]],
                   convert_chinese: bool) -> str:
    """Frontmatter, H1 title, then every section heading with its callout and body.

    sections come from detect_sections() or the Word outline and must already
    carry anchors; convert_chinese turns body text and section titles into
    Taiwan Traditional first (the title in meta is handled by process_file).
    """
    if OPENCC_AVAILABLE and convert_chinese:
        for entry in sections:
            entry['title'] = convert_to_tw(entry['title'])
        full_text = convert_to_tw(full_text)

    out = [make_yaml_frontmatter(meta), '', f"# {meta.get('title', 'Document')}", '']
    if not sections:
        # Nothing looked like a heading: one callout for the whole document.
        out += [section_placeholder('doc-main'), '', full_text]
        return '\n'.join(out)

    preamble, chunks = _split_at_headings(full_text.splitlines(),
                                          {sec['line_index']: sec for sec in sections})
    out.extend(preamble)
    last = len(chunks) - 1
    for position, (sec, body) in enumerate(chunks):
        out += [make_section_heading(sec), '']
        if sec.get('callout', True):
            out += [section_placeholder(sec.get('anchor', '')), '']
        if body:
            content = '\n'.join(body).strip()
            if content:
                out.append(content)
            if position < last:
                out.append('')
    return '\n'.join(out)

# ── Conversion pipeline ───────────────────────────────────────────────────────


def _load_docx(path: str):
    meta, text, sections, notes = extract_docx(path)
    for note in notes:
        print(f"[WARN] {note}")
    return meta, text, sections


def _load_pdf(path: str):
    raw_meta, pages = extract_pdf(path)
    meta = pdf_meta_to_dict(raw_meta, path)
    meta['pages'] = len(pages)
    return meta, '\n'.join(strip_repeated_headers_footers(pages)), None


def _load_epub(path: str):
    raw_meta, chapters = extract_epub(path)
    meta = epub_meta_to_dict(raw_meta, path)
    meta['pages'] = len(chapters)
    return meta, '\n\n'.join(chapters), None


def _load_txt(path: str):
    raw_meta, parts = extract_txt(path)
    return txt_meta_to_dict(raw_meta, path), parts[0], None


# suffix -> loader returning (meta, full text, Word style sections or None)
LOADERS = {'.docx': _load_docx, '.pdf': _load_pdf, '.epub': _load_epub, '.txt': _load_txt}


def _word_outline(sections: list[dict]) -> list[dict]:
    """Shift Word heading depths so the shallowest becomes 1 and mark which get a callout."""
    top = min(sec['depth'] for sec in sections)
    for sec in sections:
        # A file whose outline starts at heading 2 still starts at ## here.
        sec['depth'] = sec['depth'] - top + 1
        # Summaries for the top two heading levels; deeper ones stay plain headings.
        sec['callout'] = sec['depth'] <= 2
    return sections


def _retitle(markdown: str, meta: dict, title: str, author: str) -> str:
    """Put the converted title and author into the frontmatter and the H1 (first hit each)."""
    swaps = (
        (f'title: "{meta.get("title", "")}"', f'title: "{title}"'),
        (f'author: "{meta.get("author", "")}"', f'author: "{author}"'),
        (f'# {meta.get("title", "")}', f'# {title}'),
    )
    for before, after in swaps:
        markdown = markdown.replace(before, after, 1)
    return markdown


def _name_part(text: str, limit: int) -> str:
    """File-name-safe version of a title or author, spaces turned into underscores."""
    kept = re.sub(r'[^\w\s一-鿿-]', '', text)
    return re.sub(r'\s+', '_', kept.strip())[:limit]


def process_file(source_path, out_dir, convert_chinese, force_convert=False):
    """Convert one file and return the path of the Markdown it wrote.

    out_dir is created when missing; convert_chinese asks for Simplified ->
    Traditional conversion, which is skipped for text that is already
    Traditional unless force_convert is set.
    """
    source = Path(source_path)
    suffix = source.suffix.lower()
    print(f"[INFO] Processing: {source.name} ({suffix.upper()[1:]})")

    loader = LOADERS.get(suffix)
    if loader is None:
        print(f"[ERROR] Unsupported format: {suffix}")
        sys.exit(1)
    meta, full_text, style_sections = loader(source_path)
    print(f"[INFO] Text extracted: {len(full_text):,} characters")

    if convert_chinese and not force_convert:
        share = simplified_share(full_text)
        if share < SIMPLIFIED_SHARE:
            convert_chinese = False
            print(f"[INFO] 原文已是繁體（簡體字 {share:.1%}），不做簡轉繁，避免改到用詞；"
                  "夾雜的簡體段落維持原樣，要轉加 --force-convert-chinese。")

    # Word paragraphs are already whole; the PDF clean-up would strip list
    # indentation and drop short numeric paragraphs.
    if suffix != '.docx':
        full_text = merge_broken_paragraphs(clean_text_block(full_text))

    if style_sections:
        outline = _word_outline(style_sections)
        print("[INFO] Sections taken from Word heading styles")
    else:
        if suffix == '.docx':
            print("[WARN] Word 檔沒有用標題樣式，改用文字樣式（第一章、1. 等）判斷章節。")
        outline = detect_sections(full_text)
    outline = assign_anchors(outline)
    print(f"[INFO] Found {len(outline)} sections")

    markdown = build_markdown(meta, full_text, outline, convert_chinese)

    # The file name and the frontmatter use the converted title and author too.
    shown_title = meta.get('title', source.stem)
    shown_author = meta.get('author', 'Unknown')
    if OPENCC_AVAILABLE and convert_chinese:
        shown_title, shown_author = convert_to_tw(shown_title), convert_to_tw(shown_author)
        markdown = _retitle(markdown, meta, shown_title, shown_author)
    title_part = _name_part(shown_title, 50)
    author_part = _name_part(shown_author, 20)
    if author_part and author_part != 'Unknown':
        file_name = f"{author_part}_{title_part}_知識庫.md"
    else:
        file_name = f"{title_part}_知識庫.md"

    target = Path(out_dir) / file_name
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        # A rerun must not silently replace summaries someone already filled in.
        backup = target.with_name(f"{target.name}.bak-{datetime.now():%Y%m%d-%H%M%S}")
        shutil.copyfile(target, backup)
        print(f"[WARN] 已有同名知識庫，舊檔先備份到：{backup}")
    # The fingerprint lets validate_kb.py notice a summary pass that also edited the text.
    markdown = stamp_body(markdown)
    target.write_text(markdown, encoding='utf-8')

    to_fill = sum(1 for sec in outline if sec.get('callout', True))
    print(f"[INFO] Wrote {target} ({target.stat().st_size:,} bytes)")
    print(f"[INFO] Summary callouts to fill: {to_fill}")
    return str(target)

# ── Command line ──────────────────────────────────────────────────────────────

CLI_EXAMPLES = """
Examples:
  python3 doc_to_md.py notes.pdf
  python3 doc_to_md.py --auto class-recording.txt -o ./100_Todo/projects/doc-to-md/class/
  python3 doc_to_md.py handbook.docx -o ./100_Todo/projects/doc-to-md/handbook/
  python3 doc_to_md.py --no-convert-chinese novel.epub -o ./100_Todo/projects/doc-to-md/novel/
"""

# On/off switches, in the order --help lists them.
CLI_SWITCHES = (
    ('--auto', 'Detect the format from the file name (always on; accepted for older scripts)'),
    ('--no-convert-chinese', 'Keep Simplified Chinese as written instead of converting to Traditional'),
    ('--force-convert-chinese', 'Convert to Traditional even when the text already looks Traditional'),
)


_EXAMPLES_AS_WRITTEN = argparse.RawDescriptionHelpFormatter  # keeps the epilog's line breaks


def main():
    cli = argparse.ArgumentParser(
        description='Turn a PDF, EPUB, TXT or DOCX file into clean Markdown with section anchors '
                    'and summary callouts',
        epilog=CLI_EXAMPLES,
        formatter_class=_EXAMPLES_AS_WRITTEN,
    )
    cli.add_argument('input', help='File to convert: PDF, EPUB, TXT or DOCX')
    for flag, explanation in CLI_SWITCHES:
        cli.add_argument(flag, help=explanation, action='store_true')
    cli.add_argument('-o', '--output-dir',
                     help='Folder for the Markdown (default: the folder holding the input)')
    opts = cli.parse_args()

    source = os.path.expanduser(opts.input)
    if not os.path.isfile(source):
        print(f"[ERROR] Input file does not exist: {source}")
        sys.exit(1)
    target_dir = os.path.expanduser(opts.output_dir) if opts.output_dir else str(Path(source).parent)
    check_deps(Path(source).suffix)

    convert = not opts.no_convert_chinese
    if convert and not OPENCC_AVAILABLE:
        print("[WARN] OpenCC is not installed; Chinese text is kept as written")
        convert = False
    if opts.no_convert_chinese and opts.force_convert_chinese:
        cli.error('--no-convert-chinese 與 --force-convert-chinese 不能同時使用')

    written = process_file(source, target_dir, convert, opts.force_convert_chinese)
    for line in ("", "[DONE] Markdown saved to:", f"  {written}", "",
                 "Next: ask the AI assistant to open this file and fill every 章節摘要 callout."):
        print(line)


if __name__ == '__main__':
    main()
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_DOC_TO_MD_PY_66D9C3786D

# doc-to-md/scripts/install.bat
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/install.bat")"
python3 - "{{SYNC_ROOT}}/skills/doc-to-md/scripts/install.bat" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_INSTALL_BAT_63EC789819'
import base64
from pathlib import Path
import sys
payload = """QGVjaG8gb2ZmDQpzZXRsb2NhbCBFbmFibGVEZWxheWVkRXhwYW5zaW9uIEVuYWJsZUV4dGVuc2lv
bnMNCnJlbSBLZWVwIGV2ZXJ5IGxpbmUgYWJvdmUgY2hjcCBwdXJlIEFTQ0lJOiBiZWZvcmUgdGhl
IHN3aXRjaCwgY21kIHJlYWRzIHRoaXMgZmlsZSBpbiB0aGUNCnJlbSBsb2NhbCBjb2RlIHBhZ2Us
IHdoZXJlIFVURi04IGJ5dGVzIGNhbiBzd2FsbG93IGEgbGluZSBicmVhay4NCmNoY3AgNjUwMDEg
Pm51bCAyPm51bA0KdGl0bGUgZG9jLXRvLW1kIOacrOapn+eSsOWig+WuieijnQ0KDQplY2hvLg0K
ZWNobyA9PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT0NCmVjaG8g
ICBkb2MtdG8tbWQg5pys5qmf55Kw5aKD5a6J6KOd77yIV2luZG93c++8iQ0KZWNobyA9PT09PT09
PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT0NCmVjaG8uDQoNCnNldCAiREVT
VD0lVVNFUlBST0ZJTEUlXC5jb2RleFxkb2MtdG8tbWQiDQpzZXQgIkhFUkU9JX5kcDAiDQpzZXQg
IlBLRz0lSEVSRSVza2lsbCINCnNldCAiVU5QQUNLRUQ9Ig0Kc2V0ICJWUFk9JURFU1QlXHZlbnZc
U2NyaXB0c1xweXRob24uZXhlIg0Kc2V0ICJPQ1JfRVhUUkE9MCINCg0KcmVtIOWPg+aVuOWPquac
ieWFqeeoruWvq+azle+8muS4jeW4tuWPg+aVuO+8jOaIluWPquW4tiAtLXdpdGgtb2NyDQppZiAi
JX4xIj09IiIgZ290byA6YXJnc19vaw0KaWYgIiV+MSI9PSItLXdpdGgtb2NyIiAoDQogICAgc2V0
ICJPQ1JfRVhUUkE9MSINCiAgICBnb3RvIDphcmdzX29rDQopDQplY2hvIOWPquaOpeWPl+S4gOWA
i+mBuOeUqOWPg+aVuO+8mmluc3RhbGwuYmF0IFstLXdpdGgtb2NyXQ0KZXhpdCAvYiAyDQo6YXJn
c19vaw0KDQpyZW0g5oqA6IO95L6G5rqQ5L6d5bqP5om+5LiJ5YCL5Zyw5pa577yaDQpyZW0gICAx
LiDlronoo53ljIXml4HpgornmoQgc2tpbGwg6LOH5paZ5aS+77yM5Lmf5bCx5piv5Y6f5aeL5aSW
5bGk5a6J6KOd5YyFDQpyZW0gICAyLiDmnKzmqpTmiYDlnKggc2NyaXB0cyDnmoTkuIrkuIDlsaTv
vIzkuZ/lsLHmmK8gTGF6eVBhY2sg5YWn5bWM55qEIHNraWxsc1xkb2MtdG8tbWRcc2NyaXB0c1xp
bnN0YWxsLmJhdA0KcmVtICAgMy4g5a6J6KOd5YyF6KOh6YKE5rKS6Kej6ZaL55qEIHNraWxsLnpp
cO+8jOWFiOino+WIsOaaq+WtmOizh+aWmeWkvg0KaWYgbm90IGV4aXN0ICIlUEtHJVxzY3JpcHRz
XHJlcXVpcmVtZW50cy50eHQiIGZvciAlJUQgaW4gKCIlSEVSRSUuLiIpIGRvIHNldCAiUEtHPSUl
fmZEIg0KaWYgZXhpc3QgIiVQS0clXHNjcmlwdHNccmVxdWlyZW1lbnRzLnR4dCIgZ290byA6cGtn
X2NoZWNrDQppZiBleGlzdCAiJUhFUkUlc2tpbGwuemlwIiBnb3RvIDp1bnBhY2tfemlwDQplY2hv
IHJlcXVpcmVtZW50cy50eHQg5ZKMIHNraWxsLnppcCDpg73kuI3lnKjpoJDmnJ/kvY3nva7vvJro
q4vnorroqo3lronoo53ljIXmnInmlbTljIXop6Plo5PvvIzmiJbkuIkgQWdlbnQg5YWx55So55qE
IGRvYy10by1tZCBza2lsbCDlt7LntpPoo53lpb3jgIINCmdvdG8gOmFib3J0DQoNCjp1bnBhY2tf
emlwDQpzZXQgIlVOUEFDS0VEPSVURU1QJVxkb2MtdG8tbWQtc2tpbGwtJVJBTkRPTSUlUkFORE9N
JSINCnNldCAiRDJNX1pJUF9GSUxFPSVIRVJFJXNraWxsLnppcCINCnNldCAiRDJNX1VOWklQX1RP
PSVVTlBBQ0tFRCUiDQplY2hvIFvmupblgpldIOWFiOaKiiBza2lsbC56aXAg6Kej5Yiw5pqr5a2Y
6LOH5paZ5aS+Li4uDQpwb3dlcnNoZWxsIC1FeGVjdXRpb25Qb2xpY3kgQnlwYXNzIC1Ob0xvZ28g
LU5vUHJvZmlsZSAtQ29tbWFuZCAiRXhwYW5kLUFyY2hpdmUgLURlc3RpbmF0aW9uUGF0aCAkZW52
OkQyTV9VTlpJUF9UTyAtTGl0ZXJhbFBhdGggJGVudjpEMk1fWklQX0ZJTEUgLUZvcmNlIiA+bnVs
DQppZiBlcnJvcmxldmVsIDEgKA0KICAgIGVjaG8gc2tpbGwuemlwIOino+S4jemWi+OAguiri+WF
iOaKiuaVtOWAi+WuieijneWMheino+Wjk+e4ru+8jOWGjeWft+ihjCBpbnN0YWxsLmJhdOOAgg0K
ICAgIGdvdG8gOmFib3J0DQopDQpzZXQgIlBLRz0lVU5QQUNLRUQlXHNraWxsIg0KDQo6cGtnX2No
ZWNrDQppZiBleGlzdCAiJVBLRyVcc2NyaXB0c1xyZXF1aXJlbWVudHMudHh0IiBnb3RvIDpwa2df
b2sNCmVjaG8g57y65bCRICVQS0clXHNjcmlwdHNccmVxdWlyZW1lbnRzLnR4dA0KZWNobyDlrono
o53ljIXlj6/og73kuI3lrozmlbTvvIzoq4vph43mlrDkuIvovInlvozlho3oqabkuIDmrKHjgIIN
CmdvdG8gOmFib3J0DQo6cGtnX29rDQoNCnJlbSAtLS0tIDEvMyDmjJHpgbggUHl0aG9uIC0tLS0N
CnJlbSDpnIDopoHnnJ/mraPnmoQgUHl0aG9uIDMuMTAg5Lul5LiK77yaMy45IOW3suWBnOatoue2
reitt++8jOaWsOeJiCBQeU11UERGIOS5n+S4jeWGjeaUr+aPtOOAgg0KcmVtIOWFiOeUseaWsOWI
sOiIiuippiBweSDllZ/li5XlmajvvIzlho3oqaYgcHl0aG9uIOiIhyBweXRob24z77ybTWljcm9z
b2Z0IFN0b3JlIOaUvuWcqCBXaW5kb3dzQXBwcyDnmoTlgYfmjbflvpHkuIDlvovot7PpgY7jgIIN
CmVjaG8gWzEvM10g5bCL5om+IFB5dGhvbiAzLjEwIOS7peS4iueahOebtOitr+WZqC4uLg0Kc2V0
ICJQWV9DTUQ9Ig0Kc2V0ICJQWV9WRVI9Ig0KZm9yICUlTSBpbiAoMTQgMTMgMTIgMTEgMTApIGRv
IGlmIG5vdCBkZWZpbmVkIFBZX0NNRCBjYWxsIDp0cnlfcHl0aG9uIHB5IC0zLiUlTQ0KZm9yICUl
QyBpbiAoInB5IC0zIiAicHl0aG9uIiAicHl0aG9uMyIpIGRvIGlmIG5vdCBkZWZpbmVkIFBZX0NN
RCBjYWxsIDp0cnlfcHl0aG9uICUlfkMNCmlmIGRlZmluZWQgUFlfQ01EIGdvdG8gOnB5dGhvbl9v
aw0KZWNoby4NCmVjaG8g6YCZ5Y+w6Zu76IWm5LiK5om+5LiN5Yiw5Y+v55So55qEIFB5dGhvbiAz
LjEwIOaIluabtOaWsOeJiOacrOOAgg0KZWNoby4NCmVjaG8g6KuL54Wn5LiL6Z2i5q2l6amf5YWI
5oqKIFB5dGhvbiDoo53lpb3vvJoNCmVjaG8gICAxLiDmiZPplosgaHR0cHM6Ly93d3cucHl0aG9u
Lm9yZy9kb3dubG9hZHMvDQplY2hvICAgMi4g5LiL6LyJ5Lim5a6J6KOdIFB5dGhvbiAzLjEyIOaI
luabtOaWsOeahOeJiOacrA0KZWNobyAgIDMuIFdpbmRvd3Mg5a6J6KOd55Wr6Z2i5LiK5LiA5a6a
6KaB5Yu+6YG4IEFkZCBQeXRob24gdG8gUEFUSA0KZWNobyAgIDQuIOijneWujOW+jOmXnOaOiemA
meWAi+imlueql++8jOmHjeaWsOWft+ihjCBpbnN0YWxsLmJhdA0KZWNoby4NCmVjaG8g5q2j5Zyo
55So54CP6Ka95Zmo5omT6ZaLIFB5dGhvbiDkuIvovInpoIEuLi4NCnN0YXJ0ICIiIGh0dHBzOi8v
d3d3LnB5dGhvbi5vcmcvZG93bmxvYWRzLw0KZ290byA6YWJvcnQNCjpweXRob25fb2sNCmVjaG8g
ICAg5o6h55SoIFB5dGhvbiAlUFlfVkVSJe+8miVQWV9DTUQlDQoNCnJlbSAtLS0tIDIvMyDomZvm
k6znkrDlooPvvJrmspLmnInlsLHlu7rnq4vvvIzlo57kuobmiJblpKroiIrlsLHph43lu7ogLS0t
LQ0KZWNoby4NCmVjaG8gWzIvM10g5rqW5YKZ6Jmb5pOs55Kw5aKDLi4uDQppZiBub3QgZXhpc3Qg
IiVERVNUJSIgbWQgIiVERVNUJSINCmlmIG5vdCBleGlzdCAiJVZQWSUiIGdvdG8gOnZlbnZfY3Jl
YXRlDQpyZW0gdmVudiDoo6HnmoQgUHl0aG9uIOS9juaWvCAzLjEwIOaIluagueacrOi3keS4jeWL
leaZgu+8jOS4i+S4gOihjOacg+WbnuWCs+e1kOadn+S7o+eivCAxDQoiJVZQWSUiIC1jICJpbXBv
cnQgc3lzOyByYWlzZSBTeXN0ZW1FeGl0KHN5cy52ZXJzaW9uX2luZm8gPCAoMywgMTApKSIgPm51
bCAyPm51bA0KaWYgbm90IGVycm9ybGV2ZWwgMSAoDQogICAgZWNobyAgICDmsr/nlKjnj77mnInn
moTomZvmk6znkrDlooMNCiAgICBnb3RvIDp2ZW52X3JlYWR5DQopDQplY2hvICAgIOePvuacieiZ
m+aTrOeSsOWig+W3sue2k+S4jeiDveeUqO+8jOWIquaOiemHjeW7ui4uLg0Kcm1kaXIgL1MgL1Eg
IiVERVNUJVx2ZW52IiA+bnVsIDI+bnVsDQppZiBleGlzdCAiJVZQWSUiIGdvdG8gOnZlbnZfcmVh
ZHkNCjp2ZW52X2NyZWF0ZQ0KJVBZX0NNRCUgLW0gdmVudiAiJURFU1QlXHZlbnYiDQppZiBlcnJv
cmxldmVsIDEgKA0KICAgIGVjaG8gICAg6Jmb5pOs55Kw5aKD5bu656uL5aSx5pWX77yM6KuL5oiq
5ZyW57Wm6ICB5bir44CCDQogICAgZ290byA6YWJvcnQNCikNCmVjaG8gICAg6Jmb5pOs55Kw5aKD
5bu65ZyoICVERVNUJVx2ZW52DQo6dmVudl9yZWFkeQ0KDQpyZW0gLS0tLSAzLzMg5aWX5Lu244CB
6IWz5pys6IiH5ZWf5YuV5ZmoIC0tLS0NCmVjaG8uDQplY2hvIFszLzNdIOWuieijneaIluWNh+e0
miBQeXRob24g5aWX5Lu277yM5aSn57SE6KaB5LiA5YWp5YiG6ZCYLi4uDQoiJVZQWSUiIC1tIHBp
cCBpbnN0YWxsIC0tdXBncmFkZSAtLXF1aWV0IHBpcA0KIiVWUFklIiAtbSBwaXAgaW5zdGFsbCAt
LXVwZ3JhZGUgLS1xdWlldCAtciAiJVBLRyVcc2NyaXB0c1xyZXF1aXJlbWVudHMudHh0Ig0KaWYg
ZXJyb3JsZXZlbCAxICgNCiAgICBlY2hvICAgIOWll+S7tuaykuacieijneaIkOWKn++8jOiri+aK
iuS4iumdoueahOmMr+iqpOioiuaBr+aIquWclue1puiAgeW4q+OAgg0KICAgIGdvdG8gOmFib3J0
DQopDQplY2hvICAgIOWll+S7tumDveijneWlveS6hg0KcmVtIOmBuOmFje+8mumBuOaqlOimlueq
l+eahOaLluaLieWKn+iDve+8m+ijneS4jei1t+S+huWPquacg+WwkeS6huaLluaLie+8jOaMiemI
lemBuOaqlOeFp+W4uOWPr+eUqA0KaWYgZXhpc3QgIiVQS0clXHNjcmlwdHNccmVxdWlyZW1lbnRz
LWRuZC50eHQiICIlVlBZJSIgLW0gcGlwIGluc3RhbGwgLS11cGdyYWRlIC0tcXVpZXQgLXIgIiVQ
S0clXHNjcmlwdHNccmVxdWlyZW1lbnRzLWRuZC50eHQiDQppZiBlcnJvcmxldmVsIDEgZWNobyAg
ICDmi5bmi4nlpZfku7YgdGtpbnRlcmRuZDIg5rKS6KOd5oiQ5Yqf77yM6YG45qqU6KaW56qX54Wn
5qij6IO955So5oyJ6YiV6YG45qqU44CCDQp2ZXIgPm51bA0KDQpyZW0gT0NSIOebuOmXnOaqlOah
iOS4gOW+i+WFiOaUvumAsuWOu++8m+acieW4tiAtLXdpdGgtb2NyIOaJjeWuieijnSBPQ1Ig5aWX
5Lu25Lim6aCQ54ax5qih5Z6LDQpmb3IgJSVGIGluIChvY3JfdG9fbWQucHkgb2NyX3Jldmlldy5w
eSByZXF1aXJlbWVudHMtb2NyLnR4dCkgZG8gKA0KICAgIGNvcHkgL1kgIiVQS0clXHNjcmlwdHNc
JSVGIiAiJURFU1QlXCIgPm51bA0KICAgIGlmIGVycm9ybGV2ZWwgMSBleGl0IC9iIDENCikNCmlm
IG5vdCAiJU9DUl9FWFRSQSUiPT0iMSIgZ290byA6b2NyX2RvbmUNCiIlVlBZJSIgLW0gcGlwIGlu
c3RhbGwgLS11cGdyYWRlIC1yICIlREVTVCVccmVxdWlyZW1lbnRzLW9jci50eHQiDQppZiBlcnJv
cmxldmVsIDEgZXhpdCAvYiAxDQoiJVZQWSUiICIlREVTVCVcb2NyX3RvX21kLnB5IiAtLWRvY3Rv
ciAtLXdhcm11cA0KaWYgZXJyb3JsZXZlbCAxIGV4aXQgL2IgMQ0KOm9jcl9kb25lDQoNCnJlbSDl
hbbppJjovYnmj5vohbPmnKzoiIfpnIDmsYLmqpTvvJvku7vkvZXkuIDlgIvopIfoo73lpLHmlZfl
sLHljbDlh7rkvobmupDoiIfnm67nmoTlnLDlvozlgZzkuIsNCmZvciAlJUYgaW4gKGRvY190b19t
ZC5weSBkb2NfbWRfcm91dGVyLnB5IGNvbWJpbmVkX2tiLnB5IHZsbV9wcmVwLnB5IHZhbGlkYXRl
X2tiLnB5IHBhY2thZ2Vfa2IucHkgcmVxdWlyZW1lbnRzLnR4dCkgZG8gKA0KICAgIGNvcHkgL1kg
IiVQS0clXHNjcmlwdHNcJSVGIiAiJURFU1QlXCIgPm51bA0KICAgIGlmIGVycm9ybGV2ZWwgMSAo
DQogICAgICAgIHNldCAiQkFEX0NPUFk9JSVGIg0KICAgICAgICBnb3RvIDpjb3B5X2ZhaWxlZA0K
ICAgICkNCikNCmZvciAlJUYgaW4gKGRvY190b19tZC5weSBkb2NfbWRfcm91dGVyLnB5KSBkbyAo
DQogICAgaWYgbm90IGV4aXN0ICIlREVTVCVcJSVGIiAoDQogICAgICAgIGVjaG8gICAg5a6J6KOd
6LOH5paZ5aS+6KOh5om+5LiN5YiwICUlRu+8jOiri+aIquWclue1puiAgeW4q+OAgg0KICAgICAg
ICBnb3RvIDphYm9ydA0KICAgICkNCikNCg0KcmVtIOavj+WAi+WVn+WLleWZqOWPquWBmuS4gOS7
tuS6i++8mueUqCB2ZW52IOeahCBQeXRob24g5Z+36KGM5bCN5oeJ6IWz5pys77yM5Y+D5pW45Y6f
5bCB5LiN5YuV5b6A5LiL5YKzDQpjYWxsIDp3cml0ZV9sYXVuY2hlciBkb2MtdG8tbWQgZG9jX21k
X3JvdXRlci5weQ0KY2FsbCA6d3JpdGVfbGF1bmNoZXIgZG9jLXRvLW1kLXRleHQgZG9jX3RvX21k
LnB5DQpjYWxsIDp3cml0ZV9sYXVuY2hlciB2bG0tdG8tbWQgdmxtX3ByZXAucHkNCmNhbGwgOndy
aXRlX2xhdW5jaGVyIGRvYy10by1tZC1wYWNrYWdlIHBhY2thZ2Vfa2IucHkNCmNhbGwgOndyaXRl
X2xhdW5jaGVyIGRvYy10by1tZC12YWxpZGF0ZSB2YWxpZGF0ZV9rYi5weQ0KDQpyZW0gLS0tLSDm
lLblsL7mqqLmn6UgLS0tLQ0KZWNoby4NCmVjaG8g5pS25bC+5qqi5p+l77ya56K66KqN55Kw5aKD
6IiH5q+P5pSv6IWz5pys6YO96IO95ZWf5YuVLi4uDQoiJVZQWSUiIC1jICJpbXBvcnQgc3lzOyBw
cmludCgndmVudiBQeXRob24g5Y+v5Lul5Z+36KGM77yaJywgc3lzLnZlcnNpb24uc3BsaXQoKVsw
XSkiDQppZiBlcnJvcmxldmVsIDEgKA0KICAgIGVjaG8gICAgdmVudiDoo6HnmoQgUHl0aG9uIOi3
keS4jei1t+S+hu+8jOiri+aIquWclue1puiAgeW4q+OAgg0KICAgIGdvdG8gOmFib3J0DQopDQoi
JVZQWSUiIC1jICJpbXBvcnQgZml0eiwgbHhtbCwgb3BlbmNjLCBlYm9va2xpYiwgYnM0LCBjaGFy
ZGV0OyBwcmludCgn5b+F6KaB5aWX5Lu26YO96IO95Yyv5YWlJykiDQppZiBlcnJvcmxldmVsIDEg
KA0KICAgIGVjaG8uDQogICAgZWNobyAgICDmnInlpZfku7bljK/lhaXlpLHmlZfvvIznnJ/mraPn
moTpjK/oqqTljp/lm6DljbDlnKjkuIrpnaLvvIzoq4vmiKrlnJbntabogIHluKvjgIINCiAgICBl
Y2hvICAgIOacgOW4uOimi+eahOWOn+WboOaYryBQeXRob24g54mI5pys5oiW5p625qeL5LiN55u4
5a6577yM5oiWIFdpbmRvd3Mg5bCR5LqG5b+F6KaB55qE5Z+36KGM55Kw5aKD44CCDQogICAgZ290
byA6YWJvcnQNCikNCmZvciAlJVMgaW4gKGRvY19tZF9yb3V0ZXIucHkgY29tYmluZWRfa2IucHkg
ZG9jX3RvX21kLnB5IHZhbGlkYXRlX2tiLnB5IHZsbV9wcmVwLnB5IHBhY2thZ2Vfa2IucHkpIGRv
ICgNCiAgICAiJVZQWSUiICIlREVTVCVcJSVTIiAtLWhlbHANCiAgICBpZiBlcnJvcmxldmVsIDEg
KA0KICAgICAgICBlY2hvLg0KICAgICAgICBlY2hvICAgICUlUyAtLWhlbHAg5rKS5pyJ6YCa6YGO
77yM55yf5q2j55qE6Yyv6Kqk5Y6f5Zug5Y2w5Zyo5LiK6Z2i77yM6KuL5oiq5ZyW57Wm6ICB5bir
44CCDQogICAgICAgIGdvdG8gOmFib3J0DQogICAgKQ0KKQ0KDQppZiBkZWZpbmVkIFVOUEFDS0VE
IHJtZGlyIC9TIC9RICIlVU5QQUNLRUQlIiA+bnVsIDI+bnVsDQoNCmVjaG8gICAg5YWo6YOo6YCa
6YGODQplY2hvLg0KZWNobyA9PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09
PT09PT0NCmVjaG8gICBkb2MtdG8tbWQg5a6J6KOd5a6M5oiQDQplY2hvID09PT09PT09PT09PT09
PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PQ0KZWNoby4NCmVjaG8g6L2J5o+b5Zmo55qE
IFB5dGhvbiDnkrDlooPlt7LntpPmlL7lnKjvvJolREVTVCUNCmVjaG8g5aaC5p6c5L2g5piv54Wn
IExhenlQYWNrIOaWh+S7tuS4gOatpeatpeWBmu+8jOWFseeUqCBza2lsbCDnmoTkvY3nva7mmK/v
vJoNCmVjaG8gJVBLRyUNCmVjaG8g5o6l6JGX5oqKIENvZGV444CBQ2xhdWRl44CBQW50aUdyYXZp
dHkg6YO96YeN5paw6ZaL5ZWf5LiA5qyh77yM6K6TIHNraWxsIOeahCBtZXRhZGF0YSDph43mlrDo
vInlhaXjgIINCmVjaG8uDQplY2hvIOaDs+ebtOaOpeWcqOWRveS7pOWIl+i9ieaqlO+8mg0KZWNo
byAiJURFU1QlXGRvYy10by1tZC5iYXQiIEM6XFVzZXJzXOS9oOeahOWQjeWtl1xEZXNrdG9wXG15
Ym9vay5wZGYgLW8gQzpcVXNlcnNc5L2g55qE5ZCN5a2XXERlc2t0b3BcDQplY2hvLg0KcGF1c2UN
CmV4aXQgL2IgMA0KDQo6Y29weV9mYWlsZWQNCmVjaG8gICAgJUJBRF9DT1BZJSDopIfoo73lpLHm
lZfjgIINCmVjaG8gICAg5b6e77yaJVBLRyVcc2NyaXB0c1wlQkFEX0NPUFklDQplY2hvICAgIOWI
sO+8miVERVNUJVwNCmdvdG8gOmFib3J0DQoNCjphYm9ydA0KcGF1c2UNCmV4aXQgL2IgMQ0KDQo6
dHJ5X3B5dGhvbg0KaWYgZGVmaW5lZCBQWV9DTUQgZXhpdCAvYiAwDQpyZW0g5pS25Yiw55qE5Y+D
5pW45ZCI6LW35L6G5bCx5piv5LiA5YCL5ZWf5YuV5oyH5Luk77yM5L6L5aaCIHB5IC0zLjEy77yb
5Y+q5o6l5Y+X55yf5q2j55qEIDMuMTAg5Lul5LiK55u06K2v5Zmo77yMV2luZG93c0FwcHMg5o23
5b6R5LiN566XDQpmb3IgL2YgInVzZWJhY2txIHRva2Vucz0xLDIgZGVsaW1zPXwiICUlYSBpbiAo
YCUqIC1jICJpbXBvcnQgc3lzOyBleGU9c3lzLmV4ZWN1dGFibGU7IGdvb2Q9c3lzLnZlcnNpb25f
aW5mbyA+PSAoMywgMTApIGFuZCAnV2luZG93c0FwcHMnIG5vdCBpbiBleGU7IGdvb2QgYW5kIHBy
aW50KCcuJy5qb2luKG1hcChzdHIsIHN5cy52ZXJzaW9uX2luZm9bOjJdKSksIGV4ZSwgc2VwPSd8
JykiIDJePm51bGApIGRvICgNCiAgICBzZXQgIlBZX1ZFUj0lJWEiDQogICAgc2V0ICJQWV9DTUQ9
JSoiDQopDQpleGl0IC9iIDANCg0KOndyaXRlX2xhdW5jaGVyDQpyZW0g56ys5LiA5YCL5Y+D5pW4
5piv5ZWf5YuV5Zmo5ZCN56ix77yM5LiN5ZCr5Ymv5qqU5ZCN77yb56ys5LqM5YCL5Y+D5pW45piv
5a6D6KaB6L2J5ZG85Y+r55qEIFB5dGhvbiDohbPmnKwNCigNCmVjaG8gQGVjaG8gb2ZmDQplY2hv
ICIlVlBZJSIgIiVERVNUJVwlfjIiICUlKg0KKSA+ICIlREVTVCVcJX4xLmJhdCINCmV4aXQgL2Ig
MA0K"""
Path(sys.argv[1]).write_bytes(base64.b64decode(payload))
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_INSTALL_BAT_63EC789819

# doc-to-md/scripts/install.sh
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/install.sh")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/scripts/install.sh" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_INSTALL_SH_E076E43CB8'
#!/bin/bash
# doc-to-md 本機執行環境安裝（macOS / Linux）
# 在 ~/.codex/doc-to-md 建立虛擬環境、裝好套件，再放進轉換腳本與幾個啟動器，
# 之後就能把 PDF、EPUB、TXT 等文件轉成 Markdown 知識庫。
#
# 執行方式：開 Terminal，把這個檔案拖進視窗，按 Enter。
#   bash install.sh             只裝文字與 VLM 轉換
#   bash install.sh --with-ocr  另外裝本機 OCR 套件並預熱模型

set -e

ocr_extra=0
case "${1:-}" in
    "") ;;
    --with-ocr) ocr_extra=1 ;;
    *) echo "只接受一個選用參數：bash install.sh [--with-ocr]"; exit 2 ;;
esac

RT_HOME="$HOME/.codex/doc-to-md"
HERE="$(cd "$(dirname "$0")" && pwd)"
UNPACKED=""

drop_unpacked() {
    if [ -n "${UNPACKED:-}" ]; then rm -rf "$UNPACKED"; fi
}
trap drop_unpacked EXIT

has_reqs() { [ -f "$1/scripts/requirements.txt" ]; }

# 技能來源依序找三個地方：
#   1. 安裝包旁邊的 skill/ 資料夾（原始外層安裝包）
#   2. 本檔所在 scripts/ 的上一層（LazyPack 內嵌的 skills/doc-to-md/scripts/install.sh）
#   3. 安裝包裡還沒解開的 skill.zip，先解到暫存資料夾
PKG="$HERE/skill"
has_reqs "$PKG" || PKG="$(cd "$HERE/.." && pwd)"

if ! has_reqs "$PKG"; then
    if [ ! -f "$HERE/skill.zip" ]; then
        echo "requirements.txt 和 skill.zip 都不在預期位置：請確認安裝包有整包解壓，或三 Agent 共用的 doc-to-md skill 已經裝好。"
        exit 1
    fi
    UNPACKED="$(mktemp -d "${TMPDIR:-/tmp}/doc-to-md-skill.XXXXXX")"
    echo "📦 先把 skill.zip 解到暫存資料夾..."
    unzip -q "$HERE/skill.zip" -d "$UNPACKED"
    PKG="$UNPACKED/skill"
fi

if ! has_reqs "$PKG"; then
    echo "缺少 $PKG/scripts/requirements.txt"
    echo "安裝包可能不完整，請重新下載後再試一次。"
    exit 1
fi

printf '\n=============================================\n'
printf '  doc-to-md 本機環境安裝\n'
printf '=============================================\n\n'

# ---- 1/3 挑選 Python -------------------------------------------------------
# 最低 3.10：macOS 內建的 /usr/bin/python3 是 3.9，官方已停止維護，新版 PyMuPDF 也不再支援。
# 第一順位是 uv 管理的 3.12，和三 Agent 共用 Python 工具包屬於同一系列；
# 3.12 只是相容上限，不是鎖定版本。沒有 uv 才改找 PATH 上由新到舊的 python3.x。
NEED_MINOR=10
PY=""
echo "🔍 [1/3] 尋找 Python 3.$NEED_MINOR 以上的直譯器..."

if command -v uv >/dev/null 2>&1; then
    uv python install 3.12 --quiet 2>/dev/null || true
    uv_py="$(uv python find 3.12 2>/dev/null || true)"
    if [ -n "$uv_py" ] && [ -x "$uv_py" ]; then
        PY="$uv_py"
        echo "   ✅ 採用 uv 提供的 Python：$uv_py"
    fi
fi

if [ -z "$PY" ]; then
    # 依序試 python3.14、3.13 … 3.10，最後才是不帶次版本的 python3
    for n in 14 13 12 11 10 ""; do
        exe="python3${n:+.$n}"
        # 找不到這個名字就試下一個；找得到就請它回報自己的「主.次」版本
        command -v "$exe" >/dev/null 2>&1 || continue
        mm=$("$exe" -c 'import sys; print(*sys.version_info[:2], sep=".")' 2>/dev/null || true)
        if [ "${mm%%.*}" = 3 ] && [ "${mm#*.}" -ge "$NEED_MINOR" ] 2>/dev/null; then
            PY="$exe"
            echo "   ✅ 採用 $exe（Python $mm）"
            break
        fi
        echo "   ⏭️  $exe 是 $mm，低於 3.$NEED_MINOR，略過"
    done
fi

if [ -z "$PY" ]; then
    cat <<'NO_PYTHON'

   ❌ 這台電腦上沒有 Python 3.10 或更新的版本

   最省事的做法是先裝 uv，它會自己抓合適的 Python：
   👉 brew install uv
   也可以到 https://www.python.org/downloads/ 下載最新版 Python
   裝好之後把 Terminal 整個關掉重開，再拖一次這個檔案進來執行

NO_PYTHON
    case "$(uname -s)" in
        Darwin) open "https://www.python.org/downloads/" || true ;;
    esac
    exit 1
fi

# ---- 2/3 虛擬環境 ----------------------------------------------------------
VENV="$RT_HOME/venv"
VPY="$VENV/bin/python3"

echo ""
echo "📦 [2/3] 準備虛擬環境..."
mkdir -p "$RT_HOME"

if [ ! -d "$VENV" ]; then
    "$PY" -m venv "$VENV"
    echo "   ✅ 已在 $VENV 建好虛擬環境"
elif "$VPY" -c "import sys; raise SystemExit(sys.version_info < (3, $NEED_MINOR))" 2>/dev/null; then
    # 能跑而且夠新：直接沿用，套件留到下一步升級
    echo "   ⏭️  沿用現有虛擬環境（$("$VPY" -V 2>&1)）"
else
    echo "   ♻️  現有虛擬環境版本太舊或已經壞掉，刪掉重建..."
    rm -rf "$VENV"
    "$PY" -m venv "$VENV"
    echo "   ✅ 已重建 $VENV（$("$VPY" -V 2>&1)）"
fi

# ---- 3/3 套件、腳本與啟動器 ------------------------------------------------
echo ""
echo "📥 [3/3] 安裝或升級 Python 套件，大約要一兩分鐘..."

"$VPY" -m pip install --upgrade pip --quiet 2>/dev/null
if ! "$VPY" -m pip install --upgrade -r "$PKG/scripts/requirements.txt" --quiet; then
    echo "   ❌ 套件沒有裝成功，請把上面的錯誤訊息截圖給老師"
    exit 1
fi
echo "   ✅ 套件都裝好了"

# 轉換腳本與需求檔全部放進執行環境；任何一個複製失敗，set -e 會讓安裝停下
for item in doc_to_md.py doc_md_router.py combined_kb.py vlm_prep.py validate_kb.py \
            package_kb.py requirements.txt ocr_to_md.py ocr_review.py requirements-ocr.txt; do
    cp "$PKG/scripts/$item" "$RT_HOME/"
done

if [ "$ocr_extra" = 1 ]; then
    "$VPY" -m pip install --upgrade -r "$RT_HOME/requirements-ocr.txt"
    "$VPY" "$RT_HOME/ocr_to_md.py" --doctor --warmup
fi

# ---- 選配：選檔視窗的拖拉功能（tkinterdnd2）-------------------------------
# 要把檔案拖進視窗，開視窗的 Python 得有 Tk（8.6 以上）並裝好 tkinterdnd2。引擎 venv 有 Tk
# 就直接裝進去；沒有（例如 Homebrew 的 Python）就另外建一個只給視窗用的 gui-venv。
# 這一步失敗只會少了拖拉，按鈕選檔照常可用，所以不讓整個安裝失敗。
[ -f "$PKG/scripts/doc_md_gui.command" ] && chmod +x "$PKG/scripts/doc_md_gui.command"
has_tk() { "$1" -c 'import sys, tkinter; sys.exit(0 if tkinter.TkVersion >= 8.6 else 1)' >/dev/null 2>&1; }
gui_py=""
if [ -f "$PKG/scripts/requirements-dnd.txt" ]; then
    if has_tk "$VPY"; then
        gui_py="$VPY"
    elif [ -x "$RT_HOME/gui-venv/bin/python3" ] && has_tk "$RT_HOME/gui-venv/bin/python3"; then
        gui_py="$RT_HOME/gui-venv/bin/python3"
    else
        uv_py="$(command -v uv >/dev/null 2>&1 && uv python find 3.12 2>/dev/null || true)"
        # uv's 3.12 first, then whatever newer-to-older python3.x is on PATH
        for base in "$uv_py" $(for m in 13 12 11 10; do printf 'python3.%s ' "$m"; done) python3; do
            [ -n "$base" ] || continue
            if command -v "$base" >/dev/null 2>&1 && has_tk "$base"; then
                rm -rf "$RT_HOME/gui-venv"
                if "$base" -m venv "$RT_HOME/gui-venv"; then
                    gui_py="$RT_HOME/gui-venv/bin/python3"
                fi
                break
            fi
        done
    fi
fi
if [ -z "$gui_py" ]; then
    echo "   ⚠️  找不到帶 Tk 的 Python，選檔視窗先不裝拖拉功能（按鈕選檔照常可用）"
elif "$gui_py" -m pip install --upgrade --quiet -r "$PKG/scripts/requirements-dnd.txt" && "$gui_py" -c 'import tkinterdnd2' >/dev/null 2>&1; then
    echo "   ✅ 選檔視窗可以直接拖拉檔案了"
else
    echo "   ⚠️  拖拉套件 tkinterdnd2 沒裝成功，選檔視窗照樣能用按鈕選檔"
fi

# 每個啟動器只做一件事：用 venv 裡的 Python 執行對應腳本，參數原封不動往下傳
write_launcher() {
    cat > "$RT_HOME/$1" <<WRAPPER
#!/bin/bash
RT="\$HOME/.codex/doc-to-md"
"\$RT/venv/bin/python3" "\$RT/$2" "\$@"
WRAPPER
    chmod +x "$RT_HOME/$1"
}
write_launcher doc-to-md          doc_md_router.py
write_launcher doc-to-md-text     doc_to_md.py
write_launcher vlm-to-md          vlm_prep.py
write_launcher doc-to-md-package  package_kb.py
write_launcher doc-to-md-validate validate_kb.py

# 讓新開的 Terminal 找得到啟動器：寫進第一個存在的 shell 設定檔，已寫過就不重複
rc_file=""
for cand in "$HOME/.zshrc" "$HOME/.bash_profile" "$HOME/.bashrc"; do
    if [ -f "$cand" ]; then rc_file="$cand"; break; fi
done
if [ -n "$rc_file" ] && ! grep -q "doc-to-md" "$rc_file" 2>/dev/null; then
    printf '\n%s\n%s\n' '# doc-to-md launchers' 'export PATH="$HOME/.codex/doc-to-md:$PATH"' >> "$rc_file"
fi

# ---- 收尾檢查 --------------------------------------------------------------
echo ""
echo "🧪 逐一確認每支腳本都能啟動..."
broken=""
for s in doc_md_router.py combined_kb.py doc_to_md.py vlm_prep.py validate_kb.py \
         package_kb.py ocr_to_md.py ocr_review.py; do
    "$VPY" "$RT_HOME/$s" --help >/dev/null 2>&1 || { echo "   ❌ $s --help 跑不起來"; broken=1; }
done

if [ -n "$broken" ]; then
    echo "   ❌ 有腳本沒通過檢查，請截圖給老師"
    exit 1
fi

echo "   ✅ 全部通過"
cat <<DONE

---------------------------------------------
  🎉 doc-to-md 安裝完成
---------------------------------------------
  轉換器的 Python 環境已經放在：$RT_HOME
  如果你是照 LazyPack 文件一步步做，共用 skill 的位置是：
  $PKG
  接著把 Codex、Claude、AntiGravity 都重新開啟一次。

  🔧 想直接在 Terminal 轉檔（會自動判斷走哪條轉換路線）：
     $RT_HOME/doc-to-md ~/Desktop/mybook.pdf -o ~/Desktop/
     $RT_HOME/doc-to-md ~/Desktop/report.pdf -o ~/Desktop/

  ℹ️  重開 Terminal 之後，也可以只打：
     doc-to-md ~/Desktop/report.pdf -o ~/Desktop/

DONE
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
# A word in Hebrew, Arabic or another right-to-left script, presentation forms included.
RTL_WORD = re.compile("[\u0590-\u08ff\ufb1d-\ufdff\ufe70-\ufefc]{2,}")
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
import io
import json
import math
import datetime
import os
import re
import sys
import unicodedata
import uuid
import warnings
from importlib.metadata import version
from pathlib import Path
from time import monotonic

import pymupdf as fitz

from ocr_review import RTL_WORD, sha


def _utf8_streams() -> None:
    """Switch stdout/stderr to UTF-8 so Chinese progress lines survive a cp1252 console."""
    for handle in (sys.stdout, sys.stderr):
        switch = getattr(handle, "reconfigure", None)
        if switch is None:
            continue
        try:
            switch(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):  # detached or closed: keep its encoding
            continue


_utf8_streams()

TEXT_THRESHOLD = 80
MAX_SIDE_RANGE = (600, 5000)
ORT = "EngineConfig.onnxruntime."  # RapidOCR parameter prefix
JUNK_SHARE = 0.2          # replacement/private-use share that makes a text layer noise
MIN_PICTURE_SHARE = 0.02  # smaller pictures are logos and icons, not text to read
READ_ALREADY = 40         # text-layer characters inside a picture meaning it was transcribed
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp", ".gif"}
PAGE_LIMIT = 14000        # points; a PDF page cannot be much larger than 200 inches
SPECK = 8                 # px; a detected box shorter than this on both sides is a dot, not a line
# Two or more spaces inside a read line: the recogniser left out glyphs it has no
# character for ("TOTAL 합계 1,000" comes back "TOTAL  1,000"). At either end of
# the line the same loss leaves one space (" TOTAL 21,000 WON"). Ordinary pages,
# tables and justified text gave neither (2026-12-20; see has_gap).
INNER_GAP = re.compile(r"\S {2,}\S")


def has_gap(text: str) -> bool:
    """True when a read line shows where unreadable glyphs were left out."""
    return bool(INNER_GAP.search(text)) or (bool(text.strip()) and (text[0].isspace() or text[-1].isspace()))


GAP_SCORE_FLOOR = 0.9  # a gap explains a small drop in confidence, not a garbled line
LOST_GLYPHS = {"gap-in-line", "ink-not-read"}  # flags that mean "words are missing", not "blurred"
RULE_ZONE, RULE_FILL = 0.25, 0.6  # a ruled line: this near the edge of the box, filling this much of its width
INK_CONTRAST = 40  # grey levels from the paper that count as ink, whatever the darkest stroke
INK_REACH = 0.7  # line heights; ink farther than this from every read character was not read


def char_centres(result) -> list:
    """For each line of a RapidOCR result, the centre of every character it read.

    None for a line whose positions are missing or unreadable: RapidOCR leaves a
    line without positions out of ``word_results`` and fills in placeholders when
    it has none at all, so entries are matched by their text instead of by index.
    """
    words = list(getattr(result, "word_results", None) or ())
    centres, at = [], 0
    for text in result.txts:
        spots, plain = None, "".join(str(text).split())
        for n in range(at, len(words)):
            try:
                if "".join(str(w[0]) for w in words[n]) != plain:
                    continue
                at = n + 1
                spots = [(sum(float(p[0]) for p in w[2]) / len(w[2]), sum(float(p[1]) for p in w[2]) / len(w[2]))
                         for w in words[n]]
            except (TypeError, IndexError, ValueError, ZeroDivisionError):
                spots = None
            break
        centres.append(spots or None)
    return centres


def ink_not_read(picture, box, centres) -> bool | None:
    """True when the line's box holds ink that no recognised character accounts for.

    None when the line is too small or too faint to look at.

    The recogniser skips glyphs it has no character for and can close the hole
    behind them: "Invoice رقم 5521" came back as "Invoice 5521" at confidence
    1.0, without the double space ``has_gap`` looks for (2026-12-27). The ink is
    still in the box, though. Of 1,073 synthetic lines (Latin and Han fonts,
    tables, forms, skew, blur, specks) those read in full had no ink more than
    0.64 line heights from a character; lines that lost a word began at 0.72.
    Marks lower than a fifth of the line (underlines, leader dots, dust) are
    not counted, and a lost dash or full stop is therefore not seen.
    """
    import numpy as np
    from PIL import Image
    corners = np.array(box, dtype=float)
    side, down = np.linalg.norm(corners[1] - corners[0]), np.linalg.norm(corners[3] - corners[0])
    if down >= 1.5 * side:  # upright line: read along its long edge
        if len(centres) < 2 and down < 3.5 * side:  # one tall letter such as "I" or "1", not a line
            return False
        corners, side, down = np.roll(corners, -1, axis=0), down, side
    width, height = round(side), round(down)
    if width < SPECK or height < SPECK:
        return None
    a, b, c, d = corners
    level = np.asarray(picture.convert("L").transform(
        (width, height), Image.Transform.QUAD, (*a, *d, *c, *b), Image.Resampling.BILINEAR), dtype=float)
    contrast = np.abs(level - np.median(level))
    if contrast.max() < 30:
        return None
    # A pale word in a line of black ones is ink too, hence the ceiling.
    ink = contrast > min(INK_CONTRAST, contrast.max() * 0.35)
    # A frame or a pair of rules hugging the text gives every column a stroke as
    # tall as the box: drop the rows such a line fills, at the top and the bottom.
    edge = np.minimum(np.arange(height), np.arange(height)[::-1]) < RULE_ZONE * height
    ruled = edge & (ink.mean(axis=1) > RULE_FILL)
    ruled[:-1] |= ruled[1:]  # the soft edge above the line; the next line takes the one below
    ruled[1:] |= ruled[:-1]
    if ruled.any():
        # The side of a frame at either end of the box: solid from rule to rule.
        rows = np.flatnonzero(ruled)
        ends = np.minimum(np.arange(width), np.arange(width)[::-1]) < height / 2
        ink[:, ends & (ink[rows[0]:rows[-1] + 1].mean(axis=0) > 0.8)] = False
        ink[ruled] = False
    extent = np.where(ink.any(axis=0), height - ink[::-1].argmax(axis=0) - ink.argmax(axis=0), 0)
    columns = np.flatnonzero(extent > 0.2 * height)
    if not len(columns):
        return False
    along = (np.array(centres, dtype=float) - a) @ (b - a) / side
    return bool(np.abs(columns[:, None] - along[None, :]).min(axis=1).max() > INK_REACH * height)


def share_signals(flagged: list[dict], lines: list[dict]) -> dict:
    """Page signals from the flagged lines (numbered from 1 into ``lines``).

    ``flagged_ratio`` counts every flagged line. ``unclear_ratio`` is the share
    that decides 需看圖 and "rescan" advice, and it leaves out a line flagged
    for missing words whose confidence is still ``GAP_SCORE_FLOOR`` or more: the model has no character for those glyphs (a
    foreign word, or a bullet such as ○ or ☐) and the slight drop in confidence
    has the same cause, so that line needs checking against the picture, not a
    blur verdict on the page. One read below the floor is garbled and counts,
    and so does a line with unread ink but no gap that was flagged for something
    else as well (the lost word was then often read as a wrong character).
    ``ink_unchecked`` counts lines without character positions, or too small or
    faint, where ``ink_not_read`` could not look.
    """
    gaps = unsure = 0
    for f in flagged:
        reasons = set(f["reasons"])
        gaps += bool(LOST_GLYPHS & reasons)
        only_lost = "gap-in-line" in reasons or reasons == {"ink-not-read"}
        unsure += not (only_lost and lines[f["line"] - 1]["score"] >= GAP_SCORE_FLOOR)
    shares = {"flagged_ratio": round(len(flagged) / max(1, len(lines)), 3),
              "unclear_ratio": round(unsure / max(1, len(lines)), 3)}
    if gaps:
        shares["gap_lines"] = gaps
    unchecked = sum(line.get("unread_ink", False) is None for line in lines)
    if unchecked:
        shares["ink_unchecked"] = unchecked
    return shares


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


class ModelMismatch(RuntimeError):
    """A cached model is not the file RapidOCR publishes."""


def verify_models(root: Path) -> list[dict]:
    """Hash every cached model RapidOCR knows; refuse one that differs.

    RapidOCR re-downloads a cached file whose hash is wrong but never hashes the
    new download, so ``Engine`` calls this after it has loaded every model.
    Files the table does not name are leftovers it would not load and are skipped.
    """
    table = model_table()
    checked = []
    for path in sorted(Path(root).glob("*.onnx")):
        expected = table.get(path.name)
        if not expected:
            continue
        actual = sha(path.read_bytes())
        if actual not in expected:
            raise ModelMismatch(f"OCR 模型 {path.name} 的 SHA-256 和 RapidOCR 公布的不同；"
                                f"刪除 {path} 後重跑 --doctor --warmup 重新下載")
        checked.append({"file": path.name, "sha256": actual})
    return checked


def engine_available() -> tuple[bool, str]:
    """Report whether the optional OCR packages import, and why not.

    ``import rapidocr`` alone proves little: its classes are loaded on first
    use, so a missing OpenCV, Shapely or OmegaConf went unnoticed here, --doctor
    said "ok" and the automatic route died instead of falling back to the
    visual one (2026-12-27). Asking for the class imports what it needs. The
    optional python-bidi is only for RapidOCR's Arabic model, which we do not use.
    """
    for package, needed in (("onnxruntime", "InferenceSession"), ("rapidocr", "RapidOCR")):
        try:
            getattr(__import__(package), needed)
        except Exception as exc:
            return False, f"{type(exc).__name__}: {exc}"
    return True, ""


ORIENTATION_TAG = 0x0112  # EXIF/TIFF "Orientation"; 1 means stored upright
TAIL_SHARE = 0.0001       # extreme share ignored: 16-bit grey stretch, top opacity of a cut-out
TAIL_PIXELS = 64          # ...but at least this many pixels (or 0.5% of a small picture)
FAINT_INK = 64            # see-through ink below this alpha is not worth grey paper
TALL_RATIO = 3            # a picture taller than this many widths is cut into pages
SLICE_RATIO = 2           # each cut piece is at most this many widths tall


def upright(image):
    """Turn a camera photo the way its Orientation tag says; else return it as is.

    Phones store many pictures sideways or upside down and only set the tag.
    The page we build from a picture is a PNG without that tag, so without this
    step RapidOCR reads the stored pixels: it still reads each line, but lists
    them bottom to top, and the page often passes as "未見疑點".
    Pillow 13 already turns a TIFF while loading it and then drops the tag, so
    call this after ``load()``; it then leaves such a TIFF alone.
    """
    try:
        turn = image.getexif().get(ORIENTATION_TAG, 1)
    except Exception:
        return image
    if turn not in range(2, 9):
        return image
    from PIL import ImageOps
    try:
        return ImageOps.exif_transpose(image)
    except Exception:  # a broken tag must not stop the page; keep the stored pixels
        return image


def open_still(source, index: int = 0):
    """Frame ``index`` of a picture file (path or bytes), decoded and upright.

    The file is read into memory first. Opened from a path, Pillow 13 maps an
    uncompressed grey TIFF whose Orientation is 5-8 straight from disk and
    scrambles its pixels; decoding from memory turns it correctly.
    """
    from PIL import Image
    data = source if isinstance(source, bytes) else Path(source).read_bytes()
    picture = Image.open(io.BytesIO(data))
    picture.seek(index)
    picture.load()
    turned = upright(picture)
    return turned.copy() if turned is picture else turned


def is_animation(picture) -> bool:
    """True for an animated GIF, WebP or PNG; a multi-page TIFF is a document."""
    return bool(getattr(picture, "is_animated", False)) and picture.format != "TIFF"


def _top_opacity(counts) -> tuple[int, float]:
    """(highest alpha left after setting aside the most opaque few pixels, how many that is)."""
    visible = sum(counts[1:])
    skip = max(visible * TAIL_SHARE, min(visible * 0.005, TAIL_PIXELS))
    seen, top = 0, 0
    for top in range(255, 0, -1):
        seen += counts[top]
        if seen > skip:
            break
    return top, skip


def _at_least(alpha, cut: int):
    return alpha.point(lambda a: 255 if a >= cut else 0)


def _beside_clear(mask, body=None):
    """The pixels of ``mask`` (or of ``body`` inside it) that touch a pixel outside ``mask``."""
    from PIL import ImageChops, ImageFilter
    outside = mask.filter(ImageFilter.MinFilter(3)).point(lambda v: 255 - v)
    return ImageChops.darker(mask if body is None else body, outside)


def _window_sum(mask, scale: int):
    """Each pixel becomes the sum of ``mask`` over its 5 x 5 window, divided by ``scale`` (255 at most)."""
    from PIL import ImageFilter, ImageOps
    # the filter copies a two-pixel border unchanged, so give it one to spare
    summed = ImageOps.expand(mask, 2).filter(ImageFilter.Kernel((5, 5), [1] * 25, scale=scale))
    return summed.crop((2, 2, 2 + mask.width, 2 + mask.height))


def _only_dots(mask) -> bool:
    """True when no 5 x 5 window holds five pixels of ``mask``: stray dots, not a stroke."""
    return _window_sum(mask, 25).getextrema()[1] < 46  # five pixels give 255 * 5 / 25 = 51, four give 40


def paper_for(rgba) -> tuple[int, int, int]:
    """White paper, unless the ink that borders the transparency is light.

    White captions or stickers on a clear background vanish on white and the
    page is then read as blank, so they get black paper. Only the solid pixels
    right next to a see-through one are averaged: a faint full-page veil does
    not count, and a big white card counts by its outline rather than its
    area, so black text beside it keeps white paper.
    "Solid" follows the picture's own top opacity: three quarters of it, and
    never above 128. So a caption drawn half see-through still counts as ink
    (it used to be read as a blank page), and so does dark text at alpha 127.
    Stray dots more opaque than the text do not set that level: when the
    pixels above it are few (the tiny share ``stretch_gray`` ignores) and no
    five of them sit in one 5 x 5 window, the level is taken without them.
    A few pixels that do form a stroke are ink: a one-digit white caption on
    a faint dark panel was skipped as "dots" and vanished on white paper.

    Mid-grey paper when both tones have to stay readable: besides the solid
    ink there is fainter ink of the other tone (alpha ``FAINT_INK`` or more)
    that is not attached to the solid ink (so not its shadow, glow or
    backdrop, followed outward for 16 to 64 pixels by picture size), borders the clear area and is thin like text rather than a
    filled shape. White paper would hide the light one, black the dark one;
    RapidOCR reads both on grey (measured 2026-12-13). The grey leans away
    from the solid ink's tone (170 under light ink, 85 under dark ink).
    Still not handled: light and dark ink of the same opacity (the outline
    majority decides, as before), and fainter ink that touches the solid ink.
    """
    from PIL import ImageChops, ImageStat
    alpha = rgba.getchannel("A")
    counts = alpha.histogram()
    if not sum(counts[1:]):  # fully see-through
        return (255, 255, 255)
    top = max(level for level in range(1, 256) if counts[level])
    cut = min(128, top - top // 4)
    solid = _at_least(alpha, cut)
    without_few, few = _top_opacity(counts)
    if sum(counts[cut:]) <= few and _only_dots(solid):
        cut = min(128, without_few - without_few // 4)
        solid = _at_least(alpha, cut)
    edge = _beside_clear(solid)
    if edge.getbbox() is None:  # nothing see-through to show paper
        return (255, 255, 255)
    grey = rgba.convert("L")
    light = ImageStat.Stat(grey, mask=edge).mean[0] >= 128
    paper = (0, 0, 0) if light else (255, 255, 255)
    if not sum(counts[1:cut]):
        return paper
    # Is there fainter ink of the other tone standing on its own?
    rest = alpha.copy()
    rest.paste(0, mask=_window_sum(solid, 1))  # drop the solid ink and its soft rim
    faint = _top_opacity(rest.histogram())[0]
    if faint < FAINT_INK:
        return paper
    inked = _at_least(alpha, faint - faint // 4)
    held = solid  # grows through whatever touches the solid ink: shadow, glow, backdrop
    for _ in range(min(32, max(8, max(rgba.size) // 128))):  # two pixels a step
        grown = ImageChops.darker(_window_sum(held, 1), inked)
        if ImageChops.difference(grown, held).getbbox() is None:
            break
        held = grown
    apart = ImageChops.subtract(inked, held)
    rim = _beside_clear(inked, apart)
    rim_size, apart_size = rim.histogram()[255], apart.histogram()[255]
    if rim_size <= few or rim_size * 8 < apart_size:  # a few pixels, or a filled shape
        return paper
    if (ImageStat.Stat(grey, mask=rim).mean[0] >= 128) == light:
        return paper
    return (170, 170, 170) if light else (85, 85, 85)


def stretch_gray(image):
    """16/32-bit grey to 8-bit "L", spreading the real range over 0..255.

    A plain ``convert`` clips every value above 255 (an almost white page).
    The darkest and brightest ``TAIL_SHARE`` of pixels (at least
    ``TAIL_PIXELS``, at most 0.5% of a small picture) are clipped first, so a
    few hot pixels at 65535 cannot squash the page into near black; the share
    is small enough that a single word on a large page still sets the ink end.
    Non-finite float values (inf, NaN) take the nearest finite extreme. A flat
    image becomes white.
    """
    import math
    from PIL import Image
    wide = image.convert("F") if image.mode == "F" else image.convert("I").convert("F")
    if image.mode == "F":
        values = list(getattr(wide, "get_flattened_data", wide.getdata)())
        finite = [v for v in values if math.isfinite(v)]
        if not finite:
            return Image.new("L", image.size, 255)
        if len(finite) < len(values):
            top, bottom = max(finite), min(finite)
            wide.putdata([v if math.isfinite(v) else (top if v == math.inf else bottom) for v in values])
    low, high = wide.getextrema()
    if high <= low:
        return Image.new("L", image.size, 255)
    counts = wide.histogram(extrema=(low, high))
    width = (high - low) / len(counts)
    total = sum(counts)
    skip = max(total * TAIL_SHARE, min(total * 0.005, TAIL_PIXELS))
    seen, first = 0, 0
    for first, n in enumerate(counts):
        seen += n
        if seen > skip:
            break
    seen, last = 0, len(counts) - 1
    for last in range(len(counts) - 1, -1, -1):
        seen += counts[last]
        if seen > skip:
            break
    floor, ceiling = low + first * width, low + (last + 1) * width
    if ceiling <= floor:
        floor, ceiling = low, high
    gain = 255.0 / (ceiling - floor)
    return wide.point(lambda v: (v - floor) * gain).convert("L")  # F->L clamps to 0..255


def ocr_ready(image):
    """Hand RapidOCR plain 8-bit RGB or grayscale pixels on paper.

    Measured on this pipeline's test pictures (2026-12-13): rapidocr 3.10.0
    finds no text in a CMYK JPEG or in a palette PNG with a see-through entry,
    whether given as a PIL image or as a path; an empty result makes
    ``suspicious`` mark the page "需看圖" instead of returning its words.
    3.10.1 reads both by itself. An installed runtime can still be older, and
    3.10.1 has a gap of its own (below), so keep converting regardless of the
    installed version.

    - "RGB" and "L" without a ``transparency`` key are returned unchanged.
    - "P", "RGBA", "LA", "PA", the premultiplied "La"/"RGBa" and any image
      carrying ``transparency`` (including "L"/"RGB" with a tRNS colour) are
      composited onto paper, then made RGB. The paper is white, black when
      the ink at the edge of the transparency is light, or mid-grey when
      light and dark ink both have to stay readable (``paper_for``).
    - 16-bit and 32-bit grey ("I;16*", "I", "F") go through ``stretch_gray``.
    - Everything else (e.g. CMYK, YCbCr) goes through Pillow's RGB conversion.
    - A photo with an EXIF Orientation other than 1 is turned upright first;
      a path is opened with ``open_still``.

    The 16-bit rule matches what RapidOCR 3.10.1 does (scale to 8-bit before
    OCR) except that we also lift the darkest value to 0 and ignore a tiny
    share of outliers. 3.10.1 judges RGBA paper by its most opaque pixels and
    always uses white for grey+alpha; we judge every transparency by the ink
    bordering it (``paper_for``). Measured gap in 3.10.1: dark text at alpha
    127 plus one white dot at alpha 128 (or a few opaque white specks) comes
    back empty when handed over directly, and is read after this function.
    The engine only ever gets opaque RGB or L from here, so its own alpha
    handling is never reached.
    """
    from PIL import Image
    if isinstance(image, (str, Path)):
        image = open_still(image)
    if not isinstance(image, Image.Image):
        return image
    image = upright(image)
    if image.mode in ("RGB", "L") and "transparency" not in image.info:
        return image
    if image.mode.startswith("I;16") or image.mode in ("I", "F"):
        return stretch_gray(image)
    if image.mode == "La":  # Pillow converts premultiplied grey only to LA
        image = image.convert("LA")
    if image.mode == "P":
        image = image.convert("RGBA")
    if image.mode in ("RGBA", "RGBa", "LA", "PA") or "transparency" in image.info:
        rgba = image.convert("RGBA")
        paper = Image.new("RGBA", rgba.size, paper_for(rgba) + (255,))
        return Image.alpha_composite(paper, rgba).convert("RGB")
    return image.convert("RGB")


def tall_slices(frame) -> list:
    """Cut a picture taller than ``TALL_RATIO`` widths into pieces.

    Pages are rendered by their longer side, so a 1170 x 12000 phone screenshot
    would come out 234 px wide and unreadable. Each piece is at most
    ``SLICE_RATIO`` widths tall; a cut moves up to the nearest even-coloured
    row in the lower half of the piece so it falls between lines of text.
    """
    width, height = frame.size
    if height <= TALL_RATIO * width:
        return [frame]
    gray = frame.convert("L")
    step = SLICE_RATIO * width
    edges = [0]
    while height - edges[-1] > step * 1.25:  # leave no sliver at the bottom
        top = edges[-1]
        cut = top + step
        for y in range(top + step, top + step // 2, -1):
            darkest, brightest = gray.crop((0, y, width, y + 1)).getextrema()
            if brightest - darkest < 16:
                cut = y
                break
        edges.append(cut)
    edges.append(height)
    return [frame.crop((0, a, width, b)) for a, b in zip(edges, edges[1:])]


class Engine:
    def __init__(self) -> None:
        from PIL import Image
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
        # Since 3.10.0 RapidOCR opens, and the first time downloads, each model
        # when it is first needed. Use all three once on a blank square, so a
        # failed download stops the run here instead of failing page after page,
        # and the hash check below sees the files this run will read with. (A
        # square: the detector enlarges the short side, so a strip took 0.5 s.)
        blank = Image.new("RGB", (64, 64), "white")
        try:
            self.engine(blank, use_det=True, use_cls=False, use_rec=False)
            self.engine(blank, use_det=False, use_cls=True, use_rec=True)
        except Exception:
            # RapidOCR downloads a damaged file again; offline that fails with a
            # network error, which hides the file to delete. Say that first.
            verify_models(root)
            raise
        self.models = verify_models(root)

    def recognize(self, image) -> list[dict]:
        # Pillow input avoids color-order ambiguity and never uploads the image.
        # Every switch is passed on purpose: RapidOCR 3.10.1 stores call-time
        # switches on the engine, so the detector-only call in unread_regions
        # would otherwise leave recognition off for every later page.
        # Character positions let ink_not_read notice words that left no trace.
        picture = ocr_ready(image)
        result = self.engine(picture, use_det=True, use_cls=True, use_rec=True,
                             return_word_box=True, return_single_char_box=True)
        if result.boxes is None or result.txts is None:
            return []
        lines = []
        for box, text, score, spots in zip(result.boxes, result.txts, result.scores, char_centres(result)):
            line = {"text": str(text), "score": float(score), "box": [[float(x), float(y)] for x, y in box]}
            lost = ink_not_read(picture, line["box"], spots) if spots else None
            if lost is not False:  # True: words are missing; None: no positions, not checked
                line["unread_ink"] = lost
            lines.append(line)
        return lines

    def unread_regions(self, image, lines: list[dict]) -> list:
        """Text boxes the detector finds on ``image`` that none of ``lines`` covers.

        RapidOCR throws away a detected line when its recogniser returns no
        characters, and one scored under ``Global.text_score`` (0.5), without
        any sign in the result. The default PP-OCRv6 model has no Hangul,
        Cyrillic or Arabic, so such a line simply vanishes and the page can
        still come out "未見疑點" (measured 2026-12-20). A detector-only pass
        makes those holes visible.
        """
        found = self.engine(ocr_ready(image), use_det=True, use_cls=False, use_rec=False)
        boxes = getattr(found, "boxes", None)
        if boxes is None:
            return []
        return unread_boxes([[[float(x), float(y)] for x, y in box] for box in boxes], lines)


def _on_shape(point, shape, slack: float = 2.0) -> bool:
    """True when ``point`` lies inside the polygon ``shape`` or within ``slack`` px of its outline."""
    x, y = point
    inside = False
    for (x1, y1), (x2, y2) in zip(shape, [*shape[1:], shape[0]]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
        dx, dy = x2 - x1, y2 - y1
        length = dx * dx + dy * dy
        t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / length)) if length else 0.0
        if math.hypot(x - x1 - t * dx, y - y1 - t * dy) <= slack:
            return True
    return inside


def unread_boxes(found: list, lines: list[dict]) -> list:
    """The boxes in ``found`` whose centre lies on no line of ``lines``.

    Both come from the same detector on the same picture, so a read line has
    the box the detector drew. The centre is tested against each line's own
    four-cornered box, not its upright bounding rectangle: on a page scanned
    3 degrees askew the rectangles of neighbouring lines overlap, and a lost
    line's centre fell inside the line above. 2 px of slack absorbs rounding.
    Boxes under ``SPECK`` pixels on both sides are dots or dust, not lost words.
    """
    missed = []
    for box in found:
        xs, ys = [p[0] for p in box], [p[1] for p in box]
        if max(max(xs) - min(xs), max(ys) - min(ys)) < SPECK:
            continue
        centre = (sum(xs) / len(xs), sum(ys) / len(ys))
        if not any(_on_shape(centre, line["box"]) for line in lines):
            missed.append(box)
    return missed


def open_source(path: Path):
    """Return (document, notes). A PDF opens as is; an image becomes a PDF with one
    page per picture, so the page pipeline below reads screenshots and photos too
    and nothing leaves this computer.

    A multi-page TIFF gives one page per page. An animated GIF, WebP or PNG
    gives only its first frame, and a picture taller than ``TALL_RATIO`` widths
    is cut into several pages; the notes say so instead of hiding either.
    """
    if path.suffix.lower() == ".pdf":
        return fitz.open(path), []
    from PIL import Image
    data = path.read_bytes()
    def unreadable(exc):  # Pillow names only an in-memory buffer; name the file
        if isinstance(exc, Image.DecompressionBombError):
            return ValueError(f"圖片 {path.name} 的像素數超過 Pillow 的安全上限，沒有讀取；請先縮小或裁切")
        return ValueError(f"讀不出圖片 {path.name}（檔案損壞、不完整或不是圖片）")
    # Between Pillow's warning size and twice that (where it refuses), it prints
    # an English DecompressionBombWarning per open; one note of ours replaces it.
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", Image.DecompressionBombWarning)
        try:
            with Image.open(io.BytesIO(data)) as probe:
                total = max(1, int(getattr(probe, "n_frames", 1)))
                animated, kind = is_animation(probe), probe.format or path.suffix.lstrip(".").upper()
        except Exception as exc:
            raise unreadable(exc) from exc
        doc = fitz.open()
        notes = []
        for index in range(1 if animated else total):
            try:  # a cut-off file opens fine and only fails when its pixels are decoded
                frame = ocr_ready(open_still(data, index))
            except Exception as exc:
                doc.close()
                raise unreadable(exc) from exc
            where = f"第 {index + 1} 頁" if total > 1 else "這張圖"
            if frame.width * frame.height > (Image.MAX_IMAGE_PIXELS or math.inf):
                notes.append(f"{where}有 {frame.width}×{frame.height} 像素，超過 Pillow 的提醒門檻"
                             "（還沒到拒讀的上限），照樣讀取；辨識會比較慢、比較吃記憶體")
                print(f"[OCR] {path.name}：{notes[-1]}", flush=True)
            pieces = tall_slices(frame)
            if len(pieces) > 1:
                notes.append(f"{where}是 {frame.width}×{frame.height} 的長圖，切成 {len(pieces)} 頁辨識"
                             "（切點優先選空白列；跨頁的那一行要看圖確認）")
            for piece in pieces:
                packed = io.BytesIO()
                piece.save(packed, format="PNG")
                shrink = min(1.0, PAGE_LIMIT / max(piece.width, piece.height))
                page = doc.new_page(width=piece.width * shrink, height=piece.height * shrink)
                page.insert_image(page.rect, stream=packed.getvalue())
    if animated:
        notes.append(f"動態 {kind} 共 {total} 格，只辨識第一格")
    return doc, notes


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
    """(lines, lines read at 0.8x or None, detected boxes that no line covers).

    The last check runs only when the engine offers ``unread_regions``.
    """
    first = engine.recognize(image)
    finder = getattr(engine, "unread_regions", None)
    unread = finder(image, first) if finder else []
    second = None
    if two_pass:
        from PIL import Image
        small = image.resize((max(1, round(image.width * 0.8)), max(1, round(image.height * 0.8))),
                             Image.Resampling.LANCZOS)
        second = engine.recognize(small)
    return first, second, unread


def read_pictures(engine, masked, page, boxes, scale: float, two_pass: bool):
    """OCR each uncovered picture; line and unread boxes are returned in page-image pixels."""
    lines, flagged, texts, empty, unread = [], [], [], 0, []
    for box in boxes:
        x0, y0, x1, y1 = pixel_box(page, box, scale)
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(masked.width, x1), min(masked.height, y1)
        if x1 - x0 < 8 or y1 - y0 < 8:
            continue
        crop = masked.crop((x0, y0, x1, y1))
        first, second, missed = read_twice(engine, crop, two_pass)
        _, marks, _ = suspicious(first, second, crop.width, crop.height)
        flagged.extend(dict(m, line=m["line"] + len(lines)) for m in marks)
        lines.extend(dict(line, box=[[x + x0, y + y0] for x, y in line["box"]]) for line in first)
        unread.extend([[x + x0, y + y0] for x, y in hole] for hole in missed)
        if first:
            texts.append("\n".join(line["text"] for line in first))
        else:
            empty += 1
    return lines, flagged, texts, empty, unread


def column_order(lines: list[dict], width: float) -> tuple[list[dict], bool]:
    """Put a plain two-column page in reading order: all of the left column, then the right.

    The engine reads row by row, so on a two-column page the columns come out
    interleaved. Lines are regrouped only when every line stays on one side of
    the page middle, each side has at least three lines, the two sides run
    alongside each other for at least half their height and most lines are long
    enough to be prose. Tables, captions across the gutter and mixed layouts
    keep the engine's order and stay on visual review.
    """
    if len(lines) < 8:
        return lines, False
    middle = width / 2
    left, right = [], []
    for line in lines:
        xs = [x for x, _ in line["box"]]
        if max(xs) <= middle:
            left.append(line)
        elif min(xs) >= middle:
            right.append(line)
        else:
            return lines, False
    if min(len(left), len(right)) < 3:
        return lines, False

    def height_span(group):
        ys = [y for line in group for _, y in line["box"]]
        return min(ys), max(ys)

    (l_top, l_end), (r_top, r_end) = height_span(left), height_span(right)
    alongside = min(l_end, r_end) - max(l_top, r_top)
    if alongside < 0.5 * min(l_end - l_top, r_end - r_top):
        return lines, False
    if sum(len(line["text"].strip()) <= 8 for line in lines) > 0.45 * len(lines):
        return lines, False

    def reading_key(line):
        return min(y for _, y in line["box"]), min(x for x, _ in line["box"])

    return sorted(left, key=reading_key) + sorted(right, key=reading_key), True


def _extent(line: dict) -> tuple[float, float, float, float]:
    xs = [x for x, _ in line["box"]]
    ys = [y for _, y in line["box"]]
    return min(xs), min(ys), max(xs), max(ys)


VERTICAL_ASPECT = 1.5   # a text box this many times taller than wide is a vertical column
VERTICAL_MIN = 3        # fewer tall boxes than this are a spine title or a side label
VERTICAL_SHARE = 0.5    # from this share of tall boxes the page is reordered
VERTICAL_HINT = 0.3     # between the two shares the page is only warned about
LOOSE_SHARE = 0.25      # horizontal lines outside the columns that make the order doubtful


def vertical_order(lines: list[dict], width: float = 0, height: float = 0) -> tuple[list[dict], dict]:
    """Put a vertically set page in reading order: columns right to left, each top to bottom.

    The engine returns boxes roughly left to right, so a vertical Chinese page
    came out backwards (a 1925 manuscript began with its date line; measured
    2027-01-01). A page counts as vertical when at least VERTICAL_MIN boxes of
    two or more characters are taller than wide and they are at least
    VERTICAL_SHARE of such boxes. Columns are first split into upper and lower
    sections (old magazines set two blocks per page): the long columns are
    grouped by how much their heights overlap, and every other box joins the
    section it sits in. Horizontal lines outside every section (captions, page
    numbers) keep the engine's order after the columns.

    Returns the lines and ``{"vertical", "reordered", "unsure", "bands"}``.
    ``unsure`` means the order cannot be trusted: the page mixes vertical and
    horizontal text, or has more than two sections. ``lines`` itself is
    returned when nothing was moved.
    """
    info = {"vertical": False, "reordered": False, "unsure": False, "bands": 0}
    worded = [line for line in lines if len(line["text"].strip()) >= 2]

    def is_tall(line):
        x0, y0, x1, y1 = _extent(line)
        return (y1 - y0) >= VERTICAL_ASPECT * max(1.0, x1 - x0)

    tall = [line for line in worded if is_tall(line)]
    if len(tall) < VERTICAL_MIN or len(tall) < VERTICAL_HINT * len(worded):
        return lines, info
    info["vertical"] = True
    if len(tall) < VERTICAL_SHARE * len(worded):
        info["unsure"] = True
        return lines, info

    longest = max(_extent(line)[3] - _extent(line)[1] for line in tall)
    anchors = sorted((line for line in tall if _extent(line)[3] - _extent(line)[1] >= 0.5 * longest),
                     key=lambda line: _extent(line)[1])
    groups: list[list[dict]] = []
    spans: list[list[float]] = []
    for line in anchors:
        _, top, _, end = _extent(line)
        for group, span in zip(groups, spans):
            if min(end, span[1]) - max(top, span[0]) >= 0.5 * (end - top):
                group.append(line)
                span[0], span[1] = min(span[0], top), max(span[1], end)
                break
        else:
            groups.append([line])
            spans.append([top, end])
    # One long box alone is a running title or a signature, not a section of its own.
    solid = [(g, s) for g, s in zip(groups, spans) if len(g) >= 2] or list(zip(groups, spans))[:1]
    bands = [list(g) for g, _ in solid]
    band_spans = [list(s) for _, s in solid]
    placed = {id(line) for band in bands for line in band}

    def nearest_band(line):
        _, top, _, end = _extent(line)
        def closeness(i):
            a, b = band_spans[i]
            overlap = min(end, b) - max(top, a)
            return (overlap, -abs((top + end) / 2 - (a + b) / 2))
        return max(range(len(bands)), key=closeness)

    for line in tall:
        if id(line) not in placed:
            bands[nearest_band(line)].append(line)
            placed.add(id(line))
    boxes = []
    for band in bands:
        ext = [_extent(line) for line in band]
        boxes.append((min(e[0] for e in ext), min(e[1] for e in ext), max(e[2] for e in ext), max(e[3] for e in ext)))
    loose = []
    for line in lines:
        if id(line) in placed:
            continue
        x0, y0, x1, y1 = _extent(line)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        inside = [i for i, (a, b, c, d) in enumerate(boxes) if a <= cx <= c and b <= cy <= d]
        if inside:  # a seal, a short signature or a stray mark between the columns
            bands[inside[0]].append(line)
        else:
            loose.append(line)

    def in_columns(band):
        columns: list[list[dict]] = []
        for line in sorted(band, key=lambda item: -(_extent(item)[0] + _extent(item)[2]) / 2):
            x0, _, x1, _ = _extent(line)
            if columns:
                a, _, c, _ = _extent(columns[-1][0])
                if min(x1, c) - max(x0, a) >= 0.5 * min(x1 - x0, c - a):
                    columns[-1].append(line)
                    continue
            columns.append([line])
        return [line for col in columns for line in sorted(col, key=lambda item: _extent(item)[1])]

    order = sorted(range(len(bands)), key=lambda i: boxes[i][1])
    ordered = [line for i in order for line in in_columns(bands[i])] + loose
    stray = sum(len(line["text"].strip()) >= 3 for line in loose)
    info.update(reordered=True, bands=len(bands),
                unsure=len(bands) > 2 or stray >= LOOSE_SHARE * max(1, len(worded)))
    return ordered, info


def already_traditional(text: str, s2t, t2s) -> bool:
    """True when ``text`` reads as Traditional Chinese, so s2t should leave it alone.

    Character-level s2t still rewrites characters that are valid in both
    scripts but map to another one: 余 (I) became 餘 in "余致力國民革命"
    (measured 2027-01-01). A page where more characters would change going to
    Simplified than going to Traditional is Traditional already.
    """
    if not text or s2t is None or t2s is None:
        return False
    to_trad, to_simp = s2t.convert(text), t2s.convert(text)
    if len(to_trad) != len(text) or len(to_simp) != len(text):
        return False  # cannot compare character by character: keep the old behaviour
    simplified = sum(a != b for a, b in zip(text, to_trad))
    traditional = sum(a != b for a, b in zip(text, to_simp))
    return traditional > simplified


def to_traditional(text: str, s2t, t2s) -> str:
    """Simplified text converted to Traditional; Traditional text returned as it is."""
    if s2t is None or already_traditional(text, s2t, t2s):
        return text
    return s2t.convert(text)


VERTICAL_WARNING = "這一頁是直排，行序可能不對，請對照原圖"


def vertical_summary(records: list[dict]) -> str:
    """One line for the report and the log naming every vertical page, or ''."""
    pages = [str(r["page"]) for r in records if r.get("signals", {}).get("vertical_text")]
    if not pages:
        return ""
    unsure = [str(r["page"]) for r in records if r.get("signals", {}).get("vertical_unsure")]
    line = (f"第 {'、'.join(pages)} 頁是直排：已試著排成由右到左、同一欄由上到下，"
            "分段與行序仍可能不對，請逐頁對照原圖")
    if unsure:
        line += f"；其中第 {'、'.join(unsure)} 頁直排與橫排混在一起或分段不明，行序沒有把握"
    return line + "。"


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
    if signals.get("unread_regions"):
        notes.append(f"有 {signals['unread_regions']} 處像文字的區塊沒有讀出字，要看圖確認正文有沒有漏掉"
                     "（常見於目前模型不支援的文字，例如韓文、俄文、阿拉伯文；也可能是字太糊，或只是圖案、標誌；"
                     "位置在 manifest 的 unread_boxes）")
    if signals.get("no_text_found"):
        notes.append("沒有辨識出任何文字，可能是照片、手寫或字太淡，要看圖")
    if signals.get("forced_ocr"):
        same = "，結果和原文字層相同" if signals.get("matches_text_layer") else "，和原文字層不同，請對照原圖"
        notes.append("依要求不採用文字層、整頁重新辨識" + same)
    if signals.get("columns_reordered"):
        notes.append("偵測到兩欄，已排成先左欄再右欄，請對照原圖確認順序")
    if signals.get("vertical_text"):
        if signals.get("vertical_reordered"):
            bands = signals.get("vertical_bands") or 1
            split = f"（上下 {bands} 段，先上段再下段）" if bands > 1 else ""
            notes.append(f"偵測到直排，已排成由右到左、同一欄由上到下{split}，請對照原圖確認順序")
        if signals.get("vertical_unsure") or not signals.get("vertical_reordered"):
            notes.append(VERTICAL_WARNING + "（直排與橫排混在一起，或分段不明）")
    if signals.get("kept_traditional"):
        notes.append("本頁已是繁體，沒有再做簡轉繁（避免「余」變「餘」這類一字多義的誤改）；頁中夾的簡體字照原樣保留")
    if signals.get("rtl_text"):
        notes.append("文字層有由右到左的文字（阿拉伯文、希伯來文等）：抽出來的連寫字母可能前後對調，"
                     "同一行的數字和英文也可能換了位置，要對照頁圖")
    if signals.get("ink_unchecked"):
        notes.append(f"有 {signals['ink_unchecked']} 行拿不到字元位置，或字太小、太淡，沒有檢查行裡有沒有漏字")
    # Quote the line itself: native lines and picture text shift OCR line numbers in the body.
    gaps = [f["text"].strip() for f in record.get("flagged_lines", []) if LOST_GLYPHS & set(f["reasons"])]
    if gaps:
        quoted = "、".join(f"「{g[:24]}{'…' if len(g) > 24 else ''}」" for g in gaps[:3])
        more = f"等 {len(gaps)} 行" if len(gaps) > 3 else ""
        notes.append(f"{quoted}{more}有空缺，或行裡還有沒讀出來的筆畫，可能漏了讀不出的字（例如夾在行中的韓文、阿拉伯文），"
                     "也可能只是模型不認得的符號（例如 ○、□、※），請看圖")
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


def suspicious(first: list[dict], second: list[dict] | None, width: int, height: int,
               columns_resolved: bool = False, unread: int = 0) -> tuple[str, list[dict], dict]:
    """Use confidence, scale disagreement and layout as review hints, not accuracy.

    ``columns_resolved`` means column_order already regrouped a plain two-column
    page; the page then asks for a check of the order instead of a full rebuild.
    ``unread`` counts detected text the engine returned no words for; the
    missing words can only come from the picture, so the page needs it.
    """
    flagged = []
    for i, line in enumerate(first):
        reasons = []
        if line["score"] < 0.97:
            reasons.append("low-confidence")
        if has_gap(line["text"]):
            reasons.append("gap-in-line")
        if line.get("unread_ink"):
            reasons.append("ink-not-read")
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
    shares = share_signals(flagged, first)
    # Any material amount of low confidence or a compact grid merits whole-page review;
    # lines flagged only for missing words ask for a check of those lines (請檢查).
    ratio = shares["unclear_ratio"]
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
    rebuild = columns and not columns_resolved
    status = ("需看圖" if not first or ratio >= 0.25 or grid or rebuild or unread
              else "請檢查" if flagged or columns_resolved else "未見疑點")
    signals = {**shares, "grid_hint": grid,
               "columns_hint": columns, "two_pass": second is not None}
    if unread:
        signals["unread_regions"] = unread
    return status, flagged, signals


# From this share of unclear lines a page is a poor scan even if it has columns or a table (clear exam
# pages with both reached 0.56 at most; a 150 dpi copy too faint to read well had more).
POOR_SCAN_RATIO = 0.65
REVIEW_LOAD_LIMIT = 0.30  # share of 需看圖 pages that is worth a remark


def review_load_advice(records: list[dict]) -> str:
    """Explain a high share of 需看圖 pages: a poor scan, or pages that are mostly visuals.

    Rescanning only helps the first kind; tables, columns and illustrations
    need visual review however clean the scan is. Text the engine framed but
    could not read, and lines with a gap, are put down to the language only on
    pages whose other lines read cleanly (``unclear_ratio``, which does not
    count gap lines); on a blurred scan they are one more sign of the blur.
    """
    look = [r for r in records if r["status"] == "需看圖"]
    if not records or len(look) / len(records) <= REVIEW_LOAD_LIMIT:
        return ""
    unclear = [r for r in look if r["method"] == "ocr"
               and (r["signals"].get("unclear_ratio", 0) >= POOR_SCAN_RATIO
                    or r["signals"].get("unclear_ratio", 0) >= 0.25
                    and not r["signals"].get("grid_hint") and not r["signals"].get("columns_hint"))]
    foreign = [r for r in look if (r["signals"].get("unread_regions") or r["signals"].get("gap_lines"))
               and r.get("raw_lines") and r["signals"].get("unclear_ratio", 0) < 0.25
               and not r["signals"].get("grid_hint") and not r["signals"].get("columns_hint")]
    rtl = [r for r in look if r["signals"].get("rtl_text")]
    share = len(look) / len(records)
    if len(rtl) * 2 >= len(look):
        return (f"有 {share:.0%} 的頁面要看圖，多半是文字層裡有由右到左的文字（阿拉伯文、希伯來文等），"
                "抽出來的字序不可靠；重掃沒有幫助，請對照頁圖。")
    if len(foreign) * 2 >= len(look):
        return (f"有 {share:.0%} 的頁面要看圖，多半是有像文字的區塊讀不出字，或行裡漏字留下空缺，"
                "常見於目前模型不支援的文字（例如韓文、俄文、阿拉伯文）；重掃沒有幫助，請看圖補上缺的字。")
    if len(unclear) * 2 >= len(look):
        return (f"有 {share:.0%} 的頁面要看圖，多半是辨識信心低或兩次辨識不一致，"
                "通常代表掃描太模糊、歪斜或有陰影；用掃描器 300 DPI 重掃會省下很多校對時間。")
    return (f"有 {share:.0%} 的頁面要看圖，多半是表格、分欄或插圖頁，不是掃描品質問題；"
            "圖文書、簡報與報表常見這種比例，照常逐頁看圖即可。")


def convert(pdf: Path, out: Path, *, output_mode: str = "separate", pages: str | None = None,
            max_side: int = 2400, two_pass: bool = True, convert_chinese: bool = True,
            ignore_text_layer: bool = False, engine=None) -> tuple[Path, Path, bool]:
    """``pdf`` may also be an image (see open_source). ``ignore_text_layer`` re-reads
    every page with OCR instead of trusting its text layer, for old scans whose
    layer looks normal but holds the wrong words; the old layer stays in the
    manifest for comparison."""
    if not MAX_SIDE_RANGE[0] <= max_side <= MAX_SIDE_RANGE[1]:
        raise ValueError(f"--max-side 須介於 {MAX_SIDE_RANGE[0]} 與 {MAX_SIDE_RANGE[1]}")
    started = monotonic()
    doc, source_notes = open_source(pdf)
    with doc:
        selected = choose_pages(pages, len(doc))
        needs_ocr = ignore_text_layer or any(
            page_has_scan(doc[n - 1]) or uncovered_pictures(doc[n - 1]) for n in selected)
        if needs_ocr and engine is None:
            engine = Engine()
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        stem = re.sub(r"[^\w\-]+", "_", pdf.stem, flags=re.UNICODE).strip("_") or "document"
        # mkdir with a random suffix prevents every rerun from overwriting human edits.
        run_dir = out / f"{stem}_ocr_{stamp}_{uuid.uuid4().hex[:8]}"
        run_dir.mkdir(parents=True, exist_ok=False)
        (run_dir / "assets/ocr").mkdir(parents=True)
        (run_dir / "review").mkdir()
        converter = back = None
        if convert_chinese:
            from opencc import OpenCC
            # Character conversion only: vocabulary rewriting can alter the author.
            converter = OpenCC("s2t")
            # Decides whether a page is Traditional already (see already_traditional).
            back = OpenCC("t2s")
        records = []
        page_blocks = []
        for n in selected:
            page = doc[n - 1]
            error = ""
            raw_lines, flags, signals = [], [], {}
            kept, unread = [], []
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
                elif not ignore_text_layer and not page_has_scan(page):
                    status, method, raw = "文字層", "text", native_text
                    pictures = uncovered_pictures(page)
                    if pictures:
                        # Text-layer words stay exact; only the pictures go to OCR.
                        method = "mixed"
                        masked = blank_out(image, page, [r for _, r in text_lines(page)], scale)
                        raw_lines, flags, texts, empty, unread = read_pictures(
                            engine, masked, page, pictures, scale, two_pass)
                        if texts:
                            raw = "\n\n".join([native_text, *texts])
                        signals = {"image_regions": len(pictures), "regions_without_text": empty,
                                   "two_pass": two_pass, **share_signals(flags, raw_lines)}
                        if unread:
                            signals["unread_regions"] = len(unread)
                    # Text pages with illustrations still need native visual interpretation, and
                    # OCR'd picture text sits after the native text, so its place needs the picture.
                    # get_image_info() also lists inline images, which get_images() leaves out.
                    if (method == "mixed" or page.get_image_info() or len(page.get_drawings()) >= 25
                            or len(page.find_tables().tables)):
                        status = "需看圖"
                    if RTL_WORD.search(native_text):
                        status, signals["rtl_text"] = "需看圖", True
                else:
                    method = "ocr"
                    usable = layer_usable(native_text)
                    # Visible digital text on a scan (stamp, header, page number) is exact:
                    # keep it and hide it from OCR, which would read I/l/1 or O/0 at random.
                    # Invisible spans are an older OCR guess and are re-read instead.
                    kept = text_lines(page, visible_only=True) if usable and not ignore_text_layer else []
                    target = blank_out(image, page, [r for _, r in kept], scale) if kept else image
                    raw_lines, second, unread = read_twice(engine, target, two_pass)
                    raw_lines, layout = vertical_order(raw_lines, target.width, target.height)
                    reordered = False
                    if not layout["vertical"]:
                        raw_lines, reordered = column_order(raw_lines, target.width)
                    status, flags, signals = suspicious(raw_lines, second, target.width, target.height,
                                                        columns_resolved=reordered, unread=len(unread))
                    if layout["vertical"]:
                        # The order of a vertical page is a guess: never lock it.
                        signals.update(vertical_text=True, vertical_reordered=layout["reordered"],
                                       vertical_bands=layout["bands"])
                        if layout["unsure"]:
                            signals["vertical_unsure"] = True
                        if layout["unsure"] or not layout["reordered"]:
                            status = "需看圖"
                        elif status == "未見疑點":
                            status = "請檢查"
                    raw = "\n".join(interleave(raw_lines, kept, page, scale))
                    if reordered:
                        signals["columns_reordered"] = True
                    if ignore_text_layer and native_text:
                        same = re.sub(r"\s", "", native_text) == re.sub(r"\s", "", raw)
                        signals.update(forced_ocr=True, matches_text_layer=same)
                        if status == "未見疑點" and not same:
                            status = "請檢查"
                    if kept:
                        signals["native_lines"] = len(kept)
                        if any(RTL_WORD.search(text) for text, _ in kept):
                            status, signals["rtl_text"] = "需看圖", True
                    if not usable:
                        signals["unusable_text_layer"] = True
                    if not raw.strip():
                        signals["no_text_found"] = True
                    # Preserve a potentially missed illustration rather than declaring it text-only.
                    if len(page.find_tables().tables) or len(page.get_drawings()) >= 25:
                        status = "需看圖"
                body = to_traditional(raw, converter, back)
                if converter and body == raw and converter.convert(raw) != raw:
                    signals["kept_traditional"] = True
                body = body.rstrip("\n") + ("\n" if body else "")
            except Exception as exc:
                error = f"{type(exc).__name__}: {exc}"
                status, body = "失敗", ""
                unread = []  # a failed page is redone as a whole; no half-finished hints
                signals.pop("unread_regions", None)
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
            if unread:  # page-image pixels, so the reviewer knows where words are missing
                record["unread_boxes"] = [[[round(x, 1), round(y, 1)] for x, y in box] for box in unread]
            if signals.get("forced_ocr"):
                record["replaced_text_layer"] = native_text
            records.append(record)
            print(f"[OCR] page={n} method={method} status={status}", flush=True)
        # Nothing to proofread is not a draft: photos, handwriting or blank pages
        # belong to the visual route, so the run fails instead of handing over an empty file.
        failures = [r["error"] for r in records if r["error"]]
        run_error = "" if any(r["raw_text"].strip() for r in records) else (
            f"選取頁都沒有抽到文字，其中 {len(failures)} 頁是轉換失敗（{failures[0][:300]}）；先排除這個原因再重跑"
        ) if failures else (
            "選取頁都沒有抽到文字（可能是照片、手寫、太淡或空白頁"
            + ("；有像文字的區塊卻讀不出字，可能是目前模型不支援的文字（例如韓文、俄文、阿拉伯文）或字太糊"
               if any(r["signals"].get("unread_regions") for r in records) else "")
            + "）；不適合當 OCR 草稿，請改走看圖流程（doc-to-md 加 --ocr off）")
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
            "source_kind": "pdf" if pdf.suffix.lower() == ".pdf" else "image",
            "ignore_text_layer": ignore_text_layer, "source_notes": source_notes,
            "original_sha256": sha((run_dir / "review/original.md").read_bytes()),
            "review_state": "review/review.json", "page_results": records,
            "seconds": round(monotonic() - started, 3),
        }
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        frontmatter = (f"---\ntitle: {title}\nocr_pipeline: true\nocr_manifest: {manifest_path.name}\n"
                       f"ocr_manifest_sha256: {sha(manifest_path.read_bytes())}\nlayout: page-adjacent\n---\n\n")
        md.write_text(frontmatter + "\n".join(page_blocks), encoding="utf-8", newline="\n")
        report = ["OCR 草稿與校對紀錄", f"來源：{pdf.name}", f"選取頁碼：{selected}",
                  "未見疑點不保證辨識正確；看不清的文字不可猜測。", *source_notes]
        for r in records:
            extra = page_notes(r) + ([r["error"]] if r["error"] else [])
            report.append(f"第 {r['page']} 頁：{r['method']}／{r['status']}" + "".join(f"／{x}" for x in extra))
        if models is not None:
            report.append(f"OCR 模型 SHA-256：已和 RapidOCR 公布值核對 {len(models)} 個檔案" if models
                          else "OCR 模型 SHA-256：沒有核對到（讀不到 RapidOCR 的模型雜湊表）")
        upright_pages = vertical_summary(records)
        if upright_pages:
            print(f"[OCR] {upright_pages}", flush=True)
            report.append(upright_pages)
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
            # --warmup loads the models first (downloading them the first time), then hashes them.
            engine = Engine() if warmup else None
            checked = engine.models if engine else verify_models(model_dir())
        except ModelMismatch as exc:
            print("MODEL_SHA256=mismatch")
            print(exc)
            return 2
        # Nothing checked before the first warm-up download, or if the table is unreadable.
        print(f"MODEL_SHA256={'ok' if checked else 'not-checked'} files={len(checked)}")
    if ok and warmup:
        from PIL import Image, ImageDraw
        image = Image.new("RGB", (600, 120), "white")
        ImageDraw.Draw(image).text((20, 35), "MODEL READINESS 123", fill="black", font_size=32)
        lines = engine.recognize(image)
        if not lines:
            raise RuntimeError("模型暖機沒有辨識結果")
        print("MODEL_WARMUP=ok")
    return 0 if ok else 2


def main() -> int:
    ap = argparse.ArgumentParser(description="把掃描或混合 PDF、截圖或照片交給本機 OCR，產生草稿與逐頁校對紀錄")
    ap.add_argument("input", nargs="?")  # kept as text so a pasted URL keeps its "//"
    ap.add_argument("-o", "--output", type=Path)
    ap.add_argument("--pages")
    ap.add_argument("--max-side", help=f"頁圖長邊像素，{MAX_SIDE_RANGE[0]}–{MAX_SIDE_RANGE[1]}",
                    type=int, default=2400)
    ap.add_argument("--single-pass", help="只辨識一次，不做縮小比對", action="store_true")
    ap.add_argument("--no-convert-chinese", help="正文保留辨識字形，不轉繁體字形", action="store_true")
    ap.add_argument("--output-mode", choices=["separate", "combined"], default="separate")
    ap.add_argument("--ignore-text-layer", action="store_true",
                    help="文字層也不採用，整頁重新辨識（舊掃描 PDF 的文字層看起來正常、內容卻錯時用）")
    ap.add_argument("--doctor", action="store_true")
    ap.add_argument("--warmup", action="store_true", help="預先載入模型；首次可能下載公開模型，無文件上傳")
    a = ap.parse_args()
    try:
        if a.doctor:
            return doctor(a.warmup)
        given, web = "", ""
        if a.input:
            from doc_md_router import local_input  # stdlib only; file:// becomes a path
            given, web = local_input(a.input)
        if web:
            ap.error(f"這是網址，不是本機檔案：{web}；本工具不下載網址，請先存到電腦再對檔案執行")
        source = Path(given) if given else None
        if not source or not source.is_file() or source.suffix.lower() not in {".pdf", *IMAGE_EXTS}:
            ap.error("需要存在的 PDF 或圖片（" + "、".join(sorted(IMAGE_EXTS)) + "）")
        md, manifest, ok = convert(source.resolve(), (a.output or source.parent).resolve(),
                                   output_mode=a.output_mode, pages=a.pages, max_side=a.max_side,
                                   two_pass=not a.single_pass, convert_chinese=not a.no_convert_chinese,
                                   ignore_text_layer=a.ignore_text_layer)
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
package_kb.py：把定稿的知識庫 Markdown 與它引用到的檔案裝進同一個 zip。

zip 裡只有一層資料夾，Markdown 與 assets/ 的相對位置維持不變；收到的人
解壓後用 Typora 之類的編輯器打開，圖片就會顯示，不必再自己搬圖。

用法：
    python3 package_kb.py <定稿.md> [--assets <圖片資料夾>] [-o <輸出.zip>] [--allow-incomplete]

打包前先交給 validate_kb 檢查：Markdown 裡還留著占位符，或圖片連結指不到
檔案，就停下來並列出原因，不產生缺圖的 zip。--allow-incomplete 只放行占位
符，斷掉的圖片連結照樣失敗。zip 先寫到暫存檔，成功才換上正式檔名。
"""
import argparse
import tempfile
import zipfile
import os
import re
import sys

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

# Trailing parts of a final file name that are dropped to get the archive's base name.
SUFFIX = re.compile(r"(_完整知識庫|_視覺知識庫|_知識庫)?\.md$")


def _cli_options(argv=None) -> argparse.Namespace:
    cli = argparse.ArgumentParser(
        description="先驗證知識庫 Markdown，再連同引用的圖片打包成一個可攜 zip",
    )
    cli.add_argument("md", help="定稿的知識庫 Markdown")
    cli.add_argument("-o", "--output",
                     help="zip 輸出位置（預設放在 Markdown 旁，檔名為 {主名}_知識庫.zip）")
    cli.add_argument("--assets", help="圖片根資料夾（預設是 Markdown 同層的 assets/）")
    cli.add_argument("--allow-incomplete", action="store_true",
                     help="交付草稿用：放行摘要與圖像占位符，圖片斷鏈依然算失敗")
    cli.add_argument("--accept-body-changes", action="store_true",
                     help="正文是刻意改的：不因正文和轉檔時不同而停下")
    return cli.parse_args(argv)


def _fail(code: int, *lines: str) -> None:
    for line in lines:
        print(line, file=sys.stderr)
    sys.exit(code)


def _zip_atomically(target: str, members: list[tuple[str, str]]) -> None:
    """Write (source, name-in-zip) pairs to a scratch file beside target, then rename it."""
    parent = os.path.dirname(target)
    os.makedirs(parent, exist_ok=True)
    handle, scratch = tempfile.mkstemp(dir=parent, suffix=".tmp", prefix=f".{os.path.basename(target)}.")
    os.close(handle)
    try:
        with zipfile.ZipFile(scratch, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
            for source, arcname in members:
                bundle.write(source, arcname)
        os.replace(scratch, target)
    finally:
        if os.path.exists(scratch):
            os.remove(scratch)


def main():
    """CLI entry: validate the Markdown, then bundle it with every file it links."""
    opts = _cli_options()
    source_md = os.path.abspath(opts.md)
    if not os.path.isfile(source_md):
        _fail(1, f"❌ 找不到要打包的 Markdown：{source_md}")

    md_dir, md_name = os.path.split(source_md)
    folder = SUFFIX.sub("", md_name) + "_知識庫"
    target = os.path.abspath(opts.output or os.path.join(md_dir, folder + ".zip"))
    asset_root = Path(opts.assets).expanduser().resolve() if opts.assets else None

    problems, attachments = inspect_markdown(Path(source_md), asset_root, opts.allow_incomplete,
                                             opts.accept_body_changes)
    if problems:
        _fail(
            2,
            f"❌ 知識庫尚未完成，或有不能安全打包的地方（{len(problems)} 項）：",
            *(f"   - {problem}" for problem in problems),
            "   → 先補完摘要、圖像解讀與斷掉的圖片連結；只有交付草稿時才加 --allow-incomplete。",
        )

    members = [(source_md, f"{folder}/{md_name}")]
    members += [(str(path), f"{folder}/{rel}") for rel, path in attachments]
    _zip_atomically(target, members)

    print(f"✅ zip 已完成：{target}")
    print(f"   內容：{folder}/{md_name}，另附 {len(attachments)} 個檔案（圖片與校對紀錄）")
    print(f"   📂 解壓後打開 {folder}/{md_name}，圖片靠相對路徑就會顯示，沒有斷鏈。")


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_PACKAGE_KB_PY_3F28BCD803
chmod +x "{{SYNC_ROOT}}/skills/doc-to-md/scripts/package_kb.py"

# doc-to-md/scripts/proofread_recheck.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/proofread_recheck.py")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/scripts/proofread_recheck.py" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_PROOFREAD_RECHECK_PY_9F79E2E69F'
#!/usr/bin/env python3
"""對方交回新版時，拿上一輪的勘誤清單逐條複查。

每一條標成五種結果之一：
  有改        新版在那個位置已經是清單建議的寫法
  沒改        新版在那個位置還是原文
  改錯        原文不見了，但換上的不是清單建議的寫法（或整段前後文都變了）
  找不到原文  清單抄的原文在舊版（沒給舊版時是新版）裡對不到
  判斷不了    只在沒給舊版時出現：原文不見了，但沒有足夠的依據說那一處換上的就是改法
沒有原文可比的條目（例如純版面意見）、欄數和表頭對不上的列標「略過」，留給人看。

比對前兩邊都先做同樣的整理：全形半形視為相同（Unicode NFKC）、所有空白與換行拿掉、
HTML 註解與 doc-to-md 的頁碼標記不算內文。原文和改法只差在全形半形或空白時，那一條
自動改用嚴格比對（只拿掉換行）。

只讀純文字與 Markdown；PDF、Word 先用 doc-to-md 轉成 Markdown 再比。這支程式不改任何輸入檔。

結束代碼：0 跑完（不論幾條沒改）；1 加了 --strict 而且有沒改、改錯、找不到原文、判斷不了
的條目，或有欄數對不上而沒比的列；2 參數、檔案或清單格式有問題。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

FIXED, UNCHANGED, WRONG, NOT_FOUND, SKIPPED = "有改", "沒改", "改錯", "找不到原文", "略過"
UNSURE = "判斷不了"
RESULT_KEYS = ((FIXED, "fixed"), (UNCHANGED, "unchanged"), (WRONG, "wrong"),
               (NOT_FOUND, "not_found"), (UNSURE, "unsure"), (SKIPPED, "skipped"))
OPEN_STATUSES = (UNCHANGED, WRONG, NOT_FOUND, UNSURE)

COLUMN_ALIASES = {
    "id": ("編號", "#", "no", "no.", "id"),
    "where": ("位置", "頁碼", "頁", "位置或頁碼", "頁碼或位置", "where", "page"),
    "category": ("類別", "分類", "等級", "category"),
    "kind": ("類型", "kind", "type"),
    "original": ("原文", "original"),
    "suggestion": ("改法", "建議改法", "改後", "建議", "suggestion"),
    "reason": ("原因", "為什麼", "理由", "reason"),
}
DELETE_MARKS = ("（刪除）", "(刪除)")
TEXT_SUFFIXES = (".md", ".markdown", ".txt")
PAGE_MARK = re.compile(r"<!--\s*(?:doc-md-page|source-page)\s*:\s*(\d+)\s*-->")
COMMENT = re.compile(r"<!--.*?-->", re.S)
PAGE_HEADING = re.compile(r"^#{1,6}[ \t]*來源第[ \t]*\d+[ \t]*頁[ \t]*$", re.M)
IMAGE_LINE = re.compile(r"^[ \t]*!\[[^\]\n]*\]\([^)\n]*\)[ \t]*$", re.M)
CONTEXTS = (12, 6, 3)
SHORT_ORIGINAL = 4


class ListError(Exception):
    """勘誤清單讀不懂。"""


# ---------------------------------------------------------------- 文件整理


class Doc:
    """一份文件整理後的樣子：比對用的字串，加上每個字回到原檔的位置與頁碼。"""

    def __init__(self, raw: str, strict: bool = False, drop_running: bool = True):
        self.raw = raw
        chars, back, pages = [], [], []
        skip = [False] * len(raw)
        page_at = {}
        for found in COMMENT.finditer(raw):
            mark = PAGE_MARK.fullmatch(found.group(0))
            if mark:
                page_at[found.start()] = int(mark.group(1))
            for i in range(found.start(), found.end()):
                skip[i] = True
        for pattern in (PAGE_HEADING, IMAGE_LINE):
            for found in pattern.finditer(raw):
                for i in range(found.start(), found.end()):
                    skip[i] = True
        self.running_lines = _skip_running_lines(raw, skip, sorted(page_at)) if drop_running else 0
        page = None
        for i, ch in enumerate(raw):
            if i in page_at:
                page = page_at[i]
            if skip[i]:
                continue
            for out in _fold(ch, strict):
                chars.append(out)
                back.append(i)
                pages.append(page)
        self.text = "".join(chars)
        self.back = back
        self.pages = pages
        self.skip = skip

    def excerpt(self, start: int, end: int, pad: int = 14) -> str:
        """比對字串的 [start, end) 在原檔裡長什麼樣，前後各帶幾個字。"""
        if not self.back or (end <= start and pad == 0):
            return ""
        lo = self.back[max(0, min(start, len(self.back) - 1) - pad)]
        hi_index = min(len(self.back) - 1, max(end - 1, start) + pad)
        hi = self.back[hi_index] + 1
        shown = "".join(self.raw[i] for i in range(lo, hi) if not self.skip[i])
        return re.sub(r"\s+", " ", shown).strip()

    def page(self, index: int):
        if not self.pages:
            return None
        return self.pages[max(0, min(index, len(self.pages) - 1))]


RUNNING_MAX = 24  # a running header or footer is a short line
PAGE_NUMBER = re.compile(r"[-–—－\s]*(?:第\s*)?\d{1,4}(?:\s*頁)?[-–—－\s]*")


def _skip_running_lines(raw: str, skip: list, page_starts: list) -> int:
    """Mark the running headers and footers as skipped; return how many lines that was.

    A PDF's page header (the chapter name) and footer (the page number) come out as the first or last
    line of each page's text, so a sentence that runs over a page break gets them in its middle. A
    short line that is the first line of at least two pages, or the last line of at least two, is
    taken for one of those, and so is a bare page number in either place. Needs three pages or more.
    """
    if len(page_starts) < 3:
        return 0
    firsts, lasts = [], []
    for index, start in enumerate(page_starts):
        stop = page_starts[index + 1] if index + 1 < len(page_starts) else len(raw)
        lines, at = [], start
        for line in raw[start:stop].split("\n"):
            span = (at, at + len(line))
            at += len(line) + 1
            shown = "".join(raw[i] for i in range(span[0], span[1]) if not skip[i]).strip()
            if shown:
                lines.append((fold(shown), span))
        if lines:
            firsts.append(lines[0])
            if len(lines) > 1:
                lasts.append(lines[-1])
    dropped = 0
    for group in (firsts, lasts):
        seen: dict = {}
        for key, _ in group:
            seen[key] = seen.get(key, 0) + 1
        numbers = sum(1 for key, _ in group if PAGE_NUMBER.fullmatch(key))
        for key, (lo, hi) in group:
            repeated = seen[key] >= 2 and len(key) <= RUNNING_MAX and not key.endswith(("。", "；", "，", "、", "："))
            if repeated or (numbers >= 2 and PAGE_NUMBER.fullmatch(key)):
                for i in range(lo, hi):
                    skip[i] = True
                dropped += 1
    return dropped


def _fold(ch: str, strict: bool) -> str:
    if strict:
        return "" if ch in "\r\n" else ch
    return "".join(c for c in unicodedata.normalize("NFKC", ch) if not c.isspace())


def fold(text: str, strict: bool = False) -> str:
    return "".join(_fold(ch, strict) for ch in text)


def find_all(haystack: str, needle: str) -> list:
    spots, at = [], 0
    if not needle:
        return spots
    while True:
        at = haystack.find(needle, at)
        if at < 0:
            return spots
        spots.append(at)
        at += len(needle)


def count_outside(haystack: str, needle: str, mask: str) -> list:
    """needle 出現的位置，但不算落在 mask 出現範圍裡的那些。"""
    spots = find_all(haystack, needle)
    if not mask or needle not in mask:
        return spots
    covered = [(m, m + len(mask)) for m in find_all(haystack, mask)]
    return [s for s in spots if not any(a <= s and s + len(needle) <= b for a, b in covered)]


# ---------------------------------------------------------------- 讀清單


def _split_row(line: str) -> list:
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|") and not body.endswith("\\|"):
        body = body[:-1]
    cells = re.split(r"(?<!\\)\|", body)
    return [c.strip() for c in cells]


def _clean_cell(cell: str) -> str:
    cell = re.sub(r"<br\s*/?>", "\n", cell, flags=re.I).replace("\\|", "|").strip()
    if len(cell) >= 2 and cell.startswith("`") and cell.endswith("`") and "`" not in cell[1:-1]:
        cell = cell[1:-1]
    return cell


def _column_map(header: list) -> dict:
    mapping = {}
    for index, name in enumerate(header):
        key = name.strip().strip("*").strip().lower()
        for field, aliases in COLUMN_ALIASES.items():
            if key in aliases and field not in mapping:
                mapping[field] = index
    return mapping


def _is_divider(cells: list) -> bool:
    return bool(cells) and all(re.fullmatch(r":?-+:?", c.replace(" ", "")) for c in cells)


def parse_markdown_list(text: str) -> list:
    items, heading, mapping, width = [], "", None, 0
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        line = lines[index]
        stripped = line.strip()
        if stripped.startswith("#"):
            heading = stripped.lstrip("#").strip()
            mapping = None
        elif stripped.startswith("|"):
            cells = _split_row(line)
            if mapping is None:
                candidate = _column_map(cells)
                next_cells = _split_row(lines[index + 1]) if index + 1 < len(lines) else []
                if "original" in candidate and "suggestion" in candidate and _is_divider(next_cells):
                    mapping, width = candidate, len(cells)
                    index += 2
                    continue
            elif not _is_divider(cells):
                def cell(field):
                    at = mapping.get(field)
                    return _clean_cell(cells[at]) if at is not None and at < len(cells) else ""
                items.append({
                    "id": cell("id"), "where": cell("where"),
                    "category": cell("category") or heading, "kind": cell("kind"),
                    "original": cell("original"), "suggestion": cell("suggestion"),
                    "reason": cell("reason"),
                    # 欄數比表頭多：某一格裡有沒跳脫的 |，後面的欄全部位移，比了也是比到別的字。
                    "malformed": ("第 %d 行有 %d 欄，表頭只有 %d 欄；儲存格裡的 | 要寫成 \\|"
                                  % (index + 1, len(cells), width)) if len(cells) > width else "",
                })
        else:
            mapping = None  # 空行或一般文字都代表這張表結束
        index += 1
    return items


def parse_json_list(text: str) -> list:
    try:
        data = json.loads(text)
    except ValueError as error:
        raise ListError("JSON 讀不懂：%s" % error)
    if isinstance(data, dict):
        data = data.get("items")
    if not isinstance(data, list):
        raise ListError("JSON 要是一個陣列，或是有 items 陣列的物件")
    items = []
    for number, entry in enumerate(data, 1):
        if not isinstance(entry, dict):
            raise ListError("第 %d 筆不是物件" % number)
        item = {}
        for field, aliases in COLUMN_ALIASES.items():
            value = ""
            for key in (field,) + aliases:
                if key in entry and entry[key] is not None:
                    value = str(entry[key])
                    break
            item[field] = value.strip()
        if entry.get("delete") is True:
            item["suggestion"] = DELETE_MARKS[0]
        items.append(item)
    return items


def load_items(path: Path) -> list:
    try:
        text = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise ListError("清單不是 UTF-8：%s" % path)
    items = parse_json_list(text) if path.suffix.lower() == ".json" else parse_markdown_list(text)
    if not items:
        raise ListError("清單裡沒有找到勘誤（Markdown 要有「原文」與「改法」兩欄的表格）")
    for number, item in enumerate(items, 1):
        if not item["id"]:
            item["id"] = str(number)
        item["delete"] = item["suggestion"] in DELETE_MARKS
        if item["delete"]:
            item["suggestion"] = ""
    return items


# ---------------------------------------------------------------- 逐條比對


def _locate(new: Doc, used: set, left: str, right: str, room: int):
    """在新版找「左邊前後文…右邊前後文」，回傳中間那段的 (開始, 結束)。"""
    starts = find_all(new.text, left) if left else [0]
    for start in starts:
        inner = start + len(left)
        if inner in used:
            continue
        if right:
            end = new.text.find(right, inner, inner + room + len(right))
            if end < 0:
                continue
        else:
            end = len(new.text)
            if end - inner > room:
                continue
        return inner, end
    return None


def _one_sided(new: Doc, used: set, left: str, right: str, original: str, suggestion: str):
    """只有一邊前後文還在時，看它旁邊接的是原文還是改法。

    長的先比：改法是原文的開頭或結尾時（「的的」改「的」、「在在」改「在」），沒改的原文
    旁邊同樣對得到改法，先比短的就會把沒改看成有改。
    """
    for candidate in sorted((suggestion, original), key=len, reverse=True):
        if left:
            for start in find_all(new.text, left):
                inner = start + len(left)
                if candidate and inner not in used and new.text.startswith(candidate, inner):
                    return inner, inner + len(candidate)
        if right and candidate:
            for start in find_all(new.text, candidate + right):
                if start not in used:
                    return start, start + len(candidate)
    return None


def check_with_old(item: dict, old: Doc, new: Doc, original: str, suggestion: str) -> dict:
    spots = find_all(old.text, original)
    if not spots:
        note = "清單抄的原文在舊版對不到，請核對原文有沒有抄錯"
        if suggestion and suggestion in old.text:
            note += "；舊版裡已經有改法的寫法"
        return {"status": NOT_FOUND, "now": "", "note": note}
    room = max(len(original), len(suggestion)) * 3 + 20
    used, outcomes = set(), []
    for spot in spots:
        end = spot + len(original)
        hit, both_sides = None, None

        def two_sided(widths):
            for width in widths:
                left, right = old.text[max(0, spot - width):spot], old.text[end:end + width]
                found = _locate(new, used, left, right, room)
                if found:
                    return found, right
            return None, None

        # 先用長的前後文兩邊夾；夾不到（旁邊也被改了）就看「原文或改法＋一邊的長前後文」在不在；
        # 最後才用只有 3 個字的前後文去猜。3 個字的前後文在別處也常對得到（「十六、…如下：」），
        # 先猜它會把已經照改的條目指到無關的一段。
        hit, both_sides = two_sided(CONTEXTS[:2])
        if not hit:
            for width in CONTEXTS[:2]:
                left, right = old.text[max(0, spot - width):spot], old.text[end:end + width]
                hit = _one_sided(new, used, left, right, original, suggestion)
                if hit:
                    break
        if not hit:
            hit, both_sides = two_sided(CONTEXTS[2:])
            if hit and new.text[hit[0]:hit[1]] not in (original, suggestion):
                better = _moved_fix(old, new, used, original, suggestion)
                if better:
                    hit, both_sides = better, None
        if not hit:
            outcomes.append((WRONG, "", None, "這一處的前後文在新版也變了（可能整段改寫或刪掉），請人工看"))
            continue
        used.add(hit[0])
        middle = new.text[hit[0]:hit[1]]
        now, page = new.excerpt(hit[0], hit[1]), new.page(hit[0])
        if middle == suggestion and both_sides is not None and _same_as_old(new, hit[0], original, both_sides):
            # 兩邊前後文都在，而且同一個起點接的就是「原文＋舊版後文」：這一處和舊版一字不差，沒動。
            outcomes.append((UNCHANGED, new.excerpt(hit[0], hit[0] + len(original)), page, ""))
        elif middle == suggestion:
            outcomes.append((FIXED, now, page, ""))
        elif middle == original:
            outcomes.append((UNCHANGED, now, page, ""))
        else:
            outcomes.append((WRONG, now, page, "現在寫成「%s」" % (new.excerpt(hit[0], hit[1], 0) or "（空）")))
    return _merge(outcomes)


def _moved_fix(old: Doc, new: Doc, used: set, original: str, suggestion: str):
    """短前後文猜到的位置不是原文也不是改法時的最後一查：改法是不是其實已經在新版。

    條件都要成立才算：改法不是空的、至少 4 個字、不包含在原文裡；原文在新版一處都沒有了；
    改法在新版出現的次數比舊版多。回傳改法在新版第一個還沒用過的位置。
    """
    if len(suggestion) < SHORT_ORIGINAL or suggestion in original or find_all(new.text, original):
        return None
    spots = [at for at in find_all(new.text, suggestion) if at not in used]
    if not spots or len(find_all(new.text, suggestion)) <= len(find_all(old.text, suggestion)):
        return None
    return spots[0], spots[0] + len(suggestion)


def _same_as_old(new: Doc, inner: int, original: str, right: str) -> bool:
    """新版從 inner 起是不是「原文＋舊版後文」，也就是這一處和舊版完全一樣。

    只看這一個條件，不再用「往外多看幾個字像不像原文」推測：疊字的修正（「的的的」改成「的的」）
    改好之後往外看仍然像原文，但它接的後文已經對不上舊版。只有一邊前後文還在的情況由 _one_sided
    處理，那裡先比「原文＋前後文」，對不到才比改法。
    """
    if not right:
        return new.text[inner:] == original
    return new.text.startswith(original + right, inner)


def _merge(outcomes: list) -> dict:
    kinds = [o[0] for o in outcomes]
    if all(k == FIXED for k in kinds):
        status = FIXED
    elif WRONG in kinds:
        status = WRONG
    else:
        status = UNCHANGED
    first = next(o for o in outcomes if o[0] == status)
    notes = [first[3]] if first[3] else []
    if len(outcomes) > 1:
        tally = "、".join("%s %d" % (name, kinds.count(name))
                         for name in (FIXED, UNCHANGED, WRONG) if kinds.count(name))
        notes.append("舊版有 %d 處相同的原文：%s（只想指其中一處時，原文抄長一點）" % (len(outcomes), tally))
    return {"status": status, "now": first[1], "page": first[2], "note": "；".join(notes)}


def check_without_old(item: dict, new: Doc, original: str, suggestion: str) -> dict:
    left_over = count_outside(new.text, original, suggestion)
    done = count_outside(new.text, suggestion, original) if suggestion else []
    if left_over:
        note = "沒給舊版，只能看新版裡還有沒有原文"
        if done:
            note += "；新版同時也有改法的寫法（%d 處），可能只改了一部分" % len(done)
        spot = left_over[0]
        return {"status": UNCHANGED, "now": new.excerpt(spot, spot + len(original)),
                "page": new.page(spot), "note": note}
    close = near_miss(new.text, original, suggestion)
    if done:
        spot = done[0]
        shown = {"now": new.excerpt(spot, spot + len(suggestion)), "page": new.page(spot)}
        if close is not None:
            shown.update(status=UNSURE, now=new.excerpt(close, close + len(original)), page=new.page(close),
                         note="沒給舊版；新版有改法的寫法，但另有一處很像原文、只差一兩個字（見「新版現在的寫法」），"
                              "可能是原文被改成別的字，加 --old 舊版再查")
        elif len(suggestion) < SHORT_ORIGINAL:
            shown.update(status=UNSURE,
                         note="沒給舊版；改法只有 %d 個字，在別處出現也對得到，分不出這一處有沒有改。"
                              "加 --old 舊版，或把原文和改法連前後文抄長一點" % len(suggestion))
        else:
            shown.update(status=FIXED, note="沒給舊版，只確認新版有改法的寫法、沒有原文")
        return shown
    if item["delete"] and close is not None:
        return {"status": UNSURE, "now": new.excerpt(close, close + len(original)), "page": new.page(close),
                "note": "原文已不在新版，但有一處很像原文、只差一兩個字；沒給舊版，分不出是刪掉後剩下的還是改寫"}
    if item["delete"]:
        return {"status": FIXED, "now": "", "note": "原文已不在新版；沒給舊版，分不出是照建議刪掉還是改寫了"}
    return {"status": NOT_FOUND, "now": "",
            "note": "原文和改法在新版都對不到；加上 --old 舊版才分得出是改錯還是原文抄錯"}


def near_miss(text: str, original: str, suggestion: str):
    """新版裡長度和原文一樣、只差一兩個字的地方（第一處的位置）；沒有就回 None。

    3 到 5 個字的原文容許差 1 個字，6 個字以上容許差 2 個字；更短的原文到處都對得到，不查。
    落在改法出現範圍裡的不算（那是改好的地方本身）。
    """
    size = len(original)
    if size < 3:
        return None
    allowed = 1 if size < 6 else 2
    covered = [(m, m + len(suggestion)) for m in find_all(text, suggestion)] if suggestion else []
    # 差 allowed 個字以內，切成 allowed+1 段後至少有一段完全相同：先用那一段找候選位置。
    step = size // (allowed + 1)
    seen = set()
    for part in range(allowed + 1):
        lo = part * step
        hi = size if part == allowed else lo + step
        at = text.find(original[lo:hi])
        while at >= 0:
            start = at - lo
            if start >= 0 and start + size <= len(text) and start not in seen:
                seen.add(start)
                window = text[start:start + size]
                differ = sum(1 for a, b in zip(window, original) if a != b)
                if 0 < differ <= allowed and not any(a < start + size and start < b for a, b in covered):
                    return start
            at = text.find(original[lo:hi], at + 1)
    return None


def check_item(item: dict, docs: dict) -> dict:
    result = dict(item)
    result.update({"now": "", "page": None, "note": ""})
    if item.get("malformed"):
        result.update(status=SKIPPED, note="沒比：%s" % item["malformed"])
        return result
    if not fold(item["original"]):
        result.update(status=SKIPPED, note="沒有原文可比，請人工看")
        return result
    strict = fold(item["original"]) == fold(item["suggestion"]) and not item["delete"]
    original, suggestion = fold(item["original"], strict), fold(item["suggestion"], strict)
    if original == suggestion:
        result.update(status=SKIPPED, note="原文和改法相同（或只差在換行）")
        return result
    new = docs["new_strict"] if strict else docs["new"]
    old = docs.get("old_strict") if strict else docs.get("old")
    # 頁首頁尾預設不算內文。清單要改的剛好就是頁首頁尾時，濾掉之後會對不到：改用沒濾的那一份。
    tail = "_strict" if strict else ""
    whole_new, whole_old = docs.get("new_whole" + tail), docs.get("old_whole" + tail)
    missing = not find_all(old.text, original) if old else \
        not find_all(new.text, original) and not (suggestion and find_all(new.text, suggestion))
    if missing and whole_new is not None:
        if (whole_old is not None and find_all(whole_old.text, original)) or \
                (old is None and (find_all(whole_new.text, original) or (suggestion and find_all(whole_new.text, suggestion)))):
            new, old = whole_new, whole_old if old is not None else None
    verdict = check_with_old(item, old, new, original, suggestion) if old else \
        check_without_old(item, new, original, suggestion)
    if old is not None and new is whole_new and verdict["status"] == WRONG and suggestion:
        # 改的是頁首頁尾本身：它每頁重複，而且各頁後半（章名）本來就可能不同，拿每一處的前後文去夾會有幾處夾不到。
        # 原文在新版一處都不剩、改法的寫法至少有一處：算有改，並說明其餘幾處現在是別的寫法，請人翻一頁確認。
        done, before = find_all(new.text, suggestion), find_all(old.text, original)
        if done and not find_all(new.text, original):
            rest = max(0, len(before) - len(done))
            note = "改的是頁首頁尾：舊版 %d 處，新版照改法寫的有 %d 處、原文一處都不剩" % (len(before), len(done))
            if rest:
                note += "；另外 %d 處的頁首頁尾現在是別的寫法（例如章名不同的頁），請翻一頁確認" % rest
            verdict = {"status": FIXED, "now": new.excerpt(done[0], done[0] + len(suggestion)),
                       "page": new.page(done[0]), "note": note}
    notes = [verdict.get("note", "")]
    if strict:
        notes.append("原文和改法只差在全形半形或空白，這一條用嚴格比對")
    if len(fold(item["original"])) < SHORT_ORIGINAL:
        notes.append("原文不到 %d 個字，容易對到別處" % SHORT_ORIGINAL)
    result.update(status=verdict["status"], now=verdict.get("now", ""), page=verdict.get("page"),
                  note="；".join(n for n in notes if n))
    return result


def recheck(items: list, new_raw: str, old_raw=None) -> list:
    docs = {"new": Doc(new_raw), "new_strict": Doc(new_raw, strict=True)}
    if old_raw is not None:
        docs["old"], docs["old_strict"] = Doc(old_raw), Doc(old_raw, strict=True)
    if docs["new"].running_lines or (old_raw is not None and docs["old"].running_lines):
        docs["new_whole"] = Doc(new_raw, drop_running=False)
        docs["new_whole_strict"] = Doc(new_raw, strict=True, drop_running=False)
        if old_raw is not None:
            docs["old_whole"] = Doc(old_raw, drop_running=False)
            docs["old_whole_strict"] = Doc(old_raw, strict=True, drop_running=False)
    return [check_item(item, docs) for item in items]


# ---------------------------------------------------------------- 輸出


def _cell(text) -> str:
    return str(text or "").replace("\\", "\\\\").replace("|", "\\|").replace("\n", "<br>")


def summary_line(results: list) -> str:
    counts = " ".join("%s=%d" % (key, sum(1 for r in results if r["status"] == name))
                      for name, key in RESULT_KEYS)
    return "RESULT %s total=%d" % (counts, len(results))


def render_markdown(results: list, sources: dict) -> str:
    lines = ["# 勘誤複查", ""]
    for label in ("清單", "舊版", "新版"):
        lines.append("- %s：%s" % (label, sources.get(label) or "（沒給）"))
    lines += ["", "| 編號 | 位置 | 類別 | 結果 | 原文 | 改法 | 新版現在的寫法 | 說明 |",
              "| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |"]
    for r in results:
        now = r["now"]
        if now and r.get("page") is not None:
            now = "（新版第 %s 頁）%s" % (r["page"], now)
        lines.append("| " + " | ".join(_cell(v) for v in (
            r["id"], r["where"], r["category"], r["status"], r["original"],
            DELETE_MARKS[0] if r["delete"] else r["suggestion"], now, r["note"])) + " |")
    human = "、".join("%s %d" % (name, sum(1 for r in results if r["status"] == name))
                     for name, _ in RESULT_KEYS)
    lines += ["", "共 %d 條：%s。" % (len(results), human), "", summary_line(results)]
    return "\n".join(lines) + "\n"


def render_json(results: list, sources: dict) -> str:
    keep = ("id", "where", "category", "kind", "original", "suggestion", "delete", "reason",
            "status", "now", "page", "note", "malformed")
    payload = {"sources": sources, "items": [{k: r.get(k) for k in keep} for r in results],
               "counts": {key: sum(1 for r in results if r["status"] == name) for name, key in RESULT_KEYS}}
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


# ---------------------------------------------------------------- 命令列


def read_document(path: Path, label: str) -> str:
    if not path.is_file():
        raise ListError("%s找不到：%s" % (label, path))
    if path.suffix.lower() not in TEXT_SUFFIXES:
        raise ListError("%s要是 .md 或 .txt（%s）；PDF、Word 先用 doc-to-md 轉成 Markdown" % (label, path.name))
    try:
        return path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise ListError("%s不是 UTF-8：%s" % (label, path))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="拿上一輪的勘誤清單對新版文件，逐條標：有改／沒改／改錯／找不到原文（沒給舊版時另有「判斷不了」）。",
        epilog="清單格式見 references/proofread-rounds.md。結束代碼：0 跑完；1 加了 --strict 且有條目沒照改或沒比到；2 輸入有問題。")
    parser.add_argument("errata", help="勘誤清單：Markdown 表格（要有「原文」「改法」兩欄）或 .json")
    parser.add_argument("--new", required=True, help="對方交回的新版（.md 或 .txt）")
    parser.add_argument("--old", help="出勘誤時看的那一版（.md 或 .txt）；有給才分得出「改錯」和「找不到原文」")
    parser.add_argument("--out", help="把複查結果寫到這個檔（不能是任何一個輸入檔）；沒給就印在畫面上")
    parser.add_argument("--json", action="store_true", help="輸出 JSON，不輸出 Markdown 表")
    parser.add_argument("--strict", action="store_true",
                        help="有沒改、改錯、找不到原文、判斷不了的條目，或有欄數對不上而沒比的列時以 1 結束")
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    errata, new_path = Path(args.errata), Path(args.new)
    old_path = Path(args.old) if args.old else None
    try:
        if not errata.is_file():
            raise ListError("勘誤清單找不到：%s" % errata)
        items = load_items(errata)
        new_raw = read_document(new_path, "新版")
        old_raw = read_document(old_path, "舊版") if old_path else None
        if args.out:
            inputs = [p.resolve() for p in (errata, new_path, old_path) if p]
            if Path(args.out).resolve() in inputs:
                raise ListError("--out 不能和輸入檔同一個：%s" % args.out)
    except ListError as error:
        print("ERROR %s" % error, file=sys.stderr)
        return 2
    results = recheck(items, new_raw, old_raw)
    sources = {"清單": errata.name, "舊版": old_path.name if old_path else "", "新版": new_path.name}
    report = render_json(results, sources) if args.json else render_markdown(results, sources)
    if args.out:
        Path(args.out).write_text(report, encoding="utf-8")
        print("已寫入 %s" % args.out)
        print(summary_line(results))
    else:
        sys.stdout.write(report)
    if not old_path:
        print("NOTE 沒給 --old：分不出「改錯」和「找不到原文」，同一句出現多處時也只看整份；"
              "改法太短或另有很像原文的地方時標「判斷不了」。"
              "不到 %d 個字的改法一律判斷不了，所以沒給 --old 又加 --strict 時，清單裡只要有這種條目就以 1 結束。"
              % SHORT_ORIGINAL, file=sys.stderr)
    for r in results:
        if r.get("malformed"):
            print("WARN 編號 %s 沒比：%s" % (r["id"], r["malformed"]), file=sys.stderr)
    open_items = [r for r in results if r["status"] in OPEN_STATUSES or r.get("malformed")]
    return 1 if args.strict and open_items else 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_PROOFREAD_RECHECK_PY_9F79E2E69F

# doc-to-md/scripts/requirements-dnd.txt
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/requirements-dnd.txt")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/scripts/requirements-dnd.txt" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_REQUIREMENTS_DND_TXT_2B14A4A45F'
# 選配：讓選檔視窗可以直接把檔案拖進來（tkdnd 的 Python 包裝）。
# 裝不起來只會少了拖拉，按鈕選檔照常可用；不鎖版本。
tkinterdnd2
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_REQUIREMENTS_DND_TXT_2B14A4A45F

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
import hashlib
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


SUMMARY_BOX = "> [!note] 章節摘要"
BODY_STAMP = re.compile(r"^body_sha256: ([0-9a-f]{64})$", re.M)
BODY_COUNT = re.compile(r"^body_lines: (\d+)$", re.M)


def _split_frontmatter(text: str) -> tuple[str, list[str]]:
    """Frontmatter block (without its fences) and the lines after it."""
    lines = text.splitlines()
    if lines and lines[0].strip() == "---":
        for at in range(1, len(lines)):
            if lines[at].strip() == "---":
                return "\n".join(lines[1:at]), lines[at + 1:]
    return "", lines


def body_lines(text: str) -> list[str]:
    """The converted text the summaries must leave alone.

    Everything after the frontmatter except blank lines and the 章節摘要 boxes:
    a box starts at its ``> [!note] 章節摘要`` line and runs over the ``>`` lines
    right after it. Trailing spaces do not count. Ordinary quotes from the
    source stay in, so an edit to them is noticed too.
    """
    kept, in_box = [], False
    for raw in _split_frontmatter(text)[1]:
        line = raw.rstrip()
        if line.startswith(SUMMARY_BOX):
            in_box = True
            continue
        if in_box and line.startswith(">"):
            continue
        in_box = False
        if line:
            kept.append(line)
    return kept


def body_fingerprint(text: str) -> tuple[str, int]:
    """SHA-256 of the body lines and how many there are."""
    kept = body_lines(text)
    return hashlib.sha256("\n".join(kept).encode("utf-8")).hexdigest(), len(kept)


def stamp_body(markdown: str) -> str:
    """Add body_sha256 / body_lines to the frontmatter so validation can tell
    whether anything outside the summary boxes changed after conversion."""
    digest, count = body_fingerprint(markdown)
    head, rest = _split_frontmatter(markdown)
    if not head:
        return markdown
    head = BODY_COUNT.sub("", BODY_STAMP.sub("", head)).rstrip("\n")
    tail = "\n".join(rest)
    ending = "\n" if markdown.endswith("\n") else ""
    return f"---\n{head}\nbody_sha256: {digest}\nbody_lines: {count}\n---\n{tail}".rstrip("\n") + ending


def body_issue(text: str) -> str | None:
    """None when the body still matches its conversion stamp, or there is no stamp."""
    head = _split_frontmatter(text)[0]
    stamp = BODY_STAMP.search(head)
    if not stamp:
        return None
    digest, count = body_fingerprint(text)
    if digest == stamp.group(1):
        return None
    was = BODY_COUNT.search(head)
    if not was:
        lines = ""
    elif int(was.group(1)) == count:
        lines = f"（行數一樣是 {count} 行，但有字被改）"
    else:
        lines = f"（轉檔時 {was.group(1)} 行，現在 {count} 行）"
    return ("正文和轉檔時不一樣" + lines + "：章節摘要框以外的文字被改過。填摘要只能改摘要框，"
            "每行都要以 > 開頭；正文確實要改時，驗證或打包加 --accept-body-changes")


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
    accept_body_changes: bool = False,
) -> tuple[list[str], list[tuple[str, Path]]]:
    """Return issues and portable local assets, including OCR review records.

    A knowledge base stamped by doc_to_md.py also has its body checked against
    the stamp; ``accept_body_changes`` lets a deliberate edit through.
    """
    text = md_path.read_text(encoding="utf-8")
    issues: list[str] = []
    changed = body_issue(text)
    if changed and not accept_body_changes:
        issues.append(changed)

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
    parser.add_argument("--accept-body-changes", action="store_true",
                        help="正文是刻意改的（例如修正轉檔錯字）：不因正文和轉檔時不同而失敗")
    args = parser.parse_args()

    md_path = Path(args.md).expanduser().resolve()
    if not md_path.is_file():
        print(f"❌ 找不到 md：{md_path}", file=sys.stderr)
        return 1
    assets = Path(args.assets).expanduser().resolve() if args.assets else None
    issues, images = inspect_markdown(md_path, assets, args.allow_incomplete, args.accept_body_changes)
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
vlm_prep.py：doc-to-md 的視覺前處理（第一階段，全部在本機跑，不呼叫任何模型）

吃進掃描 PDF、圖表 PDF、單張圖片或一整個圖片資料夾，產出三樣東西：
  * assets/<主名>/ 底下的圖檔（PDF 轉出的 PNG，或圖片原檔的副本）
  * <主名>_VLM待解讀.md：每張圖一節，下面留好「圖像解讀」待填區塊
  * <主名>_manifest.json：圖檔清單，方便程式追蹤

看圖與填寫是第二階段，由 Codex、Claude 或 AntiGravity 的視覺工具完成。

PDF 怎麼取圖：
  * 抽樣頁平均字數太少就當成掃描檔，每一頁整頁存圖。
  * 文字型 PDF 只取內嵌點陣圖，太小、太扁或太長的（logo、分隔線）略過。
    預設把圖所在的頁面範圍連同白底重新渲染，透明 PNG 才不會變成黑底；
    要原始點陣資料時加 --raw-figures。
  * 用線條與色塊畫成的向量圖表沒有內嵌圖，改數頁面上的繪圖物件，
    到門檻就整頁存圖；--no-vector-pages 關閉這一步。
  * 內文有 Exhibit／Figure／圖表 標題、卻還沒取到圖的頁面，也整頁補存。

文字部分交給 doc_to_md.py，兩邊的輸出可再合併成完整知識庫。
"""

from __future__ import annotations  # PEP 604 hints on Python 3.9, fitz types without importing

import argparse
import json
import os
import re
import shutil
import sys
from collections.abc import Container, Iterable
from contextlib import suppress
from datetime import datetime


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

# PyMuPDF renders pages and reads embedded pictures; Pillow only reports the
# pixel size of loose image files. Both are optional at import time so --help
# still works on a half-finished install.
try:
    import pymupdf as fitz
except ImportError:
    try:
        import fitz  # module name used by PyMuPDF releases before the rename
    except ImportError:
        fitz = None
HAS_FITZ = fitz is not None

try:
    from PIL import Image
except ImportError:
    Image = None
HAS_PIL = Image is not None


PAGE_RENDER_DPI = 150          # whole-page renders: scans, slides, chart pages
SCANNED_CHARS_PER_PAGE = 60    # sampled average below this marks a scanned / image PDF
VECTOR_DRAW_THRESHOLD = 25     # drawing objects on one page that make it a chart page

# Embedded pictures under these limits are logos, rules and icons, not figures.
MIN_IMG_WIDTH, MIN_IMG_HEIGHT = 250, 200
MIN_IMG_AREA = 80_000
MAX_ASPECT_RATIO = 8

IMG_EXTS = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tif", ".tiff"}

_UNSAFE_NAME = re.compile(r"[^\w一-鿿\-]+")
# A caption line opens with one of these words followed by a number or name.
_CAPTION_START = re.compile(r"^(?:figure|exhibit|表|圖表?)\s*\w", re.I)


def log(msg: str):
    print(msg, flush=True)


def safe_stem(path: str) -> str:
    """Input name without extension, reduced to characters safe for a folder name."""
    base = os.path.splitext(os.path.basename(path))[0]
    return _UNSAFE_NAME.sub("_", base).strip("_") or "vlm"


def _asset_folder(assets_dir: str, stem: str) -> str:
    folder = os.path.join(assets_dir, stem)
    os.makedirs(folder, exist_ok=True)
    return folder


def _zoom(factor: float):
    return fitz.Matrix(factor, factor)


def _dims(pixmap) -> str:
    return f"{pixmap.width}x{pixmap.height}"


def _entry(kind: str, page_no: int, name: str, stem: str, folder: str, size: str, **extra) -> dict:
    """One output record; manifest.json keeps this key order, minus img_path."""
    record = {
        "kind": kind,
        "page": page_no,
        "filename": name,
        "img_path": os.path.join(folder, name),
        "rel_path": f"assets/{stem}/{name}",
        "size": size,
    }
    record.update(extra)
    return record


# ── PDF ──────────────────────────────────────────────────────────────────────

def is_scanned_pdf(doc: fitz.Document) -> tuple[bool, float]:
    """(looks scanned, average extractable characters) over at most the first 10 pages.

    A scanned or image-only PDF yields almost no text, so every page is rendered;
    a text PDF only needs its figures.
    """
    probe = range(min(len(doc), 10))
    letters = sum(len(doc[n].get_text("text").strip()) for n in probe)
    average = letters / max(len(probe), 1)
    return average < SCANNED_CHARS_PER_PAGE, average


def render_pages(doc: fitz.Document, stem: str, assets_dir: str | os.PathLike, dpi: int) -> list[dict]:
    """Save every page as page_NNN.png (scans, slide decks, infographics)."""
    folder = _asset_folder(assets_dir, stem)
    matrix = _zoom(dpi / 72.0)
    total = len(doc)
    saved = []
    for number, page in enumerate(doc, 1):
        name = f"page_{number:03d}.png"
        pixmap = page.get_pixmap(matrix=matrix)
        pixmap.save(os.path.join(folder, name))
        saved.append(_entry("page", number, name, stem, folder, _dims(pixmap)))
        log(f"   🖼️  第 {number}/{total} 頁存成 {name}")
    return saved


def _is_figure_sized(width: int, height: int) -> bool:
    """False for pictures too small or too elongated to carry content."""
    if width < MIN_IMG_WIDTH or height < MIN_IMG_HEIGHT:
        return False
    if width * height < MIN_IMG_AREA:
        return False
    long_side, short_side = max(width, height), max(min(width, height), 1)
    return long_side / short_side <= MAX_ASPECT_RATIO


def _picture_pixmap(doc, page, xref: int, raw: bool, scale: float):
    """Pixmap for one embedded picture plus a note for the progress line."""
    spots = [] if raw else page.get_image_rects(xref)
    if spots:
        # Draw the page area the picture covers: transparent pixels land on the
        # white page exactly as a PDF viewer shows them.
        return page.get_pixmap(clip=spots[0], matrix=_zoom(scale)), "，白底渲染"
    pixmap = fitz.Pixmap(doc, xref)  # the stored bitmap, alpha damage included
    if pixmap.colorspace and pixmap.colorspace.n > 3:  # CMYK cannot go straight to PNG
        pixmap = fitz.Pixmap(fitz.csRGB, pixmap)
    return pixmap, ""


def extract_figures(doc: fitz.Document, stem: str, assets_dir: str | os.PathLike,
                    raw: bool = False, render_scale: float = 2.0) -> list[dict]:
    """Save embedded pictures that pass the size filter as fig_NN_pP.png.

    The filter always looks at the stored picture size. By default a kept picture
    is re-rendered from its spot on the page at render_scale, which fixes PNGs
    whose transparency was flattened to black; raw=True, or a picture whose spot
    cannot be found, saves the stored bitmap instead.
    """
    folder = _asset_folder(assets_dir, stem)
    kept = []
    serial = 0
    for page_index, page in enumerate(doc):
        for info in page.get_images(full=True):
            try:
                if not _is_figure_sized(int(info[2]), int(info[3])):
                    continue
                serial += 1  # numbering also advances for a picture that then fails
                name = f"fig_{serial:02d}_p{page_index + 1}.png"
                pixmap, note = _picture_pixmap(doc, page, info[0], raw, render_scale)
                pixmap.save(os.path.join(folder, name))
                dims = _dims(pixmap)
                kept.append(_entry("figure", page_index + 1, name, stem, folder, dims))
                log(f"   📊 存下內嵌圖 {name}（{dims}{note}）")
            except Exception:
                continue
    if not kept:
        with suppress(OSError):
            os.rmdir(folder)
    return kept


def _drawing_count(doc, index: int) -> int:
    try:
        return len(doc[index].get_drawings())
    except Exception:
        return 0


def _save_chart_page(doc, index: int, matrix, folder: str, stem: str, **extra):
    """Render page index as chart_pNNN.png; None when the page cannot be drawn."""
    try:
        pixmap = doc[index].get_pixmap(matrix=matrix)
    except Exception:
        return None
    name = f"chart_p{index + 1:03d}.png"
    pixmap.save(os.path.join(folder, name))
    return _entry("chart_page", index + 1, name, stem, folder, _dims(pixmap), **extra)


def extract_vector_chart_pages(doc: fitz.Document, stem: str, assets_dir: str | os.PathLike, dpi: int,
                               threshold: int, skip_pages: Container[int]) -> list[dict]:
    """Render whole pages holding at least threshold drawing objects.

    get_images() only sees embedded bitmaps, so a chart drawn from vector bars,
    lines and areas would be lost; counting get_drawings() finds those pages.
    Pages in skip_pages (0-based) already produced a figure and are left out.
    """
    folder = _asset_folder(assets_dir, stem)
    matrix = _zoom(dpi / 72.0)
    charts = []
    for index in range(len(doc)):
        if index in skip_pages:
            continue
        strokes = _drawing_count(doc, index)
        if strokes < threshold:  # few drawings: almost always a plain text page
            continue
        entry = _save_chart_page(doc, index, matrix, folder, stem, drawings=strokes)
        if entry is None:
            continue
        charts.append(entry)
        log(f"   📈 第 {index + 1} 頁有 {strokes} 個向量物件，當成圖表頁存成 {entry['filename']}")
    return charts


def exhibit_caption_pages(doc: fitz.Document) -> set[int]:
    """0-based indexes of pages with a line that starts like an Exhibit / Figure / 圖表 caption."""
    hits = set()
    for index in range(len(doc)):
        try:
            rows = doc[index].get_text("text").splitlines()
        except Exception:
            continue
        if any(_CAPTION_START.match(row.strip()) for row in rows):
            hits.add(index)
    return hits


def render_caption_pages(doc: fitz.Document, stem: str, assets_dir: str | os.PathLike, dpi: int,
                         pages: Iterable[int], skip_pages: Container[int]) -> list[dict]:
    """Render captioned pages that still have no picture, so no caption lacks its image."""
    folder = _asset_folder(assets_dir, stem)
    matrix = _zoom(dpi / 72.0)
    added = []
    for index in sorted(pages):
        if index in skip_pages:
            continue
        entry = _save_chart_page(doc, index, matrix, folder, stem, via="caption")
        if entry is None:
            continue
        added.append(entry)
        log(f"   📑 第 {index + 1} 頁有圖表標題卻沒取到圖，整頁補存成 {entry['filename']}")
    return added


# ── Loose images ─────────────────────────────────────────────────────────────

def _image_sources(input_path: str) -> list:
    if not os.path.isdir(input_path):
        return [input_path]
    names = sorted(os.listdir(input_path))
    return [os.path.join(input_path, n) for n in names if os.path.splitext(n)[1].lower() in IMG_EXTS]


def _pixel_size(path: str) -> str:
    if not HAS_PIL:
        return "?"
    try:
        with Image.open(path) as picture:
            return f"{picture.width}x{picture.height}"
    except Exception:
        return "?"


def _probe(path: str) -> tuple[int, bool, str]:
    """(frames, animated, format) of one picture file.

    A multi-page TIFF is a document and gets one image per page; an animated
    GIF, WebP or PNG is a clip and keeps its first frame only.
    """
    if not HAS_PIL:
        return 1, False, ""
    try:
        with Image.open(path) as picture:
            frames = max(1, int(getattr(picture, "n_frames", 1)))
            moving = bool(getattr(picture, "is_animated", False)) and picture.format != "TIFF"
            return frames, moving, picture.format or ""
    except Exception:
        return 1, False, ""


# Claude's image reader refuses these outright ("cannot read binary files"),
# so a single picture in one of them is handed over as a PNG instead.
VIEWER_UNREADABLE = {".tif", ".tiff", ".bmp"}


def _needs_png(path: str, ext: str) -> bool:
    """True when a copied file would show differently from what OCR sees.

    That is a format the reader refuses, a photo lying on its side (EXIF
    Orientation), transparency, and any mode other than plain RGB or grey:
    16-bit grey shows as its high byte only (a 12-bit scan looks black) and
    CMYK depends on the viewer.
    """
    if ext in VIEWER_UNREADABLE:
        return True
    if not HAS_PIL:
        return False
    try:
        with Image.open(path) as picture:
            if picture.getexif().get(0x0112, 1) in range(2, 9):
                return True
            return picture.mode not in ("RGB", "L") or "transparency" in picture.info
    except Exception:
        return False


def _save_frame(source: str, index: int, target: str) -> str:
    """Write frame ``index`` of ``source`` as an upright 8-bit PNG and return its size.

    The pixels get the same preparation as the local OCR route (ocr_to_md):
    decoded from memory, turned by EXIF, 16-bit grey stretched, transparency
    put on paper, CMYK and palettes made RGB.
    """
    from ocr_to_md import ocr_ready, open_still
    frame = ocr_ready(open_still(source, index))
    frame.save(target, format="PNG")
    return f"{frame.width}x{frame.height}"


def _size_remark(path: str) -> str:
    """One line about a picture past Pillow's warning size, or "" for a normal one.

    Every page of a multi-page TIFF is checked, since each becomes a picture
    of its own; a page past the refusal size is reported by ``_collect_images``.
    """
    if not HAS_PIL:
        return ""
    limit = Image.MAX_IMAGE_PIXELS or float("inf")
    try:
        with Image.open(path) as picture:
            width, height = picture.size
            pages = int(getattr(picture, "n_frames", 1)) if picture.format == "TIFF" else 1
            where = ""
            for index in range(1, pages):
                if width * height > limit:
                    break
                try:
                    picture.seek(index)
                except Exception:
                    continue
                if limit < picture.width * picture.height <= 2 * limit:  # above that the page is refused
                    (width, height), where = picture.size, f"第 {index + 1} 頁"
    except Image.DecompressionBombError:
        return "像素數超過 Pillow 的安全上限，沒有轉換，只附原檔；請先縮小或裁切再交給 AI 看"
    except Exception:
        return ""
    if width * height > limit:
        return (f"{where}有 {width}×{height} 像素，超過 Pillow 的提醒門檻（還沒到拒讀的上限），照樣處理；"
                "看圖工具可能打不開這麼大的圖")
    return ""


def collect_images(input_path: str | os.PathLike, stem: str, assets_dir: str | os.PathLike) -> list[dict]:
    """``_collect_images`` with Pillow's English size warning replaced by one line of ours."""
    if not HAS_PIL:
        return _collect_images(input_path, stem, assets_dir)
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", Image.DecompressionBombWarning)
        return _collect_images(input_path, stem, assets_dir)


def _collect_images(input_path: str | os.PathLike, stem: str, assets_dir: str | os.PathLike) -> list[dict]:
    """Copy one image, or every image directly inside a folder, into assets as img_NNN.<ext>.

    A multi-page TIFF becomes one PNG per page (img_NNN_p01.png …): image viewers,
    and the vision pass with them, show only its first page, so the other pages
    used to disappear without a word. An animated GIF, WebP or PNG keeps only
    its first frame, and the scaffold says so. A picture that would not show
    as OCR sees it (``_needs_png``) is saved as PNG; if that fails, the original
    is copied and its note says why, so one bad file does not stop the batch.
    """
    folder = _asset_folder(assets_dir, stem)
    copied = []
    slot = 0
    for number, source in enumerate(_image_sources(input_path), 1):
        original = os.path.basename(source)
        ext = os.path.splitext(source)[1].lower()
        frames, moving, kind = _probe(source)
        remark = _size_remark(source)
        if remark:
            log(f"   ⚠️  {original} {remark}")
        if frames > 1 and not moving:
            log(f"   📑 {original} 有 {frames} 頁，逐頁拆成圖檔")
            pages, lost = [], []
            for index in range(frames):
                name = f"img_{number:03d}_p{index + 1:02d}.png"
                try:
                    size = _save_frame(source, index, os.path.join(folder, name))
                except Exception as exc:
                    lost.append(f"第 {index + 1} 頁（{type(exc).__name__}: {exc}）")
                    continue
                slot += 1
                pages.append(_entry("image", slot, name, stem, folder, size,
                                    orig_name=f"{original} 第 {index + 1}/{frames} 頁"))
            if lost and pages:  # no entry may point at a file that was never written
                pages[0]["note"] = f"{original} 有頁讀不出來、沒有交給 AI：" + "、".join(lost)
                log(f"   ⚠️  {pages[0]['note']}")
            elif lost:
                slot += 1
                name = f"img_{number:03d}{ext}"
                shutil.copy2(source, os.path.join(folder, name))
                note = "每一頁都轉不成 PNG，改附原檔，可能打不開：" + "、".join(lost)
                pages.append(_entry("image", slot, name, stem, folder, "?", orig_name=original, note=note))
                log(f"   ⚠️  {original}：{note}")
            copied.extend(pages)
            continue
        slot += 1
        if moving:
            name = f"img_{number:03d}.png"
            note = f"動態 {kind} 共 {frames} 格，這裡只取第一格；其他格的內容沒有交給 AI"
            try:
                size = _save_frame(source, 0, os.path.join(folder, name))
            except Exception as exc:
                name = f"img_{number:03d}{ext}"
                shutil.copy2(source, os.path.join(folder, name))
                size = _pixel_size(os.path.join(folder, name))
                note = f"第一格轉 PNG 失敗（{type(exc).__name__}: {exc}），改附原檔；" + note
            copied.append(_entry("image", slot, name, stem, folder, size, orig_name=original, note=note))
            log(f"   ⚠️  {original}：{note}")
            continue
        if _needs_png(source, ext):
            name = f"img_{number:03d}.png"
            try:
                size = _save_frame(source, 0, os.path.join(folder, name))
                copied.append(_entry("image", slot, name, stem, folder, size, orig_name=original))
                log(f"   🖼️  圖片 {original} 轉正、去透明並存為 8 位元 PNG：{name}")
                continue
            except Exception as exc:
                failure = f"轉 PNG 失敗（{type(exc).__name__}: {exc}），改附原檔，可能打不開或顯示不對"
        else:
            failure = ""
        name = f"img_{number:03d}{ext}"
        target = os.path.join(folder, name)
        shutil.copy2(source, target)
        extra = {"note": failure} if failure else {}
        copied.append(_entry("image", slot, name, stem, folder, _pixel_size(target), orig_name=original, **extra))
        log(f"   {'⚠️ ' if failure else '🖼️ '} 圖片 {original} 複製為 {name}" + (f"：{failure}" if failure else ""))
    return copied


# ── Markdown scaffold ────────────────────────────────────────────────────────
# validate_kb.py looks for the pending marker and the field hints below, and the
# agent workflow flips the marker to the done one after opening each image.

REVIEW_PENDING = "⬜ 未檢視"
REVIEW_DONE = "✅ 已檢視"
UNREADABLE = "圖中未能辨識"
_REVIEW_FIELDS = (
    ("類型", "（表格／圖表／流程圖／框架圖／截圖／照片／文字頁）"),
    ("內容", "（2-3 句：顯示什麼、關鍵數據、主要結論。數字一律從圖上讀，勿憑印象）"),
    ("原文出處（逐字）",
     f"（把圖上印的標題與 Source／來源 行逐字抄下；看不清寫「{UNREADABLE}」，**禁止杜撰來源或數據**）"),
    ("可檢索關鍵字", "（4-8 個詞，逗號分隔）"),
)
PLACEHOLDER = "\n".join(
    [f"> **🖼 圖像解讀**　｜　檢視狀態：{REVIEW_PENDING}（實際開圖看過後改成 {REVIEW_DONE}）"]
    + [f"> - **{label}**：{hint}" for label, hint in _REVIEW_FIELDS]
)

_FIGURE_TAG = "🖼 圖片（開圖判斷：是圖表就細看、是裝飾照可簡述）"
# kind -> (location template, tag); loose images use their file name instead.
_SECTION_LABELS = {
    "chart_page": ("第 {page} 頁（向量圖表）", "📊 數據圖表（必須開圖細看、抄出處）"),
    "page": ("第 {page} 頁", _FIGURE_TAG),
    "figure": ("第 {page} 頁", _FIGURE_TAG),
}


def _callout(*rows: str) -> str:
    return "".join(f"> {row}\n" for row in rows) + "\n"


def _section_title(entry: dict):
    label = _SECTION_LABELS.get(entry["kind"])
    if label is None:
        return entry.get("orig_name", f"圖片 {entry['page']}"), "🖼 圖片"
    where, tag = label
    return where.format(page=entry["page"]), tag


def build_scaffold(title, source, kind_label, items, scanned):
    """Markdown with one pending 圖像解讀 block per image, for the vision pass to fill.

    title and source go into the frontmatter, kind_label is the mode actually
    used, items are the records made above, and scanned adds the transcription note.
    """
    fields = (
        ("title", f'"{title}"'),
        ("source", f'"{source}"'),
        ("type", "VLM-pending"),
        ("items", len(items)),
        ("mode", kind_label),
        ("generated_at", f'"{datetime.now().strftime("%Y-%m-%d %H:%M")}"'),
        ("language", "zh-TW"),
    )
    pieces = ["---\n", *(f"{key}: {value}\n" for key, value in fields), "---\n\n"]
    pieces.append(f"# {title}｜視覺知識庫\n\n")
    pieces.append(_callout(
        "**ℹ️ 這份檔案還沒完成——它在等 AI 助手的眼睛**",
        "以下每張圖下方都有「圖像解讀」空格。請讓當前 Codex、Claude 或 AntiGravity 使用可用的視覺 adapter",
        "**逐張開圖**填寫（📊 數據圖表務必細看、抄出處；🖼 裝飾照可簡述）。完全免費、不需 API key。",
    ))
    if scanned:
        pieces.append(_callout(
            "**⚠️ 偵測到掃描／圖像型 PDF**",
            "這份 PDF 抽不出文字（內容是圖片）。每一頁都已渲染成圖檔，",
            "請 AI 助手不只描述、還要把整頁的**文字內容逐字謄寫**成 Markdown。",
        ))
    for number, entry in enumerate(items, 1):
        where, tag = _section_title(entry)
        pieces.append(f"## 圖像 {number:02d} — {where}（{entry['size']}）｜{tag}\n\n")
        pieces.append(f"![圖像 {number:02d}]({entry['rel_path']})\n\n")
        if entry.get("note"):
            pieces.append(_callout(f"⚠️ {entry['note']}"))
        pieces.append(f"{PLACEHOLDER}\n\n")
    return "".join(pieces)


# ── Pipeline ─────────────────────────────────────────────────────────────────

def _backfill_charts(doc, stem, assets, dpi, threshold, found, embedded):
    """Append vector chart pages, then captioned pages still without a picture.

    Returns True when any vector chart page was added.
    """
    drawn = extract_vector_chart_pages(doc, stem, assets, dpi, threshold,
                                       {fig["page"] - 1 for fig in embedded})
    found.extend(drawn)
    if drawn:
        log(f"   ✅ 另外補了 {len(drawn)} 個向量圖表頁（沒有內嵌點陣圖的數據圖表）")
    titled = exhibit_caption_pages(doc)
    covered = {entry["page"] - 1 for entry in found}
    captioned = render_caption_pages(doc, stem, assets, dpi, titled, covered)
    found.extend(captioned)
    if captioned:
        log(f"   ✅ 依圖表標題補存 {len(captioned)} 頁")
    return bool(drawn)


def _pdf_visuals(source, stem, assets, mode, dpi, vector_pages, threshold, raw_figures):
    """Collect the images one PDF needs; returns (items, scanned, mode label)."""
    doc = fitz.open(source)
    log(f"📄 讀取 PDF：{os.path.basename(source)}，共 {len(doc)} 頁")
    scanned, average = is_scanned_pdf(doc)
    kind = "掃描／圖像型 PDF" if scanned else "文字型 PDF"
    log(f"🔍 抽樣頁平均 {average:.0f} 字，判定為{kind}")

    label = mode
    if mode == "auto":
        mode = label = "pages" if scanned else "figures"
        log(f"🧭 auto 模式改用「{mode}」")

    found = []
    if mode in ("pages", "both"):
        found.extend(render_pages(doc, stem, assets, dpi))
    if mode in ("figures", "both"):
        embedded = extract_figures(doc, stem, assets, render_scale=dpi / 72.0, raw=raw_figures)
        found.extend(embedded)
        if mode == "figures" and vector_pages and not scanned:
            if _backfill_charts(doc, stem, assets, dpi, threshold, found, embedded):
                label = "figures+charts"
        if mode == "figures" and not found:
            log("   ⚠ 找不到夠大的內嵌圖，也沒有向量圖表頁；如果其實是掃描檔，改用 --mode pages")
    if mode == "figures" and not scanned:
        log("   💡 這份是文字型 PDF：文字請交給 doc-to-md，這裡只處理圖表（含向量 Exhibit）。")
    doc.close()
    return found, scanned, label


def _write_text(target, text):
    with open(target, "w", encoding="utf-8") as handle:
        handle.write(text)


def process(input_path, out_dir, mode, dpi, detect_vector_pages=True,
            vector_threshold=VECTOR_DRAW_THRESHOLD, raw_figures=False):
    """Run phase 1 for one input and return the exit code.

    input_path is a PDF, an image or a folder of images; out_dir receives
    assets/, the scaffold and the manifest; mode is auto, pages, figures or
    both; dpi applies to whole-page renders. The keyword switches mirror the
    --no-vector-pages, --vector-threshold and --raw-figures flags. Returns 0 on
    success and 1 when the input is missing, unsupported or yields no image.
    """
    if not os.path.exists(input_path):
        log(f"❌ 輸入不存在：{input_path}")
        return 1

    stem = safe_stem(input_path)
    suffix = os.path.splitext(input_path)[1].lower()
    assets = os.path.join(out_dir, "assets")
    os.makedirs(out_dir, exist_ok=True)

    scanned = False
    if suffix == ".pdf":
        if not HAS_FITZ:
            log("❌ 缺少 PyMuPDF，請改用安裝好的 VLM 轉換器：~/.codex/vlm-to-md/vlm-to-md")
            return 1
        items, scanned, label = _pdf_visuals(input_path, stem, assets, mode, dpi,
                                             detect_vector_pages, vector_threshold, raw_figures)
    elif suffix in IMG_EXTS or os.path.isdir(input_path):
        items, label = collect_images(input_path, stem, assets), "images"
    else:
        accepted = ", ".join(sorted(IMG_EXTS))
        log(f"❌ 不支援這種輸入：{suffix or '(資料夾?)'}。可用的有 PDF、圖片（{accepted}）與圖片資料夾。")
        return 1

    if not items:
        log("❌ 一張圖都沒產生，請確認輸入內容。")
        return 1

    scaffold_name = stem + "_VLM待解讀.md"
    scaffold_path = os.path.join(out_dir, scaffold_name)
    shown_source = os.path.basename(input_path.rstrip("/"))
    title = stem.replace("_", " ")
    _write_text(scaffold_path, build_scaffold(title, shown_source, label, items, scanned))
    public_items = [{key: value for key, value in entry.items() if key != "img_path"} for entry in items]
    listing = dict(source=input_path, mode=label, scanned=scanned, item_count=len(public_items),
                   md_file=scaffold_name, items=public_items)
    _write_text(os.path.join(out_dir, stem + "_manifest.json"),
                json.dumps(listing, ensure_ascii=False, indent=2))

    for line in (
        "",
        "✅ 第一階段完成（本機處理，沒有用到 token）",
        f"   • 圖像：{len(items)} 張",
        f"   • 圖檔資料夾：{os.path.join(assets, stem)}/",
        f"   • 待解讀檔：{scaffold_path}",
        "",
        "👉 第二階段：在 Codex、Claude 或 AntiGravity 裡說",
        f"   「請用視覺能力完成這份 VLM 待解讀檔：{scaffold_path}」",
        f"[DONE] scaffold saved to: {scaffold_path}",
    ):
        log(line)
    return 0


MODES = ("auto", "pages", "figures", "both")


def main():
    """CLI entry: parse flags, then hand off to the scaffold builder."""
    cli = argparse.ArgumentParser(
        description="視覺第一階段（doc-to-md）：把 PDF 或圖片整理成圖檔與待填的 Markdown 骨架，本機執行、不花 token",
    )
    cli.add_argument("input", help="PDF、單張圖片，或放圖片的資料夾")
    cli.add_argument("-o", "--output", help="輸出資料夾（預設：輸入檔所在的資料夾）")
    cli.add_argument("--mode", default="auto", choices=MODES,
                     help="auto 自動判斷；pages 每頁整頁存圖；figures 只取圖表；both 兩種都做")
    cli.add_argument("--auto", help="同 --mode auto，和 doc-to-md 的旗標一致", action="store_true")
    cli.add_argument("--dpi", default=PAGE_RENDER_DPI, type=int,
                     help=f"整頁存圖的解析度（預設 {PAGE_RENDER_DPI}）")
    cli.add_argument("--vector-threshold", default=VECTOR_DRAW_THRESHOLD, type=int,
                     help=f"一頁的向量物件數達到這個值就整頁存圖（預設 {VECTOR_DRAW_THRESHOLD}）")
    cli.add_argument("--no-vector-pages", help="不偵測向量圖表頁，也不依圖表標題補存，只取內嵌點陣圖",
                     action="store_true")
    cli.add_argument("--raw-figures", help="內嵌圖直接存原始點陣資料（透明處可能變黑）；預設用白底重新渲染",
                     action="store_true")
    opts = cli.parse_args()

    mode = "auto" if opts.auto else opts.mode
    if opts.output:
        out_dir = opts.output
    elif os.path.isdir(opts.input):
        out_dir = opts.input
    else:
        out_dir = os.path.dirname(os.path.abspath(opts.input))
    sys.exit(process(opts.input, out_dir, mode, opts.dpi,
                     detect_vector_pages=not opts.no_vector_pages,
                     vector_threshold=opts.vector_threshold,
                     raw_figures=opts.raw_figures))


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

import importlib.util
import json
import os
import subprocess  # each script runs as a separate CLI process
import sys
import tempfile
import unittest
from pathlib import Path

import fitz


SCRIPTS_DIR = Path(__file__).resolve().parents[1]


def needs(module: str, what: str):
    """Skip when this Python lacks a package that only one input format uses (the converter itself says so at run time)."""
    return unittest.skipUnless(importlib.util.find_spec(module),
                               f"這個 Python 沒有 {module}（{what}要用）；用 doc-to-md 安裝程式建的環境跑就會測到")


NEEDS_TXT = needs("chardet", "轉 TXT ")
NEEDS_EPUB = needs("ebooklib", "轉 EPUB ")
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

    @NEEDS_TXT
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

    @NEEDS_TXT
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
class RightToLeftPdfTests(unittest.TestCase):
    """PDF text layers in Arabic or Hebrew come out with letters and numbers moved."""

    def test_warning_names_the_pages_in_both_output_modes(self) -> None:
        filler = "<p>" + "Ordinary paragraph that keeps this page a text page. " * 4 + "</p>"
        with tempfile.TemporaryDirectory() as tmp:
            pdf = Path(tmp) / "mixed.pdf"
            with fitz.open() as doc:
                for extra in ("", '<p dir="rtl">السلام 5521</p>', "<p>280 人</p>"):
                    doc.new_page().insert_htmlbox(fitz.Rect(72, 72, 520, 400), filler + extra)
                doc.save(pdf)
            for mode in ("separate", "combined"):
                result = run_script(ROUTER, "--bundled-only", str(pdf), "-o", str(Path(tmp) / mode),
                                    "--output-mode", mode)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("有 1 頁（第 2 頁）含由右到左的文字", result.stdout, mode)
                self.assertIn("--visual force --vlm-mode pages", result.stdout)
            note = Path(tmp) / "plain.pdf"
            with fitz.open() as doc:
                doc.new_page().insert_htmlbox(fitz.Rect(72, 72, 520, 400), filler)
                doc.save(note)
            result = run_script(ROUTER, "--bundled-only", str(note), "-o", str(Path(tmp) / "plain"))
            self.assertNotIn("由右到左", result.stdout)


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

    @NEEDS_TXT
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


@NEEDS_EPUB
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


def gray16(width: int, height: int, paper: int, ink: int, box: tuple[int, int, int, int]):
    """A 16-bit grey picture (mode I;16) with one ink rectangle, built without numpy.

    Image.paste is no help here: Pillow pastes an int into I;16 as a doubled low byte.
    """
    import struct
    from PIL import Image
    left, top, right, bottom = box
    values = [ink if left <= x < right and top <= y < bottom else paper
              for y in range(height) for x in range(width)]
    return Image.frombytes("I;16", (width, height), struct.pack(f"<{len(values)}H", *values))


VISUAL = SCRIPTS_DIR / "vlm_prep.py"


class VisualScaffoldTests(unittest.TestCase):
    """vlm_prep.py output contract: file names, manifest records and the markers agents edit."""

    def test_drawn_chart_and_caption_pages_become_chart_items(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pdf = root / "deck.pdf"
            doc = fitz.open()
            drawn = doc.new_page()
            drawn.insert_text((72, 60), "Drawn chart page " + "G" * 120)
            for index in range(30):
                drawn.draw_line((72, 120 + index * 4), (300, 120 + index * 4))
            captioned = doc.new_page()
            captioned.insert_text((72, 60), "Caption page " + "H" * 120)
            captioned.insert_text((72, 90), "Exhibit 7: Costs")
            doc.save(pdf)
            doc.close()

            result = run_script(VISUAL, str(pdf), "--mode", "figures", "-o", str(root / "out"))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            scaffold = root / "out" / "deck_VLM待解讀.md"
            self.assertIn(f"[DONE] scaffold saved to: {scaffold}", result.stdout)
            manifest = json.loads((root / "out" / "deck_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["mode"], "figures+charts")
            self.assertEqual(manifest["md_file"], scaffold.name)
            first, second = manifest["items"]
            self.assertEqual(list(first), ["kind", "page", "filename", "rel_path", "size", "drawings"])
            self.assertEqual((first["filename"], first["drawings"]), ("chart_p001.png", 30))
            self.assertEqual((second["filename"], second["via"]), ("chart_p002.png", "caption"))
            text = scaffold.read_text(encoding="utf-8")
            self.assertEqual(text.count("⬜ 未檢視"), 2)
            self.assertIn("圖中未能辨識", text)
            self.assertIn("## 圖像 01 — 第 1 頁（向量圖表）", text)
            self.assertIn("![圖像 02](assets/deck/chart_p002.png)", text)

    def test_image_folder_is_copied_in_name_order(self) -> None:
        from PIL import Image

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "shots"
            folder.mkdir()
            Image.new("RGB", (40, 30), "red").save(folder / "b.png")
            Image.new("RGB", (20, 10), "blue").save(folder / "a.png")
            (folder / "readme.txt").write_text("skip me", encoding="utf-8")

            result = run_script(VISUAL, str(folder), "-o", str(root / "out"))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            manifest = json.loads((root / "out" / "shots_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["mode"], "images")
            self.assertEqual([(i["filename"], i["orig_name"], i["size"]) for i in manifest["items"]],
                             [("img_001.png", "a.png", "20x10"), ("img_002.png", "b.png", "40x30")])
            text = (root / "out" / "shots_VLM待解讀.md").read_text(encoding="utf-8")
            self.assertIn("## 圖像 01 — a.png（20x10）｜🖼 圖片\n", text)

    def test_packager_refuses_broken_image_link_even_for_drafts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            markdown = Path(tmp) / "gap_知識庫.md"
            markdown.write_text("# Gap\n\n![lost](assets/gap/none.png)\n", encoding="utf-8")
            result = run_script(PACKAGER, str(markdown), "--allow-incomplete")
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            self.assertFalse((Path(tmp) / "gap_知識庫.zip").exists())



class PageSplitTests(unittest.TestCase):
    """A multi-page TIFF used to reach the vision pass as one picture: pages 2+ vanished."""

    def test_multipage_tiff_becomes_one_image_per_page(self) -> None:
        from PIL import Image

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pages = [Image.new("RGB", (60, 40), colour) for colour in ("red", "green", "blue")]
            pages[0].save(root / "fax.tif", save_all=True, append_images=pages[1:])
            result = run_script(VISUAL, str(root / "fax.tif"), "-o", str(root / "out"))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            manifest = json.loads((root / "out" / "fax_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual([i["filename"] for i in manifest["items"]],
                             ["img_001_p01.png", "img_001_p02.png", "img_001_p03.png"])
            self.assertEqual(manifest["items"][1]["orig_name"], "fax.tif 第 2/3 頁")
            for item in manifest["items"]:
                self.assertTrue((root / "out" / item["rel_path"]).is_file())
            text = (root / "out" / "fax_VLM待解讀.md").read_text(encoding="utf-8")
            self.assertEqual(text.count("## 圖像 "), 3)

    def test_sixteen_bit_tiff_pages_keep_their_grey_ink(self) -> None:
        # Pillow's plain convert clipped every value above 255, so a scan with
        # ink at 3000 of 65535 reached the vision pass as an empty white page.
        from PIL import Image

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pages = []
            for ink_at in (5, 20):
                pages.append(gray16(40, 20, 61000, 3000, (ink_at, 5, ink_at + 10, 15)))
            pages[0].save(root / "scan16.tif", save_all=True, append_images=pages[1:])
            result = run_script(VISUAL, str(root / "scan16.tif"), "-o", str(root / "out"))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            manifest = json.loads((root / "out" / "scan16_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(len(manifest["items"]), 2)
            for item, ink_at in zip(manifest["items"], (5, 20)):
                with Image.open(root / "out" / item["rel_path"]) as saved:
                    grey = saved.convert("L")
                    self.assertEqual(grey.getextrema(), (0, 255))
                    self.assertEqual(grey.getpixel((ink_at + 5, 10)), 0)
                    self.assertEqual(grey.getpixel((ink_at + 5, 1)), 255)

    def test_single_twelve_bit_png_is_rewritten_as_eight_bit(self) -> None:
        # Viewers show a 16-bit file by its high byte: 12-bit data looks black.
        from PIL import Image

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            gray16(30, 10, 4000, 100, (10, 2, 20, 8)).save(root / "detector.png")
            Image.new("RGB", (8, 8), "red").save(root / "plain.png")
            for name in ("detector.png", "plain.png"):
                out = root / f"out_{name}"
                result = run_script(VISUAL, str(root / name), "-o", str(out))
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            item = json.loads((root / "out_detector.png" / "detector_manifest.json").read_text(encoding="utf-8"))["items"][0]
            self.assertEqual((item["filename"], item["size"]), ("img_001.png", "30x10"))
            with Image.open(root / "out_detector.png" / item["rel_path"]) as saved:
                self.assertEqual(saved.mode, "L")
                self.assertEqual((saved.getpixel((15, 5)), saved.getpixel((2, 2))), (0, 255))
            plain = json.loads((root / "out_plain.png" / "plain_manifest.json").read_text(encoding="utf-8"))["items"][0]
            copied = root / "out_plain.png" / plain["rel_path"]
            self.assertEqual(copied.read_bytes(), (root / "plain.png").read_bytes())

    def test_single_tiff_and_bmp_reach_the_reader_as_png(self) -> None:
        # Claude's image reader rejects .tif and .bmp as binary files.
        from PIL import Image

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "mixed"
            folder.mkdir()
            Image.new("CMYK", (12, 8), (0, 0, 0, 255)).save(folder / "a_scan.tif")
            Image.new("RGB", (6, 4), "blue").save(folder / "b_shot.bmp")
            Image.new("RGB", (5, 5), "red").save(folder / "c_photo.jpg")
            result = run_script(VISUAL, str(folder), "-o", str(root / "out"))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            items = json.loads((root / "out" / "mixed_manifest.json").read_text(encoding="utf-8"))["items"]
            self.assertEqual([(i["filename"], i["orig_name"], i["size"]) for i in items],
                             [("img_001.png", "a_scan.tif", "12x8"), ("img_002.png", "b_shot.bmp", "6x4"),
                              ("img_003.jpg", "c_photo.jpg", "5x5")])
            with Image.open(root / "out" / items[0]["rel_path"]) as saved:
                self.assertEqual((saved.mode, saved.getpixel((0, 0))), ("RGB", (0, 0, 0)))

    def test_tiff_page_orientation_keeps_pixels_in_place(self) -> None:
        # Opened from a path, Pillow 13 scrambles an uncompressed grey TIFF with
        # Orientation 5-8; the ink must land where an upright copy has it.
        from PIL import Image

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = Image.new("L", (60, 20), 255)
            for spot in ((0, 0), (1, 0), (0, 1)):
                first.putpixel(spot, 0)
            tags = Image.Exif()
            tags[0x0112] = 6  # stored lying on its side
            first.save(root / "side.tif", save_all=True, append_images=[Image.new("L", (60, 20), 255)],
                       exif=tags)
            result = run_script(VISUAL, str(root / "side.tif"), "-o", str(root / "out"))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            item = json.loads((root / "out" / "side_manifest.json").read_text(encoding="utf-8"))["items"][0]
            self.assertEqual(item["size"], "20x60")
            with Image.open(root / "out" / item["rel_path"]) as saved:
                grey = saved.convert("L")
                dark = [(x, y) for y in range(grey.height) for x in range(grey.width) if grey.getpixel((x, y)) < 128]
            self.assertEqual(dark, [(18, 0), (19, 0), (19, 1)])

    def test_animated_webp_and_png_keep_first_frame(self) -> None:
        from PIL import Image

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            frames = [Image.new("RGB", (16, 16), (step * 20, 0, 0)) for step in range(12)]
            for name in ("clip.webp", "clip.png"):
                frames[0].save(root / name, save_all=True, append_images=frames[1:], duration=40)
                out = root / f"out_{name}"
                result = run_script(VISUAL, str(root / name), "-o", str(out))
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                items = json.loads((out / f"clip_manifest.json").read_text(encoding="utf-8"))["items"]
                self.assertEqual(len(items), 1, name)
                self.assertIn("共 12 格", items[0]["note"])

    def test_sideways_jpeg_clear_png_and_cmyk_are_normalised(self) -> None:
        from PIL import Image

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "mixed"
            folder.mkdir()
            photo = Image.new("RGB", (40, 20), "white")
            photo.paste("black", (0, 0, 8, 8))  # ink in the stored top-left corner
            tags = Image.Exif()
            tags[0x0112] = 8  # viewer turns it 90 degrees anticlockwise
            photo.save(folder / "a_photo.jpg", exif=tags, quality=100)
            clear = Image.new("RGBA", (10, 10), (0, 0, 0, 0))
            clear.paste((0, 0, 0, 255), (0, 0, 3, 3))
            clear.save(folder / "b_clear.png")
            Image.new("CMYK", (6, 6), (0, 0, 0, 255)).save(folder / "c_ink.jpg")
            Image.new("RGB", (5, 5), "red").save(folder / "d_plain.jpg")
            result = run_script(VISUAL, str(folder), "-o", str(root / "out"))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            items = json.loads((root / "out" / "mixed_manifest.json").read_text(encoding="utf-8"))["items"]
            self.assertEqual([i["filename"] for i in items], ["img_001.png", "img_002.png", "img_003.png", "img_004.jpg"])
            with Image.open(root / "out" / items[0]["rel_path"]) as turned:
                self.assertEqual(turned.size, (20, 40))
                self.assertLess(turned.convert("L").getpixel((3, 36)), 64)   # corner moved to bottom-left
                self.assertGreater(turned.convert("L").getpixel((16, 3)), 192)
            with Image.open(root / "out" / items[1]["rel_path"]) as flat:
                self.assertEqual((flat.mode, flat.getpixel((1, 1)), flat.getpixel((8, 8))),
                                 ("RGB", (0, 0, 0), (255, 255, 255)))
            with Image.open(root / "out" / items[2]["rel_path"]) as ink:
                self.assertEqual(ink.mode, "RGB")

    def test_one_broken_picture_does_not_stop_the_folder(self) -> None:
        from PIL import Image

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "batch"
            folder.mkdir()
            (folder / "a_broken.tif").write_bytes(b"II*\x00not really a tiff")
            Image.new("RGB", (7, 3), "blue").save(folder / "b_fine.bmp")
            result = run_script(VISUAL, str(folder), "-o", str(root / "out"))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            items = json.loads((root / "out" / "batch_manifest.json").read_text(encoding="utf-8"))["items"]
            self.assertEqual([(i["filename"], i["orig_name"]) for i in items],
                             [("img_001.tif", "a_broken.tif"), ("img_002.png", "b_fine.bmp")])
            self.assertIn("轉 PNG 失敗", items[0]["note"])
            self.assertNotIn("note", items[1])

    def test_animated_gif_keeps_first_frame_and_says_so(self) -> None:
        from PIL import Image

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            frames = []
            for step in range(3):  # each frame different, or Pillow folds them into one
                frame = Image.new("RGB", (30, 30), "white")
                frame.paste("black", (step * 8, 0, step * 8 + 6, 30))
                frames.append(frame.convert("P"))
            frames[0].save(root / "spin.gif", save_all=True, append_images=frames[1:], duration=80)
            result = run_script(VISUAL, str(root / "spin.gif"), "-o", str(root / "out"))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            manifest = json.loads((root / "out" / "spin_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(len(manifest["items"]), 1)
            self.assertIn("只取第一格", manifest["items"][0]["note"])
            self.assertIn("動態 GIF 共 3 格", (root / "out" / "spin_VLM待解讀.md").read_text(encoding="utf-8"))


@NEEDS_TXT
class BodyStampTests(unittest.TestCase):
    """Filling summaries must leave the converted text alone; validation notices if it does not."""

    def setUp(self) -> None:
        sys.path.insert(0, str(SCRIPTS_DIR))
        import validate_kb
        self.kb = validate_kb
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        source = root / "lesson.txt"
        source.write_text("第一章 開場\n\n本章正文說明實驗共有 128 位學生參加，資料蒐集兩週。\n\n"
                          "第二章 結果\n\n結果顯示平均分數為 76 分，標準差 8 分。\n", encoding="utf-8")
        result = run_script(TEXT_CONVERTER, str(source), "-o", str(root / "kb"))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.md = next((root / "kb").glob("*_知識庫.md"))

    def fill(self, text: str) -> str:
        return (text.replace("（AI 助手將在此填入本節摘要）", "本節交代實驗規模。")
                    .replace("（AI 助手將在此填入關鍵字）", "實驗, 學生, 資料, 規模"))

    def test_converted_file_carries_a_body_stamp(self) -> None:
        head = self.md.read_text(encoding="utf-8").split("---")[1]
        self.assertRegex(head, r"\nbody_sha256: [0-9a-f]{64}\n")
        self.assertRegex(head, r"\nbody_lines: \d+\n")

    def test_summaries_only_pass_and_a_body_edit_fails(self) -> None:
        filled = self.fill(self.md.read_text(encoding="utf-8"))
        self.md.write_text(filled, encoding="utf-8")
        self.assertEqual(self.kb.inspect_markdown(self.md)[0], [])
        self.md.write_text(filled.replace("128 位", "129 位"), encoding="utf-8")
        issues = self.kb.inspect_markdown(self.md)[0]
        self.assertTrue(any("正文和轉檔時不一樣" in issue for issue in issues))
        self.assertEqual(self.kb.inspect_markdown(self.md, accept_body_changes=True)[0], [])
        refused = run_script(PACKAGER, str(self.md))
        self.assertEqual(refused.returncode, 2)
        allowed = run_script(PACKAGER, str(self.md), "--accept-body-changes")
        self.assertEqual(allowed.returncode, 0, allowed.stdout + allowed.stderr)

    def test_a_summary_line_outside_the_box_counts_as_a_body_edit(self) -> None:
        filled = self.fill(self.md.read_text(encoding="utf-8"))
        broken = filled.replace("> **摘要**：本節交代實驗規模。", "> **摘要**：本節交代實驗規模。\n補充說明沒有加上大於符號。", 1)
        self.md.write_text(broken, encoding="utf-8")
        self.assertTrue(self.kb.inspect_markdown(self.md)[0])

    def test_restamping_replaces_the_old_stamp_and_unstamped_files_are_not_checked(self) -> None:
        text = self.md.read_text(encoding="utf-8")
        again = self.kb.stamp_body(text)
        self.assertEqual(again.count("body_sha256:"), 1)
        self.assertEqual(again, text)
        plain = Path(self.tmp.name) / "old.md"
        plain.write_text("---\ntitle: 舊檔\n---\n\n# 舊檔\n\n正文。\n", encoding="utf-8")
        self.assertIsNone(self.kb.body_issue(plain.read_text(encoding="utf-8")))


class PickerWindowTests(unittest.TestCase):
    """doc_md_gui.py: the window only plans router commands; check those plans and the launchers."""

    def setUp(self) -> None:
        sys.path.insert(0, str(SCRIPTS_DIR))
        import doc_md_gui
        self.gui = doc_md_gui

    def test_plan_matches_each_kind_of_choice(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pdf, docx, deck = root / "a.pdf", root / "b.docx", root / "c.pptx"
            for path in (pdf, docx, deck):
                path.write_bytes(b"x")
            folder = root / "batch"
            folder.mkdir()
            opts = self.gui.Options(ocr="force", combined=True, overwrite=True)
            jobs, skipped = self.gui.plan_jobs([pdf, docx, folder, deck, root / "gone.pdf"], opts, python="PY")
            by_name = {job.source.name: job for job in jobs}
            self.assertEqual(set(by_name), {"a.pdf", "b.docx", "batch"})
            self.assertIn("--output-mode", by_name["a.pdf"].argv)
            self.assertEqual(by_name["a.pdf"].argv[by_name["a.pdf"].argv.index("--ocr") + 1], "force")
            self.assertNotIn("--output-mode", by_name["b.docx"].argv)  # combined is PDF only
            self.assertNotIn("--ocr", by_name["b.docx"].argv)
            self.assertEqual(by_name["batch"].result_dir, root / "batch_md")
            self.assertIn("--overwrite", by_name["batch"].argv)
            self.assertEqual(by_name["a.pdf"].result_dir, root)
            self.assertEqual(len(skipped), 2)
            self.assertTrue(any("anydoc" in message for message in skipped))

    def test_pictures_go_local_only_when_asked(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            shot = Path(tmp) / "shot.png"
            shot.write_bytes(b"x")
            for choice, expected in (("auto", None), ("off", None), ("force", "force"), ("always", "always")):
                jobs, _ = self.gui.plan_jobs([shot], self.gui.Options(ocr=choice), python="PY")
                argv = jobs[0].argv
                self.assertEqual(argv[argv.index("--ocr") + 1] if "--ocr" in argv else None, expected, choice)

    def test_several_files_into_one_folder_get_a_subfolder_each(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first, second = root / "x.pdf", root / "x.txt"
            first.write_bytes(b"x")
            second.write_text("x", encoding="utf-8")
            jobs, _ = self.gui.plan_jobs([first, second], self.gui.Options(out_dir=str(root / "out")), python="PY")
            self.assertEqual({job.result_dir for job in jobs}, {root / "out" / "x_pdf", root / "out" / "x_txt"})
            single, _ = self.gui.plan_jobs([first], self.gui.Options(out_dir=str(root / "out")), python="PY")
            self.assertEqual(single[0].result_dir, root / "out")

    @NEEDS_TXT
    def test_run_jobs_converts_and_reports_each_line(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "note.txt"
            source.write_text("第一章 開始\n內容。\n", encoding="utf-8")
            jobs, _ = self.gui.plan_jobs([source], self.gui.Options(bundled_only=True), python=sys.executable)
            seen: list[str] = []
            outcome = self.gui.run_jobs(jobs, seen.append)
            self.assertEqual([code for _, code in outcome], [0])
            self.assertTrue(list(Path(tmp).glob("*_知識庫.md")))
            self.assertTrue(any("[DONE] Markdown saved to:" in line for line in seen))

    def test_plan_cli_and_launchers(self) -> None:
        result = run_script(SCRIPTS_DIR / "doc_md_gui.py", "--plan", str(SKILL_DIR / "nothing-here.pdf"))
        self.assertEqual(result.returncode, 2)
        self.assertIn("skip:", result.stdout)
        bat = (SCRIPTS_DIR / "doc_md_gui.bat").read_bytes()
        self.assertTrue(all(byte < 128 for byte in bat), "the .bat must stay pure ASCII")
        command = SCRIPTS_DIR / "doc_md_gui.command"
        self.assertTrue(os.access(command, os.X_OK))
        self.assertEqual(subprocess.run(["bash", "-n", str(command)]).returncode, 0)

    def test_drag_and_drop_is_an_optional_install_step(self) -> None:
        requirement = (SCRIPTS_DIR / "requirements-dnd.txt").read_text(encoding="utf-8")
        self.assertIn("tkinterdnd2", requirement)
        self.assertNotRegex(requirement, r"tkinterdnd2\s*[=<>~]")  # no version pin
        shell = (SCRIPTS_DIR / "install.sh").read_text(encoding="utf-8")
        self.assertIn("requirements-dnd.txt", shell)
        self.assertIn("gui-venv", shell)
        batch = (SCRIPTS_DIR / "install.bat").read_text(encoding="utf-8")
        self.assertIn("requirements-dnd.txt", batch)
        launcher = (SCRIPTS_DIR / "doc_md_gui.command").read_text(encoding="utf-8")
        self.assertLess(launcher.index("gui-venv"), launcher.index("/venv/bin/python3"))
        self.assertIn("import tkinter, tkinterdnd2", launcher)


class DependencyPerFormatTests(unittest.TestCase):
    """2027-01-01 晚修：缺 EPUB、TXT 用的套件時，連 --help 與轉 PDF 都印 Missing packages 結束。"""

    def blocked(self, root: Path, *modules: str) -> dict[str, str]:
        stubs = root / "stubs"
        stubs.mkdir()
        for module in modules:
            (stubs / f"{module}.py").write_text('raise ImportError("blocked for the test")\n', encoding="utf-8")
        return {**os.environ, "PYTHONPATH": str(stubs), "PYTHONIOENCODING": "utf-8"}

    def test_help_and_pdf_work_without_the_epub_and_txt_packages(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            env = self.blocked(root, "chardet", "ebooklib", "bs4")
            result = run_script(TEXT_CONVERTER, "--help", env=env)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("usage:", result.stdout)
            pdf = root / "one.pdf"
            doc = fitz.open()
            doc.new_page().insert_text((72, 72), "Chapter 1 Overview " + "A" * 200)
            doc.save(pdf)
            doc.close()
            result = run_script(TEXT_CONVERTER, "--auto", str(pdf), "-o", str(root / "out"), env=env)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn("Missing packages", result.stdout)

    def test_a_format_still_names_the_package_it_needs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            env = self.blocked(root, "chardet", "ebooklib")
            note = root / "note.txt"
            note.write_text("第一章 開始\n內容。\n", encoding="utf-8")
            result = run_script(TEXT_CONVERTER, "--auto", str(note), "-o", str(root / "out"), env=env)
            self.assertEqual(result.returncode, 1)
            self.assertIn("Missing packages: chardet", result.stdout)
            self.assertNotIn("ebooklib", result.stdout)
            book = root / "book.epub"
            book.write_bytes(b"not a real book")
            result = run_script(TEXT_CONVERTER, "--auto", str(book), "-o", str(root / "out"), env=env)
            self.assertEqual(result.returncode, 1)
            self.assertIn("ebooklib", result.stdout)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_TESTS_TEST_DOC_TO_MD_PY_C55D405844

# doc-to-md/scripts/tests/test_ocr_vertical.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/tests/test_ocr_vertical.py")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/scripts/tests/test_ocr_vertical.py" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_TESTS_TEST_OCR_VERTICAL_PY_522FB72D20'
#!/usr/bin/env python3
"""Vertical (right-to-left) pages, text that is already Traditional, and the
router's search for an interpreter that has the OCR packages.

The order logic is tested with made-up text boxes, so no OCR engine is needed.
PyMuPDF is replaced by an empty stand-in when it is missing: nothing here opens
a document.
"""
from __future__ import annotations

import io
import sys
import types
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
try:
    import pymupdf  # noqa: F401
except ImportError:
    sys.modules["pymupdf"] = types.ModuleType("pymupdf")
import ocr_to_md  # noqa: E402
import doc_md_router  # noqa: E402


def box(text, x, y, w, h):
    return {"text": text, "score": 0.99, "box": [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]}


def column(text, x, y=100, h=700, w=60):
    return box(text, x, y, w, h)


class VerticalOrder(unittest.TestCase):
    def test_columns_are_read_from_the_right(self):
        # The engine hands columns over left to right, as on the 1925 manuscript.
        lines = [column("第五行文字很長", 100), column("第四行文字很長", 200), column("第三行文字很長", 300),
                 column("第二行文字很長", 400), column("第一行文字很長", 500)]
        ordered, info = ocr_to_md.vertical_order(lines, 700, 900)
        self.assertEqual([x["text"][:3] for x in ordered], ["第一行", "第二行", "第三行", "第四行", "第五行"])
        self.assertTrue(info["vertical"])
        self.assertTrue(info["reordered"])
        self.assertFalse(info["unsure"])
        self.assertEqual(info["bands"], 1)

    def test_pieces_of_one_column_run_top_to_bottom(self):
        lines = [column("左欄文字很長", 100), column("右欄下半", 405, y=500, h=300),
                 column("右欄上半", 400, y=100, h=300), column("中欄文字很長", 250)]
        ordered, _ = ocr_to_md.vertical_order(lines, 600, 900)
        self.assertEqual([x["text"] for x in ordered], ["右欄上半", "右欄下半", "中欄文字很長", "左欄文字很長"])

    def test_upper_and_lower_sections_are_kept_apart(self):
        upper = [column(f"上段第{n}行的文字", x, y=100, h=800) for n, x in ((3, 100), (2, 200), (1, 300))]
        lower = [column(f"下段第{n}行的文字", x, y=1000, h=800) for n, x in ((3, 100), (2, 200), (1, 300))]
        mixed = [upper[0], lower[0], upper[1], lower[1], upper[2], lower[2]]
        ordered, info = ocr_to_md.vertical_order(mixed, 500, 2000)
        self.assertEqual([x["text"][:4] for x in ordered],
                         ["上段第1", "上段第2", "上段第3", "下段第1", "下段第2", "下段第3"])
        self.assertEqual(info["bands"], 2)

    def test_a_short_column_joins_the_section_it_sits_in(self):
        upper = [column(f"上段第{n}行的文字", x, y=100, h=800) for n, x in ((2, 100), (1, 300))]
        lower = [column(f"下段第{n}行的文字", x, y=1000, h=800) for n, x in ((2, 100), (1, 300))]
        short = column("短行", 200, y=1100, h=200)
        ordered, _ = ocr_to_md.vertical_order(upper + [short] + lower, 500, 2000)
        self.assertEqual([x["text"][:4] for x in ordered],
                         ["上段第1", "上段第2", "下段第1", "短行", "下段第2"])

    def test_horizontal_page_is_left_alone(self):
        lines = [box(f"這是橫排的第 {n} 行文字", 50, 50 + 40 * n, 500, 30) for n in range(10)]
        ordered, info = ocr_to_md.vertical_order(lines, 600, 900)
        self.assertIs(ordered, lines)
        self.assertFalse(info["vertical"])

    def test_few_tall_boxes_do_not_make_a_vertical_page(self):
        lines = [box(f"這是橫排的第 {n} 行文字", 50, 50 + 40 * n, 400, 30) for n in range(10)]
        lines += [column("側邊書名", 520, y=50, h=300, w=40)]
        ordered, info = ocr_to_md.vertical_order(lines, 600, 900)
        self.assertIs(ordered, lines)
        self.assertFalse(info["vertical"])

    def test_mixed_page_is_reordered_but_marked_unsure(self):
        tall = [column("直排第三行文字", 100), column("直排第二行文字", 200), column("直排第一行文字", 300)]
        flat = [box("橫排的圖說文字一", 400, 820, 300, 30), box("橫排的圖說文字二", 400, 860, 300, 30)]
        ordered, info = ocr_to_md.vertical_order(tall + flat, 800, 900)
        self.assertEqual([x["text"] for x in ordered[:3]], ["直排第一行文字", "直排第二行文字", "直排第三行文字"])
        self.assertEqual([x["text"] for x in ordered[3:]], [x["text"] for x in flat])
        self.assertTrue(info["unsure"])

    def test_some_vertical_text_among_horizontal_is_only_warned_about(self):
        flat = [box(f"這是橫排的第 {n} 行文字", 50, 50 + 40 * n, 300, 30) for n in range(5)]
        tall = [column("直排甲行", 400, h=300), column("直排乙行", 480, h=300), column("直排丙行", 560, h=300)]
        ordered, info = ocr_to_md.vertical_order(flat + tall, 700, 900)
        self.assertEqual([x["text"] for x in ordered], [x["text"] for x in flat + tall])
        self.assertTrue(info["vertical"])
        self.assertFalse(info["reordered"])
        self.assertTrue(info["unsure"])


class VerticalNotes(unittest.TestCase):
    def notes(self, **signals):
        return ocr_to_md.page_notes({"signals": signals, "method": "ocr", "flagged_lines": []})

    def test_reordered_page_says_so(self):
        text = "／".join(self.notes(vertical_text=True, vertical_reordered=True, vertical_bands=2))
        self.assertIn("直排", text)
        self.assertIn("由右到左", text)
        self.assertIn("上下 2 段", text)
        self.assertIn("對照原圖", text)

    def test_unsure_page_carries_the_plain_warning(self):
        text = "／".join(self.notes(vertical_text=True, vertical_unsure=True))
        self.assertIn("這一頁是直排，行序可能不對，請對照原圖", text)

    def test_horizontal_page_has_no_vertical_note(self):
        self.assertNotIn("直排", "／".join(self.notes()))

    def test_run_summary_names_the_vertical_pages(self):
        records = [{"page": 1, "signals": {}}, {"page": 2, "signals": {"vertical_text": True}},
                   {"page": 5, "signals": {"vertical_text": True, "vertical_unsure": True}}]
        line = ocr_to_md.vertical_summary(records)
        self.assertIn("2、5", line)
        self.assertIn("直排", line)
        self.assertIn("對照原圖", line)
        self.assertEqual(ocr_to_md.vertical_summary(records[:1]), "")


class FakeChars:
    """Character tables standing in for OpenCC's s2t and t2s."""

    def __init__(self, table):
        self.table = table

    def convert(self, text):
        return "".join(self.table.get(ch, ch) for ch in text)


S2T = FakeChars({"余": "餘", "国": "國", "发": "發", "这": "這", "们": "們", "后": "後"})
T2S = FakeChars({"餘": "余", "國": "国", "發": "发", "這": "这", "們": "们", "後": "后", "盡": "尽", "與": "与"})


class AlreadyTraditional(unittest.TestCase):
    def test_traditional_text_keeps_its_one_to_many_characters(self):
        text = "余致力國民革命凡四十年，其目的在求中國之自由平等。余因盡瘁國事"
        self.assertTrue(ocr_to_md.already_traditional(text, S2T, T2S))
        self.assertEqual(ocr_to_md.to_traditional(text, S2T, T2S), text)

    def test_simplified_text_is_still_converted(self):
        text = "这是我们的国家，发展之后"
        self.assertFalse(ocr_to_md.already_traditional(text, S2T, T2S))
        self.assertEqual(ocr_to_md.to_traditional(text, S2T, T2S), "這是我們的國家，發展之後")

    def test_text_without_telling_characters_is_converted_as_before(self):
        self.assertFalse(ocr_to_md.already_traditional("一二三 ABC", S2T, T2S))
        self.assertEqual(ocr_to_md.to_traditional("余下的一二三", S2T, T2S), "餘下的一二三")

    def test_no_converter_means_no_change(self):
        self.assertEqual(ocr_to_md.to_traditional("这是", None, None), "这是")


class RouterFindsOcrPython(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.png = self.root / "shot.png"
        self.png.write_bytes(b"not a real picture; the router only checks the suffix")

    def route(self, found):
        err, out = io.StringIO(), io.StringIO()
        with patch.object(sys, "argv", ["doc-to-md", str(self.png), "--ocr", "force", "--bundled-only"]), \
                patch.object(ocr_to_md, "engine_available", return_value=(False, "No module named 'rapidocr'")), \
                patch.object(doc_md_router, "ocr_python", return_value=found), \
                patch.object(doc_md_router, "run", return_value=0) as run, \
                redirect_stderr(err), redirect_stdout(out):
            code = doc_md_router.main()
        return code, [call.args[0] for call in run.call_args_list], out.getvalue(), err.getvalue()

    def test_uses_the_interpreter_that_has_the_engine(self):
        other = "/opt/made-up/venv/bin/python3"  # secret-scan: allow (made-up test value)
        code, calls, out, _ = self.route(other)
        self.assertEqual(code, 0)
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0][0], other)
        self.assertTrue(calls[0][1].endswith("ocr_to_md.py"))
        self.assertIn("改用", out)

    def test_without_one_the_error_gives_the_next_step(self):
        code, calls, _, err = self.route(None)
        self.assertEqual(code, 2)
        self.assertEqual(calls, [])
        self.assertIn("rapidocr", err)
        self.assertIn("--with-ocr", err)
        self.assertIn("doc-to-md/venv", err)

    def test_probe_skips_the_running_interpreter_and_missing_ones(self):
        missing = self.root / "nowhere" / "python3"
        with patch.object(doc_md_router, "ocr_python_candidates", return_value=[Path(sys.executable), missing]):
            self.assertIsNone(doc_md_router.ocr_python())

    def test_probe_accepts_an_interpreter_whose_check_passes(self):
        good = self.root / "python3"
        good.write_text("", encoding="utf-8")
        done = types.SimpleNamespace(returncode=0)
        with patch.object(doc_md_router, "ocr_python_candidates", return_value=[good]), \
                patch.object(doc_md_router.subprocess, "run", return_value=done) as probe:
            self.assertEqual(doc_md_router.ocr_python(), str(good))
        self.assertEqual(probe.call_args.args[0][0], str(good))


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_TESTS_TEST_OCR_VERTICAL_PY_522FB72D20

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
                 patch.object(doc_md_router, "ocr_python", return_value=None), \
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


ORIENTATION = 0x0112  # EXIF tag, written out so the test does not lean on the code under test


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

    def test_grey_with_alpha_sits_on_white_paper(self):
        from PIL import Image
        half = Image.new("LA", (3, 1))
        half.putdata([(0, 255), (0, 0), (100, 128)])
        out = ocr_to_md.ocr_ready(half)
        self.assertEqual(out.mode, "RGB")
        pixels = row(out)
        self.assertEqual(pixels[:2], [(0, 0, 0), (255, 255, 255)])
        self.assertTrue(all(176 <= c <= 178 for c in pixels[2]), pixels)  # 100*0.5 + 255*0.5

    def test_light_ink_on_clear_background_gets_dark_paper(self):
        # On white paper such a caption disappears and the page counts as blank.
        from PIL import Image
        caption = Image.new("RGBA", (4, 1), (0, 0, 0, 0))
        caption.putpixel((1, 0), (250, 250, 250, 255))
        self.assertEqual(row(ocr_to_md.ocr_ready(caption)),
                         [(0, 0, 0), (250, 250, 250), (0, 0, 0), (0, 0, 0)])
        faint = Image.new("LA", (3, 1), (0, 0))
        faint.putpixel((0, 0), (230, 255))
        faint.putpixel((2, 0), (20, 10))  # a dark speck that is almost see-through
        self.assertEqual(row(ocr_to_md.ocr_ready(faint))[1], (0, 0, 0))

    def test_twelve_bit_data_in_sixteen_bit_file_is_not_white(self):
        import struct
        from PIL import Image
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "g12.png"
            Image.frombytes("I;16", (3, 1), struct.pack("<3H", 0, 2000, 4095)).save(path)
            with Image.open(path) as check:
                self.assertTrue(check.mode.startswith("I;16"), check.mode)
            self.assertEqual(row(ocr_to_md.ocr_ready(path))[::2], [0, 255])

    def test_camera_orientation_is_applied(self):
        from PIL import Image
        stored = Image.new("RGB", (6, 2), "white")
        stored.putpixel((0, 0), (0, 0, 0))
        cases = {6: ((2, 6), (1, 0)), 8: ((2, 6), (0, 5)), 3: ((6, 2), (5, 1))}
        with TemporaryDirectory() as tmp:
            for tag, (size, dark) in cases.items():
                with self.subTest(tag=tag):
                    path = Path(tmp) / f"o{tag}.png"
                    tags = Image.Exif()
                    tags[ORIENTATION] = tag
                    stored.save(path, exif=tags)
                    out = ocr_to_md.ocr_ready(path)
                    self.assertEqual(out.size, size)
                    self.assertEqual(out.getpixel(dark), (0, 0, 0))

    def test_image_page_is_built_upright(self):
        from PIL import Image
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "phone.jpg"
            tags = Image.Exif()
            tags[ORIENTATION] = 8
            stored = Image.new("RGB", (300, 100), "white")
            stored.paste("black", (0, 0, 40, 40))  # stored top-left corner
            stored.save(path, exif=tags, quality=100)
            doc, notes = ocr_to_md.open_source(path)
            self.assertEqual((doc[0].rect.width, doc[0].rect.height), (100, 300))
            self.assertEqual(notes, [])
            page = ocr_to_md.render(doc[0], 300).convert("L")
            doc.close()
        self.assertLess(page.getpixel((10, 290)), 64)   # Orientation 8: top-left goes bottom-left
        self.assertGreater(page.getpixel((90, 10)), 192)

    def test_bad_orientation_value_keeps_pixels(self):
        from PIL import Image
        img = Image.new("RGB", (4, 2))
        img.getexif()[ORIENTATION] = 42
        self.assertIs(ocr_to_md.ocr_ready(img), img)

    def test_engine_converts_before_calling_rapidocr(self):
        from PIL import Image
        seen = []

        class Result:
            boxes = txts = scores = None

        engine = ocr_to_md.Engine.__new__(ocr_to_md.Engine)
        engine.engine = lambda image, **switches: seen.append(image.mode) or Result()
        self.assertEqual(engine.recognize(Image.new("CMYK", (4, 4))), [])
        self.assertEqual(seen, ["RGB"])

    def test_engine_does_not_shrink_below_max_side(self):
        import types
        captured = {}
        fake = types.ModuleType("rapidocr")
        fake.RapidOCR = lambda params: captured.update(params) or (lambda image, **switches: None)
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
        fake.RapidOCR = lambda params: lambda image, **switches: None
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

    def lazy_rapidocr(self, recogniser: bytes, offline: bool = False):
        """A RapidOCR that fetches each model on first use, as 3.10.0 and later do."""
        import types

        class Lazy:
            def __init__(self, params):
                self.root = Path(params["Global.model_root_dir"])

            def __call__(self, image, use_det, use_cls, use_rec, **more):
                for wanted, name, data in ((use_det, "det.onnx", b"detector weights"),
                                           (use_cls, "cls.onnx", b"direction weights"),
                                           (use_rec, "rec.onnx", recogniser)):
                    if wanted and not (self.root / name).exists():
                        if offline:
                            raise ConnectionError(f"Failed to download {name}")
                        (self.root / name).write_bytes(data)
                line = [[10, 10], [200, 10], [200, 40], [10, 40]]
                return types.SimpleNamespace(boxes=[line], txts=("read",), scores=(0.99,)) if use_rec and use_det else None

        fake = types.ModuleType("rapidocr")
        fake.RapidOCR = Lazy
        table = {name: {ocr_review.sha(data)} for name, data in (
            ("det.onnx", b"detector weights"), ("cls.onnx", b"direction weights"), ("rec.onnx", b"reader weights"))}
        for patcher in (patch.dict(sys.modules, {"rapidocr": fake}),
                        patch.dict("os.environ", {"AGENT_DATA_HOME": str(self.root / "fresh")}),
                        patch.object(ocr_to_md, "model_table", return_value=table),
                        patch.object(ocr_to_md, "engine_available", return_value=(True, ""))):
            patcher.start()
            self.addCleanup(patcher.stop)

    def warmed_up(self):
        import io
        from contextlib import redirect_stdout
        out = io.StringIO()
        with redirect_stdout(out):
            code = ocr_to_md.doctor(warmup=True)
        return code, out.getvalue()

    def test_models_downloaded_by_this_run_are_hashed_before_reading(self):
        self.lazy_rapidocr(b"reader weights")
        self.assertEqual([m["file"] for m in ocr_to_md.Engine().models], ["cls.onnx", "det.onnx", "rec.onnx"])
        code, out = self.warmed_up()
        self.assertEqual(code, 0)
        self.assertIn("MODEL_SHA256=ok files=3", out)
        self.assertIn("MODEL_WARMUP=ok", out)

    def test_wrong_download_stops_the_run_and_the_warmup(self):
        self.lazy_rapidocr(b"something else")
        with self.assertRaises(ocr_to_md.ModelMismatch):
            ocr_to_md.Engine()
        code, out = self.warmed_up()
        self.assertEqual(code, 2)
        self.assertIn("MODEL_SHA256=mismatch", out)
        self.assertNotIn("MODEL_WARMUP=ok", out)

    def test_failed_download_stops_before_any_page(self):
        self.lazy_rapidocr(b"reader weights", offline=True)
        pdf = self.root / "scan.pdf"
        fixture(pdf)
        with self.assertRaises(ConnectionError):
            ocr_to_md.convert(pdf, self.root / "out")
        self.assertFalse((self.root / "out").exists())

    def test_a_damaged_model_offline_names_the_file_to_delete(self):
        # RapidOCR throws a damaged file's download error first; the user needs the file name.
        self.lazy_rapidocr(b"reader weights", offline=True)
        models = self.root / "fresh" / "doc-to-md" / "ocr-models"
        models.mkdir(parents=True)
        (models / "det.onnx").write_bytes(b"detector weights")
        (models / "cls.onnx").write_bytes(b"damaged")
        code, out = self.warmed_up()
        self.assertEqual(code, 2)
        self.assertIn("MODEL_SHA256=mismatch", out)
        self.assertIn("cls.onnx", out)


class EngineAvailable(unittest.TestCase):
    """``import rapidocr`` succeeds although a package its classes need is missing."""

    def test_missing_package_behind_the_lazy_class_is_reported(self):
        import types
        fake = types.ModuleType("rapidocr")

        def load(name):
            raise ImportError("No module named 'cv2'")

        fake.__getattr__ = load
        ort = types.ModuleType("onnxruntime")
        ort.InferenceSession = object
        with patch.dict(sys.modules, {"rapidocr": fake, "onnxruntime": ort}):
            available, reason = ocr_to_md.engine_available()
            self.assertFalse(available)
            self.assertIn("cv2", reason)
            fake.RapidOCR = object
            self.assertEqual(ocr_to_md.engine_available(), (True, ""))

    def test_doctor_and_auto_route_notice_a_missing_opencv(self):
        if not ocr_to_md.engine_available()[0]:
            self.skipTest("rapidocr not installed")
        import os
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "stub").mkdir()
            (root / "stub" / "cv2.py").write_text("raise ImportError('simulated: OpenCV is missing')\n")
            fixture(root / "scan.pdf")
            env = {**os.environ, "PYTHONPATH": str(root / "stub")}

            def ran(script, *argv):
                return subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, argv)], env=env,
                                      capture_output=True, text=True, encoding="utf-8")

            doctor = ran("ocr_to_md.py", "--doctor")
            self.assertEqual(doctor.returncode, 2)
            self.assertIn("OCR_DEPENDENCIES=missing", doctor.stdout)
            auto = ran("doc_md_router.py", root / "scan.pdf", "-o", root / "auto", "--bundled-only")
            self.assertEqual(auto.returncode, 0, auto.stderr)
            self.assertIn("VLM fallback", auto.stdout)
            self.assertTrue(list((root / "auto").glob("*_VLM待解讀.md")))
            forced = ran("doc_md_router.py", root / "scan.pdf", "-o", root / "forced", "--ocr", "force", "--bundled-only")
            self.assertEqual(forced.returncode, 2)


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


def prose_line(text, x, y, width=330):
    return {"text": text, "score": 1.0, "box": [[x, y], [x + width, y], [x + width, y + 20], [x, y + 20]]}


class ColumnOrder(unittest.TestCase):
    """A plain two-column page is regrouped; anything that might be a table is not."""

    def two_columns(self, rows=5):
        lines = []
        for row in range(rows):
            y = 100 + row * 60
            lines.append(prose_line(f"左欄第{row + 1}行的句子內容比較長", 60, y))
            lines.append(prose_line(f"右欄第{row + 1}行的句子內容比較長", 560, y))
        return lines

    def test_plain_two_columns_read_left_then_right(self):
        ordered, regrouped = ocr_to_md.column_order(self.two_columns(), 1000)
        self.assertTrue(regrouped)
        self.assertEqual([line["text"][:2] for line in ordered], ["左欄"] * 5 + ["右欄"] * 5)
        status, _, signals = ocr_to_md.suspicious(ordered, None, 1000, 1400, columns_resolved=True)
        self.assertEqual(status, "請檢查")
        self.assertTrue(signals["columns_hint"])

    def test_line_across_the_middle_short_cells_or_too_few_lines_keep_engine_order(self):
        crossing = self.two_columns() + [prose_line("橫跨兩欄的標題文字也很長", 300, 40, width=400)]
        cells = [prose_line(str(n), x, 100 + n * 40, width=60) for n in range(5) for x in (60, 560)]
        for lines in (crossing, cells, self.two_columns(rows=3)):
            ordered, regrouped = ocr_to_md.column_order(lines, 1000)
            self.assertFalse(regrouped)
            self.assertEqual(ordered, lines)

    def test_side_by_side_must_overlap_in_height(self):
        stacked = ([prose_line(f"上方左側段落第{n}行文字", 60, 100 + n * 40) for n in range(4)]
                   + [prose_line(f"下方右側段落第{n}行文字", 560, 900 + n * 40) for n in range(4)])
        self.assertFalse(ocr_to_md.column_order(stacked, 1000)[1])


def inked(size, mark=0):
    """A white picture with a dark bar, so the page is not taken for a blank one."""
    from PIL import Image, ImageDraw
    picture = Image.new("RGB", size, "white")
    ImageDraw.Draw(picture).rectangle((10 + mark * 15, 10, 60 + mark * 15, 30), fill="black")
    return picture


def dark_spots(img):
    grey = img.convert("L")
    return [(x, y) for y in range(grey.height) for x in range(grey.width) if grey.getpixel((x, y)) < 128]


class ReviewedInputCases(unittest.TestCase):
    """Cases an independent review found after the 2026-12-06 input changes."""

    def test_uncompressed_grey_tiff_with_orientation_keeps_pixels_in_place(self):
        import struct
        from PIL import Image
        stored_l = Image.new("L", (60, 20), 255)
        for spot in ((0, 0), (1, 0), (0, 1)):
            stored_l.putpixel(spot, 0)
        values = [0 if (x, y) in ((0, 0), (1, 0), (0, 1)) else 60000 for y in range(20) for x in range(60)]
        stored_16 = Image.frombytes("I;16", (60, 20), struct.pack(f"<{len(values)}H", *values))
        expected = {6: [(18, 0), (19, 0), (19, 1)], 8: [(0, 58), (0, 59), (1, 59)]}
        with TemporaryDirectory() as tmp:
            for label, stored in (("L", stored_l), ("I;16", stored_16)):
                for tag, spots in expected.items():
                    with self.subTest(mode=label, tag=tag):
                        path = Path(tmp) / f"{label.replace(';', '')}_{tag}.tif"
                        tags = Image.Exif()
                        tags[ORIENTATION] = tag
                        stored.save(path, exif=tags)
                        out = ocr_to_md.ocr_ready(path)
                        self.assertEqual(out.size, (20, 60))
                        self.assertEqual(dark_spots(out), spots)
                        doc, _ = ocr_to_md.open_source(path)
                        self.assertEqual((doc[0].rect.width, doc[0].rect.height), (20, 60))
                        doc.close()

    def test_animated_webp_and_png_give_one_page(self):
        from PIL import Image
        frames = [Image.new("RGB", (16, 16), (step * 6, 0, 0)) for step in range(40)]
        with TemporaryDirectory() as tmp:
            for name, kind in (("clip.webp", "WEBP"), ("clip.png", "PNG")):
                path = Path(tmp) / name
                frames[0].save(path, save_all=True, append_images=frames[1:], duration=40)
                doc, notes = ocr_to_md.open_source(path)
                self.assertEqual(len(doc), 1, name)
                doc.close()
                self.assertEqual(notes, [f"動態 {kind} 共 40 格，只辨識第一格"])

    def test_long_screenshot_is_cut_between_lines(self):
        from PIL import Image
        shot = Image.new("RGB", (100, 1000), "white")
        bars = [(y, y + 12) for y in range(10, 990, 30)]  # a "line of text" every 30 px
        for top, bottom in bars:
            shot.paste("black", (5, top, 95, bottom))
        pieces = ocr_to_md.tall_slices(shot)
        self.assertGreater(len(pieces), 3)
        self.assertEqual(sum(p.height for p in pieces), 1000)
        cut, cuts = 0, []
        for piece in pieces[:-1]:
            self.assertLessEqual(piece.height, ocr_to_md.SLICE_RATIO * 100)
            cut += piece.height
            cuts.append(cut)
        for y in cuts:  # no bar is split
            self.assertFalse(any(top < y < bottom for top, bottom in bars), (y, cuts))
        self.assertEqual(ocr_to_md.tall_slices(Image.new("RGB", (100, 300))), [ocr_to_md.tall_slices(Image.new("RGB", (100, 300)))[0]])
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "long.png"
            shot.save(path)
            doc, notes = ocr_to_md.open_source(path)
            self.assertEqual(len(doc), len(pieces))
            doc.close()
            self.assertIn("切成", notes[0])

    def test_faint_veil_and_white_card_keep_white_paper(self):
        from PIL import Image, ImageDraw
        veil = Image.new("RGBA", (100, 100), (255, 255, 255, 60))
        ImageDraw.Draw(veil).rectangle((30, 45, 70, 55), fill=(0, 0, 0, 255))
        out = ocr_to_md.ocr_ready(veil)
        self.assertEqual((out.getpixel((50, 50)), out.getpixel((5, 5))), ((0, 0, 0), (255, 255, 255)))
        card = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
        draw = ImageDraw.Draw(card)
        draw.rectangle((10, 10, 190, 140), fill=(255, 255, 255, 255))
        draw.text((20, 150), "CAPTION", fill=(0, 0, 0, 255), font_size=30)  # text below the card
        self.assertEqual(ocr_to_md.paper_for(card), (255, 255, 255))
        out = ocr_to_md.ocr_ready(card)
        self.assertEqual(out.getpixel((100, 195)), (255, 255, 255))
        self.assertTrue(any(out.getpixel((x, y)) == (0, 0, 0) for x in range(20, 180) for y in range(150, 190)))

    def test_half_see_through_light_caption_gets_dark_paper(self):
        # No pixel reaches alpha 128: the most opaque ones are the ink.
        from PIL import Image, ImageDraw
        caption = Image.new("RGBA", (60, 30), (0, 0, 0, 0))
        ImageDraw.Draw(caption).rectangle((20, 10, 40, 20), fill=(255, 255, 255, 100))
        self.assertEqual(ocr_to_md.paper_for(caption), (0, 0, 0))
        out = ocr_to_md.ocr_ready(caption)
        self.assertEqual(out.getpixel((2, 2)), (0, 0, 0))
        self.assertGreater(out.getpixel((30, 15))[0], 90)
        dark = Image.new("RGBA", (60, 30), (0, 0, 0, 0))
        ImageDraw.Draw(dark).rectangle((20, 10, 40, 20), fill=(10, 10, 10, 100))
        self.assertEqual(ocr_to_md.paper_for(dark), (255, 255, 255))
        veil_only = Image.new("RGBA", (60, 30), (255, 255, 255, 60))
        self.assertEqual(ocr_to_md.paper_for(veil_only), (255, 255, 255))
        self.assertEqual(ocr_to_md.paper_for(Image.new("RGBA", (4, 4), (255, 255, 255, 0))), (255, 255, 255))
        # a faint bright veil under half see-through dark ink must stay white paper
        mixed = Image.new("RGBA", (60, 30), (250, 250, 250, 10))
        ImageDraw.Draw(mixed).rectangle((20, 10, 40, 20), fill=(30, 30, 30, 120))
        self.assertEqual(ocr_to_md.paper_for(mixed), (255, 255, 255))
        # one stray light pixel a step more opaque than dark text must not blacken the paper
        stray = Image.new("RGBA", (60, 30), (0, 0, 0, 0))
        ImageDraw.Draw(stray).rectangle((20, 10, 40, 20), fill=(0, 0, 0, 100))
        stray.putpixel((0, 0), (255, 255, 255, 101))
        self.assertEqual(ocr_to_md.paper_for(stray), (255, 255, 255))
        self.assertLess(ocr_to_md.ocr_ready(stray).getpixel((30, 15))[0], 200)
        self.assertEqual(ocr_to_md.ocr_ready(stray).getpixel((30, 2)), (255, 255, 255))

    def test_a_few_more_opaque_dots_do_not_choose_the_paper(self):
        # Dark text just under alpha 128 with one white dot at 128: the dot used
        # to be the only "solid" pixel, the paper went black and the text vanished.
        from PIL import Image, ImageDraw
        page = Image.new("RGBA", (60, 30), (0, 0, 0, 0))
        ImageDraw.Draw(page).rectangle((20, 10, 40, 20), fill=(0, 0, 0, 127))
        page.putpixel((0, 0), (255, 255, 255, 128))
        self.assertEqual(ocr_to_md.paper_for(page), (255, 255, 255))
        out = ocr_to_md.ocr_ready(page)
        self.assertEqual(out.getpixel((30, 2)), (255, 255, 255))
        self.assertLess(out.getpixel((30, 15))[0], 140)  # the text is still darker than its paper
        # the same with several fully opaque specks scattered on a larger page
        big = Image.new("RGBA", (200, 100), (0, 0, 0, 0))
        ImageDraw.Draw(big).rectangle((50, 30, 149, 69), fill=(20, 20, 20, 127))
        for spot in ((3, 3), (190, 5), (10, 90), (180, 95), (100, 2)):
            big.putpixel(spot, (255, 255, 255, 255))
        self.assertEqual(ocr_to_md.paper_for(big), (255, 255, 255))
        # mirror image: light text under 128 with dark specks keeps black paper
        light = Image.new("RGBA", (200, 100), (0, 0, 0, 0))
        ImageDraw.Draw(light).rectangle((50, 30, 149, 69), fill=(245, 245, 245, 127))
        for spot in ((3, 3), (190, 5), (10, 90)):
            light.putpixel(spot, (0, 0, 0, 255))
        self.assertEqual(ocr_to_md.paper_for(light), (0, 0, 0))
        # a solid white caption with a faint dark shadow is still light ink
        sticker = Image.new("RGBA", (200, 100), (0, 0, 0, 0))
        draw = ImageDraw.Draw(sticker)
        draw.rectangle((54, 34, 153, 73), fill=(0, 0, 0, 70))
        draw.rectangle((50, 30, 149, 69), fill=(255, 255, 255, 255))
        self.assertEqual(ocr_to_md.paper_for(sticker), (0, 0, 0))

    def test_a_small_solid_caption_is_ink_not_stray_dots(self):
        # One white digit (about 60 pixels) on a faint dark panel: setting it aside as
        # "a few more opaque pixels" left the panel as the ink, the paper went white
        # and RapidOCR read nothing.
        from PIL import Image, ImageDraw
        for opacity, word, size in ((50, "7", 20), (100, "1", 24), (60, "17", 14)):
            chip = Image.new("RGBA", (300, 120), (0, 0, 0, 0))
            draw = ImageDraw.Draw(chip)
            draw.rectangle((10, 10, 290, 110), fill=(0, 0, 0, opacity))
            draw.text((140, 50), word, fill=(255, 255, 255, 255), font_size=size)
            solid = sum(chip.getchannel("A").histogram()[128:])
            self.assertLessEqual(solid, 64, (word, solid))  # few enough to have been skipped
            self.assertEqual(ocr_to_md.paper_for(chip), (0, 0, 0), (opacity, word))
            out = ocr_to_md.ocr_ready(chip).convert("L")
            self.assertEqual(out.getpixel((20, 20)), 0)        # the panel stays dark
            self.assertEqual(out.getextrema(), (0, 255))       # and the digit stays white on it
        # scattered single pixels and 2 x 2 dots are still set aside
        dotted = Image.new("RGBA", (200, 100), (0, 0, 0, 0))
        draw = ImageDraw.Draw(dotted)
        draw.rectangle((50, 30, 149, 69), fill=(20, 20, 20, 127))
        for x, y in ((0, 0), (199, 0), (0, 99), (198, 98), (100, 5)):
            draw.rectangle((x, y, min(199, x + 1), min(99, y + 1)), fill=(255, 255, 255, 255))
        self.assertEqual(ocr_to_md.paper_for(dotted), (255, 255, 255))

    def test_light_and_dark_ink_of_different_opacity_share_grey_paper(self):
        # A solid white caption and a see-through dark note: black paper hid the note,
        # white paper would hide the caption. RapidOCR reads both on grey (2026-12-13).
        from PIL import Image, ImageDraw

        def sheet(size=(600, 200)):
            picture = Image.new("RGBA", size, (0, 0, 0, 0))
            return picture, ImageDraw.Draw(picture)
        both, draw = sheet()
        draw.text((20, 30), "WHITE CAPTION 13", fill=(255, 255, 255, 255), font_size=40)
        draw.text((20, 110), "dark note 2468", fill=(0, 0, 0, 100), font_size=40)
        self.assertEqual(ocr_to_md.paper_for(both), (170, 170, 170))
        out = ocr_to_md.ocr_ready(both).convert("L")
        self.assertEqual(out.getpixel((5, 5)), 170)
        self.assertEqual(out.crop((0, 0, 600, 100)).getextrema()[1], 255)   # caption lighter than the paper
        self.assertLess(out.crop((0, 100, 600, 200)).getextrema()[0], 110)  # note darker than the paper
        mirror, draw = sheet()
        draw.text((20, 30), "BLACK CAPTION 13", fill=(0, 0, 0, 255), font_size=40)
        draw.text((20, 110), "light note 2468", fill=(255, 255, 255, 100), font_size=40)
        self.assertEqual(ocr_to_md.paper_for(mirror), (85, 85, 85))
        logo, draw = sheet((600, 160))  # a light shape clearly more opaque than the dark text
        draw.ellipse((20, 40, 100, 120), fill=(255, 255, 255, 255))
        draw.text((120, 50), "INVOICE 2468", fill=(0, 0, 0, 100), font_size=40)
        self.assertEqual(ocr_to_md.paper_for(logo), (170, 170, 170))
        # ...but a shadow, a backdrop or a filled shape of the other tone keeps plain paper
        shadowed, draw = sheet((500, 120))
        draw.text((23, 33), "INVOICE 2468", fill=(0, 0, 0, 127), font_size=40)
        draw.text((20, 30), "INVOICE 2468", fill=(255, 255, 255, 255), font_size=40)
        self.assertEqual(ocr_to_md.paper_for(shadowed), (0, 0, 0))
        on_panel, draw = sheet((500, 120))
        draw.rectangle((5, 5, 495, 115), fill=(0, 0, 0, 100))
        draw.text((20, 30), "INVOICE 2468", fill=(255, 255, 255, 255), font_size=40)
        self.assertEqual(ocr_to_md.paper_for(on_panel), (0, 0, 0))
        beside_fill, draw = sheet((600, 300))
        draw.rectangle((350, 150, 580, 280), fill=(255, 240, 150, 100))
        draw.text((20, 30), "INVOICE 2468", fill=(0, 0, 0, 255), font_size=40)
        self.assertEqual(ocr_to_md.paper_for(beside_fill), (255, 255, 255))
        faint_note, draw = sheet()  # too faint to be read on any paper: not worth grey
        draw.text((20, 30), "WHITE CAPTION 13", fill=(255, 255, 255, 255), font_size=40)
        draw.text((20, 110), "dark note 2468", fill=(0, 0, 0, 40), font_size=40)
        self.assertEqual(ocr_to_md.paper_for(faint_note), (0, 0, 0))

    def test_large_picture_gets_one_note_instead_of_pillow_warning(self):
        # Past Pillow's warning size but under its refusal size: read it, say so once.
        import contextlib
        import io
        import warnings
        from PIL import Image
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "wide.png"
            inked((40, 30)).save(path)  # 1200 pixels against a limit patched to 1000
            said = io.StringIO()
            with patch.object(Image, "MAX_IMAGE_PIXELS", 1000), warnings.catch_warnings(record=True) as seen, \
                    contextlib.redirect_stdout(said):
                warnings.simplefilter("always")
                doc, notes = ocr_to_md.open_source(path)
                pages = len(doc)
                doc.close()
            self.assertEqual(pages, 1)
            self.assertEqual([w for w in seen if issubclass(w.category, Image.DecompressionBombWarning)], [])
            self.assertEqual(len(notes), 1)
            self.assertIn("40×30", notes[0])
            self.assertIn("照樣讀取", notes[0])
            self.assertIn("wide.png", said.getvalue())
            doc, notes = ocr_to_md.open_source(path)  # normal limit: nothing to say
            doc.close()
            self.assertEqual(notes, [])
            with patch.object(Image, "MAX_IMAGE_PIXELS", 500):  # 1200 > 2 x 500: refused, in our words
                with self.assertRaises(ValueError) as caught:
                    ocr_to_md.open_source(path)
            self.assertIn("上限", str(caught.exception))

    def test_vision_route_says_the_same_about_a_large_picture(self):
        import warnings
        from PIL import Image
        import vlm_prep
        with TemporaryDirectory() as tmp:
            folder = Path(tmp) / "in"
            folder.mkdir()
            Image.new("CMYK", (40, 30), (0, 0, 0, 255)).save(folder / "a_big.tif")  # converted to PNG
            inked((40, 30)).save(folder / "b_big.png")                               # copied as is
            assets = Path(tmp) / "assets"
            assets.mkdir()
            lines = []
            with patch.object(Image, "MAX_IMAGE_PIXELS", 1000), patch.object(vlm_prep, "log", lines.append), \
                    warnings.catch_warnings(record=True) as seen:
                warnings.simplefilter("always")
                items = vlm_prep.collect_images(str(folder), "in", str(assets))
            self.assertEqual([w for w in seen if issubclass(w.category, Image.DecompressionBombWarning)], [])
            self.assertEqual([i["size"] for i in items], ["40x30", "40x30"])
            remarks = [line for line in lines if "提醒門檻" in line]
            self.assertEqual(len(remarks), 2)
            self.assertIn("a_big.tif", remarks[0])
            with patch.object(Image, "MAX_IMAGE_PIXELS", 500), patch.object(vlm_prep, "log", lines.append):
                vlm_prep.collect_images(str(folder / "b_big.png"), "one", str(assets))
            self.assertTrue(any("安全上限" in line and "b_big.png" in line for line in lines), lines)
            # a multi-page TIFF whose first page is small: the large later page is still mentioned
            Image.new("RGB", (20, 20), "white").save(Path(tmp) / "pages.tif", save_all=True,
                                                     append_images=[inked((40, 30))])
            lines.clear()
            with patch.object(Image, "MAX_IMAGE_PIXELS", 1000), patch.object(vlm_prep, "log", lines.append), \
                    warnings.catch_warnings(record=True) as seen:
                warnings.simplefilter("always")
                items = vlm_prep.collect_images(str(Path(tmp) / "pages.tif"), "pages", str(assets))
            self.assertEqual([i["size"] for i in items], ["20x20", "40x30"])
            self.assertEqual(seen, [])
            remarks = [line for line in lines if "提醒門檻" in line]
            self.assertEqual(len(remarks), 1, lines)
            self.assertIn("第 2 頁有 40×30", remarks[0])
            lines.clear()  # past the refusal size the page is reported as lost, not as "read anyway"
            with patch.object(Image, "MAX_IMAGE_PIXELS", 500), patch.object(vlm_prep, "log", lines.append):
                items = vlm_prep.collect_images(str(Path(tmp) / "pages.tif"), "pages2", str(assets))
            self.assertEqual([line for line in lines if "照樣處理" in line], [])
            self.assertIn("第 2 頁", items[0]["note"])

    def test_unreadable_picture_is_named_in_the_error(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "broken.png"
            path.write_bytes(b"not an image")
            with self.assertRaises(ValueError) as caught:
                ocr_to_md.open_source(path)
        self.assertIn("broken.png", str(caught.exception))

    def test_cut_off_picture_is_named_in_the_error(self):
        # A half-downloaded file opens fine; only decoding its pixels fails.
        import io
        from PIL import Image
        for kind, name in (("PNG", "half.png"), ("JPEG", "half.jpg"), ("TIFF", "half.tif"), ("BMP", "half.bmp")):
            packed = io.BytesIO()
            Image.effect_noise((200, 100), 40).convert("RGB").save(packed, format=kind)
            with TemporaryDirectory() as tmp:
                path = Path(tmp) / name
                path.write_bytes(packed.getvalue()[:len(packed.getvalue()) // 2])
                with self.assertRaises(ValueError) as caught:
                    ocr_to_md.open_source(path)
            self.assertIn(name, str(caught.exception))
            self.assertIn("不完整", str(caught.exception))

    def test_oversized_picture_is_not_called_broken(self):
        import struct
        import zlib

        def chunk(tag, body):
            return struct.pack(">I", len(body)) + tag + body + struct.pack(">I", zlib.crc32(tag + body))
        header = struct.pack(">IIBBBBB", 30000, 30000, 8, 2, 0, 0, 0)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "huge.png"
            path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
                             + chunk(b"IDAT", zlib.compress(b"\0")) + chunk(b"IEND", b""))
            with self.assertRaises(ValueError) as caught:
                ocr_to_md.open_source(path)
        self.assertIn("huge.png", str(caught.exception))
        self.assertIn("上限", str(caught.exception))
        self.assertNotIn("損壞", str(caught.exception))

    def test_hot_pixel_does_not_darken_the_page(self):
        import struct
        values = [3000 if x < 50 else 20000 for y in range(10) for x in range(100)]
        values[0] = 65535
        from PIL import Image
        out = ocr_to_md.ocr_ready(Image.frombytes("I;16", (100, 10), struct.pack(f"<{len(values)}H", *values)))
        self.assertEqual(out.getpixel((10, 5)), 0)
        self.assertGreaterEqual(out.getpixel((80, 5)), 250)  # was 69 when the hot pixel set the top
        size = 600
        page = [60000] * (size * size)
        for i in range(40):  # one short stroke: 0.01% of the page
            page[300 * size + 100 + i] = 3000
        out = ocr_to_md.ocr_ready(Image.frombytes("I;16", (size, size), struct.pack(f"<{len(page)}H", *page)))
        self.assertEqual((out.getpixel((120, 300)), out.getpixel((5, 5))), (0, 255))

    def test_premultiplied_modes_convert(self):
        from PIL import Image
        grey = Image.new("La", (2, 1))
        grey.putpixel((0, 0), (0, 255))
        out = ocr_to_md.ocr_ready(grey)
        self.assertEqual((out.mode, out.getpixel((0, 0)), out.getpixel((1, 0))), ("RGB", (0, 0, 0), (255, 255, 255)))
        colour = Image.new("RGBa", (2, 1))
        colour.putpixel((0, 0), (0, 0, 200, 255))
        out = ocr_to_md.ocr_ready(colour)
        self.assertEqual((out.getpixel((0, 0)), out.getpixel((1, 0))), ((0, 0, 200), (255, 255, 255)))

    def test_float_image_with_infinity_is_not_black(self):
        from PIL import Image
        img = Image.new("F", (4, 1))
        img.putdata([0.0, 0.5, float("inf"), float("nan")])
        self.assertEqual(row(ocr_to_md.ocr_ready(img)), [0, 255, 255, 0])
        img.putdata([float("inf")] * 4)
        self.assertEqual(row(ocr_to_md.ocr_ready(img)), [255] * 4)


class ImageAndTextLayerRoutes(unittest.TestCase):
    """Pictures go through the same local pipeline; the text layer can be set aside on request."""

    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    @staticmethod
    def ledger(manifest_path):
        """The run's manifest as a dict."""
        return json.loads(Path(manifest_path).read_bytes())

    def convert(self, source, engine, **kw):
        with patch.object(ocr_to_md, "version", return_value="test-engine"):
            return ocr_to_md.convert(source, self.root, engine=engine, max_side=800, **kw)

    def test_png_is_read_locally_as_one_page(self):
        shot = self.root / "shot.png"
        inked((400, 200)).save(shot)
        md, manifest, ok = self.convert(shot, FakeEngine())
        self.assertTrue(ok)
        data = self.ledger(manifest)
        self.assertEqual(data["source_kind"], "image")
        self.assertEqual([r["method"] for r in data["page_results"]], ["ocr"])
        self.assertIn("掃描測試文字", md.read_text(encoding="utf-8"))

    def test_multipage_tiff_gives_pages_and_gif_reads_first_frame_only(self):
        pages = [inked((300, 200), n) for n in range(3)]
        pages[0].save(self.root / "fax.tif", save_all=True, append_images=pages[1:])
        _, manifest, ok = self.convert(self.root / "fax.tif", FakeEngine())
        self.assertTrue(ok)
        self.assertEqual(self.ledger(manifest)["converted"], [1, 2, 3])
        _, manifest, ok = self.convert(self.root / "fax.tif", FakeEngine(), pages="2")
        self.assertEqual(self.ledger(manifest)["converted"], [2])
        frames = [inked((120, 80), n).convert("P") for n in range(2)]
        frames[0].save(self.root / "spin.gif", save_all=True, append_images=frames[1:])
        _, manifest, ok = self.convert(self.root / "spin.gif", FakeEngine())
        data = self.ledger(manifest)
        self.assertEqual(data["pages"], 1)
        self.assertIn("只辨識第一格", data["source_notes"][0])

    def text_pdf(self):
        pdf = self.root / "layer.pdf"
        with fitz.open() as doc:
            doc.new_page().insert_text((72, 100), "Old layer says 1958 apples.", fontsize=18)
            doc.save(pdf)
        return pdf

    def test_text_layer_is_trusted_by_default(self):
        _, manifest, _ = self.convert(self.text_pdf(), NoCallEngine())
        self.assertEqual(self.ledger(manifest)["page_results"][0]["method"], "text")

    def test_ignore_text_layer_rereads_and_keeps_the_old_layer_for_comparison(self):
        md, manifest, ok = self.convert(self.text_pdf(), FakeEngine(), ignore_text_layer=True)
        self.assertTrue(ok)
        record = self.ledger(manifest)["page_results"][0]
        self.assertEqual(record["method"], "ocr")
        self.assertEqual(record["status"], "請檢查")
        self.assertTrue(record["signals"]["forced_ocr"])
        self.assertFalse(record["signals"]["matches_text_layer"])
        self.assertIn("1958 apples", record["replaced_text_layer"])
        body = md.read_text(encoding="utf-8")
        self.assertIn("掃描測試文字", body)
        self.assertNotIn("1958 apples", body)
        report = (md.parent / "報告.txt").read_text(encoding="utf-8")
        self.assertIn("和原文字層不同", report)


class RouterLocalOcr(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        from PIL import Image
        self.png = self.root / "shot.png"
        Image.new("RGB", (60, 40), "white").save(self.png)
        self.pdf = self.root / "scan.pdf"
        fixture(self.pdf)

    def routed(self, *argv):
        with patch.object(sys, "argv", ["doc-to-md", *argv, "--bundled-only"]), \
                patch.object(ocr_to_md, "engine_available", return_value=(True, "")), \
                patch.object(doc_md_router, "run", return_value=0) as run:
            code = doc_md_router.main()
        return code, [call.args[0] for call in run.call_args_list]

    def test_image_with_force_goes_to_local_ocr_not_vision(self):
        code, calls = self.routed(str(self.png), "--ocr", "force")
        self.assertEqual(code, 0)
        self.assertEqual(len(calls), 1)
        self.assertTrue(calls[0][1].endswith("ocr_to_md.py"))
        self.assertFalse(any("vlm_prep.py" in str(x) for x in calls[0]))
        code, calls = self.routed(str(self.png))
        self.assertTrue(any("vlm_prep.py" in str(x) for x in calls[0]))

    def test_always_asks_ocr_to_ignore_the_text_layer(self):
        code, calls = self.routed(str(self.pdf), "--ocr", "always")
        self.assertEqual(code, 0)
        self.assertIn("--ignore-text-layer", calls[0])
        code, calls = self.routed(str(self.pdf), "--ocr", "force")
        self.assertNotIn("--ignore-text-layer", calls[0])

    def test_text_documents_reject_local_ocr_and_missing_engine_is_an_error(self):
        note = self.root / "note.txt"
        note.write_text("x", encoding="utf-8")
        result = subprocess.run([sys.executable, str(SCRIPTS / "doc_md_router.py"), str(note), "--ocr", "force"],
                                capture_output=True)
        self.assertEqual(result.returncode, 2)
        with patch.object(sys, "argv", ["doc-to-md", str(self.png), "--ocr", "force", "--bundled-only"]), \
                patch.object(ocr_to_md, "engine_available", return_value=(False, "simulated")), \
                patch.object(doc_md_router, "ocr_python", return_value=None), \
                patch.object(doc_md_router, "run", return_value=0) as run:
            self.assertEqual(doc_md_router.main(), 2)
            run.assert_not_called()

    def test_folder_batch_sends_pictures_to_local_ocr_only_with_force(self):
        folder = self.root / "batch"
        (folder / "sub").mkdir(parents=True)
        (folder / "a.pdf").write_bytes(self.pdf.read_bytes())
        (folder / "sub" / "b.png").write_bytes(self.png.read_bytes())
        code, calls = self.routed(str(folder), "--ocr", "force")
        self.assertEqual(code, 0)
        pictures = [c for c in calls if c[2].endswith("b.png")]
        self.assertEqual(len(pictures), 1)
        self.assertEqual(pictures[0][pictures[0].index("--ocr") + 1], "force")
        code, calls = self.routed(str(folder))
        self.assertFalse([c for c in calls if c[2].endswith("b.png")])

    def test_web_address_is_refused_by_name_instead_of_a_folded_local_path(self):
        import io
        from contextlib import redirect_stderr
        url = "https://example.org/scan.png"
        err = io.StringIO()
        with redirect_stderr(err):
            code, calls = self.routed(url, "--ocr", "force")
        self.assertEqual(code, 2)
        self.assertEqual(calls, [])
        self.assertIn(url, err.getvalue())  # Path() would have printed https:/example.org/...
        self.assertIn("網址", err.getvalue())
        err = io.StringIO()
        with patch.object(sys, "argv", ["ocr_to_md.py", url]), redirect_stderr(err), \
                self.assertRaises(SystemExit) as stop:
            ocr_to_md.main()
        self.assertEqual(stop.exception.code, 2)
        self.assertIn(url, err.getvalue())
        # A real local file is still converted, whatever its name looks like.
        code, calls = self.routed(str(self.png), "--ocr", "force")
        self.assertEqual((code, len(calls)), (0, 1))

    def test_signed_link_key_and_login_are_not_printed(self):
        import io
        from contextlib import redirect_stderr
        url = "https://reader:hunter2@storage.example.com:8443/bucket/scan.pdf?X-Amz-Signature=s3cr3tKEY#page=2"  # secret-scan: allow (made-up example.com login, checks it is never printed)
        err = io.StringIO()
        with redirect_stderr(err):
            code, calls = self.routed(url, "--ocr", "force")
        self.assertEqual((code, calls), (2, []))
        self.assertIn("https://…@storage.example.com:8443/bucket/scan.pdf", err.getvalue())
        for secret in ("s3cr3tKEY", "X-Amz-Signature", "hunter2", "reader", "page=2"):
            self.assertNotIn(secret, err.getvalue())
        err = io.StringIO()
        with patch.object(sys, "argv", ["ocr_to_md.py", url]), redirect_stderr(err), \
                self.assertRaises(SystemExit):
            ocr_to_md.main()
        self.assertIn("storage.example.com", err.getvalue())
        self.assertNotIn("s3cr3tKEY", err.getvalue())
        self.assertNotIn("hunter2", err.getvalue())

    def test_odd_addresses_stop_with_exit_2_and_print_no_login(self):
        import io
        from contextlib import redirect_stderr
        cases = {  # review round 2: each used to raise, leak a login or drop the IPv6 brackets
            "http://[::1/scan.pdf?token=abc": ("http://（無法解析的網址）", ["token", "abc"]),
            "https://reader:pa/ss@host.example/dir/scan.pdf": ("https://…@host.example/dir/scan.pdf", ["reader", "pa/"]),
            "http://[::1]:8080/a.pdf": ("http://[::1]:8080/a.pdf", []),
            "file://fileserver/share/scan.pdf": ("其他電腦上的檔案", []),
        }
        for url, (shown, hidden) in cases.items():
            with self.subTest(url=url):
                err = io.StringIO()
                with redirect_stderr(err):
                    code, calls = self.routed(url, "--ocr", "force")
                self.assertEqual((code, calls), (2, []))
                self.assertIn(shown, err.getvalue())
                self.assertNotIn("Traceback", err.getvalue())
                for secret in hidden:
                    self.assertNotIn(secret, err.getvalue())
                err = io.StringIO()
                with patch.object(sys, "argv", ["ocr_to_md.py", url]), redirect_stderr(err), \
                        self.assertRaises(SystemExit) as stop:
                    ocr_to_md.main()
                self.assertEqual(stop.exception.code, 2)
                self.assertIn(shown, err.getvalue())
        # Some Python versions raise from url2pathname for a host; that must not escape either.
        from urllib.error import URLError
        with patch("urllib.request.url2pathname", side_effect=URLError("non-local file")):
            self.assertEqual(doc_md_router.local_input("file:///tmp/x.pdf")[1], "file://（無法解析的網址）")

    def test_file_address_is_read_as_the_local_file(self):
        from urllib.parse import quote
        spaced = self.root / "my shot.png"
        spaced.write_bytes(self.png.read_bytes())
        for given in ("file://" + quote(str(spaced)), "file://localhost" + quote(str(spaced))):
            with self.subTest(given=given):
                code, calls = self.routed(given, "--ocr", "force")
                self.assertEqual((code, len(calls)), (0, 1))
                self.assertEqual(Path(calls[0][2]), spaced.resolve())
        with patch.object(sys, "argv", ["ocr_to_md.py", "file://" + quote(str(spaced))]), \
                patch.object(ocr_to_md, "convert", return_value=(spaced, spaced, True)) as convert:
            self.assertEqual(ocr_to_md.main(), 0)
        self.assertEqual(convert.call_args.args[0], spaced.resolve())


class ReviewLoadAdvice(unittest.TestCase):
    @staticmethod
    def page(status: str, method: str = "ocr", lines: int = 3, **signals) -> dict:
        return {"status": status, "method": method, "signals": signals,
                "raw_lines": [{"text": "x"}] * lines}

    def test_low_share_gives_no_advice(self) -> None:
        records = [self.page("未見疑點")] * 8 + [self.page("需看圖", unclear_ratio=0.6)] * 2
        self.assertEqual(ocr_to_md.review_load_advice(records), "")

    def test_unclear_scan_suggests_rescanning(self) -> None:
        records = [self.page("未見疑點")] * 4 + [self.page("需看圖", unclear_ratio=0.6)] * 6
        self.assertIn("重掃", ocr_to_md.review_load_advice(records))

    def test_tables_and_columns_are_not_blamed_on_the_scan(self) -> None:
        records = ([self.page("未見疑點")] * 4 + [self.page("需看圖", grid_hint=True)] * 4
                   + [self.page("需看圖", "text")] * 2)
        advice = ocr_to_md.review_load_advice(records)
        self.assertIn("不是掃描品質問題", advice)
        self.assertNotIn("重掃", advice)

    def test_poor_scan_with_columns_still_suggests_rescanning(self) -> None:
        # A faint exam paper always has columns; the hint must not hide that hardly a line reads cleanly.
        records = [self.page("需看圖", unclear_ratio=0.8, columns_hint=True, grid_hint=True)] * 5
        self.assertIn("300 DPI 重掃", ocr_to_md.review_load_advice(records))
        records = [self.page("需看圖", unclear_ratio=0.56, columns_hint=True)] * 5
        self.assertIn("不是掃描品質問題", ocr_to_md.review_load_advice(records))

    def test_unread_text_on_clear_pages_is_not_blamed_on_the_scan(self) -> None:
        records = [self.page("未見疑點")] * 4 + [self.page("需看圖", unclear_ratio=0.0, unread_regions=2)] * 6
        advice = ocr_to_md.review_load_advice(records)
        self.assertIn("讀不出字", advice)
        self.assertIn("重掃沒有幫助", advice)

    def test_unread_text_on_blurred_pages_still_suggests_rescanning(self) -> None:
        records = [self.page("未見疑點")] * 4 + [self.page("需看圖", unclear_ratio=0.6, unread_regions=2)] * 6
        advice = ocr_to_md.review_load_advice(records)
        self.assertIn("300 DPI 重掃", advice)
        self.assertNotIn("重掃沒有幫助", advice)
        # Nothing else read on the page: no evidence that the language is the cause.
        records = [self.page("未見疑點")] * 4 + [self.page("需看圖", lines=0, unread_regions=3)] * 6
        self.assertNotIn("重掃沒有幫助", ocr_to_md.review_load_advice(records))

    def test_gap_lines_point_to_the_language_not_to_blur(self) -> None:
        # Review case t_gap_advice.py: every line "TOTAL  n,000 WON", two of them also below 0.97.
        records = [self.page("需看圖", flagged_ratio=1.0, unclear_ratio=0.0, gap_lines=8, unread_regions=1)] * 2
        advice = ocr_to_md.review_load_advice(records)
        self.assertIn("重掃沒有幫助", advice)
        self.assertNotIn("300 DPI", advice)
        lines = [{"text": f"TOTAL  {i},000 WON", "score": 0.95 if i in (4, 6) else 0.99,
                  "box": [[10, 50 * i], [400, 50 * i], [400, 50 * i + 30], [10, 50 * i + 30]]} for i in range(1, 9)]
        status, _, signals = ocr_to_md.suspicious(lines, None, 1000, 500)
        self.assertEqual((status, signals["unclear_ratio"], signals["gap_lines"]), ("請檢查", 0.0, 8))
        # A garbled gap line (review case t_real.py: "T 0 " at 0.574) still counts as unclear.
        status, _, signals = ocr_to_md.suspicious([dict(lines[0], text="T 0 ", score=0.574)], None, 1000, 500)
        self.assertEqual((status, signals["unclear_ratio"]), ("需看圖", 1.0))

    def test_a_line_flagged_for_more_than_lost_words_counts_as_unclear(self) -> None:
        # Review 2026-12-27: "是京 Second line BRAVO 2002" also had low-confidence and
        # scale-disagreement, but the lost ink took it out of the ratio and the page went down to 請檢查.
        lines = [{"score": 0.95}] * 2
        both = [{"line": 1, "reasons": ["low-confidence", "ink-not-read", "scale-disagreement"]}]
        self.assertEqual(ocr_to_md.share_signals(both, lines)["unclear_ratio"], 0.5)
        only = [{"line": 1, "reasons": ["ink-not-read"]}]
        self.assertEqual(ocr_to_md.share_signals(only, lines)["unclear_ratio"], 0.0)
        only = [{"line": 1, "reasons": ["low-confidence", "gap-in-line", "ink-not-read"]}]
        self.assertEqual(ocr_to_md.share_signals(only, lines)["unclear_ratio"], 0.0)

    def test_a_note_mark_on_table_pages_is_not_put_down_to_language(self) -> None:
        # Review 2026-12-27: a price list with one "※" line at the foot of each page.
        for hint in ("grid_hint", "columns_hint"):
            with self.subTest(hint):
                records = [self.page("需看圖", unclear_ratio=0.0, gap_lines=1, **{hint: True})] * 3
                self.assertIn("多半是表格", ocr_to_md.review_load_advice(records))


class HoleEngine(RecordingEngine):
    """Reads one line, and reports one more detected line it could not read."""

    def unread_regions(self, image, lines):
        w, h = image.size
        return [[[w * .1, h * .5], [w * .6, h * .5], [w * .6, h * .5 + 20], [w * .1, h * .5 + 20]]]


class UnreadRegions(unittest.TestCase):
    """RapidOCR drops a detected line it returns no words for; the page must say so."""

    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def convert(self, pdf, engine, **kw):
        with patch.object(ocr_to_md, "version", return_value="test-engine"):
            return ocr_to_md.convert(pdf, self.root, engine=engine, max_side=800, two_pass=False, **kw)

    @staticmethod
    def line(text, x0, y0, x1, y1):
        return {"text": text, "score": 1.0, "box": [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]}

    def scan_pdf(self, name):
        pdf = self.root / f"{name}.pdf"
        with fitz.open() as doc:
            doc.new_page().insert_image(fitz.Rect(0, 0, 595, 842), stream=scan_raster(["第一行", "第二行"]))
            doc.save(pdf)
        return pdf

    def test_only_detected_boxes_without_a_line_are_unread(self):
        lines = [self.line("first", 10, 10, 200, 40), self.line("third", 10, 110, 200, 140)]
        dropped = [[12, 60], [190, 60], [190, 90], [12, 90]]
        speck = [[300, 300], [305, 300], [305, 304], [300, 304]]
        found = [lines[0]["box"], dropped, lines[1]["box"], speck]
        self.assertEqual(ocr_to_md.unread_boxes(found, lines), [dropped])
        self.assertEqual(ocr_to_md.unread_boxes([], lines), [])
        self.assertEqual(ocr_to_md.unread_boxes([dropped], []), [dropped])

    def test_skewed_neighbours_do_not_hide_an_unread_line(self):
        # Boxes the detector drew on a three-line page turned 12 degrees (review case skew2.py):
        # the middle line's centre (436, 343) lies inside the upright rectangles of both neighbours.
        first = self.line("FIRST LINE", 0, 0, 1, 1)
        first["box"] = [[70, 332], [770, 184], [779, 223], [78, 371]]
        third = self.line("THIRD LINE", 0, 0, 1, 1)
        third["box"] = [[99, 467], [810, 317], [819, 359], [108, 510]]
        middle = [[82, 395], [780, 246], [790, 291], [92, 440]]
        found = [first["box"], middle, third["box"]]
        self.assertEqual(ocr_to_md.unread_boxes(found, [first, third]), [middle])
        nudged = [[x + 1.5, y - 1] for x, y in third["box"]]  # rounding still counts as the same line
        self.assertEqual(ocr_to_md.unread_boxes([nudged], [third]), [])

    def inline_picture_pdf(self, name):
        """A text page whose picture is an inline image (BI ... EI), so get_images() lists nothing."""
        import io
        from PIL import Image
        pdf = self.root / f"{name}.pdf"
        pic = Image.open(io.BytesIO(scan_raster(["樣本數 280 人"], (600, 300)))).convert("L").resize((600, 300))
        with fitz.open() as doc:
            page = doc.new_page()
            page.insert_textbox(fitz.Rect(72, 60, 520, 200), PARAGRAPH, fontname="china-t", fontsize=14)
            stream = (b"q 448 0 0 220 72 362 cm BI /W 600 /H 300 /BPC 8 /CS /G /F /AHx ID\n"
                      + pic.tobytes().hex().encode() + b">\nEI Q\n")
            extra = doc.get_new_xref()
            doc.update_object(extra, "<<>>")
            doc.update_stream(extra, stream)
            parts = " ".join(f"{c} 0 R" for c in page.get_contents())
            doc.xref_set_key(page.xref, "Contents", f"[{parts} {extra} 0 R]")
            doc.save(pdf)
        with fitz.open(pdf) as doc:
            self.assertEqual(doc[0].get_images(), [])
            self.assertEqual(len(doc[0].get_image_info()), 1)
        return pdf

    def test_inline_picture_page_is_never_locked_as_plain_text(self):
        for engine in (HoleEngine("樣本數 280 人", top=0.2), RecordingEngine("樣本數 280 人", top=0.2)):
            with self.subTest(engine=type(engine).__name__):
                _, manifest, ok = self.convert(self.inline_picture_pdf(type(engine).__name__), engine)
                self.assertTrue(ok)
                record = json.loads(manifest.read_text())["page_results"][0]
                self.assertEqual(record["method"], "mixed")
                self.assertEqual(record["status"], "需看圖")
                self.assertFalse(record["locked"])

    def test_gap_inside_a_line_is_flagged(self):
        page = [self.line(f"ITEM {i} PAID 1,000 WON", 10, 10 + 50 * i, 400, 40 + 50 * i) for i in range(5)]
        page[2]["text"] = "TOTAL  1,000 WON"
        status, flags, _ = ocr_to_md.suspicious(page, None, 1000, 400)
        self.assertEqual(status, "請檢查")
        self.assertEqual([(f["line"], f["reasons"]) for f in flags], [(3, ["gap-in-line"])])
        for text in ("TOTAL 1,000 WON", "合計：1,234 元", "• First bullet (n = 280)"):
            self.assertEqual(ocr_to_md.suspicious([self.line(text, 10, 10, 400, 40)], None, 1000, 400)[0], "未見疑點")
        # A word lost at either end leaves one space there (review case t_e2e_lead.py).
        for text in (" TOTAL 21,000 WON", "TOTAL 21,000 WON ", " TOTAL 1,000 "):
            status, flags, _ = ocr_to_md.suspicious([self.line(text, 10, 10, 400, 40)], None, 1000, 400)
            self.assertEqual((status, flags[0]["reasons"]), ("請檢查", ["gap-in-line"]), text)
        _, manifest, ok = self.convert(self.scan_pdf("gap"), RecordingEngine("TOTAL  1,000 WON"))
        record = json.loads(manifest.read_text())["page_results"][0]
        self.assertNotEqual(record["status"], "未見疑點")
        self.assertFalse(record["locked"])
        self.assertIn("「TOTAL  1,000 WON」有空缺", (manifest.parent / "報告.txt").read_text(encoding="utf-8"))

    def test_gap_note_names_the_line_even_after_native_lines(self):
        # Review case t_linenum.py: a kept native header shifts OCR line numbers in the body.
        class ThreeRows:
            def recognize(self, image):
                w, h = image.size
                rows = (("ITEM ONE PAID 1,000 WON", .3), ("TOTAL  1,000 WON", .4), ("ITEM TWO PAID 2,000 WON", .5))
                return [{"text": t, "score": 1.0, "box": [[w * .1, h * y], [w * .7, h * y],
                                                           [w * .7, h * y + 20], [w * .1, h * y + 20]]}
                        for t, y in rows]
        pdf = self.root / "header.pdf"
        with fitz.open() as src:
            src.new_page().insert_text((72, 400), "scan body", fontsize=20)
            raster = src[0].get_pixmap(matrix=fitz.Matrix(2, 2)).tobytes("png")
        with fitz.open() as doc:
            page = doc.new_page()
            page.insert_image(page.rect, stream=raster)
            page.insert_text((72, 40), "Page 7 Header")
            doc.save(pdf)
        md, manifest, _ = self.convert(pdf, ThreeRows())
        report = (manifest.parent / "報告.txt").read_text(encoding="utf-8")
        self.assertIn("「TOTAL  1,000 WON」有空缺", report)
        self.assertNotIn("第 2 行", report)
        self.assertIn("TOTAL  1,000 WON", md.read_text(encoding="utf-8"))

    def test_blurred_picture_on_a_mixed_page_is_not_put_down_to_language(self):
        # Review case t_mixed_advice.py: chart pictures read at 0.62 plus one unread box each.
        class BlurryChart(HoleEngine):
            def recognize(self, image):
                w, h = image.size
                return [{"text": t, "score": 0.62, "box": [[w * .1, h * y], [w * .6, h * y],
                                                            [w * .6, h * y + 12], [w * .1, h * y + 12]]}
                        for t, y in (("Sa1es 2O26", .2), ("Q3 rn1x", .5))]
        pdf = self.root / "deck.pdf"
        with fitz.open() as doc:
            for _ in range(3):
                page = doc.new_page()
                page.insert_textbox(fitz.Rect(72, 60, 520, 200), "Born-digital page with a chart below. " * 3, fontsize=12)
                page.insert_image(fitz.Rect(72, 260, 520, 480), stream=scan_raster(["chart"], (600, 300)))
            doc.save(pdf)
        _, manifest, _ = self.convert(pdf, BlurryChart())
        signals = json.loads(manifest.read_text())["page_results"][0]["signals"]
        self.assertEqual((signals["flagged_ratio"], signals["unclear_ratio"]), (1.0, 1.0))
        self.assertNotIn("重掃沒有幫助", (manifest.parent / "報告.txt").read_text(encoding="utf-8"))

    @staticmethod
    def drawn(text, size=48, underline=False):
        """(picture, box around the text, centre of every character) for a line drawn with Pillow."""
        from PIL import Image, ImageDraw, ImageFont
        font = ImageFont.load_default(size=size)
        image = Image.new("RGB", (1200, 120), "white")
        draw = ImageDraw.Draw(image)
        draw.text((40, 30), text, fill="black", font=font)
        x0, y0, x1, y1 = draw.textbbox((40, 30), text, font=font)
        centres = [((40 + draw.textlength(text[:i], font=font) + 40 + draw.textlength(text[:i + 1], font=font)) / 2,
                    (y0 + y1) / 2) for i in range(len(text))]
        if underline:
            draw.line((x0, y1 + 3, x1 + 300, y1 + 3), fill="black", width=3)
            x1 += 300
        return image, [[x0 - 6, y0 - 6], [x1 + 6, y0 - 6], [x1 + 6, y1 + 6], [x0 - 6, y1 + 6]], centres

    def test_ink_without_a_character_is_noticed_wherever_it_sits(self):
        image, box, centres = self.drawn("INVOICE WXYZ 5521")
        self.assertFalse(ocr_to_md.ink_not_read(image, box, centres))
        for lost in (range(0, 8), range(8, 13), range(13, 17)):  # start, middle, end
            kept = [c for i, c in enumerate(centres) if i not in lost]
            self.assertTrue(ocr_to_md.ink_not_read(image, box, kept), lost)
        # A long underline is ink too, but no word.
        image, box, centres = self.drawn("NAME", underline=True)
        self.assertFalse(ocr_to_md.ink_not_read(image, box, centres))

    def test_a_frame_or_rules_around_a_line_are_not_unread_ink(self):
        # Review 2026-12-27: 49 of 158 framed and 31 of 162 ruled lines were flagged although read in full.
        from PIL import ImageDraw
        for style in ("frame", "rules"):
            for gap in (1, 3, 6):
                image, box, centres = self.drawn("NAME     PRICE 500")
                (x0, y0), (x1, y1) = box[0], box[2]
                x0, y0, x1, y1 = x0 - 6, y0 + 6 - gap, x1 + 6, y1 - 6 + gap
                draw = ImageDraw.Draw(image)
                if style == "frame":
                    draw.rectangle((x0, y0, x1, y1), outline="black", width=2)
                else:
                    draw.line((x0, y0, x1, y0), fill="black", width=2)
                    draw.line((x0, y1, x1, y1), fill="black", width=2)
                box = [[x0 - 2, y0 - 2], [x1 + 2, y0 - 2], [x1 + 2, y1 + 2], [x0 - 2, y1 + 2]]
                with self.subTest(style=style, gap=gap):
                    self.assertFalse(ocr_to_md.ink_not_read(image, box, centres))
                    self.assertTrue(ocr_to_md.ink_not_read(image, box, centres[:9]))  # PRICE 500 was lost

    def test_a_pale_word_beside_black_ones_is_ink_too(self):
        # 2026-12-27: 19 of 32 lines that lost a light blue, grey or pink word went unnoticed.
        from PIL import ImageDraw, ImageFont
        image, box, centres = self.drawn("NAME          5521")
        font = ImageFont.load_default(size=48)
        x = 40 + ImageDraw.Draw(image).textlength("NAME  ", font=font)
        ImageDraw.Draw(image).text((x, 30), "WXY", fill="#9bbcd8", font=font)
        kept = [c for i, c in enumerate(centres) if i < 4 or i > 13]
        self.assertTrue(ocr_to_md.ink_not_read(image, box, kept))

    def test_a_line_that_cannot_be_looked_at_is_reported_as_unchecked(self):
        from PIL import Image
        image, box, centres = self.drawn("INVOICE")
        blank = Image.new("RGB", image.size, "white")
        self.assertIsNone(ocr_to_md.ink_not_read(blank, box, centres))
        self.assertIsNone(ocr_to_md.ink_not_read(image, [[10, 10], [15, 10], [15, 14], [10, 14]], [(12, 12)]))
        # An upright line of which only one character was read is a line, not a tall letter.
        turned = image.rotate(90, expand=True, fillcolor="white")
        (x0, y0), (x1, y1) = box[0], box[2]
        upright = [[y0, image.width - x1], [y1, image.width - x1], [y1, image.width - x0], [y0, image.width - x0]]
        self.assertGreater(x1 - x0, 3.5 * (y1 - y0))
        first = (centres[0][1], image.width - centres[0][0])
        self.assertTrue(ocr_to_md.ink_not_read(turned, upright, [first]))

    def test_ink_check_follows_upright_and_tilted_lines(self):
        import math as m
        from PIL import Image
        image, box, centres = self.drawn("INVOICE WXYZ 5521")
        for degrees in (90, -90, 180, 8):
            turned = image.rotate(degrees, expand=True, fillcolor="white", resample=Image.Resampling.BICUBIC)
            c, s = m.cos(m.radians(degrees)), m.sin(m.radians(degrees))

            def moved(p):
                x, y = p[0] - image.width / 2, p[1] - image.height / 2
                return [x * c + y * s + turned.width / 2, -x * s + y * c + turned.height / 2]

            corners = [moved(p) for p in box]
            if abs(degrees) == 90:  # the detector lists corners from the top left one
                start = min(range(4), key=lambda i: sum(corners[i]))
                corners = corners[start:] + corners[:start]
            spots = [moved(p) for p in centres]
            self.assertFalse(ocr_to_md.ink_not_read(turned, corners, spots), degrees)
            self.assertTrue(ocr_to_md.ink_not_read(turned, corners, spots[:7]), degrees)
        # One tall letter alone in a table cell is not an upright line.
        image, box, centres = self.drawn("I", size=80)
        self.assertGreaterEqual(box[2][1] - box[0][1], 1.5 * (box[1][0] - box[0][0]))
        self.assertFalse(ocr_to_md.ink_not_read(image, box, centres))

    def test_character_positions_are_matched_by_text(self):
        import types
        cell = [[0, 0], [10, 0], [10, 20], [0, 20]]
        result = types.SimpleNamespace(txts=("A B", "lost positions", "CD"), word_results=(
            [("A", .9, cell), ("B", .9, cell)], [("C", .9, cell), ("D", .9, cell)]))
        centres = ocr_to_md.char_centres(result)
        self.assertEqual([c and len(c) for c in centres], [2, None, 2])
        self.assertEqual(centres[0][0], (5.0, 10.0))
        self.assertEqual(ocr_to_md.char_centres(types.SimpleNamespace(txts=("A",))), [None])
        # One entry that matches no line does not take the later ones with it.
        result.word_results = ([("A", .9, cell), ("B", .9, cell)], [("?", .9, cell)], [("C", .9, cell), ("D", .9, cell)])
        self.assertEqual([c and len(c) for c in ocr_to_md.char_centres(result)], [2, None, 2])
        # RapidOCR's placeholders, and a character without a box, are "not checked", not a crash.
        for words in ((("", 1.0, None),), [[("A", .9, None)]], [None], [[]]):
            with self.subTest(words=words):
                self.assertEqual(ocr_to_md.char_centres(types.SimpleNamespace(txts=("A",), word_results=words)), [None])

    def test_line_with_unread_ink_is_quoted_and_not_locked(self):
        class InkLeft(RecordingEngine):
            def __init__(self, state):
                super().__init__("Invoice 5521")
                self.state = state

            def recognize(self, image):
                return [dict(line, unread_ink=self.state) for line in super().recognize(image)]

        _, manifest, _ = self.convert(self.scan_pdf("ink"), InkLeft(True))
        record = json.loads(manifest.read_text())["page_results"][0]
        self.assertEqual((record["status"], record["locked"]), ("請檢查", False))
        self.assertEqual(record["flagged_lines"][0]["reasons"], ["ink-not-read"])
        self.assertEqual((record["signals"]["gap_lines"], record["signals"]["unclear_ratio"]), (1, 0.0))
        self.assertIn("「Invoice 5521」有空缺，或行裡還有沒讀出來的筆畫", (manifest.parent / "報告.txt").read_text(encoding="utf-8"))
        # Without character positions the check cannot run, and the report says so.
        _, manifest, _ = self.convert(self.scan_pdf("nopos"), InkLeft(None))
        record = json.loads(manifest.read_text())["page_results"][0]
        self.assertEqual(record["signals"]["ink_unchecked"], 1)
        self.assertIn("沒有檢查行裡有沒有漏字", (manifest.parent / "報告.txt").read_text(encoding="utf-8"))

    def test_real_engine_flags_a_word_that_left_no_gap(self):
        from PIL import Image, ImageDraw, ImageFont
        font = Path("/System/Library/Fonts/AppleSDGothicNeo.ttc")
        available, _ = ocr_to_md.engine_available()
        if not available or not font.is_file() or not any(ocr_to_md.model_dir().glob("*.onnx")):
            self.skipTest("needs rapidocr, its cached models and a Hangul font")
        hangul = ImageFont.truetype(str(font), 52)
        image = Image.new("RGB", (1200, 330), "white")
        draw = ImageDraw.Draw(image)
        # The middle line came back as "5521" at confidence 1.0 (2026-12-27).
        for y, text in ((50, "FIRST LINE ALPHA 1001"), (140, "\ud569\uacc4 5521"), (230, "THIRD LINE CHARLIE 3003")):
            draw.text((60, y), text, fill="black", font=hangul)
        lines = ocr_to_md.Engine().recognize(image)
        self.assertEqual(len(lines), 3, [x["text"] for x in lines])
        self.assertFalse(any("unread_ink" in x for x in (lines[0], lines[2])), lines)
        read = any("\uac00" <= c <= "\ud7a3" for c in lines[1]["text"])
        # Either the model reads Hangul by now, or the ink it skipped is noticed.
        self.assertTrue(read or lines[1].get("unread_ink"), lines[1])

    def test_right_to_left_text_layer_is_never_locked(self):
        def layer(name, html, scan=False):
            pdf = self.root / f"{name}.pdf"
            with fitz.open() as doc:
                page = doc.new_page()
                if scan:
                    page.insert_image(page.rect, stream=scan_raster(["第一行"]))
                page.insert_htmlbox(fitz.Rect(72, 60, 520, 300), html)
                doc.save(pdf)
            _, manifest, _ = self.convert(pdf, RecordingEngine())
            report = (manifest.parent / "報告.txt").read_text(encoding="utf-8")
            return json.loads(manifest.read_text())["page_results"][0], report

        plain = "<p>Born-digital paragraph that is long enough to count as a text layer of its own. 280 people.</p>"
        record, report = layer("latin", plain)
        self.assertEqual((record["status"], record["locked"]), ("文字層", True))
        for name, word in (("arabic", "السلام عليكم 5521"), ("hebrew", "מספר הזמנה 5521")):
            record, report = layer(name, plain + f'<p dir="rtl">{word}</p>')
            self.assertEqual((record["method"], record["status"], record["locked"]), ("text", "需看圖", False), name)
            self.assertIn("由右到左", report)
            self.assertNotIn("插圖頁", report)
        # The same words kept from a scan's visible text layer (a stamp or header).
        record, report = layer("stamp", '<p dir="rtl">السلام</p>', scan=True)
        self.assertEqual((record["method"], record["status"]), ("ocr", "需看圖"))
        self.assertTrue(record["signals"]["rtl_text"])

    def test_run_that_failed_on_every_page_names_the_cause(self):
        with patch.object(ocr_to_md, "interleave", side_effect=RuntimeError("simulated")):
            _, manifest, ok = self.convert(self.scan_pdf("allfail"), HoleEngine())
        self.assertFalse(ok)
        error = json.loads(manifest.read_text())["error"]
        self.assertIn("RuntimeError: simulated", error)
        self.assertNotIn("手寫", error)

    def test_failed_page_keeps_no_unread_hints(self):
        with patch.object(ocr_to_md, "interleave", side_effect=RuntimeError("simulated")):
            _, manifest, ok = self.convert(self.scan_pdf("broken"), HoleEngine())
        self.assertFalse(ok)
        record = json.loads(manifest.read_text())["page_results"][0]
        self.assertEqual(record["status"], "失敗")
        self.assertNotIn("unread_boxes", record)
        self.assertNotIn("unread_regions", record["signals"])

    def test_detector_pass_does_not_leave_recognition_switched_off(self):
        import types
        from PIL import Image

        class Sticky:
            """Keeps call-time switches between calls, as RapidOCR 3.10.1 does."""

            def __init__(self):
                self.switches = {"use_det": True, "use_cls": True, "use_rec": True}
                self.calls = []

            def __call__(self, image, **switches):
                self.switches.update(switches)
                self.calls.append(dict(self.switches))
                box = [[10, 60], [190, 60], [190, 90], [10, 90]]
                if not self.switches["use_rec"]:
                    return types.SimpleNamespace(boxes=[box, [[10, 5], [90, 5], [90, 30], [10, 30]]])
                return types.SimpleNamespace(boxes=[box], txts=("read",), scores=(0.99,))

        engine = ocr_to_md.Engine.__new__(ocr_to_md.Engine)
        engine.engine = Sticky()
        image = Image.new("RGB", (200, 100), "white")
        lines = engine.recognize(image)
        self.assertEqual(len(engine.unread_regions(image, lines)), 1)
        self.assertEqual([x["text"] for x in engine.recognize(image)], ["read"])
        self.assertEqual([c["use_rec"] for c in engine.engine.calls], [True, False, True])

    def test_page_with_an_unread_line_needs_the_picture(self):
        _, manifest, ok = self.convert(self.scan_pdf("plain"), RecordingEngine())
        self.assertEqual(json.loads(manifest.read_text())["page_results"][0]["status"], "未見疑點")
        _, manifest, ok = self.convert(self.scan_pdf("hole"), HoleEngine())
        self.assertTrue(ok)
        record = json.loads(manifest.read_text())["page_results"][0]
        self.assertEqual(record["status"], "需看圖")
        self.assertFalse(record["locked"])
        self.assertEqual(record["signals"]["unread_regions"], 1)
        self.assertEqual(len(record["unread_boxes"]), 1)
        report = (manifest.parent / "報告.txt").read_text(encoding="utf-8")
        self.assertIn("沒有讀出字", report)

    def test_unread_line_inside_a_picture_is_placed_on_the_page(self):
        pdf = self.root / "mixed.pdf"
        with fitz.open() as doc:
            page = doc.new_page()
            page.insert_textbox(fitz.Rect(72, 60, 520, 200), PARAGRAPH, fontname="china-t", fontsize=14)
            page.insert_image(fitz.Rect(72, 260, 520, 480), stream=scan_raster(["樣本數 280 人"], (600, 300)))
            doc.save(pdf)
            scale = 800 / page.rect.height
        _, manifest, ok = self.convert(pdf, HoleEngine("樣本數 280 人", top=0.2))
        self.assertTrue(ok)
        record = json.loads(manifest.read_text())["page_results"][0]
        self.assertEqual(record["method"], "mixed")
        self.assertEqual(record["signals"]["unread_regions"], 1)
        y = record["unread_boxes"][0][0][1]
        self.assertTrue(260 * scale - 2 <= y <= 480 * scale, y)  # page pixels, not the cut-out's

    def test_whole_run_unread_names_the_language_limit(self):
        class OnlyHoles(HoleEngine):
            def recognize(self, image):
                return []

        _, manifest, ok = self.convert(self.scan_pdf("korean"), OnlyHoles())
        self.assertFalse(ok)
        self.assertIn("模型不支援的文字", json.loads(manifest.read_text())["error"])

    def test_real_engine_reports_a_line_it_cannot_read(self):
        from PIL import Image, ImageDraw, ImageFont
        font = Path("/System/Library/Fonts/AppleSDGothicNeo.ttc")
        available, _ = ocr_to_md.engine_available()
        if not available or not font.is_file() or not any(ocr_to_md.model_dir().glob("*.onnx")):
            self.skipTest("needs rapidocr, its cached models and a Hangul font")
        image = Image.new("RGB", (1200, 330), "white")
        draw = ImageDraw.Draw(image)
        latin = ImageFont.load_default(size=44)
        draw.text((60, 50), "FIRST LINE ALPHA 1001", fill="black", font=latin)
        draw.text((60, 140), "안녕하세요 반갑습니다", fill="black", font=ImageFont.truetype(str(font), 44))
        draw.text((60, 230), "THIRD LINE CHARLIE 3003", fill="black", font=latin)
        engine = ocr_to_md.Engine()
        lines = engine.recognize(image)
        unread = engine.unread_regions(image, lines)
        hangul = any("\uac00" <= c <= "\ud7a3" for x in lines for c in x["text"])
        # Either the model reads Hangul by now, or the dropped line is reported.
        self.assertTrue(hangul or unread, [x["text"] for x in lines])
        self.assertTrue(any("1001" in x["text"] for x in lines))
        self.assertTrue(any("3003" in x["text"] for x in engine.recognize(image)))


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_TESTS_TEST_OCR_WORKFLOW_PY_29A37EBDD1

# doc-to-md/scripts/tests/test_proofread_recheck.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/tests/test_proofread_recheck.py")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/scripts/tests/test_proofread_recheck.py" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_TESTS_TEST_PROOFREAD_RECHECK_PY_5C1217A7B8'
#!/usr/bin/env python3
"""Tests for proofread_recheck.py: errata list against a returned version."""

from __future__ import annotations

import importlib.util
import json
import subprocess  # the CLI contract (exit codes, files written) is checked as a separate process
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "proofread_recheck.py"
SPEC = importlib.util.spec_from_file_location("proofread_recheck", SCRIPT)
pr = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pr)


def item(original, suggestion, **extra):
    base = {"id": "1", "where": "", "category": "", "kind": "", "reason": "",
            "original": original, "suggestion": "" if suggestion is None else suggestion,
            "delete": suggestion is None}
    base.update(extra)
    return base


def status(original, suggestion, new, old=None):
    return pr.recheck([item(original, suggestion)], new, old)[0]


class WithOldVersion(unittest.TestCase):
    OLD = "春天的花開得很早。今年雨水的的確偏少，農民很擔心收成。秋天再看。"

    def test_fixed(self):
        new = self.OLD.replace("的的確", "的確")
        self.assertEqual(status("雨水的的確偏少", "雨水的確偏少", new, self.OLD)["status"], pr.FIXED)

    def test_unchanged(self):
        result = status("雨水的的確偏少", "雨水的確偏少", self.OLD, self.OLD)
        self.assertEqual(result["status"], pr.UNCHANGED)
        self.assertIn("的的確", result["now"])

    def test_changed_to_something_else(self):
        new = self.OLD.replace("的的確偏少", "真的不多")
        result = status("雨水的的確偏少", "雨水的確偏少", new, self.OLD)
        self.assertEqual(result["status"], pr.WRONG)
        self.assertIn("雨水真的不多", result["note"])

    def test_original_not_in_old(self):
        result = status("雨水的地確偏少", "雨水的確偏少", self.OLD, self.OLD)
        self.assertEqual(result["status"], pr.NOT_FOUND)

    def test_original_not_in_old_but_suggestion_is(self):
        old = self.OLD.replace("的的確", "的確")
        result = status("雨水的的確偏少", "雨水的確偏少", old, old)
        self.assertEqual(result["status"], pr.NOT_FOUND)
        self.assertIn("已經有改法", result["note"])

    def test_missing_character_where_original_is_inside_suggestion(self):
        old = "研究顯，淺焙比較酸。"
        self.assertEqual(status("研究顯", "研究顯示", "研究顯示，淺焙比較酸。", old)["status"], pr.FIXED)
        self.assertEqual(status("研究顯", "研究顯示", old, old)["status"], pr.UNCHANGED)

    def test_deletion(self):
        old = "本店週三進貨，共進十二公斤。歡迎來店。"
        self.assertEqual(status("共進十二公斤。", None, "本店週三進貨，歡迎來店。", old)["status"], pr.FIXED)
        self.assertEqual(status("共進十二公斤。", None, old, old)["status"], pr.UNCHANGED)
        self.assertEqual(status("共進十二公斤。", None, "本店週三進貨，約十公斤。歡迎來店。", old)["status"],
                         pr.WRONG)

    def test_surrounding_text_rewritten(self):
        old = "甲乙丙丁戊己庚辛壬癸，這裡有個錯自，子丑寅卯辰巳午未申酉。"
        new = "整段都重新寫過了，和原本完全不同。"
        result = status("有個錯自", "有個錯字", new, old)
        self.assertEqual(result["status"], pr.WRONG)
        self.assertIn("人工看", result["note"])

    def test_neighbouring_fix_does_not_hide_this_one(self):
        old = "他門都說這個辦發很好用。"
        new = "他們都說這個辦法很好用。"
        self.assertEqual(status("他門", "他們", new, old)["status"], pr.FIXED)
        self.assertEqual(status("辦發", "辦法", new, old)["status"], pr.FIXED)

    def test_same_sentence_twice_all_fixed(self):
        old = "冰滴咖啡要八小時。冰滴咖啡的粉水比是一比十。"
        new = old.replace("冰滴", "冷萃")
        result = status("冰滴咖啡", "冷萃咖啡", new, old)
        self.assertEqual(result["status"], pr.FIXED)
        self.assertIn("2 處", result["note"])

    def test_same_sentence_twice_partly_fixed(self):
        old = "冰滴咖啡要八小時。冰滴咖啡的粉水比是一比十。"
        new = "冰滴咖啡要八小時。冷萃咖啡的粉水比是一比十。"
        result = status("冰滴咖啡", "冷萃咖啡", new, old)
        self.assertEqual(result["status"], pr.UNCHANGED)
        self.assertIn("有改 1", result["note"])
        self.assertIn("沒改 1", result["note"])

    def test_same_sentence_twice_one_changed_differently(self):
        old = "冰滴咖啡要八小時。冰滴咖啡的粉水比是一比十。"
        new = "冷萃咖啡要八小時。冰釀咖啡的粉水比是一比十。"
        self.assertEqual(status("冰滴咖啡", "冷萃咖啡", new, old)["status"], pr.WRONG)


class Tolerance(unittest.TestCase):
    def test_full_and_half_width_and_spaces(self):
        old = "手沖時水溫建議 92 度，注水分三斷。"
        new = "手沖時水溫建議９２度,注水\n分三段。"
        self.assertEqual(status("注水分三斷", "注水分三段", new, old)["status"], pr.FIXED)
        self.assertEqual(status("水溫建議92度，注水分三斷", "水溫建議92度，注水分三段", new, old)["status"],
                         pr.FIXED)

    def test_width_only_erratum_uses_strict_matching(self):
        old = "水溫建議 92 度,注水分三段。"
        fixed = status("92 度,", "92 度，", "水溫建議 92 度，注水分三段。", old)
        self.assertEqual(fixed["status"], pr.FIXED)
        self.assertIn("嚴格比對", fixed["note"])
        self.assertEqual(status("92 度,", "92 度，", old, old)["status"], pr.UNCHANGED)

    def test_across_page_marker(self):
        old = ("磨豆機請每月清潔一次，\n<!-- doc-md-page: 3 -->\n## 來源第 3 頁\n\n"
               "![來源第 3 頁](assets/p3.jpg)\n否則殘粉會讓風味變濁。")
        new = old.replace("每月", "每週")
        result = status("每月清潔一次，否則殘粉", "每週清潔一次，否則殘粉", new, old)
        self.assertEqual(result["status"], pr.FIXED)
        self.assertNotIn("來源第", result["now"])
        self.assertEqual(status("每月清潔一次，否則殘粉", "每週清潔一次，否則殘粉", old, old)["status"],
                         pr.UNCHANGED)

    def test_page_number_reported(self):
        old = "<!-- doc-md-page: 1 -->\n第一頁的內容很短。\n<!-- source-page: 2 -->\n第二頁有個錯自在這裡。"
        result = status("有個錯自", "有個錯字", old, old)
        self.assertEqual(result["page"], 2)

    def test_identical_original_and_suggestion_is_skipped(self):
        self.assertEqual(status("一樣的字", "一樣的字", "這裡有一樣的字。", "這裡有一樣的字。")["status"],
                         pr.SKIPPED)

    def test_empty_original_is_skipped(self):
        self.assertEqual(status("", "圖二移到後面", "任何內容", "任何內容")["status"], pr.SKIPPED)

    def test_short_original_warns(self):
        result = status("在", "再", "我再說一次。", "我在說一次。")
        self.assertEqual(result["status"], pr.FIXED)
        self.assertIn("容易對到別處", result["note"])


class WithoutOldVersion(unittest.TestCase):
    def test_unchanged_when_original_still_there(self):
        result = status("雨水的的確偏少", "雨水的確偏少", "今年雨水的的確偏少。")
        self.assertEqual(result["status"], pr.UNCHANGED)

    def test_fixed_when_only_suggestion_is_there(self):
        result = status("雨水的的確偏少", "雨水的確偏少", "今年雨水的確偏少。")
        self.assertEqual(result["status"], pr.FIXED)
        self.assertIn("沒給舊版", result["note"])

    def test_original_inside_suggestion_is_not_counted_as_left_over(self):
        self.assertEqual(status("研究顯", "研究顯示", "研究顯示，淺焙比較酸。")["status"], pr.FIXED)
        self.assertEqual(status("研究顯", "研究顯示", "研究顯，淺焙比較酸。研究顯示別的。")["status"],
                         pr.UNCHANGED)

    def test_neither_found(self):
        result = status("雨水的的確偏少", "雨水的確偏少", "今年雨水真的不多。")
        self.assertEqual(result["status"], pr.NOT_FOUND)
        self.assertIn("--old", result["note"])

    def test_deletion_without_old(self):
        self.assertEqual(status("共進十二公斤。", None, "本店週三進貨，共進十二公斤。")["status"], pr.UNCHANGED)
        gone = status("共進十二公斤。", None, "本店週三進貨。")
        self.assertEqual(gone["status"], pr.FIXED)
        self.assertIn("分不出", gone["note"])


class ReviewFindings(unittest.TestCase):
    """2026-12-30 獨立審查重現的誤判：每一條在修之前都會失敗。"""

    def both(self, rows, new, old=None):
        items = [item(o, s, id=str(n)) for n, (o, s) in enumerate(rows, 1)]
        return [r["status"] for r in pr.recheck(items, new, old)]

    def test_suggestion_is_tail_of_original_and_left_neighbour_was_fixed(self):
        old = "今天天氣很好，他門在在公園裡散步，然後回家。"
        new = old.replace("他門", "他們")
        self.assertEqual(self.both([("他門", "他們"), ("在在", "在")], new, old), [pr.FIXED, pr.UNCHANGED])

    def test_suggestion_is_head_of_original_and_right_neighbour_was_fixed(self):
        old = "今天天氣很好，他們在美麗的的公圓裡散步，然後回家。"
        new = old.replace("公圓", "公園")
        self.assertEqual(self.both([("的的", "的"), ("公圓", "公園")], new, old), [pr.UNCHANGED, pr.FIXED])

    def test_one_sided_still_reports_a_real_fix(self):
        old = "今天天氣很好，他門在在公園裡散步，然後回家。"
        new = "今天天氣很好，他們在公園裡散步，然後回家。"
        self.assertEqual(self.both([("他門", "他們"), ("在在", "在")], new, old), [pr.FIXED, pr.FIXED])
        old = "今天天氣很好，他們在美麗的的公圓裡散步，然後回家。"
        new = "今天天氣很好，他們在美麗的公園裡散步，然後回家。"
        self.assertEqual(self.both([("的的", "的"), ("公圓", "公園")], new, old), [pr.FIXED, pr.FIXED])

    def test_doubled_character_fix_next_to_the_same_character_is_fixed(self):
        """複驗 B-N3：改好之後前一個字剛好和改法相同，不能因此看成沒改。"""
        old = "達到目的的的方法很多。"
        self.assertEqual(self.both([("的的", "的")], "達到目的的方法很多。", old), [pr.FIXED])
        self.assertEqual(self.both([("的的", "的")], old, old), [pr.UNCHANGED])
        old = "他門現在在在家。"
        self.assertEqual(self.both([("他門", "他們"), ("在在", "在")], "他們現在在家。", old), [pr.FIXED, pr.FIXED])
        self.assertEqual(self.both([("他門", "他們"), ("在在", "在")], "他們現在在在家。", old), [pr.FIXED, pr.UNCHANGED])
        self.assertEqual(self.both([("在在", "在")], "他門現在在家。", old), [pr.FIXED])
        old = "他笑哈哈哈哈地走了。"
        self.assertEqual(self.both([("哈哈哈哈", "哈哈")], "他笑哈哈地走了。", old), [pr.FIXED])
        self.assertEqual(self.both([("哈哈哈哈", "哈哈")], old, old), [pr.UNCHANGED])
        self.assertEqual(self.both([("研究顯", "研究顯示")], "研究顯示", "研究顯"), [pr.FIXED])
        self.assertEqual(self.both([("研究顯示", "研究顯")], "研究顯示", "研究顯示"), [pr.UNCHANGED])

    def test_real_handbook_pages_all_fifteen_are_judged_right(self):
        """2027-01-01 實測：兩版公開的公文手冊（節錄）加 15 條勘誤，人工核對過的答案。"""
        folder = Path(__file__).resolve().parent / "fixtures"
        items = pr.load_items(folder / "recheck-handbook-errata.md")
        results = pr.recheck(items, (folder / "recheck-handbook-new.md").read_text(encoding="utf-8"),
                             (folder / "recheck-handbook-old.md").read_text(encoding="utf-8"))
        got = {str(r["id"]): r["status"] for r in results}
        want = {"1": pr.FIXED, "2": pr.FIXED, "3": pr.FIXED, "4": pr.FIXED, "5": pr.FIXED, "6": pr.WRONG,
                "7": pr.WRONG, "8": pr.UNCHANGED, "9": pr.UNCHANGED, "10": pr.UNCHANGED, "11": pr.WRONG,
                "12": pr.NOT_FOUND, "13": pr.SKIPPED, "14": pr.UNCHANGED, "15": pr.SKIPPED}
        self.assertEqual(got, want)
        first = next(r for r in results if str(r["id"]) == "1")
        self.assertIn("注意事項如下", first["now"])
        self.assertNotIn("公文製作一般原則", first["now"])

    def test_running_header_between_two_pages_does_not_break_a_sentence(self):
        def book(pages):
            return "".join("<!-- source-page: %d -->\n## 來源第 %d 頁\n\n第三章　收文處理\n%s\n- %d -\n\n" % (n, n, text, n)
                           for n, text in enumerate(pages, 1))
        old = book(["第一頁的內容到這裡。應以電話或書面向原發文機關查", "詢。第二頁接著寫。", "第三頁沒有別的事。"])
        self.assertEqual(self.both([("應以電話或書面向原發文機關查詢。", "應以電話或書面向原發文機關查明。")], old, old), [pr.UNCHANGED])
        new = old.replace("查\n", "查\n", 1).replace("詢。第二頁", "明。第二頁")
        self.assertEqual(self.both([("應以電話或書面向原發文機關查詢。", "應以電話或書面向原發文機關查明。")], new, old), [pr.FIXED])
        # 頁首本身就是勘誤對象時照樣對得到。
        fixed = old.replace("第三章　收文處理", "第三章　收文")
        self.assertEqual(self.both([("第三章收文處理", "第三章收文")], fixed, old), [pr.FIXED])
        self.assertEqual(self.both([("第三章收文處理", "第三章收文")], old, old), [pr.UNCHANGED])
        # 只有一頁，或每頁第一行都不一樣：什麼都不濾。
        plain = "<!-- source-page: 1 -->\n甲甲甲。\n<!-- source-page: 2 -->\n乙乙乙。\n<!-- source-page: 3 -->\n丙丙丙。\n"
        self.assertEqual(pr.Doc(plain).text, "甲甲甲。乙乙乙。丙丙丙。")

    def test_errata_on_the_running_header_itself_when_later_pages_carry_another_chapter(self):
        """2027-01-01 晚修：頁首每頁重複、後兩頁換了章名，修之前整條判成改錯。"""
        def book(heads, pages):
            return "".join("<!-- source-page: %d -->\n## 來源第 %d 頁\n\n%s\n%s\n- %d -\n\n" % (n, n, head, text, n)
                           for n, (head, text) in enumerate(zip(heads, pages), 1))
        pages = ["第一頁的內容，講報名流程。", "第二頁的內容，講繳費方式。", "第三頁的內容，講退費規定。", "第四頁的內容，講附則一。", "第五頁的內容，講附則二。"]
        old = book(["示範手冊　第二章　作業流程"] * 5, pages)
        new = book(["示範手冊（修訂版）　第二章　作業流程"] * 3 + ["示範手冊（修訂版）　第三章　附則"] * 2, pages)
        row = ("示範手冊　第二章", "示範手冊（修訂版）　第二章")
        result = pr.recheck([item(*row)], new, old)[0]
        self.assertEqual(result["status"], pr.FIXED)
        self.assertIn("頁首頁尾", result["note"])
        self.assertIn("另外 2 處", result["note"])
        # 反向：新版頁首沒動是「沒改」；每一頁都改成別的寫法、沒有一處照改法，仍然是「改錯」
        self.assertEqual(pr.recheck([item(*row)], old, old)[0]["status"], pr.UNCHANGED)
        other = book(["示範手冊　增訂本　作業流程"] * 5, pages)
        self.assertEqual(pr.recheck([item(*row)], other, old)[0]["status"], pr.WRONG)
        # 只改了前三頁、後兩頁還是原文：不算有改
        partly = book(["示範手冊（修訂版）　第二章　作業流程"] * 3 + ["示範手冊　第二章　作業流程"] * 2, pages)
        self.assertNotEqual(pr.recheck([item(*row)], partly, old)[0]["status"], pr.FIXED)

    def test_fix_is_found_where_it_belongs_before_a_short_context_guess(self):
        old = ("十六、公文製作一般原則如下：（一）文字使用應儘量明白曉暢。中間還有很多別的內容，這裡省略不寫。"
               "即時決定明確批示。三十六、回稿、清稿應注意事預如下：（一）稿件於送會或陳判過程中，如改動較多。")
        new = old.replace("即時決定明確批示。三十六、", "即時決定並明確批示。卅六、").replace("注意事預", "注意事項")
        self.assertEqual(self.both([("回稿、清稿應注意事預如下", "回稿、清稿應注意事項如下")], new, old), [pr.FIXED])
        self.assertEqual(self.both([("回稿、清稿應注意事預如下", "回稿、清稿應注意事項如下")],
                                   new.replace("注意事項", "注意事預"), old), [pr.UNCHANGED])
        self.assertEqual(self.both([("回稿、清稿應注意事預如下", "回稿、清稿應注意事項如下")],
                                   new.replace("注意事項如下", "留意的事情如下"), old), [pr.WRONG])

    def test_without_old_original_turned_into_another_typo(self):
        result = status("權力義務", "權利", "本約之權益義務如下。甲方的權利不得轉讓。")
        self.assertEqual(result["status"], pr.UNSURE)
        self.assertIn("權益義務", result["now"])

    def test_without_old_short_suggestion_cannot_be_confirmed(self):
        result = status("他門", "他們", "他悶去公園。後來他們回家。")
        self.assertEqual(result["status"], pr.UNSURE)
        self.assertIn("--old", result["note"])

    def test_without_old_near_miss_blocks_a_long_suggestion_too(self):
        result = status("權力義務關係", "權利義務關係", "本約之權益義務關係如下。另見權利義務關係一節。")
        self.assertEqual(result["status"], pr.UNSURE)
        self.assertEqual(status("權力義務關係", "權利義務關係", "本約之權利義務關係如下。")["status"], pr.FIXED)

    def test_without_old_deletion_with_look_alike_left(self):
        self.assertEqual(status("共進十二公斤。", None, "本店週三進貨，共進十三公斤。")["status"], pr.UNSURE)

    def test_near_miss_ignores_the_fixed_spot_itself(self):
        self.assertIsNone(pr.near_miss("今年雨水的確偏少。", "的的確", "的確"))
        self.assertIsNone(pr.near_miss("權利義務", "權力義務", "權利義務"))
        self.assertEqual(pr.near_miss("甲權益義務", "權力義務", "權利"), 1)
        self.assertIsNone(pr.near_miss("他悶", "他門", "他們"))

    def test_single_dash_divider_is_a_table(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "e.md"
            path.write_text("| 原文 | 改法 |\n| - | :-: |\n| 關系 | 關係 |\n", encoding="utf-8")
            self.assertEqual([i["original"] for i in pr.load_items(path)], ["關系"])

    def test_unescaped_bar_row_is_not_compared_and_fails_strict(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "e.md").write_text("| 編號 | 原文 | 改法 |\n| --- | --- | --- |\n| 1 | a|b | a或b |\n"
                                       "| 2 | 關系 | 關係 |\n", encoding="utf-8")
            (root / "n.md").write_text("這裡寫 a|b 沒改，關係很好的朋友", encoding="utf-8")
            (root / "o.md").write_text("這裡寫 a|b 沒改，關系很好的朋友", encoding="utf-8")
            done = subprocess.run([sys.executable, str(SCRIPT), "e.md", "--new", "n.md", "--old", "o.md",
                                   "--strict"], cwd=folder, check=False, capture_output=True, encoding="utf-8")
            self.assertEqual(done.returncode, 1, done.stdout)
            self.assertIn("| 1 |  |  | 略過 |", done.stdout)
            self.assertIn("有 4 欄", done.stderr)
            self.assertIn("fixed=1", done.stdout)

    def test_strict_fails_on_unsure(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "e.md").write_text("| 原文 | 改法 |\n| --- | --- |\n| 權力義務 | 權利 |\n", encoding="utf-8")
            (root / "n.md").write_text("本約之權益義務如下。甲方的權利不得轉讓。", encoding="utf-8")
            done = subprocess.run([sys.executable, str(SCRIPT), "e.md", "--new", "n.md", "--strict"],
                                  cwd=folder, check=False, capture_output=True, encoding="utf-8")
            self.assertEqual(done.returncode, 1)
            self.assertIn("unsure=1", done.stdout)


class ListParsing(unittest.TestCase):
    TABLE = (
        "# 勘誤清單\n\n## 一定要改\n\n"
        "| 編號 | 位置 | 類型 | 原文 | 改法 | 原因 |\n| :-- | :-- | :-- | :-- | :-- | :-- |\n"
        "| A1 | PDF 3／印 1 | 錯別字 | `關系` | 關係 | 用字 |\n"
        "| A2 | 第二章 | 多字 | 甲\\|乙 | （刪除） | 直線要跳脫 |\n\n"
        "說明文字，不是表格。\n\n## 建議改\n\n"
        "| 原文 | 建議改法 | 為什麼 |\n| --- | --- | --- |\n"
        "| 第一行<br>第二行 | 合成一行 | 斷行 |\n\n"
        "| 無關的表 | 欄位 |\n| --- | --- |\n| x | y |\n"
    )

    def load(self, text, name="errata.md"):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / name
            path.write_text(text, encoding="utf-8")
            return pr.load_items(path)

    def test_markdown_tables(self):
        items = self.load(self.TABLE)
        self.assertEqual([i["id"] for i in items], ["A1", "A2", "3"])
        self.assertEqual(items[0]["original"], "關系")
        self.assertEqual(items[0]["category"], "一定要改")
        self.assertEqual(items[1]["original"], "甲|乙")
        self.assertTrue(items[1]["delete"])
        self.assertEqual(items[1]["suggestion"], "")
        self.assertEqual(items[2]["original"], "第一行\n第二行")
        self.assertEqual(items[2]["category"], "建議改")
        self.assertEqual(items[2]["reason"], "斷行")

    def test_category_column_wins_over_heading(self):
        text = ("## 第一輪\n\n| 類別 | 原文 | 改法 |\n| --- | --- | --- |\n"
                "| 作者自己決定 | 甲 | 乙 |\n")
        self.assertEqual(self.load(text)[0]["category"], "作者自己決定")

    def test_json_list(self):
        data = [{"id": "J1", "where": "p.3", "original": "關系", "suggestion": "關係"},
                {"原文": "多的一句。", "delete": True, "類別": "建議改"}]
        items = self.load(json.dumps(data, ensure_ascii=False), "errata.json")
        self.assertEqual(items[0]["id"], "J1")
        self.assertEqual(items[1]["id"], "2")
        self.assertTrue(items[1]["delete"])
        self.assertEqual(items[1]["category"], "建議改")

    def test_json_object_with_items(self):
        items = self.load(json.dumps({"items": [{"original": "a", "suggestion": "b"}]}), "e.json")
        self.assertEqual(len(items), 1)

    def test_no_table_is_an_error(self):
        with self.assertRaises(pr.ListError):
            self.load("# 只有標題\n\n沒有表格。\n")

    def test_bad_json_is_an_error(self):
        with self.assertRaises(pr.ListError):
            self.load("{不是 json", "errata.json")


class CommandLine(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.root = Path(self.folder.name)
        (self.root / "old.md").write_text("今年雨水的的確偏少。歡迎指證。門市在三樓。", encoding="utf-8")
        (self.root / "new.md").write_text("今年雨水的確偏少。歡迎指教。門市在三樓。", encoding="utf-8")
        (self.root / "errata.md").write_text(
            "| 編號 | 位置 | 原文 | 改法 | 原因 |\n| --- | --- | --- | --- | --- |\n"
            "| 1 | p.1 | 雨水的的確偏少 | 雨水的確偏少 | 多字 |\n"
            "| 2 | p.1 | 歡迎指證 | 歡迎指正 | 錯字 |\n"
            "| 3 | p.1 | 門市在三樓 | 門市在二樓 | 事實 |\n"
            "| 4 | p.1 | 沒有這句話 | 也沒有 | 測試 |\n", encoding="utf-8")

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=str(self.root), check=False,
                              capture_output=True, encoding="utf-8")

    def test_report_and_exit_codes(self):
        done = self.run_cli("errata.md", "--old", "old.md", "--new", "new.md")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("RESULT fixed=1 unchanged=1 wrong=1 not_found=1 unsure=0 skipped=0 total=4", done.stdout)
        self.assertIn("| 2 | p.1 |  | 改錯 |", done.stdout)
        strict = self.run_cli("errata.md", "--old", "old.md", "--new", "new.md", "--strict")
        self.assertEqual(strict.returncode, 1)

    def test_strict_passes_when_everything_fixed(self):
        (self.root / "new.md").write_text("今年雨水的確偏少。歡迎指正。門市在二樓。", encoding="utf-8")
        (self.root / "errata.md").write_text(
            "\n".join((self.root / "errata.md").read_text(encoding="utf-8").splitlines()[:5]) + "\n",
            encoding="utf-8")
        done = self.run_cli("errata.md", "--old", "old.md", "--new", "new.md", "--strict")
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertIn("fixed=3", done.stdout)

    def test_out_file_and_inputs_untouched(self):
        before = {n: (self.root / n).read_bytes() for n in ("old.md", "new.md", "errata.md")}
        done = self.run_cli("errata.md", "--old", "old.md", "--new", "new.md", "--out", "recheck.md")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("RESULT", (self.root / "recheck.md").read_text(encoding="utf-8"))
        for name, content in before.items():
            self.assertEqual((self.root / name).read_bytes(), content)

    def test_out_must_not_be_an_input(self):
        done = self.run_cli("errata.md", "--old", "old.md", "--new", "new.md", "--out", "new.md")
        self.assertEqual(done.returncode, 2)
        self.assertIn("今年雨水的確偏少", (self.root / "new.md").read_text(encoding="utf-8"))

    def test_json_output(self):
        done = self.run_cli("errata.md", "--old", "old.md", "--new", "new.md", "--json")
        payload = json.loads(done.stdout)
        self.assertEqual(payload["counts"], {"fixed": 1, "unchanged": 1, "wrong": 1, "not_found": 1,
                                             "unsure": 0, "skipped": 0})
        self.assertEqual(payload["items"][1]["status"], pr.WRONG)

    def test_without_old_prints_a_note(self):
        done = self.run_cli("errata.md", "--new", "new.md")
        self.assertEqual(done.returncode, 0)
        self.assertIn("沒給 --old", done.stderr)
        self.assertIn("--strict", done.stderr)

    def test_input_errors_exit_2(self):
        self.assertEqual(self.run_cli("missing.md", "--new", "new.md").returncode, 2)
        self.assertEqual(self.run_cli("errata.md", "--new", "missing.md").returncode, 2)
        (self.root / "book.pdf").write_bytes(b"%PDF-1.4")
        wrong_type = self.run_cli("errata.md", "--new", "book.pdf")
        self.assertEqual(wrong_type.returncode, 2)
        self.assertIn("doc-to-md", wrong_type.stderr)
        (self.root / "empty.md").write_text("沒有表格\n", encoding="utf-8")
        self.assertEqual(self.run_cli("empty.md", "--new", "new.md").returncode, 2)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_TESTS_TEST_PROOFREAD_RECHECK_PY_5C1217A7B8

# doc-to-md/scripts/tests/fixtures/README.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/tests/fixtures/README.md")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/scripts/tests/fixtures/README.md" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_TESTS_FIXTURES_README_MD_2AB091B5ED'
# 測試用節錄

`recheck-handbook-old.md`、`recheck-handbook-new.md` 是行政院《文書處理手冊》兩個公開版本（政府公文書）經 `doc-to-md` 轉檔後的節錄，只留勘誤條目前後幾頁；`recheck-handbook-errata.md` 是為了測試寫的 15 條勘誤。`test_proofread_recheck.py` 用它們驗證：新版已照改的條目不被短前後文帶去別處、跨頁句子不被頁首打斷。
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_TESTS_FIXTURES_README_MD_2AB091B5ED

# doc-to-md/scripts/tests/fixtures/recheck-handbook-errata.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/tests/fixtures/recheck-handbook-errata.md")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/scripts/tests/fixtures/recheck-handbook-errata.md" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_TESTS_FIXTURES_RECHECK_HANDBOOK_ERRATA_MD_EAF51F28B5'
# 文書處理手冊 勘誤 v1（測試用；舊版＝112 年 6 月 8 日版，新版＝112 年 9 月版）

## 一定要改

| 編號 | 位置 | 類型 | 原文 | 改法 | 原因 |
| :-- | :-- | :-- | :-- | :-- | :-- |
| 1 | 第三十六點 | 錯別字 | 回稿、清稿應注意事預如下 | 回稿、清稿應注意事項如下 | 「預」應為「項」 |
| 2 | 第十一點 | 數字寫法 | 依中央行政機關組織基準法第八條第二項規定 | 依中央行政機關組織基準法第8條第2項規定 | 條次改阿拉伯數字 |
| 3 | 陳核注意事項（一） | 數字寫法 | 應視其性質，依第三十七點規定使用公文夾遞送 | 應視其性質，依第37點規定使用公文夾遞送 | 點次改阿拉伯數字 |
| 4 | 公文夾尺寸 | 符號 | 以長x寬為56 x 40公分 | 以長×寬為56×40公分 | 乘號不用英文字母 x |
| 5 | 第五十九點 | 數字寫法 | 法施行細則第十七條第一項規定辦理 | 法施行細則第17條第1項規定辦理 | 條次改阿拉伯數字 |
| 6 | 人民陳情案件 | 缺漏 | 依據行政程序法第七章 | 依據行政程序法第七章（陳情） | 補章名 |
| 7 | 第十六點（一） | 數字寫法 | 以達到公文程式條例第八條所規定 | 以達到公文程式條例第 8 條規定 | 條次改阿拉伯數字並刪「所」 |

## 建議改

| 編號 | 位置 | 類型 | 原文 | 改法 | 原因 |
| :-- | :-- | :-- | :-- | :-- | :-- |
| 8 | 內文（1） | 重複 | 中文字體及併同於中文中使用之標點符號應以全形為之。 | 中文字體及中文中使用之標點符號應以全形為之。 | 「併同於」多餘 |
| 9 | 收文（一） | 用詞 | 應以電話或書面向原發文機關查詢。 | 應以電話或書面向原發文機關查明。 | 用詞 |
| 10 | 第十一點 | 缺漏 | 得就授權範圍訂定分層負責明細表。 | 得就授權範圍訂定分層負責明細表，並公告之。 | 補公告 |
| 11 | 分項標號 | 全形半形 | 但其中“（）”以半形為之 | 但其中“()”以半形為之 | 說半形卻印全形括號 |

## 作者自己決定

| 編號 | 位置 | 類型 | 原文 | 改法 | 原因 |
| :-- | :-- | :-- | :-- | :-- | :-- |
| 12 | 不明 | 語氣 | 文書處理手冊是一本好讀的書 | 文書處理手冊是一本實用的書 | 故意抄一段舊版沒有的原文 |
| 13 | PDF 10 | 版面 |  | 附件 3 移到本點後面 | 版面條目，沒有原文 |
| 14 | 多處 | 重複 | （格式如附件3）。 | （刪除） | 多處出現的刪除條目 |
| 15 | 不明 | 標點 | 簽|稿 | 簽、稿 | 儲存格裡直線沒跳脫 |
AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_TESTS_FIXTURES_RECHECK_HANDBOOK_ERRATA_MD_EAF51F28B5

# doc-to-md/scripts/tests/fixtures/recheck-handbook-new.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/tests/fixtures/recheck-handbook-new.md")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/scripts/tests/fixtures/recheck-handbook-new.md" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_TESTS_FIXTURES_RECHECK_HANDBOOK_NEW_MD_7EEAAFE5D0'
---
title: "wenshu-v7"
author: "Unknown"
source: "wenshu-v7.pdf"
format: PDF
pages: 160
converted_at: "2027-01-01 19:15"
output_mode: combined
layout: page-adjacent
visual_items: 0
---

# wenshu-v7

> 圖像以「來源頁文字之後」的頁面相鄰方式排列，並非依 PDF 座標定位。

<!-- source-page: 6 -->
## 來源第 6 頁

文書處理手冊
中華民國74 年12 月24 日
行政院臺74 文字第23076 號函修正附件13
中華民國78 年9 月27 日
行政院臺78 秘字第25146 號函修正三十四之( 六)
中華民國78 年12 月1 日
行政院臺78 秘字第30177 號函修正二十三之( 二) 之１
中華民國79 年11 月2 日
行政院臺79 秘字第31735 號函修正附件13、14
中華民國82 年8 月6 日
行政院臺82 秘字第2831 號函修正八十四暨附件2、3、4、7、8、
10、11、12、15、16、17、18、20、21、22
中華民國87 年3 月26 日
行政院臺87 秘字第12598 號函修正文書處理部分
中華民國89 年8 月16 日
行政院臺89 秘字第24413 號函修正文書處理部分
中華民國90 年2 月13 日
行政院臺90 秘字第008871 號函修正八十一
中華民國93 年1 月8 日
行政院院臺秘字第0930080052-C 號函修正文書處理部分
中華民國93 年6 月29 日
行政院院臺秘字第0930086517 號函修正文書處理部分
中華民國93 年12 月1 日
行政院院臺秘字第0930091795 號函修正文書處理部分
中華民國99 年1 月22 日
行政院院臺秘字第0990091522 號函修正
中華民國104 年4 月28 日
行政院院臺綜字第1040130453 號函修正
中華民國108 年11 月25 日
行政院院臺綜字第1080195360 號函修正文書保密部分
中華民國112 年6 月8 日
行政院院臺綜字第1125010368 號函修正

<!-- source-page: 7 -->
## 來源第 7 頁

文書處理手冊
壹、總述
一、本手冊所稱文書，指處理公務或與公務有關，不論其形式或性
質如何之一切資料。凡機關與機關或機關與人民往來之公文
書，機關內部通行之文書，以及公文以外之文書而與公務有關
者，均包括在內。
二、文書製作應採由左至右之橫行格式。
三、檢察機關之起訴書、行政機關之訴願決定書、外交機關之對外
文書、僑務機關與海外僑胞、僑團間往來之文書、軍事機關部
隊有關作戰及情報所需之特定文書或其他適用特定業務性質之
文書等，除法律別有規定者外，均得依據需要自行規定其文書
之格式，並應遵守由左至右之橫行格式原則。
四、本手冊所稱文書處理，指文書自收文、創簽稿起至存查、簽
結、發文、歸檔止之全部流程，分為下列步驟：
( 一) 收文處理：簽收、拆驗、分文、編號、登錄、傳遞。
( 二) 文件簽辦：擬辦、送會、陳核、核定。
( 三) 文稿擬判：擬稿、會稿、核稿、判行。
( 四) 發文處理：繕印、校對、蓋印及簽署、編號、登錄、封發、
送達。
( 五) 歸檔處理：依檔案法及其相關規定辦理。
五、機關公文以電子交換行之者，其交換機制、收發文處理程序及
應注意事項，電子認證及中文碼傳送原則等，依機關公文電子
交換作業辦法及「文書及檔案管理電腦化作業規範」辦理。
六、機關公文以電子文件處理者，其資訊安全管理措施，應依資通
安全管理法與其子法及「公文電子交換系統資訊安全管理規

<!-- source-page: 8 -->
## 來源第 8 頁

壹、總述
範」等安全規範辦理。各機關如有其他特殊需求，得依需要自
行訂定相關規範。
七、機關對人民、法人或其他非法人團體之文書以電子交換行之
者，應依機關公文傳真作業辦法及機關公文電子交換作業辦法
辦理。
八、機關公文得採線上簽核，將公文之處理以電子方式在安全之網
路作業環境下，採用電子認證、權限控管或其他安全管制措施
並在確保電子文件之可認證性下，進行線上傳遞、簽核工作。
各機關實施公文線上簽核採電子認證者，應依「文書及檔案管
理電腦化作業規範」辦理。
九、各機關之文書處理電子化作業，應與檔案管理結合，並依行政
院訂定之相關規定辦理；對適合電子交換之公文，應以電子交
換行之。
十、文書除稿本外，必要時得視其性質及適用範圍，區分為正本、
副本、抄本（件）、影印本或譯本。正本及副本，均用規定公
文紙繕印，蓋用印信或章戳；以電子文件行之者，得不蓋用印
信或章戳，並應附加電子簽章。抄本（件）及譯本，無須加蓋
印信或章戳。抄本（件）、影印本及譯本，其文面應分別標示
「抄本（件）」、「影印本」及「譯本」。
十一、各機關為實施分層負責，逐級授權，依中央行政機關組織基
準法第8條第2項規定，得就授權範圍訂定分層負責明細表。
十二、各層決定之案件，其對外行文所用名義，應分別規定。凡性
質以用本機關為宜者，雖可授權第2 層或第3 層決定，仍以
機關名義行文。凡性質以用單位名義為宜者，可由單位主管
逕行決定，並以該單位名義行文。

<!-- source-page: 9 -->
## 來源第 9 頁

文書處理手冊
十三、依分層負責之規定處理文書，如遇特別案件，必須為緊急之
處理時，次一層主管得依其職掌，先行處理，再補陳核判。
十四、第2 層、第3 層直接處理之案件，必要時得敘明「來（受）
文機關」、「案由」及「處理情形」、「發文日期字號」等，
定期列表陳報首長核閱。下級機關被授權處理之案件，得比
照辦理。
貳、公文製作
十五、公文程式之類別說明如下：
( 一) 公文分為「令」、「呈」、「咨」、「函」、「公告」、「其
他公文」6 種：
１、令：公布法律、發布法規命令、解釋性規定與裁量基準之
行政規則及人事命令時使用。
２、呈：對總統有所呈請或報告時使用。
３、咨：總統與立法院、監察院公文往復時使用。
４、函：各機關處理公務有下列情形之一時使用：
(１) 上級機關對所屬下級機關有所指示、交辦、批復時。
(２) 下級機關對上級機關有所請求或報告時。
(３) 同級機關或不相隸屬機關間行文時。
(４) 民眾與機關間之申請與答復時。
５、公告：各機關就主管業務或依據法令規定，向公眾或特定
之對象宣布周知時使用。
６、其他公文：其他因辦理公務需要之文書，例如：
(１) 書函：

<!-- source-page: 10 -->
## 來源第 10 頁

貳、公文製作
甲、於公務未決階段需要磋商、徵詢意見或通報時使
用。
乙、舉凡答復內容無涉准駁、解釋之簡單案情，寄送普
通文件、書刊，或為一般聯繫、查詢等事項行文
時均可使用，其性質不如函之正式性。
(２) 開會通知單或會勘通知單：召集會議或辦理會勘時使用
（格式如附件1）。
(３) 公務電話紀錄：凡公務上聯繫、洽詢、通知等可以電話
簡單正確說明之事項，經通話後，發（受）話人如認有
必要，可將通話紀錄作成2份，以1份送達受（發）話人
簽收，雙方附卷，以供查考（格式如附件2）。
(４) 手諭：機關長官對所屬有所指示或交辦時使用。
(５) 簽：承辦人員就職掌事項，或下級機關首長對上級機關
首長有所陳述、請示、請求、建議時使用。
(６) 報告：公務用報告如調查報告、研究報告、評估報告
等；或機關所屬人員就個人事務有所陳請時使用。
(７) 箋函：以個人名義於洽商或回復公務時使用（箋函作法
舉例見附錄5）。
(８) 便簽：以單位名義於洽商或回復公務時使用。
(９) 聘書：聘用人員時使用。
(１０) 證明書：對人、事、物之證明時使用。
(１１) 證書或執照：對個人或團體依法令規定取得特定資格
時使用。
(１２) 契約書：當事人雙方意思表示一致，成立契約關係時
使用。

<!-- source-page: 11 -->
## 來源第 11 頁

文書處理手冊
(１３) 提案：對會議提出報告或討論事項時使用。
(１４) 紀錄：記錄會議經過、決議或結論時使用。
(１５) 說帖：詳述機關掌理業務辦理情形，請相關機關或部
門予以支持時使用。
(１６) 定型化表單。
( 二) 前述各類公文屬發文通報周知性質者，以登載機關電子公布
欄為原則；另公務上不須正式行文之會商、聯繫、洽詢、通
知、傳閱、表報、資料蒐集等，得以發送電子郵遞方式處理。
十六、公文製作一般原則如下：
( 一) 文字使用應儘量明白曉暢，詞意清晰，以達到公文程式條例
第8 條所規定「簡、淺、明、確」之要求，其作業要求：
１、正確：文字敘述和重要事項記述，應避免錯誤和遺漏，內
容主題應避免偏差、歪曲。切忌主觀、偏見。
２、清晰：文義清楚、肯定。
３、簡明：用語簡練，詞句曉暢，分段確實，主題鮮明。
４、迅速：自蒐集資料，整理分析，至提出結論，應在一定時
間內完成。
５、整潔：文稿均應保持整潔，字體力求端正。
６、一致：機關內部各單位撰擬文稿，文字用語、結構格式應
力求一致。
７、完整：對於每一文件，應作深入廣泛之研究，從各種角
度、立場考慮問題，與相關單位協調聯繫。所提意見或辦
法，應力求周詳具體、適切可行，並備齊各種必需之文
件，構成完整之幕僚作業，以供上級採擇。
( 二) 擬稿注意事項如下：

<!-- source-page: 12 -->
## 來源第 12 頁

貳、公文製作
１、擬稿須條理分明，其措詞以切實、簡明扼要為準，如屬模
稜空泛之詞、陳腐套語、與公務無關者等，均應避免。
２、引敘來文或法令條文，以扼要摘敘足供參證為度，如必須
提供全文，應以電子文件、抄件或影印附送。
３、敘述事實或引述人名、地名、物名、日期、數字、法規條
文及有關解釋等，應詳加核對，避免錯漏。
４、各種名稱如非習用有素，不宜省文縮寫，如遇譯文且關係
重要者，請以括弧加註原文，以資對照。
５、文稿表示意見，應以負責態度，或提出具體意見供受文者
抉擇，不得僅作層轉手續，或用「可否照准」、「究應如
何辦理」等空言敷衍。
６、擬稿以一文一事為原則，來文如係一文數事者，得分為數
文答復。
７、引敘原文其直接語氣均應改為間接語氣，如「貴」、
「鈞」等應改為「○○」、「本」、「該」等。
８、簽應載明年月日及單位。
９、擬辦復文或轉行之稿件，應敘入來文機關之發文日期及字
號，俾便查考。
１０、文稿中多個機關名稱同時出現時，按照既定機關順序，
由左至右依序排列。
１１、文稿分項或分條撰擬時，應分別冠以數字。上下左右空
隙，力求勻稱，機關全銜、受文者、本文等應採用較大
字體，以資醒目。
１２、文稿有2頁以上者應裝訂妥當，並於騎縫處蓋（印）騎
縫章或職名章，同時於每頁之下緣加註頁碼（置中對

<!-- source-page: 13 -->
## 來源第 13 頁

文書處理手冊
齊）。
( 三) 分段要領如下：
１、「主旨」：
(１) 為全文精要，以說明行文目的與期望，應力求具體扼
要。
(２) 「主旨」不分項，文字緊接段名冒號之右書寫。
２、「說明」：
(１) 當案情必須就事實、來源或理由，作較詳細之敘述，無
法於「主旨」內容納時，用本段說明。
(２) 如無項次，文字緊接段名冒號之右書寫；如分項標號條
列，應另列縮格書寫。
３、「辦法」：
(１) 向受文者提出之具體要求無法在「主旨」內簡述時，
用本段列舉。本段段名，可因公文內容改用「建議」、
「擬辦」、「公告事項」、「核復事項」等名稱。
(２) 其分項條列內容過於繁雜、或含有表格型態時，應編列
為附件。
４、「主旨」、「說明」、「辦法」3 段，得靈活運用，可用
1 段完成者，不必湊成2 段、3 段。
( 四) 製作公文，應遵守以下全形、半形字形標準之規定：
１、分項標號：應另列縮格以全形書寫為一、二、三、……，
(一)、(二)、(三)……，１、２、３、……，(１)、(２)、
(３)；但其中“（）＂以半形為之（格式如附件3）。
２、內文：
(１) 中文字體及併同於中文中使用之標點符號應以全形為

<!-- source-page: 14 -->
## 來源第 14 頁

貳、公文製作
之。
(２) 阿拉伯數字、外文字母及併同於外文中使用之標點符號
應以半形為之。
十七、公文結構及作法說明如下：
( 一) 令：
１、公布法律、發布法規命令、解釋性規定與裁量基準之行政
規則：
(１) 令文可不分段，敘述時動詞一律在前，例如：
甲、訂定「○○○施行細則」。
乙、修正「○○○辦法」第○條條文。
丙、廢止「○○○辦法」。
(２) 多種法律之制定或廢止，同時公布時，可併入同一令文
處理；法規命令之發布，亦同。
(３) 公、發布應刊載於政府公報，並得於其他出版品、機關
電子公布欄公布；必要時，並以公文分行各機關。
２、人事命令：
(１) 人事命令：任免、遷調、獎懲。
(２) 人事命令格式由人事主管機關訂定。
( 二) 函：
１、函之結構，採用「主旨」、「說明」、「辦法」3段式。
２、行政規則以函檢發，多種規則同時檢發，可併入同一函內
處理；其方式以公文分行或刊（登）載政府公報或機關電
子公布欄。但應發布之行政規則，依前款第1目所定法規
命令之發布程序辦理。
( 三) 公告：

<!-- source-page: 15 -->
## 來源第 15 頁

文書處理手冊
１、公告之結構分為「主旨」、「依據」、「公告事項」（或
說明）3段，段名之上不冠數字。
２、公告分段要領：
(１) 「主旨」應扼要敘述，公告之目的及要求，其文字緊接
段名冒號之右書寫。公告刊載時，得用較大字體簡明標
示公告之目的，不署機關首長職銜、姓名，刊（登）載
於政府公報、其他出版品或電子公布欄之公告，免蓋用
印信、免署機關首長職銜、姓名。
(２) 「依據」應將公告事件之原由敘明，引據有關法規及條
文名稱或機關來函，非必要不敘來文日期、字號。有2
項以上「依據」者，每項應冠數字，並分項條列，另列
縮格書寫。
(３) 「公告事項」（或說明）有2項以上者，每項應冠數字
並分項條列，另列縮格書寫，使層次分明，清晰醒目。
公告內容僅就「主旨」補充說明事實經過或理由者，改
用「說明」為段名。公告如另有附件、附表、簡章、簡
則等文件時，僅註明參閱「某某文件」，公告事項內不
必重複敘述。
３、一般工程招標或標購物品等公告，得用定型化格式處理，
免用3段式。
４、公告得張貼於機關之公布欄、電子公布欄，或其他足以使
公眾得知之方式廣為宣布。如需他機關處理者，得另行檢
送。
( 四) 其他公文：
１、書函之結構及文字用語比照「函」之規定。

<!-- source-page: 16 -->
## 來源第 16 頁

貳、公文製作
２、定型化表單之格式由各機關自行訂定。
十八、公文用語規定如下：
( 一) 期望、目的及准駁用語，得視需要酌用「請」、「希」、「查
照」、「鑒核」或「核示」、「備查」、「照辦」、「辦
理見復」、「轉行照辦」、「應予照准」、「未便照准」等。
( 二) 准駁性、建議性、採擇性、判斷性之公文用語，必須明確肯
定。
( 三) 直接稱謂用語：
１、有隸屬關係之機關：上級對下級稱「貴」；下級對上級稱
「鈞」；自稱「本」。
２、對無隸屬關係之機關：上級稱「大」；平行稱「貴」；自
稱「本」。
３、對機關首長間：上級對下級稱「貴」；自稱「本」；下級
對上級稱「鈞長」，自稱「本」。
４、機關（或首長）對屬員稱「臺端」。
５、機關對人民稱「先生」、「女士」或通稱「君」、「臺
端」；對團體稱「貴」，自稱「本」。
６、行文數機關或單位時，如於文內同時提及，可通稱為「貴
機關」或「貴單位」。
( 四) 間接稱謂用語：
１、對機關、團體稱「全銜」或「簡銜」，如一再提及，必要
時得稱「該」；對職員稱「職銜」。
２、對個人一律稱「先生」、「女士」或「君」。
十九、簽、稿之撰擬說明如下：
( 一) 簽稿之一般原則：

<!-- source-page: 21 -->
## 來源第 21 頁

文書處理手冊
明登載期限，超過期限者，應自電子公布欄專區移除。
( 十二) 各機關對於全國政府機關電子公布欄所登載之資訊，應視
內容性質自行下載使用並為必要之處理。收文方對發文方
告知登載電子公布欄之訊息，應依其訊息擷取相關資料，
並為妥適處理。
( 十三) 人民、法人或其他非法人團體於參加政府機關公文電子交
換作業時，應符合機關公文電子交換作業辦法、「文書
及檔案管理電腦化作業規範」及相關規定。
二十一、文書處理流程圖示如下：

<!-- source-page: 22 -->
## 來源第 22 頁

參、處理程序
收文
提陳
創簽、稿
來文
交辦
(主動辦理)
會辦
會辦
分文
(
簽
)
(
以
稿
代
簽
)
擬辦
擬稿
核稿
判行
繕印
校對
用印
發文
歸檔
退稿
陳核
批示
(1)
(1)
(2)
(3)
(4)
(5)
(6)
(7)
(8)
(9)
(2)
(3)
(4)
(5)
(6)
(7)
(8)
(9)
(10)
(11)
(12)
(13)
(
簽
稿
併
陳
)
(
存
查
︑
簽
結
文
件
)

<!-- source-page: 23 -->
## 來源第 23 頁

文書處理手冊
肆、收文處理
二十二、簽收應注意事項如下：
( 一) 外收發人員收到公文或函電，除普通郵遞信件外，應先將送
件人所持之送文簿或清單逐一查對點收，並就原簿、單，
註明收到時間蓋戳退還；如無送文簿、單，應填給送件回單。
機關如未設外收發單位者，應指定專人辦理。
( 二) 外收發人員收到之文件應登錄於外收文簿，其係急要文件、
機密文書、電報或附有現金、票據等者，應隨收隨送總收文
人員，其餘普通文件應依性質定時彙送。文件封套上指定
收件人姓名者，應另用送文簿登錄，並比照上述文件性質，
隨時或按時送達。
( 三) 來人持同文件須面洽者，應先以電話與承辦單位接洽，如有
必要再引至承辦單位，其所持文件應請承辦單位補辦收文
手續。
( 四) 收件應注意封口是否完整，如有破損或拆閱痕跡，應當面會
同送件人於送文簿、單上，註明退還或拒收。
( 五) 電子交換收文人員應注意傳遞交換之電子文件、儲存電子
檔、確認發文單位，及檢查附件與文件有否疏漏或被竄改。
二十三、拆驗應注意事項如下：
( 一) 總收文人員收到文件拆封後，除無須登錄者外，如為機密文
書或書明親啟字樣之文件，應於登錄後，送由機關首長指
定之機密文書處理人員或收件人收拆；如為普通文件，應
即點驗來文及附件名稱、數量是否相符，如有錯誤或短缺，
除將原封套保留註明外，應以電話或書面向原發文機關查

<!-- source-page: 24 -->
## 來源第 24 頁

肆、收文處理
詢。
( 二) 應檢視文內之發文日期與送達日期或封套郵戳日期是否相
稱，如相隔時日較長時，應在文面註明收到日期。
( 三) 公文附件如屬現金、有價證券、貴重或大宗物品，應先送出
納單位或承辦單位點收保管，並於文內附件右側簽章證明。
( 四) 附件應不與公文分離為原則，由總收文人員裝訂於文後隨文
附送；附件較多或不便裝訂者，應裝袋附於文後，並書明
○○號附件字樣。
( 五) 附件未到而公文先到者，應俟附件到齊後再分辦；公文如為
急要文件，可先送承辦單位簽辦，其附件如逾正常時間未
寄到時，應速洽詢。
( 六) 來文如屬訴願案、訴訟案、人民陳情案或申請案等，且有封
套者，其封套應釘附於文後，以備查考；郵寄公文之封套
所貼郵票，不得剪除。
( 七) 來文如有誤投，應退還原發文機關；其有時間性者得代為轉
送，並通知原發文機關。
( 八) 機密文書經機關首長指定之處理人員拆封後，如須送總收文
人員編號、登錄者，應在原封套加註「本件陳奉親拆」或「本
件由○○○單位拆封」，以資識別。
二十四、分文應注意事項如下：
( 一) 總收文人員收到來文經拆驗後，應彙送分文人員辦理分文。
如係電子交換、傳真、電報或外文文電，應按程序收文分
辦。
( 二) 分文人員應視公文之時間性、重要性，依本機關之組織與職
掌，認定承辦單位並由各機關規定適當位置加蓋單位戳後，

<!-- source-page: 25 -->
## 來源第 25 頁

文書處理手冊
依序迅確分辦；對來文未區分等級而認定內容確係急要者，
應加蓋戳記，以提高承辦人員之注意。
( 三) 來文內容涉及2 個單位以上者，應以來文所敘業務較多或首
項業務之主辦單位為主辦單位，於收辦後再行會辦或協調
分辦。
( 四) 來文屬急要文件或案情重大者，應先提陳核閱，然後再照批
示分送承辦單位，如認有及時分送必要者，應同時影印分
送。
( 五) 機關首長或單位主管交下之公文，分文時應於公文上加註
「○○○交下」戳記。
二十五、編號、登錄應注意事項如下：
( 一) 來文完成分文手續後即在來文正面適當位置標示收文日期及
編號，並將來文機關、文號、附件及案由摘要登錄於總收
文登記表，分送承辦單位；急要公文應提前編號登錄分送。
( 二) 總收文登記表之格式，得視機關實際之需要自行製作。
( 三) 總收文號按年順序編號，年度中間如遇機關首長更動時，其
編號仍應持續，不另更換。
( 四) 每日下班2 小時前送達總收文人員之文件，應於當日編號登
錄分送承辦單位。
( 五) 機密文書應由機關首長指定之處理人員向總收文人員洽取總
收文號填入該文件，並在總收文登記表案由欄內註明密不
錄由，或以代碼或代名表示。
( 六) 承辦單位因故遺失業經收文編號之公文，經原發文機關補發
後要求補辦收文手續時，仍應沿用原收文日期及原收文號。
( 七) 電子交換收文人員於檢視來文無誤後，應收文登錄，並將相

<!-- source-page: 26 -->
## 來源第 26 頁

肆、收文處理
關電子檔與收文號連結。
二十六、傳遞應注意事項如下：
( 一) 在機關內傳遞屬於絕對機密、極機密文件、急要文件或附有
大量現金、高額有價證券及貴重物品之公文，應由承辦人
員親自持送。
( 二) 內部傳遞文件以下列各種為限：
１、各機關本於職權所訂定之內部文件。
２、文書單位收受之外來文件。
３、各主辦單位間會辦之文件。
４、經辦結外發之文件。
５、機關首長交辦之文件。
( 三) 文件之遞送除急要文件應隨到隨送外，其餘文件以每日上下
午分批遞送為原則。
二十七、單位收發應注意事項如下：
( 一) 各機關內部單位應視業務需要，指定專人擔任單位收發，並
應與文書主管單位及公文稽催單位保持密切聯繫，單位收
發以設置1 級為限。
( 二) 單位收發人員收到文書主管單位送來之文件，經點收並登錄
後，立即送請主管（或副主管）批示或依其授權分送承辦
人員。
( 三) 承辦單位收受之文件，認為非屬本單位承辦者，應敘明理由
經單位主管（或副主管）核閱後，即時由單位收發退回分
文人員改分，或逕行移送其他單位承辦並通知分文人員；
受移單位如有意見，應即簽明理由陳請首長或其指定專人
協調判定，不得再行移還，以免輾轉延誤。

<!-- source-page: 27 -->
## 來源第 27 頁

文書處理手冊
( 四) 未經文書單位收文之文件，應登錄送由文書主管單位補辦收
文登錄手續。
( 五) 會辦之文件，受會單位應依限辦理，並依收發文程序辦理。
( 六) 經發文或核定存查、簽結之文件，應銷號。
伍、文書核擬
二十八、擬辦文書應注意事項如下：
( 一) 對於單位收發送交之文書，或根據工作分配須辦理者，承辦
人員應即行擬辦，並將辦理情形登錄於公文電腦系統或記
載於公文登記簿，以備查詢。
( 二) 機關首長或單位主管對主管業務認有辦理文書之必要者，得
以手諭或口頭指定承辦人員擬辦。
( 三) 負責主辦某項業務之人員，對其職責範圍內之事件，認為必
須以文書表示意見或查詢事項時，得自行擬辦。
( 四) 承辦人員對於文書之擬辦，應查明全案經過，依據法令作切
實簡明之簽註。依法令規定必須先經會議決定者，應按規定
提會處理。法令已有明文規定者，依規定擬稿送核，無法
令規定而有慣例者依慣例。適用法令時，依法律優於命令、
後法優於前法、特別法優於普通法、後令優於前令及下級
機關之命令不得牴觸上級機關之命令等原則處理。
( 五) 處理案件，須先經查詢、統計、核算、考驗、籌備、設計等
手續者，應先完成此項手續，如非短時間所能完成時，宜
先將原由向對方說明。
( 六) 承辦人員對本案原有文卷或有關資料，應詳予查閱，以為擬

<!-- source-page: 28 -->
## 來源第 28 頁

伍、文書核擬
辦處理之依據或參考。此項文卷或資料，必要時應摘要附
送主管，作為核決之參考。
( 七) 簽具意見，應力求簡明具體，不得模稜兩可，或晦澀不清，
尤應避免未擬意見而僅用「陳核」或「請示」等字樣。
( 八) 重要或特殊案件，承辦人員不能擬具處理意見時，應敘明案
情簽請核示或當面請示後，再行簽辦。
( 九) 無須答復或辦理之普通文件，得視必要敘明案情簽請存查。
( 十) 承辦人員擬辦案件，應依輕重緩急，急要者提前擬辦，其他
亦應依序辦理，並均於規定時限完成，不得積壓。
( 十一)  承辦人員對於來文或簽擬意見，如情節較繁或文字較長
者，宜摘提要點，或於適當處作必要之註記，以利核閱。
( 十二)  承辦人員對於來文之附件，有抽存待辦之必要者，應於
來文上書明「附件抽存待辦」字樣，並簽名或蓋章，附
件除書籍等另有指定單位保管者外，應於辦畢後歸檔。
二十九、須先協調會商之文書，應注意事項如下：
( 一) 凡案件與其他機關或單位之業務有關者，應儘量會商。
( 二) 會商方式，應依問題之繁簡難易及案件之輕重緩急，於下列
方式斟酌選用之：
１、以電話、電子傳遞、面洽等方式商詢，必要時並記錄備
查。
２、以簽稿送會有關單位。其送會單位較多者，宜採用簽稿會
核單（格式如附件4），並視案情需要決定採順會或並會
方式，會銜公文採用會銜公文會辦單（格式如附件5）。
３、提例會討論。
４、約集有關單位人員定期舉行會議商討。

<!-- source-page: 29 -->
## 來源第 29 頁

文書處理手冊
５、臨時約集有關人員小組會商。
６、自行持稿送會。
７、以書函洽商（書函作法舉例見附錄5）。
( 三) 組織單位較多之機關，應定期舉行會報，涉及2 個單位以上
需會商之案件，可在會報中提出，經決定作成紀錄後，辦
稿時註明「已提○年○月○日會報決定」，不再一一送會。
三十、陳核應注意事項如下：
( 一) 文件經承辦人員擬辦後，應視其性質，依第37 點規定使用
公文夾遞送；如與其他單位有關者並應先行會商或送會。
( 二) 文書之核決，於稿面適當位置簽名或蓋章辦理，其權責區分
如下：
１、初核者係承辦人員之直接主管。
２、覆核者係承辦人員直接主管之上級核稿者。
３、會核者係與本案有關之主管人員（如無必要則免送
會）。
４、決定者係依分層負責規定之最後決定人。
( 三) 承辦人員對於承辦文件如未簽擬意見，應交還重擬，再行陳
核。
( 四) 承辦人員擬有2 種以上意見備供採擇者，主管或首長應明確
擇定1 種或另批處理方式，不可作模稜兩可之批示。
三十一、承辦人員於辦稿時，請參考範例（見附錄5），分別填列
下列各點：
( 一) 「文別」：按照公文程式條例之類別及有關規定填列。
( 二) 「速別」：係指希望受文機關辦理之速別。應確實考量案件
性質，填列「最速件」、「速件」或「普通件」。如為限

<!-- source-page: 30 -->
## 來源第 30 頁

伍、文書核擬
期公文，則不必填列。
( 三) 「密等及解密條件或保密期限」：填「絕對機密」、「極機
密」、「機密」、「密」，解密條件或保密期限於其後以
括弧註記。如非機密文書，則不必填列。
( 四) 「附件」：請註明內容名稱、媒體型式、數量及其他有關字
樣。
( 五) 「正本」或「副本」：分別逐一書明全銜，或以明確之總稱
概括表示；其地址非眾所周知者，請註明。機關內部得以
加發「抄本（件）」之方式處理。
( 六) 「承辦單位」：於稿面適當位置註明承辦單位之名稱。
( 七) 「承辦人員」：由承辦人員於稿面適當位置簽名或蓋章，並
註明辦稿之年月日及時間。
( 八) 「公文文號」：於稿面適當位置列明「公文文號」，如數件
併辦者，應將各件之公文文號一併填入。
( 九) 「檔號」及「保存年限」：於稿面適當位置列明，並依相關
檔案法規之規定填列。
( 十) 下列特殊處理事項，由承辦人員斟酌情形，於稿面適當處予
以註明：
１、刊（登）載政府公報、出版品或電子公布欄。
２、出版品或公告，註明出版品名稱、位置、字體大小、日期
或揭示地點。
３、有時間性之文件，指明繕印發出或送達時間。
４、會銜稿件，書明各會銜機關抽存之份數。
５、發後補判或先發後會之註明。
６、指定公文收受人員或拆封之人員。

<!-- source-page: 31 -->
## 來源第 31 頁

文書處理手冊
７、為提升公務溝通效率，承辦人員得於稿面適當位置述明聯
絡方式。
８、其他。
( 十一) 承辦人員辦稿時，處理附件之注意事項：
１、附件請檢點清楚，隨稿附送。
２、附件有2種以上時，請分別標以附件1、附件2、………。
３、附件除附卷者外，如係隨文附送，辦稿時，用「檢送」、
「檢附」等字樣。
４、如需以原本發出，而原本僅1份時，請註明：「原本隨文
發出，並影印存卷」。
５、如需以電子文件、抄本或影印本發出，辦稿時請書「附電
子檔」、「抄送」或「檢送○○影印本」等字樣，並註明
「原本存卷，另以電子檔、抄本或影印本發出」。
６、發文附件宜儘量用電子文件。
７、附件如不及或不能隨稿附送時，請註明「封發時，附件請
向承辦人員或某某洽取」字樣。
８、附件除隨文發出外，如尚有需要時，請註明「附件請另繕
○○份，送○○○」。
９、有時間性之公文，其附件不及隨文送出者，請註明「文先
發，附件另送」，並與發文單位聯繫，洽知發文號碼，備
於補送附件時註明。
( 十二) 承辦人員其他注意事項：
１、緊急事項請先以電話洽辦，隨即補具公文。
２、各機關如有請示案件，按其性質請業務相關單位研提意
見。

<!-- source-page: 32 -->
## 來源第 32 頁

伍、文書核擬
３、簽稿送請核判如須附送參考資料或檔案且數量較多時，除
標明附件號數外，並將重要處斜摺，露出上端或加籤條，
以利查閱。
４、公文書或附件如係屬發文通報周知或需要收文機關轉發
者，以登載於電子公布欄為原則，附件以電子文件方式處
理，避免層層轉送。
５、登載於電子公布欄之資訊，如對某些特定對象有所影響，
或需其有所作為者，可另以書函或結合電子目錄服務之電
子郵遞方式，告知上述訊息，以利其配合辦理。訊息中需
明確告知登載之位址及內容概要。
６、承辦人員對適宜對外宣告之公文或其相關附件資料，應依
各機關網站管理方式辦理。
７、來文內有極顯明之錯誤字句，應電洽改正，或於抄發時在
文旁改正，如摘敘入稿，則請逕行改正或避免錯誤之字
句。
三十二、核稿應注意事項如下：
( 一) 核稿人員對案情不甚明瞭時，可隨時洽詢承辦人員，或以電
話詢問，避免用簽條往返，以節省時間及手續。
( 二) 核稿時如有修改，應注意勿將原來之字句塗抹，僅加勾勒，
從旁添註，對於文稿之機密性、時間性、重要性或重要關
鍵文字，認為不當而更改時必須簽章，以示負責。
( 三) 上級主管對於下級簽擬或經辦之稿件，認為不當者，應就原
稿批示或更改，不宜輕易發回重擬。
三十三、會稿應注意事項如下：
( 一) 凡先簽後稿之案件已於擬辦時會核者，如稿內所敘與會核時

<!-- source-page: 33 -->
## 來源第 33 頁

文書處理手冊
並無出入，應不再送會，以節省時間及手續。
( 二) 各單位於其他單位送會之簽稿，如有意見應即提出，如未提
出意見，一經會簽，即認為同意，應共同負責。
( 三) 會稿單位對於文稿有不同意見時，原則由主辦單位綜合修改
後，再送決定。
( 四) 非政策性之緊急文稿，為爭取時效，得先發後會。
三十四、閱稿應注意事項如下：
( 一) 簽稿是否相符。
( 二) 前後案情是否連貫。
( 三) 有關單位已否會洽。
( 四) 程式、數字、名稱、標點符號及引用法規條文等是否正確。
( 五) 文字是否通順。
( 六) 措詞是否恰當。
( 七) 有無錯別字。
( 八) 對於文稿內容如有不同意見，應洽商主管單位或承辦人員改
定，或加簽陳請長官核示，不宜逕行批改。
三十五、判行應注意事項如下：
( 一) 文稿之判行按分層負責之規定辦理。
( 二) 宜注意每一文稿之內容，各單位間文稿有無矛盾、重複或不
符等情形。
( 三) 對陳判之文稿，應明確批示。同意發文，批示「發」；認為
無繕發必要尚須考慮者，宜作「不發」或「緩發」之批示。
( 四) 重要文稿之陳判，應由主辦人員或單位主管親自遞送。
( 五) 決行時，如有疑義，應即召集承辦人員及核稿人員研議，即
時決定明確批示。

<!-- source-page: 34 -->
## 來源第 34 頁

伍、文書核擬
三十六、回稿、清稿應注意事項如下：
( 一) 稿件於送會或陳判過程中，如改動較多或較為重大，或有其
他原因者，會核或核決人員宜將稿件退回原承辦人員閱後，
再行送繕。
( 二) 文稿增刪修改過多者，應送還原承辦人員清稿。清稿後應將
原稿附於清稿之後，再陳核判。其已會核會簽者，不必再
會核會簽。
三十七、使用公文夾應注意事項如下：
( 一) 文書之陳核、會簽（核）、陳判等過程中，均應使用公文夾
（格式如附件6），並以公文夾顏色做為機關內部傳送速度
之區分。
( 二) 公文夾用較厚且較堅韌之紙張印製，機密文書應用特製之保
密封套。
( 三) 公文夾之正面標明承辦人員之單位。
( 四) 公文夾區分如下，各機關並得視實際需要自行訂定：
１、最速件用紅色。
２、速件用藍色。
３、普通件用白色。
４、機密文書用黃色或特製之保密封套。
( 五) 公文夾之應用，必須與夾內文書之性質相稱，最速件之使用
比例應予適當之控制。
( 六) 各機關公文夾之尺寸及封面格式應依下列規定辦理：
１、尺寸：公文夾未摺疊前之尺寸，以長×寬為56×40公分，
四邊留3公分由外向內摺邊，摺疊後長×寬為50×34公分
為原則。

<!-- source-page: 35 -->
## 來源第 35 頁

文書處理手冊
２、封面格式：公文夾正中間標明「（機關）公文夾」，中間
下方標示「承辦單位」，左上角預留透明可插式空間，以
標示會核單位或視需要加註其他例如「提前核閱」或「即
刻繕發」等訊息，如標明「速別」者，所標明之「速別」
須與公文夾顏色規定相符。
陸、發文處理
三十八、繕印應注意事項如下：
( 一) 各機關文書單位之分繕人員收到判行待發之文稿，應注意稿
件之緩急並詳閱文稿上之批註後登錄交繕。
( 二) 分繕人員收到待發之文稿如認為所註明發出之期限急迫，預
計無法依限辦妥者，應向承辦單位洽商改訂，並在稿面註
明，以明責任。
( 三) 凡機密性及重要性之文稿，應指定專人負責繕印。
( 四) 分配繕印之文件，應以當日繕印竣事為原則。
( 五) 繕印人員對交繕之文稿，如認其不合程式或發現原稿有錯誤
或可疑之處時，應先請示主管或向承辦人員查詢洽請改正
後再行繕印。
( 六) 各機關對外行文，應一律使用統一規格之公文紙（格式如附
件7），其版面包括字型、字體大小及行距等，得參考「政
府文書格式參考規範」辦理。
( 七) 繕印人員對文件內之金額、數字、人名、地名、日期或較重
要之辭句不得因繕打錯誤而任意添註、塗改及挖補。
( 八) 繕印文件宜力求避免獨字成行，獨行成頁。遇有畸零字數或

<!-- source-page: 36 -->
## 來源第 36 頁

陸、發文處理
單行時，宜儘可能緊湊。
( 九) 繕印公文遇有未編訂發文字號之文稿，儘量先提取發文字
號。
( 十) 繕印人員遇行文單位兼有電子交換及非電子交換之文稿時，
均應送請校對。
三十九、校對應注意事項如下：
( 一) 公文繕印完畢後應由校對人員負責校對，校對人員應注意繕
印公文之格式、內容、標點符號與原稿是否相符。
( 二) 機密及重要文件，應指定專人負責校對。
( 三) 校對人員發現繕印之文件有錯誤時，應退回改正；不影響全
文意旨者，得於改正後在改正處加蓋校對章；其電子檔須
一併改正。
( 四) 校對人員如發現原稿有疑義，或有明顯誤漏之處，或機密文
書未註記解密條件或保密期限者，應洽承辦人員予以改正；
文內之有關數字、人名、地名及時間等應特加注意校對。
( 五) 公文校對完畢，應先檢查受文單位是否相符及附件是否齊全
後，於原稿註記校對人員章，並於登錄後送監印人員蓋印。
( 六) 重要公文及重要法案經校對人員校對後，宜送請承辦人員複
校後再送發。
( 七) 校對人員遇行文單位兼有電子交換及非電子交換之文稿時，
應於校對無誤後，將非電子交換公文附於文稿內，循發文
程序作業。
四十、蓋印及簽署應注意事項如下：
( 一) 各機關任何文件，非經機關首長或依分層負責規定授權各層
主管判發者，不得蓋用印信。

<!-- source-page: 45 -->
## 來源第 45 頁

文書處理手冊
( 六) 已抄送副本之機關單位，如其後續來文，內容已在前送副本
中列明者，不必答復。
捌、文書保密
四十八、機密文書區分為國家機密文書及一般公務機密文書。
各機關處理國家機密文書，依國家機密保護法及其他相關
法規辦理；法規未規定者，依本手冊辦理。
各機關處理一般公務機密文書，除依法規外，依本手冊辦
理。
四十九、一般公務機密，指本機關持有或保管之資訊，除國家機密
外，依法律或法律具體明確授權之法規命令有保密義務
者。
五十、國家機密文書區分為「絕對機密」、「極機密」、「機密」；
一般公務機密文書列為「密」等級。
機密文書與非機密文書或國家機密文書與一般公務機密文書
合併處理時，以其中機密文書最高之等級為機密等級。
五十一、各機關就其主管業務核定一般公務機密文書，應依法律或
法律具體明確授權之法規命令為之。
五十二、核定一般公務機密文書時，應依所據保密之法律或法規命
令併予核定其保密期限或解密條件。
前項所據保密法律或法規命令未明定一般公務機密之保密
期限或解密條件時，應衡量該法律或法規命令所定保密事
項涉及之保護法益核定之。
五十三、委託其他公民營機構或個人研究、設計、發展、試驗、採

<!-- source-page: 46 -->
## 來源第 46 頁

捌、文書保密
購、生產、營繕、銷售或保管文件，涉及機密事項，其文
書處理規定如下：
( 一) 各機關人員於其職掌或業務範圍內，以契約委託其他公民營
機構（廠商）或個人產製之機密文書，應要求受託者先行採
取保密措施，並送交委託單位，由權責長官核定機密等級、
保密期限或解密條件，並通知受託者。
( 二) 因委託契約需要，須提供受託者機密文書時，應繕造清冊送
交受託者專人執據簽收；並得檢查該機密文書之管理及運
用情形，以保障機密文書不遭轉用或洩漏。
( 三) 為使受託者瞭解並配合採取保密措施，委託單位應要求簽訂
「保密契約」或於主契約中規範「保密義務條款」，明定
業經標示為機密文書者，縱使契約終止或解除，非經解密，
受託者仍應採取保密措施。
五十四、各機關應指定專責人員負責辦理機密文書拆封、分文、繕
校、蓋印、封發等事項。
五十五、機密文書之簽擬、陳核（判），應由業務主管或其指定之
人員處理，並減少處理人員層級及程序。
五十六、各機關處理非機密文書，認於內部行政流程有保密必要，
得於陳核（判）過程中，比照機密文書採取適當保護措施。
五十七、一般公務機密文書之知悉、持有、使用或複製，除辦理該
機密業務者外，以經單位主管以上人員同意者為限。
前項單位主管以上人員，於有下列情形之一者，得不同意：
( 一) 有事實足認有洩密之虞。
( 二) 無知悉、持有、使用或複製前項文書之必要。
五十八、處理機密文書應注意事項如下：

<!-- source-page: 47 -->
## 來源第 47 頁

文書處理手冊
( 一) 收受機密文書時，應先詳細檢查封口有無異狀後，並依內封
套記載情形完成登錄，受文者為機關或機關首長者，應送
機關首長或其指定人員啟封；受文者為其他人員者，逕送
各該人員本人啟封；另啟封人員，應核對其內容及附件。
( 二) 機密文書之收發處理，以專設文簿或電子檔登記為原則，並
加註機密等級。如採混合方式，登註資料不得顯示機密之
名稱或內容。
( 三) 機密文書用印時，屬國家機密者，由承辦人員持往辦理。監
印人員僅憑主管簽署用印，不得閱覽其內容。屬一般公務
機密者，得由繕校人員持往辦理。
( 四) 「絕對機密」、「極機密」文書之封發，由承辦人員監督辦
理。「機密」、「密」則由指定之繕校、收發人員辦理。
( 五) 使用電腦設備處理機密文書時，對於簽入資訊系統所需之帳
號及密碼應建立安全管理機制。
五十九、機密文書保密期限或解密條件之標示，應具體明確，以括
弧標示於機密等級之右；其標示內容如下：
( 一) 本件至某年某月某日解密。
( 二) 本件於公布時解密。
( 三) 其他（其他特別條件或另行檢討後辦理解密）。
一般公務機密文書機密等級標示位置，比照國家機密保護
法施行細則第17 條第1 項規定辦理。
六十、核定之機密文書屬彙編性質者，應於文書首頁說明保密要求
事項。
六十一、機密文書之傳遞方式如下：
( 一) 分文（交辦）、陳核（判）、送會、送繕、退稿、歸檔等流

<!-- source-page: 48 -->
## 來源第 48 頁

捌、文書保密
程，除「絕對機密」及「極機密」應由承辦人員親自持送外，
其餘非由承辦人員傳遞時，應密封交遞。傳送一般公務機
密文書應交指定專責人員或承辦人員親自簽收。
( 二) 在機關外傳遞，屬「絕對機密」或「極機密」者，由承辦人
員或指定人員傳遞，必要時得派武裝人員或便衣人員護送。
屬「機密」者，由承辦人員或指定人員傳遞，或以外交郵
袋或雙掛號函件傳遞。屬「密」者，應密封後按一般人工
傳遞方式辦理。
( 三) 以電子通信工具傳遞機密文書者，應以加裝政府權責主管機
關核發或認可之通信、資訊保密裝備或加密技術傳遞。
六十二、機密文書對外發文時，應封裝於雙封套內，封套之紙質，
須不能透視且不易破裂。內封套左上角加蓋機密等級，並
加密封，封口及接縫處須加貼薄棉紙或膠帶並加蓋「密」
字戳記；外封套不得標示機密等級或其他足以顯示內容之
註記。
體積及數量龐大之機密文件，無法以前述方式封裝者，應
作適當之掩護措施。
六十三、辦理機密文書之簽擬稿、繕印打字時之廢件，或誤繕誤印
之廢紙及複寫紙等，應由承辦人員即時銷毀。
六十四、機密文書如非必要，應減少使用副本或抄本（件）。
六十五、機密文書保管應注意事項如下：
( 一) 機密文書應保存於辦公處所；其有攜離必要者，須經機關首
長或其授權之主管人員核准。
( 二) 機密文書應存放於保險箱或其他具安全防護功能之金屬箱
櫃，並裝置密鎖。

<!-- source-page: 49 -->
## 來源第 49 頁

文書處理手冊
( 三) 保管機密文書人員調離職務時，應將所保管之機密文書，逐
項列冊點交機關首長指定之人員或檔案管理單位主管。
( 四) 各機關對於機密文書之處理，應指定專人會同檔案、資訊、
通信、政風等業務承辦人員，實施查核。
( 五) 承辦人員發現承辦或保管之機密文書已洩漏、遺失或判斷可
能洩漏、遺失時，應即報告所屬主管查明處理。
六十六、會議使用之一般公務機密文書資料應編號分發，會議結束
當場收回；與會人員須留用時，應經主席核准及辦理簽收。
六十七、處理文書機密等級之變更或解密，其權責劃分如下：
( 一) 機密等級變更或解密，由承辦人員辦理。
( 二) 國家機密之變更或解密，依國家機密保護法第10 條第1 項
規定為之。
( 三) 一般公務機密文書，由原核定機關權責主管核定之。
( 四) 機密文書原核定機關因組織裁併或職掌調整，致該機密事項
非其管轄者，相關保護作業由承受其業務之機關辦理；無承
受業務機關者，由原核定機關之上級機關或主管機關為之。
( 五) 國家機密保護法施行前核定為「密」等級文書且未標示保密
期限或解密條件，如具下列情形之一者，得由各受文機關
檔案管理單位會商業務承辦單位簽陳核定後逕行註銷機密
等級：
１、受文機關建議原核定機關辦理機密等級變更或解密，原核
定機關未予處理，致機密等級無法變更或註銷。
２、未能確認機密文書原核定機關、業務承受機關或原核定機
關之上級機關或主管機關。
六十八、機密文書機密等級之變更及解密程序規定如下：

<!-- source-page: 50 -->
## 來源第 50 頁

捌、文書保密
( 一) 原核定機關承辦人員應依據檔案管理單位定期清查機密檔案
之通知或依其他機關來文建議，將原案卷調出審查。
( 二) 原核定機關經檢討機密文書需變更機密等級或已無繼續保密
必要時，應填具「機密文書機密等級變更或註銷處理意見
表」（格式如附件9）及「機密文書機密等級變更或註銷通
知單」（作法舉例見附錄5），陳奉核定後，通知前曾受領
該機密文件之受文機關依規定辦理機密等級變更或註銷程
序。
( 三) 原受文機關經主動檢討機密文書需變更機密等級或已無繼續
保密必要時，應填具「機密文書機密等級變更或註銷建議
單」（作法舉例見附錄5），陳奉核定後，建議原核定機關
依規定辦理機密等級變更或註銷程序。
( 四) 原核定機關經核定或依原核定機關通知機密等級變更或註銷
者，應將原案卷封面及文件上原有機密等級之標示以雙線
劃去，並檢附已列明資料經登記人簽章之紀錄單（戳）（格
式如附件10）。機密文書符合前點第5款情形者，比照辦理。
( 五) 機密文書已標示保密期限或解密條件者，其保密期限已屆或
條件成就時，應依標示辦理變更或解密，由檔案管理單位
會商業務承辦單位依前款規定辦理。
六十九、一般保密事項規定如下：
( 一) 各機關員工對於本機關文書，除經允許公開者外，應保守機
密，不得洩漏。
( 二) 文書之處理，不得隨意散置或出示他人。
( 三) 各級人員經辦案件，無論何時，不得以職務上之秘密作私人
談話資料。

<!-- source-page: 51 -->
## 來源第 51 頁

文書處理手冊
( 四) 文書之核判、會簽、會稿時，不得假手本機關以外之人員，
亦不得交與本案有關之當事人。
( 五) 文書放置時，應置於公文夾內，以防止被他人窺視。
( 六) 下班或臨時離開辦公室時，應將公文收藏於辦公桌抽屜或公
文櫃內並即加鎖。
( 七) 職務上不應知悉或不應持有之公文資料，不得探悉或持有。
玖、文書流程管理
七十、公文處理應重視時效及品質，全面全程實施管制，促使公文
依限辦結。
公文處理之權責劃分、時限、管制、計算標準、稽催、檢核、
教育與宣導、時效統計等相關作業，除法令別有規定者外，
依「文書流程管理作業規範」辦理。
七十一、各類公文之處理時限基準如下：
( 一) 一般公文：
１、最速件：1日（但緊急公文仍須依個案需要之時限內完
成）。
２、速件：3日。
３、普通件：6日。
４、限期公文：
(１) 來文或依其他規定訂有期限之公文，應依其規定期限辦
理。
(２) 來文訂有期限者，如受文機關收文時已逾文中所訂期限
者，該文得以普通件處理時限辦理。

<!-- source-page: 52 -->
## 來源第 52 頁

玖、文書流程管理
(３) 變更來文所訂期限者，須聯繫來文機關確認。
５、涉及政策、法令或需多方會辦、分辦，且需30日以上方可
辦結之複雜案件，得申請為專案管制案件。
６、專案管制案件或其他特殊性案件之處理時限，各機關得視
事實需要自行訂定。
( 二) 立法委員質詢案件：依據立法院職權行使法及「行政院與所
屬各機關及直轄市政府辦理答復立法委員質詢案件處理原
則」規定辦理。
( 三) 監察案件：依據「監察院糾正及調查案件追蹤管制作業注意
事項」規定辦理。
( 四) 人民申請案件：應按其性質，區分類別、項目，分定處理時
限，予以管制。
( 五) 人民陳情案件：依據行政程序法第7 章、「行政院及所屬各
機關處理人民陳情案件要點」之規定辦理。
( 六) 訴願案件：應依訴願法之規定辦理。
一般公文來文速別與公文性質不符者，得經由收文單位之
主管或指定之授權人員核定後，調整來文速別。
七十二、各類公文處理時限之計算標準如下：
( 一) 公文處理時限，除限期公文、特殊性案件、專案管制案件、
監察案件、人民申請案件、訴願案件或其他依法令另有規
定者外，均不含假日。
( 二) 一般公文發文使用日數：
１、一般公文自收文次日或創稿簽陳之日起至發文日止，所需
日數扣除假日。
２、限期公文於來文所訂或規定期限內辦結，未超過6日者，

<!-- source-page: 53 -->
## 來源第 53 頁

文書處理手冊
扣除假日以實際處理日數計算，超過6日者，以6日計算；
逾越來文所訂或規定期限辦結，以實際處理日數計算。
( 三) 專案管制案件、立法委員質詢案件、監察案件、人民申請案
件、人民陳情案件、訴願案件之計算基準，於規定處理時
限內辦結者列為「依限辦結」，超過規定處理時限辦結者
列為「逾限辦結」。
( 四) 處理時限以時為計算基準者，自收文之時起算；以半日為計
算基準者，以收文次日起算，但收文當日辦結者，以半日
計算。
七十三、公文登錄、催辦及銷號規定如下：
( 一) 各機關對所收之公文，應按收文號予以登錄管制；其相關登
錄及催辦格式，由各機關視需要自行規定。
( 二) 文書單位或單位收發人員應逐日檢查公文處理紀錄，對屆辦
理期限之案件，並應提醒承辦人員並陳報單位主管；對已
逾期而未申請展期之案件，或送會逾時者，應予催辦。
( 三) 經簽擬核定之公文，應於發文或辦結後予以銷號；惟應繼續
辦理或尚未結案者，仍應繼續管制。
七十四、各機關對於文書流程管理之各項作業應確實管制。
公文管制區分為以文管制及以案管制：
( 一) 一般公文視案情、重要性採取以案管制或以文管制。
( 二) 限期案件、專案管制案件、立法委員質詢案件、監察案件、
人民申請案件、人民陳情案件、訴願案件或其他指定案件
等，原則上須以案管制。
七十五、各機關對公文處理時效，應定期檢討分析，簽報機關首長
或其授權人員核閱。

<!-- source-page: 54 -->
## 來源第 54 頁

拾、文書用具及處理標準
拾、文書用具及處理標準
七十六、各機關處理文書，應儘量採用性能及品質優良之用具，以
增進文書處理效率。
七十七、各機關印信與公文電子交換所需章戳應依印信條例、印信
製發啟用管理換發及廢舊印信繳銷辦法及機關公文電子交
換作業辦法等有關規定辦理外，其餘因處理文書需要章
戳，得依照下列規定自行刻製，分交各有關單位或人員妥
善使用之：
( 一) 條戳：木質或用橡皮刻製，以長方形為原則，用正楷或宋體
字，由左至右，刻機關（單位）全銜。於書函、開會通知單、
會勘通知單、移文單、建議單、通知單、催辦單等對外行
文時用之。
( 二) 簽字章：木質或用橡皮刻製，依機關首長、副首長及幕僚長
等之簽名由左至右刻製，對外行文時用之。
( 三) 鋼印：鋼製、圓形，由左至右，刻鑄機關全銜（並得刻鑄機
關全銜之英文名稱），其圓周直徑以不超過5 公分為限，
於職員證、證書、證券等證明文件上用之。
( 四) 校對章：用篆字、隸書或正楷刻製，由左至右，刻機關全銜
或簡稱，並加「校對章」字樣，於文書改正時用之。
( 五) 騎縫章：款式與校對章同，並加騎縫標示字樣，於公文、附
件或契約等黏連處用之。
( 六) 附件章：款式與校對章同，並加「附件章」字樣，於公文之
附件上蓋用之。
( 七) 收件章：用橡皮刻製、由左至右刻機關全銜，並加「收件章」

<!-- source-page: 56 -->
## 來源第 56 頁

附　件
附件1、○○通知單用紙格式
（機關全銜）○○通知單
（郵遞區號）
（地址）
受文者：
發文日期：
發文字號：
速別：
密等及解密條件或保密期限：
附件：
○○事由：
○○時間：
○○地點：
主持人：
聯絡人及電話：
出席者：
列席者：
副本：
備註：
（蓋條戳）
說明：
一、本格式以A4 70~80GSM (g/m2) 以上米色（白色）模造紙或再
生紙製作。
二、依據公文程式條例，如以電子交換方式行之，得不蓋用印信
或簽署。
三、各機關得依通知單性質，選用「開會」、「會勘」等名稱。
檔　　號：
保存年限：
2.5公分
2.5公分
1.5公分
1公分
裝
訂
線
2.5公分

<!-- source-page: 57 -->
## 來源第 57 頁

文書處理手冊
附件2、電話紀錄用紙格式
（全銜）公務電話紀錄
說明：
一、本格式以A4 70~80GSM (g/m2) 以上米色（白色）模造紙
或再生紙印製。
二、裝訂成冊後另將下列文字印刷於封面內頁：
( 一) 各機關間凡公務上聯繫、洽詢、通知等可以簡單正確說
明的事項，均可使用本紀錄。
( 二) 本紀錄發（受）話人認有必要時，複寫2 份，以1 份送
達受（發）話人。
( 三) 本紀錄發話、受話雙方均應附卷存檔，以供查考。
2.5公分
2.5公分
2.5公分
協調事項
發（受）話人
通話內容
發
話
人
單
位
職
稱
姓
名
受
話
人
單
位
職
稱
姓
名
通話時間
備
註
1.5公分
1公分
裝
訂
線

<!-- source-page: 58 -->
## 來源第 58 頁

附　件
附件3、分項標號書寫格式舉例
一、依據「文書處理手冊」第71點第1
項有關一般公文處理時限規定：
(一) 一般公文：
１、最速件：1日（但緊急公文
仍須依個案需要之時限內完
成）。
２、速件：3日。
３、普通件：6日。
４、限期公文：
(１) 來文或依其他規定訂有期限
之公文，應依其規定期限辦
理。
(２) 來文訂有期限者，如受文機
關收文時已逾文中所訂期限
者，該文得以普通件處理時
限辦理。
(３) 變更來文所訂期限者，須聯
繫來文機關確認。
５、涉及政策、法令或需多方會
辦、分辦，且需30日以上方可
辦結之複雜案件，得申請為專
案管制案件。
６、專案管制案件或其他特殊性案
件之處理時限，各機關得視事
實需要自行訂定。
分項標號，
應另列縮
格以全形
書寫。
“()＂以半
形為之。
阿拉伯數
字、外文
字母以及
併同於外
文中使用
之標點符
號應以半
形為之。

<!-- source-page: 59 -->
## 來源第 59 頁

文書處理手冊
附件4、簽稿會核單
（機關全銜）簽稿會核單
說明：
一、本格式以A4 70~80GSM(g/m2) 以上米色（白色）模造紙或再生
紙印製。
二、中間分隔之多少及寬窄可視需要自行調整。
三、各單位送請會核文件，除仍依照向例在簽、稿上註明：「會○○
單位」外，送會單位較多時，請填列本單，置於簽稿之上隨同附
送。
四、送會文件經會辦單位會核後，請有關承辦人員及主管人員在本單
內填列意見並簽名或蓋章。
五、本單「收會時間」欄由會辦單位填註：「會畢時間」欄由主辦單
位填註，會辦單位有2個以上時，僅填最後1個單位之會畢時間。
2.5公分
2.5公分
2.5公分
案情摘要
主辦單位
總收文號
會辦單位
會核意見及簽章
會畢時間
收會時間
1.5公分
1公分
裝
訂
線

<!-- source-page: 60 -->
## 來源第 60 頁

附　件
附件5、會銜公文會辦單
（機關全銜）會銜（文別）會辦單
說明：
一、規定事項涉及2以上機關權責之法規命令，其報院發布及
送立法院查照，主辦機關均應與有關機關會銜辦理，列銜
次序以主辦機關在前，會辦機關在後。
二、2以上機關會銜發布法規命令，由主辦機關依會銜機關多
寡，擬妥同式發布令有關函稿所需份數，於判行後，備函
送受會機關判行，並由最後受會機關按發文所需份數繕
印、填註發文字號（不填發文日期）用印依會稿順序，逆
退其他受會機關填註發文字號（不填發文日期）用印，依
序退由主辦機關用印並填註發文日期、文號封發，並將原
稿1份分送受會機關存檔。
三、本格式以A4 70~80GSM(g/m2) 以上米色（白色）模造紙
或再生紙印製。
四、各機關得視會銜機關之多寡自行調整印製。
2.5公分
2.5公分
2.5公分
機關
類別
主辦機關
會辦機關
會辦機關
機關名稱
收
發
文
日
期
及
字
號
承
辦
會
辦
審
核
決
行
1.5公分
1公分
裝
訂
線
主辦單位：

AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_TESTS_FIXTURES_RECHECK_HANDBOOK_NEW_MD_7EEAAFE5D0

# doc-to-md/scripts/tests/fixtures/recheck-handbook-old.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/doc-to-md/scripts/tests/fixtures/recheck-handbook-old.md")"
cat > "{{SYNC_ROOT}}/skills/doc-to-md/scripts/tests/fixtures/recheck-handbook-old.md" <<'AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_TESTS_FIXTURES_RECHECK_HANDBOOK_OLD_MD_F2B40A001D'
---
title: "wenshu-1120608"
author: "Unknown"
source: "wenshu-1120608.pdf"
format: PDF
pages: 83
converted_at: "2027-01-01 19:15"
output_mode: combined
layout: page-adjacent
visual_items: 0
---

# wenshu-1120608

> 圖像以「來源頁文字之後」的頁面相鄰方式排列，並非依 PDF 座標定位。

<!-- source-page: 1 -->
## 來源第 1 頁


修正文書處理手冊
中華民國74年12月24日
行政院臺74文字第23076號函修正附件13
中華民國78年9月27日
行政院臺78秘字第25146號函修正三十四之(六)
中華民國78年12月1日
行政院臺78秘字第30177號函修正二十三之(二)之１
中華民國79年11月2日
行政院臺79秘字第31735號函修正附件13、14
中華民國82年8月6日
行政院臺82秘字第2831號函修正八十四暨附件2、3、4、7、8、10、11、12、15、16、17、 18、20、21、22
中華民國87年3月26日
行政院臺87秘字第12598號函修正文書處理部分
中華民國89年8月16日
行政院臺89秘字第24413號函修正文書處理部分
中華民國90年2月13日
行政院臺90秘字第008871號函修正八十一
中華民國93年1月8日
行政院院臺秘字第0930080052-C號函修正文書處理部分
中華民國93年6月29日
行政院院臺秘字第0930086517號函修正文書處理部分
中華民國93年12月1日
行政院院臺秘字第0930091795號函修正文書處理部分
中華民國99年1月22日
行政院院臺秘字第0990091522號函修正
中華民國104年4月28日
行政院院臺綜字第1040130453號函修正
中華民國108年11月25日
行政院院臺綜字第1080195360號函修正文書保密部分
中華民國112年6月8日
行政院院臺綜字第1125010368號函修正

壹、總述
一、本手冊所稱文書，指處理公務或與公務有關，不論其形式或性質如
何之一切資料。凡機關與機關或機關與人民往來之公文書，機關內
部通行之文書，以及公文以外之文書而與公務有關者，均包括在內。
二、文書製作應採由左至右之橫行格式。
三、檢察機關之起訴書、行政機關之訴願決定書、外交機關之對外文書
、僑務機關與海外僑胞、僑團間往來之文書、軍事機關部隊有關作

<!-- source-page: 2 -->
## 來源第 2 頁


戰及情報所需之特定文書或其他適用特定業務性質之文書等，除法
律別有規定者外，均得依據需要自行規定其文書之格式，並應遵守
由左至右之橫行格式原則。
四、本手冊所稱文書處理，指文書自收文、創簽稿起至存查、簽結、發
文、歸檔止之全部流程，分為下列步驟：
（一）收文處理：簽收、拆驗、分文、編號、登錄、傳遞。
（二）文件簽辦：擬辦、送會、陳核、核定。
（三）文稿擬判：擬稿、會稿、核稿、判行。
（四）發文處理：繕印、校對、蓋印及簽署、編號、登錄、封發、送
達。
（五）歸檔處理：依檔案法及其相關規定辦理。
五、機關公文以電子交換行之者，其交換機制、收發文處理程序及應注
意事項，電子認證及中文碼傳送原則等，依機關公文電子交換作業
辦法及「文書及檔案管理電腦化作業規範」辦理。
六、機關公文以電子文件處理者，其資訊安全管理措施，應依資通安全
管理法與其子法及「公文電子交換系統資訊安全管理規範」等安全
規範辦理。各機關如有其他特殊需求，得依需要自行訂定相關規範。
七、機關對人民、法人或其他非法人團體之文書以電子交換行之者，應
依機關公文傳真作業辦法及機關公文電子交換作業辦法辦理。
八、機關公文得採線上簽核，將公文之處理以電子方式在安全之網路作
業環境下，採用電子認證、權限控管或其他安全管制措施並在確保
電子文件之可認證性下，進行線上傳遞、簽核工作。各機關實施公
文線上簽核採電子認證者，應依「文書及檔案管理電腦化作業規範
」辦理。
九、各機關之文書處理電子化作業，應與檔案管理結合，並依行政院訂
定之相關規定辦理；對適合電子交換之公文，應以電子交換行之。
十、文書除稿本外，必要時得視其性質及適用範圍，區分為正本、副本、
抄本（件）、影印本或譯本。正本及副本，均用規定公文紙繕印，

<!-- source-page: 3 -->
## 來源第 3 頁


蓋用印信或章戳；以電子文件行之者，得不蓋用印信或章戳，並應
附加電子簽章。抄本（件）及譯本，無須加蓋印信或章戳。抄本（件）、
影印本及譯本，其文面應分別標示「抄本（件）」、「影印本」及
「譯本」。
十一、各機關為實施分層負責，逐級授權，依中央行政機關組織基準法
第八條第二項規定，得就授權範圍訂定分層負責明細表。
十二、各層決定之案件，其對外行文所用名義，應分別規定。凡性質以
用本機關為宜者，雖可授權第2層或第3層決定，仍以機關名義行
文。凡性質以用單位名義為宜者，可由單位主管逕行決定，並以
該單位名義行文。
十三、依分層負責之規定處理文書，如遇特別案件，必須為緊急之處理
時，次一層主管得依其職掌，先行處理，再補陳核判。
十四、第2層、第3層直接處理之案件，必要時得敘明「來（受）文機關」、
「案由」及「處理情形」、「發文日期字號」等，定期列表陳報
首長核閱。下級機關被授權處理之案件，得比照辦理。

貳、公文製作
十五、公文程式之類別說明如下：
（一） 公文分為「令」、「呈」、「咨」、「函」、「公告」、「
其他公文」6種：
1、令：公布法律、發布法規命令、解釋性規定與裁量基準之行
政規則及人事命令時使用。
2、呈：對總統有所呈請或報告時使用。
3、咨：總統與立法院、監察院公文往復時使用。
4、函：各機關處理公務有下列情形之一時使用：
（1）上級機關對所屬下級機關有所指示、交辦、批復時。
（2）下級機關對上級機關有所請求或報告時。

<!-- source-page: 4 -->
## 來源第 4 頁


（3）同級機關或不相隸屬機關間行文時。
（4）民眾與機關間之申請與答復時。
5、公告：各機關就主管業務或依據法令規定，向公眾或特定之
對象宣布周知時使用。
6、其他公文：其他因辦理公務需要之文書，例如：
（1） 書函：
甲、於公務未決階段需要磋商、徵詢意見或通報時使用。
乙、舉凡答復內容無涉准駁、解釋之簡單案情，寄送普通文
件、書刊，或為一般聯繫、查詢等事項行文時均可使用，
其性質不如函之正式性。
（2） 開會通知單或會勘通知單：召集會議或辦理會勘時使用
（格式如附件1）。
（3） 公務電話紀錄：凡公務上聯繫、洽詢、通知等可以電話
簡單正確說明之事項，經通話後，發（受）話人如認有
必要，可將通話紀錄作成2份，以1份送達受（發）話人
簽收，雙方附卷，以供查考（格式如附件2）。
（4） 手諭：機關長官對所屬有所指示或交辦時使用。
（5） 簽：承辦人員就職掌事項，或下級機關首長對上級機關
首長有所陳述、請示、請求、建議時使用。
（6） 報告：公務用報告如調查報告、研究報告、評估報告等；
或機關所屬人員就個人事務有所陳請時使用。
（7） 箋函：以個人名義於洽商或回復公務時使用（箋函作法
舉例見附錄5）。
（8） 便簽：以單位名義於洽商或回復公務時使用。
（9） 聘書：聘用人員時使用。
（10） 證明書：對人、事、物之證明時使用。
（11） 證書或執照：對個人或團體依法令規定取得特定資格時
使用。

<!-- source-page: 5 -->
## 來源第 5 頁


（12） 契約書：當事人雙方意思表示一致，成立契約關係時使
用。
（13） 提案：對會議提出報告或討論事項時使用。
（14） 紀錄：記錄會議經過、決議或結論時使用。
（15） 說帖：詳述機關掌理業務辦理情形，請相關機關或部門
予以支持時使用。
（16） 定型化表單。
（二） 前述各類公文屬發文通報周知性質者，以登載機關電子公布
欄為原則；另公務上不須正式行文之會商、聯繫、洽詢、通
知、傳閱、表報、資料蒐集等，得以發送電子郵遞方式處理。
十六、公文製作一般原則如下：
（一） 文字使用應儘量明白曉暢，詞意清晰，以達到公文程式條例
第八條所規定「簡、淺、明、確」之要求，其作業要求：
1、 正確：文字敘述和重要事項記述，應避免錯誤和遺漏，內容
主題應避免偏差、歪曲。切忌主觀、偏見。
2、 清晰：文義清楚、肯定。
3、 簡明：用語簡練，詞句曉暢，分段確實，主題鮮明。
4、 迅速：自蒐集資料，整理分析，至提出結論，應在一定時間
內完成。
5、 整潔：文稿均應保持整潔，字體力求端正。
6、 一致：機關內部各單位撰擬文稿，文字用語、結構格式應力
求一致。
7、 完整：對於每一文件，應作深入廣泛之研究，從各種角度、
立場考慮問題，與相關單位協調聯繫。所提意見或辦法，應
力求周詳具體、適切可行，並備齊各種必需之文件，構成完
整之幕僚作業，以供上級採擇。
（二） 擬稿注意事項如下：
1、 擬稿須條理分明，其措詞以切實、簡明扼要為準，如屬模稜

<!-- source-page: 6 -->
## 來源第 6 頁


空泛之詞、陳腐套語、與公務無關者等，均應避免。
2、 引敘來文或法令條文，以扼要摘敘足供參證為度，如必須提
供全文，應以電子文件、抄件或影印附送。
3、 敘述事實或引述人名、地名、物名、日期、數字、法規條文
及有關解釋等，應詳加核對，避免錯漏。
4、 各種名稱如非習用有素，不宜省文縮寫，如遇譯文且關係重
要者，請以括弧加註原文，以資對照。
5、 文稿表示意見，應以負責態度，或提出具體意見供受文者抉
擇，不得僅作層轉手續，或用「可否照准」、「究應如何辦
理」等空言敷衍。
6、 擬稿以一文一事為原則，來文如係一文數事者，得分為數文
答復。
7、 引敘原文其直接語氣均應改為間接語氣，如「貴」、「鈞」
等應改為「○○」、「本」、「該」等。
8、 簽應載明年月日及單位。
9、 擬辦復文或轉行之稿件，應敘入來文機關之發文日期及字
號，俾便查考。
10、 文稿中多個機關名稱同時出現時，按照既定機關順序，由
左至右依序排列。
11、 文稿分項或分條撰擬時，應分別冠以數字。上下左右空隙，
力求勻稱，機關全銜、受文者、本文等應採用較大字體，
以資醒目。
12、 文稿有2頁以上者應裝訂妥當，並於騎縫處蓋（印）騎縫章
或職名章，同時於每頁之下緣加註頁碼（置中對齊）。
（三） 分段要領如下：
1、 「主旨」：
（1） 為全文精要，以說明行文目的與期望，應力求具體扼
要。

<!-- source-page: 7 -->
## 來源第 7 頁


（2） 「主旨」不分項，文字緊接段名冒號之右書寫。
2、 「說明」：
（1） 當案情必須就事實、來源或理由，作較詳細之敘述，無
法於「主旨」內容納時，用本段說明。
（2） 如無項次，文字緊接段名冒號之右書寫；如分項標號條
列，應另列縮格書寫。
3、 「辦法」：
（1） 向受文者提出之具體要求無法在「主旨」內簡述時，用
本段列舉。本段段名，可因公文內容改用「建議」、「
擬辦」、「公告事項」、「核復事項」等名稱。
（2） 其分項條列內容過於繁雜、或含有表格型態時，應編列
為附件。
4、 「主旨」、「說明」、「辦法」3段，得靈活運用，可用1
段完成者，不必湊成2段、3段。
（四） 製作公文，應遵守以下全形、半形字形標準之規定：
1、 分項標號：應另列縮格以全形書寫為一、二、三、……，(
一)、(二)、(三)……，1、2、3、……，(1)、(2)、(3)；
但其中“（）”以半形為之（格式如附件3）。
2、 內文：
（1） 中文字體及併同於中文中使用之標點符號應以全形為
之。
（2） 阿拉伯數字、外文字母及併同於外文中使用之標點符號
應以半形為之。
十七、公文結構及作法說明如下：
（一） 令：
1、 公布法律、發布法規命令、解釋性規定與裁量基準之行政規
則：
（1） 令文可不分段，敘述時動詞一律在前，例如：

<!-- source-page: 8 -->
## 來源第 8 頁


甲、 訂定「○○○施行細則」。
乙、 修正「○○○辦法」第○條條文。
丙、 廢止「○○○辦法」。
（2） 多種法律之制定或廢止，同時公布時，可併入同一令文
處理；法規命令之發布，亦同。
（3） 公、發布應刊載於政府公報，並得於其他出版品、機關
電子公布欄公布；必要時，並以公文分行各機關。
2、 人事命令：
（1） 人事命令：任免、遷調、獎懲。
（2） 人事命令格式由人事主管機關訂定。
（二） 函：
1、 函之結構，採用「主旨」、「說明」、「辦法」3段式。
2、 行政規則以函檢發，多種規則同時檢發，可併入同一函內處
理；其方式以公文分行或刊（登）載政府公報或機關電子公
布欄。但應發布之行政規則，依前款第一目所定法規命令之
發布程序辦理。
（三） 公告：
1、 公告之結構分為「主旨」、「依據」、「公告事項」（或說
明）3段，段名之上不冠數字。
2、 公告分段要領：
（1） 「主旨」應扼要敘述，公告之目的及要求，其文字緊接
段名冒號之右書寫。公告刊載時，得用較大字體簡明標
示公告之目的，不署機關首長職銜、姓名，刊（登）載
於政府公報、其他出版品或電子公布欄之公告，免蓋用
印信、免署機關首長職銜、姓名。
（2） 「依據」應將公告事件之原由敘明，引據有關法規及條
文名稱或機關來函，非必要不敘來文日期、字號。有2項
以上「依據」者，每項應冠數字，並分項條列，另列縮

<!-- source-page: 9 -->
## 來源第 9 頁


格書寫。
（3） 「公告事項」（或說明）有2項以上者，每項應冠數字並
分項條列，另列縮格書寫，使層次分明，清晰醒目。公
告內容僅就「主旨」補充說明事實經過或理由者，改用
「說明」為段名。公告如另有附件、附表、簡章、簡則
等文件時，僅註明參閱「某某文件」，公告事項內不必
重複敘述。
3、 一般工程招標或標購物品等公告，得用定型化格式處理，免
用3段式。
4、 公告得張貼於機關之公布欄、電子公布欄，或其他足以使公
眾得知之方式廣為宣布。如需他機關處理者，得另行檢送。
（四） 其他公文：
1、 書函之結構及文字用語比照「函」之規定。
2、 定型化表單之格式由各機關自行訂定。
十八、公文用語規定如下：
（一） 期望、目的及准駁用語，得視需要酌用「請」、「希」、「查
照」、「鑒核」或「核示」、「備查」、「照辦」、「辦理見
復」、「轉行照辦」、「應予照准」、「未便照准」等。
（二） 准駁性、建議性、採擇性、判斷性之公文用語，必須明確肯
定。
（三） 直接稱謂用語：
1、 有隸屬關係之機關：上級對下級稱「貴」；下級對上級稱「
鈞」；自稱「本」。
2、 對無隸屬關係之機關：上級稱「大」；平行稱「貴」；自稱
「本」。
3、 對機關首長間：上級對下級稱「貴」；自稱「本」；下級對
上級稱「鈞長」，自稱「本」。
4、 機關（或首長）對屬員稱「臺端」。

<!-- source-page: 13 -->
## 來源第 13 頁


（三） 各機關之文書作業，均應按照同一程序集中於文書單位處理。
惟機關之組織單位不在同一處所及以電子交換行之者，不在此
限。
（四） 各機關應指定適當人員負責辦理收發文及分文工作；收發電
報、傳真、電子交換及機密文書，並應指定專人處理。
（五） 文書處理，應隨到隨辦、隨辦隨送，不得積壓。
（六） 各機關得視實際需要，採用收發文同號。
（七） 文書須記載年、月、日，配合流程管理，得註明時間；文書中
記載年份，以國曆為準，惟外文或譯件，得採用西元紀年。
（八） 文書處理過程中之有關人員，均應於文面適當位置蓋章或簽名
，並註明月日及時間，以明責任。簽名必須清晰，以能辨明為
何人所簽。
（九） 機關內部各單位間文書之傳遞，均應視業務繁簡及辦公室分布
情形，設置送文簿或以電子方式簽收為憑。
（十） 組織龐大所屬單位較多而分散辦公之機關，得設立公文交換中
心，定時集中交換，以加速公文之傳遞。
（十一） 機關因業務需求，得將公文登載於電子公布欄，並得輔以電
子郵遞告知，不另行文；登載電子公布欄之公文應註明登載
期限，超過期限者，應自電子公布欄專區移除。
（十二） 各機關對於全國政府機關電子公布欄所登載之資訊，應視內
容性質自行下載使用並為必要之處理。收文方對發文方告知
登載電子公布欄之訊息，應依其訊息擷取相關資料，並為妥
適處理。
（十三） 人民、法人或其他非法人團體於參加政府機關公文電子交
換作業時，應符合機關公文電子交換作業辦法、「文書及
檔案管理電腦化作業規範」及相關規定。
二十一、文書處理流程圖示如下：

<!-- source-page: 14 -->
## 來源第 14 頁































創簽
稿
（簽）
（
存查、簽結文件）

<!-- source-page: 15 -->
## 來源第 15 頁


肆、收文處理
二十二、簽收應注意事項如下：
（一） 外收發人員收到公文或函電，除普通郵遞信件外，應先將
送件人所持之送文簿或清單逐一查對點收，並就原簿、
單，註明收到時間蓋戳退還；如無送文簿、單，應填給送
件回單。機關如未設外收發單位者，應指定專人辦理。
（二） 外收發人員收到之文件應登錄於外收文簿，其係急要文
件、機密文書、電報或附有現金、票據等者，應隨收隨送
總收文人員，其餘普通文件應依性質定時彙送。文件封套
上指定收件人姓名者，應另用送文簿登錄，並比照上述文
件性質，隨時或按時送達。
（三） 來人持同文件須面洽者，應先以電話與承辦單位接洽，如
有必要再引至承辦單位，其所持文件應請承辦單位補辦收
文手續。
（四） 收件應注意封口是否完整，如有破損或拆閱痕跡，應當面
會同送件人於送文簿、單上，註明退還或拒收。
（五） 電子交換收文人員應注意傳遞交換之電子文件、儲存電子
檔、確認發文單位，及檢查附件與文件有否疏漏或被竄改。
二十三、拆驗應注意事項如下：
（一） 總收文人員收到文件拆封後，除無須登錄者外，如為機密
文書或書明親啟字樣之文件，應於登錄後，送由機關首長
指定之機密文書處理人員或收件人收拆；如為普通文件，
應即點驗來文及附件名稱、數量是否相符，如有錯誤或短
缺，除將原封套保留註明外，應以電話或書面向原發文機
關查詢。
（二） 應檢視文內之發文日期與送達日期或封套郵戳日期是否
相稱，如相隔時日較長時，應在文面註明收到日期。

<!-- source-page: 16 -->
## 來源第 16 頁


（三） 公文附件如屬現金、有價證券、貴重或大宗物品，應先送
出納單位或承辦單位點收保管，並於文內附件右側簽章證
明。
（四） 附件應不與公文分離為原則，由總收文人員裝訂於文後隨
文附送；附件較多或不便裝訂者，應裝袋附於文後，並書
明○○號附件字樣。
（五） 附件未到而公文先到者，應俟附件到齊後再分辦；公文如
為急要文件，可先送承辦單位簽辦，其附件如逾正常時間
未寄到時，應速洽詢。
（六） 來文如屬訴願案、訴訟案、人民陳情案或申請案等，且有
封套者，其封套應釘附於文後，以備查考；郵寄公文之封
套所貼郵票，不得剪除。
（七） 來文如有誤投，應退還原發文機關；其有時間性者得代為
轉送，並通知原發文機關。
（八） 機密文書經機關首長指定之處理人員拆封後，如須送總收
文人員編號、登錄者，應在原封套加註「本件陳奉親拆」
或「本件由○○○單位拆封」，以資識別。
二十四、分文應注意事項如下：
（一） 總收文人員收到來文經拆驗後，應彙送分文人員辦理分
文。如係電子交換、傳真、電報或外文文電，應按程序
收文分辦。
（二） 分文人員應視公文之時間性、重要性，依本機關之組織與
職掌，認定承辦單位並由各機關規定適當位置加蓋單位戳
後，依序迅確分辦；對來文未區分等級而認定內容確係急
要者，應加蓋戳記，以提高承辦人員之注意。
（三） 來文內容涉及2個單位以上者，應以來文所敘業務較多或
首項業務之主辦單位為主辦單位，於收辦後再行會辦或協
調分辦。

<!-- source-page: 17 -->
## 來源第 17 頁


（四） 來文屬急要文件或案情重大者，應先提陳核閱，然後再照
批示分送承辦單位，如認有及時分送必要者，應同時影印
分送。
（五） 機關首長或單位主管交下之公文，分文時應於公文上加註
「○○○交下」戳記。
二十五、編號、登錄應注意事項如下：
（一） 來文完成分文手續後即在來文正面適當位置標示收文日
期及編號，並將來文機關、文號、附件及案由摘要登錄於
總收文登記表，分送承辦單位；急要公文應提前編號登錄
分送。
（二） 總收文登記表之格式，得視機關實際之需要自行製作。
（三） 總收文號按年順序編號，年度中間如遇機關首長更動時，
其編號仍應持續，不另更換。
（四） 每日下班2小時前送達總收文人員之文件，應於當日編號
登錄分送承辦單位。
（五） 機密文書應由機關首長指定之處理人員向總收文人員洽
取總收文號填入該文件，並在總收文登記表案由欄內註明
密不錄由，或以代碼或代名表示。
（六） 承辦單位因故遺失業經收文編號之公文，經原發文機關補
發後要求補辦收文手續時，仍應沿用原收文日期及原收文
號。
（七） 電子交換收文人員於檢視來文無誤後，應收文登錄，並將
相關電子檔與收文號連結。
二十六、傳遞應注意事項如下：
（一） 在機關內傳遞屬於絕對機密、極機密文件、急要文件或附
有大量現金、高額有價證券及貴重物品之公文，應由承辦
人員親自持送。
（二） 內部傳遞文件以下列各種為限：

<!-- source-page: 18 -->
## 來源第 18 頁


1、 各機關本於職權所訂定之內部文件。
2、 文書單位收受之外來文件。
3、 各主辦單位間會辦之文件。
4、 經辦結外發之文件。
5、 機關首長交辦之文件。
（三） 文件之遞送除急要文件應隨到隨送外，其餘文件以每日上
下午分批遞送為原則。
二十七、單位收發應注意事項如下：
（一） 各機關內部單位應視業務需要，指定專人擔任單位收發，
並應與文書主管單位及公文稽催單位保持密切聯繫，單位
收發以設置1級為限。
（二） 單位收發人員收到文書主管單位送來之文件，經點收並登
錄後，立即送請主管（或副主管）批示或依其授權分送承
辦人員。
（三） 承辦單位收受之文件，認為非屬本單位承辦者，應敘明理
由經單位主管（或副主管）核閱後，即時由單位收發退回
分文人員改分，或逕行移送其他單位承辦並通知分文人
員；受移單位如有意見，應即簽明理由陳請首長或其指定
專人協調判定，不得再行移還，以免輾轉延誤。
（四） 未經文書單位收文之文件，應登錄送由文書主管單位補辦
收文登錄手續。
（五） 會辦之文件，受會單位應依限辦理，並依收發文程序辦理。
（六） 經發文或核定存查、簽結之文件，應銷號。

伍、文書核擬
二十八、擬辦文書應注意事項如下：
（一） 對於單位收發送交之文書，或根據工作分配須辦理者，承

<!-- source-page: 19 -->
## 來源第 19 頁


辦人員應即行擬辦，並將辦理情形登錄於公文電腦系統或
記載於公文登記簿，以備查詢。
（二） 機關首長或單位主管對主管業務認有辦理文書之必要者，
得以手諭或口頭指定承辦人員擬辦。
（三） 負責主辦某項業務之人員，對其職責範圍內之事件，認為
必須以文書表示意見或查詢事項時，得自行擬辦。
（四） 承辦人員對於文書之擬辦，應查明全案經過，依據法令作
切實簡明之簽註。依法令規定必須先經會議決定者，應按
規定提會處理。法令已有明文規定者，依規定擬稿送核，
無法令規定而有慣例者依慣例。適用法令時，依法律優於
命令、後法優於前法、特別法優於普通法、後令優於前令
及下級機關之命令不得牴觸上級機關之命令等原則處理。
（五） 處理案件，須先經查詢、統計、核算、考驗、籌備、設計
等手續者，應先完成此項手續，如非短時間所能完成時，
宜先將原由向對方說明。
（六） 承辦人員對本案原有文卷或有關資料，應詳予查閱，以為
擬辦處理之依據或參考。此項文卷或資料，必要時應摘要
附送主管，作為核決之參考。
（七） 簽具意見，應力求簡明具體，不得模稜兩可，或晦澀不清
，尤應避免未擬意見而僅用「陳核」或「請示」等字樣。
（八） 重要或特殊案件，承辦人員不能擬具處理意見時，應敘明
案情簽請核示或當面請示後，再行簽辦。
（九） 無須答復或辦理之普通文件，得視必要敘明案情簽請存查。
（十） 承辦人員擬辦案件，應依輕重緩急，急要者提前擬辦，其
他亦應依序辦理，並均於規定時限完成，不得積壓。
（十一） 承辦人員對於來文或簽擬意見，如情節較繁或文字較長
者，宜摘提要點，或於適當處作必要之註記，以利核閱。
（十二） 承辦人員對於來文之附件，有抽存待辦之必要者，應於

<!-- source-page: 20 -->
## 來源第 20 頁


來文上書明「附件抽存待辦」字樣，並簽名或蓋章，附
件除書籍等另有指定單位保管者外，應於辦畢後歸檔。
二十九、須先協調會商之文書，應注意事項如下：
（一） 凡案件與其他機關或單位之業務有關者，應儘量會商。
（二） 會商方式，應依問題之繁簡難易及案件之輕重緩急，於下
列方式斟酌選用之：
1、 以電話、電子傳遞、面洽等方式商詢，必要時並記錄備查。
2、 以簽稿送會有關單位。其送會單位較多者，宜採用簽稿會
核單（格式如附件4），並視案情需要決定採順會或並會
方式，會銜公文採用會銜公文會辦單（格式如附件5）。
3、 提例會討論。
4、 約集有關單位人員定期舉行會議商討。
5、 臨時約集有關人員小組會商。
6、 自行持稿送會。
7、 以書函洽商（書函作法舉例見附錄5）。
（三） 組織單位較多之機關，應定期舉行會報，涉及2個單位以
上需會商之案件，可在會報中提出，經決定作成紀錄後，
辦稿時註明「已提○年○月○日會報決定」，不再一一送
會。
三十、陳核應注意事項如下：
（一） 文件經承辦人員擬辦後，應視其性質，依第三十七點規定使
用公文夾遞送；如與其他單位有關者並應先行會商或送會。
（二） 文書之核決，於稿面適當位置簽名或蓋章辦理，其權責區分
如下：
1、 初核者係承辦人員之直接主管。
2、 覆核者係承辦人員直接主管之上級核稿者。
3、 會核者係與本案有關之主管人員（如無必要則免送會）。
4、 決定者係依分層負責規定之最後決定人。

<!-- source-page: 21 -->
## 來源第 21 頁


（三） 承辦人員對於承辦文件如未簽擬意見，應交還重擬，再行陳
核。
（四） 承辦人員擬有2種以上意見備供採擇者，主管或首長應明確
擇定1種或另批處理方式，不可作模稜兩可之批示。
三十一、承辦人員於辦稿時，請參考範例（見附錄5），分別填列下列各點：
（一） 「文別」：按照公文程式條例之類別及有關規定填列。
（二） 「速別」：係指希望受文機關辦理之速別。應確實考量案
件性質，填列「最速件」、「速件」或「普通件」。如為
限期公文，則不必填列。
（三） 「密等及解密條件或保密期限」：填「絕對機密」、「極
機密」、「機密」、「密」，解密條件或保密期限於其後
以括弧註記。如非機密文書，則不必填列。
（四） 「附件」：請註明內容名稱、媒體型式、數量及其他有關
字樣。
（五） 「正本」或「副本」：分別逐一書明全銜，或以明確之總
稱概括表示；其地址非眾所周知者，請註明。機關內部得
以加發「抄本（件）」之方式處理。
（六） 「承辦單位」：於稿面適當位置註明承辦單位之名稱。
（七） 「承辦人員」：由承辦人員於稿面適當位置簽名或蓋章，
並註明辦稿之年月日及時間。
（八） 「公文文號」：於稿面適當位置列明「公文文號」，如數
件併辦者，應將各件之公文文號一併填入。
（九） 「檔號」及「保存年限」：於稿面適當位置列明，並依相
關檔案法規之規定填列。
（十） 下列特殊處理事項，由承辦人員斟酌情形，於稿面適當處
予以註明：
1、 刊（登）載政府公報、出版品或電子公布欄。
2、 出版品或公告，註明出版品名稱、位置、字體大小、日期

<!-- source-page: 22 -->
## 來源第 22 頁


或揭示地點。
3、 有時間性之文件，指明繕印發出或送達時間。
4、 會銜稿件，書明各會銜機關抽存之份數。
5、 發後補判或先發後會之註明。
6、 指定公文收受人員或拆封之人員。
7、 為提升公務溝通效率，承辦人員得於稿面適當位置述明聯
絡方式。
8、 其他。
（十一） 承辦人員辦稿時，處理附件之注意事項：
1、 附件請檢點清楚，隨稿附送。
2、 附件有2種以上時，請分別標以附件1、附件2、………。
3、 附件除附卷者外，如係隨文附送，辦稿時，用「檢送」、
「檢附」等字樣。
4、 如需以原本發出，而原本僅1份時，請註明：「原本隨文
發出，並影印存卷」。
5、 如需以電子文件、抄本或影印本發出，辦稿時請書「附電
子檔」、「抄送」或「檢送○○影印本」等字樣，並註明
「原本存卷，另以電子檔、抄本或影印本發出」。
6、 發文附件宜儘量用電子文件。
7、 附件如不及或不能隨稿附送時，請註明「封發時，附件請
向承辦人員或某某洽取」字樣。
8、 附件除隨文發出外，如尚有需要時，請註明「附件請另繕
○○份，送○○○」。
9、 有時間性之公文，其附件不及隨文送出者，請註明「文先
發，附件另送」，並與發文單位聯繫，洽知發文號碼，備
於補送附件時註明。
（十二） 承辦人員其他注意事項：
1、 緊急事項請先以電話洽辦，隨即補具公文。

<!-- source-page: 23 -->
## 來源第 23 頁


2、 各機關如有請示案件，按其性質請業務相關單位研提意
見。
3、 簽稿送請核判如須附送參考資料或檔案且數量較多時，除
標明附件號數外，並將重要處斜摺，露出上端或加籤條，
以利查閱。
4、 公文書或附件如係屬發文通報周知或需要收文機關轉發
者，以登載於電子公布欄為原則，附件以電子文件方式處
理，避免層層轉送。
5、 登載於電子公布欄之資訊，如對某些特定對象有所影響，
或需其有所作為者，可另以書函或結合電子目錄服務之電
子郵遞方式，告知上述訊息，以利其配合辦理。訊息中需
明確告知登載之位址及內容概要。
6、 承辦人員對適宜對外宣告之公文或其相關附件資料，應依
各機關網站管理方式辦理。
7、 來文內有極顯明之錯誤字句，應電洽改正，或於抄發時在
文旁改正，如摘敘入稿，則請逕行改正或避免錯誤之字句。
三十二、核稿應注意事項如下：
（一） 核稿人員對案情不甚明瞭時，可隨時洽詢承辦人員，或以
電話詢問，避免用簽條往返，以節省時間及手續。
（二） 核稿時如有修改，應注意勿將原來之字句塗抹，僅加勾勒
，從旁添註，對於文稿之機密性、時間性、重要性或重要
關鍵文字，認為不當而更改時必須簽章，以示負責。
（三） 上級主管對於下級簽擬或經辦之稿件，認為不當者，應就
原稿批示或更改，不宜輕易發回重擬。
三十三、會稿應注意事項如下：
（一） 凡先簽後稿之案件已於擬辦時會核者，如稿內所敘與會核
時並無出入，應不再送會，以節省時間及手續。
（二） 各單位於其他單位送會之簽稿，如有意見應即提出，如未

<!-- source-page: 24 -->
## 來源第 24 頁


提出意見，一經會簽，即認為同意，應共同負責。
（三） 會稿單位對於文稿有不同意見時，原則由主辦單位綜合修
改後，再送決定。
（四） 非政策性之緊急文稿，為爭取時效，得先發後會。
三十四、閱稿應注意事項如下：
（一） 簽稿是否相符。
（二） 前後案情是否連貫。
（三） 有關單位已否會洽。
（四） 程式、數字、名稱、標點符號及引用法規條文等是否正確。
（五） 文字是否通順。
（六） 措詞是否恰當。
（七） 有無錯別字。
（八） 對於文稿內容如有不同意見，應洽商主管單位或承辦人員
改定，或加簽陳請長官核示，不宜逕行批改。
三十五、判行應注意事項如下：
（一） 文稿之判行按分層負責之規定辦理。
（二） 宜注意每一文稿之內容，各單位間文稿有無矛盾、重複或
不符等情形。
（三） 對陳判之文稿，應明確批示。同意發文，批示「發」；認
為無繕發必要尚須考慮者，宜作「不發」或「緩發」之批
示。
（四） 重要文稿之陳判，應由主辦人員或單位主管親自遞送。
（五） 決行時，如有疑義，應即召集承辦人員及核稿人員研議，
即時決定明確批示。
三十六、回稿、清稿應注意事預如下：
（一） 稿件於送會或陳判過程中，如改動較多或較為重大，或有
其他原因者，會核或核決人員宜將稿件退回原承辦人員閱
後，再行送繕。

<!-- source-page: 25 -->
## 來源第 25 頁


（二） 文稿增刪修改過多者，應送還原承辦人員清稿。清稿後應
將原稿附於清稿之後，再陳核判。其已會核會簽者，不必
再會核會簽。
三十七、使用公文夾應注意事項如下：
（一） 文書之陳核、會簽（核）、陳判等過程中，均應使用公文
夾（格式如附件6），並以公文夾顏色做為機關內部傳送
速度之區分。
（二） 公文夾用較厚且較堅韌之紙張印製，機密文書應用特製之
保密封套。
（三） 公文夾之正面標明承辦人員之單位。
（四） 公文夾區分如下，各機關並得視實際需要自行訂定：
1、 最速件用紅色。
2、 速件用藍色。
3、 普通件用白色。
4、 機密文書用黃色或特製之保密封套。
（五） 公文夾之應用，必須與夾內文書之性質相稱，最速件之使
用比例應予適當之控制。
（六） 各機關公文夾之尺寸及封面格式應依下列規定辦理：
1、 尺寸：公文夾未摺疊前之尺寸，以長x寬為56 x 40公分，
四邊留3公分由外向內摺邊，摺疊後長x寬為50 x 34公分
為原則。
2、 封面格式：公文夾正中間標明「（機關）公文夾」，中間
下方標示「承辦單位」，左上角預留透明可插式空間，以
標示會核單位或視需要加註其他例如「提前核閱」或「即
刻繕發」等訊息，如標明「速別」者，所標明之「速別」
須與公文夾顏色規定相符。

<!-- source-page: 26 -->
## 來源第 26 頁


陸、發文處理
三十八、繕印應注意事項如下：
（一） 各機關文書單位之分繕人員收到判行待發之文稿，應注意
稿件之緩急並詳閱文稿上之批註後登錄交繕。
（二） 分繕人員收到待發之文稿如認為所註明發出之期限急迫
，預計無法依限辦妥者，應向承辦單位洽商改訂，並在稿
面註明，以明責任。
（三） 凡機密性及重要性之文稿，應指定專人負責繕印。
（四） 分配繕印之文件，應以當日繕印竣事為原則。
（五） 繕印人員對交繕之文稿，如認其不合程式或發現原稿有錯
誤或可疑之處時，應先請示主管或向承辦人員查詢洽請改
正後再行繕印。
（六） 各機關對外行文，應一律使用統一規格之公文紙（格式如
附件7），其版面包括字型、字體大小及行距等，得參考
「政府文書格式參考規範」辦理。
（七） 繕印人員對文件內之金額、數字、人名、地名、日期或較
重要之辭句不得因繕打錯誤而任意添註、塗改及挖補。
（八） 繕印文件宜力求避免獨字成行，獨行成頁。遇有畸零字數
或單行時，宜儘可能緊湊。
（九） 繕印公文遇有未編訂發文字號之文稿，儘量先提取發文字
號。
（十） 繕印人員遇行文單位兼有電子交換及非電子交換之文稿
時，均應送請校對。
三十九、校對應注意事項如下：
（一） 公文繕印完畢後應由校對人員負責校對，校對人員應注意
繕印公文之格式、內容、標點符號與原稿是否相符。
（二） 機密及重要文件，應指定專人負責校對。

<!-- source-page: 27 -->
## 來源第 27 頁


（三） 校對人員發現繕印之文件有錯誤時，應退回改正；不影響
全文意旨者，得於改正後在改正處加蓋校對章；其電子檔
須一併改正。
（四） 校對人員如發現原稿有疑義，或有明顯誤漏之處，或機密
文書未註記解密條件或保密期限者，應洽承辦人員予以改
正；文內之有關數字、人名、地名及時間等應特加注意校
對。
（五） 公文校對完畢，應先檢查受文單位是否相符及附件是否齊
全後，於原稿註記校對人員章，並於登錄後送監印人員蓋
印。
（六） 重要公文及重要法案經校對人員校對後，宜送請承辦人員
複校後再送發。
（七） 校對人員遇行文單位兼有電子交換及非電子交換之文稿
時，應於校對無誤後，將非電子交換公文附於文稿內，循
發文程序作業。
四十、蓋印及簽署應注意事項如下：
（一） 各機關任何文件，非經機關首長或依分層負責規定授權各
層主管判發者，不得蓋用印信。
（二） 監印人員如發現原稿未經判行或有其他錯誤，應即退送補
判或更正後再蓋印。
（三） 監印人員於待發文件檢點無誤後，依下列規定蓋用：
1、 發布令、公告、派令、任免令、獎懲令、考績通知書、聘
書、訴願決定書、授權狀、獎狀、褒揚令、證明書、執照、
證券、匾額及其他依法規定應蓋用印信之文件，均蓋用機
關印信及首長職銜簽字章。
2、 呈：用機關首長全銜、姓名，蓋職章。
3、 函：上行文署機關首長職銜、姓名，蓋職章。平（下）行
文蓋職銜簽字章。

<!-- source-page: 35 -->
## 來源第 35 頁


各機關處理一般公務機密文書，除依法規外，依本手冊辦
理。
四十九、一般公務機密，指本機關持有或保管之資訊，除國家機密外，
依法律或法律具體明確授權之法規命令有保密義務者。
五十、國家機密文書區分為「絕對機密」、「極機密」、「機密」；一
般公務機密文書列為「密」等級。
機密文書與非機密文書或國家機密文書與一般公務機密文書
合併處理時，以其中機密文書最高之等級為機密等級。
五十一、各機關就其主管業務核定一般公務機密文書，應依法律或法律
具體明確授權之法規命令為之。
五十二、核定一般公務機密文書時，應依所據保密之法律或法規命令併
予核定其保密期限或解密條件。
前項所據保密法律或法規命令未明定一般公務機密之保密
期限或解密條件時，應衡量該法律或法規命令所定保密事項涉
及之保護法益核定之。
五十三、委託其他公民營機構或個人研究、設計、發展、試驗、採購、
生產、營繕、銷售或保管文件，涉及機密事項，其文書處理規
定如下：
（一） 各機關人員於其職掌或業務範圍內，以契約委託其他公民
營機構（廠商）或個人產製之機密文書，應要求受託者先
行採取保密措施，並送交委託單位，由權責長官核定機密
等級、保密期限或解密條件，並通知受託者。
（二） 因委託契約需要，須提供受託者機密文書時，應繕造清冊
送交受託者專人執據簽收；並得檢查該機密文書之管理及
運用情形，以保障機密文書不遭轉用或洩漏。
（三） 為使受託者瞭解並配合採取保密措施，委託單位應要求簽
訂「保密契約」或於主契約中規範「保密義務條款」，明
定業經標示為機密文書者，縱使契約終止或解除，非經解

<!-- source-page: 36 -->
## 來源第 36 頁


密，受託者仍應採取保密措施。
五十四、各機關應指定專責人員負責辦理機密文書拆封、分文、繕校、
蓋印、封發等事項。
五十五、機密文書之簽擬、陳核（判），應由業務主管或其指定之人員
處理，並減少處理人員層級及程序。
五十六、各機關處理非機密文書，認於內部行政流程有保密必要，得於
陳核（判）過程中，比照機密文書採取適當保護措施。
五十七、一般公務機密文書之知悉、持有、使用或複製，除辦理該機密
業務者外，以經單位主管以上人員同意者為限。
前項單位主管以上人員，於有下列情形之一者，得不同意：
（一） 有事實足認有洩密之虞。
（二） 無知悉、持有、使用或複製前項文書之必要。
五十八、處理機密文書應注意事項如下：
（一） 收受機密文書時，應先詳細檢查封口有無異狀後，並依內
封套記載情形完成登錄，受文者為機關或機關首長者，應
送機關首長或其指定人員啟封；受文者為其他人員者，逕
送各該人員本人啟封；另啟封人員，應核對其內容及附件。
（二） 機密文書之收發處理，以專設文簿或電子檔登記為原則，
並加註機密等級。如採混合方式，登註資料不得顯示機密
之名稱或內容。
（三） 機密文書用印時，屬國家機密者，由承辦人員持往辦理。
監印人員僅憑主管簽署用印，不得閱覽其內容。屬一般公
務機密者，得由繕校人員持往辦理。
（四） 「絕對機密」、「極機密」文書之封發，由承辦人員監督
辦理。「機密」、「密」則由指定之繕校、收發人員辦理。
（五） 使用電腦設備處理機密文書時，對於簽入資訊系統所需之
帳號及密碼應建立安全管理機制。
五十九、機密文書保密期限或解密條件之標示，應具體明確，以括弧標

<!-- source-page: 37 -->
## 來源第 37 頁


示於機密等級之右；其標示內容如下：
（一） 本件至某年某月某日解密。
（二） 本件於公布時解密。
（三） 其他（其他特別條件或另行檢討後辦理解密）。
一般公務機密文書機密等級標示位置，比照國家機密保護
法施行細則第十七條第一項規定辦理。
六十、核定之機密文書屬彙編性質者，應於文書首頁說明保密要求事項。
六十一、機密文書之傳遞方式如下：
（一） 分文（交辦）、陳核（判）、送會、送繕、退稿、歸檔等
流程，除「絕對機密」及「極機密」應由承辦人員親自持
送外，其餘非由承辦人員傳遞時，應密封交遞。傳送一般
公務機密文書應交指定專責人員或承辦人員親自簽收。
（二） 在機關外傳遞，屬「絕對機密」或「極機密」者，由承辦
人員或指定人員傳遞，必要時得派武裝人員或便衣人員護
送。屬「機密」者，由承辦人員或指定人員傳遞，或以外
交郵袋或雙掛號函件傳遞。屬「密」者，應密封後按一般
人工傳遞方式辦理。
（三） 以電子通信工具傳遞機密文書者，應以加裝政府權責主管
機關核發或認可之通信、資訊保密裝備或加密技術傳遞。
六十二、機密文書對外發文時，應封裝於雙封套內，封套之紙質，須不
能透視且不易破裂。內封套左上角加蓋機密等級，並加密封，
封口及接縫處須加貼薄棉紙或膠帶並加蓋「密」字戳記；外封
套不得標示機密等級或其他足以顯示內容之註記。
體積及數量龐大之機密文件，無法以前述方式封裝者，應
作適當之掩護措施。
六十三、辦理機密文書之簽擬稿、繕印打字時之廢件，或誤繕誤印之廢
紙及複寫紙等，應由承辦人員即時銷毀。
六十四、機密文書如非必要，應減少使用副本或抄本（件）。

<!-- source-page: 38 -->
## 來源第 38 頁


六十五、機密文書保管應注意事項如下：
（一） 機密文書應保存於辦公處所；其有攜離必要者，須經機關
首長或其授權之主管人員核准。
（二） 機密文書應存放於保險箱或其他具安全防護功能之金屬
箱櫃，並裝置密鎖。
（三） 保管機密文書人員調離職務時，應將所保管之機密文書，
逐項列冊點交機關首長指定之人員或檔案管理單位主管。
（四） 各機關對於機密文書之處理，應指定專人會同檔案、資
訊、通信、政風等業務承辦人員，實施查核。
六十六、會議使用之一般公務機密文書資料應編號分發，會議結束當場
收回；與會人員須留用時，應經主席核准及辦理簽收。
六十七、處理文書機密等級之變更或解密，其權責劃分如下：
（一） 機密等級變更或解密，由承辦人員辦理。
（二） 國家機密之變更或解密，依國家機密保護法第十條第一項
規定為之。
（三） 一般公務機密文書，由原核定機關權責主管核定之。
（四） 機密文書原核定機關因組織裁併或職掌調整，致該機密事
項非其管轄者，相關保護作業由承受其業務之機關辦理；
無承受業務機關者，由原核定機關之上級機關或主管機關
為之。
（五） 國家機密保護法施行前核定為「密」等級文書且未標示保
密期限或解密條件，如具下列情形之一者，得由各受文機
關檔案管理單位會商業務承辦單位簽陳核定後逕行註銷
機密等級：
1、 受文機關建議原核定機關辦理機密等級變更或解密，原核
定機關未予處理，致機密等級無法變更或註銷。
2、 未能確認機密文書原核定機關、業務承受機關或原核定機
關之上級機關或主管機關。

<!-- source-page: 39 -->
## 來源第 39 頁


六十八、機密文書機密等級之變更及解密程序規定如下：
（一） 原核定機關承辦人員應依據檔案管理單位定期清查機密
檔案之通知或依其他機關來文建議，將原案卷調出審查。
（二） 原核定機關經檢討機密文書需變更機密等級或已無繼續
保密必要時，應填具「機密文書機密等級變更或註銷處理
意見表」（格式如附件9）及「機密文書機密等級變更或
註銷通知單」（作法舉例見附錄5），陳奉核定後，通知
前曾受領該機密文件之受文機關依規定辦理機密等級變
更或註銷程序。
（三） 原受文機關經主動檢討機密文書需變更機密等級或已無
繼續保密必要時，應填具「機密文書機密等級變更或註銷
建議單」（作法舉例見附錄5），陳奉核定後，建議原核
定機關依規定辦理機密等級變更或註銷程序。
（四） 原核定機關經核定或依原核定機關通知機密等級變更或
註銷者，應將原案卷封面及文件上原有機密等級之標示以
雙線劃去，並檢附已列明資料經登記人簽章之紀錄單（戳）
（格式如附件10）。機密文書符合前點第五款情形者，比
照辦理。
（五） 機密文書已標示保密期限或解密條件者，其保密期限已屆
或條件成就時，應依標示辦理變更或解密，由檔案管理單
位會商業務承辦單位依前款規定辦理。
六十九、一般保密事項規定如下：
（一） 各機關員工對於本機關文書，除經允許公開者外，應保守
機密，不得洩漏。
（二） 文書之處理，不得隨意散置或出示他人。
（三） 各級人員經辦案件，無論何時，不得以職務上之秘密作私
人談話資料。
（四） 文書之核判、會簽、會稿時，不得假手本機關以外之人員，

<!-- source-page: 40 -->
## 來源第 40 頁


亦不得交與本案有關之當事人。
（五） 文書放置時，應置於公文夾內，以防止被他人窺視。
（六） 下班或臨時離開辦公室時，應將公文收藏於辦公桌抽屜或
公文櫃內並即加鎖。
（七） 職務上不應知悉或不應持有之公文資料，不得探悉或持
有。

玖、文書流程管理
七十、公文處理應重視時效及品質，全面全程實施管制，促使公文依限
辦結。
公文處理之權責劃分、時限、管制、計算標準、稽催、檢核、
教育與宣導、時效統計等相關作業，除法令別有規定者外，依「文
書流程管理作業規範」辦理。
七十一、各類公文之處理時限基準如下：
（一） 一般公文：
1、 最速件：1日（但緊急公文仍須依個案需要之時限內完成）。
2、 速件：3日。
3、 普通件：6日。
4、 限期公文：
（1） 來文或依其他規定訂有期限之公文，應依其規定期限
辦理。
（2） 來文訂有期限者，如受文機關收文時已逾文中所訂期
限者，該文得以普通件處理時限辦理。
（3） 變更來文所訂期限者，須聯繫來文機關確認。
5、 涉及政策、法令或需多方會辦、分辦，且需30日以上方可
辦結之複雜案件，得申請為專案管制案件。
6、 專案管制案件或其他特殊性案件之處理時限，各機關得視

<!-- source-page: 41 -->
## 來源第 41 頁


事實需要自行訂定。
（二） 立法委員質詢案件：依據立法院職權行使法及「行政院與
所屬各機關及直轄市政府辦理答復立法委員質詢案件處
理原則」規定辦理。
（三） 監察案件：依據「監察院糾正及調查案件追蹤管制作業注
意事項」規定辦理。
（四） 人民申請案件：應按其性質，區分類別、項目，分定處理
時限，予以管制。
（五） 人民陳情案件：依據行政程序法第七章、「行政院及所屬
各機關處理人民陳情案件要點」之規定辦理。
（六） 訴願案件：應依訴願法之規定辦理。
一般公文來文速別與公文性質不符者，得經由收文單位之
主管或指定之授權人員核定後，調整來文速別。
七十二、各類公文處理時限之計算標準如下：
（一） 公文處理時限，除限期公文、特殊性案件、專案管制案件、
監察案件、人民申請案件、訴願案件或其他依法令另有規
定者外，均不含假日。
（二） 一般公文發文使用日數：
1、 一般公文自收文次日或創稿簽陳之日起至發文日止，所需
日數扣除假日。
2、 限期公文於來文所訂或規定期限內辦結，未超過6日者，
扣除假日以實際處理日數計算，超過6日者，以6日計算；
逾越來文所訂或規定期限辦結，以實際處理日數計算。
（三） 專案管制案件、立法委員質詢案件、監察案件、人民申請
案件、人民陳情案件、訴願案件之計算基準，於規定處理
時限內辦結者列為「依限辦結」，超過規定處理時限辦結
者列為「逾限辦結」。
（四） 處理時限以時為計算基準者，自收文之時起算；以半日為

<!-- source-page: 42 -->
## 來源第 42 頁


計算基準者，以收文次日起算，但收文當日辦結者，以半
日計算。
七十三、公文登錄、催辦及銷號規定如下：
（一） 各機關對所收之公文，應按收文號予以登錄管制；其相關
登錄及催辦格式，由各機關視需要自行規定。
（二） 文書單位或單位收發人員應逐日檢查公文處理紀錄，對屆
辦理期限之案件，並應提醒承辦人員並陳報單位主管；對
已逾期而未申請展期之案件，或送會逾時者，應予催辦。
（三） 經簽擬核定之公文，應於發文或辦結後予以銷號；惟應繼
續辦理或尚未結案者，仍應繼續管制。
七十四、各機關對於文書流程管理之各項作業應確實管制。
公文管制區分為以文管制及以案管制：
（一） 一般公文視案情、重要性採取以案管制或以文管制。
（二） 限期案件、專案管制案件、立法委員質詢案件、監察案件
、人民申請案件、人民陳情案件、訴願案件或其他指定案
件等，原則上須以案管制。
七十五、各機關對公文處理時效，應定期檢討分析，簽報機關首長或其
授權人員核閱。

拾、文書用具及處理標準
七十六、各機關處理文書，應儘量採用性能及品質優良之用具，以增進
文書處理效率。
七十七、各機關印信與公文電子交換所需章戳應依印信條例、印信製發
啟用管理換發及廢舊印信繳銷辦法及機關公文電子交換作業辦
法等有關規定辦理外，其餘因處理文書需要章戳，得依照下列
規定自行刻製，分交各有關單位或人員妥善使用之：
（一） 條戳：木質或用橡皮刻製，以長方形為原則，用正楷或宋
體字，由左至右，刻機關（單位）全銜。於書函、開會通

<!-- source-page: 43 -->
## 來源第 43 頁


知單、會勘通知單、移文單、建議單、通知單、催辦單等
對外行文時用之。
（二） 簽字章：木質或用橡皮刻製，依機關首長、副首長及幕僚
長等之簽名由左至右刻製，對外行文時用之。
（三） 鋼印：鋼製、圓形，由左至右，刻鑄機關全銜（並得刻鑄
機關全銜之英文名稱），其圓周直徑以不超過5公分為限
，於職員證、證書、證券等證明文件上用之。
（四） 校對章：用篆字、隸書或正楷刻製，由左至右，刻機關全
銜或簡稱，並加「校對章」字樣，於文書改正時用之。
（五） 騎縫章：款式與校對章同，並加騎縫標示字樣，於公文、
附件或契約等黏連處用之。
（六） 附件章：款式與校對章同，並加「附件章」字樣，於公文
之附件上蓋用之。
（七） 收件章：用橡皮刻製、由左至右刻機關全銜，並加「收件
章」字樣，並附日期及時間，於收受文件時用之。
（八） 職名章：以正楷或隸書，由左至右，刻製職稱、姓名，於
文書上蓋用之。
（九） 電子文件章：由左至右，於收發電子文件時蓋用之。
七十八、機關印信章戳，除印信應由首長指定監印人員負責保管外，
章戳亦應指定專人負責保管，如有遺失或冒用情事，應由保管
人員負完全責任。
七十九、各機關公文用紙之質料、尺度及格式，除下列原則外，並應依
附件所列規定辦理：
（一） 質料：70~80GSM(g/m2)以上米色（白色）模造紙或再生紙。
（二） 尺度：採國家標準總號五號用紙尺度A4。
（三） 格式：依附件所列。
八十、各機關所使用之各種表簿格式，得視實際需要參照國家標準及國
產紙張標準自行規定印製，並應遵守由左至右之橫行格式原則。

<!-- source-page: 44 -->
## 來源第 44 頁

附 件
-44-

附件1、○○通知單用紙格式










1.5公分
←→












1公分
←→



2.5公分
檔  號：

保存年限：
（機關全銜）○○通知單


（郵遞區號）
（地址）
受文者：
發文日期：
發文字號：
速別：
密等及解密條件或保密期限：
附件：

○○事由：
○○時間：
○○地點：
主持人：
聯絡人及電話：

出席者：
列席者：
副本：
備註：
（蓋條戳）


說明：
一、本格式以A4 70～80 GSM(g/m2)以上米色（白色）模造
紙或再生紙製作。
二、依據公文程式條例，如以電子交換方式行之，得不蓋用
印信或簽署。
三、各機關得依通知單性質，選用「開會」、「會勘」等名
稱。



…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
裝
…
…
…
…
…
…
…
…
…
訂
…
…
…
…
…
…
…
…
…
線
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…

↑
↓
↑
↓2.5公分

<!-- source-page: 45 -->
## 來源第 45 頁

附 件
-45-

附件2、電話紀錄用紙格式





























1.5公分
←→












1公分
←→




2.5公分

（全銜）公務電話紀錄

協
調
事
項



發（受）話人

通
話
內
容



發
話
人
單
位
職
稱
姓
名



受
話
人
單
位
職
稱
姓
名

2.5公分
←→

通
話
時
間


備
註




說明：
一、本格式以A4 70～80 GSM(g/m2)以上米色（白色）模造紙或再生紙印
製。
二、裝訂成冊後另將下列文字印刷於封面內頁：
(一) 各機關間凡公務上聯繫、洽詢、通知等可以簡單正確說明的事項
，均可使用本紀錄。
(二) 本紀錄發（受）話人認有必要時，複寫2份，以1份送達受（發）
話人。
(三) 本紀錄發話、受話雙方均應附卷存檔，以供查考。





2.5公分

↑
↓
↑
↓
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
裝
…
…
…
…
…
…
…
…
…
訂
…
…
…
…
…
…
…
…
…
線
…
…
…
…
…
…
…
…
…
…
…
…
…

<!-- source-page: 46 -->
## 來源第 46 頁

附 件
-46-

附件3、分項標號書寫格式舉例


分項標號
，應另列縮
格以全形
書寫。“()
” 以半形
為之。
阿拉伯數
字、外文字
母以及併
同於外文
中使用之
標點符號
應以半形
為之。
一、依據「文書處理手冊」第71點第1項
有關一般公文處理時限規定：
(一)一般公文：
１、最速件：1日（但緊急公文仍
須依個案需要之時限內完成
）。
２、速件：3日。
３、普通件：6日。
４、限期公文：
(１)來文或依其他規定訂有期限
之公文，應依其規定期限辦
理。
(２)來文訂有期限者，如受文機
關收文時已逾文中所訂期限
者，該文得以普通件處理時
限辦理。
(３)變更來文所訂期限者，須聯
繫來文機關確認。
５、涉及政策、法令或需多方會
辦、分辦，且需30日以上方
可辦結之複雜案件，得申請
為專案管制案件。
６、專案管制案件或其他特殊性
案件之處理時限，各機關得
視事實需要自行訂定。

<!-- source-page: 47 -->
## 來源第 47 頁

附 件
-47-

附件4、簽稿會核單





















1.5公分
←→































1公分
←→




2.5公分

（機關全銜）簽稿會核單

案情摘要


主辦單位
總收文號

會辦單位 會核意見及簽章 收會時間 會畢時間































說明：
一、本格式以A4 70～80 GSM(g/m2)以上米色（白色）模造紙或再生紙印
製。
二、中間分隔之多少及寬窄可視需要自行調整。
三、各單位送請會核文件，除仍依照向例在簽、稿上註明：「會○○單
位」外，送會單位較多時，請填列本單，置於簽稿之上隨同附送。
四、送會文件經會辦單位會核後，請有關承辦人員及主管人員在本單內
填列意見並簽名或蓋章。
五、本單「收會時間」欄由會辦單位填註：「會畢時間」欄由主辦單位
填註，會辦單位有2個以上時，僅填最後1個單位之會畢時間。



2.5公分

↑
↓
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
裝
…
…
…
…
…
…
…
…
…
訂
…
…
…
…
…
…
…
…
…
線
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…

↑
↓

<!-- source-page: 48 -->
## 來源第 48 頁

附 件
-48-

附件5、會銜公文會辦單





















1.5公分
←→































1公分
←→




2.5公分

（機關全銜）會銜（文別）會辦單

主辦單位：


機關
類 別
主辦機關 會辦機關 會辦機關

機關名稱



收
發
文
日
期
及
字
號



承
辦


2.5公分
←→
會
辦


審
核



決
行


說明：
一、規定事項涉及2以上機關權責之法規命令，其報院發布及送立法院查
照，主辦機關均應與有關機關會銜辦理，列銜次序以主辦機關在前
，會辦機關在後。
二、2以上機關會銜發布法規命令，由主辦機關依會銜機關多寡，擬妥同
式發布令有關函稿所需份數，於判行後，備函送受會機關判行，並
由最後受會機關按發文所需份數繕印、填註發文字號（不填發文日
期）用印依會稿順序，逆退其他受會機關填註發文字號（不填發文
日期）用印，依序退由主辦機關用印並填註發文日期、文號封發，
並將原稿1份分送受會機關存檔。
三、本格式以A4 70～80 GSM(g/m2)以上米色（白色）模造紙或再生紙印
製。
四、各機關得視會銜機關之多寡自行調整印製。




2.5公分


↑
↓
↑
↓
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
裝
…
…
…
…
…
…
…
…
…
…
…
訂
…
…
…
…
…
…
…
…
…
…
…
線
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…
…

AGENT_LAZYPACK_DOC_TO_MD_SCRIPTS_TESTS_FIXTURES_RECHECK_HANDBOOK_OLD_MD_F2B40A001D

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
  printf '%s\n' "doc-to-md：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "doc-to-md：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "doc-to-md：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "doc-to-md：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/doc-to-md/SKILL.md" && echo "doc-to-md installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
