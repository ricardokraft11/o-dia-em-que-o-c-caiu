# Dados do site

Tudo em `site-dados/`, em JSON compacto e UTF-8. Refaz-se com `sh analise/final.sh` a partir das respostas guardadas em `dados/bruto/respostas.sqlite`, sem novo pedido à rede. Datas em `AAAAMMDD`. Ligações no formato `https://arquivo.pt/wayback/<instante>/<endereço>`, o mesmo que a API devolve. O programa não as abriu, porque o `robots.txt` do Arquivo.pt veda `/wayback` a programas; antes de publicar, uma pessoa deve abrir as de `provas.json`.

**Trecho** = a palavra com as três anteriores e as três seguintes, contada uma vez, no dia da primeira captura. **Anterior** = grafia com a consoante (*acção*). **Nova** = sem ela (*ação*).

| Ficheiro | Serve a | Programa |
|---|---|---|
| `veiculos.json` | ecrãs 1, 2 e 3 | `analise/gera_site.py` |
| `meses.json`, `meses-exemplos.json` | 3 | `analise/meses.py` |
| `provas.json` | 2 e 3 | `analise/provas.py grava` |
| `anuncios.json` | 2 | `analise/anuncios_tabela.py`, `gera_site.py` |
| `palavras-indice.json`, `palavras-<letra>.json` | 5 | `analise/palavras.py` |
| `restos.json` | 4 e 7 | `analise/restos_site.py` |
| `publico-trechos.json` | 4 | `analise/restos_site.py` |
| `trechos-jogo.json` | 6 | `analise/jogo.py` |
| `metodo.json` | 8 | `gera_site.py` |

## veiculos.json
Lista, uma entrada por casa.
- `id`, `nome`, `tipo`, `site`, `grupo` (dono à data da virada), `paginas` (lidas), `dias` (com palavra sensível), `anos` = `{ano: [anterior, nova]}` em trechos.
- `situacao`: `adotou`; `oscila` (algum ano posterior com menos de 70% de grafia nova e 50 trechos ou mais, em `anos_de_oscilacao`); `recusou` (só o Público e o seu P3, porque o disseram por escrito); `manteve` (nunca mudou no que se mediu, sem declaração de recusa recolhida); `nasceu na grafia nova`; `usa as duas` (dicionário); `sem dados bastantes`.
- `vespera` = última captura do lado anterior; `dia` = primeira captura do lado novo; `intervalo` = 95%, já com os dias sem captura.
- `certeza`: `dia` (capturas seguidas e intervalo até 6 dias), `dias` (até 14), `semanas` (até 62), `meses`.
- `forma`: `corte` (até 20% de grafia nova nos 30 dias antes e 70% ou mais nos 30 depois) ou `rampa`; números em `trinta_dias` = [parte nova antes, trechos antes, parte nova depois, trechos depois].
- `antes`, `depois` = [parte nova, trechos] nos 90 dias de cada lado.
- `data_para_mostrar` e `dia_da_semana`: a data em tipos grandes. `origem_da_data` diz de onde vem: `anunciada, dentro do intervalo medido`; `medida`; `melhor estimativa; mostrar também o intervalo`; `só o intervalo` (não há data: escrever "entre … e …").
- `anunciada` e `anunciada_compativel`: a data que a casa anunciou e se cabe no intervalo medido. Na SIC Notícias não cabe.
- `ja_nova_em`: a primeira captura legível já estava na grafia nova (O Jogo).

## meses.json e meses-exemplos.json
`colunas` dá a ordem. `casas[id]` = lista de meses `[mes, lidas, so_anterior, so_nova, as_duas, trechos_anterior, trechos_nova]`. As quatro primeiras contagens são de **páginas**, as duas últimas de trechos. Para a cor da escada use trechos; para o texto do toque, páginas. `meses-exemplos.json[id][mes]` = até duas páginas `[instante, endereço, "a" ou "n"]`; carregar só ao tocar.

## provas.json
`{id: {antes: [...], depois: [...], par: {...}}}`, até três páginas de cada lado, da mais próxima do dia para a mais distante. Cada uma: `data`, `hora`, `palavra`, `trecho` (até 200 caracteres), `pos` e `tam` da palavra no trecho, `tipo` (capa, secção, artigo), `url`. **`par` é a melhor prova**: a mesma palavra nas duas grafias (`palavra: [anterior, nova]`). Quando existe, usar essa no lado a lado. No Jornal Económico de 2012 o arquivo guardou acentos partidos ("trÃªs"); os trechos vêm consertados, a página arquivada não.

## anuncios.json
`id`, `nome`, `data` (do anúncio), `prometida` (data prometida, se a há), `citacao` exata, `origem`, `url`. Cada citação foi procurada letra a letra no texto arquivado. Uma casa pode ter várias: o que prometeu em 2010 e o que fez.

## palavras-indice.json e palavras-<letra>.json
O índice tem `casas` (a ordem usada nas fichas), `letras` e `palavras` = `[anterior, nova, tipo, trechos]`. Carregar o índice na caixa de busca e a letra só quando for precisa. Ficha: `a` anterior; `n` nova; `t` tipo (`muda`, `não muda`, `dupla`); `r` regra (consoante, acento, hífen, mês, dupla, facto, hiper); `c` = `{casa: {ano com dois algarismos: [anterior, nova]}}`; `p` = `{casa: [instante, endereço]}`, a primeira página com a grafia nova a partir da virada dessa casa. Nas que não mudam, `n` repete `a`, e `x` é a forma sem consoante que às vezes aparece (*contato*, *fato*). Em *fato*, quase tudo é a peça de roupa: a contagem **não** é de erros.

## restos.json
`{id: {de, grafia, trechos_anterior, trechos_nova, lidos, metodo, origens: [{origem, n, exemplos}]}}`. `grafia` diz qual é a minoritária: `nova` no Público e no P3, `anterior` nas outras.
- **Público e P3**: todos os trechos foram classificados um a um por programa, em duas leituras automáticas separadas, a segunda sem ver a primeira; `origens` e `por_periodo` guardam só a primeira leitura e não vão à página. A página usa `leituras`: `trechos`, `iguais`, `kappa`, `acordo` (o que as duas viram igual, por origem) e `redacao` (`primeira`, `segunda`, `ambas`, `alguma`). Mostrar a faixa, não um número só: 11 na primeira, 39 na segunda, 5 nas duas, 45 em uma ou outra.
- **Outras 28 casas**: a origem vem de uma regra automática (endereço e contexto), em amostra de até 1200 trechos. A maior categoria é "texto da redação ou origem não identificada"; de 102 desses trechos, lidos em 17 casas de imprensa, 63 eram mesmo da redação. Mostrar como indicação, não como medida fina.

## publico-trechos.json
`{colunas, origens, trechos}` com os 771 trechos de grafia nova do *Público* (664) e do P3 (107) que continuam no arquivo: `casa`, `data`, `palavra`, `trecho`, `pos`, `tam`, `url`, `primeira`, `segunda` (o código da origem segundo cada leitura; `origens` traduz os códigos). Em 21 o texto da frase não pôde ser recuperado e `trecho` vem vazio. Carregar só quando o leitor chegar à seção do *Público*.

## trechos-jogo.json
30 trechos: `casa`, `nome`, `data`, `trecho`, `palavra`, `pos`, `tam`, `pista` (o que a palavra entrega), `url`. O leitor não deve ver `url` nem `nome` antes de responder.

## metodo.json
`recolha` [início, fim], `casas`, `paginas`, `dias_de_captura`, `primeira` e `ultima` captura, `trechos_anterior`, `trechos_nova`, `palavras_sensiveis`, `amostra`, `controlo_negativo`, `sensibilidade`, `regras`, `erros_conhecidos`.

## O que mudou em relação ao desenho
- `palavras.json` foi dividido por letra, com índice; `meses.json`, em dois.
- A frase de abertura prevista ("Entre 2009 e 2016") não bate com os dados: a Renascença mudou em fevereiro de 2018 e o Negócios e a Sábado em janeiro de 2019. Usar **"Entre 2009 e 2019"**.
- "Os que disseram não": dos que mediram, só o Público recusou por escrito. O Diário Económico anunciou que mudaria e fechou sem o fazer. O Jornal de Angola e o PCP mantiveram a grafia anterior; não recolhi declaração sua. Convém outro título para esses três.
- Em 20 casas há só intervalo, sem dia: 16 instituições (universidades, partidos, câmaras, ministérios, Presidência, Banco de Portugal) e SAPO, Ciberdúvidas, Infopédia e Dinheiro Vivo.

## Tabelas em `dados/tabelas/`
| Ficheiro | Linhas |
|---|---|
| `viradas.csv` | uma casa: véspera, dia, intervalo, parte nova 90 dias antes e depois, páginas lidas, série por ano |
| `viradas_sensibilidade.csv` | uma casa: o dia recalculado com dez variantes do método |
| `anuncios.csv` | um anúncio ou promessa, com citação e ligação |
| `paginas_por_casa_e_mes.csv` | casa e mês: páginas e trechos por grafia, menus à parte |
| `palavras_por_casa_e_ano.csv` | palavra, casa e ano |
| `restos_por_casa.csv` | casa e origem da grafia minoritária |
| `publico_lidos.csv` | cada trecho de grafia nova do Público e do P3, com a origem lida e a ligação |
| `publico_duas_leituras.csv` | os mesmos trechos com a origem segundo cada leitura, lado a lado |
| `restos_amostra_lida.csv` | 120 trechos "não identificados", com a origem lida |
| `expresso_2011_lidos.csv` | 60 trechos na grafia anterior em artigos do Expresso de 2011, com a origem lida |
| `notas_por_casa.csv` | notas "escrito ao abrigo do Acordo" e "segundo a antiga ortografia" |
| `amostra_200.csv` | a amostra de validação, com veredito |
| `fato_lidos.csv` | sentido de cada "fato" classificado por programa (`h` identifica o trecho na base) |
| `pares.csv` | as palavras medidas, nas duas grafias |
