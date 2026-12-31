#!/usr/bin/env python3
"""Anúncios das próprias casas (ou notícia da época sobre elas). Cada citação é conferida letra a letra no texto arquivado.
Saída: dados/tabelas/anuncios.csv"""
import csv, json, os, sys
from comum import *
from buscas import anuncio
from passagem import txt
import buscas2, buscas3, fontes_arquivo
# casa medida, casa onde a página está, parte do endereço, data do anúncio, data prometida, citação exata, tipo
A = [
 ('record','record','noticia.aspx?id=00819690','2009-01-16','2009-01-16','Estamos a aplicar o Novo Acordo Ortográfico. Dada a complexidade do processo, durante alguns meses utilizaremos a ortografia nova e a antiga, para o que pedimos a compreensão dos leitores.','a própria casa'),
 ('expresso','expresso','f590263','2010-06-25','2010-06-26','Esta é a primeira edição do Expresso escrita segundo o novo acordo ortográfico. Talvez não tenha todas as 3900 palavras alteradas, mas é muito fácil detetar - cá está uma - as mudanças introduzidas','a própria casa'),
 ('visao','visao','f564346','2010-06-28','2010-06-28','Em conjunto com todas as publicações do grupo Impressa, a VISÃO já adotou o novo Acordo Ortográfico.','a própria casa'),
 ('sicn','sabado','impresa-adopta-acordo-ortografico.aspx','2010-06-07','2010-06-08','A partir de terça-feira, 8 de Junho, os meios do grupo Impresa vão adoptar o novo acordo ortográfico.','notícia da época sobre o grupo'),
 ('rtp','sol','noticia/1177/','2010-09-30','2011-01-01','No primeiro dia de 2011, na RTP os «actores» das séries perdem o «c» e, no Telejornal, as medidas «adoptadas» serão «adotadas».','notícia da época'),
 ('sol','tvi','1136249','2010-02','2010-02','Mal seria se nós, primeiro jornal da lusofonia, não estivéssemos no pelotão da frente','declaração do diretor, noticiada por outra casa'),
 ('dn','dn','content_id=2215625','2012-01-01','2012-01-01','As versões impressa e online do jornal passam a reger-se pelos critérios da língua portuguesa que querem constituir um facilitador da aproximação de culturas.','a própria casa'),
 ('i','i','novo-acordo-ortogr','2015-05-13','','A partir de hoje este texto está legalmente cheio de erros','título de reportagem da própria casa'),
 ('cm','cm','0fc4ef3b','2013-03','','lembrava que o jornal ia adoptar o Acordo Ortográfico – e que era preciso decidir se eu preferia "a antiga ortografia"','cronista da casa'),
 ('parlamento','parlamento','xiil1s_guiado','2011-12','2012-01-01','A Assembleia da República, a partir de 1 de janeiro de 2012, passa a aplicar a ortografia constante do Acordo Ortográfico em todos os seus atos legislativos e não legislativos','a própria casa'),
 ('governo','dre','2011/01/01700/0048800489','2011-01-25','2012-01-01','a partir de 1 de Janeiro de 2012, ao Governo e a todos','Resolução do Conselho de Ministros n.º 8/2011'),
 ('negocios','b3:neg_casa','acordo-ortografico','2019-01-01','2019-01-01','O Negócios adota a partir deste ano o novo acordo ortográfico, num movimento partilhado com as outras publicações do grupo Cofina.','a própria casa'),
 ('sabado','b3:sab_casa','ultima-hora','2019-01-01','2019-01-01','O Negócios adota a partir deste ano o novo acordo ortográfico, num movimento partilhado com as outras publicações do grupo Cofina.','aviso do grupo, publicado no próprio sítio'),
 ('lusa','b3:tvi_casa','acordo-ortografico-lusa','2010-01-29','2010-01-30','Às zero horas de sábado, a Agência Lusa passa a distribuir o noticiário escrito nos termos do Acordo Ortográfico','notícia da época'),
 ('i','b3:i_casa','','2015-05-13','','aqui no i continuamos a escrever com a grafia que sempre usámos, a do antigo acordo ortográfico','a própria casa, sete meses antes de mudar'),
 ('cm','t:portuguezgrande_jan2013','','2013-01-02','2013-01-01','abandonou a ortografia antiga e adotou o AO90, fazendo coincidir esta decisão editorial com o início do 2013','blogue da época'),
 ('publico','t:publico_30dez2009','','2009-12-30','','decidimos não o adoptar. Vamos continuar a escrever a nossa língua como a escrevemos hoje.','editorial da própria casa, transcrito num blogue'),
 ('publico','t:lusa_30dez2010','','2010-12-30','','o Público levará "até ao limite" a sua posição','Lusa, 30/12/2010'),
 ('sol','t:lusa_30dez2010','','2010-12-30','2011-09-16','O semanário Sol aplicará o acordo aquando do quinto aniversário, na edição de 16 de setembro','Lusa, 30/12/2010'),
 ('abola','t:lusa_30dez2010','','2010-12-30','2011-10','o ano letivo, em outubro','Lusa, 30/12/2010'),
 ('dn','t:lusa_30dez2010','','2010-12-30','','"vai utilizar a data limite"','Lusa, 30/12/2010'),
 ('jn','t:lusa_30dez2010','','2010-12-30','2011','"estão a ser dar passos" para a introdução em 2011','Lusa, 30/12/2010'),
 ('i','t:lusa_30dez2010','','2010-12-30','2011','"Algures durante 2011"','Lusa, 30/12/2010'),
 ('negocios','t:lusa_30dez2010','','2010-12-30','2011','"provavelmente algures em 2011"','Lusa, 30/12/2010'),
 ('economico','t:lusa_30dez2010','','2010-12-30','2010','O Diário Económico, por sua vez, anunciou no começo do ano que iria adotar o acordo ortográfico em 2010','Lusa, 30/12/2010'),
 ('cm','t:lusa_30dez2010','','2010-12-30','','"aderir paulatinamente" ao Acordo Ortográfico','Lusa, 30/12/2010'),
 ('portoeditora','b2:negocios','porto-editora-adopta','2011-02-28','2011-03-01','A Porto Editora adota a partir de amanhã','notícia da época'),
 ('dre','dre','dr1s.exe?t=id&cap=210-211&doc=1','2011-01-25','2012-01-01','a partir de 1 de Janeiro de 2012, a publicação do Diário da República se realiza conforme o Acordo Ortográfico','Resolução do Conselho de Ministros n.º 8/2011'),
]
def achar(onde, parte, cit):
    """Procura a citação, letra a letra, no texto arquivado. Devolve (endereço, instante) ou None."""
    if onde.startswith('t:'):
        u, ts = fontes_arquivo.alvo(onde[2:]); t = open(f'{R}/dados/bruto/fontes/arq_{onde[2:]}.txt', encoding='utf8').read()
        return (u, ts) if cit in re.sub(r'\s+', ' ', t) else None
    q = buscas3.u(onde[3:]) if onde.startswith('b3:') else buscas2.u(onde[3:]) if onde.startswith('b2:') else anuncio(onde)
    for i in sorted(json.loads(rede.guardado(q)[1])['response_items'], key=lambda i: i['tstamp']):
        if parte in i['originalURL'] and cit in re.sub(r'\s+', ' ', txt(i['snippet'])): return i['originalURL'], i['tstamp']
L = []
for casa, onde, parte, d, prom, cit, tipo in A:
    r = achar(onde, parte, cit); print(casa, d, 'OK' if r else 'NÃO ACHEI', r and r[1], r and r[0][:90])
    if r: L.append([casa, CASAS[casa][0], d, prom, cit, tipo, liga(*r)])
L.sort(key=lambda x: (x[0], x[2]))
with open(f'{R}/dados/tabelas/anuncios.csv', 'w', newline='', encoding='utf8') as f:
    c = csv.writer(f); c.writerow(['casa','nome','data_do_anuncio','data_prometida','citacao','origem','url']); c.writerows(L); f.flush(); os.fsync(f.fileno())
