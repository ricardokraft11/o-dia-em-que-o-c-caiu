#!/usr/bin/env python3
"""Cliente único e educado do Arquivo.pt.

Regras cumpridas aqui, para todos os programas da pasta:
- robots.txt de arquivo.pt (User-agent: *): 1 pedido a cada 5 s; /wayback, /noFrame, /cdxj,
  /datasets proibidos a robôs. Só usamos /textsearch e /textextracted, que não estão proibidos.
- partidas espaçadas de 5 s entre TODOS os programas (trava em ficheiro) e no máximo 3 ligações abertas.
- tudo o que chega é gravado comprimido em SQLite com fsync a cada resposta; nada é pedido duas vezes.
- cinco erros seguidos (ou qualquer 403/429) param tudo.
"""
import fcntl, os, sqlite3, sys, time, urllib.error, urllib.parse, urllib.request, zlib
from compression import zstd
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BD = os.path.join(RAIZ, 'dados/bruto/respostas.sqlite')
TRAVA = os.path.join(RAIZ, 'dados/bruto/.trava')
UA = 'Mozilla/5.0 (X11; Linux x86_64) pesquisa'
INTERVALO = 5.0
PERMITIDOS = ('https://arquivo.pt/textsearch?', 'https://arquivo.pt/textextracted?')
_erros = 0

def bd():
    c = sqlite3.connect(BD, timeout=120)
    c.execute('PRAGMA journal_mode=WAL'); c.execute('PRAGMA synchronous=FULL')
    c.execute('CREATE TABLE IF NOT EXISTS resp(url TEXT PRIMARY KEY, estado INTEGER, quando TEXT, corpo BLOB)')
    return c
C = bd()
C.execute('CREATE TABLE IF NOT EXISTS posse(url TEXT PRIMARY KEY, quando REAL)'); C.commit()
def reserva(url):
    """True se este processo ficou com o pedido (outro trabalhador não o repete durante 10 min)."""
    C.execute('DELETE FROM posse WHERE quando<?', (time.time() - 600,))
    r = C.execute('INSERT OR IGNORE INTO posse VALUES(?,?)', (url, time.time())).rowcount == 1
    C.commit(); return r
def vaga():
    while True:
        for i in range(3):
            f = open(TRAVA + '.lig%d' % i, 'a+')
            try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); return f
            except OSError: f.close()
        time.sleep(.3)


OPC = {zstd.CompressionParameter.compression_level: 12, zstd.CompressionParameter.enable_long_distance_matching: 1, zstd.CompressionParameter.window_log: 25}
def fecha(b): return zstd.compress(b, options=OPC)
def abre(b):
    if not b: return b''
    if b[:4] == b'\x28\xb5\x2f\xfd': return zstd.decompress(b, options={zstd.DecompressionParameter.window_log_max: 27})
    return zlib.decompress(b)
def guardado(url):
    r = C.execute('SELECT estado, corpo FROM resp WHERE url=?', (url,)).fetchone()
    return None if r is None else (r[0], abre(r[1]))

def pega(url, tentativas=4):
    """Devolve (estado, corpo). 404 é resposta válida e também fica guardado."""
    global _erros
    if not url.startswith(PERMITIDOS): raise ValueError('endereço fora do permitido pelo robots.txt: ' + url)
    g = guardado(url)
    if g: return g
    for t in range(tentativas):
        lig = vaga()
        with open(TRAVA, 'a+') as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            f.seek(0); x = f.read().strip()
            espera = (float(x) if x else 0) + INTERVALO - time.time()
            if 0 < espera <= INTERVALO: time.sleep(espera)
            f.seek(0); f.truncate(); f.write('%.3f' % time.time()); f.flush()
        est, corpo, err = None, b'', None
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=120) as r:
                est, corpo = r.status, r.read()
        except urllib.error.HTTPError as e:
            est, err = e.code, e
        except Exception as e:
            err = e
        lig.close()
        if est in (200, 404):
            _erros = 0
            C.execute('INSERT OR REPLACE INTO resp VALUES(?,?,?,?)', (url, est, time.strftime('%Y-%m-%dT%H:%M:%S'), fecha(corpo)))
            C.commit(); return est, corpo
        _erros += 1
        print(time.strftime('%H:%M:%S'), 'erro', est, repr(err)[:100], url[:150], flush=True)
        if est in (403, 429): print('PAREI: bloqueio ou excesso', flush=True); sys.exit(3)
        if est == 400: return est, b''
        if _erros >= 5: print('PAREI: cinco erros seguidos', flush=True); sys.exit(4)
        time.sleep(20 * (t + 1))
    return est, b''

def u_versoes(alvo, de, ate, n=2000, salto=0):
    q = {'versionHistory': alvo, 'from': de, 'to': ate, 'maxItems': n}
    if salto: q['offset'] = salto
    return 'https://arquivo.pt/textsearch?' + urllib.parse.urlencode(q)
def u_texto(orig, ts):
    return 'https://arquivo.pt/textextracted?m=' + urllib.parse.quote('%s/%s' % (orig, ts), safe='')
def u_busca(**k):
    return 'https://arquivo.pt/textsearch?' + urllib.parse.urlencode(k)
