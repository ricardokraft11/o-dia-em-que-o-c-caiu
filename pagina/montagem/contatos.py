"""Os trechos dos jornais trazem e-mails e telefones de outras pessoas. Não os republicamos: na exportação, cada um passa a […]. Os originais não mudam.
limpa(texto) troca; acha(texto) diz o que sobrou. publicar.py e repositorio.py usam as duas e param se sobrar algum.
E-mail: também os escritos ao contrário, como o Público os põe na página (tp.…@…). Se a palavra medida faz parte do endereço, fica a palavra e sai o resto.
Telefone: nove algarismos começados por 2, 3, 7, 8 ou 9, num dos agrupamentos usados em Portugal. Só se troca depois de uma palavra de contacto (Telef, Ligue, fax…) ou do indicativo +351. Sem isso, acha() acusa e o programa para, para alguém ver o que é.
Número de pessoa coletiva começa por 5 e não é telefone. Números dentro de um endereço de página também não.
Fica um só endereço: o que faz parte da ligação para uma página arquivada (mail_author=, e-mail geral da redação do Negócios). Sem ele a ligação deixava de abrir."""
import json, re
SINAL = '[…]'
EMAIL = re.compile(r'(?<![\w.+%-])(?<!mail_author=)(?:(?P<fica>atividades)(?=@)|[\w.+%-]+)@[\w-]+(?:\.[\w-]+)+|(?<=\]\])@[\w-]+(?:\.[\w-]+)+|(?<![\w.+%-])\w{2,4}\.[\w.-]+@[\w+-]+(?:\.[\w+-]+)*')
NOVE = r'(?:[23789]\d{2}([ .-]?)\d{3}\%d\d{3}|[23789]\d[ .-]\d{3}[ .-]\d{2}[ .-]\d{2}|2\d[ -]\d{7}|[23789]\d{2}[ .-]\d{2}[ .-]\d{2}[ .-]\d{2}|[23789]\d{2}[ .-]\d{6})(?![\w/=&%%-]| ?\d)'; PAIS = r'\(?(?:\+|\b00)351\)?[ .-]?'
FONE = re.compile(r'(?P<antes>\b(?:tele?f\w*|tel|tlf|tlm|telem[oó]ve(?:l|is)|fax|ligue|ligar|whatsapp|contact\w*|contato\w*)\b[^\d"\n]{0,25}?|(?=\(?(?:\+|\b00)351))(?:' + PAIS + ')?' + NOVE % 2, re.I)
FORMA = re.compile(r'(?<![\w/=&%.,:-])(?<!\d )' + NOVE % 1 + '|' + PAIS + r'\d')
def _limpa(s): return FONE.sub(lambda m: m['antes'] + SINAL, EMAIL.sub(lambda m: (m['fica'] or '') + SINAL, s))
def _anda(s, pos):      # quanto anda a palavra que está em pos: só contam as trocas feitas antes dela
    return sum(len(SINAL) - len(m[0]) + len(m[q] or '') for q, r in (('fica', EMAIL), ('antes', FONE)) for m in r.finditer(s) if m.end() <= pos)
COM_POS = re.compile(r'("(?:[^"\\\n]|\\.)*")(,"pos":|,)(\d+)(?=(?:,"tam":|,)(\d+))')
def limpa(s, dados=False):
    """dados=True nos .json e .js: ali o trecho vem seguido da posição e do tamanho da palavra, e a posição anda com a troca."""
    def um(m):
        t = json.loads(m[1]); n = _limpa(t)
        if n == t: return m[0]
        p, k = int(m[3]), int(m[4]); q = p + _anda(t, p); assert t[p:p + k] == n[q:q + k] and k, (t, p, k, n, q); return f'{_limpa(m[1])}{m[2]}{q}'
    return _limpa(COM_POS.sub(um, s) if dados else s)
def acha(s): return [s[max(0, m.start() - 40):m.end() + 25] for q in (EMAIL, FONE, FORMA) for m in q.finditer(s)]
