#!/usr/bin/env python3
"""site-dados/restos.json, site-dados/publico-trechos.json, dados/tabelas/restos_por_casa.csv e dados/tabelas/publico_duas_leituras.csv.
Público e P3: grafia nova numa casa que não adotou; TODOS os trechos classificados um a um por programa, em duas leituras que não se viram
(a primeira em dados/tabelas/publico_lidos.csv; a segunda em dados/segunda_leitura/). A origem só é dada como certa onde as duas concordam.
Outras casas: grafia anterior depois da virada; origem dada por regra de endereço e contexto (restos_casas.py), em amostra de até 1200 trechos por casa."""
from comum import *; import csv
from provas import recorte
from viradas_final import carrega
PES = re.compile(r'\b(violad|abus|morreu|matou|homic|assassin|suic[ií]d|vítima)', re.I)      # exemplos: evitar casos de gente comum
def periodo(ts): y = ts[:4]; return '2009-2012' if y < '2013' else y if y < '2017' else '2017-2024' if y < '2025' else '2025-2026'
COD = {'texto da redação': 'RED', 'opinião, coluna ou blogue de autor': 'OPI', 'texto de autor convidado ou parceiro': 'CON', 'comentário de leitor': 'LEI', 'agência': 'AGE', 'autor ou texto brasileiro': 'BRA', 'citação ou documento transcrito': 'CIT', 'vídeo ou legenda de imagem': 'VID',
       'PÚBLICO na Escola (projeto para escolas)': 'ESC', 'texto de serviço do sítio (privacidade, assinaturas, ficha técnica)': 'SER', 'publicidade ou conteúdo comercial': 'PUB', 'agenda, sinopse ou programação': 'AGN', 'nome próprio ou título de obra': 'NOM', 'sátira ou texto sobre o Acordo': 'AO', 'erro de medida': 'ERR', 'não se consegue dizer': 'IND'}
NOME = {v: k for k, v in COD.items()}; D2 = f'{R}/dados/segunda_leitura/'
def segunda():
    """{id do trecho: código dado pela segunda leitura}"""
    G = json.load(open(D2 + 'gabarito/B.json', encoding='utf8')); L = {int(r['n']): r['segunda'] for r in csv.DictReader(open(D2 + 'segunda_leitura.csv', encoding='utf8')) if r['pacote'] == 'B'}
    return {g['id']: L[i] for i, g in enumerate(G, 1) if i in L}
def kappa(par):
    n = len(par); po = sum(a == b for a, b in par) / n; A = collections.Counter(a for a, _ in par); B = collections.Counter(b for _, b in par); pe = sum(A[k] * B[k] for k in A) / n / n; return round((po - pe) / (1 - pe), 2)
def cita(r, tam=170):
    i = r['contexto'].find(r['palavra'], 0) if len(r['contexto']) < 150 else r['contexto'].find(r['palavra'], 147); i = i if i >= 0 else r['contexto'].find(r['palavra']); return recorte(r['contexto'], i, r['palavra'], tam)
def duas(c, X, S):
    """Junta as duas leituras de uma casa: contagens, origem só onde concordam e um registo por trecho."""
    P = [(r, COD[r['origem']], S[r['id']]) for r in X]; red = [('RED' == a, 'RED' == b) for _, a, b in P]; ok = collections.Counter(a for _, a, b in P if a == b)
    O = dict(trechos=len(P), iguais=sum(ok.values()), kappa=kappa([(a, b) for _, a, b in P]), redacao=dict(primeira=sum(a for a, _ in red), segunda=sum(b for _, b in red), ambas=sum(a and b for a, b in red), alguma=sum(a or b for a, b in red)),
             acordo=[dict(cod=k, origem=NOME[k], n=n) for k, n in ok.most_common()], sem_acordo=len(P) - sum(ok.values()), sem_acordo_com_redacao=sum(a != b and 'RED' in (a, b) for _, a, b in P))
    T = []
    for r, a, b in sorted(P, key=lambda x: (-ok[x[1]] if x[1] == x[2] else 1, x[1] if x[1] == x[2] else '', x[0]['instante'])):
        mostra = not PES.search(r['contexto']) and not PARTIDO.search(r['contexto']); t, p, m = cita(r) if mostra else ('', 0, 0)      # sem trecho: casos de gente comum e texto partido; fica só a ligação
        T.append([c, r['instante'][:8], r['palavra'], t, p, m, r['url'], a, b])
    return O, T
def publico():
    import publico_restos; vivos = {o['id'] for o in publico_restos.todos()}      # os lidos que ainda contam (o P3 ganhou páginas de arquivo mais antigas)
    L = [r for r in csv.DictReader(open(f'{R}/dados/tabelas/publico_lidos.csv', encoding='utf8')) if r['origem'] != 'erro de medida' and r['id'] in vivos]; O = {}
    for c in ('publico', 'p3'):
        X = [r for r in L if r['casa'] == c]; k = collections.Counter(r['origem'] for r in X)
        a, n = (DV.execute("SELECT count(*) FROM oc WHERE casa=? AND classe='consoante' AND fixo=0 AND est=? AND ts1>='2009'", (c, e)).fetchone()[0] for e in 'an')
        pe = collections.defaultdict(collections.Counter); [pe[periodo(r['instante'])].update([r['origem']]) for r in X]; og = []
        for o, q in k.most_common():
            C = [r for r in X if r['origem'] == o and not PES.search(r['contexto']) and not PARTIDO.search(r['contexto'])]; random.Random(4).shuffle(C); ex = []; us = set()
            for r in sorted(C, key=lambda r: r['url'] in us):
                if r['url'] in us or len(ex) == 4: continue
                us.add(r['url']); i = r['contexto'].find(r['palavra'], 0) if len(r['contexto']) < 150 else r['contexto'].find(r['palavra'], max(0, 150 - 3)); i = i if i >= 0 else r['contexto'].find(r['palavra'])
                t, p, m = recorte(r['contexto'], i, r['palavra'], 170); ex.append(dict(data=r['instante'][:8], palavra=r['palavra'], trecho=t, pos=p, tam=m, url=r['url']))
            og.append(dict(origem=o, n=q, exemplos=ex))
        O[c] = dict(de='20090101', grafia='nova', trechos_anterior=a, trechos_nova=n, lidos=len(X), metodo='todos os trechos classificados um a um por programa', origens=og, por_periodo={p: dict(v) for p, v in sorted(pe.items())})
    # as duas leituras: todos os trechos, erros de medida incluídos
    S = segunda(); Q = [r for r in csv.DictReader(open(f'{R}/dados/tabelas/publico_lidos.csv', encoding='utf8')) if r['id'] in vivos]; TT = []
    for c in ('publico', 'p3'):
        O[c]['leituras'], T = duas(c, [r for r in Q if r['casa'] == c], S); TT += T
        # A base conta cada ocorrência; a leitura conta cada trecho lido. Quando a palavra se repete a menos de quatro palavras de si mesma
        # ("A perceção sobre a perceção", "Ficha de Projeto Designação do Projeto"), as duas ocorrências são o mesmo trecho e contam uma vez.
        rep = sum(f in re.split('[«»]', t)[0].split()[-3:] for f, t in DV.execute("SELECT forma,trecho FROM oc WHERE casa=? AND classe='consoante' AND fixo=0 AND est='n' AND ts1>='2009'", (c,)))
        assert O[c]['trechos_nova'] - rep == O[c]['leituras']['trechos'], (c, O[c]['trechos_nova'], rep, O[c]['leituras']['trechos'])
        O[c].update(ocorrencias_nova=O[c]['trechos_nova'], repetidas_na_mesma_frase=rep, trechos_nova=O[c]['leituras']['trechos'])
    grava('site-dados/publico-trechos.json', dict(colunas='casa data palavra trecho pos tam url primeira segunda'.split(), origens=NOME, trechos=TT))
    with open(f'{R}/dados/tabelas/publico_duas_leituras.csv', 'w', newline='', encoding='utf8') as f:
        w = csv.writer(f); w.writerow('id casa instante palavra primeira_leitura segunda_leitura concordam contexto url'.split())
        for r in Q: w.writerow([r['id'], r['casa'], r['instante'], r['palavra'], r['origem'], NOME[S[r['id']]], 'sim' if COD[r['origem']] == S[r['id']] else 'não', r['contexto'], r['url']])
        f.flush(); os.fsync(f.fileno())
    return O
def outras():
    O = {}
    for f in sorted(os.listdir(f'{R}/dados/bruto/restos')):
        d = json.load(open(f'{R}/dados/bruto/restos/{f}', encoding='utf8')); c = d['casa']
        a, n = (DV.execute("SELECT count(*) FROM oc WHERE casa=? AND classe='consoante' AND fixo=0 AND est=? AND ts1>=?", (c, e, d['de'])).fetchone()[0] for e in 'an'); og = []
        for o, q in sorted(d['origens'].items(), key=lambda x: -x[1]):
            ex = []
            for r in d['exemplos'][o]:
                if PES.search(r['ctx']) or PARTIDO.search(r['ctx']) or len(ex) == 2: continue
                t, p, m = recorte(r['ctx'], r['i'], r['forma'], 150); ex.append(dict(data=r['ts'][:8], palavra=r['forma'], trecho=t, pos=p, tam=m, url=liga(r['url'], r['ts'])))
            og.append(dict(origem=o.replace('ou não identificado', 'ou origem não identificada'), n=q, exemplos=ex))
        O[c] = dict(de=d['de'], grafia='anterior', trechos_anterior=a, trechos_nova=n, lidos=d['lidos'], metodo='origem por regra de endereço e contexto' + (', em amostra' if d['lidos'] < a * .98 else ''), origens=og)
    return O
if __name__ == '__main__':
    O = publico(); O.update(outras()); print('bytes', grava('site-dados/restos.json', O), 'casas', len(O))
    with open(f'{R}/dados/tabelas/restos_por_casa.csv', 'w', newline='', encoding='utf8') as f:
        w = csv.writer(f); w.writerow('casa desde grafia_minoritaria trechos_anterior trechos_nova trechos_examinados metodo origem trechos_da_origem'.split())
        for c, v in O.items():
            for o in v['origens']: w.writerow([c, v['de'], v['grafia'], v['trechos_anterior'], v['trechos_nova'], v['lidos'], v['metodo'], o['origem'], o['n']])
        f.flush(); os.fsync(f.fileno())
    for c in ('publico', 'p3'):
        v = O[c]; print(c, v['trechos_anterior'], v['trechos_nova'], [(o['origem'], o['n']) for o in v['origens']]); print('   duas leituras', v['leituras'])
        for o in v['origens']:
            for e in o['exemplos'][:2]: print('   ', o['origem'][:20], e['data'], e['palavra'], '|', e['trecho'], '|', e['pos'], e['trecho'][e['pos']:e['pos'] + e['tam']] == e['palavra'])
    print({c: (v['trechos_anterior'], v['trechos_nova']) for c, v in O.items()})
