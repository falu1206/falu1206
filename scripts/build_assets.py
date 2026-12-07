"""Embed your images into the SVG cards so the art shows INSIDE the cards on GitHub.

Why: GitHub shows SVGs via <img>, which blocks external image links. Embedding the
picture as a data URI inside the SVG is the workaround.

Usage (from the repo root):
    pip install pillow
    python scripts/build_assets.py

Reads  assets/templates/*.template.svg
Needs  assets/hero.(png|jpg)          anime art for the hero card
       assets/avatar.(png|jpg)        your photo for the ID card
       assets/tools-art.(png|jpg)     optional, falls back to hero
Writes assets/hero-card.svg, assets/tools.svg, assets/field-stats.svg
Token format inside templates: {{IMG:name,fallback|maxsize}}
"""
import base64, io, re, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
EXTS = (".png", ".jpg", ".jpeg", ".webp")
BLANK = "data:image/gif;base64,R0lGODlhAQABAAAAACw="

def find(name):
    for ext in EXTS:
        p = ASSETS / f"{name}{ext}"
        if p.exists():
            return p
    return None

def data_uri(path, max_side):
    im = Image.open(path)   
    im.thumbnail((max_side, max_side), Image.LANCZOS)
    buf = io.BytesIO()
    if im.mode in ("RGBA", "LA", "P") and "A" in im.getbands():
        im.convert("RGBA").save(buf, "PNG", optimize=True); mime = "image/png"
    else:
        im.convert("RGB").save(buf, "JPEG", quality=85, optimize=True); mime = "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(buf.getvalue()).decode()

def render(match):
    names, size = match.group(1), int(match.group(2))
    for n in names.split(","):
        p = find(n.strip())
        if p:
            return data_uri(p, size)
    print(f"  ! no image found for {names}; leaving that slot empty")
    return BLANK

for tpl in sorted((ASSETS / "templates").glob("*.template.svg")):
    out = ASSETS / tpl.name.replace(".template", "")
    svg = re.sub(r"\{\{IMG:([^|}]+)\|(\d+)\}\}", render, tpl.read_text(encoding="utf-8"))
    out.write_text(svg, encoding="utf-8")
    print(f"built {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB)")
