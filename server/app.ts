// The game service API. One function, Request in and Response out, so the same code runs under
// Node (local development) and on Cloudflare Workers (production). All routes live under /api/.

import type { Db, Row, Value } from './db.ts';

export interface Deps {
  db: Db;
  /** Checks a sign-in token of the shared SpareNets account system. Null when the token is not valid. */
  verifyAccount?: (token: string) => Promise<{ id: string; email: string; name: string } | null>;
  /** Development only: sign in by e-mail alone, without the account system. Never set in production. */
  devLogin?: boolean;
  /** Two-letter country of the caller, when the platform knows it. */
  country?: (req: Request) => string | null;
  now?: () => Date;
}

export const INVITE_CREDIT_MICRO = 50_000_000;
/** Countries where sign-up is closed. Playing stays open everywhere. */
export const SIGNUP_BLOCKED = new Set(['CN']);
const SESSION_DAYS = 30;
const CATEGORIES = ['action', 'puzzle', 'arcade', 'platformer', 'shooter', 'casual', 'strategy', 'story'];

interface User { id: string; email: string; name: string; role: 'player' | 'creator' | 'admin'; banned_at: string | null }

class Fail extends Error {
  status: number;
  code: string;
  constructor(status: number, code: string, message: string) { super(message); this.status = status; this.code = code; }
}
const need = (ok: unknown, status: number, code: string, message: string): asserts ok => { if (!ok) throw new Fail(status, code, message); };

const json = (body: unknown, status = 200, headers: Record<string, string> = {}) =>
  new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', ...headers } });

const token = () => [...crypto.getRandomValues(new Uint8Array(32))].map((b) => b.toString(16).padStart(2, '0')).join('');
const slug = (text: string) => text.toLowerCase().normalize('NFKD').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 40);

function cookie(req: Request, name: string): string | null {
  for (const part of (req.headers.get('cookie') ?? '').split(';')) {
    const [k, ...v] = part.trim().split('=');
    if (k === name) return decodeURIComponent(v.join('='));
  }
  return null;
}

async function body(req: Request): Promise<Record<string, unknown>> {
  if (!req.headers.get('content-type')?.includes('application/json')) return {};
  const text = await req.text();
  need(text.length <= 64_000, 413, 'too_large', 'The request is too large.');
  try { const v = JSON.parse(text || '{}'); return v && typeof v === 'object' && !Array.isArray(v) ? v : {}; }
  catch { throw new Fail(400, 'bad_json', 'The request body is not valid JSON.'); }
}
const str = (v: unknown, max: number): string => (typeof v === 'string' ? v.trim().slice(0, max) : '');

/** What the site shows of a game. */
function publicGame(g: Row, extra: Row = {}) {
  return {
    id: g.id, title: g.title, blurb: g.blurb, category: g.category, orientation: g.orientation,
    cover: [g.cover_a, g.cover_b], status: g.status, featured: g.featured === 1, playable: g.playable === 1,
    minutes: g.minutes, plays: g.plays, likes: g.likes ?? 0, creator: g.creator ?? '', created: g.created_at,
    reviewNote: g.review_note ?? null, ...extra,
  };
}
const GAME_COLUMNS = `g.*, u.name as creator, (select count(*) from likes l where l.game_id = g.id) as likes`;

export async function handle(req: Request, deps: Deps): Promise<Response> {
  try {
    return await route(req, deps);
  } catch (e) {
    if (e instanceof Fail) return json({ error: e.code, message: e.message }, e.status);
    console.error('[api]', e);
    return json({ error: 'internal', message: 'Something went wrong on our side.' }, 500);
  }
}

async function route(req: Request, deps: Deps): Promise<Response> {
  const { db } = deps;
  const url = new URL(req.url);
  const path = url.pathname.replace(/\/+$/, '');
  const method = req.method;
  const now = (deps.now?.() ?? new Date()).toISOString();
  const is = (m: string, p: string) => method === m && path === p;
  const match = (m: string, pattern: RegExp) => (method === m ? pattern.exec(path) : null);
  let m: RegExpExecArray | null;

  // Writes must come from our own pages: a cookie alone is not enough.
  if (method !== 'GET' && method !== 'HEAD') {
    const origin = req.headers.get('origin');
    need(!origin || origin === url.origin || /^http:\/\/(127\.0\.0\.1|localhost):\d+$/.test(origin) && deps.devLogin, 403, 'bad_origin', 'This request did not come from the site.');
  }

  const sessionToken = cookie(req, 'mw_session');
  const me = sessionToken
    ? await db.get<User>(`select u.id, u.email, u.name, u.role, u.banned_at from sessions s join users u on u.id = s.user_id where s.token = ? and s.expires_at > ?`, sessionToken, now)
    : undefined;
  const user = me && !me.banned_at ? me : undefined;
  const signedIn = (): User => { need(user, 401, 'sign_in', 'Please sign in first.'); return user; };
  const creator = (): User => { const u = signedIn(); need(u.role !== 'player', 403, 'not_creator', 'Creating games is by invitation for now.'); return u; };
  const admin = (): User => { const u = signedIn(); need(u.role === 'admin', 403, 'not_admin', 'This page is for the company only.'); return u; };

  const startSession = async (userId: string) => {
    const t = token();
    const until = new Date(Date.parse(now) + SESSION_DAYS * 86_400_000).toISOString();
    await db.run(`insert into sessions(token, user_id, created_at, expires_at) values (?, ?, ?, ?)`, t, userId, now, until);
    const secure = url.protocol === 'https:' ? '; Secure' : '';
    return { 'set-cookie': `mw_session=${t}; Path=/; HttpOnly; SameSite=Lax; Max-Age=${SESSION_DAYS * 86_400}${secure}` };
  };
  /** Find the local user for an account, creating it on first sign-in. */
  const enter = async (account: { id: string; email: string; name: string }) => {
    const known = await db.get<User>(`select id, email, name, role, banned_at from users where id = ?`, account.id);
    if (known) { need(!known.banned_at, 403, 'banned', 'This account has been suspended.'); return known; }
    const country = deps.country?.(req) ?? null;
    need(!country || !SIGNUP_BLOCKED.has(country), 403, 'region', 'Sign-up is not available in your region yet. You can still play every game.');
    await db.run(`insert into users(id, email, name, role, country, created_at) values (?, ?, ?, 'player', ?, ?)`, account.id, account.email, account.name || account.email.split('@')[0], country, now);
    return (await db.get<User>(`select id, email, name, role, banned_at from users where id = ?`, account.id))!;
  };
  const balance = async (userId: string) => Number((await db.get(`select coalesce(sum(delta_micro), 0) as n from credit_ledger where user_id = ?`, userId))!.n);

  // ───── account ─────

  if (is('GET', '/api/me')) {
    if (!user) return json({ user: null, devLogin: !!deps.devLogin });
    return json({ user: { id: user.id, email: user.email, name: user.name, role: user.role, creditMicro: user.role === 'player' ? 0 : await balance(user.id) }, devLogin: !!deps.devLogin });
  }
  if (is('POST', '/api/auth/session')) {
    need(deps.verifyAccount, 501, 'no_accounts', 'Account sign-in is not set up on this server.');
    const account = await deps.verifyAccount(str((await body(req)).token, 4096));
    need(account, 401, 'bad_token', 'The sign-in has expired. Please sign in again.');
    const u = await enter(account);
    return json({ ok: true, role: u.role }, 200, await startSession(u.id));
  }
  if (is('POST', '/api/auth/dev-login')) {
    need(deps.devLogin, 404, 'not_found', 'Not found.');
    const email = str((await body(req)).email, 200).toLowerCase();
    need(/^[^@\s]+@[^@\s]+$/.test(email), 400, 'bad_email', 'That is not an e-mail address.');
    const known = await db.get<Row>(`select id from users where email = ?`, email);
    const u = await enter({ id: known ? String(known.id) : 'dev-' + slug(email), email, name: email.split('@')[0] });
    return json({ ok: true, role: u.role }, 200, await startSession(u.id));
  }
  if (is('POST', '/api/auth/logout')) {
    if (sessionToken) await db.run(`delete from sessions where token = ?`, sessionToken);
    return json({ ok: true }, 200, { 'set-cookie': 'mw_session=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0' });
  }
  if (is('POST', '/api/invites/redeem')) {
    const u = signedIn();
    const code = str((await body(req)).code, 64);
    const inv = await db.get<Row>(`select * from invites where code = ?`, code);
    need(inv && !inv.used_by, 400, 'bad_invite', 'This invitation code is not valid or was already used.');
    need(!inv.email || String(inv.email).toLowerCase() === u.email.toLowerCase(), 400, 'bad_invite', 'This invitation was sent to another e-mail address.');
    // The update is the lock: only one request can turn used_by from null.
    const won = await db.run(`update invites set used_by = ?, used_at = ? where code = ? and used_by is null`, u.id, now, code);
    need(won === 1, 400, 'bad_invite', 'This invitation code was already used.');
    if (u.role === 'player') await db.run(`update users set role = 'creator' where id = ?`, u.id);
    await db.run(`insert into credit_ledger(user_id, delta_micro, reason, ref, at) values (?, ?, 'invite', ?, ?)`, u.id, Number(inv.credit_micro), code, now);
    return json({ ok: true, creditMicro: await balance(u.id) });
  }

  // ───── games, for everyone ─────

  if (is('GET', '/api/games')) {
    const where = [`g.status = 'listed'`];
    const params: Value[] = [];
    const category = url.searchParams.get('category');
    if (category && CATEGORIES.includes(category)) { where.push('g.category = ?'); params.push(category); }
    const q = (url.searchParams.get('q') ?? '').trim().slice(0, 60);
    if (q) { where.push(`(g.title like ? escape '\\' or g.blurb like ? escape '\\')`); const like = '%' + q.replace(/[\\%_]/g, '\\$&') + '%'; params.push(like, like); }
    if (url.searchParams.get('featured') === '1') where.push('g.featured = 1');
    const order = { popular: 'g.plays desc, g.created_at desc', new: 'g.created_at desc', liked: 'likes desc, g.plays desc' }[url.searchParams.get('sort') ?? 'popular'] ?? 'g.plays desc';
    const limit = Math.min(100, Math.max(1, Number(url.searchParams.get('limit')) || 60));
    const rows = await db.all(`select ${GAME_COLUMNS} from games g join users u on u.id = g.owner_id where ${where.join(' and ')} order by ${order} limit ${limit}`, ...params);
    return json({ games: rows.map((g) => publicGame(g)) });
  }
  if ((m = match('GET', /^\/api\/games\/([a-z0-9-]+)$/))) {
    const g = await db.get(`select ${GAME_COLUMNS} from games g join users u on u.id = g.owner_id where g.id = ?`, m[1]);
    // An unlisted game is visible to its owner and to the company only.
    need(g && (g.status === 'listed' || (user && (user.id === g.owner_id || user.role === 'admin'))), 404, 'no_game', 'This game does not exist.');
    const mine = user ? {
      liked: !!(await db.get(`select 1 as x from likes where user_id = ? and game_id = ?`, user.id, m[1])),
      favorite: !!(await db.get(`select 1 as x from favorites where user_id = ? and game_id = ?`, user.id, m[1])),
    } : { liked: false, favorite: false };
    return json({ game: publicGame(g, mine) });
  }
  if ((m = match('GET', /^\/api\/games\/([a-z0-9-]+)\/rank$/))) {
    const board = str(url.searchParams.get('board'), 32) || 'main';
    const rows = await db.all(`select u.name, s.score, s.at from scores s join users u on u.id = s.user_id where s.game_id = ? and s.board = ? order by s.score desc, s.at asc limit 50`, m[1], board);
    return json({ rank: rows });
  }
  if ((m = match('POST', /^\/api\/games\/([a-z0-9-]+)\/play$/))) {
    const hit = await db.run(`update games set plays = plays + 1 where id = ? and status = 'listed'`, m[1]);
    need(hit === 1, 404, 'no_game', 'This game does not exist.');
    await db.run(`insert into plays(game_id, user_id, at) values (?, ?, ?)`, m[1], user?.id ?? null, now);
    return json({ ok: true });
  }
  if ((m = match('POST', /^\/api\/games\/([a-z0-9-]+)\/score$/))) {
    const u = signedIn();
    const b = await body(req);
    const score = Math.floor(Number(b.score));
    const board = str(b.board, 32) || 'main';
    need(Number.isFinite(score) && score >= 0 && score <= 1e12, 400, 'bad_score', 'That score is not valid.');
    need(await db.get(`select 1 as x from games where id = ? and status = 'listed'`, m[1]), 404, 'no_game', 'This game does not exist.');
    await db.run(`insert into scores(game_id, user_id, board, score, at) values (?, ?, ?, ?, ?)
      on conflict(game_id, user_id, board) do update set score = excluded.score, at = excluded.at where excluded.score > scores.score`, m[1], u.id, board, score, now);
    const best = await db.get(`select score from scores where game_id = ? and user_id = ? and board = ?`, m[1], u.id, board);
    return json({ ok: true, best: best!.score });
  }
  if ((m = /^\/api\/games\/([a-z0-9-]+)\/(like|favorite)$/.exec(path)) && (method === 'POST' || method === 'DELETE')) {
    const u = signedIn();
    const table = m[2] === 'like' ? 'likes' : 'favorites';
    need(await db.get(`select 1 as x from games where id = ? and status = 'listed'`, m[1]), 404, 'no_game', 'This game does not exist.');
    if (method === 'POST') await db.run(`insert or ignore into ${table}(user_id, game_id, at) values (?, ?, ?)`, u.id, m[1], now);
    else await db.run(`delete from ${table} where user_id = ? and game_id = ?`, u.id, m[1]);
    const n = await db.get(`select count(*) as n from likes where game_id = ?`, m[1]);
    return json({ ok: true, likes: n!.n });
  }
  if (is('GET', '/api/favorites')) {
    const u = signedIn();
    const rows = await db.all(`select ${GAME_COLUMNS} from favorites f join games g on g.id = f.game_id join users u on u.id = g.owner_id where f.user_id = ? and g.status = 'listed' order by f.at desc`, u.id);
    return json({ games: rows.map((g) => publicGame(g)) });
  }

  // ───── studio, for creators ─────

  if (is('GET', '/api/studio/games')) {
    const u = creator();
    const rows = await db.all(`select ${GAME_COLUMNS} from games g join users u on u.id = g.owner_id where g.owner_id = ? order by g.updated_at desc`, u.id);
    return json({ games: rows.map((g) => publicGame(g)) });
  }
  if (is('POST', '/api/studio/games')) {
    const u = creator();
    const b = await body(req);
    const idea = str(b.idea, 2000);
    need(idea.length >= 4, 400, 'no_idea', 'Describe the game in a sentence first.');
    need(await balance(u.id) > 0, 402, 'no_credit', 'Your creation credit is used up.');
    const title = str(b.title, 60) || idea.split(/[.。!！?？\n]/)[0].slice(0, 40);
    const category = CATEGORIES.includes(str(b.category, 20)) ? str(b.category, 20) : 'casual';
    const orientation = b.orientation === 'landscape' ? 'landscape' : 'portrait';
    let id = slug(title) || 'game';
    if (await db.get(`select 1 as x from games where id = ?`, id)) id = `${id}-${token().slice(0, 6)}`;
    await db.run(`insert into games(id, owner_id, title, blurb, category, orientation, cover_a, cover_b, created_at, updated_at) values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
      id, u.id, title, '', category, orientation, '#2a1f6b', '#0b0c10', now, now);
    await db.run(`insert into versions(game_id, n, prompt, created_at) values (?, 1, ?, ?)`, id, idea, now);
    // The job is only queued here. A worker with model access picks it up; this server never calls a model itself.
    await db.run(`insert into jobs(user_id, game_id, kind, created_at, updated_at) values (?, ?, 'generate', ?, ?)`, u.id, id, now, now);
    const job = await db.get(`select id from jobs where game_id = ? order by id desc limit 1`, id);
    return json({ ok: true, id, job: job!.id }, 201);
  }
  if ((m = match('GET', /^\/api\/studio\/jobs\/(\d+)$/))) {
    const u = creator();
    const job = await db.get(`select id, game_id, kind, status, step, error, updated_at from jobs where id = ? and user_id = ?`, Number(m[1]), u.id);
    need(job, 404, 'no_job', 'This job does not exist.');
    return json({ job });
  }
  if ((m = match('POST', /^\/api\/studio\/games\/([a-z0-9-]+)\/submit$/))) {
    const u = creator();
    const g = await db.get(`select status, playable from games where id = ? and owner_id = ?`, m[1], u.id);
    need(g, 404, 'no_game', 'This game does not exist.');
    need(g.playable === 1, 400, 'not_built', 'The game has to be built before it can be reviewed.');
    need(g.status === 'draft' || g.status === 'rejected' || g.status === 'unlisted', 400, 'bad_status', 'This game is already in review or listed.');
    await db.run(`update games set status = 'review', review_note = null, updated_at = ? where id = ?`, now, m[1]);
    return json({ ok: true });
  }
  if ((m = match('POST', /^\/api\/studio\/games\/([a-z0-9-]+)\/unlist$/))) {
    const u = creator();
    const hit = await db.run(`update games set status = 'unlisted', featured = 0, updated_at = ? where id = ? and owner_id = ? and status = 'listed'`, now, m[1], u.id);
    need(hit === 1, 400, 'bad_status', 'Only a listed game can be taken down.');
    return json({ ok: true });
  }
  if (is('GET', '/api/studio/credit')) {
    const u = creator();
    const rows = await db.all(`select delta_micro, reason, ref, at from credit_ledger where user_id = ? order by id desc limit 200`, u.id);
    return json({ balanceMicro: await balance(u.id), ledger: rows });
  }
  if (is('GET', '/api/studio/earnings')) {
    const u = creator();
    const rows = await db.all(`select e.game_id, g.title, e.source, e.gross_micro, e.share_micro, e.at from earnings_ledger e join games g on g.id = e.game_id where e.user_id = ? order by e.id desc limit 200`, u.id);
    const total = await db.get(`select coalesce(sum(share_micro), 0) as n from earnings_ledger where user_id = ?`, u.id);
    return json({ unpaidMicro: total!.n, ledger: rows });
  }
  if (is('GET', '/api/studio/assets')) {
    const u = creator();
    const rows = await db.all(`select a.id, a.name, a.kind, a.bytes, a.created_at, (select count(*) from game_assets ga where ga.asset_id = a.id) as used from assets a where a.owner_id = ? order by a.id desc`, u.id);
    return json({ assets: rows });
  }

  // ───── company admin ─────

  if (is('GET', '/api/admin/overview')) {
    admin();
    const n = async (sql: string) => Number((await db.get(sql))!.n);
    return json({
      review: await n(`select count(*) as n from games where status = 'review'`),
      listed: await n(`select count(*) as n from games where status = 'listed'`),
      creators: await n(`select count(*) as n from users where role = 'creator'`),
      players: await n(`select count(*) as n from users where role = 'player'`),
      plays: await n(`select coalesce(sum(plays), 0) as n from games`),
    });
  }
  if (is('GET', '/api/admin/games')) {
    admin();
    const status = url.searchParams.get('status');
    const rows = status
      ? await db.all(`select ${GAME_COLUMNS} from games g join users u on u.id = g.owner_id where g.status = ? order by g.updated_at desc`, status)
      : await db.all(`select ${GAME_COLUMNS} from games g join users u on u.id = g.owner_id order by g.updated_at desc`);
    return json({ games: rows.map((g) => publicGame(g)) });
  }
  if ((m = match('POST', /^\/api\/admin\/games\/([a-z0-9-]+)\/review$/))) {
    const a = admin();
    const b = await body(req);
    const verdict = b.verdict === 'approve' ? 'approve' : b.verdict === 'reject' ? 'reject' : null;
    need(verdict, 400, 'bad_verdict', 'Choose approve or reject.');
    const note = str(b.note, 500);
    need(verdict === 'approve' || note, 400, 'no_reason', 'A rejection needs a reason the creator can act on.');
    const hit = await db.run(`update games set status = ?, review_note = ?, updated_at = ? where id = ? and status = 'review'`, verdict === 'approve' ? 'listed' : 'rejected', note || null, now, m[1]);
    need(hit === 1, 400, 'bad_status', 'This game is not waiting for review.');
    await db.run(`insert into reviews(game_id, verdict, by_kind, by_id, note, at) values (?, ?, 'admin', ?, ?, ?)`, m[1], verdict, a.id, note || null, now);
    return json({ ok: true });
  }
  if ((m = match('POST', /^\/api\/admin\/games\/([a-z0-9-]+)\/status$/))) {
    admin();
    const to = (await body(req)).status;
    need(to === 'listed' || to === 'unlisted', 400, 'bad_status', 'Choose listed or unlisted.');
    const from = to === 'listed' ? 'unlisted' : 'listed';
    const hit = await db.run(`update games set status = ?, featured = case when ? = 'unlisted' then 0 else featured end, updated_at = ? where id = ? and status = ?`, to, to, now, m[1], from);
    need(hit === 1, 400, 'bad_status', `Only a game that is ${from} can be changed this way.`);
    return json({ ok: true });
  }
  if ((m = match('POST', /^\/api\/admin\/games\/([a-z0-9-]+)\/featured$/))) {
    admin();
    const on = (await body(req)).on === true;
    const hit = await db.run(`update games set featured = ?, updated_at = ? where id = ? and status = 'listed'`, on ? 1 : 0, now, m[1]);
    need(hit === 1, 400, 'bad_status', 'Only a listed game can be recommended.');
    return json({ ok: true });
  }
  if (is('GET', '/api/admin/creators')) {
    admin();
    const creators = await db.all(`select u.id, u.email, u.name, u.created_at, u.banned_at,
      (select count(*) from games g where g.owner_id = u.id) as games,
      (select coalesce(sum(delta_micro), 0) from credit_ledger c where c.user_id = u.id) as credit_micro
      from users u where u.role = 'creator' order by u.created_at desc`);
    const invites = await db.all(`select code, email, credit_micro, created_at, used_at from invites order by created_at desc limit 200`);
    return json({ creators, invites });
  }
  if (is('POST', '/api/admin/invites')) {
    const a = admin();
    const email = str((await body(req)).email, 200).toLowerCase();
    need(!email || /^[^@\s]+@[^@\s]+$/.test(email), 400, 'bad_email', 'That is not an e-mail address.');
    const code = token().slice(0, 16);
    await db.run(`insert into invites(code, email, credit_micro, created_by, created_at) values (?, ?, ?, ?, ?)`, code, email || null, INVITE_CREDIT_MICRO, a.id, now);
    return json({ ok: true, code }, 201);
  }

  throw new Fail(404, 'not_found', 'Not found.');
}
