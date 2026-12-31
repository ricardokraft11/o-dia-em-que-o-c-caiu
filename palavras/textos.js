/* textos.js: a frase de cada par, escrita à mão, com os números tirados de dados/indice.json na hora de mostrar.
   {a 2019} e {b 2021-2024}: quantas vezes em cada 100 trechos do período; {A 2014} e {B 2014}: quantos trechos; {n -2015}: trechos das duas até 2015.
   certo: o que o ficheiro de dados tem de confirmar para a frase poder ficar. montagem/montar.mjs para se alguma falhar. */
'use strict';
const anos = (de, ate) => Array.from({ length: ate - de + 1 }, (_, i) => de + i);
const FRASES = {
  holanda: { t: 'Em 2019, os jornais portugueses escreviam *Holanda* {a 2019} vezes em cada 100. Em 2021, {a 2021}.' },
  neerlandes: { t: 'Até 2020, *neerlandês* aparece {B -2020} vezes em {n -2020} trechos. Em 2023, são {b 2023} em cada 100.' },
  kiev: { t: '*Kyiv* só aparece em 2022. Até o fim de 2024, são {B 2022-2024} trechos em {n 2022-2024}.', certo: q => q('B', 2006, 2021) === 0 && q('B', 2022) > 0 },
  birmania: { t: 'Em 2011, um trecho em cada três dizia *Myanmar*. Em 2021, {b 2021} em cada 100.', certo: q => Math.abs(q('b', 2011) - 33) < 3 },
  deficientes: { t: 'De 2019 a 2024, os jornais escreveram *pessoas com deficiência* em {b 2019-2024} trechos de cada 100. De 2010 a 2013, em {b 2010-2013}.' },
  orgulhogay: { t: 'Em 2011 e 2012, *orgulho LGBT* aparece {B 2011-2012} vezes em {n 2011-2012} trechos. De 2020 a 2024, {B 2020-2024} em {n 2020-2024}.' },
  transexual: { t: 'De 2010 a 2016, *transexual* foi sempre a mais escrita. Em 2023, aparece em {A 2023} de {n 2023} trechos.', certo: q => anos(2010, 2016).every(y => q('A', y) > q('B', y)) },
  funcpublicos: { t: 'De 2010 a 2013, os jornais escreveram *funcionários públicos* {a 2010-2013} vezes em cada 100. De 2020 a 2024, {a 2020-2024}.' },
  ilegais: { t: 'Em 2015, o ano com mais trechos, os jornais escreveram *imigrantes ilegais* {A 2015} vezes e *imigrantes indocumentados* {B 2015}.', certo: q => anos(2006, 2026).every(y => q('n', y) <= q('n', 2015)) },
  semabrigo: { t: 'Até 2015, *situação de sem-abrigo* não aparece em nenhum dos {n -2015} trechos. De 2021 a 2024, aparece {b 2021-2024} vezes em cada 100.', certo: q => q('B', 2006, 2015) === 0 },
  colaboradores: { t: 'De 2006 a 2024, *trabalhadores* é sempre a mais escrita. Nos últimos cinco desses anos, *colaboradores* são {b 2020-2024} em cada 100.', certo: q => anos(2006, 2024).every(y => q('A', y) > q('B', y)) },
  daesh: { t: 'Em 2014, os jornais escreveram *Estado Islâmico* {A 2014} vezes e *Daesh* nenhuma. Em 2016, *Daesh* chegou a {b 2016} em cada 100.', certo: q => q('B', 2014) === 0 && anos(2015, 2024).every(y => y === 2016 || q('b', y) < q('b', 2016)) },
  pedofilia: { t: '*Abuso sexual de menores* passou à frente em 2014. Em 2023, são {b 2023} trechos em cada 100.', certo: q => anos(2006, 2013).every(y => q('A', y) > q('B', y)) && anos(2014, 2024).every(y => q('B', y) > q('A', y)) },
  mpox: { t: 'Em 2022, os jornais escreveram *monkeypox* {A 2022} vezes e *mpox*, {B 2022}. Em 2024, {A 2024} e {B 2024}.' },
  animais: { t: 'De 2016 a 2024, *animais de companhia* são {b 2016-2024} em cada 100. Nos dez anos anteriores, eram {b 2006-2015}.' },
  incendios: { t: 'Antes de 2018, *incêndios rurais* são {B -2017} em {n -2017} trechos. De 2018 a 2024, um em cada cinco.', certo: q => Math.abs(q('b', 2018, 2024) - 20) < 3 },
  crise_clima: { t: 'Até 2018, *crise climática* aparece uma vez em {n -2018} trechos. De 2019 a 2024, {b 2019-2024} em cada 100.', certo: q => q('B', 2006, 2018) === 1 },
  eutanasia: { t: 'Em 2016, os jornais escreveram *morte assistida* {b 2016} vezes em cada 100. Em 2022, {b 2022}.' },
  videoarbitro: { t: 'A sigla *VAR* não aparece em 2016. Em 2017, são {b 2017} em cada 100. Em 2019, {b 2019}.', certo: q => q('B', 2006, 2016) === 0 && q('n', 2016) > 99 },
  derbi: { t: '*Derby* aparece {A 2015} vezes em 2015 e nenhuma em 2023. Nesse ano, os jornais escreveram *dérbi* {B 2023} vezes.', certo: q => q('A', 2023) === 0 },
  penalty: { t: '*Penálti* é a mais escrita em todos os anos. De 2018 a 2024, *penalty* aparece {A 2018-2024} vezes em {n 2018-2024} trechos.', certo: q => anos(2006, 2024).every(y => q('B', y) > q('A', y)) },
  fakenews: { t: 'Em 2019, *fake news* são {b 2019} em cada 100. Em 2023, *notícias falsas* aparece {A 2023} vezes e *fake news*, {B 2023}.' },
  internet: { t: 'Até 2011, os jornais punham maiúscula em *Internet* {a -2011} vezes em cada 100. De 2018 a 2024, {a 2018-2024}.' },
};
/* se os dados mudarem e uma frase deixar de ser verdade antes de alguém a reescrever, a página diz isto */
const NEUTRA = 'De 2006 a 2024, os jornais escreveram *[A]* {A 2006-2024} vezes e *[B]*, {B 2006-2024}.';
const GRUPOS = ['lugares', 'pessoas', 'o que acontece', 'desporto', 'tecnologia'];

/* leitura dos dados: serve à página e à montagem */
const Le = (() => {
  // Um ano com menos de LIMIAR trechos vira frase, sem barra. 'ilegais' fica com 10: com 20 perderia mais de um terço dos anos (montar.mjs confere).
  const INICIO = 2006, LIMIAR = 20, BAIXA = 50, EXCECAO = { ilegais: 10 }, POUCAS = [2008, 2025, 2026], MESES = { 2008: 'janeiro a março e de outubro', 2025: 'janeiro', 2026: 'abril a setembro' },      // BAIXA: com menos do que isto no ano, ou em ano incompleto, a linha tem metade da altura. POUCAS e MESES: os três anos incompletos, e os meses de que há páginas (montar.mjs confere em dados/tabelas/paginas_por_casa_e_mes.csv)
     limiar = p => EXCECAO[p.id] || LIMIAR, mil = n => String(n).replace(/\B(?=(\d{3})+$)/g, '.'), marca = t => t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/\*([^*]+)\*/g, '<i>$1</i>');
  const conta = (p, que, de, ate = de) => { let a = 0, b = 0; for (const [y, x, z] of p.anos) if (y >= de && y <= ate) { a += x; b += z; } return { A: a, B: b, n: a + b, a: Math.round(100 * a / (a + b)), b: Math.round(100 * b / (a + b)) }[que]; };
  const vale = p => { const f = FRASES[p.id]; return !!f && (!f.certo || f.certo((q, de, ate) => conta(p, q, de, ate))); };
  const frase = p => marca((vale(p) ? FRASES[p.id].t : NEUTRA.replace('[A]', p.A).replace('[B]', p.B)).replace(/\{(\w) (\d*)(-?)(\d*)\}/g, (_, q, de, t, ate) => mil(conta(p, q, +de || INICIO, t ? +ate : +de))));
  const nome = (p, x) => p.caixa === 'alta' ? x.toLocaleUpperCase('pt') : x;
  const quantos = (n, lim) => n === 0 ? 'nenhum trecho' : n === 1 ? 'só 1 trecho' : n < lim ? `só ${n} trechos` : `${n} trechos, menos de ${lim} por ano`;
  /* uma linha por ano; os anos com poucos trechos (limiar) viram texto, e os seguidos juntam-se */
  const linhas = (p, fim) => {
    const m = new Map(p.anos.map(([y, a, b]) => [y, [a, b]])), L = [], A = nome(p, p.A), B = nome(p, p.B); let r = null; const de0 = p.desde || INICIO, lim = limiar(p);
    const fecha = () => { if (!r) return; const { de, ate, n, a, b } = r, falta = POUCAS.includes(de) && POUCAS.includes(ate) ? de === ate ? ', incompleto' : ', incompletos' : ''; L.push({ id: de, ordem: de, ate, n, a, b, texto: (de === ate ? de : de === de0 ? `Antes de ${ate + 1}` : ate === de + 1 ? `${de} e ${ate}` : `${de} a ${ate}`) + falta + ': ' + quantos(n, lim) }); r = null; };
    for (let y = de0; y <= fim; y++) { const [a, b] = m.get(y) || [0, 0], n = a + b; if (n < lim) r = { de: r ? r.de : y, ate: y, n: (r ? r.n : 0) + n, a: (r ? r.a : 0) + a, b: (r ? r.b : 0) + b }; else { fecha(); L.push({ id: y, ordem: y, rotulo: String(y), ate: y, total: mil(n), baixa: n < BAIXA || POUCAS.includes(y), a, b, A, B }); } } fecha(); return L;
  };
  /* por baixo da figura: o que é o número ao lado do ano, e o que quer dizer uma linha baixa ou um ano sem barra. Só o que esta figura tem */
  const legenda = (p, fim) => { const L = linhas(p, fim), meios = L.filter(l => l.rotulo && POUCAS.includes(l.id)).map(l => l.id); return `São ${mil(conta(p, 'n', 2000, 2100))} trechos. O número ao lado do ano diz quantos são dele.` + (L.some(l => l.baixa) ? ` Linha baixa: menos de ${BAIXA}${meios.length ? ' ou ano incompleto' : ''}.` : '') + (L.some(l => l.texto) ? ` Sem barra: menos de ${limiar(p)}.` : '') + (meios.length ? ' ' + sohaDe(meios) : ''); };
  const sohaDe = Y => Y.map((y, i) => i ? `as de ${y}, de ${MESES[y]}` : `As páginas de ${y} são quase todas de ${MESES[y]}`).join('; ') + '.';
  const instrucao = rato => `${rato ? 'Clique' : 'Toque'} numa palavra para ler os trechos daquele ano.`;
  const tabela = p => `<caption>${marca(`*${p.A}* e *${p.B}*, por ano`)}</caption><thead><tr><th scope="col">Ano</th><th scope="col">${marca(p.A)}</th><th scope="col">${marca(p.B)}</th><th scope="col">${marca(p.B)} em cada 100</th></tr></thead><tbody>` + p.anos.map(([y, a, b]) => `<tr><th scope="row">${y}</th><td>${mil(a)}</td><td>${mil(b)}</td><td>${a + b < limiar(p) ? 'poucos trechos' : Math.round(100 * b / (a + b))}</td></tr>`).join('') + '</tbody>';
  /* “A segunda junta *x* e *y*” passa a dizer de que palavra fala */
  const entram = (p, t) => t && t.replace(/A (primeira|segunda) junta ([^.]*)\./, (_, q, r) => { const X = `*${q === 'primeira' ? p.A : p.B}*`, tem = r.startsWith(X); if (tem) r = r.slice(X.length).replace(/^(, | e )/, ''); return `Em ${X} ${/,| e /.test(r) ? 'entram' : 'entra'}${tem ? ' também' : ''} ${r}.`; });
  const nota = (p, define = true) => { return [p.sentido, p.aviso, ...p.avisos.map(t => DIZPAR[t] ?? t)].filter(Boolean).map(t => entram(p, t)).map(t => `<p>${marca(t)}</p>`).join('') + (!define ? '' : `<p>Um trecho é a palavra com as três vizinhas de cada lado. Se volta a aparecer no mesmo jornal, só conta da primeira vez. As páginas são as que o Arquivo.pt guardou de jornais, rádios, televisões e sites de notícias de Portugal.</p>`); };
  const inteira = t => marca(t).replace(/\S+-\S+/g, '<b>$&</b>');      // sem-abrigo não se parte no hífen
  const lista = I => GRUPOS.map(g => { const P = I.filter(p => p.grupo === g); return P.length ? `<li><span>${g[0].toUpperCase() + g.slice(1)}</span> <div>${P.map(p => `<a href="#${p.id}" data-t="${p.A} ou ${p.B}">${inteira(p.A)} ou ${inteira(p.B)}</a>`).join(' ')}</div></li>` : ''; }).join('');
  const portas = I => `Escolha <a href="#pares">outro par</a>, veja <a href="#jornal">o seu jornal</a> nos ${I.length} ou escreva <a href="#suas">as suas palavras</a>.`;
  const fimDe = I => Math.max(...I.map(p => p.anos.at(-1)[0]));

  /* contratar e despedir: contam-se notícias (n), não trechos; parte é a de colaboradores */
  const POR = { 2: 'duas', 3: 'três', 4: 'quatro', 5: 'cinco', 6: 'seis', 7: 'sete', 8: 'oito', 9: 'nove', 10: 'dez', 20: 'vinte', 30: 'trinta', 40: 'quarenta', 50: 'cinquenta', 60: 'sessenta' };
  const umaEm = p => { const n = 1 / p; return POR[n < 10 ? Math.round(n) : Math.round(n / 10) * 10]; };
  const MES = 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split(' '), dia = d => `${+d.slice(8)} de ${MES[+d.slice(5, 7) - 1]} de ${d.slice(0, 4)}`;
  const dias = L => { const [a, b] = [...new Set(L.map(m => m.dia))].sort(); return !b ? dia(a) : a.slice(0, 7) === b.slice(0, 7) ? `${+a.slice(8)} e ${dia(b)}` : `${dia(a)} e ${dia(b)}`; };
  const fraseVerbos = V => marca(`Uma em cada ${umaEm(V[0].parte)} notícias de contratação fala de *colaboradores*. Nas de despedimento, uma em cada ${umaEm(V[1].parte)}.`);
  const junta = L => L.map(x => `*${x}*`).join(', ').replace(/, ([^,]*)$/, ' e $1');
  /* dois avisos da régua ditos de outra maneira, e um que sobe para junto das barras (montar.mjs para se o original mudar) */
  const DIZ = {
    'A primeira junta *trabalhadores*, *funcionários* e *empregados*.': '',
    'Só conta quando o verbo vem até 25 letras antes do número. Saiu o que foi negado, evitado ou só hipótese.': 'Só conta a notícia que diz quantas pessoas, como “despedir 500 trabalhadores”, com o verbo até 25 letras antes desse número. Saiu o que foi negado, evitado ou só hipótese.',
    'Este resultado não tem segunda fonte.': 'As contas dos pares foram comparadas com a busca do Arquivo.pt. Esta não: a busca não sabe quem é contratado e quem é despedido.',
  };
  const DIZPAR = {
    'O *Record* ficou em *Holanda* nos trechos lidos. Na busca do Arquivo.pt, que é outra medida, *Países Baixos* aparece em 3% a 6% das páginas dele de 2021 a 2024.': 'O *Record* ficou em *Holanda* nos trechos lidos. Na busca do Arquivo.pt, que conta páginas inteiras e não trechos, *Países Baixos* aparece em 3% a 6% das páginas dele de 2021 a 2024.',
    'A RTP fica sem veredito: as duas fontes não concordam.': 'A RTP fica sem veredito: os trechos e a busca do Arquivo.pt não concordam.',
  };
  const peVerbos = rato => marca(`Em preto, *trabalhadores*, somando *funcionários* e *empregados*. Em azul, *colaboradores*. ${rato ? 'Clique' : 'Toque'} numa palavra para ler as notícias.`);
  const notaVerbos = (V, avisos) => `<p>${marca(`São ${mil(V[0].n)} notícias com ${junta(V[0].inclui)}, e ${mil(V[1].n)} com ${junta(V[1].inclui)}.`)}</p>` + avisos.map(t => DIZ[t] ?? t).filter(Boolean).map(t => `<p>${marca(t)}</p>`).join('');
  const tabelaVerbos = V => `<caption>Notícias de contratação e de despedimento</caption><thead><tr><th scope="col">Verbo</th><th scope="col">Notícias</th><th scope="col">trabalhadores, em cada 100</th><th scope="col">colaboradores, em cada 100</th></tr></thead><tbody>` + V.map(v => `<tr><th scope="row">${v.verbo}</th><td>${mil(v.n)}</td><td>${Math.round(100 - 100 * v.parte)}</td><td>${Math.round(100 * v.parte)}</td></tr>`).join('') + '</tbody>';
  /* três casos à vista (um despedimento e duas contratações) e os outros atrás de um toque */
  const casos = L => { const d = L.filter(c => c.verbo === 'despedir'), k = L.filter(c => c.verbo !== 'despedir'), V = new Set([d[0], k[0], k.at(-1)]), n = L.length - V.size; return `<p class="resumo">${(POR[L.length] || String(L.length)).replace(/^./, c => c.toUpperCase())} notícias escolhidas por terem saído com as duas palavras, uma em cada jornal. Não mostram a proporção de cima.</p><ul>${umCaso(L.filter(c => V.has(c)))}</ul>` + (n ? `<details><summary>Ver mais ${n}</summary><ul>${umCaso(L.filter(c => !V.has(c)))}</ul></details>` : ''); };
  const umCaso = L => L.map(c => `<li><p class="quando">${dias(c.manchetes)}</p>` + c.manchetes.map(m => `<blockquote><p>${marca(m.antes)}<b class="${m.lado ? 'n' : 'a'}">${marca(m.forma)}</b>${marca(m.depois)}</p><cite><a href="https://arquivo.pt/wayback/${m.ts}/${marca(m.url).replace(/"/g, '%22')}">${marca(m.jornal)}</a></cite></blockquote>`).join('') + '</li>').join('');
  /* a leitura de uma linha: no ecrã largo as duas palavras, no estreito a que está debaixo do dedo */
  const leitura = (p, l, lado, larga) => { if (lado == null) return marca(`${l.ate === l.id ? l.id : `${l.id} a ${l.ate}`}: *${p.A}* em ${mil(l.a)}${larga ? ` de ${mil(l.n)} trechos` : ''}, *${p.B}* em ${mil(l.b)}`); const n = l.a + l.b, A = `*${p.A}* em ${mil(l.a)}`, B = `*${p.B}* em ${mil(l.b)}`, de = ` de ${mil(n)} trechos`; return marca(`${l.id}: ` + (larga ? `${A}${de}, ${B}` : (lado ? B : A) + de)); };
  const resumo = (p, fim) => { const n = p.anos.reduce((s, x) => s + x[1] + x[2], 0); return `${mil(n)} trechos, de ${p.desde || INICIO} a ${fim}`; };
  const leituraVerbo = (v, lado) => lado == null ? `${mil(v.n)} notícias` : marca(`*${lado ? v.B : v.A}*: ${Math.round(100 * (lado ? v.parte : 1 - v.parte))} em cada 100`);
  /* as réguas: um traço por trecho */
  const plural = (n, u, v) => n === 1 ? `1 ${u}` : `${mil(n)} ${v}`, TROCA = ['datado', 'intervalo', 'trocou'], trocou = v => TROCA.includes(v.tipo), DIA0 = Date.UTC(2006, 0, 1), diaDe = d => { const t = new Date(DIA0 + d * 864e5); return `${t.getUTCDate()} de ${MES[t.getUTCMonth()]} de ${t.getUTCFullYear()}`; };
  const tituloReguas = p => marca(`*${p.A}* ou *${p.B}*, jornal a jornal`);
  const chave = p => `<span class="a">${marca(p.A)}, para cima</span> <span class="n">${marca(p.B)}, para baixo</span>`;
  /* na coluna, só a data vai em negrito; quem trocou sem data fica com uma palavra, e a razão diz-se uma vez, debaixo da legenda */
  const semData = v => /, sem data que se possa dizer$/.test(v.texto), veredito = v => !v ? 'nenhum trecho' : v.tipo === 'datado' || v.tipo === 'intervalo' ? `<b>${marca(v.texto)}</b>` : marca(v.texto.replace(/, sem data que se possa dizer$/, '').replace(/^as duas fontes não concordam$/, 'os trechos e a busca não concordam'));
  const temData = v => v && (v.tipo === 'datado' || v.tipo === 'intervalo');
  const notaDatas = J => { const sem = J.some(j => j.veredito && semData(j.veredito)), com = J.some(j => temData(j.veredito)); return (sem && com ? 'A data só aparece onde os trechos bastam para <b>dizê-la</b>, contando os de uma segunda coleta, que não estão nos traços. ' : sem ? 'A data só aparece onde os trechos bastam para <b>dizê-la</b>. ' : com ? 'As datas contam também com trechos de uma segunda coleta, que não estão nos traços. ' : '') + (J.some(j => j.veredito && j.veredito.tipo === 'pouco') ? 'Onde há poucos trechos, não se sabe se o jornal deixou de escrever estas palavras ou se o arquivo guardou menos páginas dele.' : ''); };
  /* na linha de uma régua, só o que o título do grupo ainda não disse; o veredito inteiro fica para quem ouve a página */
  const naLinha = (v, g) => { const t = v ? v.texto : '', so = `<span class="so">${veredito(v)}</span>`, curto = { troca: t.startsWith('trocou') ? 'sem data' : null, duas: t.startsWith('usa mais ') ? marca(t.slice(4).replace(/, sem data.*/, '')) : '', ja: '', ficou: t.startsWith('ficou em ') ? '' : null, pouco: t.startsWith('poucos trechos') ? t.slice(15) : null }[g]; return curto == null ? veredito(v) : so + (curto && `<span aria-hidden="true">${curto}</span>`); };
  const toque = rato => `${rato ? 'Clique' : 'Toque'} num traço para ler o trecho.`;
  const quantosTrocaram = (J, rato) => { const n = J.filter(j => j.a + j.b >= LIMIAR).length, k = J.filter(j => trocou(j.veredito)).length; return `Cada traço é um trecho, no dia em que a página foi guardada. ${toque(rato)} Dos ${n} jornais com ${LIMIAR} trechos ou mais, ${k === 0 ? 'nenhum trocou' : k === 1 ? '1 trocou' : `${k} trocaram`}.`; };
  const resumoJornal = L => { const k = L.filter(l => l.veredito && trocou(l.veredito)).length, f = L.filter(l => l.veredito && l.veredito.tipo === 'nao').length; return !k && !f ? `Em nenhum dos ${L.length} pares há trechos que cheguem para dizer se trocou.` : (k ? `Trocou de palavra em ${k} dos ${L.length} pares` + (f ? ` e não trocou em ${f}` : '') : `Não trocou de palavra em ${f} dos ${L.length} pares`) + '.' + (k + f < L.length ? ' Nos outros, usa as duas ou há poucos trechos.' : ''); };
  /* os jornais de um par, e os pares de um jornal, por grupos: trocou, usa as duas, não se pode dizer, já escrevia a segunda, ficou na primeira, poucos trechos. Os fechados abrem com um toque */
  const GRUPO = ['troca', 'duas', 'incerto', 'ja', 'ficou', 'pouco'], grupoDe = v => !v || v.tipo === 'pouco' ? 'pouco' : trocou(v) ? 'troca' : v.tipo === 'misto' ? (/^usa (as duas|mais )/.test(v.texto) ? 'duas' : 'incerto') : v.lado ? 'ja' : 'ficou';
  const junto = (L, titulo, fechados) => GRUPO.map(g => { const M = L.filter(l => grupoDe(l.veredito) === g); return M.length && { g, titulo: marca(titulo[g](M.length)), fechado: fechados.includes(g), linhas: M }; }).filter(Boolean);
  const gruposPar = (L, p) => { const j = (n, um, v) => n === 1 ? `1 jornal ${um}` : `${n} jornais ${v}`; return junto(L, { troca: n => j(n, 'trocou', 'trocaram'), duas: n => j(n, 'usa as duas', 'usam as duas'), incerto: n => `Em ${n === 1 ? '1 jornal' : `${n} jornais`} não se pode dizer se houve troca`, ja: n => j(n, `já escrevia *${p.B}*`, `já escreviam *${p.B}*`), ficou: n => j(n, `ficou em *${p.A}*`, `ficaram em *${p.A}*`), pouco: n => `Em ${n === 1 ? '1 jornal' : `${n} jornais`} faltam trechos para dizer se houve troca` }, ['ja', 'ficou', 'pouco']); };
  const gruposJornal = L => { const e = n => n === 1 ? '1 par' : `${n} pares`, q = l => l.veredito.de || ''; return junto([...L].sort((x, y) => x.veredito && y.veredito && trocou(x.veredito) && trocou(y.veredito) ? (q(x) < q(y) ? -1 : q(x) > q(y) ? 1 : 0) : 0), { troca: n => `Trocou em ${e(n)}`, duas: n => `Usa as duas em ${e(n)}`, incerto: n => `Não se pode dizer em ${e(n)}`, ja: n => `Já escrevia a segunda em ${e(n)}`, ficou: n => `Ficou na primeira em ${e(n)}`, pouco: n => `Faltam trechos para dizer em ${e(n)}` }, ['pouco']); };
  const metodo = I => `<h3>O que é um trecho</h3><div><p>A palavra com as três vizinhas de cada lado. Vale o dia em que aparece pela primeira vez num jornal; se o mesmo jornal o repete, não conta de novo. São ${mil(I.reduce((s, p) => s + conta(p, 'n', 2000, 2100), 0))} trechos, de páginas guardadas entre ${INICIO} e ${fimDe(I)}.</p><p>Menus, etiquetas e comentários de leitores não contam. Quando as duas palavras vêm juntas, o trecho também não conta: quem escreve as duas está explicando uma delas.</p></div>`;
  return { BAIXA, POUCAS, MESES, DIZ, DIZPAR, sohaDe, naLinha, toque, legenda, instrucao, portas, peVerbos, temData, gruposPar, gruposJornal, veredito, notaDatas, plural, trocou, diaDe, tituloReguas, chave, quantosTrocaram, resumoJornal, metodo, vale, MES, dia, INICIO, LIMIAR, EXCECAO, limiar, leitura, resumo, leituraVerbo, mil, marca, conta, frase, linhas, tabela, nota, lista, fimDe, fraseVerbos, notaVerbos, tabelaVerbos, casos };
})();
