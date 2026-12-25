"""Limpeza final das fichas geradas (idempotente): ataques naturais sem as propriedades da Adaga, nomes de item com
hifenização ou texto truncado, itens espúrios de tesouro/habilidade. Uso: python polish_actors.py"""
import json, glob, re
from pathlib import Path
SRC = Path(__file__).resolve().parent.parent.parent / 'packs-src' / 'aventuras'
FIX = {'arma-dura': 'armadura', 'ar-madura': 'armadura', 'bastar-da': 'bastarda', 'usur-pado': 'usurpado', 'sapa-tos': 'sapatos'}
JUNK = re.compile(r'(^onde |^um se |^mais antigos|^sempre |^orgulhoso|^p \d+\)|O bardo humano|^corpo a corpo\.?$)', re.I)
def clean_name(n):
    for a, b in FIX.items(): n = re.sub(a, b, n, flags=re.I)
    n = n.strip(' .,')
    n = re.sub(r'\s+(sob|de|da|do|com|e|para|em)$', '', n)                     # fragmento solto no fim
    if n.count('(') > n.count(')'): n = n[:n.rfind('(')].strip(' .,')      # parêntese truncado
    return n[:1].upper() + n[1:] if n else n
stats = dict(naturais=0, nomes=0, removidos=0, armas=0)
for f in sorted(SRC.glob('[0-9]*-*_*.json')):
    d = json.loads(f.read_text(encoding='utf-8')); changed = False
    for a in d['actors']:
        keep = []
        for i in a['items']:
            if i['type'] in ('tesouro', 'poder') and JUNK.search(i['name']):
                stats['removidos'] += 1; changed = True; continue
            if i['type'] == 'arma':
                m = re.match(r'^(.+?)\s+[+-]\d+\s*\((\d+d\d+(?:[+-]\d+)?)(?:\s+([a-zçã]+))?', i['name'], re.I)     # "Mordida espectral +30 (4d12 trevas,"
                if m:
                    i['name'] = m.group(1).strip(); dano = next((r for r in i['system']['rolls'] if r.get('type') == 'dano'), None)
                    if dano: dano['parts'] = [[m.group(2), (m.group(3) or '').lower().replace('trevas', 'trevas') or dano['parts'][0][1], 'weapon'], ['', '', '']]
                    stats['armas'] += 1; changed = True
                else:
                    m = re.match(r'^([A-Za-zÀ-ú ]+?)\s+[+-]\d+\s*\((\d+d\d+(?:[+-]\d+)?)', i['name'])
                    if m: i['name'] = m.group(1).strip(); stats['armas'] += 1; changed = True
                if i['img'].endswith('/adaga.webp') and not i['name'].lower().startswith('adaga'):
                    s = i['system']
                    for k in s.get('propriedades', {}): s['propriedades'][k] = False
                    s['preco'] = 0; s['espacos'] = 0; i['img'] = 'icons/svg/combat.svg'; stats['naturais'] += 1; changed = True
            n2 = clean_name(i['name']) if i['type'] in ('tesouro', 'equipamento', 'consumivel', 'arma') else i['name']
            if n2 != i['name']: i['name'] = n2; stats['nomes'] += 1; changed = True
            keep.append(i)
        a['items'] = keep
    if changed: f.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding='utf-8')
print(stats)
