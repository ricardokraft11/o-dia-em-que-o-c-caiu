# Dados da página das palavras

Gerados por `fase2/regua/exporta_pagina.py`, que se pode correr de novo (`python3 -B exporta_pagina.py`; `… prova` estraga uma cópia de oito maneiras e vê se a conferência apanha). Não editar à mão: a próxima corrida apaga. O programa só mexe nos ficheiros que ele próprio escreveu (`fase2/regua/dados/exportados.txt`).

## `indice.json`
Os 23 pares, já na ordem de exibição. Cada um:
- `id`, `A`, `B` (as duas palavras como se mostram), `caixa` (`alta` ou `mista`; só *Internet* é mista), `grupo`, `sentido` (a meia linha que as separa).
- `anos`: `[[ano, trechos com A, trechos com B], …]`. Anos sem trechos não aparecem.
- `antes` e `depois`: `{de, ate, n, b}`. A parte da segunda palavra é `b/n`.
- `sobem` de `com_dois`: jornais que subiram, entre os que têm material nas duas épocas. `trocaram` de `medidos`.
- `ficaram`: nomes dos jornais que ficaram na primeira palavra.
- `avisos`: frases prontas. `aviso` (só em *orgulho gay* e *morte assistida*): a frase que vai junto da figura.
- `desde` (só em *mpox*): 2022, o ano em que a contagem começa.

## `<par>.json`
`{formas, jornais}`. `formas` diz as variantes mais comuns de cada lado, para a nota de rodapé. `jornais`, já na ordem de exibição:
- `casa`, `nome`, `a`, `b`.
- `veredito`: `tipo`, `texto` (pronto a mostrar) e, quando há troca, `de` e `ate`.
  - `datado`: cabe em dois meses. Se tiver `margem`, `de` e `ate` são a última captura antes e a primeira depois, e `margem` é o intervalo de 95%.
  - `intervalo`: cabe em dois anos. `trocou`: trocou, sem data que se possa dizer. `nao`: não trocou (`lado` 0 ficou na primeira, `lado` 1 já usava a segunda). `misto`: usa as duas, ou usa a segunda mas não se sabe desde quando, ou as duas fontes não concordam. `pouco`: poucos trechos.
- `t`: `[[dia, lado, i], …]`. `dia` conta desde 1/1/2006 (dia 0). `lado` 0 é a primeira palavra, 1 a segunda. `i` é a linha em `t/<par>-<casa>.json`.

## `t/<par>-<casa>.json`
`[[ts, url, antes, forma, depois], …]`. A ligação é `https://arquivo.pt/wayback/{ts}/{url}`. Os espaços já estão em `antes` e `depois`: juntar os três sem pôr nada pelo meio.

## `verbos.json`, `verbo_contratar.json`, `verbo_despedir.json`
Aqui conta-se por **acontecimento**, e pode dizer-se "notícias".
- `verbos`: para cada um, `n` acontecimentos, `b` (soma das partes; não é inteiro porque um acontecimento pode dividir-se), `parte`, `intervalo` de 95%, `so_a`, `so_b`, `as_duas`, `antes_de_2014`, `desde_2014`, `sem_economicos`, `trechos` (quantos trechos deram esses acontecimentos).
- `verbo_*.json`: um por linha, `[dia, parte, número, [jornais com A], [jornais com B], [um trecho de cada palavra]]`.
- `divididos`: seis casos em que a mesma notícia saiu no mesmo dia com as duas palavras (na EMEF, com quatro dias de diferença). `manchetes` traz primeiro *trabalhadores*, depois *colaboradores*; `jornais` são todos os que escreveram assim naquele caso.

## A saber
- Nos textos, `*palavra*` marca a palavra citada. Trocar por itálico ou pela cor.
- Um trecho são três palavras antes e três depois, contado uma vez por jornal. A mesma manchete em listas diferentes pode contar mais de uma vez: por isso "trechos", nunca "notícias".
- As datas dos vereditos usam também uma segunda coleta, de 64 132 trechos, que **não está** em `t` nem em `anos`. Pode haver data onde quase não há traços: *Kiev* no Notícias ao Minuto. A página tem de o dizer.
- 2025 e 2026 têm poucos trechos. Não desenhar proporção de um ano com menos de 20.
- 835 trechos trazem o sinal `\ufffd`: a letra já se perdeu no Arquivo.pt. Nenhum na própria palavra medida. Não usar esses como exemplo.
- Os nomes mostrados nem sempre são os do estudo: escolhi a variante mais comum nos jornais (*imigrantes indocumentados* em vez de *imigrantes em situação irregular*; *trabalhadores do Estado* em vez de *trabalhadores da função pública*; *morte assistida* em vez de *morte medicamente assistida*; *situação de sem-abrigo* em vez de *pessoas em situação de sem-abrigo*).
