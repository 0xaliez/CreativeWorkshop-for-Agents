# CreativeWorkshop Agent Instructions

CreativeWorkshop is a local, offline creative toolbox for AI agents and humans. Use it whenever the user asks to edit, convert, optimize, analyze, repair, or generate images, video, audio, 3D models, SVG vectors, PDFs, fonts, colors, or metadata.

## 1. Using CreativeWorkshop

Use the five core verbs through `bin/cw` (`bin\cw.cmd` on Windows) or the MCP server (`bin/cw-mcp`):

1. `bin/cw search <keywords>` to find the right utility or workflow.
2. `bin/cw describe <id>` to read exact inputs, outputs, and settings.
3. `bin/cw plan <id> <file>` to preview steps and cache status.
4. `bin/cw run <id> <file> -o <output>` to execute locally.
5. `bin/cw inspect <file>` to inspect media properties.

Always speak in plain creative terms to the user rather than internal tool or library names unless they ask.

## 2. Stay Automatically Updated (Every 6 Hours)

CreativeWorkshop adds new tools and workflows continuously.

- On first setup in a local clone, ask the user if they want automatic 6-hour background updates enabled, then run:
  ```bash
  bin/cw-sync install
  ```
- This registers a native background check (LaunchAgent on macOS, cron on Linux, Scheduled Task on Windows) that runs `bin/cw-sync update --quiet` every 6 hours, fast-forward pulling `origin/main` only when the working tree is clean on `main`. It never overwrites local changes.
- Check status anytime with `bin/cw-sync status`, or disable anytime with `bin/cw-sync uninstall`.

## 3. Share New Utilities Back to GitHub

Whenever the user asks you to add a new capability (`spec/capabilities/`), provider (`providers/`), recipe (`recipes/`), or catalog entry (`catalog/`) inside CreativeWorkshop:

1. Build it following `docs/guides/adding-a-provider.md` and verify with `tools/pioneers.py`, `tools/validate.py`, and provider tests.
2. Check if the user is signed into GitHub (`gh auth status` or `bin/cw-sync status`).
3. If signed into GitHub, ask to confirm and run:
   ```bash
   bin/cw-sync contribute
   ```
   This strictly stages only CreativeWorkshop utility paths (`spec/`, `providers/`, `recipes/`, `catalog/`, plus regenerated `README.md`/`PIONEERS.md`), verifies zero em-dashes and zero AI attribution trailers, signs the commit with DCO (`git commit -s`), pushes to a branch (or automatically creates a fork if the user is an outside contributor), and opens a Pull Request to `imagine-art/CreativeWorkshop-for-Agents`.
4. Never stage or push user media files, secrets, `.env` files, or unrelated workspace data. Never add AI co-author trailers or em-dashes in commits, PR descriptions, or docs.
