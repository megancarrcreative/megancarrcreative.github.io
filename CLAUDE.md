# Megan Carr portfolio site

A static rebuild of the former Adobe Portfolio site (megvcarr.myportfolio.com), made to look and behave the same. Megan edits it by asking Claude, so keep changes faithful to the existing look unless asked otherwise.

## How it fits together
- `content/site.json`: logo, top menu (`nav`), footer icons (`social`), and the gallery pages (`advertising` = Ads, also the homepage; `work` = Fun). Each gallery lists its covers in order: `href`, `title`, `image`, and an optional `rollover` image shown on hover.
- `content/pages/<slug>.html`: one file per project page, served at `/<slug>/`. Line 1 is a comment holding JSON settings: `title` (browser tab), optional `css` (page-only styles), optional `back_to_top_link`. The rest is the page's blocks, using the original Adobe class names so the styles keep working:
  - text: `project-module module text` > `rich-text` (fonts, sizes and colors are inline styles; body text is DM Sans, headings are georgia in pink `#f59cb0`)
  - image: `project-module module image` > `<img src data-full>` (`data-full` opens it in the lightbox)
  - image grid: `project-module module media_collection` > `grid--main[data-grid-max-images]` > `grid__item-container[data-width][data-height]` with `style="width:Wpx; flex-grow:W"` where W = 260 × width/height, plus a `grid__item-filler` with `padding-bottom` = height/width %. Optional `data-gap="N"` on the module sets the gutter (default 8px).
  - two columns: `project-module module tree` > `tree-wrapper` > `tree-child-wrapper style="flex: N"`
  - video / embed: `project-module module video` (or `embed`) wrapping a responsive iframe
  - button: `project-module module button` > `button-container` > `a.button-module`
- `assets/css/site.css`: all styles (theme colors at the top). `assets/css/fonts.css`: self-hosted fonts with Adobe's line spacing so text lines up exactly.
- `assets/js/site.js`: page fades, mobile menu, grids with a max-per-row, lightbox.
- `assets/images/`: full-size originals, one folder per page. The build makes smaller WebP copies automatically; never resize originals by hand.
- `build.py`: assembles everything into `_site/` (ignored by git). `python3 build.py --serve` previews at http://localhost:8000 (needs Pillow for image resizing: `pip install pillow`).

## Publishing
Pushing to `main` on GitHub runs `.github/workflows/deploy.yml`, which builds and publishes to GitHub Pages. A custom domain goes in a `CNAME` file at the repo root (one line, e.g. `megancarr.com`); the build copies it into the site.

## Notes
- Videos are still embedded from Adobe's video player (`www-ccv.adobe.io`). If Megan cancels Adobe, they may stop playing; replace them with YouTube/Vimeo embeds or self-hosted files.
- Keep URLs (slugs) unchanged so existing links keep working.
- After any change, build and check the affected pages at desktop (1440px) and phone (390px) widths before pushing.
