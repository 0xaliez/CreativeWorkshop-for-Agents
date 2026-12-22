"""Provider tests for ImageHash adapter."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
ADAPTER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "adapter.py")
IMG = os.path.join(ROOT, "conformance", "fixtures", "image", "landscape.png")


class ImageHashTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def call(self, *requests):
        lines = "".join(json.dumps({"jsonrpc": "2.0", "id": i, **r}) + "\n" for i, r in enumerate(requests))
        env = {**os.environ, "PYTHONUTF8": "1"}
        out = subprocess.run([sys.executable, "-I", "-X", "utf8", ADAPTER], input=lines, capture_output=True, text=True,
                             encoding="utf-8", env=env).stdout
        return [json.loads(line) for line in out.splitlines()]

    def test_perceptual_hashes(self):
        res = self.call({"method": "invoke", "params": {
            "capability": "image.analyze.perceptual-hash@1", "settings": {"hash_size": 8},
            "inputs": {"image": {"path": IMG, "format": "png"}}, "output_dir": self.tmp,
        }})[0]["result"]["outputs"]["hashes"]
        for key in ("phash", "dhash", "ahash", "whash"):
            self.assertEqual(len(res["props"][key]), 16)

    def test_transparent_images_hash_their_visible_shape(self):
        hashes = []
        for name, box in (("left", (4, 4, 28, 28)), ("right", (36, 36, 60, 60))):
            path = os.path.join(self.tmp, f"{name}.png")
            im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
            ImageDraw.Draw(im).ellipse(box, fill=(0, 0, 0, 255))
            im.save(path)
            res = self.call({"method": "invoke", "params": {
                "capability": "image.analyze.perceptual-hash@1", "settings": {},
                "inputs": {"image": {"path": path, "format": "png"}}, "output_dir": self.tmp,
            }})[0]["result"]["outputs"]["hashes"]["props"]
            hashes.append(res["phash"])
        self.assertNotEqual(hashes[0], hashes[1])

    def test_invalid_wavelet_grid_lists_supported_sizes(self):
        res = self.call({"method": "invoke", "params": {
            "capability": "image.analyze.perceptual-hash@1", "settings": {"hash_size": 12},
            "inputs": {"image": {"path": IMG, "format": "png"}}, "output_dir": self.tmp,
        }})[0]
        self.assertIn("4, 8, 16", res["error"]["message"])


if __name__ == "__main__":
    unittest.main()
