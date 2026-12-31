"""As nossas duas regras (só em frase; sem texto fixo) mudam a resposta? Compara a parte da forma B com e sem elas, por par e ano, e contra a contagem por páginas.
Também mede quanto pesa cada casa. Saída: dados/regras_sensibilidade.csv. uso: sensibilidade_regra.py par,par"""
from base_regua import *
L = []
for p in sys.argv[1].split(','):
    q = lambda cond: {y: (a, b) for y, a, b in C.execute(f"SELECT substr(ts1,1,4),sum(lado='a'),sum(lado='b') FROM t WHERE par=? AND lado<>'c' AND casa IN ({IMP}) AND {cond} GROUP BY 1", (p,))}
    base, tudo, semfrase = q('conta=1'), q('ing=0'), q('fixo=0 AND datado=1 AND ing=0')
    # média simples das casas (cada jornal vale o mesmo), para ver se o total é obra de uma casa só
    casas = collections.defaultdict(list)
    for y, c, a, b in C.execute(f"SELECT substr(ts1,1,4),casa,sum(lado='a'),sum(lado='b') FROM t WHERE par=? AND lado<>'c' AND conta=1 AND casa IN ({IMP}) GROUP BY 1,2", (p,)):
        if a + b >= 5: casas[y].append(b / (a + b))
    for y, (a, b) in base.items():
        if a + b < 20: continue
        f = lambda v: '%.3f' % (v[1] / sum(v))
        L.append(dict(par=p, ano=y, trechos=a + b, parte_B=f((a, b)), sem_a_regra_da_frase=f(semfrase[y]), sem_regra_nenhuma=f(tudo[y]), media_simples_das_casas='%.3f' % (sum(casas[y]) / len(casas[y])) if casas[y] else '', casas_com_5=len(casas[y])))
grava_csv('regras_sensibilidade.csv', L)
d = lambda k: sorted(abs(float(l['parte_B']) - float(l[k])) for l in L if l[k])
for k in ('sem_a_regra_da_frase', 'sem_regra_nenhuma', 'media_simples_das_casas'): v = d(k); print(k, 'n', len(v), 'mediana %.3f p90 %.3f máx %.3f' % (v[len(v)//2], v[int(.9*(len(v)-1))], v[-1]))
