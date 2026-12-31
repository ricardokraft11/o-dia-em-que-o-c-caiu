"""Funções comuns da régua: base local, casas de imprensa, o degrau do estudo (importado, sem alteração), gravação com fsync."""
import collections, csv, datetime as D, json, math, os, random, re, sqlite3, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(AQUI)); sys.path.insert(0, AQUI)
from pares_regua import P
PAR = {p['id']: p for p in P}
C = sqlite3.connect(f'file:{AQUI}/dados/bruto/regua.sqlite?mode=ro', uri=True)
NOME = {'publico':'Público','p3':'P3','dn':'Diário de Notícias','jn':'Jornal de Notícias','expresso':'Expresso','cm':'Correio da Manhã','sol':'Sol','i':'i','observador':'Observador','record':'Record','abola':'A Bola','ojogo':'O Jogo','negocios':'Jornal de Negócios','economico':'Diário Económico','jeconomico':'Jornal Económico','rtp':'RTP','tsf':'TSF','rr':'Renascença','tvi':'TVI24 / TVI','sicn':'SIC Notícias','visao':'Visão','sabado':'Sábado','sapo':'SAPO Notícias','aeiou':'IOL','nm':'Notícias ao Minuto','dinheirovivo':'Dinheiro Vivo','lusa':'Lusa'}
IMP = ','.join(f"'{c}'" for c in NOME)
def dia(s): return D.date(int(s[:4]), int(s[4:6]), int(s[6:8]))
def mais(d8, n): return (dia(d8) + D.timedelta(n)).strftime('%Y%m%d')
def liga(url, ts): return f'https://arquivo.pt/wayback/{ts}/{url}'
def grava_csv(nome, L):
    os.makedirs(f'{AQUI}/dados', exist_ok=True); f = f'{AQUI}/dados/{nome}'
    with open(f + '.tmp', 'w', newline='', encoding='utf8') as g: w = csv.DictWriter(g, L[0].keys()); w.writeheader(); w.writerows(L); g.flush(); os.fsync(g.fileno())
    os.replace(f + '.tmp', f)
def serie(par, casa, de='20060101', ate='20261231'):
    """[(dia, A, B)] de trechos que contam, na primeira captura."""
    d = collections.defaultdict(lambda: [0, 0])
    for t, l, n in C.execute("SELECT substr(ts1,1,8),lado,count(*) FROM t WHERE par=? AND casa=? AND conta=1 AND lado<>'c' AND ts1>=? AND ts1<=? GROUP BY 1,2", (par, casa, de, ate + '9')): d[t][l == 'b'] += n
    return sorted((k, *v) for k, v in d.items())
# --- o mesmo cálculo de analise/comum.py e analise/viradas_final.py (copiado para não abrir as bases do estudo) ---
def ll(a, n):
    t = a + n
    return 0 if a <= 1e-9 or n <= 1e-9 else a * math.log(a / t) + n * math.log(n / t)
def degrau(s, cap=40):
    w = [(k, a * min(1, cap / (a + n)), n * min(1, cap / (a + n))) for k, a, n in s if a + n]
    A = sum(x[1] for x in w); N = sum(x[2] for x in w); a = n = 0; b = None
    for i in range(1, len(w)):
        a += w[i-1][1]; n += w[i-1][2]
        if a + n < 5 or A - a + N - n < 5: continue
        p1, p2 = n / (a + n), (N - n) / (A - a + N - n)
        if p2 <= p1: continue
        L = ll(a, n) + ll(A - a, N - n)
        if b is None or L > b[0]: b = (L, w[i-1][0], w[i][0], p1, p2)
    return b and b[1:]
def share(s, a, b):
    x = [(p, q) for k, p, q in s if a <= k <= b]; t = sum(p + q for p, q in x)
    return (sum(q for _, q in x) / t if t else None), t
def wilson(k, n, z=1.96):
    if not n: return (0, 1)
    p = k / n; d = 1 + z*z/n; c = p + z*z/(2*n); e = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)); return max(0, (c-e)/d), min(1, (c+e)/d)
