#!/usr/bin/env python3
"""Números das notas ortográficas. No i e na Visão: artigos com a nota «escrito ao abrigo do Acordo Ortográfico», quantos a atribuem à Lusa, grafia do corpo do texto antes da nota, e o que acontece à nota quando a casa muda.
Nas casas que adotaram: páginas com «escreve segundo a antiga ortografia». Saída: dados/tabelas/notas_por_casa.csv e ecrã."""
from comum import *; import csv
N = sqlite3.connect(f'file:{R}/dados/bruto/notas.sqlite?mode=ro', uri=True)
RX = re.compile(r'(?i)(ao abrigo do|nos termos do) (novo )?Acordo'); LU = re.compile(r'(?i)aplicado pela ag[êe]ncia Lusa|\bLusa\b')
VE = re.compile(r'(?i)(escrev|escrit)[^.]{0,30}(antiga ortografia|antiga grafia|antigo acordo ortogr|ortografia antiga)')
O = []
for casa in ('i', 'visao', 'sapo', 'lusa', 'expresso'):
    L = sorted(set(N.execute("SELECT ts,url FROM n WHERE casa=? AND tipo='nova'", (casa,)).fetchall())); tot = lusa = a = n = aplic = 0; dias = []; us = set()
    for t, u in L:
        r = DV.execute('SELECT resp FROM pg WHERE ts=? AND url=? AND casa=?', (t, u, casa)).fetchone(); x = r and texto(r[0], u, t); m = x and RX.search(x)
        if not m or u in us: continue
        us.add(u); tot += 1; dias.append(t[:8]); lusa += bool(LU.search(x[max(0, m.start() - 300):m.end() + 80])); aplic += 'aplicado pela ag' in x[m.start():m.end() + 80]
        for w in TOK.finditer(x[max(0, m.start() - 1500):m.end()]):
            f = forma(w[0].lower())
            if f and f[0] == 'consoante': a += f[2] == 'a'; n += f[2] == 'n'
    dep = DV.execute("SELECT count(*) FROM pg WHERE casa=? AND tipo='artigo' AND ts>?", (casa, max(dias) + '9')).fetchone()[0]
    O.append([casa, 'escrito ao abrigo do Acordo', tot, aplic, lusa, min(dias), max(dias), a, n, dep]); print(*O[-1])
for casa, in N.execute("SELECT DISTINCT casa FROM n WHERE tipo='velha'").fetchall():
    us = {}
    for t, u, tr in N.execute("SELECT ts,url,trecho FROM n WHERE casa=? AND tipo='velha' ORDER BY ts", (casa,)):
        if VE.search(tr): us.setdefault(u, (t, tr))
    if us: d = sorted(v[0][:8] for v in us.values()); O.append([casa, 'segundo a antiga ortografia', len(us), '', '', d[0], d[-1], '', '', '']); print(*O[-1][:7], '|', list(us.items())[0][0][:90])
with open(f'{R}/dados/tabelas/notas_por_casa.csv', 'w', newline='', encoding='utf8') as f:
    w = csv.writer(f); w.writerow('casa nota paginas atribuem_o_acordo_a_lusa com_Lusa_perto primeira_captura ultima_captura corpo_grafia_anterior corpo_grafia_nova artigos_lidos_depois_da_ultima'.split()); w.writerows(O); f.flush(); os.fsync(f.fileno())
if __name__ == '__main__':
    k = collections.Counter()
    for t, u in DV.execute("SELECT substr(ts,1,6),url FROM pg WHERE casa='i' AND ts>='201509' AND ts<'201604'"): k[t, re.sub(r'https?://(www\.)?', '', u).split('/')[0] + ('/artigos' if '/artigos/' in u else '/artigo' if '/artigo/' in u else '')] += 1
    print(sorted(k.items()))
