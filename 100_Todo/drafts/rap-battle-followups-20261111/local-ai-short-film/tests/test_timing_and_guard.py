import ast
import contextlib
import hashlib
import io
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import film_voice_reply
import local_film_setup


class ColabFilmOutcomeTests(unittest.TestCase):
    def run_film(self, lines, log, code=0, pending_before=False, prepared="ready"):
        class FakeProcess:
            stdout = iter(lines)

            def wait(self):
                return code

        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            (folder / "out").mkdir()
            home = folder / "home"
            pending = local_film_setup.film_pending_file(home, folder, folder)
            if pending_before:
                pending.parent.mkdir(parents=True)
                pending.write_text("earlier", encoding="utf-8")
            screen = io.StringIO()
            with patch.object(local_film_setup.subprocess, "Popen", return_value=FakeProcess()) as popen, \
                    patch.object(local_film_setup, "keep_awake"), \
                    patch.object(local_film_setup, "prepare_film_log", return_value=prepared), \
                    patch.object(local_film_setup, "colab_env", return_value={}), \
                    patch.object(local_film_setup, "fetch_film_log", return_value=log) as fetch, \
                    patch.object(local_film_setup, "pull_film", return_value=5) as pull, \
                    contextlib.redirect_stdout(screen):
                result = local_film_setup.run_film("colab", ["x"], folder, None, "h3", folder, home)
            saved = folder / "out" / "film.log"
            self.pending_left = pending.is_file()
            self.pending_info = json.loads(pending.read_text(encoding="utf-8")) if self.pending_left and not pending_before else None
            self.started = popen.called
            self.pull_call = pull.call_args
            return result, screen.getvalue(), saved.read_text(encoding="utf-8") if saved.exists() else None, fetch.called, pull.called

    def test_failed_stage_returns_nonzero_and_shows_the_reason(self):
        result, screen, saved, _, _ = self.run_film(["    FILM_EXIT 1\n", "[film] done\n"], "鏡頭時間反掉：L06\nFILM_EXIT 1\n")
        self.assertEqual(result, 1)
        self.assertIn("鏡頭時間反掉：L06", screen)
        self.assertIn("鏡頭時間反掉", saved)

    def test_clean_run_keeps_upstream_code_and_saves_the_log(self):
        result, _, saved, _, pulled = self.run_film(["    FILM_EXIT 0\n"], "⚠ 兩首 BPM 不同\nFILM_EXIT 0\n")
        self.assertEqual(result, 0)
        self.assertIn("BPM", saved)
        self.assertFalse(pulled)

    def test_shots_that_were_not_made_stop_the_run(self):
        result, screen, _, _, _ = self.run_film(["    FILM_EXIT 0\n"], "失敗： ['L06']（看 out/h3/<鏡>/run_err.txt）\nFILM_EXIT 0\n")
        self.assertEqual(result, 1)
        self.assertIn("L06", screen)

    def test_failure_is_reported_even_without_the_log(self):
        result, screen, saved, _, _ = self.run_film(["    FILM_EXIT 3\n"], None)
        self.assertEqual(result, 1)
        self.assertIn("抓不到", screen)
        self.assertIsNone(saved)

    def test_clean_exit_without_the_log_still_stops(self):
        result, screen, _, _, _ = self.run_film(["    FILM_EXIT 0\n"], None)
        self.assertEqual(result, 1)
        self.assertIn("人工看過 out/", screen)

    def test_upstream_giving_up_hands_over_to_pull_instead_of_a_rerun(self):
        cases = (["    Traceback (most recent call last):\n", "VM 上失敗了，看上面的訊息（完整記錄在 VM 的 /content/film.log）\n"],
                 ["等太久（120 分鐘）還沒完成：/content/film.log\n"],
                 ["    FILM_EXIT 0\n", "下載失敗：/content/film_out.zip\n"])
        for lines in cases:
            with self.subTest(lines=lines[-1]):
                result, screen, _, _, pulled = self.run_film(lines, "x\nFILM_EXIT 0\n", code=1)
                self.assertTrue(pulled)
                self.assertEqual(result, 5)
                self.assertIn("沒有把 out/ 帶回本機", screen)

    def test_upstream_time_limit_means_one_more_look(self):
        self.run_film(["等太久（120 分鐘）還沒完成：/content/film.log\n"], None, code=1)
        self.assertEqual(self.pull_call.kwargs, {"minutes": 1, "expect_run": True})
        self.run_film(["VM 上失敗了，看上面的訊息\n"], None, code=1)
        self.assertEqual(self.pull_call.kwargs, {"minutes": 120, "expect_run": True})

    def test_stand_in_shots_stop_the_run(self):
        result, screen, _, _, _ = self.run_film(["    FILM_EXIT 0\n"], "⚠ 這 2 鏡還沒有 H3，用首幀／鏡號代替：L06 L07\nFILM_EXIT 0\n")
        self.assertEqual(result, 1)
        self.assertIn("L06 L07", screen)

    def test_run_stopped_before_the_stages_keeps_upstream_code(self):
        result, _, _, fetched, pulled = self.run_film(["--env 格式要 KEY=VALUE（不能有引號）：x\n"], "x", code=7)
        self.assertEqual(result, 7)
        self.assertFalse(fetched)
        self.assertFalse(pulled)
        self.assertFalse(self.pending_left)

    def test_upload_leaves_a_mark_until_out_is_back(self):
        upload = "[film] 上傳 pipeline/x（1.0 MB；VM 上已有的 0 個檔跳過）…\n"
        self.run_film([upload, "    FILM_EXIT 0\n"], "FILM_EXIT 0\n")
        self.assertFalse(self.pending_left)
        _, screen, _, _, _ = self.run_film([upload, "Colab 機器已經不在了（閒置約 20 分鐘會被收回）。重新執行 start。\n"], None, code=1)
        self.assertTrue(self.pending_left)
        self.assertIn("colab pull", screen)
        self.assertIn("out/ 沒有同步回本機", screen)
        self.assertEqual(self.pending_info["session"], "h3")
        self.assertEqual(self.pending_info["film"], ".")
        self.run_film([upload, "上傳失敗：/tmp/film.zip\n"], None, code=1)
        self.assertFalse(self.pending_left)
        self.run_film(["--env 格式要 KEY=VALUE（不能有引號）：x\n"], None, code=1, pending_before=True)
        self.assertTrue(self.pending_left)

    def test_film_does_not_start_unless_the_machine_is_free(self):
        for state, words in (("running", "沒跑完"), ("gone", "機器不在"), ("unreachable", "連不上")):
            with self.subTest(state=state):
                result, screen, _, fetched, pulled = self.run_film(["    FILM_EXIT 0\n"], "FILM_EXIT 0\n", prepared=state)
                self.assertEqual(result, 2)
                self.assertIn(words, screen)
                self.assertFalse(self.started)
                self.assertFalse(fetched or pulled)

    def test_preparing_the_log_reads_each_answer(self):
        for answer, expected in ((None, "unreachable"), ("", "gone"), ("RUNNING\n", "running"), ("READY\n", "ready")):
            with self.subTest(answer=answer), patch.object(local_film_setup, "colab_exec", return_value=answer) as run:
                self.assertEqual(local_film_setup.prepare_film_log("colab", "h3"), expected)
            self.assertIn("film.prev.log", run.call_args[0][2])

    def test_stop_waits_for_films_on_that_machine(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary)
            self.assertIsNone(local_film_setup.stop_pending_error(home, "h3"))
            (home / "film-pending").mkdir()
            (home / "film-pending" / "pipeline__x.json").write_text(json.dumps({"session": "a", "film": "pipeline/x"}), encoding="utf-8")
            self.assertIsNone(local_film_setup.stop_pending_error(home, "h3"))
            self.assertIn("colab --name a pull pipeline/x", local_film_setup.stop_pending_error(home, "a"))
            (home / "film-pending" / "pipeline__y.json").write_text("not json", encoding="utf-8")
            self.assertIn("pipeline__y.json", local_film_setup.stop_pending_error(home, "h3"))

    def test_new_film_waits_for_the_last_one_to_come_back(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            film = repo / "pipeline" / "x"
            film.mkdir(parents=True)
            home = repo / "home"
            self.assertIsNone(local_film_setup.film_pending_error(home, repo, film))
            pending = local_film_setup.film_pending_file(home, repo, film)
            pending.parent.mkdir(parents=True)
            pending.write_text("session h3", encoding="utf-8")
            self.assertIn("colab pull pipeline/x", local_film_setup.film_pending_error(home, repo, film))


class ColabPullTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.repo = Path(temporary.name) / "copy"
        self.film = self.repo / "pipeline" / "x"
        (self.film / "out" / "h3" / "L06").mkdir(parents=True)
        (self.film / "out" / "h3" / "L06" / "clip.mp4").write_bytes(b"old")
        self.home = Path(temporary.name) / "home"
        self.pending = local_film_setup.film_pending_file(self.home, self.repo, self.film)

    def pull(self, state, log, synced=True, session="h3", **options):
        self.pending.parent.mkdir(parents=True, exist_ok=True)
        self.pending.write_text("session h3", encoding="utf-8")
        with patch.object(local_film_setup, "wait_for_film_end", return_value=(state, log)), \
                patch.object(local_film_setup, "sync_film_out", return_value=synced) as sync, \
                patch.object(local_film_setup, "keep_awake"), \
                contextlib.redirect_stdout(io.StringIO()) as screen:
            code = local_film_setup.pull_film("colab", session, self.repo, self.film, self.home, **options)
        saved = self.film / "out" / "film.log"
        return code, screen.getvalue(), sync.called, saved.read_text(encoding="utf-8") if saved.exists() else None

    def test_finished_run_comes_back_and_is_judged(self):
        code, screen, synced, saved = self.pull("ended", "ok\nFILM_EXIT 0\n")
        self.assertEqual(code, 0)
        self.assertTrue(synced)
        self.assertIn("已同步回", screen)
        self.assertIn("FILM_EXIT 0", saved)
        self.assertFalse(self.pending.is_file())
        code, screen, _, _ = self.pull("ended", "h3 error\nFILM_EXIT 1\n")
        self.assertEqual(code, 1)
        self.assertIn("h3 error", screen)

    def test_failed_download_says_pull_again_not_film(self):
        code, screen, _, _ = self.pull("ended", "FILM_EXIT 0\n", synced=False, session="a")
        self.assertEqual(code, 1)
        self.assertIn("不要重跑 film", screen)
        self.assertIn("colab --name a pull pipeline/x", screen)
        self.assertTrue(self.pending.is_file())

    def test_unfinished_run_is_not_synced(self):
        code, screen, synced, saved = self.pull("timeout", "still going\n")
        self.assertEqual(code, 1)
        self.assertFalse(synced)
        self.assertIn("colab pull pipeline/x", screen)
        self.assertIn("閒置約 20 分鐘", screen)
        self.assertIn("扣單元", screen)
        self.assertIn("film-pending/", screen)
        self.assertIn("still going", saved)
        self.assertTrue(self.pending.is_file())
        code, screen, synced, _ = self.pull("unreachable", None)
        self.assertEqual(code, 1)
        self.assertFalse(synced)
        self.assertIn("colab status", screen)
        self.assertTrue(self.pending.is_file())

    def test_machine_gone_or_without_a_log(self):
        code, screen, synced, _ = self.pull("gone", None)
        self.assertEqual(code, 1)
        self.assertFalse(synced)
        self.assertIn("已經不在", screen)
        self.assertFalse(self.pending.is_file())
        code, screen, synced, _ = self.pull("none", None)
        self.assertEqual(code, 0)
        self.assertFalse(synced)
        self.assertFalse(self.pending.is_file())
        self.assertIn("已經沒了", screen)
        code, screen, synced, _ = self.pull("none", None, expect_run=True)
        self.assertEqual(code, 1)
        self.assertIn("開跑那一步沒成功", screen)
        self.assertIn("out/ 沒有同步回本機", screen)

    def test_waiting_retries_failed_reads_and_stops_at_the_end_marker(self):
        reads = [("ok", "running\n"), ("unreachable", None), ("ok", "running\nFILM_EXIT 0\n")]
        with patch.object(local_film_setup.time, "sleep") as sleep, \
                patch.object(local_film_setup, "read_film_log", side_effect=reads):
            self.assertEqual(local_film_setup.wait_for_film_end("colab", "h3"), ("ended", "running\nFILM_EXIT 0\n"))
        self.assertEqual(sleep.call_count, 2)
        with patch.object(local_film_setup.time, "sleep"), \
                patch.object(local_film_setup, "read_film_log", return_value=("unreachable", None)) as read:
            self.assertEqual(local_film_setup.wait_for_film_end("colab", "h3", minutes=3), ("timeout", None))
        self.assertEqual(read.call_count, 3)
        with patch.object(local_film_setup.time, "sleep"), \
                patch.object(local_film_setup, "read_film_log", return_value=("unreachable", None)) as read:
            self.assertEqual(local_film_setup.wait_for_film_end("colab", "h3"), ("unreachable", None))
        self.assertEqual(read.call_count, 5)
        reads = [("ok", "running\n")] + [("unreachable", None)] * 8 + [("ok", "running\nFILM_EXIT 0\n")]
        with patch.object(local_film_setup.time, "sleep"), patch.object(local_film_setup, "read_film_log", side_effect=reads):
            self.assertEqual(local_film_setup.wait_for_film_end("colab", "h3")[0], "ended")
        with patch.object(local_film_setup.time, "sleep"), \
                patch.object(local_film_setup, "read_film_log", side_effect=[("ok", "running\n"), ("gone", None)]):
            self.assertEqual(local_film_setup.wait_for_film_end("colab", "h3"), ("gone", "running\n"))

    def test_log_reader_tells_the_states_apart(self):
        for answer, expected in ((None, ("unreachable", None)), ("", ("gone", None)), ("-\n\n", ("none", None)),
                                 ("|\nline\nFILM_EXIT 0\n", ("ok", "line\nFILM_EXIT 0\n")), ("|\n\n", ("ok", ""))):
            with self.subTest(answer=answer), patch.object(local_film_setup, "colab_exec", return_value=answer):
                self.assertEqual(local_film_setup.read_film_log("colab", "h3"), expected)

    def test_sync_unpacks_the_downloaded_out_over_the_local_one(self):
        def download(cmd, **kwargs):
            with zipfile.ZipFile(cmd[-1], "w") as archive:
                archive.writestr("h3/L06/clip.mp4", b"new")
            return SimpleNamespace(stdout="Downloaded", stderr="")

        with patch.object(local_film_setup, "colab_exec", return_value="OK"), \
                patch.object(local_film_setup, "colab_env", return_value={}), \
                patch.object(local_film_setup.subprocess, "run", side_effect=download) as run:
            self.assertTrue(local_film_setup.sync_film_out("colab", "h3", self.repo, self.film))
        self.assertEqual((self.film / "out" / "h3" / "L06" / "clip.mp4").read_bytes(), b"new")
        self.assertEqual(run.call_args[0][0][:5], ["colab", "download", "-s", "h3", "/content/film_out.zip"])

    def test_sync_reports_failure_without_touching_local_files(self):
        with patch.object(local_film_setup, "colab_exec", return_value="NONE"), \
                patch.object(local_film_setup.subprocess, "run") as run:
            self.assertFalse(local_film_setup.sync_film_out("colab", "h3", self.repo, self.film))
        self.assertFalse(run.called)
        with patch.object(local_film_setup, "colab_exec", return_value="OK"), \
                patch.object(local_film_setup, "colab_env", return_value={}), \
                patch.object(local_film_setup.time, "sleep"), \
                patch.object(local_film_setup.subprocess, "run", return_value=SimpleNamespace(stdout="Error", stderr="")) as run:
            self.assertFalse(local_film_setup.sync_film_out("colab", "h3", self.repo, self.film))
        self.assertEqual(run.call_count, 3)
        self.assertEqual((self.film / "out" / "h3" / "L06" / "clip.mp4").read_bytes(), b"old")

    def test_pull_command_uses_the_machine_the_interrupted_film_recorded(self):
        self.pending.parent.mkdir(parents=True, exist_ok=True)
        self.pending.write_text(json.dumps({"session": "x", "film": "pipeline/x"}), encoding="utf-8")
        with patch.object(local_film_setup, "pull_film", return_value=0) as pull, contextlib.redirect_stdout(io.StringIO()) as screen:
            self.assertEqual(local_film_setup.cmd_colab_pull(self.home, self.repo, ["pull", "pipeline/x"], 0, "colab"), 0)
            self.assertEqual(pull.call_args[0][1], "x")
            self.assertEqual(local_film_setup.cmd_colab_pull(self.home, self.repo, ["--name", "x", "pull", "pipeline/x"], 2, "colab"), 0)
            self.assertEqual(local_film_setup.cmd_colab_pull(self.home, self.repo, ["--name", "h3", "pull", "pipeline/x"], 2, "colab"), 2)
        self.assertEqual(pull.call_count, 2)
        self.assertIn("session x", screen.getvalue())

    def test_pull_command_counts_the_time_already_spent(self):
        self.pending.parent.mkdir(parents=True, exist_ok=True)
        started = (local_film_setup.dt.datetime.now() - local_film_setup.dt.timedelta(minutes=50)).strftime("%Y-%m-%d %H:%M")
        self.pending.write_text(json.dumps({"session": "h3", "film": "pipeline/x", "started": started}), encoding="utf-8")
        with patch.object(local_film_setup, "pull_film", return_value=0) as pull, contextlib.redirect_stdout(io.StringIO()):
            local_film_setup.cmd_colab_pull(self.home, self.repo, ["pull", "pipeline/x"], 0, "colab")
        self.assertIn(pull.call_args.kwargs["minutes"], (69, 70, 71))
        self.pending.write_text(json.dumps({"session": "h3", "started": "2026-01-01 00:00"}), encoding="utf-8")
        with patch.object(local_film_setup, "pull_film", return_value=0) as pull, contextlib.redirect_stdout(io.StringIO()) as screen:
            local_film_setup.cmd_colab_pull(self.home, self.repo, ["pull", "pipeline/x"], 0, "colab")
        self.assertEqual(pull.call_args.kwargs["minutes"], 1)
        self.assertIn("超過 2 小時", screen.getvalue())

    def test_pull_wait_is_how_the_user_keeps_waiting(self):
        self.pending.parent.mkdir(parents=True, exist_ok=True)
        self.pending.write_text(json.dumps({"session": "h3", "started": "2026-01-01 00:00"}), encoding="utf-8")
        with patch.object(local_film_setup, "pull_film", return_value=0) as pull, contextlib.redirect_stdout(io.StringIO()) as screen:
            for rest, code, minutes in ((["pull", "pipeline/x", "--wait", "30"], 0, 30), (["pull", "--wait=45", "pipeline/x"], 0, 45)):
                self.assertEqual(local_film_setup.cmd_colab_pull(self.home, self.repo, rest, 0, "colab"), code)
                self.assertEqual(pull.call_args.kwargs["minutes"], minutes)
            calls = pull.call_count
            for rest in (["pull", "pipeline/x", "--wait", "500"], ["pull", "pipeline/x", "--wait", "abc"], ["pull", "pipeline/x", "--wait"]):
                self.assertEqual(local_film_setup.cmd_colab_pull(self.home, self.repo, rest, 0, "colab"), 2)
            self.assertEqual(pull.call_count, calls)
        self.assertIn("--wait", screen.getvalue())

    def test_command_hints_name_this_script(self):
        self.assertTrue(local_film_setup.pull_command("h3", "pipeline/x").startswith("local_film_setup.py colab "))

    def test_pull_command_checks_the_folder_and_follows_the_session_name(self):
        (self.repo / "pipeline" / "a b").mkdir()
        with patch.object(local_film_setup, "pull_film", return_value=0) as pull, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(local_film_setup.cmd_colab_pull(self.home, self.repo, ["pull"], 0, "colab"), 2)
            self.assertEqual(local_film_setup.cmd_colab_pull(self.home, self.repo, ["pull", "pipeline/a b"], 0, "colab"), 2)
            self.assertEqual(local_film_setup.cmd_colab_pull(self.home, self.repo, ["pull", "pipeline/nope"], 0, "colab"), 2)
            self.assertFalse(pull.called)
            self.assertEqual(local_film_setup.cmd_colab_pull(self.home, self.repo, ["--name", "a", "pull", "pipeline/x"], 2, "colab"), 0)
        self.assertEqual(pull.call_args[0][1], "a")


class ColabSetupWaitTests(unittest.TestCase):
    def test_job_state_reads_each_answer(self):
        def job(**info):
            return json.dumps({"full": {"busy": False, "done": False, "tail": "", "fails": [], **info}})
        cases = ((None, "unreachable"), ("", "gone"), (job(busy=True, tail="x"), "running"),
                 (job(done=True, tail="FULL_DONE"), "done"), (job(), "idle"), ("not json", "unreachable"))
        for answer, expected in cases:
            with self.subTest(answer=answer), patch.object(local_film_setup, "colab_exec", return_value=answer) as run:
                self.assertEqual(local_film_setup.vm_job_state("colab", "h3", "full")[0], expected)
            self.assertIn("install_full.sh", run.call_args[0][2])
        with patch.object(local_film_setup, "colab_exec", return_value=job(done=True, fails=["[full] yue FAILED"])):
            self.assertEqual(local_film_setup.vm_job_state("colab", "h3", "full")[2], ["[full] yue FAILED"])

    def test_the_cli_words_for_a_machine_that_is_gone(self):
        for words in ("[colab] Session 'h3' not found.", "[colab] Session 'h3' appears to be lost (404/401). Cleaning up.", "Session not found"):
            with self.subTest(words=words), patch.object(local_film_setup, "colab_env", return_value={}), \
                    patch.object(local_film_setup.subprocess, "run", return_value=SimpleNamespace(stdout="", stderr=words)):
                self.assertEqual(local_film_setup.colab_exec("colab", "h3", "print(1)", "MARK"), "")

    def wait(self, states, job="full", minutes=60):
        with patch.object(local_film_setup.time, "sleep"), \
                patch.object(local_film_setup, "vm_job_state", side_effect=states) as state, \
                patch.object(local_film_setup, "colab_exec", return_value="OK") as run, \
                contextlib.redirect_stdout(io.StringIO()) as screen:
            code = local_film_setup.wait_for_setup("colab", "h3", job, "start" if job != "smoke" else "smoke", minutes)
        self.exec_calls = [call[0][2] for call in run.call_args_list]
        return code, screen.getvalue(), state.call_count

    def test_waits_for_the_earlier_install_instead_of_a_second_copy(self):
        code, screen, calls = self.wait([("running", "[full] a", []), ("unreachable", "", []), ("done", "[full] b\nFULL_DONE", [])])
        self.assertEqual((code, calls), (0, 3))
        self.assertIn("可以沿用", screen)
        self.assertTrue(any("SETUP_DONE" in code_sent for code_sent in self.exec_calls))
        code, screen, _ = self.wait([("running", "", []), ("idle", "[full] pip error", [])])
        self.assertEqual(code, 1)
        self.assertIn("pip error", screen)
        code, screen, calls = self.wait([("running", "", [])] * 3, minutes=3)
        self.assertEqual((code, calls), (1, 3))
        self.assertIn("卡住", screen)
        code, screen, _ = self.wait([("gone", "", [])])
        self.assertEqual(code, 1)

    def test_a_finished_install_with_failed_steps_is_not_reused(self):
        code, screen, _ = self.wait([("done", "FULL_DONE", ["[full] YuE2 download FAILED"])])
        self.assertEqual(code, 1)
        self.assertIn("YuE2 download FAILED", screen)
        self.assertFalse(any("SETUP_DONE" in code_sent for code_sent in self.exec_calls))

    def test_smoke_result_comes_from_the_log(self):
        code, screen, _ = self.wait([("running", "", []), ("done", "OK tts\nOK h3\nALL OK\nWatch setup/smoke_out", [])], job="smoke")
        self.assertEqual(code, 0)
        self.assertIn("OK h3", screen)
        code, screen, _ = self.wait([("idle", "OK tts\nFAIL h3 boom\nFAILED: ['h3']", ["FAILED: ['h3']"])], job="smoke")
        self.assertEqual(code, 1)
        self.assertIn("FAIL h3", screen)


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
            for stages in (["audio", "h3", "specs"], ["frames", "chars"], ["srt", "cut"], ["yue", "songtext"]):
                with self.subTest(stages=stages):
                    self.assertIn("順序", guard(directory, ["film", str(directory), *stages], 0))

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
            self.assertIn("DJ_TTS", guard(directory, ["film", str(directory), "dj"], 0))
            self.assertIsNone(guard(directory, ["film", "--env", "DJ_TTS=breezyvoice", str(directory), "dj"], 0))
            (directory / "out" / "voice" / "bv" / "dj_open.wav").unlink()
            (directory / "out" / "bv.json").write_text("{}", encoding="utf-8")
            for stages in (["dj"], ["dj", "audio"], ["audio", "specs", "h3"]):
                with self.subTest(stages=stages):
                    self.assertIn("DJ_TTS", guard(directory, ["film", str(directory), *stages], 0))
            self.assertIsNone(guard(directory, ["film", str(directory), "chars", "scenes", "frames"], 0))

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
                for env in (["--env", "ALLOW_REVIEW=1"], []):
                    with self.subTest(env=env):
                        if not env:
                            local_film_setup.os.environ["ALLOW_REVIEW"] = "1"
                        self.assertIn("單獨跑 dj", guard(directory, ["film", *env, str(directory), "dj"], 0))
                        self.assertIn("單獨跑 dj", guard(directory, ["film", *env, str(directory), "dj", "audio"], 0))
                local_film_setup.os.environ.pop("ALLOW_REVIEW", None)
                (ming / "dj_open.wav").unlink()
                self.assertIsNone(guard(directory, ["film", str(directory), "dj", "audio"], 0))

    def test_battle_h3_lists_shots_once_some_are_made(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "battle.json").write_text("{}", encoding="utf-8")
            guard = local_film_setup.film_voice_guard
            with patch.dict(local_film_setup.os.environ, {}, clear=False):
                local_film_setup.os.environ.pop("ONLY", None)
                self.assertIsNone(guard(directory, ["film", str(directory), "specs", "h3"], 0))
                for name in ("L01", "L02"):
                    (directory / "out" / "h3" / name).mkdir(parents=True)
                    (directory / "out" / "h3" / name / "spec.json").write_text("{}", encoding="utf-8")
                (directory / "out" / "h3" / "L01" / "clip.mp4").write_bytes(b"x")
                why = guard(directory, ["film", str(directory), "specs", "h3"], 0)
                self.assertIn("ONLY", why)
                self.assertIn("L02", why)
                self.assertIsNone(guard(directory, ["film", "--env", "ONLY=L02", str(directory), "specs", "h3"], 0))
                why = guard(directory, ["film", "--env", "ONLY=L01 L02", str(directory), "specs", "h3"], 0)
                self.assertIn("out/h3/L01/clip.mp4", why)
                self.assertNotIn("out/h3/L02", why)
                self.assertIsNone(guard(directory, ["film", str(directory), "specs"], 0))
                local_film_setup.os.environ["ONLY"] = "L02"
                self.assertIsNone(guard(directory, ["film", str(directory), "specs", "h3"], 0))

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
