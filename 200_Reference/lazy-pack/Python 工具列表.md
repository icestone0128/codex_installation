# Python 工具列表

> 這份是 Item 34 共用 Python runtime 的用途索引：每一列寫一個常見的文件或影音情境、它卡在哪裡、會用到哪些工具，以及可以直接交給 Agent 的一段請求。檔名和數字換成你自己的就能用。
>
> 狀態標記（依 `install_python_tools.sh` 的實際清單核對）：
>
> - ✅ **Item 34 已裝**：預設安裝的 Python 套件，裝好 Item 34 就能用，不必再請 Agent 另外安裝。
> - 🍺 **Item 34 系統工具**：macOS 上由 Homebrew 預設安裝；用 `INSTALL_SYSTEM_TOOLS=0` 跑安裝器或不是 macOS 時要自己裝。
> - ➕ **另外要裝**：屬於別的 Item、要加安裝旗標，或是 Item 34 不負責的軟體（例如 Microsoft Word）。
> - 🔑 **要 API key 或會連雲端**：key 放 `{{CODEX_HOME}}/secrets/`，不寫進專案。

---

## Word 文件

| 情境 | 卡在哪 | 會用到 | 可以這樣跟 Agent 說 |
|---|---|---|---|
| 一人一份的通知或證明 | 同一份格式要換幾十個姓名和分數，手動複製很容易漏 | `python-docx` ✅、`openpyxl` ✅ | 「用 roster.xlsx 每一列套 notice-template.docx，把姓名、座號、分數換掉，一人一檔存進 output/，最後告訴我產生了幾份」 |
| 題目版與解答版 | 寫完含解析的版本，還要再手刪一次才變成學生版 | `python-docx` ✅ | 「題目和解析都在 quiz.md。做兩份 Word：學生版只有題目和作答空間，老師版每題後面接解析，兩份的題號要一致」 |
| 把各單元講義裝訂成一冊 | 每個單元一個檔，學期末要合成一本再轉 PDF | `docxcompose` ✅；轉 PDF 用 `docx2pdf` ✅＋Microsoft Word ➕，沒有 Word 就用 LibreOffice ➕ | 「把 handouts/ 裡的 docx 依檔名排序合成 term-pack.docx，每個檔之間換頁；本機有 Word 或 LibreOffice 的話再轉一份 PDF」 |

## Excel 表格

| 情境 | 卡在哪 | 會用到 | 可以這樣跟 Agent 說 |
|---|---|---|---|
| 學期成績與名次 | 每次考完都要重算加權、排名、把不及格標出來 | `openpyxl` ✅ | 「讀 scores.xlsx，平時 40%、段考 60% 算學期成績和名次，低於 60 分的儲存格塗淺紅，另存新檔，不要改原檔」 |
| 每題答對率 | 想知道哪一題最多人錯，手算太慢 | `pandas` ✅、`matplotlib` ✅ | 「answers.xlsx 每列一位學生、每欄一題。算出每題答對率畫成長條圖，再畫一張總分分布直方圖，都存成 PNG」 |
| 一張總表拆給各班 | 全年級一張表，要分別寄給各班導師 | `openpyxl` ✅ | 「依『班級』欄把 all.xlsx 拆成每班一個檔，表頭和欄寬維持原樣」 |
| 分組與座位 | 每次都要重新想組合，還要避開某些人同組 | `openpyxl` ✅ | 「把名單隨機分成 6 組、每組 5 人，名單上標記的兩位不要同組，結果寫進 Excel，一組一欄」 |

## 簡報

| 情境 | 卡在哪 | 會用到 | 可以這樣跟 Agent 說 |
|---|---|---|---|
| 大綱直接變投影片 | 把講義的條列一頁頁貼進簡報很耗時間 | `python-pptx` ✅ | 「outline.md 的每個二級標題做成一頁，標題當頁名、條列當內文，套用 school-template.pptx 的版面」 |
| 一批圖片排成簡報 | 單字圖卡、作品照片要一張張插入 | `python-pptx` ✅、`pillow` ✅ | 「photos/ 每張圖做一頁，等比例置中，圖下方放去掉副檔名的檔名」 |
| 統一字型、加上標誌 | 別人給的簡報字型亂，要逐頁修 | `python-pptx` ✅ | 「把 deck.pptx 的中文字型全部換成 Noto Sans TC（先確認本機有這個字型），每頁右下角放 logo.png，另存新檔」 |

需要版面設計的教學簡報，改用 SOIL 系列簡報技能；這裡的做法適合快速、批次的改動。

## PDF

| 情境 | 卡在哪 | 會用到 | 可以這樣跟 Agent 說 |
|---|---|---|---|
| 合併、抽頁、重排 | 考古題分散在很多個 PDF，只需要其中幾頁 | `pypdf` ✅、`PyMuPDF` ✅ | 「把 past/ 的 PDF 依檔名合成一份，再把第 3 到 6 頁另外存成 part.pdf」 |
| 加浮水印 | 講義只想給特定班級用，怕被轉傳 | `pypdf` ✅、`reportlab` ✅ | 「每頁斜放一行淡灰色的『八年級複習用』，不要蓋到題目；中文字用本機有的字型並嵌入」 |
| 掃描檔變成可搜尋 | 掃描講義是圖片，選不到字，AI 也讀不到 | `ocrmypdf` ✅、Tesseract＋繁中語言包 🍺、Ghostscript 🍺 | 「對 scan.pdf 做繁中加英文 OCR，輸出可搜尋的 PDF，原檔保留」 |
| 某一頁轉成圖片 | 只想把課本某一頁的圖放進學習單 | `PyMuPDF` ✅；也可用 `pdf2image` ✅＋Poppler 🍺 | 「把 book.pdf 第 12 頁轉成 200 dpi 的 PNG，裁掉四周空白」 |

掃描檔要轉成 Markdown 給 AI 讀，改用 Item 18 的 doc-to-md（本機 OCR，不上傳）。

## 圖片、QR 與數學

| 情境 | 卡在哪 | 會用到 | 可以這樣跟 Agent 說 |
|---|---|---|---|
| 一批連結做成 QR | 表單和線上作業的連結要讓學生用手機掃 | `qrcode` ✅、`pillow` ✅ | 「links.txt 每行一個網址，各做一張 QR PNG，檔名用行號，圖下方印出那一行的說明文字」 |
| SVG 轉 PNG | 幾何圖是 SVG，Word 和簡報要放 PNG | `cairosvg` ✅＋cairo 🍺 | 「把 figure.svg 轉成 300 dpi 的 PNG」（macOS 要補 Homebrew 函式庫路徑，Item 61 的 `svg_to_image.py` 已處理） |
| 驗算答案 | 自己出的題目，想確定答案沒算錯 | `sympy` ✅ | 「用 sympy 逐題驗算 answers.md 裡的方程式解，列出對不上的題號」（Item 62 的出題腳本會自動做） |

## 轉成文字給 AI

| 情境 | 卡在哪 | 會用到 | 可以這樣跟 Agent 說 |
|---|---|---|---|
| Office 與 PDF 轉 Markdown | 格式雜亂的檔案直接丟給 AI，結果容易亂 | `markitdown[pdf,docx,pptx,xlsx]` ✅ | 「把 materials/ 裡每個檔轉成同名的 .md，表格保留成 Markdown 表格」 |
| 簡體轉台灣繁體 | 拿到的逐字稿或資料是簡體 | `opencc-python-reimplemented` ✅ | 「把 notes.txt 轉成台灣繁體與台灣用詞，另存新檔」 |

## 影音

| 情境 | 卡在哪 | 會用到 | 可以這樣跟 Agent 說 |
|---|---|---|---|
| 抓 YouTube 現成字幕 | 想要影片的文字稿，又不想自己聽打 | `youtube-transcript-api` ✅、`yt-dlp` ✅ | 「抓這支影片已有的繁中字幕，整理成分段文字；影片沒有字幕就直接告訴我」（整個頻道要建清單時用 Item 31 的字幕收集技能） |
| 自己的錄音轉逐字稿 | 會議、課堂錄音需要有時間戳的文字紀錄 | audio-to-md ➕（Item 33；Groq 優先 🔑，失敗依序改本機 WhisperX、faster-whisper、MacWhisper） | 「用 audio-to-md 把 meeting.m4a 轉成帶時間戳的逐字稿」 |
| 中文辨識交叉檢查 | 正式逐字稿有幾段聽不清楚，想用另一個模型對照 | SenseVoice ➕（Item 29 選用工具） | 「用 SenseVoice 把這段再轉一次，列出和正式逐字稿不同的地方」 |
| 剪掉講話停頓 | 口播影片停頓多，手動粗剪很花時間 | Auto-Editor ✅（Item 34 下載官方版） | 「把 talk.mp4 的長停頓剪掉，畫面比例不變，先輸出預覽版讓我確認」 |
| 字幕燒進影片 | 一般版 FFmpeg 少了 `subtitles`、`drawtext` | FFmpeg Full 🍺（共用 `ffmpeg` wrapper） | 「把 talk.srt 燒進 talk.mp4，解析度和長寬比都不變」 |
| 做標題卡 | 不想為了幾張字卡開剪輯軟體 | ImageMagick 🍺 | 「做一張 1920×1080、深色底白字的中文標題卡，字型用本機有的」 |
| 稿子念成旁白 | 需要配音，但要先決定聲音 | `edge-tts` ✅、ElevenLabs SDK ✅ 🔑，一律經 voice-reply ➕（Item 37） | 「用 voice-reply 女聲把 script.txt 念成 mp3」（一定要講男聲或女聲；機密內容改用本機聲音） |
| 網頁錄成影片 | 動畫網頁要逐格錄成 MP4 | `playwright` ✅＋無頭 Chromium ➕（`INSTALL_PLAYWRIGHT_BROWSER=1`），組成影片用 FFmpeg Full 🍺 | 「把 animation.html 錄成 10 秒 MP4，1920×1080」 |

## 安裝狀態對照

| 項目 | 狀態 | 說明 |
|---|---|---|
| 上面標 ✅ 的 Python 套件 | Item 34 預設安裝 | 全部裝在 `{{CODEX_HOME}}/python-tools/teaching-file-tools/.venv`，三個 Agent 用同一個 `python-tools-python` 呼叫；每次重跑安裝器都升到最新版。 |
| `markitdown` 的 extras | Item 34 預設安裝 | 只裝裸套件會少掉 Word 等格式的依賴；安裝器固定帶 `[pdf,docx,pptx,xlsx]`，驗證器會實際回讀四種格式。 |
| Tesseract、繁中語言包、Ghostscript、Poppler、FFmpeg Full、ImageMagick、cairo | 🍺 Item 34 系統工具 | macOS 預設由 Homebrew 安裝。驗證器的完整模式缺 Tesseract（含語言包）、Ghostscript、Poppler、ImageMagick 或 FFmpeg Full 就失敗；cairo 只回報能不能載入。 |
| Auto-Editor | ✅ Item 34 | 安裝當下查官方最新 release，用 release 公布的 SHA-256 驗證。查不到時會略過、照樣裝其他套件，最後提醒你重跑。 |
| LibreOffice（`soffice`） | ➕ 加 `INSTALL_OFFICE_TOOLS=1` | 沒有 Word 時用來把 Office 檔轉成 PDF。 |
| Microsoft Word | ➕ 自行安裝 | `docx2pdf` 只會驅動 Word。 |
| Playwright 無頭 Chromium | ➕ 加 `INSTALL_PLAYWRIGHT_BROWSER=1` | 解開後約佔 200 MB，錄網頁時才需要。 |
| `pywin32` | 只在 Windows | 安裝器偵測到 Windows 原生 bash（`MINGW`／`MSYS`／`CYGWIN`）才加，macOS、Linux、WSL 不裝。 |
| audio-to-md（Groq＋本機 WhisperX／faster-whisper／MacWhisper） | ➕ Item 33 | 正式轉錄 Groq 優先，失敗或要求只在本機時依序改用 WhisperX、faster-whisper、MacWhisper（兩人以上說話者不經 Groq）；不安裝官方 Python `openai-whisper`。 |
| `whisper-cli`、SenseVoice、`macwhisper-cli` | ➕ Item 29 選用工具 | whisper.cpp 只在明確要快速預覽時用；模型放在 `{{CODEX_HOME}}` 底下的本機資料夾，不進 Git 或雲端硬碟。 |
| voice-reply | ➕ Item 37 | 所有語音合成的入口；先決定男聲或女聲。 |
| Groq、ElevenLabs、Pexels 的 API | 🔑 | key 只放 `{{CODEX_HOME}}/secrets/`；ElevenLabs 超過免費額度會收費，Pexels 免費但有次數上限。 |
| 每個專案各自一個 `.venv` | 不採用 | Item 34 維持一份跨專案、三 Agent 共用的 runtime。 |

---

## 安裝與檢查

安裝步驟見 `34-Python-Tools-全域工具包安裝.md`：先跑 `--dry-run`，把要裝的東西列給使用者看，同意後再正式安裝；裝好後用 `verify_python_tools.py --smoke` 實際產出文件並回讀，確認可以用。
