#!/usr/bin/env python3
"""Quanto mexe a regra «as duas formas na janela» (110 letras de cada lado) em cada par. Saída: dados/duas_formas.csv.
A base já tem a regra aplicada (coluna `duas`): aqui juntam-se os trechos que só saíram por ela, para medir com e sem.
Mostra também a parte desses trechos em que as duas estão na mesma frase, sem ponto, barra ou marca de lista pelo meio."""
from base_regua import *
def outra(par, lado, forma, t):
    """0: só uma forma na janela. 1: a outra também está. 2: está na mesma frase."""
    i = t.find('«' + forma + '»'); a, d = t[:i], t[i + len(forma) + 2:]; rx = [r for l, r in PAR[par]['rx'] if l == ('b' if lado == 'a' else 'a')]
    f = lambda q: any(any(r.search(x) for r in rx) for x in q)
    return 0 if not f((a, d)) else 2 if f((re.split(r'[.!?|•]\s', a)[-1], re.split(r'[.!?|•]\s|[.!?|•]$', d)[0])) else 1
if __name__ == '__main__':
    PG = sys.argv[1].split(',') if len(sys.argv) > 1 else [r['par'] for r in csv.DictReader(open(f'{AQUI}/dados/pares_escolhidos.csv'))]; L = []
    for p in PG:
        n = collections.Counter(); ex = collections.defaultdict(list); y = collections.defaultdict(collections.Counter)
        for l, f, t, ts in C.execute(f"SELECT lado,forma,trecho,ts1 FROM t WHERE par=? AND (conta=1 OR (duas=1 AND frase=1 AND ing=0 AND fixo=0 AND datado=1 AND fora=0 AND coment=0)) AND lado<>'c' AND casa IN ({IMP})", (p,)): x = outra(p, l, f, t); n[l] += 1; n[l, x] += 1; ex[l, x].append(t); y[ts[:4]][l] += 1; y[ts[:4]][l, 'f'] += x == 0
        sai = {l: n[l, 1] + n[l, 2] for l in 'ab'}; pr = lambda a, b: b / (a + b) if a + b else 0; an = [abs(pr(v['a'], v['b']) - pr(v['a', 'f'], v['b', 'f'])) for v in y.values() if v['a'] + v['b'] >= 20]; an.sort()
        L.append(dict(par=p, trechos=n['a'] + n['b'], saem=sai['a'] + sai['b'], parte='%.4f' % ((sai['a'] + sai['b']) / (n['a'] + n['b'])), saem_A=sai['a'], saem_B=sai['b'], na_mesma_frase=n['a', 2] + n['b', 2], parte_B_com='%.4f' % pr(n['a'], n['b']), parte_B_sem='%.4f' % pr(n['a'] - sai['a'], n['b'] - sai['b']), anos_com_20=len(an), diferenca_mediana_por_ano='%.4f' % (an[len(an) // 2] if an else 0), maior_diferenca_num_ano='%.4f' % (an[-1] if an else 0))); print(*L[-1].values(), sep=' | ')
        if len(sys.argv) > 2:
            for k in ex:
                if k[1]: random.Random(3).shuffle(ex[k]); [print('     ', k, t.replace('\n', ' ')) for t in ex[k][:int(sys.argv[2])]]
    if len(sys.argv) == 1: grava_csv('duas_formas.csv', L)
