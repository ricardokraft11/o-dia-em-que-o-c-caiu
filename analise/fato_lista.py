#!/usr/bin/env python3
"""Lista, para leitura, os «fato(s)» que o classificador não decide como roupa. Decisões em dados/tabelas/fato_lidos.csv (casa,h,sentido)."""
from curiosidades import *
p = f'{R}/dados/tabelas/fato_lidos.csv'
def lidos(): return {(r['casa'], int(r['h'])): r['sentido'] for r in csv.DictReader(open(p, encoding='utf8'))} if os.path.exists(p) else {}
def pend():
    ja = lidos(); o = []
    for casa, h, f, ts, u, tp, dt, tr in DV.execute("SELECT casa,h,forma,ts1,url,tipo,data,trecho FROM oc WHERE classe='facto' AND est='n' AND fixo=0 ORDER BY casa,ts1,h"):
        k = fase(casa, ts) or ('nunca' if casa in ('publico', 'economico') else None)
        if k and (casa, h) not in ja and sentido(tr.replace('«', '').replace('»', '')) != 'roupa': o.append((k, casa, h, ts, tr, u, f))
    return o
def marca(d):
    """d: {(casa,h): sentido}"""
    j = lidos(); j.update(d)
    with open(p + '.tmp', 'w', newline='', encoding='utf8') as f: w = csv.writer(f); w.writerow(['casa', 'h', 'sentido']); w.writerows((c, h, s) for (c, h), s in sorted(j.items())); f.flush(); os.fsync(f.fileno())
    os.replace(p + '.tmp', p)
if __name__ == '__main__':
    L = pend(); print(len(L), collections.Counter(x[0] for x in L)); a, b = (int(x) for x in sys.argv[1:3])
    for i, (k, c, h, ts, tr, u, f) in enumerate(L[a:b], a): print(i, k[0], c[:5], ts[2:6], tr.split('«')[0][-42:] + '«' + f + '»' + tr.split('»')[1][:40])
def resumo():
    """Contagem final: classificados um a um + 'roupa' decidida pelo classificador."""
    J = lidos(); X = collections.defaultdict(collections.Counter)
    for casa, h, est, ts, tr in DV.execute("SELECT casa,h,est,ts1,trecho FROM oc WHERE classe='facto' AND fixo=0"):
        k = fase(casa, ts) or ('nunca' if casa in ('publico', 'economico') else None)
        if k: X[k]['facto' if est == 'a' else 'fato: ' + J.get((casa, h), 'roupa')] += 1
    for k, c in X.items(): e = c['fato: facto']; print(k, dict(c), '| «fato» por «facto»: %d de %d = %.2f%%' % (e, e + c['facto'], 100 * e / (e + c['facto'])))
if __name__ == '__main__': resumo()
