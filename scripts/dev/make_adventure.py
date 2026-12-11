"""Monta o documento Adventure de uma aventura a partir de uma configuração JSON.
Uso: python make_adventure.py config.json
Config: {"number":12,"title":"A Casa Oculta","actors":"actors12.json",
         "handouts":[["Nome","slug-do-arquivo"],...],
         "maps":[{"name":"Casa","slug":"casa","w":2539,"h":3366,"ox":57.5,"oy":182.5}],"seed":1212}"""
import json, glob, copy, random, string, sys
from pathlib import Path
cfg = json.load(open(sys.argv[1], encoding='utf-8'))
N = cfg['number']; TITLE = cfg['title']; NN = f'{N:02d}'
rnd = random.Random(cfg.get('seed', 5000 + N)); alpha = string.ascii_letters + string.digits
def nid(): return ''.join(rnd.choice(alpha) for _ in range(16))
import hashlib
def stable(*parts):
    h = int(hashlib.sha1('|'.join(map(str, parts)).encode()).hexdigest(), 16)
    return ''.join(alpha[(h // 62 ** i) % 62] for i in range(16))   # id fixo: não muda ao regenerar
SRC = Path('packs-src/aventuras')
base = sorted(glob.glob(str(SRC / '10-castelo-escarlate_*.json')))[0]
adv = json.load(open(base, encoding='utf-8'))
pf = json.load(open(sorted(glob.glob(str(SRC / 'pasta-aventura-10_*.json')))[0], encoding='utf-8'))
actors = json.load(open(cfg['actors'], encoding='utf-8'))
MOD = f'modules/duelo-de-dragoes-t20/assets/aventura-{NN}'
STATS = {"coreVersion": "14.370", "systemId": "tormenta20", "systemVersion": "1.6.7", "createdTime": None, "modifiedTime": None,
         "lastModifiedBy": None, "compendiumSource": None, "duplicateSource": None, "exportSource": None}
def norm_item(i):
    i['_id'] = i.get('_id') if i.get('_id') not in (None, 'tmp') else nid()
    i['folder'] = None; i['ownership'] = {'default': 0}; i.setdefault('flags', {}); i['_stats'] = copy.deepcopy(STATS)
    for k in ('uuid', '_key'): i.pop(k, None)
    for e in i.get('effects', []) or []:
        e['_id'] = nid()
        e.pop('_key', None); e['_stats'] = copy.deepcopy(STATS)

TPL = json.load(open(Path(__file__).resolve().parent / 'scene-v14-modelo.json', encoding='utf-8'))
def make_scene(m, i, folder_id):
    """Cena no formato do Foundry v14 (o fundo fica em levels[0].background.src). Modelo: cena exportada do v14."""
    sc = copy.deepcopy(TPL)
    size = round(m.get('size', 300))
    sc.update({'_id': nid(), 'name': m['name'], 'folder': folder_id, 'sort': (i + 1) * 100000, 'navigation': False,
               'width': m['w'], 'height': m['h'], 'padding': 0, 'shiftX': round(m['ox'] % size), 'shiftY': round(m['oy'] % size),
               'flags': {}, 'ownership': {'default': 0}, '_stats': copy.deepcopy(STATS)})
    sc['grid'].update({'size': size, 'alpha': 0.2})
    lv = sc['levels'][0]
    lv['name'] = m['name']; lv['background']['src'] = f"{MOD}/mapas/{m['slug']}.webp"; lv['_stats'] = copy.deepcopy(STATS)
    return sc

pid = stable('pasta-aventura', N); pfN = copy.deepcopy(pf); pfN.update({'_id': pid, '_key': f'!folders!{pid}', 'name': f'Aventura {NN}', 'sort': 0}); pfN['_stats'] = copy.deepcopy(STATS)
for old in SRC.glob(f'pasta-aventura-{NN}_*.json'): old.unlink()
for old in SRC.glob(f'{NN}-*_*.json'): old.unlink()
(SRC / f'pasta-aventura-{NN}_{pid}.json').write_text(json.dumps(pfN, ensure_ascii=False, indent=2), encoding='utf-8')
ftpl = copy.deepcopy(adv['folders'][0]); folders = []; fid = {}
for typ in ('Actor', 'Scene', 'JournalEntry'):
    root = copy.deepcopy(ftpl); root.update({'_id': nid(), 'type': typ, 'folder': None, 'name': 'Duelo de Dragões', 'sort': 0, 'color': '#6b0606'}); root['_stats'] = copy.deepcopy(STATS)
    kid = copy.deepcopy(ftpl); kid.update({'_id': nid(), 'type': typ, 'folder': root['_id'], 'name': f'{NN} - {TITLE}', 'sort': 100000, 'color': '#c01c28'}); kid['_stats'] = copy.deepcopy(STATS)
    folders += [root, kid]; fid[typ] = kid['_id']
for a in actors:
    a['folder'] = fid['Actor']; a['_stats'] = copy.deepcopy(STATS); a['_id'] = a.get('_id') or nid()
    for i in a['items']: norm_item(i)
scenes = [make_scene(m, i, fid['Scene']) for i, m in enumerate(cfg['maps'])]
def journal(nome, slugname, i):
    return {"_id": nid(), "name": nome, "pages": [{"_id": nid(), "name": nome, "type": "image", "title": {"show": True, "level": 1}, "image": {"caption": ""},
        "text": {"format": 1}, "video": {"controls": True, "volume": 0.5}, "src": f"{MOD}/handouts/{slugname}.webp", "system": {}, "sort": 0,
        "ownership": {"default": -1}, "flags": {}, "_stats": copy.deepcopy(STATS)}], "folder": fid['JournalEntry'], "sort": (i + 1) * 100000,
        "ownership": {"default": 0}, "flags": {}, "_stats": copy.deepcopy(STATS)}
journals = [journal(n, s, i) for i, (n, s) in enumerate(cfg['handouts'])]
aid = stable('aventura', N); doc = copy.deepcopy(adv)
doc.update({'_id': aid, '_key': f'!adventures!{aid}', 'name': TITLE, 'img': f'modules/duelo-de-dragoes-t20/assets/aventura-{NN}/capa.webp', 'caption': f'Revista T20, Edição {NN}, Duelo de Dragões - {TITLE}', 'description': '<p style="text-align:justify">' + json.load(open(Path(__file__).resolve().parent / 'specs' / 'resumos.json', encoding='utf-8')).get(str(N), '') + '</p>', 'folder': pid, 'sort': 0,
    'actors': actors, 'scenes': scenes, 'journal': journals, 'items': [], 'tables': [], 'macros': [], 'cards': [], 'playlists': [], 'combats': [], 'folders': folders})
doc['_stats'] = copy.deepcopy(STATS)
slug = ''.join(c if c.isalnum() else '-' for c in TITLE.lower().encode('ascii', 'ignore').decode()).strip('-')
out = SRC / f'{NN}-{slug}_{aid}.json'; out.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding='utf-8')
ids = []
for a in actors:
    ids.append(a['_id']); ids += [i['_id'] for i in a['items']]; ids += [e['_id'] for i in a['items'] for e in (i.get('effects') or [])]
ids += [s['_id'] for s in scenes] + [j['_id'] for j in journals] + [f['_id'] for f in folders]
print('gravado', out.name, f'({out.stat().st_size // 1024} KB) | atores', len(actors), '| itens', sum(len(a["items"]) for a in actors), '| cenas', len(scenes), '| diários', len(journals), '| ids duplicados:', len(ids) - len(set(ids)))
