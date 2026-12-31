#!/usr/bin/env python3
"""Passagem à parte para «Egipto/Egito» (nome próprio, fora das listas de palavras comuns). Mesma regra de trecho distinto das outras palavras.
Saída: dados/bruto/egipto.sqlite, tabela oc com as mesmas colunas de deriva.oc. Incremental por resposta."""
from comum import *; import hashlib
P = f'{R}/dados/bruto/egipto.sqlite'; E = sqlite3.connect(P, timeout=60); E.executescript('CREATE TABLE IF NOT EXISTS feito(rid INTEGER PRIMARY KEY); CREATE TABLE IF NOT EXISTS oc(casa TEXT, h INT, est TEXT, forma TEXT, ts1 TEXT, url TEXT, tipo TEXT, data TEXT, trecho TEXT, PRIMARY KEY(casa,h,est));')
RX = re.compile(r'\b(Egipto|Egito|EGIPTO|EGITO)\b'); lim = float(sys.argv[1]) if len(sys.argv) > 1 else 50; import time; t0 = time.time(); ja = {r[0] for r in E.execute('SELECT rid FROM feito')}; n = 0
for (rid,) in DV.execute('SELECT DISTINCT resp FROM pg ORDER BY resp').fetchall():
    if rid in ja: continue
    try: c = rede.abre(rede.C.execute('SELECT corpo FROM resp WHERE rowid=?', (rid,)).fetchone()[0])
    except Exception: continue
    s = c if isinstance(c, str) else c.decode('utf8', 'replace')
    if re.search(r'(?i)egip?to', s):
        pg = {(u, ts): (casa, tp, dt) for casa, u, ts, tp, dt in DV.execute('SELECT casa,url,ts,tipo,data FROM pg WHERE resp=?', (rid,))} if False else None
        for i in json.loads(s)['response_items']:
            if not i.get('snippet') or not RX.search(i['snippet']): continue
            r = DV.execute('SELECT casa,tipo,data FROM pg WHERE ts=? AND url=? AND casa IN (SELECT DISTINCT casa FROM pg)', (i['tstamp'], i['originalURL'])).fetchone()
            if not r: continue
            t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', i['snippet'])))
            for m in RX.finditer(t):
                a = TOK.findall(t[max(0, m.start() - 60):m.start()])[-3:]; d = TOK.findall(t[m.end():m.end() + 60])[:3]
                h = int.from_bytes(hashlib.blake2b(' '.join(NOV.get(x.lower(), x.lower()) for x in a + ['egipto'] + d).encode(), digest_size=7).digest(), 'big')
                E.execute('INSERT INTO oc VALUES(?,?,?,?,?,?,?,?,?) ON CONFLICT(casa,h,est) DO UPDATE SET url=CASE WHEN excluded.ts1<ts1 THEN excluded.url ELSE url END, ts1=min(ts1,excluded.ts1)', (r[0], h, 'a' if 'p' in m[0].lower() else 'n', m[0], i['tstamp'], i['originalURL'], r[1], r[2], ' '.join(a) + ' «' + m[0] + '» ' + ' '.join(d)))
    E.execute('INSERT INTO feito VALUES(?)', (rid,)); E.commit(); n += 1
    if time.time() - t0 > lim: break
print('respostas', n, 'de', len(ja) + n, 'trechos', E.execute('SELECT est,count(*) FROM oc GROUP BY 1').fetchall())
