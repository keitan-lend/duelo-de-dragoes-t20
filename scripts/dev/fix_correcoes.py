#!/usr/bin/env python3
"""Limpa texto narrativo/ruído das fichas, separa habilidades fundidas, acerta CDs, marca mortos-vivos e
ajusta o token de criaturas Colossais. Idempotente: rode depois de reconstruir as aventuras e do fix_fichas.py.
Uso: python scripts/dev/fix_correcoes.py"""
import copy, glob, hashlib, json, re, string
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent.parent / 'packs-src' / 'aventuras'
ALPHA = string.ascii_letters + string.digits
def stable(*p):
    h = int(hashlib.sha1('|'.join(p).encode()).hexdigest(), 16)
    return ''.join(ALPHA[(h // 62 ** i) % 62] for i in range(16))
strip = lambda h: re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', h or '')).strip()

# cortes: do marcador até o fim do parágrafo (narrativa, quadro do mestre, texto de outro item)
CORTES = {('Borr', 'Dá Uma Cabeçada Nele'): r' Resposta Fria Depois.*?(?= riaturas)',
          ('Frisiano', 'Adaga Mental'): r' Resposta Fria Frisiano:[^<]*',
          ('Dragão Venerável do Gelo', 'Dissipar Magia'): r' Devotos mais Interessantes[^<]*',
          ('Sir Jann Marlinor', 'Montaria Sem Nome'): r' nesta forma, a arma não pode[^<]*',
          ('Sir Jann Marlinor (Traidor)', 'Montaria Sem Nome'): r' nesta forma, a arma não pode[^<]*'}
RUIDO = [r'Coroa de Fogo (?=pode invocar)', r'Cultistas: por que tão fanáticos\? ', r'Vista de Villent para a Garganta do Troll ',
         r'Sir Daran Jamak montado em uma serpe de fogo ']
TITULOS = ['O Rei, A Rainha e O Intruso', 'As Trevas Jazem Além da Floresta', 'Promessas Sopradas na Brisa',
           'Sombra do Deus Dragão', 'Fortaleza Sanguinária', 'Uma Chama na Escarcha', 'Víbora Enjaulada',
           'Castelo Escarlate', 'O Último Sorriso', 'Contos de Durtras', 'Bruma Ardente', 'A Casa Oculta',
           'Ninho Cálido']
# (ator, habilidade) -> [(regex do título engolido, nome do novo item)]
DIVIDIR = {
 ('Dame Lia', 'Duelo'): [(r'Nascida na Sela ', 'Nascida na Sela')],
 ('Dame Lia', 'Olhar Atordoante'): [(r'Veneno (?=Perde)', 'Veneno'), (r'Víbora (?=Lia cavalga)', 'Víbora'), (r'Voar é Viver ', 'Voar é Viver')],
 ('Sir Aegoron', 'Céu'): [(r'Proteger Sempre ', 'Proteger Sempre'), (r'Vendaval (?=Aegoron cavalga)', 'Vendaval'), (r'Voar é Viver ', 'Voar é Viver')],
 ('Borr', 'Dá Uma Cabeçada Nele'): [(r'riaturas Vaidoso ', 'Vaidoso')],
 ('Cavaleiro Iniciante', 'Corcel de Batalha'): [(r'(?:3 )?Duelo (?=\(Livre\))', 'Duelo')],
 ('Corcel de Comando', 'Evacuação de Emergência'): [(r'Piloto (?=O corcel)', 'Piloto')],
 ('Hanalendariana', 'Asas da Tempestade'): [(r'Mestra dos Enigmas ', 'Mestra dos Enigmas')],
 ('Kallyagrai do Veneno Superior', 'Fim Tóxico'): [(r'(?:Traiçoeiro|TRAIÇOEIRO) ', 'Traiçoeiro')],
 ('Uriel D’ohr Vousharr', 'Contramágica Superior'): [(r'Dracomancia ', 'Dracomancia')],
 ('Ária / Aranzirius', 'Metamorfose Dracônica'): [(r'Petreaoxina ', 'Petreaoxina')],
 ('Gatuno Mestre', 'Bomba de Fumaça'): [(r'Pancada na Cabeça ', 'Pancada na Cabeça')],
 ('Sir Daran Jamak', 'Código de Honra'): [(r'Danificar as Asas ', 'Danificar as Asas')],
 ('Golem de Kallyagrai', 'Agarrar Aprimorado'): [(r'Coração de Dragão (?=Quatro)', 'Coração de Dragão')],
 ('Golem de Bronze', 'Imunidade'): [(r'Soar os Sinos (?=\()', 'Soar os Sinos')],
 ('Teluris', 'Sopro'): [(r'Veneno (?=Peçonha)', 'Veneno')],
 ('Ullgrivizztan', 'Arco Voltaico'): [(r'Digo-te não (?=\()', 'Digo-te não')],
 ('Ullgrivizztan', 'Sopro'): [(r'Magia (?=Ullgrivizztan lança)', 'Magias')],
 ('Dragão Venerável da Ruína', 'Sopro'): [(r'Magia (?=O dragão lança)', 'Magias')],
 ('Mestre Assassino', 'Dança da Morte'): [(r'Mão na Boca ', 'Mão na Boca'), (r'Veneno (?=Peçonha)', 'Veneno')],
 ('Bando de Mestres Assassinos', 'Dança da Morte'): [(r'Mão na Boca ', 'Mão na Boca'), (r'Veneno (?=Peçonha)', 'Veneno')],
 ('Soldado Superior', 'Mestre de Manobras'): [(r'Super Soldado ', 'Super Soldado')],
 ('Colosso Supremo', 'Fumos Tóxicos'): [(r'Goblins Consertadores ', 'Goblins Consertadores')],
 ('Lyuba', 'Constrição'): [(r'Definhamento ', 'Definhamento'), (r'Desespero (?=Uma criatura)', 'Desespero'), (r'Presas (?=As presas)', 'Presas')],
}
EXEC = {'padrão': 'action', 'movimento': 'move', 'livre': 'free', 'reação': 'reaction', 'completa': 'full'}
SALVA = {'fort': 'Fortitude', 'ref': 'Reflexos', 'von': 'Vontade'}

def texto(i): return i['system']['description']['value']
def set_texto(i, v): i['system']['description']['value'] = v

def novo(base, nome, corpo, chave):
    d = copy.deepcopy(base); d['name'] = nome; d['effects'] = []; d['_id'] = stable(chave, base['_id'], nome)
    if '_key' in d: d['_key'] = d['_key'].rsplit('.', 1)[0] + '.' + d['_id']
    s = d['system']; set_texto(d, f'<p>{corpo}</p>'); s['rolls'] = []; s['source'] = ''
    ex, pm = '', 0
    m = re.match(r'\((\w+)(?:, (\d+) PM)?\)', corpo)
    if m: ex, pm = EXEC.get(m[1].lower(), ''), int(m[2] or 0)
    s['ativacao'] = {'execucao': ex, 'custo': pm, 'qtd': '', 'condicao': '', 'special': ''}
    s['resistencia'] = {'pericia': '', 'atributo': '', 'bonus': 0, 'txt': ''}
    return d

pendentes = []
for f in sorted(glob.glob(str(SRC / '[0-9]*.json'))):
    n = Path(f).name[:2]; adv = json.loads(Path(f).read_text(encoding='utf-8'))
    for a in adv['actors']:
        nome, itens = a['name'], []
        for i in a.get('items', []):
            if (nome, i['name']) == ('Cerise', 'Monstro'): continue
            if 'description' not in i['system']: itens.append(i); continue
            t = texto(i)
            if (nome, i['name']) in CORTES: t = re.sub(CORTES[nome, i['name']], '', t)
            for r in RUIDO: t = re.sub(r, '', t)
            for x in TITULOS:
                t = t.replace(' ' + x + ' riaturas', '').replace(' ' + x, '')
            t = t.replace('Recar ga', 'Recarga')
            if i['name'] in ('Ataque Furtivo',): t = t.replace(' riaturas', '')
            set_texto(i, t)
            if i['type'] == 'poder' and i['name'] == 'Recarga':
                corpo = re.sub(r'^\.\s*', '', strip(t)).strip()
                if corpo.startswith('Relâmpago e Trovão '):
                    i['name'] = 'Relâmpago e Trovão'; set_texto(i, f'<p>{corpo[19:]}</p>'); itens.append(i); continue
                ant = next((x for x in reversed(itens) if x['type'] == 'poder'), None)
                if ant:
                    add = (' ' + corpo) if corpo.startswith('•') else ''
                    if i['system']['ativacao']['execucao'] == 'move' and 'Recarga (' not in corpo: add += ' Recarga (movimento).'
                    elif not add and 'Recarga (' not in strip(texto(ant)):
                        add = ' Recarga (condição a conferir na revista).'; pendentes.append(f'{n} {nome}: recarga de "{ant["name"]}"')
                    set_texto(ant, texto(ant).replace('</p>', add + '</p>', 1) if '</p>' in texto(ant) else texto(ant) + add)
                    continue
            if (nome, i['name']) == ('Sir Jann Marlinor', 'Raio Arcano') or (nome, i['name']) == ('Sir Jann Marlinor (Traidor)', 'Raio Arcano'):
                if 'Acessório menor' in t:
                    set_texto(i, '<p>Descrição a conferir na revista.</p>'); pendentes.append(f'{n} {nome}: descrição de Raio Arcano')
            if nome == 'Horda de Kallyagrai da Eletricidade' and i['name'] == 'Agarrar Aprimorado Mordida':
                corpo = re.sub(r'^\.\s*Bando ', '', strip(t))
                i['name'] = 'Bando'; set_texto(i, f'<p>{corpo}</p>')
                itens += [i, novo(i, 'Agarrar Aprimorado', 'Mordida.', n + nome)]; continue
            pecas = [i]
            for rx, titulo in DIVIDIR.get((nome, i['name']), []):
                ult = pecas[-1]; partes = re.split(rx, texto(ult), maxsplit=1)
                if len(partes) == 2:
                    set_texto(ult, partes[0].rstrip() + '</p>')
                    pecas.append(novo(i, titulo, partes[1].replace('</p>', '').strip(), n + nome))
            if (nome, i['name']) == ('Sir Aegoron', 'Céu'):
                i['name'] = 'O Céu é Tudo Aquilo Acima do Chão'
                set_texto(i, texto(i).replace('É TUDO AQUILO ACIMA DO CHÃO ', ''))
            if (nome, i['name']) == ('Golem de Bronze', 'Imunidade'):
                i['name'] = 'Imunidade a Magia'; set_texto(i, texto(i).replace('<p>A MAGIA ', '<p>'))
            if nome == 'Ullgrivizztan' and len(pecas) > 1:
                for p in pecas: set_texto(p, re.sub(r'(falhar, a ação|criatura adjacente) [24] ', r'\1 ', texto(p)))
            itens += pecas
        a['items'] = itens
        if a['type'] != 'npc': continue
        s = a['system']
        if 'morto-vivo' in s['detalhes'].get('raca', '').lower(): s['detalhes']['tipo'] = 'mor'
        if s['tracos']['tamanho'] == 'col':
            a['prototypeToken']['width'] = a['prototypeToken']['height'] = 6
        # CD de magias: a ficha usa attributes.cd
        tudo = ' '.join([strip(s['detalhes'].get('biography', {}).get('value'))] +
                        [('Magias ' if i['name'].startswith('Magia') else '') + strip(i['system'].get('description', {}).get('value')) for i in itens if i['type'] == 'poder'])
        m = re.search(r'(?:conjurador[a]?\b|[Cc]omo uma? (?:bard|clérig|arcan|druid|mag|feiticeir|brux)|[Mm]agias como)[^.•]{0,90}?\(CD (\d+)', tudo)
        if any(i['type'] == 'magia' for i in itens):
            if m: s['attributes']['cd'] = int(m[1])
            elif s['attributes']['cd'] == 20: pendentes.append(f'{n} {nome}: CD das magias (ficha em 20)')
        cd = s['attributes']['cd']
        for i in itens:
            if i['type'] != 'poder': continue
            t = strip(texto(i))
            if i['name'] == 'Magias': continue
            m = re.search(r'\b(Fort|Ref|Von)[a-zçã]* CD (\d+)', t) or re.search(r'teste de (Fort|Ref|Von)[a-zçã]* \(CD (\d+)', t)
            if not m: continue
            r = i['system'].setdefault('resistencia', {'pericia': '', 'atributo': '', 'bonus': 0, 'txt': ''})
            r['bonus'] = int(m[2]) - cd
            if not r.get('txt'): r['txt'] = SALVA[m[1].lower()]
    Path(f).write_text(json.dumps(adv, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('\n'.join(sorted(set(pendentes))) or 'sem pendências')
