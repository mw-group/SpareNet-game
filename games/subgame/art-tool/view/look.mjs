// Pictures of a figure, for a cloud container (needs three in ./node_modules, playwright and a chrome; the .glb lies in ./m/).
// node look.mjs pose <name> <out.jpg> <metres between> <height looked at>,<distance> clip:time:turn ...     BLACK=1 shows the bare silhouette, HIDE=mesh,mesh
// node look.mjs reach <name> clip:from:to ...    forward = [x, y, z, time] of the point farthest ahead, far = widest from the middle
import { createRequire } from 'node:module';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
const here = import.meta.dirname, { chromium } = createRequire(process.env.TOOLS ?? '/opt/node-tools/node_modules/')('playwright');
const kinds = { '.html': 'text/html', '.js': 'text/javascript', '.glb': 'model/gltf-binary' };
const server = http.createServer((q, r) => fs.readFile(path.join(here, q.url.split('?')[0]), (e, b) => { r.writeHead(e ? 404 : 200, { 'content-type': kinds[path.extname(q.url)] ?? 'application/octet-stream' }); r.end(b); })).listen(8143);
const browser = await chromium.launch({ executablePath: process.env.CHROME ?? '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'] });
const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
await page.goto('http://127.0.0.1:8143/index.html'); await page.waitForFunction(() => window.ready);
const [, , what, name, ...rest] = process.argv, f = `/m/${name}.glb`;
if (what === 'reach') for (const c of rest) { const [clip, a, b] = c.split(':'); console.log(clip, JSON.stringify(await page.evaluate((v) => reach(...v), [f, clip, +a, +b]))); }
else {
  const [out, wide, look, ...poses] = rest, [y, d] = look.split(',').map(Number), hide = (process.env.HIDE ?? '').split(',').filter(Boolean);
  await page.evaluate(([l, c]) => shot(l, c), [poses.map((q, k) => { const [clip, t, ry] = q.split(':'); return { f, clip, t: +t, ry: +ry, hide, x: (k - (poses.length - 1) / 2) * wide }; }), { d, y: y + 0.6, ly: y, fov: 14, black: !!process.env.BLACK, bg: process.env.BLACK ? '#dddddd' : undefined }]);
  await page.screenshot({ path: out, type: 'jpeg', quality: 90 });
}
await browser.close(); server.close();
