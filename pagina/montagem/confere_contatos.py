"""Exemplos inventados para contatos.py: o que se troca, o que não se troca, o que faz parar e a posição da palavra. python3 confere_contatos.py"""
import json, contatos as c
TROCA = {'Contactos: Telef: 231.000.111 Email: atividades@exemplo.pt 0': 'Contactos: Telef: […] Email: atividades[…] 0', '[[atividades]]@exemplo.pt': '[[atividades]][…]', 'ler tp.olpmexe@avlis.ana"': 'ler […]"', 'Fale com ana.silva@exemplo.pt. Leia': 'Fale com […]. Leia',
 'a tp.olpmexe@ana Activar': 'a […] Activar', 'Ligue 910000111 e entre': 'Ligue […] e entre', 'Telefone geral: 21 000 11 22 Ana': 'Telefone geral: […] Ana', 'ligue 707 000 111.': 'ligue […].', '(+351) 912 000 111': '[…]', 'Tel.: +351 21 000 11 22': 'Tel.: […]', 'fax 239-000111': 'fax […]', 'Fax:210000111, e': 'Fax:[…], e'}
FICA = ['pessoa coletiva 502 000 111,', 'coletiva 502000111 Sede', 'mail_author=geral@exemplo.pt","x', 'SIC@Festivais @iol.pt n@ x @PublicoP3', '15:45 +351:', 'telemóvel 14:13 - 03 de Novembro de 2013', 'foto 27-10-2008 12:33', 'contacto do Governo 05-03-21 16:04', 'noticia/telemovel-1833564', 'id=912000111&x', '["20171127064803","x"]']
PARA = ['número 910000111 x', 'Ana Silva 760 00 11 22 Rui']
for a, b in TROCA.items(): assert c.limpa(a) == b and not c.acha(b) and c.acha(a), (a, c.limpa(a), c.acha(a))
for a in FICA: assert c.limpa(a) == a and not c.acha(a), (a, c.limpa(a), c.acha(a))
for a in PARA: assert c.limpa(a) == a and c.acha(a), a
for t, w in (('de 2). Contactos: Telef: 231.000.111 Email: atividades@exemplo.pt 0 Com', 'atividades'), ('às 18h. geral@exemplo.pt Correio electrónico: a@exemplo.pt e "fim"', 'electrónico'), ('Projeto de ana@exemplo.pt', 'Projeto')):
    for d in ([['x', t, t.index(w), len(w), 'u']], {'trecho': t, 'pos': t.index(w), 'tam': len(w)}):
        n = json.loads(c.limpa(json.dumps(d, ensure_ascii=False, separators=(',', ':')), True)); x, p, k = n[0][1:4] if isinstance(n, list) else n.values(); assert x[p:p + k] == w and x == c.limpa(t), n
print(len(TROCA) + len(FICA) + len(PARA) + 6, 'exemplos certos')
