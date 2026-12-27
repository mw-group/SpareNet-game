// Serves games from the bucket game-builds.
//
//   /<game>/               → redirects to the published version
//   /<game>/cover.png      → redirects to that file of the published version
//   /<game>/<version>/...  → one file of one build; a build never changes, so browsers may keep it
//
// The published version is the text in the object <game>/current. Publishing and rolling back
// only change that object.
//
// The engine files that the games run on lie in the same bucket below ".engine/". No address leads there, because the
// name of a game never begins with a dot; only the gate hands them out, against a pass.
//
//   /config.json, /<game>/config.json  → settings, asked for by every game (engine/cocos/config.ts)
//   /gate/...                          → what the platform decides and keeps for a play (server/gate.ts)
//   /net/...                           → rooms for playing together (net.ts)
//   /live/...                          → watching a player live (live.ts)

import { gate, rotate, sweep } from '../../../server/gate';
import { openD1 } from '../../shared/d1';
import { live, type LiveEnv } from './live';
import { net, type NetEnv } from './net';
export { LiveShow } from './live';
export { NetRoom } from './net';

interface Env extends NetEnv, LiveEnv {
  BUILDS: R2Bucket;
  SITE_ORIGINS: string;
  /** The text of config.json; release.mjs fills it in. */
  CONFIG: string;
  DB: D1Database;
  /** Signing keys are stored encrypted with it. Once set it must never change. Without it the gate answers 503. */
  GATE_MASTER?: string;
}

// An engine file never changes under its name, so the last ones asked for stay in memory. A file that is not there is asked for again.
const engines = new Map<string, string>();
async function engineFile(env: Env, file: string): Promise<string | null> {
  const have = engines.get(file);
  if (have !== undefined) return have;
  if (!/^[a-f0-9]{8,40}((\.m\d*)?\.js|\.mixes\.json)$/.test(file)) return null;
  const text = (await (await env.BUILDS.get(`.engine/${file}`))?.text()) ?? null;
  if (text !== null) { if (engines.size >= 6) engines.clear(); engines.set(file, text); }
  return text;
}

const plain = (status: number, text: string, headers: HeadersInit = {}) => new Response(text, { status, headers });

async function serve(req: Request, env: Env): Promise<Response> {
  if (req.method !== 'GET' && req.method !== 'HEAD') return plain(405, 'method not allowed', { allow: 'GET, HEAD' });
  const url = new URL(req.url);
  // A game asks for "../config.json"; online the folder above it is the game's own, because of the version in the address.
  if (/^(\/[a-z0-9-]+)?\/config\.json$/.test(url.pathname)) return plain(200, env.CONFIG, { 'content-type': 'application/json', 'cache-control': 'public, max-age=300' });
  const match = /^\/([a-z0-9][a-z0-9-]{0,63})(?:\/([a-z0-9][a-z0-9-]{0,63}))?(?:\/(.*))?$/.exec(url.pathname);
  if (!match) return plain(404, 'not found');
  const [, game, version, rest] = match;

  if (!version) {
    const current = await env.BUILDS.get(`${game}/current`);
    if (!current) return plain(404, 'not built');
    return plain(302, '', { location: `/${game}/${(await current.text()).trim()}/${rest ?? ''}${url.search}`, 'cache-control': 'no-store' });
  }
  // Relative links inside the game need the closing slash.
  if (rest === undefined) return plain(301, '', { location: `${url.pathname}/${url.search}` });

  let path: string;
  try { path = decodeURIComponent(rest) || 'index.html'; } catch { return plain(400, 'bad address'); }
  const object = await env.BUILDS.get(`${game}/${version}/${path}`, { onlyIf: req.headers });
  if (!object) return plain(404, 'not found');

  const headers = new Headers();
  object.writeHttpMetadata(headers);
  headers.set('etag', object.httpEtag);
  headers.set('cache-control', 'public, max-age=31536000, immutable');
  // No body: the browser already has this file.
  if (!('body' in object)) return new Response(null, { status: 304, headers });
  headers.set('content-length', String(object.size));
  // Files that shrink well were compressed before the upload (upload.mjs) and go out as they are stored.
  return new Response(req.method === 'HEAD' ? null : object.body, { headers, encodeBody: headers.has('content-encoding') ? 'manual' : 'automatic' });
}

export default {
  async fetch(req, env) {
    const { pathname } = new URL(req.url);
    // Rooms and live shows answer with streams and WebSockets, which must not be wrapped in a new answer.
    if (pathname.startsWith('/net/')) return net(req, env);
    if (pathname.startsWith('/live/')) return live(req, env);
    // The gate sets its own headers for caching and for other addresses.
    if (pathname.startsWith('/gate/')) return gate(req, { db: openD1(env.DB), master: env.GATE_MASTER ?? '', engine: (file) => engineFile(env, file) });
    const res = await serve(req, env);
    const headers = new Headers(res.headers);
    const origins = env.SITE_ORIGINS.split(' ');
    headers.set('content-security-policy', `frame-ancestors ${env.SITE_ORIGINS}`);
    headers.set('x-content-type-options', 'nosniff');
    headers.set('x-robots-tag', 'noindex');
    // Lets the site check that a game exists before it shows the start button.
    const origin = req.headers.get('origin');
    if (origin && origins.includes(origin)) headers.set('access-control-allow-origin', origin);
    headers.append('vary', 'origin');
    return new Response(res.body, { status: res.status, headers, encodeBody: headers.has('content-encoding') ? 'manual' : 'automatic' });
  },
  async scheduled(_event, env) {
    const db = openD1(env.DB);
    await sweep(db, new Date());
    if (env.GATE_MASTER) await rotate({ db, master: env.GATE_MASTER });
  },
} satisfies ExportedHandler<Env>;
