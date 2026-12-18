# Governance

CreativeWorkshop is an open-source project by [Imagine Art](https://www.imagine.art), built with
its community. This page says who decides what, and how to get involved further.

## Roles

| Role | Who | Can |
|---|---|---|
| **Contributor** | anyone who opens an issue or pull request | propose utilities, tools, recipes, fixes |
| **Domain maintainer** | trusted contributors for one domain (image, video, audio …) | review and merge changes to that domain's tools, recipes and catalog |
| **Spec steward** | maintainers who look after `spec/` | approve new utilities, media types and contract changes |
| **Core maintainer** | Imagine Art and long-term maintainers | the engine (`modules/`, `runtimes/`, `interfaces/`, `assembly/`), releases, final decisions |

Current owners are listed in [.github/CODEOWNERS](.github/CODEOWNERS). Until domain maintainers
are appointed, core maintainers review everything.

## How decisions are made

| Change | Process |
|---|---|
| A tool, recipe, catalog entry or fix | a normal pull request; one maintainer approval; CI green |
| A new utility (capability) | pull request touching `spec/capabilities/`; approval from a spec steward |
| Changing an existing contract, a media type, or the engine's architecture | an **RFC** in [docs/rfcs/](docs/rfcs/) first; discussed in the open; decided by core maintainers |

Strict at the seams, free inside: contracts change slowly and carefully; everything behind them
can change freely as long as the checks pass.

## Becoming a maintainer

Contribute regularly in a domain, review others' pull requests, and follow the project's rules
(utility first, one implementation per utility, credit every pioneer). Existing maintainers
nominate new ones; core maintainers confirm.

## Principles that aren't up for a vote

These are what the project is, see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md):

1. **Utility first** — people ask for what to do, never which tool.
2. **One utility, one implementation** — tools are added for new utilities, not as alternatives.
3. **No coupling** — no machine depends on another; any part can be replaced.
4. **Credit** — every project we build on is thanked on the Pioneers wall.
