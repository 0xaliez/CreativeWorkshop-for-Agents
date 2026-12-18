"""Mark v11: a multi-tool. One handle, creative tools fanned out from both pivots. Flat, minimal."""
import sys

W, L, INK = "#FFFFFF", "#D9CCFF", "#3A1A9A"

COUNTER = [0]

def tool(kind, px, py, angle, fill, scale=0.82):
    """Tools are drawn pointing up from their pivot (0,0), then rotated about it."""
    s = {
        "ruler": f'<rect x="-8" y="-104" width="16" height="108" rx="3" fill="{L}"/>'
                 f'<path d="M-8 -92h6M-8 -80h4M-8 -68h6M-8 -56h4M-8 -44h6" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>',
        "pencil": f'<rect x="-8" y="-74" width="16" height="78" fill="{W}"/>'
                  f'<path d="M-8 -74 L0 -102 L8 -74 Z" fill="{L}"/><path d="M-2.8 -92.2 L0 -102 L2.8 -92.2 Z" fill="{INK}"/>',
        "brush": f'<path d="M-3.5 4 L-5 -58 H5 L3.5 4 Z" fill="{L}"/>'
                 f'<rect x="-6.5" y="-72" width="13" height="15" rx="2" fill="#9F82F2"/>'
                 f'<path d="M-6.5 -72 C-9.5 -84 -6 -98 0 -112 C6 -98 9.5 -84 6.5 -72 Z" fill="{W}"/>',
        "nib": f'<rect x="-6" y="-50" width="12" height="54" rx="2" fill="{L}"/>'
               f'<path d="M-9 -50 L-11 -64 C-11 -74 -5 -86 0 -102 C5 -86 11 -74 11 -64 L9 -50 Z" fill="{W}"/>'
               f'<path d="M0 -95 V-73" stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/><circle cx="0" cy="-69" r="3.6" fill="{INK}"/>',
        "marker": f'<rect x="-8" y="-80" width="16" height="84" rx="3" fill="{W}"/>'
                  f'<rect x="-8" y="-80" width="16" height="10" fill="#9F82F2"/>'
                  f'<path d="M-6 -80 L-6 -92 L6 -100 L6 -80 Z" fill="{L}"/>',
        "wand": f'<rect x="-3.5" y="-80" width="7" height="84" rx="2" fill="{W}"/>'
                f'<path transform="translate(0 -92)" d="M0 -16 C2 -4.7 4.7 -2 16 0 C4.7 2 2 4.7 0 16 C-2 4.7 -4.7 2 -16 0 C-4.7 -2 -2 -4.7 0 -16 Z" fill="{L}"/>',
        "dropper": f'<rect x="-3.5" y="-74" width="7" height="78" rx="2" fill="{W}"/>'
                   f'<rect x="-8.5" y="-82" width="17" height="9" rx="2" fill="#9F82F2"/>'
                   f'<rect x="-7" y="-106" width="14" height="26" rx="7" fill="{L}"/>',
    }[kind]
    COUNTER[0] += 1
    cid = f"cwt{COUNTER[0]}"
    shade = (f'<clipPath id="{cid}">{s}</clipPath>'
             f'<rect x="0.5" y="-130" width="24" height="140" fill="#2A1270" opacity="0.13" clip-path="url(#{cid})"/>')
    return f'<g transform="translate({px} {py}) rotate({angle}) scale({scale})">{s}{shade}</g>'

def mark(p="cw", x=0, y=0, size=256):
    k = size / 256
    defs = (f'<defs><linearGradient id="{p}bg" x1="0.1" y1="0" x2="0.9" y2="1">'
            f'<stop offset="0" stop-color="#6A3FE0"/><stop offset="0.55" stop-color="#3A1A9A"/><stop offset="1" stop-color="#1A0A4A"/>'
            f'</linearGradient>'
            f'<radialGradient id="{p}light" cx="0.3" cy="0.18" r="0.75"><stop offset="0" stop-color="#9C7BFF" stop-opacity="0.35"/>'
            f'<stop offset="1" stop-color="#9C7BFF" stop-opacity="0"/></radialGradient>'
            f'<filter id="{p}soft" x="-20%" y="-200%" width="140%" height="500%"><feGaussianBlur stdDeviation="5"/></filter>'
            f'<linearGradient id="{p}handle" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/>'
            f'<stop offset="1" stop-color="#F1ECFF"/></linearGradient></defs>')
    left, right = (82, 156), (174, 156)
    tools = (tool("ruler", *left, -54, L, 0.72) + tool("pencil", *left, -31, W, 0.98) + tool("marker", *left, -13, L, 0.84)
             + tool("brush", *right, 14, W, 1.04) + tool("nib", *right, 33, L, 0.9) + tool("wand", *right, 52, W, 0.68))
    handle = ('<ellipse cx="128" cy="190" rx="84" ry="7" fill="#0E0428" opacity="0.55" filter="url(#' + p + 'soft)"/>'
              '<rect x="46" y="140" width="164" height="46" rx="23" fill="#B7A2F7"/>'
              '<rect x="46" y="134" width="164" height="46" rx="23" fill="url(#' + p + 'handle)"/>'
              '<rect x="70" y="137.5" width="116" height="3" rx="1.5" fill="#2A1270" opacity="0.28"/>'
              '<circle cx="82" cy="157" r="3.6" fill="#DCD1FF"/><circle cx="174" cy="157" r="3.6" fill="#DCD1FF"/>'
              '<path transform="translate(128 160)" d="M0 -11 C1.4 -3.2 3.2 -1.4 11 0 C3.2 1.4 1.4 3.2 0 11 '
              'C-1.4 3.2 -3.2 1.4 -11 0 C-3.2 -1.4 -1.4 -3.2 0 -11 Z" fill="#6A3FE0"/>')
    return (f'{defs}<g transform="translate({x} {y}) scale({k})">'
            f'<rect width="256" height="256" rx="58" fill="url(#{p}bg)"/><rect width="256" height="256" rx="58" fill="url(#{p}light)"/>'
            f'{tools}{handle}</g>')

if __name__ == "__main__":
    size = int(sys.argv[2]) if len(sys.argv) > 2 else 256
    open(sys.argv[1], "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 256 256" '
                                 f'role="img" aria-label="CreativeWorkshop">{mark()}</svg>\n')
