# Website

A one-page search over every utility, published to GitHub Pages by `.github/workflows/pages.yml`.

It maintains itself: on every change to `main`, `tools/build_site.py` regenerates
`site/data/utilities.json` from the contracts, recipes and research. Titles come from each
utility's id (`image.background.remove` → "Remove background"); a contract, recipe or research
decision can set its own `title:` when the automatic one reads poorly.

| File | What |
|---|---|
| `search.js` | the search engine: stemming, synonyms, typo tolerance, BM25 ranking, no dependencies |
| `app.js` | the page: results, filters, shareable `?q=` links |
| `index.html`, `style.css` | layout and look |

Run it locally:

```bash
.venv/bin/python tools/build_site.py && python3 -m http.server 8765 --directory site
```
