"""Mede a grade dos mapas das aventuras 1 a 10 usando as mesmas escolhas do conversor.
Uso: python map_cfg_old.py <pasta-com-as-revistas> <saida.json>"""
import sys, json, statistics, importlib.util
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
spec = importlib.util.spec_from_file_location('conv', str(here.parent / 'convert-images.py')); conv = importlib.util.module_from_spec(spec); spec.loader.exec_module(conv)
import gridtools as gt
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
NAMES = {1: {'esgoto': 'Esgoto', 'estrada-neve': 'Estrada de Neve', 'torre': 'Torre'}, 2: {'caverna': 'Caverna', 'floresta': 'Floresta', 'tundra': 'Tundra'},
 3: {'acampamento': 'Acampamento', 'emboscada': 'Emboscada', 'gruta': 'Gruta'}, 4: {'acampamento': 'Acampamento', 'montanha': 'Montanha', 'tundra': 'Tundra'},
 5: {'acampamento': 'Acampamento', 'garganta-do-troll': 'Garganta do Troll', 'trilha': 'Trilha'}, 6: {'salao': 'Salão', 'terraco': 'Terraço', 'trilha-dificil': 'Trilha Difícil'},
 7: {'masmorra-mestre': 'Masmorra (Mestre)', 'masmorra-tabletop': 'Masmorra (Jogadores)'}, 8: {'ceu': 'Céu', 'navio': 'Navio', 'rio': 'Rio'},
 9: {'arena': 'Arena', 'porto': 'Porto', 'salao': 'Salão'}, 10: {'camara': 'Câmara', 'praca-de-tyros': 'Praça de Tyros', 'tuneis': 'Túneis'}}
def plausible(g, width): return g and 0.015 * width <= g['size'] <= 0.2 * width
def measure(chosen, cands):
    f = chosen[2]; im = Image.open(f).convert('RGB'); w, h = im.size
    if chosen[0] in (1, 3) or chosen[0] == 0 and len(cands) == 1:
        g = gt.detect(im)
        if plausible(g, w) and (g['size'] > 0.07 * w or chosen[0] != 0): return {'w': w, 'h': h, 'size': g['size'], 'ox': g['offset_x'], 'oy': g['offset_y'], 'via': 'própria imagem'}
        return {'w': w, 'h': h, 'size': None, 'ox': None, 'oy': None, 'via': 'não detectada'}
    sib = sorted([c for c in cands if c[0] in (1, 3)], key=lambda c: c[0] != 3)
    for c in sib:
        im2 = Image.open(c[2]).convert('RGB'); g = gt.detect(im2)
        if g:
            r = w / im2.width
            return {'w': w, 'h': h, 'size': round(g['size'] * r, 1), 'ox': round(g['offset_x'] * r, 1), 'oy': round(g['offset_y'] * r, 1), 'via': Path(c[2]).name}
    return {'w': w, 'h': h, 'size': None, 'ox': None, 'oy': None, 'via': 'não detectada'}
if __name__ == '__main__':
    best, allc = conv.scan(Path(sys.argv[1]), list(range(1, 11)))
    res = {}
    for (n, kind, name), ch in sorted(best.items()):
        if kind != 'mapas': continue
        m = measure(ch, allc[(n, kind, name)])
        m.update({'name': NAMES[n].get(name, name), 'slug': name, 'file': str(ch[2])})
        res.setdefault(str(n), []).append(m)
        print(n, name, {k: m[k] for k in ('w', 'h', 'size', 'ox', 'oy', 'via')}, flush=True)
    json.dump(res, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
