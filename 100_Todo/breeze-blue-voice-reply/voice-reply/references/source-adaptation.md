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
- Use macOS `say` as the offline local fallback.
- Add ElevenLabs Anna Su as the female-route first choice; the male route skips ElevenLabs.
- Add Breeze Blue (official `breeze-blue` Python SDK, free API tier) after ElevenLabs on the female route and first on the male route. It is skipped when no API key or no voice ID for the chosen gender is configured, and falls back when credits run out. Only public-catalog voices are used; Breeze Blue cloud voice cloning is out of scope, and the user's own cloned voice stays with the local VoxCPM2 workflow.
- Keep a privacy boundary: ElevenLabs, Breeze Blue, and Edge-TTS send text to cloud services; macOS `say` does not.

Ask for female or male before TTS unless the request already specifies it.
Runtime priority:

```text
female: ElevenLabs Anna Su
        → Breeze Blue female voice (if key + voice ID)
        → Edge-TTS HsiaoChen streaming / whole-file
        → macOS say offline fallback
male:   skip ElevenLabs
        → Breeze Blue male voice (if key + voice ID)
        → Edge-TTS YunJhe streaming / whole-file
        → macOS say offline fallback
```

Default voices:

- ElevenLabs: `Anna Su - Casual, Friendly and Bright`, voice ID `9lHjugDhwqoxA5MhX0az`, model `eleven_multilingual_v2`
- Breeze Blue: voice IDs from `VOICE_REPLY_BREEZE_FEMALE_VOICE_ID` / `VOICE_REPLY_BREEZE_MALE_VOICE_ID`; key from `BREEZE_API_KEY` or `{{SECRETS_DIR}}/breeze_api_key`; API default model
- Edge-TTS female profile: `zh-TW-HsiaoChenNeural`
- Edge-TTS male profile: `zh-TW-YunJheNeural`
- macOS say: `Meijia`

Portable packaging:

- Public install docs must use `{{CODEX_HOME}}`, `{{LOCAL_BIN}}`, and `{{SECRETS_DIR}}` style placeholders.
- Do not publish the maintainer's real local paths.
- Do not package generated audio files or personal voice samples.
