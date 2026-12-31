#!/usr/bin/env python3
"""Efeito Lusa: a grafia nova aparece nos jornais que ainda não mudaram logo que a agência muda (30/1/2010)? Compara cinco meses antes e quatro depois, casa a casa."""
from viradas_final import *
def lados(c):
    s = serie_filtrada(c, de='20090801', ate='20100531'); return share(s, '20090801', '20100129'), share(s, '20100130', '20100531')
if __name__ == '__main__':
    A = [0, 0]; B = [0, 0]; print('casa: nova antes (n) -> depois (n)')
    for c in 'expresso visao sicn dn jn tvi aeiou sol i publico negocios economico jeconomico rr sabado cm abola tsf rtp sapo'.split():
        a, b = lados(c); print('  %-11s %s (%d) -> %s (%d)' % (c, '-' if a[0] is None else '%.1f%%' % (100 * a[0]), a[1], '-' if b[0] is None else '%.1f%%' % (100 * b[0]), b[1]))
        if a[0] is not None: A[0] += a[0] * a[1]; A[1] += a[1]
        if b[0] is not None: B[0] += b[0] * b[1]; B[1] += b[1]
    print('todas: %.2f%% (%d) -> %.2f%% (%d)' % (100 * A[0] / A[1], A[1], 100 * B[0] / B[1], B[1]))
    from restos import ocorrencias, origem
    for c in ('expresso', 'dn', 'sapo', 'sicn', 'visao', 'jn', 'tvi'):
        g = collections.Counter(); ex = []
        for o in ocorrencias(c, 'n', '20100130', '20100620'):
            t = o['texto'][max(0, o['i'] - 900):o['i'] + 900]; k = 'Lusa por perto ou no endereço' if re.search(r'\bLusa\b|\(LUSA', t) or 'lusa' in o['url'].lower() else 'sem Lusa'; g[k] += 1
            if k[0] == 'L': ex.append((o['ts'][:8], o['texto'][max(0, o['i'] - 60):o['i'] + 50], o['url'][:100]))
        random.seed(1); print(c, dict(g)); [print('    ', *e) for e in random.sample(ex, min(2, len(ex)))]
