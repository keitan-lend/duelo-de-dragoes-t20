"""Detecta o tamanho e o deslocamento da grade impressa em um mapa (linhas escuras equidistantes).
Uso: python detect_grid.py mapa.jpg  ->  imprime {'size':..,'offset_x':..,'offset_y':..,'cols':..,'rows':..}"""
import sys, json
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

def peaks(profile, minrun=1):
    thr = profile.mean() + 2.2 * profile.std()
    idx = np.where(profile > thr)[0]
    if not len(idx): return []
    groups, cur = [], [idx[0]]
    for i in idx[1:]:
        if i - cur[-1] <= 3: cur.append(i)
        else: groups.append(cur); cur = [i]
    groups.append(cur)
    return [float(np.mean(g)) for g in groups]

def spacing(pk):
    if len(pk) < 3: return None
    d = np.diff(pk); med = np.median(d)
    good = d[(d > med * 0.8) & (d < med * 1.2)]
    return float(np.mean(good)) if len(good) else None

def detect(path):
    im = Image.open(path).convert('L')
    a = np.asarray(im, dtype=np.float32)
    # contraste local de linha fina (vale para linha clara ou escura): pixel menos a média dos vizinhos a 5 px
    dx = np.abs(a[:, 5:-5] - 0.5 * (a[:, :-10] + a[:, 10:])).mean(axis=0)
    dy = np.abs(a[5:-5, :] - 0.5 * (a[:-10, :] + a[10:, :])).mean(axis=1)
    px = [p + 5 for p in peaks(dx)]
    py = [p + 5 for p in peaks(dy)]
    sx, sy = spacing(px), spacing(py)
    size = np.mean([v for v in (sx, sy) if v]) if (sx or sy) else None
    if not size: return None
    # linhas da grade = picos alinhados a múltiplos do espaçamento a partir do primeiro bom pico
    def refine(pk):
        if not pk: return []
        base = pk[0]
        return [p for p in pk if abs(((p - base) / size) - round((p - base) / size)) < 0.08]
    px, py = refine(px), refine(py)
    ox = px[0] % size if px else 0.0
    oy = py[0] % size if py else 0.0
    return {'size': round(size, 1), 'offset_x': round(ox, 1), 'offset_y': round(oy, 1),
            'cols_found': len(px), 'rows_found': len(py), 'width': im.width, 'height': im.height}

if __name__ == '__main__':
    print(json.dumps(detect(sys.argv[1])))
