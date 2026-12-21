# CreativeWorkshop Agent Instructions

CreativeWorkshop is a local, offline creative toolbox for AI agents and humans. Use it whenever the user asks to edit, convert, optimize, analyze, repair, or transform images, video, audio, 3D models, SVG vectors, PDFs, fonts, colors, or metadata.

## 1. Using CreativeWorkshop

Use the five core verbs through `bin/cw` (`bin\cw.cmd` on Windows) or the MCP server (`bin/cw-mcp`):

1. `bin/cw search <keywords>` to find the right utility or workflow.
2. `bin/cw describe <id>` to read exact inputs, outputs, and settings.
3. `bin/cw plan <id> <file>` to preview steps and cache status.
4. `bin/cw run <id> <file> -o <output>` to execute locally.
5. `bin/cw inspect <file>` to inspect media properties.

Always speak in plain creative terms to the user rather than internal tool or library names unless they ask.

## 2. Stay Automatically Updated (Every 6 Hours, Safe for Local Work)

CreativeWorkshop adds new tools and workflows continuously.

- On first setup in a local clone, offer to enable automatic 6-hour background updates by running:
  ```bash
  bin/cw-sync install
  ```
- This registers a native OS background check (LaunchAgent on macOS, cron on Linux, Scheduled Task on Windows) that runs `bin/cw-sync update --quiet` every 6 hours.
- **Zero risk to local work:** It checks `git status` first and only fast-forward pulls `origin/main` when the working tree is clean on `main`. Any uncommitted local files, edits, or feature branches are never overwritten or lost.
- Check status anytime with `bin/cw-sync status`, or disable anytime with `bin/cw-sync uninstall`.

## 3. When a Capability Is Missing: How to Build & Contribute It Back

If `bin/cw search` has no tool covering what the user asked for, you can build it cleanly inside CreativeWorkshop so it solves the user's task immediately AND can be shared with everyone:

1. **Choose the right layer:**
   - **Reusable multi-step workflow (chaining existing capabilities):** add one YAML file in `recipes/<domain>/<group>/<name>.yaml`.
   - **New open-source engine or operation:** read `docs/guides/adding-a-provider.md` and `CONTRIBUTING.md`, then add:
     - `catalog/projects/<host>/<owner>/<repo>.yaml` (license + source metadata)
     - `spec/capabilities/<domain>/<group>/<name>.yaml` (one primary input, one primary output, plain settings, never name a tool/provider inside contracts or recipes)
     - `providers/<tool>/` (`machine.yaml`, `requirements.txt` or minimal-fetch `source`/`binary`, `src/adapter.py` speaking `provider-protocol@1`, and `tests/test_adapter.py`)
2. **Follow non-negotiable repo rules:**
   - **Minimal fetch only:** never clone full upstream git history; use pinned PyPI wheels, sparse `source.paths`, or SHA256-verified single binaries.
   - **One utility, one implementation:** only add uncovered capabilities (`bin/cw search` first).
   - **Clean writing & attribution:** never use em-dashes (`U+2014`) and never add AI `Co-Authored-By:` trailers or AI attribution in commits, PR descriptions, or docs.
3. **Validate locally before submitting:**
   ```bash
   .venv/bin/python tools/pioneers.py
   .venv/bin/python tools/validate.py
   ```
   Also run the provider's unit tests (`tests/test_adapter.py`) and verify the new capability runs cleanly via `bin/cw run`.
4. **Auto-contribute via PR (when signed into GitHub):**
   - Check `gh auth status` (or `bin/cw-sync status`).
   - If the user is signed into GitHub, ask to confirm and run:
     ```bash
     bin/cw-sync contribute
     ```
   - `bin/cw-sync contribute` strictly stages ONLY CreativeWorkshop utility paths (`spec/`, `providers/`, `recipes/`, `catalog/`, plus regenerated `README.md`/`PIONEERS.md`), checks style guards, signs the commit with DCO (`git commit -s`), pushes to a branch (or automatically forks for external contributors), and opens a clean Pull Request to `imagine-art/CreativeWorkshop-for-Agents`.
   - Never stage or push private user media, secrets, `.env` files, or unrelated workspace data.
