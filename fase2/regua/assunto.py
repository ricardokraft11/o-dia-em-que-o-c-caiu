"""O assunto muda a resposta? A mesma conta, só nos trechos com certas palavras à volta (110 letras de cada lado). Saída: dados/assunto.csv"""
from base_regua import *
T = [('pedofilia','Igreja',r'\b(?:padres?|igreja|bispos?|vaticano|papa|clero|cardea\w+|sacerdotes?|diocese\w*|episcopa\w+)\b',[('2006','2010'),('2011','2014'),('2015','2018'),('2019','2021'),('2022','2024')]),
     ('pedofilia','sem Igreja',r'^(?!.*\b(?:padres?|igreja|bispos?|vaticano|papa|clero|cardea\w+|sacerdotes?|diocese\w*|episcopa\w+)\b)',[('2006','2010'),('2011','2014'),('2015','2018'),('2019','2021'),('2022','2024')]),
     ('colaboradores','despedir, dispensar, greve',r'\b(?:desped\w+|dispens\w+|greves?|rescis\w+|rescind\w+|lay-?off|corta\w*|elimina\w*)\b',[('2006','2015'),('2016','2024')]),
     ('colaboradores','contratar, recrutar',r'\b(?:contrat(?:a|ar|ou|am|aram|ação|ações)|recrut\w+|admit(?:e|iu|ir)|reforça\w*)\b',[('2006','2015'),('2016','2024')]),
     ('daesh','França, Paris',r'\b(?:paris|frança|franc\w+|bataclan)\b',[('2014','2014'),('2015','2015'),('2016','2017')]),
     ('ilegais','Portugal',r'\b(?:SEF|GNR|PSP|portugal|lisboa|algarve|alentejo)\b',[('2006','2012'),('2013','2018'),('2019','2024')]),
     ('deficientes','apoios e dinheiro',r'\b(?:IRS|apoios?|subsídios?|pens(?:ão|ões)|isenç\w+|milhões|verbas?)\b',[('2006','2013'),('2014','2018'),('2019','2024')])]
L = []
for p, nome, rx, per in T:
    R = C.execute(f"SELECT substr(ts1,1,4),lado,trecho FROM t WHERE par=? AND conta=1 AND lado<>'c' AND casa IN ({IMP})", (p,)).fetchall(); rx = re.compile(rx, re.I | re.S)
    for a, b in per:
        k = [l for y, l, t in R if a <= y <= b and rx.search(t)]; n = len(k); q = k.count('b'); w = wilson(q, n)
        L.append(dict(par=p, assunto=nome, periodo=f'{a}-{b}', trechos=n, B=q, parte_B='%.3f' % (q / n if n else 0), wilson='%.3f a %.3f' % w)); print(*L[-1].values(), sep=' | ')
grava_csv('assunto.csv', L)
