#!/usr/bin/env python3
"""Lê as respostas guardadas e constrói a base de ocorrências (dados/bruto/base.sqlite). Incremental.
paginas: uma linha por captura (endereço+data). ctx: uma linha por TRECHO distinto (3 palavras antes + forma + 3 depois,
com a grafia normalizada), com a primeira e a última captura em que apareceu: manchete repetida em 30 dias conta uma vez."""
import array, collections, hashlib, html, json, os, re, sqlite3, sys, time, urllib.parse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'coleta'))
import rede; from casas import CASAS, casa_certa; from lexico import *
B = sqlite3.connect(f'{R}/dados/bruto/base.sqlite', timeout=60)
B.executescript('''PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL;
CREATE TABLE IF NOT EXISTS feito(url TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS paginas(id INTEGER PRIMARY KEY, casa TEXT, url TEXT, ts TEXT, titulo TEXT, digest TEXT, colecao TEXT, npal INTEGER, a INTEGER, n INTEGER, ha INTEGER, hn INTEGER, ma INTEGER, mn INTEGER, data TEXT, resp INTEGER, oa BLOB, on_ BLOB, UNIQUE(url, ts));
CREATE TABLE IF NOT EXISTS ctx(casa TEXT, h INTEGER, est TEXT, classe TEXT, chave TEXT, forma TEXT, ts1 TEXT, ts2 TEXT, vezes INTEGER, url1 TEXT, url2 TEXT, trecho TEXT, data TEXT, PRIMARY KEY(casa, h, est)) WITHOUT ROWID;''')
HOST = {}
for k, (_, _, hs) in CASAS.items():
    for h in hs: HOST.setdefault(h.split('/')[0], k)
def casa_de(u):
    h = urllib.parse.urlsplit(u).netloc.split(':')[0].lower(); h = h[4:] if h.startswith('www.') else h
    while h:
        if h in HOST: return HOST[h]
        h = h.partition('.')[2]
MES3 = {m: i + 1 for i, m in enumerate(MESES)}
D1 = re.compile(r'\b(20[012]\d)-([01]\d)-([0-3]\d)\b'); D2 = re.compile(r'\b([0-3]?\d)[/.-]([01]?\d)[/.-](20[012]\d)\b')
D3 = re.compile(r'\b([0-3]?\d)(?: de)? (' + '|'.join(MESES) + r'),?(?: de)? (20[012]\d)\b', re.I)
def data_de(url, txt, ts):
    """Data de publicação declarada: no endereço ou, senão, a primeira data completa do texto que não seja futura."""
    m = re.search(r'/(20[012]\d)[/-]([01]?\d)[/-]([0-3]?\d)\b', url)
    if m: return '%s%02d%02d' % (m[1], int(m[2]), int(m[3]))
    s = txt[:6000]; c = []
    for m in D1.finditer(s): c.append((m.start(), '%s%s%s' % m.groups()))
    for m in D2.finditer(s): c.append((m.start(), '%s%02d%02d' % (m[3], int(m[2]), int(m[1]))))
    for m in D3.finditer(s): c.append((m.start(), '%s%02d%02d' % (m[3], MES3[m[2].lower()], int(m[1]))))
    c = sorted(x for x in c if '20000101' <= x[1] <= ts[:8] and x[1][4:6] <= '12')
    return c[0][1] if c else None
def limpa(s): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()
def le_pagina(casa, u, ts, tit, dg, col, txt, resp=None):
    certa = casa_certa(casa, u, ts, tit); casa = certa or casa      # endereço que nessa altura mostrava outro sítio (casas.EXCECOES)
    tk = TOK.findall(txt); lo = [t.lower() for t in tk]; N = len(lo)
    cont = collections.Counter(); oc = []
    norm = [NOV.get(t) or DUP_N.get(t) or FACTO_N.get(t) or HIPER_N.get(t) or t for t in lo]
    for i, t in enumerate(lo):
        f = forma(t); est = None
        if f: classe, ch, est = f
        elif t in MES3 and i and i + 1 < N and lo[i-1] == 'de' and (lo[i+1] == 'de' or i + 1 < N):
            classe, ch, est = 'mes', t.capitalize(), ('a' if tk[i][0].isupper() else 'n')
            if tk[i].isupper(): continue
        elif t in HIFEN: classe, ch, est = 'hifen', t, 'a'
        elif t in ('fim', 'dia', 'hão', 'há', 'fins') and i + 2 < N:
            j = ' '.join(lo[i:i+3]); k = {v: q for q, v in HIFEN.items()}.get(j)
            if not k: k = {'há de': 'há-de', 'hão de': 'hão-de'}.get(' '.join(lo[i:i+2]))
            if not k: continue
            classe, ch, est = 'hifen', k, 'n'
        else: continue
        viz = set(lo[max(0, i-2):i] + lo[i+1:i+3])
        if classe == 'consoante' and (viz & ESTR - {'en','du','la','un'} or (lo[i], lo[i+1] if i+1 < N else '') in VIZ_NOME): classe = 'estrang'
        c3 = norm[max(0, i-3):i+4]
        h = int.from_bytes(hashlib.blake2b((' '.join(c3) + '|' + ch).encode(), digest_size=7).digest(), 'big')
        oc.append((h, est, classe, ch, tk[i], ' '.join(tk[max(0, i-7):i]) + ' «' + tk[i] + '» ' + ' '.join(tk[i+1:i+8])))
        g = {'consoante': 'c', 'hifen': 'h', 'mes': 'm'}.get(classe)
        if g: cont[g + est] += 1
    if certa is None: oc = []; cont.clear()      # a página entra no total de páginas lidas; as palavras não contam
    dt = data_de(u, txt, ts)
    r = B.execute('INSERT OR IGNORE INTO paginas(casa,url,ts,titulo,digest,colecao,npal,a,n,ha,hn,ma,mn,data,resp,oa,on_) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
        (casa, u, ts, tit[:200], dg, col, N, cont['ca'], cont['cn'], cont['ha'], cont['hn'], cont['ma'], cont['mn'], dt, resp, *[array.array('q', [o[0] for o in oc if o[1] == e and o[2] == 'consoante']).tobytes() for e in 'an']))
    if not r.rowcount: return 0
    B.executemany('''INSERT INTO ctx VALUES(?,?,?,?,?,?,?,?,1,?,?,?,?) ON CONFLICT(casa,h,est) DO UPDATE SET vezes=vezes+1,
        url1=CASE WHEN excluded.ts1<ts1 THEN excluded.url1 ELSE url1 END, trecho=CASE WHEN excluded.ts1<ts1 THEN excluded.trecho ELSE trecho END, data=CASE WHEN excluded.ts1<ts1 THEN excluded.data ELSE data END, ts1=min(ts1,excluded.ts1),
        url2=CASE WHEN excluded.ts2>ts2 THEN excluded.url2 ELSE url2 END, ts2=max(ts2,excluded.ts2)''',
        [(casa, h, est, cl, ch, fo, ts, ts, u, u, tr, dt) for h, est, cl, ch, fo, tr in oc])
    return 1
if __name__ == '__main__':
    t0 = time.time(); lim = float(sys.argv[1]) if len(sys.argv) > 1 else 1e9; np = nr = 0
    ja = {r[0] for r in B.execute('SELECT url FROM feito')}
    for u, rid in rede.C.execute("SELECT url, rowid FROM resp WHERE estado=200 AND url LIKE '%snippetMaxLength=0%' ORDER BY quando").fetchall():
        if u in ja: continue
        try: it = json.loads(rede.guardado(u)[1])['response_items']
        except Exception as e: print('json ruim', u[:120], repr(e)[:60]); it = []
        for i in it:
            c = casa_de(i['originalURL'])
            if c and i.get('snippet'): np += le_pagina(c, i['originalURL'], i['tstamp'], i.get('title') or '', i.get('digest') or '', i.get('collection') or '', limpa(i['snippet']), rid)
        B.execute('INSERT OR IGNORE INTO feito VALUES(?)', (u,)); B.commit(); nr += 1
        if time.time() - t0 > lim: break
    print('respostas', nr, 'páginas novas', np, '%.0fs' % (time.time() - t0), 'total páginas', B.execute('SELECT count(*) FROM paginas').fetchone()[0], 'trechos', B.execute('SELECT count(*) FROM ctx').fetchone()[0])
