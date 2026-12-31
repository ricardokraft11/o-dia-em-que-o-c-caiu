#!/usr/bin/env python3
"""Tira da base as casas dadas e desmarca as respostas em que elas aparecem, para extrai.py as ler outra vez (depois de uma mudança em coleta/casas.py). As outras casas não mudam: extrai.py ignora páginas que já lá estão.
Uso: python3 refaz_casas.py casa casa …"""
import os, sqlite3, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = sqlite3.connect(f'{R}/dados/bruto/base.sqlite', timeout=60)
C = sqlite3.connect(f'file:{R}/dados/bruto/respostas.sqlite?mode=ro', uri=True); H = sys.argv[1:]; q = ','.join('?' * len(H)); assert H
ids = {x[0] for x in B.execute(f'SELECT DISTINCT resp FROM paginas WHERE casa IN ({q})', H)}; U = [(u,) for i, u in C.execute('SELECT rowid,url FROM resp') if i in ids]; assert len(U) == len(ids), (len(U), len(ids))
print('respostas a ler outra vez', len(ids), '| páginas', B.execute(f'DELETE FROM paginas WHERE casa IN ({q})', H).rowcount, '| trechos', B.execute(f'DELETE FROM ctx WHERE casa IN ({q})', H).rowcount, '| desmarcadas', sum(B.execute('DELETE FROM feito WHERE url=?', u).rowcount for u in U)); B.commit()
