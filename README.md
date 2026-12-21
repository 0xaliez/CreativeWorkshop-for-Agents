<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/brand/logo-on-dark.svg">
  <img src="docs/brand/logo-on-light.svg" alt="CreativeWorkshop" width="440">
</picture>

<br />

# Everything creative. One toolbox.

**One creative toolbox for designers and AI assistants. Hand it to Claude (or any AI agent) and equip it with 214 of the most powerful open-source creative tools from around the world.**<br />
**Whether you need 3D mesh optimization, background removal, video reframing, or a quick image crop, your AI reaches for the right tool every time.**<br />
**Turn one-off edits into repeatable workflows, from a quick touch-up to a complete brand kit or video deliverable.**

[![Checks](https://github.com/imagine-art/CreativeWorkshop-for-Agents/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/imagine-art/CreativeWorkshop-for-Agents/actions/workflows/checks.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache%202.0-6A3FE0.svg?style=flat-square)](LICENSE)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB.svg?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Utilities](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fimagine-art.github.io%2FCreativeWorkshop-for-Agents%2Fdata%2Fstats.json&query=%24.badge&label=Utilities&color=8B6BFF&style=flat-square)](https://imagine-art.github.io/CreativeWorkshop-for-Agents/)

<h3><a href="https://imagine-art.github.io/CreativeWorkshop-for-Agents/">Browse all 214 creative tools →</a></h3>

[Quickstart](#quickstart) • [What it can do](#what-it-can-do) • [How it works](#how-it-works) • [Reusable workflows](#reusable-workflows) • [Connect to Claude & MCP](#connect-to-claude-and-other-ai-assistants) • [Contribute](#contribute) • [Pioneers](#pioneers)

<br />

<img src="docs/assets/hero.png" alt="Examples created with CreativeWorkshop: a photo turned into a negative glow, a retro avatar, and a clean vector logo" width="100%" />

<br />
<br />

<a href="https://imagine-art.github.io/CreativeWorkshop-for-Agents/"><img src="https://imagine-art.github.io/CreativeWorkshop-for-Agents/assets/stats.svg" alt="How many creative tools CreativeWorkshop maps, how many work today, across how many creative domains and open-source projects" width="100%" /></a>

</div>

---

## Why CreativeWorkshop exists

Every creative tool you could want already exists in open source, scattered across hundreds of
separate apps, command-line tools, and repositories. CreativeWorkshop brings the best of them into
one clean toolbox you can hand straight to Claude, Cursor, Codex, or use yourself.

| What you get | What it means in practice |
| :--- | :--- |
| **Just describe the result** | Ask for *"remove the background"*, *"trace this photo into an SVG logo"*, or *"crop this clip to 9:16"*. You never have to hunt for apps, plugins, or obscure flags. |
| **One best tool per job** | No cluttered menus and no duplicate plugins. Every creative task is powered by the single best open-source project built for it. |
| **Repeatable multi-step workflows** | Resize, color-grade, add a watermark, and export an entire folder the exact same way every time. |
| **Private, offline, and safe** | Everything runs locally on your machine. Each tool lives in its own clean space so nothing conflicts or breaks your setup. |
| **Zero giant downloads** | Tools install automatically on first use, pulling only what is needed for the exact task you ask for. |
| **Original creators credited first** | Every open-source project we build on is thanked automatically on the [Pioneers](#pioneers) wall. |

---

## Quickstart

### Fastest way (for designers using Claude, Cursor, or any AI assistant)

1. Share this repository link with **Claude** (or your preferred AI assistant) and describe what you want done to your image, video, audio, font, PDF, or 3D file.
2. Or open the **[online tool catalog](https://imagine-art.github.io/CreativeWorkshop-for-Agents/)**, type what you need in plain words (like *"remove background"* or *"compress PDF"*), and click **Give to AI**.

### Run it yourself from the terminal (macOS, Linux, or Windows)

You only need Git and [uv](https://github.com/astral-sh/uv).

macOS / Linux:

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/imagine-art/CreativeWorkshop-for-Agents
cd CreativeWorkshop-for-Agents
git sparse-checkout set bin assembly spec modules runtimes interfaces providers recipes examples
bin/cw search
bin/cw run recipes/image/social/retro-avatar.yaml examples/landscape.png -o retro-avatar.webp
```

Windows (PowerShell):

```powershell
git clone --depth 1 --filter=blob:none --sparse https://github.com/imagine-art/CreativeWorkshop-for-Agents
cd CreativeWorkshop-for-Agents
git sparse-checkout set bin assembly spec modules runtimes interfaces providers recipes examples
bin\cw.cmd search
bin\cw.cmd run recipes\image\social\retro-avatar.yaml examples\landscape.png -o retro-avatar.webp
```

That last command creates `retro-avatar.webp` right in the folder. Only the files needed for that task are downloaded, and repeated steps finish almost instantly from cache.

---

## What it can do

**[Search all tools on the website →](https://imagine-art.github.io/CreativeWorkshop-for-Agents/)** Type what you want to do in plain words to see what goes in, what comes out, and grab a ready-made prompt for your AI.

**Working today: 214 creative tools and 27 ready-to-use workflows across 9 creative domains:**

- **Images & AI Cutouts:** offline AI background removal, subject cutouts, crop, resize, retouch, overlays, blend modes, alpha masks, lossy/lossless compression, GIF creation and optimization, sprite sheets, seamless tileable textures, 3D LUT color grading, denoise, perspective correction, grid collages, palette extraction, and photo-to-SVG tracing.
- **Video:** trim, merge, split, automatic scene-cut detection, 9:16 vertical reframing, text and image overlays, subtitle burn-in, side-by-side stacking, 3D LUT color grading, video compression, video-to-GIF/WebP, thumbnails, and frame extraction.
- **Audio:** trim, merge, mix multiple tracks, split, fade, loudness normalization, background noise and hum removal, format conversion, and beat/tempo/pitch analysis.
- **3D Models & Meshes:** convert between GLB, glTF, OBJ, STL, PLY, OFF, and 3MF; inspect, measure, repair broken meshes, and transform geometry.
- **Vector & Brand Design:** SVG cleanup and optimization, SVG recoloring, crop-to-content, PDF-to-SVG, SVG-to-PNG/PDF, text-to-path outlining, QR codes, and barcodes.
- **Fonts & Typography:** convert WOFF2/WOFF/TTF/OTF fonts, create static cuts from variable fonts, subset characters for faster web loads, rename fonts, export glyph SVGs, text shaping/measurement, and font quality checks.
- **Color:** inspect ICC color profiles, convert between color spaces (OKLCH, HSL, RGB), check WCAG accessibility contrast, generate color harmonies, simulate color-vision deficiency, build/convert 3D LUTs, and match 30,000+ named colors.
- **PDFs & Documents:** searchable OCR PDFs, compress, merge, split, rotate, reorder, watermark, add page numbers, permanent redaction, encrypt/decrypt, digital signing and signature verification, table/image extraction, repair, render pages to PNG, and convert between PDF, DOCX, XLSX, CSV, HTML, and Markdown.
- **File & Authenticity Tools:** read, edit, or strip EXIF/file metadata, verify real file types, compute checksums, and sign or verify C2PA Content Credentials.

**Coming next:** AI image upscaling, speech-to-text, audio stem separation, Blender 3D rendering, and generative image/audio workflows. See the [full coverage map](docs/research/coverage.md) or [suggest a missing tool](../../issues/new?template=tool-suggestion.yml).

---

## How it works

**1. Ask in plain words.** Tell Claude (or the `cw` command) what you want done to your file.<br />
**2. The toolbox picks the right engine.** CreativeWorkshop automatically selects the best open-source tool for that job and installs only what it needs on first run.<br />
**3. Get clean results locally.** Every tool runs safely in isolation on your computer, and repeat steps are reused from cache.

<details>
<summary><strong>Under the hood: architecture and CLI commands (for developers)</strong></summary>

<br />

```mermaid
flowchart LR
    you["You or an AI agent"] -->|"cw run"| pipeline["Pipeline<br/>resolve · type check · plan"]
    pipeline --> router["Router<br/>pick the implementation"]
    router --> executor["Executor<br/>cache · run · fall back"]
    executor --> a["Tool A<br/>own sandbox"]
    executor --> b["Tool B<br/>own sandbox"]
    executor --> c["Tool C<br/>own sandbox"]
```

Five commands do everything:

| Command | Does |
| :--- | :--- |
| `cw search` | find tools by words or file type (`--in Image --out Vector`) |
| `cw describe` | show what a tool does, its inputs, and its settings |
| `cw plan` | preview every step before running it |
| `cw run` | run a single tool or saved workflow on one file or a whole folder |
| `cw inspect` | inspect a file's properties |

Read the full architecture in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

</details>

---

## Reusable workflows

Instead of opening three different apps to finish one job, you can save a sequence of steps as a reusable workflow (called a **recipe** in this repo) and run it on one file or an entire folder.

For example, turning any photo into a clean vector logo takes just three steps:

```yaml
recipe: image.logo.from-photo
input: Image
output: Vector
steps:
  - geometry.resize:  { width: 640 }        # resize the photo
  - adjust.posterize: { bits: 2 }           # simplify the colors
  - vectorize.trace:  { curves: smooth }    # trace into a clean SVG vector
```

Start small and combine workflows into full creative deliverables:

| Scale | What you are making | Example |
| :--- | :--- | :--- |
| **Single edit** | one quick action | remove background, crop video, compress PDF |
| **Visual look** | a styled treatment | vintage print effect, negative glow |
| **Ready-to-ship asset** | a finished creative asset | retro social avatar, photo-to-SVG logo, 9:16 reel |
| **Full deliverable** | an entire production | brand kit, clean podcast episode, print-ready 3D mesh |

---

## Connect to Claude and other AI assistants

Your AI assistant never has to guess which tool to install or remember cryptic command flags. Every error tells the agent what went wrong and how to fix it.

- **Zero setup:** paste this repository link into Claude, Cursor, or Codex and tell it what you need.
- **Permanent MCP connection:** connect `bin/cw-mcp` (`bin\cw-mcp.cmd` on Windows) so Claude Desktop or any MCP client always has the entire 214-tool workshop ready inside a workspace folder you choose:

```json
{ "mcpServers": { "creative-workshop": {
    "command": "/path/to/CreativeWorkshop-for-Agents/bin/cw-mcp",
    "env": { "CW_WORKSPACE": "/path/to/your/project" } } } }
```

On Windows, set `"command"` to `"C:\\path\\to\\CreativeWorkshop-for-Agents\\bin\\cw-mcp.cmd"`. More details in [interfaces/interface-mcp](interfaces/interface-mcp/README.md).

---

## Contribute

This is a true open-source project: the toolbox grows with every tool and workflow people add.

| What you are adding | Where it lives |
| :--- | :--- |
| A new creative tool | `catalog/` · `spec/capabilities/` · `providers/<tool>/` |
| A reusable workflow (recipe) | one file in `recipes/` |
| A new file category | `spec/media-types/` |

The core engine never needs to change for any of these. Start with [CONTRIBUTING.md](CONTRIBUTING.md),
[request a tool](../../issues/new?template=utility-request.yml), or
[suggest an open-source project](../../issues/new?template=tool-suggestion.yml). Sign your commits with
`git commit -s`.

<details>
<summary><strong>Repository layout (for contributors)</strong></summary>

| Folder | What |
| :--- | :--- |
| `spec/` | contracts: utilities, media types, machine contracts, provider protocol |
| `providers/` | the open-source tools behind each capability, one folder each |
| `modules/` | store, registry, router, executor, pipeline (each replaceable) |
| `runtimes/` | one isolated environment per tool (network blocked on macOS) |
| `interfaces/` | the `cw` CLI and MCP server |
| `assembly/` | the only place that wires concrete machines together |
| `recipes/` | saved multi-step workflows |
| `conformance/`, `tests/`, `tools/` | automated checks that keep every promise true |

</details>

[GOVERNANCE.md](GOVERNANCE.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · [SECURITY.md](SECURITY.md)

---

<!-- pioneers:start -->
## Pioneers

Every utility here exists because these people and projects built it first. Thank you.

<p align="left">
<a href="https://github.com/ArtifexSoftware"><img src="https://github.com/ArtifexSoftware.png?size=52" width="26" height="26" alt="ArtifexSoftware" title="ArtifexSoftware: pdf2docx · powers 1 utility"></a><a href="https://github.com/colour-science"><img src="https://github.com/colour-science.png?size=52" width="26" height="26" alt="colour-science" title="colour-science: colour · powers 3 utilities"></a><a href="https://github.com/contentauth"><img src="https://github.com/contentauth.png?size=52" width="26" height="26" alt="contentauth" title="contentauth: c2pa-python · powers 2 utilities"></a><a href="https://github.com/danielgatis"><img src="https://github.com/danielgatis.png?size=52" width="26" height="26" alt="danielgatis" title="danielgatis: rembg · powers 3 utilities"></a><a href="https://github.com/deeplook"><img src="https://github.com/deeplook.png?size=52" width="26" height="26" alt="deeplook" title="deeplook: svglib · powers 1 utility"></a><a href="https://github.com/facelessuser"><img src="https://github.com/facelessuser.png?size=52" width="26" height="26" alt="facelessuser" title="facelessuser: coloraide · powers 5 utilities"></a><a href="https://github.com/FFmpeg"><img src="https://github.com/FFmpeg.png?size=52" width="26" height="26" alt="FFmpeg" title="FFmpeg: FFmpeg · powers 57 utilities"></a><a href="https://github.com/fonttools"><img src="https://github.com/fonttools.png?size=52" width="26" height="26" alt="fonttools" title="fonttools: fontspector, fonttools · powers 10 utilities"></a><a href="https://github.com/h2non"><img src="https://github.com/h2non.png?size=52" width="26" height="26" alt="h2non" title="h2non: filetype.py · powers 2 utilities"></a><a href="https://github.com/harfbuzz"><img src="https://github.com/harfbuzz.png?size=52" width="26" height="26" alt="harfbuzz" title="harfbuzz: harfbuzz · powers 2 utilities"></a><a href="https://github.com/heuer"><img src="https://github.com/heuer.png?size=52" width="26" height="26" alt="heuer" title="heuer: segno · powers 1 utility"></a><a href="https://github.com/hMatoba"><img src="https://github.com/hMatoba.png?size=52" width="26" height="26" alt="hMatoba" title="hMatoba: Piexif · powers 3 utilities"></a><a href="https://github.com/jgm"><img src="https://github.com/jgm.png?size=52" width="26" height="26" alt="jgm" title="jgm: pandoc · powers 1 utility"></a><a href="https://github.com/JohannesBuchner"><img src="https://github.com/JohannesBuchner.png?size=52" width="26" height="26" alt="JohannesBuchner" title="JohannesBuchner: imagehash · powers 1 utility"></a><a href="https://github.com/jsvine"><img src="https://github.com/jsvine.png?size=52" width="26" height="26" alt="jsvine" title="jsvine: pdfplumber · powers 1 utility"></a><a href="https://github.com/librosa"><img src="https://github.com/librosa.png?size=52" width="26" height="26" alt="librosa" title="librosa: librosa · powers 3 utilities"></a><a href="https://github.com/linebender"><img src="https://github.com/linebender.png?size=52" width="26" height="26" alt="linebender" title="linebender: resvg · powers 3 utilities"></a><a href="https://github.com/Lymphatus"><img src="https://github.com/Lymphatus.png?size=52" width="26" height="26" alt="Lymphatus" title="Lymphatus: caesium-clt · powers 3 utilities"></a><a href="https://github.com/MatthiasValvekens"><img src="https://github.com/MatthiasValvekens.png?size=52" width="26" height="26" alt="MatthiasValvekens" title="MatthiasValvekens: pyHanko · powers 2 utilities"></a><a href="https://github.com/meodai"><img src="https://github.com/meodai.png?size=52" width="26" height="26" alt="meodai" title="meodai: color-names · powers 1 utility"></a><a href="https://github.com/microsoft"><img src="https://github.com/microsoft.png?size=52" width="26" height="26" alt="microsoft" title="microsoft: markitdown · powers 2 utilities"></a><a href="https://github.com/mikedh"><img src="https://github.com/mikedh.png?size=52" width="26" height="26" alt="mikedh" title="mikedh: trimesh · powers 5 utilities"></a><a href="https://github.com/pdfcpu"><img src="https://github.com/pdfcpu.png?size=52" width="26" height="26" alt="pdfcpu" title="pdfcpu: pdfcpu · powers 11 utilities"></a><a href="https://github.com/pymupdf"><img src="https://github.com/pymupdf.png?size=52" width="26" height="26" alt="pymupdf" title="pymupdf: PyMuPDF · powers 3 utilities"></a><a href="https://github.com/pypdfium2-team"><img src="https://github.com/pypdfium2-team.png?size=52" width="26" height="26" alt="pypdfium2-team" title="pypdfium2-team: pypdfium2 · powers 2 utilities"></a><a href="https://github.com/python-pillow"><img src="https://github.com/python-pillow.png?size=52" width="26" height="26" alt="python-pillow" title="python-pillow: Pillow · powers 41 utilities"></a><a href="https://github.com/qpdf"><img src="https://github.com/qpdf.png?size=52" width="26" height="26" alt="qpdf" title="qpdf: qpdf · powers 2 utilities"></a><a href="https://github.com/RapidAI"><img src="https://github.com/RapidAI.png?size=52" width="26" height="26" alt="RapidAI" title="RapidAI: RapidOCR · powers 2 utilities"></a><a href="https://github.com/rtmigo"><img src="https://github.com/rtmigo.png?size=52" width="26" height="26" alt="rtmigo" title="rtmigo: img2texture · powers 1 utility"></a><a href="https://github.com/scikit-image"><img src="https://github.com/scikit-image.png?size=52" width="26" height="26" alt="scikit-image" title="scikit-image: scikit-image · powers 5 utilities"></a><br>
<a href="https://github.com/scour-project"><img src="https://github.com/scour-project.png?size=52" width="26" height="26" alt="scour-project" title="scour-project: scour · powers 3 utilities"></a><a href="https://github.com/typst"><img src="https://github.com/typst.png?size=52" width="26" height="26" alt="typst" title="typst: typst · powers 2 utilities"></a><a href="https://github.com/visioncortex"><img src="https://github.com/visioncortex.png?size=52" width="26" height="26" alt="visioncortex" title="visioncortex: vtracer · powers 1 utility"></a><a href="https://github.com/WhyNotHugo"><img src="https://github.com/WhyNotHugo.png?size=52" width="26" height="26" alt="WhyNotHugo" title="WhyNotHugo: python-barcode · powers 1 utility"></a><a href="https://github.com/xhtml2pdf"><img src="https://github.com/xhtml2pdf.png?size=52" width="26" height="26" alt="xhtml2pdf" title="xhtml2pdf: xhtml2pdf · powers 1 utility"></a>
</p>

<sub>35 pioneers · who built what: [PIONEERS.md](PIONEERS.md)</sub>
<!-- pioneers:end -->

---

## License

CreativeWorkshop is an [Imagine Art](https://www.imagine.art) project, licensed under
[Apache-2.0](LICENSE). See also [NOTICE](NOTICE). Each tool behind a utility keeps its own
license (`cw describe <block> --explain`) and is credited in [PIONEERS.md](PIONEERS.md).
