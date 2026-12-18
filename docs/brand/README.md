# Brand

<img src="mark.svg" width="96" alt="CreativeWorkshop mark">

A multi-tool. One handle, every creative tool: ruler, pencil, marker, brush, pen and a magic wand for AI.
It sits on Imagine Art's purple.

## Files

| File | Use |
|---|---|
| `mark.svg`, `mark.png` (512px) | avatars, favicons, anywhere square |
| `logo-on-light.svg` | the logo on light backgrounds |
| `logo-on-dark.svg` | the logo on dark backgrounds |
| `social-preview.svg`, `social-preview.png` (1280x640) | link previews; upload in GitHub under Settings, General, Social preview |

## Colours

| | Hex |
|---|---|
| Purple, light to deep | `#6A3FE0` `#3A1A9A` `#1A0A4A` |
| Lavender | `#D9CCFF` |
| Ink | `#2A1270` |
| White | `#FFFFFF` |

## Type

The wordmark is set in [Geist](https://github.com/vercel/geist-font) by Vercel (SIL Open Font
License 1.1) and converted to outlines, so it looks the same everywhere.

## Please

- Keep the mark as it is: no recolouring, stretching or effects.
- Leave space around it at least as tall as the handle.
- Don't use it below 24px.

## Rebuilding

`source/` holds the scripts that draw every file. You need Python with `fonttools`, `uharfbuzz`
and `resvg-py`, plus `Geist-Regular.ttf`:

```bash
python docs/brand/source/build.py path/to/Geist-Regular.ttf docs/brand
```
