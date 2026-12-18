# Research: which utilities exist, and what covers each

**The question is never "how many tools do X?"** It is: *which utilities should CreativeWorkshop
offer, and which single open-source project covers each one best?*

## Method

1. **List the utilities** people and agents actually need in a domain, as capability IDs
   (`<domain>.<group>.<operation>`, filed under the type of the main input; generation under
   the type of the output). Priority: **P0** everyday · **P1** common · **P2** specialist.
2. **Cover them with as few projects as possible.** Prefer one project that covers twenty
   utilities well over twenty projects that cover one each. A project that is already chosen
   anywhere (FFmpeg, libvips, Pillow, vtracer …) is preferred when it does the job well.
3. **One project per utility.** Others that were looked at are recorded in the catalog as
   `triaged`, with what they *could* add later — never integrated as alternatives.
4. **Verify every fact** (license, last activity, release, archived) from GitHub or the package
   registry. Nothing from memory.
5. **Record gaps:** utilities with no good open-source option yet.

## Selection criteria, in order

| Criterion | Meaning |
|---|---|
| Automatable | CLI, library, scripting API or local service — runs headless on Linux and macOS |
| License | permissive first; copyleft (GPL/AGPL) only behind a process boundary, flagged; model weights checked separately |
| Alive | commits or releases in the last ~12 months, not archived |
| Breadth | how many of the domain's utilities it covers |
| Installable | pip / npm / cargo / brew / static binary / container — no manual build steps |
| Quality | the reference implementation people actually use |

## Outputs

- `docs/research/<domain>.md` — the domain's utility map: utility → project, with gaps.
- `catalog/projects/<host>/<owner>/<repo>.yaml` — one entry per project looked at.
- `docs/research/coverage.md` — the cross-domain summary: fewest projects, most utilities.
