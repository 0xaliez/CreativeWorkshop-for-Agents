"""Pillow provider: speaks provider-protocol@1 (JSON-RPC 2.0, one JSON object per line on stdio).

This file is the whole adapter. It knows Pillow and the protocol; it knows nothing about
the rest of CreativeWorkshop.
"""
import json
import os
import sys

import PIL
from PIL import Image, ImageChops, ImageFilter, ImageOps

PROVIDER = "pillow"


# ---------------------------------------------------------------- helpers

def _open(ref):
    image = Image.open(ref["path"])
    image.load()
    return image


def _has_alpha(image):
    return image.mode in ("RGBA", "LA", "PA") or (image.mode == "P" and "transparency" in image.info)


def _props(image, fmt):
    return {"width": image.width, "height": image.height, "mode": image.mode,
            "has_alpha": _has_alpha(image), "format": fmt}


def _save(image, output_dir, fmt="png", quality=90, name="image"):
    path = os.path.join(output_dir, f"{name}.{'jpg' if fmt == 'jpeg' else fmt}")
    if fmt == "jpeg" and _has_alpha(image):
        # JPEG has no transparency: flatten onto white rather than black.
        background = Image.new("RGB", image.size, (255, 255, 255))
        background.paste(image.convert("RGBA"), mask=image.convert("RGBA").getchannel("A"))
        image = background
    elif fmt == "jpeg" and image.mode not in ("RGB", "L"):
        image = image.convert("RGB")
    options = {"quality": quality} if fmt in ("jpeg", "webp") else {}
    image.save(path, fmt.upper(), **options)
    return {"path": path, "format": fmt, "props": _props(image, fmt)}


def _on_color(image, operation):
    """Apply an RGB/L-only operation while keeping any transparency."""
    if _has_alpha(image):
        rgba = image.convert("RGBA")
        alpha = rgba.getchannel("A")
        result = operation(rgba.convert("RGB")).convert("RGBA")
        result.putalpha(alpha)
        return result
    if image.mode not in ("RGB", "L"):
        image = image.convert("RGB")
    return operation(image)


# ---------------------------------------------------------------- capabilities

def scale(image, s):
    size = (max(1, round(image.width * s["factor"])), max(1, round(image.height * s["factor"])))
    return image.resize(size, Image.Resampling.LANCZOS)


def resize(image, s):
    width = s["width"]
    height = s.get("height") or max(1, round(image.height * width / image.width))
    return image.resize((width, height), Image.Resampling.LANCZOS)


def rotate(image, s):
    return image.rotate(s["degrees"], resample=Image.Resampling.BICUBIC, expand=s["expand"])


GRAVITY = {
    "center": (0.5, 0.5), "top": (0.5, 0.0), "bottom": (0.5, 1.0),
    "left": (0.0, 0.5), "right": (1.0, 0.5),
    "top-left": (0.0, 0.0), "top-right": (1.0, 0.0),
    "bottom-left": (0.0, 1.0), "bottom-right": (1.0, 1.0),
}


def crop(image, s):
    width, height = image.size
    if s.get("box"):
        try:
            x, y, w, h = (int(part) for part in str(s["box"]).split(","))
        except ValueError:
            raise ValueError("box must be four whole numbers: x,y,width,height") from None
        left, top = max(0, min(x, width)), max(0, min(y, height))
        right, bottom = max(0, min(x + w, width)), max(0, min(y + h, height))
        if right <= left or bottom <= top:
            raise ValueError(f"box {s['box']!r} does not overlap the {width}x{height} image")
        return image.crop((left, top, right, bottom))
    ratio = float(s.get("aspect", 1))
    if ratio <= 0:
        raise ValueError("aspect must be positive, such as 1 for a square")
    if width / height > ratio:                         # too wide: keep the full height
        w, h = max(1, round(height * ratio)), height
    else:                                              # too tall: keep the full width
        w, h = width, max(1, round(width / ratio))
    gx, gy = GRAVITY[s.get("gravity", "center")]
    left, top = round((width - w) * gx), round((height - h) * gy)
    return image.crop((left, top, left + w, top + h))


def flip(image, s):
    return ImageOps.mirror(image) if s.get("direction", "horizontal") == "horizontal" else ImageOps.flip(image)


def trim(image, s):
    tolerance = s.get("tolerance", 0)
    if _has_alpha(image):
        alpha = image.convert("RGBA").getchannel("A")
        mask = alpha.point(lambda a: 255 if a > tolerance else 0)
    else:
        rgb = image.convert("RGB")
        border = Image.new("RGB", rgb.size, rgb.getpixel((0, 0)))
        red, green, blue = ImageChops.difference(rgb, border).split()
        mask = ImageChops.lighter(ImageChops.lighter(red, green), blue).point(
            lambda d: 255 if d > tolerance else 0)
    box = mask.getbbox()
    return image.crop(box) if box else image.copy()


def invert(image, s):
    return _on_color(image, ImageOps.invert)


def grayscale(image, s):
    if _has_alpha(image):
        return image.convert("LA")
    return ImageOps.grayscale(image)


def posterize(image, s):
    return _on_color(image, lambda im: ImageOps.posterize(im, s["bits"]))


def blur(image, s):
    return image.filter(ImageFilter.GaussianBlur(s["radius"]))


IMAGE_TO_IMAGE = {
    "image.geometry.scale": scale,
    "image.geometry.resize": resize,
    "image.geometry.rotate": rotate,
    "image.geometry.crop": crop,
    "image.geometry.flip": flip,
    "image.geometry.trim": trim,
    "image.adjust.invert": invert,
    "image.adjust.grayscale": grayscale,
    "image.adjust.posterize": posterize,
    "image.filter.blur": blur,
}


def invoke(params):
    capability = params["capability"].split("@")[0]
    settings = params.get("settings", {})
    output_dir = params["output_dir"]
    if capability not in IMAGE_TO_IMAGE and capability not in ("image.format.convert", "image.analyze.properties"):
        raise LookupError(capability)
    image = _open(params["inputs"]["image"])

    if capability in IMAGE_TO_IMAGE:
        return {"outputs": {"image": _save(IMAGE_TO_IMAGE[capability](image, settings), output_dir)}}

    if capability == "image.format.convert":
        return {"outputs": {"image": _save(image, output_dir, settings["format"], settings["quality"])}}

    if capability == "image.analyze.properties":
        props = _props(image, (image.format or "").lower())
        props["source_format"] = props.pop("format")
        path = os.path.join(output_dir, "properties.json")
        with open(path, "w") as f:
            json.dump(props, f, indent=2)
        return {"outputs": {"properties": {"path": path, "format": "json", "props": props}}}

    raise LookupError(capability)


def describe(_params):
    names = list(IMAGE_TO_IMAGE) + ["image.format.convert", "image.analyze.properties"]
    return {"provider": PROVIDER, "upstream_version": PIL.__version__,
            "bindings": [f"{name}@1" for name in names]}


# ---------------------------------------------------------------- protocol loop

METHODS = {"describe": describe, "invoke": invoke}


def _error(request_id, code, message, fix):
    return {"jsonrpc": "2.0", "id": request_id,
            "error": {"code": -32000, "message": message,
                      "data": {"code": code, "message": message, "fix": fix}}}


def main():
    for line in sys.stdin:
        if not line.strip():
            continue
        request = json.loads(line)
        request_id = request.get("id")
        method = METHODS.get(request.get("method"))
        try:
            if method is None:
                response = _error(request_id, "protocol.unknown-method",
                                  f"unknown method {request.get('method')!r}", "use describe or invoke")
            else:
                response = {"jsonrpc": "2.0", "id": request_id, "result": method(request.get("params") or {})}
        except LookupError as exc:
            response = _error(request_id, "provider.unsupported",
                              f"pillow does not implement {exc}", "check the bindings in machine.yaml")
        except Exception as exc:  # the provider must never crash the caller
            response = _error(request_id, "provider.failed", f"{type(exc).__name__}: {exc}",
                              "check that the input file is a valid image")
        sys.stdout.write(json.dumps(response) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
