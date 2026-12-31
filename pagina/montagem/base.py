"""Acesso só de leitura à base e ao texto integral das capturas. Nada aqui vai à rede nem escreve fora de pagina/."""
import collections, datetime as D, functools, html, json, os, re, sqlite3, sys
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # pagina/
R = os.path.dirname(P)                                                    # raiz do projeto
def _ro(n): return sqlite3.connect(f'file:{R}/dados/bruto/{n}?mode=ro', uri=True, timeout=120)
DV = _ro('deriva.sqlite')
def ler(n): return json.load(open(f'{R}/site-dados/{n}', encoding='utf8'))
def data(s): return D.date(int(s[:4]), int(s[4:6]), int(s[6:8]))
def mais(s, n): return (data(s) + D.timedelta(n)).strftime('%Y%m%d')
def liga(url, ts): return f'https://arquivo.pt/wayback/{ts}/{url}'
def grava(caminho, obj, **k):
    p = f'{P}/{caminho}'; t = p + '.tmp'
    with open(t, 'w', encoding='utf8') as f:
        if isinstance(obj, str): f.write(obj)
        else: json.dump(obj, f, ensure_ascii=False, **(k or dict(separators=(',', ':'))))
        f.flush(); os.fsync(f.fileno())
    os.replace(t, p); return os.path.getsize(p)
_RS = None
@functools.lru_cache(60)
def _resp(rid):
    global _RS
    from compression import zstd; import zlib
    _RS = _RS or _ro('respostas.sqlite')
    c = _RS.execute('SELECT corpo FROM resp WHERE rowid=?', (rid,)).fetchone()[0]
    c = zstd.decompress(c, options={zstd.DecompressionParameter.window_log_max: 27}) if c[:4] == b'\x28\xb5\x2f\xfd' else zlib.decompress(c)
    return {(i['originalURL'], i['tstamp']): i for i in json.loads(c)['response_items']}
def texto(rid, url, ts):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', _resp(rid)[url, ts]['snippet']))).strip()
