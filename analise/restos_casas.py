#!/usr/bin/env python3
"""Grafia anterior que sobra depois da virada, por casa e por origem (regra: endereço e contexto; ver restos.py). Conta desde 30 dias depois da virada.
Casa que nasceu na grafia nova: desde o início. Amostra de até 1200 trechos por casa, sorteada com semente fixa. Saída: dados/bruto/restos/<casa>.json"""
from restos import *; from viradas_final import carrega, NASCEU
PASTA = f'{R}/dados/bruto/restos'; os.makedirs(PASTA, exist_ok=True)
CASAS_R = 'expresso visao record abola dn jn sicn tvi tsf cm rtp i sol rr sabado negocios observador nm sapo aeiou lusa dinheirovivo jeconomico ojogo governo presidencia parlamento dre'.split()
ANT_RX = re.compile(r'(?:segundo|com|conforme)[^.]{0,20}antiga ortografia|(?:ant(?:igo|erior))[^.]{0,12}acordo ortogr', re.I)
def faz(c):
    v = carrega()[c]; d = v['primeira_captura_nova']; de = mais(d, 30) if d else '20080101'
    tot = dict(DV.execute("SELECT est,count(*) FROM oc WHERE casa=? AND classe='consoante' AND fixo=0 AND ts1>=? GROUP BY 1", (c, de)).fetchall()); an = collections.Counter(); G = collections.defaultdict(list); ap = collections.Counter()
    for o in ocorrencias(c, 'a', de, '20261231', lim=1200):
        t = o['texto']; i = o['i']
        k = 'página republicada (data declarada com mais de um ano)' if o['antiga'] else 'texto com nota «escreve segundo a antiga ortografia»' if ANT_RX.search(t) and o['tipo'] == 'artigo' else origem(o['url'], o['titulo'], t, i, o['forma'])
        e = max(0, i - 90); G[k].append(dict(ts=o['ts'], url=o['url'], forma=o['forma'], tipo=o['tipo'], ctx=t[e:i + 90], i=i - e)); an[o['ts'][:4], k] += 1; ap[o['chave']] += 1
    with open(f'{PASTA}/{c}.json', 'w', encoding='utf8') as f: json.dump(dict(casa=c, de=de, a=tot.get('a', 0), n=tot.get('n', 0), lidos=sum(map(len, G.values())), origens={k: len(v) for k, v in G.items()}, anos=[[*k, v] for k, v in sorted(an.items())], exemplos={k: random.Random(5).sample(v, min(25, len(v))) for k, v in G.items()}), f, ensure_ascii=False); f.flush(); os.fsync(f.fileno())
    return c, tot, sorted(((len(v), k) for k, v in G.items()), reverse=True)[:6]
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    L = [c for c in (sys.argv[1:] or CASAS_R)]
    with ProcessPoolExecutor(2) as ex:
        for r in ex.map(faz, L): print(*r, flush=True)
