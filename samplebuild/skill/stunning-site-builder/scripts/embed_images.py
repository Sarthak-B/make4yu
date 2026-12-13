#!/usr/bin/env python3
"""Turn index.html + images/ into ONE self-contained HTML file.

Usage: python scripts/embed_images.py path/to/index.html [--max 1600] [--quality 80] [--out single.html]
Compresses each local image referenced by src="..." or url(...) (JPEG/PNG/WebP) with Pillow,
then inlines it as a base64 data URI. PNGs with transparency stay PNG; everything else becomes JPEG.
"""
import re, sys, base64, io, argparse, pathlib

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("html"); ap.add_argument("--max", type=int, default=1600)
    ap.add_argument("--quality", type=int, default=80); ap.add_argument("--out", default=None)
    a = ap.parse_args()
    from PIL import Image
    p = pathlib.Path(a.html).resolve(); base = p.parent
    html = p.read_text(encoding="utf-8")
    cache = {}
    def encode(rel):
        if rel in cache: return cache[rel]
        f = (base / rel).resolve()
        if not f.exists(): return None
        im = Image.open(f); has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
        if max(im.size) > a.max: im.thumbnail((a.max, a.max))
        buf = io.BytesIO()
        if has_alpha: im.save(buf, "PNG", optimize=True); mime = "image/png"
        else: im.convert("RGB").save(buf, "JPEG", quality=a.quality, optimize=True, progressive=True); mime = "image/jpeg"
        uri = f"data:{mime};base64," + base64.b64encode(buf.getvalue()).decode(); cache[rel] = uri
        print(f"  {rel}: {f.stat().st_size//1024} KB → {len(buf.getvalue())//1024} KB")
        return uri
    def sub(m):
        rel = m.group(2)
        if rel.startswith(("data:", "http:", "https:", "//")): return m.group(0)
        u = encode(rel); return m.group(1) + (u or rel) + m.group(3)
    html = re.sub(r'(src=")([^"]+\.(?:jpe?g|png|webp))(")', sub, html, flags=re.I)
    html = re.sub(r"(url\(['\"]?)([^'\")]+\.(?:jpe?g|png|webp))(['\"]?\))", sub, html, flags=re.I)
    out = pathlib.Path(a.out) if a.out else p.with_name(p.stem + "-single.html")
    out.write_text(html, encoding="utf-8")
    print(f"Wrote {out} ({out.stat().st_size//1024} KB)")

if __name__ == "__main__":
    main()
