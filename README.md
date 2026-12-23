# link.c2coder.eu

One page that says who I am and what I do, meant for sharing and QR codes. Czech at `/`, English at `/en/`; `/` sends visitors without Czech or Slovak to English.

- Texts, cards and links: `content/content.json`
- Card drawings: `templates/drawings/<icon>.svg`
- Look: `assets/c2/` is a copy from my `c2style` repo and gets overwritten, page-only rules go to `assets/site.css`

`python build.py` renders into `dist/`, `python build.py --serve` rebuilds on change at :8002. Pushing to `main` deploys to GitHub Pages.
