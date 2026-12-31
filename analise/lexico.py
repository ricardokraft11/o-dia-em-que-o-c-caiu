"""Léxico do estudo: que formas contam, em que classe, e o que fica de fora."""
import csv, os, re, unicodedata
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Grafia dupla em Portugal (as duas pronúncias são cultas): nunca entram na medida principal.
DUPLAS_RAIZ = r'^(s[eé]ct?or|sect?ori|subsect?or|carac?ter[ií]st|espect?ad|telespect?ad|expect?at|intersec?ç|olfac?t|dac?til|dac?tilo|veredic?t|cép?tic|cep?tic|sump?t|mirí?áp|conec?t|conec?ç|interconec?t|infec?t|infec?c|infec?ç|corrup?t|jac?t|confec?c)'
# Nomes próprios e marcas frequentes escritos com a consoante.
NOMES = {'baptista','baptistas','batista','batistas','victor','octávio','electrolux','optimus','activobank','activo','activa','vector'}
NOMES -= {'activo','activa'}      # "Activo Bank" trata-se pelo contexto, não pela palavra
VIZ_NOME = {('activo','bank'),('activo','caixa'),('actual','training'),('objectiva','editora')}
MESES = 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()
FACTO = {'facto':'fato','factos':'fatos'}
# Hipercorreções: a consoante é pronunciada em Portugal e o Acordo mantém-na. A forma sem consoante é erro (ou grafia brasileira).
HIPER = {'contacto':'contato','contactos':'contatos','contactar':'contatar','contactou':'contatou','impacto':'impato','impactos':'impatos','pacto':'pato','compacto':'compato','compacta':'compata',
 'convicção':'convição','convicções':'convições','ficção':'fição','fricção':'frição','sucção':'sução','intacto':'intato','intacta':'intata','opção':'oção','opções':'oções','opcional':'ocional','adepto':'adeto','adeptos':'adetos',
 'corrupção':'corrução','corrupto':'corruto','eucalipto':'eucalito','rapto':'rato','réptil':'rétil','bactéria':'batéria','bactérias':'batérias','néctar':'nétar','invicto':'invito','erupção':'erução','interrupção':'interrução',
 'interrupções':'interruções','núpcias':'núcias','egípcio':'egício','egípcios':'egícios','pictórico':'pitórico','técnico':'ténico','tecto':'teto','octogonal':'otogonal','lácteos':'láteos','lácteo':'láteo','abrupto':'abruto','inepto':'ineto','apto':'ato',
 'script':'scrit','factual':'fatual','factura':'fatura'}
for k in ('tecto','script','factura','pacto','rapto','invicto','apto','técnico','contacto_'): HIPER.pop(k, None)
ANT, NOV, REGRA = {}, {}, {}
DUP_A, DUP_N = {}, {}
for l in csv.DictReader(open(f'{R}/dados/tabelas/pares.csv', encoding='utf8')):
    a, n = l['anterior'], l['nova']
    if a in NOMES or n in NOMES: continue
    if re.match(DUPLAS_RAIZ, a) or l['estado'] != 'par':
        if a not in FACTO and a not in HIPER and l['nova_ja_existia_com_outro_sentido'] == 'não': DUP_A[a] = n; DUP_N[n] = a
        continue
    if l['nova_ja_existia_com_outro_sentido'] == 'sim': continue
    if ' ' in n: continue                       # locuções com hífen: tratadas em HIFEN
    ANT[a] = n; NOV.setdefault(n, a); REGRA[a] = l['regra']
CLASSE = lambda a: 'hifen' if 'hífen' in REGRA[a] else ('acento' if ('êem' in REGRA[a] or 'ói' in REGRA[a]) else 'consoante')
HIFEN = {'fim-de-semana':'fim de semana','fins-de-semana':'fins de semana','dia-a-dia':'dia a dia','hão-de':'hão de','há-de':'há de','cor-de-laranja':'cor de laranja'}
TOK = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ]+(?:-[A-Za-zÀ-ÖØ-öø-ÿ]+)*")
ESTR = {'the','of','and','for','with','from','to','is','by','le','la','les','des','du','et','el','los','las','del','y','una','un','der','die','und','executive','managing','en','art','best','supporting','cut','motion','picture','company','bank','inc','ltd','en','su','por el'}
def forma(t):
    """(classe, chave, estado) — chave é sempre a forma anterior; estado 'a' = anterior, 'n' = nova."""
    if t in ANT: return CLASSE(ANT and t), t, 'a'
    if t in NOV: return CLASSE(NOV[t]), NOV[t], 'n'
    if t in DUP_A: return 'dupla', t, 'a'
    if t in DUP_N: return 'dupla', DUP_N[t], 'n'
    if t in FACTO: return 'facto', t, 'a'
    if t in FACTO_N: return 'facto', FACTO_N[t], 'n'
    if t in HIPER: return 'hiper', t, 'a'
    if t in HIPER_N: return 'hiper', HIPER_N[t], 'n'
FACTO_N = {v: k for k, v in FACTO.items()}; HIPER_N = {v: k for k, v in HIPER.items()}
if __name__ == '__main__':
    print(len(ANT), len(NOV), len(DUP_A)); print([w for w in list(DUP_A)[:60]])
    for t in 'acção ação director atual fato facto contato setor infeção perspetiva adoptar veem vêem autoestrada co-produção impato'.split(): print(t, forma(t))
