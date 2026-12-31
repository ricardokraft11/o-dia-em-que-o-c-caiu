#!/usr/bin/env python3
"""dados/dias.json: trechos por dia, 120 dias antes e 120 depois da mudança de cada casa, para o gráfico "o degrau".
Mesma regra das datas publicadas: só texto do dia (menus à parte), consoantes, artigos com data declarada até 30 dias antes da captura.
Formato: {casa: {dia, de, a: [...], n: [...]}}; `dia` = primeira captura do lado novo (posição 120 das listas), `de` = primeiro dia da lista.
Confere-se com veiculos.json: a soma dos 90 dias de cada lado tem de dar os mesmos números."""
from base import *
J = 120
def serie(casa, de, ate):
    d = collections.defaultdict(lambda: [0, 0])
    for t, e, tp, dt in DV.execute("SELECT substr(ts1,1,8),est,tipo,data FROM oc WHERE casa=? AND classe='consoante' AND fixo=0 AND ts1>=? AND ts1<=?", (casa, de, ate + '9')):
        if tp == 'artigo' and (not dt or (data(t) - data(dt)).days > 30): continue
        d[t][e == 'n'] += 1
    return d
def corre():
    O = {}; dif = []
    for v in ler('veiculos.json'):
        if not v.get('dia'): continue
        c, D0 = v['id'], v['dia']; s = serie(c, mais(D0, -J), mais(D0, J)); dias = [mais(D0, i) for i in range(-J, J + 1)]
        O[c] = dict(dia=D0, de=dias[0], a=[s[d][0] for d in dias], n=[s[d][1] for d in dias])
        q = serie(c, mais(D0, -90), mais(D0, 90)); m = lambda f: (sum(x[1] for k, x in q.items() if f(k)), sum(sum(x) for k, x in q.items() if f(k)))
        for lado, f in (('antes', lambda k: k <= v['vespera']), ('depois', lambda k: k >= D0)):
            n, t = m(f); p, tt = v[lado]
            if tt != t or (t and abs(n / t - p) > .001): dif.append((c, lado, t, tt, round(n / t, 3) if t else None, p))
    return O, dif
if __name__ == '__main__':
    O, dif = corre(); print(len(O), 'casas', grava('dados/dias.json', O), 'bytes'); print('diferenças contra veiculos.json:', len(dif)); [print('  ', *x) for x in dif[:20]]
