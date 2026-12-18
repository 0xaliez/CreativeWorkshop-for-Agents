<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/brand/logo-on-dark.svg">
    <img src="docs/brand/logo-on-light.svg" alt="CreativeWorkshop" width="460">
  </picture>
</p>

**A toolbox of creative utilities, for people and AI agents.**

Anyone can build anything with it: from one small step (invert an image) to a whole
production (a brand kit, a podcast episode), using what people around the world have
already built. You ask for *what* you need. *Who* built it is credited below.
*How* it's built is nobody's concern.

Building blocks all the way down. See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

> **Status:** first working slice with ten utilities (image and image → vector), four recipes across
> three pyramid levels, the `cw` CLI. Everything else in the architecture builds on this.

**Utility first.** You ask for *what* to do (invert, scale, blur), never *which tool* does it.
Each utility has one implementation; new tools are added only to bring utilities nobody covers
yet. Curious what did the work? Add `--explain`.

## Try it
```bash
bin/cw search
bin/cw describe image.geometry.scale
bin/cw run image.adjust.invert examples/landscape.png
bin/cw run recipes/image/effect/negative-glow.yaml examples/landscape.png
bin/cw plan recipes/image/social/retro-avatar.yaml examples/landscape.png
bin/cw inspect examples/landscape.png
```
The first run prepares `.venv` (the core) and `.cw/envs/pillow` (Pillow's own, isolated
environment). Needs [uv](https://github.com/astral-sh/uv).

## A recipe is just YAML
```yaml
recipe: image.effect.negative-glow
version: 1.0.0
input: Image
output: Image
steps:
  - geometry.scale: { factor: 2 }
  - adjust.invert
  - filter.blur:    { radius: 4 }
```

## What's here
| Folder | What |
|---|---|
| `spec/` | contracts: capabilities, media types, machine contracts, provider protocol |
| `providers/` | the tools behind the utilities, one folder each, invisible to users |
| `modules/` | store, registry, router, executor, pipeline, each replaceable |
| `runtimes/runtime-venv/` | one isolated environment per provider, network blocked |
| `interfaces/interface-cli/` | the `cw` command |
| `assembly/` | the only place that names machines; `compose.py` wires them |
| `recipes/` | blocks made of blocks |
| `conformance/`, `tests/`, `tools/` | checks that keep the promises true |

## Checks
```bash
.venv/bin/python tools/validate.py                 # manifests, bindings, no machine imports another
.venv/bin/python conformance/run.py                # every binding honours its contract
.venv/bin/python -m unittest discover -s tests     # architecture promises
```

## Contribute
CreativeWorkshop grows by people contributing utilities, tools and recipes.

- [CONTRIBUTING.md](CONTRIBUTING.md): what you're adding → exactly which folders you touch; sign your commits (`git commit -s`)
- [Adding a tool, step by step](docs/guides/adding-a-provider.md)
- Ideas: [request a utility](../../issues/new?template=utility-request.yml) · [suggest a tool](../../issues/new?template=tool-suggestion.yml)
- [GOVERNANCE.md](GOVERNANCE.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · [SECURITY.md](SECURITY.md): report vulnerabilities privately

<!-- pioneers:start -->
## Pioneers

Every utility here exists because these people and projects built it first. Thank you.

<p align="left">
<a href="https://github.com/python-pillow"><img src="https://github.com/python-pillow.png?size=52" width="26" height="26" alt="python-pillow" title="python-pillow: Pillow · powers 9 utilities"></a><a href="https://github.com/visioncortex"><img src="https://github.com/visioncortex.png?size=52" width="26" height="26" alt="visioncortex" title="visioncortex: vtracer · powers 1 utility"></a>
</p>

<sub>2 pioneers · who built what: [PIONEERS.md](PIONEERS.md)</sub>
<!-- pioneers:end -->

## License
CreativeWorkshop is an [Imagine Art](https://www.imagine.art) project, licensed under
[Apache-2.0](LICENSE). See also [NOTICE](NOTICE). Each tool behind a utility keeps its own
license (`cw describe <block> --explain`) and is credited in [PIONEERS.md](PIONEERS.md).
