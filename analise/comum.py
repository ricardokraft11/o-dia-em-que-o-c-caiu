"""Funções comuns às análises: acesso às bases, texto integral de uma captura, ligação para o Arquivo.pt, série diária."""
import collections, datetime as D, functools, html, json, math, os, random, re, sqlite3, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f'{R}/coleta'); sys.path.insert(0, f'{R}/analise')
import rede; from casas import CASAS; from lexico import TOK, forma, ANT, NOV
DV = sqlite3.connect(f'file:{R}/dados/bruto/deriva.sqlite?mode=ro', uri=True, timeout=120)
SEM = ['segunda-feira','terça-feira','quarta-feira','quinta-feira','sexta-feira','sábado','domingo']
def dia(ts): return D.date(int(ts[:4]), int(ts[4:6]), int(ts[6:8]))
def liga(url, ts): return f'https://arquivo.pt/wayback/{ts}/{url}'
@functools.lru_cache(40)
def _resp(rid):
    c = rede.C.execute('SELECT corpo FROM resp WHERE rowid=?', (rid,)).fetchone()[0]
    return {(i['originalURL'], i['tstamp']): i for i in json.loads(rede.abre(c))['response_items']}
def texto(rid, url, ts):
    s = _resp(rid)[url, ts]['snippet']
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()
def serie(casa, tipos=('capa', 'secao', 'artigo'), de='20080101', ate='20261231', fixo=0, classe='consoante'):
    """[(dia, antigas, novas)] de trechos novos (primeira captura). Artigos só contam se a data declarada estiver a <=30 dias da captura."""
    d = collections.defaultdict(lambda: [0, 0])
    q = f"SELECT substr(ts1,1,8), est, tipo, data FROM oc WHERE casa=? AND classe=? AND fixo=? AND ts1>=? AND ts1<=?"
    for t, e, tp, dt in DV.execute(q, (casa, classe, fixo, de, ate + '9')):
        if tp not in tipos: continue
        if tp == 'artigo' and (not dt or (dia(t) - dia(dt)).days > 30): continue
        d[t][e == 'n'] += 1
    return sorted((k, *v) for k, v in d.items())
def ll(a, n):
    t = a + n
    return 0 if a <= 1e-9 or n <= 1e-9 else a * math.log(a / t) + n * math.log(n / t)
# texto com a codificação partida ("trÃªs", "Protec\ufffd"): conta-se, mas não serve de exemplo
PARTIDO = re.compile('Ã[\u0080-\u00bf\u0100-\u203a ]|\ufffd')
def degrau(s, cap=40):
    w = [(k, a * min(1, cap / (a + n)), n * min(1, cap / (a + n))) for k, a, n in s if a + n]
    A = sum(x[1] for x in w); N = sum(x[2] for x in w); a = n = 0; b = None
    for i in range(1, len(w)):
        a += w[i-1][1]; n += w[i-1][2]
        if a + n < 5 or A - a + N - n < 5: continue
        p1, p2 = n / (a + n), (N - n) / (A - a + N - n)
        if p2 <= p1: continue                       # só interessa a passagem de antiga para nova
        L = ll(a, n) + ll(A - a, N - n)
        if b is None or L > b[0]: b = (L, w[i-1][0], w[i][0], p1, p2)
    return b and b[1:]
def boot(s, k=300, sem=1):
    r = random.Random(sem); o = []
    for _ in range(k):
        g = degrau(sorted(r.choice(s) for _ in s))
        if g: o.append(g[1])
    o.sort(); return (o[int(.025 * len(o))], o[int(.975 * len(o)) - 1]) if len(o) > 20 else (None, None)
def share(s, a, b):
    x = [(p, q) for k, p, q in s if a <= k <= b]; t = sum(p + q for p, q in x)
    return (sum(q for _, q in x) / t if t else None), t
def mais(d8, n): return (dia(d8) + D.timedelta(n)).strftime('%Y%m%d')
def grava(nome, obj):
    p = f'{R}/{nome}'; t = p + '.tmp'
    with open(t, 'w', encoding='utf8') as f: json.dump(obj, f, ensure_ascii=False, separators=(',', ':')); f.flush(); os.fsync(f.fileno())
    os.replace(t, p); return os.path.getsize(p)
