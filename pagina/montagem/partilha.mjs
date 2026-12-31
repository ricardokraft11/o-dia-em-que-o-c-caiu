// partilha.png e icone-180.png, a partir do que partilha.py escreveu
import { abre, P } from './nav.mjs';
const b = await abre(), p = await b.newPage({ viewport: { width: 1200, height: 630 } }); await p.goto('file://' + P + '/montagem/leituras/partilha.html'); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(150); await p.screenshot({ path: P + '/partilha.png' });
for (const n of [180, 32]) { const q = await b.newPage({ viewport: { width: n, height: n } }); await q.setContent(`<style>body{margin:0}img{display:block}</style><img width=${n} height=${n} src="data:image/svg+xml;base64,${(await import('fs')).readFileSync(P + '/icone.svg').toString('base64')}">`); await q.screenshot({ path: `${P}/icone-${n}.png` }); }
await b.close();
