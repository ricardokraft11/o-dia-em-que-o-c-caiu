#!/usr/bin/env python3
"""A janela de procura força a data? Refaz o ajuste de cada casa da imprensa que adotou, de 2008 a 2026, sem JANELA, e compara o dia. Uso: python3 sem_janela.py [outra deriva.sqlite]. Saída no ecrã."""
import sys, sqlite3
import comum, viradas_final as v
if len(sys.argv) > 1: comum.DV = v.DV = sqlite3.connect(f'file:{sys.argv[1]}?mode=ro', uri=True)
from concurrent.futures import ProcessPoolExecutor
def uma(c):
    a = v.ajusta(v.serie_filtrada(c, de=v.JANELA.get(c, ('20080101',))[0], ate=v.JANELA.get(c, ('', '20261231'))[1])); b = v.ajusta(v.serie_filtrada(c)); return c, a and (a['dia'], a['de'], a['ate']), b and b['dia']
if __name__ == '__main__':
    L = [c for c in v.lista() if v.CASAS[c][1] not in ('Estado', 'universidade', 'partido', 'câmara', 'referência', 'instituição') and c not in v.SEM_VIRADA | v.NASCEU]
    with ProcessPoolExecutor(2) as ex: R = [r for r in ex.map(uma, L) if r[1]]
    print(len(R), 'casas; o mesmo dia em', sum(a[0] == b for _, a, b in R)); [print(c, a, '-> sem janela', b, '' if a[1] <= b <= a[2] else 'FORA do intervalo') for c, a, b in R if a[0] != b]
