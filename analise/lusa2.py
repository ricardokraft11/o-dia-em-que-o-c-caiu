#!/usr/bin/env python3
"""Mês a mês (e degrau) da grafia nova nas casas que só mudaram depois de julho de 2010, fora dos grupos Cofina e Impresa."""
from viradas_final import *
C = 'dn jn tvi aeiou sol i publico negocios economico jeconomico rr abola tsf'.split()
def junta(cs, de, ate):
    d = collections.defaultdict(lambda: [0, 0])
    for c in cs:
        for k, a, n in serie_filtrada(c, de=de, ate=ate): d[k][0] += a; d[k][1] += n
    return sorted((k, *v) for k, v in d.items())
s = junta(C, '20090601', '20101231'); m = collections.OrderedDict()
for k, a, n in s: x = m.setdefault(k[:6], [0, 0]); x[0] += a; x[1] += n
print(' '.join('%s:%.1f%%(%d)' % (k, 100 * n / (a + n), a + n) for k, (a, n) in m.items()))
g = degrau(s, 200); print('degrau', g, 'IC', boot(s, 200))
for fora in ('i', 'dn', 'sol'):   # sem uma casa de cada vez
    z = junta([c for c in C if c != fora], '20090601', '20101231'); g = degrau(z, 200); print('sem', fora, g, 'IC', boot(z, 200))
for nome, cs in (('13', C), ('sem i', [c for c in C if c != 'i'])):   # antes e depois do anúncio da Lusa (30/1/2010)
    z = junta(cs, '20090601', '20101231'); a = [x for x in z if x[0] < '20100130']; b = [x for x in z if x[0] >= '20100130']
    print('anuncio', nome, sum(x[2] for x in a), sum(x[1] + x[2] for x in a), sum(x[2] for x in b), sum(x[1] + x[2] for x in b))
i = {k: collections.Counter() for k in ('antes', 'depois')}
for c in C:
    a, b = share(serie_filtrada(c, de='20090601', ate='20100129'), '20090601', '20100129'), share(serie_filtrada(c, de='20100130', ate='20100731'), '20100130', '20100731'); print(c, a[0] is not None and '%.1f%% (%d)' % (100 * a[0], a[1]), '->', b[0] is not None and '%.1f%% (%d)' % (100 * b[0], b[1]))
# «i»: quem escreve na grafia nova?
for o in random.Random(3).sample(DV.execute("SELECT substr(ts1,1,8),trecho,url FROM oc WHERE casa='i' AND est='n' AND classe='consoante' AND fixo=0 AND ts1<'20100801'").fetchall(), 8): print('  i', *o)
for o in random.Random(3).sample(DV.execute("SELECT substr(ts1,1,8),trecho,url FROM oc WHERE casa='sicn' AND est='n' AND classe='consoante' AND fixo=0 AND ts1<'20100801'").fetchall(), 6): print('  sicn', *o)
