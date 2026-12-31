#!/usr/bin/env python3
"""Camada derivada: para cada trecho distinto, decide se é texto FIXO (menu, rodapé, formulário) ou texto do dia e o tipo de página.
Grava dados/bruto/deriva.sqlite (tabela oc). Refaz tudo do zero em ~1 minuto."""
import array, collections, datetime, os, re, sqlite3, sys, time, urllib.parse
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
t0 = time.time()
B = sqlite3.connect(f'file:{R}/dados/bruto/base.sqlite?mode=ro', uri=True, timeout=120)
S = f'{R}/dados/bruto/deriva.sqlite'
for x in (S + '.tmp', S + '.tmp-journal'):
    if os.path.exists(x): os.remove(x)
O = sqlite3.connect(S + '.tmp'); O.execute('PRAGMA journal_mode=OFF'); O.execute('PRAGMA synchronous=OFF')
O.execute('CREATE TABLE pg(casa TEXT, url TEXT, ts TEXT, tipo TEXT, npal INT, a INT, n INT, af INT, nf INT, ha INT, hn INT, ma INT, mn INT, data TEXT, resp INT, titulo TEXT, colecao TEXT)')
ROTULO = re.compile(r'(?i)[úu]ltima\W+ac?tualiza[cç]')      # «Última atualização 14h32»: rótulo do sistema de publicação, muda de contexto a cada captura
O.execute('CREATE TABLE oc(h INT, casa TEXT, est TEXT, classe TEXT, chave TEXT, forma TEXT, ts1 TEXT, ts2 TEXT, vezes INT, url TEXT, tipo TEXT, secao TEXT, fixo INT, data TEXT, trecho TEXT)')
# tipo de página: capa = raiz do sítio ou endereço curto visto em muitos dias; artigo = o resto
dias = dict(B.execute('SELECT url, count(DISTINCT substr(ts,1,8)) FROM paginas GROUP BY url'))
OPI = re.compile(r'opini|blog|cronic|colun|editorial|coment|carta|convidad|forum', re.I)
def tipo(u):
    p = urllib.parse.urlsplit(u); c = p.path.strip('/').lower()
    if (not c or re.fullmatch(r'(index|default|home|homepage|inicio|main|pt|pt/pages/inicio)(\.\w+)?', c)) and len(p.query) < 25 and not re.search(r'(^|&)\w*id\w*=[\w-]*\d{2,}|(^|&)(action|article|noticia|doc|n)=\d+', p.query): return 'capa'      # «?idc=9&idi=8752» é documento, não página inicial
    if dias.get(u, 0) >= 8 and not re.search(r'\d{5,}|-\w+-\w+-\w+', c): return 'secao'
    return 'artigo'
def dok(d):
    """Data declarada só vale se existir no calendário."""
    try: datetime.date(int(d[:4]), int(d[4:6]), int(d[6:8])); return d
    except Exception: return None
def marca(cl, f, tr):
    """Nomes de publicações e programas que conservam a consoante: revista Activa, concurso Factor X. Ficam fora da medida."""
    if cl == 'consoante' and ((f in ('Activa', 'ACTIVA')) or (f.lower() == 'factor' and re.search(r'» [Xx]\b', tr))): return 'marca'
    return cl
def meio(tr):
    a, f, d = re.split('[«»]', tr)[:3]; return a.split()[-3:], f.lower(), d.split()[:3]
for (casa,) in B.execute('SELECT DISTINCT casa FROM paginas').fetchall():
    L = B.execute('SELECT est,classe,chave,forma,ts1,ts2,vezes,url1,data,trecho,h FROM ctx WHERE casa=?', (casa,)).fetchall()
    dl = collections.Counter(); dr = collections.Counter(); M = []
    for x in L:
        try: a, f, d = meio(x[9])
        except Exception: a, f, d = [], x[3].lower(), []
        l = (' '.join(a[-2:]).lower(), f) if len(a) >= 2 else None; r = (f, ' '.join(d[:2]).lower()) if len(d) >= 2 else None
        l3 = (' '.join(a).lower(), f) if len(a) == 3 else None; r3 = (f, ' '.join(d).lower()) if len(d) == 3 else None
        M.append((l3, r3)); dl[l3] += 1; dr[r3] += 1
    out = []; fx = set()
    for x, (l, r) in zip(L, M):
        d1, d2 = x[4][:8], x[5][:8]
        dur = (int(d2[:4]) - int(d1[:4])) * 365 + (int(d2[4:6]) - int(d1[4:6])) * 30 + int(d2[6:]) - int(d1[6:])
        fixo = int(dur > 45 or (l and dl[l] >= 6) or (r and dr[r] >= 6) or bool(ROTULO.search(x[9])))
        if fixo: fx.add((x[10], x[0]))
        u = x[7]; out.append((x[10], casa, x[0], marca(x[1], x[3], x[9]), x[2], x[3], x[4], x[5], x[6], u, tipo(u), 'opiniao' if OPI.search(u) else '', fixo, dok(x[8]), x[9]))
    O.executemany('INSERT INTO oc VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)', out)
    # páginas: ocorrências de texto do dia (a, n) e de texto fixo (af, nf)
    def par():
        for u, ts, np, ha, hn, ma, mn, dt, rs, ti, co, oa, on in B.execute('SELECT url,ts,npal,ha,hn,ma,mn,data,resp,titulo,colecao,oa,on_ FROM paginas WHERE casa=?', (casa,)):
            A = array.array('q', oa); N = array.array('q', on); af = sum((h, 'a') in fx for h in A); nf = sum((h, 'n') in fx for h in N)
            yield casa, u, ts, tipo(u), np, len(A) - af, len(N) - nf, af, nf, ha, hn, ma, mn, dok(dt), rs, ti, co
    O.executemany('INSERT INTO pg VALUES(' + ','.join('?' * 17) + ')', par())
O.execute('CREATE INDEX i4 ON pg(ts,url)'); O.execute('CREATE INDEX i3 ON pg(casa,ts)'); O.execute('CREATE INDEX i1 ON oc(casa,classe,ts1)'); O.execute('CREATE INDEX i2 ON oc(classe,chave)'); O.commit(); O.close(); os.replace(S + '.tmp', S)
if __name__ == '__main__':
    D = sqlite3.connect(S)
    for r in D.execute("SELECT casa,count(*),sum(fixo),sum(tipo='capa'),sum(tipo='secao'),sum(tipo='artigo') FROM oc WHERE classe='consoante' GROUP BY 1"): print(*r)
    print('fixo mais comuns', D.execute("SELECT casa,forma,count(*) c FROM oc WHERE fixo AND classe='consoante' GROUP BY 1,2 ORDER BY c DESC LIMIT 25").fetchall())
    print('%.0fs' % (time.time() - t0))
