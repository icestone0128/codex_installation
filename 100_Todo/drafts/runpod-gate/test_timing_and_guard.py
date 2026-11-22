import argparse
import ast
import contextlib
import hashlib
import io
import json
import re
import shutil
import sys
import tempfile
import threading
import unittest
import zipfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import film_voice_reply
import local_film_setup


class ColabFilmOutcomeTests(unittest.TestCase):
    def run_film(self, lines, log, code=0, pending_before=False, prepared="ready", session="h3"):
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
                result = local_film_setup.run_film("colab", ["x"], folder, None, session, folder, home)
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

    def test_follow_up_wait_counts_the_time_since_the_upload(self):
        clock = [0.0, 50 * 60.0]
        with patch.object(local_film_setup.time, "monotonic", side_effect=lambda: clock.pop(0) if len(clock) > 1 else clock[0]):
            self.run_film(["[film] 上傳 pipeline/x（1.0 MB；VM 上已有的 0 個檔跳過）…\n", "VM 上失敗了，看上面的訊息\n"], None, code=1)
        self.assertEqual(self.pull_call.kwargs, {"minutes": 70, "expect_run": True})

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
            other = repo / "pipeline" / "y"
            other.mkdir()
            pending.write_text(json.dumps({"session": "h3", "film": "pipeline/x"}), encoding="utf-8")
            self.assertIn("pipeline/x 還沒把 out/ 拿回本機", local_film_setup.film_pending_error(home, repo, other, "h3"))
            self.assertIsNone(local_film_setup.film_pending_error(home, repo, other, "a"))


    def test_running_film_hint_names_the_machine(self):
        result, screen, *_ = self.run_film([], "", prepared="running", session="x")
        self.assertEqual(result, 2)
        self.assertFalse(self.started)
        self.assertIn("local_film_setup.py colab --name x pull <那支片的資料夾>", screen)
        self.assertNotRegex(screen, r"local_film_setup\.py colab (start|stop|pull|batch-pull|forget)")

    def test_interrupted_upload_hint_names_the_machine(self):
        _, screen, *_ = self.run_film(["[colab] stopped\n"], "", code=1, pending_before=True, session="x")
        self.assertIn("local_film_setup.py colab --name x pull ", screen)
        self.assertNotRegex(screen, r"local_film_setup\.py colab (start|stop|pull|batch-pull|forget)")


    def test_battle_film_pushes_changed_voice_files_first(self):
        class FakeProcess:
            stdout = iter([])

            def wait(self):
                return 0

        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            (folder / "battle.json").write_text("{}", encoding="utf-8")
            calls, pushed = [], True
            with patch.object(local_film_setup, "prepare_film_log", return_value="ready"), \
                    patch.object(local_film_setup, "push_voice_edits", side_effect=lambda *a: calls.append("push") or pushed), \
                    patch.object(local_film_setup.subprocess, "Popen", side_effect=lambda *a, **k: calls.append("film") or FakeProcess()), \
                    patch.object(local_film_setup, "keep_awake"), patch.object(local_film_setup, "colab_env", return_value={}), \
                    patch.object(local_film_setup, "fetch_film_log", return_value=""), \
                    contextlib.redirect_stdout(io.StringIO()):
                local_film_setup.run_film("colab", ["x"], folder, None, "h3", folder, folder / "home")
                self.assertEqual(calls, ["push", "film"])
                calls, pushed = [], False  # could not compare with the VM: no film
                self.assertEqual(local_film_setup.run_film("colab", ["x"], folder, None, "h3", folder, folder / "home"), 2)
                self.assertEqual(calls, ["push"])

    def test_push_removes_only_vm_copies_that_differ(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary) / "copy"
            ming = repo / "pipeline" / "b" / "out" / "voice" / "ming"
            (ming / "cand").mkdir(parents=True)
            vm_ming = Path(temporary) / "vm" / "out" / "voice" / "ming"
            vm_ming.mkdir(parents=True)
            same_length = {  # name: (here, on the VM)
                "dj_align.json": ('{"open": [["新", 0.1, 0.4]]}', '{"open": [["舊", 0.5, 0.9]]}'),
                "dj_align_orig.json": ('{"open": [["新", 0.1, 0.4]]}', '{"open": [["新", 0.1, 0.4]]}'),
                "dj_verdict.wav": ("pause after 下毒", "pause after 是誰"),  # a pause moved to another word
            }
            for name, (here, there) in same_length.items():
                (ming / name).write_text(here, encoding="utf-8")
                (vm_ming / name).write_text(there, encoding="utf-8")
            (ming / "cand" / "dj_open_s1.wav").write_text("only here", encoding="utf-8")
            (vm_ming / "dj_verdict_orig.wav").write_text("moved aside here", encoding="utf-8")  # dj_redo.py set it aside
            (vm_ming / "cand_trunc").mkdir()
            (vm_ming / "cand_trunc" / "dj_verdict_s5.wav").write_text("moved aside here", encoding="utf-8")
            (vm_ming / "cand").mkdir()
            for where in (ming, vm_ming):
                (where / "cand" / "dj_end_s1.wav").write_text("same on both", encoding="utf-8")

            def run_on_vm(cli, session, code, marker, tries=3):
                code = code.replace(json.dumps("/content/repo/pipeline/b"), json.dumps(str(vm_ming.parents[2])))
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    exec(code, {})
                return out.getvalue().split(marker, 1)[1]

            with patch.object(local_film_setup, "colab_exec", side_effect=run_on_vm), contextlib.redirect_stdout(io.StringIO()) as screen:
                local_film_setup.push_voice_edits("colab", "h3", repo, repo / "pipeline" / "b")
            self.assertFalse((vm_ming / "dj_align.json").exists())
            self.assertFalse((vm_ming / "dj_verdict.wav").exists())
            self.assertTrue((vm_ming / "dj_align_orig.json").exists())
            self.assertFalse((vm_ming / "dj_verdict_orig.wav").exists())
            self.assertFalse((vm_ming / "cand_trunc" / "dj_verdict_s5.wav").exists())
            self.assertTrue((vm_ming / "cand" / "dj_end_s1.wav").exists())
            self.assertIn("out/voice/ming/dj_verdict.wav", screen.getvalue())
            self.assertIn("out/voice/ming/cand_trunc/dj_verdict_s5.wav", screen.getvalue())
            with patch.object(local_film_setup, "colab_exec", return_value=""), contextlib.redirect_stdout(io.StringIO()) as screen:
                self.assertFalse(local_film_setup.push_voice_edits("colab", "h3", repo, repo / "pipeline" / "b"))
            self.assertIn("雲端機器不在", screen.getvalue())
            for answer in ("not json", "{}", "\n"):
                with self.subTest(answer=answer), patch.object(local_film_setup, "colab_exec", return_value=answer), \
                        contextlib.redirect_stdout(io.StringIO()) as screen:
                    self.assertFalse(local_film_setup.push_voice_edits("colab", "h3", repo, repo / "pipeline" / "b"))
                    self.assertIn("看不懂", screen.getvalue())
            with patch.object(local_film_setup, "colab_exec", return_value=None), contextlib.redirect_stdout(io.StringIO()) as screen:
                self.assertFalse(local_film_setup.push_voice_edits("colab", "h3", repo, repo / "pipeline" / "b"))
            self.assertIn("沒辦法比對", screen.getvalue())
            with patch.object(local_film_setup.Path, "read_bytes", side_effect=PermissionError("locked")), \
                    patch.object(local_film_setup, "colab_exec") as run, contextlib.redirect_stdout(io.StringIO()) as screen:
                self.assertFalse(local_film_setup.push_voice_edits("colab", "h3", repo, repo / "pipeline" / "b"))
            self.assertIn("讀不了這台", screen.getvalue())
            self.assertFalse(run.called)
            shutil.rmtree(ming.parents[1])
            with patch.object(local_film_setup, "colab_exec") as run:
                self.assertTrue(local_film_setup.push_voice_edits("colab", "h3", repo, repo / "pipeline" / "b"))
            self.assertFalse(run.called)  # no out/voice/ming here at all: nothing to compare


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

    def test_a_film_whose_shell_is_gone_is_dead_not_running(self):
        with patch.object(local_film_setup, "colab_exec", return_value="|!\npartial\n"):
            self.assertEqual(local_film_setup.read_film_log("colab", "h3"), ("dead", "partial\n"))
        with patch.object(local_film_setup, "colab_exec", return_value=None) as run:
            local_film_setup.read_film_log("colab", "h3")
        sent = run.call_args[0][2]
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            fake = root / "pgrep"
            fake.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
            fake.chmod(0o755)
            for log, mark in (("[stage] h3\n", "|!"), ("[stage] h3\nFILM_EXIT 0\n", "|\n")):
                (root / "film.log").write_text(log, encoding="utf-8")
                code = sent.replace("/content/", f"{root}/").replace("['pgrep'", f"[{str(fake)!r}")
                out = local_film_setup.subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True).stdout
                self.assertTrue(out.split(local_film_setup.FILM_LOG_MARK, 1)[1].startswith(mark), out)
        with patch.object(local_film_setup.time, "sleep"), \
                patch.object(local_film_setup, "read_film_log", side_effect=[("ok", "a"), ("dead", "a\nb")]):
            self.assertEqual(local_film_setup.wait_for_film_end("colab", "h3", minutes=5), ("dead", "a\nb"))

    def test_the_dead_run_log_is_not_replaced_by_the_synced_one(self):
        def sync(cli, session, repo, fd):
            (fd / "out" / "film.log").write_text("last run\nFILM_EXIT 0\n", encoding="utf-8")
            return True

        self.pending.parent.mkdir(parents=True, exist_ok=True)
        self.pending.write_text("session h3", encoding="utf-8")
        with patch.object(local_film_setup, "wait_for_film_end", return_value=("dead", "this run\n")), \
                patch.object(local_film_setup, "sync_film_out", side_effect=sync), patch.object(local_film_setup, "keep_awake"), \
                contextlib.redirect_stdout(io.StringIO()):
            local_film_setup.pull_film("colab", "h3", self.repo, self.film, self.home)
        self.assertEqual((self.film / "out" / "film.log").read_text(encoding="utf-8"), "this run\n")

    def test_a_run_that_never_started_says_the_machine_still_costs(self):
        code, screen, synced, _ = self.pull("none", None, expect_run=True)
        self.assertEqual(code, 1)
        self.assertFalse(synced)
        self.assertIn("照常扣單元", screen)
        self.assertIn("colab stop", screen)

    def test_hints_for_a_named_machine_carry_its_name(self):
        _, screen, _, _ = self.pull("dead", "x", session="x")
        self.assertIn("colab --name x forget", screen)
        self.assertIn("colab --name x stop", screen)
        self.assertNotIn("local_film_setup.py colab stop", screen)
        self.assertEqual(local_film_setup.colab_command("h3", "stop"), "local_film_setup.py colab stop")

    def test_pull_of_a_dead_run_brings_back_what_was_made(self):
        code, screen, synced, saved = self.pull("dead", "[stage] h3\n")
        self.assertEqual(code, 1)
        self.assertTrue(synced)
        self.assertIn("中途停了", screen)
        self.assertIn("照常扣單元", screen)
        self.assertIn("colab stop", screen)
        self.assertFalse(self.pending.exists())
        self.assertEqual(saved, "[stage] h3\n")
        code, screen, _, _ = self.pull("dead", "x", synced=False)
        self.assertEqual(code, 1)
        self.assertTrue(self.pending.exists())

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
            for rest in (["pull", "pipeline/x", "--wait", "500"], ["pull", "pipeline/x", "--wait", "abc"], ["pull", "pipeline/x", "--wait", "\u00b2"], ["pull", "pipeline/x", "--wait"]):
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


    def test_dead_film_forget_hint_can_be_run_as_printed(self):
        _, screen, _, _ = self.pull("dead", "x", session="x")
        self.assertIn("local_film_setup.py colab --name x forget pipeline/x out/h3/<鏡號>/clip.mp4", screen)
        self.assertNotRegex(screen, r"local_film_setup\.py colab (start|stop|pull|batch-pull|forget)")

    def test_session_names_are_quoted_for_the_terminal(self):
        command = local_film_setup.colab_command
        self.assertEqual(command("h3", "stop"), "local_film_setup.py colab stop")
        self.assertEqual(command("vm-2.a", "stop"), "local_film_setup.py colab --name vm-2.a stop")
        with patch.object(local_film_setup, "on_windows", return_value=False):
            self.assertEqual(command("my vm", "stop"), "local_film_setup.py colab --name 'my vm' stop")
            for name in ("my vm", "a;b", "it's", ""):
                with self.subTest(name=name):
                    self.assertEqual(local_film_setup.shlex.split(command(name, "status"))[2:4], ["--name", name])
        with patch.object(local_film_setup, "on_windows", return_value=True):
            self.assertEqual(command("my vm", "stop"), 'local_film_setup.py colab --name "my vm" stop')
            self.assertEqual(command("vm2", "stop"), "local_film_setup.py colab --name vm2 stop")


    def test_leading_dash_name_is_printed_as_one_option(self):
        printed = local_film_setup.colab_command("-x", "stop")
        self.assertEqual(printed, "local_film_setup.py colab --name=-x stop")
        words = local_film_setup.shlex.split(printed)[2:]
        self.assertEqual(local_film_setup.colab_session_name(words, local_film_setup.colab_subcommand(words)[0]), "-x")


    def test_windows_quotes_shell_characters(self):
        with patch.object(local_film_setup, "on_windows", return_value=True):
            for name in ("a&b", "x;rm", "a|b", "x>y", "C:\\R&D\\x", "my vm"):
                with self.subTest(name=name):
                    self.assertEqual(local_film_setup.shell_arg(name), f'"{name}"')
            self.assertEqual(local_film_setup.shell_arg('say "hi"'), local_film_setup.subprocess.list2cmdline(['say "hi"']))
            self.assertEqual(local_film_setup.shell_arg("vm-2"), "vm-2")
            self.assertEqual(local_film_setup.shell_arg("C:\\"), "C:\\")
            self.assertEqual(local_film_setup.shell_arg("C:\\my dir\\"), '"C:\\my dir\\\\"')


class ColabSessionGoneTests(unittest.TestCase):
    def test_the_cli_words_for_a_machine_that_is_gone(self):
        for words in ("[colab] Session 'h3' not found.", "[colab] Session 'h3' appears to be lost (404/401). Cleaning up.", "Session not found"):
            with self.subTest(words=words), patch.object(local_film_setup, "colab_env", return_value={}), \
                    patch.object(local_film_setup.subprocess, "run", return_value=SimpleNamespace(stdout="", stderr=words)):
                self.assertEqual(local_film_setup.colab_exec("colab", "h3", "print(1)", "MARK"), "")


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

    def test_running_film_leaves_both_copies_alone(self):
        code, screen = self.forget("RUNNING", "out/first/L06.png")
        self.assertEqual(code, 2)
        self.assertIn("film 在跑", screen)
        self.assertTrue((self.film / "out" / "first" / "L06.png").exists())

    def test_machine_that_is_gone_still_clears_the_local_copy(self):
        code, screen = self.forget("", "out/first/L06.png")
        self.assertEqual(code, 0)
        self.assertIn("找不到 session h3", screen)
        self.assertIn("--name", screen)
        self.assertFalse((self.film / "out" / "first" / "L06.png").exists())

    def test_session_name_follows_the_global_option(self):
        self.assertEqual(local_film_setup.colab_session_name(["--name", "a", "forget"], 2), "a")
        self.assertEqual(local_film_setup.colab_session_name(["--name=b", "film"], 1), "b")
        self.assertEqual(local_film_setup.colab_session_name(["film"], 0), "h3")


    def test_running_film_hint_names_the_machine(self):
        rest = ["--name", "x", "forget", "pipeline/x", "out/first/L06.png"]
        with patch.object(local_film_setup, "colab_exec", return_value="RUNNING") as run, \
                contextlib.redirect_stdout(io.StringIO()) as screen:
            self.assertEqual(local_film_setup.cmd_colab_forget(self.home, self.repo, rest, 2, "colab"), 2)
        self.assertEqual(run.call_args[0][1], "x")
        self.assertIn("local_film_setup.py colab --name x pull <那支片的資料夾>", screen.getvalue())
        self.assertNotRegex(screen.getvalue(), r"local_film_setup\.py colab (start|stop|pull|batch-pull|forget)")


class ColabSetupGuardTests(unittest.TestCase):
    def guard(self, first, sub, waits=(), accept=False, fetched=True, written="OK", session="h3"):
        with patch.object(local_film_setup, "vm_setup_state", return_value=first), \
                patch.object(local_film_setup, "wait_for_jobs", side_effect=list(waits)) as wait, \
                patch.object(local_film_setup, "colab_exec", return_value=written) as run, \
                patch.object(local_film_setup, "fetch_smoke_out", return_value=fetched) as fetch, \
                patch.object(local_film_setup, "keep_awake"), \
                contextlib.redirect_stdout(io.StringIO()) as screen:
            code = local_film_setup.setup_guard("colab", session, sub, Path("/copy"), accept)
        self.sent = [call[0][2] for call in run.call_args_list]
        self.waited = [call[0][2] for call in wait.call_args_list]
        self.fetched = fetch.called
        return code, screen.getvalue()

    def test_unreachable_stops_and_a_missing_machine_only_stops_smoke(self):
        code, screen = self.guard(("unreachable", {}), "start")
        self.assertEqual(code, 2)
        self.assertIn("start 沒有開始", screen)
        self.assertEqual(self.guard(("gone", {}), "smoke")[0], 2)
        for sub in ("start", "full-setup", "batch", "film"):
            self.assertIsNone(self.guard(("gone", {}), sub)[0])

    def test_waits_for_an_interrupted_install_instead_of_a_second_copy(self):
        code, screen = self.guard(("ok", {"full_busy": True}), "batch", waits=[("ok", {"full_done": True})])
        self.assertIsNone(code)
        self.assertEqual(self.waited, [("full", "h3")])
        self.assertIn("不再起第二份", screen)
        self.assertTrue(any("SETUP_DONE" in sent for sent in self.sent))
        code, _ = self.guard(("ok", {"h3_busy": True}), "start", waits=[("ok", {"setup_done": True})])
        self.assertIsNone(code)
        self.assertFalse(any("SETUP_DONE" in sent for sent in self.sent))
        for status, words in (("gone", "已經不在"), ("unreachable", "連不上"), ("timeout", "60 分鐘")):
            with self.subTest(status=status):
                code, screen = self.guard(("ok", {"full_busy": True}), "smoke", waits=[(status, {})])
                self.assertEqual(code, 1)
                self.assertIn(words, screen)
                self.assertIn("smoke 沒有開始", screen)

    def test_a_failed_install_is_not_reused_without_the_user(self):
        fails = ["[full] model 3 FAILED (re-run this script: verified files are skipped)"]
        code, screen = self.guard(("ok", {"fails": fails, "full_done": True}), "start")
        self.assertEqual(code, 1)
        self.assertIn("不會補裝", screen)
        self.assertIn("--accept-setup-failures", screen)
        self.assertEqual(self.sent, [])
        code, screen = self.guard(("ok", {"fails": fails, "full_done": True}), "film", accept=True)
        self.assertIsNone(code)
        self.assertIn(local_film_setup.FAILS_OK_FILE, self.sent[0])
        self.assertIn("model 3 FAILED", self.sent[0])
        code, _ = self.guard(("ok", {"fails": fails, "fails_ok": True, "setup_done": True}), "batch")
        self.assertIsNone(code)
        self.assertEqual(self.sent, [])
        self.assertEqual(self.guard(("ok", {"fails": fails, "full_done": True}), "batch", accept=True, written=None)[0], 2)
        code, screen = self.guard(("ok", {"fails": fails, "full_done": True, "setup_done": True}), "film", accept=True)
        self.assertIn("model 3 FAILED", screen)  # the user sees what was accepted

    def test_an_install_that_dies_while_waiting_stops_start(self):
        for sub, expected in (("start", 1), ("full-setup", 1), ("batch", None)):
            code, screen = self.guard(("ok", {"full_busy": True}), sub, waits=[("ok", {"full_started": True})])
            self.assertEqual(code, expected, sub)
        self.assertIsNone(self.guard(("ok", {"full_busy": True}), "start", waits=[("ok", {"full_started": True, "full_done": True})])[0])

    def test_an_install_that_died_midway_is_installed_again(self):
        fails = ["[full] voice env FAILED"]
        for sub in ("smoke", "film"):
            code, screen = self.guard(("ok", {"fails": fails, "full_started": True}), sub)
            self.assertEqual(code, 1)
            self.assertIn("沒有跑完", screen)
        for sub in ("start", "full-setup", "batch"):
            self.assertIsNone(self.guard(("ok", {"fails": fails, "full_started": True}), sub)[0])

    def test_after_an_earlier_smoke_the_requested_command_still_runs(self):
        passed = {"smoke_tail": "OK tts\nOK h3\nALL OK\nWatch setup/smoke_out"}
        for sub in ("batch", "film"):
            with self.subTest(sub=sub):
                code, screen = self.guard(("ok", {"smoke_busy": True}), sub, waits=[("ok", passed)])
                self.assertIsNone(code)
                self.assertIn(f"接著跑 {sub}", screen)
                self.assertFalse(self.fetched)
        code, screen = self.guard(("ok", {"smoke_busy": True}), "film", waits=[("ok", {"smoke_tail": "FAIL h3 boom\nFAILED: ['h3']"})])
        self.assertEqual(code, 1)
        self.assertIn("film 沒有執行", screen)
        self.assertIn("FAIL h3", screen)

    def test_smoke_takes_the_earlier_smoke_result(self):
        passed = {"smoke_tail": "OK h3\nALL OK\nWatch setup/smoke_out"}
        code, screen = self.guard(("ok", {"smoke_busy": True}), "smoke", waits=[("ok", passed)])
        self.assertEqual(code, 0)
        self.assertTrue(self.fetched)
        self.assertIn("不再重跑", screen)
        self.assertEqual(self.guard(("ok", {"smoke_busy": True}), "smoke", waits=[("ok", passed)], fetched=False)[0], 1)

    def test_start_does_not_wait_for_smoke(self):
        code, _ = self.guard(("ok", {"smoke_busy": True, "full_done": True, "setup_done": True}), "start")
        self.assertIsNone(code)
        self.assertEqual(self.waited, [])

    def test_a_running_batch_or_film_stops_the_others(self):
        for sub in ("start", "smoke", "film"):
            self.assertEqual(self.guard(("ok", {"batch_busy": True}), sub)[0], 2)
        self.assertEqual(self.guard(("ok", {"film_busy": True}), "batch")[0], 2)
        self.assertIsNone(self.guard(("ok", {"film_busy": True}), "film")[0])  # run_film says so itself

    def test_state_reader_and_waiting(self):
        for answer, expected in ((None, "unreachable"), ("", "gone"), ('{"full_busy": true}', "ok"), ("nope", "unreachable")):
            with self.subTest(answer=answer), patch.object(local_film_setup, "colab_exec", return_value=answer) as run:
                self.assertEqual(local_film_setup.vm_setup_state("colab", "h3")[0], expected)
            self.assertIn("install_full.sh", run.call_args[0][2])
        busy, idle = ("ok", {"full_busy": True}), ("ok", {"full_busy": False})
        cases = (([busy, ("unreachable", {}), idle], 3, "ok"), ([("gone", {})], 3, "gone"),
                 ([("unreachable", {})] * 5, 9, "unreachable"), ([busy] * 3, 3, "timeout"))
        for states, minutes, expected in cases:
            with self.subTest(expected=expected), patch.object(local_film_setup.time, "sleep"), \
                    patch.object(local_film_setup, "vm_setup_state", side_effect=states):
                self.assertEqual(local_film_setup.wait_for_jobs("colab", "h3", ("full",), minutes)[0], expected)

    def test_finished_install_is_not_busy_although_its_shell_stays(self):
        with patch.object(local_film_setup, "colab_exec", return_value=None) as run:
            local_film_setup.vm_setup_state("colab", "h3")
        sent = run.call_args[0][2]
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            fake = root / "pgrep"
            fake.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            fake.chmod(0o755)
            code = sent.replace("/content/", f"{root}/").replace("['pgrep'", f"[{str(fake)!r}")
            for log, busy in (("[full] comfy OK\n", True), ("[full] comfy OK\nFULL_DONE\n", False)):
                with self.subTest(busy=busy):
                    (root / "install_full.log").write_text(log, encoding="utf-8")
                    done = local_film_setup.subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True)
                    info = json.loads(done.stdout.split(local_film_setup.STATE_MARK, 1)[1])
                    self.assertEqual(info["full_busy"], busy)
                    self.assertTrue(info["batch_busy"])  # run_batch.py has no end marker: its process alone counts

    def test_nothing_counts_as_running_when_no_process_is_left(self):
        with patch.object(local_film_setup, "colab_exec", return_value=None) as run:
            local_film_setup.vm_setup_state("colab", "h3")
        sent = run.call_args[0][2]
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for found, film_busy in ((0, True), (1, False)):
                fake = root / f"pgrep{found}"
                fake.write_text(f"#!/bin/sh\nexit {found}\n", encoding="utf-8")
                fake.chmod(0o755)
                (root / "install_full.log").write_text("[full] comfy OK\n", encoding="utf-8")
                (root / "film.log").write_text("[stage] h3\n", encoding="utf-8")
                code = sent.replace("/content/", f"{root}/").replace("['pgrep'", f"[{str(fake)!r}")
                done = local_film_setup.subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True)
                info = json.loads(done.stdout.split(local_film_setup.STATE_MARK, 1)[1])
                with self.subTest(found=found):
                    self.assertEqual((info["film_busy"], info["full_busy"], info["full_started"]), (film_busy, film_busy, True))

    def test_an_end_marker_written_during_the_check_is_seen(self):
        with patch.object(local_film_setup, "colab_exec", return_value=None) as run:
            local_film_setup.vm_setup_state("colab", "h3")
        sent = run.call_args[0][2]
        self.assertEqual(sent.count("install_full.log"), 1)  # busy and done come from one read of the log
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "install_full.log").write_text("[full] comfy OK\n", encoding="utf-8")
            fake = root / "pgrep"  # the install finishes while the processes are being looked at
            fake.write_text(f"#!/bin/sh\necho FULL_DONE >> '{root}/install_full.log'\nexit 1\n", encoding="utf-8")
            fake.chmod(0o755)
            code = sent.replace("/content/", f"{root}/").replace("['pgrep'", f"[{str(fake)!r}")
            done = local_film_setup.subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True)
            info = json.loads(done.stdout.split(local_film_setup.STATE_MARK, 1)[1])
            self.assertEqual((info["full_done"], info["full_busy"]), (True, False))

    def test_busy_and_done_come_from_the_same_read_of_the_log(self):
        with patch.object(local_film_setup, "colab_exec", return_value=None) as run:
            local_film_setup.vm_setup_state("colab", "h3")
        sent = run.call_args[0][2]
        hook = ("def read(p):\n"
                "    text = open(p, errors='replace').read() if os.path.exists(p) else ''\n"
                "    if p.endswith('install_full.log') and 'FULL_DONE' not in text:\n"
                "        open(p, 'a').write('FULL_DONE\\n')  # the install ends right after this read\n"
                "    return text\n")
        original = "def read(p):\n    return open(p, errors='replace').read() if os.path.exists(p) else ''\n"
        self.assertIn(original, sent)
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "install_full.log").write_text("[full] comfy OK\n", encoding="utf-8")
            fake = root / "pgrep"
            fake.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            fake.chmod(0o755)
            code = sent.replace(original, hook).replace("/content/", f"{root}/").replace("['pgrep'", f"[{str(fake)!r}")
            done = local_film_setup.subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True)
            info = json.loads(done.stdout.split(local_film_setup.STATE_MARK, 1)[1])
            # one consistent view: still running and not done yet; never "not running and not done", which reads as dead
            self.assertEqual((info["full_busy"], info["full_done"]), (True, False))

    def test_an_earlier_failed_smoke_still_brings_its_output_back(self):
        code, screen = self.guard(("ok", {"smoke_busy": True}), "smoke", waits=[("ok", {"smoke_tail": "FAIL h3 boom\nFAILED: ['h3']"})])
        self.assertEqual(code, 1)
        self.assertTrue(self.fetched)
        self.assertIn("完整結果下載到", screen)
        self.guard(("ok", {"smoke_busy": True}), "film", waits=[("ok", {"smoke_tail": "FAILED: ['h3']"})])
        self.assertFalse(self.fetched)

    def test_earlier_smoke_output_is_unpacked_where_upstream_puts_it(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)

            def download(cli, session, remote, local):
                with zipfile.ZipFile(local, "w") as archive:
                    archive.writestr("report.json", "{}")
                return True

            with patch.object(local_film_setup, "colab_exec", return_value="OK"), \
                    patch.object(local_film_setup, "download_file", side_effect=download):
                self.assertTrue(local_film_setup.fetch_smoke_out("colab", "h3", repo))
            self.assertTrue((repo / "setup" / "smoke_out_colab" / "report.json").is_file())
            with patch.object(local_film_setup, "colab_exec", return_value="NONE"):
                self.assertFalse(local_film_setup.fetch_smoke_out("colab", "h3", repo))


    def test_hints_for_a_named_machine_carry_its_name(self):
        cases = (
            (("gone", {}), "smoke", "local_film_setup.py colab --name x start --yes"),
            (("ok", {"batch_busy": True}), "smoke", "local_film_setup.py colab --name x batch-pull"),
            (("ok", {"film_busy": True}), "smoke", "local_film_setup.py colab --name x pull <那支片的資料夾>"),
            (("ok", {"full_started": True}), "film", "local_film_setup.py colab --name x start --yes"),
            (("ok", {"full_done": True, "fails": ["[x] FAILED"]}), "smoke",
             "local_film_setup.py colab --name x stop 再 local_film_setup.py colab --name x start"),
        )
        for first, sub, hint in cases:
            with self.subTest(first=first, sub=sub):
                code, screen = self.guard(first, sub, session="x")
                self.assertIsNotNone(code)
                self.assertIn(hint, screen)
                self.assertNotRegex(screen, r"local_film_setup\.py colab (start|stop|pull|batch-pull|forget)")


class ColabPostSetupTests(unittest.TestCase):
    def check(self, h3_only, code, state=("ok", {})):
        with patch.object(local_film_setup, "vm_setup_state", return_value=state) as read, \
                contextlib.redirect_stdout(io.StringIO()) as screen:
            result = local_film_setup.post_setup_check("colab", "h3", h3_only, code)
        self.read = read.called
        return result, screen.getvalue()

    def test_h3_only_failure_needs_a_new_machine(self):
        result, screen = self.check(True, 1)
        self.assertEqual(result, 1)
        self.assertIn("stop", screen)
        self.assertFalse(self.read)
        self.assertEqual(self.check(True, 0), (0, ""))

    def test_full_install_still_running_means_rerun_not_restart(self):
        result, screen = self.check(False, 1, ("ok", {"full_busy": True}))
        self.assertEqual(result, 1)
        self.assertIn("不要 stop", screen)
        self.assertIn("不會重裝", screen)

    def test_failures_are_caught_even_when_upstream_says_ok(self):
        fails = {"fails": ["[full] model 2 FAILED"], "full_done": True}
        result, screen = self.check(False, 0, ("ok", fails))
        self.assertEqual(result, 1)
        self.assertIn("model 2 FAILED", screen)
        self.assertEqual(self.check(False, 0, ("ok", {**fails, "fails_ok": True}))[0], 0)
        self.assertEqual(self.check(False, 0, ("ok", {"fails": ["x FAILED"]}))[0], 0)  # not a finished install
        self.assertEqual(self.check(False, 1, ("gone", {}))[0], 1)

    def test_stop_after_abbreviations_count(self):
        for args, expected in ((["--stop-after"], True), (["--stop"], True), (["--s"], True), (["--h3-only"], False), (["stop"], False)):
            self.assertEqual(local_film_setup.wants_flag(args, "--stop-after", 3), expected, args)

    def test_an_install_that_died_midway_needs_a_new_quote(self):
        result, screen = self.check(False, 0, ("ok", {"full_started": True}))
        self.assertEqual(result, 1)
        self.assertIn("中途停了", screen)
        self.assertIn("先把花費告訴使用者", screen)

    def test_h3_only_abbreviations_count(self):
        for args, expected in ((["--h3-only"], True), (["--h3"], True), (["--h3-only=1"], True), (["--h"], False),
                               (["--help"], False), (["--gpu", "G4"], False)):
            self.assertEqual(local_film_setup.wants_h3_only(args), expected, args)


    def test_h3_only_restart_hint_names_the_machine(self):
        with contextlib.redirect_stdout(io.StringIO()) as screen:
            self.assertEqual(local_film_setup.post_setup_check("colab", "x", True, 1), 1)
        self.assertIn("local_film_setup.py colab --name x stop 再 local_film_setup.py colab --name x start --h3-only", screen.getvalue())
        self.assertNotRegex(screen.getvalue(), r"local_film_setup\.py colab (start|stop|pull|batch-pull|forget)")


class ColabSetupAndFilmWatchTests(unittest.TestCase):
    class Proc:
        def __init__(self, code=0):
            self.terminated, self.code = False, code

        def terminate(self):
            self.terminated = True

        def wait(self):
            return self.code

    def setup_watch(self, states, epoch=1000.0):
        proc, watch = self.Proc(), {"why": None}
        with patch.object(local_film_setup, "vm_setup_state", side_effect=list(states) + [("ok", {})] * 3):
            local_film_setup.setup_watchdog("colab", "h3", epoch, proc, threading.Event(), watch, every=0.001)
        return watch["why"], proc.terminated

    def test_setup_watch_ends_a_wait_for_an_install_that_died(self):
        died = ("ok", {"full_started": True, "full_mtime": 2000.0})
        self.assertEqual(self.setup_watch([("gone", {}), ("ok", {"full_busy": True, "full_started": True, "full_mtime": 2000.0}), died]),
                         ("dead", True))
        self.assertEqual(self.setup_watch([("ok", {}), ("gone", {})]), ("gone", True))
        old_log = ("ok", {"full_started": True, "full_mtime": 10.0})
        with patch.object(local_film_setup, "vm_setup_state", side_effect=[old_log] * 3 + [("ok", {})] * 50):
            proc, watch, stop = self.Proc(), {"why": None}, threading.Event()
            threading.Timer(0.05, stop.set).start()
            local_film_setup.setup_watchdog("colab", "h3", 1000.0, proc, stop, watch, every=0.01)
        self.assertEqual((watch["why"], proc.terminated), (None, False))  # a log from an earlier try is not this run

    def test_run_setup_reports_what_the_watch_found(self):
        for why, code, expected, words in (("gone", 1, 1, "已經不在"), ("dead", -15, 1, "結束它"), (None, 0, 0, "")):
            def fake(cli, session, epoch, proc, stop, watch, every=300):
                watch["why"] = why

            with self.subTest(why=why), patch.object(local_film_setup.subprocess, "Popen", return_value=self.Proc(code)), \
                    patch.object(local_film_setup, "setup_watchdog", side_effect=fake), \
                    patch.object(local_film_setup, "colab_env", return_value={}), contextlib.redirect_stdout(io.StringIO()) as screen:
                self.assertEqual(local_film_setup.run_setup("colab", ["x"], Path("/copy"), None, "h3"), expected)
            self.assertIn(words, screen.getvalue())

    def film_watch(self, states, watch=None, epoch=1000.0):
        proc, watch = self.Proc(), watch if watch is not None else {"why": None}
        with patch.object(local_film_setup, "film_state", side_effect=list(states)):
            stop = threading.Event()
            threading.Timer(0.2, stop.set).start()
            local_film_setup.film_watchdog("colab", "h3", epoch, proc, stop, watch, every=0.01)
        return watch["why"], proc.terminated

    def test_film_watch_tells_dead_missing_and_finished_apart(self):
        running = ("ok", {"log": True, "alive": True})
        filler = [running] * 100
        self.assertEqual(self.film_watch([running, ("ok", {"log": True, "alive": False})] + filler), ("dead", True))
        self.assertEqual(self.film_watch([("ok", {"log": True, "exit": True, "alive": False})] * 100), (None, False))
        self.assertEqual(self.film_watch([("gone", {})] + filler), ("gone", True))
        fresh_zip = ("ok", {"log": False, "zip_mtime": 1100.0, "now": 1800.0})
        self.assertEqual(self.film_watch([fresh_zip] + filler), ("missing", True))
        self.assertEqual(self.film_watch([("ok", {"log": False, "zip_mtime": 1100.0, "now": 1300.0})] * 100), (None, False))
        self.assertEqual(self.film_watch([("ok", {"log": False, "zip_mtime": 10.0, "now": 1800.0})] * 100), (None, False))  # last run's zip
        retried = {"why": None, "retry_at": local_film_setup.time.monotonic()}
        self.assertEqual(self.film_watch([fresh_zip] * 100, watch=retried), (None, False))  # upstream is sending it again

    def test_film_state_runs_on_the_vm_side(self):
        for answer, expected in ((None, "unreachable"), ("", "gone"), ('{"log": true}', "ok")):
            with patch.object(local_film_setup, "colab_exec", return_value=answer) as run:
                self.assertEqual(local_film_setup.film_state("colab", "h3")[0], expected)
        sent = run.call_args[0][2]
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            fake = root / "pgrep"
            fake.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
            fake.chmod(0o755)
            (root / "film.log").write_text("[stage] h3\n", encoding="utf-8")
            (root / "film.zip").write_bytes(b"z")
            code = sent.replace("/content/", f"{root}/").replace("['pgrep'", f"[{str(fake)!r}")
            out = local_film_setup.subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True).stdout
            info = json.loads(out.split(local_film_setup.FILM_STATE_MARK, 1)[1])
            self.assertEqual((info["alive"], info["log"], info["exit"]), (False, True, False))
            self.assertGreater(info["zip_mtime"], 0)

    def test_run_film_hands_a_watch_finding_to_pull(self):
        for why in ("dead", "missing", "gone"):
            released = threading.Event()

            class Proc:
                def __init__(self):
                    def lines():
                        yield "[film] 上傳 pipeline/x（1.0 MB；VM 上已有的 0 個檔跳過）…\n"
                        released.wait(5)
                    self.stdout = lines()

                def wait(self):
                    return -15

                def terminate(self):
                    released.set()

            def fake(cli, session, epoch, proc, stop, watch, every=300):
                watch["why"] = why
                proc.terminate()

            with tempfile.TemporaryDirectory() as temporary:
                folder = Path(temporary)
                (folder / "out").mkdir()
                with self.subTest(why=why), patch.object(local_film_setup.subprocess, "Popen", return_value=Proc()), \
                        patch.object(local_film_setup, "film_watchdog", side_effect=fake), \
                        patch.object(local_film_setup, "prepare_film_log", return_value="ready"), \
                        patch.object(local_film_setup, "keep_awake"), patch.object(local_film_setup, "colab_env", return_value={}), \
                        patch.object(local_film_setup, "pull_film", return_value=7) as pull, contextlib.redirect_stdout(io.StringIO()) as screen:
                    self.assertEqual(local_film_setup.run_film("colab", ["x"], folder, None, "h3", folder, folder / "home"), 7)
                self.assertEqual(pull.call_args.kwargs, {"minutes": 1, "expect_run": True})
                self.assertIn("已經結束它", screen.getvalue())


class ColabCommandWiringTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name) / "home"
        self.repo = Path(temporary.name) / "copy"
        (self.repo / "cloud").mkdir(parents=True)
        (self.repo / "cloud" / "colab_h3.py").write_text("", encoding="utf-8")
        self.home.mkdir()
        (self.home / local_film_setup.STATE_FILE).write_text(json.dumps({"upstream": {"path": str(self.repo)}, "colab_h3_region_ack": True}),
                                                             encoding="utf-8")

    def colab(self, words, guard=None, upstream=0):
        with patch.object(local_film_setup, "find_colab_cli", return_value="colab"), \
                patch.object(local_film_setup, "colab_logged_in", return_value=True), \
                patch.object(local_film_setup, "python_312", return_value=["python3"]), \
                patch.object(local_film_setup, "keep_awake"), \
                patch.object(local_film_setup, "setup_guard", return_value=guard) as guarded, \
                patch.object(local_film_setup, "run_batch", return_value=6) as batch, \
                patch.object(local_film_setup.subprocess, "call", return_value=upstream) as call, \
                patch.object(local_film_setup, "run_setup", return_value=upstream) as setup, \
                contextlib.redirect_stdout(io.StringIO()) as screen:
            code = local_film_setup.cmd_colab(argparse.Namespace(home=self.home, colab_args=words))
        self.setup, self.screen = setup, screen.getvalue()
        return code, guarded, batch, call


    def test_guard_decides_before_upstream_runs(self):
        code, guarded, _, call = self.colab(["smoke", "--yes"])
        self.assertEqual(code, 0)
        self.assertTrue(call.called)
        self.assertEqual(guarded.call_args[0][2], "smoke")
        code, _, _, call = self.colab(["smoke", "--yes"], guard=0)
        self.assertEqual(code, 0)
        self.assertFalse(call.called)
        code, guarded, _, call = self.colab(["start", "--yes", "--accept-setup-failures"])
        self.assertTrue(guarded.call_args[0][4])
        self.assertFalse(call.called)  # a full install runs under the watch
        self.assertNotIn("--accept-setup-failures", self.setup.call_args[0][1])
        self.colab(["start", "--h3-only", "--yes"])
        self.assertFalse(self.setup.called)
        code, guarded, _, call = self.colab(["keepalive", "--yes"])
        self.assertFalse(guarded.called)

    def test_start_is_checked_after_upstream(self):
        with patch.object(local_film_setup, "post_setup_check", return_value=4) as post:
            code, *_ = self.colab(["start", "--h3", "--yes"], upstream=1)
            self.assertEqual((code, post.call_args[0][2], post.call_args[0][3]), (4, True, 1))
            self.colab(["full-setup", "--yes"])
            self.assertFalse(post.call_args[0][2])
            post.reset_mock()
            self.colab(["smoke", "--yes"])
            self.assertFalse(post.called)

    def test_stop_after_waits_for_films_on_that_machine(self):
        spec = self.repo / "pipeline" / "x" / "out" / "h3" / "S01" / "spec.json"
        spec.parent.mkdir(parents=True)
        spec.write_text(json.dumps({"prompt": "p", "seed": 1}), encoding="utf-8")
        (self.home / "film-pending").mkdir()
        (self.home / "film-pending" / "pipeline__y.json").write_text(json.dumps({"session": "h3", "film": "pipeline/y"}), encoding="utf-8")
        code, _, batch, _ = self.colab(["batch", "pipeline/x/out/h3/S01/spec.json", "--stop", "--yes"])
        self.assertEqual(code, 2)
        self.assertFalse(batch.called)
        self.assertIn("pipeline/y", self.screen)
        (self.home / "film-pending" / "pipeline__y.json").unlink()
        code, _, batch, _ = self.colab(["batch", "pipeline/x/out/h3/S01/spec.json", "--stop-after", "--yes"])
        self.assertTrue(batch.call_args.kwargs["stop_after"])
        self.colab(["batch", "pipeline/x/out/h3/S01/spec.json", "--yes"])

    def test_batch_goes_through_the_recording_runner(self):
        spec = self.repo / "pipeline" / "x" / "out" / "h3" / "S01" / "spec.json"
        spec.parent.mkdir(parents=True)
        spec.write_text(json.dumps({"prompt": "p", "seed": 1}), encoding="utf-8")
        code, _, batch, call = self.colab(["batch", "pipeline/x/out/h3/S01/spec.json", "--h3-only", "--yes"])
        self.assertEqual(code, 6)
        self.assertFalse(call.called)
        self.assertEqual(batch.call_args[0][5], {"000_S01": str(spec.parent.resolve())})
        pending = local_film_setup.batch_pending_file(self.home, "h3")
        pending.parent.mkdir(parents=True)
        pending.write_text(json.dumps({"jobs": {"000_S01": "x"}, "started": "2026-11-11 10:00"}), encoding="utf-8")
        code, _, batch, _ = self.colab(["batch", "pipeline/x/out/h3/S01/spec.json", "--yes"])
        self.assertEqual(code, 2)
        self.assertFalse(batch.called)


    def test_cost_gate_stop_hint_follows_the_machine(self):
        code, *_ = self.colab(["--name", "x", "keepalive"])
        self.assertEqual(code, 3)
        self.assertIn("local_film_setup.py colab --name x stop", self.screen)
        self.assertNotRegex(self.screen, r"local_film_setup\.py colab (start|stop|pull|batch-pull|forget)")

    def test_hybrid_cost_gate_names_every_machine_to_stop(self):
        hint = local_film_setup.gate_stop_hint
        with patch.dict(local_film_setup.os.environ, {"COLAB_NAME": "v"}):
            two = hint("hybrid", "h3", 2)
        self.assertIn("local_film_setup.py colab --name v stop", two)
        self.assertIn("local_film_setup.py colab --name v_2 stop", two)
        self.assertIn("每台各關一次", two)
        with patch.dict(local_film_setup.os.environ):
            local_film_setup.os.environ.pop("COLAB_NAME", None)
            one, two = hint("hybrid", "h3", 1), hint("hybrid", "h3", 2)
        self.assertIn("local_film_setup.py colab stop", one)
        self.assertNotIn("h3_2", one)
        self.assertIn("HYBRID_KEEP=1", one)
        self.assertIn("開機安裝失敗", one)
        self.assertIn("local_film_setup.py colab status", one)
        self.assertIn("local_film_setup.py colab --name h3_2 stop", two)


    def test_only_plain_session_names_start_a_machine(self):
        for words in (["--name", "my vm", "start", "--yes"], ["--name=a&b", "batch", "x", "--yes"], ["--name", "-x", "keepalive", "--yes"]):
            with self.subTest(words=words):
                code, guarded, batch, call = self.colab(words)
                self.assertEqual(code, 2)
                self.assertFalse(call.called or batch.called or guarded.called)
                self.assertIn("session 名稱只能", self.screen)
        with patch.dict(local_film_setup.os.environ, {"COLAB_NAME": "a b"}):
            code, _, _, call = self.colab(["hybrid", "x", "--yes"])
        self.assertEqual(code, 2)
        self.assertFalse(call.called)
        self.assertIn("COLAB_NAME", self.screen)
        self.assertIn("加 _2", self.screen)
        code, _, _, call = self.colab(["--name", "my vm", "stop"])
        self.assertNotIn("session 名稱只能", self.screen)
        self.assertIn("my vm", call.call_args[0][0])

    def test_name_may_be_given_once(self):
        idx, why = local_film_setup.colab_subcommand(["--name", "a", "--name=b", "stop"])
        self.assertIsNone(idx)
        self.assertIn("只能寫一次", why)
        self.assertEqual(local_film_setup.colab_subcommand(["--name", "a", "stop"]), (2, None))
        code, _, _, call = self.colab(["--name", "a", "--name", "b", "stop"])
        self.assertEqual(code, 2)
        self.assertFalse(call.called)


    def test_hybrid_leaves_a_machine_that_was_already_on(self):
        def exec_on(cli, name, code, marker, tries=3, timeout=300):
            return "ON" if name == "h3" else ""

        with patch.object(local_film_setup, "hybrid_preflight_error", return_value=None), \
                patch.object(local_film_setup, "hybrid_machines_error", return_value=None), \
                patch.object(local_film_setup, "colab_exec", side_effect=exec_on), \
                patch.dict(local_film_setup.os.environ):
            for key in ("COLAB_NAME", "COLAB_REUSE", "HYBRID_KEEP"):
                local_film_setup.os.environ.pop(key, None)
            code, _, _, call = self.colab(["hybrid", "--machines", "2", *[f"pipeline/x/out/h3/S{i:02}" for i in range(8)], "--yes"])
        self.assertEqual(code, 0)
        self.assertTrue(call.called)
        self.assertIn("h3 開跑前就開著", self.screen)
        self.assertIn("local_film_setup.py colab --name h3_2 stop", self.screen)
        self.assertNotRegex(self.screen, r"local_film_setup\.py colab stop")
        self.assertIn("hybrid 結束", self.screen)

    def test_hybrid_taken_mirrors_upstream_reuse_switches(self):
        with patch.object(local_film_setup, "colab_exec", return_value="ON") as run, patch.dict(local_film_setup.os.environ):
            for key in ("COLAB_NAME", "COLAB_REUSE", "HYBRID_KEEP"):
                local_film_setup.os.environ.pop(key, None)
            self.assertEqual(local_film_setup.hybrid_taken("colab", 2), (["h3", "h3_2"], []))
            for key, value in (("COLAB_REUSE", "1"), ("HYBRID_KEEP", "0")):
                with self.subTest(key=key):
                    run.reset_mock()
                    with patch.dict(local_film_setup.os.environ, {key: value}):
                        self.assertEqual(local_film_setup.hybrid_taken("colab", 2), ([], []))
                    self.assertFalse(run.called)
        with patch.object(local_film_setup, "colab_exec", return_value=None), patch.dict(local_film_setup.os.environ):
            local_film_setup.os.environ.pop("COLAB_REUSE", None)
            local_film_setup.os.environ.pop("HYBRID_KEEP", None)
            self.assertEqual(local_film_setup.hybrid_taken("colab", 1), ([], ["h3"]))

    def test_hybrid_stop_steps_skip_machines_that_were_on(self):
        steps = local_film_setup.hybrid_stop_steps
        with patch.dict(local_film_setup.os.environ):
            for key in ("COLAB_NAME", "COLAB_REUSE", "HYBRID_KEEP"):
                local_film_setup.os.environ.pop(key, None)
            some, none, unknown = steps(2, ["h3"]), steps(1, ["h3"]), steps(1)
        self.assertIn("local_film_setup.py colab --name h3_2 stop", some)
        self.assertNotRegex(some, r"local_film_setup\.py colab stop")
        self.assertNotIn("每台各關一次", some)
        self.assertIn("不要關它", some)
        self.assertIn("這次沒有開新的雲端機器", none)
        self.assertNotIn(" stop", none)
        self.assertIn("同名 session 已經開著", unknown)
        self.assertIn("local_film_setup.py colab stop", unknown)

    def test_printed_commands_keep_the_home_option(self):
        with patch.object(local_film_setup, "find_colab_cli", return_value="colab"), \
                patch.object(local_film_setup, "colab_logged_in", return_value=True), \
                contextlib.redirect_stdout(io.StringIO()) as screen:
            code = local_film_setup.main(["colab", "--home", str(self.home), "--name", "x", "keepalive"])
        self.assertEqual(code, 3)
        home = local_film_setup.shell_arg(str(self.home))
        self.assertIn(f"local_film_setup.py colab --home {home} --name x stop", screen.getvalue())
        self.assertEqual(local_film_setup.HOME_OPTION, "")
        self.assertEqual(local_film_setup.colab_command("x", "stop"), "local_film_setup.py colab --name x stop")
        self.colab(["--name", "x", "keepalive"])
        self.assertNotIn("--home", self.screen)

    def test_refused_name_says_to_stop_a_machine_already_on(self):
        with patch.object(local_film_setup, "on_windows", return_value=False):
            code, *_ = self.colab(["--name", "my vm", "keepalive", "--yes"])
        self.assertEqual(code, 2)
        self.assertIn("local_film_setup.py colab --name 'my vm' stop", self.screen)
        self.assertIn("照樣扣單元", self.screen)

    def test_leading_dash_name_reaches_upstream_as_one_option(self):
        code, _, _, call = self.colab(["--name", "-x", "stop"])
        self.assertEqual(code, 0)
        self.assertEqual(call.call_args[0][0][-2:], ["--name=-x", "stop"])


    def test_setup_hints_keep_the_home_option(self):
        home = local_film_setup.shell_arg(str(self.home))
        (self.home / local_film_setup.STATE_FILE).write_text(json.dumps({"upstream": {"path": str(self.repo)}, "mode": "colab"}),
                                                             encoding="utf-8")
        with patch.object(local_film_setup, "find_colab_cli", return_value="colab"), \
                patch.object(local_film_setup, "colab_logged_in", return_value=True), \
                contextlib.redirect_stdout(io.StringIO()) as screen:
            self.assertEqual(local_film_setup.main(["colab", "--home", str(self.home), "keepalive"]), 3)
        self.assertIn(f"local_film_setup.py colab-ack --home {home} --accept-h3-region-risk", screen.getvalue())
        with patch.object(local_film_setup, "find_colab_cli", return_value=None), contextlib.redirect_stdout(io.StringIO()) as screen:
            self.assertEqual(local_film_setup.main(["colab", "--home", str(self.home), "keepalive"]), 2)
        self.assertIn(f"local_film_setup.py install --home {home} --tier colab", screen.getvalue())
        empty = self.home.parent / "empty home"
        with contextlib.redirect_stdout(io.StringIO()) as screen:
            local_film_setup.main(["colab-ack", "--home", str(empty), "--accept-h3-region-risk"])
        self.assertIn(f"local_film_setup.py install --home {local_film_setup.shell_arg(str(empty))} --tier colab", screen.getvalue())
        steps = "\n".join(local_film_setup.next_steps("colab", {}, {"path": "copy"}, {}, {"path": "colab", "logged_in": True}, home=self.home))
        for hint in (f"colab --home {home} check", f"colab-ack --home {home} --accept-h3-region-risk", f"colab --home {home} stop"):
            self.assertIn(hint, steps)
        steps = "\n".join(local_film_setup.next_steps("colab", {}, {"path": "copy"}, {}, {"path": "colab", "logged_in": True},
                                                      home=local_film_setup.default_home()))
        self.assertNotIn("--home", steps)

    def test_interrupted_hybrid_still_says_what_to_stop(self):
        with patch.object(local_film_setup, "hybrid_preflight_error", return_value=None), \
                patch.object(local_film_setup, "hybrid_machines_error", return_value=None), \
                patch.object(local_film_setup, "colab_exec", return_value=""), \
                patch.object(local_film_setup, "find_colab_cli", return_value="colab"), \
                patch.object(local_film_setup, "colab_logged_in", return_value=True), \
                patch.object(local_film_setup, "python_312", return_value=["python3"]), \
                patch.object(local_film_setup, "keep_awake"), \
                patch.object(local_film_setup.subprocess, "call", side_effect=KeyboardInterrupt), \
                patch.dict(local_film_setup.os.environ), \
                contextlib.redirect_stdout(io.StringIO()) as screen:
            for key in ("COLAB_NAME", "COLAB_REUSE", "HYBRID_KEEP"):
                local_film_setup.os.environ.pop(key, None)
            with self.assertRaises(KeyboardInterrupt):
                local_film_setup.cmd_colab(argparse.Namespace(home=self.home, colab_args=["hybrid", *[f"pipeline/x/out/h3/S{i:02}" for i in range(8)], "--yes"]))
        self.assertIn("hybrid 被中斷", screen.getvalue())
        self.assertIn("中斷時上游不會關掉這次開的機器", screen.getvalue())
        self.assertIn("local_film_setup.py colab stop", screen.getvalue())

    def test_same_name_check_waits_about_a_minute(self):
        with patch.object(local_film_setup, "colab_exec", return_value="") as run, patch.dict(local_film_setup.os.environ), \
                contextlib.redirect_stdout(io.StringIO()) as screen:
            local_film_setup.os.environ.pop("COLAB_REUSE", None)
            local_film_setup.os.environ.pop("HYBRID_KEEP", None)
            local_film_setup.hybrid_taken("colab", 1)
        self.assertEqual((run.call_args.kwargs["tries"], run.call_args.kwargs["timeout"]), (1, 60))
        self.assertIn("不花單元", screen.getvalue())


    def test_small_hybrid_skips_the_same_name_check(self):
        with patch.object(local_film_setup, "hybrid_preflight_error", return_value=None), \
                patch.object(local_film_setup, "hybrid_machines_error", return_value=None), \
                patch.object(local_film_setup, "colab_exec", return_value="ON") as run, \
                patch.dict(local_film_setup.os.environ):
            for key in ("HYBRID_MIN", "COLAB_REUSE", "HYBRID_KEEP"):
                local_film_setup.os.environ.pop(key, None)
            code, _, _, call = self.colab(["hybrid", "pipeline/x/out/h3/S01", "--yes"])
            self.assertEqual(code, 0)
            self.assertFalse(run.called)
            self.assertIn("不會開雲端機器", self.screen)
            self.assertNotRegex(self.screen, r"local_film_setup\.py colab (--name \S+ )?stop")
            self.colab(["hybrid", "pipeline/x/out/h3/S01"])
            self.assertIn("預計不花 Colab 運算單元", self.screen)
            self.assertNotIn("會花 Colab 運算單元", self.screen)

    def test_hybrid_wording_follows_upstream_reuse_switches(self):
        steps = local_film_setup.hybrid_stop_steps
        with patch.dict(local_film_setup.os.environ):
            for key in ("COLAB_NAME", "COLAB_REUSE", "HYBRID_KEEP"):
                local_film_setup.os.environ.pop(key, None)
            plain, taken, interrupted = steps(1), steps(2, ["h3"]), steps(1, interrupted=True)
            local_film_setup.os.environ["COLAB_REUSE"] = "1"
            reused = steps(1)
            local_film_setup.os.environ.pop("COLAB_REUSE")
            local_film_setup.os.environ["HYBRID_KEEP"] = "0"
            kept_zero = steps(1)
            local_film_setup.os.environ["HYBRID_KEEP"] = "1"
            kept = steps(1)
        self.assertIn("同名 session 已經開著", plain)
        self.assertIn("COLAB_REUSE=1 再跑", taken)
        self.assertTrue(interrupted.startswith("中斷時上游不會關掉這次開的機器"))
        self.assertIn("local_film_setup.py colab stop", interrupted)
        for text in (reused, kept_zero):
            self.assertIn("沿用已經開著的同名機器", text)
            self.assertIn("做完連它一起關掉", text)
            self.assertNotIn("同名 session 已經開著", text)
        self.assertIn("做完不關", kept)
        self.assertIn("不會開雲端機器", steps(1, cloud=False))
        self.assertNotIn(" stop", steps(1, cloud=False))
        gate = local_film_setup.gate_stop_hint
        self.assertTrue(gate("hybrid", "h3", 1).startswith("開跑前腳本會先查同名機器"))
        self.assertIn("不會開雲端機器", gate("hybrid", "h3", 1, False))

    def test_install_and_status_hints_keep_the_home_option(self):
        empty = self.home.parent / "no install"
        with contextlib.redirect_stdout(io.StringIO()) as screen:
            local_film_setup.main(["status", "--home", str(empty)])
        self.assertIn(f"local_film_setup.py install --home {local_film_setup.shell_arg(str(empty))}。", screen.getvalue())
        home = local_film_setup.shell_arg(str(self.home))
        steps = "\n".join(local_film_setup.next_steps("colab", {}, {"path": "copy"}, {}, {}, home=self.home))
        self.assertIn(f"重跑 local_film_setup.py install --home {home} --tier colab", steps)


    def hybrid_shots(self, plain, relay):
        names = []
        for i in range(plain + relay):
            shot = self.repo / "pipeline" / "x" / "out" / "h3" / f"S{i:02}"
            shot.mkdir(parents=True)
            spec = {"prompt": "p", "seed": i, **({"first_clip": "../S00/clip.mp4"} if i >= plain else {})}
            (shot / "spec.json").write_text(json.dumps(spec), encoding="utf-8")
            names.append(f"pipeline/x/out/h3/S{i:02}")
        return names

    def test_relay_shots_do_not_count_toward_hybrid_min(self):
        with patch.object(local_film_setup, "hybrid_preflight_error", return_value=None), \
                patch.object(local_film_setup, "hybrid_machines_error", return_value=None), \
                patch.object(local_film_setup, "colab_exec", return_value="") as run, \
                patch.dict(local_film_setup.os.environ):
            for key in ("HYBRID_MIN", "COLAB_REUSE", "HYBRID_KEEP", "COLAB_NAME"):
                local_film_setup.os.environ.pop(key, None)
            shots = self.hybrid_shots(7, 3)
            self.colab(["hybrid", *shots, "--yes"])
            self.assertFalse(run.called)
            self.assertIn("不含接力鏡", self.screen)
            self.colab(["hybrid", *shots])
            self.assertIn("不含接力鏡", self.screen)
            self.assertEqual(local_film_setup.hybrid_shared_shots(self.repo, shots), 7)
            self.assertEqual(local_film_setup.hybrid_shared_shots(self.repo, shots + ["pipeline/x/out/h3/none"]), 8)

    def test_unreadable_hybrid_min_stops_before_anything(self):
        with patch.object(local_film_setup, "hybrid_preflight_error", return_value=None), \
                patch.object(local_film_setup, "hybrid_machines_error", return_value=None), \
                patch.dict(local_film_setup.os.environ, {"HYBRID_MIN": "abc"}):
            code, _, _, call = self.colab(["hybrid", "pipeline/x/out/h3/S01", "--yes"])
        self.assertEqual(code, 2)
        self.assertFalse(call.called)
        self.assertIn("HYBRID_MIN", self.screen)
        with patch.dict(local_film_setup.os.environ, {"HYBRID_MIN": " 3 "}):
            self.assertEqual(local_film_setup.hybrid_min(), 3)

    def test_install_rerun_repeats_this_run(self):
        args = argparse.Namespace(tier="auto", colab_cli=True, home=self.home)
        home = local_film_setup.shell_arg(str(self.home))
        self.assertEqual(local_film_setup.install_rerun(args, "runtime-eligible"),
                         f"local_film_setup.py install --home {home} --tier auto --colab-cli")
        self.assertEqual(local_film_setup.install_rerun(args, "colab"), f"local_film_setup.py install --home {home} --tier colab")
        plain = argparse.Namespace(tier="16gvram-32gram", colab_cli=False, home=local_film_setup.default_home())
        self.assertEqual(local_film_setup.install_rerun(plain, "local"), "local_film_setup.py install --tier 16gvram-32gram")

    def test_record_runtime_hint_keeps_the_home_option(self):
        empty = self.home.parent / "no install"
        with contextlib.redirect_stdout(io.StringIO()) as screen:
            local_film_setup.cmd_record_runtime(argparse.Namespace(home=empty, smoke_log="x"))
        self.assertIn(f"local_film_setup.py install --home {local_film_setup.shell_arg(str(empty))}。", screen.getvalue())

    def test_reuse_wording_on_interrupt_and_keep(self):
        steps, gate = local_film_setup.hybrid_stop_steps, local_film_setup.gate_stop_hint
        with patch.dict(local_film_setup.os.environ):
            for key in ("COLAB_NAME", "COLAB_REUSE", "HYBRID_KEEP"):
                local_film_setup.os.environ.pop(key, None)
            local_film_setup.os.environ["COLAB_REUSE"] = "1"
            interrupted, gated = steps(1, interrupted=True), gate("hybrid", "h3", 1)
            local_film_setup.os.environ.pop("COLAB_REUSE")
            local_film_setup.os.environ["HYBRID_KEEP"] = "1"
            kept = steps(1)
        self.assertIn("（如果有）會被上游沿用", interrupted)
        self.assertNotIn("做完連它一起關掉", interrupted)
        self.assertFalse(gated.startswith("開跑前腳本會先查同名機器"))
        self.assertIn("會互相干擾", kept)


    def test_missing_cli_hint_keeps_a_local_install_local(self):
        (self.home / local_film_setup.STATE_FILE).write_text(json.dumps(
            {"upstream": {"path": str(self.repo)}, "mode": "runtime-eligible", "selected_tier": "16gvram-32gram"}), encoding="utf-8")
        with patch.object(local_film_setup, "find_colab_cli", return_value=None), contextlib.redirect_stdout(io.StringIO()) as screen:
            self.assertEqual(local_film_setup.cmd_colab(argparse.Namespace(home=self.home, colab_args=["status"])), 2)
        self.assertIn("local_film_setup.py install --tier 16gvram-32gram --colab-cli", screen.getvalue())
        self.assertNotIn("--tier colab", screen.getvalue())

    def test_no_cloud_consent_line_matches_the_gate(self):
        with patch.object(local_film_setup, "hybrid_preflight_error", return_value=None), \
                patch.object(local_film_setup, "hybrid_machines_error", return_value=None), \
                patch.dict(local_film_setup.os.environ):
            for key in ("HYBRID_MIN", "HYBRID_CHUNK", "HYBRID_CLOUD_SHARE"):
                local_film_setup.os.environ.pop(key, None)
            self.colab(["hybrid", "--machines", "2", "pipeline/x/out/h3/S01", "--yes"])
        self.assertIn("已取得同意：hybrid（鏡頭（不含接力鏡）少於 8 支", self.screen)
        self.assertNotIn("單元／小時", self.screen)

    def test_unreadable_hybrid_numbers_stop_like_upstream(self):
        shots = [f"pipeline/x/out/h3/S{i:02}" for i in range(8)]
        with patch.object(local_film_setup, "hybrid_preflight_error", return_value=None), \
                patch.object(local_film_setup, "hybrid_machines_error", return_value=None), \
                patch.object(local_film_setup, "colab_exec", return_value=""):
            with patch.dict(local_film_setup.os.environ, {"HYBRID_CHUNK": "x"}):
                code, _, _, call = self.colab(["hybrid", "pipeline/x/out/h3/S01", "--yes"])
            self.assertEqual(code, 2)
            self.assertIn("HYBRID_CHUNK", self.screen)
            with patch.dict(local_film_setup.os.environ, {"HYBRID_CLOUD_SHARE": "most"}):
                local_film_setup.os.environ.pop("HYBRID_MIN", None)
                code, _, _, call = self.colab(["hybrid", *shots, "--yes"])
                self.assertEqual(code, 2)
                self.assertIn("HYBRID_CLOUD_SHARE", self.screen)
                code, _, _, call = self.colab(["hybrid", "pipeline/x/out/h3/S01", "--yes"])  # no Colab: upstream never reads it
                self.assertEqual(code, 0)

    def test_hybrid_check_that_could_not_reach_points_to_the_log(self):
        steps = local_film_setup.hybrid_stop_steps
        with patch.dict(local_film_setup.os.environ):
            for key in ("COLAB_NAME", "COLAB_REUSE", "HYBRID_KEEP"):
                local_film_setup.os.environ.pop(key, None)
            unreached, clean, mixed = steps(2, [], unknown=["h3_2"]), steps(1, [], unknown=[]), steps(2, ["h3"], unknown=["h3_2"])
        self.assertIn("（h3_2 沒查到）", unreached)
        self.assertIn("COLAB_REUSE=1 再跑", unreached)
        self.assertNotIn("同名 session", clean)
        self.assertTrue(clean.endswith("local_film_setup.py colab stop"))
        self.assertIn("h3 開跑前就開著", mixed)
        self.assertIn("（h3_2 沒查到）", mixed)

    def test_relay_check_reads_paths_like_upstream(self):
        relay = self.repo / "~" / "x"
        relay.mkdir(parents=True)
        (relay / "spec.json").write_text(json.dumps({"first_clip": "a.mp4"}), encoding="utf-8")
        self.assertEqual(local_film_setup.hybrid_shared_shots(self.repo, ["~/x"]), 0)

    def test_status_repeats_colab_cli_and_warns_about_runtime(self):
        (self.home / local_film_setup.STATE_FILE).write_text(json.dumps({
            "upstream": {"path": str(self.repo), "url": "https://example.invalid/x.git"}, "mode": "runtime-eligible",
            "selected_tier": "16gvram-32gram", "installed_at": "2026-11-12", "runtime_installed": True, "colab_cli": {"path": "colab"}}),
            encoding="utf-8")
        with patch.object(local_film_setup, "git", return_value=SimpleNamespace(stdout="aaaaaaa\n")), \
                patch.object(local_film_setup, "run", return_value="bbbbbbb\tHEAD"), \
                contextlib.redirect_stdout(io.StringIO()) as screen:
            local_film_setup.main(["status", "--home", str(self.home)])
        home = local_film_setup.shell_arg(str(self.home))
        self.assertIn(f"local_film_setup.py install --home {home} --tier 16gvram-32gram --colab-cli", screen.getvalue())
        self.assertIn("record-runtime", screen.getvalue())


    def test_install_hints_keep_a_local_install_local(self):
        hint = local_film_setup.install_for_colab
        self.assertEqual(hint(None), "local_film_setup.py install --tier colab")
        self.assertEqual(hint({"mode": "colab"}), "local_film_setup.py install --tier colab")
        local = hint({"mode": "runtime-eligible", "selected_tier": "16gvram-32gram", "runtime_installed": True})
        self.assertTrue(local.startswith("local_film_setup.py install --tier 16gvram-32gram --colab-cli"))
        self.assertIn("record-runtime", local)
        (self.home / local_film_setup.STATE_FILE).write_text(json.dumps(
            {"upstream": {"path": str(self.home / "gone")}, "mode": "runtime-eligible", "selected_tier": "16gvram-32gram"}), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()) as screen:
            self.assertEqual(local_film_setup.cmd_colab(argparse.Namespace(home=self.home, colab_args=["status"])), 2)
        self.assertIn("install --tier 16gvram-32gram --colab-cli", screen.getvalue())


    def test_reinstall_note_says_what_a_reinstall_does(self):
        note = local_film_setup.reinstall_note
        here = {"upstream": {"path": str(self.repo)}}
        self.assertIn("git pull --ff-only", note(here))
        self.assertIn("重新下載副本", note({}))
        self.assertIn("重新下載副本", note({"upstream": {"path": str(self.repo / "gone")}}))
        self.assertNotIn("record-runtime", note(here))
        self.assertNotIn("Colab CLI", note(here))
        self.assertIn("順便更新 Colab CLI", note({**here, "mode": "colab"}))
        both = note({**here, "runtime_installed": True, "groq_pick": "enabled"})
        self.assertIn("record-runtime", both)
        self.assertIn("groq-pick", both)

    def test_shot_paths_are_not_expanded_like_upstream(self):
        self.assertEqual(local_film_setup.copy_relative(self.repo, "~/x"), self.repo / "~" / "x")
        self.assertEqual(local_film_setup.copy_relative(self.repo, "pipeline/x"), self.repo / "pipeline" / "x")


class ColabBatchRecordTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name) / "home"
        self.repo = Path(temporary.name) / "copy"
        self.pending = local_film_setup.batch_pending_file(self.home, "h3")
        self.jobs = {"000_S01": str(self.repo / "a" / "S01"), "001_S02": str(self.repo / "a" / "S02")}

    def run_batch(self, lines, code=0):
        class FakeProcess:
            stdout = iter(lines)
            terminated = False

            def wait(self):
                return code

            def terminate(self):
                FakeProcess.terminated = True

        with patch.object(local_film_setup.subprocess, "Popen", return_value=FakeProcess()), \
                patch.object(local_film_setup, "keep_awake"), patch.object(local_film_setup, "colab_env", return_value={}), \
                contextlib.redirect_stdout(io.StringIO()) as screen:
            result = local_film_setup.run_batch("colab", ["x"], self.repo, None, "h3", self.jobs, self.home)
        self.terminated = FakeProcess.terminated
        return result, screen.getvalue()

    def test_job_ids_follow_upstream_naming(self):
        jobs = local_film_setup.batch_jobs(self.repo, ["--gpu", "G4", "a/S01/spec.json", "--stop-after", "shots/a b.json"])
        self.assertEqual(list(jobs), ["000_S01", "001_a_b"])
        self.assertEqual(jobs["001_a_b"], str((self.repo / "shots" / "a b").resolve()))

    def test_record_lasts_from_upload_until_outputs_are_back(self):
        upload = "[batch] 2 鏡，上傳 1.2 MB …\n"
        result, _ = self.run_batch([upload, "   000_S01: OK 80 秒\n", "[batch] 完成 2/2 鏡，200 秒；成品已存回各 spec 旁邊。\n"])
        self.assertEqual(result, 0)
        self.assertFalse(self.pending.exists())
        result, screen = self.run_batch([upload, "下載失敗：/content/jobs/b1_out.zip\n"], code=1)
        self.assertEqual(result, 1)
        info = json.loads(self.pending.read_text(encoding="utf-8"))
        self.assertIs(info["stop_after"], False)
        self.assertEqual((info["session"], info["jobs"]), ("h3", self.jobs))
        self.assertTrue(info["after"].startswith("b"))
        self.assertIn("batch-pull", screen)
        self.assertIn("不要重跑 batch", screen)
        self.pending.unlink()
        result, _ = self.run_batch([upload, "上傳失敗：/tmp/b1.zip\n"], code=1)
        self.assertFalse(self.pending.exists())
        result, _ = self.run_batch(["開機失敗\n"], code=1)
        self.assertEqual(result, 1)
        self.assertFalse(self.pending.exists())

    def test_a_machine_that_is_gone_ends_upstream_endless_polling(self):
        lines = ["[batch] 2 鏡，上傳 1.2 MB …\n", "[batch] 查進度沒拿到回應（VM 上照常在跑），下一輪再查：[colab] Session 'h3' not found.\n",
                 "never read\n"]
        result, screen = self.run_batch(lines, code=-15)
        self.assertEqual(result, 1)
        self.assertTrue(self.terminated)
        self.assertFalse(self.pending.exists())
        self.assertIn("已經不在", screen)

    def test_gone_words_after_a_cli_update_notice_still_end_the_wait(self):
        lines = ["[batch] 2 鏡，上傳 1.2 MB …\n",
                 "[batch] 查進度沒拿到回應（VM 上照常在跑），下一輪再查：[colab] A newer version of the Colab CLI is available.\n",
                 "[colab] Run 'uv tool install -U google-colab-cli' to update.\n", "\n", "[colab] Session 'h3' not found.\n", "never read\n"]
        result, screen = self.run_batch(lines, code=-15)
        self.assertEqual(result, 1)
        self.assertTrue(self.terminated)
        self.assertIn("已經不在", screen)
        notice = ["[batch] 查進度沒拿到回應（VM 上照常在跑），下一輪再查：[colab] A newer version is available.\n",
                  "[colab] Run 'colab update --install' to upgrade in place.\n", "\n", "Error: timeout\n"]
        with patch.object(local_film_setup, "vm_setup_state", return_value=("gone", {})) as state:
            result, _ = self.run_batch(["[batch] 2 鏡，上傳 1.2 MB …\n"] + notice * 25, code=-15)
        self.assertEqual((result, state.call_count), (1, 1))

    def test_long_silence_checks_whether_the_machine_is_still_there(self):
        miss = "[batch] 查進度沒拿到回應（VM 上照常在跑），下一輪再查：Error: something long\n"
        lines = ["[batch] 2 鏡，上傳 1.2 MB …\n"] + [miss] * 25
        with patch.object(local_film_setup, "vm_setup_state", return_value=("gone", {})) as state:
            result, _ = self.run_batch(lines, code=-15)
        self.assertEqual((result, state.call_count), (1, 1))
        self.assertTrue(self.terminated)
        with patch.object(local_film_setup, "vm_setup_state", return_value=("ok", {})) as state:
            result, _ = self.run_batch(lines, code=1)
        self.assertEqual(state.call_count, 1)
        self.assertTrue(self.pending.exists())

    def test_watchdog_ends_upstream_waits_that_cannot_finish(self):
        class Proc:
            terminated = False

            def terminate(self):
                self.terminated = True

        running = ("ok", {"batch": "b1", "running": True})
        cases = (([running, ("ok", {"batch": "b1", "running": False, "done": False})], {}, "dead"),
                 ([("gone", {})], {}, "gone"),
                 ([("ok", {"batch": None}), ("ok", {"batch": None, "uploaded_age": 700})], {}, "missing"),
                 ([running], {"limit": 0}, "timeout"))
        for states, options, expected in cases:
            proc, watch = Proc(), {"why": None}
            with self.subTest(expected=expected), patch.object(local_film_setup, "batch_state", side_effect=states + [running] * 5):
                local_film_setup.batch_watchdog("colab", "h3", "b0", ["000_S01"], proc, threading.Event(), watch, every=0.001, **options)
            self.assertEqual((watch["why"], proc.terminated), (expected, True))
        proc, watch, stop = Proc(), {"why": None}, threading.Event()
        stop.set()
        local_film_setup.batch_watchdog("colab", "h3", "b0", [], proc, stop, watch, every=0.001)
        self.assertEqual((watch["why"], proc.terminated), (None, False))
        proc, watch = Proc(), {"why": None}
        finished = [("ok", {"batch": "b1", "running": False, "done": True})] * 50
        with patch.object(local_film_setup, "batch_state", side_effect=finished):
            stop = threading.Event()
            threading.Timer(0.05, stop.set).start()
            local_film_setup.batch_watchdog("colab", "h3", "b0", [], proc, stop, watch, every=0.02, limit=0)
        self.assertFalse(proc.terminated)  # DONE is written: upstream is about to download, even past the limit

    def test_watchdog_leaves_retried_uploads_and_finished_batches_alone(self):
        class Proc:
            terminated = False

            def terminate(self):
                self.terminated = True

        unpacked_late = ("ok", {"batch": None, "uploaded_age": 700})
        for watch in ({"why": None, "retry_at": local_film_setup.time.monotonic()}, {"why": None, "done": True}):
            proc = Proc()
            with self.subTest(watch=sorted(watch)), patch.object(local_film_setup, "batch_state", side_effect=[unpacked_late] * 100):
                stop = threading.Event()
                threading.Timer(0.1, stop.set).start()
                local_film_setup.batch_watchdog("colab", "h3", "b0", [], proc, stop, watch, every=0.01)
            self.assertEqual((watch["why"], proc.terminated), (None, False))

    def test_a_batch_ended_after_its_outputs_came_back_still_succeeds(self):
        result, _ = self.run_batch(["[batch] 2 鏡，上傳 1.2 MB …\n", "[batch] 完成 2/2 鏡，200 秒；成品已存回各 spec 旁邊。\n"], code=-15)
        self.assertEqual(result, 0)
        self.assertFalse(self.pending.exists())

    def test_batch_pull_stops_the_machine_when_the_batch_asked_for_it(self):
        ended = ("ok", {"batch": "b1", "running": False, "done": True})
        record = {"session": "h3", "after": "b1", "jobs": self.jobs, "started": "2026-11-11 10:00", "stop_after": True}
        for film, stop_code, called, words in ((False, 0, True, "關機了"), (False, 1, True, "關機沒有成功"), (True, 0, False, "先不關機"),
                                               (False, 0, True, "已經不在")):
            self.pending.parent.mkdir(parents=True, exist_ok=True)
            self.pending.write_text(json.dumps(record), encoding="utf-8")
            if film:
                (self.home / "film-pending").mkdir(exist_ok=True)
                (self.home / "film-pending" / "pipeline__y.json").write_text(json.dumps({"session": "h3", "film": "pipeline/y"}), encoding="utf-8")
            with self.subTest(film=film, stop_code=stop_code), patch.object(local_film_setup.time, "sleep"), \
                    patch.object(local_film_setup, "keep_awake"), patch.object(local_film_setup, "colab_env", return_value={}), \
                    patch.object(local_film_setup, "batch_state", return_value=ended), \
                    patch.object(local_film_setup, "fetch_batch_out", return_value=(list(self.jobs), {})), \
                    patch.object(local_film_setup.subprocess, "run", return_value=SimpleNamespace(
                        returncode=stop_code, stdout="[colab] Session 'h3' not found." if words == "已經不在" else "stopped", stderr="")) as run, \
                    contextlib.redirect_stdout(io.StringIO()) as screen:
                self.assertEqual(local_film_setup.cmd_colab_batch_pull(self.home, ["batch-pull"], 0, "colab"), 0)
            self.assertEqual(run.called, called)
            if called:
                self.assertEqual(run.call_args[0][0], ["colab", "stop", "-s", "h3"])
            self.assertIn(words, screen.getvalue())
            if film:  # the whole next step for this case: pull that film, then stop
                self.assertIn("colab pull pipeline/y", screen.getvalue())
                self.assertIn("拿回來後再 local_film_setup.py colab stop", screen.getvalue())
            (self.home / "film-pending" / "pipeline__y.json").unlink(missing_ok=True)
        self.pending.write_text(json.dumps(record), encoding="utf-8")
        partial = ("ok", {"batch": "b1", "running": False, "done": False})
        with patch.object(local_film_setup.time, "sleep"), patch.object(local_film_setup, "keep_awake"), \
                patch.object(local_film_setup, "batch_state", return_value=partial), \
                patch.object(local_film_setup, "fetch_batch_out", return_value=(["000_S01"], {})), \
                patch.object(local_film_setup.subprocess, "run") as run, contextlib.redirect_stdout(io.StringIO()) as screen:
            self.assertEqual(local_film_setup.cmd_colab_batch_pull(self.home, ["batch-pull"], 0, "colab"), 1)
        self.assertFalse(run.called)  # a batch that did not finish keeps its machine for the retakes
        self.assertIn("先不關機", screen.getvalue())

    def test_batch_pull_next_steps_name_the_machine(self):
        pending = local_film_setup.batch_pending_file(self.home, "x")
        pending.parent.mkdir(parents=True, exist_ok=True)
        pending.write_text(json.dumps({"session": "x", "after": "b1", "jobs": self.jobs, "started": "2026-11-11 10:00",
                                       "stop_after": True}), encoding="utf-8")
        (self.home / "film-pending").mkdir(exist_ok=True)
        (self.home / "film-pending" / "pipeline__y.json").write_text(json.dumps({"session": "x", "film": "pipeline/y"}), encoding="utf-8")
        ended = ("ok", {"batch": "b1", "running": False, "done": True})
        with patch.object(local_film_setup.time, "sleep"), patch.object(local_film_setup, "keep_awake"), \
                patch.object(local_film_setup, "batch_state", return_value=ended), \
                patch.object(local_film_setup, "fetch_batch_out", return_value=(list(self.jobs), {})), \
                patch.object(local_film_setup.subprocess, "run") as run, contextlib.redirect_stdout(io.StringIO()) as screen:
            local_film_setup.cmd_colab_batch_pull(self.home, ["--name", "x", "batch-pull"], 2, "colab")
        self.assertFalse(run.called)
        self.assertIn("colab --name x pull pipeline/y", screen.getvalue())
        self.assertIn("再 local_film_setup.py colab --name x stop", screen.getvalue())

    def test_run_batch_reports_what_the_watchdog_found(self):
        for why, kept, words in (("dead", True, "批次程式停了"), ("timeout", True, "2 小時"), ("missing", False, "沒有開始拍"),
                                 ("gone", False, "已經不在")):
            released = threading.Event()

            class Proc:
                def __init__(self):
                    def lines():
                        yield "[batch] 2 鏡，上傳 1.2 MB …\n"
                        released.wait(5)
                    self.stdout = lines()

                def wait(self):
                    return -15

                def terminate(self):
                    released.set()

            def fake_watchdog(cli, session, after, ids, proc, stop, watch, every=300):
                watch["why"] = why
                proc.terminate()

            with self.subTest(why=why), patch.object(local_film_setup.subprocess, "Popen", return_value=Proc()), \
                    patch.object(local_film_setup, "batch_watchdog", side_effect=fake_watchdog), \
                    patch.object(local_film_setup, "keep_awake"), patch.object(local_film_setup, "colab_env", return_value={}), \
                    contextlib.redirect_stdout(io.StringIO()) as screen:
                result = local_film_setup.run_batch("colab", ["x"], self.repo, None, "h3", self.jobs, self.home)
            self.assertEqual(result, 1)
            self.assertEqual(self.pending.exists(), kept)
            self.assertIn(words, screen.getvalue())
            self.pending.unlink(missing_ok=True)

    def test_batch_pull_tells_a_replaced_machine_from_an_upload_that_never_finished(self):
        now = local_film_setup.time.time()
        self.pending.parent.mkdir(parents=True, exist_ok=True)
        record = {"session": "h3", "after": "b1", "jobs": self.jobs, "epoch": now, "started": "2026-11-11 10:00"}
        for extra, code, words in (({"boot": now + 3600}, 1, "送出之後才開的"), ({"boot": now - 3600, "jobs_dir": False}, 1, "送出之後才開的"),
                                   ({"boot": now - 3600, "jobs_dir": True}, 0, "上傳完成前就停了")):
            self.pending.write_text(json.dumps(record), encoding="utf-8")
            with self.subTest(extra=extra), patch.object(local_film_setup, "batch_state", return_value=("ok", {"batch": None, **extra})), \
                    patch.object(local_film_setup, "keep_awake"), contextlib.redirect_stdout(io.StringIO()) as screen:
                self.assertEqual(local_film_setup.cmd_colab_batch_pull(self.home, ["batch-pull"], 0, "colab"), code)
            self.assertIn(words, screen.getvalue())
            self.assertFalse(self.pending.exists())

    def test_stop_and_a_new_batch_wait_for_the_record(self):
        self.assertIsNone(local_film_setup.batch_pending_error(self.home, "h3"))
        self.pending.parent.mkdir(parents=True)
        self.pending.write_text(json.dumps({"jobs": self.jobs, "started": "2026-11-11 10:00"}), encoding="utf-8")
        self.assertIn("batch-pull", local_film_setup.batch_pending_error(self.home, "h3"))
        self.assertIsNone(local_film_setup.batch_pending_error(self.home, "a"))
        self.assertIn("batch-pending/", local_film_setup.stop_pending_error(self.home, "h3"))
        self.assertIn("--name a batch-pull", local_film_setup.batch_pull_command("a"))

    def pull(self, states, made=("000_S01", "001_S02"), rest=("batch-pull",), record=True, errs=None):
        if record:
            self.pending.parent.mkdir(parents=True, exist_ok=True)
            self.pending.write_text(json.dumps({"session": "h3", "after": "b20261111_100000", "jobs": self.jobs,
                                                "started": local_film_setup.dt.datetime.now().strftime("%Y-%m-%d %H:%M")}), encoding="utf-8")
        with patch.object(local_film_setup.time, "sleep"), patch.object(local_film_setup, "keep_awake"), \
                patch.object(local_film_setup, "batch_state", side_effect=list(states)), \
                patch.object(local_film_setup, "fetch_batch_out", return_value=None if made is None else (list(made), errs or {})) as fetch, \
                contextlib.redirect_stdout(io.StringIO()) as screen:
            code = local_film_setup.cmd_colab_batch_pull(self.home, list(rest), 0, "colab")
        self.fetch_call = fetch.call_args
        return code, screen.getvalue()

    def test_batch_pull_waits_then_puts_outputs_back(self):
        running, ended = ("ok", {"batch": "b20261111_100005", "running": True}), ("ok", {"batch": "b20261111_100005", "running": False, "done": True})
        code, screen = self.pull([running, ("unreachable", {}), ended])
        self.assertEqual(code, 0)
        self.assertEqual(self.fetch_call[0][2], "b20261111_100005")
        self.assertFalse(self.pending.exists())
        self.assertIn("拿回 2 鏡", screen)
        code, screen = self.pull([("ok", {"batch": "b1", "running": False, "done": False})], made=["000_S01"],
                                 errs={"001_S02": "CUDA out of memory"})
        self.assertEqual(code, 1)
        self.assertIn("沒拍出來：001_S02", screen)
        self.assertIn("CUDA out of memory", screen)
        self.assertIn("沒有正常跑完", screen)
        code, _ = self.pull([ended], made=None)
        self.assertEqual(code, 1)
        self.assertTrue(self.pending.exists())

    def test_batch_pull_when_there_is_nothing_to_wait_for(self):
        self.assertEqual(self.pull([], record=False)[0], 0)
        code, screen = self.pull([("gone", {})])
        self.assertEqual(code, 1)
        self.assertFalse(self.pending.exists())
        code, screen = self.pull([("ok", {"batch": None})])
        self.assertEqual(code, 0)
        self.assertFalse(self.pending.exists())
        self.assertIn("可以重跑 batch", screen)
        code, _ = self.pull([("unreachable", {})] * 5)
        self.assertEqual(code, 1)
        self.assertTrue(self.pending.exists())

    def test_batch_pull_timeout_and_wait_option(self):
        running = ("ok", {"batch": "b1", "running": True})
        code, screen = self.pull([running] * 3, rest=("batch-pull", "--wait", "3"), made=["000_S01"])
        self.assertEqual(code, 1)
        self.assertTrue(self.pending.exists())
        self.assertIn("先拿回來", screen)
        self.assertIn("000_S01", screen)
        self.assertEqual(self.fetch_call[0][2], "b1")
        self.assertIn("--wait <分鐘>", screen)
        self.assertIn("約 0.4 單元", screen)
        for rest in (("batch-pull", "--wait", "0"), ("batch-pull", "extra")):
            self.assertEqual(self.pull([], rest=rest)[0], 2)

    def test_batch_outputs_land_next_to_their_specs_only(self):
        def download(cli, session, remote, local):
            with zipfile.ZipFile(local, "w") as archive:
                archive.writestr("000_S01/clip.mp4", "new")
                archive.writestr("000_S01/../evil.txt", "x")
                archive.writestr("999_X/clip.mp4", "x")
            return True

        answer = json.dumps({"made": ["000_S01"], "errs": {"001_S02": "boom"}})
        with patch.object(local_film_setup, "colab_exec", return_value=answer) as run, \
                patch.object(local_film_setup, "download_file", side_effect=download):
            self.assertEqual(local_film_setup.fetch_batch_out("colab", "h3", "b1", self.jobs), (["000_S01"], {"001_S02": "boom"}))
        sent = run.call_args[0][2]
        self.assertIn("progress.jsonl", sent)
        with tempfile.TemporaryDirectory() as temporary:  # run the VM side here: only finished jobs go into the zip
            root = Path(temporary)
            for jid, files in (("000_S01", ("clip.mp4",)), ("001_S02", ("partial.tmp",))):
                (root / "b1" / jid / "out").mkdir(parents=True)
                for name in files:
                    (root / "b1" / jid / "out" / name).write_text("x", encoding="utf-8")
            (root / "b1" / "progress.jsonl").write_text(json.dumps({"event": "job", "id": "000_S01", "ok": True}) + "\n", encoding="utf-8")
            code = sent.replace("'/content/jobs/'", repr(f"{root}/"))
            out = local_film_setup.subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True).stdout
            self.assertEqual(json.loads(out.split(local_film_setup.BATCH_MARK, 1)[1])["made"], ["000_S01"])
            with zipfile.ZipFile(root / "b1_pull.zip") as archive:
                self.assertEqual(archive.namelist(), ["000_S01/clip.mp4"])
        self.assertEqual((self.repo / "a" / "S01" / "clip.mp4").read_text(encoding="utf-8"), "new")
        self.assertFalse((self.repo / "a" / "evil.txt").exists())
        with patch.object(local_film_setup, "colab_exec", return_value=None):
            self.assertIsNone(local_film_setup.fetch_batch_out("colab", "h3", "b1", self.jobs))

    def test_batch_state_finds_the_recorded_batch(self):
        for answer, expected in ((None, "unreachable"), ("", "gone"), ('{"batch": "b1", "running": false}', "ok")):
            with self.subTest(answer=answer), patch.object(local_film_setup, "colab_exec", return_value=answer) as run:
                self.assertEqual(local_film_setup.batch_state("colab", "h3", "b20261111_100000", ["000_S01"])[0], expected)
            self.assertIn("run_batch.py", run.call_args[0][2])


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

    def test_battle_forget_hints_name_the_machine_and_folder(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            film = repo / "pipeline" / "b"
            (film / "out" / "h3" / "L01").mkdir(parents=True)
            (film / "battle.json").write_text("{}", encoding="utf-8")
            (film / "out" / "h3" / "L01" / "spec.json").write_text("{}", encoding="utf-8")
            (film / "out" / "h3" / "L01" / "clip.mp4").write_bytes(b"x")
            guard = local_film_setup.film_voice_guard
            with patch.dict(local_film_setup.os.environ, {}, clear=False):
                local_film_setup.os.environ.pop("ONLY", None)
                why = guard(repo, ["--name", "x", "film", "pipeline/b", "specs", "h3"], 2)
                self.assertIn("local_film_setup.py colab --name x forget pipeline/b out/h3/<鏡號>/clip.mp4", why)
                why = guard(repo, ["--name", "x", "film", "--env", "ONLY=L01", "pipeline/b", "specs", "h3"], 2)
                self.assertIn("local_film_setup.py colab --name x forget pipeline/b out/h3/L01/clip.mp4", why)
                self.assertNotRegex(why, r"local_film_setup\.py colab (start|stop|pull|batch-pull|forget)")

    def test_battle_dj_forget_command_runs_as_printed(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            film = repo / "pipeline" / "b"
            ming = film / "out" / "voice" / "ming"
            ming.mkdir(parents=True)
            (film / "battle.json").write_text("{}", encoding="utf-8")
            (ming / "asr_picks.json").write_text(json.dumps({"dj_open": {"needs_review": True}}), encoding="utf-8")
            (ming / "dj_open.wav").write_bytes(b"x")
            with patch.dict(local_film_setup.os.environ, {}, clear=False), \
                    patch.object(local_film_setup, "on_windows", return_value=False):
                local_film_setup.os.environ.pop("ALLOW_REVIEW", None)
                why = local_film_setup.film_voice_guard(repo, ["--name", "x", "film", "pipeline/b", "audio"], 2)
        words = local_film_setup.shlex.split(why.split("後用 ", 1)[1].split(" 清掉", 1)[0])
        self.assertEqual(words[:5], ["local_film_setup.py", "colab", "--name", "x", "forget"])
        self.assertEqual(words[5:], ["pipeline/b", "out/voice/ming/dj_open.wav", "out/voice/ming/cand/dj_open_*",
                                     "out/voice/ming/cand_trunc/dj_open_*"])
        with tempfile.TemporaryDirectory() as temporary:
            (Path(temporary) / "pipeline" / "b").mkdir(parents=True)
            self.assertIsNone(local_film_setup.forget_targets(Path(temporary), words[5:])[2])

    def test_battle_dj_hint_sends_aligned_or_paused_films_to_dj_redo(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            film = repo / "pipeline" / "b"
            ming = film / "out" / "voice" / "ming"
            ming.mkdir(parents=True)
            (film / "battle.json").write_text(json.dumps({"dj": {"lines": {"open": "開場", "verdict": "定論"}}}), encoding="utf-8")
            (film / "out" / "voice" / "ref_K.wav").write_bytes(b"designed reference")
            (ming / "asr_picks.json").write_text(json.dumps({"dj_open": {"needs_review": True}}), encoding="utf-8")
            for name in ("dj_open.wav", "dj_open_orig.wav", "dj_align.json", "dj_align_orig.json"):
                (ming / name).write_bytes(b"x")
            sha = local_film_setup.hashlib.sha256(b"x").hexdigest()
            settings = ming / "pause_settings.json"

            def guard():
                return local_film_setup.film_voice_guard(repo, ["film", "pipeline/b", "audio"], 0)

            with patch.dict(local_film_setup.os.environ, {}, clear=False), \
                    patch.object(local_film_setup, "on_windows", return_value=False):
                for key in ("ALLOW_REVIEW", "DJ_TTS"):
                    local_film_setup.os.environ.pop(key, None)
                why = guard()
                redo = local_film_setup.shlex.split(why.split("的電腦上跑：", 1)[1].split("。它會", 1)[0])
                self.assertEqual(redo[0], "python3")
                self.assertEqual(Path(redo[1]).name, "dj_redo.py")
                self.assertTrue(Path(redo[1]).is_file())
                self.assertEqual(redo[2:], [str(film.resolve()), "open"])
                self.assertIn("不要用 forget 清", why)
                self.assertNotIn("colab forget", why)
                self.assertIn("整個取代", why)
                self.assertIn("取代那台的舊資料夾", why)
                self.assertIn("在那台改過 battle.json", why)  # an edited dj.tts comes back too
                self.assertIn('--pause "open 字=秒', why)  # paused, and no saved setting yet
                settings.write_text(json.dumps({"pauses": {"open": {"args": ["開=0.3"], "wav": sha}}}), encoding="utf-8")
                self.assertNotIn("--pause", guard())  # the tool left this very recording: its setting is used
                settings.write_text(json.dumps({"pauses": {"open": {"args": ["開=0.3"], "wav": "older"}}}), encoding="utf-8")
                (ming / "dj_open_orig.wav").unlink()
                lost = guard()  # a recorded pause and no original any more: a new voice; audio would drop the pause
                self.assertIn("pause_settings.json 記著 open 的停頓", lost)
                self.assertIn(" --rebuild", lost)
                self.assertNotIn("colab forget", lost)
                settings.write_text(json.dumps({"pauses": {}, "approved": {"open": sha}}), encoding="utf-8")
                heard = guard()  # a person kept this take with --allow-review: do not send it to be recorded again
                self.assertIn("已經有人聽過", heard)
                self.assertIn("--env ALLOW_REVIEW=1", heard)
                self.assertNotIn("dj_redo.py", heard)
                both = local_film_setup.film_voice_guard(repo, ["film", "pipeline/b", "dj", "audio"], 0)
                self.assertIn("先單獨跑 dj", both)  # ALLOW_REVIEW=1 cannot ride along with dj
                (ming / "dj_verdict.wav").write_bytes(b"y")
                (ming / "asr_picks.json").write_text(json.dumps({"dj_open": {"needs_review": True}, "dj_verdict": {"needs_review": True}}),
                                                     encoding="utf-8")
                mixed = guard()
                command = local_film_setup.shlex.split(mixed.split("的電腦上跑：", 1)[1].split("。它會", 1)[0])
                self.assertEqual(command[2:], [str(film.resolve()), "verdict"])  # the take a person kept is not sent again
                self.assertIn("open 已經有人聽過留下", mixed)
                (ming / "dj_verdict.wav").unlink()
                (ming / "asr_picks.json").write_text(json.dumps({"dj_open": {"needs_review": True}}), encoding="utf-8")
                settings.write_text(json.dumps({"approved": {"open": "older"}}), encoding="utf-8")
                self.assertIn("dj_redo.py", guard())  # approved, but the file changed since
                settings.write_text(json.dumps({"pending": {"mode": "redo", "keys": ["open", "verdict"], "plan": {}, "stage": "dj"}}),
                                    encoding="utf-8")
                again = guard()
                self.assertIn("還沒做完", again)
                self.assertIn("取代那台的舊資料夾", again)  # both trips replace a whole folder
                self.assertIn("在那台改過 battle.json", again)  # an edited dj.tts comes back too
                command = local_film_setup.shlex.split(re.split(r"[（；]", again.split("接著做：", 1)[1])[0])
                self.assertEqual(command[2:], [str(film.resolve()), "open", "verdict"])
                self.assertNotIn("--allow-review", again)  # it did not stop at the ASR check
                self.assertNotIn("dj.tts", again)
                self.assertEqual(local_film_setup.shlex.split(again.split("就跑 ", 1)[1].split("。", 1)[0])[2:],
                                 [str(film.resolve()), "--abandon"])
                settings.write_text(json.dumps({"pending": {"mode": "redo", "keys": ["open", "verdict"], "plan": {}, "stage": "dj",
                                                            "failed": {"open": sha}}}), encoding="utf-8")
                stopped = guard()
                self.assertIn("--allow-review", stopped)
                self.assertIn("先改 battle.json 那幾句的 dj.tts", stopped)
                settings.write_text(json.dumps({"pending": {"mode": "redo", "keys": ["open", "verdict"], "plan": {}, "stage": "dj",
                                                            "cut": ["verdict"]}}), encoding="utf-8")
                cut = guard()
                self.assertIn("verdict，先改 battle.json 那幾句的 dj.tts", cut)  # every candidate cut short: new text first
                self.assertNotIn("--allow-review", cut)
                settings.write_text(json.dumps({"pending": {"mode": "redo", "keys": ["open", "verdict"], "plan": {}, "stage": "recording",
                                                            "failed": {"open": sha}}}), encoding="utf-8")
                self.assertNotIn("dj.tts", guard())  # stopped before the results were sorted out
                settings.write_text(json.dumps({"pending": {"mode": "redo", "keys": ["open", "verdict"], "plan": {}, "stage": "dj",
                                                            "failed": {"open": sha}, "missing": ["verdict"]}}), encoding="utf-8")
                self.assertNotIn("--allow-review", guard())  # dj_redo refuses it while a line was not recorded
                settings.write_text(json.dumps({"pending": {"mode": "redo", "keys": ["open", "verdict"], "plan": {}, "stage": "dj",
                                                            "failed": {"open": "saved again since"}}}), encoding="utf-8")
                self.assertNotIn("--allow-review", guard())  # the take changed after the stop: dj_redo refuses it
                for part in ("early", "cut"):
                    settings.write_text(json.dumps({"pending": {"mode": "redo", "keys": ["open", "verdict"], "plan": {}, "stage": "dj",
                                                                "failed": {"open": sha}, part: ["verdict"]}}), encoding="utf-8")
                    self.assertNotIn("--allow-review", guard())  # dj_redo refuses it while a line is unfinished or cut short
                for stages, stopped in ((["chars", "scenes", "frames"], False), (["audio", "specs", "h3"], True), (["dj", "audio"], True),
                                        (["audio", "cut", "review", "srt"], True), (["h3"], True), (["srt"], True)):
                    with self.subTest(stages=stages):  # an unfinished run stops every film that uses the DJ voice
                        why = local_film_setup.film_voice_guard(repo, ["film", "pipeline/b", *stages], 0)
                        self.assertEqual("還沒做完" in (why or ""), stopped)
                settings.write_text(json.dumps({"pending": {"mode": "rebuild", "plan": {}}}), encoding="utf-8")
                rebuild = guard()
                self.assertIn(" --rebuild", rebuild)
                self.assertNotIn("--allow-review", rebuild)  # dj_redo refuses it with --rebuild
                for name in ("dj_align.json", "dj_align_orig.json", "pause_settings.json"):
                    (ming / name).unlink()
                plain = guard()  # never aligned or paused: forget is enough
                self.assertIn("local_film_setup.py colab forget pipeline/b out/voice/ming/dj_open.wav", plain)
                self.assertNotIn("dj_redo.py", plain)

    def test_battle_film_waits_for_recorded_pauses_after_a_new_voice(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            film = repo / "pipeline" / "b"
            ming = film / "out" / "voice" / "ming"
            ming.mkdir(parents=True)
            (film / "battle.json").write_text(json.dumps({"dj": {"lines": {"open": "開場", "verdict": "定論"}}}), encoding="utf-8")
            for name in ("dj_open.wav", "dj_verdict.wav"):
                (ming / name).write_bytes(b"new voice")
            (film / "out" / "voice" / "ref_K.wav").write_bytes(b"the new designed voice")
            settings = ming / "pause_settings.json"
            settings.write_text(json.dumps({"pauses": {"verdict": {"args": ["下毒=0.3"], "wav": "old voice"},
                                                       "open": {"args": [], "wav": "old voice"}}}), encoding="utf-8")

            def guard(*stages, **env):
                return local_film_setup.battle_film_error(film, list(stages), env)

            with patch.object(local_film_setup, "on_windows", return_value=False), patch.dict(local_film_setup.os.environ, {}, clear=False):
                for key in ("ALLOW_REVIEW", "DJ_TTS"):
                    local_film_setup.os.environ.pop(key, None)
                self.assertTrue(local_film_setup.dj_timing_used(film))  # only the settings are left
                why = guard("audio")
                self.assertIn("pause_settings.json 記著 verdict 的停頓", why)
                self.assertIn("取代那台的舊資料夾", why)  # both trips replace a whole folder
                self.assertIn("在那台改過 battle.json", why)  # an edited dj.tts comes back too
                self.assertNotIn("open", why.split("的停頓")[0])  # a line recorded without a pause is fine
                self.assertTrue(why.endswith("--pause verdict"))  # the command ends the message, nothing glued to it
                undo = local_film_setup.shlex.split(why.split("就在那台跑：", 1)[1])
                self.assertEqual(undo[2:], [str(film.resolve()), "--rebuild", "--pause", "verdict"])
                self.assertIn("--rebuild", guard("audio", "specs", "h3"))
                self.assertIsNone(guard("dj"))  # recording the new voice comes first
                self.assertIsNone(guard("chars", "scenes", "frames"))
                self.assertIsNone(guard("audio", DJ_TTS="breezyvoice"))
                (ming / "asr_picks.json").write_text(json.dumps({"dj_open": {"needs_review": True}}), encoding="utf-8")
                failed = guard("audio")
                redo = local_film_setup.shlex.split(failed.split("的電腦用 ", 1)[1].split(" 重念", 1)[0])
                self.assertEqual(redo[2:], [str(film.resolve()), "open"])
                self.assertIn("先改 battle.json 的 dj.tts", failed)
                self.assertIn("--env ALLOW_REVIEW=1", failed)  # a person may keep the take instead
                (ming / "dj_verdict.wav").unlink()  # every candidate cut short: no take at all
                both = guard("audio")
                redo = local_film_setup.shlex.split(both.split("的電腦用 ", 1)[1].split(" 重念", 1)[0])
                self.assertEqual(redo[2:], [str(film.resolve()), "open", "verdict"])
                self.assertIn("沒過聽寫的 open 人實際聽過", both)  # a person can hear only a line that has a take
                self.assertIn("verdict 要先照上面重念出口白", both)  # --rebuild needs every take
                self.assertTrue(both.endswith("--pause verdict"))
                (ming / "asr_picks.json").unlink()
                absent = guard("audio")
                self.assertIn("有句子沒有口白（verdict）", absent)
                self.assertNotIn("人實際聽過", absent)
                (ming / "asr_picks.json").write_text(json.dumps({"dj_open": {"needs_review": True}}), encoding="utf-8")
                (ming / "dj_verdict.wav").write_bytes(b"new voice")
                ledger = json.loads(settings.read_text(encoding="utf-8"))
                ledger["approved"] = {"open": local_film_setup.hashlib.sha256(b"new voice").hexdigest()}  # a person kept it
                settings.write_text(json.dumps(ledger), encoding="utf-8")
                kept = guard("audio")
                self.assertNotIn("有句子", kept)  # nothing to record again
                self.assertIn(" --rebuild", kept)
                ledger.pop("approved")
                settings.write_text(json.dumps(ledger), encoding="utf-8")
                (ming / "dj_verdict_orig.wav").write_bytes(b"untouched")  # the pause is back
                self.assertNotIn("pause_settings.json 記著", guard("audio") or "")
                (ming / "dj_verdict_orig.wav").unlink()
                (film / "battle.json").write_text(json.dumps({"dj": {"lines": {"open": "開場", "ending": "定論"}}}), encoding="utf-8")
                self.assertNotIn("pause_settings.json 記著", guard("audio") or "")  # verdict was renamed: its setting is moot

    def test_battle_dj_stops_while_the_reference_voice_is_missing_but_lines_have_takes(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            film = repo / "pipeline" / "b"
            ming, bv = film / "out" / "voice" / "ming", film / "out" / "voice" / "bv"
            ming.mkdir(parents=True)
            (film / "battle.json").write_text(json.dumps({"dj": {"lines": {"open": "開場", "end": "收尾"}}}), encoding="utf-8")
            ref = film / "out" / "voice" / "ref_K.wav"

            def guard(*stages, **env):
                return local_film_setup.battle_film_error(film, list(stages), env, "x", "pipeline/b")

            with patch.object(local_film_setup, "on_windows", return_value=False), patch.dict(local_film_setup.os.environ, {}, clear=False):
                for key in ("ALLOW_REVIEW", "DJ_TTS"):
                    local_film_setup.os.environ.pop(key, None)
                self.assertIsNone(guard("dj"))  # a new film: upstream designs the reference, then records every line
                (ming / "dj_gone.wav").write_bytes(b"a renamed line")
                self.assertIsNone(guard("dj"))  # not in battle.json: upstream neither skips nor mixes it
                (ming / "dj_open.wav").write_bytes(b"old voice")
                why = guard("dj", "audio")  # forget took only the reference: a new one, and open skipped in the old voice
                self.assertIn("ref_K.wav 不在", why)
                self.assertIn("open 已經有口白", why)
                self.assertIn("forgotten/b/", why)
                words = local_film_setup.shlex.split(why.rsplit("先 ", 1)[1].split("，再跑 dj", 1)[0])
                self.assertEqual(words[:5], ["local_film_setup.py", "colab", "--name", "x", "forget"])
                self.assertEqual(words[5:], ["pipeline/b", "out/voice/ref_K.wav", "out/voice/ming/dj_*", "out/voice/ming/cand/dj_*",
                                             "out/voice/ming/cand_trunc/dj_*"])
                self.assertIsNone(local_film_setup.forget_targets(repo, words[5:])[2])
                self.assertNotIn("ref_K.wav 不在", guard("audio") or "")  # audio designs nothing
                ref.write_bytes(b"the voice open was recorded with")
                self.assertIsNone(guard("dj"))
                ref.unlink()
                bv.mkdir(parents=True)
                self.assertIsNone(guard("dj", DJ_TTS="breezyvoice"))  # BreezyVoice takes live in out/voice/bv
                (bv / "dj_end.wav").write_bytes(b"old voice")
                why = guard("dj", DJ_TTS="breezyvoice")
                self.assertIn("end 已經有口白", why)
                words = local_film_setup.shlex.split(why.rsplit("先 ", 1)[1].split("，再跑 dj", 1)[0])
                self.assertEqual(words[5:], ["pipeline/b", "out/voice/ref_K.wav", "out/voice/bv/dj_*", "out/voice/bv/cand/dj_*"])
                (bv / "dj_end.wav").unlink()
                (ming / "dj_align.json").write_bytes(b"{}")  # aligned: a pause may have been put in by hand
                why = guard("dj")
                dry = local_film_setup.shlex.split(why.split("的電腦跑 ", 1)[1].split("，它會列出", 1)[0])
                self.assertEqual(dry[2:], [str(film.resolve()), "--rebuild", "--dry-run"])
                words = local_film_setup.shlex.split(why.split("；再 ", 1)[1].split("，清完只跑 dj", 1)[0])
                self.assertEqual(words[5:], ["pipeline/b", "out/voice/ref_K.wav", "out/voice/ming/dj_*", "out/voice/ming/cand/dj_*",
                                             "out/voice/ming/cand_trunc/dj_*"])
                self.assertLess(why.index("--dry-run"), why.index("colab --name x forget"))  # listed before the originals are cleared
                self.assertIn("--rebuild（沒有紀錄的那幾句用 --pause 給）", why)
                self.assertIn("本機 runtime 在別台電腦的話", why)  # the dj_redo commands carry this computer's paths
                self.assertIn("取代那台的舊資料夾", why)  # a merge on the way there leaves the old voice's originals
                self.assertIn("在那台改過 battle.json", why)  # an edited dj.tts comes back too
                self.assertIn("中間不要再從這台帶", why)  # a trip between the redo and --rebuild would undo the redo
                self.assertIn("out/voice/ming 整個取代這台的", why)
                self.assertTrue(why.endswith("再跑 audio"))

    def test_battle_film_stops_on_broken_dj_notes_or_settings(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            film = repo / "pipeline" / "b"
            ming = film / "out" / "voice" / "ming"
            ming.mkdir(parents=True)
            (film / "battle.json").write_text(json.dumps({"dj": {"lines": {"open": "開場"}}}), encoding="utf-8")
            (film / "out" / "voice" / "ref_K.wav").write_bytes(b"designed reference")
            (ming / "dj_open.wav").write_bytes(b"x")
            notes, settings = ming / "asr_picks.json", ming / "pause_settings.json"

            def guard(*stages, **env):
                return local_film_setup.battle_film_error(film, list(stages), env)

            with patch.object(local_film_setup, "on_windows", return_value=False), patch.dict(local_film_setup.os.environ, {}, clear=False):
                for key in ("ALLOW_REVIEW", "DJ_TTS"):
                    local_film_setup.os.environ.pop(key, None)
                notes.write_text('{"dj_op', encoding="utf-8")  # upstream stopped while writing it
                for stages in (["audio"], ["dj"], ["audio", "specs", "h3"]):
                    with self.subTest(stages=stages):
                        why = guard(*stages)
                        self.assertIn("asr_picks.json 壞了", why)
                        self.assertIn("dj_redo.py", why)
                self.assertIsNone(guard("chars", "scenes", "frames"))
                self.assertNotIn("asr_picks.json 壞了", guard("audio", DJ_TTS="breezyvoice") or "")  # BreezyVoice keeps its own notes
                notes.write_text(json.dumps({"dj_open": {"needs_review": False}}), encoding="utf-8")
                self.assertIsNone(guard("audio"))
                for body in ("[]", "{", '"text"'):
                    with self.subTest(body=body):
                        settings.write_text(body, encoding="utf-8")
                        why = guard("audio")
                        self.assertIn("pause_settings.json 壞了", why)
                        self.assertIn(".dj_redo_backup/", why)
                notes.write_text("", encoding="utf-8")
                both = guard("dj")
                self.assertIn("pause_settings.json 壞了", both)
                self.assertIn("asr_picks.json 壞了", both)
                settings.write_text(json.dumps({"pending": {"mode": "redo", "keys": ["open"], "stage": "recording"}}), encoding="utf-8")
                why = guard("audio")  # stopped while upstream wrote asr_picks.json: the tool finishes that itself
                self.assertIn("還沒做完", why)
                self.assertNotIn("asr_picks.json 壞了", why)

    def test_battle_guard_leaves_out_renamed_lines(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            film = repo / "pipeline" / "b"
            ming = film / "out" / "voice" / "ming"
            ming.mkdir(parents=True)
            (film / "battle.json").write_text(json.dumps({"dj": {"lines": {"open": "開場", "ending": "收尾"}}}), encoding="utf-8")
            (film / "out" / "voice" / "ref_K.wav").write_bytes(b"designed reference")
            for name in ("dj_open.wav", "dj_ending.wav", "dj_end.wav", "dj_align.json", "dj_align_orig.json"):
                (ming / name).write_bytes(b"x")
            # end was renamed to ending: its old failed note is still in asr_picks.json (dj_redo.py keeps notes it does not own)
            (ming / "asr_picks.json").write_text(json.dumps({"dj_end": {"needs_review": True}, "dj_open": {"needs_review": False},
                                                             "dj_ending": {"needs_review": False}}), encoding="utf-8")

            def guard(*stages, **env):
                return local_film_setup.battle_film_error(film, list(stages), env)

            with patch.object(local_film_setup, "on_windows", return_value=False), patch.dict(local_film_setup.os.environ, {}, clear=False):
                for key in ("ALLOW_REVIEW", "DJ_TTS"):
                    local_film_setup.os.environ.pop(key, None)
                self.assertIsNone(guard("audio"))  # audio mixes only battle.json's lines
                (ming / "pause_settings.json").write_text(json.dumps({"pauses": {"open": {"args": ["開=0.3"], "wav": "old"}}}),
                                                          encoding="utf-8")
                lost = guard("audio")  # a new voice: the recorded pause has no original
                self.assertIn("pause_settings.json 記著 open 的停頓", lost)
                self.assertNotIn("有句子", lost)  # nothing to record again: end is not a line any more
                self.assertNotRegex(lost, r"dj_redo\.py \S+ end\b")
                (ming / "pause_settings.json").unlink()
                (ming / "asr_picks.json").write_text(json.dumps({"dj_end": {"needs_review": True}, "dj_open": {"needs_review": True}}),
                                                     encoding="utf-8")
                failed = guard("audio")
                redo = local_film_setup.shlex.split(failed.split("的電腦上跑：", 1)[1].split("。它會", 1)[0])
                self.assertEqual(redo[2:], [str(film.resolve()), "open"])  # the tool refuses a line battle.json does not have

    def test_battle_film_stops_audio_for_lines_with_every_candidate_cut_short(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            film = repo / "pipeline" / "b"
            ming = film / "out" / "voice" / "ming"
            ming.mkdir(parents=True)
            (film / "battle.json").write_text(json.dumps({"dj": {"lines": {"open": "開場", "end": "收尾"}}}), encoding="utf-8")
            (ming / "dj_open.wav").write_bytes(b"x")
            none = {"pick": None, "n": 0, "needs_review": True}  # upstream's note when every candidate was cut short
            (ming / "asr_picks.json").write_text(json.dumps({"dj_open": {"needs_review": False}, "dj_end": none, "dj_gone": none}),
                                                 encoding="utf-8")

            def guard(*stages, **env):
                return local_film_setup.battle_film_error(film, list(stages), env)

            with patch.object(local_film_setup, "on_windows", return_value=False), patch.dict(local_film_setup.os.environ, {}, clear=False):
                for key in ("ALLOW_REVIEW", "DJ_TTS"):
                    local_film_setup.os.environ.pop(key, None)
                plain = guard("audio")
                self.assertIn("候選全被判句尾截斷、沒有口白檔：dj_end", plain)
                self.assertNotIn("dj_gone", plain)  # no longer in battle.json
                self.assertIn("cand_trunc/dj_end_*", plain)  # its cut-short candidates go too, or dj picks them again
                self.assertNotIn("ALLOW_REVIEW", plain)  # nothing a person can hear
                self.assertIn("截斷", guard("audio", ALLOW_REVIEW="1") or "")  # ALLOW_REVIEW does not make a take
                self.assertIn("截斷", guard("audio", "specs", "h3") or "")
                self.assertIsNone(guard("chars", "scenes", "frames"))
                (ming / "dj_align.json").write_text("{}", encoding="utf-8")  # aligned: dj_redo, with the cut line in its command
                timed = guard("audio")
                command = local_film_setup.shlex.split(timed.split("的電腦上跑：", 1)[1].split("。它會", 1)[0])
                self.assertEqual(command[2:], [str(film.resolve()), "end"])
                self.assertNotIn("ALLOW_REVIEW", timed)

    def test_dj_timing_used_sees_any_trace_of_alignment_or_pauses(self):
        with tempfile.TemporaryDirectory() as temporary:
            film = Path(temporary)
            ming = film / "out" / "voice" / "ming"
            ming.mkdir(parents=True)
            self.assertFalse(local_film_setup.dj_timing_used(film))
            (ming / "dj_open_orig.wav").write_bytes(b"x")  # a pause original alone
            self.assertTrue(local_film_setup.dj_timing_used(film))
            (ming / "dj_open_orig.wav").unlink()
            (ming / "pause_settings.json").write_text(json.dumps({"pauses": {"open": {"args": [], "wav": "x"}}}), encoding="utf-8")
            self.assertFalse(local_film_setup.dj_timing_used(film))  # recorded without a pause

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



class RunPodGuardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.home, self.repo = root / "home", root / "copy"
        (self.repo / "cloud").mkdir(parents=True)
        (self.repo / "cloud" / "colab_h3.py").write_text("", encoding="utf-8")
        (self.repo / "cloud" / "runpod_h3.py").write_text("", encoding="utf-8")
        shot = self.repo / "pipeline" / "f" / "out" / "h3" / "S01"
        shot.mkdir(parents=True)
        (shot / "first.png").write_bytes(b"x")
        (shot / "spec.json").write_text(json.dumps({"first_frame": "first.png", "seed": 7}), encoding="utf-8")
        self.spec = "pipeline/f/out/h3/S01/spec.json"
        self.home.mkdir()
        self.state = {"mode": "colab", "selected_tier": "colab", "upstream": {"path": str(self.repo)}}
        self.write_state()
        self.keyfile = root / "runpod_api_key"
        self.keyfile.write_text("not-a-real-key", encoding="utf-8")
        self.keyfile.chmod(0o600)
        self.upstream_state = root / ".shanshiba_runpod.json"
        self.patches = [patch.object(local_film_setup, "RUNPOD_KEY_FILE", self.keyfile),
                        patch.object(local_film_setup, "RUNPOD_UPSTREAM_STATE", self.upstream_state)]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.tmp.cleanup()

    def write_state(self):
        (self.home / local_film_setup.STATE_FILE).write_text(json.dumps(self.state), encoding="utf-8")

    def run_runpod(self, *args, env=None, code=0):
        screen = io.StringIO()
        env = env or {}
        with patch.object(local_film_setup.os, "environ", {**{k: v for k, v in local_film_setup.os.environ.items()
                                                               if not k.startswith("RUNPOD_")}, **env}), \
                patch.object(local_film_setup.subprocess, "call", return_value=code) as call, \
                contextlib.redirect_stdout(screen):
            code = local_film_setup.main(["runpod", "--home", str(self.home), *args])
        return code, screen.getvalue(), call

    def test_free_check_runs_without_ack_or_yes(self):
        code, out, call = self.run_runpod("check")
        self.assertEqual(code, 0)
        cmd = call.call_args.args[0]
        self.assertEqual(cmd[-2:], ["cloud/runpod_h3.py", "check"])
        self.assertEqual(call.call_args.kwargs["env"]["RUNPOD_KEY_FILE"], str(self.keyfile))
        self.assertEqual(call.call_args.kwargs["cwd"], str(self.repo))

    def test_paid_needs_region_ack_then_yes(self):
        code, out, call = self.run_runpod("start", "--gpu", "pro6000")
        self.assertEqual(code, 3)
        self.assertIn("runpod-ack", out)
        call.assert_not_called()
        self.state["runpod_h3_region_ack"] = {"at": "now"}
        self.write_state()
        code, out, call = self.run_runpod("start", "--gpu", "pro6000")
        self.assertEqual(code, 3)
        self.assertIn("US$2.82", out)
        call.assert_not_called()
        code, out, call = self.run_runpod("start", "--gpu", "pro6000", "--yes")
        self.assertEqual(code, 0)
        self.assertNotIn("--yes", call.call_args.args[0])
        self.assertIn("runpod", out.split("提醒")[-1])

    def test_colab_ack_does_not_count_for_runpod(self):
        self.state["colab_h3_region_ack"] = {"at": "now"}
        self.write_state()
        code, out, call = self.run_runpod("start", "--yes")
        self.assertEqual(code, 3)
        call.assert_not_called()

    def test_batch_needs_an_explicit_stop_choice_and_drops_keep_flag(self):
        self.state["runpod_h3_region_ack"] = {"at": "now"}
        self.write_state()
        code, out, call = self.run_runpod("batch", self.spec, "--yes")
        self.assertEqual(code, 2)
        self.assertIn("--stop-after", out)
        code, out, call = self.run_runpod("batch", self.spec, "--stop-after", "--keep-running", "--yes")
        self.assertEqual(code, 2)
        code, out, call = self.run_runpod("batch", self.spec, "--keep-running", "--yes")
        self.assertEqual(code, 0)
        self.assertNotIn("--keep-running", call.call_args.args[0])
        self.assertIn("提醒", out)
        code, out, call = self.run_runpod("batch", self.spec, "--stop-after", "--yes")
        self.assertEqual(code, 0)
        self.assertIn("--stop-after", call.call_args.args[0])
        self.assertNotIn("提醒", out)

    def test_refuses_abbreviations_unknown_subcommands_and_missing_assets(self):
        for args in (["batch", self.spec, "--stop", "--yes"], ["delete"], ["check", "--gpu", "5090"],
                     ["start", "--gpu", "a100"], ["start", self.spec], ["batch", "--stop-after"]):
            code, out, call = self.run_runpod(*args)
            self.assertEqual(code, 2, args)
            call.assert_not_called()
        (self.repo / "pipeline" / "f" / "out" / "h3" / "S01" / "first.png").unlink()
        code, out, call = self.run_runpod("batch", self.spec, "--stop-after", "--yes")
        self.assertEqual(code, 2)
        self.assertIn("first.png", out)

    def test_key_file_must_exist_and_be_private(self):
        self.keyfile.rename(self.keyfile.with_suffix(".moved"))
        code, out, call = self.run_runpod("check", env={"RUNPOD_KEY_FILE": str(self.keyfile.with_suffix(".moved"))})
        self.assertEqual(code, 2)
        self.assertIn("600", out)
        self.keyfile.with_suffix(".moved").rename(self.keyfile)
        self.keyfile.chmod(0o644)
        code, out, call = self.run_runpod("check")
        self.assertEqual(code, 2)
        self.assertIn("chmod 600", out)
        self.assertNotIn("not-a-real-key", out)
        call.assert_not_called()

    def test_only_the_secrets_key_file_reaches_upstream(self):
        code, out, call = self.run_runpod("check", env={"RUNPOD_API_KEY": "zzz", "RUNPOD_KEY_FILE": "/elsewhere/key"})
        self.assertEqual(code, 0)
        env = call.call_args.kwargs["env"]
        self.assertNotIn("RUNPOD_API_KEY", env)
        self.assertEqual(env["RUNPOD_KEY_FILE"], str(self.keyfile))

    def test_unfinished_run_with_a_remembered_pod_blocks_paid_commands(self):
        self.state["runpod_h3_region_ack"] = {"at": "now"}
        self.write_state()
        code, out, call = self.run_runpod("start", "--yes", code=1)  # install failed: upstream keeps the pod and its record
        self.assertEqual(code, 1)
        self.upstream_state.write_text("{}", encoding="utf-8")
        code, out, call = self.run_runpod("batch", self.spec, "--stop-after", "--yes")
        self.assertEqual(code, 2)
        self.assertIn("另租一台", out)
        self.assertTrue(out.rstrip().count(" stop"))
        call.assert_not_called()
        code, out, call = self.run_runpod("status")  # free commands still run
        self.assertEqual(code, 0)
        self.upstream_state.unlink()  # what upstream stop does
        code, out, call = self.run_runpod("start", "--yes")
        self.assertEqual(code, 0)

    def test_a_killed_run_counts_as_unfinished(self):
        self.state["runpod_h3_region_ack"] = {"at": "now"}
        self.state["runpod_last"] = {"sub": "batch", "code": None}
        self.write_state()
        self.upstream_state.write_text("{}", encoding="utf-8")
        code, out, call = self.run_runpod("start", "--yes")
        self.assertEqual(code, 2)
        call.assert_not_called()

    def test_kept_pod_after_a_clean_run_is_reused(self):
        self.state["runpod_h3_region_ack"] = {"at": "now"}
        self.write_state()
        code, out, call = self.run_runpod("batch", self.spec, "--keep-running", "--yes")
        self.assertEqual(code, 0)
        self.upstream_state.write_text("{}", encoding="utf-8")
        code, out, call = self.run_runpod("batch", self.spec, "--stop-after", "--yes")
        self.assertEqual(code, 0)
        call.assert_called_once()

    def test_disk_and_batch_size_limits(self):
        for args in (["start", "--disk", "²"], ["start", "--disk", "40"],
                     ["batch", *([self.spec] * (local_film_setup.BATCH_MAX_SPECS + 1)), "--stop-after"]):
            code, out, call = self.run_runpod(*args)
            self.assertEqual(code, 2, args)
            call.assert_not_called()

    def test_old_copy_without_runpod_tool_stops(self):
        (self.repo / "cloud" / "runpod_h3.py").unlink()
        code, out, call = self.run_runpod("check")
        self.assertEqual(code, 2)
        self.assertIn("install --tier colab", out)
        call.assert_not_called()


if __name__ == "__main__":
    unittest.main()
