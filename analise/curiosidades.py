#!/usr/bin/env python3
"""Análises de palavra: resistentes e apressadas; hipercorreções; facto/fato antes e depois; meses e hífen. uso: curiosidades.py [resist|hiper|fato|meses]"""
from viradas_final import *; from fato import classe as sentido
V = {c: v for c, v in carrega().items() if v['primeira_captura_nova'] and v['tipo'] in ('jornal', 'desporto', 'economia', 'rádio e TV', 'revista', 'portal', 'agência') and c not in ('ojogo',)}
def fase(c, ts):
    """'antes' (até 60 dias antes da virada), 'depois' (90 dias a 5 anos depois) ou None"""
    v = V.get(c)
    if not v: return None
    d = ts[:8]; g = v['primeira_captura_nova']
    return 'antes' if d < mais(g, -60) else 'depois' if mais(g, 90) <= d <= mais(g, 1826) else None
def fresco(tp, dt, ts): return tp != 'artigo' or (dt and (dia(ts) - dia(dt)).days <= 30)
def linhas(classe): return DV.execute("SELECT casa,est,chave,forma,ts1,url,tipo,data,trecho FROM oc WHERE classe=? AND fixo=0", (classe,))
def resist():
    P = collections.defaultdict(lambda: [0, 0]); Q = collections.defaultdict(lambda: [0, 0]); C = collections.defaultdict(set)
    for casa, est, ch, f, ts, u, tp, dt, tr in linhas('consoante'):
        k = fase(casa, ts)
        if not k or not fresco(tp, dt, ts): continue
        (P if k == 'depois' else Q)[ch][est == 'n'] += 1
        if k == 'depois' and est == 'a': C[ch].add(casa)
    for nome, X, i in (('RESISTENTES (grafia anterior 90 dias a 5 anos depois)', P, 0), ('APRESSADAS (grafia nova antes da virada)', Q, 1)):
        T = [sum(v[0] for v in X.values()), sum(v[1] for v in X.values())]; print('##', nome, 'média %.1f%%' % (100 * T[i] / sum(T)), T)
        L = sorted(((v[i] / sum(v), ch, v) for ch, v in X.items() if sum(v) >= 80), reverse=True)
        print('  mais:', '; '.join('%s %d%% (%d/%d%s)' % (ch, 100 * s, v[i], sum(v), ', %d casas' % len(C[ch]) if i == 0 else '') for s, ch, v in L[:26])); print('  menos:', '; '.join('%s %.1f%% (%d)' % (ch, 100 * s, sum(v)) for s, ch, v in L[-14:]))
def hiper():
    X = collections.defaultdict(lambda: [0, 0]); W = collections.defaultdict(lambda: collections.Counter()); E = collections.defaultdict(list)
    for casa, est, ch, f, ts, u, tp, dt, tr in linhas('hiper'):
        k = fase(casa, ts) or ('nunca' if casa in SEM_VIRADA else None)
        if not k: continue
        X[k][est == 'n'] += 1; W[ch][k, est] += 1
        if est == 'n': E[ch].append((k, casa, ts[:8], tr, u))
    print({k: '%d de %d = %.2f%%' % (v[1], sum(v), 100 * v[1] / sum(v)) for k, v in X.items()})
    for ch, c in sorted(W.items(), key=lambda x: -x[1]['depois', 'n'])[:14]: print(ch, HP[ch], 'antes %d/%d' % (c['antes', 'n'], c['antes', 'n'] + c['antes', 'a']), 'depois %d/%d' % (c['depois', 'n'], c['depois', 'n'] + c['depois', 'a'])); random.seed(2); [print('     ', *e) for e in random.sample([e for e in E[ch] if e[0] == 'depois'], min(3, len([e for e in E[ch] if e[0] == 'depois'])))]
from lexico import HIPER as HP
def fato():
    X = collections.defaultdict(collections.Counter); L = collections.defaultdict(list)
    for casa, est, ch, f, ts, u, tp, dt, tr in linhas('facto'):
        k = fase(casa, ts) or ('nunca' if casa in ('publico', 'economico') else 'outro')
        s = 'facto' if est == 'a' else 'fato=' + sentido(tr.replace('«', '').replace('»', '')); X[k][s] += 1
        if s != 'facto': L[k, s].append((casa, ts[:8], tp, tr, u))
    for k, c in X.items(): print(k, dict(c), 'fato por facto: %.2f%% a %.2f%% (com duvidosos)' % (100 * c['fato=facto'] / (c['facto'] + c['fato=facto'] or 1), 100 * (c['fato=facto'] + c['fato=duvida']) / (c['facto'] + c['fato=facto'] + c['fato=duvida'] or 1)))
    for k in (('depois', 'fato=facto'), ('depois', 'fato=duvida')): print('##', k, len(L[k])); random.seed(3); [print('   ', *e) for e in random.sample(L[k], min(45, len(L[k])))]
def meses():
    for cl in ('mes', 'hifen', 'acento'):
        print('##', cl)
        for c in V:
            s = collections.defaultdict(lambda: [0, 0])
            for casa, est, ts, tp, dt in DV.execute("SELECT casa,est,ts1,tipo,data FROM oc WHERE classe=? AND casa=? AND fixo=0", (cl, c)):
                if fresco(tp, dt, ts): s[ts[:8]][est == 'n'] += 1
            s = sorted((k, *v) for k, v in s.items()); g = V[c]['primeira_captura_nova']; a = share(s, '20080101', mais(g, -30)); d = share(s, mais(g, 30), mais(g, 1095)); w = [x for x in s if mais(g, -400) <= x[0] <= mais(g, 400)]; q = degrau(w)
            print('  ', c, g, 'antes', a[0] is not None and round(100 * a[0]), a[1], 'depois', d[0] is not None and round(100 * d[0]), d[1], 'degrau', q and q[:2])
if __name__ == '__main__': globals()[sys.argv[1]]()
