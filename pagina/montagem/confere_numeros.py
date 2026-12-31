#!/usr/bin/env python3
"""Confere cada número do texto da página pronta contra os dados. Não usa montar.py, secoes.py nem dados/numeros.json: refaz as contas na base (só leitura), nas tabelas CSV e em site-dados/.
Cada conta diz a frase que a página tem de trazer; o que ela cobre é riscado do texto. No fim, qualquer algarismo que sobre é uma falta. Uso: python3 confere_numeros.py"""
from base import *; import csv, glob, unicodedata
MES = 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split(); SEM = 'segunda-feira terça-feira quarta-feira quinta-feira sexta-feira sábado domingo'.split()
EXT = 'zero uma duas três quatro cinco seis sete oito nove dez onze doze treze'.split()
tab = lambda n: list(csv.DictReader(open(f'{R}/dados/tabelas/{n}.csv', encoding='utf8'))); mil = lambda n: f'{n:,}'.replace(',', '.'); q1 = lambda s, *a: DV.execute(s, a).fetchone(); pct = lambda a, b: f'{int(100 * a / b + .5)}%'
dx = lambda s, ano=True: (lambda x: f'{x.day} de {MES[x.month-1]}' + (f' de {x.year}' if ano else ''))(data(s)); dc = lambda s: (lambda x: f'{x.day} {MES[x.month-1][:3]} {x.year}')(data(s))
VI = {x['casa']: x for x in tab('viradas')}; VE = {x['id']: x for x in ler('veiculos.json')}; MT = ler('metodo.json'); AN = ler('anuncios.json'); RS = {}; F = []; feitas = 0
def texto_de(h):
    h = re.sub(r'<script.*?</script>|<style.*?</style>', '', h, flags=re.S); h = re.sub(r'<blockquote.*?</blockquote>', '|', h, flags=re.S); h = re.sub(r'<p class="chave">.*?</p>', '|', h, flags=re.S); h = re.sub(r'<span class="so"> \(abre em janela nova\)</span>', '', h)
    h = re.sub(r'<svg.*?</svg>|<div class="(?:meses|anos|regua)".*?</div>|<tr class="eixo">.*?</tr>', '|', h, flags=re.S); alt = [html.unescape(x) for x in re.findall(r'(?:aria-label|alt)="([^"]*)"', h)]
    h = re.sub(r'</?(?:i|b|a|em|small|sup|u|mark|time)\b[^>]*>', '', h); return re.sub(r'[ \xa0]+', ' ', html.unescape(re.sub(r'(?:\s*<[^>]+>\s*)+', '|', h))).replace('\n', ' ') + ' ALT ' + '|'.join(alt)
class Texto:
    def __init__(s, nome, t): s.nome, s.t = nome, t
    def tem(s, frase, vezes=None):
        """A frase tem de estar na página (tantas vezes, se dito); risca-a."""
        global feitas; feitas += 1; rx = r'(?<![\d.,])' + re.escape(frase) + r'(?![\d]|[.,]\d)'; n = len(re.findall(rx, s.t))
        if not n or (vezes and n != vezes): F.append(f'{s.nome}: devia trazer «{frase}»' + (f' {vezes}×, traz {n}×' if n else ''))
        s.t = re.sub(rx, '¶', s.t)
    def sobra(s): t = re.sub(r'TVI24|P3', '', s.t); return [t[max(0, m.start() - 60):m.end() + 40] for m in re.finditer(r'\d[\d.,]*', t)]      # nomes de casa com algarismo
IX = open(f'{P}/index.html', encoding='utf8').read(); sec = dict((m[1], x) for x in re.split(r'(?=<section)', IX) if (m := re.search(r'<section[^>]*?id="([\w-]+)"', x))); T = {k: Texto(k, texto_de(v)) for k, v in sec.items()}
LISTA = re.findall(r'<li><a href="#(\w+)"', sec['abertura']); IMP = {'jornal', 'suplemento', 'desporto', 'economia', 'rádio e TV', 'revista', 'portal', 'agência', 'África'}
a_, n_ = (q1("SELECT count(*) FROM oc WHERE classe='consoante' AND fixo=0 AND est=?", e)[0] for e in 'an'); pg, casas, t0, t1 = q1('SELECT count(*),count(DISTINCT casa),min(ts),max(ts) FROM pg')
mostra = {c: v.get('data_para_mostrar') for c, v in VE.items()}; est = {c: 'melhor' in (v.get('origem_da_data') or '') for c, v in VE.items()}

# ---- abertura: o ano de cada jornal
x = T['abertura']; anos = sorted(mostra[c][:4] for c in LISTA if mostra[c]); x.tem('Em 2008'); x.tem(f'Entre {anos[0]} e {anos[-1]}'); x.t = x.t.replace('|2008|', '|')
for c in LISTA:
    if mostra[c]: x.tem(f"{VE[c]['nome']} {mostra[c][:4]}")
OJ = [ts for ts, in DV.execute("SELECT ts FROM pg WHERE casa='ojogo' ORDER BY ts")]; oq, oj = max(zip(OJ, OJ[1:]), key=lambda p: data(p[1]) - data(p[0]));      # o vazio do O Jogo: a última página de antes e a primeira de depois
x.tem(f'O Jogo|antes de {MES[int(oj[4:6]) - 1].capitalize()} de {oj[:4]}')

# ---- as fichas dos 21 jornais (a primeira está na página, as outras em dados/casas)
def soma90(c, de, ate):
    r = [0, 0]
    for t, e, tp, dt in DV.execute("SELECT substr(ts1,1,8),est,tipo,data FROM oc WHERE casa=? AND classe='consoante' AND fixo=0 AND substr(ts1,1,8) BETWEEN ? AND ?", (c, de, ate)):
        if tp != 'artigo' or (dt and (data(t) - data(dt)).days <= 30): r[e == 'n'] += 1
    return r
entre = lambda a, b, ano=True: f'entre {int(a[6:])} e {dx(b)}' if a[:6] == b[:6] else f'entre {dx(a, a[:4] != b[:4])} e {dx(b)}'
def ficha(c, h):
    x = Texto(c, texto_de(h)); x.t = re.sub(rf"(?<=\bde )({'|'.join(m.capitalize() for m in MES)})\b", lambda m: m[1].lower(), x.t); v = VI[c]; ves, dia, i0, i1 = v['ultima_captura_anterior'], v['primeira_captura_nova'], v['intervalo_de'], v['intervalo_ate']; x.t = x.t.replace('na grafia de 2008', '|')
    x.tem(f'{int(pg / 1000 + .5)} mil páginas'); x.tem(f'{int((a_ + n_) / 1000 + .5)} mil trechos')
    def soltas():
        for url in re.findall(r'class="ver" href="https://arquivo.pt/wayback/(\d{12})', h):      # o dia e a hora de cada página mostrada saem do endereço dela
            d = url[:8]; f = f'{SEM[data(d).weekday()]}, {dx(d)}, {int(url[8:10])}h{url[10:]}'; f in x.t and x.tem(f); f'|{dx(d)}|' in x.t and x.tem(dx(d))
        for m in re.finditer(r'publicado em (\d+) de (\w+)', x.t): assert any(dt and dx(dt, False) == f'{m[1]} de {m[2]}' for dt, in DV.execute('SELECT data FROM pg WHERE casa=? AND data IS NOT NULL', (c,))), (c, m[0])
        x.t = re.sub(r'publicado em \d+ de \w+', '¶', x.t)
        for y in AN:
            if y['id'] == c:
                for d in (y['data'], y.get('prometida') or ''):
                    p = d.split('-'); f = dx(''.join(p)) if len(p) == 3 else f'{MES[int(p[1]) - 1]} de {p[0]}' if len(p) == 2 else p[0]; f and f'|{f}|' in x.t and x.tem(f'|{f}|'[1:-1]); f and f'para {f}' in x.t and x.tem(f'para {f}'); f and f'dia {f}' in x.t and x.tem(f'dia {f}')
    if dia and mostra[c]:
        P_ = entre(ves, dia); I = entre(i0, i1); m = mostra[c]
        if est[c]: x.tem(f'a passagem de {int(ves[6:])} para {dx(dia)}' if ves[4:6] == dia[4:6] else f'a passagem de {dx(ves, False)} para {dx(dia)}'); fu = VE[c].get('anunciada') if VE[c].get('anunciada_compativel') is False else ''; fu and x.tem(f'mudança para {dx(fu)}')
        else: x.t = x.t.replace(f'|{dx(m)}|{dx(m, False)}|de {m[:4]}|', '|¶|') if f'|{dx(m)}|{dx(m, False)}|de {m[:4]}|' in x.t else F.append(f'{c}: a manchete não é {dx(m)}') or x.t
        if est[c]:      # manchete em intervalo, no computador e no celular
            um = [f'|entre {dx(i0, i0[:4] != i1[:4])}|e {dx(i1)}|', f'|{I}|']; ce = [f'|entre {dx(i0, False)}|' + (f'de {i0[:4]}|' if i0[:4] != i1[:4] else '') + f'e {dx(i1, False)}|de {i1[:4]}|', f'|entre {int(i0[6:])} e {int(i1[6:])}|de {MES[int(i1[4:6]) - 1]}|de {i1[:4]}|']; n = sum(a[:-1] + b in x.t for a in um for b in ce); n == 1 or F.append(f'{c}: a manchete não é {I}')
            for a in um:
                for b in ce: x.t = x.t.replace(a[:-1] + b, '|¶|')
        x.tem(f'{P_}. Com 95% de confiança, {I}') if not est[c] else x.tem(f'Com 95% de confiança, {I}')
        soltas(); [x.tem(f) for f in (P_, I, dx(m)) if f in x.t]
        (a0, n0), (a1, n1) = soma90(c, mais(dia, -90), ves), soma90(c, dia, mais(dia, 90)); assert (a0 + n0, a1 + n1) == (int(v['trechos_antes']), int(v['trechos_depois'])), (c, 'a tabela e a base não concordam')
        g = json.loads('[' + re.search(r'data-a="([\d,]+)"', h)[1] + ']'), json.loads('[' + re.search(r'data-n="([\d,]+)"', h)[1] + ']'); de = re.search(r'data-de="(\d+)"', h)[1]; Z = int(re.search(r'data-z="(\d+)"', h)[1]); assert mais(de, Z) == dia, c
        dd = collections.defaultdict(lambda: [0, 0])
        for t, e, tp, dt in DV.execute("SELECT substr(ts1,1,8),est,tipo,data FROM oc WHERE casa=? AND classe='consoante' AND fixo=0 AND substr(ts1,1,8)>=?", (c, de)):
            if tp != 'artigo' or (dt and (data(t) - data(dt)).days <= 30): dd[t][e == 'n'] += 1
        for i, (p, q) in enumerate(zip(*g)):
            if dd[mais(de, i)] != [p, q]: F.append(f'{c}: barra do dia {mais(de, i)} traz {p, q}; a base diz {dd[mais(de, i)]}'); break
        W = len(g[0]); alt = f'Gráfico com uma barra por dia, {Z} dias antes e {W - Z} depois'
        if a0 + n0 < 20: k = f'Depois da data, {pct(n1, a1 + n1)} na grafia nova'; x.tem(f'{pct(n1, a1 + n1)} de {mil(a1 + n1)} trechos estão'); a0 + n0 and x.tem(f'só {a0 + n0} trechos')
        else: k = f'de {pct(n0, a0 + n0)} para {pct(n1, a1 + n1)}'; x.tem(f'{pct(n0, a0 + n0)} de {mil(a0 + n0)} trechos já estavam'); x.tem(f'Nos noventa seguintes, {pct(n1, a1 + n1)} de {mil(a1 + n1)}')
        x.tem(k); x.tem(alt)
        ch = re.search(r'o dia mais cheio tem (.*?)</span>', h)[1]; lar = {'e': (max(0, Z - 60), min(W, Z + 60)), 'g': (0, W)}; lar['m'] = (lambda w: (lambda i: (i, i + w))(max(0, min(Z - w // 2, W - w))))(min(185, W)); val = lambda s: mil(max(p + q for p, q in list(zip(*g))[slice(*lar[s])]))
        esp = {s: val(s) for s in lar}; tr = dict(re.findall(r'<b class="(\w)">([\d.]+)</b>', ch)) or {s: ch for s in lar}
        if tr != esp: F.append(f'{c}: dia mais cheio {tr}, devia ser {esp}')
        no = [int(u[:8]) for u in re.findall(r'<article.*?href="https://arquivo.pt/wayback/(\d{8})', h, re.S)]; ni = (data(str(no[1])) - data(str(no[0]))).days; ni > 1 and (f'{ni} noites' in x.t and x.tem(f'{ni} noites'))
        nn = re.search(r'<p class="noite">(.*?)</p>', h)[1]; quer = 'meia-noite' if ni == 1 else f"{EXT[ni] if ni < len(EXT) else ni} noites"; nn != quer and F.append(f'{c}: «{nn}», devia ser «{quer}»')
    if c == 'publico':
        A, N = PUB; x.tem(f'De {RSP[:4]} a {t1[:4]}, {pct(A, A + N)} dos {mil(A + N)} trechos')
    if c == 'economico': x.tem(f"publicado em {max(int(m['mes'][:4]) for m in MM if m['casa'] == c and int(m['trechos_grafia_anterior']) + int(m['trechos_grafia_nova']))}")
    if c == 'ojogo': x.tem(f'Entre {dx(oq)} e {dx(oj)}') if oq[:4] != oj[:4] else F.append('ojogo'); x.tem(f'de {oq[:4]} a {oj[:4]}')
    if not (dia and mostra[c]): soltas()
    if c == 'record': nt = VE[c]['nota']; assert nt in x.t; x.t = x.t.replace(nt, '¶'); an = {y: v2 for y, v2 in ((y, soma90(c, *y)) for y in (('20090520', '20091231'), ('20100501', '20121231'), ('20130101', '20261231')))}; r = [b / (a + b) for a, b in an.values()]; .6 < r[0] < .73 and min(r[1:]) >= .88 or F.append(f'record: nota {r}')
    return x
MM = tab('paginas_por_casa_e_mes'); RP = ler('restos.json')['publico']; RSP = str(RP['de']); PUB = [q1("SELECT count(*) FROM oc WHERE casa='publico' AND classe='consoante' AND fixo=0 AND est=? AND ts1>=?", e, RSP)[0] for e in 'an']; assert PUB[1] == len([y for y in tab('publico_duas_leituras') if y['casa'] == 'publico']) + RP['repetidas_na_mesma_frase']; PUB[1] -= RP['repetidas_na_mesma_frase']      # duas vezes a mesma palavra na mesma frase: um trecho só
fic = {}
for c in LISTA:
    s = open(f'{P}/dados/casas/{c}.js', encoding='utf8').read(); fic[c] = json.loads('[' + s[s.index('(') + 1:s.rindex(')')] + ']')[1]
vv = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', sec['dia'])).strip(); assert re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', fic['dn'])).strip() in vv, 'a ficha do Diário de Notícias na página não é a de dados/casas'; T.pop('dia'); T |= {'ficha ' + c: ficha(c, h) for c, h in fic.items()}

# ---- a escada: textos, coluna das datas, e cada barra contra a tabela dos meses
x = T['escada']; av = next(y for y in AN if y['id'] == 'record' and y.get('prometida')); x.tem(f"avisou em {MES[int(av['data'][5:7]) - 1]} de {av['data'][:4]}"); assert mostra['negocios'] == mostra['sabado']; x.tem(f"mudaram no dia {dx(mostra['negocios'])}"); imp = [c for c in VI if VI[c]['tipo'] in IMP]
k = sum('20120101' <= (mostra[c] or '') <= '20120331' for c in imp); x.tem(f'Em {EXT[k]} casas, o dia mais provável cai entre janeiro e março de 2012'); x.tem(f'televisão e portais: {len(imp)} casas'); x.tem(f'dicionários: {casas - len(imp)} casas')
for f in ('30 de abril de 1931', 'era a de 1945', 'Decreto brasileiro 20.108, de 1931', 'Acordo de 1945', 'páginas de 2008 a 2020'): x.tem(f)      # história: fontes.md
x.t = x.t.replace('mês a mês, de 2008 a 2020', '')
MD = collections.defaultdict(dict); [MD[m['casa']].__setitem__(int(m['mes']), (int(m['trechos_grafia_anterior']), int(m['trechos_grafia_nova']))) for m in MM]; ms = [y * 100 + m for y in range(2008, 2021) for m in range(1, 13)]
def le(d, W):
    """Lê o caminho desenhado: a altura em cada casa da régua, ou None onde não há barra."""
    o = [None] * W; X = Y = 0
    for cm, v in re.findall(r'([MVHhvz])([-\d. ]*)', d):
        if cm == 'M': X, Y = map(float, v.split())
        elif cm == 'V': Y = float(v)
        elif cm == 'v': Y += float(v)
        elif cm == 'h':
            n = int(float(v))
            for i in range(n): o[int(X) + i] = Y
            if n < 0: X += n
            else: X += n
    return o
bar = 0
for tr in re.findall(r'<tr data-c=.*?</tr>', sec['escada'], re.S):
    c = re.search(r'data-c="(\w+)"', tr)[1]; q = html.unescape(re.search(r'class="q">(.*?)</td>', tr)[1]); a, b = VI[c]['intervalo_de'], VI[c]['intervalo_ate']; nm = html.unescape(re.search(r'<th scope="row">(?:<a[^>]*>)?([^<]*)', tr)[1]); m3 = lambda s: MES[int(s[4:6]) - 1][:3]
    nm != VI[c]['nome'] and F.append(f'escada: {c} chama-se «{nm}», a tabela diz «{VI[c]["nome"]}»')
    if c == 'ojogo': ok = q == f'antes de {m3(oj)} {oj[:4]}'
    elif not a: ok = q == dict(manteve='não mudou', nasceu='nasceu assim', usa='usa as duas')[VI[c]['situacao'].split()[0]]
    elif mostra[c] and not est[c]: ok = q == dc(mostra[c])
    else: ok = q == (f'{m3(a)} {a[:4]}' if a[:6] == b[:6] else f'{m3(a)}–{m3(b)} {a[:4]}' if a[:4] == b[:4] else f'{m3(a)} {a[:4]}–{m3(b)} {b[:4]}')
    ok or F.append(f'escada: {c} traz «{q}», intervalo {a}–{b}'); x.t = x.t.replace(f'|{q}|', '|', 1)
    for cl, d1, d2 in re.findall(r'<svg class="(mes|tri)[^"]*".*?class="ci" d="([^"]*)".*?class="pr" d="([^"]*)"', tr, re.S):
        s = 1 if cl == 'mes' else 3; G = [tuple(map(sum, zip(*(MD[c].get(m, (0, 0)) for m in ms[i:i + s])))) for i in range(0, 156, s)]; quer = [round(20 * p / (p + n)) if p + n >= 5 else None for p, n in G]; ci, pr = le(d1, len(G)), le(d2, len(G)); bar += len(G)
        if [y is not None for y in ci] != [y is not None for y in quer]: F.append(f'escada: {c}, {cl}: há barra a mais ou a menos {[(ms[j * s], G[j], ci[j]) for j in range(len(G)) if (ci[j] is None) != (quer[j] is None)]}')
        elif [None if y is None else 20 - y for y in pr] != quer: F.append(f'escada: {c}, {cl}: altura errada')
print('barras da escada conferidas:', bar)

# ---- o prometido
x = T['promessas']; P10 = {y['id']: y.get('prometida') for y in AN if y['data'] == '2010-12-30'}; x.tem('notícia de 30 de dezembro de 2010'); x.t = x.t.replace('“Algures durante 2011”', '¶'); x.tem(EXT[sum((p or '')[:4] == '2011' for p in P10.values())].capitalize() + ' apontaram para 2011')
fala = lambda p: dx(p.replace('-', '')) if len(p) == 10 else f'{MES[int(p[5:7]) - 1]} de {p[:4]}' if len(p) == 7 else p
fim_ = lambda p: D.date.fromisoformat(p) if len(p) == 10 else D.date(int(p[:4]), int(p[5:7]) + 1, 1) - D.timedelta(1) if len(p) == 7 else D.date(int(p), 12, 31)
for c, p in P10.items():
    a, b = VI[c]['intervalo_de'], VI[c]['intervalo_ate']; q = mostra[c] and (dx(mostra[c]) if not est[c] else f'{MES[int(a[4:6]) - 1]} a {MES[int(b[4:6]) - 1]} de {a[:4]}' if a[:6] != b[:6] and VE[c].get('forma') == 'rampa' else f'{MES[int(b[4:6]) - 1]} de {b[:4]}')
    if p and q: n = (data(mostra[c]) - fim_(p)).days; w = f'{EXT[round(n / 7)]} semanas' if n < 60 else f"{'zero um dois três quatro cinco seis sete oito nove dez'.split()[round(n / 30.44)]} meses" if n < 330 else ('quase ' if round(n / 365.25) > n / 365.25 + .02 else '') + EXT[round(n / 365.25)].replace('uma', 'um').replace('duas', 'dois') + ' anos'; x.tem(f'prazo: {fala(p)}. {q}, {w} depois') if f'prazo: {fala(p)}. {q}, {w} depois' in x.t else x.tem(f'prazo: {fala(p)}.|{q}, {w} depois')
    elif p: u = max(m for m, g in MD[c].items() if sum(g)); f = f'nunca, deixou de ser publicado em {str(u)[:4]}'; x.tem(f'prazo: {fala(p)}.|{f}') if f'prazo: {fala(p)}.|{f}' in x.t else x.tem(f'prazo: {fala(p)}. {f}')
    elif c == 'cm': (p0, n0), (p1, n1) = soma90(c, mais(VI[c]['primeira_captura_nova'], -90), VI[c]['ultima_captura_anterior']), soma90(c, VI[c]['primeira_captura_nova'], mais(VI[c]['primeira_captura_nova'], 90)); x.tem(f'{q}, de {pct(n0, p0 + n0)} para {pct(n1, p1 + n1)} na grafia nova')
    elif c == 'dn': x.tem(f'{q}, o dia em que a regra')
A, N = PUB; x.tem(f'{pct(A, A + N)} na grafia anterior, de {RSP[:4]} a {t1[:4]}')
nt = next(y for y in tab('notas_por_casa') if y['casa'] == 'i' and 'abrigo' in y['nota'].lower() or y['casa'] == 'i'); x.tem(f"São {nt['paginas']} artigos, de {dx(nt['primeira_captura'])} a {dx(nt['ultima_captura'])}; {nt['atribuem_o_acordo_a_lusa']} dizem"); x.tem(f"dos {mil(int(nt['artigos_lidos_depois_da_ultima']))} artigos posteriores")
ry = re.search(r'wayback/(\d{8})\d*/https://ionline.pt/artigos/dinheiro[^"]*ryanair', sec['promessas'])[1]; x.tem(dx(mais(ry, -1)) if dx(mais(ry, -1)) in x.t else dx(ry))      # a página foi guardada nos primeiros minutos do dia 17

# ---- o jornal que disse não
x = T['disse-nao']; PL = [y for y in tab('publico_duas_leituras') if y['casa'] == 'publico']; n = len(PL); assert n == N, (n, N); L1, L2 = 'primeira_leitura', 'segunda_leitura'; ig = [y for y in PL if y[L1] == y[L2]]; red = [y for y in PL if 'redação' in (y[L1] + ' ' + y[L2]).lower() or 'RED' in (y[L1], y[L2])]; amb = [y for y in ig if y in red]
x.tem(f'trechos de {RSP[:4]} a {t1[:4]}'); ed = next(y for y in AN if y['id'] == 'publico' and y['data'] == '2009-12-30'); x.tem(f"No editorial de {dx(ed['data'].replace('-', ''))}"); x.tem(f'do jornal, de {RSP[:4]} a {t1[:4]}'); x.tem(f'Contra {mil(A)} na grafia anterior'); x.tem(f'{mil(A)} na grafia anterior'); x.tem(f'{n} na nova'); x.tem(f'escreveu os {n}?')
x.tem(f'Da redação, entre {len(amb)} e {len(red)}'); x.tem(f'{len(amb)} nas duas leituras, {len(red)} se bastar uma'); di = n - len(ig); so = len(red) - len(amb); x.tem(f'{di - so} trechos. Com os {so} em contorno na moldura, são {di}'); G = collections.Counter(y[L1] for y in ig if y not in amb); g = [k for k in G.values() if k >= 20]; h = [k for k in G.values() if k < 20]
ch = re.search(r'<p class="chave">(.*?)</p>', sec['disse-nao'], re.S)[1]; assert f'concordam: {len(ig)}<' in ch and f'divergem: {di}<' in ch, ch
for k in g: x.tem(f'|{k} '[1:].strip() + ' ' + re.search(rf'\|{k} ([^|]+)', x.t)[1] if re.search(rf'\|{k} ([^|]+)', x.t) else f'{k} (grupo)')
x.tem(f'{sum(h)} em grupos com menos de 20 trechos'); [x.tem(f'({k})') for k in sorted(set(h))]; x.tem(f'Parede de {mil(A)} quadrados pretos'); x.tem(f'à direita, {n} quadrados azuis'); x.tem(f'{len(red)} deles, no máximo'); x.tem(f'Os {n} trechos, um a um')
for u in re.findall(r'wayback/(\d{8})', sec['disse-nao']): dx(u) in x.t and x.tem(dx(u))
sec['disse-nao'].count('<i></i>') == n or F.append('disse-nao: os quadrados não são ' + str(n))

# ---- a sua palavra, fato e contato
x = T['palavra']; x.tem(f'páginas de {t0[:4]} a {t1[:4]}'); fa = open(f'{R}/analise/numeros/fato_listapy_0_60.txt', encoding='utf8').read(); fa = {k: list(map(int, re.search(k + r' \{.*«facto»: (\d+) de (\d+)', fa).groups())) for k in ('antes', 'depois')}; hi = open(f'{R}/analise/numeros/curiosidadespy_hiper.txt', encoding='utf8').read(); ct = dict(antes=[0, 0], depois=[0, 0])
for l in hi.splitlines():
    if re.match(r'(contacto|contactos|contactar|contactou) ', l): v = list(map(int, re.findall(r'(\d+)/(\d+)', l)[0] + re.findall(r'(\d+)/(\d+)', l)[1])); ct['antes'][0] += v[0]; ct['antes'][1] += v[1]; ct['depois'][0] += v[2]; ct['depois'][1] += v[3]
v1 = lambda a, b: f'{100 * a / b:.1f}%'.replace('.', ','); bl = re.sub(r'\s*<[^>]+>\s*', ' ', re.search(r'<div class="barrinhas">(.*?)<div class="fato-tx">', sec['palavra'], re.S)[1]); quer = [v1(*fa['antes']), v1(*fa['depois']), v1(*ct['antes']), v1(*ct['depois'])]; tr = re.findall(r'[\d,]+%', bl); tr == quer or F.append(f'fato e contato: {tr}, devia ser {quer}')
for w in quer: x.t = x.t.replace(f'|{w}|', '|').replace(w, '¶')
x.tem(f"aparece em {fa['depois'][0]} de {mil(fa['depois'][1])} trechos"); x.tem(f"em {ct['depois'][0]} de {mil(ct['depois'][1])}"); x.tem(f"Os {len(tab('fato_lidos'))} casos"); [x.tem(dx(u)) for u in re.findall(r'wayback/(\d{8})', sec['palavra'])]

# ---- as que resistem
x = T['resistem']; z = open(f'{R}/analise/numeros/curiosidadespy_resist.txt', encoding='utf8').read().split('##')[1]; m = list(map(int, re.search(r'média [\d.]+% \[(\d+), (\d+)\]', z).groups())); x.tem(f'De 90 dias a cinco anos depois de cada casa adotar a regra, {pct(m[0], sum(m))} dos trechos')
W = {w: (int(a), int(b)) for w, a, b in re.findall(r'([\wà-ÿ-]+) \d+% \((\d+)/(\d+)', z)} | {w: (round(float(p) * int(b) / 100), int(b)) for w, p, b in re.findall(r'([\wà-ÿ-]+) ([\d.]+)% \((\d+)\)', re.search(r'menos: (.*)', z)[1])}; vis = re.findall(r'<li><span class="so">([\wà-ÿ-]+): (\d+%), ([\d.]+ de [\d.]+)</span>.*?<small><b>(\d+%)</b><br>([\d.]+ de [\d.]+)</small>', sec['resistem']); assert len(vis) == 14
for w, p, q, p2, q2 in vis:
    a, b = W[w]; (p, q, p2, q2) == (pct(a, b), f'{a} de {mil(b)}') * 2 or F.append(f'resistem: {w} traz {p, q}, devia ser {pct(a, b), a, b}'); x.t = x.t.replace(f'{w}: {p}, {q}', '¶').replace(p, '¶', 1).replace(q, '¶', 1)
al = lambda w: re.sub(r'(ões|ão|es|os|as|e|s|o|a)$', '', w); sel = [w for w, *_ in vis]; todos = sorted(((a / b, w) for w, (a, b) in W.items() if b >= 80), reverse=True); fam = []; [fam.append(w) for _, w in todos if al(w) not in map(al, fam)]; fam[:10] == sel[:10] or F.append(f'resistem: as dez primeiras são {fam[:10]}'); x.tem('com 80 trechos ou mais depois da mudança, as 10 que'); x.tem('têm 300 ou mais, 4 das que'); assert all(W[w][1] >= 300 for w in sel[10:])
d2, p2 = q1('SELECT sum(a>0 AND n>0),count(*) FROM pg WHERE a+n>=2'); x.tem(f'{mil(d2)} de {mil(p2)}'); .19 < d2 / p2 < .22 or F.append('já não é uma em cada cinco')
for c, nome in (('expresso', 'Expresso'), ('rr', 'Renascença'), ('jn', 'Jornal de Notícias'), ('cm', 'Correio da Manhã'), ('negocios', 'Jornal de Negócios')):
    i = VI[c]['primeira_captura_nova']; a, b = q1('SELECT sum(a>0 AND n>0),count(*) FROM pg WHERE casa=? AND a+n>=2 AND substr(ts,1,8)>=? AND substr(ts,1,8)<?', c, i, mais(i, 365)); g = re.search(rf'<li><span>{nome}</span><i style="--p:(\d+)"></i><b>(\d+%)</b>', sec['resistem']); g.groups() == (pct(a, b)[:-1], pct(a, b)) or F.append(f'as duas grafias: {nome} {g.groups()}, devia ser {pct(a, b)}'); x.t = re.sub(rf'{nome}\|*{g[2]}', '¶', x.t)
[x.tem(dx(u)) for u in re.findall(r'wayback/(\d{8})', sec['resistem'])]

# ---- o jogo
x = T['jogo']; J = ler('trechos-jogo.json'); x.tem(f"trechos de {min(j['data'] for j in J)[:4]} a {max(j['data'] for j in J)[:4]}"); x.tem(f'ao acaso entre {len(J)}')
for j in J:
    d = j['data']; i = next(iter(re.findall(r'wayback/(\d{8})', j['url']))); assert i == d, j
    if f"{j['nome']}, {dx(d)}" in x.t: x.tem(f"{d[:4]}|. {j['pista']}" if f"{d[:4]}|. {j['pista']}" in x.t else f"{d[:4]}. {j['pista']}"); x.tem(f"{j['nome']}, {dx(d)}")

# ---- o latim e a aula: números de livros e do plano de aula, com fonte em fontes.md e fase2/aula
for f in ('estância 3', 'data de 1572', 'CC BY 4.0', 'p. 122', 'p. 202', 'p. 344'): T['latim'].tem(f)
fo = open(f'{P}/fontes.md', encoding='utf8').read(); [f in fo or F.append(f'fontes.md não fala de {f}') for f in ('1572', '122', '202', '344', '1931', '1945', '20.108')]

# ---- como sabemos
x = T['metodo']; r0, r1 = MT['recolha']; x.tem(f'recolha: {int(r0[8:10])} e {dx(r1[:10].replace("-", ""))}'); pal2 = q1("SELECT count(DISTINCT chave) FROM oc WHERE classe='consoante'")[0]
x.tem(f'{mil(pg)} páginas de {casas} casas, de {t0[:4]} a {t1[:4]}'); x.tem(f'{mil(pal2)} apareceram')
hs = {re.sub(r'^www\.', '', u.split('/')[2].split(':')[0].lower()) for u, in DV.execute('SELECT DISTINCT url FROM pg')}; em = lambda h, r='1': q1(f"SELECT count(*) FROM pg WHERE (url LIKE 'http%://{h}/%' OR url LIKE 'http%://%.{h}/%' OR url LIKE 'http%://{h}' OR url LIKE 'http%://%.{h}') AND {r}")[0]
da = em('semanarioeconomico.com', "ts<'2013' AND casa='economico'") + em('sabado.pt', "casa='negocios'"); fo_ = em('semanarioeconomico.com', "ts>='2013'") + em('sic.sapo.pt', "ts>='2014'") + em('oje.pt', "ts>='2017'") + em('diarioeconomico.com', "ts>='2017'"); x.tem(f'Os {len(hs)} endereços das {casas} casas'); x.tem(f'{mil(da)} páginas passaram'); x.tem(f'Em outras {fo_}, o endereço')
va = open(f'{R}/VALIDACAO.md', encoding='utf8').read(); x.tem(f"refeita {re.search(r'(\d+) reamostragens', ' '.join(MT['regras']))[1]} vezes"); x.tem('intervalo de 95%'); x.tem(f"Em {re.search(r'Em (\d+) casas com lacunas', va)[1]} casas com falhas"); g = re.search(r'em (\d+) casas: \*\*(\d+) dão o mesmo dia', va); x.tem(f'limite nenhum em {g[1]} casas, e em {g[2]} delas')
je = set(sqlite3.connect(f'file:{R}/fase2/regua/je/dados/bruto/deriva.sqlite?mode=ro', uri=True).execute('SELECT url,ts FROM pg')); x.tem(f"as {mil(len(je - set(DV.execute('SELECT url,ts FROM pg'))))} páginas que vieram")
am = tab('amostra_200'); cp = open(f'{R}/dados/segunda_leitura/comparacao.md', encoding='utf8').read(); nao = int(re.search(r'\| amostra \| (\d+) \| (\d+) \|', cp)[2]); ce = sum(y['veredito'] == 'certo' for y in am); x.tem(f'A primeira deu {ce} por corretos; a segunda, {len(am) - nao}'); x.tem(f'{sum(y["grafia"] == "a" for y in am)} na grafia anterior e {sum(y["grafia"] == "n" for y in am)} na nova'); assert len(am) == 200 and nao == 2
g0, g1 = (q1("SELECT count(*) FROM oc WHERE classe='consoante' AND fixo=0 AND est=? AND substr(ts1,1,8)<='20080930'", e)[0] for e in 'an'); C = MT['controlo_negativo']; (g0 + g1, g1) == (C['trechos'], C['grafia_nova']) or print('controlo: na base', g0 + g1, g1, '; metodo.json', C); x.tem('Até setembro de 2008'); x.tem(f"em {C['grafia_nova']} de {mil(C['trechos'])} trechos, ou {v1(C['grafia_nova'], C['trechos'])}")
se = tab('viradas_sensibilidade'); co = [k for k in se[0] if k not in ('casa', 'intervalo_de', 'intervalo_ate', 'tudo')]; vs = [(r[k], r) for r in se for k in co if re.fullmatch(r'\d{8}', r[k] or '')]; (len(co), len(vs), sum(not r['intervalo_de'] <= d <= r['intervalo_ate'] for d, r in vs)) == (10, MT['sensibilidade']['variantes'], MT['sensibilidade']['fora_do_intervalo']) or F.append(f"variações: {len(co), len(vs), sum(not r['intervalo_de'] <= d <= r['intervalo_ate'] for d, r in vs)}"); x.tem(f'São {len(vs)} contas ao todo, e em {MT["sensibilidade"]["fora_do_intervalo"]} a data')
c0, c1 = (q1("SELECT count(*) FROM oc WHERE casa='cm' AND classe='consoante' AND fixo=0 AND est=? AND substr(ts1,1,4) IN ('2017','2018')", e)[0] for e in 'an'); lim = lambda t: re.findall(r'\w+', re.sub('[«»]', '', t).lower()); cinco = lambda w: {tuple(w[i:i + 5]) for i in range(len(w) - 4)}
le_ = lambda cs, an: [lim(t) for t, in DV.execute(f"SELECT trecho FROM oc WHERE est='a' AND classe='consoante' AND fixo=0 AND casa IN {cs} AND substr(ts1,1,4) IN {an}")]; viz = set().union(*(cinco(w) for w in le_("('negocios','sabado')", "('2016','2017','2018')"))); cm = le_("('cm')".replace("')", "','cm')"), "('2017','2018')"); gr = sum(bool(cinco(w) & viz) for w in cm); ad = sum(any(p.startswith('adop') for p in w) and any('nimais' in p or 'nimias' in p for p in w) for w in cm)
x.tem('O Correio da Manhã voltou atrás em 2017'); x.tem(f'em {pct(c1, c0 + c1)} dos trechos de 2017 e 2018. Dos {c0} com a consoante, {gr} são chamadas'); assert mostra['negocios'][:6] == '201901'; x.tem('mudariam em janeiro de 2019'); x.tem(f'Outros {ad} são'); x.tem(f'Para os {c0 - gr - ad} que')
x.tem(f'''eram {mil(q1("SELECT count(*) FROM oc WHERE classe='marca' AND fixo=0 AND forma IN ('Activa','ACTIVA')")[0])} trechos'''); gv = {y: (int(p), int(t)) for y, p, t in re.findall(r'(\d{4}):(\d+)%\((\d+)\)', VI['governo']['nova_por_ano']) if y >= '2016' and int(t) >= 30}; an = VE['governo']['anos']; x.tem(f"de {min(gv)} a {max(gv)}, a grafia nova não desce de {min(int(100 * an[y][1] / sum(an[y])) for y in gv)}% em nenhum ano com 30 trechos")
x.tem('github.com/ricardokraft11/o-dia-em-que-o-c-caiu'); x.tem('CC BY 4.0'); x.tem('uma aula de 50 minutos para o 10.º ano'); x.t = x.t.replace(', A4,', ',')
for a, t in re.findall(r'<li><a href="([^"]+)".*?<span>[^<]*?([\d,]+ [KM]B)', sec['metodo'], re.S): b = os.path.getsize(f'{P}/{a}'); w = f'{b / 1e6:.1f} MB'.replace('.', ',') if b >= 1e6 else f'{round(b / 1e3)} KB'; w == t or F.append(f'{a}: {t}, tem {w}'); x.t = x.t.replace(t, '¶', 1); 'tabelas' in a and a.endswith('.csv') and (open(f'{P}/{a}', 'rb').read() == open(f'{R}/dados/tabelas/{os.path.basename(a)}', 'rb').read() or F.append(f'{a} não é a tabela de agora'))

# ---- o monte
x = T['monte']; x.tem(f"São {len(json.load(open(f'{R}/fase2/palavras/dados/indice.json', encoding='utf8')))} pares"); x.tem(f'última página lida: {dx(t1[:8])}'); x.tem('Publicado em 31 de dezembro de 2026'); par = {}; k = collections.Counter()
for r in tab('pares'):
    a, n = r['anterior'], r['nova']; i = next((i for i in range(len(a)) if a[i] in 'cp' and a[:i] + a[i + 1:] == n), None); i is not None and par.setdefault(a, a[i])
for ch, m in DV.execute("SELECT chave,count(*) FROM oc WHERE classe='consoante' AND fixo=0 AND est='n' GROUP BY 1"): k[par.get(ch) or par[ch.lower()]] += m
c, p = round(k['c'] / 2000), round(k['p'] / 2000); x.tem(f'{c} perderam um c; {p}, um p'); x.tem(f'Um monte de {c + p} letras caídas: {c} são c e {p} são p', 2); mo = {n: open(f'{P}/monte-{n}.svg').read() for n in ('largo', 'estreito')}; [(s.count('href="#c"') + 1, s.count('href="#p"')) == (c, p) or F.append(f'monte {n}: letras erradas') for n, s in mo.items()]

# ---- os ficheiros que a página vai buscar: iguais aos de site-dados
le_js = lambda f: (lambda s: json.loads('[' + s[s.index('(') + 1:s.rindex(')')] + ']')[1])(open(f'{P}/dados/{f}', encoding='utf8').read()); MJ = collections.defaultdict(dict); [MJ[m['casa']].__setitem__(int(m['mes']), [int(v) for k, v in list(m.items())[1:9] if k != 'paginas_com_palavra_sensivel']) for m in MM]; XE = ler('meses-exemplos.json')['casas']
mj = le_js('meses.js'); all(m == MJ[c][m[0]] for c, L in mj.items() for m in L) and all(m in {y[0] for y in mj[c]} for c, L in MJ.items() for m, y in L.items() if 200801 <= m <= 202012 and y[5] + y[6]) or F.append('dados/meses.js não é o de agora')
[le_js(f'exemplos/{c}.js') == {k: v for k, v in L.items() if '200801' <= k <= '202012'} or F.append(f'dados/exemplos/{c}.js não é o de agora') for c, L in XE.items()]
fi = {f['a']: f for l in ler('palavras-indice.json')['letras'] for f in ler(f'palavras-{l}.json')}; pj = {f['a']: f for g in glob.glob(f'{P}/dados/palavras/??.js') for f in le_js('palavras/' + os.path.basename(g))}; ve = [a for a in pj if pj[a] != fi.get(a)]; fa_ = [a for a in fi if a not in pj and a not in ('aptos', 'repto')]; (ve or fa_) and F.append(f'fichas de palavra que já não são as de agora: {ve[:8]}; em falta: {fa_[:8]}'); ix = le_js('palavras/indice.js'); ix['nomes'] == {c: VE[c]['nome'] for c in ix['casas']} or F.append('nomes de casas no índice'); {w[0] for w in ix['palavras']} == set(pj) or F.append('o índice e as fichas não têm as mesmas palavras')
so = [p for p in glob.glob(f'{P}/dados/palavras/??.js') if not le_js('palavras/' + os.path.basename(p))]; so and F.append(f'fichas vazias: {so}')
tx = open(f'{P}/dados/tabelas/LEIA-ME.txt', encoding='utf8').read(); [f"{mil(len(tab(n)))} linhas" in tx or F.append(f'LEIA-ME: linhas de {n}') for n in ('viradas', 'viradas_sensibilidade', 'anuncios', 'paginas_por_casa_e_mes', 'palavras_por_casa_e_ano', 'publico_duas_leituras', 'amostra_200', 'notas_por_casa', 'pares')]
for v in T.values():
    for s in v.sobra(): F.append(f'{v.nome}: número sem conta: …{s}…')
print('frases com número conferidas:', feitas, '; fichas de palavra:', len(pj), '; faltas:', len(F)); [print('  -', f) for f in F]; sys.exit(bool(F))
