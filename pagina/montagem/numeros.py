#!/usr/bin/env python3
"""dados/numeros.json: os números das seções 4, 6, 7, 9 e 10 que não estão em site-dados/, tirados dos relatórios de analise/numeros/, das tabelas e da base (só leitura).
Cada valor é conferido contra a tabela publicada quando ela existe; se não bater, o programa para."""
from base import *; import csv, glob
def le(n): return open(f'{R}/analise/numeros/{n}.txt', encoding='utf8').read()
def tab(n): return csv.DictReader(open(f'{R}/dados/tabelas/{n}.csv', encoding='utf8'))
O = {}
# ---- achado 4: as notas do i, uma por artigo, na data da primeira captura (mesma regra de analise/numeros_notas.py)
RX = re.compile(r'(?i)(ao abrigo do|nos termos do) (novo )?Acordo'); N = sqlite3.connect(f'file:{R}/dados/bruto/notas.sqlite?mode=ro', uri=True); us = {}
for ts, u in sorted(set(N.execute("SELECT ts,url FROM n WHERE casa='i' AND tipo='nova'"))):
    r = DV.execute("SELECT resp FROM pg WHERE ts=? AND url=? AND casa='i'", (ts, u)).fetchone()
    if r and u not in us and RX.search(texto(r[0], u, ts)): us[u] = ts[:8]
L = sorted(us.values()); t = next(x for x in tab('notas_por_casa') if x['casa'] == 'i')
assert (len(L), L[0], L[-1]) == (int(t['paginas']), t['primeira_captura'], t['ultima_captura']), (len(L), L[0], L[-1], t)
O['notas_i'] = dict(datas=L, lusa=int(t['atribuem_o_acordo_a_lusa']), nova=int(t['corpo_grafia_nova']), anterior=int(t['corpo_grafia_anterior']), depois=int(t['artigos_lidos_depois_da_ultima']))
# a mesma frase duas vezes na mesma notícia: no subtítulo do jornal e no fim do texto da agência
ts, u = '20140917004408', 'https://ionline.pt/artigos/dinheiro-financas-pessoais/ryanair-quer-voar-os-acores-madeira'
x = texto(DV.execute('SELECT resp FROM pg WHERE ts=? AND url=?', (ts, u)).fetchone()[0], u, ts); F = 'só a SATA e a TAP voam para os Açores'; NOTA = 'Este artigo foi escrito ao abrigo do novo acordo ortográfico aplicado pela agência Lusa'
assert x.count(f'Actualmente, {F}') == 1 and x.count(f'Atualmente, {F}. *{NOTA}') == 1 and 'Ryanair quer voar para os Açores e para a Madeira Tweet Actualmente' in x
O['ryanair'] = dict(titulo='Ryanair quer voar para os Açores e para a Madeira', antes=['Actualmente', f', {F}'], depois=['Atualmente', f', {F}.'], nota=NOTA, url=liga(u, ts), data=ts[:8])
# ---- achado 7: as duas grafias na mesma página
m = le('mistaspy'); g = re.search(r'sensíveis: (\d+); com as duas grafias: (\d+)', m); O['mistas'] = dict(paginas=int(g[1]), duas=int(g[2]), ano={}, sem={})
# as percentagens do relatório vêm cortadas (76,57 aparece 76); aqui conta-se outra vez na base, com a mesma regra, e arredonda-se
vir = {x['casa']: x['primeira_captura_nova'] for x in tab('viradas')}; ano1 = lambda g: (D.date(int(g[:4]), int(g[4:6]), int(g[6:8])) + D.timedelta(365)).strftime('%Y%m%d'); mt = {}
for c, ts, a, n in DV.execute('SELECT casa,ts,a,n FROM pg WHERE a+n>=2'):
    g = vir[c]; f = 'sem' if not g else 'ano' if g <= ts[:8] < ano1(g) else None
    if f: x = mt.setdefault((f, c), [0, 0]); x[0] += 1; x[1] += a > 0 and n > 0
for f, r in (('ano', r'^  (\w+) .*?primeiro ano (\d+)% de (\d+)'), ('sem', r'^  (\w+) +sem virada (\d+)% de (\d+)')):
    for c, p, n in re.findall(r, m, re.M): x = mt[f, c]; assert (int(100 * x[1] / x[0]), x[0]) == (int(p), int(n)), (f, c, x, p, n); O['mistas'][f][c] = [round(100 * x[1] / x[0]), int(n)]
ts, u = '20100607140707', 'https://ionline.pt/rss/radar.xml'; x = texto(DV.execute('SELECT resp FROM pg WHERE ts=? AND url=?', (ts, u)).fetchone()[0], u, ts); a, b = 'Jogo com Moçambique é o 500.º da história da selecção portuguesa', 'A seleção portuguesa disputa na terça feira, em Joanesburgo, o 500.º jogo da sua história'
assert f'{a} {b}' in x; O['selecao'] = dict(antes=a, depois=b, url=liga(u, ts), data=ts[:8])
# ---- achado 8: fato e contato
f = le('fato_listapy_0_60'); O['fato'] = {k: [int(v) for v in re.search(k + r' \{.*«facto»: (\d+) de (\d+)', f).groups()] for k in ('antes', 'depois')} | dict(lidos=sum(1 for _ in tab('fato_lidos')))
h = le('curiosidadespy_hiper'); C = {k: [0, 0] for k in ('antes', 'depois')}
for x in re.finditer(r'^(?:contacto|contactos|contactar|contactou) \S+ antes (\d+)/(\d+) depois (\d+)/(\d+)', h, re.M):
    for k, i in (('antes', 1), ('depois', 3)): C[k][0] += int(x[i]); C[k][1] += int(x[i + 1])
O['contato'] = C; ts, u = '20111127160210', 'https://aeiou.expresso.pt/'; r = DV.execute("SELECT resp FROM pg WHERE ts=? AND url=?", (ts, u)).fetchone(); FR = 'Passos quer "manter contato construtivo constante"'; assert FR in texto(r[0], u, ts); O['passos'] = dict(trecho=FR, palavra='contato', url=liga(u, ts), data=ts[:8])
# ---- achado 9: as que resistem
z = le('curiosidadespy_resist').split('##')[1]; O['resistem'] = dict(media=[int(v) for v in re.search(r'média [\d.]+% \[(\d+), (\d+)\]', z).groups()],
    mais=[[w, int(a), int(n)] for w, a, n in re.findall(r'([\wà-ÿ-]+) \d+% \((\d+)/(\d+)', re.search(r'mais: (.*)', z)[1])], menos=[[w, float(p), int(n)] for w, p, n in re.findall(r'([\wà-ÿ-]+) ([\d.]+)% \((\d+)\)', re.search(r'menos: (.*)', z)[1])])
# ---- seção 9: a amostra lida, um quadrado por ocorrência, e as hipóteses que caíram
AM = {x['n']: x for x in tab('amostra_200')}; gab = json.load(open(f'{R}/dados/segunda_leitura/gabarito/A.json')); resp = {}
for f in sorted(glob.glob(f'{R}/dados/segunda_leitura/respostas/A_*.tsv')):
    for l in open(f, encoding='utf8'): c = l.rstrip('\n').split('\t'); resp[c[0]] = c[1]
so = [g['n'] for i, g in enumerate(gab) if g['origem'] == 'amostra' and resp[f'A{i + 1:03d}'] != 'S']; assert len(so) == int(re.search(r'\| amostra \| (\d+) \| (\d+) \| 0 \|', open(f'{R}/dados/segunda_leitura/comparacao.md', encoding='utf8').read())[2]) and all(x['veredito'] == 'certo' for x in AM.values()), (so, AM['1']['veredito'])
O['amostra'] = {k: [sum(x['grafia'] == k for x in AM.values()), sum(AM[n]['grafia'] == k for n in so)] for k in 'an'}; O['amostra']['quais'] = [AM[n]['forma'] for n in so]; assert sum(v[0] for k, v in O['amostra'].items() if k != 'quais') == 200
pal = lambda t: re.findall(r'\w+', re.sub('[«»]', '', t).lower()); gr = lambda w, k=5: {' '.join(w[i:i+k]) for i in range(len(w) - k + 1)}
tre = lambda casas, anos: [pal(t) for t, in DV.execute(f"SELECT trecho FROM oc WHERE casa IN ({','.join('?' * len(casas))}) AND est='a' AND classe='consoante' AND fixo=0 AND substr(ts1,1,4) IN ({','.join('?' * len(anos))})", (*casas, *anos))]
X = tre(('cm',), ('2017', '2018')); G = set().union(*map(gr, tre(('negocios', 'sabado'), ('2016', '2017', '2018')))); C0 = set().union(*map(gr, tre(('publico', 'economico', 'jangola'), ('2016', '2017', '2018'))))
O['cm'] = dict(trechos=len(X), nova=DV.execute("SELECT count(*) FROM oc WHERE casa='cm' AND est='n' AND classe='consoante' AND fixo=0 AND substr(ts1,1,4) IN ('2017','2018')").fetchone()[0], grupo=sum(bool(gr(w) & G) for w in X), comparacao=sum(bool(gr(w) & C0) for w in X), adopcao=len(AD := [w for w in X if any(a.startswith('adop') for a in w) and any('nimais' in a or 'nimias' in a for a in w)]))
assert not any(gr(w) & G for w in AD), 'os anúncios de animais têm de ser outros, fora das chamadas do grupo'
O['activa'] = DV.execute("SELECT count(*) FROM oc WHERE classe='marca' AND fixo=0 AND forma IN ('Activa','ACTIVA')").fetchone()[0]
# ---- seção 9: as páginas que o endereço dava a um jornal e eram de outro (regra em coleta/casas.py), contadas na base e conferidas com a lista de quem as viu
sys.path.insert(0, f'{R}/coleta'); import casas as CS; host = lambda u: re.sub(r'^www\.', '', u.split('://', 1)[-1].split('/', 1)[0].split(':')[0].lower()); mora = lambda h, e: h == e or h.endswith('.' + e); K = collections.Counter(); HS = set()
for u, ts, c, ti in DV.execute('SELECT url,ts,casa,titulo FROM pg'):
    h = host(u); HS.add(h)
    for e, de, ate, tit, certa in CS.EXCECOES:
        if mora(h, e) and de <= ts[:8] <= ate and (tit is None or (ti or '').startswith(tit)): K[e, certa or 'nenhuma'] += 1; assert certa in (None, c); break
    else:
        if mora(h, 'semanarioeconomico.com'): K['semanarioeconomico.com', 'economico'] += 1; assert c == 'economico'
VI = {(x['endereco'], x['casa_agora']): int(x['paginas']) for x in csv.DictReader(open(f'{R}/pagina/montagem/enderecos_corrigidos.csv', encoding='utf8'))}; assert dict(K) == VI, (K, VI)
O['trocadas'] = dict(enderecos=len(HS), dadas=sum(n for (_, c), n in K.items() if c != 'nenhuma'), fora=sum(n for (_, c), n in K.items() if c == 'nenhuma'))
# ---- seção 9: as páginas pedidas a mais a oje.pt, que só servem à data do Jornal Económico (fase2/regua/PROPOSTA-JORNAL-ECONOMICO.md): as da base extra que não estão na do estudo
JE = sqlite3.connect(f'file:{R}/fase2/regua/je/dados/bruto/deriva.sqlite?mode=ro', uri=True); O['oje'] = JE.execute('SELECT count(*) FROM pg').fetchone()[0] - DV.execute("SELECT count(*) FROM pg WHERE casa='jeconomico'").fetchone()[0]
# ---- seção 10: quantas das consoantes que faltam são p. Só palavras que perdem c ou p; sem meses, hífenes nem acentos
par = {};
for r in tab('pares'):
    a, n = r['anterior'], r['nova']; i = next((i for i in range(len(a)) if a[:i] + a[i+1:] == n and a[i] in 'cp'), None)
    if len(a) == len(n) + 1 and i is not None: par[a] = a[i]
k = collections.Counter(); fora = collections.Counter()
for ch, q in DV.execute("SELECT chave,count(*) FROM oc WHERE classe='consoante' AND fixo=0 AND est='n' GROUP BY 1"):
    if ch in par or ch.lower() in par: k[par.get(ch) or par[ch.lower()]] += q
    else: fora[ch] += q
M = ler('metodo.json'); O['letras'] = dict(c=k['c'], p=k['p'], sem_par=sum(fora.values())); assert k['c'] + k['p'] + sum(fora.values()) == M['trechos_nova'], (k, sum(fora.values()), M['trechos_nova'])
O['formas'] = dict(total=len(par))
print({k: (v if len(str(v)) < 300 else str(v)[:300]) for k, v in O.items()}); print(fora.most_common(8)); print(collections.Counter(d[:6] for d in L).most_common(6)); print('numeros.json', grava('dados/numeros.json', O))
