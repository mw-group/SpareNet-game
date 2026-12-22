import { createReadStream, existsSync, statSync } from 'node:fs';
import { dirname, extname, join, normalize, resolve, sep } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import tailwindcss from '@tailwindcss/vite';
import react from '@vitejs/plugin-react';
import { defineConfig, type Plugin } from 'vite';

const here = dirname(fileURLToPath(import.meta.url));
// Built games live in ../dist/<name>, produced by tools/build.mjs.
const games = resolve(here, '..', 'dist');

const TYPES: Record<string, string> = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.json': 'application/json', '.css': 'text/css',
  '.wasm': 'application/wasm', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp',
  '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg', '.wav': 'audio/wav', '.ttf': 'font/ttf',
};

/**
 * Serves built games at /play/<name>/ during local development.
 * In production games are served from their own domain, never from the site's.
 */
function localGames(): Plugin {
  return {
    name: 'local-games',
    configureServer(server) {
      server.middlewares.use('/play', (req, res, next) => {
        let path = decodeURIComponent((req.url ?? '/').split('?')[0]);
        if (path.endsWith('/')) path += 'index.html';
        const file = normalize(join(games, path));
        if (!file.startsWith(games + sep)) { res.statusCode = 403; res.end(); return; }
        if (!existsSync(file) || !statSync(file).isFile()) {
          // The game page shows its own "not built yet" notice when this is 404.
          if (path.endsWith('index.html')) { res.statusCode = 404; res.end('not built'); return; }
          next();
          return;
        }
        res.setHeader('content-type', TYPES[extname(file)] ?? 'application/octet-stream');
        res.setHeader('cache-control', 'no-store');
        createReadStream(file).pipe(res);
      });
    },
  };
}

/**
 * Runs the API inside this development server at /api/, with its data in ../.data/game.db.
 * The server code is loaded by Node itself, not bundled, so it stays exactly what production runs.
 */
function localApi(): Plugin {
  return {
    name: 'local-api',
    async configureServer(server) {
      const { devApi } = await import(/* @vite-ignore */ pathToFileURL(resolve(here, '..', 'server', 'dev.ts')).href);
      const api = await devApi();
      server.middlewares.use('/api', (req, res) => { void api(req, res, '/api' + (req.url ?? '/')); });
    },
  };
}

export default defineConfig({
  plugins: [react(), tailwindcss(), localGames(), localApi()],
});
