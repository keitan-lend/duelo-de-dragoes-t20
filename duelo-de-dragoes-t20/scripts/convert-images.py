#!/usr/bin/env python3
"""
Converte tokens, handouts e mapas das revistas para WebP, com nomes padronizados.

Uso:
    python scripts/convert-images.py "<pasta com as pastas 'Revista Tormenta20 #N'>" [--out assets] [--unzip] [--dry-run]

Saída:
    assets/aventura-NN/tokens/<nome>.webp
    assets/aventura-NN/handouts/<nome>.webp
    assets/aventura-NN/mapas/<nome>.webp
    assets/index.json   (lista de tudo que foi gerado, para ligar atores/cenas às imagens)

Regras:
  - Mapas: usa a versão "sem grid" (o Foundry desenha a própria grade). Se não existir,
    usa a "grid online". Versões "grid impressão" são ignoradas.
  - Versões "Roll20" (reduzidas) só entram quando NÃO existe o original do mesmo mapa.
  - Pastas "webp_converted": só são usadas quando NÃO existe o original da mesma imagem.
  - Revista sem pastas Tokens/Handouts/Mapas (caso da #20): arquivos "RT20 20 - Nome" viram
    handouts e os demais viram mapas.
  - Wallpapers são ignorados.
  - Zips dentro das revistas (ex.: "Extras.zip"): use --unzip para descompactá-los automaticamente.
  - --dry-run mostra o que seria gerado, sem converter nada.
  - Mapas com grade impressa (qualquer versao que nao seja "sem grid") saem com a grade apagada e os dados
    dela (tamanho em pixels e deslocamento) vao para o index.json; use --keep-grid para manter a grade.
  - Requer: pip install pillow numpy
"""
import argparse, json, re, shutil, sys, unicodedata, zipfile
from pathlib import Path
from PIL import Image
try:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import gridtools
except Exception:      # numpy ausente
    gridtools = None

Image.MAX_IMAGE_PIXELS = None
EXTS = {".png", ".jpg", ".jpeg", ".webp"}
KINDS = {"tokens": "tokens", "token": "tokens", "handouts": "handouts", "handout": "handouts",
         "mapas": "mapas", "mapa": "mapas"}
QUALITY = {"tokens": 90, "handouts": 85, "mapas": 82}
WEBP_MAX = 16383
ROLL20 = r"[\s_(-]*rol{2,3}20\)?"   # aceita o typo "Rolll20" de uma das revistas


def slug(text: str) -> str:
    # alguns extratores de zip gravam acentos como "#U00e7"; desfaz isso
    text = re.sub(r"#U([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), text)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")


def clean_stem(stem: str) -> str:
    # remove prefixos tipo "RT20 5 - " / "Rt20 5 -" / "RT20 - " (algumas revistas não têm o número)
    stem = re.sub(r"^rt\s*20\s*(\d+\s*)?-\s*", "", stem, flags=re.I)
    return re.sub(r"\s*\(\d+\)$", "", stem)  # "Ginete de serpe (1)" -> "Ginete de serpe"


def map_variant(stem: str):
    """Retorna (nome_base, rank) ou (None, None) se for versão a ignorar."""
    stem = re.sub(r"#U([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), stem)
    s = stem.lower()
    printed_impress = "impress" in s
    rank = 0 if "sem grid" in s or "sem_grid" in s else (1 if "grid" in s or "online" in s else 0)   # qualquer "grid" sem "sem" = grade impressa
    if printed_impress:
        rank = 3  # versão para impressão (alta resolução, com grade impressa)
    if re.search(r"rol{2,3}20", s):
        rank = 2  # versão reduzida para o Roll20: só entra se não houver o original
    base = re.sub(ROLL20, "", stem, flags=re.I)
    base = re.sub(r"\b(sem grid|grid online|grid impress\w*|grid)\b", "", base, flags=re.I)
    base = re.sub(r"\s+[A-Z]$", "", base.strip())  # sufixo " B"
    base = re.sub(r"[\s_-]*final$", "", base.strip(), flags=re.I)  # "salao_final" = "salao"
    return base.strip(" -_"), rank


def _px(f):
    with Image.open(f) as im:
        return im.width * im.height


def choose_map(cands):
    """cands: lista de (rank, veio_de_webp_converted, caminho). rank 0 = sem grade, 1 = grade online, 2 = Roll20, 3 = impressão.
    Usa a versão sem grade, a menos que exista uma versão com grade impressa com o dobro de pixels ou mais
    (nesse caso usa a de maior resolução e a grade é apagada na conversão)."""
    cands = sorted(cands, key=lambda c: (c[0], c[1]))
    sem = [c for c in cands if c[0] == 0]
    printed = [c for c in cands if c[0] in (1, 3)]
    big = max(printed, key=lambda c: _px(c[2]), default=None)
    if sem:
        if big and _px(big[2]) >= 2 * _px(sem[0][2]):
            return big
        return sem[0]
    if printed:
        return max(printed, key=lambda c: _px(c[2]))
    return cands[0]


def kind_of(rel: Path):
    for part in reversed([p.lower() for p in rel.parts[:-1]]):
        if part in KINDS:
            return KINDS[part]
    return None


def save_webp(src: Path, dst: Path, kind: str):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.suffix.lower() == ".webp":
        shutil.copy2(src, dst)
        return
    with Image.open(src) as im:
        im.load()
        if max(im.size) > WEBP_MAX:
            im.thumbnail((WEBP_MAX, WEBP_MAX), Image.LANCZOS)
        mode = "RGBA" if (im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)) else "RGB"
        im.convert(mode).save(dst, "WEBP", quality=QUALITY[kind], method=6)


def save_map(src: Path, dst: Path, keep_grid: bool):
    """Converte um mapa. Se a imagem tiver grade impressa (e não for uma versão sem grade), apaga a grade
    e devolve os dados dela (tamanho e deslocamento) para a cena do Foundry."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    info = None
    if src.suffix.lower() == ".webp" or gridtools is None:
        save_webp(src, dst, "mapas")
        return info
    with Image.open(src) as im:
        im.load()
        if max(im.size) > WEBP_MAX:
            im.thumbnail((WEBP_MAX, WEBP_MAX), Image.LANCZOS)
        rgb = im.convert("RGB")
    stem = src.stem.lower()
    printed = "sem grid" not in stem and "sem_grid" not in stem
    g = gridtools.detect(rgb) if printed else None
    if g:
        info = {k: g[k] for k in ("size", "offset_x", "offset_y", "width", "height")}
        if not keep_grid:
            rgb = gridtools.erase_grid(rgb, g)
    rgb.save(dst, "WEBP", quality=QUALITY["mapas"], method=6)
    return info


def scan(root: Path, only):
    """Varre as pastas das revistas e devolve (best, allc): o arquivo escolhido para cada imagem e todas as variantes de cada mapa."""
    # chave = (aventura, tipo, nome) -> (rank, from_webp_converted, caminho)
    best = {}
    allc = {}
    for issue_dir in sorted(root.iterdir()):
        m = re.search(r"#\s*(\d+)", issue_dir.name)
        if not issue_dir.is_dir() or not m:
            continue
        n = int(m.group(1))
        if only and n not in only:
            continue
        files = [f for f in issue_dir.rglob("*") if f.is_file() and f.suffix.lower() in EXTS]
        has_kind_dirs = any(kind_of(f.relative_to(issue_dir)) for f in files)
        for f in files:
            rel = f.relative_to(issue_dir)
            kind = kind_of(rel)
            if not kind and not has_kind_dirs and len(rel.parts) == 1:
                kind = "handouts" if re.match(r"rt\s*20", f.stem, re.I) else "mapas"
            if not kind or "wallpaper" in f.stem.lower():
                continue
            from_conv = any(p.lower() == "webp_converted" for p in f.parts)
            stem = clean_stem(f.stem)
            rank = 0
            if kind == "mapas":
                stem, rank = map_variant(stem)
                if stem is None:
                    continue
            name = slug(stem)
            key = (n, kind, name)
            cand = (rank, from_conv, f)
            if kind == "mapas":
                allc.setdefault(key, []).append(cand)
            elif key not in best or cand[:2] < best[key][:2]:
                best[key] = cand

    for key, cands in allc.items():
        best[key] = choose_map(cands)

    # versão Roll20 cujo nome é prefixo de um mapa original (ex.: "Covil_Roll20" x "Covil1") é duplicata
    for (n, kind, name), (rank, _, _) in list(best.items()):
        if kind == "mapas" and rank == 2:
            for (n2, k2, name2), (rank2, _, _) in best.items():
                if (n2, k2) == (n, kind) and rank2 != 2 and (name2.startswith(name) or name.startswith(name2)):
                    del best[(n, kind, name)]
                    break

    return best, allc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", help="pasta que contém 'Revista Tormenta20 #N'")
    ap.add_argument("--out", default="assets")
    ap.add_argument("--only", type=int, nargs="+", help="converter só estas aventuras (ex.: --only 11 12)")
    ap.add_argument("--keep-grid", action="store_true", help="não apagar a grade impressa dos mapas")
    ap.add_argument("--dry-run", action="store_true", help="só mostra o que seria gerado")
    ap.add_argument("--unzip", action="store_true",
                    help="descompacta os .zip que estão dentro das revistas (para a pasta _x_<nome> ao lado do zip)")
    args = ap.parse_args()
    root, out = Path(args.root), Path(args.out)

    if args.unzip:
        for z in sorted(root.rglob("*.zip")):
            dest = z.parent / ("_x_" + z.stem)
            if not dest.exists():
                print(f"Descompactando {z.name} ...", flush=True)
                with zipfile.ZipFile(z) as zf:
                    zf.extractall(dest)

    best, allc = scan(root, args.only)

    index, total_in, total_out = [], 0, 0
    for (n, kind, name), (rank, from_conv, src) in sorted(best.items()):
        dst = out / f"aventura-{n:02d}" / kind / f"{name}.webp"
        total_in += src.stat().st_size
        if args.dry_run:
            print(f"[{n:02d}] {kind:8s} {name}.webp  <-  {src.name}")
        else:
            ginfo = None
            if kind == "mapas":
                ginfo = save_map(src, dst, args.keep_grid)
            else:
                save_webp(src, dst, kind)
            total_out += dst.stat().st_size
            print(f"[{n:02d}] {kind:8s} {name}.webp  ({src.stat().st_size//1024} KB -> {dst.stat().st_size//1024} KB)", flush=True)
        entry = {"aventura": n, "tipo": kind, "nome": name, "arquivo": dst.as_posix(), "origem": src.name}
        if not args.dry_run and kind == "mapas" and ginfo:
            entry["grade"] = ginfo
        index.append(entry)

    if args.dry_run:
        print(f"\n{len(index)} imagens ({total_in/1048576:.0f} MB de origem). Nada foi convertido (--dry-run).")
        return
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n{len(index)} imagens | {total_in/1048576:.1f} MB -> {total_out/1048576:.1f} MB")


if __name__ == "__main__":
    sys.exit(main())
