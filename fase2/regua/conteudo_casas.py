#!/usr/bin/env python3
"""O texto da página diz de que jornal é? Para cada captura das 27 casas de imprensa, procura o nome da própria casa e o das outras no texto inteiro.
Suspeita: páginas em que o nome da casa nunca aparece e o de outra aparece 2 vezes ou mais. Só lê as respostas guardadas. Saída: dados/conteudo_casas.csv (por endereço e ano) e dados/conteudo_suspeitas.csv
uso: conteudo_casas.py parte partes"""
import collections, csv, json, os, re, sqlite3, sys
A = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(A)); sys.path.insert(0, f'{R}/coleta'); sys.path.insert(0, A)
import rede; from casas import CASAS, casa_certa; import html
N = {'publico': r'P[ÚU]BLICO|Público\b(?! e)|publico\.pt|Publico\.PT', 'p3': r'\bP3\b|P[ÚU]BLICO|Público', 'dn': r'(?i:diário de notícias)|\bDN\b|dn\.pt', 'jn': r'(?i:jornal de notícias)|\bJN\b|jn\.pt', 'expresso': r'(?i:expresso)', 'cm': r'(?i:correio da manh)|\bCM\b|cmjornal', 'sol': r'\bSOL\b|\bSol\b', 'i': r'(?i:ionline|jornal i\b|\bi online|inevit[aá]vel)|\bi\b', 'observador': r'(?i:observador)', 'record': r'(?i:record)', 'abola': r'(?i:a ?bola)', 'ojogo': r'(?i:o ?jogo)',
 'negocios': r'(?i:jornal de neg|negocios\.pt|negócios online|canal de negócios|assine o negócios)|Negócios', 'economico': r'Económico|ECONÓMICO|Economico', 'jeconomico': r'(?i:jornal econ[óo]mico|\boje\b)', 'rtp': r'\bRTP', 'tsf': r'\bTSF', 'rr': r'Renascença|\bRR\b', 'tvi': r'\bTVI|CNN Portugal|IOL', 'sicn': r'\bSIC\b', 'visao': r'(?i:vis[ãa]o)', 'sabado': r'S[ÁA]BADO|Sábado', 'sapo': r'(?i:sapo)', 'aeiou': r'\bIOL\b|(?i:portugal ?diário)', 'nm': r'(?i:ao minuto)', 'dinheirovivo': r'(?i:dinheiro ?vivo)', 'lusa': r'(?i:lusa)'}
FORTE = {'publico': r'publico\.pt|Publico\.PT|PÚBLICO', 'dn': r'(?i:diário de notícias)', 'jn': r'(?i:jornal de notícias)', 'expresso': r'expresso\.(?:pt|sapo|clix)', 'cm': r'(?i:correio da manhã)', 'sol': r'Jornal SOL|sol\.(?:pt|sapo)', 'i': r'(?i:ionline|jornal i\b)', 'observador': r'Observador', 'record': r'(?i:jornal record)|record\.(?:pt|xl)', 'abola': r'A BOLA|abola\.pt', 'ojogo': r'O JOGO|ojogo\.pt', 'negocios': r'(?i:jornal de negócios|assine o negócios|negocios\.pt)', 'economico': r'(?i:diário económico|económico tv|economico logo)', 'jeconomico': r'(?i:jornal económico|oje\.pt)', 'rtp': r'\bRTP', 'tsf': r'\bTSF', 'rr': r'Renascença', 'tvi': r'\bTVI', 'sicn': r'SIC Notícias', 'visao': r'VISÃO|visao\.(?:pt|sapo)', 'sabado': r'SÁBADO|Revista Sábado|sabado\.pt', 'nm': r'Notícias ao Minuto', 'dinheirovivo': r'Dinheiro Vivo', 'lusa': r'Agência Lusa'}
N = {k: re.compile(v) for k, v in N.items()}; FORTE = {k: re.compile(v) for k, v in FORTE.items()}
B = sqlite3.connect(f'file:{R}/dados/bruto/deriva.sqlite?mode=ro', uri=True); parte, partes = map(int, sys.argv[1:3]); P = collections.defaultdict(dict)
for c, u, ts, r, t in B.execute('SELECT casa,url,ts,resp,titulo FROM pg'):
    if c in N and r % partes == parte: P[r][u, ts] = (c, t or '')
T = collections.Counter(); S = collections.Counter(); X = []
for r, D in P.items():
    for i in json.loads(rede.abre(rede.C.execute('SELECT corpo FROM resp WHERE rowid=?', (r,)).fetchone()[0]))['response_items']:
        q = D.get((i['originalURL'], i['tstamp']))
        if not q: continue
        c, t = q; s = html.unescape(re.sub(r'<[^>]+>', '', i['snippet'])); u, ts = i['originalURL'], i['tstamp']; h = re.sub(r'^www\.', '', u.split('://')[1].split('/')[0]).split(':')[0]; k = c, h, ts[:4]; T[k] += 1
        if N[c].search(s) or N[c].search(t): continue
        S[k] += 1; o = collections.Counter({d: len(rx.findall(s)) for d, rx in FORTE.items() if d != c}); m = [(d, n) for d, n in o.most_common(2) if n >= 2]
        X.append(dict(casa=c, endereco=h, ts=ts, url=u, titulo=t[:120], palavras=len(s.split()), outra=m[0][0] if m else '', vezes=m[0][1] if m else 0, casa_certa=casa_certa(c, u, ts, t) or 'nenhuma', comeco=re.sub(r'\s+', ' ', s)[:160]))
def g(n, L):
    with open(f'{A}/dados/{n}', 'w', newline='', encoding='utf8') as f: w = csv.DictWriter(f, L[0].keys()); w.writeheader(); w.writerows(L)
g(f'conteudo_casas_{parte}.csv', [dict(casa=k[0], endereco=k[1], ano=k[2], paginas=v, sem_o_nome=S[k]) for k, v in sorted(T.items())]); g(f'conteudo_suspeitas_{parte}.csv', X); print(parte, sum(T.values()), 'páginas,', len(X), 'sem o nome da casa')
