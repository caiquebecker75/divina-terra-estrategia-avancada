// Fotografa as entregas reais para a apresentação ao time (time.html): guia de Pinheiros, devolutiva, decks e manual.
//   node fonte/time/capturas.mjs <pasta de saída>     depois: python3 fonte/time/imagens.py <mesma pasta>
import { chromium } from '/Volumes/hd caique becker/Mac Caique/Projetos/ariuno-videos/node_modules/playwright/index.mjs';
import { fileURLToPath } from 'node:url';
const SAI = process.argv[2]; if (!SAI) { console.log('informe a pasta de saída'); process.exit(1); }
const R = new URL('../../', import.meta.url).href;
const DIAG = 'file:///Users/caiquebecker/divina-terra-diagnostico/index.html?pdf=1';
const b = await chromium.launch();
async function foto(url, vw, vh, nome, { dpr = 1, acao = null, el = null } = {}) {
  const p = await b.newPage({ viewport: { width: vw, height: vh }, deviceScaleFactor: dpr });
  await p.goto(url); await p.waitForTimeout(1600);
  if (acao) await acao(p);
  await p.waitForTimeout(800);
  if (el) await (await p.$(el)).screenshot({ path: `${SAI}/${nome}.png` });
  else await p.screenshot({ path: `${SAI}/${nome}.png` });
  await p.close(); console.log('ok', nome);
}
await foto(R + 'pinheiros.html#loja', 1440, 1100, 'planta', { dpr: 2, el: '#boxPlanta svg' });
await foto(R + 'pinheiros.html#buscar', 390, 844, 'cel-busca', { dpr: 3, acao: async (p) => { await p.fill('#q', 'crealift'); await p.waitForTimeout(500); } });
await foto(R + 'pinheiros.html#loja', 1440, 900, 'montar', { acao: async (p) => { await p.locator('.bay[data-si="3"]').first().dispatchEvent('click'); } });
await foto(R + 'pinheiros.html#vitrines', 1440, 900, 'vitrines');
await foto(R + 'pinheiros.html#ajustes', 1440, 900, 'ajustes');
await foto(R + 'devolutiva.html', 1440, 900, 'devolutiva');
await foto(DIAG, 1600, 900, 'e-diag');
await foto(R + 'book.html?pdf=1#36', 1600, 900, 'e-book');
await foto(R + 'manual.html', 1440, 900, 'e-manual');
await foto(R + 'index.html?pdf=1#3', 1600, 900, 'e-exec');
await foto(R + 'diretoria.html?pdf=1#16', 1600, 900, 'e-dir');
await foto(R + 'pinheiros.html#loja', 1440, 900, 'e-guia');
await b.close();
