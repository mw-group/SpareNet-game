// Serves the built sample on this computer only: node games/bumpcheck/open.mjs  →  http://127.0.0.1:37993/play/bumpcheck/
// Build it first: node tools/build.mjs games/bumpcheck/main.ts
// The page gets a few lines of its own in the corner: the time the graphics card takes for a frame (where the
// browser has a timer for that; else it says so and only the whole frame is timed), frames per second, and the
// size of the picture in dots.
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { extname, join, normalize, resolve } from 'node:path';
const ROOT = resolve(import.meta.dirname, '..', '..', 'dist') + '/';
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.wasm': 'application/wasm', '.bin': 'application/octet-stream', '.css': 'text/css', '.ttf': 'font/ttf', '.mp3': 'audio/mpeg' };

// Runs in the page before the game: every frame's drawing is put between the two ends of a timer of the card.
function meter() {
  const box = document.createElement('div');
  box.id = 'meter';
  box.style.cssText = 'position:fixed;right:10px;top:10px;z-index:99999;padding:8px 12px;border-radius:8px;background:rgba(20,18,16,.78);color:#fff;font:14px/1.6 ui-monospace,Menlo,monospace;white-space:pre;pointer-events:none';
  const put = () => { if (!box.isConnected && document.body) document.body.appendChild(box); };
  let gl = null, ext = null, two = false, open = null, waiting = [], gpu = [], frames = 0, since = performance.now(), last = performance.now(), worst = 0, depth = 0;
  const find = () => {
    const canvas = document.querySelector('canvas');
    if (!canvas) return;
    // Asking for a context a canvas already has gives that same one back; the other kind gives null.
    gl = canvas.getContext('webgl2'); two = !!gl;
    if (!gl) gl = canvas.getContext('webgl');
    if (gl) ext = gl.getExtension(two ? 'EXT_disjoint_timer_query_webgl2' : 'EXT_disjoint_timer_query');
  };
  const begin = () => {
    if (!ext || open) return;
    open = two ? gl.createQuery() : ext.createQueryEXT();
    if (two) gl.beginQuery(ext.TIME_ELAPSED_EXT, open); else ext.beginQueryEXT(ext.TIME_ELAPSED_EXT, open);
  };
  const end = () => {
    if (!open) return;
    if (two) gl.endQuery(ext.TIME_ELAPSED_EXT); else ext.endQueryEXT(ext.TIME_ELAPSED_EXT);
    waiting.push(open); open = null;
    // Answers come a few frames later.
    while (waiting.length) {
      const q = waiting[0];
      const ready = two ? gl.getQueryParameter(q, gl.QUERY_RESULT_AVAILABLE) : ext.getQueryObjectEXT(q, ext.QUERY_RESULT_AVAILABLE_EXT);
      if (!ready) break;
      const broken = gl.getParameter(ext.GPU_DISJOINT_EXT);
      const ns = two ? gl.getQueryParameter(q, gl.QUERY_RESULT) : ext.getQueryObjectEXT(q, ext.QUERY_RESULT_EXT);
      if (!broken) gpu.push(ns / 1e6);
      if (two) gl.deleteQuery(q); else ext.deleteQueryEXT(q);
      waiting.shift();
    }
  };
  const raf = window.requestAnimationFrame.bind(window);
  window.requestAnimationFrame = (fn) => raf((t) => {
    // Several callbacks may run in one frame: the timer goes round the outermost only.
    const outer = depth++ === 0;
    if (outer) {
      if (!gl) find();
      const now = performance.now(); worst = Math.max(worst, now - last); last = now; frames++;
      begin();
    }
    try { fn(t); } finally { depth--; if (outer) end(); }
    if (outer && performance.now() - since >= 500) {
      const now = performance.now(), fps = (frames * 1000) / (now - since), c = document.querySelector('canvas');
      const mid = gpu.length ? gpu.slice().sort((a, b) => a - b)[Math.floor(gpu.length / 2)] : null, top = gpu.length ? Math.max(...gpu) : null;
      window.__meter = { fps, frame: 1000 / Math.max(1, fps), worst, gpu: mid, gpuWorst: top, timer: !!ext, width: c ? c.width : 0, height: c ? c.height : 0 };
      box.textContent =
        (ext ? (mid === null ? '显卡每帧  等待数据…' : `显卡每帧  ${mid.toFixed(2)} 毫秒（最慢 ${top.toFixed(2)}）`) : '显卡计时  此浏览器不支持，下面只是整帧时间') +
        `\n帧数      ${fps.toFixed(0)}  每帧 ${(1000 / Math.max(1, fps)).toFixed(1)} 毫秒（最慢 ${worst.toFixed(1)}）` +
        `\n分辨率    ${c ? c.width + ' × ' + c.height : '?'}（屏幕倍率 ${window.devicePixelRatio}）`;
      put();
      frames = 0; since = now; worst = 0; gpu = [];
    }
  });
}

createServer(async (req, res) => {
  const path = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  if (!path.startsWith('/play/bumpcheck/')) { res.statusCode = 404; res.end('not found'); return; }
  let file = normalize(join(ROOT, path.slice(6)));
  if (!file.startsWith(ROOT)) { res.statusCode = 403; res.end(); return; }
  if (path.endsWith('/')) file = join(file, 'index.html');
  try {
    let body = await readFile(file);
    if (file.endsWith('index.html')) body = Buffer.from(String(body).replace('<head>', `<head><script>(${meter.toString()})();</script>`));
    res.setHeader('content-type', TYPES[extname(file)] ?? 'application/octet-stream'); res.setHeader('cache-control', 'no-store'); res.end(body);
  } catch { res.statusCode = 404; res.end('not found'); }
}).listen(37993, '127.0.0.1', () => console.log('http://127.0.0.1:37993/play/bumpcheck/'));
