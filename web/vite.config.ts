import { createReadStream, existsSync, statSync } from 'node:fs';
import { createGzip } from 'node:zlib';
import { dirname, extname, join, normalize, resolve, sep } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import tailwindcss from '@tailwindcss/vite';
import react from '@vitejs/plugin-react';
import { defineConfig, loadEnv, type Plugin } from 'vite';

const here = dirname(fileURLToPath(import.meta.url));
// Built games live in ../dist/<name>, produced by tools/build.mjs.
const games = resolve(here, '..', 'dist');

const TYPES: Record<string, string> = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.json': 'application/json', '.css': 'text/css',
  '.wasm': 'application/wasm', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp',
  '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg', '.wav': 'audio/wav', '.ttf': 'font/ttf',
};

/** File kinds of a built game that are worth compressing on the way to the player. */
const PACKED = new Set(['.js', '.mjs', '.json', '.html', '.css', '.bin', '.wav', '.ttf', '.otf', '.svg', '.txt', '.cconb', '.ccon']);

/**
 * Serves built games at /play/<name>/ during local development.
 * In production games are served from their own domain, never from the site's.
 */
function localGames(env: Record<string, string>): Plugin {
  // What every game asks the play address for (engine/cocos/ads.ts): who shows advertising inside games.
  // and where a game opened on its own sends its statistics (engine/cocos/analytics.ts).
  const config = {
    analytics: { url: '/api/track' },
    // Where a game asks the platform while it runs (server/gate.ts).
    gate: { url: '/gate' },
    ...(env.VITE_AD_PROVIDER === 'adsense' && env.VITE_ADSENSE_CLIENT
      ? { ads: { provider: 'adsense', client: env.VITE_ADSENSE_CLIENT, test: env.VITE_AD_TEST === 'on', frequency: env.VITE_AD_FREQUENCY || '120s' } }
      : {}),
  };
  return {
    name: 'local-games',
    configureServer(server) {
      server.middlewares.use('/play', (req, res, next) => {
        let path = decodeURIComponent((req.url ?? '/').split('?')[0]);
        if (path === '/config.json') { res.setHeader('content-type', TYPES['.json']); res.setHeader('cache-control', 'no-store'); res.end(JSON.stringify(config)); return; }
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
        // Sent compressed, as the public play address must do too: scripts, data, models (.bin), fonts and WAV sound
        // shrink to a half or less. Pictures and MP3 are compressed already and go as they are.
        if (PACKED.has(extname(file).toLowerCase()) && /\bgzip\b/.test(String(req.headers['accept-encoding'] ?? ''))) {
          res.setHeader('content-encoding', 'gzip');
          res.setHeader('vary', 'accept-encoding');
          createReadStream(file).pipe(createGzip()).pipe(res);
          return;
        }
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
      server.middlewares.use('/gate', (req, res) => { void api(req, res, '/gate' + (req.url ?? '/')); });
      // Rooms for playing together, kept in this program's memory (see server/relay.ts).
      const { relay, showRelay } = await import(/* @vite-ignore */ pathToFileURL(resolve(here, '..', 'server', 'relay.ts')).href);
      const rooms = relay();
      server.middlewares.use('/net', (req, res) => { void rooms(req, res, req.url ?? '/'); });
      // Watching a player live (see server/shows.ts).
      const live = showRelay();
      server.middlewares.use('/live', (req, res) => { void live(req, res, req.url ?? '/'); });
    },
  };
}

/**
 * The drawn default faces come from the react-nice-avatar package. The site must also run where that package
 * has not been installed yet, so pages import "virtual:faces": the package when it is there, nothing when not.
 */
function faces(): Plugin {
  const there = existsSync(join(dirname(fileURLToPath(import.meta.url)), 'node_modules', 'react-nice-avatar', 'package.json'));
  return {
    name: 'faces',
    resolveId(id) { return id === 'virtual:faces' ? '\0faces' : undefined; },
    load(id) {
      if (id !== '\0faces') return undefined;
      return there ? `export { default, genConfig } from 'react-nice-avatar';` : `export default null; export const genConfig = null;`;
    },
  };
}

/**
 * Tells Google whose site this is: with an AdSense publisher id in the settings (web/.env.local), every page
 * carries it in its head, as a mark and as the AdSense script itself (the snippet the AdSense account hands out).
 * AdSense reads either to confirm the owner before it reviews the site.
 */
function adsenseOwner(env: Record<string, string>): Plugin {
  const client = env.VITE_AD_PROVIDER === 'adsense' && /^ca-pub-\d{6,20}$/.test(env.VITE_ADSENSE_CLIENT ?? '') ? env.VITE_ADSENSE_CLIENT : '';
  return {
    name: 'adsense-owner',
    transformIndexHtml: () => (client ? [
      { tag: 'meta', attrs: { name: 'google-adsense-account', content: client }, injectTo: 'head' },
      { tag: 'script', attrs: { async: true, src: 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=' + client, crossorigin: 'anonymous' }, injectTo: 'head' },
    ] : []),
  };
}

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, here, 'VITE_');
  return { plugins: [react(), tailwindcss(), faces(), adsenseOwner(env), localGames(env), localApi()] };
});
