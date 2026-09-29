---
name: voice-reply
description: "觸發：用語音回覆、念出來、朗讀、語音摘要、TTS 旁白。先確認男聲或女聲再合成，不預設性別。"
metadata:
  short-description: Ask female or male, then use the matching TTS route
---

# Voice Reply

Use this skill when the user wants a short answer, conclusion, summary, or script read aloud on macOS.

This is the shared TTS entrypoint for Codex, Claude, and AntiGravity. Before
running TTS, ask whether the user wants a female or male voice unless the
request already states the gender. Do not synthesize with an unspecified
gender.

Supported routes:

- Female: ElevenLabs Anna Su, then Breeze Blue, then Edge-TTS HsiaoChen, then macOS `say`.
- Male: skip ElevenLabs, try Breeze Blue, then Edge-TTS YunJhe, then macOS `say`.

Breeze Blue is used only when both a Breeze API key and the voice ID for the
chosen gender are configured; otherwise the route skips it automatically.
Breeze Blue voice IDs must come from the public voice catalog
(`voice-reply --list-breeze-voices`). Never pass a personal or cloned Breeze
Blue voice to voice-reply; cloning the user's own voice uses the local
VoxCPM2 voice-cloner workflow instead.

Default voice priority:

- ElevenLabs voice: `Anna Su - Casual, Friendly and Bright`
- ElevenLabs voice ID: `9lHjugDhwqoxA5MhX0az`
- ElevenLabs model: `eleven_multilingual_v2`
- Breeze Blue voices: `VOICE_REPLY_BREEZE_FEMALE_VOICE_ID` / `VOICE_REPLY_BREEZE_MALE_VOICE_ID` (`voc_...`, public catalog only, chosen by the user with `voice-reply --list-breeze-voices`)
- Breeze Blue model: API default unless `VOICE_REPLY_BREEZE_MODEL` is set
- Edge-TTS female profile: `zh-TW-HsiaoChenNeural`
- Edge-TTS male profile: `zh-TW-YunJheNeural`
- macOS fallback voice: `Meijia`

## When To Use

Use this skill for phrases such as:

- "用語音回答"
- "唸出來"
- "唸給我聽"
- "語音摘要"
- "講結論給我聽"
- "read this aloud"
- "speak the answer"

Do not use this skill for authorized voice cloning or a named person's voice. Use the appropriate voice-cloning workflow only when the user explicitly asks for a specific authorized cloned voice.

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

5. To keep an audio file:

```bash
voice-reply --voice-gender male --out narration.mp3 --file script.txt
```

6. Report briefly:
   - mode used: `elevenlabs-file`, `breeze-file`, `edge-stream`, `edge-file`, or `say`
   - output file path if `--out` was requested
   - any fallback that occurred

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
voice-reply --engine edge --voice-gender female "HsiaoChen 女聲測試"
voice-reply --engine edge --voice-gender male "YunJhe 男聲測試"
voice-reply --voice-gender female --voice zh-TW-HsiaoYuNeural "明確覆寫 Edge 聲音"
voice-reply --engine say "離線測試"
voice-reply --say-voice Meijia "macOS say 測試"
voice-reply --voice-gender female --out narration.mp3 --file script.txt
voice-reply --list-edge-voices
voice-reply --list-macos-voices
```

## Privacy Boundary

ElevenLabs, Breeze Blue, and Edge-TTS send text to cloud services. The user's standing
preference authorizes the matching female or male route for ordinary,
non-sensitive TTS, but do not send secrets, private identifiers, confidential
work content, or other sensitive text to any of these services without
content-specific approval.

Use `voice-reply --engine say ...` when the content must stay offline. macOS `say` is less natural but does not upload text.

## Installation And Validation

Install or repair the runtime:

```bash
{{SYNC_ROOT}}/skills/voice-reply/scripts/install_voice_reply.sh
```

Validate:

```bash
voice-reply --dry-run "缺少性別測試"  # 預期 exit 2，不產生音檔
voice-reply --voice-gender female --dry-run "女聲路由測試"
voice-reply --voice-gender male --dry-run "男聲路由測試"
VOICE_REPLY_ELEVENLABS_KEY_FILE=/tmp/missing-elevenlabs-key \
  voice-reply --voice-gender female --dry-run --out /tmp/edge-fallback.mp3 "女聲 Edge 備援測試"
BREEZE_API_KEY=brz_dry VOICE_REPLY_BREEZE_MALE_VOICE_ID=voc_dry \
  voice-reply --engine breeze --voice-gender male --dry-run "Breeze Blue 路由測試"
voice-reply --engine edge --voice-gender female --dry-run "HsiaoChen 女聲設定測試"
voice-reply --engine edge --voice-gender male --dry-run "YunJhe 男聲設定測試"
voice-reply --engine say --dry-run "離線備援測試"
voice-reply --list-macos-voices
```

For a real playback smoke test:

```bash
voice-reply --voice-gender female "女聲語音回覆已安裝完成。"
voice-reply --voice-gender male "男聲語音回覆已安裝完成。"
```

## References

- `references/source-adaptation.md` explains what was changed from the Windows-first source design.
