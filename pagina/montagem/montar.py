#!/usr/bin/env python3
"""Monta a página. Lê site-dados/, dados/provas-escolhidas.json e dados/dias.json; escreve index.html, dados/casas/*.js,
dados/exemplos/*.js e dados/meses.js. Todo número, data, citação e ligação que aparece na página sai daqui.
O texto corrido está em textos.py. A primeira metade da página é escrita na grafia anterior; o programa confere palavra a palavra
que a forma antiga existe nas listas e calcula qual letra cai."""
from base import *; import csv, glob, html as H
from medidas import larg, largura_para, folgas, tinta
import textos as T
e = H.escape
V = {x['id']: x for x in ler('veiculos.json')}; PR = json.load(open(f'{P}/dados/provas-escolhidas.json')); DI = json.load(open(f'{P}/dados/dias.json'))
ME = ler('meses.json')['casas']
for r in csv.DictReader(open(f'{R}/dados/tabelas/paginas_por_casa_e_mes.csv', encoding='utf8')):      # meses.json deixa de fora sete meses em que há trechos; a tabela tem-nos
    x = [int(r[k]) for k in ('mes', 'paginas_lidas', 'so_grafia_anterior', 'so_grafia_nova', 'as_duas', 'trechos_grafia_anterior', 'trechos_grafia_nova')]; L = ME.setdefault(r['casa'], [])
    if x[5] + x[6] and x[0] not in {m[0] for m in L}: L.append(x); L.sort()
AN = collections.defaultdict(list); [AN[x['id']].append(x) for x in ler('anuncios.json')]; MT = ler('metodo.json'); RE = ler('restos.json')
SEM = 'segunda-feira terça-feira quarta-feira quinta-feira sexta-feira sábado domingo'.split()
MES = 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()
EXT = 'zero uma duas três quatro cinco seis sete oito nove dez onze doze treze'.split()

# o vazio do O Jogo: a última página de antes, toda a base daí para trás na grafia anterior, e a primeira de depois
_t = [t for t, in DV.execute("SELECT ts FROM pg WHERE casa='ojogo' ORDER BY ts")]; VAZIO = max(zip(_t, _t[1:]), key=lambda p: data(p[1]) - data(p[0])); assert DV.execute("SELECT sum(a)>0,sum(n) FROM pg WHERE casa='ojogo' AND ts<=?", (VAZIO[0],)).fetchone() == (1, 0)

# ---------- grafias ----------
NOVA = {}; ANTIGA = {}
for r in csv.DictReader(open(f'{R}/dados/tabelas/pares.csv', encoding='utf8')):
    a, n = r['anterior'], r['nova']
    if len(a) == len(n) + 1 and any(a[:i] + a[i+1:] == n for i, c in enumerate(a) if c in 'cp'): NOVA[a] = n; ANTIGA.setdefault(n, a)
BR_GUARDA = {'aspecto', 'aspectos', 'recepção', 'respectivo', 'respectiva', 'respectivos', 'detectar', 'detectado', 'espectador', 'perspectiva', 'excepcional', 'decepção', 'concepção', 'facto', 'contacto', 'secção'}
def queda(a):
    """(forma nova, posição da letra que cai)"""
    n = NOVA[a.lower()]; i = next(i for i in range(len(a)) if (a[:i] + a[i+1:]).lower() == n and a[i] in 'cpCP'); return a[:i] + a[i+1:], i
USADAS = {}
def voz(t):
    """Confere um texto da voz da página na grafia anterior e regista as palavras que vão mudar."""
    for w in re.findall(r"[A-Za-zÀ-ÿ]+", re.sub(r'<i>.*?</i>|<[^>]+>|&\w+;', ' ', t)):
        l = w.lower(); assert l not in BR_GUARDA, ('no Brasil esta palavra não perde a letra', w)
        if l in NOVA: USADAS[l] = [queda(l)[0], queda(l)[1]]
        else: assert l not in ANTIGA, ('palavra já na grafia nova antes da meia-noite', w)
    return t

# ---------- datas e números ----------
def maiusc(m): return m[0].upper() + m[1:]
def dext(s, ano=True, velha=False):
    x = data(s); m = MES[x.month - 1]; return f"{x.day} de {maiusc(m) if velha else m}" + (f' de {x.year}' if ano else '')
def dcurta(s): x = data(s); return f"{x.day} {MES[x.month - 1][:3]} {x.year}"
def dbarra(s): x = data(s); return f'{x.day}/{x.month}/{x.year}'
def hora(h): return f'{int(h[:2])}h{h[2:]}'
def pct(p): return f'{round(100 * p)}%'
def mil(n): return f'{n:,}'.replace(',', '.') if n >= 1000 else str(n)
def redondo(n): return f'{round(n / 1000)}\u00a0mil'
def entre(a, b, velha=False):
    x, y = data(a), data(b)
    if (x.year, x.month) == (y.year, y.month): return f"entre {x.day} e {dext(b, True, velha)}"
    return f'entre {dext(a, x.year != y.year, velha)} e {dext(b, True, velha)}'
def passagem(a, b, velha=False):
    x, y = data(a), data(b)
    if x.month == y.month: return f"de {x.day} para {dext(b, True, velha)}"
    return f'de {dext(a, x.year != y.year, velha)} para {dext(b, True, velha)}'
def semvirg(t): return t.replace('"', '”') if 0 else re.sub(r'"([^"]*)"', r'“\1”', t)

# ---------- manchete de data ----------
def manchete(c):
    """Linhas da manchete no computador e no celular. Data só onde há data; onde só há intervalo, o intervalo."""
    v = V[c]; o = v.get('origem_da_data') or ''
    if c == 'ojogo': return ['sem data'], ['sem data'], T.VAZIO_OJOGO.format(de=VAZIO[0][:4], ate=VAZIO[1][:4])
    if not v.get('dia'): return ['não mudou'], ['não mudou'], ''
    if 'melhor estimativa' not in o:
        d = v['data_para_mostrar']; return [dext(d, True, True)], [dext(d, False, True), f'de {d[:4]}'], v['dia_da_semana']
    a, b = v['intervalo']; x, y = data(a), data(b)
    A, B = dext(a, x.year != y.year, True), dext(b, True, True)
    if (x.year, x.month) == (y.year, y.month): return [entre(a, b, True)], [f'entre {x.day} e {y.day}', f'de {maiusc(MES[y.month-1])}', f'de {y.year}'], 'em poucos dias'
    um = f'entre {A} e {B}'; m = [f'entre {dext(a, False, True)}', *([f'de {x.year}'] if x.year != y.year else []), f'e {dext(b, False, True)}', f'de {y.year}']
    return ([um] if larg(um) < 13 else [f'entre {A}', f'e {B}']), m, 'mudança gradual' if v.get('forma') == 'rampa' else ''
def desce(t): return bool(set(t.lower()) & set('gjpqyç,'))      # há letra que passa da linha de base: é preciso abrir espaço em baixo
def grande(linhas, cls, tag='p'):
    k = max(tinta(x) for x in linhas); d = ' desce' if desce(linhas[-1]) else ''
    return f'<{tag} class="data {cls} v{d}" style="--k:{k:.4f}">' + ''.join(f'<span style="--e:{folgas(x)[0]:.4f}">{e(x)}</span> ' for x in linhas).strip() + f'</{tag}>'

# ---------- palavras em corpo grande ----------
ALVO = 5.2     # largura, em corpos, a que se tenta levar a palavra no computador: decide o eixo de largura da letra
def pedacos(w, i): return w[:i], w[i], w[i+1:]
def palavroes(a, n):
    """Mesma letra, mesmo corpo para os dois lados: a palavra mais comprida ocupa a coluna inteira."""
    v = None
    if n: base = ANTIGA[n.lower()]; base = base[0].upper() + base[1:] if n[0].isupper() else base; i = queda(base)[1]; v = (base, i)
    L = [a] * bool(a) + ([v[0]] if v else [])
    f = lambda w, x: max((larg(t, x) if t == a else sum(larg(p, x) for p in pedacos(*v))) - sum(folgas(t, x)) for t in w)
    maior = max(L, key=lambda t: larg(t, 62)); W = largura_para(maior, ALVO)
    est = lambda t: f'--k:{f(L, 62) + .002:.4f};--kd:{f(L, W) + .002:.4f};--w:{W}%;--e:{folgas(t, 62)[0]:.4f};--ed:{folgas(t, W)[0]:.4f}'; cl = lambda t: ' desce' if desce(t) else ''
    A = f'<p class="palavra{cl(a)}" style="{est(a)}"><span class="p">{e(a)}</span></p>' if a else ''
    if not v: return A, ''
    p, c, r = pedacos(*v); return A, f'<p class="palavra nova{cl(n)}" style="{est(n)}"><span class="so">{e(n)}</span><span aria-hidden="true">{e(p)}<b class="mudo" data-l="{c}"></b>{e(r)}</span></p>'

# ---------- gráficos ----------
def corridas(L):
    """Trechos seguidos com dado: [(início, [valores])]"""
    o = []; u = None
    for i, x in enumerate(L):
        if x is None: u = None; continue
        if u is None: u = [i, []]; o.append(u)
        u[1].append(x)
    return o
def barras(L, alt):
    """Dois caminhos SVG: fundo inteiro (grafia nova) e, por cima, a parte da grafia anterior, de baixo para cima."""
    c = ''; p = ''
    for i, xs in corridas(L):
        c += f'M{i} 0h{len(xs)}v{alt}h-{len(xs)}z'; p += f'M{i} {alt}'; at = None
        for x in xs:
            y = alt - round(alt * x)
            p += (f'V{y}' if y != at else '') + 'h1'; at = y
        p += f'V{alt}z'
    return re.sub(r'(h1)+', lambda m: f'h{len(m[0]) // 2}', c), re.sub(r'(?:h1){2,}', lambda m: f'h{len(m[0]) // 2}', p)
LADO = 60      # no celular, dias de cada lado da data: cada barra fica com 3 px
def janelas(N, Z):
    """Os dias que se veem em cada largura, (primeiro, um depois do último): celular, tablet, computador. Fora disso o desenho é cortado; não há rolagem para os lados."""
    w = min(185, N); i = max(0, min(Z - w // 2, N - w)); return dict(e=(max(0, Z - LADO), min(N, Z + LADO)), m=(i, i + w), g=(0, N))
def recorte(N, Z):
    J = janelas(N, Z); return ';'.join(f'--j{s}:{100 * N / (b - a):.2f}%;--d{s}:-{100 * a / (b - a):.2f}%' for s, (a, b) in J.items() if s != 'g')
def meses_do(de, N, Z):
    """Os meses por extenso em cada largura, só onde o nome cabe inteiro. O primeiro mês, já começado, também leva o nome se tiver espaço."""
    o = ''
    for s, (a, b) in janelas(N, Z).items():
        cabe, borda = dict(e=(22, 6), m=(19, 10), g=(17, 0))[s]; L = [i for i in range(a, b) if data(mais(de, i)).day == 1]; prim = L[0] if L else b
        if prim - a >= cabe + borda: o += f'<span class="{s}" style="left:calc({100 * a / N:.2f}% + {"0px" if s == "g" else "var(--margem)"})">{MES[data(mais(de, a)).month - 1]}</span>'
        o += ''.join(f'<span class="{s}" style="left:{100 * i / N:.2f}%">{MES[data(mais(de, i)).month - 1]}</span>' for i in L if i + cabe <= b)
    return o
def lados(c):
    """[(parte na grafia nova, trechos)] dos noventa dias de antes e dos de depois, pelas contagens de dias.json: veiculos.json traz a parte já arredondada, e arredondar duas vezes erra por um."""
    v = V[c]; d = DI[c]; o = []
    for (p, t), dias in ((v['antes'], [i for i in range(30, 120) if mais(d['de'], i) <= v['vespera']]), (v['depois'], range(120, 211))):
        a, n = sum(d['a'][i] for i in dias), sum(d['n'][i] for i in dias); assert a + n == t and (not t or abs(n / t - p) < .0006), (c, a, n, p, t); o.append((n / t if t else None, t))
    return o
def degrau(c):
    v = V[c]; d = dict(DI[c]); tot = [a + n for a, n in zip(d['a'], d['n'])]; com = [i for i, x in enumerate(tot) if x]
    de, ate = min(com[0], 90), com[-1] + 1      # o desenho vai do primeiro ao último dia medido, com pelo menos um mês antes da data
    d['de'] = mais(d['de'], de); d['a'] = d['a'][de:ate]; d['n'] = d['n'][de:ate]; tot = tot[de:ate]; Z = 120 - de; L = [a / t if t else None for a, t in zip(d['a'], tot)]; N = len(L); cy, pr = barras(L, 100); mx = max(tot)
    vol = ''.join(f'M{i} 0v{round(40 * t / mx, 1):g}h1v-{round(40 * t / mx, 1):g}z' for i, t in enumerate(tot) if t)
    cheio = {s: mil(max(tot[a:b])) for s, (a, b) in janelas(N, Z).items()}; cheio = cheio['g'] if len(set(cheio.values())) == 1 else ''.join(f'<b class="{s}">{x}</b>' for s, x in cheio.items())
    (pa, na), (pd, nd) = lados(c)
    if pa is None or na < 20: tit = f'Depois da data, {pct(pd)} na grafia nova'; tx = f'Nos noventa dias seguintes, {pct(pd)} de {mil(nd)} trechos estão na grafia nova. Dos noventa anteriores, o arquivo guarda ' + (f'só {na} trechos.' if na else 'nenhum trecho.'); tx = tx.replace('o arquivo guarda nenhum', 'o arquivo não guarda nenhum')
    else: tit = f"A grafia nova {'salta' if v.get('forma') == 'corte' else 'sobe'} de {pct(pa)} para {pct(pd)}"; tx = f'Nos noventa dias anteriores, {pct(pa)} de {mil(na)} trechos já estavam na grafia nova. Nos noventa seguintes, {pct(pd)} de {mil(nd)}.'
    if c == 'record': tx += ' ' + v['nota']
    return f'''<figure class="degrau" style="{recorte(N, Z)}" data-z="{Z}" data-de="{d['de']}" data-a="{','.join(map(str, d['a']))}" data-n="{','.join(map(str, d['n']))}">
<figcaption><h3>{tit}</h3><p>{tx}</p></figcaption>
<p class="chave"><span class="k-a">com a consoante</span> <span class="k-n">sem ela</span> <span class="k-v">{T.DEGRAU_CHEIO.format(n=cheio)}</span></p>
<div class="janela"><div class="tela" tabindex="0" role="img" aria-label="{tit}. {T.DEGRAU_ALT.format(antes=Z, depois=N - Z)}">
<svg class="partes" viewBox="0 0 {N} 100" preserveAspectRatio="none" aria-hidden="true"><path class="ci" d="{cy}"/><path class="pr" d="{pr}"/></svg>
<svg class="vol" viewBox="0 0 {N} 40" preserveAspectRatio="none" aria-hidden="true"><path d="{vol}"/></svg>
<i class="fio" style="left:{100 * Z / N:.3f}%"></i><div class="meses" aria-hidden="true"><b style="left:{100 * Z / N:.3f}%">{dcurta(d['dia'])}</b>{meses_do(d['de'], N, Z)}</div></div></div>
<p class="leitura" aria-live="polite">{T.DEGRAU_LEIA}</p></figure>'''

# ---------- seção 2, uma por casa ----------
TIPO = dict(capa='página inicial', secao='página de secção', artigo='artigo')
def meta(x, velha):
    f = f"{x['dia_da_semana']}, {dext(x['data'], True, velha)}, {hora(x['hora'])}"; t = {'capa': 'Página inicial', 'secao': 'Página interna', 'artigo': 'Artigo'}[x['tipo']]
    if x.get('data_declarada') and x['tipo'] == 'artigo' and (data(x['data']) - data(x['data_declarada'])).days > 1: t += f", publicado em {dext(x['data_declarada'], False, velha)}"
    return f'<p class="quando"><time>{f}</time><br>{t}</p><a class="ver" href="{e(x["url"])}">{T.VER}</a>'
def cita(x, est):
    t = x['trecho']; i, n = x['pos'], x['tam']; lim = lambda s: e(s)
    ini = '' if t[0].isupper() or t[0] in '"“«' else '…'; fim = '' if t[-1] in '.?!”"»' else '…'
    s = f'{lim(t[:i])}<mark class="{est}">{lim(t[i:i+n])}</mark>{lim(t[i+n:])}'; s = re.sub(r'&quot;(.*?)&quot;', r'“\1”', s); s = re.sub(r'&#x27;(.*?)&#x27;', r'‘\1’', s)
    return f'<blockquote lang="pt-PT"><p>{ini}{s}{fim}</p></blockquote>'
def certeza(c):
    v = V[c]; q = T.QUEM[c]; o = v.get('origem_da_data') or ''
    if c == 'publico':
        r = RE['publico']; a, n = r['trechos_anterior'], r['trechos_nova']; x = next(y for y in AN[c] if y['data'] == '2009-12-30')
        return T.CERTEZA_PUBLICO.format(dia=dext(x['data'].replace('-', ''), True, True), de=str(r['de'])[:4], ate=MT['ultima'][:4], p=pct(a / (a + n)), t=mil(a + n))
    if c == 'economico': return T.CERTEZA_ECONOMICO.format(prom=next(y['prometida'] for y in AN[c] if y.get('prometida')), fim=max(v['anos']))
    if c == 'ojogo': assert VAZIO[1][:8] == v['ja_nova_em']; return T.CERTEZA_OJOGO.format(de=dext(VAZIO[0], True, True), dia=dext(VAZIO[1], True, True))
    P = entre(v['vespera'], v['dia'], True); I = entre(*v['intervalo'], True)
    if 'anunciada' in o: return T.CERTEZA_ANUNCIADA.format(quem=q, P=P, I=I)
    if 'melhor estimativa' in o:
        s = T.CERTEZA_ESTIMATIVA.format(p=passagem(v['vespera'], v['dia'], True), I=I)
        return s + (T.CERTEZA_FURADA.format(dia=dext(v['anunciada'], True, True)) if v.get('anunciada_compativel') is False else '')
    return T.CERTEZA_MEDIDA.format(P=P, I=I)
def noites(n): return 'meia-noite' if n == 1 else f"{EXT[n] if n < len(EXT) else n} noites"
def prometida(s):
    p = s.split('-'); return dext(''.join(p)) if len(p) == 3 else f'{MES[int(p[1])-1]} de {p[0]}' if len(p) == 2 else p[0]
def origem(x, c):
    o = re.sub(r', \d+/\d+/\d+$', '', x['origem']); art, nome = T.QUEM[c].split(' ', 1); pr = f"{art} {'própria' if art == 'a' else 'próprio'} {nome}"; de = f"d{art} {'própria' if art == 'a' else 'próprio'} {nome}"
    o = o.replace('da própria casa', de).replace('a própria casa', pr).replace('da casa', f'd{art} {nome}').replace('outra casa', 'outro jornal').replace('no próprio sítio', 'no próprio site'); return o.replace('blogue', 'blog')
def anuncios(c, velha=False):
    v = V[c]; L = [x for x in sorted(AN[c], key=lambda x: x['data']) if (c, x['data']) not in T.FORA]
    if not L and c != 'dn': return ''
    o = ''
    for x in L[:3]:
        d = x['data'].replace('-', ''); q = dext(d) if len(d) == 8 else prometida(x['data'])
        if velha: q = re.sub(r'(?<= de )([a-zç]+)(?= de)', lambda m: maiusc(m[1]), q)
        cit = x['citacao'].strip('"'); cit = re.sub(r'"(.*?)"', r'‘\1’', cit)
        o += f'<li><p class="quando">{q}<br>{e(origem(x, c))}</p><blockquote lang="pt-PT"><p>{T.GLOSA.get((c, x["data"]), "“{}”").format(e(cit))}</p></blockquote><a class="ver" href="{e(x["url"])}">{T.VER}</a></li>'
    fecho = ''
    if v.get('dia'):
        pr = next((x for x in reversed(L) if x.get('prometida') and x['prometida'].replace('-', '') != (v.get('anunciada') or '')), None)     # a última promessa
        med = dext(v['data_para_mostrar']) if 'melhor' not in v['origem_da_data'] else entre(*v['intervalo'])
        if v.get('anunciada_compativel'): fecho = T.CONFIRMA
        elif v.get('anunciada_compativel') is False: fecho = T.NAO_CONFIRMA.format(dia=entre(v['vespera'], v['dia']))
        elif pr and v['intervalo'][1] < pr['data'].replace('-', ''): fecho = T.JA_TINHA.format(dia=med)
        elif pr: fecho = T.PROMETEU.format(prom=prometida(pr['prometida']), dia=med)
    k = PR[c].get('cronista'); cr = ''
    if k:
        f = lambda x: re.sub(r'"(.*?)"', r'“\1”', x['trecho']).replace(' - ', ' – ')
        a, n = k['antes'], k['depois']; tit = a['titulo']; w = 'optimista'; assert w in tit and 'otimista.' in n['trecho']
        cr = f'''<div class="cronista"><h3>{T.CRONISTA.format(autor=k['autor'])}</h3>
<div><p class="quando">{dext(a['data'])}</p><blockquote lang="pt-PT"><p class="tit">{e(tit).replace(w, f'<mark class="a">{w}</mark>')}</p><p>{e(f(a))}</p></blockquote><a class="ver" href="{e(a['url'])}">{T.VER}</a></div>
<div><p class="quando">{dext(n['data'])}</p><blockquote lang="pt-PT"><p>{e(f(n)).replace(' otimista.', ' <mark class="n">otimista</mark>.')}</p></blockquote><a class="ver" href="{e(n['url'])}">{T.VER}</a></div></div>'''
    tx = f'<h3>{T.DISSE.format(quem=T.QUEM[c])}</h3>'; vv = ' v' if velha else ''
    if velha: voz(tx); voz(fecho)
    return cr + f'<div class="disse{vv}">{tx}<ul>{o}</ul>' + (f'<p class="fecho">{fecho}</p>' if fecho else '') + '</div>'
LISTA = 'record lusa visao expresso rtp abola dn sicn jn aeiou tvi tsf ojogo cm sol i rr sabado negocios economico publico'.split()
def ano(c):
    v = V[c]
    if c == 'ojogo': x = data(v['ja_nova_em']); return f'<span class="v">{voz(f"antes de {maiusc(MES[x.month-1])} de {x.year}")}</span>'
    return (v.get('data_para_mostrar') or '')[:4] or 'não mudou'
def vizinhos(c):
    i = LISTA.index(c); o = ''
    for r, j in ((T.ANTES_DESTE, i - 1), (T.DEPOIS_DESTE, i + 1)):
        if not 0 <= j < len(LISTA): continue
        fica = lambda x: not V[x].get('dia') and x != 'ojogo'
        if fica(LISTA[j]): r = T.TAMBEM_NAO if fica(c) else T.NAO_MUDOU
        elif LISTA[j] == 'ojogo' and j > i: r = T.SEM_DATA
        elif V[c].get('data_para_mostrar') and V[c]['data_para_mostrar'] == V[LISTA[j]].get('data_para_mostrar'): r = T.MESMO_DIA
        o += f'<a href="#{LISTA[j]}"><span>{r}</span> {e(V[LISTA[j]]["nome"])}</a>'
    return f'<nav class="vizinhos" aria-label="{T.VIZINHOS}">{o}<a href="#jornais"><span>{T.OUTRO}</span> {T.VOLTAR_LISTA}</a></nav><p class="atalho">{T.ATALHO if V[c].get("dia") or c == "ojogo" else voz(T.ATALHO_V)}</p>'
def secao(c):
    v = V[c]; p = PR[c]; D, M, dirt = manchete(c); [voz(x) for x in D + M]; voz(dirt); a, n = p.get('antes'), p.get('depois'); A, N = palavroes(a and a['palavra'], n and n['palavra'])
    h = f'<header class="caderno"><h2 tabindex="-1">{e(v["nome"])}</h2><p>{dirt}</p></header>' + grande(D, 'larga') + grande(M, 'estreita').replace('<p ', '<p aria-hidden="true" ') + f'<p class="certeza v">{voz(certeza(c))}</p>'
    if a: h += f'<article class="lado antes">{A}<div class="prova"><div class="v">{voz(meta(a, True)) and meta(a, True)}</div>{cita(a, "a")}</div></article>'
    prosa = f'<div class="prova prosa"><p class="quando">{T.ESTA_PAGINA}</p><p class="v">{voz(T.PROSA.format(paginas=redondo(MT["paginas"]), trechos=redondo(MT["trechos_anterior"] + MT["trechos_nova"])))}</p></div>'
    h += prosa
    if n:
        rot = noites(p['noites']) if a else T.NOITE_PERDIDA
        h += f'<div class="linha" data-vira><p class="noite">{rot}</p><p class="agora" role="status"></p><div class="chao" aria-hidden="true"></div></div>'
        h += f'<article class="lado depois">{N}<div class="prova"><div>{meta(n, False)}</div>{cita(n, "n")}</div></article>'
        if v.get('dia'): h += degrau(c)
        h += anuncios(c)
    else: h += f'<div class="linha parada"><p class="noite v">{voz(T.SEM_NOITE)}</p><p class="segue v">{voz(T.NAO_MUDA)}</p></div>' + anuncios(c, True)
    return h + vizinhos(c)

# ---------- seção 1 ----------
def abertura():
    W = {}
    for nome, w in (('p', 62), ('m', 76), ('g', 91)):
        k = larg('a', w) + larg('c', w) + larg('ção', w) - sum(folgas('acção', w)); z = largura_para('ação', k, larg=tinta); W[nome] = (k, w, z)
    est = ';'.join(f'--k{n}:{k:.4f};--w{n}:{w}%;--n{n}:{z}%;--e{n}:{folgas("a", w)[0]:.4f};--f{n}:{folgas("a", z)[0]:.4f}' for n, (k, w, z) in W.items())
    ls = ''.join(f'<li><a href="#{c}"{' aria-current="true"' if c == 'dn' else ''}>{e(V[c]["nome"])} <small>{ano(c)}</small></a></li> ' for c in LISTA)
    ds = sorted(V[c]['data_para_mostrar'] for c in LISTA if V[c].get('data_para_mostrar'))
    tx = voz(T.ABERTURA.format(de=ds[0][:4], ate=ds[-1][:4]))
    return est, ls, tx

# ---------- seção 3 ----------
MESES_ = [y * 100 + m for y in range(2008, 2021) for m in range(1, 13)]; MIN = 5
def serie(c, passo):
    d = {x[0]: x for x in ME.get(c, [])}; o = []
    for i in range(0, len(MESES_), passo):
        a = sum(d[m][5] for m in MESES_[i:i+passo] if m in d); n = sum(d[m][6] for m in MESES_[i:i+passo] if m in d); o.append(a / (a + n) if a + n >= MIN else None)
    return o
IMPRENSA = {'jornal', 'suplemento', 'desporto', 'economia', 'rádio e TV', 'revista', 'portal', 'agência', 'África'}
def quando(c):
    v = V[c]; s = v['situacao']
    if c == 'ojogo': d = data(v['ja_nova_em']); return f'antes de {MES[d.month-1][:3]} {d.year}', v['ja_nova_em']
    if s.startswith('nasceu'): return T.NASCEU, str(ME[c][0][0]) + '01'
    if s == 'usa as duas': return s, '99980000'
    if not v.get('dia'): return T.NUNCA, {'economico': '99990', 'jangola': '99991', 'p3': '99992', 'publico': '99993'}.get(c, '99970')
    o = v['origem_da_data']; a, b = map(data, v['intervalo'])
    if o in ('medida',) or o.startswith('anunciada'): return dcurta(v['data_para_mostrar']), v['data_para_mostrar']
    f = lambda x: MES[x.month-1][:3]
    t = f'{f(a)} {a.year}' if (a.year, a.month) == (b.year, b.month) else f'{f(a)}–{f(b)} {a.year}' if a.year == b.year else f'{f(a)} {a.year}–{f(b)} {b.year}'
    return t, v['dia']
PRIMEIRA = 'record'     # a tabela é uma parada só do teclado: começa aqui, e as setas andam dentro dela
def linha(c, mensal):
    q, d = quando(c); mes = (int(d[:4]) - 2008) * 12 + int(d[4:6]) - 1 if d[:2] == '20' else 155
    L = f'<tr data-c="{c}" data-m="{mes}"' + (f' id="{c}"' if c in LISTA else '') + '><th scope="row">' + (f'<a href="#{c}">{e(V[c]["nome"])}</a>' if c in LISTA else e(V[c]['nome'])) + (f'<small>{T.FORA_DO_ACORDO}</small>' if c == 'jangola' else '') + f'</th><td class="q">{q}</td><td class="g" tabindex="{0 if c == PRIMEIRA else -1}" aria-label="{T.LINHA_ALT.format(nome=e(V[c]["nome"]))}">'
    for cl, p in ((('mes', 1), ('tri', 3)) if mensal else (('tri so-tri', 3),)):
        S = serie(c, p); cy, pr = barras(S, 20); L += f'<svg class="{cl}" viewBox="0 0 {len(S)} 20" preserveAspectRatio="none" aria-hidden="true"><path class="ci" d="{cy}"/><path class="pr" d="{pr}"/></svg>'
    return L + '</td></tr>\n'
ROTC = {}
def escada():
    I = sorted((c for c in V if V[c]['tipo'] in IMPRENSA), key=lambda c: (quando(c)[1], V[c]['nome'])); O = sorted((c for c in V if V[c]['tipo'] not in IMPRENSA), key=lambda c: (quando(c)[1], V[c]['nome'])); assert len(I) + len(O) == MT['casas']
    eixo = '<tr class="eixo"><th></th><td></td><td><div>' + ''.join(f'<span style="left:{100*i/13:.3f}%">{2008+i}</span>' for i in range(13)) + '</div></td></tr>'
    tab = lambda L, m, cap: f'<table class="escada"><caption>{cap}</caption><thead>{eixo}</thead><tbody>\n' + ''.join(linha(c, m) for c in L) + '</tbody></table>'
    a = next(x for x in AN['record'] if x.get('prometida')); r = data(V['negocios']['data_para_mostrar']); d = data(a['data'].replace('-', ''))
    tx = T.ESCADA.format(rec=f"{MES[d.month-1]} de {d.year}", neg=dext(V['negocios']['data_para_mostrar']), n=EXT[sum(1 for c in I if '20120101' <= (V[c].get('data_para_mostrar') or '') <= '20120331')])      # pela data mais provável; as casas de que só se sabe o intervalo ficam de fora
    nao = [c for c in O if V[c]['situacao'] == 'manteve']; duas = [c for c in O if V[c]['situacao'] == 'usa as duas']; assert (len(nao), len(duas)) == (1, 1)
    ROTC.update(n=len(O), abre=T.ABRE_CASAS.format(n=len(O)), porque=T.ABRE_CASAS_PORQUE.format(nao=e(V[nao[0]]['nome']), duas=e(V[duas[0]]['nome'])), fecha=T.FECHA_CASAS.format(n=len(O)))
    return tab(I, True, T.CAP_IMPRENSA.format(n=len(I))) + '<!--meio-->' + tab(O, False, T.CAP_OUTRAS.format(n=len(O))), tx, T.REGRA_1931

JANELA = '<span class="so"> (abre em janela nova)</span>'
def fora(h):
    """As ligações para outros sites abrem em janela nova, e quem ouve a página é avisado."""
    return re.sub(r'<a ([^>]*href="https?://[^>]*)>(.*?)</a>', lambda m: m[0] if 'target=' in m[1] else f'<a {m[1]} target="_blank" rel="noopener">{m[2]}{JANELA}</a>', h, flags=re.S)
VAZIOS = [k for k in ('AUTOR', 'ENDERECO_CODIGO', 'ENDERECO_PAGINA') if not getattr(T, k)]
def partilha():
    """Sem o endereço da página não há imagem de partilha: as redes não aceitam endereço incompleto."""
    u = T.ENDERECO_PAGINA.rstrip('/')
    return '' if not u else ''.join(f'\n<meta {a}="{b}" content="{c}">' for a, b, c in (('property', 'og:url', u + '/'), ('property', 'og:image', u + '/partilha.png'), ('property', 'og:image:width', 1200), ('property', 'og:image:height', 630), ('property', 'og:image:alt', T.PARTILHA_ALT), ('name', 'twitter:card', 'summary_large_image'))) + f'\n<link rel="canonical" href="{u}/">'
import html.parser
class Voz(html.parser.HTMLParser):
    """O texto corrido das seções 3 a 10, sem o que pagina.js também não toca: itálico, citação, palavra destacada, nome de casa, palavra em corpo grande."""
    MORTAS = {'meta', 'link', 'br', 'img', 'input', 'path', 'use'}
    def __init__(s): super().__init__(); s.p = []; s.o = []
    def handle_starttag(s, t, a):
        a = dict(a); cl = set((a.get('class') or '').split()); q = t in ('i', 'em', 'mark', 'blockquote', 'script', 'style') or cl & {'nela', 'toques', 'teimosas', 'semjs', 'jogo-semjs'} or a.get('lang') == 'pt-PT' or 'data-c' in a or (s.p and s.p[-1][1])
        if a.get('aria-label') and not q: s.o.append(a['aria-label'])
        if t not in s.MORTAS: s.p.append((t, bool(q)))
    def handle_endtag(s, t):
        while s.p and s.p.pop()[0] != t: pass
    def handle_data(s, d):
        if not (s.p and s.p[-1][1]): s.o.append(d)
def volta(fim, rot):
    """{grafia nova: grafia anterior} para quando a página fica como em 2008 até ao fim. A lista está escrita em textos.py e tem de ser exatamente a das palavras que lá estão."""
    v = Voz(); v.feed(fim); J = [x['pista'] for x in ler('trechos-jogo.json')]; folhas = lambda o: [y for x in (o.values() if isinstance(o, dict) else o) for y in folhas(x)] if isinstance(o, (dict, list, tuple)) else [str(o)]
    tx = ' '.join(v.o + [re.sub(r'<i>.*?</i>|<[^>]+>', ' ', x) for x in folhas(rot)] + J); tx = re.sub(r'“[^”]*”', ' ', tx); usa = collections.Counter(w.lower() for w in re.findall(r'[A-Za-zÀ-ÿ]+', tx) if w.lower() in ANTIGA and w.lower() not in T.VOLTA_FICA.split())
    assert set(usa) == set(T.VOLTA.split()), ('acertar T.VOLTA', 'faltam', sorted(set(usa) - set(T.VOLTA.split())), 'sobram', sorted(set(T.VOLTA.split()) - set(usa)))
    assert not {ANTIGA[w] for w in usa} & BR_GUARDA; return {w: ANTIGA[w] for w in sorted(usa)}, usa

def js(nome, arg, obj): return f'{nome}({json.dumps(arg, ensure_ascii=False)},{json.dumps(obj, ensure_ascii=False, separators=(",", ":"))})\n'
if __name__ == '__main__':
    est, ls, ab = abertura(); S = {c: fora(secao(c)) for c in LISTA}; tab, tesc, r31 = escada(); t1, t2 = tab.split('<!--meio-->')
    pal = dict(sorted(USADAS.items())); caixa = {maiusc(m): m for m in MES}
    ROT = dict(agora=T.AGORA, denovo=T.DE_NOVO, abrir=T.ABRIR,degrau=T.DEGRAU_LEIA, escada=[T.ESCADA_LEIA.format(p=p) for p in ('mês', 'trimestre')], casas=ROTC, nova=JANELA, nunca=T.S10['nunca'], outro=T.S10['outro'], ver=T.VER, min=MIN, uma=T.UMA, pal={k: v for k, v in T.S6.items() if k not in ('titulo', 'texto', 'rotulo', 'lista', 'semjs', 'passou', 'nao')}, jogo={k: v for k, v in T.S8.items() if k not in ('titulo', 'texto', 'semjs', 'abre', 'ano', 'placar')}, **{k: T.S5[k] for k in ('fecha', 'vazio', 'iguais', 'leituras', 'antes', 'depois', 'conta')})
    import secoes; fim = secoes.tudo(); vt, usa = volta(tesc + re.sub(r'<a .*?</a>', ' ', r31) + tab + fim, ROT)
    m = open(f'{P}/montagem/modelo.html', encoding='utf8').read()
    for k, x in dict(TITULO=T.TITULO, DESCRICAO=T.DESCRICAO, PARTILHA=partilha(), ESTILO_ACCAO=est, ABERTURA=ab, LISTA=ls, CONVITE=voz(T.CONVITE), DIA=S['dn'], ESCADA_TITULO=T.ESCADA_TITULO, ESCADA_TEXTO=tesc, REGRA=r31, CHAVE_ESCADA=T.CHAVE_ESCADA.format(min=EXT[MIN]), TABELA1=t1, TABELA2=t2, ESCADA_EPOCA=T.ESCADA_EPOCA.format(de=MESES_[0] // 100, ate=MESES_[-1] // 100), ESCADA_LEIA=ROT['escada'][0], FIM=fim,
                     DADOS=json.dumps(dict(pal=pal, caixa=caixa, volta=vt, rot=ROT), ensure_ascii=False, separators=(',', ':'))).items(): m = m.replace('{{' + k + '}}', x)
    assert '{{' not in m, re.findall(r'\{\{.*?\}\}', m); m = fora(m); tudo_ = m + ''.join(S.values())
    prov = re.findall(r'[Pp]or definir|a definir|[Ll]orem|xxx|\?\?\?|class="falta"|\bTODO\b', tudo_); assert not prov, prov; ordinais = re.findall(r'.{20}1[ºª].{12}', re.sub(r'<blockquote.*?</blockquote>', '', tudo_, flags=re.S)); assert not ordinais, ordinais
    sobra = {os.path.basename(f)[:-3] for f in glob.glob(f'{P}/dados/casas/*.js')} - set(LISTA)
    if sobra: print('AVISO: dados/casas tem arquivos que a montagem já não escreve:', sobra)
    print('index.html', grava('index.html', m)); print('casas', sum(grava(f'dados/casas/{c}.js', js('CASA', c, S[c])) for c in LISTA))
    X = ler('meses-exemplos.json')['casas']; print('exemplos', sum(grava(f'dados/exemplos/{c}.js', js('EXEMPLOS', c, {k: v for k, v in X[c].items() if '200801' <= k <= '202012'})) for c in X))
    print('meses', grava('dados/meses.js', js('MESES', 'todas', {c: [x for x in L if 200801 <= x[0] <= 202012] for c, L in ME.items()})))
    print('palavras que mudam na voz da página:', ', '.join(pal)); print('palavras que voltam atrás onde a meia-noite não chegou:', ', '.join(f'{a} {n}×' if n > 1 else a for a, n in ((vt[w], usa[w]) for w in vt)))
    print('DESLIGADO:', ', '.join(n for n, k in (('Para a sala de aula', T.AULA_LIGADA), ('licença CC BY 4.0', T.LICENCA_LIGADA)) if not k) or 'nada')
    print('CAMPOS VAZIOS (as frases que dependiam deles saíram da página):', ', '.join(VAZIOS) or 'nenhum')
