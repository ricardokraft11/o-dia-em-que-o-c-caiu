# Validação

O que foi medido, o que foi conferido e onde o método falha. Recolha: 22/12/2026 a 23/12/2026. Base: 195 181 páginas de 52 casas, em 87 449 pares casa e dia, de 1 de janeiro de 2006 a 15 de outubro de 2026; 229 500 trechos na grafia anterior e 289 863 na nova.

## 1. Classificados um a um por programa: 200 ocorrências ao acaso
Sorteio com semente fixa, 100 de cada grafia, congelado antes da leitura (`dados/tabelas/amostra_200.csv`, com contexto, ligação e veredito).
- **200 em 200 certas**: a palavra existe no texto, é a palavra que se quer medir e está na grafia que o programa lhe atribui. Com 200 acertos em 200, a precisão está acima de **98,2%** (limite de confiança de 95%, intervalo bilateral exato).
- "Certa" não quer dizer "escrita por um jornalista naquele dia": 20 das 200 são etiquetas ou rótulos ("Atualidade", "Redação"), 3 são citações e 2 são comentários de leitores.
- **Segunda leitura**, independente e sem ver a primeira: confirma 198 das 200. As outras duas são nomes de serviços públicos ("Departamento das Atividades Económicas", no JN; "Direcção Geral da Administração Escolar", no Público), que ela não contaria por serem nomes próprios; a palavra e a grafia estão certas.
- Para ver se a segunda leitura apanhava erros, iam misturados na amostra 44 casos errados de propósito: 16 com a etiqueta da grafia trocada e 28 nomes próprios ou erros de medida. Apanhou os 16 e 25 dos 28 (os três que passaram são "Arquitetura", duas vezes, e "Proteção Civil").
- A amostra mede precisão, não cobertura: não diz quantas palavras o programa deixou passar. O léxico tem 1664 palavras encontradas no arquivo; as que admitem duas formas em Portugal (*sector/setor*, *carácter/caráter*) ficaram de fora de propósito.

## 2. Controlo negativo: antes de haver Acordo em uso
Até 30/9/2008 nenhuma casa tinha mudado; a grafia nova devia ser zero. Foi **163 em 35 620 trechos (0,46%)**. Desses, 48 estão no Ciberdúvidas, que discute as duas grafias, e 36 no SAPO, quase todos em despachos da Reuters em português do Brasil; os outros espalham-se por 27 casas (9 no Expresso, 8 no Público), entre comentários de leitores, textos brasileiros e palavras partidas em PDF. É a ordem de grandeza do ruído de fundo.

## 3. Texto completo
O texto devolvido pela busca foi comparado com o do serviço `/textextracted` do Arquivo.pt nas mesmas capturas: só falta o título técnico da página.

## 4. Datas: o medido contra o que as casas anunciaram
O cálculo do dia não usa o anúncio. Em 18 casas com lacunas, porém, eu limitei a procura a uma janela de um a dois anos. Para saber se isso forçava o resultado, repeti a conta sem janela, de 2008 a 2026, em 21 casas: **19 dão o mesmo dia**. As duas que mudam são o SAPO (28/7/2011, ainda dentro do intervalo) e o **Record** (5/5/2010, fora dele). O Record mudou em duas fases, como avisara: 1% de grafia nova em outubro de 2008, 62% a 82% entre maio e dezembro de 2009, 88% ou mais a partir de maio de 2010. O programa escolhe uma ou outra fase conforme a janela.

As 28 citações de `dados/tabelas/anuncios.csv` foram procuradas letra a letra no texto arquivado.

| Casa | Anunciado | Medido no sítio | Intervalo de 95% | Cabe? |
|---|---|---|---|---|
| Record | 16/1/2009 | entre 31/10/2008 e 20/5/2009 | 29/10/2008 a 25/9/2009 | sim |
| Lusa | 30/1/2010 | entre 26/12/2009 e 23/3/2010 | 28/9/2009 a 5/4/2010 | sim |
| SIC Notícias | 8/6/2010 | entre 1/1/2012 e 2/1/2012 | 30/12/2011 a 23/1/2012 | **não** |
| Expresso | 26/6/2010 | entre 26/6/2010 e 27/6/2010 | 24/6/2010 a 30/6/2010 | sim |
| RTP | 1/1/2011 | entre 21/12/2010 e 21/1/2011 | 10/8/2010 a 24/1/2011 | sim |
| Porto Editora | 1/3/2011 | entre 22/1/2011 e 2/3/2011 | 4/8/2010 a 24/3/2011 | sim |
| Portal do Governo | 1/1/2012 | entre 14/12/2011 e 15/12/2011 | 7/12/2011 a 23/1/2012 | sim |
| Diário de Notícias | 1/1/2012 | entre 31/12/2011 e 1/1/2012 | 29/12/2011 a 4/1/2012 | sim |
| Diário da República | 1/1/2012 | entre 25/12/2011 e 3/1/2012 | 30/11/2011 a 10/9/2012 | sim |
| Assembleia da República | 1/1/2012 | entre 9/1/2012 e 10/1/2012 | 10/12/2011 a 24/1/2012 | sim |
| Correio da Manhã | 1/1/2013 | entre 1/1/2013 e 10/1/2013 | 18/12/2012 a 15/1/2013 | sim |
| Sábado | 1/1/2019 | entre 30/12/2018 e 31/12/2018 | 28/12/2018 a 3/1/2019 | sim |
| Jornal de Negócios | 1/1/2019 | entre 31/12/2018 e 2/1/2019 | 28/12/2018 a 7/1/2019 | sim |

A exceção é a **SIC Notícias**: o grupo anunciou 8/6/2010 e o sítio na Internet só mudou em janeiro de 2012. O anúncio falava dos "meios do grupo"; não medi a emissão, só o sítio.

## 5. Uma segunda régua: os meses
O Acordo também passou os meses para minúscula (*Janeiro* → *janeiro*). É outra regra, noutras palavras, e serve de prova independente só em parte. Em 21 casas de imprensa:
- em **sete** o degrau dos meses cai entre as mesmas duas capturas que o das consoantes: Record, Lusa, RTP, A Bola, JN, Correio da Manhã e Renascença;
- em **três**, com um dia de diferença: SIC Notícias, TVI24 e Sábado;
- em **três**, o dia é outro mas cabe no intervalo de 95% das consoantes: TSF, i e Negócios; no **Jornal Económico**, com as páginas extras de oje.pt, a primeira captura na regra nova é a mesma, 2/1/2012, e a última na antiga é de 29/12 nos meses e de 31/12 nas consoantes;
- em **sete**, não coincide: a diferença vai de 16 dias (DN) a quase oito meses (SAPO). No Expresso, os meses só mudam a 10 de agosto de 2010. As outras são a Visão, o Dinheiro Vivo, o IOL e o Sol.

Leio isto assim: onde o jornal mudou tudo de uma vez, as duas réguas concordam. Nas outras casas os meses seguiram outro calendário; pode ser o sistema de publicação a gerar as datas, mas não o verifiquei.

## 6. Sensibilidade ao método
Cada data foi recalculada com dez variantes: só páginas iniciais e secções, só artigos, sem as 10 ou as 30 palavras mais comuns, só com elas, com cada metade do léxico, sem grafias discutidas, com outro peso máximo por dia. **14 de 294 variantes** caem fora do intervalo publicado (`dados/tabelas/viradas_sensibilidade.csv`): Expresso (1), RTP (1), SIC Notícias (1), Presidência da República (2), Câmara Municipal de Lisboa (1), TSF (2), Correio da Manhã (1), Ministério da Educação (1), Banco de Portugal (1), Sol (1), i (2).

## 7. Erros encontrados e corrigidos pelo caminho
- A revista *Activa* e o concurso *Factor X* contavam como resistência. São marcas; saíram.
- No Sol, uma primeira passagem deu outubro de 2016. Com mais capturas deu setembro, depois julho e depois agosto de 2015. É uma mudança gradual: vale o intervalo, não o dia.
- Os discursos antigos no sítio da Presidência têm endereço curto e passaram por página inicial. Pareciam um recuo em 2014; eram arquivo. Corrigido.
- Uma primeira leitura do Público dava 12% de grafia nova em 2014. Vinha de uma amostra em que pesavam páginas de vídeo. Com as secções completas são cerca de 3%.
- O rótulo "Última atualização", posto pelo sistema de publicação, contava como texto do dia em várias casas (283 trechos no Expresso de 2010, 134 no Jornal de Angola de 2022). Passou a texto fixo, fora da conta.

## 8. Limites
- **Mede-se o sítio, não o jornal impresso nem a emissão.**
- O Arquivo.pt não guarda todos os dias. Lusa (sem capturas em janeiro e fevereiro de 2010), RTP, Record e Sábado têm lacunas à volta da mudança; o intervalo mostra-o.
- Universidades, partidos, câmaras e ministérios têm poucas páginas: só intervalo, nunca dia.
- Em O Jogo não há texto legível antes de julho de 2012, e aí já estava na grafia nova. A data fica por saber.
- A origem do que sobra depois da mudança vem de uma regra automática, menos no Público e no P3, classificados um a um por programa, em duas leituras automáticas separadas: no Público concordam em 532 de 664 trechos (kappa 0,76); no P3, em 76 de 107 (kappa 0,63). O desacordo está sobretudo em separar texto da redação, da agência e de origem que a página não diz. Da categoria "redação ou não identificada" leram-se 102 trechos de imprensa: 63 eram da redação, 19 opinião, 6 leitores, 5 texto fixo do sítio, 9 outros.
- As ligações seguem o formato da API do Arquivo.pt. O programa não as abriu, porque o `robots.txt` veda `/wayback` a programas.
- O Portal da Língua Portuguesa não foi consultado (veda programas deste tipo). Os pares foram confirmados com as listas do Projecto Natura, da Universidade do Minho.

## 9. Repetir
`sh analise/final.sh` refaz tudo a partir de `dados/bruto/respostas.sqlite`; `sh analise/resumo_final.sh` refaz os números citados. A recolha (`coleta/fila.py corre`) salta o que já tem. Ritmo usado: um pedido a cada 5 segundos, só em `/textsearch` e `/textextracted`.
