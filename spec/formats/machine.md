# machine@1 — every machine.yaml

| Field | Required | Meaning |
|---|---|---|
| `machine` | yes | unique name, same as the folder |
| `kind` | yes | `module`, `provider`, `runtime`, `interface`, `crawler`, `kit` |
| `implements` | yes | the contract it fulfils, e.g. `store@1` |
| `requires` | no | contracts it needs, injected by assembly; `?` suffix = optional |
| `entry` | yes | file the composer or runtime loads/starts |
| `version`, `status`, `license`, `maintainers` | yes | its own lifecycle |
| `upstream`, `runtime`, `bindings` | providers | what it wraps, how it runs, what it does |

In-process Python machines expose `create(config: dict, deps: dict) -> object`.
`deps` is keyed by contract name (`store`, `runtime` …); a machine never names another machine.
