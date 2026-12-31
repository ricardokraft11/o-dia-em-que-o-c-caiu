#!/usr/bin/env python3
"""A data muda se mudarmos as palavras, o tipo de página ou o peso dos dias? dados/tabelas/viradas_sensibilidade.csv: primeira captura nova em cada variante."""
from viradas_final import *
DISC = re.compile(r'aspect|detect|perspectiv|expectativ|conjectur|árctic|antárctic|eclétic|eclectic|electr|espectr|dialect|recepç|retrospect')
TOP = collections.Counter(); CH = [r[0] for r in DV.execute("SELECT DISTINCT chave FROM oc WHERE classe='consoante' AND fixo=0")]
for ch, n in DV.execute("SELECT chave,count(*) FROM oc WHERE classe='consoante' AND fixo=0 GROUP BY 1"): TOP[ch] = n
T10 = {c for c, _ in TOP.most_common(10)}; T30 = {c for c, _ in TOP.most_common(30)}; r = random.Random(5); M1 = set(r.sample(sorted(CH), len(CH) // 2)); M2 = set(CH) - M1; D_ = {c for c in CH if DISC.search(c)}
VAR = {'tudo': {}, 'so_capas_e_seccoes': dict(tipos=('capa', 'secao')), 'so_artigos': dict(tipos=('artigo',)), 'sem_as_10_mais_comuns': dict(tira=T10), 'sem_as_30_mais_comuns': dict(tira=T30), 'so_as_30_mais_comuns': dict(so=T30), 'metade_A_do_lexico': dict(so=M1), 'metade_B_do_lexico': dict(so=M2), 'sem_grafias_discutidas': dict(tira=D_)}
def linha(c):
    j = JANELA.get(c, ('20080101', '20261231')); V = carrega()[c]; o = {'casa': c, 'intervalo_de': V['intervalo_de'], 'intervalo_ate': V['intervalo_ate']}
    # a mesma vizinhança do cálculo principal: ±270 dias, ou a janela toda se houver menos de 5 trechos de um dos lados
    d = V['primeira_captura_nova']; de, ate = max(j[0], mais(d, -270)), min(j[1], mais(d, 270)); w = serie_filtrada(c, de=de, ate=ate)
    if min(sum(x[1] + x[2] for x in w if (x[0] < d) == q) for q in (True, False)) < 5: de, ate = j
    for k, a in VAR.items():
        g = degrau(serie_filtrada(c, de=de, ate=ate, **a))
        o[k] = g[1] if g else ''
    for cap in (10, 200): g = degrau(serie_filtrada(c, de=de, ate=ate), cap); o['peso_maximo_por_dia_%d' % cap] = g[1] if g else ''
    return o
if __name__ == '__main__':
    L = [linha(c) for c, v in carrega().items() if v['primeira_captura_nova'] and v['tipo'] not in ('língua', 'universidade', 'partido')]
    with open(f'{R}/dados/tabelas/viradas_sensibilidade.csv', 'w', newline='', encoding='utf8') as f: w = csv.DictWriter(f, L[0].keys()); w.writeheader(); w.writerows(L); f.flush(); os.fsync(f.fileno())
    print('10 mais comuns:', sorted(T10), 'discutidas:', len(D_)); fora = n = 0
    for o in L:
        v = [x for k, x in o.items() if k not in ('casa', 'intervalo_de', 'intervalo_ate', 'tudo') and x]; f = [x for x in v if not o['intervalo_de'] <= x <= o['intervalo_ate']]; n += len(v); fora += len(f)
        print('%-12s [%s..%s]' % (o['casa'], o['intervalo_de'], o['intervalo_ate']), ' '.join((x[2:] if x else '-') + ('*' if x in f else '') for k, x in o.items() if k not in ('casa', 'intervalo_de', 'intervalo_ate')))
    print('variantes fora do intervalo: %d de %d' % (fora, n))
