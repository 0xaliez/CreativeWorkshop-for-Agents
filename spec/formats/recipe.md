# recipe@1

```yaml
recipe: image.effect.negative-glow     # must match the file path under recipes/
version: 1.0.0
summary: One sentence.
input: Image                           # type of the primary input ([Image] in batch use comes from the CLI)
output: Image                          # type of the primary output, part of the block's contract
steps:                                 # a list = a chain (graph form: see docs/ARCHITECTURE.md §7)
  - geometry.scale: { factor: 2 }      # short name: resolved in the home domain of the current type
  - adjust.invert                      # no settings: just the name
  - image.filter.blur@1: { radius: 4 } # full ids and major-version pins are always allowed
```

## One file in, several out

Write `steps` as a map and it becomes a graph: every step has a name, and wires say what feeds it.

```yaml
recipe: video.social.post-kit
version: 1.0.0
summary: One sentence.
inputs: { clip: Video }                # exactly one, with a name and a type
outputs:                               # the first is the main output; each is written as its own file
  reel:     { type: Video,    from: $reel }
  captions: { type: Subtitle, from: $words }
steps:
  voice: { use: video.audio.extract,        in: $inputs.clip }
  words: { use: audio.transcribe.subtitles, in: $voice }
  reel:  { use: video.subtitle.burn-in,     in: { video: $inputs.clip, subtitle: $words }, with: { style: highlight } }
```

- **use** a block, feed it **in**puts, run it **with** settings.
- `in: $step` feeds the main input. Name the ports when a block takes several: `in: { video: $a, audio: $b }`.
- `$step` is that step's main output, `$step.port` is any other.
- A step reads only from the steps above it, so a graph can never loop.
- Types are checked on every wire and every output before anything runs.
