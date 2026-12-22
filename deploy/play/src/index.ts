// Serves games from the bucket game-builds.
//
//   /<game>/               → redirects to the published version
//   /<game>/cover.png      → redirects to that file of the published version
//   /<game>/<version>/...  → one file of one build; a build never changes, so browsers may keep it
//
// The published version is the text in the object <game>/current. Publishing and rolling back
// only change that object.

interface Env {
  BUILDS: R2Bucket;
  SITE_ORIGINS: string;
}

const plain = (status: number, text: string, headers: HeadersInit = {}) => new Response(text, { status, headers });

async function serve(req: Request, env: Env): Promise<Response> {
  if (req.method !== 'GET' && req.method !== 'HEAD') return plain(405, 'method not allowed', { allow: 'GET, HEAD' });
  const url = new URL(req.url);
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
  return new Response(req.method === 'HEAD' ? null : object.body, { headers });
}

export default {
  async fetch(req, env) {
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
    return new Response(res.body, { status: res.status, headers });
  },
} satisfies ExportedHandler<Env>;
