"""Provider tests — run inside the provider's own environment, against the protocol only.

    .cw/envs/vtracer/bin/python -I providers/vtracer/tests/test_adapter.py
"""
import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADAPTER = os.path.join(HERE, "src", "adapter.py")
FIXTURE = os.path.join(HERE, "..", "..", "conformance", "fixtures", "image", "landscape.png")


class Adapter(unittest.TestCase):
    def invoke(self, capability, settings, output_dir):
        request = {"jsonrpc": "2.0", "id": 1, "method": "invoke", "params": {
            "capability": capability, "settings": settings,
            "inputs": {"image": {"path": os.path.abspath(FIXTURE), "format": "png"}}, "output_dir": output_dir}}
        out = subprocess.run([sys.executable, "-I", ADAPTER], input=json.dumps(request) + "\n",
                             capture_output=True, text=True).stdout
        return json.loads(out)

    def test_traces_to_svg_with_the_same_size(self):
        import tempfile
        settings = {"palette": "color", "curves": "smooth", "ignore_specks": 4, "color_detail": 6}
        out = self.invoke("image.vectorize.trace@1", settings, tempfile.mkdtemp())["result"]["outputs"]["vector"]
        self.assertTrue(open(out["path"]).read().lstrip().startswith("<?xml") or "<svg" in open(out["path"]).read())
        self.assertEqual((out["props"]["width"], out["props"]["height"]), (480, 320))
        self.assertGreater(out["props"]["paths"], 0)

    def test_unsupported_capability_is_an_error_not_a_crash(self):
        self.assertEqual(self.invoke("image.adjust.invert@1", {}, "/tmp")["error"]["data"]["code"], "provider.unsupported")


if __name__ == "__main__":
    unittest.main()
