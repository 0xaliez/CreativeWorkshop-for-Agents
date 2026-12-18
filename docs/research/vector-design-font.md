# Vector, design and font utilities

Three namespaces: `vector.*` (SVG in), `design.*` (layout from text, data and assets) and `font.*` (font files in). The anchors are **Inkscape** (vector editing and format conversion, GPL, run as a separate process), **resvg/usvg** (SVG rendering and flattening) and **fontTools** (almost every font operation), with HarfBuzz for shaping and Playwright for HTML/CSS layout. Raster-to-vector tracing is already covered by vtracer (`image.vectorize.trace`) and is not repeated here.

## Utilities

### Vector

| Utility | Priority | Covered by | How |
|---|---|---|---|
| `vector.svg.optimize` | P0 | SVGO | svgo in.svg -o out.svg (preset-default, configurable plugins) |
| `vector.svg.normalize` | P1 | resvg / usvg | usvg in.svg out.svg |
| `vector.svg.validate` | P2 | Nu Html Checker (vnu) | vnu --also-check-svg in.svg (JSON output with --format json) |
| `vector.svg.crop-to-content` | P1 | Inkscape | inkscape in.svg --export-area-drawing --export-plain-svg -o out.svg |
| `vector.svg.recolor` | P1 | Inkscape | bundled Replace Color extension (color_replace.py, inkex) run headless on the file |
| `vector.svg.sprite` | P1 | svg-sprite | svg-sprite --symbol --symbol-dest out icons/*.svg |
| `vector.path.boolean` | P1 | Inkscape | inkscape --actions='select-all;path-union\|path-difference\|path-intersection\|path-exclusion;export-do' |
| `vector.path.simplify` | P1 | Inkscape | inkscape --actions='select-all;path-simplify;export-do' (threshold from preferences) |
| `vector.path.offset` | P2 | Inkscape | inkscape --actions='select-all;path-outset\|path-inset;export-do' (distance set via preferences) |
| `vector.path.stroke-to-path` | P1 | Inkscape | inkscape --actions='select-all;object-stroke-to-path;export-do' |
| `vector.text.to-path` | P1 | resvg / usvg | usvg in.svg out.svg --font-file/--use-fonts-dir (text is written as paths) |
| `vector.render.raster` | P0 | resvg / usvg | resvg in.svg out.png -w 1024 (or resvg Rust/C API) |
| `vector.convert.pdf` | P0 | Inkscape | inkscape in.svg --export-type=pdf -o out.pdf |
| `vector.convert.eps` | P2 | Inkscape | inkscape in.svg --export-type=eps -o out.eps |
| `vector.convert.emf` | P2 | Inkscape | inkscape in.svg --export-type=emf -o out.emf |
| `vector.convert.dxf` | P2 | Inkscape | inkscape in.svg --export-type=dxf (dxf_outlines R14 extension) |
| `vector.convert.to-svg` | P1 | Inkscape | inkscape in.pdf\|in.eps\|in.emf --export-plain-svg -o out.svg (EPS needs Ghostscript) |
| `vector.convert.react-component` | P2 | SVGR | npx @svgr/cli --typescript in.svg |
| `vector.convert.icon-font` | P2 | svgtofont | svgtofont --sources icons --output font |
| `vector.generate.pattern` | P2 | **gap** | — |

### Design

| Utility | Priority | Covered by | How |
|---|---|---|---|
| `design.layout.render-html` | P0 | Playwright | chromium page.setContent(html); page.screenshot() / page.pdf() |
| `design.template.render` | P0 | Playwright | template engine fills HTML, then page.screenshot()/page.pdf() per row |
| `design.typeset.text-image` | P1 | Pillow | ImageFont.truetype(font, size, layout_engine=RAQM) + ImageDraw.text() |
| `design.code.qr` | P0 | bwip-js | bwip-js qrcode out.png text=... / bwipjs.toSVG({bcid:'qrcode'}) |
| `design.code.barcode` | P1 | bwip-js | bwip-js <bcid> out.png text=... / bwipjs.toSVG() |
| `design.compose.mockup` | P2 | **gap** | — |

### Font

| Utility | Priority | Covered by | How |
|---|---|---|---|
| `font.inspect.metadata` | P0 | fontTools | TTFont(path): name, OS/2, head, fvar, GSUB/GPOS tables; ttx -l |
| `font.inspect.coverage` | P1 | fontTools | TTFont(path).getBestCmap() |
| `font.subset.characters` | P0 | fontTools | pyftsubset font.ttf --text=... --unicodes=... --flavor=woff2 |
| `font.convert.web` | P0 | fontTools | fonttools ttLib.woff2 compress font.ttf; TTFont.flavor='woff' |
| `font.convert.desktop` | P1 | fontTools | fonttools ttLib.woff2 decompress font.woff2 |
| `font.convert.outlines` | P2 | fontTools | cu2qu / qu2cu pens with FontBuilder (Snippets/otf2ttf.py pattern) |
| `font.convert.glyphs-to-svg` | P2 | fontTools | glyphSet[name].draw(SVGPathPen(glyphSet)) |
| `font.validate.qa` | P1 | fontspector | fontspector --profile opentype\|googlefonts\|universal font.ttf --json report.json |
| `font.instance.static` | P1 | fontTools | fonttools varLib.instancer font.ttf wght=700 wdth=100 |
| `font.merge.combine` | P2 | fontTools | pyftmerge a.ttf b.ttf (same unitsPerEm required) |
| `font.edit.rename` | P2 | fontTools | TTFont['name'].setName(...) then save; or ttx round-trip |
| `font.render.text` | P1 | HarfBuzz | hb-view font.ttf 'text' --font-size=72 --features=... -o out.png |
| `font.shape.text` | P2 | HarfBuzz | hb-shape font.ttf 'text' --output-format=json; uharfbuzz.shape() |
| `font.shape.measure` | P1 | HarfBuzz | sum x_advance from hb-shape/uharfbuzz output, scale by size/upem |
| `font.discover.search` | P1 | Fontsource | GET https://api.fontsource.org/v1/fonts?subsets=..&category=.. |
| `font.discover.download` | P0 | Fontsource | GET https://api.fontsource.org/v1/fonts/<id> then fetch listed file URLs; or npm @fontsource/<id> |

### Filed under image (placement rule)

| Utility | Priority | Covered by | How |
|---|---|---|---|
| `image.analyze.font-identify` | P2 | **gap** | — |

## Projects

| Project | License | Activity | Role | Reason |
|---|---|---|---|---|
| [Inkscape](https://gitlab.com/inkscape/inkscape) | GPL-3.0-or-later | 4035★, pushed 2026-12-18, release 1.4.4 (2026-05-05) | chosen (11) | Anchor for vector editing and format conversion: boolean ops, simplify, stroke-to-path, PDF/EPS/EMF/DXF in and out, all headless via --actions. Risk: GPL: run only as a separate process. Large install (GTK). Some ops read parameters from preferences rather than flags. |
| [resvg / usvg](https://github.com/linebender/resvg) | Apache-2.0 | 4277★, pushed 2026-12-13, release v0.51.0 | chosen (3) | Fast, accurate, dependency-free SVG renderer; usvg flattens SVG and outlines text. |
| [SVGO](https://github.com/svg/svgo) | MIT | 22879★, pushed 2026-12-06, release v4.1.0 | chosen (1) | The reference SVG optimiser, plugin-based and widely used. |
| [Nu Html Checker (vnu)](https://github.com/validator/validator) | MIT | 2019★, pushed 2026-12-17, release latest (rolling, 2026-12-17) | chosen (1) | W3C's own checker; validates standalone SVG and returns JSON. Risk: Needs a Java runtime. |
| [svg-sprite](https://github.com/svg-sprite/svg-sprite) | MIT | 1992★, pushed 2026-02-28, release v2.0.4 | chosen (1) | Most complete sprite builder (symbol, stack, CSS modes) with SVGO built in. Risk: Last release 2024-03; commits continue. |
| [SVGR](https://github.com/gregberge/svgr) | MIT | 11062★, pushed 2026-03-01, release v8.1.0 | chosen (1) | The standard SVG-to-React transformer. Risk: Last release 2023-08; commits continue. |
| [svgtofont](https://github.com/jaywcjlove/svgtofont) | MIT | 726★, pushed 2026-11-19, release v6.6.0 | chosen (1) | Active icon-font builder: TTF/WOFF/WOFF2/SVG font plus CSS. |
| [fontTools](https://github.com/fonttools/fonttools) | MIT | 5367★, pushed 2026-12-18, release 4.69.1 | chosen (10) | Anchor for fonts: the reference library for reading, subsetting, converting, instancing and merging OpenType. |
| [HarfBuzz](https://github.com/harfbuzz/harfbuzz) | MIT-Modern-Variant | 6305★, pushed 2026-12-17, release 15.2.0 | chosen (3) | The text-shaping engine used by browsers and OSes; hb-view and hb-shape cover rendering and measuring. Risk: License is 'Old MIT' per COPYING (API shows NOASSERTION). hb-view needs a cairo-enabled build. |
| [fontspector](https://github.com/fonttools/fontspector) | Apache-2.0 | 126★, pushed 2026-12-18, release fontspector-v1.9.3 | chosen (1) | Rust successor to Font Bakery with the same check profiles; actively released. Risk: Young project; fewer stars than Font Bakery. |
| [Fontsource](https://github.com/fontsource/fontsource) | MIT | 6342★, pushed 2026-12-18, release publish-v0.6.1 | chosen (2) | Keyless API and npm packages over 1,500+ open fonts (Google Fonts and others). Risk: Hosted API dependency; each font has its own license (mostly OFL) to pass through. |
| [Playwright](https://github.com/microsoft/playwright) | Apache-2.0 | 102815★, pushed 2026-12-18, release v1.66.1 | chosen (2) | Headless Chromium gives full HTML/CSS layout, web fonts and exact PNG/PDF output. Risk: Heavy: downloads a browser (~150 MB). |
| [Pillow](https://github.com/python-pillow/Pillow) | MIT-CMU | 14094★, pushed 2026-12-18, release 13.0.0 | chosen (1) | Already chosen elsewhere; simple text-to-image with FreeType and Raqm shaping. Risk: License is HPND/MIT-CMU per LICENSE (API shows NOASSERTION). |
| [bwip-js](https://github.com/metafloor/bwip-js) | MIT | 2435★, pushed 2026-08-19, release v4.11.4 | chosen (2) | One library for QR and 100+ barcode types, SVG and PNG output. Risk: API shows NOASSERTION; LICENSE file is MIT. |

## Gaps

- `vector.generate.pattern` — Generate seamless SVG patterns and decorative shapes. Only small or inactive libraries (GeoPattern 2021, Trianglify GPL and quiet); likely a native recipe or a small in-house block.
- `design.compose.mockup` — Place a design onto a product or device mockup. No maintained open-source mockup engine; can be built as a recipe from image perspective-warp and compositing plus a mockup template library.
- `image.analyze.font-identify` — Identify the font used in an image of text. Open models are research-grade and narrow; no maintained, permissive tool. Belongs to image.* by the placement rule.

## Considered, not chosen

- **Scour** (Apache-2.0, pushed 2024-08-16) — SVGO is more active and capable. Could add: `vector.svg.optimize`.
- **picosvg** (Apache-2.0, pushed 2026-10-26) — Good permissive normaliser (strokes to fills) but narrower than usvg. Could add: `vector.svg.normalize`, `vector.path.stroke-to-path`.
- **skia-pathops** (BSD-3-Clause, pushed 2026-02-16) — Permissive Skia path booleans; would replace Inkscape for booleans if GPL becomes a problem. Could add: `vector.path.boolean`, `vector.path.simplify`.
- **Paper.js** (MIT, pushed 2026-12-17) — Strong booleans and simplify, but needs a canvas/jsdom shim to run headless. Could add: `vector.path.boolean`, `vector.path.simplify`.
- **Clipper2** (BSL-1.0, pushed 2026-10-28, archived) — Precise polygon offsetting, but polygons only (no curves) and repo is archived. Could add: `vector.path.offset`, `vector.path.boolean`.
- **svg2pdf** (Apache-2.0, pushed 2026-07-10, archived) — Permissive SVG-to-PDF, but archived. Could add: `vector.convert.pdf`.
- **fantasticon** (MIT, pushed 2026-01-04) — Equivalent icon-font builder; svgtofont is more recently active. Could add: `vector.convert.icon-font`.
- **nanoemoji** (Apache-2.0, pushed 2026-11-10) — Builds colour (COLRv1/OT-SVG) fonts from SVGs; add later for colour icon/emoji fonts. Could add: `vector.convert.icon-font`.
- **Font Bakery** (Apache-2.0, pushed 2025-11-04) — Superseded by fontspector. Could add: `font.validate.qa`.
- **OpenType Sanitizer** (BSD-3-Clause, pushed 2026-11-18) — Checks fonts the way browsers do; candidate for a later font.validate.web-safe. Could add: `font.validate.web-safe`.
- **Hyperglot** (Apache-2.0, pushed 2026-10-26) — Language-support detection; candidate for a later font.inspect.languages. Could add: `font.inspect.languages`.
- **diffenator2** (Apache-2.0, pushed 2026-12-10) — Proof pages and visual diffs between font versions; useful for a later specimen or diff utility. Could add: `font.render.specimen`, `font.validate.diff`.
- **FoundryTools-CLI** (MIT, pushed 2026-12-18) — Handy CLI over fontTools; fontTools itself is enough. Could add: `font.edit.rename`, `font.convert.outlines`.
- **Google Fonts repository** (per-font (OFL-1.1 / Apache-2.0 / UFL-1.0), pushed 2026-12-18) — Source of most open fonts; Fontsource already indexes it with a keyless API. Could add: `font.discover.search`, `font.discover.download`.
- **Satori** (MPL-2.0, pushed 2026-12-18) — Light JSX/JSON-to-SVG layout without a browser (pairs with resvg); CSS subset only. Could add: `design.template.render`.
- **Typst** (Apache-2.0, pushed 2026-12-14) — Excellent data-driven print layout (PDF/PNG/SVG); better placed under document.generate. Could add: `design.template.render`, `design.typeset.text-image`.
- **WeasyPrint** (BSD-3-Clause, pushed 2026-12-17) — HTML/CSS to PDF only (no PNG, no JS); Playwright covers both. Could add: `design.layout.render-html`.
- **Segno** (BSD-3-Clause, pushed 2026-07-23) — Best pure-Python QR (Micro QR, artistic QR); bwip-js already covers QR and barcodes. Could add: `design.code.qr`.
- **python-qrcode** (BSD-3-Clause, pushed 2026-12-18) — Popular QR library; narrower than bwip-js. Could add: `design.code.qr`.
- **qr-code-styling** (MIT, pushed 2026-02-14) — Styled QR (dot shapes, logo, gradients); candidate for a later design.code.qr-branded. Could add: `design.code.qr-branded`.
- **Zint** (BSD-3-Clause, pushed 2026-12-18) — Broad barcode library; bwip-js has similar coverage and simpler install. Could add: `design.code.qr`, `design.code.barcode`.
- **Trianglify** (GPL-3.0, pushed 2025-05-12) — Low-poly SVG backgrounds only; GPL and no push since 2025-05. Could add: `vector.generate.pattern`.
- **GeoPattern** (MIT, pushed 2021-05-19) — Seeded geometric SVG patterns, but unmaintained since 2021. Could add: `vector.generate.pattern`.
- **YuzuMarker.FontDetection** (MIT, pushed 2025-02-22) — Research-grade font recognition (CJK-focused); not production-ready. Could add: `image.analyze.font-identify`.

## Taxonomy notes

Add font groups 'edit' (rename, fix metadata), 'shape' (shape, measure) and 'discover' (search, download) to the v1 list, and use 'inspect' for coverage as well as metadata. Add 'design.code' for QR codes and barcodes: they output SVG or PNG, so no single output domain is clearly right. Vector ops on colours fit under vector.svg (recolor) rather than a new group. Font identification from a picture takes an Image, so it is filed as image.analyze.font-identify. A specimen sheet (font.render.specimen) is better as a recipe over font.render.text. Data-driven print layouts (Typst) belong in document.generate, not design.

Facts (license, stars, last push, release, archived) were read from the GitHub and GitLab APIs and the npm/PyPI registries on 2026-12-18.
