"""Trechos que a leitura dos trechos mostrou não serem o que o par quer comparar. Saem da conta (coluna `fora` = 1) em consolida.py; continuam na base.
Cada regra: (par, lado, que parte se olha: forma, antes ou depois da forma, expressão, motivo)."""
import re
R = [
 ('colaboradores', 'ab', 'forma', r'(?:Trabalhadores|Funcionários|Empregados|Colaboradores)$', 'o número é uma hora ou uma data colada ao título seguinte («18:08 Trabalhadores da vigilância…»)'),
 ('colaboradores', 'ab', 'antes', r'\d ?[:h] ?$', 'o número é uma hora'),
 ('colaboradores', 'a', 'depois', r'^\W{0,2}(?:públic|judicia)', 'funcionários públicos e judiciais têm nome próprio; ninguém lhes chama colaboradores públicos'),
 ('transexual', 'a', 'forma', r'(?i)^travesti', 'travesti não é sinónimo de transexual nem de transgénero'),
 ('pedofilia', 'a', 'forma', r'(?i)^pedófil', 'pedófilo é a pessoa; só o nome do crime se compara com «abuso sexual de menores»'),
 ('pedofilia', 'b', 'forma', r'(?i)^abus(?:ou|ar|ada|adas|ador|adores) ', 'só o nome, não o verbo'),
 ('pedofilia', 'b', 'forma', r'(?i)(?:filh[oa]s?|enteadas?|jovens)$', 'só menores e crianças'),
 ('crise_clima', 'b', 'forma', r'(?i)^emergência', '«declaração de emergência climática» é o nome de um ato político, não outro nome do mesmo fenómeno'),
 ('ilegais', 'b', 'forma', r'(?i)ilegal$', '«em situação ilegal» não é a forma nova'),
 ('funcpublicos', 'ab', 'antes', r'(?i)(?:sindicatos?|sindical|federação|frente comum|associação)(?: \w+){0,2} d[oea]s? $', 'nome próprio de sindicato'),
 ('deficientes', 'ab', 'antes', r'(?i)(?:associação|associações|federação|confederação|cooperativa)(?: \w+){0,2} d[oea]s? $', 'nome próprio de associação'),
 ('deficientes', 'a', 'depois', r'^ das For', 'nome próprio da Associação dos Deficientes das Forças Armadas'),
 ('deficientes', 'a', 'antes', r'(?i)(?:condições|soluções|instalações|serviços) (?:muito |bastante )?$', 'adjetivo, não pessoas'),
 ('deficientes', 'a', 'depois', r'^ (?:condições|instalações|soluções|a conduzir)', 'adjetivo, não pessoas'),
 ('indios2', 'a', 'depois', r'^ da Meia Praia', 'nome de um bairro de Lagos'),
 ('derbi', 'a', 'depois', r'^\W{0,2} ?County', 'o clube inglês Derby County'),
 ('derbi', 'a', 'antes', r'(?:Mindelense|Batuque|Cabo Verde|São Vicente|Mindelo|Amarante)[^»]{0,60}$', 'o clube Derby, de Cabo Verde'),
 ('derbi', 'a', 'depois', r'^[^«]{0,30}(?:Mindelense|Batuque|Mindelo|São Vicente)', 'o clube Derby, de Cabo Verde'),
 ('deficientes', 'ab', 'antes', r'(?i)(?:Inclusão d[aeo]s? |Dia (?:Inter)?nacional d[ao]s? |Convenção (?:\w+ ){0,6}|Reabilitação d[ae]s? )$', 'nome próprio: secretaria de Estado, convenção, dia internacional, instituto'),
 ('ilegais', 'ab', 'forma', r'(?i)^imigração', '«auxílio à imigração ilegal» é o nome de um crime na lei; só se comparam as pessoas'),
 ('incendios', 'b', 'antes', r'(?i)(?:Dispositivo Especial de Combate a(?:os)? |Gestão Integrada d[eo]s? |Sistema (?:\w+ ){0,5})$', 'nome próprio: agência, sistema ou dispositivo'),
 ('videoarbitro', 'b', 'antes', r'(?i)PRO\. ?$', 'a associação PRO.VAR'),
 # depois da segunda leitura (23/12/2026)
 ('mpox', 'a', 'forma', r'(?i)^varíola', 'o par passou a ser monkeypox e mpox'),
 ('fakenews', 'a', 'forma', r'^notícias? F', '«notícias» é o nome da secção e «Falsas» o começo do título seguinte'),
 ('neerlandes', 'ab', 'antes', r'(?i)(?:fundação|associação|instituto|câmara de comércio)(?: \w+){0,4} $', 'nome próprio de instituição'),
]
R = [(p, l, o, re.compile(x), m) for p, l, o, x, m in R]; POR = {}
for r in R: POR.setdefault(r[0], []).append(r)
def fora(par, lado, forma, t):
    rs = POR.get(par)
    if not rs: return 0
    i = t.find('«' + forma + '»'); a, d = t[:i], t[i + len(forma) + 2:]
    return int(any(lado in l and x.search({'forma': forma, 'antes': a, 'depois': d}[o]) for _, l, o, x, _ in rs))
if __name__ == '__main__':
    assert fora('colaboradores', 'a', '08 Trabalhadores', 'x 18:«08 Trabalhadores» da') and not fora('colaboradores', 'a', '300 trabalhadores', 'de «300 trabalhadores» da')
    assert fora('derbi', 'a', 'Derby', 'ao «Derby» County') and not fora('derbi', 'a', 'derby', 'ao «derby» de'); assert fora('funcpublicos', 'b', 'Trabalhadores do Estado', 'O Sindicato dos «Trabalhadores do Estado» (STE)')
    print(len(R), 'regras, testes certos')
