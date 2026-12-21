"""stretchystudio provider: speaks provider-protocol@1 (JSON-RPC 2.0, one JSON object per line on stdio).

The joints come from Stretchy Studio's own code: src/io/armatureOrganizer.js, fetched alone at a
pinned commit and run unchanged in an embedded V8 (mini-racer). psd-tools reads the layers.
This file only translates: artist layer names to Stretchy Studio's part tags, and its keypoints
to the tool-neutral Rig (rig.json plus one PNG per layer).
"""
import json
import os
import re
import sys
import zipfile

PROVIDER = "stretchystudio"
RIG_FORMAT = "cw-rig-2d@1"

# Artist words → Stretchy Studio part tags (the names See-through writes). Sides are added after.
WORDS = {
    "face": "face", "head": "face", "skull": "face",
    "hair": "front hair", "fringe": "front hair", "bangs": "front hair",
    "hat": "headwear", "cap": "headwear", "helmet": "headwear", "headwear": "headwear",
    "neck": "neck", "scarf": "neckwear", "collar": "neckwear",
    "torso": "topwear", "body": "topwear", "chest": "topwear", "shirt": "topwear", "jacket": "topwear",
    "trunk": "topwear", "topwear": "topwear", "top": "topwear",
    "hips": "bottomwear", "hip": "bottomwear", "pelvis": "bottomwear", "pants": "bottomwear",
    "skirt": "bottomwear", "shorts": "bottomwear", "waist": "bottomwear", "bottomwear": "bottomwear",
    "hand": "handwear", "hands": "handwear", "fist": "handwear", "palm": "handwear", "glove": "handwear",
    "handwear": "handwear",
    "leg": "legwear", "legs": "legwear", "thigh": "legwear", "shin": "legwear", "calf": "legwear",
    "legwear": "legwear",
    "foot": "footwear", "feet": "footwear", "shoe": "footwear", "boot": "footwear", "footwear": "footwear",
    "eye": "eyewhite", "eyes": "eyewhite", "brow": "eyebrow", "eyebrow": "eyebrow", "iris": "irides",
    "pupil": "irides", "ear": "ears", "ears": "ears", "nose": "nose", "mouth": "mouth",
    "tail": "tail", "wing": "wings", "wings": "wings",
}
SIDED = {"handwear", "legwear", "footwear", "eyewhite", "eyebrow", "irides", "ears"}
LEFT, RIGHT = {"l", "left", "lft", "lt"}, {"r", "right", "rgt", "rt"}
HEAD_TAGS = {"face", "front hair", "back hair", "headwear", "nose", "mouth", "eyewear", "earwear"}
ROLE_TO_BONE = {"root": "hips", "torso": "torso", "neck": "neck", "head": "head", "eyes": "head",
                "leftArm": "hand_l", "rightArm": "hand_r", "leftLeg": "thigh_l", "rightLeg": "thigh_r"}


def _source_file():
    src = os.environ.get("CW_SOURCE_DIR") or os.path.join(os.path.dirname(os.path.dirname(sys.executable)), "source")
    path = os.path.join(src, "src", "io", "armatureOrganizer.js")
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Stretchy Studio code not found at {path}; run `cw add stretchystudio`")
    return path


class Upstream:
    """armatureOrganizer.js, unchanged except that ES `export` keywords become plain declarations."""

    def __init__(self):
        from py_mini_racer import MiniRacer
        with open(_source_file(), encoding="utf-8") as f:
            code = re.sub(r"^export (?=(?:const|let|function|async function) )", "", f.read(), flags=re.M)
        self.js = MiniRacer()
        self.js.eval(code)

    def call(self, expr, **args):
        names = ", ".join(args)
        values = ", ".join(json.dumps(v) for v in args.values())
        return json.loads(self.js.eval(f"(function({names}) {{ return JSON.stringify({expr}); }})({values})"))


def _tag_name(name):
    """'Hand L', 'left_foot', 'R.Thigh' → 'handwear-l', 'footwear-l', 'legwear-r'. Unknown names pass through."""
    tokens = [t for t in re.split(r"[\s_\-.()\[\]]+|(?<=[a-z])(?=[A-Z])", name.strip()) if t]
    low = [t.lower() for t in tokens]
    side = next(("l" if t in LEFT else "r" for t in low if t in LEFT | RIGHT), None)
    if "back" in low and "hair" in low:
        return "back hair"
    for t in low:
        tag = WORDS.get(t) or WORDS.get(t.rstrip("s"))
        if tag:
            return f"{tag}-{side}" if side and tag in SIDED else tag
    return name


def _parts(psd):
    """Visible leaf layers, top of the stack first. A group named like a body part counts as one part."""
    out = []

    def walk(node):
        for layer in reversed(list(node)):          # psd-tools lists bottom first
            if not layer.is_visible():
                continue
            l, t, r, b = layer.bbox
            if layer.is_group() and _tag_name(layer.name) == layer.name:
                walk(layer)
                continue
            if r <= l or b <= t:
                continue
            image = layer.composite() if layer.is_group() else (layer.topil() or layer.composite())
            if image is None:
                continue
            out.append({"name": layer.name, "x": l, "y": t, "width": r - l, "height": b - t,
                        "image": image.convert("RGBA")})
    walk(psd)
    return out


def _union(boxes):
    x0 = min(b["x"] for b in boxes)
    y0 = min(b["y"] for b in boxes)
    x1 = max(b["x"] + b["width"] for b in boxes)
    y1 = max(b["y"] + b["height"] for b in boxes)
    return {"x": x0, "y": y0, "width": x1 - x0, "height": y1 - y0}


def _swap(tag):
    return tag[:-2] + ("-r" if tag.endswith("-l") else "-l") if tag and tag[-2:] in ("-l", "-r") else tag


def _bones(kp, footprint, height):
    """Upstream keypoints → a bone chain per limb, the shape every 2D rigger uses."""
    def pt(p):
        return {"x": round(p["x"], 2), "y": round(p["y"], 2)}

    def below(p, box, fallback):
        if box:
            return {"x": box["x"] + box["width"] / 2, "y": box["y"] + box["height"]}
        return {"x": p["x"], "y": min(height, p["y"] + fallback)}

    bones, warnings = [], []
    add = lambda name, parent, p, limb, side="": bones.append(
        {"name": name, "parent": parent, **pt(p), "limb": limb, "side": side})
    hips = {"x": (kp["lHip"]["x"] + kp["rHip"]["x"]) / 2, "y": (kp["lHip"]["y"] + kp["rHip"]["y"]) / 2}
    add("hips", None, hips, "spine")
    add("torso", "hips", kp["waist"], "spine")
    add("neck", "torso", kp["neck"], "spine")
    add("head", "neck", kp["headBase"], "spine")
    head = footprint.get("head")
    tip = {"x": kp["headBase"]["x"], "y": head["y"]} if head else \
        {"x": kp["midEye"]["x"], "y": 2 * kp["midEye"]["y"] - kp["headBase"]["y"]}
    add("head_tip", "head", tip, "spine")
    for s, side in (("l", "L"), ("r", "R")):
        S = s.upper()
        if f"{s}Wrist" in kp:
            add(f"arm_{s}", "torso", kp[f"{s}Shoulder"], "arm", side)
            add(f"forearm_{s}", f"arm_{s}", kp[f"{s}Elbow"], "arm", side)
            add(f"hand_{s}", f"forearm_{s}", kp[f"{s}Wrist"], "arm", side)
            add(f"hand_tip_{s}", f"hand_{s}", below(kp[f"{s}Wrist"], footprint.get(f"handwear-{s}"), 0.05 * height), "arm", side)
        else:
            warnings.append(f"No {'left' if s == 'l' else 'right'} hand found, so no {'left' if s == 'l' else 'right'} arm. "
                            f"Name the layer 'hand {S}'.")
        if f"{s}Ankle" in kp:
            add(f"thigh_{s}", "hips", kp[f"{s}Hip"], "leg", side)
            add(f"calf_{s}", f"thigh_{s}", kp[f"{s}Knee"], "leg", side)
            add(f"foot_{s}", f"calf_{s}", kp[f"{s}Ankle"], "leg", side)
            foot = footprint.get(f"footwear-{s}")
            toe = below(kp[f"{s}Ankle"], foot, 0.03 * height) if foot else below(kp[f"{s}Ankle"], None, 0.03 * height)
            if abs(toe["y"] - kp[f"{s}Ankle"]["y"]) < 2:
                toe["y"] = kp[f"{s}Ankle"]["y"] + 2
            add(f"foot_tip_{s}", f"foot_{s}", toe, "leg", side)
        else:
            warnings.append(f"No {'left' if s == 'l' else 'right'} leg found. Name the layer 'leg {S}' or 'foot {S}'.")
    return bones, warnings


def rig_from_layers(inp, settings, out_dir):
    from psd_tools import PSDImage
    psd = PSDImage.open(inp)
    W, H = psd.width, psd.height
    parts = _parts(psd)
    if not parts:
        raise ValueError("the PSD has no visible layers; save it with one layer per body part")
    up = Upstream()
    for p in parts:
        p["tag"] = up.call("matchTag(n)", n=_tag_name(p["name"]))
    if sum(1 for p in parts if p["tag"]) < 3:
        raise ValueError("could not tell which layer is which body part; name layers like "
                         "'head', 'torso', 'hips', 'hand L', 'leg R', 'foot L'")

    def skeleton():
        by_tag = {}
        for p in parts:
            if p["tag"]:
                by_tag.setdefault(p["tag"], []).append(p)
        footprint = {t: _union(ps) for t, ps in by_tag.items()}
        layers = [{"name": t, **b} for t, b in footprint.items()]
        kp = up.call("estimateSkeletonFromBounds(L, W, H)", L=layers, W=W, H=H)
        return footprint, layers, kp

    footprint, tagged, kp = skeleton()
    warnings = []
    if "lWrist" in kp and "rWrist" in kp and kp["lWrist"]["x"] < kp["rWrist"]["x"]:
        for p in parts:                               # L/R named from the viewer's side: flip to the character's
            p["tag"] = _swap(p["tag"])
        footprint, tagged, kp = skeleton()
        warnings.append("L and R looked like the viewer's sides, so they were read as the character's own.")
    heads = [footprint[t] for t in HEAD_TAGS | {"ears", "ears-l", "ears-r"} if t in footprint]
    footprint["head"] = _union(heads) if heads else None

    groups = up.call("analyzeGroups(M)", M={t: True for t in footprint})
    flat = [{"name": p["tag"] or p["name"], "x": p["x"], "y": p["y"], "width": p["width"], "height": p["height"]}
            for p in parts]
    up.js.eval("var __n = 0;")
    arm = up.call("(function(r){ return {defs: r.groupDefs, asg: Array.from(r.assignments.entries())}; })"
                  "(buildArmatureNodes(K, G, L, L.map(function(_, i){ return 'p' + i; }), function(){ return 'g' + (__n++); }))",
                  K=kp, G=groups, L=flat)
    role = {d["id"]: d["boneRole"] for d in arm["defs"]}
    bones, more = _bones(kp, footprint, H)
    warnings += more
    names = {b["name"] for b in bones}

    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(inp))[0]
    name = (settings.get("name") or "").strip() or ("Character" if re.fullmatch(r"[0-9a-f]{32,}", stem) else stem)
    out = os.path.join(out_dir, f"{re.sub(r'[^A-Za-z0-9._-]+', '-', name).strip('-') or 'character'}.rig")
    layers = []
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for i, (p, (_, a)) in enumerate(zip(parts, arm["asg"])):
            bone = None                               # untagged pieces: the host parents them (Duik autoParent)
            if p["tag"]:
                bone = ROLE_TO_BONE.get(role.get(a["parentGroupId"]))
                if p["tag"].startswith("footwear-"):
                    bone = "foot_" + p["tag"][-1]
            if bone not in names:                     # its limb was not built: leave it to the host
                bone = None
            file = f"layers/{i:03d}-{re.sub(r'[^A-Za-z0-9]+', '-', p['name']).strip('-').lower() or 'layer'}.png"
            with z.open(file, "w") as f:
                p["image"].save(f, "PNG")
            layers.append({"name": p["name"], "file": file, "x": p["x"], "y": p["y"],
                           "width": p["width"], "height": p["height"], "part": p["tag"], "bone": bone})
        doc = {"format": RIG_FORMAT, "name": name, "canvas": {"width": W, "height": H},
               "layers": layers, "bones": bones,
               "keypoints": {k: {"x": round(v["x"], 2), "y": round(v["y"], 2)} for k, v in kp.items()},
               "warnings": warnings,
               "made_with": {"repo": "https://github.com/MangoLion/stretchystudio",
                             "file": "src/io/armatureOrganizer.js", "license": "MIT"}}
        z.writestr("rig.json", json.dumps(doc, indent=2))
    return {"rig": {"path": out, "format": "rig",
                    "props": {"name": name, "width": W, "height": H, "layers": len(layers),
                              "bones": len(bones), "warnings": warnings}}}


def invoke(params):
    cap = params["capability"].split("@")[0]
    if cap != "animation.rig-2d.from-layers":
        raise LookupError(cap)
    return {"outputs": rig_from_layers(params["inputs"]["character"]["path"],
                                       params.get("settings") or {}, params["output_dir"])}


def describe(_params):
    return {"provider": PROVIDER, "upstream_version": "24a83a2", "bindings": ["animation.rig-2d.from-layers@1"]}


METHODS = {"describe": describe, "invoke": invoke}


def _error(request_id, code, message, fix):
    return {"jsonrpc": "2.0", "id": request_id,
            "error": {"code": -32000, "message": message,
                      "data": {"code": code, "message": message, "fix": fix}}}


def main():
    for line in sys.stdin:
        if not line.strip():
            continue
        req = json.loads(line)
        rid = req.get("id")
        method = METHODS.get(req.get("method"))
        try:
            if method is None:
                resp = _error(rid, "protocol.unknown-method", f"unknown method {req.get('method')!r}", "use describe or invoke")
            else:
                resp = {"jsonrpc": "2.0", "id": rid, "result": method(req.get("params") or {})}
        except LookupError as exc:
            resp = _error(rid, "provider.unsupported", f"stretchystudio does not implement {exc}", "check machine.yaml bindings")
        except ValueError as exc:
            resp = _error(rid, "input.invalid", str(exc), "name each layer after the body part it holds, then try again")
        except Exception as exc:
            resp = _error(rid, "provider.failed", f"{type(exc).__name__}: {exc}", "check that the input is a layered PSD")
        sys.stdout.write(json.dumps(resp) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
