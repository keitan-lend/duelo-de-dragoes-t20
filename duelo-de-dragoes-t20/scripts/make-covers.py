#!/usr/bin/env python3
"""Gera a capa de cada aventura (página 1 do PDF da revista) em assets/aventura-NN/capa.webp.
Uso: python scripts/make-covers.py <pasta com as pastas 'Revista Tormenta20 #N'> [--out assets]
Requer: poppler (pdftoppm) e pillow."""
import argparse, re, subprocess, tempfile
from pathlib import Path
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("root"); ap.add_argument("--out", default="assets")
args = ap.parse_args()
n_ok = 0
for d in sorted(Path(args.root).iterdir()):
    m = re.search(r"#\s*(\d+)", d.name)
    if not d.is_dir() or not m:
        continue
    pdfs = [p for p in d.glob("*.pdf") if "grid" not in p.name.lower()]
    if not pdfs:
        continue
    n = int(m.group(1))
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / "capa"
        subprocess.run(["pdftoppm", "-f", "1", "-l", "1", "-r", "90", "-png", "-singlefile", str(pdfs[0]), str(base)], check=True)
        im = Image.open(str(base) + ".png").convert("RGB")
    im.thumbnail((520, 720))
    dst = Path(args.out) / f"aventura-{n:02d}" / "capa.webp"
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst, "WEBP", quality=85, method=6)
    n_ok += 1
    print(f"capa {n:02d} -> {dst}")
print(f"{n_ok} capas geradas")
