"""Os endereços de suas.js são os da contagem (coleta/casas.py), jornal a jornal; e as casas são as dos dados."""
import json, re, sys; from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.dont_write_bytecode = True; sys.path.insert(0, str(R.parent.parent / 'coleta')); from casas import CASAS
S = dict(re.findall(r"(\w+): '([^']+)'", re.search(r'const SITES = \{.*?\n\};', (R / 'suas.js').read_text('utf8'), re.S).group(0))); I = json.loads((R / 'dados/indice.json').read_text('utf8'))
C = {j['casa'] for p in I for j in json.loads((R / f"dados/{p['id']}.json").read_text('utf8'))['jornais']}; assert set(S) == C, set(S) ^ C
for c, s in S.items(): e = [h for h in CASAS[c][2] if '/' not in h]; assert s.split(',') == e, (c, s, e)
print(len(S), 'jornais, os mesmos endereços da contagem')
