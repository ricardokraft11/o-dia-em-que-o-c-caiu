#!/usr/bin/env python3
"""Lê o texto já guardado pelo estudo (só leitura) e tira cada ocorrência das formas de pares_regua.py.
Trecho = 3 palavras antes + forma + 3 depois, por casa: conta uma vez, com a primeira e a última captura (a regra do estudo).
Só aplica as expressões à volta (±80 letras) de onde a raiz aparece; `lento` passa-as pela página toda e serve para conferir.
uso: extrai_regua.py parte N [pares|-] [de_quantas] [lento]   -> dados/bruto/parte_<parte>.sqlite"""
import collections, hashlib, html, json, os, re, sqlite3, sys, time, zlib
from compression import zstd
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(AQUI))
from pares_regua import P
parte, N = int(sys.argv[1]), int(sys.argv[2]); t0 = time.time()
so = set(sys.argv[3].split(',')) if len(sys.argv) > 3 and sys.argv[3] != '-' else None
from pares_regua import SEGUNDA
SUF = '' if not so else '_b' if so == set(SEGUNDA) else '_c'
amostra = int(sys.argv[4]) if len(sys.argv) > 4 else 1; lento = len(sys.argv) > 5
PP = [p for p in P if not so or p['id'] in so]
TOK = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9]+(?:-[A-Za-zÀ-ÖØ-öø-ÿ0-9]+)*"); TAG = re.compile(r'<[^>]+>'); ESP = re.compile(r'\s+')
def abre(b): return zstd.decompress(b, options={zstd.DecompressionParameter.window_log_max: 27}) if b[:4] == b'\x28\xb5\x2f\xfd' else zlib.decompress(b)
D = sqlite3.connect(f'file:{RAIZ}/dados/bruto/deriva.sqlite?mode=ro', uri=True)
pg = collections.defaultdict(dict)
for casa, url, ts, tipo, data, resp in D.execute('SELECT casa,url,ts,tipo,data,resp FROM pg'):
    if resp % N == parte and (resp // N) % amostra == 0: pg[resp][url, ts] = (casa, tipo, data)
S = sqlite3.connect(f'file:{RAIZ}/dados/bruto/respostas.sqlite?mode=ro', uri=True)
def janelas(low, st, n):
    """Pedaços do texto (±80 letras) onde aparece alguma raiz, já fundidos."""
    c = []
    for s in st:
        i = low.find(s)
        while i >= 0: c.append((max(0, i - 80), min(n, i + 80 + len(s)))); i = low.find(s, i + len(s))
    c.sort(); o = []
    for a, b in c:
        if o and a <= o[-1][1]: o[-1][1] = max(b, o[-1][1])
        else: o.append([a, b])
    return o
T = {}; H = []; npag = 0
stems = [(p['id'], [x.encode('latin-1') for x in p['stem']], p['rx']) for p in PP]
for rid in sorted(pg):
    j = json.loads(abre(S.execute('SELECT corpo FROM resp WHERE rowid=?', (rid,)).fetchone()[0])); vis = pg[rid]
    for i in j['response_items']:
        k = (i['originalURL'], i['tstamp'])
        if k not in vis or not i.get('snippet'): continue
        casa, tipo, data = vis.pop(k); url, ts = k; npag += 1
        t = ESP.sub(' ', html.unescape(TAG.sub('', i['snippet']))).strip(); low = t.lower(); lat = low.encode('latin-1', 'replace')      # um byte por letra: mesmas posições, busca muito mais rápida
        for pid, st, rx in stems:
            jan = janelas(lat, st, len(t))
            if not jan: continue
            if lento or len(low) != len(t): jan = [(0, len(t))]
            c = {}
            for lado, r in rx:
                for m in (m for x, y in jan for m in r.finditer(t, x, y)):
                    a, b = m.span(); e = TOK.findall(t[max(0, a - 90):a])[-3:]; d = TOK.findall(t[b:b + 90])[:3]
                    frase = bool((e and e[-1][0].islower()) or (d and d[0][0].islower()))
                    x = c.setdefault(lado, [0, 0]); x[0] += 1; x[1] += frase
                    h = int.from_bytes(hashlib.blake2b(' '.join(e + ['|'] + d).lower().encode(), digest_size=7).digest(), 'big')
                    q = (casa, pid, lado, h); o = T.get(q)
                    if o is None: T[q] = [m[0], ts, ts, 1, {url}, url, tipo, data, int(frase), t[max(0, a - 110):a] + '«' + m[0] + '»' + t[b:b + 110], {tipo}]
                    else:
                        o[3] += 1; o[10].add(tipo)
                        if len(o[4]) < 6: o[4].add(url)
                        if ts > o[2]: o[2] = ts
                        if ts < o[1]: o[1] = ts; o[5] = url; o[6] = tipo; o[7] = data; o[8] = int(frase); o[9] = t[max(0, a - 110):a] + '«' + m[0] + '»' + t[b:b + 110]; o[0] = m[0]
            if c: g = lambda l: c.get(l, (0, 0)); H.append((casa, url, ts, tipo, data, pid, *g('a'), *g('b'), *g('c')))
F = f'{AQUI}/dados/bruto/' + (f'amostra_{"lento" if lento else "rapido"}.sqlite' if amostra > 1 else f'parte_{parte}{SUF}.sqlite')
if os.path.exists(F): os.remove(F)
O = sqlite3.connect(F); O.execute('PRAGMA journal_mode=OFF')
O.execute('CREATE TABLE t(casa TEXT,par TEXT,lado TEXT,h INT,forma TEXT,ts1 TEXT,ts2 TEXT,vezes INT,nurl INT,url TEXT,tipo TEXT,data TEXT,frase INT,trecho TEXT,capa INT)')
O.execute('CREATE TABLE p(casa TEXT,url TEXT,ts TEXT,tipo TEXT,data TEXT,par TEXT,a INT,af INT,b INT,bf INT,c INT,cf INT)')
O.executemany('INSERT INTO t VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)', ((*q, o[0], o[1], o[2], o[3], len(o[4]), o[5], o[6], o[7], o[8], o[9], int('capa' in o[10] or 'secao' in o[10])) for q, o in T.items()))
O.executemany('INSERT INTO p VALUES(?,?,?,?,?,?,?,?,?,?,?,?)', H); O.commit(); O.close()
print('parte', parte, 'páginas', npag, 'trechos', len(T), '%.0fs' % (time.time() - t0))
