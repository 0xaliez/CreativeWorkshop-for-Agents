"""Build CreativeWorkshop brand assets: the multi-tool mark plus the Geist wordmark."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import mark as knife
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

FONT, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
font = TTFont(FONT)
glyphs, order = font.getGlyphSet(), font.getGlyphOrder()
blob = hb.Blob.from_file_path(FONT); hbfont = hb.Font(hb.Face(blob))

GRADIENTS = {          # Imagine Art's media gradients, plus one warm tone for vector/design
    "violet": ["#C9A6FF", "#7C5CFF", "#FF7AA2"],
    "blue":   ["#60A5FA", "#22D3EE"],
    "green":  ["#34D399", "#A3E635"],
    "warm":   ["#FF7AA2", "#FFB86B"],
}
THEMES = {
    "on-light": {"box": ["#FFFFFF", "#F2F2F7"], "edge": "rgba(0,0,0,0.09)", "text": "#1D1D1F", "sub": "#6E6E73"},
    "on-dark":  {"box": ["#2C2C2E", "#1C1C1E"], "edge": "rgba(255,255,255,0.12)", "text": "#F5F5F7", "sub": "#98989D"},
}

def defs(p):
    out = []
    for name, stops in GRADIENTS.items():
        s = "".join(f'<stop offset="{i/(len(stops)-1):.2f}" stop-color="{c}"/>' for i, c in enumerate(stops))
        out.append(f'<linearGradient id="{p}{name}" x1="0" y1="0" x2="1" y2="1">{s}</linearGradient>')
    return "".join(out)

def mark(p, theme, x=0, y=0, size=256):
    """The box: a soft rounded square holding four tools (crop, play, waveform, pen nib)."""
    t = THEMES[theme]; k = size / 256
    box = (f'<linearGradient id="{p}box" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["box"][0]}"/>'
           f'<stop offset="1" stop-color="{t["box"][1]}"/></linearGradient>'
           f'<mask id="{p}nib"><rect width="64" height="64" fill="#fff"/><circle cx="32" cy="31" r="5.5" fill="#000"/>'
           f'<rect x="30.5" y="31" width="3" height="32" fill="#000"/></mask>')
    tools = [
        # crop corners: image editing
        (44, 44, f'<path d="M18 5V46H59M5 18H46V59" fill="none" stroke="url(#{p}violet)" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'),
        # play: video
        (134, 44, f'<path d="M19 10L54 32L19 54Z" fill="url(#{p}blue)" stroke="url(#{p}blue)" stroke-width="8" stroke-linejoin="round"/>'),
        # waveform: audio
        (44, 134, "".join(f'<rect x="{x0}" y="{32-h/2}" width="7" height="{h}" rx="3.5" fill="url(#{p}green)"/>'
                          for x0, h in [(4, 20), (16, 40), (28.5, 58), (41, 34), (53, 18)])),
        # pen nib: vector and design
        (134, 134, f'<path d="M32 61C26 51 15 40 12 30L20 5H44L52 30C49 40 38 51 32 61Z" fill="url(#{p}warm)" mask="url(#{p}nib)"/>'),
    ]
    inner = "".join(f'<g transform="translate({tx} {ty}) scale(1.22)">{svg}</g>' for tx, ty, svg in tools)
    return (f'<defs>{box}</defs><g transform="translate({x} {y}) scale({k})">'
            f'<rect x="1" y="1" width="254" height="254" rx="58" fill="url(#{p}box)" stroke="{t["edge"]}" stroke-width="2"/>'
            f'{inner}</g>')

def text_paths(text, size, color, x, baseline, tracking=14, weight=26):
    """Shape with HarfBuzz (kerning), outline with fontTools, embolden with a hairline stroke."""
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(hbfont, buf, {"kern": True, "liga": True})
    pen_x, parts = 0, []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        pen = SVGPathPen(glyphs); glyphs[order[info.codepoint]].draw(pen)
        parts.append(f'<path transform="translate({pen_x + pos.x_offset} 0)" d="{pen.getCommands()}"/>')
        pen_x += pos.x_advance + tracking
    width = (pen_x - tracking) * size / 1000
    s = size / 1000
    g = (f'<g transform="translate({x} {baseline}) scale({s} {-s})" fill="{color}" stroke="{color}" '
         f'stroke-width="{weight}" stroke-linejoin="round">{"".join(parts)}</g>')
    return g, width

def write(name, w, h, body, bg=None):
    rect = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
           f'role="img" aria-label="CreativeWorkshop">{rect}{body}</svg>\n')
    open(os.path.join(OUT, name), "w").write(svg)

write("mark.svg", 256, 256, knife("cwm"))
for theme in THEMES:
    m, size = 96, 56
    cap = 710 * size / 1000
    words, ww = text_paths("CreativeWorkshop", size, THEMES[theme]["text"], m + 24, m / 2 + cap / 2)
    write(f"logo-{theme}.svg", round(m + 24 + ww + 4), m, knife("cwl" + theme.replace("-", ""), 0, 0, m) + words)

# social preview (1280x640): Imagine Art's dark page, centred lockup, the one-line promise
W, H = 1280, 640
m, size = 180, 96
cap = 710 * size / 1000
_, ww = text_paths("CreativeWorkshop", size, "#F5F5F7", 0, 0)
x0 = (W - (m + 44 + ww)) / 2
words, _ = text_paths("CreativeWorkshop", size, "#F5F5F7", x0 + m + 44, 290 + cap / 2)
tag_text = "One toolbox for every creative job."
_, tw = text_paths(tag_text, 34, "#98989D", 0, 0, tracking=6, weight=6)
tag, _ = text_paths(tag_text, 34, "#98989D", (W - tw) / 2, 470, tracking=6, weight=6)
glow = ('<defs><radialGradient id="glow" cx="0.5" cy="0.45" r="0.6"><stop offset="0" stop-color="#7C5CFF" stop-opacity="0.22"/>'
        '<stop offset="1" stop-color="#0B0B0C" stop-opacity="0"/></radialGradient></defs>')
write("social-preview.svg", W, H, f'{glow}<rect width="{W}" height="{H}" fill="url(#glow)"/>'
      + knife("cws", x0, 290 - m / 2, m) + words + tag, bg="#0B0B0C")
print("built:", sorted(os.listdir(OUT)))
