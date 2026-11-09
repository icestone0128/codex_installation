import ast
import contextlib
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import film_voice_reply
import local_film_setup


class ColabFilmOutcomeTests(unittest.TestCase):
    def run_film(self, lines, log, code=0):
        class FakeProcess:
            stdout = iter(lines)

            def wait(self):
                return code

        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            (folder / "out").mkdir()
            screen = io.StringIO()
            with patch.object(local_film_setup.subprocess, "Popen", return_value=FakeProcess()), \
                    patch.object(local_film_setup, "colab_env", return_value={}), \
                    patch.object(local_film_setup, "fetch_film_log", return_value=log) as fetch, \
                    contextlib.redirect_stdout(screen):
                result = local_film_setup.run_film("colab", ["x"], folder, None, "h3", folder)
            saved = folder / "out" / "film.log"
            return result, screen.getvalue(), saved.read_text(encoding="utf-8") if saved.exists() else None, fetch.called

    def test_failed_stage_returns_nonzero_and_shows_the_reason(self):
        result, screen, saved, _ = self.run_film(["    FILM_EXIT 1\n", "[film] done\n"], "鏡頭時間反掉：L06\nFILM_EXIT 1\n")
        self.assertEqual(result, 1)
        self.assertIn("鏡頭時間反掉：L06", screen)
        self.assertIn("鏡頭時間反掉", saved)

    def test_clean_run_keeps_upstream_code_and_saves_the_log(self):
        result, _, saved, _ = self.run_film(["    FILM_EXIT 0\n"], "⚠ 兩首 BPM 不同\nFILM_EXIT 0\n")
        self.assertEqual(result, 0)
        self.assertIn("BPM", saved)

    def test_shots_that_were_not_made_stop_the_run(self):
        result, screen, _, _ = self.run_film(["    FILM_EXIT 0\n"], "失敗： ['L06']（看 out/h3/<鏡>/run_err.txt）\nFILM_EXIT 0\n")
        self.assertEqual(result, 1)
        self.assertIn("L06", screen)

    def test_failure_is_reported_even_without_the_log(self):
        result, screen, saved, _ = self.run_film(["    FILM_EXIT 3\n"], None)
        self.assertEqual(result, 1)
        self.assertIn("抓不到", screen)
        self.assertIsNone(saved)

    def test_abandoned_watch_waits_for_the_end_and_says_out_was_not_synced(self):
        lines = ["    Traceback (most recent call last):\n", "VM 上失敗了，看上面的訊息（完整記錄在 VM 的 /content/film.log）\n"]
        result, screen, saved, fetched = self.run_film(lines, "h3 error\nFILM_EXIT 0\n", code=1)
        self.assertEqual(result, 1)
        self.assertTrue(fetched)
        self.assertIn("out/ 沒有同步回本機", screen)
        self.assertIn("先別 colab stop", screen)
        self.assertIn("h3 error", saved)

    def test_waiting_stops_when_the_end_marker_appears_or_the_machine_is_gone(self):
        with patch.object(local_film_setup.time, "sleep") as sleep, \
                patch.object(local_film_setup, "fetch_film_log", side_effect=["running\n", "running\nFILM_EXIT 0\n"]) as fetch:
            self.assertIn("FILM_EXIT", local_film_setup.wait_for_film_end("colab", "h3"))
        self.assertEqual(fetch.call_count, 2)
        self.assertEqual(sleep.call_count, 1)
        with patch.object(local_film_setup.time, "sleep"), patch.object(local_film_setup, "fetch_film_log", return_value=None):
            self.assertIsNone(local_film_setup.wait_for_film_end("colab", "h3"))

    def test_run_stopped_before_the_stages_keeps_upstream_code(self):
        result, _, _, fetched = self.run_film(["[film] 上傳失敗\n"], "x", code=7)
        self.assertEqual(result, 7)
        self.assertFalse(fetched)


class ColabForgetTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name) / "home"
        self.repo = Path(temporary.name) / "copy"
        self.film = self.repo / "pipeline" / "x"
        (self.film / "out" / "first").mkdir(parents=True)
        (self.film / "out" / "first" / "L06.png").write_bytes(b"x")
        (self.film / "out" / "first" / "L07.png").write_bytes(b"y")

    def forget(self, answer, *patterns):
        rest = ["forget", "pipeline/x", *patterns]
        with patch.object(local_film_setup, "colab_exec", return_value=answer), contextlib.redirect_stdout(io.StringIO()) as screen:
            code = local_film_setup.cmd_colab_forget(self.home, self.repo, rest, 0, "colab")
        return code, screen.getvalue()

    def test_bad_patterns_are_refused(self):
        for pattern in ("out/first", "song/A.mp3", "../x/y.png", "out/../../x.png", "out/first/*", "out/*/L06.png", "out/first/L0?.png", "/out/first/a.png"):
            with self.subTest(pattern=pattern):
                self.assertIsNotNone(local_film_setup.forget_targets(self.repo, ["pipeline/x", pattern])[2])

    def test_double_star_is_refused_before_anything_is_touched(self):
        self.assertIsNotNone(local_film_setup.forget_targets(self.repo, ["pipeline/x", "out/first/L0**"])[2])

    def test_folder_name_with_shell_characters_is_refused(self):
        (self.repo / "pipeline" / "a b").mkdir()
        self.assertIn("引號", local_film_setup.forget_targets(self.repo, ["pipeline/a b", "out/first/a.png"])[2])

    def test_folder_outside_the_copy_is_refused(self):
        self.assertIn("副本", local_film_setup.forget_targets(self.repo, [str(self.home), "out/first/a.png"])[2])

    def test_local_copy_is_set_aside_not_deleted(self):
        code, _ = self.forget('["out/first/L06.png"]', "out/first/L06.png")
        self.assertEqual(code, 0)
        self.assertFalse((self.film / "out" / "first" / "L06.png").exists())
        self.assertTrue((self.film / "out" / "first" / "L07.png").exists())
        self.assertEqual(len(list((self.home / "forgotten").rglob("L06.png"))), 1)

    def test_wildcard_needs_a_fixed_part_and_matches_files(self):
        code, _ = self.forget("[]", "out/first/L0*")
        self.assertEqual(code, 0)
        self.assertEqual(len(list((self.home / "forgotten").rglob("*.png"))), 2)

    def test_unreachable_machine_leaves_local_files_alone(self):
        code, _ = self.forget(None, "out/first/L06.png")
        self.assertEqual(code, 2)
        self.assertTrue((self.film / "out" / "first" / "L06.png").exists())

    def test_machine_that_is_gone_still_clears_the_local_copy(self):
        code, screen = self.forget("", "out/first/L06.png")
        self.assertEqual(code, 0)
        self.assertIn("機器已經不在", screen)
        self.assertFalse((self.film / "out" / "first" / "L06.png").exists())

    def test_session_name_follows_the_global_option(self):
        self.assertEqual(local_film_setup.colab_session_name(["--name", "a", "forget"], 2), "a")
        self.assertEqual(local_film_setup.colab_session_name(["--name=b", "film"], 1), "b")
        self.assertEqual(local_film_setup.colab_session_name(["film"], 0), "h3")


class TimingAndGuardTests(unittest.TestCase):
    def test_continuous_and_frame24_have_distinct_trim_results(self):
        self.assertEqual(film_voice_reply.trim_window(0.02, 2.02, 2.05, "continuous"), (0.02, 2.02))
        self.assertEqual(film_voice_reply.trim_window(0.02, 2.02, 2.05, "frame24"), (0.0, 2.0))
        self.assertEqual(film_voice_reply.trim_window(0, 2.049, 2.049, "frame24")[1], 49 / 24)

    def test_invalid_trim_and_unknown_algorithm_stop(self):
        for start, end, duration, algorithm in [(2, 1, 3, "frame24"), (-1, 2, 3, "continuous"), (0, 2, 3, "unknown"), (0, float("inf"), 3, "frame24")]:
            with self.subTest(algorithm=algorithm, start=start):
                with self.assertRaises(ValueError):
                    film_voice_reply.trim_window(start, end, duration, algorithm)

    def test_unknown_runtime_is_not_predicted(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "make_film.py").write_text("FPS = 24\ndef edl():\n    return []\n")
            with self.assertRaisesRegex(ValueError, "未知"):
                film_voice_reply.runtime_timing(directory)

    def test_runtime_signature_is_read_without_execution(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            runtime = directory / "make_film.py"
            runtime.write_text("raise RuntimeError('must never execute')\nSR, FPS = 48000, 24\ndef edl():\n    return []\ndef frames_for(duration):\n    return 24\ndef shot_secs(shot, picks):\n    return 1\n")
            function = next(node for node in ast.parse(runtime.read_text()).body if isinstance(node, ast.FunctionDef))
            for node in ast.walk(function):
                if hasattr(node, "type_params"):
                    node._fields = tuple(field for field in node._fields if field != "type_params")
            signature = hashlib.sha256(ast.dump(function, include_attributes=False).encode()).hexdigest()
            helpers = {node.name: {film_voice_reply.function_signature(node)} for node in ast.parse(runtime.read_text()).body
                       if isinstance(node, ast.FunctionDef) and node.name in {"frames_for", "shot_secs"}}
            with patch.dict(film_voice_reply.TIMING_SIGNATURES, {signature: "frame24"}), patch.dict(film_voice_reply.TIMING_HELPERS, helpers, clear=True):
                self.assertEqual(film_voice_reply.runtime_timing(directory)["algorithm"], "frame24")
                runtime.write_text(runtime.read_text().replace("48000, 24", "48000, 30"))
                with self.assertRaisesRegex(ValueError, "未知"):
                    film_voice_reply.runtime_timing(directory)

    def guard_fixture(self, directory, mode="fixed", schema=2):
        voice = directory / film_voice_reply.VR_DIR
        voice.mkdir(parents=True)
        cfg = {"shots": [{"id": "shot-01", "line": {"who": "host", "text": "測試", "at": 0.2}}]}
        if mode is not None:
            cfg["voice_mode"] = mode
        (directory / "film.json").write_text(json.dumps(cfg))
        (directory / "make_film.py").write_text("runtime fixture")
        (voice / "manifest.json").write_text("{}")
        (directory / "out/voice_picks.json").write_text("{}")
        audio = voice / "line0.wav"
        audio.write_bytes(b"synthetic fixture")
        timing = {"algorithm": "frame24", "fps": 24, "sha256": "fixture"}
        files = [directory / "film.json", directory / "make_film.py", voice / "manifest.json", directory / "out/voice_picks.json", audio]
        report = {"schema": schema, "runtime_timing": timing, "ok": True,
                  "hashes": {filename.relative_to(directory).as_posix(): film_voice_reply.sha256(filename) for filename in files}}
        (voice / "check.json").write_text(json.dumps(report))
        return cfg, timing

    def test_old_report_and_default_mode_cannot_bypass_stage_guard(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            self.guard_fixture(directory, mode=None, schema=1)
            reason = local_film_setup.film_voice_guard(directory, ["film", str(directory), "h3"], 0)
            self.assertIn("fixed", reason)

    def test_stale_report_and_mutated_audio_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            _, timing = self.guard_fixture(directory, schema=1)
            with patch.object(film_voice_reply, "runtime_timing", return_value=timing):
                self.assertIn("過舊", film_voice_reply.checked_report_error(directory))
                report_path = directory / film_voice_reply.VR_DIR / "check.json"
                report = json.loads(report_path.read_text())
                report["schema"] = 2
                report_path.write_text(json.dumps(report))
                self.assertIsNone(local_film_setup.film_voice_guard(directory, ["film", str(directory), "h3"], 0))
                (directory / film_voice_reply.VR_DIR / "line0.wav").write_bytes(b"changed")
                self.assertIn("變更", film_voice_reply.checked_report_error(directory))

    def test_film_options_cannot_hide_protected_stages(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            self.guard_fixture(directory)
            for option in (["--en", "ONLY=shot-01"], ["--unknown=value"]):
                with self.subTest(option=option):
                    self.assertIsNotNone(local_film_setup.film_voice_guard(
                        directory, ["film", *option, str(directory), "voices"], 0))
            for option in (["--env", "ONLY=shot-01"], ["--env=ONLY=shot-01"], ["--"]):
                with self.subTest(option=option):
                    self.assertIn("BreezyVoice", local_film_setup.film_voice_guard(
                        directory, ["film", *option, str(directory), "voices"], 0))
            self.assertIsNotNone(local_film_setup.film_voice_guard(directory, ["film", "--env"], 0))

    def test_per_line_voice_override_and_voices_stage_stop(self):
        cfg = {"voice_mode": "fixed", "shots": [{"id": "shot", "line": {"voice_mode": "h3_ref"}}]}
        self.assertTrue(film_voice_reply.voice_mode_errors(cfg, film_voice_reply.film_lines(cfg)))
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            self.guard_fixture(directory)
            self.assertIn("BreezyVoice", local_film_setup.film_voice_guard(directory, ["film", str(directory), "voices"], 0))

    def test_film_folder_names_that_break_upstream_commands_are_refused(self):
        guard = local_film_setup.film_voice_guard
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            for name in ("牛頓(上)", "A&B之戰", "Bravo 之戰", "a;b", "a'b", "a$b"):
                with self.subTest(name=name):
                    (repo / "pipeline" / name).mkdir(parents=True)
                    self.assertIn("引號", guard(repo, ["film", f"pipeline/{name}", "h3"], 0))
            for name in ("牛頓之戰", "my_battle-2", "v1.2"):
                with self.subTest(name=name):
                    (repo / "pipeline" / name).mkdir(parents=True)
                    self.assertIsNone(guard(repo, ["film", f"pipeline/{name}", "h3"], 0))

    def test_battle_folder_needs_named_known_stages(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "battle.json").write_text("{}", encoding="utf-8")
            guard = local_film_setup.film_voice_guard
            self.assertIn("明列 stage", guard(directory, ["film", str(directory)], 0))
            self.assertIn("不認得", guard(directory, ["film", str(directory), "voices"], 0))
            self.assertIsNone(guard(directory, ["film", str(directory), "yue"], 0))
            self.assertIsNone(guard(directory, ["film", str(directory), "specs", "h3"], 0))
            self.assertIn("金鑰", guard(directory, ["film", "--env", "KIE_API_KEY=x", str(directory), "yue"], 0))

    def test_battle_stages_cannot_cross_a_human_gate(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "battle.json").write_text("{}", encoding="utf-8")
            guard = local_film_setup.film_voice_guard
            for stages in (["songs", "dj", "audio"], ["chars", "scenes", "frames"], ["cut", "review", "srt"],
                           ["audio", "specs", "h3"], ["audio", "cut", "review", "srt"]):
                with self.subTest(stages=stages):
                    self.assertIsNone(guard(directory, ["film", str(directory), *stages], 0))
            for stages in (["audio", "chars"], ["h3", "cut"], ["yue", "songs"], ["audio", "specs", "h3", "cut"],
                           ["specs", "audio"], ["specs", "h3", "audio"]):
                with self.subTest(stages=stages):
                    self.assertIn("一次只跑一段", guard(directory, ["film", str(directory), *stages], 0))

    def test_battle_specs_and_cut_need_a_leading_audio_when_songs_are_local(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "battle.json").write_text(json.dumps({"rappers": {"A": {"song": "song/A_v2.mp3"}}}), encoding="utf-8")
            (directory / "song").mkdir()
            (directory / "song" / "A_v2.mp3").write_bytes(b"x")
            guard = local_film_setup.film_voice_guard
            for stages in (["specs", "h3"], ["cut", "review", "srt"], ["specs"]):
                with self.subTest(stages=stages):
                    self.assertIn("前面要帶 audio", guard(directory, ["film", str(directory), *stages], 0))
            for stages in (["audio", "specs", "h3"], ["audio", "cut", "review", "srt"], ["h3"], ["review", "srt"]):
                with self.subTest(stages=stages):
                    self.assertIsNone(guard(directory, ["film", str(directory), *stages], 0))

    def test_battle_audio_must_name_dj_tts_when_breezyvoice_lines_exist(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "battle.json").write_text("{}", encoding="utf-8")
            guard = local_film_setup.film_voice_guard
            self.assertIsNone(guard(directory, ["film", str(directory), "audio"], 0))
            (directory / "out" / "voice" / "bv").mkdir(parents=True)
            (directory / "out" / "voice" / "bv" / "dj_open.wav").write_bytes(b"x")
            self.assertIn("DJ_TTS", guard(directory, ["film", str(directory), "audio"], 0))
            self.assertIn("DJ_TTS", guard(directory, ["film", str(directory), "audio", "specs", "h3"], 0))
            self.assertIsNone(guard(directory, ["film", "--env", "DJ_TTS=breezyvoice", str(directory), "audio"], 0))
            self.assertIsNone(guard(directory, ["film", "--env=DJ_TTS=ming", str(directory), "audio"], 0))
            self.assertIsNone(guard(directory, ["film", str(directory), "dj"], 0))

    def test_battle_audio_stops_on_failed_dj_lines_until_cleared_or_allowed(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "battle.json").write_text("{}", encoding="utf-8")
            ming = directory / "out" / "voice" / "ming"
            ming.mkdir(parents=True)
            (ming / "asr_picks.json").write_text(json.dumps({"dj_open": {"needs_review": True}, "dj_end": {"needs_review": False}}), encoding="utf-8")
            (ming / "dj_open.wav").write_bytes(b"x")
            (ming / "dj_end.wav").write_bytes(b"x")
            guard = local_film_setup.film_voice_guard
            with patch.dict(local_film_setup.os.environ, {}, clear=False):
                local_film_setup.os.environ.pop("ALLOW_REVIEW", None)
                self.assertIn("dj_open", guard(directory, ["film", str(directory), "audio"], 0))
                self.assertIsNone(guard(directory, ["film", str(directory), "dj"], 0))
                self.assertIsNone(guard(directory, ["film", "--env", "ALLOW_REVIEW=1", str(directory), "audio"], 0))
                (ming / "dj_open.wav").unlink()
                self.assertIsNone(guard(directory, ["film", str(directory), "dj", "audio"], 0))

    def test_battle_json_must_be_an_object(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "battle.json").write_text("[]", encoding="utf-8")
            self.assertIn("物件", local_film_setup.film_voice_guard(directory, ["film", str(directory), "h3"], 0))

    def test_battle_img25_is_refused_only_for_image_stages(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "battle.json").write_text('{"image_backend": "img25"}', encoding="utf-8")
            guard = local_film_setup.film_voice_guard
            for stage in ("chars", "scenes", "frames"):
                with self.subTest(stage=stage):
                    self.assertIn("img25", guard(directory, ["film", str(directory), stage], 0))
            self.assertIsNone(guard(directory, ["film", str(directory), "h3"], 0))

    def test_battle_broken_json_stops(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "battle.json").write_text("{", encoding="utf-8")
            self.assertIn("讀不出來", local_film_setup.film_voice_guard(directory, ["film", str(directory), "h3"], 0))

    def test_film_is_battle_skips_env_options(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "pipeline").mkdir()
            (directory / "pipeline" / "battle.json").write_text("{}", encoding="utf-8")
            self.assertTrue(local_film_setup.film_is_battle(directory, ["--env", "ONLY=A", "pipeline", "h3"]))
            self.assertFalse(local_film_setup.film_is_battle(directory, ["other", "h3"]))

    def test_unknown_stage_cannot_fall_through_to_a_full_run(self):
        guard = local_film_setup.film_voice_guard
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            self.assertIn("voice", guard(directory, ["film", str(directory), "voice"], 0))
            self.assertIn("Voices", guard(directory, ["film", str(directory), "h3", "Voices"], 0))
            self.assertIsNone(guard(directory, ["film", str(directory), "h3", "edl", "cut", "review"], 0))
            self.assertIsNone(guard(directory, ["film", str(directory)], 0))

    def test_second_machine_needs_a_verified_local_runtime(self):
        check = local_film_setup.hybrid_machines_error
        self.assertIsNone(check({}, 1))
        self.assertIsNone(check({"runtime_installed": True}, 2))
        self.assertIn("record-runtime", check({}, 2))

    def _shot(self, repo, spec):
        shot = repo / "pipeline/f/out/h3/S01"
        shot.mkdir(parents=True)
        (shot / "spec.json").write_text(json.dumps(spec), encoding="utf-8")
        return shot

    def test_batch_preflight_checks_paths_and_assets_before_boot(self):
        check = local_film_setup.batch_preflight_error
        rel = "pipeline/f/out/h3/S01/spec.json"
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            shot = self._shot(repo, {"first_frame": "kf.png", "audio": {"fixed": {"file": "g.wav"}}})
            self.assertIn("副本根", check(repo, ["out/h3/S01/spec.json"]))
            self.assertIn("kf.png", check(repo, [rel]))
            (shot / "kf.png").write_bytes(b"x")
            self.assertIn("g.wav", check(repo, ["--gpu", "G4", rel]))
            (shot / "g.wav").write_bytes(b"x")
            self.assertIsNone(check(repo, ["--gpu", "G4", "--stop-after", rel]))
            self.assertIsNone(check(repo, [str(repo / rel)]))

    def test_batch_preflight_rejects_cloud_paths_and_bad_json(self):
        check = local_film_setup.batch_preflight_error
        rel = "pipeline/f/out/h3/S01/spec.json"
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            shot = self._shot(repo, {"first_frame": "/content/AI/kf.png"})
            self.assertIn("/content/", check(repo, [rel]))
            (shot / "spec.json").write_text("[]", encoding="utf-8")
            self.assertIn("物件", check(repo, [rel]))
            (shot / "spec.json").write_text("{", encoding="utf-8")
            self.assertIn("讀不出來", check(repo, [rel]))

    def test_spec_assets_cover_every_upstream_field(self):
        spec = {"first_frame": "a", "last_frame": "b", "first_clip": "c", "camera_video": {"file": "d"},
                "audio": {"fixed": {"file": "e"}, "voice_ref": {"file": "f"}},
                "subjects": [{"identity_image": "h"}, {"identity_image": None}], "control": [{"file": "i"}]}
        self.assertEqual(sorted(local_film_setup.spec_assets(spec)), list("abcdefhi"))
        self.assertEqual(local_film_setup.spec_assets({"control": {"file": "j"}}), ["j"])
        self.assertEqual(local_film_setup.spec_assets({"audio": "x", "subjects": "y", "control": 3}), [])

    def test_hybrid_preflight_stops_before_any_boot(self):
        check = local_film_setup.hybrid_preflight_error
        rel = "pipeline/f/out/h3/S01"
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            shot = self._shot(repo, {})
            self.assertIn("--name", check(repo, ["--name", rel]))
            self.assertIn("鏡頭資料夾", check(repo, []))
            (shot / "spec.json").write_text(json.dumps({"first_clip": "later.mp4"}), encoding="utf-8")
            with patch.object(local_film_setup.urllib.request, "urlopen"):
                self.assertIsNone(check(repo, [rel]))
            self.assertIn("later.mp4", local_film_setup.batch_preflight_error(repo, [rel + "/spec.json"]))
            (shot / "spec.json").write_text("{}", encoding="utf-8")
            self.assertIn("spec.json", check(repo, ["out/h3/S01"]))
            with patch.object(local_film_setup.urllib.request, "urlopen", side_effect=OSError("refused")):
                self.assertIn("ComfyUI", check(repo, [rel]))
            with patch.object(local_film_setup.urllib.request, "urlopen"):
                self.assertIsNone(check(repo, [rel]))
                (shot / "clip.mp4").write_bytes(b"x")
                self.assertIn("clip.mp4", check(repo, [rel]))

    def test_cloud_preflight_stops_voice_refs_repeat_seeds_and_large_batches(self):
        check = local_film_setup.batch_preflight_error
        rel = "pipeline/f/out/h3/S01/spec.json"
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            shot = self._shot(repo, {"audio": {"voice_refs": [{"subject": "a", "file": "a.wav"}]}})
            self.assertIn("voice_refs", check(repo, [rel]))
            (shot / "spec.json").write_text(json.dumps({"seed": 7}), encoding="utf-8")
            self.assertIsNone(check(repo, [rel]))
            (shot / "meta.json").write_text(json.dumps({"ok": True, "seed": 7}), encoding="utf-8")
            self.assertIn("seed", check(repo, [rel]))
            (shot / "meta.json").write_text(json.dumps({"ok": False, "seed": 7}), encoding="utf-8")
            self.assertIsNone(check(repo, [rel]))
            (shot / "meta.json").write_text(json.dumps({"ok": True, "seed": 8}), encoding="utf-8")
            self.assertIsNone(check(repo, [rel]))
            self.assertIn("最多 10 鏡", check(repo, [rel] * 11))
            self.assertIsNone(check(repo, [rel] * 10))

    def test_film_guard_rejects_bad_stages_and_outside_folders(self):
        guard = local_film_setup.film_voice_guard
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "pipeline/f").mkdir(parents=True)
            self.assertIn("stage", guard(repo, ["film", "pipeline/f", "--", "--env", "OPENAI_API_KEY=x"], 0))
            self.assertIn("找不到", guard(repo, ["film", "pipeline/nope", "h3"], 0))
            self.assertIn("stage", guard(repo, ["film", "--", "--env", "OPENAI_API_KEY=x"], 0))
            self.assertIn("副本", guard(repo, ["film", "/etc", "h3"], 0))
            self.assertIsNone(guard(repo, ["film", "pipeline/f", "h3"], 0))
            self.assertIn("金鑰", guard(repo, ["film", "--env", "MY_AUTH=x", "pipeline/f", "h3"], 0))

    def test_hybrid_machines_are_limited_to_two(self):
        parse = local_film_setup.parse_hybrid_machines
        self.assertEqual(parse(["out/h3/S1"]), (["out/h3/S1"], 1, None))
        self.assertEqual(parse(["--machines", "2", "out/h3/S1"]), (["out/h3/S1"], 2, None))
        self.assertEqual(parse(["out/h3/S1", "--machines=2"]), (["out/h3/S1"], 2, None))
        for bad in (["--machines", "3"], ["--machines"], ["--machines=x"], ["--machines", "0"]):
            with self.subTest(bad=bad):
                self.assertIn("--machines", parse(bad)[2])

    def test_hybrid_env_only_repeats_the_signed_in_account(self):
        with patch.dict(local_film_setup.os.environ, {"HYBRID_COLAB_HOMES": "/other/account"}):
            one, two = local_film_setup.hybrid_env(1), local_film_setup.hybrid_env(2)
        self.assertNotIn("HYBRID_COLAB_HOMES", one)
        self.assertEqual(two["HYBRID_COLAB_HOMES"], local_film_setup.os.pathsep.join(["default", "default"]))

    def test_film_env_refuses_secret_names(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            for option in (["--env", "OPENAI_API_KEY=x"], ["--env=GROQ_api_key=x"], ["--env", "HF_TOKEN=x"]):
                with self.subTest(option=option):
                    self.assertIn("金鑰", local_film_setup.film_voice_guard(directory, ["film", *option, str(directory), "h3"], 0))
            self.assertIsNone(local_film_setup.film_voice_guard(directory, ["film", "--env", "ONLY=S2", str(directory), "h3"], 0))

    def test_colab_env_drops_key_and_extra_accounts(self):
        extra = {"OPENAI_API_KEY": "placeholder", "HYBRID_COLAB_HOMES": "default", "HYBRID_CLOUD_SHARE": "0.5"}
        with patch.dict(local_film_setup.os.environ, extra):
            env = local_film_setup.colab_env()
        self.assertNotIn("OPENAI_API_KEY", env)
        self.assertNotIn("HYBRID_COLAB_HOMES", env)
        self.assertEqual(env["HYBRID_CLOUD_SHARE"], "0.5")
        self.assertEqual(env["PYTHONUTF8"], "1")


class GroqPickHelperTests(unittest.TestCase):
    def test_upstream_helpers_resolve_through_the_groq_picker(self):
        import importlib
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            tools = Path(tmp)
            (tools / "breezyvoice_pick_local.py").write_text("def norm(s):\n    return s.upper()\n", encoding="utf-8")
            shutil.copy(Path(local_film_setup.__file__).parent / "groq_pick.py", tools / "breezyvoice_pick.py")
            sys.path.insert(0, tmp)
            importlib.invalidate_caches()
            try:
                picker = importlib.import_module("breezyvoice_pick")
                self.assertEqual(picker.norm("a"), "A")
                self.assertFalse(hasattr(picker, "not_in_upstream"))
                namespace = {}
                exec("from breezyvoice_pick import norm", namespace)
                self.assertEqual(namespace["norm"]("b"), "B")
            finally:
                sys.path.remove(tmp)
                sys.modules.pop("breezyvoice_pick", None)
                sys.modules.pop("breezyvoice_pick_local", None)


class CloneRouteTests(unittest.TestCase):
    """make --dry-run picks one clone engine per --profile character; confidential lines skip Breeze Blue."""

    def run_make(self, engines: dict, consent: bool = True, secret: bool = True) -> str:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            film = directory / "film"
            film.mkdir()
            (film / "film.json").write_text(json.dumps({"voice_mode": "fixed", "chars": {"C": {"name": "本人"}},
                                                        "shots": [{"id": "s1", "line": {"who": "C", "text": "機密測試"}}]}))
            profile = directory / "voices" / "P"
            profile.mkdir(parents=True)
            (profile / "breeze_voice.json").write_text(json.dumps(
                {"voice_id": "voc_x", "gender": "male", "local_clone_consent": consent}))
            (directory / "engines.json").write_text(json.dumps(engines))
            env = {"VOICE_REPLY_PROFILES_DIR": str(directory / "voices"),
                   "VOICE_REPLY_ENGINES_CONFIG": str(directory / "engines.json"), "VOICE_REPLY_CMD": "voice-reply"}
            argv = ["make", str(film), "--profile", "C=P", "--dry-run"] + (["--engine", "say"] if secret else [])
            out = io.StringIO()
            with patch.dict(film_voice_reply.os.environ, env), contextlib.redirect_stdout(out):
                self.assertEqual(film_voice_reply.main(argv), 0)
            return out.getvalue()

    def test_secret_clone_stops_when_ming_breezyvoice_voxcpm2_are_off(self):
        with self.assertRaisesRegex(SystemExit, "沒有打開 Ming、BreezyVoice、VoxCPM2.*機密台詞不走 Breeze"):
            self.run_make({"ming": {"enabled": False}, "breezyvoice": {"enabled": False}, "voxcpm2": {"enabled": False}})

    def test_secret_clone_takes_ming_then_breezyvoice_then_voxcpm2(self):
        on = {"enabled": True, "local": True}
        cases = (({"ming": on, "breezyvoice": on}, "Ming-3.0-TTS"),
                 ({"breezyvoice": on, "voxcpm2": {"enabled": True}}, "BreezyVoice"),
                 ({"voxcpm2": {"enabled": True}}, "VoxCPM2"))
        for engines, name in cases:
            with self.subTest(name=name):
                out = self.run_make(engines)
                self.assertIn(f"C 用 P 的克隆聲音，{name}", out)
                self.assertIn("機密台詞，不走 Breeze", out)
                self.assertNotIn("Breeze Blue", out)

    def test_secret_clone_skips_gpu_runner_not_marked_local(self):
        out = self.run_make({"ming": {"enabled": True}, "voxcpm2": {"enabled": True}})
        self.assertIn("C 用 P 的克隆聲音，VoxCPM2", out)

    def test_secret_clone_needs_local_consent(self):
        with self.assertRaisesRegex(SystemExit, "沒有 local_clone_consent.*機密台詞不走 Breeze"):
            self.run_make({"ming": {"enabled": True}}, consent=False)

    def test_ordinary_clone_still_uses_breeze_when_all_off(self):
        self.assertIn("C 用 P 的克隆聲音，Breeze Blue", self.run_make({}, secret=False))

    def synth(self, printed_profile: str):
        import subprocess as sp
        with tempfile.TemporaryDirectory() as temporary:
            raw = Path(temporary) / "raw.wav"
            text = Path(temporary) / "t.txt"
            text.write_text("台詞", encoding="utf-8")

            def fake_run(cmd, **_kwargs):
                raw.write_bytes(b"RIFF")
                return sp.CompletedProcess(cmd, 0, f"mode=breeze-file profile={printed_profile} model=m output={raw}\n", "")

            c = {"profile": "P", "engine": "breeze", "gender": "male"}
            with patch.object(film_voice_reply.subprocess, "run", fake_run):
                return film_voice_reply.synth_clone(["voice-reply"], c, text, raw)

    def test_breeze_clone_success_is_checked_by_profile_name(self):
        self.assertEqual(self.synth("P")[:3], ("breeze-file", "breeze", "P"))

    def test_breeze_clone_with_another_profile_stops(self):
        with self.assertRaisesRegex(SystemExit, "念的不是 profile P 的聲音"):
            self.synth("Q")


class ElevenLabsAskTests(unittest.TestCase):
    def test_exit_3_stops_the_film_instead_of_moving_on(self):
        import subprocess as sp
        with tempfile.TemporaryDirectory() as temporary:
            text = Path(temporary) / "t.txt"
            text.write_text("台詞", encoding="utf-8")
            done = sp.CompletedProcess(["voice-reply"], 3, "", "stop=elevenlabs-ask gender=female\n")
            err = io.StringIO()
            with patch.object(film_voice_reply.subprocess, "run", return_value=done), \
                    contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as stop:
                film_voice_reply.synth(["voice-reply"], "auto", "female", {}, text, Path(temporary) / "raw.wav")
            self.assertEqual(stop.exception.code, 3)
            self.assertIn("走到 ElevenLabs，要先問使用者", err.getvalue())


class EngineOrderTests(unittest.TestCase):
    def test_film_order_matches_voice_reply_narration_order(self):
        """film_voice_reply keeps its own ENGINES list; it must follow voice-reply's narration order."""
        import importlib.util
        script = Path(__file__).resolve().parents[2] / "voice-reply" / "scripts" / "voice_reply.py"
        spec = importlib.util.spec_from_file_location("voice_reply_for_order", script)
        vr = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(vr)
        auto = [e for e in film_voice_reply.ENGINES if e != "drama3"]   # drama3 is named-only
        self.assertEqual(auto, [*vr.NARRATION_ORDER, "edge", "say"])


if __name__ == "__main__":
    unittest.main()
