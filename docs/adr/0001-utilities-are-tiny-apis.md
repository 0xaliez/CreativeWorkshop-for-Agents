# ADR 0001: Every utility is a tiny API

- **Status:** accepted
- **Date:** 2026-12-21

## Context

People hand CreativeWorkshop to their own AI. That AI must be able to colour-grade, rig a
character or convert a file without installing Inkscape, After Effects plugins or any other
whole application, and without spending the person's time reading an upstream codebase.
The open-source code that does the work already exists. Our job is to point at exactly the
part that does it, fetch only that, and run it.

## Decision

**For an agent, every utility is nothing more than a small API**: typed inputs in, typed
outputs out. How it is implemented is the toolbox's concern.

### 1. Fetch the smallest thing that works

A provider declares exactly one of these in `machine.yaml`, preferring the first that fits:

| Mode | What is fetched | Example |
|---|---|---|
| `requirements` | pinned packages into the provider's own environment | Pillow, librosa |
| `source` | a shallow sparse checkout of the listed `paths` at a pinned `ref`, nothing else | color-names |
| `binary` | one prebuilt binary for this OS and CPU, SHA256-verified | FFmpeg |

Never: a full clone, a GUI application, an installer, or code the utility does not call.

### 2. Point at the code, so nobody has to read it

A `source` block names the exact entry it calls:

```yaml
runtime:
  source:
    repo: https://github.com/owner/project
    ref: v1.2.3            # tag or commit, never a branch
    paths: [pkg/rig/autorig.py, pkg/rig/skeleton.py]
    entry: pkg.rig.autorig:rig_character
```

`cw describe <utility> --explain` prints the repo, ref, paths and entry. An agent that is
curious sees where the code lives in one line; an agent that is not never needs to.

### 3. Host bridges: when the engine lives inside the person's app

Some capabilities only exist inside a desktop application the person already uses, such as
rigging with Duik inside After Effects. The utility then does **not** install or drive the
application. It returns a **host bundle**: a ready-to-run script for that app plus the assets
it needs (for example a `.jsx` and separated character layers). The script calls the pinned
upstream API, fetched with a `source` block like any other code.

- Media type `HostBundle` with a `host` property (`after-effects`, ...).
- The bundle works without the app installed; running it is one step for the person
  (File, Scripts, Run Script File) or for their agent where the app has a command line.
- No GUI automation, ever.

## Consequences

- Agents get one uniform surface: search, describe, run. No setup, no reading.
- Upstream code stays in its own repository and is credited on the Pioneers wall.
- Adding a provider means naming exact paths and an entry, which reviewers can check at a glance.
- Host bridges need the person's app to finish the job; the utility says so in its description.
