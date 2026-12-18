"""Provider tests: run inside the provider's own environment, against the protocol only.

    .cw/envs/pillow/bin/python -I providers/pillow/tests/test_adapter.py
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

ADAPTER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "adapter.py")


class Adapter(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.rgba = os.path.join(self.dir, "in.png")
        image = Image.new("RGBA", (40, 20), (10, 20, 30, 255))
        image.putpixel((0, 0), (0, 0, 0, 0))                  # one transparent pixel
        image.save(self.rgba)

    def call(self, *requests):
        lines = "".join(json.dumps({"jsonrpc": "2.0", "id": i, **r}) + "\n" for i, r in enumerate(requests))
        out = subprocess.run([sys.executable, "-I", ADAPTER], input=lines, capture_output=True, text=True).stdout
        return [json.loads(line) for line in out.splitlines()]

    def png(self, name, image):
        path = os.path.join(self.dir, name)
        image.save(path, "PNG")
        return path

    def invoke(self, capability, settings=None, path=None):
        return self.call({"method": "invoke", "params": {"capability": capability, "settings": settings or {},
                          "inputs": {"image": {"path": path or self.rgba, "format": "png"}},
                          "output_dir": self.dir}})[0]

    def test_describe_lists_bindings(self):
        result = self.call({"method": "describe"})[0]["result"]
        self.assertEqual(result["provider"], "pillow")
        self.assertIn("image.adjust.invert@1", result["bindings"])

    def test_invert_keeps_transparency(self):
        out = self.invoke("image.adjust.invert@1")["result"]["outputs"]["image"]
        image = Image.open(out["path"])
        self.assertEqual(image.getpixel((0, 0))[3], 0)
        self.assertEqual(image.getpixel((1, 1)), (245, 235, 225, 255))

    def test_jpeg_flattens_transparency_onto_white(self):
        out = self.invoke("image.format.convert@1", {"format": "jpeg", "quality": 90})["result"]["outputs"]["image"]
        self.assertEqual(Image.open(out["path"]).mode, "RGB")

    def test_crop_by_box_keeps_only_that_rectangle(self):
        out = self.invoke("image.geometry.crop@1", {"box": "4, 2, 10, 6", "aspect": 1, "gravity": "center"})
        image = Image.open(out["result"]["outputs"]["image"]["path"])
        self.assertEqual(image.size, (10, 6))
        self.assertEqual(image.getpixel((0, 0)), (10, 20, 30, 255))

    def test_crop_by_box_is_clamped_to_the_image(self):
        out = self.invoke("image.geometry.crop@1", {"box": "-5,-5,12,9", "aspect": 1, "gravity": "center"})
        self.assertEqual(Image.open(out["result"]["outputs"]["image"]["path"]).size, (7, 4))

    def test_crop_by_aspect_and_gravity(self):
        left = self.invoke("image.geometry.crop@1", {"box": "", "aspect": 1, "gravity": "top-left"})
        image = Image.open(left["result"]["outputs"]["image"]["path"])
        self.assertEqual(image.size, (20, 20))
        self.assertEqual(image.getpixel((0, 0))[3], 0)         # the transparent corner was kept
        right = self.invoke("image.geometry.crop@1", {"box": "", "aspect": 1, "gravity": "bottom-right"})
        self.assertEqual(Image.open(right["result"]["outputs"]["image"]["path"]).getpixel((0, 0)), (10, 20, 30, 255))

    def test_crop_to_wide_aspect_keeps_the_full_height(self):
        out = self.invoke("image.geometry.crop@1", {"box": "", "aspect": 16 / 9, "gravity": "center"})
        self.assertEqual(Image.open(out["result"]["outputs"]["image"]["path"]).size, (36, 20))

    def test_crop_rejects_a_box_that_misses_the_image(self):
        response = self.invoke("image.geometry.crop@1", {"box": "100,100,10,10", "aspect": 1, "gravity": "center"})
        self.assertEqual(response["error"]["data"]["code"], "provider.failed")
        self.assertIn("does not overlap", response["error"]["message"])

    def test_flip_mirrors_each_direction(self):
        across = self.invoke("image.geometry.flip@1", {"direction": "horizontal"})["result"]["outputs"]["image"]
        image = Image.open(across["path"])
        self.assertEqual(image.getpixel((39, 0))[3], 0)
        self.assertEqual(image.getpixel((0, 0)), (10, 20, 30, 255))
        down = self.invoke("image.geometry.flip@1", {"direction": "vertical"})["result"]["outputs"]["image"]
        self.assertEqual(Image.open(down["path"]).getpixel((0, 19))[3], 0)

    def test_trim_removes_a_solid_border(self):
        picture = Image.new("RGB", (40, 20), (255, 255, 255))
        picture.paste(Image.new("RGB", (20, 10), (200, 0, 0)), (10, 5))
        path = self.png("bordered.png", picture)
        out = self.invoke("image.geometry.trim@1", {"tolerance": 0}, path)["result"]["outputs"]["image"]
        self.assertEqual(Image.open(out["path"]).size, (20, 10))

    def test_trim_removes_transparent_margins(self):
        picture = Image.new("RGBA", (40, 20), (0, 0, 0, 0))
        picture.paste(Image.new("RGBA", (20, 10), (10, 20, 30, 255)), (8, 4))
        path = self.png("margin.png", picture)
        out = self.invoke("image.geometry.trim@1", {"tolerance": 0}, path)["result"]["outputs"]["image"]
        self.assertEqual(Image.open(out["path"]).size, (20, 10))

    def test_unsupported_capability_is_an_error_not_a_crash(self):
        response = self.invoke("image.nope@1")
        self.assertEqual(response["error"]["data"]["code"], "provider.unsupported")


if __name__ == "__main__":
    unittest.main()
