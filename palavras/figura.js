/* figura.js: as palavras são as barras.
   Cada linha é um ano. As duas palavras ocupam a largura toda, cada uma na proporção medida; a largura conta-se de tinta a tinta.
   As letras vêm de letras.js (montagem/letras.py): sete desenhos de cada uma, do muito apertado ao muito esticado. Entre dois desenhos, tudo é linear. */
'use strict';
const Letras = (() => {
  const NOS = LETRAS.e.length, G = {}, esp = LETRAS.e.map(v => v / 1000), ap = LETRAS.a / 1000;
  /* o ponto de tinta mais à direita: na curva, não no ponto que a puxa */
  const direita = (ops, p) => { let j = 0, x = 0, m = 0; for (const o of ops) { if (o === 2) { const c = p[j], q = p[j + 2], d = x - 2 * c + q, s = d ? (x - c) / d : -1; if (s > 0 && s < 1) m = Math.max(m, (1 - s) ** 2 * x + 2 * s * (1 - s) * c + s * s * q); j += 2; } x = p[j]; j += 2; m = Math.max(m, x); } return m; };
  /* cada letra passa a uma lista de traços (0 mover, 1 reta, 2 curva) e, por nó, as coordenadas já na ordem do desenho */
  const prepara = c => {
    const [fins, fora, X, Y, M] = LETRAS.l[c], n = X[0].length, off = new Uint8Array(n); fora.forEach(i => off[i] = 1);
    const ops = [], pts = X.map(() => []), bota = (i, j) => X.forEach((x, k) => { const y = Y[Math.min(k, 3)]; pts[k].push((x[i] + x[j]) / 2000, (y[i] + y[j]) / 2000); });      // o meio de dois pontos; i = j dá o próprio
    let a = 0;
    for (const z of fins) {
      const m = z - a + 1, em = i => a + i % m; let st = 0; while (off[a + st]) st++;
      ops.push(0); bota(em(st), em(st));
      for (let i = 1; i <= m;) { const p = em(st + i); if (!off[p]) { if (i < m) { ops.push(1); bota(p, p); } i++; continue; } const q = em(st + i + 1); ops.push(2); bota(p, p); if (off[q]) { bota(p, q); i++; } else { bota(q, q); i += 2; } }
      a = z + 1;
    }
    return { ops: Uint8Array.from(ops), pts: pts.map(p => Float32Array.from(p)), larg: pts.map(p => direita(ops, p)), m: M.map(v => v.map(u => u / 1000)) };
  };
  const letra = c => G[c] || (G[c] = prepara(c));
  const acerto = (a, b, n) => { const k = LETRAS.k[a + b]; return k ? (n === 0 ? k[0] * ap : k[Math.min(n, 3) - 1]) / 1000 : 0; };
  /* uma palavra: por nó, onde começa cada letra e quanto mede tudo. Com quatro letras ou menos, no nó mais esticado as letras afastam-se: juntas, as hastes de KIEV leem-se como uma só */
  const mede = t => {
    const g = [], X = []; for (const c of t) if (c !== ' ') g.push(letra(c));
    const w = []; for (let n = 0; n < NOS; n++) { let x = 0, ant = null, e = false; const pos = new Float32Array(g.length); let i = 0; for (const c of t) { if (c === ' ') { e = true; continue; } const L = letra(c); if (ant) x += letra(ant).m[n][1] + L.m[n][0] + acerto(ant, c, n) + (e ? esp[n] : 0) + (g.length < 5 && n === NOS - 1 ? .9 : 0); pos[i++] = x; x += L.larg[n]; ant = c; e = false; } X.push(pos); w.push(x); }
    return { t, g, X, w };
  };
  const guarda = new Map(), palavra = t => { let p = guarda.get(t); if (!p) guarda.set(t, p = mede(t)); return p; };
  /* junta ao traço T (um Path2D) a palavra t em (x, linha de base y), com w de largura e h de altura de maiúscula, tudo em pixels */
  const desenha = (T, t, x, y, w, h) => {
    if (w <= .05 || h < 1) return; const p = palavra(t), R = w / h, W = p.w;
    let n = 0; while (n < NOS - 2 && R > W[n + 1]) n++; let f = (R - W[n]) / (W[n + 1] - W[n]), sx = h; if (f < 0) { f = 0; sx = w / W[0]; }
    const A = p.X[n], B = p.X[n + 1], u = 1 - f;
    for (let i = 0; i < p.g.length; i++) {
      const L = p.g[i], a = L.pts[n], b = L.pts[n + 1], o = L.ops, x0 = x + sx * (u * A[i] + f * B[i]); let j = 0;
      for (let k = 0; k < o.length; k++) {
        const px = x0 + sx * (u * a[j] + f * b[j]), py = y - h * (u * a[j + 1] + f * b[j + 1]); j += 2;
        if (o[k] === 1) T.lineTo(px, py);
        else if (o[k] === 2) { const qx = x0 + sx * (u * a[j] + f * b[j]), qy = y - h * (u * a[j + 1] + f * b[j + 1]); j += 2; T.quadraticCurveTo(px, py, qx, qy); }
        else { if (k) T.closePath(); T.moveTo(px, py); }      // fechar só conta para o contorno: a última aresta não vem na lista
      }
      T.closePath();
    }
  };
  /* até onde uma palavra estica, com h de altura: as curtas param cedo, porque KIEV ou VAR muito largas deixam de se ler; e a largura abaixo da qual já não há letras que se leiam */
  const teto = (t, h) => { const p = palavra(t), n = Math.min(p.g.length < 6 ? Letras.CURTA : Letras.LARGA, NOS - 1), i = Math.min(Math.floor(n), NOS - 2); return h * (p.w[i] + (n - i) * (p.w[i + 1] - p.w[i])); }, piso = (t, h) => { const p = palavra(t), n = p.g.length; return Math.max(Math.min(p.w[0] * h * .45, n * 5), n * 3); };
  return { desenha, teto, piso, CURTA: 4.5, LARGA: 6 };
})();

/* A figura: um canvas com uma linha por ano. Cada linha é {id, ordem, rotulo, total, a, b, A, B} ou {id, ordem, texto}; com baixa, metade da altura (poucos trechos); com vazia, só o lugar dela, à espera.
   contorno: as letras só em linha. Quer dizer outra medida, e só isso (as suas palavras).
   toca: os anos sem barra abrem os seus trechos, e o texto deles leva o traço das ligações.
   A entrada: a segunda palavra empurra a primeira até à medida. A troca é um acordeão: as palavras novas entram pela esquerda e espremem as antigas contra a margem direita. */
const Figura = (tela, { rotulo = 0, alturaTexto = 24, contorno = 0, toca = false } = {}) => {
  const ENTRE = .17, VAO = .2, ACIMA = .62;      // em alturas de maiúscula: o intervalo entre linhas (a maior parte por cima, onde entra o acento) e o vão entre as duas palavras
  const ctx = tela.getContext('2d'), quieto = matchMedia('(prefers-reduced-motion:reduce)'), forca = matchMedia('(forced-colors:active)');
  let W = 0, H = 0, D = 1, lida = null, aberta = null, linhas = [], cor, letrinha, meia, T, modo = '', relogio = 0, antes = 0, comeco = 0, espera = 0, passo = 0, dura = 1, corre = 0, guarda = 0, acaba = null;
  const suave = x => x <= 0 ? 0 : x >= 1 ? 1 : x < .5 ? 4 * x * x * x : 1 - (2 - 2 * x) ** 3 / 2, entre = (a, b, e) => a + (b - a) * e;
  const veste = () => { const s = getComputedStyle(tela), v = n => s.getPropertyValue(n).trim(); cor = forca.matches ? [s.color, s.color, 'Canvas', s.color, s.color] : [v('--tinta'), v('--ciano'), v('--papel'), v('--fio'), v('--cinza')]; letrinha = `${s.fontSize} ${s.fontFamily}`; meia = parseFloat(s.fontSize) * .343; };
  /* em movimento bastam dois pontos por pixel; parada, a figura volta à densidade do ecrã */
  const grao = d => { D = Math.min(d, devicePixelRatio || 1); tela.width = Math.round(W * D); tela.height = Math.round(H * D); };
  /* as linhas de texto têm altura fixa; as outras repartem o resto, até ao teto, e as baixas valem metade */
  const arruma = (L, alt, teto) => { const nt = L.filter(l => l.texto).length, cada = Math.min(teto, (alt - nt * alturaTexto) / L.reduce((s, l) => s + (l.texto ? 0 : l.baixa ? .5 : 1), 0)); let y = 0; return L.map(l => { const h = l.texto ? alturaTexto : l.baixa ? cada / 2 : cada, r = { ...l, y, h }; y += h; return r; }); };
  /* as duas palavras de uma linha em w de largura; e é quanto da segunda já entrou. Com um trecho aberto, a palavra dele fica inteira (P = 2, 3) e o resto esbate-se */
  const barras = (l, x, w, base, h, e = 1) => {
    if (w < .5) return; const n = l.a + l.b, b = l.b * e, a = n - b, v = a && b ? Math.min(h * VAO, w * .02) * Math.min(1, 40 * b / n, 40 * a / n) : 0, wa = (w - v) * a / n, wb = (w - v) * b / n, P = i => T[aberta && aberta.id === l.id && aberta.lado === i ? i + 2 : i];
    if (a) barra(P(0), 0, l.A, x, base, wa, h); if (b) barra(P(1), 1, l.B, x + w - wb, base, wb, h);
  };
  /* uma palavra na largura que lhe cabe: estica até ao teto; daí em diante a barra segue em cor cheia e a palavra fica do lado de fora. Estreita de mais para se ler, é só cor */
  const barra = (P, i, t, x, base, w, h) => {
    if (w < Letras.piso(t, h)) return P.rect(x, base - h, w, h); const m = Letras.teto(t, h); if (w <= m) return Letras.desenha(P, t, x, base, w, h);
    const vao = Math.min(h * .16, (w - m) / 2), r = w - m - vao; Letras.desenha(P, t, i ? x + w - m : x, base, m, h); P.rect(i ? x : x + m + vao, base - h, r, h);
  };
  const escreve = (t, y, a, forte, total, liga) => { if (!t || a <= .01) return; ctx.globalAlpha = Math.min(1, a); ctx.fillStyle = cor[total && !forte ? 4 : 0]; ctx.font = (forte ? '800 ' : '400 ') + (total ? 'condensed ' : '') + letrinha; ctx.textAlign = total ? 'right' : 'left'; ctx.fillText(t, total ? rotulo - 9 : 0, y + meia); if (liga) { ctx.fillStyle = cor[4]; ctx.fillRect(0, Math.round((y + meia + 3) * D) / D, ctx.measureText(t).width, 1); } ctx.globalAlpha = 1; };
  const pinta = () => {
    ctx.setTransform(D, 0, 0, D, 0, 0); ctx.clearRect(0, 0, W, H); let vivo = false; T = [0, 1, 2, 3].map(() => new Path2D());
    linhas.forEach((l, i) => {
      const e = modo ? suave((relogio - espera - i * passo) / dura) : 1, v = e < 1 && modo === 'troca' ? l.antes : null; if (e < 1) vivo = true;
      const y = v ? entre(v.y, l.y, e) : l.y, alt = v ? entre(v.h, l.h, e) : l.h, h = alt / (1 + ENTRE), base = y + h * (1 + ENTRE * ACIMA), x0 = Math.max(rotulo, contorno), larg = W - x0 - contorno;
      if (l.vazia) { ctx.strokeStyle = cor[3]; ctx.lineWidth = 1; ctx.strokeRect(x0 + .5, base - h + .5, larg - 1, h - 1); }
      else if (h > .5 && !l.texto && !v && !l.sai) barras(l, x0, larg, base, h, e);
      else if (v && h > .5) { const novo = !l.texto && !l.sai, velho = !v.texto, junta = novo && velho ? Math.min(h * VAO, larg * e * .02, larg * (1 - e) * .02) : 0, wn = (larg - junta) * e; if (novo) barras(l, x0, wn, base, h); if (velho) barras(v, x0 + wn + junta, larg - junta - wn, base, h); }
      const t1 = l.texto || l.rotulo, t0 = v ? v.texto || v.rotulo : t1, m1 = l.texto ? y + alt / 2 : base - h / 2; const forte = l.id === lida || aberta && l.id === aberta.id; for (const [p, q, c] of [[t0, t1, false], [v ? v.total : l.total, l.total, true]]) if (p === q) escreve(q, m1, 1, forte, c, !c && toca && l.texto && l.n > 0); else { escreve(p, m1, 1 - e * 4, false, c); escreve(q, m1, e * 4 - 3, false, c, !c && toca && l.texto && l.n > 0); }
    });
    T.forEach((t, k) => { const i = k % 2; ctx.globalAlpha = aberta && k < 2 ? .22 : 1; if (contorno) { ctx.strokeStyle = cor[i]; ctx.lineWidth = 2 * contorno; ctx.lineJoin = 'round'; ctx.stroke(t); } ctx.fillStyle = cor[contorno ? 2 : i]; ctx.fill(t); }); ctx.globalAlpha = 1; return vivo;      // em contorno, o papel tapa a metade de dentro da linha e as juntas das letras
  };
  const ciclo = agora => { corre = 0; relogio = agora - comeco > espera + 1700 ? 1e9 : relogio + Math.min(80, agora - antes); antes = agora; if (pinta()) corre = requestAnimationFrame(ciclo); else { clearTimeout(guarda); modo = ''; linhas = linhas.filter(l => !l.sai).map(l => ({ ...l, antes: null })); H = Math.ceil(linhas.at(-1).y + linhas.at(-1).h); tela.style.height = H + 'px'; grao(3); pinta(); const f = acaba; acaba = null; if (f) f(); } };      // em máquina lenta a figura atrasa um pouco; passado segundo e meio, acaba
  /* cada linha nova sabe de que linha vem. Um ano que não havia abre a partir da linha de cima; um que deixa de haver fecha no sítio */
  const liga = (novas, velhas) => {
    const V = new Map(velhas.map(l => [l.id, l])), N = new Set(novas.map(l => l.id)), vizinha = (L, o) => L.reduce((m, l) => l.ordem <= o ? l : m, L[0]), borda = (l, o) => l.ordem <= o ? l.y + l.h : l.y;
    novas.forEach(l => { const v = V.get(l.id), z = v || vizinha(velhas, l.ordem); l.antes = v || { texto: l.texto, rotulo: l.rotulo, a: 1, b: 0, A: l.A, B: l.B, ...(z.texto ? {} : { a: z.a, b: z.b, A: z.A, B: z.B }), y: borda(z, l.ordem), h: 0 }; });
    const saem = velhas.filter(v => !N.has(v.id)).map(v => ({ id: v.id, ordem: v.ordem, sai: true, rotulo: '', y: borda(vizinha(novas, v.ordem), v.ordem), h: 0, antes: v })); return [...novas, ...saem].sort((a, b) => a.ordem - b.ordem);
  };
  return {
    /* como: 'entrada', 'troca' ou nada (já no sítio); fim: o que fazer quando tudo parou */
    mostra(L, { larg, alt, teto = 1e9, como = '', atraso = 0, fim: depois = null }) {
      const velhas = linhas.filter(l => !l.sai).map(l => ({ ...l, antes: null })), novas = arruma(L, alt, teto), fim = novas.at(-1), hOld = velhas.length ? H : 0; veste(); W = larg; H = Math.ceil(fim.y + fim.h); modo = quieto.matches ? '' : como; if (modo === 'troca' && !velhas.length) modo = 'entrada';
      linhas = modo === 'troca' ? liga(novas, velhas) : novas; if (modo === 'troca') H = Math.max(H, hOld);
      tela.style.width = W + 'px'; tela.style.height = H + 'px'; grao(modo ? 2 : 3);
      cancelAnimationFrame(corre); clearTimeout(guarda); corre = 0; lida = aberta = null; relogio = 0; espera = atraso; [passo, dura] = modo === 'entrada' ? [34, 760] : [14, 560]; antes = comeco = performance.now(); acaba = modo ? depois : null; pinta(); if (!modo && depois) depois(); if (modo) { corre = requestAnimationFrame(ciclo); guarda = setTimeout(() => { cancelAnimationFrame(corre); ciclo(comeco + 1e6); }, atraso + 2200); }      // sem quadros (separador escondido), acaba na mesma
    },
    /* a linha e a palavra (0 ou 1) num ponto da tela; folga: a quantos pixels da ponta uma palavra estreita ainda se apanha com o dedo */
    em(x, y, folga = 0) {
      const l = linhas.find(l => !l.vazia && !l.sai && y >= l.y && y < l.y + l.h); if (!l || l.texto && !l.n) return null; if (l.texto) return { linha: l, lado: null };      // um ano sem barra também tem trechos para ler: das duas palavras juntas
      const larg = W - rotulo, ate = rotulo + larg * l.a / (l.a + l.b);
      return { linha: l, lado: !l.b ? 0 : !l.a ? 1 : x > Math.min(Math.max(ate, rotulo + folga), W - folga) ? 1 : 0 };
    },
    le(id) { if (id !== lida) { lida = id; if (!corre) pinta(); } },
    /* marca a palavra de que se está lendo um trecho; sem nada, limpa. sitio: onde essa linha está, dentro da tela */
    abre(id, lado) { const l = id != null && linhas.find(l => l.id === id && !l.sai); aberta = l ? { id, lado } : null; if (!corre) pinta(); }, sitio(id) { const l = linhas.find(l => l.id === id && !l.sai); return l && [l.y, l.y + l.h]; },
    get altura() { const l = linhas.filter(l => !l.sai).at(-1); return l ? Math.ceil(l.y + l.h) : 0; },
    refaz() { if (linhas.length && !corre) { veste(); pinta(); } },
    get medidas() { return linhas.map(({ id, y, h, a, b, texto }) => ({ id, y, h, a, b, texto })); },
  };
};
