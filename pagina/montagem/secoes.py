#!/usr/bin/env python3
"""Seções 4 a 10, com a do latim entre a 8 e a 9. Mesma regra de montar.py: todo número, data, citação e ligação sai dos dados. O texto está em textos.py."""
import montar as M; from montar import *; import latim, leiame
NU = json.load(open(f'{P}/dados/numeros.json', encoding='utf8'))
def aspas(t): t = re.sub(r'"([^"]*)"', r'“\1”', t); return re.sub(r"(?<![\w’])'([^']*)'(?!\w)", r'‘\1’', t)
def h2(linhas, linhas_m): return grande(list(linhas), 'larga', 'h2') + grande(list(linhas_m), 'estreita', 'h2').replace('<h2 ', '<h2 aria-hidden="true" ')
def entrada(epoca): return f'<div class="caderno epoca"><p>{epoca}</p></div>'

# ---------- 5. o jornal que disse não ----------
MIUDO = 20
def publico():
    PT = ler('publico-trechos.json'); T5 = T.S5; r = RE['publico']; L5 = r['leituras']; a = r['trechos_anterior']
    X = [dict(zip(PT['colunas'], x)) for x in PT['trechos'] if x[0] == 'publico']; n = len(X); assert n == L5['trechos']
    ig = [x for x in X if x['primeira'] == x['segunda']]; di = [x for x in X if x['primeira'] != x['segunda']]; alg = [x for x in di if 'RED' in (x['primeira'], x['segunda'])]; amb = [x for x in ig if x['primeira'] == 'RED']
    assert (len(ig), len(di), len(amb), len(amb) + len(alg)) == (L5['iguais'], L5['sem_acordo'], L5['redacao']['ambas'], L5['redacao']['alguma'])
    G = [('RED', amb), ('SEM1', alg), ('SEM2', [x for x in di if x not in alg])] + [(o['cod'], [x for x in ig if x['primeira'] == o['cod']]) for o in L5['acordo'] if o['cod'] != 'RED']
    assert all(len(v) == next(o['n'] for o in L5['acordo'] if o['cod'] == c) for c, v in G[3:]); ordem = [x for _, v in G for x in v]; assert len(ordem) == n
    [apara(x) for x in ordem[:len(amb) + len(alg)]]; grava('dados/publico.js', js('PUBLICO', 'todos', [[x['data'], aspas(x['trecho']), x['pos'], x['tam'], x['url'].replace('https://arquivo.pt/wayback/', ''), x['primeira'], x['segunda']] for x in ordem]))
    q = lambda v, c='': ''.join('<i></i>' for _ in v)
    rot = lambda c, v: f'<p><b>{len(v)}</b> {T.GRUPOS[c]}</p>'
    red = f'<div class="moldura"><p class="rot"><b>{T5["red"].format(min=len(amb), max=len(amb) + len(alg))}</b></p><div class="q redacao"><div class="cheio">{q(amb)}</div><div class="oco">{q(alg)}</div></div><p class="nota">{T5["red_tx"].format(min=len(amb), max=len(amb) + len(alg), a=mil(a))}</p></div>'
    sem = f'<div class="grupo semacordo"><p class="rot"><b>{T5["sem"]}</b></p><div class="q oco">{q(G[2][1])}</div><p class="nota">{T5["sem_tx"].format(m=len(G[2][1]), n=len(di), r=len(alg))}</p></div>'
    gran, miu = [g for g in G[3:] if len(g[1]) >= MIUDO], [g for g in G[3:] if len(g[1]) < MIUDO]; assert G[3:] == gran + miu; nm = sum(len(v) for _, v in miu)      # os grupos pequenos ficam num bloco só; a ordem dos quadrados não muda
    cx = lambda k, r, d, c='': f'<div class="grupo{c}" style="--n:{k};--c:{max(1, -(-k // 5))}">{r}<div class="q cheio">{d}</div></div>'
    gr = ''.join(cx(len(v), rot(c, v), q(v)) for c, v in gran) + cx(nm, '<p>' + T5['miudos'].format(n=nm, k=MIUDO, l=', '.join(f'{T.GRUPOS[c]} ({len(v)})' for c, v in miu)) + '</p>', ''.join(q(v) for _, v in miu), ' miudos')
    assert (red + sem + gr).count('<i></i>') == n == 664, 'cada trecho tem um quadrado, e um só'
    x = ordem[0]; k = next(y for y in ordem if 'PSP detectou mais de 400' in y['trecho']); fr = re.search(r'PSP detectou mais de 400 infrações de TVDE ou táxis falsos', k['trecho'])[0]; an = next(y for y in AN['publico'] if y['data'] == '2009-12-30'); de, ate = str(r['de'])[:4], MT['ultima'][:4]
    return f'''<section id="disse-nao" data-anterior="{a}" data-nova="{n}" data-red="{len(amb) + len(alg)}" data-sem="{len(di)}">
{entrada(T5['epoca'].format(de=de, ate=ate))}
{h2(T5['linhas'], T5['linhas_m'])}
<div class="cabeca cab5"><p class="corpo">{T5['texto'].format(dia=dext(an['data'].replace('-', '')), cit='…' + e(an['citacao']), url=e(an['url']))}</p><p class="corpo">{T5['escala'].format(de=de, ate=ate)}</p></div>
<div class="parede" role="img" aria-label="{T5['alt'].format(a=mil(a), n=n, r=len(amb) + len(alg))}">{parede(a, n, len(di), len(amb) + len(alg))}</div>
<div class="lente"><svg aria-hidden="true"></svg><p>{T5['parede'].format(n=mil(a))}</p><p>{T5['canto'].format(n=n)}</p></div>
<div class="ampliado"><div class="lido"><div class="gruda"><h3>{T5['quem'].format(n=n)}</h3><p class="corpo">{T5['quem_tx']}</p>
<p class="chave"><span class="k-n">{T5['cheio'].format(n=len(ig))}</span><span class="k-o">{T5['oco'].format(n=len(di))}</span></p>
<div class="caso"><blockquote lang="pt-PT"><p>{e(fr).replace('detectou', '<mark class="a">detectou</mark>').replace('infrações', '<mark class="n">infrações</mark>')}</p></blockquote><p class="nota">{T5['caso'].format(dia=dext(k['data']))} <a href="{e(k['url'])}">{T.VER}</a></p></div></div></div>
<div class="todos" tabindex="0" role="group" aria-label="{T5['alt_q'].format(n=n)}"><div class="primeiros">{red}{sem}</div>{gr}</div>
<div class="leitor" data-i="0"><p class="convite">{T5['leia']}</p><div class="ficha">{lido(x, 0, n)}</div></div></div>
</section>'''
def pont(t, fim=0): return ('' if t[-1:] in '.?!”' else '…') if fim else ('' if t[0].isupper() or t[0] in '“' else '…')
APARA = [l.split('|') for l in """Hugo Torres A Amazon está|A Amazon está|confidenciais fornecidas
Nicolas Sarkozy anunciou|Nicolas Sarkozy anunciou|em França.
Urso polar terá morrido de fome devido ao degelo no Ártico Por|Urso polar|no Ártico
Reunindo obras|Reunindo obras|uma exposição que faz
A fachada do palácio|A fachada do palácio|“A Incrível Fábrica de Natal”.
Sócrates destaca|Sócrates destaca|comércio de eletricidade
EDP repôs|EDP repôs|em Bragança
Partidos estão|Partidos estão|diz Marcelo
aquilo que o Governo|aquilo que o Governo|adicionais significativas”.
Proteção Civil registou|Proteção Civil registou|árvores derubadas
Navegante|"Navegante”|e comboio
afirmou manter reservas|afirmou manter reservas|relativa à adjudicação.
no que diz respeito|no que diz respeito|Municipal (PDM)
Orçamento Retificativo|Orçamento Retificativo|PSD e CDS
Nuno Campino|Nuno Campino|selecionador nacional
Operador de Fukushima|Operador de Fukushima|para o oceano
Urso polar terá morrido de fome devido ao degelo no Ártico Golfinhos|Urso polar|no Ártico
são acusados de|são acusados de|russa no Ártico
Artic 30|do grupo|plataforma petrolífera
Experiência com protótipo|Experiência com protótipo|fenómenos naturais.
Francisco assina|Francisco assina|consigo o público
17:28 Segundo maior|Segundo maior|com a Lafarge
Carlos Santos Silva|Carlos Santos Silva|final de Maio.
O Governo [de Madrid]|“O Governo|efeitos esperados”
arquitetura Um placebo arquitectónico Por Jorge Figueira Incendiou|arquitetura|Jorge Figueira
arquitetura Um placebo arquitectónico Por Jorge Figueira Arquitectura|arquitetura|Jorge Figueira
Sabemos que o problema|Sabemos que o problema|muito baixinha
a entrada em vigor|a entrada em vigor|troca de informações fiscais
Catarina Martins destaca|Catarina Martins destaca|liderança do BE
Estação Espacial Internacional Suécia arquitetura|Reino Unido|arquitetura Música
Ministro da Cultura diz|Ministro da Cultura diz|coleção Miró
o clínico ou investigador|depois de feito|imagens digitalizadas
Presidente executivo da EDP comprou|Presidente executivo da EDP|acções da elétrica
vai implicar a colocação|vai implicar a colocação|os aparelhos de medição
há manifestações contra|Em Novembro,|em Portugal
Central Termoelétrica|Central Termoelétrica|do país
O país pode dispensar|O país pode dispensar|e Sines?
É prematuro|"É prematuro”|e Sines
Gaia instala|Gaia instala|ao ar livre
Jovem com queimaduras|Jovem com queimaduras|em Palmela
PSP detectou mais|PSP detectou|Aeroporto de Lisboa
Uma seleção de mulheres|Uma seleção|certos vinhos.""".split('\n')]
def apara(x):
    """Nos trechos que podem ser da redação, corta o que a página inicial cola antes e depois da frase. Nada se acrescenta nem se troca."""
    c = [y for y in APARA if y[0] in x['trecho']]; assert len(c) == 1, (len(c), x['trecho'])
    a = x['trecho'].index(c[0][1]); b = x['trecho'].index(c[0][2], a) + len(c[0][2]); assert a <= x['pos'] and x['pos'] + x['tam'] <= b, x['trecho']
    x['trecho'] = x['trecho'][a:b]; x['pos'] -= a
def lido(x, i, n):
    """A ficha de um trecho; o JavaScript refaz a mesma coisa para os outros."""
    t, p, k = aspas(x['trecho']), x['pos'], x['tam']; f = T.UMA; le_ = T.S5['iguais'].format(a=f[x['primeira']]) if x['primeira'] == x['segunda'] else T.S5['leituras'].format(a=f[x['primeira']], b=f[x['segunda']])
    return f'<p class="quando">{dext(x["data"])}</p><blockquote lang="pt-PT"><p>{pont(t)}{e(t[:p])}<mark class="n">{e(t[p:p+k])}</mark>{e(t[p+k:])}{pont(t, 1)}</p></blockquote><p class="leram">{le_}</p><a class="ver" href="{e(x["url"])}">{T.VER}</a>'
def parede(a, n, sem, red):
    """Um quadrado por trecho. A fileira de cima fica por acabar; o canto novo ocupa a ponta de baixo à direita. A geometria está em quadrados (--C por fileira, --R fileiras);
    o CSS multiplica pelo lado do quadrado e secoes.js acerta --C e --R à largura da janela."""
    med = lambda C: (C, -(-(a + n) // C), C * -(-(a + n) // C) - a - n); v = ';'.join(f'--{k}{s}:{x}' for s, C in (('', 120), ('2', 166)) for k, x in zip('CRF', med(C))); r = -(-n // K5)
    f = lambda c, x, y, w, h: f'<i class="{c}" style="--x:{x};--y:{y};--w:{w};--h:{h}"></i>'
    return f'<div class="muro" data-k="{K5}" data-r="{r}" style="{v};--K:{K5};--S:{r}"><i class="t topo"></i><i class="t meio"></i><i class="t esq"></i>' + f('t', 0, r, K5 * r - n, 1) + ''.join(f(*x) for x in fatias(K5, n, sem, red)) + '</div>'
K5 = 26      # o canto tem 26 quadrados de lado
def fatias(k, n, sem, red):
    """O canto, do chão para cima: moldura 9 × 5 na ponta, o resto do «sem acordo» em contorno, depois o que tem acordo. (classe, coluna, altura do topo, largura, altura)"""
    amb = RE['publico']['leituras']['redacao']['ambas']; assert (amb, red) == (5, 45); F = [('n', k - 9, 5, 1, 5), ('o', k - 8, 5, 8, 5)]
    ocos = sem - (red - amb) - 5 * (k - 9); assert 0 < ocos < k; F += [('o', 0, 5, k - 9, 5), ('o', k - ocos, 6, ocos, 1), ('n', 0, 6, k - ocos, 1)]
    f, r = divmod(n - sem - amb - (k - ocos), k); F.append(('n', 0, 6 + f, k, f)); r and F.append(('n', k - r, 7 + f, r, 1)); assert sum(w * h for _, _, _, w, h in F) == n; return F + [('m', k - 9, 5, 9, 5)]

# ---------- 4. o prometido e o medido ----------
A0, A1 = D.date(2010, 1, 1), D.date(2020, 1, 1)
def xis(d): return 100 * (d - A0).days / (A1 - A0).days
def atraso(fim, d):
    """Quanto passou do fim do prazo até à mudança, em palavras de gente."""
    n = (d - fim).days; f = 'zero um dois três quatro cinco seis sete oito nove dez onze'.split()
    if n < 60: s = round(n / 7); return f"{'sete' if s == 7 else EXT[s]} semanas depois"
    if n < 330: return f'{f[round(n / 30.44)]} meses depois'
    a = n / 365.25; q = round(a); return ('quase ' if q - a > .02 else '') + f'{f[q]} anos depois'
def periodo(s):
    p = [int(x) for x in s.split('-')]
    if len(p) == 3: d = D.date(*p); return d, d
    if len(p) == 2: return D.date(p[0], p[1], 1), D.date(p[0], p[1] + 1, 1) - D.timedelta(1)
    return D.date(p[0], 1, 1), D.date(p[0], 12, 31)
def promessas():
    S = T.S4; A = {x['id']: x for x in ler('anuncios.json') if x['data'] == '2010-12-30'}; assert set(A) == set(S['fala']); url = {x['url'] for x in A.values()}; assert len(url) == 1; url = url.pop()
    fonte = re.sub(r'\s+', ' ', open(f'{R}/dados/bruto/fontes/arq_lusa_30dez2010.txt', encoding='utf8').read()); assert fonte.startswith(url)
    for c, q in S['fala'].items():
        for pd in q.strip('“”').split(' […] '): assert pd in fonte, (c, pd)      # cada citação é procurada letra a letra na notícia
    com = [c for c in A if A[c].get('prometida')]; em11 = [c for c in com if A[c]['prometida'][:4] == '2011']; L = []
    assert all(data(V[c]['dia']) > periodo(A[c]['prometida'])[1] and data(V[c]['data_para_mostrar']) > periodo(A[c]['prometida'])[1] for c in em11)      # "nenhum cumpriu o prazo"
    for c in A:
        v = V[c]; pr = A[c].get('prometida'); h = ''; f = None
        if pr: a, b = periodo(pr); h += f'<i class="prazo" style="left:{xis(a):.2f}%;width:{xis(b + D.timedelta(1)) - xis(a):.2f}%"></i>'
        if v.get('dia'):
            est = 'melhor' in v['origem_da_data']; i, j = (data(x) for x in v['intervalo']) if est else (data(v['data_para_mostrar']),) * 2; f = xis(j)
            if pr: h = f'<i class="seta" style="left:{xis(b):.2f}%;width:{xis(i) - xis(b):.2f}%"></i>' + h
            h += f'<i class="feito" style="left:{xis(i):.2f}%;width:{xis(j) - xis(i):.2f}%"></i>'; q = f'{MES[i.month-1]} a {MES[j.month-1]} de {i.year}' if est and v.get('forma') == 'rampa' and (i.year, i.month) != (j.year, j.month) else f'{MES[i.month-1]} de {i.year}' if est else dext(v['data_para_mostrar'])
            tx = f'<b>{q}</b>, ' + (atraso(b, data(v['data_para_mostrar'])) if pr else S[c].format(a=pct(lados(c)[0][0]), b=pct(lados(c)[1][0]))); ordem = (0, (j - b).days) if pr else (2, 0 if c == 'dn' else 1); ini = xis(i)
        elif c == 'economico':
            ult = max(m[0] for m in ME[c] if m[5] + m[6]); j = D.date(ult // 100, ult % 100, 28); f = xis(j); h = f'<i class="seta fica" style="left:{xis(b):.2f}%;width:{f - xis(b):.2f}%"></i>' + h; tx = '<b>nunca</b>, ' + S[c].format(ano=j.year); ordem = (1, 0); ini = f
        else: k = RE['publico']; k = (k['trechos_anterior'], k['trechos_nova'], str(k['de'])[:4]); h = f'<i class="seta segue" style="left:{xis(D.date(2010, 12, 30)):.2f}%;width:{100 - xis(D.date(2010, 12, 30)):.2f}%"></i>'; f = ini = 100; tx = '<b>ainda não</b>, ' + S[c].format(p=pct(k[0] / (k[0] + k[1])), de=k[2], ate=MT['ultima'][:4]); ordem = (3, 0)
        lado = ' antes' if f > 62 else ''
        L.append((ordem, f'<li><div class="quem"><h3>{e(v["nome"])}</h3><blockquote lang="pt-PT"><p>{S["fala"][c]}</p></blockquote></div><div class="linha-tempo"><div class="tempo" aria-hidden="true">{h}</div><p class="dito{lado}" style="--i:{ini:.2f}%;--f:{f:.2f}%">{"<span class=so>" + S["prazo"].format(p=prometida(pr)) + "</span>" if pr else ""}{tx}</p></div></li>'))
    reg = ''.join(f'<span style="left:{10 * i}%">{2010 + i}</span>' for i in range(10)); nt = NU['notas_i']; ry = NU['ryanair']; m = lambda x, k: f'<mark class="{k}">{x[0]}</mark>{x[1]}'
    return f'''<section id="promessas">
{entrada(S['epoca'].format(d=dext('20101230')))}
<div class="cabeca"><h2>{S['titulo']}</h2><p class="corpo">{S['texto'].format(n=maiusc(EXT[len(em11)]))} <a class="fonte" href="{e(url)}">{S['fonte']}</a></p></div>
<div class="promessas"><div class="regua" aria-hidden="true"><div>{reg}</div></div><ul>{''.join(x for _, x in sorted(L))}</ul></div>
<div class="nota-i"><div><h3>{S['nota_t']}</h3><p class="corpo">{S['nota'].format(n=len(nt['datas']), de=dext(nt['datas'][0]), ate=dext(nt['datas'][-1]), lusa=nt['lusa'], dep=mil(nt['depois']))}</p><p class="nota">{S['par'].format(dia=dext('20140916'))} <a href="{e(ry['url'])}">{T.VER}</a></p></div>
<blockquote class="gemeas" lang="pt-PT"><p><small lang="pt-BR">{S['sub']}</small>{m(ry['antes'], 'a')}</p><p><small lang="pt-BR">{S['fim']}</small>{m(ry['depois'], 'n')}<sup>*</sup></p><p class="pe">*{ry['nota']}</p></blockquote></div>
</section>'''

# ---------- 6. a sua palavra ----------
FORA_DA_FICHA = {'aptos', 'repto'}      # nas fichas, "atos" e "reto" vêm de acto e recto, não de aptos e repto
def lexico():
    """Índice, fichas por letra e o resto das listas (palavras que não chegaram a ser contadas), cada coisa no seu arquivo."""
    I = ler('palavras-indice.json'); W = sorted((w for w in I['palavras'] if w[0] not in FORA_DA_FICHA), key=lambda w: -w[3]); tem = set(); x = {}; D2 = collections.defaultdict(list)
    for l in I['letras']:
        F = [f for f in ler(f'palavras-{l}.json') if f['a'] not in FORA_DA_FICHA]
        for f in F: tem |= {f['a'].lower(), f['n'].lower()}; f.get('x') and x.__setitem__(f['a'], f['x'])
        for f in F: D2[par2(f['a'])].append(f)
    for k, F in D2.items(): grava(f'dados/palavras/{k}.js', js('PALAVRAS', k, F))
    grava('dados/palavras/indice.js', js('PALAVRAS', 'indice', dict(casas=I['casas'], nomes={c: V[c]['nome'] for c in I['casas']}, ordem=[c for c in sorted(I['casas'], key=lambda c: quando(c)[1])], palavras=[w[:3] + ([x[w[0]]] if w[0] in x else []) for w in W])))
    R_ = collections.defaultdict(lambda: [[], [], []]); n = 0
    for r in csv.DictReader(open(f'{R}/dados/tabelas/pares.csv', encoding='utf8')):
        a, b = r['anterior'], r['nova']
        if a.lower() in tem: continue
        l = semac(a[0]); i = next((i for i in range(len(a)) if a[i] in 'cp' and a[:i] + a[i+1:] == b), None); n += 1
        h = '=' if r['nova_ja_existia_com_outro_sentido'] == 'sim' else ''      # "ato" já era de atar: a contagem misturaria os dois
        if r['estado'] != 'par': R_[l][2].append(a)
        elif i is not None: R_[l][0].append(h + a[:i] + a[i].upper() + a[i+1:])          # a maiúscula marca a letra que cai
        else: R_[l][1].append(f'{h}{a}|{b}')
    for l, v in R_.items(): grava(f'dados/palavras/lista-{l}.js', js('PALAVRAS', 'lista-' + l, [' '.join(v[0]), v[1], ' '.join(v[2])]))
    print('palavras com ficha', len(W), '; só na lista', n, '; maior lista', max(os.path.getsize(f'{P}/dados/palavras/lista-{l}.js') for l in R_)); return W, sorted(R_)
def par2(w): return re.sub('[^a-z]', '', semac(w))[:2]      # fichas em arquivos pequenos, pelas duas primeiras letras
def semac(s): import unicodedata; return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn').lower()
def palavra():
    S = T.S6; F = T.FATO; os.makedirs(f'{P}/dados/palavras', exist_ok=True); W, let = lexico(); ix = {w[0]: w for w in W}; f, k, ps = NU['fato'], NU['contato'], NU['passos']
    ex = ''.join('<li>' + (S['nao'].format(a=w) if ix[w][2] == 'não muda' else S['passou'].format(a=w, n=ix[w][1])) + '</li>' for w in S['lista'])
    b = lambda q, n: f'<i style="width:{100 * q[0] / q[1] / .05:.1f}%"></i><b>{str(round(1000 * q[0] / q[1]) / 10).replace(".", ",")}%</b>'      # escala comum: a caixa inteira são 5%
    bl = lambda w, q: f'<div class="par"><h4>{w}</h4><p><span>{F["antes"]}</span>{b(q["antes"], 0)}</p><p class="dp"><span>{F["depois"]}</span>{b(q["depois"], 0)}</p></div>'
    dp = ps['trecho'].split(ps['palavra'])
    return f'''<section id="palavra" data-letras="{''.join(let)}">
{entrada(S['epoca'].format(de=MT['primeira'][:4], ate=MT['ultima'][:4]))}
<div class="cabeca"><h2>{S['titulo']}</h2><p class="corpo">{S['texto']}</p></div>
<div class="semjs"><p class="corpo">{S['semjs']}</p><ul>{ex}</ul></div>
<form class="busca" hidden><label class="so" for="q">{S['rotulo']}</label><input id="q" type="search" value="{S['exemplo']}" autocomplete="off" autocapitalize="none" autocorrect="off" spellcheck="false" enterkeyhint="search" maxlength="28">
<p class="toques"><span>{S['outras']}</span> {' '.join(f'<button type="button">{w}</button>' for w in S['lista'])}</p></form>
<div class="resposta" hidden></div>
<div class="fato"><h3>{F['t1']}<br>{F['t2']}</h3><div class="barrinhas">{bl('fato', f)}{bl('contato', k)}</div>
<div class="fato-tx"><p class="corpo">{F['p'].format(fd=f['depois'][0], fdt=mil(f['depois'][1]), cd=k['depois'][0], cdt=mil(k['depois'][1]))}</p><p class="nota">{F['nota'].format(l=f['lidos'])}</p></div>
<div class="fato-ex"><blockquote lang="pt-PT"><p>{e(dp[0], False).replace('"', '“')}<mark class="n">{ps['palavra']}</mark>{e(dp[1], False).replace('"', '”')}</p></blockquote><p class="nota">{F['onde'].format(dia=dext(ps['data']))} <a href="{e(ps['url'])}">{T.VER}</a></p></div></div>
</section>'''

# ---------- 7. as que resistem ----------
from medidas import _face, hb
def altura(ch, wdth=62, wght=900):
    """Onde a tinta da letra começa e acaba, em corpos, a partir do alto de uma caixa de altura 1 com line-height 1 (ascendente 0,878 e descendente 0,210 no arquivo da fonte)."""
    f = hb.Font(_face); f.set_variations({'wdth': wdth, 'wght': wght}); x = f.get_glyph_extents(f.get_nominal_glyph(ord(ch))); base = (1 - (.878 + .210)) / 2 + .878; u = _face.upem
    return base - x.y_bearing / u, base - (x.y_bearing + x.height) / u
def enche(w, p):
    """A palavra na grafia anterior, com a letra que devia ter caído cheia de preto até à parte p."""
    i = queda(w)[1]; a, b = altura(w[i]); return f'{w[:i]}<b style="--y:{b - p * (b - a):.4f}em">{w[i]}</b>{w[i+1:]}'
def resistem():
    S = T.S7; r = NU['resistem']; m = r['media']; L = {w: (a, n) for w, a, n in r['mais']}; Z = {w: (round(p * n / 100), n) for w, p, n in r['menos']}; raiz = lambda w: re.sub(r'(ões|ão|es|os|as|e|s|o|a)$', '', w)
    v = []; [v.append(w) for w, *_ in r['mais'] if raiz(w) not in map(raiz, v)]; assert v[:len(T.RESISTEM)] == T.RESISTEM, v[:12]
    z = [w for w, p, n in r['menos'] if n >= 300 and w not in ('actrizes', 'actua', 'seleccionador', 'directora')]; assert z == T.CEDEM, z
    um = lambda w, q: f'<li><span class="so">{w}: {pct(q[0] / q[1])}, {S["de"].format(a=q[0], n=mil(q[1]))}</span><span aria-hidden="true"><a class="w" href="#palavra" data-w="{w}" tabindex="-1">{enche(w, q[0] / q[1])}</a><small><b>{pct(q[0] / q[1])}</b><br>{S["de"].format(a=q[0], n=mil(q[1]))}</small></span></li>'
    mi = NU['mistas']; assert .19 < mi['duas'] / mi['paginas'] < .215; se = NU['selecao']; k = lambda s, w, c: e(s).replace(w, f'<mark class="{c}">{w}</mark>')
    ord_ = sorted((x for x in mi['ano'].items() if x[1][1] >= 200), key=lambda x: -x[1][0]); assert {'expresso', 'rr', 'jn'} <= {c for c, _ in ord_[:5]} and {'cm', 'negocios'} <= {c for c, _ in ord_[-5:]}, ord_      # o texto diz: três das que mais, duas das que menos
    bar = ''.join(f'<li><span>{e(V[c]["nome"])}</span><i style="--p:{mi["ano"][c][0]}"></i><b>{mi["ano"][c][0]}%</b></li>' for c in ('expresso', 'rr', 'jn', 'cm', 'negocios'))
    return f"""<section id="resistem">
{entrada(S['epoca'])}
<div class="cabeca"><h2>{S['titulo']}</h2><p class="corpo">{S['texto'].format(m=pct(m[0] / sum(m)))}</p></div>
<ul class="teimosas">{''.join(um(w, L[w]) for w in T.RESISTEM)}</ul>
<h3 class="cedem">{S['menos']}</h3><ul class="teimosas">{''.join(um(w, Z[w]) for w in T.CEDEM)}</ul>
<p class="nota">{S['leg'].format(min=80, min2=300, k=len(T.RESISTEM), j=len(T.CEDEM))}</p>
<div class="duas"><div><h3>{S['duas_t']}</h3><p class="corpo">{S['duas'].format(duas=mil(mi['duas']), paginas=mil(mi['paginas']))}</p></div>
<div class="par-i"><blockquote lang="pt-PT"><p>{k(se['antes'], 'selecção', 'a')}</p><p>{k(se['depois'], 'seleção', 'n')}</p></blockquote><p class="nota">{S['exemplo'].format(dia=dext(se['data']))} <a href="{e(se['url'])}">{T.VER}</a></p></div>
<div class="mistas"><p class="nota">{S['ano']}</p><ul>{bar}</ul></div></div>
</section>"""

# ---------- 8. que ano é este? ----------
def jogo():
    S = T.S8; J = sorted(ler('trechos-jogo.json'), key=lambda x: x['data']); X = []
    for x in J:
        if (i := x['trecho'].find('Página especial com')) > 0: x['trecho'] = x['trecho'][i:]; x['pos'] -= i      # a página colava aqui o fim de outra chamada
        w = x['trecho'][x['pos']:x['pos'] + x['tam']]; assert w == x['palavra']; g = 'a' if w.lower() in NOVA else 'n' if w.lower() in ANTIGA else None; assert g, w; X.append([x['data'], aspas(x['trecho']), x['pos'], x['tam'], g, x['pista'], x['nome'], x['url'].replace('https://arquivo.pt/wayback/', '')])
    grava('dados/jogo.js', js('JOGO', '', X)); oito = [X[round(i * (len(X) - 1) / 7)] for i in range(8)]; oito = [oito[i] for i in (3, 6, 0, 5, 2, 7, 1, 4)]; a0, a1 = int(MT['primeira'][:4]), int(MT['ultima'][:4])
    li = ''.join(f'<li><blockquote lang="pt-PT"><p>{pont(t)}{e(t)}{pont(t, 1)}</p></blockquote><details><summary>{S["abre"]}</summary><p><b>{d[:4]}</b>. {e(pi)}</p><p class="nota">{e(nm)}, {dext(d)}. <a href="https://arquivo.pt/wayback/{e(u)}">{T.VER}</a></p></details></li>' for d, t, _, _, _, pi, nm, u in oito)
    anos = ''.join(f'<span style="--i:{i}">{a0 + i if i % 4 == 0 else ""}</span>' for i in range(a1 - a0 + 1))
    return f"""<section id="jogo" data-de="{a0}" data-ate="{a1}">
{entrada(S['epoca'].format(de=X[0][0][:4], ate=X[-1][0][:4]))}
<div class="cabeca"><h2>{S['titulo']}</h2><p class="corpo">{S['texto'].format(n=len(X))}</p></div>
<div class="jogo-semjs"><p class="corpo">{S['semjs']}</p><ol>{li}</ol></div>
<form class="mesa" hidden><blockquote lang="pt-PT"><p id="trecho"></p></blockquote>
<div class="mostrador"><div class="ano" aria-hidden="true"></div>
<div class="zona"><div class="trilho" style="--n:{a1 - a0}"><div class="anos" aria-hidden="true">{anos}</div><i class="palpite"></i><i class="verdade"></i><input type="range" min="{a0}" max="{a1}" step="1" value="{(a0 + a1) // 2}" aria-label="{S['ano']}" aria-describedby="trecho"></div>
<div class="veredito" aria-live="polite"></div></div>
<button class="botao" type="submit"></button>
<ol class="placar" aria-label="{S['placar']}">{'<li></li>' * 8}</ol><p class="nota" aria-hidden="true">{S['placar']}</p></div></form>
<div class="final" hidden tabindex="-1"></div>
</section>"""

# ---------- 9. como sabemos ----------
EXT_M = 'zero um dois três quatro cinco seis sete oito nove dez'.split()
def tamanho(n): return f'{n / 1e6:.1f} MB'.replace('.', ',') if n >= 1e6 else f'{round(n / 1e3)} KB'
def junta_grafias():
    """A frase só entra se a prova guardada a sustentar: empate exato em todos os casos perguntados à busca."""
    C = json.load(open(f'{P}/dados/busca-duas-grafias.json', encoding='utf8'))['casos']; assert len(C) >= 8 and all(c['resultados_anterior'] == c['resultados_nova'] > 0 for c in C); return T.S9['busca']
def aula(b, pc):
    """As duas folhas da aula. Desligado, nada aparece; ligado, os PDF são copiados de fase2/aula/ e têm de existir."""
    import shutil; S = T.S9
    if not T.AULA_LIGADA: return ''
    os.makedirs(f'{P}/aula', exist_ok=True); li = ''
    for f, d in S['aula_folhas']: o = f'{P}/aula/{f}'; shutil.copyfile(f'{R}/fase2/aula/{f}', o); li += f'<li><a href="aula/{f}"><u>{d}</u> <span>PDF, {tamanho(os.path.getsize(o))}, {S["aula_papel"]}</span></a></li>'
    return b(S['aula_t'], pc(S['aula']), f'<ul class="tabelas folhas">{li}</ul>') + '\n'
def metodo():
    import shutil
    S = T.S9; TR = NU['trocadas']; A = MT['amostra']; C = MT['controlo_negativo']; SE = MT['sensibilidade']; am = NU['amostra']; va = open(f'{R}/VALIDACAO.md', encoding='utf8').read(); f = lambda rx: re.search(rx, va)
    j, (t, ok) = int(f(r'Em (\d+) casas com lacunas')[1]), f(r'em (\d+) casas: \*\*(\d+) dão o mesmo dia').groups(); re_ = int(next(m for r in MT['regras'] for m in re.findall(r'(\d+) reamostragens', r))); assert C['ate'] == '2008-09-30'
    ig = am['a'][0] + am['n'][0] - am['a'][1] - am['n'][1]; q = lambda k: '<i></i>' * (am[k][0] - am[k][1]) + '<i class="oco"></i>' * am[k][1]
    gv = {a: v for a, v in V['governo']['anos'].items() if '2016' <= a and sum(v) >= 30}; gp = min(int(100 * v[1] / sum(v)) for v in gv.values()); cm = NU['cm']; ks = dict(cm=cm['trechos'], cn=pct(cm['nova'] / (cm['nova'] + cm['trechos'])), cr=cm['trechos'] - cm['grupo'] - cm['adopcao'], g=cm['grupo'], ad=cm['adopcao'], activa=mil(NU['activa']), gde=min(gv), gate=max(gv), gp=f'{gp}%', gmin=30)
    os.makedirs(f'{P}/dados/tabelas', exist_ok=True); tb = ''
    for n, d in T.TABELAS: o = f'{P}/dados/tabelas/{n}.csv'; shutil.copyfile(f'{R}/dados/tabelas/{n}.csv', o); tb += f'<li><a href="dados/tabelas/{n}.csv" download>{d}</a> <span>{tamanho(os.path.getsize(o))}</span></li>'
    leiame.escreve(MT); tb = f'<li><a href="dados/tabelas/LEIA-ME.txt">{S["leiame"]}</a> <span>{tamanho(os.path.getsize(f"{P}/dados/tabelas/LEIA-ME.txt"))}</span></li>' + tb
    b = lambda t, *p: f'<div class="ponto"><h3>{t}</h3><div>{"".join(p)}</div></div>'; pc = lambda x: f'<p class="corpo">{x}</p>'; d0, d1 = (x[:10].replace('-', '') for x in MT['recolha'])
    return f"""<section id="metodo">
{entrada(S['epoca'].format(de=str(data(d0).day), ate=dext(d1)))}
<div class="cabeca"><h2>{S['titulo']}</h2></div>
{b(S['conta_t'], pc(S['conta'].format(paginas=mil(MT['paginas']), casas=MT['casas'], de=MT['primeira'][:4], ate=MT['ultima'][:4], pal=mil(MT['palavras_sensiveis']))), pc(S['trocadas'].format(c=MT['casas'], h=TR['enderecos'], n=mil(TR['dadas']), m=TR['fora'])), pc(junta_grafias()))}
{b(S['dia_t'], pc(S['dia'].format(r=re_, j=j, ok=ok, t=t, oje=mil(NU['oje']))))}
{b(S['erro_t'], f'<div class="duzentos" role="img" aria-label="{S["alt_am"].format(a=am["a"][0], n=am["n"][0], x=EXT[am["a"][1] + am["n"][1]])}"><div>{q("a")}</div><div class="novas">{q("n")}</div></div>', pc(S['erro'].format(a=A['certas'], b=ig, x=EXT_M[am["a"][1] + am["n"][1]])), pc(S['erro2'].format(k=EXT_M[10], n=C['grafia_nova'], t=mil(C['trechos']), p=f"{100 * C['grafia_nova'] / C['trechos']:.1f}%".replace('.', ','), s=SE['fora_do_intervalo'], v=SE['variantes'])))}
{b(S['nao_t'], pc(S['nao']))}
<h3 class="tambem">{S['caiu_t']}</h3><div class="caidas">{''.join(f'<div class="caida"><h4>{a}</h4><p class="corpo">{x.format(**ks)}</p></div>' for a, x in S['caiu'])}</div>
{aula(b, pc)}{b(S['tab_t'], pc(S['tab']), f'<ul class="tabelas">{tb}</ul>', *([pc(S['cod']), f'<p class="nota">{S["cod_onde"]} <a href="{e(T.ENDERECO_CODIGO)}">{e(re.sub("^https?://", "", T.ENDERECO_CODIGO))}</a>. {S["erros"].format(u=e(T.ENDERECO_CODIGO))}</p>'] if T.ENDERECO_CODIGO else []), *([pc(S['licenca'])] if T.LICENCA_LIGADA else []))}
</section>"""

# ---------- 10. o monte ----------
def monte():
    S = T.S10; MO = json.load(open(f'{P}/dados/monte.json', encoding='utf8')); k = NU['letras']; VALE = MO['vale']; c, p = round(k['c'] / VALE), round(k['p'] / VALE); pic = ''; cai = {}
    for nome in ('largo', 'estreito'):
        m = MO[nome]; assert len(m['letras']) + 1 == c + p and sum(x[0] == 'p' for x in m['letras']) == p; W, H, s = m['W'], m['alto'] + 6, m['em'] / 1000
        g = ''.join(f'<use href="#{x}" transform="translate({X:g} {Y:g})rotate({a})scale({s:g})"/>' for x, X, Y, a in m['letras']); grava(f'monte-{nome}.svg', f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {-H} {W} {H}" width="{W}" height="{H}" fill="#00aeef"><defs>' + ''.join(f'<path id="{x}" d="{d}"/>' for x, d in MO['formas'].items()) + f'</defs>{g}</svg>')
        cai[nome] = dict(W=W, H=H, em=m['em'], fps=m['fps'], q=m['queda']); X, Y, a = m['queda'][-1]; pic += f'<div class="{nome}"><img src="monte-{nome}.svg" width="{W}" height="{H}" loading="lazy" alt="{S["alt"].format(n=c + p, c=c, p=p)}"><svg class="ultima" viewBox="0 {-H} {W} {H}" aria-hidden="true"><path d="{MO["formas"]["c"]}" transform="translate({X} {Y}) rotate({a}) scale({s:g})"/></svg></div>'
    cr = ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in S['creditos'] if b)
    return f"""<section id="monte" data-queda='{json.dumps(cai, separators=(",", ":"))}'>
{entrada(S['epoca'].format(d=dext(MT['ultima'])))}
{h2(S['linhas'], S['linhas_m'])}
<div class="monte">{pic}</div>
<p class="nota legenda">{S['leg'].format(k={1000: 'mil', 2000: 'dois mil'}[VALE], c=c, p=p)}</p>
<p class="corpo outra">{S['palavras'].format(n=len(json.load(open(f'{R}/fase2/palavras/dados/indice.json', encoding='utf8'))), u=T.ENDERECO_PALAVRAS)}</p>
<footer><dl>{cr}</dl></footer>
</section>"""

def confere():
    """As seções 4 a 10 são lidas dos dois lados do mar: nada que se escreva de uma maneira em Portugal e de outra no Brasil. Citações entre aspas ou em itálico não contam."""
    X = 'registrou|registou|registro|registo|tela|ecrã|usuário|utilizador|fato|facto|aspecto|aspeto|recepção|receção|equipe|equipa|celular|telemóvel|baixar|descarregar|pula|ônibus|autocarro|econômic\\w+|económic\\w+|acadêmic\\w+|académic\\w+|gênero|género|anônim\\w+|anónim\\w+|fenômeno|fenómeno|perspectiva|perspetiva|detectar|detetar|contato|contacto|sítio|planejar|planear|controle|controlo|mídia|média|time|gol|golo|trem|comboio|quilômetro|quilómetro|sinônimo|sinónimo|tônic\\w+|tónic\\w+|bebê|bebé|percepção|perceção|seção|secção|sessão|clicar|arquivo-fonte|ficheiro|gestão|gerenci\\w+|umidade|humidade|metrô|metro|você|vocês'
    for n in ('S4', 'S5', 'S6', 'S7', 'S8', 'S9', 'S10', 'LATIM', 'GRUPOS', 'UMA', 'FATO', 'TABELAS'):
        t = re.sub(r'<i>.*?</i>|“[^”]*”|<[^>]+>|\{\w+\}', ' ', json.dumps({k: v for k, v in x.items() if k not in ('lista', 'facul')} if isinstance(x := getattr(T, n), dict) else x, ensure_ascii=False)); r = [w for w in re.findall(rf"(?<![\w-])(?:{X})(?![\w-])", t, re.I) if w != 'média' or n not in ('S7', 'S8')]; assert not r, (n, r)
def tudo(): confere(); return '\n'.join(f() for f in (promessas, publico, palavra, resistem, jogo, lambda: latim.secao(M, entrada), metodo, monte))
