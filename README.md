# O dia em que o c caiu

Quando cada jornal português trocou *acção* por *ação*, e que outras palavras os jornais trocaram desde 2006. As medidas saem das páginas guardadas no [Arquivo.pt](https://arquivo.pt).

- [ortografia.kraftlabs.dev](https://ortografia.kraftlabs.dev/): a data da troca em cada jornal, com as páginas que a mostram.
- [ortografia.kraftlabs.dev/palavras](https://ortografia.kraftlabs.dev/palavras/): *Holanda* ou *Países Baixos* e outros pares, ano a ano e jornal a jornal.

## O que está aqui

| Pasta | O que tem |
|---|---|
| `coleta/` | os pedidos à busca do Arquivo.pt |
| `analise/` | a medição da primeira página: trechos, datas, conferências |
| `dados/tabelas/`, `site-dados/` | as tabelas que saem dessa medição |
| `dados/segunda_leitura/` | as duas classificações das amostras, trecho a trecho |
| `fase2/regua/` | a medição dos pares de palavras |
| `pagina/` | a primeira página e os programas que a montam |
| `fase2/palavras/` | a segunda página, com os dados e os programas que a montam |
| `fase2/aula/` | as folhas para a sala de aula |

`VALIDACAO.md` diz como as medidas da primeira página foram conferidas e onde falham. [`fase2/regua/METODO.md`](fase2/regua/METODO.md) explica a medição da segunda. `DADOS-DO-SITE.md` explica os campos dos dados.

Nos trechos de jornal, os e-mails e telefones de outras pessoas foram trocados por […].

## Como se mediu

Um trecho é a palavra com as vizinhas. Conta uma vez por jornal, na primeira página guardada em que aparece. Menus, rodapés e textos que ficam semanas no mesmo lugar não contam. Comentários de leitores contam na primeira página e não contam na segunda. As amostras foram classificadas trecho a trecho por programa (modelos de linguagem), em duas leituras automáticas separadas.

Os programas usam só a busca do Arquivo.pt, com um pedido a cada cinco segundos. As ligações levam às páginas guardadas, e nenhum programa as abre: o `robots.txt` do Arquivo.pt não o permite.

## Refazer

Precisa de Python 3.14 para a coleta, para o extrator da segunda página (`fase2/regua/extrai_regua.py`) e para tudo o que lê a base, porque os textos estão comprimidos em zstd. Precisa também de `fonttools`, `brotli`, `numpy`, `Pillow` e `playwright`, e de Node com `playwright-core`.

A segunda página refaz-se só com o que está aqui:

    node fase2/palavras/montagem/montar.mjs

A primeira lê também a base de trechos, que não está aqui: são até 450 MB e trazem o texto inteiro das páginas dos jornais. A base refaz-se com a coleta, que demora horas, e com a medição:

    python3 coleta/fila.py corre
    sh analise/final.sh

Antes, ponha em `dados/bruto/natura/` as listas de palavras do [Projecto Natura](https://natura.di.uminho.pt/). `coleta/fontes_arquivo.py` guarda as páginas citadas como fonte. A data do *Jornal Económico* usa pedidos à parte, feitos por `fase2/regua/oje.py` e medidos por `fase2/regua/oje_mede.py`. O uso está no alto de cada programa.

Com a base pronta, este comando monta as duas páginas, confere os números e deixa em `publicar/` a pasta que vai ao ar. Se um número da página já não bater com a base, para e diz qual:

    python3 pagina/montagem/publicar.py

## Viu um erro?

Abra uma [issue](https://github.com/ricardokraft11/o-dia-em-que-o-c-caiu/issues) com a palavra, o jornal e a ligação da página guardada.

## Licença

- **Programas:** MIT (`LICENSE`).
- **Medidas e tabelas:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.pt-br). Cite: Ricardo Macêdo, *O dia em que o c caiu*, 2026.
- **Fora das duas licenças:** os trechos citados, que são dos jornais; as letras Archivo e Newsreader, com licença OFL; o recorte d'*Os Lusíadas* de 1572, cortesia da John Carter Brown Library, CC BY 4.0.
