# 草稿：voice-reply 加入 Breeze Blue 路線

狀態：草稿，尚未套用到主版本。2026-09-29 在雲端 session 撰寫；安裝器與路由的 dry-run 已在 Linux 驗證，但真實 API 呼叫、播放與 macOS 行為尚未驗證。

## 這個資料夾是什麼

- `voice-reply/`：改好的完整 skill package。以 LazyPack Item 37 目前內嵌的版本為基底，加入 Breeze Blue 路線。
- `voice-reply-breeze.patch`：和目前版本的差異，套用前先看這份。

依 `AGENTS.md`，主版本在 `{{SYNC_ROOT}}/skills/voice-reply`，LazyPack 內嵌內容由 `sync-lazypack-embeds.py` 從主版本產生，所以這份草稿**不直接改** `200_Reference/lazy-pack/37-Voice-Reply-Skill-安裝.md`。

## Breeze Blue 是什麼

- RESONIA, INC. 的雲端 TTS 平台，主力模型 Breeze TTS 2，有 `zh` 語言與 `mandarin_taiwan` 口音的聲音。
- 官方 Python SDK：PyPI `breeze-blue`，需要 Python 3.10 以上；API key 用環境變數 `BREEZE_API_KEY`（格式 `brz_...`）。
- 走免費 API 額度：到 Breeze Blue Developer Console 註冊並建立 API key。免費額度的確切數字在雲端 session 查不到（官網被網路政策擋），請在 Console 確認；額度用完時 SDK 會丟 `BillingInsufficientCreditsError`，腳本會自動改走 Edge-TTS。

## 新的路由

```text
female: ElevenLabs Anna Su
        → Breeze Blue 女聲（有 key 且有設定女聲 voice ID 才會試）
        → Edge-TTS HsiaoChen
        → macOS say
male:   skip ElevenLabs
        → Breeze Blue 男聲（有 key 且有設定男聲 voice ID 才會試）
        → Edge-TTS YunJhe
        → macOS say
```

沒有 key 或沒有設定 voice ID 時，Breeze Blue 自動跳過，行為和現在完全一樣。

**只用公開聲音庫**（2026-09-29 使用者決定）：Breeze Blue 路線只選官方公開聲音，不用 Breeze Blue 的雲端聲音克隆。克隆自己的聲音一律走本機 VoxCPM2（LazyPack Item 32），聲音樣本不上傳。

## 改了什麼

`scripts/voice_reply.py`
- 新增 `--engine breeze`（從 Breeze Blue 開始，跳過 ElevenLabs）。
- 新增 `--breeze-voice-id`、`--breeze-model`、`--breeze-language`（預設 `zh`）。
- 新增 `--list-breeze-voices`：只列公開聲音庫（`voice_type="default"`）裡 `zh` + `mandarin_taiwan` 的聲音，不含帳號下的個人／克隆聲音；可加 `--voice-gender` 篩選性別，用來挑 voice ID。
- key 讀取順序：`BREEZE_API_KEY` → `VOICE_REPLY_BREEZE_KEY_FILE` → `~/.codex/secrets/breeze_api_key`（和 ElevenLabs 同一套做法）。
- voice ID：`VOICE_REPLY_BREEZE_FEMALE_VOICE_ID`、`VOICE_REPLY_BREEZE_MALE_VOICE_ID`。
- 模型不寫死：沒設 `VOICE_REPLY_BREEZE_MODEL` 時用 API 預設模型。
- 回報的 mode 多一種：`breeze-file`。

`scripts/install_voice_reply.sh`
- `pip install --upgrade` 加上 `breeze-blue`，並印出版本。
- 確保 venv 是 Python 3.10 以上：`PYTHON_BIN` 太舊時，依序找 `uv python find '>=3.10'`、`python3.14`…`python3.10`；既有 venv 太舊時先改名備份再重建。

`SKILL.md`、`agents/openai.yaml`、`references/source-adaptation.md`
- 補上 Breeze Blue 路線、指令範例、驗證指令，隱私邊界把 Breeze Blue 列為雲端服務。
- 寫明 Breeze Blue 只用公開聲音庫；個人／克隆聲音不可傳給 voice-reply，克隆自己的聲音走本機 VoxCPM2。

## 回到本機後的套用步驟

1. 在 Breeze Blue Developer Console 建立 API key，存到 `~/.codex/secrets/breeze_api_key`（權限 600，不進 repo）。
2. 用 `codex-skill-creator` 流程，把 `voice-reply/` 的內容套到 `{{SYNC_ROOT}}/skills/voice-reply`（先 `diff -ruN` 確認主版本和草稿的基底一致；不一致就改用 `voice-reply-breeze.patch` 手動合併）。
3. 執行 `{{SYNC_ROOT}}/skills/voice-reply/scripts/install_voice_reply.sh`。
4. 挑聲音：`voice-reply --list-breeze-voices --voice-gender female`、`--voice-gender male`。
5. 把挑好的 voice ID 設成 `VOICE_REPLY_BREEZE_FEMALE_VOICE_ID`、`VOICE_REPLY_BREEZE_MALE_VOICE_ID`。放在三 Agent 共用的 env loader `~/.config/agent-tools/python-tools.env`，或寫死成 skill 預設值——這一步要決定（見下方「待決定」）。
6. 真實測試：
   ```bash
   voice-reply --engine breeze --voice-gender female "Breeze Blue 女聲測試"
   voice-reply --engine breeze --voice-gender male "Breeze Blue 男聲測試"
   voice-reply --voice-gender male --out /tmp/breeze-test.wav "轉檔測試"
   ```
7. 更新 LazyPack：
   - `python3 200_Reference/scripts/sync-lazypack-embeds.py`（重產 Item 37 內嵌區塊）。
   - 手動改 Item 37 非內嵌區：用途說明、「這份文件會安裝什麼」加 `breeze-blue`、「性別與優先順序」、變數表加 `VOICE_REPLY_BREEZE_*`、前置需求改成 Python 3.10+ 並加 Breeze key 位置、測試指令、隱私邊界。
   - `README.md` 第 187 行與第 269 行的 Voice Reply 說明加上 Breeze Blue。
   - 跑 `check-lazypack-version-pins.py`（必須 0 pin）與 `verify-lazypack-embeds.py`。
8. 同步 Obsidian：`全域 Skills 同步.md` 與懶人包鏡像，`diff -qr` 驗證。
9. 刪掉這個草稿資料夾，commit + push。

## 待決定

- Breeze Blue 在路線上的位置：目前草稿讓男聲路線**先試 Breeze Blue 再用 Edge-TTS**，女聲放在 ElevenLabs 之後。若只想在明確指定時才用，改成只有 `--engine breeze` 才會試。
- 預設 voice ID 要寫進 skill（像 Anna Su 那樣公開寫死），還是只放本機 env。前者方便，後者 LazyPack 使用者要自己挑。

## 已驗證（雲端 Linux）

- 安裝器在乾淨的 `CODEX_HOME` 跑完，裝上 `edge-tts`、`elevenlabs`、`breeze-blue`；`PYTHON_BIN=/bin/false` 時能自動找到 3.10+ 直譯器。
- `voice_reply.py` 能編譯；dry-run 路由：沒性別 exit 2；男聲沒 key → Edge；有 key 沒 voice ID → Edge；有 key+voice ID → `breeze-file`；女聲沒 ElevenLabs → `breeze-file`；`--engine breeze` 會跳過 ElevenLabs。
- 真實呼叫失敗時會正確往下備援（這個容器擋住 Breeze Blue API）。
- SDK 介面（`text_to_speech.convert`、`voices.search`、`BillingInsufficientCreditsError`、`mandarin_taiwan` accent）是對照 PyPI 上 `breeze-blue` 的實際原始碼寫的。
- `check-lazypack-version-pins.py --root` 對這個資料夾：0 pin。
