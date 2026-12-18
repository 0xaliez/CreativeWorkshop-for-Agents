<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/brand/logo-on-dark.svg">
  <img src="docs/brand/logo-on-light.svg" alt="CreativeWorkshop" width="440">
</picture>

# CreativeWorkshop for Agents

Open-source image and SVG utilities for people and AI agents. Compose them into YAML recipes and run them from one CLI.

[![Checks](https://github.com/imagine-art/CreativeWorkshop-for-Agents/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/imagine-art/CreativeWorkshop-for-Agents/actions/workflows/checks.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache%202.0-6A3FE0.svg?style=flat-square)](LICENSE)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB.svg?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Utilities](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fimagine-art.github.io%2FCreativeWorkshop-for-Agents%2Fdata%2Fstats.json&query=%24.badge&label=Utilities&color=8B6BFF&style=flat-square)](https://imagine-art.github.io/CreativeWorkshop-for-Agents/)

[Quickstart](#quickstart) · [What works today](#what-works-today) · [How it works](#how-it-works) · [Recipes](#recipes) · [For AI agents](#for-ai-agents) · [Contribute](#contribute) · [Pioneers](#pioneers)

<img src="docs/assets/hero.png" alt="A CreativeWorkshop recipe turning a photo into a negative glow, a retro avatar and a vector logo" width="100%" />

</div>

Creative tools are spread across many repositories, languages and licenses. CreativeWorkshop gives them one interface. You name the operation you want, such as `image.geometry.resize` or `image.vectorize.trace`, and the project runs the implementation behind it.

Image and SVG work today. Video, audio, 3D and documents are on the roadmap.

## Quickstart

You need macOS or Linux, Git and [uv](https://github.com/astral-sh/uv). The first run creates the Python environment and prepares each tool it needs.

```bash
git clone https://github.com/imagine-art/CreativeWorkshop-for-Agents
cd CreativeWorkshop-for-Agents
bin/cw search
bin/cw run recipes/image/social/retro-avatar.yaml examples/landscape.png -o retro-avatar.webp
```

The last command writes `retro-avatar.webp` in the repository root. Repeated steps are reused from the cache.

You can also [search the utility catalog](https://imagine-art.github.io/CreativeWorkshop-for-Agents/) before cloning the repository.

## What works today

| Area | Utilities |
| :--- | :--- |
| Image geometry | `image.geometry.resize`, `image.geometry.rotate`, `image.geometry.scale` |
| Image adjustment | `image.adjust.grayscale`, `image.adjust.invert`, `image.adjust.posterize` |
| Image processing | `image.filter.blur`, `image.format.convert`, `image.analyze.properties` |
| Vector graphics | `image.vectorize.trace` for raster-to-SVG tracing |

Four recipes are included:

| Recipe | Result |
| :--- | :--- |
| `image.effect.vintage-print` | Black-and-white image with flattened tones and a soft edge |
| `image.effect.negative-glow` | Enlarged, inverted and softened image |
| `image.social.retro-avatar` | 512-pixel vintage-print profile picture saved as WebP |
| `image.logo.from-photo` | Flat, scalable SVG made from a photo |

The [coverage map](docs/research/coverage.md) tracks the domains still being added, including video, audio, design, fonts, 3D, animation, materials, documents, metadata and colour. If a utility has no suitable open-source implementation yet, you can [suggest a tool](../../issues/new?template=tool-suggestion.yml).

<a href="https://imagine-art.github.io/CreativeWorkshop-for-Agents/"><img src="https://imagine-art.github.io/CreativeWorkshop-for-Agents/assets/stats.svg" alt="CreativeWorkshop utility coverage and current status" width="100%" /></a>

## How it works

CreativeWorkshop separates the operation from the tool that performs it:

1. **Ask.** Name a utility or provide a recipe.
2. **Plan.** The pipeline resolves names, checks that connected types match and reuses completed steps.
3. **Run.** Each provider runs in its own process and pinned environment. On macOS, network access is blocked when `sandbox-exec` is available.

```mermaid
flowchart LR
    you["You or an AI agent"] -->|"cw run"| pipeline["Pipeline<br/>resolve · type check · plan"]
    pipeline --> router["Router<br/>pick the implementation"]
    router --> executor["Executor<br/>cache · run · fall back"]
    executor --> a["Tool A<br/>own environment"]
    executor --> b["Tool B<br/>own environment"]
    executor --> c["Tool C<br/>own environment"]
```

The CLI has five commands:

| Command | Purpose |
| :--- | :--- |
| `cw search` | Find utilities by words or by type, for example `--in Image --out Vector` |
| `cw describe` | Show a utility's inputs, outputs and settings |
| `cw plan` | Show what will run before anything runs |
| `cw run` | Run a utility or recipe on one file or a folder |
| `cw inspect` | Read a file's properties |

Add `--explain` when you want to see which implementation will run and which license applies.

## Recipes

A recipe is a YAML file. Each step names one utility:

```yaml
recipe: image.logo.from-photo
input: Image
output: Vector
steps:
  - geometry.resize:  { width: 640 }
  - adjust.posterize: { bits: 2 }
  - vectorize.trace:  { curves: smooth }
```

Types connect the steps. After `vectorize.trace`, the value is a `Vector`, so later steps must accept that type. Recipes can also be used inside other recipes. The included vintage-print recipe, for example, is one step in the retro-avatar recipe.

## For AI agents

An agent can call `cw` directly or write a recipe without knowing which library sits behind each utility. Search and describe expose the available operations in plain terms, plan shows the work before it runs, and errors name the problem and the fix.

An MCP interface using the same five commands is in development. Until it lands, the CLI and YAML recipes are the supported agent interface.

The design is documented in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Contribute

Start with [CONTRIBUTING.md](CONTRIBUTING.md). It maps each kind of contribution to the folders it should touch.

| Contribution | Where it goes |
| :--- | :--- |
| New utility from a new tool | `catalog/`, `spec/capabilities/` and `providers/<tool>/` |
| Recipe | One YAML file in `recipes/` |
| New media type | `spec/media-types/` |

You can also [request a utility](../../issues/new?template=utility-request.yml) or [suggest a tool](../../issues/new?template=tool-suggestion.yml). Commits need a Developer Certificate of Origin sign-off:

```bash
git commit -s
```

<details>
<summary><strong>Repository layout</strong></summary>

| Folder | Contents |
| :--- | :--- |
| `spec/` | Utility, media-type, machine and provider contracts |
| `providers/` | One folder for each tool behind a utility |
| `modules/` | Store, registry, router, executor and pipeline |
| `runtimes/` | Isolated provider environments |
| `interfaces/` | The `cw` command |
| `assembly/` | Composition of the default system |
| `recipes/` | Reusable utility chains |
| `conformance/`, `tests/`, `tools/` | Contract checks, architecture tests and repository tools |

</details>

[GOVERNANCE.md](GOVERNANCE.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · [SECURITY.md](SECURITY.md)

---

<!-- pioneers:start -->
## Pioneers

Every utility here exists because these people and projects built it first. Thank you.

<p align="left">
<a href="https://github.com/python-pillow"><img src="https://github.com/python-pillow.png?size=52" width="26" height="26" alt="python-pillow" title="python-pillow: Pillow · powers 9 utilities"></a><a href="https://github.com/visioncortex"><img src="https://github.com/visioncortex.png?size=52" width="26" height="26" alt="visioncortex" title="visioncortex: vtracer · powers 1 utility"></a>
</p>

<sub>2 pioneers · who built what: [PIONEERS.md](PIONEERS.md)</sub>
<!-- pioneers:end -->

---

## License

CreativeWorkshop is an [Imagine Art](https://www.imagine.art) project licensed under [Apache-2.0](LICENSE). See [NOTICE](NOTICE) for additional notices. Each provider keeps its own license and is credited in [PIONEERS.md](PIONEERS.md).
