"""Texto extraído de uma captura já guardada pelo estudo (só leitura). texto(casa, ts, url) -> str"""
import html, json, os, re, sqlite3, zlib
from compression import zstd
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(AQUI))
D_ = sqlite3.connect(f'file:{RAIZ}/dados/bruto/deriva.sqlite?mode=ro', uri=True); S_ = sqlite3.connect(f'file:{RAIZ}/dados/bruto/respostas.sqlite?mode=ro', uri=True)
TAG = re.compile(r'<[^>]+>'); ESP = re.compile(r'\s+')
def abre(b): return zstd.decompress(b, options={zstd.DecompressionParameter.window_log_max: 27}) if b[:4] == b'\x28\xb5\x2f\xfd' else zlib.decompress(b)
def itens(rid):
    for i in json.loads(abre(S_.execute('SELECT corpo FROM resp WHERE rowid=?', (rid,)).fetchone()[0]))['response_items']:
        if i.get('snippet'): yield i['originalURL'], i['tstamp'], ESP.sub(' ', html.unescape(TAG.sub('', i['snippet']))).strip()
def texto(casa, ts, url):
    # a casa pode ter mudado de nome entre as duas bases (coleta/casas.py, casa_certa): vale o endereço e a hora
    for (r,) in D_.execute('SELECT resp FROM pg WHERE ts=? AND url=? ORDER BY casa<>?', (ts, url, casa)):
        for u, t, x in itens(r):
            if (u, t) == (url, ts): return x
