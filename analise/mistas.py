#!/usr/bin/env python3
"""Páginas com as duas grafias no texto do dia: quantas, em que casas, e quanto se deve a manchetes de outra casa do grupo."""
from viradas_final import *
if __name__ == '__main__':
    V = carrega(); T = collections.defaultdict(lambda: [0, 0]); tot = [0, 0]
    for casa, ts, tp, a, n in DV.execute("SELECT casa,ts,tipo,a,n FROM pg WHERE a+n>=2"):
        g = V[casa]['primeira_captura_nova']; f = 'sem virada' if not g else 'antes' if ts[:8] < g else 'primeiro ano' if ts[:8] < mais(g, 365) else 'depois'
        T[casa, f][0] += 1; T[casa, f][1] += a > 0 and n > 0; tot[0] += 1; tot[1] += a > 0 and n > 0
    print('páginas com duas ou mais palavras sensíveis: %d; com as duas grafias: %d (%.1f%%)' % (tot[0], tot[1], 100 * tot[1] / tot[0]))
    for c in sorted({c for c, _ in T}):
        print('  %-12s' % c, ' | '.join('%s %d%% de %d' % (f, 100 * T[c, f][1] / T[c, f][0], T[c, f][0]) for f in ('sem virada', 'antes', 'primeiro ano', 'depois') if T[c, f][0] >= 20))
    REC = re.compile(r'\bRec\b|por Record|\bRecord\b')
    for c, de, ate in (('sabado', '20100101', '20181231'), ('negocios', '20100101', '20181231'), ('cm', '20090401', '20121231')):
        from restos import ocorrencias
        k = collections.Counter(); ex = []
        for o in ocorrencias(c, 'n', de, ate):
            t = o['texto']; i = o['i']; r = bool(REC.search(t[max(0, i - 130):i + 90])); k[r] += 1
            if not r: ex.append((o['ts'][:8], t[max(0, i - 90):i + 60], o['url'][:80]))
        print('##', c, 'grafia nova antes da virada:', sum(k.values()), 'com Record ao lado:', k[True]); random.seed(1); [print('     ', *e) for e in random.sample(ex, min(8, len(ex)))]
