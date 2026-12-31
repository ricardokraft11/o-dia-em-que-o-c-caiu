#!/usr/bin/env python3
"""Dados da segunda página, pelo contrato de PAGINA-REGUA.md, em fase2/palavras/dados/. Pode-se correr quantas vezes for preciso; no fim confere-se a si próprio e para se algo falhar.
Lê: regua.sqlite (trechos), trocas_final.csv, robustez.csv, pares_escolhidos.csv, achados_api.csv datas_apertadas.csv (as datas da segunda coleta mandam sobre as antigas) e datas_desmentidas.csv (as que ela desmente)."""
import ast, html, shutil
from base_regua import *
from vereditos_lista import GRUPOS
DEST = f'{RAIZ}/fase2/palavras/dados'; MES = ('janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro')
le = lambda n: list(csv.DictReader(open(f'{AQUI}/dados/{n}', encoding='utf8')))
ROB = {r['par']: r for r in le('robustez.csv')}; ESC = {r['par']: r for r in le('pares_escolhidos.csv')}; TRO = {(r['par'], r['casa']): r for r in le('trocas_final.csv')}; API = {(r['par'], r['casa']): r for r in le('achados_api.csv')}
NOVAS = {(r['par'], r['casa']): r for r in le('datas_apertadas.csv')} if os.path.exists(f'{AQUI}/dados/datas_apertadas.csv') else {}
# as datas que a segunda coleta desmente (datas_desmente.py): só enfraquecem um veredito
CAIU = {(r['par'], r['casa']): r for r in le('datas_desmentidas.csv') if r['desmentida']} if os.path.exists(f'{AQUI}/dados/datas_desmentidas.csv') else {}
# nome do par na página: a forma mais escrita de cada lado (o que muda em relação a ACHADOS-REGUA.md está em LEIA.md)
ROTULO = {'ilegais': ('imigrantes ilegais', 'imigrantes indocumentados'), 'funcpublicos': ('funcionários públicos', 'trabalhadores do Estado'), 'eutanasia': ('eutanásia', 'morte assistida'), 'videoarbitro': ('vídeo-árbitro', 'VAR'), 'semabrigo': ('sem-abrigo', 'situação de sem-abrigo')}
NOMEG = {'Lugares': 'lugares', 'Pessoas': 'pessoas', 'O que acontece': 'o que acontece', 'Desporto': 'desporto', 'Tecnologia': 'tecnologia'}
SENTIDO = {
 'deficientes': 'A segunda põe a pessoa antes da deficiência. Falam das mesmas pessoas.', 'orgulhogay': 'LGBT inclui também pessoas bissexuais e trans.',
 'transexual': '*Transgénero* é mais largo: não supõe tratamento nem cirurgia.',
 'ilegais': 'Falam das mesmas pessoas. A primeira chama *ilegal* a pessoa; a segunda diz que lhe faltam papéis.', 'semabrigo': 'A segunda diz uma situação; a primeira, um grupo.',
 'funcpublicos': 'Nem todo trabalhador do Estado tem o vínculo de funcionário.', 'colaboradores': 'Só conta depois de um número, como em “500 trabalhadores”.',
 'holanda': 'A Holanda é, em rigor, uma parte dos Países Baixos.', 'neerlandes': 'Vale para a pessoa e para a língua.', 'kiev': 'A mesma cidade. A primeira forma vem do russo; a segunda, do ucraniano.',
 'birmania': 'O mesmo país. O nome novo foi imposto pela junta militar em 1989.', 'pedofilia': '*Pedofilia* é o nome de uma perturbação; *abuso sexual* é o crime. Nem todo abuso é pedofilia.',
 'daesh': 'O mesmo grupo. *Daesh* é a sigla árabe, que o grupo rejeita.', 'crise_clima': '*Crise* acrescenta urgência.', 'incendios': '*Rural* inclui mato e campo agrícola.', 'mpox': 'A mesma doença. O nome novo é da Organização Mundial da Saúde, de novembro de 2022.',
 'eutanasia': 'A segunda junta *morte assistida* e *morte medicamente assistida*.', 'animais': 'Quase a mesma coisa. A lei portuguesa usa a segunda.', 'penalty': 'A mesma palavra, escrita à inglesa e à portuguesa.', 'derbi': 'A mesma palavra, escrita à inglesa e à portuguesa.',
 'videoarbitro': '*VAR* é a sigla inglesa de árbitro assistente de vídeo.', 'internet': 'Só muda a maiúscula.', 'fakenews': 'A mesma coisa, em português e em inglês.'}
AVISOS = {
 'holanda': ['O *Record* ficou em *Holanda* nos trechos lidos. Na busca do Arquivo.pt, que é outra medida, *Países Baixos* aparece em {rec} das páginas dele de 2021 a 2024.'],
 'daesh': ['A troca da SIC Notícias e a do Correio da Manhã vieram logo depois dos atentados de Paris, em 13 de novembro de 2015. Isso não prova que uma coisa causou a outra.', 'A TSF voltou depois a *Estado Islâmico*: desde 2018, {tsf}.', 'A RTP fica sem veredito: as duas fontes não concordam.', 'Depois de 2017 há poucos trechos dos jornais que trocaram.'],
 'pedofilia': ['O assunto pesa: de 2022 a 2024, {igr} dos {igr_n} trechos falam da Igreja.', 'A segunda junta abuso sexual e abuso, de menores e de crianças.', 'Na Renascença, os trechos dizem que trocou e a busca do Arquivo.pt diz que não. Fica sem veredito.'],
 'deficientes': ['É uma subida lenta, com recuos. Não há uma data.', 'Nomes próprios de associações, leis e institutos ficaram de fora.'],
 'orgulhogay': ['São poucos trechos por ano, de poucos acontecimentos.', 'Além de *orgulho*, contam *marcha*, *parada* e *comunidade*.'],
 'ilegais': ['Há só {ile_n} trechos de 2020 a 2024. A subida é provável; o tamanho não se conhece.', 'Só {ile_j} jornais têm trechos suficientes nas duas épocas.', 'A segunda junta *indocumentados*, *irregulares*, *sem documentos* e *em situação irregular*.'],
 'funcpublicos': ['A segunda junta *trabalhadores do Estado*, *da administração pública* e *da função pública*.'],
 'colaboradores': ['Esta palavra não mudou. A diferença está no verbo: contratar ou despedir.', 'A primeira junta *trabalhadores*, *funcionários* e *empregados*.'],
 'kiev': ['Quase todo o *Kyiv* é do Notícias ao Minuto. Sem ele, *Kyiv* seria {kie} dos trechos de 2022 a 2024.'],
 'crise_clima': ['*Emergência climática* ficou de fora: é o nome de um ato político.'],
 'incendios': ['Juntam-se incêndios e fogos, no singular e no plural.'],
 'mpox': ['O nome novo é de 28 de novembro de 2022. Antes disso não havia escolha, e a contagem começa em 2022.', '*Varíola dos macacos* ficou de fora: os jornais quase não a escreveram.', 'São poucos trechos: {mpo_n} em 2023 e 2024.'],
 'eutanasia': ['Esta palavra não mudou. Está aqui por isso.'],
 'videoarbitro': ['A primeira junta *vídeo-árbitro* e *videoárbitro*.'],
 'internet': ['Só conta depois de palavras como *na* e *da*, para a maiúscula não ser a do começo da frase.'],
 'fakenews': ['Só {fak_j} jornais têm trechos suficientes nas duas épocas. O período recente vai de 2018 a 2020.']}
# meia frase junto da figura
AVISO = {'orgulhogay': 'O grupo nomeado também cresceu: *LGBT* junta mais gente do que *gay*.', 'eutanasia': 'A segunda inclui também o suicídio assistido.'}
DESDE = {'mpox': '2022'}      # antes deste ano a segunda palavra não existia: a contagem da página começa aqui
def data(d, ano=True, mes=True): return f"{int(d[6:8])}" + (f" de {MES[int(d[4:6]) - 1]}" if mes else '') + (f' de {d[:4]}' if ano else '')
def entre(de, ate, dias):
    if dias:
        if de[:6] == ate[:6]: return f'entre {data(de, False, False)} e {data(ate)}' if de != ate else f'em {data(ate)}'
        return f'entre {data(de, de[:4] != ate[:4])} e {data(ate)}'
    m = lambda d, a: MES[int(d[4:6]) - 1] + (f' de {d[:4]}' if a else '')
    return f'em {m(de, True)}' if de[:6] == ate[:6] else f'entre {m(de, de[:4] != ate[:4])} e {m(ate, True)}'
def limpo(s, de, ate):
    """Troca limpa: até 1% da nova antes, 90% depois, e 90% já nos primeiros 10 trechos depois. Então a data é a das duas capturas; senão é a do intervalo de 95%."""
    a, _ = share(s, '0', de); b, _ = share(s, ate, '9'); n = k = 0
    for d, x, y in s:
        if d >= ate and n < 10: n += x + y; k += y
    return a <= .01 and b >= .9 and n >= 10 and k / n >= .9
def primeiros(s, k=8):
    """Parte da nova nos primeiros k trechos que o jornal tem."""
    n = b = 0
    for _, x, y in s:
        n += x + y; b += y
        if n >= k: return b / n
    return 0
def veredito(par, casa, s, A, B):
    r = TRO[par, casa]; tot = sum(x[1] + x[2] for x in s); y0, y1 = ROB[par]['depois'].split('-'); p, n = share(s, y0, '9'); d1 = lambda x: f'{x[:4]}-{x[4:6]}-{x[6:8]}'
    z = API.get((par, casa), {}).get('busca_depois'); z = float(z) if z else None; sem = dict(tipo='misto', texto='as duas fontes não concordam')
    if tot < 20: return dict(tipo='pouco', texto='poucos trechos')
    if r['situacao'].startswith('trocou') and r['sentido'] == 'A para B':
        if z is not None and z <= .1: return sem
        x = CAIU.get((par, casa))
        if x and x['ainda_trocou'] == 'não': return dict(tipo='misto', texto=('usa' if p >= .9 else 'usa mais') + f' *{B}*, sem data que se possa dizer' if p >= .75 and n >= 8 else 'usa as duas')
        v = NOVAS.get((par, casa), r)
        if x and x['novo_de']: v, x = {**r, 'intervalo_de': x['novo_de'], 'intervalo_ate': x['novo_ate'], 'limpa': 'não'}, None      # as duas coletas não se tocam: o intervalo cobre as duas
        i, f = v['intervalo_de'], v['intervalo_ate']; u, w = v['ultima_captura_antes'], v['primeira_captura_depois']; larg = (dia(f) - dia(i)).days; base = dict(de=d1(i), ate=d1(f), ordem=d1(w))
        if x or min(int(v['trechos_antes']), int(v['trechos_depois'])) < 15 or larg > 731: return dict(tipo='trocou', texto='trocou, sem data que se possa dizer', **base)
        if larg > 62: return dict(tipo='intervalo', texto=entre(i, f, False), **base)
        if v['limpa'] == 'sim' if 'limpa' in v else limpo(s, u, w): return dict(tipo='datado', texto=entre(u, w, True), de=d1(u), ate=d1(w), margem=[d1(i), d1(f)], ordem=d1(w))
        return dict(tipo='datado', texto=entre(i, f, True), **base)
    if n < 8: return dict(tipo='pouco', texto=f'poucos trechos desde {y0}')
    if p <= .25 and z is not None and z >= .3: return sem
    if p <= .1: return dict(tipo='nao', lado=0, texto=f'ficou em *{A}*')
    if p <= .25: return dict(tipo='nao', lado=0, texto=(f'de {y0} a {y1}, ' if sum(x[2] for x in s) > .25 * tot else '') + f'quase sempre *{A}*')
    p0, n0 = share(s, '0', str(int(y0) - 1) + '1231')
    if p >= .75:
        if (p0 if n0 >= 8 else primeiros(s)) >= .75: return dict(tipo='nao', lado=1, texto=f'já usava *{B}*')
        return dict(tipo='misto', texto=('usa' if p >= .9 else 'usa mais') + f' *{B}*, sem data que se possa dizer')
    return dict(tipo='misto', texto='usa as duas')
MOJI = re.compile('Ã[\x80-\xbf¡-¿€-™]|â€|Â[\xa0-¿]')
def arruma(t):
    """Desfaz a dupla codificação (CÃ¢mara -> Câmara), resolve entidades que sobraram e tira restos de marcação. O que o arquivo guardou estragado (�) fica como está."""
    if MOJI.search(t):
        t = re.sub(r'(?<=\s)Ã[\s\xa0](?=[A-Za-zÀ-ÿ])', 'à ', t.replace('â€\ufffd', '”').replace('Â\xa0', ' ')); t = re.sub(r'(?<![A-Za-zÀ-ÿ])Â(?=\s)|(?<=\w)Â(?=\s)', ' ', t)
        t = re.sub(r'[\x80-ÿ€-™‚-…ˆ˜Œ-žƒ]{2,}', lambda m: conserta(m[0]), t)
    for _ in range(2): t = html.unescape(t)
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', ' ', t).replace('<', ' ').replace('\u00ad', '')).strip(' ')
def conserta(x):
    try: return b''.join(c.encode('cp1252') if c not in '\x81\x8d\x8f\x90\x9d' else bytes([ord(c)]) for c in x).decode('utf8')
    except (UnicodeDecodeError, UnicodeEncodeError): return x
def parte(trecho, forma):
    i = trecho.find('«' + forma + '»'); a, d = trecho[:i], trecho[i + len(forma) + 2:]
    e1, e2 = a[-1:] == ' ', d[:1] == ' '; cheio = len(a) >= 110, len(d) >= 110; a, f, d = arruma(a), arruma(forma), arruma(d)
    if len(a) > 90 or cheio[0]: a = a[-90:].split(' ', 1)[-1]
    if len(d) > 90 or cheio[1]: d = d[:90].rsplit(' ', 1)[0]
    return a + (' ' if e1 and a else ''), f, (' ' if e2 and d else '') + d
def linhas(sql, v): return C.execute(f"SELECT casa,lado,ts1,url,forma,trecho FROM t WHERE conta=1 AND lado<>'c' AND casa IN ({IMP}) AND {sql} ORDER BY ts1,rowid", v).fetchall()
D0 = D.date(2006, 1, 1)
def grava(nome, x):
    f = f'{NOVO}/{nome}'; os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, 'w', encoding='utf8') as g: json.dump(x, g, ensure_ascii=False, separators=(',', ':'))
def jornais(par, L, A, B, ver=True):
    """Escreve os ficheiros de trechos e devolve as réguas."""
    d = collections.defaultdict(list); J = []
    for c, l, ts, url, f, t in L: d[c].append((ts, url, l, f, t))
    for c, X in d.items():
        grava(f't/{par}-{c}.json', [[ts, url, *parte(t, f)] for ts, url, l, f, t in X]); a = sum(x[2] == 'a' for x in X); s = serie(par, c, DESDE.get(par, '2006') + '0101') if ver else None
        J.append(dict(casa=c, nome=NOME[c].replace('TVI24 / TVI', 'TVI'), a=a, b=len(X) - a, **(dict(veredito=veredito(par, c, s, A, B)) if ver else {}), t=[[(dia(x[0]) - D0).days, int(x[2] == 'b'), i] for i, x in enumerate(X)]))
    return J
PAD = re.compile(r'https://arquivo\.pt/wayback/(?:19|20)\d{12}/https?://[^\s<>"]+$')
def confere(P0):
    """Confere os ficheiros já escritos, sem usar nada do que os fez."""
    E = []; nt = maior = 0; ok = lambda c, *m: c or E.append(' '.join(map(str, m))); J0 = lambda n: json.load(open(f'{P0}/{n}', encoding='utf8')); I = J0('indice.json'); usados = set()
    def par(q, J, soma):
        nonlocal nt, maior
        for j in J:
            f = f't/{q}-{j["casa"]}.json'; usados.add(f[2:]); T = J0(f); maior = max(maior, os.path.getsize(f'{P0}/{f}')); ok(len(T) == len(j['t']) == j['a'] + j['b'], q, j['casa'], 'traços e trechos em número diferente'); ok(sum(x[1] for x in j['t']) == j['b'], q, j['casa'], 'lados'); ok(sorted(x[2] for x in j['t']) == list(range(len(T))), q, j['casa'], 'índices')
            for d, l, i in j['t']:
                if i >= len(T): continue
                ts, url, a, fo, de = T[i]; s = a + fo + de; nt += 1; ok((D.date(int(ts[:4]), int(ts[4:6]), int(ts[6:8])) - D.date(2006, 1, 1)).days == d, q, j['casa'], 'dia', ts); ok(PAD.match(f'https://arquivo.pt/wayback/{ts}/{url}'), 'endereço', ts, url)
                ok('<' not in s and html.unescape(s) == s, 'marcação', q, j['casa'], ts, s[:80]); ok(fo.strip() and len(a) < 100 and len(de) < 100, 'forma vazia ou texto longo', q, j['casa'], ts)
        ok(sum(len(j['t']) for j in J) == soma, q, 'a soma dos traços não é a dos anos')
    for x in I:
        X = J0(x['id'] + '.json'); J = X['jornais']; q = lambda k, m: sum((a + b, b)[m] for y, a, b in x['anos'] if x[k]['de'] <= y <= x[k]['ate']); par(x['id'], J, sum(a + b for _, a, b in x['anos'])); V = [j['veredito'] for j in J]
        ok(sum(b for _, _, b in x['anos']) == sum(j['b'] for j in J), x['id'], 'lados por ano'); [ok((q(k, 0), q(k, 1)) == (x[k]['n'], x[k]['b']), x['id'], 'período', k) for k in ('antes', 'depois')]
        ok(all(v['texto'] and v['tipo'] in ('datado', 'intervalo', 'trocou', 'nao', 'misto', 'pouco') for v in V), x['id'], 'veredito'); ok(sum(v['tipo'] in ('datado', 'intervalo', 'trocou') for v in V) == x['trocaram'] <= x['medidos'], x['id'], 'trocaram'); ok(x['sobem'] <= x['com_dois'], x['id'], 'sobem')
        ok(all(x['A'] in v['texto'] or x['B'] in v['texto'] for v in V if '*' in v['texto']) and not any(re.search('[—–]|nunca|notícia', z) for z in [x['sentido'], *x['avisos'], *(v['texto'] for v in V)] if x['id'] != 'fakenews'), x['id'], 'texto')
    VB = J0('verbos.json'); bom = lambda ts, url, a, f, d, *m: (ok(PAD.match(f'https://arquivo.pt/wayback/{ts}/{url}'), 'endereço', *m, ts, url), ok('<' not in a + f + d and html.unescape(a + f + d) == a + f + d and f, 'marcação', *m, ts))
    for v in VB['verbos']:
        X = J0(f'verbo_{v["id"]}.json'); ok(len(X) == v['n'] == v['so_a'] + v['so_b'] + v['as_duas'], v['id'], 'acontecimentos'); ok(abs(sum(x[1] for x in X) - v['b']) < .2 and v['intervalo'][0] < v['b'] / v['n'] < v['intervalo'][1], v['id'], 'parte ou intervalo')
        for x in X: ok(x[3] or x[4], v['id'], 'sem jornal'); ok((x[1] == 0) == (not x[4]) and (x[1] == 1) == (not x[3]), v['id'], 'parte e jornais', x[:5]); [bom(*y, v['id']) for y in x[5]]
    ok(4 <= len(VB['divididos']) <= 6 and len({d['ano'] for d in VB['divididos']}) == len(VB['divididos']), 'divididos')
    for d in VB['divididos']:
        ok([m['lado'] for m in d['manchetes']] == [0, 1] and [m['forma'] for m in d['manchetes']] == ['trabalhadores', 'colaboradores'] and all(str(d['numero']) in m['antes'] for m in d['manchetes']), d['caso'], 'manchetes'); [bom(m['ts'], m['url'], m['antes'], m['forma'], m['depois'], d['caso']) for m in d['manchetes']]
    kb = os.path.getsize(f'{P0}/indice.json') / 1024; ok(kb < 60, 'índice com', kb, 'KB'); ok(len(I) == 23 == len({x['id'] for x in I}), 'pares', len(I)); ok(set(os.listdir(P0 + '/t')) == usados, 'ficheiros de trechos a mais ou a menos')
    return E, f'traços {nt} | índice {kb:.1f} KB | maior ficheiro de trechos {maior / 1024:.0f} KB | ficheiros {sum(len(f) for _, _, f in os.walk(P0))} | erros {len(E)}'
def numeros_avisos():
    """Os números que entram nos avisos, tirados da base e dos CSV."""
    q = lambda sql: C.execute(f"SELECT count(*),sum(lado='b') FROM t WHERE conta=1 AND lado<>'c' AND casa IN ({IMP}) AND {sql}").fetchone(); S = {(r['par'], r['assunto'], r['periodo']): int(r['trechos']) for r in le('assunto.csv')}; EXT = 'zero um dois três quatro cinco seis sete oito nove dez'.split(); j = lambda p: EXT[int(ROB[p]['jornais_no_painel'])]
    rec = [round(100 * float(r['busca'])) for r in le('achados_api_anos.csv') if r['par'] == 'holanda' and r['casa'] == 'record' and '2021' <= r['ano'] <= '2024' and r['busca']]; n, b = q("par='daesh' AND casa='tsf' AND ts1>='2018'"); k = q("par='kiev' AND casa<>'nm' AND substr(ts1,1,4) BETWEEN '2022' AND '2024'"); i = S['pedofilia', 'Igreja', '2022-2024']
    assert ROB['ilegais']['depois'] == '2020-2024' and ROB['mpox']['depois'] == '2023-2024' and ROB['fakenews']['depois'] == '2018-2020' and len(rec) == 4
    return dict(tsf=f'{"um" if b == 1 else b} *Daesh* em {n} trechos', rec=f'{min(rec)}% a {max(rec)}%', igr=i, igr_n=i + S['pedofilia', 'sem Igreja', '2022-2024'], ile_n=ROB['ilegais']['trechos_depois'], ile_j=j('ilegais'), kie=('%.1f' % (100 * k[1] / k[0])).replace('.', ',') + '%', mpo_n=ROB['mpox']['trechos_depois'], fak_j=j('fakenews'))
def prova():
    """A conferência só vale se apanhar erros: estraga uma cópia de oito maneiras e vê se cada uma é vista."""
    T = f'{AQUI}/log/prova_exporta'; n = 0; J = lambda f: json.load(open(f'{T}/{f}', encoding='utf8')); W = lambda f, x: json.dump(x, open(f'{T}/{f}', 'w', encoding='utf8'), ensure_ascii=False)
    def a1(): x = J('indice.json'); x[0]['anos'][3][1] += 1; W('indice.json', x)
    def a2(): x = J('daesh.json'); x['jornais'][0]['t'][5][1] ^= 1; W('daesh.json', x)
    def a3(): x = J('daesh.json'); x['jornais'][0]['t'][5][0] += 1; W('daesh.json', x)
    def a4(): x = J('t/kiev-dn.json'); x[2][1] = 'dn.pt/a b'; W('t/kiev-dn.json', x)
    def a5(): x = J('t/kiev-dn.json'); x[2][2] += '<b>'; W('t/kiev-dn.json', x)
    def a6(): x = J('t/kiev-dn.json'); x[2][4] += ' &amp; '; W('t/kiev-dn.json', x)
    def a7(): x = J('t/kiev-dn.json'); W('t/kiev-dn.json', x[:-1])
    def a8(): x = J('indice.json'); x[1]['trocaram'] += 1; W('indice.json', x)
    for a in (a1, a2, a3, a4, a5, a6, a7, a8):
        shutil.rmtree(T, ignore_errors=True); shutil.copytree(DEST, T, ignore=lambda d, f: [x for x in f if x == 'LEIA.md']); a(); E, _ = confere(T); n += bool(E); print(' ', a.__name__, 'apanhado:' if E else 'NÃO APANHADO', (E or [''])[0][:110])
    shutil.rmtree(T); print('estragos apanhados', n, 'de 8')
ORD = lambda j: (0 if j['veredito'].get('lado') == 1 else 1 if 'ordem' in j['veredito'] else 2 if j['veredito']['tipo'] == 'misto' else 3 if j['veredito']['tipo'] == 'nao' else 4, j['veredito'].get('ordem', ''), -(j['a'] + j['b']))
if __name__ == '__main__':
    if sys.argv[1:] == ['prova']: prova(); sys.exit()
    NA = numeros_avisos(); print('números dos avisos:', NA)
    NOVO = DEST + '.novo'; shutil.rmtree(NOVO, ignore_errors=True); os.makedirs(NOVO); forca = lambda p: float(ROB[p]['B_depois']) - float(ROB[p]['B_antes'])
    G = {p: g for g, v in GRUPOS.items() for p in v}; topo = ['holanda', 'daesh', 'pedofilia', 'deficientes']; fim = ['colaboradores', 'eutanasia']
    ordem = topo + [p for g in NOMEG for p in sorted((x for x in GRUPOS[g] if x not in topo + fim), key=lambda p: -forca(p))] + fim; I = []; sem_busca = {}
    for p in ordem:
        A, B = ROTULO.get(p, (ESC[p]['A'], ESC[p]['B'])); L = linhas('par=? AND ts1>=?', (p, DESDE.get(p, '2006'))); an = collections.OrderedDict(); R = ROB[p]; F = [collections.Counter(), collections.Counter()]
        for c, l, ts, url, f, t in L: an.setdefault(ts[:4], [0, 0])[l == 'b'] += 1; F[l == 'b'][re.sub(r'^[\d. ]+|^(?:mil|milhares de|centenas de|dezenas de|milhões de) ', '', f.lower()).strip()] += 1
        J = sorted(jornais(p, L, A, B), key=ORD); sem_busca[p] = int(ESC[p]['trocaram']) - sum('ordem' in j['veredito'] for j in J) - sum(k[0] == p and r['ainda_trocou'] == 'não' for k, r in CAIU.items()); per = lambda k: (lambda y: dict(de=int(y[0]), ate=int(y[1]), n=int(R['trechos_' + k]), b=sum(v[1] for a, v in an.items() if y[0] <= a <= y[1])))(R[k].split('-'))
        grava(f'{p}.json', dict(formas=dict(A=F[0].most_common(8), B=F[1].most_common(8)), jornais=[{**j, 'veredito': {k: v for k, v in j['veredito'].items() if k != 'ordem'}} for j in J]))
        I.append(dict(id=p, A=A, B=B, caixa='mista' if p == 'internet' else 'alta', grupo=NOMEG[G[p]], sentido=SENTIDO[p], anos=[[int(y), *v] for y, v in an.items()], antes=per('antes'), depois=per('depois'), sobem=int(R['jornais_que_subiram']), com_dois=int(R['jornais_no_painel']),
            trocaram=sum('ordem' in j['veredito'] for j in J), medidos=int(ESC[p]['medidos']), ficaram=[j['nome'] for j in J if j['veredito'].get('lado') == 0 and j['veredito']['texto'].startswith('ficou')], avisos=[x.format(**NA) for x in AVISOS.get(p, [])], **({'aviso': AVISO[p]} if p in AVISO else {}), **({'desde': int(DESDE[p])} if p in DESDE else {})))
    grava('indice.json', I)
    # contratar e despedir: por acontecimento (acontecimentos.py), e a mesma notícia com as duas palavras (divididos.py)
    from acontecimentos import acontecimentos, parte as parte_ac; EV = acontecimentos(); K = {(r['verbo'], r['recorte']): r for r in le('contratar_despedir_acontecimentos.csv')}; O = []; tx = lambda r: [r['ts'], r['url'], *parte(r['trecho'], r['forma'])]
    for v in ('contratar', 'despedir'):
        k = K[v, 'todos']; e2 = K[v, 'sem a imprensa económica']; X = []; w = lambda r: [round(float(x), 3) for x in r['wilson'].split(' a ')]
        for e in EV[v]:
            la, lb = (sorted({NOME[r['casa']].replace('TVI24 / TVI', 'TVI') for r in e if r['lado'] == l}) for l in 'ab'); ex = [next(r for r in e if r['lado'] == l) for l in 'ab' if any(r['lado'] == l for r in e)]; X.append([(dia(e[0]['ts']) - D0).days, round(parte_ac(e), 3), e[0]['n'], la, lb, [tx(r) for r in ex]])
        X.sort(key=lambda x: x[0]); grava(f'verbo_{v}.json', X); assert len(X) == int(k['acontecimentos']) and abs(sum(x[1] for x in X) - float(k['com_colaboradores'])) < .2, v
        O.append(dict(id=v, verbo=v, A='trabalhadores', B='colaboradores', n=len(X), b=float(k['com_colaboradores']), parte=float(k['parte']), intervalo=w(k), trechos=int(k['trechos']), so_a=int(k['so_trabalhadores']), so_b=int(k['so_colaboradores']), as_duas=int(k['as_duas']), antes_de_2014=float(K[v, '2006 a 2013']['parte']), desde_2014=float(K[v, '2014 em diante']['parte']), sem_economicos=dict(n=int(e2['acontecimentos']), parte=float(e2['parte']), intervalo=w(e2)), inclui={'contratar': ['contratar', 'recrutar', 'admitir'], 'despedir': ['despedir', 'dispensar', 'rescindir']}[v]))
    DV = collections.OrderedDict()
    for r in le('divididos.csv'):
        if r['na_pagina'] == '1': DV.setdefault(r['caso'], dict(caso=r['caso'], ano=int(r['ano']), verbo=r['verbo'], numero=int(r['numero']), manchetes=[]))['manchetes'].append(dict(lado=int(r['lado'] == 'b'), jornal=r['jornal'], dia=r['dia'], ts=r['ts'], url=r['url'], antes=r['antes'], forma=r['forma'], depois=r['depois'], jornais=r['jornais'].split('; ')))
    grava('verbos.json', dict(verbos=O, divididos=sorted(DV.values(), key=lambda d: d['ano']), avisos=['Conta acontecimentos: a mesma notícia repetida em várias capas vale uma. Se os jornais se dividiram, vale a parte deles que escreveu *colaboradores*.', 'A primeira junta *trabalhadores*, *funcionários* e *empregados*.', 'Só conta quando o verbo vem até 25 letras antes do número. Saiu o que foi negado, evitado ou só hipótese.', 'Muitas contratações chegam aos jornais por comunicado da empresa, que já traz a palavra. Não se pode dizer que a escolha é do jornalista.', 'Este resultado não tem segunda fonte.']))
    # LEIA.md: o texto está em leia_modelo.md; os números vêm daqui
    fffd = sum(open(os.path.join(d, x), encoding='utf8').read().count('\ufffd') > 0 and sum('\ufffd' in ''.join(map(str, l[2:5])) for l in json.load(open(os.path.join(d, x), encoding='utf8'))) for d, _, F_ in os.walk(NOVO + '/t') for x in F_)
    nomes = '; '.join(f'*{ROTULO[p][1]}* em vez de *{ESC[p]["B"]}*' for p in ROTULO if ROTULO[p][1] != ESC[p]['B'])
    s = open(f'{AQUI}/leia_modelo.md', encoding='utf8').read().replace('{FFFD}', str(fffd)).replace('{NOMES}', nomes).replace('{NOVOS}', f"{sum(int(r['trechos_novos']) for r in le('datas_todas.csv')):,}".replace(',', ' ')); open(f'{NOVO}/LEIA.md', 'w', encoding='utf8').write(s)
    erros, res = confere(NOVO); print(res, '| trocas retiradas porque a busca as desmente', {k: v for k, v in sem_busca.items() if v}); [print('  ERRO', e) for e in erros[:20]]
    if erros: sys.exit(1)
    # só se trocam os ficheiros deste programa; o que outra pessoa tiver posto na pasta fica onde está
    meus = [os.path.relpath(os.path.join(d, n), NOVO) for d, _, f in os.walk(NOVO) for n in f]; os.makedirs(f'{DEST}/t', exist_ok=True); lista = f'{AQUI}/dados/exportados.txt'
    antes = set(open(lista).read().split('\n')) if os.path.exists(lista) else set()
    for n in meus: os.replace(f'{NOVO}/{n}', f'{DEST}/{n}')
    for n in antes - set(meus) - {''}:
        if os.path.exists(f'{DEST}/{n}'): os.remove(f'{DEST}/{n}')
    open(lista, 'w').write('\n'.join(sorted(meus))); shutil.rmtree(NOVO); os.sync(); print('gravado em', DEST)
