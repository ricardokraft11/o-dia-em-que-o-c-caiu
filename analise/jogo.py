#!/usr/bin/env python3
"""site-dados/trechos-jogo.json: 30 trechos escolhidos à mão entre os candidatos de jogo_cand.py. Cada um é procurado, letra a letra, no texto arquivado; se não estiver lá, o programa pára.
Sem nomes de pessoas comuns (há dois treinadores de futebol, só pelo apelido ou pelo clube)."""
from comum import *
T = [  # casa, instante, começo, fim, palavra que entrega, o que ela diz
('sol','20070816165429','só começa a ganhar forma','com os actores.','actores','Grafia anterior: antes de 2009 nenhuma casa medida escrevia de outro modo.'),
('economico','20070604161037','O Instituto revela ainda','à excepção do comércio.','excepção','Grafia anterior. O Diário Económico nunca mudou: fechou em 2016 a escrever assim.'),
('rr','20070324051653','O relatório agora divulgado detecta','gestores','detecta','Grafia anterior. A Renascença só mudou em fevereiro de 2018.'),
('tsf','20070922055205','O ex-treinador do Chelsea','clube português.','selecção','Grafia anterior, e um treinador que acabava de sair do Chelsea.'),
('tvi','20080108063736','A reforma está em marcha','funcionários públicos.','directamente','Duas consoantes numa linha: afectar e directamente.'),
('sol','20081021135842','Acer pondera acção judicial','Governo português','acção','A palavra que dá nome a esta página.'),
('expresso','20090520161822','Estive a reflectir','insulto político.','reflectir','Grafia anterior: faltava um ano para o Expresso mudar.'),
('governo','20090624183308','o Governo decidiu que','mínimo das refeições','lectivo','O Estado mudou mais tarde do que vários jornais: só no fim de 2011 e em janeiro de 2012.'),
('publico','20090904131443','a história aconselha','muita prudência.','actual','Grafia anterior, em plena crise financeira. O Público manteve-a.'),
('record','20100405144733','vincando a ideia','das águias.','objetivo','Grafia nova já em abril de 2010: das casas medidas, só o Record e a Lusa a usavam.'),
('negocios','20100627140106','Mas agora a tranquilidade','quedas acentuadas.','acções','No mesmo fim de semana o Expresso mudou; o Negócios esperou até janeiro de 2019.'),
('sabado','20110306210209','provavelmente o factor decisivo','puramente árabe.','directa','A Primavera Árabe na grafia anterior.'),
('expresso','20110606150214','Veja tudo nas imagens','a atualidade.','atualidade','Grafia nova: a manhã seguinte às legislativas de 5 de junho de 2011.'),
('visao','20110722150226','A vida dos portugueses é afetada','de "lixo"?','afetada','Grafia nova: a Visão mudou em junho de 2010.'),
('negocios','20111201160225','O objectivo é "assegurar','este mecanismo.','objectivo','Grafia anterior num jornal de economia, em plena intervenção da troika.'),
('dn','20120116160243','um entomologista australiano','tipo de mosca.','batizar','O p também caiu. O DN tinha mudado quinze dias antes.'),
('tsf','20120125175355','Em articulação com diferentes','a nível local','actuam','Grafia anterior: a TSF mudaria poucas semanas depois.'),
('rr','20120305222952','Após a partida, Jesus disse','"porque não quis".','infracção','Grafia anterior quando RTP, SIC Notícias e TVI24 já tinham mudado.'),
('cm','20121231','Administrador do BES vendeu','acções do banco','acções','Último dia do ano, última véspera: o Correio da Manhã mudou nos dias seguintes.'),
('publico','20130807160318','a floresta em perigo','tempo real.','activos','2013 e grafia anterior: o Público decidiu, em 2009, não adotar o Acordo.'),
('economico','20140516170218','Na Europa e nos EUA','mercados de acções.','acções','2014 e grafia anterior: o Diário Económico e o Negócios ainda a mantinham.'),
('expresso','20140805170208','Objetivo é agilizar','e a Oi.','Objetivo','Grafia nova, e uma empresa brasileira que data a notícia.'),
('i','20141007170209',"Moody's mantém perspectiva",'em Portugal','perspectiva','2014 e grafia anterior: o i só mudou em dezembro de 2015.'),
('tsf','20150529170222','Um espetáculo sobre a luz','os parceiros.','espetáculo','Grafia nova: caiu o c de espectáculo.'),
('jangola','20151106180210','E a criação do bem-estar','colectivas diversas.','colectivas','Nem todo o português mudou: o Jornal de Angola manteve a grafia anterior.'),
('tsf','20160211182659','As ondas gravitacionais','hoje anunciado.','detetadas','Grafia nova e mês em minúscula: setembro.'),
('rr','20160524170214','Bruxelas optimista num acordo','desta terça-feira.','optimista','2016 e ainda com p: a Renascença mudou em 2018.'),
('jn','20170810170214','Nesta seleção tripeira','no Porto.','seleção','Grafia nova: o JN mudou em fevereiro de 2012.'),
('rtp','20201214182824','Hospital de Ovar abriu atividade','lista de espera','atividade','Também caíram hífenes: fim de semana.'),
('publico','20220802062312','Em três meses, quadruplicou','protecção em Portugal','protecção','2022 e grafia anterior: o Público, mais de doze anos depois de dizer que não mudaria.'),
]
O = []
for casa, ts, a, b, w, d in T:
    achou = None
    for u, t2, rid in DV.execute("SELECT url,ts,resp FROM pg WHERE casa=? AND ts>=? AND ts<=? ORDER BY tipo='artigo',ts", (casa, ts, ts + '9')):
        t = texto(rid, u, t2); i = t.find(a)
        if i >= 0:
            j = t.find(b, i)
            if 0 <= j - i < 260: achou = (u, t2, t[i:j + len(b)]); break
    if not achou: print('NÃO ACHEI', casa, ts, a); continue
    u, t2, s = achou; p = s.find(w); assert p >= 0, (casa, w, s)
    O.append(dict(casa=casa, nome=CASAS[casa][0], data=t2[:8], trecho=s, palavra=w, pos=p, tam=len(w), pista=d, url=liga(u, t2))); print(len(s), casa, t2[:8], s)
assert len(O) == len(T), len(O)
print('bytes', grava('site-dados/trechos-jogo.json', O), len(O))
