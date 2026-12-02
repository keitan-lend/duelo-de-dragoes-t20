"""Ferramentas para a grade impressa dos mapas: detectar (tamanho e deslocamento) e apagar.
Requer: pip install pillow numpy"""
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

def _peaks(profile):
    thr = profile.mean() + 2.2 * profile.std()
    idx = np.where(profile > thr)[0]
    if not len(idx): return []
    groups, cur = [], [idx[0]]
    for i in idx[1:]:
        if i - cur[-1] <= 3: cur.append(i)
        else: groups.append(cur); cur = [i]
    groups.append(cur)
    return [float(np.mean(g)) for g in groups]

def _spacing(pk):
    if len(pk) < 3: return None
    d = np.diff(pk); med = np.median(d)
    good = d[(d > med * 0.8) & (d < med * 1.2)]
    return float(np.mean(good)) if len(good) else None

def detect(im):
    """im: imagem PIL. Devolve dict com size, offset_x, offset_y, cols/rows encontradas, ou None."""
    a = np.asarray(im.convert('L'), dtype=np.float32)
    dx = np.abs(a[:, 5:-5] - 0.5 * (a[:, :-10] + a[:, 10:])).mean(axis=0)
    dy = np.abs(a[5:-5, :] - 0.5 * (a[:-10, :] + a[10:, :])).mean(axis=1)
    px = [p + 5 for p in _peaks(dx)]; py = [p + 5 for p in _peaks(dy)]
    sx, sy = _spacing(px), _spacing(py)
    size = np.mean([v for v in (sx, sy) if v]) if (sx or sy) else None
    if not size: return None
    def refine(pk):
        if not pk: return []
        base = pk[0]
        return [p for p in pk if abs(((p - base) / size) - round((p - base) / size)) < 0.08]
    px, py = refine(px), refine(py)
    if len(px) < 5 or len(py) < 5: return None
    return {'size': round(float(size), 1), 'offset_x': round(float(px[0] % size), 1), 'offset_y': round(float(py[0] % size), 1),
            'cols': len(px), 'rows': len(py), 'width': im.width, 'height': im.height, 'xs': [float(v) for v in px], 'ys': [float(v) for v in py]}

def _fit_positions(peaks, size, limit):
    """Ajusta uma reta aos picos detectados (corrige a deriva do espaçamento) e devolve todas as posições dentro da imagem."""
    p0 = peaks[0]
    k = np.array([round((p - p0) / size) for p in peaks], dtype=float)
    b, a = np.polyfit(k, np.array(peaks), 1)          # posição = a + b*k
    kmin = int(np.floor((0 - a) / b)) - 1; kmax = int(np.ceil((limit - a) / b)) + 1
    return [a + b * kk for kk in range(kmin, kmax + 1) if 0 <= a + b * kk < limit]

def erase_grid(im, g, half=3, thr=12):
    """Apaga as linhas da grade detectada, interpolando entre os pixels dos dois lados de cada linha."""
    a = np.asarray(im.convert('RGB')).astype(np.float32)
    def vertical(arr, positions):
        for x in positions:
            c = int(round(x))
            if c < half + 6 or c > arr.shape[1] - half - 7: continue
            l = arr[:, c - half - 3:c - half - 1].mean(axis=1)
            r = arr[:, c + half + 2:c + half + 4].mean(axis=1)
            mid = arr[:, c - 1:c + 2].mean(axis=1)
            mask = np.abs(mid - (l + r) / 2).mean(axis=1) > thr          # só onde a linha existe
            n = 2 * half + 1
            for kk, cc in enumerate(range(c - half, c + half + 1)):
                arr[mask, cc] = (l + (r - l) * ((kk + 1) / (n + 1)))[mask]
        return arr
    xs = _fit_positions(g['xs'], g['size'], a.shape[1]); ys = _fit_positions(g['ys'], g['size'], a.shape[0])
    a = vertical(a, xs)
    a = vertical(a.transpose(1, 0, 2).copy(), ys).transpose(1, 0, 2)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
