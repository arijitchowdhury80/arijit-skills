"""
Finishing tools for a raster explainer: composite exact logos, and cut proofreading tiles.

  # Place the official logo file exactly (never let the image model draw it)
  python finish_image.py logo  diagram.png --logo assets/brand.png --corner top-right --height 64 --out final.png
  python finish_image.py logo  diagram.png --logo mark.png --at 812,214 --height 28 --out final.png

  # Cut the image into overlapping tiles at full resolution, so every word can be read
  # closely during the proofreading pass (vision models downscale large images).
  python finish_image.py tiles final.png --grid 3x2 --out-dir proof/

  # Record an approved baseline: sha256, size, and the content contract it was checked against
  python finish_image.py baseline final.png --contract contract.md

Needs Pillow (pip install pillow).
"""
import argparse
import hashlib
import json
from datetime import date
from pathlib import Path

from PIL import Image


def cmd_logo(a):
    base = Image.open(a.image).convert("RGBA")
    logo = Image.open(a.logo).convert("RGBA")
    h = a.height
    w = round(logo.width * h / logo.height)
    logo = logo.resize((w, h), Image.LANCZOS)
    if a.at:
        x, y = (int(v) for v in a.at.split(","))
    else:
        m = a.margin
        x = {"top-left": m, "bottom-left": m}.get(a.corner, base.width - w - m)
        y = {"top-left": m, "top-right": m}.get(a.corner, base.height - h - m)
    base.alpha_composite(logo, (x, y))
    out = Path(a.out or Path(a.image).with_name(Path(a.image).stem + "-logo.png"))
    base.convert("RGB").save(out) if out.suffix.lower() in (".jpg", ".jpeg") else base.save(out)
    print(json.dumps({"out": str(out), "logo": a.logo, "box": [x, y, w, h]}))


def cmd_tiles(a):
    im = Image.open(a.image)
    cols, rows = (int(v) for v in a.grid.lower().split("x"))
    ov = a.overlap
    tw, th = im.width // cols, im.height // rows
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    files = []
    for r in range(rows):
        for c in range(cols):
            box = (max(0, c * tw - ov), max(0, r * th - ov), min(im.width, (c + 1) * tw + ov), min(im.height, (r + 1) * th + ov))
            f = out / f"tile_r{r + 1}c{c + 1}.png"
            im.crop(box).save(f)
            files.append(str(f))
    print(json.dumps({"tiles": files, "note": "Read every tile; list each visible string and compare with the contract."}, indent=2))


def cmd_baseline(a):
    p = Path(a.image)
    data = p.read_bytes()
    im = Image.open(p)
    rec = {"file": p.name, "sha256": hashlib.sha256(data).hexdigest(), "size": list(im.size),
           "approved": str(date.today()), "contract": a.contract}
    side = p.with_suffix(".baseline.json")
    side.write_text(json.dumps(rec, indent=2))
    print(json.dumps(rec, indent=2))


ap = argparse.ArgumentParser()
sub = ap.add_subparsers(dest="cmd", required=True)
l = sub.add_parser("logo"); l.add_argument("image"); l.add_argument("--logo", required=True)
l.add_argument("--corner", default="top-right", choices=["top-left", "top-right", "bottom-left", "bottom-right"])
l.add_argument("--at"); l.add_argument("--height", type=int, default=64); l.add_argument("--margin", type=int, default=28); l.add_argument("--out")
t = sub.add_parser("tiles"); t.add_argument("image"); t.add_argument("--grid", default="3x2"); t.add_argument("--overlap", type=int, default=60); t.add_argument("--out-dir", default="proof")
b = sub.add_parser("baseline"); b.add_argument("image"); b.add_argument("--contract")
a = ap.parse_args()
{"logo": cmd_logo, "tiles": cmd_tiles, "baseline": cmd_baseline}[a.cmd](a)
