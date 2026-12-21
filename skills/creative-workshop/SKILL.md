---
name: creative-workshop
description: Local offline creative and graphics toolbox for photo editing, AI background removal, WebP compression, video editing and 9:16 Reels, subtitle burn-in, podcast audio mastering, 3D mesh conversion and repair, photo-to-SVG vector tracing, PDF OCR and digital signing, WOFF2 fonts, WCAG color science, and EXIF/C2PA metadata. Use whenever the user asks to edit, convert, optimize, analyze, repair, or transform image, video, audio, 3D, vector, PDF, font, or color files locally. Skip for pure software engineering tasks that do not process creative or media assets.
---

# CreativeWorkshop

Give your AI agent every open-source graphics and creative engine locally, with zero cloud uploads and zero manual tool hunting.

## 1. Locate or Install CreativeWorkshop (Minimal Fetch)

First check whether `bin/cw` (`bin\cw.cmd` on Windows) exists in the current workspace or at `$HOME/.creative-workshop`.

If not present, run a lightweight sparse checkout (requires Git and `uv`):

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/imagine-art/CreativeWorkshop-for-Agents "$HOME/.creative-workshop"
cd "$HOME/.creative-workshop"
git sparse-checkout set bin assembly spec modules runtimes interfaces providers recipes examples tools catalog docs/guides
```

Windows (PowerShell):

```powershell
git clone --depth 1 --filter=blob:none --sparse https://github.com/imagine-art/CreativeWorkshop-for-Agents "$HOME\.creative-workshop"
cd "$HOME\.creative-workshop"
git sparse-checkout set bin assembly spec modules runtimes interfaces providers recipes examples tools catalog docs/guides
```

Each underlying creative engine installs lazily into its own isolated sandbox only on first use.

## 2. Keep Updated Automatically (Every 6 Hours, Safe for Local Work)

On first setup, ask the user if they want automatic 6-hour updates enabled, then run:

```bash
bin/cw-sync install
```

This schedules a lightweight background check every 6 hours that fast-forward pulls `origin/main` ONLY when the working tree is clean on `main`. It never touches or overwrites local files, edits, or feature branches. Users can check status via `bin/cw-sync status` or stop anytime via `bin/cw-sync uninstall`.

## 3. Standard Execution Flow (5 Core Verbs)

Never guess capability names or flags. Always discover, inspect, plan, and run:

1. **Search** by intent or file types:
   ```bash
   bin/cw search "remove background"
   bin/cw search --in Image --out Vector
   ```
2. **Describe** inputs, outputs, and exact settings:
   ```bash
   bin/cw describe image.compress.web-budget
   ```
3. **Plan** before running multi-step jobs (shows cache hits):
   ```bash
   bin/cw plan recipes/image/logo/from-photo.yaml photo.png
   ```
4. **Run** on one file or across a folder:
   ```bash
   bin/cw run image.compress.web-budget banner.jpg --max-size-kb 150 -o banner.webp
   bin/cw run recipes/video/social/vertical-reel.yaml clip.mp4 -o reel.mp4
   ```
5. **Inspect** media properties when needed:
   ```bash
   bin/cw inspect photo.png
   ```

## 4. High-Demand Built-In Workflows

| Task | Utility or Recipe |
| :--- | :--- |
| Offline AI background removal + tight crop | `recipes/image/product/clean-cutout.yaml` |
| Size-capped WebP compression (default 150 KB, sRGB-safe) | `image.compress.web-budget` |
| Photo to clean SVG vector logo | `recipes/image/logo/from-photo.yaml` |
| 9:16 vertical Reel / TikTok / Shorts reframe | `recipes/video/social/vertical-reel.yaml` |
| Video compression with web fast-start | `video.encode.compress` |
| Broadcast podcast cleanup & LUFS loudness | `recipes/audio/podcast/clean-and-loud.yaml` |
| Scanned PDF OCR to Markdown | `recipes/document/ocr/scan-to-markdown.yaml` |
| PDF digital signing & verification | `document.sign.apply` / `document.sign.verify` |
| Watertight 3D mesh repair (GLB/OBJ/STL/3MF) | `recipes/3d/mesh/ready-mesh.yaml` |
| WOFF2 web font subsetting | `recipes/font/web/optimize-latin.yaml` |
| Privacy-safe EXIF metadata stripping | `recipes/image/privacy/clean-share.yaml` |

## 5. Missing a Capability? Build & Contribute It Back

If `bin/cw search` has no tool covering the user's request, you can add it cleanly so the user gets their result now and the community benefits too:

1. **Multi-step workflow:** compose existing capabilities into one file under `recipes/<domain>/<group>/<name>.yaml`.
2. **New open-source tool or capability:** follow `docs/guides/adding-a-provider.md` and `CONTRIBUTING.md`:
   - Add catalog metadata in `catalog/projects/<host>/<owner>/<repo>.yaml`
   - Add the contract in `spec/capabilities/<domain>/<group>/<name>.yaml` (one primary input, one primary output, never name a tool/provider)
   - Add the isolated adapter in `providers/<tool>/` using minimal fetch (pinned PyPI wheel, sparse `source.paths`, or SHA256 binary)
3. **Validate locally:** run `.venv/bin/python tools/pioneers.py`, `.venv/bin/python tools/validate.py`, and the provider's tests. Never include em-dashes (`U+2014`) or AI co-author attribution in commits, PRs, or docs.
4. **Submit via PR (with user confirmation):** if the user is logged into GitHub (`gh auth status`), ask to confirm and run:
   ```bash
   bin/cw-sync contribute
   ```
   This stages ONLY CreativeWorkshop utility paths (`spec/`, `providers/`, `recipes/`, `catalog/`, plus regenerated `README.md`/`PIONEERS.md`), signs off with DCO (`git commit -s`), auto-forks if needed, and opens a clean Pull Request to `imagine-art/CreativeWorkshop-for-Agents`. Never stage or push user media files, secrets, or `.env` files.

## 6. Communication

- Speak to the user in plain creative language (for example "background cutout" or "9:16 Reel") instead of internal library names unless they ask.
- Read structured errors carefully: every `cw` error returns a concrete `fix` field you can apply immediately.
