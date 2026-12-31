/* Seções 4 a 10. Tudo o que está aqui acrescenta: o texto e os desenhos já vêm no HTML. */
(() => {
'use strict';
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], { traz, rot, quieto, barra, janela } = window.PAGINA;
const MESL = 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split(' '), no = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x !== undefined) e.textContent = x; return e; };
const dext = d => `${+d.slice(6, 8)} de ${MESL[+d.slice(4, 6) - 1]} de ${d.slice(0, 4)}`;
const perto = (el, f) => { const o = new IntersectionObserver(v => { if (v.some(x => x.isIntersecting)) { o.disconnect(); f(); } }, { rootMargin: '1400px 0px' }); o.observe(el); };   // dados grandes só quando a seção se aproxima
const ligacao = (u, t) => { const a = no('a', 'ver', t); a.href = 'https://arquivo.pt/wayback/' + u; return janela(a); };

/* ---------- 5. a parede e os 664 ---------- */
{
  const s = $('#disse-nao'), muro = $('.muro', s), todos = $('.todos', s), leitor = $('.leitor', s), ficha = $('.ficha', s), Q = $$('.q i', s), tot = +s.dataset.anterior + +s.dataset.nova; let i = +leitor.dataset.i, D = null;
  const mede = () => {
    const W = muro.parentElement.clientWidth, q = W < 640 ? 3 : W < 1000 ? 5 : 6, C = Math.floor(W / q), R = Math.ceil(tot / C); for (const [k, v] of [['--q', q + 'px'], ['--C', C], ['--R', R], ['--F', C * R - tot]]) muro.style.setProperty(k, v);
    const l = $('.lente', s), b = l.getBoundingClientRect(), t = (W >= 1000 ? todos : l).getBoundingClientRect(), x = document.documentElement.clientWidth - 26 * q - b.left, h = b.height;      // do canto à ampliação
    $('svg', l).innerHTML = `<path d="M${x} 0L${t.left - b.left} ${h}M${b.width} 0V${h}"/>`;
  };
  mede(); addEventListener('resize', mede);
  const pega = () => traz('publico', '').then(x => D = x);
  perto(s, pega);
  const mostra = async k => {
    i = (k + Q.length) % Q.length; Q.forEach((e, j) => e.classList.toggle('aqui', j === i)); if (!D) await pega(); const [d, t, p, n, u, a, b] = D[i], um = rot.uma; ficha.textContent = ''; leitor.classList.add('aberto');
    ficha.append(no('p', 'quando', `${dext(d)}`)); if (t) { const c = no('blockquote'), y = no('p'), m = no('mark', 'n', t.slice(p, p + n)); c.lang = 'pt-PT'; y.append((/^[\p{Lu}“]/u.test(t) ? '' : '…') + t.slice(0, p), m, t.slice(p + n) + (/[.?!”]$/.test(t) ? '' : '…')); c.append(y); ficha.append(c); } else ficha.append(no('p', 'corpo', rot.vazio));
    ficha.append(no('p', 'leram', a === b ? rot.iguais.replace('{a}', um[a]) : rot.leituras.replace('{a}', um[a]).replace('{b}', um[b])), ligacao(u, rot.ver), passos()); poe();
  };
  const passos = () => { const d = no('div', 'passos'), A = no('button', 'liso', rot.antes), B = no('button', 'liso', rot.depois), F = no('button', 'liso fecha', rot.fecha); A.type = B.type = F.type = 'button'; A.onclick = () => { mostra(i - 1); }; B.onclick = () => { mostra(i + 1); }; F.onclick = () => { leitor.classList.remove('aberto'); poe(); };
    d.append(A, B, no('span', '', rot.conta.replace('{i}', i + 1).replace('{n}', Q.length)), F); return d; };
  ficha.append(passos()); Q[i].classList.add('aqui'); ficha.setAttribute('aria-live', 'polite'); leitor.classList.add('presa');
  const poe = barra(leitor, () => $$('.q', todos), () => $$('h2,h3', s), 0);
  todos.addEventListener('click', e => { const k = Q.indexOf(e.target); if (k >= 0) mostra(k); });
  todos.addEventListener('keydown', e => { const p = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -5, ArrowDown: 5 }[e.key]; if (p) { e.preventDefault(); mostra(i + p); } });
}

/* ---------- 6. a sua palavra ---------- */
{
  const s = $('#palavra'), f = $('.busca', s), q = $('#q', s), R = $('.resposta', s), T = rot.pal, chave = w => w.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z]/g, ''), mil = n => n >= 1000 ? n.toLocaleString('pt-BR') : String(n), tr = n => n === 1 ? T.trecho : T.trechos.replace('{n}', mil(n));
  $('.semjs', s).remove(); f.hidden = R.hidden = false; let I = null, K = new Map(), vez = 0;
  const letras = new Set(s.dataset.letras), html = (m, o) => m.replace(/\{(\w+)\}/g, (_, k) => o[k]), esc = t => t.replace(/[&<>"]/g, c => '&#' + c.charCodeAt(0) + ';');
  const indice = async () => { if (I) return; I = await traz('palavras/', 'indice'); for (const w of I.palavras) for (const x of [w[3], w[1], w[0]]) if (x) { const k = chave(x); if (!K.has(k) || x === w[0]) K.set(k, w); } };
  const quebra = (a, n) => { for (let i = 0; i < a.length; i++) if (/[cp]/i.test(a[i]) && a.slice(0, i) + a.slice(i + 1) === n) return i; return -1; };
  const cabe = (el, txt, alvo) => { const m = no('span', 'sonda', txt || 'a'); el.parentElement.append(m); m.style.fontSize = '100px'; const w = m.getBoundingClientRect().width, onde = el === q ? f : E; m.remove(); el.style.fontSize = Math.min(alvo, Math.floor((onde.clientWidth - 6) / w * 100)) + 'px'; };
  const corpo = () => innerWidth >= 1000 ? 168 : innerWidth >= 640 ? 120 : 84;
  let E = R; const abre = lista => { R.textContent = ''; R.classList.toggle('com-lista', lista); E = no('div', 'preso'); R.append(E); };      // com lista, a palavra fica presa na coluna da esquerda enquanto as casas passam
  const grande = (rotulo, w, letra) => { const d = no('div', 'outra'); d.append(no('p', 'quando', rotulo)); const p = no('p', 'nela'); if (letra) p.append(w.slice(0, letra), no('b', 'mudo'), w.slice(letra)); else p.textContent = w; d.append(p); E.append(d); cabe(p, w, corpo()); return d; };
  const diz = h => { const p = no('p', 'corpo regra'); p.innerHTML = h; $$('a[href^=http]', p).forEach(janela); p.setAttribute('role', 'status'); E.append(p); };
  const dist = (a, b) => { const L = Array.from({ length: b.length + 1 }, (_, j) => j); for (let i = 1; i <= a.length; i++) { let d = L[0]; L[0] = i; for (let j = 1; j <= b.length; j++) { const u = L[j]; L[j] = Math.min(u + 1, L[j - 1] + 1, d + (a[i - 1] !== b[j - 1])); d = u; } } return L[b.length]; };
  async function busca() {
    const w = q.value.trim().replace(/[^A-Za-zÀ-ÿ -]/g, ''), k = chave(w), eu = ++vez; cabe(q, q.value, corpo()); await indice(); if (eu !== vez) return;
    $$('.toques button', f).forEach(b => b.setAttribute('aria-pressed', chave(b.textContent) === k));
    if (!k) { abre(false); return; }
    const e = K.get(k); if (e) return ficha(e, k, eu);
    if (T.iguais.split(' ').includes(w.toLowerCase())) { abre(false); grande(T.hoje, k); diz(T.perde.replace(/ <a/, ' ' + html(T.homonima, { n: k }) + ' <a')); return; }      // só com o acento escrito
    let l = null; if (letras.has(k[0])) { l = await traz('palavras/', 'lista-' + k[0]); if (eu !== vez) return; }
    abre(false);
    if (l) {
      for (const z of l[0].split(' ')) { const a = z.replace('=', ''), m = a.toLowerCase(), i = a.search(/[CP]/), n = a.slice(0, i) + a.slice(i + 1); if (chave(m) === k || chave(n) === k) { const velha = chave(m) === k; grande(velha ? T.hoje : T.antes, velha ? n : m, velha ? i : 0); diz(html(T.r.consoante, { l: m[i] }) + ' ' + (z[0] === '=' ? html(T.homonima, { n }) : T.rara) + facul(m)); return; } }
      for (const z of l[1]) { const [a, n] = z.replace('=', '').split('|'); if (chave(a) === k || chave(n) === k) { const v = w.toLowerCase() !== n; grande(v ? T.hoje : T.antes, v ? n : a); diz((a.includes('-') ? T.r.hifen : T.r.acento) + ' ' + (z[0] === '=' ? html(T.homonima, { n }) : T.rara)); return; } }
      if (l[2].split(' ').some(a => chave(a) === k)) { grande(T.fica, w); diz(T.livre); return; }
    }
    const so = I.palavras.filter(x => x[2] !== 'não muda' || k.length > 3), come = k.length > 1 ? so.filter(x => chave(x[0]).startsWith(k) || chave(x[1]).startsWith(k)) : [], lim = k.length > 6 ? 2 : 1, grupo = /c[cçt]|p[cçt]/i.test(w), raiz = k.slice(0, 7);
    let parec = come, frase = T.comeca;
    if (!come.length && k.length > 3) { const v = so.map(x => [Math.min(...[x[0], x[1]].map(y => { const c = chave(y); return Math.abs(c.length - k.length) > lim ? 9 : dist(c, k); })), x]).filter(z => z[0] <= lim), m = Math.min(...v.map(z => z[0])); parec = v.filter(z => z[0] === m).map(z => z[1]); frase = T.talvez; }
    if (!parec.length && k.length > 8) { parec = so.filter(x => chave(x[0]).startsWith(raiz) || chave(x[1]).startsWith(raiz)); frase = T.familia; }
    if (parec.length) { const p = no('p', 'toques'); p.append(no('span', '', frase), ' '); parec.slice(0, 5).forEach(x => { const c = no('button', '', x[0]); c.type = 'button'; p.append(c, ' '); }); E.append(p); }
    if (!come.length && frase !== T.talvez) diz(html(T.fora, { w: esc(w) }) + ' ' + (grupo ? html(T.fora_com, { l: w.match(/c[cçt]|p[cçt]/i)[0].toLowerCase() }) : T.fora_sem)); else if (frase === T.talvez && !parec.length) diz(html(T.fora, { w: esc(w) }) + ' ' + (grupo ? html(T.fora_com, { l: w.match(/c[cçt]|p[cçt]/i)[0].toLowerCase() }) : T.fora_sem));
  }
  const facul = a => T.facul.split(' ').some(f => chave(a).startsWith(chave(f)) && chave(a).length < f.length + 3) ? ' ' + T.duas_no_texto : '';
  async function ficha(e, k, eu) {
    const a2 = chave(e[0]).slice(0, 2), F = (await traz('palavras/', a2)).find(x => x.a === e[0]); if (eu !== vez) return; abre(F.t !== 'não muda');
    const { a, n, t, r, x, c, p = {} } = F, soma = [0, 0]; for (const y of Object.values(c)) for (const v of Object.values(y)) { soma[0] += v[0]; soma[1] += v[1]; }
    const igual = s => s.trim().replace(/\s+/g, ' '), velha = chave(a) === k && !(chave(n) === k && igual(q.value) === n), i = quebra(a, n);
    if (t === 'não muda') { grande(T.fica, a); diz(T.naomuda + ' ' + (r === 'facto' ? T.roupa : x && soma[1] ? html(T.escapou, { x, n: mil(soma[1]), t: mil(soma[0] + soma[1]) }) : soma[0] ? '' : T.nunca)); return; }
    grande(t === 'dupla' ? T.duas : velha ? T.hoje : T.antes, velha ? n : a, velha && i > 0 ? i : 0);
    const o = { a: tr(soma[0]), n: tr(soma[1]), l: a[i] }; diz(t === 'dupla' ? html(T.dupla, o) : html(T.r[r], o) + ' ' + html(r === 'consoante' ? T.conta : T.conta_outra, o) + (t === 'muda' && r === 'consoante' ? facul(a) : ''));
    const L = I.ordem.map(id => [id, c[I.casas.indexOf(id)]]).filter(z => z[1]).map(([id, y]) => ({ id, y, tot: Object.values(y).reduce((s, v) => s + v[0] + v[1], 0) })), corte = L.map(z => z.tot).sort((u, v) => v - u)[11] || 0, prim = L.filter(z => z.tot >= Math.max(2, corte)).slice(0, 12), mais = L.filter(z => !prim.includes(z));
    const tab = no('table', 'escada casas'), cap = no('caption', '', T.casas), corpoT = no('tbody'), eixo = no('thead'); eixo.innerHTML = '<tr class="eixo"><th></th><td></td><td><div>' + Array.from({ length: 21 }, (_, j) => `<span style="left:${100 * j / 21}%">${2006 + j}</span>`).join('') + '</div></td></tr>';
    const poe = z => {
      const l = no('tr'), h = no('th', '', I.nomes[z.id]), lk = no('td', 'q'), g = no('td', 'g'); h.scope = 'row'; let ano = ''; const falado = [];
      for (let j = 0; j < 21; j++) { const v = z.y[String(6 + j).padStart(2, '0')]; if (!v || !(v[0] + v[1])) { ano += '<b></b>'; continue; } ano += `<b class="${v[0] ? v[1] ? 'mx' : 'an' : 'nv'}" style="--p:${100 - Math.round(100 * v[0] / (v[0] + v[1]))}%"></b>`; falado.push(`${2006 + j}: ${v[0]} e ${v[1]}`); }
      g.innerHTML = `<div class="vinte" role="img" aria-label="${falado.join('; ')}">${ano}</div>`;
      const u = p[I.casas.indexOf(z.id)]; if (u && t === 'muda') { const b = no('a', '', html(T.primeira, { n })); b.textContent = `${+u[0].slice(6, 8)} ${MESL[+u[0].slice(4, 6) - 1].slice(0, 3)} ${u[0].slice(0, 4)}`; b.href = `https://arquivo.pt/wayback/${u[0]}/${u[1]}`; b.setAttribute('aria-label', `${html(T.primeira, { n })}, ${I.nomes[z.id]}, ${b.textContent}`); lk.append(janela(b)); } else if (!Object.keys(p).length) lk.textContent = tr(z.tot);
      l.append(h, lk, g); corpoT.append(l);
    };
    prim.forEach(poe); tab.append(cap, eixo, corpoT); const ch = no('p', 'chave'); ch.innerHTML = $('#escada .chave').innerHTML.replace(/<span class="k-b">.*/, '') + (t === 'muda' && Object.keys(p).length ? `<span class="k-d">${html(T.abre, { n })}</span>` : ''); if (r !== 'consoante' && t !== 'dupla') ch.innerHTML = `<span class="k-a">${a}</span> <span class="k-n">${n}</span>` + (Object.keys(p).length ? ` <span class="k-d">${html(T.abre, { n })}</span>` : ''); R.append(ch, tab);
    if (mais.length) { const b = no('button', 'liso', T.resto.replace('{n}', mais.length)); b.type = 'button'; b.onclick = () => { mais.forEach(poe); b.remove(); $('tr:nth-child(' + (prim.length + 1) + ') a', corpoT)?.focus(); }; R.append(b); }
  }
  let espera = 0; q.addEventListener('input', () => { cabe(q, q.value, corpo()); clearTimeout(espera); espera = setTimeout(busca, 160); }); f.addEventListener('submit', e => { e.preventDefault(); q.blur(); busca(); });
  s.addEventListener('click', e => { const b = e.target.closest('.toques button'); if (b) { q.value = b.textContent; busca(); } }); q.addEventListener('focus', () => q.select());
  document.addEventListener('click', e => {      // as palavras de «As que resistem» abrem-se aqui; o botão de voltar devolve o leitor à lista
    const a = e.target.closest('.teimosas a'); if (!a) return; e.preventDefault(); history.replaceState({ y: scrollY }, ''); history.pushState(null, '', '#palavra'); q.value = a.dataset.w; busca(); f.scrollIntoView({ behavior: quieto.matches ? 'auto' : 'smooth', block: 'start' });
  });
  document.fonts.ready.then(() => cabe(q, q.value, corpo())); perto(s, busca); let L0 = innerWidth; addEventListener('resize', () => { if (innerWidth !== L0) { L0 = innerWidth; cabe(q, q.value, corpo()); $$('.nela', R).forEach(p => cabe(p, p.textContent, corpo())); } });
}

/* ---------- 8. que ano é este? ---------- */
{
  const s = $('#jogo'), f = $('.mesa', s), cita = $('blockquote p', f), ano = $('.ano', f), tr = $('.trilho', f), r = $('input', f), bt = $('.botao', f), P = $$('.placar li', f), ver = $('.veredito', f), fim = $('.final', s), T = rot.jogo, A0 = +s.dataset.de, A1 = +s.dataset.ate, parte = a => (a - A0) / (A1 - A0), poe = (m, o) => m.replace(/\{(\w+)\}/g, (_, k) => o[k]), dec = n => n.toFixed(1).replace('.', ',').replace(',0', '');
  $('.jogo-semjs', s).remove(); f.hidden = false; let X = null, mao = [], usados = new Set(), k = 0, resp = [], visto = false;
  const pontas = t => (/^[\p{Lu}“]/u.test(t) ? '' : '…') + t + (/[.?!”]$/.test(t) ? '' : '…');
  const gira = v => { ano.textContent = v; tr.style.setProperty('--g', parte(v)); bt.textContent = poe(T.botao, { a: v }); };
  const sorteia = () => {      // oito, espalhados pelos anos: um de cada faixa, depois embaralhados
    let L = X.map((x, i) => i).filter(i => !usados.has(i)); if (L.length < 8) { usados.clear(); L = X.map((x, i) => i); }
    const h = Array.from({ length: 8 }, (_, j) => { const a = Math.floor(j * L.length / 8), b = Math.floor((j + 1) * L.length / 8); return L[a + Math.floor(Math.random() * (b - a))]; }); h.forEach(i => usados.add(i));
    for (let i = 7; i; i--) { const j = Math.floor(Math.random() * (i + 1)); [h[i], h[j]] = [h[j], h[i]]; } return h.map(i => X[i]);
  };
  const diz = (onde, [d, , , , , pista, nome, u], dif) => { onde.textContent = ''; const l = no('p', 'nota', `${nome}, ${dext(d)}. `); l.append(ligacao(u, rot.ver)); onde.append(no('h3', '', poe(dif ? dif === 1 ? T.um : T.longe : T.certo, { a: d.slice(0, 4), n: dif })), no('p', 'corpo', pista), l); };
  const maior = (onde, x, escreve) => { const c = onde.cloneNode(true); c.removeAttribute('aria-live'); c.style.cssText = 'position:absolute;visibility:hidden;min-height:0;height:auto;width:' + onde.clientWidth + 'px'; onde.parentElement.append(c); let m = 0; for (const y of x) { escreve(c, y); m = Math.max(m, Math.ceil(c.getBoundingClientRect().height)); } c.remove(); return m + 'px'; };
  const altura = () => {      // no celular, o trecho mais comprido e a resposta mais comprida das oito marcam o lugar: nada muda de sítio, e a resposta entra onde estava o controle
    if (innerWidth >= 1000) { f.append(ver); f.style.removeProperty('--alto'); f.style.removeProperty('--zona'); return; }      // no computador a resposta fica debaixo do trecho
    $('.zona', f).append(ver);
    f.style.setProperty('--alto', maior($('blockquote', f), mao, (c, x) => c.firstChild.textContent = pontas(x[1]))); f.classList.add('visto'); f.style.setProperty('--zona', maior(ver, mao, (c, x) => diz(c, x, 14))); f.classList.remove('visto');
  };
  const encosta = () => { const b = f.getBoundingClientRect(), H = innerHeight; if (innerWidth < 1000 && (b.top < 0 || b.bottom > H)) scrollBy({ top: b.height > H || b.top < 0 ? b.top : b.bottom - H, behavior: quieto.matches ? 'auto' : 'smooth' }); };      // só quando alguma parte está fora da janela
  const mostra = () => { visto = false; f.classList.remove('visto'); tr.classList.remove('visto', 'n'); r.disabled = false; cita.textContent = pontas(mao[k][1]); ver.textContent = ''; ver.append(no('p', 'so', poe(T.trecho, { i: k + 1, n: 8 }))); P.forEach((p, i) => p.classList.toggle('vez', i === k)); gira(+r.value); };
  const comeca = () => { mao = sorteia(); k = 0; resp = []; P.forEach(p => { p.className = ''; p.textContent = ''; }); r.value = Math.round((A0 + A1) / 2); fim.hidden = true; f.hidden = false; altura(); mostra(); };
  const responde = () => {
    const [d, t, p, n, g] = mao[k], a =+d.slice(0, 4), v = +r.value, dif = Math.abs(a - v); visto = true; resp.push([v, a]); r.disabled = true; tr.style.setProperty('--v', parte(a)); tr.classList.add('visto'); tr.classList.toggle('n', g === 'n'); ano.textContent = a;
    const [ini, meio, resto] = [t.slice(0, p), t.slice(p, p + n), t.slice(p + n)], todo = pontas(t); cita.textContent = ''; cita.append((todo[0] === '…' && t[0] !== '…' ? '…' : '') + ini, no('mark', g, meio), resto + (todo.endsWith('…') && !t.endsWith('…') ? '…' : ''));
    P[k].textContent = dif; P[k].classList.add('ja'); f.classList.add('visto'); diz(ver, mao[k], dif); encosta();
    bt.textContent = k < 7 ? T.seguinte : T.fim; if (navigator.vibrate && !quieto.matches) navigator.vibrate(dif ? 12 : [12, 60, 12]);
  };
  const acaba = () => {
    f.hidden = true; fim.hidden = false; fim.textContent = ''; const D = resp.map(([v, a]) => Math.abs(v - a)), m = D.reduce((x, y) => x + y) / 8, certas = D.filter(x => !x).length, B = Math.round((A0 + A1) / 2 - 2), base = resp.reduce((x, [, a]) => x + Math.abs(a - B), 0) / 8, anos = x => dec(x) === '1' ? T.ano1 : poe(T.anos, { m: dec(x) });
    fim.append(no('h3', '', m ? poe(T.f1, { m: anos(m) }) : T.f0), no('p', 'corpo', poe(certas ? T.acertos : T.acertos0, { k: certas, n: 8, b: B, d: anos(base) }))); const L = no('ol');
    mao.forEach((x, i) => { const [v, a] = resp[i], l = no('li'), c = no('a'), g = no('div', 'regua8 ' + x[4]), y = Math.min(v, a), z = Math.max(v, a); c.href = 'https://arquivo.pt/wayback/' + x[7]; c.append(no('mark', x[4], x[1].slice(x[2], x[2] + x[3]))); janela(c); g.setAttribute('aria-hidden', 'true'); g.innerHTML = `<i class="e" style="left:${100 * parte(y)}%;right:${100 - 100 * parte(z)}%"></i><i class="p" style="--g:${parte(v)}"></i><i class="v" style="--g:${parte(a)}"></i>`; l.append(c, no('span', '', poe(T.palpite, { g: v, a })), g); L.append(l); });
    const ch = no('p', 'chave'); ch.append(no('span', 'k-p', T.chave), ' ', no('span', 'k-a', T.chave2), ' ', no('span', 'k-n', T.chave3)); const b = no('button', 'botao', T.denovo); b.type = 'button'; b.onclick = () => { comeca(); s.scrollIntoView({ behavior: 'auto' }); r.focus({ preventScroll: true }); };
    fim.append(L, ch, b); fim.focus({ preventScroll: true }); if (fim.getBoundingClientRect().top < 0 || fim.getBoundingClientRect().top > innerHeight * .6) fim.scrollIntoView();
  };
  let antes = 0; r.addEventListener('input', () => { if (visto) return; gira(+r.value); if (navigator.vibrate && !quieto.matches && r.value !== antes) { antes = r.value; navigator.vibrate(4); } });
  f.addEventListener('submit', e => { e.preventDefault(); if (!X) return; if (!visto) { responde(); bt.focus({ preventScroll: true }); } else if (k < 7) { k++; mostra(); r.focus({ preventScroll: true }); } else acaba(); });
  gira(+r.value); perto(s, async () => { X = await traz('jogo', ''); comeca(); }); let L0 = innerWidth; addEventListener('resize', () => { if (innerWidth !== L0) { L0 = innerWidth; mao.length && altura(); } });
}

/* ---------- o c que virou i ----------
   O c de noctem fica onde está; uma cópia azul solta-se, dá meia volta enquanto desce uma linha, endireita-se e assenta no lugar do i de noite. As formas são as da própria fonte (montagem/latim.py). */
{
  const d = $('#latim .virou'), F = JSON.parse(d.dataset.forma), [deC, noI] = $$('b', d);
  if (!quieto.matches && 'IntersectionObserver' in window) {
    d.classList.add('espera'); const suave = x => x < 0 ? 0 : x > 1 ? 1 : x * x * (3 - 2 * x);
    const centro = (e, [x, y]) => { const r = e.getBoundingClientRect(), q = d.getBoundingClientRect(), c = parseFloat(getComputedStyle(e).fontSize) / 1000; return [r.left - q.left + x * c, r.bottom - q.top - (F.desce + y) * c, c]; };
    const traco = m => {      // m = 0, o c; m = 1, o i (de pernas para o ar: a queda acaba de o virar)
      const R = Math.PI / 180, v = (a, b) => a + (b - a) * m; let x = 0, y = 0; const E = F.e.map(([l, g, n, h, k]) => { x += v(l, n) * Math.cos(v(g, -270) * R); y += v(l, n) * Math.sin(v(g, -270) * R); const w = v(h, F.h), q = v(k, -180) * R; return [x, y, w * Math.cos(q), w * Math.sin(q)]; });
      const X = v(F.o[0], F.o[2]) - E[F.m][0], Y = v(F.o[1], F.o[3]) - E[F.m][1], lado = (L, s) => L.map(e => (X + e[0] + s * e[2]).toFixed(1) + ' ' + (-Y - e[1] - s * e[3]).toFixed(1));
      return [E.slice(0, F.p), E.slice(F.p)].map(L => 'M' + [...lado(L, 1), ...lado(L, -1).reverse()].join('L') + 'z').join('');
    };
    const vira = () => {
      const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), p = document.createElementNS(s.namespaceURI, 'path'); s.setAttribute('aria-hidden', 'true'); s.append(p); d.append(s); const SOLTA = 260, CAI = 820; let t = 0, antes = performance.now();
      const passo = agora => {      // num aparelho lento, a letra demora mais, em vez de saltar do c para o i
        t += Math.max(0, Math.min(80, agora - antes)); antes = agora;
        const [x0, y0, c] = centro(deC, F.c), [x1, y1] = centro(noI, F.i), q = suave(t / SOLTA), u = Math.max(0, Math.min(1, (t - SOLTA) / CAI)), g = -9 * q - 171 * u;
        p.setAttribute('d', traco(suave((u - .1) / .85))); p.setAttribute('transform', `translate(${(x0 + (x1 - x0) * u).toFixed(2)} ${(y0 + (y1 - y0) * u * u + 18 * c * q * (1 - u)).toFixed(2)}) rotate(${g.toFixed(2)}) scale(${c})`);
        if (u < 1) requestAnimationFrame(passo); else { d.classList.remove('espera'); s.remove(); }
      };
      passo(antes); requestAnimationFrame(passo);
    };
    const o = new IntersectionObserver(z => { if (z.some(x => x.isIntersecting)) { o.disconnect(); document.fonts.ready.then(vira); } }, { threshold: .8 }); o.observe(d);      // mal as duas palavras se veem: à espera, «noite» parecia escrita com erro
  }
}

/* ---------- 10. a última letra ---------- */
{
  const s = $('#monte'), Q = JSON.parse(s.dataset.queda);
  if (!quieto.matches) for (const [nome, m] of Object.entries(Q)) {
    const d = $('.' + nome, s), v = $('.ultima path', d); if (!v || !v.animate) continue; const e = m.em / 1000, K = m.q.map(([x, y, a]) => ({ transform: `translate(${x}px,${y}px) rotate(${a}deg) scale(${e})` })); v.style.visibility = 'hidden'; let toca; const cai = () => { v.style.visibility = ''; toca = v.animate(K, { duration: (K.length - 1) / m.fps * 1000, easing: 'linear' }); };      // toque no monte: a última letra cai outra vez
    const o = new IntersectionObserver(z => { if (!z.some(x => x.isIntersecting)) return; o.disconnect(); cai(); }, { rootMargin: '0px 0px -45% 0px' }); o.observe(d); d.addEventListener('click', () => { if (v.style.visibility || (toca && toca.playState === 'running')) return; cai(); });      // cai quando o alto do monte passa do meio da tela
  }
}
})();
