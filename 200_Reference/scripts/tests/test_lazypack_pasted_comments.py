#!/usr/bin/env python3
"""Hand-written shell fences in the LazyPack are pasted into a terminal as they stand.

macOS opens zsh, where an interactive shell does not treat `#` as a comment: a line that
starts with `#` runs a command named `#`, and `command  # note` hands the note to the
command as extra arguments. So the notes live in the prose around a fence, never inside it.
Embedded skills and scripts are files, not pasted commands, and are left out.

Not covered: a fence without a language, or with one that is not a shell (`text`, `powershell`), is not read, so a
command pasted from such a fence is not checked. Give every fence of commands a shell language.
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

PACK = Path(__file__).resolve().parents[2] / "lazy-pack"
FENCE = re.compile(r"^(\s*)(`{3,}|~{3,})\s*([\w+-]*)(?:[ \t]+[^`]*)?$")   # a fence may carry words after its language
EMBEDDED = re.compile(r"<!-- BEGIN EMBEDDED_(SKILLS|SCRIPT:[^ ]+) -->.*?<!-- END EMBEDDED_\1 -->", re.DOTALL)
HEREDOC = re.compile(r"<<-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1")
SHELLS = ("bash", "sh", "zsh", "shell", "console")


def shell_fences(text: str):
    """(first body line number, body lines) of every shell fence outside the embedded parts."""
    text = EMBEDDED.sub(lambda found: "\n" * found.group(0).count("\n"), text)
    lines = text.split("\n")
    index = 0
    while index < len(lines):
        found = FENCE.match(lines[index])
        if not found:
            index += 1
            continue
        mark, language = found.group(2), found.group(3)
        close = re.compile(r"^\s*" + re.escape(mark[0]) + "{" + str(len(mark)) + r",}\s*$")
        end = index + 1
        while end < len(lines) and not close.match(lines[end]):
            end += 1
        if language in SHELLS:
            yield index + 2, lines[index + 1:end]
        index = end + 1


def trailing_comment(row: str) -> bool:
    """True when a `#` starts a word outside quotes, after some command text."""
    quote, before = None, " "
    for char in row.strip():
        if quote:
            quote = None if char == quote else quote
        elif char in "'\"":
            quote = char
        elif char == "#" and before in " \t;&|()":
            return True
        before = char
    return False


def comments(body: list) -> list:
    """(offset, kind, row) for each comment the pasting shell itself would read."""
    first = next((row.strip() for row in body if row.strip()), "")
    if first.startswith("#!"):
        return []  # the content of a file, not commands to paste
    found, closing = [], None
    for offset, row in enumerate(body):
        if closing is not None:  # here-document bodies go to the command, not the shell
            closing = None if row.strip() == closing else closing
            continue
        if row.strip().startswith("#"):
            found.append((offset, "whole line", row))
        elif trailing_comment(row):
            found.append((offset, "end of line", row))
        opened = HEREDOC.search(row)
        if opened:
            closing = opened.group(2)
    return found


def open_here_documents(body: list) -> list:
    """The closing words of here-documents that begin in this fence and do not end in it.

    A here-document whose text holds a fence of its own ends the outer fence early on the page: what is shown
    stops halfway and a paste waits for input. The outer fence then needs more backticks than the inner one."""
    first = next((row.strip() for row in body if row.strip()), "")
    if first.startswith("#!"):
        return []
    closing, left = None, []
    for row in body:
        if closing is not None:
            closing = None if row.strip() == closing else closing
            continue
        opened = HEREDOC.search(row)
        if opened:
            closing = opened.group(2)
    if closing is not None:
        left.append(closing)
    return left


class DetectorTest(unittest.TestCase):
    def test_both_kinds_are_found(self):
        body = ["# 先檢查", "tool check   # 不夠就停", "tool plan"]
        self.assertEqual([(0, "whole line"), (1, "end of line")], [hit[:2] for hit in comments(body)])

    def test_hash_inside_quotes_words_and_here_documents_is_not_a_comment(self):
        body = ["echo '# 標題' \"a # b\"", "echo ${#name} $# a#b", "cat > f <<'EOF'", "# 檔案內容", "x  # y", "EOF"]
        self.assertEqual([], comments(body))

    def test_a_script_body_is_left_alone(self):
        self.assertEqual([], comments(["#!/usr/bin/env bash", "# 說明", "run  # note"]))

    def test_embedded_parts_are_left_out(self):
        text = ("```bash\nls\n```\n<!-- BEGIN EMBEDDED_SKILLS -->\n```bash\n# inside\n```\n"
                "<!-- END EMBEDDED_SKILLS -->\n")
        self.assertEqual([(2, ["ls"])], list(shell_fences(text)))


    def test_comments_glued_to_an_operator_or_a_bracket_are_found(self):
        self.assertEqual(["end of line", "end of line"], [hit[1] for hit in comments(["a &&# note", "(cd x; ls)# note"])])

    def test_a_fence_with_words_after_its_language_is_read_and_does_not_shift_the_next(self):
        text = "```bash title=\"setup\"\nls  # a\n```\ntext\n~~~bash\npwd\n~~~\n"
        self.assertEqual([(2, ["ls  # a"]), (6, ["pwd"])], list(shell_fences(text)))

    def test_a_here_document_cut_off_by_an_inner_fence_is_found(self):
        text = "```bash\ncat > f <<'EOF'\n## title\n```bash\nls\n```\nEOF\n```\n"
        self.assertEqual([["EOF"]], [open_here_documents(body) for _, body in shell_fences(text)][:1])
        fixed = "````bash\ncat > f <<'EOF'\n## title\n```bash\nls\n```\nEOF\n````\n"
        self.assertEqual([[]], [open_here_documents(body) for _, body in shell_fences(fixed)])


class HandWrittenFencesTest(unittest.TestCase):
    def test_every_here_document_ends_inside_its_fence(self):
        found = []
        for item in sorted(PACK.glob("*.md")):
            for line, body in shell_fences(item.read_text(encoding="utf-8")):
                for word in open_here_documents(body):
                    found.append(f"{item.name}:{line}: here-document {word} does not end inside this fence")
        self.assertEqual([], found, "外層區塊改用比內層多的反引號：\n" + "\n".join(found))

    def test_no_comment_is_left_inside_a_pasted_shell_fence(self):
        found = []
        for item in sorted(PACK.glob("*.md")):
            for line, body in shell_fences(item.read_text(encoding="utf-8")):
                for offset, kind, row in comments(body):
                    found.append(f"{item.name}:{line + offset}: {kind}: {row.strip()[:100]}")
        self.assertEqual([], found, "把說明搬到區塊外面的文字：\n" + "\n".join(found))


if __name__ == "__main__":
    unittest.main()
