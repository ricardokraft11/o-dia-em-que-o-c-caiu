#!/usr/bin/env python3
"""dados/provas-escolhidas.json: o par véspera e dia seguinte de cada casa, escolhido por leitura.
Aqui fica só a escolha (captura, frase e palavra). O programa vai à base, confere que a frase está letra a letra no texto
guardado, que a palavra tem a grafia do lado certo, e daí tira data, hora, endereço e data declarada. Falha se algo não bater."""
from base import *
# casa: (instante, frase tal como está na página, palavra) da véspera e do dia seguinte
E = {
 'record': (('20081031043046', 'O internacional búlgaro lesionou-se durante o recente compromisso da sua selecção', 'selecção'),
            ('20090524070709', 'Espero ir à seleção, fazer um bom trabalho e voltar para jogar a final da Libertadores', 'seleção')),
 'lusa': (('20091218102847', 'Os líderes mundiais presentes na conferência sobre o clima retomaram os trabalhos, em Copenhaga, para um projecto de tratado, no último dia do encontro da ONU.', 'projecto'),
          ('20100408180401', 'O PS entregou no Parlamento um projeto de resolução que recomenda ao Governo a abertura de um concurso extraordinário dirigido aos professores contratados.', 'projeto')),
 'visao': (('20100611140116', 'Mas os pontos fracos estão à vista. Saiba tudo sobre a selecção portuguesa de futebol', 'selecção'),
           ('20100614140116', 'O selecionador Carlos Queiroz prefere não comentar a polémica em torno de Nani e preocupar-se apenas com o jogo contra a Costa do Marfim.', 'selecionador')),
 'expresso': (('20100626140107', 'Primeiro automóvel eléctrico da aliança Renault-Nissan surpreendeu pela positiva duas dezenas de jornalistas europeus, norte-americanos e asiáticos', 'eléctrico'),
              ('20100627140106', 'Os tempos de austeridade não afetam todos da mesma forma. O mercado do luxo está a vencer a contenção de gastos.', 'afetam')),
 'rtp': (('20101221193556', 'Bento XVI disse hoje que a Igreja deve reflectir sobre os erros da sua mensagem que permitiram os abusos sexuais contra menores', 'reflectir'),
         ('20110126074228', 'A reunião de 2011 do Fórum Económico Mundial arranca hoje na estância de inverno suíça de Davos, para refletir sobre soluções para a crise de dívida na zona euro', 'refletir')),
 'abola': (('20111231200030', 'Numa escolha que é referência na imprensa nacional, e na desportiva em particular, A BOLA orgulha-se de atribuir ao actual seleccionador nacional a distinção', 'actual'),
           ('20120101160208', 'Domingos Paciência compara o momento atual da equipa do Sporting a um bebé com seis meses de idade.', 'atual')),
 'dn': (('20111231203637', 'Água, luz, gás, comunicações, transportes públicos, portagens, rendas, restaurantes ou espectáculos, são alguns dos aumentos garantidos para 2012.', 'espectáculos'),
        ('20120101201057', 'há promotoras que estão a reavaliar o mapa de espetáculos por causa de mais um ano de contenção', 'espetáculos')),
 'sicn': (('20120101160245', 'Operação Ano Novo em Elvas, GNR não detectou casos de excesso de álcool em seis horas de fiscalização', 'detectou'),
          ('20120103160259', 'Dois cadáveres detetados no mar mas incidentes foram aparentemente distintos', 'detetados')),
 'jn': (('20120218184540', 'O antigo director do Fundo Monetário Internacional Dominique Strauss-Kahn é ouvido, na terça-feira, por inquiridores de Lille (norte de França) sobre o caso de proxenetismo designado Carlton', 'director'),
        ('20120221160231', 'Dominique Strauss-Kahn, antigo diretor-geral do Fundo Monetário Internacional, está a ser ouvido pela polícia em Lille', 'diretor')),
 'aeiou': (('20120215160302', 'Domingos tinha tempo para recuperar e ainda atingir alguns objectivos do Sporting?', 'objectivos'),
           ('20120220160246', 'Piqué diz que Shakira não afeta o trabalho dele: e você, o que acha?', 'afeta')),
 'tvi': (('20120217055516', 'se o desemprego afecta os países do sul da Europa porque não apostar em contratar nesses país?', 'afecta'),
         ('20120301191551', '«O segundo semestre foi difícil, o PIB está a cair» e a conjuntura afeta diretamente as empresas nacionais.', 'afeta')),
 'tsf': (('20120302162520', 'poderão existir mais razões para além do frio e gripe que justifiquem a actual alta taxa de mortalidade.', 'actual'),
         ('20120303160239', 'Souto Moura considerou não haver alternativa ao atual modelo de escolha do PGR pelo poder político', 'atual')),
 'cm': (('20130101003221', 'No caso da situação europeia actual, há um que vem de imediato à memória: "Em casa onde não há pão, todos ralham e ninguém tem razão."', 'actual'),
        ('20130111015214', 'o primeiro-ministro, atendendo à atual situação social do País, lhe pediu para ficar no Governo', 'atual')),
 'sol': (('20150728210905', 'Director do Benfica arrasa Jorge Jesus', 'Director'),
         ('20150804061830', 'O projeto foi idealizado por Louie Psihoyos, fundador da Oceanic Preservation Society e diretor premiado documentário "The Cove", que retrata a indústria de caça dos golfinhos no Japão', 'diretor')),
 'i': (('20151221180211', "O Banif separado dos activos problemáticos foi vendido ao Santander. O Estado fica com 'banco mau'", 'activos'),
       ('20151222180209', 'o segundo lugar será agora do Santander Totta, depois da compra dos ativos e passivos do Banif por 150 milhões de euros.', 'ativos')),
 'rr': (('20180131180218', 'Projecto da Quercus arrancou no Marão', 'Projecto'),
        ('20180203180220', 'Projeto do BE prevê mais um parecer prévio antes da morte assistida', 'Projeto')),
 'sabado': (('20181229180020', 'Professores mantêm acções de luta porque nada está ainda resolvido', 'acções'),
            ('20190107180019', 'O francês quis ainda explicar as suas ações através de um vídeo publicado no Facebook.', 'ações')),
 'negocios': (('20181225180846', 'O antigo comissário europeu e ministro da Defesa foi eleito director-geral da Organização Internacional das Migrações.', 'director'),
              ('20190103030057', '"A aquisição já está concretizada", disse àquele jornal o diretor do Arquivo Nacional da Torre do Tombo, Silvestre Lacerda.', 'diretor')),
}
# o cronista do Diário de Notícias que escreveu sobre a própria mudança, dos dois lados dela
CRONISTA = dict(casa='dn', autor='Ferreira Fernandes',
  antes=('20111231203637', 'Como os pessimistas, hoje vou estar acordado até à meia-noite - eles para terem a certeza que o ano velho foi mesmo embora, eu para ver o novo ano chegar.', None, 'O último ano que sou optimista'),
  depois=('20120102160325', 'Como estava no ano passado a dizer, de "optimista" passei a otimista. Só não foi de um dia para o outro porque o meu jornal não se publica a 1 de janeiro. Olha, já escrevo os meses só com minúsculas!', None, None))
# casas sem par: as que não mudaram e a que o arquivo só apanhou depois
SOZINHAS = {
 'publico': ('a', '20260622163056', 'Adeptos da selecção portuguesa limpam estádio após jogo no Mundial', 'selecção'),
 'economico': ('a', '20161002170215', 'Os actos praticados por ex-gestores dos três bancos datam do período 2008-2012, e configuram manipulação de mercado, obstrução à actividade do supervisor e falsificação de contas', 'actividade'),
 'ojogo': ('n', '20120701150224', 'Pode ser apenas uma curiosidade, mas não é, certamente, de agrado da seleção espanhola: escândalo e título "rima" em italiano.', 'seleção'),
}
SEM = 'segunda-feira terça-feira quarta-feira quinta-feira sexta-feira sábado domingo'.split()
def lado(casa, ts, frase, palavra, est):
    for url, tp, dt, resp in DV.execute("SELECT url,tipo,data,resp FROM pg WHERE casa=? AND ts=?", (casa, ts)):
        t = texto(resp, url, ts)
        if frase in t: break
    else: raise SystemExit(f'{casa} {ts}: a frase não está na captura')
    r = dict(data=ts[:8], hora=ts[8:12], dia_da_semana=SEM[data(ts).weekday()], trecho=frase, tipo=tp, url=liga(url, ts))
    if dt and dt != ts[:8]: r['data_declarada'] = dt
    if palavra:
        m = list(re.finditer(r'(?<!\w)' + re.escape(palavra) + r'(?!\w)', frase)); assert len(m) == 1, (casa, palavra)
        n = DV.execute("SELECT count(*) FROM oc WHERE casa=? AND est=? AND classe='consoante' AND lower(forma) LIKE ?", (casa, est, palavra.lower() + '%')).fetchone()[0]
        assert n, (casa, palavra, 'não está contada na base com essa grafia')
        r |= dict(palavra=palavra, pos=m[0].start(), tam=len(palavra))
    return r
def corre():
    V = {x['id']: x for x in ler('veiculos.json')}; O = {}
    for c, (a, n) in E.items():
        A, N = lado(c, *a, 'a'), lado(c, *n, 'n'); v = V[c]
        assert A['data'] <= v['vespera'] and N['data'] >= v['dia'], c
        O[c] = dict(nome=v['nome'], antes=A, depois=N, noites=(data(N['data']) - data(A['data'])).days)
    k = CRONISTA; x = {}
    for l in ('antes', 'depois'):
        ts, f, _, tit = k[l]; x[l] = lado('dn', ts, f, None, None)
        if tit: x[l]['titulo'] = lado('dn', ts, tit, None, None)['trecho']
    for c, (e, ts, f, w) in SOZINHAS.items(): O[c] = {'nome': V[c]['nome'], 'antes' if e == 'a' else 'depois': lado(c, ts, f, w, e)}
    O['dn']['cronista'] = dict(autor=k['autor'], **x)
    return O
if __name__ == '__main__':
    O = corre(); print(len(O), 'casas', grava('dados/provas-escolhidas.json', O, indent=1), 'bytes')
    for c, o in O.items():
        if 'noites' in o: print(f"{o['nome']:22} {o['antes']['data']} {o['antes']['hora']} {o['antes']['palavra']:14} {o['depois']['data']} {o['depois']['hora']} {o['depois']['palavra']:14} noites {o['noites']:4} declarada {o['antes'].get('data_declarada','')} {o['depois'].get('data_declarada','')}")
