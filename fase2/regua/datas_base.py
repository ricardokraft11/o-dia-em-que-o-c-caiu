"""Peças comuns da coleta para apertar datas: pedidos por palavra, jornal e trimestre, e a leitura das páginas com as regras de consolida.py.
Os trechos desta coleta servem SÓ para a data da troca. Não entram na contagem dos anos nem nos traços da página."""
import calendar, collections, csv, datetime as D, hashlib, html, json, os, re, sqlite3, sys, urllib.parse
sys.dont_write_bytecode = True
from rede_regua import *
from casas import CASAS
from fila import TERMO
from pares_regua import P
from filtros import fora
ING = {'the','of','and','in','with','for','from','to','is','by','on','at','are','was','his','her','its','after','near','during','amid','visits','s'}; TI = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ]+")
def ingles(t):                  # cópia de consolida.py
    a, r = t.split('«', 1); d = r.split('»', 1)[1] if '»' in r else ''; return any(w.lower() in ING for w in TI.findall(a[-60:])[-3:] + TI.findall(d[:60])[:3])
def dif(a, b):
    try: return (dia(b) - dia(a)).days
    except (ValueError, TypeError): return 10**6
PARD = {p['id']: p for p in P}
# a forma escrita mais comum de cada lado (contada no acervo); a página encontrada é lida inteira, com todas as formas do par
FORMA = {'holanda': ('Holanda', 'Países Baixos'), 'neerlandes': ('holandês', 'neerlandês'), 'kiev': ('Kiev', 'Kyiv'), 'birmania': ('Birmânia', 'Myanmar'), 'deficientes': ('deficientes', 'pessoas com deficiência'),
 'orgulhogay': ('orgulho gay', 'LGBT'), 'transexual': ('transexual', 'transgénero'), 'indios2': ('índios', 'indígenas'), 'ilegais': ('imigrantes ilegais', 'imigrantes indocumentados'), 'funcpublicos': ('funcionários públicos', 'trabalhadores do Estado'),
 'pedofilia': ('pedofilia', 'abuso sexual de menores'), 'animais': ('animais de estimação', 'animais de companhia'), 'daesh': ('Estado Islâmico', 'Daesh'), 'mpox': ('monkeypox', 'mpox'), 'penalty': ('penalty', 'penálti'), 'derbi': ('derby', 'dérbi'),
 'videoarbitro': ('vídeo-árbitro', 'VAR'), 'internet': ('internet', 'internet'), 'drone': ('não tripulado', 'drone'), 'fakenews': ('notícias falsas', 'fake news')}
def pedido(par, casa, lado, de, ate, dedup=-1, extra='', n=100):
    """Texto integral das páginas do jornal que têm a palavra, guardadas entre as duas datas."""
    k = dict(q=f'"{FORMA[par][lado]}"' + (f' {extra}' if extra else ''), siteSearch=','.join(h for h in CASAS[casa][2] if '/' not in h))
    k.update({'from': de, 'to': ate + '235959', 'maxItems': n, 'dedupValue': dedup, 'snippetMaxLength': 0, 'fields': 'title,originalURL,tstamp,snippet'})
    return rede.u_busca(**k)
def janelas(de, ate, n=12):
    """n janelas seguidas do calendário, centradas no meio do intervalo atual: trimestres se ele cabe em três anos, semestres se não cabe."""
    passo = 3 if (dia(ate) - dia(de)).days <= 1096 else 6; c = dia(de) + (dia(ate) - dia(de)) / 2
    k = round((c.year * 12 + c.month - 1 + c.day / 30.4) / passo) - n // 2; o = []
    for i in range(k, k + n):
        y, m = divmod(i * passo, 12); f = m + passo; o.append((f'{y}{m + 1:02d}01', f'{y}{f:02d}{calendar.monthrange(y, f)[1]:02d}'))
    return o
def dia(s): return D.date(int(s[:4]), int(s[4:6]), int(s[6:8]))
# --- leitura das páginas: as mesmas expressões de extrai_regua.py e as mesmas cinco regras de consolida.py ---
TOK = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9]+(?:-[A-Za-zÀ-ÖØ-öø-ÿ0-9]+)*"); TAG = re.compile(r'<[^>]+>'); ESP = re.compile(r'\s+')
MESES = ('janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'); MES3 = {m: i + 1 for i, m in enumerate(MESES)}
D1 = re.compile(r'\b(20[012]\d)-([01]\d)-([0-3]\d)\b'); D2 = re.compile(r'\b([0-3]?\d)[/.-]([01]?\d)[/.-](20[012]\d)\b'); D3 = re.compile(r'\b([0-3]?\d)(?: de)? (' + '|'.join(MESES) + r'),?(?: de)? (20[012]\d)\b', re.I)
def data_de(url, txt, ts):      # cópia de analise/extrai.py
    m = re.search(r'/(20[012]\d)[/-]([01]?\d)[/-]([0-3]?\d)\b', url)
    if m: return '%s%02d%02d' % (m[1], int(m[2]), int(m[3]))
    s = txt[:6000]; c = []
    for m in D1.finditer(s): c.append((m.start(), '%s%s%s' % m.groups()))
    for m in D2.finditer(s): c.append((m.start(), '%s%02d%02d' % (m[3], int(m[2]), int(m[1]))))
    for m in D3.finditer(s): c.append((m.start(), '%s%02d%02d' % (m[3], MES3[m[2].lower()], int(m[1]))))
    c = sorted(x for x in c if '20000101' <= x[1] <= ts[:8] and x[1][4:6] <= '12'); return c[0][1] if c else None
def tipo(u, dias):              # cópia de analise/deriva.py
    p = urllib.parse.urlsplit(u); c = p.path.strip('/').lower()
    if (not c or re.fullmatch(r'(index|default|home|homepage|inicio|main|pt|pt/pages/inicio)(\.\w+)?', c)) and len(p.query) < 25 and not re.search(r'(^|&)\w*id\w*=[\w-]*\d{2,}|(^|&)(action|article|noticia|doc|n)=\d+', p.query): return 'capa'
    return 'secao' if dias >= 8 and not re.search(r'\d{5,}|-\w+-\w+-\w+', c) else 'artigo'
def le(par, urls):
    """Lê as respostas guardadas desses pedidos. Devolve (trechos, páginas): trecho = dict com lado, ts1, ts2, conta, motivo…"""
    X = {}; n = 0
    for u in urls:
        g = do_estudo(u) or rede.guardado(u)
        if not g or g[0] != 200: continue
        j = json.loads(g[1])
        for i in j['response_items']: X.setdefault((i['originalURL'], i['tstamp']), i.get('snippet') or '')
    dias = collections.defaultdict(set); T = {}
    for (u, ts) in X: dias[u].add(ts[:8])
    for (u, ts), s in X.items():
        t = ESP.sub(' ', html.unescape(TAG.sub('', s))).strip(); tp = tipo(u, len(dias[u])); dt = data_de(u, t, ts)
        for lado, r in PARD[par]['rx']:
            for m in r.finditer(t):
                a, b = m.span(); e = TOK.findall(t[max(0, a - 90):a])[-3:]; d = TOK.findall(t[b:b + 90])[:3]; k = (lado, ' '.join(e + ['|'] + d).lower())
                fr = bool((e and e[-1][0].islower()) or (d and d[0][0].islower())); tr = t[max(0, a - 110):a] + '«' + m[0] + '»' + t[b:b + 110]; o = T.get(k)
                if o is None: T[k] = o = dict(lado=lado, forma=m[0], ts1=ts, ts2=ts, vezes=0, urls=set(), url=u, tipo=tp, data=dt, frase=fr, trecho=tr, capa=False)
                elif ts < o['ts1']: o.update(forma=m[0], ts1=ts, url=u, tipo=tp, data=dt, frase=fr, trecho=tr)
                o['ts2'] = max(o['ts2'], ts); o['vezes'] += 1; o['urls'].add(u); o['capa'] = o['capa'] or tp != 'artigo'
    for o in T.values():
        fixo = dif(o['ts1'], o['ts2']) > 45 and (o['capa'] or len(o['urls']) >= 3); datado = o['tipo'] != 'artigo' or (o['data'] is not None and 0 <= dif(o['data'], o['ts1']) <= 30)
        o['motivo'] = 'menu' if not o['frase'] else 'inglês' if ingles(o['trecho']) else 'fixo' if fixo else 'sem data' if not datado else 'regra' if fora(par, o['lado'], o['forma'], o['trecho']) else ''
        o['conta'] = not o['motivo']
    return list(T.values()), len(X)
