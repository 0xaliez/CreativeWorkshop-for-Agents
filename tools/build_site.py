"""Build site/data/utilities.json for the website's search.

    .venv/bin/python tools/build_site.py

Sources, all in this repository:
  docs/research/utilities.yaml   every researched utility (working, mapped or gap)
  spec/capabilities/**.yaml      utilities that work today
  recipes/**.yaml                blocks made of blocks, which also work today
Which tool implements a utility is deliberately left out: people search for what to do.
"""
import glob
import json
import os

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOMAINS = {"image": "Image", "video": "Video", "audio": "Audio", "vector": "Vector", "design": "Design",
           "font": "Fonts", "3d": "3D", "animation": "Animation", "material": "Materials",
           "document": "Documents", "media": "Any file", "color": "Colour"}


def load(path):
    with open(path) as f:
        return yaml.safe_load(f)


# Human titles are generated from the id, so the site needs no hand maintenance.
# A contract or research row can still set its own `title:` when a rule isn't good enough.
DOMAIN_NOUN = {"image": "image", "video": "video", "audio": "audio", "vector": "SVG", "design": "design",
               "font": "font", "3d": "3D model", "animation": "animation", "material": "texture",
               "document": "document", "media": "file", "color": "colour"}
GROUP_NOUN = {"pdf": "PDF", "subtitle": "subtitles", "pointcloud": "point cloud", "mesh": "mesh", "svg": "SVG",
              "path": "paths", "sprite": "sprite sheet", "lottie": "Lottie", "uv": "UVs", "rig": "rig",
              "rig-2d": "2D rig", "background": "background", "frames": "frames", "audio": "audio track",
              "palette": "palette", "metadata": "metadata", "texture": "texture", "pbr": "PBR maps", "lut": "LUT",
              "profile": "colour profile", "provenance": "content credentials", "subject": "subject",
              "voice": "voice", "logo": "logo", "icon": "icons", "social": "social", "brand": "brand",
              "scene": "scene", "keyframe": "keyframes", "speech": "speech", "stems": "stems", "code": "code"}
QUIET = {"geometry", "adjust", "filter", "edit", "format", "analyze", "timeline", "transform", "enhance", "effect",
         "effects", "encode", "mix", "master", "restore", "probe", "convert", "render", "extract", "inspect",
         "generate", "hash", "accessibility", "layout", "typeset", "compose", "template", "transcribe", "segment",
         "separate", "synthesize", "vectorize", "compress", "composite", "color", "stabilize", "transition",
         "animate", "optimize", "validate", "subset", "instance", "merge", "sign", "ocr", "simplify", "repair"}
NOUNS = {"properties", "histogram", "palette", "depth", "normals", "pose", "tags", "caption", "embed", "notes",
         "loudness", "tempo", "key", "pitch", "beats", "onsets", "waveform", "spectrogram", "fingerprint", "info",
         "checksum", "sharpness", "perceptual-hash", "file-type", "face-landmarks", "face-embed", "scenes"}
VERB_GROUPS = {"transcribe", "generate", "separate", "synthesize", "render", "extract", "convert", "subset",
               "segment", "compress", "sign", "validate", "optimize", "detect", "analyze"}
THINGS = {"speech", "text", "characters", "music", "stems", "subtitles", "raster", "notes", "sound-effects", "voice",
          "tables", "images", "pages", "structure", "markdown", "glyphs", "vocals", "drums", "pdf", "png", "frames"}
WORDS = {"3d": "3D", "2d": "2D", "svg": "SVG", "pdf": "PDF", "pdfa": "PDF/A", "ocr": "OCR", "lut": "LUT",
         "icc": "ICC", "gif": "GIF", "hdr": "HDR", "c2pa": "C2PA", "woff2": "WOFF2", "gltf": "glTF", "usd": "USD",
         "uv": "UV", "ai": "AI", "docx": "DOCX", "pptx": "PPTX", "xlsx": "XLSX", "html": "HTML", "epub": "EPUB",
         "png": "PNG", "jpeg": "JPEG", "webp": "WebP", "srt": "SRT", "vtt": "VTT", "midi": "MIDI", "ico": "ICO",
         "qr": "QR", "cvd": "colour-blindness", "dpi": "DPI", "fps": "FPS", "lufs": "LUFS", "eq": "EQ"}


def words(slug):
    return [WORDS.get(w, w) for w in slug.split("-") if w]


def title_for(domain, group, operation, recipe=False):
    """A short human title from the id: image.background.remove → "Remove background"."""
    op = words(operation)
    obj = GROUP_NOUN.get(group) if group not in QUIET else None
    noun = obj or DOMAIN_NOUN.get(domain, domain)
    if recipe and not operation.startswith(("from-", "to-")):
        text = op                                              # recipes are named things: "Retro avatar"
    elif operation.startswith("from-"):
        text = [GROUP_NOUN.get(group, noun) if group != "generate" else DOMAIN_NOUN.get(domain, domain), "from"] + op[1:]
    elif operation.startswith("to-"):
        text = [noun, "to"] + op[1:]
    elif "to" in op[1:-1]:                                     # pdf-to-docx → "PDF to DOCX"
        text = op
    elif group in VERB_GROUPS and operation in THINGS:         # audio.transcribe.speech → "Transcribe speech"
        text = [group] + op
    elif operation in NOUNS:                                   # image.analyze.depth → "Image depth"
        text = [DOMAIN_NOUN.get(domain, domain)] + op
    else:                                                      # verb first, then what it acts on
        lower = " ".join(op).lower()
        if noun.lower().split()[0] in lower or noun.lower()[:5] in lower:
            text = op                                          # the action already names its object
        elif len(op) > 1 and op[1] not in ("in", "out", "to", "off", "up", "on", "from"):
            text = [op[0], noun] + op[1:]                      # "Remove video background"
        else:
            text = op + [noun]                                 # "Crop image"
    sentence = " ".join(text)
    return sentence[:1].upper() + sentence[1:]


def entry(uid, summary, inp, out, priority, status, title=None, recipe=False):
    domain, group, operation = (uid.split(".") + ["", ""])[:3]
    return {"id": uid, "title": title or title_for(domain, group, operation, recipe),
            "domain": domain, "domainLabel": DOMAINS.get(domain, domain.title()),
            "group": group, "operation": operation, "summary": (summary or "").strip(),
            "input": inp or "", "output": out or "", "priority": priority or "P1", "status": status}


def main():
    items = {}
    research = load(os.path.join(ROOT, "docs", "research", "utilities.yaml")) or {}
    for u in research.get("utilities", []):
        status = "mapped" if u.get("implementation") else "gap"
        items[u["id"]] = entry(u["id"], u.get("summary"), u.get("input"), u.get("output"), u.get("priority"), status,
                               u.get("title"))
    for path in glob.glob(os.path.join(ROOT, "spec", "capabilities", "**", "*.yaml"), recursive=True):
        c = load(path)
        prim = lambda ports: next((p["type"] for p in ports.values() if p.get("primary")), "")
        old = items.get(c["capability"], {})
        items[c["capability"]] = entry(c["capability"], c["summary"], prim(c["inputs"]), prim(c["outputs"]),
                                       old.get("priority", "P0"), "working", c.get("title"))
    for path in glob.glob(os.path.join(ROOT, "recipes", "**", "*.yaml"), recursive=True):
        r = load(path)
        items[r["recipe"]] = {**entry(r["recipe"], r.get("summary"), r.get("input"), r.get("output"), "P1", "working",
                                      r.get("title"), recipe=True),
                              "recipe": True}
    out = sorted(items.values(), key=lambda e: ({"working": 0, "mapped": 1, "gap": 2}[e["status"]], e["id"]))
    os.makedirs(os.path.join(ROOT, "site", "data"), exist_ok=True)
    with open(os.path.join(ROOT, "site", "data", "utilities.json"), "w") as f:
        json.dump({"utilities": out}, f, separators=(",", ":"), ensure_ascii=False)
    counts = {s: sum(1 for e in out if e["status"] == s) for s in ("working", "mapped", "gap")}
    print(f"✓ {len(out)} utilities · {counts['working']} working · {counts['mapped']} mapped · {counts['gap']} gaps")


if __name__ == "__main__":
    main()
