"""Garante ids únicos entre as aventuras (atores, pastas filhas) e pastas-raiz compartilhadas.
No Foundry, documentos de nível superior com o mesmo _id em aventuras diferentes entram em conflito na importação.
Uso: python normalize_ids.py   (roda sobre packs-src/aventuras/*)"""
import json, glob, hashlib, re, string
from pathlib import Path
alpha = string.ascii_letters + string.digits
def stable(*parts):
    h = int(hashlib.sha1('|'.join(map(str, parts)).encode()).hexdigest(), 16)
    return ''.join(alpha[(h // 62 ** i) % 62] for i in range(16))
ROOT = {'Actor': 'Z4CcsmApPPryXYtp', 'Scene': stable('raiz', 'Scene'), 'JournalEntry': stable('raiz', 'JournalEntry')}   # o ator já era a raiz do módulo original
SRC = Path(__file__).resolve().parent.parent.parent / 'packs-src' / 'aventuras'
for f in sorted(SRC.glob('[0-9]*-*_*.json')):
    N = int(re.match(r'(\d+)-', f.name).group(1))
    d = json.loads(f.read_text(encoding='utf-8'))
    # pastas
    kid = {}
    for fo in d['folders']:
        t = fo['type']
        if fo['folder'] is None:
            fo['_id'] = ROOT[t]; fo['name'] = 'Duelo de Dragões'; fo['sort'] = 0
        else:
            kid[t] = fo
    for t, fo in kid.items():
        fo['_id'] = stable('filho', t, N); fo['folder'] = ROOT[t]
    d['folders'].sort(key=lambda fo: (fo['folder'] is not None, fo['type']))        # raízes antes dos filhos
    # atores: id único por aventura, nome e posição
    for i, a in enumerate(d['actors']):
        a['_id'] = stable('ator', N, a['name'], i); a['folder'] = kid['Actor']['_id']
    for s in d['scenes']: s['folder'] = kid['Scene']['_id']
    for j in d['journal']: j['folder'] = kid['JournalEntry']['_id']
    f.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding='utf-8')
print('ids normalizados')
