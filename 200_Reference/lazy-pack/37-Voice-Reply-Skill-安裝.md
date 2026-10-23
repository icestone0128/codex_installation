# 37-Voice-Reply-Skill-安裝

> 用途：在 macOS 建立三 Agent 共用語音回覆技能。執行前先確認女聲或男聲；女聲使用 Anna Su → HsiaoChen，男聲跳過 ElevenLabs 使用 YunJhe；雲端都失敗時改用 Mac 本機的 Apple 神經語音（男 Chenghan、女 Shufen），女聲最後再以 macOS `say` 備援。Breeze Blue 公開聲音與私人克隆聲音只在明確指定時使用，不進自動路線。
>
> 來源轉換：參考 `mathruffian-dot/agent-speak-skill` 的 Edge-TTS 概念，但不直接沿用 Windows PowerShell / WPF / WMPlayer / SAPI 實作。

## 這份文件會安裝什麼

- 全域 skill：`{{SYNC_ROOT}}/skills/voice-reply`
- 專用 runtime：`{{CODEX_HOME}}/voice-reply/.venv`
- 指令 wrapper：`{{CODEX_HOME}}/python-tools/bin/voice-reply`
- Edge-TTS wrapper：`{{CODEX_HOME}}/python-tools/bin/edge-tts`
- Breeze Blue 設定工具：`{{CODEX_HOME}}/python-tools/bin/breeze-voice`（存 key、查額度、建立克隆 profile）
- Python 套件：`elevenlabs`、`edge-tts`、`breeze-blue`
- macOS 本機聲音：Apple 神經語音（經 `osascript` 合成，腳本 `scripts/macos_voice.js`）、系統內建 `say` / `afplay`

## 性別與優先順序

```text
female: ElevenLabs Anna Su
        → Edge-TTS HsiaoChen
        → 本機 Apple 神經語音 Shufen（系統設定顯示「聲音2」）
        → macOS say（Meijia）
male:   skip ElevenLabs
        → Edge-TTS YunJhe
        → 本機 Apple 神經語音 Chenghan（系統設定顯示「聲音1」）
        → 停止並報錯（不改用 Eloquence 的 Eddy、Reed 等，也不換成女聲）

只在指定時使用（不影響上面的預設路線）：
--engine breeze          → Breeze Blue 公開聲音（女「海島晨語」、男「海島長街」）→ Edge → 本機聲音
--breeze-profile <name>  → Breeze Blue 雲端克隆 → 本機 VoxCPM2 克隆（Item 32，profile 需設 local_clone_consent）→ 停止並回報錯誤（不換成別人的聲音）
```

Breeze Blue 不放進一般男聲／女聲的自動路線：Free 方案註冊時送一次性額度，之後的每日額度要本人登入網站手動領取（不領就沒有），無法支撐無人值守的備援。克隆聲音則相反：要用本人同意的克隆聲音時，Breeze 雲端克隆是主力，本機 VoxCPM2 只當備援。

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
| `{{VOICE_REPLY_PROFILES_DIR}}` | 私人聲音 profile 資料夾；每個 `<name>/breeze_voice.json` 記 `voice_id`、`gender` 與 `local_clone_consent` | `{{CODEX_HOME}}/voxcpm2-voice-cloner/voices` |

## 前置需求

- macOS
- Python 3.10 以上（`breeze-blue` 的需求；安裝器會自動尋找）
- `ffplay` 或 `mpv`，用於 Edge-TTS 串流播放；若沒有，仍可用整檔模式或本機聲音。
- 本機神經語音：中文（台灣）的「聲音1」（男，Chenghan）與「聲音2」（女，Shufen），在系統設定的輔助使用語音裡下載。沒裝「聲音1」時，男聲路線在雲端失敗後會停下來報錯。`say` 叫不到這兩個聲音（會默默改用預設聲音），所以 voice-reply 用 `osascript` 合成；實測合成時語音與 Siri 相關程序沒有任何網路連線。
- 網路連線；ElevenLabs、Breeze Blue 與 Edge-TTS 都是雲端服務。
- ElevenLabs key 存在 `{{CODEX_HOME}}/secrets/elevenlabs_api_key`；敏感內容請改用 `--engine say`（只用本機聲音，不上傳）。
- 選用：Breeze Blue key（https://breezeblue.ai/app/developer/api-keys 建立）存在 `{{CODEX_HOME}}/secrets/breeze_api_key`，權限 600。沒有 key 時 Breeze 路線自動改走 Edge-TTS。
- 私人克隆聲音需要本人明確同意；voice ID 只放在本機 profile 檔，不寫進 skill、repo 或 LazyPack。

## 安裝

把下方「內建 Skill 完整安裝內容」整段存成 shell script 執行，或交給 Codex 在本機執行。若直接在 shell 執行，請先依 README 設定 `CODEX_HOME`。

安裝完成後測試：

```bash
{{CODEX_HOME}}/python-tools/bin/voice-reply --dry-run "缺少性別測試"  # 預期 exit 2
{{CODEX_HOME}}/python-tools/bin/voice-reply --voice-gender female --dry-run "女聲路由測試"
{{CODEX_HOME}}/python-tools/bin/voice-reply --voice-gender male --dry-run "男聲路由測試"
VOICE_REPLY_ELEVENLABS_KEY_FILE=/tmp/missing-elevenlabs-key \
  {{CODEX_HOME}}/python-tools/bin/voice-reply --voice-gender female --dry-run --out /tmp/edge-fallback.mp3 "女聲 Edge 備援測試"
{{CODEX_HOME}}/python-tools/bin/voice-reply --engine edge --voice-gender female --dry-run "HsiaoChen 女聲測試"
{{CODEX_HOME}}/python-tools/bin/voice-reply --engine edge --voice-gender male --dry-run "YunJhe 男聲測試"
{{CODEX_HOME}}/python-tools/bin/edge-tts --list-voices
{{CODEX_HOME}}/python-tools/bin/voice-reply --list-macos-voices
{{CODEX_HOME}}/python-tools/bin/voice-reply --engine say --voice-gender male --dry-run "男聲本機測試"    # 預期 mode=macos-neural voice=Chenghan
{{CODEX_HOME}}/python-tools/bin/voice-reply --engine say --voice-gender female --dry-run "女聲本機測試"  # 預期 mode=macos-neural voice=Shufen
{{CODEX_HOME}}/python-tools/bin/voice-reply --engine breeze --voice-gender female --dry-run "Breeze 公開女聲測試"
{{CODEX_HOME}}/python-tools/bin/voice-reply --list-breeze-voices --voice-gender male  # 需要 Breeze key
```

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

## 隱私邊界

- ElevenLabs、Breeze Blue 與 Edge-TTS 都會把文字送到雲端；一般非敏感文字依使用者選定的女聲或男聲 route 執行。
- Breeze Blue 私人克隆聲音是真人的聲音：只唸本人會說的內容，不用於冒充或對外誤導。
- macOS `say` 是離線備援，不上傳文字，但自然度較低。
- 不要用本技能唸出 API key、token、密碼、個資或敏感私密內容；敏感文字如需語音，請明確指定 `--engine say`。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`voice-reply`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- voice-reply ----
mkdir -p "{{SYNC_ROOT}}/skills/voice-reply"
# voice-reply/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-reply/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/voice-reply/SKILL.md" <<'AGENT_LAZYPACK_VOICE_REPLY_SKILL_MD_0E95F5A366'
---
name: voice-reply
description: "觸發：用語音回覆、念出來、朗讀、語音摘要、TTS 旁白。先確認男聲或女聲再合成，不預設性別。"
metadata:
  short-description: Ask female or male, then use the matching TTS route
  version: "0.2.0"
  last-updated: "2026-10-19"
---

# Voice Reply

Use this skill when the user wants a short answer, conclusion, summary, or script read aloud on macOS.

This is the shared TTS entrypoint for Codex, Claude, and AntiGravity. Before
running TTS, ask whether the user wants a female or male voice unless the
request already states the gender. Do not synthesize with an unspecified
gender.

Supported routes:

- Female: ElevenLabs Anna Su, then Edge-TTS HsiaoChen, then the on-device
  Apple neural voice Shufen, then macOS `say` (Meijia).
- Male: skip ElevenLabs, use Edge-TTS YunJhe, then the on-device Apple neural
  voice Chenghan. Without Chenghan it stops with an error: the only male `say`
  voices are Eloquence ones, which are not used.
- Breeze Blue public voice (opt-in only): `--engine breeze` starts at Breeze
  Blue, then falls back to the matching Edge-TTS voice and the on-device voice.
- Cloned voice (opt-in only): `--breeze-profile <name>` tries the Breeze Blue
  cloud clone, then the local VoxCPM2 clone of the same profile, then stops
  with an error. It never falls back to a different person's voice.
- Fish Audio Drama 3 (opt-in only): `--engine drama3` speaks with the female or
  male voice the user picked, then falls back to the matching Edge-TTS voice
  and the on-device voice. Before the fallback it strips Drama 3 markup
  (`[directions]`, `<whisper>` style tags) so Edge does not read it aloud.
  Use it only when the user names Drama 3 or Fish Audio.

Breeze Blue is the primary engine for cloned voices: whenever the user asks
for a consented profile's voice (for example "用我的聲音"), use
`--breeze-profile`; VoxCPM2 is only its local fallback. For the ordinary
female/male voices Breeze Blue is never part of the automatic route: its free
plan grants credits only when the user claims them by hand each day, so it
cannot back unattended fallback, and its public voices run only with
`--engine breeze`. Do not automate the daily claim.

Breeze Blue voices come from two places:

- Public catalog (`voice-reply --list-breeze-voices`): built-in defaults below.
- Private profile (`--breeze-profile <name>`): a cloned voice the speaker has
  consented to, stored outside the skill in
  `<profiles dir>/<name>/breeze_voice.json` (`voice_id`, `gender`). Profiles
  dir is `VOICE_REPLY_PROFILES_DIR`, else `~/.codex/voxcpm2-voice-cloner/voices`.
  The local VoxCPM2 fallback runs only when the profile file also sets
  `"local_clone_consent": true` and the `voxcpm2-voice-cloner` runtime exists;
  it is far slower than the cloud (about 18 minutes for one short sentence on
  a MacBook Air CPU, most of it model loading). Defaults: `--device cpu`
  (`VOICE_REPLY_VOXCPM2_DEVICE`; MPS ran out of memory) and `--steps 4`
  (`VOICE_REPLY_VOXCPM2_STEPS`, the skill's quality floor). Tell the user
  before waiting on it.
  Never write a private voice ID into the skill, a repo, or LazyPack. Use a
  profile only when the user asks for that person's voice by name.

Default voice priority:

- ElevenLabs voice: `Anna Su - Casual, Friendly and Bright`
- ElevenLabs voice ID: `9lHjugDhwqoxA5MhX0az`
- ElevenLabs model: `eleven_multilingual_v2`
- Breeze Blue public voices: female `voc_m9kcqkupqpfr` (海島晨語), male `voc_eanawfjdngmt` (海島長街); override with `VOICE_REPLY_BREEZE_FEMALE_VOICE_ID` / `VOICE_REPLY_BREEZE_MALE_VOICE_ID`
- Breeze Blue model: API default unless `VOICE_REPLY_BREEZE_MODEL` is set
- Fish Audio Drama 3 voices: no built-in default. `fish-voice pick` saves the
  female and male voices the user chose by listening to a private config,
  `VOICE_REPLY_DRAMA3_CONFIG`, else `~/.codex/voice-reply/drama3_voices.json`;
  `VOICE_REPLY_DRAMA3_FEMALE_VOICE_ID` / `VOICE_REPLY_DRAMA3_MALE_VOICE_ID` or
  `--drama3-voice-id` override it. Never write these IDs into the skill, a
  repo, or LazyPack. Model header `drama-3` (`VOICE_REPLY_DRAMA3_MODEL`);
  `VOICE_REPLY_DRAMA3_LANGUAGE` (default `zh-TW`, empty to auto-detect) only
  changes how numbers and dates are spelled out.
- Edge-TTS female profile: `zh-TW-HsiaoChenNeural`
- Edge-TTS male profile: `zh-TW-YunJheNeural`
- On-device voices (picked by listening; Eloquence voices such as Eddy were
  rejected): male `com.apple.ttsbundle.gryphon-neural_Chenghan_zh-TW_premium`,
  female `com.apple.ttsbundle.gryphon-neural_Shufen_zh-TW_premium` (System
  Settings lists them as Chinese (Taiwan) 聲音1 and 聲音2). Override with
  `VOICE_REPLY_MACOS_MALE_VOICE` / `VOICE_REPLY_MACOS_FEMALE_VOICE`. `say`
  cannot reach these voices (it silently uses the default voice), so
  `scripts/macos_voice.js` speaks them through `osascript`.
- macOS `say` voice: `Meijia`, used when the female neural voice is missing,
  when no gender is given with `--engine say`, or for an explicit `--say-voice`.
- Agent sandboxes: the neural route runs `osascript`, which reaches the macOS
  speech service. Claude and AntiGravity run it directly. If Codex's sandbox
  blocks it, the result is `macos-neural-failed` (female then uses `say`, male
  stops); rerun that command with escalated permissions instead of switching
  voices.

## When To Use

Use this skill for phrases such as:

- "用語音回答"
- "唸出來"
- "唸給我聽"
- "語音摘要"
- "講結論給我聽"
- "read this aloud"
- "speak the answer"

Speaking with a consented cloned voice uses `--breeze-profile` (Breeze Blue first, VoxCPM2 fallback). Creating one uses `breeze-voice clone` (see Breeze Blue Setup) and only for the user's own voice or a voice they are authorized to clone. Offline-only or confidential cloning and voice design belong to `voxcpm2-voice-cloner`.

## Operating Steps

1. Resolve the voice-gender gate:
   - if the user already requested a female or male voice, do not ask again;
   - otherwise ask one concise question: "這次要使用女聲還是男聲？";
   - do not run TTS until the answer is known;
   - female uses `--voice-gender female`; male uses `--voice-gender male`.
2. Write a spoken script:
   - Keep it concise, usually 50-250 Chinese characters for interactive reply.
   - Use natural Traditional Chinese.
   - Speak conclusions and next steps; leave long detail in text.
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

5. To keep an audio file (`--out` only saves it, on every route; nothing plays):

```bash
voice-reply --voice-gender male --out narration.mp3 --file script.txt
```

6. Report briefly:
   - mode used: `elevenlabs-file`, `breeze-file`, `drama3-file`, `voxcpm2-local-clone`, `edge-stream`, `edge-file`, `macos-neural`, or `say`
   - output file path if `--out` was requested
   - any fallback that occurred; an Edge failure reason carries `edge-tts=<version>`,
     and a 403 adds an upgrade hint, because Microsoft rejects outdated edge-tts
     clients. Rerun the installer, then retry.

## Command Reference

The portable installer creates:

```bash
{{CODEX_HOME}}/python-tools/bin/voice-reply
```

Common options:

```bash
voice-reply --voice-gender female "女聲文字"
voice-reply --voice-gender male --file script.txt
voice-reply --engine elevenlabs --voice-gender female "Anna Su 女聲測試"
voice-reply --voice-gender female --eleven-voice-id 9lHjugDhwqoxA5MhX0az "指定 Anna Su 聲音"
voice-reply --engine breeze --voice-gender male "Breeze Blue 男聲測試"
voice-reply --engine breeze --voice-gender female --breeze-voice-id voc_... "指定 Breeze Blue 公開聲音"
voice-reply --list-breeze-voices --voice-gender female
voice-reply --breeze-profile <name> "用已同意的私人克隆聲音朗讀"
voice-reply --engine drama3 --voice-gender female "[語氣溫柔，帶點笑意] Drama 3 女聲測試"
voice-reply --engine drama3 --voice-gender male --out line.mp3 --file script.txt
voice-reply --engine edge --voice-gender female "HsiaoChen 女聲測試"
voice-reply --engine edge --voice-gender male "YunJhe 男聲測試"
voice-reply --voice-gender female --voice zh-TW-HsiaoYuNeural "明確覆寫 Edge 聲音"
voice-reply --engine say --voice-gender male "本機男聲測試"
voice-reply --engine say --say-voice Meijia "macOS say 測試"
voice-reply --voice-gender female --out narration.mp3 --file script.txt
voice-reply --list-edge-voices
voice-reply --list-macos-voices
```

## Privacy Boundary

ElevenLabs, Breeze Blue, Fish Audio, and Edge-TTS send text to cloud services.
Fish Audio's terms let it use submitted content to train its models, so
`--engine drama3` takes only text the user would publish anyway. A Breeze
Blue private profile speaks in a real person's voice: never use it for text
that person would not say. The user's standing
preference authorizes the matching female or male route for ordinary,
non-sensitive TTS, but do not send secrets, private identifiers, confidential
work content, or other sensitive text to any of these services without
content-specific approval.

Use `voice-reply --engine say --voice-gender female|male ...` when the content
must stay offline. It uses only on-device voices (the neural voice, or `say`);
no text is uploaded. A 43-second synthesis showed no network connection from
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
5. Test: `voice-reply --breeze-profile <name> "測試我的聲音"`.

## Fish Audio Drama 3 Setup (optional)

Drama 3 is optional; without a key or a picked voice, `--engine drama3` falls
back to Edge-TTS. The helper `fish-voice` is installed next to `voice-reply`;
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
5. Test: `voice-reply --engine drama3 --voice-gender female "測試 Drama 3"`.

Directing a line: put plain-language direction in square brackets before the
words, in Chinese or English (`[壓低聲音，很緊張] 他來了。`); add sounds or
pauses the same way (`[輕笑]`); wrap words in `<whisper>`, `<emphasis>`,
`<soft>`, `<fast>`, `<slow>`, `<stress>`, or `<forceful>` to change only them.
Pin a Chinese reading with tone-number pinyin between `<|phoneme_start|>` and
`<|phoneme_end|>`. Takes vary: render a few and keep the best. Fish Audio warns
that a missing or misspelled model header is silently served by `s2.1-pro`.

Agent sandboxes: Drama 3 needs network access to `api.fish.audio`. If Codex's
sandbox blocks it (the reason shows `drama3-failed:URLError`), rerun that
command with escalated permissions instead of accepting the Edge fallback.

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
BREEZE_API_KEY=brz_dry VOICE_REPLY_BREEZE_MALE_VOICE_ID=voc_dry \
  voice-reply --engine breeze --voice-gender male --dry-run "Breeze Blue 路由測試"
FISH_API_KEY=fish_dry_key_for_routing VOICE_REPLY_DRAMA3_FEMALE_VOICE_ID=dry \
  voice-reply --engine drama3 --voice-gender female --dry-run "[開心] Drama 3 路由測試"
voice-reply --engine edge --voice-gender female --dry-run "HsiaoChen 女聲設定測試"
voice-reply --engine edge --voice-gender male --dry-run "YunJhe 男聲設定測試"
voice-reply --engine say --dry-run "離線備援測試"  # 沒有性別時用 say Meijia
voice-reply --engine say --voice-gender male --dry-run "男聲本機測試"    # 預期 mode=macos-neural voice=Chenghan
voice-reply --engine say --voice-gender female --dry-run "女聲本機測試"  # 預期 mode=macos-neural voice=Shufen
voice-reply --list-macos-voices
```

For a real playback smoke test:

```bash
voice-reply --voice-gender female "女聲語音回覆已安裝完成。"
voice-reply --voice-gender male "男聲語音回覆已安裝完成。"
```

## References

- `references/source-adaptation.md` explains what was changed from the Windows-first source design.
AGENT_LAZYPACK_VOICE_REPLY_SKILL_MD_0E95F5A366

# voice-reply/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-reply/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/voice-reply/agents/openai.yaml" <<'AGENT_LAZYPACK_VOICE_REPLY_AGENTS_OPENAI_YAML_DEB9755D27'
name: "voice-reply"
description: "Ask for female or male, then speak with the matching Anna Su or Edge-TTS route; cloned voices go Breeze Blue first, VoxCPM2 fallback."
default_prompt: "Use $voice-reply when the user asks to speak, read aloud, or provide a voice summary. If gender is not already specified, ask female or male before running TTS; then use the matching voice-reply route."
AGENT_LAZYPACK_VOICE_REPLY_AGENTS_OPENAI_YAML_DEB9755D27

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
- Keep a privacy boundary: ElevenLabs, Breeze Blue, Fish Audio, and Edge-TTS send text to cloud services; the on-device macOS voices do not.

Ask for female or male before TTS unless the request already specifies it.
Runtime priority:

```text
female: ElevenLabs Anna Su
        → Edge-TTS HsiaoChen streaming / whole-file
        → on-device Apple neural Shufen → macOS say Meijia
male:   skip ElevenLabs
        → Edge-TTS YunJhe streaming / whole-file
        → on-device Apple neural Chenghan → stop (error)
opt-in: --engine breeze
        → Breeze Blue public voice → matching Edge-TTS voice → on-device voice
clone:  --breeze-profile <name>
        → Breeze Blue cloud clone → local VoxCPM2 clone → stop (error)
opt-in: --engine drama3
        → Fish Audio Drama 3 picked voice → markup stripped → matching Edge-TTS voice → on-device voice
```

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
    print(f"saved private voice {voice['voice_id']} -> {target}")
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

# voice-reply/scripts/fish_voice.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-reply/scripts/fish_voice.py")"
cat > "{{SYNC_ROOT}}/skills/voice-reply/scripts/fish_voice.py" <<'AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_FISH_VOICE_PY_72FFBA1EC1'
#!/usr/bin/env python3
"""Fish Audio Drama 3 setup helper for voice-reply.

Subcommands:
  save-key   Store the Fish Audio API key without echoing it.
  balance    Show the API credit (free call, nothing spent).
  voices     List Fish Audio's own Chinese voices; --samples DIR downloads
             their free preview clips for listening.
  pick       Save the picked female or male voice to the private config
             that `voice-reply --engine drama3` reads.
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

    pick = sub.add_parser("pick", help="save the voice voice-reply --engine drama3 uses for a gender")
    pick.add_argument("--gender", required=True, choices=["female", "male"])
    which = pick.add_mutually_exclusive_group(required=True)
    which.add_argument("--name", help="part of a Fish Official voice title, e.g. Shihan")
    which.add_argument("--voice-id", help="any voice ID you are allowed to use")
    pick.add_argument("--label", help="name to print for a --voice-id voice")
    pick.set_defaults(func=cmd_pick)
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
AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_INSTALL_VOICE_REPLY_SH_81825105CB
chmod +x "{{SYNC_ROOT}}/skills/voice-reply/scripts/install_voice_reply.sh"

# voice-reply/scripts/macos_voice.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-reply/scripts/macos_voice.js")"
cat > "{{SYNC_ROOT}}/skills/voice-reply/scripts/macos_voice.js" <<'AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_MACOS_VOICE_JS_3829388D61'
// Speak text with an Apple system voice into a .caf file, for voice-reply's macOS route.
//
//   osascript -l JavaScript macos_voice.js check <voice-identifier>
//   osascript -l JavaScript macos_voice.js speak <voice-identifier> <utf8-text-file> <out.caf>
//
// The Apple neural voices (identifiers like com.apple.ttsbundle.gryphon-neural_...) cannot be
// reached with `say`, which silently uses the default voice instead, and processes without
// Apple's signature do not see them at all. osascript can, through AVSpeechSynthesizer.
// Synthesis runs on this Mac; no text is sent anywhere.
ObjC.import("AVFoundation");

function findVoice(identifier) {
  const voices = $.AVSpeechSynthesisVoice.speechVoices;
  for (let i = 0; i < voices.count; i++) {
    const voice = voices.objectAtIndex(i);
    if (voice.identifier.js === identifier) return voice;
  }
  throw new Error(`voice-not-installed:${identifier}`);
}

function speak(voice, textPath, outPath) {
  const text = $.NSString.stringWithContentsOfFileEncodingError(textPath, $.NSUTF8StringEncoding, null);
  if (!text || text.isNil()) throw new Error(`text-unreadable:${textPath}`);
  const utterance = $.AVSpeechUtterance.speechUtteranceWithString(text);
  utterance.voice = voice;
  const synth = $.AVSpeechSynthesizer.alloc.init;
  let file = null;
  let frames = 0;
  let done = false;
  let failure = "";
  synth.writeUtteranceToBufferCallback(utterance, function (buffer) {
    try {
      if (buffer.frameLength === 0) { done = true; return; }
      if (!file) {
        const format = buffer.format;
        file = $.AVAudioFile.alloc.initForWritingSettingsCommonFormatInterleavedError(
          $.NSURL.fileURLWithPath(outPath), format.settings, format.commonFormat, format.isInterleaved, null);
      }
      file.writeFromBufferError(buffer, null);
      frames += buffer.frameLength;
    } catch (error) {
      failure = String(error);
      done = true;
    }
  });
  // About 10 minutes covers long scripts; one short sentence takes a second or two.
  const deadline = $.NSDate.dateWithTimeIntervalSinceNow(600);
  while (!done && $.NSDate.date.compare(deadline) < 0) {
    $.NSRunLoop.currentRunLoop.runUntilDate($.NSDate.dateWithTimeIntervalSinceNow(0.1));
  }
  if (failure) throw new Error(`write-failed:${failure}`);
  if (!done) throw new Error("timeout");
  if (frames === 0) throw new Error("no-audio");
  return `frames=${frames}`;
}

function run(argv) {
  const [action, identifier, textPath, outPath] = argv;
  if (action === "check" && identifier) return `ok ${findVoice(identifier).name.js}`;
  if (action === "speak" && outPath) return speak(findVoice(identifier), textPath, outPath);
  throw new Error("usage: check <voice-id> | speak <voice-id> <text-file> <out.caf>");
}
AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_MACOS_VOICE_JS_3829388D61

# voice-reply/scripts/voice_reply.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/voice-reply/scripts/voice_reply.py")"
cat > "{{SYNC_ROOT}}/skills/voice-reply/scripts/voice_reply.py" <<'AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_VOICE_REPLY_PY_AC7A3C8A16'
#!/usr/bin/env python3
"""Cross-agent macOS voice reply helper.

Priority:
1. ElevenLabs multilingual cloud TTS (female route only).
2. Opt-in only: Breeze Blue (--engine breeze, --breeze-profile) or Fish Audio
   Drama 3 (--engine drama3); skipped when no key or voice ID.
3. Edge-TTS streaming or whole-file generation.
4. macOS on-device voice: Apple neural Chenghan (male) or Shufen (female) through
   osascript; if that voice is missing, the female route uses say (Meijia) and the
   male route stops with an error instead of changing voice.

With --out every route only saves the file; without it, the audio plays.
"""

from __future__ import annotations

import argparse
import asyncio
import importlib.metadata
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path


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
# No built-in Drama 3 voice: the user picks one per gender by listening, and
# `fish-voice pick` writes it to a private config outside the skill.
DRAMA3_VOICE_ENV_BY_GENDER = {
    "female": "VOICE_REPLY_DRAMA3_FEMALE_VOICE_ID",
    "male": "VOICE_REPLY_DRAMA3_MALE_VOICE_ID",
}
# Drama 3 direction markup: [directions], paired tags such as <whisper>...</whisper>,
# and <|speaker:N|> / <|phoneme_start|> tokens. Other engines would read it aloud.
DRAMA3_MARKUP = re.compile(r"\[[^\]\n]*\]|<\|[^|>]*\|>|</?[A-Za-z][A-Za-z-]*>")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Speak text through a required female/male route, "
            "with macOS say as the final fallback."
        )
    )
    parser.add_argument("text", nargs="?", help="Text to speak.")
    parser.add_argument("--file", "-f", help="Read text from UTF-8 file.")
    parser.add_argument(
        "--out",
        "-o",
        help="Save the audio to this file without playing it. Implies whole-file mode.",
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
            "Required TTS route: female tries Anna Su, then HsiaoChen; male "
            "skips ElevenLabs and uses YunJhe. --engine breeze starts at Breeze Blue."
        ),
    )
    parser.add_argument(
        "--say-voice",
        default=os.environ.get("VOICE_REPLY_SAY_VOICE") or None,
        help=(
            "Use macOS say with this voice instead of the neural voice of the "
            "--voice-gender route. Without a gender, say uses Meijia."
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
            "<profiles dir>/<name>/breeze_voice.json and implies --engine breeze. "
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
        "--engine",
        choices=["auto", "elevenlabs", "breeze", "drama3", "edge", "say"],
        default=os.environ.get("VOICE_REPLY_ENGINE", "auto"),
        help=(
            "Start the fallback route at this engine. 'say' is the on-device macOS "
            "route (neural voice, then say), for text that must not leave the Mac. "
            "'breeze' and 'drama3' (Fish Audio) are opt-in cloud engines."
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
        "--drama3-model",
        default=os.environ.get("VOICE_REPLY_DRAMA3_MODEL", DEFAULT_DRAMA3_MODEL),
        help="Fish Audio model header. A misspelled one is silently served by s2.1-pro.",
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
        return f"breeze-profile-unavailable:{path}:{type(exc).__name__}"
    voice_id = str(data.get("voice_id", "")).strip()
    if not voice_id:
        return f"breeze-profile-missing-voice-id:{path}"
    args.breeze_voice_id = args.breeze_voice_id or voice_id
    args.voice_gender = args.voice_gender or data.get("gender")
    args.engine = "breeze"
    args.profile_dir = path.parent
    args.local_clone_consent = data.get("local_clone_consent") is True
    return None


def voxcpm2_clone_file(text: str, args: argparse.Namespace) -> tuple[bool, str]:
    """Local fallback for --breeze-profile: VoxCPM2 clone of the same profile."""
    if not getattr(args, "local_clone_consent", False):
        return False, "voxcpm2-skipped:profile-lacks-local_clone_consent"
    home = Path(os.environ.get("VOXCPM2_HOME", "") or Path.home() / ".codex/voxcpm2-voice-cloner").expanduser()
    python = home / ".venv/bin/python"
    tool = Path(__file__).resolve().parents[2] / "voxcpm2-voice-cloner/scripts/voice_cloner.py"
    if not python.exists() or not tool.exists():
        return False, f"voxcpm2-unavailable:{'runtime' if not python.exists() else 'skill'}"
    command = [
        str(python), str(tool), "clone",
        "--voice", args.breeze_profile, "--text", text, "--consent",
        # MPS ran out of memory on an 8 GB MacBook Air; CPU works (slowly).
        "--device", os.environ.get("VOICE_REPLY_VOXCPM2_DEVICE", "cpu"),
        "--steps", os.environ.get("VOICE_REPLY_VOXCPM2_STEPS", "4"),
    ]
    if args.dry_run:
        return True, f"dry-run mode=voxcpm2-local-clone voice={args.breeze_profile}"
    keep_file = bool(args.out)
    if keep_file:
        target = Path(args.out).expanduser()
    else:
        fd, name = tempfile.mkstemp(prefix=".voice-reply-voxcpm2-", suffix=".wav")
        os.close(fd)
        target = Path(name)
    try:
        subprocess.run(command + ["--output", str(target)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        if not keep_file:
            play_file(target)
        return True, f"mode=voxcpm2-local-clone voice={args.breeze_profile} output={target if keep_file else '<temp>'}"
    except subprocess.CalledProcessError as exc:
        tail = " ".join((exc.stderr or "").split())[-200:]
        return False, f"voxcpm2-failed:{tail}"
    finally:
        if not keep_file:
            target.unlink(missing_ok=True)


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
        return value or None
    return None


def drama3_config_path() -> Path:
    configured = os.environ.get("VOICE_REPLY_DRAMA3_CONFIG", "").strip()
    if configured:
        return Path(configured).expanduser()
    home = os.environ.get("VOICE_REPLY_HOME", "").strip()
    return (Path(home).expanduser() if home else Path.home() / ".codex/voice-reply") / "drama3_voices.json"


def resolve_drama3_voice(args: argparse.Namespace) -> tuple[str, str] | None:
    """(voice_id, label); the label goes to stdout so the voice ID stays out of logs."""
    if args.drama3_voice_id:
        return args.drama3_voice_id.strip(), "custom"
    value = os.environ.get(DRAMA3_VOICE_ENV_BY_GENDER[args.voice_gender], "").strip()
    if value:
        return value, f"env-{args.voice_gender}"
    try:
        entry = json.loads(drama3_config_path().read_text(encoding="utf-8")).get(args.voice_gender) or {}
    except (OSError, ValueError, AttributeError):
        return None
    voice_id = str(entry.get("voice_id", "")).strip()
    return (voice_id, str(entry.get("name") or args.voice_gender)) if voice_id else None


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


def edge_error(prefix: str, exc: Exception) -> str:
    """Edge failure reason plus the edge-tts version; Microsoft answers old clients with 403."""
    try:
        version = importlib.metadata.version("edge-tts")
    except importlib.metadata.PackageNotFoundError:
        version = "unknown"
    message = f"{concise_error(prefix, exc)} edge-tts={version}"
    if "403" in str(exc):
        installer = Path(__file__).resolve().with_name("install_voice_reply.sh")
        message += f" hint=edge-tts-may-be-outdated;upgrade-with:bash '{installer}'"
    return message


def macos_voice_label(voice_id: str) -> str:
    """Chenghan from com.apple.ttsbundle.gryphon-neural_Chenghan_zh-TW_premium, etc."""
    if "gryphon-neural_" in voice_id:
        return voice_id.split("gryphon-neural_", 1)[1].split("_", 1)[0]
    return voice_id.rsplit(".", 1)[-1]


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
        detail = " ".join((result.stderr or result.stdout or "").split())
        if "voice-not-installed" in detail:
            return (
                f"macos-neural-voice-missing:{label} hint=install the Chinese (Taiwan) "
                f"{'聲音1' if args.voice_gender == 'male' else '聲音2'} voice in System Settings "
                f"> Accessibility > Spoken Content, or set {env_name}"
            )
        return f"macos-neural-failed:{detail[-200:] or 'unknown-error'}"

    if args.dry_run:
        check = subprocess.run(
            [osascript, "-l", "JavaScript", str(script), "check", voice_id],
            capture_output=True, text=True, check=False,
        )
        if check.returncode:
            return False, failure(check)
        return True, f"dry-run mode=macos-neural voice={label}"

    with tempfile.TemporaryDirectory(prefix="voice-reply-macos-") as tmp:
        text_path = Path(tmp) / "text.txt"
        text_path.write_text(text, encoding="utf-8")
        caf = Path(tmp) / "speech.caf"
        try:
            result = subprocess.run(
                [osascript, "-l", "JavaScript", str(script), "speak", voice_id, str(text_path), str(caf)],
                capture_output=True, text=True, check=False, timeout=660,
            )
        except subprocess.TimeoutExpired:
            return False, "macos-neural-failed:timeout"
        if result.returncode or not caf.is_file():
            return False, failure(result)
        if not args.out:
            play_file(caf)
            return True, f"mode=macos-neural voice={label}"

        target = Path(args.out).expanduser()
        target.parent.mkdir(parents=True, exist_ok=True)
        ffmpeg = shutil.which("ffmpeg")
        if target.suffix.lower() == ".caf" or not ffmpeg:
            target = target.with_suffix(".caf")
            shutil.move(str(caf), target)
        else:
            fd, converted_name = tempfile.mkstemp(
                prefix=".voice-reply-macos-", suffix=target.suffix, dir=target.parent
            )
            os.close(fd)
            converted = Path(converted_name)
            try:
                subprocess.run(
                    [ffmpeg, "-y", "-i", str(caf), str(converted)],
                    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                )
                converted.replace(target)
            except subprocess.CalledProcessError:
                return False, "macos-neural-conversion-failed"
            finally:
                converted.unlink(missing_ok=True)
        return True, f"mode=macos-neural voice={label} output={target}"


def macos_local(text: str, args: argparse.Namespace) -> tuple[bool, str]:
    """The on-device route: the neural voice of the gender, else say; never another gender."""
    if args.say_voice or not args.voice_gender:
        return say_fallback(text, args)
    ok, msg = macos_neural_file(text, args)
    if ok:
        return ok, msg
    if args.voice_gender == "male":
        # The only installed male say voices are Eloquence ones, which are not used.
        return False, f"{msg} stop=no-male-on-device-voice (pass --say-voice to force a say voice)"
    print(f"fallback=say reason={msg}", file=sys.stderr)
    return say_fallback(text, args)


def read_text(args: argparse.Namespace) -> str:
    if args.file:
        return Path(args.file).read_text(encoding="utf-8").strip()
    if args.text:
        return args.text.strip()
    if not sys.stdin.isatty():
        return sys.stdin.read().strip()
    return ""


def find_stream_player() -> list[str] | None:
    mpv = shutil.which("mpv")
    if mpv:
        return [mpv, "--no-video", "--really-quiet", "--keep-open=no", "-"]
    ffplay = shutil.which("ffplay")
    if ffplay:
        return [ffplay, "-nodisp", "-autoexit", "-loglevel", "quiet", "-i", "pipe:0"]
    return None


def find_file_player() -> str | None:
    for name in ("afplay", "ffplay", "mpv"):
        path = shutil.which(name)
        if path:
            return path
    return None


def play_file(path: Path) -> None:
    player = find_file_player()
    if not player:
        return
    if Path(player).name == "ffplay":
        subprocess.run(
            [player, "-nodisp", "-autoexit", "-loglevel", "quiet", str(path)],
            check=False,
        )
    elif Path(player).name == "mpv":
        subprocess.run(
            [player, "--no-video", "--really-quiet", str(path)],
            check=False,
        )
    else:
        subprocess.run([player, str(path)], check=False)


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

    work_dir = target_path.parent if target_path else None
    fd, raw_name = tempfile.mkstemp(
        prefix=".voice-reply-elevenlabs-",
        suffix=".mp3",
        dir=work_dir,
    )
    os.close(fd)
    raw_path = Path(raw_name)
    final_path = raw_path

    try:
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

        if target_path:
            if target_path.suffix.lower() == ".mp3":
                raw_path.replace(target_path)
            else:
                ffmpeg = shutil.which("ffmpeg")
                if not ffmpeg:
                    return False, "elevenlabs-conversion-needs-ffmpeg"
                fd, converted_name = tempfile.mkstemp(
                    prefix=".voice-reply-converted-",
                    suffix=target_path.suffix or ".wav",
                    dir=target_path.parent,
                )
                os.close(fd)
                converted_path = Path(converted_name)
                try:
                    subprocess.run(
                        [ffmpeg, "-y", "-i", str(raw_path), str(converted_path)],
                        check=True,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                    converted_path.replace(target_path)
                finally:
                    converted_path.unlink(missing_ok=True)
            final_path = target_path
        else:
            play_file(raw_path)
        return (
            True,
            "mode=elevenlabs-file "
            f"voice_id={args.eleven_voice_id} model={args.eleven_model} "
            f"output={final_path if keep_file else '<temp>'}",
        )
    except Exception as exc:
        return False, concise_error("elevenlabs-failed", exc, api_key)
    finally:
        raw_path.unlink(missing_ok=True)


def breeze_file(text: str, args: argparse.Namespace) -> tuple[bool, str]:
    api_key = load_breeze_api_key()
    if not api_key:
        return False, "breeze-key-missing"
    voice_id = resolve_breeze_voice_id(args)
    if not voice_id:
        return False, f"breeze-voice-id-missing:{args.voice_gender or 'unknown'}"

    model = args.breeze_model or "<api-default>"
    if args.dry_run:
        return (
            True,
            "dry-run mode=breeze-file "
            f"voice_id={voice_id} model={model} language={args.breeze_language} "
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

    work_dir = target_path.parent if target_path else None
    fd, raw_name = tempfile.mkstemp(
        prefix=".voice-reply-breeze-",
        suffix=".mp3",
        dir=work_dir,
    )
    os.close(fd)
    raw_path = Path(raw_name)
    final_path = raw_path

    try:
        client = BreezeBlue(api_key=api_key)
        audio = client.text_to_speech.convert(
            voice_id,
            text=text,
            output_format=DEFAULT_BREEZE_OUTPUT_FORMAT,
            model_id=args.breeze_model,
            language_code=args.breeze_language or None,
        )
        raw_path.write_bytes(audio.content)

        if target_path:
            if target_path.suffix.lower() == ".mp3":
                raw_path.replace(target_path)
            else:
                ffmpeg = shutil.which("ffmpeg")
                if not ffmpeg:
                    return False, "breeze-conversion-needs-ffmpeg"
                fd, converted_name = tempfile.mkstemp(
                    prefix=".voice-reply-converted-",
                    suffix=target_path.suffix or ".wav",
                    dir=target_path.parent,
                )
                os.close(fd)
                converted_path = Path(converted_name)
                try:
                    subprocess.run(
                        [ffmpeg, "-y", "-i", str(raw_path), str(converted_path)],
                        check=True,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                    converted_path.replace(target_path)
                finally:
                    converted_path.unlink(missing_ok=True)
            final_path = target_path
        else:
            play_file(raw_path)
        return (
            True,
            "mode=breeze-file "
            f"voice_id={voice_id} model={model} "
            f"output={final_path if keep_file else '<temp>'}",
        )
    except BillingInsufficientCreditsError as exc:
        return False, concise_error("breeze-credits-exhausted", exc, api_key)
    except Exception as exc:
        return False, concise_error("breeze-failed", exc, api_key)
    finally:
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
    target_path = Path(args.out).expanduser() if args.out else None
    if args.dry_run:
        return (
            True,
            f"dry-run mode=drama3-file voice={label} model={args.drama3_model} "
            f"chars={len(text)} output={target_path or '<temp>'}",
        )

    body = {"text": text, "reference_id": voice_id, "format": "mp3"}
    language = os.environ.get("VOICE_REPLY_DRAMA3_LANGUAGE", "zh-TW").strip()
    if language:
        body["language"] = language  # only steers how numbers and dates are spelled out
    request = urllib.request.Request(
        FISH_TTS_URL,
        data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "model": args.drama3_model,
            "User-Agent": "voice-reply",
        },
    )
    if target_path:
        target_path.parent.mkdir(parents=True, exist_ok=True)
    fd, raw_name = tempfile.mkstemp(
        prefix=".voice-reply-drama3-", suffix=".mp3", dir=target_path.parent if target_path else None
    )
    os.close(fd)
    raw_path = Path(raw_name)
    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            raw_path.write_bytes(response.read())
        if not raw_path.stat().st_size:
            return False, "drama3-failed:empty-audio"
        if not target_path:
            play_file(raw_path)
        elif target_path.suffix.lower() == ".mp3":
            raw_path.replace(target_path)
        else:
            ffmpeg = shutil.which("ffmpeg")
            if not ffmpeg:
                return False, "drama3-conversion-needs-ffmpeg"
            subprocess.run(
                [ffmpeg, "-y", "-i", str(raw_path), str(target_path)],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
        return (
            True,
            f"mode=drama3-file voice={label} model={args.drama3_model} "
            f"output={target_path or '<temp>'}",
        )
    except urllib.error.HTTPError as exc:
        detail = " ".join(exc.read().decode("utf-8", "replace").split())[:200].replace(api_key, "[redacted]")
        kind = {401: "auth-failed", 402: "credits-exhausted", 429: "rate-limited"}.get(exc.code, "failed")
        return False, f"drama3-{kind}:HTTP {exc.code}:{detail or 'no-body'}"
    except Exception as exc:
        return False, concise_error("drama3-failed", exc, api_key)
    finally:
        raw_path.unlink(missing_ok=True)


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
    proc = subprocess.Popen(player_cmd, stdin=subprocess.PIPE)
    first_sound = None
    try:
        communicate = edge_tts.Communicate(
            text,
            args.voice,
            rate=args.rate,
            volume=args.volume,
            pitch=args.pitch,
        )
        async for chunk in communicate.stream():
            if chunk.get("type") != "audio":
                continue
            if first_sound is None:
                first_sound = time.perf_counter() - started
            try:
                assert proc.stdin is not None
                proc.stdin.write(chunk["data"])
            except (BrokenPipeError, OSError):
                break
        if proc.stdin:
            proc.stdin.close()
        proc.wait()
        elapsed = time.perf_counter() - started
        first = "unknown" if first_sound is None else f"{first_sound:.1f}s"
        return proc.returncode == 0, f"mode=edge-stream voice={args.voice} first_sound={first} total={elapsed:.1f}s"
    except Exception as exc:
        try:
            if proc.stdin:
                proc.stdin.close()
        except Exception:
            pass
        proc.terminate()
        return False, edge_error("edge-stream-failed", exc)


async def edge_file(text: str, args: argparse.Namespace) -> tuple[bool, str]:
    try:
        import edge_tts
    except Exception as exc:  # pragma: no cover
        return False, f"edge-tts-unavailable:{exc}"

    keep_file = bool(args.out)
    target_path = Path(args.out).expanduser() if args.out else None
    if target_path:
        target_path.parent.mkdir(parents=True, exist_ok=True)

    if args.dry_run:
        return (
            True,
            f"dry-run mode=edge-file voice={args.voice} "
            f"output={target_path if keep_file else '<temp>'}",
        )

    if target_path:
        fd, tmp = tempfile.mkstemp(
            prefix=".voice-reply-edge-",
            suffix=".mp3",
            dir=target_path.parent,
        )
        os.close(fd)
        out_path = Path(tmp)
        needs_conversion = target_path.suffix.lower() not in {"", ".mp3"}
    else:
        fd, tmp = tempfile.mkstemp(prefix="voice-reply-", suffix=".mp3")
        os.close(fd)
        out_path = Path(tmp)
        needs_conversion = False

    try:
        communicate = edge_tts.Communicate(
            text,
            args.voice,
            rate=args.rate,
            volume=args.volume,
            pitch=args.pitch,
        )
        await communicate.save(str(out_path))
        if target_path:
            if needs_conversion:
                ffmpeg = shutil.which("ffmpeg")
                if not ffmpeg:
                    return False, "edge-conversion-needs-ffmpeg"
                fd, converted_name = tempfile.mkstemp(
                    prefix=".voice-reply-edge-converted-",
                    suffix=target_path.suffix,
                    dir=target_path.parent,
                )
                os.close(fd)
                converted_path = Path(converted_name)
                try:
                    subprocess.run(
                        [ffmpeg, "-y", "-i", str(out_path), str(converted_path)],
                        check=True,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                    converted_path.replace(target_path)
                finally:
                    converted_path.unlink(missing_ok=True)
            else:
                out_path.replace(target_path)
        else:
            # --out only saves the file, the same as the ElevenLabs, Breeze and say routes.
            play_file(out_path)
    except Exception as exc:
        return False, edge_error("edge-file-failed", exc)
    finally:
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
            out_path.parent.mkdir(parents=True, exist_ok=True)
            if out_path.suffix.lower() in {".aiff", ".aif"}:
                subprocess.run(
                    [say, "-v", args.say_voice, "-o", str(out_path), text],
                    check=True,
                )
                return True, f"mode=say voice={args.say_voice} output={out_path}"

            with tempfile.NamedTemporaryFile(
                prefix="voice-reply-",
                suffix=".aiff",
                delete=False,
            ) as tmp:
                tmp_path = Path(tmp.name)
            try:
                subprocess.run(
                    [say, "-v", args.say_voice, "-o", str(tmp_path), text],
                    check=True,
                )
                ffmpeg = shutil.which("ffmpeg")
                if ffmpeg:
                    subprocess.run(
                        [ffmpeg, "-y", "-i", str(tmp_path), str(out_path)],
                        check=True,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                else:
                    tmp_path.replace(out_path.with_suffix(".aiff"))
                    return (
                        True,
                        f"mode=say voice={args.say_voice} "
                        f"output={out_path.with_suffix('.aiff')}",
                    )
            finally:
                tmp_path.unlink(missing_ok=True)
            return True, f"mode=say voice={args.say_voice} output={out_path}"

        subprocess.run([say, "-v", args.say_voice, text], check=True)
        return True, f"mode=say voice={args.say_voice}"
    except Exception as exc:
        return False, concise_error("macos-say-failed", exc)


def list_macos_voices() -> int:
    say = shutil.which("say")
    if not say:
        print("macOS say not found", file=sys.stderr)
        return 1
    subprocess.run([say, "-v", "?"], check=False)
    return 0


def list_edge_voices() -> int:
    edge = shutil.which("edge-tts")
    if edge:
        return subprocess.run([edge, "--list-voices"], check=False).returncode
    try:
        import edge_tts  # noqa: F401
    except Exception as exc:
        print(f"edge-tts not installed: {exc}", file=sys.stderr)
        return 1
    return subprocess.run([sys.executable, "-m", "edge_tts", "--list-voices"], check=False).returncode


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


async def run() -> int:
    args = parse_args()
    if args.list_macos_voices:
        return list_macos_voices()
    if args.list_edge_voices:
        return list_edge_voices()
    if args.list_breeze_voices:
        return list_breeze_voices(args)

    profile_error = load_breeze_profile(args)
    if profile_error:
        print(profile_error, file=sys.stderr)
        return 2

    if args.engine != "say" and not args.voice_gender:
        print(
            "Voice gender required. Ask the user to choose female or male, "
            "then pass --voice-gender female|male.",
            file=sys.stderr,
        )
        return 2

    if args.voice_gender and not args.voice:
        args.voice = EDGE_VOICE_BY_GENDER[args.voice_gender]

    text = read_text(args)
    if not text:
        print("No text provided. Use positional text, --file, or stdin.", file=sys.stderr)
        return 2

    if args.engine == "say":
        ok, msg = macos_local(text, args)
        print(msg, file=sys.stdout if ok else sys.stderr)
        return 0 if ok else 1

    should_try_elevenlabs = (
        args.voice_gender == "female"
        and args.engine in {"auto", "elevenlabs"}
    )
    if should_try_elevenlabs:
        ok, msg = elevenlabs_file(text, args)
        if ok:
            print(msg)
            return 0
        print(f"fallback=edge reason={msg}", file=sys.stderr)
    elif args.voice_gender == "male" and args.engine in {"auto", "elevenlabs"}:
        print("skip=elevenlabs reason=male-voice-route", file=sys.stderr)

    # Breeze Blue is opt-in only (--engine breeze): free credits must be
    # claimed by hand each day, so it cannot back the automatic route.
    if args.engine == "breeze":
        ok, msg = breeze_file(text, args)
        if ok:
            print(msg)
            return 0
        if args.breeze_profile:
            # A cloned voice must not silently become someone else's voice:
            # Breeze cloud clone -> local VoxCPM2 clone -> stop.
            print(f"fallback=voxcpm2-local-clone reason={msg}", file=sys.stderr)
            ok, local_msg = voxcpm2_clone_file(text, args)
            print(local_msg, file=sys.stdout if ok else sys.stderr)
            return 0 if ok else 1
        print(f"fallback=edge reason={msg}", file=sys.stderr)

    # Fish Audio Drama 3 is opt-in only (--engine drama3): it is paid per
    # character. On failure, strip its direction markup so Edge does not read it.
    if args.engine == "drama3":
        ok, msg = drama3_file(text, args)
        if ok:
            print(msg)
            return 0
        plain = strip_drama3_markup(text)
        note = " markup=stripped" if plain != text else ""
        print(f"fallback=edge reason={msg}{note}", file=sys.stderr)
        if not plain:
            print("No speakable text left after removing Drama 3 markup.", file=sys.stderr)
            return 1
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
        print(f"fallback=macos reason={msg}", file=sys.stderr)

    ok, msg = macos_local(text, args)
    print(msg, file=sys.stdout if ok else sys.stderr)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(run()))
AGENT_LAZYPACK_VOICE_REPLY_SCRIPTS_VOICE_REPLY_PY_AC7A3C8A16
chmod +x "{{SYNC_ROOT}}/skills/voice-reply/scripts/voice_reply.py"

test -f "{{SYNC_ROOT}}/skills/voice-reply/SKILL.md" && echo "voice-reply installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
