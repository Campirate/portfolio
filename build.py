#!/usr/bin/env python3
"""Builds the static site from site.json into the repo root (index.html + one folder per page).

Usage: python3 build.py
Set "site_url" in site.json (e.g. "https://aliasgarcampwala.com") once you have a domain,
then rebuild to get canonical links, social preview images and a full sitemap.
"""
import html
import json
import struct
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
S = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
SITE_URL = S["site_url"].rstrip("/")
YEAR = date.today().year
e = html.escape


def jpeg_size(path):
    data = path.read_bytes()
    i = 2
    while i < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w, h
        i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    return None


def img(name, alt, root, cls="", sizes="(min-width: 900px) 50vw, 100vw", eager=False):
    size = jpeg_size(ROOT / "assets" / "img" / f"{name}-1600.jpg")
    dims = f' width="{size[0]}" height="{size[1]}"' if size else ""
    loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (
        f'<img class="{cls}" src="{root}assets/img/{name}-1600.jpg" '
        f'srcset="{root}assets/img/{name}-800.jpg 800w, {root}assets/img/{name}-1600.jpg 1600w" '
        f'sizes="{sizes}"{dims} alt="{e(alt)}" {loading} decoding="async">'
    )


def page(path, title, description, body, root, og_image="prometheus-hero", schema=None):
    url = f"{SITE_URL}/{path}" if SITE_URL else ""
    head_extra = ""
    if SITE_URL:
        head_extra += f'<link rel="canonical" href="{url}">\n'
        head_extra += f'<meta property="og:url" content="{url}">\n'
        head_extra += f'<meta property="og:image" content="{SITE_URL}/assets/img/{og_image}-1600.jpg">\n'
        head_extra += '<meta name="twitter:card" content="summary_large_image">\n'
    if schema:
        head_extra += f'<script type="application/ld+json">{json.dumps(schema)}</script>\n'
    nav_items = [("Work", f"{root}#work"), ("About", f"{root}about/"), ("Contact", f"{root}contact/")]
    nav = "".join(f'<a href="{h}">{t}</a>' for t, h in nav_items)
    if S["resume"]:
        nav += f'<a class="btn btn-small" href="{root}{S["resume"]}" target="_blank" rel="noopener">Résumé</a>'
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:type" content="website">
{head_extra}<link rel="icon" href="{root}assets/img/icon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="{root}assets/img/icon-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..900&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}assets/css/style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="{root}" aria-label="{e(S['name'])} — home">
      <img src="{root}assets/img/icon-180.png" alt="" width="40" height="34">
      <span>{e(S['name'])}</span>
    </a>
    <button class="nav-toggle" aria-expanded="false" aria-controls="nav" aria-label="Menu"><span></span><span></span></button>
    <nav id="nav" class="nav">{nav}</nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap footer-inner">
    <p>© {YEAR} {e(S['name'])} · {e(S['location'])}</p>
    <p class="footer-links">
      <a href="mailto:{S['email']}">Email</a>
      <a href="{S['linkedin']}" target="_blank" rel="noopener">LinkedIn</a>
      <a href="{S['instagram']}" target="_blank" rel="noopener">Instagram</a>
    </p>
  </div>
</footer>
<script src="{root}assets/js/main.js" defer></script>
</body>
</html>
"""


def card(p, root, featured=False):
    meta = " · ".join(x for x in (p["category"], p["year"]) if x)
    sizes = "(min-width: 900px) 66vw, 100vw" if featured else "(min-width: 900px) 33vw, 100vw"
    return f"""<a class="card{' card-featured' if featured else ''} reveal" href="{root}{p['slug']}/" data-category="{e(p['category'])}">
  <div class="card-media" style="background:{p['card_bg']}">{img(p['cover'], p['cover_alt'], root, sizes=sizes, eager=featured)}</div>
  <div class="card-body">
    <h3>{e(p['title'])}</h3>
    <p>{e(p['tagline'])}</p>
    <span class="card-meta">{e(meta)}</span>
  </div>
</a>"""


def contact_band(root):
    return f"""<section class="band">
  <div class="wrap band-inner">
    <h2>Have a role or project in mind?</h2>
    <p>I'm open to industrial design, prototyping and model-making work.</p>
    <div class="band-actions">
      <a class="btn" href="mailto:{S['email']}">{S['email']}</a>
      <button class="btn btn-ghost" data-copy="{S['email']}">Copy email</button>
    </div>
  </div>
</section>"""


def build_home():
    root = ""
    projects = S["projects"]
    categories = []
    for p in projects:
        if p["category"] not in categories:
            categories.append(p["category"])
    chips = '<button class="chip is-active" data-filter="all">All</button>' + "".join(
        f'<button class="chip" data-filter="{e(c)}">{e(c)}</button>' for c in categories
    )
    cards = card(projects[0], root, featured=True) + "".join(card(p, root) for p in projects[1:])
    caps = "".join(f"<li><h3>{e(t)}</h3><p>{e(d)}</p></li>" for t, d in S["capabilities"])
    body = f"""<section class="hero wrap">
  <p class="eyebrow">{e(S['role'])}</p>
  <h1>{e(S['hero_title'])}</h1>
  <p class="lede">{e(S['hero_text'])}</p>
  <div class="hero-actions">
    <a class="btn" href="#work">View work</a>
    <a class="btn btn-ghost" href="contact/">Get in touch</a>
  </div>
</section>
<section id="work" class="work wrap">
  <div class="section-head">
    <h2>Selected work</h2>
    <div class="chips" role="group" aria-label="Filter projects">{chips}</div>
  </div>
  <div class="grid">{cards}</div>
</section>
<section class="caps wrap">
  <h2>What I do</h2>
  <ul class="caps-list">{caps}</ul>
</section>
{contact_band(root)}"""
    schema = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": S["name"],
        "jobTitle": S["role"],
        "email": f"mailto:{S['email']}",
        "address": {"@type": "PostalAddress", "addressLocality": "Aurora", "addressRegion": "ON", "addressCountry": "CA"},
        "sameAs": [S["linkedin"], S["instagram"]],
    }
    if SITE_URL:
        schema["url"] = SITE_URL + "/"
    out = page("", f"{S['name']} — {S['role']}", S["description"], body, root, schema=schema)
    (ROOT / "index.html").write_text(out, encoding="utf-8")


def build_project(i):
    root = "../"
    projects = S["projects"]
    p = projects[i]
    nxt = projects[(i + 1) % len(projects)]
    meta = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in p["meta"])
    sections = "".join(
        f'<section class="cs-section reveal"><h2>{e(s["heading"])}</h2>'
        + "".join(f"<p>{e(par)}</p>" for par in s["body"])
        + "</section>"
        for s in p["sections"]
    )
    gallery = "".join(
        f'<figure class="g-item{" g-wide" if g.get("wide") else ""} reveal">'
        f'<a href="{root}assets/img/{g["img"]}-1600.jpg" data-lightbox>{img(g["img"], g["alt"], root, sizes="(min-width: 900px) 50vw, 100vw")}</a>'
        "</figure>"
        for g in p["gallery"]
    )
    body = f"""<article class="case">
  <header class="case-head wrap">
    <a class="back" href="{root}#work">← All work</a>
    <p class="eyebrow">{e(" · ".join(x for x in (p['category'], p['year']) if x))}</p>
    <h1>{e(p['title'])}</h1>
    <p class="lede">{e(p['tagline'])}</p>
  </header>
  <div class="case-hero" style="background:{p['card_bg']}">
    <a href="{root}assets/img/{p['cover']}-1600.jpg" data-lightbox>{img(p['cover'], p['cover_alt'], root, sizes="100vw", eager=True)}</a>
  </div>
  <div class="case-body wrap">
    <dl class="case-meta">{meta}</dl>
    <div class="case-text">{sections}</div>
  </div>
  <div class="gallery wrap">{gallery}</div>
  <nav class="next wrap" aria-label="Next project">
    <a href="{root}{nxt['slug']}/">
      <span class="eyebrow">Next project</span>
      <span class="next-title">{e(nxt['title'])} →</span>
    </a>
  </nav>
</article>
{contact_band(root)}"""
    out = page(f"{p['slug']}/", f"{p['title']} | {S['name']} — Industrial Designer", p["tagline"], body, root, og_image=p["cover"])
    d = ROOT / p["slug"]
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(out, encoding="utf-8")


def build_about():
    root = "../"
    paras = "".join(f"<p>{e(x)}</p>" for x in S["about"])
    caps = "".join(f"<li>{e(t)}</li>" for t, _ in S["capabilities"])
    resume = (
        f'<a class="btn" href="{root}{S["resume"]}" target="_blank" rel="noopener">Download résumé</a>' if S["resume"] else ""
    )
    body = f"""<section class="about wrap">
  <div class="about-text">
    <p class="eyebrow">About</p>
    <h1>Designer, maker, tinkerer.</h1>
    {paras}
    <div class="hero-actions">{resume}<a class="btn btn-ghost" href="{root}contact/">Contact me</a></div>
  </div>
  <aside class="about-side">
    <div class="about-logo"><img src="{root}assets/img/logo-800.jpg" alt="Ali Builds logo" width="800" height="687" loading="lazy"></div>
    <h2>Skills</h2>
    <ul class="tag-list">{caps}</ul>
    <h2>Education</h2>
    <p>Industrial Design — Sheridan College, Faculty of Animation, Arts &amp; Design</p>
    <h2>Based in</h2>
    <p>{e(S['location'])}</p>
  </aside>
</section>
{contact_band(root)}"""
    out = page("about/", f"About | {S['name']} — Industrial Designer", f"About {S['name']}, an industrial designer, maker and model maker based in {S['location']}.", body, root)
    (ROOT / "about").mkdir(exist_ok=True)
    (ROOT / "about" / "index.html").write_text(out, encoding="utf-8")


def build_contact():
    root = "../"
    body = f"""<section class="contact wrap">
  <p class="eyebrow">Contact</p>
  <h1>Let's build something.</h1>
  <p class="lede">The fastest way to reach me is by email. I usually reply within a couple of days.</p>
  <ul class="contact-list">
    <li><span>Email</span><a href="mailto:{S['email']}">{S['email']}</a> <button class="link-btn" data-copy="{S['email']}">Copy</button></li>
    <li><span>LinkedIn</span><a href="{S['linkedin']}" target="_blank" rel="noopener">Aliasgar Campwala</a></li>
    <li><span>Instagram</span><a href="{S['instagram']}" target="_blank" rel="noopener">@aliasgerzc</a></li>
    <li><span>Location</span>{e(S['location'])}</li>
  </ul>
</section>"""
    out = page("contact/", f"Contact | {S['name']} — Industrial Designer", f"Get in touch with {S['name']} for industrial design, prototyping and model making work.", body, root)
    (ROOT / "contact").mkdir(exist_ok=True)
    (ROOT / "contact" / "index.html").write_text(out, encoding="utf-8")


def build_404():
    root = "/"
    body = f"""<section class="contact wrap">
  <p class="eyebrow">404</p>
  <h1>This page doesn't exist.</h1>
  <p class="lede">It may have moved. Try the <a href="{root}">home page</a> or the <a href="{root}#work">project list</a>.</p>
</section>"""
    (ROOT / "404.html").write_text(page("404.html", f"Page not found | {S['name']}", "Page not found.", body, root), encoding="utf-8")


def build_meta_files():
    paths = ["", "about/", "contact/"] + [f"{p['slug']}/" for p in S["projects"]]
    robots = "User-agent: *\nAllow: /\n"
    if SITE_URL:
        urls = "".join(f"  <url><loc>{SITE_URL}/{p}</loc></url>\n" for p in paths)
        (ROOT / "sitemap.xml").write_text(
            f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n',
            encoding="utf-8",
        )
        robots += f"Sitemap: {SITE_URL}/sitemap.xml\n"
    (ROOT / "robots.txt").write_text(robots, encoding="utf-8")


if __name__ == "__main__":
    build_home()
    for i in range(len(S["projects"])):
        build_project(i)
    build_about()
    build_contact()
    build_404()
    build_meta_files()
    print("Built", len(S["projects"]) + 4, "pages")
