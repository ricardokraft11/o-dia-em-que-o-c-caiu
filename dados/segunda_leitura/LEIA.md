# Segunda leitura, às cegas

Um primeiro leitor classificou trechos de páginas portuguesas guardadas no Arquivo.pt. Você é o segundo leitor, independente. O que se quer saber é em quantos casos os dois concordam; por isso **não abra** `gabarito/`, `dados/tabelas/`, `ACHADOS.md`, `VALIDACAO.md`, `site-dados/`, `analise/`. Não use a rede (o `robots.txt` do Arquivo.pt veda `/wayback` a programas).

**Leia cada trecho.** Não escreva programa que classifique por endereço ou por palavra: a decisão é sua, lida uma a uma. O endereço é pista, e serve como pista. Dúvida verdadeira se marca como dúvida; não force.
Grave ao fim de cada lote, em `respostas/A_01.tsv`, `respostas/B_07.tsv` etc., uma linha por item, colunas separadas por tabulação. Se for interrompido, retome no primeiro lote sem arquivo.

## Pacote A (6 lotes): o caso é válido?
Cada item traz uma palavra entre `[[ ]]`, a palavra de referência e uma etiqueta: `anterior` (grafia com o c ou p mudo: *acção*, *óptimo*) ou `nova` (sem ele: *ação*, *ótimo*).
Linha: `A001 <tab> S, N ou D <tab> tipo <tab> nota (só se N ou D)`
- **S**: é mesmo a palavra comum cuja escrita o Acordo Ortográfico de 1990 muda em Portugal **e** a etiqueta está certa.
- **N**: não é (nome próprio, marca, título de obra, sigla, palavra partida, outra palavra, palavra que não muda) **ou** a etiqueta está trocada.
- **D**: não dá para decidir.
- tipo: `texto` (frase corrida, título ou chamada), `rotulo` (menu, seção, etiqueta), `citacao`, `leitor` (comentário), `outro`.

## Pacote B (20 lotes): no Público e no P3, quem escreveu isto?
O jornal recusou o Acordo; os trechos estão na grafia nova. De onde vem cada um?
Linha: `B001 <tab> código <tab> confiança 1, 2 ou 3 <tab> nota curta (só se confiança 1)`
| Código | Quem escreveu |
|---|---|
| RED | a redação do próprio jornal: notícia, reportagem, título, chamada |
| OPI | coluna, crónica, opinião ou blogue de autor |
| CON | autor convidado ou parceiro (universidade, associação, empresa) |
| LEI | comentário de leitor |
| AGE | agência de notícias |
| BRA | autor ou texto brasileiro |
| CIT | citação ou documento transcrito |
| VID | título de vídeo ou legenda de imagem |
| ESC | PÚBLICO na Escola, projeto para escolas |
| SER | texto de serviço do sítio: privacidade, assinaturas, ficha técnica |
| PUB | publicidade ou conteúdo comercial |
| AGN | agenda, sinopse, programação |
| NOM | nome próprio ou título de obra |
| AO | texto ou sátira sobre o próprio Acordo |
| ERR | erro de medida: não é a palavra |
| IND | não se consegue dizer |

## Pacote C (4 lotes): e a grafia antiga que sobrou nas outras casas?
Mesma linha do B. Códigos: RED, OPI (opinião ou crónica), LEI, BLO (blogue), FIX (texto fixo do sítio: menu, aviso, formulário), NOM, EST (documento ou discurso do Estado), OUT (agenda, citação, documento), IND. Nos itens da casa `expresso` de 2011 não há marca `[[ ]]` em todos: a palavra é a que está na grafia com consoante.

## No fim
Escreva `respostas/NOTAS.md`, até 200 palavras: que categorias se confundem, que lotes saíram menos seguros, o que você faria diferente na definição. Não calcule concordância. Responda com o número de itens por pacote e o resumo das notas.
