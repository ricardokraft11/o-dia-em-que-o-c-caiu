"""As ligações que provam os cinco achados. Escolhidas à mão entre os trechos que contam; o endereço vem da base, pelo jornal e pela captura. Saída: dados/provas.csv (depois: confere_ligacoes.py)."""
from base_regua import *
X = [
 ('daesh','sicn','antes','20151114180245','ficou claro, no comunicado do "Estado Islâmico"'),
 ('daesh','cm','antes','20151124022554','camiões-cisterna do Estado Islâmico na Síria'),
 ('daesh','expresso','antes','20151127180217','Como o Estado Islâmico está a ser bombardeado'),
 ('daesh','sicn','depois','20151121180243','todas as medidas necessárias para lutar contra o Daesh'),
 ('daesh','cm','depois','20151128180212','homem com arma e vídeos do Daesh'),
 ('daesh','expresso','depois','20151208180209','Os planos do Daesh para construir um estado'),
 ('holanda','publico','antes','20190831113041','Como a Holanda ajudou a salvar os portugueses'),
 ('holanda','rr','antes','20191130180517','Holanda Polícia continua a procurar suspeito'),
 ('holanda','dn','antes','20200731174726','o fascínio dos portugueses pela Holanda'),
 ('holanda','publico','depois','20210201203448','Os Países Baixos já acabaram com as ligações'),
 ('holanda','rr','depois','20210208182139','Países Baixos suspendem adoções do estrangeiro'),
 ('holanda','dn','depois','20201215184146','Países Baixos entram em confinamento até 19 de janeiro'),
 ('holanda','rr','o anúncio','20200103180808','Em 2020 Holanda deixa de se chamar Holanda'),
 ('holanda','record','nunca trocou','20240903085850','avançado grego consagrado na Holanda'),
 ('pedofilia','jn','antes','20100611140116','Papa pede perdão por casos de pedofilia na Igreja'),
 ('pedofilia','dn','antes','20100702142925','Padre condenado a quase 20 anos por pedofilia'),
 ('pedofilia','rr','antes','20120206215434','simpósio que decorre em Roma sobre os casos de pedofilia'),
 ('pedofilia','jn','depois','20230307181412','perdão de padres suspeitos de abusos de menores'),
 ('pedofilia','dn','depois','20230302183640','esconder tragédia de abuso sexual de menores'),
 ('pedofilia','rr','depois','20230317034855','no caso dos abusos de menores na Igreja'),
 ('deficientes','publico','antes','20130910161755','projecto que promova mobilidade para deficientes'),
 ('deficientes','dn','antes','20101203160217','Deficientes vão ter linha de crédito para adaptar casas'),
 ('deficientes','rr','antes','20140911170237','destino dos alunos deficientes'),
 ('deficientes','publico','depois','20160505170337','Permitir a pessoas com deficiência que vivam'),
 ('deficientes','dn','depois','20230316185123','continua a ser uma miragem para pessoas com deficiência'),
 ('deficientes','rr','depois','20201203180014','agência de emprego para pessoas com deficiência'),
 ('colaboradores','dn','contratar','20170710','Painhas vai contratar 100 colaboradores'),
 ('colaboradores','sol','contratar','20180311','Efacec quer recrutar 700 colaboradores'),
 ('colaboradores','jeconomico','contratar','20181112','Natixis quer contratar mais 150 colaboradores'),
 ('colaboradores','dn','despedir','20231204174058','vai despedir cerca de 1500 trabalhadores'),
 ('colaboradores','rr','despedir','20230208185018','eBay despede 500 trabalhadores em 24 horas'),
 ('colaboradores','jn','despedir','20190617','Banco Santander vai dispensar 3200 trabalhadores'),
]
n = lambda s: re.sub(r'\s+', ' ', s.replace('\xa0', ' ')); L = []
for par, casa, m, ts, cit in X:
    r = [x for x in C.execute("SELECT ts1,url,trecho,forma FROM t WHERE par=? AND casa=? AND ts1>=? AND ts1<=? AND conta=1", (par, casa, ts, ts + '9')) if n(cit).lower() in n(x[2].replace('«' + x[3] + '»', x[3])).lower()]
    if not r: print('SEM', par, casa, ts, cit); continue
    L.append(dict(achado=par, par=par, casa=casa, jornal=NOME[casa], momento=m, dia=f'{r[0][0][:4]}-{r[0][0][4:6]}-{r[0][0][6:8]}', ts=r[0][0], url=r[0][1], ligacao=liga(r[0][1], r[0][0]), citacao=cit))
grava_csv('provas.csv', L); print(len(L), 'de', len(X))
