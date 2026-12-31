/* reguas.js: um traço por trecho, no dia, para cima a primeira palavra, para baixo a segunda. Serve às réguas de um par (uma linha por jornal) e ao jornal (uma linha por par).
   E a barra presa ao fundo da janela, com a prova: o trecho, o dia e a página no Arquivo.pt. Vem quando a pessoa chega perto. */
'use strict';
const Provas = (() => {
  const el = document.getElementById('prova'), guarda = new Map(), quieto = matchMedia('(prefers-reduced-motion:reduce)'); let L = [], k = 0, origem = null, vez = 0, avisa = null, sitio = null;
  const PERTO_A = /(?:\S+\s+){0,3}\S*$/, PERTO_B = /^\S*(?:\s+\S+){0,3}/;      // o trecho são as três vizinhas de cada lado; o resto é o que a página tinha em volta
  const busca = (par, casa) => { const u = `dados/t/${par}-${casa}.json`; let p = guarda.get(u); if (!p) guarda.set(u, p = fetch(u).then(r => r.ok ? r.json() : Promise.reject(r.status)).catch(e => { guarda.delete(u); throw e; })); return p; };
  const limpa = t => Le.marca(t.replace(/\*/g, '\u2217')), corta = (t, n, fim) => { if (t.length <= n) return t; const c = fim ? t.slice(-n) : t.slice(0, n); return fim ? c.slice(c.indexOf(' ') + 1) : c.slice(0, c.lastIndexOf(' ')); };
  el.innerHTML = '<p class="de"></p><p class="trecho"></p><p class="vai"><a rel="noreferrer">Ver no Arquivo.pt</a> <button type="button" data-p="-1">Anterior</button> <button type="button" data-p="1">Seguinte</button> <button type="button" data-p="0">Fechar</button></p>';
  const [de, texto] = el.children, liga = el.querySelector('a'), [antes, depois] = el.querySelectorAll('button');
  const pinta = async () => {
    const eu = ++vez, x = L[k]; de.innerHTML = `<b>${Le.marca(x.nome)}</b>, ${Le.diaDe(x.dia)} <span>${Le.mil(k + 1)} de ${Le.mil(L.length)}</span>`; antes.disabled = k === 0; depois.disabled = k === L.length - 1; el.hidden = false; ve();
    let t; try { t = x.t || (await busca(x.par, x.casa))[x.i]; } catch { if (eu === vez) { texto.textContent = 'O trecho não chegou. Tente outra vez.'; liga.removeAttribute('href'); } return ''; }
    if (eu !== vez) return ''; const n = innerWidth < 760 ? 62 : 200; const A = (x.t ? '' : '…\u00a0') + corta(t[2], n, true), B = corta(t[4], n) + (x.t ? '' : '\u00a0…'), a = x.t ? 0 : A.search(PERTO_A), b = x.t ? B.length : B.match(PERTO_B)[0].length; texto.innerHTML = `${a ? `<span>${limpa(A.slice(0, a))}</span>` : ''}${limpa(A.slice(a))}<b class="${x.lado ? 'n' : 'a'}">${limpa(t[3])}</b>${limpa(B.slice(0, b))}${b < B.length ? `<span>${limpa(B.slice(b))}</span>` : ''}`; liga.href = `https://arquivo.pt/wayback/${t[0]}/${t[1]}`; destapa(); return t[2] + t[3] + t[4];
  };
  /* a barra não tapa a linha de que fala: se ficou por baixo, a página sobe o que falta */
  const destapa = () => { const s = sitio && sitio(); if (!s) return; const falta = s.bottom - el.getBoundingClientRect().top + 12; if (falta > 0) scrollBy({ top: Math.min(falta, s.top - 8), behavior: quieto.matches ? 'auto' : 'smooth' }); };
  /* a barra só fica enquanto se vê a figura de onde veio */
  let q = 0; const mede = () => { q = 0; if (!origem || el.hidden) return; const r = origem.getBoundingClientRect(); el.classList.toggle('fora', r.bottom < 60 || r.top > innerHeight - el.offsetHeight - 40); }, ve = () => { if (!q) q = requestAnimationFrame(mede); };
  addEventListener('scroll', ve, { passive: true }); addEventListener('resize', ve);
  const fecha = () => { vez++; el.hidden = true; const o = origem; origem = sitio = null; if (avisa) avisa(null); avisa = null; if (el.contains(document.activeElement)) (o && o.querySelector('[tabindex="0"]') || document.body).focus?.({ preventScroll: true }); };
  const vai = async n => { k = Math.max(0, Math.min(L.length - 1, n)); if (avisa) avisa(k); return pinta(); };
  el.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const p = +b.dataset.p; if (!p) return fecha(); vai(k + p); if (b.disabled) (p < 0 ? depois : antes).focus(); });
  addEventListener('keydown', e => { if (e.key === 'Escape' && !el.hidden) fecha(); });
  return {
    /* lista: [{par, casa, nome, dia, lado, i}], por ordem de dia; onde: a secção de onde se abriu; aviso(k): a linha acompanha; lugar(): onde está a linha, para a barra não a tapar. Um trecho pode já vir em t */
    abre(lista, n, onde, aviso, lugar) { if (avisa && avisa !== aviso) avisa(null); L = lista; origem = onde; avisa = aviso; sitio = lugar; const p = vai(n); destapa(); return p; }, fecha, busca,
    /* o primeiro trecho de um ano que se leia bem (alguns perderam letras no arquivo) */
    async ano(par, J, linha, lado, onde, aviso, lugar) {
      const a = (Date.UTC(linha.id, 0, 1) - Date.UTC(2006, 0, 1)) / 864e5, b = (Date.UTC(linha.ate + 1, 0, 1) - Date.UTC(2006, 0, 1)) / 864e5, X = J.flatMap(j => j.t.filter(t => t[0] >= a && t[0] < b && (lado == null || t[1] === lado)).map(t => ({ par, casa: j.casa, nome: j.nome, dia: t[0], lado: t[1], i: t[2] }))).sort((x, z) => x.dia - z.dia); if (!X.length) return;
      let n = 0; for (; n < Math.min(X.length - 1, 6); n++) { try { const t = (await busca(par, X[n].casa))[X[n].i]; if (!/\ufffd/.test(t[2] + t[3] + t[4]) && t[2].length + t[4].length > 40) break; } catch { break; } } this.abre(X, n, onde, aviso, lugar);
    },
    get aberta() { return !el.hidden; },
  };
})();

const Reguas = (tabela, onde) => {
  let L = [], d0 = 0, d1 = 1, W = 0, H = 0, cor = [], atual = -1;
  const dia = y => (Date.UTC(y, 0, 1) - Date.UTC(2006, 0, 1)) / 864e5, forca = matchMedia('(forced-colors:active)'), x = d => (d - d0) / (d1 - d0) * W;
  const veste = () => { const s = getComputedStyle(tabela), v = n => s.getPropertyValue(n).trim(); cor = forca.matches ? [s.color, s.color, s.color, 'Canvas'] : [v('--tinta'), v('--ciano'), v('--fio'), v('--papel')]; };
  const pinta = l => {
    if (!l.fita || !W || !l.fita.clientWidth) return; const c = l.fita.firstElementChild, D = Math.min(3, devicePixelRatio || 1), g = c.getContext('2d'), m = Math.round(H * D / 2), w = Math.max(1, Math.round(D * Math.max(1.3, W / 500))), X = v => Math.round(x(v) * D); c.width = Math.round(W * D); c.height = Math.round(H * D);
    g.fillStyle = cor[2]; g.globalAlpha = .5; for (const y of l.marcos) g.fillRect(X(dia(y)), 0, 1, c.height); g.globalAlpha = 1; g.fillRect(0, m, c.width, 1);
    for (const lado of [0, 1]) { g.fillStyle = cor[lado]; for (const t of l.t) if (t[1] === lado) g.fillRect(Math.min(c.width - w, X(t[0])), lado ? m + 1 : 0, w, lado ? c.height - m - 1 : m); }
    if (l.k != null) { const t = l.t[l.k], a = Math.round(4 * D), p = Math.min(c.width - a, Math.max(0, X(t[0]) - Math.round(D))), f = Math.round(1.5 * D); g.fillStyle = cor[3]; g.fillRect(p - f, 0, a + 2 * f, c.height); g.fillStyle = cor[t[1]]; g.fillRect(p, 0, a, c.height); }
  };
  const mede = () => { const f = [...tabela.querySelectorAll('.fita')].find(f => f.clientWidth); if (!f) return; const w = f.clientWidth, h = f.clientHeight; if (w === W && h === H) return; W = w; H = h; const Y = [...tabela.querySelectorAll('.anos i')]; const cada = W / (d1 - d0) * 365.25; Y.forEach(i => { i.hidden = cada < 36 && !(+i.dataset.y % 5 === 0 || +i.dataset.y === L.de); }); L.forEach(pinta); };
  const fala = l => { const f = l.fita; f.setAttribute('aria-valuenow', (l.k ?? 0) + 1); f.setAttribute('aria-valuetext', l.k == null ? 'nenhum trecho escolhido' : `${Le.diaDe(l.t[l.k][0])}, ${l.t[l.k][1] ? l.B : l.A}`); };
  const larga = l => { l.k = null; pinta(l); fala(l); };
  const escolhe = (n, k) => {
    const l = L[n]; k = Math.max(0, Math.min(l.t.length - 1, k)); if (atual >= 0 && atual !== n && L[atual]) larga(L[atual]); atual = n; if (l.k === k && Provas.aberta) return;
    const segue = l.segue || (l.segue = j => { if (j === null) { larga(l); return; } l.k = j; pinta(l); fala(l); });
    Provas.abre(l.prova || (l.prova = l.t.map(t => ({ par: l.par, casa: l.casa, nome: l.jornal, dia: t[0], lado: t[1], i: t[2] }))), k, onde, segue, () => l.fita.getBoundingClientRect()).then(t => { if (t && l.k === k) l.fita.setAttribute('aria-valuetext', `${Le.diaDe(l.t[k][0])}: ${t}`); });
    tabela.querySelectorAll('.fita[tabindex="0"]').forEach(f => f.tabIndex = -1); l.fita.tabIndex = 0;
  };
  /* o traço mais perto do dedo; em empate, o da metade em que se tocou */
  const perto = (l, px, py) => { let m = 0, d = 1e9; l.t.forEach((t, i) => { const e = Math.abs(x(t[0]) - px) + (py != null && (py > H / 2) !== !!t[1] ? .9 : 0); if (e < d) { d = e; m = i; } }); return m; };
  const abreGrupo = b => { const g = b.closest('tbody'), a = b.getAttribute('aria-expanded') !== 'true'; b.setAttribute('aria-expanded', a); g.classList.toggle('fechado', !a); b.lastElementChild.textContent = a ? 'fechar' : 'ver'; if (!a && atual >= 0 && g.contains(L[atual].fita) && Provas.aberta) Provas.fecha(); cabecalho(); W = 0; mede(); const F = [...tabela.querySelectorAll('.fita[role]')].filter(f => f.clientWidth); if (F.length && !F.some(f => f.tabIndex === 0)) F[0].tabIndex = 0; };
  const cabecalho = () => { tabela.tHead.hidden = ![...tabela.tBodies].some(b => !b.classList.contains('fechado')); };
  const linhaDe = e => { const tr = e.target.closest('tr[data-n]'); return tr && L[+tr.dataset.n].t.length ? +tr.dataset.n : -1; };
  const em = (n, e) => { const r = L[n].fita.getBoundingClientRect(), y = e.clientY - r.top; return perto(L[n], e.clientX - r.left, y >= 0 && y <= H ? y : null); };
  let desliza = null; tabela.addEventListener('pointerdown', e => { const n = linhaDe(e); desliza = n < 0 ? null : { n, x: e.clientX, vai: false }; });
  tabela.addEventListener('pointermove', e => { if (!desliza || !(e.pointerType !== 'mouse' || e.buttons)) return; if (!desliza.vai && Math.abs(e.clientX - desliza.x) < 7) return; desliza.vai = true; escolhe(desliza.n, em(desliza.n, e)); });
  for (const t of ['pointerup', 'pointercancel']) tabela.addEventListener(t, () => { const d = desliza; desliza = null; if (d && d.vai) { tabela.dataset.deslizou = 1; setTimeout(() => delete tabela.dataset.deslizou, 60); } });
  tabela.addEventListener('click', e => { if (tabela.dataset.deslizou || e.target.closest('a')) return; const b = e.target.closest('button'); if (b) return abreGrupo(b); const n = linhaDe(e); if (n >= 0) { L[n].fita.focus({ preventScroll: true }); escolhe(n, em(n, e)); } });
  tabela.addEventListener('keydown', e => {
    const n = linhaDe(e); if (n < 0) return; const l = L[n], v = { ArrowUp: -1, ArrowDown: 1 }[e.key], p = { ArrowLeft: -1, ArrowRight: 1, PageUp: -10, PageDown: 10, Home: -1e9, End: 1e9 }[e.key];
    if (v) { e.preventDefault(); let m = n + v; while (L[m] && (!L[m].t.length || !L[m].fita.clientWidth)) m += v; if (!L[m]) return; const d = l.k == null ? l.t[0][0] : l.t[l.k][0]; L[m].fita.focus(); escolhe(m, perto(L[m], x(d))); } else if (p) { e.preventDefault(); escolhe(n, l.k == null ? 0 : l.k + p); } else if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); if (l.k == null) escolhe(n, 0); else document.querySelector('#prova a').focus(); }
  });
  new ResizeObserver(() => requestAnimationFrame(mede)).observe(tabela); forca.addEventListener('change', () => { veste(); L.forEach(pinta); });
  return {
    /* grupos: [{titulo, fechado, linhas: [{nome, jornal, par, casa, A, B, a, b, veredito, t}]}]; o que cada linha é (cabeca); de e ate, os anos do desenho */
    mostra(grupos, { cabeca, de, ate }) {
      if (atual >= 0 && Provas.aberta) Provas.fecha(); atual = -1; L = grupos.flatMap(g => g.linhas).map(l => ({ ...l, t: [...l.t].sort((a, b) => a[0] - b[0]), k: null })); L.de = de; d0 = dia(de); d1 = dia(ate + 1); const Y = Array.from({ length: ate - de + 1 }, (_, i) => de + i), marcos = Y.filter(y => y > de && y % 5 === 0 || Y.length < 8 && y > de); let foco = true, n = -1;
      tabela.innerHTML = `<thead><tr role="row"><th scope="col" role="columnheader"><span>${cabeca}</span></th><th scope="col" role="columnheader" class="anos"><span class="so">Trechos, de ${de} a ${ate}</span>${Y.map(y => `<i aria-hidden="true" data-y="${y}" style="left:${(100 * (dia(y) - d0) / (d1 - d0)).toFixed(2)}%">${y}</i>`).join('')}</th><th scope="col" role="columnheader"><span>Veredito</span></th></tr></thead>` + grupos.map(g => `<tbody${g.fechado ? ' class="fechado"' : ''}><tr role="row" class="grupo"><th scope="rowgroup" role="rowheader" colspan="3">${g.fechado ? `<button type="button" aria-expanded="false"><span>${g.titulo}</span> <span>ver</span></button>` : g.titulo}</th></tr>` + g.linhas.map(() => {
        const l = L[++n], ha = l.t.length, tab = ha && foco && !g.fechado ? (foco = false, 0) : -1; return `<tr role="row" data-n="${n}"${l.veredito && Le.trocou(l.veredito) ? ' class="trocou"' : ''}><th scope="row" role="rowheader">${l.nome}</th><td role="cell">${ha ? `<div class="fita" role="slider" tabindex="${tab}" aria-label="${(l.rotulo + `: ${Le.mil(l.a)} com ${l.A}, ${Le.mil(l.b)} com ${l.B}`).replace(/"/g, '&quot;')}" aria-valuemin="1" aria-valuemax="${ha}" aria-valuenow="1" aria-valuetext="nenhum trecho escolhido"><canvas></canvas></div>` : '<div class="fita vazia"></div>'}</td><td role="cell">${Le.naLinha(l.veredito, g.g)}</td></tr>`; }).join('') + '</tbody>').join('');
      tabela.querySelectorAll('tr[data-n]').forEach((tr, n) => { const f = tr.querySelector('.fita[role]'); L[n].fita = f; L[n].marcos = marcos; }); cabecalho(); veste(); W = 0; mede();
    },
    get linhas() { return L; },
  };
};
