// The gate: the few moments of a play at which a game asks the platform. A game's files can be copied and changed
// by anyone, so what must be right is decided here: who plays, from which address, and what is kept for them.
// This file knows the rules and nothing about where it runs. Two places use it:
// - server/dev.ts, inside the development server, at /gate/;
// - the play service online (deploy/play), at /gate/ of the address the games are served from.
// The engine side is engine/cocos/gate.ts. No Node imports: only the Db interface and the web's own crypto.
//
// A check that fails is answered plainly (a status and a short code) and counted in game_gate_reports.
// Nothing here ever hands a game wrong data on purpose.

import type { Db } from './db.ts';

export interface GateDeps {
  db: Db;
  /** The one secret a person puts into the service, once. Signing keys are stored encrypted with it. */
  master: string;
  /** Development only: pages on this machine may call the gate from any port. */
  local?: boolean;
  ip?: (req: Request) => string | null;
  now?: () => Date;
  /** Where the content of games is read from. Without it: the table game_content. */
  content?: ContentSource;
  /**
   * The engine files that games without an engine of their own fetch (docs/引擎保护方案.md): the text of
   * "<hash>.js", of "<hash>.m.js", the one with short names, of "<hash>.m<n>.js", the mixed ones, and of their list
   * "<hash>.mixes.json"; null when there is none. Without it no engine is given here.
   */
  engine?: (file: string) => Promise<string | null>;
}

/** What a set of content is, without its entries: the part of it a game may know from the start. */
/**
 * `line`: entries open as the player gets on. `group`: the entries of one batch open together, and winning any of
 * them opens the next batch. `ahead` above 1: that many entries beyond the number won are open, in any order.
 */
export interface SetInfo { kind: 'list' | 'one'; count: number; batch: number; line: boolean; group?: boolean; ahead?: number; index: unknown[] | null; limits: unknown }
/** Content that is kept for games (tools/content.mjs makes it from a game's content/ folder). */
export interface ContentSource {
  sets(game: string, version: string): Promise<Record<string, SetInfo>>;
  /** One part of a set as JSON text: a list of entries, or the one piece. Null when there is none. */
  part(game: string, version: string, set: string, part: number): Promise<string | null>;
}

/** What staff can change, with the standard values. server/app.ts shows these on the settings page. */
export const GATE_SETTINGS: Record<string, { kind: 'number' | 'origins' | 'text'; value: string; min?: number; max?: number }> = {
  // Other addresses whose pages may call the gate, separated by commas. The address the games are served from always may.
  gate_origins: { kind: 'origins', value: '' },
  // How long one token is good for. A running game gets a new one by itself.
  gate_token_minutes: { kind: 'number', value: '120', min: 10, max: 1440 },
  // A new signing key every so many hours, counted from 0:00 Japan time, and how long the one before stays good.
  gate_rotate_hours: { kind: 'number', value: '24', min: 1, max: 720 },
  gate_overlap_hours: { kind: 'number', value: '24', min: 1, max: 720 },
  // The engine file of games that have none of their own. How long one pass for it is good for; a page keeps its
  // pass and asks with the same address until then, so the browser fetches the file once in that time.
  gate_engine_minutes: { kind: 'number', value: '120', min: 10, max: 1440 },
  // Ways back when something is wrong with it: "names" gives the file that only has short names, without the
  // heavier layers; "plain" gives the file as it was built; "off" gives the file to whoever asks, without looking
  // at the pass. Anything else: "short" (the mixed file of this week, where there are mixed ones) and "on".
  gate_engine_form: { kind: 'text', value: 'short' },
  gate_engine_pass: { kind: 'text', value: 'on' },
  // Every so many hours the next of the mixed files of an engine is the one that is given (168 = a week).
  gate_engine_mix_hours: { kind: 'number', value: '168', min: 1, max: 8760 },
};

/** How much a game leans on the platform. 'none' is a game that never asks. */
export const GATE_LEVELS = ['none', 'weak', 'medium', 'strong'] as const;
export type GateLevel = (typeof GATE_LEVELS)[number];

const TICKET_SECONDS = 60;
const RUN_HOURS = 24;
const SAVE_KEYS = 64;
const SAVE_KEY_CHARS = 64;
const SAVE_VALUE_CHARS = 64_000;
const SAVE_TOTAL_CHARS = 256_000;
const BODY_CHARS = 400_000;
const PER_MINUTE = 240;
const JAPAN_MS = 9 * 3_600_000;
const SCORE_MAX = 1e12;

class Refuse extends Error {
  status: number; code: string;
  constructor(status: number, code: string) { super(code); this.status = status; this.code = code; }
}

// ───── small tools ─────

const enc = new TextEncoder(), dec = new TextDecoder();
function b64(bytes: Uint8Array): string {
  let s = '';
  for (const b of bytes) s += String.fromCharCode(b);
  return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}
function unb64(text: string): Uint8Array {
  const s = atob(text.replace(/-/g, '+').replace(/_/g, '/'));
  const out = new Uint8Array(s.length);
  for (let i = 0; i < s.length; i++) out[i] = s.charCodeAt(i);
  return out;
}
export function randomId(bytes = 16): string {
  return [...crypto.getRandomValues(new Uint8Array(bytes))].map((b) => b.toString(16).padStart(2, '0')).join('');
}
const json = (status: number, value: unknown, headers: Record<string, string> = {}) =>
  new Response(JSON.stringify(value), { status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store', ...headers } });

async function settings(db: Db): Promise<Record<string, string>> {
  const saved = new Map((await db.all(`select key, value from game_settings where key like 'gate_%'`)).map((r) => [String(r.key), String(r.value)]));
  return Object.fromEntries(Object.entries(GATE_SETTINGS).map(([key, d]) => [key, saved.get(key) ?? d.value]).concat([['gate_rotate_asked', saved.get('gate_rotate_asked') ?? '']]));
}

/** A list of addresses as staff typed it: commas, spaces or lines between them. Only well-formed ones are kept. */
export function originList(text: string): string[] {
  return text.split(/[\s,]+/).map((s) => s.trim().toLowerCase().replace(/\/+$/, '')).filter((s) => /^https?:\/\/[a-z0-9.-]+(:\d+)?$/.test(s));
}

// ───── content ─────

// A build never changes, so what a set is can be remembered for as long as this program runs.
const known = new Map<string, Record<string, SetInfo>>();

function fromTable(db: Db): ContentSource {
  return {
    async sets(game, version) {
      const id = game + '/' + version;
      const have = known.get(id);
      if (have) return have;
      const rows = await db.all<{ name: string; data: string }>(`select name, data from game_content where game_id = ? and version = ? and part = -1`, game, version);
      const sets: Record<string, SetInfo> = {};
      for (const r of rows) { try { sets[r.name] = JSON.parse(r.data) as SetInfo; } catch { /* a row that cannot be read is a set that is not there */ } }
      if (rows.length) { if (known.size > 300) known.clear(); known.set(id, sets); }
      return sets;
    },
    async part(game, version, set, part) {
      return (await db.get<{ data: string }>(`select data from game_content where game_id = ? and version = ? and name = ? and part = ?`, game, version, set, part))?.data ?? null;
    },
  };
}

/** What the platform has decided for one player in one game: how far each set is open, and the best result of each entry. */
/** r: how far a set is open; b: best scores; w: the entries won, kept only for sets that open `ahead`. */
interface Progress { r: Record<string, number>; b: Record<string, Record<string, number>>; w?: Record<string, number[]> }

async function progressOf(db: Db, game: string, who: string): Promise<Progress> {
  if (!who) return { r: {}, b: {} };
  const row = await db.get<{ data: string }>(`select data from game_progress where game_id = ? and who = ?`, game, who);
  try { const p = row ? (JSON.parse(row.data) as Progress) : null; if (p && p.r && p.b) return p; } catch { /* starts again */ }
  return { r: {}, b: {} };
}

/** The limits that hold for entry `i` of a set: one for all entries, or one each. */
function limitsOf(info: SetInfo, i: number): { score?: number; seconds?: number; rank?: number | 'sum' } {
  const l = Array.isArray(info.limits) ? info.limits[i] : info.limits;
  return l && typeof l === 'object' ? (l as { score?: number; seconds?: number; rank?: number | 'sum' }) : {};
}

// ───── signing keys ─────
// One pair per day (by default). The public half is stored as it is, the private half encrypted with the master
// secret. A key that has been replaced stays good for a while, so tokens signed just before the change still pass.

interface KeyRow { n: number; public: string; secret_enc: string | null; slot: number; made_at: string; until: string; voided_at: string | null }
const ED = { name: 'Ed25519' } as const;

async function wrapKey(master: string): Promise<CryptoKey> {
  const digest = await crypto.subtle.digest('SHA-256', enc.encode('nendory gate keys:' + master));
  return crypto.subtle.importKey('raw', digest, 'AES-GCM', false, ['encrypt', 'decrypt']);
}
async function seal(master: string, bytes: Uint8Array): Promise<string> {
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const out = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, await wrapKey(master), bytes));
  const all = new Uint8Array(12 + out.length);
  all.set(iv); all.set(out, 12);
  return b64(all);
}
async function unseal(master: string, text: string): Promise<Uint8Array> {
  const all = unb64(text);
  return new Uint8Array(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: all.slice(0, 12) }, await wrapKey(master), all.slice(12)));
}

/** The number of the stretch of time `at` lies in: stretches of `hours`, the first beginning at 0:00 Japan time. */
function slotOf(at: number, hours: number): number { return Math.floor((at + JAPAN_MS) / (hours * 3_600_000)); }

/**
 * Whether the key that signs must be replaced: there is none, it is past its time, it was made in an earlier
 * stretch, or staff asked for a new one after it was made. The stretch is worked out from when the key was made
 * and the hours that are set now, not from the number stored with it: staff may have changed the hours since.
 */
function due(row: KeyRow | undefined, nowMs: number, hours: number, asked: string): boolean {
  return !row || Date.parse(row.until) < nowMs || slotOf(Date.parse(row.made_at), hours) < slotOf(nowMs, hours) || (!!asked && asked > row.made_at);
}

// Keys read from the database are kept for a minute: a token is checked without a query most of the time.
let kept: { at: number; db: Db; rows: KeyRow[] } | null = null;
const signers = new Map<string, CryptoKey>(), checkers = new Map<string, CryptoKey>();

async function keyRows(db: Db, nowMs: number, fresh = false): Promise<KeyRow[]> {
  if (!fresh && kept && kept.db === db && nowMs - kept.at < 60_000 && nowMs >= kept.at) return kept.rows;
  const rows = await db.all<KeyRow>(`select n, public, secret_enc, slot, made_at, until, voided_at from game_sign_keys order by n desc limit 8`);
  kept = { at: nowMs, db, rows };
  return rows;
}

/**
 * Makes a new signing key when the newest one belongs to an earlier stretch, when staff asked for a new one, or
 * when there is none. Safe to call often and from several places at once: the number of the key is its place in
 * the table, and only one of two that try the same number gets it. The scheduled task online calls this; so does
 * every start of a play, which is why a missed task stops nothing.
 */
export async function rotate(deps: GateDeps): Promise<{ made: boolean; n: number }> {
  const { db } = deps, now = deps.now?.() ?? new Date(), nowMs = now.getTime();
  const s = await settings(db), hours = Number(s.gate_rotate_hours), overlap = Number(s.gate_overlap_hours);
  if (!deps.master) throw new Refuse(503, 'no_master');
  const rows = await keyRows(db, nowMs, true), newest = rows.find((r) => !r.voided_at && r.secret_enc);
  const slot = slotOf(nowMs, hours);
  if (newest && !due(newest, nowMs, hours, s.gate_rotate_asked)) return { made: false, n: newest.n };
  const pair = (await crypto.subtle.generateKey(ED, true, ['sign', 'verify'])) as CryptoKeyPair;
  const pub = b64(new Uint8Array(await crypto.subtle.exportKey('raw', pair.publicKey) as ArrayBuffer));
  const secret = await seal(deps.master, new Uint8Array(await crypto.subtle.exportKey('pkcs8', pair.privateKey) as ArrayBuffer));
  const n = (rows[0]?.n ?? 0) + 1;
  // Good until the end of its own stretch plus the overlap.
  const until = new Date((slot + 1) * hours * 3_600_000 - JAPAN_MS + overlap * 3_600_000).toISOString();
  const made = await db.run(`insert or ignore into game_sign_keys(n, public, secret_enc, slot, made_at, until) values (?, ?, ?, ?, ?, ?)`, n, pub, secret, slot, now.toISOString(), until);
  // Private halves that can no longer be used are taken away; the public half and the times stay as a record.
  await db.run(`update game_sign_keys set secret_enc = null where secret_enc is not null and (until < ? or voided_at is not null)`, now.toISOString());
  const after = await keyRows(db, nowMs, true);
  return { made: made === 1, n: after.find((r) => !r.voided_at)?.n ?? n };
}

async function signer(deps: GateDeps, nowMs: number): Promise<{ n: number; key: CryptoKey }> {
  if (!deps.master) throw new Refuse(503, 'no_master');
  let rows = await keyRows(deps.db, nowMs);
  const s = await settings(deps.db);
  if (due(rows.find((r) => !r.voided_at && r.secret_enc), nowMs, Number(s.gate_rotate_hours), s.gate_rotate_asked)) { await rotate(deps); rows = await keyRows(deps.db, nowMs); }
  const row = rows.find((r) => !r.voided_at && r.secret_enc && Date.parse(r.until) >= nowMs);
  if (!row) throw new Refuse(503, 'no_key');
  const id = row.n + ':' + row.public;
  let key = signers.get(id);
  if (!key) {
    key = await crypto.subtle.importKey('pkcs8', await unseal(deps.master, row.secret_enc!), ED, false, ['sign']);
    signers.clear();
    signers.set(id, key);
  }
  return { n: row.n, key };
}

// ───── tokens ─────

/** What a token says. Times are in seconds. */
export interface Claims { k: number; g: string; v: string; p: string; u: string; /** A guest's device, so that what a guest reached is still there next time. */ d: string; o: string; /** 'engine': a pass for the engine file `v`, good for nothing else. */ l: GateLevel | 'engine'; i: number; e: number }

async function sign(deps: GateDeps, claims: Omit<Claims, 'k'>, nowMs: number): Promise<string> {
  const { n, key } = await signer(deps, nowMs);
  const body = b64(enc.encode(JSON.stringify({ k: n, ...claims })));
  return body + '.' + b64(new Uint8Array(await crypto.subtle.sign(ED, key, enc.encode(body))));
}

async function verify(deps: GateDeps, token: unknown, nowMs: number): Promise<Claims> {
  if (typeof token !== 'string' || token.length > 2000) throw new Refuse(401, 'bad_token');
  const [body, mark, more] = token.split('.');
  if (!body || !mark || more !== undefined) throw new Refuse(401, 'bad_token');
  let claims: Claims, markBytes: Uint8Array;
  try { claims = JSON.parse(dec.decode(unb64(body))) as Claims; markBytes = unb64(mark); } catch { throw new Refuse(401, 'bad_token'); }
  if (!claims || typeof claims.k !== 'number' || typeof claims.e !== 'number') throw new Refuse(401, 'bad_token');
  let row = (await keyRows(deps.db, nowMs)).find((r) => r.n === claims.k);
  if (!row) row = (await keyRows(deps.db, nowMs, true)).find((r) => r.n === claims.k);
  if (!row || row.voided_at || Date.parse(row.until) < nowMs) throw new Refuse(401, 'token_expired');
  const id = row.n + ':' + row.public;
  let key = checkers.get(id);
  if (!key) { key = await crypto.subtle.importKey('raw', unb64(row.public), ED, false, ['verify']); if (checkers.size > 16) checkers.clear(); checkers.set(id, key); }
  if (!(await crypto.subtle.verify(ED, key, markBytes, enc.encode(body)))) throw new Refuse(401, 'bad_token');
  if (claims.e * 1000 < nowMs) throw new Refuse(401, 'token_expired');
  return claims;
}

// ───── tickets ─────
// The site knows who is signed in; the game, on another address, does not. The site's page asks for a ticket and
// hands it to the game, which shows it once at the start of a play.

export async function newTicket(db: Db, userId: string, gameId: string, now: Date): Promise<string> {
  const ticket = randomId(24);
  await db.run(`delete from game_tickets where expires_at < ?`, now.toISOString());
  await db.run(`insert into game_tickets(ticket, user_id, game_id, expires_at) values (?, ?, ?, ?)`, ticket, userId, gameId, new Date(now.getTime() + TICKET_SECONDS * 1000).toISOString());
  return ticket;
}

// ───── the routes ─────

async function report(db: Db, now: Date, game: string, reason: string, origin: string): Promise<void> {
  try {
    await db.run(`insert into game_gate_reports(day, game_id, reason, origin, n) values (?, ?, ?, ?, 1) on conflict(day, game_id, reason, origin) do update set n = n + 1`,
      new Date(now.getTime() + JAPAN_MS).toISOString().slice(0, 10), game.slice(0, 64), reason, origin.slice(0, 120));
  } catch { /* a report must never be the reason a request fails */ }
}

async function read(req: Request): Promise<Record<string, unknown>> {
  const text = await req.text();
  if (text.length > BODY_CHARS) throw new Refuse(413, 'too_large');
  try { const b = JSON.parse(text || '{}'); return b && typeof b === 'object' && !Array.isArray(b) ? b : {}; } catch { throw new Refuse(400, 'bad_json'); }
}

type SaveRow = [key: string, value: string, at: number];

/** Saves as the game sent them: [key, value as JSON text, time written in ms]. Anything else is dropped. */
function savesIn(list: unknown): SaveRow[] {
  if (!Array.isArray(list)) return [];
  const out: SaveRow[] = [];
  for (const row of list.slice(0, SAVE_KEYS)) {
    if (!Array.isArray(row)) continue;
    const [key, value, at] = row as unknown[];
    if (typeof key !== 'string' || !key || key.length > SAVE_KEY_CHARS || typeof value !== 'string' || typeof at !== 'number' || !Number.isFinite(at)) continue;
    out.push([key, value, Math.floor(at)]);
  }
  return out;
}

/**
 * The engine file to give just now. An engine may come in several mixed forms (tools/mix.mjs), listed in
 * "<hash>.mixes.json"; they take turns, so that what somebody has worked out about one stops being of use.
 */
async function engineText(engine: NonNullable<GateDeps['engine']>, hash: string, form: string, hours: number, nowMs: number): Promise<string | null> {
  if (form === 'plain') return engine(hash + '.js');
  if (form !== 'names') {
    let files: string[] = [];
    try {
      const list = JSON.parse((await engine(hash + '.mixes.json')) ?? 'null') as { files?: unknown } | null;
      if (list && Array.isArray(list.files)) files = list.files.filter((f): f is string => typeof f === 'string' && f.startsWith(hash + '.m') && /^[a-f0-9]+\.m\d+\.js$/.test(f));
    } catch { /* a list that cannot be read is no list */ }
    const text = files.length ? await engine(files[Math.floor(nowMs / (hours * 3_600_000)) % files.length]) : null;
    if (text !== null) return text;
  }
  return (await engine(hash + '.m.js')) ?? engine(hash + '.js');
}

/** Answers one request under /gate/. `path` is what follows /gate, for example "/start". */
export async function gate(req: Request, deps: GateDeps, path = new URL(req.url).pathname.replace(/^.*\/gate(?=\/)/, '')): Promise<Response> {
  const { db } = deps, now = deps.now?.() ?? new Date(), nowMs = now.getTime(), url = new URL(req.url);
  const origin = (req.headers.get('origin') ?? '').toLowerCase();
  let game = '';
  // Pages of other addresses reach the gate only when staff listed them; they then need these headers to read the answer.
  let cors: Record<string, string> = { vary: 'origin' };
  try {
    const s = await settings(db);
    const source = deps.content ?? fromTable(db);
    const listed = originList(s.gate_origins);
    const own = origin === url.origin.toLowerCase() || (!!deps.local && /^http:\/\/(127\.0\.0\.1|localhost)(:\d+)?$/.test(origin));
    if (origin && !own && listed.includes(origin)) cors = { ...cors, 'access-control-allow-origin': origin, 'access-control-allow-headers': 'content-type', 'access-control-max-age': '600' };
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors });

    if (req.method === 'GET' && path === '/keys') {
      const rows = (await keyRows(db, nowMs)).filter((r) => !r.voided_at && Date.parse(r.until) >= nowMs);
      return json(200, { keys: rows.map((r) => ({ n: r.n, public: r.public, until: r.until })) }, { ...cors, 'cache-control': 'public, max-age=300' });
    }
    // The engine file itself. A page fetches it with a script tag, which can say nothing but an address: the pass
    // rides in the address, and holds which page asked for it and which file it is for.
    const file = req.method === 'GET' ? /^\/engine\/([a-f0-9]{8,40})\.js$/.exec(path) : null;
    if (file) {
      if (!deps.engine) throw new Refuse(404, 'no_engine');
      let left = 300;
      if (s.gate_engine_pass !== 'off') {
        const claims = await verify(deps, url.searchParams.get('t'), nowMs);
        game = claims.g;
        if (claims.l !== 'engine' || claims.v !== file[1]) throw new Refuse(401, 'bad_token');
        // A script tag of the same address sends no origin; what it sends instead is where the page is.
        let from = origin;
        if (!from) { try { from = new URL(req.headers.get('referer') ?? '').origin.toLowerCase(); } catch { from = ''; } }
        const dest = req.headers.get('sec-fetch-dest');
        if ((from && from !== claims.o) || (dest && dest !== 'script')) throw new Refuse(403, 'bad_origin');
        left = Math.max(0, claims.e - Math.floor(nowMs / 1000));
      }
      const text = await engineText(deps.engine, file[1], s.gate_engine_form, Number(s.gate_engine_mix_hours), nowMs);
      if (text === null) throw new Refuse(404, 'no_engine');
      return new Response(text, { status: 200, headers: { ...cors, 'content-type': 'text/javascript; charset=utf-8', 'x-content-type-options': 'nosniff', 'cache-control': `private, max-age=${left}` } });
    }
    if (req.method !== 'POST') throw new Refuse(405, 'bad_method');

    const b = await read(req);
    game = typeof b.game === 'string' ? b.game : '';
    // Who is calling. A browser adds these itself and a page cannot change them; a program that is not a browser
    // can write anything here, which is why this is a filter and not the lock.
    const site = req.headers.get('sec-fetch-site');
    if (!origin || !(own || listed.includes(origin)) || (site && site !== 'same-origin' && !listed.includes(origin) && !deps.local)) throw new Refuse(403, 'bad_origin');
    const ip = deps.ip ? deps.ip(req) : req.headers.get('cf-connecting-ip');
    if (ip) {
      const slot = Math.floor(nowMs / 60_000), key = `gate:${ip}`;
      await db.run(`insert into game_rate(key, slot, n) values (?, ?, 1) on conflict(key, slot) do update set n = n + 1`, key, slot);
      const n = Number((await db.get(`select n from game_rate where key = ? and slot = ?`, key, slot))!.n);
      if (n === 1) await db.run(`delete from game_rate where key = ? and slot < ?`, key, slot);
      if (n > PER_MINUTE) throw new Refuse(429, 'slow_down');
    }
    const minutes = Number(s.gate_token_minutes);
    const fresh = (claims: Omit<Claims, 'k' | 'i' | 'e'>) => sign(deps, { ...claims, i: Math.floor(nowMs / 1000), e: Math.floor(nowMs / 1000) + minutes * 60 }, nowMs);

    // A pass for the engine file, for the page of a game that has no engine of its own. It starts no play.
    if (path === '/engine') {
      const hash = typeof b.hash === 'string' ? b.hash : '';
      if (!/^[a-z0-9][a-z0-9-]{0,63}$/.test(game)) throw new Refuse(400, 'bad_game');
      if (!deps.engine || !/^[a-f0-9]{8,40}$/.test(hash)) throw new Refuse(404, 'no_engine');
      if (!(await db.get(`select id from game_games where id = ?`, game))) throw new Refuse(404, 'no_game');
      const sec = Math.floor(nowMs / 1000), good = Number(s.gate_engine_minutes);
      const t = await sign(deps, { g: game, v: hash, p: '', u: '', d: '', o: origin, l: 'engine', i: sec, e: sec + good * 60 }, nowMs);
      return json(200, { t, minutes: good, path: `/engine/${hash}.js` }, cors);
    }

    if (path === '/start') {
      if (!/^[a-z0-9][a-z0-9-]{0,63}$/.test(game)) throw new Refuse(400, 'bad_game');
      const row = await db.get<{ gate: string }>(`select gate from game_games where id = ?`, game);
      if (!row) throw new Refuse(404, 'no_game');
      const level = (GATE_LEVELS as readonly string[]).includes(row.gate) ? (row.gate as GateLevel) : 'weak';
      // A game that never asks gets no token. An engine that the platform hands out still wants to see that the
      // platform let this page play: `pass` says so, and opens nothing.
      if (level === 'none') return json(200, { level, pass: await fresh({ g: game, v: '', p: '', u: '', d: '', o: origin, l: 'none' }) }, cors);
      let user = '';
      if (typeof b.ticket === 'string' && b.ticket) {
        const t = await db.get<{ user_id: string }>(`select t.user_id from game_tickets t join game_users u on u.id = t.user_id where t.ticket = ? and t.game_id = ? and t.expires_at > ? and u.banned_at is null`, b.ticket.slice(0, 80), game, now.toISOString());
        // A ticket that is not good is not a reason to keep someone from playing: they play as a guest.
        if (t && (await db.run(`delete from game_tickets where ticket = ?`, b.ticket.slice(0, 80))) === 1) user = t.user_id;
        else await report(db, now, game, 'bad_ticket', origin);
      }
      const version = typeof b.version === 'string' && /^[a-z0-9][a-z0-9-]{0,63}$/.test(b.version) ? b.version : '';
      const run = randomId(12);
      const here = typeof b.device === 'string' && /^[a-z0-9]{16,40}$/.test(b.device) ? b.device : '';
      const device = user ? '' : here;
      await db.run(`insert into game_runs(id, game_id, version, user_id, origin, started_at, last_at) values (?, ?, ?, ?, ?, ?, ?)`, run, game, version, user || null, origin, now.toISOString(), nowMs);
      const saves = user ? (await db.all<{ key: string; value: string; at: number }>(`select key, value, at from game_saves where game_id = ? and user_id = ?`, game, user)).map((r): SaveRow => [r.key, r.value, Number(r.at)]) : [];
      const token = await fresh({ g: game, v: version, p: run, u: user, d: device, o: origin, l: level });
      // What the game may know of its content from the start: how much there is and what menus show. Never the limits.
      const sets = await source.sets(game, version);
      const content = Object.fromEntries(Object.entries(sets).map(([name, s]) => [name, { kind: s.kind, count: s.count, batch: s.batch, line: s.line, group: !!s.group, ahead: s.ahead ?? 1, index: s.index }]));
      const progress = await progressOf(db, game, user || (device ? 'g:' + device : ''));
      // Signing in on a device takes along what the guest of this device had reached, as it does with saves:
      // the further of the two counts. The guest's own record stays as it is.
      if (user && here) {
        const guest = await progressOf(db, game, 'g:' + here);
        let more = false;
        for (const [name, r] of Object.entries(guest.r)) if (r > (progress.r[name] ?? 0)) { progress.r[name] = r; more = true; }
        for (const [name, bests] of Object.entries(guest.b)) for (const [i, n] of Object.entries(bests)) if (n > (progress.b[name]?.[i] ?? 0)) { (progress.b[name] ??= {})[i] = n; more = true; }
        for (const [name, list] of Object.entries(guest.w ?? {})) for (const i of list) { const mine = ((progress.w ??= {})[name] ??= []); if (!mine.includes(i)) { mine.push(i); more = true; } }
        // Sets that open ahead count what was won.
        for (const [name, list] of Object.entries(progress.w ?? {})) if (list.length > (progress.r[name] ?? 0)) progress.r[name] = list.length;
        if (more) await db.run(`insert into game_progress(game_id, who, data, updated_at) values (?, ?, ?, ?) on conflict(game_id, who) do update set data = excluded.data, updated_at = excluded.updated_at`, game, user, JSON.stringify(progress), now.toISOString());
      }
      return json(200, { level, token, minutes, user: user || null, saves, content, progress, now: nowMs }, cors);
    }

    const claims = await verify(deps, b.token, nowMs);
    game = claims.g;
    if (claims.l === 'engine' || claims.l === 'none') throw new Refuse(401, 'bad_token');
    if (claims.o !== origin) throw new Refuse(403, 'bad_origin');
    // Past half of its time a token is replaced on the way, so a running game never meets an expired one.
    const again = async () => {
      if (claims.e * 1000 - nowMs > minutes * 30_000) return undefined;
      const run = await db.get<{ started_at: string }>(`select started_at from game_runs where id = ?`, claims.p);
      if (!run || nowMs - Date.parse(run.started_at) > RUN_HOURS * 3_600_000) return undefined;
      return fresh({ g: claims.g, v: claims.v, p: claims.p, u: claims.u, d: claims.d ?? '', o: claims.o, l: claims.l });
    };

    if (path === '/renew') {
      const run = await db.get<{ started_at: string }>(`select started_at from game_runs where id = ?`, claims.p);
      if (!run || nowMs - Date.parse(run.started_at) > RUN_HOURS * 3_600_000) throw new Refuse(401, 'token_expired');
      return json(200, { token: await fresh({ g: claims.g, v: claims.v, p: claims.p, u: claims.u, d: claims.d ?? '', o: claims.o, l: claims.l }), minutes }, cors);
    }

    if (path === '/content' || path === '/result') {
      const who = claims.u || (claims.d ? 'g:' + claims.d : '');
      const name = typeof b.set === 'string' ? b.set : '';
      const info = (await source.sets(claims.g, claims.v))[name];
      if (!info) throw new Refuse(404, 'no_content');
      const progress = await progressOf(db, claims.g, who);
      const reached = progress.r[name] ?? 0;
      // How many entries beyond those reached are open as well.
      const lead = info.line && !info.group && (info.ahead ?? 1) > 1 ? info.ahead! - 1 : 0;

      if (path === '/content') {
        const part = Number(b.part);
        if (!Number.isInteger(part) || part < 0 || part * info.batch >= info.count) throw new Refuse(400, 'bad_part');
        // One after the other: a part is handed out once the player has reached its first entry.
        if (info.line && part * info.batch - lead > reached) throw new Refuse(403, 'locked');
        const text = await source.part(claims.g, claims.v, name, part);
        if (text === null) throw new Refuse(404, 'no_content');
        // From here the clock of this play runs: a result that comes sooner than the entry can be played is not believed.
        await db.run(`update game_runs set last_at = ? where id = ?`, nowMs, claims.p);
        const next = await again();
        return new Response(`{"items":${text}${next ? `,"token":${JSON.stringify(next)}` : ''}}`, { status: 200, headers: { 'content-type': 'application/json', 'cache-control': 'no-store', ...cors } });
      }

      // A result. The platform decides what it counts for; the game only reports what happened.
      const i = Number(b.i);
      if (info.kind !== 'list' || !Number.isInteger(i) || i < 0 || i >= info.count) throw new Refuse(400, 'bad_entry');
      // In groups, every entry of the batch that has been reached may be played.
      const first = info.group ? i - (i % info.batch) : i;
      if (info.line && first - lead > reached) throw new Refuse(403, 'locked');
      const limits = limitsOf(info, i);
      const score = Math.floor(Number(b.score ?? 0)), won = b.won === true;
      if (!Number.isFinite(score) || score < 0 || score > SCORE_MAX) throw new Refuse(400, 'bad_score');
      const run = await db.get<{ last_at: number }>(`select last_at from game_runs where id = ?`, claims.p);
      if (!run) throw new Refuse(401, 'token_expired');
      const best = () => progress.b[name]?.[String(i)] ?? 0;
      const no = async (why: string) => { await report(db, now, claims.g, 'result_' + why, origin); return json(200, { ok: false, why, reached, best: best(), token: await again() }, cors); };
      if (typeof limits.score === 'number' && score > limits.score) return no('over');
      if (typeof limits.seconds === 'number' && nowMs - Number(run.last_at) < limits.seconds * 1000) return no('fast');
      (progress.b[name] ??= {})[String(i)] = Math.max(best(), score);
      if (won && lead) {
        // Any order: what counts is how many different entries have been won.
        const list = ((progress.w ??= {})[name] ??= []);
        if (!list.includes(i)) list.push(i);
        progress.r[name] = list.length;
      } else {
        const next = info.group ? first + info.batch : i + 1;
        if (won && next > reached) progress.r[name] = next;
      }
      if (who) await db.run(`insert into game_progress(game_id, who, data, updated_at) values (?, ?, ?, ?) on conflict(game_id, who) do update set data = excluded.data, updated_at = excluded.updated_at`, claims.g, who, JSON.stringify(progress), now.toISOString());
      await db.run(`update game_runs set last_at = ? where id = ?`, nowMs, claims.p);
      // The ranking takes only what passed here, and only from players who are signed in.
      let ranked: number | null = null;
      // With rank 'sum' the platform adds up the best results it has accepted itself, whatever the game says.
      const sum = limits.rank === 'sum';
      const rank = sum ? Object.values(progress.b[name] ?? {}).reduce((a, n) => a + n, 0) : Math.floor(Number(b.rank));
      if ((sum || b.rank !== undefined) && claims.u && Number.isFinite(rank) && rank >= 0 && rank <= SCORE_MAX && !(typeof limits.rank === 'number' && rank > limits.rank)) {
        const board = typeof b.board === 'string' && /^[\w-]{1,32}$/.test(b.board) ? b.board : 'main';
        await db.run(`insert into game_scores(game_id, user_id, board, score, at) values (?, ?, ?, ?, ?)
          on conflict(game_id, user_id, board) do update set score = excluded.score, at = excluded.at where excluded.score > game_scores.score`, claims.g, claims.u, board, rank, now.toISOString());
        ranked = Number((await db.get(`select score from game_scores where game_id = ? and user_id = ? and board = ?`, claims.g, claims.u, board))!.score);
      }
      return json(200, { ok: true, reached: progress.r[name] ?? 0, best: best(), ranked, token: await again() }, cors);
    }

    if (path === '/save') {
      if (!claims.u) throw new Refuse(403, 'guest');
      const rows = savesIn(b.saves);
      const have = await db.all<{ key: string; size: number }>(`select key, length(value) as size from game_saves where game_id = ? and user_id = ?`, claims.g, claims.u);
      const sizes = new Map(have.map((r) => [r.key, Number(r.size)]));
      let total = [...sizes.values()].reduce((a, n) => a + n, 0), kept = 0, over = 0;
      for (const [key, value, at] of rows) {
        const size = value.length, before = sizes.get(key);
        if (size > SAVE_VALUE_CHARS || (before === undefined && sizes.size >= SAVE_KEYS) || total - (before ?? 0) + size > SAVE_TOTAL_CHARS) { over++; continue; }
        // The newer writing wins; a clock that runs ahead cannot write further into the future than a few minutes.
        const when = Math.min(at, nowMs + 300_000);
        const hit = await db.run(`insert into game_saves(game_id, user_id, key, value, at) values (?, ?, ?, ?, ?) on conflict(game_id, user_id, key) do update set value = excluded.value, at = excluded.at where excluded.at >= game_saves.at`, claims.g, claims.u, key, value, when);
        if (hit) { total += size - (before ?? 0); sizes.set(key, size); kept++; }
      }
      if (over) await report(db, now, claims.g, 'save_too_big', origin);
      return json(200, { ok: true, kept, over, token: await again() }, cors);
    }
    throw new Refuse(404, 'not_found');
  } catch (e) {
    if (e instanceof Refuse) {
      if (e.status === 401 || e.status === 403 || e.status === 429) await report(db, now, game, e.code, origin);
      return json(e.status, { error: e.code }, cors);
    }
    console.error('[gate]', e);
    return json(500, { error: 'failed' }, cors);
  }
}

/** Housekeeping, once a day: plays and tickets that nobody needs any more. */
export async function sweep(db: Db, now: Date): Promise<void> {
  await db.run(`delete from game_tickets where expires_at < ?`, now.toISOString());
  await db.run(`delete from game_runs where started_at < ?`, new Date(now.getTime() - 30 * 86_400_000).toISOString());
  await db.run(`delete from game_gate_reports where day < ?`, new Date(now.getTime() - 90 * 86_400_000).toISOString().slice(0, 10));
}
