<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/brand/logo-on-dark.svg">
  <img src="docs/brand/logo-on-light.svg" alt="CreativeWorkshop" width="440">
</picture>

<br />

# Everything creative. One toolbox.

**Built for people and AI agents. Ask for what you want: crop it, trace it, master it, render it.**<br />
**CreativeWorkshop runs the best open-source tool for the job.**<br />
**Snap utilities into recipes, nest recipes into bigger ones, and build anything from one small step to a full production.**

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache%202.0-6A3FE0.svg?style=flat-square)](LICENSE)
[![Checks](https://github.com/imagine-art/CreativeWorkshop-for-Agents/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/imagine-art/CreativeWorkshop-for-Agents/actions/workflows/checks.yml)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB.svg?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Utilities](https://img.shields.io/badge/Utilities-10%20working%20%C2%B7%20315%20mapped-8B6BFF.svg?style=flat-square)](#whats-inside)
[![Zero coupling](https://img.shields.io/badge/Architecture-Zero%20coupling-10B981.svg?style=flat-square)](docs/ARCHITECTURE.md)
[![PRs Welcome](https://img.shields.io/badge/PRs-Welcome-F59E0B.svg?style=flat-square)](CONTRIBUTING.md)
[![By Imagine Art](https://img.shields.io/badge/by-Imagine%20Art-7C5CFF.svg?style=flat-square)](https://www.imagine.art)

[Quickstart](#quickstart) • [How it works](#how-it-works) • [Recipes](#recipes-building-blocks-all-the-way-down) • [What's inside](#whats-inside) • [For AI agents](#for-ai-agents) • [Contribute](#contribute) • [Pioneers](#pioneers)

<br />

<img src="docs/assets/hero.png" alt="Write a recipe, run it with cw, get results: a photo turned into a negative glow, a retro avatar and a vector logo" width="100%" />

</div>

---

## Simple on the surface. A whole workshop underneath.

Every creative tool you need already exists. It's just scattered across thousands of repositories,
languages and licenses. CreativeWorkshop gathers them into one box with one way in.

| Promise | What it means for you |
| :--- | :--- |
| **Ask for *what*, never *which tool*** | You say `background.remove` or `vectorize.trace`. Picking and running the tool is the box's job. Curious? Add `--explain`. |
| **One utility, one implementation** | No duplicates and no settings jungle. Each utility is covered by the single best open-source project for it. |
| **Building blocks all the way down** | Utilities snap into recipes. Recipes are utilities too, so they nest into bigger ones. |
| **Nothing is coupled** | Every part is a small machine with a contract. Replace one, or delete it, and the rest keeps working. |
| **Safe by default** | Every tool runs in its own environment, pinned to an exact version, with the network switched off. |
| **Credit first** | Everyone we build on is on the [Pioneers](#pioneers) wall, automatically. |

---

## Quickstart

```bash
git clone https://github.com/imagine-art/CreativeWorkshop-for-Agents
```

```bash
cd CreativeWorkshop-for-Agents && bin/cw search
```

```bash
bin/cw run recipes/image/social/retro-avatar.yaml examples/landscape.png
```

You need [uv](https://github.com/astral-sh/uv). The first run sets up the engine and each tool's own
environment; after that, repeated steps come straight from the cache.

---

## How it works

**1. Ask.** Name a utility, or hand over a recipe.<br />
**2. Plan.** Names are resolved, every connection is type checked, and steps already done are reused.<br />
**3. Run.** Each step runs in its tool's own sandbox and hands back a result. Nothing else is touched.

```mermaid
flowchart LR
    you["You or an AI agent"] -->|"cw run"| pipeline["Pipeline<br/>resolve · type check · plan"]
    pipeline --> router["Router<br/>pick the implementation"]
    router --> executor["Executor<br/>cache · run · fall back"]
    executor --> a["Tool A<br/>own sandbox"]
    executor --> b["Tool B<br/>own sandbox"]
    executor --> c["Tool C<br/>own sandbox"]
```

Five verbs do everything:

| Verb | Does |
| :--- | :--- |
| `cw search` | find utilities by words or by type (`--in Image --out Vector`) |
| `cw describe` | what a utility does, its inputs and settings |
| `cw plan` | what will happen, before it happens |
| `cw run` | run a utility or a recipe on one file or a whole folder |
| `cw inspect` | a file's properties |

---

## Recipes: building blocks all the way down

A recipe is a YAML file. Each line is one utility, like a chained call:

```yaml
recipe: image.logo.from-photo
input: Image
output: Vector
steps:
  - geometry.resize:  { width: 640 }
  - adjust.posterize: { bits: 2 }
  - vectorize.trace:  { curves: smooth }    # Image goes in, Vector comes out
```

The type flowing through decides which names are available, so `path.simplify` after
`vectorize.trace` just works. Recipes are utilities too, which builds a pyramid:

| Level | What | Example |
| :--- | :--- | :--- |
| Atoms | one operation | `image.filter.blur` |
| Techniques | a few atoms | `image.effect.vintage-print` |
| Tasks | a job someone needs done | `image.social.retro-avatar` |
| Productions | a whole deliverable | a brand kit, a podcast episode |

Improve one block at the bottom and everything built on it gets better.

---

## What's inside

**Working today:** 10 utilities, the `cw` CLI, and recipes across three pyramid levels.

| Utility | Does |
| :--- | :--- |
| `image.geometry.scale` · `resize` · `rotate` | size and orientation |
| `image.adjust.invert` · `grayscale` · `posterize` | colour and tone |
| `image.filter.blur` | soften |
| `image.format.convert` | PNG, JPEG, WebP, TIFF |
| `image.analyze.properties` | size, mode, format, transparency |
| `image.vectorize.trace` | raster to SVG |

**Mapped next:** 315 utilities across 7 domains, 302 of them coverable by 77 open-source projects,
every everyday one included. See the [coverage map](docs/research/coverage.md).

| Domain | Utilities |
| :--- | :---: |
| Image (classic and AI) | 81 |
| Video | 45 |
| Audio | 48 |
| Vector, design and fonts | 43 |
| 3D, animation and materials | 45 |
| Documents, metadata and colour | 53 |

---

## For AI agents

CreativeWorkshop is built so an agent never needs to know a single tool by name.

- **Today:** an agent writes a recipe or calls `cw` directly. Every error says what went wrong, where, and how to fix it.
- **Next:** an MCP server with the same five verbs as tools (`search`, `describe`, `plan`, `run`, `inspect`), so any MCP client can use the whole box.

Read the full design in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

---

## Contribute

This is a true open-source project: the box grows with every utility people add.

| You are adding | You touch |
| :--- | :--- |
| A new utility from a new tool | `catalog/` · `spec/capabilities/` · `providers/<tool>/` |
| A recipe | one file in `recipes/` |
| A new kind of file | `spec/media-types/` |

The engine never changes for any of these. Start with [CONTRIBUTING.md](CONTRIBUTING.md),
[request a utility](../../issues/new?template=utility-request.yml) or
[suggest a tool](../../issues/new?template=tool-suggestion.yml). Sign your commits with
`git commit -s`.

<details>
<summary><strong>What's in this repository</strong></summary>

| Folder | What |
| :--- | :--- |
| `spec/` | contracts: utilities, media types, machine contracts, provider protocol |
| `providers/` | the tools behind the utilities, one folder each |
| `modules/` | store, registry, router, executor, pipeline, each replaceable |
| `runtimes/` | one isolated environment per tool, network blocked |
| `interfaces/` | the `cw` command |
| `assembly/` | the only place that names machines |
| `recipes/` | blocks made of blocks |
| `conformance/`, `tests/`, `tools/` | the checks that keep every promise true |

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

CreativeWorkshop is an [Imagine Art](https://www.imagine.art) project, licensed under
[Apache-2.0](LICENSE). See also [NOTICE](NOTICE). Each tool behind a utility keeps its own
license (`cw describe <block> --explain`) and is credited in [PIONEERS.md](PIONEERS.md).
