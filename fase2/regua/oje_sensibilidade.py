#!/usr/bin/env python3
"""A linha do Jornal Económico em viradas_sensibilidade.csv, com as páginas novas: as mesmas dez variações de analise/sensibilidade.py, sobre a base à parte. As listas de palavras (10 e 30 mais comuns, metades do léxico) são as do estudo inteiro, não as deste jornal.
Não grava nas tabelas do estudo: a linha e a tabela inteira refeita ficam em dados/prontos-economico/viradas_sensibilidade.csv. uso: oje_sensibilidade.py [controlo]   (controlo = base do estudo e data antiga: tem de devolver a linha publicada)"""
import csv, os, shutil, sqlite3, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(AQUI)); C = 'jeconomico'; CT = 'controlo' in sys.argv; B = RAIZ if CT else f'{AQUI}/je'
sys.dont_write_bytecode = True; T = f'{RAIZ}/dados/tabelas'; velha = f'{T}/viradas.csv.antes-economico'; velha = velha if os.path.exists(velha) else f'{T}/viradas.csv'
nova = f'{T}/viradas.csv'; sys.path[:0] = [f'{AQUI}/je/analise', f'{AQUI}/je/coleta']
import comum, viradas_final as v
abre = lambda r: sqlite3.connect(f'file:{r}/dados/bruto/deriva.sqlite?mode=ro', uri=True)
comum.DV = v.DV = abre(RAIZ); import sensibilidade as S; VAR = S.VAR                       # as listas saem da base do estudo
comum.DV = v.DV = S.DV = abre(B); L = {r['casa']: r for r in csv.DictReader(open(velha if CT else nova, encoding='utf8'))}; S.carrega = lambda: L
o = {k: str(x) for k, x in S.linha(C).items()}; tab = list(csv.DictReader(open(f'{T}/viradas_sensibilidade.csv', encoding='utf8'))); pub = next(r for r in tab if r['casa'] == C)
def conta(t): z = [(r, x) for r in t for k, x in r.items() if k not in ('casa', 'intervalo_de', 'intervalo_ate', 'tudo') and x]; return len(z), sum(not r['intervalo_de'] <= x <= r['intervalo_ate'] for r, x in z)
print('publicada', list(pub.values()), conta([pub])); print('esta     ', list(o.values()), conta([o]))
if CT: print('CONTROLO', 'IGUAL' if o == pub else 'DIFERENTE'); sys.exit(o != pub)
tb = [o if r['casa'] == C else r for r in tab]; tb.sort(key=lambda r: list(L).index(r['casa'])); assert [r['casa'] for r in tab if r['casa'] != C] == [r['casa'] for r in tb if r['casa'] != C]
print('o estudo: contas e fora do intervalo', conta(tab), '->', conta(tb))
p = f'{AQUI}/dados/prontos-economico/viradas_sensibilidade.csv'
with open(p, 'w', newline='', encoding='utf8') as f: w = csv.DictWriter(f, tb[0].keys()); w.writeheader(); w.writerows(tb); f.flush(); os.fsync(f.fileno())
