#!/usr/bin/env python3
"""Corrige as fichas de Stridnix (14/16), Sckhar (16/20), Benthos (18), Zadbblein (19), Beluhga (20, três versões) e
Edauros (20) lendo o bloco direto do PDF (pdftotext), e troca as magias genéricas (Dardo Gélido, Talho Invisível de Edauros,
Crânio Voador de Vladislav, Transformação em Dragão) por itens `magia` completos.
Uso: python scripts/dev/fix_fichas.py <pasta com os PDFs das revistas> [--dry-run]
Requer: poppler (pdftotext). Idempotente: pode rodar de novo depois de reconstruir as aventuras."""
import argparse, copy, hashlib, json, re, string, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SRC = ROOT / 'packs-src' / 'aventuras'
ap = argparse.ArgumentParser(); ap.add_argument('pdfs'); ap.add_argument('--dry-run', action='store_true')
args = ap.parse_args()

alpha = string.ascii_letters + string.digits
def stable(*parts):
    h = int(hashlib.sha1('|'.join(map(str, parts)).encode()).hexdigest(), 16)
    return ''.join(alpha[(h // 62 ** i) % 62] for i in range(16))

# ---------------------------------------------------------------- PDFs
def pdf_text(n):
    for p in Path(args.pdfs).rglob('*.pdf'):
        m = re.findall(r'(\d+)', p.stem)
        if m and int(m[-1]) == n and 'grid' not in p.name.lower():
            return subprocess.check_output(['pdftotext', str(p), '-']).decode('utf-8').replace('\f', '\n')
    sys.exit(f'PDF da revista {n} não encontrado em {args.pdfs}')
TXT = {}
def txt(n):
    if n not in TXT: TXT[n] = pdf_text(n)
    return TXT[n]

NOISE = re.compile(r'^(\d{1,3}|•|Duelo de Dragões|Coroa de Fogo|Das nuvens para o mar|Contos de Durtras|As Trevas Jazem Além da Floresta|\f)$')
def block_lines(n, start, end):
    t = txt(n); a = re.search(start, t, re.M); assert a, ('início', n, start)
    b = re.search(end, t[a.end():], re.M); assert b, ('fim', n, end)
    out = []
    for l in t[a.start():a.end() + b.start()].replace('\f', '\n').split('\n'):
        l = l.strip()
        if not l or NOISE.match(l): continue
        out.append(l)
    return out

# ---------------------------------------------------------------- parser do bloco
FIELD = re.compile(r'^(ND \S+|Iniciativa |Defesa \d|Pontos de Vida |Deslocamento |Pontos de Mana |Corpo a Corpo |For -?\d+, Des -?\d+, Con|Perícias |Equipamento |Tesouro |Magias? (?:Como|O dragão))')
HEAD = re.compile(r'^(Monstro|Humanoide|Espírito|Animal|Morto-vivo|Construto) \(([^)]*)\) (Minúsculo|Pequen[oa]|Médi[oa]|Grande|Enorme|Colossal)')
EXEC = {'padrão': 'action', 'completa': 'full', 'movimento': 'move', 'livre': 'free', 'reação': 'reaction', 'sustentada': 'action'}
def clean(t):
    t = re.sub(r'\s+', ' ', t).strip()
    t = re.sub(r'(?<=[.!)])\s+e$', '', t)
    return t

def parse(lines, abil, spells, solid=()):
    names = sorted(abil + spells, key=len, reverse=True)
    anchor = re.compile(r'^(?:• )?(' + '|'.join(re.escape(x) for x in names) + r')(?= \(| [A-ZÀ-Ú]|$)')
    d = {'abil': [], 'spell': [], 'f': {}}
    cur = None; kind = None; i = 0
    for l in lines:
        if HEAD.match(l) and 'head' not in d:
            d['head'] = HEAD.match(l).groups(); cur = None; continue
        in_solid = kind == 'i' and d['abil'] and d['abil'][-1][0] in solid and cur is d['abil'][-1][1]
        mf = FIELD.match(l) and not anchor.match(l) and not (in_solid and not l.startswith('For '))
        if mf:
            key = FIELD.match(l).group(1).strip()
            key = 'ND' if key.startswith('ND') else ('Magias' if key.startswith('Magia') else key)
            cur = [l]; d['f'][key] = cur; kind = 'f'; continue
        ma = anchor.match(l)
        if ma:
            nm = ma.group(1); cur = [l[ma.end():].strip()]
            (d['spell'] if nm in spells else d['abil']).append((nm, cur)); kind = 'i'; continue
        if cur is not None: cur.append(l)
    return d

def join(lst):
    out = ''
    for l in lst:
        if out.endswith('-') and l[:1].islower() and out[-2:-1].isalpha(): out = out[:-1] + l
        else: out += (' ' if out else '') + l
    return clean(out)

def item_meta(text):
    """'(Padrão, 15 PM, sustentada) Descrição' -> exec, custo, sust, descrição"""
    m = re.match(r'^\(([^)]*)\)\s*(.*)$', text)
    ex, custo, sust, desc = '', 0, False, text
    if m:
        par, desc = m.group(1), m.group(2)
        for w in par.lower().split(','):
            w = w.strip()
            if w in EXEC: ex = EXEC[w]; sust = sust or w == 'sustentada'
            elif w == 'sustentada': sust = True
        mc = re.search(r'(\d+) PM', par)
        if mc: custo = int(mc.group(1))
    return ex, custo, sust, desc

# ---------------------------------------------------------------- tabelas
SK = dict(Acrobacia='acro', Adestramento='ades', Atletismo='atle', Atuação='atua', Cavalgar='cava', Conhecimento='conh', Cura='cura',
          Diplomacia='dipl', Enganação='enga', Fortitude='fort', Furtividade='furt', Guerra='guer', Iniciativa='inic', Intimidação='inti',
          Intuição='intu', Investigação='inve', Jogatina='joga', Ladinagem='ladi', Luta='luta', Misticismo='mist', Nobreza='nobr',
          Percepção='perc', Pilotagem='pilo', Pontaria='pont', Reflexos='refl', Religião='reli', Sobrevivência='sobr', Vontade='vont')
DMG = {'ácido': 'acido', 'acido': 'acido', 'corte': 'corte', 'eletricidade': 'eletricidade', 'essência': 'essencia', 'fogo': 'fogo', 'frio': 'frio',
       'impacto': 'impacto', 'luz': 'luz', 'psíquico': 'psiquico', 'perfuração': 'perfuracao', 'trevas': 'trevas'}
SIZE = {'minúsculo': 'min', 'pequeno': 'peq', 'pequena': 'peq', 'médio': 'med', 'média': 'med', 'grande': 'gra', 'enorme': 'eno', 'colossal': 'col'}
TIPO = {'Monstro': 'mon', 'Humanoide': 'hum', 'Espírito': 'esp', 'Animal': 'ani', 'Morto-vivo': 'mor', 'Construto': 'con'}
ND_RE = re.compile(r'(\d+d\d+(?:\s*\+\s*\d+)?) pontos de dano de ([a-zçãéíú]+)')

# ---------------------------------------------------------------- blocos (revista, aventuras onde a ficha aparece, nome do ator)
SOPROS = {}
COMUNS = ['Aura Aterradora', 'Fluxo de Mana', 'Magia Acelerada', 'Varrer', 'Sopro']
BLOCOS = [
  dict(n=14, advs=[14, 16], ator='Stridnix', ini=r'^stridnix\n\nND 7', fim=r'^teluris, a escultora', abil=['Forma Dracônica'], spells=[], solid=['Forma Dracônica']),
  dict(n=16, advs=[16], ator='Sckhar', ini=r'^Sckhar,\nDragão-Rei do Fogo', fim=r'^A fortuna e os recursos',
       abil=['Aqui Está, Aqui Pertence', 'Aura Aterradora', 'Deus das Chamas', 'Ego', 'Escamas Supremas', 'Fluxo de Mana', 'Imposição Real',
             'Magia Acelerada', 'Poder Incontestável', 'Sopro', 'Varrer'],
       spells=['Aprisionamento', 'Bola de Fogo', 'Campo de Força', 'Chuva de Meteoros', 'Coluna de Chamas', 'Controlar Fogo', 'Dissipar Magia',
               'Globo de Invulnerabilidade', 'Imobilizar', 'Muralha Elemental', 'Segunda Chance', 'Velocidade']),
  dict(n=20, advs=[20], ator='Sckhar', ini=r'^Sckhar,\no Dragão-Rei do Fogo', fim=r'^A fortuna e os recursos',
       abil=['Aqui Está, Aqui Pertence', 'Aura Aterradora', 'Deus das Chamas', 'Ego', 'Escamas Supremas', 'Fluxo de Mana', 'Imposição Real',
             'Magia Acelerada', 'Poder Incontestável', 'Sopro', 'Varrer'],
       spells=['Aprisionamento', 'Bola de Fogo', 'Campo de Força', 'Chuva de Meteoros', 'Coluna de Chamas', 'Controlar Fogo', 'Dissipar Magia',
               'Globo de Invulnerabilidade', 'Imobilizar', 'Muralha Elemental', 'Segunda Chance', 'Velocidade']),
  dict(n=18, advs=[18], ator='Benthos', ini=r'^Benthos,\nDragão-Rei dos Mares', fim=r'^Condições de Itens',
       abil=['Agarrar Aprimorado', 'Aura Aterradora', 'Coração da Tempestade', 'Dilacerar', 'Golpe Avassalador', 'Investida Relampejante',
             'Maremoto Vivo', 'Sopro', 'Varrer'], spells=[]),
  dict(n=19, advs=[19], ator='Zadbblein', ini=r'^Zadbblein, DragoaRainha das Florestas', fim=r'^conselheiros',
       abil=['Aura Aterradora', 'Espírito dos Equinócios', 'Fluxo de Mana', 'Magia Acelerada', 'Sopro'],
       spells=['Campo de Força', 'Controlar Plantas', 'Dissipar Magia', 'Fúria do Panteão', 'Segunda Chance', 'Tempestade Divina', 'Terremoto', 'Velocidade']),
  dict(n=20, advs=[20], ator='Beluhga, a Dragoa-Rainha do Gelo', exato=True, nova='Beluhga, a Dragoa-Rainha do Gelo', modelo='Beluhga, Dragoa-Rainha do Gelo e da Luz',
       ini=r'^Beluhga,\na Dragoa-Rainha do Gelo ND S', fim=r'^24\n\nBeluhga, a Voz',
       abil=['Aura Aterradora', 'Escamas Refletoras', 'Fluxo de Mana', 'Magia Acelerada', 'Senhora do Frio', 'Sopro', 'Varrer'],
       spells=['Campo de Força', 'Dardo Gélido', 'Dissipar Magia', 'Globo de Invulnerabilidade', 'Imobilizar', 'Muralha Elemental', 'Sopro da Salvação', 'Velocidade']),
  dict(n=20, advs=[20], ator='Beluhga, a Voz', ini=r'^Beluhga, a Voz\nde Kallyadranoch\nEspírito', fim=r'^Beluhga, a Dragoa-Rainha\ndo Gelo e da Luz', copia_magias='Beluhga, a Dragoa-Rainha do Gelo',
       abil=['Alcance Divino', 'Aura Aterradora', 'Escamas Refletoras', 'Fluxo de Mana', 'Magia Acelerada', 'Proteção Divina', 'Senhora do Frio',
             'Servos de Kallyadranoch', 'Sopro Supremo', 'Varrer'], spells=[]),
  dict(n=20, advs=[20], ator='Beluhga, Dragoa-Rainha do Gelo e da Luz', ini=r'^Beluhga, a Dragoa-Rainha\ndo Gelo e da Luz', fim=r'^Edauros\nEdauros nasceu',
       abil=['Aura Aterradora', 'Escamas Refletoras', 'Fluxo de Mana', 'Luz da Aurora', 'Magia Acelerada', 'Senhora do Frio', 'Sopro de Gelo', 'Sopro de Luz', 'Varrer'],
       spells=['Campo de Força', 'Curar Ferimentos', 'Dardo Gélido', 'Dissipar Magia', 'Globo de Invulnerabilidade', 'Imobilizar', 'Muralha Elemental', 'Sopro da Salvação', 'Velocidade']),
  dict(n=20, advs=[20], ator='Edauros, ', ini=r'^Edauros, Sumo-Sacerdote\nde Kallyadranoch', fim=r'^entremeadas',
       abil=['Aparar Magia', 'Arcano de Batalha', 'Aura de Medo', 'Autoridade Divina', 'Contramágica Dracônica', 'Preparação Veloz', 'Proteção Divina', 'Golpes Arcanos'],
       spells=['Amedrontar', 'Arma Espiritual', 'Bola de Fogo', 'Campo de Força', 'Concentração de Combate', 'Dissipar Magia', 'Flecha Ácida', 'Muralha Elemental',
               'Relâmpago', 'Sopro das Uivantes', 'Talho Invisível de Edauros', 'Toque da Morte']),
]

# magias customizadas (circulo/escola/alcance estimados; ver docs/REVISAR.md)
CUSTOM = {
  'Dardo Gélido':               dict(circulo=2, escola='evo', alcance='short',  area='', alvo='1 criatura (até 5 com aprimoramento)', res='Reflexos reduz à metade', img='icons/svg/ice-aura.svg'),
  'Talho Invisível de Edauros': dict(circulo=3, escola='evo', alcance='self',   area='cone de 9m', alvo='', res='Fortitude reduz à metade', img='icons/svg/blood.svg'),
  'Crânio Voador de Vladislav': dict(circulo=2, escola='nec', alcance='medium', area='', alvo='1 criatura', res='Fortitude reduz à metade', img='icons/svg/skull.svg'),
  'Transformação em Dragão':    dict(circulo=5, escola='tra', alcance='self',   area='', alvo='você', res='', img='icons/svg/wing.svg'),
}

def html(t): return '<p>' + t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;') + '</p>'

def set_rolls(it, desc):
    ms = ND_RE.findall(desc)
    parts = []
    for dice, tp in ms:
        k = DMG.get(tp)
        if k: parts.append([dice.replace(' ', ''), k, ''])
    if not parts: return
    s = it['system']; rolls = s.setdefault('rolls', [])
    r = next((x for x in rolls if x.get('type') == 'dano'), None)
    if r is None:
        rolls.append({'name': 'Dano', 'key': 'dano0', 'type': 'dano', 'parts': parts, 'versatil': '', 'adaptavel': ''})
    else: r['parts'] = parts

def blank_item(model, kind, name, actor_id):
    it = copy.deepcopy(model); it['name'] = name; it['type'] = kind; it['_id'] = stable(actor_id, kind, name)
    it['effects'] = []; return it

def fix_item(a, kind, name, text, template):
    ex, custo, sust, desc = item_meta(text)
    its = [i for i in a['items'] if i['type'] == kind and i['name'] == name]
    if its: it = its[0]
    else:
        it = blank_item(template[kind], kind, name, a['_id'])
        if kind == 'magia' and name in CUSTOM: pass
    s = it['system']
    if kind == 'magia' and name in CUSTOM:
        c = CUSTOM[name]; it['img'] = c['img']
        s.update(tipo='arc', circulo=c['circulo'], escola=c['escola'], alcance=c['alcance'], area=c['area'], alvo=c['alvo'], preparada=False)
        s['resistencia'] = {'pericia': '', 'atributo': '', 'bonus': 0, 'txt': c['res']}; s['source'] = ''
        s['rolls'] = []
    s['description'] = {'value': html(desc), 'unidentified': ''}
    at = s.setdefault('ativacao', {}); at.update(custo=custo, execucao=ex or at.get('execucao', ''), qtd='', condicao='', special='')
    if sust: s.setdefault('duracao', {})['special'] = 'Sustentada'
    set_rolls(it, desc)
    return it

def pericia_total(p): return (p.get('value') or 0) + (p.get('outros') or 0)

def patch_actor(a, d, B, spell_text_override=None):
    s = a['system']; f = d['f']; A = s['atributos']
    if 'head' in d:
        tipo, par, tam = d['head']
        s['tracos']['tamanho'] = SIZE[tam.lower()]
        s['detalhes']['tipo'] = TIPO.get(tipo, 'mon'); s['detalhes']['raca'] = par.split(',')[0].strip().capitalize()
    # atributos
    at = f.get('For -?\\d+, Des') or [x for k, x in f.items() if k.startswith('For ')][0]
    for k, v in re.findall(r'(For|Des|Con|Int|Sab|Car) (-?\d+)', join(at)):
        A[k.lower()]['base'] = int(v)
    # defesa / resistências
    dl = join(next(x for k, x in f.items() if k.startswith('Defesa')))
    m = re.match(r'Defesa (\d+), Fort \+(\d+), Ref \+(\d+), Von \+(\d+)(?:, (.*))?', dl)
    defesa, fort, ref, von, res = int(m[1]), int(m[2]), int(m[3]), int(m[4]), (m[5] or '')
    s['attributes']['defesa']['base'] = defesa - A['des']['base']
    il = join(f['Iniciativa'])
    mi = re.match(r'Iniciativa \+(\d+), Percepção \+(\d+)(?:, (.*))?', il)
    ini, perc, sen = int(mi[1]), int(mi[2]), (mi[3] or '').lower()
    sentidos = [x for x, w in (('cegas', 'percepção às cegas'), ('escuro', 'visão no escuro'), ('faro', 'faro')) if w in sen]
    s['attributes']['sentidos'] = {'value': sentidos, 'custom': s['attributes']['sentidos'].get('custom', '')}
    pv = int(re.search(r'([\d.]+)', join(f['Pontos de Vida']).split('Vida')[1])[1].replace('.', ''))
    s['attributes']['pv'].update(value=pv, max=pv)
    if 'Pontos de Mana' in f:
        pm = int(re.search(r'(\d+)', join(f['Pontos de Mana']).split('Mana')[1])[1]); s['attributes']['pm'].update(value=pm, max=pm)
    mv = join(f['Deslocamento']); mvs = s['attributes']['movement']
    for k in ('walk', 'fly', 'swim', 'burrow', 'climb'): mvs[k]['base'] = 0
    mvs['walk']['base'] = int(re.search(r'Deslocamento (\d+)m', mv)[1])
    for w, k in (('voo', 'fly'), ('natação', 'swim'), ('escavação', 'burrow'), ('escalada', 'climb')):
        mm = re.search(w + r'(?: \([^)]*\))? (\d+)m', mv)
        if mm: mvs[k]['base'] = int(mm[1])
    # imunidades, vulnerabilidades e RD (campo de texto + flags)
    rs = s['tracos']['resistencias']
    for k, v in rs.items(): v.update(imunidade=False, vulnerabilidade=False)
    for v in rs.values(): v['base'] = 0
    plain = re.sub(r'\([^)]*\)', '', res)
    mim = re.search(r'imunidade a (.*?)(?:, (?:redução|resistência|vulnerabilidade|cura)|$)', plain)
    if mim:
        for w in re.split(r',\s*| e ', mim[1]):
            w = re.sub(r'^dano (?:de )?', '', w.strip())
            if w in DMG: rs[DMG[w]]['imunidade'] = True
    mvu = re.search(r'vulnerabilidade a (.*?)(?:,|$)', plain)
    if mvu:
        for w in re.split(r' e ', mvu[1]):
            w = re.sub(r'^dano (?:de )?', '', w.strip())
            if w in DMG: rs[DMG[w]]['vulnerabilidade'] = True
    for tp, n in re.findall(r'redução de (\w+) (\d+)', plain):
        if tp == 'dano': rs['dano']['base'] = int(n)
        elif tp in DMG: rs[DMG[tp]]['base'] = int(n)
    det = s['detalhes']; det['resistencias'] = res
    eq = re.sub(r'^Equipamento\s*', '', join(f['Equipamento'])) if 'Equipamento' in f else ''
    tl = join(f['Tesouro']) if 'Tesouro' in f else ('Tesouro ' + eq.split(' Tesouro ', 1)[1] if ' Tesouro ' in eq else '')
    tl = re.sub(r'^Tesouro\s*', '', tl)
    cut = re.match(r'^(.*?para extrair\)\.?)', tl) or re.match(r'^(.*?\.)(?:\s|$)', tl)
    det['tesouro'] = (cut[1] if cut else tl).strip()
    if eq: det['equipamento'] = eq.split(' Tesouro')[0]
    det['ataquescac'] = re.sub(r'^Corpo a Corpo\s*', '', join(f['Corpo a Corpo'])) if 'Corpo a Corpo' in f else ''
    det['ataquesad'] = ''
    mag = f.get('Magias')
    det['biography'] = {'value': ('<p><strong>Magias.</strong> ' + re.sub(r'^Magias? ', '', join(mag)).replace('&', '&amp;') + '</p>') if mag else '', 'public': ''}
    if mag:
        mcd = re.search(r'CD (\d+)', join(mag))
        if mcd: s['attributes']['cd'] = int(mcd[1])
    if not mag or not re.search(r'CD (\d+)', join(mag)):
        mcd = re.search(r'Vontade CD (\d+)', ' '.join(' '.join(x) for _, x in d['abil']))
        if mcd: s['attributes']['cd'] = int(mcd[1])
    # perícias: confere o total do PDF com value+outros
    tot = {'inic': ini, 'perc': perc, 'fort': fort, 'refl': ref, 'vont': von}
    if 'Perícias' in f:
        for nm, v in re.findall(r'([A-Za-zÀ-ú]+) \+(\d+)', join(f['Perícias'])):
            if nm in SK: tot[SK[nm]] = int(v)
    rep = []
    P = s['pericias']
    for k, v in tot.items():
        p = P.get(k)
        if p is None: rep.append((k, 'sem entrada')); continue
        p['treinado'] = True
        if pericia_total(p) != v:
            rep.append((k, pericia_total(p), v)); p['outros'] = (p.get('outros') or 0) + v - pericia_total(p)
    return rep

def main():
    advs = {}
    def adv(n):
        if n not in advs:
            f = next(SRC.glob(f'{n:02d}-*.json')); advs[n] = (f, json.loads(f.read_text(encoding='utf-8')))
        return advs[n][1]
    # modelos de item
    template = {}
    for n in range(1, 21):
        for a in adv(n)['actors']:
            for i in a['items']:
                if i['type'] == 'magia' and i['name'] == 'Bola de Fogo' and 'magia' not in template: template['magia'] = copy.deepcopy(i)
                if i['type'] == 'poder' and i['name'] == 'Sopro' and 'poder' not in template: template['poder'] = copy.deepcopy(i)
    for k in ('magia', 'poder'):
        t = template[k]; t['system']['rolls'] = []; t['system']['description'] = {'value': '', 'unidentified': ''}
    copiadas = {}
    for B in BLOCOS:
        d = parse(block_lines(B['n'], B['ini'], B['fim']), B['abil'], B['spells'], B.get('solid', ()))
        found = [n for n, _ in d['abil'] + d['spell']]
        falt = [n for n in B['abil'] + B['spells'] if n not in found]
        print(f"\n== rev {B['n']} {B['ator']}: {len(d['abil'])} habilidades, {len(d['spell'])} magias" + (f"  (não achei: {falt})" if falt else ''))
        for N in B['advs']:
            data = adv(N)
            alvo = [a for a in data['actors'] if (a['name'] == B['ator'] if B.get('exato') else a['name'].startswith(B['ator']))]
            if not alvo and B.get('nova'):
                m = next(a for a in data['actors'] if a['name'] == B['modelo'])
                a = copy.deepcopy(m); a['name'] = B['nova']; a['_id'] = stable('ator', N, B['nova'])
                a['prototypeToken']['name'] = B['nova']; a['sort'] = max(x['sort'] for x in data['actors']) + 100000
                for i in a['items']: i['_id'] = stable(a['_id'], i['type'], i['name'])
                a['system']['attributes']['nd'] = 'S'
                data['actors'].append(a); alvo = [a]; print('   + ator novo:', B['nova'])
            for a in alvo:
                rep = patch_actor(a, d, B)
                if rep: print('   perícias ajustadas', a['name'], rep)
                mantidos = [i for i in a['items'] if i['type'] not in ('poder', 'magia')]
                for i in mantidos:
                    dv = i['system'].get('description', {}).get('value', '')
                    if i['type'] == 'equipamento' and dv and not dv.startswith('<') and '<br>' in dv:
                        i['system']['description']['value'] = dv.split('<br>', 1)[1]
                novos = []
                for nm, lst in d['abil']: novos.append(fix_item(a, 'poder', nm, join(lst), template))
                sp = d['spell']
                if B.get('copia_magias'): sp = copiadas[B['copia_magias']]
                for nm, lst in sp: novos.append(fix_item(a, 'magia', nm, join(lst), template))
                if B['ator'] == 'Beluhga, a Dragoa-Rainha do Gelo': copiadas[B['ator']] = d['spell']
                # reaproveita sort e remove lixo (poderes de classe, "Recarga", "Aterradora de" ...)
                a['items'] = mantidos + novos
                for k, it in enumerate(a['items']): it['sort'] = (k + 1) * 100000
                print('   ', a['name'], '->', len(novos), 'itens (poder/magia)')
    # magias customizadas (itens genéricos sem dados do sistema): custo, execução e texto vêm da própria revista
    for n in range(1, 21):
        for a in adv(n)['actors']:
            for idx, i in enumerate(a['items']):
                if i['type'] == 'magia' and i['name'] in CUSTOM and 'circulo' not in i['system']:
                    atual = re.sub(r'<[^>]+>', '', i['system']['description']['value'])
                    dado = (re.search(r'\d+d\d+(?:\+\d+)?', atual) or [''])[0]
                    cands = []
                    for m in re.finditer(r'^• ' + re.escape(i['name']) + r' \(([^)]*)\)\s*(.*?)(?=\n• |\nFor \d|\nPerícias|\nEquipamento|\nTesouro)', txt(n), re.M | re.S):
                        cands.append('(' + m[1] + ') ' + join([x.strip() for x in m[2].split('\n') if x.strip() and not NOISE.match(x.strip())]))
                    pick = next((c for c in cands if dado and dado in c), cands[0] if cands else '(Padrão, 0 PM) ' + atual)
                    new = fix_item({'items': [], '_id': a['_id']}, 'magia', i['name'], pick, template)
                    new['_id'] = i['_id']; new['sort'] = i['sort']; a['items'][idx] = new
                    print('   magia', n, a['name'][:28], '|', i['name'], '|', pick[:70])
    if args.dry_run: print('\n(dry-run: nada gravado)'); return
    for n, (f, data) in advs.items():
        f.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    print('\ngravado.')
main()
