#!/usr/bin/env python3
"""Resize photos in originals/ into web-ready JPGs in assets/img/ (800px + 1600px).

Usage: pip install Pillow && python3 tools/optimize_images.py
Drop full-size photos (any format) into originals/ first; originals/ is not published.
"""
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "originals", ROOT / "assets" / "img"
SIZES, QUALITY = (800, 1600), 78

OUT.mkdir(parents=True, exist_ok=True)
for f in sorted(SRC.iterdir()):
    if f.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff"}:
        continue
    im = ImageOps.exif_transpose(Image.open(f))
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[3])
        im = bg
    im = im.convert("RGB")
    for w in SIZES:
        c = im.copy()
        c.thumbnail((w, w), Image.LANCZOS)
        dest = OUT / f"{f.stem}-{w}.jpg"
        c.save(dest, quality=QUALITY, optimize=True, progressive=True)
    print("ok", f.name)
