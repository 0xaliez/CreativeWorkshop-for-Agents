"""Provider tests for the stretchystudio adapter (runs inside its own environment)."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ADAPTER = os.path.join(os.path.dirname(HERE), "src", "adapter.py")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
CHARACTER = os.path.join(ROOT, "conformance", "fixtures", "layered", "character.psd")


class StretchyStudioTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def invoke(self, path, **settings):
        req = {"jsonrpc": "2.0", "id": 1, "method": "invoke", "params": {
            "capability": "animation.rig-2d.from-layers@1", "settings": settings,
            "inputs": {"character": {"path": path, "format": "psd"}}, "output_dir": self.tmp}}
        env = {**os.environ, "PYTHONUTF8": "1",
               "CW_SOURCE_DIR": os.path.join(os.path.dirname(os.path.dirname(sys.executable)), "source")}
        out = subprocess.run([sys.executable, "-I", "-X", "utf8", ADAPTER], input=json.dumps(req) + "\n",
                             capture_output=True, text=True, encoding="utf-8", env=env).stdout
        return json.loads(out)

    def test_rigs_the_sample_character(self):
        rig = self.invoke(CHARACTER, name="Hero")["result"]["outputs"]["rig"]
        with zipfile.ZipFile(rig["path"]) as z:
            doc = json.loads(z.read("rig.json"))
            self.assertTrue(all(layer["file"] in z.namelist() for layer in doc["layers"]))
        bones = {b["name"]: b for b in doc["bones"]}
        self.assertEqual(doc["format"], "cw-rig-2d@1")
        self.assertEqual(doc["name"], "Hero")
        self.assertEqual(len(doc["layers"]), 17)
        for name in ("hips", "torso", "neck", "head", "arm_l", "hand_r", "thigh_l", "foot_tip_r"):
            self.assertIn(name, bones)
        # the character's left is on the image's right; joints run top to bottom
        self.assertGreater(bones["hand_l"]["x"], bones["hand_r"]["x"])
        self.assertLess(bones["head"]["y"], bones["hips"]["y"])
        self.assertLess(bones["calf_l"]["y"], bones["foot_l"]["y"])
        parts = {layer["name"]: layer["bone"] for layer in doc["layers"]}
        self.assertEqual(parts["Head"], "head")
        self.assertEqual(parts["Foot L"], "foot_l")
        self.assertEqual(doc["warnings"], [])

    def test_joints_sit_where_pieces_meet(self):
        rig = self.invoke(CHARACTER)["result"]["outputs"]["rig"]
        with zipfile.ZipFile(rig["path"]) as z:
            doc = json.loads(z.read("rig.json"))
        bones = {b["name"]: b for b in doc["bones"]}
        # sample art: upper arm L spans x 385-430, y 250-400; forearm L starts at y 390; thigh L at y 480
        self.assertTrue(385 <= bones["arm_l"]["x"] <= 430 and bones["arm_l"]["y"] <= 260)
        self.assertTrue(385 <= bones["forearm_l"]["y"] <= 400)
        self.assertTrue(475 <= bones["thigh_l"]["y"] <= 485)
        parts = {layer["name"]: layer["bone"] for layer in doc["layers"]}
        self.assertEqual((parts["Upper Arm L"], parts["Forearm L"], parts["Shin R"]), ("arm_l", "forearm_l", "calf_r"))

    def test_unnamed_layers_teach_the_fix(self):
        from PIL import Image
        from psd_tools import PSDImage
        from psd_tools.api.layers import PixelLayer
        psd = PSDImage.new("RGBA", (64, 64))
        for i in range(3):
            psd.append(PixelLayer.frompil(Image.new("RGBA", (8, 8), (255, 0, 0, 255)), psd, f"Layer {i}", 8 * i, 8 * i))
        path = os.path.join(self.tmp, "unnamed.psd")
        psd.save(path)
        error = self.invoke(path)["error"]["data"]
        self.assertEqual(error["code"], "input.invalid")
        self.assertIn("hand L", error["message"])


if __name__ == "__main__":
    unittest.main()
