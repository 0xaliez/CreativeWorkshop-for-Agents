# recipe@1

```yaml
recipe: image.effect.negative-glow     # must match the file path under recipes/
version: 1.0.0
summary: One sentence.
input: Image                           # type of the primary input ([Image] in batch use comes from the CLI)
output: Image                          # type of the primary output — part of the block's contract
steps:                                 # a list = a chain (graph form: see docs/ARCHITECTURE.md §7)
  - geometry.scale: { factor: 2 }      # short name: resolved in the home domain of the current type
  - adjust.invert                      # no settings: just the name
  - image.filter.blur@1: { radius: 4 } # full ids and major-version pins are always allowed
```
