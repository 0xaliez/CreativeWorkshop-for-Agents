"""Provider tests, run inside the tool's own environment.

    .cw/envs/faster-whisper/bin/python -I providers/faster-whisper/tests/test_adapter.py
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
ADAPTER = os.path.join(ROOT, "providers", "faster-whisper", "src", "adapter.py")
SPEECH = os.path.join(ROOT, "conformance", "fixtures", "audio", "speech.flac")
TONE = os.path.join(ROOT, "conformance", "fixtures", "audio", "tone.wav")
sys.path.insert(0, os.path.dirname(ADAPTER))
import adapter  # noqa: E402


class Transcribe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        calls = [(SPEECH, {"language": "auto"}), (TONE, {}), (TONE, {"language": "klingon"})]
        lines = "".join(json.dumps({"jsonrpc": "2.0", "id": i, "method": "invoke", "params": {
            "capability": "audio.transcribe.subtitles@1", "inputs": {"audio": {"path": path}},
            "settings": settings, "output_dir": tempfile.mkdtemp(dir=cls.tmp.name)}}) + "\n"
            for i, (path, settings) in enumerate(calls))
        out = subprocess.run([sys.executable, "-I", "-X", "utf8", ADAPTER], input=lines, capture_output=True,
                             text=True, encoding="utf-8").stdout
        cls.replies = [json.loads(line) for line in out.splitlines()]

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def text(self, i):
        with open(self.replies[i]["result"]["outputs"]["subtitle"]["path"], encoding="utf-8") as f:
            return f.read()

    def test_hears_the_words_and_when_each_is_said(self):
        vtt = self.text(0)
        plain = re.sub(r"<[^>]+>", "", vtt)
        self.assertIn("fellow Americans", plain)
        self.assertIn("country can do for you", plain)
        starts = [float(m) for m in re.findall(r"^00:00:(\d\d\.\d{3}) -->", vtt, re.M)]
        # Kennedy pauses until 3.29 s before "ask not", and until 8.18 s before "ask what you can do"
        for spoken in (3.29, 8.18):
            self.assertTrue(any(abs(s - spoken) < 0.1 for s in starts), (spoken, starts))
        self.assertEqual(self.replies[0]["result"]["outputs"]["subtitle"]["props"]["language"], "en")

    def test_invents_nothing_when_nobody_speaks(self):
        self.assertEqual(self.text(1).strip(), "WEBVTT")

    def test_an_unknown_language_gets_a_fix(self):
        self.assertIn("auto", self.replies[2]["error"]["data"]["fix"])


class Layout(unittest.TestCase):
    def words(self, text):
        return [(" " + w, i * .3, i * .3 + .3) for i, w in enumerate(text.split())]

    def test_no_word_is_left_alone_on_a_line(self):
        lines = adapter.group(self.words("Every word lights up exactly when you say it."), 42)
        self.assertEqual(len(lines), 2)
        self.assertGreaterEqual(min(len(line) for line in lines), 3)

    def test_lines_fit_and_break_at_sentences(self):
        lines = adapter.group(self.words("That's it. " + "one two three four five six " * 5), 30)
        self.assertEqual("".join(w[0] for w in lines[0]).strip(), "That's it.")
        self.assertTrue(all(len("".join(w[0] for w in line).strip()) <= 30 for line in lines))

    def test_words_move_onto_the_pause_between_them(self):
        moved = adapter.snap([(" hours", 0.8, 1.9), (" every", 1.9, 2.3)], [(0.5, 1.25), (1.75, 2.3)])
        self.assertEqual((moved[0][2], moved[1][1]), (1.25, 1.75))


if __name__ == "__main__":
    unittest.main()
