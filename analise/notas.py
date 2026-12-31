#!/usr/bin/env python3
"""Notas de rodapé ortográficas: «Este texto foi escrito ao abrigo do Acordo» e «O autor escreve segundo a antiga ortografia». Uma linha por nota distinta (casa + 60 caracteres antes) por página.
Saída: dados/bruto/notas.sqlite (n: casa, tipo, ts, url, trecho)."""
from comum import *; import time
P = f'{R}/dados/bruto/notas.sqlite'; E = sqlite3.connect(P, timeout=60); E.executescript('CREATE TABLE IF NOT EXISTS feito(rid INTEGER PRIMARY KEY); CREATE TABLE IF NOT EXISTS n(casa TEXT, tipo TEXT, ts TEXT, url TEXT, nota TEXT, trecho TEXT, PRIMARY KEY(casa,tipo,url,nota));')
AO = r'(?:novo |chamado |dito )?(?:acordo ortogr[aá]fico|AO ?90|AO\b)'
NOVA = re.compile(r'(?:texto|artigo|cr[oó]nica|coluna|autor[a]?|escrit[oa]|redigid[oa])[^.;*]{0,40}(?:ao abrigo|segundo|de acordo com|conforme|seguindo|respeita|segue|obedece|nos termos)[^.;*]{0,30}' + AO, re.I)
VELHA = re.compile(r'(?:n[aã]o (?:segue|respeita|adop?ta|obedece|cumpre|foi escrit[oa]|escreve|aplica|utiliza)[^.;*]{0,60}(?:' + AO + r')|(?:escrev|escrit[oa]|redigid[oa]|mant[eé]m|respeita|segue|utiliza)[^.;*]{0,45}(?:antig[ao]|anterior|velh[ao]|pr[eé]-acordo|desacordo)[^.;*]{0,25}(?:ortogr|grafia|acordo))', re.I)
if __name__ == '__main__':
    lim = float(sys.argv[1]) if len(sys.argv) > 1 else 50; t0 = time.time(); ja = {r[0] for r in E.execute('SELECT rid FROM feito')}; k = 0
    for (rid,) in DV.execute('SELECT DISTINCT resp FROM pg ORDER BY resp').fetchall():
        if rid in ja: continue
        s = rede.abre(rede.C.execute('SELECT corpo FROM resp WHERE rowid=?', (rid,)).fetchone()[0]); s = s if isinstance(s, str) else s.decode('utf8', 'replace')
        if re.search(r'(?i)ortogr|grafia', s):
            for i in json.loads(s)['response_items']:
                sn = i.get('snippet') or ''
                if not re.search(r'(?i)ortogr|grafia|AO ?90', sn): continue
                t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', sn))); r = None
                for tp, X in (('velha', VELHA), ('nova', NOVA)):
                    for m in X.finditer(t):
                        r = r or DV.execute('SELECT casa FROM pg WHERE ts=? AND url=?', (i['tstamp'], i['originalURL'])).fetchone()
                        if r: E.execute('INSERT OR IGNORE INTO n VALUES(?,?,?,?,?,?)', (r[0], tp, i['tstamp'], i['originalURL'], m[0][:90], t[max(0, m.start() - 110):m.end() + 60]))
        E.execute('INSERT INTO feito VALUES(?)', (rid,)); E.commit(); k += 1
        if time.time() - t0 > lim: break
    print('respostas', k, 'de', len(ja) + k, E.execute('SELECT tipo,count(*) FROM n GROUP BY 1').fetchall())
