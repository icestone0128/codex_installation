#!/usr/bin/env python3
"""Cross-agent macOS voice reply helper.

Priority:
1. ElevenLabs multilingual cloud TTS (female route only).
2. Breeze Blue cloud TTS (both routes; skipped when no key or voice ID).
3. Edge-TTS streaming or whole-file generation.
4. macOS say offline fallback.
"""

from __future__ import annotations

import argparse
import asyncio
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path


DEFAULT_EDGE_MALE_VOICE = "zh-TW-YunJheNeural"
DEFAULT_EDGE_FEMALE_VOICE = "zh-TW-HsiaoChenNeural"
DEFAULT_EDGE_VOICE = DEFAULT_EDGE_MALE_VOICE
EDGE_VOICE_BY_GENDER = {
    "female": DEFAULT_EDGE_FEMALE_VOICE,
    "male": DEFAULT_EDGE_MALE_VOICE,
}
DEFAULT_SAY_VOICE = "Meijia"
DEFAULT_ELEVENLABS_VOICE_ID = "9lHjugDhwqoxA5MhX0az"
DEFAULT_ELEVENLABS_MODEL = "eleven_multilingual_v2"
DEFAULT_ELEVENLABS_OUTPUT_FORMAT = "mp3_44100_128"
DEFAULT_BREEZE_LANGUAGE = "zh"
DEFAULT_BREEZE_ACCENT = "mandarin_taiwan"
DEFAULT_BREEZE_OUTPUT_FORMAT = "mp3"
BREEZE_VOICE_ENV_BY_GENDER = {
    "female": "VOICE_REPLY_BREEZE_FEMALE_VOICE_ID",
    "male": "VOICE_REPLY_BREEZE_MALE_VOICE_ID",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Speak text through a required female/male route, "
            "with macOS say as the final fallback."
        )
    )
    parser.add_argument("text", nargs="?", help="Text to speak.")
    parser.add_argument("--file", "-f", help="Read text from UTF-8 file.")
    parser.add_argument("--out", "-o", help="Keep generated audio file. Implies whole-file mode.")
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
            "Required TTS route: female tries Anna Su, Breeze Blue, then "
            "HsiaoChen; male skips ElevenLabs and tries Breeze Blue, then YunJhe."
        ),
    )
    parser.add_argument("--say-voice", default=os.environ.get("VOICE_REPLY_SAY_VOICE", DEFAULT_SAY_VOICE), help="macOS say fallback voice.")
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
            "for the selected --voice-gender."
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
        choices=["auto", "elevenlabs", "breeze", "edge", "say"],
        default=os.environ.get("VOICE_REPLY_ENGINE", "auto"),
        help="Start the fallback route at this engine.",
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


def resolve_breeze_voice_id(args: argparse.Namespace) -> str | None:
    if args.breeze_voice_id:
        return args.breeze_voice_id.strip() or None
    if not args.voice_gender:
        return None
    value = os.environ.get(BREEZE_VOICE_ENV_BY_GENDER[args.voice_gender], "").strip()
    return value or None


def concise_error(prefix: str, exc: Exception, api_key: str | None = None) -> str:
    message = " ".join(str(exc).split())
    if api_key:
        message = message.replace(api_key, "[redacted]")
    if len(message) > 240:
        message = f"{message[:237]}..."
    return f"{prefix}:{type(exc).__name__}:{message or 'unknown-error'}"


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
        return False, f"edge-stream-failed:{exc}"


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
    except Exception as exc:
        out_path.unlink(missing_ok=True)
        return False, f"edge-file-failed:{exc}"

    try:
        play_file(target_path or out_path)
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
        ok, msg = say_fallback(text, args)
        print(msg)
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
        print(f"fallback=breeze reason={msg}", file=sys.stderr)
    elif args.voice_gender == "male" and args.engine in {"auto", "elevenlabs"}:
        print("skip=elevenlabs reason=male-voice-route", file=sys.stderr)

    if args.engine in {"auto", "elevenlabs", "breeze"}:
        ok, msg = breeze_file(text, args)
        if ok:
            print(msg)
            return 0
        print(f"fallback=edge reason={msg}", file=sys.stderr)

    if args.engine in {"auto", "elevenlabs", "breeze", "edge"}:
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
        print(f"fallback=say reason={msg}", file=sys.stderr)

    ok, msg = say_fallback(text, args)
    print(msg)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(run()))
