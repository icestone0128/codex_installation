# 37-Voice-Reply-Skill-安裝

> 用途：在 macOS 建立三 Agent 共用語音回覆技能。執行前先確認女聲或男聲。一般回覆從 Edge-TTS 開始，雲端失敗時改用 Mac 本機的 Apple 神經語音（男 Chenghan、女 Shufen），女聲最後再以 macOS `say` 備援；旁白與克隆聲音各有自己的引擎順序，見下方〈性別與優先順序〉。Fish Audio Drama 3（雲端，或自架的本機伺服器）只在明確指定時使用，不進自動路線。
>
> 來源轉換：參考 `mathruffian-dot/agent-speak-skill` 的 Edge-TTS 概念，但不直接沿用 Windows PowerShell / WPF / WMPlayer / SAPI 實作。

## 這份文件會安裝什麼

- 全域 skill：`{{SYNC_ROOT}}/skills/voice-reply`
- 專用 runtime：`{{CODEX_HOME}}/voice-reply/.venv`
- 指令 wrapper：`{{CODEX_HOME}}/python-tools/bin/voice-reply`
- Edge-TTS wrapper：`{{CODEX_HOME}}/python-tools/bin/edge-tts`
- Breeze Blue 設定工具：`{{CODEX_HOME}}/python-tools/bin/breeze-voice`（存 key、查額度、建立克隆 profile）
- Fish Audio 設定工具：`{{CODEX_HOME}}/python-tools/bin/fish-voice`（存 key、查 API 額度、列出官方中文聲音並下載試聽、選定男女聲、把本人同意的錄音建成私人克隆聲音）
- Drama 3 本機伺服器工具：`{{CODEX_HOME}}/python-tools/bin/drama3-local`（檢查 GPU 主機能不能跑、印出伺服器安裝指令、登記參考聲音、確認伺服器）。它只檢查和印指令，不會下載權重或安裝伺服器
- Python 套件：`elevenlabs`、`edge-tts`、`breeze-blue`
- macOS 本機聲音：Apple 神經語音（經 `osascript` 合成，腳本 `scripts/macos_voice.js`）、系統內建 `say` / `afplay`

## 性別與優先順序

```text
一般回覆（預設）
  女：Edge-TTS HsiaoChen → 本機 Apple 神經語音 Shufen（系統設定顯示「聲音2」）→ macOS say（Meijia）
  男：Edge-TTS YunJhe → 本機 Apple 神經語音 Chenghan（系統設定顯示「聲音1」）→ 停止並報錯（不換成女聲）

旁白、角色台詞（--use narration）
  Ming 3.0 → BreezyVoice → Fish Audio（選好的男女聲）→ Breeze Blue 公開聲音
  → ElevenLabs（停下來問使用者）→ Edge-TTS → 本機聲音

克隆（--breeze-profile <name>，本人同意才用）
  Ming → BreezyVoice → Fish Audio 雲端克隆（profile 有 fish_voice_id 才用）→ Breeze Blue 雲端克隆
  → 本機 VoxCPM2（Item 32，profile 需設 local_clone_consent）→ 停止並回報錯誤（不換成別人的聲音）

只在指定時使用（不影響上面的路線）：
--engine fish / breeze   → 從那個雲端引擎開始念，失敗改走 Edge → 本機聲音
--engine drama3          → Fish Audio Drama 3 雲端（試聽選定的男女聲）→ 拿掉表演指示 → Edge → 本機聲音
--engine drama3 --drama3-backend local
                         → 自架的 Drama 3 伺服器 → 拿掉表演指示 → 本機聲音（不退到任何雲端引擎）
```

- Ming、BreezyVoice、VoxCPM2 只在 `engines.json` 打開的電腦才跑，沒打開就跳過。
- Fish Audio 要有 key，而且用 `fish-voice pick` 選好男女聲；沒設定就跳過。預設用不收費的 `s3-pro-free`：Fish 官方說明它是給測試、原型與開發用，有合理使用限制；正式或營利用途請改付費的 `s3-pro`（在 `engines.json` 寫 `"fish": {"model": "s3-pro"}`，要先儲值 API 額度）。不想用這一站就寫 `"fish": {"enabled": false}`。
- Breeze Blue 的 Free 方案註冊時送一次性額度，之後的每日額度要本人登入網站手動領取，用完就往下一個引擎走。
- 這幾個雲端引擎都會上傳文字，機密文字一律用 `--engine say --voice-gender female|male`。

## 先填變數

| 變數 | 說明 | 範例 |
|---|---|---|
| `{{CODEX_HOME}}` | Codex 設定資料夾 | `{{HOME}}/.codex` |
| `{{LOCAL_BIN}}` | 可選的本機 CLI 目錄 | `{{CODEX_HOME}}/python-tools/bin` |
| `{{VOICE_REPLY_ELEVENLABS_VOICE_ID}}` | ElevenLabs 預設 voice ID（Anna Su - Casual, Friendly and Bright） | `9lHjugDhwqoxA5MhX0az` |
| `{{VOICE_REPLY_ELEVENLABS_MODEL}}` | ElevenLabs 預設模型 | `eleven_multilingual_v2` |
| `{{VOICE_REPLY_EDGE_VOICE}}` | 明確覆寫 Edge-TTS profile；未設定時女聲用 HsiaoChen、男聲用 YunJhe | `zh-TW-YunJheNeural` |
| `{{VOICE_REPLY_MACOS_MALE_VOICE}}` / `{{VOICE_REPLY_MACOS_FEMALE_VOICE}}` | 覆寫本機神經語音（系統語音識別碼）；未設定時男聲 Chenghan、女聲 Shufen | `com.apple.ttsbundle.gryphon-neural_Chenghan_zh-TW_premium` |
| `{{VOICE_REPLY_SAY_VOICE}}` | 強制改用 macOS `say` 的這個聲音（略過神經語音）；未設定時只有女聲備援與未指定性別會用 `say`，聲音是 Meijia | `Meijia` |
| `{{VOICE_REPLY_BREEZE_FEMALE_VOICE_ID}}` / `{{VOICE_REPLY_BREEZE_MALE_VOICE_ID}}` | 覆寫 Breeze Blue 公開聲音；用 `voice-reply --list-breeze-voices` 挑 | `voc_m9kcqkupqpfr` |
| `{{VOICE_REPLY_DRAMA3_LOCAL_URL}}` | 自架 Drama 3 伺服器的網址（選用）；也可用 `--drama3-url` 或 `drama3-local voice --url` 寫進設定 | `http://127.0.0.1:8091` |
| `{{VOICE_REPLY_PROFILES_DIR}}` | 私人聲音 profile 資料夾；每個 `<name>/breeze_voice.json` 記 `voice_id`、`gender` 與 `local_clone_consent` | `{{CODEX_HOME}}/voxcpm2-voice-cloner/voices` |

## 前置需求

- macOS
- Python 3.10 以上（`breeze-blue` 的需求；安裝器會自動尋找）
- `ffplay` 或 `mpv`，用於 Edge-TTS 串流播放；若沒有，仍可用整檔模式或本機聲音。
- 本機神經語音：中文（台灣）的「聲音1」（男，Chenghan）與「聲音2」（女，Shufen），在系統設定的輔助使用語音裡下載。沒裝「聲音1」時，男聲路線在雲端失敗後會停下來報錯。`say` 叫不到這兩個聲音（會默默改用預設聲音），所以 voice-reply 用 `osascript` 合成；實測合成時語音與 Siri 相關程序沒有任何網路連線。
- 網路連線；ElevenLabs、Fish Audio、Breeze Blue 與 Edge-TTS 都是雲端服務。
- ElevenLabs key 存在 `{{CODEX_HOME}}/secrets/elevenlabs_api_key`；敏感內容請改用 `--engine say --voice-gender female|male`（只用該性別的本機聲音，不上傳；不帶性別會變成女聲 Meijia）。
- 選用：Breeze Blue key（https://breezeblue.ai/app/developer/api-keys 建立）存在 `{{CODEX_HOME}}/secrets/breeze_api_key`，權限 600。沒有 key 時 Breeze 路線自動改走 Edge-TTS。
- 選用：Fish Audio API key 存在 `{{CODEX_HOME}}/secrets/fish_audio_api_key`，權限 600。API 額度要另外儲值，網頁版每月送的額度 API 不能用。沒有 key 時旁白路線跳過 Fish Audio；沒有 key 或額度時，`--engine drama3` 改走 Edge-TTS。
- 選用：自架 Drama 3 伺服器要另一台 NVIDIA 主機（Linux 或 WSL2），Mac 跑不動；見下方〈Fish Audio Drama 3 設定〉第 4 節。
- 私人克隆聲音需要本人明確同意；voice ID 只放在本機 profile 檔，不寫進 skill、repo 或 LazyPack。

## 安裝

把下方「內建 Skill 完整安裝內容」整段存成 shell script 執行，或交給 Codex 在本機執行。若直接在 shell 執行，請先依 README 設定 `CODEX_HOME`。

安裝完成後測試：

```bash
{{CODEX_HOME}}/python-tools/bin/voice-reply --dry-run "缺少性別測試"
{{CODEX_HOME}}/python-tools/bin/voice-reply --voice-gender female --dry-run "女聲路由測試"
{{CODEX_HOME}}/python-tools/bin/voice-reply --voice-gender male --dry-run "男聲路由測試"
VOICE_REPLY_ELEVENLABS_KEY_FILE=/tmp/missing-elevenlabs-key \
  {{CODEX_HOME}}/python-tools/bin/voice-reply --voice-gender female --dry-run --out /tmp/edge-fallback.mp3 "女聲 Edge 備援測試"
VOICE_REPLY_ELEVENLABS_KEY_FILE=/tmp/missing-elevenlabs-key \
  {{CODEX_HOME}}/python-tools/bin/voice-reply --voice-gender female --no-fallback --dry-run "只用 ElevenLabs 測試"
python3 "{{SYNC_ROOT}}/skills/voice-reply/scripts/tests/test_voice_reply.py"
{{CODEX_HOME}}/python-tools/bin/voice-reply --engine edge --voice-gender female --dry-run "HsiaoChen 女聲測試"
{{CODEX_HOME}}/python-tools/bin/voice-reply --engine edge --voice-gender male --dry-run "YunJhe 男聲測試"
{{CODEX_HOME}}/python-tools/bin/edge-tts --list-voices
{{CODEX_HOME}}/python-tools/bin/voice-reply --list-macos-voices
{{CODEX_HOME}}/python-tools/bin/voice-reply --engine say --voice-gender male --dry-run "男聲本機測試"
{{CODEX_HOME}}/python-tools/bin/voice-reply --engine say --voice-gender female --dry-run "女聲本機測試"
{{CODEX_HOME}}/python-tools/bin/voice-reply --engine breeze --voice-gender female --dry-run "Breeze 公開女聲測試"
{{CODEX_HOME}}/python-tools/bin/voice-reply --list-breeze-voices --voice-gender male
```

預期結果：

- 第一行（沒給性別）：exit 2。
- 帶 `--no-fallback` 的那一行：`stop=no-fallback reason=elevenlabs-key-missing`、exit 1。
- `test_voice_reply.py`：離線單元測試，不呼叫任何 TTS 服務。
- `--engine say` 的兩行：男聲 `mode=macos-neural voice=Chenghan`，女聲 `mode=macos-neural voice=Shufen`。
- 最後一行 `--list-breeze-voices`：需要 Breeze key。

真實播放測試：

```bash
{{CODEX_HOME}}/python-tools/bin/voice-reply --voice-gender female "女聲語音回覆已安裝完成。"
{{CODEX_HOME}}/python-tools/bin/voice-reply --voice-gender male "男聲語音回覆已安裝完成。"
```

`--out` 只存檔、不播放，ElevenLabs、Breeze、Edge、本機神經語音、say 每條路線都一樣；要邊存邊聽，存好後自己用 `afplay` 播。

## 定期更新

`{{CODEX_HOME}}/voice-reply/.venv` 是獨立 venv，Homebrew、npm、uv 都不會更新它。微軟會拒絕過舊的 edge-tts（HTTP 403），這時每一句 Edge 都會默默改用本機聲音。重新執行安裝內容裡的 `install_voice_reply.sh` 就會把 edge-tts、elevenlabs、breeze-blue 升到最新版；建議每週跑一次，例如加進 [[58-Weekly-Update-Check-Skill-安裝]] 設定檔的 `EXTRA_INSTALLERS`：

```bash
EXTRA_INSTALLERS=(
  "voice-reply 的 TTS venv|bash \"{{SYNC_ROOT}}/skills/voice-reply/scripts/install_voice_reply.sh\""
)
```

注意：[[34-Python-Tools-全域工具包安裝]] 的安裝器也會寫 `{{CODEX_HOME}}/python-tools/bin/edge-tts`。兩個都裝時，把 voice-reply 排在 Item 34 前面，`edge-tts` 指令才不會每週換一次 venv。

Edge 失敗時，回報的原因會附上 `edge-tts=<版本>`；遇到 403 還會附上升級指令。

ElevenLabs 失敗時，原因寫成 `elevenlabs-failed:<HTTP 狀態碼>:<錯誤代碼>:<說明>`，API key 一樣遮成 `[redacted]`。常見的 `402:paid_plan_required` 是免費方案不能透過 API 使用 library voice（Anna Su 就是），被擋下時不扣額度；要用 Anna Su 得改付費方案或加值 API 額度（錯誤說明會列出選項），不然就從 `--engine edge` 開始。原因裡沒有狀態碼（例如 `elevenlabs-failed:ConnectError:...`）表示請求沒送到 ElevenLabs；在 Codex 裡多半是沙盒擋了網路，用提高權限重跑。

想知道某個引擎為什麼失敗、又不想聽到換過的聲音時，加 `--no-fallback`：只跑起點引擎（Edge 串流失敗仍會改用整檔再試一次，聲音不變），失敗就印出 `stop=no-fallback reason=...` 並以 exit 1 結束。Codex、Claude、AntiGravity 都用同一個參數。

## Breeze Blue 設定（選用）

不設定也能用：沒有 key 時，`--engine breeze` 會自動改走 Edge-TTS，`--breeze-profile` 會改走本機 VoxCPM2。要跟作者一樣使用 Breeze 公開聲音與自己的雲端克隆，照下面做。

### 1. 註冊與建立 API key（本人操作）

1. 用**平常使用的瀏覽器**打開 https://breezeblue.ai/app/developer/api-keys ，用 Google 或 Email 註冊登入。註冊、同意條款與 OAuth 授權請本人點選，不交給 Agent。
2. 按「+ Create API key」，名稱填 `voice-reply`，按「Copy API key」，再按「Done」。完整 key 只顯示這一次。

注意：
- 不要在 Agent App 內建的瀏覽器窗格裡複製 key，它的複製可能到不了系統剪貼簿。
- 不要讓 Agent 在新 key 視窗開著時截圖；key 一旦出現在截圖或對話裡，就要刪掉重建。

### 2. 存 key（不會顯示在畫面上）

複製 key 之後執行：

```bash
{{CODEX_HOME}}/python-tools/bin/breeze-voice save-key --from-clipboard
```

它只接受 `brz_` 開頭的字串，存到 `{{CODEX_HOME}}/secrets/breeze_api_key`（權限 600），然後清空剪貼簿。也可以在互動式終端機執行 `breeze-voice save-key`，貼上時不會顯示。

### 3. 確認額度

```bash
{{CODEX_HOME}}/python-tools/bin/breeze-voice balance
```

Free 方案：
- 註冊贈送的額度是一次性的。
- 每日額度要本人登入 https://breezeblue.ai/app/home ，在「Daily Reward」按「Claim now」才會入帳（標準 +100，加入官方 Discord +400），不領就沒有。
- 不要寫程式自動領取。
- 計費：中文字每字算 2 單位、其他字元 1 單位，10 單位 = 1 credit；列出聲音與查額度不花 credit；建立克隆 100 credits。

### 4. 試聽公開聲音

```bash
{{CODEX_HOME}}/python-tools/bin/voice-reply --list-breeze-voices --voice-gender female
{{CODEX_HOME}}/python-tools/bin/voice-reply --engine breeze --voice-gender female "Breeze 女聲測試"
{{CODEX_HOME}}/python-tools/bin/voice-reply --engine breeze --voice-gender male "Breeze 男聲測試"
```

skill 內建的預設是女「海島晨語」`voc_m9kcqkupqpfr`、男「海島長街」`voc_eanawfjdngmt`。想換成別的聲音，設 `VOICE_REPLY_BREEZE_FEMALE_VOICE_ID`／`VOICE_REPLY_BREEZE_MALE_VOICE_ID`。

### 5. 建立自己的雲端克隆（選用，100 credits）

只能克隆**你自己**或已取得本人授權的聲音。

準備錄音：
- 單一說話者、沒有背景音樂或雜音。
- WAV 或 MP3，3 秒以上、5 MB 以下；Breeze 只取前 60 秒。

```bash
{{CODEX_HOME}}/python-tools/bin/breeze-voice clone --name <你的名字> --audio /path/to/my_voice.wav \
  --gender male --consent --local-clone-consent --dry-run
{{CODEX_HOME}}/python-tools/bin/breeze-voice clone --name <你的名字> --audio /path/to/my_voice.wav \
  --gender male --consent --local-clone-consent
{{CODEX_HOME}}/python-tools/bin/voice-reply --breeze-profile <你的名字> "這是我的克隆聲音測試"
```

它會把私人 voice ID 寫進 `{{CODEX_HOME}}/voxcpm2-voice-cloner/voices/<你的名字>/breeze_voice.json`（可用 `VOICE_REPLY_PROFILES_DIR` 改位置）。這個 ID 屬於你個人，不要 commit 到任何 repo。

### 6. 本機克隆備援（選用）

額度用完或 Breeze 失敗時，`--breeze-profile` 會改用本機 VoxCPM2。要啟用這條備援：

1. 先照 [[32-VoxCPM2-Voice-Cloner-Skill-安裝]] 安裝 VoxCPM2。
2. 用**同一個名字**匯入同一段錄音與逐字稿：

```bash
{{CODEX_HOME}}/voxcpm2-voice-cloner/.venv/bin/python {{SYNC_ROOT}}/skills/voxcpm2-voice-cloner/scripts/voice_cloner.py \
  import-voice --voice <你的名字> --audio /path/to/my_voice.wav --prompt-file /path/to/transcript.txt --consent
```

3. 建立克隆時要加 `--local-clone-consent`（第 5 步已加）。

本機備援預設用 CPU、步數 4，在 8 GB 記憶體的 MacBook Air 上一句話約 18 分鐘（其中載入模型約 7 分鐘）；GPU（MPS）模式在同一台會記憶體不足。可用 `VOICE_REPLY_VOXCPM2_DEVICE`、`VOICE_REPLY_VOXCPM2_STEPS` 調整。

## Fish Audio Drama 3 設定（選用）

Drama 3 是 Fish Audio 的語音模型，可以在台詞裡用括號寫表演指示（例如 `[語氣溫柔，帶點笑意]`），也支援多角色對白。它**只在使用者點名時才用**，不進任何自動路線（自動路線裡的 Fish Audio 是另一個模型 S3，兩者共用同一把 key 和選好的男女聲）。有兩種用法：

| | 雲端（`--engine drama3`） | 本機伺服器（`--engine drama3 --drama3-backend local`） |
| :-- | :-- | :-- |
| 在哪裡算 | Fish Audio 的伺服器 | 你自己的 NVIDIA 主機 |
| 花費 | 照字元付費，API 額度要先儲值 | 不付費，但要有夠大的顯示卡 |
| 文字會不會離開電腦 | 會；Fish Audio 條款允許拿上傳內容訓練模型，只送本來就能公開的文字 | 伺服器就在這台電腦（`127.0.0.1`）時不會；在區網、SSH 轉接到別台或租用的雲端 GPU，就等於上傳到那台機器 |
| 失敗時 | 拿掉表演指示，改走 Edge → 本機聲音 | 拿掉表演指示，只退回本機聲音，不碰任何雲端 |

### 1. 雲端：金鑰與額度（本人操作）

1. 用**平常使用的瀏覽器**打開 https://fish.audio/app/developers ，註冊登入並建立 API key。註冊、同意條款與付款請本人操作，不交給 Agent。
2. 複製 key（`sk-fish-` 開頭）後存起來，畫面上不會顯示：

```bash
{{CODEX_HOME}}/python-tools/bin/fish-voice save-key --from-clipboard
{{CODEX_HOME}}/python-tools/bin/fish-voice balance
```

`balance` 不花錢，會同時列出 API 額度與網頁額度。**網頁版每月送的額度 API 不能用**：API 額度是 0 時，Fish 回 HTTP 402，要到同一頁的 Billing 另外儲值。

### 2. 雲端：選聲音

Drama 3 沒有預設聲音，男女聲都要自己聽過再選：

```bash
{{CODEX_HOME}}/python-tools/bin/fish-voice voices --gender female --samples ~/Downloads/fish-samples
{{CODEX_HOME}}/python-tools/bin/fish-voice pick --gender female --name <聲音名稱的一部分>
{{CODEX_HOME}}/python-tools/bin/voice-reply --engine drama3 --voice-gender female "[語氣溫柔，帶點笑意] Drama 3 女聲測試"
```

第一行（`voices --samples`）下載官方試聽檔，不需要 key、不花錢。

預設只列 Fish Audio 自己發布的聲音（使用者上傳的公開聲音常是真人的克隆）。選定的聲音存在 `{{CODEX_HOME}}/voice-reply/drama3_voices.json`，不要 commit。model 標頭寫錯時 Fish 不會報錯，而是改用付費的 `s3-pro` 並照它計費，所以不要自行改 `VOICE_REPLY_DRAMA3_MODEL`。

### 3. 雲端：本人的克隆聲音（選用）

先有 Breeze Blue 的克隆 profile（見上方 Breeze Blue 設定），再把本人的錄音上傳成 Fish Audio 的私人聲音。需要本人明確同意：Fish Audio 條款允許拿上傳的錄音訓練模型。

```bash
{{CODEX_HOME}}/python-tools/bin/fish-voice clone --name <profile 名稱> --audio <本人錄音.wav> --text-file <一字不差的逐字稿.txt> --consent
{{CODEX_HOME}}/python-tools/bin/voice-reply --breeze-profile <profile 名稱> --clone-engine fish "測試我的聲音"
```

錄音至少 10 秒、只有一個人說話；用本人原始錄音，不用合成的試聽檔。先加 `--dry-run` 可以只看會送什麼、不上傳。

### 4. 本機伺服器（選用，要 NVIDIA）

官方需求（2026-10-23 讀 fish-speech、SGLang-Omni 文件與 Hugging Face 模型頁）：

| | 官方 FP8（`fishaudio/drama-3`） | 官方 int4（`fishaudio/drama-3-int4`） |
| :-- | :-- | :-- |
| 伺服器 | fish-speech 官方 API 伺服器（Docker） | SGLang-Omni |
| 顯示記憶體 | 48 GB 以上 | 權重佔約 21 GB；官方沒寫最低需求，這裡以 32 GB 級顯卡為下限，未實測 |
| 顯示卡 | 只支援 NVIDIA | NVIDIA，運算能力 8.0 以上（RTX 30 系列以上） |
| 下載量 | 約 42 GB | 約 24 GB |
| 系統 | Linux 或 WSL2 | Linux |

macOS、CPU、AMD 都跑不動（Mac 只有社群做的非官方版本，不在這個流程內）。

在 GPU 主機上照順序做：

```bash
drama3-local check
drama3-local plan
drama3-local ping --url http://127.0.0.1:8091
```

`check` 先檢查，不夠就停在這裡、不要下載權重（exit 3）；`plan` 印出適合這台的安裝與啟動指令，照著做；`ping` 確認回應的真的是 Drama 3。

GPU 主機沒有裝 voice-reply 也能檢查：`ssh <gpu-host> 'python3 - check' < {{SYNC_ROOT}}/skills/voice-reply/scripts/drama3_local.py`。

伺服器預設用 port 8091：上游預設的 8000 會和 [[02-Codex-MCP-Essentials]] 的 Google Workspace MCP 撞在一起。伺服器只綁 `127.0.0.1`；從 Mac 連另一台主機時用 `ssh -N -L 8091:127.0.0.1:8091 <gpu-host>`。一定要開放到網路上時，啟動 fish-speech 加 `--api-key`，並把同一把 key 存成 `{{CODEX_HOME}}/secrets/fish_local_api_key`（權限 600）。

本機伺服器沒有聲音庫，男女聲各要一段參考錄音（同一個人、60 秒以內）和它的逐字稿：

```bash
drama3-local voice --gender female --audio ref.wav --text-file ref.txt --name <顯示名稱> --consent --url http://127.0.0.1:8091 --server fish-speech
voice-reply --engine drama3 --drama3-backend local --voice-gender female "本機 Drama 3 測試"
```

參考錄音只能用本人、已同意這種用途的人，或設計出來的聲音；Drama 3 的授權禁止未經同意模仿可辨識的真人。

授權（Fish Audio Community License v1.0）：研究與非商用免費；本人與關係企業年營收低於 US$500,000 時可免費商用；拿 Drama 3 對外提供語音、克隆或推論服務要另外向 Fish Audio 取得授權；不得移除輸出的浮水印。

完整說明（硬體、兩種伺服器、隱私判斷、上游已知限制）在 skill 的 `references/drama3-local.md`。

### 三 Agent adapter

- 共用步驟：Codex、Claude、AntiGravity 都用同一組 `fish-voice`、`drama3-local`、`voice-reply` 指令，輸出相同（`mode=drama3-file` 或 `mode=drama3-local-file`）。
- Codex adapter：沙盒可能擋下 `api.fish.audio`、`127.0.0.1:8091`、`ssh` 或 Docker。看到 `drama3-failed:URLError` 或 `drama3-local-failed:URLError` 時，用提高權限重跑同一個指令，不要接受退回的聲音。
- Claude adapter：直接執行；儲值、下載權重、`docker run` 都要先經使用者同意。
- AntiGravity adapter：直接執行，規則同 Claude。
- 驗證：雲端 `fish-voice balance` 有額度、`voice-reply` 輸出 `mode=drama3-file`；本機 `drama3-local check` exit 0、`ping` 回 `ok`、`voice-reply` 輸出 `mode=drama3-local-file`。

### 作者電腦的驗證（2026-10-23，Apple Silicon、8 GB）

- 這台 Mac 跑不動本機版：`drama3-local check` 回報沒有 CUDA、沒有 NVIDIA 顯卡，`verdict=stop`、exit 3，沒有下載任何權重。
- 模擬硬體：48 GB 顯卡選官方 FP8＋fish-speech，32 GB 顯卡選 int4＋SGLang-Omni，24 GB 顯卡停下。
- 用假伺服器（不含模型）測過兩種伺服器的完整流程：fish-speech 先上傳參考聲音再只送 ID，SGLang-Omni 每次附上參考錄音；兩者都回 `host=loopback`。伺服器沒開時改走本機聲音，訊息是 `cloud=skipped`。
- 雲端：金鑰存好並用查餘額驗證；API 額度 0，還沒實際合成。
- **尚未做**：沒有在真的 NVIDIA 主機上跑過伺服器。

## 隱私邊界

- ElevenLabs、Breeze Blue、Fish Audio 與 Edge-TTS 都會把文字送到雲端；一般非敏感文字依使用者選定的女聲或男聲 route 執行。
- Fish Audio 條款允許拿上傳內容訓練模型：`--engine drama3`（雲端）只送本來就能公開的文字。
- 自架 Drama 3 伺服器只有在同一台電腦（`127.0.0.1`）時文字才不離開；失敗時只退回本機聲音，不碰任何雲端引擎。
- Breeze Blue 私人克隆聲音是真人的聲音：只唸本人會說的內容，不用於冒充或對外誤導。
- macOS `say` 是離線備援，不上傳文字，但自然度較低。
- 不要用本技能唸出 API key、token、密碼、個資或敏感私密內容；敏感文字如需語音，請明確指定 `--engine say --voice-gender female|male`。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`voice-reply`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- voice-reply ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "voice-reply：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "voice-reply：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/voice-reply"
lazypack_backup=""
lazypack_shipped='SKILL.md
agents/openai.yaml
references/drama3-local.md
references/source-adaptation.md
scripts/breeze_voice.py
scripts/delivery_limits.py
scripts/drama3_local.py
scripts/fish_voice.py
scripts/install_voice_reply.sh
scripts/macos_voice.js
scripts/spoken_text.py
scripts/tests/test_clone_path.py
scripts/tests/test_spoken_text.py
scripts/tests/test_verify_voice_delivery.py
scripts/tests/test_voice_reply.py
scripts/verify_voice_delivery.py
scripts/voice_reply.py'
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
    printf '%s\n' "voice-reply：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/voice-reply.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "voice-reply：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/voice-reply.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "voice-reply：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "voice-reply：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "voice-reply：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/voice-reply"
# voice-reply/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-reply/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/voice-reply/SKILL.md" <<'AGENT_LAZYPACK_VOICE_REPLY_SKILL_MD_0E95F5A366'
---
name: voice-reply
description: "觸發：用語音回覆、念出來、朗讀、語音摘要、TTS 旁白。先確認男聲或女聲再合成，不預設性別。"
metadata:
  short-description: Ask female or male, then use the matching TTS route
  version: "0.9.8"
  last-updated: "2027-01-02"
---

# Voice Reply

Use this skill when the user wants a short answer, conclusion, summary, or script read aloud on macOS.

This is the shared TTS entrypoint for Codex, Claude, and AntiGravity. Before
running TTS, ask whether the user wants a female or male voice unless the
request already states the gender. Do not synthesize with an unspecified
gender.

Routes and engine order have one master: `{{SYNC_ROOT}}/knowledge/聲音生成路由.md`
(installed by LazyPack Item 09). This skill implements it; do not copy the order
here. The flags that pick each route, and behaviour only this script defines:

- Reply (default, `--use reply`). `--engine fish`, `elevenlabs` or `breeze` starts
  a reply there on request.
- Narration (`--use narration`, used by every video skill for voice-over). The GPU
  engines run only where `engines.json` switches them on (see GPU Engines below);
  reaching ElevenLabs stops with exit 3 (see ElevenLabs Step below). Fish Audio is
  tried right before Breeze Blue where it is set up (see Fish Audio Step below).
- Cloned voice (`--breeze-profile <name>`); never falls back to a different
  person's voice. `VOICE_REPLY_BREEZE_PROFILE` does the same for one job only; never put
  it in a shell profile, or every reply would speak in that person's voice without the
  user naming it. `--engine fish` or `breeze` starts the chain at that cloud clone;
  the Fish clone needs a `fish_voice_id` in the profile and is skipped without one. With
  `--engine say` or `--engine drama3 --drama3-backend local` the text must stay on
  this machine: the chain skips the Fish Audio and Breeze Blue cloud clones, takes `--clone-engine`
  as a usage error, and runs a GPU runner only when `engines.json` marks it
  `"local": true`. With nothing local on, it stops with
  `stop=local-only-clone cloud=skipped` plus a `how=` hint for switching VoxCPM2 on.
- Local-only profile (2026-12-07): a `breeze_voice.json` with no `voice_id` but with
  `"gender": "female|male"` and `"local_clone_consent": true` (written by
  `voxcpm2-voice-cloner`'s `voice_cloner.py mark-local`) never reaches a cloud
  clone: it takes the same local chain (Ming -> BreezyVoice -> VoxCPM2 -> stop,
  `skip=fish-clone,breeze-clone reason=local-only-profile`). Every cloud engine with such a profile
  is a usage error (`breeze-profile-local-only`, exit 2): `--clone-engine fish|elevenlabs`
  and `--engine fish|breeze|elevenlabs|edge|drama3` (cloud Drama 3), even when the file also
  holds a Fish or ElevenLabs voice ID. Using a cloud clone needs a cloud clone of that
  voice made first and the user's separate confirmation. A file without `voice_id` that
  lacks either key stops with `breeze-profile-missing-voice-id` (exit 2); it never turns
  into a general TTS voice or someone else's clone. `gender` is read with case and
  surrounding spaces ignored (`" Female "` is female; 女／女性 and 男／男性 are read too); any
  other value counts as no gender.
- Gender of a cloned voice (every profile, cloud or local-only): it is the speaker's own,
  so the profile decides. Without `--voice-gender` the profile's gender is used; a
  `--voice-gender` that contradicts it stops with exit 2 and
  `breeze-profile-gender-conflict:<name> profile gender=<g> but --voice-gender <g>`.
  Only a profile with no usable `gender` takes the flag.
- One named clone service (only when the user names it): `--clone-engine fish` or
  `--clone-engine elevenlabs` speaks only with the `fish_voice_id` / `elevenlabs_voice_id`
  stored in the profile's `breeze_voice.json` (the user creates that clone in the
  service first; ElevenLabs cloning needs a paid plan). A failure stops; nothing
  else is tried.
- Fish Audio Drama 3 (opt-in only): `--engine drama3` speaks with the female or
  male voice the user picked, then falls back to the matching Edge-TTS voice
  and the on-device voice. Before the fallback it strips Drama 3 markup
  (`[directions]`, `<whisper>` style tags) so Edge does not read it aloud.
  Use it only when the user names Drama 3; it is another model than the Fish step's.
- Drama 3 on your own machine (opt-in only): `--engine drama3 --drama3-backend
  local` sends the request to a self-hosted Drama 3 server instead of
  api.fish.audio, or, on a 48GB+ Apple Silicon Mac set to server `mlx`, has
  `media-asset-kit` speak the line on this Mac with no server at all. If that
  fails it goes straight to the on-device voice and never to a cloud engine,
  because local Drama 3 may have been chosen for text that must not leave the
  machine. Use it only when the user asks for local Drama 3.

Breeze Blue's free plan grants credits only when the user claims them by hand
each day. When the balance is empty the narration and clone routes simply move
to the next engine; do not automate the daily claim.

## Taiwanese Text (stop and ask)

Every engine on every route above reads Mandarin, cloned voices and `--engine say`
included. Taiwanese (台語／臺語) characters come out in Mandarin readings, and
Tâi-lô text is read as letters. So Taiwanese is not voiced here at all:

- When the user asks for Taiwanese, or the text is Taiwanese, do not run any route
  and do not ask the gender question yet. Say that these engines would misread it,
  and ask whether to use the Taiwanese tool `taigi-teaching-agent` (LazyPack Item
  35). Tell the user before they choose: its sentence engine (iThuan) is a free demo
  cloud service that receives the Tâi-lô text and is rate-limited; single words use
  the Ministry of Education dictionary recordings; audio for teaching needs a
  Taiwanese-language teacher's review. This skill does not drive that tool.
- The script enforces the same stop: text with Tâi-lô/POJ marks, or with two or more
  words found only in written Taiwanese (for example 啥物、按怎、今仔日), ends with
  `stop=taigi-ask` and exit 3 before any engine runs (`--lang nan` forces the stop).
  A Mandarin sentence that quotes one Taiwanese word still reads.
- If the user says the text is Mandarin after all, rerun with `--lang zh` (a batch:
  `VOICE_REPLY_LANG=zh` for that one script, never in a shell profile).
- A Mandarin explanation of a Taiwanese lesson is ordinary Mandarin narration; only
  the Taiwanese words and example sentences need the other tool.

## ElevenLabs Step (ask first)

The free plan cannot use library voices (female Anna Su, the male voice the user
picked by listening) through the API, so whenever a route reaches ElevenLabs —
narration after Breeze Blue fails, or `--engine elevenlabs` — `voice-reply` stops
with exit 3 and `stop=elevenlabs-ask`. Ask the user, then rerun with
`--elevenlabs <mode>` (or `VOICE_REPLY_ELEVENLABS=<mode>` for batch scripts):

- `browser`: exit 3 again with `stop=elevenlabs-browser ... url=... out=...`. The
  Agent opens that voice-library URL in the user's signed-in browser, clicks Use
  voice, pastes the text into Text to Speech, generates, and saves the take the
  user picks to `out`. It does not sign in, solve captchas, or change plans; stop
  and hand those to the user. Adapters: Claude uses Claude in Chrome (the
  built-in browser pane has no ElevenLabs sign-in); Codex uses its browser tool
  (Chrome DevTools MCP or Playwright) with the signed-in profile; AntiGravity uses
  its built-in browser agent after the user signs in there. Fallback: the user
  generates on the website and hands back the MP3. Verify the MP3 with ffprobe.
- `api-default`: retired. ElevenLabs ended its Default voices on 2026-12-31 and
  the user decided on 2027-01-01 not to keep this backup, so do not offer it when
  asking. The flag is still accepted so an old command fails clearly: with no
  `elevenlabs_default_voice_ids` in `engines.json` it stops with
  `stop=elevenlabs-default-not-picked`; do not add that key to make it run.
- `skip`: go straight to the next engine (Edge-TTS).

Both `narrate_lines.py` and `film_voice_reply.py` stop on exit 3 and print the
same question; rerun them with `VOICE_REPLY_ELEVENLABS=...`. `browser` makes one
take at a time, so a whole cast in browser mode means one website take per line.

## Fish Audio Step (before Breeze Blue)

The narration and clone routes try Fish Audio's S3 model right before Breeze Blue.
It needs the key and the picked voices from Fish Audio Setup below; without them the
step prints `fish-off:...` and the route goes on, also with `--no-fallback`.

- Model: `s3-pro-free` by default. It is `s3-pro` at no charge, which Fish Audio
  offers for testing, prototyping and development under fair use, at default speed and
  volume only. For paid use (`s3-pro`, needs API credit) set
  `"fish": {"model": "s3-pro"}` in `engines.json`, `VOICE_REPLY_FISH_MODEL`, or
  `--fish-model`; `"fish": {"enabled": false}` switches the step off. Never switch a
  machine to the paid model without the user's go-ahead. The script refuses a model name
  it does not know, because Fish Audio serves and bills a misspelled one as `s3-pro`.
- Clone: `fish-voice clone --name <name> --audio <recording> --text-file <exact transcript> --consent`
  uploads the speaker's recording as a private Fish Audio voice and adds its ID to the
  profile's `breeze_voice.json` as `fish_voice_id`. Run it only after the speaker agrees to
  this upload (Fish Audio's terms let it train on uploaded recordings). Use 10 seconds or
  more of the speaker's own recording, never a synthesized preview; when some words are
  unclear, cut to the part whose words are certain instead of guessing. The profile needs a
  Breeze Blue `voice_id` first; a local-only profile is refused.
- Wait: a line took 17 to 30 seconds on the free model, short or long (2026-12-27).
- Gotcha: S3 takes an opening such as 「請用溫柔的語氣念下面這段：」 for a direction and
  leaves it out. The script sends a full stop instead of such colons; ratios, times and
  URLs keep theirs. Still compare the finished take with the script
  (`verify_voice_delivery.py`), since other wording could be taken the same way.

## GPU Engines (Ming 3.0, BreezyVoice)

Each machine keeps a private `engines.json` (`VOICE_REPLY_ENGINES_CONFIG`, else
`~/.codex/voice-reply/engines.json`; never in the skill, a repo, or LazyPack):

```json
{
  "ming": {"enabled": true, "local": true, "voices": {"female": "<built-in voice picked by listening>", "male": "<built-in voice picked by listening>"}},
  "breezyvoice": {"enabled": true},
  "voxcpm2": {"enabled": true},
  "fish": {"enabled": true, "model": "s3-pro-free"},
  "narration_refs": {"female": {"ref_audio": "<consented wav>", "ref_text": "<its exact transcript>"},
                     "male": {"ref_audio": "<consented wav>", "ref_text": "<its exact transcript>"}},
  "ask_ref": true,
  "ref_sets": {"<name>": {"note": "<accent, source>", "female": {"ref_audio": "<consented wav>", "ref_text": "<exact transcript>"}}},
  "elevenlabs_male_voice_id": "<picked by listening>"
}
```

- Placeholders: `{text}`, `{out}` (write a WAV there), `{ref_audio}`, `{ref_text}`, `{gender}`, `{voice}`.
- `{out}` is a temp name beside `--out` (same folder, same suffix; 2026-12-14). voice-reply moves it onto
  `--out` only when the runner exits 0 and wrote it, so a failed or cancelled run never leaves half a
  file at `--out`, and an older `--out` is simply left as it was (`<engine>-no-output` when nothing was
  written; it never passes for the new line). The runner's logs and side files still land beside
  `--out`, named after `{out}`. A custom runner that deliberately reuses a take after checking it is the
  same line sets `"reuses_output": true` in its engine entry and then gets `--out` itself;
  `media_kit.py tts` written out as `command` is treated like the default BreezyVoice runner, which
  does the same (global `--home` before `tts` included). It must carry
  `"--seeds", "1"` and no `--jobs`: otherwise nothing is written to `--out`, and the engine is skipped
  without running as `breezyvoice-command-seeds:<N>` / `breezyvoice-command-uses-jobs`.
- The default BreezyVoice runner (no `command`, or `command` calling `media_kit.py tts`) writes WAV only and reuses a take its log proves
  is the same line. For an `--out` that is not `.wav` it keeps the WAV master and its log beside it
  as `<out name>.breezyvoice.wav` and converts that to `--out` (needs `ffmpeg` unless `--out` has no suffix).
- Ming without `command` uses `media-asset-kit`'s `media_kit.py ming`, the Apple
  Silicon runner (`media_kit.py install ming`; it converts the text to Simplified
  characters before the model, because Ming misreads Traditional characters). Its
  own handling of numbers is not enough: measured 2027-01-01 on a clone, "5.1%"
  was read as another number with no 百分之, twice, while 百分之五點一 was read
  right. voice-reply therefore writes numbers as said before a local engine sees the
  text: on the clone route (see Private profile below) and for Ming and BreezyVoice
  narration without a profile (stderr `local-text=spoken-numbers rewritten=<n>`;
  `--keep-digits` sends the text as written). The cloud engines, Edge and `say` read the
  text as written, so still write numbers in Chinese characters in the script (step 2 of the workflow), a help line digit by digit (一一零, 一九九五). On an NVIDIA machine set `command` to a script that
  drives Ming 3.0 on that GPU (for example the upstream `make_ming.py` through
  ComfyUI, or a Colab session), e.g. `["<python>", "<runner>", "--text", "{text}",
  "--ref-audio", "{ref_audio}", "--ref-text", "{ref_text}", "--out", "{out}"]`. BreezyVoice without `command` uses
  `media_kit.py tts` (install it there first).
- Reference per job (`"ask_ref": true`; this setup's rule since 2026-11-26): Ming
  and local Drama 3 have no Taiwanese-accent voice of their own, so on a machine
  that sets `ask_ref` they never use a standing default (`narration_refs`, the
  clips in `drama3_voices.json`, `ming.voices`). Each job needs a reference picked
  for it: `--ref-set <name>` from `ref_sets`, or `--ref-audio <wav> --ref-text
  <exact transcript>`. Without one the script stops with exit 3 and
  `stop=ref-ask engine=<ming|drama3> gender=<g> sets=<names>`: ask the user which
  Taiwanese-accent reference to use (`voice-reply --list-ref-sets`), or ask for a
  recording and its exact transcript, then rerun. A batch (`narrate_lines.py`,
  `film_voice_reply.py`) takes the choice through env `VOICE_REPLY_REF_SET` for that
  one job; never put it in a shell profile. Save a recording the user provides with
  `voice-reply --save-ref-set <name> --voice-gender <g> --ref-audio <wav> --ref-text
  <transcript> --ref-note "<accent, source>" --consent`. Engines that already have a
  Taiwanese-accent voice (Edge, the Apple voices, Breeze Blue) never ask, and the
  clone route (`--breeze-profile`) uses the profile's own recording.
- Without `ask_ref`, narration speaks with the per-gender `narration_refs`. When a
  gender has none, Ming narration uses the built-in voice in `ming.voices` for that
  gender (the default runner, or a custom `command` with `{voice}`); the output line
  shows `voice=<name>`. The user picks these by listening; never fill them in
  yourself. With neither, Ming is skipped as `ming-ref-missing`.
- A Ming voice-design take (`media_kit.py ming --instruct`, a voice described in
  words) is never a reference for another engine such as Drama 3 or BreezyVoice. It
  serves only Ming itself, is made again when needed rather than kept, and is used
  only when the user picks it for that job.
- A cloned voice uses the profile's `ref_voice.wav` and `prompt.txt` and never a
  built-in voice. Reference voices must be consented.
- `"local": true` marks a runner that runs on this machine. Confidential clones
  (`--engine say`, local Drama 3) run only local runners; a Colab or remote GPU
  runner is skipped as `ming-not-local` / `breezyvoice-not-local`.
- Missing or `"enabled": false` means skipped (`ming-off`, `breezyvoice-off`, `voxcpm2-off`). On this
  setup's 8 GB MacBook Air all three are off on purpose; which ones a bigger Mac
  runs is written in its own `engines.json` and in `我的 AI 能幹清單.md`.
- Shared steps: identical for all three agents; only `engines.json` differs per machine.
- Codex adapter: the runner may need GPU, network or ComfyUI ports outside the
  sandbox; rerun with escalated permissions rather than switching engines.
- Claude adapter: run through Bash; long batches in the background.
- AntiGravity adapter: run the same command through its terminal tool.
- Fallback: when a runner fails the route moves on and the reason is printed
  (`fallback=next reason=...`).
- Verification: `voice-reply --use narration --voice-gender female --dry-run "測試"`
  shows which engines are skipped and which would speak.

Breeze Blue voices come from two places:

- Public catalog (`voice-reply --list-breeze-voices`): built-in defaults below.
- Clone route text and peak (`--breeze-profile` only; other routes are untouched):
  before any clone engine gets the text, `scripts/spoken_text.py` writes digits and
  symbols the way they are said in Taiwan Mandarin (percent, decimals, years and
  dates, times, money, fractions, ranges, numbers beside Latin letters; numbers to
  dial such as 110, 1995 or (02)2345-6789 digit by digit; 12/25 as a date only beside
  a date word; web and
  e-mail addresses and `[...]` / `<...>` markup are kept). stderr shows
  `clone-text=spoken-numbers rewritten=<n>`, never the text. `--keep-digits` sends
  the text as written. A clone's take whose true peak is above −1.5 dBTP goes
  through ffmpeg's limiter before it is saved or played (stderr:
  `peak-limit=<before>-><after>dBTP`; a take already under the ceiling is not
  rewritten). A local WAV (Ming, BreezyVoice, VoxCPM2) keeps its length, sample
  rate and format; a cloud clone's MP3 (Fish Audio, Breeze Blue, ElevenLabs) is
  encoded again (`re-encoded=mp3`). The default BreezyVoice runner keeps its own
  WAV beside `--out` as `<out name>.breezyvoice.wav` (its proof for reusing a
  take) and `--out` is the limited copy. `--no-peak-limit` switches all of it off.
  A line ending in `(this take was not limited)` means exactly that: a custom
  runner marked `"reuses_output"` whose file is above the ceiling, a `.wav` that
  is not PCM, or no ffmpeg; check that take with
  `verify_voice_delivery.py --loudness`.
- Private profile (`--breeze-profile <name>`): a cloned voice the speaker has
  consented to, stored outside the skill in
  `<profiles dir>/<name>/breeze_voice.json` (`voice_id`, `gender`; a local-only
  profile has `gender` and `local_clone_consent` and no `voice_id`, see above). Profiles
  dir is `VOICE_REPLY_PROFILES_DIR`, else `~/.codex/voxcpm2-voice-cloner/voices`.
  The local VoxCPM2 step runs only when the profile file also sets
  `"local_clone_consent": true`, `engines.json` sets `"voxcpm2": {"enabled": true}`, and the
  `voxcpm2-voice-cloner` runtime exists; otherwise the route stops with
  `voxcpm2-skipped`, `voxcpm2-off` or `voxcpm2-unavailable` and a `how=` hint
  (enable it in `engines.json`, or install the runtime with that skill's
  `setup_runtime.sh`: the first clone downloads about 4.6 GB, so ask first).
  It is far slower than the cloud (about 18 minutes for one short sentence on
  a MacBook Air CPU, most of it model loading). Defaults: `--device auto`
  (`VOICE_REPLY_VOXCPM2_DEVICE`; the official runtime picks CUDA, then MPS in
  float32 on Apple Silicon, then CPU; any value `voice_cloner.py --device` takes,
  such as `cpu`, `mps`, `cuda:1` or `xpu`, is passed as given). The float32 model
  needs about 9 GiB of Metal memory, so on an 8 GB Mac MPS runs out: with `auto`
  (the default, or written out) the clone retries once on CPU (`retry=voxcpm2-cpu
  reason=mps-out-of-memory`), only when the runtime's error says MPS ran out of memory;
  CUDA or CPU running out of memory, and an explicit device, stop as `voxcpm2-failed`. Set
  `VOICE_REPLY_VOXCPM2_DEVICE=cpu` on such a Mac to skip the failed MPS attempt.
  `WARN:` lines from `voice_cloner.py` (such as an `--out` inside a Git repo that no
  `.gitignore` rule covers) are passed on to stderr after a successful clone. `--steps 4` (`VOICE_REPLY_VOXCPM2_STEPS`, the
  skill's quality floor). Tell the user before waiting on it.
  Never write a private voice ID into the skill, a repo, or LazyPack. Use a
  profile only when the user asks for that person's voice by name.

Default voice priority:

- ElevenLabs voice: `Anna Su - Casual, Friendly and Bright`
- ElevenLabs voice ID: `9lHjugDhwqoxA5MhX0az`
- ElevenLabs model: `eleven_multilingual_v2`
- Breeze Blue public voices: female `voc_m9kcqkupqpfr` (海島晨語), male `voc_eanawfjdngmt` (海島長街); override with `VOICE_REPLY_BREEZE_FEMALE_VOICE_ID` / `VOICE_REPLY_BREEZE_MALE_VOICE_ID`
- Breeze Blue model: API default unless `VOICE_REPLY_BREEZE_MODEL` is set
- Breeze Blue speaker boost: off unless `--breeze-speaker-boost` (or `VOICE_REPLY_BREEZE_SPEAKER_BOOST=1`) sends `voice_settings.use_speaker_boost`; turn it on when a cloned voice drifts from its sample between takes. The log line reports `speaker_boost=on|off`.
- Fish Audio voices (the Fish step and Drama 3 share them): no built-in default. `fish-voice pick` saves the
  female and male voices the user chose by listening to a private config,
  `VOICE_REPLY_DRAMA3_CONFIG`, else `~/.codex/voice-reply/drama3_voices.json`;
  `VOICE_REPLY_DRAMA3_FEMALE_VOICE_ID` / `VOICE_REPLY_DRAMA3_MALE_VOICE_ID` or
  `--drama3-voice-id` override it. Never write these IDs into the skill, a
  repo, or LazyPack. Model header `drama-3` (`VOICE_REPLY_DRAMA3_MODEL`);
  `VOICE_REPLY_DRAMA3_LANGUAGE` (default `zh-TW`, empty to auto-detect) only
  changes how numbers and dates are spelled out.
- Local Drama 3 voices: the same config has a `local` section, written by
  `drama3-local voice`, with the server type (`fish-speech`, `sglang`, or
  `mlx` for the Apple Silicon runner), the URL for the two servers
  (`--drama3-url`, `VOICE_REPLY_DRAMA3_LOCAL_URL`, default
  `http://127.0.0.1:8091`; `mlx` keeps none), and one consented reference
  clip per gender with its exact transcript. The reference is the user or someone
  who agreed (never a Ming voice-design take); the user picks it by listening. On a
  machine with `"ask_ref": true` these clips are not used for `mlx` / `sglang`:
  each job picks one with `--ref-set` or `--ref-audio` (see GPU Engines).
- Edge-TTS female profile: `zh-TW-HsiaoChenNeural`
- Edge-TTS male profile: `zh-TW-YunJheNeural`
- On-device voices (picked by listening; Eloquence voices such as Eddy were
  rejected): male `com.apple.ttsbundle.gryphon-neural_Chenghan_zh-TW_premium`,
  female `com.apple.ttsbundle.gryphon-neural_Shufen_zh-TW_premium` (System
  Settings lists them as Chinese (Taiwan) 聲音1 and 聲音2). Override with
  `VOICE_REPLY_MACOS_MALE_VOICE` / `VOICE_REPLY_MACOS_FEMALE_VOICE`. `say`
  cannot reach these voices (it silently uses the default voice), so
  `scripts/macos_voice.js` speaks them through `osascript`.
- macOS `say` voice: `Meijia`, used when the female neural voice is missing, or
  for an explicit `--say-voice`. `--engine say` still needs `--voice-gender`
  unless `--say-voice` names the voice.
- Agent sandboxes: the neural route runs `osascript`, which reaches the macOS
  speech service. Claude and AntiGravity run it directly. If Codex's sandbox
  blocks it, the result is `macos-neural-failed` (female then uses `say`, male
  stops); rerun that command with escalated permissions instead of switching
  voices.
- On-device time limits: `macos_voice.js` ends a take when the synthesizer reports
  it finished (macOS 27 no longer sends an empty last buffer, so it does not wait
  for one). The wait for the
  take may last the time `say` would need to speak the text × 1.5 + 30 s (whole
  seconds, on the monotonic clock; a dry run's voice check 30 s), and osascript gets
  10 s more for starting up and finding the voice. Audio that stops for 15 s with no
  end signal is `stalled`, never passed as a whole take; a take file that cannot be
  opened or refuses a write (a full disk) is `write-failed`, never a short file passed
  as the take. Past a limit, or on either failure, the reason is
  `macos-neural-failed:timeout:...` / `...:stalled:...` / `...:write-failed:...` and the
  route goes on as for any failure: female uses `say`, male stops with
  `stop=no-male-on-device-voice`. `say` writing a file for `--out` has say's playback
  limit (`macos-say-failed:timeout:...`); a say that fails reports only how it ended
  (`macos-say-failed:exit-<n>` or `signal-<n>`). No reason repeats the text or the
  folder of `--out`. `osascript -l JavaScript scripts/macos_voice.js selftest` checks the
  waiting and writing logic against simulated synthesizers and files (no voice, no sound).

## When To Use

Use this skill for phrases such as:

- "用語音回答"
- "唸出來"
- "唸給我聽"
- "語音摘要"
- "講結論給我聽"
- "read this aloud"
- "speak the answer"

Speaking with a consented cloned voice uses `--breeze-profile` (order in `knowledge/聲音生成路由.md`). Creating one uses `breeze-voice clone` (see Breeze Blue Setup) and only for the user's own voice or a voice they are authorized to clone.

## Operating Steps

0. If the request or the text is Taiwanese, stop here: see Taiwanese Text above.
1. Resolve the voice-gender gate:
   - if the user already requested a female or male voice, do not ask again;
   - otherwise ask one concise question: "這次要使用女聲還是男聲？";
   - do not run TTS until the answer is known;
   - female uses `--voice-gender female`; male uses `--voice-gender male`.
2. Write a spoken script:
   - Keep it concise, usually 50-250 Chinese characters for interactive reply.
   - Use natural Traditional Chinese.
   - Speak conclusions and next steps; leave long detail in text.
   - The spoken script goes to the engine as written: do not add spaces between
     Chinese and Latin letters or digits for looks (a space can change the reading).
     Text the person reads alongside the audio (the long detail, a caption, the
     reply itself) keeps one half-width space there (「打開 Claude Code 的設定」), none
     next to full-width punctuation.
   - Write numbers the way they are said, in Chinese characters (五十頁, 百分之三十,
     零點八一秒), so no engine has to guess how to read a date, decimal or ratio. This
     is only for the text sent to the engine; the written reply keeps its digits.
   - Avoid reading secrets, API keys, private tokens, personal IDs, or sensitive private material aloud unless the user explicitly asks and the context is safe.
3. Run the script with the local command:

```bash
voice-reply --voice-gender female "這是一段女聲語音回覆測試。"
voice-reply --voice-gender male "這是一段男聲語音回覆測試。"
```

4. For longer text, write it to a file and run:

```bash
voice-reply --voice-gender female --file script.txt
```

   The file, text piped on stdin and the text argument are read as UTF-8 whatever the
   locale (a leading BOM is dropped); other bytes stop with `text-not-utf8` (exit 2) rather
   than reach an engine as garbled characters. With no text argument and no `--file`,
   stdin is read until it closes or goes quiet for 30 seconds: what arrived by then is the
   text, and nothing at all stops with `text-missing` (exit 2) instead of waiting forever.
   When text did arrive but the pipe stayed open, stderr says so
   (`note=stdin-quiet chars=<n>`: only those characters are read; a character cut in half
   by the pause is left out). Close the pipe after the text, or use `--file`.
   A closed stdin counts as no text.

5. To keep an audio file (`--out` only saves it, on every route; nothing plays).
   When the user wants to hear it and keep it ("念出來，也存起來"), add `--play`: the
   saved take plays once, without a second synthesis or a second cloud call. It plays the
   file the engine reported (`output=`, which may be `.caf` when the on-device route had no
   ffmpeg), never an older file of the same name; with no reported file it prints
   `play=skipped reason=output-not-reported`.
   Batch scripts (`narrate_lines.py`, video skills) keep `--out` alone.
   A file already at `--out` is not lost (2026-12-29): one that a paid engine made (ElevenLabs, Breeze Blue,
   Fish, cloud Drama 3, a runner marked `"local": false`), that voice-reply did not make, or that was edited since moves to `_prev/<time>/<name>` beside it when
   the new take is ready, and stderr says `note=earlier-take-kept=<path>`; pass that on (`<name>.before-<time>` beside it when `_prev`
   cannot be a folder). A free engine's own
   untouched take is simply replaced. A custom runner with `"reuses_output": true` writes `--out` itself and is
   not covered.

```bash
voice-reply --voice-gender male --out narration.mp3 --file script.txt
voice-reply --voice-gender female --out reply.mp3 --play "念出來並存檔"
```

6. Report briefly:
   - mode used: `ming-file`, `breezyvoice-file`, `elevenlabs-file`, `breeze-file`, `drama3-file`, `drama3-local-file`, `voxcpm2-local-clone`, `edge-stream`, `edge-file`, `macos-neural`, or `say`
   - output file path if `--out` was requested (with `--play`, the line
     `play=after-save file=...`; `play=skipped reason=...` means it was saved but not played,
     for example `reason=afplay-exit-1` when the player failed)
   - `stop=play-failed engine=<mode> reason=<why> kept=<file>` (exit 1): the take was made
     but did not play, so nothing was heard. `<why>` is `afplay-exit-1`, `mpv-exit-<n>`,
     `<player>-signal-<n>`, `<player>-failed:<error>` (the player could not start),
     `<player>-timeout` (it hung; see Playback time limit below), or for
     ffplay, which exits 0 even then, `ffplay-audio-open-failed` / `ffplay-open-failed` /
     `ffplay-invalid-data` / `ffplay-no-such-file` read from its error log. No other engine is tried, because it
     would use the same player and send the text out again. Tell the user; in Codex the
     sandbox may block audio, so rerun with escalated permissions; otherwise play the kept
     file (`kept=none`: no copy could be made) or rerun with `--out`. Kept copies
     (`voice-reply-unplayed-*` in the temp folder) are deleted by the first run (not
     `--dry-run`) more than 7 days later; only that name, nothing else in the folder.
   - `stop=cancelled engine=<mode> reason=user-cancel` (exit 130): the user pressed Ctrl+C.
     Not a player fault, and nothing else is tried; a take that was playing is kept
     (`kept=<file>`), and the player is stopped (terminate, 5 seconds, then kill; a second
     Ctrl+C kills it at once). During synthesis the engines run in a background thread, so
     Ctrl+C ends the run within about 2 seconds: the processes the engines started are
     stopped (terminate, 1 second, kill) and the temp files they made are removed, also
     beside `--out`; a cloud request still under way is left to its thread, which never
     keeps the program running. Only voice-reply's own processes are stopped: a process it
     already had as a child (a shell's background job) is never touched, and `--help` or a
     usage error stops nothing. Nothing that can wait (a `--file` that is a FIFO, ffmpeg, a
     listing) runs on the event loop's thread, so one Ctrl+C is enough; on Python before 3.11
     the first cancels and a second raises KeyboardInterrupt, as asyncio does from 3.11 on.
     Every engine writes a temp file in the folder the take finally goes to (a symlinked
     `--out`: its target's folder; made when missing) and moves the finished take onto it, so
     a cancel never leaves half a file at `--out` (the default BreezyVoice runner, which checks
     its own output, still writes `--out` itself). The move leaves `--out` as writing it
     directly would have: a link stays a link, a replaced file keeps its mode, a hard-linked
     one is written in place, a read-only one is not replaced (that engine fails and the route
     moves on, as for a folder it cannot write), and across file systems the take is copied.
     A cancelled call's engine thread (a program that embeds voice-reply and calls it again)
     starts and writes nothing more.
   - `stop=play-failed reason=no-player` (exit 1): without `--out`, no afplay, ffplay or mpv
     was found, so no engine ran and nothing was sent anywhere. Rerun with `--out`.
   - `fallback=edge-file reason=edge-stream-player-failed:...`: the stream player failed
     (same reasons as above, `-stopped-early`, or `-exited-early`); the whole-file step asks
     Edge again and plays the take with the file player. `-exited-early`: the player exited 0
     in less than half the length of the audio it was sent (bytes sent / 6000 bytes per
     second, Edge's 48 kbit/s mp3), on at least 3 seconds of audio; a short reply can sit
     whole in the pipe buffer, so no write fails then. A stream player that never exits after
     the whole reply was sent is not a fallback when it has read some of it, that is when the
     kernel took more (bytes sent minus what asyncio still holds) than a pipe holds before its
     reader must read (measured once on a fresh pipe: 64 KiB on macOS; 1 MiB if it cannot be
     measured): it is stopped, nothing is played again, and the run ends with
     `stop=play-failed engine=edge-stream reason=<player>-timeout kept=<file>`. Otherwise it may
     have read none of it, and the whole-file step plays the reply as above.
   - Playback time limit: every player may take the length of its audio × 1.5 + 10 seconds.
     A whole file's length comes from `afinfo` (macOS) or `ffprobe`, else from its size at
     4000 bytes per second; the stream counts from the latest chunk sent, with the length of
     everything sent so far. `say` speaking by itself (no `--out`) is estimated from the
     text, at about half the pace say reads each part (measured with `say -o`, no sound):
     CJK characters 2 per second, digits 1 per second, emoji and other pictographs 2 seconds
     each (say reads their names), other non-ASCII symbols (math, currency, arrows) 2 per
     second, web and e-mail addresses, runs of 16+ ASCII characters and ASCII marks 3 per
     second (spelled out or read as words), anything else 6 per second. A hang is
     `say-timeout` (`stop=play-failed engine=say reason=say-timeout kept=none`).
     Playing never blocks the event loop, so Ctrl+C and a caller's timeout always get in.
   - `fallback=... reason=<engine>-no-output` (ElevenLabs, Breeze Blue): the engine returned no
     audio; that is an engine failure, so the route moves on as for any other. VoxCPM2 is a local
     clone with no other voice behind it, so `voxcpm2-no-output` stops the run (exit 1) instead;
     it also covers a clone that exited 0 without writing, in which case an earlier file at
     `--out` stays as it was and is never reported or played as the new take.
   - `stop=taigi-ask`: nothing was voiced; relay the question in Taiwanese Text above
   - any fallback that occurred; an Edge failure reason carries `edge-tts=<version>`,
     and a 403 adds an upgrade hint, because Microsoft rejects outdated edge-tts
     clients. Rerun the installer, then retry. `ConnectionClosedBeforeAudio` adds
     `hint=edge-closed-before-audio-after-retries:...`: every try already failed. A short text is sent
     four times, each with one more space inside, because Microsoft often keeps refusing an unchanged
     text for a while; played directly, the stream and then the whole file each get four tries. A long
     text keeps edge-tts's own retries. Two known causes: the rate limit after many lines in one day,
     and since 2026-12-19 a male voice (`zh-TW-YunJheNeural`) that Microsoft closes at random while the
     female one works. A reply moves on by itself; for a batch see the Edge-TTS rate-limit entry in `video-creation-automation`
     `references/gotchas.md`.
   - an ElevenLabs failure reason reads `elevenlabs-failed:<HTTP status>:<code>:<message>`.
     `402:paid_plan_required` means the free plan cannot use library voices such
     as Anna Su through the API (no credit is spent): the user needs a paid plan
     or prepaid API credit (the message names the options), or start at
     `--engine edge`. A reason without a status (for example
     `elevenlabs-failed:ConnectError:...`) never reached the API; in Codex the
     sandbox may be blocking the network, so rerun with escalated permissions.
   - to see why one engine fails instead of hearing another voice, rerun with
     `--no-fallback`: only the starting engine runs (Edge may still retry stream
     as whole file), and a failure prints `stop=no-fallback reason=...` and
     exits 1. The flag is the same in Codex, Claude, and AntiGravity.

## Misread Words (pronunciation swap)

Every engine, cloned voices included, sometimes misreads a word: a polyphonic
character in the wrong reading, a rare character, a Mainland reading. A voice-reply
take has no lip-sync to protect, so fix the text and re-voice the whole line; do
not splice a single re-said character into the take. (Cases below come from a
public tutorial series by the team behind the `local-ai-short-film` workflow.)

1. Find it: transcribe the take with the global STT route (Groq first) and compare
   it word by word with the script, then listen for tones, accent and the end of
   the sentence yourself. A transcript can be entirely correct while the tones or
   the accent are wrong (a tutorial case: 重 in 重拍 said as in 重量). Transcribe
   without a prompt or vocabulary hint that lists the script's words: the hint
   pulls a misread back to the right character (the upstream team missed 抓 said
   as 多 this way).
2. Confirm the intended reading in context first, in the Ministry of Education's
   《重編國語辭典修訂本》: the word entry first; if the word is not listed, the
   citations under the single-character entry. If neither marks the reading, ask
   the user.
3. Fix only the text sent to the engine; the script, captions and subtitles keep
   the original characters. In this order:
   - if the engine varies between takes (Breeze Blue, the GPU engines, Drama 3),
     re-voice once first;
   - swap the character for a common homophone that has the intended reading (a
     tutorial case: 嚶 → 英). BreezyVoice also takes a Zhuyin tag after the word,
     `連假[:ㄐㄧㄚ4]` (see `media-asset-kit`), but voice-reply strips only Drama 3
     markup and any other engine would read the tag aloud. Use a tag only when the
     whole piece is voiced with `--engine breezyvoice --no-fallback`; confidential
     text stays on `--engine say`, without tags;
   - if a whole word keeps failing, offer a synonym (a tutorial case: one engine
     still said 「臉甲」 for 連假 after 80 takes, so the team wrote 放假). This
     changes the wording, so ask the user first;
   - an engine trained mostly on Simplified Chinese may read Simplified input
     better (one engine in the tutorial, 27 lines with 8 takes each: 3 lines came
     out right at least once from Traditional input, 22 after converting the
     characters without changing any words). Check for characters the conversion
     missed. Not tested with this skill's engines; try it on the failing line only.
4. Still wrong: tell the user. A cloned voice never falls back to another person's
   voice; when it is the user's own voice, offer that they record that line
   themselves (a real recording inside a cloned piece can sound different, so they
   judge). For narration, moving to the next engine in the route means re-voicing
   the whole piece there, not mixing engines line by line.
5. Captions made by transcribing the audio will show the swapped characters. Build
   captions from the script; if they were transcribed, change the swapped
   characters back in those sentences only, never as a global replace, since the
   swapped-in character is usually a common one that is correct elsewhere.
6. Record each fix in a reading table (this setup:
   `{{SYNC_ROOT}}/knowledge/讀音換字表.md`; create it if missing): original word,
   text sent to the engine, engine (the `mode=` voice-reply reported; a clone can
   move from Breeze Blue to VoxCPM2), what it said instead, where the correct reading
   came from, date. Swaps are engine-specific: apply a recorded swap only on the
   engine it was recorded for, and check the table before voicing a new script.
   This applies to the local records only: an entry from another team is at most a
   step-3 candidate, tried once the word has been misread here. In a film, the swap
   goes in that line's `vr_text` (`local-ai-short-film`).
7. Before delivering narration, a film or any other piece made for others to hear
   (not a quick spoken reply), find every line that contains a word in the table's
   local records (recorded on any engine; entries from other teams count only once
   the word has also been misread here and recorded) and ask the user to listen to
   those lines
   specifically: a word misread once tends to be misread again, a swap recorded
   for another engine does not carry over, and step 1's transcript cannot show a
   wrong reading of the right character.

## Verify Before Delivery (voiced files)

The user's rule (2026-12-01): a file with a voice in it (narration, dialogue, a
preview cut) reaches the user only after the agent has checked the voice; the user
is never the first to hear a voice fault. A transcript alone is not that check: it
swallows half a syllable left at a cut, and writes one character for both readings
of a polyphonic word. Both reached the user once.

After the last render and before sending anything, previews included:

```bash
python-tools-python {{SYNC_ROOT}}/skills/voice-reply/scripts/verify_voice_delivery.py \
  --media <finished file> --script <script.txt> --engine <engine from mode=, e.g. ming> \
  --hyperframes <project dir> --loudness -16
# without HyperFrames: --line <line.wav>@<start seconds> once per line
# a real recording with proofread subtitles: --human-source --script <subs.srt or .txt>, no --engine
# add --allow-cloud only when this voice may go to Groq (see STT route below)
```

STT route: without `--allow-cloud` the transcript runs the shared route with
`--local-only` (WhisperX, then faster-whisper) and nothing is uploaded, whatever
standing consent file or `STT_ALLOW_CLOUD` exists. `--allow-cloud` hands it to
the shared route (Groq first, then WhisperX, faster-whisper on failure). Pass it for a synthetic voice or the user's own voice under the standing
consent; anyone else's voice (a recording, or a clone of it) needs the user's yes
first, otherwise leave it out.

`--hyperframes` takes the `<audio>` clips whose id starts with `vo-` or reads
`el-...-voice` (code-animation-video); `--audio-prefix` narrows it to one prefix.
When no such clip is found, steps 1 and 2 print `NOT MEASURED` and the run ends
`FAIL`: a project whose lines were not measured never passes quietly.

1. Heads and tails: each line file starts and ends quiet, and near either end no
   speech comes back after a silent gap. That burst is the neighbouring sentence,
   left when a long take was cut inside the next sentence; re-cut in the pause
   (about 0.04 s before the first sound, 0.18 s after the last).
2. Placement: each line sits once in the finished file, at its start time
   (waveform match, not STT).
3. Transcript: Misread Words step 1 on the finished file, after the reading-table
   swaps recorded for `--engine`. Look at every remaining difference; an STT
   homophone already checked goes in `--same-sound heard=script`, which excuses only
   that spot. Decimals, percentages, 零/〇, 鐘/鍾 and Taiwan wording that the STT
   route rewrites (設備 heard as 裝置) are normalised on both sides before comparing.
   A sentence particle or opening filler that the STT dropped, added or wrote as
   another particle (呢 啦 欸 嗯 囉 …; closing or opening a clause, at most two
   characters; never 嗎 or a content word) prints as `filler, not counted` and does
   not stop PASS; `--no-filler-exemption` counts it. A missing or extra word under
   music: transcribe that line's own audio file alone; if it reads right there, the
   STT was disturbed by the music, not a misreading.
   A real recording (interview, vlog, the user's own take) has no script it was made
   from: pass `--human-source` with the proofread subtitles as `--script` (`.srt` or
   `.txt`). Step 3 is then judged by the share of subtitle characters that differ
   from the STT text (fillers and `--same-sound` pairs not counted): up to 5% is
   PASS with the differences printed as notes, 5–30% is CHECK, above 30% is
   `UNVERIFIED` (exit 4): STT and the subtitles disagree too much for STT to judge.
   For a dialect, strong accent or heavy code-switching add
   `--stt-unreliable "<reason>"`: the rate is still printed but the result is
   `UNVERIFIED` with that reason whatever the rate. UNVERIFIED is not a pass and
   not a work list: report it with its reason and have a person listen against the
   subtitles. Step 4 and `--engine` do not apply to a real recording.
   A real recording at CHECK: run the
   check on the clean voice used in the edit as well; a difference at the same spot
   in both comes from the STT or the speaker, not the edit. Under loud music, split
   the voice out of the finished file first (`media-asset-kit` `media_kit.py stems`)
   and check that; matching the clean voice means the voice is intact and any extra
   difference in the mix is music masking. Never pass a synthetic or cloned voice
   this way: its clean file carries the same misreading.
4. Listening list: Misread Words step 7; the script prints those lines.
5. Loudness and true peak, when `--loudness` gives the target. The true-peak ceiling
   is −1.5 dBTP (`scripts/delivery_limits.py`, the one place it is written; the clone
   limiter uses the same number); `--peak-max` overrides it for one run.

Send only on `RESULT PASS` (exit 0); `CHECK` (exit 3) leaves differences to look at;
`FAIL` (exit 1) means fix and render again; `UNVERIFIED` (exit 4, `--human-source` only)
means STT could not judge and a person must listen. The delivery report gives the RESULT
line, the STT engine, the filler lines and the listening list. Checks 1 and 2 need separate line files
(assembled narration); dialogue spoken inside generated video clips (H3) gets 3–5.

- Shared steps: one script and the same flags for all three agents.
- Codex adapter: Groq needs the network; if the sandbox blocks it, rerun with
  escalated permissions, or drop `--allow-cloud` to transcribe locally.
- Claude adapter: run it through Bash. AntiGravity adapter: its terminal tool.
- Fallback: no STT available → `--no-stt`, and say the transcript was not checked.
- Verification: `python-tools-python -m unittest discover -s {{SYNC_ROOT}}/skills/voice-reply/scripts/tests -p 'test_verify*'`
  (offline, synthetic audio).

## Command Reference

The portable installer creates:

```bash
{{CODEX_HOME}}/python-tools/bin/voice-reply
```

Common options:

```bash
voice-reply --voice-gender female "女聲文字"
voice-reply --voice-gender male --file script.txt
voice-reply --engine elevenlabs --voice-gender female "Anna Su 女聲測試"   # exit 3：先問使用者
voice-reply --engine elevenlabs --elevenlabs browser --voice-gender female --out line.mp3 "Anna Su 女聲測試"
voice-reply --use narration --elevenlabs skip --voice-gender male "不用 ElevenLabs，直接往下"
voice-reply --engine breeze --voice-gender male "Breeze Blue 男聲測試"
voice-reply --engine breeze --voice-gender female --breeze-voice-id voc_... "指定 Breeze Blue 公開聲音"
voice-reply --list-breeze-voices --voice-gender female
voice-reply --breeze-profile <name> "用已同意的私人克隆聲音朗讀"
voice-reply --engine drama3 --voice-gender female "[語氣溫柔，帶點笑意] Drama 3 女聲測試"
voice-reply --engine drama3 --voice-gender male --out line.mp3 --file script.txt
voice-reply --engine drama3 --drama3-backend local --voice-gender female "本機 Drama 3 測試"
drama3-local check   # on the GPU host or the Mac: can it run Drama 3? exit 3 = stop
drama3-local voice --server mlx --gender female --audio ref.wav --text-file ref.txt --name <label> --consent
voice-reply --list-ref-sets   # reference sets to pick from (ask_ref machines ask on every Ming / local Drama 3 job)
voice-reply --use narration --voice-gender female --ref-set <name> "這次用指定的台灣腔參考音"
voice-reply --save-ref-set <name> --voice-gender male --ref-audio rec.wav --ref-text "逐字稿" --ref-note "台灣腔，本人錄音" --consent
drama3-local ping    # server answers / mlx install present, and whether text stays here
voice-reply --engine edge --voice-gender female "HsiaoChen 女聲測試"
voice-reply --engine edge --voice-gender male "YunJhe 男聲測試"
voice-reply --voice-gender female --voice zh-TW-HsiaoYuNeural "明確覆寫 Edge 聲音"
voice-reply --engine say --voice-gender male "本機男聲測試"
voice-reply --engine say --say-voice Meijia "macOS say 測試"
voice-reply --voice-gender female --out narration.mp3 --file script.txt
voice-reply --voice-gender female --out reply.mp3 --play "存檔後播一次"
voice-reply --lang zh --voice-gender female "使用者確認這段是華語"   # 略過臺語防呆
voice-reply --engine edge --voice-gender female --rate +10% "Edge 語速微調"
voice-reply --list-edge-voices
voice-reply --list-macos-voices
```

### Speaking rate (narration stays within 0.85–1.15×)

- `--rate` (or `VOICE_REPLY_RATE`) is the only speed control here and only Edge-TTS reads
  it: a signed percentage, `+0%` by default. For narration keep it between `-15%` and
  `+15%`, which is 0.85× to 1.15× of the voice's normal pace. The program passes any value
  through unchecked, so this range is a rule for the caller, not a guard in the code.
- The other engines (ElevenLabs, Ming, BreezyVoice, Breeze Blue, Drama 3, clones, `say`)
  take no rate from this CLI. Their pace changes with the text and the take: shorter
  sentences, different punctuation, another take or another reference set.
- The same range covers speed changes made after synthesis (ffmpeg `atempo`, a video
  tool's playback rate on the voice track). A line that still misses its time slot past
  that range is not stretched further: trim or lengthen the script and synthesize again,
  drop a pause, or move the slot. Video skills point here for this rule.

## Privacy Boundary

ElevenLabs, Breeze Blue, Fish Audio, and Edge-TTS send text to cloud services.
Fish Audio's terms let it use submitted content to train its models, so narration,
clones and `--engine drama3` take only text the user would publish anyway.
`--drama3-backend local` keeps the text on this machine when the server type is
`mlx` (runs offline on this Mac, reported as `host=this-machine`), or when the
server URL is loopback and the port is not an SSH tunnel to another machine; a
server on the LAN or a rented GPU receives the text like any cloud service. A Breeze
Blue private profile speaks in a real person's voice: never use it for text
that person would not say. The user's standing
preference authorizes the matching female or male route for ordinary,
non-sensitive TTS, but do not send secrets, private identifiers, confidential
work content, or other sensitive text to any of these services without
content-specific approval.

Use `voice-reply --engine say --voice-gender female|male ...` when the content
must stay offline. It uses only on-device voices (the neural voice, or `say`);
no text is uploaded. Adding `--breeze-profile <name>` skips the Fish Audio and Breeze Blue
cloud clones and runs only GPU runners marked `"local": true`, else VoxCPM2, else stop. A 43-second synthesis showed no network connection from
any speech or Siri process.

## Breeze Blue Setup (optional)

Breeze Blue is optional; without a key, `--engine breeze` falls back to Edge-TTS.
The helper `breeze-voice` is installed next to `voice-reply`.

1. The user signs up at https://breezeblue.ai and creates a key at
   https://breezeblue.ai/app/developer/api-keys. Account creation and the
   OAuth consent are the user's own clicks. Open the page in the user's normal
   browser: an agent app's built-in browser pane may not reach the system
   clipboard, and a screenshot of the new-key dialog exposes the key (revoke
   it if that happens).
2. Save the key without echoing it: the user copies it, then run
   `breeze-voice save-key --from-clipboard` (or `breeze-voice save-key` in an
   interactive terminal). It lands in `{{CODEX_HOME}}/secrets/breeze_api_key`, mode 600.
3. `breeze-voice balance` shows credits (free call). The free plan's signup
   credits are one-time; daily credits exist only if the user claims them by
   hand on the site. Never automate the claim.
4. Optional own-voice clone (100 credits, needs the speaker's consent):
   `breeze-voice clone --name <name> --audio <sample.wav> --gender male|female --consent [--local-clone-consent]`.
   Sample: one speaker, no music, WAV or MP3, 3 s or longer, 5 MB or less.
   It writes `<profiles dir>/<name>/breeze_voice.json`. For the local fallback,
   also import the same sample into `voxcpm2-voice-cloner` under the same name.
   Without a Breeze Blue clone, a profile made in `voxcpm2-voice-cloner` becomes
   usable here with its `voice_cloner.py mark-local --voice <name> --voice-gender
   female|male --consent` (local-only profile: local engines only, no upload).
5. Test: `voice-reply --breeze-profile <name> "測試我的聲音"`.

## Fish Audio Setup (optional; Fish step and Drama 3)

Both are optional; without a key or a picked voice the Fish step is skipped and
`--engine drama3` falls back to Edge-TTS. The helper `fish-voice` is installed next to `voice-reply`;
no SDK is needed (plain REST calls).

1. The user signs up at https://fish.audio and creates a key at
   https://fish.audio/app/api-keys. Sign-up, terms, and any top-up are the
   user's own clicks. The API is pay as you go (see Fish Audio's pricing and
   the Drama 3 launch post); the free creator plan is personal,
   non-commercial use only.
2. Save the key without echoing it: the user copies it, then run
   `fish-voice save-key --from-clipboard`. It lands in
   `{{CODEX_HOME}}/secrets/fish_audio_api_key`, mode 600.
3. `fish-voice balance` shows the API credit (free call).
4. Listen before picking: `fish-voice voices --accent zh-tw --samples <dir>`
   lists Fish Audio's own Chinese voices and downloads their free preview
   clips (not necessarily made with Drama 3). User-uploaded public voices
   (`--all-authors`) are often clones of real people; do not use one without
   the speaker's consent. Let the user choose; then
   `fish-voice pick --gender female --name <voice>` (and the same for male).
5. Test: `voice-reply --engine fish --voice-gender female "測試 Fish"` (no charge), and
   `--engine drama3` for Drama 3 (needs API credit).

Directing a line: put plain-language direction in square brackets before the
words, in Chinese or English (`[壓低聲音，很緊張] 他來了。`); add sounds or
pauses the same way (`[輕笑]`); wrap words in `<whisper>`, `<emphasis>`,
`<soft>`, `<fast>`, `<slow>`, `<stress>`, or `<forceful>` to change only them.
Pin a Chinese reading with tone-number pinyin between `<|phoneme_start|>` and
`<|phoneme_end|>`. Takes vary: render a few and keep the best. Fish Audio warns
that a missing or misspelled model header is served and billed as `s3-pro`.

Local Drama 3 (optional), two kinds of machine:

- NVIDIA host: upstream requires an NVIDIA GPU on Linux or WSL (48 GB or more
  for the official FP8 weights; the official int4 weights need a 32 GB class
  card and are untested here).
- Apple Silicon Mac with 48 GB or more of unified memory: `media-asset-kit`'s
  `drama3` component runs the community 4-bit MLX weights (about 24 GB),
  offline, one line at a time. Measured 2026-11-26 on a 64 GB Mac mini: about
  7 s per line including the model load, peak memory 25.8 GB, Traditional
  Chinese read as written. A 32 GB Mac or an Intel Mac stops.

On either one, run `drama3-local check` first and stop when it says so;
`drama3-local plan` prints the install commands (on a Mac:
`media_kit.py install drama3`, which lists the download and needs `--yes`);
`drama3-local voice` registers a consented reference clip per gender. Details,
license terms, and privacy notes: `references/drama3-local.md`.

Agent sandboxes: Fish Audio needs network access to `api.fish.audio`. If Codex's
sandbox blocks it (the reason shows `drama3-failed:URLError` or `fish-failed:URLError`), rerun that
command with escalated permissions instead of accepting the fallback.
The local backend is the same: a sandbox may block `127.0.0.1:8091`, `ssh`
or Docker. On `drama3-local-failed:URLError`, rerun with escalated permissions
instead of accepting the on-device fallback; downloading weights or starting a
server on a GPU host needs the user's go-ahead in every agent. Server `mlx`
needs the Metal GPU and the media-asset-kit data folder; if a sandbox blocks
either (`drama3-local-failed:...`), rerun with escalated permissions too.

## Installation And Validation

Install or repair the runtime:

```bash
{{SYNC_ROOT}}/skills/voice-reply/scripts/install_voice_reply.sh
```

The runtime is its own venv, which Homebrew, npm and uv never update. Rerunning
the installer upgrades edge-tts, elevenlabs and breeze-blue to their newest
releases; schedule it weekly (for example as a `weekly-update-check`
`EXTRA_INSTALLERS` entry), because an old edge-tts gets HTTP 403 and every
Edge line silently drops to the on-device voice.

Validate:

```bash
voice-reply --dry-run "缺少性別測試"  # 預期 exit 2，不產生音檔
voice-reply --voice-gender female --dry-run "女聲路由測試"
voice-reply --voice-gender male --dry-run "男聲路由測試"
VOICE_REPLY_ELEVENLABS_KEY_FILE=/tmp/missing-elevenlabs-key \
  voice-reply --voice-gender female --dry-run --out /tmp/edge-fallback.mp3 "女聲 Edge 備援測試"
voice-reply --engine elevenlabs --voice-gender female --dry-run "ElevenLabs 詢問測試"  # 預期 stop=elevenlabs-ask、exit 3
VOICE_REPLY_ELEVENLABS_KEY_FILE=/tmp/missing-elevenlabs-key VOICE_REPLY_ELEVENLABS=api-default \
  voice-reply --engine elevenlabs --voice-gender female --no-fallback --dry-run "只用 ElevenLabs 測試"  # api-default 已停用：預期 stop=elevenlabs-default-not-picked、exit 3
BREEZE_API_KEY=brz_dry VOICE_REPLY_BREEZE_MALE_VOICE_ID=voc_dry \
  voice-reply --engine breeze --voice-gender male --dry-run "Breeze Blue 路由測試"
FISH_API_KEY=fish_dry_key_for_routing VOICE_REPLY_DRAMA3_FEMALE_VOICE_ID=dry \
  voice-reply --engine drama3 --voice-gender female --dry-run "[開心] Drama 3 路由測試"
voice-reply --engine fish --voice-gender male --dry-run "Fish 路由測試"  # 沒設定時印 fish-off 再往 Edge
voice-reply --engine drama3 --drama3-backend local --voice-gender male --dry-run "本機路由測試"  # 沒設聲音時預期 fallback=macos ... cloud=skipped；設成 mlx 時預期 server=mlx host=this-machine；ask_ref 的電腦用 mlx／sglang 且沒指定參考音時預期 stop=ref-ask、exit 3
drama3-local check  # 48GB 以上的 Apple Silicon Mac 預期 ok route=mlx；32GB、Intel Mac 或沒有 NVIDIA 的電腦預期 verdict=stop、exit 3
voice-reply --use narration --voice-gender female --dry-run "旁白測試"  # ask_ref 的電腦、Ming 打開且沒指定參考音時，預期 stop=ref-ask、exit 3
voice-reply --engine edge --voice-gender female --dry-run "HsiaoChen 女聲設定測試"
voice-reply --engine edge --voice-gender male --dry-run "YunJhe 男聲設定測試"
voice-reply --engine say --dry-run "離線備援測試"  # 沒有性別：預期 exit 2，要先問男聲或女聲
voice-reply --engine say --say-voice Meijia --dry-run "指定 say 聲音"  # 明確指定 say 聲音才可不帶性別
voice-reply --engine say --voice-gender male --dry-run "男聲本機測試"    # 預期 mode=macos-neural voice=Chenghan
voice-reply --engine say --voice-gender female --dry-run "女聲本機測試"  # 預期 mode=macos-neural voice=Shufen
voice-reply --breeze-profile <只在本機的 profile> --dry-run "本機克隆測試"  # 預期 skip=breeze-clone reason=local-only-profile；VoxCPM2 沒開時 stop=local-only-clone 加 how=
voice-reply --list-macos-voices
osascript -l JavaScript {{SYNC_ROOT}}/skills/voice-reply/scripts/macos_voice.js selftest  # 預期 selftest ok 9（模擬合成器與檔案，不載入聲音、不出聲、不寫檔）
voice-reply --voice-gender female --dry-run "逐家好，今仔日欲學啥物？"  # 預期 stop=taigi-ask、exit 3，不合成
voice-reply --voice-gender female --dry-run --out /tmp/play-test.mp3 --play "存檔並播放測試"  # 預期 dry-run play=after-save
python3 {{SYNC_ROOT}}/skills/voice-reply/scripts/tests/test_voice_reply.py < /dev/null  # 離線單元測試：失敗原因、--no-fallback、臺語防呆、--play、播放失敗、播放逾時、本機聲音逾時、Ctrl+C 與文字編碼，用假的播放器與假 osascript／say，不出聲、不呼叫任何 TTS 服務
VOICE_REPLY_TEST_MAC_VOICE=1 python3 {{SYNC_ROOT}}/skills/voice-reply/scripts/tests/test_voice_reply.py MacNeuralTimeLimitTests < /dev/null  # 選用：用本機女聲合成一句到暫存檔（不出聲、不上傳），要在 30 秒內完成
python-tools-python -m unittest discover -s {{SYNC_ROOT}}/skills/voice-reply/scripts/tests -p 'test_verify*'  # 交付前驗證腳本的離線測試：句尾殘音、重複出現、同音字豁免
```

For a real playback smoke test:

```bash
voice-reply --voice-gender female "女聲語音回覆已安裝完成。"
voice-reply --voice-gender male "男聲語音回覆已安裝完成。"
```

## References

- `references/source-adaptation.md` explains what was changed from the Windows-first source design.
- `references/drama3-local.md` covers local Drama 3 (NVIDIA server or the Apple Silicon `mlx` runner): hardware, routes, license, privacy.
AGENT_LAZYPACK_VOICE_REPLY_SKILL_MD_0E95F5A366

# voice-reply/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-reply/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/voice-reply/agents/openai.yaml" <<'AGENT_LAZYPACK_VOICE_REPLY_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "語音回覆"
  short_description: "先問男聲或女聲，再念一般回覆、旁白或已同意的克隆聲音"
  default_prompt: "用 $voice-reply 把這段結論念出來；沒講性別就先問男聲或女聲。"
AGENT_LAZYPACK_VOICE_REPLY_AGENTS_OPENAI_YAML_DEB9755D27

# voice-reply/references/drama3-local.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-reply/references/drama3-local.md")"
cat > "{{SYNC_ROOT}}/skills/voice-reply/references/drama3-local.md" <<'AGENT_LAZYPACK_VOICE_REPLY_REFERENCES_DRAMA3_LOCAL_MD_963DCF8E35'
# Drama 3 on your own machine

`voice-reply --engine drama3 --drama3-backend local` sends Drama 3 requests to a
self-hosted server instead of api.fish.audio, or, with server type `mlx`, has
`media-asset-kit` speak each line on this Apple Silicon Mac. It is opt-in only,
like the cloud route. Upstream facts for the NVIDIA servers were read on
2026-10-23 from the fish-speech docs (`docs/en/install.md`,
`docs/en/inference.md`), the SGLang-Omni Drama 3 cookbook, the vLLM-Omni Drama
3 recipe, and the Hugging Face model cards; those server routes were exercised
against a mock server only, never a real GPU. The Mac route was run for real on
2026-11-26 (see Apple Silicon Mac below).

## What it needs

| | Official FP8 (`fishaudio/drama-3`) | Official int4 (`fishaudio/drama-3-int4`) |
| :-- | :-- | :-- |
| Server | fish-speech API server (Docker `fishaudio/fish-speech:server-cuda`) | SGLang-Omni |
| GPU memory | 48 GB or more (fish-speech and vLLM-Omni both state this); fish-speech can also spread it over up to four GPUs | weights take 20.8 GB; upstream gives no minimum card size, so a 32 GB card is the floor here and untested |
| GPU type | NVIDIA only; before SM80 it switches to float16, which upstream has not tested | NVIDIA, compute capability 8.0 or newer (GPTQ-Marlin) |
| Download | about 42 GB | about 24 GB |
| System | Linux or WSL2 | Linux (Docker route); WSL2 untested |

Not supported by these two servers: macOS (no CUDA), CPU, AMD ROCm, native
Windows. A Mac takes the Apple Silicon route below instead.

`drama3-local check` encodes these limits and exits 3 when the machine cannot
run any route. It needs only Python 3, so it runs on a GPU host without
voice-reply: `ssh <gpu-host> 'python3 - check' < drama3_local.py`.

## Apple Silicon Mac (server `mlx`)

| | Community 4-bit MLX (`mlx-community/fish-audio-drama-3-4bit`) |
| :-- | :-- |
| Runner | `media-asset-kit` component `drama3`: mlx-audio (Drama 3 is built in from 0.6.8) in the shared venv `$AGENT_DATA_HOME/media-asset-kit/mlx-audio/venv`, model in `.../drama3/model` |
| Memory | 48 GB of unified memory or more (SGLang-Omni's Apple Silicon page; 32 GB only fits 3-bit, which this workflow does not install) |
| Download | about 24 GB |
| Server | none: each line loads the model, speaks, and exits; no port is opened |

Measured on 2026-11-26 on a Mac mini (M5 Pro, 64 GB): about 7 s per line
including the model load, peak MLX memory 25.8 GB; local Whisper heard
Traditional Chinese lines word for word (no conversion to Simplified, unlike
Ming); `[語氣溫柔]` style cues were obeyed, not read aloud; "2題" was read as
兩題. The weights are a community conversion, not a Fish Audio release.

1. `drama3-local check` must say `ok route=mlx`.
2. `python3 <media-asset-kit>/scripts/media_kit.py install drama3` lists the
   download; after the user agrees, rerun with `--yes`. It ends with a smoke
   line in a random voice.
3. `drama3-local voice --server mlx --gender female|male --audio <wav>
   --text-file <txt> --name <label> --consent` for each gender, then
   `drama3-local ping`.

`media_kit.py drama3` refuses to start while the ACE-Step server is up (two
large models at once run out of memory); stop it with
`media_kit.py song-server stop`. Do not run the local image editor at the same
time either. The runner stays offline (`HF_HUB_OFFLINE=1`).

## Install (on the GPU host, only after `check` says ok)

`drama3-local plan` prints the commands for the route that fits. In short:

1. `uv tool install --upgrade huggingface_hub` for the `hf` command, then
   `hf download fishaudio/drama-3 --local-dir checkpoints/drama-3` (FP8) or
   `hf download fishaudio/drama-3-int4` (int4).
2. FP8: start the official image with `-p 127.0.0.1:8091:8080`, the
   checkpoints mounted at `/app/checkpoints`, and `/app/references` mounted so
   saved voices survive a restart. int4: follow SGLang-Omni's CUDA Docker
   route and `sgl-omni serve --model-path fishaudio/drama-3-int4 --port 8091`.
3. `drama3-local ping` must report the server as Drama 3; it checks what
   answers, because another program may own the port.

Port 8091 is used for both servers because the upstream defaults collide:
LazyPack Item 02's Google Workspace MCP listens on 127.0.0.1:8000.

## Voices

There is no voice library. Each gender needs one reference clip (one
speaker, 60 s or shorter) and its exact transcript, registered with
`drama3-local voice --gender female|male --audio <wav> --text-file <txt> --name <label> --consent`
(add `--server mlx` on a Mac). For fish-speech the clip is uploaded once and
voice-reply then sends only its ID; for SGLang-Omni voice-reply sends the clip
with every request; for `mlx` the clip is read from disk for every line.

Use only a clip of the user or of someone who agreed to this use; a Ming
voice-design take is never a reference for Drama 3. The Drama 3 license forbids
imitating an identifiable person without consent. Do not reuse Fish Audio's own
catalog voices as clone references.

Drama 3 has no Taiwanese-accent voice of its own. On a machine whose
`engines.json` sets `"ask_ref": true`, `mlx` and `sglang` ignore the clips saved
here and stop with `stop=ref-ask` (exit 3) until the job names a reference:
`--ref-set <name>` from `engines.json` `ref_sets`, or `--ref-audio <wav>
--ref-text <transcript>`. Ask the user which one to use for every job (see the
SKILL.md GPU Engines section).

## Privacy

- Server type `mlx`: the text and reference clip never leave this Mac
  (`host=this-machine`).
- Server URL on loopback (`127.0.0.1`, `localhost`) and the port is not an SSH
  tunnel: the text and reference clip stay on this machine. These two are the
  only cases where confidential text may go to Drama 3.
- Server on the LAN, an SSH tunnel to another machine, or a rented GPU: the
  text and clip are sent to that machine.
- A failed local request falls back to the on-device Apple voice only, never
  to Edge-TTS or another cloud engine (`fallback=macos ... cloud=skipped`).
- Keep the server bound to 127.0.0.1 and reach it from another machine through
  `ssh -N -L 8091:127.0.0.1:8091 <gpu-host>`. If it must listen on the
  network, start fish-speech with `--api-key` and save that key in
  `{{CODEX_HOME}}/secrets/fish_local_api_key` (mode 600).

## License (Fish Audio Community License v1.0)

Free for research and non-commercial use, and for commercial use while you and
your affiliates earn under US$500,000 a year. Offering Drama 3 to others as a
TTS, cloning or inference service needs a separate license from Fish Audio.
It also forbids removing the output watermark. Redistributing the weights or a
product built on them requires the license notice and "Built with Fish Audio".

## Known upstream limits

- vLLM-Omni: some takes keep emitting silence until `max_new_tokens`; cap it
  to the expected length when using that server.
- Reference audio longer than 60 s is rejected by SGLang-Omni unless its limit
  and memory reserve are raised.
AGENT_LAZYPACK_VOICE_REPLY_REFERENCES_DRAMA3_LOCAL_MD_963DCF8E35

# voice-reply/references/source-adaptation.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-reply/references/source-adaptation.md")"
cat > "{{SYNC_ROOT}}/skills/voice-reply/references/source-adaptation.md" <<'AGENT_LAZYPACK_VOICE_REPLY_REFERENCES_SOURCE_ADAPTATION_MD_6047167E40'
# Source Adaptation

Source reviewed: `mathruffian-dot/agent-speak-skill`.

Useful source ideas:

- Use Edge-TTS as a free cloud fallback.
- Stream audio chunks into a pipe player so voice starts quickly.
- Fall back to whole-file audio generation when streaming fails.
- Fall back to a local offline system voice when Edge-TTS is unavailable.

Codex/macOS changes:

- Do not use the Windows PowerShell control flow as the runtime contract.
- Do not use WPF MediaPlayer, WMPlayer COM, or Windows SAPI. They are Windows-only.
- Use Python as the cross-platform runtime wrapper.
- On macOS, use `ffplay` or `mpv` for streaming playback.
- On macOS, use `afplay`, `ffplay`, or `mpv` for whole-file playback.
- Use on-device macOS voices as the offline local fallback: Apple neural voices through `osascript`, then `say`.
- Add ElevenLabs Anna Su as the female-route first choice; the male route skips ElevenLabs.
- Add Breeze Blue (official `breeze-blue` Python SDK, free API tier) as an opt-in route only (`--engine breeze` or `--breeze-profile`), because free credits must be claimed by hand each day. Defaults are two public-catalog voices; a consented private clone is addressed through a local profile file (`breeze_voice.json`), never embedded in the skill. Creating clones stays outside this skill.
- Add Fish Audio Drama 3 (REST `POST /v1/tts` with the `model: drama-3` header, no SDK) as an opt-in route only (`--engine drama3`), because it is paid per character and its direction markup would be read aloud by other engines. There is no built-in voice: the user picks a female and a male voice by listening, and `fish-voice pick` stores them in a private config outside the skill.
- Add a self-hosted Drama 3 backend (`--drama3-backend local`): the official fish-speech API server (same `/v1/tts` request as the cloud) or SGLang-Omni (`/v1/audio/speech` with an inline reference clip). It never falls back to a cloud engine, and `drama3_local.py` checks the hardware before anything is downloaded.
- Keep a privacy boundary: ElevenLabs, Breeze Blue, Fish Audio, and Edge-TTS send text to cloud services; the on-device macOS voices do not, and neither does a local Drama 3 server on this machine.

Closed on 2026-11-28 (upstream `af08c4f`, rewritten in our own words):

- The spoken script writes numbers in Chinese characters; only the text sent to the
  engine changes (step 2 of `SKILL.md`).
- "Read it and keep it": upstream keeps the file and plays it. Here `--out` still only
  saves (batch scripts depend on that), and `--play` plays the saved take once, with no
  second synthesis.
- Not taken: playing ordinary replies in the background while the text reply is
  written. Arry kept the current behaviour (2026-11-28); revisit only on request.

Rechecked on 2026-12-14 (upstream still `af08c4f`), closed in our own words:

- A failed playback is a failure. Upstream treats a whole-file take its player could not
  play as a failure and speaks offline instead. Here the player's exit code used to be
  ignored, so a reply nobody heard still reported success. Now it stops with
  `stop=play-failed` (exit 1) and keeps a copy of the take. It does not move on to another
  engine: that engine would use the same player and send the text out again. Decided by the
  scheduled audit as the reversible choice; the other option was to continue down the route
  as upstream does.
- Text input: upstream decodes the piped text as UTF-8. Here `--file` and stdin are always
  read as UTF-8 (a leading BOM is dropped), and other bytes stop with exit 2.
- After an independent review the same day: ffplay exits 0 when the audio device will not
  open or the input cannot be read, so its error log (`-loglevel error`, written to a temp
  file) decides; file players get no stdin; a stream player that exits at once or is killed
  is named (`<player>-exit-<n>`, `<player>-signal-<n>`) instead of `BrokenPipeError`; each
  streamed chunk is flushed, because Python 3.14's 128 KiB pipe buffer held a short reply
  back until the stream ended (upstream's `speak_stream.py` has the same gap). Also decided
  by the audit, each reversible: without `--out`, a machine with no player stops before any
  engine runs (other option: stop after synthesis); an open stdin that sends nothing stops
  after 30 seconds (other option: keep waiting). Kept as upstream does: a failed stream
  falls back to whole-file Edge, which sends the text to Microsoft a second time
  (`speak.ps1:32-37`).
- A second review (0.7.3): `--out --play` plays the file the engine reported, not an older
  one of the same name; an engine that returns no audio is an engine failure, not a player
  failure; a stream player that cannot start falls back to the file step; a cancelled stream
  stops its player; stdin that stays open but quiet ends the read after 30 seconds. Left as a
  stated limit that morning (the other option was to guess from the byte count and bit rate):
  a stream player that exits 0 early while the whole reply already sat in the pipe buffer.
  Reversed the same evening, see below: it is now detected from the byte count.
- License: upstream is MIT, copyright 2026 mathruffian-dot. No upstream file is copied; the
  stream player command lines (`mpv` / `ffplay` flags) and the chunk loop in `edge_stream`
  follow its `speak/speak_stream.py`.

2026-12-14 晚上（Arry 指示修完當天所有問題，版本 0.7.4）：

- 播放不再卡住事件迴圈：串流與整檔播放器都改用 asyncio 子程序，寫入用 `drain()`、等待用
  `wait_for()`，所以 Ctrl+C 與呼叫端的逾時隨時進得來。各引擎本身是同步程式，所以整檔的
  take 改成先交給 `play_take` 排隊，等路線回傳後由 `speak()` 播放；成功的 `mode=` 那行會
  先保留，播完才印，播放失敗時照舊不印。原本為了 Python 3.14 管線緩衝而加的逐段 flush，
  改由 asyncio 的傳輸直接寫出每一段，效果相同。
- 播放有時間上限：音訊長度 × 1.5 再加 10 秒。整檔用 `afinfo`（macOS）或 `ffprobe` 讀長度，
  讀不到就用檔案大小 ÷ 每秒 4000 位元組（32 kbit/s，比這裡會寫出的格式都低，所以只會多給時間）。
  串流從最後送出的那一段起算，長度用目前為止送出的位元組數 ÷ 每秒 6000 位元組（Edge 的
  `audio-24khz-48kbitrate-mono-mp3`，位元率取自 edge-tts 的 `constants.MP3_BITRATE_BPS`，
  沒有時從這個格式字串讀出；測試會對照實際安裝的 edge-tts）。超過就停掉播放器，原因記成
  `<player>-timeout`，整檔照舊停下並保留音檔，串流照舊退回整檔。
- 停掉播放器一定有上限：terminate、等 5 秒、kill、再等 5 秒；等的時候再按一次 Ctrl+C 會立刻
  kill。關閉 stdin 不再可能卡住（以前 close 會把緩衝寫進已滿的管線，第二次 Ctrl+C 就卡死）。
  事件迴圈結束後還活著的播放器，`main()` 最後一律 kill。
- Ctrl+C 記成使用者取消：`stop=cancelled engine=<mode> reason=user-cancel`，結束碼 130，不再記成
  `afplay-signal-2` 這類播放器故障；正在播的整檔音檔照舊保留（`kept=`）。`say` 自己出聲時被
  Ctrl+C 也一樣。
- 串流播放器提早以 0 結束：早上記成「已自動決定：只寫明限制」，晚上 Arry 指示修掉。送出的音訊
  至少 3 秒，而播放器從第一段送出到結束不到估計長度的一半，就判為 `<player>-exited-early`，
  照既有規則退回整檔。正常播完、提早結束、太短不判三種都有測試。
- stdin 安靜 30 秒就截斷時，stderr 會印 `note=stdin-quiet chars=<n>`，說明只念已收到的字；
  停頓剛好切在一個字中間時，只留完整的字，不再誤報 `text-not-utf8`（重新檢查第三輪程式時
  找到的）。
- VoxCPM2 帶 `--out`：cloner 以 0 結束卻沒寫檔時不回報成功，也不會被 `--play` 播到舊檔。起初用
  合成前後比對舊檔的 inode、大小與時間（`old-file-untouched`），第二次審查後改成先寫同資料夾的
  暫存名、成功才搬到 `--out`（見下方），沒寫就是 `voxcpm2-no-output`，舊檔原封不動。
- 播放失敗留下的 `voice-reply-unplayed-*`：每次實際執行（不含 `--dry-run`）時，刪掉系統暫存
  資料夾裡超過 7 天、檔名完全符合這個樣式、屬於自己的一般檔案；連結、資料夾與其他檔案都不碰。
  這次保留的路徑照舊印出。
- `say` 自己出聲（沒有 `--out` 的最後一站）也排進 `speak()`，改用 asyncio 子程序播放。上限
  照文字估：中日韓文字每秒 2 字、數字每秒 1 個（數字要念成好幾個音節）、其他可見字元每秒 6 個，
  約是本機語音正常速度的一半（實測 Meijia 念 39 個中文字加 7 個數字 10.6 秒，估 27.2 秒；
  Samantha 念 93 個字母與符號加 15 個數字 11.8 秒，估 30.5 秒），再乘 1.5 加 10 秒。卡住時照
  其他播放器的規則停掉，回報 `say-timeout`；Ctrl+C 照樣是使用者取消、結束碼 130。
- 同步引擎的合成改在背景執行緒（daemon）跑，事件迴圈在合成期間仍能回應：Ctrl+C 立刻生效，
  `stop_engine_children` 用 `ps` 找出 voice-reply 啟動的所有子孫程序，先 terminate、1 秒後
  kill，2 秒內以 130 結束並印 `stop=cancelled engine=<引擎> reason=user-cancel`；之後
  `engine_run` 不再啟動任何新程序（例如 VoxCPM2 在 CPU 重試、ffmpeg 轉檔）。雲端引擎的網路
  請求（ElevenLabs、Breeze Blue、Drama 3）中斷不了，只能留在執行緒裡，但執行緒是 daemon，
  不會讓程式結束時卡住；`main()` 最後再掃一次，殺掉還活著的子程序。
- 同晚獨立審查（2 中 4 低）後再修：
  - 取消時只停 voice-reply 自己啟動的程序：第一次 `engine_run` 前先記下本程序已有的子程序
    （例如 shell 的背景工作，shell exec 成 python 後會變成它的子程序），這些與它們底下的程序
    一律不碰；還沒跑過 `engine_run` 就不掃；`main()` 最後那次全掃只在結束碼 130 時做，
    `--help`、用法錯誤與當掉都不掃。
  - 引擎的暫存檔（ElevenLabs、Breeze Blue、Fish Audio 與本機 Drama 3、VoxCPM2、Ming／
    BreezyVoice、本機聲音的暫存資料夾、`say -o`）改由 `engine_temp` 建立並登記；取消時先停
    子程序、等執行緒最多 0.5 秒，再由主執行緒刪掉還在的登記檔，所以網路請求卡住時 `--out`
    資料夾也不會留下 `.voice-reply-*`。取消後執行緒不再建檔、不再啟動程序，也不會再印
    `fallback=say` 或改用 `say`。
  - Python 3.11 以前：讓 Ctrl+C 變成取消，第二次 Ctrl+C 也會留下 `kept=` 與完整的
    `stop=cancelled engine=…`，不再出現「Task was destroyed but it is pending!」這類雜訊（起初用
    `loop.add_signal_handler`，第二次審查後改成比照 3.11 的 `Runner`，見下方）。
  - 串流播放器收完整段回覆卻不結束：停掉它、保留串流的音檔，以
    `stop=play-failed engine=edge-stream reason=<player>-timeout kept=<檔>` 結束，不再退回整檔
    重播一次；只有中途不讀才照舊退回整檔。
  - `say_seconds` 補上表情符號與其他符號（每個 2 秒；實測 Meijia 念 20 個表情符號 32.7 秒），
    網址、電子郵件與 16 個字元以上的英數串改為每秒 3 個字元（數字仍每秒 1 個）。
  - 測試改成真的測到：真的送兩次 SIGINT（也用 `/usr/bin/python3` 跑一次）、檢查 stderr 沒有
    雜訊、檢查 `--out` 與暫存資料夾沒有殘留、不殺別人的程序、表情符號與網址的實測；測試檔
    開頭說明改成實情（Python 3.9 以上）。
- 同晚第二次審查（1 中 4 低，另 1 條舊問題）後再修：
  - Python 3.11 以前的 Ctrl+C 改成比照 asyncio 3.11 的 `Runner`：第一次取消 task，第二次丟
    KeyboardInterrupt。會等待的同步呼叫全部移出事件迴圈的執行緒：`--file` 的讀取（例如沒有
    寫入端的 FIFO）、`edge_file` 轉檔的 ffmpeg、三個列出聲音的指令，所以按一次 Ctrl+C 就會結束。
    其他留在事件迴圈上的只有讀本機小設定檔、`ps` 與複製保留檔。
  - `say_seconds`：網址與電子郵件只認 ASCII，緊接的表情符號照符號算；其他非 ASCII 符號（數學、
    貨幣、箭頭）每秒 2 個，ASCII 標點每秒 3 個（實測 Meijia 念網址加 20 個表情符號 37.4 秒，估
    48.2 秒）。
  - `reset_engines` 持鎖一起清掉「啟動前已有的子程序」紀錄，同一程序第二次 `speak()` 不會停掉
    宿主在兩次呼叫之間啟動的程序。
  - `engine_run` 檢查後到真正啟動程序之間的空檔：取消時若引擎執行緒等 0.5 秒後還在，就再掃一次，
    `main()` 結束前也再掃一次；註解改成實情（`subprocess.run` 無法拆開放進鎖內）。
  - 串流播放器卡在結尾時，只有送出超過 pipe 容量（64 KiB）或寫入真的等過，才判為「可能聽過」
    而不重播；短回覆照舊退回整檔（第三次審查後改成看核心實際收下的量，見下方）。
  - 寫 `--out` 一律先寫同資料夾的暫存名、成功才原子搬過去（`staged_output`、`publish`）：
    Ming 與自訂 runner、VoxCPM2、`say -o` 與轉檔、Drama 3 轉檔、本機聲音的 `.caf`。取消或失敗
    都不會留下半個 `--out`，舊的 `--out` 原封不動；因此拿掉了原本的 `_prev/` 複製與
    `stop=old-copy-failed`。例外：預設 BreezyVoice runner 與 `"reuses_output": true` 的 runner
    自己檢查 `--out` 是不是同一句，仍直接寫 `--out`。runner 的 `{out}` 因此是暫存名，它的紀錄檔
    與附屬檔仍在 `--out` 旁邊，但以暫存名命名。
- 同晚第三次審查（2 中 5 低，另有全新驗收者 2 條）後再修：
  - 寫不了 `--out`（唯讀資料夾）、或 `--out` 的資料夾還不存在：各引擎的暫存檔改在 try 裡建立，
    資料夾一律先建（VoxCPM2 原本沒建），失敗就回 `<引擎>-failed:…` 照常換下一個引擎，不再 traceback。
  - 串流播放器卡在結尾時的「可能聽過」判斷，改成看核心實際收下的量（送出量減掉 asyncio 還留著的）
    是否超過 pipe 容量；容量在執行時量一次（這台 macOS 是 64 KiB，量不到時取 1 MiB），拿掉
    「寫入等過」這個不可靠的訊號（3.9 的 pipe 一開始只收 8 KiB、3.12 起 asyncio 另外緩衝 64 KiB）。
  - `publish` 比照引擎自己寫 `--out` 的結果：連結維持連結、被取代的檔保留原權限、硬連結就寫回同一個
    inode、唯讀的 `--out` 不取代（回報失敗）、跨檔案系統（EXDEV）改成複製再刪暫存檔；新檔用一般
    權限而不是 mkstemp 的 0600。Edge、ElevenLabs、Breeze、本機聲音轉檔、`deliver_audio` 原本還直接
    `replace`，全部改走 `publish`；暫存檔一律建在「最終實際寫入位置」的資料夾（先 realpath）。
  - VoxCPM2 的 Git 提醒原本檢查的是暫存檔名：改由 voice-reply 自己對 `--out` 跑
    `git check-ignore`（不在 Git 資料夾裡就不呼叫 git），cloner 對暫存檔的那行不再轉印。
  - `say --out` 轉檔中被 Ctrl+C 時，訊息寫明是 ffmpeg 還是 say 被中斷。
  - 每次 `speak()` 一個世代編號：被取消、還沒結束的舊執行緒一律不得啟動程序、建暫存檔、排播放或
    寫入 `--out`，即使下一次 `speak()` 已經清掉停止旗標（嵌入式宿主才會遇到）。
  - 測試在背景執行（`( python3 -m unittest … < /dev/null ) &`、排程）時 SIGINT 會被忽略，子行程也
    繼承：測試模組開始時把 SIGINT 設回 Python 預設，背景跑也全過。兩個用真播放器的測試寫明不出聲
    （afplay 拿到的是文字檔、ffplay 的聲音送到 SDL 的 disk driver），只用真正的執行檔。
- 維持不改：串流失敗時退回整檔，會把文字再送微軟一次（和上游相同）；聲音路由、引擎順序、預設
  引擎、性別必填都沒動。
- 最後一位全新複驗者（2026-12-15 凌晨）後由主 Agent 直接修：
  - `--out` 有硬連結時就地寫入不是原子操作，磁碟滿會把舊內容一起弄壞：先把舊內容存一份在旁邊，
    複製失敗就寫回；跨磁碟（EXDEV）改成先複製到 `--out` 同資料夾再改名，連那次改名也跨磁碟才直接複製。
  - Python 3.12 以前 asyncio 給子程序 stdin 的是 socketpair，不是 pipe：容量量測兩種都量、取大的
    （取大只會讓「可能聽過」更少成立，寧可重播）。
  - 測試把 SIGINT 改回忽略的動作改在 `tearDownModule`（3.9 只在模組有它時才跑模組清理）；
    `test_verify_voice_delivery.py` 在沒有 numpy 的系統 Python 上整個模組略過，不再讓整次測試失敗；
    主版本裡測試留下的 `com.apple.ttsbundle…` 殘檔已移到垃圾桶（也跟著從 LazyPack 37 拿掉）。
  - 再複驗一次後補：寫回也失敗時，存在旁邊的舊內容不刪（也不登記成暫存，取消不會刪），錯誤訊息
    寫出它的位置；硬連結的 `--out` 需要同資料夾多一份舊檔的空間與寫入權限，沒有就在動 `--out`
    之前失敗；保留處另外完整印成 `note=out-half-written old-take-kept=<路徑>`，引擎的錯誤行被截短也找得到。socketpair 只在 3.9、3.10.22 以前與 3.11.0～3.11.14 才量（之後的版本和 3.12 一樣用
    pipe）；SIGINT 還原的測試改成不動模組自己的旗標。
  - 新測試 `FinalVerifyFixTests` 5 個（4 個在修前版本上失敗，另 1 個守住測試模組自己的 SIGINT 還原）。

Added here, not upstream: a Taiwanese guard. The upstream Taiwanese teaching project
(`taigi-teaching-agent`) feeds Taiwanese only to Taiwanese engines, and every engine in
this skill reads Mandarin, so Taiwanese text stops with `stop=taigi-ask` (exit 3)
until the user picks that tool or confirms the text is Mandarin (`--lang zh`).

Ask for female or male before TTS unless the request already specifies it.
Runtime priority: the current order of every route is in `knowledge/聲音生成路由.md`;
`SKILL.md` describes how `voice-reply` implements it (`--use narration`, the clone chain,
and the opt-in Drama 3 cloud and local backends). The bullets above record how the
adaptation started, not the current order.

Default voices:

- ElevenLabs: `Anna Su - Casual, Friendly and Bright`, voice ID `9lHjugDhwqoxA5MhX0az`, model `eleven_multilingual_v2`
- Breeze Blue: public defaults `voc_m9kcqkupqpfr` / `voc_eanawfjdngmt`, overridable with `VOICE_REPLY_BREEZE_FEMALE_VOICE_ID` / `VOICE_REPLY_BREEZE_MALE_VOICE_ID`; key from `BREEZE_API_KEY` or `{{SECRETS_DIR}}/breeze_api_key`; API default model
- Edge-TTS female profile: `zh-TW-HsiaoChenNeural`
- Edge-TTS male profile: `zh-TW-YunJheNeural`
- macOS on-device: Apple neural voices through `osascript` (`scripts/macos_voice.js`), male Chenghan, female Shufen; `say` cannot reach them. Female falls back to `say` Meijia; male stops, because the remaining male `say` voices are Eloquence ones and were rejected after listening

Portable packaging:

- Public install docs must use `{{CODEX_HOME}}`, `{{LOCAL_BIN}}`, and `{{SECRETS_DIR}}` style placeholders.
- Do not publish the maintainer's real local paths.
- Do not package generated audio files or personal voice samples.

2026-12-27（每週更新的 Edge-TTS 檢查連兩週失敗，版本 0.7.9）：

- 現象：微軟端對男聲 `zh-TW-YunJheNeural` 會在出聲前斷線（`ConnectionClosedBeforeAudio`），女聲同樣的
  文字全過。同一段文字短時間內幾乎同成同敗，原樣重送沒有用；句子裡多一個空白就像換了一次機會。頭尾的
  空白 edge-tts 會剪掉，送出去還是同一段。
- 做法：`edge_takes` 每次多加一個空白再送，每個步驟最多四次、每次一個請求（存檔只有一個步驟；直接播放時串流失敗後還有整檔
  那一步，最多八次）；字、聲音與引擎順序都不變。空白加在
  原有的字間空格，沒有就加在最後一個中文標點前（夾在數字中間的不算：「3 ：30」會念成「三、三十」），兩者
  都沒有才補一個句號。串流失敗後改寫整檔時，從下一種寫法接著試，不重送。已經出聲就不再試；其他錯誤照舊
  直接換引擎。長文（會拆成好幾個請求的）不換寫法，只送一輪，由 edge-tts 自己重試被拒的那一段。
- 量測（同一時段交錯送，各 48 次）：edge-tts 自己重送 31 次成功，換寫法 42 次成功，中位時間相同。一個步驟全部
  失敗約 11 秒，和 edge-tts 自己重試三次一樣長。
- 注意：edge-tts 的 `Communicate.texts` 是產生器，不能用 `len()` 判斷會拆成幾個請求，所以改看跳脫
  `& < >` 之後的位元組數，超過 3000 算長文。

2026-12-27（Fish Audio 接進旁白與克隆順序，版本 0.8.0）：

- 位置在 Breeze Blue 前。沒有金鑰、沒選聲音、`engines.json` 關掉、profile 沒有 `fish_voice_id` 時只算「沒設定」，
  `--no-fallback` 也會往下走；沒有 Fish 的電腦行為和以前一樣。
- 預設 `s3-pro-free`（官方：同一個 `s3-pro`、不收費、給測試與開發用）。模型名稱打錯會被當成付費的 `s3-pro` 計費，
  所以程式只收已知名稱。
- 漏念：像「示範比較長的內容：」「請用溫柔的語氣念下面這段：」的開頭，五次都沒被念出來；同一句把冒號改成句號或
  逗號，八次都念完整。因此送出前把冒號換成句號，比例、時間、網址除外；換到下一個引擎時用原文。
- 開頭：大約一半的片段在 30 毫秒內就出聲，交付檢查會判成開頭被切，所以補 0.1 秒靜音（沒有 ffmpeg 就不補）。
- 測試：`run_cli` 會清掉 `VOICE_REPLY_*`，本機金鑰檔因此重新生效，有一項測試真的連了出去；現在測試一律換掉
  `urlopen`，忘記假造雲端引擎的測試會直接失敗。

2026-12-27（`fish-voice clone`，版本 0.8.1）：`POST /model` 建立私人聲音（`train_mode` fast，馬上能用），上傳時檔名改成
通用名稱，只在 profile 加 Fish 的欄位。實測一次：12 秒錄音加逐字稿建立成功，API 額度是 0 也能建立與念稿，額度沒有變動。
AGENT_LAZYPACK_VOICE_REPLY_REFERENCES_SOURCE_ADAPTATION_MD_6047167E40

# voice-reply/scripts/breeze_voice.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-reply/scripts/breeze_voice.py")"
cat > "{{SYNC_ROOT}}/skills/voice-reply/scripts/breeze_voice.py" <<'AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_BREEZE_VOICE_PY_B9E219E9A0'
#!/usr/bin/env python3
"""Breeze Blue setup helper for voice-reply.

Subcommands:
  save-key   Store the Breeze Blue API key without echoing it.
  balance    Show the credit balance and recent grants (free, no credits spent).
  clone      Upload a consented voice sample, save it as a private voice, and
             write <profiles dir>/<name>/breeze_voice.json for
             `voice-reply --breeze-profile <name>`.
"""

from __future__ import annotations

import argparse
import getpass
import json
import os
import subprocess
import sys
from datetime import date
from pathlib import Path

MAX_SAMPLE_BYTES = 5 * 1024 * 1024
SAMPLE_SUFFIXES = {".wav", ".mp3"}


def secrets_key_path() -> Path:
    configured = os.environ.get("VOICE_REPLY_BREEZE_KEY_FILE", "").strip()
    if configured:
        return Path(configured).expanduser()
    codex_home = Path(os.environ.get("CODEX_HOME", "") or Path.home() / ".codex").expanduser()
    return codex_home / "secrets" / "breeze_api_key"


def profiles_dir() -> Path:
    base = os.environ.get("VOICE_REPLY_PROFILES_DIR", "").strip()
    if base:
        return Path(base).expanduser()
    return Path.home() / ".codex/voxcpm2-voice-cloner/voices"


def load_key() -> str | None:
    value = os.environ.get("BREEZE_API_KEY", "").strip()
    if value:
        return value
    path = secrets_key_path()
    if path.is_file():
        return path.read_text(encoding="utf-8").strip() or None
    return None


def client():
    key = load_key()
    if not key:
        raise SystemExit(f"No Breeze key. Run: breeze-voice save-key  (expected at {secrets_key_path()})")
    from breeze_blue import BreezeBlue

    return BreezeBlue(api_key=key, timeout=180)


def read_clipboard() -> str:
    try:
        return subprocess.run(["pbpaste"], capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return ""


def cmd_save_key(args: argparse.Namespace) -> int:
    if args.from_clipboard:
        # The built-in browser pane of some agent apps does not reach the
        # system clipboard; copy the key from your normal browser.
        value = "".join(read_clipboard().split())
    else:
        if not sys.stdin.isatty():
            print("save-key needs an interactive terminal; or copy the key and use --from-clipboard.", file=sys.stderr)
            return 2
        value = "".join(getpass.getpass("Paste Breeze API key (hidden), then Enter: ").split())
    if not value.startswith("brz_"):
        print("That is not a Breeze key (expected brz_...). Nothing saved.", file=sys.stderr)
        return 1
    path = secrets_key_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    os.chmod(path.parent, 0o700)
    path.write_text(value, encoding="utf-8")
    os.chmod(path, 0o600)
    if args.from_clipboard:
        subprocess.run(["pbcopy"], input="", text=True, check=False)
    print(f"saved {path} (prefix {value[:4]}..., mode 600)")
    return 0


def cmd_balance(_: argparse.Namespace) -> int:
    data = client().account.balance()
    print(f"balance={data.get('balance')}")
    for item in data.get("topups", []) or []:
        print(f"grant {item.get('amount')} {item.get('description')} {item.get('created_at')}")
    print("Free plan: daily credits must be claimed by hand at https://breezeblue.ai/app/home")
    return 0


def cmd_clone(args: argparse.Namespace) -> int:
    if not args.consent:
        print("Refusing: pass --consent to confirm the speaker is you or has authorized this clone.", file=sys.stderr)
        return 2
    sample = Path(args.audio).expanduser()
    if not sample.is_file() or sample.suffix.lower() not in SAMPLE_SUFFIXES:
        print(f"Sample must be an existing .wav or .mp3 file: {sample}", file=sys.stderr)
        return 2
    if sample.stat().st_size > MAX_SAMPLE_BYTES:
        print("Sample is over Breeze Blue's 5 MB limit; trim it (only the first 60 s is used).", file=sys.stderr)
        return 2
    target = profiles_dir() / args.name / "breeze_voice.json"
    if target.exists() and not args.force:
        print(f"{target} already exists; pass --force to replace it.", file=sys.stderr)
        return 2
    if args.dry_run:
        print(f"dry-run clone name={args.name} sample={sample} profile={target} cost=100 credits")
        return 0

    api = client()
    preview = api.voices.create_clone_preview(name=args.name, file=sample)
    voice = api.voices.save_preview(
        generated_voice_id=preview["generated_voice_id"],
        voice_name=args.name,
        language_code=args.language,
    )
    profile = {
        "voice_id": voice["voice_id"],
        "gender": args.gender,
        "provider": "Breeze Blue",
        "source": sample.name,
        "created": date.today().isoformat(),
        "visibility": voice.get("visibility", "private"),
        "local_clone_consent": bool(args.local_clone_consent),
    }
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(profile, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"saved private voice profile {args.name} -> {target}")
    print(f'try: voice-reply --breeze-profile {args.name} "測試我的聲音"')
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="breeze-voice", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    save = sub.add_parser("save-key", help="store the API key without echoing it")
    save.add_argument("--from-clipboard", action="store_true", help="read the key from the macOS clipboard, then clear it")
    save.set_defaults(func=cmd_save_key)

    balance = sub.add_parser("balance", help="show credits (free call)")
    balance.set_defaults(func=cmd_balance)

    clone = sub.add_parser("clone", help="create a private cloned voice profile (100 credits)")
    clone.add_argument("--name", required=True, help="profile name, e.g. your own name")
    clone.add_argument("--audio", required=True, help="one-speaker .wav/.mp3, >= 3 s, <= 5 MB")
    clone.add_argument("--gender", required=True, choices=["female", "male"])
    clone.add_argument("--language", default="zh", help="language of the sample (default zh)")
    clone.add_argument("--consent", action="store_true", help="the speaker is you or authorized this clone")
    clone.add_argument("--local-clone-consent", action="store_true", help="also allow the local VoxCPM2 fallback for this profile")
    clone.add_argument("--force", action="store_true", help="replace an existing profile file")
    clone.add_argument("--dry-run", action="store_true")
    clone.set_defaults(func=cmd_clone)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_BREEZE_VOICE_PY_B9E219E9A0
chmod +x "{{SYNC_ROOT}}/skills/voice-reply/scripts/breeze_voice.py"

# voice-reply/scripts/delivery_limits.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-reply/scripts/delivery_limits.py")"
cat > "{{SYNC_ROOT}}/skills/voice-reply/scripts/delivery_limits.py" <<'AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_DELIVERY_LIMITS_PY_ECE856A917'
"""Numbers that voice_reply.py and verify_voice_delivery.py must agree on. Change them here only."""

TRUE_PEAK_MAX_DB = -1.5   # dBTP ceiling for a delivered voice file: the clone limiter aims under it, the check fails above it
AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_DELIVERY_LIMITS_PY_ECE856A917

# voice-reply/scripts/drama3_local.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-reply/scripts/drama3_local.py")"
cat > "{{SYNC_ROOT}}/skills/voice-reply/scripts/drama3_local.py" <<'AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_DRAMA3_LOCAL_PY_B716F58378'
#!/usr/bin/env python3
"""Fish Audio Drama 3 on your own machine, for `voice-reply --drama3-backend local`.

Two kinds of machine: an NVIDIA server (fish-speech or SGLang-Omni, reached over HTTP),
or a 48GB+ Apple Silicon Mac, where media-asset-kit's drama3 component runs the
community 4-bit MLX weights per line with no server at all (route and server "mlx").

Standard library only, so it also runs on a GPU host without voice-reply:
  ssh gpu-host 'python3 - check' < drama3_local.py

Subcommands:
  check   Probe this machine (OS, NVIDIA GPU or Apple Silicon, RAM, disk, Docker) and
          stop when it cannot run Drama 3. Exit 0 = a route fits, 3 = stop.
  plan    Print the install and start commands for the route that fits. Nothing
          is downloaded or installed by this script.
  voice   Register a consented reference voice for one gender (run where
          voice-reply runs). fish-speech servers get it uploaded and keep an ID.
  ping    Check that the server (or, for mlx, the local install) answers, and whether
          it is on this machine.
"""

from __future__ import annotations

import argparse
import ipaddress
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

# Upstream figures, read 2026-10-23: fish-speech docs/en/install.md (Drama 3 needs
# at least 48 GB for FP8, NVIDIA only, Linux or WSL); SGLang-Omni Drama 3 cookbook
# (int4 GPTQ weights take 20.8 GB, GPTQ-Marlin needs compute capability 8.0+);
# Hugging Face file lists (fishaudio/drama-3 41.5 GB, fishaudio/drama-3-int4 24.0 GB).
ROUTES = {
    "fish-speech": {
        "label": "官方 fish-speech 伺服器＋FP8 權重（fishaudio/drama-3）",
        "checkpoint": "fishaudio/drama-3", "weights_gb": 42, "min_vram": 44,
    },
    "sglang": {
        "label": "SGLang-Omni＋官方 int4 權重（fishaudio/drama-3-int4，進階、未實測）",
        "checkpoint": "fishaudio/drama-3-int4", "weights_gb": 24, "min_vram": 30,
    },
    # SGLang-Omni's Apple Silicon page (read 2026-11-25): 4-bit needs 48GB of unified memory,
    # 32GB machines only fit 3-bit. Measured 2026-11-26 on a 64GB Mac mini: one line peaked at
    # 25.8GB of MLX memory and took about 5 s including the model load.
    "mlx": {
        "label": "Apple Silicon Mac：media-asset-kit 的 drama3 元件（mlx-audio＋社群 4-bit 權重 mlx-community/fish-audio-drama-3-4bit）",
        "checkpoint": "mlx-community/fish-audio-drama-3-4bit", "weights_gb": 24, "min_ram": 48,
    },
}
# A 48 GB card reports 45-48 GiB, a 32 GB card about 31.8 GiB; the cut-offs sit below that.
# One port for both servers. Upstream defaults (8080, 8000) collide with common local
# services, e.g. the Google Workspace MCP of LazyPack Item 02 listens on 127.0.0.1:8000.
DEFAULT_PORT = 8091
IMAGE_HEADROOM_GB = 30  # Docker image and Python environment: an estimate, not measured.
MIN_GPUS_SPLIT = 4      # fish-speech spreads Drama 3 over up to four GPUs.


def run(cmd: list[str], timeout: int = 20) -> str | None:
    try:
        done = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout.strip() if done.returncode == 0 else None


# ---------------------------------------------------------------- detection

def detect_os() -> dict:
    system = platform.system()
    wsl = False
    if system == "Linux":
        try:
            wsl = "microsoft" in Path("/proc/version").read_text().lower()
        except OSError:
            pass
    return {"system": system, "wsl": wsl, "machine": platform.machine(), "detail": platform.platform()}


def detect_gpus() -> list[dict]:
    out = run(["nvidia-smi", "--query-gpu=name,memory.total,compute_cap,driver_version",
               "--format=csv,noheader,nounits"])
    gpus = []
    for line in (out or "").splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) >= 4 and parts[1].isdigit():
            try:
                cap = float(parts[2])
            except ValueError:
                cap = 0.0
            gpus.append({"name": parts[0], "vram_gb": round(int(parts[1]) / 1024, 1),
                         "compute_cap": cap, "driver": parts[3]})
    return sorted(gpus, key=lambda g: g["vram_gb"], reverse=True)


def detect_ram_gb(system: str) -> float:
    if system == "Darwin":
        size = run(["sysctl", "-n", "hw.memsize"])
        return round(int(size) / 2 ** 30, 1) if size and size.isdigit() else 0.0
    try:
        info = Path("/proc/meminfo").read_text()
        return round(int(re.search(r"MemTotal:\s+(\d+)", info).group(1)) / 2 ** 20, 1)
    except (OSError, AttributeError):
        return 0.0


def detect_disk_gb() -> float:
    home = Path(os.environ.get("DRAMA3_HOME", "") or Path.home())
    try:
        return round(shutil.disk_usage(str(home if home.exists() else Path.home())).free / 2 ** 30)
    except OSError:
        return 0.0


def detect_docker() -> dict:
    if not shutil.which("docker"):
        return {"docker": False, "nvidia_runtime": False}
    runtimes = run(["docker", "info", "--format", "{{json .Runtimes}}"]) or ""
    return {"docker": True, "nvidia_runtime": "nvidia" in runtimes}


def detect() -> dict:
    os_info = detect_os()
    return {"os": os_info, "gpus": detect_gpus(), "ram_gb": detect_ram_gb(os_info["system"]),
            "disk_free_gb": detect_disk_gb(), **detect_docker()}


def assumed(raw: str) -> dict:
    """Test hook: a hardware report from JSON instead of probing this machine."""
    data = json.loads(raw)
    gpus = [{"name": g.get("name", "assumed GPU"), "vram_gb": float(g.get("vram_gb", 0)),
             "compute_cap": float(g.get("compute_cap", 8.9)), "driver": "assumed"}
            for g in data.get("gpus", [])]
    system = data.get("os", "Linux")
    machine = data.get("machine", "arm64" if system == "Darwin" else "x86_64")
    return {"os": {"system": system, "wsl": bool(data.get("wsl")), "machine": machine, "detail": "assumed"},
            "gpus": sorted(gpus, key=lambda g: g["vram_gb"], reverse=True),
            "ram_gb": float(data.get("ram_gb", 0)), "disk_free_gb": float(data.get("disk_free_gb", 0)),
            "docker": bool(data.get("docker", True)), "nvidia_runtime": bool(data.get("nvidia_runtime", True))}


# ---------------------------------------------------------------- evaluation

def evaluate_mac(hw: dict) -> dict:
    """A Mac never runs the NVIDIA servers; a 48GB+ Apple Silicon Mac runs the MLX weights in-process."""
    blockers, notes, spec = [], [], ROUTES["mlx"]
    if hw["os"].get("machine") != "arm64":
        blockers.append("Intel Mac：沒有 CUDA，也不能跑 MLX；改用 NVIDIA 主機")
    elif hw["ram_gb"] < spec["min_ram"]:
        blockers.append(f"統一記憶體 {hw['ram_gb']}GB：Mac 的 4-bit 版要 {spec['min_ram']}GB 以上"
                        "（SGLang-Omni 的 Apple Silicon 頁面；32GB 只放得下 3-bit，不在本流程內）")
    else:
        notes.append("社群移植的 MLX 4-bit 權重（不是 Fish 官方發布）；實測一句話記憶體峰值約 26GB，"
                     "跑的時候不要同時開 ACE-Step 或本機改圖")
        need = spec["weights_gb"] + 4
        if hw["disk_free_gb"] < need:
            blockers.append(f"硬碟只剩 {hw['disk_free_gb']:.0f}GB：權重約 {spec['weights_gb']}GB，加上環境估計要 {need}GB 以上")
    return {"route": None if blockers else "mlx", "blockers": blockers, "notes": notes,
            "best_gpu": None, "gpu_count": 0}


def evaluate(hw: dict) -> dict:
    blockers, notes = [], []
    system = hw["os"]["system"]
    if system == "Darwin":
        return evaluate_mac(hw)
    if system == "Windows":
        blockers.append("官方只支援 Linux 與 WSL：請在 WSL2 的 Ubuntu 裡執行本檢查與安裝")
    elif system != "Linux":
        blockers.append(f"不支援的作業系統：{system}")
    elif hw["os"]["wsl"]:
        notes.append("WSL2：官方列為支援；GPU 要在 Windows 端裝好 NVIDIA 驅動，WSL 裡不用另裝驅動")

    gpus = hw["gpus"]
    best = gpus[0] if gpus else None
    split = sum(g["vram_gb"] for g in gpus[:MIN_GPUS_SPLIT])
    route = None
    if not gpus:
        blockers.append("找不到 NVIDIA 顯卡（nvidia-smi 沒有回應）")
    elif best["vram_gb"] >= ROUTES["fish-speech"]["min_vram"]:
        route = "fish-speech"
    elif len(gpus) > 1 and split >= ROUTES["fish-speech"]["min_vram"]:
        route = "fish-speech"
        notes.append(f"單張顯卡不到 48GB，改用 {min(len(gpus), MIN_GPUS_SPLIT)} 張合計 {split:.0f}GB：fish-speech 可以分散到最多四張卡（官方寫給舊顯卡用，本流程未實測）")
    elif best["vram_gb"] >= ROUTES["sglang"]["min_vram"] and best["compute_cap"] >= 8.0:
        route = "sglang"
        notes.append("顯示記憶體不到 48GB：只能用 int4 權重＋SGLang-Omni。官方沒寫 int4 的最低顯示記憶體（權重佔 20.8GB），32GB 顯卡未實測")
    else:
        blockers.append(f"最大的顯卡只有 {best['vram_gb']}GB：FP8 要 48GB 以上，int4 至少要 32GB 級、運算能力 8.0 以上的顯卡")

    if best and best["compute_cap"] and best["compute_cap"] < 8.0:
        notes.append(f"{best['name']} 運算能力 {best['compute_cap']}（早於 SM80）：Drama 3 會改用 float16，官方寫明這條路還沒在實機測過")
    if route:
        need = ROUTES[route]["weights_gb"] + IMAGE_HEADROOM_GB
        if hw["disk_free_gb"] < need:
            blockers.append(f"硬碟只剩 {hw['disk_free_gb']:.0f}GB：權重約 {ROUTES[route]['weights_gb']}GB，加上映像檔與環境估計要 {need}GB 以上")
        if not hw.get("docker"):
            notes.append("找不到 Docker：官方建議用 Docker 跑；也可以照上游文件從原始碼安裝")
        elif not hw.get("nvidia_runtime"):
            notes.append("Docker 沒有 NVIDIA runtime：要先裝 NVIDIA Container Toolkit，容器才看得到顯卡")
    if hw["ram_gb"] and hw["ram_gb"] < 32:
        notes.append(f"系統記憶體 {hw['ram_gb']}GB：官方沒寫需求，載入 40GB 級的權重建議 32GB 以上")
    return {"route": None if blockers else route, "blockers": blockers, "notes": notes,
            "best_gpu": best, "gpu_count": len(gpus)}


def print_report(hw: dict, ev: dict) -> None:
    best = ev["best_gpu"]
    print(f"os={hw['os']['system']}{' (WSL)' if hw['os']['wsl'] else ''} ram={hw['ram_gb']}GB disk_free={hw['disk_free_gb']:.0f}GB")
    if hw["os"]["system"] == "Darwin":
        print(f"gpu={'Apple Silicon (unified memory)' if hw['os'].get('machine') == 'arm64' else 'none'}")
    else:
        print(f"gpu={best['name'] + ' ' + str(best['vram_gb']) + 'GB' if best else 'none'} count={ev['gpu_count']}")
    for item in ev["blockers"]:
        print(f"STOP: {item}")
    for item in ev["notes"]:
        print(f"note: {item}")
    if ev["route"]:
        print(f"ok route={ev['route']}: {ROUTES[ev['route']]['label']}")
    else:
        print("verdict=stop：這台跑不動 Drama 3 本機版，不要下載權重")


def cmd_check(args: argparse.Namespace) -> int:
    hw = assumed(args.assume_hardware) if args.assume_hardware else detect()
    ev = evaluate(hw)
    if args.json:
        print(json.dumps({"hardware": hw, **ev}, ensure_ascii=False, indent=2))
    else:
        print_report(hw, ev)
    return 0 if ev["route"] else 3


def print_license(spec: dict) -> None:
    print("# 權重下載約 %dGB。授權：Fish Audio Community License（研究與非商用免費；年營收低於 US$500,000 可商用；" % spec["weights_gb"])
    print("# 對外提供 TTS 服務要另外簽約；不得未經同意模仿真人聲音；不得移除浮水印）。")


def kit_path() -> Path | None:
    """media-asset-kit sits next to voice-reply in the shared skills folder (absent when piped over ssh)."""
    try:
        kit = Path(__file__).resolve().parents[2] / "media-asset-kit" / "scripts" / "media_kit.py"
    except (IndexError, OSError):
        return None
    return kit if kit.is_file() else None


def media_kit_home() -> Path:
    """Same lookup as media_kit.py default_home() on macOS."""
    env = os.environ.get("MEDIA_KIT_HOME", "").strip()
    if env:
        return Path(env).expanduser()
    data = os.environ.get("AGENT_DATA_HOME", "").strip()
    return (Path(data).expanduser() if data else Path.home() / ".local/share/agent-tools") / "media-asset-kit"


def print_mac_plan() -> int:
    spec = ROUTES["mlx"]
    kit = kit_path()
    kit_cmd = f'python3 "{kit}"' if kit else "python3 <media-asset-kit>/scripts/media_kit.py"
    print(f"# Drama 3 本機：{spec['label']}")
    print_license(spec)
    print(f"{kit_cmd} install drama3          # 先列下載量，使用者同意後再加 --yes")
    print(f"{kit_cmd} install drama3 --yes")
    print("drama3-local voice --server mlx --gender female --audio <wav> --text-file <txt> --name <label> --consent")
    print('voice-reply --engine drama3 --drama3-backend local --voice-gender female "測試本機 Drama 3"')
    print("# 不用開伺服器、不佔 port；每句話載入一次模型（約 5 秒），文字與參考音都留在這台 Mac。")
    return 0


def cmd_plan(args: argparse.Namespace) -> int:
    hw = assumed(args.assume_hardware) if args.assume_hardware else detect()
    ev = evaluate(hw)
    if not ev["route"]:
        print_report(hw, ev)
        return 3
    route = args.route if args.route != "auto" else ev["route"]
    if (route == "mlx") != (ev["route"] == "mlx"):
        print("STOP: Mac 跑不了 fish-speech／SGLang-Omni（沒有 CUDA），請用 --route mlx 或 auto" if ev["route"] == "mlx"
              else "STOP: mlx 只給 48GB 以上的 Apple Silicon Mac；這台請用 --route auto", file=sys.stderr)
        return 3
    if route == "mlx":
        return print_mac_plan()
    if route == "fish-speech" and ev["route"] != "fish-speech":
        print("STOP: 這台的顯示記憶體不夠跑 FP8，請用 --route sglang 或 auto", file=sys.stderr)
        return 3
    spec = ROUTES[route]
    port = DEFAULT_PORT
    gpus = "device=0" if ev["best_gpu"]["vram_gb"] >= spec["min_vram"] and ev["best_gpu"]["compute_cap"] >= 8.9 else "all"
    print(f"# Drama 3 本機伺服器：{spec['label']}")
    print_license(spec)
    print("uv tool install --upgrade huggingface_hub   # 提供 hf 指令")
    print("mkdir -p ~/drama3/checkpoints ~/drama3/references && cd ~/drama3")
    if route == "fish-speech":
        print(f"hf download {spec['checkpoint']} --local-dir checkpoints/drama-3")
        print(f"docker run -d --name drama3 --restart unless-stopped --gpus {gpus} \\")
        print('  -v "$HOME/drama3/checkpoints:/app/checkpoints" -v "$HOME/drama3/references:/app/references" \\')
        print(f"  -e LLAMA_CHECKPOINT_PATH=checkpoints/drama-3 -p 127.0.0.1:{port}:8080 \\")
        print("  fishaudio/fish-speech:server-cuda")
        print(f"curl -s http://127.0.0.1:{port}/v1/health   # 回 {{\"status\":\"ok\"}} 就是好了（第一次載入權重要幾分鐘）")
    else:
        print(f"hf download {spec['checkpoint']}")
        print("# 以下照 SGLang-Omni 官方 CUDA 安裝頁的 Docker 路線（上游映像檔只有會變動的 dev 標籤）：")
        print("docker run -it --shm-size 32g --gpus all --ipc host --network host \\")
        print('  -v "$HOME/.cache/huggingface:/root/.cache/huggingface" hongccc/sglang-omni:dev /bin/zsh')
        print("# 容器內（sglang-omni 只支援 Python 3.11–3.12，所以指定 3.12）：")
        print("uv venv .venv -p 3.12 && source .venv/bin/activate")
        print('uv pip install --prerelease=allow --upgrade "sglang-omni[fishaudio]"')
        print(f"sgl-omni serve --model-path {spec['checkpoint']} --port {port}")
        print("# --network host 會讓別台電腦也連得到這個 port：只在可信任的網路使用，或用防火牆擋住")
    print(f"# Mac 端連線：同一台用 http://127.0.0.1:{port}；從 Mac 連 GPU 主機時建議 ssh -N -L {port}:127.0.0.1:{port} <gpu-host>")
    return 0


# ---------------------------------------------------------------- client side

def config_path() -> Path:
    configured = os.environ.get("VOICE_REPLY_DRAMA3_CONFIG", "").strip()
    if configured:
        return Path(configured).expanduser()
    home = os.environ.get("VOICE_REPLY_HOME", "").strip()
    return (Path(home).expanduser() if home else Path.home() / ".codex/voice-reply") / "drama3_voices.json"


def load_config() -> dict:
    try:
        data = json.loads(config_path().read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def local_settings(config: dict, url: str | None = None, server: str | None = None) -> tuple[str, str]:
    local = config.get("local") or {}
    server = server or os.environ.get("VOICE_REPLY_DRAMA3_LOCAL_SERVER", "").strip() or local.get("server") or "fish-speech"
    url = url or os.environ.get("VOICE_REPLY_DRAMA3_LOCAL_URL", "").strip() or local.get("url") or f"http://127.0.0.1:{DEFAULT_PORT}"
    return server, url.rstrip("/")


def is_loopback(url: str) -> bool:
    host = urllib.parse.urlparse(url).hostname or ""
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def local_key() -> str | None:
    value = os.environ.get("VOICE_REPLY_DRAMA3_LOCAL_KEY", "").strip()
    path = Path.home() / ".codex/secrets/fish_local_api_key"
    if not value and path.is_file():
        value = path.read_text(encoding="utf-8").strip()
    return value or None


def server_request(url: str, data: bytes | None = None, headers: dict | None = None, method: str | None = None):
    request = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    key = local_key()
    if key:
        request.add_header("Authorization", f"Bearer {key}")
    return urllib.request.urlopen(request, timeout=300)


def form(fields: dict, file_field: tuple[str, Path] | None = None) -> tuple[bytes, str]:
    boundary = uuid.uuid4().hex
    parts = [f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n'
             f"Content-Type: text/plain; charset=utf-8\r\n\r\n{v}\r\n".encode() for k, v in fields.items()]
    if file_field:
        name, path = file_field
        mime = "audio/mpeg" if path.suffix.lower() == ".mp3" else "audio/wav"
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"; filename="{path.name}"\r\n'
                     f"Content-Type: {mime}\r\n\r\n".encode() + path.read_bytes() + b"\r\n")
    parts.append(f"--{boundary}--\r\n".encode())
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


def upload_reference(url: str, ref_id: str, audio: Path, text: str, replace: bool) -> None:
    """fish-speech keeps saved voices under /app/references; voice-reply then sends only the ID."""
    if replace:
        body, ctype = form({"reference_id": ref_id})
        try:
            server_request(f"{url}/v1/references/delete", body, {"Content-Type": ctype}, "DELETE").close()
        except urllib.error.HTTPError:
            pass  # nothing saved under this ID yet
    body, ctype = form({"id": ref_id, "text": text}, ("audio", audio))
    try:
        with server_request(f"{url}/v1/references/add", body, {"Content-Type": ctype, "Accept": "application/json"}) as response:
            reply = json.load(response)
    except urllib.error.HTTPError as exc:
        if exc.code == 409:
            raise SystemExit(f"{ref_id} is already saved on the server; rerun with --replace to swap it.")
        raise SystemExit(f"server refused the reference: HTTP {exc.code} {exc.read()[:200].decode('utf-8', 'replace')}")
    if not reply.get("success"):
        raise SystemExit(f"server refused the reference: {reply.get('message')}")


def cmd_voice(args: argparse.Namespace) -> int:
    if not args.consent:
        print("Refusing: pass --consent to confirm the speaker is you, has authorized this use, or is a designed (non-real) voice.", file=sys.stderr)
        return 2
    audio = Path(args.audio).expanduser().resolve()
    text = Path(args.text_file).expanduser().read_text(encoding="utf-8").strip()
    if not audio.is_file() or audio.suffix.lower() not in {".wav", ".mp3"} or not text:
        print("Need an existing .wav/.mp3 reference (60 s or shorter) and a non-empty transcript file.", file=sys.stderr)
        return 2
    config = load_config()
    server, url = local_settings(config, args.url, args.server)
    entry = {"name": args.name, "ref_audio": str(audio), "ref_text": text, "consent": True}
    if server == "fish-speech":
        ref_id = re.sub(r"[^A-Za-z0-9_-]+", "-", f"voice-reply-{args.gender}").strip("-")
        if args.dry_run:
            print(f"dry-run upload {audio.name} to {url}/v1/references/add as {ref_id}")
        else:
            upload_reference(url, ref_id, audio, text, args.replace)
        entry["reference_id"] = ref_id
    if args.dry_run:
        print(f"dry-run would save local {args.gender}={args.name} server={server} url={url} -> {config_path()}")
        return 0
    local = config.setdefault("local", {})
    local.update({"server": server, args.gender: entry})
    if server != "mlx":  # mlx has no server, so it keeps no URL
        local["url"] = url
    path = config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"saved local {args.gender}={args.name} server={server} -> {path}")
    print(f'try: voice-reply --engine drama3 --drama3-backend local --voice-gender {args.gender} "測試本機 Drama 3"')
    return 0


def looks_like_drama3(server: str, url: str) -> tuple[bool, str]:
    """Something else may own the port (a 200 alone proves nothing), so check what answers."""
    if server == "mlx":
        home = media_kit_home()
        ready = (home / "drama3" / "model" / "config.json").is_file() and (home / "mlx-audio" / "venv" / "bin" / "python").exists()
        return ready, f"media-asset-kit drama3 {'installed' if ready else 'missing'} under {home}"
    try:
        if server == "fish-speech":
            with server_request(url + "/v1/health") as response:
                healthy = json.load(response).get("status") == "ok"
            with server_request(url + "/v1/tts/defaults") as response:
                json.load(response)
            return healthy, "fish-speech /v1/health and /v1/tts/defaults answered"
        with server_request(url + "/v1/models") as response:
            served = json.dumps(json.load(response)).lower()
        return "drama" in served, "SGLang-Omni /v1/models " + ("lists Drama 3" if "drama" in served else "does not list Drama 3")
    except (urllib.error.URLError, OSError, ValueError) as exc:
        return False, f"{type(exc).__name__}: {exc}"


def cmd_ping(args: argparse.Namespace) -> int:
    server, url = local_settings(load_config(), args.url, args.server)
    if server == "mlx":
        ok, detail = looks_like_drama3(server, url)
        if ok:
            print(f"ok server=mlx host=this-machine（不開伺服器，文字不離開這台 Mac） ({detail})")
            return 0
        print(f"not-ready server=mlx: {detail}. Run media_kit.py install drama3 first.", file=sys.stderr)
        return 1
    where = "loopback（文字不離開這台電腦，除非這個 port 是 SSH 轉接到別台）" if is_loopback(url) else "remote（文字會送到那台機器）"
    ok, detail = looks_like_drama3(server, url)
    if ok:
        print(f"ok server={server} url={url} host={where} ({detail})")
        return 0
    print(f"not-drama3 server={server} url={url}: {detail}. Something else may be using this port, or the server is still loading.", file=sys.stderr)
    return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="drama3-local", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    for name, func, text in (("check", cmd_check, "can this machine run Drama 3?"),
                             ("plan", cmd_plan, "print install and start commands")):
        p = sub.add_parser(name, help=text)
        p.add_argument("--assume-hardware", help='test hook, e.g. \'{"os":"Linux","gpus":[{"vram_gb":48}],"ram_gb":64,"disk_free_gb":200}\'')
        p.set_defaults(func=func)
    sub.choices["check"].add_argument("--json", action="store_true")
    sub.choices["plan"].add_argument("--route", choices=["auto", *ROUTES], default="auto")

    voice = sub.add_parser("voice", help="register a consented reference voice for one gender")
    voice.add_argument("--gender", required=True, choices=["female", "male"])
    voice.add_argument("--audio", required=True, help="one speaker, .wav or .mp3, 60 s or shorter")
    voice.add_argument("--text-file", required=True, help="exact transcript of the reference audio")
    voice.add_argument("--name", required=True, help="label voice-reply prints, e.g. 我的聲音")
    voice.add_argument("--consent", action="store_true")
    voice.add_argument("--replace", action="store_true", help="fish-speech: replace the voice already saved for this gender")
    voice.add_argument("--dry-run", action="store_true")
    ping = sub.add_parser("ping", help="is the server up, and is it on this machine?")
    for p in (voice, ping):
        p.add_argument("--url", help="server URL; default from the config or 127.0.0.1")
        p.add_argument("--server", choices=list(ROUTES), help="server type; default fish-speech")
    voice.set_defaults(func=cmd_voice)
    ping.set_defaults(func=cmd_ping)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_DRAMA3_LOCAL_PY_B716F58378
chmod +x "{{SYNC_ROOT}}/skills/voice-reply/scripts/drama3_local.py"

# voice-reply/scripts/fish_voice.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-reply/scripts/fish_voice.py")"
cat > "{{SYNC_ROOT}}/skills/voice-reply/scripts/fish_voice.py" <<'AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_FISH_VOICE_PY_72FFBA1EC1'
#!/usr/bin/env python3
"""Fish Audio setup helper for voice-reply (the Fish step of the routes, and Drama 3).

Subcommands:
  save-key   Store the Fish Audio API key without echoing it.
  balance    Show the API credit (free call, nothing spent).
  voices     List Fish Audio's own Chinese voices; --samples DIR downloads
             their free preview clips for listening.
  pick       Save the picked female or male voice to the private config
             that voice-reply's Fish step and `--engine drama3` read.
  clone      Upload a consented recording as a private Fish Audio voice and add
             its ID to an existing cloud voice profile (breeze_voice.json).
"""

from __future__ import annotations

import argparse
import getpass
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import date
from pathlib import Path

API = "https://api.fish.audio"
# Author of the voices Fish Audio publishes itself ("Fish Official"). User-uploaded
# public voices are often clones of real people, so the list stays on these by default.
FISH_OFFICIAL_AUTHOR_ID = "d8b0991f96b44e489422ca2ddf0bd31d"
ACCENT_TAGS = ("zh-tw", "zh-cn", "yue-hk")
KEY_PATTERN = re.compile(r"[A-Za-z0-9_\-]{20,128}")


def key_path() -> Path:
    configured = os.environ.get("VOICE_REPLY_FISH_KEY_FILE", "").strip()
    if configured:
        return Path(configured).expanduser()
    return Path.home() / ".codex" / "secrets" / "fish_audio_api_key"


def config_path() -> Path:
    configured = os.environ.get("VOICE_REPLY_DRAMA3_CONFIG", "").strip()
    if configured:
        return Path(configured).expanduser()
    home = os.environ.get("VOICE_REPLY_HOME", "").strip()
    return (Path(home).expanduser() if home else Path.home() / ".codex/voice-reply") / "drama3_voices.json"


def load_key() -> str | None:
    value = os.environ.get("FISH_API_KEY", "").strip()
    if value:
        return value
    path = key_path()
    if path.is_file():
        return path.read_text(encoding="utf-8").strip() or None
    return None


def get_json(path: str, params: dict | None = None, auth: bool = False) -> dict:
    url = f"{API}{path}" + (f"?{urllib.parse.urlencode(params, doseq=True)}" if params else "")
    request = urllib.request.Request(url, headers={"User-Agent": "voice-reply"})
    key = load_key() if auth else None
    if auth:
        if not key:
            raise SystemExit(f"No Fish Audio key. Run: fish-voice save-key --from-clipboard  (expected at {key_path()})")
        request.add_header("Authorization", f"Bearer {key}")
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")[:200]
        if key:
            body = body.replace(key, "[redacted]")
        raise SystemExit(f"fish-api-error:HTTP {exc.code}:{' '.join(body.split())}")


def read_clipboard() -> str:
    try:
        return subprocess.run(["pbpaste"], capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return ""


def cmd_save_key(args: argparse.Namespace) -> int:
    if args.from_clipboard:
        # Copy the key in your normal browser: an agent app's built-in browser
        # pane may not reach the system clipboard.
        value = "".join(read_clipboard().split())
    else:
        if not sys.stdin.isatty():
            print("save-key needs an interactive terminal; or copy the key and use --from-clipboard.", file=sys.stderr)
            return 2
        value = "".join(getpass.getpass("Paste Fish Audio API key (hidden), then Enter: ").split())
    # Fish Audio keys look like sk-fish-...; refuse other providers' keys (sk-ant-, brz_, gsk_, ...).
    other_provider = value.startswith(("brz_", "gsk_", "sk_")) or (value.startswith("sk-") and not value.startswith("sk-fish-"))
    if not KEY_PATTERN.fullmatch(value) or other_provider:
        print("That does not look like a Fish Audio API key. Nothing saved.", file=sys.stderr)
        return 1
    path = key_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    os.chmod(path.parent, 0o700)
    path.write_text(value, encoding="utf-8")
    os.chmod(path, 0o600)
    if args.from_clipboard:
        subprocess.run(["pbcopy"], input="", text=True, check=False)
    print(f"saved {path} ({len(value)} characters, mode 600)")
    return 0


def cmd_balance(_: argparse.Namespace) -> int:
    data = get_json("/wallet/self/api-credit", auth=True)
    print(f"api_credit_usd={data.get('credit')} cumulative_top_up_usd={data.get('cumulative_top_up')}")
    plan = get_json("/wallet/self/package", auth=True)
    # Measured 2026-10-19: with 0 API credit, /v1/tts answers 402 even while the web plan has credits.
    print(f"web_plan={plan.get('type')} web_credits={plan.get('balance')} (the API cannot spend these)")
    print("Top up API credit at https://fish.audio/app/developers")
    return 0


def official_voices(gender: str | None, accent: str | None, all_authors: bool) -> list[dict]:
    params = {"language": "zh", "page_size": 100, "sort_by": "score"}
    if not all_authors:
        params["author_id"] = FISH_OFFICIAL_AUTHOR_ID
    items = get_json("/model", params).get("items", [])
    tags = lambda item: set(item.get("tags") or [])
    if gender:
        items = [item for item in items if gender in tags(item)]
    if accent:
        items = [item for item in items if accent in tags(item)]
    return items


def cmd_voices(args: argparse.Namespace) -> int:
    items = official_voices(args.gender, args.accent, args.all_authors)
    target = Path(args.samples).expanduser() if args.samples else None
    if target:
        target.mkdir(parents=True, exist_ok=True)
    for item in items:
        tag_set = set(item.get("tags") or [])
        gender = "female" if "female" in tag_set else "male" if "male" in tag_set else "-"
        accent = next((tag for tag in ACCENT_TAGS if tag in tag_set), "-")
        print(f"{item['_id']}\t{gender}\t{accent}\t{item.get('title')}")
        samples = item.get("samples") or []
        if target and samples and samples[0].get("audio"):
            name = re.sub(r"[^\w.-]+", "-", str(item.get("title"))).strip("-") or item["_id"]
            urllib.request.urlretrieve(samples[0]["audio"], target / f"{name}.mp3")
    if target:
        print(f"free preview clips -> {target} (made by Fish Audio, not necessarily with Drama 3)")
    return 0


def cmd_pick(args: argparse.Namespace) -> int:
    voice_id, name = args.voice_id, args.label
    if not voice_id:
        matches = [item for item in official_voices(None, None, False) if args.name in str(item.get("title"))]
        if len(matches) != 1:
            print(f"Need exactly one Fish Official voice matching {args.name!r}; found {len(matches)}. Use --voice-id.", file=sys.stderr)
            return 2
        voice_id, name = matches[0]["_id"], matches[0]["title"]
    path = config_path()
    try:
        config = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        config = {}
    config[args.gender] = {"voice_id": voice_id, "name": name or args.gender}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"saved {args.gender}={config[args.gender]['name']} -> {path}")
    print(f'try: voice-reply --engine drama3 --voice-gender {args.gender} "測試 Drama 3 的聲音"')
    return 0


CLONE_TYPES = {".wav": "audio/wav", ".mp3": "audio/mpeg", ".m4a": "audio/mp4", ".opus": "audio/ogg"}
MAX_CLONE_BYTES = 20 * 1024 * 1024


def profiles_dir() -> Path:
    configured = os.environ.get("VOICE_REPLY_PROFILES_DIR", "").strip()
    return Path(configured).expanduser() if configured else Path.home() / ".codex/voxcpm2-voice-cloner/voices"


def form_body(fields: dict, sample: Path) -> tuple[bytes, str]:
    """(body, content type) of the create-voice form. The recording goes up under a generic file name."""
    boundary, suffix = uuid.uuid4().hex, sample.suffix.lower()
    parts = [f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode("utf-8")
             for name, value in fields.items()]
    parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="voices"; filename="sample{suffix}"\r\n'
                 f"Content-Type: {CLONE_TYPES[suffix]}\r\n\r\n".encode("utf-8") + sample.read_bytes() + b"\r\n")
    return b"".join(parts) + f"--{boundary}--\r\n".encode("ascii"), f"multipart/form-data; boundary={boundary}"


def create_voice(title: str, sample: Path, text: str) -> dict:
    """POST /model: one private voice, ready at once (train_mode fast)."""
    key = load_key()
    if not key:
        raise SystemExit(f"No Fish Audio key. Run: fish-voice save-key --from-clipboard  (expected at {key_path()})")
    fields = {"type": "tts", "title": title, "train_mode": "fast", "visibility": "private"}
    if text:
        fields["texts"] = text
    body, content_type = form_body(fields, sample)
    request = urllib.request.Request(f"{API}/model", data=body,
                                     headers={"Authorization": f"Bearer {key}", "Content-Type": content_type})
    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        detail = " ".join(exc.read().decode("utf-8", "replace").split()).replace(key, "[redacted]")[:200]
        raise SystemExit(f"fish-clone-failed:HTTP {exc.code}:{detail or 'no-body'}")
    except (OSError, ValueError) as exc:
        # The voice may exist although the answer was lost: look before running it again.
        raise SystemExit(f"fish-clone-failed:{type(exc).__name__} how=look for the voice on https://fish.audio "
                         "before trying again, so it is not made twice")


def cmd_clone(args: argparse.Namespace) -> int:
    if not args.consent:
        print("Refusing: pass --consent to confirm the speaker is you or agreed to this upload. Fish Audio's terms "
              "let it train on uploaded recordings.", file=sys.stderr)
        return 2
    sample = Path(args.audio).expanduser()
    if not sample.is_file() or sample.suffix.lower() not in CLONE_TYPES:
        print(f"The recording must be an existing {' / '.join(CLONE_TYPES)} file: {sample}", file=sys.stderr)
        return 2
    if sample.stat().st_size > MAX_CLONE_BYTES:
        print("The recording is over 20 MB; 10 to 90 seconds of one clear speaker is enough.", file=sys.stderr)
        return 2
    target = profiles_dir() / args.name / "breeze_voice.json"
    try:
        profile = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"No readable voice profile at {target} ({type(exc).__name__}). Make it first: "
              f"breeze-voice clone --name {args.name} ...", file=sys.stderr)
        return 2
    if not isinstance(profile, dict) or not str(profile.get("voice_id") or "").strip():
        # voice-reply reads a profile without a cloud voice_id as local-only: the speaker agreed to this machine only.
        print(f"{args.name} is a local-only profile (no cloud voice_id), so its recording is not uploaded.", file=sys.stderr)
        return 2
    if profile.get("fish_voice_id") and not args.force:
        print(f"{args.name} already has a Fish Audio voice; pass --force to make a new one.", file=sys.stderr)
        return 2
    text = Path(args.text_file).expanduser().read_text(encoding="utf-8").strip() if args.text_file else ""
    if args.dry_run:
        print(f"dry-run clone name={args.name} recording={sample.name} transcript={len(text)} characters visibility=private")
        return 0
    voice = create_voice(args.title or args.name, sample, text)
    voice_id = str(voice.get("_id") or "").strip()
    if not voice_id:
        print("fish-clone-failed:no voice ID in the answer", file=sys.stderr)
        return 1
    profile = json.loads(target.read_text(encoding="utf-8"))  # again right before writing: only the Fish keys change
    profile.update({"fish_voice_id": voice_id, "fish_source": sample.name, "fish_created": date.today().isoformat(),
                    "fish_visibility": str(voice.get("visibility") or "unknown")})
    target.write_text(json.dumps(profile, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"saved the Fish Audio voice of {args.name}: state={voice.get('state')} visibility={voice.get('visibility')}")
    if voice.get("visibility") != "private":
        print("WARNING: Fish Audio did not report the voice as private; check it on https://fish.audio", file=sys.stderr)
        return 1
    print(f'try: voice-reply --breeze-profile {args.name} --clone-engine fish "測試我的聲音"')
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="fish-voice", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    save = sub.add_parser("save-key", help="store the API key without echoing it")
    save.add_argument("--from-clipboard", action="store_true", help="read the key from the macOS clipboard, then clear it")
    save.set_defaults(func=cmd_save_key)

    balance = sub.add_parser("balance", help="show API credit (free call)")
    balance.set_defaults(func=cmd_balance)

    voices = sub.add_parser("voices", help="list Fish Audio's own Chinese voices (no key needed)")
    voices.add_argument("--gender", choices=["female", "male"])
    voices.add_argument("--accent", choices=ACCENT_TAGS, help="e.g. zh-tw for a Taiwanese accent")
    voices.add_argument("--samples", help="download the free preview clips into this folder")
    voices.add_argument("--all-authors", action="store_true", help="include user-uploaded voices (check consent before use)")
    voices.set_defaults(func=cmd_voices)

    pick = sub.add_parser("pick", help="save the voice voice-reply uses for a gender (Fish step and --engine drama3)")
    pick.add_argument("--gender", required=True, choices=["female", "male"])
    which = pick.add_mutually_exclusive_group(required=True)
    which.add_argument("--name", help="part of a Fish Official voice title, e.g. Shihan")
    which.add_argument("--voice-id", help="any voice ID you are allowed to use")
    pick.add_argument("--label", help="name to print for a --voice-id voice")
    pick.set_defaults(func=cmd_pick)

    clone = sub.add_parser("clone", help="add a private Fish Audio voice to an existing cloud voice profile")
    clone.add_argument("--name", required=True, help="profile name, as in voice-reply --breeze-profile")
    clone.add_argument("--audio", required=True, help="the speaker's own recording: one speaker, 10 seconds or more")
    clone.add_argument("--text-file", help="exact transcript of the recording (Fish Audio transcribes it when left out)")
    clone.add_argument("--title", help="title on Fish Audio (default: the profile name)")
    clone.add_argument("--consent", action="store_true", help="the speaker is you or agreed to this upload")
    clone.add_argument("--force", action="store_true", help="make a new voice although the profile has one")
    clone.add_argument("--dry-run", action="store_true", help="show what would be sent without uploading")
    clone.set_defaults(func=cmd_clone)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_FISH_VOICE_PY_72FFBA1EC1
chmod +x "{{SYNC_ROOT}}/skills/voice-reply/scripts/fish_voice.py"

# voice-reply/scripts/install_voice_reply.sh
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-reply/scripts/install_voice_reply.sh")"
cat > "{{SYNC_ROOT}}/skills/voice-reply/scripts/install_voice_reply.sh" <<'AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_INSTALL_VOICE_REPLY_SH_81825105CB'
#!/usr/bin/env bash
set -euo pipefail

CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"
PYTHON_TOOLS_HOME="${PYTHON_TOOLS_HOME:-$CODEX_HOME/python-tools}"
RUNTIME_HOME="${VOICE_REPLY_HOME:-$CODEX_HOME/voice-reply}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SKILL_DIR="${VOICE_REPLY_SKILL_DIR:-$(dirname "$SCRIPT_DIR")}"
PYTHON_BIN="${PYTHON_BIN:-python3}"

# breeze-blue needs Python 3.10 or newer; macOS system python3 may be older.
python_ok() {
  "$1" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)' 2>/dev/null
}

if ! python_ok "$PYTHON_BIN"; then
  found=""
  if command -v uv >/dev/null 2>&1; then
    found="$(uv python find '>=3.10' 2>/dev/null || true)"
  fi
  if [ -z "$found" ]; then
    for candidate in python3.14 python3.13 python3.12 python3.11 python3.10; do
      if command -v "$candidate" >/dev/null 2>&1 && python_ok "$candidate"; then
        found="$(command -v "$candidate")"
        break
      fi
    done
  fi
  if [ -z "$found" ]; then
    echo "voice-reply needs Python 3.10 or newer (breeze-blue). Install one with 'uv python install' or Homebrew, or set PYTHON_BIN." >&2
    exit 1
  fi
  PYTHON_BIN="$found"
fi

mkdir -p "$RUNTIME_HOME" "$PYTHON_TOOLS_HOME/bin"

if [ -x "$RUNTIME_HOME/.venv/bin/python" ] && ! python_ok "$RUNTIME_HOME/.venv/bin/python"; then
  backup="$RUNTIME_HOME/.venv.pre-py310.$(date +%Y%m%d-%H%M%S)"
  mv "$RUNTIME_HOME/.venv" "$backup"
  echo "moved old Python < 3.10 venv to $backup"
fi

if [ ! -x "$RUNTIME_HOME/.venv/bin/python" ]; then
  "$PYTHON_BIN" -m venv "$RUNTIME_HOME/.venv"
fi

"$RUNTIME_HOME/.venv/bin/python" -m pip install --upgrade pip
"$RUNTIME_HOME/.venv/bin/python" -m pip install --upgrade edge-tts elevenlabs breeze-blue

cat > "$PYTHON_TOOLS_HOME/bin/voice-reply" <<EOF
#!/usr/bin/env bash
set -euo pipefail
CODEX_HOME="\${CODEX_HOME:-$CODEX_HOME}"
VOICE_REPLY_HOME="\${VOICE_REPLY_HOME:-$RUNTIME_HOME}"
VOICE_REPLY_SKILL_DIR="\${VOICE_REPLY_SKILL_DIR:-$SKILL_DIR}"
export VOICE_REPLY_HOME  # voice_reply.py reads the Drama 3 voice config from here
exec "\$VOICE_REPLY_HOME/.venv/bin/python" "\$VOICE_REPLY_SKILL_DIR/scripts/voice_reply.py" "\$@"
EOF
chmod +x "$PYTHON_TOOLS_HOME/bin/voice-reply"

cat > "$PYTHON_TOOLS_HOME/bin/edge-tts" <<EOF
#!/usr/bin/env bash
set -euo pipefail
VOICE_REPLY_HOME="\${VOICE_REPLY_HOME:-$RUNTIME_HOME}"
exec "\$VOICE_REPLY_HOME/.venv/bin/edge-tts" "\$@"
EOF
chmod +x "$PYTHON_TOOLS_HOME/bin/edge-tts"

cat > "$PYTHON_TOOLS_HOME/bin/breeze-voice" <<EOF
#!/usr/bin/env bash
set -euo pipefail
CODEX_HOME="\${CODEX_HOME:-$CODEX_HOME}"
VOICE_REPLY_HOME="\${VOICE_REPLY_HOME:-$RUNTIME_HOME}"
VOICE_REPLY_SKILL_DIR="\${VOICE_REPLY_SKILL_DIR:-$SKILL_DIR}"
exec "\$VOICE_REPLY_HOME/.venv/bin/python" "\$VOICE_REPLY_SKILL_DIR/scripts/breeze_voice.py" "\$@"
EOF
chmod +x "$PYTHON_TOOLS_HOME/bin/breeze-voice"

# Fish Audio Drama 3 needs no SDK: voice_reply.py and fish_voice.py call the REST API with urllib.
cat > "$PYTHON_TOOLS_HOME/bin/fish-voice" <<EOF
#!/usr/bin/env bash
set -euo pipefail
CODEX_HOME="\${CODEX_HOME:-$CODEX_HOME}"
VOICE_REPLY_HOME="\${VOICE_REPLY_HOME:-$RUNTIME_HOME}"
VOICE_REPLY_SKILL_DIR="\${VOICE_REPLY_SKILL_DIR:-$SKILL_DIR}"
export VOICE_REPLY_HOME
exec "\$VOICE_REPLY_HOME/.venv/bin/python" "\$VOICE_REPLY_SKILL_DIR/scripts/fish_voice.py" "\$@"
EOF
chmod +x "$PYTHON_TOOLS_HOME/bin/fish-voice"

# Drama 3 on your own NVIDIA server: hardware check, install plan, voice registration.
cat > "$PYTHON_TOOLS_HOME/bin/drama3-local" <<EOF
#!/usr/bin/env bash
set -euo pipefail
VOICE_REPLY_HOME="\${VOICE_REPLY_HOME:-$RUNTIME_HOME}"
VOICE_REPLY_SKILL_DIR="\${VOICE_REPLY_SKILL_DIR:-$SKILL_DIR}"
export VOICE_REPLY_HOME
exec "\$VOICE_REPLY_HOME/.venv/bin/python" "\$VOICE_REPLY_SKILL_DIR/scripts/drama3_local.py" "\$@"
EOF
chmod +x "$PYTHON_TOOLS_HOME/bin/drama3-local"

"$RUNTIME_HOME/.venv/bin/python" - <<'PY'
import importlib.metadata as md
print("edge-tts", md.version("edge-tts"))
print("elevenlabs", md.version("elevenlabs"))
print("breeze-blue", md.version("breeze-blue"))
PY

echo "voice-reply installed"
echo "wrapper: {{CODEX_HOME}}/python-tools/bin/voice-reply"
echo "edge-tts wrapper: {{CODEX_HOME}}/python-tools/bin/edge-tts"
echo "breeze-voice wrapper: {{CODEX_HOME}}/python-tools/bin/breeze-voice"
echo "fish-voice wrapper: {{CODEX_HOME}}/python-tools/bin/fish-voice"
echo "drama3-local wrapper: {{CODEX_HOME}}/python-tools/bin/drama3-local"
AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_INSTALL_VOICE_REPLY_SH_81825105CB
chmod +x "{{SYNC_ROOT}}/skills/voice-reply/scripts/install_voice_reply.sh"

# voice-reply/scripts/macos_voice.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-reply/scripts/macos_voice.js")"
cat > "{{SYNC_ROOT}}/skills/voice-reply/scripts/macos_voice.js" <<'AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_MACOS_VOICE_JS_3829388D61'
// Speak text with an Apple system voice into a .caf file, for voice-reply's macOS route.
//
//   osascript -l JavaScript macos_voice.js check <voice-identifier>
//   osascript -l JavaScript macos_voice.js speak <voice-identifier> <utf8-text-file> <out.caf> [<limit-seconds>]
//   osascript -l JavaScript macos_voice.js selftest
//
// The Apple neural voices (identifiers like com.apple.ttsbundle.gryphon-neural_...) cannot be
// reached with `say`, which silently uses the default voice instead, and processes without
// Apple's signature do not see them at all. osascript can, through AVSpeechSynthesizer.
// Synthesis runs on this Mac; no text is sent anywhere.
//
// When the take is finished (2026-12-19): the synthesizer tells its delegate
// (speechSynthesizer:didFinishSpeechUtterance:). Older macOS also ended the buffer callbacks with
// an empty buffer, and this script used to wait for that alone; on macOS 27 the last buffer has one
// frame and no empty one follows, so every take sat until the 10-minute deadline (AppleScript
// error -2700) although the audio was complete within two seconds. Either signal ends the wait now.
// Limits: <limit-seconds> (voice-reply passes one worked out from the text) caps the wait for the
// take, counted on the system's monotonic clock from the moment synthesis is requested; starting
// osascript, reading the text and finding the voice come before it (voice-reply gives osascript
// 10 s more for those). Once audio has started, STALL_SECONDS without a new buffer and without an
// end signal fails as "stalled" rather than passing a take that may be cut short.
// Writing: AVAudioFile reports a file it cannot open (nil) or a refused write (false: a full disk,
// an I/O error) by its return value, not by throwing; both stop the take as "write-failed" (a
// refused write once left a short file that passed as the whole take; 2026-12-19 review).
// `selftest` runs the waiting and writing logic against simulated synthesizers and files (no voice,
// no sound, nothing written) and exits non-zero on a mismatch.
ObjC.import("AVFoundation");

const DEFAULT_LIMIT_SECONDS = 600;
const STALL_SECONDS = 15; // measured 2026-12-19: buffers came at most 0.033 s apart (17 s of audio in 1.8 s)
const DRAIN_SECONDS = 0.3; // buffers still queued behind the end signal are written before closing
// The synthesizer holds its delegate weakly, and nothing after the wait uses the synthesizer or the
// utterance again: they are kept here so none of them is collected while the take is still coming.
const KEEP_ALIVE = [];

function findVoice(identifier) {
  const voices = $.AVSpeechSynthesisVoice.speechVoices;
  for (let i = 0; i < voices.count; i++) {
    const voice = voices.objectAtIndex(i);
    if (voice.identifier.js === identifier) return voice;
  }
  throw new Error(`voice-not-installed:${identifier}`);
}

function newStatus() {
  return { frames: 0, lastBuffer: null, emptyBuffer: false, finished: false, cancelled: false, failure: "" };
}

// One buffer arrived at time `now`; `write` stores its frames (the real run writes them to the file).
// After a failed write nothing more is written: the take is already lost.
function onBuffer(status, frameLength, now, write) {
  status.lastBuffer = now;
  if (status.failure) return;
  if (frameLength === 0) { status.emptyBuffer = true; return; }
  try {
    write();
    status.frames += frameLength;
  } catch (error) {
    status.failure = (error && error.message) || String(error);
  }
}

function errorText(error) {
  return error && !error.isNil() ? `${error.domain.js} ${error.code}` : "no reason given";
}

// Write one buffer to the take's file, opening it at the first buffer; throws when either is refused.
function writeBuffer(take, buffer, outPath) {
  if (!take.file) {
    const format = buffer.format;
    const openError = $();
    const file = $.AVAudioFile.alloc.initForWritingSettingsCommonFormatInterleavedError(
      $.NSURL.fileURLWithPath(outPath), format.settings, format.commonFormat, format.isInterleaved, openError);
    if (!file || file.isNil()) throw new Error(`cannot-open-output:${errorText(openError)}`);
    take.file = file;
  }
  const writeError = $();
  if (!take.file.writeFromBufferError(buffer, writeError)) throw new Error(`write-returned-false:${errorText(writeError)}`);
}

// Wait for the end of the take. `now()` gives seconds; `pump(seconds)` lets callbacks run that long.
function waitForTake(status, now, pump, limit, stall, drain) {
  const start = now();
  while (!status.failure && !status.emptyBuffer && !status.finished && !status.cancelled) {
    const t = now();
    if (t - start >= limit) throw new Error(`timeout:no end of the take within ${Math.round(limit)}s frames=${status.frames}`);
    if (status.lastBuffer !== null && t - status.lastBuffer >= stall) {
      throw new Error(`stalled:no new audio and no end signal for ${stall}s frames=${status.frames}`);
    }
    pump(0.1);
  }
  if (status.failure) throw new Error(`write-failed:${status.failure}`);
  if (status.cancelled) throw new Error("cancelled:the synthesizer cancelled the take");
  while (status.lastBuffer !== null && now() - status.lastBuffer < drain && now() - start < limit) pump(0.05);
  if (status.failure) throw new Error(`write-failed:${status.failure}`);
  if (status.frames === 0) throw new Error("no-audio");
  return `frames=${status.frames}`;
}

function registerDelegate(status) {
  ObjC.registerSubclass({
    name: "VoiceReplySpeechDelegate",
    protocols: ["AVSpeechSynthesizerDelegate"],
    methods: {
      "speechSynthesizer:didFinishSpeechUtterance:": {
        types: ["void", ["id", "id"]],
        implementation: function () { status.finished = true; },
      },
      "speechSynthesizer:didCancelSpeechUtterance:": {
        types: ["void", ["id", "id"]],
        implementation: function () { status.cancelled = true; },
      },
    },
  });
  return $.VoiceReplySpeechDelegate.alloc.init;
}

function speak(voice, textPath, outPath, limitSeconds) {
  const text = $.NSString.stringWithContentsOfFileEncodingError(textPath, $.NSUTF8StringEncoding, null);
  if (!text || text.isNil()) throw new Error(`text-unreadable:${textPath}`);
  const utterance = $.AVSpeechUtterance.speechUtteranceWithString(text);
  utterance.voice = voice;
  const synth = $.AVSpeechSynthesizer.alloc.init;
  const status = newStatus();
  const delegate = registerDelegate(status);
  synth.delegate = delegate;
  KEEP_ALIVE.push(synth, delegate, utterance);
  const take = { file: null };
  const clock = () => $.NSProcessInfo.processInfo.systemUptime; // monotonic: a clock change does not move it
  synth.writeUtteranceToBufferCallback(utterance, function (buffer) {
    onBuffer(status, buffer.frameLength, clock(), function () { writeBuffer(take, buffer, outPath); });
  });
  const pump = (seconds) => $.NSRunLoop.currentRunLoop.runUntilDate($.NSDate.dateWithTimeIntervalSinceNow(seconds));
  const limit = limitSeconds > 0 ? limitSeconds : DEFAULT_LIMIT_SECONDS;
  return waitForTake(status, clock, pump, limit, STALL_SECONDS, DRAIN_SECONDS);
}

// Simulated synthesizers for `selftest`: events at virtual times; pump() moves the virtual clock.
function simulate(events, limit) {
  const status = newStatus();
  let clock = 0;
  let next = 0;
  const pump = (seconds) => {
    clock += seconds;
    while (next < events.length && events[next][0] <= clock + 1e-9) {
      const [at, kind, frames] = events[next++];
      if (kind === "buffer") onBuffer(status, frames, at, function () {});
      // a file that refuses the write (returns false, as AVAudioFile does on a full disk)
      if (kind === "refuse") {
        onBuffer(status, frames, at, function () { writeBuffer({ file: { writeFromBufferError: () => false } }, null, ""); });
      }
      // a file that cannot be opened: a real format, a folder that cannot exist (nothing is written)
      if (kind === "noopen") {
        const format = $.AVAudioFormat.alloc.initStandardFormatWithSampleRateChannels(48000, 1);
        const buffer = $.AVAudioPCMBuffer.alloc.initWithPCMFormatFrameCapacity(format, 16);
        onBuffer(status, frames, at, function () {
          writeBuffer({ file: null }, buffer, "/nonexistent-voice-reply-selftest/take.caf");
        });
      }
      if (kind === "finish") status.finished = true;
      if (kind === "cancel") status.cancelled = true;
    }
  };
  pump(0);
  try {
    return { result: waitForTake(status, () => clock, pump, limit, STALL_SECONDS, DRAIN_SECONDS), clock: clock };
  } catch (error) {
    return { result: String(error.message), clock: clock };
  }
}

function selftest() {
  const buffers = (from, to, count, frames) => {
    const list = [];
    for (let i = 0; i < count; i++) list.push([from + ((to - from) * i) / count, "buffer", frames]);
    return list;
  };
  const cases = [
    // macOS 27: the last buffer has one frame, no empty buffer, then the delegate's didFinish.
    ["macos27-delegate-finish", buffers(0.2, 0.34, 99, 512).concat([[0.34, "buffer", 1], [0.35, "finish"]]),
     /^frames=50689$/, 1],
    // Older macOS: an empty buffer ends the take.
    ["empty-buffer-end", buffers(0.2, 0.3, 10, 512).concat([[0.31, "buffer", 0]]), /^frames=5120$/, 1],
    // didFinish arrives before the last buffer: the drain still writes it.
    ["finish-before-last-buffer", buffers(0.2, 0.3, 10, 512).concat([[0.3, "finish"], [0.4, "buffer", 7]]),
     /^frames=5127$/, 1],
    // Audio then silence with no end signal: stalled after STALL_SECONDS, not passed as whole.
    ["no-end-signal", buffers(0.2, 0.3, 10, 512), /^stalled:/, STALL_SECONDS + 1],
    // The speech service never answers: the limit from voice-reply ends it.
    ["no-audio-at-all", [], /^timeout:/, 20 + 0.2],
    ["cancelled", buffers(0.2, 0.3, 3, 512).concat([[0.35, "cancel"]]), /^cancelled:/, 1],
    ["finished-without-audio", [[0.3, "finish"]], /^no-audio$/, 1],
    // A refused write stops the take at once, even with more audio and didFinish still to come.
    ["write-refused", buffers(0.2, 0.3, 3, 512).concat([[0.31, "refuse", 512]], buffers(0.32, 0.34, 3, 512),
     [[0.35, "finish"]]), /^write-failed:write-returned-false:no reason given$/, 1],
    ["cannot-open-output", [[0.2, "noopen", 512], [0.3, "finish"]], /^write-failed:cannot-open-output:/, 1],
  ];
  const lines = [];
  for (const [name, events, expected, maxClock] of cases) {
    const { result, clock } = simulate(events, 20);
    if (!expected.test(result) || clock > maxClock) {
      throw new Error(`selftest-failed:${name} result=${result} after=${clock.toFixed(2)}s`);
    }
    lines.push(`ok ${name} ${result} after=${clock.toFixed(2)}s`);
  }
  lines.push(`selftest ok ${cases.length}`);
  return lines.join("\n");
}

function run(argv) {
  const [action, identifier, textPath, outPath, limit] = argv;
  if (action === "check" && identifier) return `ok ${findVoice(identifier).name.js}`;
  if (action === "speak" && outPath) return speak(findVoice(identifier), textPath, outPath, Number(limit || 0));
  if (action === "selftest") return selftest();
  throw new Error("usage: check <voice-id> | speak <voice-id> <text-file> <out.caf> [<limit-seconds>] | selftest");
}
AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_MACOS_VOICE_JS_3829388D61

# voice-reply/scripts/spoken_text.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-reply/scripts/spoken_text.py")"
cat > "{{SYNC_ROOT}}/skills/voice-reply/scripts/spoken_text.py" <<'AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_SPOKEN_TEXT_PY_9D295834FC'
#!/usr/bin/env python3
"""Write digits and a few symbols the way they are said in Taiwan Mandarin, before a cloned voice reads them.

Why: the local clone engines guess at Arabic numerals. Measured 2027-01-01 on Ming with a consented
profile: "5.1%" came out as another number with no 百分之, twice, on two STT engines; the same line
written 百分之五點一 was read right. voice_reply.py calls spoken_numbers() on the clone route
(--breeze-profile) and for the local engines without a profile (Ming, BreezyVoice); --keep-digits sends
the text as written. media-asset-kit's BreezyVoice runner and code-animation-video's voice check load this
same file, so the three cannot spell a number differently.

Only text is changed here; nothing is synthesized. What is rewritten:

  percent      5.1% -> 百分之五點一      10-20% -> 百分之十到二十      3‰ -> 千分之三
  decimal      0.81 -> 零點八一          3.12.1 -> 三點十二點一
  year, date   2027年 -> 二零二七年       2027/01/05, 2027-01-05 -> 二零二七年一月五日
  time         14:30 -> 十四點三十分      9:05 -> 九點零五分     8:00 -> 八點整
  ratio        3:2 -> 三比二
  money        NT$1,200 -> 新臺幣一千兩百元   US$5 -> 五美元   $30 -> 三十元
  fraction     3/4 -> 四分之三 (only when the top is smaller: 24/7 stays)
  range        3~5 -> 三到五             10-20人 -> 十到二十人 (a plain hyphen only before a Chinese character)
  temperature  25°C -> 攝氏二十五度       -5℃ -> 攝氏零下五度      20-25°C, 20°C~25°C -> 攝氏二十到二十五度
               20°C-25°C-30°C -> 攝氏二十度-攝氏二十五度-攝氏三十度 (three or more: a list, the marks are kept)
  size         1920×1080 -> 一千九百二十乘一千零八十
  by letters   GPT-4 -> GPT四   M4 -> M四   4K -> 四K   RTX 4090 -> RTX 四零九零   B2B -> B to B
  plain        1,200 -> 一千兩百   2個 -> 兩個   第2 -> 第二   0912345678 -> 零九一二三四五六七八
  phone        撥 110 -> 撥 一一零   撥 1995 -> 撥 一九九五   (02)2345-6789 -> 零二 二三四五 六七八九
               (after 撥, 撥打, 致電, 電話, 專線, 手機 and the like, or one of the HOTLINES below on its own;
               a measure word after it keeps the number: 110 元 -> 一百一十元)
  month/day    12/25 聖誕節 -> 十二月二十五日 聖誕節   1/2 開會 -> 一月二日 開會 (only with a date word
               next to it; 1/3 的人 and a bare 3/4 stay fractions)
  big money    $3.5M -> 三百五十萬元   $2K -> 兩千元   NT$1.2 億 -> 新臺幣一點二億元
  science      1e-5 -> 十的負五次方   3.2e8 -> 三點二乘十的八次方
  minus        -3 分 -> 負三 分   −0.5 -> 負零點五 (a sign right before the digits, not after a digit or a letter)
               等於-3 -> 等於負三   角度-30度 -> 角度負三十度 (after a word that leads to a value; see SIGN_AFTER
               and DEGREE_SIGN_AFTER. After any other word the hyphen is kept: 臺北-25度, 向左-45度, 松山-26度)
               成長率-2% -> 成長率負百分之二   10的-2次方 -> 十的負二次方   x>-2 -> x>負二
  degrees      20度-25度 -> 二十度到二十五度 (two of them; a longer chain such as 30度-60度-90度 is kept)
               -5度~-3度 -> 負五度到負三度   180度-60度=120度 -> 一百八十度減六十度=... (a subtraction only
               when it is written as one: an = or 等於 beside it, 求 or 計算 before it, an angle named in the
               sentence, or a first amount over 100 with nothing about heat around. A falling temperature is a
               range: 氣溫從30度-25度 -> 三十度到二十五度, 40度-35度的熱水 -> 四十度到三十五度)
  algebra      2x-3 -> 二x減三   x-3 -> x減三 (a hyphen after a variable; GPT-4 and A-5 keep theirs, and so does a
               label: 座位12a-14b, 型號x-100, 6a-2班)
  room         205教室, 教室205 -> 二零五 (not a count: 共有120教室, 接近200教室, 教室1500平方公尺; 預約301教室 and
               到達205教室 are rooms, and so is each one of 教室305、306, 305、306教室 and 教室305-308; 教室305席次表
               names the room)
  generation   2代產品 -> 二代產品, but 這2代產品, 前2代主機, 連續2代 -> 兩代 (a word before it that counts them)
  both percent 10%～20% -> 百分之十到百分之二十

Left as written: web addresses, e-mail addresses, and anything inside [...] or <...> (engine markup
such as tone tags). Full-width digits and ％ count as their half-width forms.
A chain of digits joined by hyphens that is not a date (02-2345-6789) is read digit by digit.
"""
from __future__ import annotations

import re

DIGITS = "零一二三四五六七八九"
FULLWIDTH = str.maketrans("０１２３４５６７８９％", "0123456789%")
PROTECTED = re.compile(r"\[[^\]\n]*\]|<[^>\n]*>|(?:https?://|www\.)[!-~]+|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
# 2 before one of these is said 兩 (兩個, 兩次, 兩公里); before 月, 號, 樓 or after 第 it stays 二
MEASURES = ("個", "次", "位", "天", "年", "週", "周", "小時", "分鐘", "秒", "種", "倍", "張", "支", "本", "台", "臺", "部",
            "件", "項", "條", "篇", "頁", "段", "句", "組", "名", "人", "隻", "公里", "公尺", "公斤", "公分", "塊", "元",
            "萬", "千", "百", "億", "兆", "點", "場", "堂", "節", "步", "輪", "層", "顆", "片", "杯", "碗", "倍", "成",
            "格", "行", "列", "欄", "題", "科", "門", "家", "間", "首", "集", "季", "代", "類", "款", "套", "批", "筆", "回")
# ... and a few words where the same measure makes a name or an order, not an amount: 二次函數, 二元一次, 二年級, 二年二班
ORDER_AFTER = re.compile(
    r"\s*(?:次(?:電池|資料|函數|方程|不等式|多項式|曲線|公式|根式|元(?![旦宵])|式|項(?!目)|方(?![案法便面向])|世界大戰|大戰|加工|創作|感染|污染|汙染|傷害)"
    r"|元\s*[\d一二三四五六七八九]\s*次|元(?:論|對立|性|化)|年級(?!距)|年\s*[\d一二三四五六七八九十]+\s*班|部(?:曲|合唱)|倍角|輪(?:電影|戲院|選舉|投票)|段(?:變速|式)|回目|項(?:式|分布|分佈|分配(?!工作|任務|給|到)|展開)"
    r"|代(?:健保|身分證|居留證|晶片|移工|目|機|店|產品|版本|主機|處理器|機型|車款))")
# 2次… after 共, or after 了 or 過 behind one of these verbs, is a count after all: 考了2次方程式測驗, 共2次函數測驗.
# Any other 了 or 過 leaves the name alone: 學過二次函數, 除了二次函數, 到了二年級
COUNTED_BEFORE = ("了", "過")
COUNT_VERBS = ("考", "做", "練", "寫", "測", "試", "錯", "超")   # 超過2次 counts too
# ... after 過 only when a test or an exercise follows the name: 考過2次函數測驗 counts, 考過二次函數 and 做過二次函數的題目 do not
COUNTED_THING_AFTER = re.compile(r"[^\s，。、；！？,.;!?]{0,3}?(?:測驗|考試|小考|段考|大考|模擬考|檢定|練習|作業|檢查|複習)")
GENERATION_BEFORE = ("新", "富", "官", "星")   # 新二代, 富二代
# 2代 of a product after one of these counts generations: 這2代產品, 前2代主機, 連續2代版本 (兩代), not 目前2代產品
GENERATIONS_OF = re.compile(r"\s*代(?:產品|版本|主機|處理器|機型|車款)")
GENERATIONS_COUNTED_BEFORE = re.compile(r"(?:這|那|(?<![目當之以先提從面眼])前|(?:^|(?<=[\s，。、；：！？,.;:!?「『（(]))上|(?<![最附靠接鄰臨將])近"
                                        r"|連續|橫跨|跨|相差|共|歷經|過去|未來|隔了?)$")
# a sign after one of these belongs to the number: 等於-3 (not 第3-5頁, not 向左-45度)
SIGN_AFTER = (r"(?:等於|大於|小於|加上|減去|乘以|除以|得到|氣溫|溫度|體溫|水溫|攝氏|華氏|零下|低溫|高溫|降到|降至|升到|升至|到|至"
              r"|是|為|答案|結果|得出|變成|餘額|結餘|淨額|淨值|損益|盈虧|差額|淨利|獲利|虧損|收支|現金流|得分|分數|積分|數值|座標|坐標|海拔)")
# ... before a percentage, after a word for a rate or a change: 成長率-2%, 跌幅-3.5% (成長10-20% is a range: a digit stands before)
PERCENT_SIGN_AFTER = r"(?:率|幅度|幅|成長|衰退|年增|月增|季增|年減|月減|季減|報酬|漲跌|變動|變化|增減)"
# ... and before degrees, after one of these as well: 角度-30度, 今天-5度, 旋轉-45度. Not after any Chinese word:
# 臺北-25度 and 20度-25度 are not minus twenty-five, and 向左-45度, 左轉-90度 keep their hyphen
DEGREE_SIGN_AFTER = (r"(?:角度|緯度|經度|北緯|南緯|東經|西經|仰角|俯角|傾角|夾角|視角|內角|外角|方位角|相位|方位|傾斜|順時針|逆時針|今天|明天|昨天|後天|今晚|明晚"
                     r"|今晨|清晨|凌晨|早上|晚上|夜間|白天|目前|現在|只有|僅有|約|偏|(?<![左右])轉"
                     # where a cold reading is reported: 冷凍庫維持-18度, 山上-3度, 室外-5度, 體感-3度, 溫差達-8度, 從-5度升到-2度
                     # (a mountain, not a town on the plain whose name ends in 山: 合歡山-2度, but 松山-26度 is a label)
                     r"|維持在?|保持在?|顯示為?|測得|量到|體感|室外|室內|戶外|屋外|外面|外頭|裡面|(?<![松岡龜旗泰文中鳳圓關金])山[上頂區]?|平地|冷凍庫?|冷藏庫?"
                     r"|冰箱|冰庫|溫差|均溫|最低|最高|達|從|由|有|剩|來到|下探|跌到|跌至|跌破|低到|低至|冷到)")
NUM = r"\d[\d,]*(?:\.\d+)?"
SAID = "[零一二三四五六七八九十百千萬兩點]"   # the end of a number already written out: a hyphen after 二十五度 is not a minus
# a letter and a hyphen between numbers are a label, not algebra, after or before one of these: 座位12a-14b, 第2a-2c題, 6a-2班 (第n-1項 is still n減一)
LABEL_BEFORE = re.compile(r"(?:座位|座號|坐位|位子|型號|機型|版本|編號|代號|料號|品號|車廂|車次|航班|班級|款式)\s*[:：]?\s*$")
LABEL_AFTER = re.compile(r"[A-Za-z]?\s*(?:班|教室|題|頁|系列|型|款|號|樓|室|排(?!列|序)|座(?!標)|區(?!間)|棟|版)")
# ... but all of them only behind a letter that numbers things (6a, 12b, 2c). x, y, z, n and t stand for a value, and a
# question, a page, a floor or a row after them is counted by it: 還剩n-1題, 第n-1頁, y=2x-3型的函數 are sums. Behind
# those letters only a class, a room, a series or a model makes a label: x-3a班, z-1系列
LABEL_LETTERS = "abc"
VARIABLE_LABEL_AFTER = re.compile(r"[A-Za-z]?\s*(?:班|教室|系列|款|室(?!溫)|座(?!標)|棟)")
# two amounts in degrees, the larger first: what makes them a falling temperature (到), and what makes them a sum (減)
HEAT_WORDS = re.compile(r"溫|攝氏|華氏|開水|天氣|氣象|熔點|沸點|燃點|烤|爐|窯|蒸|煮|空調|冰|熱|冷|涼|暖|燒|酒精|濃度|近視|遠視|散光|老花")
ANGLE_WORDS = re.compile(r"角|∠|度數|旋轉|圓周|弧|扇形|邊形|平行|垂直|方位")
# (要求, 請求, 打算, 預算 end in the same characters and ask for no sum)
SUM_BEFORE = re.compile(r"(?:[=＝]|等於|減去|(?<![要請追需徵懇訴])求|計算|算出|(?<![打預划總就不才也還])算)\s*$")
SUM_AFTER = re.compile(r"\s*(?:是|為|得|剩)\s*\d")     # 90度-30度是60度
FROM_BEFORE = re.compile(r"(?:從|由|自)\s*$")
# 85折 is a discount (八五折) unless 折 starts another word (12折線圖, 24折紙) or 第, 共 and the like count it
NOT_A_DISCOUNT_AFTER = re.compile(r"\s*折(?:[疊扣合騰返線紙頁射舊磨衷損彎斷光角痕枝曲服子扇]|價券)")
# a number that counts rooms, not a room's number: 共有120教室
ROOM_COUNT_BEFORE = ("共", "共有", "總共", "總共有", "合計", "計", "計有", "總計", "約", "約有", "逾", "達", "近", "超過", "多達")
# ... unless that word is only the end of another one: 預約301教室, 到達205教室 and 預計205教室上課 name a room
NOT_A_ROOM_COUNT_BEFORE = ("預約", "邀約", "相約", "有約", "簽約", "合約", "到達", "抵達", "直達", "送達", "傳達", "轉達", "表達", "下達",
                           "靠近", "附近", "最近", "走近", "鄰近", "臨近", "預計", "統計", "設計", "會計")   # 接近200教室 counts
ROOM_WORDS = r"(?:教室|會議室|病房|房號|號房)"   # 教室205: the number after the word is the room's, too
# ... unless a size or a power follows it: 教室1500平方公尺, 教室120坪, 教室1000瓦冷氣
# (席次, 瓦斯, 坪數 and 立方體 are other words: 教室305席次表 names the room)
ROOM_AMOUNT_AFTER = re.compile(r"\s*(?:坪(?!數)|(?:平方|立方)(?:公尺|公分|公里|米|英尺|英呎|呎|尺|碼)|千?瓦(?!斯)|流明|伏特|安培|盞|席(?!次))")
CURRENCIES = (("NT$", "新臺幣", "元"), ("NTD", "新臺幣", "元"), ("TWD", "新臺幣", "元"), ("US$", "", "美元"), ("USD", "", "美元"),
              ("$", "", "元"), ("€", "", "歐元"), ("¥", "", "日圓"), ("£", "", "英鎊"))
# Taiwan emergency and help lines: always said digit by digit (一一零, 一九九五), never 一百一十.
HOTLINES = ("110", "119", "112", "113", "165", "1995", "1925", "1980", "1922", "1999", "1955", "1966", "1957", "1950", "1988")
DIAL_WORDS = r"(?:撥打|直撥|改撥|撥|致電|來電|請打|改打|電話|專線|熱線|手機|傳真|分機)"
CODE_WORDS = r"(?:統一編號|統編|卡號|帳號|編號|代碼|驗證碼|學號|單號|訂單)"
NOT_A_COUNT_AFTER = ("張老師",)   # 1980 張老師 is the line's name, not 1980 sheets
UNIT_AFTER = ("歲", "度", "分", "號", "樓", "票", "班", "路", "巷", "弄", "多", "餘", "幾", "來", "通")
COUNT_BEFORE = "第共約滿逾達近計得了過超"
DATE_AFTER = re.compile(
    r"\s*(?:[（(]\s*(?:週|周|星期|禮拜)?[一二三四五六日天]\s*[)）]|(?:週|周|星期|禮拜)[一二三四五六日天]"
    r"|開會|會議|聖誕|元旦|跨年|春節|除夕|過年|中秋|端午|清明|國慶|情人節|母親節|父親節|教師節|兒童節"
    r"|上午|下午|早上|晚上|中午|凌晨|當天|那天|以前|之前|以後|之後|前(?![面排段半者])|截止|到期|出發|上課|上班|放假|連假|生日"
    r"|起|\d{1,2}[:：]\d{2}|[~～–\-到至]\s*\d{1,2}/\d{1,2}(?![\d/]))")
DATE_BEFORE = re.compile(r"(?:日期|截止日?|期限|預計|預定|訂於|定於|改到|延到|延至|改至|(?:週|周|星期|禮拜)[一二三四五六日天])\s*[:：]?\s*$")
BIG = {"K": 10 ** 3, "M": 10 ** 6, "B": 10 ** 9}
TO_WORDS = {"B2B": "B to B", "B2C": "B to C", "C2C": "C to C", "P2P": "P to P", "O2O": "O to O", "D2C": "D to C", "G2B": "G to B"}


def digit_by_digit(text: str) -> str:
    return "".join(DIGITS[int(c)] if c.isdigit() else c for c in text)


def _section(n: int, liang: bool) -> str:
    """1..9999 in Chinese. liang: a leading 2 before 百 or 千 is said 兩."""
    out, zero = "", False
    for value, unit in ((1000, "千"), (100, "百"), (10, "十"), (1, "")):
        q, n = divmod(n, value)
        if q:
            digit = "兩" if (q == 2 and unit in ("千", "百") and liang) else DIGITS[q]
            out += ("零" if zero and out else "") + digit + unit
            zero = False
        elif out:
            zero = True
    return out


def cardinal(n: int, liang: bool = True) -> str:
    """0 -> 零, 10 -> 十, 105 -> 一百零五, 200 -> 兩百, 12000 -> 一萬兩千, 100000000 -> 一億."""
    if n == 0:
        return "零"
    if n >= 10 ** 16:
        return digit_by_digit(str(n))
    parts, units, need_zero = [], ("", "萬", "億", "兆"), False
    groups = []
    while n:
        n, rest = divmod(n, 10000)
        groups.append(rest)
    for idx in range(len(groups) - 1, -1, -1):
        rest = groups[idx]
        if not rest:
            need_zero = bool(parts)
            continue
        words = _section(rest, liang)
        if rest == 2 and idx and liang:
            words = "兩"
        if parts and (need_zero or rest < 1000):
            words = "零" + words
        parts.append(words + units[idx])
        need_zero = False
    out = "".join(parts)
    return out[1:] if out.startswith("一十") else out


def number(text: str, liang: bool = True) -> str:
    """A number as written (commas, an optional decimal part) -> as said. A leading zero or a very long
    run of digits (a phone number, a code) is read digit by digit."""
    text = text.replace(",", "")
    whole, _, frac = text.partition(".")
    if frac:
        return (cardinal(int(whole), liang) if whole else "零") + "點" + digit_by_digit(frac)
    if (len(whole) > 1 and whole.startswith("0")) or len(whole) >= 11:
        return digit_by_digit(whole)
    return cardinal(int(whole), liang)


def _year(text: str) -> str:
    return digit_by_digit(text) if len(text) == 4 and 1000 <= int(text) <= 2999 else cardinal(int(text), False)


def _date(m: re.Match) -> str:
    year, month, day = m.group(1), int(m.group(2)), int(m.group(3))
    if not (1 <= month <= 12 and 1 <= day <= 31):
        return m.group(0)
    return f"{_year(year)}年{cardinal(month, False)}月{cardinal(day, False)}日"


def _time(m: re.Match) -> str:
    hour, minute, second = int(m.group(1)), m.group(2), m.group(3)
    if hour > 24 or int(minute) > 59 or (second and int(second) > 59):
        return m.group(0)
    out = ("兩" if hour == 2 else cardinal(hour, False)) + "點"
    if int(minute) == 0 and not second:
        return out + "整"
    out += ("零" if 0 < int(minute) < 10 else "") + cardinal(int(minute), False) + "分"
    if second:
        out += ("零" if 0 < int(second) < 10 else "") + cardinal(int(second), False) + "秒"
    return out


def _money(m: re.Match) -> str:
    """NT$1,200 -> 新臺幣一千兩百元; $3.5M -> 三百五十萬元 (K, M, B multiply); $1.2 億 -> 一點二億元."""
    for mark, before, after in CURRENCIES:
        if m.group(1).upper() == mark:
            amount, big, unit = m.group(2), m.group(3), m.group(4) or ""
            if big:
                whole, _, frac = amount.replace(",", "").partition(".")
                scaled = int(whole or "0") * BIG[big.upper()] + (int((frac + "0" * 9)[:9]) * BIG[big.upper()]) // 10 ** 9
                return before + cardinal(scaled) + after
            return before + number(amount) + unit + after
    return m.group(0)


def _followed_by_count(after: str) -> bool:
    """True when what follows makes the digits an amount (110 元, 119 頁), not a number to dial."""
    after = after.lstrip(" ")
    if after.startswith(NOT_A_COUNT_AFTER):
        return False
    return after.startswith(MEASURES) or after.startswith(UNIT_AFTER)


def _dialled(m: re.Match) -> str:
    """Digits after a word such as 撥 or 專線: digit by digit, and so is each further number joined by 或 or 、."""
    if _followed_by_count(m.string[m.end():m.end() + 6]):
        return m.group(0)
    return m.group(1) + re.sub(r"\d+", lambda d: digit_by_digit(d.group(0)), m.group(2))


def _hotline(m: re.Match) -> str:
    before = m.string[:m.start()].rstrip(" ")[-1:]
    if m.string.strip() == m.group(0):   # a bare number with nothing around it carries no hint: leave it a number
        return m.group(0)
    if (before and before in COUNT_BEFORE) or _followed_by_count(m.string[m.end():m.end() + 6]):
        return m.group(0)
    return digit_by_digit(m.group(0))


def _month_day(m: re.Match) -> str:
    """12/25 with a date word on either side -> 十二月二十五日. Anything else is left for the fraction rule."""
    month, day = int(m.group(1)), int(m.group(2))
    if not (1 <= month <= 12 and 1 <= day <= 31):
        return m.group(0)
    if DATE_AFTER.match(m.string, m.end()) or DATE_BEFORE.search(m.string[max(0, m.start() - 8):m.start()]):
        return f"{cardinal(month, False)}月{cardinal(day, False)}日"
    return m.group(0)


def _science(m: re.Match) -> str:
    power = ("負" if m.group(2).startswith("-") else "") + cardinal(int(m.group(2).lstrip("+-")), False)
    lead = "" if m.group(1) == "1" else number(m.group(1), False) + "乘"
    return f"{lead}十的{power}次方"


def _by_letters(digits: str) -> str:
    """A number stuck to Latin letters: up to two digits as a number (GPT四, iPhone 十五), longer digit by digit."""
    if "." in digits:
        return number(digits, liang=False)
    return cardinal(int(digits), False) if len(digits) <= 2 and not digits.startswith("0") else digit_by_digit(digits)


def _degree_range(m: re.Match) -> str:
    """Amounts in degrees joined by hyphens or tildes. The sign of the first one is not part of the match: the
    minus rules after this decide it from the word before.

      20度-25度, 10度~20度         a range: 到
      -5度~-3度, -5度-3度          a range whose ends may be below zero: 負五度到負三度, 負五度到三度
      180度-60度=120度             a subtraction: 減 (an = or 等於 follows)
      360度-120度, 求90度-45度     a subtraction as well (see _is_a_sum); 氣溫從30度-25度 is a range that falls
      30度-60度-90度               three or more with nothing after: a list, kept as written
    """
    before = m.string[:m.start()]
    if before[-1:] in ("-", "−") and before[-2:-1].isdigit():      # 3-5度-8度: the first one is itself the end of a range
        return m.group(0)
    rest = re.findall(rf"([-−–~～])\s*([-−]?)({NUM}\s*度)", m.group(2))
    plain_hyphens = all(mark in "-−" and not sign for mark, sign, _ in rest)
    if plain_hyphens and re.match(r"\s*(?:[=＝]|等於)", m.string[m.end():]):
        return m.group(1) + "".join("減" + amount for _, _, amount in rest)
    if len(rest) != 1:
        return m.group(0)
    mark, sign, amount = rest[0]

    def value(text: str) -> float:
        return float(re.match(NUM, text).group(0).replace(",", ""))
    first = -value(m.group(1)) if before[-1:] in ("-", "−") else value(m.group(1))
    if plain_hyphens and first > value(amount) and _is_a_sum(m, first):
        return m.group(1) + "減" + amount
    return m.group(1) + "到" + ("負" if sign else "") + amount


def _is_a_sum(m: re.Match, first: float) -> bool:
    """The larger amount first: a subtraction only when it is written as one. 氣溫從30度-25度 and 40度-35度的熱水 are
    ranges that fall; 求180度-60度, 內角180度-60度 and a bare 360度-120度 are sums."""
    before = m.string[:m.start()]
    if SUM_BEFORE.search(before) or SUM_AFTER.match(m.string, m.end()):
        return True
    if FROM_BEFORE.search(before):
        return False
    start = max(before.rfind(mark) for mark in "。！？!?；;\n") + 1
    ends = [pos for pos in (m.string.find(mark, m.end()) for mark in "。！？!?；;\n") if pos >= 0]
    sentence = m.string[start:min(ends) if ends else len(m.string)]
    if HEAT_WORDS.search(sentence):
        return False
    return bool(ANGLE_WORDS.search(sentence)) or first > 100


def _celsius_range(m: re.Match) -> str:
    """20-25°C, 20~25℃, 20°C-25°C -> 攝氏二十到二十五度; an end below zero is 零下."""
    low, high = (("零下" if sign else "") + number(amount) for sign, amount in ((m.group(1), m.group(2)), (m.group(3), m.group(4))))
    return f"攝氏{low}到{high}度"


def _is_a_label(m: re.Match, lone: bool = False) -> bool:
    """True when the letter and hyphen belong to a seat, a class, a model or a question: 座位12a-14b, 6a-2班, 型號x-100.
    `lone`: the letter has no number before it (n-1, x-3)."""
    head = re.sub(r"[\d.,]+$", "", m.string[:m.start()])
    if LABEL_BEFORE.search(head):
        return True
    if lone or m.group(1) not in LABEL_LETTERS:
        return bool(VARIABLE_LABEL_AFTER.match(m.string, m.end()))
    return not re.search(r"[=＝]\s*$", head) and bool(LABEL_AFTER.match(m.string, m.end()))


def _celsius_list(m: re.Match) -> str:
    """20°C-25°C-30°C -> 攝氏二十度-攝氏二十五度-攝氏三十度: only a sign before the first one is a minus."""
    text = m.group(0)[1:] if m.group(1) else m.group(0)
    return ("攝氏零下" if m.group(1) else "攝氏") + re.sub(rf"(\s*[-−–~～]\s*)?({NUM})\s*(?:°C|℃)",
                                                    lambda r: (r.group(1) + "攝氏" if r.group(1) else "") + number(r.group(2)) + "度", text)


def _variable_minus(m: re.Match) -> str:
    """2x-3 -> 2x減3. Not 5m-10m or 2x-4x: the same letter after the second number makes it a range of amounts."""
    if m.group(3) == m.group(1):
        return m.group(0)
    if _is_a_label(m):      # a letter at both ends is from one to the other: 座位12a-14b, 第2a-2c題
        return m.group(1) + "到" + m.group(2) + m.group(3) if m.group(3) else m.group(0)
    return m.group(1) + "減" + m.group(2) + m.group(3)


def _room_after_word(m: re.Match) -> str:
    """教室205 -> 教室二零五, and each room joined to it by 、 和 及 到: 教室305、306. A number that is an amount is
    left for the plain rule: 教室100間, 教室1500平方公尺."""
    tail = m.string[m.end():m.end() + 6]
    amount_last = _followed_by_count(tail) or bool(ROOM_AMOUNT_AFTER.match(tail))
    more = list(re.finditer(r"\d+", m.group(3)))
    if amount_last and not more:
        return m.group(0)
    keep = more[-1].start() if amount_last else None   # the last one is the amount: 教室305到2026年
    rest = re.sub(r"\d+", lambda d: d.group(0) if d.start() == keep else digit_by_digit(d.group(0)), m.group(3))
    return m.group(1) + digit_by_digit(m.group(2)) + rest


def _room_span(m: re.Match) -> str:
    """教室305-308, 教室305~308 -> 教室三零五到三零八, unless the second number is an amount (教室305-308人)."""
    tail = m.string[m.end():m.end() + 6]
    if _followed_by_count(tail) or ROOM_AMOUNT_AFTER.match(tail):
        return m.group(0)
    return m.group(1) + digit_by_digit(m.group(2)) + "到" + digit_by_digit(m.group(3))


def _rooms_before_word(m: re.Match) -> str:
    """305、306教室, 305和306教室 -> every one digit by digit, as the last one is (not 共有120、130教室)."""
    head = m.string[:m.start()].rstrip(" ")
    if head.endswith(ROOM_COUNT_BEFORE) and not head.endswith(NOT_A_ROOM_COUNT_BEFORE):
        return m.group(0)
    return re.sub(r"\d+", lambda d: digit_by_digit(d.group(0)), m.group(0))


def _room_or_discount(m: re.Match) -> str:
    head = m.string[:m.start()].rstrip(" ")
    if m.group(1):
        head = re.sub(r"(?:\d{3,4}\s*(?:、|和|及|與|或|跟)\s*)+$", "", head).rstrip(" ")      # 共有120、130教室: the count word stands before the list
        counted = head.endswith(ROOM_COUNT_BEFORE) and not head.endswith(NOT_A_ROOM_COUNT_BEFORE)
        if counted and head.endswith("接近") and not m.group(0).endswith("0"):      # 走到接近305教室的地方 walks up to a room
            counted = False
        return m.group(0) if counted else digit_by_digit(m.group(0))
    if head.endswith(("第", "共", "共有")) or NOT_A_DISCOUNT_AFTER.match(m.string, m.end()):
        return m.group(0)
    return digit_by_digit(m.group(0))


def _two_is_a_name(m: re.Match, after: str) -> bool:
    """True when this lone 2 belongs to a name or an order (二次函數, 二年級, 民國二年, 富二代), not to an amount."""
    head = m.string[:m.start()].rstrip(" ")
    before = head[-1:]
    if head.endswith("民國") and after.startswith("年"):
        return True
    if after.startswith("代") and (before in GENERATION_BEFORE or (before.isascii() and before.isalpha())):
        return True   # 富二代, AirPods 二代
    if after.startswith("代") and GENERATIONS_COUNTED_BEFORE.search(head) and GENERATIONS_OF.match(m.string, m.end()):
        return False   # 這兩代產品, 前兩代主機 (這二代健保 and 前二代移工 keep their names)
    if after.startswith("次") and re.search(r"[\d一二三四五六七八九]\s*元$", head):
        return True   # the second 2 of 2元2次
    name = ORDER_AFTER.match(m.string, m.end())
    if not name:
        return False
    if name.group(0).lstrip().startswith("次"):   # 考了2次方程式測驗 counts tests; 學過2次函數 does not
        if before == "過" and head[-2:-1] in COUNT_VERBS and head[-2:-1] != "超":
            # 考過2次函數測驗 counts tests, 考過二次函數 and 做過二次函數的題目 name what was covered
            return not COUNTED_THING_AFTER.match(m.string, name.end())
        return not (before == "共" or (before in COUNTED_BEFORE and head[-2:-1] in COUNT_VERBS))
    return True


def _plain(m: re.Match) -> str:
    text, after, before = m.group(0), m.string[m.end():m.end() + 4].lstrip(" ")[:2], m.string[:m.start()].rstrip(" ")[-1:]
    if text == "2" and _two_is_a_name(m, after):
        return "二"
    if text.replace(",", "") == "2" and before != "第" and after.startswith(MEASURES) and not after.startswith(("月", "號", "日", "樓")):
        return "兩"
    if text.count(".") == 0 and "," not in text and re.fullmatch(r"\d", text):
        return DIGITS[int(text)]
    return number(text)


def _rewrite(text: str) -> str:
    t = text.translate(FULLWIDTH)
    for word, said in TO_WORDS.items():
        t = re.sub(rf"(?<![A-Za-z0-9]){word}(?![A-Za-z0-9])", said, t)
    # dates and years
    t = re.sub(r"(?<![\d/-])(\d{4})[/-](\d{1,2})[/-](\d{1,2})(?![\d/-])", _date, t)
    t = re.sub(r"(?<!\d)(\d{4})(?=\s*年(?![前後來內間之以]|歷史))", lambda m: _year(m.group(1)), t)
    # phone-like chains (after dates): digit by digit, a short pause where the hyphen was
    t = re.sub(r"(?<![\d\-A-Za-z])\d+(?:-\d+){2,}(?![\d\-])|(?<![\d\-A-Za-z])0\d+-\d{4,}(?![\d\-])",
               lambda m: digit_by_digit(m.group(0)).replace("-", " "), t)
    # numbers to dial: (02)2345-6789, a mobile number with spaces, digits after 撥 or 專線, and the help lines
    t = re.sub(r"[（(](0\d{1,3})[)）]\s*(\d{3,4})[- ]?(\d{3,4})(?![\d\-])",
               lambda m: " ".join(digit_by_digit(g) for g in m.groups()), t)
    t = re.sub(r"(?<![\d\-A-Za-z])(09\d{2}) (\d{3}) (\d{3})(?![\d\-])", lambda m: " ".join(digit_by_digit(g) for g in m.groups()), t)
    t = re.sub(rf"({DIAL_WORDS}\s*[:：]?\s*)(\d{{3,10}}(?:\s*(?:或是|或|、|及|和)\s*\d{{3,10}})*)(?![\d,.\-/:：%‰A-Za-z])", _dialled, t)
    t = re.sub(rf"({CODE_WORDS}\s*[:：]?\s*)(\d{{5,}})(?![\d,.\-/:：%‰A-Za-z])", lambda m: m.group(1) + digit_by_digit(m.group(2)), t)
    t = re.sub(r"(?<![\d.,\-−/:：$^A-Za-z])(?:" + "|".join(HOTLINES) + r")(?![\d.,\-/:：%‰°℃~～–×^A-Za-z])", _hotline, t)
    # month/day with a date word beside it (before time of day, so 12/25 14:30 still sees its clock)
    t = re.sub(r"(?<![\d/.])(\d{1,2})/(\d{1,2})(?![\d/.])", _month_day, t)
    # scientific notation
    t = re.sub(r"(?<![\dA-Za-z.])(\d+(?:\.\d+)?)[eE]([+\-]?\d{1,3})(?![\dA-Za-z.])", _science, t)
    # a score is a ratio even when it looks like a clock
    t = re.sub(r"((?:比數|比分)\s*[:：]?\s*)(\d{1,3})[:：](\d{1,3})(?![\d:：])", lambda m: m.group(1) + number(m.group(2), False) + "比" + number(m.group(3), False), t)
    # time of day, then ratios
    t = re.sub(r"(?<![\d.])(?<!\d[:：])(\d{1,2})[:：](\d{2})(?:[:：](\d{2}))?(?![\d:：])", _time, t)
    t = re.sub(r"(?<![\d.])(?<!\d[:：])(\d{1,3})[:：](\d{1,3})(?![\d:：])", lambda m: number(m.group(1), False) + "比" + number(m.group(2), False), t)
    # a hyphen after a variable is a minus: 2x-3, x-3=5 (before the rules for numbers beside Latin letters eat it)
    t = re.sub(r"(?<=\d)([xyzabcnt])-(\d+(?:\.\d+)?)([A-Za-z]?)", _variable_minus, t)
    t = re.sub(r"(?<![A-Za-z0-9])([xyzn])-(\d+(?:\.\d+)?)", lambda m: m.group(0) if _is_a_label(m, lone=True) else m.group(1) + "減" + m.group(2), t)
    # temperature: a range first (20-25°C, 20°C~25°C, -5~-3℃), then a single reading
    # three or more readings in a row are a list: each is read, the marks between them stay (none is 零下)
    t = re.sub(rf"(?<![\dA-Za-z.,\-−])([-−])?{NUM}\s*(?:°C|℃)(?:\s*[-−–~～]\s*{NUM}\s*(?:°C|℃)){{2,}}", _celsius_list, t)
    t = re.sub(rf"(?<![\dA-Za-z.,\-−])(?:(?<!{SAID}度)([-−]))?({NUM})\s*(?:°C|℃)?\s*[-−–~～到至]\s*([-−])?({NUM})\s*(?:°C|℃)", _celsius_range, t)
    t = re.sub(rf"(?<![\dA-Za-z])(?:(?<!{SAID}度)([-−]))?({NUM})\s*(?:°C|℃)",
               lambda m: "攝氏" + ("零下" if m.group(1) else "") + number(m.group(2)) + "度", t)
    # a minus sign right before the digits, at the start or after a space or an opening mark (3-5 and A-3 are not minus)
    # right after a word that leads to a value it is a minus as well: 氣溫-5度, 等於-3
    # two amounts in degrees joined by a hyphen are a range, whatever stands before: 20度-25度 (before the minus rules)
    t = re.sub(rf"(?<![\d.,])({NUM}\s*度)((?:\s*[-−–~～]\s*[-−]?{NUM}\s*度)+)", _degree_range, t)
    t = re.sub(rf"({SIGN_AFTER})[-−](?=\d)", r"\1負", t)
    t = re.sub(rf"({PERCENT_SIGN_AFTER})[-−](?={NUM}\s*[%‰])", r"\1負", t)
    t = re.sub(r"的[-−](?=\d+(?:\.\d+)?\s*次方)", "的負", t)
    # before degrees, only after a word that names an angle, a turn or a day: 角度-30度, 今天-5度 (not 臺北-25度, 向左-45度)
    t = re.sub(rf"({DEGREE_SIGN_AFTER})[-−](?=\d+(?:\.\d+)?\s*度)", r"\1負", t)
    # and as the far end of a range: -5~-3度
    t = re.sub(r"(?<=[~～])\s*[-−](?=\d)", "負", t)
    t = re.sub(r"(?:(?<=^)|(?<=[\s（(「『=＝:：，、；>＞<＜≥≤≧≦]))[-−](?=\d)", lambda m: m.group(0) if re.search(r"\d\s+$", m.string[:m.start()]) else "負", t, flags=re.M)
    # percent and per mille, ranges first
    t = re.sub(rf"({NUM})\s*%\s*[-–~～到至]\s*({NUM})\s*%", lambda m: "百分之" + number(m.group(1), False) + "到百分之" + number(m.group(2), False), t)
    t = re.sub(rf"({NUM})\s*[-–~～]\s*({NUM})\s*%", lambda m: "百分之" + number(m.group(1), False) + "到" + number(m.group(2), False), t)
    t = re.sub(rf"({NUM})\s*%", lambda m: "百分之" + number(m.group(1), False), t)
    t = re.sub(rf"({NUM})\s*‰", lambda m: "千分之" + number(m.group(1), False), t)
    # money
    t = re.sub(rf"(NT\$|NTD|TWD|US\$|USD|\$|€|¥|£)\s*({NUM})(?:([KkMB])(?![A-Za-z])|\s*(千萬|百萬|[萬億兆]))?", _money, t, flags=re.I)
    # size
    t = re.sub(rf"({NUM})\s*[×xX*]\s*({NUM})(?![A-Za-z])", lambda m: number(m.group(1)) + "乘" + number(m.group(2)), t)
    # fractions
    t = re.sub(r"(?<![\d/.])(\d{1,3})/(\d{1,3})(?![\d/.])",
               lambda m: m.group(0) if int(m.group(1)) >= int(m.group(2)) else cardinal(int(m.group(2)), False) + "分之" + cardinal(int(m.group(1)), False), t)
    # rooms from one to another, before the ranges take the mark: 教室305-308
    t = re.sub(rf"({ROOM_WORDS}\s*)(\d{{3,4}})\s*[-–~～]\s*(\d{{3,4}})(?![\d,.\-/:：%‰A-Za-z])", _room_span, t)
    # ranges: ~ and – always, a plain hyphen only before a Chinese character; two years stay years
    t = re.sub(r"(?<![\d.\-A-Za-z,])((?:19|20)\d{2})\s*[–~～]\s*((?:19|20)\d{2})(?![\d.\-,])",
               lambda m: m.group(0) if _followed_by_count(m.string[m.end():m.end() + 6]) else digit_by_digit(m.group(1)) + "到" + digit_by_digit(m.group(2)), t)
    t = re.sub(rf"(?<![\d.\-A-Za-z])({NUM})\s*[–~～]\s*(負?)({NUM})(?![\d.\-])",
               lambda m: number(m.group(1)) + "到" + m.group(2) + number(m.group(3)), t)
    t = re.sub(rf"(?<![\d.\-A-Za-z])({NUM})-({NUM})(?= ?[㐀-鿿])", lambda m: number(m.group(1)) + "到" + number(m.group(2)), t)
    # numbers stuck to Latin letters (before or after, with an optional hyphen or space before)
    t = re.sub(r"(?<=[A-Za-z])(-| ?)(\d+(?:\.\d+)*)(?![\d,.]*\s*[㐀-鿿%])", lambda m: (" " if m.group(1) == " " else "")
               + (_by_letters(m.group(2)) if m.group(2).count(".") <= 1 else "點".join(cardinal(int(p), False) for p in m.group(2).split("."))), t)
    t = re.sub(r"(?<![\d.,])(\d+)(?=[A-Za-z])", lambda m: _by_letters(m.group(1)), t)
    # a room is said digit by digit, and so is a two-digit discount: 205教室, 85折 (not 共有120教室, 12折線圖, 第11折)
    t = re.sub(r"(?<![\d.,\-/:：])\d{3,4}(?:\s*(?:、|和|及|與|或|跟)\s*\d{3,4})+(?=\s*(?:教室|號房|號室))", _rooms_before_word, t)
    t = re.sub(r"(?<![\d.,])(\d{3,4})(?=\s*(?:教室|號房|號室))|(?<![\d.,])([1-9][1-9])(?=\s*折)", _room_or_discount, t)
    t = re.sub(rf"({ROOM_WORDS}\s*)(\d{{3,4}})((?:\s*(?:、|和|及|與|或|跟|到|至)\s*\d{{3,4}})*)(?![\d,.\-/:：%‰A-Za-z])", _room_after_word, t)
    # 2、3題 counts (兩、三題); 第2、3題, 2、3年級 and 2、3次方 do not
    t = re.sub(r"(?<![\d.,第])2(?=\s*[、,，]\s*(\d)\s*([㐀-鿿]{1,3}))",
               lambda m: "兩" if m.group(2).startswith(MEASURES) and not m.group(2).startswith(("月", "號", "日", "樓", "年級"))
               and not ORDER_AFTER.match(m.string, m.end(1)) and not re.search(r"第\s*$", m.string[:m.start()]) else m.group(0), t)
    # version-like a.b.c, then everything left
    t = re.sub(r"(?<![\d.])\d+(?:\.\d+){2,}(?![\d.])", lambda m: "點".join(cardinal(int(p), False) for p in m.group(0).split(".")), t)
    t = re.sub(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?", _plain, t)
    return t


def spoken_numbers(text: str) -> str:
    """The text with digits and the symbols listed above written as they are said. Protected spans are kept."""
    out, pos = [], 0
    for m in PROTECTED.finditer(text):
        out.append(_rewrite(text[pos:m.start()]) if re.search(r"[\d０-９]", text[pos:m.start()]) else text[pos:m.start()])
        out.append(m.group(0))
        pos = m.end()
    tail = text[pos:]
    out.append(_rewrite(tail) if re.search(r"[\d０-９]", tail) else tail)
    return "".join(out)


def count_changes(before: str, after: str) -> int:
    """How many numbers were rewritten (for the one-line note; the text itself is never printed)."""
    token = r"[\d０-９][\d０-９.,:：/]*"
    return max(0, len(re.findall(token, before)) - len(re.findall(token, after)))


if __name__ == "__main__":
    import sys
    sys.stdout.write(spoken_numbers(sys.stdin.read()))
AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_SPOKEN_TEXT_PY_9D295834FC

# voice-reply/scripts/verify_voice_delivery.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-reply/scripts/verify_voice_delivery.py")"
cat > "{{SYNC_ROOT}}/skills/voice-reply/scripts/verify_voice_delivery.py" <<'AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_VERIFY_VOICE_DELIVERY_PY_181390A7CE'
#!/usr/bin/env python3
"""Check a voiced file before it goes to the user (voice-reply 〈Verify Before Delivery〉).

A transcript alone misses two faults that reached a user in 2026-12: a line cut from a long
take that still carries half a syllable of its neighbour (both STT engines swallow it), and a
polyphonic character read the wrong way (STT writes the same character for both readings).
This script runs the checks that do catch them:

  1. heads/tails  every line file starts and ends quiet, and near either end no speech comes
                  back after a silent gap (that burst is a piece of the neighbouring sentence)
  2. placement    every line sits once in the finished media, at its start time (waveform match)
  3. transcript   STT of the finished media against the script (Misread Words step 1), after
                  applying the reading-table swaps recorded for --engine; differences listed.
                  A sentence particle or opening filler that STT dropped, added or wrote as another
                  particle (呢 啦 欸 嗯 ..., at a clause edge, at most two characters) is listed as a
                  filler and not counted; --no-filler-exemption counts it
  4. listen       script lines holding a word from the reading table's local records
                  (Misread Words step 7): a person must hear these before delivery
  5. loudness     integrated loudness and true peak, only when --loudness is given. The true-peak
                  ceiling is delivery_limits.TRUE_PEAK_MAX_DB unless --peak-max says otherwise

A real recording (--human-source): the voice is a person, not a synthesizer, so there is no script it
was made from. --script is then the proofread subtitles or transcript (.txt or .srt), and step 3 asks
"do the subtitles say what STT hears", judged by the share of the subtitle characters that differ
(fillers and --same-sound pairs not counted):
    at most 5%     PASS; the differences are printed as notes (STT and a real speaker never agree fully)
    5% to 30%      CHECK; look at each difference
    above 30%      UNVERIFIED: STT and the subtitles disagree too much for STT to judge either of them
--stt-unreliable REASON (dialect, strong accent, heavy code-switching): STT still runs and its rate is
printed, but step 3 ends UNVERIFIED with that reason whatever the rate: a person has to listen.
UNVERIFIED is neither a pass nor a list to work through; report it with its reason. Steps 1, 2 and 5
run as usual; step 4 (misreadings recorded for TTS engines) and --engine do not apply.

Inputs (all optional except that something must be checked):
  --media FILE               finished audio or video
  --hyperframes DIR          read line files and start times from DIR/index.html <audio> clips whose
                             id starts with "vo-" or reads "el-...-voice" (code-animation-video);
                             --audio-prefix P takes only ids starting with P. No such clip: the run
                             says NOT MEASURED for steps 1 and 2 and ends FAIL, never a silent pass
  --line WAV@START           a line file and its start time in seconds (repeatable)
  --script TXT               the script, one sentence per line, same order as the lines
  --engine NAME              apply reading-table swaps whose engine cell contains NAME (e.g. ming)
  --same-sound A=B,...       STT homophones already checked (heard=script); excuses only a difference
                             that is exactly A where the script has B, never a global replace
  --allow-cloud              hand the transcript to the shared STT route (Groq first, then WhisperX,
                             faster-whisper). Without it the route runs --local-only (WhisperX, then
                             faster-whisper) and nothing is uploaded, even when a standing cloud-consent
                             file or STT_ALLOW_CLOUD is set

Exit: 0 PASS, 1 FAIL, 2 usage error, 3 CHECK (only transcript differences left to look at),
4 UNVERIFIED (--human-source only: STT cannot judge this recording; FAIL still wins over it).
The last line is always `RESULT PASS|CHECK|FAIL|UNVERIFIED listen=<n> diffs=<n> fillers=<n>`; with
--human-source it also carries `diff_rate=<percent>` and, when UNVERIFIED, `reason=<why>`.
Needs ffmpeg and numpy (`python-tools-python` has both).
"""
import argparse
import difflib
import html
import re
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import numpy as np
except ImportError:  # pragma: no cover
    sys.exit("numpy is missing: run this with python-tools-python")

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True  # no __pycache__ beside the scripts: the skill folder is synced
sys.path.insert(0, str(HERE))
from delivery_limits import TRUE_PEAK_MAX_DB  # noqa: E402
SYNC_ROOT = HERE.parents[2]
DEFAULT_TABLE = SYNC_ROOT / "knowledge" / "讀音換字表.md"
STT = SYNC_ROOT / "skills" / "video-processing-automation" / "scripts" / "transcribe_preferred.py"
DIGITS = str.maketrans("0123456789臺", "〇一二三四五六七八九台")
HALLUCINATIONS = ["字幕視聴", "ありがとうございました", "字幕由Amara.org社群提供", "請不吝點贊訂閱轉發打賞支持明鏡與點點欄目",
                  "謝謝觀看", "作曲李宗盛", "詞・作曲・編曲初音ミク"]
STEP = 0.02  # seconds per loudness frame
PUNCT = r"[，。,.!！?？、：:；;「」『』“”\"'（）()\s…—-]"
VARIANTS = str.maketrans("鍾", "鐘")  # STT writes 十分鍾 for 十分鐘: same sound, so both sides use 鐘
# Particles the local STT drops, adds or writes as another particle (2026-12-19, WhisperX on
# synthetic voices: 啦 -> 了, 欸 -> 哎, 囉 -> 咯 or 羅, 嗯 and 欸 dropped; real speakers lose 呢 and 哦).
# 嗎 is left out on purpose: it turns a sentence into a question.
END_PARTICLES = set("呢吧啦耶嘛呀囉喔哦啊欸咧唷喲")   # close a clause
START_FILLERS = set("嗯欸哦喔啊哎唉呃哇齁吼噢")       # open a clause
HEARD_PARTICLES = END_PARTICLES | START_FILLERS | set("了也恩嘍咯羅阿誒")
MAX_FILLER = 2
VOICE_ID = re.compile(r"vo-.*|el-.*-voice")   # voice-reply's own naming, and code-animation-video's explainer_build.py
HUMAN_PASS_RATE = 0.05         # --human-source: up to this share of differing subtitle characters is PASS
HUMAN_UNVERIFIED_RATE = 0.30   # above this STT and the subtitles disagree too much for STT to be the judge
EXIT = {"PASS": 0, "FAIL": 1, "CHECK": 3, "UNVERIFIED": 4}


def load(path, sr):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def frames_db(x, sr):
    n = int(STEP * sr)
    if len(x) < n:
        return np.array([0.0])
    db = np.array([10 * np.log10(np.mean(x[i:i + n] ** 2) + 1e-12) for i in range(0, len(x) - n + 1, n)])
    return db - db.max()


def stray_burst(db, edge):
    """Speech (> -25 dB) that follows a silent gap (< -30 dB for >= 0.14 s) within 0.7 s of an edge."""
    w = int(0.7 / STEP)
    seg = db[-w:] if edge == "tail" else db[:w][::-1]
    gap = 0
    for v in seg:
        if v < -30:
            gap += 1
        elif v > -25:
            if gap >= int(0.14 / STEP):
                return True
            gap = 0
    return False


def edge_faults(wav):
    db = frames_db(load(wav, 16000), 16000)
    faults = []
    if db[:2].max() > -28:
        faults.append("starts mid-sound")
    if db[-1] > -26:
        faults.append("ends mid-sound")
    if stray_burst(db, "head"):
        faults.append("stray speech at head")
    if stray_burst(db, "tail"):
        faults.append("stray speech at tail")
    return faults


def hyperframes_lines(folder, prefix=None):
    """(line file, start) for every voice clip, and the ids of the other <audio> clips (for the message
    when nothing matched). prefix None: both known namings (VOICE_ID); a prefix: only ids starting with it."""
    page = (Path(folder) / "index.html").read_text(encoding="utf-8")
    lines, others = [], []
    for tag in re.findall(r"<audio\b[^>]*>", page):
        attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
        ident = attrs.get("id", "")
        wanted = ident.startswith(prefix) if prefix is not None else bool(VOICE_ID.fullmatch(ident))
        if wanted and "src" in attrs and "data-start" in attrs:
            lines.append((Path(folder) / html.unescape(attrs["src"]), float(attrs["data-start"])))
        else:
            others.append(ident or "(no id)")
    return sorted(lines, key=lambda x: x[1]), others


def script_lines(path):
    """The script, one sentence per line. An .srt gives its text lines (numbers and time lines dropped)."""
    rows = [l.strip() for l in Path(path).read_text(encoding="utf-8-sig").splitlines() if l.strip()]
    if str(path).lower().endswith(".srt"):
        rows = [l for l in rows if not re.fullmatch(r"\d+", l) and "-->" not in l]
    return rows


def reading_table(path):
    if not path.exists():
        return []
    section = path.read_text(encoding="utf-8").split("## 本機紀錄", 1)[-1].split("\n## ", 1)[0]
    rows = []
    for line in section.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 3 and cells[0] and not cells[0].startswith((":--", "原稿", "（")):
            rows.append((cells[0], cells[1], cells[2]))
    return rows


def stt_command(wav, srt, allow_cloud):
    """The shared route uploads to Groq whenever a standing consent file exists, so without --allow-cloud
    the route is held to this machine with --local-only: WhisperX, then faster-whisper, then MacWhisper
    (2026-12-06: a preview with someone else's voice went to Groq)."""
    cmd = [sys.executable, str(STT), str(wav), "--out", str(srt), "--language", "zh", "--traditional", "--no-silence-align"]
    return cmd + (["--allow-cloud"] if allow_cloud else ["--local-only"])


def transcribe(media, allow_cloud):
    with tempfile.TemporaryDirectory() as tmp:
        wav, srt = Path(tmp) / "a.wav", Path(tmp) / "a.srt"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(media), "-vn", "-ac", "1", "-ar", "16000", str(wav)], check=True)
        r = subprocess.run(stt_command(wav, srt, allow_cloud), capture_output=True, text=True)
        engine = next((l for l in (r.stdout + r.stderr).splitlines() if "engine_used" in l), "engine_used=unknown")
        if not srt.exists():
            raise RuntimeError(f"STT failed: {(r.stderr or r.stdout).strip()[-300:]}")
        text = "".join(l for l in srt.read_text(encoding="utf-8").splitlines()
                       if l.strip() and not re.fullmatch(r"\d+", l.strip()) and "-->" not in l)
    return text, engine.split()[0]


def zh_number(m):
    """Arabic integer -> Chinese numerals as said aloud (10 -> 十, 24 -> 二十四, 105 -> 一百零五)."""
    n, d = int(m.group(0)), "零一二三四五六七八九"
    if n == 0 or n >= 10000 or m.group(0).startswith("0"):
        return m.group(0).translate(DIGITS)
    out, zero = "", False
    for value, unit in ((1000, "千"), (100, "百"), (10, "十"), (1, "")):
        q, n = divmod(n, value)
        if q:
            out += ("零" if zero and out else "") + ("" if (unit == "十" and q == 1 and not out) else d[q]) + unit
            zero = False
        elif out:
            zero = True
    return out


def zh_decimal(m):
    """2.7 -> 二點七, 0.64 -> 零點六四: the fraction is said digit by digit."""
    whole = "零" if int(m.group(1)) == 0 else zh_number(re.match(r"\d+", m.group(1)))
    return whole + "點" + m.group(2).translate(DIGITS)


def regional(text):
    """The STT route writes Taiwan wording (設備 comes back as 裝置), so put the script through the same conversion."""
    try:
        import opencc
    except ImportError:
        return text
    return opencc.OpenCC("s2twp").convert(text)


def norm(text):
    t = re.sub(r"(\d+(?:\.\d+)?)\s*[%％]", r"百分之\1", text)                     # 76% is said 百分之七十六
    t = re.sub(r"(?<![\d.A-Za-z])(\d+)\.(\d+)(?![\d.])", zh_decimal, t)             # decimals before the dot is dropped
    t = re.sub(r"\d+", zh_number, t)             # numbers first: 3、2、1 must not merge into 321
    t = re.sub(PUNCT, "", t).translate(DIGITS)
    return t.replace("〇", "零").translate(VARIANTS)   # 零 and 〇 are the same sound


def excused(want, got, i1, i2, j1, j2, pairs):
    """True when this replaced span sits inside one listed homophone pair at the same place in both texts."""
    for heard, script in pairs:
        if (got[j1:j2], want[i1:i2]) == (heard, script):
            return True
        if len(heard) == len(script) and j2 - j1 <= len(heard):
            for off in range(len(heard)):
                if got[j1 - off:j1 - off + len(heard)] == heard and want[i1 - off:i1 - off + len(script)] == script \
                        and j1 - off >= 0 and i1 - off >= 0:
                    return True
    return False


def clause_edges(sent):
    """Positions in norm(regional(sent)) where punctuation or a line break stood, plus both ends.
    None when the pieces do not add up to the whole text; then no dropped or rewritten particle is excused."""
    whole = norm(regional(sent))
    edges, pos = {0, len(whole)}, 0
    for piece in re.split(f"({PUNCT}+)", sent):
        if piece and not re.fullmatch(f"{PUNCT}+", piece):
            pos += len(norm(regional(piece)))
        edges.add(pos)
    return edges if pos == len(whole) else None


def particles_at_edges(want, i1, i2, edges):
    """Cut the script span at the clause edges inside it; every piece must be particles that close a
    clause (呢 at its end) or fillers that open one (嗯 at its start)."""
    cuts = [i1] + sorted(e for e in edges if i1 < e < i2) + [i2]
    for s, e in zip(cuts, cuts[1:]):
        piece = want[s:e]
        if not ((e in edges and all(c in END_PARTICLES for c in piece)) or
                (s in edges and all(c in START_FILLERS for c in piece))):
            return False
    return True


def filler_diff(tag, want, got, i1, i2, j1, j2, edges):
    """True when a difference is only a particle or filler: STT heard an extra one anywhere, or dropped or
    rewrote one (as another particle) that closes or opens a clause in the script. At most two characters;
    content words, 嗎 and particles inside a clause are never excused."""
    span, heard = want[i1:i2], got[j1:j2]
    if tag == "insert":
        return 0 < len(heard) <= MAX_FILLER and all(c in END_PARTICLES | START_FILLERS for c in heard)
    if tag not in ("delete", "replace") or edges is None or not 0 < len(span) <= MAX_FILLER:
        return False
    if tag == "replace" and (len(heard) != len(span) or not all(c in HEARD_PARTICLES for c in heard)):
        return False
    return particles_at_edges(want, i1, i2, edges)


def compare(sent, heard, pairs, exempt_fillers=True):
    """Step 3 without STT: the script (reading-table swaps applied, one sentence per line) against the STT
    text. Returns (differences, excused fillers, STT hallucinations removed), each difference printable."""
    return compare_counted(sent, heard, pairs, exempt_fillers)[:3]


def compare_counted(sent, heard, pairs, exempt_fillers=True):
    """compare() plus (characters that differ, characters in the script): the share --human-source judges by.
    A difference counts the longer of its two sides; excused fillers and homophones count nothing."""
    want, got = norm(regional(sent)), norm(heard)
    ignored = [h for h in HALLUCINATIONS if norm(h) in got]   # got has lost its dots and spaces: so must h
    for h in ignored:
        got = got.replace(norm(h), "")
    edges = clause_edges(sent) if exempt_fillers else None
    diffs, fillers, changed = [], [], 0
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, want, got, autojunk=False).get_opcodes():
        if tag == "equal" or (tag == "replace" and excused(want, got, i1, i2, j1, j2, pairs)):
            continue   # a homophone the caller already checked; only this spot is excused
        line = f"{tag}: script「{want[max(0, i1 - 4):i2 + 4]}」 heard「{got[max(0, j1 - 4):j2 + 4]}」"
        if exempt_fillers and filler_diff(tag, want, got, i1, i2, j1, j2, edges):
            fillers.append(line)
        else:
            diffs.append(line)
            changed += max(i2 - i1, j2 - j1)
    return diffs, fillers, ignored, changed, len(want)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0], epilog=__doc__.split("\n", 1)[1],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--media")
    ap.add_argument("--hyperframes")
    ap.add_argument("--audio-prefix", default=None,
                    help='only <audio> ids starting with this; default: "vo-..." and "el-...-voice"')
    ap.add_argument("--human-source", action="store_true",
                    help="the voice is a real recording: --script is the proofread subtitles (.txt or .srt), "
                         f"judged by difference rate (PASS up to {HUMAN_PASS_RATE:.0%}%, CHECK up to "
                         f"{HUMAN_UNVERIFIED_RATE:.0%}%, above that UNVERIFIED, exit 4)")
    ap.add_argument("--stt-unreliable", metavar="REASON",
                    help="with --human-source: STT cannot be trusted on this speaker (dialect, accent); "
                         "step 3 ends UNVERIFIED with this reason instead of PASS or CHECK")
    ap.add_argument("--line", action="append", default=[])
    ap.add_argument("--script")
    ap.add_argument("--engine")
    ap.add_argument("--same-sound", default="")
    ap.add_argument("--table", default=str(DEFAULT_TABLE))
    ap.add_argument("--allow-cloud", action="store_true",
                    help="use the shared Groq-first STT route; without it STT stays on this machine (--local-only)")
    ap.add_argument("--no-stt", action="store_true")
    ap.add_argument("--no-filler-exemption", action="store_true",
                    help="count a dropped, added or rewritten sentence particle as a difference too")
    ap.add_argument("--loudness", type=float)
    ap.add_argument("--peak-max", type=float, default=TRUE_PEAK_MAX_DB,
                    help=f"true-peak ceiling in dBTP (default {TRUE_PEAK_MAX_DB}, from delivery_limits.py)")
    a = ap.parse_args(argv)

    if a.stt_unreliable is not None and not a.human_source:
        ap.error("--stt-unreliable goes with --human-source")
    if a.stt_unreliable is not None and len(a.stt_unreliable.strip()) < 2:
        ap.error("--stt-unreliable needs the reason in words (for example: 河南口音)")
    if a.human_source and a.engine:
        ap.error("--engine is for a synthesized voice; a real recording (--human-source) has no engine swaps")
    lines, other_ids = hyperframes_lines(a.hyperframes, a.audio_prefix) if a.hyperframes else ([], [])
    unmeasured = bool(a.hyperframes) and not lines
    for item in a.line:
        wav, _, start = item.rpartition("@")
        if not wav:
            ap.error(f"--line needs WAV@START, got {item}")
        lines.append((Path(wav), float(start)))
    script = script_lines(a.script) if a.script else []
    if not (lines or a.media or script):
        ap.error("nothing to check: give --media, --hyperframes, --line or --script")
    for wav, _ in lines:
        if not wav.exists():
            ap.error(f"line file not found: {wav}")

    fail, diffs, fillers, listen = False, [], [], []
    rate, unverified = None, None   # --human-source: share of differing characters, and why STT cannot judge
    rows = reading_table(Path(a.table))

    if unmeasured:
        wanted = f'starting with "{a.audio_prefix}"' if a.audio_prefix is not None else 'like "vo-..." or "el-...-voice"'
        seen = ", ".join(other_ids[:6]) + (" ..." if len(other_ids) > 6 else "") if other_ids else "none at all"
        print(f"1) heads and tails of each line: NOT MEASURED. {Path(a.hyperframes) / 'index.html'} has no <audio> "
              f"clip with an id {wanted} that carries src and data-start (audio ids there: {seen}).")
        print("2) each line once, at its start time: NOT MEASURED for the same reason. "
              "Name the prefix with --audio-prefix, or give the lines with --line WAV@START.")
        fail = True

    if lines:
        print("1) heads and tails of each line")
        for n, (wav, _) in enumerate(lines, 1):
            faults = edge_faults(wav)
            fail |= bool(faults)
            print(f"   {n:02d} {wav.name}: {'ok' if not faults else 'FAIL ' + ', '.join(faults)}")

    if lines and a.media:
        print("2) each line once, at its start time")
        sr = 8000
        media = load(a.media, sr)
        size = 1 << int(np.ceil(np.log2(len(media) * 2)))
        fm = np.fft.rfft(media, size)
        energy = np.cumsum(np.r_[0, media ** 2])
        for n, (wav, start) in enumerate(lines, 1):
            s = load(wav, sr)
            if len(s) == 0 or len(s) > len(media):
                print(f"   {n:02d} {wav.name}: FAIL line longer than the media or empty")
                fail = True
                continue
            corr = np.fft.irfft(fm * np.conj(np.fft.rfft(s, size)), size)[:len(media) - len(s) + 1]
            local = np.sqrt(energy[len(s):len(s) + len(corr)] - energy[:len(corr)] + 1e-9)
            nc = corr / (local * np.linalg.norm(s) + 1e-9)
            k = int(start * sr)
            at = nc[max(0, k - 80):k + 80].max() if k < len(nc) else 0.0
            mask = np.ones(len(nc), bool)
            mask[max(0, k - sr):k + sr] = False
            other = nc[mask].max() if mask.any() else 0.0
            good = at >= 0.95 and other < 0.5
            fail |= not good
            print(f"   {n:02d} {wav.name} at {start:.2f}s: match {at:.2f}, best elsewhere {other:.2f} {'ok' if good else 'FAIL'}")

    if script and a.media and not a.no_stt:
        print("3) transcript against the script (voice-reply Misread Words step 1)")
        heard, engine = transcribe(a.media, a.allow_cloud)
        print(f"   {engine}")
        sent = "\n".join(script)   # a line break is a clause edge, and 3 / 2 on two lines stay two numbers
        if a.human_source:
            print("   real recording: the script is the proofread subtitles; judged by difference rate")
        if a.engine:
            for word, sent_as, eng in rows:
                if a.engine.lower() in eng.lower():
                    sent = sent.replace(word, sent_as)
        pairs = {tuple(p.split("=", 1)) for p in a.same_sound.split(",") if "=" in p}   # (heard, script)
        diffs, fillers, ignored, changed, total = compare_counted(sent, heard, pairs, not a.no_filler_exemption)
        for h in ignored:
            print(f"   ignored STT hallucination on music: {h}")
        for d in diffs:
            print("   " + d)
        for d in fillers:
            print("   filler, not counted: " + d)
        if a.human_source:
            rate = changed / total if total else 1.0
            print(f"   difference rate {rate:.1%} ({changed} of {total} subtitle characters)")
            if a.stt_unreliable is not None:
                unverified = f"STT declared unreliable for this recording: {' '.join(a.stt_unreliable.split())}"
            elif not total:
                unverified = "the subtitles have no text to compare"
            elif rate > HUMAN_UNVERIFIED_RATE:
                unverified = (f"STT and the subtitles differ on {rate:.0%} of the characters (over {HUMAN_UNVERIFIED_RATE:.0%}): "
                              "STT cannot follow this speaker, or the subtitles belong to another take")
            if unverified:
                print(f"   UNVERIFIED: {unverified}. A person has to listen against the subtitles; "
                      "this is not a pass and the differences above are not a work list.")
            elif rate <= HUMAN_PASS_RATE:
                print(f"   ok: within {HUMAN_PASS_RATE:.0%}; the differences above are notes (STT against a real speaker)")
            else:
                print(f"   CHECK: above {HUMAN_PASS_RATE:.0%}; look at each difference, fix the subtitles where STT is right, "
                      "put checked homophones in --same-sound")
        else:
            print("   ok: transcript matches the script" if not diffs else
                  "   CHECK: listen to or reason about each difference; a homophone STT wrote differently can go in --same-sound")

    if script and a.human_source:
        print("4) lines a person must hear: skipped (the reading table records TTS misreadings, not a real speaker)")
    elif script:
        print("4) lines a person must hear (reading-table local records, Misread Words step 7)")
        listen = [(n, word, line, eng) for n, line in enumerate(script, 1) for word, _, eng in rows if word in line]
        for n, word, line, eng in listen:
            print(f"   {n:02d}「{word}」 {line}  [recorded on: {eng}]")
        if not listen:
            print("   none" if rows else f"   none (no local records in {a.table})")

    if a.media and a.loudness is not None:
        print("5) loudness")
        out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(a.media), "-af", "ebur128=peak=true", "-f", "null", "-"],
                             capture_output=True, text=True).stderr.split("Summary:")[-1]
        lufs = float(re.search(r"I:\s+(-?[\d.]+) LUFS", out).group(1))
        peak = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", out).group(1))
        good = abs(lufs - a.loudness) <= 1.0 and peak <= a.peak_max
        fail |= not good
        print(f"   {lufs} LUFS (target {a.loudness}±1), true peak {peak} dBFS (max {a.peak_max}) {'ok' if good else 'FAIL'}")

    if fail:
        status = "FAIL"
    elif unverified:
        status = "UNVERIFIED"
    elif rate is not None:
        status = "PASS" if rate <= HUMAN_PASS_RATE else "CHECK"
    else:
        status = "CHECK" if diffs else "PASS"
    extra = "" if rate is None else f" diff_rate={rate:.1%}" + (f" reason={unverified}" if status == "UNVERIFIED" else "")
    print(f"RESULT {status} listen={len(listen)} diffs={len(diffs)} fillers={len(fillers)}{extra}")
    return EXIT[status]


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_VERIFY_VOICE_DELIVERY_PY_181390A7CE

# voice-reply/scripts/voice_reply.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-reply/scripts/voice_reply.py")"
cat > "{{SYNC_ROOT}}/skills/voice-reply/scripts/voice_reply.py" <<'AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_VOICE_REPLY_PY_AC7A3C8A16'
#!/usr/bin/env python3
"""Cross-agent macOS voice reply helper.

Narration (--use narration; 2026-11-01, Fish Audio added 2026-12-27):
1. Ming 3.0, 2. BreezyVoice: GPU engines, only on machines that switch them on in
   engines.json (an 8 GB Mac leaves them off); they speak with a reference voice per gender.
3. Fish Audio (the voice `fish-voice pick` saved for the gender; skipped without a key or a voice),
4. Breeze Blue public voice of the gender, 5. ElevenLabs: stops with exit 3 so the user picks
   the website (library voice), the API with a Default voice, or skip (--elevenlabs),
6. Edge-TTS, 7. Apple neural voice, 8. say (female) or stop (male).

Cloned voice (--breeze-profile): Ming clone -> BreezyVoice clone -> Fish Audio clone (the profile's
fish_voice_id; skipped without one) -> Breeze Blue clone -> local VoxCPM2 -> stop.
--clone-engine fish|elevenlabs uses that one clone only and never falls back.
A local-only profile (breeze_voice.json with gender and local_clone_consent: true but no
voice_id) always takes the local chain: Ming -> BreezyVoice -> VoxCPM2 -> stop.

Reply (default --use reply; decided 2026-11-01): Edge-TTS -> Apple neural -> say.
--engine fish, elevenlabs or breeze still starts a reply there on request; Fish Audio Drama 3
(--engine drama3, cloud or --drama3-backend local) is opt-in only, and a failed local
Drama 3 request goes straight to the macOS voice. "Local" is your own NVIDIA server or,
on a 48GB+ Apple Silicon Mac, media-asset-kit's MLX runner (server "mlx").
1. Edge-TTS streaming or whole-file generation.
2. macOS on-device voice: Apple neural Chenghan (male) or Shufen (female) through
   osascript; if that voice is missing, the female route uses say (Meijia) and the
   male route stops with an error instead of changing voice. The take ends on the
   synthesizer's "finished" signal; the run has a limit worked out from the text
   (see MACOS_NEURAL_MARGIN_SECONDS), and past it the route goes on as for any failure.

With --out every route only saves the file (add --play to hear the saved take); without it,
the audio plays. Without --out a machine with no audio player (afplay, ffplay, mpv) stops with
stop=play-failed reason=no-player (exit 1) before any engine runs. A take that was made but could
not be played stops with stop=play-failed (exit 1) and keeps a copy; no other engine is tried,
since it would use the same player. With --out --play a failed playback only prints
play=skipped reason=... and the exit code stays 0, because the file --out asked for is saved.
Players run without blocking the event loop and have a time limit (the audio's length x 1.5 + 10 s;
for say speaking by itself, a length estimated from its text); one that hangs is stopped (terminate,
then kill) and reported as <player>-timeout. Engines synthesize in a daemon thread, so Ctrl+C lands
at once. Ctrl+C stops with stop=cancelled reason=user-cancel (exit 130), never as a player fault; the
processes and temp files voice-reply made are removed, and nothing it did not start is touched.
Copies kept by earlier runs (voice-reply-unplayed-* in the temp folder) are deleted after 7 days.
Text from --file, stdin or the argument is read as UTF-8 (a leading BOM is dropped); other bytes
exit 2. stdin is read until it closes or stays quiet for 30 seconds; nothing by then exits 2, and
text that did arrive is used with a note on stderr.
--out --play plays the file the engine reported (output=), never an older file of the same name.
With --no-fallback only the starting engine runs; a failure exits 1 with its reason.
Taiwanese text (Tai-lo marks or several Taiwanese-only words) stops with exit 3 and
stop=taigi-ask before any engine runs: every engine here reads Mandarin. --lang zh reads it anyway.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import codecs
import contextlib
import errno
import functools
import hashlib
import html
import importlib.metadata
import io
import ipaddress
import json
import math
import os
import re
import select
import shutil
import signal
import socket
import stat
import subprocess
import sys
import tempfile
import threading
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import wave
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ beside the scripts: the skill folder is synced
sys.path.insert(0, str(Path(__file__).resolve().parent))  # spoken_text.py sits beside this file
import spoken_text  # noqa: E402
from delivery_limits import TRUE_PEAK_MAX_DB as CLONE_PEAK_MAX_DB  # noqa: E402  (one number, shared with the delivery check)


DEFAULT_EDGE_MALE_VOICE = "zh-TW-YunJheNeural"
DEFAULT_EDGE_FEMALE_VOICE = "zh-TW-HsiaoChenNeural"
DEFAULT_EDGE_VOICE = DEFAULT_EDGE_MALE_VOICE
EDGE_VOICE_BY_GENDER = {
    "female": DEFAULT_EDGE_FEMALE_VOICE,
    "male": DEFAULT_EDGE_MALE_VOICE,
}
DEFAULT_SAY_VOICE = "Meijia"
# On-device voices picked by listening on 2026-10-18: the Apple neural voices that System
# Settings shows as 聲音1 (male) and 聲音2 (female). The Eloquence voices (Eddy, Reed, Flo, ...)
# were rejected, so the male route has no `say` voice. Override with the env vars below.
MACOS_VOICE_BY_GENDER = {
    "male": "com.apple.ttsbundle.gryphon-neural_Chenghan_zh-TW_premium",
    "female": "com.apple.ttsbundle.gryphon-neural_Shufen_zh-TW_premium",
}
MACOS_VOICE_ENV_BY_GENDER = {
    "male": "VOICE_REPLY_MACOS_MALE_VOICE",
    "female": "VOICE_REPLY_MACOS_FEMALE_VOICE",
}
DEFAULT_ELEVENLABS_VOICE_ID = "9lHjugDhwqoxA5MhX0az"
DEFAULT_ELEVENLABS_MODEL = "eleven_multilingual_v2"
DEFAULT_ELEVENLABS_OUTPUT_FORMAT = "mp3_44100_128"
DEFAULT_BREEZE_LANGUAGE = "zh"
DEFAULT_BREEZE_ACCENT = "mandarin_taiwan"
DEFAULT_BREEZE_OUTPUT_FORMAT = "mp3"
# Public-catalog voices (voice_type="default"), picked 2026-09-30:
# female 海島晨語, male 海島長街. Override with the env vars below.
DEFAULT_BREEZE_VOICE_ID_BY_GENDER = {
    "female": "voc_m9kcqkupqpfr",
    "male": "voc_eanawfjdngmt",
}
BREEZE_VOICE_ENV_BY_GENDER = {
    "female": "VOICE_REPLY_BREEZE_FEMALE_VOICE_ID",
    "male": "VOICE_REPLY_BREEZE_MALE_VOICE_ID",
}
FISH_TTS_URL = "https://api.fish.audio/v1/tts"
DEFAULT_DRAMA3_MODEL = "drama-3"
# The Fish step of the narration and clone routes. s3-pro-free is s3-pro at no charge (testing and
# development, fair use, default speed and volume only); "fish": {"model": "s3-pro"} in engines.json
# or VOICE_REPLY_FISH_MODEL switches a machine to the paid one. Fish Audio serves AND BILLS an unknown
# model name as s3-pro, so a name outside this list is refused here.
DEFAULT_FISH_MODEL = "s3-pro-free"
FISH_LEAD_MS = 100  # about half of S3's takes speak within 30 ms of their start (measured 2026-12-27)
FISH_MODELS = ("s3-pro-free", "s3-pro", "s2.1-pro-free", "s2.1-pro", "s2-pro", "drama-3")
# No built-in Drama 3 voice: the user picks one per gender by listening, and
# `fish-voice pick` writes it to a private config outside the skill.
DRAMA3_VOICE_ENV_BY_GENDER = {
    "female": "VOICE_REPLY_DRAMA3_FEMALE_VOICE_ID",
    "male": "VOICE_REPLY_DRAMA3_MALE_VOICE_ID",
}
# Drama 3 direction markup: [directions], paired tags such as <whisper>...</whisper>,
# and <|speaker:N|> / <|phoneme_start|> tokens. Other engines would read it aloud.
# Self-hosted Drama 3 servers: the official fish-speech API server (same /v1/tts
# request as the cloud) and SGLang-Omni (/v1/audio/speech). drama3-local plan maps
# both to port 8091, away from upstream 8000/8080 (Item 02's Google MCP uses 8000).
# "mlx" is no server: media-asset-kit runs the 4-bit MLX weights on this Mac, per line.
DRAMA3_LOCAL_SERVERS = ("fish-speech", "sglang", "mlx")
DRAMA3_LOCAL_DEFAULT_URL = "http://127.0.0.1:8091"
# Ming 3.0 and BreezyVoice run on a GPU machine (or a Colab session behind your own command);
# each machine switches them on in engines.json. Placeholders in "command":
# {text} {out} {ref_audio} {ref_text} {gender}. BreezyVoice defaults to media-asset-kit.
GPU_ENGINES = ("ming", "breezyvoice")
NARRATION_ORDER = ("ming", "breezyvoice", "fish", "breeze", "elevenlabs")
ELEVENLABS_MALE_VOICE_ENV = "VOICE_REPLY_ELEVENLABS_MALE_VOICE_ID"
# The free plan cannot use library voices (Anna Su, the picked male voice) through the API, so
# reaching ElevenLabs stops and the user picks: the website in their signed-in browser, the API
# with a Default voice (retired: Default voices ended 2026-12-31; the flag stays so old
# commands stop clearly), or skip to the next engine.
ELEVENLABS_MODES = ("ask", "browser", "api-default", "skip")
ELEVENLABS_ASK_EXIT = 3
DRAMA3_MARKUP = re.compile(r"\[[^\]\n]*\]|<\|[^|>]*\|>|</?[A-Za-z][A-Za-z-]*>")
# Taiwanese guard (2026-11-28): every engine on every route here speaks Mandarin, so Taiwanese text
# would come out in Mandarin readings. Such text stops with exit 3, like the other "ask the user"
# stops, until the user picks the Taiwanese tool (LazyPack Item 35) or says the text is Mandarin.
LANG_MODES = ("auto", "zh", "nan")
TAIGI_ASK_EXIT = 3
# Romanization marks Mandarin pinyin never uses: Tai-lo/POJ 8th-tone vertical line (U+030D),
# POJ's o-dot (U+0358) and nasal superscript n (U+207F).
TAIGI_ROMAN_MARKS = re.compile("[̍͘ⁿ]")
_LATIN = "A-Za-zÀ-ɏ"
TAIGI_ROMAN_PATTERNS = (
    # tone-number Tai-lo joined by hyphens: tai5-gi2, tsiah8-png7
    re.compile(r"(?<![A-Za-z0-9])[A-Za-z]+[1-9](?:-{1,2}[A-Za-z]+[1-9])+(?![A-Za-z0-9])"),
    # a circumflex (Tai-lo 5th tone) inside hyphen-joined syllables: Tâi-gí
    re.compile(f"[{_LATIN}]*[âêîôûÂÊÎÔÛ][{_LATIN}]*-+[{_LATIN}]"
               f"|[{_LATIN}]-+[{_LATIN}]*[âêîôûÂÊÎÔÛ]"),
)
# Words of written Taiwanese (Ministry of Education characters) that written Mandarin does not
# use. Mandarin look-alikes were left out on purpose: 有影(響), (勇)敢有, 會曉(得), 意猶未(盡).
TAIGI_WORDS = (
    "𪜶", "佮", "恁", "毋是", "毋知", "毋通", "毋過", "毋好", "毋免", "袂曉", "袂使", "袂記",
    "啥物", "按怎", "這馬", "逐家", "今仔日", "明仔載", "昨昏", "佗位", "啥人", "囡仔", "遮爾",
    "遐爾", "佇遮", "佇遐", "佇咧", "足濟", "真濟", "厝邊", "阮兜", "攏是",
)
CJK_CHAR = re.compile("[㐀-鿿\U00020000-\U0002ffff]")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Speak text through a required female/male route, "
            "ending at the on-device voice of that gender (female) or a stop (male)."
        )
    )
    parser.add_argument("text", nargs="?", help="Text to speak.")
    parser.add_argument("--file", "-f", help="Read text from UTF-8 file.")
    parser.add_argument(
        "--out",
        "-o",
        help="Save the audio to this file without playing it (add --play to hear it too). Implies whole-file mode.",
    )
    parser.add_argument(
        "--play",
        action="store_true",
        help=(
            "With --out: also play the saved file once it is written. One synthesis, so nothing is "
            "sent to a cloud engine twice. If that playback fails the file stays saved, the line "
            "play=skipped reason=... is printed and the exit code stays 0. Without --out the audio "
            "plays anyway."
        ),
    )
    parser.add_argument(
        "--lang",
        default=os.environ.get("VOICE_REPLY_LANG") or "auto",
        help=(
            "auto (default) stops with exit 3 when the text looks Taiwanese, since every engine here "
            "reads Mandarin; zh = the user confirmed the text is Mandarin, read it; nan = the user asked "
            "for Taiwanese, stop and ask. Env VOICE_REPLY_LANG passes one choice to a batch (per job only)."
        ),
    )
    parser.add_argument(
        "--voice",
        default=os.environ.get("VOICE_REPLY_EDGE_VOICE"),
        help="Explicit Edge-TTS voice. Overrides the --voice-gender profile.",
    )
    parser.add_argument(
        "--voice-gender",
        "--edge-gender",
        dest="voice_gender",
        choices=sorted(EDGE_VOICE_BY_GENDER),
        help=(
            "Required TTS route. Replies: Edge (HsiaoChen / YunJhe) -> Apple neural -> say "
            "(female) or stop (male). --use narration puts Ming, BreezyVoice, Fish Audio, Breeze Blue "
            "and ElevenLabs first."
        ),
    )
    parser.add_argument(
        "--say-voice",
        default=os.environ.get("VOICE_REPLY_SAY_VOICE") or None,
        help=(
            "Use macOS say with this voice instead of the neural voice of the "
            "--voice-gender route. With --engine say, an explicit --say-voice is the only way to run "
            "without --voice-gender."
        ),
    )
    parser.add_argument(
        "--eleven-voice-id",
        default=os.environ.get(
            "VOICE_REPLY_ELEVENLABS_VOICE_ID", DEFAULT_ELEVENLABS_VOICE_ID
        ),
        help="ElevenLabs voice ID.",
    )
    parser.add_argument(
        "--eleven-model",
        default=os.environ.get(
            "VOICE_REPLY_ELEVENLABS_MODEL", DEFAULT_ELEVENLABS_MODEL
        ),
        help="ElevenLabs model ID.",
    )
    parser.add_argument(
        "--eleven-output-format",
        default=os.environ.get(
            "VOICE_REPLY_ELEVENLABS_OUTPUT_FORMAT",
            DEFAULT_ELEVENLABS_OUTPUT_FORMAT,
        ),
        help="ElevenLabs output format.",
    )
    parser.add_argument(
        "--breeze-voice-id",
        help=(
            "Breeze Blue voice ID (voc_...). Defaults to "
            "VOICE_REPLY_BREEZE_FEMALE_VOICE_ID or VOICE_REPLY_BREEZE_MALE_VOICE_ID "
            "for the selected --voice-gender, then the built-in public voice."
        ),
    )
    parser.add_argument(
        "--breeze-profile",
        default=os.environ.get("VOICE_REPLY_BREEZE_PROFILE") or None,
        help=(
            "Private voice profile name (e.g. your own consented clone). Reads "
            "<profiles dir>/<name>/breeze_voice.json and implies --engine breeze; with "
            "--engine say or local Drama 3 the clone chain skips Fish Audio and Breeze Blue (Ming -> BreezyVoice -> VoxCPM2). "
            "A profile with gender and local_clone_consent but no voice_id always takes that local chain. "
            "Profiles dir: VOICE_REPLY_PROFILES_DIR, else "
            "~/.codex/voxcpm2-voice-cloner/voices."
        ),
    )
    parser.add_argument(
        "--breeze-model",
        default=os.environ.get("VOICE_REPLY_BREEZE_MODEL") or None,
        help="Breeze Blue model ID. Omit to use the API default model.",
    )
    parser.add_argument(
        "--breeze-language",
        default=os.environ.get("VOICE_REPLY_BREEZE_LANGUAGE", DEFAULT_BREEZE_LANGUAGE),
        help="Breeze Blue language code for synthesis and voice listing.",
    )
    parser.add_argument(
        "--breeze-speaker-boost",
        action="store_true",
        default=os.environ.get("VOICE_REPLY_BREEZE_SPEAKER_BOOST", "").strip().lower() in ("1", "true", "yes"),
        help=(
            "Breeze Blue: send voice_settings.use_speaker_boost=true so a cloned voice "
            "stays closer to its sample. Off by default (env: VOICE_REPLY_BREEZE_SPEAKER_BOOST=1)."
        ),
    )
    parser.add_argument(
        "--use",
        choices=["reply", "narration"],
        default=os.environ.get("VOICE_REPLY_USE", "reply"),
        help=(
            "reply (default) keeps the reply route; narration tries Ming 3.0 -> BreezyVoice -> "
            "Fish Audio -> Breeze Blue -> ElevenLabs before Edge and the Apple voices."
        ),
    )
    parser.add_argument(
        "--elevenlabs",
        default=os.environ.get("VOICE_REPLY_ELEVENLABS") or "ask",
        help=(
            "How ElevenLabs is used when the route reaches it: ask (default: stop with exit 3 so "
            "the Agent asks the user), browser (stop with what to make on the ElevenLabs website), "
            "skip (next engine); api-default is retired (Default voices ended 2026-12-31). "
            "Env: VOICE_REPLY_ELEVENLABS."
        ),
    )
    parser.add_argument(
        "--clone-engine",
        choices=["auto", "fish", "elevenlabs"],
        default="auto",
        help=(
            "With --breeze-profile: only the Fish Audio or the ElevenLabs clone, using the "
            "fish_voice_id / elevenlabs_voice_id in breeze_voice.json. Never falls back."
        ),
    )
    parser.add_argument(
        "--engine",
        choices=["auto", "ming", "breezyvoice", "fish", "elevenlabs", "breeze", "drama3", "edge", "say"],
        default=os.environ.get("VOICE_REPLY_ENGINE", "auto"),
        help=(
            "Start the fallback route at this engine. 'say' is the on-device macOS "
            "route (neural voice, then say), for text that must not leave the Mac. "
            "'fish' (Fish Audio S3), 'breeze' and 'drama3' (Fish Audio Drama 3) are cloud engines."
        ),
    )
    parser.add_argument(
        "--fish-model",
        default=os.environ.get("VOICE_REPLY_FISH_MODEL") or None,
        help=(
            f"Model of the Fish step: {', '.join(FISH_MODELS)}. Default: engines.json fish.model, "
            f"else {DEFAULT_FISH_MODEL} (no charge)."
        ),
    )
    parser.add_argument(
        "--drama3-voice-id",
        help=(
            "Fish Audio voice ID for --engine drama3. Defaults to "
            "VOICE_REPLY_DRAMA3_FEMALE_VOICE_ID or VOICE_REPLY_DRAMA3_MALE_VOICE_ID, "
            "then the voice `fish-voice pick` saved for the --voice-gender."
        ),
    )
    parser.add_argument(
        "--drama3-backend",
        choices=["cloud", "local"],
        default=os.environ.get("VOICE_REPLY_DRAMA3_BACKEND", "cloud"),
        help=(
            "With --engine drama3: 'cloud' is api.fish.audio; 'local' is your own "
            "Drama 3 server, or media-asset-kit's MLX runner on a 48GB+ Apple Silicon "
            "Mac (see drama3-local). A failed local request never falls back to a "
            "cloud engine."
        ),
    )
    parser.add_argument(
        "--drama3-url",
        default=os.environ.get("VOICE_REPLY_DRAMA3_LOCAL_URL") or None,
        help="Local Drama 3 server URL. Default: the config, else http://127.0.0.1:8091.",
    )
    parser.add_argument(
        "--drama3-model",
        default=os.environ.get("VOICE_REPLY_DRAMA3_MODEL", DEFAULT_DRAMA3_MODEL),
        help="Fish Audio model header for --engine drama3. A misspelled one is served and billed as s3-pro.",
    )
    parser.add_argument(
        "--no-fallback",
        action="store_true",
        help=(
            "Use only the starting engine (Edge may still retry stream as file). "
            "On failure print stop=no-fallback with the reason and exit 1, "
            "to see why an engine fails instead of hearing another voice."
        ),
    )
    parser.add_argument(
        "--keep-digits",
        action="store_true",
        help=(
            "Send the text as written. By default the clone route (--breeze-profile) and the local engines "
            "without a profile (Ming, BreezyVoice) first get digits, percent, decimals, years, times, money, "
            "fractions and ranges written the way they are said (5.1%% -> 百分之五點一; see spoken_text.py), "
            "because those engines misread them. Fish, Breeze Blue, ElevenLabs, Edge and say are never rewritten."
        ),
    )
    parser.add_argument(
        "--no-peak-limit",
        action="store_true",
        help=(
            f"Clone route only: leave the clone's take as the engine wrote it. By default a take whose true peak "
            f"is above {CLONE_PEAK_MAX_DB} dBTP is run through ffmpeg's limiter (a WAV keeps its length and format; "
            f"a cloud clone's MP3 is encoded again). A take that could not be limited says so on stderr."
        ),
    )
    parser.add_argument("--no-stream", action="store_true", help="Skip Edge-TTS streaming and use whole-file mode.")
    parser.add_argument("--rate", default=os.environ.get("VOICE_REPLY_RATE", "+0%"), help="Edge-TTS rate, e.g. +0%%, -10%%, +15%%.")
    parser.add_argument("--volume", default=os.environ.get("VOICE_REPLY_VOLUME", "+0%"), help="Edge-TTS volume, e.g. +0%%, -20%%.")
    parser.add_argument("--pitch", default=os.environ.get("VOICE_REPLY_PITCH", "+0Hz"), help="Edge-TTS pitch, e.g. +0Hz, -10Hz.")
    parser.add_argument("--dry-run", action="store_true", help="Print selected route without playback or network synthesis.")
    parser.add_argument("--list-edge-voices", action="store_true", help="List Edge-TTS voices and exit.")
    parser.add_argument(
        "--list-breeze-voices",
        action="store_true",
        help=(
            "List Breeze Blue public-catalog Taiwan-Mandarin voices and exit; "
            "narrow with --voice-gender."
        ),
    )
    parser.add_argument("--list-macos-voices", action="store_true", help="List macOS say voices and exit.")
    parser.add_argument(
        "--ref-set",
        default=os.environ.get("VOICE_REPLY_REF_SET") or None,
        help=(
            "Reference voice for this job, by name from engines.json ref_sets (the clip of the "
            "--voice-gender). Used by Ming, BreezyVoice and local Drama 3 (mlx / sglang). Env "
            "VOICE_REPLY_REF_SET passes one choice to a whole batch; set it per job, never in a profile."
        ),
    )
    parser.add_argument("--ref-audio", help="Reference clip for this job, instead of --ref-set (needs --ref-text).")
    parser.add_argument("--ref-text", help="Exact transcript of --ref-audio.")
    parser.add_argument("--list-ref-sets", action="store_true", help="List engines.json ref_sets and exit.")
    parser.add_argument(
        "--save-ref-set",
        metavar="NAME",
        help=(
            "Save --ref-audio / --ref-text as the --voice-gender clip of ref set NAME in engines.json, "
            "then exit. Needs --consent: the speaker is the user or agreed to this use."
        ),
    )
    parser.add_argument("--ref-note", help="With --save-ref-set: a short note shown by --list-ref-sets (accent, source, license).")
    parser.add_argument("--consent", action="store_true", help="With --save-ref-set: confirm the right to use this voice.")
    return parser.parse_args()


def load_elevenlabs_api_key() -> str | None:
    value = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if value:
        return value
    configured = os.environ.get("VOICE_REPLY_ELEVENLABS_KEY_FILE", "").strip()
    secret_path = (
        Path(configured).expanduser()
        if configured
        else Path.home() / ".codex" / "secrets" / "elevenlabs_api_key"
    )
    if secret_path.is_file():
        value = secret_path.read_text(encoding="utf-8").strip()
        return value or None
    return None


def load_breeze_api_key() -> str | None:
    value = os.environ.get("BREEZE_API_KEY", "").strip()
    if value:
        return value
    configured = os.environ.get("VOICE_REPLY_BREEZE_KEY_FILE", "").strip()
    secret_path = (
        Path(configured).expanduser()
        if configured
        else Path.home() / ".codex" / "secrets" / "breeze_api_key"
    )
    if secret_path.is_file():
        value = secret_path.read_text(encoding="utf-8").strip()
        return value or None
    return None


class RedactingStream:
    """Writes through to a stream with a cloned profile's private voice IDs replaced by its name.

    Every line voice-reply prints (results, fallback reasons, SDK error text) may be logged into
    a project by a caller, so the IDs stored in breeze_voice.json never reach stdout or stderr."""

    def __init__(self, stream, secrets: set[str], label: str) -> None:
        self.stream, self.secrets, self.label = stream, sorted(secrets, key=len, reverse=True), label

    def write(self, text: str) -> int:
        for secret in self.secrets:
            text = text.replace(secret, self.label)
        return self.stream.write(text)

    def __getattr__(self, name: str):
        return getattr(self.stream, name)


def redact_profile_ids(args: argparse.Namespace) -> None:
    data = getattr(args, "profile_data", None) or {}
    keys = ("voice_id", "fish_voice_id", "elevenlabs_voice_id")
    secrets = {str(data.get(k, "")).strip() for k in keys} | {str(args.breeze_voice_id or "").strip()}
    secrets = {s for s in secrets if len(s) >= 6}
    if secrets:
        label = f"<profile:{args.breeze_profile}>"
        sys.stdout = RedactingStream(sys.stdout, secrets, label)
        sys.stderr = RedactingStream(sys.stderr, secrets, label)


def load_breeze_profile(args: argparse.Namespace) -> str | None:
    """Apply --breeze-profile. Returns an error message, or None on success."""
    if not args.breeze_profile:
        return None
    base = os.environ.get("VOICE_REPLY_PROFILES_DIR", "").strip()
    root = Path(base).expanduser() if base else Path.home() / ".codex/voxcpm2-voice-cloner/voices"
    path = root / args.breeze_profile / "breeze_voice.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return (f"breeze-profile-unavailable:{path}:{type(exc).__name__} how=a profile made only on this machine "
                "needs voxcpm2-voice-cloner `voice_cloner.py mark-local --voice <name> --voice-gender female|male "
                "--consent` (after the speaker agrees)")
    if not isinstance(data, dict):
        return f"breeze-profile-unavailable:{path}:not-an-object"
    voice_id = str(data.get("voice_id", "")).strip()
    gender = str(data.get("gender") or "").strip().lower()
    gender = {"女": "female", "女性": "female", "女聲": "female", "男": "male", "男性": "male", "男聲": "male"}.get(gender, gender)
    # A profile made only on this machine has no Breeze Blue voice_id. It may clone locally when it
    # states the speaker's gender and their consent to local cloning; it never reaches the cloud clone.
    local_only_profile = not voice_id and gender in ("female", "male") and data.get("local_clone_consent") is True
    if not voice_id and not local_only_profile:
        return (f"breeze-profile-missing-voice-id:{path} how=a local-only profile needs "
                '"gender": "female|male" and "local_clone_consent": true (voice_cloner.py mark-local)')
    cloud_engine = args.engine in ("fish", "breeze", "elevenlabs", "edge") or (
        args.engine == "drama3" and args.drama3_backend != "local")
    if local_only_profile and (args.clone_engine != "auto" or cloud_engine):
        # The speaker agreed to cloning on this machine only: no cloud clone engine, whatever the flags say.
        used = f"--clone-engine {args.clone_engine}" if args.clone_engine != "auto" else f"--engine {args.engine}"
        return (f"breeze-profile-local-only:{args.breeze_profile} is a local-only profile (no Breeze Blue voice_id), "
                f"so {used} would send the text to a cloud service. Drop it and the local chain runs. Using a cloud "
                "clone needs a cloud clone of this voice made first and the user's separate confirmation.")
    args.local_only_profile = local_only_profile
    args.breeze_voice_id = args.breeze_voice_id or voice_id or None
    # Profiles are hand-edited: " Female " means female. Anything else leaves the gender unknown (asked for).
    profile_gender = gender if gender in ("female", "male") else None
    if args.voice_gender and profile_gender and args.voice_gender != profile_gender:
        # A cloned voice is the speaker's own voice, so its gender comes from the profile.
        return (f"breeze-profile-gender-conflict:{args.breeze_profile} profile gender={profile_gender} but "
                f"--voice-gender {args.voice_gender}. A cloned voice keeps the speaker's own gender, which the "
                "profile decides: drop --voice-gender, or fix the profile if it is wrong.")
    args.voice_gender = args.voice_gender or profile_gender
    if args.engine in ("elevenlabs", "edge") or (args.engine == "drama3" and args.drama3_backend != "local"):
        # These would silently become a Breeze Blue clone; the named clouds have their own flag.
        return (f"breeze-profile-engine-conflict: --engine {args.engine} is not a clone engine. Drop --engine, "
                "or use --clone-engine fish|elevenlabs for a clone made in that service.")
    # Clone chain start: auto begins at Ming; --engine fish or breeze starts at that cloud clone.
    # --engine say and local Drama 3 mean the text must stay on this machine: the same chain
    # without the Fish Audio and Breeze Blue cloud clones (Ming -> BreezyVoice -> VoxCPM2 -> stop).
    args.text_local_only = args.engine == "say" or (args.engine == "drama3" and args.drama3_backend == "local")
    args.clone_local_only = local_only_profile or args.text_local_only
    if args.clone_local_only and args.engine not in GPU_ENGINES:
        args.clone_start = "ming"
    else:
        args.clone_start = args.engine if args.engine in (*GPU_ENGINES, "fish") else (
            "ming" if args.engine == "auto" else "breeze")
    args.clone_auto = args.engine in ("auto", "say") or args.engine == "drama3"
    args.profile_data = data
    args.engine = "breeze"
    args.profile_dir = path.parent
    args.local_clone_consent = data.get("local_clone_consent") is True
    return None


def voxcpm2_clone_file(text: str, args: argparse.Namespace) -> tuple[bool, str]:
    """Local fallback for --breeze-profile: VoxCPM2 clone of the same profile."""
    if not getattr(args, "local_clone_consent", False):
        return False, "voxcpm2-skipped:profile-lacks-local_clone_consent"
    # Like Ming and BreezyVoice, each machine switches VoxCPM2 on in engines.json (it is slow on CPU).
    entry = load_engines_config().get("voxcpm2") or {}
    if not isinstance(entry, dict) or entry.get("enabled") is not True:
        return False, f"voxcpm2-off:{engines_config_path().name}"
    home = Path(os.environ.get("VOXCPM2_HOME", "") or Path.home() / ".codex/voxcpm2-voice-cloner").expanduser()
    python = home / ".venv/bin/python"
    tool = Path(__file__).resolve().parents[2] / "voxcpm2-voice-cloner/scripts/voice_cloner.py"
    if not python.exists() or not tool.exists():
        return False, f"voxcpm2-unavailable:{'runtime' if not python.exists() else 'skill'}"
    # auto = CUDA, then MPS (Apple Silicon, float32), then CPU, decided by the official runtime.
    # An explicit VOICE_REPLY_VOXCPM2_DEVICE (cpu, mps, cuda, cuda:N, xpu) is used as given.
    device = os.environ.get("VOICE_REPLY_VOXCPM2_DEVICE", "").strip().lower() or "auto"
    auto = device == "auto"

    def command(dev: str) -> list[str]:
        return [
            str(python), str(tool), "clone",
            "--voice", args.breeze_profile, "--text", text, "--consent",
            "--device", dev,
            "--steps", os.environ.get("VOICE_REPLY_VOXCPM2_STEPS", "4"),
        ]

    if args.dry_run:
        return True, f"dry-run mode=voxcpm2-local-clone voice={args.breeze_profile} device={device}"
    keep_file = bool(args.out)
    try:
        if keep_file:
            # written beside --out and moved onto it only when the clone succeeded (see staged_output)
            target, place = staged_output(Path(args.out).expanduser(), ".voice-reply-voxcpm2-")
        else:
            target = engine_temp(".voice-reply-voxcpm2-", ".wav")
    except OSError as exc:  # a read-only folder, ...: the clone fails like any other failure
        return False, f"voxcpm2-failed:{type(exc).__name__}:{exc.strerror or exc}"
    try:
        try:
            done = engine_run(command(device) + ["--output", str(target)], check=True,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        except subprocess.CalledProcessError as exc:
            # The float32 model needs about 9 GiB of Metal memory, so an 8 GB Mac runs out on MPS.
            # Only auto (default or written out) retries, once, on CPU, and only when the runtime
            # reports that MPS ran out of memory: the same profile, just slower. CUDA or CPU running
            # out of memory, and an explicit device, are failures.
            if not auto or not MPS_OOM.search(exc.stderr or "") or ENGINE_STOP.is_set():
                raise
            print("retry=voxcpm2-cpu reason=mps-out-of-memory (set VOICE_REPLY_VOXCPM2_DEVICE=cpu to skip MPS)",
                  file=sys.stderr)
            device = "cpu"
            done = engine_run(command(device) + ["--output", str(target)], check=True,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        # voice_cloner.py prints WARN: lines (for example an output file inside a Git repo that no
        # .gitignore rule covers); they are for the user, so pass them on. Its Git check saw the temp
        # name, so that one is made again for --out itself (git_unignored_warning).
        for line in (getattr(done, "stderr", None) or "").splitlines():
            if line.startswith("WARN:") and str(target) not in line:
                print(line, file=sys.stderr)
        empty = empty_take(target, "voxcpm2")  # exit 0 without writing: --out keeps its earlier take
        if empty:
            return False, empty
        print(limit_clone_peak(target, args), file=sys.stderr)
        if keep_file:
            publish(target, place)
            warning = git_unignored_warning(Path(args.out).expanduser())
            if warning:
                print(warning, file=sys.stderr)
        else:
            play_take(target, "voxcpm2-local-clone")
        return True, (f"mode=voxcpm2-local-clone voice={args.breeze_profile} device={device} "
                      f"output={Path(args.out).expanduser() if keep_file else '<temp>'}")
    except subprocess.CalledProcessError as exc:
        tail = " ".join((exc.stderr or "").split())[-200:]
        return False, f"voxcpm2-failed:{tail}"
    except OSError as exc:  # the runtime's python exists but cannot run (permissions, broken venv)
        return False, f"voxcpm2-failed:{type(exc).__name__}:{exc.strerror or exc}"
    finally:
        target.unlink(missing_ok=True)  # the temp file; after publish() it is already gone


MPS_OOM = re.compile(r"\bmps\b[^\n]*out of memory|out of memory[^\n]*\bmps\b", re.IGNORECASE)


def voxcpm2_how(msg: str) -> str:
    """How to switch VoxCPM2 on, for a local clone that stopped. Never a different voice."""
    if msg.startswith("voxcpm2-off"):
        return f' how=set "voxcpm2": {{"enabled": true}} in {engines_config_path()}'
    if msg.startswith("voxcpm2-unavailable:runtime"):
        return (" how=install the runtime with voxcpm2-voice-cloner/scripts/setup_runtime.sh, then enable it in "
                "engines.json (the first clone downloads about 4.6 GB of model weights; ask before both)")
    if msg.startswith("voxcpm2-unavailable:skill"):
        return " how=install the voxcpm2-voice-cloner skill next to voice-reply"
    if msg.startswith("voxcpm2-skipped:profile-lacks-local_clone_consent"):
        return (' how=only after the speaker agrees: add "local_clone_consent": true to the profile '
                "(voice_cloner.py mark-local)")
    return ""


def engines_config_path() -> Path:
    configured = os.environ.get("VOICE_REPLY_ENGINES_CONFIG", "").strip()
    if configured:
        return Path(configured).expanduser()
    home = os.environ.get("VOICE_REPLY_HOME", "").strip()
    return (Path(home).expanduser() if home else Path.home() / ".codex/voice-reply") / "engines.json"


def load_engines_config() -> dict:
    try:
        data = json.loads(engines_config_path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def engine_enabled(name: str) -> bool:
    entry = load_engines_config().get(name) or {}
    return isinstance(entry, dict) and entry.get("enabled") is True


def drama3_local_server() -> str:
    local = load_drama3_config().get("local") or {}
    return os.environ.get("VOICE_REPLY_DRAMA3_LOCAL_SERVER", "").strip() or local.get("server") or "fish-speech"


def ref_sets() -> dict:
    sets = load_engines_config().get("ref_sets") or {}
    return {k: v for k, v in sets.items() if isinstance(v, dict)} if isinstance(sets, dict) else {}


def chosen_ref(args: argparse.Namespace) -> tuple[str, str, str] | None:
    """(ref_audio, ref_text, label) of the reference picked for this job, or None.

    Checked by check_ref_choice() before any engine runs, so the values here are valid."""
    if getattr(args, "ref_audio", None):
        return args.ref_audio, args.ref_text or "", Path(args.ref_audio).name
    name = getattr(args, "ref_set", None)
    if name:
        entry = ref_sets()[name][args.voice_gender]
        return entry["ref_audio"], entry["ref_text"], name
    return None


def check_ref_choice(args: argparse.Namespace) -> str | None:
    """Usage error for a bad --ref-set / --ref-audio, else None."""
    if args.ref_audio or args.ref_text:
        if not (args.ref_audio and args.ref_text):
            return "--ref-audio and --ref-text go together (the transcript must match the clip exactly)."
        if not Path(args.ref_audio).expanduser().is_file():
            return f"--ref-audio not found: {args.ref_audio}"
        args.ref_audio = str(Path(args.ref_audio).expanduser().resolve())
        args.ref_set = None
        return None
    if not args.ref_set:
        return None
    entry = ref_sets().get(args.ref_set)
    if entry is None:
        return f"--ref-set {args.ref_set}: no such set in {engines_config_path()} (have: {', '.join(ref_sets()) or 'none'})."
    clip = entry.get(args.voice_gender or "")
    if not (isinstance(clip, dict) and clip.get("ref_text") and Path(str(clip.get("ref_audio", ""))).expanduser().is_file()):
        return f"--ref-set {args.ref_set} has no usable {args.voice_gender} clip (needs ref_audio on disk and ref_text)."
    return None


def ref_ask(args: argparse.Namespace, engine: str) -> str | None:
    """Stop message when this machine wants the user to pick a reference for every job (engines.json
    ask_ref: true; decided 2026-11-26 for engines without a Taiwanese-accent voice) and none was picked."""
    if chosen_ref(args) or load_engines_config().get("ask_ref") is not True:
        return None
    sets = [n for n, s in ref_sets().items() if isinstance(s.get(args.voice_gender or ""), dict)]
    return (f"stop=ref-ask engine={engine} gender={args.voice_gender} sets={','.join(sets) or 'none'} -> "
            f"{engine} has no Taiwanese-accent voice: ask the user which Taiwanese-accent reference to use for "
            "this job (voice-reply --list-ref-sets), or ask for a recording and its exact transcript; then rerun "
            "with --ref-set <name> (or env VOICE_REPLY_REF_SET for a batch) or --ref-audio <wav> --ref-text <text>")


def list_ref_sets(args: argparse.Namespace) -> int:
    sets = ref_sets()
    print(f"ref_sets in {engines_config_path()} (ask_ref={load_engines_config().get('ask_ref') is True}):")
    for name, entry in sets.items():
        genders = [g for g in ("female", "male") if isinstance(entry.get(g), dict)]
        print(f"  {name}: {'/'.join(genders) or 'no clips'}" + (f"  {entry.get('note')}" if entry.get("note") else ""))
    if not sets:
        print("  (none) save one with --save-ref-set <name> --voice-gender ... --ref-audio ... --ref-text ... --consent")
    return 0


def save_ref_set(args: argparse.Namespace) -> int:
    if not args.consent:
        print("Refusing: pass --consent to confirm the speaker is you or agreed to this use.", file=sys.stderr)
        return 2
    if not (args.voice_gender and args.ref_audio and args.ref_text):
        print("--save-ref-set needs --voice-gender, --ref-audio and --ref-text.", file=sys.stderr)
        return 2
    problem = check_ref_choice(args)
    if problem:
        print(problem, file=sys.stderr)
        return 2
    path = engines_config_path()
    config = load_engines_config()
    entry = config.setdefault("ref_sets", {}).setdefault(args.save_ref_set, {})
    entry[args.voice_gender] = {"ref_audio": args.ref_audio, "ref_text": args.ref_text, "consent": True}
    if args.ref_note:
        entry["note"] = args.ref_note
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"saved ref set {args.save_ref_set} {args.voice_gender} -> {path}")
    return 0


def narration_refs(args: argparse.Namespace) -> tuple[str | None, str | None]:
    picked = chosen_ref(args)
    if picked:
        return picked[0], picked[1]
    if load_engines_config().get("ask_ref") is True:
        return None, None  # a machine that asks never falls back to a standing default
    entry = (load_engines_config().get("narration_refs") or {}).get(args.voice_gender or "") or {}
    if not isinstance(entry, dict):
        return None, None
    return entry.get("ref_audio"), entry.get("ref_text")


def ming_builtin_voice(args: argparse.Namespace) -> str | None:
    """Narration only: the Ming built-in voice picked by listening for this gender (engines.json ming.voices)."""
    voices = (load_engines_config().get("ming") or {}).get("voices") or {}
    value = voices.get(args.voice_gender or "") if isinstance(voices, dict) else None
    return str(value).strip() or None if value else None


def profile_refs(args: argparse.Namespace) -> tuple[str | None, str | None]:
    folder = getattr(args, "profile_dir", None)
    if not folder:
        return None, None
    audio, prompt = folder / "ref_voice.wav", folder / "prompt.txt"
    text = prompt.read_text(encoding="utf-8").strip() if prompt.is_file() else None
    return (str(audio) if audio.is_file() else None), text


def git_unignored_warning(out: Path) -> str | None:
    """The WARN line for a voiced file inside a Git repo that no .gitignore rule covers (generated speech
    is personal voice data), as voice_cloner.py prints it; None outside a repo or without git."""
    out = Path(os.path.abspath(out))
    folder = out.parent
    while not folder.is_dir() and folder != folder.parent:
        folder = folder.parent
    if not any((up / ".git").exists() for up in (folder, *folder.parents)):
        return None  # not in a repo: no git call at all
    try:
        top = engine_run(["git", "-C", str(folder), "rev-parse", "--show-toplevel"],
                         capture_output=True, text=True, timeout=10)
        if top.returncode != 0:
            return None
        check = engine_run(["git", "-C", str(folder), "check-ignore", "-q", str(out)],
                           capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    if check.returncode != 1:
        return None
    return (f"WARN: {out} is inside the Git repo {top.stdout.strip()} and no .gitignore rule covers it; add an "
            "audio rule (for example *.wav) before committing, unless publishing this file is intended.")


UMASK = os.umask(0o022)
os.umask(UMASK)  # read once here: changing it later, with engine threads running, would race


def real_folder(out: Path) -> Path:
    """The folder a take for --out is finally written to: a symlinked --out's target folder. Temp files
    go there, so publish() is a rename on the same file system."""
    return Path(os.path.realpath(out)).parent


def staged_output(out: Path, prefix: str) -> tuple[Path, Path]:
    """(temp, place) for an engine that writes --out: it writes temp, in the folder --out is finally
    written to under a temp name, and publish() moves that onto place (--out, or the file a symlinked
    --out points at) only when the engine succeeded. A cancelled or failed run never leaves a
    half-written --out, and an older --out is never passed off as the new take (it is left as it was).
    Raises OSError (a read-only folder, ...): callers report it as their engine's failure."""
    place = Path(os.path.realpath(out))
    return engine_temp(prefix, out.suffix, place.parent), place


PAID_ENGINES = ("elevenlabs", "breeze", "fish", "drama3", "remote")  # cost credit or quota; remote: a runner marked "local": false
TAKE_NOTE_DAYS = 180


def take_note(place: Path) -> Path:
    """Where this machine notes which engine made the take at this path (a hashed name, no path or text in it)."""
    home = os.environ.get("AGENT_DATA_HOME") or os.path.expanduser("~/.local/share/agent-tools")
    return Path(home) / "voice-reply" / "takes" / hashlib.sha256(os.fsencode(place)).hexdigest()[:40]


def file_digest(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def remember_take(place: Path, engine: str) -> None:
    """Failing to write the note never fails the take: the next run then only keeps one file more."""
    if place.name.startswith(".voice-reply-"):
        return
    note = take_note(place)
    with contextlib.suppress(OSError):
        note.parent.mkdir(parents=True, exist_ok=True)
        note.write_text(f"{file_digest(place)} {engine}\n", encoding="utf-8")  # a torn one reads as "not known"
        if note.name.startswith("00"):  # now and then: notes of takes long gone
            for old in note.parent.iterdir():
                if old.stat().st_mtime < time.time() - TAKE_NOTE_DAYS * 86400:
                    old.unlink()


def keep_earlier_take(temp: Path, place: Path, info: os.stat_result) -> Path | None:
    """Before a take replaces the file at --out: put that file aside as _prev/<time>/<name> beside it, unless
    it is the same audio, is empty, or is exactly what a free engine wrote there. So a take that cost
    credit, a recording of the user's own and an edited file are never lost to a second run. A folder, not
    another name beside it: whoever reads *.wav there must not pick up the old take (another name is only used
    when _prev cannot be a folder)."""
    if not info.st_size:
        return None
    old = file_digest(place)
    if old == file_digest(temp):
        return None
    try:
        made, engine = take_note(place).read_text(encoding="utf-8").split()
    except (OSError, ValueError):
        made = engine = ""
    if made == old and engine not in PAID_ENGINES:
        return None
    kept = spare_place(place)
    try:
        if info.st_nlink > 1:
            shutil.copy2(place, kept)  # put_take writes through a hard link: the old take needs a copy of its own
        else:
            os.rename(place, kept)  # needs no room, so a full disk does not cost the new take
    except BaseException:
        drop_kept(kept, place)
        raise
    return kept


def spare_place(place: Path) -> Path:
    stamp, shelf = time.strftime("%Y%m%d-%H%M%S"), place.parent / "_prev"
    for n in range(1, 1000):
        when = stamp if n == 1 else f"{stamp}-{n}"
        try:
            (shelf / when).mkdir(parents=True)
            return shelf / when / place.name
        except OSError:
            if shelf.is_dir() and (shelf / when).exists():
                continue  # taken a moment ago: the next number
        beside = place.with_name(f"{place.stem[:60]}.before-{when}{place.suffix}")  # _prev is a file, a dead link, ...
        if not os.path.lexists(beside):
            return beside
    raise OSError(errno.EEXIST, "no free name to keep the earlier take", str(place))


@contextlib.contextmanager
def one_at_a_time(place: Path):
    """Two runs with the same --out: the second waits until the first has put its take there, or both would
    set the same old file aside, or one paid take would go unnoticed. No lock (Windows, no room, 20 s): go on."""
    held = None
    if place.name.startswith(".voice-reply-"):  # a temp name of this run: nobody else writes it
        yield
        return
    with contextlib.suppress(OSError, ImportError):
        import fcntl
        note = take_note(place)
        note.parent.mkdir(parents=True, exist_ok=True)
        held = open(note.with_name(f"{note.name}.lock"), "w")
        for _ in range(400):
            try:
                fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                time.sleep(0.05)
    try:
        yield
    finally:
        if held is not None:
            held.close()


def drop_kept(kept: Path | None, place: Path) -> None:
    """The new take did not get to --out: what was put aside for it goes back (a copy is just removed)."""
    if kept is None:
        return
    with contextlib.suppress(OSError):
        if place.exists():
            kept.unlink(missing_ok=True)
        elif kept.exists():
            os.rename(kept, place)
        if kept.parent.parent.name == "_prev":
            kept.parent.rmdir()
            kept.parent.parent.rmdir()  # only when nothing else is kept there


def publish(temp: Path, out: Path, engine: str = "local") -> None:
    """Put a finished take at --out (see put_take). An earlier file there that a paid engine made, or that
    voice-reply did not make, stays as _prev/<time>/<name> (keep_earlier_take); a note on stderr says where."""
    engine_allowed()
    place, kept, mode = Path(os.path.realpath(out)), None, None
    with one_at_a_time(place):
        with contextlib.suppress(FileNotFoundError):  # gone since: another program's doing, and nothing to keep
            info = place.stat()
            if stat.S_ISREG(info.st_mode) and os.access(place, os.W_OK):  # put_take refuses a read-only one
                kept, mode = keep_earlier_take(temp, place, info), stat.S_IMODE(info.st_mode)
        try:
            put_take(temp, out, mode)
        except BaseException:
            drop_kept(kept, place)
            raise
        remember_take(place, engine)
    if kept is not None:
        print(f"note=earlier-take-kept={kept}", file=sys.stderr, flush=True)


def put_take(temp: Path, out: Path, mode: int | None = None) -> None:
    """Move a finished take onto --out the way an engine writing --out itself would have left it: a
    symlinked --out stays a link (its target is written), a file it replaces keeps its mode, a hard-linked
    one is written in place so every link sees the new take, and a read-only one is not replaced
    (PermissionError, the engine's failure). A new file gets the usual mode (mkstemp makes 0600), or `mode`:
    that of the file publish() has just put aside. On
    another file system (EXDEV) the take is copied, then the temp file removed."""
    engine_allowed()
    place = Path(os.path.realpath(out))
    try:
        info = place.stat()
    except FileNotFoundError:
        info = None
    if info is not None and stat.S_ISREG(info.st_mode):
        if not os.access(place, os.W_OK):
            raise PermissionError(errno.EACCES, "--out is read-only", str(place))
        if info.st_nlink > 1:
            # Written in place (same inode, so every hard link gets the new take). That is not atomic, so
            # the old take is kept aside first and put back if the copy fails part way (a full disk):
            # --out then still holds the old take, never half of the new one. This needs room for one
            # more copy of the old take and a writable folder; without them it fails before --out is
            # touched. The copy kept aside is not in ENGINE_TEMPS: a cancel must not remove what may be
            # the only whole copy of the old take. If putting it back fails too, it is left in place
            # and named in the error.
            keep = engine_temp(".voice-reply-old-", place.suffix, place.parent)
            ENGINE_TEMPS.discard(keep)
            drop_keep = True
            try:
                shutil.copyfile(place, keep)
                try:
                    shutil.copyfile(temp, place)
                except BaseException as failed:
                    try:
                        shutil.copyfile(keep, place)
                    except BaseException:
                        drop_keep = False
                        # Printed whole here too: an engine's error line is cut short, a long path with it.
                        print(f"note=out-half-written old-take-kept={keep}", file=sys.stderr, flush=True)
                        raise OSError(errno.EIO, f"--out is half-written; the old take is kept at {keep}",
                                      str(place)) from failed
                    raise
            finally:
                if drop_keep:
                    keep.unlink(missing_ok=True)
            temp.unlink(missing_ok=True)
            return
        mode = stat.S_IMODE(info.st_mode)
    elif mode is None:
        mode = 0o666 & ~UMASK
    temp.chmod(mode)
    try:
        os.replace(temp, place)
    except OSError as exc:
        if exc.errno != errno.EXDEV:
            raise
        # Across file systems: copy beside --out first, then rename there (same file system), so --out
        # is never half-written; a direct copy only if even that rename cannot be done.
        beside = engine_temp(".voice-reply-", place.suffix, place.parent)
        try:
            shutil.copyfile(temp, beside)
            beside.chmod(mode)
            try:
                os.replace(beside, place)
            except OSError as again:
                if again.errno != errno.EXDEV:
                    raise
                shutil.copyfile(beside, place)
        finally:
            beside.unlink(missing_ok=True)
            ENGINE_TEMPS.discard(beside)
        temp.unlink(missing_ok=True)


def convert_take(master: Path, final: Path, prefix: str) -> tuple[bool, str]:
    """Turn a WAV master into --out. Converted in --out's real folder first and moved on with publish(), so
    a failed conversion leaves --out as it was, and a symlinked --out stays a link."""
    place = Path(os.path.realpath(final))
    # the format is the one --out asks for, whatever the file a link points at is called
    ready = engine_temp(f".voice-reply-{prefix}-", final.suffix, place.parent)
    try:
        if final.suffix.lower() in ("", ".wav"):   # the master already is that: copy it
            shutil.copyfile(master, ready)
        else:
            ok, reason = deliver_audio(master, ready, ".wav", prefix)
            if not ok:
                return False, reason
        if not ready.is_file() or not ready.stat().st_size:
            return False, f"{prefix}-no-output"
        publish(ready, place, prefix)
        return True, str(final)
    finally:
        ready.unlink(missing_ok=True)


PEAK_LINE = re.compile(r"Peak:\s+(-?[\d.]+|-?inf) dBFS")
PEAK_STEP_DB = 0.5   # the limiter is set this far under the ceiling, then lower again if the result still reads above it
PEAK_TRIES = 4
WAV_CODECS = {2: "pcm_s16le", 3: "pcm_s24le", 4: "pcm_s32le"}


def true_peak_db(path: Path) -> float | None:
    """True peak of an audio file in dBTP (ffmpeg ebur128, 4x oversampled); None when it cannot be measured."""
    if not shutil.which("ffmpeg"):
        return None
    try:
        done = engine_run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true",
                           "-f", "null", "-"], capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.SubprocessError):
        return None
    found = PEAK_LINE.findall(done.stderr.split("Summary:")[-1]) if "Summary:" in done.stderr else []
    if not found:
        return None
    return float("-inf") if "inf" in found[-1] else float(found[-1])


PEAK_HELD = re.compile(r"peak-limit=(?:off$|not-needed |\S+->)")
NOT_LIMITED = " (this take was not limited)"   # no "WARN:" prefix: callers pass WARN: lines on as the cloner's own
RATE_LINE = re.compile(r"Audio:[^\n]*?(\d+) Hz")


def limit_clone_peak(path: Path, args: argparse.Namespace) -> str:
    """Hold a clone's take under CLONE_PEAK_MAX_DB dBTP, in place, before it is published or played: a WAV with
    limit_wav_peak(), anything else (the cloud clones answer in MP3) with limit_encoded_peak(). Returns one line
    for stderr. A take that was neither found under the ceiling nor brought under it ends in NOT_LIMITED, so
    no take leaves unlimited without saying so."""
    if getattr(args, "no_peak_limit", False):
        return "peak-limit=off"
    try:
        with wave.open(str(path), "rb") as handle:
            shape = handle.getframerate(), handle.getsampwidth(), handle.getnframes()
    except (wave.Error, EOFError, OSError):
        # a file called .wav that is not PCM (float, or not audio at all) is not re-encoded under that name
        note = "peak-limit=skipped:not-a-pcm-wav" if path.suffix.lower() == ".wav" else limit_encoded_peak(path)
    else:
        note = limit_wav_peak(path, *shape)
    return note if PEAK_HELD.match(note) else note + NOT_LIMITED


def audio_rate(path: Path) -> int | None:
    """Sample rate ffmpeg reads from the file's first audio stream; None when it reads none."""
    try:
        done = engine_run(["ffmpeg", "-hide_banner", "-i", str(path)], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    found = RATE_LINE.search(done.stderr or "")
    return int(found.group(1)) if found else None


def limit_encoded_peak(path: Path) -> str:
    """The same limiter for a take that is not a PCM WAV. Only a take above the ceiling is touched: it is
    decoded, limited and encoded again in the format its suffix names (one more lossy generation, 192 kbit/s),
    measured again as encoded (an encoder can overshoot, so the limiter is set lower on each try), and only then
    put in place of the first file. Needs nothing but ffmpeg."""
    before = true_peak_db(path)
    if before is None:
        return "peak-limit=unchecked:not-audio-or-no-ffmpeg"
    if before <= CLONE_PEAK_MAX_DB:
        return f"peak-limit=not-needed true-peak={before:.1f}dBTP"
    rate = audio_rate(path)
    if not rate:
        return f"peak-limit=failed:sample-rate-unknown true-peak={before:.1f}dBTP"
    ready = engine_temp(".voice-reply-limit-", path.suffix, path.parent)
    try:
        for attempt in range(1, PEAK_TRIES + 1):
            ceiling = 10 ** ((CLONE_PEAK_MAX_DB - PEAK_STEP_DB * attempt) / 20)
            for latency in (":latency=true", ""):   # an older ffmpeg has no latency option
                chain = (f"aresample={rate * 4},alimiter=limit={ceiling:.5f}:level=false:attack=5:release=50{latency},"
                         f"aresample={rate}")
                done = engine_run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-vn", "-af", chain,
                                   "-b:a", "192k", str(ready)], capture_output=True, text=True, timeout=600)
                if done.returncode == 0 and ready.stat().st_size:
                    break
            else:
                return f"peak-limit=failed:ffmpeg true-peak={before:.1f}dBTP"
            after = true_peak_db(ready)
            if after is not None and after <= CLONE_PEAK_MAX_DB:
                os.chmod(ready, stat.S_IMODE(path.stat().st_mode))
                os.replace(ready, path)
                return (f"peak-limit={before:.1f}->{after:.1f}dBTP "
                        f"re-encoded={path.suffix.lstrip('.').lower() or 'audio'}")
        return f"peak-limit=failed:still-above-{CLONE_PEAK_MAX_DB} true-peak={before:.1f}dBTP"
    except (OSError, subprocess.SubprocessError) as exc:
        return f"peak-limit=failed:{type(exc).__name__} true-peak={before:.1f}dBTP"
    finally:
        ready.unlink(missing_ok=True)
        ENGINE_TEMPS.discard(ready)


def reused_take_peak(path: Path, args: argparse.Namespace) -> str:
    """For a custom runner marked "reuses_output": the file at --out is the runner's own proof of what it made,
    so it is measured and never rewritten. Above the ceiling the line says the take was not limited."""
    if getattr(args, "no_peak_limit", False):
        return "peak-limit=off"
    peak = true_peak_db(path)
    if peak is None:
        return "peak-limit=unchecked:runner-reuses-its-output" + NOT_LIMITED
    if peak <= CLONE_PEAK_MAX_DB:
        return f"peak-limit=not-needed true-peak={peak:.1f}dBTP"
    return (f"peak-limit=not-limited:runner-reuses-its-output true-peak={peak:.1f}dBTP "
            f"above={CLONE_PEAK_MAX_DB}dBTP" + NOT_LIMITED)


def limit_wav_peak(path: Path, rate: int, width: int, frames: int) -> str:
    """The WAV half of limit_clone_peak().

    Measured 2027-01-01: Ming's clone takes sat at 0.0 dBFS with full-scale samples, so they failed the
    delivery check and clipped once raised to the loudness target. Only ffmpeg's limiter runs (at 4x the
    sample rate, so peaks between samples count); a take already under the ceiling is not rewritten at all.
    Length, sample rate, channels and sample width stay as they were. Returns one line for stderr (the mode= line
    stays as it was: callers compare it between lines and read output= to its end)."""
    codec = WAV_CODECS.get(width)
    before = true_peak_db(path)
    if before is None or codec is None or not frames:
        return "peak-limit=skipped:" + ("no-ffmpeg-or-unmeasured" if before is None else "sample-width")
    if before <= CLONE_PEAK_MAX_DB:
        return f"peak-limit=not-needed true-peak={before:.1f}dBTP"
    ready = engine_temp(".voice-reply-limit-", ".wav", path.parent)
    try:
        for attempt in range(1, PEAK_TRIES + 1):
            ceiling = 10 ** ((CLONE_PEAK_MAX_DB - PEAK_STEP_DB * attempt) / 20)
            for latency in (":latency=true", ""):   # an older ffmpeg has no latency option
                chain = (f"aresample={rate * 4},alimiter=limit={ceiling:.5f}:level=false:attack=5:release=50{latency},"
                         f"aresample={rate},apad=whole_len={frames},atrim=end_sample={frames}")
                done = engine_run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-af", chain, "-c:a", codec,
                                   "-f", "wav", str(ready)], capture_output=True, text=True, timeout=600)
                if done.returncode == 0 and ready.stat().st_size:
                    break
            else:
                return f"peak-limit=failed:ffmpeg true-peak={before:.1f}dBTP"
            after = true_peak_db(ready)
            if after is not None and after <= CLONE_PEAK_MAX_DB:
                os.chmod(ready, stat.S_IMODE(path.stat().st_mode))
                os.replace(ready, path)
                return f"peak-limit={before:.1f}->{after:.1f}dBTP"
        return f"peak-limit=failed:still-above-{CLONE_PEAK_MAX_DB} true-peak={before:.1f}dBTP"
    except (OSError, subprocess.SubprocessError) as exc:
        return f"peak-limit=failed:{type(exc).__name__} true-peak={before:.1f}dBTP"
    finally:
        ready.unlink(missing_ok=True)
        ENGINE_TEMPS.discard(ready)


def long_option(part: str, name: str) -> bool:
    """part is --name or --name=value, abbreviated the way argparse accepts it."""
    flag = part.split("=", 1)[0]
    return len(flag) > 2 and name.startswith(flag)


def media_kit_tts_args(command: object) -> list[str] | None:
    """The arguments after `tts` when command is media_kit.py tts (global --home may come first), else None."""
    parts = [str(p) for p in command] if isinstance(command, list) else []
    for i, part in enumerate(parts):
        if Path(part).name != "media_kit.py":
            continue
        rest = parts[i + 1:]
        while rest and long_option(rest[0], "--home"):
            rest = rest[1 if "=" in rest[0] else 2:]
        if rest[:1] == ["tts"]:
            return rest[1:]
    return None


def runs_media_kit_tts(command: object) -> bool:
    """media-asset-kit's BreezyVoice runner written out as a custom command."""
    return media_kit_tts_args(command) is not None


def media_kit_tts_problem(command: object) -> str | None:
    """Why a written-out media_kit.py tts command cannot produce --out: with any seed count but 1 (its default
    is 2) it writes <name>_s<N>.wav and leaves --out alone, so an older file there would pass for the new line."""
    rest = media_kit_tts_args(command)
    if rest is None:
        return None
    seeds = "2"
    for i, part in enumerate(rest):
        if long_option(part, "--jobs"):
            return "command-uses-jobs (voice-reply makes one line into one file; remove \"--jobs\")"
        if long_option(part, "--seeds"):
            seeds = part.split("=", 1)[1] if "=" in part else "".join(rest[i + 1:i + 2])
    if seeds.strip() != "1":
        return f"command-seeds:{seeds} (voice-reply takes one file; put \"--seeds\", \"1\" in the command)"
    return None


def gpu_engine_file(
    name: str, text: str, args: argparse.Namespace, ref_audio: str | None, ref_text: str | None,
    require_local: bool = False, builtin_voice: str | None = None, limit_peak: bool = False,
) -> tuple[bool, str]:
    """Ming 3.0 or BreezyVoice through the machine's own runner command.

    require_local: the text must stay on this machine, so a runner runs only when engines.json
    marks it "local": true (a Colab or remote GPU runner would send the text away).
    builtin_voice: narration only. A Ming built-in voice used when there is no reference voice;
    the clone route never passes it, so a clone never turns into somebody else's voice.
    limit_peak: the clone route only. The take is held under CLONE_PEAK_MAX_DB before it is published
    or played (limit_clone_peak). A file a runner reuses is never rewritten: the default BreezyVoice runner
    then writes its WAV master beside --out and a limited copy becomes --out; a custom "reuses_output" runner's
    file is measured and, above the ceiling, reported as not limited (reused_take_peak)."""
    entry = load_engines_config().get(name) or {}
    if not isinstance(entry, dict) or entry.get("enabled") is not True:
        return False, f"{name}-off:{engines_config_path().name}"
    if require_local and entry.get("local") is not True:
        return False, f"{name}-not-local:{engines_config_path().name}"
    command = entry.get("command")
    # media-asset-kit's BreezyVoice runner proves from its own log whether a file already there is this very line,
    # so it may leave it untouched; it writes WAV only. Every other runner has to write the file on every run.
    own_breezy = name == "breezyvoice" and (not command or runs_media_kit_tts(command))
    # engines.json "reuses_output": true is for a custom runner that itself checks a file it leaves in place
    may_reuse = own_breezy or entry.get("reuses_output") is True
    have_ref = bool(ref_audio and Path(ref_audio).expanduser().is_file() and ref_text)
    voice = None if have_ref else builtin_voice
    kit = Path(__file__).resolve().parents[2] / "media-asset-kit/scripts/media_kit.py"
    if not command and name == "breezyvoice":
        command = ["python3", str(kit), "tts", "--text", "{text}", "--ref-audio", "{ref_audio}",
                   "--ref-text", "{ref_text}", "--out", "{out}", "--seeds", "1"]
    if not command and name == "ming":
        # media-asset-kit's Apple Silicon runner (`media_kit.py install ming`); NVIDIA machines set command
        command = ["python3", str(kit), "ming", "--text", "{text}", "--out", "{out}"] + (
            ["--voice", "{voice}"] if voice else ["--ref-audio", "{ref_audio}", "--ref-text", "{ref_text}"])
    if not command or not isinstance(command, list):
        return False, f"{name}-command-missing:{engines_config_path().name}"
    problem = media_kit_tts_problem(command) if own_breezy else None
    if problem:
        return False, f"{name}-{problem}"
    needs_ref = any("{ref_audio}" in str(part) for part in command)
    takes_voice = bool(voice) and any("{voice}" in str(part) for part in command)
    if needs_ref and not have_ref and not takes_voice:
        return False, f"{name}-ref-missing:{args.voice_gender or 'unknown'}"
    if not takes_voice:
        voice = None
    shown = f" voice={voice}" if voice else ""
    if args.dry_run:
        return True, (f"dry-run mode={name}-file{shown} "
                      f"output={Path(args.out).expanduser() if args.out else '<temp>'}")
    keep_file = bool(args.out)
    final = None   # set when the runner renders a WAV master that is converted to --out afterwards
    limited = None  # a limited copy of that master: the master stays as the runner wrote it
    hold_peak = limit_peak and not getattr(args, "no_peak_limit", False)
    place = None   # set when the runner writes a temp file that is moved onto --out afterwards
    try:
        if keep_file:
            target = Path(args.out).expanduser()
            target.parent.mkdir(parents=True, exist_ok=True)
            if own_breezy and target.is_dir():
                return False, f"{name}-no-output:out-is-a-folder"
            if own_breezy and (target.suffix.lower() != ".wav" or hold_peak):
                # kept beside --out with the runner's log, under a name no other line uses. On the clone route
                # a .wav --out gets a master too: the runner proves a reused take by its checksum, so the file
                # it wrote cannot be the one that is limited.
                final, target = target, target.with_name(f"{target.name}.breezyvoice.wav")
            elif not may_reuse:
                # A runner that does not check its own output writes beside --out under a temp name, moved
                # onto --out when it succeeds (staged_output). A runner that reuses a checked take (the
                # default BreezyVoice runner, "reuses_output": true) keeps writing --out itself.
                target, place = staged_output(target, f".voice-reply-{name}-")
                target.unlink()
        else:
            target = engine_temp(f".voice-reply-{name}-", ".wav")
            target.unlink()
    except OSError as exc:  # a read-only or missing folder: this engine fails, the route moves on
        return False, f"{name}-failed:{type(exc).__name__}:{exc.strerror or exc}"
    values = {"{text}": text, "{out}": str(target), "{ref_audio}": str(ref_audio or ""),
              "{ref_text}": str(ref_text or ""), "{gender}": str(args.voice_gender or ""),
              "{voice}": str(voice or "")}
    argv = []
    for part in command:
        part = str(part)
        for key, value in values.items():
            part = part.replace(key, value)
        argv.append(part)
    try:
        timeout = int(os.environ.get("VOICE_REPLY_GPU_TIMEOUT", "1800"))
        engine_run(argv, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, timeout=timeout)
        if not target.is_file() or target.stat().st_size == 0:
            return False, f"{name}-no-output"  # an older --out is left as it was, never passed off as new
        if limit_peak and final and hold_peak:
            limited = engine_temp(f".voice-reply-{name}-limit-", ".wav", target.parent)
            shutil.copyfile(target, limited)
            print(limit_clone_peak(limited, args), file=sys.stderr)
        elif limit_peak:
            # a runner that proves a reused take by its checksum must find the file as it wrote it
            print(reused_take_peak(target, args) if keep_file and not place
                  else limit_clone_peak(target, args), file=sys.stderr)
        if final:
            ok, reason = convert_take(limited or target, final, "remote" if entry.get("local") is False else name)
            if not ok:
                return False, reason
        if place:
            publish(target, place, "remote" if entry.get("local") is False else name)
        if not keep_file:
            play_take(target, f"{name}-file")
        shown_out = Path(args.out).expanduser() if place else (final or target)
        return True, f"mode={name}-file{shown} output={shown_out if keep_file else '<temp>'}"
    except subprocess.TimeoutExpired:
        return False, f"{name}-timeout"
    except (OSError, subprocess.CalledProcessError) as exc:
        tail = " ".join((getattr(exc, "stderr", "") or str(exc)).split())[-200:]
        return False, f"{name}-failed:{tail}"
    finally:
        if not keep_file or place:
            target.unlink(missing_ok=True)  # the temp file; after publish() it is already gone
        if limited is not None:
            limited.unlink(missing_ok=True)
            ENGINE_TEMPS.discard(limited)


def elevenlabs_library_voice(args: argparse.Namespace) -> str:
    """Anna Su for female; the male voice the user picked by listening (engines.json) for male."""
    if args.voice_gender == "male":
        return os.environ.get(ELEVENLABS_MALE_VOICE_ENV, "").strip() or str(
            load_engines_config().get("elevenlabs_male_voice_id") or "").strip()
    return args.eleven_voice_id


def elevenlabs_step(text: str, args: argparse.Namespace) -> tuple[str, str]:
    """('ok' | 'next' | 'ask', message) for the ElevenLabs step of a route; 'ask' stops with exit 3."""
    gender = args.voice_gender
    if args.elevenlabs == "skip":
        return "next", "elevenlabs-skipped:user"
    if args.elevenlabs == "api-default":
        voice_id = str((load_engines_config().get("elevenlabs_default_voice_ids") or {}).get(gender) or "").strip()
        if not voice_id:
            return "ask", (f"stop=elevenlabs-default-not-picked gender={gender} -> let the user pick a Default "
                           "voice by listening, write it to engines.json elevenlabs_default_voice_ids, then rerun")
        args.eleven_voice_id = voice_id
        ok, msg = elevenlabs_file(text, args)
        return ("ok" if ok else "next"), msg
    voice_id = elevenlabs_library_voice(args)
    if not voice_id:
        return "ask", (f"stop=elevenlabs-voice-not-picked gender={gender} -> let the user pick the voice by "
                       "listening and write it to engines.json elevenlabs_male_voice_id, then rerun")
    if args.elevenlabs == "browser":
        out = Path(args.out).expanduser() if args.out else "<pick a path>"
        return "ask", (f"stop=elevenlabs-browser gender={gender} voice_id={voice_id} "
                       f"url=https://elevenlabs.io/app/voice-library?voiceId={voice_id} out={out} -> in the "
                       "user's signed-in browser: Use voice, paste the text into Text to Speech, generate, "
                       "and save the chosen take to out")
    return "ask", (f"stop=elevenlabs-ask gender={gender} -> ask the user, then rerun with "
                   "--elevenlabs browser (ElevenLabs website, library voice) or skip (next engine)")


def narration_engine(name: str, text: str, args: argparse.Namespace) -> tuple[bool, str]:
    if name in GPU_ENGINES:
        voice = ming_builtin_voice(args) if name == "ming" else None
        return gpu_engine_file(name, text, args, *narration_refs(args), builtin_voice=voice)
    return fish_file(text, args) if name == "fish" else breeze_file(text, args)


def named_clone_file(text: str, args: argparse.Namespace) -> tuple[bool, str]:
    """Only the Fish Audio / ElevenLabs clone of a consented profile; never falls back."""
    key = f"{args.clone_engine}_voice_id"
    voice_id = str((getattr(args, "profile_data", None) or {}).get(key, "")).strip()
    if not voice_id:
        return False, f"{args.clone_engine}-clone-missing:{key} in {args.breeze_profile}/breeze_voice.json"
    if args.clone_engine == "fish":
        return fish_file(text, args)
    args.eleven_voice_id = voice_id
    return elevenlabs_file(text, args)


def load_fish_api_key() -> str | None:
    value = os.environ.get("FISH_API_KEY", "").strip()
    if value:
        return value
    configured = os.environ.get("VOICE_REPLY_FISH_KEY_FILE", "").strip()
    secret_path = (
        Path(configured).expanduser()
        if configured
        else Path.home() / ".codex" / "secrets" / "fish_audio_api_key"
    )
    if secret_path.is_file():
        value = secret_path.read_text(encoding="utf-8").strip()
        # A key with a line break inside would be printed whole by the "Invalid header value" error.
        return value if value and not re.search(r"\s", value) else None
    return None


def drama3_config_path() -> Path:
    configured = os.environ.get("VOICE_REPLY_DRAMA3_CONFIG", "").strip()
    if configured:
        return Path(configured).expanduser()
    home = os.environ.get("VOICE_REPLY_HOME", "").strip()
    return (Path(home).expanduser() if home else Path.home() / ".codex/voice-reply") / "drama3_voices.json"


def load_drama3_config() -> dict:
    try:
        data = json.loads(drama3_config_path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def resolve_drama3_voice(args: argparse.Namespace) -> tuple[str, str] | None:
    """(voice_id, label); the label goes to stdout so the voice ID stays out of logs."""
    if args.drama3_voice_id:
        return args.drama3_voice_id.strip(), "custom"
    value = os.environ.get(DRAMA3_VOICE_ENV_BY_GENDER[args.voice_gender], "").strip()
    if value:
        return value, f"env-{args.voice_gender}"
    entry = load_drama3_config().get(args.voice_gender) or {}
    voice_id = str(entry.get("voice_id", "")).strip() if isinstance(entry, dict) else ""
    return (voice_id, str(entry.get("name") or args.voice_gender)) if voice_id else None


def load_drama3_local_key() -> str | None:
    """Optional: only for a server started with --api-key."""
    value = os.environ.get("VOICE_REPLY_DRAMA3_LOCAL_KEY", "").strip()
    path = Path.home() / ".codex" / "secrets" / "fish_local_api_key"
    if not value and path.is_file():
        value = path.read_text(encoding="utf-8").strip()
    return value or None


def is_loopback(url: str) -> bool:
    host = urllib.parse.urlparse(url).hostname or ""
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def strip_drama3_markup(text: str) -> str:
    return " ".join(DRAMA3_MARKUP.sub(" ", text).split())


def resolve_breeze_voice_id(args: argparse.Namespace) -> str | None:
    if args.breeze_voice_id:
        return args.breeze_voice_id.strip() or None
    if not args.voice_gender:
        return None
    value = os.environ.get(BREEZE_VOICE_ENV_BY_GENDER[args.voice_gender], "").strip()
    return value or DEFAULT_BREEZE_VOICE_ID_BY_GENDER[args.voice_gender]


def concise_error(prefix: str, exc: Exception, api_key: str | None = None) -> str:
    message = " ".join(str(exc).split())
    if api_key:
        message = message.replace(api_key, "[redacted]")
    if len(message) > 240:
        message = f"{message[:237]}..."
    return f"{prefix}:{type(exc).__name__}:{message or 'unknown-error'}"


def elevenlabs_error(prefix: str, exc: Exception, api_key: str | None = None) -> str:
    """ElevenLabs failure as prefix:<HTTP status>:<code>:<message>, e.g. 402:paid_plan_required.

    The SDK's ApiError prints its HTTP headers first, so concise_error() was cut off
    before the body that says why. The body is {"detail": {"code" or "status",
    "message"}}, or {"detail": [{"type", "msg"}]} for a 422."""
    status = getattr(exc, "status_code", None)
    if not isinstance(status, int) or not hasattr(exc, "body"):
        return concise_error(prefix, exc, api_key)
    body = exc.body
    detail = body.get("detail", body) if isinstance(body, dict) else body
    if isinstance(detail, list) and detail and isinstance(detail[0], dict):
        detail = {"code": detail[0].get("type"), "message": detail[0].get("msg")}
    if isinstance(detail, dict):
        code = detail.get("code") or detail.get("status") or detail.get("type") or ""
        message = detail.get("message") or ""
    else:
        code, message = "", detail or ""
    parts = [str(status)]
    for part, limit in ((code, 60), (message, 160)):
        text = " ".join(str(part).split())
        if api_key:
            text = text.replace(api_key, "[redacted]")
        if len(text) > limit:
            text = f"{text[:limit - 3]}..."
        if text:
            parts.append(text)
    return f"{prefix}:{':'.join(parts)}"


def closed_before_audio(exc: BaseException) -> bool:
    """Microsoft closed the connection before the first sound. By name: old edge-tts has no such class."""
    return any(cls.__name__ == "ConnectionClosedBeforeAudio" for cls in type(exc).__mro__)


def edge_error(prefix: str, exc: Exception) -> str:
    """Edge failure reason plus the edge-tts version; Microsoft answers old clients with 403."""
    try:
        version = importlib.metadata.version("edge-tts")
    except importlib.metadata.PackageNotFoundError:
        version = "unknown"
    message = f"{concise_error(prefix, exc)} edge-tts={version}"
    if "403" in str(exc):
        # named from the skill folder: the full path would put the user's folder (a cloud-drive account name)
        # into logs and reports (2026-12-19 review)
        message += " hint=edge-tts-may-be-outdated;upgrade-with:bash voice-reply/scripts/install_voice_reply.sh"
    if closed_before_audio(exc):
        # already retried (edge_takes); edge-tts's explanation (busy voice or rate limit) is often cut off above.
        message += " hint=edge-closed-before-audio-after-retries:rate-limited-or-busy-voice"
    return message


def macos_voice_label(voice_id: str) -> str:
    """Chenghan from com.apple.ttsbundle.gryphon-neural_Chenghan_zh-TW_premium, etc."""
    if "gryphon-neural_" in voice_id:
        return voice_id.split("gryphon-neural_", 1)[1].split("_", 1)[0]
    return voice_id.rsplit(".", 1)[-1]


# Time limits for the on-device neural voice (2026-12-19). macos_voice.js used to wait for an end marker
# (an empty buffer) that macOS 27 no longer sends, so every take sat until its 10-minute deadline (AppleScript
# error -2700) and voice-reply allowed 11 minutes, although the audio was complete within 2 seconds. The
# script now ends on the synthesizer's own "finished" signal, and both limits follow the text:
# - the script's limit: the time say would take to speak the text (say_seconds, the same estimate as say's own
#   playback limit) x PLAY_SLACK, plus MACOS_NEURAL_MARGIN_SECONDS for loading the voice on a cold start. The
#   neural voice writes far faster than it speaks (measured: 17 s of audio in 1.8 s), so this is generous;
# - osascript itself gets MACOS_NEURAL_GRACE_SECONDS more, in case it hangs outside the script; then it is
#   stopped and the reason is macos-neural-failed:timeout. Either way the route goes on as for any failure
#   (female: say; male: stop=no-male-on-device-voice).
# - `check` (dry run) only looks the voice up: MACOS_CHECK_SECONDS.
MACOS_NEURAL_MARGIN_SECONDS = 30.0
MACOS_NEURAL_GRACE_SECONDS = 10.0
MACOS_CHECK_SECONDS = 30.0
OSASCRIPT_ERROR = re.compile(r"execution error: (?:Error: )*(.*?)(?: \(-?\d+\))?$")


def macos_neural_limit(text: str) -> int:
    """Whole seconds macos_voice.js may take for text before it reports a timeout (see MACOS_NEURAL_MARGIN_SECONDS)."""
    return math.ceil(say_seconds(text) * PLAY_SLACK + MACOS_NEURAL_MARGIN_SECONDS)


def macos_neural_file(text: str, args: argparse.Namespace) -> tuple[bool, str]:
    """Speak with the route's Apple neural voice on this Mac, through osascript."""
    env_name = MACOS_VOICE_ENV_BY_GENDER[args.voice_gender]
    voice_id = os.environ.get(env_name, "").strip() or MACOS_VOICE_BY_GENDER[args.voice_gender]
    label = macos_voice_label(voice_id)
    osascript = shutil.which("osascript")
    script = Path(__file__).resolve().with_name("macos_voice.js")
    if not osascript or not script.is_file():
        return False, f"macos-neural-unavailable:{'osascript' if not osascript else script.name}"

    def failure(result: subprocess.CompletedProcess) -> str:
        # osascript prefixes the script's full path (a long, personal folder name) and wraps the error in
        # "execution error: Error: ... (-2700)"; keep the script's own message
        raw = (result.stderr or result.stdout or "").replace(str(script), script.name)
        detail = " ".join(raw.split())
        found = OSASCRIPT_ERROR.search(detail)
        if found and found.group(1):
            detail = found.group(1)
        if "voice-not-installed" in detail:
            return (
                f"macos-neural-voice-missing:{label} hint=install the Chinese (Taiwan) "
                f"{'聲音1' if args.voice_gender == 'male' else '聲音2'} voice in System Settings "
                f"> Accessibility > Spoken Content, or set {env_name}"
            )
        return f"macos-neural-failed:{detail[-200:] or 'unknown-error'}"

    if args.dry_run:
        try:
            check = engine_run(
                [osascript, "-l", "JavaScript", str(script), "check", voice_id],
                capture_output=True, text=True, check=False, timeout=MACOS_CHECK_SECONDS,
            )
        except subprocess.TimeoutExpired:
            return False, f"macos-neural-failed:timeout:the voice check did not answer within {math.ceil(MACOS_CHECK_SECONDS)}s"
        if check.returncode:
            return False, failure(check)
        return True, f"dry-run mode=macos-neural voice={label}"

    limit = macos_neural_limit(text)
    with tempfile.TemporaryDirectory(prefix="voice-reply-macos-") as tmp:
        engine_temp_folder(Path(tmp))  # a cancel removes it even while osascript's thread still waits
        text_path = Path(tmp) / "text.txt"
        text_path.write_text(text, encoding="utf-8")
        caf = Path(tmp) / "speech.caf"
        try:
            result = engine_run(
                [osascript, "-l", "JavaScript", str(script), "speak", voice_id, str(text_path), str(caf),
                 str(limit)],
                capture_output=True, text=True, check=False, timeout=limit + MACOS_NEURAL_GRACE_SECONDS,
            )
        except subprocess.TimeoutExpired:
            return False, (f"macos-neural-failed:timeout:osascript did not finish within "
                           f"{math.ceil(limit + MACOS_NEURAL_GRACE_SECONDS)}s")
        if result.returncode or not caf.is_file():
            return False, failure(result)
        if not args.out:
            play_take(caf, "macos-neural")
            return True, f"mode=macos-neural voice={label}"

        target = Path(args.out).expanduser()
        if target.suffix.lower() == ".caf" or not shutil.which("ffmpeg"):
            target = target.with_suffix(".caf")
        try:
            if target.suffix.lower() == ".caf":
                # copied into --out's real folder first, so the move onto --out is a rename (never half a file)
                staged, place = staged_output(target, ".voice-reply-macos-")
                try:
                    shutil.copyfile(caf, staged)
                    publish(staged, place)
                finally:
                    staged.unlink(missing_ok=True)
            else:
                ok, reason = deliver_audio(caf, target, ".caf", "macos-neural")  # ffmpeg beside, then publish
                if not ok:
                    return False, reason
        except subprocess.CalledProcessError:
            return False, "macos-neural-conversion-failed"
        except OSError as exc:  # a read-only folder or --out: this engine fails, the route moves on
            return False, f"macos-neural-failed:{type(exc).__name__}:{exc.strerror or exc}"
        return True, f"mode=macos-neural voice={label} output={target}"


def macos_local(text: str, args: argparse.Namespace) -> tuple[bool, str]:
    """The on-device route: the neural voice of the gender, else say; never another gender."""
    if args.say_voice or not args.voice_gender:
        return say_fallback(text, args)
    ok, msg = macos_neural_file(text, args)
    if ok or args.no_fallback or ENGINE_STOP.is_set():  # cancelled: no fallback line, no say
        return ok, msg
    if args.voice_gender == "male":
        # The only installed male say voices are Eloquence ones, which are not used.
        return False, f"{msg} stop=no-male-on-device-voice (pass --say-voice to force a say voice)"
    print(f"fallback=say reason={msg}", file=sys.stderr)
    return say_fallback(text, args)


class TextError(ValueError):
    """The text to speak could not be read: a missing --file, bytes that are not UTF-8, or no text."""


UTF8_BOM = b"\xef\xbb\xbf"
# How long an open stdin may stay silent before voice-reply gives up (no text argument, no --file).
STDIN_WAIT_SECONDS = 30


def decode_text(data: bytes, source: str, final: bool = True) -> str:
    """UTF-8 whatever the locale says; a leading BOM (left by some Windows editors) is dropped.

    final=False: data was cut off by a pause, which can fall inside a character (a sender that
    writes fixed-size blocks); that incomplete last character is left out instead of failing."""
    try:
        if not final:
            return codecs.getincrementaldecoder("utf-8-sig")().decode(data, final=False).strip()
        return data.decode("utf-8-sig").strip()
    except UnicodeDecodeError as exc:
        # utf-8-sig counts from after the BOM; report the position in the bytes as given
        where = exc.start + (len(UTF8_BOM) if data.startswith(UTF8_BOM) else 0)
        raise TextError(f"text-not-utf8:{source} (byte {where}) -> save the text as UTF-8 and rerun") from None


def read_stdin() -> str:
    """Text piped on stdin, as UTF-8 bytes. Read piece by piece: when the pipe stays open but sends
    nothing for STDIN_WAIT_SECONDS, what arrived so far is the text, with a note on stderr that says
    so (none: text-missing, exit 2)."""
    buffer = getattr(sys.stdin, "buffer", None)
    if buffer is None:  # a text-only stream (tests, embedding): already decoded
        return sys.stdin.read().lstrip("\ufeff").strip()
    try:
        fileno = buffer.fileno()
    except (AttributeError, OSError, ValueError):
        fileno = None
    if fileno is None:
        # Bytes, not sys.stdin.read(): a non-UTF-8 locale would garble Chinese text before any engine.
        return decode_text(buffer.read(), "stdin")
    data = b""
    quiet = False
    while True:
        try:
            ready, _, _ = select.select([fileno], [], [], STDIN_WAIT_SECONDS)
        except (OSError, ValueError):
            return decode_text(data + buffer.read(), "stdin")  # cannot wait on it: read it as before
        if not ready:
            quiet = True
            break  # the sender went quiet without closing the pipe
        piece = os.read(fileno, 65536)
        if not piece:
            break  # end of input
        data += piece
    if not data:
        why = f"stdin sent nothing for {STDIN_WAIT_SECONDS} s" if quiet else "stdin was empty"
        raise TextError(f"text-missing:{why} -> give the text as an argument, with --file, "
                        "or pipe it in and close the pipe")
    if not quiet:
        return decode_text(data, "stdin")
    text = decode_text(data, "stdin", final=False)
    # The sender may still be writing (a pause, not the end): say that only part may have arrived.
    print(f"note=stdin-quiet chars={len(text)} -> stdin sent nothing for {STDIN_WAIT_SECONDS} s but was not "
          f"closed, so the {len(text)} characters that arrived are read now; anything sent later is not. "
          "Close the pipe after the text (or use --file) to have all of it read.", file=sys.stderr)
    return text


def read_text(args: argparse.Namespace) -> str:
    if args.file:
        try:
            data = Path(args.file).read_bytes()
        except OSError as exc:
            raise TextError(f"text-file-unreadable:{args.file}:{exc.strerror or exc}") from None
        return decode_text(data, "--file")
    if args.text:
        try:
            args.text.encode("utf-8")
        except UnicodeEncodeError as exc:
            # Python keeps argument bytes that are not UTF-8 as lone surrogates (surrogateescape).
            raise TextError(f"text-not-utf8:argument (character {exc.start}) -> pass UTF-8 text") from None
        return args.text.lstrip("\ufeff").strip()
    if sys.stdin is not None and not sys.stdin.isatty():  # None: stdin was closed (<&-)
        return read_stdin()
    return ""


def taigi_signals(text: str) -> list[str]:
    """Why the text looks like Taiwanese; empty when it reads as Mandarin.

    Romanization (Tai-lo / POJ marks) is enough on its own. Taiwanese characters need two different
    words, or one word that makes up a third of a short text (逐家好), so a Mandarin sentence that
    quotes a single Taiwanese word still reads.
    """
    signals = []
    if TAIGI_ROMAN_MARKS.search(text) or any(p.search(text) for p in TAIGI_ROMAN_PATTERNS):
        signals.append("romanization")
    words = [w for w in TAIGI_WORDS if w in text]
    cjk = len(CJK_CHAR.findall(text))
    covered = sum(len(w) * text.count(w) for w in words)
    if len(words) >= 2 or (words and cjk and covered * 3 >= cjk):
        signals.append("hanzi:" + ",".join(words))
    return signals


def taigi_stop(text: str, args: argparse.Namespace) -> str | None:
    """The stop line for Taiwanese text, or None when the route may speak it."""
    if args.lang == "zh":
        return None
    signals = ["lang=nan"] if args.lang == "nan" else taigi_signals(text)
    if not signals:
        return None
    return (
        f"stop=taigi-ask signals={';'.join(signals)} engines=mandarin-only -> every voice-reply engine reads "
        "Mandarin, so Taiwanese would come out in Mandarin readings. Do not synthesize. Ask the user whether "
        "to use the Taiwanese tool taigi-teaching-agent (LazyPack Item 35: words from the Ministry of "
        "Education dictionary recordings; whole sentences from the iThuan demo service, which receives the "
        "Tai-lo text in the cloud; teaching audio needs a Taiwanese-language teacher's review). If the user "
        "says the text is Mandarin, rerun with --lang zh (batches: VOICE_REPLY_LANG=zh for that script only)."
    )


REPORTED_OUTPUT = re.compile(r"\boutput=(.+?)(?: ref=.*)?$", re.MULTILINE)


def saved_output(report: str) -> Path | None:
    """The file the engine said it wrote (its output=), so an older file of the same name, for example
    reply.mp3 beside a new reply.caf from the on-device route, is never played instead."""
    found = [m for m in REPORTED_OUTPUT.findall(report) if m and m != "<temp>"]
    if not found:
        return None
    path = Path(found[-1]).expanduser()
    return path if path.is_file() else None


class Recorder:
    """stdout that also keeps what was written, to read the engine's output= line afterwards.

    hold=True: nothing reaches the real stdout until release(). speak() holds the route's mode= line
    while its take still has to play, so a take that did not play prints no success line."""

    def __init__(self, inner, hold: bool = False) -> None:
        self.inner = inner
        self.hold = hold
        self.text = io.StringIO()

    def write(self, data: str) -> int:
        self.text.write(data)
        if self.hold:
            return len(data)
        # stdout closed (>&-): sys.stdout is None and print() writes nothing; do the same instead of
        # failing after the engine already succeeded (a caller would then synthesize again).
        return self.inner.write(data) if self.inner is not None else len(data)

    def flush(self) -> None:
        if self.inner is not None and not self.hold:
            self.inner.flush()

    def release(self) -> None:
        """Pass on what was held."""
        if self.hold and self.inner is not None and self.text.getvalue():
            self.inner.write(self.text.getvalue())
            self.inner.flush()
        self.hold = False

    def __getattr__(self, name: str):
        return getattr(self.inner, name)


async def play_saved(args: argparse.Namespace, report: str) -> None:
    """--out --play: play the file that was just saved; the take is never synthesized twice."""
    player = find_file_player()
    if args.dry_run:
        print(f"dry-run play=after-save player={Path(player).name if player else 'none'}")
        return
    path = saved_output(report)
    if not path:
        print("play=skipped reason=output-not-reported (no output= file from this run)", file=sys.stderr)
        return
    if not player:
        print("play=skipped reason=no-player (afplay, ffplay or mpv)", file=sys.stderr)
        return
    try:
        problem = await play_file(path)
    except (asyncio.CancelledError, KeyboardInterrupt):
        note_cancel(f"stop=cancelled engine=play-after-save reason=user-cancel file={path} -> stopped by the "
                    "user (Ctrl+C) while the saved file played; the file stays saved.")
        raise
    if problem:
        # The file is saved (what --out asked for); it just was not heard.
        print(f"play=skipped reason={problem} file={path}", file=sys.stderr)
        return
    print(f"play=after-save file={path}")


def find_stream_player() -> list[str] | None:
    mpv = shutil.which("mpv")
    if mpv:
        return [mpv, "--no-video", "--really-quiet", "--keep-open=no", "-"]
    ffplay = shutil.which("ffplay")
    if ffplay:
        # -loglevel error, not quiet: ffplay exits 0 even when it cannot play, and its error log
        # is the only sign (see player_problem).
        return [ffplay, "-nodisp", "-autoexit", "-loglevel", "error", "-i", "pipe:0"]
    return None


def find_file_player() -> str | None:
    for name in ("afplay", "ffplay", "mpv"):
        path = shutil.which(name)
        if path:
            return path
    return None


# ffplay exits 0 when the audio device will not open (measured 2026-12-14 with an SDL output that
# cannot be written: "No more combinations to try, audio open failed", then "Failed to open file
# '...' or configure filtergraph") and when the input is missing or not audio. It exits 1 only when
# SDL itself cannot start. These error-log lines are what tells the cases apart.
FFPLAY_FAILURES = (
    ("audio open failed", "audio-open-failed"),
    ("configure filtergraph", "open-failed"),
    ("Failed to open file", "open-failed"),
    ("Invalid data found when processing input", "invalid-data"),
    ("No such file or directory", "no-such-file"),
)


def player_problem(name: str, code: int, log: str = "") -> str | None:
    """Why a player did not play, from its exit code and (ffplay) its error log; None if it played."""
    if code > 0:
        return f"{name}-exit-{code}"
    if code < 0:
        return f"{name}-signal-{-code}"
    if name == "ffplay":
        for mark, slug in FFPLAY_FAILURES:
            if mark in log:
                return f"ffplay-{slug}"
    return None


# Every player (file or stream) runs as an asyncio subprocess, so waiting on it never blocks the event
# loop: Ctrl+C (asyncio.run turns it into a cancel) and a caller's timeout get in while a take plays.
#
# Time limit: a player may take the length of its audio x PLAY_SLACK + PLAY_MARGIN_SECONDS (start-up,
# a slow audio device); past that it is stuck, is stopped, and the reason is <player>-timeout.
# - Whole file: the length afinfo (macOS) or ffprobe reports; when neither reads it, the size at
#   UNKNOWN_BYTES_PER_SECOND, which is below every format written here, so an unknown file gets more
#   time, never less.
# - Stream: bytes sent / the bytes per second of Edge's format (edge_bytes_per_second), counted from
#   the latest chunk sent, since at that moment the player has at most everything sent still to play.
PLAY_SLACK = 1.5
PLAY_MARGIN_SECONDS = 10.0
UNKNOWN_BYTES_PER_SECOND = 4000  # 32 kbit/s, under Edge's 48 kbit/s mp3 and the larger takes of the others
PROBE_SECONDS = 10.0  # afinfo / ffprobe read a header; more than this and the size estimate is used
# How long a player gets to exit after terminate(), and again after kill(): stopping never waits longer.
PLAYER_STOP_SECONDS = 5
# Edge-TTS asks Microsoft for this format (edge_tts communicate.py, "outputFormat" in speech.config):
# constant bitrate, so the bytes sent to the stream player tell how many seconds were sent.
EDGE_STREAM_FORMAT = "audio-24khz-48kbitrate-mono-mp3"
# A stream player that exits 0 in less than half the length it was sent, on at least 3 s of audio,
# did not play it all: a short reply can sit whole in the pipe buffer, so no write ever fails.
EARLY_EXIT_RATIO = 0.5
EARLY_EXIT_MIN_SECONDS = 3.0
PIPE_CAPACITY: dict = {}


def stdin_is_socketpair() -> bool:
    """Whether this Python's asyncio gives a subprocess's stdin a socketpair: 3.9, 3.10 before 3.10.22
    and 3.11 before 3.11.15 (later releases use a pipe, as 3.12 does; read from asyncio's own source)."""
    version = tuple(sys.version_info[:3])
    return version < (3, 10, 22) or (3, 11, 0) <= version < (3, 11, 15)


def pipe_capacity() -> int:
    """How much a pipe takes before its writer has to wait for the reader, measured once on a fresh pipe
    (64 KiB on macOS and by default on Linux); 1 MiB, the most a Linux pipe takes by default, when it
    cannot be measured. A stream player that never exits has read some of the reply only if the kernel
    took more than this (see edge_stream)."""
    if "bytes" not in PIPE_CAPACITY:
        def fill(write) -> int:
            taken, chunk = 0, bytes(4096)
            while taken < (1 << 24):
                try:
                    taken += write(chunk)
                except BlockingIOError:
                    break
            return taken

        size = 1 << 20
        try:
            read_end, write_end = os.pipe()
            try:
                os.set_blocking(write_end, False)
                size = fill(lambda data: os.write(write_end, data))
            finally:
                os.close(read_end)
                os.close(write_end)
        except OSError:
            size = 1 << 20
        if stdin_is_socketpair():
            # Older asyncio hands a subprocess's stdin a socketpair, not a pipe (8 KiB on macOS, about
            # 200 KiB on Linux). Take the larger of the two: a bigger figure only makes the
            # "may have heard it" call rarer, so the reply is replayed rather than skipped.
            try:
                ours, theirs = socket.socketpair()
                try:
                    ours.setblocking(False)
                    size = max(size, fill(ours.send))
                finally:
                    ours.close()
                    theirs.close()
            except OSError:
                size = max(size, 1 << 20)
        PIPE_CAPACITY["bytes"] = size
    return PIPE_CAPACITY["bytes"]
USER_CANCEL_EXIT = 130  # 128 + SIGINT, what a shell reports for Ctrl+C
LIVE_PLAYERS: set = set()  # players not yet reaped; main() kills any left after the event loop ends


def playback_limit(seconds: float) -> float:
    """Seconds a player may take for audio of this length before it counts as stuck."""
    return seconds * PLAY_SLACK + PLAY_MARGIN_SECONDS


def edge_bytes_per_second(module) -> float:
    """Bytes per second of the mp3 edge-tts streams. edge-tts names its bitrate in
    constants.MP3_BITRATE_BPS (it uses it for word timing); without it, the bitrate is read from
    EDGE_STREAM_FORMAT. A test checks both against the installed edge-tts."""
    bps = getattr(getattr(module, "constants", None), "MP3_BITRATE_BPS", None)
    if isinstance(bps, bool) or not isinstance(bps, int) or bps <= 0:
        bps = int(re.search(r"(\d+)kbitrate", EDGE_STREAM_FORMAT).group(1)) * 1000
    return bps / 8


AUDIO_PROBES = (
    ("afinfo", (), re.compile(r"estimated duration:\s*([0-9]+(?:\.[0-9]+)?)")),
    ("ffprobe", ("-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1"),
     re.compile(r"^\s*([0-9]+(?:\.[0-9]+)?)\s*$", re.MULTILINE)),
)


async def audio_seconds(path: Path) -> float:
    """How long a take lasts, for its time limit (see PLAY_SLACK)."""
    for tool, options, pattern in AUDIO_PROBES:
        exe = shutil.which(tool)
        if not exe:
            continue
        try:
            proc = await asyncio.create_subprocess_exec(
                exe, *options, str(path), stdin=asyncio.subprocess.DEVNULL,
                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL)
        except OSError:
            continue
        try:
            out, _ = await asyncio.wait_for(proc.communicate(), PROBE_SECONDS)
        except asyncio.TimeoutError:
            await stop_player(proc)
            continue
        except BaseException:
            await stop_player(proc)
            raise
        found = pattern.search(out.decode("utf-8", "replace"))
        if proc.returncode == 0 and found and float(found.group(1)) > 0:
            return float(found.group(1))
    try:
        return path.stat().st_size / UNKNOWN_BYTES_PER_SECOND
    except OSError:
        return 0.0


def kill_now(proc) -> None:
    if proc.returncode is None:
        try:
            proc.kill()
        except (ProcessLookupError, OSError):
            pass


async def stop_player(proc) -> None:
    """terminate, wait up to PLAYER_STOP_SECONDS, kill, wait up to PLAYER_STOP_SECONDS; never longer.

    Closing its stdin never blocks (the transport drops what the player did not read). A second
    Ctrl+C or cancel while this waits kills the player at once, then is passed on."""
    if getattr(proc, "stdin", None) is not None:
        proc.stdin.close()
    for send in (proc.terminate, proc.kill):
        if proc.returncode is not None:
            break
        try:
            send()
        except (ProcessLookupError, OSError):
            break
        try:
            await asyncio.wait_for(proc.wait(), PLAYER_STOP_SECONDS)
        except asyncio.TimeoutError:
            continue
        except BaseException:
            kill_now(proc)
            try:  # a moment to reap it, so no exit is reported to a loop that is already closing
                await asyncio.wait_for(proc.wait(), 1.0)
                await stdin_broke(proc)
            except BaseException:  # noqa: BLE001 - the first interruption is the one passed on
                pass
            raise
    if proc.returncode is not None:
        LIVE_PLAYERS.discard(proc)
        await stdin_broke(proc)


def kill_left_players() -> None:
    """Last resort after the event loop is gone (for example a third Ctrl+C): no player keeps playing."""
    for proc in list(LIVE_PLAYERS):
        if proc.returncode is None:
            try:
                os.kill(proc.pid, signal.SIGKILL)
            except OSError:
                pass
    LIVE_PLAYERS.clear()


async def player_exit_was_ctrl_c(code: int | None) -> None:
    """Raise KeyboardInterrupt when the player was stopped by the user's Ctrl+C, not by a fault.

    Ctrl+C reaches the whole foreground process group, so the player can die of it (afplay: signal 2)
    before asyncio.run turns the same Ctrl+C into a cancel; the checkpoint lets that cancel land."""
    await asyncio.sleep(0)
    if code == -signal.SIGINT:
        raise KeyboardInterrupt


def read_log(log) -> str:
    log.flush()
    log.seek(0)
    return log.read().decode("utf-8", "replace")


async def run_player(argv: list[str], name: str, limit: float) -> str | None:
    """Run a player with no stdin for at most limit seconds. None when it played, else why not.

    The player gets no stdin: an inherited open pipe would keep a player that reads stdin waiting
    forever. A cancel (Ctrl+C, a caller's timeout) stops it and is passed on."""
    with tempfile.TemporaryFile() as log:  # a file, not a pipe, so a chatty player cannot block
        try:
            proc = await asyncio.create_subprocess_exec(
                *argv, stdin=asyncio.subprocess.DEVNULL, stderr=log if name == "ffplay" else None)
        except OSError as exc:
            return f"{name}-failed:{exc.strerror or exc}"
        LIVE_PLAYERS.add(proc)
        try:
            await asyncio.wait_for(proc.wait(), limit)
        except asyncio.TimeoutError:
            await stop_player(proc)
            return f"{name}-timeout"
        except BaseException:  # cancelled (Ctrl+C, a caller's timeout): no player left behind
            await stop_player(proc)
            raise
        LIVE_PLAYERS.discard(proc)
        await player_exit_was_ctrl_c(proc.returncode)
        return player_problem(name, proc.returncode, read_log(log) if name == "ffplay" else "")


async def play_file(path: Path) -> str | None:
    """Play a finished take. None when it played, else why not (no-player, afplay-exit-1, afplay-timeout, ...).

    afplay exits non-zero when it cannot play; ffplay usually exits 0 then, so its error log is
    read too (FFPLAY_FAILURES). mpv is judged by its exit code only. It may take
    playback_limit(length of the file).
    """
    player = find_file_player()
    if not player:
        return "no-player"
    name = Path(player).name
    if name == "ffplay":
        argv = [player, "-nodisp", "-autoexit", "-loglevel", "error", str(path)]
    elif name == "mpv":
        argv = [player, "--no-video", "--really-quiet", "--keep-open=no", str(path)]
    else:
        argv = [player, str(path)]
    return await run_player(argv, name, playback_limit(await audio_seconds(path)))


# say speaks by itself, so its time limit comes from the text, each part at about half the pace say reads it
# (or slower), then the same x PLAY_SLACK + PLAY_MARGIN_SECONDS as a file:
# - CJK characters: 2 a second;
# - digits: 1 a second (a number is read out as several words);
# - emoji and other pictographs (Unicode category So): 2 seconds each (say reads their names);
# - other non-ASCII symbols (math, currency, arrows: Sm, Sc, Sk): 2 a second;
# - web addresses, e-mail addresses and runs of 16 or more non-space ASCII characters (identifiers,
#   hashes), and ASCII punctuation and symbols elsewhere: 3 a second (say spells them or reads each
#   mark as a word);
# - any other visible character: 6 a second.
# Measured 2026-12-14 with say -o (no sound): Meijia read 39 CJK characters, 7 digits and 4 marks in 10.6 s
# (estimate 27.2 s), 20 emoji in 33.5 s (estimate 40 s), a web address and 20 emoji in 37.4 s (48.2 s), 20
# currency signs in 5.4 s (8.7 s), "#" x 20 and "%" x 20 in 11.5 s (13.3 s); Samantha read 93 letters and
# marks with 15 digits in 11.8 s (30.5 s) and a line with a 40-character commit hash in 11.8 s (33.0 s).
SAY_CJK_PER_SECOND = 2.0
SAY_DIGITS_PER_SECOND = 1.0
SAY_PICTOGRAPH_SECONDS = 2.0
SAY_SYMBOLS_PER_SECOND = 2.0
SAY_SPELLED_PER_SECOND = 3.0
SAY_OTHER_PER_SECOND = 6.0
SAY_SPELLED = re.compile(r"(?:https?://|www\.)[!-~]+|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+|[!-~]{16,}")  # ASCII only


def say_seconds(text: str) -> float:
    """An estimate of how long say takes to speak text, on the long side (see SAY_CJK_PER_SECOND)."""
    seconds = 0.0
    for spelled in SAY_SPELLED.findall(text):
        digits = sum(ch.isdigit() for ch in spelled)
        seconds += digits / SAY_DIGITS_PER_SECOND + (len(spelled) - digits) / SAY_SPELLED_PER_SECOND
    for ch in SAY_SPELLED.sub(" ", text):
        if ch.isspace():
            continue
        kind = unicodedata.category(ch)
        if CJK_CHAR.match(ch):
            seconds += 1 / SAY_CJK_PER_SECOND
        elif ch.isdigit():
            seconds += 1 / SAY_DIGITS_PER_SECOND
        elif kind == "So":
            seconds += SAY_PICTOGRAPH_SECONDS
        elif kind in ("Sm", "Sc", "Sk") and not ch.isascii():
            seconds += 1 / SAY_SYMBOLS_PER_SECOND
        elif ch.isascii() and not ch.isalnum():
            seconds += 1 / SAY_SPELLED_PER_SECOND
        else:
            seconds += 1 / SAY_OTHER_PER_SECOND
    return seconds


# --- Engines in a thread (2026-12-14 evening) ------------------------------------------------------
# The engines are synchronous (SDK calls, urllib, subprocess.run). route() runs each in a daemon thread
# (off_loop), so the event loop stays free while they synthesize: Ctrl+C cancels at once. The cancel then
# stops the processes the engines started (stop_engine_children), removes the temp files they made
# (drop_engine_temps), and engine_run / engine_temp refuse anything new. A network call cannot be
# interrupted, but its thread is a daemon and never keeps the program alive.
#
# Only voice-reply's own processes are stopped: the first engine_run notes the children this process
# already had (FOREIGN_CHILDREN; for example a shell's background job, which becomes python's child when
# the shell execs it), and nothing at or below them is touched. Before any engine_run nothing is swept.
ENGINE_STOP = threading.Event()
ENGINE_STOP_SECONDS = 1.0  # after terminate(), before kill(), for the processes an engine started
ENGINE_JOIN_SECONDS = 0.5  # then a moment for the engine's thread to return and clean up after itself
ENGINE_TEMPS: set = set()  # temp files and folders engines made; a cancel removes what is still there
FOREIGN_CHILDREN: set = set()
ENGINE_SPAWNS = {"started": False}
ENGINE_LOCK = threading.Lock()
# Each speak() is a generation; off_loop tells its thread which one it runs for (ENGINE_LOCAL). A thread
# of an earlier generation (cancelled, still blocked when a host called speak() again) is refused every
# process, temp file, queued take and publish, even after reset_engines() cleared ENGINE_STOP.
GENERATION = [0]
ENGINE_LOCAL = threading.local()


class EngineStopped(OSError):
    """The run was cancelled while an engine still ran in its thread: nothing new is started or made.
    An OSError, so every engine reports it as its own failure and returns."""


def engine_allowed() -> None:
    """Raise EngineStopped when this run was cancelled, or this engine thread belongs to an earlier speak()."""
    if ENGINE_STOP.is_set() or getattr(ENGINE_LOCAL, "generation", GENERATION[0]) != GENERATION[0]:
        raise EngineStopped("voice-reply was cancelled")


def engine_run(*popenargs, **kwargs):
    """subprocess.run for engine steps; refuses once the run was cancelled (see engine_allowed)."""
    with ENGINE_LOCK:
        engine_allowed()
        if not ENGINE_SPAWNS["started"]:
            FOREIGN_CHILDREN.update(descendants(os.getpid()))
            ENGINE_SPAWNS["started"] = True
    return subprocess.run(*popenargs, **kwargs)


def engine_temp(prefix: str, suffix: str = "", folder=None) -> Path:
    """A temp file for an engine step, noted in ENGINE_TEMPS; refused once the run was cancelled.
    folder (made when missing, like --out's folder always was) defaults to the system temp folder."""
    engine_allowed()
    if folder is not None:
        Path(folder).mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=prefix, suffix=suffix, dir=folder)
    os.close(fd)
    ENGINE_TEMPS.add(Path(name))
    return Path(name)


def engine_temp_folder(folder: Path) -> None:
    """Note a temp folder an engine step made (see engine_temp)."""
    engine_allowed()
    ENGINE_TEMPS.add(folder)


def drop_engine_temps() -> None:
    """Remove what engines noted and did not clean up: after a cancel their threads may never return."""
    for path in list(ENGINE_TEMPS):
        if path.is_dir() and not path.is_symlink():
            shutil.rmtree(path, ignore_errors=True)
        else:
            path.unlink(missing_ok=True)  # voice-reply's own temp file (a finished take was moved away)
    ENGINE_TEMPS.clear()


def descendants(root: int, skip=frozenset()) -> list[int]:
    """Every process below root (from ps), children before grandchildren, leaving out skip and everything
    below it; empty when ps cannot run."""
    ps = "/bin/ps" if Path("/bin/ps").exists() else "ps"
    try:
        listing = subprocess.Popen([ps, "-A", "-o", "pid=,ppid="], stdin=subprocess.DEVNULL,
                                   stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        out, _ = listing.communicate(timeout=2)
    except (OSError, subprocess.SubprocessError):
        return []
    kids: dict = {}
    for line in out.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
            kids.setdefault(int(parts[1]), []).append(int(parts[0]))
    found, queue = [], [root]
    while queue:
        for pid in kids.get(queue.pop(0), []):
            if pid != listing.pid and pid not in skip and pid not in found:
                found.append(pid)
                queue.append(pid)
    return found


def engine_processes() -> list[int]:
    """The processes engines started, and theirs: none before the first engine_run.

    Sets ENGINE_STOP, so no engine_run that checks after this starts anything. One that passed its check
    just before may still be starting its process (subprocess.run cannot be split around the lock), so
    off_loop sweeps once more after the engine's thread had its moment, and main() once more at the end."""
    with ENGINE_LOCK:
        ENGINE_STOP.set()
        if not ENGINE_SPAWNS["started"]:
            return []
        return descendants(os.getpid(), frozenset(FOREIGN_CHILDREN))


def signal_all(pids: list[int], sig: int) -> list[int]:
    """Send sig to each pid; returns those still there (a zombie counts until its parent reaps it)."""
    left = []
    for pid in pids:
        try:
            os.kill(pid, sig)
            left.append(pid)
        except OSError:
            pass
    return left


async def stop_engine_children() -> None:
    """After a cancel: terminate the processes engines started, wait up to ENGINE_STOP_SECONDS, kill
    what is left. A second Ctrl+C while it waits kills them at once."""
    pids = signal_all(engine_processes(), signal.SIGTERM)
    try:
        deadline = time.monotonic() + ENGINE_STOP_SECONDS
        while pids and time.monotonic() < deadline:
            await asyncio.sleep(0.05)
            pids = signal_all(pids, 0)
    finally:
        signal_all(pids, signal.SIGKILL)


def reset_engines() -> None:
    """A new speak(): nothing cancelled yet, no temp files noted, and the children this process has now
    are noted afresh at its first engine_run (a host that embeds voice-reply starts its own in between)."""
    with ENGINE_LOCK:
        GENERATION[0] += 1  # threads of earlier calls now start and write nothing (engine_allowed)
        ENGINE_STOP.clear()
        ENGINE_TEMPS.clear()
        FOREIGN_CHILDREN.clear()
        ENGINE_SPAWNS["started"] = False


async def off_loop(label: str, fn, *args):
    """Run a synchronous engine step in a daemon thread and wait for it without blocking the loop."""
    loop = asyncio.get_running_loop()
    done = loop.create_future()
    generation = GENERATION[0]

    def settle(result, error) -> None:
        if not done.done():
            if error is None:
                done.set_result(result)
            else:
                done.set_exception(error)

    def work() -> None:
        ENGINE_LOCAL.generation = generation
        try:
            outcome = (fn(*args), None)
        except BaseException as exc:  # noqa: BLE001 - handed to the waiting coroutine
            outcome = (None, exc)
        try:
            loop.call_soon_threadsafe(settle, *outcome)
        except RuntimeError:  # the loop is gone (the run was cancelled and has ended)
            pass

    thread = threading.Thread(target=work, name=f"voice-reply-{label}", daemon=True)
    thread.start()
    try:
        return await done
    except (asyncio.CancelledError, KeyboardInterrupt):
        where = "" if label == "stdin" else f" engine={label}"
        note_cancel(f"stop=cancelled{where} reason=user-cancel -> stopped by the user (Ctrl+C) before anything "
                    "played; the processes voice-reply started were stopped and nothing else was tried.")
        try:
            await stop_engine_children()
            deadline = time.monotonic() + ENGINE_JOIN_SECONDS
            while thread.is_alive() and time.monotonic() < deadline:  # it cleans up its own files if it can
                await asyncio.sleep(0.05)
            if thread.is_alive():
                await stop_engine_children()  # a process it started after the first listing
        finally:
            drop_engine_temps()  # a thread still blocked (a network call) never gets to its finally
        raise


def no_player_stop() -> str | None:
    """Without --out: stop before any engine runs when nothing here can play a take."""
    if find_file_player():
        return None
    return ("stop=play-failed reason=no-player -> no audio player (afplay, ffplay or mpv) on this machine, "
            "so nothing was synthesized. Rerun with --out <file> to save the audio instead.")


class PlaybackFailed(BaseException):
    """A take was made but could not be played; run() reports stop=play-failed (exit 1).

    Deliberately not an Exception: every engine turns an Exception into "try the next engine",
    which would hide the fault, send the same text out again (often to a cloud engine) and hand
    the new take to the same player.
    """


UNPLAYED_PREFIX = "voice-reply-unplayed-"
# keep_unplayed's own names: the prefix, mkstemp's 8 random characters, the take's suffix
UNPLAYED_NAME = re.compile(re.escape(UNPLAYED_PREFIX) + r"[a-z0-9_]{8}\.[A-Za-z0-9]+")
UNPLAYED_KEEP_DAYS = 7


def keep_unplayed(path: Path) -> str:
    """Copy a take that did not play to the temp folder, so nothing has to be synthesized again."""
    try:
        fd, name = tempfile.mkstemp(prefix=UNPLAYED_PREFIX, suffix=path.suffix or ".audio")
    except OSError:
        return "none"
    os.close(fd)
    try:
        shutil.copyfile(path, name)
        return name
    except OSError:
        Path(name).unlink(missing_ok=True)  # our own empty temp file, not the take
        return "none"


def prune_unplayed(now: float | None = None) -> list[Path]:
    """Delete copies keep_unplayed left in the temp folder more than UNPLAYED_KEEP_DAYS ago.

    Only regular files of this user whose whole name is keep_unplayed's (UNPLAYED_NAME): voice-reply's
    own temp copies. Links, folders and every other file are left alone."""
    folder = Path(tempfile.gettempdir())
    cutoff = (time.time() if now is None else now) - UNPLAYED_KEEP_DAYS * 86400
    removed = []
    try:
        entries = list(os.scandir(folder))
    except OSError:
        return removed
    for entry in entries:
        if not UNPLAYED_NAME.fullmatch(entry.name):
            continue
        try:
            info = entry.stat(follow_symlinks=False)
            if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mtime >= cutoff:
                continue
            os.unlink(entry.path)
        except OSError:
            continue
        removed.append(Path(entry.path))
    return removed


# The stop=cancelled line for this run: the place that saw the cancel knows the engine and the kept
# copy, but only run() / main() know that the cancel ends the run, so they print it (once).
CANCEL = {"note": None, "reported": False}


def note_cancel(line: str) -> None:
    CANCEL["note"] = line


def report_cancel() -> int:
    if not CANCEL["reported"]:
        CANCEL["reported"] = True
        print(CANCEL["note"] or "stop=cancelled reason=user-cancel -> stopped by the user (Ctrl+C); "
              "nothing else was tried.", file=sys.stderr)
    return USER_CANCEL_EXIT


def empty_take(path: Path, engine: str) -> str | None:
    """An engine that wrote no audio failed (route moves on); the player is not to blame."""
    try:
        if path.stat().st_size > 0:
            return None
    except OSError:
        pass
    return f"{engine}-no-output"


# What speak() plays once the route has returned: ("file", path, mode) from play_take, or
# ("say", argv, text) from queue_say.
QUEUED_TAKES: list = []


def play_take(path: Path, mode: str) -> None:
    """Queue a take that was not saved with --out; speak() plays it after the route returns.

    The engines are synchronous, so a player started here would block the event loop; speak() plays
    the take with play_file() instead, where Ctrl+C and a time limit can stop it. The engine deletes
    its temp file when it returns, so the take moves to a temp file of its own first."""
    try:
        queued = engine_temp("voice-reply-take-", path.suffix or ".audio")
    except EngineStopped:
        raise  # cancelled meanwhile: the engine returns, its own temp file is removed
    except OSError as exc:
        raise PlaybackFailed(f"stop=play-failed engine={mode} reason=take-not-queued:{exc.strerror or exc} "
                             "kept=none -> the take was made but could not be moved aside to play; free space "
                             "in the temp folder, or rerun with --out <file> to save the audio.") from None
    try:
        os.replace(path, queued)
    except OSError:
        try:
            shutil.copyfile(path, queued)
        except OSError as exc:
            queued.unlink(missing_ok=True)  # our own empty temp file
            raise PlaybackFailed(f"stop=play-failed engine={mode} reason=take-not-queued:{exc.strerror or exc} "
                                 "kept=none -> the take was made but could not be moved aside to play; rerun "
                                 "with --out <file> to save the audio.") from None
    QUEUED_TAKES.append(("file", queued, mode))


def queue_say(argv: list[str], text: str) -> None:
    """Queue say speaking text by itself; speak() runs it after the route, with say_seconds() as its limit."""
    engine_allowed()
    QUEUED_TAKES.append(("say", argv, text))


def drop_queued_takes() -> None:
    while QUEUED_TAKES:
        kind, target, _ = QUEUED_TAKES.pop()
        if kind == "file":
            target.unlink(missing_ok=True)


async def say_queued(argv: list[str], text: str) -> None:
    """say speaks the text; PlaybackFailed (say-exit-<n>, say-timeout) when it fails or hangs."""
    try:
        problem = await run_player(argv, "say", playback_limit(say_seconds(text)))
    except (asyncio.CancelledError, KeyboardInterrupt):
        note_cancel("stop=cancelled engine=say reason=user-cancel -> stopped by the user (Ctrl+C) while it "
                    "spoke; nothing else was tried.")
        raise
    if problem:
        raise PlaybackFailed(
            f"stop=play-failed engine=say reason={problem} kept=none -> say speaks by itself, so there is no "
            "take to keep, and no other engine was tried. Tell the user. In Codex the sandbox may block "
            "audio: rerun with escalated permissions. Otherwise rerun with --out <file> to save the audio."
        )


async def play_queued(kind: str, path, mode: str) -> None:
    """Play a queued take; PlaybackFailed when the player fails or hangs. Either way, and on Ctrl+C,
    a copy is kept (keep_unplayed) so nothing has to be synthesized again. For kind "say", path is
    say's command line and mode the text it speaks."""
    if kind == "say":
        await say_queued(path, mode)
        return
    try:
        problem = await play_file(path)
    except (asyncio.CancelledError, KeyboardInterrupt):
        kept = keep_unplayed(path)
        then = "Play the kept file to hear it." if kept != "none" else "No copy could be kept."
        note_cancel(f"stop=cancelled engine={mode} reason=user-cancel kept={kept} -> stopped by the user "
                    f"(Ctrl+C) while it played; nothing else was tried. {then}")
        raise
    if problem:
        kept = keep_unplayed(path)
        then = ("Otherwise play the kept file, or rerun with --out <file>." if kept != "none"
                else "No copy could be kept, so rerun with --out <file> to save the audio.")
        raise PlaybackFailed(
            f"stop=play-failed engine={mode} reason={problem} kept={kept} -> the take was made but did "
            "not play, so no other engine was tried (it would use the same player). Tell the user. "
            f"In Codex the sandbox may block audio: rerun with escalated permissions. {then}"
        )


def elevenlabs_file(text: str, args: argparse.Namespace) -> tuple[bool, str]:
    api_key = load_elevenlabs_api_key()
    if not api_key:
        return False, "elevenlabs-key-missing"

    if args.dry_run:
        return (
            True,
            "dry-run mode=elevenlabs-file "
            f"voice_id={args.eleven_voice_id} model={args.eleven_model} "
            f"output={Path(args.out).expanduser() if args.out else '<temp>'}",
        )

    try:
        from elevenlabs.client import ElevenLabs
    except Exception as exc:  # pragma: no cover - depends on local install
        return False, concise_error("elevenlabs-sdk-unavailable", exc, api_key)

    keep_file = bool(args.out)
    target_path = Path(args.out).expanduser() if args.out else None
    if target_path:
        target_path.parent.mkdir(parents=True, exist_ok=True)

    raw_path = None
    final_path = None

    try:
        # beside where --out is finally written (a symlinked --out: its target's folder), so moving the
        # finished take there is a rename (deliver_audio, publish)
        raw_path = engine_temp(".voice-reply-elevenlabs-", ".mp3", real_folder(target_path) if target_path else None)
        final_path = raw_path
        client = ElevenLabs(api_key=api_key)
        audio = client.text_to_speech.convert(
            voice_id=args.eleven_voice_id,
            model_id=args.eleven_model,
            output_format=args.eleven_output_format,
            text=text,
        )
        with raw_path.open("wb") as handle:
            for chunk in audio:
                if chunk:
                    handle.write(chunk)
        empty = empty_take(raw_path, "elevenlabs")
        if empty:
            return False, empty
        if getattr(args, "breeze_profile", None):   # a clone: held under the ceiling like the local ones
            print(limit_clone_peak(raw_path, args), file=sys.stderr)

        ok, saved = deliver_audio(raw_path, target_path, ".mp3", "elevenlabs")  # play it, or publish it to --out
        if not ok:
            return False, saved
        final_path = target_path
        return (
            True,
            "mode=elevenlabs-file "
            f"voice_id={args.eleven_voice_id} model={args.eleven_model} "
            f"output={final_path if keep_file else '<temp>'}",
        )
    except Exception as exc:
        return False, elevenlabs_error("elevenlabs-failed", exc, api_key)
    finally:
        if raw_path is not None:
            raw_path.unlink(missing_ok=True)


def breeze_file(text: str, args: argparse.Namespace) -> tuple[bool, str]:
    api_key = load_breeze_api_key()
    if not api_key:
        return False, "breeze-key-missing"
    voice_id = resolve_breeze_voice_id(args)
    if not voice_id:
        return False, f"breeze-voice-id-missing:{args.voice_gender or 'unknown'}"

    model = args.breeze_model or "<api-default>"
    # A cloned profile's voice id is private and callers may log this line into a project:
    # name the profile instead.
    voice_label = f"profile={args.breeze_profile}" if args.breeze_profile else f"voice_id={voice_id}"
    boost = bool(getattr(args, "breeze_speaker_boost", False))
    voice_settings = {"use_speaker_boost": True} if boost else None
    if args.dry_run:
        return (
            True,
            "dry-run mode=breeze-file "
            f"{voice_label} model={model} language={args.breeze_language} "
            f"speaker_boost={'on' if boost else 'off'} "
            f"output={Path(args.out).expanduser() if args.out else '<temp>'}",
        )

    try:
        from breeze_blue import BillingInsufficientCreditsError, BreezeBlue
    except Exception as exc:  # pragma: no cover - depends on local install
        return False, concise_error("breeze-sdk-unavailable", exc, api_key)

    keep_file = bool(args.out)
    target_path = Path(args.out).expanduser() if args.out else None
    if target_path:
        target_path.parent.mkdir(parents=True, exist_ok=True)

    raw_path = None
    final_path = None

    try:
        # beside where --out is finally written (a symlinked --out: its target's folder), so moving the
        # finished take there is a rename (deliver_audio, publish)
        raw_path = engine_temp(".voice-reply-breeze-", ".mp3", real_folder(target_path) if target_path else None)
        final_path = raw_path
        client = BreezeBlue(api_key=api_key)
        audio = client.text_to_speech.convert(
            voice_id,
            text=text,
            output_format=DEFAULT_BREEZE_OUTPUT_FORMAT,
            model_id=args.breeze_model,
            language_code=args.breeze_language or None,
            voice_settings=voice_settings,
        )
        raw_path.write_bytes(audio.content)
        empty = empty_take(raw_path, "breeze")
        if empty:
            return False, empty
        if getattr(args, "breeze_profile", None):   # a clone: held under the ceiling like the local ones
            print(limit_clone_peak(raw_path, args), file=sys.stderr)

        ok, saved = deliver_audio(raw_path, target_path, ".mp3", "breeze")  # play it, or publish it to --out
        if not ok:
            return False, saved
        final_path = target_path
        return (
            True,
            "mode=breeze-file "
            f"{voice_label} model={model} speaker_boost={'on' if boost else 'off'} "
            f"output={final_path if keep_file else '<temp>'}",
        )
    except BillingInsufficientCreditsError as exc:
        return False, concise_error("breeze-credits-exhausted", exc, api_key)
    except Exception as exc:
        return False, concise_error("breeze-failed", exc, api_key)
    finally:
        if raw_path is not None:
            raw_path.unlink(missing_ok=True)


def deliver_audio(raw_path: Path, target_path: Path | None, suffix: str, prefix: str) -> tuple[bool, str]:
    """Play a finished take, or save it to --out (converting with ffmpeg when the suffix differs)."""
    if not target_path:
        play_take(raw_path, f"{prefix}-file")
    elif target_path.suffix.lower() == suffix:
        publish(raw_path, target_path, prefix)  # keeps a symlinked --out a link, and the mode of a file it replaces
    else:
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            return False, f"{prefix}-conversion-needs-ffmpeg"
        staged, place = staged_output(target_path, f".voice-reply-{prefix}-")  # never half a --out
        try:
            engine_run(
                [ffmpeg, "-y", "-i", str(raw_path), str(staged)],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            publish(staged, place, prefix)
        finally:
            staged.unlink(missing_ok=True)
    return True, str(target_path or "<temp>")


def pad_head(path: Path, lead_ms: int) -> None:
    """Put silence before a take that starts speaking at once. Without ffmpeg the take stays as it is."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return
    padded = engine_temp(".voice-reply-pad-", path.suffix, path.parent)
    try:
        engine_run(
            [ffmpeg, "-y", "-i", str(path), "-af", f"adelay={lead_ms}:all=1", "-b:a", "192k", str(padded)],
            check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        if padded.stat().st_size:
            os.replace(padded, path)
    except (OSError, subprocess.CalledProcessError):
        pass  # the take itself is fine; only the added silence is missing
    finally:
        padded.unlink(missing_ok=True)


def drama3_request(
    url: str, body: dict, headers: dict, suffix: str, args: argparse.Namespace,
    prefix: str, secret: str | None, lead_ms: int = 0,
) -> tuple[bool, str]:
    """POST one Drama 3 request; save it to --out (converting when needed) or play it.
    The Fish clone of a profile is held under the true-peak ceiling first (limit_clone_peak), like every clone.

    Returns (True, output) or (False, reason)."""
    target_path = Path(args.out).expanduser() if args.out else None
    if target_path:
        target_path.parent.mkdir(parents=True, exist_ok=True)
    raw_path = None
    request = urllib.request.Request(
        url,
        data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "voice-reply", **headers},
    )
    try:
        raw_path = engine_temp(".voice-reply-drama3-", suffix, real_folder(target_path) if target_path else None)
        with urllib.request.urlopen(request, timeout=300) as response:
            raw_path.write_bytes(response.read())
        if not raw_path.stat().st_size:
            return False, f"{prefix}-failed:empty-audio"
        if lead_ms:
            pad_head(raw_path, lead_ms)
        if prefix == "fish" and getattr(args, "breeze_profile", None):
            print(limit_clone_peak(raw_path, args), file=sys.stderr)
        return deliver_audio(raw_path, target_path, suffix, prefix)
    except urllib.error.HTTPError as exc:
        try:
            detail = " ".join(exc.read().decode("utf-8", "replace").split())
        except Exception:  # noqa: BLE001 - a broken error body must not stop the route
            detail = ""
        for hidden in filter(None, (secret, body.get("reference_id"))):  # before cutting: half an ID is a leak too
            detail = detail.replace(hidden, "[redacted]")
        detail = detail[:200]
        kind = {401: "auth-failed", 402: "credits-exhausted", 429: "rate-limited"}.get(exc.code, "failed")
        return False, f"{prefix}-{kind}:HTTP {exc.code}:{detail or 'no-body'}"
    except Exception as exc:
        return False, concise_error(f"{prefix}-failed", exc, secret)
    finally:
        if raw_path is not None:
            raw_path.unlink(missing_ok=True)


def drama3_file(text: str, args: argparse.Namespace) -> tuple[bool, str]:
    api_key = load_fish_api_key()
    if not api_key:
        return False, "drama3-key-missing"
    voice = resolve_drama3_voice(args)
    if not voice:
        return False, (
            f"drama3-voice-missing:{args.voice_gender} "
            f"hint=fish-voice pick --gender {args.voice_gender} --name <voice>"
        )
    voice_id, label = voice
    if args.drama3_model not in FISH_MODELS:
        return False, f"drama3-model-unknown:{args.drama3_model} (Fish Audio would bill it as s3-pro) known={','.join(FISH_MODELS)}"
    if args.dry_run:
        return (
            True,
            f"dry-run mode=drama3-file voice={label} model={args.drama3_model} "
            f"chars={len(text)} output={Path(args.out).expanduser() if args.out else '<temp>'}",
        )
    body = {"text": text, "reference_id": voice_id, "format": "mp3"}
    language = os.environ.get("VOICE_REPLY_DRAMA3_LANGUAGE", "zh-TW").strip()
    if language:
        body["language"] = language  # only steers how numbers and dates are spelled out
    headers = {"Authorization": f"Bearer {api_key}", "model": args.drama3_model}
    ok, out = drama3_request(FISH_TTS_URL, body, headers, ".mp3", args, "drama3", api_key)
    if not ok:
        return False, out
    return True, f"mode=drama3-file voice={label} model={args.drama3_model} output={out}"


# S3 takes an opening like "用溫柔的語氣念下面這段：" for a direction and leaves it out of the take
# (measured 2026-12-27: dropped 5 of 5 times; read in full 8 of 8 times with a full stop or comma there).
# Ratios and times (3：2, AB：BC, 8:30) and URLs keep their colon.
FISH_COLON = re.compile(r"(?<![A-Za-z\d])(?<!\d )[：:]|(?<!\d )[：:](?![A-Za-z\d/])")


def fish_text(text: str) -> str:
    return FISH_COLON.sub("。", text)


def fish_model(args: argparse.Namespace) -> str:
    entry = load_engines_config().get("fish")
    configured = str(entry.get("model") or "").strip() if isinstance(entry, dict) else ""
    return (args.fish_model or "").strip() or configured or DEFAULT_FISH_MODEL


def fish_file(text: str, args: argparse.Namespace) -> tuple[bool, str]:
    """The Fish step of the routes: the picked voice of the gender, or the cloned voice of --breeze-profile.

    "fish-off:" / "fish-skipped:" mean this machine or profile is not set up for it, not that it failed."""
    entry = load_engines_config().get("fish")
    if isinstance(entry, dict) and entry.get("enabled") is False:
        return False, "fish-off:engines.json"
    if args.breeze_profile:
        # Never the picked public voice here: a clone is the speaker's own voice or nothing.
        voice_id = str((getattr(args, "profile_data", None) or {}).get("fish_voice_id") or "").strip()
        if not voice_id:
            return False, "fish-skipped:profile-lacks-fish_voice_id"
        label = f"profile={args.breeze_profile}"
    else:
        voice = resolve_drama3_voice(args)
        if not voice:
            return False, (f"fish-off:voice-missing:{args.voice_gender} "
                           f"how=fish-voice pick --gender {args.voice_gender} --name <voice>")
        voice_id, label = voice[0], f"voice={voice[1]}"
    api_key = load_fish_api_key()
    if not api_key:
        return False, "fish-off:key-missing how=fish-voice save-key --from-clipboard"
    model = fish_model(args)
    if model not in FISH_MODELS:
        return False, f"fish-model-unknown:{model} (Fish Audio would bill it as s3-pro) known={','.join(FISH_MODELS)}"
    if args.dry_run:
        return True, (f"dry-run mode=fish-file {label} model={model} chars={len(text)} "
                      f"output={Path(args.out).expanduser() if args.out else '<temp>'}")
    body = {"text": fish_text(text), "reference_id": voice_id, "format": "mp3"}
    language = os.environ.get("VOICE_REPLY_DRAMA3_LANGUAGE", "zh-TW").strip()
    if language:
        body["language"] = language
    headers = {"Authorization": f"Bearer {api_key}", "model": model}
    ok, out = drama3_request(FISH_TTS_URL, body, headers, ".mp3", args, "fish", api_key, lead_ms=FISH_LEAD_MS)
    return (True, f"mode=fish-file {label} model={model} output={out}") if ok else (False, out)


def drama3_local_file(text: str, args: argparse.Namespace) -> tuple[bool, str]:
    """Your own Drama 3 server. On this machine the text stays here; elsewhere it is uploaded there."""
    local = load_drama3_config().get("local") or {}
    server = os.environ.get("VOICE_REPLY_DRAMA3_LOCAL_SERVER", "").strip() or local.get("server") or "fish-speech"
    if server not in DRAMA3_LOCAL_SERVERS:
        return False, f"drama3-local-unknown-server:{server}"
    url = (args.drama3_url or local.get("url") or DRAMA3_LOCAL_DEFAULT_URL).rstrip("/")
    entry = local.get(args.voice_gender) or {}
    picked = chosen_ref(args)
    if picked and server != "fish-speech":  # fish-speech speaks the voice saved on the server by ID
        entry = {**entry, "ref_audio": picked[0], "ref_text": picked[1], "name": f"ref={picked[2]}"}
    elif load_engines_config().get("ask_ref") is True and server != "fish-speech":
        entry = {}  # a machine that asks never falls back to a standing clip
    ref_ok = entry.get("reference_id") if server == "fish-speech" else entry.get("ref_audio")
    if not ref_ok:
        return False, (
            f"drama3-local-voice-missing:{args.voice_gender} "
            f"hint=drama3-local voice --gender {args.voice_gender} --audio <wav> --text-file <txt> --name <label> --consent"
        )
    label = entry.get("name") or args.voice_gender
    if server == "mlx":
        return drama3_mlx_file(text, args, entry, label)
    host = "loopback" if is_loopback(url) else "remote"
    if args.dry_run:
        return (
            True,
            f"dry-run mode=drama3-local-file voice={label} server={server} host={host} url={url} "
            f"chars={len(text)} output={Path(args.out).expanduser() if args.out else '<temp>'}",
        )
    key = load_drama3_local_key()
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    if server == "fish-speech":
        body = {"text": text, "reference_id": entry["reference_id"], "format": "mp3"}
        ok, out = drama3_request(f"{url}/v1/tts", body, headers, ".mp3", args, "drama3-local", key)
    else:
        audio = Path(entry["ref_audio"]).expanduser()
        try:
            encoded = base64.b64encode(audio.read_bytes()).decode("ascii")
        except OSError:
            return False, f"drama3-local-ref-audio-missing:{audio}"
        mime = "audio/mpeg" if audio.suffix.lower() == ".mp3" else "audio/wav"
        body = {
            "input": text,
            "references": [{"audio_path": f"data:{mime};base64,{encoded}", "text": entry.get("ref_text", "")}],
            "response_format": "wav",
        }
        ok, out = drama3_request(f"{url}/v1/audio/speech", body, headers, ".wav", args, "drama3-local", key)
    if not ok:
        return False, out
    return True, f"mode=drama3-local-file voice={label} server={server} host={host} output={out}"


def drama3_mlx_file(text: str, args: argparse.Namespace, entry: dict, label: str) -> tuple[bool, str]:
    """Apple Silicon: media-asset-kit runs Drama 3 with mlx-audio, offline, so the text never leaves this Mac."""
    audio = Path(entry["ref_audio"]).expanduser()
    if not audio.is_file():
        return False, f"drama3-local-ref-audio-missing:{audio}"
    target_path = Path(args.out).expanduser() if args.out else None
    if args.dry_run:
        return True, (f"dry-run mode=drama3-local-file voice={label} server=mlx host=this-machine "
                      f"chars={len(text)} output={target_path or '<temp>'}")
    kit = Path(__file__).resolve().parents[2] / "media-asset-kit/scripts/media_kit.py"
    if target_path:
        target_path.parent.mkdir(parents=True, exist_ok=True)
    raw_path = None
    try:
        raw_path = engine_temp(".voice-reply-drama3-", ".wav", real_folder(target_path) if target_path else None)
        done = engine_run(
            [sys.executable, str(kit), "drama3", "--text", text, "--ref-audio", str(audio),
             "--ref-text", str(entry.get("ref_text") or ""), "--out", str(raw_path)],
            capture_output=True, text=True, timeout=int(os.environ.get("VOICE_REPLY_GPU_TIMEOUT", "1800")),
        )
        if done.returncode != 0 or not raw_path.stat().st_size:
            tail = " ".join((done.stdout + done.stderr).split())[-200:]
            return False, f"drama3-local-failed:{tail or f'exit {done.returncode}'}"
        ok, out = deliver_audio(raw_path, target_path, ".wav", "drama3-local")
        if not ok:
            return False, out
        return True, f"mode=drama3-local-file voice={label} server=mlx host=this-machine output={out}"
    except subprocess.TimeoutExpired:
        return False, "drama3-local-timeout"
    except Exception as exc:
        return False, concise_error("drama3-local-failed", exc)
    finally:
        if raw_path is not None:
            raw_path.unlink(missing_ok=True)


# A text Edge refuses usually keeps failing for a while when it is sent again unchanged, while the same words
# with a space added often go through at once: on 2026-12-27 the male voice gave 31 of 48 replies with
# edge-tts's own retries of the same text and 42 of 48 respelled, at the same median time. Four tries of one
# request each take as long (about 11 s when all fail) as the three edge-tts makes by itself.
EDGE_TRIES = 4
EDGE_RETRY_PAUSE = 0.2
EDGE_ONE_REQUEST = 3000  # bytes after escaping & < >; edge-tts splits longer text (at 4096) into several requests


def edge_spelling(text: str, extra: int) -> str:
    """The same words with `extra` more spaces at one spot inside the text, where nothing is voiced.

    edge-tts strips the ends, so a space there would send the same request. Spot: an existing space between
    words, else before the last Chinese mark that is not inside a number (`3：30` and `1，200` are read as one
    time or amount, `3 ：30` is not); a text with neither gets a full stop after the spaces.
    """
    if extra <= 0:
        return text
    spot = re.search(r"(?<=\S) +(?=\S)", text)
    if spot:
        return text[:spot.end()] + " " * extra + text[spot.end():]
    marks = [m.start() for m in re.finditer(r"(?<=\S)[。！？；，、：](?!(?<=\d.)\d)", text)]
    if marks:
        return text[:marks[-1]] + " " * extra + text[marks[-1]:]
    return text.rstrip() + " " * (extra - 1) + "。"


async def edge_takes(edge_tts, text: str, args: argparse.Namespace):
    """Yield a Communicate for each try; the caller stops at the first that works.

    The whole-file step goes on from where a failed stream stopped, so it does not repeat its requests.
    A text of several requests is sent once, unchanged: edge-tts then repeats only the part that failed, and
    a space in one place would leave the other parts as they were.
    """
    if len(html.escape(text, quote=False).encode("utf-8")) > EDGE_ONE_REQUEST:
        yield edge_tts.Communicate(text, args.voice, rate=args.rate, volume=args.volume, pitch=args.pitch), True
        return
    first = getattr(args, "edge_spellings_tried", 0)
    for extra in range(first, first + EDGE_TRIES):
        if extra > first:
            await asyncio.sleep(EDGE_RETRY_PAUSE)
        take = edge_tts.Communicate(
            edge_spelling(text, extra),
            args.voice,
            rate=args.rate,
            volume=args.volume,
            pitch=args.pitch,
        )
        take.max_retries = 0
        args.edge_spellings_tried = extra + 1
        yield take, extra == first + EDGE_TRIES - 1


async def edge_audio(edge_tts, text: str, args: argparse.Namespace):
    """The audio chunks of the first try that gives sound. After the first chunk nothing is tried again."""
    async for take, last in edge_takes(edge_tts, text, args):
        heard = False
        try:
            async for chunk in take.stream():
                if chunk.get("type") == "audio":
                    heard = True
                    yield chunk
            return
        except Exception as exc:
            if heard or last or not closed_before_audio(exc):
                raise


async def edge_save(edge_tts, text: str, args: argparse.Namespace, path: Path) -> None:
    """Save the first try that works to `path`; a failed one leaves nothing that is kept."""
    async for take, last in edge_takes(edge_tts, text, args):
        try:
            await take.save(str(path))
            return
        except Exception as exc:
            if last or not closed_before_audio(exc):
                raise


async def edge_stream(text: str, args: argparse.Namespace) -> tuple[bool, str]:
    player_cmd = find_stream_player()
    if not player_cmd:
        return False, "no-stream-player"
    try:
        import edge_tts
    except Exception as exc:  # pragma: no cover - depends on local install
        return False, f"edge-tts-unavailable:{exc}"

    if args.dry_run:
        return True, f"dry-run mode=edge-stream voice={args.voice} player={Path(player_cmd[0]).name}"

    started = time.perf_counter()
    name = Path(player_cmd[0]).name
    per_second = edge_bytes_per_second(edge_tts)
    log = tempfile.TemporaryFile()  # the player's error log; a file, so it can never fill up and block
    # The audio is also written to a temp file: a player that hangs after the whole reply was sent has
    # most likely played it, so the reply is kept instead of being played again by the whole-file step.
    fd, sent_name = tempfile.mkstemp(prefix="voice-reply-stream-", suffix=".mp3")
    sent_audio = os.fdopen(fd, "wb")
    try:
        proc = await asyncio.create_subprocess_exec(*player_cmd, stdin=asyncio.subprocess.PIPE, stderr=log)
    except OSError as exc:  # found by `which` but cannot run: the whole-file step tries the file player
        log.close()
        sent_audio.close()
        Path(sent_name).unlink(missing_ok=True)
        return False, f"edge-stream-player-failed:{name}-failed:{exc.strerror or exc}"
    LIVE_PLAYERS.add(proc)
    first_sound = first_audio = last_sent = None
    sent = 0  # bytes of audio handed to the player
    cut_off = timed_out = False

    def time_left() -> float:
        """Until the player has had time to play everything sent so far (see PLAY_SLACK)."""
        if last_sent is None:
            return PLAY_MARGIN_SECONDS
        return max(last_sent + playback_limit(sent / per_second) - time.perf_counter(), 0.1)

    try:
        async for chunk in edge_audio(edge_tts, text, args):
            last_sent = time.perf_counter()
            if first_sound is None:
                first_sound = last_sent - started
                first_audio = last_sent
            sent += len(chunk["data"])
            sent_audio.write(chunk["data"])
            try:
                # write() hands the chunk to the event loop at once, so a short reply is never held back
                # until the stream ends; drain() waits only while the player is behind, never past its limit.
                proc.stdin.write(chunk["data"])
                await asyncio.wait_for(proc.stdin.drain(), time_left())
            except asyncio.TimeoutError:  # before OSError: TimeoutError is an OSError on Python 3.11+
                timed_out = True  # the player stopped reading and did not exit: stuck
                break
            except OSError:  # BrokenPipeError, ConnectionResetError
                cut_off = True  # the player stopped reading before the end
                break
        if timed_out:  # stopped reading part way: the whole-file step tries again (as for other faults)
            await stop_player(proc)
            return False, f"edge-stream-player-failed:{name}-timeout"
        proc.stdin.close()
        try:
            await asyncio.wait_for(proc.wait(), time_left())
        except asyncio.TimeoutError:
            # What the kernel took (sent minus what asyncio still holds) beyond what a pipe holds was read
            # by the player. If that is nothing, the reply may sit unread in the pipe: nothing says it was
            # heard, so the whole-file step plays it (as for other stream faults).
            kernel_took = sent - proc.stdin.transport.get_write_buffer_size()
            await stop_player(proc)
            if kernel_took <= pipe_capacity():
                return False, f"edge-stream-player-failed:{name}-timeout"
            # The player read the reply and never finished: it was most likely heard. Keep it, play
            # nothing again.
            sent_audio.close()
            kept = keep_unplayed(Path(sent_name))
            then = ("Play the kept file if it was not heard." if kept != "none"
                    else "No copy could be kept; rerun with --out <file> to save the audio.")
            raise PlaybackFailed(
                f"stop=play-failed engine=edge-stream reason={name}-timeout kept={kept} -> the whole reply was "
                f"sent to {name}, which did not finish within its time limit; it was stopped and the reply was "
                f"not played again (it may have been heard). Tell the user. {then}") from None
        played = time.perf_counter() - (first_audio or started)
        elapsed = time.perf_counter() - started
        LIVE_PLAYERS.discard(proc)
        await player_exit_was_ctrl_c(proc.returncode)
        cut_off = await stdin_broke(proc) or cut_off
        # ffplay exits 1 only when SDL cannot start; a device that will not open, or input it cannot
        # read, leaves exit 0 and a line in its error log. The whole-file step then gets a second try.
        problem = player_problem(name, proc.returncode, read_log(log))
        if not problem and cut_off:
            problem = f"{name}-stopped-early"
        length = sent / per_second
        if not problem and length >= EARLY_EXIT_MIN_SECONDS and played < length * EARLY_EXIT_RATIO:
            # exit 0 long before the audio could have played: the whole reply sat in the pipe buffer
            problem = f"{name}-exited-early"
        if problem:
            return False, f"edge-stream-player-failed:{problem}"
        first = "unknown" if first_sound is None else f"{first_sound:.1f}s"
        return True, f"mode=edge-stream voice={args.voice} first_sound={first} total={elapsed:.1f}s"
    except Exception as exc:
        await stop_player(proc)
        return False, edge_error("edge-stream-failed", exc)
    except (asyncio.CancelledError, KeyboardInterrupt):
        # Ctrl+C (asyncio.run cancels the task) or a caller's timeout, at any await above, including a
        # player that stopped reading: no player is left behind, and nothing else is tried. The note
        # comes first: a second Ctrl+C may end the stop below early (it kills the player at once).
        note_cancel("stop=cancelled engine=edge-stream reason=user-cancel -> stopped by the user (Ctrl+C) "
                    "while it played; nothing else was tried.")
        await stop_player(proc)
        raise
    finally:
        log.close()
        sent_audio.close()
        Path(sent_name).unlink(missing_ok=True)


async def stdin_broke(proc) -> bool:
    """After the stream player exited: True when its stdin closed with an error, i.e. it left audio
    unread that was still on its way (what is already in the pipe buffer leaves no trace). Awaiting
    the close also keeps Python before 3.12 from logging that broken pipe as never retrieved."""
    if getattr(proc, "stdin", None) is None:
        return False
    try:
        await asyncio.wait_for(proc.stdin.wait_closed(), 1.0)
    except asyncio.TimeoutError:
        return False
    except OSError:  # BrokenPipeError, ConnectionResetError
        return True
    return False


async def edge_file(text: str, args: argparse.Namespace) -> tuple[bool, str]:
    try:
        import edge_tts
    except Exception as exc:  # pragma: no cover
        return False, f"edge-tts-unavailable:{exc}"

    keep_file = bool(args.out)
    target_path = Path(args.out).expanduser() if args.out else None

    if args.dry_run:
        return (
            True,
            f"dry-run mode=edge-file voice={args.voice} "
            f"output={target_path if keep_file else '<temp>'}",
        )

    out_path = None
    try:
        # the take is saved in the folder --out is finally written to (made when missing), then published
        out_path = (engine_temp(".voice-reply-edge-", ".mp3", real_folder(target_path)) if target_path
                    else engine_temp("voice-reply-", ".mp3"))
        needs_conversion = bool(target_path) and target_path.suffix.lower() not in {"", ".mp3"}
        await edge_save(edge_tts, text, args, out_path)
        if target_path:
            if needs_conversion:
                ffmpeg = shutil.which("ffmpeg")
                if not ffmpeg:
                    return False, "edge-conversion-needs-ffmpeg"
                converted_path = engine_temp(".voice-reply-edge-converted-", target_path.suffix,
                                             real_folder(target_path))
                try:
                    # ffmpeg in a thread (off_loop): Ctrl+C stops it at once instead of waiting it out
                    await off_loop("ffmpeg", functools.partial(
                        engine_run, [ffmpeg, "-y", "-i", str(out_path), str(converted_path)],
                        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
                    publish(converted_path, target_path)
                finally:
                    converted_path.unlink(missing_ok=True)
            else:
                publish(out_path, target_path)
        else:
            # --out only saves the file, the same as the ElevenLabs, Breeze and say routes.
            play_take(out_path, "edge-file")
    except Exception as exc:
        return False, edge_error("edge-file-failed", exc)
    finally:
        if out_path is not None:
            out_path.unlink(missing_ok=True)
    return (
        True,
        f"mode=edge-file voice={args.voice} "
        f"output={target_path if keep_file else '<temp>'}",
    )


def say_fallback(text: str, args: argparse.Namespace) -> tuple[bool, str]:
    say = shutil.which("say")
    if not say:
        return False, "macos-say-unavailable"

    args.say_voice = args.say_voice or DEFAULT_SAY_VOICE
    if args.dry_run:
        return True, f"dry-run mode=say voice={args.say_voice}"

    try:
        if args.out:
            out_path = Path(args.out).expanduser()
            # say writes a temp AIFF in the folder the take finally goes to; only a finished take reaches it
            if out_path.suffix.lower() in {".aiff", ".aif"}:
                final = out_path
            elif not shutil.which("ffmpeg"):
                final = out_path.with_suffix(".aiff")  # no converter: the AIFF itself, beside --out
            else:
                final = None  # converted by deliver_audio, which stages and publishes on its own
            spoken = engine_temp(".voice-reply-say-", ".aiff", real_folder(final or out_path))
            # say -o writes faster than it speaks, so its own playback limit is a generous cap (2026-12-19)
            limit = math.ceil(playback_limit(say_seconds(text)))
            try:
                try:
                    engine_run(
                        [say, "-v", args.say_voice, "-o", str(spoken), text],
                        check=True, timeout=limit,
                    )
                except subprocess.TimeoutExpired:  # its message would repeat the text: say only how long
                    return False, f"macos-say-failed:timeout:say did not finish writing within {limit}s"
                if final is not None:
                    publish(spoken, final)
                    return True, f"mode=say voice={args.say_voice} output={final}"
                ok, reason = deliver_audio(spoken, out_path, ".aiff", "say")  # converts beside, then publishes
                if not ok:
                    return False, reason
            finally:
                spoken.unlink(missing_ok=True)
            return True, f"mode=say voice={args.say_voice} output={out_path}"

        # say speaks by itself: speak() runs it after the route, with a time limit (see say_seconds)
        queue_say([say, "-v", args.say_voice, text], text)
        return True, f"mode=say voice={args.say_voice}"
    except Exception as exc:
        if isinstance(exc, subprocess.CalledProcessError) and exc.returncode == -signal.SIGINT:
            # Ctrl+C reached the program too. The user stopped it: not a failure of say or ffmpeg.
            program = Path(str(exc.cmd[0] if isinstance(exc.cmd, (list, tuple)) and exc.cmd else exc.cmd)).name
            doing = ("converted the take for --out" if program == "ffmpeg" else "wrote the take" if program == "say"
                     else "ran")
            note_cancel(f"stop=cancelled engine=say reason=user-cancel -> stopped by the user (Ctrl+C) while "
                        f"{program} {doing}; nothing else was tried.")
            raise KeyboardInterrupt from None
        if isinstance(exc, subprocess.CalledProcessError):
            # its message is the whole command line: the text (maybe confidential, which is why it is on say)
            # and the folder of --out; say only which program ended how (2026-12-19 review)
            program = Path(str(exc.cmd[0] if isinstance(exc.cmd, (list, tuple)) and exc.cmd else exc.cmd)).name
            ended = f"exit-{exc.returncode}" if exc.returncode >= 0 else f"signal-{-exc.returncode}"
            return False, f"macos-say-failed:{ended if program == 'say' else f'{program}-{ended}'}"
        if isinstance(exc, OSError):  # a folder it cannot write: the reason, without the path
            return False, f"macos-say-failed:{type(exc).__name__}:{exc.strerror or exc}"
        return False, concise_error("macos-say-failed", exc)


def list_macos_voices() -> int:
    say = shutil.which("say")
    if not say:
        print("macOS say not found", file=sys.stderr)
        return 1
    engine_run([say, "-v", "?"], check=False)
    return 0


def list_edge_voices() -> int:
    edge = shutil.which("edge-tts")
    if edge:
        return engine_run([edge, "--list-voices"], check=False).returncode
    try:
        import edge_tts  # noqa: F401
    except Exception as exc:
        print(f"edge-tts not installed: {exc}", file=sys.stderr)
        return 1
    return engine_run([sys.executable, "-m", "edge_tts", "--list-voices"], check=False).returncode


def list_breeze_voices(args: argparse.Namespace) -> int:
    api_key = load_breeze_api_key()
    if not api_key:
        print(
            "Breeze Blue API key not found. Set BREEZE_API_KEY or write it to "
            "~/.codex/secrets/breeze_api_key.",
            file=sys.stderr,
        )
        return 1
    try:
        from breeze_blue import BreezeBlue
    except Exception as exc:
        print(f"breeze-blue not installed: {exc}", file=sys.stderr)
        return 1
    try:
        client = BreezeBlue(api_key=api_key)
        # Public catalog only: personal (cloned) voices belong to the local
        # voice-cloning workflow, not to voice-reply.
        result = client.voices.search(
            voice_type="default",
            language_code=args.breeze_language or None,
            accent=DEFAULT_BREEZE_ACCENT if args.breeze_language == "zh" else None,
            gender=[args.voice_gender] if args.voice_gender else None,
        )
    except Exception as exc:
        print(concise_error("breeze-list-failed", exc, api_key), file=sys.stderr)
        return 1
    for voice in result.get("voices", []):
        print(
            f"{voice.get('voice_id')}\t{voice.get('gender') or '-'}\t"
            f"{voice.get('accent') or '-'}\t{voice.get('name')}"
        )
    return 0


def switched_off(name: str, msg: str) -> bool:
    """The engine was not tried because this machine's settings leave it out, not because it failed."""
    return msg.startswith((f"{name}-off:", f"{name}-not-local:", f"{name}-skipped:"))


def stop_without_fallback(msg: str) -> int:
    print(f"stop=no-fallback reason={msg}", file=sys.stderr)
    return 1


def is_listing(args: argparse.Namespace) -> bool:
    return any((args.list_macos_voices, args.list_edge_voices, args.list_breeze_voices,
                args.list_ref_sets, args.save_ref_set))


async def run() -> int:
    args = parse_args()
    CANCEL.update(note=None, reported=False)
    listing = is_listing(args)
    if not args.dry_run and not listing:
        prune_unplayed()
    recorder = Recorder(sys.stdout)
    sys.stdout = recorder
    own_sigint = cancel_on_sigint()
    try:
        code = await speak(args)
        await asyncio.sleep(0)  # a cancel that came as the route ended lands here, not after the next step
        if code == 0 and args.play and args.out and not listing:
            await play_saved(args, recorder.text.getvalue())
    except PlaybackFailed as exc:
        print(exc, file=sys.stderr)
        return 1
    except (asyncio.CancelledError, KeyboardInterrupt):
        # In the command line every cancel is the user's Ctrl+C (asyncio.run cancels this task on SIGINT).
        return report_cancel()
    finally:
        sys.stdout = recorder.inner
        if own_sigint:
            signal.signal(signal.SIGINT, signal.default_int_handler)
    return code


def cancel_on_sigint() -> bool:
    """Before Python 3.11, asyncio.run leaves SIGINT as KeyboardInterrupt, which lands outside this task, so
    the cleanup never starts in it (no kept copy, "Task was destroyed" noise). Do what Python 3.11+ does
    (asyncio.Runner): the first Ctrl+C cancels this task and wakes the loop; a later one raises
    KeyboardInterrupt, which also breaks into anything stuck on this thread. True when installed."""
    if signal.getsignal(signal.SIGINT) is not signal.default_int_handler:
        return False  # asyncio.run (3.11+) or the caller already handles it
    if threading.current_thread() is not threading.main_thread():
        return False
    loop, task = asyncio.get_running_loop(), asyncio.current_task()
    presses = [0]

    def on_sigint(_signum, _frame) -> None:
        presses[0] += 1
        if presses[0] == 1 and task is not None and not task.done():
            task.cancel()
            loop.call_soon_threadsafe(lambda: None)  # wake the loop if it waits
            return
        raise KeyboardInterrupt

    signal.signal(signal.SIGINT, on_sigint)
    return True


async def speak(args: argparse.Namespace) -> int:
    """Run the route; a take made without --out is played here, after the route returned.

    The route's stdout (its mode= line) is held until the take played, so a take that did not play
    prints no success line. PlaybackFailed (exit 1) when the player fails or hangs; a cancel is
    passed on after the player was stopped (see play_queued)."""
    drop_queued_takes()
    reset_engines()
    args.edge_spellings_tried = 0  # a second call with the same args starts from the text as written
    held = Recorder(sys.stdout, hold=not args.out and not args.dry_run and not is_listing(args))
    sys.stdout = held
    try:
        try:
            code = await route(args)
        finally:
            sys.stdout = held.inner
        if code == 0 and QUEUED_TAKES:
            await play_queued(*QUEUED_TAKES[-1])
        held.release()
        return code
    finally:
        drop_queued_takes()


async def route(args: argparse.Namespace) -> int:
    # Nothing that can wait (a network call, a process, a FIFO given as --file) runs on the event loop's
    # thread: it goes through off_loop, so Ctrl+C always lands at once.
    if args.list_macos_voices:
        return await off_loop("list", list_macos_voices)
    if args.list_edge_voices:
        return await off_loop("list", list_edge_voices)
    if args.list_breeze_voices:
        return await off_loop("list", list_breeze_voices, args)
    if args.list_ref_sets:
        return list_ref_sets(args)
    if args.save_ref_set:
        return save_ref_set(args)

    profile_error = load_breeze_profile(args)
    if profile_error:
        print(profile_error, file=sys.stderr)
        return 2
    if args.breeze_profile:
        redact_profile_ids(args)

    if args.clone_engine != "auto" and not args.breeze_profile:
        print("--clone-engine needs --breeze-profile <name>.", file=sys.stderr)
        return 2

    if args.clone_engine != "auto" and getattr(args, "text_local_only", False):
        print(f"--clone-engine {args.clone_engine} is a cloud clone; text that must stay on this "
              "machine (--engine say, local Drama 3) uses Ming -> BreezyVoice -> VoxCPM2 only.", file=sys.stderr)
        return 2

    if args.elevenlabs not in ELEVENLABS_MODES:
        print(f"--elevenlabs must be one of {', '.join(ELEVENLABS_MODES)}.", file=sys.stderr)
        return 2

    if args.lang not in LANG_MODES:
        print(f"--lang must be one of {', '.join(LANG_MODES)}.", file=sys.stderr)
        return 2

    # Taiwanese text stops before the gender question: no route here can speak it anyway.
    # Text from stdin is only read after the usage checks below, as before.
    try:
        early_text = (await off_loop("stdin", read_text, args) if args.file
                      else read_text(args) if args.text else None)
    except TextError as exc:
        print(exc, file=sys.stderr)
        return 2
    if early_text is not None:
        stop = taigi_stop(early_text, args)
        if stop:
            print(stop, file=sys.stderr)
            return TAIGI_ASK_EXIT

    if not args.voice_gender and not (args.engine == "say" and args.say_voice):
        print(
            "Voice gender required. Ask the user to choose female or male, "
            "then pass --voice-gender female|male (--engine say also accepts an explicit --say-voice).",
            file=sys.stderr,
        )
        return 2

    if args.voice_gender and not args.voice:
        args.voice = EDGE_VOICE_BY_GENDER[args.voice_gender]

    if args.breeze_profile and (args.ref_set or args.ref_audio):
        # The clone route speaks with the profile's own recording; a batch-wide ref choice does not apply.
        print("ref-ignored: --breeze-profile clones the profile's own recording", file=sys.stderr)
        args.ref_set = args.ref_audio = args.ref_text = None
    problem = check_ref_choice(args)
    if problem:
        print(problem, file=sys.stderr)
        return 2

    try:
        # stdin may wait up to STDIN_WAIT_SECONDS: in a thread, so Ctrl+C still lands at once
        text = early_text if early_text is not None else await off_loop("stdin", read_text, args)
    except TextError as exc:
        print(exc, file=sys.stderr)
        return 2
    if not text:
        print("No text provided. Use positional text, --file, or stdin.", file=sys.stderr)
        return 2
    if early_text is None:
        stop = taigi_stop(text, args)
        if stop:
            print(stop, file=sys.stderr)
            return TAIGI_ASK_EXIT

    # Without --out the take must be played: check for a player before any engine spends a cloud
    # call or credit on it. `say` with an explicit --say-voice speaks by itself and needs none.
    if not args.out and not (args.engine == "say" and args.say_voice):
        stop = no_player_stop()
        if stop:
            print(stop, file=sys.stderr)
            return 1

    if args.engine == "say":
        ok, msg = await off_loop("macos", macos_local, text, args)
        if not ok and args.no_fallback:
            return stop_without_fallback(msg)
        print(msg, file=sys.stdout if ok else sys.stderr)
        return 0 if ok else 1

    if args.breeze_profile and not getattr(args, "keep_digits", False):
        # Every clone engine from here on reads this text: digits and symbols written as they are said
        # (2027-01-01: Ming read "5.1%" wrong twice, 百分之五點一 right). Only the count is printed.
        spoken = spoken_text.spoken_numbers(text)
        if spoken != text:
            print(f"clone-text=spoken-numbers rewritten={spoken_text.count_changes(text, spoken)} "
                  "(--keep-digits sends the text as written)", file=sys.stderr)
            text = spoken

    if args.breeze_profile and args.clone_engine != "auto":
        ok, msg = await off_loop(args.clone_engine, named_clone_file, text, args)
        print(msg, file=sys.stdout if ok else sys.stderr)
        return 0 if ok else 1

    narration_start = {"auto": 0, **{name: i for i, name in enumerate(NARRATION_ORDER)}}
    if not args.breeze_profile and (
        args.engine in (*GPU_ENGINES, "fish") or (args.use == "narration" and args.engine in narration_start)
    ):
        order = NARRATION_ORDER[narration_start[args.engine]:]
        if args.engine == "fish" and args.use != "narration":
            order = ("fish",)  # a reply asked to use Fish goes on at Edge, like --engine breeze
        elif args.use != "narration":
            order = tuple(name for name in order if name != "fish")  # a reply uses Fish only when named
        first_gpu = next((n for n in order if n in GPU_ENGINES and engine_enabled(n)), None)
        stop = ref_ask(args, first_gpu) if first_gpu else None
        if stop:
            print(stop, file=sys.stderr)
            return ELEVENLABS_ASK_EXIT
        # The local engines guess at digits whether or not a profile is cloned (same measurement as above),
        # so Ming and BreezyVoice get the same rewrite here. The cloud engines of this route read the text as written.
        said = text if getattr(args, "keep_digits", False) else spoken_text.spoken_numbers(text)
        for name in order:
            if name == "elevenlabs":
                state, msg = await off_loop("elevenlabs", elevenlabs_step, text, args)
                ok = state == "ok"
                if state == "ask":
                    print(msg, file=sys.stderr)
                    return ELEVENLABS_ASK_EXIT
            else:
                local = name in GPU_ENGINES and said != text
                ok, msg = await off_loop(name, narration_engine, name, said if local else text, args)
                if ok and local:
                    print(f"local-text=spoken-numbers rewritten={spoken_text.count_changes(text, said)} "
                          "(--keep-digits sends the text as written)", file=sys.stderr)
            if ok:
                picked = chosen_ref(args)
                print(msg + (f" ref={picked[2]}" if picked and name in GPU_ENGINES else ""))
                return 0
            if args.no_fallback and not (args.engine == "auto" and switched_off(name, msg)):
                return stop_without_fallback(msg)
            print(f"fallback=next reason={msg}", file=sys.stderr)
        args.engine = "edge"

    # Replies start at Edge; ElevenLabs only when asked for with --engine elevenlabs.
    if args.engine == "elevenlabs":
        state, msg = await off_loop("elevenlabs", elevenlabs_step, text, args)
        if state == "ok":
            print(msg)
            return 0
        if state == "ask":
            print(msg, file=sys.stderr)
            return ELEVENLABS_ASK_EXIT
        if args.no_fallback:
            return stop_without_fallback(msg)
        print(f"fallback=edge reason={msg}", file=sys.stderr)

    # Clone route: Ming -> BreezyVoice (GPU machines) -> Fish clone -> Breeze Blue clone -> VoxCPM2 -> stop.
    if args.breeze_profile and args.clone_start in GPU_ENGINES:
        refs = profile_refs(args)
        for name in GPU_ENGINES[GPU_ENGINES.index(args.clone_start):]:
            if getattr(args, "local_clone_consent", False):
                ok, msg = await off_loop(name, functools.partial(
                    gpu_engine_file, name, text, args, *refs,
                    require_local=getattr(args, "clone_local_only", False), limit_peak=True))
            else:
                ok, msg = False, f"{name}-skipped:profile-lacks-local_clone_consent"
            if ok:
                print(msg)
                return 0
            if args.no_fallback and not (getattr(args, "clone_auto", False) and switched_off(name, msg)):
                return stop_without_fallback(msg)
            print(f"fallback=next-clone reason={msg}", file=sys.stderr)

    if args.breeze_profile and args.clone_local_only:
        # Text that must stay on this machine, or a profile without a Breeze Blue voice_id, skips the
        # Fish Audio and Breeze Blue cloud clones: VoxCPM2 or stop.
        reason = "local-only-profile" if getattr(args, "local_only_profile", False) else "local-only"
        print(f"skip=fish-clone,breeze-clone reason={reason}", file=sys.stderr)
        ok, msg = await off_loop("voxcpm2", voxcpm2_clone_file, text, args)
        if not ok:
            msg = f"{msg} stop=local-only-clone cloud=skipped{voxcpm2_how(msg)}"
        print(msg, file=sys.stdout if ok else sys.stderr)
        return 0 if ok else 1

    if args.breeze_profile and args.clone_start != "breeze":
        ok, msg = await off_loop("fish", fish_file, text, args)
        if ok:
            print(msg)
            return 0
        if args.no_fallback and not (args.clone_auto and switched_off("fish", msg)):
            return stop_without_fallback(msg)
        print(f"fallback=next-clone reason={msg}", file=sys.stderr)

    if args.engine == "breeze":
        ok, msg = await off_loop("breeze", breeze_file, text, args)
        if ok:
            print(msg)
            return 0
        if args.no_fallback:
            return stop_without_fallback(msg)
        if args.breeze_profile:
            # A cloned voice must not silently become someone else's voice:
            # Ming -> BreezyVoice -> Fish clone -> Breeze cloud clone -> local VoxCPM2 clone -> stop.
            print(f"fallback=voxcpm2-local-clone reason={msg}", file=sys.stderr)
            ok, local_msg = await off_loop("voxcpm2", voxcpm2_clone_file, text, args)
            if not ok:
                local_msg += voxcpm2_how(local_msg)
            print(local_msg, file=sys.stdout if ok else sys.stderr)
            return 0 if ok else 1
        print(f"fallback=edge reason={msg}", file=sys.stderr)

    # Fish Audio Drama 3 is opt-in only (--engine drama3): the cloud is paid per
    # character, the local backend needs your own NVIDIA server or a 48GB+ Apple
    # Silicon Mac with media-asset-kit's drama3 component. On failure, strip
    # its direction markup so the next engine does not read it aloud.
    if args.engine == "drama3":
        local = args.drama3_backend == "local"
        if local and drama3_local_server() in ("mlx", "sglang"):
            stop = ref_ask(args, "drama3")
            if stop:
                print(stop, file=sys.stderr)
                return ELEVENLABS_ASK_EXIT
        ok, msg = await off_loop("drama3", drama3_local_file if local else drama3_file, text, args)
        if ok:
            print(msg)
            return 0
        if args.no_fallback:
            return stop_without_fallback(msg)
        plain = strip_drama3_markup(text)
        note = " markup=stripped" if plain != text else ""
        if not plain:
            print(f"{msg}\nNo speakable text left after removing Drama 3 markup.", file=sys.stderr)
            return 1
        if local:
            # A local server may have been chosen for text that must not leave this
            # machine, so a failed local request never falls back to a cloud engine.
            print(f"fallback=macos reason={msg}{note} cloud=skipped", file=sys.stderr)
            ok, msg = await off_loop("macos", macos_local, plain, args)
            print(msg, file=sys.stdout if ok else sys.stderr)
            return 0 if ok else 1
        print(f"fallback=edge reason={msg}{note}", file=sys.stderr)
        text = plain

    if args.engine in {"auto", "elevenlabs", "breeze", "drama3", "edge"}:
        if not args.no_stream and not args.out:
            ok, msg = await edge_stream(text, args)
            if ok:
                print(msg)
                return 0
            print(f"fallback=edge-file reason={msg}", file=sys.stderr)

        ok, msg = await edge_file(text, args)
        if ok:
            print(msg)
            return 0
        if args.no_fallback:
            return stop_without_fallback(msg)
        print(f"fallback=macos reason={msg}", file=sys.stderr)

    ok, msg = await off_loop("macos", macos_local, text, args)
    print(msg, file=sys.stdout if ok else sys.stderr)
    return 0 if ok else 1


def main() -> int:
    code = None
    try:
        code = asyncio.run(run())
    except KeyboardInterrupt:
        # A Ctrl+C that run() could not answer itself: before asyncio.run installed its handler, or a
        # second Ctrl+C on Python 3.11+ (asyncio.run raises it; the run was cancelled and cleaned up).
        code = report_cancel()
    finally:
        kill_left_players()
        if code == USER_CANCEL_EXIT:
            # Last resort after a cancel: no process an engine started outlives the run (engine threads are
            # daemons). Only those: --help, a usage error or a crash never sweep, and children this process
            # had before its first engine_run are never touched (see FOREIGN_CHILDREN).
            signal_all(engine_processes(), signal.SIGKILL)
            drop_engine_temps()
    return code


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_VOICE_REPLY_PY_AC7A3C8A16

# voice-reply/scripts/tests/test_clone_path.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-reply/scripts/tests/test_clone_path.py")"
cat > "{{SYNC_ROOT}}/skills/voice-reply/scripts/tests/test_clone_path.py" <<'AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_TESTS_TEST_CLONE_PATH_PY_4564DAAD37'
#!/usr/bin/env python3
"""The clone route of voice_reply.py (2027-01-01 field test): numbers are written as said before any clone
engine or local engine gets the text, and a clone's take (a local WAV, a cloud MP3) is held under the true-peak
ceiling or reported as not limited. No voice is synthesized: engines are patched or are tiny scripts that copy
a synthetic sine wave."""
from __future__ import annotations

import asyncio
import contextlib
import io
import json
import math
import os
import shutil
import struct
import sys
import tempfile
import unittest
import wave
from argparse import Namespace
from pathlib import Path
from unittest import mock

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS_DIR))
os.environ.pop("FISH_API_KEY", None)
import voice_reply as vr  # noqa: E402
import delivery_limits  # noqa: E402

TAKES = tempfile.TemporaryDirectory(prefix="voice-reply-takes-")
FFMPEG = shutil.which("ffmpeg")


def setUpModule() -> None:
    os.environ["AGENT_DATA_HOME"] = TAKES.name   # notes about takes never land in this machine's own folder


def sine(path: Path, level: float, seconds: float = 1.5, rate: int = 24000, square: bool = False) -> Path:
    """A 16-bit mono test tone. level 1.0 with square=True sits on full scale (clipped), like the measured takes."""
    frames = []
    for n in range(int(seconds * rate)):
        x = math.sin(2 * math.pi * 997 * n / rate) * level * (1.6 if square else 1.0)
        frames.append(struct.pack("<h", int(max(-1.0, min(1.0, x)) * 32767)))
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes(b"".join(frames))
    return path


def shape(path: Path) -> tuple:
    with wave.open(str(path), "rb") as handle:
        return handle.getframerate(), handle.getnchannels(), handle.getsampwidth(), handle.getnframes()


def run_cli(*argv: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with mock.patch.object(sys, "argv", ["voice_reply.py", *argv]), mock.patch.dict(os.environ), \
            mock.patch.object(vr, "prune_unplayed", mock.Mock(return_value=[]), create=True), \
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        for name in [k for k in os.environ if k.startswith("VOICE_REPLY_")]:
            del os.environ[name]
        os.environ["VOICE_REPLY_FISH_KEY_FILE"] = "/nonexistent/fish_audio_api_key"  # secret-scan: allow (made-up test value)
        code = asyncio.run(vr.run())
    return code, out.getvalue(), err.getvalue()


class CloneTextTests(unittest.TestCase):
    """T7-1: only the clone route rewrites numbers; --keep-digits switches it off; other routes get the text as written."""

    TEXT = "字錯率約 5.1%，共 2 次"

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        config = self.home / "engines.json"
        config.write_text('{"ming": {"enabled": false}, "breezyvoice": {"enabled": false}}', encoding="utf-8")
        for patcher in (mock.patch.object(vr, "engines_config_path", return_value=config),
                        mock.patch.object(vr.Path, "home", return_value=self.home),
                        mock.patch.object(vr, "no_player_stop", return_value=None)):
            patcher.start()
            self.addCleanup(patcher.stop)
        profile = self.home / ".codex/voxcpm2-voice-cloner/voices/P"
        profile.mkdir(parents=True)
        (profile / "breeze_voice.json").write_text(json.dumps({"gender": "male", "local_clone_consent": True}), encoding="utf-8")
        self.seen: list = []

    def clone(self, *extra: str):
        def local(text, args):
            self.seen.append(text)
            return True, "mode=voxcpm2-local-clone voice=P device=auto output=<temp>"
        with mock.patch.object(vr, "voxcpm2_clone_file", side_effect=local), \
                mock.patch.object(vr, "breeze_file", mock.Mock(side_effect=AssertionError("cloud"))), \
                mock.patch.object(vr, "fish_file", mock.Mock(side_effect=AssertionError("cloud"))):
            return run_cli("--breeze-profile", "P", *extra, self.TEXT)

    def test_clone_engine_gets_numbers_as_said(self) -> None:
        code, out, err = self.clone()
        self.assertEqual(code, 0, err)
        self.assertEqual(self.seen, ["字錯率約 百分之五點一，共 兩 次"])
        self.assertIn("clone-text=spoken-numbers rewritten=2", err)
        self.assertNotIn("5.1", out + err)          # the text itself is not echoed
        self.assertNotIn("百分之", out + err)

    def test_keep_digits_sends_the_text_as_written(self) -> None:
        code, _, err = self.clone("--keep-digits")
        self.assertEqual(code, 0, err)
        self.assertEqual(self.seen, [self.TEXT])
        self.assertNotIn("clone-text=", err)

    def test_text_without_digits_prints_no_note(self) -> None:
        self.TEXT = "沒有數字的句子"
        code, _, err = self.clone()
        self.assertEqual(code, 0, err)
        self.assertEqual(self.seen, ["沒有數字的句子"])
        self.assertNotIn("clone-text=", err)

    def test_other_routes_are_not_rewritten(self) -> None:
        for argv, target in ((("--engine", "say", "--voice-gender", "female"), "macos_local"),
                             (("--engine", "breeze", "--voice-gender", "female", "--no-fallback"), "breeze_file")):
            with self.subTest(target=target):
                got = []
                fake = mock.Mock(side_effect=lambda text, args: (got.append(text), (True, "mode=fake"))[1])
                with mock.patch.object(vr, target, fake):
                    code, _, err = run_cli(*argv, self.TEXT)
                self.assertEqual(code, 0, err)
                self.assertEqual(got, [self.TEXT])
                self.assertNotIn("clone-text=", err)


@unittest.skipUnless(FFMPEG, "ffmpeg is not installed here")
class ClonePeakTests(unittest.TestCase):
    """T7-2: a clone take that sits on full scale is limited under the ceiling; nothing else about it changes."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.args = Namespace(no_peak_limit=False)
        vr.reset_engines()

    def test_the_ceiling_is_one_shared_number(self) -> None:
        self.assertEqual(delivery_limits.TRUE_PEAK_MAX_DB, -1.5)
        self.assertIs(vr.CLONE_PEAK_MAX_DB, delivery_limits.TRUE_PEAK_MAX_DB)
        for name in ("voice_reply.py", "verify_voice_delivery.py"):
            source = (SCRIPTS_DIR / name).read_text(encoding="utf-8")
            self.assertNotRegex(source, r"=\s*-1\.5\b", name)   # the number is not written a second time

    def test_a_clipped_take_is_brought_under_the_ceiling_with_the_same_shape(self) -> None:
        for rate in (24000, 44100):
            with self.subTest(rate=rate):
                take = sine(self.dir / f"hot-{rate}.wav", 1.0, rate=rate, square=True)
                before = shape(take)
                self.assertGreater(vr.true_peak_db(take), -0.5)
                note = vr.limit_clone_peak(take, self.args)
                self.assertRegex(note, r"^peak-limit=-?\d+\.\d->-\d+\.\ddBTP$")
                self.assertLessEqual(vr.true_peak_db(take), -1.5)
                self.assertEqual(shape(take), before)            # rate, channels, width, length
                self.assertEqual(sorted(p.name for p in self.dir.iterdir() if "limit" in p.name), [])

    def test_a_take_already_under_the_ceiling_is_not_rewritten(self) -> None:
        take = sine(self.dir / "calm.wav", 0.5)
        data = take.read_bytes()
        note = vr.limit_clone_peak(take, self.args)
        self.assertRegex(note, r"^peak-limit=not-needed true-peak=-\d+\.\ddBTP$")
        self.assertEqual(take.read_bytes(), data)               # byte for byte

    def test_the_flag_and_files_it_cannot_read_leave_the_take_alone(self) -> None:
        hot = sine(self.dir / "hot.wav", 1.0, square=True)
        data = hot.read_bytes()
        self.assertEqual(vr.limit_clone_peak(hot, Namespace(no_peak_limit=True)), "peak-limit=off")
        self.assertEqual(hot.read_bytes(), data)
        odd = self.dir / "take.wav"
        odd.write_bytes(b"ID3 not a wav")
        # left alone, and the line says it was not limited (it used to say only "skipped")
        self.assertEqual(vr.limit_clone_peak(odd, self.args),
                         "peak-limit=skipped:not-a-pcm-wav (this take was not limited)")
        self.assertEqual(odd.read_bytes(), b"ID3 not a wav")

    def run_engine(self, source: Path, out: Path, limit: bool, **entry):
        config = self.dir / "engines.json"
        code = "import shutil, sys; shutil.copyfile(sys.argv[2], sys.argv[1])"
        config.write_text(json.dumps({"ming": {"enabled": True, "local": True,
                                               "command": [sys.executable, "-c", code, "{out}", str(source)], **entry}}),
                          encoding="utf-8")
        ref = self.dir / "ref.wav"
        ref.write_bytes(b"RIFF")
        args = Namespace(out=str(out), dry_run=False, voice_gender="male", no_peak_limit=False)
        err = io.StringIO()
        with mock.patch.object(vr, "engines_config_path", return_value=config), contextlib.redirect_stderr(err):
            ok, msg = vr.gpu_engine_file("ming", "測試", args, str(ref), "參考", limit_peak=limit)
        self.err = err.getvalue()
        return ok, msg

    def test_the_clone_route_limits_and_narration_does_not(self) -> None:
        hot = sine(self.dir / "engine-output.wav", 1.0, square=True)
        ok, msg = self.run_engine(hot, self.dir / "clone.wav", limit=True)
        self.assertTrue(ok, msg)
        self.assertEqual(msg, f"mode=ming-file output={self.dir / 'clone.wav'}")   # the mode= line is as before
        self.assertRegex(self.err, r"^peak-limit=\S+->\S+dBTP\n$")                 # the note goes to stderr
        self.assertLessEqual(vr.true_peak_db(self.dir / "clone.wav"), -1.5)
        self.assertEqual(shape(self.dir / "clone.wav"), shape(hot))
        ok, msg = self.run_engine(hot, self.dir / "narration.wav", limit=False)
        self.assertTrue(ok, msg)
        self.assertNotIn("peak", msg + self.err)
        self.assertEqual((self.dir / "narration.wav").read_bytes(), hot.read_bytes())

    def test_a_runner_that_reuses_its_output_keeps_the_file_it_wrote(self) -> None:
        """I4-45, custom runner: its file is its own proof, so it is measured, never rewritten, and a take
        above the ceiling is reported as not limited instead of being passed over."""
        hot = sine(self.dir / "engine-output.wav", 1.0, square=True)
        ok, msg = self.run_engine(hot, self.dir / "kept.wav", limit=True, reuses_output=True)
        self.assertTrue(ok, msg)
        self.assertRegex(self.err, r"^peak-limit=not-limited:runner-reuses-its-output true-peak=\S+dBTP "
                                   r"above=-1\.5dBTP \(this take was not limited\)\n$")
        self.assertEqual((self.dir / "kept.wav").read_bytes(), hot.read_bytes())
        calm = sine(self.dir / "calm-output.wav", 0.5)
        ok, msg = self.run_engine(calm, self.dir / "kept-calm.wav", limit=True, reuses_output=True)
        self.assertTrue(ok, msg)
        self.assertRegex(self.err, r"^peak-limit=not-needed true-peak=-\d+\.\ddBTP\n$")
        self.assertNotIn("not limited", self.err)

    def breezy(self, source: Path, out: Path, limit: bool, no_limit: bool = False):
        """The default BreezyVoice runner stood in for by a script called media_kit.py: it writes --out only when
        nothing is there (the real one proves a reused take by its checksum) and counts its renders."""
        fake = self.dir / "fake" / "media_kit.py"
        fake.parent.mkdir(exist_ok=True)
        fake.write_text(
            "import shutil, sys\nfrom pathlib import Path\n"
            "out, src = Path(sys.argv[sys.argv.index('--out') + 1]), sys.argv[-1]\n"
            "if not out.exists():\n"
            "    shutil.copyfile(src, out)\n"
            "    with open(Path(__file__).with_name('renders.log'), 'a') as log:\n"
            "        log.write(out.name + '\\n')\n", encoding="utf-8")
        config = self.dir / "engines.json"
        config.write_text(json.dumps({"breezyvoice": {"enabled": True, "local": True, "command": [
            sys.executable, str(fake), "tts", "--out", "{out}", "--seeds", "1", str(source)]}}), encoding="utf-8")
        ref = self.dir / "ref.wav"
        ref.write_bytes(b"RIFF")
        args = Namespace(out=str(out), dry_run=False, voice_gender="male", no_peak_limit=no_limit)
        err = io.StringIO()
        with mock.patch.object(vr, "engines_config_path", return_value=config), contextlib.redirect_stderr(err):
            ok, msg = vr.gpu_engine_file("breezyvoice", "測試", args, str(ref), "參考", limit_peak=limit)
        self.err = err.getvalue()
        log = fake.with_name("renders.log")
        return ok, msg, (log.read_text().split() if log.exists() else [])

    def test_the_default_breezyvoice_runner_keeps_its_master_and_the_delivered_copy_is_limited(self) -> None:
        """I4-45: the runner's WAV stays byte for byte (so its checksum still proves a reused take), --out is
        the limited copy, and a second run reuses the master instead of rendering again."""
        hot = sine(self.dir / "engine-output.wav", 1.0, square=True)
        out, master = self.dir / "line.wav", self.dir / "line.wav.breezyvoice.wav"
        ok, msg, renders = self.breezy(hot, out, limit=True)
        self.assertTrue(ok, msg)
        self.assertEqual(msg, f"mode=breezyvoice-file output={out}")
        self.assertRegex(self.err, r"^peak-limit=\S+->\S+dBTP\n$")
        self.assertEqual(master.read_bytes(), hot.read_bytes())
        self.assertLessEqual(vr.true_peak_db(out), -1.5)
        self.assertEqual(shape(out), shape(hot))
        self.assertEqual(renders, [master.name])
        ok, msg, renders = self.breezy(hot, out, limit=True)          # the same line again
        self.assertTrue(ok, msg)
        self.assertEqual(renders, [master.name])                       # reused, not rendered twice
        self.assertEqual(master.read_bytes(), hot.read_bytes())
        self.assertLessEqual(vr.true_peak_db(out), -1.5)
        self.assertEqual(sorted(p.name for p in self.dir.iterdir() if p.name.startswith(".voice-reply-")), [])

    def test_breezyvoice_without_the_limit_writes_out_itself_as_before(self) -> None:
        hot = sine(self.dir / "engine-output.wav", 1.0, square=True)
        for label, limit, flag in (("narration", False, False), ("flag", True, True)):
            with self.subTest(label):
                out = self.dir / f"{label}.wav"
                ok, msg, _ = self.breezy(hot, out, limit=limit, no_limit=flag)
                self.assertTrue(ok, msg)
                self.assertEqual(self.err, "peak-limit=off\n" if flag else "")
                self.assertEqual(out.read_bytes(), hot.read_bytes())
                self.assertFalse((self.dir / f"{label}.wav.breezyvoice.wav").exists())


def mp3(path: Path, source: Path) -> Path:
    done = vr.subprocess.run([FFMPEG, "-v", "error", "-y", "-i", str(source), "-b:a", "192k", str(path)],
                             capture_output=True, text=True)
    if done.returncode or not path.stat().st_size:
        raise unittest.SkipTest("this ffmpeg cannot write mp3")
    return path


@unittest.skipUnless(FFMPEG, "ffmpeg is not installed here")
class CloudClonePeakTests(unittest.TestCase):
    """I4-44: a cloud clone answers in MP3. It used to leave with no measurement at all; now it is measured,
    limited and encoded again when it is above the ceiling, and says so when that could not be done."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.args = Namespace(no_peak_limit=False)
        vr.reset_engines()
        self.hot = mp3(self.dir / "hot.mp3", sine(self.dir / "hot.wav", 1.0, square=True))
        self.calm = mp3(self.dir / "calm.mp3", sine(self.dir / "calm.wav", 0.4))

    def test_a_hot_mp3_is_limited_and_stays_an_mp3(self) -> None:
        self.assertGreater(vr.true_peak_db(self.hot), -1.5)
        note = vr.limit_clone_peak(self.hot, self.args)
        self.assertRegex(note, r"^peak-limit=-?\d+\.\d->-\d+\.\ddBTP re-encoded=mp3$")
        self.assertLessEqual(vr.true_peak_db(self.hot), -1.5)
        self.assertIn(self.hot.read_bytes()[:3], (b"ID3", b"\xff\xfb", b"\xff\xf3", b"\xff\xfa"))
        self.assertEqual(vr.audio_rate(self.hot), 24000)
        self.assertEqual(sorted(p.name for p in self.dir.iterdir() if "limit" in p.name), [])

    def test_a_calm_mp3_is_not_rewritten_and_the_flag_switches_it_off(self) -> None:
        data = self.calm.read_bytes()
        self.assertRegex(vr.limit_clone_peak(self.calm, self.args), r"^peak-limit=not-needed true-peak=-\d+\.\ddBTP$")
        self.assertEqual(self.calm.read_bytes(), data)
        hot = self.hot.read_bytes()
        self.assertEqual(vr.limit_clone_peak(self.hot, Namespace(no_peak_limit=True)), "peak-limit=off")
        self.assertEqual(self.hot.read_bytes(), hot)

    def test_a_take_that_could_not_be_limited_says_so(self) -> None:
        data = self.hot.read_bytes()
        with mock.patch.object(vr, "audio_rate", return_value=None):
            note = vr.limit_clone_peak(self.hot, self.args)
        self.assertRegex(note, r"^peak-limit=failed:sample-rate-unknown true-peak=\S+dBTP \(this take was not limited\)$")
        self.assertEqual(self.hot.read_bytes(), data)
        with mock.patch.object(vr, "true_peak_db", return_value=None):
            note = vr.limit_clone_peak(self.hot, self.args)
        self.assertEqual(note, "peak-limit=unchecked:not-audio-or-no-ffmpeg (this take was not limited)")
        junk = self.dir / "junk.mp3"
        junk.write_bytes(b"not audio at all")
        self.assertEqual(vr.limit_clone_peak(junk, self.args),
                         "peak-limit=unchecked:not-audio-or-no-ffmpeg (this take was not limited)")
        self.assertEqual(junk.read_bytes(), b"not audio at all")

    def request(self, profile, out: Path) -> tuple:
        class Answer(io.BytesIO):
            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False
        args = Namespace(out=str(out), no_peak_limit=False, breeze_profile=profile)
        err = io.StringIO()
        with mock.patch.object(vr.urllib.request, "urlopen", return_value=Answer(self.hot.read_bytes())), \
                contextlib.redirect_stderr(err):
            got = vr.drama3_request("http://127.0.0.1:9/v1/tts", {"text": "測試"}, {}, ".mp3", args, "fish", None)
        return got, err.getvalue()

    def test_the_fish_clone_request_limits_and_the_public_voice_does_not(self) -> None:
        raw = self.hot.read_bytes()
        (ok, out), err = self.request("P", self.dir / "clone.mp3")
        self.assertTrue(ok, out)
        self.assertRegex(err, r"^peak-limit=\S+->\S+dBTP re-encoded=mp3\n$")
        self.assertLessEqual(vr.true_peak_db(self.dir / "clone.mp3"), -1.5)
        (ok, out), err = self.request(None, self.dir / "public.mp3")
        self.assertTrue(ok, out)
        self.assertEqual(err, "")
        self.assertEqual((self.dir / "public.mp3").read_bytes(), raw)


class LocalEngineTextTests(unittest.TestCase):
    """I4-66: narration on a local engine without a profile gets numbers written as said too; the cloud engines
    of the same route, and --keep-digits, get the text as written."""

    TEXT = "字錯率約 5.1%，共 2 次"
    SAID = "字錯率約 百分之五點一，共 兩 次"

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        config = Path(self.tmp.name) / "engines.json"
        config.write_text('{"ming": {"enabled": false}, "breezyvoice": {"enabled": false}}', encoding="utf-8")
        for patcher in (mock.patch.object(vr, "engines_config_path", return_value=config),
                        mock.patch.object(vr, "no_player_stop", return_value=None)):
            patcher.start()
            self.addCleanup(patcher.stop)
        vr.reset_engines()

    def narrate(self, speaks: str, *extra: str, text: str | None = None):
        seen = []

        def engine(name, text, args):
            seen.append((name, text))
            return (True, f"mode={name}-file output=<temp>") if name == speaks else (False, f"{name}-off:engines.json")
        with mock.patch.object(vr, "narration_engine", side_effect=engine):
            code, out, err = run_cli("--use", "narration", "--voice-gender", "female", *extra, text or self.TEXT)
        return code, dict(seen), out, err

    def test_ming_and_breezyvoice_get_numbers_as_said(self) -> None:
        for name in ("ming", "breezyvoice"):
            with self.subTest(name):
                code, seen, out, err = self.narrate(name)
                self.assertEqual(code, 0, err)
                self.assertEqual(seen[name], self.SAID)
                self.assertIn("local-text=spoken-numbers rewritten=2", err)
                self.assertNotIn("5.1", out + err)       # the text itself is not echoed
                self.assertNotIn("百分之", out + err)

    def test_the_cloud_engines_of_the_route_read_the_text_as_written(self) -> None:
        code, seen, _, err = self.narrate("fish")
        self.assertEqual(code, 0, err)
        self.assertEqual(seen, {"ming": self.SAID, "breezyvoice": self.SAID, "fish": self.TEXT})
        self.assertNotIn("local-text=", err)              # no local engine spoke

    def test_keep_digits_and_text_without_digits(self) -> None:
        code, seen, _, err = self.narrate("ming", "--keep-digits")
        self.assertEqual(code, 0, err)
        self.assertEqual(seen["ming"], self.TEXT)
        self.assertNotIn("local-text=", err)
        code, seen, _, err = self.narrate("ming", text="沒有數字的句子")
        self.assertEqual(seen["ming"], "沒有數字的句子")
        self.assertNotIn("local-text=", err)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_TESTS_TEST_CLONE_PATH_PY_4564DAAD37

# voice-reply/scripts/tests/test_spoken_text.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-reply/scripts/tests/test_spoken_text.py")"
cat > "{{SYNC_ROOT}}/skills/voice-reply/scripts/tests/test_spoken_text.py" <<'AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_TESTS_TEST_SPOKEN_TEXT_PY_82EC4BF1B0'
#!/usr/bin/env python3
"""spoken_text.py: digits and symbols written as they are said. Text only; nothing is synthesized."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import spoken_text as st  # noqa: E402


class SpokenNumbers(unittest.TestCase):
    def check(self, cases):
        for written, said in cases.items():
            with self.subTest(written=written):
                self.assertEqual(st.spoken_numbers(written), said)

    def test_the_measured_case(self):
        """T7-1: 「5.1%」 was read wrong by the clone; 百分之五點一 was read right."""
        self.check({"字錯率約 5.1%": "字錯率約 百分之五點一", "字錯率約５.１％": "字錯率約百分之五點一"})

    def test_percent_decimal_and_versions(self):
        self.check({"76%": "百分之七十六", "成長10-20%": "成長百分之十到二十", "3‰": "千分之三", "0.81 秒": "零點八一 秒",
                    "約 1,234.5 元": "約 一千兩百三十四點五 元", "版本 3.12.1": "版本 三點十二點一", "1.5倍": "一點五倍"})

    def test_years_and_dates(self):
        self.check({"2027年1月5日": "二零二七年一月五日", "2027/01/05 開會": "二零二七年一月五日 開會",
                    "2026-12-19 那天": "二零二六年十二月十九日 那天", "5000年歷史": "五千年歷史", "民國116年": "民國一百一十六年",
                    "2月2號": "二月二號", "3000年前": "三千年前"})

    def test_time_and_ratio(self):
        self.check({"14:30 出發": "十四點三十分 出發", "9:05": "九點零五分", "8:00": "八點整", "2:30": "兩點三十分",
                    "時間：14:30": "時間：十四點三十分", "10:30:05": "十點三十分零五秒", "比數 3:2": "比數 三比二", "25:61": "二十五比六十一"})

    def test_money_fraction_range(self):
        self.check({"NT$1,200": "新臺幣一千兩百元", "US$5": "五美元", "$30": "三十元", "3/4 的人": "四分之三 的人", "1/2": "二分之一",
                    "24/7": "二十四/七", "3~5 天": "三到五 天", "10-20人": "十到二十人", "25°C": "攝氏二十五度", "-5℃": "攝氏零下五度",
                    "1920×1080": "一千九百二十乘一千零八十"})

    def test_numbers_beside_latin_letters(self):
        self.check({"GPT-4": "GPT四", "M4 晶片": "M四 晶片", "4K 影片": "四K 影片", "RTX 4090": "RTX 四零九零", "B2B": "B to B",
                    "iPhone 15": "iPhone 十五", "Claude 3.5": "Claude 三點五", "MP3": "MP三", "5G": "五G", "H264": "H二六四",
                    "用 Claude 3 次": "用 Claude 三 次"})

    def test_plain_numbers_and_two(self):
        self.check({"1,200 元": "一千兩百 元", "2個": "兩個", "2 小時": "兩 小時", "第2名": "第二名", "2樓": "二樓", "12": "十二",
                    "105": "一百零五", "200 人": "兩百 人", "2200": "兩千兩百", "10001": "一萬零一", "12000": "一萬兩千", "20000": "兩萬",
                    "100000000": "一億", "110": "一百一十", "0": "零", "0912345678": "零九一二三四五六七八",
                    "電話 02-2345-6789": "電話 零二 二三四五 六七八九"})

    def test_two_in_a_name_or_an_order_stays_er(self):
        """2 before a measure is 兩 only when it counts something: 二次函數 and 二年級 are names, not amounts."""
        self.check({"2次函數": "二次函數", "2 次方程式": "二 次方程式", "2元1次方程式": "二元一次方程式", "x的2次方": "x的二次方",
                    "2次項係數": "二次項係數", "2次根式": "二次根式", "2次不等式": "二次不等式", "2次元": "二次元",
                    "國中2年級上學期": "國中二年級上學期", "2年2班": "二年二班", "2部曲": "二部曲", "2次世界大戰": "二次世界大戰",
                    "2個2次函數": "兩個二次函數", "2項式定理": "二項式定理", "2項分布": "二項分布", "2代健保": "二代健保",
                    "第2代": "第二代", "民國2年": "民國二年"})

    def test_a_minus_after_a_chinese_word_is_read_for_temperatures_only(self):
        self.check({"氣溫-5度": "氣溫負五度", "攝氏-3度到5度": "攝氏負三度到五度", "降到-12.5度": "降到負十二點五度",
                    "第3-5頁": "第三到五頁", "3-5度": "三到五度", "電話-5": "電話-五", "A-5 教室": "A-五 教室"})

    def test_two_that_counts_is_still_liang(self):
        self.check({"跑2次": "跑兩次", "2次測驗": "兩次測驗", "共2次": "共兩次", "做2次項目檢查": "做兩次項目檢查", "提2次方案": "提兩次方案",
                    "2年後": "兩年後", "2年期": "兩年期", "2年內換班": "兩年內換班", "2元": "兩元", "2部電影": "兩部電影",
                    "2位數": "兩位數", "12次函數測驗": "十二次函數測驗", "第2次": "第二次", "2代人": "兩代人", "2代同堂": "兩代同堂",
                    "2項工作": "兩項工作"})

    def test_generations_and_counted_items_keep_liang(self):
        """Acceptance of 2027-01-02: the 二 rule above had taken these over."""
        self.check({"祖孫2代": "祖孫兩代", "上下2代": "上下兩代", "隔了2代": "隔了兩代", "共2項分配工作": "共兩項分配工作",
                    "考了2次方程式測驗": "考了兩次方程式測驗", "2代身分證": "二代身分證", "2倍角公式": "二倍角公式"})

    def test_more_names_with_er(self):
        self.check({"2次電池": "二次電池", "2次資料": "二次資料", "2元論": "二元論", "2元對立": "二元對立", "2輪電影": "二輪電影",
                    "2輪選舉": "二輪選舉", "2部合唱": "二部合唱", "2段變速": "二段變速", "2回目": "二回目", "2代目": "二代目",
                    "新2代": "新二代", "富2代": "富二代", "2輪比賽": "兩輪比賽", "2段文字": "兩段文字", "2元硬幣": "兩元硬幣",
                    "今天-5度": "今天負五度", "角度-30度": "角度負三十度", "向右-45度": "向右-四十五度"})

    def test_signs_rooms_discounts_extensions_and_joined_counts(self):
        self.check({"等於-3": "等於負三", "x 等於-3.5": "x 等於負三點五", "向左-45度": "向左-四十五度", "2科": "兩科",
                    "205教室": "二零五教室", "共205個": "共兩百零五個", "85折": "八五折", "9折": "九折", "分機205": "分機二零五",
                    "2、3題": "兩、三題", "第2、3題": "第二、三題", "2、3年級": "二、三年級", "2、3月": "二、三月"})

    def test_two_amounts_in_degrees_are_a_range_not_a_minus(self):
        """Review of 2027-01-02: any Chinese character before the hyphen, 度 included, had made it a minus."""
        self.check({"室溫維持在20度-25度": "室溫維持在二十度到二十五度", "10度-20度": "十度到二十度", "東經120度-122度": "東經一百二十度到一百二十二度",
                    "仰角約30度-60度之間": "仰角約三十度到六十度之間", "攝氏5度-10度": "攝氏五度到十度", "角度30度-45度": "角度三十度到四十五度",
                    "10度～20度": "十度到二十度", "30度-60度-90度": "三十度-六十度-九十度", "水溫10-20度": "水溫十到二十度",
                    "臺北-25度": "臺北-二十五度", "高雄-30度": "高雄-三十度"})

    def test_a_real_minus_before_degrees_is_still_read(self):
        self.check({"氣溫-5度": "氣溫負五度", "旋轉-45度": "旋轉負四十五度", "逆時針-45度": "逆時針負四十五度", "順時針旋轉-30度": "順時針旋轉負三十度",
                    "翻轉-180度": "翻轉負一百八十度", "角度-30度": "角度負三十度", "緯度-23.5度": "緯度負二十三點五度", "今天-5度": "今天負五度",
                    "約-5度": "約負五度", "相位-90度": "相位負九十度", "零下-5度": "零下負五度", "降到-5度": "降到負五度",
                    "溫度-5~-3度": "溫度負五到負三度", "-5~-3": "負五到負三", "3~-5": "三到負五", "-5到-3度": "負五到負三度",
                    "向左-45度": "向左-四十五度", "向右-30度": "向右-三十度", "左轉-90度": "左轉-九十度", "右轉-90度": "右轉-九十度",
                    "偏左-5度": "偏左-五度"})

    def test_joined_orders_and_both_twos_of_a_name(self):
        self.check({"2、3次方": "二、三次方", "2、3次函數": "二、三次函數", "2、3次方程式": "二、三次方程式", "2、3次": "兩、三次",
                    "2、3年": "兩、三年", "2元2次": "二元二次", "2元2次方程式": "二元二次方程式", "3元2次": "三元二次",
                    "2元4次": "二元四次", "2元1次": "二元一次", "花了2元": "花了兩元"})

    def test_fold_words_and_counted_rooms_are_not_said_digit_by_digit(self):
        self.check({"12折線圖": "十二折線圖", "畫了12折線圖": "畫了十二折線圖", "24折紙": "二十四折紙", "36折頁": "三十六折頁",
                    "45折射": "四十五折射", "第11折": "第十一折", "共85折價券": "共八十五折價券", "共有120教室": "共有一百二十教室",
                    "打75折": "打七五折", "全館79折": "全館七九折", "打95折優惠": "打九五折優惠", "買1送1再打88折": "買一送一再打八八折",
                    "在205教室上課": "在二零五教室上課", "1樓101教室": "一樓一零一教室", "1001號房": "一零零一號房"})

    def test_a_name_next_to_a_count_word_is_still_checked(self):
        """元旦, 級距 and 位 are not 二次元, 二年級 or 民國二年."""
        self.check({"連2次元旦": "連兩次元旦", "每2年級距": "每兩年級距", "民國2位總統": "民國兩位總統", "民國2年": "民國二年",
                    "2次元": "二次元", "2年級": "二年級"})

    def test_le_guo_and_gong_do_not_always_make_a_count(self):
        self.check({"到了2年級": "到了二年級", "教過2年級": "教過二年級", "學過2次函數": "學過二次函數", "除了2年級以外": "除了二年級以外",
                    "為了2年級的學生": "為了二年級的學生", "除了2次函數之外": "除了二次函數之外", "為了2次函數": "為了二次函數",
                    "上過2年級": "上過二年級", "讀了2年級": "讀了二年級", "解過2元1次方程式": "解過二元一次方程式",
                    "考了2次方程式測驗": "考了兩次方程式測驗", "做了2次公式練習": "做了兩次公式練習", "做了2次方程式": "做了兩次方程式",
                    "共2項分配工作": "共兩項分配工作", "隔了2代": "隔了兩代", "考了2次": "考了兩次", "過了2年": "過了兩年",
                    "被感染2次": "被感染兩次", "共2次": "共兩次", "超過2次": "超過兩次"})

    def test_generations_of_a_product(self):
        self.check({"AirPods 2代": "AirPods 二代", "Switch 2代": "Switch 二代", "2代機": "二代機", "2代店": "二代店",
                    "祖孫2代": "祖孫兩代", "上下2代": "上下兩代", "相差2代": "相差兩代", "父子2代": "父子兩代",
                    "2代之間": "兩代之間", "這2代的差別": "這兩代的差別", "2代人": "兩代人", "前2代": "前兩代"})

    def test_numbers_to_dial_are_said_digit_by_digit(self):
        """B4 review: 撥 110 came out as 一百一十 and 撥 1995 as 一千九百九十五 (the coach skills' help lines)."""
        self.check({"撥 110": "撥 一一零", "撥 1995": "撥 一九九五", "撥打 119": "撥打 一一九", "110、119": "一一零、一一九",
                    "撥 1925 或 113": "撥 一九二五 或 一一三", "1980 張老師": "一九八零 張老師", "安心專線 1925": "安心專線 一九二五",
                    "(02)2345-6789": "零二 二三四五 六七八九", "手機 0912 345 678": "手機 零九一二 三四五 六七八",
                    "0912-345-678": "零九一二 三四五 六七八", "統編 12345678": "統編 一二三四五六七八"})

    def test_a_help_line_number_used_as_an_amount_stays_an_amount(self):
        self.check({"110 元": "一百一十 元", "119 頁": "一百一十九 頁", "第 110 名": "第 一百一十 名", "共 110": "共 一百一十",
                    "民國 113 年": "民國 一百一十三 年", "電話 100 通": "電話 一百 通", "165 公分": "一百六十五 公分"})

    def test_month_and_day_need_a_date_word(self):
        self.check({"12/25 聖誕節": "十二月二十五日 聖誕節", "1/2 開會": "一月二日 開會", "週五 1/2": "週五 一月二日",
                    "12/25 14:30": "十二月二十五日 十四點三十分", "截止日期：1/15": "截止日期：一月十五日", "10/3（六）": "十月三日（六）",
                    "1/3 的人": "三分之一 的人", "3/4": "四分之三", "1/2": "二分之一", "降到 1/2": "降到 二分之一",
                    "print(1/2)": "print(二分之一)", "24/7": "二十四/七"})

    def test_big_money_science_minus_and_percent_to_percent(self):
        self.check({"$3.5M": "三百五十萬元", "$2K": "兩千元", "NT$1.2 億": "新臺幣一點二億元", "$30": "三十元", "US$5": "五美元",
                    "1e-5": "十的負五次方", "3.2e8": "三點二乘十的八次方",
                    "-3 分": "負三 分", "−3": "負三", "-0.5": "負零點五", "-5°C": "攝氏零下五度", "−5℃": "攝氏零下五度",
                    "3 - 5": "三 - 五", "- 3 個": "- 三 個",
                    "10%～20%": "百分之十到百分之二十", "10% ~ 20%": "百分之十到百分之二十", "10-20%": "百分之十到二十",
                    "3-5 個": "三到五 個", "2026–2027": "二零二六到二零二七", "比數 21:19": "比數 二十一比十九"})

    def test_a_room_after_a_word_that_only_ends_like_a_count_word(self):
        """Independent review of 2027-01-02: 預約, 到達 and 預計 end in 約, 達 and 計, and the room became an amount."""
        self.check({"請預約301教室": "請預約三零一教室", "請在9點前到達301教室": "請在九點前到達三零一教室", "抵達205教室": "抵達二零五教室",
                    "靠近205教室": "靠近二零五教室", "預計205教室上課": "預計二零五教室上課", "統計301教室": "統計三零一教室",
                    "直達1205號房": "直達一二零五號房", "設計205教室的海報": "設計二零五教室的海報",
                    "共有120教室": "共有一百二十教室", "約120教室": "約一百二十教室", "總計85教室": "總計八十五教室", "多達300教室": "多達三百教室",
                    "教室205": "教室二零五", "教室205在2樓": "教室二零五在二樓", "會議室301開會": "會議室三零一開會", "教室200間": "教室兩百間"})

    def test_a_cold_reading_keeps_its_minus(self):
        """Same review: after the hyphen rule for 臺北-25度, these everyday sentences lost their minus."""
        self.check({"冷凍庫維持-18度": "冷凍庫維持負十八度", "山上-3度": "山上負三度", "室外-5度，室內20度": "室外負五度，室內二十度",
                    "外面-10度": "外面負十度", "體感-3度": "體感負三度", "溫度計顯示-7度": "溫度計顯示負七度", "溫差達-8度": "溫差達負八度",
                    "合歡山-2度，玉山-5度": "合歡山負二度，玉山負五度", "溫度從-5度升到-2度": "溫度從負五度升到負二度",
                    "冰箱-4度": "冰箱負四度", "是-5度": "是負五度", "視角-15度~15度": "視角負十五度到十五度",
                    "臺北-25度": "臺北-二十五度", "向左-45度": "向左-四十五度", "偏左-5度": "偏左-五度"})

    def test_degrees_taken_away_are_not_a_range(self):
        self.check({"180度-60度=120度": "一百八十度減六十度=一百二十度", "90度-45度=45度": "九十度減四十五度=四十五度",
                    "360度-120度": "三百六十度減一百二十度", "180度-50度-60度=70度": "一百八十度減五十度減六十度=七十度",
                    "180度-60度等於120度": "一百八十度減六十度等於一百二十度",
                    "20度-25度": "二十度到二十五度", "10度-10度": "十度到十度", "180度-50度-60度": "一百八十度-五十度-六十度",
                    "3-5度-8度": "三到五度-八度"})

    def test_ranges_with_a_minus_or_in_celsius(self):
        self.check({"氣溫-5度~-3度": "氣溫負五度到負三度", "-5度~5度": "負五度到五度", "氣溫-5度-3度": "氣溫負五度到三度",
                    "-10度--5度": "負十度到負五度", "今天氣溫-2度~5度": "今天氣溫負二度到五度",
                    "20-25°C": "攝氏二十到二十五度", "20~25°C": "攝氏二十到二十五度", "20°C-25°C": "攝氏二十到二十五度",
                    "20℃到25℃": "攝氏二十到二十五度", "-5~-3°C": "攝氏零下五到零下三度", "-5°C~3°C": "攝氏零下五到三度",
                    "冷藏2-8°C保存": "冷藏攝氏二到八度保存", "25°C": "攝氏二十五度", "體溫37.5°C": "體溫攝氏三十七點五度"})

    def test_minus_in_algebra_values_and_rates(self):
        self.check({"y=2x-3": "y=二x減三", "2x-3=-5": "二x減三=負五", "x-3=5": "x減三=五", "2n-1": "二n減一",
                    "答案是-3": "答案是負三", "結果為-2.5": "結果為負二點五", "10的-2次方": "十的負二次方",
                    "成長率-2%": "成長率負百分之二", "跌幅-10%": "跌幅負百分之十", "餘額-200元": "餘額負兩百元", "x>-2": "x>負二",
                    "x<-5": "x<負五", "成長10-20%": "成長百分之十到二十",
                    "GPT-4": "GPT四", "A-5 教室": "A-五 教室", "10k-20k": "十k二十k", "2x-4x 變焦": "二x四x 變焦"})

    def test_a_name_after_guo_and_a_product_generation(self):
        self.check({"做過2次函數的題目": "做過二次函數的題目", "考過2次函數": "考過二次函數", "寫過2次函數": "寫過二次函數",
                    "考過2次函數測驗": "考過兩次函數測驗", "做過2次方程式練習": "做過兩次方程式練習", "超過2次": "超過兩次", "考過2次": "考過兩次",
                    "這是2代產品": "這是二代產品", "2代處理器": "二代處理器", "2代人": "兩代人", "祖孫2代": "祖孫兩代"})

    def test_a_falling_temperature_is_a_range_and_a_sum_is_written_as_one(self):
        """Second look 2027-01-02: the larger amount first was always read as a subtraction."""
        self.check({"氣溫從30度-25度": "氣溫從三十度到二十五度", "體溫從39度-37度": "體溫從三十九度到三十七度",
                    "40度-35度的熱水": "四十度到三十五度的熱水", "降溫30度-20度": "降溫三十度到二十度", "由30度-20度": "由三十度到二十度",
                    "從25度-18度": "從二十五度到十八度", "體溫37度-36度": "體溫三十七度到三十六度", "100度-0度": "一百度到零度",
                    "烤箱200度-180度烤十分鐘": "烤箱兩百度到一百八十度烤十分鐘", "熔點1500度-1400度": "熔點一千五百度到一千四百度",
                    # written as a sum: an = beside it, a word that asks for one, an angle in the sentence, or a bare angle over 100
                    "求90度-45度": "求九十度減四十五度", "計算90度-30度": "計算九十度減三十度", "答案等於90度-30度": "答案等於九十度減三十度",
                    "內角180度-60度": "內角一百八十度減六十度", "補角是180度-70度": "補角是一百八十度減七十度",
                    "360度-120度": "三百六十度減一百二十度", "30度-25度=5度": "三十度減二十五度=五度"})

    def test_three_celsius_readings_are_a_list_without_a_minus(self):
        self.check({"20°C-25°C-30°C": "攝氏二十度-攝氏二十五度-攝氏三十度", "10℃-20℃-30℃": "攝氏十度-攝氏二十度-攝氏三十度",
                    "15°C-20°C-25°C-30°C": "攝氏十五度-攝氏二十度-攝氏二十五度-攝氏三十度",
                    "20-25°C-30°C": "攝氏二十到二十五度-攝氏三十度", "-5°C-0°C-5°C": "攝氏零下五度-攝氏零度-攝氏五度",
                    "20°C-25°C": "攝氏二十到二十五度", "溫度-5°C": "溫度攝氏零下五度", "溫度-5~-3°C": "溫度攝氏零下五到零下三度",
                    "冷藏2-8°C，冷凍-18°C": "冷藏攝氏二到八度，冷凍攝氏零下十八度"})

    def test_rooms_counted_sized_and_listed(self):
        self.check({"全校接近200教室": "全校接近兩百教室", "接近300教室": "接近三百教室",
                    "教室1500平方公尺": "教室一千五百平方公尺", "教室120坪": "教室一百二十坪", "教室1000瓦冷氣": "教室一千瓦冷氣",
                    "教室305、306": "教室三零五、三零六", "教室305到308": "教室三零五到三零八", "會議室301及302": "會議室三零一及三零二",
                    "病房501、502": "病房五零一、五零二", "教室305、306、307": "教室三零五、三零六、三零七",
                    "教室301、302共2間": "教室三零一、三零二共兩間", "教室305到20人": "教室三零五到二十人",
                    "走近301教室": "走近三零一教室", "靠近205教室的樓梯": "靠近二零五教室的樓梯", "教室205": "教室二零五",
                    "教室100間": "教室一百間"})

    def test_generations_of_a_product_that_are_counted(self):
        self.check({"這2代產品都賣得好": "這兩代產品都賣得好", "前2代產品": "前兩代產品", "連續2代產品": "連續兩代產品",
                    "近2代產品": "近兩代產品", "上2代產品": "上兩代產品", "相差2代版本": "相差兩代版本", "這2代主機": "這兩代主機",
                    "這是2代產品": "這是二代產品", "2代產品上市": "二代產品上市", "目前2代產品已上市": "目前二代產品已上市",
                    "最近2代產品上市": "最近二代產品上市", "晚上2代產品開賣": "晚上二代產品開賣", "第2代產品": "第二代產品",
                    "這2代健保": "這二代健保", "1、2代產品": "一、二代產品"})

    def test_a_seat_a_class_or_a_model_is_not_algebra(self):
        self.check({"座位12a-14b": "座位十二a到十四b", "第2a-2c題": "第二a到二c題", "3b-2教室": "三b-二教室", "6a-2班": "六a-二班",
                    "型號x-100": "型號x一零零", "z-1系列": "z-一系列", "型號3a-200": "型號三a二零零",
                    "2x-3": "二x減三", "x-3=5": "x減三=五", "2a-3b": "二a減三b", "第n-1項": "第n減一項", "n-1項": "n減一項"})

    def test_a_variable_before_a_question_a_page_or_a_floor_is_still_a_sum(self):
        """Third look 2027-01-02: 題, 頁, 號, 樓, 排, 區, 版 and 型 after a sum made its minus a label's hyphen."""
        self.check({"還剩n-1題": "還剩n減一題", "第n-1頁": "第n減一頁", "第n-1排": "第n減一排", "第n-1號": "第n減一號", "第n-1樓": "第n減一樓",
                    "答對n-2題": "答對n減兩題", "y=2x-3型的函數": "y=二x減三型的函數", "在x-3區間內": "在x減三區間內",
                    "若x-3座標為正": "若x減三座標為正", "n-1排列": "n減一排列", "共x-2排座位": "共x減二排座位",
                    "設樓高為x-3樓": "設樓高為x減三樓", "因式分解x-4題": "因式分解x減四題", "函數x-2版本": "函數x減二版本",
                    "2x-3題": "二x減三題", "y=3a-2型": "y=三a減二型", "5b-2區間": "五b減二區間",
                    # a letter that numbers things, or a class, a room, a series after a variable: labels as before
                    "2b-3題": "二b-三題", "4c-2樓": "四c-二樓", "12a-3排": "十二a-三排", "5b-2區": "五b-二區", "x-3a班": "x三a班",
                    "z-1系列": "z-一系列", "6a-2班": "六a-二班", "型號x-100": "型號x一零零", "座位：12a-14b": "座位：十二a到十四b"})

    def test_a_room_before_a_word_that_only_begins_like_a_size(self):
        self.check({"教室305席次表": "教室三零五席次表", "教室305瓦斯外洩": "教室三零五瓦斯外洩", "教室305坪數很大": "教室三零五坪數很大",
                    "教室305立方體模型": "教室三零五立方體模型", "教室305平方": "教室三零五平方",
                    "教室1500平方公尺": "教室一千五百平方公尺", "教室120坪": "教室一百二十坪", "教室1000瓦冷氣": "教室一千瓦冷氣",
                    "教室300席": "教室三百席", "教室120盞燈": "教室一百二十盞燈", "教室500立方公尺": "教室五百立方公尺", "教室305千瓦": "教室三百零五千瓦"})

    def test_rooms_listed_before_the_word_in_a_span_and_walked_up_to(self):
        self.check({"305、306教室": "三零五、三零六教室", "305和306教室": "三零五和三零六教室", "301、302、303教室": "三零一、三零二、三零三教室",
                    "教室1205、305": "教室一二零五、三零五", "教室305-308": "教室三零五到三零八", "教室305~308": "教室三零五到三零八",
                    "走到接近305教室的地方": "走到接近三零五教室的地方", "請接近205教室": "請接近二零五教室",
                    # counts as before
                    "全校接近200教室": "全校接近兩百教室", "接近120教室": "接近一百二十教室", "共有120、130教室": "共有一百二十、一百三十教室",
                    "教室305-308人": "教室三百零五到三百零八人", "教室305到2026年": "教室三零五到二零二六年"})

    def test_a_word_that_only_ends_like_a_sum_and_a_result_after_it(self):
        self.check({"冷氣要求28度-26度": "冷氣要求二十八度到二十六度", "打算30度-20度出門": "打算三十度到二十度出門",
                    "90度-30度是60度": "九十度減三十度是六十度", "90度-45度為45度": "九十度減四十五度為四十五度",
                    "酒精度數58度-38度": "酒精度數五十八度到三十八度", "近視度數500度-300度": "近視度數五百度到三百度",
                    "求90度-45度": "求九十度減四十五度", "請計算90度-45度": "請計算九十度減四十五度", "算90度-30度": "算九十度減三十度",
                    "度數180度-90度": "度數一百八十度減九十度", "100度-0度": "一百度到零度"})

    def test_a_town_whose_name_ends_in_shan_is_a_label(self):
        self.check({"臺北-25度、松山-26度": "臺北-二十五度、松山-二十六度", "龜山-20度，林口-18度": "龜山-二十度，林口-十八度",
                    "岡山-30度": "岡山-三十度", "松山區-26度": "松山區-二十六度",
                    "合歡山-2度，玉山-5度": "合歡山負二度，玉山負五度", "山上-3度": "山上負三度", "山區-3度": "山區負三度",
                    "陽明山-1度": "陽明山負一度"})

    def test_what_must_not_change(self):
        for text in ("沒有數字的句子。", "百分之五點一", "看 https://a.example.com/v2/3 就好", "寄到 a1b2@example.com",
                     "[:ㄅ3] 這個音", "<break time=2s> 停一下", "SRT 檔，共三段", ""):
            with self.subTest(text=text):
                self.assertEqual(st.spoken_numbers(text), text)
        self.assertEqual(st.spoken_numbers("第 12 頁，共 250 頁"), "第 十二 頁，共 兩百五十 頁")   # punctuation is kept as written

    def test_no_digit_survives_ordinary_text_and_the_count(self):
        text = "2027/01/05 14:30，成長 5.1%，花了 NT$1,200，3/4 的人用 GPT-4 做了 2 次。"
        said = st.spoken_numbers(text)
        self.assertNotRegex(said, r"\d")
        self.assertEqual(st.count_changes(text, said), 7)
        self.assertEqual(st.count_changes("沒有", "沒有"), 0)


class ComparedInBothScripts(unittest.TestCase):
    """media-asset-kit's breezyvoice_tts.py spells a transcript in traditional characters before these rules read it."""
    SCRIPT = Path(__file__).resolve().parents[3] / "media-asset-kit" / "scripts" / "breezyvoice_tts.py"

    def setUp(self):
        if not self.SCRIPT.is_file():
            self.skipTest("media-asset-kit is not installed beside this skill")
        import importlib.util
        spec = importlib.util.spec_from_file_location("_spoken_text_breezyvoice", self.SCRIPT)
        self.bv = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.bv)

    def test_the_words_the_rules_look_at_read_alike_in_simplified_characters(self):
        for traditional, simplified in (("裡面-5度", "里面-5度"), ("跑了2公里", "跑了2公里"), ("鄰里有2個人", "邻里有2个人"), ("走了3公里面前有2個人", "走了3公里面前有2个人"),
                                        ("遠視度數500度-300度", "远视度数500度-300度"), ("濃度90度-30度", "浓度90度-30度"), ("還剩n-1題", "还剩n-1题"),
                                        ("徵求90度-45度", "征求90度-45度"), ("懇求90度-45度", "恳求90度-45度"), ("訴求90度-45度", "诉求90度-45度")):
            with self.subTest(traditional):
                self.assertEqual(self.bv.comparable(traditional), self.bv.comparable(simplified))
        self.assertEqual(self.bv.comparable("裡面-5度"), "裡面負五度")
        self.assertEqual(self.bv.comparable("跑了2公里"), self.bv.comparable("跑了兩公里"))
        self.assertIn("公里", self.bv.comparable("跑了2公里面不改色"))
        self.assertIn("鄰里", self.bv.comparable("邻里面积"))


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_TESTS_TEST_SPOKEN_TEXT_PY_82EC4BF1B0

# voice-reply/scripts/tests/test_verify_voice_delivery.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-reply/scripts/tests/test_verify_voice_delivery.py")"
cat > "{{SYNC_ROOT}}/skills/voice-reply/scripts/tests/test_verify_voice_delivery.py" <<'AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_TESTS_TEST_VERIFY_VOICE_DELIVERY_PY_CDEFAF575F'
"""Offline tests for verify_voice_delivery.py: synthetic audio only, no STT or TTS service is called.

Run: python-tools-python -m unittest discover -s <voice-reply>/scripts/tests -p 'test_verify*'
"""
import importlib.util
import sys
import tempfile
import unittest
import wave
from pathlib import Path

try:
    import numpy as np
except ModuleNotFoundError:  # macOS's own /usr/bin/python3 has no numpy: skip, do not break the whole run
    raise unittest.SkipTest("numpy is not installed here: run these with python-tools-python")

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("vvd", HERE.parent / "verify_voice_delivery.py")
vvd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vvd)
SR = 16000
rng = np.random.default_rng(7)


def speech(seconds):
    """Noise shaped like syllables: unique enough for waveform matching."""
    n = int(seconds * SR)
    env = 0.5 + 0.5 * np.sin(np.linspace(0, seconds * 2 * np.pi * 4, n)) ** 2
    return rng.standard_normal(n) * 0.2 * env


def silence(seconds):
    return rng.standard_normal(int(seconds * SR)) * 1e-4


def write(path, x):
    y = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(y.tobytes())
    return path


class EdgeChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def test_clean_line_passes(self):
        f = write(self.tmp / "clean.wav", np.r_[silence(0.05), speech(2.0), silence(0.2)])
        self.assertEqual(vvd.edge_faults(f), [])

    def test_neighbour_left_at_tail_is_caught(self):
        # the 2026-12 fault: sentence, pause, then half a syllable of the next sentence
        f = write(self.tmp / "tail.wav", np.r_[silence(0.05), speech(2.0), silence(0.3), speech(0.15), silence(0.03)])
        self.assertIn("stray speech at tail", vvd.edge_faults(f))

    def test_neighbour_left_at_head_is_caught(self):
        f = write(self.tmp / "head.wav", np.r_[speech(0.1), silence(0.3), speech(2.0), silence(0.2)])
        faults = vvd.edge_faults(f)
        self.assertIn("stray speech at head", faults)
        self.assertIn("starts mid-sound", faults)


class Placement(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.line = speech(1.5)
        write(self.tmp / "line.wav", np.r_[silence(0.05), self.line, silence(0.1)])

    def run_main(self, media, start):
        return vvd.main(["--media", str(media), "--line", f"{self.tmp / 'line.wav'}@{start}"])

    def test_line_once_at_its_slot_passes(self):
        media = write(self.tmp / "once.wav", np.r_[silence(1.0), silence(0.05), self.line, silence(0.1), silence(2.0)])
        self.assertEqual(self.run_main(media, 1.0), 0)

    def test_line_heard_twice_fails(self):
        clip = np.r_[silence(0.05), self.line, silence(0.1)]
        media = write(self.tmp / "twice.wav", np.r_[silence(1.0), clip, silence(1.0), clip, silence(0.5)])
        self.assertEqual(self.run_main(media, 1.0), 1)

    def test_line_at_wrong_time_fails(self):
        media = write(self.tmp / "late.wav", np.r_[silence(3.0), silence(0.05), self.line, silence(0.5)])
        self.assertEqual(self.run_main(media, 1.0), 1)


class TranscriptHelpers(unittest.TestCase):
    def test_homophone_excused_only_at_its_spot(self):
        # regression: a global replace of 進→敬 once turned a correct 一進房間 into a false difference
        want, got = vvd.norm("一進房間，敬我們。"), vvd.norm("一進房間，進我們。")
        ops = [op for op in __import__("difflib").SequenceMatcher(None, want, got, autojunk=False).get_opcodes() if op[0] != "equal"]
        self.assertEqual(len(ops), 1)
        tag, i1, i2, j1, j2 = ops[0]
        self.assertTrue(vvd.excused(want, got, i1, i2, j1, j2, {("進", "敬")}))
        self.assertFalse(vvd.excused(want, got, i1, i2, j1, j2, {("他們", "她們")}))

    def test_pair_excuses_a_diff_inside_a_longer_word(self):
        want, got = vvd.norm("她們長大"), vvd.norm("他們長大")
        self.assertTrue(vvd.excused(want, got, 0, 1, 0, 1, {("他們", "她們")}))

    def test_digits_become_chinese(self):
        self.assertEqual(vvd.norm("下午4點"), "下午四點")

    def test_numbers_read_as_said(self):
        # regression: 10 was turned digit by digit into 一〇 and failed against the script's 十
        self.assertEqual(vvd.norm("10秒"), "十秒")
        self.assertEqual(vvd.norm("24號、105人、3、2、1"), "二十四號一百零五人三二一")

    def test_decimals_and_percent_read_as_spoken(self):
        self.assertEqual(vvd.norm("只有 0.64 MB，小了 76%"), vvd.norm("只有零點六四MB，小了百分之七十六"))
        self.assertEqual(vvd.norm("花 1.57 秒"), vvd.norm("花一點五七秒"))
        self.assertEqual(vvd.norm("H.264"), "H二百六十四")
        self.assertEqual(vvd.norm("二〇二六"), vvd.norm("二零二六"))


def compare(lines, heard, pairs=frozenset(), exempt=True):
    """Step 3 on typed-in text: (number of differences, number of excused fillers)."""
    diffs, fillers, _ = vvd.compare("\n".join(lines), heard, set(pairs), exempt)
    return len(diffs), len(fillers)


class FillerExemption(unittest.TestCase):
    """2026-12-19: local STT drops, adds or rewrites sentence particles; --same-sound cannot excuse a
    dropped one, so a speaker who says 呢 or 哦 never reached PASS."""

    def test_end_particle_dropped_is_a_filler(self):
        self.assertEqual(compare(["其實十分鐘就夠了呢。"], "其實十分鐘就夠了"), (0, 1))

    def test_strict_mode_counts_it(self):
        self.assertEqual(compare(["其實十分鐘就夠了呢。"], "其實十分鐘就夠了", exempt=False), (1, 0))

    def test_opening_filler_dropped_is_a_filler(self):
        self.assertEqual(compare(["嗯，今天想聊一個小習慣。"], "今天想聊一個小習慣"), (0, 1))

    def test_line_break_is_a_clause_edge(self):
        # no punctuation at the end of the first line: the line break still closes the clause
        self.assertEqual(compare(["夠了呢", "所以先開始吧"], "夠了所以先開始吧"), (0, 1))

    def test_particle_written_as_another_particle_is_a_filler(self):
        # WhisperX on a synthetic voice: 啦 -> 了 and 欸 -> 哎, joined into one replace across a comma
        self.assertEqual(compare(["我也不相信啦。", "欸，真的有差。"], "我也不相信了哎真的有差"), (0, 1))

    def test_extra_filler_heard_is_a_filler(self):
        self.assertEqual(compare(["後來試了三個禮拜。"], "後來嗯試了三個禮拜"), (0, 1))

    def test_dropped_content_word_stays_a_difference(self):
        # the real fault next to a filler: 不 missing flips the meaning, 啦 heard as 了 is only STT
        self.assertEqual(compare(["我一開始也不相信啦。"], "我一開始也相信了"), (1, 1))

    def test_particle_inside_a_word_stays(self):
        self.assertEqual(compare(["你幹嘛那麼緊張。"], "你幹那麼緊張"), (1, 0))

    def test_ye_opening_a_word_stays(self):
        # 耶 only counts as a closing particle: 耶誕 losing 耶 is a real difference
        self.assertEqual(compare(["耶誕節快樂。"], "誕節快樂"), (1, 0))

    def test_question_particle_ma_stays(self):
        self.assertEqual(compare(["你知道嗎，其實很簡單。"], "你知道其實很簡單"), (1, 0))

    def test_particle_inside_a_clause_stays(self):
        self.assertEqual(compare(["大家好啊我是主持人。"], "大家好我是主持人"), (1, 0))

    def test_span_with_content_stays(self):
        self.assertEqual(compare(["這是真的呢。"], "這是真"), (1, 0))

    def test_particle_heard_as_question_stays(self):
        self.assertEqual(compare(["夠了呢。"], "夠了嗎"), (1, 0))

    def test_content_heard_as_particle_stays(self):
        self.assertEqual(compare(["我們都很好。"], "我們都很了"), (1, 0))

    def test_edges_survive_numbers_and_percent(self):
        self.assertIsNotNone(vvd.clause_edges("倒數3、2、1，成長了76%呢。"))
        self.assertEqual(compare(["倒數3、2、1，成長了76%呢。"], "倒數三二一成長了百分之七十六"), (0, 1))

    def test_zhong_variant_is_the_same_word(self):
        # STT writes 十分鍾 for every 十分鐘: a sure CHECK before this fold
        self.assertEqual(compare(["只要十分鐘就夠了。"], "只要十分鍾就夠了"), (0, 0))

    def test_homophone_pair_still_works_next_to_fillers(self):
        self.assertEqual(compare(["後來試了三個禮拜啦。"], "後來是了三個禮拜了", {("是", "試")}), (0, 1))


class HallucinationList(unittest.TestCase):
    """STT invents these lines over music. The heard text has its punctuation and spaces dropped by norm()
    before the list is checked, so an entry with a dot (Amara.org) never matched before 2026-12-19."""

    def test_amara_line_is_removed(self):
        diffs, _, ignored = vvd.compare("今天天氣很好。", "今天天氣很好。字幕由Amara.org社群提供", set())
        self.assertEqual((diffs, ignored), ([], ["字幕由Amara.org社群提供"]))

    def test_amara_line_with_spaces_is_removed(self):
        diffs, _, ignored = vvd.compare("今天天氣很好。", "今天天氣很好 字幕由 Amara.org 社群提供", set())
        self.assertEqual((diffs, ignored), ([], ["字幕由Amara.org社群提供"]))

    def test_every_entry_is_removed(self):
        for h in vvd.HALLUCINATIONS:
            with self.subTest(h=h):
                diffs, _, ignored = vvd.compare("今天天氣很好。", "今天天氣很好。" + h, set())
                self.assertEqual((diffs, ignored), ([], [h]))

    def test_script_text_is_not_removed(self):
        # a line that only shares words with an entry is still compared
        diffs, _, ignored = vvd.compare("謝謝大家。", "謝謝", set())
        self.assertEqual((len(diffs), ignored), (1, []))


class ReadingTable(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def test_missing_table_gives_no_rows(self):
        self.assertEqual(vvd.reading_table(self.tmp / "none.md"), [])

    def test_placeholder_row_is_ignored_and_real_row_read(self):
        t = self.tmp / "t.md"
        t.write_text("## 本機紀錄\n\n| 原稿字詞 | 送給引擎的寫法 | 引擎 |\n| :-- | :-- | :-- |\n| （還沒有） | | |\n"
                     "| 姊妹 | 姐妹 | Ming 克隆 |\n\n## 其他團隊的紀錄\n\n| 嚶 | 英 | 影片未說明 |\n", encoding="utf-8")
        self.assertEqual(vvd.reading_table(t), [("姊妹", "姐妹", "Ming 克隆")])

    def test_result_line_reports_fillers(self):
        import contextlib
        import io
        script = self.tmp / "s.txt"
        script.write_text("沒有要念的字。\n", encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = vvd.main(["--script", str(script), "--table", str(self.tmp / "none.md")])
        self.assertEqual(code, 0)
        self.assertEqual(out.getvalue().strip().splitlines()[-1], "RESULT PASS listen=0 diffs=0 fillers=0")

    def test_nothing_to_check_is_a_usage_error(self):
        with self.assertRaises(SystemExit) as e:
            vvd.main([])
        self.assertEqual(e.exception.code, 2)


class HyperframesNaming(unittest.TestCase):
    """T7-3: code-animation-video names its voice clips el-...-voice; they used to be skipped without a word."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.line = speech(1.5)
        write(self.tmp / "line.wav", np.r_[silence(0.05), self.line, silence(0.1)])
        self.media = write(self.tmp / "final.wav", np.r_[silence(1.0), silence(0.05), self.line, silence(0.1), silence(2.0)])

    def page(self, *ids):
        tags = "".join(f'<audio id="{i}" src="line.wav" data-start="1.0" data-duration="1.65"></audio>' for i in ids)
        (self.tmp / "index.html").write_text(f"<html><body>{tags}<audio id=\"bgm\" src=\"bgm.mp3\" data-start=\"0\"></audio></body></html>",
                                             encoding="utf-8")

    def run_main(self, *extra):
        import contextlib
        import io
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = vvd.main(["--media", str(self.media), "--hyperframes", str(self.tmp), *extra])
        return code, out.getvalue()

    def test_both_namings_are_measured_by_default(self):
        for ident in ("vo-01", "el-01-intro-voice"):
            with self.subTest(ident=ident):
                self.page(ident)
                code, out = self.run_main()
                self.assertEqual(code, 0, out)
                self.assertIn("1) heads and tails of each line", out)
                self.assertIn("01 line.wav: ok", out)
                self.assertIn("2) each line once, at its start time", out)
                self.assertEqual(out.strip().splitlines()[-1], "RESULT PASS listen=0 diffs=0 fillers=0")

    def test_no_voice_clip_is_reported_and_fails(self):
        for ids, extra in (((), ()), (("narration-1",), ()), (("el-01-intro-voice",), ("--audio-prefix", "vo-"))):
            with self.subTest(ids=ids, extra=extra):
                self.page(*ids)
                code, out = self.run_main(*extra)
                self.assertEqual(code, 1, out)
                self.assertIn("1) heads and tails of each line: NOT MEASURED", out)
                self.assertIn("2) each line once, at its start time: NOT MEASURED", out)
                self.assertIn("bgm", out)                        # says what it did find
                self.assertTrue(out.strip().splitlines()[-1].startswith("RESULT FAIL "))

    def test_an_explicit_prefix_still_works_and_other_audio_is_left_out(self):
        self.page("el-01-intro-voice", "sfx-1")
        lines, others = vvd.hyperframes_lines(self.tmp, None)
        self.assertEqual(len(lines), 1)
        self.assertEqual(others, ["sfx-1", "bgm"])
        self.assertEqual(len(vvd.hyperframes_lines(self.tmp, "el-0")[0]), 1)
        self.assertEqual(len(vvd.hyperframes_lines(self.tmp, "sfx")[0]), 1)


class PeakCeiling(unittest.TestCase):
    """T7-4: one ceiling, -1.5 dBTP, kept in delivery_limits.py."""

    def test_default_comes_from_the_shared_constant(self):
        self.assertEqual(vvd.TRUE_PEAK_MAX_DB, -1.5)
        tmp = Path(tempfile.mkdtemp())
        t = np.arange(SR * 3) / SR
        loud = write(tmp / "loud.wav", 0.89 * np.sin(2 * np.pi * 440 * t))     # about -1.0 dBFS: over the ceiling
        import contextlib
        import io
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = vvd.main(["--media", str(loud), "--loudness", "-4"])
        self.assertIn("(max -1.5)", out.getvalue())
        self.assertEqual(code, 1, out.getvalue())
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            vvd.main(["--media", str(loud), "--loudness", "-4", "--peak-max", "-0.5"])
        self.assertIn("(max -0.5)", out.getvalue())


class HumanSource(unittest.TestCase):
    """T9-3: a real recording checked against its proofread subtitles. STT output is injected; nothing is transcribed."""

    SUBS = "今天我們來聊聊怎麼整理筆記。\n先把想法寫下來，再慢慢分類。\n最後每週回頭看一次，把沒用的刪掉。\n這樣一年下來會很有感覺。\n"

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.media = write(self.tmp / "talk.wav", np.r_[silence(0.2), speech(2.0), silence(0.2)])
        self.script = self.tmp / "subs.txt"
        self.script.write_text(self.SUBS, encoding="utf-8")
        self.calls = []

    def run_main(self, heard, *extra, script=None):
        import contextlib
        import io
        from unittest import mock

        def fake(media, allow_cloud):
            self.calls.append(allow_cloud)
            return heard, "engine_used=fake-for-test"
        out = io.StringIO()
        with mock.patch.object(vvd, "transcribe", fake), contextlib.redirect_stdout(out):
            code = vvd.main(["--media", str(self.media), "--script", str(script or self.script), "--table", str(self.tmp / "none.md"), *extra])
        return code, out.getvalue()

    def heard(self, *swaps):
        text = self.SUBS.replace("\n", "")
        for a, b in swaps:
            self.assertIn(a, text)
            text = text.replace(a, b)
        return text

    def test_small_differences_pass_and_are_printed_as_notes(self):
        code, out = self.run_main(self.heard(("筆記", "筆跡")), "--human-source")      # 1 of 51 characters
        self.assertEqual(code, 0, out)
        self.assertIn("real recording", out)
        self.assertIn("replace: script", out)                 # still shown
        self.assertIn("ok: within 5%", out)
        self.assertIn("4) lines a person must hear: skipped", out)
        self.assertRegex(out.strip().splitlines()[-1], r"^RESULT PASS listen=0 diffs=1 fillers=0 diff_rate=\d\.\d%$")
        code, out = self.run_main(self.heard(("筆記", "筆跡")))                        # without the flag: as before
        self.assertEqual(code, 3, out)
        self.assertEqual(out.strip().splitlines()[-1], "RESULT CHECK listen=0 diffs=1 fillers=0")

    def test_identical_text_passes_with_zero_rate(self):
        code, out = self.run_main(self.heard(), "--human-source")
        self.assertEqual(code, 0, out)
        self.assertTrue(out.strip().endswith("diff_rate=0.0%"))
        self.assertEqual(self.calls, [False])                 # still local-only unless --allow-cloud

    def test_more_than_five_percent_is_check(self):
        heard = self.heard(("整理筆記", "整裡比較"), ("慢慢分類", "慢慢分內"), ("刪掉", "山道"))
        code, out = self.run_main(heard, "--human-source")
        self.assertEqual(code, 3, out)
        self.assertIn("CHECK: above 5%", out)
        self.assertRegex(out.strip().splitlines()[-1], r"^RESULT CHECK .* diff_rate=\d+\.\d%$")

    def test_hopeless_stt_is_unverified_not_check(self):
        code, out = self.run_main("完全是另外一段話跟字幕沒有任何關係也對不起來的內容而且還很長很長", "--human-source")
        self.assertEqual(code, 4, out)
        self.assertIn("UNVERIFIED: STT and the subtitles differ on", out)
        last = out.strip().splitlines()[-1]
        self.assertTrue(last.startswith("RESULT UNVERIFIED "), last)
        self.assertIn("reason=STT and the subtitles differ", last)

    def test_declared_dialect_is_unverified_whatever_the_rate(self):
        for heard in (self.heard(), self.heard(("整理筆記", "整裡比較"), ("刪掉", "山道"))):
            with self.subTest(heard=heard[:12]):
                code, out = self.run_main(heard, "--human-source", "--stt-unreliable", "河南口音，夾方言詞")
                self.assertEqual(code, 4, out)
                self.assertIn("difference rate", out)         # the number is still shown
                last = out.strip().splitlines()[-1]
                self.assertTrue(last.startswith("RESULT UNVERIFIED "), last)
                self.assertIn("reason=STT declared unreliable for this recording: 河南口音，夾方言詞", last)
                self.assertNotIn("RESULT PASS", out)
                self.assertNotIn("RESULT CHECK", out)

    def test_a_failed_check_still_wins_over_unverified(self):
        code, out = self.run_main(self.heard(), "--human-source", "--stt-unreliable", "方言", "--loudness", "-60")
        self.assertEqual(code, 1, out)
        self.assertTrue(out.strip().splitlines()[-1].startswith("RESULT FAIL "))

    def test_srt_subtitles_are_read_without_numbers_and_time_lines(self):
        srt = self.tmp / "subs.srt"
        rows = [l for l in self.SUBS.splitlines() if l]
        srt.write_text("".join(f"{n}\n00:00:0{n},000 --> 00:00:0{n + 1},000\n{row}\n\n" for n, row in enumerate(rows, 1)), encoding="utf-8")
        self.assertEqual(vvd.script_lines(srt), rows)
        code, out = self.run_main(self.heard(), "--human-source", script=srt)
        self.assertEqual(code, 0, out)

    def test_help_prints_and_states_the_thresholds(self):
        import contextlib
        import io
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit) as e:
            vvd.main(["--help"])
        self.assertEqual(e.exception.code, 0)
        for needle in ("--human-source", "PASS up to 5%", "CHECK up to 30%", "UNVERIFIED", "--stt-unreliable REASON",
                       "4 UNVERIFIED", 'reads "el-...-voice"', "default -1.5"):
            self.assertIn(needle, out.getvalue())

    def test_flags_that_do_not_go_together_are_usage_errors(self):
        for extra in (("--stt-unreliable", "方言"), ("--human-source", "--engine", "ming"), ("--human-source", "--stt-unreliable", " ")):
            with self.subTest(extra=extra), self.assertRaises(SystemExit) as e:
                self.run_main(self.heard(), *extra)
            self.assertEqual(e.exception.code, 2)


class SttRoute(unittest.TestCase):
    def test_without_allow_cloud_route_stays_local(self):
        cmd = vvd.stt_command(Path("a.wav"), Path("a.srt"), False)
        self.assertIn("--local-only", cmd)
        self.assertNotIn("--engine", cmd)
        self.assertNotIn("--allow-cloud", cmd)

    def test_allow_cloud_leaves_the_engine_to_the_shared_route(self):
        cmd = vvd.stt_command(Path("a.wav"), Path("a.srt"), True)
        self.assertIn("--allow-cloud", cmd)
        self.assertNotIn("--engine", cmd)
        self.assertNotIn("--local-only", cmd)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_TESTS_TEST_VERIFY_VOICE_DELIVERY_PY_CDEFAF575F

# voice-reply/scripts/tests/test_voice_reply.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-reply/scripts/tests/test_voice_reply.py")"
cat > "{{SYNC_ROOT}}/skills/voice-reply/scripts/tests/test_voice_reply.py" <<'AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_TESTS_TEST_VOICE_REPLY_PY_2DC61B3BF1'
#!/usr/bin/env python3
"""Offline tests for voice_reply.py failure reasons and --no-fallback.

No test reaches a TTS service or spends credit: ElevenLabs is a fake SDK module
and every other engine is patched; players, say and engine runners are fake
processes that make no sound. Run with Python 3.9 or newer, stdin closed:

    python3 scripts/tests/test_voice_reply.py < /dev/null

Some tests start the command line itself and send it a real SIGINT; they also start
it with /usr/bin/python3 when that is older than 3.11 (asyncio.run handles SIGINT
differently there). test_verify_voice_delivery.py needs numpy.
"""

from __future__ import annotations

import argparse
import asyncio
import contextlib
import errno
import importlib.util
import io
import os
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time
import types
import unittest
from argparse import Namespace
from pathlib import Path
from unittest import mock


SCRIPTS_DIR = Path(__file__).resolve().parents[1]
SCRIPT = SCRIPTS_DIR / "voice_reply.py"
sys.path.insert(0, str(SCRIPTS_DIR))
os.environ.pop("FISH_API_KEY", None)  # run_cli hides the key file too: the Fish step reports fish-off
import voice_reply as vr  # noqa: E402
import drama3_local as d3  # noqa: E402
import fish_voice as fv  # noqa: E402


FAKE_KEY = "sk_fake_voice_reply_test_key_0000"
# Header set like the 2026-10-18 acceptance run: str(ApiError) is past 240
# characters before it reaches status_code and body.
HEADERS = {
    "date": "Sun, 18 Oct 2026 09:37:05 GMT",
    "server": "uvicorn",
    "content-length": "456",
    "content-type": "application/json",
    "vary": "Accept-Language",
    "access-control-allow-origin": "*",
    "access-control-allow-headers": "*",
    "access-control-allow-methods": "POST, PATCH, OPTIONS, DELETE, GET, PUT",
    "access-control-max-age": "600",
    "strict-transport-security": "max-age=31536000; includeSubDomains",
}
PAID_PLAN_MESSAGE = (
    "Free users cannot use library voices via the API. "
    "Please upgrade your subscription to use this voice."
)
BODY_402 = {
    "detail": {
        "type": "payment_required",
        "code": "paid_plan_required",
        "message": PAID_PLAN_MESSAGE,
        "request_id": "req_test",
        "param": None,
    }
}


class FakeApiError(Exception):
    """Same shape as elevenlabs.core.api_error.ApiError: str() starts with the headers."""

    def __init__(self, *, status_code=None, headers=None, body=None):
        self.status_code = status_code
        self.headers = headers
        self.body = body

    def __str__(self) -> str:
        return f"headers: {self.headers}, status_code: {self.status_code}, body: {self.body}"


def fake_sdk(exc: Exception) -> dict[str, types.ModuleType]:
    """sys.modules entries whose ElevenLabs client raises exc on convert()."""

    class Client:
        def __init__(self, api_key: str) -> None:
            self.text_to_speech = types.SimpleNamespace(convert=self.convert)

        def convert(self, **_kwargs):
            raise exc

    package = types.ModuleType("elevenlabs")
    client = types.ModuleType("elevenlabs.client")
    client.ElevenLabs = Client
    package.client = client
    return {"elevenlabs": package, "elevenlabs.client": client}


TAKES = tempfile.TemporaryDirectory(prefix="voice-reply-takes-")


def setUpModule() -> None:
    """Run in the background (`( python3 -m unittest ... ) &`, a scheduler), this process starts with
    SIGINT ignored, and every child it starts would inherit that: the Ctrl+C tests could not reach them.
    Put Python's own handler back for the run (a child then starts with SIGINT at its default)."""
    if signal.getsignal(signal.SIGINT) is signal.SIG_IGN:
        signal.signal(signal.SIGINT, signal.default_int_handler)
        SIGINT_WAS_IGNORED.append(True)
    vr.urllib.request.urlopen = no_network
    os.environ["AGENT_DATA_HOME"] = TAKES.name  # the notes about takes: never the ones of this machine


def tearDownModule() -> None:
    """Put SIGINT back to ignored for the test modules that run after this one in the same process.
    (Python 3.9 runs module cleanups only when a module defines tearDownModule, so this is done here.)"""
    if SIGINT_WAS_IGNORED:
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        SIGINT_WAS_IGNORED.clear()
    vr.urllib.request.urlopen = REAL_URLOPEN


SIGINT_WAS_IGNORED: list = []
REAL_URLOPEN = vr.urllib.request.urlopen


def no_network(*_args, **_kwargs):
    """A test that forgets to fake a cloud engine fails at once instead of sending its text there."""
    raise AssertionError("a test reached the network")


def real_binary(name: str) -> str | None:
    """A real program on PATH, not a shell-script stand-in a caller put first (those start with #!)."""
    found = shutil.which(name)
    if not found:
        return None
    with open(found, "rb") as handle:
        return None if handle.read(2) == b"#!" else found


def must_not_run(name: str):
    return mock.Mock(side_effect=AssertionError(f"{name} must not run"))


def must_not_run_async(name: str):
    return mock.AsyncMock(side_effect=AssertionError(f"{name} must not run"))


def fake_spawn(code: int = 0) -> mock.AsyncMock:
    """Stand-in for asyncio.create_subprocess_exec: records the call; the "player" exits with code at once."""
    class Proc:
        returncode = None
        pid = 0
        stdin = None

        async def wait(self) -> int:
            self.returncode = code
            return code

    return mock.AsyncMock(side_effect=lambda *a, **k: Proc())


def play_now(path: Path) -> str | None:
    """vr.play_file is a coroutine (the player never blocks the event loop): run it to the end."""
    return asyncio.run(vr.play_file(path))


def run_cli(*argv: str) -> tuple[int, str, str]:
    """Run vr.run() in-process with these arguments; returns (exit, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    # prune_unplayed would scan the real temp folder; PruneUnplayedTests runs it on a folder of its own.
    with mock.patch.object(sys, "argv", ["voice_reply.py", *argv]), mock.patch.dict(os.environ), \
            mock.patch.object(vr, "prune_unplayed", mock.Mock(return_value=[]), create=True), \
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        for name in [k for k in os.environ if k.startswith("VOICE_REPLY_")]:
            del os.environ[name]  # the user's own engine or voice settings must not steer the test
        os.environ["VOICE_REPLY_FISH_KEY_FILE"] = "/nonexistent/fish_audio_api_key"
        code = asyncio.run(vr.run())
    return code, out.getvalue(), err.getvalue()


class ElevenLabsErrorTests(unittest.TestCase):
    def test_402_keeps_status_code_and_message_not_headers(self) -> None:
        exc = FakeApiError(status_code=402, headers=HEADERS, body=BODY_402)
        self.assertGreater(len(str(exc)), 240)
        reason = vr.elevenlabs_error("elevenlabs-failed", exc, FAKE_KEY)
        self.assertTrue(reason.startswith("elevenlabs-failed:402:paid_plan_required:"), reason)
        self.assertIn("Free users cannot use library voices", reason)
        self.assertNotIn("headers", reason)
        self.assertNotIn("uvicorn", reason)

    def test_old_concise_error_loses_the_reason(self) -> None:
        exc = FakeApiError(status_code=402, headers=HEADERS, body=BODY_402)
        old = vr.concise_error("elevenlabs-failed", exc, FAKE_KEY)
        self.assertIn("ApiError:headers:", old)
        self.assertNotIn("paid_plan_required", old)

    def test_legacy_detail_status_field(self) -> None:
        body = {"detail": {"status": "quota_exceeded", "message": "This request exceeds your quota."}}
        reason = vr.elevenlabs_error("elevenlabs-failed", FakeApiError(status_code=401, headers=HEADERS, body=body))
        self.assertEqual(reason, "elevenlabs-failed:401:quota_exceeded:This request exceeds your quota.")

    def test_api_key_is_redacted(self) -> None:
        body = {"detail": {"code": "invalid_api_key", "message": f"Key {FAKE_KEY} is not valid"}}
        reason = vr.elevenlabs_error("elevenlabs-failed", FakeApiError(status_code=401, body=body), FAKE_KEY)
        self.assertNotIn(FAKE_KEY, reason)
        self.assertEqual(reason, "elevenlabs-failed:401:invalid_api_key:Key [redacted] is not valid")

    def test_422_validation_list(self) -> None:
        body = {"detail": [{"loc": ["body", "text"], "msg": "Field required", "type": "missing"}]}
        reason = vr.elevenlabs_error("elevenlabs-failed", FakeApiError(status_code=422, body=body))
        self.assertEqual(reason, "elevenlabs-failed:422:missing:Field required")

    def test_plain_text_body_and_empty_body(self) -> None:
        text = vr.elevenlabs_error("elevenlabs-failed", FakeApiError(status_code=502, body="Bad Gateway"))
        self.assertEqual(text, "elevenlabs-failed:502:Bad Gateway")
        empty = vr.elevenlabs_error("elevenlabs-failed", FakeApiError(status_code=500, body=None))
        self.assertEqual(empty, "elevenlabs-failed:500")

    def test_long_message_is_shortened(self) -> None:
        body = {"detail": {"code": "x", "message": "word " * 200}}
        reason = vr.elevenlabs_error("elevenlabs-failed", FakeApiError(status_code=400, body=body))
        self.assertLessEqual(len(reason), len("elevenlabs-failed:400:x:") + 160)
        self.assertTrue(reason.endswith("..."))

    def test_non_api_error_keeps_concise_format(self) -> None:
        exc = ConnectionError(f"cannot reach api.elevenlabs.io with {FAKE_KEY}")
        reason = vr.elevenlabs_error("elevenlabs-failed", exc, FAKE_KEY)
        self.assertEqual(reason, vr.concise_error("elevenlabs-failed", exc, FAKE_KEY))
        self.assertTrue(reason.startswith("elevenlabs-failed:ConnectionError:"))
        self.assertNotIn(FAKE_KEY, reason)

    @unittest.skipUnless(importlib.util.find_spec("elevenlabs"), "elevenlabs SDK not installed here")
    def test_real_sdk_api_error_class(self) -> None:
        from elevenlabs.core.api_error import ApiError

        exc = ApiError(status_code=402, headers=HEADERS, body=BODY_402)  # built locally, never sent
        reason = vr.elevenlabs_error("elevenlabs-failed", exc, FAKE_KEY)
        self.assertTrue(reason.startswith("elevenlabs-failed:402:paid_plan_required:"), reason)


class ElevenLabsFileTests(unittest.TestCase):
    def test_elevenlabs_file_reports_402_from_fake_sdk(self) -> None:
        exc = FakeApiError(status_code=402, headers=HEADERS, body=BODY_402)
        args = Namespace(
            dry_run=False, out=None, eleven_voice_id=vr.DEFAULT_ELEVENLABS_VOICE_ID,
            eleven_model=vr.DEFAULT_ELEVENLABS_MODEL, eleven_output_format=vr.DEFAULT_ELEVENLABS_OUTPUT_FORMAT,
        )
        with mock.patch.dict(sys.modules, fake_sdk(exc)), \
                mock.patch.dict(os.environ, {"ELEVENLABS_API_KEY": FAKE_KEY}):
            ok, reason = vr.elevenlabs_file("測試", args)
        self.assertFalse(ok)
        self.assertTrue(reason.startswith("elevenlabs-failed:402:paid_plan_required:"), reason)


class NoFallbackTests(unittest.TestCase):
    def setUp(self) -> None:
        self.env = mock.patch.dict(os.environ, {"ELEVENLABS_API_KEY": FAKE_KEY})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.config = Path(self.tmp.name) / "engines.json"
        self.config.write_text(json_dump({"elevenlabs_default_voice_ids": {"female": "def_f", "male": "def_m"}}),
                               encoding="utf-8")
        patcher = mock.patch.object(vr, "engines_config_path", return_value=self.config)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_female_reply_starts_at_edge(self) -> None:
        edge = mock.AsyncMock(return_value=(True, "mode=edge-stream voice=zh-TW-HsiaoChenNeural"))
        with mock.patch.object(vr, "elevenlabs_file", must_not_run("elevenlabs_file")), \
                mock.patch.object(vr, "edge_stream", edge):
            code, out, err = run_cli("--voice-gender", "female", "測試")
        self.assertEqual(code, 0)
        self.assertIn("mode=edge-stream", out)
        self.assertNotIn("fallback=", err)

    def test_female_elevenlabs_request_still_falls_back_with_full_reason(self) -> None:
        exc = FakeApiError(status_code=402, headers=HEADERS, body=BODY_402)
        edge = mock.AsyncMock(return_value=(True, "mode=edge-stream voice=zh-TW-HsiaoChenNeural"))
        with mock.patch.dict(sys.modules, fake_sdk(exc)), mock.patch.object(vr, "edge_stream", edge):
            code, out, err = run_cli("--engine", "elevenlabs", "--elevenlabs", "api-default",
                                     "--voice-gender", "female", "測試")
        self.assertEqual(code, 0)
        self.assertIn("fallback=edge reason=elevenlabs-failed:402:paid_plan_required:", err)
        self.assertIn("mode=edge-stream", out)

    def test_female_no_fallback_stops_after_elevenlabs(self) -> None:
        exc = FakeApiError(status_code=402, headers=HEADERS, body=BODY_402)
        with mock.patch.dict(sys.modules, fake_sdk(exc)), \
                mock.patch.object(vr, "edge_stream", must_not_run_async("edge_stream")), \
                mock.patch.object(vr, "edge_file", must_not_run_async("edge_file")), \
                mock.patch.object(vr, "macos_local", must_not_run("macos_local")):
            code, out, err = run_cli("--engine", "elevenlabs", "--elevenlabs", "api-default",
                                     "--voice-gender", "female", "--no-fallback", "測試")
        self.assertEqual(code, 1)
        self.assertIn("stop=no-fallback reason=elevenlabs-failed:402:paid_plan_required:", err)
        self.assertNotIn("fallback=", err)
        self.assertEqual(out, "")

    def test_elevenlabs_request_asks_first(self) -> None:
        for gender in ("female", "male"):
            with self.subTest(gender=gender), \
                    mock.patch.object(vr, "elevenlabs_file", must_not_run("elevenlabs_file")), \
                    mock.patch.object(vr, "edge_stream", must_not_run_async("edge_stream")), \
                    mock.patch.object(vr, "elevenlabs_library_voice", mock.Mock(return_value="lib_voice")):
                code, out, err = run_cli("--engine", "elevenlabs", "--voice-gender", gender, "測試")
            self.assertEqual(code, vr.ELEVENLABS_ASK_EXIT)
            self.assertIn(f"stop=elevenlabs-ask gender={gender}", err)
            self.assertEqual(out, "")

    def test_api_default_uses_the_default_voice_of_the_gender(self) -> None:
        captured = {}

        def fake_file(text, args):
            captured["voice"] = args.eleven_voice_id
            return True, "mode=elevenlabs-file voice_id=def_m"

        with mock.patch.object(vr, "elevenlabs_file", fake_file):
            code, out, _ = run_cli("--engine", "elevenlabs", "--elevenlabs", "api-default", "--voice-gender", "male", "測試")
        self.assertEqual(code, 0)
        self.assertEqual(captured["voice"], "def_m")
        self.assertIn("mode=elevenlabs-file", out)

    def test_unknown_elevenlabs_mode_is_a_usage_error(self) -> None:
        code, _, err = run_cli("--elevenlabs", "maybe", "--voice-gender", "female", "測試")
        self.assertEqual(code, 2)
        self.assertIn("--elevenlabs must be one of", err)

    def test_edge_no_fallback_retries_file_then_stops(self) -> None:
        stream = mock.AsyncMock(return_value=(False, "edge-stream-failed:X"))
        whole = mock.AsyncMock(return_value=(False, "edge-file-failed:Y"))
        with mock.patch.object(vr, "edge_stream", stream), mock.patch.object(vr, "edge_file", whole), \
                mock.patch.object(vr, "macos_local", must_not_run("macos_local")):
            code, _, err = run_cli("--voice-gender", "male", "--no-fallback", "測試")
        self.assertEqual(code, 1)
        self.assertIn("fallback=edge-file reason=edge-stream-failed:X", err)
        self.assertIn("stop=no-fallback reason=edge-file-failed:Y", err)
        self.assertNotIn("fallback=macos", err)

    def test_say_no_fallback_skips_meijia(self) -> None:
        neural = mock.Mock(return_value=(False, "macos-neural-failed:Z"))
        with mock.patch.object(vr, "macos_neural_file", neural), \
                mock.patch.object(vr, "say_fallback", must_not_run("say_fallback")):
            code, _, err = run_cli("--engine", "say", "--voice-gender", "female", "--no-fallback", "測試")
        self.assertEqual(code, 1)
        self.assertIn("stop=no-fallback reason=macos-neural-failed:Z", err)

    def test_breeze_and_drama3_no_fallback_stop(self) -> None:
        cases = (("breeze", "breeze_file", "breeze-failed:B"), ("drama3", "drama3_file", "drama3-failed:D"))
        for engine, func, reason in cases:
            with self.subTest(engine=engine), \
                    mock.patch.object(vr, func, mock.Mock(return_value=(False, reason))), \
                    mock.patch.object(vr, "edge_stream", must_not_run_async("edge_stream")):
                code, _, err = run_cli("--engine", engine, "--voice-gender", "male", "--no-fallback", "測試")
            self.assertEqual(code, 1)
            self.assertIn(f"stop=no-fallback reason={reason}", err)

    def test_cli_dry_run_without_key(self) -> None:
        """Real process, real argparse: a missing key stops with exit 1 and nothing else runs."""
        with tempfile.TemporaryDirectory() as tmp:
            env = {k: v for k, v in os.environ.items() if not k.startswith("VOICE_REPLY_")}
            env.update(ELEVENLABS_API_KEY="", VOICE_REPLY_ELEVENLABS_KEY_FILE=str(Path(tmp) / "missing"),
                       VOICE_REPLY_ENGINES_CONFIG=str(self.config), VOICE_REPLY_ELEVENLABS="api-default")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "--engine", "elevenlabs", "--voice-gender", "female", "--no-fallback", "--dry-run", "測試"],
                capture_output=True, text=True, encoding="utf-8", env=env, check=False,
            )
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("stop=no-fallback reason=elevenlabs-key-missing", result.stderr)
        self.assertNotIn("fallback=", result.stderr)


class NarrationAndCloneRouteTests(unittest.TestCase):
    """2026-11-01 routes: narration Ming -> BreezyVoice -> Breeze -> ElevenLabs -> Edge; clone chain."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.config = Path(self.tmp.name) / "engines.json"
        self.config.write_text('{"ming": {"enabled": false}, "breezyvoice": {"enabled": false}}', encoding="utf-8")
        patcher = mock.patch.object(vr, "engines_config_path", return_value=self.config)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_narration_skips_gpu_engines_that_are_off_then_uses_breeze(self) -> None:
        breeze = mock.Mock(return_value=(True, "mode=breeze-file voice_id=v"))
        with mock.patch.object(vr, "breeze_file", breeze), \
                mock.patch.object(vr, "elevenlabs_file", must_not_run("elevenlabs_file")):
            code, out, err = run_cli("--use", "narration", "--voice-gender", "male", "測試")
        self.assertEqual(code, 0)
        self.assertIn("fallback=next reason=ming-off:engines.json", err)
        self.assertIn("fallback=next reason=breezyvoice-off:engines.json", err)
        self.assertIn("mode=breeze-file", out)

    def narrate(self, *extra: str, gender: str = "female"):
        """Narration where Breeze Blue fails, so the route reaches ElevenLabs."""
        edge = mock.AsyncMock(return_value=(True, "mode=edge-stream voice=zh-TW-HsiaoChenNeural"))
        with mock.patch.object(vr, "breeze_file", mock.Mock(return_value=(False, "breeze-credits-empty"))), \
                mock.patch.object(vr, "elevenlabs_file", must_not_run("elevenlabs_file")), \
                mock.patch.object(vr, "edge_stream", edge):
            return run_cli("--use", "narration", "--voice-gender", gender, *extra, "測試")

    def test_narration_reaching_elevenlabs_asks_and_stops(self) -> None:
        code, out, err = self.narrate()
        self.assertEqual(code, vr.ELEVENLABS_ASK_EXIT)
        self.assertIn("fallback=next reason=breeze-credits-empty", err)
        self.assertIn("stop=elevenlabs-ask gender=female", err)
        self.assertIn("--elevenlabs browser", err)
        self.assertNotIn("mode=", out)

    def test_narration_skip_goes_to_edge(self) -> None:
        code, out, err = self.narrate("--elevenlabs", "skip")
        self.assertEqual(code, 0)
        self.assertIn("fallback=next reason=elevenlabs-skipped:user", err)
        self.assertIn("mode=edge-stream", out)

    def test_narration_browser_hands_the_line_to_the_agent(self) -> None:
        self.config.write_text(json_dump({"elevenlabs_male_voice_id": "juin_id"}), encoding="utf-8")
        out_path = Path(self.tmp.name) / "line.mp3"
        code, _, err = self.narrate("--elevenlabs", "browser", "--out", str(out_path), gender="male")
        self.assertEqual(code, vr.ELEVENLABS_ASK_EXIT)
        self.assertIn("stop=elevenlabs-browser gender=male voice_id=juin_id", err)
        self.assertIn("voice-library?voiceId=juin_id", err)
        self.assertIn(f"out={out_path}", err)

    def test_narration_male_without_picked_voice_asks_to_pick(self) -> None:
        code, _, err = self.narrate("--elevenlabs", "browser", gender="male")
        self.assertEqual(code, vr.ELEVENLABS_ASK_EXIT)
        self.assertIn("stop=elevenlabs-voice-not-picked gender=male", err)

    def test_narration_api_default_without_default_voice_asks_to_pick(self) -> None:
        code, _, err = self.narrate("--elevenlabs", "api-default")
        self.assertEqual(code, vr.ELEVENLABS_ASK_EXIT)
        self.assertIn("stop=elevenlabs-default-not-picked gender=female", err)

    def test_elevenlabs_mode_from_environment(self) -> None:
        args = None
        with mock.patch.object(sys, "argv", ["voice_reply.py", "--voice-gender", "female", "x"]), \
                mock.patch.dict(os.environ, {"VOICE_REPLY_ELEVENLABS": "skip"}):
            args = vr.parse_args()
        self.assertEqual(args.elevenlabs, "skip")

    def test_reply_route_never_reaches_gpu_or_breeze(self) -> None:
        edge = mock.AsyncMock(return_value=(True, "mode=edge-stream voice=zh-TW-YunJheNeural"))
        with mock.patch.object(vr, "breeze_file", must_not_run("breeze_file")), \
                mock.patch.object(vr, "gpu_engine_file", must_not_run("gpu_engine_file")), \
                mock.patch.object(vr, "edge_stream", edge):
            code, _, _ = run_cli("--voice-gender", "male", "測試")
        self.assertEqual(code, 0)

    def test_gpu_engine_runs_configured_command(self) -> None:
        ref = Path(self.tmp.name) / "ref.wav"
        ref.write_bytes(b"RIFF")
        out = Path(self.tmp.name) / "line.wav"
        runner = "import sys; open(sys.argv[1], 'wb').write(b'RIFFdata')"
        self.config.write_text(json_dump({
            "ming": {"enabled": True, "command": [sys.executable, "-c", runner, "{out}", "{ref_audio}", "{text}"]},
            "narration_refs": {"female": {"ref_audio": str(ref), "ref_text": "參考"}},
        }), encoding="utf-8")
        code, stdout, _ = run_cli("--use", "narration", "--voice-gender", "female", "--out", str(out), "測試")
        self.assertEqual(code, 0)
        self.assertIn("mode=ming-file", stdout)
        self.assertEqual(out.read_bytes(), b"RIFFdata")

    def fake_runner(self, calls: list):
        """subprocess.run stand-in that records argv and writes the --out / {out} file."""
        def run(argv, **_kwargs):
            calls.append(list(argv))
            out = argv[argv.index("--out") + 1] if "--out" in argv else argv[3]
            Path(out).write_bytes(b"RIFFming")
            return subprocess.CompletedProcess(argv, 0, "", "")
        return run

    def test_narration_ming_uses_picked_builtin_voice_without_refs(self) -> None:
        self.config.write_text(json_dump({"ming": {"enabled": True, "local": True,
                                                   "voices": {"female": "灵小萌", "male": "灵楷"}}}), encoding="utf-8")
        out = Path(self.tmp.name) / "line.wav"
        calls: list = []
        with mock.patch.object(vr.subprocess, "run", self.fake_runner(calls)), \
                mock.patch.object(vr, "breeze_file", must_not_run("breeze_file")):
            code, stdout, _ = run_cli("--use", "narration", "--voice-gender", "male", "--out", str(out), "測試")
        self.assertEqual(code, 0)
        self.assertIn("mode=ming-file voice=灵楷", stdout)
        argv = calls[0]
        self.assertTrue(argv[1].endswith("media-asset-kit/scripts/media_kit.py"), argv)
        self.assertEqual(argv[2], "ming")
        self.assertEqual(argv[argv.index("--voice") + 1], "灵楷")
        self.assertNotIn("--ref-audio", argv)

    def test_narration_ming_prefers_reference_voice_over_builtin(self) -> None:
        ref = Path(self.tmp.name) / "ref.wav"
        ref.write_bytes(b"RIFF")
        self.config.write_text(json_dump({
            "ming": {"enabled": True, "voices": {"female": "灵小萌"}},
            "narration_refs": {"female": {"ref_audio": str(ref), "ref_text": "參考"}},
        }), encoding="utf-8")
        calls: list = []
        with mock.patch.object(vr.subprocess, "run", self.fake_runner(calls)):
            code, stdout, _ = run_cli("--use", "narration", "--voice-gender", "female",
                                      "--out", str(Path(self.tmp.name) / "l.wav"), "測試")
        self.assertEqual(code, 0)
        self.assertNotIn("voice=", stdout)
        self.assertEqual(calls[0][calls[0].index("--ref-audio") + 1], str(ref))
        self.assertNotIn("--voice", calls[0])

    def test_narration_ming_without_refs_or_picked_voice_moves_on(self) -> None:
        self.config.write_text(json_dump({"ming": {"enabled": True, "voices": {"female": "灵小萌"}},
                                          "breezyvoice": {"enabled": False}}), encoding="utf-8")
        breeze = mock.Mock(return_value=(True, "mode=breeze-file voice_id=v"))
        with mock.patch.object(vr.subprocess, "run", must_not_run("subprocess.run")), \
                mock.patch.object(vr, "breeze_file", breeze):
            code, _, err = run_cli("--use", "narration", "--voice-gender", "male", "測試")
        self.assertEqual(code, 0)
        self.assertIn("fallback=next reason=ming-ref-missing:male", err)

    def test_clone_never_uses_ming_builtin_voice(self) -> None:
        """A profile without ref_voice.wav must not be spoken in a built-in voice."""
        home = self.local_profile()
        self.config.write_text(json_dump({"ming": {"enabled": True, "local": True,
                                                   "voices": {"female": "灵小萌", "male": "灵楷"}}}), encoding="utf-8")
        with mock.patch.object(vr.Path, "home", return_value=home), \
                mock.patch.object(vr, "breeze_file", must_not_run("breeze_file")), \
                mock.patch.object(vr.subprocess, "run", must_not_run("subprocess.run")):
            code, out, err = run_cli("--breeze-profile", "P", "--engine", "say", "機密測試")
        self.assertEqual(code, 1)
        self.assertIn("ming-ref-missing", err)
        self.assertNotIn("voice=灵", out + err)

    def test_named_fish_clone_without_voice_id_stops(self) -> None:
        home = Path(self.tmp.name)
        profile = home / ".codex/voxcpm2-voice-cloner/voices/P"
        profile.mkdir(parents=True)
        (profile / "breeze_voice.json").write_text('{"voice_id": "voc_x", "gender": "male"}', encoding="utf-8")
        with mock.patch.object(vr.Path, "home", return_value=home), \
                mock.patch.object(vr, "breeze_file", must_not_run("breeze_file")), \
                mock.patch.object(vr, "edge_stream", must_not_run_async("edge_stream")):
            code, _, err = run_cli("--breeze-profile", "P", "--clone-engine", "fish", "測試")
        self.assertEqual(code, 1)
        self.assertIn("fish-clone-missing:fish_voice_id", err)

    def test_clone_chain_skips_voxcpm2_when_off(self) -> None:
        home = Path(self.tmp.name)
        profile = home / ".codex/voxcpm2-voice-cloner/voices/P"
        profile.mkdir(parents=True)
        (profile / "breeze_voice.json").write_text(
            '{"voice_id": "voc_x", "gender": "male", "local_clone_consent": true}', encoding="utf-8")
        with mock.patch.object(vr.Path, "home", return_value=home), \
                mock.patch.object(vr, "breeze_file", mock.Mock(return_value=(False, "breeze-credits-exhausted"))), \
                mock.patch.object(vr.subprocess, "run", must_not_run("subprocess.run")):
            code, _, err = run_cli("--breeze-profile", "P", "測試")
        self.assertEqual(code, 1)
        self.assertIn("fallback=next-clone reason=ming-off:engines.json", err)
        self.assertIn("fallback=voxcpm2-local-clone reason=breeze-credits-exhausted", err)
        self.assertIn("voxcpm2-off:engines.json", err)

    def local_profile(self) -> Path:
        home = Path(self.tmp.name)
        profile = home / ".codex/voxcpm2-voice-cloner/voices/P"
        profile.mkdir(parents=True)
        (profile / "breeze_voice.json").write_text(
            '{"voice_id": "voc_x", "gender": "male", "local_clone_consent": true}', encoding="utf-8")
        return home

    def test_local_only_clone_skips_breeze_and_stops_when_all_off(self) -> None:
        """--engine say or local Drama 3 with a profile: Ming -> BreezyVoice -> VoxCPM2 -> stop, never Breeze Blue."""
        home = self.local_profile()
        for extra in (("--engine", "say"), ("--engine", "drama3", "--drama3-backend", "local")):
            with self.subTest(engine=extra[1]), \
                    mock.patch.object(vr.Path, "home", return_value=home), \
                    mock.patch.object(vr, "breeze_file", must_not_run("breeze_file")), \
                    mock.patch.object(vr, "drama3_local_file", must_not_run("drama3_local_file")), \
                    mock.patch.object(vr, "edge_stream", must_not_run_async("edge_stream")), \
                    mock.patch.object(vr.subprocess, "run", must_not_run("subprocess.run")):
                code, out, err = run_cli("--breeze-profile", "P", *extra, "機密測試")
            self.assertEqual(code, 1)
            self.assertIn("fallback=next-clone reason=ming-off:engines.json", err)
            self.assertIn("fallback=next-clone reason=breezyvoice-off:engines.json", err)
            self.assertIn("skip=fish-clone,breeze-clone reason=local-only", err)
            self.assertIn("voxcpm2-off:engines.json stop=local-only-clone cloud=skipped", err)
            self.assertEqual(out, "")

    def test_local_only_clone_runs_ming_first(self) -> None:
        home = self.local_profile()
        profile = home / ".codex/voxcpm2-voice-cloner/voices/P"
        (profile / "ref_voice.wav").write_bytes(b"RIFF")
        (profile / "prompt.txt").write_text("參考", encoding="utf-8")
        out = Path(self.tmp.name) / "line.wav"
        runner = "import sys; open(sys.argv[1], 'wb').write(b'RIFFming')"
        self.config.write_text(json_dump({
            "ming": {"enabled": True, "local": True,
                     "command": [sys.executable, "-c", runner, "{out}", "{ref_audio}", "{text}"]},
        }), encoding="utf-8")
        with mock.patch.object(vr.Path, "home", return_value=home), \
                mock.patch.object(vr, "breeze_file", must_not_run("breeze_file")):
            code, stdout, _ = run_cli("--breeze-profile", "P", "--engine", "say", "--out", str(out), "機密測試")
        self.assertEqual(code, 0)
        self.assertIn("mode=ming-file", stdout)
        self.assertEqual(out.read_bytes(), b"RIFFming")

    def test_local_only_clone_uses_voxcpm2(self) -> None:
        home = self.local_profile()
        local = mock.Mock(return_value=(True, "mode=voxcpm2-local-clone voice=P output=<temp>"))
        with mock.patch.object(vr.Path, "home", return_value=home), \
                mock.patch.object(vr, "voxcpm2_clone_file", local), \
                mock.patch.object(vr, "breeze_file", must_not_run("breeze_file")):
            code, out, _ = run_cli("--breeze-profile", "P", "--engine", "say", "機密測試")
        self.assertEqual(code, 0)
        self.assertIn("mode=voxcpm2-local-clone", out)

    def test_local_only_refuses_cloud_clone_engine(self) -> None:
        home = self.local_profile()
        with mock.patch.object(vr.Path, "home", return_value=home), \
                mock.patch.object(vr, "drama3_file", must_not_run("drama3_file")):
            code, _, err = run_cli("--breeze-profile", "P", "--engine", "say", "--clone-engine", "fish", "機密測試")
        self.assertEqual(code, 2)
        self.assertIn("--clone-engine fish is a cloud clone", err)

    def test_local_only_clone_skips_runner_not_marked_local(self) -> None:
        """A Colab or remote runner would send confidential text away: only "local": true runs."""
        home = self.local_profile()
        self.config.write_text(json_dump({"ming": {"enabled": True, "command": ["remote-runner", "{text}"]}}),
                               encoding="utf-8")
        with mock.patch.object(vr.Path, "home", return_value=home), \
                mock.patch.object(vr, "breeze_file", must_not_run("breeze_file")), \
                mock.patch.object(vr.subprocess, "run", must_not_run("subprocess.run")):
            code, _, err = run_cli("--breeze-profile", "P", "--engine", "say", "機密測試")
        self.assertEqual(code, 1)
        self.assertIn("fallback=next-clone reason=ming-not-local:engines.json", err)
        self.assertIn("stop=local-only-clone cloud=skipped", err)

    def test_named_elevenlabs_clone_and_errors_hide_profile_ids(self) -> None:
        home = Path(self.tmp.name)
        profile = home / ".codex/voxcpm2-voice-cloner/voices/P"
        profile.mkdir(parents=True)
        (profile / "breeze_voice.json").write_text(
            '{"voice_id": "voc_secret1", "gender": "male", "elevenlabs_voice_id": "el_secret2"}', encoding="utf-8")
        with mock.patch.object(vr.Path, "home", return_value=home), \
                mock.patch.object(vr, "load_elevenlabs_api_key", return_value="k"):
            code, out, err = run_cli("--breeze-profile", "P", "--clone-engine", "elevenlabs", "--dry-run", "測試")
        self.assertEqual(code, 0, err)
        self.assertIn("<profile:P>", out)
        self.assertNotIn("el_secret2", out + err)
        failing = mock.Mock(return_value=(False, "breeze-failed:ApiError:voice voc_secret1 not found"))
        with mock.patch.object(vr.Path, "home", return_value=home), \
                mock.patch.object(vr, "breeze_file", failing):
            _, out, err = run_cli("--breeze-profile", "P", "測試")
        self.assertNotIn("voc_secret1", out + err)
        self.assertIn("<profile:P>", err)

    def test_profile_with_non_clone_engine_is_a_usage_error(self) -> None:
        home = self.local_profile()
        for extra in (("--engine", "elevenlabs"), ("--engine", "edge"), ("--engine", "drama3")):
            with self.subTest(engine=extra[1]), mock.patch.object(vr.Path, "home", return_value=home), \
                    mock.patch.object(vr, "breeze_file", must_not_run("breeze_file")):
                code, _, err = run_cli("--breeze-profile", "P", *extra, "測試")
            self.assertEqual(code, 2)
            self.assertIn("breeze-profile-engine-conflict", err)

    def test_no_fallback_skips_engines_switched_off_on_this_machine(self) -> None:
        breeze = mock.Mock(return_value=(True, "mode=breeze-file voice_id=v"))
        with mock.patch.object(vr, "breeze_file", breeze):
            code, out, err = run_cli("--use", "narration", "--voice-gender", "male", "--no-fallback", "測試")
        self.assertEqual(code, 0, err)
        self.assertIn("mode=breeze-file", out)
        self.assertNotIn("stop=no-fallback", err)

    def test_no_fallback_with_an_explicit_engine_that_is_off_stops(self) -> None:
        with mock.patch.object(vr, "breeze_file", must_not_run("breeze_file")):
            code, _, err = run_cli("--use", "narration", "--engine", "ming", "--voice-gender", "male", "--no-fallback", "測試")
        self.assertEqual(code, 1)
        self.assertIn("stop=no-fallback reason=ming-off:engines.json", err)

    def test_profile_voice_id_is_never_printed(self) -> None:
        home = self.local_profile()
        with mock.patch.object(vr.Path, "home", return_value=home), \
                mock.patch.object(vr, "load_breeze_api_key", return_value="k"):
            code, out, err = run_cli("--breeze-profile", "P", "--engine", "breeze", "--dry-run", "測試")
        self.assertEqual(code, 0, err)
        self.assertIn("profile=P", out)
        self.assertNotIn("voc_x", out + err)


def json_dump(data: dict) -> str:
    import json
    return json.dumps(data, ensure_ascii=False)


class FishRouteTests(unittest.TestCase):
    """2026-12-27: Fish Audio sits right before Breeze Blue in the narration and clone routes."""

    KEY = "sk-fish-test-key-000000000000"

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.config = self.home / "engines.json"
        self.voices = self.home / ".codex/voice-reply/drama3_voices.json"
        self.voices.parent.mkdir(parents=True)
        self.engines({})
        self.voices.write_text(json_dump({"female": {"voice_id": "fishpub_female", "name": "F-voice"},
                                          "male": {"voice_id": "fishpub_male", "name": "M-voice"}}), encoding="utf-8")
        self.profile = self.home / ".codex/voxcpm2-voice-cloner/voices/P"
        self.profile.mkdir(parents=True)
        self.write_profile(fish_voice_id="fishclone_secret")
        self.sent: list = []
        self.real_request = vr.drama3_request
        for patcher in (mock.patch.object(vr, "engines_config_path", return_value=self.config),
                        mock.patch.object(vr.Path, "home", return_value=self.home),
                        mock.patch.dict(os.environ, {"FISH_API_KEY": self.KEY}),
                        mock.patch.object(vr, "drama3_request", side_effect=self.request),
                        mock.patch.object(vr, "elevenlabs_file", must_not_run("elevenlabs_file"))):
            patcher.start()
            self.addCleanup(patcher.stop)
        self.answer = (True, "<temp>")

    def engines(self, extra: dict) -> None:
        self.config.write_text(json_dump({"ming": {"enabled": False}, "breezyvoice": {"enabled": False}, **extra}),
                               encoding="utf-8")

    def write_profile(self, **extra) -> None:
        (self.profile / "breeze_voice.json").write_text(json_dump(
            {"voice_id": "voc_secret", "gender": "male", "local_clone_consent": True, **extra}), encoding="utf-8")

    def request(self, url, body, headers, suffix, args, prefix, secret, lead_ms=0):
        self.sent.append((url, body, headers["model"], prefix))
        return self.answer

    def run_route(self, *argv: str, breeze=None):
        edge = mock.AsyncMock(return_value=(True, "mode=edge-stream voice=E"))
        with mock.patch.object(vr, "breeze_file", breeze or must_not_run("breeze_file")), \
                mock.patch.object(vr, "edge_stream", edge):
            return run_cli(*argv, "測試")

    def test_order_puts_fish_right_before_breeze(self) -> None:
        self.assertEqual(vr.NARRATION_ORDER, ("ming", "breezyvoice", "fish", "breeze", "elevenlabs"))

    def test_narration_uses_the_picked_voice_and_the_free_model(self) -> None:
        for gender, voice, name in (("female", "fishpub_female", "F-voice"), ("male", "fishpub_male", "M-voice")):
            self.sent.clear()
            code, out, _ = self.run_route("--use", "narration", "--voice-gender", gender)
            self.assertEqual(code, 0)
            self.assertIn(f"mode=fish-file voice={name} model=s3-pro-free", out)
            self.assertEqual([(b["reference_id"], m, p) for _, b, m, p in self.sent], [(voice, "s3-pro-free", "fish")])

    def test_colon_that_makes_fish_drop_the_opening_is_replaced(self) -> None:
        for text, want in (("示範比較長的內容：開始", "示範比較長的內容。開始"), ("例題3：小明", "例題3。小明"),
                           ("答: 是", "答。 是"), ("比例 3：2，早上 8:30", "比例 3：2，早上 8:30"),
                           ("AB：BC＝3：2，3 : 2", "AB：BC＝3：2，3 : 2"), ("http://localhost:3000", "http://localhost:3000"),
                           ("選項A：正確", "選項A。正確"),
                           ("看 https://example.com", "看 https://example.com")):
            self.assertEqual(vr.fish_text(text), want)
        breeze = mock.Mock(return_value=(True, "mode=breeze-file voice_id=v"))
        self.answer = (False, "fish-failed:x")
        with mock.patch.object(vr, "breeze_file", breeze):
            run_cli("--use", "narration", "--voice-gender", "male", "重點：開始")
        self.assertEqual(self.sent[0][1]["text"], "重點。開始")
        self.assertEqual(breeze.call_args.args[0], "重點：開始")   # the next engine gets the text as written

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs ffmpeg")
    def test_silence_is_added_before_the_take_and_a_failed_pad_keeps_it(self) -> None:
        take = self.home / "take.mp3"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=d=1", str(take)], check=True)

        def seconds() -> float:
            return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                         str(take)], check=True, capture_output=True, text=True).stdout)

        before = seconds()
        vr.pad_head(take, 100)
        self.assertAlmostEqual(seconds() - before, 0.1, delta=0.06)
        take.write_bytes(b"not audio")
        vr.pad_head(take, 100)
        self.assertEqual(take.read_bytes(), b"not audio")
        self.assertEqual([p.name for p in self.home.glob(".voice-reply-pad-*")], [])

    def test_narration_failure_goes_on_to_breeze(self) -> None:
        self.answer = (False, "fish-rate-limited:HTTP 429:slow down")
        breeze = mock.Mock(return_value=(True, "mode=breeze-file voice_id=v"))
        code, out, err = self.run_route("--use", "narration", "--voice-gender", "male", breeze=breeze)
        self.assertEqual(code, 0)
        self.assertIn("fallback=next reason=fish-rate-limited", err)
        self.assertIn("mode=breeze-file", out)

    def test_not_set_up_is_skipped_even_with_no_fallback(self) -> None:
        breeze = mock.Mock(return_value=(True, "mode=breeze-file voice_id=v"))
        argv = ("--use", "narration", "--voice-gender", "male", "--no-fallback")

        def skipped(reason: str) -> None:
            code, _, err = self.run_route(*argv, breeze=breeze)
            self.assertEqual(code, 0, err)
            self.assertIn(reason, err)

        with mock.patch.dict(os.environ, {"FISH_API_KEY": ""}):
            skipped("fish-off:key-missing")
        self.engines({"fish": {"enabled": False}})
        skipped("fish-off:engines.json")
        self.engines({})
        self.voices.write_text("{}", encoding="utf-8")
        skipped("fish-off:voice-missing:male")
        self.assertEqual(self.sent, [])

    def test_a_real_failure_with_no_fallback_stops(self) -> None:
        self.answer = (False, "fish-credits-exhausted:HTTP 402:no-body")
        for argv in (("--use", "narration", "--voice-gender", "male"), ("--breeze-profile", "P")):
            with self.subTest(argv=argv):
                code, _, err = self.run_route(*argv, "--no-fallback")
                self.assertEqual(code, 1)
                self.assertIn("stop=no-fallback reason=fish-credits-exhausted", err)

    def test_reply_never_uses_fish_unless_named(self) -> None:
        code, out, _ = self.run_route("--voice-gender", "male")
        self.assertEqual((code, self.sent), (0, []))
        self.assertIn("mode=edge-stream", out)
        code, out, _ = self.run_route("--engine", "fish", "--voice-gender", "male")
        self.assertIn("mode=fish-file", out)
        self.answer = (False, "fish-failed:x")   # a reply goes on at Edge: Breeze Blue and ElevenLabs must not run
        code, out, _ = self.run_route("--engine", "fish", "--voice-gender", "male")
        self.assertEqual(code, 0)
        self.assertIn("mode=edge-stream", out)

    def test_a_reply_that_names_a_gpu_engine_does_not_reach_fish(self) -> None:
        breeze = mock.Mock(return_value=(True, "mode=breeze-file voice_id=v"))
        for engine in ("ming", "breezyvoice"):
            code, _, err = self.run_route("--engine", engine, "--voice-gender", "male", breeze=breeze)
            self.assertEqual((code, self.sent), (0, []), err)

    def test_http_errors_go_on_and_hide_ids_even_when_cut(self) -> None:
        import http.client
        import urllib.error

        class Broken(io.BytesIO):
            def read(self, *_args):
                raise http.client.IncompleteRead(b"x")

        real = self.real_request
        for stream, want in ((Broken(), "fish-failed:HTTP 502:no-body"),
                             (io.BytesIO(b"e" * 195 + b" fishpub_male " + self.KEY.encode()), "fish-failed:HTTP 502:e")):
            error = urllib.error.HTTPError("https://x", 502, "bad", {}, stream)
            breeze = mock.Mock(return_value=(True, "mode=breeze-file voice_id=v"))
            with self.subTest(want=want), mock.patch.object(vr, "drama3_request", real), \
                    mock.patch.object(vr.urllib.request, "urlopen", side_effect=error):
                code, out, err = self.run_route("--use", "narration", "--voice-gender", "male", breeze=breeze)
            self.assertEqual(code, 0)
            self.assertIn(want, err)
            self.assertIn("mode=breeze-file", out)
            for piece in ("fishp", self.KEY[:12]):
                self.assertNotIn(piece, err)

    def test_a_key_file_with_two_lines_is_not_used(self) -> None:
        key = self.home / "key"
        key.write_text("sk-fish-aaaaaaaaaaaaaaaa\nsecond", encoding="utf-8")
        with mock.patch.dict(os.environ, {"FISH_API_KEY": "", "VOICE_REPLY_FISH_KEY_FILE": str(key)}):
            self.assertIsNone(vr.load_fish_api_key())

    def test_a_mistyped_drama3_model_is_not_sent(self) -> None:
        code, _, err = self.run_route("--engine", "drama3", "--drama3-model", "drama3", "--voice-gender", "male")
        self.assertEqual((code, self.sent), (0, []))
        self.assertIn("drama3-model-unknown:drama3", err)

    def test_narration_from_breeze_or_say_never_reaches_fish(self) -> None:
        breeze = mock.Mock(return_value=(True, "mode=breeze-file voice_id=v"))
        self.run_route("--use", "narration", "--engine", "breeze", "--voice-gender", "male", breeze=breeze)
        with mock.patch.object(vr, "macos_local", mock.Mock(return_value=(True, "mode=macos-neural"))):
            code, out, _ = self.run_route("--use", "narration", "--engine", "say", "--voice-gender", "male")
        self.assertIn("mode=macos-neural", out)
        self.assertEqual(self.sent, [])

    def test_model_setting_order_and_unknown_model(self) -> None:
        self.engines({"fish": {"model": "s3-pro"}})
        self.run_route("--use", "narration", "--voice-gender", "male")
        self.run_route("--use", "narration", "--voice-gender", "male", "--fish-model", "drama-3")
        self.assertEqual([m for _, _, m, _ in self.sent], ["s3-pro", "drama-3"])
        self.sent.clear()
        breeze = mock.Mock(return_value=(True, "mode=breeze-file voice_id=v"))
        code, _, err = self.run_route("--use", "narration", "--voice-gender", "male", "--fish-model", "s3-pro-fre",
                                      breeze=breeze)
        self.assertEqual((code, self.sent), (0, []))   # never sent: Fish Audio would bill it as s3-pro
        self.assertIn("fish-model-unknown:s3-pro-fre", err)

    def test_clone_uses_the_profile_voice_and_hides_its_id(self) -> None:
        code, out, err = self.run_route("--breeze-profile", "P")
        self.assertEqual(code, 0, err)
        self.assertIn("mode=fish-file profile=P model=s3-pro-free", out)
        self.assertEqual(self.sent[0][1]["reference_id"], "fishclone_secret")
        self.assertNotIn("fishclone_secret", out + err)

    def test_clone_without_a_fish_voice_never_uses_the_public_one(self) -> None:
        self.write_profile()
        breeze = mock.Mock(return_value=(True, "mode=breeze-file profile=P"))
        code, out, err = self.run_route("--breeze-profile", "P", "--no-fallback", breeze=breeze)
        self.assertEqual((code, self.sent), (0, []))
        self.assertIn("fallback=next-clone reason=fish-skipped:profile-lacks-fish_voice_id", err)
        self.assertIn("mode=breeze-file profile=P", out)

    def test_clone_failure_goes_to_the_breeze_clone_then_stops(self) -> None:
        self.answer = (False, "fish-failed:HTTP 404:fishclone_secret not found")
        breeze = mock.Mock(return_value=(False, "breeze-credits-exhausted"))
        edge = must_not_run_async("edge_stream")
        with mock.patch.object(vr, "breeze_file", breeze), mock.patch.object(vr, "edge_stream", edge), \
                mock.patch.object(vr, "voxcpm2_clone_file", mock.Mock(return_value=(False, "voxcpm2-off:engines.json"))):
            code, out, err = run_cli("--breeze-profile", "P", "測試")
        self.assertEqual((code, out), (1, ""))
        self.assertLess(err.index("fish-failed"), err.index("breeze-credits-exhausted"))
        self.assertNotIn("fishclone_secret", err)

    def test_clone_starts_named_by_engine(self) -> None:
        breeze = mock.Mock(return_value=(True, "mode=breeze-file profile=P"))
        self.run_route("--breeze-profile", "P", "--engine", "breeze", breeze=breeze)
        self.assertEqual(self.sent, [])
        with mock.patch.object(vr, "gpu_engine_file", must_not_run("gpu_engine_file")):
            code, out, _ = self.run_route("--breeze-profile", "P", "--engine", "fish")
        self.assertIn("mode=fish-file profile=P", out)

    def test_confidential_text_and_local_only_profiles_never_reach_fish(self) -> None:
        local = mock.Mock(return_value=(True, "mode=voxcpm2-local-clone voice=P"))
        with mock.patch.object(vr, "voxcpm2_clone_file", local):
            for extra in (("--engine", "say"), ("--engine", "drama3", "--drama3-backend", "local")):
                code, out, err = self.run_route("--breeze-profile", "P", *extra)
                self.assertIn("mode=voxcpm2-local-clone", out)
                self.assertIn("skip=fish-clone,breeze-clone reason=local-only", err)
            (self.profile / "breeze_voice.json").write_text(json_dump(
                {"gender": "male", "local_clone_consent": True, "fish_voice_id": "fishclone_secret"}), encoding="utf-8")
            code, out, _ = self.run_route("--breeze-profile", "P")
            self.assertIn("mode=voxcpm2-local-clone", out)
            code, _, err = self.run_route("--breeze-profile", "P", "--engine", "fish")
            self.assertEqual(code, 2)
            self.assertIn("breeze-profile-local-only", err)
        self.assertEqual(self.sent, [])

    def test_named_fish_clone_uses_the_fish_step_and_never_falls_back(self) -> None:
        code, out, _ = self.run_route("--breeze-profile", "P", "--clone-engine", "fish")
        self.assertIn("mode=fish-file profile=P model=s3-pro-free", out)
        self.answer = (False, "fish-failed:x")
        code, out, err = self.run_route("--breeze-profile", "P", "--clone-engine", "fish")
        self.assertEqual((code, out), (1, ""))


class FishVoiceCloneTests(unittest.TestCase):
    """fish-voice clone: consent first, private only, and only the Fish keys of the profile change."""

    KEY = "sk-fish-test-key-000000000000"

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.profile = self.home / "P/breeze_voice.json"
        self.profile.parent.mkdir()
        self.data = {"voice_id": "voc_secret", "gender": "male", "note": "keep me", "local_clone_consent": True}
        self.profile.write_text(json_dump(self.data), encoding="utf-8")
        self.audio = self.home / "my own name.wav"
        self.audio.write_bytes(b"RIFFrecording")
        env = mock.patch.dict(os.environ, {"FISH_API_KEY": self.KEY, "VOICE_REPLY_PROFILES_DIR": str(self.home)})
        env.start()
        self.addCleanup(env.stop)

    def clone(self, *extra: str, answer=None):
        sent = []

        def urlopen(request, timeout=None):
            sent.append(request)
            if isinstance(answer, Exception):
                raise answer
            return io.BytesIO(json_dump(answer or {"_id": "fishid_secret", "state": "trained",
                                                   "visibility": "private"}).encode("utf-8"))

        out, err = io.StringIO(), io.StringIO()
        argv = ["fish-voice", "clone", "--name", "P", "--audio", str(self.audio), *extra]
        with mock.patch.object(sys, "argv", argv), mock.patch.object(fv.urllib.request, "urlopen", urlopen), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = fv.main()
            except SystemExit as exc:
                code = exc.code
        return code, sent, out.getvalue() + err.getvalue()

    def saved(self) -> dict:
        import json
        return json.loads(self.profile.read_text(encoding="utf-8"))

    def test_uploads_privately_and_changes_only_the_fish_keys(self) -> None:
        text = self.home / "t.txt"
        text.write_text("一字不差\n", encoding="utf-8")
        code, sent, out = self.clone("--consent", "--text-file", str(text))
        self.assertEqual(code, 0, out)
        body = sent[0].data.decode("utf-8")
        for piece in ('name="visibility"\r\n\r\nprivate', 'name="texts"\r\n\r\n一字不差\r\n', "RIFFrecording",
                      'filename="sample.wav"'):
            self.assertIn(piece, body)
        self.assertNotIn("my own name", body)
        self.assertEqual(self.saved()["fish_voice_id"], "fishid_secret")
        self.assertEqual({k: self.saved()[k] for k in self.data}, self.data)
        self.assertNotIn("fishid_secret", out)

    def test_stops_before_any_upload(self) -> None:
        self.assertEqual(self.clone()[:2], (2, []))                       # no --consent
        self.assertEqual(self.clone("--consent", "--dry-run")[:2], (0, []))
        self.profile.write_text(json_dump({**self.data, "fish_voice_id": "old"}), encoding="utf-8")
        self.assertEqual(self.clone("--consent")[:2], (2, []))            # already has one
        self.profile.write_text(json_dump({"gender": "male", "local_clone_consent": True}), encoding="utf-8")
        self.assertEqual(self.clone("--consent")[:2], (2, []))            # local-only profile
        self.profile.unlink()
        self.assertEqual(self.clone("--consent")[:2], (2, []))

    def test_failures_keep_the_profile_and_hide_the_key(self) -> None:
        import urllib.error
        refused = urllib.error.HTTPError("https://x", 403, "no", {}, io.BytesIO(b"bad key " + self.KEY.encode()))
        for answer in (refused, TimeoutError("slow"), {"state": "failed"}):
            with self.subTest(answer=answer):
                code, _, out = self.clone("--consent", answer=answer)
                self.assertTrue(code)
                self.assertNotIn(self.KEY, f"{code}{out}")
                self.assertEqual(self.saved(), self.data)

    def test_a_voice_that_is_not_private_is_reported(self) -> None:
        code, _, out = self.clone("--consent", answer={"_id": "fishid_secret", "visibility": "public"})
        self.assertEqual(code, 1)
        self.assertIn("did not report the voice as private", out)


class LocalOnlyProfileTests(unittest.TestCase):
    """2026-12-07: a profile with gender and local_clone_consent but no Breeze Blue voice_id clones locally only."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.config = self.home / "engines.json"
        self.config.write_text('{"ming": {"enabled": false}, "breezyvoice": {"enabled": false}}', encoding="utf-8")
        for patcher in (mock.patch.object(vr, "engines_config_path", return_value=self.config),
                        mock.patch.object(vr.Path, "home", return_value=self.home)):
            patcher.start()
            self.addCleanup(patcher.stop)
        self.profile = self.home / ".codex/voxcpm2-voice-cloner/voices/P"
        self.profile.mkdir(parents=True)

    def write_profile(self, data: dict) -> None:
        (self.profile / "breeze_voice.json").write_text(json_dump(data), encoding="utf-8")

    def run_guarded(self, *argv: str):
        with mock.patch.object(vr, "breeze_file", must_not_run("breeze_file")), \
                mock.patch.object(vr, "edge_stream", must_not_run_async("edge_stream")), \
                mock.patch.object(vr, "edge_file", must_not_run_async("edge_file")), \
                mock.patch.object(vr, "macos_local", must_not_run("macos_local")), \
                mock.patch.object(vr, "elevenlabs_file", must_not_run("elevenlabs_file")):
            return run_cli(*argv)

    def test_local_only_profile_skips_breeze_and_uses_voxcpm2_with_profile_gender(self) -> None:
        self.write_profile({"gender": "female", "local_clone_consent": True})
        seen = {}

        def local(text, args):
            seen["gender"] = args.voice_gender
            return True, "mode=voxcpm2-local-clone voice=P device=auto output=<temp>"

        with mock.patch.object(vr, "voxcpm2_clone_file", side_effect=local):
            code, out, err = self.run_guarded("--breeze-profile", "P", "測試")
        self.assertEqual(code, 0, err)
        self.assertIn("mode=voxcpm2-local-clone", out)
        self.assertIn("skip=fish-clone,breeze-clone reason=local-only-profile", err)
        self.assertEqual(seen["gender"], "female")

    def test_voxcpm2_off_stops_with_how_to_enable(self) -> None:
        self.write_profile({"gender": "male", "local_clone_consent": True})
        with mock.patch.object(vr.subprocess, "run", must_not_run("subprocess.run")):
            code, out, err = self.run_guarded("--breeze-profile", "P", "測試")
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("voxcpm2-off:engines.json stop=local-only-clone cloud=skipped", err)
        self.assertIn('how=set "voxcpm2": {"enabled": true}', err)

    def test_runtime_missing_stops_with_how_to_install(self) -> None:
        self.write_profile({"gender": "male", "local_clone_consent": True})
        self.config.write_text('{"voxcpm2": {"enabled": true}}', encoding="utf-8")
        with mock.patch.dict(os.environ, {"VOXCPM2_HOME": str(self.home / "no-runtime")}), \
                mock.patch.object(vr.subprocess, "run", must_not_run("subprocess.run")):
            code, _, err = self.run_guarded("--breeze-profile", "P", "測試")
        self.assertEqual(code, 1)
        self.assertIn("voxcpm2-unavailable:runtime", err)
        self.assertIn("setup_runtime.sh", err)

    def test_missing_gender_or_consent_is_not_a_local_profile(self) -> None:
        for data in ({"local_clone_consent": True}, {"gender": "male"}, {"gender": "male", "local_clone_consent": "yes"},
                     {"gender": "unknown", "local_clone_consent": True}):
            with self.subTest(data=data):
                self.write_profile(data)
                code, _, err = self.run_guarded("--breeze-profile", "P", "--voice-gender", "male", "測試")
                self.assertEqual(code, 2)
                self.assertIn("breeze-profile-missing-voice-id", err)
                self.assertIn("local_clone_consent", err)

    def test_engine_breeze_with_local_only_profile_is_a_usage_error(self) -> None:
        self.write_profile({"gender": "male", "local_clone_consent": True})
        code, _, err = self.run_guarded("--breeze-profile", "P", "--engine", "breeze", "測試")
        self.assertEqual(code, 2)
        self.assertIn("breeze-profile-local-only", err)

    def test_local_only_profile_refuses_every_cloud_engine(self) -> None:
        """Review 2026-12-07 #1: --clone-engine fish|elevenlabs used to send the text to the cloud."""
        self.write_profile({"gender": "female", "local_clone_consent": True,
                            "fish_voice_id": "fishvoice123", "elevenlabs_voice_id": "elvoice12345"})
        for extra in (("--clone-engine", "fish"), ("--clone-engine", "elevenlabs"), ("--engine", "breeze"),
                      ("--engine", "elevenlabs"), ("--engine", "edge"), ("--engine", "drama3"),
                      ("--engine", "say", "--clone-engine", "fish")):
            with self.subTest(extra=extra), \
                    mock.patch.object(vr, "drama3_file", must_not_run("drama3_file")), \
                    mock.patch.object(vr, "named_clone_file", must_not_run("named_clone_file")), \
                    mock.patch.object(vr, "voxcpm2_clone_file", must_not_run("voxcpm2_clone_file")):
                code, out, err = self.run_guarded("--breeze-profile", "P", *extra, "測試")
            self.assertEqual(code, 2)
            self.assertEqual(out, "")
            self.assertIn("breeze-profile-local-only:P is a local-only profile", err)
            self.assertIn("separate confirmation", err)
            self.assertNotIn("fishvoice123", err + out)

    def test_local_only_profile_still_runs_local_engines(self) -> None:
        self.write_profile({"gender": "female", "local_clone_consent": True})
        for extra in ((), ("--engine", "say"), ("--engine", "ming"), ("--engine", "drama3", "--drama3-backend", "local")):
            with self.subTest(extra=extra), mock.patch.object(
                    vr, "voxcpm2_clone_file", mock.Mock(return_value=(True, "mode=voxcpm2-local-clone voice=P"))):
                code, _, err = self.run_guarded("--breeze-profile", "P", *extra, "測試")
            self.assertEqual(code, 0, err)

    def test_gender_is_normalised(self) -> None:
        """Review 2026-12-07 #2: "Female" or " male " in a hand-edited profile used to crash with KeyError."""
        for raw, want in (("Female", "female"), (" male ", "male"), ("MALE\n", "male")):
            self.write_profile({"gender": raw, "local_clone_consent": True})
            seen = {}

            def local(text, args):
                seen["gender"] = args.voice_gender
                return True, "mode=voxcpm2-local-clone voice=P"

            with self.subTest(raw=raw), mock.patch.object(vr, "voxcpm2_clone_file", side_effect=local):
                code, _, err = self.run_guarded("--breeze-profile", "P", "測試")
            self.assertEqual(code, 0, err)
            self.assertEqual(seen["gender"], want)

    def test_cloud_profile_gender_is_normalised_too(self) -> None:
        self.write_profile({"voice_id": "voc_cloud1", "gender": " Female "})
        seen = {}

        def breeze(text, args):
            seen["gender"] = args.voice_gender
            return True, "mode=breeze-file profile=P"

        with mock.patch.object(vr, "breeze_file", side_effect=breeze):
            code, _, err = run_cli("--breeze-profile", "P", "測試")
        self.assertEqual(code, 0, err)
        self.assertEqual(seen["gender"], "female")

    def test_voice_gender_that_contradicts_the_profile_stops(self) -> None:
        """A cloned voice keeps the speaker's own gender: the profile decides (2026-12-07)."""
        for data, flag in (({"gender": "female", "local_clone_consent": True}, "male"),
                           ({"gender": " Male ", "local_clone_consent": True}, "female"),
                           ({"voice_id": "voc_cloud1", "gender": "male"}, "female"),
                           ({"voice_id": "voc_cloud1", "gender": "女"}, "male")):
            self.write_profile(data)
            with self.subTest(data=data), \
                    mock.patch.object(vr, "voxcpm2_clone_file", must_not_run("voxcpm2_clone_file")):
                code, out, err = self.run_guarded("--breeze-profile", "P", "--voice-gender", flag, "測試")
            self.assertEqual(code, 2)
            self.assertEqual(out, "")
            want = {"女": "female"}.get(data["gender"].strip().lower(), data["gender"].strip().lower())
            self.assertIn(f"breeze-profile-gender-conflict:P profile gender={want} but --voice-gender {flag}", err)
            self.assertIn("the profile decides", err)
            self.assertNotIn("voc_cloud1", err)

    def test_matching_or_missing_voice_gender_uses_the_profile(self) -> None:
        self.write_profile({"gender": "Female", "local_clone_consent": True})
        for extra in ((), ("--voice-gender", "female")):
            seen = {}

            def local(text, args):
                seen["gender"] = args.voice_gender
                return True, "mode=voxcpm2-local-clone voice=P"

            with self.subTest(extra=extra), mock.patch.object(vr, "voxcpm2_clone_file", side_effect=local):
                code, _, err = self.run_guarded("--breeze-profile", "P", *extra, "測試")
            self.assertEqual(code, 0, err)
            self.assertEqual(seen["gender"], "female")

    def test_profile_without_usable_gender_takes_the_flag(self) -> None:
        self.write_profile({"voice_id": "voc_cloud1", "gender": "unknown"})
        breeze = mock.Mock(return_value=(True, "mode=breeze-file profile=P"))
        with mock.patch.object(vr, "breeze_file", breeze):
            code, _, err = run_cli("--breeze-profile", "P", "--voice-gender", "male", "測試")
        self.assertEqual(code, 0, err)

    def test_unknown_profile_gender_asks_for_one(self) -> None:
        self.write_profile({"voice_id": "voc_cloud1", "gender": "unknown"})
        code, _, err = self.run_guarded("--breeze-profile", "P", "測試")
        self.assertEqual(code, 2)
        self.assertIn("Voice gender required", err)

    def test_missing_profile_file_says_how_to_mark_it(self) -> None:
        code, _, err = self.run_guarded("--breeze-profile", "P", "--voice-gender", "male", "測試")
        self.assertEqual(code, 2)
        self.assertIn("breeze-profile-unavailable", err)
        self.assertIn("mark-local", err)

    def test_profile_with_voice_id_keeps_the_cloud_clone(self) -> None:
        self.write_profile({"voice_id": "voc_cloud1", "gender": "male", "local_clone_consent": True})
        breeze = mock.Mock(return_value=(True, "mode=breeze-file profile=P"))
        with mock.patch.object(vr, "breeze_file", breeze):
            code, out, _ = run_cli("--breeze-profile", "P", "測試")
        self.assertEqual(code, 0)
        self.assertIn("mode=breeze-file", out)

    def test_dry_run_shows_auto_device(self) -> None:
        self.write_profile({"gender": "male", "local_clone_consent": True})
        runtime = self.home / "rt"
        (runtime / ".venv/bin").mkdir(parents=True)
        (runtime / ".venv/bin/python").write_text("", encoding="utf-8")
        self.config.write_text('{"voxcpm2": {"enabled": true}}', encoding="utf-8")
        with mock.patch.dict(os.environ, {"VOXCPM2_HOME": str(runtime)}):
            code, out, err = self.run_guarded("--breeze-profile", "P", "--dry-run", "測試")
        self.assertEqual(code, 0, err)
        self.assertIn("dry-run mode=voxcpm2-local-clone voice=P device=auto", out)

    def test_mark_local_output_is_accepted(self) -> None:
        tool = SCRIPTS_DIR.parents[1] / "voxcpm2-voice-cloner/scripts/voice_cloner.py"
        if not tool.exists():
            self.skipTest("voxcpm2-voice-cloner is not installed next to voice-reply")
        (self.profile / "ref_voice.wav").write_bytes(b"RIFF")
        (self.profile / "prompt.txt").write_text("參考", encoding="utf-8")
        env = dict(os.environ, VOXCPM2_VOICES_DIR=str(self.profile.parent), PYTHONDONTWRITEBYTECODE="1")
        done = subprocess.run([sys.executable, "-S", str(tool), "mark-local", "--voice", "P", "--voice-gender", "female",
                               "--consent"], env=env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        local = mock.Mock(return_value=(True, "mode=voxcpm2-local-clone voice=P device=auto output=<temp>"))
        with mock.patch.object(vr, "voxcpm2_clone_file", local):
            code, _, err = self.run_guarded("--breeze-profile", "P", "測試")
        self.assertEqual(code, 0, err)


class Voxcpm2DeviceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        (root / ".venv/bin").mkdir(parents=True)
        (root / ".venv/bin/python").write_text("", encoding="utf-8")
        config = root / "engines.json"
        config.write_text('{"voxcpm2": {"enabled": true}}', encoding="utf-8")
        for patcher in (mock.patch.object(vr, "engines_config_path", return_value=config),
                        mock.patch.dict(os.environ, {"VOXCPM2_HOME": str(root)})):
            patcher.start()
            self.addCleanup(patcher.stop)
        os.environ.pop("VOICE_REPLY_VOXCPM2_DEVICE", None)
        self.out = root / "line.wav"
        self.out.write_bytes(b"RIFFtake")  # an earlier take at --out; the clone must write a new one (writes())
        self.args = Namespace(local_clone_consent=True, breeze_profile="P", dry_run=False, out=str(self.out))

    def writes(self, *effects) -> mock.Mock:
        """subprocess.run stand-in for the cloner: each call takes the next effect; one that returns writes a
        new take to --output (exit 0 with --out left untouched is voxcpm2-no-output since 2026-12-14)."""
        queue = list(effects)

        def run(argv, **_kwargs):
            effect = queue.pop(0)
            if isinstance(effect, BaseException):
                raise effect
            Path(argv[argv.index("--output") + 1]).write_bytes(b"RIFF new take from the clone")
            return effect

        return mock.Mock(side_effect=run)

    def devices(self, run: mock.Mock) -> list[str]:
        return [c.args[0][c.args[0].index("--device") + 1] for c in run.call_args_list]

    def test_default_device_is_auto(self) -> None:
        run = self.writes(subprocess.CompletedProcess([], 0))
        with mock.patch.object(vr.subprocess, "run", run):
            ok, msg = vr.voxcpm2_clone_file("測試", self.args)
        self.assertTrue(ok, msg)
        self.assertEqual(self.devices(run), ["auto"])
        self.assertIn("device=auto", msg)

    def test_explicit_device_is_passed_through(self) -> None:
        for value in ("cpu", "mps", "cuda:1", "xpu"):
            with self.subTest(value=value), mock.patch.dict(os.environ, {"VOICE_REPLY_VOXCPM2_DEVICE": value}):
                run = self.writes(subprocess.CompletedProcess([], 0))
                with mock.patch.object(vr.subprocess, "run", run):
                    vr.voxcpm2_clone_file("測試", self.args)
                self.assertEqual(self.devices(run), [value])

    def oom(self) -> subprocess.CalledProcessError:
        return subprocess.CalledProcessError(1, "clone", stderr="RuntimeError: MPS backend out of memory")

    def test_auto_retries_once_on_cpu_after_mps_out_of_memory(self) -> None:
        run = self.writes(self.oom(), subprocess.CompletedProcess([], 0))
        err = io.StringIO()
        with mock.patch.object(vr.subprocess, "run", run), contextlib.redirect_stderr(err):
            ok, msg = vr.voxcpm2_clone_file("測試", self.args)
        self.assertTrue(ok, msg)
        self.assertEqual(self.devices(run), ["auto", "cpu"])
        self.assertIn("device=cpu", msg)
        self.assertIn("retry=voxcpm2-cpu reason=mps-out-of-memory", err.getvalue())

    def test_explicit_device_does_not_retry(self) -> None:
        run = mock.Mock(side_effect=[self.oom()])
        with mock.patch.dict(os.environ, {"VOICE_REPLY_VOXCPM2_DEVICE": "mps"}), mock.patch.object(vr.subprocess, "run", run):
            ok, msg = vr.voxcpm2_clone_file("測試", self.args)
        self.assertFalse(ok)
        self.assertIn("voxcpm2-failed", msg)
        self.assertEqual(self.devices(run), ["mps"])

    def run_with(self, effects, env=None):
        run = self.writes(*effects)
        err = io.StringIO()
        with mock.patch.dict(os.environ, env or {}), mock.patch.object(vr.subprocess, "run", run), \
                contextlib.redirect_stderr(err):
            ok, msg = vr.voxcpm2_clone_file("測試", self.args)
        return ok, msg, self.devices(run), err.getvalue()

    def test_cuda_or_cpu_out_of_memory_does_not_retry(self) -> None:
        """Review 2026-12-07 #4: only MPS running out of memory under auto retries on CPU."""
        for stderr in ("torch.OutOfMemoryError: CUDA out of memory.", "RuntimeError: out of memory",
                       "Incomplete voice profile; text was: out of memory"):
            with self.subTest(stderr=stderr):
                ok, msg, devices, err = self.run_with(
                    [subprocess.CalledProcessError(1, "clone", stderr=stderr), subprocess.CompletedProcess([], 0)])
                self.assertFalse(ok)
                self.assertEqual(devices, ["auto"])
                self.assertNotIn("retry=", err)

    def test_auto_written_out_retries_like_the_default(self) -> None:
        """Review 2026-12-07 #5."""
        for value in ("auto", " AUTO ", "   "):
            with self.subTest(value=value):
                ok, msg, devices, err = self.run_with([self.oom(), subprocess.CompletedProcess([], 0)],
                                                      {"VOICE_REPLY_VOXCPM2_DEVICE": value})
                self.assertTrue(ok, msg)
                self.assertEqual(devices, ["auto", "cpu"])
                self.assertIn("reason=mps-out-of-memory", err)

    def test_warn_lines_from_voice_cloner_are_passed_on(self) -> None:
        """Review 2026-12-07 #3: the .gitignore WARN of voice_cloner.py reached nobody through voice-reply."""
        warn = "WARN: /repo/out.wav is inside the Git repo /repo and no .gitignore rule covers it; add an audio rule"
        child = subprocess.CompletedProcess([], 0, stderr=f"Loading\n{warn}\ngenerated_seconds=1.0 rtf=2.0\n")
        ok, msg, _, err = self.run_with([child])
        self.assertTrue(ok, msg)
        self.assertIn(warn, err)
        self.assertNotIn("generated_seconds", err)
        # after an MPS retry the WARN of the run that wrote the file is passed on
        ok, _, devices, err = self.run_with([self.oom(), child])
        self.assertTrue(ok)
        self.assertEqual(devices, ["auto", "cpu"])
        self.assertIn(warn, err)

    def test_other_failures_do_not_retry(self) -> None:
        run = mock.Mock(side_effect=[subprocess.CalledProcessError(1, "clone", stderr="Incomplete voice profile")])
        with mock.patch.object(vr.subprocess, "run", run):
            ok, msg = vr.voxcpm2_clone_file("測試", self.args)
        self.assertFalse(ok)
        self.assertEqual(self.devices(run), ["auto"])


class LocalRunnerOutputTests(unittest.TestCase):
    """2026-12-06: an old file never passes for the new line; a WAV-only runner can serve any --out."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.ref = self.dir / "ref.wav"
        self.ref.write_bytes(b"RIFF")
        self.config = self.dir / "engines.json"
        patcher = mock.patch.object(vr, "engines_config_path", return_value=self.config)
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_engine(self, out: Path, code: str | None = None, name: str = "ming", **extra):
        entry = {"enabled": True, **extra}
        if code is not None:
            entry["command"] = [sys.executable, "-c", code, "{out}", "{ref_audio}"]
        self.config.write_text(json_dump({name: entry}), encoding="utf-8")
        args = Namespace(out=str(out), dry_run=False, voice_gender="female")
        return vr.gpu_engine_file(name, "測試", args, str(self.ref), "參考")

    def test_temp_names_leave_no_lock_or_note(self) -> None:
        takes = vr.take_note(self.dir / "x").parent
        before = set(takes.iterdir()) if takes.is_dir() else set()
        fresh, middle = (vr.engine_temp(".voice-reply-", ".wav", self.dir) for _ in range(2))
        fresh.write_bytes(b"RIFF")
        vr.publish(fresh, middle, "ming")
        self.assertEqual(set(takes.iterdir()) if takes.is_dir() else set(), before)

    def test_a_remote_runner_counts_as_paid(self) -> None:
        """"local": false is somebody else's machine: its takes may cost money, so a second run keeps them."""
        write = "import sys; open(sys.argv[1], 'wb').write(b'SPOKEN')"
        for local, suffix in ((False, ".wav"), (True, ".wav")):
            out = self.dir / f"line-{local}{suffix}"
            ok, reason = self.run_engine(out, write, local=local)
            self.assertTrue(ok, reason)
            self.assertEqual(vr.take_note(Path(os.path.realpath(out))).read_text(encoding="utf-8").split()[1], "ming" if local else "remote")

    def test_exit_zero_without_writing_does_not_pass_off_the_old_file(self) -> None:
        out = self.dir / "line.wav"
        out.write_bytes(b"OLD")
        ok, reason = self.run_engine(out, "pass")
        self.assertFalse(ok)
        self.assertEqual(reason, "ming-no-output")  # since 2026-12-14 the runner writes a temp name beside
        self.assertEqual(out.read_bytes(), b"OLD")
        self.assertEqual(sorted(p.name for p in self.dir.iterdir()), ["engines.json", "line.wav", "ref.wav"])

    def test_a_runner_declared_to_reuse_its_output_may_leave_it(self) -> None:
        out = self.dir / "line.wav"
        out.write_bytes(b"CHECKED")
        self.assertTrue(self.run_engine(out, "pass", reuses_output=True)[0])

    def test_a_copy_that_keeps_mtime_counts_as_written(self) -> None:
        out, cache = self.dir / "line.wav", self.dir / "cache.wav"
        cache.write_bytes(b"CACHED")
        out.write_bytes(b"CACHED")
        for path in (out, cache):
            os.utime(path, ns=(1_000_000_000, 1_000_000_000))
        code = f"import shutil, sys; shutil.copy2({str(cache)!r}, sys.argv[1])"
        self.assertTrue(self.run_engine(out, code)[0])

    def test_media_kit_tts_written_as_command_is_the_default_runner(self) -> None:
        out = self.dir / "n.mp3"
        calls: list = []
        self.config.write_text(json_dump({"breezyvoice": {"enabled": True, "command": [
            "python3", "/x/media_kit.py", "tts", "--out", "{out}", "--seeds", "1"]}}), encoding="utf-8")
        args = Namespace(out=str(out), dry_run=False, voice_gender="female")
        (self.dir / "n.mp3.breezyvoice.wav").write_bytes(b"KEPT")
        with mock.patch.object(vr.subprocess, "run", self.fake_default(calls, write=None)), \
                mock.patch.object(vr.shutil, "which", return_value="/usr/bin/ffmpeg"):
            ok, message = vr.gpu_engine_file("breezyvoice", "測試", args, str(self.ref), "參考")
        self.assertTrue(ok, message)
        self.assertEqual(out.read_bytes(), b"MP3:KEPT")

    def test_global_home_before_tts_is_still_the_media_kit_runner(self) -> None:
        for head in (["--home", "/h"], ["--home=/h"], ["--hom", "/h"]):
            self.assertTrue(vr.runs_media_kit_tts(["python3", "/x/media_kit.py", *head, "tts", "--out", "{out}"]), head)
        for command in (["python3", "/x/media_kit.py", "--home", "tts", "ming"],
                        ["python3", "/x/media_kit.py", "ming"], ["python3", "/x/other.py", "--home", "/h", "tts"]):
            self.assertFalse(vr.runs_media_kit_tts(command), command)

    def written_out(self, out: Path, *tail: str):
        calls: list = []
        self.config.write_text(json_dump({"breezyvoice": {"enabled": True, "command": [
            "python3", "/x/media_kit.py", "--home", "/h", "tts", "--out", "{out}", *tail]}}), encoding="utf-8")
        args = Namespace(out=str(out), dry_run=False, voice_gender="female")
        with mock.patch.object(vr.subprocess, "run", self.fake_default(calls, write=None)):
            return vr.gpu_engine_file("breezyvoice", "測試", args, str(self.ref), "參考"), calls

    def test_written_out_command_with_one_seed_may_reuse(self) -> None:
        out = self.dir / "n.wav"
        out.write_bytes(b"KEPT")
        for tail in (["--seeds", "1"], ["--seeds=1"]):
            (ok, message), calls = self.written_out(out, *tail)
            self.assertTrue(ok, message)
            self.assertEqual(len(calls), 1)

    def test_several_seeds_never_pass_off_the_old_out(self) -> None:
        out = self.dir / "n.wav"
        out.write_bytes(b"OLD")
        for tail, why in ((["--seeds", "2"], "command-seeds:2"), (["--seeds=3"], "command-seeds:3"),
                          ([], "command-seeds:2"), (["--seeds", "1", "--seeds", "0"], "command-seeds:0"),
                          (["--jobs", "j.json", "--seeds", "1"], "command-uses-jobs")):
            (ok, reason), calls = self.written_out(out, *tail)
            self.assertFalse(ok, tail)
            self.assertIn(why, reason)
            self.assertEqual(calls, [])
        self.assertEqual(out.read_bytes(), b"OLD")

    def test_an_old_take_is_left_as_it_was_and_needs_no_copy(self) -> None:
        """2026-12-14: no runner without reuses_output writes --out itself any more, so no _prev/ copy."""
        out = self.dir / "line.wav"
        out.write_bytes(b"OLD")
        ok, _ = self.run_engine(out, "pass")
        self.assertFalse(ok)
        self.assertEqual(out.read_bytes(), b"OLD")
        self.assertFalse((self.dir / "_prev").exists())

    def test_a_runner_that_fails_half_way_never_touches_out(self) -> None:
        """Review 2026-12-14 (h_ming): a runner stopped half way left a partial --out."""
        out = self.dir / "line.wav"
        out.write_bytes(b"OLD")
        half = "import sys; open(sys.argv[1], 'wb').write(b'RIFFhalf'); sys.exit(1)"
        ok, reason = self.run_engine(out, half)
        self.assertFalse(ok)
        self.assertTrue(reason.startswith("ming-failed"), reason)
        self.assertEqual(out.read_bytes(), b"OLD")
        self.assertEqual(sorted(p.name for p in self.dir.iterdir()), ["engines.json", "line.wav", "ref.wav"])

    def test_a_runner_that_writes_nothing_lets_the_next_engine_write_out(self) -> None:
        """Was: an old take that could not be copied aside ended the route (stop=old-copy-failed). It is moved,
        not copied: that needs no room, and the next engine's take gets its place (2026-12-29)."""
        out = self.dir / "line.wav"
        out.write_bytes(b"OLD")
        skip = {"enabled": True, "command": [sys.executable, "-c", "pass", "{out}", "{ref_audio}"]}
        write = {"enabled": True, "command": [sys.executable, "-c",
                 "import sys; open(sys.argv[1], 'wb').write(b'NEXT')", "{out}", "{ref_audio}"]}
        self.config.write_text(json_dump({"ming": skip, "breezyvoice": write}), encoding="utf-8")
        profile = self.dir / "profile"
        profile.mkdir()
        (profile / "ref_voice.wav").write_bytes(b"RIFF")
        (profile / "prompt.txt").write_text("參考", encoding="utf-8")
        (profile / "breeze_voice.json").write_text(json_dump({"local_clone_consent": True, "voice_id": "fake-id"}), encoding="utf-8")
        for route in (["--use", "narration", "--engine", "ming", "--ref-audio", str(self.ref), "--ref-text", "參考"],
                      ["--breeze-profile", str(profile)]):
            argv = ["voice_reply.py", "--voice-gender", "female", "--out", str(out), *route, "測試"]
            err = io.StringIO()
            with mock.patch.object(sys, "argv", argv), contextlib.redirect_stderr(err), \
                    contextlib.redirect_stdout(io.StringIO()), \
                    mock.patch.object(vr, "prune_unplayed", mock.Mock(return_value=[])), \
                    mock.patch.object(vr.shutil, "copy2", side_effect=OSError(28, "No space left")):
                code = vr.asyncio.run(vr.run())
            self.assertEqual(code, 0, err.getvalue())
            self.assertIn("reason=ming-no-output", err.getvalue())
            self.assertEqual(out.read_bytes(), b"NEXT")
            self.assertEqual([p.read_bytes() for p in (self.dir / "_prev").glob("*/line.wav")], [b"OLD"])
            shutil.rmtree(self.dir / "_prev")
            out.write_bytes(b"OLD")

    def test_linked_out_gets_the_format_its_name_asks_for(self) -> None:
        real, link = self.dir / "store.wav", self.dir / "link.mp3"
        real.write_bytes(b"OLD")
        link.symlink_to(real)
        (ok, message), _ = self.default_breezy(link)
        self.assertTrue(ok, message)
        self.assertTrue(link.is_symlink())
        self.assertEqual(real.read_bytes(), b"MP3:WAVDATA")
        self.assertEqual((self.dir / "link.mp3.breezyvoice.wav").read_bytes(), b"WAVDATA")

    def test_folder_as_out_leaves_nothing_behind(self) -> None:
        folder = self.dir / "adir"
        folder.mkdir()
        (ok, reason), calls = self.default_breezy(folder)
        self.assertEqual((ok, reason, calls), (False, "breezyvoice-no-output:out-is-a-folder", []))

    def test_rewriting_the_same_bytes_counts_as_written(self) -> None:
        out = self.dir / "line.wav"
        out.write_bytes(b"SAME")
        os.utime(out, ns=(1_000_000_000, 1_000_000_000))
        ok, _ = self.run_engine(out, "import sys; open(sys.argv[1], 'wb').write(b'SAME')")
        self.assertTrue(ok)

    def test_runner_side_files_accumulate_beside_out(self) -> None:
        code = ("import sys, pathlib; o = pathlib.Path(sys.argv[1]); o.write_bytes(b'NEW' + o.name.encode()); "
                "h = o.parent / 'manifest.txt'; h.write_text((h.read_text() if h.exists() else '') + o.name + '|')")
        for line in ("a.wav", "b.wav"):
            self.assertTrue(self.run_engine(self.dir / line, code)[0])
            self.assertTrue((self.dir / line).read_bytes().startswith(b"NEW"))
        # {out} is a temp name beside --out (moved onto it afterwards), so the side file sits beside --out
        written = (self.dir / "manifest.txt").read_text().split("|")[:-1]
        self.assertEqual(len(written), 2)
        self.assertTrue(all(name.startswith(".voice-reply-ming-") and name.endswith(".wav") for name in written))

    def test_symlinked_and_suffixless_out_still_work_with_a_custom_runner(self) -> None:
        real, link = self.dir / "take.wav", self.dir / "latest.wav"
        real.write_bytes(b"OLD")
        link.symlink_to(real)
        write = "import sys; open(sys.argv[1], 'wb').write(b'NEWDATA')"
        self.assertTrue(self.run_engine(link, write)[0])
        self.assertTrue(link.is_symlink())
        self.assertEqual(real.read_bytes(), b"NEWDATA")
        self.assertTrue(self.run_engine(self.dir / "v1.take", write, "breezyvoice")[0])
        self.assertEqual((self.dir / "v1.take").read_bytes(), b"NEWDATA")

    def fake_default(self, calls: list, write: bytes | None = b"WAVDATA", fail_convert: bool = False):
        def run(argv, **_kwargs):
            calls.append(list(argv))
            if "--out" in argv:
                if write is not None:
                    Path(argv[argv.index("--out") + 1]).write_bytes(write)
            elif fail_convert:
                raise subprocess.CalledProcessError(1, argv)
            else:
                Path(argv[-1]).write_bytes(b"MP3:" + Path(argv[argv.index("-i") + 1]).read_bytes())
            return subprocess.CompletedProcess(argv, 0, "", "")
        return run

    def default_breezy(self, out: Path, **kwargs):
        calls: list = []
        with mock.patch.object(vr.subprocess, "run", self.fake_default(calls, **kwargs)), \
                mock.patch.object(vr.shutil, "which", return_value="/usr/bin/ffmpeg"):
            result = self.run_engine(out, name="breezyvoice")
        return result, calls

    def test_default_breezyvoice_converts_a_wav_master_for_mp3(self) -> None:
        unrelated = self.dir / "n.wav"
        unrelated.write_bytes(b"UNRELATED")
        out = self.dir / "n.mp3"
        (ok, message), calls = self.default_breezy(out)
        self.assertTrue(ok, message)
        self.assertIn(f"output={out}", message)
        master = self.dir / "n.mp3.breezyvoice.wav"
        self.assertEqual(calls[0][calls[0].index("--out") + 1], str(master))
        self.assertEqual(out.read_bytes(), b"MP3:WAVDATA")
        self.assertEqual(master.read_bytes(), b"WAVDATA")
        self.assertEqual(unrelated.read_bytes(), b"UNRELATED")
        self.assertEqual(sorted(p.name for p in self.dir.glob(".voice-reply-*")), [])

    def test_default_breezyvoice_reused_master_is_converted_again(self) -> None:
        (self.dir / "n.mp3.breezyvoice.wav").write_bytes(b"KEPT")
        (ok, message), _ = self.default_breezy(self.dir / "n.mp3", write=None)
        self.assertTrue(ok, message)
        self.assertEqual((self.dir / "n.mp3").read_bytes(), b"MP3:KEPT")

    def test_default_breezyvoice_reused_wav_is_success(self) -> None:
        out = self.dir / "line.wav"
        out.write_bytes(b"KEPT")
        (ok, message), _ = self.default_breezy(out, write=None)
        self.assertTrue(ok, message)

    def test_default_breezyvoice_suffixless_out_gets_the_wav(self) -> None:
        (ok, message), calls = self.default_breezy(self.dir / "bare")
        self.assertTrue(ok, message)
        self.assertEqual(len(calls), 1)
        self.assertEqual((self.dir / "bare").read_bytes(), b"WAVDATA")

    def test_failed_conversion_leaves_the_old_out(self) -> None:
        out = self.dir / "n.mp3"
        out.write_bytes(b"OLD")
        (ok, reason), _ = self.default_breezy(out, fail_convert=True)
        self.assertFalse(ok)
        self.assertTrue(reason.startswith("breezyvoice-failed"), reason)
        self.assertEqual(out.read_bytes(), b"OLD")
        self.assertEqual(sorted(p.name for p in self.dir.glob(".voice-reply-*")), [])


class GenderRequiredTests(unittest.TestCase):
    def test_say_without_gender_is_a_usage_error(self) -> None:
        with mock.patch.object(vr, "say_fallback", must_not_run("say_fallback")), \
                mock.patch.object(vr, "macos_neural_file", must_not_run("macos_neural_file")):
            code, _, err = run_cli("--engine", "say", "--dry-run", "測試")
        self.assertEqual(code, 2)
        self.assertIn("Voice gender required", err)

    def test_say_with_explicit_say_voice_needs_no_gender(self) -> None:
        with mock.patch.object(vr.shutil, "which", return_value="/usr/bin/say"):
            code, out, _ = run_cli("--engine", "say", "--say-voice", "Meijia", "--dry-run", "測試")
        self.assertEqual(code, 0)
        self.assertIn("mode=say voice=Meijia", out)


class FakeStdin(io.StringIO):
    def isatty(self) -> bool:
        return False


class TaigiGuardTests(unittest.TestCase):
    """2026-11-28: every engine reads Mandarin, so Taiwanese text stops (exit 3) before any engine runs."""

    def assert_stops(self, *argv: str, signal: str = "") -> str:
        with mock.patch.object(vr, "edge_stream", must_not_run_async("edge_stream")), \
                mock.patch.object(vr, "edge_file", must_not_run_async("edge_file")), \
                mock.patch.object(vr, "macos_local", must_not_run("macos_local")), \
                mock.patch.object(vr, "breeze_file", must_not_run("breeze_file")):
            code, out, err = run_cli(*argv)
        self.assertEqual(code, vr.TAIGI_ASK_EXIT, err)
        self.assertIn("stop=taigi-ask", err)
        self.assertIn(signal, err)
        self.assertIn("--lang zh", err)
        self.assertEqual(out, "")
        return err

    def test_tailo_and_poj_romanization_stop(self) -> None:
        for text in ("Tâi-gí", "Lán lâi tsia̍h-pn̄g", "Pe̍h-ōe-jī", "tsiah8-png7 a1", "Tâi-oân"):
            with self.subTest(text=text):
                self.assert_stops("--voice-gender", "female", text, signal="romanization")

    def test_taiwanese_characters_stop(self) -> None:
        for text in ("今仔日天氣真好，逐家出去行行。", "逐家好", "啥物代誌？", "你欲去佗位？毋知影。"):
            with self.subTest(text=text):
                self.assert_stops("--voice-gender", "male", text, signal="hanzi:")

    def test_every_route_stops_including_on_device_and_narration(self) -> None:
        for extra in (["--engine", "say"], ["--use", "narration"], ["--engine", "breeze"]):
            with self.subTest(route=extra):
                self.assert_stops(*extra, "--voice-gender", "female", "逐家好，今仔日欲學啥物？")

    def test_stop_comes_before_the_gender_question(self) -> None:
        self.assert_stops("--dry-run", "啥物代誌？按怎講？", signal="hanzi:啥物,按怎")

    def test_text_from_stdin_is_checked_too(self) -> None:
        with mock.patch.object(vr.sys, "stdin", FakeStdin("逐家好，這馬開始上課。")):
            self.assert_stops("--voice-gender", "female", signal="hanzi:")

    def test_lang_nan_stops_even_on_mandarin_text(self) -> None:
        self.assert_stops("--lang", "nan", "--voice-gender", "female", "你好", signal="signals=lang=nan")

    def test_mandarin_lookalikes_and_one_quoted_word_still_read(self) -> None:
        for text in ("這有影響嗎？他很勇敢有擔當，你會曉得的。意猶未盡，毋庸置疑。",
                     "「逐家」是臺語的大家，今天我們來認識這個詞的意思與用法。",
                     "逐家逐戶拜訪民眾，了解大家的需求。",
                     "Ni hao, this is pinyin nǐ hǎo and a date 2026-11-28."):
            with self.subTest(text=text):
                self.assertEqual(vr.taigi_signals(text), [])
        edge = mock.AsyncMock(return_value=(True, "mode=edge-stream voice=zh-TW-HsiaoChenNeural"))
        with mock.patch.object(vr, "edge_stream", edge):
            code, out, _ = run_cli("--voice-gender", "female", "「逐家」是臺語的大家，今天我們來認識這個詞的意思與用法。")
        self.assertEqual(code, 0)
        self.assertIn("mode=edge-stream", out)

    def test_lang_zh_reads_after_the_user_confirms(self) -> None:
        edge = mock.AsyncMock(return_value=(True, "mode=edge-stream voice=zh-TW-HsiaoChenNeural"))
        with mock.patch.object(vr, "edge_stream", edge):
            code, out, err = run_cli("--lang", "zh", "--voice-gender", "female", "逐家好")
        self.assertEqual(code, 0, err)
        self.assertIn("mode=edge-stream", out)

    def test_lang_from_environment_and_bad_value(self) -> None:
        with mock.patch.object(sys, "argv", ["voice_reply.py", "--voice-gender", "female", "x"]), \
                mock.patch.dict(os.environ, {"VOICE_REPLY_LANG": "zh"}):
            self.assertEqual(vr.parse_args().lang, "zh")
        code, _, err = run_cli("--lang", "tw", "--voice-gender", "female", "測試")
        self.assertEqual(code, 2)
        self.assertIn("--lang must be one of", err)


class PlayAfterSaveTests(unittest.TestCase):
    """--out --play: the take is saved, then played once; nothing is synthesized twice."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name) / "line.mp3"

    def edge_writes(self, path: Path):
        async def fake(text, args):
            path.write_bytes(b"ID3")
            return True, f"mode=edge-file voice={args.voice} output={args.out}"
        return mock.AsyncMock(side_effect=fake)

    def test_out_with_play_plays_the_saved_take(self) -> None:
        player = mock.AsyncMock(return_value=None)  # None: it played
        with mock.patch.object(vr, "edge_file", self.edge_writes(self.out)), \
                mock.patch.object(vr, "find_file_player", return_value="/usr/bin/afplay"), \
                mock.patch.object(vr, "play_file", player):
            code, out, err = run_cli("--voice-gender", "female", "--out", str(self.out), "--play", "測試")
        self.assertEqual(code, 0, err)
        player.assert_called_once_with(self.out)
        self.assertIn("mode=edge-file", out)
        self.assertIn(f"play=after-save file={self.out}", out)

    def test_out_alone_stays_silent(self) -> None:
        with mock.patch.object(vr, "edge_file", self.edge_writes(self.out)), \
                mock.patch.object(vr, "play_file", must_not_run("play_file")):
            code, out, _ = run_cli("--voice-gender", "female", "--out", str(self.out), "測試")
        self.assertEqual(code, 0)
        self.assertNotIn("play=", out)

    def test_on_device_suffix_switch_is_found(self) -> None:
        caf = self.out.with_suffix(".caf")

        def neural(text, args):
            caf.write_bytes(b"caff")
            return True, f"mode=macos-neural voice=Shufen output={caf}"

        player = mock.AsyncMock(return_value=None)
        with mock.patch.object(vr, "macos_neural_file", neural), \
                mock.patch.object(vr, "find_file_player", return_value="/usr/bin/afplay"), \
                mock.patch.object(vr, "play_file", player):
            code, out, err = run_cli("--engine", "say", "--voice-gender", "female", "--out", str(self.out),
                                     "--play", "機密測試")
        self.assertEqual(code, 0, err)
        player.assert_called_once_with(caf)

    def test_dry_run_reports_without_playing(self) -> None:
        dry = mock.AsyncMock(return_value=(True, "dry-run mode=edge-file voice=zh-TW-YunJheNeural output=x"))
        with mock.patch.object(vr, "edge_file", dry), \
                mock.patch.object(vr, "find_file_player", return_value="/usr/bin/afplay"), \
                mock.patch.object(vr, "play_file", must_not_run("play_file")):
            code, out, _ = run_cli("--voice-gender", "male", "--dry-run", "--out", str(self.out), "--play", "測試")
        self.assertEqual(code, 0)
        self.assertIn("dry-run play=after-save player=afplay", out)

    def test_failed_take_or_missing_player_never_plays(self) -> None:
        with mock.patch.object(vr, "edge_file", mock.AsyncMock(return_value=(False, "edge-file-failed:X"))), \
                mock.patch.object(vr, "macos_local", mock.Mock(return_value=(False, "macos-neural-failed:Y"))), \
                mock.patch.object(vr, "play_file", must_not_run("play_file")):
            code, _, _ = run_cli("--voice-gender", "female", "--out", str(self.out), "--play", "測試")
        self.assertEqual(code, 1)
        with mock.patch.object(vr, "edge_file", self.edge_writes(self.out)), \
                mock.patch.object(vr, "find_file_player", return_value=None), \
                mock.patch.object(vr, "play_file", must_not_run("play_file")):
            code, _, err = run_cli("--voice-gender", "female", "--out", str(self.out), "--play", "測試")
        self.assertEqual(code, 0)
        self.assertIn("play=skipped reason=no-player", err)


def fake_edge_tts(audio: bytes = b"ID3fake") -> types.ModuleType:
    """An edge_tts stand-in: stream() yields one audio chunk, save() writes it. No network."""
    module = types.ModuleType("edge_tts")

    class Communicate:
        def __init__(self, text, voice, **_kwargs) -> None:
            self.text = text

        async def stream(self):
            yield {"type": "audio", "data": audio}

        async def save(self, path) -> None:
            Path(path).write_bytes(audio)

    module.Communicate = Communicate
    return module


class PlaybackFailureTests(unittest.TestCase):
    """2026-12-14: a take that did not play is reported and kept; no other engine voices it again.

    The upstream script counts a failed playback as a failure. Before this, play_file ignored the
    player's exit code, so a reply nobody heard still printed mode=edge-file and exited 0.
    """

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        patcher = mock.patch.object(vr.tempfile, "tempdir", str(self.dir))  # temp takes and kept copies
        patcher.start()
        self.addCleanup(patcher.stop)
        self.take = self.dir / "take.mp3"
        self.take.write_bytes(b"ID3data")

    def fake_player(self, name: str, code: int) -> str:
        """An executable called name that reads stdin and exits with code (real process, no audio)."""
        player = self.dir / "bin" / name
        player.parent.mkdir(exist_ok=True)
        player.write_text(f"#!/bin/sh\ncat >/dev/null 2>&1\nexit {code}\n", encoding="utf-8")
        player.chmod(0o755)
        return str(player)

    def kept(self, err: str) -> Path:
        path = Path(err.split("kept=", 1)[1].split()[0])
        self.addCleanup(path.unlink, missing_ok=True)
        return path

    def test_play_file_reports_why_it_did_not_play(self) -> None:
        with mock.patch.object(vr, "find_file_player", return_value=self.fake_player("afplay", 1)):
            self.assertEqual(play_now(self.take), "afplay-exit-1")
        with mock.patch.object(vr, "find_file_player", return_value=self.fake_player("mpv", 2)):
            self.assertEqual(play_now(self.take), "mpv-exit-2")
        with mock.patch.object(vr, "find_file_player", return_value=self.fake_player("afplay", 0)):
            self.assertIsNone(play_now(self.take))
        with mock.patch.object(vr, "find_file_player", return_value=None):
            self.assertEqual(play_now(self.take), "no-player")

    @unittest.skipUnless(os.path.exists("/usr/bin/afplay"), "macOS afplay only")
    def test_real_afplay_exits_1_on_a_file_it_cannot_open(self) -> None:
        """The real afplay (never one first on PATH), given text instead of audio: it cannot open it, so
        it exits 1 at once and makes no sound."""
        bad = self.dir / "bad.mp3"
        bad.write_bytes(b"not audio at all, just text")
        with mock.patch.object(vr, "find_file_player", return_value="/usr/bin/afplay"):
            self.assertEqual(play_now(bad), "afplay-exit-1")

    def test_edge_reply_that_does_not_play_stops_and_keeps_the_take(self) -> None:
        stream = mock.AsyncMock(return_value=(False, "edge-stream-player-failed:ffplay-exit-1"))
        with mock.patch.dict(sys.modules, {"edge_tts": fake_edge_tts()}), \
                mock.patch.object(vr, "edge_stream", stream), \
                mock.patch.object(vr, "play_file", return_value="afplay-exit-1"), \
                mock.patch.object(vr, "macos_local", must_not_run("macos_local")):
            code, out, err = run_cli("--voice-gender", "female", "測試")
        self.assertEqual(code, 1, err)
        self.assertEqual(out, "")  # no mode= success line
        self.assertIn("stop=play-failed engine=edge-file reason=afplay-exit-1 kept=", err)
        self.assertNotIn("fallback=macos", err)
        self.assertEqual(self.kept(err).read_bytes(), b"ID3fake")
        self.assertEqual([p.name for p in self.dir.iterdir() if p.name.startswith("voice-reply-")
                          and not p.name.startswith("voice-reply-unplayed-")], [])  # the temp take is gone

    def test_edge_reply_that_plays_still_succeeds(self) -> None:
        stream = mock.AsyncMock(return_value=(False, "no-stream-player"))
        with mock.patch.dict(sys.modules, {"edge_tts": fake_edge_tts()}), \
                mock.patch.object(vr, "edge_stream", stream), \
                mock.patch.object(vr, "play_file", return_value=None) as player:
            code, out, err = run_cli("--voice-gender", "male", "測試")
        self.assertEqual(code, 0, err)
        self.assertIn("mode=edge-file voice=zh-TW-YunJheNeural output=<temp>", out)
        player.assert_called_once()
        self.assertNotIn("play-failed", err)

    def test_gpu_take_that_does_not_play_never_reaches_the_next_engine(self) -> None:
        config = self.dir / "engines.json"
        ref = self.dir / "ref.wav"
        ref.write_bytes(b"RIFF")
        runner = "import sys; open(sys.argv[1], 'wb').write(b'RIFFdata')"
        config.write_text(json_dump({
            "ming": {"enabled": True, "command": [sys.executable, "-c", runner, "{out}"]},
            "narration_refs": {"female": {"ref_audio": str(ref), "ref_text": "參考"}},
        }), encoding="utf-8")
        with mock.patch.object(vr, "engines_config_path", return_value=config), \
                mock.patch.object(vr, "play_file", return_value="afplay-exit-1"), \
                mock.patch.object(vr, "breeze_file", must_not_run("breeze_file")), \
                mock.patch.object(vr, "edge_stream", must_not_run_async("edge_stream")):
            code, out, err = run_cli("--use", "narration", "--voice-gender", "female", "測試")
        self.assertEqual(code, 1, err)
        self.assertIn("stop=play-failed engine=ming-file reason=afplay-exit-1", err)
        self.assertEqual(self.kept(err).read_bytes(), b"RIFFdata")
        self.assertEqual(out, "")

    def test_mac_voice_that_does_not_play_does_not_switch_to_say(self) -> None:
        def speak(argv, **_kwargs):
            Path(argv[7]).write_bytes(b"caff")  # osascript -l JavaScript <js> speak <voice> <text> <out.caf> <limit>
            return subprocess.CompletedProcess(argv, 0, "frames=1", "")

        with mock.patch.object(vr.shutil, "which", return_value="/usr/bin/osascript"), \
                mock.patch.object(vr.subprocess, "run", side_effect=speak), \
                mock.patch.object(vr, "play_file", return_value="afplay-exit-1"), \
                mock.patch.object(vr, "say_fallback", must_not_run("say_fallback")):
            code, out, err = run_cli("--engine", "say", "--voice-gender", "female", "機密測試")
        self.assertEqual(code, 1, err)
        self.assertIn("stop=play-failed engine=macos-neural reason=afplay-exit-1", err)
        self.assertEqual(self.kept(err).suffix, ".caf")
        self.assertEqual(out, "")

    def test_out_with_play_reports_a_player_failure_but_keeps_exit_0(self) -> None:
        out_file = self.dir / "line.mp3"

        async def edge(text, args):
            out_file.write_bytes(b"ID3")
            return True, f"mode=edge-file voice={args.voice} output={args.out}"

        with mock.patch.object(vr, "edge_file", mock.AsyncMock(side_effect=edge)), \
                mock.patch.object(vr, "find_file_player", return_value="/usr/bin/afplay"), \
                mock.patch.object(vr, "play_file", return_value="afplay-exit-1"):
            code, out, err = run_cli("--voice-gender", "female", "--out", str(out_file), "--play", "測試")
        self.assertEqual(code, 0, err)  # the file --out asked for is there
        self.assertIn(f"play=skipped reason=afplay-exit-1 file={out_file}", err)
        self.assertNotIn("play=after-save", out)

    def test_stream_player_failure_is_named(self) -> None:
        args = Namespace(dry_run=False, voice="zh-TW-HsiaoChenNeural", rate="+0%", volume="+0%", pitch="+0Hz")
        player = self.fake_player("ffplay", 1)
        with mock.patch.dict(sys.modules, {"edge_tts": fake_edge_tts()}), \
                mock.patch.object(vr, "find_stream_player", return_value=[player]):
            ok, msg = asyncio.run(vr.edge_stream("測試", args))
        self.assertFalse(ok)
        self.assertEqual(msg, "edge-stream-player-failed:ffplay-exit-1")
        with mock.patch.dict(sys.modules, {"edge_tts": fake_edge_tts()}), \
                mock.patch.object(vr, "find_stream_player", return_value=[self.fake_player("mpv", 0)]):
            ok, msg = asyncio.run(vr.edge_stream("測試", args))
        self.assertTrue(ok, msg)
        self.assertIn("mode=edge-stream", msg)


def fake_edge_tts_chunks(chunks: int, size: int = 4096, fail_after: int | None = None) -> types.ModuleType:
    """edge_tts stand-in that streams many chunks (enough to fill a pipe); optionally fails midway."""
    module = types.ModuleType("edge_tts")

    class Communicate:
        def __init__(self, text, voice, **_kwargs) -> None:
            pass

        async def stream(self):
            for n in range(chunks):
                if fail_after is not None and n == fail_after:
                    raise RuntimeError("service closed the connection")
                yield {"type": "audio", "data": b"\xff" * size}

    module.Communicate = Communicate
    return module


def silent_wav(path: Path, seconds: float = 0.2) -> Path:
    import wave
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(16000)
        out.writeframes(b"\x00\x00" * int(16000 * seconds))
    return path


class PlayerReviewTests(unittest.TestCase):
    """2026-12-14 review: ffplay exits 0 when it cannot play; the player must not inherit stdin;
    a player that dies at once or by a signal is named; no player means no synthesis at all."""

    AUDIO_OPEN_FAILED = ("printf '\\033[2KNo more combinations to try, audio open failed\\n' >&2; "
                         "printf \"Failed to open file 'pipe:0' or configure filtergraph\\n\" >&2; exit 0")

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        patcher = mock.patch.object(vr.tempfile, "tempdir", str(self.dir))
        patcher.start()
        self.addCleanup(patcher.stop)
        self.args = Namespace(dry_run=False, voice="zh-TW-HsiaoChenNeural", rate="+0%", volume="+0%", pitch="+0Hz")
        self.count = 0

    def player(self, name: str, body: str) -> str:
        self.count += 1
        path = self.dir / f"bin{self.count}" / name
        path.parent.mkdir()
        path.write_text("#!/bin/sh\n" + body + "\n", encoding="utf-8")
        path.chmod(0o755)
        return str(path)

    def stream(self, player: str, edge: types.ModuleType) -> tuple[bool, str]:
        with mock.patch.dict(sys.modules, {"edge_tts": edge}), \
                mock.patch.object(vr, "find_stream_player", return_value=[player]):
            return asyncio.run(vr.edge_stream("測試", self.args))

    def test_ffplay_that_cannot_open_audio_but_exits_0_fails_the_file_route(self) -> None:
        take = silent_wav(self.dir / "take.wav")
        cases = ((self.AUDIO_OPEN_FAILED, "ffplay-audio-open-failed"),
                 ("echo 'x.mp3: Invalid data found when processing input' >&2; exit 0", "ffplay-invalid-data"),
                 ("echo 'x.mp3: No such file or directory' >&2; exit 0", "ffplay-no-such-file"),
                 ("printf '\\033[2K' >&2; exit 0", None))  # what a normal run leaves in the error log
        for body, want in cases:
            with self.subTest(want=want), \
                    mock.patch.object(vr, "find_file_player", return_value=self.player("ffplay", body)):
                self.assertEqual(play_now(take), want)

    def test_ffplay_that_cannot_open_audio_but_exits_0_fails_the_stream(self) -> None:
        ok, msg = self.stream(self.player("ffplay", "cat >/dev/null; " + self.AUDIO_OPEN_FAILED),
                              fake_edge_tts_chunks(3))
        self.assertFalse(ok)
        self.assertEqual(msg, "edge-stream-player-failed:ffplay-audio-open-failed")
        ok, msg = self.stream(self.player("ffplay", "cat >/dev/null; exit 0"), fake_edge_tts_chunks(3))
        self.assertTrue(ok, msg)

    @unittest.skipUnless(real_binary("ffplay"), "needs a real ffplay")
    def test_real_ffplay_with_an_audio_output_that_will_not_open(self) -> None:
        """Measured 2026-12-14: SDL's disk driver aimed at a missing folder; exit 0. No sound either way:
        SDL_AUDIODRIVER=disk sends the (silent) take to a file, never to a speaker."""
        take = silent_wav(self.dir / "take.wav")
        ffplay = real_binary("ffplay")
        with mock.patch.object(vr, "find_file_player", return_value=ffplay), \
                mock.patch.dict(os.environ, {"SDL_AUDIODRIVER": "disk",
                                             "SDL_DISKAUDIOFILE": str(self.dir / "missing" / "out.raw")}):
            self.assertEqual(play_now(take), "ffplay-audio-open-failed")
        with mock.patch.object(vr, "find_file_player", return_value=ffplay), \
                mock.patch.dict(os.environ, {"SDL_AUDIODRIVER": "disk",
                                             "SDL_DISKAUDIOFILE": str(self.dir / "out.raw")}):
            self.assertIsNone(play_now(take))  # played into a file: silent, and a success

    def test_file_player_gets_no_stdin(self) -> None:
        for name in ("afplay", "ffplay", "mpv"):
            spawn = fake_spawn()
            with self.subTest(player=name), \
                    mock.patch.object(vr, "find_file_player", return_value=f"/usr/bin/{name}"), \
                    mock.patch.object(vr, "audio_seconds", mock.AsyncMock(return_value=1.0)), \
                    mock.patch.object(vr.asyncio, "create_subprocess_exec", spawn):
                self.assertIsNone(play_now(self.dir / "take.mp3"))
                self.assertIs(spawn.call_args.kwargs["stdin"], subprocess.DEVNULL)

    def test_file_player_does_not_wait_on_an_open_stdin_pipe(self) -> None:
        """A player that reads stdin, while this process's stdin is a pipe that never closes."""
        read_end, write_end = os.pipe()
        self.addCleanup(os.close, write_end)
        saved = os.dup(0)
        self.addCleanup(os.close, saved)
        os.dup2(read_end, 0)
        os.close(read_end)
        self.addCleanup(os.dup2, saved, 0)
        player = self.player("afplay", "cat >/dev/null; exit 0")
        with mock.patch.object(vr, "find_file_player", return_value=player):
            self.assertIsNone(play_now(self.dir / "take.mp3"))

    def test_stream_player_that_dies_at_once_is_named_not_broken_pipe(self) -> None:
        cases = (("exit 1", "edge-stream-player-failed:ffplay-exit-1"),
                 ("head -c 1 >/dev/null; exit 0", "edge-stream-player-failed:ffplay-stopped-early"),
                 ("cat >/dev/null; kill -TERM $$", "edge-stream-player-failed:ffplay-signal-15"))
        for body, want in cases:
            with self.subTest(body=body):
                ok, msg = self.stream(self.player("ffplay", body), fake_edge_tts_chunks(40))
                self.assertFalse(ok)
                self.assertEqual(msg, want)

    def test_each_chunk_reaches_the_player_before_the_next_one(self) -> None:
        """Python 3.14's 128 KiB pipe buffer held a short reply back until the stream ended."""
        received = self.dir / "received.bin"
        seen = []
        module = types.ModuleType("edge_tts")

        class Communicate:
            def __init__(self, text, voice, **_kwargs) -> None:
                pass

            async def stream(self):
                yield {"type": "audio", "data": b"\xff" * 6000}  # about one second of Edge audio
                for _ in range(50):  # give the player up to 2.5 s to receive it
                    await asyncio.sleep(0.05)
                    if received.is_file() and received.stat().st_size:
                        break
                seen.append(received.stat().st_size if received.is_file() else 0)
                yield {"type": "audio", "data": b"\xff" * 6000}

        module.Communicate = Communicate
        ok, msg = self.stream(self.player("ffplay", f"cat > '{received}'"), module)
        self.assertTrue(ok, msg)
        self.assertEqual(seen, [6000])
        self.assertEqual(received.stat().st_size, 12000)

    def test_failed_stream_waits_for_the_player_and_kills_a_stubborn_one(self) -> None:
        procs = []
        real_popen = subprocess.Popen

        def popen(*a, **kw):
            procs.append(real_popen(*a, **kw))
            return procs[-1]

        stubborn = self.player("ffplay", "trap '' TERM; exec sleep 30")
        with mock.patch.object(vr.subprocess, "Popen", side_effect=popen), \
                mock.patch.object(vr, "PLAYER_STOP_SECONDS", 0.2):
            ok, msg = self.stream(stubborn, fake_edge_tts_chunks(5, fail_after=1))
        self.assertFalse(ok)
        self.assertIn("edge-stream-failed:RuntimeError", msg)
        self.assertIsNotNone(procs[0].returncode)  # reaped, not left running

    def test_no_player_stops_before_any_engine(self) -> None:
        with mock.patch.object(vr, "find_file_player", return_value=None), \
                mock.patch.object(vr, "edge_stream", must_not_run_async("edge_stream")), \
                mock.patch.object(vr, "edge_file", must_not_run_async("edge_file")), \
                mock.patch.object(vr, "breeze_file", must_not_run("breeze_file")), \
                mock.patch.object(vr, "macos_local", must_not_run("macos_local")):
            for argv in (["--voice-gender", "female", "測試"],
                         ["--engine", "breeze", "--voice-gender", "male", "測試"],
                         ["--engine", "say", "--voice-gender", "female", "機密測試"],
                         ["--voice-gender", "female", "--dry-run", "測試"]):
                with self.subTest(argv=argv):
                    code, out, err = run_cli(*argv)
                    self.assertEqual(code, 1)
                    self.assertIn("stop=play-failed reason=no-player", err)
                    self.assertEqual(out, "")

    def test_no_player_check_skips_out_and_an_explicit_say_voice(self) -> None:
        with mock.patch.object(vr, "find_file_player", return_value=None):
            with mock.patch.object(vr, "edge_file", mock.AsyncMock(return_value=(True, "mode=edge-file voice=x"))):
                code, _, err = run_cli("--voice-gender", "female", "--out", str(self.dir / "a.mp3"), "測試")
            self.assertEqual(code, 0, err)
            with mock.patch.object(vr, "say_fallback", mock.Mock(return_value=(True, "mode=say voice=Meijia"))):
                code, _, err = run_cli("--engine", "say", "--say-voice", "Meijia", "測試")
            self.assertEqual(code, 0, err)

    def test_when_no_copy_was_kept_the_message_does_not_point_to_one(self) -> None:
        with mock.patch.dict(sys.modules, {"edge_tts": fake_edge_tts()}), \
                mock.patch.object(vr, "edge_stream", mock.AsyncMock(return_value=(False, "no-stream-player"))), \
                mock.patch.object(vr, "play_file", return_value="afplay-exit-1"), \
                mock.patch.object(vr, "keep_unplayed", return_value="none"):
            code, _, err = run_cli("--voice-gender", "female", "測試")
        self.assertEqual(code, 1)
        self.assertIn("kept=none", err)
        self.assertIn("No copy could be kept", err)
        self.assertNotIn("play the kept file", err)

    def test_help_says_a_failed_play_after_save_keeps_exit_0(self) -> None:
        result = subprocess.run([sys.executable, str(SCRIPT), "--help"], capture_output=True, text=True,
                                encoding="utf-8", stdin=subprocess.DEVNULL, check=False)
        self.assertEqual(result.returncode, 0)
        self.assertIn("play=skipped", " ".join(result.stdout.split()))
        self.assertIn("play=skipped reason=... and the exit code stays 0", " ".join(vr.__doc__.split()))


class ThirdReviewTests(unittest.TestCase):
    """2026-12-14 second review: stale --play file, empty takes, an open stdin that keeps quiet,
    a stream player that cannot start or is cancelled, a closed stdin, a failed keep copy."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        patcher = mock.patch.object(vr.tempfile, "tempdir", str(self.dir))
        patcher.start()
        self.addCleanup(patcher.stop)
        self.args = Namespace(dry_run=False, voice="zh-TW-HsiaoChenNeural", rate="+0%", volume="+0%", pitch="+0Hz")

    def test_play_after_save_plays_the_reported_output_not_an_older_file(self) -> None:
        out = self.dir / "reply.mp3"
        out.write_bytes(b"ID3 old take from yesterday")
        caf = out.with_suffix(".caf")

        def neural(text, args):  # no ffmpeg: the on-device route saves .caf next to the old .mp3
            caf.write_bytes(b"caff new")
            return True, f"mode=macos-neural voice=Shufen output={caf}"

        player = mock.AsyncMock(return_value=None)
        with mock.patch.object(vr, "macos_neural_file", neural), \
                mock.patch.object(vr, "find_file_player", return_value="/usr/bin/afplay"), \
                mock.patch.object(vr, "play_file", player):
            code, out_text, err = run_cli("--engine", "say", "--voice-gender", "female", "--out", str(out),
                                          "--play", "機密測試")
        self.assertEqual(code, 0, err)
        player.assert_called_once_with(caf)
        self.assertIn(f"play=after-save file={caf}", out_text)

    def test_play_after_save_without_a_reported_output_does_not_play(self) -> None:
        out = self.dir / "reply.mp3"
        out.write_bytes(b"ID3 old take from yesterday")
        with mock.patch.object(vr, "edge_file", mock.AsyncMock(return_value=(True, "mode=edge-file voice=x"))), \
                mock.patch.object(vr, "find_file_player", return_value="/usr/bin/afplay"), \
                mock.patch.object(vr, "play_file", must_not_run("play_file")):
            code, _, err = run_cli("--voice-gender", "female", "--out", str(out), "--play", "測試")
        self.assertEqual(code, 0)
        self.assertIn("play=skipped reason=output-not-reported", err)

    def elevenlabs_returning(self, chunks: list[bytes]) -> dict[str, types.ModuleType]:
        class Client:
            def __init__(self, api_key: str) -> None:
                self.text_to_speech = types.SimpleNamespace(convert=lambda **_kw: iter(chunks))

        package, client = types.ModuleType("elevenlabs"), types.ModuleType("elevenlabs.client")
        client.ElevenLabs = Client
        package.client = client
        return {"elevenlabs": package, "elevenlabs.client": client}

    def test_elevenlabs_take_with_no_audio_is_an_engine_failure(self) -> None:
        edge = mock.AsyncMock(return_value=(True, "mode=edge-stream voice=x"))
        config = self.dir / "engines.json"
        config.write_text(json_dump({"elevenlabs_default_voice_ids": {"female": "v1"}}), encoding="utf-8")
        for extra in ([], ["--out", str(self.dir / "line.mp3")]):
            with self.subTest(extra=extra), \
                    mock.patch.dict(sys.modules, self.elevenlabs_returning([])), \
                    mock.patch.object(vr, "load_elevenlabs_api_key", return_value=FAKE_KEY), \
                    mock.patch.object(vr, "engines_config_path", return_value=config), \
                    mock.patch.object(vr, "edge_stream", edge), \
                    mock.patch.object(vr, "edge_file", mock.AsyncMock(return_value=(True, "mode=edge-file voice=x"))), \
                    mock.patch.object(vr, "play_file", must_not_run("play_file")):
                code, out, err = run_cli("--engine", "elevenlabs", "--elevenlabs", "api-default",
                                         "--voice-gender", "female", *extra, "測試")
            self.assertEqual(code, 0, err)
            self.assertIn("fallback=edge reason=elevenlabs-no-output", err)
            self.assertNotIn("stop=play-failed", err)

    def test_breeze_take_with_no_audio_is_an_engine_failure(self) -> None:
        class Client:
            def __init__(self, api_key: str) -> None:
                self.text_to_speech = types.SimpleNamespace(convert=lambda *_a, **_k: types.SimpleNamespace(content=b""))

        fake = types.ModuleType("breeze_blue")
        fake.BreezeBlue = Client
        fake.BillingInsufficientCreditsError = type("BillingInsufficientCreditsError", (Exception,), {})
        for out in (None, str(self.dir / "line.mp3")):
            args = Namespace(dry_run=False, out=out, breeze_profile=None, breeze_model=None, breeze_language="zh",
                             breeze_speaker_boost=False, voice_gender="male")
            with self.subTest(out=out), mock.patch.dict(sys.modules, {"breeze_blue": fake}), \
                    mock.patch.object(vr, "load_breeze_api_key", return_value=FAKE_KEY), \
                    mock.patch.object(vr, "resolve_breeze_voice_id", return_value="voc_x"), \
                    mock.patch.object(vr, "play_file", must_not_run("play_file")):
                self.assertEqual(vr.breeze_file("測試", args), (False, "breeze-no-output"))

    def test_voxcpm2_run_that_writes_nothing_is_an_engine_failure(self) -> None:
        (self.dir / ".venv/bin").mkdir(parents=True)
        (self.dir / ".venv/bin/python").write_text("", encoding="utf-8")
        config = self.dir / "engines.json"
        config.write_text('{"voxcpm2": {"enabled": true}}', encoding="utf-8")
        for out in (None, str(self.dir / "line.wav")):
            args = Namespace(local_clone_consent=True, breeze_profile="P", dry_run=False, out=out)
            with self.subTest(out=out), mock.patch.object(vr, "engines_config_path", return_value=config), \
                    mock.patch.dict(os.environ, {"VOXCPM2_HOME": str(self.dir), "VOICE_REPLY_VOXCPM2_DEVICE": ""}), \
                    mock.patch.object(vr.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, "", "")), \
                    mock.patch.object(vr, "play_file", must_not_run("play_file")):
                self.assertEqual(vr.voxcpm2_clone_file("測試", args), (False, "voxcpm2-no-output"))

    def test_stdin_that_sends_text_but_stays_open_uses_what_arrived(self) -> None:
        import threading
        read_end, write_end = os.pipe()
        stdin = io.TextIOWrapper(io.open(read_end, "rb"), encoding="utf-8")
        self.addCleanup(stdin.close)
        os.write(write_end, "測試文字".encode("utf-8"))  # sent, but the pipe is not closed
        result = {}

        def read() -> None:
            try:
                result["text"] = vr.read_stdin()
            except Exception as exc:  # noqa: BLE001 - reported below
                result["error"] = exc

        err = io.StringIO()  # the note=stdin-quiet line (EveningFixTests checks it)
        with mock.patch.object(vr.sys, "stdin", stdin), mock.patch.object(vr, "STDIN_WAIT_SECONDS", 0.3), \
                mock.patch.object(vr.sys, "stderr", err):
            worker = threading.Thread(target=read, daemon=True)
            worker.start()
            worker.join(timeout=5)
            stuck = worker.is_alive()
            os.close(write_end)  # lets a stuck read finish either way
            worker.join(timeout=5)
        self.assertFalse(stuck, "read_stdin waited on a pipe that stopped sending")
        self.assertEqual(result, {"text": "測試文字"})

    def test_stream_player_that_cannot_start_falls_back(self) -> None:
        player = self.dir / "ffplay"
        player.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        player.chmod(0o644)  # found, but not executable
        with mock.patch.dict(sys.modules, {"edge_tts": fake_edge_tts()}), \
                mock.patch.object(vr, "find_stream_player", return_value=[str(player)]):
            ok, msg = asyncio.run(vr.edge_stream("測試", self.args))
        self.assertFalse(ok)
        self.assertTrue(msg.startswith("edge-stream-player-failed:ffplay-failed:"), msg)

    def test_closed_stdin_counts_as_no_text(self) -> None:
        with mock.patch.object(vr.sys, "stdin", None), \
                mock.patch.object(vr, "edge_stream", must_not_run_async("edge_stream")):
            code, _, err = run_cli("--voice-gender", "female")
        self.assertEqual(code, 2)
        self.assertIn("No text provided", err)

    def test_failed_keep_copy_leaves_no_empty_file(self) -> None:
        take = self.dir / "take.mp3"
        take.write_bytes(b"ID3data")
        with mock.patch.object(vr.shutil, "copyfile", side_effect=OSError(28, "No space left on device")):
            self.assertEqual(vr.keep_unplayed(take), "none")
        self.assertEqual([p.name for p in self.dir.iterdir() if p.name.startswith("voice-reply-unplayed-")], [])

    def test_cancelled_stream_stops_and_reaps_the_player(self) -> None:
        player = self.dir / "ffplay"
        player.write_text("#!/bin/sh\ncat >/dev/null\nexit 0\n", encoding="utf-8")
        player.chmod(0o755)
        procs = []
        real_popen = subprocess.Popen
        self.addCleanup(lambda: [(p.kill(), p.wait()) for p in procs if p.poll() is None])

        def popen(*a, **kw):
            procs.append(real_popen(*a, **kw))
            return procs[-1]

        async def main() -> None:
            task = asyncio.create_task(vr.edge_stream("測試", self.args))
            await asyncio.sleep(0.3)
            task.cancel()
            with self.assertRaises(asyncio.CancelledError):
                await task

        slow = types.ModuleType("edge_tts")

        class Communicate:
            def __init__(self, *_a, **_k) -> None:
                pass

            async def stream(self):
                for _ in range(100):
                    await asyncio.sleep(0.1)
                    yield {"type": "audio", "data": b"\xff" * 100}

        slow.Communicate = Communicate
        with mock.patch.dict(sys.modules, {"edge_tts": slow}), \
                mock.patch.object(vr, "find_stream_player", return_value=[str(player)]), \
                mock.patch.object(vr.subprocess, "Popen", side_effect=popen):
            asyncio.run(main())
        self.assertIsNotNone(procs[0].returncode)  # stopped and reaped, not left running
        self.assertTrue(procs[0].stdin.closed)

    def test_file_player_mpv_does_not_keep_the_window_open(self) -> None:
        spawn = fake_spawn()
        with mock.patch.object(vr, "find_file_player", return_value="/usr/bin/mpv"), \
                mock.patch.object(vr, "audio_seconds", mock.AsyncMock(return_value=1.0)), \
                mock.patch.object(vr.asyncio, "create_subprocess_exec", spawn):
            self.assertIsNone(play_now(self.dir / "take.mp3"))
        self.assertIn("--keep-open=no", spawn.call_args.args)


class TextInputTests(unittest.TestCase):
    """2026-12-14: --file and stdin are UTF-8 whatever the locale; a BOM is dropped (upstream decodes UTF-8)."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.spoken = []

        async def edge(text, args):
            self.spoken.append(text)
            return True, "mode=edge-stream voice=x"

        self.edge = mock.AsyncMock(side_effect=edge)

    def file_with(self, data: bytes) -> str:
        path = self.dir / "script.txt"
        path.write_bytes(data)
        return str(path)

    def test_bom_is_dropped_from_a_file(self) -> None:
        with mock.patch.object(vr, "edge_stream", self.edge):
            code, _, err = run_cli("--voice-gender", "female", "--file",
                                   self.file_with("\ufeff測試文字\n".encode("utf-8")))
        self.assertEqual(code, 0, err)
        self.assertEqual(self.spoken, ["測試文字"])

    def test_a_file_with_only_a_bom_is_empty(self) -> None:
        with mock.patch.object(vr, "edge_stream", must_not_run_async("edge_stream")):
            code, _, err = run_cli("--voice-gender", "female", "--file", self.file_with(b"\xef\xbb\xbf\n"))
        self.assertEqual(code, 2)
        self.assertIn("No text provided", err)

    def test_non_utf8_or_missing_file_is_a_usage_error(self) -> None:
        with mock.patch.object(vr, "edge_stream", must_not_run_async("edge_stream")):
            code, _, err = run_cli("--voice-gender", "female", "--file", self.file_with("測試".encode("big5")))
            self.assertEqual(code, 2)
            self.assertIn("text-not-utf8:--file", err)
            code, _, err = run_cli("--voice-gender", "female", "--file", str(self.dir / "missing.txt"))
            self.assertEqual(code, 2)
            self.assertIn("text-file-unreadable:", err)

    def test_stdin_bytes_are_decoded_as_utf8(self) -> None:
        class BytesStdin(io.StringIO):
            def __init__(self, data: bytes) -> None:
                super().__init__(data.decode("latin-1"))  # what a non-UTF-8 text layer would hand over
                self.buffer = io.BytesIO(data)

            def isatty(self) -> bool:
                return False

        with mock.patch.object(vr.sys, "stdin", BytesStdin("\ufeff測試".encode("utf-8"))), \
                mock.patch.object(vr, "edge_stream", self.edge):
            code, _, err = run_cli("--voice-gender", "female")
        self.assertEqual(code, 0, err)
        self.assertEqual(self.spoken, ["測試"])

    def test_bad_byte_position_counts_the_bom(self) -> None:
        bad = "測".encode("utf-8") + b"\xa4"  # the bad byte sits at offset 3
        for data, where in ((bad, 3), (b"\xef\xbb\xbf" + bad, 6)):
            with self.subTest(where=where), self.assertRaises(vr.TextError) as caught:
                vr.decode_text(data, "--file")
            self.assertIn(f"(byte {where})", str(caught.exception))

    def test_argument_with_bytes_that_are_not_utf8_is_a_usage_error(self) -> None:
        with mock.patch.object(vr, "edge_stream", must_not_run_async("edge_stream")):
            code, _, err = run_cli("--voice-gender", "female", "測\udca4試")  # what surrogateescape makes of 0xA4
        self.assertEqual(code, 2)
        self.assertIn("text-not-utf8:argument (character 1)", err)
        env = {k: v for k, v in os.environ.items() if not k.startswith("VOICE_REPLY_")}
        result = subprocess.run([sys.executable, str(SCRIPT), "--voice-gender", "female", "--dry-run",
                                 "測".encode("utf-8") + b"\xa4"], capture_output=True, env=env,
                                stdin=subprocess.DEVNULL, check=False)
        self.assertEqual(result.returncode, 2, result.stderr.decode("utf-8", "replace"))
        self.assertIn(b"text-not-utf8:argument", result.stderr)
        self.assertNotIn(b"Traceback", result.stderr)

    def pipe_stdin(self) -> tuple[io.TextIOWrapper, int]:
        """A real pipe as stdin (fileno, isatty False); returns it and the write end."""
        read_end, write_end = os.pipe()
        stdin = io.TextIOWrapper(io.open(read_end, "rb"), encoding="utf-8")
        self.addCleanup(stdin.close)
        return stdin, write_end

    def test_open_stdin_that_sends_nothing_stops_instead_of_waiting_forever(self) -> None:
        stdin, write_end = self.pipe_stdin()
        self.addCleanup(os.close, write_end)  # never written, never closed during the run
        with mock.patch.object(vr.sys, "stdin", stdin), mock.patch.object(vr, "STDIN_WAIT_SECONDS", 0.2), \
                mock.patch.object(vr, "edge_stream", must_not_run_async("edge_stream")):
            code, _, err = run_cli("--voice-gender", "female")
        self.assertEqual(code, 2)
        self.assertIn("text-missing:stdin sent nothing", err)

    def test_piped_text_still_reads_through_the_wait(self) -> None:
        stdin, write_end = self.pipe_stdin()
        os.write(write_end, "\ufeff管線測試".encode("utf-8"))
        os.close(write_end)
        with mock.patch.object(vr.sys, "stdin", stdin), mock.patch.object(vr, "STDIN_WAIT_SECONDS", 0.2), \
                mock.patch.object(vr, "edge_stream", self.edge):
            code, _, err = run_cli("--voice-gender", "female")
        self.assertEqual(code, 0, err)
        self.assertEqual(self.spoken, ["管線測試"])

    def test_real_process_with_a_latin1_text_layer_still_reads_chinese(self) -> None:
        env = {k: v for k, v in os.environ.items() if not k.startswith("VOICE_REPLY_")}
        env["PYTHONIOENCODING"] = "latin-1"  # before the fix sys.stdin.read() garbled the text
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--voice-gender", "female", "--dry-run"],
            input="逐家好，今仔日欲學啥物？".encode("utf-8"), capture_output=True, env=env, check=False,
        )
        self.assertEqual(result.returncode, vr.TAIGI_ASK_EXIT, result.stderr.decode("utf-8", "replace"))
        self.assertIn(b"stop=taigi-ask", result.stderr)


class EdgeHintTests(unittest.TestCase):
    def test_closed_before_audio_gets_a_rate_limit_hint(self) -> None:
        class NoAudioReceived(Exception):
            pass

        class ConnectionClosedBeforeAudio(NoAudioReceived):
            pass

        msg = vr.edge_error("edge-file-failed", ConnectionClosedBeforeAudio("closed before any audio"))
        self.assertIn("edge-file-failed:ConnectionClosedBeforeAudio:", msg)
        self.assertIn("hint=edge-closed-before-audio-after-retries:rate-limited-or-busy-voice", msg)
        self.assertNotIn("hint=edge-closed", vr.edge_error("edge-file-failed", NoAudioReceived("none")))

    def test_real_edge_tts_exception_class(self) -> None:
        try:
            from edge_tts.exceptions import ConnectionClosedBeforeAudio
        except ImportError:
            self.skipTest("edge-tts is not installed for this Python")
        msg = vr.edge_error("edge-stream-failed", ConnectionClosedBeforeAudio("closed"))
        self.assertIn("hint=edge-closed-before-audio-after-retries", msg)


class ConnectionClosedBeforeAudio(Exception):
    """Named like edge-tts's own class, which voice_reply recognises by name."""


def flaky_edge_tts(works, broken=ConnectionClosedBeforeAudio) -> types.ModuleType:
    """edge_tts stand-in: only a text `works(text)` accepts gives audio. Records every text it was sent."""
    module = types.ModuleType("edge_tts")
    module.sent, module.takes = [], []

    class Communicate:
        def __init__(self, text, voice, **_kwargs) -> None:
            self.text, self.max_retries = text, 2
            self.texts = (part for part in [text])  # a generator in edge-tts 7.4.3: it has no len()
            module.sent.append(text)
            module.takes.append(self)

        async def stream(self):
            if not works(self.text):
                raise broken("closed")
            yield {"type": "SentenceBoundary"}
            yield {"type": "audio", "data": b"ID3fake"}

        async def save(self, path) -> None:
            Path(path).write_bytes(b"part")
            if not works(self.text):
                raise broken("closed")
            Path(path).write_bytes(b"ID3fake")

    module.Communicate = Communicate
    return module


class EdgeRespellTests(unittest.TestCase):
    """2026-12-27: a text Edge closes on is sent again with extra spaces, never with other words."""

    def setUp(self) -> None:
        patcher = mock.patch.object(vr, "EDGE_RETRY_PAUSE", 0)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.args = argparse.Namespace(voice="zh-TW-YunJheNeural", rate="+0%", volume="+0%", pitch="+0Hz")

    def collect(self, edge, text="下載完成。") -> list:
        async def run():
            return [chunk async for chunk in vr.edge_audio(edge, text, self.args)]
        return asyncio.run(run())

    def test_spellings_keep_every_word_and_differ_from_each_other(self) -> None:
        for text in ("下載完成。", "找到兩個問題，都修好了。", "Hello Arry, done.", "早安，Arry。", "測試", "第一行\n第二行。", "Done"):
            with self.subTest(text=text):
                spelled = [vr.edge_spelling(text, n) for n in range(8)]
                self.assertEqual(spelled[0], text)
                self.assertEqual(len({s.strip() for s in spelled}), 8)  # edge-tts strips the ends
                for one in spelled:
                    self.assertEqual(re.sub(r"[ 。]", "", one), re.sub(r"[ 。]", "", text))
        self.assertEqual(vr.edge_spelling("一。二。", 2), "一。二  。")
        self.assertEqual(vr.edge_spelling("Hello Arry", 1), "Hello  Arry")
        self.assertEqual(vr.edge_spelling("測試", 1), "測試。")
        # a space inside a time or an amount is heard: 3 ：30 was read as "three, thirty" (2026-12-27)
        self.assertEqual(vr.edge_spelling("下午3：30開會", 1), "下午3：30開會。")
        self.assertEqual(vr.edge_spelling("共1，200元", 2), "共1，200元 。")
        self.assertEqual(vr.edge_spelling("好，下午3：30開會", 1), "好 ，下午3：30開會")
        self.assertEqual(vr.edge_spelling("第3，好", 1), "第3 ，好")

    def test_a_working_text_is_sent_once_and_unchanged(self) -> None:
        edge = flaky_edge_tts(lambda text: True)
        self.assertEqual(len(self.collect(edge)), 1)
        self.assertEqual(edge.sent, ["下載完成。"])

    def test_a_closed_connection_is_tried_again_respelled(self) -> None:
        edge = flaky_edge_tts(lambda text: "  " in text)
        self.assertEqual([c["data"] for c in self.collect(edge)], [b"ID3fake"])
        self.assertEqual(edge.sent, ["下載完成。", "下載完成 。", "下載完成  。"])
        self.assertEqual({take.max_retries for take in edge.takes}, {0})  # one request per try

    def test_a_long_text_is_sent_once_with_the_retries_of_edge_tts(self) -> None:
        for text in ("很長的一段。" * 300, "a & b < c > " * 200):  # the second is long only after escaping
            with self.subTest(text=text[:8]):
                edge = flaky_edge_tts(lambda _text: False)
                self.args.edge_spellings_tried = 0
                with self.assertRaises(ConnectionClosedBeforeAudio):
                    self.collect(edge, text)
                self.assertEqual(edge.sent, [text])
                self.assertEqual(edge.takes[0].max_retries, 2)

    def test_the_same_args_start_over_on_the_next_call(self) -> None:
        edge = flaky_edge_tts(lambda text: True)
        with tempfile.TemporaryDirectory() as temp, mock.patch.dict(sys.modules, {"edge_tts": edge}), \
                contextlib.redirect_stdout(io.StringIO()):
            with mock.patch.object(sys, "argv", ["voice-reply", "--engine", "edge", "--no-fallback", "--voice-gender",
                                                 "male", "--out", str(Path(temp) / "take.mp3"), "下載完成。"]):
                args = vr.parse_args()
            for _ in range(3):
                self.assertEqual(asyncio.run(vr.speak(args)), 0)
        self.assertEqual(edge.sent, ["下載完成。"] * 3)

    def test_the_installed_edge_tts_takes_the_same_settings(self) -> None:
        try:
            import edge_tts
        except ImportError:
            self.skipTest("edge-tts is not installed for this Python")

        async def first():
            async for take, _last in vr.edge_takes(edge_tts, "下載完成。", self.args):
                return take
        take = asyncio.run(first())
        self.assertEqual(take.max_retries, 0)  # the attribute its stream() reads
        whole = "很長的一段。" * 160
        self.assertLess(len(whole.encode("utf-8")), vr.EDGE_ONE_REQUEST)
        self.assertEqual(len(list(edge_tts.Communicate(whole, "zh-TW-YunJheNeural").texts)), 1)

    def test_other_failures_and_a_break_after_sound_are_not_tried_again(self) -> None:
        edge = flaky_edge_tts(lambda text: False, broken=RuntimeError)
        with self.assertRaises(RuntimeError):
            self.collect(edge)
        self.assertEqual(len(edge.sent), 1)

        edge = flaky_edge_tts(lambda text: True)

        async def breaks(_self):
            yield {"type": "audio", "data": b"half"}
            raise ConnectionClosedBeforeAudio("second request")
        edge.Communicate.stream = breaks
        self.args.edge_spellings_tried = 0
        with self.assertRaises(ConnectionClosedBeforeAudio):
            self.collect(edge)
        self.assertEqual(len(edge.sent), 1)  # half was heard: sending it again would say it twice

    def test_the_file_step_goes_on_with_new_spellings_after_a_failed_stream(self) -> None:
        edge = flaky_edge_tts(lambda text: text.count(" ") == vr.EDGE_TRIES + 1)
        with self.assertRaises(ConnectionClosedBeforeAudio):
            self.collect(edge)
        self.assertEqual(len(edge.sent), vr.EDGE_TRIES)
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "take.mp3"
            asyncio.run(vr.edge_save(edge, "下載完成。", self.args, target))
            self.assertEqual(target.read_bytes(), b"ID3fake")
        self.assertEqual(len(edge.sent), len(set(edge.sent)))  # no request was repeated
        self.assertEqual(len(edge.sent), vr.EDGE_TRIES + 2)

    def test_the_command_reports_the_failure_only_after_every_try(self) -> None:
        edge = flaky_edge_tts(lambda text: False)
        with tempfile.TemporaryDirectory() as temp, mock.patch.dict(sys.modules, {"edge_tts": edge}):
            target = Path(temp) / "take.mp3"
            code, _out, err = run_cli("--engine", "edge", "--no-fallback", "--voice-gender", "male", "--out", str(target), "下載完成。")
            self.assertEqual(code, 1)
            self.assertFalse(target.exists())
            self.assertEqual(os.listdir(temp), [])
        self.assertIn("hint=edge-closed-before-audio-after-retries", err)
        self.assertEqual(len(edge.sent), vr.EDGE_TRIES)


class BreezeSpeakerBoostTests(unittest.TestCase):
    """2026-11-13: --breeze-speaker-boost sends voice_settings.use_speaker_boost; off by default."""

    def _convert_kwargs(self, boost: bool) -> tuple[dict, str]:
        captured: dict = {}

        class FakeClient:
            def __init__(self, api_key: str) -> None:
                def convert(voice_id: str, **kwargs):
                    captured.update(kwargs)
                    return types.SimpleNamespace(content=b"ID3fake")
                self.text_to_speech = types.SimpleNamespace(convert=convert)

        fake = types.ModuleType("breeze_blue")
        fake.BreezeBlue = FakeClient
        fake.BillingInsufficientCreditsError = type("BillingInsufficientCreditsError", (Exception,), {})
        with tempfile.TemporaryDirectory() as tmp:
            args = Namespace(
                dry_run=False, out=str(Path(tmp) / "x.mp3"), breeze_profile="Someone",
                breeze_model=None, breeze_language="zh", breeze_speaker_boost=boost, voice_gender="male",
            )
            with mock.patch.dict(sys.modules, {"breeze_blue": fake}), \
                    mock.patch.object(vr, "load_breeze_api_key", return_value=FAKE_KEY), \
                    mock.patch.object(vr, "resolve_breeze_voice_id", return_value="voc_private"):
                ok, out = vr.breeze_file("測試", args)
        self.assertTrue(ok, out)
        return captured, out

    def test_boost_on_sends_voice_settings(self) -> None:
        kwargs, out = self._convert_kwargs(True)
        self.assertEqual(kwargs.get("voice_settings"), {"use_speaker_boost": True})
        self.assertIn("speaker_boost=on", out)
        self.assertNotIn("voc_private", out)

    def test_boost_off_keeps_previous_request(self) -> None:
        kwargs, out = self._convert_kwargs(False)
        self.assertIsNone(kwargs.get("voice_settings"))
        self.assertIn("speaker_boost=off", out)

    def test_boost_from_environment(self) -> None:
        with mock.patch.object(sys, "argv", ["voice_reply.py", "--voice-gender", "male", "x"]), \
                mock.patch.dict(os.environ, {"VOICE_REPLY_BREEZE_SPEAKER_BOOST": "1"}):
            self.assertTrue(vr.parse_args().breeze_speaker_boost)


class Drama3MlxTests(unittest.TestCase):
    """Local Drama 3 on a 48GB+ Apple Silicon Mac: media-asset-kit runs it, no server, text stays here."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        ref = self.dir / "ref.wav"
        ref.write_bytes(b"RIFF0000WAVE")
        self.config = {"local": {"server": "mlx", "female": {
            "name": "設計女聲", "ref_audio": str(ref), "ref_text": "參考句", "consent": True}}}
        engines = self.dir / "engines.json"
        engines.write_text("{}", encoding="utf-8")  # never read this machine's own engines.json
        patcher = mock.patch.object(vr, "engines_config_path", return_value=engines)
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_local(self, *extra: str, runner=None):
        with contextlib.ExitStack() as stack:
            stack.enter_context(mock.patch.object(vr, "load_drama3_config", return_value=self.config))
            stack.enter_context(mock.patch.object(vr, "drama3_request", must_not_run("drama3_request")))
            stack.enter_context(mock.patch.object(vr, "edge_file", must_not_run_async("edge_file")))
            stack.enter_context(mock.patch.object(vr, "edge_stream", must_not_run_async("edge_stream")))
            if runner:
                stack.enter_context(mock.patch.object(vr.subprocess, "run", side_effect=runner))
            return run_cli("--engine", "drama3", "--drama3-backend", "local", "--voice-gender", "female",
                           *extra, "[開心] 測試")

    def test_dry_run_reports_this_machine(self) -> None:
        code, out, _ = self.run_local("--dry-run")
        self.assertEqual(code, 0)
        self.assertIn("server=mlx host=this-machine", out)

    def test_runs_media_kit_and_saves_the_take(self) -> None:
        calls = []

        def runner(argv, **_kw):
            calls.append(argv)
            Path(argv[argv.index("--out") + 1]).write_bytes(b"RIFFdata")
            return subprocess.CompletedProcess(argv, 0, "", "")

        target = self.dir / "line.wav"
        code, out, _ = self.run_local("--out", str(target), runner=runner)
        self.assertEqual(code, 0)
        self.assertTrue(target.is_file())
        self.assertEqual(len(calls), 1)
        self.assertTrue(calls[0][1].endswith("media-asset-kit/scripts/media_kit.py"))
        self.assertEqual(calls[0][2], "drama3")
        self.assertIn("[開心] 測試", calls[0])  # Drama 3 cues reach the model untouched
        self.assertIn("server=mlx host=this-machine", out)
        self.assertEqual([p for p in self.dir.iterdir() if p.name.startswith(".voice-reply-")], [])

    def test_failure_falls_back_to_the_mac_voice_only(self) -> None:
        def runner(argv, **_kw):
            return subprocess.CompletedProcess(argv, 1, "", "STOP：ACE-Step 伺服器還開著")

        with mock.patch.object(vr, "macos_local", return_value=(True, "mode=macos")) as mac:
            code, _, err = self.run_local("--out", str(self.dir / "x.wav"), runner=runner)
        self.assertEqual(code, 0)
        self.assertIn("ACE-Step", err)
        self.assertIn("cloud=skipped", err)
        self.assertEqual(mac.call_args[0][0], "測試")  # markup stripped before the Apple voice

    def test_missing_reference_clip_is_reported(self) -> None:
        self.config["local"]["female"]["ref_audio"] = str(self.dir / "gone.wav")
        with mock.patch.object(vr, "macos_local", return_value=(True, "mode=macos")):
            code, _, err = self.run_local("--dry-run", "--no-fallback")
        self.assertEqual(code, 1)
        self.assertIn("drama3-local-ref-audio-missing", err)


class RefAskTests(unittest.TestCase):
    """2026-11-26: engines without a Taiwanese-accent voice (Ming, local Drama 3) ask for a reference
    on every job when engines.json says ask_ref: true, and never fall back to a standing clip."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.clip = self.dir / "tw_female.wav"
        self.clip.write_bytes(b"RIFF")
        self.old = self.dir / "old.wav"
        self.old.write_bytes(b"RIFF")
        self.engines = self.dir / "engines.json"
        self.write({})
        patcher = mock.patch.object(vr, "engines_config_path", return_value=self.engines)
        patcher.start()
        self.addCleanup(patcher.stop)

    def write(self, extra: dict) -> None:
        self.engines.write_text(json_dump({
            "ask_ref": True, "ming": {"enabled": True, "local": True}, "breezyvoice": {"enabled": False},
            "narration_refs": {"female": {"ref_audio": str(self.old), "ref_text": "舊的"}},
            "ref_sets": {"tw-a": {"note": "使用者提供", "female": {"ref_audio": str(self.clip), "ref_text": "台灣腔"}}},
            **extra}), encoding="utf-8")

    def runner(self, calls: list):
        def run(argv, **_kw):
            calls.append(list(argv))
            Path(argv[argv.index("--out") + 1]).write_bytes(b"RIFFming")
            return subprocess.CompletedProcess(argv, 0, "", "")
        return run

    def test_narration_without_a_pick_asks_and_runs_nothing(self) -> None:
        with mock.patch.object(vr.subprocess, "run", must_not_run("subprocess.run")), \
                mock.patch.object(vr, "breeze_file", must_not_run("breeze_file")):
            code, _, err = run_cli("--use", "narration", "--voice-gender", "female", "--dry-run", "測試")
        self.assertEqual(code, 3)
        self.assertIn("stop=ref-ask engine=ming gender=female sets=tw-a", err)

    def test_picked_set_reaches_ming_not_the_old_default(self) -> None:
        calls: list = []
        with mock.patch.object(vr.subprocess, "run", self.runner(calls)):
            code, out, _ = run_cli("--use", "narration", "--voice-gender", "female", "--ref-set", "tw-a",
                                   "--out", str(self.dir / "l.wav"), "測試")
        self.assertEqual(code, 0)
        self.assertEqual(calls[0][calls[0].index("--ref-audio") + 1], str(self.clip))
        self.assertIn("ref=tw-a", out)

    def test_direct_clip_needs_its_transcript(self) -> None:
        code, _, err = run_cli("--use", "narration", "--voice-gender", "female", "--ref-audio", str(self.clip),
                               "--dry-run", "測試")
        self.assertEqual(code, 2)
        self.assertIn("--ref-text", err)
        calls: list = []
        with mock.patch.object(vr.subprocess, "run", self.runner(calls)):
            code, out, _ = run_cli("--use", "narration", "--voice-gender", "female", "--ref-audio", str(self.clip),
                                   "--ref-text", "台灣腔", "--out", str(self.dir / "l.wav"), "測試")
        self.assertEqual(code, 0)
        self.assertIn("ref=tw_female.wav", out)

    def test_unknown_set_or_missing_gender_is_a_usage_error(self) -> None:
        code, _, err = run_cli("--use", "narration", "--voice-gender", "female", "--ref-set", "nope", "--dry-run", "x")
        self.assertEqual(code, 2)
        self.assertIn("have: tw-a", err)
        code, _, err = run_cli("--use", "narration", "--voice-gender", "male", "--ref-set", "tw-a", "--dry-run", "x")
        self.assertEqual(code, 2)
        self.assertIn("no usable male clip", err)

    def test_engines_with_a_taiwanese_voice_do_not_ask(self) -> None:
        self.write({"ming": {"enabled": False}})
        with mock.patch.object(vr, "breeze_file", return_value=(True, "mode=breeze-file")):
            code, out, _ = run_cli("--use", "narration", "--voice-gender", "female", "測試")
        self.assertEqual(code, 0)
        self.assertIn("mode=breeze-file", out)
        with mock.patch.object(vr, "edge_file", mock.AsyncMock(return_value=(True, "mode=edge-file"))):
            code, out, _ = run_cli("--voice-gender", "female", "--out", str(self.dir / "r.mp3"), "回覆")
        self.assertEqual(code, 0)

    def test_local_drama3_asks_then_uses_the_pick(self) -> None:
        d3cfg = {"local": {"server": "mlx", "female": {"ref_audio": str(self.old), "ref_text": "舊的"}}}
        with mock.patch.object(vr, "load_drama3_config", return_value=d3cfg), \
                mock.patch.object(vr.subprocess, "run", must_not_run("subprocess.run")):
            code, _, err = run_cli("--engine", "drama3", "--drama3-backend", "local", "--voice-gender", "female",
                                   "--dry-run", "[開心] 測試")
        self.assertEqual(code, 3)
        self.assertIn("stop=ref-ask engine=drama3", err)
        calls: list = []
        with mock.patch.object(vr, "load_drama3_config", return_value=d3cfg), \
                mock.patch.object(vr.subprocess, "run", self.runner(calls)):
            code, out, _ = run_cli("--engine", "drama3", "--drama3-backend", "local", "--voice-gender", "female",
                                   "--ref-set", "tw-a", "--out", str(self.dir / "d.wav"), "[開心] 測試")
        self.assertEqual(code, 0)
        self.assertEqual(calls[0][calls[0].index("--ref-audio") + 1], str(self.clip))
        self.assertIn("voice=ref=tw-a", out)

    def test_batch_pick_comes_from_the_environment(self) -> None:
        with mock.patch.object(sys, "argv", ["voice_reply.py", "--voice-gender", "female", "x"]), \
                mock.patch.dict(os.environ, {"VOICE_REPLY_REF_SET": "tw-a"}):
            self.assertEqual(vr.parse_args().ref_set, "tw-a")

    def test_save_and_list_ref_sets(self) -> None:
        code, _, err = run_cli("--save-ref-set", "tw-b", "--voice-gender", "male", "--ref-audio", str(self.clip),
                               "--ref-text", "男聲逐字稿")
        self.assertEqual(code, 2)
        self.assertIn("--consent", err)
        code, out, _ = run_cli("--save-ref-set", "tw-b", "--voice-gender", "male", "--ref-audio", str(self.clip),
                               "--ref-text", "男聲逐字稿", "--ref-note", "測試", "--consent")
        self.assertEqual(code, 0)
        code, out, _ = run_cli("--list-ref-sets")
        self.assertIn("tw-a: female", out)
        self.assertIn("tw-b: male  測試", out)

    def test_without_ask_ref_the_old_default_still_works(self) -> None:
        self.write({"ask_ref": False})
        calls: list = []
        with mock.patch.object(vr.subprocess, "run", self.runner(calls)):
            code, _, _ = run_cli("--use", "narration", "--voice-gender", "female", "--out", str(self.dir / "l.wav"), "x")
        self.assertEqual(code, 0)
        self.assertEqual(calls[0][calls[0].index("--ref-audio") + 1], str(self.old))


class Drama3LocalCheckTests(unittest.TestCase):
    def evaluate(self, **hw):
        return d3.evaluate(d3.assumed(json_dump(hw)))

    def test_apple_silicon_from_48gb_runs_mlx(self) -> None:
        for ram in (48, 64):
            self.assertEqual(self.evaluate(os="Darwin", ram_gb=ram, disk_free_gb=500)["route"], "mlx")

    def test_32gb_mac_stops_at_the_48gb_floor(self) -> None:
        ev = self.evaluate(os="Darwin", ram_gb=32, disk_free_gb=500)
        self.assertIsNone(ev["route"])
        self.assertIn("48GB", ev["blockers"][0])

    def test_intel_mac_and_full_disk_stop(self) -> None:
        self.assertIsNone(self.evaluate(os="Darwin", machine="x86_64", ram_gb=64, disk_free_gb=500)["route"])
        self.assertIsNone(self.evaluate(os="Darwin", ram_gb=64, disk_free_gb=10)["route"])

    def test_nvidia_routes_unchanged(self) -> None:
        self.assertEqual(self.evaluate(os="Linux", gpus=[{"vram_gb": 48}], ram_gb=64, disk_free_gb=200)["route"],
                         "fish-speech")
        self.assertIsNone(self.evaluate(os="Linux", gpus=[], ram_gb=64, disk_free_gb=200)["route"])



class FourthReviewTests(unittest.TestCase):
    """2026-12-14 third independent review: small leftovers after the third round."""

    def setUp(self) -> None:
        self.dir = Path(tempfile.mkdtemp(prefix="vr-fourth-"))
        self.addCleanup(shutil.rmtree, self.dir, True)

    def test_recorder_on_a_closed_stdout_keeps_the_text_and_does_not_fail(self) -> None:
        rec = vr.Recorder(None)  # what sys.stdout is under >&-
        self.assertEqual(rec.write("mode=say output=/x.aiff\n"), len("mode=say output=/x.aiff\n"))
        rec.flush()
        self.assertIn("output=/x.aiff", rec.text.getvalue())

    def test_saved_output_accepts_a_ref_label_with_spaces(self) -> None:
        line = self.dir / "line.wav"
        line.write_bytes(b"RIFF")
        report = f"mode=breeze-file voice=x output={line} ref=my voice.wav\n"
        self.assertEqual(vr.saved_output(report), line)

    def test_empty_closed_stdin_does_not_claim_a_30_second_wait(self) -> None:
        read_end, write_end = os.pipe()
        os.close(write_end)  # closed at once, nothing sent
        stdin = io.TextIOWrapper(io.open(read_end, "rb"), encoding="utf-8")
        self.addCleanup(stdin.close)
        with mock.patch.object(vr.sys, "stdin", stdin):
            with self.assertRaises(vr.TextError) as caught:
                vr.read_stdin()
        self.assertIn("stdin was empty", str(caught.exception))
        self.assertNotIn("for 30 s", str(caught.exception))

    def test_voxcpm2_runtime_that_cannot_start_is_a_failure_not_a_traceback(self) -> None:
        (self.dir / ".venv/bin").mkdir(parents=True)
        (self.dir / ".venv/bin/python").write_text("", encoding="utf-8")
        config = self.dir / "engines.json"
        config.write_text('{"voxcpm2": {"enabled": true}}', encoding="utf-8")
        args = Namespace(local_clone_consent=True, breeze_profile="P", dry_run=False, out=None)
        with mock.patch.object(vr, "engines_config_path", return_value=config), \
                mock.patch.dict(os.environ, {"VOXCPM2_HOME": str(self.dir), "VOICE_REPLY_VOXCPM2_DEVICE": ""}), \
                mock.patch.object(vr.subprocess, "run", side_effect=PermissionError(13, "Permission denied")):
            ok, msg = vr.voxcpm2_clone_file("測試", args)
        self.assertFalse(ok)
        self.assertTrue(msg.startswith("voxcpm2-failed:PermissionError"), msg)


WAV_RUNNER = ("import sys, wave\n"
              "w = wave.open(sys.argv[1], 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)\n"
              "w.writeframes(b'\\x00\\x00' * 8000); w.close()\n")  # 0.5 s of silence, a WAV afinfo can read

FAKE_EDGE_MODULE = '''"""edge_tts stand-in for the voice-reply tests: many audio chunks at once, no network."""
import asyncio


class Communicate:
    def __init__(self, text, voice, **_kwargs):
        pass

    async def stream(self):
        for _ in range(300):
            await asyncio.sleep(0)
            yield {"type": "audio", "data": b"\\xff" * 4096}

    async def save(self, path):
        open(path, "wb").write(b"\\xff" * 4096)
'''


class ElevenLabsWriting:
    """A fake ElevenLabs SDK whose convert() returns the given audio (no network)."""

    @staticmethod
    def modules(audio: bytes) -> dict:
        class Client:
            def __init__(self, api_key: str) -> None:
                self.text_to_speech = types.SimpleNamespace(convert=lambda **_kw: iter([audio]))

        package, client = types.ModuleType("elevenlabs"), types.ModuleType("elevenlabs.client")
        client.ElevenLabs = Client
        package.client = client
        return {"elevenlabs": package, "elevenlabs.client": client}

    @staticmethod
    def args(out: Path) -> Namespace:
        return Namespace(dry_run=False, out=str(out), eleven_voice_id="v1", eleven_model="m",
                         eleven_output_format="mp3_44100_128")


class EveningFixTests(unittest.TestCase):
    """2026-12-14 evening (Arry: fix everything left from the day): players never block the event loop
    and have a time limit, Ctrl+C is a user cancel (exit 130), a stream player that exits 0 early is
    caught, a quiet stdin says what it read, VoxCPM2 never passes an old --out for a new take, and kept
    copies older than 7 days are deleted."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        patcher = mock.patch.object(vr.tempfile, "tempdir", str(self.dir))  # temp takes and kept copies
        patcher.start()
        self.addCleanup(patcher.stop)
        self.args = Namespace(dry_run=False, voice="zh-TW-HsiaoChenNeural", rate="+0%", volume="+0%", pitch="+0Hz")
        self.count = 0
        self.procs = []
        self.addCleanup(self.reap)
        self.addCleanup(vr.reset_engines)  # an in-process cancel leaves ENGINE_STOP set for the next test

    def reap(self) -> None:
        for proc in self.procs:
            if proc.poll() is None:
                proc.kill()
                proc.wait()

    def player(self, name: str, body: str) -> str:
        """An executable called name running body under /bin/sh (a real process, no audio)."""
        self.count += 1
        path = self.dir / f"bin{self.count}" / name
        path.parent.mkdir()
        path.write_text("#!/bin/sh\n" + body + "\n", encoding="utf-8")
        path.chmod(0o755)
        return str(path)

    def recording_popen(self):
        """subprocess.Popen that remembers every process (asyncio's subprocesses use it too)."""
        real_popen = subprocess.Popen

        def popen(*a, **kw):
            self.procs.append(real_popen(*a, **kw))
            return self.procs[-1]

        return mock.patch.object(vr.subprocess, "Popen", side_effect=popen)

    def stream(self, player: str, edge: types.ModuleType) -> tuple[bool, str]:
        with mock.patch.dict(sys.modules, {"edge_tts": edge}), \
                mock.patch.object(vr, "find_stream_player", return_value=[player]):
            return asyncio.run(vr.edge_stream("測試", self.args))

    def gpu_config(self) -> Path:
        config = self.dir / "engines.json"
        ref = self.dir / "ref.wav"
        ref.write_bytes(b"RIFF")
        config.write_text(json_dump({
            "ming": {"enabled": True, "command": [sys.executable, "-c", WAV_RUNNER, "{out}"]},
            "narration_refs": {"female": {"ref_audio": str(ref), "ref_text": "參考"}},
        }), encoding="utf-8")
        return config

    def kept(self, err: str) -> Path:
        return Path(err.split("kept=", 1)[1].split()[0])

    # 1. The stream never blocks the event loop, and a stuck stream player times out.

    def test_a_caller_timeout_gets_in_while_the_stream_player_stops_reading(self) -> None:
        stuck = self.player("ffplay", "exec sleep 6")  # never reads stdin; SIGTERM ends it

        async def main() -> float:
            begun = time.monotonic()
            with self.assertRaises(asyncio.TimeoutError):
                await asyncio.wait_for(vr.edge_stream("測試", self.args), 1.0)
            return time.monotonic() - begun

        with mock.patch.dict(sys.modules, {"edge_tts": fake_edge_tts_chunks(300)}), \
                mock.patch.object(vr, "find_stream_player", return_value=[stuck]), self.recording_popen():
            took = asyncio.run(main())
        self.assertLess(took, 3.0, "the blocked write kept the caller's timeout out")
        self.assertIsNotNone(self.procs[0].returncode)  # stopped and reaped, not left running

    def test_stream_player_that_hangs_times_out(self) -> None:
        # at the end (read it all, never exits): test_stream_player_that_hangs_after_the_whole_reply_is_...
        cases = (("mid-stream: stops reading", "exec sleep 6", 300),)
        for label, body, chunks in cases:
            with self.subTest(label), self.recording_popen(), \
                    mock.patch.object(vr, "PLAY_SLACK", 0.01, create=True), \
                    mock.patch.object(vr, "PLAY_MARGIN_SECONDS", 0.5, create=True), \
                    mock.patch.object(vr, "PLAYER_STOP_SECONDS", 0.5):
                begun = time.monotonic()
                ok, msg = self.stream(self.player("ffplay", body), fake_edge_tts_chunks(chunks))
                took = time.monotonic() - begun
            self.assertFalse(ok)
            self.assertEqual(msg, "edge-stream-player-failed:ffplay-timeout")
            self.assertLess(took, 5.0)
            self.assertIsNotNone(self.procs[-1].returncode)

    # 1. A whole-file take plays without blocking the event loop, and a stuck file player times out.

    def test_whole_file_player_that_hangs_times_out_and_keeps_the_take(self) -> None:
        stuck = self.player("afplay", "trap '' TERM; exec sleep 6")  # ignores terminate(): needs kill()
        with mock.patch.object(vr, "engines_config_path", return_value=self.gpu_config()), \
                mock.patch.object(vr, "find_file_player", return_value=stuck), \
                mock.patch.object(vr, "PLAY_MARGIN_SECONDS", 0.5, create=True), \
                mock.patch.object(vr, "PLAYER_STOP_SECONDS", 0.3), self.recording_popen(), \
                mock.patch.object(vr, "breeze_file", must_not_run("breeze_file")):
            begun = time.monotonic()
            code, out, err = run_cli("--use", "narration", "--voice-gender", "female", "測試")
            took = time.monotonic() - begun
        self.assertEqual(code, 1, err)
        self.assertIn("stop=play-failed engine=ming-file reason=afplay-timeout kept=", err)
        self.assertEqual(self.kept(err).read_bytes()[:4], b"RIFF")
        self.assertEqual(out, "")
        self.assertLess(took, 5.0)
        self.assertTrue(all(p.returncode is not None for p in self.procs))

    def test_a_caller_timeout_gets_in_while_a_whole_file_take_plays(self) -> None:
        slow = self.player("afplay", "exec sleep 6")
        with mock.patch.object(vr, "engines_config_path", return_value=self.gpu_config()), \
                mock.patch.object(vr, "find_file_player", return_value=slow), self.recording_popen(), \
                mock.patch.object(sys, "argv", ["voice_reply.py", "--use", "narration", "--voice-gender",
                                                "female", "測試"]), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            args = vr.parse_args()

            async def main() -> tuple[float, int]:
                ticks = 0

                async def tick() -> None:
                    nonlocal ticks
                    while True:
                        await asyncio.sleep(0.05)
                        ticks += 1

                ticker = asyncio.create_task(tick())
                begun = time.monotonic()
                with self.assertRaises(asyncio.TimeoutError):
                    await asyncio.wait_for(vr.speak(args), 1.5)
                ticker.cancel()
                return time.monotonic() - begun, ticks

            took, ticks = asyncio.run(main())
        self.assertLess(took, 4.0, "the player blocked the event loop")
        self.assertGreater(ticks, 10, "nothing else ran while the take played")
        self.assertTrue(all(p.returncode is not None for p in self.procs))

    def test_whole_file_time_limit_follows_the_length_of_the_take(self) -> None:
        take = silent_wav(self.dir / "take.wav", seconds=2.0)
        seconds = asyncio.run(vr.audio_seconds(take))
        if shutil.which("afinfo") or shutil.which("ffprobe"):
            self.assertAlmostEqual(seconds, 2.0, places=1)
        self.assertEqual(vr.playback_limit(2.0), 2.0 * 1.5 + 10)
        garbage = self.dir / "garbage.mp3"
        garbage.write_bytes(b"\x00" * 40000)  # no reader knows it: its size at 4000 bytes per second
        self.assertEqual(asyncio.run(vr.audio_seconds(garbage)), 10.0)

    # 2. stdin that goes quiet says how much it read.

    def read_open_stdin(self, sent: bytes) -> tuple[dict, str]:
        import threading
        read_end, write_end = os.pipe()
        stdin = io.TextIOWrapper(io.open(read_end, "rb"), encoding="utf-8")
        self.addCleanup(stdin.close)
        os.write(write_end, sent)  # sent, but the pipe is not closed
        result, err = {}, io.StringIO()

        def read() -> None:
            try:
                result["text"] = vr.read_stdin()
            except Exception as exc:  # noqa: BLE001 - reported below
                result["error"] = exc

        with mock.patch.object(vr.sys, "stdin", stdin), mock.patch.object(vr, "STDIN_WAIT_SECONDS", 0.3), \
                mock.patch.object(vr.sys, "stderr", err):
            worker = threading.Thread(target=read, daemon=True)
            worker.start()
            worker.join(timeout=5)
            os.close(write_end)
            worker.join(timeout=5)
        return result, err.getvalue()

    def test_stdin_cut_by_a_pause_says_how_much_was_read(self) -> None:
        result, err = self.read_open_stdin("測試文字".encode("utf-8"))
        self.assertEqual(result, {"text": "測試文字"})
        self.assertIn("note=stdin-quiet chars=4", err)
        self.assertIn("for 0.3 s", err)

    def test_a_pause_inside_a_character_keeps_the_whole_characters(self) -> None:
        sent = "測試文字".encode("utf-8")[:-1]  # a sender that writes blocks paused inside 字
        result, err = self.read_open_stdin(sent)
        self.assertEqual(result, {"text": "測試文"})
        self.assertIn("note=stdin-quiet chars=3", err)

    # 3. and 4. Ctrl+C is the user's cancel, and stopping a player is bounded.

    def test_ctrl_c_while_a_take_plays_is_a_user_cancel_not_a_player_fault(self) -> None:
        interrupted = self.player("afplay", "kill -INT $$")  # what the terminal's Ctrl+C does to afplay
        with mock.patch.object(vr, "engines_config_path", return_value=self.gpu_config()), \
                mock.patch.object(vr, "find_file_player", return_value=interrupted), \
                mock.patch.object(vr, "breeze_file", must_not_run("breeze_file")):
            code, out, err = run_cli("--use", "narration", "--voice-gender", "female", "測試")
        self.assertEqual(code, 130, err)
        self.assertIn("stop=cancelled engine=ming-file reason=user-cancel kept=", err)
        self.assertNotIn("play-failed", err)
        self.assertNotIn("signal-2", err)
        self.assertEqual(self.kept(err).read_bytes()[:4], b"RIFF")
        self.assertEqual(out, "")

    def test_cancelling_the_run_while_a_take_plays_exits_130(self) -> None:
        """asyncio.run turns Ctrl+C into a cancel of the main task; run() answers with exit 130."""
        slow = self.player("afplay", "exec sleep 6")

        async def main() -> int:
            task = asyncio.create_task(vr.run())
            await asyncio.sleep(1.0)
            task.cancel()
            return await task

        err = io.StringIO()
        with mock.patch.object(vr, "engines_config_path", return_value=self.gpu_config()), \
                mock.patch.object(vr, "find_file_player", return_value=slow), self.recording_popen(), \
                mock.patch.object(vr, "prune_unplayed", mock.Mock(return_value=[]), create=True), \
                mock.patch.object(sys, "argv", ["voice_reply.py", "--use", "narration", "--voice-gender",
                                                "female", "測試"]), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            begun = time.monotonic()
            code = asyncio.run(main())
            took = time.monotonic() - begun
        self.assertEqual(code, 130, err.getvalue())
        self.assertIn("stop=cancelled engine=ming-file reason=user-cancel kept=", err.getvalue())
        self.assertLess(took, 4.0)
        self.assertTrue(all(p.returncode is not None for p in self.procs))

    def test_stopping_a_stubborn_player_is_bounded_even_when_cancelled_again(self) -> None:
        stubborn = self.player("mpv", "trap '' TERM; exec sleep 30")

        async def main() -> tuple[float, int | None]:
            proc = await asyncio.create_subprocess_exec(stubborn, stdin=asyncio.subprocess.PIPE)
            proc.stdin.write(b"\xff" * 300000)  # more than the pipe holds: unread audio in the transport
            await asyncio.sleep(0.3)
            begun = time.monotonic()
            stopping = asyncio.create_task(vr.stop_player(proc))
            await asyncio.sleep(0.3)  # still waiting out the grace time after terminate()
            stopping.cancel()  # the second Ctrl+C
            with self.assertRaises(asyncio.CancelledError):
                await stopping
            took = time.monotonic() - begun
            await asyncio.wait_for(proc.wait(), 2.0)  # it was killed, so it ends now
            return took, proc.returncode

        took, code = asyncio.run(main())
        self.assertLess(took, 1.5)
        self.assertEqual(code, -signal.SIGKILL)

    @unittest.skipUnless(os.name == "posix", "needs process groups")
    def test_real_ctrl_c_twice_stops_a_stuck_stream_player_and_exits_130(self) -> None:
        """The command line itself, Ctrl+C sent to its process group twice, the player ignoring signals."""
        pidfile = self.dir / "player.pid"
        bin_dir = Path(self.player("mpv", f"echo $$ > '{pidfile}'; trap '' INT TERM; exec sleep 60")).parent
        (bin_dir / "afplay").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        (bin_dir / "afplay").chmod(0o755)
        (bin_dir / "ffplay").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        (bin_dir / "ffplay").chmod(0o755)
        mods = self.dir / "mods"
        mods.mkdir()
        (mods / "edge_tts.py").write_text(FAKE_EDGE_MODULE, encoding="utf-8")
        for python in self.pythons():
            with self.subTest(python=python):
                pidfile.unlink(missing_ok=True)
                child = subprocess.Popen([python, str(SCRIPT), "--voice-gender", "female", "測試"],
                                         env=self.cli_env(bin_dir, PYTHONPATH=str(mods)), stdin=subprocess.DEVNULL,
                                         stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, start_new_session=True)
                self.addCleanup(self.kill_group, child)
                code, err = self.interrupt_when(child, pidfile, times=2, gap=1.0)
                self.assertEqual(code, 130, err)
                self.assertIn("stop=cancelled engine=edge-stream reason=user-cancel", err)
                self.assert_clean(err)
                self.assert_gone(int(pidfile.read_text().strip()))

    @unittest.skipUnless(os.name == "posix", "needs process groups")
    def test_real_ctrl_c_while_a_whole_file_take_plays_exits_130(self) -> None:
        pidfile = self.dir / "player.pid"
        bin_dir = Path(self.player("afplay", f"echo $$ > '{pidfile}'; exec sleep 30")).parent
        code, err = self.run_and_interrupt(["--use", "narration", "--voice-gender", "female", "測試"], bin_dir,
                                           None, interrupts=(2.0,), config=self.gpu_config())
        self.assertEqual(code, 130, err)
        self.assertIn("stop=cancelled engine=ming-file reason=user-cancel kept=", err)
        self.assertNotIn("afplay-signal-2", err)
        self.assertTrue(self.kept(err).is_file())
        self.assert_gone(int(pidfile.read_text().strip()))

    def run_and_interrupt(self, argv, bin_dir: Path, mods, interrupts, config=None) -> tuple[int, str]:
        env = {k: v for k, v in os.environ.items() if not k.startswith("VOICE_REPLY_")}
        env.update(PATH=f"{bin_dir}:/usr/bin:/bin", TMPDIR=str(self.dir), PYTHONDONTWRITEBYTECODE="1",
                   VOICE_REPLY_ENGINES_CONFIG=str(config or self.dir / "no-engines.json"))
        if mods:
            env["PYTHONPATH"] = str(mods)
        child = subprocess.Popen([sys.executable, str(SCRIPT), *argv], stdin=subprocess.DEVNULL,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, env=env,
                                 start_new_session=True)
        self.addCleanup(self.kill_group, child)
        begun = time.monotonic()
        for at in interrupts:
            time.sleep(max(0.0, at - (time.monotonic() - begun)))
            if child.poll() is None:
                os.killpg(child.pid, signal.SIGINT)  # what Ctrl+C in a terminal sends
        try:
            _, err = child.communicate(timeout=20)
        except subprocess.TimeoutExpired:
            self.kill_group(child)
            _, err = child.communicate()
            self.fail("voice-reply did not finish within 20 s of Ctrl+C:\n" + err.decode("utf-8", "replace"))
        return child.returncode, err.decode("utf-8", "replace")

    @staticmethod
    def kill_group(child: subprocess.Popen) -> None:
        try:
            os.killpg(child.pid, signal.SIGKILL)
        except OSError:
            pass

    def assert_gone(self, pid: int) -> None:
        for _ in range(60):
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                return
            time.sleep(0.05)
        os.kill(pid, signal.SIGKILL)
        self.fail(f"the player (pid {pid}) was left running")

    # 5. VoxCPM2 never passes an old --out file for the new take.

    def test_voxcpm2_that_exits_0_without_writing_never_passes_the_old_out_file(self) -> None:
        (self.dir / ".venv/bin").mkdir(parents=True)
        (self.dir / ".venv/bin/python").write_text("", encoding="utf-8")
        config = self.dir / "engines.json"
        config.write_text('{"voxcpm2": {"enabled": true}}', encoding="utf-8")
        old = self.dir / "line.wav"
        old.write_bytes(b"RIFF the take from the run before")
        args = Namespace(local_clone_consent=True, breeze_profile="P", dry_run=False, out=str(old))
        with mock.patch.object(vr, "engines_config_path", return_value=config), \
                mock.patch.dict(os.environ, {"VOXCPM2_HOME": str(self.dir), "VOICE_REPLY_VOXCPM2_DEVICE": ""}), \
                mock.patch.object(vr.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, "", "")), \
                mock.patch.object(vr, "play_file", must_not_run("play_file")):
            self.assertEqual(vr.voxcpm2_clone_file("測試", args), (False, "voxcpm2-no-output"))
        self.assertEqual(old.read_bytes(), b"RIFF the take from the run before")  # left as it was
        self.assertEqual([p.name for p in self.dir.iterdir() if p.name.startswith(".voice-reply-")], [])

    # 6. A stream player that exits 0 long before the audio could have played.

    def test_stream_player_that_exits_0_early_is_caught(self) -> None:
        cases = (("normal: plays as long as the audio", "cat >/dev/null; sleep 2.5", 5, True, None),
                 ("early: 3.4 s sent, gone at once", "cat >/dev/null; exit 0", 5, False,
                  "edge-stream-player-failed:ffplay-exited-early"),
                 ("too short to judge: 1.4 s sent", "cat >/dev/null; exit 0", 2, True, None))
        for label, body, chunks, want_ok, want_msg in cases:  # 4096-byte chunks at 6000 bytes per second
            with self.subTest(label):
                ok, msg = self.stream(self.player("ffplay", body), fake_edge_tts_chunks(chunks))
                self.assertEqual(ok, want_ok, msg)
                if want_msg:
                    self.assertEqual(msg, want_msg)
                else:
                    self.assertIn("mode=edge-stream", msg)

    def test_an_early_stream_exit_falls_back_to_the_whole_file(self) -> None:
        early = self.player("ffplay", "cat >/dev/null; exit 0")
        edge = fake_edge_tts_chunks(5)

        async def save(_self, path) -> None:
            Path(path).write_bytes(b"\xff" * 4096)

        edge.Communicate.save = save
        with mock.patch.dict(sys.modules, {"edge_tts": edge}), \
                mock.patch.object(vr, "find_stream_player", return_value=[early]), \
                mock.patch.object(vr, "play_file", mock.AsyncMock(return_value=None)) as player:
            code, out, err = run_cli("--voice-gender", "female", "測試")
        self.assertEqual(code, 0, err)
        self.assertIn("fallback=edge-file reason=edge-stream-player-failed:ffplay-exited-early", err)
        self.assertIn("mode=edge-file", out)
        player.assert_called_once()

    def test_stream_length_comes_from_the_format_edge_tts_asks_for(self) -> None:
        plain = types.ModuleType("edge_tts")  # no constants: the bitrate is read from EDGE_STREAM_FORMAT
        self.assertEqual(vr.EDGE_STREAM_FORMAT, "audio-24khz-48kbitrate-mono-mp3")
        self.assertEqual(vr.edge_bytes_per_second(plain), 6000)
        named = types.ModuleType("edge_tts")
        named.constants = types.SimpleNamespace(MP3_BITRATE_BPS=64000)
        self.assertEqual(vr.edge_bytes_per_second(named), 8000)

    @unittest.skipUnless(importlib.util.find_spec("edge_tts"), "edge-tts is not installed in this Python "
                         "(the voice-reply venv runs this test)")
    def test_installed_edge_tts_still_asks_for_that_format(self) -> None:
        import edge_tts
        import edge_tts.communicate
        import inspect
        self.assertIn(f'"outputFormat":"{vr.EDGE_STREAM_FORMAT}"', inspect.getsource(edge_tts.communicate))
        self.assertEqual(vr.edge_bytes_per_second(edge_tts), 6000)

    # 7. Kept copies older than 7 days are deleted; nothing else.

    def make_old(self, path: Path, days: float) -> Path:
        stamp = time.time() - days * 86400
        os.utime(path, (stamp, stamp), follow_symlinks=False)
        return path

    def test_kept_copies_older_than_7_days_are_deleted_and_nothing_else(self) -> None:
        def file(name: str, days: float) -> Path:
            path = self.dir / name
            path.write_bytes(b"audio")
            return self.make_old(path, days)

        old = file("voice-reply-unplayed-ab12_xyz.mp3", 8)
        recent = file("voice-reply-unplayed-cd34_xyz.caf", 6)
        others = [file("voice-reply-unplayed-notes.txt", 30), file("voice-reply-take-ab12_xyz.mp3", 30),
                  file("my-voice-reply-unplayed-ab12_xyz.mp3", 30), file("reply.mp3", 30)]
        folder = self.dir / "voice-reply-unplayed-ef56_xyz.mp3"
        folder.mkdir()
        self.make_old(folder, 30)
        link = self.dir / "voice-reply-unplayed-gh78_xyz.mp3"
        link.symlink_to(others[-1])
        self.make_old(link, 30)
        self.assertEqual(vr.prune_unplayed(), [old])
        self.assertFalse(old.exists())
        for path in [recent, *others, folder, link]:
            self.assertTrue(os.path.lexists(path), path.name)

    @unittest.skipUnless(os.name == "posix", "a real run of the command line")
    def test_every_run_deletes_old_kept_copies(self) -> None:
        old = self.dir / "voice-reply-unplayed-ab12_xyz.mp3"
        old.write_bytes(b"audio")
        self.make_old(old, 8)
        recent = self.dir / "voice-reply-unplayed-cd34_xyz.mp3"
        recent.write_bytes(b"audio")
        bin_dir = Path(self.player("afplay", "exit 0")).parent  # no osascript on PATH: the run stops at once
        env = {k: v for k, v in os.environ.items() if not k.startswith("VOICE_REPLY_")}
        env.update(PATH=f"{bin_dir}:/bin", TMPDIR=str(self.dir), PYTHONDONTWRITEBYTECODE="1")
        result = subprocess.run([sys.executable, str(SCRIPT), "--engine", "say", "--voice-gender", "male", "測試"],
                                stdin=subprocess.DEVNULL, capture_output=True, env=env, timeout=60, check=False)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertFalse(old.exists())
        self.assertTrue(recent.exists())

    # Follow-up the same evening: say speaking by itself, and engines that synthesize in a thread.

    def say_on_path(self, body: str):
        """A fake say first on PATH (a real process that makes no sound)."""
        bin_dir = Path(self.player("say", body)).parent
        return mock.patch.dict(os.environ, {"PATH": f"{bin_dir}:/usr/bin:/bin"})

    def test_say_that_hangs_times_out(self) -> None:
        with self.say_on_path("trap '' TERM; exec sleep 6"), self.recording_popen(), \
                mock.patch.object(vr, "PLAY_SLACK", 0.01, create=True), \
                mock.patch.object(vr, "PLAY_MARGIN_SECONDS", 0.5, create=True), \
                mock.patch.object(vr, "PLAYER_STOP_SECONDS", 0.3):
            begun = time.monotonic()
            code, out, err = run_cli("--engine", "say", "--say-voice", "Meijia", "測試")
            took = time.monotonic() - begun
        self.assertEqual(code, 1, err)
        self.assertIn("stop=play-failed engine=say reason=say-timeout kept=none", err)
        self.assertEqual(out, "")
        self.assertLess(took, 5.0)
        self.assertTrue(all(p.returncode is not None for p in self.procs))

    def test_a_caller_timeout_gets_in_while_say_speaks(self) -> None:
        with self.say_on_path("exec sleep 6"), self.recording_popen(), \
                mock.patch.object(sys, "argv", ["voice_reply.py", "--engine", "say", "--say-voice", "Meijia", "測試"]), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            args = vr.parse_args()

            async def main() -> float:
                begun = time.monotonic()
                with self.assertRaises(asyncio.TimeoutError):
                    await asyncio.wait_for(vr.speak(args), 1.0)
                return time.monotonic() - begun

            took = asyncio.run(main())
        self.assertLess(took, 3.0, "say blocked the event loop")
        self.assertTrue(all(p.returncode is not None for p in self.procs))

    def test_ctrl_c_while_say_speaks_is_a_user_cancel(self) -> None:
        with self.say_on_path("kill -INT $$"):
            code, out, err = run_cli("--engine", "say", "--say-voice", "Meijia", "測試")
        self.assertEqual(code, 130, err)
        self.assertIn("stop=cancelled engine=say reason=user-cancel", err)
        self.assertNotIn("play-failed", err)
        self.assertEqual(out, "")

    @unittest.skipUnless(shutil.which("say") and shutil.which("afinfo"), "macOS say and afinfo")
    def test_say_estimate_covers_real_speech_in_chinese_and_english(self) -> None:
        """say -o writes what say would speak (no sound); its length must stay inside the estimate."""
        voices = subprocess.run(["say", "-v", "?"], capture_output=True, text=True, check=False).stdout
        cases = (("Meijia", "這是一段測試句子，用來量測本機語音的朗讀速度，二零二六年十二月十四日，數字1234567也要念出來。"),
                 ("Meijia", "😀😃😄😁😆😅😂🤣😊😇🙂🙃😉😌😍🥰😘😗😙😚"),  # review 5: emoji are read by name
                 ("Meijia", "好的👍我們明天見🎉，記得帶傘☔️。"),
                 ("Meijia", "請打開 https://www.example.com/path/to/page?id=12345&lang=zh-TW 看看。"),
                 ("Samantha", "This is a test sentence used to measure how fast the on-device voice reads, "
                              "including the number 1234567 and the date 2026-12-14."),
                 ("Samantha", "Write to someone.name+test@example-mail.co.uk today."),
                 ("Samantha", "The commit is af08c4ffb3c85a66f4cc01474e127d255be01492 on main."),
                 ("Samantha", "Hello world, this is a short reply."))
        measured = 0
        for voice, text in cases:
            if not any(line.startswith(voice) for line in voices.splitlines()):
                continue
            with self.subTest(voice=voice, text=text[:20]):
                out = self.dir / f"say-{measured}.aiff"
                subprocess.run(["say", "-v", voice, "-o", str(out), text], check=True, stdin=subprocess.DEVNULL)
                seconds = asyncio.run(vr.audio_seconds(out))
                self.assertGreaterEqual(vr.say_seconds(text), seconds)  # the estimate alone covers it
                self.assertGreaterEqual(vr.playback_limit(vr.say_seconds(text)), 2 * seconds)
                measured += 1
        if not measured:
            self.skipTest("neither Meijia nor Samantha is installed")

    def start_cli(self, argv, env_extra: dict, bin_dir: Path) -> subprocess.Popen:
        env = {k: v for k, v in os.environ.items() if not k.startswith(("VOICE_REPLY_", "ELEVENLABS_"))}
        env.update(PATH=f"{bin_dir}:/usr/bin:/bin", TMPDIR=str(self.dir), PYTHONDONTWRITEBYTECODE="1", **env_extra)
        child = subprocess.Popen([sys.executable, str(SCRIPT), *argv], stdin=subprocess.DEVNULL,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, env=env, start_new_session=True)
        self.addCleanup(self.kill_group, child)
        return child

    def interrupt_once(self, child: subprocess.Popen, started: Path, group: bool) -> tuple[int, float, str]:
        """Wait until started exists, send SIGINT (to the process group, as a terminal's Ctrl+C does, or to
        voice-reply alone, as a parent program might), and time how long voice-reply takes to end."""
        for _ in range(200):
            if started.exists() or child.poll() is not None:
                break
            time.sleep(0.05)
        self.assertTrue(started.exists(), "the engine never started")
        time.sleep(0.3)
        (os.killpg if group else os.kill)(child.pid, signal.SIGINT)
        sent = time.monotonic()
        try:
            _, err = child.communicate(timeout=20)
        except subprocess.TimeoutExpired:
            self.kill_group(child)
            _, err = child.communicate()
            self.fail("voice-reply did not end within 20 s of Ctrl+C:\n" + err.decode("utf-8", "replace"))
        return child.returncode, time.monotonic() - sent, err.decode("utf-8", "replace")

    @unittest.skipUnless(os.name == "posix", "needs process groups")
    def test_real_ctrl_c_while_an_engine_synthesizes_exits_130_within_2_s(self) -> None:
        cases = (("terminal Ctrl+C, a runner that ignores it", True, "trap '' INT TERM; exec sleep 60"),
                 ("SIGINT to voice-reply alone, the runner never sees it", False, "exec sleep 60"))
        for label, group, body in cases:
            with self.subTest(label):
                pidfile = self.dir / f"runner-{int(group)}.pid"
                config = self.dir / f"engines-{int(group)}.json"
                ref = self.dir / "ref.wav"
                ref.write_bytes(b"RIFF")
                config.write_text(json_dump({
                    "ming": {"enabled": True, "command": ["/bin/sh", "-c", f"echo $$ > '{pidfile}'; {body}",
                                                         "runner", "{out}"]},
                    "narration_refs": {"female": {"ref_audio": str(ref), "ref_text": "參考"}},
                }), encoding="utf-8")
                bin_dir = Path(self.player("afplay", "exit 0")).parent
                child = self.start_cli(["--use", "narration", "--voice-gender", "female", "測試"],
                                       {"VOICE_REPLY_ENGINES_CONFIG": str(config)}, bin_dir)
                code, took, err = self.interrupt_once(child, pidfile, group)
                self.assertEqual(code, 130, err)
                self.assertLess(took, 2.0, err)
                self.assertIn("stop=cancelled engine=ming reason=user-cancel", err)
                self.assert_clean(err)
                self.assert_gone(int(pidfile.read_text().strip()))

    @unittest.skipUnless(os.name == "posix", "needs process groups")
    def test_real_ctrl_c_while_a_cloud_engine_waits_exits_130_within_2_s(self) -> None:
        """A network call cannot be interrupted; its thread is a daemon, so voice-reply still ends."""
        started = self.dir / "convert-started"
        mods = self.dir / "mods" / "elevenlabs"
        mods.mkdir(parents=True)
        (mods / "__init__.py").write_text("", encoding="utf-8")
        (mods / "client.py").write_text(
            "import time\n\n\nclass _Speech:\n    def convert(self, **_kwargs):\n"
            f"        open({str(started)!r}, 'w').close()\n        time.sleep(60)  # a request that hangs\n"
            "        return iter([b'ID3'])\n\n\nclass ElevenLabs:\n    def __init__(self, api_key):\n"
            "        self.text_to_speech = _Speech()\n", encoding="utf-8")
        config = self.dir / "engines.json"
        config.write_text(json_dump({"elevenlabs_default_voice_ids": {"female": "v1"}}), encoding="utf-8")
        bin_dir = Path(self.player("afplay", "exit 0")).parent
        out_dir = self.dir / "user-folder"
        out_dir.mkdir()
        child = self.start_cli(["--engine", "elevenlabs", "--elevenlabs", "api-default", "--voice-gender", "female",
                                "--out", str(out_dir / "reply.mp3"), "測試"],
                               {"VOICE_REPLY_ENGINES_CONFIG": str(config), "ELEVENLABS_API_KEY": FAKE_KEY,
                                "PYTHONPATH": str(mods.parent)}, bin_dir)
        code, took, err = self.interrupt_once(child, started, True)
        self.assertEqual(code, 130, err)
        self.assertLess(took, 2.0, err)
        self.assertIn("stop=cancelled engine=elevenlabs reason=user-cancel", err)
        self.assert_clean(err)
        self.assertEqual(sorted(p.name for p in out_dir.iterdir()), [])  # no .voice-reply-elevenlabs-* left

    def test_after_a_cancel_an_engine_thread_starts_no_new_process(self) -> None:
        vr.ENGINE_STOP.set()
        self.addCleanup(vr.ENGINE_STOP.clear)
        with mock.patch.object(vr.subprocess, "run", must_not_run("subprocess.run")):
            with self.assertRaises(vr.EngineStopped):
                vr.engine_run(["ffmpeg", "-i", "x", "y"], check=True)
            self.assertIsInstance(vr.EngineStopped("x"), OSError)  # every engine turns it into its own failure

    # Independent review the same evening (2 medium, 4 low), each one tested here.

    def pythons(self) -> list[str]:
        """This Python, plus /usr/bin/python3 when it is older than 3.11 (asyncio.run then leaves SIGINT
        as KeyboardInterrupt, the path cancel_on_sigint covers)."""
        found = [sys.executable]
        old = "/usr/bin/python3"
        if os.path.exists(old) and os.path.realpath(old) != os.path.realpath(sys.executable):
            probe = subprocess.run([old, "-c", "import sys; print(sys.version_info < (3, 11))"],
                                   capture_output=True, text=True, check=False)
            if probe.stdout.strip() == "True":
                found.append(old)
        return found

    NOISE = ("Traceback", "Task was destroyed", "never retrieved", "Exception in thread", "Exception ignored",
             "is closed")

    def assert_clean(self, err: str) -> None:
        for noise in self.NOISE:
            self.assertNotIn(noise, err)

    def cli_env(self, bin_dir: Path, **extra: str) -> dict:
        env = {k: v for k, v in os.environ.items() if not k.startswith(("VOICE_REPLY_", "ELEVENLABS_", "FISH_"))}
        env.update(PATH=f"{bin_dir}:/usr/bin:/bin", TMPDIR=str(self.dir), PYTHONDONTWRITEBYTECODE="1",
                   VOICE_REPLY_ENGINES_CONFIG=str(self.dir / "no-engines.json"))
        env.update(extra)
        return env

    def interrupt_when(self, child: subprocess.Popen, started: Path | None, times: int = 1, gap: float = 0.4,
                       group: bool = True) -> tuple[int, str]:
        """Wait until started exists, then send SIGINT times times, gap seconds apart."""
        if started is not None:
            for _ in range(300):
                if started.exists() or child.poll() is not None:
                    break
                time.sleep(0.05)
            self.assertTrue(started.exists(), "it never got that far")
            time.sleep(0.3)
            for n in range(times):
                if n:
                    time.sleep(gap)
                if child.poll() is None:
                    (os.killpg if group else os.kill)(child.pid, signal.SIGINT)
        try:
            _, err = child.communicate(timeout=20)
        except subprocess.TimeoutExpired:
            self.kill_group(child)
            _, err = child.communicate()
            self.fail("voice-reply did not end within 20 s:\n" + err.decode("utf-8", "replace"))
        return child.returncode, err.decode("utf-8", "replace")

    def is_running(self, pid: int) -> bool:
        state = subprocess.run(["ps", "-o", "stat=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
        return bool(state) and not state.startswith("Z")

    @unittest.skipUnless(os.name == "posix", "needs /bin/sh")
    def test_never_stops_a_process_it_did_not_start(self) -> None:
        """Review 1: a shell's background job becomes python's child when the shell execs it. --help, a usage
        error, and Ctrl+C (while an engine runs, while a take plays) must all leave it running."""
        import shlex
        runner_pid, player_pid = self.dir / "runner.pid", self.dir / "player.pid"
        slow = self.dir / "slow.json"
        slow.write_text(json_dump({
            "ming": {"enabled": True, "command": ["/bin/sh", "-c", f"echo $$ > '{runner_pid}'; exec sleep 60",
                                                 "runner", "{out}"]},
            "narration_refs": {"female": {"ref_audio": str(self.dir / "ref.wav"), "ref_text": "參考"}},
        }), encoding="utf-8")
        playing = self.gpu_config()  # writes ref.wav too
        bin_dir = Path(self.player("afplay", f"echo $$ > '{player_pid}'; exec sleep 30")).parent
        narration = ["--use", "narration", "--voice-gender", "female", "測試"]
        cases = (("--help", ["--help"], None, None, 0), ("usage error", ["--no-such-flag"], None, None, 2),
                 ("Ctrl+C while an engine runs", narration, slow, runner_pid, 130),
                 ("Ctrl+C while a take plays", narration, playing, player_pid, 130))
        for n, (label, argv, config, started, want) in enumerate(cases):
            with self.subTest(label):
                bg = self.dir / f"bg-{n}.pid"
                line = (f"sleep 300 </dev/null >/dev/null 2>&1 & echo $! > '{bg}'; exec {shlex.quote(sys.executable)} {shlex.quote(str(SCRIPT))} "
                        + " ".join(shlex.quote(a) for a in argv))
                env = self.cli_env(bin_dir, **({"VOICE_REPLY_ENGINES_CONFIG": str(config)} if config else {}))
                child = subprocess.Popen(["/bin/sh", "-c", line], env=env, stdin=subprocess.DEVNULL,
                                         stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, start_new_session=True)
                self.addCleanup(self.kill_group, child)
                code, err = self.interrupt_when(child, started, group=False)  # SIGINT to voice-reply only
                self.assertEqual(code, want, err)
                background = int(bg.read_text().strip())
                time.sleep(0.2)
                self.assertTrue(self.is_running(background), f"{label}: the shell's background job was stopped")
                os.kill(background, signal.SIGTERM)
                if started is not None:
                    self.assert_gone(int(started.read_text().strip()))  # what voice-reply started is stopped

    @unittest.skipUnless(os.name == "posix", "needs process groups")
    def test_real_ctrl_c_while_elevenlabs_downloads_leaves_no_temp_file(self) -> None:
        """Review 2: the temp file an engine made beside --out is removed even though its thread never returns."""
        started = self.dir / "convert-started"
        mods = self.dir / "mods" / "elevenlabs"
        mods.mkdir(parents=True)
        (mods / "__init__.py").write_text("", encoding="utf-8")
        (mods / "client.py").write_text(
            "import time\n\n\nclass _Speech:\n    def convert(self, **_kwargs):\n"
            f"        open({str(started)!r}, 'w').close()\n\n        def chunks():\n"
            "            yield b'ID3' + bytes(1000)\n            time.sleep(60)  # a download that stalls half way\n"
            "            yield bytes(1000)\n\n        return chunks()\n\n\nclass ElevenLabs:\n"
            "    def __init__(self, api_key):\n        self.text_to_speech = _Speech()\n", encoding="utf-8")
        config = self.dir / "engines.json"
        config.write_text(json_dump({"elevenlabs_default_voice_ids": {"female": "v1"}}), encoding="utf-8")
        out_dir = self.dir / "user-folder"
        out_dir.mkdir()
        bin_dir = Path(self.player("afplay", "exit 0")).parent
        for python in self.pythons():
            with self.subTest(python=python):
                started.unlink(missing_ok=True)
                env = self.cli_env(bin_dir, VOICE_REPLY_ENGINES_CONFIG=str(config), ELEVENLABS_API_KEY=FAKE_KEY,
                                   PYTHONPATH=str(mods.parent))
                child = subprocess.Popen([python, str(SCRIPT), "--engine", "elevenlabs", "--elevenlabs", "api-default",
                                          "--voice-gender", "female", "--out", str(out_dir / "reply.mp3"), "測試"],
                                         env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                         stderr=subprocess.PIPE, start_new_session=True)
                self.addCleanup(self.kill_group, child)
                code, err = self.interrupt_when(child, started)
                self.assertEqual(code, 130, err)
                self.assertIn("stop=cancelled engine=elevenlabs reason=user-cancel", err)
                self.assertEqual(sorted(p.name for p in out_dir.iterdir()), [])  # no .voice-reply-elevenlabs-*
                self.assertEqual([p.name for p in self.dir.iterdir() if p.name.startswith((".voice-reply-",
                                                                                             "voice-reply-"))], [])
                self.assert_clean(err)

    def test_cancel_while_breeze_or_fish_waits_leaves_no_temp_file(self) -> None:
        """Review 2, the other cloud engines that make a temp file before their request: Breeze Blue and
        Fish Audio Drama 3 (drama3_request, also used by a local Drama 3 server)."""
        entered, release = threading.Event(), threading.Event()
        self.addCleanup(release.set)

        def stuck(*_a, **_k):
            entered.set()
            release.wait(30)
            raise OSError("released")

        class Client:
            def __init__(self, api_key: str) -> None:
                self.text_to_speech = types.SimpleNamespace(convert=stuck)

        breeze = types.ModuleType("breeze_blue")
        breeze.BreezeBlue = Client
        breeze.BillingInsufficientCreditsError = type("BillingInsufficientCreditsError", (Exception,), {})
        cases = (("breeze", ["--engine", "breeze", "--voice-gender", "male"],
                  [mock.patch.dict(sys.modules, {"breeze_blue": breeze}),
                   mock.patch.object(vr, "load_breeze_api_key", return_value=FAKE_KEY),
                   mock.patch.object(vr, "resolve_breeze_voice_id", return_value="voc_x")]),
                 ("drama3", ["--engine", "drama3", "--voice-gender", "female", "--drama3-voice-id", "v1"],
                  [mock.patch.object(vr.urllib.request, "urlopen", side_effect=stuck),
                   mock.patch.object(vr, "load_fish_api_key", return_value="fish_fake_key_for_tests")]))
        for engine, argv, patches in cases:
            entered.clear()
            out_dir = self.dir / f"user-folder-{engine}"
            out_dir.mkdir()
            with self.subTest(engine), contextlib.ExitStack() as stack:
                for patcher in patches:
                    stack.enter_context(patcher)
                stack.enter_context(mock.patch.object(vr, "engine_processes", return_value=[], create=True))
                stack.enter_context(mock.patch.dict(os.environ))
                for name in [k for k in os.environ if k.startswith("VOICE_REPLY_")]:
                    del os.environ[name]  # the user's own engine settings must not steer the test
                stack.enter_context(mock.patch.object(sys, "argv", ["voice_reply.py", *argv, "--out",
                                                                    str(out_dir / f"{engine}.mp3"), "測試"]))
                stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
                stack.enter_context(contextlib.redirect_stderr(io.StringIO()))
                args = vr.parse_args()

                async def main() -> None:
                    task = asyncio.create_task(vr.speak(args))
                    for _ in range(100):
                        if entered.is_set():
                            break
                        await asyncio.sleep(0.05)
                    self.assertTrue(entered.is_set(), "the engine never started its request")
                    task.cancel()
                    with self.assertRaises(asyncio.CancelledError):
                        await task

                asyncio.run(main())
                self.assertEqual(sorted(p.name for p in out_dir.iterdir()), [])  # no .voice-reply-<engine>-*

    @unittest.skipUnless(os.name == "posix", "needs process groups")
    def test_real_ctrl_c_twice_while_a_take_plays_keeps_it_on_every_python(self) -> None:
        """Review 3: before Python 3.11 the second Ctrl+C cut the cleanup short (no kept copy, noise)."""
        pidfile = self.dir / "player.pid"
        bin_dir = Path(self.player("afplay", f"echo $$ > '{pidfile}'; trap '' INT TERM; exec sleep 30")).parent
        config = self.gpu_config()
        for python in self.pythons():
            with self.subTest(python=python):
                pidfile.unlink(missing_ok=True)
                child = subprocess.Popen([python, str(SCRIPT), "--use", "narration", "--voice-gender", "female", "測試"],
                                         env=self.cli_env(bin_dir, VOICE_REPLY_ENGINES_CONFIG=str(config)),
                                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                                         start_new_session=True)
                self.addCleanup(self.kill_group, child)
                code, err = self.interrupt_when(child, pidfile, times=2)
                self.assertEqual(code, 130, err)
                self.assertIn("stop=cancelled engine=ming-file reason=user-cancel kept=", err)
                self.assertEqual(self.kept(err).read_bytes()[:4], b"RIFF")
                self.assert_clean(err)
                self.assert_gone(int(pidfile.read_text().strip()))

    def test_stream_player_that_hangs_after_the_whole_reply_is_not_played_again(self) -> None:
        """Review 4: everything was sent and the player never exits: stop it and keep the reply; the whole-file
        step would play it a second time."""
        hangs = self.player("ffplay", "cat >/dev/null; exec sleep 6")
        # 20 x 4096 bytes: more than a pipe holds, so the player read some of it (review 5, 2026-12-14)
        with mock.patch.dict(sys.modules, {"edge_tts": fake_edge_tts_chunks(20)}), self.recording_popen(), \
                mock.patch.object(vr, "find_stream_player", return_value=[hangs]), \
                mock.patch.object(vr, "PLAY_SLACK", 0.01, create=True), \
                mock.patch.object(vr, "PLAY_MARGIN_SECONDS", 0.5, create=True), \
                mock.patch.object(vr, "PLAYER_STOP_SECONDS", 0.5), \
                mock.patch.object(vr, "play_file", must_not_run("play_file")), \
                mock.patch.object(vr, "edge_file", must_not_run_async("edge_file")):
            code, out, err = run_cli("--voice-gender", "female", "測試")
        self.assertEqual(code, 1, err)
        self.assertIn("stop=play-failed engine=edge-stream reason=ffplay-timeout kept=", err)
        self.assertNotIn("fallback=edge-file", err)
        self.assertEqual(self.kept(err).read_bytes(), b"\xff" * 4096 * 20)
        self.assertEqual(out, "")
        self.assertTrue(all(p.returncode is not None for p in self.procs))
        self.assertEqual([p.name for p in self.dir.iterdir() if p.name.startswith("voice-reply-stream-")], [])

    @unittest.skipUnless(os.name == "posix", "needs process groups")
    def test_real_ctrl_c_while_the_mac_voice_synthesizes_leaves_nothing_behind(self) -> None:
        """Checked beside the review: the on-device route (osascript in a temp folder) on Ctrl+C stops
        osascript, removes its temp folder and does not go on to say."""
        pidfile = self.dir / "osascript.pid"
        bin_dir = Path(self.player("osascript", f"echo $$ > '{pidfile}'; exec sleep 30")).parent
        (bin_dir / "afplay").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        (bin_dir / "afplay").chmod(0o755)
        for python in self.pythons():
            with self.subTest(python=python):
                pidfile.unlink(missing_ok=True)
                child = subprocess.Popen([python, str(SCRIPT), "--engine", "say", "--voice-gender", "female", "測試"],
                                         env=self.cli_env(bin_dir), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                         stderr=subprocess.PIPE, start_new_session=True)
                self.addCleanup(self.kill_group, child)
                code, err = self.interrupt_when(child, pidfile, group=False)
                self.assertEqual(code, 130, err)
                self.assertIn("stop=cancelled engine=macos reason=user-cancel", err)
                self.assertNotIn("fallback=say", err)
                self.assert_clean(err)
                self.assert_gone(int(pidfile.read_text().strip()))
                self.assertEqual([p.name for p in self.dir.iterdir() if p.name.startswith("voice-reply-")], [])

    # Second review the same evening (1 medium, 4 low, 1 older), each one tested here.

    @unittest.skipUnless(os.name == "posix", "needs FIFOs and process groups")
    def test_one_ctrl_c_ends_a_run_waiting_on_its_input_or_on_ffmpeg(self) -> None:
        """Review2 1: --file on a FIFO nobody writes to, and edge_file's ffmpeg, ran on the event loop's
        thread, so Ctrl+C could not get in (on Python 3.9 not even a third one)."""
        fifo = self.dir / "text.fifo"
        os.mkfifo(fifo)
        ffmpeg_pid = self.dir / "ffmpeg.pid"
        bin_dir = Path(self.player("ffmpeg", f"echo $$ > '{ffmpeg_pid}'; printf partial > \"$4\"; exec sleep 60  # ffmpeg -y -i IN OUT")).parent
        (bin_dir / "afplay").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        (bin_dir / "afplay").chmod(0o755)
        mods = self.dir / "mods"
        mods.mkdir()
        (mods / "edge_tts.py").write_text(FAKE_EDGE_MODULE, encoding="utf-8")
        out_dir = self.dir / "user-folder"
        out_dir.mkdir()
        for python in self.pythons():
            for label, argv, started in (("--file on a FIFO", ["--file", str(fifo)], None),
                                         ("ffmpeg for --out x.wav", ["--out", str(out_dir / "x.wav")], ffmpeg_pid)):
                with self.subTest(python=python, case=label):
                    ffmpeg_pid.unlink(missing_ok=True)
                    child = subprocess.Popen([python, str(SCRIPT), "--voice-gender", "female", *argv, "測試"],
                                             env=self.cli_env(bin_dir, PYTHONPATH=str(mods)), stdin=subprocess.DEVNULL,
                                             stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, start_new_session=True)
                    self.addCleanup(self.kill_group, child)
                    if started is None:
                        time.sleep(1.5)
                        marker = self.dir / "go"
                        marker.write_text("", encoding="utf-8")
                        started = marker
                    begun = time.monotonic()
                    code, err = self.interrupt_when(child, started, group=False)  # one SIGINT, to voice-reply only
                    self.assertEqual(code, 130, err)
                    self.assertLess(time.monotonic() - begun, 4.0, err)
                    self.assertIn("reason=user-cancel", err)
                    self.assert_clean(err)
                    if ffmpeg_pid.exists():
                        self.assert_gone(int(ffmpeg_pid.read_text().strip()))
                    self.assertEqual(sorted(p.name for p in out_dir.iterdir()), [])  # no x.wav, no temp file

    @unittest.skipUnless(shutil.which("say") and shutil.which("afinfo"), "macOS say and afinfo")
    def test_say_estimate_counts_emoji_right_after_a_web_address(self) -> None:
        """Review2 2: the web-address pattern took the emoji after it as letters (37.4 s read, limit 32.2 s)."""
        voices = subprocess.run(["say", "-v", "?"], capture_output=True, text=True, check=False).stdout
        if not any(line.startswith("Meijia") for line in voices.splitlines()):
            self.skipTest("Meijia is not installed")
        emoji = "😀😃😄😁😆😅🤣😂🙂🙃😉😊😇🥰😍🤩😘😗😚😙"
        for text in ("看這裡https://example.com/" + emoji, "寄給a@b.co" + emoji, "€¥£$¢" * 4):
            with self.subTest(text=text[:12]):
                out = self.dir / "say.aiff"
                subprocess.run(["say", "-v", "Meijia", "-o", str(out), text], check=True, stdin=subprocess.DEVNULL)
                seconds = asyncio.run(vr.audio_seconds(out))
                self.assertGreaterEqual(vr.say_seconds(text), seconds)
                self.assertGreaterEqual(vr.playback_limit(vr.say_seconds(text)), 2 * seconds)

    def slow_runner_config(self, marker: Path) -> Path:
        config = self.dir / f"slow-{marker.stem}.json"
        (self.dir / "ref.wav").write_bytes(b"RIFF")
        config.write_text(json_dump({
            "ming": {"enabled": True, "command": ["/bin/sh", "-c", f"echo $$ > '{marker}'; exec sleep 60",
                                                 "runner", "{out}"]},
            "narration_refs": {"female": {"ref_audio": str(self.dir / "ref.wav"), "ref_text": "參考"}},
        }), encoding="utf-8")
        return config

    def speak_and_cancel(self, config: Path, ready) -> None:
        """speak() a narration line in this process and cancel it once ready() is true."""
        with mock.patch.object(vr, "engines_config_path", return_value=config), \
                mock.patch.object(sys, "argv", ["voice_reply.py", "--use", "narration", "--voice-gender", "female",
                                                "測試"]), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            args = vr.parse_args()

            async def main() -> None:
                task = asyncio.create_task(vr.speak(args))
                for _ in range(200):
                    if ready():
                        break
                    await asyncio.sleep(0.05)
                task.cancel()
                with self.assertRaises(asyncio.CancelledError):
                    await task

            asyncio.run(main())

    @unittest.skipUnless(os.name == "posix", "needs /bin/sh")
    def test_a_second_speak_never_stops_what_the_host_started_in_between(self) -> None:
        """Review2 3: reset_engines kept the first call's list of children, so the second call's cancel
        stopped a process the embedding program had started between the two calls."""
        with mock.patch.object(vr, "engines_config_path", return_value=self.gpu_config()), \
                mock.patch.object(vr, "play_file", mock.AsyncMock(return_value=None)), \
                mock.patch.object(sys, "argv", ["voice_reply.py", "--use", "narration", "--voice-gender", "female",
                                                "測試"]), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(asyncio.run(vr.speak(vr.parse_args())), 0)  # the first call runs an engine
        host = subprocess.Popen(["sleep", "300"])  # the host's own work, started between the two calls
        self.addCleanup(lambda: (host.kill(), host.wait()))
        marker = self.dir / "runner.pid"
        self.speak_and_cancel(self.slow_runner_config(marker), marker.exists)
        time.sleep(0.3)
        self.assertIsNone(host.poll(), "the host's own process was stopped by voice-reply")
        self.assert_gone(int(marker.read_text().strip()))  # voice-reply's own runner was stopped

    @unittest.skipUnless(os.name == "posix", "needs /bin/sh")
    def test_a_process_started_just_after_the_cancel_is_still_stopped(self) -> None:
        """Review2 4: engine_run checks for a cancel, then starts its process; one that starts just after
        stop_engine_children made its list was left running."""
        marker = self.dir / "runner.pid"
        entered = threading.Event()
        real_run = subprocess.run

        def late_run(*a, **k):  # the engine's thread is held up between its check and the start
            entered.set()
            time.sleep(0.3)
            return real_run(*a, **k)

        with mock.patch.object(vr.subprocess, "run", late_run):
            self.speak_and_cancel(self.slow_runner_config(marker), entered.is_set)
        for _ in range(20):  # give a runner that did start time to note its pid
            if marker.exists():
                break
            time.sleep(0.05)
        if marker.exists():
            self.assert_gone(int(marker.read_text().strip()))

    def test_a_short_reply_the_stream_player_never_read_is_played_again(self) -> None:
        """Review2 5: all of a short reply fits in the pipe, so a player stuck before reading a byte looked
        like one that had played it. Nothing says it was heard: the whole-file step plays it."""
        never_reads = self.player("ffplay", "exec sleep 6")
        with mock.patch.dict(sys.modules, {"edge_tts": fake_edge_tts_chunks(2)}), self.recording_popen(), \
                mock.patch.object(vr, "find_stream_player", return_value=[never_reads]), \
                mock.patch.object(vr, "PLAY_SLACK", 0.01, create=True), \
                mock.patch.object(vr, "PLAY_MARGIN_SECONDS", 0.5, create=True), \
                mock.patch.object(vr, "PLAYER_STOP_SECONDS", 0.5), \
                mock.patch.object(vr, "edge_file", mock.AsyncMock(return_value=(True, "mode=edge-file voice=x"))) as whole:
            code, out, err = run_cli("--voice-gender", "female", "測試")
        self.assertEqual(code, 0, err)
        self.assertIn("fallback=edge-file reason=edge-stream-player-failed:ffplay-timeout", err)
        self.assertNotIn("stop=play-failed", err)
        whole.assert_called_once()
        self.assertTrue(all(p.returncode is not None for p in self.procs))

    @unittest.skipUnless(os.name == "posix", "needs process groups")
    def test_ctrl_c_never_leaves_half_an_out_file(self) -> None:
        """Review2 6: the Ming runner and say's mp3 conversion wrote straight to --out, so a cancel left a
        partial file there. Every engine now writes beside --out and moves the finished take onto it."""
        started = self.dir / "started.pid"
        bin_dir = Path(self.player("ffmpeg", f"echo $$ > '{started}'; printf partial > \"$4\"; exec sleep 60  # ffmpeg -y -i IN OUT")).parent
        for name, body in (("say", "if [ \"$3\" = \"-o\" ]; then printf FORMaiff > \"$4\"; fi; exit 0"),
                           ("afplay", "exit 0")):
            (bin_dir / name).write_text("#!/bin/sh\n" + body + "\n", encoding="utf-8")
            (bin_dir / name).chmod(0o755)
        ming = self.dir / "ming-partial.json"
        (self.dir / "ref.wav").write_bytes(b"RIFF")
        ming.write_text(json_dump({
            "ming": {"enabled": True, "command": ["/bin/sh", "-c",
                                                 f"echo $$ > '{started}'; printf RIFFpartial > \"$1\"; exec sleep 60",
                                                 "runner", "{out}"]},
            "narration_refs": {"female": {"ref_audio": str(self.dir / "ref.wav"), "ref_text": "參考"}},
        }), encoding="utf-8")
        cases = (("Ming runner", ["--use", "narration"], "line.wav", ming),
                 ("say, then ffmpeg to mp3", ["--engine", "say", "--say-voice", "Meijia"], "line.mp3", None))
        for label, argv, out_name, config in cases:
            with self.subTest(label):
                started.unlink(missing_ok=True)
                out_dir = self.dir / f"user-folder-{out_name}"
                out_dir.mkdir()
                env = self.cli_env(bin_dir, **({"VOICE_REPLY_ENGINES_CONFIG": str(config)} if config else {}))
                child = subprocess.Popen([sys.executable, str(SCRIPT), *argv, "--voice-gender", "female",
                                          "--out", str(out_dir / out_name), "測試"], env=env, stdin=subprocess.DEVNULL,
                                         stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, start_new_session=True)
                self.addCleanup(self.kill_group, child)
                code, err = self.interrupt_when(child, started)
                self.assertEqual(code, 130, err)
                self.assertEqual(sorted(p.name for p in out_dir.iterdir()), [])  # no partial take, no temp file
                self.assert_gone(int(started.read_text().strip()))

    # Third review and an acceptance check the same evening, each one tested here.

    def ming_runner(self, code: str) -> None:
        (self.dir / "ref.wav").write_bytes(b"RIFF")
        self.config = self.dir / "ming-direct.json"
        self.config.write_text(json_dump({"ming": {"enabled": True, "command": [sys.executable, "-c", code, "{out}"]}}),
                               encoding="utf-8")

    def gpu(self, out: Path):
        args = Namespace(out=str(out), dry_run=False, voice_gender="female")
        with mock.patch.object(vr, "engines_config_path", return_value=self.config):
            return vr.gpu_engine_file("ming", "測試", args, str(self.dir / "ref.wav"), "參考")

    WRITE = "import sys; open(sys.argv[1], 'wb').write(b'RIFFnew take')"

    def read_only_folder(self) -> Path:
        folder = self.dir / "read-only"
        folder.mkdir()
        folder.chmod(0o555)
        self.addCleanup(folder.chmod, 0o755)
        if os.access(folder, os.W_OK):
            self.skipTest("running as a user who can write anywhere")
        return folder

    def test_an_out_folder_that_cannot_be_written_is_an_engine_failure_not_a_traceback(self) -> None:
        """Review3 1: staging --out ran outside the engines' try, so a read-only folder crashed the run."""
        folder = self.read_only_folder()
        self.ming_runner(self.WRITE)
        ok, reason = self.gpu(folder / "line.wav")
        self.assertFalse(ok)
        self.assertTrue(reason.startswith("ming-failed:PermissionError"), reason)
        with mock.patch.dict(sys.modules, {"edge_tts": fake_edge_tts()}):
            ok, reason = asyncio.run(vr.edge_file("測試", Namespace(out=str(folder / "e.mp3"), dry_run=False,
                                                                    voice="v", rate="+0%", volume="+0%", pitch="+0Hz")))
        self.assertFalse(ok)
        self.assertIn("edge-file-failed", reason)
        with mock.patch.dict(sys.modules, ElevenLabsWriting.modules(b"ID3take")), \
                mock.patch.object(vr, "load_elevenlabs_api_key", return_value=FAKE_KEY):
            ok, reason = vr.elevenlabs_file("測試", ElevenLabsWriting.args(folder / "el.mp3"))
        self.assertFalse(ok)
        self.assertIn("elevenlabs-failed", reason)

    def voxcpm2(self, out: Path, run) -> tuple[bool, str]:
        (self.dir / ".venv/bin").mkdir(parents=True, exist_ok=True)
        (self.dir / ".venv/bin/python").write_text("", encoding="utf-8")
        config = self.dir / "vox.json"
        config.write_text('{"voxcpm2": {"enabled": true}}', encoding="utf-8")
        args = Namespace(local_clone_consent=True, breeze_profile="P", dry_run=False, out=str(out))
        with mock.patch.object(vr, "engines_config_path", return_value=config), \
                mock.patch.dict(os.environ, {"VOXCPM2_HOME": str(self.dir), "VOICE_REPLY_VOXCPM2_DEVICE": ""}), \
                mock.patch.object(vr.subprocess, "run", side_effect=run):
            return vr.voxcpm2_clone_file("測試", args)

    @staticmethod
    def cloner(warn: bool = False):
        """subprocess.run stand-in: the clone writes --output (and, like voice_cloner.py inside a repo,
        warns about that path); git commands run for real."""
        real_run = subprocess.run

        def run(argv, **kwargs):
            if Path(argv[0]).name == "git":
                return real_run(argv, **kwargs)
            out = argv[argv.index("--output") + 1]
            Path(out).write_bytes(b"RIFF clone")
            note = f"WARN: {out} is inside the Git repo /x and no .gitignore rule covers it" if warn else ""
            return subprocess.CompletedProcess(argv, 0, "", note)

        return run

    def test_voxcpm2_makes_a_missing_out_folder_and_fails_cleanly_on_a_read_only_one(self) -> None:
        """Review3 1: VoxCPM2 never made --out's folder (FileNotFoundError), and a read-only one crashed."""
        out = self.dir / "new-folder" / "line.wav"
        self.assertEqual(self.voxcpm2(out, self.cloner())[0], True)
        self.assertEqual(out.read_bytes(), b"RIFF clone")
        ok, reason = self.voxcpm2(self.read_only_folder() / "line.wav", self.cloner())
        self.assertFalse(ok)
        self.assertTrue(reason.startswith("voxcpm2-failed:PermissionError"), reason)

    @unittest.skipUnless(shutil.which("git"), "needs git")
    def test_voxcpm2_git_warning_names_out_not_the_temp_file(self) -> None:
        """Review3 5: voice_cloner.py checked the temp name; voice-reply now checks --out itself."""
        repo = self.dir / "repo"
        repo.mkdir()
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        out = repo / "narr" / "line.wav"
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            ok, _ = self.voxcpm2(out, self.cloner(warn=True))
        self.assertTrue(ok)
        lines = [line for line in err.getvalue().splitlines() if line.startswith("WARN:")]
        self.assertEqual(len(lines), 1, err.getvalue())
        self.assertIn(f"WARN: {out} is inside the Git repo", lines[0])
        (repo / ".gitignore").write_text("*.wav\n", encoding="utf-8")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.voxcpm2(out, self.cloner(warn=True))
        self.assertNotIn("WARN:", err.getvalue())

    def test_a_stream_player_that_read_nothing_of_a_longer_reply_is_played_again(self) -> None:
        """Review3 2: a write waiting once proved nothing (on 3.9 the pipe took 8 KiB, on 3.12+ asyncio keeps
        another 64 KiB). Only what the kernel took beyond a pipe's capacity was read by the player."""
        never_reads = self.player("ffplay", "exec sleep 6")
        with mock.patch.dict(sys.modules, {"edge_tts": fake_edge_tts_chunks(17)}), self.recording_popen(), \
                mock.patch.object(vr, "find_stream_player", return_value=[never_reads]), \
                mock.patch.object(vr, "PLAY_SLACK", 0.01, create=True), \
                mock.patch.object(vr, "PLAY_MARGIN_SECONDS", 0.5, create=True), \
                mock.patch.object(vr, "PLAYER_STOP_SECONDS", 0.5), \
                mock.patch.object(vr, "edge_file", mock.AsyncMock(return_value=(True, "mode=edge-file voice=x"))) as whole:
            code, _, err = run_cli("--voice-gender", "female", "測試")
        self.assertEqual(code, 0, err)
        self.assertIn("fallback=edge-file reason=edge-stream-player-failed:ffplay-timeout", err)
        whole.assert_called_once()
        self.assertGreaterEqual(vr.pipe_capacity(), 4096)

    def test_replacing_an_out_keeps_its_mode_its_hard_links_and_a_read_only_one(self) -> None:
        """Review3 3: publish gave a replaced --out the default mode, replaced a read-only one and broke a
        hard link; a runner writing --out itself (the old way) did none of that."""
        self.ming_runner(self.WRITE)
        out = self.dir / "line.wav"
        out.write_bytes(b"OLD")
        out.chmod(0o640)
        self.assertTrue(self.gpu(out)[0])
        self.assertEqual((out.read_bytes(), stat.S_IMODE(out.stat().st_mode)), (b"RIFFnew take", 0o640))
        twin = self.dir / "twin.wav"
        os.link(out, twin)
        self.assertTrue(self.gpu(out)[0])
        self.assertTrue(os.path.samefile(out, twin))
        self.assertEqual(twin.read_bytes(), b"RIFFnew take")
        locked = self.dir / "locked.wav"
        locked.write_bytes(b"KEEP")
        locked.chmod(0o444)
        self.addCleanup(locked.chmod, 0o644)
        if not os.access(locked, os.W_OK):
            ok, reason = self.gpu(locked)
            self.assertFalse(ok)
            self.assertIn("read-only", reason)
            self.assertEqual(locked.read_bytes(), b"KEEP")
        fresh = self.dir / "fresh.wav"
        self.assertTrue(self.gpu(fresh)[0])
        mask = os.umask(0o022)
        os.umask(mask)
        self.assertEqual(stat.S_IMODE(fresh.stat().st_mode), 0o666 & ~mask)  # not mkstemp's 0600

    def test_every_engine_keeps_a_symlinked_out_a_link(self) -> None:
        """Review3 4 (and the acceptance check): Edge, ElevenLabs, Breeze and deliver_audio replaced a
        symlinked --out with a plain 0600 file."""
        store = self.dir / "store"
        store.mkdir()

        def link(name: str) -> Path:
            real = store / f"{name}.bin"
            real.write_bytes(b"OLD")
            real.chmod(0o644)
            path = self.dir / f"{name}.mp3"
            path.symlink_to(real)
            return path

        edge_out = link("edge")
        with mock.patch.dict(sys.modules, {"edge_tts": fake_edge_tts(b"ID3edge")}):
            ok, msg = asyncio.run(vr.edge_file("測試", Namespace(out=str(edge_out), dry_run=False, voice="v",
                                                                 rate="+0%", volume="+0%", pitch="+0Hz")))
        self.assertTrue(ok, msg)
        el_out = link("elevenlabs")
        with mock.patch.dict(sys.modules, ElevenLabsWriting.modules(b"ID3eleven")), \
                mock.patch.object(vr, "load_elevenlabs_api_key", return_value=FAKE_KEY):
            ok, msg = vr.elevenlabs_file("測試", ElevenLabsWriting.args(el_out))
        self.assertTrue(ok, msg)
        breeze_out = link("breeze")

        class Client:
            def __init__(self, api_key: str) -> None:
                self.text_to_speech = types.SimpleNamespace(
                    convert=lambda *_a, **_k: types.SimpleNamespace(content=b"ID3breeze"))

        breeze = types.ModuleType("breeze_blue")
        breeze.BreezeBlue = Client
        breeze.BillingInsufficientCreditsError = type("BillingInsufficientCreditsError", (Exception,), {})
        with mock.patch.dict(sys.modules, {"breeze_blue": breeze}), \
                mock.patch.object(vr, "load_breeze_api_key", return_value=FAKE_KEY), \
                mock.patch.object(vr, "resolve_breeze_voice_id", return_value="voc_x"):
            ok, msg = vr.breeze_file("測試", Namespace(dry_run=False, out=str(breeze_out), breeze_profile=None,
                                                         breeze_model=None, breeze_language="zh",
                                                         breeze_speaker_boost=False, voice_gender="male"))
        self.assertTrue(ok, msg)
        drama_out = link("drama3")
        raw = vr.engine_temp(".voice-reply-drama3-", ".mp3", self.dir)
        raw.write_bytes(b"ID3drama")
        self.assertEqual(vr.deliver_audio(raw, drama_out, ".mp3", "drama3")[0], True)
        for name, content in (("edge", b"ID3edge"), ("elevenlabs", b"ID3eleven"), ("breeze", b"ID3breeze"),
                              ("drama3", b"ID3drama")):
            with self.subTest(engine=name):
                self.assertTrue((self.dir / f"{name}.mp3").is_symlink())
                real = store / f"{name}.bin"
                self.assertEqual((real.read_bytes(), stat.S_IMODE(real.stat().st_mode)), (content, 0o644))
        self.assertEqual([p.name for p in list(self.dir.iterdir()) + list(store.iterdir())
                          if p.name.startswith(".voice-reply-")], [])

    def test_a_take_crossing_file_systems_is_copied_and_say_stages_where_it_writes(self) -> None:
        """Review3 6: say without ffmpeg staged its AIFF in a symlinked --out's target folder but moved it
        beside the link (EXDEV across disks). Temp files now sit where the take is written, and publish
        copies when a rename cannot cross file systems."""
        real_replace = os.replace
        moves = []

        def cross_device(src, dst):
            moves.append((Path(src).parent, Path(dst).parent))
            if Path(src).parent != Path(dst).parent:
                raise OSError(errno.EXDEV, "Cross-device link")
            return real_replace(src, dst)

        elsewhere = self.dir / "other-disk"
        elsewhere.mkdir()
        (elsewhere / "say.bin").write_bytes(b"OLD")
        out = self.dir / "say.wav"
        out.symlink_to(elsewhere / "say.bin")
        say = self.player("say", "if [ \"$3\" = \"-o\" ]; then printf FORMaiff > \"$4\"; fi; exit 0")
        args = Namespace(dry_run=False, out=str(out), say_voice="Meijia", voice_gender=None)
        with mock.patch.object(vr.shutil, "which", side_effect=lambda name: say if name == "say" else None), \
                mock.patch.object(vr.os, "replace", side_effect=cross_device):
            ok, msg = vr.say_fallback("測試", args)
        self.assertTrue(ok, msg)
        self.assertIn(f"output={self.dir / 'say.aiff'}", msg)
        self.assertEqual((self.dir / "say.aiff").read_bytes(), b"FORMaiff")
        self.assertTrue(all(src == dst for src, dst in moves), moves)
        temp = vr.engine_temp(".voice-reply-x-", ".wav", elsewhere)
        temp.write_bytes(b"RIFFcopied")
        with mock.patch.object(vr.os, "replace", side_effect=OSError(errno.EXDEV, "Cross-device link")):
            vr.publish(temp, self.dir / "copied.wav")
        self.assertEqual((self.dir / "copied.wav").read_bytes(), b"RIFFcopied")
        self.assertFalse(temp.exists())

    def test_ctrl_c_on_say_out_names_the_program_it_stopped(self) -> None:
        """Review3 7: an ffmpeg stopped by Ctrl+C while converting say's take was reported as say speaking."""
        say = self.player("say", "if [ \"$3\" = \"-o\" ]; then printf FORMaiff > \"$4\"; fi; exit 0")
        ffmpeg = self.player("ffmpeg", "kill -INT $$")
        args = Namespace(dry_run=False, out=str(self.dir / "line.mp3"), say_voice="Meijia", voice_gender=None)
        vr.CANCEL.update(note=None, reported=False)
        with mock.patch.object(vr.shutil, "which", side_effect=lambda name: {"say": say, "ffmpeg": ffmpeg}.get(name)):
            with self.assertRaises(KeyboardInterrupt):
                vr.say_fallback("測試", args)
        self.assertIn("while ffmpeg converted the take for --out", vr.CANCEL["note"])
        self.assertEqual([p.name for p in self.dir.iterdir() if p.name.startswith((".voice-reply-", "line"))], [])

    def test_an_earlier_speak_thread_starts_and_writes_nothing_after_a_new_call(self) -> None:
        """Review3 9: a cancelled speak() whose engine thread was still blocked could, once the next
        speak() cleared ENGINE_STOP, start processes or publish to its own --out."""
        release, entered = threading.Event(), threading.Event()
        self.addCleanup(release.set)
        calls = []

        def runner(argv, **_kwargs):  # the first call blocks; afterwards it writes {out} like a runner
            calls.append(list(argv))
            entered.set()
            release.wait(10)
            Path(argv[-1]).write_bytes(b"RIFF late take")
            return subprocess.CompletedProcess(argv, 0, "", "")

        self.ming_runner(self.WRITE)
        old_out = self.dir / "first.wav"
        with mock.patch.object(vr, "engines_config_path", return_value=self.config), \
                mock.patch.object(vr, "engine_processes", return_value=[], create=True), \
                mock.patch.object(vr.subprocess, "run", side_effect=runner), \
                mock.patch.object(sys, "argv", ["voice_reply.py", "--use", "narration", "--engine", "ming",
                                                "--ref-audio", str(self.dir / "ref.wav"), "--ref-text", "參考",
                                                "--voice-gender", "female", "--out", str(old_out), "測試"]), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            first = vr.parse_args()

            async def main() -> None:
                task = asyncio.create_task(vr.speak(first))
                while not entered.is_set():
                    await asyncio.sleep(0.02)
                task.cancel()
                with self.assertRaises(asyncio.CancelledError):
                    await task
                with mock.patch.object(sys, "argv", ["voice_reply.py", "--engine", "say", "--say-voice", "Meijia",
                                                     "--dry-run", "測試"]):
                    await vr.speak(vr.parse_args())  # the host's next call (no process): a new generation
                release.set()
                await asyncio.sleep(0.5)  # the old thread runs on

            asyncio.run(main())
        self.assertFalse(old_out.exists(), "the cancelled call's thread published its take")
        self.assertEqual(len(calls), 1)

    # 8. Rechecked third-round code: the held success line.

    def test_held_stdout_reaches_the_real_stdout_only_when_released(self) -> None:
        real = io.StringIO()
        held = vr.Recorder(real, hold=True)
        held.write("mode=ming-file output=<temp>\n")
        held.flush()
        self.assertEqual(real.getvalue(), "")
        held.release()
        self.assertEqual(real.getvalue(), "mode=ming-file output=<temp>\n")
        held.write("later\n")  # released: passes straight on
        self.assertTrue(real.getvalue().endswith("later\n"))



class EarlierTakeTests(unittest.TestCase):
    """2026-12-29: a second run with the same --out replaced a take that had cost credit."""

    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(os.path.realpath(folder.name))
        self.out = self.dir / "line.mp3"

    def make(self, data: bytes, engine: str, out: Path | None = None) -> str:
        fresh = vr.engine_temp(".voice-reply-", ".mp3", self.dir)
        fresh.write_bytes(data)
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            vr.publish(fresh, out or self.out, engine)
        self.assertFalse(fresh.exists())
        return err.getvalue()

    def kept(self) -> list[bytes]:
        return sorted(p.read_bytes() for p in self.dir.glob("_prev/*/*"))

    def test_a_paid_take_is_kept_whatever_replaces_it(self) -> None:
        for engine in vr.PAID_ENGINES:
            with self.subTest(engine):
                self.make(b"paid " + engine.encode(), engine)
                said = self.make(b"new", "edge")
                self.assertEqual((self.out.read_bytes(), self.kept()), (b"new", [b"paid " + engine.encode()]))
                [spare] = self.dir.glob("_prev/*/line.mp3")
                self.assertEqual(said.strip(), f"note=earlier-take-kept={spare}")
                shutil.rmtree(self.dir / "_prev")
                self.out.unlink()

    def test_free_takes_are_simply_replaced(self) -> None:
        for engine in ("edge", "local", "say", "ming", "voxcpm2", "drama3-local", "macos-neural"):
            self.assertEqual(self.make(engine.encode(), engine), "")
        self.make(b"free", "edge")
        self.assertEqual(self.make(b"paid", "elevenlabs"), "")       # what counts is the file that would go
        self.assertFalse((self.dir / "_prev").exists())

    def test_a_file_voice_reply_did_not_make_or_that_was_edited_is_kept(self) -> None:
        self.out.write_bytes(b"my own recording")
        self.make(b"first", "edge")
        self.out.write_bytes(b"first, cut shorter by hand")
        self.make(b"second", "edge")
        self.assertEqual(self.kept(), [b"first, cut shorter by hand", b"my own recording"])

    def test_nothing_is_kept_when_nothing_would_be_lost(self) -> None:
        self.out.write_bytes(b"")                                     # a placeholder another script made
        self.assertEqual(self.make(b"take", "breeze"), "")
        self.assertEqual(self.make(b"take", "breeze"), "")            # the same audio again
        self.assertFalse((self.dir / "_prev").exists())

    def test_two_in_one_second_do_not_share_a_folder(self) -> None:
        with mock.patch.object(vr.time, "strftime", return_value="20261229-070000"):
            for n in range(4):
                self.make(b"take %d" % n, "fish")
        self.assertEqual(self.kept(), [b"take 0", b"take 1", b"take 2"])
        self.assertEqual(self.out.read_bytes(), b"take 3")

    def test_a_take_that_cannot_be_put_there_leaves_everything_as_it_was(self) -> None:
        self.make(b"paid", "elevenlabs")
        self.out.chmod(0o640)
        fresh = vr.engine_temp(".voice-reply-", ".mp3", self.dir)
        fresh.write_bytes(b"new")
        with mock.patch.object(vr, "put_take", side_effect=OSError(28, "No space left")), self.assertRaises(OSError):
            vr.publish(fresh, self.out, "edge")
        self.assertEqual((self.out.read_bytes(), stat.S_IMODE(self.out.stat().st_mode)), (b"paid", 0o640))
        self.assertFalse((self.dir / "_prev").exists())
        self.make(b"new", "edge")                                     # and the file that takes its place keeps its mode
        self.assertEqual(stat.S_IMODE(self.out.stat().st_mode), 0o640)

    def test_links_and_read_only_files(self) -> None:
        store = self.dir / "store"
        store.mkdir()
        (store / "real.mp3").write_bytes(b"own")
        link = self.dir / "link.mp3"
        link.symlink_to(store / "real.mp3")
        self.make(b"new", "edge", link)
        self.assertTrue(link.is_symlink())
        self.assertEqual((link.read_bytes(), [p.read_bytes() for p in store.glob("_prev/*/real.mp3")]), (b"new", [b"own"]))
        twin = self.dir / "twin.mp3"                                  # a hard link: every name sees the new take
        self.out.write_bytes(b"both names")
        os.link(self.out, twin)
        self.make(b"newer", "edge")
        self.assertEqual((self.out.read_bytes(), twin.read_bytes(), self.kept()), (b"newer", b"newer", [b"both names"]))
        shutil.rmtree(self.dir / "_prev")
        twin.unlink()
        self.out.write_bytes(b"locked")
        self.out.chmod(0o400)
        fresh = vr.engine_temp(".voice-reply-", ".mp3", self.dir)
        fresh.write_bytes(b"no")
        with self.assertRaises(PermissionError):
            vr.publish(fresh, self.out, "edge")
        self.assertEqual(self.out.read_bytes(), b"locked")
        self.assertFalse((self.dir / "_prev").exists())

    def test_a_note_that_cannot_be_written_does_not_cost_the_take(self) -> None:
        blocked = self.dir / "file"
        blocked.write_bytes(b"x")
        with mock.patch.dict(os.environ, {"AGENT_DATA_HOME": str(blocked)}):
            self.make(b"take", "edge")
            self.make(b"again", "edge")
        self.assertEqual((self.out.read_bytes(), self.kept()), (b"again", [b"take"]))      # not known: kept

    def test_a_broken_shelf_never_costs_the_new_take(self) -> None:
        """Review 2026-12-29: _prev as a dead link looped for ever, _prev as a file lost the new take."""
        for make in (lambda p: p.symlink_to(self.dir / "nowhere" / "deep"), lambda p: p.write_bytes(b"not a folder")):
            make(self.dir / "_prev")
            self.make(b"paid", "elevenlabs")
            said = self.make(b"new", "edge")
            [spare] = self.dir.glob("line.before-*.mp3")
            self.assertEqual((self.out.read_bytes(), spare.read_bytes()), (b"new", b"paid"))
            self.assertIn(str(spare), said)
            for gone in (spare, self.out, self.dir / "_prev"):
                gone.unlink()
        self.make(b"paid", "fish")                                     # and it goes back when the new one cannot be put there
        (self.dir / "_prev").write_bytes(b"not a folder")
        fresh = vr.engine_temp(".voice-reply-", ".mp3", self.dir)
        fresh.write_bytes(b"new")
        with mock.patch.object(vr, "put_take", side_effect=OSError(28, "No space left")), self.assertRaises(OSError):
            vr.publish(fresh, self.out, "edge")
        self.assertEqual((self.out.read_bytes(), list(self.dir.glob("*.before-*"))), (b"paid", []))

    def test_many_runs_with_the_same_out_lose_nothing(self) -> None:
        """Four programs, one --out: every paid take is at --out or in _prev, and none of them fails."""
        code = ("import sys, os; sys.path.insert(0, sys.argv[1]); import voice_reply as vr; from pathlib import Path\n"
                "for n in range(8):\n"
                "    fresh = vr.engine_temp('.voice-reply-', '.mp3', Path(sys.argv[2]).parent)\n"
                "    fresh.write_bytes(f'{sys.argv[3]}-{n}'.encode())\n"
                "    vr.publish(fresh, Path(sys.argv[2]), 'breeze')\n")
        runs = [subprocess.Popen([sys.executable, "-B", "-c", code, str(SCRIPTS_DIR), str(self.out), name], stdin=subprocess.DEVNULL,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.PIPE) for name in "abcd"]
        for run in runs:
            _, err = run.communicate(timeout=60)
            self.assertEqual(run.returncode, 0, err.decode()[-600:])
        self.assertEqual(sorted([self.out.read_bytes(), *self.kept()]), sorted(f"{who}-{n}".encode() for who in "abcd" for n in range(8)))

    def test_the_cloud_routes_say_who_made_the_take(self) -> None:
        """deliver_audio hands its engine on, with and without a conversion."""
        for name, engine in (("a.mp3", "elevenlabs"), ("b.wav", "breeze")):
            raw, out = self.dir / f"raw-{name}.mp3", self.dir / name
            raw.write_bytes(b"cloud")
            fake = lambda cmd, **_: Path(cmd[-1]).write_bytes(b"converted")      # noqa: E731
            with mock.patch.object(vr, "engine_run", side_effect=fake), mock.patch.object(vr.shutil, "which", return_value="/ffmpeg"):
                self.assertTrue(vr.deliver_audio(raw, out, ".mp3", engine)[0])
            self.assertEqual(vr.take_note(out).read_text(encoding="utf-8").split()[1], engine)


class FinalVerifyFixTests(unittest.TestCase):
    """The last fresh verification (2026-12-15): a hard-linked --out copied in place lost its old take on
    a full disk; the module cleanup that puts SIGINT back did not run on Python 3.9; the pipe size was
    measured on a pipe while Python before 3.12 gives a subprocess's stdin a socketpair."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory(prefix="vr-final-")
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        vr.reset_engines()

    def test_a_hard_linked_out_keeps_its_old_take_when_the_copy_fails(self) -> None:
        out = self.dir / "line.wav"
        out.write_bytes(b"RIFFold take")
        twin = self.dir / "twin.wav"
        os.link(out, twin)
        temp = vr.engine_temp(".voice-reply-x-", ".wav", self.dir)
        temp.write_bytes(b"RIFFnew take, longer")
        real_copy = shutil.copyfile

        def disk_full(src, dst, *args, **kwargs):
            if Path(src) == temp:
                with open(dst, "wb") as handle:  # the copy got part way, then the disk filled up
                    handle.write(b"RIF")
                raise OSError(errno.ENOSPC, "No space left on device")
            return real_copy(src, dst, *args, **kwargs)

        with mock.patch.object(vr.shutil, "copyfile", side_effect=disk_full):
            with self.assertRaises(OSError):
                vr.publish(temp, out)
        self.assertEqual(out.read_bytes(), b"RIFFold take")
        self.assertTrue(os.path.samefile(out, twin))
        self.assertEqual([p.name for p in self.dir.iterdir() if p.name.startswith(".voice-reply-old-")], [])
        vr.publish(temp, out)  # and a copy that works still reaches every link
        self.assertEqual(twin.read_bytes(), b"RIFFnew take, longer")

    def test_across_file_systems_the_take_is_renamed_from_beside_out(self) -> None:
        out = self.dir / "line.wav"
        out.write_bytes(b"OLD")
        temp = vr.engine_temp(".voice-reply-x-", ".wav", self.dir / "elsewhere")
        temp.write_bytes(b"RIFFnew")
        real_replace = os.replace
        calls = []

        def only_across(src, dst):
            calls.append(Path(src).parent == Path(dst).parent)
            if Path(src).parent != Path(dst).parent:
                raise OSError(errno.EXDEV, "Cross-device link")
            return real_replace(src, dst)

        with mock.patch.object(vr.os, "replace", side_effect=only_across):
            vr.publish(temp, out)
        self.assertEqual(out.read_bytes(), b"RIFFnew")
        self.assertEqual(calls, [False, True])  # the second move is a same-folder rename, not a copy
        self.assertFalse(temp.exists())
        self.assertEqual([p.name for p in self.dir.iterdir() if p.name.startswith(".voice-reply-")], [])

    def test_sigint_goes_back_to_ignored_after_this_module(self) -> None:
        here = sys.modules[__name__]
        before = signal.getsignal(signal.SIGINT)
        self.addCleanup(signal.signal, signal.SIGINT, before)
        patch = mock.patch.object(here, "SIGINT_WAS_IGNORED", [])  # the module's own flag stays as it was
        patch.start()
        self.addCleanup(patch.stop)
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        here.setUpModule()
        self.assertIs(signal.getsignal(signal.SIGINT), signal.default_int_handler)
        here.tearDownModule()
        self.assertIs(signal.getsignal(signal.SIGINT), signal.SIG_IGN)

    def test_pipe_size_covers_the_socketpair_on_older_asyncio(self) -> None:
        vr.PIPE_CAPACITY.clear()
        self.addCleanup(vr.PIPE_CAPACITY.clear)
        with mock.patch.object(vr.sys, "version_info", (3, 9, 6)), \
                mock.patch.object(vr.socket, "socketpair", wraps=vr.socket.socketpair) as pair:
            size = vr.pipe_capacity()
        pair.assert_called_once()
        self.assertGreaterEqual(size, 4096)
        for version, socketpair in (((3, 10, 21), True), ((3, 10, 22), False), ((3, 11, 14), True),
                                    ((3, 11, 15), False), ((3, 12, 0), False), ((3, 15, 3), False)):
            with self.subTest(version=version), mock.patch.object(vr.sys, "version_info", version):
                self.assertEqual(vr.stdin_is_socketpair(), socketpair)

    def test_a_failed_put_back_keeps_the_old_take_and_names_it(self) -> None:
        out = self.dir / "line.wav"
        out.write_bytes(b"RIFFold take")
        twin = self.dir / "twin.wav"
        os.link(out, twin)
        temp = vr.engine_temp(".voice-reply-x-", ".wav", self.dir)
        temp.write_bytes(b"RIFFnew take")
        real_copy = shutil.copyfile

        def disk_full(src, dst, *args, **kwargs):
            if Path(dst) == out or Path(dst).resolve() == out.resolve():
                with open(dst, "wb") as handle:  # the new take and the put-back both stop part way
                    handle.write(b"RI")
                raise OSError(errno.ENOSPC, "No space left on device")
            return real_copy(src, dst, *args, **kwargs)

        err = io.StringIO()
        with mock.patch.object(vr.shutil, "copyfile", side_effect=disk_full), contextlib.redirect_stderr(err):
            with self.assertRaises(OSError) as caught:
                vr.publish(temp, out)
        kept = [p for p in self.dir.iterdir() if p.name.startswith(".voice-reply-old-")]
        self.assertEqual(len(kept), 1)
        self.assertEqual(kept[0].read_bytes(), b"RIFFold take")
        self.assertIn(str(kept[0]), str(caught.exception))
        self.assertIn(f"old-take-kept={kept[0].resolve()}", err.getvalue())  # whole, even if the engine's line is cut
        self.assertNotIn(kept[0], vr.ENGINE_TEMPS)  # a cancel's clean-up does not remove it


class MacNeuralTimeLimitTests(unittest.TestCase):
    """2026-12-19: weekly-update-check's dry run sat about 10 minutes in the on-device route (Edge failed, then
    `macos_voice.js speak` until AppleScript error -2700) before stop=no-male-on-device-voice. Cause: the script
    waited for an empty buffer that macOS 27 no longer sends, though the take was complete within 2 seconds.
    The script now ends on the synthesizer's "finished" signal, and the limits follow the text. Every test here
    uses fake osascript / say programs (no voice, no sound); the JS selftest runs simulated synthesizers."""

    MALE_TEXT = "每週更新檢查"

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory(prefix="vr-macos-")
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        patcher = mock.patch.object(vr.tempfile, "tempdir", str(self.dir))
        patcher.start()
        self.addCleanup(patcher.stop)
        vr.reset_engines()
        self.addCleanup(vr.reset_engines)
        self.bin = self.dir / "bin"
        self.bin.mkdir()
        self.pidfile = self.dir / "fake.pid"
        self.argsfile = self.dir / "fake.args"

    def fake(self, name: str, body: str) -> None:
        """A fake program on PATH: notes its pid and arguments, then runs body under /bin/sh."""
        path = self.bin / name
        path.write_text(f"#!/bin/sh\necho $$ >> '{self.pidfile}'\nprintf '%s\\n' \"$@\" > '{self.argsfile}'\n{body}\n",
                        encoding="utf-8")
        path.chmod(0o755)

    def run_timed(self, *argv: str) -> tuple[int, str, float]:
        with mock.patch.dict(os.environ, {"PATH": f"{self.bin}:/usr/bin:/bin"}):
            start = time.monotonic()
            code, out, err = run_cli(*argv)
            return code, err, time.monotonic() - start

    def assert_fakes_gone(self) -> None:
        for line in self.pidfile.read_text().split():
            pid = int(line)
            for _ in range(60):
                try:
                    os.kill(pid, 0)
                except ProcessLookupError:
                    break
                time.sleep(0.05)
            else:
                os.kill(pid, signal.SIGKILL)
                self.fail(f"the fake program (pid {pid}) was left running")

    def test_a_hanging_osascript_is_stopped_at_its_limit_and_the_male_route_stops(self) -> None:
        """Before: timeout=660 (11 minutes) whatever the text. Now the text's limit plus a grace period."""
        self.fake("osascript", "exec sleep 300")
        with mock.patch.object(vr, "macos_neural_limit", return_value=1), \
                mock.patch.object(vr, "MACOS_NEURAL_GRACE_SECONDS", 1.0):
            code, err, took = self.run_timed("--engine", "say", "--voice-gender", "male",
                                             "--out", str(self.dir / "check.mp3"), self.MALE_TEXT)
        self.assertEqual(code, 1, err)
        self.assertIn("macos-neural-failed:timeout:osascript did not finish within 2s", err)
        self.assertIn("stop=no-male-on-device-voice", err)
        self.assertLess(took, 10, err)
        self.assert_fakes_gone()
        self.assertEqual(self.argsfile.read_text().split("\n")[-2], "1")  # the limit reaches the script too

    def test_the_limit_follows_the_text_instead_of_eleven_minutes(self) -> None:
        seen = []

        def speak(argv, **kwargs):
            seen.append((argv, kwargs.get("timeout")))
            Path(argv[7]).write_bytes(b"caff")  # osascript -l JavaScript <js> speak <voice> <text> <out.caf> <limit>
            return subprocess.CompletedProcess(argv, 0, "frames=1", "")

        long_text = "今天的每週更新檢查已經完成。" * 20
        with mock.patch.object(vr.shutil, "which", side_effect=lambda name: f"/usr/bin/{name}" if name == "osascript"
                               else None), \
                mock.patch.object(vr.subprocess, "run", side_effect=speak):
            for text in (self.MALE_TEXT, long_text):
                code, _, err = run_cli("--engine", "say", "--voice-gender", "male",
                                       "--out", str(self.dir / "line.caf"), text)
                self.assertEqual(code, 0, err)
        (short_argv, short_timeout), (long_argv, long_timeout) = seen
        short_limit = vr.say_seconds(self.MALE_TEXT) * vr.PLAY_SLACK + vr.MACOS_NEURAL_MARGIN_SECONDS
        self.assertEqual(short_argv[-1], str(-int(-short_limit // 1)))  # whole seconds, rounded up
        self.assertEqual(short_timeout, int(short_argv[-1]) + vr.MACOS_NEURAL_GRACE_SECONDS)
        self.assertLess(short_timeout, 60)  # was 660 for every text
        self.assertGreater(long_timeout, short_timeout)
        self.assertEqual(long_argv[-1], str(vr.macos_neural_limit(long_text)))

    def test_the_scripts_own_timeout_is_reported_without_its_folder(self) -> None:
        script = SCRIPTS_DIR / "macos_voice.js"
        self.fake("osascript", f"echo '{script}: execution error: Error: Error: timeout:no end of the take within "
                               "35s frames=0 (-2700)' >&2\nexit 1")
        code, err, took = self.run_timed("--engine", "say", "--voice-gender", "male",
                                         "--out", str(self.dir / "check.mp3"), self.MALE_TEXT)
        self.assertEqual(code, 1, err)
        self.assertIn("macos-neural-failed:timeout:no end of the take within 35s frames=0 "
                      "stop=no-male-on-device-voice", err)
        self.assertNotIn(str(SCRIPTS_DIR), err)  # the long personal folder name stays out of logs and reports
        self.assertLess(took, 5, err)

    def test_a_missing_voice_is_skipped_at_once(self) -> None:
        self.fake("osascript", "echo 'macos_voice.js: execution error: Error: Error: voice-not-installed:x (-2700)' >&2\n"
                               "exit 1")
        self.fake("say", 'while [ $# -gt 0 ]; do if [ "$1" = -o ]; then shift; printf FORM > "$1"; fi; shift; done')
        code, err, took = self.run_timed("--engine", "say", "--voice-gender", "male",
                                         "--out", str(self.dir / "check.mp3"), self.MALE_TEXT)
        self.assertEqual(code, 1, err)
        self.assertIn("macos-neural-voice-missing:Chenghan", err)
        self.assertIn("stop=no-male-on-device-voice", err)
        self.assertLess(took, 5, err)
        out = self.dir / "female.aiff"
        code, err, took = self.run_timed("--engine", "say", "--voice-gender", "female", "--out", str(out), "測試")
        self.assertEqual(code, 0, err)
        self.assertIn("fallback=say reason=macos-neural-voice-missing:Shufen", err)
        self.assertEqual(out.read_bytes(), b"FORM")
        self.assertLess(took, 5, err)

    def test_the_dry_run_voice_check_has_a_limit(self) -> None:
        self.fake("osascript", "exec sleep 300")
        with mock.patch.object(vr, "MACOS_CHECK_SECONDS", 1.0):
            code, err, took = self.run_timed("--engine", "say", "--voice-gender", "male", "--dry-run", self.MALE_TEXT)
        self.assertEqual(code, 1, err)
        self.assertIn("macos-neural-failed:timeout:the voice check did not answer within 1s", err)
        self.assertLess(took, 10, err)
        self.assert_fakes_gone()

    def test_say_writing_a_file_has_a_limit_and_does_not_repeat_the_text(self) -> None:
        self.fake("osascript", "echo 'execution error: Error: voice-not-installed:x (-2700)' >&2\nexit 1")
        self.fake("say", "exec sleep 300")
        secret = "機密測試"
        with mock.patch.object(vr, "PLAY_MARGIN_SECONDS", 0.5):
            code, err, took = self.run_timed("--engine", "say", "--voice-gender", "female",
                                             "--out", str(self.dir / "line.aiff"), secret)
        self.assertEqual(code, 1, err)
        limit = -int(-(vr.say_seconds(secret) * vr.PLAY_SLACK + 0.5) // 1)
        self.assertIn(f"macos-say-failed:timeout:say did not finish writing within {limit}s", err)
        self.assertNotIn(secret, err)
        self.assertLess(took, limit + 5, err)
        self.assert_fakes_gone()
        self.assertEqual([p.name for p in self.dir.iterdir() if p.name.startswith(".voice-reply-say-")], [])

    @unittest.skipUnless(sys.platform == "darwin" and os.path.exists("/usr/bin/osascript"), "needs macOS osascript")
    def test_macos_voice_js_ends_on_the_finished_signal(self) -> None:
        """The JS waiting logic against simulated synthesizers (no voice is loaded, nothing is written): the
        macOS 27 pattern (last buffer of one frame, then didFinish) ends in under a second of simulated time,
        an empty buffer still ends it, and no end signal fails as stalled instead of passing a cut take."""
        result = subprocess.run(["/usr/bin/osascript", "-l", "JavaScript", str(SCRIPTS_DIR / "macos_voice.js"),
                                 "selftest"], capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ok macos27-delegate-finish frames=50689", result.stdout)
        self.assertIn("ok no-end-signal stalled:", result.stdout)
        self.assertIn("ok write-refused write-failed:write-returned-false:", result.stdout)
        self.assertIn("ok cannot-open-output write-failed:cannot-open-output:", result.stdout)
        self.assertIn("selftest ok 9", result.stdout)

    # Fresh review the same morning (1 medium, 1 low, and its suggestions), each one tested here.

    # A file AVAudioFile was writing, closed after 3 buffers: every later write returns false (as on a full
    # disk) without throwing. Runs macos_voice.js's own functions (its run() left out).
    REFUSED_WRITE_JS = (
        'ObjC.import("AVFoundation");\n'
        "function run(argv) {\n"
        "  const src = $.NSString.stringWithContentsOfFileEncodingError(argv[0], $.NSUTF8StringEncoding, null).js;\n"
        '  const lib = eval("(function(){" + src.replace(/function run\\(argv\\)[\\s\\S]*$/, "") +\n'
        '                   "; return {newStatus, onBuffer, waitForTake, writeBuffer};})()");\n'
        "  const fmt = $.AVAudioFormat.alloc.initStandardFormatWithSampleRateChannels(48000, 1);\n"
        "  const buf = $.AVAudioPCMBuffer.alloc.initWithPCMFormatFrameCapacity(fmt, 512);\n"
        "  buf.frameLength = 512;\n"
        "  const take = { file: null };\n"
        "  const status = lib.newStatus();\n"
        "  let clock = 0;\n"
        "  for (let i = 0; i < 10; i++) {\n"
        "    if (i === 3) take.file.close;\n"
        "    clock += 0.01;\n"
        "    lib.onBuffer(status, 512, clock, function () { lib.writeBuffer(take, buf, argv[1]); });\n"
        "  }\n"
        "  status.finished = true;\n"
        "  return lib.waitForTake(status, () => clock, (s) => { clock += s; }, 20, 15, 0.3);\n"
        "}\n"
    )

    @unittest.skipUnless(sys.platform == "darwin" and os.path.exists("/usr/bin/osascript"), "needs macOS osascript")
    def test_a_refused_write_fails_instead_of_passing_a_short_take(self) -> None:
        """Review 1 (medium): writeFromBufferError's false was not checked, so 3 of 10 buffers written ended
        as frames=5120 with exit 0 and the short file passed as the take. Now write-failed, exit 1."""
        harness = self.dir / "refused_write.js"
        harness.write_text(self.REFUSED_WRITE_JS, encoding="utf-8")
        result = subprocess.run(["/usr/bin/osascript", "-l", "JavaScript", str(harness),
                                 str(SCRIPTS_DIR / "macos_voice.js"), str(self.dir / "take.caf")],
                                capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("write-failed:write-returned-false:", result.stderr)
        self.assertNotIn("frames=", result.stdout)

    def test_a_write_failure_in_the_script_follows_the_stop_rule(self) -> None:
        self.fake("osascript", "echo 'macos_voice.js: execution error: Error: Error: write-failed:write-returned-false:"
                               "com.apple.coreaudio.avfaudio -43 (-2700)' >&2\nexit 1")
        code, err, _ = self.run_timed("--engine", "say", "--voice-gender", "male",
                                      "--out", str(self.dir / "check.mp3"), self.MALE_TEXT)
        self.assertEqual(code, 1, err)
        self.assertIn("macos-neural-failed:write-failed:write-returned-false:com.apple.coreaudio.avfaudio -43 "
                      "stop=no-male-on-device-voice", err)
        self.assertFalse((self.dir / "check.mp3").exists())

    def test_the_female_voice_moves_on_to_say_after_a_stall_or_a_timeout(self) -> None:
        say_writes = 'while [ $# -gt 0 ]; do if [ "$1" = -o ]; then shift; printf FORM > "$1"; fi; shift; done'
        script = SCRIPTS_DIR / "macos_voice.js"
        self.fake("osascript", f"echo '{script}: execution error: Error: Error: stalled:no new audio and no end "
                               "signal for 15s frames=5120 (-2700)' >&2\nexit 1")
        self.fake("say", say_writes)
        out = self.dir / "stalled.aiff"
        code, err, _ = self.run_timed("--engine", "say", "--voice-gender", "female", "--out", str(out), "測試")
        self.assertEqual(code, 0, err)
        self.assertIn("fallback=say reason=macos-neural-failed:stalled:no new audio and no end signal for 15s "
                      "frames=5120", err)
        self.assertNotIn(str(SCRIPTS_DIR), err)
        self.assertEqual(out.read_bytes(), b"FORM")

        self.fake("osascript", "exec sleep 300")
        self.fake("say", say_writes)
        out = self.dir / "timeout.aiff"
        with mock.patch.object(vr, "macos_neural_limit", return_value=1), \
                mock.patch.object(vr, "MACOS_NEURAL_GRACE_SECONDS", 1.0):
            code, err, took = self.run_timed("--engine", "say", "--voice-gender", "female", "--out", str(out), "測試")
        self.assertEqual(code, 0, err)
        self.assertIn("fallback=say reason=macos-neural-failed:timeout:osascript did not finish within 2s", err)
        self.assertEqual(out.read_bytes(), b"FORM")
        self.assertLess(took, 10, err)
        self.assert_fakes_gone()

    def test_a_failed_say_names_neither_the_text_nor_the_out_folder(self) -> None:
        """Review 2 (low): say's CalledProcessError went through concise_error, which printed the whole command:
        the text and the folder of --out (a cloud-drive path carries the account's e-mail address)."""
        self.fake("osascript", "echo 'execution error: Error: voice-not-installed:x (-2700)' >&2\nexit 1")
        folder = self.dir / "GoogleDrive-someone@example.com" / "我的雲端硬碟"
        folder.mkdir(parents=True)
        secret = "機密文字不可出現"
        for body, ended in (("exit 1", "exit-1"), ("kill -TERM $$", "signal-15")):
            with self.subTest(say=body):
                self.fake("say", body)
                code, err, _ = self.run_timed("--engine", "say", "--voice-gender", "female",
                                              "--out", str(folder / "line.aiff"), secret)
                self.assertEqual(code, 1, err)
                self.assertIn(f"macos-say-failed:{ended}", err)
                self.assertNotIn(secret, err)
                self.assertNotIn("example.com", err)
                self.assertNotIn(str(self.dir), err)
                self.assertEqual([p.name for p in folder.iterdir()], [])  # the temp AIFF was removed too

    def test_the_edge_upgrade_hint_names_no_personal_folder(self) -> None:
        msg = vr.edge_error("edge-file-failed", Exception("403, message='Invalid response status'"))
        self.assertIn("hint=edge-tts-may-be-outdated;upgrade-with:bash voice-reply/scripts/install_voice_reply.sh",
                      msg)
        self.assertNotIn(str(SCRIPTS_DIR), msg)
        self.assertNotIn(str(Path.home()), msg)

    @unittest.skipUnless(os.environ.get("VOICE_REPLY_TEST_MAC_VOICE") == "1",
                         "opt-in: VOICE_REPLY_TEST_MAC_VOICE=1 synthesizes one short line with the female on-device "
                         "voice into a temp file (no sound, nothing sent anywhere)")
    def test_real_female_on_device_voice_finishes_in_seconds(self) -> None:
        out = self.dir / "real.caf"
        env = {k: v for k, v in os.environ.items() if not k.startswith("VOICE_REPLY_")}
        env.update(TMPDIR=str(self.dir), PYTHONDONTWRITEBYTECODE="1",
                   VOICE_REPLY_ENGINES_CONFIG=str(self.dir / "no-engines.json"))
        start = time.monotonic()
        result = subprocess.run([sys.executable, str(SCRIPT), "--engine", "say", "--voice-gender", "female",
                                 "--out", str(out), "測試"], capture_output=True, text=True, timeout=120, env=env,
                                stdin=subprocess.DEVNULL)
        took = time.monotonic() - start
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("mode=macos-neural voice=Shufen", result.stdout)
        self.assertLess(took, 30, result.stderr)
        self.assertGreater(out.stat().st_size, 1000)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_TESTS_TEST_VOICE_REPLY_PY_2DC61B3BF1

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
  printf '%s\n' "voice-reply：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "voice-reply：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "voice-reply：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "voice-reply：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/voice-reply/SKILL.md" && echo "voice-reply installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
