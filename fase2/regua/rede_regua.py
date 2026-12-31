"""Usa o cliente do estudo (coleta/rede.py) sem lhe tocar. Só muda a base onde ele grava: a do estudo está fechada.
A trava do ritmo continua a ser a mesma (dados/bruto/.trava): 1 pedido a cada 5 s, contando todos os programas.
Antes de pedir, procura também na base do estudo, só em leitura: nada se pede duas vezes."""
import json, os, sqlite3, sys, urllib.parse
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(AQUI))
MINHA = f'{AQUI}/dados/bruto/respostas_regua.sqlite'; ESTUDO = f'{RAIZ}/dados/bruto/respostas.sqlite'
sys.path.insert(0, f'{RAIZ}/coleta')
_liga = sqlite3.connect
def _desvia(p, *a, **k): return _liga(MINHA if os.path.realpath(p) == os.path.realpath(ESTUDO) else p, *a, **k)
sqlite3.connect = _desvia
import rede
sqlite3.connect = _liga
assert rede.C.execute('PRAGMA database_list').fetchone()[2] == MINHA, 'a base do estudo não pode ser tocada'
E = sqlite3.connect(f'file:{ESTUDO}?mode=ro', uri=True, timeout=120)
def do_estudo(url):
    r = E.execute('SELECT estado, corpo FROM resp WHERE url=?', (url,)).fetchone()
    return None if r is None else (r[0], rede.abre(r[1]))
def pega(url): return do_estudo(url) or rede.pega(url)
def falta(url): return do_estudo(url) is None and rede.guardado(url) is None
def busca(q, hosts, **k):
    """Contagem por ano (timeline) num pedido só."""
    p = dict(q=q, siteSearch=','.join(hosts), maxItems=1, timeline='true', fields='originalURL,tstamp'); p.update(k)
    return rede.u_busca(**{a: b for a, b in p.items() if b is not None})
def conta(url):
    e, c = pega(url)
    if e != 200: return None
    j = json.loads(c); return j['estimated_nr_results'], {int(a): n for a, n in (j.get('timeline') or {}).get('counts', {}).items()}, j
