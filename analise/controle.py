#!/usr/bin/env python3
"""Controlo negativo: grafia «nova» encontrada em 2006-2008, antes de qualquer adoção. Mede o piso de falsos sinais e mostra as palavras responsáveis."""
from comum import *
P = collections.Counter(); T = collections.Counter(); W = collections.Counter(); ex = {}
for casa, est, ch, f, ts, u, tp, tr in DV.execute("SELECT casa,est,chave,forma,ts1,url,tipo,trecho FROM oc WHERE classe='consoante' AND fixo=0 AND ts1<'20081001'"):
    T[casa, est] += 1; P[est] += 1
    if est == 'n': W[ch] += 1; ex.setdefault(ch, (casa, ts[:8], tr, u))
print('antes de out/2008:', dict(P), 'nova = %.2f%%' % (100 * P['n'] / sum(P.values())))
print({c: '%d/%d' % (T[c, 'n'], T[c, 'a'] + T[c, 'n']) for c in {c for c, _ in T} if T[c, 'n']})
for w, n in W.most_common(25): print(n, w, '->', ANT.get(w), ex[w])
