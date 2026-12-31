#!/usr/bin/env python3 -I
"""Deriva os pares grafia anterior -> grafia do Acordo por regra e confirma cada um nas duas listas
do Projecto Natura (Universidade do Minho): a forma anterior tem de existir SÓ na lista pré-Acordo e a nova
tem de existir na lista pós-Acordo. Saída: dados/tabelas/pares.csv"""
import csv, lzma, os, re, collections
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def le(n): return {l.split('/')[0].strip() for l in lzma.open(f'{R}/dados/bruto/natura/wordlist-{n}-latest.txt.xz', 'rt', encoding='latin1')}
AO, PRE = le('ao'), le('preao')
SUBS = [('cç','ç','cç>ç'),('cc','c','cc>c'),('ct','t','ct>t'),('pç','ç','pç>ç'),('pt','t','pt>t'),('pc','c','pc>c')]
AC = [('êe','ee','êem>eem'),('ói','oi','ói>oi')]
def novas(w):
    s = {(w, '')}
    for a, b, r in SUBS + AC:
        for x, rr in list(s):
            if a in x: s.add((x.replace(a, b), (rr + '+' + r).strip('+')))
    if '-' in w:
        s.add((w.replace('-', ' '), 'hífen')); p = w.split('-')
        s.add((''.join(p), 'hífen'))
        if len(p) == 2 and p[1][:1] in 'rs': s.add((p[0] + p[1][0] + p[1], 'hífen'))
    return {(x, r) for x, r in s if x != w and r}
linhas = []; dupla = []; motivo = collections.Counter()
for w in sorted(PRE):
    if not w or w[0].isupper(): continue
    if not re.search('cç|cc|ct|pç|pt|pc|êe|ói|-', w): continue
    cand = [(n, r) for n, r in novas(w) if (n in AO) or (r == 'hífen' and ' ' in n and w not in AO and all(t in AO for t in n.split()) and w.count('-') >= 2)]
    if not cand: continue
    if w in AO:
        for n, r in cand:
            if r != 'hífen': dupla.append((w, n, r, 'grafia dupla ou inalterada'))
        continue
    n, r = max(cand, key=lambda c: (c[0] not in PRE, -len(c[1])))
    amb = 'sim' if n in PRE else 'não'
    linhas.append((w, n, r, amb))
print('pares limpos', sum(l[3] == 'não' for l in linhas), 'nova já existia', sum(l[3] == 'sim' for l in linhas), 'duplas', len(dupla))
print(collections.Counter(l[2] for l in linhas).most_common(12))
print([l[:2] for l in linhas if l[3] == 'sim' and '-' not in l[0]][:150])
for w in ('acção','director','facto','sector','óptimo','baptismo','projecto','acto','actual','recepção','espectador','característica','fim-de-semana','auto-estrada','vêem','jóia','perspectiva','aspecto','contacto','expectativa','actor','acta','pára','excepção','Egipto','heróico','co-produção','anti-semita','rectificação','ruptura','súbdito','subtil','amnistia','peremptório','sumptuoso','contracção','corrupção','convicção','ficção','intelectual','concepção'):
    print(w, 'PRE' if w in PRE else '-', 'AO' if w in AO else '-', [l for l in linhas if l[0] == w] or [d for d in dupla if d[0] == w])
with open(f'{R}/dados/tabelas/pares.csv', 'w', newline='') as f:
    c = csv.writer(f); c.writerow(['anterior', 'nova', 'regra', 'nova_ja_existia_com_outro_sentido', 'estado'])
    for l in linhas: c.writerow([*l, 'par'])
    for w, n, r, m in dupla: c.writerow([w, n, r, 'sim' if n in PRE else 'não', m])
    f.flush(); os.fsync(f.fileno())
