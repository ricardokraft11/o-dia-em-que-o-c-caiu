#!/usr/bin/env python3
"""Véspera e dia seguinte de cada virada. Para cada casa: capturas da página inicial (ou de secção) mais próximas do dia,
com trecho <= 200 caracteres, posição da palavra e ligação. `par` = a MESMA palavra nas duas grafias, o mais perto possível do dia."""
from comum import *
CORES = 'acção acções actual actuais director directora projecto projectos selecção objectivo objectivos activos activo actor actriz electrónica electricidade eléctrico óptimo colectivo colectiva directo directa protecção redacção adopção espectáculo espectáculos afectados afecta correcção arquitecto arquitectura excepção facturas factura tecto baptizado Egipto inspecção eleições efectivos actividade actividades actualidade'.split()
def recorte(t, i, f, m=190):
    """Recorte de até 200 caracteres em redor da palavra, sem cortar palavras. Devolve (trecho, posição, tamanho)."""
    e = max(0, i - (m - len(f)) // 2); d = min(len(t), e + m)
    if e: e = t.find(' ', e, i) + 1 or e
    if d < len(t): d = t.rfind(' ', i + len(f), d) if t.rfind(' ', i + len(f), d) > 0 else d
    return t[e:d], i - e, len(f)
def ocorr(pag, est, fixos):
    """Ocorrências vivas (não menu) de uma página: [(chave, forma, posição no texto)]."""
    t = texto(pag[3], pag[0], pag[1]); o = []
    for m in TOK.finditer(t):
        f = forma(m[0].lower())
        if not f or f[0] != 'consoante' or f[2] != est: continue
        w = t[max(0, m.start() - 40):m.end() + 40].lower()
        v = [x.lower() for x in TOK.findall(t[m.end():m.end() + 60])[:2]]
        if (m[0].lower(), ' '.join(v)) in fixos: continue
        o.append((f[1], m[0], m.start()))
    return t, o
def fixos(casa):
    s = set()
    for f, tr in DV.execute("SELECT forma,trecho FROM oc WHERE casa=? AND fixo=1 AND classe='consoante'", (casa,)):
        s.add((f.lower(), ' '.join(tr.split('»')[1].split()[:2]).lower()))
    return s
PEN = {'capa': 0, 'secao': 3, 'artigo': 6}
RUIM = re.compile(r'coment|forum|cotac|cota[cç]|bolsa|quote|rss|feed|print|login|registo|pesquisa|search', re.I)
def lado(casa, de, ate, est, fx, ordem, k=6):
    """Páginas da casa em que só (ou quase só) aparece a grafia `est`, da mais próxima do dia para a mais distante; a página inicial tem preferência."""
    cond = 'a>0 AND a>=3*n' if est == 'a' else 'n>0 AND n>=2*a'
    ps = [p for p in DV.execute(f"SELECT url,ts,tipo,resp,data FROM pg WHERE casa=? AND ts>=? AND ts<? AND {cond} ORDER BY ts", (casa, de, ate)) if not RUIM.search(p[0]) and (p[2] != 'artigo' or (p[4] and (dia(p[1]) - dia(p[4])).days <= 2))]
    alvo = dia(ate) - D.timedelta(1) if ordem == 'DESC' else dia(de)
    ps.sort(key=lambda p: (abs((dia(p[1]) - alvo).days) + PEN[p[2]], p[1] if ordem == 'ASC' else -int(p[1]))); out = []; dias = set()
    for p in ps:
        if p[1][:8] in dias: continue
        t, o = ocorr(p, est, fx)
        o = [x for x in o if not COMPANHIA.search(t[max(0, x[2] - 60):x[2] + 60])]
        if o: out.append((p, t, o)); dias.add(p[1][:8])
        if len(out) >= k: break
    return sorted(out, key=lambda x: x[0][1], reverse=ordem == 'DESC')
# contexto que denuncia comentário de leitor, cotação ou nome de empresa: não serve de prova
COMPANHIA = re.compile(r'coment[aá]rio|denunciar|Reactive|Actelion|pontos , |seguir utilizador|S\.A\.|Lda|EUR |[oO] Actual\b|Actual do Expresso|Actual,? suplemento|suplemento Actual', re.I)
def conserta(s):
    """Desfaz a codificação partida de algumas capturas ("trÃªs dias Ã Irlanda" -> "três dias à Irlanda"). A página arquivada mostra-a como está."""
    s = re.sub('Ã([\u0080-\u00bf])', lambda m: chr(ord(m[1]) + 64), s)
    for a, b in (('â€œ', '“'), ('â€\u009d', '”'), ('â€™', '’'), ('â€“', '–'), ('Â«', '«'), ('Â»', '»'), ('â€\ufffd', '”'), ('Ã s ', 'às '), ('Ã ', 'à '), ('Â\u00a0', ' '), ('Â ', ' ')): s = s.replace(a, b)
    return re.sub(' {2,}', ' ', s)
def item(p, t, o):
    if PARTIDO.search(t): x, y = conserta(t[:o[2]]), conserta(t[o[2]:]); t, o = x + y, (o[0], o[1], len(x))
    tr, i, n = recorte(t, o[2], o[1]); return dict(data=p[1][:8], hora=p[1][8:12], palavra=o[1], trecho=tr, pos=i, tam=n, tipo=p[2], url=liga(p[0], p[1]))
def provas(casa, D0, D1, span=60):
    fx = fixos(casa); A = lado(casa, mais(D0, -span), mais(D0, 1), 'a', fx, 'DESC'); N = lado(casa, D1, mais(D1, span), 'n', fx, 'ASC')
    ordem = lambda o: (CORES.index(o[0]) if o[0] in CORES else 99, not o[1].islower())
    ka = {}; kn = {}
    for r, (p, t, os_) in enumerate(A):
        for o in os_: ka.setdefault(o[0], (r, p, t, o))
    for r, (p, t, os_) in enumerate(N):
        for o in os_: kn.setdefault(o[0], (r, p, t, o))
    com = sorted(set(ka) & set(kn), key=lambda c: (ka[c][0] + kn[c][0], CORES.index(c) if c in CORES else 99))
    r = dict(antes=[item(p, t, min(o, key=ordem)) for p, t, o in A[:3]], depois=[item(p, t, min(o, key=ordem)) for p, t, o in N[:3]])
    if com: c = com[0]; r['par'] = dict(palavra=[c, ANT[c]], antes=item(*ka[c][1:]), depois=item(*kn[c][1:]))
    return r
if __name__ == '__main__':
    import viradas_final; V = viradas_final.carrega(); arg = [x for x in sys.argv[1:] if x != 'grava']; O = {}
    for c in arg or [c for c, v in V.items() if v['primeira_captura_nova']]:
        v = V[c]; r = provas(c, v['ultima_captura_anterior'], v['primeira_captura_nova']); O[c] = r
        if not r['antes'] or not r['depois']: print('#', c, 'SEM PROVA', len(r['antes']), len(r['depois'])); continue
        print('#', c, v['ultima_captura_anterior'], v['primeira_captura_nova'])
        for k in ('antes', 'depois'):
            for x in r[k][:2] + ([r['par'][k]] if r.get('par') else []): print('  ', k[:3], x['data'], x['tipo'], x['palavra'], '|', x['trecho'][max(0, x['pos'] - 60):x['pos'] + 60])
    if 'grava' in sys.argv: print('bytes', grava('site-dados/provas.json', O))
