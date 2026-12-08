"""Atualiza uma das aventuras 1 a 10 (que vieram do módulo original só com atores):
fichas regeneradas a partir da revista, atores mantidos do original quando não há bloco de estatística,
tokens locais, cenas no formato v14 e handouts. Uso: python update_old_adventure.py N"""
import json, glob, copy, random, string, sys, hashlib
from pathlib import Path
N = int(sys.argv[1]); NN = f'{N:02d}'
rnd = random.Random(9000 + N); alpha = string.ascii_letters + string.digits
def nid(): return ''.join(rnd.choice(alpha) for _ in range(16))
SRC = Path('packs-src/aventuras')
f = sorted(glob.glob(str(SRC / f'{NN}-*_*.json')))[0]
doc = json.load(open(f, encoding='utf-8'))
MOD = f'modules/duelo-de-dragoes-t20/assets/aventura-{NN}'
STATS = {"coreVersion": "14.370", "systemId": "tormenta20", "systemVersion": "1.6.7", "createdTime": None, "modifiedTime": None, "lastModifiedBy": None, "compendiumSource": None, "duplicateSource": None, "exportSource": None}
KEEP = {1: {'Doce': 'doce', 'Nicanor': 'nicanor', 'Orendir': 'orendir', 'Safira': 'safira', 'Zaldrin': 'zaldrin'}, 10: {'Jornada': None, 'Zarllach': 'zarllach-fariell'}}
EXTRA_SIMPLE = {3: [('Nita', 'nita'), ('Trobo', 'trobo')]}
H = {2: [('Cultista de Kallyadranoch', 'cultista-de-kallyadranoch'), ('Jogo da Concha', 'jogo-da-concha'), ('Lobo Branco', 'lobo-branco'), ('Thalassa', 'thalassa'), ('Vila Abandonada', 'vila-abandonada')],
 3: [('Cerise', 'cerise'), ('Hip Higgarin', 'hip'), ('Kallyagrai do Frio', 'kallyagrai-do-frio'), ('Nita', 'nita'), ('Terra dos Pequenos', 'terra-dos-pequenos'), ('Trobo', 'trobo')],
 4: [('Aparelho de Mana', 'aperelho-de-mana'), ('Borr', 'borr'), ('Frisiano', 'frisiano'), ('Minotauro Adolescente', 'minotauro-adolescente'), ('Minotauro da Manada', 'minotauro-da-manada'), ('Serpe Branca', 'serpe-branca')],
 5: [('Arcano de Guerra', 'arcano-de-guerra'), ('Dame Lia', 'dame-lia'), ('Durgalinn Trança-Castanha', 'durgalinn-tranca-castanha'), ('Garganta do Troll', 'garganta-do-troll'), ('Ogra', 'ogra'), ('Purista', 'purista'), ('Vista de Villent', 'vista-de-villent')],
 6: [('Castelo dos Cavaleiros Celestes', 'castelo-dos-cavaleiros-celestes'), ('Dennis Stramm', 'dennis-stramm'), ('Hana', 'hana'), ('Serpe', 'serpe'), ('Sir Aegoron', 'sir-aegoron'), ('Sir Jann Marlinor', 'sir-jann-marlinor')],
 7: [('Covil', 'covil'), ('Cultista de Kallyadranoch', 'cultista-de-kallyadranoch'), ('Elemental do Veneno', 'elemental-do-veneno'), ('Estatueta', 'estatueta'), ('Kallyagrai do Veneno', 'kallyagrai-do-veneno'), ('Uriel', 'uriel')],
 8: [('Acácia', 'acacia'), ('Alvolis', 'alvolis'), ('Aranzirius', 'aranzirius'), ('Ária', 'aria'), ('Dame Lia', 'dame-lia'), ('Pentalépide', 'pentalepide'), ('Tabalinn', 'tabalinn')],
 9: [('Moggo Navalha', 'moggo-navalha'), ('Trina', 'trina'), ('Zakkrad', 'zakkrad')],
 10: [('Barão Fariell', 'barao-fariel'), ('Carta para o Barão', 'carta-para-o-barao'), ('Kallyagrai do Fogo', 'kallyagrai-do-fogo'), ('Kann’drazu', 'kann-drazu'), ('Mari Labareda', 'marissa-labareda')]}
DEFAULT_GRID = {1: (299.5, 75.0, 180.0)}
# --- pastas
folders = doc['folders']
for fo in folders:
    fo['name'] = fo['name'].replace('Escalarte', 'Escarlate')
actor_kid = next(fo for fo in folders if fo['name'].startswith(f'{NN} - ')); actor_root = next(fo for fo in folders if fo['_id'] == actor_kid['folder'])
title = actor_kid['name'].split(' - ', 1)[1]
ftpl = copy.deepcopy(actor_kid); fid = {'Actor': actor_kid['_id']}
for typ in ('Scene', 'JournalEntry'):
    root = copy.deepcopy(ftpl); root.update({'_id': nid(), 'type': typ, 'folder': None, 'name': 'Duelo de Dragões', 'sort': 0, 'color': '#6b0606'})
    kid = copy.deepcopy(ftpl); kid.update({'_id': nid(), 'type': typ, 'folder': root['_id'], 'name': f'{NN} - {title}', 'sort': 100000, 'color': '#c01c28'})
    for x in (root, kid): x['_stats'] = copy.deepcopy(STATS)
    folders += [root, kid]; fid[typ] = kid['_id']
# --- atores
def norm_item(i):
    i['_id'] = i.get('_id') if i.get('_id') not in (None, 'tmp') else nid()
    i['folder'] = None; i['ownership'] = {'default': 0}; i.setdefault('flags', {}); i['_stats'] = copy.deepcopy(STATS)
    for k in ('uuid', '_key'): i.pop(k, None)
    for e in i.get('effects', []) or []:
        e['_id'] = nid(); e.pop('_key', None); e['_stats'] = copy.deepcopy(STATS)
gen = json.load(open(f'/tmp/sbh/actors{N}.json', encoding='utf-8'))
for a in gen:
    a['folder'] = fid['Actor']; a['_stats'] = copy.deepcopy(STATS); a['_id'] = a.get('_id') or nid()
    for i in a['items']: norm_item(i)
def set_token(a, tk):
    if tk is None: return
    p = f'{MOD}/tokens/{tk}.webp'; a['img'] = p
    a.setdefault('prototypeToken', {}).setdefault('texture', {})['src'] = p
kept = []
for key, tk in KEEP.get(N, {}).items():
    a = next((x for x in doc['actors'] if x['name'].lower().startswith(key.lower())), None)
    if a: set_token(a, tk); a['_stats'] = copy.deepcopy(STATS); kept.append(a)
tpl = None
if N in EXTRA_SIMPLE:
    d1 = json.load(open(sorted(glob.glob(str(SRC / '01-*_*.json')))[0], encoding='utf-8'))
    tpl = next(x for x in d1['actors'] if x['name'].lower().startswith('doce'))
    for nome, tk in EXTRA_SIMPLE[N]:
        a = copy.deepcopy(tpl); a.update({'_id': nid(), 'name': nome, 'folder': fid['Actor']}); a['prototypeToken']['name'] = nome
        a['items'] = []; a['effects'] = []; set_token(a, tk); a['_stats'] = copy.deepcopy(STATS); kept.append(a)
doc['actors'] = gen + kept
# --- cenas v14
TPL = json.load(open(Path(__file__).resolve().parent / 'scene-v14-modelo.json', encoding='utf-8'))
def make_scene(m, i):
    sc = copy.deepcopy(TPL); size = round(m['size'])
    sc.update({'_id': nid(), 'name': m['name'], 'folder': fid['Scene'], 'sort': (i + 1) * 100000, 'navigation': False, 'width': m['w'], 'height': m['h'], 'padding': 0,
               'shiftX': round(m['ox'] % size), 'shiftY': round(m['oy'] % size), 'flags': {}, 'ownership': {'default': 0}, '_stats': copy.deepcopy(STATS)})
    sc['grid'].update({'size': size, 'alpha': 0.2}); lv = sc['levels'][0]
    lv['name'] = m['name']; lv['background']['src'] = f"{MOD}/mapas/{m['slug']}.webp"; lv['_stats'] = copy.deepcopy(STATS); return sc
maps = json.load(open('/tmp/sbh/maps_old.json', encoding='utf-8')).get(str(N), [])
scenes = []
for i, m in enumerate(maps):
    if not m.get('size'):
        s, ox, oy = (37.8, 5.0, 6.0) if (N == 7) else DEFAULT_GRID.get(N, (299.5, 75.0, 180.0)); m.update({'size': s, 'ox': ox, 'oy': oy})
    scenes.append(make_scene(m, i))
def journal(nome, slugname, i):
    return {"_id": nid(), "name": nome, "pages": [{"_id": nid(), "name": nome, "type": "image", "title": {"show": True, "level": 1}, "image": {"caption": ""}, "text": {"format": 1}, "video": {"controls": True, "volume": 0.5},
        "src": f"{MOD}/handouts/{slugname}.webp", "system": {}, "sort": 0, "ownership": {"default": -1}, "flags": {}, "_stats": copy.deepcopy(STATS)}], "folder": fid['JournalEntry'], "sort": (i + 1) * 100000,
        "ownership": {"default": 0}, "flags": {}, "_stats": copy.deepcopy(STATS)}
journals = [journal(n, s, i) for i, (n, s) in enumerate(H.get(N, []))]
doc.update({'scenes': scenes, 'journal': journals}); doc['_stats'] = copy.deepcopy(STATS)
Path(f).write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding='utf-8')
ids = []
for a in doc['actors']:
    ids.append(a['_id']); ids += [i['_id'] for i in a['items']]; ids += [e['_id'] for i in a['items'] for e in (i.get('effects') or [])]
ids += [s['_id'] for s in scenes] + [j['_id'] for j in journals] + [x['_id'] for x in folders]
print(f'{NN} {title}: atores {len(doc["actors"])} (geradas {len(gen)}, mantidas/novas {len(kept)}) | cenas {len(scenes)} | diários {len(journals)} | ids duplicados {len(ids)-len(set(ids))}')
