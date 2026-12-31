"""O texto da página, separado do programa para se poder trocar sem mexer em mais nada.
Os trechos marcados ANTIGA aparecem antes da meia-noite e estão na grafia anterior ao Acordo; montar.py confere cada palavra.
Regra de escolha das palavras: ao perder a letra, a forma tem de ser a que se escreve hoje no Brasil (por isso não há facto, aspecto, recepção)."""
TITULO = 'O dia em que o c caiu'
# --- campos de publicação. Vazio, some da página a frase inteira que dependia dele; montar.py lista no terminal o que ficou vazio. ---
AUTOR = 'Ricardo Macêdo'
ENDERECO_CODIGO = 'https://github.com/ricardokraft11/o-dia-em-que-o-c-caiu'
ENDERECO_PAGINA = 'https://ortografia.kraftlabs.dev/'
ENDERECO_PALAVRAS = 'palavras/'      # a segunda página, dentro da pasta publicada; em pagina/ não existe, só em publicar/
# --- partes prontas e desligadas. True liga; montar.py lista no terminal o que ficou desligado. ---
AULA_LIGADA = True           # copia as duas folhas de fase2/aula/ para pagina/aula/ e mostra "Para a sala de aula"
LICENCA_LIGADA = True        # mostra a licença na página e no LEIA-ME.txt
DESCRICAO = 'A data em que cada jornal português trocou acção por ação, medida nas páginas que o Arquivo.pt guardou.'
# --- seção 1 (ANTIGA) ---
ABERTURA = 'Em 2008, os jornais portugueses escreviam <i>acção</i>, <i>director</i>, <i>óptimo</i>. Entre {de} e {ate}, quase todos deixaram cair uma letra que já ninguém lia em voz alta. O Arquivo.pt guardou as páginas da véspera e as do dia seguinte.'
CONVITE = 'Escolha um jornal. O número é o ano em que mudou.'
# --- seção 2, antes da meia-noite (ANTIGA) ---
PROSA = 'Cada redacção adoptou a ortografia actual em data própria. O objectivo deste projecto é encontrar o momento exacto. Foram contadas, em {paginas} páginas, só as palavras afectadas, as que levavam um <i>c</i> ou um <i>p</i> que ninguém pronuncia: {trechos} trechos, do arquitecto ao espectáculo, da electricidade ao tecto. Um trecho é a palavra com as vizinhas, contado uma vez só, para a notícia que fica dias na capa não pesar mais que as outras. O que o director anunciou não entra na conta. O dia sai directamente da colecção do Arquivo.pt.'
CERTEZA_ANUNCIADA = 'É a data que {quem} anunciou. A contagem, feita sem olhar para o anúncio, põe a mudança {P}. Com 95% de confiança, {I}.'
CERTEZA_MEDIDA = 'A data exacta não consta de nenhum anúncio encontrado. A contagem põe a mudança {P}. Com 95% de confiança, {I}.'
CERTEZA_ESTIMATIVA = 'Não houve um dia exacto. A grafia nova foi subindo aos poucos, e o ponto mais provável é a passagem {p}. Com 95% de confiança, {I}.'
CERTEZA_FURADA = ' O grupo tinha anunciado a mudança para {dia}.'
CERTEZA_PUBLICO = 'No dia {dia}, o jornal escreveu que não adoptaria o Acordo. De {de} a {ate}, {p} dos {t} trechos contados estão na grafia anterior.'
CERTEZA_ECONOMICO = 'Anunciou a mudança para {prom}, adiou-a e deixou de ser publicado em {fim}, ainda na grafia anterior.'
CERTEZA_OJOGO = 'Entre {de} e {dia}, não foi encontrada no Arquivo.pt nenhuma página legível do jornal. Antes, a grafia é a anterior; depois, já é a actual. O dia exacto ficou por guardar.'
VAZIO_OJOGO = 'sem páginas de {de} a {ate}'
SEM_NOITE = 'Aqui a meia-noite não chegou'
NAO_MUDA = 'Esta página também não muda.'      # e não muda mesmo: a página inteira fica com as consoantes até ao fim
ESTA_PAGINA = '<span class="ate">Esta página,<br>na grafia de 2008</span><span class="desde">Esta página,<br>na grafia de hoje</span>'
VER = 'Ver no Arquivo.pt'
NOITE_PERDIDA = 'uma noite que o arquivo não guardou'
# --- seção 2, depois da meia-noite ---
AGORA = 'Esta página também mudou. Foi agora.'
DE_NOVO = 'Ver de novo'
ABRIR = 'ver o dia desta casa'
DEGRAU_ALT = 'Gráfico com uma barra por dia, {antes} dias antes e {depois} depois.'
DEGRAU_CHEIO = 'trechos por dia; o dia mais cheio tem {n}'
DEGRAU_LEIA = 'Uma barra por dia; em branco, dia sem página guardada. Escolha uma barra para ver a contagem.'
DISSE = 'O que {quem} disse'
CRONISTA = 'No mesmo jornal, {autor} contou a noite da mudança'
CONFIRMA = 'O arquivo confirma: a data anunciada cai dentro do intervalo medido.'
NAO_CONFIRMA = 'O arquivo não confirma. No site do canal, a mudança só aparece {dia}.'
PROMETEU = 'Prometido para {prom}. Medido: {dia}.'
JA_TINHA = 'Quando o aviso saiu, a mudança já estava feita. Medido: {dia}.'
NAO_MUDOU = 'Não mudou:'; TAMBEM_NAO = 'Também não mudou:'; SEM_DATA = 'Sem data:'; MESMO_DIA = 'Mudou no mesmo dia:'
GLOSA = {('abola', '2010-12-30'): 'A mudança ficaria para “{}”'}     # citação que sozinha não se entende
ANTES_DESTE = 'Mudou antes:'; DEPOIS_DESTE = 'Mudou depois:'; OUTRO = 'Outro jornal:'; VOLTAR_LISTA = 'ver a lista'; VIZINHOS = 'Outros jornais'
ATALHO = 'Ou vá direto ao jogo: <a href="#jogo">Que ano é este?</a>'; ATALHO_V = 'Ou vá directo ao jogo: <a href="#jogo">Que ano é este?</a>'
QUEM = dict(record='o jornal', lusa='a agência', visao='a revista', expresso='o jornal', rtp='a RTP', abola='o jornal', dn='o jornal', sicn='o canal', jn='o jornal', aeiou='o portal', tvi='o canal', tsf='a rádio',
            ojogo='o jornal', cm='o jornal', sol='o jornal', i='o jornal', rr='a rádio', sabado='a revista', negocios='o jornal', economico='o jornal', publico='o jornal')
# citações curtas demais para se entenderem sozinhas (ficam em site-dados/anuncios.json)
FORA = {('dn', '2010-12-30')}
# --- seção 3 ---
ESCADA_TITULO = 'Dez anos para perder uma letra'
ESCADA_EPOCA = 'páginas de {de} a {ate}'
ESCADA = 'O <i>Record</i> avisou em {rec}. O <i>Negócios</i> e a <i>Sábado</i>, do mesmo grupo, mudaram no dia {neg}. Entre um e outros, cada redação adotou a regra em data própria. Em {n} casas, o dia mais provável cai entre janeiro e março de 2012: a regra obrigava o Estado desde o primeiro dia do ano.'
REGRA_1931 = 'A regra é mais velha que a internet. No dia 30 de abril de 1931, as academias de Lisboa e do Rio combinaram eliminar “as consoantes mudas”, e um decreto do Brasil adotou o acordo. Em Portugal, a norma que valia na véspera era a de 1945, e essa conservava o <i>c</i> e o <i>p</i> mudos depois de <i>a</i>, <i>e</i> e <i>o</i>, entre outras razões pela “possibilidade de, num dos dois países, exercerem influência no timbre das referidas vogais”. É a consoante que não se ouve, mas abre a vogal. <span class="leis"><a href="https://legis.senado.leg.br/norma/438349/publicacao/15617897">Decreto brasileiro 20.108, de 1931</a> <a href="https://www2.camara.leg.br/legin/fed/declei/1940-1949/decreto-lei-8286-5-dezembro-1945-416343-anexo-pe.pdf">Acordo de 1945, base VI, no site da Câmara dos Deputados do Brasil</a></span>'
CHAVE_ESCADA = '<span class="k-a">com a consoante</span> <span class="k-n">sem ela</span> <span class="k-b">em branco, menos de {min} trechos contados</span> <span class="k-l"><u>nome sublinhado</u>: leva ao dia da casa</span>'
CAP_IMPRENSA = 'Imprensa, rádio, televisão e portais: {n} casas'
CAP_OUTRAS = 'Estado, partidos, universidades e dicionários: {n} casas, com menos páginas guardadas'
ESCADA_LEIA = 'Escolha uma linha para ver o {p}, a contagem e duas páginas do arquivo.'
FORA_DO_ACORDO = 'fora do Acordo, para comparar'
ABRE_CASAS = 'Mais {n} casas: Estado, partidos, universidades e dicionários'; ABRE_CASAS_PORQUE = 'O <i>{nao}</i> não mudou. O <i>{duas}</i> usa as duas grafias.'; FECHA_CASAS = 'Recolher estas {n} casas'
LINHA_ALT = '{nome}, mês a mês, de 2008 a 2020. Setas para os lados mudam o mês; para cima e para baixo, a casa.'
NASCEU = 'nasceu assim'; NUNCA = 'não mudou'
# --- daqui em diante a página já está na grafia de hoje. Para não soar estranha em nenhum dos dois países, evita as palavras que Portugal e Brasil escrevem de maneiras diferentes (secoes.py confere).
# Com o Público escolhido, estas seções voltam à grafia anterior (pagina.js); por isso os textos têm, onde cabem sem esforço, palavras que perderam a letra.
# --- seção 4 ---
S4 = dict(epoca='notícia de {d}', titulo='“Algures durante 2011”',
    texto='A agência Lusa perguntou aos jornais quando adotariam o Acordo. {n} apontaram para 2011, e nenhum cumpriu o prazo. O retângulo é o prazo que cada um deu; a seta termina na mudança medida no arquivo. As palavras são as da notícia.',
    fonte='Ver a notícia da Lusa no Arquivo.pt', alt_regua='Anos de 2010 a 2019',
    fala=dict(abola='“em outubro”', jn='“introdução em 2011”', sol='“na edição de 16 de setembro”', i='“Algures durante 2011”', negocios='“provavelmente algures em 2011”', economico='“iria adotar […] em 2010”', dn='“vai utilizar a data limite”', cm='“aderir paulatinamente”', publico='“até ao limite”'),
    prazo='prazo: {p}. ', dn='o dia em que a regra passou a obrigar o Estado', cm='de {a} para {b} na grafia nova', economico='deixou de ser publicado em {ano}, sem mudar', publico='{p} na grafia anterior, de {de} a {ate}',
    nota_t='A nota de rodapé', nota='Enquanto a data não chegava, o <i>i</i> publicava textos com um aviso no fim. São {n} artigos, de {de} a {ate}; {lusa} dizem de quem é a regra: “aplicado pela agência Lusa”. Nesse mesmo mês a redação adotou a grafia atual; dos {dep} artigos posteriores que foram examinados, nenhum traz o aviso.',
    par='{dia}, na mesma notícia, sobre uma companhia aérea: no subtítulo, a redação; no fim do texto, a agência.', sub='No subtítulo', fim='No fim do texto')
# --- seção 5 ---
S5 = dict(epoca='trechos de {de} a {ate}', linhas=('O jornal que disse não',), linhas_m=('O jornal que', 'disse não'),
    texto='No editorial de {dia}, o <i>Público</i> escreveu sobre o Acordo: “{cit}” <a href="{url}">Ver no Arquivo.pt</a>',
    escala='Cada quadrado é um trecho do jornal, de {de} a {ate}. Os pretos estão na grafia anterior. O canto azul é a exceção, tudo o que saiu na nova.',
    parede='{n} na grafia anterior', canto='{n} na nova', alt='Parede de {a} quadrados pretos, um por trecho na grafia anterior. No canto de baixo, à direita, {n} quadrados azuis, os trechos na grafia nova; {r} deles, no máximo, cabem à redação.',
    quem='Quem escreveu os {n}?', quem_tx='Foram classificados um a um por modelos de linguagem, em duas leituras separadas. Cada trecho aparece uma vez só: em azul, no grupo da origem exata que as duas apontaram; em contorno, quando as duas divergem.', cheio='as duas leituras concordam: {n}', oco='divergem: {n}',
    caso='Página inicial de {dia}: as duas grafias na mesma frase.',
    red='Da redação, entre {min} e {max}', red_tx='{min} nas duas leituras, {max} se bastar uma. Contra {a} na grafia anterior.',
    sem='Os outros em que divergem', sem_tx='{m} trechos. Com os {r} em contorno na moldura, são {n}.', miudos='<b>{n}</b> em grupos com menos de {k} trechos: {l}', leia='Escolha um quadrado para ler o trecho.', fecha='Fechar', antes='Anterior', depois='Seguinte', vazio='Este trecho não é reproduzido: fala de gente comum ou chegou partido. Fica a ligação direta para a página.', conta='Trecho {i} de {n}',
    alt_q='Os {n} trechos, um a um. Setas para os lados mudam de trecho.', leituras='Primeira leitura: {a}. Segunda: {b}.', iguais='As duas leituras: {a}.')
GRUPOS = dict(RED='da redação', OPI='opinião, colunas e blogs de autor', VID='vídeos e legendas de imagem', ESC='PÚBLICO na Escola, para professores e alunos', LEI='comentários de leitores', SER='textos de serviço do site', AO='textos sobre o próprio Acordo', NOM='nomes e títulos de obras',
    AGN='agenda e sinopses', AGE='agências de notícias', CIT='citações e documentos', BRA='autores do Brasil', CON='autores convidados', ERR='erros de medida', PUB='publicidade', IND='não se consegue dizer')
UMA = dict(RED='redação', OPI='opinião ou blog de autor', VID='vídeo ou legenda de imagem', ESC='PÚBLICO na Escola', LEI='comentário de leitor', SER='texto de serviço do site', AO='texto sobre o Acordo', NOM='nome ou título de obra', AGN='agenda ou sinopse', AGE='agência de notícias', CIT='citação ou documento', BRA='autor ou texto do Brasil', CON='autor convidado', ERR='erro de medida', PUB='publicidade', IND='não se consegue dizer')
# --- seção 6 ---
S6 = dict(titulo='A sua palavra', epoca='páginas de {de} a {ate}', texto='Escreva uma palavra, na grafia anterior ou na atual. Acento e maiúscula não afetam o resultado.', rotulo='Uma palavra', exemplo='óptimo', outras='Para experimentar:', lista='óptimo director baptizado Egipto facto recepção'.split(),
    hoje='hoje, em Portugal', antes='antes, em Portugal', fica='não muda', duas='também se aceita',
    r=dict(consoante='Perde o <i>{l}</i>, que não se pronuncia.', acento='Perde o acento.', hifen='Perde o hífen.', mes='Os meses passam a minúscula.'),
    conta='O arquivo guarda {a} com a consoante e {n} sem ela.', conta_outra='O arquivo guarda {a} na grafia anterior e {n} na nova.', trechos='{n} trechos', trecho='1 trecho',
    naomuda='O Acordo só tira a consoante que não se ouve, e esta ouve-se em Portugal.', escapou='Mesmo assim, “{x}” aparece em {n} de {t} trechos.', roupa='Em Portugal, “fato” é um conjunto de calças e casaco, e quase todos os do arquivo são roupa; por isso não há gráfico. A conta certa está mais abaixo.', nunca='Não foi contada no arquivo.',
    dupla='Portugal aceita as duas formas, e cada casa escolhe. No arquivo, {a} com a consoante e {n} sem ela.',
    rara='Não há gráfico: aparece pouco, ou nada, nas páginas lidas.', livre='Fica como está, ou aceita as duas formas. Não entrou na conta.',
    fora='“{w}” não está nas listas usadas aqui.', fora_sem='Quem perde consoante tem “cc”, “cç”, “ct”, “pc”, “pç” ou “pt”. Esta não tem.', fora_com='Tem “{l}”, e aí quem decide é o ouvido: cai a consoante que não se pronuncia.',
    iguais='pára pêlo pêlos pélo péla pélas pólo pólos', perde='Perde o acento que a separava de outra palavra com as mesmas letras. <a href="https://www.planalto.gov.br/ccivil_03/_ato2007-2010/2008/decreto/d6583.htm">Base IX, ponto 9</a>',
    comeca='Começam assim:', talvez='Talvez seja:', familia='Da mesma família:', homonima='Não há gráfico: “{n}” já existia com outro sentido, e a conta misturaria os dois.',
    facul='aspecto recepção concepção corrupto facto sector ceptro cacto dicção caracteres', duas_no_texto='O texto do Acordo dá esta palavra nas duas formas, conforme a pronúncia. <a href="https://www.planalto.gov.br/ccivil_03/_ato2007-2010/2008/decreto/d6583.htm">Base IV, ponto 1, c</a>', casas='A palavra em cada casa, ano a ano; em branco, ano sem ela', primeira='página mais antiga com {n}, depois da mudança', abre='a data abre a página mais antiga com <i>{n}</i>, depois de a casa mudar', resto='Mostrar mais {n} casas', nenhuma='nenhuma página guardada depois da mudança',
    semjs='Sem JavaScript não há busca. Seis palavras, para exemplo:', passou='{a} passou a {n}', nao='{a} não muda')
FATO = dict(t1='O <i>fato</i> não veio.', t2='O <i>contato</i>, um\u00a0pouco.', p='Em Portugal, <i>facto</i> e <i>contacto</i> não perdem o <i>c</i>. Houve quem o deixasse cair mesmo assim. Depois da mudança de cada casa, e contando os plurais, “fato” no lugar de “facto” aparece em {fd} de {fdt} trechos; “contato” no lugar de “contacto”, incluído o verbo <i>contactar</i>, em {cd} de {cdt}.',
    nota='Em Portugal, “fato” é um conjunto de calças e casaco. Os {l} casos que não eram roupa à primeira vista foram classificados um a um por programa. Não se pode concluir que seja efeito direto do Acordo: <i>fato</i> e <i>contato</i> são também as formas do Brasil, e parte dos textos pode vir de lá.', antes='antes', depois='depois', onde='{dia}, página inicial do <i>Expresso</i>.')
# --- seção 7 ---
S7 = dict(epoca='até cinco anos depois da mudança', titulo='As que resistem',
    texto='De 90 dias a cinco anos depois de cada casa adotar a regra, {m} dos trechos ainda traziam a consoante. Nestas palavras foram muitos mais. Na letra que devia ter caído, o preto é a fração exata dos trechos que ainda a traz. Escolha uma palavra para ver as casas, ano a ano.',
    menos='Nestas, quase nada', de='{a} de {n}', leg='A seleção: entre as palavras com {min} trechos ou mais depois da mudança, as {k} que mais resistem, uma por família; entre as que têm {min2} ou mais, {j} das que menos resistem.',
    duas_t='As duas na mesma página', duas='Uma página em cada cinco traz as duas grafias: {duas} de {paginas}, contando só as que têm duas ou mais palavras da lista.',
    ano='Fração das páginas com as duas grafias, no ano depois da mudança: três das casas que mais misturaram e duas das que menos.', exemplo='{dia}, na lista de notícias do <i>i</i>, uma linha depois da outra.')
RESISTEM = 'espectacular exactamente aspectos factor afectos excepto directamente percepção projecção respectivos'.split()      # secoes.py confere que são as primeiras da lista, sem repetir família
CEDEM = 'recepção actor actriz ex-director'.split()
# --- seção 8 ---
S8 = dict(epoca='trechos de {de} a {ate}', titulo='Que ano é este?', texto='Oito trechos de jornal, selecionados ao acaso entre {n}, sem nome e sem data. Arraste o marcador para o ano exato em que acha que cada um saiu.', semjs='Sem JavaScript não há jogo, mas dá para tentar: pense num ano antes de abrir a resposta.', abre='Ver a resposta',
    ano='Ano', botao='Foi em {a}', seguinte='Próximo trecho', fim='Ver o resultado', certo='{a}: o ano exato.', um='{a}: a um ano do seu palpite.', longe='{a}: a {n} anos do seu palpite.', placar='Distância de cada palpite, em anos', trecho='Trecho {i} de {n}',
    f0='Oito em oito.', f1='{m} de distância, em média.', ano1='1 ano', anos='{m} anos', acertos='{k} de {n} no ano exato. Quem respondesse {b} a tudo erraria por {d}, em média.', acertos0='Quem respondesse {b} a tudo erraria por {d}, em média.', denovo='Jogar de novo', chave='o seu palpite', chave2='a data, na grafia anterior', chave3='a data, na grafia nova', palpite='palpite {g}, foi em {a}')
# --- entre a 8 e a 9: o c que virou i. Vem de fase2/latim/FONTES-LATIM.md; obras e páginas em fontes.md. A barra | separa a letra de que se fala (latim.py confere as palavras). ---
_IA = 'https://archive.org/details/'
LATIM = dict(epoca='há mais de mil anos', titulo='Em latim, ouvia-se', grande=('no|c|tem', 'no|i|te'),
    texto='Os romanos diziam o <i>c</i> de <i>noctem</i>. Na boca de quem falava, ele foi virando <i>i</i>, sem lei nenhuma, e a palavra deu <i>noite</i>. O mesmo aconteceu em <i>leite</i>, <i>oito</i> e <i>peito</i>.',
    livros='Séculos depois, quem escrevia foi buscar palavras diretamente aos livros em latim, e o <i>c</i> voltou com elas. Em algumas ainda se ouve, como <i>facto</i>, e fica. Nas outras ficou só no papel, e é esse que o Acordo tira.',
    pares=(('no|i|te', 'noctem', 'no|c|turno', 'nocturnum'), ('dire|i|to', 'directum', 'dire|c|to', 'directum'), ('fe|i|to', 'factum', 'fa|c|to', 'factum')), vao=.24,
    legenda='Palavras portuguesas que vieram pela fala e palavras que vieram pelos livros', fala='pela fala', escrita='pelos livros', de='de <i lang="la">{de}</i>', caiu='de <i lang="la">{de}</i>; não se ouvia', mudo='de <i lang="la">{de}</i>; não se ouve', ouve='de <i lang="la">{de}</i>; em Portugal, <span>ouve-se</span>',
    imagem=dict(alt='Dois versos impressos em itálico: A fama das victorias que tiueram, Que eu canto o peyto illustre Lusitano.',
        texto='<i>Os Lusíadas</i>, canto I, estância 3, na edição com a data de 1572. Em <i>victorias</i>, o <i>c</i> é cópia do latim. Em <i>peyto</i>, de <i lang="la">pectus</i>, já tinha virado <i>i</i>, escrito <i>y</i>.',
        credito='<span lang="en">Courtesy of the John Carter Brown Library</span>, <a href="https://creativecommons.org/licenses/by/4.0/deed.pt">CC BY 4.0</a>. Recorte da <a href="' + _IA + 'oslusiadasdeluis00cam/page/n9/mode/1up">página original</a>, em preto e branco.'),
    fontes='Fontes: J.\u00a0J.\u00a0Nunes, <i>Compêndio de Gramática Histórica Portuguesa</i>, <a href="' + _IA + 'CompendioDeGramaticaHistoricaPortuguesaQuintaEdicaoLisboa1945472/page/n137/mode/1up">p. 122</a>; I.\u00a0de Lima Coutinho, <i>Pontos de Gramática Histórica</i>, <a href="' + _IA + 'pontos-de-grama-tica-histo-rica-ismael-de-lima-coutinho/page/n187/mode/1up">p. 202</a> e <a href="' + _IA + 'pontos-de-grama-tica-histo-rica-ismael-de-lima-coutinho/page/n329/mode/1up">p. 344</a>; P.\u00a0Teyssier, <i>História da Língua Portuguesa</i>.')
# --- seção 9 ---
S9 = dict(titulo='Como sabemos', epoca='recolha: {de} e {ate}',
    conta_t='O que foi contado', conta='{paginas} páginas de {casas} casas, de {de} a {ate}, todas do Arquivo.pt. Só entram as palavras que perdem um <i>c</i> ou um <i>p</i>, exceto nomes próprios, marcas e as que em Portugal têm duas formas: {pal} apareceram. Um trecho é a palavra com as três anteriores e as três seguintes, e conta uma vez só, no dia em que aparece. Menus e rodapés não entram.',
    trocadas='Alguns endereços guardados mostravam, em certas datas, outro jornal. Os {h} endereços das {c} casas foram conferidos um a um por programa, e {n} páginas passaram para o jornal, ou o grupo, que as escreveu. Em outras {m}, o endereço já mostrava outro site, e as palavras não contam.',      # numeros.py → trocadas
    busca='A busca do Arquivo.pt junta as duas grafias: <i>director</i> e <i>diretor</i> dão o mesmo número de resultados. Para quem procura um assunto, é o que se quer. Para ver a letra cair, foi preciso ler o texto das páginas.',      # dados/busca-duas-grafias.json
    dia_t='Como se acha o dia', dia='O objetivo é achar o dia que melhor separa um período do outro, sem olhar para o que a redação anunciou. Depois a conta é refeita {r} vezes, sorteando os dias; vem daí o intervalo de 95%. Onde a coleção tem falhas, o intervalo alarga. Em {j} casas com falhas, a procura ficou limitada a um ou dois anos. Para saber se isso forçava o resultado, a conta foi repetida sem limite nenhum em {t} casas, e em {ok} delas deu o mesmo dia. No <i>Jornal Económico</i>, então no endereço oje.pt, quatro pedidos extras ao Arquivo.pt serviram só para achar a data da mudança: as {oje} páginas que vieram não entram no total nem nos desenhos.',
    erro_t='Quanto isto erra', erro='Duzentos trechos, sorteados, foram classificados um a um por modelos de linguagem, em duas leituras separadas. A primeira deu {a} por corretos; a segunda, {b}. Os {x} em contorno são nomes de serviços públicos, e nome próprio não devia contar.',
    erro2='Até setembro de 2008 ninguém tinha mudado, e a grafia nova devia ser zero: aparece em {n} de {t} trechos, ou {p}. Cada data foi ainda recalculada com até {k} variações do método: só artigos, só páginas iniciais, só metade das palavras. São {v} contas ao todo, e em {s} a data saiu do intervalo publicado.', alt_am='Duzentos quadrados, um por trecho lido: {a} na grafia anterior e {n} na nova. Em {x}, as duas leituras não concordam.',
    nao_t='O que estes números não dizem', nao='Isto mede o site, não o jornal impresso nem o que foi ao ar. Textos de agência e páginas republicadas trazem a grafia de quem os escreveu. Citações e comentários de leitores não foram retirados. Sabe-se que fração das palavras contadas está correta; não se sabe quantas escaparam à conta. E nada aqui diz se o Acordo é bom ou mau. Diz quando chegou a cada casa.',
    caiu_t='Três ideias que também caíram',
    caiu=(('O <i>Correio da Manhã</i> voltou atrás em 2017', 'A grafia nova continuou a ser a regra, em {cn} dos trechos de 2017 e 2018. Dos {cm} com a consoante, {g} são chamadas dos vizinhos: repetem cinco palavras seguidas do <i>Negócios</i> ou da <i>Sábado</i>, do mesmo grupo, que só mudariam em janeiro de 2019. Outros {ad} são anúncios de animais para “adopção”. Para os {cr} que sobram não se achou a causa.'),
          ('“Activa” é a palavra que mais resiste', 'É o nome de uma revista. Com maiúscula, saiu da conta: eram {activa} trechos.'),
          ('Cada governo trouxe a sua ortografia', 'No portal do Governo, de {gde} a {gate}, a grafia nova não desce de {gp} em nenhum ano com {gmin} trechos ou mais.')),
    aula_t='Para a sala de aula', aula='<i>As duas vidas do c</i>, uma aula de 50 minutos para o 10.º ano, a lápis, sem computador.', aula_folhas=(('folha-aluno.pdf', 'Folha do aluno'), ('folha-professor.pdf', 'Folha do professor')), aula_papel='A4, frente e verso, a preto',
    leiame='LEIA-ME: o que é cada tabela, cada coluna e como citar', licenca='Pode usar, com crédito: o texto, as medidas e as tabelas desta página têm a licença <a href="https://creativecommons.org/licenses/by/4.0/deed.pt">CC BY 4.0</a>. Os trechos de jornal continuam a ser de quem os escreveu.',
    tab_t='Para levar', tab='As tabelas por trás de cada gráfico, em CSV.', cod='O programa é aberto, com licença MIT. Com ele se mede qualquer outra troca de palavra na imprensa portuguesa: basta a lista das duas formas.', cod_onde='Código:', erros='Achou um erro? <a href="{u}/issues">Escreva ali</a>.')
TABELAS = (('viradas', 'A data de cada casa e o intervalo'), ('viradas_sensibilidade', 'As datas refeitas com outros métodos'), ('anuncios', 'O que cada casa anunciou'), ('paginas_por_casa_e_mes', 'Páginas e trechos, casa a casa, mês a mês'), ('palavras_por_casa_e_ano', 'Cada palavra, por casa e por ano'), ('publico_duas_leituras', 'Os trechos do <i>Público</i> e do P3, com as duas leituras'), ('amostra_200', 'Os duzentos trechos sorteados'), ('notas_por_casa', 'As notas de rodapé sobre o Acordo'), ('pares', 'As duas formas de cada palavra'))
# --- seção 10 ---
S10 = dict(epoca='última página lida: {d}', linhas=('Nenhuma delas se ouvia',), linhas_m=('Nenhuma', 'delas se ouvia'), leg='Cada letra vale {k} trechos na grafia atual. {c} perderam um <i>c</i>; {p}, um <i>p</i>.', alt='Um monte de {n} letras caídas: {c} são c e {p} são p.',
    nunca='Escolheu {casa}, que não adotou o Acordo. Esta página acabou como começou, com as consoantes todas.', outro='Escolher outro jornal',
    palavras='<i>Holanda</i> ou <i>Países Baixos</i>, <i>Estado Islâmico</i> ou <i>Daesh</i>: as mesmas páginas mostram que palavra os jornais usaram em cada ano. São {n} pares, jornal a jornal, em <a href="{u}">As palavras que os jornais trocaram</a>.',
    creditos=(('Projeto, texto e medição', AUTOR + '<br>Publicado em <time datetime="2026-12-31">31 de dezembro de 2026</time>'), ('Páginas', '<a href="https://arquivo.pt/">Arquivo.pt</a>, o arquivo da web portuguesa'), ('Listas de palavras', '<a href="https://natura.di.uminho.pt/">Projecto Natura</a>, Universidade do Minho'), ('Letras', 'Archivo, de Omnibus-Type, e Newsreader, de Production Type, com licença SIL OFL')))
# --- partilha ---
PARTILHA = 'A data em que cada jornal português<br>trocou acção por ação'
PARTILHA_ALT = 'A palavra acção em letras enormes, com o primeiro c a cair.'

# --- palavras das seções 3 a 10 que voltam à grafia anterior quando o jornal escolhido não mudou (lista conferida palavra a palavra; montar.py acusa se faltar ou sobrar alguma) ---
VOLTA = 'adotar adotariam adotou afetam atual coleção correta corretos direta diretamente direto exata exato exceto exceção fração noturno objetivo projeto redação retângulo selecionados seleção'
VOLTA_FICA = 'fato'      # aqui é a palavra de que se fala, não a voz da página
