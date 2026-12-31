#!/usr/bin/env python3
"""O título da página diz o nome de outra casa? Vê o princípio e o fim do título de cada captura do estudo principal. Só lê. Saída: dados/titulos_outra_casa.csv"""
import collections, csv, os, re, sqlite3, sys
A = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(A))
DV = sqlite3.connect(f'file:{sys.argv[1] if len(sys.argv) > 1 else R + "/dados/bruto/deriva.sqlite"}?mode=ro', uri=True)
N = {'publico': r'P[ÚU]BLICO(?:\.PT)?(?!\w)', 'dn': r'(?i:diário de notícias)|DN\b(?!A)', 'jn': r'(?i:jornal de notícias)|JN\b', 'expresso': r'(?i:expresso)\b', 'cm': r'(?i:correio da manh)', 'sol': r'(?:SOL|Sol|Jornal SOL)\b', 'i': r'(?:Jornal i|iOnline|ionline)\b', 'observador': r'Observador\b', 'record': r'(?:Record|:\.: Jornal Record)\b', 'abola': r'(?i:a bola|abola)\b', 'ojogo': r'O J(?:ogo|OGO)\b',
 'negocios': r'(?:Jornal de Neg|Neg(?:ó|Ã³)cios: Cota|Neg(?:ó|Ã³)cios$|Jornal de negócios online)', 'economico': r'(?:Económico$|Economico$|Diário Económico|DiarioEconomico)', 'jeconomico': r'(?:O )?Jornal Econ[óo]mico|O(?:JE|je)\b', 'rtp': r'RTP\b', 'tsf': r'TSF\b', 'rr': r'(?:Rádio )?Renascença\b', 'tvi': r'TVI(?:24)?\b|CNN Portugal', 'sicn': r'SIC\b', 'visao': r'(?:Vis[ãa]o|VISÃO)\b', 'sabado': r'S[áÁ](?:bado|BADO)\b(?!,? \d)', 'sapo': r'(?:SAPO|Sapo)\b', 'aeiou': r'(?:IOL|Portal IOL|Diário IOL)\b', 'nm': r'Not[íi]cias ao Minuto', 'dinheirovivo': r'Dinheiro Vivo', 'lusa': r'(?:Lusa|LUSA)\b'}
N = {k: re.compile(v) for k, v in N.items()}; SEP = re.compile(r'\s(?:[-–—|>»]|::)\s'); k = collections.Counter(); tot = collections.Counter(); ex = {}
for c, u, ts, t in DV.execute('SELECT casa,url,ts,titulo FROM pg ORDER BY ts'):
    h = re.sub(r'^www\.', '', re.sub(r'^https?://', '', u).split('/')[0]).split(':')[0]; tot[c, h, ts[:4]] += 1; P = [x.strip() for x in SEP.split(t or '')]; P = {P[0], P[-1]}
    if c in N and any(N[c].match(x) for x in P): continue
    for d, rx in N.items():
        if d != c and any(rx.match(x) for x in P): k[c, h, ts[:4], d] += 1; ex.setdefault((c, h, ts[:4], d), (ts, u, t))
L = [dict(casa=c, endereco=h, ano=y, titulo_de=d, paginas=v, de=tot[c, h, y], parte='%.3f' % (v / tot[c, h, y]), exemplo_ts=ex[c, h, y, d][0], exemplo_url=ex[c, h, y, d][1], exemplo_titulo=ex[c, h, y, d][2]) for (c, h, y, d), v in k.items()]; L.sort(key=lambda x: -x['paginas'])
with open(f'{A}/dados/titulos_outra_casa.csv', 'w', newline='', encoding='utf8') as f: w = csv.DictWriter(f, L[0].keys()); w.writeheader(); w.writerows(L)
for l in L:
    if l['paginas'] >= 3: print(l['casa'], l['endereco'], l['ano'], '->', l['titulo_de'], f"{l['paginas']}/{l['de']}", '|', l['exemplo_ts'][:8], l['exemplo_url'][:70], '|', l['exemplo_titulo'][:80])
