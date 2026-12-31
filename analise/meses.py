#!/usr/bin/env python3
"""site-dados/meses.json e meses-exemplos.json; dados/tabelas/paginas_por_casa_e_mes.csv.
Página = captura lida (endereço + instante). Entram páginas iniciais, secções e artigos com data declarada até 30 dias antes da captura.
Só conta o texto do dia: menus e rodapés ficam em colunas à parte. Capturas da mesma página no mesmo dia contam uma vez (a primeira)."""
from comum import *; import csv
def linhas():
    M = {}; vis = set()
    for casa, u, ts, tp, a, n, af, nf, dt in DV.execute("SELECT casa,url,ts,tipo,a,n,af,nf,data FROM pg ORDER BY casa,ts"):
        if tp == 'artigo' and (not dt or (dia(ts) - dia(dt)).days > 30): continue
        k = (casa, u, ts[:8])
        if k in vis: continue
        vis.add(k); m = M.setdefault((casa, ts[:6]), dict(lidas=0, a=0, n=0, ab=0, af=0, nf=0, ta=0, tn=0, ex={'a': [], 'n': []})); m['lidas'] += 1
        if a and n: m['ab'] += 1
        elif a: m['a'] += 1
        elif n: m['n'] += 1
        m['af'] += af > 0; m['nf'] += nf > 0
        for e, q, o in (('a', a, n), ('n', n, a)):
            if q > o: m['ex'][e].append((tp != 'capa', tp == 'artigo', -q + 3 * o, ts, u))
    for casa, est, t, tp, dt in DV.execute("SELECT casa,est,substr(ts1,1,8),tipo,data FROM oc WHERE classe='consoante' AND fixo=0"):
        if tp == 'artigo' and (not dt or (dia(t) - dia(dt)).days > 30): continue
        m = M.get((casa, t[:6]))
        if m: m['t' + est] += 1
    return M
if __name__ == '__main__':
    M = linhas(); S = collections.defaultdict(list); E = collections.defaultdict(dict)
    with open(f'{R}/dados/tabelas/paginas_por_casa_e_mes.csv', 'w', newline='', encoding='utf8') as f:
        w = csv.writer(f); w.writerow('casa mes paginas_lidas paginas_com_palavra_sensivel so_grafia_anterior so_grafia_nova as_duas trechos_grafia_anterior trechos_grafia_nova menu_grafia_anterior menu_grafia_nova'.split())
        for (c, m), v in sorted(M.items()):
            s = v['a'] + v['n'] + v['ab']; w.writerow([c, m, v['lidas'], s, v['a'], v['n'], v['ab'], v['ta'], v['tn'], v['af'], v['nf']])
            if not s: continue
            S[c].append([int(m), v['lidas'], v['a'], v['n'], v['ab'], v['ta'], v['tn']])
            g = 'n' if v['tn'] > v['ta'] else 'a'; o = 'a' if g == 'n' else 'n'
            x = [[p[3], p[4], e] for e in (g, o) for p in sorted(v['ex'][e])[:2 if e == g else 1]]
            x = ([y for y in x if y[2] == g][:1] + [y for y in x if y[2] == o][:1]) if any(y[2] == o for y in x) else x[:2]
            if x: E[c][m] = x
        f.flush(); os.fsync(f.fileno())
    print('casas', len(S), 'meses', sum(map(len, S.values())), 'bytes', grava('site-dados/meses.json', dict(colunas=['mes', 'lidas', 'so_anterior', 'so_nova', 'as_duas', 'trechos_anterior', 'trechos_nova'], casas=S)), grava('site-dados/meses-exemplos.json', dict(colunas=['instante', 'endereco', 'grafia'], casas=E)))
