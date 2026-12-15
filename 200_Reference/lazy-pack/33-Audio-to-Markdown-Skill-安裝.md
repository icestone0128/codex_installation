# 33-Audio-to-Markdown-Skill-安裝

> 來源：`{{DOWNLOADS_DIR}}/audio-to-md-安裝包_v1.2.0.zip`。原始本機引擎是 faster-whisper `large-v3-turbo`；現行安裝版已升級為 v1.3.0，自動採 Groq 優先、faster-whisper 備援。

## 用途

這個 Skill 讓 Codex 協助處理影音轉逐字稿工作流：

- Phase 1 正式轉錄先用 Groq Whisper；Groq 無法使用或素材要求 local-only 時，自動改用本機 WhisperX，再不行 faster-whisper，把音訊或影片轉成 Markdown 逐字稿知識庫；兩人以上的錄音可用 `--speakers on` 標出說話者。
- 明確區分 Phase 1 轉錄與 Phase 2 AI 校稿、摘要、重點整理。
- 對長稿採用分檔與逐段校稿，避免 AI 把逐字稿縮成摘要。
- 支援會議、訪談、podcast、課程、Zoom 錄影與其他影音來源。
- 支援同一音檔的本機 Whisper / Groq 品質比較。
- 內嵌完整 Python 腳本、執行紀錄與踩坑，方便其他人用 LazyPack repo 重建同樣效果。

## 引擎優先序

1. Phase 1 正式轉錄一律先用 Groq `whisper-large-v3-turbo`。
2. 缺少或無效 key、API／網路／額度／模型／上傳失敗，或素材明確要求 local-only 時，立即改用本機 WhisperX `large-v3-turbo`（共用 runtime `whisperx-python`，由 Item 29 的 `install_whisperx.sh` 安裝；沒裝就跳過），再不行 faster-whisper `large-v3-turbo`，不要反覆重試 Groq（2026-12-15 起）。
3. 兩人以上的訪談、對談、會議加 `--speakers on`：不經過 Groq，WhisperX 一次完成轉錄與說話者分辨，逐字行前加「**說話者 A**：」；需要 `{{SECRETS_DIR}}/huggingface_api_key`（見 Item 29）。
4. 若使用者或專案已同意 Groq 雲端上傳，可沿用該決定；尚無決定時只確認一次。
5. 三種引擎只影響 Phase 1；產出 Markdown 後，Phase 2 校稿、摘要、自檢與另存 `_校稿.md` 的流程完全相同。

Groq 需要 `GROQ_API_KEY` 或 `{{SECRETS_DIR}}/groq_api_key`。每次交付要記錄實際引擎；若 fallback，另記每一段的失敗原因（`fallback=` 那幾行）。

## 本機引擎安裝狀態

共用自動路由與本機備援由安裝包內的 `install.sh` 安裝，固定路徑如下：

```text
{{CODEX_HOME}}/audio-to-md/
{{CODEX_HOME}}/audio-to-md/audio-to-md
~/Desktop/轉逐字稿.command
```

安裝器會建立 Python venv、安裝 `faster-whisper`，並下載
`large-v3-turbo` 模型；同時把 `audio-to-md` launcher 指向
`audio_to_md_auto.py`。本機 Whisper 轉錄不需要 API key，也不消耗 LLM
token；它現為 Groq 與 WhisperX 都無法使用時的正式備援。

Groq 路線使用 Skill package 內的 `scripts/audio_to_md_groq.py`；WhisperX 路線用 `scripts/audio_to_md_whisperx.py`（呼叫 video-processing-automation 的共用 `transcribe_whisperx.py`），是第一備援；faster-whisper 是第二備援。

## 使用方式

正式轉錄只需呼叫同一個 `audio-to-md` 入口；它先執行 Groq，符合 fallback
條件時自動改用本機 WhisperX，再不行 faster-whisper，並輸出實際使用的引擎與 fallback
原因。

桌面操作：雙擊 `轉逐字稿.command`，把影音檔拖進視窗後按 Enter。它也會
呼叫相同 Groq-first 自動路由；輸出會在原始檔旁邊，檔名通常是
`*_逐字稿知識庫.md` 或長稿分段檔。

正式手動方式：

```bash
audio-to-md "/path/to/audio-or-video.mp4"
```

不能上傳的素材（機密、個資、課程原音、他人聲音）一律加 `--local-only`：它會無視 `--allow-cloud`、環境變數和常駐的雲端同意檔，只走本機（WhisperX，再不行 faster-whisper），第一行會印 `local-only=yes upload=no`：

```bash
audio-to-md "/path/to/audio-or-video.mp4" --local-only
```

長稿（預設超過 35 分鐘）兩條路線都會自動分檔；校稿完成後跑 `scripts/check_proofread.py <原稿> <校稿>` 自檢（時間戳行數、字數、每段掉超過 10% 就重做），通過才交付。模型參數是 `--local-model`、`--groq-model`。

只有在診斷或品質比較時才直接呼叫 `audio_to_md_groq.py` 或
`audio_to_md.py`；一般工作流不要繞過自動路由。拿到 Markdown 後，再交給
當前 Agent 使用 `audio-to-md` skill 做 Phase 2：校稿、段落摘要、全篇重點
與自檢。這部分不分本機 Whisper 或 Groq。

## 執行紀錄與踩坑

安裝完成後請閱讀：

```text
{{SYNC_ROOT}}/skills/audio-to-md/references/execution-notes.md
```

其中保存：

- `install.sh` 實際安裝過程。
- 本機 Whisper 與 Groq 的實測指令與比較。
- `audio_to_md.py`、`audio_to_md_groq.py` 的 Python 內嵌方式。
- Groq API key、雲端上傳、segments 差異、LazyPack 內嵌與 Groq-first fallback 等踩坑紀錄。

### 2026-11-30 更新：兩條路線的校稿規則統一

- Groq 路線產生的逐字稿骨架，以前附的校稿規則比本機路線少（缺「一次回覆只交一段」、依句中角色挑專有名詞、沒有上網查的工具時全部標記、修改紀錄格式）。現在兩條路線共用 `audio_to_md_split.py` 的同一段規則，只有「文字從哪來」那幾句不同。
- Groq 路線跑完也會印下一步提示和 `[DONE]` 行。
- 舊版啟動器的 `--model`（等於 `--local-model`，只影響本機路線）和 `--auto` 照樣接受。
- Windows 安裝完成的說明改成「把影音檔拖到 `transcribe.bat` 上放開」，SKILL.md 補〈解除安裝〉。

### 2026-11-30 改寫：與上游逐字相同的段落清零

- 06 月建立時沿用的腳本、啟動器與說明全部用自己的寫法重寫，旗標、輸出格式、骨架內容與 `check_proofread.py` 判斷都不變；本機路線實跑的骨架和改寫前一字不差。兩條路線共用的工具集中到 `audio_to_md_split.py`。
- `place_desktop_launcher.ps1` 補上 BOM，Windows PowerShell 5.1 才會用 UTF-8 讀出「🎤 拖檔轉逐字稿」這個檔名。

### 2026-11-30 新增：選檔視窗

- 雙擊 `scripts/audio_md_gui.command`（Mac）或 `scripts/audio_md_gui.bat`（Windows）：選錄音或影片，勾「這些錄音不能上傳雲端，只用本機轉錄」或「這次同意上傳到 Groq」，選語言與輸出位置，按「開始轉錄」。視窗會顯示目前的雲端同意狀態，轉錄交給 `audio_to_md_auto.py`。
- 可以直接把錄音、影片或資料夾拖進視窗：安裝程式會用選配步驟一起裝好 `tkinterdnd2`（裝不起來也不影響安裝）。視窗只需要帶 Tk 的 Python，轉錄仍用引擎 venv；Mac 的引擎 venv 沒有 Tk 時，安裝程式會另建只給視窗用的 `~/.codex/audio-to-md/gui-venv`。既有安裝要重跑一次 `install.sh`（Windows：`install.bat`）。

## 注意事項

- Phase 1 正式轉錄預設 Groq；沒有既有雲端上傳決定時先確認一次，Groq 無法使用或素材要求 local-only 時改用 WhisperX，再不行 faster-whisper。
- 本機 Whisper 不上傳檔案；Groq 會上傳音訊/影片並需要 API key。
- 中文本機 Whisper 建議使用 `large-v3-turbo`，不要降級成 small/base。
- Phase 2 校稿不得刪除、合併或改寫逐字主體；只能做簡繁、確證錯字、標點、斷句與專名查證留痕。
- 長稿一次只處理一個 part 或一個時間段，避免輸出上限造成摘要化。

## 安裝三 Agent 共用 Skill

先把 `{{CODEX_HOME}}` 替換成自己的 Codex 設定資料夾；預設通常是 `{{HOME}}/.codex`。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`audio-to-md`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- audio-to-md ----
mkdir -p "{{SYNC_ROOT}}/skills/audio-to-md"
# audio-to-md/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/SKILL.md" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SKILL_MD_0E95F5A366'
---
name: audio-to-md
description: "要把錄音、podcast、會議、訪談、演講或課程錄影轉成帶時間戳的逐字稿 Markdown 時使用。"
---

# audio-to-md

這個技能處理影音裡的「聲音」：把錄音或影片變成有時間戳、能搜尋、整理過的文字知識庫。

分工原則很簡單——逐字聽寫不需要判斷，交給語音模型；校對、理解內容、挑重點需要判斷，交給當前 Agent。

- **聽寫（Phase 1）**：正式轉錄先用 **Groq Whisper**。Groq 不能用，或素材規定只能留在本機時，才改用 **本機 WhisperX**，再不行 **faster-whisper**；兩人以上的錄音加 `--speakers on`，直接用 WhisperX 標出說話者。
- **整理（Phase 2）**：由 **當前 Agent** 校稿、寫每段摘要與全篇重點，只花少量 token。

同系列三支工具各管一種來源：`doc-to-md` 處理文件裡的文字，`vlm-to-md` 處理圖片畫面，**`audio-to-md` 處理影音裡的聲音**。

## 架構總覽

| 階段 | 由誰執行 | 做什麼 |
|------|----------|--------|
| Phase 1 入口 | `audio_to_md_auto.py`（auto router） | 正式入口只有這一支。先呼叫 Groq 路線，失敗就自動改跑本機 WhisperX，再不行改 faster-whisper，不必由人挑腳本。 |
| Phase 1A：Groq（優先） | `audio_to_md_groq.py` | 用 Groq `whisper-large-v3-turbo` 產出 Markdown 骨架、原始 JSON 與 manifest；長稿分檔與 🔸 低信心標記跟本機路線一模一樣。使用者或專案已經同意雲端上傳，而且 `GROQ_API_KEY` 或 `~/.codex/secrets/groq_api_key` 可用時，直接使用，不必每次再問。 |
| Phase 1B：本機 WhisperX（第一備援；多人講者直接用） | `audio_to_md_whisperx.py` | 用共用 runtime `whisperx-python` 跑 video-processing-automation 的 `transcribe_whisperx.py`（`large-v3-turbo`，Apple 晶片 MPS），產出同樣格式的骨架；`--speakers on` 時每行前加「**說話者 A**：」。Groq 用不了或加了 `--local-only` 時先走這條。不上傳；只有分辨說話者要 Hugging Face token。 |
| Phase 1C：本機 faster-whisper（第二備援） | `audio_to_md.py` | 用 faster-whisper `large-v3-turbo` 產出同樣格式的骨架。WhisperX 沒裝或失敗時走這條。完全免費、不花 token、不需要任何 API key、不上傳。 |
| Phase 2 | 當前 Agent | 校稿（簡體轉繁體、錯字、標點、斷句），填每段摘要，再寫全篇重點／待辦／金句。Codex、Claude、AntiGravity 照同一套驗收規則做；**不需要付費語音辨識，也不需要 API key。** |

**素材不能上傳時，一律加 `--local-only`**（說明見〈不能上傳的素材〉）。

> **⚠️ 跟 doc-to-md 相比多了一步：本機路線要先下載 Whisper turbo 模型（約 1.5GB）**，安裝器會先替你下載。
> **中文固定用 `large-v3-turbo`，絕不換成 small 或 base。** 小模型的中文錯字多到校稿也救不回來，turbo 就是品質底線；電腦慢只是跑得久一點，一樣用 turbo。
> **安裝時建議用 Python 3.12。** 舊版 macOS 搭配 Python 3.13 以上，onnxruntime／faster-whisper 的 wheel 可能裝不起來，安裝器會自動避開這些版本。

## 引擎順序：Groq → WhisperX → faster-whisper

Phase 1 正式轉錄固定照這個順序（2026-12-15 使用者指定，和全域 STT 路由一致）：

1. **Groq Whisper**：已經取得雲端上傳同意、金鑰也可用時，直接用 `whisper-large-v3-turbo`。
2. **WhisperX**：Groq 用不了時，router 自動改跑本機 WhisperX `large-v3-turbo`（共用 runtime `whisperx-python`，沒裝時印原因後跳過），不用為了這次備援再問使用者。
3. **faster-whisper**：WhisperX 也不能用時，改跑本機 `large-v3-turbo`。

**兩人以上的訪談、對談、會議**：加 `--speakers on`，不經過 Groq，WhisperX 同一次做轉錄與說話者分辨，逐字行前加「**說話者 A**：」，說話者時間段存成 `*_whisperx_speakers.json`；WhisperX 失敗就停下回報，不改走沒有說話者的引擎。不確定有幾位時用 `--speakers auto`（先只分辨說話者，兩位以上主要說話者才照 `on` 走，否則照一般順序）。分辨說話者需要 `~/.codex/secrets/huggingface_api_key`。

注意「不能上傳」不算備援情境：router 不會替你判斷素材能不能上傳，這種素材要從一開始就加 `--local-only`。

「Groq 用不了」指的是下列任一種：

- 環境變數 `GROQ_API_KEY` 和檔案 `~/.codex/secrets/groq_api_key` 都沒有，或金鑰驗證失敗。
- Groq API、網路、額度、模型或服務本身暫時出問題。
- 音訊壓縮過後還是超過上傳上限，或上傳、轉錄途中失敗。
- 使用者明講要本機、離線、不用 API key，或素材被標成不能上傳（這種要加 `--local-only`，見下節）。

使用者或專案從沒同意過雲端上傳時，第一次要用 Groq 之前問一次就好；對方拒絕或沒辦法確認，就加 `--local-only` 只走本機（WhisperX，再不行 faster-whisper）。同一次 Groq 失敗不要一再重試，也不要卡住整個任務。改用本機之後，要回報實際用了哪個引擎、Groq 為什麼失敗：router 會印出 `fallback=whisperx reason=groq-exit-N: <Groq 的錯誤訊息>`（WhisperX 也失敗時再一行 `fallback=faster-whisper reason=whisperx-…`），原因直接照抄。

### 不能上傳的素材：一律加 `--local-only`

- 安裝時答應過雲端上傳的電腦，會留下常駐同意檔 `~/.codex/audio-to-md/cloud-upload-approved`（Windows 是 `%USERPROFILE%\.audio-to-md\cloud-upload-approved`）。只要這個檔在，**什麼旗標都不加，auto 也會直接上傳到 Groq**；拖檔啟動器一樣照這個檔決定。
- 學生、家人或客戶的錄音、還沒公開的會議、使用者說「別上傳」「只用本機」，或專案規則標明不能上傳的素材：改用指令並加上 `--local-only`，不要用拖檔。`--local-only` 只跑本機（WhisperX，再不行 faster-whisper），`--allow-cloud`、`AUDIO_TO_MD_ALLOW_CLOUD` 和常駐同意檔通通不理；執行後第一行一定印 `local-only=yes upload=no`。
- `--engine whisperx`、`--engine faster-whisper` 也只走本機（只用那一個引擎）；`--local-only` 再多一道保險：跟 `--engine groq` 一起用會直接報錯，不會誤傳出去。
- 常駐同意檔要留著，不要替使用者刪。想停用預設上傳，由使用者自己把那個檔移走。

### 引擎只決定文字從哪裡來

三個引擎的差別只在 Phase 1。骨架一產生，後面的 Phase 2 全部一樣：逐字內容完整保留、簡繁／錯字／標點／斷句、每段摘要、全篇重點、自檢、另存 `_校稿.md`。不能因為文字來自 Groq，就改走字幕或影片上架的工作流程。

實測紀錄（本人 14 秒參考錄音 `ref_voice.wav`）：本機 Whisper 切出 4 個 segments，內容沒漏但輸出簡體，還把「清楚發音」聽成「清除發音」；Groq 回傳 1 個 segment／55 個 words，直接是繁體，而且「清楚發音」正確。這段乾淨的中文短錄音和之後的固定語料測試，都支持讓 Groq 當速度優先的正式路線，WhisperX、faster-whisper 依序留作可靠的本機備援。

## 維護資料：可攜化與踩坑紀錄

要維護、安裝、同步 LazyPack，或想重做本機 Whisper 與 Groq 的比較時，先讀 `references/execution-notes.md`。裡面有：

- 目前 `install.sh`（v1.4.0）的安裝結果，以及舊版 v1.2.0 安裝包的歷史。
- `audio_to_md_auto.py`、`audio_to_md.py`、`audio_to_md_groq.py`、`audio_to_md_whisperx.py`、`audio_to_md_split.py`、`check_proofread.py` 怎麼內嵌進 LazyPack。
- 參考錄音 `ref_voice.wav` 在本機 Whisper 與 Groq 的實際輸出與對照。
- Groq → WhisperX → faster-whisper 的順序與各種失敗條件。
- Groq API key、雲端上傳、segments 切分粗細、用 Python heredoc 內嵌等踩過的坑。

---

## Phase 1 要在跑得動本機程式的地方執行

> **基本原則**：Phase 1 必須讀得到使用者電腦上的素材，也要能執行啟動器；需要本機 Whisper turbo 模型（約 1.5GB）的只有 Groq 失敗後的備援。任何 Agent 只要讀不到本機路徑、或不能開終端機，就請使用者用他電腦上已經裝好的啟動器。檔案上傳到對話裡，不代表沙箱就能跑 Phase 1。

**這幾件事絕對不要做**（做了只會讓工具看起來壞掉、白繞一大圈；v1.0.3、v1.0.5 的學員就是這樣一直鬼打牆）：

- ❌ 在沙箱裡 `pip install faster-whisper`、下載模型、硬跑轉錄——HuggingFace 多半被擋，模型根本載不下來。
- ❌ 看到使用者上傳了影音檔，就以為沙箱可以轉。**檔案進了對話，沙箱還是做不了 Phase 1**，模型照樣下載不了。
- ❌ 主動說要「幫你產生 audio_to_md.py」或「重寫一支腳本」——使用者電腦上的安裝包早就把引擎裝好了，不要重造。

**什麼時候可以直接跑**：當前的 Codex、Claude Code 或 AntiGravity 能用本機終端機、讀得到素材路徑，網路與磁碟空間也夠，才直接執行下方的 bundled 腳本。不符合就改用專案或全域技能 `scripts/` 裡的啟動器；不論用哪個 Agent，產出格式都一樣。

### 怎麼回覆使用者：Windows（最常見）

學員大多不是技術背景，**優先教他拖檔，不要叫他打指令**。

- 正在標準四盒專案裡工作，而且專案已經放了 `200_Reference/scripts/轉逐字稿.command` 或 `200_Reference/scripts/transcribe.command`：先請使用者用專案裡的啟動器。
- 否則用全域技能 `audio-to-md/scripts/` 裡的拖檔啟動器：Windows 是 `transcribe.bat`，Mac 是 `transcribe.command`。
- 安裝器不會自己在桌面放圖示；Windows 想放到桌面，可以另外執行 `scripts/place_desktop_launcher.ps1`。
- **素材不能上傳時不要用拖檔**，改用〈不能上傳的素材〉那節的 `--local-only` 指令。

假設使用者這樣說：

> 請把這支影片整理成逐字稿：C:\Users\USER\OneDrive\Desktop\meeting.mp4
> （也可能是直接把影片檔上傳上來）

回覆要用繁體中文、分步驟、拖檔優先，例如：

```text
這段轉錄要在你自己的電腦上跑（免費，也不花 token）；我這邊的沙箱下載不了語音模型。最簡單的做法如下：

【做法一：拖檔（推薦，完全不用打字）】
1. 如果是專案素材，先看專案的 `200_Reference/scripts/` 裡有沒有啟動器；沒有的話，打開全域技能 audio-to-md 的 scripts 資料夾，找到 transcribe.bat（如果你放過桌面圖示，也可以用桌面上的「🎤 拖檔轉逐字稿」）。
2. 把影片（meeting.mp4）直接拖到這個圖示上放開。
3. 等它跑完（第一次會比較久），它會自動打開輸出資料夾。
4. 把資料夾裡的「*_逐字稿知識庫.md」傳回來給我，我接著校稿、寫段落摘要和全篇重點。

【做法二：貼一行指令（找不到圖示時）】
打開「命令提示字元」，把下面這行貼進去，引號裡面換成你的檔案位置：
"%USERPROFILE%\.audio-to-md\audio-to-md.bat" "C:\Users\你的名字\Desktop\週會錄音.mp4"

如果這段錄音不能上傳到雲端（例如學生或客戶的錄音），不要拖檔，改貼：
"%USERPROFILE%\.audio-to-md\audio-to-md.bat" --local-only "C:\Users\你的名字\Desktop\週會錄音.mp4"

找不到 audio-to-md.bat，表示本機引擎還沒裝：到你下載的安裝包資料夾，雙擊 install.bat 裝一次（只要一次），再回到做法一。
```

### 怎麼回覆使用者：Mac

```text
這段轉錄要在你自己的 Mac 上跑（免費，也不花 token）。
最簡單：專案裡如果有 `200_Reference/scripts/轉逐字稿.command` 或 `200_Reference/scripts/transcribe.command`，先雙擊專案裡的啟動器，把影片拖進視窗按 Enter；沒有的話，雙擊全域技能 audio-to-md/scripts/ 裡的 transcribe.command。
也可以打開 Terminal 貼：audio-to-md "/Users/你的名字/Desktop/週會錄音.m4a"
（系統說找不到 audio-to-md 時改貼：~/.codex/audio-to-md/audio-to-md "/Users/你的名字/Desktop/週會錄音.m4a"）
錄音不能上傳到雲端時，不要拖檔，改貼：audio-to-md --local-only "/Users/你的名字/Desktop/週會錄音.m4a"
跑完後把產生的「*_逐字稿知識庫.md」傳回來，我接著做 Phase 2。
兩個指令都找不到的話，先到全域技能 audio-to-md/scripts/ 執行一次 install.sh。
```

> 使用者把 `*_逐字稿知識庫.md` 傳回來之後，直接開始 Phase 2（校稿、段落摘要、全篇重點），**用不到原本的錄音或影片**。

---

## Step 1：找到本機啟動器（Agent 沒有終端機時的共同做法）

安裝包的 `install.bat`／`install.sh` 會準備好下列啟動器：

- **Mac 拖檔（專案內）**：標準四盒專案可以優先用 `200_Reference/scripts/轉逐字稿.command` 或 `200_Reference/scripts/transcribe.command`；專案裡的複本會改呼叫下面的指令啟動器。
- **Mac 拖檔**：全域技能的 `scripts/transcribe.command`（雙擊使用；它和 router 在同一個資料夾，用的就是主版本）。
- **Mac 指令**：三個 Agent 共用的 `audio-to-md` 指令，放在 `~/.local/share/agent-tools/python-tools/bin/`（shell 還沒載入時先 `source ~/.config/agent-tools/python-tools.env`），背後呼叫 `~/.codex/audio-to-md/audio-to-md`。從技能資料夾安裝時，這個啟動器直接指向主版本的 `scripts/audio_to_md_auto.py`，主版本更新後不必重裝。
- **Windows 拖檔**：全域技能的 `scripts\transcribe.bat`。安裝器還會在 `%USERPROFILE%\.audio-to-md\transcribe.bat` 留一份；執行 `place_desktop_launcher.ps1` 可以把它放到桌面，名稱是「🎤 拖檔轉逐字稿.bat」。
- **Windows 用指令**：`%USERPROFILE%\.audio-to-md\audio-to-md.bat`。

上面一個都沒有，就請使用者先跑一次安裝包的 `install.bat`／`install.sh`（只需要一次）。**不要在沙箱裡重新產生腳本。**

### 進階：直接跑 bundled 腳本（Codex、Claude、AntiGravity 任何能用本機終端機的環境）

```bash
# 先確認本機已有 faster-whisper 執行環境：~/.codex/audio-to-md/venv（沒有就跑一次 scripts/install.sh，
# 不要直接 pip install 到系統 Python）。router 走本機路線時會用共用指令 audio-to-md-python 的 venv。
# 已有雲端上傳同意（常駐同意檔或使用者這次說可以）：Groq 優先，失敗改本機 WhisperX、再來 faster-whisper
python3 scripts/audio_to_md_auto.py "<音訊或影片>" -o "<輸出資料夾>"
# 素材不能上傳：只用本機（WhisperX，再不行 faster-whisper）
python3 scripts/audio_to_md_auto.py "<音訊或影片>" -o "<輸出資料夾>" --local-only
```

`--allow-cloud` 只在「沒有常駐同意檔，但使用者這次明確說這段可以上傳」時才加，平常不要預設帶上。

> ⚠️ 第一次執行會下載 turbo 模型（約 1.5GB）。**在 Desktop 或網頁版的沙箱裡，這條一定失敗，別試——回頭用上面的本機啟動器。**

---

### 不想打指令：選檔視窗

`scripts/audio_md_gui.command`（Mac）和 `scripts/audio_md_gui.bat`（Windows）會打開一個小視窗：選錄音或影片（可多選，也可選整個資料夾），勾「這些錄音不能上傳雲端，只用本機轉錄」或（還沒同意雲端時）「這次同意上傳到 Groq」，選語言與輸出位置，再按「開始轉錄」。視窗會顯示目前的雲端同意狀態，轉錄一律交給 `audio_to_md_auto.py`，旗標和命令列相同；跑完可以按「打開輸出資料夾」，第二階段仍交給 Agent。

- 視窗只需要帶 Tk 的 Python，轉錄用的是引擎 venv，所以引擎 venv 沒有 Tk 也能開。Mac 啟動檔依序試引擎 venv、uv 管理的 3.12、`python-tools-python`、`/usr/bin/python3`；Windows 用引擎 venv 的 `pythonw.exe`。
- 找不到引擎時「開始轉錄」會停用，並提示先跑 `install.sh`／`install.bat`。
- 拖拉：安裝程式會一起裝 `tkinterdnd2`（`scripts/requirements-dnd.txt`，選配步驟，裝不起來也不會讓安裝失敗），錄音、影片或資料夾可以直接拖到視窗的拖放區、清單或紀錄區；拖進來的檔案不是錄音或影片會略過並說明。Mac 的引擎 venv 沒有 Tk（例如 Homebrew 的 Python）時，`install.sh` 會另建只給視窗用的 `~/.codex/audio-to-md/gui-venv`，啟動檔優先用它。沒裝成也能用按鈕選檔。
- Agent（Codex、Claude、AntiGravity 相同）：使用者要視窗時，Mac 用 `open "<skill>/scripts/audio_md_gui.command"` 幫他打開，Windows 請他雙擊 `audio_md_gui.bat`。自己轉錄時照樣用 router。`audio_md_gui.py --plan [選項] <檔案>` 只印出視窗會執行的指令、不轉錄也不上傳，`--check` 印出 Tk、引擎與雲端同意狀態。

## Step 2：執行 Phase 1（先 Groq，失敗自動改本機 WhisperX、faster-whisper）

對學員來說最簡單的仍是**拖檔啟動器**：標準四盒專案先用 `200_Reference/scripts/` 裡的專案啟動器，沒有的話用全域技能 `scripts/` 的 `transcribe.bat`（Windows）或 `transcribe.command`（Mac）。拖檔會照常駐同意檔決定要不要上傳，**不能上傳的素材請改用下面加了 `--local-only` 的指令**。

需要自己下指令時（在使用者電腦的本機啟動器上執行，**不是在沙箱**）：

```bat
:: Windows：<音訊或影片> 換成檔案位置；沒給 -o 時，輸出放在原檔同一個資料夾
"%USERPROFILE%\.audio-to-md\audio-to-md.bat" "<音訊或影片>"
"%USERPROFILE%\.audio-to-md\audio-to-md.bat" --local-only "<音訊或影片>"
```

```bash
# Mac（三 Agent 共用指令；找不到時用 ~/.codex/audio-to-md/audio-to-md）
audio-to-md "<音訊或影片>"
audio-to-md --local-only "<音訊或影片>"     # 素材不能上傳
audio-to-md --speakers on "<訪談錄音>"     # 兩人以上，標出說話者（不經 Groq）
```

直接呼叫共用的 auto router（第一次使用、而且還沒有任何雲端上傳同意時，先問一次；對方同意了才加 `--allow-cloud`）：

```bash
python3 "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_auto.py" \
  "<音訊或影片>" \
  -o "<輸出資料夾>" \
  --language auto
```

**Groq 收哪些檔**：只收 flac、mp3、mp4、mpeg、mpga、m4a、ogg、wav、webm。其他格式（mov、mkv、mts、aiff、wma、aac、opus 等）或超過 24 MB 的檔案，會先用 ffmpeg 轉成 16kHz 單聲道 mp3 再上傳，暫存檔用完就刪。電腦上沒有 ffmpeg 時不會上傳，直接改走本機。

**跑完會看到什麼**：成功時印出 `engine_used=groq`、`engine_used=whisperx` 或 `engine_used=faster-whisper`。WhisperX 成功時檔名帶 `_whisperx`（`*_whisperx_逐字稿知識庫.md`、`*_whisperx.json`、`*_whisperx_manifest.json`，分辨說話者時另有 `*_whisperx_speakers.json`）。Groq 成功時另外會有：

- `*_groq_逐字稿知識庫.md`（長稿則是 `*_groq_逐字稿知識庫_part1ofN.md` 等多個檔，再加一份 `*_groq_長稿校稿說明.txt`）
- `*_groq.json`
- `*_groq_manifest.json`

想先確認會走哪條路線、帶了哪些參數，又不要真的上傳或轉錄，就加 `--dry-run`。

使用者想比較兩個引擎時，同一個音檔各用本機 Whisper 和 Groq 跑一次，再逐項對照：

- 有沒有漏字或多字。
- 簡繁、標點與錯字各有多少。
- 時間戳切得夠不夠細，適不適合之後逐段校稿。
- 能不能接受上傳到雲端，以及 API 的費用。

**可以餵什麼檔**：音訊（mp3、m4a、wav、flac、aac 等）或影片（mp4、mov、mts、mkv、webm 等，音軌會自動取出）。

| 旗標 | 作用 |
|------|------|
| `--local-only` | **素材不能上傳時一定要加**：只跑本機（WhisperX，再不行 faster-whisper），`--allow-cloud`、環境變數和常駐同意檔都不理 |
| `--engine faster-whisper` | 只走本機 faster-whisper（預設 `auto` 是 Groq → WhisperX → faster-whisper；`whisperx` 只走 WhisperX；`groq` 是只走 Groq） |
| `--speakers on` | 兩人以上：不經過 Groq，WhisperX 同時分辨說話者（`auto` 先探測；預設 `off`）；需要 Hugging Face token |
| `--min-speakers 2` | 說話者分辨的人數下限（`--max-speakers` 是上限；`--speakers on` 沒給時用 2） |
| `--allow-cloud` | 確認這次可以上傳到 Groq（沒有常駐同意檔時才需要） |
| `--local-model large-v3-turbo` | 本機模型（WhisperX 與 faster-whisper 共用）；**這是預設值，也建議一直用它**（約 1.5GB，中文品質底線），不要換成 small 或 base |
| `--groq-model whisper-large-v3-turbo` | Groq 模型（預設值） |
| `--language zh` | 指定語言（預設 `auto`，由模型自己判斷） |
| `--beam-size 1` | 讓本機跑快一點（預設 5，品質較好） |
| `--chunk-min 6` | 逐字稿每隔幾分鐘開一個時間段（每段配一格摘要） |
| `--split-min 35` | 錄音長於幾分鐘就自動拆檔（兩條路線都適用；設 `0` 關閉） |
| `--part-min 18` | 拆檔時每個小檔約幾分鐘 |
| `--device cpu` | 預設 cpu，各平台都能用；有 NVIDIA 顯示卡可以設 `cuda` |
| `--dry-run` | 只印出路線和指令，不上傳也不轉錄 |
| `--model`、`--auto` | 舊版啟動器的寫法照樣接受：`--model` 就是 `--local-model`（只影響本機路線），`--auto` 不會改變任何行為 |

產出是一份 `*_逐字稿知識庫.md`，外加 `*_manifest.json`。

---

## 長稿自動拆檔（v1.2 起，從結構上解決「太長就被 AI 摘要」）

**為什麼要拆**：整份長稿塞進一次回覆，會碰到輸出長度上限，AI 就可能偷偷改交摘要——時間戳不見、內容被壓短。這是架構上的問題，靠提示詞擋不住；解法是在 Phase 1 輸出時就把稿子隔開。

**怎麼拆**：錄音**長於 35 分鐘**（`--split-min`）時，Phase 1 會把骨架拆成好幾個 **約 18 分鐘**（`--part-min`）的小檔：`*_逐字稿知識庫_part1ofN.md`、`part2ofN.md`……，另附一份 `*_長稿校稿說明.txt`（Groq 路線的檔名中間多一段 `_groq`）。兩條路線共用同一支 `scripts/audio_to_md_split.py`，router 會把 `--split-min`／`--part-min` 同時傳給兩邊（加 `--dry-run` 就看得到）。35 分鐘以內的短稿照舊只有一個檔，流程不變。不想拆就設 `--split-min 0`。

**Phase 2 怎麼校這些小檔（一次一個）**：

- 一個 part 檔交給當前 Agent 校一次（下方的校稿規則照樣適用）。校完執行 `check_proofread.py <part 原稿> <part 校稿> --final`，結果 PASS 才**換下一個 part**；**不要把幾個 part 一起貼上去**。
- 每個 part 都短到能在一次回覆裡完整輸出，結構上就不會被摘要。
- 全部校完後，照 part 編號順序頭尾相連，就是整份逐字稿（時間戳本來就連續，直接接上即可）。

> 對沒有 subagent、也不能分段寫檔的 Agent 介面來說，這點特別重要：隔離靠的是 Phase 1 先把長稿拆成小檔，不必依賴哪個 Agent 的 context 上限。

## Step 3：當前 Agent 做 Phase 2（校稿、摘要、重點）

> [!danger] 校稿規則（最重要；違反了就會發生學員回報的「太長被 AI 摘要、時間戳不見、原話被改寫」）
> 1. **逐字內容一字不少**：每一行 `**[時間戳]**` 都要留著，行內的話不刪、不併到別行、不改寫、不修飾成書面語。可以動的只有：簡體轉繁體、確定的錯字、補標點、合理斷句，以及多人對話時在句首標出講者。
> 2. **斷句有明確界線，可以用機器檢查**：「合理斷句」只能在原句裡插入標點或換行，**一個字都不能增加、刪除或替換**。語助詞和口頭禪（嗯、然後、就是、那個、對對對）、重複、口吃、說錯的地方都原樣保留。檢查方法：把校稿後那一行的標點和換行全部拿掉，必須跟原稿那一行拿掉標點後**逐字相同**（只有簡繁、確定的錯字、查證過的專有名詞例外）。不一樣，就表示你增刪了字，違規。
> 3. **錯字的定義很窄**：只算 Whisper 把同音或字形相近的字聽錯（例如 在／再、的／得、企業重心→勤業眾信）。講者自己的重複、口吃、贅詞**不是錯字**，不能拿「修錯字」當理由刪掉或改掉。
> 4. **不准跨行搬字**：斷句和加標點都只能在同一行 `**[時間戳]**` 裡進行，不能把一行的字搬到另一個時間戳下面。
> 5. **🔸 不是可以刪改的許可**：🔸 只表示這一行可能有聽錯的字，要先檢查用字，處理權限跟一般行完全一樣——不能因為「把握低」就刪掉、縮短或改寫整行。真的聽不清楚才標「（聽不清）」，不能自己補寫。
> 6. **一段一段處理，一次只輸出一段**：用 Edit 逐段填，**一次 Edit、一次回覆只能涵蓋一個 `## ⏱ 時間段`**。就算覺得一次做完比較快，也絕不在同一次輸出裡放兩個以上時間段的逐字內容——放多段就會撞到長度上限、被截成摘要，這正是這個問題的根源。做完一段就停，等下一輪再繼續。某一段一次放不下時，直接說「本段過長，拆 a/b 續做」，絕不默默縮短帶過。
> 7. **用腳本自檢，不要自己數**：執行 `scripts/check_proofread.py <原稿> <_校稿.md>`。它會檢查：(a) 校稿裡 `**[` 開頭的行數**不少於原稿**，也**不少於原稿開頭 YAML 的 `segments`**（拆檔時就是那個 part 的段數，不要拿 manifest.json 裡整支錄音的總數去比 part 檔），而且每個時間戳都還在；(b) 逐字內容的中文字數**至少是原稿的 0.95 倍**，任何一個 `## ⏱ 時間段` 少了一成以上（超過 10%）就判 FAIL，那一段要重做。講者標示、查證紀錄和 `⚠️ 專名待查證` 不算進字數。看到 `RESULT=PASS` 才算過關。有共用的 `python-tools-python` 就用它跑（內含 OpenCC，會先統一簡繁再列逐字差異），沒有就用 `python3`。
> 8. **每段回報四個數字**：每做完一段就跑一次腳本，把那一段的「原稿行數／校稿行數／原稿字數／校稿字數」回報給使用者，那段 OK 才進下一段。腳本列出的每一個 `DIFF`（多出來的字、少掉的字、長度不同的替換）都要確認是確定的錯字或查證過的專名，而且留有紀錄；不是的話就改回原字。
> 9. **交付順序鎖死**：驗收只看「逐字內容」，不看摘要欄。一定要先把所有時間段的逐字校稿做完並通過上面的自檢，**最後**才填段落摘要和全篇重點，再加 `--final` 跑一次（佔位文字全部換掉才會 PASS）。逐字內容還沒全部通過就先填摘要欄，一律視為拿摘要頂替逐字，等於沒完成。

先把 `*_逐字稿知識庫.md` 複製成 `*_逐字稿知識庫_校稿.md`（原檔不動），之後都在校稿檔上照檔內提示完成：

1. **校稿分兩層**
   - **第一層：語句**（上面的規則不變）。簡體轉繁體（台灣用語）、改錯字、補標點、合理斷句，多人對話時標講者。**不准**憑空改寫，也不准加上講者沒說的話；聽不清楚就標「（聽不清）」，**絕不自己編**。
   - **第二層：專有名詞查證**。語句層抓不到一種錯：模型很有把握地把少見的專有名詞寫成發音相近的常見詞，讀起來通順、事實卻錯了（例如 企業重心→勤業眾信、串上閒絲→川上賢司、Tina Selig→Seelig）。挑候選時看這個詞在句子裡扮演什麼角色，而不是看信心分數：
     - 當主詞，後面接的是要有人去做的動作（「XX 觀察到…」）
     - 後面跟著身分或類別詞（XX 教授・公司・遊戲・書）
     - 前面有「叫做」「就是」這類帶出名稱的詞
     - 你自己也沒把握真的存在的人名、地名、品牌、書名、機構
     - 標了 🔸（Phase 1 把握低）的片段，優先檢查

     候選通常有 5 到 20 個，逐一用 **WebSearch 查證**：
     - 查到更可信的寫法：改正，並**留下紀錄**，例如 `（查證：原聽寫「企業重心」→「勤業眾信」）`
     - 查不到：保留原字，加註 `⚠️ 專名待查證`，交給使用者判斷
     - **沒有 WebSearch 可以用：全部加註 `⚠️ 專名待查證`，不要憑感覺猜改**

     > 重點：每一處修改都**要有外部查證依據，而且全程留下紀錄**。這沒有違反「不准憑空編造」，只是補上「查證過才能改」這一塊；用句中角色篩選候選，則是為了不必每個詞都去搜尋、浪費 token。
2. **段落摘要**：每個 `## ⏱ 時間段` 底下的「段落摘要」欄，寫 2 到 3 句重點，加上 4 到 8 個關鍵字。
3. **全篇重點**：文末的「重點 / 待辦 / 金句」欄要填好；沒有待辦就寫「無」，不要留著「（若有）」。`--final` 會擋下沒填或被整欄刪掉的摘要、關鍵字、重點、待辦、金句欄。

只替換佔位文字；時間戳和時間段標題都不動。**長逐字稿一定分段處理（見上面的規則），不准一次把全文重寫。**

🔸 表示 Phase 1 的模型對這一句比較沒把握，請先檢查（可能有聽錯的字）。但把握低**不是**刪減的理由：🔸 行一樣要逐字保留，只能改同音錯字或查證過的專名（並留紀錄），內容一個字都不能少。

---

## Step 4：另存新檔（原檔不覆寫，留作對照基準）

校好的內容存成**新檔** `{主題}_逐字稿知識庫_校稿.md`，**不要覆寫 Phase 1 的原檔**。原檔保留了所有原始時間戳和字數，是自檢唯一可信的對照；一旦覆寫，「逐字有沒有變少」就再也驗不出來（`check_proofread.py` 發現原稿和校稿是同一個檔，會直接拒絕執行）。交付前執行：

```bash
python3 "{{SYNC_ROOT}}/skills/audio-to-md/scripts/check_proofread.py" "<原稿.md>" "<原稿>_校稿.md" --final
```

看到 `RESULT=PASS` 才算完成；回報時附上腳本輸出的每段四個數字和 RESULT 那一行。全部通過之後，原檔要不要刪由使用者決定。

**放在專案裡時的存放位置**：在標準四盒專案（有 `100_Todo/`）裡執行時——

- 過程中的素材與暫存檔放 `100_Todo/drafts/<任務名>/`。
- 逐字稿與校稿成品直接放 `100_Todo/projects/<任務名>/`，**不要再多開一層 `output/`**。
- 執行 Phase 1 時，用 `-o 100_Todo/projects/<任務名>/` 指定輸出位置。

---

## 跟同系列工具一起用（完整的 RAG 素材）

一堂有投影片也有講解的課程錄影，可以這樣拆：

1. `audio-to-md` → 講解內容的逐字稿知識庫
2. `vlm-to-md` 處理投影片截圖的畫面，`doc-to-md` 處理 PDF、簡報檔與文件裡的文字
3. 三份合在一起，聲音、圖片、文字就都能進 RAG

---

## 疑難排解

| 狀況 | 怎麼處理 |
|------|----------|
| 在沙箱裡 `pip install` 或下載模型失敗（HuggingFace 被擋） | **這是預期中的，不要重試**。Desktop 和網頁版本來就轉不了；請使用者在自己的電腦上，用專案 `200_Reference/scripts/` 的啟動器、全域技能 `scripts/` 的拖檔啟動器或指令啟動器跑 Phase 1 |
| 使用者貼了 `C:\...` 或 `/Users/...` 這類本機路徑，或直接上傳了影音檔 | 兩種情況處理方式相同：先請他用專案 `200_Reference/scripts/` 的啟動器；專案沒有啟動器時，再用全域技能 `scripts/` 的 `transcribe.bat`／`transcribe.command` 或指令啟動器產生 `*_逐字稿知識庫.md`，傳回來做 Phase 2。**不要在沙箱裡嘗試轉錄** |
| 素材不能上傳到雲端 | 不要用拖檔；改用指令並加 `--local-only`（Mac：`audio-to-md --local-only "<檔>"`，Windows：`audio-to-md.bat --local-only "<檔>"`）。第一行必須印出 `local-only=yes upload=no` |
| 拖檔啟動器顯示「找不到本機引擎」 | 本機 venv 或 router 不在。到全域技能 `audio-to-md/scripts/` 執行一次 `install.sh`（Windows 是 `install.bat`）；新版啟動器會先找同一資料夾的 router，再找 `~/.codex/audio-to-md/audio-to-md` |
| 安裝時說 Python 版本不相容 | 安裝 Python 3.12，關掉 Terminal 或視窗後重新執行 `install.sh`／`install.bat` |
| 第一次跑很久 | 正在下載 turbo 模型（約 1.5GB），之後就會變快。請耐心等，不要因此改用小模型 |
| 轉出來的字有點粗糙 | 正常；turbo 已經是品質底線，其餘交給當前 Agent 照 Phase 2 的規則校正 |
| 本機 Whisper 和 Groq 哪個好 | 正式轉錄預設用 Groq，通常比較快，繁體與標點也比較接近能直接讀的樣子。Groq 不能用或素材規定只能本機時，改用 WhisperX（2026-12-15 真人影片實測字錯率 5.1%），再不行 faster-whisper |
| Groq 找不到 API key | 檢查 `GROQ_API_KEY` 或 `~/.codex/secrets/groq_api_key`；金鑰不要寫進 repo、Obsidian 或對話裡 |
| Groq 不能處理這段音訊 | router 立刻改用本機 WhisperX（再不行 faster-whisper），回報它印出的 `reason=groq-exit-N: …`（金鑰／API／網路／額度／模型／上傳的實際原因）；如果素材本來就只能本機，一開始就該加 `--local-only` |
| 電腦很慢或記憶體不大 | 加 `--beam-size 1` 加速；`--compute-type int8` 本來就是預設。**模型仍然用 turbo** |
| 影片轉不出聲音 | 先確認影片有音軌；faster-whisper 內建 PyAV，可以直接取出音軌，不需要系統的 ffmpeg |
| 多人對話分不出誰在說話 | 轉錄時加 `--speakers on`（不確定人數用 `--speakers auto`），WhisperX 會在每行前標「**說話者 A**：」；Phase 2 依內容把代號換成真名。沒加這個旗標、或走的是 Groq／faster-whisper 時，逐字稿沒有講者，才由當前 Agent 依語氣和內容標 |
| 產生的 MD 太短，只有十幾分鐘（比實際長度短） | **先檢查音訊檔有沒有下載完整**。這通常不是 Groq 或 Whisper 的限制，而是下載腳本（例如用 `curl`）抓大檔時網路中斷；轉碼工具（例如 `ffmpeg`）照樣能把截斷的檔轉成 MP3 而且不報錯。解法：下載腳本比對 `Content-Length` 標頭，確認檔案大小完全一致，或加上自動重試 |

## 解除安裝

本機引擎可以整個移除，技能本身（共用主版本）不受影響，之後再跑一次安裝器就能裝回來。

- **Mac**：把 `~/.codex/audio-to-md/` 整個資料夾移到垃圾桶（裡面有 venv、指令啟動器和雲端上傳同意檔）。如果安裝時在 `~/.zshrc`（或 `~/.bash_profile`、`~/.bashrc`）加過 `# audio-to-md` 那兩行 PATH 設定，也一併刪掉；有共用 loader 的電腦不會加這兩行。
- **Windows**：刪除 `%USERPROFILE%\.audio-to-md\` 資料夾；桌面上如果放過 `transcribe.bat`，也一起刪。
- **本機模型**（約 1.5GB）在 HuggingFace 的快取裡：`~/.cache/huggingface/hub/` 底下名稱含 `faster-whisper-large-v3-turbo` 的資料夾（Windows 在 `%USERPROFILE%\.cache\huggingface\hub\`）。其他工具可能也共用這個快取，確定沒在用再刪。
- **Groq 的 API key** 存在 `~/.codex/secrets/`，其他技能也會用到，解除安裝時不要刪。
AGENT_LAZYPACK_AUDIO_TO_MD_SKILL_MD_0E95F5A366

# audio-to-md/references/execution-notes.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/references/execution-notes.md")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/references/execution-notes.md" <<'AGENT_LAZYPACK_AUDIO_TO_MD_REFERENCES_EXECUTION_NOTES_MD_F65D5054D2'
# audio-to-md 執行紀錄、Python 內嵌與踩坑

本文件記錄 `audio-to-md` 在 Codex、Claude、AntiGravity／LazyPack 中的實際整合方式（目前安裝器 v1.4.0；v1.2.0 安裝包的經過留在〈歷史〉）。目標是讓其他人使用 `codex_installation` LazyPack repo 時，能重建相同效果：Phase 1 正式轉錄 Groq-first，Groq 無法使用或素材要求 local-only 時 fallback 到本機 WhisperX、再來 faster-whisper（2026-12-15 起）；產出 Markdown 後由當前 Agent 依同一套 Phase 2 校稿契約處理。

## 目前 Skill Package

全域 skill 實體：

```text
{{SYNC_ROOT}}/skills/audio-to-md/
```

必要檔案：

```text
SKILL.md
references/usage-guide.md
references/execution-notes.md
scripts/audio_to_md_auto.py      # 正式入口：Groq → WhisperX → faster-whisper，--local-only 只走本機
scripts/audio_to_md_groq.py      # Groq 路線
scripts/audio_to_md_whisperx.py  # 本機 WhisperX 路線（呼叫 video-processing-automation 的 transcribe_whisperx.py，可分辨說話者）
scripts/audio_to_md.py           # 本機 faster-whisper 路線
scripts/audio_to_md_split.py     # 三條路線共用的長稿分檔（被上面三支 import）
scripts/check_proofread.py       # Phase 2 完工自檢
scripts/requirements.txt
scripts/install.sh               # Mac / Linux
scripts/install.bat              # Windows
scripts/transcribe.command       # Mac 拖檔啟動器（要有執行權限）
scripts/transcribe.bat           # Windows 拖檔啟動器
scripts/place_desktop_launcher.ps1
tests/test_audio_to_md.py
```

LazyPack 可攜化文件：

```text
{{SETUP_REPO}}/200_Reference/lazy-pack/33-Audio-to-Markdown-Skill-安裝.md
```

## Phase 1 優先序

規則：

- 正式轉錄預設 Groq `whisper-large-v3-turbo`。
- 使用者／專案已有雲端上傳同意時，不必每次重問；尚未同意時只在第一次使用前確認。
- Groq 缺少或無效 key、API／網路／額度／模型／上傳失敗，或素材要求 local-only 時，立即 fallback 到本機 WhisperX `large-v3-turbo`（共用 runtime `whisperx-python`，由 video-processing-automation 的 `install_whisperx.sh` 安裝；沒裝就跳過），再不行 faster-whisper `large-v3-turbo`。
- 兩人以上的錄音加 `--speakers on`：不經過 Groq，WhisperX 同時分辨說話者，逐字行前加「**說話者 A**：」；`--speakers auto` 先探測。
- 同一次 Groq 失敗不要無限重試；fallback 後回報實際引擎與原因。
- 三種引擎只影響「文字從哪裡來」；Markdown 產出後，Phase 2 完全相同。

## 目前的安裝方式（install.sh v1.4.0）

在全域技能資料夾執行：

```bash
bash "{{SYNC_ROOT}}/skills/audio-to-md/scripts/install.sh"
```

安裝結果：

```text
~/.codex/audio-to-md/venv/            # faster-whisper 執行環境
~/.codex/audio-to-md/audio-to-md      # 指令啟動器，直接指向主版本 scripts/audio_to_md_auto.py
~/.codex/audio-to-md/cloud-upload-approved   # 只有安裝時回答 y 才會建立（常駐雲端同意）
```

- 從技能資料夾安裝時**不再複製腳本**：啟動器指向主版本，主版本更新後不必重裝，也不會出現「安裝資料夾裡是舊版」的分岔。只有從 `skill.zip` 暫時解壓安裝時，才把 router、兩條路線、`audio_to_md_split.py`、`check_proofread.py` 複製到安裝資料夾。
- **不建立桌面檔**：Mac 的拖檔啟動器就是技能 `scripts/transcribe.command`（雙擊；它先找同資料夾的 router，再找 `~/.codex/audio-to-md/audio-to-md`，最後才找舊版留下的複本）。專案要放啟動器時，複製 `transcribe.command` 到 `200_Reference/scripts/`，它會改用指令啟動器。
- 有三 Agent 共用 loader（`~/.config/agent-tools/python-tools.env`）時不改 shell profile；共用指令 `audio-to-md`、`audio-to-md-python` 在 `~/.local/share/agent-tools/python-tools/bin/`，由 LazyPack Item 34／16 建立。
- Windows 的 `install.bat` 仍複製腳本到 `%USERPROFILE%\.audio-to-md\`（含 `audio_to_md_split.py`，兩條路線都要 import 它）；主版本更新後要重跑一次 `install.bat`。

本機驗證指令：

```bash
~/.codex/audio-to-md/audio-to-md --help
audio-to-md "<任一音檔>" --dry-run              # 看會走哪條路線與傳了哪些參數
audio-to-md "<任一音檔>" --dry-run --local-only  # 必須沒有 route=groq
```

### 歷史：v1.2.0 安裝包（2026-06）

當時的安裝包是 `install.sh`＋`skill.zip`＋`assets/transcribe.command`，安裝器會複製 `audio_to_md.py`、建立桌面「轉逐字稿.command」並預先下載模型。之後改成 Groq-first 時，舊安裝資料夾裡只留著那份舊 `audio_to_md.py`，啟動器卻要找 `audio_to_md_auto.py`，拖檔啟動器因此報「找不到本機引擎」。後來的安裝器改成上面那種直接指向主版本的做法。

## 本機 Whisper 實測

測試音檔：

```text
~/.codex/voxcpm2-voice-cloner/voices/<名字>/ref_voice.wav
```

執行指令：

```bash
~/.codex/audio-to-md/audio-to-md \
  "$HOME/.codex/voxcpm2-voice-cloner/voices/<名字>/ref_voice.wav" \
  -o "<專案根目錄>/100_Todo/projects/<任務名>" \
  --language zh \
  --beam-size 1
```

輸出：

```text
ref_voice_逐字稿知識庫.md
ref_voice_manifest.json
```

實測結果：

```text
時長：00:14
語言：zh
segments：4
低信心：0
```

本機 Whisper 原始逐字：

```text
今天我正在录制一段授权的参考声音
这段录音会用于本机语音合成测试
我会保持自然语速、清除发音
并完整朗读与逐字稿相同的内容
```

觀察：

- 字數完整。
- 輸出是簡體，需要 Phase 2 轉繁中。
- 「清楚發音」被聽成「清除發音」，需要 Phase 2 依原始逐字稿或語意修正。
- 本機輸出 4 個 segments，較適合逐行校稿。

## Groq 雲端 STT 整合

Groq 路線原本存在於 `video-processing-automation` 的 `transcribe_groq.py`，用途是影片字幕 JSON/SRT。這次整合時不要直接把 video-processing 的字幕流程搬進來，而是新增 `audio-to-md` 專用腳本：

```text
scripts/audio_to_md_groq.py
```

這支腳本做三件事：

- 讀取 `GROQ_API_KEY` 或 `~/.codex/secrets/groq_api_key`。
- 上傳音訊/影片到 Groq OpenAI-compatible transcription endpoint。
- 直接輸出 audio-to-md 相同語意的 Markdown 骨架、Groq JSON 與 manifest。

Groq key 規則：

```text
~/.codex/secrets/groq_api_key
```

權限應為：

```text
600
```

不要把 key 寫進 repo、LazyPack、Obsidian、聊天、shell snapshot 或截圖。

Groq 執行指令：

```bash
python3 "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_groq.py" \
  "$HOME/.codex/voxcpm2-voice-cloner/voices/<名字>/ref_voice.wav" \
  -o "<專案根目錄>/100_Todo/projects/<任務名>" \
  --language zh
```

輸出：

```text
ref_voice_groq_逐字稿知識庫.md
ref_voice_groq.json
ref_voice_groq_manifest.json
```

實測中先用 `video-processing-automation/scripts/transcribe_groq.py` 驗證 Groq STT 可用，得到：

```text
55 words / 1 segment / 14.0s
```

Groq 原始逐字：

```text
今天,我正在錄製一段授權的參考聲音。這段錄音會用於本機語音合成測試。我會保持自然語速、清楚發音,並完整朗讀與逐字稿相同的內容。
```

觀察：

- 直接輸出繁中。
- 正確辨識「清楚發音」。
- 標點接近可讀狀態。
- 短音檔只輸出 1 個 segment，逐段校稿顆粒較粗；長音檔可依 chunk 分段或後續再調整。

## 比較結果

測試逐字稿 ground truth：

```text
今天我正在錄製一段授權的參考聲音。這段錄音會用於本機語音合成測試，我會保持自然語速、清楚發音，並完整朗讀與逐字稿相同的內容。
```

比較：

| 項目 | 本機 Whisper | Groq |
| --- | --- | --- |
| 是否完整 | 完整 | 完整 |
| 簡繁 | 簡體 | 繁中 |
| 錯字 | 「清楚」誤成「清除」 | 正確 |
| 標點 | 幾乎無標點 | 有基本標點 |
| segments | 4 | 1 |
| 隱私 | 不上傳 | 會上傳到 Groq |
| API key | 不需要 | 需要 |

結論：

- 在這段 14 秒短中文乾淨錄音上，Groq 產出品質較優。
- 目前正式路由以 Groq 優先。
- Groq 無法使用或 local-only 時依序 fallback 到 WhisperX、faster-whisper（2026-12-15 起；這段 14 秒錄音的比較是更早做的，當時只有 faster-whisper）。

## Phase 2 共用流程

不論 Phase 1 來自本機 Whisper 或 Groq，Markdown 產出後一律走同一套流程：

1. 不覆寫原始骨架，另存 `_校稿.md`。
2. 保留每個 `**[時間戳]**` 行。
3. 只做簡繁、確證錯字、標點、斷句、講者標示與專名查證留痕。
4. 補每段摘要與關鍵字。
5. 補全篇重點、待辦、金句。
6. 跑 `scripts/check_proofread.py <原稿> <校稿> --final`，它會檢查：
   - 校稿後時間戳行數 >= 原稿行數，也 >= 原稿 YAML `segments`（分檔時是該 part 的段數，不是 manifest 的全片總數）
   - 每個時間戳都還在、每個時間段都還在
   - 逐字主體中文字數 >= 原稿 x 0.95，任一時間段掉超過 10% 就 FAIL
   - `--final` 時摘要與重點的佔位都已換掉，原稿每個要填的欄位（摘要、關鍵字、3-5 個重點、待辦或行動項、可摘金句）都還在且有內容；沒有待辦寫「無」
7. `RESULT=PASS` 才算完成；`DIFF` 列出的增刪字要逐一確認是確證錯字或查證專名。

本次 Phase 2 測試另存：

```text
100_Todo/projects/<任務名>/ref_voice_逐字稿知識庫_校稿.md
```

自檢結果：

```text
raw timestamp lines: 4
edited timestamp lines: 4
manifest segments: 4
```

## LazyPack Python 內嵌方式

`lazy-pack/33-Audio-to-Markdown-Skill-安裝.md` 必須內嵌完整 skill package，讓其他人只靠 LazyPack repo 就能安裝：

內容就是上方〈必要檔案〉整個資料夾（由 `sync-lazypack-embeds.py` 依技能資料夾自動產生，不手動挑檔）。

內嵌使用 Bash heredoc：

```bash
mkdir -p "{{SYNC_ROOT}}/skills/audio-to-md/scripts"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_groq.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_GROQ_PY'
# Python source here
AGENT_LAZYPACK_AUDIO_TO_MD_GROQ_PY
```

踩坑：

- 新增腳本（例如 `audio_to_md_groq.py`、`audio_to_md_split.py`、`check_proofread.py`）後，若只更新全域 skill、不重建 LazyPack Item 33，第二台電腦安裝時會缺檔；`audio_to_md_split.py` 缺了兩條路線都會 import 失敗。
- Groq 是 cloud route，不能把 API key 寫進 LazyPack；LazyPack 只能寫 key 檔路徑與權限規則。
- 若 top-level 文件中的 shell example 用反斜線續行，產生器字串要避免 Python 把反斜線吃掉；可用獨立 fenced code block 直接寫多行。
- `audio_to_md.py` 內部的模型、beam size、chunk size 是本機 fallback 的技術預設；不要與 Groq-first 的引擎優先序混淆。

## 主要踩坑與固定規則

### 1. Groq 是正式轉錄預設

使用者／專案已有雲端上傳同意且 key 可用時，直接使用 Groq，不需每次重問。

### 2. WhisperX 是第一 fallback，faster-whisper 是第二

Groq 缺 key、驗證失敗、API／網路／額度／模型／上傳失敗，或素材要求 local-only 時，立即改用 WhisperX；WhisperX 沒裝、對齊模型沒有這個語言或轉錄失敗時再改 faster-whisper（router 印 `fallback=faster-whisper reason=whisperx-…`）。若從未取得雲端上傳同意，第一次使用 Groq 前先確認；拒絕時也直接走本機。2026-12-15 的實測與順序調整見 video-processing-automation 的 `references/stt-route-guide.md`。

### 3. 產出文字後流程完全相同

不要因為 Groq 來源來自 `video-processing-automation`，就把後續改成 SRT 清理、影片字幕燒錄或影片上架流程。`audio-to-md` 的後處理永遠是 Markdown 逐字稿知識庫流程。

### 4. Desktop / Web 沙箱不是本機轉錄位置

若使用者在任一 Agent Desktop／網頁／沙箱上傳影音檔，不代表當前環境可以下載 Whisper 模型或執行本機 runtime。除非當前 Codex、Claude 或 AntiGravity 環境可使用本機終端且有外網，否則本機 Whisper 應由使用者電腦上的 launcher 執行。

### 5. Groq 大檔案需要壓縮或切段

Groq 上傳有大小限制，也只收 flac、mp3、mp4、mpeg、mpga、m4a、ogg、wav、webm。`audio_to_md_groq.py` 在超過安全大小（24 MB）或格式不在清單時，先用 ffmpeg 轉成 16kHz mono 32kbps mp3 再上傳（2026-11-29 起；之前 mov、aiff 這類會原樣上傳、被拒絕後才改走本機，等於白傳一次）；暫存 mp3 不論成功失敗都會刪。壓縮後仍太大時，要手動切段。key 檔是空的時不上傳，直接改走本機。

### 6. Groq segments 可能比本機少

短檔 Groq 可能回傳 1 個 segment，但 word-level JSON 仍可完整。比較品質時不要只看 segment 數；要同時看完整性、錯字、標點、簡繁和可校稿性。

### 7. 本機 Whisper 可能輸出簡體或常見同音錯字

這是 Phase 2 需要處理的正常情況。素材是 local-only 而走本機時，不要為了追求完美而改用 Groq；交給 Phase 2 校稿修正。

### 8. 常駐同意檔會讓所有素材預設上傳

安裝時回答 y 會建立 `cloud-upload-approved`，之後 auto 與拖檔啟動器都會先上傳 Groq。不能上傳的素材一律加 `--local-only`（只跑本機，無視同意檔與 `--allow-cloud`）。

### 9. bash 3.2 會把緊接在變數後的中文吃進變數名

macOS 內建 `/bin/bash` 是 3.2，`"$PY，"` 這種寫法會把全形標點的位元組當成變數名的一部分，印出亂碼或空字串。腳本裡變數後面緊接中文時一律寫 `${PY}`。

## 安裝後驗證清單

```bash
S="{{SYNC_ROOT}}/skills/audio-to-md"
for f in SKILL.md references/usage-guide.md references/execution-notes.md \
         scripts/audio_to_md_auto.py scripts/audio_to_md_groq.py scripts/audio_to_md_whisperx.py scripts/audio_to_md.py \
         scripts/audio_to_md_split.py scripts/check_proofread.py; do
  test -f "$S/$f" || echo "缺 $f"
done
test -x "$S/scripts/transcribe.command" || echo "transcribe.command 沒有執行權限（chmod +x）"
(cd "$S" && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests)
~/.codex/audio-to-md/audio-to-md --help
```

Groq route 驗證前先確認：

```bash
test -f ~/.codex/secrets/groq_api_key
stat -f '%Sp %N' ~/.codex/secrets/groq_api_key
```

權限應為 `-rw-------`。
AGENT_LAZYPACK_AUDIO_TO_MD_REFERENCES_EXECUTION_NOTES_MD_F65D5054D2

# audio-to-md/references/usage-guide.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/references/usage-guide.md")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/references/usage-guide.md" <<'AGENT_LAZYPACK_AUDIO_TO_MD_REFERENCES_USAGE_GUIDE_MD_08E0917ECC'
# audio-to-md 參考：Phase 2 做法（Codex、Claude、AntiGravity 共用）

## 骨架從哪裡來

帶時間戳的骨架 `*_逐字稿知識庫.md` 可能出自 Groq Whisper，也可能出自本機 WhisperX 或 faster-whisper。

- 正式的 Phase 1 固定先試 Groq。Groq 沒有金鑰、金鑰驗證不過，或是 API、網路、額度、模型、上傳任何一環出錯，就馬上改用本機 WhisperX，再不行 faster-whisper。
- 用 Groq 代表音檔會上傳。使用者或專案還沒同意過的話，第一次用之前問一次。
- 素材不能上傳時，Phase 1 一定要加 `--local-only`：只跑本機，常駐同意檔也不看。

不管骨架是哪個引擎產生的，拿到 Markdown 之後的 Phase 2 都一樣。當前的 Codex、Claude 或 AntiGravity 要做下面三件事。

## 一、校稿（分兩層，最重要）

### 第一層：把語句校順

每一行時間戳都逐字處理：

- 簡體換成繁體（台灣用語）。
- 改掉 Whisper 聽錯的字、補標點、合理斷句。斷句只能在同一行 `**[時間戳]**` 裡加標點或換行：每一行時間戳都要留著，不合併，也不把字搬到別行（完整規則在 `SKILL.md`〈Step 3〉）。
- 多人對話時：Phase 1 加了 `--speakers on`（或 `auto` 探測到多人）的骨架，每行已經有「**說話者 A**：」這類代號，校稿時依內容換成真名或保留代號，不刪、不搬到別行；骨架沒有講者時（Groq、faster-whisper，或沒加旗標），才依語氣和內容自己標（例如 **講者A：**、**講者B：**）。
- 能做的就只有上面這些。**不准**改動原意，也不准替講者加話；聽不清楚就標「（聽不清）」，**絕對不要自己編**。

### 第二層：查證專有名詞

第一層抓不到一種錯：讀起來很通順，事實卻不對的專有名詞，例如 企業重心→勤業眾信、串上閒絲→川上賢司、鬼舞者→鬼武者、Tina Selig→Seelig。

會這樣是語音辨識的機率特性造成的：少見的人名、機構或譯名，根本不在模型的候選字裡，機率就集中到發音相近的常見詞上，而且模型對它很有把握（avg_logprob 看起來很正常）。換句話說，**模型不是猶豫，而是很有自信地選錯**，所以光靠語感或信心分數都抓不出來。

挑候選時看這個詞在句子裡扮演的角色，跟信心分數無關：

- 當主詞，而且後面接的是要有人去做的動作；
- 後面跟著身分或類別詞（XX 教授・公司・遊戲・書）；
- 前面有「叫做」「就是」把它帶出來；
- 你自己也不確定真的存在的人名、地名、品牌、書名、機構；
- 標了 🔸 的片段，優先看。

候選通常有 5 到 20 個，逐一用 **WebSearch 查**：

- 查到更可信的寫法就改，並留下紀錄，例如 `（查證：原「企業重心」→「勤業眾信」）`；
- 查不到就保留原字，加註 `⚠️ 專名待查證`；
- 沒有 WebSearch 可用，就全部加註 `⚠️ 專名待查證`，不要憑感覺改。

**每一處修改都要有外部依據，而且留下紀錄。** 這是把規則講得更精確，不是放寬：使用者隨時看得到改了什麼、為什麼改。

🔸 代表 Phase 1 對這一段比較沒把握（avg_logprob 偏低），請先檢查。

## 二、段落摘要

每個 `## ⏱ 時間段` 底下的「段落摘要」欄：寫 2 到 3 句這一段的重點，再列 4 到 8 個方便搜尋的關鍵字。

## 三、全篇重點

文末的「重點 / 待辦 / 金句」欄：3 到 5 個重點、待辦或行動項目（沒有就寫「無」），以及 1 到 3 句值得摘錄的話。`check_proofread.py --final` 會擋下還留著佔位文字、或被整欄刪掉的欄位。

## 共同規則

- 引擎怎麼選只影響 Phase 1；文字產出之後，不要轉去用 video-processing 的字幕流程。
- 正式轉錄先用 Groq；Groq 不能用，或素材規定只能留在本機，就自動改用本機 WhisperX，再不行 faster-whisper。只有在還沒取得雲端上傳同意時，才需要在第一次使用前確認。
- 只替換佔位文字；時間戳、時間段標題和 frontmatter 都不動。
- 長逐字稿分段處理，可以分好幾輪；每做完一段就跑 `scripts/check_proofread.py <原稿> <校稿>`，回報那一段的四個數字。交付前加 `--final` 再跑一次，看到 `RESULT=PASS` 才算完成。
- 一律用繁體中文（台灣用語）。
- 校稿是需要判斷、但只花少量 token 的工作；最耗時的轉錄已經由先試 Groq 的 auto router 做完，Groq 不能用時才由本機 WhisperX（再來 faster-whisper）接手。

## 比較兩個引擎時看什麼

同一個音檔要比較本機 Whisper 和 Groq 時，依序看：

- **完整**：有沒有漏字、多字，或吃掉語助詞、時間戳行。
- **正確**：有沒有同音錯字、簡繁錯誤、專有名詞寫錯。
- **好讀**：標點、斷句、繁體輸出是不是已經接近可以直接校稿。
- **時間戳**：segments 切得夠不夠細，適不適合之後逐段校稿。
- **隱私與費用**：能不能接受上傳到雲端、API key 的管理與服務費用。

本人 14 秒的參考錄音 `ref_voice.wav` 實測：本機 Whisper 沒有漏字，但輸出簡體，還把「清楚發音」聽成「清除發音」；Groq 直接輸出繁體，「清楚發音」也辨識正確。所以正式路線是先 Groq，本機備援依序是 WhisperX、faster-whisper（2026-12-15 起；WhisperX 在 33 分鐘真人影片的字錯率 5.1%，faster-whisper 7.9%）。
AGENT_LAZYPACK_AUDIO_TO_MD_REFERENCES_USAGE_GUIDE_MD_08E0917ECC

# audio-to-md/scripts/audio_md_gui.bat
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_md_gui.bat")"
python3 - "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_md_gui.bat" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_MD_GUI_BAT_F53D68997F'
import base64
from pathlib import Path
import sys
payload = """QGVjaG8gb2ZmDQpyZW0gYXVkaW8tdG8tbWQgZmlsZS1waWNrZXIgd2luZG93IChXaW5kb3dzKS4g
RG91YmxlLWNsaWNrIHRvIG9wZW4gaXQuDQpyZW0gUHVyZSBBU0NJSSBvbiBwdXJwb3NlOiBhIHpo
LVRXIGNvbnNvbGUgcmVhZHMgLmJhdCBmaWxlcyBhcyBCaWc1LCBhbmQNCnJlbSBtdWx0aWJ5dGUg
dGV4dCB3b3VsZCBkZXN5bmMgdGhlIGxpbmUgcGFyc2luZy4gVGhlIHdpbmRvdyBzaG93cyB0aGUg
Q2hpbmVzZS4NCnNldGxvY2FsIEVuYWJsZUV4dGVuc2lvbnMNCnNldCAiR1VJPSV+ZHAwYXVkaW9f
bWRfZ3VpLnB5Ig0Kc2V0ICJQWVc9JVVTRVJQUk9GSUxFJVwuYXVkaW8tdG8tbWRcdmVudlxTY3Jp
cHRzXHB5dGhvbncuZXhlIg0KDQppZiBub3QgZXhpc3QgIiVHVUklIiBnb3RvIG5vX2d1aQ0KaWYg
bm90IGV4aXN0ICIlUFlXJSIgZ290byB0cnlfbGF1bmNoZXINCnN0YXJ0ICIiICIlUFlXJSIgIiVH
VUklIg0KZXhpdCAvYiAwDQoNCjp0cnlfbGF1bmNoZXINCnJlbSBObyBlbmdpbmUgdmVudiB5ZXQ6
IGFueSBQeXRob24gZnJvbSBweXRob24ub3JnIGhhcyBUaywgc28gdGhlIHdpbmRvdyBjYW4NCnJl
bSBzdGlsbCBvcGVuIGFuZCB0ZWxsIHRoZSB1c2VyIHRvIHJ1biBpbnN0YWxsLmJhdC4NCndoZXJl
IHB5dyA+bnVsIDI+bnVsDQppZiBlcnJvcmxldmVsIDEgZ290byBub19weXRob24NCnN0YXJ0ICIi
IHB5dyAtMyAiJUdVSSUiDQpleGl0IC9iIDANCg0KOm5vX3B5dGhvbg0KZWNobyBUaGUgYXVkaW8t
dG8tbWQgZW5naW5lIGlzIG5vdCBpbnN0YWxsZWQgeWV0Lg0KZWNobyBSdW4gaW5zdGFsbC5iYXQg
aW4gdGhpcyBmb2xkZXIgb25jZSwgdGhlbiBvcGVuIHRoaXMgZmlsZSBhZ2Fpbi4NCnBhdXNlDQpl
eGl0IC9iIDENCg0KOm5vX2d1aQ0KZWNobyBhdWRpb19tZF9ndWkucHkgaXMgbWlzc2luZyBuZXh0
IHRvIHRoaXMgZmlsZTogJX5kcDANCnBhdXNlDQpleGl0IC9iIDENCg=="""
Path(sys.argv[1]).write_bytes(base64.b64decode(payload))
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_MD_GUI_BAT_F53D68997F

# audio-to-md/scripts/audio_md_gui.command
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_md_gui.command")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_md_gui.command" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_MD_GUI_COMMAND_50DE6E36A0'
#!/bin/bash
# audio-to-md file-picker window (macOS). Double-click to open it.
#
# ASCII-only on purpose; the window itself shows the Chinese text. The window
# only needs a Python with Tk (transcription itself runs in the engine venv).
# One that also has tkinterdnd2 (install.sh puts it in the engine venv, or in a
# small gui-venv when the engine's Python has no Tk) lets files be dragged in.
HERE="$(cd "$(dirname "$0")" && pwd)"
GUI="$HERE/audio_md_gui.py"

pick_python() {
    # First pass wants Tk plus tkinterdnd2 (drag and drop); second pass settles for Tk alone.
    local candidates=("$HOME/.codex/audio-to-md/gui-venv/bin/python3" "$HOME/.codex/audio-to-md/venv/bin/python3")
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
    echo "audio_md_gui.py is missing next to this launcher: $HERE"
    read -r -p "Press Enter to close..." _
    exit 1
fi
if ! PY="$(pick_python)"; then
    echo "No Python with Tk was found. Install uv (brew install uv) or Python from python.org, then try again."
    read -r -p "Press Enter to close..." _
    exit 1
fi

# The window runs on its own; this Terminal window can be closed.
"$PY" "$GUI" >/dev/null 2>&1 &
disown
exit 0
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_MD_GUI_COMMAND_50DE6E36A0
chmod +x "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_md_gui.command"

# audio-to-md/scripts/audio_md_gui.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_md_gui.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_md_gui.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_MD_GUI_PY_7811D7A100'
#!/usr/bin/env python3
"""audio-to-md 選檔視窗：選好錄音或影片，按一下就跑第一階段轉錄。

視窗只決定「轉哪些檔、能不能上傳雲端、輸出放哪」，轉錄一律交給同資料夾的
audio_to_md_auto.py（和命令列 `audio-to-md` 同一條路，Groq 優先、失敗改本機 WhisperX／faster-whisper）。
校稿、段落摘要與全篇重點仍然交給 Codex、Claude 或 AntiGravity。

視窗本身只用標準函式庫（tkinter），可以用任何帶 Tk 的 Python 開；
真正轉錄時用本機引擎 venv 裡的 Python，所以引擎的 venv 不必帶 Tk。

不開視窗的用法（給 Agent 與測試）：
  audio_md_gui.py --check                印出直譯器、Tk、本機引擎與雲端同意狀態
  audio_md_gui.py --plan [選項] 檔案…     只印出會執行的指令，不轉錄、不上傳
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
ROUTER = HERE / "audio_to_md_auto.py"
sys.path.insert(0, str(HERE))

try:  # standard-library module shared by both transcription routes
    from audio_to_md_split import MEDIA_AUDIO, MEDIA_VIDEO
except Exception:  # pragma: no cover - an older Python may not parse it; keep the same lists
    MEDIA_AUDIO = frozenset({".mp3", ".m4a", ".wav", ".flac", ".aac", ".ogg", ".opus", ".wma", ".aiff"})
    MEDIA_VIDEO = frozenset({".mp4", ".mov", ".mts", ".m2ts", ".mkv", ".webm", ".avi", ".flv", ".wmv", ".m4v"})
MEDIA = set(MEDIA_AUDIO) | set(MEDIA_VIDEO)

LANGUAGES = (("auto", "自動偵測"), ("zh", "中文"), ("en", "英文"), ("ja", "日文"))
NEXT_STEP = ("第一階段完成。下一步：把 *_逐字稿知識庫.md 交給 Codex、Claude 或 AntiGravity，"
             "請它校稿（逐字保留、不要摘要）並補段落摘要與全篇重點。")


def runtime_python() -> str | None:
    """The engine venv's Python (it has faster-whisper); None when the engine is not installed."""
    for candidate in (Path.home() / ".codex" / "audio-to-md" / "venv" / "bin" / "python3",
                      Path.home() / ".audio-to-md" / "venv" / "Scripts" / "python.exe"):
        if candidate.is_file():
            return str(candidate)
    return None


def cloud_consent() -> bool:
    """Same standing-consent sources the router reads (env var or consent file)."""
    if os.environ.get("AUDIO_TO_MD_ALLOW_CLOUD", "").lower() in {"1", "true", "yes"}:
        return True
    return any(p.is_file() for p in (Path.home() / ".codex" / "audio-to-md" / "cloud-upload-approved",
                                     Path.home() / ".audio-to-md" / "cloud-upload-approved"))


@dataclass
class Options:
    local_only: bool = False
    allow_cloud_once: bool = False
    language: str = "auto"
    out_dir: str = ""        # empty: write beside each recording


@dataclass
class Job:
    source: Path
    argv: list
    result_dir: Path


def media_in(folder: Path) -> list:
    """Recordings directly inside a folder (not its subfolders), sorted by name."""
    return sorted(p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in MEDIA
                  and not p.name.startswith("."))


def plan_jobs(sources: list, opts: Options, python: str | None = None) -> tuple[list, list]:
    """Turn chosen files into router commands; returns (jobs, skipped messages)."""
    python = python or runtime_python() or sys.executable
    jobs: list[Job] = []
    skipped: list[str] = []
    for raw in sources:
        src = Path(raw).expanduser()
        if not src.is_file():
            skipped.append(f"找不到：{src}")
            continue
        if src.suffix.lower() not in MEDIA:
            skipped.append(f"略過 {src.name}：不是支援的音訊或影片格式")
            continue
        result = Path(opts.out_dir) if opts.out_dir else src.parent
        argv = [python, str(ROUTER), str(src), "-o", str(result)]
        if opts.local_only:
            argv.append("--local-only")
        elif opts.allow_cloud_once:
            argv.append("--allow-cloud")
        if opts.language != "auto":
            argv += ["--language", opts.language]
        jobs.append(Job(src, argv, result))
    return jobs, skipped


def run_jobs(jobs: list, emit, stop: threading.Event | None = None) -> list:
    """Run each job in turn, sending output lines to emit(text). Returns (job, exit code, engine) triples."""
    stop = stop or threading.Event()
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1")
    hidden = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    outcome = []
    for number, job in enumerate(jobs, 1):
        if stop.is_set():
            break
        emit(f"\n▶ ({number}/{len(jobs)}) {job.source.name}\n")
        proc = subprocess.Popen(job.argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                encoding="utf-8", errors="replace", env=env, creationflags=hidden)
        run_jobs.current = proc
        engine = ""
        for line in proc.stdout:
            if line.startswith("engine_used="):
                engine = line.strip().split("=", 1)[1]
            emit(line)
            if stop.is_set():
                proc.terminate()
                break
        code = proc.wait()
        outcome.append((job, code, engine))
        label = {"groq": "Groq 雲端", "whisperx": "本機 WhisperX", "faster-whisper": "本機 faster-whisper"}.get(engine, engine or "未知引擎")
        emit(f"   ✅ 完成（{label}）\n" if code == 0 else f"   ❌ 沒有成功（結束代碼 {code}）\n")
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

def launch_window(preset: list | None = None, preset_local_only: bool = False,
                  auto_close_after_run: bool = False) -> int:
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    from tkinter.scrolledtext import ScrolledText

    try:
        from tkinterdnd2 import DND_FILES, TkinterDnD  # optional extra
        root = TkinterDnD.Tk()
    except Exception:
        DND_FILES = None
        root = tk.Tk()
    root.title("audio-to-md｜錄音與影片轉逐字稿")
    root.minsize(640, 560)

    chosen: list[Path] = []
    lines: queue.Queue = queue.Queue()
    stop = threading.Event()
    state = {"results": [], "exit": 0}
    engine_py = runtime_python()
    consent = cloud_consent()

    local_only = tk.BooleanVar(value=preset_local_only)
    allow_once = tk.BooleanVar(value=False)
    language = tk.StringVar(value="auto")
    where = tk.StringVar(value="beside")
    target = tk.StringVar(value="")
    status = tk.StringVar(value="選好要轉的錄音或影片，再按「開始轉錄」。")

    frame = ttk.Frame(root, padding=12)
    frame.pack(fill="both", expand=True)

    box = ttk.LabelFrame(frame, text="1. 要轉的錄音或影片", padding=8)
    box.pack(fill="x")
    zone = None
    if DND_FILES:
        zone = tk.Label(box, text="把錄音、影片或資料夾拖到這裡放開", relief="groove", bd=2, pady=10, fg="#444")
        zone.pack(fill="x", pady=(0, 6))
    listing = tk.Listbox(box, height=5, selectmode="extended")
    listing.pack(fill="x")
    hint = "可以一次選好幾個檔；選資料夾會加入裡面所有的錄音與影片（不含子資料夾）。"
    if not DND_FILES:
        hint += "想用拖的：重新執行技能資料夾裡的安裝程式，會一起裝好拖拉功能。"
    ttk.Label(box, text=hint, foreground="#555", wraplength=600).pack(anchor="w", pady=(4, 0))
    row = ttk.Frame(box)
    row.pack(fill="x", pady=(6, 0))

    def refresh():
        listing.delete(0, "end")
        for item in chosen:
            listing.insert("end", f"{item.name}　—　{item.parent}")

    def add(paths) -> int:
        """Add recordings (a folder adds its top-level recordings); returns how many items were not recordings."""
        ignored = 0
        for p in paths:
            p = Path(p)
            for item in (media_in(p) if p.is_dir() else [p]):
                if item.suffix.lower() not in MEDIA:
                    ignored += 1
                elif item not in chosen:
                    chosen.append(item)
        refresh()
        return ignored

    patterns = " ".join(f"*{ext}" for ext in sorted(MEDIA))

    def pick_files():
        add(filedialog.askopenfilenames(title="選要轉錄的錄音或影片",
                                        filetypes=[("錄音與影片", patterns), ("所有檔案", "*")]))

    def pick_folder():
        name = filedialog.askdirectory(title="選一個放錄音或影片的資料夾")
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
        if str(start_btn["state"]) == "disabled" and engine_py is not None:
            status.set("正在轉錄，等這一批跑完再拖新的檔案進來。")
        else:
            before = len(chosen)
            ignored = add([p for p in root.tk.splitlist(event.data) if Path(p).exists()])
            gained = len(chosen) - before
            note = f"（略過 {ignored} 個不是錄音或影片的檔案）" if ignored else ""
            status.set(f"加入 {gained} 個錄音或影片{note}；選好選項後按「開始轉錄」。" if gained
                       else f"拖進來的不是支援的錄音或影片{note}。")
        return getattr(event, "action", None)

    root.picker_drop = on_drop  # lets tests feed a drop without a real drag

    cloud_box = ttk.LabelFrame(frame, text="2. 能不能上傳雲端", padding=8)
    cloud_box.pack(fill="x", pady=(10, 0))
    once = ttk.Checkbutton(cloud_box, text="這次同意上傳到 Groq 轉錄（比較快）", variable=allow_once)

    def sync_cloud(*_):
        once.configure(state="disabled" if local_only.get() else "normal")

    ttk.Checkbutton(cloud_box, text="這些錄音不能上傳雲端，只用本機轉錄（學生、客戶、個資內容請勾）",
                    variable=local_only, command=sync_cloud).pack(anchor="w")
    if consent:
        ttk.Label(cloud_box, foreground="#555", wraplength=600,
                  text="目前設定：已同意一般錄音先上傳 Groq，失敗才改本機。沒勾上面那格就會上傳。").pack(anchor="w")
    else:
        once.pack(anchor="w")
        ttk.Label(cloud_box, foreground="#555", wraplength=600,
                  text="目前設定：還沒有同意雲端上傳；兩格都不勾的話，一律用本機轉錄。").pack(anchor="w")
    sync_cloud()

    more = ttk.LabelFrame(frame, text="3. 語言與輸出位置", padding=8)
    more.pack(fill="x", pady=(10, 0))
    lang_row = ttk.Frame(more)
    lang_row.pack(fill="x")
    ttk.Label(lang_row, text="語言：").pack(side="left")
    for value, label in LANGUAGES:
        ttk.Radiobutton(lang_row, text=label, value=value, variable=language).pack(side="left", padx=(0, 8))
    ttk.Radiobutton(more, text="逐字稿放在原檔旁邊", value="beside", variable=where).pack(anchor="w")
    pick_row = ttk.Frame(more)
    pick_row.pack(fill="x")
    ttk.Radiobutton(pick_row, text="放到指定資料夾：", value="chosen", variable=where).pack(side="left")
    ttk.Label(pick_row, textvariable=target, foreground="#555").pack(side="left", fill="x", expand=True)

    def pick_target():
        name = filedialog.askdirectory(title="逐字稿要放在哪個資料夾")
        if name:
            target.set(name)
            where.set("chosen")

    ttk.Button(pick_row, text="選擇…", command=pick_target).pack(side="right")

    actions = ttk.Frame(frame)
    actions.pack(fill="x", pady=(10, 0))
    start_btn = ttk.Button(actions, text="開始轉錄")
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

    if engine_py is None:
        start_btn.configure(state="disabled")
        status.set("找不到本機轉錄引擎。請先執行技能資料夾裡的 install.sh（Windows 是 install.bat），再重新開這個視窗。")

    def pump():
        try:
            while True:
                item = lines.get_nowait()
                if isinstance(item, tuple):
                    finish(item[1])
                else:
                    write(item)
        except queue.Empty:
            pass
        root.after(100, pump)

    def start():
        if not chosen:
            messagebox.showinfo("audio-to-md", "還沒有選錄音或影片。")
            return
        if where.get() == "chosen" and not target.get():
            messagebox.showinfo("audio-to-md", "選了「放到指定資料夾」，請先按「選擇…」挑資料夾。")
            return
        opts = Options(local_only=local_only.get(), allow_cloud_once=allow_once.get(), language=language.get(),
                       out_dir=target.get() if where.get() == "chosen" else "")
        jobs, skipped = plan_jobs(list(chosen), opts, engine_py)
        for message in skipped:
            write(f"⚠️ {message}\n")
        if not jobs:
            status.set("沒有可以轉的檔案。")
            return
        stop.clear()
        start_btn.configure(state="disabled")
        stop_btn.configure(state="normal")
        open_btn.configure(state="disabled")
        route = "只用本機" if opts.local_only else ("可上傳 Groq" if (consent or opts.allow_cloud_once) else "本機")
        status.set(f"轉錄中…（共 {len(jobs)} 個檔，{route}；第一次用本機會先下載約 1.5 GB 模型）")
        threading.Thread(target=lambda: lines.put(("done", run_jobs(jobs, lines.put, stop))),
                         daemon=True).start()

    def halt():
        stop.set()
        proc = run_jobs.current
        if proc is not None and proc.poll() is None:
            proc.terminate()
        status.set("已要求停止，等目前這個檔結束…")

    def finish(results):
        state["results"] = results
        ok = sum(1 for _, code, _ in results if code == 0)
        bad = len(results) - ok
        state["exit"] = 1 if bad else 0
        start_btn.configure(state="normal")
        stop_btn.configure(state="disabled")
        if results:
            open_btn.configure(state="normal")
        if stop.is_set():
            status.set(f"已停止：完成 {ok} 個、沒成功 {bad} 個。")
        elif bad:
            status.set(f"完成 {ok} 個、沒成功 {bad} 個；原因在下方紀錄裡。")
        else:
            status.set(NEXT_STEP)
        write(f"\n— 結束：完成 {ok} 個、沒成功 {bad} 個 —\n")
        if auto_close_after_run:
            root.after(300, root.destroy)

    def open_results():
        seen = []
        for job, _, _ in state["results"]:
            if job.result_dir not in seen and job.result_dir.is_dir():
                seen.append(job.result_dir)
        for folder in seen[:3]:
            open_folder(folder)

    start_btn.configure(command=start)
    stop_btn.configure(command=halt)
    open_btn.configure(command=open_results)
    root.after(100, pump)
    if preset:  # --demo: fill the list and press start without clicks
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
    print(f"engine_python={runtime_python() or 'missing (run install.sh / install.bat)'}")
    print(f"router={ROUTER} exists={ROUTER.is_file()}")
    print(f"cloud_consent={'yes' if cloud_consent() else 'no'}")
    return 0


def main(argv: list | None = None) -> int:
    cli = argparse.ArgumentParser(description="不帶參數就直接開 audio-to-md 的選檔視窗。")
    cli.add_argument("paths", nargs="*", help="和 --plan 或 --demo 一起用的檔案或資料夾")
    cli.add_argument("--check", action="store_true", help="印出 Tk、本機引擎與雲端同意狀態後結束")
    cli.add_argument("--plan", action="store_true", help="只印出會執行的指令，不轉錄、不開視窗")
    cli.add_argument("--demo", action="store_true", help="開視窗、填好清單後自動開始，跑完自動關閉")
    cli.add_argument("--local-only", action="store_true", help="只用本機轉錄，不上傳")
    cli.add_argument("--allow-cloud", action="store_true", help="這次同意上傳到 Groq")
    cli.add_argument("--language", choices=[c for c, _ in LANGUAGES], default="auto")
    cli.add_argument("-o", "--out-dir", default="", help="輸出資料夾（預設放在原檔旁）")
    args = cli.parse_args(argv)
    if args.check:
        return check()
    expanded = []
    for raw in args.paths:
        p = Path(raw).expanduser()
        expanded.extend(media_in(p) if p.is_dir() else [p])
    if args.plan:
        opts = Options(args.local_only, args.allow_cloud, args.language, args.out_dir)
        jobs, skipped = plan_jobs(expanded, opts)
        for message in skipped:
            print(f"skip: {message}")
        for job in jobs:
            print(f"run: {shlex.join(job.argv)}")
            print(f"result_dir: {job.result_dir}")
        return 0 if jobs else 2
    return launch_window(expanded if args.demo else None, preset_local_only=args.local_only,
                         auto_close_after_run=args.demo)


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_MD_GUI_PY_7811D7A100

# audio-to-md/scripts/audio_to_md.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_PY_2FE9C8C130'
#!/usr/bin/env python3
"""audio_to_md.py（v1.3.0）：audio-to-md 的本機 Phase 1。

用這台電腦上的 faster-whisper，把錄音或影片裡的聲音（影片會自動取出音軌）轉成帶時間戳的 Markdown 骨架。
骨架預留了校稿、每段摘要與全篇重點的位置，之後交給當前 Codex、Claude 或 AntiGravity 做 Phase 2。

為什麼這樣分工：逐字聽寫耗時但不需要判斷，交給本機模型做（離線、不花 token、不用任何金鑰）；
校對、理解內容、整理重點才需要判斷，留給 Agent，只花少量 token。

faster-whisper 跨平台、只用 CPU 也能跑，內建 PyAV 解碼，不必另外安裝系統的 ffmpeg。
同系列的三支工具：doc-to-md 處理文件文字、vlm-to-md 處理圖片畫面、audio-to-md 處理影音裡的聲音。
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime
from typing import Sequence

from audio_to_md_split import (DEFAULT_PART_MIN, DEFAULT_SPLIT_MIN, LOW_LOGPROB, MEDIA_AUDIO, MEDIA_VIDEO,
                               SEGMENT_MINUTES, announce_done, fmt_ts, is_shaky, log, render_scaffold,
                               safe_stem, utf8_console, write_transcripts)

utf8_console()

try:
    from faster_whisper import WhisperModel
except ImportError:
    WhisperModel = None
HAS_FW = WhisperModel is not None

AUDIO_EXTS = MEDIA_AUDIO
VIDEO_EXTS = MEDIA_VIDEO
# 中文的品質底線就是 turbo。電腦慢就用 --beam-size 1 加速，模型本身不換成 small 或 base。
DEFAULT_MODEL = "large-v3-turbo"
DEFAULT_CHUNK_MIN = SEGMENT_MINUTES
LOWCONF_THRESHOLD = LOW_LOGPROB
# 拆檔門檻（DEFAULT_SPLIT_MIN、DEFAULT_PART_MIN）放在 audio_to_md_split.py，和 Groq 路線共用。
_TOO_SMALL = ("tiny", "base", "small")


def build_scaffold(stem, source, model, language, duration, segments: Sequence[dict], chunk_min,
                   lowconf_threshold=LOW_LOGPROB, part_info=None) -> str:
    """本機路線的骨架：frontmatter 的 model 寫 faster-whisper，逐字行會去掉頭尾空白。"""
    return render_scaffold("local", stem, source, model, language, duration, segments,
                           chunk_min, shaky_below=lowconf_threshold, part=part_info)


def transcribe(media, *, model_name, lang, device, compute, beam):
    """執行 faster-whisper，回傳 (片段清單, info)；真正的轉錄發生在逐一讀取片段的時候。"""
    log(f"🎧 載入 faster-whisper 的 {model_name}（{device}／{compute}）")
    log("   （第一次用會先下載模型，turbo 大約 1.5GB，要等幾分鐘）")
    if any(tag in model_name.lower() for tag in _TOO_SMALL):
        log("⚠ 這是比較小的模型：中文錯字會多到校稿也補不回來。"
            "請改回 large-v3-turbo，這是本工具的品質底線。")
    whisper = WhisperModel(model_name, compute_type=compute, device=device)
    log(f"🗣️  轉錄開始：{os.path.basename(media)}")
    pick = None if lang in ("auto", "", None) else lang
    stream, info = whisper.transcribe(media, beam_size=beam, vad_filter=True, language=pick)
    found = []
    for seg in stream:
        score = getattr(seg, "avg_logprob", None)
        found.append({"text": seg.text, "start": seg.start, "end": seg.end, "avg_logprob": score})
        if len(found) % 25 == 0:
            log(f"   …目前轉到 {fmt_ts(seg.end, info.duration >= 3600)}")
    return found, info


def process(input_path, out_dir, model, language, device, compute_type, beam_size, chunk_min,
            lowconf_threshold=LOWCONF_THRESHOLD, split_min=DEFAULT_SPLIT_MIN, part_min=DEFAULT_PART_MIN) -> int:
    """跑完本機 Phase 1，回傳結束碼：0 成功，1 失敗。"""
    suffix = os.path.splitext(input_path)[1].lower()
    gates = (
        (not os.path.exists(input_path), f"❌ 輸入檔不存在：{input_path}"),
        (suffix not in AUDIO_EXTS | VIDEO_EXTS,
         f"❌ 不支援 {suffix} 這種格式。可用的音訊有 {sorted(AUDIO_EXTS)}，影片有 {sorted(VIDEO_EXTS)}"),
        (not HAS_FW, "❌ 還沒安裝 faster-whisper，請先執行：pip install -r scripts/requirements.txt"),
    )
    for blocked, reason in gates:
        if blocked:
            log(reason)
            return 1

    os.makedirs(out_dir, exist_ok=True)
    media_kind = "影片" if suffix in VIDEO_EXTS else "音訊"
    log(f"🎬 處理 {os.path.basename(input_path)}（{media_kind}；影片會自動取出音軌）")

    pieces, info = transcribe(input_path, device=device, compute=compute_type, beam=beam_size,
                              model_name=model, lang=language)
    if not pieces:
        log("❌ 一句也沒有轉出來（檔案裡可能沒有人聲，或整段都是靜音）。")
        return 1

    slug = safe_stem(input_path)
    lang_code = getattr(info, "language", language) or "auto"
    total = float(getattr(info, "duration", pieces[-1]["end"]))
    shaky = sum(1 for seg in pieces if is_shaky(seg, lowconf_threshold))
    hourly = total >= 3600
    shown_source = os.path.basename(input_path)

    # 長稿在 Phase 1 就拆成小檔：每個小檔都能在一次校稿裡完整輸出，不會碰到輸出上限而被縮成摘要。
    # 拆檔規則在 audio_to_md_split.py，Groq 路線用的是同一份。
    def render(part_segments: list, part_meta: dict | None = None) -> str:
        return build_scaffold(slug, shown_source, model, lang_code, total, part_segments,
                              chunk_min, lowconf_threshold, part_meta)

    outcome = write_transcripts(
        out_dir, f"{slug}_逐字稿知識庫", f"{slug}_長稿校稿說明.txt", pieces, total,
        chunk_min, split_min, part_min, render, lambda sec: fmt_ts(sec, hourly))

    manifest = {
        "source": input_path,
        "kind": media_kind,
        "engine": "faster-whisper",
        "model": model,
        "language": lang_code,
        "duration_sec": round(total, 1),
        "segments": len(pieces),
        "split": outcome["split"],
        "parts": [row[0] for row in outcome["written"]],
        "generated_at": datetime.now().isoformat(),
    }
    manifest_path = os.path.join(out_dir, f"{slug}_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)

    announce_done("✅ 本機 Phase 1 做完了（沒有上傳、沒花 token）", fmt_ts(total, hourly), lang_code,
                  len(pieces), shaky, outcome, out_dir)
    return 0


_CLI_SUMMARY = ("本機 Phase 1（audio-to-md）：用 faster-whisper 把錄音或影片轉成帶時間戳的逐字稿 Markdown 骨架，"
                "不上傳、不花 token、不需要金鑰。")


def main():
    cli = argparse.ArgumentParser(description=_CLI_SUMMARY)
    cli.add_argument("input", help="錄音或影片檔（mp3、m4a、wav、mp4、mov、mts 等；影片會自動取出音軌）")
    cli.add_argument("-o", "--output", help="輸出到哪個資料夾（不填就放在輸入檔旁邊）", default=None)
    cli.add_argument("--auto", help="舊啟動器會帶的旗標，接受但不改變行為", action="store_true")
    cli.add_argument("--model", help=f"faster-whisper 模型；請維持預設 {DEFAULT_MODEL}（中文品質底線），"
                                     "不要換成 small 或 base", default=DEFAULT_MODEL)
    cli.add_argument("--language", help="語言代碼；預設 auto 由模型判斷，中文可以指定 zh", default="auto")
    cli.add_argument("--device", help="cpu（預設，各平台都能用）或 cuda", default="cpu")
    cli.add_argument("--compute-type", help="int8（預設，最省記憶體）、int8_float16 或 float16", default="int8")
    cli.add_argument("--beam-size", help="搜尋寬度，預設 5；想快一點可以設 1", type=int, default=5)
    cli.add_argument("--chunk-min", help=f"每隔幾分鐘開一個時間段（預設 {DEFAULT_CHUNK_MIN}）",
                     default=DEFAULT_CHUNK_MIN, type=int)
    cli.add_argument("--lowconf-threshold",
                     help=f"avg_logprob 比這個值低的片段加 🔸，提醒 Phase 2 先看（預設 {LOWCONF_THRESHOLD}）",
                     default=LOWCONF_THRESHOLD, type=float)
    cli.add_argument("--split-min",
                     help=f"錄音長於幾分鐘就拆成多個小檔，避免長稿被縮成摘要（預設 {DEFAULT_SPLIT_MIN}；0 代表不拆）",
                     default=DEFAULT_SPLIT_MIN, type=int)
    cli.add_argument("--part-min",
                     help=f"拆檔時每個小檔約幾分鐘，會湊成 chunk-min 的倍數（預設 {DEFAULT_PART_MIN}）",
                     default=DEFAULT_PART_MIN, type=int)
    opts = cli.parse_args()

    target = opts.output or os.path.dirname(os.path.abspath(opts.input))
    sys.exit(process(opts.input, target, opts.model, opts.language, opts.device, opts.compute_type,
                     opts.beam_size, opts.chunk_min, opts.lowconf_threshold, opts.split_min, opts.part_min))


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_PY_2FE9C8C130

# audio-to-md/scripts/audio_to_md_auto.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_auto.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_auto.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_AUTO_PY_776D58184B'
#!/usr/bin/env python3
"""Route audio-to-md: Groq first, then local WhisperX, then local faster-whisper (2026-12-15).

--local-only never uploads anything, even when a standing cloud-upload approval file
exists or --allow-cloud is given: it runs WhisperX, then faster-whisper. --speakers on
(two or more speakers) skips Groq and lets WhisperX transcribe and label speakers in one
run; --speakers auto probes first. Every route receives the same long-transcript split
settings (--split-min / --part-min).
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys


SCRIPT_DIR = Path(__file__).resolve().parent
GROQ_SCRIPT = SCRIPT_DIR / "audio_to_md_groq.py"
WHISPERX_SCRIPT = SCRIPT_DIR / "audio_to_md_whisperx.py"
LOCAL_SCRIPT = SCRIPT_DIR / "audio_to_md.py"
# audio_to_md_whisperx.py 的結束代碼 → 改走 faster-whisper 時回報的原因
WHISPERX_EXIT_REASONS = {
    1: "whisperx-no-text",
    2: "whisperx-bad-input",
    3: "whisperx-runtime-missing-run-install_whisperx.sh",
    4: "whisperx-transcribe-failed",
    5: "whisperx-align-failed-no-align-model-for-language",
    6: "whisperx-hf-token-missing",
    7: "whisperx-diarize-failed-check-model-terms-or-network",
}
WHISPERX_SINGLE_SPEAKER = 10

for _console in (sys.stdout, sys.stderr):
    try:
        # 逐行送出：router 自己的 local-only／route／fallback 行必須早於子程序的輸出，
        # 就算 Agent 用管線擷取也一樣；否則應該在第一行的 local-only=yes upload=no 會被擠到最後。
        _console.reconfigure(line_buffering=True, errors="replace", encoding="utf-8")
    except Exception:
        pass


def positive_int(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return value


def non_negative_int(text: str) -> int:
    value = int(text)
    if value < 0:
        raise argparse.ArgumentTypeError("must be 0 or more")
    return value


def cloud_is_approved(args: argparse.Namespace) -> bool:
    if args.local_only:
        return False
    if args.allow_cloud:
        return True
    if os.environ.get("AUDIO_TO_MD_ALLOW_CLOUD", "").lower() in {
        "1",
        "true",
        "yes",
    }:
        return True
    approval_files = (
        Path.home() / ".codex" / "audio-to-md" / "cloud-upload-approved",
        Path.home() / ".audio-to-md" / "cloud-upload-approved",
    )
    return any(path.is_file() for path in approval_files)


def run_command(command: list[str], dry_run: bool, capture_stderr: bool = False) -> tuple[int, str]:
    """Run a Phase 1 script. stdout always streams; stderr is echoed after the run when captured."""
    if dry_run:
        print("dry-run command=" + shlex.join(command))
        return 0, ""
    if not capture_stderr:
        return subprocess.run(command, check=False).returncode, ""
    proc = subprocess.run(
        command,
        check=False,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.stderr:
        sys.stderr.write(proc.stderr)
        sys.stderr.flush()
    return proc.returncode, proc.stderr or ""


def groq_failure_reason(stderr: str, code: int) -> str:
    """Turn the Groq script's last [ERR] line (or last stderr line) into a one-line reason."""
    lines = [line.strip() for line in stderr.splitlines() if line.strip()]
    errors = [line for line in lines if line.startswith("[ERR]")]
    picked = errors[-1] if errors else (lines[-1] if lines else "")
    if not picked:
        return f"groq-exit-{code}"
    if picked.startswith("[ERR]"):
        picked = picked[len("[ERR]"):]
    picked = re.sub(r"\s+", " ", picked).strip()
    if len(picked) > 200:
        picked = picked[:197] + "..."
    return f"groq-exit-{code}: {picked}"


def split_args(args: argparse.Namespace) -> list[str]:
    return [
        "--chunk-min",
        str(args.chunk_min),
        "--split-min",
        str(args.split_min),
        "--part-min",
        str(args.part_min),
        "--lowconf-threshold",
        str(args.lowconf_threshold),
    ]


def groq_command(args: argparse.Namespace) -> list[str]:
    command = [
        sys.executable,
        str(GROQ_SCRIPT),
        str(args.input),
        "--model",
        args.groq_model,
        "--language",
        args.language,
        *split_args(args),
        "--prompt",
        args.prompt,
    ]
    if args.output:
        command.extend(["--output", str(args.output)])
    return command


def whisperx_command(args: argparse.Namespace, speakers: str = "off") -> list[str]:
    command = [
        sys.executable,
        str(WHISPERX_SCRIPT),
        str(args.input),
        "--model",
        args.local_model,
        "--language",
        args.language,
        "--prompt",
        args.prompt,
        "--speakers",
        speakers,
        *split_args(args),
    ]
    if args.min_speakers:
        command.extend(["--min-speakers", str(args.min_speakers)])
    if args.max_speakers:
        command.extend(["--max-speakers", str(args.max_speakers)])
    if args.output:
        command.extend(["--output", str(args.output)])
    return command


def whisperx_reason(code: int) -> str:
    return WHISPERX_EXIT_REASONS.get(code, f"whisperx-exit-{code}")


def local_command(args: argparse.Namespace) -> list[str]:
    local_python = shutil.which("audio-to-md-python") or sys.executable
    command = [
        local_python,
        str(LOCAL_SCRIPT),
        str(args.input),
        "--model",
        args.local_model,
        "--language",
        args.language,
        "--device",
        args.device,
        "--compute-type",
        args.compute_type,
        "--beam-size",
        str(args.beam_size),
        *split_args(args),
    ]
    if args.output:
        command.extend(["--output", str(args.output)])
    return command


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Phase 1 router for audio-to-md: try Groq whisper-large-v3-turbo, then local WhisperX, "
            "then local faster-whisper large-v3-turbo. With --local-only nothing is ever uploaded."
        )
    )
    parser.add_argument("input", type=Path, help="Audio or video input")
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument(
        "--engine",
        choices=("auto", "groq", "whisperx", "faster-whisper"),
        default="auto",
        help="auto = Groq, then WhisperX, then faster-whisper; whisperx / faster-whisper = that local engine only.",
    )
    parser.add_argument(
        "--local-only",
        action="store_true",
        help=(
            "Material must not be uploaded: run local WhisperX, then faster-whisper, ignoring "
            "--allow-cloud, AUDIO_TO_MD_ALLOW_CLOUD and the standing approval file."
        ),
    )
    parser.add_argument(
        "--speakers",
        choices=("off", "on", "auto"),
        default="off",
        help=(
            "on = two or more speakers: skip Groq, WhisperX transcribes and labels speakers (needs the "
            "Hugging Face token); auto = probe first and do that only when two or more main speakers are heard."
        ),
    )
    parser.add_argument("--min-speakers", type=positive_int, help="Speaker diarization: at least this many.")
    parser.add_argument("--max-speakers", type=positive_int, help="Speaker diarization: at most this many.")
    parser.add_argument(
        "--allow-cloud",
        action="store_true",
        help="Confirm that this input may be uploaded to Groq.",
    )
    parser.add_argument("--language", default="auto")
    parser.add_argument("--groq-model", default="whisper-large-v3-turbo")
    parser.add_argument("--local-model", "--model", dest="local_model", default="large-v3-turbo",
                        help="Local faster-whisper model; --model is the older name and only affects the local route.")
    parser.add_argument("--chunk-min", type=positive_int, default=6)
    parser.add_argument(
        "--prompt",
        default=(
            "以下可能包含繁體中文、英文或混合語言。繁體中文請保留繁體。"
            "專有名詞：Codex、ChatGPT、OpenAI、NotebookLM、Gemini、"
            "Groq、Whisper、GitHub、Obsidian、Firebase、Netlify、"
            "Python、JavaScript。"
        ),
    )
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--compute-type", default="int8")
    parser.add_argument("--beam-size", type=positive_int, default=5)
    parser.add_argument("--lowconf-threshold", default=-0.8, type=float)
    parser.add_argument("--split-min", type=non_negative_int, default=35)
    parser.add_argument("--part-min", type=positive_int, default=18)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--auto", action="store_true",
                        help="Accepted for older launchers; routing is automatic either way.")
    return parser


def run_whisperx(args: argparse.Namespace, speakers: str = "off") -> int:
    label = f" speakers={speakers}" if speakers != "off" else ""
    print(f"route=whisperx model={args.local_model}{label}")
    if not WHISPERX_SCRIPT.is_file() and not args.dry_run:
        # 舊的 zip／Windows 安裝只複製了其他腳本：當成 WhisperX 沒裝，不要誤報成輸入檔有問題
        print(f"[WARN] 找不到 {WHISPERX_SCRIPT.name}（重跑 install.sh／install.bat 會補上）", file=sys.stderr)
        return 3
    result, _ = run_command(whisperx_command(args, speakers), args.dry_run)
    return result


def done(args: argparse.Namespace, engine: str) -> int:
    print(f"engine_planned={engine}" if args.dry_run else f"engine_used={engine}")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.local_only:
        if args.engine == "groq":
            print("--local-only cannot be combined with --engine groq.", file=sys.stderr)
            return 2
        ignored = " (ignored --allow-cloud)" if args.allow_cloud else ""
        print(f"local-only=yes upload=no{ignored}")
    if args.speakers != "off" and args.engine not in {"auto", "whisperx"}:
        print(f"--speakers {args.speakers} needs WhisperX: use --engine auto or whisperx.", file=sys.stderr)
        return 2

    if not args.input.is_file():
        if not args.dry_run:
            print(f"Input file does not exist: {args.input}", file=sys.stderr)
            return 2
        print(f"warning=input-missing path={args.input}")

    speakers = args.speakers
    if speakers == "auto" and not args.dry_run:
        result = run_whisperx(args, "auto")
        if result == 0:
            return done(args, "whisperx")
        if result != WHISPERX_SINGLE_SPEAKER:
            print(f"speakers_probe=skipped reason={whisperx_reason(result)}")
        speakers = "off"
    if speakers in {"on", "auto"}:
        # --speakers on, or a dry run of auto: WhisperX does transcription and speakers together, no fallback
        result = run_whisperx(args, speakers)
        if result == 0:
            return done(args, "whisperx")
        print(f"[ERR] --speakers {speakers} needs WhisperX and it failed: reason={whisperx_reason(result)}; "
              "for text without speakers use --speakers off", file=sys.stderr)
        return result

    if args.engine == "faster-whisper":
        print(f"route=faster-whisper model={args.local_model}")
        result, _ = run_command(local_command(args), args.dry_run)
        return done(args, "faster-whisper") if result == 0 else result

    if args.engine == "whisperx":
        result = run_whisperx(args)
        return done(args, "whisperx") if result == 0 else result

    if args.engine in {"auto", "groq"} and (args.local_only or not cloud_is_approved(args)):
        if args.engine == "groq":
            print(
                "Cloud upload approval is required. Use --allow-cloud or "
                "AUDIO_TO_MD_ALLOW_CLOUD=1.",
                file=sys.stderr,
            )
            return 2
        reason = "local-only" if args.local_only else "cloud-upload-not-approved"
        print(f"skip=groq reason={reason}")
    else:
        print(f"route=groq model={args.groq_model}")
        groq_result, groq_stderr = run_command(groq_command(args), args.dry_run, capture_stderr=True)
        if groq_result == 0:
            return done(args, "groq")
        if args.engine == "groq":
            return groq_result
        print(f"fallback=whisperx reason={groq_failure_reason(groq_stderr, groq_result)}")

    result = run_whisperx(args)
    if result == 0:
        return done(args, "whisperx")
    print(f"fallback=faster-whisper reason={whisperx_reason(result)}")
    print(f"route=faster-whisper model={args.local_model}")
    local_result, _ = run_command(local_command(args), args.dry_run)
    return done(args, "faster-whisper") if local_result == 0 else local_result


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_AUTO_PY_776D58184B
chmod +x "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_auto.py"

# audio-to-md/scripts/audio_to_md_groq.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_groq.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_groq.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_GROQ_PY_F42408E099'
#!/usr/bin/env python3
"""
audio_to_md_groq.py -- the Groq cloud route of audio-to-md Phase 1.

Sends one audio or video file to Groq's OpenAI-compatible transcription endpoint and turns the reply
into the very same Markdown scaffold the local faster-whisper route writes: identical long-recording
split (audio_to_md_split.py), identical 🔸 marks for low-confidence segments. Run it only when the user
has agreed to cloud transcription, and never for material that must stay on this machine.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

from audio_to_md_split import (DEFAULT_PART_MIN, DEFAULT_SPLIT_MIN, LOW_LOGPROB, MEDIA_AUDIO, MEDIA_VIDEO,
                               SEGMENT_MINUTES, announce_done, fmt_ts, is_shaky, log, render_scaffold,
                               safe_stem, utf8_console, write_transcripts)

GROQ_URL = "https://api.groq.com/openai/v1/audio/transcriptions"
DEFAULT_MODEL = "whisper-large-v3-turbo"
DEFAULT_CHUNK_MIN = SEGMENT_MINUTES
SIZE_LIMIT_MB = 24.0
LOWCONF_THRESHOLD = LOW_LOGPROB   # 與本機路線共用門檻：avg_logprob 低於它就標 🔸

AUDIO_EXTS = MEDIA_AUDIO
VIDEO_EXTS = MEDIA_VIDEO
# Groq 轉錄端點只收這幾種（官方文件：flac mp3 mp4 mpeg mpga m4a ogg wav webm）。其餘格式
# （mov、mkv、mts、aiff、wma、aac、opus…）直接送只會被退回、白白上傳一次，所以先用 ffmpeg 轉成 mp3。
GROQ_NATIVE_EXTS = {".flac", ".mp3", ".mp4", ".mpeg", ".mpga", ".m4a", ".ogg", ".wav", ".webm"}

utf8_console()


def load_api_key() -> str:
    env_key = os.environ.get("GROQ_API_KEY")
    if env_key is not None and env_key != "":
        if env_key.strip():
            return env_key.strip()
        sys.exit("[ERR] GROQ_API_KEY 只有空白：不上傳，改走本機。")
    key_file = Path.home() / ".codex" / "secrets" / "groq_api_key"
    if key_file.exists():
        key = key_file.read_text(encoding="utf-8").strip()
        if key:
            return key
        sys.exit("[ERR] ~/.codex/secrets/groq_api_key 是空的：不上傳，改走本機。")
    sys.exit(
        "[ERR] 找不到 Groq 憑證：請設定 Groq 轉錄憑證，或存到 "
        "~/.codex/secrets/groq_api_key 並設為 600 權限。"
    )


def needs_transcode(path: Path, size_mb: float) -> bool:
    return size_mb > SIZE_LIMIT_MB or path.suffix.lower() not in GROQ_NATIVE_EXTS


def compress_audio(src: Path, tmp: Path) -> Path:
    """壓成 16kHz mono 32kbps mp3 寫到 tmp（呼叫端負責刪）。"""
    if not shutil.which("ffmpeg"):
        sys.exit("[ERR] 檔案超過 Groq 上傳大小或格式 Groq 不收，需要 ffmpeg 轉檔，但找不到 ffmpeg。")
    cmd = [
        "ffmpeg", "-i", str(src),
        "-vn", "-ac", "1", "-ar", "16000", "-b:a", "32k",
        "-y", str(tmp),
    ]
    log("[INFO] 先轉成 16kHz mono 32kbps mp3（檔案較大或格式 Groq 不收）...")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"[ERR] ffmpeg 壓縮失敗：\n{result.stderr[-800:]}")
    size_mb = tmp.stat().st_size / 1024 / 1024
    log(f"[INFO] 壓縮完成：{size_mb:.1f} MB")
    return tmp


def build_multipart(audio_path: Path, model: str, language: str, prompt: str) -> tuple[bytes, str]:
    boundary = "----AudioToMdGroqBoundary7MA4YWxkTrZu0gW"
    crlf = b"\r\n"
    parts: list[bytes] = []

    def add_field(name: str, value: str) -> None:
        parts.append(f"--{boundary}".encode())
        parts.append(f'Content-Disposition: form-data; name="{name}"'.encode())
        parts.append(b"")
        parts.append(value.encode("utf-8"))

    add_field("model", model)
    add_field("response_format", "verbose_json")
    add_field("timestamp_granularities[]", "segment")
    add_field("timestamp_granularities[]", "word")
    if language and language != "auto":
        add_field("language", language)
    if prompt:
        add_field("prompt", prompt)

    safe_name = "audio" + audio_path.suffix.lower()
    parts.append(f"--{boundary}".encode())
    parts.append(
        (
            f'Content-Disposition: form-data; name="file"; '
            f'filename="{safe_name}"'
        ).encode("utf-8")
    )
    parts.append(b"Content-Type: application/octet-stream")
    parts.append(b"")
    parts.append(audio_path.read_bytes())
    parts.append(f"--{boundary}--".encode())
    parts.append(b"")

    return crlf.join(parts), f"multipart/form-data; boundary={boundary}"


def transcribe_groq(input_path: Path, model: str, language: str, prompt: str) -> dict:
    """上傳並回傳 Groq JSON。轉檔產生的暫存 mp3 不論成功、失敗或中途結束都會刪掉。"""
    api_key = load_api_key()
    size_mb = input_path.stat().st_size / 1024 / 1024
    log(f"[INFO] Groq STT：{input_path.name}，{size_mb:.1f} MB，模型 {model}")
    if not needs_transcode(input_path, size_mb):
        return _post(input_path, api_key, model, language, prompt)
    fd, name = tempfile.mkstemp(prefix="audio-to-md-groq-", suffix=".mp3")
    os.close(fd)
    tmp_path = Path(name)
    try:
        compress_audio(input_path, tmp_path)
        if tmp_path.stat().st_size / 1024 / 1024 > SIZE_LIMIT_MB:
            sys.exit("[ERR] 壓縮後仍超過上傳上限，請先手動切段。")
        return _post(tmp_path, api_key, model, language, prompt)
    finally:
        try:
            tmp_path.unlink()
        except OSError:
            pass


def _post(upload_path: Path, api_key: str, model: str, language: str, prompt: str) -> dict:
    body, content_type = build_multipart(upload_path, model, language, prompt)
    req = urllib.request.Request(
        GROQ_URL,
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": content_type,
            "User-Agent": "audio-to-md-groq/1.0",
            "Accept": "application/json",
        },
        method="POST",
    )
    log("[INFO] 上傳到 Groq 轉錄中...")
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        sys.exit(f"[ERR] Groq API 錯誤 {e.code}：{err_body}")
    except urllib.error.URLError as e:
        sys.exit(f"[ERR] 網路錯誤：{e}")


def normalize_segments(data: dict) -> list[dict]:
    segments = data.get("segments") or []
    if segments:
        normalized = []
        for s in segments:
            text = str(s.get("text", "")).strip()
            if not text:
                continue
            logprob = s.get("avg_logprob")
            normalized.append({
                "start": float(s.get("start", 0)),
                "end": float(s.get("end", 0)),
                "text": text,
                "avg_logprob": float(logprob) if isinstance(logprob, (int, float)) else None,
            })
        return normalized
    text = str(data.get("text", "")).strip()
    duration = float(data.get("duration") or 0)
    return [{"start": 0.0, "end": duration, "text": text, "avg_logprob": None}] if text else []


is_low_confidence = is_shaky   # 舊名稱，保留給外部呼叫


def build_scaffold(stem, source, model, language, duration, segments: list[dict], chunk_min,
                   lowconf_threshold=LOW_LOGPROB, part_info=None) -> str:
    """Groq 路線的骨架：frontmatter 的 model 寫 groq，逐字行照 Groq 回傳的文字原樣放。"""
    return render_scaffold("groq", stem, source, model, language, duration, segments,
                           chunk_min, shaky_below=lowconf_threshold, part=part_info)


def process(args: argparse.Namespace) -> int:
    media = Path(args.input).expanduser()
    if not media.exists():
        sys.exit(f"[ERR] 找不到輸入檔：{media}")
    suffix = media.suffix.lower()
    if suffix not in AUDIO_EXTS | VIDEO_EXTS:
        sys.exit(f"[ERR] 不支援的格式：{suffix}")
    target = Path(args.output).expanduser() if args.output else media.parent
    target.mkdir(parents=True, exist_ok=True)

    reply = transcribe_groq(media, args.model, args.language, args.prompt)
    slug = safe_stem(str(media))
    pieces = normalize_segments(reply)
    if not pieces:
        sys.exit("[ERR] Groq 沒有回傳可用轉錄內容。")
    total = float(reply.get("duration") or max(seg["end"] for seg in pieces))
    lang_code = reply.get("language", "auto") if args.language == "auto" else args.language
    hourly = total >= 3600
    shaky = sum(1 for seg in pieces if is_shaky(seg, args.lowconf_threshold))

    def render(part_segments: list, part_meta: dict | None) -> str:
        return build_scaffold(slug, media.name, args.model, lang_code, total, part_segments,
                              args.chunk_min, args.lowconf_threshold, part_meta)

    outcome = write_transcripts(
        str(target), f"{slug}_groq_逐字稿知識庫", f"{slug}_groq_長稿校稿說明.txt",
        pieces, total, args.chunk_min, args.split_min, args.part_min,
        render, lambda sec: fmt_ts(sec, hourly))
    part_names = [row[0] for row in outcome["written"]]

    raw_json = target / f"{slug}_groq.json"
    raw_json.write_text(json.dumps(reply, ensure_ascii=False, indent=2), encoding="utf-8")
    produced = part_names + ([outcome["guide"]] if outcome["guide"] else []) + [raw_json.name]
    manifest = {
        "source": str(media),
        "kind": "影片" if suffix in VIDEO_EXTS else "音訊",
        "engine": "groq",
        "model": args.model,
        "language": lang_code,
        "duration_sec": round(total, 1),
        "segments": len(pieces),
        "lowconf_segments": shaky,
        "words": len(reply.get("words") or []),
        "split": outcome["split"],
        "parts": part_names,
        "generated_at": datetime.now().isoformat(),
        "outputs": produced,
    }
    (target / f"{slug}_groq_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    announce_done("✅ Groq 雲端轉錄的 Phase 1 做完了", fmt_ts(total, hourly), lang_code,
                  len(pieces), shaky, outcome, target, extras=(f"   • Groq 原始 JSON：{raw_json}",))
    return 0


def build_parser() -> argparse.ArgumentParser:
    cli = argparse.ArgumentParser(
        description="Groq 雲端路線（audio-to-md Phase 1）：把錄音或影片上傳到 Groq 轉成 Markdown 逐字稿骨架。")
    cli.add_argument("input", help="要轉的錄音或影片檔")
    cli.add_argument("-o", "--output", help="輸出到哪個資料夾（不填就放在輸入檔旁邊）", default=None)
    cli.add_argument("--model", help=f"Groq 的語音轉文字模型（預設 {DEFAULT_MODEL}）", default=DEFAULT_MODEL)
    cli.add_argument("--language", help="語言代碼；中文建議 zh，也可以填 auto", default="zh")
    cli.add_argument("--chunk-min", help="每隔幾分鐘開一個時間段", default=DEFAULT_CHUNK_MIN, type=int)
    cli.add_argument("--split-min",
                     help=f"錄音長於幾分鐘就拆成多個小檔（預設 {DEFAULT_SPLIT_MIN}；0 代表不拆）",
                     default=DEFAULT_SPLIT_MIN, type=int)
    cli.add_argument("--part-min",
                     help=f"拆檔時每個小檔約幾分鐘，會湊成 chunk-min 的倍數（預設 {DEFAULT_PART_MIN}）",
                     default=DEFAULT_PART_MIN, type=int)
    cli.add_argument("--lowconf-threshold",
                     help=f"avg_logprob 比這個值低的片段加 🔸（預設 {LOWCONF_THRESHOLD}）",
                     default=LOWCONF_THRESHOLD, type=float)
    cli.add_argument(
        "--prompt",
        help="給 Groq Whisper 參考的詞彙提示。",
        default=(
            "以下為繁體中文口語內容。專有名詞：Codex、ChatGPT、OpenAI、"
            "NotebookLM、Gemini、Groq、Whisper、GitHub、Obsidian、"
            "Firebase、Netlify、Python、JavaScript。"
        ),
    )
    return cli


def main() -> None:
    sys.exit(process(build_parser().parse_args()))


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_GROQ_PY_F42408E099

# audio-to-md/scripts/audio_to_md_split.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_split.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_split.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_SPLIT_PY_8E40B69ABA'
#!/usr/bin/env python3
"""audio-to-md 的共用模組：兩條 Phase 1 路線（本機 faster-whisper、Groq 雲端）都從這裡取同一套規則。

內容分四塊：
  1. 小工具：主控台改用 UTF-8、印訊息、檔名清理、時間戳格式、支援的副檔名。
  2. 長稿分檔：錄音超過 split_min 分鐘就照 part_min 拆成幾個小檔（part_min 會湊成 chunk_min 的整數倍），
     另外寫一份給人看的「長稿校稿說明」；split_min 設 0 代表永遠不拆。
  3. 骨架開頭的校稿規則（proofread_header）：兩條路線共用，只有「Phase 1 的文字從哪裡來」那幾句看引擎而定。
  4. 骨架本體（render_scaffold）：frontmatter、時間段標題、逐字行與文末重點欄的格式。

只依賴標準函式庫。audio_to_md.py、audio_to_md_groq.py 與 audio_to_md_whisperx.py 都會 import 這個檔，安裝時要放在同一個資料夾。
規則集中在這裡，就不會發生一條路線改了、另一條忘了跟上。
"""
from __future__ import annotations

import os
import re
import sys
from collections import defaultdict
from datetime import datetime
from itertools import groupby
from typing import Callable

# ── 1. 小工具 ──────────────────────────────────────────────────────────────

MEDIA_AUDIO = frozenset({".mp3", ".m4a", ".wav", ".flac", ".aac", ".ogg", ".opus", ".wma", ".aiff"})
MEDIA_VIDEO = frozenset({".mp4", ".mov", ".mts", ".m2ts", ".mkv", ".webm", ".avi", ".flv", ".wmv", ".m4v"})
SEGMENT_MINUTES = 6        # 逐字稿每隔幾分鐘開一個時間段（每段配一格段落摘要）
LOW_LOGPROB = -0.8         # 片段的 avg_logprob 比這個低就加 🔸，請 Phase 2 先看

_NOT_FILENAME_SAFE = re.compile(r"[^\w一-鿿\-]+")


def utf8_console() -> None:
    """Windows 主控台預設 cp1252，印中文會丟 UnicodeEncodeError；輸出被導到檔案時也一樣，所以一律改成 UTF-8。"""
    for handle in (sys.stdout, sys.stderr):
        try:
            handle.reconfigure(errors="replace", encoding="utf-8")
        except Exception:
            pass


def log(message: str) -> None:
    print(message, flush=True)


def safe_stem(path: str) -> str:
    """取輸入檔的主檔名當輸出檔名的開頭；中英數字、底線與連字號以外的字元都換成底線。"""
    name, _suffix = os.path.splitext(os.path.basename(path))
    slug = _NOT_FILENAME_SAFE.sub("_", name).strip("_")
    return slug if slug else "audio"


def fmt_ts(sec: float, with_hour: bool) -> str:
    """秒數轉成 mm:ss；with_hour 為真時是 hh:mm:ss。"""
    hours, rest = divmod(int(sec), 3600)
    minutes, seconds = divmod(rest, 60)
    if with_hour:
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    return f"{minutes:02d}:{seconds:02d}"


# ── 2. 長稿分檔 ────────────────────────────────────────────────────────────

DEFAULT_SPLIT_MIN = 35   # 錄音長於這麼多分鐘才拆檔；0 表示不拆
DEFAULT_PART_MIN = 18    # 拆檔時每個小檔的目標長度（分鐘），實際會湊成時間段長度的倍數


def plan_parts(segments: list, duration: float, chunk_min: int,
               split_min: int, part_min: int) -> tuple[bool, int, list[list]]:
    """決定要不要拆，回傳 (拆不拆, 每檔幾分鐘, 每個小檔各自的 segments)；不拆時清單裡只有一份完整的 segments。"""
    step = max(1, int(chunk_min))
    blocks = 1 if part_min <= 0 else max(1, round(part_min / step))
    minutes_per_part = blocks * step
    if split_min <= 0 or duration <= split_min * 60:
        return False, minutes_per_part, [list(segments)]
    width = minutes_per_part * 60
    groups: dict[int, list] = defaultdict(list)
    for seg in segments:
        groups[int(seg["start"] // width)].append(seg)
    return True, minutes_per_part, [groups[slot] for slot in sorted(groups)]


def build_guide(duration: float, written: list) -> str:
    """拆檔後附上的純文字說明：一次只校一個檔、每檔校完先自檢、最後照順序接起來。"""
    lines = [
        "【長稿分檔：怎麼校這幾個檔】",
        "",
        f"這段錄音約 {int(round(duration / 60))} 分鐘，篇幅較長，Phase 1 已經把它拆成 {len(written)} 個小檔。",
        "拆開是為了不讓 AI 因為稿子太長，就自己縮寫成摘要、弄丟時間戳或改掉原話。",
        "",
        "照順序排好的檔案：",
    ]
    lines.extend(f"  {fname}　（{first}–{last}）" for fname, _count, first, last in written)
    lines.extend([
        "",
        "步驟（一次只交一個檔，不要把幾個 part 一起貼）：",
        "  1. 先把 part1 交給當前 Agent，對它說：",
        "     「請校對這份逐字稿：一字不漏、不要改寫成摘要、每個時間戳都留著。<part1 路徑>」",
        "  2. 校好的版本存成 part1 的 _校稿.md，接著跑完工自檢：",
        "     python3 <audio-to-md>/scripts/check_proofread.py <part1 原稿> <part1 _校稿.md> --final",
        "     看到 RESULT=PASS，這個 part 才算完成。",
        "  3. 換 part2，照第 1、2 步再做一次，直到每個 part 都校完。",
        "  4. 把各 part 的校稿版照 part 編號順序頭尾相連，就是整份逐字稿。",
        "     （各 part 的時間戳本來就是連續的，直接接上即可。）",
        "",
        "為什麼要拆：",
        "  整份長稿塞進一次回覆會超過輸出長度上限，AI 可能悄悄改交摘要，",
        "  時間戳跟著不見、內容也被壓短。拆成小檔後，每一檔都能在一次回覆裡完整校完，",
        "  逐字稿就不會縮水；這是靠檔案結構解決，不是靠提示詞拜託 AI。",
    ])
    return "\n".join(lines) + "\n"


def write_transcripts(
    out_dir: str,
    md_base: str,
    guide_name: str,
    segments: list,
    duration: float,
    chunk_min: int,
    split_min: int,
    part_min: int,
    render: Callable[[list, dict | None], str],
    fmt: Callable[[float], str],
) -> dict:
    """把骨架寫進 out_dir：短稿一個檔；長稿拆成多個 part 檔，再加一份說明。回傳寫了哪些檔。

    md_base：不含副檔名的檔名主體，例如 `<stem>_逐字稿知識庫` 或 `<stem>_groq_逐字稿知識庫`。
    render(這個檔的 segments, part_info 或 None)：產生這個檔的 Markdown。
    fmt(秒數)：產生時間戳字串。
    """
    os.makedirs(out_dir, exist_ok=True)
    do_split, part_minutes, parts = plan_parts(segments, duration, chunk_min, split_min, part_min)
    written: list[tuple] = []

    def save(text: str, filename: str) -> None:
        with open(os.path.join(out_dir, filename), "w", encoding="utf-8") as fh:
            fh.write(text)

    if not do_split:
        filename = f"{md_base}.md"
        save(render(list(segments), None), filename)
        written.append((filename, len(segments), fmt(0), fmt(duration)))
    else:
        count = len(parts)
        for number, chunk in enumerate(parts, 1):
            first, last = fmt(chunk[0]["start"]), fmt(chunk[-1]["end"])
            filename = f"{md_base}_part{number}of{count}.md"
            meta = {"idx": number, "total": count, "start": first, "end": last, "guide": guide_name}
            save(render(chunk, meta), filename)
            written.append((filename, len(chunk), first, last))
        save(build_guide(duration, written), guide_name)

    return {
        "split": do_split,
        "part_minutes": part_minutes,
        "written": written,
        "guide": guide_name if do_split else None,
    }


def announce_done(headline: str, length_text: str, lang: str, count: int, shaky: int,
                  outcome: dict, out_dir, extras: tuple = ()) -> None:
    """Phase 1 結束時的報告：寫了哪些檔、下一步怎麼做；最後一行固定是 [DONE] 行，給啟動器與 Agent 辨識。"""
    files = outcome["written"]
    log("")
    log(headline)
    log(f"   • 長度 {length_text}｜語言 {lang}｜片段 {count} 個｜🔸 低信心 {shaky} 個")
    if outcome["split"]:
        log(f"   • 稿子較長，已拆成 {len(files)} 個小檔（每檔約 {outcome['part_minutes']} 分鐘），免得被 AI 縮成摘要：")
        for fname, n_seg, first, last in files:
            log(f"     - {fname}（{first}–{last}，{n_seg} 段）")
        log(f"   • 怎麼校這些檔：{outcome['guide']}")
    else:
        log(f"   • 逐字稿骨架：{os.path.join(str(out_dir), files[0][0])}")
    for line in extras:
        log(line)
    log("")
    if outcome["split"]:
        log("👉 下一步是 Phase 2：part 檔一次交一個給當前 Agent 校稿，校完再換下一個，最後照順序接回整份。")
        log("   每個檔都這樣說：「請校對這份逐字稿：一字不漏、不要改寫成摘要、每個時間戳都留著。<part 路徑>」")
    else:
        log("👉 下一步是 Phase 2（只花少量 token）：在當前 Codex、Claude 或 AntiGravity 裡說")
        log(f"   「請校對並完成這份逐字稿知識庫：一字不漏、不要改寫成摘要、時間戳都留著。"
            f"{os.path.join(str(out_dir), files[0][0])}」")
    log(f"[DONE] Phase 1 done. output dir: {out_dir}")


# ── 3. 兩條路線共用的骨架開頭 ─────────────────────────────────────────────
# 骨架裡的佔位字「（當前 Agent 將填入」與留痕格式「（查證：原「…」→「…」）」是
# check_proofread.py 判斷的依據，改字前先改那支檢查器。

_RULES = (
    "> [!danger] 先讀這一段：逐字稿只校不縮\n"
    "> 稿子可能很長，Phase 2 的工作是**校對**，不是寫摘要。\n"
    "> 1. **每一行時間戳都留著**：`**[時間戳]**` 開頭的行一行都不能少，行內的話不刪、不併到別行、"
    "不改寫成書面語。能改的只有五件事：簡體轉繁體、確定是錯的字、標點、斷句、多人對話時在句首標講者。\n"
    "> 2. **摘要是加上去的，不是換上去的**：重點只寫在每段的「段落摘要」欄，原本的逐字一句都不拿掉。\n"
    "> 3. **一段一段改**：每次只動一個 `## ⏱ 時間段`，用 Edit 逐段處理；不要整份重寫——"
    "長稿一次輸出會碰到長度上限，模型就會悄悄改成摘要、時間戳也跟著掉。\n"
    "> 4. **一次回覆只交一段**：同一次回覆不塞兩段以上。斷句只加標點和換行，不增、不減、不換任何字，"
    "語助詞、重複、口頭禪都照留。\n"
    "> 5. **收尾自檢兩個數字**：校稿後 `**[` 開頭的行數不能少於原稿，也不能少於開頭 YAML 的 `segments`；"
    "中文字數至少是原稿的 0.95 倍，任何一段少了一成以上就是被縮寫了，那段重做。"
    "跑 `scripts/check_proofread.py <原稿> <校稿> --final`，看到 RESULT=PASS 才算完成。\n"
    "> 6. **另存新檔**：校好的版本存成 `_校稿.md`，原始骨架留著給自檢比對。\n\n"
)

_SOURCE = {
    "local": (
        "> [!info] Phase 1 已在本機做完，接下來交給當前 Agent\n"
        "> 本機 faster-whisper 已把聲音轉成文字（沒有上傳、不花 token）。"
        "接著在 Codex、Claude 或 AntiGravity 裡做 Phase 2：\n"
    ),
    "whisperx": (
        "> [!info] Phase 1 已在本機用 WhisperX 做完，接下來交給當前 Agent\n"
        "> 本機 WhisperX 已把聲音轉成文字（沒有上傳、不花 token）；有分辨說話者時，逐字行開頭的"
        "「**說話者 A**：」是模型依聲音分的代號，校稿時依內容換成真名或保留代號，不要刪掉。"
        "接著在 Codex、Claude 或 AntiGravity 裡做 Phase 2：\n"
    ),
    "groq": (
        "> [!warning] 這份是雲端轉錄的\n"
        "> 音訊或影片已上傳到 Groq 轉成文字。只在使用者同意雲端轉錄時走這條路；"
        "不能上傳的素材請改用本機轉錄（`--local-only`）。\n\n"
        "> [!info] Phase 1 已由 Groq 做完，接下來交給當前 Agent\n"
        "> 之後的步驟和本機轉錄出來的骨架完全一樣，在 Codex、Claude 或 AntiGravity 裡做 Phase 2：\n"
    ),
}

_TODO = (
    "> 1) 校對：簡轉繁（台灣用語）、改錯字、補標點、斷句，意思不能變。\n"
    "> 2) 填好每段的「段落摘要」。3) 最後寫「全篇重點／待辦／金句」。\n\n"
)

_TWO_LAYERS = (
    "> [!tip] 兩層校對：先順語句，再查專有名詞\n"
    "> **第一層（語句）**：簡繁、錯字、標點、斷句、講者。不替講者補話、不改寫他沒說的內容；"
    "聽不清楚就標「（聽不清）」。\n"
    "> **第二層（專有名詞）**：轉錄最常出錯的是把少見的名字自信地寫成發音相近的常見詞。"
    "挑候選時看這個詞在句子裡扮演什麼角色，不是看信心分數："
    "當主詞而且後面接的是要人去做的動作、後面跟著「教授／公司／遊戲／書」這類身分或類別、"
    "前面有「叫做」「就是」帶出來、你自己也不確定真的存在的人名地名品牌書名機構，以及標了 🔸 的片段。\n"
    "> 候選通常有 5 到 20 個，逐一上網查：查到更可信的寫法才改，並留下紀錄，"
    "例如 `（查證：原「蒙特梭力」→「蒙特梭利」）`；查不到就保留原字，標 `⚠️ 專名待查證`；"
    "沒有上網查的工具就全部標 `⚠️ 專名待查證`，不要憑感覺改。每一處修改都要有外部依據和紀錄。\n"
)

_LOWCONF = {
    "local": "> 🔸 表示 Whisper 對這一句把握較低（avg_logprob 偏低），先看這些句子。\n\n",
    "groq": "> 🔸 表示 Groq 回傳的 avg_logprob 偏低，先看這些句子；把握低不代表可以刪改。\n\n",
    "whisperx": "> 🔸 表示 WhisperX 對這一句所在的片段把握較低（avg_logprob 偏低），先看這些句子。\n\n",
}


def proofread_header(engine: str) -> str:
    """骨架開頭的校稿規則；engine 是 "local"（faster-whisper）、"whisperx" 或 "groq"。"""
    if engine not in _SOURCE:
        raise ValueError(f"unknown engine: {engine}")
    return _RULES + _SOURCE[engine] + _TODO + _TWO_LAYERS + _LOWCONF[engine]


# ── 4. 骨架本體 ────────────────────────────────────────────────────────────
# 下面幾段字串是 Phase 2 與 check_proofread.py 共同依賴的格式：時間戳行 `**[mm:ss]**`、
# 時間段標題 `## ⏱ 起–迄`、佔位字「（當前 Agent 將填入」、欄位（若有）（1-3 句）。改動前先看檢查器。

FILL_IN = "當前 Agent 將填入"

_SECTION_BOX = (
    "> [!note] 段落摘要\n"
    f"> **摘要**：（{FILL_IN}這段的 2-3 句重點）\n"
    f"> **關鍵字**：（{FILL_IN} 4-8 個檢索關鍵字）"
)

_PART_BANNER = (
    "> [!important] 📄 長稿分檔：第 {idx} / {total} 部分（{start}–{end}）\n"
    "> **只校「這一個檔」**，校完換下一個 part；最後依 part 順序首尾相接＝完整稿。做法見 `{guide}`。\n\n"
)

_CLOSING_BOX = (
    "\n---\n\n"
    "## 📌 全篇重點（當前 Agent 填）\n\n"
    "> [!note] 重點 / 待辦 / 金句\n"
    f"> **3-5 個重點**：（{FILL_IN}）\n"
    "> **待辦或行動項**：（若有）\n"
    "> **可摘金句**：（1-3 句）\n"
)

# 每條路線在骨架裡的差異：frontmatter 的 model 前綴、時間段下方的 HTML 註解、逐字行要不要去頭尾空白。
_ROUTE_STYLE = {
    "local": ("faster-whisper",
              "原始逐字：逐行校稿，禁止跨行合併、禁止刪句、禁止跨時間戳搬移文字；每個 **[時間戳]** 行獨立保留",
              True),
    "groq": ("groq", "原始逐字：逐行校稿，禁止刪句或跨時間戳搬移文字", False),
    "whisperx": ("whisperx",
                 "原始逐字：逐行校稿，禁止跨行合併、禁止刪句、禁止跨時間戳搬移文字；說話者代號跟著原來那一行",
                 True),
}


def is_shaky(seg: dict, cutoff: float) -> bool:
    """Phase 1 對這個片段沒把握（avg_logprob 有值且低於 cutoff）時為真。"""
    score = seg.get("avg_logprob")
    return score is not None and score < cutoff


def render_scaffold(route: str, slug: str, origin: str, asr_model: str, lang: str,
                    total_sec: float, pieces: list, section_min: int,
                    shaky_below: float = LOW_LOGPROB, part: dict | None = None) -> str:
    """組出一份逐字稿骨架。route 是 "local"、"whisperx" 或 "groq"；part 有值時代表這是長稿的其中一個小檔。"""
    prefix, html_note, trim = _ROUTE_STYLE[route]
    hourly = total_sec >= 3600
    window = max(1, int(section_min)) * 60
    shown_name = slug.replace("_", " ")
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    meta = (
        ("title", f'"{shown_name}"'),
        ("source", f'"{origin}"'),
        ("type", "AV-transcript-pending"),
        ("model", f"{prefix} / {asr_model}"),
        ("language", lang),
        ("duration", f'"{fmt_ts(total_sec, hourly)}"'),
        ("segments", len(pieces)),
        ("generated_at", f'"{stamp}"'),
        ("lang_out", "zh-TW"),
    )
    out = ["---\n", *(f"{key}: {value}\n" for key, value in meta), "---\n\n",
           f"# {shown_name}｜影音逐字稿知識庫\n\n"]
    if part:
        out.append(_PART_BANNER.format(**part))
    out.append(proofread_header(route))

    for slot, members in groupby(pieces, key=lambda seg: int(seg["start"] // window)):
        opens = fmt_ts(slot * window, hourly)
        closes = fmt_ts(min((slot + 1) * window, total_sec), hourly)
        out.append(f"\n## ⏱ {opens}–{closes}\n\n{_SECTION_BOX}\n\n<!-- {html_note} -->\n\n")
        for seg in members:
            said = seg["text"].strip() if trim else seg["text"]
            badge = "🔸" if is_shaky(seg, shaky_below) else ""
            out.append(f"**[{fmt_ts(seg['start'], hourly)}]** {badge}{said}\n\n")

    out.append(_CLOSING_BOX)
    return "".join(out)
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_SPLIT_PY_8E40B69ABA

# audio-to-md/scripts/audio_to_md_whisperx.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_whisperx.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_whisperx.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_WHISPERX_PY_3BB10B1D84'
#!/usr/bin/env python3
"""audio-to-md 的 WhisperX 路線（Phase 1）：本機轉錄，可同時分辨說話者，產出和其他路線同格式的 Markdown 骨架。

轉錄本身交給 video-processing-automation 的共用腳本 transcribe_whisperx.py，用共用 runtime `whisperx-python`
執行（安裝：video-processing-automation/scripts/install_whisperx.sh）。不上傳任何東西；分辨說話者時
需要 Hugging Face token（只讀 HF_TOKEN 或 ~/.codex/secrets/huggingface_api_key，不印出）。

  python3 audio_to_md_whisperx.py talk.m4a [-o 輸出資料夾] [--language zh]
  python3 audio_to_md_whisperx.py interview.m4a --speakers on      # 逐字行前加「**說話者 A**：」
  python3 audio_to_md_whisperx.py interview.m4a --speakers auto    # 先探測，兩位以上主要說話者才分辨

結束代碼：0 成功；10 只在 --speakers auto 時：探測只聽到一位主要說話者，沒有轉錄，交回 router 走一般路線；
其他沿用 transcribe_whisperx.py（2 輸入、3 runtime 不能用、4 轉錄、5 對齊、6 沒有 token、7 說話者分辨）。
"""
from __future__ import annotations

import argparse
import json
import os
from datetime import datetime
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from audio_to_md_split import (DEFAULT_PART_MIN, DEFAULT_SPLIT_MIN, LOW_LOGPROB, MEDIA_AUDIO, MEDIA_VIDEO,
                               SEGMENT_MINUTES, announce_done, fmt_ts, is_shaky, log, render_scaffold,
                               safe_stem, utf8_console, write_transcripts)

utf8_console()

SCRIPT_DIR = Path(__file__).resolve().parent
_SHARED = Path("video-processing-automation") / "scripts" / "transcribe_whisperx.py"
# 從技能資料夾執行時用旁邊的 video-processing-automation；zip 或 Windows 安裝把腳本複製到
# ~/.codex/audio-to-md 時，改找三個 Agent 的 skills 入口
SHARED_CANDIDATES = (
    SCRIPT_DIR.parents[1] / _SHARED,
    Path.home() / ".codex" / "skills" / _SHARED,
    Path.home() / ".claude" / "skills" / _SHARED,
    Path.home() / ".gemini" / "config" / "skills" / _SHARED,
)
SHARED_SCRIPT = next((p for p in SHARED_CANDIDATES if p.is_file()), SHARED_CANDIDATES[0])
WHISPERX_PYTHON_FALLBACKS = (
    Path.home() / ".local" / "share" / "agent-tools" / "python-tools" / "bin" / "whisperx-python",
    Path.home() / ".codex" / "python-tools" / "bin" / "whisperx-python",
)
DEFAULT_MODEL = "large-v3-turbo"
EXIT_RUNTIME = 3
EXIT_SINGLE_SPEAKER = 10
STRONG_PUNCT = set("。！？!?…")
LINE_MAX_SECONDS = 30.0
LINE_PAUSE_SECONDS = 1.5
# 和 transcribe_preferred.py 的 --speakers auto 同一個門檻：說話時間佔 3% 以上、而且至少 10 秒才算一位
MAIN_SPEAKER_SHARE = 0.03
MAIN_SPEAKER_SECONDS = 10.0


def find_whisperx_python() -> str | None:
    found = shutil.which("whisperx-python")
    if found:
        return found
    return next((str(p) for p in WHISPERX_PYTHON_FALLBACKS if p.is_file() and os.access(p, os.X_OK)), None)


def main_speaker_count(turns: list[dict]) -> int:
    totals: dict[str, float] = {}
    for turn in turns:
        totals[turn["speaker"]] = totals.get(turn["speaker"], 0.0) + max(0.0, float(turn["end"]) - float(turn["start"]))
    threshold = max(MAIN_SPEAKER_SECONDS, sum(totals.values()) * MAIN_SPEAKER_SHARE)
    return sum(1 for seconds in totals.values() if seconds >= threshold)


def lines_from_words(data: dict) -> list[dict]:
    """把 WhisperX 的逐字結果切成逐字稿的一行一行：句末標點、換人、停頓超過 1.5 秒或滿 30 秒就換行。

    每行帶 start／end／text／avg_logprob（取所在 segment 的值，給 🔸 用）與 speaker（有分辨時）。"""
    segments = data.get("segments") or []
    words = data.get("words") or []

    def segment_logprob(time: float):
        for seg in segments:
            if seg["start"] - 0.05 <= time <= seg["end"] + 0.05:
                return seg.get("avg_logprob")
        return None

    lines: list[dict] = []
    current: list[dict] = []

    def flush():
        if current:
            text = "".join(w["word"] for w in current).strip()
            if text:
                lines.append({"start": current[0]["start"], "end": current[-1]["end"], "text": text,
                              "avg_logprob": segment_logprob(current[0]["start"]),
                              "speaker": current[0].get("speaker")})
            current.clear()

    for word in words:
        if current and (word.get("speaker") != current[-1].get("speaker")
                        or word["start"] - current[-1]["end"] > LINE_PAUSE_SECONDS
                        or word["end"] - current[0]["start"] > LINE_MAX_SECONDS):
            flush()
        current.append(word)
        if word["word"].strip()[-1:] in STRONG_PUNCT:
            flush()
    flush()
    return lines


def label_lines(lines: list[dict], labels: dict[str, str]) -> list[dict]:
    """有說話者時，每行前面加「**說話者 A**：」；同一人連續說的行也都加，校稿時不會搞混。"""
    for line in lines:
        name = labels.get(line.get("speaker") or "")
        if name:
            line["text"] = f"**{name}**：{line['text']}"
    return lines


def run_shared(command: list[str]) -> int:
    log("🎧 WhisperX 轉錄中（第一次會下載對齊模型，中文約 1.2GB）")
    return subprocess.run(command, check=False).returncode


def build_parser() -> argparse.ArgumentParser:
    cli = argparse.ArgumentParser(description="audio-to-md 的 WhisperX 本機路線（Phase 1），可分辨說話者。")
    cli.add_argument("input", help="錄音或影片檔")
    cli.add_argument("-o", "--output", help="輸出到哪個資料夾（不填就放在輸入檔旁邊）", default=None)
    cli.add_argument("--model", default=DEFAULT_MODEL)
    cli.add_argument("--language", default="auto", help="語言代碼；auto 由模型判斷，中文可以指定 zh")
    cli.add_argument("--prompt", default="", help="專有名詞提示（initial_prompt）")
    cli.add_argument("--speakers", choices=("off", "on", "auto"), default="off")
    cli.add_argument("--min-speakers", type=int)
    cli.add_argument("--max-speakers", type=int)
    cli.add_argument("--chunk-min", default=SEGMENT_MINUTES, type=int)
    cli.add_argument("--split-min", default=DEFAULT_SPLIT_MIN, type=int)
    cli.add_argument("--part-min", default=DEFAULT_PART_MIN, type=int)
    cli.add_argument("--lowconf-threshold", default=LOW_LOGPROB, type=float)
    return cli


def process(args: argparse.Namespace) -> int:
    media = Path(args.input).expanduser()
    suffix = media.suffix.lower()
    if not media.is_file():
        log(f"❌ 輸入檔不存在：{media}")
        return 2
    if suffix not in MEDIA_AUDIO | MEDIA_VIDEO:
        log(f"❌ 不支援 {suffix} 這種格式")
        return 2
    whisperx_python = find_whisperx_python()
    if whisperx_python is None or not SHARED_SCRIPT.is_file():
        missing = "whisperx-python" if whisperx_python is None else str(SHARED_SCRIPT)
        log(f"❌ WhisperX 不能用：找不到 {missing}（用 video-processing-automation/scripts/install_whisperx.sh 安裝）")
        return EXIT_RUNTIME
    target = Path(args.output).expanduser() if args.output else media.parent
    target.mkdir(parents=True, exist_ok=True)
    slug = safe_stem(str(media))
    raw_json = target / f"{slug}_whisperx.json"
    speakers_json = target / f"{slug}_whisperx_speakers.json"
    counts = [*(["--min-speakers", str(args.min_speakers)] if args.min_speakers else []),
              *(["--max-speakers", str(args.max_speakers)] if args.max_speakers else [])]

    with tempfile.TemporaryDirectory(prefix="audio-to-md-whisperx-") as scratch:
        turns_json = None
        if args.speakers == "auto":
            probe = Path(scratch) / "probe.json"
            code = run_shared([whisperx_python, str(SHARED_SCRIPT), str(media), "--diarize-only",
                               "--speakers-json", str(probe), *counts])
            if code:
                return code
            main_count = main_speaker_count(json.loads(probe.read_text(encoding="utf-8")).get("turns") or [])
            print(f"speakers_probe={'multi' if main_count >= 2 else 'single'} main_speakers={main_count}", flush=True)
            if main_count < 2:
                return EXIT_SINGLE_SPEAKER
            turns_json = probe
        diarize = args.speakers in ("on", "auto")
        command = [whisperx_python, str(SHARED_SCRIPT), str(media), "--out", str(raw_json),
                   "--model", args.model, "--language", args.language]
        if args.prompt.strip():
            prompt_file = Path(scratch) / "prompt.txt"
            prompt_file.write_text(args.prompt.strip(), encoding="utf-8")
            command += ["--prompt-file", str(prompt_file)]
        if diarize:
            command += ["--diarize", "--speakers-json", str(speakers_json)]
            if turns_json:
                command += ["--turns-json", str(turns_json)]
            else:
                command += counts or ["--min-speakers", "2"]
        code = run_shared(command)
        if code:
            return code

    data = json.loads(raw_json.read_text(encoding="utf-8"))
    pieces = label_lines(lines_from_words(data), data.get("speaker_labels") or {})
    if not pieces:
        log("❌ 一句也沒有轉出來（檔案裡可能沒有人聲，或整段都是靜音）。")
        return 1
    lang_code = data.get("language") or args.language
    total = max(p["end"] for p in pieces)
    hourly = total >= 3600
    shaky = sum(1 for seg in pieces if is_shaky(seg, args.lowconf_threshold))

    def render(part_segments: list, part_meta: dict | None = None) -> str:
        return render_scaffold("whisperx", slug, media.name, args.model, lang_code, total, part_segments,
                               args.chunk_min, shaky_below=args.lowconf_threshold, part=part_meta)

    outcome = write_transcripts(
        str(target), f"{slug}_whisperx_逐字稿知識庫", f"{slug}_whisperx_長稿校稿說明.txt",
        pieces, total, args.chunk_min, args.split_min, args.part_min, render, lambda sec: fmt_ts(sec, hourly))
    part_names = [row[0] for row in outcome["written"]]
    labels = data.get("speaker_labels") or {}
    manifest = {
        "source": str(media),
        "kind": "影片" if suffix in MEDIA_VIDEO else "音訊",
        "engine": "whisperx",
        "engine_detail": data.get("engine_detail"),
        "model": args.model,
        "language": lang_code,
        "duration_sec": round(total, 1),
        "segments": len(pieces),
        "lowconf_segments": shaky,
        "speakers": list(labels.values()),
        "split": outcome["split"],
        "parts": part_names,
        "generated_at": datetime.now().isoformat(),
        "outputs": part_names + ([outcome["guide"]] if outcome["guide"] else []) + [raw_json.name]
                   + ([speakers_json.name] if labels else []),
    }
    (target / f"{slug}_whisperx_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    extras = (f"   • WhisperX 逐字 JSON：{raw_json}",) + (
        (f"   • 說話者：{'、'.join(labels.values())}（時間段在 {speakers_json.name}）",) if labels else ())
    announce_done("✅ WhisperX 本機 Phase 1 做完了（沒有上傳、沒花 token）", fmt_ts(total, hourly), lang_code,
                  len(pieces), shaky, outcome, target, extras=extras)
    return 0


def main() -> None:
    sys.exit(process(build_parser().parse_args()))


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_WHISPERX_PY_3BB10B1D84

# audio-to-md/scripts/check_proofread.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/check_proofread.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/check_proofread.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_CHECK_PROOFREAD_PY_48CF31CCB4'
#!/usr/bin/env python3
"""audio-to-md Phase 2 完工自檢：比對 Phase 1 原稿與 `_校稿.md`，判斷有沒有被摘要或吃掉時間戳。

用法：
  python3 check_proofread.py <Phase 1 原稿.md> <_校稿.md> [--final] [--strict]

判斷（任一不符就 RESULT=FAIL，結束碼 1）：
  - 校稿的 `**[` 時間戳行數 ≥ 原稿，也 ≥ 原稿開頭 YAML 的 `segments`（分檔時就是該 part 的段數）。
  - 原稿的每個時間戳在校稿裡都還在（同一時間戳出現幾次就要留幾次）。
  - 原稿的每個 `## ⏱ 時間段` 在校稿裡都還在，而且該段時間戳行數 ≥ 原稿。
  - 逐字主體的中文字元數：全文 ≥ 原稿 ×0.95；任一時間段 ≥ 原稿 ×0.90（掉超過 10% 要重做該段）。
  - `--final`：摘要欄與重點欄的「（當前 Agent 將填入…）」都要換掉；原稿每個要填的欄位
    （摘要、關鍵字、3-5 個重點、待辦或行動項、可摘金句）在校稿裡都要還在、而且有內容，
    留著（若有）（1-3 句）或整欄刪掉都算沒填完。沒有待辦就寫「無」。
  - `--strict`：逐字差異（增字、刪字、長度不同的換字）也算失敗。

字數只算時間戳行（含同一行內斷句換行）的文字，不算摘要欄；校稿加上的講者標示、
`（查證：…）`、`⚠️ 專名待查證`、`（聽不清）` 不計入，避免用加註掩蓋刪字。
逐字差異：去掉標點、空白與上述標註後逐段比對；有 OpenCC 時先把簡繁統一再比。
同長度的換字（確證錯字、查證專名）不列，加 `--show-replacements` 才列。
"""
from __future__ import annotations

import argparse
import difflib
import re
import sys
import unicodedata
from collections import Counter, OrderedDict
from pathlib import Path

for _console in (sys.stdout, sys.stderr):
    try:
        _console.reconfigure(errors="replace", encoding="utf-8")  # Windows 主控台預設不是 UTF-8
    except Exception:
        pass

TS_LINE = re.compile(r"^\*\*\[(\d{1,2}:\d{2}(?::\d{2})?)\]\*\*")
SECTION = re.compile(r"^##\s*⏱\s*(.+?)\s*$")
OTHER_HEADING = re.compile(r"^#{1,6}\s")
CJK = re.compile(r"[㐀-䶿一-鿿豈-﫿\U00020000-\U0002ebef]")
SEGMENTS_YAML = re.compile(r"^segments:\s*(\d+)\s*$", re.M)
PLACEHOLDER = "（當前 Agent 將填入"
# 骨架裡要 Phase 2 填的欄位：`> **欄名**：（佔位）`。全篇重點的「待辦」「金句」佔位是（若有）（1-3 句），
# 不含 PLACEHOLDER 字串，所以另外列；沒有待辦就寫「無」。
FIELD_LINE = re.compile(r"^>\s*\*\*([^*\n]{1,20})\*\*[:：]\s*(.*?)\s*$")
FIELD_PLACEHOLDERS = ("（若有）", "（1-3 句）")
ANNOTATIONS = (
    re.compile(r"[（(]\s*查證[:：][^）)]*[）)]"),
    re.compile(r"⚠️?\s*專名待查證"),
    re.compile(r"[（(]\s*聽不清\s*[）)]"),
    re.compile(r"\*\*[^*\n]{1,12}[：:]\*\*"),   # **講者A：**
    re.compile(r"🔸"),
)
NON_WORD = re.compile(r"[\W_]+", re.UNICODE)
SECTION_RATIO = 0.90
TOTAL_RATIO = 0.95


def _load_converter():
    try:
        import opencc  # type: ignore
    except ImportError:
        return None
    for config in ("s2t", "s2t.json"):
        try:
            converter = opencc.OpenCC(config)
            converter.convert("测试")
            return converter
        except Exception:
            continue
    return None


def split_frontmatter(text: str) -> tuple[str, str]:
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            close = text.find("\n", end + 1)
            return text[4:end], text[close + 1:] if close != -1 else ""
    return "", text


def _squash(text: str) -> str:
    """NFKC＋去空白：半形 (若有)、少空格的（1-3句）都和骨架的佔位比得起來。"""
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", text))


_PLACEHOLDER_KEY = _squash(PLACEHOLDER)
_FIELD_PLACEHOLDER_KEYS = {_squash(p) for p in FIELD_PLACEHOLDERS}


def is_placeholder_value(value: str) -> bool:
    key = _squash(value)
    return not key or key.startswith(_PLACEHOLDER_KEY) or key in _FIELD_PLACEHOLDER_KEYS


def field_values(body: str) -> list[tuple[str, str]]:
    """回傳 (欄名, 內容)。欄名後同一行是空的時，把接下來連續、非空、不是新欄位或新區塊的 `>` 行
    （例如 `> - 重點一` 條列）算進內容。"""
    lines = [line.strip() for line in body.splitlines()]
    out = []
    for i, line in enumerate(lines):
        field = FIELD_LINE.match(line)
        if not field:
            continue
        value = field.group(2)
        if not value.strip():
            extra = []
            for nxt in lines[i + 1:]:
                if not nxt.startswith(">") or FIELD_LINE.match(nxt):
                    break
                inner = nxt[1:].strip()
                if not inner or inner.startswith("[!"):
                    break
                extra.append(inner)
            value = " ".join(extra)
        out.append((field.group(1).strip(), value))
    return out


def unfilled_fields(raw: "Doc", proof: "Doc") -> list[str]:
    """原稿每個要填的欄位，校稿都要有同樣多個、而且填了內容（刪掉欄位不算填完）。"""
    problems = []
    for name, (raw_placeholders, raw_filled) in raw.fields.items():
        need = raw_placeholders + raw_filled
        if not raw_placeholders:
            continue
        filled = proof.fields.get(name, [0, 0])[1]
        if filled < need:
            problems.append(f"「{name}」要填 {need} 個，只填了 {filled} 個")
    return problems


class Doc:
    """時間段 → 時間戳條目 (ts, 文字) 的有序結構，加上全文時間戳行數與佔位數。"""

    def __init__(self, text: str):
        front, body = split_frontmatter(text)
        match = SEGMENTS_YAML.search(front)
        self.yaml_segments = int(match.group(1)) if match else None
        self.placeholders = body.count(PLACEHOLDER)
        # 欄名 → [佔位欄數, 已填欄數]
        self.fields: "dict[str, list[int]]" = {}
        for name, value in field_values(body):
            counts = self.fields.setdefault(name, [0, 0])
            if is_placeholder_value(value):
                counts[0] += 1
            else:
                counts[1] += 1
        self.sections: "OrderedDict[str, list[list[str]]]" = OrderedDict()
        self.ts_lines = 0
        current = None
        for raw_line in body.splitlines():
            line = raw_line.strip()
            section = SECTION.match(line)
            if section:
                current = self.sections.setdefault(section.group(1), [])
                continue
            if OTHER_HEADING.match(line):
                current = None
                continue
            ts = TS_LINE.match(line)
            if ts:
                self.ts_lines += 1
                if current is None:
                    current = self.sections.setdefault("（時間段之外）", [])
                current.append([ts.group(1), line[ts.end():].strip()])
                continue
            if (not line or line.startswith((">", "<!--", "---")) or current is None or not current):
                continue
            current[-1][1] += line   # 同一時間戳內的斷句換行

    def section_text(self, label: str) -> str:
        return "".join(entry[1] for entry in self.sections.get(label, []))


def strip_annotations(text: str) -> str:
    for pattern in ANNOTATIONS:
        text = pattern.sub("", text)
    return text


def cjk_count(text: str) -> int:
    return len(CJK.findall(strip_annotations(text)))


def normalize(text: str, converter) -> str:
    text = NON_WORD.sub("", strip_annotations(text)).lower()
    return converter.convert(text) if converter else text


def grouped(entries: list[list[str]]) -> "OrderedDict[str, str]":
    groups: "OrderedDict[str, str]" = OrderedDict()
    for ts, text in entries:
        groups[ts] = groups.get(ts, "") + text
    return groups


def diff_entries(label, raw_entries, proof_entries, converter, show_replacements):
    notes = []
    raw_groups, proof_groups = grouped(raw_entries), grouped(proof_entries)
    for ts, raw_text in raw_groups.items():
        if ts not in proof_groups:
            continue
        a, b = normalize(raw_text, converter), normalize(proof_groups[ts], converter)
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if tag == "equal":
                continue
            if tag == "delete":
                notes.append(f"DIFF {label} [{ts}] 刪「{a[i1:i2]}」")
            elif tag == "insert":
                notes.append(f"DIFF {label} [{ts}] 增「{b[j1:j2]}」")
            elif (i2 - i1) != (j2 - j1) or show_replacements:
                notes.append(f"DIFF {label} [{ts}] 換「{a[i1:i2]}」→「{b[j1:j2]}」")
    for ts in proof_groups:
        if ts not in raw_groups:
            notes.append(f"DIFF {label} [{ts}] 原稿沒有這個時間戳（不要自己新增時間戳）")
    return notes


def check(raw_text: str, proof_text: str, final: bool = False, strict: bool = False,
          show_replacements: bool = False, converter=None) -> tuple[bool, list[str]]:
    raw, proof = Doc(raw_text), Doc(proof_text)
    out: list[str] = []
    failures: list[str] = []

    out.append(f"opencc={'on' if converter else 'unavailable（簡繁沒有統一，同長度換字一律不列）'}")
    yaml_segments = raw.yaml_segments
    out.append(f"原稿 YAML segments={yaml_segments if yaml_segments is not None else '（沒有）'}　"
               f"時間戳行數：原稿 {raw.ts_lines}／校稿 {proof.ts_lines}")
    if proof.ts_lines < raw.ts_lines:
        failures.append(f"校稿時間戳行數 {proof.ts_lines} 少於原稿 {raw.ts_lines}")
    if yaml_segments is not None and proof.ts_lines < yaml_segments:
        failures.append(f"校稿時間戳行數 {proof.ts_lines} 少於 YAML segments {yaml_segments}")

    raw_total = sum(cjk_count(raw.section_text(label)) for label in raw.sections)
    proof_total = sum(cjk_count(proof.section_text(label)) for label in proof.sections)
    total_ratio = proof_total / raw_total if raw_total else 1.0
    out.append(f"逐字主體中文字數：原稿 {raw_total}／校稿 {proof_total}（{total_ratio:.0%}，需 ≥ {TOTAL_RATIO:.0%}）")
    if raw_total and proof_total < raw_total * TOTAL_RATIO:
        failures.append(f"全文中文字數只剩原稿的 {total_ratio:.0%}（需 ≥ {TOTAL_RATIO:.0%}）")

    diffs: list[str] = []
    for label, raw_entries in raw.sections.items():
        proof_entries = proof.sections.get(label)
        if proof_entries is None:
            failures.append(f"校稿少了時間段「{label}」")
            out.append(f"段 {label}：校稿沒有這一段 FAIL")
            continue
        raw_chars, proof_chars = cjk_count(raw.section_text(label)), cjk_count(proof.section_text(label))
        ratio = proof_chars / raw_chars if raw_chars else 1.0
        ok = len(proof_entries) >= len(raw_entries) and (not raw_chars or proof_chars >= raw_chars * SECTION_RATIO)
        out.append(f"段 {label}：原稿行數 {len(raw_entries)}／校稿行數 {len(proof_entries)}／"
                   f"原稿字數 {raw_chars}／校稿字數 {proof_chars}（{ratio:.0%}）{'OK' if ok else 'FAIL'}")
        if len(proof_entries) < len(raw_entries):
            failures.append(f"時間段「{label}」時間戳行數 {len(proof_entries)} 少於原稿 {len(raw_entries)}")
        if raw_chars and proof_chars < raw_chars * SECTION_RATIO:
            failures.append(f"時間段「{label}」字數掉到原稿的 {ratio:.0%}（掉超過 10%，重做這一段）")
        missing = Counter(ts for ts, _ in raw_entries) - Counter(ts for ts, _ in proof_entries)
        if missing:
            failures.append(f"時間段「{label}」少了時間戳：{', '.join(sorted(missing.elements()))}")
        diffs.extend(diff_entries(label, raw_entries, proof_entries, converter, show_replacements))

    missing_fields = unfilled_fields(raw, proof)
    if final and proof.placeholders:
        failures.append(f"還有 {proof.placeholders} 個「（當前 Agent 將填入…）」沒換掉（段落摘要或全篇重點）")
    if final and missing_fields:
        failures.append("摘要／重點欄沒填完或被刪掉：" + "；".join(missing_fields)
                        + "（待辦沒有就寫「無」，不要留（若有））")
    out.append(f"摘要／重點佔位剩 {proof.placeholders} 個，未填欄位 {len(missing_fields)} 種"
               + ("" if final else "（加 --final 時都必須是 0）"))

    shown = diffs[:60]
    if diffs:
        out.append(f"逐字差異 {len(diffs)} 處（每一處都要能說明是確證錯字或查證專名，否則改回原字）：")
        out.extend(shown)
        if len(diffs) > len(shown):
            out.append(f"…另有 {len(diffs) - len(shown)} 處未列出")
    if strict and diffs:
        failures.append(f"--strict：有 {len(diffs)} 處逐字差異")

    for failure in failures:
        out.append(f"FAIL：{failure}")
    out.append("RESULT=" + ("FAIL" if failures else "PASS"))
    return not failures, out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Phase 2 交付前自檢（audio-to-md）：拿 Phase 1 原稿比對校稿")
    parser.add_argument("raw", type=Path, help="Phase 1 產生的原始逐字稿骨架（或某個 part 檔）")
    parser.add_argument("proofread", type=Path, help="校稿後另存的 _校稿.md")
    parser.add_argument("--final", action="store_true", help="交付前：摘要欄與重點欄的佔位都要填完")
    parser.add_argument("--strict", action="store_true", help="逐字差異也算失敗")
    parser.add_argument("--show-replacements", action="store_true", help="也列出同長度的換字")
    args = parser.parse_args(argv)
    for path in (args.raw, args.proofread):
        if not path.is_file():
            print(f"找不到檔案：{path}", file=sys.stderr)
            return 2
    if args.raw.resolve() == args.proofread.resolve():
        print("原稿和校稿是同一個檔案：校稿要另存新檔，不覆寫原稿。", file=sys.stderr)
        return 2
    ok, lines = check(args.raw.read_text(encoding="utf-8"), args.proofread.read_text(encoding="utf-8"),
                      final=args.final, strict=args.strict, show_replacements=args.show_replacements,
                      converter=_load_converter())
    print(f"check_proofread：原稿 {args.raw.name}　校稿 {args.proofread.name}")
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_CHECK_PROOFREAD_PY_48CF31CCB4

# audio-to-md/scripts/install.bat
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/install.bat")"
python3 - "{{SYNC_ROOT}}/skills/audio-to-md/scripts/install.bat" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_INSTALL_BAT_63EC789819'
import base64
from pathlib import Path
import sys
payload = """QGVjaG8gb2ZmDQpjaGNwIDY1MDAxID5udWwgMj4mMQ0Kc2V0bG9jYWwgRW5hYmxlRGVsYXllZEV4
cGFuc2lvbiBFbmFibGVFeHRlbnNpb25zDQpyZW0gUHVyZSBBU0NJSSBvbiBwdXJwb3NlOiBhIHpo
LVRXIChCaWc1LCBEQkNTKSBjb25zb2xlIG1pc3JlYWRzIENoaW5lc2UgYnl0ZXMgaW5zaWRlIGEg
LmJhdCBmaWxlLg0KcmVtIFBZVEhPTlVURjggYW5kIFBZVEhPTklPRU5DT0RJTkcga2VlcCB0aGUg
cHl0aG9uIC1jIGNhbGxzIGJlbG93IGZyb20gY3Jhc2hpbmcgb24gY3AxMjUyIHdoZW4gdGhleSBw
cmludCBDaGluZXNlLg0Kc2V0ICJQWVRIT05JT0VOQ09ESU5HPXV0Zi04Ig0Kc2V0ICJQWVRIT05V
VEY4PTEiDQp0aXRsZSBhdWRpby10by1tZCBpbnN0YWxsZXIgdjEuNC4wDQoNCmVjaG8uDQplY2hv
ID09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09
PT09PQ0KZWNobyAgIGF1ZGlvLXRvLW1kIGluc3RhbGxlciB2MS40LjANCmVjaG8gICByZWNvcmRp
bmdzIGFuZCB2aWRlb3MgLV4+IHRyYW5zY3JpcHQga25vd2xlZGdlIGJhc2UNCmVjaG8gICAodHJp
ZXMgR3JvcSBmaXJzdCwgdGhlbiBsb2NhbCBXaGlzcGVyWCBvciBmYXN0ZXItd2hpc3BlcikNCmVj
aG8gPT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09
PT09PT09DQplY2hvLg0KDQpzZXQgIkFUTV9IT01FPSVVU0VSUFJPRklMRSVcLmF1ZGlvLXRvLW1k
Ig0Kc2V0ICJBVE1fUFk9JUFUTV9IT01FJVx2ZW52XFNjcmlwdHNccHl0aG9uLmV4ZSINCnNldCAi
QVRNX01PREVMPWxhcmdlLXYzLXR1cmJvIg0Kc2V0ICJBVE1fSEVSRT0lfmRwMCINCnNldCAiQVRN
X1RNUD0iDQoNCnJlbSBMb2NhdGUgdGhlIHNraWxsIHJvb3QuIE5vcm1hbGx5IHRoaXMgZmlsZSBz
aXRzIGluIHRoZSBza2lsbCdzIHNjcmlwdHMgZm9sZGVyOyBhbiBvbGRlciBwYWNrYWdlIGlzDQpy
ZW0gZWl0aGVyIGFuIHVucGFja2VkIHNjcmlwdHMgZm9sZGVyIG9yIGEgZm9sZGVyIGhvbGRpbmcg
c2tpbGwuemlwLg0Kc2V0ICJBVE1fU0tJTEw9JUFUTV9IRVJFJS4uIg0KaWYgbm90IGV4aXN0ICIl
QVRNX1NLSUxMJVxTS0lMTC5tZCIgKA0KICAgIGlmIGV4aXN0ICIlQVRNX0hFUkUlYXVkaW9fdG9f
bWQucHkiICgNCiAgICAgICAgc2V0ICJBVE1fU0tJTEw9JUFUTV9IRVJFJSINCiAgICApIGVsc2Ug
KA0KICAgICAgICBpZiBub3QgZXhpc3QgIiVBVE1fSEVSRSVza2lsbC56aXAiICgNCiAgICAgICAg
ICAgIGVjaG8gVGhlcmUgaXMgbm8gc2tpbGwuemlwIG5leHQgdG8gdGhpcyBpbnN0YWxsZXIuIFVu
cGFjayB0aGUgY29tcGxldGUgcGFja2FnZSBhbmQgdHJ5IGFnYWluLg0KICAgICAgICAgICAgcGF1
c2UgJiBleGl0IC9iIDENCiAgICAgICAgKQ0KICAgICAgICBzZXQgIkFUTV9UTVA9JVRFTVAlXGF1
ZGlvLXRvLW1kLXVucGFjay0lUkFORE9NJSVSQU5ET00lIg0KICAgICAgICBzZXQgIkFUTV9aSVBG
SUxFPSVBVE1fSEVSRSVza2lsbC56aXAiDQogICAgICAgIHNldCAiQVRNX1VOUEFDSz0hQVRNX1RN
UCEiDQogICAgICAgIGVjaG8gW3ByZXBdIHVucGFja2luZyBza2lsbC56aXAuLi4NCiAgICAgICAg
cG93ZXJzaGVsbCAtRXhlY3V0aW9uUG9saWN5IEJ5cGFzcyAtTm9Qcm9maWxlIC1Db21tYW5kICJF
eHBhbmQtQXJjaGl2ZSAtRm9yY2UgLURlc3RpbmF0aW9uUGF0aCAkZW52OkFUTV9VTlBBQ0sgLUxp
dGVyYWxQYXRoICRlbnY6QVRNX1pJUEZJTEUiID5udWwNCiAgICAgICAgaWYgZXJyb3JsZXZlbCAx
ICggZWNobyBDb3VsZCBub3QgdW5wYWNrIHNraWxsLnppcC4gVW5wYWNrIHRoZSBjb21wbGV0ZSBw
YWNrYWdlIGJ5IGhhbmQgZmlyc3QuICYgcGF1c2UgJiBleGl0IC9iIDEgKQ0KICAgICAgICBzZXQg
IkFUTV9TS0lMTD0hQVRNX1RNUCFcc2tpbGwiDQogICAgKQ0KKQ0KaWYgbm90IGV4aXN0ICIlQVRN
X1NLSUxMJVxzY3JpcHRzXHJlcXVpcmVtZW50cy50eHQiICgNCiAgICBlY2hvIFRoZSBwYWNrYWdl
IGlzIGluY29tcGxldGU6ICIlQVRNX1NLSUxMJVxzY3JpcHRzXHJlcXVpcmVtZW50cy50eHQiIGlz
IG1pc3NpbmcuDQogICAgcGF1c2UgJiBleGl0IC9iIDENCikNCg0KZWNobyBbMS80XSBMb29raW5n
IGZvciBhIHVzYWJsZSBQeXRob24uLi4NCnNldCAiQVRNX0JBU0VQWT0iDQpzZXQgIkFUTV9CQVNF
VkVSPSINCnNldCAiQVRNX1BZVVJMPWh0dHBzOi8vd3d3LnB5dGhvbi5vcmcvZG93bmxvYWRzLyIN
CnJlbSBUcnkgdGhlIHN0ZWFkaWVzdCAzLjEyIGZpcnN0LCB0aGVuIGRvd24gdG8gMy45LCB0aGVu
IHRoZSBuZXdlciAzLjE0IGFuZCAzLjEzLCBhbmQgcGxhaW4gbmFtZXMgbGFzdC4NCmZvciAlJUMg
aW4gKCJweSAtMy4xMiIgInB5IC0zLjExIiAicHkgLTMuMTAiICJweSAtMy45IiAicHkgLTMuMTQi
ICJweSAtMy4xMyIgInB5IC0zIiAicHl0aG9uIiAicHl0aG9uMyIpIGRvIGNhbGwgOnByb2JlX3B5
dGhvbiAlJX5DDQppZiAiJUFUTV9CQVNFUFklIj09IiIgKA0KICAgIGVjaG8gTm8gdXNhYmxlIFB5
dGhvbiB3YXMgZm91bmQuIEluc3RhbGwgUHl0aG9uIDMuMTIgZnJvbSAlQVRNX1BZVVJMJQ0KICAg
IGVjaG8gRHVyaW5nIHNldHVwLCB0aWNrICJBZGQgUHl0aG9uIHRvIFBBVEgiOyB0aGVuIG9wZW4g
YSBuZXcgd2luZG93IGFuZCBydW4gdGhpcyBpbnN0YWxsZXIgYWdhaW4uDQogICAgc3RhcnQgJUFU
TV9QWVVSTCUNCiAgICBwYXVzZSAmIGV4aXQgL2IgMQ0KKQ0KZWNobyAgICBVc2luZyBQeXRob24g
JUFUTV9CQVNFVkVSJTogJUFUTV9CQVNFUFklDQoNCmVjaG8uDQplY2hvIFsyLzRdIFByZXBhcmlu
ZyB0aGUgdmlydHVhbCBlbnZpcm9ubWVudC4uLg0KaWYgbm90IGV4aXN0ICIlQVRNX0hPTUUlIiBt
a2RpciAiJUFUTV9IT01FJSINCmlmIGV4aXN0ICIlQVRNX1BZJSIgKA0KICAgICIlQVRNX1BZJSIg
LWMgImltcG9ydCBzeXM7IHN5cy5leGl0KG5vdCAoMyw5KSA8PSBzeXMudmVyc2lvbl9pbmZvWzoy
XSA8PSAoMywxNCkpIiA+bnVsIDI+bnVsDQogICAgaWYgZXJyb3JsZXZlbCAxICggZWNobyAgICBl
eGlzdGluZyBlbnZpcm9ubWVudCBpcyB1bnVzYWJsZSwgcmVidWlsZGluZy4uLiAmIHJtZGlyIC9T
IC9RICIlQVRNX0hPTUUlXHZlbnYiID5udWwgMj5udWwgKSBlbHNlICggZWNobyAgICBleGlzdGlu
ZyBlbnZpcm9ubWVudCBrZXB0ICkNCikNCmlmIG5vdCBleGlzdCAiJUFUTV9QWSUiICgNCiAgICAl
QVRNX0JBU0VQWSUgLW0gdmVudiAiJUFUTV9IT01FJVx2ZW52Ig0KICAgIGlmIGVycm9ybGV2ZWwg
MSAoIGVjaG8gICAgY291bGQgbm90IGNyZWF0ZSB0aGUgdmlydHVhbCBlbnZpcm9ubWVudCAtIHRh
a2UgYSBzY3JlZW5zaG90IGZvciB5b3VyIHRlYWNoZXIuICYgcGF1c2UgJiBleGl0IC9iIDEgKQ0K
KQ0KDQplY2hvLg0KZWNobyBbMy80XSBJbnN0YWxsaW5nIGZhc3Rlci13aGlzcGVyIGFuZCBpdHMg
ZGVjb2RlcnMgKGFib3V0IDEtMyBtaW51dGVzKS4uLg0KIiVBVE1fUFklIiAtbSBwaXAgaW5zdGFs
bCAtLXVwZ3JhZGUgcGlwIC1xDQoiJUFUTV9QWSUiIC1tIHBpcCBpbnN0YWxsIC0tdXBncmFkZSAt
ciAiJUFUTV9TS0lMTCVcc2NyaXB0c1xyZXF1aXJlbWVudHMudHh0IiAtcQ0KaWYgZXJyb3JsZXZl
bCAxICggZWNobyAgICBwYWNrYWdlIGluc3RhbGwgZmFpbGVkIC0gdGFrZSBhIHNjcmVlbnNob3Qg
Zm9yIHlvdXIgdGVhY2hlci4gJiBwYXVzZSAmIGV4aXQgL2IgMSApDQplY2hvICAgIHBhY2thZ2Vz
IGFyZSBpbiBwbGFjZQ0KcmVtIE9wdGlvbmFsOiBkcmFnLWFuZC1kcm9wIGZvciB0aGUgcGlja2Vy
IHdpbmRvdy4gQSBmYWlsdXJlIG9ubHkgbG9zZXMgZHJhZ2dpbmc7IHRoZSBidXR0b25zIHN0aWxs
IHdvcmsuDQppZiBleGlzdCAiJUFUTV9TS0lMTCVcc2NyaXB0c1xyZXF1aXJlbWVudHMtZG5kLnR4
dCIgIiVBVE1fUFklIiAtbSBwaXAgaW5zdGFsbCAtLXVwZ3JhZGUgLXEgLXIgIiVBVE1fU0tJTEwl
XHNjcmlwdHNccmVxdWlyZW1lbnRzLWRuZC50eHQiDQppZiBlcnJvcmxldmVsIDEgZWNobyAgICB0
aGUgb3B0aW9uYWwgZHJhZy1hbmQtZHJvcCBwYWNrYWdlIGRpZCBub3QgaW5zdGFsbDsgdGhlIHBp
Y2tlciBidXR0b25zIHN0aWxsIHdvcmsuDQp2ZXIgPm51bA0KDQpyZW0gV2luZG93cyBrZWVwcyBj
b3BpZXMgb2YgdGhlIHNjcmlwdHMgbmV4dCB0byB0aGUgZW5naW5lLiBhdWRpb190b19tZC5weSwg
YXVkaW9fdG9fbWRfZ3JvcS5weSBhbmQNCnJlbSBhdWRpb190b19tZF93aGlzcGVyeC5weSBhbGwg
aW1wb3J0IGF1ZGlvX3RvX21kX3NwbGl0LnB5LCBzbyBpdCBoYXMgdG8gYmUgY29waWVkIGFzIHdl
bGwuDQpmb3IgJSVGIGluIChhdWRpb190b19tZC5weSBhdWRpb190b19tZF9ncm9xLnB5IGF1ZGlv
X3RvX21kX3doaXNwZXJ4LnB5IGF1ZGlvX3RvX21kX2F1dG8ucHkgYXVkaW9fdG9fbWRfc3BsaXQu
cHkgY2hlY2tfcHJvb2ZyZWFkLnB5IHJlcXVpcmVtZW50cy50eHQpIGRvICgNCiAgICBjb3B5IC9Z
ICIlQVRNX1NLSUxMJVxzY3JpcHRzXCUlRiIgIiVBVE1fSE9NRSVcIiA+bnVsDQogICAgaWYgZXJy
b3JsZXZlbCAxICggZWNobyAgICBjb3VsZCBub3QgY29weSAlJUYgLSB0YWtlIGEgc2NyZWVuc2hv
dCBmb3IgeW91ciB0ZWFjaGVyLiAmIHBhdXNlICYgZXhpdCAvYiAxICkNCikNCmlmIG5vdCBleGlz
dCAiJUFUTV9IT01FJVxhdWRpb190b19tZF9hdXRvLnB5IiAoIGVjaG8gICAgdGhlIGluc3RhbGxl
ZCBhdWRpb190b19tZF9hdXRvLnB5IGlzIG1pc3NpbmcgLSB0YWtlIGEgc2NyZWVuc2hvdCBmb3Ig
eW91ciB0ZWFjaGVyLiAmIHBhdXNlICYgZXhpdCAvYiAxICkNCigNCmVjaG8gQGVjaG8gb2ZmDQpl
Y2hvICIlQVRNX1BZJSIgIiVBVE1fSE9NRSVcYXVkaW9fdG9fbWRfYXV0by5weSIgJSUqDQopID4g
IiVBVE1fSE9NRSVcYXVkaW8tdG8tbWQuYmF0Ig0KDQpyZW0gU3RhbmRpbmcgY2xvdWQgY29uc2Vu
dDogYXNrZWQgb25jZSwgb25seSB3aGlsZSBubyBjb25zZW50IGZpbGUgZXhpc3RzIHlldC4NCmlm
IG5vdCBleGlzdCAiJUFUTV9IT01FJVxjbG91ZC11cGxvYWQtYXBwcm92ZWQiICgNCiAgICBzZXQg
IkFUTV9SRVBMWT0iDQogICAgc2V0IC9QICJBVE1fUkVQTFk9TWF5IG5vcm1hbCB0cmFuc2NyaXB0
aW9ucyB1cGxvYWQgdG8gR3JvcSBmaXJzdCBhbmQgZmFsbCBiYWNrIHRvIGxvY2FsIHRyYW5zY3Jp
cHRpb24/IFt5L05dICINCiAgICBpZiAvSSAiIUFUTV9SRVBMWSEiPT0iWSIgPiIlQVRNX0hPTUUl
XGNsb3VkLXVwbG9hZC1hcHByb3ZlZCIgZWNobyBhcHByb3ZlZA0KICAgIGlmIC9JICIhQVRNX1JF
UExZISI9PSJZRVMiID4iJUFUTV9IT01FJVxjbG91ZC11cGxvYWQtYXBwcm92ZWQiIGVjaG8gYXBw
cm92ZWQNCikNCg0KcmVtIEtlZXAgYSBjb3B5IG9mIHRoZSBkcm9wIGxhdW5jaGVyIGJlc2lkZSB0
aGUgZW5naW5lOyBub3RoaW5nIGlzIHBsYWNlZCBvbiB0aGUgZGVza3RvcCBvciBpbiBhIHByb2pl
Y3QuDQppZiBleGlzdCAiJUFUTV9TS0lMTCVcc2NyaXB0c1x0cmFuc2NyaWJlLmJhdCIgKA0KICAg
IGNvcHkgL1kgIiVBVE1fU0tJTEwlXHNjcmlwdHNcdHJhbnNjcmliZS5iYXQiICIlQVRNX0hPTUUl
XCIgPm51bA0KKQ0KDQplY2hvLg0KZWNobyBbNC80XSBGZXRjaGluZyB0aGUgV2hpc3BlciB0dXJi
byBzcGVlY2ggbW9kZWwgbm93IChsYXJnZS12My10dXJibywgcm91Z2hseSAxLjVHQikuLi4NCmVj
aG8gICAgVGhpcyBvbmx5IGhhcHBlbnMgb25jZSBhbmQgdGFrZXMgYSBmZXcgbWludXRlcy4NCiIl
QVRNX1BZJSIgLWMgImltcG9ydCBmYXN0ZXJfd2hpc3BlciBhcyBmdzsgZncuV2hpc3Blck1vZGVs
KCclQVRNX01PREVMJScsIGNvbXB1dGVfdHlwZT0naW50OCcsIGRldmljZT0nY3B1Jyk7IHByaW50
KCcgICBzcGVlY2ggbW9kZWwgaXMgcmVhZHk6ICVBVE1fTU9ERUwlJykiDQppZiBlcnJvcmxldmVs
IDEgKCBlY2hvICAgIHRoZSBtb2RlbCBkaWQgbm90IGZpbmlzaCBkb3dubG9hZGluZyAtIHByb2Jh
Ymx5IHRoZSBuZXR3b3JrOyBpdCB3aWxsIGJlIGZldGNoZWQgb24gZmlyc3QgdXNlLiApDQoNCmVj
aG8uDQplY2hvIENoZWNraW5nIHRoZSBpbnN0YWxsYXRpb24uLi4NCiIlQVRNX1BZJSIgLWMgImlt
cG9ydCBhdiwgY3RyYW5zbGF0ZTIsIGZhc3Rlcl93aGlzcGVyOyBwcmludCgnICAgYXYsIGN0cmFu
c2xhdGUyIGFuZCBmYXN0ZXJfd2hpc3BlciBhbGwgaW1wb3J0JykiDQppZiBlcnJvcmxldmVsIDEg
KCBlY2hvICAgIGEgY29yZSBwYWNrYWdlIGRvZXMgbm90IGltcG9ydCAtIHRha2UgYSBzY3JlZW5z
aG90IGZvciB5b3VyIHRlYWNoZXIuICYgcGF1c2UgJiBleGl0IC9iIDEgKQ0KIiVBVE1fUFklIiAi
JUFUTV9IT01FJVxhdWRpb190b19tZF9hdXRvLnB5IiAtLWhlbHAgPm51bA0KaWYgZXJyb3JsZXZl
bCAxICggZWNobyAgICBhdWRpb190b19tZF9hdXRvLnB5IC0taGVscCBmYWlsZWQgLSB0YWtlIGEg
c2NyZWVuc2hvdCBmb3IgeW91ciB0ZWFjaGVyLiAmIHBhdXNlICYgZXhpdCAvYiAxICkNCmlmIGRl
ZmluZWQgQVRNX1RNUCBybWRpciAvUyAvUSAiJUFUTV9UTVAlIiA+bnVsIDI+bnVsDQoNCmVjaG8g
ICAgQWxsIGNoZWNrcyBwYXNzZWQuDQplY2hvLg0KZWNobyA9PT09PT09PT09PT09PT09PT09PT09
PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT0NCmVjaG8gICBEb25lLg0KZWNo
byA9PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09
PT09PT0NCmVjaG8uDQplY2hvIFR3byBwaWVjZXMgbWFrZSB1cCB0aGUgZnVsbCBzZXR1cCwgYW5k
IHlvdSBuZWVkIGJvdGg6DQplY2hvLg0KZWNobyBbMSAtIGxvY2FsIGVuZ2luZV0gRmluaXNoZWQg
anVzdCBub3cgYnkgaW5zdGFsbC5iYXQuDQplY2hvICAgIEVhc2llc3Qgd2F5IHRvIHVzZSBpdDog
ZHJhZyBhbiBhdWRpbyBvciB2aWRlbyBmaWxlIE9OVE8gdGhpcyBsYXVuY2hlciBhbmQgbGV0IGdv
Og0KZWNobyAgICAtLV4+IHNjcmlwdHNcdHJhbnNjcmliZS5iYXQNCmVjaG8gICAgRG91YmxlLWNs
aWNraW5nIHRoZSBsYXVuY2hlciBieSBpdHNlbGYgZG9lcyBub3QgY2hvb3NlIGFueSBmaWxlLg0K
ZWNobyAgICBGb3IgbWF0ZXJpYWwgdGhhdCBtdXN0IG5vdCBiZSB1cGxvYWRlZCwgcnVuIGF1ZGlv
LXRvLW1kLmJhdCAtLWxvY2FsLW9ubHkgImZpbGUiIGluc3RlYWQuDQplY2hvLg0KZWNobyBbMiAt
IHNraWxsIHNoYXJlZCBieSB0aGUgdGhyZWUgYWdlbnRzXQ0KZWNobyAgICAxLiBGb2xsb3cgTGF6
eVBhY2sgSXRlbSAxNiB0byBzZXQgdXAgdGhlIENvZGV4LCBDbGF1ZGUgYW5kIEFudGlHcmF2aXR5
IGVudHJ5IHBvaW50cy4NCmVjaG8gICAgMi4gUmVsb2FkIGV2ZXJ5IGFnZW50IHlvdSBoYXZlIGlu
c3RhbGxlZC4NCmVjaG8gICAgMy4gQ2hlY2sgdGhhdCAiYXVkaW8tdG8tbWQiIHNob3dzIHVwIGlu
IGVhY2ggYWdlbnQncyBza2lsbCBsaXN0Lg0KZWNoby4NCnBhdXNlDQpleGl0IC9iIDANCg0KcmVt
IFNldHMgQVRNX0JBU0VQWSBhbmQgQVRNX0JBU0VWRVIgdGhlIGZpcnN0IHRpbWUgYSBjYW5kaWRh
dGUgcnVucyBQeXRob24gMy45LTMuMTQgdGhhdCBpcyBub3QgdGhlDQpyZW0gTWljcm9zb2Z0IFN0
b3JlIHN0dWIgdW5kZXIgV2luZG93c0FwcHMuIEVtcHR5IG91dHB1dCBsaW5lcyBhcmUgc2tpcHBl
ZCBieSBmb3IgL2YuDQo6cHJvYmVfcHl0aG9uDQppZiBkZWZpbmVkIEFUTV9CQVNFUFkgZXhpdCAv
YiAwDQpmb3IgL2YgInVzZWJhY2txIHRva2Vucz0xIGRlbGltcz18IiAlJXYgaW4gKGAlKiAtYyAi
aW1wb3J0IHN5czsgdj1zeXMudmVyc2lvbl9pbmZvWzoyXTsgcD1zeXMuZXhlY3V0YWJsZTsgZ29v
ZD0oMyw5KSA8PSB2IDw9ICgzLDE0KSBhbmQgJ1dpbmRvd3NBcHBzJyBub3QgaW4gcDsgcHJpbnQo
Jy4nLmpvaW4obWFwKHN0ciwgdikpICsgJ3wnICsgcCBpZiBnb29kIGVsc2UgJycpIiAyXj5udWxg
KSBkbyAoDQogICAgc2V0ICJBVE1fQkFTRVBZPSUqIg0KICAgIHNldCAiQVRNX0JBU0VWRVI9JSV2
Ig0KKQ0KZXhpdCAvYiAwDQo="""
Path(sys.argv[1]).write_bytes(base64.b64decode(payload))
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_INSTALL_BAT_63EC789819

# audio-to-md/scripts/install.sh
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/install.sh")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/install.sh" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_INSTALL_SH_E076E43CB8'
#!/bin/bash
# audio-to-md 安裝器（macOS／Linux）
# 把錄音或影片轉成 Markdown 逐字稿：先試 Groq，不能用時改走本機 WhisperX（有裝 whisperx-python 時），再來 faster-whisper。
#
# 用法：打開 Terminal，打「bash」再空一格，把這個檔案拖進視窗，按 Enter。

set -e

UNPACKED=""
cleanup_unpacked() {
    if [ -n "${UNPACKED:-}" ]; then
        rm -rf "$UNPACKED"
    fi
}
trap cleanup_unpacked EXIT

INSTALL_DIR="$HOME/.codex/audio-to-md"
VENV_PY="$INSTALL_DIR/venv/bin/python3"
HERE_DIR="$(cd "$(dirname "$0")" && pwd)"
MODEL_NAME="large-v3-turbo"

# 找技能的根目錄：通常本檔就在技能的 scripts/ 裡；舊安裝包則是已解壓的腳本資料夾，或旁邊放著 skill.zip。
if [ -f "$(dirname "$HERE_DIR")/SKILL.md" ]; then
    SKILL_SRC="$(cd "$HERE_DIR/.." && pwd)"
elif [ ! -f "$HERE_DIR/skill.zip" ] && [ -f "$HERE_DIR/audio_to_md.py" ]; then
    SKILL_SRC="$HERE_DIR"
elif [ -f "$HERE_DIR/skill.zip" ]; then
    echo "📦 正在解開 skill.zip..."
    UNPACKED="$(mktemp -d "${TMPDIR:-/tmp}/audio-to-md-unpack.XXXXXX")"
    unzip -q "$HERE_DIR/skill.zip" -d "$UNPACKED"
    SKILL_SRC="$UNPACKED/skill"
else
    echo "這裡沒有 skill.zip：請先把整個安裝包完整解壓縮，再執行一次。"
    exit 1
fi

test -f "$SKILL_SRC/scripts/requirements.txt" || {
    echo "安裝包缺檔：沒有 $SKILL_SRC/scripts/requirements.txt，請重新下載完整的安裝包。"
    exit 1
}

echo ""
echo "  ──────────────────────────────────────────────"
echo "    audio-to-md 安裝程式 v1.4.0"
echo "    錄音／影片 → 逐字稿知識庫（先試 Groq，本機備援）"
echo "  ──────────────────────────────────────────────"
echo ""

# ── 第 1/4 步：Python ────────────────────────────────────────────────────
echo "🔍 第 1/4 步：尋找可用的 Python..."
KERNEL="$(uname -s 2>/dev/null || echo unknown)"
mac_release=0
if [ "$KERNEL" = "Darwin" ] && command -v sw_vers >/dev/null 2>&1; then
    mac_release="$(sw_vers -productVersion 2>/dev/null | cut -d. -f1)"
fi

older_mac() {
    [ "$KERNEL" = "Darwin" ] && [ "${mac_release:-0}" -lt 14 ] 2>/dev/null
}

PY_MINOR_CAP=14
if older_mac; then
    # macOS 14 以前的系統，onnxruntime 與 faster-whisper 的 wheel 只有 Python 3.9–3.12 比較可靠。
    PY_MINOR_CAP=12
fi

# 參數是「主版號.次版號」字串；只接受 3.9 到 PY_MINOR_CAP。
python_ok() {
    local v_major v_minor
    v_major="$(echo "$1" | cut -d. -f1)"
    v_minor="$(echo "$1" | cut -d. -f2)"
    [ "$v_major" -eq 3 ] 2>/dev/null || return 1
    [ "$v_minor" -ge 9 ] 2>/dev/null || return 1
    [ "$v_minor" -le "$PY_MINOR_CAP" ] 2>/dev/null
}

VERSION_PROBE='import sys; v = sys.version_info; print(f"{v.major}.{v.minor}")'
PY_DOWNLOAD_URL="https://www.python.org/downloads/"
# 先找最穩的 3.12，往下試到 3.9，再試較新的 3.14、3.13，最後才用沒有標版本的 python3。
PY_CANDIDATES="python3.12 python3.11 python3.10 python3.9"
PY_CANDIDATES="$PY_CANDIDATES python3.14 python3.13 python3"
PY=""
for candidate in $PY_CANDIDATES; do
    command -v "$candidate" >/dev/null 2>&1 || continue
    found_ver="$("$candidate" -c "$VERSION_PROBE" 2>/dev/null)"
    if python_ok "$found_ver"; then
        PY="$candidate"
        echo "   ✅ 使用 $candidate（Python $found_ver）"
        break
    fi
    echo "   ⏭️  $candidate 是 Python $found_ver，不在本工具支援的範圍，略過"
done

if [ -z "$PY" ]; then
    echo "   ❌ 這台電腦沒有可用的 Python"
    echo "   👉 請到 $PY_DOWNLOAD_URL 安裝 Python 3.12，裝好後重開 Terminal 再執行一次"
    if older_mac; then
        echo "   ℹ️  這台 Mac 的系統比較舊，請裝 Python 3.12；3.13 以上的 onnxruntime 在舊系統上容易裝不起來。"
    fi
    open "$PY_DOWNLOAD_URL" 2>/dev/null || true
    exit 1
fi

# ── 第 2/4 步：虛擬環境 ──────────────────────────────────────────────────
echo ""
echo "📦 第 2/4 步：準備虛擬環境..."
mkdir -p "$INSTALL_DIR"
stale_reason=""
if [ -x "$VENV_PY" ]; then
    have_ver="$("$VENV_PY" -c "$VERSION_PROBE" 2>/dev/null || echo "0.0")"
    if python_ok "$have_ver"; then
        echo "   ⏭️  虛擬環境已經存在，沿用"
    else
        stale_reason="現有虛擬環境是 Python $have_ver，版本不合"
    fi
elif [ -d "$INSTALL_DIR/venv" ]; then
    stale_reason="現有虛擬環境缺檔"
fi
if [ -n "$stale_reason" ]; then
    echo "   ⚠ ${stale_reason}，重新建立..."
    rm -rf "$INSTALL_DIR/venv"
fi
if [ ! -x "$VENV_PY" ]; then
    "$PY" -m venv "$INSTALL_DIR/venv"
    echo "   ✅ 已建立 $INSTALL_DIR/venv"
fi

# ── 第 3/4 步：套件（faster-whisper 內建 PyAV，可以直接讀影音）────────────
echo ""
echo "📥 第 3/4 步：安裝 faster-whisper 與影音解碼套件（大約 1–3 分鐘）..."
# pip 一律經由 python3 -m pip 執行：venv 搬過位置後，bin/pip 的 shebang 仍指向舊路徑，直接呼叫會失敗（2026-11-29 實測）。
"$INSTALL_DIR/venv/bin/python3" -m pip install --upgrade pip -q 2>/dev/null || true
if ! "$INSTALL_DIR/venv/bin/python3" -m pip install --upgrade -r "$SKILL_SRC/scripts/requirements.txt" -q; then
    echo "   ❌ 套件沒有裝起來。請確認用的是 Python 3.12；還是失敗就截圖給老師。"
    exit 1
fi
echo "   ✅ 套件安裝完成"

# 指令啟動器：從技能資料夾安裝時直接指向主版本的 scripts/，主版本更新後不必重裝，也不會出現兩個版本。
# 只有從 skill.zip 臨時解開安裝時（暫存資料夾最後會刪掉），才把需要的腳本複製進安裝資料夾。
ROUTER_FILES="audio_to_md_auto.py audio_to_md_groq.py audio_to_md_whisperx.py audio_to_md.py audio_to_md_split.py check_proofread.py requirements.txt"
if [ -n "$UNPACKED" ]; then
    for name in $ROUTER_FILES; do
        cp "$SKILL_SRC/scripts/$name" "$INSTALL_DIR/"
    done
    ROUTER_PATH="$INSTALL_DIR/audio_to_md_auto.py"
else
    ROUTER_PATH="$SKILL_SRC/scripts/audio_to_md_auto.py"
fi
{
    echo '#!/bin/bash'
    echo 'DIR="$HOME/.codex/audio-to-md"'
    printf 'ROUTER=%q\n' "$ROUTER_PATH"
    echo 'if [ ! -f "$ROUTER" ]; then'
    echo '    echo "找不到 audio-to-md router：${ROUTER}。請重跑全域技能 audio-to-md/scripts/install.sh。" >&2'
    echo '    exit 1'
    echo 'fi'
    echo 'exec "$DIR/venv/bin/python3" "$ROUTER" "$@"'
} > "$INSTALL_DIR/audio-to-md"
chmod +x "$INSTALL_DIR/audio-to-md"
echo "   ✅ 指令啟動器 $INSTALL_DIR/audio-to-md → $ROUTER_PATH"

# 常駐雲端同意：只在互動終端、而且還沒有同意檔時問一次。
APPROVAL_FILE="$INSTALL_DIR/cloud-upload-approved"
if [ ! -f "$APPROVAL_FILE" ] && [ -t 0 ]; then
    printf "之後的正式轉錄，可以先上傳到 Groq、失敗才改用本機轉錄嗎？[y/N] "
    read -r AUDIO_TO_MD_CLOUD_REPLY
    case "$AUDIO_TO_MD_CLOUD_REPLY" in
        y|Y|yes|YES)
            printf "approved\n" > "$APPROVAL_FILE"
            chmod 600 "$APPROVAL_FILE"
            ;;
    esac
fi

# 技能 scripts/ 裡的 Mac 拖檔啟動器要有執行權限，雙擊才打得開。
if [ -f "$SKILL_SRC/scripts/transcribe.command" ]; then
    chmod +x "$SKILL_SRC/scripts/transcribe.command"
fi

# ---- 選配：選檔視窗的拖拉功能（tkinterdnd2）-------------------------------
# 要把檔案拖進視窗，開視窗的 Python 得有 Tk（8.6 以上）並裝好 tkinterdnd2。引擎 venv 有 Tk
# 就直接裝進去；沒有（例如 Homebrew 的 Python）就另外建一個只給視窗用的 gui-venv。
# 這一步失敗只會少了拖拉，按鈕選檔照常可用，所以不讓整個安裝失敗。
[ -f "$SKILL_SRC/scripts/audio_md_gui.command" ] && chmod +x "$SKILL_SRC/scripts/audio_md_gui.command"
has_tk() { "$1" -c 'import sys, tkinter; sys.exit(0 if tkinter.TkVersion >= 8.6 else 1)' >/dev/null 2>&1; }
gui_py=""
if [ -f "$SKILL_SRC/scripts/requirements-dnd.txt" ]; then
    if has_tk "$VENV_PY"; then
        gui_py="$VENV_PY"
    elif [ -x "$INSTALL_DIR/gui-venv/bin/python3" ] && has_tk "$INSTALL_DIR/gui-venv/bin/python3"; then
        gui_py="$INSTALL_DIR/gui-venv/bin/python3"
    else
        uv_py="$(command -v uv >/dev/null 2>&1 && uv python find 3.12 2>/dev/null || true)"
        # uv's 3.12 first, then whatever newer-to-older python3.x is on PATH
        for base in "$uv_py" $(for m in 13 12 11 10; do printf 'python3.%s ' "$m"; done) python3; do
            [ -n "$base" ] || continue
            if command -v "$base" >/dev/null 2>&1 && has_tk "$base"; then
                rm -rf "$INSTALL_DIR/gui-venv"
                if "$base" -m venv "$INSTALL_DIR/gui-venv"; then
                    gui_py="$INSTALL_DIR/gui-venv/bin/python3"
                fi
                break
            fi
        done
    fi
fi
if [ -z "$gui_py" ]; then
    echo "   ⚠️  找不到帶 Tk 的 Python，選檔視窗先不裝拖拉功能（按鈕選檔照常可用）"
elif "$gui_py" -m pip install --upgrade --quiet -r "$SKILL_SRC/scripts/requirements-dnd.txt" && "$gui_py" -c 'import tkinterdnd2' >/dev/null 2>&1; then
    echo "   ✅ 選檔視窗可以直接拖拉檔案了"
else
    echo "   ⚠️  拖拉套件 tkinterdnd2 沒裝成功，選檔視窗照樣能用按鈕選檔"
fi

# 這台電腦已有三 Agent 共用的 Python 工具 loader（chezmoi 管理）時，不碰 shell profile：
# 共用指令 audio-to-md 由 python-tools 的 bin/ 提供，PATH 交給 loader 處理。
SHARED_LOADER="$HOME/.config/agent-tools/python-tools.env"
if [ -f "$SHARED_LOADER" ]; then
    echo "   ⏭️  已有共用 loader（${SHARED_LOADER}），不修改 shell profile；請直接用共用指令 audio-to-md。"
else
    profile_file=""
    for rc_candidate in "$HOME/.zshrc" "$HOME/.bash_profile" "$HOME/.bashrc"; do
        if [ -f "$rc_candidate" ]; then
            profile_file="$rc_candidate"
            break
        fi
    done
    if [ -n "$profile_file" ] && ! grep -q "audio-to-md" "$profile_file" 2>/dev/null; then
        printf '\n# audio-to-md\nexport PATH="$HOME/.codex/audio-to-md:$PATH"\n' >> "$profile_file"
    fi
fi

# ── 第 4/4 步：先把 Whisper turbo 模型下載好（約 1.5GB）──────────────────
echo ""
echo "🧠 第 4/4 步：預先下載 Whisper 的 turbo 模型（large-v3-turbo，約 1.5GB）..."
echo "   ⏳ 這一步是 audio-to-md 才有的，第一次要等幾分鐘。"
echo "      （中文固定用 turbo 當品質底線，不會換成較小的模型）"
set +e   # 下載失敗（通常是網路斷了）不讓整個安裝停下來；第一次轉錄時會自動補下載
"$VENV_PY" - "$MODEL_NAME" <<'FETCH_MODEL'
import sys

import faster_whisper

name = sys.argv[1]
faster_whisper.WhisperModel(name, compute_type="int8", device="cpu")
print("   ✅ 模型準備好了：" + name)
FETCH_MODEL
fetch_status=$?
set -e
if [ "$fetch_status" -ne 0 ]; then
    echo "   ⚠ 模型這次沒有下載完（多半是網路問題），安裝還是算完成；第一次轉錄時會自動補下載，也可以再跑一次本安裝器。"
fi

# ── 最後檢查 ─────────────────────────────────────────────────────────────
echo ""
echo "🧪 檢查安裝結果..."
"$VENV_PY" -c "import av, ctranslate2, faster_whisper; print('   核心套件都能載入')"
"$INSTALL_DIR/audio-to-md" --help >/dev/null 2>&1 && echo "   ✅ 指令啟動器可以正常執行"

echo ""
echo "  ──────────────────────────────────────────────"
echo "    🎉 安裝完成"
echo "  ──────────────────────────────────────────────"
echo "    技能本身就在三 Agent 共用的主版本裡。"
echo "    Codex／Claude／AntiGravity 的入口請照 LazyPack Item 16 確認，"
echo "    重新載入後，三個 Agent 都用同一份 Markdown 做 Phase 2。"
echo ""
echo "    最簡單的用法：到全域技能的 scripts/ 資料夾，"
echo "    雙擊 👉 transcribe.command（轉逐字稿.command），"
echo "    把錄音或影片拖進視窗按 Enter，成品會出現在原始檔旁邊。"
echo "  ──────────────────────────────────────────────"
echo ""
echo "  拿到 .md 之後交給當前 Codex、Claude 或 AntiGravity，說「請校對並完成這份逐字稿知識庫」。"
echo "  🔧 想自己下指令：$INSTALL_DIR/audio-to-md ~/Desktop/錄音.m4a"
echo "  🔒 素材不能上傳時：$INSTALL_DIR/audio-to-md --local-only ~/Desktop/錄音.m4a"
echo ""
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_INSTALL_SH_E076E43CB8

# audio-to-md/scripts/place_desktop_launcher.ps1
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/place_desktop_launcher.ps1")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/place_desktop_launcher.ps1" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_PLACE_DESKTOP_LAUNCHER_PS1_AEB4369737'
﻿# 把 transcribe.bat 複製到桌面，變成可以直接把檔案拖上去的「🎤 拖檔轉逐字稿.bat」。
# 刻意放 .bat 本體、不建 .lnk 捷徑：檔案拖到 .bat 上，Windows 才會穩定地把路徑當成 %1 傳進去；
# 拖到指向 .bat 的捷徑時，實機上常常沒帶參數（學員回報過視窗一閃就關、什麼都沒輸出）。
# 編碼提醒：Windows PowerShell 5.1 要看到 BOM 才會用 UTF-8 讀這個檔，否則下面的中文與 emoji 會變成亂碼。
# 桌面位置用 GetFolderPath('Desktop') 取得，被 OneDrive 重新導向的桌面也找得到；Copy-Item 處理 Unicode 檔名沒問題。
$ErrorActionPreference = 'Stop'
$engineDir = Join-Path $env:USERPROFILE '.audio-to-md'
$launcher  = Join-Path $engineDir 'transcribe.bat'
$iconName  = '🎤 拖檔轉逐字稿'
try {
    if (-not (Test-Path $launcher)) {
        Write-Host "   沒有 $launcher，這次不放桌面啟動器。"
        exit 0
    }
    $desk = [Environment]::GetFolderPath('Desktop')
    if (-not $desk) { $desk = Join-Path $env:USERPROFILE 'Desktop' }   # 空字串或 $null 時退回家目錄的 Desktop
    # 舊版放過不能用的 .lnk 捷徑。不清掉的話桌面會同時有 .lnk 和 .bat，隱藏副檔名時看起來一模一樣，學員容易點錯。
    $staleLink = Join-Path $desk ($iconName + '.lnk')
    if (Test-Path -LiteralPath $staleLink) {
        Remove-Item -ErrorAction SilentlyContinue -Force -LiteralPath $staleLink
        Write-Host "   （舊版的桌面捷徑 .lnk 已移除）"
    }
    $target = Join-Path $desk ($iconName + '.bat')
    Copy-Item -LiteralPath $launcher -Destination $target -Force
    Write-Host "   ✅ 桌面上已經有可以拖檔的啟動器：$iconName.bat"
} catch {
    Write-Host "   （桌面啟動器沒放成功，但不影響使用：$($_.Exception.Message)）"
    Write-Host "   一樣可以把檔案拖到：$launcher"
    exit 0
}
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_PLACE_DESKTOP_LAUNCHER_PS1_AEB4369737

# audio-to-md/scripts/requirements-dnd.txt
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/requirements-dnd.txt")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/requirements-dnd.txt" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_REQUIREMENTS_DND_TXT_2B14A4A45F'
# 選配：讓選檔視窗可以直接把檔案拖進來（tkdnd 的 Python 包裝）。
# 裝不起來只會少了拖拉，按鈕選檔照常可用；不鎖版本。
tkinterdnd2
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_REQUIREMENTS_DND_TXT_2B14A4A45F

# audio-to-md/scripts/requirements.txt
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/requirements.txt")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/requirements.txt" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_REQUIREMENTS_TXT_7A3CE58E94'
faster-whisper
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_REQUIREMENTS_TXT_7A3CE58E94

# audio-to-md/scripts/transcribe.bat
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/transcribe.bat")"
python3 - "{{SYNC_ROOT}}/skills/audio-to-md/scripts/transcribe.bat" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_TRANSCRIBE_BAT_5D0AEA4413'
import base64
from pathlib import Path
import sys
payload = """QGVjaG8gb2ZmDQpjaGNwIDY1MDAxID5udWwgMj4mMQ0KcmVtIFRoaXMgbGF1bmNoZXIgaGFzIHRv
IHN0YXkgcHVyZSBBU0NJSS4gQSB6aC1UVyBjb25zb2xlIChCaWc1LCBhIERCQ1MgY29kZXBhZ2Up
IGRlY29kZXMgdGhlDQpyZW0gLmJhdCB3aXRoIHRoZSBzeXN0ZW0gY29kZXBhZ2UsIHRoZSBtdWx0
aWJ5dGUgc2VxdWVuY2VzIHRoZW4gZGVzeW5jIGxpbmUgcGFyc2luZyBhbmQgY29tbWFuZHMNCnJl
bSBjb21lIG91dCBjaG9wcGVkIChzZXRsb2NhbCB0dXJucyBpbnRvICJ0bG9jYWwiLCBlY2hvIGlu
dG8gImhvIiBhbmQgc28gb24pLiBUaGUgQ2hpbmVzZQ0KcmVtIGd1aWRhbmNlIGlzIHByaW50ZWQg
YnkgdGhlIFB5dGhvbiBzY3JpcHRzIGluIFVURi04IGluc3RlYWQ7IHRoZSBjaGNwIDY1MDAxIGxp
bmUgYWJvdmUgZXhpc3RzDQpyZW0gb25seSBzbyB0aGF0IHRoZWlyIG91dHB1dCBzaG93cyBjb3Jy
ZWN0bHkuIERvIG5vdCBhZGQgYW55IG5vbi1BU0NJSSB0ZXh0IHRvIHRoaXMgZmlsZS4NCnNldGxv
Y2FsIEVuYWJsZUV4dGVuc2lvbnMNCnRpdGxlIGF1ZGlvLXRvLW1kIGRyb3AgbGF1bmNoZXINCg0K
c2V0ICJBVE1fSE9NRT0lVVNFUlBST0ZJTEUlXC5hdWRpby10by1tZCINCnNldCAiQVRNX1BZPSVB
VE1fSE9NRSVcdmVudlxTY3JpcHRzXHB5dGhvbi5leGUiDQpzZXQgIkFUTV9MT0c9JUFUTV9IT01F
JVxsYXN0X3J1bi5sb2ciDQo+IiVBVE1fTE9HJSIgZWNobyBbc3RhcnRdICVEQVRFJSAlVElNRSUg
Zmlyc3Q9IiV+MSIgMj5udWwNCnNldCAiTl9PSz0wIg0Kc2V0ICJOX0JBRD0wIg0KDQppZiBub3Qg
ZXhpc3QgIiVBVE1fUFklIiAoDQogICAgY2FsbCA6bm90ZSAiW2Vycm9yXSBlbmdpbmUtbWlzc2lu
ZyIgIiVBVE1fUFklIg0KICAgIGVjaG8uDQogICAgZWNobyBUaGUgbG9jYWwgZW5naW5lIGlzIG1p
c3Npbmc6ICIlQVRNX0hPTUUlIg0KICAgIGVjaG8gUnVuIGluc3RhbGwuYmF0IG9uY2UsIHRoZW4g
ZHJvcCB5b3VyIGZpbGVzIG9uIHRoaXMgbGF1bmNoZXIgYWdhaW4uDQogICAgZWNoby4NCiAgICBw
YXVzZQ0KICAgIGV4aXQgL2IgMQ0KKQ0KDQppZiAiJX4xIj09IiIgKA0KICAgID4+IiVBVE1fTE9H
JSIgZWNobyBbaW5mb10gbm8gZmlsZSBkcm9wcGVkIDI+bnVsDQogICAgZWNoby4NCiAgICBlY2hv
IFVzYWdlOiBkcm9wIG9uZSBvciBtb3JlIGF1ZGlvIG9yIHZpZGVvIGZpbGVzIG9udG8gdGhpcyAu
YmF0IGljb24gYW5kIGxldCBnby4NCiAgICBlY2hvIE9wZW5pbmcgaXQgd2l0aCBhIGRvdWJsZS1j
bGljayBoYW5kcyBpdCBubyBmaWxlIHRvIHdvcmsgb24uDQogICAgZWNoby4NCiAgICBwYXVzZQ0K
ICAgIGV4aXQgL2IgMA0KKQ0KDQo6bmV4dF9maWxlDQppZiAiJX4xIj09IiIgZ290byBzdW1tYXJ5
DQpjYWxsIDpub3RlICJbZmlsZV0iICIlfm54MSINCmVjaG8uDQplY2hvID09PT09PT09PT09PT09
PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PQ0KY2FsbCA6c2F5
ICJOb3cgdHJhbnNjcmliaW5nIiAiJX5ueDEiDQplY2hvIChUaGUgZmlyc3QgbG9jYWwgcnVuIGRv
d25sb2FkcyBhIHNwZWVjaCBtb2RlbCBvZiBhYm91dCAxLjVHQiwgc28gaXQgdGFrZXMgYSB3aGls
ZS4pDQplY2hvID09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09
PT09PT09PT09PT09PQ0KcmVtIFRoZSBmb2xkZXIgZnJvbSAlfmRwMSBhbHdheXMgZW5kcyBpbiBh
IGJhY2tzbGFzaC4gR2l2ZW4gYXMgLW8gIkM6XGRpclwiIHRoZSBmaW5hbCBcIiBjb3VudHMNCnJl
bSBhcyBhbiBlc2NhcGVkIHF1b3RlIHVuZGVyIHRoZSBXaW5kb3dzIEMgcnVudGltZSBydWxlcyBh
bmQgUHl0aG9uIGdldHMgYSBicm9rZW4gcGF0aCwgc28gdGhlDQpyZW0gbGFzdCBjaGFyYWN0ZXIg
aXMgcmVtb3ZlZCBmaXJzdC4NCnNldCAiT1VURElSPSV+ZHAxIg0KaWYgIiVPVVRESVI6fi0xJSI9
PSJcIiBzZXQgIk9VVERJUj0lT1VURElSOn4wLC0xJSINCiIlQVRNX1BZJSIgIiVBVE1fSE9NRSVc
YXVkaW9fdG9fbWRfYXV0by5weSIgIiV+MSIgLW8gIiVPVVRESVIlIg0KaWYgZXJyb3JsZXZlbCAx
ICgNCiAgICBjYWxsIDpub3RlICJbZmFpbF0iICIlfm54MSINCiAgICBjYWxsIDpzYXkgIltYXSBG
QUlMRUQiICIlfm54MSINCiAgICBzZXQgL2EgTl9CQUQrPTENCikgZWxzZSAoDQogICAgY2FsbCA6
bm90ZSAiW29rXSIgIiV+bngxIg0KICAgIGNhbGwgOnNheSAiW09LXSBmaW5pc2hlZCIgIiV+bngx
Ig0KICAgIHNldCAvYSBOX09LKz0xDQogICAgc3RhcnQgIiIgIiVPVVRESVIlIg0KKQ0Kc2hpZnQN
CmdvdG8gbmV4dF9maWxlDQoNCjpzdW1tYXJ5DQo+PiIlQVRNX0xPRyUiIGVjaG8gW2RvbmVdIERP
TkU9JU5fT0slIEZBSUw9JU5fQkFEJSAyPm51bA0KZWNoby4NCmVjaG8gLS0tLS0tLS0tLS0tLS0t
LS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tDQppZiAlTl9CQUQl
IGd0ciAwICgNCiAgICBlY2hvIEZpbmlzaGVkICVOX09LJSwgZmFpbGVkICVOX0JBRCUuIFRha2Ug
YSBzY3JlZW5zaG90IG9mIHRoaXMgd2luZG93IGZvciB5b3VyIHRlYWNoZXIuDQogICAgZWNobyBM
b2cgZmlsZTogIiVBVE1fTE9HJSINCikgZWxzZSAoDQogICAgZWNobyBFdmVyeXRoaW5nIGZpbmlz
aGVkIF4oJU5fT0slIGZpbGVeKHNeKV4pLg0KKQ0KZWNobyBFYWNoIHRyYW5zY3JpcHQgLm1kIGlz
IHdyaXR0ZW4gYmVzaWRlIGl0cyBvcmlnaW5hbCBmaWxlLg0KZWNobyBOZXh0OiBoYW5kIHRoYXQg
Lm1kIHRvIHRoZSBjdXJyZW50IENvZGV4LCBDbGF1ZGUgb3IgQW50aUdyYXZpdHkgYWdlbnQgZm9y
IFBoYXNlIDIuDQplY2hvIC0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0t
LS0tLS0tLS0tLS0tLS0tLS0tLQ0KZWNoby4NCnBhdXNlDQpleGl0IC9iIDANCg0KcmVtIC0tIHBy
aW50IGEgbGFiZWwgYW5kIGEgZmlsZSBuYW1lOyBkZWxheWVkIGV4cGFuc2lvbiBrZWVwcyBuYW1l
cyB3aXRoIHNoZWxsIG1ldGFjaGFyYWN0ZXJzIGludGFjdCAtLQ0KOnNheQ0Kc2V0bG9jYWwgRW5h
YmxlRGVsYXllZEV4cGFuc2lvbg0Kc2V0ICJzYXlfbGFiZWw9JX4xIg0Kc2V0ICJzYXlfbmFtZT0l
fjIiDQplY2hvICFzYXlfbGFiZWwhOiAhc2F5X25hbWUhDQplbmRsb2NhbA0KZ290byA6ZW9mDQoN
CnJlbSAtLSBhZGQgb25lIGxpbmUgdG8gbGFzdF9ydW4ubG9nOyBjYWxsZXJzIHF1b3RlIHRoZSBu
YW1lLCBzbyB0aGlzIGFsc28gd29ya3MgaW5zaWRlIHBhcmVudGhlc2lzZWQgYmxvY2tzIC0tDQo6
bm90ZQ0KPj4iJUFUTV9MT0clIiBlY2hvICV+MSAlfjIgMj5udWwNCmdvdG8gOmVvZg0K"""
Path(sys.argv[1]).write_bytes(base64.b64decode(payload))
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_TRANSCRIBE_BAT_5D0AEA4413

# audio-to-md/scripts/transcribe.command
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/transcribe.command")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/transcribe.command" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_TRANSCRIBE_COMMAND_738AE21A9D'
#!/bin/bash
# audio-to-md 的 Mac 拖檔啟動器：雙擊打開，把錄音或影片拖進視窗再按 Enter，就會產生逐字稿知識庫。
# 拖檔會照常駐同意檔決定要不要先上傳 Groq；不能上傳的素材別用拖檔，改在 Terminal 執行
#   audio-to-md --local-only "<檔案>"
# 也可以帶參數執行本檔（例如 transcribe.command --local-only），多出來的參數會原封不動交給 router。
#
# 依下列順序找 router，不假設安裝資料夾裡一定有複本：
#   1. 本檔所在資料夾的 audio_to_md_auto.py（在全域技能 scripts/ 裡雙擊時，用的就是主版本）
#   2. install.sh 建立的指令啟動器 ~/.codex/audio-to-md/audio-to-md（指向主版本，或解壓安裝時留下的複本）
#   3. 舊版安裝留下的 ~/.codex/audio-to-md/audio_to_md_auto.py
ENGINE_HOME="$HOME/.codex/audio-to-md"
VENV_PY="$ENGINE_HOME/venv/bin/python3"
HERE="$(cd "$(dirname "$0")" 2>/dev/null && pwd)"
LAUNCH=()

pause_window() {
    read -r -p "按 Enter 關閉視窗..." _
}

if [ -x "$VENV_PY" ] && [ -n "$HERE" ] && [ -f "$HERE/audio_to_md_auto.py" ]; then
    LAUNCH=("$VENV_PY" "$HERE/audio_to_md_auto.py")
elif [ -x "$ENGINE_HOME/audio-to-md" ]; then
    LAUNCH=("$ENGINE_HOME/audio-to-md")
elif [ -x "$VENV_PY" ] && [ -f "$ENGINE_HOME/audio_to_md_auto.py" ]; then
    LAUNCH=("$VENV_PY" "$ENGINE_HOME/audio_to_md_auto.py")
fi

if [ "${#LAUNCH[@]}" -eq 0 ]; then
    echo "找不到本機引擎：${VENV_PY} 不存在，或是旁邊沒有 audio_to_md_auto.py。"
    echo "請先到全域技能 audio-to-md/scripts/ 執行一次 install.sh，再回來用這個啟動器。"
    pause_window
    exit 1
fi

echo "=================================================="
echo "  audio-to-md｜拖進檔案，轉成逐字稿"
echo "=================================================="
echo "請把錄音或影片拖進這個視窗，再按 Enter："
read -r -e dropped

# Terminal 拖檔時，路徑可能被一對引號包住，也可能把空格、括號、&、單引號用反斜線跳脫；兩種都還原成原本的路徑。
dropped="${dropped# }"
dropped="${dropped% }"
first_ch="${dropped:0:1}"
last_ch="${dropped: -1}"
if [ "$first_ch" = '"' ] && [ "$last_ch" = '"' ]; then
    dropped="${dropped#\"}"
    dropped="${dropped%\"}"
elif [ "$first_ch" = "'" ] && [ "$last_ch" = "'" ]; then
    dropped="${dropped#\'}"
    dropped="${dropped%\'}"
else
    dropped="$(printf '%s' "$dropped" | sed -E 's/\\(.)/\1/g')"
fi

if [ -z "$dropped" ] || [ ! -f "$dropped" ]; then
    echo "收到的不是一個存在的檔案路徑。"
    pause_window
    exit 1
fi

dest_dir="$(dirname "$dropped")"
echo ""
echo "正在轉錄：$(basename "$dropped")"
echo "（先試 Groq；改走本機時，第一次要下載約 1.5GB 的語音模型，會等上幾分鐘）"
"${LAUNCH[@]}" "$dropped" -o "$dest_dir" "$@"
code=$?
echo ""
if [ "$code" -ne 0 ]; then
    echo "⚠ 這次沒有轉成功，請把這個視窗截圖給老師。"
else
    [ -n "${AUDIO_TO_MD_NO_OPEN:-}" ] || open "$dest_dir" 2>/dev/null
    echo "✅ 好了。產生的「*_逐字稿知識庫.md」就放在原始檔旁邊。"
    echo "接著把那個 .md 交給當前 Codex、Claude 或 AntiGravity，對它說："
    echo "「請校對並完成這份逐字稿知識庫（簡繁、錯字、斷句，再加上段落摘要與重點）」"
fi
echo ""
pause_window
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_TRANSCRIBE_COMMAND_738AE21A9D
chmod +x "{{SYNC_ROOT}}/skills/audio-to-md/scripts/transcribe.command"

# audio-to-md/tests/test_audio_to_md.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/tests/test_audio_to_md.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/tests/test_audio_to_md.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_TESTS_TEST_AUDIO_TO_MD_PY_C2CA3267C1'
"""audio-to-md 腳本測試：分檔、Groq 路線、router、校稿自檢、拖檔啟動器、文件旗標一致性。

不上傳、不轉錄、不下載模型：Groq 呼叫用假資料取代，啟動器用假的 venv python。
執行：python3 -m unittest discover -s tests（在 audio-to-md 資料夾裡）
"""
from __future__ import annotations

import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))

import audio_to_md_split as split  # noqa: E402
import audio_to_md_groq as groq  # noqa: E402
import audio_to_md_auto as router  # noqa: E402
import audio_to_md_whisperx as wx  # noqa: E402
import check_proofread as proof  # noqa: E402


def make_segments(minutes: int, step_sec: int = 30, logprob: float = -0.3) -> list[dict]:
    segs = []
    for start in range(0, minutes * 60, step_sec):
        segs.append({"start": float(start), "end": float(start + step_sec - 1),
                     "text": f"第{start}秒這一句話", "avg_logprob": logprob})
    return segs


class SplitTests(unittest.TestCase):
    def test_short_audio_is_not_split(self):
        segs = make_segments(20)
        do_split, minutes, parts = split.plan_parts(segs, 20 * 60, 6, 35, 18)
        self.assertFalse(do_split)
        self.assertEqual(len(parts), 1)
        self.assertEqual(len(parts[0]), len(segs))
        self.assertEqual(minutes, 18)

    def test_long_audio_splits_into_aligned_parts(self):
        segs = make_segments(50)
        do_split, minutes, parts = split.plan_parts(segs, 50 * 60, 6, 35, 18)
        self.assertTrue(do_split)
        self.assertEqual(minutes, 18)
        self.assertEqual(len(parts), 3)
        self.assertEqual(sum(len(p) for p in parts), len(segs))
        self.assertTrue(all(s["start"] < 18 * 60 for s in parts[0]))

    def test_split_min_zero_disables_splitting(self):
        segs = make_segments(90)
        do_split, _, parts = split.plan_parts(segs, 90 * 60, 6, 0, 18)
        self.assertFalse(do_split)
        self.assertEqual(len(parts), 1)

    def test_write_transcripts_writes_parts_and_guide(self):
        segs = make_segments(40)
        with tempfile.TemporaryDirectory() as tmp:
            result = split.write_transcripts(
                tmp, "demo_逐字稿知識庫", "demo_長稿校稿說明.txt", segs, 40 * 60, 6, 35, 18,
                lambda pseg, info: f"parts={len(pseg)} info={bool(info)}\n", lambda sec: f"{int(sec)}s")
            names = sorted(os.listdir(tmp))
            self.assertTrue(result["split"])
            self.assertIn("demo_逐字稿知識庫_part1of3.md", names)
            self.assertIn("demo_長稿校稿說明.txt", names)
            guide = Path(tmp, "demo_長稿校稿說明.txt").read_text(encoding="utf-8")
            self.assertIn("check_proofread.py", guide)


class GroqRouteTests(unittest.TestCase):
    def test_normalize_keeps_avg_logprob(self):
        data = {"segments": [{"start": 0, "end": 2, "text": " 你好 ", "avg_logprob": -1.2},
                             {"start": 2, "end": 3, "text": "  "}]}
        segs = groq.normalize_segments(data)
        self.assertEqual(len(segs), 1)
        self.assertEqual(segs[0]["avg_logprob"], -1.2)

    def test_scaffold_marks_low_confidence(self):
        segs = [{"start": 0.0, "end": 2.0, "text": "清楚發音", "avg_logprob": -1.5},
                {"start": 3.0, "end": 5.0, "text": "正常一句", "avg_logprob": -0.1}]
        md = groq.build_scaffold("demo", "demo.m4a", "m", "zh", 5.0, segs, 6)
        self.assertIn("**[00:00]** 🔸清楚發音", md)
        self.assertIn("**[00:03]** 正常一句", md)

    def _run_process(self, minutes: int, extra: list[str]) -> tuple[Path, dict]:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        audio = tmp / "lecture.m4a"
        audio.write_bytes(b"fake")
        data = {"duration": minutes * 60.0, "language": "zh",
                "segments": make_segments(minutes, logprob=-0.2)}
        args = groq.build_parser().parse_args([str(audio), "-o", str(tmp / "out"), *extra])
        with mock.patch.object(groq, "transcribe_groq", return_value=data), \
                redirect_stdout(io.StringIO()):
            self.assertEqual(groq.process(args), 0)
        manifest = json.loads((tmp / "out" / "lecture_groq_manifest.json").read_text(encoding="utf-8"))
        return tmp / "out", manifest

    def test_groq_long_audio_is_split_like_local_route(self):
        out, manifest = self._run_process(60, [])
        self.assertTrue(manifest["split"])
        self.assertEqual(len(manifest["parts"]), 4)
        self.assertTrue((out / "lecture_groq_逐字稿知識庫_part1of4.md").is_file())
        self.assertTrue((out / "lecture_groq_長稿校稿說明.txt").is_file())
        part = (out / "lecture_groq_逐字稿知識庫_part2of4.md").read_text(encoding="utf-8")
        self.assertIn("長稿分檔：第 2 / 4 部分", part)

    def test_groq_short_audio_stays_single_file(self):
        out, manifest = self._run_process(10, [])
        self.assertFalse(manifest["split"])
        self.assertTrue((out / "lecture_groq_逐字稿知識庫.md").is_file())

    def test_groq_split_can_be_disabled(self):
        _, manifest = self._run_process(60, ["--split-min", "0"])
        self.assertFalse(manifest["split"])


    def test_unsupported_format_is_transcoded_and_temp_removed_on_failure(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        audio = tmp / "memo.aiff"
        audio.write_bytes(b"fake")
        self.assertTrue(groq.needs_transcode(audio, 0.1))
        self.assertFalse(groq.needs_transcode(tmp / "memo.m4a", 0.1))
        self.assertTrue(groq.needs_transcode(tmp / "memo.m4a", groq.SIZE_LIMIT_MB + 1))
        made: list[Path] = []
        uploaded: list[Path] = []

        def fake_compress(src, dst):
            made.append(dst)
            dst.write_bytes(b"mp3")
            return dst

        def fake_post(path, *rest):
            uploaded.append(path)
            raise SystemExit("[ERR] Groq API 錯誤 401：bad key")

        with mock.patch.object(groq, "load_api_key", return_value="k"), \
                mock.patch.object(groq, "compress_audio", side_effect=fake_compress), \
                mock.patch.object(groq, "_post", side_effect=fake_post), \
                redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit):
                groq.transcribe_groq(audio, "m", "zh", "")
        self.assertEqual(uploaded, made, "aiff 要先轉檔，上傳的是轉好的 mp3，不是原檔")
        self.assertFalse(made[0].exists(), "上傳失敗也要刪掉暫存 mp3")

    def test_native_format_is_uploaded_as_is(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        audio = tmp / "memo.m4a"
        audio.write_bytes(b"fake")
        with mock.patch.object(groq, "load_api_key", return_value="k"), \
                mock.patch.object(groq, "compress_audio") as compress, \
                mock.patch.object(groq, "_post", return_value={"text": "x"}) as post, \
                redirect_stdout(io.StringIO()):
            self.assertEqual(groq.transcribe_groq(audio, "m", "zh", ""), {"text": "x"})
        compress.assert_not_called()
        self.assertEqual(post.call_args[0][0], audio)

    def test_blank_env_key_stops_before_upload(self):
        with mock.patch.dict(os.environ, {"GROQ_API_KEY": "   \n"}):
            with self.assertRaises(SystemExit) as ctx:
                groq.load_api_key()
        self.assertIn("[ERR]", str(ctx.exception.code))
        with mock.patch.dict(os.environ, {"GROQ_API_KEY": " k1 "}):
            self.assertEqual(groq.load_api_key(), "k1")

    def test_empty_key_file_stops_before_upload(self):
        home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, home, ignore_errors=True)
        (home / ".codex" / "secrets").mkdir(parents=True)
        (home / ".codex" / "secrets" / "groq_api_key").write_text("\n")
        env = {k: v for k, v in os.environ.items() if k != "GROQ_API_KEY"}
        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.object(groq.Path, "home", return_value=home):
            with self.assertRaises(SystemExit) as ctx:
                groq.load_api_key()
        self.assertIn("[ERR]", str(ctx.exception.code))

    def test_zero_chunk_min_does_not_crash_scaffold(self):
        segs = [{"start": 0.0, "end": 2.0, "text": "一句", "avg_logprob": -0.1}]
        self.assertIn("**[00:00]** 一句", groq.build_scaffold("d", "d.m4a", "m", "zh", 2.0, segs, 0))


def run_router(args: list[str], env_extra: dict | None = None) -> subprocess.CompletedProcess:
    home = tempfile.mkdtemp()
    try:
        env = {k: v for k, v in os.environ.items() if k != "AUDIO_TO_MD_ALLOW_CLOUD"}
        env["HOME"] = home
        env.update(env_extra or {})
        return subprocess.run([sys.executable, str(SCRIPTS / "audio_to_md_auto.py"), *args],
                              capture_output=True, text=True, env=env, timeout=60)
    finally:
        shutil.rmtree(home, ignore_errors=True)


class RouterTests(unittest.TestCase):
    def test_groq_command_receives_split_settings(self):
        result = run_router(["talk.m4a", "--allow-cloud", "--dry-run", "--split-min", "40", "--part-min", "12"])
        self.assertEqual(result.returncode, 0, result.stderr)
        groq_line = next(l for l in result.stdout.splitlines() if "audio_to_md_groq.py" in l)
        self.assertIn("--split-min 40", groq_line)
        self.assertIn("--part-min 12", groq_line)
        self.assertIn("--lowconf-threshold", groq_line)

    def test_local_only_never_routes_to_groq(self):
        result = run_router(["talk.m4a", "--local-only", "--allow-cloud", "--dry-run"],
                            {"AUDIO_TO_MD_ALLOW_CLOUD": "1"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("local-only=yes upload=no", result.stdout)
        self.assertNotIn("route=groq", result.stdout)
        self.assertNotIn("audio_to_md_groq.py", result.stdout)
        self.assertIn("skip=groq reason=local-only", result.stdout)
        self.assertIn("engine_planned=whisperx", result.stdout)

    def test_local_only_ignores_standing_approval_file(self):
        home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, home, ignore_errors=True)
        (home / ".codex" / "audio-to-md").mkdir(parents=True)
        (home / ".codex" / "audio-to-md" / "cloud-upload-approved").write_text("approved\n")
        env = {k: v for k, v in os.environ.items() if k != "AUDIO_TO_MD_ALLOW_CLOUD"}
        env["HOME"] = str(home)
        base = [sys.executable, str(SCRIPTS / "audio_to_md_auto.py"), "talk.m4a", "--dry-run"]
        with_approval = subprocess.run(base, capture_output=True, text=True, env=env, timeout=60)
        self.assertIn("route=groq", with_approval.stdout)
        local = subprocess.run(base + ["--local-only"], capture_output=True, text=True, env=env, timeout=60)
        self.assertNotIn("route=groq", local.stdout)

    def test_local_only_conflicts_with_engine_groq(self):
        result = run_router(["talk.m4a", "--local-only", "--engine", "groq", "--dry-run"])
        self.assertEqual(result.returncode, 2)

    def test_engine_faster_whisper_is_local(self):
        result = run_router(["talk.m4a", "--engine", "faster-whisper", "--allow-cloud", "--dry-run"])
        self.assertNotIn("route=groq", result.stdout)
        local_line = next(l for l in result.stdout.splitlines() if "audio_to_md.py" in l)
        self.assertIn("--split-min 35", local_line)

    def test_router_lines_come_before_child_output_when_piped(self):
        # 子程序（本機路線）會因為格式不支援而失敗，但 router 的第一行一定要是 local-only=yes upload=no。
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        bad = tmp / "notes.txt"
        bad.write_text("x")
        env = {k: v for k, v in os.environ.items() if k != "AUDIO_TO_MD_ALLOW_CLOUD"}
        env["HOME"] = str(tmp)
        env["PATH"] = "/usr/bin:/bin"   # 不要找到真的 audio-to-md-python
        result = subprocess.run([sys.executable, str(SCRIPTS / "audio_to_md_auto.py"), str(bad), "--local-only",
                                 "-o", str(tmp / "out")], capture_output=True, text=True, env=env, timeout=60)
        self.assertNotEqual(result.returncode, 0)
        lines = result.stdout.splitlines()
        self.assertEqual(lines[0], "local-only=yes upload=no", result.stdout)
        self.assertEqual(lines[1], "skip=groq reason=local-only", result.stdout)
        self.assertEqual(lines[2], "route=whisperx model=large-v3-turbo", result.stdout)
        self.assertIn("route=faster-whisper model=large-v3-turbo", result.stdout)
        self.assertNotIn("engine_used", result.stdout)

    def test_invalid_numbers_are_rejected(self):
        for flags in (["--chunk-min", "0"], ["--part-min", "0"], ["--split-min", "-1"], ["--beam-size", "0"]):
            result = run_router(["talk.m4a", "--local-only", "--dry-run", *flags])
            self.assertEqual(result.returncode, 2, flags)
        self.assertEqual(run_router(["talk.m4a", "--local-only", "--dry-run", "--split-min", "0"]).returncode, 0)

    def test_dry_run_warns_about_missing_input(self):
        result = run_router(["no-such-file.m4a", "--local-only", "--dry-run"])
        self.assertEqual(result.returncode, 0)
        self.assertIn("warning=input-missing", result.stdout)

    def test_failure_reason_uses_last_err_line(self):
        stderr = "[INFO] x\n[ERR] Groq API 錯誤 429：{\"error\": {\"message\": \"rate   limit\"}}\n"
        self.assertEqual(router.groq_failure_reason(stderr, 1),
                         'groq-exit-1: Groq API 錯誤 429：{"error": {"message": "rate limit"}}')
        self.assertEqual(router.groq_failure_reason("", 3), "groq-exit-3")
        self.assertTrue(router.groq_failure_reason("Traceback\nKeyError: 'x'\n", 1).endswith("KeyError: 'x'"))


RAW = """---
title: "demo"
segments: 4
---

# demo｜影音逐字稿知識庫

> [!danger] 鐵律

## ⏱ 00:00–06:00

> [!note] 段落摘要
> **摘要**：（當前 Agent 將填入這段的 2-3 句重點）
> **關鍵字**：（當前 Agent 將填入 4-8 個檢索關鍵字）

<!-- 原始逐字 -->

**[00:00]** 今天我们来谈谈怎么准备一场报告然后要先想清楚听众是谁

**[00:05]** 🔸然后呢就是那个结构要先讲结论再讲理由

## ⏱ 06:00–12:00

> [!note] 段落摘要
> **摘要**：（當前 Agent 將填入這段的 2-3 句重點）

**[06:01]** 第二段我们讲声音的部分要注意停顿和重音

**[06:20]** 最后提醒大家每天练习十分钟就会有进步

---

## 📌 全篇重點（當前 Agent 填）

> **3-5 個重點**：（當前 Agent 將填入）
"""

GOOD = """---
title: "demo"
segments: 4
---

# demo｜影音逐字稿知識庫

## ⏱ 00:00–06:00

> [!note] 段落摘要
> **摘要**：準備報告先想聽眾。
> **關鍵字**：報告、聽眾

**[00:00]** **講者A：** 今天我們來談談，怎麼準備一場報告？
然後要先想清楚：聽眾是誰。

**[00:05]** 🔸然後呢，就是那個結構，要先講結論，再講理由。

## ⏱ 06:00–12:00

> [!note] 段落摘要
> **摘要**：聲音要注意停頓。

**[06:01]** 第二段我們講聲音的部分，要注意停頓和重音。

**[06:20]** 最後提醒大家，每天練習十分鐘，就會有進步。

---

## 📌 全篇重點（當前 Agent 填）

> **3-5 個重點**：先想聽眾、先講結論。
"""


class ProofreadCheckTests(unittest.TestCase):
    def test_simplified_vs_traditional_is_not_a_diff_with_opencc(self):
        converter = proof._load_converter()
        if converter is None:
            self.skipTest("這個直譯器沒有 OpenCC（用 python-tools-python 跑才測得到）")
        _, lines = proof.check(RAW, GOOD, converter=converter)
        self.assertFalse([l for l in lines if l.startswith("DIFF")], "\n".join(lines))

    def test_good_proofread_passes_final(self):
        ok, lines = proof.check(RAW, GOOD, final=True)
        self.assertTrue(ok, "\n".join(lines))
        self.assertIn("RESULT=PASS", lines[-1])
        self.assertTrue(any("原稿行數 2／校稿行數 2" in l for l in lines))

    def test_missing_timestamp_fails(self):
        bad = GOOD.replace("**[06:20]** 最後提醒大家，每天練習十分鐘，就會有進步。\n", "")
        ok, lines = proof.check(RAW, bad)
        self.assertFalse(ok)
        self.assertTrue(any("少了時間戳：06:20" in l for l in lines))
        self.assertTrue(any("少於 YAML segments 4" in l for l in lines))

    def test_summarised_section_fails(self):
        bad = GOOD.replace("今天我們來談談，怎麼準備一場報告？\n然後要先想清楚：聽眾是誰。", "談報告。")
        ok, lines = proof.check(RAW, bad)
        self.assertFalse(ok)
        self.assertTrue(any("掉超過 10%" in l for l in lines))

    def test_annotations_do_not_mask_deletion(self):
        bad = GOOD.replace("今天我們來談談，怎麼準備一場報告？\n然後要先想清楚：聽眾是誰。",
                           "今天談報告。（查證：原聽寫「一二三四五六七八九十一二三四五六七八九十」→「X」）")
        ok, _ = proof.check(RAW, bad)
        self.assertFalse(ok)

    def test_placeholders_block_final_only(self):
        unfinished = GOOD.replace("**摘要**：準備報告先想聽眾。", "**摘要**：（當前 Agent 將填入這段的 2-3 句重點）")
        self.assertTrue(proof.check(RAW, unfinished)[0])
        ok, lines = proof.check(RAW, unfinished, final=True)
        self.assertFalse(ok)
        self.assertTrue(any("沒換掉" in l for l in lines))

    def test_deleted_filler_is_listed_and_strict_fails(self):
        raw = RAW.replace("🔸然后呢就是那个结构要先讲结论再讲理由", "🔸然後呢就是那個結構要先講結論再講理由")
        trimmed = GOOD.replace("🔸然後呢，就是那個結構", "🔸結構")
        ok, lines = proof.check(raw, trimmed)
        self.assertTrue(any(l.startswith("DIFF") and "刪" in l for l in lines), "\n".join(lines))
        strict_ok, _ = proof.check(raw, trimmed, strict=True)
        self.assertFalse(strict_ok)

    def test_final_requires_todo_and_quote_fields(self):
        raw = RAW.replace("> **3-5 個重點**：（當前 Agent 將填入）\n",
                          "> **3-5 個重點**：（當前 Agent 將填入）\n> **待辦或行動項**：（若有）\n> **可摘金句**：（1-3 句）\n")
        left = GOOD.replace("> **3-5 個重點**：先想聽眾、先講結論。\n",
                            "> **3-5 個重點**：先想聽眾、先講結論。\n> **待辦或行動項**：（若有）\n> **可摘金句**：（1-3 句）\n")
        ok, lines = proof.check(raw, left, final=True)
        self.assertFalse(ok, "\n".join(lines))
        self.assertTrue(any("待辦或行動項" in l and "可摘金句" in l for l in lines if l.startswith("FAIL")))
        self.assertTrue(proof.check(raw, left)[0], "沒加 --final 時不擋")
        filled = left.replace("**待辦或行動項**：（若有）", "**待辦或行動項**：無").replace(
            "**可摘金句**：（1-3 句）", "**可摘金句**：先講結論再講理由。")
        self.assertTrue(proof.check(raw, filled, final=True)[0])

    def _raw_with_todo(self):
        return RAW.replace("> **3-5 個重點**：（當前 Agent 將填入）\n",
                           "> **3-5 個重點**：（當前 Agent 將填入）\n> **待辦或行動項**：（若有）\n> **可摘金句**：（1-3 句）\n")

    def test_final_accepts_bulleted_values_on_following_lines(self):
        bulleted = GOOD.replace("> **3-5 個重點**：先想聽眾、先講結論。\n",
                                "> **3-5 個重點**：\n> - 先想聽眾\n> - 先講結論\n"
                                "> **待辦或行動項**：\n> - 每天練十分鐘\n> **可摘金句**：先講結論再講理由。\n")
        ok, lines = proof.check(self._raw_with_todo(), bulleted, final=True)
        self.assertTrue(ok, "\n".join(lines))

    def test_final_empty_field_followed_by_next_field_is_unfilled(self):
        empty = GOOD.replace("> **3-5 個重點**：先想聽眾、先講結論。\n",
                             "> **3-5 個重點**：先想聽眾。\n> **待辦或行動項**：\n> **可摘金句**：\n\n> 不相干的引言\n")
        ok, lines = proof.check(self._raw_with_todo(), empty, final=True)
        self.assertFalse(ok, "\n".join(lines))

    def test_final_catches_halfwidth_and_unspaced_placeholders(self):
        sloppy = GOOD.replace("> **3-5 個重點**：先想聽眾、先講結論。\n",
                              "> **3-5 個重點**：先想聽眾。\n> **待辦或行動項**：(若有)\n> **可摘金句**：（1-3句）\n")
        ok, lines = proof.check(self._raw_with_todo(), sloppy, final=True)
        self.assertFalse(ok, "\n".join(lines))
        self.assertTrue(any("待辦或行動項" in l and "可摘金句" in l for l in lines if l.startswith("FAIL")))
        halfwidth = GOOD.replace("**摘要**：準備報告先想聽眾。", "**摘要**：(當前Agent將填入這段的2-3句重點)")
        self.assertFalse(proof.check(RAW, halfwidth, final=True)[0])

    def test_final_fails_when_summary_fields_are_deleted(self):
        no_summary = GOOD.replace("> **摘要**：聲音要注意停頓。\n", "")
        ok, lines = proof.check(RAW, no_summary, final=True)
        self.assertFalse(ok, "\n".join(lines))
        self.assertTrue(any("「摘要」要填 2 個，只填了 1 個" in l for l in lines))
        no_points = GOOD.split("## 📌 全篇重點")[0]
        self.assertFalse(proof.check(RAW, no_points, final=True)[0])

    def test_cli_refuses_same_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "a.md")
            path.write_text(RAW, encoding="utf-8")
            self.assertEqual(proof.main([str(path), str(path)]), 2)


class LocalScaffoldTests(unittest.TestCase):
    def test_local_scaffold_survives_zero_chunk_min(self):
        try:
            import audio_to_md as local
        except Exception as exc:  # pragma: no cover
            self.skipTest(f"audio_to_md 匯入失敗：{exc}")
        segs = [{"start": 0.0, "end": 2.0, "text": "一句", "avg_logprob": -0.1}]
        self.assertIn("**[00:00]** 一句", local.build_scaffold("d", "d.m4a", "m", "zh", 2.0, segs, 0))

    def test_local_manifest_names_engine(self):
        source = (SCRIPTS / "audio_to_md.py").read_text(encoding="utf-8")
        self.assertIn('"engine": "faster-whisper"', source)
        self.assertNotIn("弱機可改 small", source)



class ScaffoldParityTests(unittest.TestCase):
    """兩條路線的骨架要帶同一套校稿規則；以前 Groq 版少了好幾條。"""

    KEY_RULES = ("一次回覆只交一段", "（查證：原「", "⚠️ 專名待查證", "沒有上網查的工具",
                 "check_proofread.py", "_校稿.md", "看這個詞在句子裡扮演什麼角色")

    def test_both_engines_share_every_rule(self):
        for engine in ("local", "groq"):
            header = split.proofread_header(engine)
            for rule in self.KEY_RULES:
                self.assertIn(rule, header, f"{engine} 少了：{rule}")
        self.assertIn("Groq", split.proofread_header("groq"))
        self.assertNotIn("上傳到 Groq", split.proofread_header("local"))
        with self.assertRaises(ValueError):
            split.proofread_header("other")

    def test_groq_scaffold_uses_shared_header(self):
        segs = [{"start": 0.0, "end": 2.0, "text": "一句", "avg_logprob": -0.1}]
        md = groq.build_scaffold("d", "d.m4a", "m", "zh", 2.0, segs, 6)
        self.assertIn(split.proofread_header("groq"), md)

    def test_local_scaffold_uses_shared_header(self):
        try:
            import audio_to_md as local
        except Exception as exc:  # pragma: no cover
            self.skipTest(f"audio_to_md 匯入失敗：{exc}")
        segs = [{"start": 0.0, "end": 2.0, "text": "一句", "avg_logprob": -0.1}]
        md = local.build_scaffold("d", "d.m4a", "m", "zh", 2.0, segs, 6)
        self.assertIn(split.proofread_header("local"), md)

    def test_groq_run_ends_with_next_step_and_done_line(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        audio = tmp / "talk.m4a"
        audio.write_bytes(b"fake")
        data = {"duration": 120.0, "language": "zh", "segments": make_segments(2)}
        args = groq.build_parser().parse_args([str(audio), "-o", str(tmp / "out")])
        buf = io.StringIO()
        with mock.patch.object(groq, "transcribe_groq", return_value=data), redirect_stdout(buf):
            self.assertEqual(groq.process(args), 0)
        out = buf.getvalue()
        self.assertIn("Phase 2", out)
        self.assertIn("[DONE] Phase 1 done.", out.strip().splitlines()[-1])

    def test_router_accepts_older_flags(self):
        result = run_router(["talk.m4a", "--local-only", "--dry-run", "--auto", "--model", "large-v3"])
        self.assertEqual(result.returncode, 0, result.stderr)
        local_line = next(l for l in result.stdout.splitlines() if "audio_to_md_whisperx.py" in l)
        self.assertIn("--model large-v3", local_line)


class LauncherTests(unittest.TestCase):
    def _home_with_fake_python(self, tmp: Path) -> Path:
        venv_bin = tmp / "home" / ".codex" / "audio-to-md" / "venv" / "bin"
        venv_bin.mkdir(parents=True)
        fake = venv_bin / "python3"
        fake.write_text('#!/bin/bash\nprintf "%s\\n" "$@" > "$HOME/argv.log"\nexit 0\n')
        fake.chmod(0o755)
        return tmp / "home"

    def _run(self, command: Path, home: Path, media: Path, *args: str) -> subprocess.CompletedProcess:
        env = {**os.environ, "HOME": str(home), "AUDIO_TO_MD_NO_OPEN": "1"}
        return subprocess.run(["/bin/bash", str(command), *args], input=f"{media}\n\n", capture_output=True,
                              text=True, env=env, timeout=30)

    def test_uses_router_next_to_the_command(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        home = self._home_with_fake_python(tmp)
        skill_scripts = tmp / "skill" / "scripts"
        skill_scripts.mkdir(parents=True)
        shutil.copy(SCRIPTS / "transcribe.command", skill_scripts / "transcribe.command")
        (skill_scripts / "audio_to_md_auto.py").write_text("# router\n")
        media = tmp / "talk.m4a"
        media.write_bytes(b"x")
        result = self._run(skill_scripts / "transcribe.command", home, media, "--local-only")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        argv = (home / "argv.log").read_text().splitlines()
        self.assertEqual(os.path.realpath(argv[0]), os.path.realpath(skill_scripts / "audio_to_md_auto.py"))
        self.assertIn(str(media), argv)
        self.assertEqual(argv[-1], "--local-only")

    def test_falls_back_to_installed_launcher(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        home = self._home_with_fake_python(tmp)
        launcher = home / ".codex" / "audio-to-md" / "audio-to-md"
        launcher.write_text('#!/bin/bash\nprintf "%s\\n" launcher "$@" > "$HOME/argv.log"\n')
        launcher.chmod(0o755)
        project = tmp / "project" / "200_Reference" / "scripts"
        project.mkdir(parents=True)
        shutil.copy(SCRIPTS / "transcribe.command", project / "transcribe.command")
        media = tmp / "talk.m4a"
        media.write_bytes(b"x")
        result = self._run(project / "transcribe.command", home, media)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual((home / "argv.log").read_text().splitlines()[0], "launcher")

    def test_reports_missing_engine(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        (tmp / "home").mkdir()
        lone = tmp / "lone"
        lone.mkdir()
        shutil.copy(SCRIPTS / "transcribe.command", lone / "transcribe.command")
        result = self._run(lone / "transcribe.command", tmp / "home", tmp / "none.m4a")
        self.assertEqual(result.returncode, 1)
        self.assertIn("找不到本機引擎", result.stdout)

    def test_shell_scripts_parse_and_command_is_executable(self):
        for name in ("install.sh", "transcribe.command"):
            subprocess.run(["/bin/bash", "-n", str(SCRIPTS / name)], check=True)
        self.assertTrue(os.access(SCRIPTS / "transcribe.command", os.X_OK))
        install = (SCRIPTS / "install.sh").read_text(encoding="utf-8")
        self.assertIn("audio_to_md_split.py", install)
        self.assertIn("audio_to_md_split.py", (SCRIPTS / "install.bat").read_text(encoding="utf-8"))


class DocumentationTests(unittest.TestCase):
    def setUp(self):
        self.skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")

    def test_every_documented_router_flag_is_accepted(self):
        parser = router.build_parser()
        known = {opt for action in parser._actions for opt in action.option_strings}
        rows = [line for line in self.skill.splitlines() if line.startswith("| `--")]
        self.assertGreater(len(rows), 4)
        for row in rows:
            flag = re.match(r"\| `(--[a-z-]+)", row).group(1)
            self.assertIn(flag, known, f"SKILL.md 旗標表寫了 router 不接受的 {flag}")

    def test_local_only_route_is_documented(self):
        self.assertIn("--local-only", self.skill)
        self.assertIn("--engine faster-whisper", self.skill)
        self.assertIn("check_proofread.py", self.skill)

    def test_usage_guide_does_not_allow_merging_timestamp_lines(self):
        guide = (SKILL / "references" / "usage-guide.md").read_text(encoding="utf-8")
        self.assertNotIn("整併成通順段落", guide)
        self.assertIn("不合併", guide)

    def test_no_dangling_doc_vlm_pointer(self):
        self.assertNotIn("doc-vlm-to-md", self.skill)


class InstallerPipTests(unittest.TestCase):
    """A moved venv keeps a working python3 but bin/pip's shebang points at the old place (exit 126)."""

    def test_installer_runs_pip_through_python(self):
        text = (SCRIPTS / "install.sh").read_text(encoding="utf-8")
        self.assertNotRegex(text, r'venv/bin/pip"\s')
        self.assertIn('venv/bin/python3" -m pip install --upgrade -r', text)

    def test_installer_runs_with_moved_venv(self):
        """Run the pip step of install.sh against a venv whose bin/pip has a dead shebang."""
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        venv_bin = tmp / "venv" / "bin"
        venv_bin.mkdir(parents=True)
        (venv_bin / "pip").write_text("#!/nonexistent/python3\n", encoding="utf-8")
        (venv_bin / "pip").chmod(0o755)
        log = tmp / "calls.txt"
        fake = venv_bin / "python3"
        fake.write_text(f'#!/bin/bash\necho "$@" >> "{log}"\n', encoding="utf-8")
        fake.chmod(0o755)
        text = (SCRIPTS / "install.sh").read_text(encoding="utf-8")
        start = text.index('"$INSTALL_DIR/venv/bin/python3" -m pip install --upgrade pip')
        end = text.index("fi", text.index("if ! ", start)) + 2
        snippet = "set -e\n" + text[start:end] + "\necho DONE\n"
        out = subprocess.run(["bash", "-c", snippet], capture_output=True, text=True,
                             env={**os.environ, "INSTALL_DIR": str(tmp), "SKILL_SRC": str(SKILL)})
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("DONE", out.stdout)
        self.assertIn("-m pip install --upgrade -r", log.read_text(encoding="utf-8"))



class ScaffoldContractTests(unittest.TestCase):
    """骨架格式是 Phase 2 與 check_proofread.py 的介面：欄位、標題與佔位字一個都不能走樣。"""

    SEGS = [{"start": 0.4, "end": 2.0, "text": " 開場白 ", "avg_logprob": -1.2},
            {"start": 400.0, "end": 402.0, "text": "第二段", "avg_logprob": None}]

    def _local(self):
        try:
            import audio_to_md as local
        except Exception as exc:  # pragma: no cover
            self.skipTest(f"audio_to_md 匯入失敗：{exc}")
        return local

    def test_frontmatter_keys_and_model_prefix(self):
        for module, prefix in ((self._local(), "faster-whisper"), (groq, "groq")):
            md = module.build_scaffold("my_talk", "my talk.m4a", "M1", "zh", 402.0, self.SEGS, 6)
            head = md.split("\n---\n\n", 1)[0].splitlines()
            keys = [line.split(":", 1)[0] for line in head[1:]]
            self.assertEqual(keys, ["title", "source", "type", "model", "language", "duration",
                                    "segments", "generated_at", "lang_out"])
            self.assertIn('title: "my talk"', head)
            self.assertIn(f"model: {prefix} / M1", head)
            self.assertIn('duration: "06:42"', head)
            self.assertIn("segments: 2", head)
            self.assertIn("# my talk｜影音逐字稿知識庫", md)

    def test_sections_placeholders_and_closing_fields(self):
        md = groq.build_scaffold("d", "d.m4a", "m", "zh", 402.0, self.SEGS, 6)
        self.assertEqual(md.count("\n## ⏱ "), 2)
        self.assertIn("## ⏱ 00:00–06:00", md)
        self.assertIn("## ⏱ 06:00–06:42", md)
        self.assertEqual(md.count("> **摘要**：（當前 Agent 將填入這段的 2-3 句重點）"), 2)
        self.assertEqual(md.count("> **關鍵字**：（當前 Agent 將填入 4-8 個檢索關鍵字）"), 2)
        self.assertTrue(md.endswith("> **3-5 個重點**：（當前 Agent 將填入）\n> **待辦或行動項**：（若有）\n"
                                    "> **可摘金句**：（1-3 句）\n"))
        self.assertIn("**[00:00]** 🔸 開場白 \n", md, "Groq 路線不去頭尾空白")
        self.assertIn("**[06:40]** 第二段\n", md, "沒有分數的片段不加 🔸")

    def test_local_route_trims_text_and_uses_its_own_comment(self):
        md = self._local().build_scaffold("d", "d.m4a", "m", "zh", 402.0, self.SEGS, 6)
        self.assertIn("**[00:00]** 🔸開場白\n", md)
        self.assertIn("每個 **[時間戳]** 行獨立保留 -->", md)
        self.assertIn("禁止刪句或跨時間戳搬移文字 -->", groq.build_scaffold("d", "d.m4a", "m", "zh", 402.0,
                                                                     self.SEGS, 6))

    def test_hour_long_recordings_use_hh_mm_ss(self):
        segs = [{"start": 3725.0, "end": 3730.0, "text": "後段", "avg_logprob": -0.1}]
        md = groq.build_scaffold("d", "d.m4a", "m", "zh", 3730.0, segs, 6)
        self.assertIn("**[01:02:05]** 後段", md)
        self.assertIn("## ⏱ 01:00:00–01:02:10", md)

    def test_part_banner(self):
        info = {"idx": 2, "total": 3, "start": "18:00", "end": "35:59", "guide": "x_長稿校稿說明.txt"}
        md = groq.build_scaffold("d", "d.m4a", "m", "zh", 3000.0, self.SEGS, 6, part_info=info)
        self.assertIn("長稿分檔：第 2 / 3 部分（18:00–35:59）", md)
        self.assertIn("做法見 `x_長稿校稿說明.txt`", md)

    def test_low_confidence_threshold_is_strict(self):
        segs = [{"start": 0.0, "end": 1.0, "text": "剛好門檻", "avg_logprob": -0.8},
                {"start": 1.0, "end": 2.0, "text": "低一點", "avg_logprob": -0.81}]
        md = groq.build_scaffold("d", "d.m4a", "m", "zh", 2.0, segs, 6)
        self.assertIn("**[00:00]** 剛好門檻\n", md)
        self.assertIn("**[00:01]** 🔸低一點\n", md)


class SharedHelperTests(unittest.TestCase):
    def test_fmt_ts(self):
        self.assertEqual(split.fmt_ts(3725.9, False), "02:05")
        self.assertEqual(split.fmt_ts(3725.9, True), "01:02:05")
        self.assertEqual(split.fmt_ts(59.99, False), "00:59")

    def test_safe_stem(self):
        self.assertEqual(split.safe_stem("/a/My Talk (final).m4a"), "My_Talk_final")
        self.assertEqual(split.safe_stem("/a/會議 2026-11-30.mp4"), "會議_2026-11-30")
        self.assertEqual(split.safe_stem("/a/###.m4a"), "audio")

    def test_part_length_rounds_to_section_multiples(self):
        segs = make_segments(60)
        self.assertEqual(split.plan_parts(segs, 3600, 7, 35, 20)[1], 21)
        self.assertEqual(split.plan_parts(segs, 3600, 6, 35, 0)[1], 6)
        self.assertEqual(split.plan_parts(segs, 3600, 0, 35, 18)[1], 18)

    def test_guide_lists_parts_in_order_with_steps(self):
        guide = split.build_guide(2995.0, [("a_part1of2.md", 10, "00:00", "17:59"),
                                           ("a_part2of2.md", 8, "18:00", "49:55")])
        self.assertIn("約 50 分鐘", guide)
        self.assertLess(guide.index("a_part1of2.md　（00:00–17:59）"), guide.index("a_part2of2.md　（18:00–49:55）"))
        self.assertIn("RESULT=PASS", guide)
        self.assertIn("--final", guide)
        self.assertTrue(guide.endswith("\n"))

    def test_announce_done_ends_with_done_line(self):
        buf = io.StringIO()
        outcome = {"split": False, "part_minutes": 18, "written": [("x.md", 3, "00:00", "01:00")], "guide": None}
        with redirect_stdout(buf):
            split.announce_done("headline", "01:00", "zh", 3, 0, outcome, "/tmp/out", extras=("extra line",))
        lines = buf.getvalue().splitlines()
        self.assertEqual(lines[-1], "[DONE] Phase 1 done. output dir: /tmp/out")
        self.assertIn("extra line", lines)
        self.assertTrue(any("/tmp/out/x.md" in line for line in lines))


class LocalProcessTests(unittest.TestCase):
    def test_process_with_fake_engine_writes_scaffold_and_manifest(self):
        try:
            import audio_to_md as local
        except Exception as exc:  # pragma: no cover
            self.skipTest(f"audio_to_md 匯入失敗：{exc}")
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        media = tmp / "Talk One.mp4"
        media.write_bytes(b"x")
        info = SimpleNamespace(language="zh", duration=40 * 60.0)
        buf = io.StringIO()
        with mock.patch.object(local, "HAS_FW", True), \
                mock.patch.object(local, "transcribe", return_value=(make_segments(40), info)), \
                redirect_stdout(buf):
            self.assertEqual(local.process(str(media), str(tmp / "out"), "large-v3-turbo", "auto",
                                           "cpu", "int8", 5, 6), 0)
        manifest = json.loads((tmp / "out" / "Talk_One_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(list(manifest), ["source", "kind", "engine", "model", "language", "duration_sec",
                                          "segments", "split", "parts", "generated_at"])
        self.assertEqual((manifest["kind"], manifest["engine"], manifest["split"]), ("影片", "faster-whisper", True))
        self.assertTrue((tmp / "out" / "Talk_One_長稿校稿說明.txt").is_file())
        self.assertTrue(buf.getvalue().strip().splitlines()[-1].startswith("[DONE] Phase 1 done. output dir:"))

    def test_process_rejects_unsupported_input(self):
        try:
            import audio_to_md as local
        except Exception as exc:  # pragma: no cover
            self.skipTest(f"audio_to_md 匯入失敗：{exc}")
        with tempfile.TemporaryDirectory() as tmp:
            note = Path(tmp, "a.txt")
            note.write_text("x")
            with redirect_stdout(io.StringIO()):
                self.assertEqual(local.process(str(note), tmp, "m", "auto", "cpu", "int8", 5, 6), 1)
                self.assertEqual(local.process(str(Path(tmp, "none.m4a")), tmp, "m", "auto", "cpu", "int8", 5, 6), 1)


class LauncherPathTests(LauncherTests):
    """拖檔路徑可能帶引號或反斜線跳脫，啟動器要還原成真正的檔名。"""

    def _argv_for(self, typed: str, media: Path, home: Path, command: Path) -> list[str]:
        env = {**os.environ, "HOME": str(home), "AUDIO_TO_MD_NO_OPEN": "1"}
        result = subprocess.run(["/bin/bash", str(command)], input=f"{typed}\n\n", capture_output=True,
                                text=True, env=env, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return (home / "argv.log").read_text().splitlines()

    def test_quoted_and_escaped_paths(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        home = self._home_with_fake_python(tmp)
        scripts = tmp / "skill" / "scripts"
        scripts.mkdir(parents=True)
        shutil.copy(SCRIPTS / "transcribe.command", scripts / "transcribe.command")
        (scripts / "audio_to_md_auto.py").write_text("# router\n")
        media = tmp / "my talk (1).m4a"
        media.write_bytes(b"x")
        escaped = str(media).replace(" ", "\\ ").replace("(", "\\(").replace(")", "\\)")
        for typed in (f'"{media}"', f"'{media}'", escaped, f" {media} "):
            argv = self._argv_for(typed, media, home, scripts / "transcribe.command")
            self.assertEqual(argv[1], str(media), typed)
            self.assertEqual(argv[2:4], ["-o", str(tmp)], typed)

    def test_missing_file_is_reported(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        home = self._home_with_fake_python(tmp)
        scripts = tmp / "skill" / "scripts"
        scripts.mkdir(parents=True)
        shutil.copy(SCRIPTS / "transcribe.command", scripts / "transcribe.command")
        (scripts / "audio_to_md_auto.py").write_text("# router\n")
        result = self._run(scripts / "transcribe.command", home, tmp / "nope.m4a")
        self.assertEqual(result.returncode, 1)
        self.assertFalse((home / "argv.log").exists())


class WindowsScriptTests(unittest.TestCase):
    def test_batch_files_stay_pure_ascii(self):
        for name in ("install.bat", "transcribe.bat"):
            data = (SCRIPTS / name).read_bytes()
            self.assertTrue(all(byte < 128 for byte in data), f"{name} 含有非 ASCII 位元組")

    def test_drop_launcher_keeps_its_contract(self):
        text = (SCRIPTS / "transcribe.bat").read_text(encoding="ascii")
        for needle in ("last_run.log", "audio_to_md_auto.py", "%~dp1", ":~0,-1%", "shift", "EnableDelayedExpansion"):
            self.assertIn(needle, text)

    def test_installer_copies_every_runtime_script(self):
        text = (SCRIPTS / "install.bat").read_text(encoding="ascii")
        for name in ("audio_to_md.py", "audio_to_md_groq.py", "audio_to_md_whisperx.py", "audio_to_md_auto.py",
                     "audio_to_md_split.py", "check_proofread.py", "requirements.txt", "transcribe.bat"):
            self.assertIn(name, text)



class PickerWindowTests(unittest.TestCase):
    """audio_md_gui.py plans router commands; the window itself is not opened here."""

    def setUp(self):
        import audio_md_gui
        self.gui = audio_md_gui

    def test_plan_keeps_local_only_and_cloud_choices_apart(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        talk, notes = tmp / "talk.m4a", tmp / "notes.txt"
        talk.write_bytes(b"x")
        notes.write_text("x", encoding="utf-8")
        local, skipped = self.gui.plan_jobs([talk, notes], self.gui.Options(local_only=True, allow_cloud_once=True), "PY")
        self.assertIn("--local-only", local[0].argv)
        self.assertNotIn("--allow-cloud", local[0].argv)  # local-only always wins
        self.assertEqual(len(skipped), 1)
        cloud, _ = self.gui.plan_jobs([talk], self.gui.Options(allow_cloud_once=True, language="zh",
                                                               out_dir=str(tmp / "out")), "PY")
        self.assertIn("--allow-cloud", cloud[0].argv)
        self.assertEqual(cloud[0].argv[cloud[0].argv.index("--language") + 1], "zh")
        self.assertEqual(cloud[0].result_dir, tmp / "out")
        plain, _ = self.gui.plan_jobs([talk], self.gui.Options(), "PY")
        self.assertFalse({"--local-only", "--allow-cloud", "--language"} & set(plain[0].argv))
        self.assertEqual(plain[0].result_dir, tmp)

    def test_folder_adds_only_top_level_media(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        (tmp / "b.mp4").write_bytes(b"x")
        (tmp / "a.wav").write_bytes(b"x")
        (tmp / ".hidden.mp3").write_bytes(b"x")
        (tmp / "readme.md").write_text("x", encoding="utf-8")
        (tmp / "sub").mkdir()
        (tmp / "sub" / "c.mp3").write_bytes(b"x")
        self.assertEqual([p.name for p in self.gui.media_in(tmp)], ["a.wav", "b.mp4"])

    def test_consent_follows_the_same_files_as_the_router(self):
        home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, home, ignore_errors=True)
        env = {k: v for k, v in os.environ.items() if k != "AUDIO_TO_MD_ALLOW_CLOUD"}
        env["HOME"] = str(home)
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertFalse(self.gui.cloud_consent())
            consent = home / ".codex" / "audio-to-md" / "cloud-upload-approved"
            consent.parent.mkdir(parents=True)
            consent.write_text("approved", encoding="utf-8")
            self.assertTrue(self.gui.cloud_consent())

    def test_run_jobs_streams_router_output(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        talk = tmp / "talk.m4a"
        talk.write_bytes(b"x")
        jobs, _ = self.gui.plan_jobs([talk], self.gui.Options(local_only=True), sys.executable)
        jobs[0].argv.append("--dry-run")  # never transcribe or upload in a unit test
        seen = []
        outcome = self.gui.run_jobs(jobs, seen.append)
        self.assertEqual(outcome[0][1], 0)
        self.assertTrue(any("local-only=yes upload=no" in line for line in seen))

    def test_launchers(self):
        bat = (SCRIPTS / "audio_md_gui.bat").read_bytes()
        self.assertTrue(all(byte < 128 for byte in bat), "the .bat must stay pure ASCII")
        command = SCRIPTS / "audio_md_gui.command"
        self.assertTrue(os.access(command, os.X_OK))
        self.assertEqual(subprocess.run(["bash", "-n", str(command)]).returncode, 0)

    def test_drag_and_drop_is_an_optional_install_step(self):
        requirement = (SCRIPTS / "requirements-dnd.txt").read_text(encoding="utf-8")
        self.assertIn("tkinterdnd2", requirement)
        self.assertNotRegex(requirement, r"tkinterdnd2\s*[=<>~]")
        shell = (SCRIPTS / "install.sh").read_text(encoding="utf-8")
        self.assertIn("requirements-dnd.txt", shell)
        self.assertIn("gui-venv", shell)
        batch = (SCRIPTS / "install.bat").read_bytes()
        self.assertIn(b"requirements-dnd.txt", batch)
        self.assertTrue(all(byte < 128 for byte in batch))
        launcher = (SCRIPTS / "audio_md_gui.command").read_text(encoding="utf-8")
        self.assertLess(launcher.index("gui-venv"), launcher.index("/venv/bin/python3"))
        self.assertIn("import tkinter, tkinterdnd2", launcher)


class WhisperXRouteTests(unittest.TestCase):
    """2026-12-15 起：Groq → WhisperX → faster-whisper；多人講者（--speakers on）直接 WhisperX。"""

    def route(self, flags, results=None, approved=True):
        results = results or {}
        calls = []

        def fake(command, dry_run, capture_stderr=False):
            name = Path(command[1]).name
            calls.append(command)
            code = results.get(name, 0)
            code = code.pop(0) if isinstance(code, list) else code
            return code, ("[ERR] Groq API 錯誤 429" if name == "audio_to_md_groq.py" and code else "")

        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        (tmp / "talk.m4a").write_bytes(b"fake")
        buf = io.StringIO()
        with mock.patch.object(router, "run_command", side_effect=fake), \
             mock.patch.object(router, "cloud_is_approved", return_value=approved), redirect_stdout(buf):
            code = router.main([str(tmp / "talk.m4a"), *flags])
        return code, buf.getvalue(), [Path(c[1]).name for c in calls], calls

    def test_groq_failure_goes_to_whisperx(self):
        code, out, scripts, _ = self.route([], {"audio_to_md_groq.py": 1})
        self.assertEqual(code, 0)
        self.assertIn("fallback=whisperx reason=groq-exit-1: Groq API 錯誤 429", out)
        self.assertIn("engine_used=whisperx", out)
        self.assertEqual(scripts, ["audio_to_md_groq.py", "audio_to_md_whisperx.py"])

    def test_whisperx_failure_goes_to_faster_whisper(self):
        code, out, scripts, _ = self.route([], {"audio_to_md_groq.py": 1, "audio_to_md_whisperx.py": 3})
        self.assertEqual(code, 0)
        self.assertIn("fallback=faster-whisper reason=whisperx-runtime-missing", out)
        self.assertEqual(scripts, ["audio_to_md_groq.py", "audio_to_md_whisperx.py", "audio_to_md.py"])

    def test_speakers_on_skips_groq_and_has_no_fallback(self):
        code, out, scripts, calls = self.route(["--speakers", "on"])
        self.assertEqual(code, 0)
        self.assertEqual(scripts, ["audio_to_md_whisperx.py"])
        self.assertIn("--speakers on", " ".join(calls[0]))
        code, _, scripts, _ = self.route(["--speakers", "on"], {"audio_to_md_whisperx.py": 6})
        self.assertEqual(code, 6)
        self.assertEqual(scripts, ["audio_to_md_whisperx.py"])

    def test_speakers_auto_single_speaker_continues_normal_route(self):
        code, out, scripts, calls = self.route(["--speakers", "auto"], {"audio_to_md_whisperx.py": [10, 0]})
        self.assertEqual(code, 0)
        self.assertEqual(scripts, ["audio_to_md_whisperx.py", "audio_to_md_groq.py"])
        self.assertIn("engine_used=groq", out)
        code, out, scripts, _ = self.route(["--speakers", "auto"])
        self.assertEqual(scripts, ["audio_to_md_whisperx.py"])
        self.assertIn("engine_used=whisperx", out)

    def test_missing_whisperx_script_counts_as_runtime_missing(self):
        with mock.patch.object(router, "WHISPERX_SCRIPT", Path("/no/such/audio_to_md_whisperx.py")):
            code, out, scripts, _ = self.route([], {"audio_to_md_groq.py": 1})
        self.assertEqual(code, 0)
        self.assertIn("fallback=faster-whisper reason=whisperx-runtime-missing", out)
        self.assertNotIn("audio_to_md_whisperx.py", scripts)

    def test_installers_copy_the_whisperx_script(self):
        for name in ("install.sh", "install.bat"):
            self.assertIn("audio_to_md_whisperx.py", (SCRIPTS / name).read_text(encoding="utf-8"), name)

    def test_speakers_need_whisperx(self):
        code, _, scripts, _ = self.route(["--speakers", "on", "--engine", "faster-whisper"])
        self.assertEqual(code, 2)
        self.assertEqual(scripts, [])


class WhisperXScaffoldTests(unittest.TestCase):
    def payload(self):
        rows = [("大", 0.0, 0.3, "S0"), ("家", 0.3, 0.6, "S0"), ("好", 0.6, 0.9, "S0"), ("。", 0.9, 0.9, "S0"),
                ("謝", 1.2, 1.5, "S1"), ("謝", 1.5, 1.8, "S1"), ("。", 1.8, 1.8, "S1")]
        return {"language": "zh", "speaker_labels": {"S0": "說話者 A", "S1": "說話者 B"},
                "segments": [{"start": 0.0, "end": 1.8, "text": "大家好。謝謝。", "avg_logprob": -1.2}],
                "words": [{"word": w, "start": s, "end": e, "speaker": who} for w, s, e, who in rows]}

    def test_lines_split_at_sentence_end_and_speaker_change(self):
        lines = wx.label_lines(wx.lines_from_words(self.payload()), self.payload()["speaker_labels"])
        self.assertEqual([line["text"] for line in lines], ["**說話者 A**：大家好。", "**說話者 B**：謝謝。"])
        self.assertEqual(lines[1]["start"], 1.2)
        self.assertEqual(lines[0]["avg_logprob"], -1.2)

    def test_whisperx_scaffold_keeps_the_shared_contract(self):
        lines = wx.label_lines(wx.lines_from_words(self.payload()), self.payload()["speaker_labels"])
        md = split.render_scaffold("whisperx", "talk", "talk.m4a", "large-v3-turbo", "zh", 1.8, lines, 6)
        self.assertIn("model: whisperx / large-v3-turbo", md)
        self.assertIn("**[00:00]** 🔸**說話者 A**：大家好。", md)
        self.assertIn("說話者代號跟著原來那一行", md)

    def test_main_speaker_count_matches_shared_router(self):
        turns = [{"start": 0, "end": 500, "speaker": "A"}, {"start": 500, "end": 505, "speaker": "B"}]
        self.assertEqual(wx.main_speaker_count(turns), 1)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_AUDIO_TO_MD_TESTS_TEST_AUDIO_TO_MD_PY_C2CA3267C1

test -f "{{SYNC_ROOT}}/skills/audio-to-md/SKILL.md" && echo "audio-to-md installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->

## 驗證

```bash
test -f "{{SYNC_ROOT}}/skills/audio-to-md/SKILL.md"
test -f "{{SYNC_ROOT}}/skills/audio-to-md/references/usage-guide.md"
test -f "{{SYNC_ROOT}}/skills/audio-to-md/references/execution-notes.md"
test -f "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md.py"
test -f "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_groq.py"
python3 -m py_compile "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_groq.py"
```

本機引擎驗證：

```bash
{{CODEX_HOME}}/audio-to-md/audio-to-md --help
```
