#!/usr/bin/env python3
"""site-dados/veiculos.json, anuncios.json e metodo.json, a partir das tabelas já prontas. Nada aqui é digitado à mão, salvo as regras escritas neste ficheiro.
Uso: python3 gera_site.py"""
from comum import *; import csv
from viradas_final import carrega, serie_filtrada, NASCEU, GRUPO
TAB = f'{R}/dados/tabelas'
def le(n): return list(csv.DictReader(open(f'{TAB}/{n}', encoding='utf8')))
# datas anunciadas com dia certo; só passam a `data_para_mostrar` se caírem no intervalo medido (com um dia de folga)
ANUNCIO = {'record':'20090116','lusa':'20100130','expresso':'20100626','rtp':'20110101','portoeditora':'20110301','dn':'20120101','parlamento':'20120101','dre':'20120101','governo':'20120101','cm':'20130101','negocios':'20190101','sabado':'20190101','sicn':'20100608'}
SITUA = {'publico':'recusou','p3':'recusou','economico':'manteve','jangola':'manteve','pcp':'manteve','priberam':'usa as duas'}
NOTAS = {'record':'Mudou em duas fases, como avisou: de maio a dezembro de 2009 usou as duas grafias (cerca de dois terços na nova); a partir de maio de 2010, 88% ou mais na nova.',
 'sol':'Mudança gradual no verão de 2015; vale o intervalo.','visao':'Mudança gradual entre maio e junho de 2010; a 28/6/2010 a própria revista escreveu que já tinha mudado.',
 'sicn':'O grupo anunciou 8/6/2010; o sítio na Internet só mudou em janeiro de 2012.','lusa':'O Arquivo.pt não tem capturas da Lusa entre 27/12/2009 e 22/3/2010.','sapo':'Portal com textos de várias origens; mudança gradual em 2011.',
 'economico':'Anunciou que mudaria em 2010; deixou de se publicar em 2016 na grafia anterior.','pcp':'O sítio mantém a grafia anterior; os projetos de lei ali publicados em novembro de 2013 estão na nova.',
 'publico':'Decidiu não adotar (editorial de 30/12/2009).','p3':'Suplemento do Público.'}
MINIMO = 20                                                     # trechos exigidos de cada lado para se falar de um dia
def larg(a, b): return (dia(b) - dia(a)).days
def veiculo(r):
    c = r['casa']; s = serie_filtrada(c); an = {}
    for k, a, n in s: x = an.setdefault(k[:4], [0, 0]); x[0] += a; x[1] += n
    o = dict(id=c, nome=r['nome'], tipo=r['tipo'], site=CASAS[c][2][0], paginas=int(r['paginas_lidas']), dias=int(r['dias_com_dados']), anos={y: v for y, v in an.items() if sum(v)})
    if GRUPO.get(c): o['grupo'] = GRUPO[c]
    if c in NOTAS: o['nota'] = NOTAS[c]
    if c in SITUA: o['situacao'] = SITUA[c]; return o
    if c in NASCEU: o['situacao'] = 'nasceu na grafia nova'; return o
    v, d = r['ultima_captura_anterior'], r['primeira_captura_nova']; na, nd = int(r['trechos_antes'] or 0), int(r['trechos_depois'] or 0)
    if not d: o['situacao'] = 'sem dados bastantes'; return o
    pa, pd = share(s, mais(d, -90), v), share(s, d, mais(d, 90))
    if na >= MINIMO and pa[0] is not None and pa[0] > .5: o.update(situacao='adotou', ja_nova_em=s[0][0], nota='A primeira captura com texto legível já está na grafia nova; o dia não se pode medir.'); return o
    o.update(situacao='adotou', vespera=v, dia=d, intervalo=[r['intervalo_de'], r['intervalo_ate']])
    l = larg(*o['intervalo']); o['certeza'] = 'dia' if larg(v, d) <= 1 and l <= 6 else 'dias' if l <= 14 else 'semanas' if l <= 62 else 'meses'
    o['antes'] = [round(pa[0], 3) if pa[0] is not None else None, pa[1]]; o['depois'] = [round(pd[0], 3) if pd[0] is not None else None, pd[1]]
    a30, d30 = share(s, mais(d, -30), v), share(s, d, mais(d, 30))
    if min(a30[1], d30[1]) >= MINIMO: o['forma'] = 'corte' if a30[0] <= .2 and d30[0] >= .7 else 'rampa'; o['trinta_dias'] = [round(a30[0], 3), a30[1], round(d30[0], 3), d30[1]]
    if c == 'record': o['forma'] = 'rampa'                    # sem capturas nos 30 dias antes; a série trimestral mostra as duas fases
    # oscila: algum ano depois do da virada com menos de 70% de grafia nova e pelo menos 50 trechos
    osc = {y: round(n / (a + n), 2) for y, (a, n) in an.items() if int(y) > int(d[:4]) and a + n >= 50 and n / (a + n) < .7}
    if osc: o['situacao'] = 'oscila'; o['anos_de_oscilacao'] = osc
    x = ANUNCIO.get(c); bate = x and mais(o['intervalo'][0], -1) <= x <= o['intervalo'][1]
    if x: o['anunciada'] = x; o['anunciada_compativel'] = bool(bate)
    if bate: m, og = x, 'anunciada, dentro do intervalo medido'
    elif na >= MINIMO and nd >= MINIMO and o['certeza'] in ('dia', 'dias'): m, og = d, 'medida'
    elif na >= 100 and nd >= 100 and o['certeza'] == 'semanas': m, og = d, 'melhor estimativa; mostrar também o intervalo'
    else: m = None; og = 'só o intervalo'
    if m: o['data_para_mostrar'] = m; o['dia_da_semana'] = SEM[dia(m).weekday()]
    o['origem_da_data'] = og
    return o
def anuncios():
    return [dict(id=r['casa'], nome=r['nome'], data=r['data_do_anuncio'], prometida=r['data_prometida'] or None, citacao=r['citacao'], origem=r['origem'], url=r['url']) for r in le('anuncios.csv')]
def metodo(V):
    um = lambda q, *a: DV.execute(q, a).fetchone()[0]
    A = le('amostra_200.csv'); ok = sum(r['veredito'].startswith('certo') for r in A); S = le('viradas_sensibilidade.csv')
    fora = tot = 0
    for r in S:
        for k, v in r.items():
            if k in ('casa', 'intervalo_de', 'intervalo_ate', 'tudo') or not v: continue
            tot += 1; fora += not (r['intervalo_de'] <= v <= r['intervalo_ate'])
    neg = DV.execute("SELECT sum(est='n'),count(*) FROM oc WHERE classe='consoante' AND fixo=0 AND ts1<'20081001'").fetchone()
    ini, fim = rede.C.execute('SELECT min(quando),max(quando) FROM resp').fetchone()
    return dict(recolha=[ini, fim], fonte='https://arquivo.pt/textsearch', casas=len(V), paginas=um('SELECT count(*) FROM pg'), dias_de_captura=um('SELECT count(*) FROM (SELECT DISTINCT casa,substr(ts,1,8) FROM pg)'),
        primeira=um('SELECT min(ts) FROM pg')[:8], ultima=um('SELECT max(ts) FROM pg')[:8],
        trechos_anterior=um("SELECT count(*) FROM oc WHERE classe='consoante' AND fixo=0 AND est='a'"), trechos_nova=um("SELECT count(*) FROM oc WHERE classe='consoante' AND fixo=0 AND est='n'"),
        palavras_sensiveis=um("SELECT count(DISTINCT chave) FROM oc WHERE classe='consoante'"),
        amostra=dict(lidas=len(A), certas=ok, limite_inferior_95=round(1 - .05 ** (1 / len(A)) if ok < len(A) else .025 ** (1 / len(A)), 4)),
        controlo_negativo=dict(ate='2008-09-30', trechos=neg[1], grafia_nova=neg[0]), sensibilidade=dict(variantes=tot, fora_do_intervalo=fora),
        regras=REGRAS, erros_conhecidos=ERROS)
REGRAS = ['Contam-se só as palavras cuja grafia muda com o Acordo de 1990 pela queda de c ou p não pronunciados (acção/ação, óptimo/ótimo), confirmadas em listas de antes e de depois do Acordo. Ficam de fora as que admitem duas formas em Portugal, os nomes próprios e as marcas.',
 'Um trecho é a palavra com as três anteriores e as três seguintes. Cada trecho conta uma vez, no dia da primeira captura; assim, uma notícia que fica semanas na página não pesa mais do que as outras.',
 'Menus, rodapés e formulários ficam à parte: texto que se mantém mais de 45 dias, ou que se repete em seis ou mais contextos.',
 'Artigos só contam se a data que declaram estiver a 30 dias ou menos da captura.',
 'O dia da virada é o do degrau que melhor separa um período do outro (máxima verosimilhança, com cada dia a pesar no máximo 40 trechos). O intervalo vem de 400 reamostragens dos dias e inclui os dias sem captura.',
 'A data anunciada pela casa só aparece como data da virada quando cai dentro do intervalo medido.']
ERROS = ['O Arquivo.pt não guarda todos os dias de todas as casas; onde há lacuna, o intervalo alarga e a página diz-o.', 'Mede-se o sítio na Internet, não o jornal impresso nem a emissão.',
 'Páginas republicadas e textos de agência trazem a grafia de quem os escreveu, na data em que os escreveu.', 'O texto extraído pelo Arquivo.pt não inclui o título técnico da página e pode colar palavras.',
 'Citações, comentários de leitores e nomes de entidades não foram retirados; a parte que lhes cabe está em restos.json.']
if __name__ == '__main__':
    V = [veiculo(r) for r in carrega().values()]
    print('veiculos', grava('site-dados/veiculos.json', V), 'anuncios', grava('site-dados/anuncios.json', anuncios()))
    for o in V: print('%-12s %-22s %s %s %-8s %-6s %s %s | %s %s %s' % (o['id'], o['situacao'], o.get('vespera', '-'), o.get('dia', '-'), o.get('certeza', '-'), o.get('forma', '-'), o.get('data_para_mostrar', '-'), o.get('origem_da_data', o.get('ja_nova_em', '')), o.get('antes'), o.get('depois'), o.get('anos_de_oscilacao', '')))
    m = metodo(V); print('metodo', grava('site-dados/metodo.json', m)); print({k: v for k, v in m.items() if k not in ('regras', 'erros_conhecidos')})
