# 34-Python-Tools-全域工具包安裝

> 依外部教材與各工具官方文件改寫，整理成三 Agent 共用、可重建的全域 Python runtime；詳細出處只記在私有來源登錄。

## 用途

這個安裝包讓 Codex、Claude Code、AntiGravity／Gemini 與所有專案共用同一套 Python 檔案處理工具，而不是每個 Agent 或每個 repo 各自建立一份 `.venv`。

已涵蓋：

- Word：`python-docx`、`docxcompose`
- Excel：`openpyxl`、`xlsxwriter`、`pandas`
- PowerPoint：`python-pptx`
- PDF：`pypdf`、`PyMuPDF`、`pdfplumber`、`pdf2image`、`reportlab`、`fpdf2`、`ocrmypdf`
- 圖片與圖表：`pillow`、`matplotlib`、`qrcode`
- 轉檔與 AI 前處理：`markitdown[pdf,docx,pptx,xlsx]`
- 影音輔助：`edge-tts`、`yt-dlp`、`youtube-transcript-api`、Groq SDK、ElevenLabs SDK、OpenCC
  `opencc-python-reimplemented`（全部安裝時取最新版）
- 影片共用命令：官方 Auto-Editor standalone（安裝時查 GitHub 最新 release，並用 release 公布的 SHA-256 驗證）、FFmpeg Full
  `ffmpeg` / `ffprobe` wrappers；FFmpeg Full 含 `subtitles`、`ass`、
  `drawtext` 與 libass
- Windows Office 自動化項：`pywin32`。這是 Windows-only；安裝腳本只會在 Windows native bash (`MINGW` / `MSYS` / `CYGWIN`) 環境加入，不安裝到 macOS / Linux / WSL runtime。
- 常用技能 runtime wrapper：`audio-to-md`、`voxcpm2-voice-cloner`、`doc-to-md`、`vlm-to-md`

工具用途頁面見同資料夾：

```text
Python 工具列表.md
```

## 建議安裝位置

```text
{{CODEX_HOME}}/python-tools/
{{CODEX_HOME}}/python-tools/teaching-file-tools/.venv/
{{CODEX_HOME}}/python-tools/bin/
```

這個資料夾應放在本機，不要放進 Google Drive / iCloud / Dropbox 同步資料夾。它只放通用教學檔案處理 venv、共用 wrapper 與少量工具快取；大型或技能專屬 runtime 不放進 `python-tools`。

固定邊界：

- 通用 Python 檔案處理 venv：`{{CODEX_HOME}}/python-tools/teaching-file-tools/.venv`
- 共用 wrapper：`{{CODEX_HOME}}/python-tools/bin`
- 三 Agent 中立入口：`{{HOME}}/.local/share/agent-tools/python-tools`，由 LazyPack Item 16 的 chezmoi template 指向本機 `python-tools` runtime
- shell loader：`{{HOME}}/.config/agent-tools/python-tools.env`，由 Item 16 安全載入 `.zshenv`、`.zprofile`、`.profile` 與 `.bash_profile`
- 技能專屬 runtime：`{{CODEX_HOME}}/audio-to-md`、`{{CODEX_HOME}}/whisperx`（WhisperX，Item 29）、`{{CODEX_HOME}}/voxcpm2-voice-cloner`、`{{CODEX_HOME}}/doc-to-md`（內含 `vlm-to-md`；獨立的 `{{CODEX_HOME}}/vlm-to-md` 只在舊安裝出現，doc-to-md 不在時才用）
- uv 套件快取：維持 `{{HOME}}/.cache/uv`，不要搬進 `python-tools`。2026-11-30 以前 Items 02、12 的安裝器會另外建 `{{CODEX_HOME}}/python-tools/.uv-cache`，現在已經沒有程式用它，確認後可以整個移到垃圾桶。
- uv tool 安裝清單與工具環境：維持 `{{HOME}}/.local/share/uv`，不要搬進 `python-tools`
- 其他 `{{HOME}}/.cache/` 模型或工具快取：維持原位，除非單一 skill 文件明確指定自己的本機 runtime cache

每個專案要使用時，呼叫：

```bash
{{CODEX_HOME}}/python-tools/bin/python-tools-python -c "import pandas; print('ok')"
```

安裝 Item 16 後，三個 Agent 都可以直接呼叫同一個指令：

```bash
python-tools-python -c "import pandas; print('ok')"
```

| 執行端 | 共用入口 | 執行方式 |
| --- | --- | --- |
| Codex（ChatGPT 桌面 App）／Codex CLI | `{{HOME}}/.local/share/agent-tools/python-tools/bin` | 由 Agent terminal 直接呼叫 wrapper；若 sandbox 限制寫入，依任務加入最小 writable root |
| Claude Code | 同一個中立 `bin` | 由 Claude terminal 直接呼叫相同 wrapper 名稱 |
| AntiGravity / Gemini CLI | 同一個中立 `bin` | 由 Gemini terminal 直接呼叫相同 wrapper 名稱 |

三個 adapter 的工具行為、參數與輸出完全相同，不需要三份腳本。若某個 Agent 的非互動 shell 沒有載入 profile，執行：

```bash
. "{{HOME}}/.config/agent-tools/python-tools.env"
```

或直接使用中立入口的絕對路徑。不要手動在三個 Agent 的設定檔各加一份 PATH。

## 新電腦完整重建順序

1. 依 Item 16 安裝 chezmoi，執行 `bootstrap-agent-sync.sh --dry-run` 後再 `--apply`。這會建立三個 Agent 的規則／skills 入口、Python bridge、env loader 與不覆蓋既有內容的 zsh／bash profile 標記區塊。
2. 執行本 Item 34 的 `install_python_tools.sh`，在本機重建 Python 3.12 runtime 與核心 wrappers。
3. 需要現有完整 wrapper 組合時，再依下表安裝對應 LazyPack 項目；每個項目都把 wrapper 寫進同一個共用 `bin`。
4. 開新終端或新 Agent 對話，或 source 共用 env loader。
5. 執行 Item 16 bootstrap dry-run、`chezmoi status`、Item 34 驗證腳本與 repo `sync-health.sh`。

Item 16 和 Item 34 的先後可互換：若先跑 Item 16，bridge 會先存在並回報 Item 34 尚未安裝；Item 34 完成後該 bridge 會立即生效。venv 必須在每台電腦重建，不放進 chezmoi、Git、Google Drive、LazyPack 或 Obsidian。

### Wrapper 來源與完整功能

| Wrapper | 來源 | 新電腦如何重建 |
| --- | --- | --- |
| `python-tools-python`、`edge-tts`、`markitdown`、`ocrmypdf`、`yt-dlp`、`auto-editor`、FFmpeg Full `ffmpeg` / `ffprobe` | Item 34 | 執行本 Item 安裝腳本 |
| `cli-hub` | Item 12 | 執行外部工具整合工作流內建 installer |
| `doc-to-md`、`vlm-to-md` | Item 18 | 安裝 Document-to-Markdown skill 與 runtime |
| `voxcpm2-python` | Item 32 | 安裝 VoxCPM2 Voice Cloner runtime |
| `audio-to-md`、`audio-to-md-python` | Item 33 + Item 34 | 先安裝 Audio-to-Markdown runtime，再由 Item 34 建立共用 runtime 入口 |
| `whisper-cli`、`sensevoice-cli`、`macwhisper-cli` | Item 29 | 執行 Video Processing Automation 內建 optional video tools installer |
| `whisperx-python` | Item 29 | 執行 Video Processing Automation 內建 `scripts/install_whisperx.sh`（WhisperX 專用 venv `{{CODEX_HOME}}/whisperx/.venv`） |
| `taigi-teaching-agent` | Item 35 | 執行 Taigi Teaching Agent installer |
| `voice-reply`、專用 `edge-tts` | Item 37 | 安裝 Voice Reply skill 與 runtime；可取代 Item 34 的通用 `edge-tts` wrapper，但仍使用同一共用入口 |

這張表是「和維護者電腦達到同等功能」的重建清單；缺少選用項目時，bridge 仍正常，只會缺少該項目負責的 wrapper。

## 安裝腳本

本 repo 提供可重建腳本：

```text
{{SETUP_REPO}}/200_Reference/scripts/python-tools/install_python_tools.sh
{{SETUP_REPO}}/200_Reference/scripts/python-tools/verify_python_tools.py
```

兩支腳本要放在同一個資料夾：安裝器最後會呼叫旁邊的驗證器做產檔測試，找不到時只做 import 檢查。

先看會做什麼（不安裝、不下載、不寫檔，也不搬舊 runtime）：

```bash
bash "{{SETUP_REPO}}/200_Reference/scripts/python-tools/install_python_tools.sh" --dry-run
bash "{{SETUP_REPO}}/200_Reference/scripts/python-tools/install_python_tools.sh" --help
```

`--dry-run` 會列出 venv 是新建還是沿用、找到的 `uv`、要 `brew install` 的套件、要裝的 Python 套件、會不會下載 Auto-Editor 與 Playwright 瀏覽器、FFmpeg Full wrapper 會指向哪裡，以及舊 runtime 會怎麼處理（搬移、保留或移除 symlink，和正式執行用同一段判斷）。看完沒問題再正式執行：

```bash
bash "{{SETUP_REPO}}/200_Reference/scripts/python-tools/install_python_tools.sh"
```

腳本只認得 `--dry-run` 與 `--help`，其他參數一律結束代碼 2、什麼都不做。舊版會忽略參數直接開始安裝，所以照「每支腳本跑一次 `--help`」的檢查習慣也會真的裝下去；用舊版副本時要注意。

既有的 `teaching-file-tools/.venv` 若是用別的 Python 小版本建的（`pyvenv.cfg` 不是 3.12），腳本在動 Homebrew 或 uv 之前就停下來，什麼都不改；把那個 `.venv` 移到垃圾桶後重跑即可。`uv venv --allow-existing` 遇到這種情況不會報錯，而是把新直譯器寫進去、舊版本的套件資料夾留在原地，變成兩個版本混在一起（2026-11-30 用 3.14 的 venv 實測）。

預設會在 macOS + Homebrew 環境安裝必要系統工具：

```text
tesseract
tesseract-lang
ghostscript
poppler
ffmpeg-full
imagemagick
cairo
```

若只想安裝 Python venv，不動系統工具：

```bash
INSTALL_SYSTEM_TOOLS=0 bash "{{SETUP_REPO}}/200_Reference/scripts/python-tools/install_python_tools.sh"
```

若也要安裝 LibreOffice，讓 `soffice` 可用於 Office 轉檔：

```bash
INSTALL_OFFICE_TOOLS=1 bash "{{SETUP_REPO}}/200_Reference/scripts/python-tools/install_python_tools.sh"
```

Python 套件清單裡也有 `opencv-python-headless`（影片處理的 OpenCV 備援燒字幕）、`playwright`（影片製作的網頁逐格錄成 MP4）、`sympy`（Item 62 出題腳本自動驗答案）與 `cairosvg`（Item 61 幾何配圖把 SVG 轉 PNG；它需要 Homebrew 的 `cairo`，系統工具清單已包含。macOS 上 Python 預設找不到 Homebrew 的函式庫，直接 `import cairosvg` 會報 `cannot load library 'libcairo.2.dylib'`，Item 61 的 `svg_to_image.py` 會自己補上搜尋路徑）。Playwright 的無頭 Chromium 預設不下載，解開後在本機快取約佔 200 MB（2026-11-30 實測 `ms-playwright/chromium_headless_shell-*` 為 206 MB）；要用錄網頁時加旗標重跑一次：

```bash
INSTALL_PLAYWRIGHT_BROWSER=1 bash "{{SETUP_REPO}}/200_Reference/scripts/python-tools/install_python_tools.sh"
```

驗證：

```bash
"{{CODEX_HOME}}/python-tools/bin/python-tools-python" \
  "{{SETUP_REPO}}/200_Reference/scripts/python-tools/verify_python_tools.py"
```

輸出第一行是實際被檢查的直譯器與 venv 路徑；它若不是 `PYTHON_TOOLS_HOME` 底下的 venv（還沒安裝、`PYTHON_TOOLS_HOME` 指錯，或 `python-tools-python` wrapper 指向別的 Python），會印 `FAIL runtime` 並以結束代碼 1 收尾，不會拿別的環境的結果當通過。完整模式另外：

- 每個核心 wrapper 都實際跑一次 `--version`（`ffmpeg`／`ffprobe` 用 `-version`）。wrapper 在、但指向的程式已經不見時，標成 `BROKEN`。
- 預設安裝會裝的系統工具 `tesseract`、`gs`、`pdftoppm`、`magick`，以及 `chi_tra`、`chi_sim`、`eng`、`osd` 語言包，缺一樣就算失敗；`soffice` 要 `INSTALL_OFFICE_TOOLS=1` 才裝，只標 OPTIONAL。
- 另外列出三 Agent bridge 與 `cairosvg` 能否載入 Homebrew 的 cairo（這兩項只回報）。
- Playwright 的無頭 Chromium：先問目前這版 Playwright 要哪一個版本（`playwright install --dry-run`），對照快取裡有沒有那一版、而且下載有完成。從沒裝過只標 OPTIONAL；裝過但版本不符或沒裝完標 `STALE`；問不到要哪一版、而快取裡有裝過的標 `UNVERIFIED`，這兩種都算失敗（從沒裝過時仍標 OPTIONAL，但會印出問不到的原因）。Playwright 升級後舊版會留在快取裡，只看「有沒有一版」會誤判通過，各技能的瀏覽器檢查卻全部失效。補裝：`python-tools-python -m playwright install chromium-headless-shell`。

任何一項失敗，結束代碼就是 1。用 `INSTALL_SYSTEM_TOOLS=0` 或 `INSTALL_AUTO_EDITOR=0` 安裝，或在不是 macOS 的電腦上，`ffmpeg`／`ffprobe`／`auto-editor` wrapper 與上面的系統工具本來就不會有，完整模式一定失敗；這時改用只看 Python 套件的模式：

```bash
"{{CODEX_HOME}}/python-tools/bin/python-tools-python" \
  "{{SETUP_REPO}}/200_Reference/scripts/python-tools/verify_python_tools.py" --packages-only
```

### 實際產檔與回讀驗收

import 與 wrapper 存在只證明套件可載入，不能證明能交付文件。安裝器最後會自動跑 `--packages-only --smoke`，失敗就以結束代碼 1 收尾；平常要單獨重測時：

```bash
"{{CODEX_HOME}}/python-tools/bin/python-tools-python" \
  "{{SETUP_REPO}}/200_Reference/scripts/python-tools/verify_python_tools.py" --smoke
```

測試會離線產出 DOCX、XLSX、PPTX、PDF、圖表與 QR PNG，用 pypdf 數 PDF 頁數、用 PyMuPDF 把 PDF 第 1 頁轉成 PNG，再用 MarkItDown 回讀四種文件的測試標記。四種格式全部回讀完才判定，所以一次就能看到所有壞掉的轉換器；`result.json` 記每個檔案的結果與失敗原因。

結果放在 `{{HOME}}/.local/share/agent-tools/python-tools-smoke/latest/`，可用 `--out <父資料夾>` 換位置。每次都會重建 `latest/`，上一次的結果會被取代；但只取代驗證器自己建立的資料夾（裡面有 `.verify_python_tools` 標記或舊版 `result.json`），`latest` 若是別的東西就停下來、不動它。不連線、不呼叫模型。

smoke 失敗時先重跑一次安裝器：安裝器每次都取最新版，相依套件的回歸常在下一版就修好。仍失敗就回報原始錯誤，不要自己改裝別的套件補救。

這是產檔／回讀測試，不取代中文缺字、版面、公式計算、QR 掃描與實際播放的專案驗收。

YouTube 類任務另需檢查實際使用的 yt-dlp、EJS solver 與 JavaScript runtime，不能只看 Python import；已安裝的 Node 可先評估，不因缺少 Deno 就自動安裝。診斷入口見字幕收集技能的 `scripts/check_youtube_runtime.py`，以同一個共用 Python 呼叫；獨立安裝本 Item 不要求先裝該技能。

### 給 Agent 的執行規則（Codex、Claude、AntiGravity 共用）

三個 Agent 跑的是同一支腳本，差別只在各自的指令核准視窗；下列規則三者相同：

1. **先 `--dry-run`，給使用者看過再裝**：把要 `brew install` 的套件、會下載的 Auto-Editor／Playwright、會搬動的舊 runtime 列給使用者，對方同意才跑正式安裝。Agent 跳出的執行核准由使用者自己按，Agent 不代按。使用者事先排定的自動更新（例如每週更新檢查重跑本安裝器）已經同意過，照排程直接跑，不必每次再問。
2. **只裝進共用 venv**：不用系統 `pip install`、`pip install --user` 或 `sudo pip`。之後某個任務需要清單外的套件，長期要用就加進安裝腳本的 `PIP_PACKAGES` 再重跑；只是臨時用一次，可以 `uv pip install --python "{{CODEX_HOME}}/python-tools/teaching-file-tools/.venv/bin/python" <套件>`，並告訴使用者這個套件不在驗證器的檢查範圍內。
3. **版本交給 uv 決定**：不逐一上網查每個套件、不加 `==` 鎖版本（LazyPack 不寫死版本）。
4. **失敗最多重跑一次**：第二次還失敗就停下來，回報是哪一步、原始錯誤訊息。不自動改用 `sudo`，也不為了繞過錯誤去裝清單外的套件或系統工具。
5. **不自己換執行環境**：不為了裝成功改到 WSL、Docker、另一個 Agent 或別的 Python。Agent 若在沙盒裡執行，裝好的東西只留在沙盒；要在使用者真正的終端機環境跑才會進共用 runtime。Codex sandbox 的 writable roots 見下方踩坑紀錄，由使用者決定是否放寬。

## 既有 runtime 歸檔方式

若本機已安裝舊 runtime：

```text
{{CODEX_HOME}}/voxcpm2-voice-cloner/
{{HOME}}/.audio-to-md/
{{HOME}}/.doc-to-md/
{{HOME}}/.vlm-to-md/
```

安裝腳本會在目標不存在時移到：

```text
{{CODEX_HOME}}/voxcpm2-voice-cloner/
{{CODEX_HOME}}/audio-to-md/
{{CODEX_HOME}}/doc-to-md/
{{CODEX_HOME}}/vlm-to-md/
```

同一個 runtime 有兩份舊資料夾時（例如 `{{HOME}}/.audio-to-md` 和 `{{CODEX_HOME}}/python-tools/audio-to-md`），只搬第一份；第二份留在原地並印出 `keep …`，請自己比對後刪掉較舊的那份。目標已經存在時也一樣，只保留、不覆蓋。

舊入口 symlink 只有在指向 `{{CODEX_HOME}}/<名稱>` 本身，或已經指向不存在的位置時，才會移除（只刪連結，不動資料夾）。指向別處真實安裝的 symlink 會保留，並印出 `leave symlink …`；先把那個資料夾移到 `{{CODEX_HOME}}/<名稱>` 再重跑，否則移除連結會讓工具找不到。整理完成後，下列路徑不應該再有相容 symlink：

```text
{{HOME}}/.audio-to-md
{{HOME}}/.doc-to-md
{{HOME}}/.vlm-to-md
{{CODEX_HOME}}/python-tools/audio-to-md
{{CODEX_HOME}}/python-tools/voxcpm2-voice-cloner
```

技能本身直接呼叫 `{{CODEX_HOME}}/<skill-name>/...`；`{{CODEX_HOME}}/python-tools/bin` 只保留方便跨專案使用的 wrapper。

## 系統相依

Python 套件之外，部分功能需要系統工具：

| 工具 | 用途 | macOS |
| --- | --- | --- |
| Tesseract + language data | `ocrmypdf` OCR，繁中需 `chi_tra` | `brew install tesseract tesseract-lang` |
| Ghostscript / `gs` | `ocrmypdf` 產生 PDF/A 或處理部分 PDF 流程 | `brew install ghostscript` |
| Poppler / `pdftoppm` | `pdf2image` PDF 轉圖 | `brew install poppler` |
| FFmpeg Full | `yt-dlp` 合併影音、libass 字幕、`drawtext`、影片混音 | `brew install ffmpeg-full` |
| ImageMagick | 本機標題卡與圖片前處理 | `brew install imagemagick` |
| cairo | `cairosvg` 把 SVG 轉 PNG（Item 61 幾何配圖） | `brew install cairo` |
| Microsoft Word | `docx2pdf`（只會驅動 Word，沒有 Word 就不能用） | 安裝 Microsoft Office |
| LibreOffice / `soffice` | 沒有 Word 時的 Office 轉 PDF：`soffice --headless --convert-to pdf <檔案>` | `INSTALL_OFFICE_TOOLS=1` 或自行安裝 |

安裝腳本預設會在 macOS + Homebrew 上安裝 `tesseract`、`tesseract-lang`、`ghostscript`、`poppler`、`ffmpeg-full`、`imagemagick` 與 `cairo`，並把 keg-only 的 FFmpeg Full 經共用 wrapper 放到三 Agent 的中立命令入口。LibreOffice / Microsoft Office 屬大型 GUI app 或商業軟體，預設不安裝；需要 `soffice` 時用 `INSTALL_OFFICE_TOOLS=1` 跑腳本，或自行安裝 Microsoft Office / LibreOffice。安裝完系統工具後，通常要重開終端，並對 Codex、Claude、AntiGravity 分別開新對話或重載環境，PATH 才會刷新。

### Tesseract 安裝與 Homebrew 權限修復

先安裝 OCR 主程式、語言包與 Ghostscript：

```bash
brew install tesseract tesseract-lang ghostscript
```

如果安裝長時間停在 `Fetching downloads`、依賴安裝前無進展，或 `brew doctor` 顯示 Homebrew 目錄不可寫，先檢查：

```bash
brew doctor
ls -ld /opt/homebrew "{{HOME}}/Library/Caches/Homebrew" "{{HOME}}/Library/Logs/Homebrew"
```

若 `brew doctor` 顯示下列路徑不可寫：

```text
/opt/homebrew
{{HOME}}/Library/Caches/Homebrew
{{HOME}}/Library/Logs/Homebrew
```

先嘗試不用 sudo 的寫入權限修復：

```bash
chmod -R u+w /opt/homebrew "{{HOME}}/Library/Caches/Homebrew" "{{HOME}}/Library/Logs/Homebrew"
brew doctor
```

若 `brew doctor` 仍顯示 owner 不是目前使用者，才用 sudo 修擁有者。這一步請使用者自己在終端機執行，Agent 不跑 `sudo`：

```bash
sudo chown -R "$(whoami)" /opt/homebrew "{{HOME}}/Library/Caches/Homebrew" "{{HOME}}/Library/Logs/Homebrew"
chmod -R u+w /opt/homebrew "{{HOME}}/Library/Caches/Homebrew" "{{HOME}}/Library/Logs/Homebrew"
brew doctor
```

`brew doctor` 看到 `Your system is ready to brew.` 後，再重跑：

```bash
brew install tesseract tesseract-lang ghostscript
```

驗證 OCR 與繁中語言包：

```bash
tesseract --version
gs --version
tesseract --list-langs | grep -E '^(chi_tra|chi_sim|eng|osd)$'
```

## 本機實作紀錄

本機已完成：

- 建立 `{{CODEX_HOME}}/python-tools/teaching-file-tools/.venv`
- 使用 `uv` 建立 Python 3.12 venv，避開系統最新版 Python 的套件相容風險（Python 3.12 是相容上限，不是鎖定套件版本）
- 安裝來源工具包指定的核心 Python 套件與影音選用套件；`markitdown` 改用 `markitdown[pdf,docx,pptx,xlsx]`，確保 PDF / Word / PowerPoint / Excel 轉 Markdown 依賴完整
- 影音共用工具 Auto-Editor、FFmpeg Full、ImageMagick、Groq SDK、ElevenLabs SDK
  與 OpenCC 一律安裝當下最新版；重跑安裝器即更新
- FFmpeg Full 已驗證 `subtitles`、`ass`、`drawtext`、`loudnorm` 與
  `sidechaincompress`；一般 Homebrew FFmpeg 可並存，但三 Agent PATH
  優先使用共用 Full wrapper
- 安裝 `tesseract`、`tesseract-lang` 與 `ghostscript`（Homebrew 最新版），並確認 `poppler` / `pdftoppm`、`ffmpeg`、`soffice` 可用；語言包包含 `chi_tra`、`chi_sim`、`eng`、`osd`
- 保留 `{{HOME}}/.cache/uv` 與 `{{HOME}}/.local/share/uv` 原位，不移入 `python-tools`
- 將技能 runtime 整理為本機實體資料夾：`{{CODEX_HOME}}/audio-to-md`、`{{CODEX_HOME}}/voxcpm2-voice-cloner`、`{{CODEX_HOME}}/doc-to-md`、`{{CODEX_HOME}}/vlm-to-md`
- 移除舊路徑 symlink，並把實際入口改成對應的 `{{CODEX_HOME}}/<skill-name>` 路徑
- 建立 wrapper：
  - `python-tools-python`
  - `auto-editor`
  - `ffmpeg`
  - `ffprobe`
  - `edge-tts`
  - `cli-hub`
  - `audio-to-md`
  - `audio-to-md-python`
  - `whisper-cli`
  - `sensevoice-cli`
  - `macwhisper-cli`
  - `voxcpm2-python`
  - `doc-to-md`
  - `vlm-to-md`
  - `taigi-teaching-agent`
  - `voice-reply`
- 使用 Item 16 建立 `{{HOME}}/.local/share/agent-tools/python-tools` 中立 bridge 與 `{{HOME}}/.config/agent-tools/python-tools.env`，並確認 Codex、Claude、AntiGravity 的新 shell 都能找到相同 wrapper

本機驗證：

```text
python-tools-python import 驗證：通過，包含 markitdown extras 的 `mammoth`
verify_python_tools.py 系統工具驗證：tesseract / gs / pdftoppm / FFmpeg Full / ffprobe / ImageMagick / soffice 全部 OK
audio-to-md --help：通過
doc-to-md --help：通過
vlm-to-md --help：通過
NotebookLM MCP --help：通過，仍使用 {{HOME}}/.local/share/uv tool 環境
VoxCPM2 doctor：通過，mps=True
```

目前本機 `{{CODEX_HOME}}/python-tools` 只保留通用 venv 與 wrapper；VoxCPM2、Whisper、doc-to-md、vlm-to-md 等技能 runtime 各自放在 `{{CODEX_HOME}}/<skill-name>`。

## 踩坑與修正

- 系統 `python3` 若已是最新版（例如 3.14），部分套件還沒有對應 wheel，不適合直接當教學工具 runtime 基準；改用 `uv venv --python 3.12`。
- `uv` venv 不一定內建 `pip`，不要用 `python -m pip freeze` 當唯一驗證；可用 `uv pip` 或 `importlib.metadata`。
- `markitdown` 只裝裸套件時不一定包含所有文件格式依賴；安裝腳本固定使用 `markitdown[pdf,docx,pptx,xlsx]`，驗證腳本另外檢查 `mammoth`，避免 Word 轉 Markdown 依賴缺漏。
- `{{HOME}}/.cache/uv` 是 uv cache，維持原位；`{{HOME}}/.local/share/uv` 是 uv tool 安裝清單與工具環境，也維持原位。
- `{{HOME}}/.local/share/uv` 不是和 `{{HOME}}/.cache/uv` 重複的快取；它可能包含 `notebooklm-mcp` 這類 uv tool 的可執行環境。若誤移，venv 內的 shebang 與 `bin/python` symlink 會斷，應還原到 `{{HOME}}/.local/share/uv` 或重裝該 uv tool。
- Codex 沙盒不一定能寫 `{{CODEX_HOME}}/python-tools/matplotlib-cache`；wrapper 需在不可寫時 fallback 到 `TMPDIR`。
- Codex sandbox writable roots 是持久安全設定。不要在 LazyPack 安裝腳本中自動改 `{{CODEX_CONFIG}}`；若使用者要讓 Codex 直接寫入 `{{CODEX_HOME}}/audio-to-md`、`{{CODEX_HOME}}/doc-to-md`、`{{CODEX_HOME}}/vlm-to-md` 或 `{{CODEX_HOME}}/python-tools`，應由使用者明確批准後再加入窄範圍 writable roots。
- `brew install tesseract tesseract-lang` 可能長時間卡住；這次實際原因是 Homebrew 目錄權限不可寫。先跑 `brew doctor`，必要時修 `/opt/homebrew`、`{{HOME}}/Library/Caches/Homebrew`、`{{HOME}}/Library/Logs/Homebrew` 的 owner / user write 權限，再重跑安裝。
- Tesseract 主程式、繁中語言包與 Ghostscript 是 OCR 能力的關鍵；只安裝 `ocrmypdf` Python 套件不等於掃描 PDF OCR 可用。
- `pywin32` 只用於 Windows Office COM 自動化；macOS / Linux / WSL runtime 不安裝。若安裝腳本偵測到 Windows native bash (`MINGW` / `MSYS` / `CYGWIN`)，會把 `pywin32` 加進同一個 Windows venv。
- 搬移或跨機同步 `.venv` 會受到作業系統、CPU、Python ABI 與絕對路徑影響；每台電腦都應重建 runtime。只對 runtime 根目錄建立中立 bridge，不對 venv 內部檔案建立相容 symlink。
- 直接把整份 `.zshenv`、`.zprofile`、`.profile` 或 `.bash_profile` 收進 chezmoi 會覆蓋使用者既有 API key loader、Homebrew 或 alias；Item 16 使用 `modify_` scripts，只維護 `agent-python-tools` 標記區塊，遇到不完整或重複標記會停止。
- Agent 對話在啟動時取得 PATH；安裝完成後既有對話可能看不到新 wrapper。開新對話／終端，或 source `{{HOME}}/.config/agent-tools/python-tools.env`。
- Homebrew `ffmpeg-full` 是 keg-only，不能假設 `/opt/homebrew/bin/ffmpeg`
  會自動變成 Full build；Item 34 固定建立共用 `ffmpeg` / `ffprobe`
  wrapper，避免 `subtitles` / `drawtext` 因 PATH 又落回精簡版。wrapper 指向
  `brew --prefix ffmpeg-full` 回報的位置（Apple Silicon 在 `/opt/homebrew/opt`，
  Intel Mac 在 `/usr/local/opt`），不寫死其中一個。
- 查 Auto-Editor 最新 release 要呼叫 GitHub API，未登入時每小時有次數限制，網路不穩也會失敗。
  舊版在這一步失敗會讓整支安裝器中止，Python 套件一個都沒裝；現在會印
  `Auto-Editor skipped`，照樣裝完 Python 套件、跑完驗證，最後以結束代碼 1 提醒
  （原本的 `auto-editor` 若存在會保留）。稍後重跑即可。
- Auto-Editor 的 PyPI 版可能落後官方 standalone release；Item 34 在安裝當下查
  GitHub 最新 release，用 release 公布的 SHA-256 驗證後安裝官方 binary，不再從
  user-level Python 找舊版。
- `uv venv --allow-existing` 換 Python 小版本時不會報錯：新直譯器寫進去，舊版本的
  `lib/python3.X` 留著，變成混合環境。安裝器先讀 `pyvenv.cfg`，版本不是 3.12 就停。
- 用官方 uv 安裝程式裝的 `uv` 在 `{{HOME}}/.local/bin`，裝完前就開著的終端機 PATH
  可能還沒有它；安裝器會直接找這個位置，不會再用 Homebrew 多裝一份。Homebrew 裝完
  `uv` 後仍找不到時，安裝器會明講要開新終端或新 Agent 對話，不會默默結束。
- 相依套件的新版也可能讓轉換器壞掉而 import 照樣成功：2026-11-29 lxml 6.2.0 讓
  BeautifulSoup 的 XML 解析丟掉命名空間前綴，MarkItDown 前處理 DOCX 後 mammoth 找不到
  `w:body`，每份 DOCX 都回讀失敗；只跑 import 檢查的週檢查照樣通過。lxml 6.2.1 已修。
  所以安裝器最後一定跑 `--smoke`，失敗時先重跑安裝器取下一版。
- `yt-dlp` 是用 pip 裝進共用 venv 的，`yt-dlp -U` 不會更新它，只會回一句「用 pip 安裝的請用 pip 更新」
  （本機 `--help` 的 `-U` 說明就是這句）。YouTube 改版後下載突然壞掉時，經使用者同意重跑本安裝器，
  它會把 `yt-dlp[default]` 連同 EJS solver 一起升到最新版；不要另外用 Homebrew 或 `pip install --user`
  再裝一份，PATH 上多一份舊版反而會蓋過共用 wrapper。
- `edge-tts` wrapper 會把文字送到微軟的雲端合成。這個 wrapper 是給技能內部使用的；
  Agent 要產生語音一律經 `voice-reply`（Item 37），機密文字改用本機聲音。
- 不安裝官方 Python `openai-whisper`：現有 faster-whisper 與
  whisper.cpp 已分別覆蓋本機正式備援與明確快速預覽，避免加入 PyTorch
  與另一份重複的大型模型。正式 STT 的第一順位仍是 Groq
  `whisper-large-v3-turbo`；`whisper-cli` 是 whisper.cpp 的命令，不是
  官方 Python `whisper`。
- `.zprofile`、Homebrew 或 user-level Python 可能在 `.zshenv` 之後再次 prepend PATH，讓舊版同名指令先被找到。Item 16 讓同一 loader 在後續 profile 再執行；loader 會去除重複 bridge 路徑並把它放回最前面。
- 技能專屬 runtime 不應集中到 `python-tools`。`python-tools` 是通用 Python 工具包；`audio-to-md`、`voxcpm2-voice-cloner`、`doc-to-md`、`vlm-to-md` 應保留在 `{{CODEX_HOME}}/<skill-name>`，再由 `{{CODEX_HOME}}/python-tools/bin` 提供跨專案 wrapper。

## 安裝後檢查清單

```bash
test ! -e "{{HOME}}/.audio-to-md"
test ! -e "{{HOME}}/.doc-to-md"
test ! -e "{{HOME}}/.vlm-to-md"
test ! -e "{{CODEX_HOME}}/python-tools/audio-to-md"
test ! -e "{{CODEX_HOME}}/python-tools/voxcpm2-voice-cloner"
test ! -d "{{CODEX_HOME}}/python-tools/uv"
test -d "{{HOME}}/.cache/uv"
test -d "{{HOME}}/.local/share/uv"
test -L "{{HOME}}/.local/share/agent-tools/python-tools"
test "$(readlink "{{HOME}}/.local/share/agent-tools/python-tools")" = "{{CODEX_HOME}}/python-tools"
test -f "{{HOME}}/.config/agent-tools/python-tools.env"
zsh -lc 'command -v python-tools-python'

"{{CODEX_HOME}}/python-tools/bin/python-tools-python" \
  "{{SETUP_REPO}}/200_Reference/scripts/python-tools/verify_python_tools.py" --smoke
"{{CODEX_HOME}}/audio-to-md/audio-to-md" --help
"{{CODEX_HOME}}/doc-to-md/doc-to-md" --help
"{{CODEX_HOME}}/python-tools/bin/vlm-to-md" --help
"{{CODEX_HOME}}/voxcpm2-voice-cloner/.venv/bin/python" \
  "{{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/scripts/voice_cloner.py" doctor
"{{HOME}}/.local/bin/notebooklm-mcp" --help
tesseract --list-langs | grep -E '^(chi_tra|chi_sim|eng|osd)$'
gs --version
```

`vlm-to-md` 現在隨 Item 18 的 doc-to-md 一起安裝，實體在 `{{CODEX_HOME}}/doc-to-md/vlm-to-md`；獨立的 `{{CODEX_HOME}}/vlm-to-md` 只是舊安裝，新電腦不會有，所以檢查共用 wrapper 而不是舊路徑。

若 `verify_python_tools.py` 顯示 `MISSING tesseract` 或 `MISSING gs`（結束代碼 1），代表 Python 套件已裝好，但掃描 PDF OCR 還缺系統工具；安裝 `tesseract`、語言包與 `ghostscript` 後再重跑驗證。顯示 `BROKEN` 的 wrapper 代表它指向的程式已經不見（例如 venv 重建過、ffmpeg-full 被移除），重跑本安裝器會重寫 wrapper。若已安裝但仍找不到，重開終端機或確認 `/opt/homebrew/bin` 在 PATH 內。

## 內建安裝腳本內容

以下內容與 repo 腳本 `200_Reference/scripts/python-tools/install_python_tools.sh` 等價；下載者也可以直接使用 repo 腳本。

<!-- BEGIN EMBEDDED_SCRIPT:install_python_tools.sh -->

```bash
#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage: install_python_tools.sh [--dry-run] [--help]

Builds the shared Python runtime used by Codex, Claude Code and AntiGravity:
  $PYTHON_TOOLS_HOME/teaching-file-tools/.venv  (Python 3.12, every package at its newest release)
  $PYTHON_TOOLS_HOME/bin                       (python-tools-python and the other wrappers)
then runs verify_python_tools.py --packages-only --smoke from the same folder.

Options:
  --dry-run   Print what would be installed, downloaded, written and moved; change nothing.
  -h, --help  Show this help and exit without changing anything.

Environment (defaults in brackets):
  CODEX_HOME                  [~/.codex]
  PYTHON_TOOLS_HOME           [$CODEX_HOME/python-tools]
  UV_BIN                      [first uv found on PATH, ~/.local/bin, /opt/homebrew/bin, /usr/local/bin]
  INSTALL_SYSTEM_TOOLS=1      macOS: brew install the OCR, PDF, FFmpeg Full, ImageMagick and cairo formulae
  INSTALL_OFFICE_TOOLS=0      macOS: also brew install --cask libreoffice (soffice)
  INSTALL_AUTO_EDITOR=1       download the newest official Auto-Editor binary and check its SHA-256
  INSTALL_PLAYWRIGHT_BROWSER=0  download Playwright's headless Chromium (about 200 MB on disk)

An existing venv built for another Python minor version stops the run before anything changes.
A failed Homebrew or Auto-Editor step is skipped: the Python packages are still installed and
verified, then the run lists the skipped steps and exits with code 1.
USAGE
}

DRY_RUN=0
for arg in "$@"; do
  case "$arg" in
    -h|--help) usage; exit 0 ;;
    --dry-run) DRY_RUN=1 ;;
    *) printf 'install_python_tools.sh: unknown option: %s\n\n' "$arg" >&2; usage >&2; exit 2 ;;
  esac
done

CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"
PYTHON_TOOLS_HOME="${PYTHON_TOOLS_HOME:-$CODEX_HOME/python-tools}"
PYTHON_TOOLS_VENV="$PYTHON_TOOLS_HOME/teaching-file-tools/.venv"
UV_BIN="${UV_BIN:-}"
INSTALL_SYSTEM_TOOLS="${INSTALL_SYSTEM_TOOLS:-1}"
INSTALL_OFFICE_TOOLS="${INSTALL_OFFICE_TOOLS:-0}"
INSTALL_AUTO_EDITOR="${INSTALL_AUTO_EDITOR:-1}"
# Playwright's headless Chromium (about 200 MB once unpacked into the Playwright cache) is opt-in,
# like LibreOffice: INSTALL_PLAYWRIGHT_BROWSER=1 downloads it after the pip step.
INSTALL_PLAYWRIGHT_BROWSER="${INSTALL_PLAYWRIGHT_BROWSER:-0}"
# Python 3.12 is a compatibility ceiling, not a version pin: several teaching/media packages
# do not yet ship wheels for the newest system Python. All packages below install latest.
PYTHON_SERIES="3.12"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
VERIFY_SCRIPT="$SCRIPT_DIR/verify_python_tools.py"

BREW_FORMULAE=(tesseract tesseract-lang ghostscript poppler ffmpeg-full imagemagick cairo)
PIP_PACKAGES=(
  python-docx docxcompose openpyxl xlsxwriter pandas python-pptx
  pypdf PyMuPDF pdfplumber pdf2image reportlab fpdf2 pillow matplotlib
  qrcode 'markitdown[pdf,docx,pptx,xlsx]' ocrmypdf docx2pdf edge-tts 'yt-dlp[default]' youtube-transcript-api
  groq elevenlabs opencc-python-reimplemented opencv-python-headless playwright cairosvg sympy
)
case "$(uname -s)" in
  MINGW*|MSYS*|CYGWIN*) PIP_PACKAGES+=(pywin32) ;;
esac
VENV_COMMAND_WRAPPERS=(edge-tts markitdown ocrmypdf yt-dlp)

log() {
  printf '[python-tools] %s\n' "$*"
}

is_macos() {
  [ "$(uname -s)" = "Darwin" ]
}

# Minor series ("3.12") recorded in the venv's pyvenv.cfg; empty when there is no pyvenv.cfg.
venv_python_series() {
  local cfg="$PYTHON_TOOLS_VENV/pyvenv.cfg"
  [ -f "$cfg" ] || return 0
  awk -F'=' '/^[[:space:]]*(version_info|version)[[:space:]]*=/ {
    gsub(/[[:space:]]/, "", $2); split($2, part, "."); print part[1] "." part[2]; exit
  }' "$cfg"
}

# uv venv --allow-existing rewrites pyvenv.cfg and bin/python for the new interpreter but keeps
# the old lib/pythonX.Y tree, so a venv from another minor version would end up mixed.
# Reads pyvenv.cfg only, so a venv whose base Python was removed can still be repaired in place.
check_existing_venv() {
  VENV_STATE="create"
  [ -e "$PYTHON_TOOLS_VENV" ] || return 0
  local series
  series="$(venv_python_series)"
  if [ -z "$series" ]; then
    if [ -d "$PYTHON_TOOLS_VENV" ] && [ -z "$(ls -A "$PYTHON_TOOLS_VENV")" ]; then
      return 0
    fi
    printf 'Stop: %s exists but has no pyvenv.cfg naming a Python version, so it is not a usable virtual environment.\nNothing was changed. Move it to the Trash or elsewhere, then rerun.\n' "$PYTHON_TOOLS_VENV" >&2
    return 1
  fi
  if [ "$series" != "$PYTHON_SERIES" ]; then
    printf 'Stop: the existing venv %s was built for Python %s, not %s.\nNothing was changed. Move that .venv to the Trash, then rerun to rebuild it.\n' "$PYTHON_TOOLS_VENV" "$series" "$PYTHON_SERIES" >&2
    return 1
  fi
  VENV_STATE="reuse"
}

find_uv() {
  local candidate
  if [ -n "$UV_BIN" ]; then
    printf '%s\n' "$UV_BIN"
    return 0
  fi
  if command -v uv >/dev/null 2>&1; then
    command -v uv
    return 0
  fi
  # ~/.local/bin is where the official standalone uv installer puts it; a terminal opened
  # before that install may not have it on PATH yet.
  for candidate in "$HOME/.local/bin/uv" /opt/homebrew/bin/uv /usr/local/bin/uv; do
    if [ -x "$candidate" ]; then
      printf '%s\n' "$candidate"
      return 0
    fi
  done
  return 0
}

# Physical path of a directory (symlinks resolved); empty when it does not exist.
physical_dir() {
  (cd "$1" 2>/dev/null && pwd -P) || true
}

LEGACY_CLAIMED=" "

# Move an old skill runtime folder to $CODEX_HOME/<name> unless that destination exists.
# In plan mode a destination claimed by an earlier move counts as taken, so the plan
# matches what the real run does when two old copies of the same runtime exist.
legacy_dir() {
  local mode="$1" src="$2" name="$3" dest="$CODEX_HOME/$3" taken
  if [ ! -d "$src" ] || [ -L "$src" ]; then
    return 0
  fi
  case "$LEGACY_CLAIMED" in
    *" $name "*) taken=1 ;;
    *) if [ -e "$dest" ]; then taken=1; else taken=0; fi ;;
  esac
  if [ "$taken" = "1" ]; then
    printf 'keep %s (%s already exists; compare the two and remove the older one yourself)\n' "$src" "$dest"
    return 0
  fi
  LEGACY_CLAIMED="$LEGACY_CLAIMED$name "
  if [ "$mode" = "plan" ]; then
    printf 'move %s -> %s\n' "$src" "$dest"
  else
    mkdir -p "$CODEX_HOME"
    mv "$src" "$dest"
  fi
}

# Drop an old compatibility symlink only when it points at $CODEX_HOME/<name> or at nothing.
# A link to some other real install is left alone: removing it would cut the tool off.
legacy_link() {
  local mode="$1" link="$2" name="$3" dest="$CODEX_HOME/$3" target
  if [ ! -L "$link" ]; then
    return 0
  fi
  target="$(physical_dir "$link")"
  if [ ! -e "$link" ] || { [ -n "$target" ] && [ "$target" = "$(physical_dir "$dest")" ]; }; then
    if [ "$mode" = "plan" ]; then
      printf 'remove symlink %s (it points to %s or nowhere)\n' "$link" "$dest"
    else
      # rm on a symlink deletes only the link, never the folder it points to; the check above
      # guarantees that folder is $CODEX_HOME/<name> itself, or that the link is dangling.
      rm "$link"
    fi
    return 0
  fi
  printf 'leave symlink %s: it points to %s, not %s. Move that folder to %s yourself, then rerun.\n' \
    "$link" "$(readlink "$link")" "$dest" "$dest"
}

# Same order as the original moves: each runtime's old home folder first, then its symlink.
migrate_legacy_runtimes() {
  local mode="$1"
  LEGACY_CLAIMED=" "
  legacy_dir "$mode" "$HOME/.audio-to-md" audio-to-md
  legacy_link "$mode" "$HOME/.audio-to-md" audio-to-md
  legacy_dir "$mode" "$PYTHON_TOOLS_HOME/audio-to-md" audio-to-md
  legacy_dir "$mode" "$PYTHON_TOOLS_HOME/voxcpm2-voice-cloner" voxcpm2-voice-cloner
  legacy_dir "$mode" "$HOME/.doc-to-md" doc-to-md
  legacy_link "$mode" "$HOME/.doc-to-md" doc-to-md
  legacy_dir "$mode" "$HOME/.vlm-to-md" vlm-to-md
  legacy_link "$mode" "$HOME/.vlm-to-md" vlm-to-md
}

# Homebrew's ffmpeg-full is keg-only, so its bin folder is never on PATH; the prefix differs
# between Apple Silicon (/opt/homebrew) and Intel (/usr/local) Homebrew. Empty when not installed.
ffmpeg_full_bin() {
  local brew_prefix="" dir
  if command -v brew >/dev/null 2>&1; then
    brew_prefix="$(brew --prefix ffmpeg-full 2>/dev/null || true)"
  fi
  for dir in ${brew_prefix:+"$brew_prefix/bin"} /opt/homebrew/opt/ffmpeg-full/bin /usr/local/opt/ffmpeg-full/bin; do
    if [ -x "$dir/ffmpeg" ] && [ -x "$dir/ffprobe" ]; then
      printf '%s\n' "$dir"
      return 0
    fi
  done
  return 0
}

print_plan() {
  echo "Dry run: nothing is installed, downloaded, written or moved."
  echo "Runtime home:  $PYTHON_TOOLS_HOME"
  echo "Venv:          $PYTHON_TOOLS_VENV (Python $PYTHON_SERIES; $VENV_STATE)"
  local found_uv wrappers ffmpeg_dir moves
  found_uv="$(find_uv)"
  if [ -n "$found_uv" ]; then
    echo "uv:            $found_uv"
  elif is_macos && command -v brew >/dev/null 2>&1; then
    echo "uv:            not found; would run: brew install uv"
  else
    echo "uv:            not found; the real run stops and asks you to install uv first"
  fi
  if [ "$INSTALL_SYSTEM_TOOLS" = "1" ] && is_macos; then
    echo "Homebrew:      brew install ${BREW_FORMULAE[*]}"
    if [ "$INSTALL_OFFICE_TOOLS" = "1" ]; then
      echo "Homebrew cask: brew install --cask libreoffice"
    fi
  elif [ "$INSTALL_SYSTEM_TOOLS" = "1" ]; then
    echo "Homebrew:      skipped (system tools are installed on macOS only)"
  else
    echo "Homebrew:      skipped (INSTALL_SYSTEM_TOOLS=$INSTALL_SYSTEM_TOOLS)"
  fi
  if [ "$INSTALL_AUTO_EDITOR" = "1" ]; then
    echo "Auto-Editor:   newest GitHub release binary, checked against its published SHA-256"
  else
    echo "Auto-Editor:   skipped (INSTALL_AUTO_EDITOR=$INSTALL_AUTO_EDITOR)"
  fi
  echo "uv pip install --upgrade: ${PIP_PACKAGES[*]}"
  if [ "$INSTALL_PLAYWRIGHT_BROWSER" = "1" ]; then
    echo "Playwright:    python -m playwright install chromium-headless-shell"
  else
    echo "Playwright:    browser not downloaded (INSTALL_PLAYWRIGHT_BROWSER=$INSTALL_PLAYWRIGHT_BROWSER)"
  fi
  wrappers="python-tools-python ${VENV_COMMAND_WRAPPERS[*]}"
  if [ "$INSTALL_AUTO_EDITOR" = "1" ] || [ -x "$PYTHON_TOOLS_HOME/bin/auto-editor" ]; then
    wrappers="$wrappers auto-editor"
  fi
  echo "Wrappers:      $PYTHON_TOOLS_HOME/bin: $wrappers, plus wrappers for skill runtimes that exist"
  ffmpeg_dir="$(ffmpeg_full_bin)"
  if [ -n "$ffmpeg_dir" ]; then
    echo "FFmpeg Full:   ffmpeg and ffprobe wrappers -> $ffmpeg_dir"
  elif [ "$INSTALL_SYSTEM_TOOLS" = "1" ] && is_macos; then
    echo "FFmpeg Full:   ffmpeg and ffprobe wrappers after brew installs ffmpeg-full"
  else
    echo "FFmpeg Full:   not found; no ffmpeg/ffprobe wrappers will be written"
  fi
  moves="$(migrate_legacy_runtimes plan)"
  if [ -n "$moves" ]; then
    echo "Legacy runtimes:"
    printf '%s\n' "$moves" | sed 's/^/  /'
  fi
  if [ -f "$VERIFY_SCRIPT" ]; then
    echo "Verify:        python-tools-python $VERIFY_SCRIPT --packages-only --smoke"
  else
    echo "Verify:        import check only ($VERIFY_SCRIPT not found next to this installer)"
  fi
}

# Read-only and first: a mismatched venv stops the run before Homebrew or uv change anything.
check_existing_venv

if [ "$DRY_RUN" = "1" ]; then
  print_plan
  exit 0
fi

# Steps that failed but did not stop the run, one "  - ..." line each; printed before exit 1.
# A plain string, not an array: macOS /bin/bash 3.2 with set -u rejects "${empty[@]}".
FAILED_STEPS=""

record_failed_step() {
  FAILED_STEPS="$FAILED_STEPS  - $1
"
}

report_failed_steps() {
  if [ -n "$FAILED_STEPS" ]; then
    printf 'These steps failed and were skipped (see the log above); fix them and rerun this installer:\n%s' "$FAILED_STEPS" >&2
  fi
}

# set -e ends the run at the first unhandled failure (uv venv, uv pip install, brew install uv,
# Playwright, the import check). The EXIT trap still prints the steps skipped before that point,
# and says the run was cut short, while keeping the original exit code (works in bash 3.2).
# Deliberate exits set RUN_EXIT_HANDLED=1 first, after printing their own message.
RUN_EXIT_HANDLED=0
on_installer_exit() {
  # Expanded before `local` runs, so this is still the exit status the trap was called with.
  local code=$?
  if [ "$code" -ne 0 ] && [ "$RUN_EXIT_HANDLED" != "1" ]; then
    printf 'Stopped: a step failed with exit code %s (see the output above); the steps after it did not run.\n' "$code" >&2
  fi
  if [ "$code" -ne 0 ]; then
    report_failed_steps
  fi
}
trap on_installer_exit EXIT

# A missing brew or a failed brew install must not stop the Python packages from installing:
# each failure is recorded and the run ends with exit code 1, like Auto-Editor below.
install_macos_system_tools() {
  if ! is_macos; then
    log "INSTALL_SYSTEM_TOOLS=1 is currently implemented for macOS/Homebrew only; skipping OS packages."
    return 0
  fi
  if ! command -v brew >/dev/null 2>&1; then
    log "Homebrew skipped: brew was not found; continuing with the Python packages"
    record_failed_step "Homebrew: brew not found, so ${BREW_FORMULAE[*]} were not installed. Install Homebrew first."
    return 0
  fi

  log "installing macOS system tools: ${BREW_FORMULAE[*]}"
  if ! brew install "${BREW_FORMULAE[@]}"; then
    log "Homebrew skipped: brew install failed; continuing with the Python packages"
    record_failed_step "Homebrew: brew install ${BREW_FORMULAE[*]} failed."
  fi

  if [ "$INSTALL_OFFICE_TOOLS" = "1" ]; then
    log "installing LibreOffice for soffice/docx conversion support"
    if ! brew install --cask libreoffice; then
      log "LibreOffice skipped: brew install --cask libreoffice failed; continuing with the Python packages"
      record_failed_step "LibreOffice: brew install --cask libreoffice failed."
    fi
  fi
}

if [ "$INSTALL_SYSTEM_TOOLS" = "1" ]; then
  install_macos_system_tools
fi

UV_BIN="$(find_uv)"
if [ -z "$UV_BIN" ]; then
  if is_macos && command -v brew >/dev/null 2>&1; then
    log "uv not found; installing uv with Homebrew"
    brew install uv
    UV_BIN="$(command -v uv || true)"
    if [ -z "$UV_BIN" ] && [ -x "$(brew --prefix)/bin/uv" ]; then
      UV_BIN="$(brew --prefix)/bin/uv"
    fi
    if [ -z "$UV_BIN" ]; then
      echo "uv was installed, but this shell cannot find it. Open a new terminal or Agent conversation, then rerun." >&2
      RUN_EXIT_HANDLED=1
      exit 1
    fi
  else
    echo "uv is required. Install uv first, then rerun this script." >&2
    RUN_EXIT_HANDLED=1
    exit 1
  fi
fi
log "uv: $UV_BIN"

mkdir -p "$PYTHON_TOOLS_HOME/bin" "$PYTHON_TOOLS_HOME/matplotlib-cache"

# --allow-existing reuses the venv instead of failing; uv refuses to recreate one without --clear.
# check_existing_venv above already stopped the run if that venv belongs to another Python.
"$UV_BIN" venv --allow-existing --python "$PYTHON_SERIES" "$PYTHON_TOOLS_VENV"

# Resolve the newest stable GitHub release asset and its SHA-256 digest at install time.
# Prints "<download-url> <sha256> <tag>"; fails (non-zero) when the API cannot be read, the
# asset is missing, or GitHub publishes no digest.
github_latest_asset() {
  local repo="$1" asset="$2"
  curl --http1.1 -fsSL --retry 5 --retry-delay 2 \
    -H "Accept: application/vnd.github+json" \
    "https://api.github.com/repos/$repo/releases/latest" \
    | "$PYTHON_TOOLS_VENV/bin/python" -c '
import json, sys
asset = sys.argv[1]
try:
    release = json.load(sys.stdin)
except ValueError:
    sys.exit("could not read the GitHub release API (rate limit or network?)")
for item in release.get("assets", []):
    if item.get("name") == asset:
        digest = (item.get("digest") or "").removeprefix("sha256:")
        if not digest:
            sys.exit("release asset has no published SHA-256 digest: " + asset)
        print(item["browser_download_url"], digest, release.get("tag_name", ""))
        break
else:
    sys.exit("asset not found in latest release: " + asset)
' "$asset"
}

install_auto_editor() {
  # Declared apart from the assignments below so `|| return 1` still sees each command's status.
  local os arch asset release_info url digest tag target temp_dir archive attempt
  os="$(uname -s)"
  arch="$(uname -m)"
  case "$os/$arch" in
    Darwin/arm64) asset="auto-editor-macos-arm64" ;;
    Darwin/x86_64) asset="auto-editor-macos-x86_64" ;;
    Linux/aarch64|Linux/arm64) asset="auto-editor-linux-aarch64" ;;
    Linux/x86_64) asset="auto-editor-linux-x86_64" ;;
    *)
      log "No official Auto-Editor binary for $os/$arch; install the official release manually."
      return 0
      ;;
  esac

  # Called from an `if`, where set -e is off, so every step checks its own result.
  release_info="$(github_latest_asset "WyattBlue/auto-editor" "$asset")" || return 1
  read -r url digest tag <<< "$release_info"
  if [ -z "$url" ] || [ -z "$digest" ]; then
    return 1
  fi
  log "Auto-Editor latest release: $tag"
  target="$PYTHON_TOOLS_HOME/bin/auto-editor"
  # The installed binary is the release asset itself, so a matching digest means it is current.
  if [ -f "$target" ] && [ "$(sha256_of "$target")" = "$digest" ]; then
    log "Auto-Editor $tag already installed; skipping download"
    return 0
  fi
  temp_dir="$(mktemp -d)" || return 1
  archive="$temp_dir/$asset"
  # Slow or flaky mirrors reset the connection mid-transfer; resume instead of starting over.
  attempt=1
  until curl --http1.1 -fL --retry 5 --retry-delay 2 --retry-all-errors -C - "$url" -o "$archive"; do
    if [ "$attempt" -ge 5 ]; then
      rm -rf "$temp_dir"
      log "Auto-Editor download failed after $attempt attempts"
      return 1
    fi
    attempt=$((attempt + 1))
    log "Auto-Editor download interrupted; resuming (attempt $attempt)"
    sleep 5
  done
  if [ "$(sha256_of "$archive")" != "$digest" ]; then
    rm -rf "$temp_dir"
    log "Auto-Editor SHA-256 mismatch; refusing to install"
    return 1
  fi
  if ! install -m 755 "$archive" "$target"; then
    rm -rf "$temp_dir"
    return 1
  fi
  rm -rf "$temp_dir"
}

sha256_of() {
  if command -v shasum >/dev/null 2>&1; then
    shasum -a 256 "$1" | awk '{print $1}'
  else
    sha256sum "$1" | awk '{print $1}'
  fi
}

# A GitHub API limit or network hiccup must not stop the Python packages from installing;
# the run carries on and ends with exit code 1 so the skipped Auto-Editor is not missed.
if [ "$INSTALL_AUTO_EDITOR" = "1" ]; then
  if ! install_auto_editor; then
    record_failed_step "Auto-Editor: not installed or updated; an older auto-editor, if present, was kept."
    log "Auto-Editor skipped: the GitHub release lookup, download or SHA-256 check failed; continuing with the Python packages"
  fi
fi

"$UV_BIN" pip install --upgrade --python "$PYTHON_TOOLS_VENV/bin/python" "${PIP_PACKAGES[@]}"

if [ "$INSTALL_PLAYWRIGHT_BROWSER" = "1" ]; then
  log "installing Playwright headless Chromium for HTML frame capture"
  "$PYTHON_TOOLS_VENV/bin/python" -m playwright install chromium-headless-shell
fi

cat > "$PYTHON_TOOLS_HOME/bin/python-tools-python" <<SH
#!/usr/bin/env bash
set -euo pipefail
CACHE_ROOT="\${MPLCONFIGDIR:-$PYTHON_TOOLS_HOME/matplotlib-cache}"
if [ ! -d "\$CACHE_ROOT" ] || [ ! -w "\$CACHE_ROOT" ]; then
  CACHE_ROOT="\${TMPDIR:-/tmp}/codex-python-tools-matplotlib-cache"
  mkdir -p "\$CACHE_ROOT"
fi
export MPLCONFIGDIR="\$CACHE_ROOT"
exec "$PYTHON_TOOLS_VENV/bin/python" "\$@"
SH
chmod +x "$PYTHON_TOOLS_HOME/bin/python-tools-python"

write_venv_command_wrapper() {
  local command_name="$1"
  if [ ! -x "$PYTHON_TOOLS_VENV/bin/$command_name" ]; then
    return
  fi
  cat > "$PYTHON_TOOLS_HOME/bin/$command_name" <<SH
#!/usr/bin/env bash
set -euo pipefail
exec "$PYTHON_TOOLS_VENV/bin/$command_name" "\$@"
SH
  chmod +x "$PYTHON_TOOLS_HOME/bin/$command_name"
}

for command_name in "${VENV_COMMAND_WRAPPERS[@]}"; do
  write_venv_command_wrapper "$command_name"
done

FFMPEG_FULL_BIN="$(ffmpeg_full_bin)"
if [ -n "$FFMPEG_FULL_BIN" ]; then
  for command_name in ffmpeg ffprobe; do
    cat > "$PYTHON_TOOLS_HOME/bin/$command_name" <<SH
#!/usr/bin/env bash
set -euo pipefail
exec "$FFMPEG_FULL_BIN/$command_name" "\$@"
SH
    chmod +x "$PYTHON_TOOLS_HOME/bin/$command_name"
  done
elif [ "$INSTALL_SYSTEM_TOOLS" = "1" ] && is_macos; then
  log "ffmpeg-full not found after the Homebrew step; ffmpeg/ffprobe wrappers were not written"
fi

migrate_legacy_runtimes apply

if [ -d "$CODEX_HOME/audio-to-md" ]; then
  cat > "$PYTHON_TOOLS_HOME/bin/audio-to-md" <<SH
#!/usr/bin/env bash
set -euo pipefail
exec "$CODEX_HOME/audio-to-md/audio-to-md" "\$@"
SH
  chmod +x "$PYTHON_TOOLS_HOME/bin/audio-to-md"
fi

if [ -x "$CODEX_HOME/audio-to-md/venv/bin/python" ]; then
  cat > "$PYTHON_TOOLS_HOME/bin/audio-to-md-python" <<SH
#!/usr/bin/env bash
set -euo pipefail
exec "$CODEX_HOME/audio-to-md/venv/bin/python" "\$@"
SH
  chmod +x "$PYTHON_TOOLS_HOME/bin/audio-to-md-python"
elif [ -x "$CODEX_HOME/audio-to-md/.venv/bin/python" ]; then
  cat > "$PYTHON_TOOLS_HOME/bin/audio-to-md-python" <<SH
#!/usr/bin/env bash
set -euo pipefail
exec "$CODEX_HOME/audio-to-md/.venv/bin/python" "\$@"
SH
  chmod +x "$PYTHON_TOOLS_HOME/bin/audio-to-md-python"
fi

if [ -d "$CODEX_HOME/voxcpm2-voice-cloner/.venv" ]; then
  cat > "$PYTHON_TOOLS_HOME/bin/voxcpm2-python" <<SH
#!/usr/bin/env bash
set -euo pipefail
exec "$CODEX_HOME/voxcpm2-voice-cloner/.venv/bin/python" "\$@"
SH
  chmod +x "$PYTHON_TOOLS_HOME/bin/voxcpm2-python"
fi

if [ -d "$CODEX_HOME/doc-to-md" ]; then
  cat > "$PYTHON_TOOLS_HOME/bin/doc-to-md" <<SH
#!/usr/bin/env bash
set -euo pipefail
exec "$CODEX_HOME/doc-to-md/doc-to-md" "\$@"
SH
  chmod +x "$PYTHON_TOOLS_HOME/bin/doc-to-md"
fi

# vlm-to-md ships inside doc-to-md (Item 18); the standalone ~/.codex/vlm-to-md is a legacy
# install whose script and Python may lag behind, so it is only used when doc-to-md is absent.
VLM_TO_MD_LAUNCHER=""
if [ -x "$CODEX_HOME/doc-to-md/vlm-to-md" ]; then
  VLM_TO_MD_LAUNCHER="$CODEX_HOME/doc-to-md/vlm-to-md"
elif [ -x "$CODEX_HOME/vlm-to-md/vlm-to-md" ]; then
  VLM_TO_MD_LAUNCHER="$CODEX_HOME/vlm-to-md/vlm-to-md"
fi
if [ -n "$VLM_TO_MD_LAUNCHER" ]; then
  cat > "$PYTHON_TOOLS_HOME/bin/vlm-to-md" <<SH
#!/usr/bin/env bash
set -euo pipefail
exec "$VLM_TO_MD_LAUNCHER" "\$@"
SH
  chmod +x "$PYTHON_TOOLS_HOME/bin/vlm-to-md"
fi

# Import checks alone miss converters that load but cannot read a file, so when the verifier
# sits next to this installer it also builds DOCX/XLSX/PPTX/PDF offline and reads them back.
if [ -f "$VERIFY_SCRIPT" ]; then
  log "verifying packages and running the offline document smoke test"
  if ! PYTHON_TOOLS_HOME="$PYTHON_TOOLS_HOME" "$PYTHON_TOOLS_HOME/bin/python-tools-python" \
      "$VERIFY_SCRIPT" --packages-only --smoke; then
    printf 'Verification failed (see the FAIL lines above). The runtime and wrappers are in place.\nRerun this installer once to pick up fixed dependency releases; if it still fails, report the original error instead of trying other installs.\n' >&2
    RUN_EXIT_HANDLED=1
    exit 1
  fi
else
  log "verify_python_tools.py is not next to this installer; checking imports only (keep both scripts in one folder to also run the document smoke test)"
  "$PYTHON_TOOLS_HOME/bin/python-tools-python" -c "import docx, docxcompose, openpyxl, xlsxwriter, pandas, pptx, pypdf, pymupdf, pdfplumber, pdf2image, reportlab, fpdf, PIL, matplotlib, qrcode, markitdown, mammoth, ocrmypdf; import docx2pdf, edge_tts, yt_dlp, yt_dlp_ejs, youtube_transcript_api, groq, elevenlabs, opencc, cv2, playwright, sympy; print('python teaching and video adapter tools ok')"
fi

echo "Python tools installed at: $PYTHON_TOOLS_HOME"
echo "Shared command directory: $PYTHON_TOOLS_HOME/bin"
if [ -L "$HOME/.local/share/agent-tools/python-tools" ]; then
  echo "Three-Agent bridge detected. Start a new Agent conversation or run:"
  echo "  . \"$HOME/.config/agent-tools/python-tools.env\""
else
  echo "Next: run LazyPack Item 16 to create the Codex/Claude/AntiGravity bridge and shell loader."
fi
if [ -n "$FAILED_STEPS" ]; then
  printf 'Done, except for the skipped steps below.\n' >&2
  RUN_EXIT_HANDLED=1
  exit 1
fi
```

<!-- END EMBEDDED_SCRIPT:install_python_tools.sh -->

## 內建驗證腳本內容

以下內容與 repo 腳本 `200_Reference/scripts/python-tools/verify_python_tools.py` 等價。

<!-- BEGIN EMBEDDED_SCRIPT:verify_python_tools.py -->

```python
from importlib import import_module
from importlib.metadata import distributions
import argparse
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys

IMPORTS = [
    "docx",
    "docxcompose",
    "openpyxl",
    "xlsxwriter",
    "pandas",
    "pptx",
    "pypdf",
    "pymupdf",
    "pdfplumber",
    "pdf2image",
    "reportlab",
    "fpdf",
    "PIL",
    "matplotlib",
    "qrcode",
    "markitdown",
    "mammoth",
    "ocrmypdf",
    "docx2pdf",
    "edge_tts",
    "yt_dlp",
    # The EJS challenge solver that yt-dlp[default] installs; YouTube needs it (plus a JS runtime).
    "yt_dlp_ejs",
    "youtube_transcript_api",
    "groq",
    "elevenlabs",
    "opencc",
    "cv2",
    "playwright",
    "sympy",
]

CORE_WRAPPERS = [
    "python-tools-python",
    "edge-tts",
    "markitdown",
    "ocrmypdf",
    "yt-dlp",
    "auto-editor",
    "ffmpeg",
    "ffprobe",
]

# Every smoke folder this script creates carries this file, so a later run only ever
# replaces its own output and refuses to touch anything else that happens to be there.
SMOKE_MARKER = ".verify_python_tools"
SMOKE_GENERATOR = "verify_python_tools.py --smoke"
# result.json written before the marker file existed only had this scope text.
LEGACY_SMOKE_SCOPE = "離線產檔與回讀；非版面或公式計算驗收"
SMOKE_SCOPE = "離線產檔、PDF 轉圖與 MarkItDown 回讀；非版面、中文字型或公式計算驗收"
READBACK_FILES = ("document.docx", "workbook.xlsx", "presentation.pptx", "document.pdf")
REEXEC_FLAG = "VERIFY_PYTHON_TOOLS_REEXEC"
# ffmpeg and ffprobe only understand the single-dash form; every other core wrapper takes --version.
WRAPPER_VERSION_FLAG = {"ffmpeg": "-version", "ffprobe": "-version"}
# Installed by the default Homebrew step, so full mode counts them as failures when missing.
REQUIRED_SYSTEM_TOOLS = ["tesseract", "gs", "pdftoppm", "magick"]
TESSERACT_LANGUAGES = ["chi_tra", "chi_sim", "eng", "osd"]


class SmokeFolderConflict(RuntimeError):
    """The output folder already holds something this verifier did not create."""


def _last_line(error: BaseException) -> str:
    # MarkItDown wraps the converter error in a multi-line message; its last line names the cause.
    lines = [line.strip() for line in str(error).splitlines() if line.strip()]
    return lines[-1] if lines else ""


def _owned_by_verifier(folder: Path) -> bool:
    if (folder / SMOKE_MARKER).is_file():
        return True
    result_file = folder / "result.json"
    if not result_file.is_file():
        return False
    try:
        previous = json.loads(result_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return isinstance(previous, dict) and (
        previous.get("generator") == SMOKE_GENERATOR or previous.get("scope") == LEGACY_SMOKE_SCOPE
    )


def prepare_smoke_folder(parent: Path) -> Path:
    """Return an empty `latest` folder under parent, replacing only an earlier smoke result."""
    target = parent / "latest"
    if target.is_symlink() or (target.exists() and not target.is_dir()):
        raise SmokeFolderConflict(f"{target} 不是資料夾；請改用別的 --out")
    if target.is_dir():
        if not _owned_by_verifier(target):
            raise SmokeFolderConflict(f"{target} 已存在且不是本驗證器產生的；沒有動它，請改用別的 --out")
        shutil.rmtree(target)
    target.mkdir(parents=True)
    (target / SMOKE_MARKER).write_text(SMOKE_GENERATOR + "\n", encoding="utf-8")
    return target


def run_smoke_test(parent: Path, converter_factory=None) -> dict:
    """Build every document type offline, render the PDF to an image, then read each file back."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as pyplot
    import pymupdf
    import qrcode
    from docx import Document
    from docx.shared import Inches as WordInches
    from openpyxl import Workbook, load_workbook
    from pptx.util import Inches as SlideInches
    from pptx import Presentation
    from PIL import Image
    from reportlab.pdfgen import canvas
    import pypdf

    if converter_factory is None:
        from markitdown import MarkItDown

        def converter_factory():
            return MarkItDown(enable_plugins=False)

    folder = prepare_smoke_folder(parent)
    marker = "Agent smoke test 4826"
    failures = []

    chart_png = folder / "chart.png"
    fig, ax = pyplot.subplots()
    ax.bar(["A", "B", "C"], [2, 3, 5])
    ax.set_title(marker)
    fig.savefig(chart_png)
    pyplot.close(fig)
    qr_png = folder / "qr.png"
    qrcode.make(marker).save(qr_png)

    word = Document()
    word.add_heading(marker, level=1)
    word.add_picture(str(chart_png), width=WordInches(4))
    word.save(folder / "document.docx")

    book = Workbook()
    book.active["A1"] = marker
    book.active.append(["A", 2])
    book.active.append(["B", 3])
    book.save(folder / "workbook.xlsx")
    reopened = load_workbook(folder / "workbook.xlsx", read_only=True)
    try:
        if reopened.active["A1"].value != marker:
            failures.append("workbook.xlsx：用 openpyxl 重新開啟後 A1 內容不符")
    finally:
        reopened.close()

    deck = Presentation()
    blank_layout = deck.slide_layouts[6]
    page = deck.slides.add_slide(blank_layout)
    title_box = page.shapes.add_textbox(SlideInches(0.5), SlideInches(0.3), SlideInches(8), SlideInches(1))
    title_box.text = marker
    page.shapes.add_picture(str(chart_png), SlideInches(0.5), SlideInches(1.5), width=SlideInches(5))
    deck.save(folder / "presentation.pptx")

    pdf_file = folder / "document.pdf"
    sheet = canvas.Canvas(str(pdf_file))
    sheet.drawString(50, 780, marker)
    sheet.drawImage(str(chart_png), 50, 420, width=360, height=270)
    sheet.save()

    # PDF tools are used on their own (merge/split with pypdf, page-to-image with PyMuPDF),
    # not only through MarkItDown, so exercise them directly.
    pdf_checks = {"pypdf_pages": None, "rendered_page": None}
    try:
        pdf_checks["pypdf_pages"] = len(pypdf.PdfReader(str(pdf_file)).pages)
        if pdf_checks["pypdf_pages"] != 1:
            failures.append(f"document.pdf：pypdf 讀到 {pdf_checks['pypdf_pages']} 頁，應為 1 頁")
    except Exception as error:
        failures.append(f"document.pdf：pypdf 讀取失敗 {type(error).__name__}: {error}")
    page_png = folder / "pdf-page-1.png"
    try:
        with pymupdf.open(pdf_file) as opened_pdf:
            opened_pdf.load_page(0).get_pixmap(dpi=72).save(str(page_png))
        pdf_checks["rendered_page"] = page_png.name
    except Exception as error:
        failures.append(f"document.pdf：PyMuPDF 轉圖失敗 {type(error).__name__}: {error}")

    images = []
    for picture in (chart_png, qr_png, page_png):
        if not picture.is_file():
            continue
        try:
            with Image.open(picture) as loaded:
                loaded.verify()
            images.append(picture.name)
        except Exception as error:
            failures.append(f"{picture.name}：Pillow 驗證失敗 {type(error).__name__}: {error}")

    # Read every format back even when one fails, so a single report names all broken converters.
    converter = converter_factory()
    documents = []
    for name in READBACK_FILES:
        source = folder / name
        entry = {"file": name, "bytes": source.stat().st_size, "readback": False}
        try:
            text = converter.convert(str(source)).text_content
        except Exception as error:
            entry["error"] = f"{type(error).__name__}: {_last_line(error)}"
            failures.append(f"{name}：MarkItDown 回讀失敗 {entry['error']}")
        else:
            (folder / (name + ".md")).write_text(text, encoding="utf-8")
            entry["readback"] = marker in text
            if not entry["readback"]:
                failures.append(f"{name}：MarkItDown 回讀內容缺少測試標記")
        documents.append(entry)

    result = {
        "generator": SMOKE_GENERATOR,
        "ok": not failures,
        "python": platform.python_version(),
        "directory": str(folder),
        "documents": documents,
        "pdf": pdf_checks,
        "images": images,
        "failures": failures,
        "scope": SMOKE_SCOPE,
    }
    (folder / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def parse_tesseract_languages(listing: str) -> set:
    """Language codes from `tesseract --list-langs` (the first line is a header)."""
    codes = set()
    for line in listing.splitlines():
        line = line.strip()
        if not line or line.lower().startswith("list of available languages"):
            continue
        codes.add(line)
    return codes


def tesseract_language_status(tesseract: str) -> tuple:
    """(ok, text) for the language packs the default install provides."""
    try:
        completed = subprocess.run(
            [tesseract, "--list-langs"], capture_output=True, text=True, timeout=30, check=False
        )
    except (OSError, subprocess.SubprocessError) as error:
        return False, f"FAIL 無法列出語言：{type(error).__name__}"
    codes = parse_tesseract_languages(completed.stdout + "\n" + completed.stderr)
    missing = [code for code in TESSERACT_LANGUAGES if code not in codes]
    if not missing:
        return True, "OK " + "、".join(TESSERACT_LANGUAGES)
    return False, "MISSING " + "、".join(missing) + "（繁中 OCR 需要 chi_tra：brew install tesseract-lang）"


def runtime_mismatch(runtime_venv: Path) -> str:
    """Empty when this interpreter is the runtime venv being verified, otherwise the reason."""
    if Path(sys.prefix).resolve() == runtime_venv.resolve():
        return ""
    if not runtime_venv.exists():
        return f"{runtime_venv} 不存在（還沒安裝，或 PYTHON_TOOLS_HOME 指錯）；下面檢查的是 {sys.prefix}，不是這個 runtime"
    return f"目前執行的是 {sys.prefix}，不是 {runtime_venv}；python-tools-python wrapper 指向別的 Python"


def wrapper_status(wrapper: Path) -> tuple:
    """(state, detail): run the wrapper's version flag, because an existing wrapper can point at a removed program."""
    if not (wrapper.is_file() and os.access(wrapper, os.X_OK)):
        return "MISSING", "-"
    flag = WRAPPER_VERSION_FLAG.get(wrapper.name, "--version")
    try:
        done = subprocess.run([str(wrapper), flag], capture_output=True, text=True, timeout=120, check=False)
    except (OSError, subprocess.SubprocessError) as error:
        return "BROKEN", f"{wrapper}（{flag} 無法執行：{type(error).__name__}）"
    lines = [line.strip() for line in (done.stdout + "\n" + done.stderr).splitlines() if line.strip()]
    if done.returncode != 0:
        # The end of the last line carries the cause ("No such file or directory", a traceback's error).
        reason = lines[-1][-100:] if lines else ""
        return "BROKEN", f"{wrapper}（{flag} 結束代碼 {done.returncode}：{reason}）"
    return "OK", f"{wrapper}（{lines[0][:60] if lines else flag}）"


def cairosvg_status() -> str:
    """cairosvg needs Homebrew's cairo; macOS Python does not search /opt/homebrew/lib by itself."""
    if sys.platform == "darwin" and not os.environ.get("DYLD_FALLBACK_LIBRARY_PATH"):
        lib_dirs = [d for d in ("/opt/homebrew/lib", "/usr/local/lib") if Path(d, "libcairo.2.dylib").exists()]
        if lib_dirs:
            os.environ["DYLD_FALLBACK_LIBRARY_PATH"] = ":".join(lib_dirs)
    try:
        import_module("cairosvg")
    except Exception as error:
        lines = [line.strip() for line in str(error).splitlines() if line.strip()]
        first_line = lines[0][:120] if lines else ""
        return f"MISSING cairosvg：{type(error).__name__} {first_line}（需要 brew install cairo）"
    return "OK cairosvg（呼叫端要像 Item 61 的 svg_to_image.py 一樣補 Homebrew 函式庫路徑）"


def required_shell_path(dry_run_output: str):
    """The chromium_headless_shell-<build> folder a `playwright install --dry-run` listing names, or None.

    The listing gives the full install location; use it as is, because PLAYWRIGHT_BROWSERS_PATH=0 or
    XDG_CACHE_HOME move the cache away from the folder this script would guess.
    """
    for line in dry_run_output.splitlines():
        line = line.strip()
        if line.startswith("Install location:"):
            location = Path(line.split(":", 1)[1].strip())
            if location.name.startswith("chromium_headless_shell-"):
                return location
    return None


def playwright_shell_status(browser_cache: Path, runner=subprocess.run) -> tuple:
    """(state, detail) for Playwright's headless Chromium: OK, OPTIONAL, STALE or UNVERIFIED.

    Any cached build is not enough: after a Playwright upgrade the old build stays in the cache while
    the new release asks for another one, and every browser check then fails (2026-12-14: 1.66 wanted
    build 1259, the cache held 1255). So ask this Playwright which build it needs, and count the build
    only when Playwright's own INSTALLATION_COMPLETE marker is there (an interrupted download leaves the
    folder without it). OPTIONAL means never installed; STALE and UNVERIFIED mean a browser was installed
    but this Playwright may not run it, so main() counts them as failures.
    """
    install = "python-tools-python -m playwright install chromium-headless-shell"
    reason = ""
    try:
        done = runner([sys.executable, "-m", "playwright", "install", "--dry-run", "chromium-headless-shell"],
                      capture_output=True, text=True, timeout=120, check=False)
        wanted = required_shell_path(done.stdout) if done.returncode == 0 else None
        if wanted is None:
            reason = f"dry-run 結束代碼 {done.returncode}" if done.returncode else "dry-run 的輸出找不到 Install location"
    except (OSError, subprocess.SubprocessError) as error:
        wanted, reason = None, f"dry-run 無法執行：{type(error).__name__}"
    cache = wanted.parent if wanted is not None else browser_cache
    shells = sorted(p.name for p in cache.glob("chromium_headless_shell-*")) if cache.is_dir() else []
    if wanted is not None:
        if (wanted / "INSTALLATION_COMPLETE").is_file():
            return "OK", str(wanted)
        if wanted.is_dir():
            return "STALE", f"{wanted} 沒有裝完（缺 INSTALLATION_COMPLETE）；跑 {install}"
        if shells:
            return "STALE", f"這版 Playwright 要 {wanted.name}，快取只有 {', '.join(shells)}；跑 {install}"
        return "OPTIONAL", f"未安裝（錄 HTML 影片或跑瀏覽器檢查前先跑 {install}，或用 INSTALL_PLAYWRIGHT_BROWSER=1 重跑安裝腳本）"
    if shells:
        return "UNVERIFIED", (f"問不到這版 Playwright 要哪一版（{reason}），快取有 {', '.join(shells)}；"
                              f"先跑 {install}，仍然如此就檢查 Playwright 本身")
    # Never installed, so still optional; but say why Playwright could not answer, since the install
    # command would hit the same problem.
    return "OPTIONAL", f"未安裝；另外問不到這版 Playwright 要哪一版（{reason}），補裝前先確認 Playwright 本身能跑"


def browser_cache_dir(environ=os.environ, platform_name: str = sys.platform, home: Path = None) -> Path:
    """Where Playwright keeps browsers when its own dry-run cannot say: the fallback for the status check.

    PLAYWRIGHT_BROWSERS_PATH wins; its special value 0 means the browsers live inside the installed
    playwright package. Otherwise the per-OS default (Linux honours XDG_CACHE_HOME).
    """
    home = home or Path.home()
    value = environ.get("PLAYWRIGHT_BROWSERS_PATH")
    if value == "0":
        try:
            import playwright  # the package Playwright itself would use
            return Path(playwright.__file__).resolve().parent / "driver" / "package" / ".local-browsers"
        except Exception:
            return Path(".local-browsers-unknown")
    if value:
        return Path(value)
    if platform_name == "darwin":
        return home / "Library" / "Caches" / "ms-playwright"
    if platform_name == "win32":
        return Path(environ.get("LOCALAPPDATA") or home) / "ms-playwright"
    return Path(environ.get("XDG_CACHE_HOME") or home / ".cache") / "ms-playwright"


def main() -> int:
    parser = argparse.ArgumentParser(description="驗證共用 Python runtime；選用離線產檔測試")
    parser.add_argument("--smoke", action="store_true",
                        help="實際產生文件、圖表、QR 與 PDF 轉圖，再以 MarkItDown 回讀四種文件")
    parser.add_argument("--packages-only", action="store_true",
                        help="只檢查 Python 套件（可加 --smoke）；不檢查 wrapper、bridge 與系統工具。安裝器結尾用這個")
    parser.add_argument("--out", type=Path, default=Path.home() / ".local/share/agent-tools/python-tools-smoke",
                        help="smoke 的父資料夾；每次重建其中的 latest/，只取代本驗證器自己產生的結果")
    args = parser.parse_args()
    codex_home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    runtime_home = Path(os.environ.get("PYTHON_TOOLS_HOME", codex_home / "python-tools"))
    runtime_venv = runtime_home / "teaching-file-tools" / ".venv"
    runtime_wrapper = runtime_home / "bin" / "python-tools-python"

    # The public instructions allow running this verifier with system `python3`.
    # Re-enter through the shared runtime so package imports and distribution
    # inventory describe the environment being verified instead of the caller.
    # Only once: a wrapper whose Python lives somewhere else would otherwise loop forever.
    if (
        runtime_wrapper.is_file()
        and os.access(runtime_wrapper, os.X_OK)
        and Path(sys.prefix).resolve() != runtime_venv.resolve()
        and not os.environ.get(REEXEC_FLAG)
    ):
        os.environ[REEXEC_FLAG] = "1"
        os.execv(
            str(runtime_wrapper),
            [str(runtime_wrapper), str(Path(__file__).resolve()), *sys.argv[1:]],
        )

    print(f"Runtime: Python {platform.python_version()} ({sys.prefix})")
    mismatch = runtime_mismatch(runtime_venv)
    if mismatch:
        print(f"  FAIL runtime: {mismatch}")

    failed = []
    for name in IMPORTS:
        try:
            import_module(name)
        except Exception as exc:
            failed.append((name, str(exc)))

    print("\nPython packages:")
    if failed:
        for name, error in failed:
            print(f"  FAIL {name}: {error}")
        print(f"  {len(IMPORTS) - len(failed)}/{len(IMPORTS)} imports OK")
    else:
        print(f"  OK all core imports ({len(IMPORTS)}/{len(IMPORTS)})")

    # cairosvg is installed by pip but loads Homebrew's cairo at import time, so it is reported
    # separately in both modes and does not decide the exit code.
    print("\nSystem-library packages (informational):")
    print(f"  {cairosvg_status()}")

    wrapper_failures = []
    system_failures = []
    if not args.packages_only:
        print("\nCore wrappers:")
        for name in CORE_WRAPPERS:
            state, detail = wrapper_status(runtime_home / "bin" / name)
            print(f"  {state} {name}: {detail}")
            if state != "OK":
                wrapper_failures.append(name)

        bridge = Path.home() / ".local" / "share" / "agent-tools" / "python-tools"
        print("\nThree-Agent bridge:")
        if bridge.is_symlink() and bridge.resolve() == runtime_home.resolve():
            print("  OK neutral bridge points to this runtime")
        else:
            print("  PENDING run LazyPack Item 16 to create or repair the neutral bridge")

        print("\nSystem tools:")
        for tool in REQUIRED_SYSTEM_TOOLS:
            path = shutil.which(tool)
            print(f"  {'OK' if path else 'MISSING'} {tool}: {path or '-'}")
            if not path:
                system_failures.append(tool)
            elif tool == "tesseract":
                languages_ok, languages = tesseract_language_status(path)
                print(f"    languages: {languages}")
                if not languages_ok:
                    system_failures.append("tesseract languages")
        # ffmpeg/ffprobe are judged through the FFmpeg Full wrappers above; soffice is opt-in.
        for tool in ["ffmpeg", "ffprobe"]:
            path = shutil.which(tool)
            print(f"  {'OK' if path else 'INFO not on PATH'} {tool}: {path or '-'}")
        soffice = shutil.which("soffice")
        print(f"  {'OK' if soffice else 'OPTIONAL'} soffice: {soffice or '-（INSTALL_OFFICE_TOOLS=1 才安裝）'}")

        print("\nOptional video wrappers:")
        for tool in [
            "audio-to-md-python",
            "whisper-cli",
            "sensevoice-cli",
            "macwhisper-cli",
        ]:
            wrapper = runtime_home / "bin" / tool
            available = wrapper.is_file() and os.access(wrapper, os.X_OK)
            print(f"  {'OK' if available else 'OPTIONAL'} {tool}: {wrapper if available else '-'}")

        print("\nBrowser runtime (optional; once installed, a build this Playwright cannot use fails):")
        # Only used when Playwright cannot report its install location itself.
        browser_cache = browser_cache_dir()
        state, detail = playwright_shell_status(browser_cache)
        print(f"  {state} Playwright headless Chromium: {detail}")
        if state in {"STALE", "UNVERIFIED"}:
            # Installed once and now unusable or unconfirmed: browser checks in the skills fail, so this counts.
            system_failures.append("playwright chromium-headless-shell")

        names = sorted(dist.metadata["Name"] for dist in distributions())
        print(f"\nInstalled distributions: {len(names)}")
        for name in names:
            print(f"  {name}")

    if args.smoke:
        if failed:
            print("\nSMOKE skipped: 核心 import 未通過")
            return 1
        try:
            result = run_smoke_test(args.out.expanduser())
        except Exception as error:
            print(f"\nSMOKE FAIL {type(error).__name__}: {error}")
            return 1
        print("\nSMOKE " + json.dumps(result, ensure_ascii=False))
        if not result["ok"]:
            print("SMOKE FAIL " + "；".join(result["failures"]))
            print("  先重跑一次安裝器取最新版（相依套件的回歸常在下一版修好）；仍失敗再回報原始錯誤")
            return 1
        print("SMOKE OK")
    return 1 if failed or wrapper_failures or system_failures or mismatch else 0


if __name__ == "__main__":
    raise SystemExit(main())
```

<!-- END EMBEDDED_SCRIPT:verify_python_tools.py -->

## 安全邊界

- 不把 `.venv`、模型、Whisper cache、VoxCPM2 模型、聲音 profile 或生成音訊放進 Git、LazyPack、Obsidian 或 Google Drive 同步資料夾。
- LazyPack 只保存可重建腳本、工具列表、安裝說明與踩坑紀錄。
- chezmoi 只保存 bridge、env loader、profile modifier 與 machine-local path template；不保存 runtime 內容。
- 任何 API key 仍放 `{{CODEX_HOME}}/secrets/`，不寫進 runtime、repo 或筆記。
