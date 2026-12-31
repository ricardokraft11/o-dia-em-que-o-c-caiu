"""Os 25 pares escolhidos, por grupo, e a meia linha de diferença de sentido que vai à página."""
GRUPOS = {
 'Pessoas': ['deficientes','orgulhogay','transexual','ilegais','semabrigo','funcpublicos','colaboradores'],
 'Lugares': ['holanda','neerlandes','kiev','birmania'],
 'O que acontece': ['pedofilia','daesh','crise_clima','incendios','mpox','eutanasia','animais'],
 'Desporto': ['penalty','derbi','videoarbitro'],
 'Tecnologia': ['internet','fakenews']}
# pares medidos e postos de lado depois da segunda leitura
DE_LADO = {'indios2': 'as palavras não são equivalentes: a segunda serve a qualquer povo originário do mundo', 'drone': 'a coisa mudou junto com a palavra: a segunda passou a chamar também brinquedos e aparelhos de filmar'}
ORDEM = [p for g in GRUPOS.values() for p in g]
SENTIDO = {
 'deficientes': 'A segunda põe a pessoa antes da deficiência. Falam da mesma gente.',
 'orgulhogay': 'LGBT inclui também pessoas bissexuais e trans.',
 'transexual': 'Transgénero é mais largo: não supõe tratamento nem cirurgia.',
 'indios2': 'Indígenas serve para qualquer povo originário; índios, só para os das Américas.',
 'ilegais': 'A segunda junta "em situação irregular", "irregulares" e "indocumentados".',
 'semabrigo': 'A segunda diz uma situação, a primeira um grupo.',
 'funcpublicos': 'Nem todos os trabalhadores do Estado têm o vínculo de funcionário.',
 'colaboradores': 'Só depois de um número ("500 trabalhadores"). A primeira junta trabalhadores, funcionários e empregados.',
 'holanda': 'A Holanda é, em rigor, uma parte dos Países Baixos.',
 'neerlandes': 'Vale para a pessoa e para a língua.',
 'kiev': 'A mesma cidade: a primeira vem do russo, a segunda do ucraniano.',
 'birmania': 'O mesmo país. O nome novo foi imposto pela junta militar em 1989.',
 'pedofilia': 'Pedofilia é o nome de uma perturbação; abuso sexual é o crime. Nem todo o abuso é pedofilia.',
 'daesh': 'O mesmo grupo. Daesh é a sigla árabe, que o grupo rejeita.',
 'crise_clima': 'Crise acrescenta urgência.',
 'incendios': 'Rural inclui mato e campo agrícola.',
 'mpox': 'A mesma doença. A primeira junta monkeypox e varíola dos macacos.',
 'eutanasia': 'A segunda inclui também o suicídio assistido.',
 'animais': 'Quase sinónimos; a lei portuguesa usa a segunda.',
 'penalty': 'A mesma palavra, em inglês e em português.',
 'derbi': 'A mesma palavra, em inglês e em português.',
 'videoarbitro': 'VAR é a sigla inglesa de vídeo-árbitro assistente.',
 'internet': 'Só muda a maiúscula.',
 'drone': 'Nem todo o drone voa, mas nas notícias quase todos voam.',
 'fakenews': 'A mesma coisa, em português e em inglês.'}
