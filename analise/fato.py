#!/usr/bin/env python3
"""O medo do «fato»: classifica cada «fato(s)» pelo contexto.
 facto = sentido de acontecimento (de fato, o fato de, fato que, é um fato, fatos históricos...); roupa = vestuário; duvida = o contexto não decide.
Fontes: (1) corpus geral (base de ocorrências), taxa por casa e ano; (2) busca dirigida 'fato' por casa, para exemplos."""
from comum import *
from buscas import fato
ROUPA = re.compile(r"\b(gravata|banho|treino|treinos|macaco|vest|usa|usar|veste|camisa|calças|casaco|tecido|alfaiat|espacial|mergulh|surf|neopren|neoprene|carnaval|fantasia|gala|cerimónia|noiv|azul|preto|cinzent|branco|escuro|riscas|listado|botões|costur|moda|medida|colete|gravatas|sapat|cinza|fibra|lycra|guarda|trabalho|completo|saia|toureiro|luzes|boneco|robô|sensores|voador|térmic|isotérm|desenh|estilista|fatinho|chapéu|lã|linho|Armani|Boss|Zara|Dielmar|vestid|despiu|despir|trajar|elegan|bombeiro|proteção|protecção|astronauta|NASA|homem.aranha|super.her|piloto|competição|natação|nadador|speedo|aluga|comprar|loja|mala|cabide|lavar|sapatos)", re.I)
F1 = re.compile(r"(\bde fato\b(?! (de|e|escuro|completo|azul|preto|cinzento|macaco|treino|gravata|\w+ e gravata))|\b(o|ao|do|pelo|no|num|este|esse|outro|único|primeiro|simples|próprio) fato de (que|o|a|os|as|se|não|haver|ter|ser|estar|terem|serem|estarem|em|um|uma|nunca|já|ainda|muit|poder|exist|\w+[aei]r(em)?|\w+rmos)\b|\bfato (é que|que\b|consumado|histórico|político|novo|inédito|relevante|concreto|isolado|notório|jurídico|gerador|curioso|importante|raro|indesmentível|incontornável|inegável|real)|\b(é|foi|era|constitui|como|um) (um )?fato (consumado|que|incontest|indiscut|inegá|adquirido)|\bfatos (históric|polític|ocorridos|narrados|novos|relevantes|concretos|consumados|que|reais|e números|apurados|provados|descritos)|\b(os|aos|dos|estes|esses|alguns|vários|outros|perante) fatos\b(?! (de (banho|treino|macaco)|e gravat|macaco|escuros|azuis|pretos)))", re.I)
def classe(ctx):
    r = bool(ROUPA.search(ctx)); f = bool(F1.search(ctx))
    return 'facto' if f and not r else 'roupa' if r and not f else 'duvida'
if __name__ == '__main__':
    # (1) corpus geral
    T = collections.defaultdict(lambda: collections.Counter()); ex = []
    for casa, est, fo, tr, ts, u, tp, dt, vz in DV.execute("SELECT casa,est,forma,trecho,ts1,url,tipo,data,vezes FROM oc WHERE classe='facto'"):
        c = 'facto_escrito' if est == 'a' else classe(tr.replace('«', '').replace('»', '')); T[casa][c] += 1
        if c == 'facto': ex.append((casa, ts, tp, dt, tr, u))
    print('%-12s %8s %6s %6s %6s' % ('casa', 'facto', 'fato=f', 'roupa', 'dúvida'))
    for c in sorted(T, key=lambda c: -T[c]['facto_escrito']): print('%-12s %8d %6d %6d %6d' % (c, T[c]['facto_escrito'], T[c]['facto'], T[c]['roupa'], T[c]['duvida']))
    random.seed(4)
    for e in random.sample(ex, min(40, len(ex))): print(e[0], e[1][:8], e[2], e[4], e[5][:80])
