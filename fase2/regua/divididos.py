#!/usr/bin/env python3
"""A mesma notícia, duas palavras. Casos lidos na página inteira: a mesma empresa, o mesmo número, capturas do mesmo dia (na EMEF, com quatro dias de diferença), um jornal com cada palavra.
A frase é a que está na captura, letra por letra (o programa para se não a encontrar). `jornais_a` e `jornais_b`: todos os jornais do acervo que deram o caso com cada palavra.
A TAP fica na reserva: a única captura com «trabalhadores» é a do Negócios guardada no endereço sabado.pt, e a ligação confundia.
Saída: dados/divididos.csv (os escolhidos e os de reserva)."""
from base_regua import *
from pagina_texto import texto
# caso, ano, verbo, nome a procurar, número, de, até, vai à página?, (jornal A, frase), (jornal B, frase)
X = [('Barclays Capital', 'despedir', 'Barclays', '500', '20100811', '20100812', 1, ('sol', 'Barclays Capital vai despedir cerca de 500 trabalhadores em todo o mundo'), ('negocios', 'Barclays Capital pode despedir 500 colaboradores')),
 ('Opway', 'despedir', 'Opway', '200', '20110903', '20110903', 1, ('economico', 'A Opway vai avançar com o despedimento de 200 trabalhadores'), ('negocios', 'Opway dispensa 200 colaboradores em Portugal')),
 ('Cepsa', 'despedir', '(?i:cepsa)', '30', '20130225', '20130225', 1, ('jn', 'CEPSA dispensa 30 trabalhadores em Portugal'), ('abola', 'CEPSA deverá dispensar 30 colaboradores em Portugal')),
 ('Padaria Portuguesa', 'contratar', 'Padaria Portuguesa', '300', '20150206', '20150207', 1, ('tvi', 'Padaria Portuguesa está a contratar 300 trabalhadores'), ('rr', 'Padaria Portuguesa vai recrutar 300 colaboradores')),
 ('Sky', 'contratar', 'Sky', '80', '20190311', '20190311', 1, ('jeconomico', 'Sky vai recrutar mais 80 trabalhadores para centro tecnológico em Lisboa'), ('negocios', 'Britânica Sky vai contratar mais 80 colaboradores para centro tecnológico de Lisboa')),
 ('TAP', 'despedir', 'TAP', '124', '20210708', '20210708', 0, ('negocios', 'TAP inicia despedimento coletivo de 124 trabalhadores'), ('sol', 'TAP começa processo de despedimento coletivo e dispensa 124 colaboradores')),
 ('Soares da Costa', 'despedir', 'Soares da Costa', '500', '20151216', '20151216', 0, ('sicn', 'Soares da Costa avança para despedimento coletivo de 500 trabalhadores'), ('ojogo', 'Soares da Costa confirma dispensa de 500 colaboradores')),
 ('EMEF', 'contratar', 'EMEF', '85', '20160408', '20160412', 1, ('cm', 'EMEF contrata 85 trabalhadores para oficinas em Guifões e Entroncamento'), ('jeconomico', 'EMEF está a contratar 85 colaboradores'))]
L = []
for caso, verbo, nome, n, d0, d1, vai, *lados in X:
    J = collections.defaultdict(set); achado = {}
    for casa, ts, l, f, u in C.execute(f"SELECT casa,ts1,lado,forma,url FROM t WHERE par='colaboradores' AND lado IN ('a','b') AND casa IN ({IMP}) AND ts1 BETWEEN ? AND ? AND forma LIKE ? ORDER BY ts1", (d0, d1 + '99', n + ' %')):
        t = texto(casa, ts, u) or ''
        for m in re.finditer(re.escape(f), t):
            if re.search(nome, t[max(0, m.start() - 170):m.end() + 60]): J[l].add(casa)
        for k, (c, fr) in zip('ab', lados):
            if c == casa and fr in t and k not in achado: i = re.search(r'trabalhadores|colaboradores', fr); achado[k] = (c, ts, u, fr[:i.start()], i[0], fr[i.end():])
    assert set(achado) == {'a', 'b'}, (caso, achado, dict(J))
    for k in 'ab': c, ts, u, a, w, d = achado[k]; L.append(dict(caso=caso, ano=ts[:4], verbo=verbo, numero=n, na_pagina=vai, lado=k, casa=c, jornal=NOME[c].replace('TVI24 / TVI', 'TVI'), ts=ts, dia=f'{ts[:4]}-{ts[4:6]}-{ts[6:8]}', antes=a, forma=w, depois=d, jornais='; '.join(sorted(NOME[x].replace('TVI24 / TVI', 'TVI') for x in J[k])), url=u)); print(caso, L[-1]['dia'], L[-1]['jornal'], '|', a + '«' + w + '»' + d, '|', L[-1]['jornais'], '|', u[:80])
grava_csv('divididos.csv', L)
