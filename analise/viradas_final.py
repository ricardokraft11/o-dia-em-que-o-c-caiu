#!/usr/bin/env python3
"""Virada de cada casa, com intervalo, e as verificações de sensibilidade. Saída: dados/tabelas/viradas.csv e viradas_sensibilidade.csv.
Medida: trechos do dia (sem menus), contados na primeira captura, em páginas iniciais, secções e artigos com data declarada até 30 dias antes.
Ajuste: um degrau binomial numa janela de ±270 dias; cada dia pesa no máximo 40 trechos. Intervalo: 95% de 400 reamostragens dos dias,
alargado até ao dia seguinte à última captura antiga (os dias sem captura ficam dentro do intervalo)."""
from comum import *; import csv
GRUPO = {'expresso':'Impresa','visao':'Impresa','sicn':'Impresa','dn':'Controlinveste','jn':'Controlinveste','tsf':'Controlinveste','ojogo':'Controlinveste','dinheirovivo':'Controlinveste','cm':'Cofina','record':'Cofina','negocios':'Cofina','sabado':'Cofina',
 'tvi':'Media Capital','aeiou':'Media Capital','publico':'Sonae','p3':'Sonae','economico':'Ongoing','rr':'Grupo Renascença','sol':'Newshold, depois outros donos','i':'Lena/Newshold, depois outros donos'}
# procura restrita a um intervalo quando a casa tem lacunas longas ou mais do que um movimento
JANELA = {'record':('20081001','20101231'),'rtp':('20100401','20111231'),'lusa':('20090801','20101231'),'jeconomico':('20110101','20130331'),'negocios':('20180301','20191231'),'sabado':('20180301','20191231'),'cm':('20120401','20131031'),'tsf':('20110601','20121130'),
 'governo':('20110601','20120930'),'presidencia':('20110101','20151231'),'sapo':('20100101','20120630'),'i':('20150601','20160831'),'sol':('20150101','20160331'),'rr':('20170601','20181130'),'dre':('20110601','20121231'),'parlamento':('20110601','20121231'),'uc':('20110101','20121231'),'unl':('20110101','20131231')}
NASCEU = {'observador','nm'}                                    # já nasceram na grafia nova
SEM_VIRADA = {'publico','economico','jangola','pcp','p3','priberam'}
def ajusta(s, k=400):
    g = degrau(s)
    if not g: return None
    w = [x for x in s if mais(g[1], -270) <= x[0] <= mais(g[1], 270)]; lados = [sum(x[1] + x[2] for x in w if (x[0] < g[1]) == q) for q in (True, False)]
    g2 = degrau(w) if len(w) > 6 and min(lados) >= 5 else None      # com menos de 5 trechos de um lado, a vizinhança não decide: vale a janela toda
    if g2: g = g2
    else: w = s
    r = random.Random(1); V = []; H = []
    for _ in range(k):
        q = degrau(sorted(r.choice(w) for _ in w))
        if q: V.append(q[0]); H.append(q[1])
    V.sort(); H.sort(); lo = mais(V[int(.025 * len(V))], 1) if V else mais(g[0], 1); hi = H[int(.975 * len(H)) - 1] if H else g[1]
    return dict(vespera=g[0], dia=g[1], de=min(lo, mais(g[0], 1)), ate=max(hi, g[1]), p0=g[2], p1=g[3])
def serie_filtrada(casa, tipos=('capa', 'secao', 'artigo'), tira=(), so=None, de='20080101', ate='20261231'):
    d = collections.defaultdict(lambda: [0, 0])
    for t, e, tp, dt, ch in DV.execute("SELECT substr(ts1,1,8),est,tipo,data,chave FROM oc WHERE casa=? AND classe='consoante' AND fixo=0 AND ts1>=? AND ts1<=?", (casa, de, ate + '9')):
        if tp not in tipos or ch in tira or (so and ch not in so): continue
        if tp == 'artigo' and (not dt or (dia(t) - dia(dt)).days > 30): continue
        d[t][e == 'n'] += 1
    return sorted((k, *v) for k, v in d.items())
def tudo(casa):
    j = JANELA.get(casa, ('20080101', '20261231')); s = serie_filtrada(casa, de=j[0], ate=j[1]); S = serie_filtrada(casa)
    an = collections.OrderedDict()
    for k, a, n in S: x = an.setdefault(k[:4], [0, 0]); x[0] += a; x[1] += n
    r = dict(casa=casa, anos=an, dias=len(S), g=None if casa in SEM_VIRADA | NASCEU else ajusta(s))
    if r['g']: g = r['g']; r['antes'] = share(s, mais(g['dia'], -90), g['vespera']); r['depois'] = share(s, g['dia'], mais(g['dia'], 90))
    return r
def lista(): return [r[0] for r in DV.execute('SELECT DISTINCT casa FROM pg') if r[0] in CASAS]
def carrega():
    """casa -> linha de dados/tabelas/viradas.csv"""
    return {r['casa']: r for r in csv.DictReader(open(f'{R}/dados/tabelas/viradas.csv', encoding='utf8'))}
def situacao(r):
    c = r['casa']; a = {y: v[1] / sum(v) for y, v in r['anos'].items() if sum(v) >= 20}
    if c in NASCEU: return 'nasceu na grafia nova'
    if c in SEM_VIRADA: return 'manteve a grafia anterior' if c != 'priberam' else 'usa as duas (dicionário)'
    if not r['g']: return 'sem dados bastantes'
    y0 = int(r['g']['dia'][:4]); dep = {y: v for y, v in a.items() if int(y) > y0}
    if any(v < .8 for v in dep.values()): return 'adotou, com oscilações'
    return 'adotou'
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    L = lista(); pag = dict(DV.execute('SELECT casa,count(*) FROM pg GROUP BY 1')); O = []
    with ProcessPoolExecutor(2) as ex: res = list(ex.map(tudo, L))
    for r in res:
        c = r['casa']; g = r['g'] or {}; f = lambda x: '%.3f' % x[0] if x and x[0] is not None else ''
        O.append(dict(casa=c, nome=CASAS[c][0], tipo=CASAS[c][1], grupo=GRUPO.get(c, ''), situacao=situacao(r), ultima_captura_anterior=g.get('vespera', ''), primeira_captura_nova=g.get('dia', ''), intervalo_de=g.get('de', ''), intervalo_ate=g.get('ate', ''),
            dia_da_semana=SEM[dia(g['dia']).weekday()] if g else '', nova_90_dias_antes=f(r.get('antes')), trechos_antes=(r.get('antes') or ('', ''))[1], nova_90_dias_depois=f(r.get('depois')), trechos_depois=(r.get('depois') or ('', ''))[1], paginas_lidas=pag[c], dias_com_dados=r['dias'],
            nova_por_ano=' '.join('%s:%d%%(%d)' % (y, round(100 * n / (a + n)), a + n) for y, (a, n) in r['anos'].items() if a + n >= 10)))
    O.sort(key=lambda x: (x['primeira_captura_nova'] or '9', x['casa']))
    with open(f'{R}/dados/tabelas/viradas.csv', 'w', newline='', encoding='utf8') as f: w = csv.DictWriter(f, O[0].keys()); w.writeheader(); w.writerows(O); f.flush(); os.fsync(f.fileno())
    for o in O: print('%-12s %-24s %s -> %s [%s..%s] %s antes %s/%s depois %s/%s' % (o['casa'], o['situacao'][:24], o['ultima_captura_anterior'], o['primeira_captura_nova'], o['intervalo_de'], o['intervalo_ate'], o['dia_da_semana'][:3], o['nova_90_dias_antes'], o['trechos_antes'], o['nova_90_dias_depois'], o['trechos_depois']))
