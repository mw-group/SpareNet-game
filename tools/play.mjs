#!/usr/bin/env node
// Serve a built game on this computer only, to try it in a browser.
//
//   node tools/play.mjs <name> [--port 8080]
//
// Serves dist/<name>. Stop with Ctrl+C.

import { createReadStream, existsSync, statSync } from 'node:fs';
import { createServer } from 'node:http';
import { dirname, extname, join, normalize, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const portAt = args.indexOf('--port');
const port = portAt >= 0 ? Number(args.splice(portAt, 2)[1]) : 8080;
const name = args[0];
const dir = name ? join(root, 'dist', name) : '';
if (!name || !existsSync(join(dir, 'index.html'))) {
  console.error('play: usage: node tools/play.mjs <name> [--port 8080]');
  if (name) console.error(`play: ${join(dir, 'index.html')} not found. Build it first: node tools/build.mjs games/${name}/main.ts`);
  process.exit(1);
}

const TYPES = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json',
  '.css': 'text/css', '.wasm': 'application/wasm', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp',
  '.svg': 'image/svg+xml', '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg', '.wav': 'audio/wav', '.ttf': 'font/ttf', '.bin': 'application/octet-stream',
};

const server = createServer((req, res) => {
  let path = decodeURIComponent((req.url ?? '/').split('?')[0]);
  if (path.endsWith('/')) path += 'index.html';
  const file = normalize(join(dir, path));
  // Never serve anything outside the game folder.
  if (file !== dir && !file.startsWith(dir + sep)) {
    res.writeHead(403).end();
    return;
  }
  if (!existsSync(file) || !statSync(file).isFile()) {
    res.writeHead(404).end();
    return;
  }
  res.writeHead(200, { 'content-type': TYPES[extname(file)] ?? 'application/octet-stream', 'cache-control': 'no-store' });
  createReadStream(file).pipe(res);
});

server.on('error', (error) => {
  console.error(error.code === 'EADDRINUSE' ? `play: port ${port} is in use. Try: node tools/play.mjs ${name} --port ${port + 1}` : `play: ${error.message}`);
  process.exit(1);
});
// 127.0.0.1 only: the game is not reachable from other machines.
server.listen(port, '127.0.0.1', () => {
  console.log(`play: ${name} → http://127.0.0.1:${port}/   (Ctrl+C to stop)`);
});
