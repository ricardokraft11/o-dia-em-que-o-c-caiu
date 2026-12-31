/* suas.js: duas palavras quaisquer, um jornal, dois pedidos ao Arquivo.pt feitos pelo navegador de quem lê.
   É outra medida (páginas guardadas que têm a palavra), por isso a figura vem só em contorno.
   Regras: um pedido de cada vez, 2 segundos entre pedidos, respostas guardadas neste navegador, paragem num 403 ou 429. */
'use strict';
const SITES = {      // os endereços de cada jornal, os mesmos da contagem (coleta/casas.py; montagem/confere_sites.py confere)
  abola: 'abola.pt', aeiou: 'iol.pt,diario.iol.pt', cm: 'cmjornal.pt,cmjornal.xl.pt,correiomanha.pt,correiodamanha.pt,correiomanha.xl.pt,cm-jornal.pt', dinheirovivo: 'dinheirovivo.pt', dn: 'dn.pt,dn.sapo.pt',
  economico: 'economico.pt,economico.sapo.pt,diarioeconomico.com,diarioeconomico.sapo.pt,de.iol.pt,semanarioeconomico.com', expresso: 'expresso.pt,aeiou.expresso.pt,expresso.sapo.pt,online.expresso.pt,expresso.clix.pt', i: 'ionline.pt,ionline.sapo.pt,inevitavel.pt',
  jeconomico: 'jornaleconomico.sapo.pt,jornaleconomico.pt,oje.pt,leitor.jornaleconomico.pt', jn: 'jn.pt,jn.sapo.pt', lusa: 'lusa.pt', negocios: 'jornaldenegocios.pt,negocios.pt,jornaldenegocios.xl.pt,canaldenegocios.pt', nm: 'noticiasaominuto.com', observador: 'observador.pt',
  ojogo: 'ojogo.pt,ojogo.sapo.pt', p3: 'p3.publico.pt', publico: 'publico.pt,publico.clix.pt,jornal.publico.pt,ultimahora.publico.pt,ultimahora.publico.clix.pt', record: 'record.pt,record.xl.pt', rr: 'rr.pt,rr.sapo.pt', rtp: 'rtp.pt,www1.rtp.pt,ww1.rtp.pt,tv1.rtp.pt,tv.rtp.pt,ww2.rtp.pt',
  sabado: 'sabado.pt,sabado.xl.pt', sapo: 'noticias.sapo.pt,sapo.pt,24.sapo.pt', sicn: 'sicnoticias.pt,sicnoticias.sapo.pt,sic.sapo.pt,sic.aeiou.pt,sicnoticias.clix.pt', sol: 'sol.pt,sol.sapo.pt,sol.iol.pt', tsf: 'tsf.pt,tsf.sapo.pt', tvi: 'tvi24.iol.pt,tvi.iol.pt,tviplayer.iol.pt,tvi24.pt,portugaldiario.iol.pt,cnnportugal.iol.pt', visao: 'visao.pt,visao.sapo.pt,aeiou.visao.pt,visaoonline.clix.pt,visaoonline.pt,visao.clix.pt',
};

/* ---- os pedidos ---- */
const Arquivo = (() => {
  const PAUSA = 2000, DIA = 864e5, mem = new Map(), le = k => { try { return JSON.parse(localStorage.getItem('palavras:' + k)); } catch { return null; } }, poe = (k, v) => { try { localStorage.setItem('palavras:' + k, JSON.stringify(v)); } catch { /* sem espaço ou sem licença: fica só na memória */ } };
  let cauda = Promise.resolve(), feitos = 0; const chave = (casa, w) => casa + ':' + w.toLocaleLowerCase('pt'), espera = ms => new Promise(r => setTimeout(r, ms));
  const guardada = (casa, w) => { const k = chave(casa, w); if (!mem.has(k)) { const v = le(k); if (v) mem.set(k, v); } return mem.get(k); };
  /* três excertos, espalhados no tempo, em que a palavra se vê */
  const excertos = L => {
    const X = [], vistos = new Set(), nu = h => { const t = document.createElement('template'); t.innerHTML = h.replace(/<span class="ellipsis">.*?<\/span>/g, ' '); return t.content.textContent.replace(/\s+/g, ' '); };      // molde: nada corre nem se carrega, e os espaços das pontas ficam
    for (const i of L) {
      const s = i.snippet || '', a = s.indexOf('<em>'), z = s.indexOf('</em>', a); if (a < 0) continue;
      let antes = nu(s.slice(0, a)), depois = nu(s.slice(z + 5)); const forma = nu(s.slice(a + 4, z)); if (antes.length > 70) antes = antes.slice(-70).replace(/^\S*\s/, ''); if (depois.length > 70) depois = depois.slice(0, 70).replace(/\s\S*$/, ''); const k = (antes + depois).slice(0, 60);
      if (/\ufffd/.test(antes + depois) || vistos.has(k) || !/^\d{14}$/.test(i.tstamp) || +i.tstamp.slice(0, 4) < Le.INICIO || !/^https?:\/\//.test(i.originalURL)) continue; vistos.add(k); X.push([i.tstamp, i.originalURL, antes, forma, depois]);
    }
    X.sort((a, b) => a[0] < b[0] ? -1 : 1); return X.length <= 3 ? X : [X[0], X[X.length >> 1], X.at(-1)];
  };
  const pede = async (casa, w) => {
    const g = guardada(casa, w); if (g) return g; const p = le('parado'); if (p && Date.now() - p < DIA) throw 'parado'; const falta = PAUSA - (Date.now() - (le('ultimo') || 0)); if (falta > 0) await espera(Math.min(falta, PAUSA));
    const u = 'https://arquivo.pt/textsearch?' + new URLSearchParams({ q: `"${w}"`, siteSearch: SITES[casa], maxItems: 50, timeline: 'true', fields: 'title,originalURL,tstamp,snippet', snippetMaxLength: 300, dedupField: 'url', dedupValue: 1 }), c = new AbortController(), t = setTimeout(() => c.abort(), 25000);
    let r; try { feitos++; r = await fetch(u, { credentials: 'omit', referrerPolicy: 'no-referrer', signal: c.signal }); if (r.status === 403 || r.status === 429) { poe('parado', Date.now()); throw 'parado'; } if (!r.ok) throw 'falhou'; const j = await r.json(), v = { n: j.estimated_nr_results, anos: Object.fromEntries(Object.entries(j.timeline.counts).filter(x => x[1])), ex: excertos(j.response_items || []) }; mem.set(chave(casa, w), v); poe(chave(casa, w), v); return v; } catch (e) { throw e === 'parado' ? e : 'falhou'; } finally { clearTimeout(t); poe('ultimo', Date.now()); }
  };
  /* um de cada vez, também entre separadores do mesmo navegador */
  return { guardada, get feitos() { return feitos; }, pede: (casa, w) => guardada(casa, w) ? Promise.resolve(guardada(casa, w)) : cauda = cauda.catch(() => {}).then(() => navigator.locks ? navigator.locks.request('arquivo.pt', () => pede(casa, w)) : pede(casa, w)) };
})();

/* ---- o que a busca não separa ---- */
const Recusa = (() => {
  const VAZIAS = new Set('a o e as os da de do das dos em na no nas nos um uma com por para sem ao à'.split(' ')), baixa = t => t.toLocaleLowerCase('pt').replace(/[-.'’]/g, ' ').replace(/\s+/g, ' ').trim(), cheias = t => t.split(' ').filter(p => !VAZIAS.has(p)).join(' '), nova = t => t.replace(/[cp](?=[cçt])/g, '');
  return {
    limpa: t => t.normalize('NFC').replace(/["“”«»*<>]/g, '').replace(/\s+/g, ' ').trim(),
    porque(A, B) {
      if (!A || !B) return 'Faltam as duas palavras.'; for (const t of [A, B]) { if (!/^[\p{L}\p{N}][\p{L}\p{N} .'’-]*$/u.test(t)) return `Em *${t}* há um sinal que a busca não lê. Use letras e números.`; if (t.length > 40) return 'A busca pede palavras ou expressões curtas, até 40 letras.'; if (!cheias(baixa(t))) return `A busca ignora palavras como *${t}*.`; }
      const a = baixa(A), b = baixa(B); if (a === b) return A === B ? 'São a mesma palavra.' : `A busca não separa *${A}* de *${B}*: não vê maiúsculas nem hífens.`; if (cheias(a) === cheias(b)) return `A busca não separa *${A}* de *${B}*: ignora palavras como *de* e *sem*.`;
      if (nova(a) === nova(b)) return 'acordo'; const x = ` ${cheias(a)} `, y = ` ${cheias(b)} `; if (x.includes(y) || y.includes(x)) { const [m, g] = x.includes(y) ? [B, A] : [A, B]; return `Toda página que tem *${g}* também tem *${m}*. A busca não as separa.`; } return '';
    },
  };
})();

const Suas = (sec, { primeira, fim }) => {
  const $ = s => sec.querySelector(s), form = $('form'), [ca, cb] = form.querySelectorAll('input'), jornal = form.querySelector('select'), aviso = $('.aviso'), res = $('.resposta'), quadro = $('.anos-suas'), lido = $('.lido'), ex = $('.excertos'), outros = $('.outros'), botao = outros.querySelector('button'), estreito = () => innerWidth < 760, LIM = 20, POUCO = 200;
  /* a mesma palavra, cheia e em contorno: o que muda é a medida */
  sec.querySelectorAll('.exemplo canvas').forEach((c, i) => { const f = Figura(c, { contorno: i ? (estreito() ? .8 : 1) : 0 }), larg = estreito() ? 112 : 170, h = estreito() ? 32 : 44; f.mostra([{ id: 1, ordem: 1, rotulo: '', a: 1, b: 0, A: 'HOLANDA', B: '' }], { larg, alt: h, teto: h }); });
  const fig = Figura(quadro.firstElementChild, { rotulo: estreito() ? 36 : 54, alturaTexto: estreito() ? 20 : 26, contorno: estreito() ? .8 : 1 }), figO = Figura(outros.querySelector('canvas'), { rotulo: estreito() ? 112 : 160, alturaTexto: estreito() ? 24 : 30, contorno: estreito() ? .7 : .9 });
  const alto = t => t.toLocaleUpperCase('pt'), nomes = new Map([...jornal.options].map(o => [o.value, o.text])), nomeDe = c => nomes.get(c), pag = (n, u = 'página') => Le.plural(n, u, u + 's'); let vez = 0, A = '', B = '', casa = '', L = [], corre = false;
  /* a palavra cabe sempre no campo */
  const cabe = c => { c.style.fontSize = ''; if (c.scrollWidth > c.clientWidth) c.style.fontSize = Math.floor(parseFloat(getComputedStyle(c).fontSize) * c.clientWidth / c.scrollWidth * .98) + 'px'; }; [ca, cb].forEach(c => c.addEventListener('input', () => { cabe(c); aviso.textContent = ''; })); addEventListener('resize', () => [ca, cb].forEach(cabe));
  /* a figura desenha só as letras que tem: as outras perdem o acento */
  const letras = t => [...alto(t)].map(c => c === ' ' || LETRAS.l[c] ? c : (c.normalize('NFD')[0])).filter(c => c === ' ' || LETRAS.l[c]).join('');
  const soma = v => Object.entries(v.anos).reduce((s, [y, n]) => s + (+y >= Le.INICIO ? n : 0), 0), diz = (t, cl = '') => { aviso.innerHTML = Le.marca(t); aviso.className = 'aviso ' + cl; };
  const tamanho = () => ({ larg: quadro.clientWidth, alt: quadro.clientHeight, teto: 90 });
  const linhas = (a, b) => { const M = []; let r = null; const fecha = () => { if (r) M.push({ id: r.de, ordem: r.de, texto: `${r.de === r.ate ? r.de : `${r.de} a ${r.ate}`}: ${r.n ? 'só ' + pag(r.n) : 'nenhuma página'}` }); r = null; }; for (let y = Le.INICIO; y <= fim; y++) { const x = a.anos[y] || 0, z = b.anos[y] || 0; if (x + z < LIM) r = { de: r ? r.de : y, ate: y, n: (r ? r.n : 0) + x + z }; else { fecha(); M.push({ id: y, ordem: y, rotulo: String(y), a: x, b: z, A: letras(A), B: letras(B) }); } } fecha(); return M; };
  const excerto = (w, v, lado) => `<div><h3>${Le.marca(w)}</h3>${v.ex.length ? '<ul>' + v.ex.map(e => `<li><p>${Le.marca(e[2])}<b class="${lado ? 'n' : 'a'}">${Le.marca(e[3])}</b>${Le.marca(e[4])}</p><a rel="noreferrer" href="https://arquivo.pt/wayback/${e[0]}/${Le.marca(e[1].replace(/\*/g, '%2A')).replace(/"/g, '%22')}">${Le.dia(`${e[0].slice(0, 4)}-${e[0].slice(4, 6)}-${e[0].slice(6, 8)}`)}, no Arquivo.pt</a></li>`).join('') + '</ul>' : '<p>A busca não encontrou nenhuma página.</p>'}</div>`;
  const falha = e => e === 'parado' ? 'O Arquivo.pt pediu para parar. Esta página só volta a perguntar amanhã.' : navigator.onLine === false ? 'O navegador está sem internet.' : 'O Arquivo.pt não respondeu.';
  /* o botão desaparece quando se toca nele: o foco fica na frase que o substitui */
  const erro = e => { diz(falha(e)); if (e === 'parado') return; const b = document.createElement('button'); b.type = 'button'; b.textContent = 'Tentar de novo'; b.addEventListener('click', () => { aviso.tabIndex = -1; aviso.focus({ preventScroll: true }); pergunta(); }); aviso.append(' ', b); };
  /* enquanto pergunta: por que palavra, quantos pedidos são, e um sinal se demorar */
  let lento = 0; const espera = async (c, w, i, n) => { const t = `Perguntando ao Arquivo.pt por *${w}*` + (n > 1 ? `: pedido ${i} de ${n}.` : '.'); diz(t, 'espera'); clearTimeout(lento); const eu = vez; lento = setTimeout(() => { if (eu === vez) diz(t + ' Está demorando. A página espera até 25 segundos.', 'espera'); }, 8000); try { return await Arquivo.pede(c, w); } finally { clearTimeout(lento); } };
  const pergunta = async () => {
    const a = Recusa.limpa(ca.value), b = Recusa.limpa(cb.value), p = Recusa.porque(a, b); corre = false; if (p) { diz(p === 'acordo' ? `A busca lê *${a}* e *${b}* como a mesma palavra: junta a grafia de antes do Acordo e a de depois.` : p); if (p === 'acordo') aviso.insertAdjacentHTML('beforeend', ` Para ver essa letra cair, há <a href="${primeira}">outra página</a>.`); return; }
    const eu = ++vez; [A, B, casa] = [a, b, jornal.value]; const quer = !Arquivo.guardada(casa, A) || !Arquivo.guardada(casa, B); res.hidden = false; quadro.hidden = false; ex.innerHTML = ''; outros.hidden = true; lido.innerHTML = '&nbsp;'; L = [];
    if (quer) { diz('Perguntando ao Arquivo.pt', 'espera'); fig.mostra(Array.from({ length: fim - Le.INICIO + 1 }, (_, i) => ({ id: 'v' + i, ordem: i, rotulo: String(Le.INICIO + i), vazia: true })), tamanho()); }
    const topo = quer ? aviso : res; if (topo.getBoundingClientRect().top > innerHeight * .4) topo.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' });      // a resposta aparece abaixo dos campos: quem perguntou vai até ela
    let x, y; const n1 = !Arquivo.guardada(casa, A), n2 = !Arquivo.guardada(casa, B); try { x = n1 ? await espera(casa, A, 1, 1 + n2) : Arquivo.guardada(casa, A); if (eu !== vez) return; y = n2 ? await espera(casa, B, 1 + n1, 1 + n1) : Arquivo.guardada(casa, B); if (eu !== vez) return; } catch (e) { if (eu === vez) { erro(e); res.hidden = true; } return; }
    const n = soma(x), m = soma(y), t = n + m; quadro.hidden = t < POUCO; ex.innerHTML = excerto(A, x, 0) + excerto(B, y, 1);
    if (t < POUCO) { diz(`${nomeDe(casa)}: há poucas páginas com estas palavras, ${Le.mil(n)} com *${A}* e ${Le.mil(m)} com *${B}*. Com tão pouco, a figura não diria nada certo.`); }
    else { aviso.textContent = ''; L = linhas(x, y); fig.mostra(L, { ...tamanho(), como: 'entrada' }); lido.innerHTML = Le.marca(resumo()); $('.so table').innerHTML = `<caption>${Le.marca(`Páginas guardadas com *${A}* e com *${B}*, por ano, ${nomeDe(casa)}`)}</caption><tr><th scope="col">Ano</th><th scope="col">${Le.marca(A)}</th><th scope="col">${Le.marca(B)}</th></tr>` + Array.from({ length: fim - Le.INICIO + 1 }, (_, i) => Le.INICIO + i).map(k => `<tr><th scope="row">${k}</th><td>${Le.mil(x.anos[k] || 0)}</td><td>${Le.mil(y.anos[k] || 0)}</td></tr>`).join(''); }
    preparaOutros();
  };
  const resumo = () => { const s = l => L.reduce((t, x) => t + (x[l] || 0), 0); return `${nomeDe(casa)}: *${A}* em ${pag(s('a'))}, *${B}* em ${Le.mil(s('b'))}`; };
  const aponta = (alvo, f, mostra) => { const em = e => { const r = alvo.getBoundingClientRect(), m = f.em(e.clientX - r.left, e.clientY - r.top, e.pointerType === 'mouse' ? 4 : 34); f.le(m && m.linha.id); return m; }; alvo.addEventListener('pointermove', e => { if (e.pointerType === 'mouse') mostra(em(e)); }); alvo.addEventListener('pointerleave', () => { f.le(null); mostra(null); }); alvo.addEventListener('click', e => mostra(em(e), true)); };
  aponta(quadro.firstElementChild, fig, m => { lido.innerHTML = Le.marca(m ? `${m.linha.id}: ` + (estreito() ? `*${m.lado ? B : A}* em ${Le.mil(m.lado ? m.linha.b : m.linha.a)} de ${pag(m.linha.a + m.linha.b)}` : `*${A}* em ${Le.mil(m.linha.a)} de ${pag(m.linha.a + m.linha.b)}, *${B}* em ${Le.mil(m.linha.b)}`) : L.length ? resumo() : ''); });

  /* os outros jornais, um a um, e pode parar */
  const casas = [...nomes.keys()], faltam = () => casas.reduce((s, c) => s + !Arquivo.guardada(c, A) + !Arquivo.guardada(c, B), 0), linhaO = c => { const x = Arquivo.guardada(c, A), y = Arquivo.guardada(c, B), base = { id: c, ordem: casas.indexOf(c) }; if (!x || !y) return { ...base, rotulo: nomeDe(c), vazia: true }; const a = soma(x), b = soma(y); return a + b < LIM ? { ...base, texto: `${nomeDe(c)}: ${a + b ? 'só ' + pag(a + b) : 'nenhuma página'}` } : { ...base, rotulo: nomeDe(c), a, b, A: letras(A), B: letras(B) }; };
  const pintaOutros = () => { const q = outros.querySelector('.quadro-outros'); q.hidden = false; figO.mostra(casas.map(linhaO), { larg: q.clientWidth, alt: 1e9, teto: estreito() ? 34 : 46 }); outros.querySelector('.so table').innerHTML = `<tr><th scope="col">Jornal</th><th scope="col">${Le.marca(A)}</th><th scope="col">${Le.marca(B)}</th></tr>` + casas.map(linhaO).filter(l => !l.vazia).map(l => l.texto ? `<tr><th scope="row" colspan="3">${l.texto}</th></tr>` : `<tr><th scope="row">${l.rotulo}</th><td>${Le.mil(l.a)}</td><td>${Le.mil(l.b)}</td></tr>`).join(''); };
  const estado = () => { const f = faltam(), min = Math.round(f * 3.7 / 60), p = outros.querySelector('.quanto'), tempo = min < 1 ? 'menos de um minuto' : min === 1 ? 'cerca de um minuto' : `cerca de ${min} minutos`; botao.textContent = corre ? 'Parar' : f ? (f < 2 * casas.length - 2 ? 'Continuar pelos outros jornais' : 'Ver nos outros jornais') : ''; botao.hidden = !f; p.innerHTML = !f ? `Os ${casas.length} jornais, com todos os anos somados. Escolha um para vê-lo ano a ano.` : corre ? `${f === 1 ? 'Falta' : 'Faltam'} ${Le.plural(f, 'pedido', 'pedidos')}, um de cada vez: ${tempo}.` : `São ${Le.plural(f, 'pedido', 'pedidos')} ao Arquivo.pt, um de cada vez: ${tempo}. Pode parar quando quiser.`; };
  const preparaOutros = () => { outros.hidden = false; outros.querySelector('.quadro-outros').hidden = true; estado(); if (faltam() < 2 * casas.length - 2) pintaOutros(); };
  botao.addEventListener('click', async () => {
    if (corre) { corre = false; estado(); return; } corre = true; const eu = vez; let maus = 0; pintaOutros(); estado();
    for (const c of casas) for (const w of [A, B]) { if (!corre || eu !== vez) return; if (Arquivo.guardada(c, w)) continue; try { await Arquivo.pede(c, w); maus = 0; } catch (e) { if (e === 'parado' || ++maus > 1) { corre = false; if (eu === vez) { estado(); outros.querySelector('.quanto').textContent = falha(e); botao.textContent = 'Tentar de novo'; botao.hidden = e === 'parado'; } return; } } if (eu !== vez) return; if (w === B) pintaOutros(); estado(); }
    corre = false; estado();
  });
  outros.querySelector('canvas').addEventListener('click', e => { const r = e.target.getBoundingClientRect(), m = figO.em(e.clientX - r.left, e.clientY - r.top); if (!m) return; jornal.value = m.linha.id; pergunta(); form.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' }); });
  form.addEventListener('submit', e => { e.preventDefault(); if (document.activeElement && document.activeElement.blur && estreito()) document.activeElement.blur(); pergunta(); });
  $('.sugere').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; ca.value = b.dataset.a; cb.value = b.dataset.b; jornal.value = b.dataset.c; [ca, cb].forEach(cabe); pergunta(); });
  let W = 0; new ResizeObserver(() => requestAnimationFrame(() => { if (W && quadro.clientWidth && quadro.clientWidth !== W && L.length) fig.mostra(L, tamanho()); W = quadro.clientWidth || W; })).observe(quadro);
};
