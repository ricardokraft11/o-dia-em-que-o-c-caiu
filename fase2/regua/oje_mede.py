#!/usr/bin/env python3
"""A data do Jornal Económico com as páginas novas de oje.pt. Faz uma base à parte (je/dados/bruto), só com esse jornal: as páginas que o estudo já tinha e as de log/oje_pedidos.txt.
Usa o código do estudo sem o alterar: extrai.le_pagina, deriva.py e viradas_final.ajusta. A base do estudo só é lida. A data do artigo: o cabeçalho do OJE mostra o dia da captura e a regra do estudo toma-o por data de publicação, por isso artigos de 2010 recapturados em 2012 passavam por novos.
A verdadeira está depois do título, com o ano em dois algarismos («Economia 11/02/10, 11:14»). Aqui lê-se essa, e vale a exigência de sempre: publicado até 30 dias antes da captura.
uso: oje_mede.py [sem] [cabecalho]   (sem = só as páginas antigas; cabecalho = com a data do cabeçalho, como no estudo: as duas juntas têm de dar a data de hoje)"""
import json, os, shutil, sqlite3, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(AQUI)); JE = f'{AQUI}/je'
for d in ('analise', 'coleta'):
    if not os.path.exists(f'{JE}/{d}'): shutil.copytree(f'{RAIZ}/{d}', f'{JE}/{d}', ignore=shutil.ignore_patterns('*.log', '__pycache__', 'numeros', 'modelos'))
os.makedirs(f'{JE}/dados/tabelas', exist_ok=True); shutil.copy(f'{RAIZ}/dados/tabelas/pares.csv', f'{JE}/dados/tabelas/pares.csv'); [os.remove(f'{JE}/dados/bruto/{f}') for f in os.listdir(f'{JE}/dados/bruto')]
from rede_regua import do_estudo, rede as minha
sys.path[:] = [f'{JE}/analise', f'{JE}/coleta'] + [p for p in sys.path if 'coleta' not in p]; del sys.modules['rede']
for m in ('casas', 'fila', 'lexico'): sys.modules.pop(m, None)
import extrai; assert extrai.R == JE, extrai.R
import rede; assert JE in rede.BD, rede.BD
import re; D4 = re.compile(r'\b([0-3]\d)/([01]\d)/([01]\d), ?\d\d:\d\d'); data_antes = extrai.data_de
def data_oje(url, txt, ts):
    m = D4.search(txt) if '//oje.pt' in url or '//www.oje.pt' in url else None; return f'20{m[3]}{m[2]}{m[1]}' if m else data_antes(url, txt, ts)
if 'cabecalho' not in sys.argv: extrai.data_de = data_oje
E = sqlite3.connect(f'file:{RAIZ}/dados/bruto/respostas.sqlite?mode=ro', uri=True); D = sqlite3.connect(f'file:{RAIZ}/dados/bruto/deriva.sqlite?mode=ro', uri=True)
quero = {}
for u, ts, r in D.execute("SELECT url,ts,resp FROM pg WHERE casa='jeconomico'"): quero.setdefault(r, set()).add((u, ts))
def poe(url, corpo, so=None):
    rede.C.execute('INSERT OR IGNORE INTO resp VALUES(?,200,?,?)', (url, '2026', rede.fecha(corpo))); rid = rede.C.execute('SELECT rowid FROM resp WHERE url=?', (url,)).fetchone()[0]; n = 0
    for i in json.loads(corpo)['response_items']:
        k = (i['originalURL'], i['tstamp'])
        if (so is None or k in so) and i.get('snippet') and extrai.casa_de(k[0]) == 'jeconomico': n += extrai.le_pagina('jeconomico', *k, i.get('title') or '', i.get('digest') or '', i.get('collection') or '', extrai.limpa(i['snippet']), rid)
    return n
velhas = sum(poe(u, rede.abre(c), quero[r]) for r, u, c in ((r, *E.execute('SELECT url,corpo FROM resp WHERE rowid=?', (r,)).fetchone()) for r in sorted(quero))); novas = 0
if 'sem' not in sys.argv:
    for u in open(f'{AQUI}/log/oje_pedidos.txt').read().split('\n')[:-1]: novas += poe(u, minha.guardado(u)[1])
extrai.B.commit(); rede.C.commit(); print('páginas do estudo', velhas, '| novas', novas)
subprocess.run([sys.executable, '-B', f'{JE}/analise/deriva.py'], check=True, stdout=subprocess.DEVNULL)
import comum, viradas_final as v
j = v.JANELA['jeconomico']; s = v.serie_filtrada('jeconomico', de=j[0], ate=j[1]); g = v.ajusta(s); print('ajuste', g, '| antes', comum.share(s, comum.mais(g['dia'], -90), g['vespera']), 'depois', comum.share(s, g['dia'], comum.mais(g['dia'], 90)))
s0 = v.serie_filtrada('jeconomico'); g0 = v.ajusta(s0); print('sem janela', g0 and (g0['vespera'], g0['dia'], g0['de'], g0['ate']))
print('dia a dia', ' '.join(f'{d[2:]}:{a}-{n}' for d, a, n in s if comum.mais(g['dia'], -40) <= d <= comum.mais(g['dia'], 40)))
