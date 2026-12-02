# Aliasgar Campwala — portfolio

Static site, no framework. All text and the project list live in `site.json`.

## Edit
1. Add photos to `originals/` and run `pip install Pillow && python3 tools/optimize_images.py` (makes 800px + 1600px JPGs in `assets/img/`).
2. Edit `site.json` (add a project by copying an existing entry; `cover`/`img` are file names without `-800.jpg`).
3. Run `python3 build.py`, then preview with `python3 -m http.server 8080`.

## Résumé
Put `resume.pdf` in the repo root and set `"resume": "resume.pdf"` in `site.json`; the header and About page then show a Résumé button.

## Hosting + custom domain
Works on any static host (GitHub Pages, Netlify, Cloudflare Pages) — no build step needed on the host, the generated HTML is committed.
When you buy a domain:
1. Set `"site_url": "https://yourdomain.com"` in `site.json` and run `python3 build.py` (adds canonical links, social preview images, `sitemap.xml`).
2. Connect the domain in your host's settings (GitHub Pages: add a `CNAME` file containing `yourdomain.com`).
3. Page paths match the old Wix site (`/prometheus-heater`, `/unwind`, `/bumble-bee`, `/about`, `/contact`).
