<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/brand/logo-on-dark.svg">
  <img src="docs/brand/logo-on-light.svg" alt="CreativeWorkshop" width="440">
</picture>

<br />

# CreativeWorkshop: Everything Creative. One AI Toolbox.

**214 offline creative tools and 27 ready-to-run workflows built for designers, developers, Claude, Cursor, Codex, and MCP AI agents.**<br />
**Hand one toolbox to your AI and arm it with the world's best open-source creative engines: AI background removal, 3D mesh optimization, video editing, audio mastering, PDF OCR and digital signing, vector tracing, fonts, and color grading.**<br />
**100% free, local, and private. Zero cloud uploads. Zero subscriptions. Zero bloated installs.**

[![Checks](https://github.com/imagine-art/CreativeWorkshop-for-Agents/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/imagine-art/CreativeWorkshop-for-Agents/actions/workflows/checks.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache%202.0-6A3FE0.svg?style=flat-square)](LICENSE)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB.svg?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![MCP Ready](https://img.shields.io/badge/MCP-Claude%20%7C%20Cursor%20%7C%20Codex-10B981.svg?style=flat-square)](#connect-to-claude-cursor-and-mcp-agents)
[![Utilities](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fimagine-art.github.io%2FCreativeWorkshop-for-Agents%2Fdata%2Fstats.json&query=%24.badge&label=Tools&color=8B6BFF&style=flat-square)](https://imagine-art.github.io/CreativeWorkshop-for-Agents/)

<h3><a href="https://imagine-art.github.io/CreativeWorkshop-for-Agents/">Browse all 214 creative tools →</a></h3>

[Quickstart](#quickstart) • [All 214 Tools](#complete-creative-capabilities-214-working-tools) • [27 Workflows](#27-ready-to-use-workflows) • [MCP & Claude Setup](#connect-to-claude-cursor-and-mcp-agents) • [FAQ](#faq) • [Contribute](#contribute) • [Pioneers](#pioneers)

<br />

<img src="docs/assets/hero.png" alt="CreativeWorkshop output examples: photo to negative glow, retro avatar, and clean SVG vector logo" width="100%" />

<br />
<br />

<a href="https://imagine-art.github.io/CreativeWorkshop-for-Agents/"><img src="https://imagine-art.github.io/CreativeWorkshop-for-Agents/assets/stats.svg" alt="CreativeWorkshop live stats across 9 creative domains and 35 open-source projects" width="100%" /></a>

</div>

---

## Replace 20 Creative Apps With One AI-Ready Toolbox

Every world-class creative tool already exists in open source, scattered across dozens of separate apps and repositories. CreativeWorkshop unifies the single best open-source engine for every creative job behind one simple interface you can hand straight to **Claude, Cursor, Codex, or any MCP agent**.

| What you need | What CreativeWorkshop delivers |
| :--- | :--- |
| **Zero software hunting** | Ask in plain English: *"remove the background"*, *"reframe this clip to 9:16"*, *"repair this 3D STL mesh"*, or *"sign and compress this PDF"*. |
| **Extreme power, zero bloat** | 214 battle-tested tools across 9 domains, powered by 35 elite open-source projects. Only the exact tool you invoke is installed on first use. |
| **100% offline and private** | Every image, video, audio track, 3D file, and PDF stays on your machine. No cloud uploads, no paywalls, no watermarks, no usage limits. |
| **Built for AI agents and humans** | Works natively with Claude Desktop, Claude Code, Cursor, Codex, any Model Context Protocol (MCP) client, or directly from the command line. |
| **Repeatable studio workflows** | Chain multi-step edits once and run them identically on one asset or an entire folder of 1,000 files. |
| **Safe and cross-platform** | Isolated per-tool sandboxes pinned to exact versions across macOS, Linux, and Windows. |

---

## Quickstart

### 1. For Designers (10-Second Start with Claude or Any AI)

1. Paste this repository link into **Claude** (or Cursor, Codex, etc.) and describe what you want done to your file.
2. Or search the **[online tool catalog](https://imagine-art.github.io/CreativeWorkshop-for-Agents/)** in plain words (for example: *"remove background"*, *"photo to SVG"*, *"burn subtitles"*) and click **Give to AI**.

### 2. Connect Permanently via MCP (Claude Desktop, Claude Code, Cursor, Windsurf)

Add `bin/cw-mcp` (`bin\cw-mcp.cmd` on Windows) to your MCP config so your AI assistant permanently has all 214 creative tools inside your chosen workspace:

```json
{
  "mcpServers": {
    "creative-workshop": {
      "command": "/path/to/CreativeWorkshop-for-Agents/bin/cw-mcp",
      "env": { "CW_WORKSPACE": "/path/to/your/project" }
    }
  }
}
```

On Windows, set `"command"` to `"C:\\path\\to\\CreativeWorkshop-for-Agents\\bin\\cw-mcp.cmd"`. See [interfaces/interface-mcp](interfaces/interface-mcp/README.md) for details.

### 3. Run Directly in Your Terminal (macOS, Linux, or Windows)

Requires Git and [uv](https://github.com/astral-sh/uv).

**macOS / Linux:**

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/imagine-art/CreativeWorkshop-for-Agents
cd CreativeWorkshop-for-Agents
git sparse-checkout set bin assembly spec modules runtimes interfaces providers recipes examples
bin/cw search
bin/cw run recipes/image/social/retro-avatar.yaml examples/landscape.png -o retro-avatar.webp
```

**Windows (PowerShell):**

```powershell
git clone --depth 1 --filter=blob:none --sparse https://github.com/imagine-art/CreativeWorkshop-for-Agents
cd CreativeWorkshop-for-Agents
git sparse-checkout set bin assembly spec modules runtimes interfaces providers recipes examples
bin\cw.cmd search
bin\cw.cmd run recipes\image\social\retro-avatar.yaml examples\landscape.png -o retro-avatar.webp
```

No git history or unused docs are downloaded. Repeated steps return instantly from local cache.

---

## Complete Creative Capabilities (214 Working Tools)

**[Search every tool interactively →](https://imagine-art.github.io/CreativeWorkshop-for-Agents/)** Every capability below runs locally today and passes automated conformance checks across macOS, Linux, and Windows.

| Domain | Ready-to-Run Offline Capabilities |
| :--- | :--- |
| **Images, AI Cutouts & Vision** | Offline AI background removal, subject segmentation & auto crop-to-subject, offline image OCR text extraction, photo-to-SVG vector tracing, lossless & lossy PNG/JPG/WebP compression, GIF assembly & optimization, sprite sheet packing, seamless tileable texture generation, 3D LUT color grading, denoise, edge detection, perspective warp, crop, resize, retouch, blend modes, alpha masks, overlays, watermarks, grid collages, image slicing, color palette extraction, perceptual hashing, SSIM/PSNR quality comparison. |
| **Video Editing & Social Formats** | Automatic video scene-cut detection, 9:16 vertical video reframing (Reels, TikTok, YouTube Shorts), trim, split, cut out, concat/merge, subtitle burn-in, SRT/VTT subtitle conversion, text & image overlays, side-by-side stacking, 3D LUT color grading, video compression, frame-rate & speed changes, video stabilization (deshake), video-to-GIF/WebP conversion, frame extraction & assembly, thumbnails, contact sheets, audio mute & extraction. |
| **Audio & Podcast Mastering** | Podcast cleanup, background noise removal (denoise), hum & click removal (dehum/declick), broadcast LUFS loudness normalization, EQ, dynamic compression, peak limiting, trim, split, crossfade merge, multi-track mixing, silence removal, fade in/out, pitch shift, tempo stretch, format & channel/sample-rate conversion (WAV, MP3, FLAC, OGG, AAC), BPM/tempo detection, beat tracking, pitch analysis, waveform & spectrogram rendering. |
| **PDF, OCR & Document Automation** | Searchable OCR PDF creation, PDF compression, merge, split, extract/delete/rotate pages, permanent PDF redaction, PDF digital signing & cryptographic signature verification, PDF encrypt/decrypt, watermarks, page numbers, form reading, flatten & repair corrupt PDFs, render PDF pages to PNG, extract tables & embedded images, convert PDF to DOCX, PDF to Markdown, PDF to HTML, DOCX/PPTX/XLSX/HTML to Markdown, HTML to PDF, Markdown to PDF, Office/XLSX/CSV conversion, template-driven PDF typesetting. |
| **3D Models & Mesh Optimization** | Convert 3D models across GLB, glTF, OBJ, STL, PLY, OFF, and 3MF; repair broken or non-manifold meshes for 3D printing; inspect topology, measure dimensions & volume; scale, rotate, and transform 3D geometry. |
| **Vector Graphics, SVG & Brand** | SVG optimization & minification, SVG recolor, SVG crop-to-content, SVG path normalization, convert SVG text to vector outlines/paths, PDF to SVG, SVG to PNG, SVG to PDF, QR code generation, barcode generation, text-to-image typesetting. |
| **Fonts & OpenType Typography** | Convert TTF, OTF, WOFF, and WOFF2 web fonts, generate static font files from variable fonts, subset characters for fast web performance, rename font families, export glyph SVGs, OpenType font QA validation, inspect font metadata & Unicode coverage, HarfBuzz text shaping & measurement. |
| **Color Science & Accessibility** | Convert OKLCH, HSL, RGB, and HEX colors, WCAG accessibility contrast checks, color-vision deficiency (colorblind) simulation, color harmony & scale generation, ICC color profile inspection, 3D LUT creation & format conversion, 30,000+ named color matching. |
| **Media Privacy, Metadata & Trust** | Read, edit, and strip EXIF/IPTC/XMP metadata for clean privacy-safe sharing, verify real file formats by magic bytes, generate cryptographic file checksums, sign and verify C2PA Content Credentials. |

**On the roadmap:** AI image upscaling, offline speech-to-text, audio stem separation, Blender 3D rendering, and generative media workflows. See the [coverage map](docs/research/coverage.md) or [suggest a tool](../../issues/new?template=tool-suggestion.yml).

---

## 27 Ready-to-Use Workflows

Combine multi-step creative jobs into one repeatable command or AI prompt. Run on one file or an entire folder:

| Category | Built-In Workflows (`recipes/`) |
| :--- | :--- |
| **Brand, Vector & Product** | `clean-cutout` (AI background removal + tight crop), `from-photo` (photo to clean SVG logo), `clean-svg` (web-optimized SVG), `logo-to-pdf` (print-ready vector PDF), `icon-to-png-badge`, `from-photo-ramp` (brand color palette) |
| **Social Media & Photo** | `vertical-reel` (9:16 social video), `clip-to-gif`, `keyframes-gif`, `keyframes-zip`, `retro-avatar`, `profile-picture`, `auto-polish`, `hero-compress`, `vintage-print`, `warm-vintage`, `negative-glow`, `seamless-web` (tileable texture), `clean-share` (privacy-safe photo) |
| **Audio, Docs, Fonts & 3D** | `clean-and-loud` (broadcast-ready podcast audio), `web-ready` (compressed PDF), `scan-to-markdown` (OCR scan to Markdown), `markdown-to-pdf`, `pdf-to-html`, `to-preview-image`, `optimize-latin` (fast WOFF2 web font), `ready-mesh` (3D-print-ready repaired mesh) |

Example workflow (`recipes/image/logo/from-photo.yaml`):

```yaml
recipe: image.logo.from-photo
input: Image
output: Vector
steps:
  - geometry.resize:  { width: 640 }        # resize the photo
  - adjust.posterize: { bits: 2 }           # simplify the colors
  - vectorize.trace:  { curves: smooth }    # trace into a clean SVG vector
```

---

## How It Works

**1. Describe the goal.** Tell Claude (or `cw`) what you want done to your file.<br />
**2. Automatic tool selection.** CreativeWorkshop picks the best open-source engine and prepares only what it needs on first run.<br />
**3. Fast local execution.** Runs offline in an isolated sandbox and caches repeated steps automatically.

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

Five core commands cover every workflow:

| Command | Purpose |
| :--- | :--- |
| `cw search` | find tools by keywords or file type (`--in Image --out Vector`) |
| `cw describe` | inspect a tool's inputs, outputs, and settings |
| `cw plan` | preview every step and cache status before running |
| `cw run` | execute a tool or workflow on one file or an entire directory |
| `cw inspect` | inspect a file's media properties |

Full engineering design: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

</details>

---

## Connect to Claude, Cursor, and MCP Agents

CreativeWorkshop is designed so AI agents never guess tool names or hallucinate broken CLI flags. Every error explains what failed and exactly how to fix it.

- **Instant prompt mode:** share the repo URL or use **Give to AI** on [the web catalog](https://imagine-art.github.io/CreativeWorkshop-for-Agents/).
- **Native MCP server:** expose `search`, `describe`, `plan`, `run`, and `inspect` directly to Claude Desktop, Claude Code, Cursor, or any MCP client via `bin/cw-mcp`, keeping all outputs safely inside your chosen `CW_WORKSPACE`.

---

## FAQ

- **How do I give Claude creative tools like background removal, video editing, PDF OCR, or 3D mesh repair?**
  Share this repository URL with Claude, or connect `bin/cw-mcp` in your MCP settings. Claude immediately gains all 214 local creative tools.
- **Is CreativeWorkshop free and completely offline?**
  Yes. It is Apache-2.0 open source and runs 100% locally on your machine with no API keys, cloud uploads, or subscription paywalls.
- **Does it work on macOS, Windows, and Linux?**
  Yes. Native launchers (`bin/cw`, `bin/cw-mcp`, `bin\cw.cmd`, `bin\cw-mcp.cmd`) and CI checks cover macOS, Linux, and Windows.
- **Will it download gigabytes of unused tools?**
  No. Sparse checkout keeps the repo tiny, and each tool installs into its own isolated environment only the first time you actually use it.
- **Can I add a new open-source tool or creative workflow?**
  Yes. Every tool lives in one self-contained folder without touching the core engine. See [CONTRIBUTING.md](CONTRIBUTING.md).

---

## Contribute

CreativeWorkshop grows with every tool and workflow the community adds.

| Contribution | Where it goes |
| :--- | :--- |
| New creative tool | `catalog/` · `spec/capabilities/` · `providers/<tool>/` |
| Reusable workflow (recipe) | one file in `recipes/` |
| New media type | `spec/media-types/` |

Start with [CONTRIBUTING.md](CONTRIBUTING.md), [request a tool](../../issues/new?template=utility-request.yml), or [suggest an open-source project](../../issues/new?template=tool-suggestion.yml). Sign commits with `git commit -s`.

<details>
<summary><strong>Repository layout (for contributors)</strong></summary>

| Folder | What |
| :--- | :--- |
| `spec/` | contracts: capabilities, media types, machine contracts, provider protocol |
| `providers/` | open-source tool adapters, one isolated folder each |
| `modules/` | store, registry, router, executor, pipeline (each replaceable) |
| `runtimes/` | isolated per-tool environments (network blocked on macOS) |
| `interfaces/` | CLI (`cw`) and MCP server (`cw-mcp`) |
| `assembly/` | composition wiring |
| `recipes/` | saved multi-step workflows |
| `conformance/`, `tests/`, `tools/` | automated validation and 214-utility conformance suite |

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
