"""O antes e o depois de cada par escolhido, contados de quatro maneiras: trechos; páginas (cada endereço conta uma vez por forma); média simples dos jornais;
e só os jornais com 5 ou mais trechos nos dois períodos (painel fixo). Intervalo de 95% por reamostragem dos dias de captura. Saída: dados/robustez.csv"""
from base_regua import *
PER = {'holanda':('2015','2018','2021','2024'),'neerlandes':('2015','2019','2022','2024'),'kiev':('2014','2021','2022','2024'),'birmania':('2007','2011','2018','2023'),'deficientes':('2010','2013','2019','2024'),'orgulhogay':('2010','2013','2020','2024'),'transexual':('2010','2013','2020','2024'),'indios2':('2010','2013','2020','2024'),'ilegais':('2010','2013','2020','2024'),'semabrigo':('2010','2018','2021','2024'),'funcpublicos':('2010','2013','2020','2024'),'colaboradores':('2010','2013','2020','2024'),'pedofilia':('2006','2010','2020','2024'),'animais':('2010','2014','2018','2024'),'crise_clima':('2010','2018','2019','2024'),'incendios':('2010','2017','2018','2024'),'daesh':('2014','2014','2016','2017'),'mpox':('2022','2022','2023','2024'),'eutanasia':('2010','2017','2018','2024'),'penalty':('2006','2012','2018','2024'),'derbi':('2006','2011','2019','2024'),'videoarbitro':('2016','2017','2019','2024'),'internet':('2006','2011','2018','2024'),'drone':('2010','2011','2013','2024'),'fakenews':('2015','2016','2018','2020')}
def conta(p, y0, y1):
    return C.execute(f"SELECT casa,substr(ts1,1,8),lado,url FROM t WHERE par=? AND conta=1 AND lado<>'c' AND casa IN ({IMP}) AND substr(ts1,1,4) BETWEEN ? AND ?", (p, y0, y1)).fetchall()
def med(R):
    n = len(R); b = sum(r[2] == 'b' for r in R); P = {(r[3], r[2]) for r in R}; pb = sum(l == 'b' for _, l in P); d = collections.defaultdict(lambda: [0, 0])
    for r in R: d[r[0]][r[2] == 'b'] += 1
    return n, b / n if n else None, len({u for u, _ in P}), pb / len(P) if P else None, d
def ic(R, k=400):
    d = collections.defaultdict(lambda: [0, 0])
    for r in R: d[r[0] + r[1]][r[2] == 'b'] += 1
    v = list(d.values()); g = random.Random(1); s = []
    for _ in range(k): w = [g.choice(v) for _ in v]; t = sum(map(sum, w)); s.append(sum(x[1] for x in w) / t)
    s.sort(); return s[int(.025 * k)], s[int(.975 * k) - 1]
if __name__ == '__main__':
    L = []; f = lambda x: '' if x is None else '%.3f' % x
    for p, (a, b, c, d) in PER.items():
        X, Y = conta(p, a, b), conta(p, c, d); m, q = med(X), med(Y); comum = [k for k in m[4] if sum(m[4][k]) >= 5 and k in q[4] and sum(q[4][k]) >= 5]
        s = lambda D: [sum(D[k][j] for k in comum) for j in (0, 1)]; u, v = s(m[4]), s(q[4]); md = lambda D: sum(D[k][1] / sum(D[k]) for k in comum) / len(comum) if comum else None
        i, j = ic(X), ic(Y)
        L.append(dict(par=p, antes=f'{a}-{b}', trechos_antes=m[0], B_antes=f(m[1]), ic_antes='%.3f a %.3f' % i, depois=f'{c}-{d}', trechos_depois=q[0], B_depois=f(q[1]), ic_depois='%.3f a %.3f' % j, paginas_antes=m[2], B_paginas_antes=f(m[3]), paginas_depois=q[2], B_paginas_depois=f(q[3]),
            jornais_no_painel=len(comum), B_painel_antes=f(u[1] / sum(u) if sum(u) else None), B_painel_depois=f(v[1] / sum(v) if sum(v) else None), B_media_jornais_antes=f(md(m[4])), B_media_jornais_depois=f(md(q[4])), jornais_que_subiram=sum(q[4][k][1] / sum(q[4][k]) > m[4][k][1] / sum(m[4][k]) for k in comum)))
        l = L[-1]; print('%-13s %s n=%d %s (%s) -> %s n=%d %s (%s) | pág %s(%d)->%s(%d) | painel %d: %s->%s média %s->%s sobem %d' % (p, l['antes'], m[0], l['B_antes'], l['ic_antes'], l['depois'], q[0], l['B_depois'], l['ic_depois'], l['B_paginas_antes'], m[2], l['B_paginas_depois'], q[2], len(comum), l['B_painel_antes'], l['B_painel_depois'], l['B_media_jornais_antes'], l['B_media_jornais_depois'], l['jornais_que_subiram']))
    grava_csv('robustez.csv', L)
