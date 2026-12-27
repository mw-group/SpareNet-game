// The game service API. One function, Request in and Response out, so the same code runs under
// Node (local development) and on Cloudflare Workers (production). All routes live under /api/.

import type { Db, Row, Value } from './db.ts';
import { CATEGORIES, cleanTags, packTags, unpackTags, type Category } from './taxonomy.ts';
import { cleanTexts, type GameTexts } from './texts.ts';
import { SUPER_ADMINS, TERMS_VERSION } from './config.ts';
import { GATE_LEVELS, GATE_SETTINGS, newTicket, originList } from './gate.ts';
import { CALL_MAX_PEOPLE, CALL_MAX_ROOMS, CALL_PREFIX, type Calls } from './call.ts';
import { isShowId, showId } from './shows.ts';
import type { Notices } from './push.ts';

export interface Deps {
  db: Db;
  /** Checks a sign-in token of the shared SpareNets account system. Null when the token is not valid. */
  verifyAccount?: (token: string) => Promise<{ id: string; email: string; name: string } | null>;
  /** Address and publishable key of the account system, handed to the browser so it can show the sign-in form. */
  accounts?: { url: string; key: string };
  /** E-mail addresses that are super admins from their first sign-in on. Defaults to the list in config.ts. */
  superAdmins?: string[];
  /** The version of the terms an account must have agreed to. Tests set their own; otherwise TERMS_VERSION. */
  termsVersion?: string;
  /**
   * Called after a request that may have left a job for the generation worker. Online the worker sleeps while
   * there is nothing to do; this wakes it. It must return quickly and may be called when there is no job.
   */
  wake?: () => Promise<void> | void;
  /** Writes one file into a studio game's folder, where the generation worker finds it on its next run. */
  studioPut?: (gameId: string, path: string, bytes: Uint8Array) => Promise<void>;
  /** Where creators' own pictures and sounds are kept: one folder per creator. Without it nothing can be uploaded. */
  uploads?: {
    get(owner: string, file: string): Promise<Uint8Array | null>;
    put(owner: string, file: string, bytes: Uint8Array): Promise<void>;
    drop(owner: string, file: string): Promise<void>;
  };
  /** Development only: sign in by e-mail alone, without the account system. Never set in production. */
  devLogin?: boolean;
  /** Two-letter country of the caller, when the platform knows it. */
  country?: (req: Request) => string | null;
  /** Network address of the caller, for rate limits. Defaults to the header Cloudflare sets. */
  ip?: (req: Request) => string | null;
  now?: () => Date;
  /**
   * Reads a player's comment before anyone else sees it. Without it every comment waits for a staff member.
   * `ok: false` hides the comment; throwing leaves it waiting.
   */
  reviewComment?: (c: { text: string; game: string }) => Promise<{ ok: boolean; note?: string }>;
  /**
   * Reads one file a generation kept for a studio game: `.gen/plan.json`, `.gen/art.json`, `.gen/assets.json` or a
   * file under `assets/`. Null when there is none. Without it the workbench shows the steps but not their content.
   */
  studioFile?: (gameId: string, path: string) => Promise<Uint8Array | null>;
  /** Every file of a studio game with its size in bytes, paths with forward slashes. For the list a creator sees; never the contents. */
  studioTree?: (gameId: string) => Promise<{ path: string; bytes: number }[]>;
  /** Card payments for creation credit. Without it the top-up entry says that it is not open yet. */
  pay?: Pay;
  /** Voice and video between friends who play together. Without it the invitation says that it is not open yet. */
  calls?: Calls;
  /** Notices to the phones that have the app. Without it the admin page says that notices are not open yet. */
  notices?: Notices;
}

/** A payment service that sells creation credit on its own payment page. Amounts are whole US cents. */
export interface Pay {
  /** Opens a payment page for one top-up. `done` is where a creator who paid comes back to (the service adds which payment), `back` where one who gave up does. */
  checkout(o: { ref: string; amountCents: number; email: string; label: string; done: string; back: string }): Promise<{ id: string; url: string }>;
  /** What the service knows about one payment page; null when it does not know the id. */
  session(id: string): Promise<{ id: string; paid: boolean; amountCents: number; currency: string } | null>;
  /**
   * Checks that a notice really comes from the service and names what it is about: a payment page, a subscription,
   * or neither (a real notice we do not act on). Null when the notice cannot be believed.
   */
  notice?(payload: string, signature: string, now: Date): Promise<{ session?: string; subscription?: string } | null>;
  /** Opens a payment page for the monthly subscription. A subscriber who paid comes back to `done` with `plus=<page id>` added. */
  subscribe?(o: { ref: string; amountCents: number; email: string; label: string; done: string; back: string }): Promise<{ id: string; url: string }>;
  /** Whose subscription page this is and which subscription came of it; null when it is unknown or not paid yet. */
  subscribed?(session: string): Promise<{ ref: string; subscription: string } | null>;
  /** What the service knows about one subscription. `until` is the end of the paid time in seconds; `ending` means it will not renew. */
  subscription?(id: string): Promise<{ id: string; ref: string; customer: string; status: string; until: number; ending: boolean } | null>;
  /** Lets a subscription run out at the end of the paid time (`on`), or takes that back. */
  ending?(id: string, on: boolean): Promise<void>;
}

/** The subscription: its name on the payment page and its price in whole US cents per month. */
export const PLUS = { label: 'Nendory Plus', cents: 1000 };

/**
 * Writes down what the payment service says about one subscription right now. Asked whenever a notice names it,
 * when a subscriber comes back from the payment page, and when the paid time we know of has run out.
 */
export async function settlePlus(db: Db, pay: Pay, id: string, at: string): Promise<boolean> {
  const s = await pay.subscription?.(id);
  if (!s) return false;
  // Whose it is was written into the subscription by us when its page was opened.
  if (!s.ref || !(await db.get(`select id from game_users where id = ?`, s.ref))) return false;
  await db.run(`insert into game_plus(sub_id, user_id, customer, status, until, ending, updated_at) values (?, ?, ?, ?, ?, ?, ?)
    on conflict(sub_id) do update set status = excluded.status, until = excluded.until, ending = excluded.ending, updated_at = excluded.updated_at`,
    s.id, s.ref, s.customer, s.status, new Date(s.until * 1000).toISOString(), s.ending ? 1 : 0, at);
  return true;
}

/** A member's subscription as we know it: the newest one that is paid for, else null. */
export async function plusOf(db: Db, userId: string, at: string): Promise<{ id: string; until: string; ending: boolean } | null> {
  const row = await db.get(`select sub_id, until, ending from game_plus where user_id = ? and status in ('active', 'trialing') and until > ? order by until desc limit 1`, userId, at);
  return row ? { id: String(row.sub_id), until: String(row.until), ending: Number(row.ending) > 0 } : null;
}

/** The amounts offered on the top-up card, and the least and most one payment may be, in US dollars. */
export const TOPUP = { amounts: [5, 10, 20, 50], min: 5, max: 500 };

/**
 * What a creator pays on top of our cost, in percent: the creator's own figure when the company set one,
 * otherwise the site's. `own` says which of the two it is.
 */
export async function markupOf(db: Db, userId: string): Promise<{ percent: number; own: boolean; times: number }> {
  const mine = (await db.get(`select markup_percent from game_users where id = ?`, userId))?.markup_percent;
  const own = mine !== null && mine !== undefined;
  const percent = own ? Number(mine) : Number((await db.get(`select value from game_settings where key = 'markup_percent'`))?.value ?? SETTINGS.markup_percent.value);
  return { percent, own, times: 1 + percent / 100 };
}

/**
 * Adds the credit of one top-up when the payment service says it was paid, once however often this is asked
 * (the creator coming back and the service's notice can both arrive). Gives the micro-dollars added now.
 */
export async function settleTopup(db: Db, pay: Pay, session: string, at: string): Promise<{ known: boolean; paid: boolean; addedMicro: number }> {
  const row = await db.get(`select user_id, amount_micro, status from game_topups where session = ?`, session);
  if (!row) return { known: false, paid: false, addedMicro: 0 };
  if (row.status === 'paid') return { known: true, paid: true, addedMicro: 0 };
  const seen = await pay.session(session);
  // The amount and the currency must be the ones this top-up was opened with.
  if (!seen || !seen.paid || seen.currency !== 'usd' || seen.amountCents * 10_000 !== Number(row.amount_micro)) return { known: true, paid: false, addedMicro: 0 };
  const won = await db.run(`update game_topups set status = 'paid', paid_at = ? where session = ? and status = 'open'`, at, session);
  if (won !== 1) return { known: true, paid: true, addedMicro: 0 };
  await db.run(`insert into game_credit_ledger(user_id, delta_micro, reason, ref, at) values (?, ?, 'topup', ?, ?)`, row.user_id, Number(row.amount_micro), `pay:${session}`, at);
  await db.run(`insert into game_audit(at, user_id, action, target, detail) values (?, ?, 'topup', ?, ?)`, at, row.user_id, String(row.user_id), `${Number(row.amount_micro) / 1_000_000} USD`);
  return { known: true, paid: true, addedMicro: Number(row.amount_micro) };
}

export const INVITE_CREDIT_MICRO = 50_000_000;
/** Countries where sign-up is closed. Playing stays open everywhere. */
export const SIGNUP_BLOCKED = new Set(['CN']);
/** What an account may still send before it has agreed to the terms: agreeing, signing in and out, play statistics, and the payment provider's notices. */
const AGREE_FREE = /^\/api\/(agree|auth\/[a-z-]+|track|pay\/notice)$/;
const SESSION_DAYS = 30;
const MAX_FRIENDS = 200;
/** Ids of the accepted friends of one user. Takes that user's id three times. */
const FRIEND_IDS = `select case when from_id = ? then to_id else from_id end from game_friends where (from_id = ? or to_id = ?) and accepted_at is not null`;
/** Eight characters that are hard to mix up when read aloud or typed. */
function friendCode(): string {
  const letters = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  return [...crypto.getRandomValues(new Uint8Array(8))].map((b) => letters[b % letters.length]).join('');
}

/** What the company can change without a release. Values are stored as text; these are the defaults. */
export const SETTINGS: Record<string, { kind: 'text' | 'number' | 'ips' | 'origins'; value: string; min?: number; max?: number }> = {
  // What the gate checks while games run: see server/gate.ts.
  ...GATE_SETTINGS,
  model_plan: { kind: 'text', value: 'claude-opus-5-5' },
  model_code: { kind: 'text', value: 'claude-opus-5-5' },
  model_review: { kind: 'text', value: 'claude-opus-5-5' },
  model_image: { kind: 'text', value: 'gpt-image-2.6-flare' },
  model_sound: { kind: 'text', value: '' },
  // How often one picture may be drawn again when the check finds a fault in it. 0: pictures are not checked.
  image_redraws: { kind: 'number', value: '2', min: 0, max: 5 },
  // Charged to creators on top of what the model or the build costs us, in percent: 100 means twice our cost
  // (user, 12-25). A creator can be given an own figure on the creators page.
  markup_percent: { kind: 'number', value: '100', min: 0, max: 500 },
  // One second of the build container, in millionths of a US dollar.
  build_micro_per_second: { kind: 'number', value: '36', min: 0, max: 100000 },
  invite_credit_usd: { kind: 'number', value: '50', min: 0, max: 10000 },
  // The addresses company accounts may come from, separated by commas. Empty means any address.
  admin_ips: { kind: 'ips', value: '' },
};
const isCategory = (c: string): c is Category => (CATEGORIES as readonly string[]).includes(c);

/** The three kinds of company account. A company account without a level is a super admin. */
export const ADMIN_LEVELS = ['super', 'ops', 'finance'] as const;
export type AdminLevel = (typeof ADMIN_LEVELS)[number];
/**
 * Who may read and who may change each part of the admin, by the first word after /api/admin/.
 * Super admins may do everything, so they are not listed. A part that is missing here is for super admins only.
 */
export const ADMIN_RIGHTS: Record<string, { read: AdminLevel[]; write: AdminLevel[] }> = {
  overview: { read: ['ops', 'finance'], write: [] },
  dashboard: { read: ['ops', 'finance'], write: [] },
  games: { read: ['ops'], write: ['ops'] },
  featured: { read: ['ops'], write: ['ops'] },
  comments: { read: ['ops'], write: ['ops'] },
  users: { read: ['ops'], write: ['ops'] },
  jobs: { read: ['ops'], write: ['ops'] },
  prompts: { read: ['ops'], write: ['ops'] },
  creators: { read: ['ops', 'finance'], write: ['ops', 'finance'] },
  invites: { read: [], write: ['ops', 'finance'] },
  vouchers: { read: ['finance'], write: ['finance'] },
  usage: { read: ['finance'], write: [] },
};
const levelOf = (u: { admin_level: string | null }): AdminLevel => (u.admin_level === 'ops' || u.admin_level === 'finance' ? u.admin_level : 'super');
/** The parts of the admin an account of this level may open. */
export const adminParts = (level: AdminLevel): string[] =>
  level === 'super' ? [...Object.keys(ADMIN_RIGHTS), 'settings', 'admins', 'log'] : Object.keys(ADMIN_RIGHTS).filter((k) => ADMIN_RIGHTS[k].read.includes(level));

interface User { id: string; email: string; name: string; role: 'player' | 'creator' | 'admin'; admin_level: string | null; banned_at: string | null; birth: string | null; bio: string; can_upload?: number; can_sell?: number; hide_plays?: number }

/** Seconds a ring waits for an answer, and seconds a player counts as still playing after their page last said so. */
export const RING_S = 30;
export const PLAYING_S = 150;

/** Age ratings: for everyone, or from 12, 15 or 18 years. */
export const RATINGS = ['all', '12', '15', '18'];
/** Full years of age for a birth month 'YYYY-MM'. Within the birth month the birthday counts as still to come. */
/** One prompt to keep. `source` says who wrote the text: the creator, or the pipeline on its way to a model. */
export interface PromptEntry { gameId: string; userId: string; version: number; jobId?: number | null; source: 'creator' | 'pipeline'; step: string; model?: string | null; body: string }

/** The longest prompt text kept in one row. Longer text is cut and says so. */
const PROMPT_MAX = 100_000;

/**
 * Keeps one prompt of a studio project for later review. The studio routes call it for the creator's words;
 * the generation worker calls it for every prompt it sends to a model, before it sends it.
 */
export async function logPrompt(db: Db, p: PromptEntry, now = new Date().toISOString()): Promise<void> {
  const body = p.body.length > PROMPT_MAX ? p.body.slice(0, PROMPT_MAX) + `\n[cut: ${p.body.length} characters in all]` : p.body;
  await db.run(`insert into game_prompts(game_id, user_id, version, job_id, source, step, model, body, at) values (?, ?, ?, ?, ?, ?, ?, ?, ?)`,
    p.gameId, p.userId, p.version, p.jobId ?? null, p.source, p.step.slice(0, 40), p.model ?? null, body, now);
}

export function ageOf(birth: string | null, now: string): number | null {
  const m = /^(\d{4})-(\d{2})$/.exec(birth ?? '');
  if (!m) return null;
  const year = Number(now.slice(0, 4)), month = Number(now.slice(5, 7));
  return year - Number(m[1]) - (month > Number(m[2]) ? 0 : 1);
}

class Fail extends Error {
  status: number;
  code: string;
  constructor(status: number, code: string, message: string) { super(message); this.status = status; this.code = code; }
}
function need(ok: unknown, status: number, code: string, message: string): asserts ok { if (!ok) throw new Fail(status, code, message); }

const json = (body: unknown, status = 200, headers: Record<string, string> = {}) =>
  new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', ...headers } });

/** A show whose page has not been heard from for this many seconds is no longer listed. */
const LIVE_KEPT_S = 50;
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
/** The addresses of a comma-separated list, lower case, without blanks. */
const ipList = (v: string): string[] => v.toLowerCase().split(/[\s,]+/).filter(Boolean);
/** An address as bits: 32 for IPv4, 128 for IPv6. Null when it is not an address. */
function ipBits(ip: string): string | null {
  const four = /^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$/.exec(ip);
  if (four) return four.slice(1).every((n) => Number(n) <= 255) ? four.slice(1).map((n) => Number(n).toString(2).padStart(8, '0')).join('') : null;
  if (!/^[0-9a-f:]+$/.test(ip) || !ip.includes(':')) return null;
  const halves = ip.split('::');
  if (halves.length > 2) return null;
  const head = halves[0] ? halves[0].split(':') : [], tail = halves[1] ? halves[1].split(':') : [];
  const groups = halves.length === 2 ? [...head, ...Array(8 - head.length - tail.length).fill('0'), ...tail] : head;
  if (groups.length !== 8 || groups.some((g) => !/^[0-9a-f]{1,4}$/.test(g))) return null;
  return groups.map((g) => parseInt(g, 16).toString(2).padStart(16, '0')).join('');
}
/** One entry of the list: a whole address, or a network such as 203.0.113.0/24 or 2001:db8:1:2::/64. Null when it is neither. */
function ipRange(entry: string): { bits: string; length: number } | null {
  const [address, size, more] = entry.split('/');
  const bits = ipBits(address ?? '');
  if (!bits || more !== undefined) return null;
  if (size === undefined) return { bits, length: bits.length };
  const length = Number(size);
  return /^\d{1,3}$/.test(size) && length >= 8 && length <= bits.length ? { bits, length } : null;
}
/** Whether an address is one of the listed addresses or inside one of the listed networks. */
export function ipListed(ip: string | null, list: string[]): boolean {
  const bits = ip ? ipBits(ip.toLowerCase()) : null;
  if (!bits) return false;
  return list.some((entry) => { const r = ipRange(entry); return !!r && r.bits.length === bits.length && r.bits.slice(0, r.length) === bits.slice(0, r.length); });
}
const str = (v: unknown, max: number): string => (typeof v === 'string' ? v.trim().slice(0, max) : '');

/** The size a game was designed for; a game that names none has the standard of its orientation. */
function screenOf(g: Row): [number, number] {
  const w = Number(g.screen_w) || 0, h = Number(g.screen_h) || 0;
  return w > 0 && h > 0 ? [w, h] : g.orientation === 'portrait' ? [540, 960] : [960, 540];
}

/** The languages a text of the site may be written in. */
const TEXT_LANGS = ['en', 'ja', 'zh'] as const;
/** The texts of other languages kept with a row as JSON by language; nothing when the column is empty or broken. */
function byLang(v: unknown): Record<string, string> {
  try { const o = JSON.parse(String(v || '{}')); return o && typeof o === 'object' ? o : {}; } catch { return {}; }
}
/** A game with its title and its one-line text in the reader's language where it has them, else in English. */
function inLang<R extends Row>(g: R, lang: string): R {
  if (lang === 'en') return g;
  const title = byLang(g.titles)[lang], blurb = byLang(g.blurbs)[lang];
  return { ...g, title: title || g.title, blurb: blurb || g.blurb };
}
/** The title and the one-line text of a game in every language, as the admin pages edit them. */
function gameTexts(g: Row) {
  const titles = byLang(g.titles), blurbs = byLang(g.blurbs);
  return { title: { en: String(g.title ?? ''), ja: titles.ja ?? '', zh: titles.zh ?? '' }, blurb: { en: String(g.blurb ?? ''), ja: blurbs.ja ?? '', zh: blurbs.zh ?? '' } };
}

/** What the site shows of a game. */
function publicGame(g: Row, extra: Record<string, unknown> = {}) {
  return {
    id: g.id, title: g.title, blurb: g.blurb, category: g.category, tags: unpackTags(g.tags), orientation: g.orientation,
    cover: [g.cover_a, g.cover_b], status: g.status, featured: Number(g.featured) > 0, playable: g.playable === 1,
    minutes: g.minutes, screen: screenOf(g), players: g.players ?? 1, online: Number(g.online) > 0, rating: g.rating ?? 'all', plays: g.plays, likes: g.likes ?? 0, creator: g.creator ?? '', created: g.created_at, updated: g.updated_at,
    reviewNote: g.review_note ?? null, ...extra,
  };
}
const GAME_COLUMNS = `g.*, u.name as creator, u.email as owner_email, (select count(*) from game_likes l where l.game_id = g.id) as likes`;

// What making one picture or sound again is likely to cost us, in millionths of a dollar: the most a picture can
// cost, and a rough range for the one model call that writes a sound. Nothing here was measured yet.
/** The steps of a first generation, as gen/pipeline.ts names them. */
const FLOW_PARTS = ['plan', 'art', 'sound', 'code', 'build'];
/** Where a generation keeps the file of an asset it made: the game and the file in that game's studio folder. */
/** Limits of a creator's own files. The browser turns other formats into PNG and WAV before it sends them. */
export const UPLOAD = { imageBytes: 5 * 1024 * 1024, soundBytes: 10 * 1024 * 1024, perCreator: 300 };
const isPng = (b: Uint8Array) => b.length > 24 && b[0] === 0x89 && b[1] === 0x50 && b[2] === 0x4e && b[3] === 0x47 && b[4] === 0x0d && b[5] === 0x0a && b[6] === 0x1a && b[7] === 0x0a;
/** A plain PCM WAV file: RIFF....WAVE with 16-bit samples. Anything else the game engine may not play. */
const isWav = (b: Uint8Array) => b.length > 44 && b[0] === 0x52 && b[1] === 0x49 && b[2] === 0x46 && b[3] === 0x46 && b[8] === 0x57 && b[9] === 0x41 && b[10] === 0x56 && b[11] === 0x45;
/** The file of an uploaded asset inside its owner's folder, from its stored path. */
const fromUpload = (path: string): { owner: string; file: string } | null => {
  const m = /^uploads\/([\w-]{1,64})\/(\d+\.(?:png|wav))$/.exec(path);
  return m ? { owner: m[1], file: m[2] } : null;
};
const fromStudio = (path: string): { game: string; file: string } | null => {
  const m = /^studio\/([a-z0-9-]+)\/((?:assets\/[a-z0-9_-]+(?:\/[a-z0-9_-]+)*|cover|icon)\.(?:png|wav))$/.exec(path);
  return m ? { game: m[1], file: m[2] } : null;
};
const REDO_COST = { image: 200_000, soundLow: 100_000, soundHigh: 400_000 };
/** What a request asked to make again, read from the step it was written down with. */
/** The manual and the description kept with a game, as the game page and the workbench get them. */
function textsOf(g: Row): GameTexts {
  const read = (v: unknown) => { try { return JSON.parse(String(v || '{}')); } catch { return {}; } };
  return cleanTexts({ manual: read(g.manual), about: read(g.about) });
}
const hasTexts = (x: object) => Object.keys(x).length > 0;
/** The build progress a worker wrote beside its job, or null when there is none to show. */
function buildProgress(v: unknown): { p: number; s: string } | null {
  try {
    const x = JSON.parse(String(v || 'null')) as { p?: unknown; s?: unknown } | null;
    return x && Number.isFinite(Number(x.p)) ? { p: Math.max(0, Math.min(100, Math.round(Number(x.p)))), s: String(x.s ?? '').slice(0, 20) } : null;
  } catch { return null; }
}
function redoOf(step: unknown): { kind: string; name: string; use: number | null } | null {
  if (step === 'redo:texts') return { kind: 'texts', name: 'texts', use: null };
  const m = /^redo:(image|sound|music|store):([a-z0-9][a-z0-9-]{0,39})(?::use:(\d+)|:own)?$/.exec(String(step ?? ''));
  return m ? { kind: m[1], name: m[2], use: m[3] ? Number(m[3]) : null } : null;
}

export async function handle(req: Request, deps: Deps): Promise<Response> {
  try {
    const res = await route(req, deps);
    if (deps.wake && req.method === 'POST' && res.ok && /^\/api\/(studio|admin\/jobs)(\/|$)/.test(new URL(req.url).pathname)) {
      try { await deps.wake(); } catch (e) { console.error('[gen] wake failed:', e instanceof Error ? e.message : e); }
    }
    return res;
  } catch (e) {
    if (e instanceof Fail) return json({ error: e.code, message: e.message }, e.status);
    console.error('[api]', e);
    return json({ error: 'internal', message: 'Something went wrong on our side.' }, 500);
  }
}

/** Notes of one visit to a game; see engine/cocos/analytics.ts for what is sent and schema.sql for what is kept. */
async function track(req: Request, deps: Deps, now: string): Promise<Response> {
  const { db } = deps;
  const text = await req.text();
  need(text.length <= 32_000, 413, 'too_large', 'The request is too large.');
  let b: Record<string, unknown>;
  try { b = JSON.parse(text || '{}'); } catch { throw new Fail(400, 'bad_json', 'The request body is not valid JSON.'); }
  const game = str(b?.game, 64), session = str(b?.session, 32);
  const events = Array.isArray(b?.events) ? b.events.slice(0, 40) : [];
  need(/^[a-z0-9-]+$/.test(game) && /^[a-z0-9]{8,32}$/.test(session), 400, 'bad_track', 'These notes are not valid.');
  // Many players can share one address, and one player sends a batch every ten seconds.
  const ip = deps.ip ? deps.ip(req) : req.headers.get('cf-connecting-ip');
  if (ip) {
    const slot = Math.floor(Date.parse(now) / 60_000), key = `track:${ip}`;
    await db.run(`insert into game_rate(key, slot, n) values (?, ?, 1) on conflict(key, slot) do update set n = n + 1`, key, slot);
    const n = Number((await db.get(`select n from game_rate where key = ? and slot = ?`, key, slot))!.n);
    if (n === 1) await db.run(`delete from game_rate where key = ? and slot < ?`, key, slot);
    need(n <= 240, 429, 'slow_down', 'Too many requests. Please wait a moment and try again.');
  }
  need(await db.get(`select 1 from game_games where id = ?`, game), 404, 'no_game', 'This game does not exist.');
  const via = ['frame', 'shell', 'direct'].includes(String(b.via)) ? String(b.via) : '';
  await db.run(`insert or ignore into game_play_sessions(session, game_id, started_at, via, country) values (?, ?, ?, ?, ?)`, session, game, now, via, deps.country?.(req) ?? null);
  // A visit belongs to one game: notes for another game under the same name are dropped.
  if (!(await db.get(`select 1 from game_play_sessions where session = ? and game_id = ?`, session, game))) return json({ ok: true, kept: 0 });
  let kept = 0;
  for (const e of events) {
    if (!e || typeof e !== 'object') continue;
    const name = str((e as Row).n, 40), scene = str((e as Row).s, 40);
    if (!/^[a-z0-9_]+$/.test(name)) continue;
    const d = (e as Row).d && typeof (e as Row).d === 'object' ? ((e as Row).d as unknown as Record<string, unknown>) : {};
    const t = Math.max(0, Math.min(86_400_000, Math.floor(Number((e as Row).t)) || 0));
    const num = (v: unknown, max: number) => Math.max(0, Math.min(max, Math.floor(Number(v)) || 0));
    kept++;
    // Three kinds of note only describe the visit and are kept on its row, not as rows of their own.
    if (name === 'open') {
      const device = ['phone', 'tablet', 'desktop'].includes(String(d.device)) ? String(d.device) : '';
      await db.run(`update game_play_sessions set device = ?, lang = ? where session = ?`, device, /^[a-z]{2}$/.test(String(d.lang)) ? String(d.lang) : '', session);
    } else if (name === 'loaded') {
      await db.run(`update game_play_sessions set load_ms = ? where session = ? and load_ms is null`, num(d.ms, 600_000), session);
    } else if (name === 'time') {
      await db.run(`update game_play_sessions set seconds = max(seconds, ?) where session = ?`, num(d.sec, 86_400), session);
    } else {
      if (name === 'error') await db.run(`update game_play_sessions set errors = errors + 1 where session = ?`, session);
      const facts: Record<string, string | number | boolean> = {};
      for (const [k, v] of Object.entries(d).slice(0, 8)) {
        if (typeof v === 'string') facts[k.slice(0, 24)] = v.slice(0, 80);
        else if (typeof v === 'boolean' || (typeof v === 'number' && Number.isFinite(v))) facts[k.slice(0, 24)] = v;
      }
      await db.run(`insert into game_play_events(game_id, session, at, t, name, scene, data) values (?, ?, ?, ?, ?, ?, ?)`, game, session, now, t, name, scene, JSON.stringify(facts));
    }
  }
  return json({ ok: true, kept });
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
  // The language the reader chose on the site; names of games are answered in it.
  const lang = TEXT_LANGS.find((l) => l === req.headers.get('x-lang')) ?? 'en';

  // Statistics of play come from games, which may run on another address than the site's (the play domain, the
  // app), so this one route is answered before the check of the sender below. It reads no cookie and knows no account.
  if (is('POST', '/api/track')) return track(req, deps, now);
  // Notices of the payment service come from its servers, not from our pages: answered before the checks of
  // sender and session. A notice is believed only with the service's signature, and the payment is looked up again.
  if (is('POST', '/api/pay/notice')) {
    need(deps.pay?.notice, 404, 'not_found', 'Not found.');
    const payload = await req.text();
    need(payload.length <= 256_000, 413, 'too_large', 'The request is too large.');
    const about = await deps.pay.notice(payload, req.headers.get('stripe-signature') ?? req.headers.get('x-pay-signature') ?? '', new Date(now));
    need(about, 400, 'bad_notice', 'This notice could not be checked.');
    if (about.session) await settleTopup(db, deps.pay, about.session, now);
    if (about.subscription) await settlePlus(db, deps.pay, about.subscription, now);
    return json({ ok: true });
  }

  // Writes must come from our own pages: a cookie alone is not enough.
  if (method !== 'GET' && method !== 'HEAD') {
    const origin = req.headers.get('origin');
    need(!origin || origin === url.origin || /^http:\/\/(127\.0\.0\.1|localhost):\d+$/.test(origin) && deps.devLogin, 403, 'bad_origin', 'This request did not come from the site.');
  }

  // On https the name starts with __Host-: a browser takes such a cookie only from this very host, with Secure and
  // Path=/ and without Domain. The games live on a sister address of the same domain (play.…); a script there could
  // otherwise plant a session cookie for the whole domain and put a visitor into somebody else's session.
  const sessionName = url.protocol === 'https:' ? '__Host-mw_session' : 'mw_session';
  const sessionToken = cookie(req, sessionName);
  const me = sessionToken
    ? await db.get<User>(`select u.id, u.email, u.name, u.role, u.admin_level, u.banned_at, u.birth, u.bio, u.can_upload, u.can_sell, u.hide_plays from game_sessions s join game_users u on u.id = s.user_id where s.token = ? and s.expires_at > ?`, sessionToken, now)
    : undefined;
  const ip = deps.ip ? deps.ip(req) : req.headers.get('cf-connecting-ip');
  /** Company accounts may be tied to the company's own addresses. With an empty list any address will do. */
  const adminIpOk = async () => {
    const list = ipList(String((await db.get(`select value from game_settings where key = 'admin_ips'`))?.value ?? ''));
    return list.length === 0 || ipListed(ip, list);
  };
  // From another address a company account counts as signed out.
  const user = me && !me.banned_at && (me.role !== 'admin' || await adminIpOk()) ? me : undefined;
  const signedIn = (): User => { need(user, 401, 'sign_in', 'Please sign in first.'); return user; };
  const creator = (): User => {
    const u = signedIn();
    // Company accounts look after the site. They do not make games.
    need(u.role !== 'admin', 403, 'admin_no_create', 'Company accounts cannot create games.');
    need(u.role !== 'player', 403, 'not_creator', 'Creating games is by invitation for now.');
    return u;
  };
  const level: AdminLevel | null = user?.role === 'admin' ? levelOf(user) : null;
  const terms = deps.termsVersion ?? TERMS_VERSION;
  /** Company accounts work under their contract; players and creators agree to the terms of use once per version. */
  const hasAgreed = async (u: { id: string; role: string }) =>
    u.role === 'admin' || !!(await db.get(`select 1 as ok from game_agreed where user_id = ? and version = ?`, u.id, terms));
  const agree = async (userId: string) => {
    const added = await db.run(`insert into game_agreed(user_id, version, at) values (?, ?, ?) on conflict(user_id, version) do nothing`, userId, terms, now);
    if (added) await record('terms_agreed', userId, terms, userId);
  };
  // Until then the account may look around and play, and change nothing.
  if (user && method !== 'GET' && method !== 'HEAD' && !AGREE_FREE.test(path)) {
    need(await hasAgreed(user), 403, 'agree_first', 'Please agree to the Terms of Use and the Privacy Policy first.');
  }
  /** The caller must be a company account whose level may use this part of the admin. `only` narrows one route further. */
  const admin = (only?: AdminLevel): User => {
    const u = signedIn();
    need(u.role === 'admin' && level, 403, 'not_admin', 'This page is for the company only.');
    if (level !== 'super') {
      const rights = ADMIN_RIGHTS[path.split('/')[3] ?? ''];
      const may = rights ? (method === 'GET' || method === 'HEAD' ? rights.read : rights.write) : [];
      need(may.includes(level) && (!only || only === level), 403, 'no_right', 'Your company account may not do this.');
    }
    return u;
  };

  const startSession = async (userId: string) => {
    const t = token();
    const until = new Date(Date.parse(now) + SESSION_DAYS * 86_400_000).toISOString();
    await db.run(`insert into game_sessions(token, user_id, created_at, expires_at) values (?, ?, ?, ?)`, t, userId, now, until);
    const secure = url.protocol === 'https:' ? '; Secure' : '';
    return { 'set-cookie': `${sessionName}=${t}; Path=/; HttpOnly; SameSite=Lax; Max-Age=${SESSION_DAYS * 86_400}${secure}` };
  };
  /** Find the local user for an account, creating it on first sign-in. */
  const enter = async (account: { id: string; email: string; name: string }, agreed = false) => {
    let known = await db.get<User>(`select id, email, name, role, admin_level, banned_at from game_users where id = ?`, account.id);
    // A listed address is a super admin. A creator keeps its games and credit, so it is left as it is.
    const listed = (deps.superAdmins ?? SUPER_ADMINS).includes(account.email.toLowerCase());
    if (known && listed && !known.banned_at && known.role !== 'creator' && (known.role !== 'admin' || known.admin_level)) {
      await db.run(`update game_users set role = 'admin', admin_level = null where id = ?`, known.id);
      await record('admin_listed', known.id, '', known.id);
      known = { ...known, role: 'admin', admin_level: null };
    }
    if (known) {
      need(!known.banned_at, 403, 'banned', 'This account has been suspended.');
      need(known.role !== 'admin' || await adminIpOk(), 403, 'admin_ip', 'Company accounts can only sign in from the company network.');
      if (agreed && known.role !== 'admin') await agree(known.id);
      return known;
    }
    const country = deps.country?.(req) ?? null;
    need(!country || !SIGNUP_BLOCKED.has(country), 403, 'region', 'Sign-up is not available in your region yet. You can still play every game.');
    // No account without agreement. A listed company address is the exception.
    need(agreed || listed, 403, 'agree_first', 'Please agree to the Terms of Use and the Privacy Policy first.');
    await db.run(`insert into game_users(id, email, name, role, country, created_at) values (?, ?, ?, 'player', ?, ?)`, account.id, account.email, account.name || account.email.split('@')[0], country, now);
    await record('sign_up', account.id, country ?? '', account.id);
    if (!listed) await agree(account.id);
    if (listed) {
      need(await adminIpOk(), 403, 'admin_ip', 'Company accounts can only sign in from the company network.');
      await db.run(`update game_users set role = 'admin', admin_level = null where id = ?`, account.id);
      await record('admin_listed', account.id, '', account.id);
    }
    return (await db.get<User>(`select id, email, name, role, banned_at from game_users where id = ?`, account.id))!;
  };
  /** Allow `max` calls of one kind per caller in each window. Callers we cannot tell apart are not limited. */
  const limit = async (name: string, max: number, seconds: number, who: string | null = user?.id ?? ip) => {
    if (!who) return;
    const slot = Math.floor(Date.parse(now) / (seconds * 1000));
    const key = `${name}:${who}`;
    await db.run(`insert into game_rate(key, slot, n) values (?, ?, 1) on conflict(key, slot) do update set n = n + 1`, key, slot);
    const n = Number((await db.get(`select n from game_rate where key = ? and slot = ?`, key, slot))!.n);
    if (n === 1) await db.run(`delete from game_rate where key = ? and slot < ?`, key, slot);
    need(n <= max, 429, 'slow_down', 'Too many requests. Please wait a moment and try again.');
  };
  /** Keep a line about something worth looking back at: who did what to which thing. */
  const record = (action: string, target: string | null, detail = '', by: string | null = user?.id ?? null) =>
    db.run(`insert into game_audit(at, user_id, action, target, detail) values (?, ?, ?, ?, ?)`, now, by, action, target, detail.slice(0, 500));
  const setting = async (key: string) => String((await db.get(`select value from game_settings where key = ?`, key))?.value ?? SETTINGS[key].value);
  if (method !== 'GET' && method !== 'HEAD') await limit('write', 120, 60);

  const balance = async (userId: string) => Number((await db.get(`select coalesce(sum(delta_micro), 0) as n from game_credit_ledger where user_id = ?`, userId))!.n);

  /** When a player's own picture was last changed, or null without one. Pages put it in the picture's address, so a new picture shows at once. */
  const avatarOf = async (userId: string) => ((await db.get(`select updated_at from game_avatars where user_id = ?`, userId))?.updated_at as string | undefined) ?? null;
  // A player's picture and whether the player is a subscriber (the crown on the picture), for every list of players.
  // `now` is a time this server made itself, so it can stand in the statement.
  const AVATAR = `(select a.updated_at from game_avatars a where a.user_id = u.id) as avatar,
    exists (select 1 from game_plus p where p.user_id = u.id and p.status in ('active', 'trialing') and p.until > '${now}') as plus`;
  /** Why this caller may not play a rated game: null when they may. */
  const gateOf = (rating: unknown): 'sign_in' | 'age_missing' | 'too_young' | null => {
    if (!rating || rating === 'all') return null;
    if (!user) return 'sign_in';
    const age = ageOf(user.birth, now);
    return age === null ? 'age_missing' : age < Number(rating) ? 'too_young' : null;
  };
  const openTo = async (gameId: string) => {
    const g = await db.get(`select rating from game_games where id = ? and status = 'listed'`, gameId);
    need(g, 404, 'no_game', 'This game does not exist.');
    const gate = gateOf(g.rating);
    need(gate !== 'sign_in', 401, 'sign_in', 'This game has an age rating. Please sign in first.');
    need(gate !== 'age_missing', 403, 'age_missing', 'This game has an age rating. Please enter your year of birth first.');
    need(gate !== 'too_young', 403, 'too_young', 'This game is for older players.');
  };

  // ───── account ─────

  if (is('POST', '/api/me/profile')) {
    const u = signedIn();
    const b = await body(req);
    if (b.name !== undefined) {
      const name = String(b.name).replace(/\s+/g, ' ').trim();
      need([...name].length >= 2 && [...name].length <= 24, 400, 'bad_name', 'A name has 2 to 24 characters.');
      await db.run(`update game_users set name = ? where id = ?`, name, u.id);
    }
    if (b.bio !== undefined) {
      const bio = String(b.bio).replace(/\s+/g, ' ').trim();
      need([...bio].length <= 160, 400, 'bad_bio', 'The introduction has at most 160 characters.');
      await db.run(`update game_users set bio = ? where id = ?`, bio, u.id);
    }
    if (b.birth !== undefined) {
      // Entered once: otherwise a rating could be walked around by typing another year.
      need(!u.birth || u.birth === b.birth, 400, 'birth_set', 'The year of birth is already set. Write to us if it is wrong.');
      const birth = str(b.birth, 7), age = ageOf(birth, now);
      need(age !== null && Number(birth.slice(5)) >= 1 && Number(birth.slice(5)) <= 12 && age >= 0 && age <= 120, 400, 'bad_birth', 'Please choose the year and month you were born.');
      if (!u.birth) { await db.run(`update game_users set birth = ? where id = ?`, birth, u.id); await record('birth_set', u.id); }
    }
    if (typeof b.hidePlays === 'boolean') {
      await db.run(`update game_users set hide_plays = ? where id = ?`, b.hidePlays ? 1 : 0, u.id);
      if (b.hidePlays) await db.run(`delete from game_presence where user_id = ?`, u.id);
    }
    return json({ ok: true });
  }
  if (is('POST', '/api/me/avatar')) {
    const u = signedIn();
    await limit('avatar', 10, 600);
    const got = /^data:(image\/(?:jpeg|png|webp));base64,([A-Za-z0-9+/=]+)$/.exec(String((await body(req)).image ?? ''));
    need(got && got[2].length <= 60_000, 400, 'bad_image', 'The picture could not be used. Please choose another one.');
    // The first bytes must be what the type says: JPEG, PNG or WebP.
    const head = atob(got[2].slice(0, 16));
    const fits = got[1] === 'image/jpeg' ? head.startsWith('\xff\xd8') : got[1] === 'image/png' ? head.startsWith('\x89PNG') : head.startsWith('RIFF') && head.slice(8, 12) === 'WEBP';
    need(fits, 400, 'bad_image', 'The picture could not be used. Please choose another one.');
    await db.run(`insert into game_avatars(user_id, mime, data, updated_at) values (?, ?, ?, ?) on conflict(user_id) do update set mime = excluded.mime, data = excluded.data, updated_at = excluded.updated_at`, u.id, got[1], got[2], now);
    return json({ ok: true, avatar: now });
  }
  if (is('DELETE', '/api/me/avatar')) {
    const u = signedIn();
    await db.run(`delete from game_avatars where user_id = ?`, u.id);
    return json({ ok: true });
  }
  if ((m = match('GET', /^\/api\/users\/([A-Za-z0-9_-]+)\/avatar$/))) {
    const a = await db.get(`select a.mime, a.data from game_avatars a join game_users u on u.id = a.user_id where a.user_id = ? and u.banned_at is null`, m[1]);
    need(a, 404, 'no_avatar', 'This player has no picture.');
    const bytes = Uint8Array.from(atob(String(a.data)), (c) => c.charCodeAt(0));
    // The address carries the time of the last change, so a copy can be kept for a long time.
    return new Response(bytes, { headers: { 'content-type': String(a.mime), 'cache-control': 'public, max-age=31536000, immutable', 'x-content-type-options': 'nosniff' } });
  }
  if ((m = match('GET', /^\/api\/users\/([A-Za-z0-9_-]+)$/))) {
    const p = await db.get(`select u.id, u.name, u.bio, u.role, u.created_at, u.hide_plays, ${AVATAR} from game_users u where u.id = ? and u.banned_at is null`, m[1]);
    need(p, 404, 'no_user', 'This player does not exist.');
    // How the reader and this player stand: 'self', 'friends', 'asked' (the reader asked), 'asking' (this player asked), 'none'.
    let friend = 'none';
    if (user && user.id === p.id) friend = 'self';
    else if (user) {
      const f = await db.get(`select from_id, accepted_at from game_friends where (from_id = ? and to_id = ?) or (from_id = ? and to_id = ?)`, user.id, p.id, p.id, user.id);
      if (f) friend = f.accepted_at ? 'friends' : f.from_id === user.id ? 'asked' : 'asking';
    }
    // Games played lately are for everyone unless the player keeps them; what is played right now is for friends only.
    const open = friend === 'self' || !Number(p.hide_plays);
    const recent = open ? await db.all(`select g.id, g.title, g.titles, g.cover_a, g.cover_b, max(pl.at) as at from game_plays pl join game_games g on g.id = pl.game_id where pl.user_id = ? and g.status = 'listed' group by g.id order by at desc limit 6`, p.id) : [];
    const now_ = open && (friend === 'friends' || friend === 'self')
      ? await db.get(`select g.id, g.title, g.titles from game_presence pr join game_games g on g.id = pr.game_id where pr.user_id = ? and pr.at > ? and g.status = 'listed'`, p.id, new Date(Date.parse(now) - PLAYING_S * 1000).toISOString())
      : undefined;
    const made = await db.all(`select ${GAME_COLUMNS} from game_games g join game_users u on u.id = g.owner_id where g.owner_id = ? and g.status = 'listed' order by g.plays desc limit 24`, m[1]);
    const best = await db.all(`select g.id, g.title, g.titles, s.score, s.at from game_scores s join game_games g on g.id = s.game_id where s.user_id = ? and s.board = 'main' and g.status = 'listed' order by s.at desc limit 12`, m[1]);
    return json({
      player: { id: p.id, name: p.name, bio: p.bio ?? '', creator: p.role !== 'player', joined: p.created_at, avatar: p.avatar ?? null, plus: !!(await plusOf(db, String(p.id), now)), friend, hidden: !open },
      games: made.map((g) => publicGame(inLang(g, lang))), scores: best.map((s) => ({ id: s.id, title: inLang(s, lang).title, score: s.score, at: s.at })),
      recent: recent.map((g) => ({ id: g.id, title: inLang(g, lang).title, cover: [g.cover_a, g.cover_b], at: g.at })),
      playing: now_ ? { id: now_.id, title: inLang(now_, lang).title } : null,
    });
  }

  if (is('GET', '/api/me')) {
    const site = { devLogin: !!deps.devLogin, accounts: deps.verifyAccount && deps.accounts ? deps.accounts : null, terms };
    if (!user) return json({ user: null, ...site });
    return json({ user: { id: user.id, email: user.email, name: user.name, role: user.role, level, parts: level ? adminParts(level) : [], bio: user.bio ?? '', birth: user.birth, age: ageOf(user.birth, now), avatar: await avatarOf(user.id), plus: !!(await plusOf(db, user.id, now)), hidePlays: Number(user.hide_plays) > 0, agreed: await hasAgreed(user), creditMicro: user.role === 'creator' ? await balance(user.id) : 0,
      rights: { upload: user.role === 'creator' && Number(user.can_upload) > 0, sell: user.role === 'creator' && Number(user.can_sell) > 0 } }, ...site });
  }
  // The subscription. Anyone signed in may take it; it lets a member show a camera picture in a call with friends.
  if (is('GET', '/api/plus')) {
    const open = !!deps.pay?.subscribe;
    if (!user) return json({ open, priceUsd: PLUS.cents / 100, plus: null });
    let mine = await plusOf(db, user.id, now);
    // The paid time we know of is over: the service knows whether it was renewed, also when its notice got lost.
    if (!mine && deps.pay?.subscription) {
      const last = await db.get(`select sub_id from game_plus where user_id = ? and status in ('active', 'trialing', 'past_due') order by until desc limit 1`, user.id);
      if (last) { try { await settlePlus(db, deps.pay, String(last.sub_id), now); mine = await plusOf(db, user.id, now); } catch (e) { console.error('[pay]', e instanceof Error ? e.message : e); } }
    }
    return json({ open, priceUsd: PLUS.cents / 100, plus: mine ? { until: mine.until, ending: mine.ending } : null });
  }
  if (is('POST', '/api/plus/subscribe')) {
    const u = signedIn();
    need(deps.pay?.subscribe, 503, 'pay_closed', 'Paying by card is not open yet.');
    need(u.role !== 'admin', 403, 'admin_no_plus', 'Company accounts do not subscribe.');
    need(!(await plusOf(db, u.id, now)), 409, 'plus_already', 'You already have Nendory Plus.');
    await limit('plus', 10, 3600);
    // Where to come back to: a page of this site, given as a path.
    const from = str((await body(req)).from, 300);
    const back = /^\/(?!\/)[\w\-./?=&%]*$/.test(from) ? from : '/';
    let page: { id: string; url: string };
    try { page = await deps.pay.subscribe({ ref: u.id, amountCents: PLUS.cents, email: u.email, label: PLUS.label, done: url.origin + back, back: url.origin + back }); }
    catch (e) { console.error('[pay]', e instanceof Error ? e.message : e); throw new Fail(502, 'pay_failed', 'The payment page could not be opened. Please try again later.'); }
    await db.run(`insert into game_audit(at, user_id, action, target, detail) values (?, ?, 'plus_open', ?, ?)`, now, u.id, u.id, page.id);
    return json({ ok: true, url: page.url }, 201);
  }
  // Back from the payment page: ask the payment service what came of it.
  if (is('POST', '/api/plus/confirm')) {
    const u = signedIn();
    need(deps.pay?.subscribed, 503, 'pay_closed', 'Paying by card is not open yet.');
    await limit('plus_confirm', 20, 600);
    let ok = false;
    try {
      const page = await deps.pay.subscribed(str((await body(req)).session, 200));
      // Only the member the page was opened for can confirm it.
      if (page && page.ref === u.id) ok = await settlePlus(db, deps.pay, page.subscription, now);
    } catch (e) { console.error('[pay]', e instanceof Error ? e.message : e); throw new Fail(502, 'pay_failed', 'The payment could not be checked. Please try again in a moment.'); }
    const mine = await plusOf(db, u.id, now);
    return json({ ok: ok && !!mine, plus: mine ? { until: mine.until, ending: mine.ending } : null });
  }
  // Stopping does not take anything away at once: the subscription runs to the end of the paid month and is not renewed.
  if (is('POST', '/api/plus/stop') || is('POST', '/api/plus/resume')) {
    const u = signedIn();
    need(deps.pay?.ending, 503, 'pay_closed', 'Paying by card is not open yet.');
    const mine = await plusOf(db, u.id, now);
    need(mine, 404, 'no_plus', 'You have no subscription.');
    await limit('plus_change', 10, 3600);
    try { await deps.pay.ending(mine.id, path.endsWith('/stop')); await settlePlus(db, deps.pay, mine.id, now); }
    catch (e) { console.error('[pay]', e instanceof Error ? e.message : e); throw new Fail(502, 'pay_failed', 'The subscription could not be changed. Please try again in a moment.'); }
    await db.run(`insert into game_audit(at, user_id, action, target, detail) values (?, ?, ?, ?, ?)`, now, u.id, path.endsWith('/stop') ? 'plus_stop' : 'plus_resume', u.id, mine.id);
    const after = await plusOf(db, u.id, now);
    return json({ ok: true, plus: after ? { until: after.until, ending: after.ending } : null });
  }
  // A call with friends: the page asks for a pass into the call with this code. Who may enter, how many rooms and
  // people there are, and who may show a camera is decided here; the browser's word counts for nothing.
  if (is('GET', '/api/call')) return json({ open: !!deps.calls, people: CALL_MAX_PEOPLE });
  if (is('POST', '/api/call/join')) {
    const u = signedIn();
    need(deps.calls, 503, 'call_closed', 'Calls with friends are not open yet.');
    await limit('call', 30, 600);
    const code = str((await body(req)).code, 20).toUpperCase();
    need(/^[A-Z0-9]{6,12}$/.test(code), 400, 'bad_call', 'This invitation is not valid.');
    const room = CALL_PREFIX + code;
    try {
      const live = await deps.calls.rooms();
      const there = live.find((r) => r.name === room);
      // Rooms the call server has closed give their places back; one that was only just opened is given two minutes to appear.
      const fresh = new Date(Date.parse(now) - 120_000).toISOString();
      const names = live.map((r) => r.name);
      await db.run(`delete from game_call_rooms where at < ?${names.length ? ` and room not in (${names.map(() => '?').join(',')})` : ''}`, fresh, ...names);
      if (there) {
        // A full call still lets in someone who is already in it (a second tab takes the place of the first).
        if (there.people >= CALL_MAX_PEOPLE) need((await deps.calls.people(room)).includes(u.id), 409, 'call_full', `This call is full: ${CALL_MAX_PEOPLE} people at most.`);
      } else {
        // Taking a place is one statement, so two requests at the same moment cannot both take the last one.
        const won = await db.run(`insert into game_call_rooms(room, at) select ?, ? where (select count(*) from game_call_rooms where room <> ?) < ? on conflict(room) do update set at = excluded.at`, room, now, room, CALL_MAX_ROOMS);
        need(won === 1, 503, 'call_busy', 'All call rooms are in use just now. Please try again in a few minutes.');
        await deps.calls.open(room);
      }
      const camera = !!(await plusOf(db, u.id, now));
      const pass = await deps.calls.pass({ room, identity: u.id, name: u.name, camera });
      return json({ url: deps.calls.url(), token: pass, camera, people: CALL_MAX_PEOPLE });
    } catch (e) {
      if (e instanceof Fail) throw e;
      console.error('[call]', e instanceof Error ? e.message : e);
      throw new Fail(502, 'call_failed', 'The call could not be opened. Please try again in a moment.');
    }
  }
  // Calling friends into the call: the caller names up to three friends, and each of them sees the ring on
  // whatever page of the site they have open. Only friends can be rung, so nobody is rung by a stranger.
  if (is('POST', '/api/call/ring')) {
    const u = signedIn();
    need(deps.calls, 503, 'call_closed', 'Calls with friends are not open yet.');
    await limit('ring', 20, 600);
    const b = await body(req);
    const code = str(b.code, 20).toUpperCase();
    need(/^[A-Z0-9]{6,12}$/.test(code), 400, 'bad_call', 'This invitation is not valid.');
    const game = await db.get(`select id from game_games where id = ? and status = 'listed'`, str(b.game, 80));
    need(game, 404, 'no_game', 'This game does not exist.');
    const to = [...new Set((Array.isArray(b.to) ? b.to : []).map((x) => str(x, 80)).filter(Boolean))];
    need(to.length >= 1 && to.length <= CALL_MAX_PEOPLE - 1, 400, 'bad_ring', `Choose one to ${CALL_MAX_PEOPLE - 1} friends.`);
    for (const id of to) {
      const f = await db.get(`select 1 as ok from game_friends where ((from_id = ? and to_id = ?) or (from_id = ? and to_id = ?)) and accepted_at is not null`, u.id, id, id, u.id);
      need(f, 403, 'not_friends', 'You can only call your friends.');
    }
    for (const id of to) await db.run(`insert into game_call_rings(code, game_id, from_id, to_id, at, state) values (?, ?, ?, ?, ?, 'ringing') on conflict(code, to_id) do update set at = excluded.at, state = 'ringing', from_id = excluded.from_id, game_id = excluded.game_id`, code, game.id, u.id, id, now);
    await db.run(`delete from game_call_rings where at < ?`, new Date(Date.parse(now) - 86_400_000).toISOString());
    return json({ ok: true, rung: to.length });
  }
  // The caller hung up or stopped waiting: rings that nobody answered stop ringing.
  if (is('POST', '/api/call/ring/stop')) {
    const u = signedIn();
    await db.run(`update game_call_rings set state = 'ended' where from_id = ? and code = ? and state = 'ringing'`, u.id, str((await body(req)).code, 20).toUpperCase());
    return json({ ok: true });
  }
  // ── Showing a game live (server/shows.ts carries the picture; here is only who shows what) ──
  // A player switches it on for the game they are in. The key goes to their game alone; others get the id it stands for.
  if (is('POST', '/api/live/start')) {
    const u = signedIn();
    const game = str((await body(req)).game, 80);
    need(await db.get(`select id from game_games where id = ?`, game), 404, 'no_game', 'There is no such game.');
    const key = token();
    const id = await showId(key);
    await db.run(`delete from game_live where user_id = ?`, u.id);
    await db.run(`insert into game_live(id, user_id, game_id, started_at, beat_at) values (?, ?, ?, ?, ?)`, id, u.id, game, now, now);
    return json({ key, id });
  }
  // The page of the one who shows says every little while that it is still there.
  if (is('POST', '/api/live/beat')) {
    const u = signedIn();
    const id = str((await body(req)).id, 40);
    await db.run(`update game_live set beat_at = ? where user_id = ? and id = ?`, now, u.id, id);
    return json({ ok: true, live: !!(await db.get(`select id from game_live where user_id = ? and id = ?`, u.id, id)) });
  }
  if (is('POST', '/api/live/stop')) {
    const u = signedIn();
    await db.run(`delete from game_live where user_id = ?`, u.id);
    return json({ ok: true });
  }
  // Who shows this game right now. Anybody may ask and anybody may watch.
  if (is('GET', '/api/live')) {
    const game = url.searchParams.get('game') ?? '';
    const since = new Date(Date.parse(now) - LIVE_KEPT_S * 1000).toISOString();
    const rows = await db.all(`select l.id, l.started_at, u.id as user_id, u.name, ${AVATAR} from game_live l join game_users u on u.id = l.user_id
      where l.game_id = ? and l.beat_at > ? and u.banned_at is null order by l.started_at limit 30`, game, since);
    return json({ live: rows.filter((r) => isShowId(r.id)).map((r) => ({ id: r.id, since: r.started_at, user: { id: r.user_id, name: r.name, avatar: r.avatar, plus: !!r.plus } })) });
  }
  if ((m = match('POST', /^\/api\/call\/rings\/(\d+)\/answer$/))) {
    const u = signedIn();
    const yes = (await body(req)).accept === true;
    const ring = await db.get(`select code, game_id from game_call_rings where id = ? and to_id = ? and state = 'ringing' and at > ?`, Number(m[1]), u.id, new Date(Date.parse(now) - RING_S * 1000).toISOString());
    need(ring, 404, 'no_ring', 'This call is no longer ringing.');
    await db.run(`update game_call_rings set state = ? where id = ?`, yes ? 'accepted' : 'declined', Number(m[1]));
    return json({ ok: true, code: ring.code, game: ring.game_id });
  }
  // What a signed-in player's page asks every few seconds: is anyone calling me, and how do my own rings stand.
  // On the way it says which game is being played, which friends may see on the player's card.
  if (is('GET', '/api/pulse')) {
    if (!user) return json({ rings: [], calling: [] });
    const playing = url.searchParams.get('playing') ?? '';
    if (playing && !Number(user.hide_plays) && /^[a-z0-9][a-z0-9-]{0,79}$/.test(playing)) {
      // Written once a minute at most, however often the page asks.
      const was = await db.get(`select game_id, at from game_presence where user_id = ?`, user.id);
      if (!was || was.game_id !== playing || Date.parse(String(was.at)) < Date.parse(now) - 60_000) {
        if (await db.get(`select id from game_games where id = ? and status = 'listed'`, playing)) await db.run(`insert into game_presence(user_id, game_id, at) values (?, ?, ?) on conflict(user_id) do update set game_id = excluded.game_id, at = excluded.at`, user.id, playing, now);
      }
    }
    const fresh = new Date(Date.parse(now) - RING_S * 1000).toISOString();
    const rings = await db.all(`select r.id, r.code, g.id as game_id, g.title, g.titles, u.id as from_id, u.name, ${AVATAR} from game_call_rings r join game_users u on u.id = r.from_id join game_games g on g.id = r.game_id
      where r.to_id = ? and r.state = 'ringing' and r.at > ? and u.banned_at is null order by r.at desc limit 5`, user.id, fresh);
    const code = (url.searchParams.get('call') ?? '').toUpperCase();
    const calling = /^[A-Z0-9]{6,12}$/.test(code)
      ? await db.all(`select u.id, u.name, r.state, r.at from game_call_rings r join game_users u on u.id = r.to_id where r.from_id = ? and r.code = ? and r.at > ? order by r.id`, user.id, code, new Date(Date.parse(now) - 120_000).toISOString())
      : [];
    return json({
      rings: rings.map((r) => ({ id: r.id, code: r.code, game: { id: r.game_id, title: inLang(r, lang).title }, from: { id: r.from_id, name: r.name, avatar: r.avatar ?? null, plus: !!r.plus } })),
      // A ring nobody answered in time is told as 'missed'.
      calling: calling.map((r) => ({ id: r.id, name: r.name, state: r.state === 'ringing' && String(r.at) <= fresh ? 'missed' : r.state })),
    });
  }
  if (is('POST', '/api/auth/session')) {
    need(deps.verifyAccount, 501, 'no_accounts', 'Account sign-in is not set up on this server.');
    await limit('sign_in', 10, 60, ip);
    const b = await body(req);
    const account = await deps.verifyAccount(str(b.token, 4096));
    need(account, 401, 'bad_token', 'The sign-in has expired. Please sign in again.');
    // `agreed` carries the version the person ticked on the sign-up form or in the agreement window.
    const u = await enter(account, b.agreed === terms);
    return json({ ok: true, role: u.role }, 200, await startSession(u.id));
  }
  if (is('POST', '/api/auth/dev-login')) {
    need(deps.devLogin, 404, 'not_found', 'Not found.');
    const b = await body(req);
    const email = str(b.email, 200).toLowerCase();
    need(/^[^@\s]+@[^@\s]+$/.test(email), 400, 'bad_email', 'That is not an e-mail address.');
    const known = await db.get<Row>(`select id from game_users where email = ?`, email);
    // Trial accounts count as agreed, so that development is not stopped by the window; `agreed: false` tries it out.
    const u = await enter({ id: known ? String(known.id) : 'dev-' + slug(email), email, name: email.split('@')[0] }, b.agreed !== false);
    return json({ ok: true, role: u.role }, 200, await startSession(u.id));
  }
  if (is('POST', '/api/agree')) {
    const u = signedIn();
    need((await body(req)).version === terms, 409, 'terms_changed', 'The terms have changed. Please read them again.');
    if (u.role !== 'admin') await agree(u.id);
    return json({ ok: true });
  }
  if (is('POST', '/api/auth/logout')) {
    if (sessionToken) await db.run(`delete from game_sessions where token = ?`, sessionToken);
    return json({ ok: true }, 200, { 'set-cookie': `${sessionName}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0${url.protocol === 'https:' ? '; Secure' : ''}` });
  }
  if (is('POST', '/api/invites/redeem')) {
    const u = signedIn();
    await limit('invite', 10, 3600);
    const code = str((await body(req)).code, 64);
    const inv = await db.get<Row>(`select * from game_invites where code = ?`, code);
    need(inv && !inv.used_by, 400, 'bad_invite', 'This invitation code is not valid or was already used.');
    need(!inv.email || String(inv.email).toLowerCase() === u.email.toLowerCase(), 400, 'bad_invite', 'This invitation was sent to another e-mail address.');
    // The update is the lock: only one request can turn used_by from null.
    const won = await db.run(`update game_invites set used_by = ?, used_at = ? where code = ? and used_by is null`, u.id, now, code);
    need(won === 1, 400, 'bad_invite', 'This invitation code was already used.');
    if (u.role === 'player') await db.run(`update game_users set role = 'creator' where id = ?`, u.id);
    await db.run(`insert into game_credit_ledger(user_id, delta_micro, reason, ref, at) values (?, ?, 'invite', ?, ?)`, u.id, Number(inv.credit_micro), code, now);
    await record('invite_used', u.id, code);
    return json({ ok: true, creditMicro: await balance(u.id) });
  }
  if (is('POST', '/api/vouchers/redeem')) {
    const u = signedIn();
    await limit('voucher', 10, 3600);
    const code = str((await body(req)).code, 64).trim().toUpperCase();
    const v = await db.get<Row>(`select * from game_vouchers where code = ?`, code);
    need(v && !v.used_by && !v.void_at, 400, 'bad_voucher', 'This voucher code is not valid or was already used.');
    need(!v.expires_at || String(v.expires_at) > now, 400, 'voucher_expired', 'This voucher has expired.');
    // The update is the lock: only one request can turn used_by from null.
    const won = await db.run(`update game_vouchers set used_by = ?, used_at = ? where code = ? and used_by is null and void_at is null`, u.id, now, code);
    need(won === 1, 400, 'bad_voucher', 'This voucher code was already used.');
    // The ledger knows a fixed set of reasons; a voucher is an adjustment whose reference says so.
    await db.run(`insert into game_credit_ledger(user_id, delta_micro, reason, ref, at) values (?, ?, 'adjust', ?, ?)`, u.id, Number(v.amount_micro), `voucher:${code}`, now);
    await record('voucher_used', u.id, `${code} ${Number(v.amount_micro) / 1_000_000} USD`);
    return json({ ok: true, addedMicro: Number(v.amount_micro), creditMicro: await balance(u.id) });
  }

  // ───── games, for everyone ─────

  if (is('GET', '/api/games')) {
    const where = [`g.status = 'listed'`];
    const params: Value[] = [];
    // One genre or several, separated by commas.
    const cats = (url.searchParams.get('category') ?? '').split(',').filter(isCategory);
    if (cats.length) { where.push(`g.category in (${cats.map(() => '?').join(', ')})`); params.push(...cats); }
    // Tags, separated by commas: a game must carry every one of them.
    for (const tag of cleanTags(url.searchParams.get('tags'))) { where.push(`g.tags like ?`); params.push(`%,${tag},%`); }
    // Every word must be somewhere in the title, the description or the creator's name.
    const q = (url.searchParams.get('q') ?? '').trim().slice(0, 60);
    for (const word of q.split(/\s+/).filter(Boolean).slice(0, 5)) {
      where.push(`(g.title like ? escape '\\' or g.blurb like ? escape '\\' or g.titles like ? escape '\\' or g.blurbs like ? escape '\\' or u.name like ? escape '\\')`);
      const like = '%' + word.replace(/[\\%_]/g, '\\$&') + '%';
      params.push(like, like, like, like, like);
    }
    // Published within the last so many days.
    const days = Math.floor(Number(url.searchParams.get('days')));
    if (days >= 1 && days <= 3650) { where.push('g.created_at >= ?'); params.push(new Date(Date.parse(now) - days * 86_400_000).toISOString()); }
    const orientation = url.searchParams.get('orientation');
    if (orientation === 'portrait' || orientation === 'landscape') { where.push('g.orientation = ?'); params.push(orientation); }
    // Games that at least this many people can play at the same time.
    const together = Math.floor(Number(url.searchParams.get('players')));
    if (together >= 2) { where.push('g.players >= ?'); params.push(together); }
    // Nothing rated above this: 'all', '12' or '15'.
    const upTo = RATINGS.indexOf(url.searchParams.get('rating') ?? '');
    if (upTo >= 0) { where.push(`g.rating in (${RATINGS.slice(0, upTo + 1).map(() => '?').join(', ')})`); params.push(...RATINGS.slice(0, upTo + 1)); }
    // Length of one round, in minutes.
    const least = Math.floor(Number(url.searchParams.get('min_minutes'))), most = Math.floor(Number(url.searchParams.get('max_minutes')));
    if (least >= 1) { where.push('g.minutes >= ?'); params.push(least); }
    if (most >= 1) { where.push('g.minutes <= ?'); params.push(most); }
    const featured = url.searchParams.get('featured') === '1';
    if (featured) where.push('g.featured > 0');
    const order = featured ? 'g.featured asc' : { popular: 'g.plays desc, g.created_at desc', new: 'g.created_at desc', liked: 'likes desc, g.plays desc', short: 'g.minutes asc, g.plays desc', name: 'g.title collate nocase asc' }[url.searchParams.get('sort') ?? 'popular'] ?? 'g.plays desc';
    const limit = Math.min(100, Math.max(1, Number(url.searchParams.get('limit')) || 60));
    const rows = await db.all(`select ${GAME_COLUMNS} from game_games g join game_users u on u.id = g.owner_id where ${where.join(' and ')} order by ${order} limit ${limit}`, ...params);
    return json({ games: rows.map((g) => publicGame(inLang(g, lang))) });
  }
  if ((m = match('GET', /^\/api\/games\/([a-z0-9-]+)$/))) {
    const g = await db.get(`select ${GAME_COLUMNS} from game_games g join game_users u on u.id = g.owner_id where g.id = ?`, m[1]);
    // An unlisted game is visible to its owner and to the company only.
    need(g && (g.status === 'listed' || (user && (user.id === g.owner_id || user.role === 'admin'))), 404, 'no_game', 'This game does not exist.');
    const mine = user ? {
      liked: !!(await db.get(`select 1 as x from game_likes where user_id = ? and game_id = ?`, user.id, m[1])),
      favorite: !!(await db.get(`select 1 as x from game_favorites where user_id = ? and game_id = ?`, user.id, m[1])),
    } : { liked: false, favorite: false };
    // The game's own page also gets what it tells players: the description, and the manual when the game keeps one here
    // (a game from before keeps its manual as a file of its build).
    const texts = textsOf(g);
    return json({ game: publicGame(inLang(g, lang), { ...mine, gate: gateOf(g.rating), about: hasTexts(texts.about) ? texts.about : null, manual: hasTexts(texts.manual) ? texts.manual : null }) });
  }
  if ((m = match('GET', /^\/api\/games\/([a-z0-9-]+)\/rank$/))) {
    const board = str(url.searchParams.get('board'), 32) || 'main';
    // With friends=1: only the caller and the caller's friends.
    if (url.searchParams.get('friends') === '1') {
      const u = signedIn();
      const rows = await db.all(`select u.id as user, u.name, ${AVATAR}, s.score, s.at, s.user_id = ? as me from game_scores s join game_users u on u.id = s.user_id
        where s.game_id = ? and s.board = ? and (s.user_id = ? or s.user_id in (${FRIEND_IDS})) order by s.score desc, s.at asc limit 50`, u.id, m[1], board, u.id, u.id, u.id, u.id);
      return json({ rank: rows.map((r) => ({ ...r, me: !!r.me, plus: !!r.plus })) });
    }
    const rows = await db.all(`select u.id as user, u.name, ${AVATAR}, s.score, s.at, s.user_id = ? as me from game_scores s join game_users u on u.id = s.user_id where s.game_id = ? and s.board = ? order by s.score desc, s.at asc limit 50`, user?.id ?? '', m[1], board);
    return json({ rank: rows.map((r) => ({ ...r, me: !!r.me, plus: !!r.plus })) });
  }
  if ((m = match('POST', /^\/api\/games\/([a-z0-9-]+)\/play$/))) {
    await openTo(m[1]);
    // A company account trying a game out is not a play.
    if (user?.role === 'admin') return json({ ok: true });
    await db.run(`update game_games set plays = plays + 1 where id = ? and status = 'listed'`, m[1]);
    await db.run(`insert into game_plays(game_id, user_id, at) values (?, ?, ?)`, m[1], user?.id ?? null, now);
    return json({ ok: true });
  }
  // The game runs on another address and cannot see who is signed in. The page asks for a ticket here and hands
  // it to the game, which shows it once at the gate (server/gate.ts).
  if ((m = match('POST', /^\/api\/games\/([a-z0-9-]+)\/ticket$/))) {
    const u = signedIn();
    await openTo(m[1]);
    return json({ ticket: await newTicket(db, u.id, m[1], new Date(now)) });
  }
  if ((m = match('POST', /^\/api\/games\/([a-z0-9-]+)\/score$/))) {
    const u = signedIn();
    const b = await body(req);
    const score = Math.floor(Number(b.score));
    const board = str(b.board, 32) || 'main';
    need(Number.isFinite(score) && score >= 0 && score <= 1e12, 400, 'bad_score', 'That score is not valid.');
    await openTo(m[1]);
    // A game whose results the platform decides itself hands its scores in at the gate (server/gate.ts), not here.
    need(!['medium', 'strong'].includes(String((await db.get(`select gate from game_games where id = ?`, m[1]))?.gate)), 403, 'by_gate', 'This game hands in its scores itself.');
    await db.run(`insert into game_scores(game_id, user_id, board, score, at) values (?, ?, ?, ?, ?)
      on conflict(game_id, user_id, board) do update set score = excluded.score, at = excluded.at where excluded.score > game_scores.score`, m[1], u.id, board, score, now);
    const best = await db.get(`select score from game_scores where game_id = ? and user_id = ? and board = ?`, m[1], u.id, board);
    return json({ ok: true, best: best!.score });
  }
  if ((m = /^\/api\/games\/([a-z0-9-]+)\/(like|favorite)$/.exec(path)) && (method === 'POST' || method === 'DELETE')) {
    const u = signedIn();
    const table = m[2] === 'like' ? 'game_likes' : 'game_favorites';
    need(await db.get(`select 1 as x from game_games where id = ? and status = 'listed'`, m[1]), 404, 'no_game', 'This game does not exist.');
    if (method === 'POST') await db.run(`insert or ignore into ${table}(user_id, game_id, at) values (?, ?, ?)`, u.id, m[1], now);
    else await db.run(`delete from ${table} where user_id = ? and game_id = ?`, u.id, m[1]);
    const n = await db.get(`select count(*) as n from game_likes where game_id = ?`, m[1]);
    return json({ ok: true, likes: n!.n });
  }
  // ───── comments ─────

  if ((m = match('GET', /^\/api\/games\/([a-z0-9-]+)\/comments$/))) {
    // Everyone sees what was reviewed; the writer also sees their own comments that wait or were turned down.
    const rows = await db.all(`select c.id, u.id as user, u.name, ${AVATAR}, c.body, c.status, c.at, c.user_id = ? as mine from game_comments c join game_users u on u.id = c.user_id
      where c.game_id = ? and (c.status = 'shown' or c.user_id = ?) order by c.id desc limit 100`, user?.id ?? '', m[1], user?.id ?? '');
    return json({ comments: rows.map((c) => ({ ...c, mine: !!c.mine, plus: !!c.plus })) });
  }
  if ((m = match('POST', /^\/api\/games\/([a-z0-9-]+)\/comments$/))) {
    const u = signedIn();
    await limit('comment', 6, 600);
    const text = String((await body(req)).text ?? '').replace(/\s+/g, ' ').trim();
    need(text.length >= 1 && [...text].length <= 500, 400, 'bad_comment', 'A comment has 1 to 500 characters.');
    const g = await db.get(`select title from game_games where id = ? and status = 'listed'`, m[1]);
    need(g, 404, 'no_game', 'This game does not exist.');
    let status = 'pending';
    let note: string | null = null;
    if (deps.reviewComment) {
      try {
        const v = await deps.reviewComment({ text, game: String(g.title) });
        status = v.ok ? 'shown' : 'hidden';
        note = v.note?.slice(0, 300) ?? null;
      } catch { /* the reviewer is down: the comment waits for a person */ }
    }
    await db.run(`insert into game_comments(game_id, user_id, body, status, note, reviewed_by, reviewed_at, at) values (?, ?, ?, ?, ?, ?, ?, ?)`,
      m[1], u.id, text, status, note, status === 'pending' ? null : 'ai', status === 'pending' ? null : now, now);
    return json({ ok: true, status });
  }
  if ((m = match('DELETE', /^\/api\/comments\/(\d+)$/))) {
    const u = signedIn();
    const hit = u.role === 'admin'
      ? await db.run(`delete from game_comments where id = ?`, Number(m[1]))
      : await db.run(`delete from game_comments where id = ? and user_id = ?`, Number(m[1]), u.id);
    need(hit === 1, 404, 'no_comment', 'This comment does not exist.');
    if (u.role === 'admin') await record('comment_deleted', m[1]);
    return json({ ok: true });
  }

  // ───── friends ─────

  if (is('GET', '/api/friends')) {
    const u = signedIn();
    let code = (await db.get(`select code from game_friend_codes where user_id = ?`, u.id))?.code;
    for (let i = 0; !code && i < 5; i++) {
      const fresh = friendCode();
      // A code somebody already has is refused by the unique index: try another.
      try { await db.run(`insert into game_friend_codes(user_id, code) values (?, ?)`, u.id, fresh); code = fresh; } catch { /* taken */ }
    }
    need(code, 500, 'internal', 'Something went wrong on our side.');
    const friends = await db.all(`select u.id, u.name, ${AVATAR}, f.accepted_at as since from game_friends f join game_users u on u.id = case when f.from_id = ? then f.to_id else f.from_id end
      where (f.from_id = ? or f.to_id = ?) and f.accepted_at is not null and u.banned_at is null order by u.name`, u.id, u.id, u.id);
    const incoming = await db.all(`select u.id, u.name, ${AVATAR}, f.at from game_friends f join game_users u on u.id = f.from_id where f.to_id = ? and f.accepted_at is null and u.banned_at is null order by f.at desc`, u.id);
    const outgoing = await db.all(`select u.id, u.name, ${AVATAR}, f.at from game_friends f join game_users u on u.id = f.to_id where f.from_id = ? and f.accepted_at is null order by f.at desc`, u.id);
    const crowned = (rows: typeof friends) => rows.map((r) => ({ ...r, plus: !!r.plus }));
    return json({ code, friends: crowned(friends), incoming: crowned(incoming), outgoing: crowned(outgoing) });
  }
  if (is('POST', '/api/friends')) {
    const u = signedIn();
    await limit('friend', 20, 3600);
    const b = await body(req);
    const code = String(b.code ?? '').toUpperCase().replace(/[^A-Z0-9]/g, '');
    // By the friend's code, or straight from a player's card by their id. Company accounts are nobody's friends.
    const other = typeof b.id === 'string'
      ? await db.get(`select u.id, u.name from game_users u where u.id = ? and u.banned_at is null and u.role <> 'admin'`, str(b.id, 80))
      : await db.get(`select u.id, u.name from game_friend_codes c join game_users u on u.id = c.user_id where c.code = ? and u.banned_at is null`, code);
    need(other, 404, 'no_friend_code', typeof b.id === 'string' ? 'This player does not exist.' : 'Nobody has this friend code.');
    need(other.id !== u.id, 400, 'own_code', 'This is your own code.');
    const n = Number((await db.get(`select count(*) as n from game_friends where from_id = ? or to_id = ?`, u.id, u.id))!.n);
    need(n < MAX_FRIENDS, 400, 'friends_full', 'Your friends list is full.');
    // If the other one already asked, this is the yes.
    const theirs = await db.run(`update game_friends set accepted_at = coalesce(accepted_at, ?) where from_id = ? and to_id = ?`, now, other.id, u.id);
    if (theirs === 0) await db.run(`insert or ignore into game_friends(from_id, to_id, at) values (?, ?, ?)`, u.id, other.id, now);
    return json({ ok: true, name: other.name, friends: theirs === 1 });
  }
  if ((m = match('POST', /^\/api\/friends\/([A-Za-z0-9_-]+)\/accept$/))) {
    const u = signedIn();
    const hit = await db.run(`update game_friends set accepted_at = ? where from_id = ? and to_id = ? and accepted_at is null`, now, m[1], u.id);
    need(hit === 1, 404, 'no_request', 'This request is no longer there.');
    return json({ ok: true });
  }
  // Takes back a request, turns one down, or ends a friendship: all the same row going away.
  if ((m = match('DELETE', /^\/api\/friends\/([A-Za-z0-9_-]+)$/))) {
    const u = signedIn();
    await db.run(`delete from game_friends where (from_id = ? and to_id = ?) or (from_id = ? and to_id = ?)`, u.id, m[1], m[1], u.id);
    return json({ ok: true });
  }

  if (is('GET', '/api/favorites')) {
    const u = signedIn();
    const rows = await db.all(`select ${GAME_COLUMNS} from game_favorites f join game_games g on g.id = f.game_id join game_users u on u.id = g.owner_id where f.user_id = ? and g.status = 'listed' order by f.at desc`, u.id);
    return json({ games: rows.map((g) => publicGame(inLang(g, lang))) });
  }

  // What the player played: one line per game, the last one played first.
  if (is('GET', '/api/history')) {
    const u = signedIn();
    const rows = await db.all(`select ${GAME_COLUMNS}, h.last_at, h.times, (select max(score) from game_scores s where s.game_id = g.id and s.user_id = ?) as best
      from (select game_id, max(at) as last_at, count(*) as times from game_plays where user_id = ? group by game_id) h
      join game_games g on g.id = h.game_id join game_users u on u.id = g.owner_id where g.status = 'listed' order by h.last_at desc limit 200`, u.id, u.id);
    return json({ games: rows.map((g) => publicGame(inLang(g, lang), { lastPlayed: g.last_at, timesPlayed: g.times, best: g.best ?? null })) });
  }
  // Forgetting keeps the rows, because a game's play count stands on them; they only stop belonging to the player.
  if (is('DELETE', '/api/history')) {
    const u = signedIn();
    return json({ ok: true, removed: await db.run(`update game_plays set user_id = null where user_id = ?`, u.id) });
  }
  if ((m = match('DELETE', /^\/api\/history\/([a-z0-9-]+)$/))) {
    const u = signedIn();
    return json({ ok: true, removed: await db.run(`update game_plays set user_id = null where user_id = ? and game_id = ?`, u.id, m[1]) });
  }

  // ───── studio, for creators ─────

  if (is('GET', '/api/studio/games')) {
    const u = creator();
    const rows = await db.all(`select ${GAME_COLUMNS}, (select coalesce(sum(share_micro), 0) from game_earnings_ledger e where e.game_id = g.id and e.user_id = g.owner_id and e.source != 'payout') as earned_micro
      from game_games g join game_users u on u.id = g.owner_id where g.owner_id = ? order by g.updated_at desc`, u.id);
    return json({ games: rows.map((g) => publicGame(g, { earnedMicro: g.earned_micro })) });
  }
  if (is('POST', '/api/studio/games')) {
    const u = creator();
    await limit('create', 20, 3600);
    const b = await body(req);
    const idea = str(b.idea, 2000);
    need(idea.length >= 4, 400, 'no_idea', 'Describe the game in a sentence first.');
    need(await balance(u.id) > 0, 402, 'no_credit', 'Your creation credit is used up.');
    const title = str(b.title, 60) || idea.split(/[.。!！?？\n]/)[0].slice(0, 40);
    const category = isCategory(str(b.category, 20)) ? str(b.category, 20) : 'casual';
    const tags = packTags(cleanTags(b.tags));
    const orientation = b.orientation === 'landscape' ? 'landscape' : 'portrait';
    let id = slug(title) || 'game';
    if (await db.get(`select 1 as x from game_games where id = ?`, id)) id = `${id}-${token().slice(0, 6)}`;
    await db.run(`insert into game_games(id, owner_id, title, blurb, category, tags, orientation, cover_a, cover_b, created_at, updated_at) values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
      id, u.id, title, '', category, tags, orientation, '#2a1f6b', '#0b0c10', now, now);
    await db.run(`insert into game_versions(game_id, n, prompt, created_at) values (?, 1, ?, ?)`, id, idea, now);
    // The job is only queued here. The generation worker (gen/worker.ts) takes it when it is free;
    // this server never calls a model itself.
    await db.run(`insert into game_jobs(user_id, game_id, kind, created_at, updated_at) values (?, ?, 'generate', ?, ?)`, u.id, id, now, now);
    const job = await db.get(`select id from game_jobs where game_id = ? order by id desc limit 1`, id);
    await logPrompt(db, { gameId: id, userId: u.id, version: 1, jobId: Number(job!.id), source: 'creator', step: 'idea', body: idea }, now);
    // A creator who switched "all by itself" off confirms each step; the worker reads that from the job's notes.
    if (b.auto === false) await db.run(`insert into game_job_events(job_id, step, code, data, at) values (?, 'flow', 'auto', '{"on":false}', ?)`, job!.id, now);
    return json({ ok: true, id, job: job!.id }, 201);
  }
  // What making a game is likely to cost, shown before the creator starts. From what finished runs did cost once
  // there are a few; until then a rough range that nothing was measured for.
  if (is('GET', '/api/studio/estimate')) {
    const markup = (await markupOf(db, creator().id)).times;
    // Every game gets its pictures and its cover from the image model. Until a few runs were measured, the range
    // is a rough one: the text models, and between a handful of pictures and the most a game may have.
    const rough = { low: 2_000_000 + Math.ceil(5 * REDO_COST.image * markup), high: 5_000_000 + Math.ceil(19 * REDO_COST.image * markup) };
    const done = await db.all(`select cost_micro from game_jobs where kind = 'generate' and status = 'done' and cost_micro > 0 order by id desc limit 20`);
    if (done.length < 3) return json({ lowMicro: rough.low, highMicro: rough.high, measured: done.length });
    const costs = done.map((j) => Number(j.cost_micro) * markup).sort((a, b) => a - b);
    return json({ lowMicro: Math.round(costs[0]), highMicro: Math.round(costs[costs.length - 1]), measured: done.length });
  }
  // The workbench of one game: every run that made or changed it, step by step, with what the steps produced.
  if ((m = match('GET', /^\/api\/studio\/games\/([a-z0-9-]+)\/board$/))) {
    const u = signedIn();
    const id = m[1];
    const g = await db.get(`select ${GAME_COLUMNS} from game_games g join game_users u on u.id = g.owner_id where g.id = ?`, id);
    need(g && (g.owner_id === u.id || u.role === 'admin'), 404, 'no_game', 'This game does not exist.');
    // The figures on the workbench are the owner's prices, also when a member of staff looks.
    const markup = (await markupOf(db, String(g.owner_id))).times;
    const jobs = await db.all(`select j.id, j.kind, j.status, j.step, j.error, j.cost_micro, j.progress, j.created_at, j.updated_at,
      (select p.body from game_prompts p where p.job_id = j.id and p.source = 'creator' order by p.id limit 1) as ask,
      (select p.step from game_prompts p where p.job_id = j.id and p.source = 'creator' order by p.id limit 1) as ask_step
      from game_jobs j where j.game_id = ? and j.kind in ('generate', 'edit') order by j.id`, id);
    const events = await db.all(`select e.id, e.job_id, e.step, e.code, e.data, e.at from game_job_events e join game_jobs j on j.id = e.job_id where j.game_id = ? order by e.id`, id);
    const read = async (path: string): Promise<Row | null> => {
      const bytes = await deps.studioFile?.(id, path);
      if (!bytes) return null;
      try { const v = JSON.parse(new TextDecoder().decode(bytes)); return v && typeof v === 'object' ? v : null; } catch { return null; }
    };
    const plan = await read('.gen/plan.json'), art = await read('.gen/art.json'), assets = await read('.gen/assets.json'), old = await read('.gen/old.json');
    const shop = (await read('.gen/store.json')) as { cover?: { prompt?: unknown }; icon?: { prompt?: unknown } } | null;
    const notes = (await read('.gen/notes.json')) ?? {}, finished = await read('.gen/done.json'), checked = await read('.gen/code.json');
    // How the first generation stands between its steps: waiting for the creator, about to go on by itself, or neither.
    const main = jobs.find((j) => j.kind === 'generate');
    const mine = events.filter((e) => e.job_id === main?.id);
    const said = (code: string) => mine.filter((e) => e.step === 'flow' && e.code === code).pop();
    const lastNote = mine.filter((e) => e.step !== 'flow').pop();
    const waits = main?.status === 'queued' && /^wait:/.test(String(main.step ?? '')) ? String(main.step).slice(5) : null;
    const soon = main?.status === 'running' && lastNote?.code === 'soon' && !mine.some((e) => e.step === 'flow' && e.code === 'go' && Number(e.id) > Number(lastNote.id)) ? JSON.parse(String(lastNote.data)) : null;
    // A step whose result is on the machine but which is not in the list of finished steps is out of date.
    const has: Record<string, unknown> = { plan, art: art && (art.style || (Array.isArray(art.images) && art.images.length)), sound: art && Array.isArray(art.sounds) && art.sounds.length, code: checked };
    // Games from before art and sound were steps of their own kept both under "assets".
    const stands = Array.isArray(finished) ? [...(finished as unknown[]), ...((finished as unknown[]).includes('assets') ? ['art', 'sound'] : [])] : null;
    const stale = stands ? FLOW_PARTS.filter((p) => has[p] && !stands.includes(p)) : [];
    const rows = (v: unknown) => (Array.isArray(v) ? (v.filter((x) => x && typeof x === 'object').slice(0, 40) as Row[]) : []);
    const music = art?.music && typeof art.music === 'object' ? (art.music as Row) : null;
    const look = plan?.look && typeof plan.look === 'object' ? (plan.look as Row) : {};
    return json({
      game: publicGame(g),
      // The server's clock, so that the workbench can tell how long a step has been running whatever the device's clock says.
      now,
      // The store picture, once it was made, and the icon, which is only made when the creator asks for one.
      cover: !!(await deps.studioFile?.(id, 'cover.png')),
      icon: !!(await deps.studioFile?.(id, 'icon.png')),
      // The words each of the two is drawn from, for the creator to read and change.
      store: { cover: str(shop?.cover?.prompt, 2000), icon: str(shop?.icon?.prompt, 2000) },
      creditMicro: await balance(String(g.owner_id)),
      // What the game page tells players, and whether the creator has confirmed each of the two.
      texts: { ...textsOf(g), manualOk: Number(g.manual_ok) > 0, aboutOk: Number(g.about_ok) > 0 },
      flow: { job: main?.id ?? null, auto: said('auto') ? JSON.parse(String(said('auto')!.data)).on !== false : true, wait: waits, soon: soon && { part: String(soon.part), leftMs: Math.max(0, Date.parse(String(soon.until)) - Date.parse(now)) }, stale,
        notes: { plan: str(notes.plan, 2000), art: str(notes.art, 2000), sound: str(notes.sound, 2000), code: str(notes.code, 2000) } },
      jobs: jobs.map((j) => ({
        id: j.id, kind: j.kind, status: j.status, step: j.step, error: j.error, ask: j.ask ?? '', redo: redoOf(j.ask_step), costMicro: Math.ceil(Number(j.cost_micro) * markup), created: j.created_at, updated: j.updated_at,
        // How far the build is while this run builds: { p: 0-100, s: stage }.
        build: j.status === 'running' ? buildProgress(j.progress) : null,
        events: events.filter((e) => e.job_id === j.id && e.step !== 'flow').map((e) => ({ id: e.id, step: e.step, code: e.code, data: JSON.parse(String(e.data)), at: e.at })),
      })),
      // Only what a creator reads: the design in short, the list of pictures and sounds. Never the program.
      plan: plan && { title: plan.title, blurb: plan.blurb, loop: plan.loop, end: plan.end, score: plan.score, difficulty: plan.difficulty,
        actions: rows(plan.actions).map((a) => ({ name: a.name, does: a.does })), scenes: rows(plan.scenes).map((s) => ({ name: s.name, what: s.what })),
        // What the design asks to be made: the art, the sound and the program all start from this list.
        pictures: rows(plan.pictures).map((i) => ({ class: i.class === 'ui' || i.class === 'fx' ? i.class : 'game', name: i.name, for: i.for })),
        sounds: [...rows(plan.sounds), ...(plan.music && typeof plan.music === 'object' ? [plan.music as Row] : [])].map((x) => ({ name: x.name, for: x.for })) },
      art: art && { style: art.style, view: art.view || look.view, palette: rows(rows(art.palette).length ? art.palette : look.palette).map((c) => ({ hex: c.hex, role: c.role })),
        images: rows(art.images).map((i) => ({ class: i.class === 'ui' || i.class === 'fx' ? i.class : 'game', name: i.name, for: i.for, prompt: i.prompt })), sounds: rows(art.sounds).map((s) => ({ name: s.name, for: s.for, prompt: s.prompt })),
        music: music && { name: music.name, for: music.for, prompt: music.prompt } },
      // `placeholder`: the real one could not be made and a plain stand-in is in its place.
      assets: rows(assets).map((a) => ({ kind: a.kind, name: a.name, file: a.file, placeholder: Boolean(a.placeholder) })),
      // Earlier takes of pictures and sounds that were made again, and what making one again is likely to cost.
      old: rows(old).map((o) => ({ kind: o.kind, name: o.name, k: o.k, prompt: o.prompt, file: o.file })),
      redo: { imageMicro: Math.ceil(REDO_COST.image * markup), soundLowMicro: Math.ceil(REDO_COST.soundLow * markup), soundHighMicro: Math.ceil(REDO_COST.soundHigh * markup) },
    });
  }
  if ((m = match('GET', /^\/api\/studio\/games\/([a-z0-9-]+)\/files\/((?:(?:assets|old)\/[a-z0-9_-]+(?:\/[a-z0-9_-]+)*|cover|icon)\.(png|wav))$/))) {
    const u = signedIn();
    const g = await db.get(`select owner_id from game_games where id = ?`, m[1]);
    need(g && (g.owner_id === u.id || u.role === 'admin'), 404, 'no_game', 'This game does not exist.');
    const bytes = await deps.studioFile?.(m[1], m[2]);
    need(bytes, 404, 'no_file', 'This file does not exist.');
    return new Response(bytes as BodyInit, { headers: { 'content-type': m[3] === 'png' ? 'image/png' : 'audio/wav', 'cache-control': 'private, max-age=60' } });
  }
  // The files of the game as a list of names and sizes. A creator sees how the project is laid out, not what is in it.
  if ((m = match('GET', /^\/api\/studio\/games\/([a-z0-9-]+)\/tree$/))) {
    const u = signedIn();
    const g = await db.get(`select owner_id from game_games where id = ?`, m[1]);
    need(g && (g.owner_id === u.id || u.role === 'admin'), 404, 'no_game', 'This game does not exist.');
    // Working notes of the generation and takes that were set aside are not part of the project.
    const files = ((await deps.studioTree?.(m[1])) ?? []).filter((f) => !/(^|\/)\./.test(f.path) && !f.path.startsWith('old/')).sort((a, b) => a.path.localeCompare(b.path)).slice(0, 2000);
    return json({ files });
  }
  if ((m = match('GET', /^\/api\/studio\/jobs\/(\d+)$/))) {
    const u = creator();
    const job = await db.get(`select id, game_id, kind, status, step, error, updated_at from game_jobs where id = ? and user_id = ?`, Number(m[1]), u.id);
    need(job, 404, 'no_job', 'This job does not exist.');
    // The page asks again every moment with the number of the last line it has, and gets only what is new.
    const after = Number(url.searchParams.get('after')) || 0;
    const events = await db.all(`select id, step, code, data, at from game_job_events where job_id = ? and id > ? and step != 'flow' order by id limit 200`, Number(job.id), after);
    return json({ job, events: events.map((e) => ({ ...e, data: JSON.parse(String(e.data)) })) });
  }
  // The creator changes the manual or the description, or confirms it as it stands. Writing costs nothing.
  if ((m = match('POST', /^\/api\/studio\/games\/([a-z0-9-]+)\/texts$/))) {
    const u = creator();
    const b = await body(req), which = b.which === 'manual' || b.which === 'about' ? b.which : null;
    need(which, 400, 'bad_kind', 'Say which text: the manual or the description.');
    const g = await db.get(`select status, manual, about from game_games where id = ? and owner_id = ?`, m[1], u.id);
    need(g, 404, 'no_game', 'This game does not exist.');
    // What players of a listed game read was reviewed; it does not change behind the reviewer's back.
    need(g.status !== 'review' && g.status !== 'listed', 400, 'texts_locked', 'The texts of a game that is in review or listed cannot be changed.');
    const kept = textsOf(g);
    const next = b.value === undefined ? kept[which] : cleanTexts({ [which]: b.value })[which];
    need(hasTexts(next), 400, 'no_text', which === 'manual' ? 'A manual needs its goal and at least one step, in at least one language.' : 'Write the description first, in at least one language.');
    await db.run(`update game_games set ${which} = ?, ${which}_ok = ?, updated_at = ? where id = ?`, JSON.stringify(next), b.confirm === true ? 1 : 0, now, m[1]);
    return json({ ok: true });
  }
  if ((m = match('POST', /^\/api\/studio\/games\/([a-z0-9-]+)\/submit$/))) {
    const u = creator();
    const g = await db.get(`select status, playable, manual, about, manual_ok, about_ok from game_games where id = ? and owner_id = ?`, m[1], u.id);
    need(g, 404, 'no_game', 'This game does not exist.');
    need(g.playable === 1, 400, 'not_built', 'The game has to be built before it can be reviewed.');
    need(g.status === 'draft' || g.status === 'rejected' || g.status === 'unlisted', 400, 'bad_status', 'This game is already in review or listed.');
    // Players read the manual and the description, so the creator stands for both: each has to be there and confirmed.
    const texts = textsOf(g);
    need(hasTexts(texts.manual) && hasTexts(texts.about) && Number(g.manual_ok) > 0 && Number(g.about_ok) > 0, 400, 'texts_unconfirmed', 'Confirm the manual and the description of the game first.');
    await db.run(`update game_games set status = 'review', review_note = null, updated_at = ? where id = ?`, now, m[1]);
    return json({ ok: true });
  }
  if ((m = match('POST', /^\/api\/studio\/games\/([a-z0-9-]+)\/edit$/))) {
    const u = creator();
    const ask = str((await body(req)).ask, 2000);
    need(ask.length >= 4, 400, 'no_ask', 'Say what should change first.');
    need(await db.get(`select 1 as x from game_games where id = ? and owner_id = ?`, m[1], u.id), 404, 'no_game', 'This game does not exist.');
    need(await balance(u.id) > 0, 402, 'no_credit', 'Your creation credit is used up.');
    const n = Number((await db.get(`select coalesce(max(n), 0) as n from game_versions where game_id = ?`, m[1]))!.n) + 1;
    await db.run(`insert into game_versions(game_id, n, prompt, created_at) values (?, ?, ?, ?)`, m[1], n, ask, now);
    await db.run(`insert into game_jobs(user_id, game_id, kind, created_at, updated_at) values (?, ?, 'edit', ?, ?)`, u.id, m[1], now, now);
    const job = await db.get(`select id from game_jobs where game_id = ? order by id desc limit 1`, m[1]);
    await logPrompt(db, { gameId: m[1], userId: u.id, version: n, jobId: Number(job!.id), source: 'creator', step: 'edit', body: ask }, now);
    return json({ ok: true, job: job!.id, version: n }, 201);
  }
  /** Queues a run that makes one part of a game again; the generation worker reads what to do from the step. */
  const queueRedo = async (userId: string, id: string, label: string, step: string, prompt: string) => {
    const n = Number((await db.get(`select coalesce(max(n), 0) as n from game_versions where game_id = ?`, id))!.n) + 1;
    await db.run(`insert into game_versions(game_id, n, prompt, created_at) values (?, ?, ?, ?)`, id, n, label.slice(0, 2000), now);
    await db.run(`insert into game_jobs(user_id, game_id, kind, created_at, updated_at) values (?, ?, 'edit', ?, ?)`, userId, id, now, now);
    const job = await db.get(`select id from game_jobs where game_id = ? order by id desc limit 1`, id);
    await logPrompt(db, { gameId: id, userId, version: n, jobId: Number(job!.id), source: 'creator', step, body: prompt }, now);
    return { job: job!.id, version: n };
  };
  // One picture or sound made again from changed words, or an earlier take of it brought back. It runs as an
  // edit whose request names what to redo; the generation worker reads that name from the request's step.
  if ((m = match('POST', /^\/api\/studio\/games\/([a-z0-9-]+)\/redo$/))) {
    const u = creator();
    const id = m[1], b = await body(req);
    const kind = str(b.kind, 10), name = str(b.name, 40), use = b.use === undefined || b.use === null ? null : Math.floor(Number(b.use));
    // The store picture and the icon are not in the game's list of assets and need no words: they have their own.
    const shop = kind === 'store', texts = kind === 'texts';
    need(kind === 'image' || kind === 'sound' || kind === 'music' || shop || texts, 400, 'bad_kind', 'Only a picture or a sound can be made again.');
    need(!shop || ((name === 'cover' || name === 'icon') && use === null), 400, 'bad_kind', 'Only the store picture or the icon can be made here.');
    need(await db.get(`select 1 as x from game_games where id = ? and owner_id = ?`, id, u.id), 404, 'no_game', 'This game does not exist.');
    need(!(await db.get(`select 1 as x from game_jobs where game_id = ? and status in ('queued', 'running')`, id)), 409, 'busy', 'Wait until the current run of this game has finished.');
    need(await balance(u.id) > 0, 402, 'no_credit', 'Your creation credit is used up.');
    const list = async (path: string): Promise<Row[]> => {
      const bytes = await deps.studioFile?.(id, path);
      try { const v = bytes ? JSON.parse(new TextDecoder().decode(bytes)) : null; return Array.isArray(v) ? v : []; } catch { return []; }
    };
    if (texts) {
      // The manual and the description are written from the finished game, and not behind a reviewer's back.
      const g = await db.get(`select status, playable from game_games where id = ?`, id);
      need(g?.playable === 1, 400, 'not_built', 'The game has to be built first.');
      need(g.status !== 'review' && g.status !== 'listed', 400, 'texts_locked', 'The texts of a game that is in review or listed cannot be changed.');
    }
    if (shop || texts) need(await deps.studioFile?.(id, '.gen/plan.json'), 409, 'no_plan', 'The game has no design yet.');
    else need((await list('.gen/assets.json')).some((a) => a.kind === kind && a.name === name), 404, 'no_asset', 'This picture or sound is not part of the game.');
    let prompt = str(b.prompt, shop ? 2000 : 1000);
    if (shop || texts) { /* without words the ones kept with the game are used */ }
    else if (use === null) {
      need(prompt.length >= 4, 400, 'no_ask', 'Say what it should be like first.');
    } else {
      const old = (await list('.gen/old.json')).find((o) => o.kind === kind && o.name === name && o.k === use);
      need(old, 404, 'no_take', 'This earlier take does not exist.');
      prompt = String(old.prompt ?? '');
    }
    return json({ ok: true, ...(await queueRedo(u.id, id, `[${kind} ${name}] ${prompt}`, texts ? 'redo:texts' : `redo:${kind}:${name}${use === null ? '' : ':use:' + use}`, prompt)) }, 201);
  }
  // A picture or sound of the game is replaced by one of the creator's own files. No model is asked: the file
  // is put beside the game and the generation worker takes it from there and builds. A body, when there is
  // one, is the picture already fitted to the size of the one it replaces.
  if ((m = match('POST', /^\/api\/studio\/games\/([a-z0-9-]+)\/own$/))) {
    const u = creator();
    const id = m[1], q = url.searchParams, kind = q.get('kind') ?? '', name = q.get('name') ?? '', assetId = Math.floor(Number(q.get('asset')));
    need(Number(u.can_upload) > 0, 403, 'no_upload_right', 'Your account may not upload own files yet.');
    need(deps.uploads && deps.studioPut, 501, 'no_storage', 'File storage is not set up on this server.');
    need((kind === 'image' || kind === 'sound' || kind === 'music') && /^[a-z0-9][a-z0-9-]{0,39}$/.test(name), 400, 'bad_kind', 'Only a picture or a sound can be replaced.');
    const g = await db.get(`select status from game_games where id = ? and owner_id = ?`, id, u.id);
    need(g, 404, 'no_game', 'This game does not exist.');
    need(!(await db.get(`select 1 as x from game_jobs where game_id = ? and status in ('queued', 'running')`, id)), 409, 'busy', 'Wait until the current run of this game has finished.');
    need(await balance(u.id) > 0, 402, 'no_credit', 'Your creation credit is used up.');
    const kept = await deps.studioFile?.(id, '.gen/assets.json');
    let assets: Row[] = [];
    try { const v = kept ? JSON.parse(new TextDecoder().decode(kept)) : null; if (Array.isArray(v)) assets = v; } catch { /* no list, no asset */ }
    need(assets.some((a) => a.kind === kind && a.name === name), 404, 'no_asset', 'This picture or sound is not part of the game.');
    const a = await db.get(`select id, name, kind, path from game_assets where id = ? and owner_id = ? and source = 'upload'`, assetId, u.id);
    const at = a ? fromUpload(String(a.path)) : null;
    need(a && at && a.kind === (kind === 'image' ? 'image' : 'sound'), 404, 'no_file', 'This file does not exist.');
    let bytes: Uint8Array | null = null;
    if (kind === 'image' && Number(req.headers.get('content-length') ?? 0) > 0) {
      need(Number(req.headers.get('content-length')) <= UPLOAD.imageBytes, 413, 'too_large', 'The file is too large.');
      bytes = new Uint8Array(await req.arrayBuffer());
      need(bytes.length <= UPLOAD.imageBytes && isPng(bytes), 400, 'bad_file', 'The file is not a PNG picture or a WAV sound.');
    }
    bytes ??= await deps.uploads.get(at.owner, at.file);
    need(bytes, 404, 'no_file', 'This file does not exist.');
    await deps.studioPut(id, `.gen/own/${kind}-${name}.${kind === 'image' ? 'png' : 'wav'}`, bytes);
    await db.run(`insert or ignore into game_asset_links(game_id, asset_id) values (?, ?)`, id, a.id);
    const words = `Own file: ${a.name}`;
    return json({ ok: true, ...(await queueRedo(u.id, id, `[${kind} ${name}] ${words}`, `redo:${kind}:${name}:own`, words)) }, 201);
  }
  // A first generation that failed is sent again. It stays the same run: the generation worker goes on at the
  // part that failed and uses what the parts before it left behind.
  if ((m = match('POST', /^\/api\/studio\/games\/([a-z0-9-]+)\/retry$/))) {
    const u = creator();
    const id = m[1];
    need(await db.get(`select 1 as x from game_games where id = ? and owner_id = ?`, id, u.id), 404, 'no_game', 'This game does not exist.');
    need(!(await db.get(`select 1 as x from game_jobs where game_id = ? and status in ('queued', 'running')`, id)), 409, 'busy', 'Wait until the current run of this game has finished.');
    const job = await db.get(`select id, status from game_jobs where game_id = ? and kind = 'generate' order by id limit 1`, id);
    need(job && job.status === 'failed', 400, 'no_retry', 'Only a first generation that failed can be tried again.');
    need(await balance(u.id) > 0, 402, 'no_credit', 'Your creation credit is used up.');
    await db.run(`update game_jobs set status = 'queued', step = null, error = null, updated_at = ? where id = ? and status = 'failed'`, now, job.id);
    return json({ ok: true, job: job.id });
  }
  // How the first generation moves from step to step. "auto" switches going on by itself on or off; "pause" stops
  // before the step that was just announced; "go" starts what it waits before.
  if ((m = match('POST', /^\/api\/studio\/games\/([a-z0-9-]+)\/flow$/))) {
    const u = creator();
    const id = m[1], b = await body(req), what = str(b.do, 10);
    need(await db.get(`select 1 as x from game_games where id = ? and owner_id = ?`, id, u.id), 404, 'no_game', 'This game does not exist.');
    const job = await db.get(`select id, status, step from game_jobs where game_id = ? and kind = 'generate' order by id limit 1`, id);
    need(job, 404, 'no_job', 'This game has no generation.');
    const note = (code: string, data: unknown) => db.run(`insert into game_job_events(job_id, step, code, data, at) values (?, 'flow', ?, ?, ?)`, job.id, code, JSON.stringify(data), now);
    const waiting = job.status === 'queued' && /^wait:/.test(String(job.step ?? ''));
    if (what === 'auto') await note('auto', { on: b.on !== false });
    else if (what === 'pause') { need(job.status === 'running', 409, 'not_running', 'Nothing is running that could be stopped.'); await note('pause', {}); }
    else if (what === 'go') {
      need(waiting || job.status === 'running', 409, 'not_waiting', 'This generation is not waiting.');
      need(await balance(u.id) > 0, 402, 'no_credit', 'Your creation credit is used up.');
      await note('go', {});
      if (waiting) await db.run(`update game_jobs set step = null, updated_at = ? where id = ? and status = 'queued'`, now, job.id);
    } else need(false, 400, 'bad_request', 'Unknown request.');
    return json({ ok: true });
  }
  // One step of the first generation made again, with words the creator adds to it. Only that step is made;
  // what is made from it is out of date from then on, and the generation waits for the creator before that.
  if ((m = match('POST', /^\/api\/studio\/games\/([a-z0-9-]+)\/rerun$/))) {
    const u = creator();
    const id = m[1], b = await body(req), part = str(b.part, 10), words = str(b.note, 2000);
    need(FLOW_PARTS.includes(part), 400, 'bad_part', 'This step cannot be made again.');
    need(await db.get(`select 1 as x from game_games where id = ? and owner_id = ?`, id, u.id), 404, 'no_game', 'This game does not exist.');
    const job = await db.get(`select id, status, step from game_jobs where game_id = ? and kind = 'generate' order by id limit 1`, id);
    need(job, 404, 'no_job', 'This game has no generation.');
    const waiting = job.status === 'queued' && /^wait:/.test(String(job.step ?? ''));
    need(waiting || !(await db.get(`select 1 as x from game_jobs where game_id = ? and status in ('queued', 'running')`, id)), 409, 'busy', 'Wait until the current run of this game has finished.');
    need(part !== 'plan' || words.length >= 4, 400, 'no_idea', 'Describe the game in a sentence first.');
    need(await balance(u.id) > 0, 402, 'no_credit', 'Your creation credit is used up.');
    const n = Number((await db.get(`select coalesce(max(n), 0) as n from game_versions where game_id = ?`, id))!.n) + 1;
    await db.run(`insert into game_versions(game_id, n, prompt, created_at) values (?, ?, ?, ?)`, id, n, `[${part}] ${words}`.slice(0, 2000), now);
    await logPrompt(db, { gameId: id, userId: u.id, version: n, jobId: Number(job.id), source: 'creator', step: `rerun:${part}`, body: words }, now);
    await db.run(`insert into game_job_events(job_id, step, code, data, at) values (?, 'flow', 'only', ?, ?)`, job.id, JSON.stringify({ part }), now);
    await db.run(`update game_jobs set status = 'queued', step = null, error = null, updated_at = ? where id = ?`, now, job.id);
    return json({ ok: true, job: job.id, version: n }, 201);
  }
  if ((m = match('GET', /^\/api\/studio\/games\/([a-z0-9-]+)\/versions$/))) {
    const u = creator();
    need(await db.get(`select 1 as x from game_games where id = ? and owner_id = ?`, m[1], u.id), 404, 'no_game', 'This game does not exist.');
    const versions = await db.all(`select n, prompt, cost_micro, created_at from game_versions where game_id = ? order by n desc`, m[1]);
    const job = await db.get(`select id, kind, status, step, error from game_jobs where game_id = ? order by id desc limit 1`, m[1]);
    return json({ versions, job: job ?? null });
  }
  // Statistics of one game for its creator (and for staff): the last `days` days, counted from the notes of play.
  if ((m = match('GET', /^\/api\/studio\/games\/([a-z0-9-]+)\/stats$/))) {
    const u = signedIn();
    const g = await db.get(`select owner_id from game_games where id = ?`, m[1]);
    need(g && (g.owner_id === u.id || u.role === 'admin'), 404, 'no_game', 'This game does not exist.');
    const days = Math.max(1, Math.min(90, Math.floor(Number(url.searchParams.get('days'))) || 30));
    const since = new Date(Date.parse(now) - days * 86_400_000).toISOString();
    const total = await db.get(`select count(*) as visits, coalesce(sum(seconds), 0) as seconds, coalesce(round(avg(case when seconds > 0 then seconds end)), 0) as avg_seconds,
      coalesce(round(avg(load_ms)), 0) as avg_load_ms, coalesce(sum(errors > 0), 0) as visits_with_errors from game_play_sessions where game_id = ? and started_at >= ?`, m[1], since);
    const byDay = await db.all(`select substr(started_at, 1, 10) as day, count(*) as visits, coalesce(sum(seconds), 0) as seconds from game_play_sessions where game_id = ? and started_at >= ? group by day order by day`, m[1], since);
    const byDevice = await db.all(`select device, count(*) as visits from game_play_sessions where game_id = ? and started_at >= ? group by device order by visits desc`, m[1], since);
    const byCountry = await db.all(`select coalesce(country, '') as country, count(*) as visits from game_play_sessions where game_id = ? and started_at >= ? group by country order by visits desc limit 20`, m[1], since);
    // In the order a visit comes by them: the earliest moment any visit reached the scene.
    const scenes = await db.all(`select scene, count(distinct session) as visits from game_play_events where game_id = ? and name = 'scene' and at >= ? group by scene order by min(t), visits desc limit 50`, m[1], since);
    const events = await db.all(`select name, count(*) as times, count(distinct session) as visits from game_play_events where game_id = ? and name != 'scene' and at >= ? group by name order by times desc limit 50`, m[1], since);
    // What went wrong in the game's code, the most frequent first. An engine with short names puts them into its
    // messages; staff get them read back into the real names, the creator sees the message as it came.
    const staff = u.role === 'admin', tables = new Map<string, Record<string, string>>(), faults = new Map<string, { message: string; times: number; visits: number; last: string }>();
    for (const r of await db.all(`select data, count(*) as times, count(distinct session) as visits, max(at) as last from game_play_events where game_id = ? and name = 'error' and at >= ? group by data order by times desc limit 60`, m[1], since)) {
      let d: { message?: unknown; engine?: unknown } = {};
      try { d = JSON.parse(String(r.data)) as typeof d; } catch { /* a note that cannot be read has no message */ }
      let message = typeof d.message === 'string' ? d.message : '';
      const engine = staff && typeof d.engine === 'string' && /^[a-f0-9]{8,40}\.\d{1,3}$/.test(d.engine) ? d.engine : '';
      if (engine) {
        if (!tables.has(engine)) {
          let names: Record<string, string> = {};
          try { names = JSON.parse(String((await db.get(`select names from game_engine_names where engine = ?`, engine))?.names ?? '{}')) as Record<string, string>; } catch { /* no table: the message stays as it came */ }
          tables.set(engine, names);
        }
        const names = tables.get(engine)!;
        message = message.replace(/\$[0-9A-Za-z_]{2,3}(?![0-9A-Za-z_$])/g, (short) => (typeof names[short] === 'string' ? names[short] : short));
      }
      const f = faults.get(message) ?? { message, times: 0, visits: 0, last: '' };
      f.times += Number(r.times); f.visits += Number(r.visits); if (String(r.last) > f.last) f.last = String(r.last);
      faults.set(message, f);
    }
    return json({ days, total, byDay, byDevice, byCountry, scenes, events, faults: [...faults.values()].sort((a, b) => b.times - a.times).slice(0, 30) });
  }
  if ((m = match('POST', /^\/api\/studio\/games\/([a-z0-9-]+)\/unlist$/))) {
    const u = creator();
    const hit = await db.run(`update game_games set status = 'unlisted', featured = 0, updated_at = ? where id = ? and owner_id = ? and status = 'listed'`, now, m[1], u.id);
    need(hit === 1, 400, 'bad_status', 'Only a listed game can be taken down.');
    return json({ ok: true });
  }
  if (is('GET', '/api/studio/credit')) {
    const u = creator();
    const rows = await db.all(`select delta_micro, reason, ref, at from game_credit_ledger where user_id = ? order by id desc limit 200`, u.id);
    // A creator is told about an own price only as a share of the standard one, never the markup itself.
    const rate = await markupOf(db, u.id), standard = 1 + Number(await setting('markup_percent')) / 100;
    return json({
      balanceMicro: await balance(u.id), ledger: rows,
      rateOfStandard: rate.own ? Math.round((rate.times / standard) * 100) : 100,
      topup: { open: !!deps.pay, amounts: TOPUP.amounts, minUsd: TOPUP.min, maxUsd: TOPUP.max },
    });
  }
  // Buying credit by card: the server opens a payment page of the payment service and sends the creator there.
  if (is('POST', '/api/studio/topup')) {
    const u = creator();
    need(deps.pay, 503, 'pay_closed', 'Paying by card is not open yet.');
    await limit('topup', 10, 3600);
    const usd = Number((await body(req)).usd);
    const cents = Math.round(usd * 100);
    need(Number.isFinite(usd) && Math.abs(usd * 100 - cents) < 1e-6 && usd >= TOPUP.min && usd <= TOPUP.max, 400, 'bad_amount', `Choose an amount between ${TOPUP.min} and ${TOPUP.max} US dollars.`);
    let page: { id: string; url: string };
    try { page = await deps.pay.checkout({ ref: u.id, amountCents: cents, email: u.email, label: 'Nendory creation credit', done: `${url.origin}/studio/earnings`, back: `${url.origin}/studio/earnings` }); }
    catch (e) { console.error('[pay]', e instanceof Error ? e.message : e); throw new Fail(502, 'pay_failed', 'The payment page could not be opened. Please try again later.'); }
    await db.run(`insert into game_topups(session, user_id, amount_micro, status, created_at) values (?, ?, ?, 'open', ?)`, page.id, u.id, cents * 10_000, now);
    return json({ ok: true, url: page.url }, 201);
  }
  // The creator is back from the payment page: ask the payment service whether it was paid, and add the credit.
  if (is('POST', '/api/studio/topup/confirm')) {
    const u = creator();
    need(deps.pay, 503, 'pay_closed', 'Paying by card is not open yet.');
    const session = str((await body(req)).session, 200);
    const mine = await db.get(`select amount_micro from game_topups where session = ? and user_id = ?`, session, u.id);
    need(mine, 404, 'no_topup', 'This payment is not known.');
    let done: Awaited<ReturnType<typeof settleTopup>>;
    try { done = await settleTopup(db, deps.pay, session, now); }
    catch (e) { console.error('[pay]', e instanceof Error ? e.message : e); throw new Fail(502, 'pay_failed', 'The payment could not be checked. Please try again in a moment.'); }
    return json({ paid: done.paid, addedMicro: done.addedMicro, amountMicro: Number(mine.amount_micro), balanceMicro: await balance(u.id) });
  }
  if (is('GET', '/api/studio/earnings')) {
    const u = creator();
    const rows = await db.all(`select e.game_id, g.title, e.source, e.gross_micro, e.share_micro, e.at from game_earnings_ledger e join game_games g on g.id = e.game_id where e.user_id = ? order by e.id desc limit 200`, u.id);
    const total = await db.get(`select coalesce(sum(share_micro), 0) as n from game_earnings_ledger where user_id = ?`, u.id);
    return json({ unpaidMicro: total!.n, ledger: rows });
  }
  if (is('GET', '/api/studio/assets')) {
    const u = creator();
    const rows = await db.all(`select a.id, a.name, a.kind, a.path, a.bytes, a.source, a.created_at, (select count(*) from game_asset_links ga where ga.asset_id = a.id) as used,
      (select g.title from game_games g where g.id = substr(a.path, 8, instr(substr(a.path, 8), '/') - 1)) as game from game_assets a where a.owner_id = ? order by a.id desc`, u.id);
    // What a generation made and what the creator uploaded have a file that can be shown; `game` is the game a made one was made for.
    return json({ assets: rows.map(({ path, source, ...a }) => ({ ...a, own: source === 'upload', game: fromStudio(String(path)) ? a.game ?? '' : '', preview: !!(fromStudio(String(path)) || fromUpload(String(path))) })),
      limits: UPLOAD, mayUpload: Number(u.can_upload) > 0 && !!deps.uploads });
  }
  // A creator's own picture or sound. The body is the file itself: a PNG picture or a WAV sound, which is what
  // the games use. Only for creators the company has allowed to bring their own files.
  if (is('POST', '/api/studio/assets')) {
    const u = creator();
    need(Number(u.can_upload) > 0, 403, 'no_upload_right', 'Your account may not upload own files yet.');
    need(deps.uploads, 501, 'no_storage', 'File storage is not set up on this server.');
    const q = url.searchParams, kind = q.get('kind') ?? '', name = (q.get('name') ?? '').trim().slice(0, 60);
    need(kind === 'image' || kind === 'sound', 400, 'bad_kind', 'Only a picture or a sound can be uploaded.');
    need(name.length > 0, 400, 'no_name', 'Give the file a name.');
    // The creator says the file is theirs to use. Without that nothing is taken.
    need(q.get('mine') === '1', 400, 'not_declared', 'Confirm that you hold the rights to this file.');
    const most = kind === 'image' ? UPLOAD.imageBytes : UPLOAD.soundBytes;
    need(Number(req.headers.get('content-length') ?? 0) <= most, 413, 'too_large', 'The file is too large.');
    const bytes = new Uint8Array(await req.arrayBuffer());
    need(bytes.length > 0 && bytes.length <= most, 413, 'too_large', 'The file is too large.');
    need(kind === 'image' ? isPng(bytes) : isWav(bytes), 400, 'bad_file', 'The file is not a PNG picture or a WAV sound.');
    const have = Number((await db.get(`select count(*) as n from game_assets where owner_id = ? and source = 'upload'`, u.id))!.n);
    need(have < UPLOAD.perCreator, 400, 'too_many', `At most ${UPLOAD.perCreator} own files can be kept.`);
    need(/^[\w-]{1,64}$/.test(u.id), 400, 'bad_owner', 'This account cannot keep files.');
    await db.run(`insert into game_assets(owner_id, name, kind, path, bytes, source, created_at) values (?, ?, ?, '', ?, 'upload', ?)`, u.id, name, kind, bytes.length, now);
    const id = Number((await db.get(`select max(id) as id from game_assets where owner_id = ? and source = 'upload' and path = ''`, u.id))!.id);
    const file = `${id}.${kind === 'image' ? 'png' : 'wav'}`;
    try { await deps.uploads.put(u.id, file, bytes); }
    catch (e) { await db.run(`delete from game_assets where id = ?`, id); throw e; }
    await db.run(`update game_assets set path = ? where id = ?`, `uploads/${u.id}/${file}`, id);
    await record('asset_upload', String(id), `${kind} ${name} ${bytes.length} bytes`);
    return json({ ok: true, id }, 201);
  }
  // An own file is taken away again, unless a game uses it.
  if ((m = match('POST', /^\/api\/studio\/assets\/(\d+)\/delete$/))) {
    const u = creator();
    const a = await db.get(`select id, path from game_assets where id = ? and owner_id = ? and source = 'upload'`, Number(m[1]), u.id);
    need(a, 404, 'no_file', 'This file does not exist.');
    need(!(await db.get(`select 1 as x from game_asset_links where asset_id = ?`, a.id)), 409, 'asset_in_use', 'A game uses this file.');
    const at = fromUpload(String(a.path));
    if (at) await deps.uploads?.drop(at.owner, at.file);
    await db.run(`delete from game_assets where id = ?`, a.id);
    return json({ ok: true });
  }
  // The file of an asset, for its owner alone.
  if ((m = match('GET', /^\/api\/studio\/assets\/(\d+)\/file$/))) {
    const u = creator();
    const a = await db.get(`select path from game_assets where id = ? and owner_id = ?`, Number(m[1]), u.id);
    const up = a ? fromUpload(String(a.path)) : null;
    if (up) {
      const own = up.owner === u.id ? await deps.uploads?.get(up.owner, up.file) : null;
      need(own, 404, 'no_file', 'This file does not exist.');
      return new Response(own as BodyInit, { headers: { 'content-type': /\.wav$/.test(up.file) ? 'audio/wav' : 'image/png', 'cache-control': 'private, max-age=60', 'x-content-type-options': 'nosniff' } });
    }
    const at = a ? fromStudio(String(a.path)) : null;
    const data = at ? await deps.studioFile?.(at.game, at.file) : null;
    need(at && data, 404, 'no_file', 'This file does not exist.');
    return new Response(data as BodyInit, { headers: { 'content-type': /\.wav$/.test(at.file) ? 'audio/wav' : 'image/png', 'cache-control': 'private, max-age=60' } });
  }

  // ───── company admin ─────

  if (is('GET', '/api/admin/overview')) {
    admin();
    const n = async (sql: string) => Number((await db.get(sql))!.n);
    return json({
      review: await n(`select count(*) as n from game_games where status = 'review'`),
      listed: await n(`select count(*) as n from game_games where status = 'listed'`),
      creators: await n(`select count(*) as n from game_users where role = 'creator'`),
      players: await n(`select count(*) as n from game_users where role = 'player'`),
      plays: await n(`select coalesce(sum(plays), 0) as n from game_games`),
      comments: await n(`select count(*) as n from game_comments where status = 'pending'`),
    });
  }
  if (is('GET', '/api/admin/comments')) {
    admin();
    const status = url.searchParams.get('status');
    const rows = await db.all(`select c.id, c.game_id, g.title as game, u.name, u.email, c.body, c.status, c.note, c.reviewed_by, c.at from game_comments c
      join game_users u on u.id = c.user_id join game_games g on g.id = c.game_id where c.status = ? order by c.id ${status === 'pending' || !status ? 'asc' : 'desc'} limit 300`,
      status === 'shown' || status === 'hidden' ? status : 'pending');
    return json({ comments: rows });
  }
  if ((m = match('POST', /^\/api\/admin\/comments\/(\d+)\/review$/))) {
    const a = admin();
    const show = (await body(req)).show === true;
    const hit = await db.run(`update game_comments set status = ?, reviewed_by = ?, reviewed_at = ? where id = ?`, show ? 'shown' : 'hidden', a.id, now, Number(m[1]));
    need(hit === 1, 404, 'no_comment', 'This comment does not exist.');
    await record(show ? 'comment_shown' : 'comment_hidden', m[1]);
    return json({ ok: true });
  }
  if (is('GET', '/api/admin/games')) {
    admin();
    const status = url.searchParams.get('status');
    const rows = status
      ? await db.all(`select ${GAME_COLUMNS} from game_games g join game_users u on u.id = g.owner_id where g.status = ? order by g.updated_at desc`, status)
      : await db.all(`select ${GAME_COLUMNS} from game_games g join game_users u on u.id = g.owner_id order by g.updated_at desc`);
    const out = [];
    for (const g of rows) {
      const auto = await db.get(`select verdict, note from game_reviews where game_id = ? and by_kind = 'ai' order by id desc limit 1`, g.id);
      out.push(publicGame(g, { texts: gameTexts(g), email: g.owner_email, auto: auto ? { verdict: auto.verdict, note: auto.note } : null }));
    }
    return json({ games: out });
  }
  if ((m = match('POST', /^\/api\/admin\/games\/([a-z0-9-]+)\/review$/))) {
    const a = admin();
    const b = await body(req);
    const verdict = b.verdict === 'approve' ? 'approve' : b.verdict === 'reject' ? 'reject' : null;
    need(verdict, 400, 'bad_verdict', 'Choose approve or reject.');
    const note = str(b.note, 500);
    need(verdict === 'approve' || note, 400, 'no_reason', 'A rejection needs a reason the creator can act on.');
    const hit = await db.run(`update game_games set status = ?, review_note = ?, updated_at = ? where id = ? and status = 'review'`, verdict === 'approve' ? 'listed' : 'rejected', note || null, now, m[1]);
    need(hit === 1, 400, 'bad_status', 'This game is not waiting for review.');
    await db.run(`insert into game_reviews(game_id, verdict, by_kind, by_id, note, at) values (?, ?, 'admin', ?, ?, ?)`, m[1], verdict, a.id, note || null, now);
    await record('review_' + verdict, m[1], note);
    return json({ ok: true });
  }
  // Staff write the title and the one-line text of a game in each language. The English ones are what every
  // other language falls back to, so a title in English has to be there.
  if ((m = match('POST', /^\/api\/admin\/games\/([a-z0-9-]+)\/texts$/))) {
    admin();
    const b = await body(req) as { title?: Record<string, unknown>; blurb?: Record<string, unknown> };
    const line = (v: unknown, most: number) => (typeof v === 'string' ? v.replace(/\s+/g, ' ').trim().slice(0, most) : '');
    const title = { en: line(b.title?.en, 60), ja: line(b.title?.ja, 60), zh: line(b.title?.zh, 60) };
    const blurb = { en: line(b.blurb?.en, 240), ja: line(b.blurb?.ja, 240), zh: line(b.blurb?.zh, 240) };
    need(title.en, 400, 'no_title', 'A game needs its title in English.');
    const pack = (t: { ja: string; zh: string }) => (t.ja || t.zh ? JSON.stringify({ ...(t.ja ? { ja: t.ja } : {}), ...(t.zh ? { zh: t.zh } : {}) }) : '');
    need((await db.run(`update game_games set title = ?, blurb = ?, titles = ?, blurbs = ?, updated_at = ? where id = ?`, title.en, blurb.en, pack(title), pack(blurb), now, m[1])) === 1, 404, 'no_game', 'This game does not exist.');
    await record('texts', m[1], title.en);
    return json({ ok: true, texts: { title, blurb } });
  }
  // Staff may put any game into another genre and change its tags.
  if ((m = match('POST', /^\/api\/admin\/games\/([a-z0-9-]+)\/category$/))) {
    admin();
    const category = String((await body(req)).category ?? '');
    need(isCategory(category), 400, 'bad_category', 'Choose one of the genres.');
    need((await db.run(`update game_games set category = ?, updated_at = ? where id = ?`, category, now, m[1])) === 1, 404, 'no_game', 'This game does not exist.');
    await record('category', m[1], category);
    return json({ ok: true });
  }
  if ((m = match('POST', /^\/api\/admin\/games\/([a-z0-9-]+)\/tags$/))) {
    admin();
    const tags = cleanTags((await body(req)).tags);
    need((await db.run(`update game_games set tags = ?, updated_at = ? where id = ?`, packTags(tags), now, m[1])) === 1, 404, 'no_game', 'This game does not exist.');
    await record('tags', m[1], tags.join(' '));
    return json({ ok: true, tags });
  }
  if ((m = match('POST', /^\/api\/admin\/games\/([a-z0-9-]+)\/rating$/))) {
    admin();
    const rating = String((await body(req)).rating ?? '');
    need(RATINGS.includes(rating), 400, 'bad_rating', 'Choose one of the age ratings.');
    need((await db.run(`update game_games set rating = ?, updated_at = ? where id = ?`, rating, now, m[1])) === 1, 404, 'no_game', 'This game does not exist.');
    await record('rating', m[1], rating);
    return json({ ok: true });
  }
  if ((m = match('DELETE', /^\/api\/admin\/users\/([A-Za-z0-9_-]+)\/avatar$/))) {
    admin();
    need((await db.run(`delete from game_avatars where user_id = ?`, m[1])) === 1, 404, 'no_avatar', 'This player has no picture.');
    await record('avatar_removed', m[1]);
    return json({ ok: true });
  }
  if ((m = match('POST', /^\/api\/admin\/games\/([a-z0-9-]+)\/status$/))) {
    admin();
    const to = (await body(req)).status;
    need(to === 'listed' || to === 'unlisted', 400, 'bad_status', 'Choose listed or unlisted.');
    const from = to === 'listed' ? 'unlisted' : 'listed';
    const hit = await db.run(`update game_games set status = ?, featured = case when ? = 'unlisted' then 0 else featured end, updated_at = ? where id = ? and status = ?`, to, to, now, m[1], from);
    need(hit === 1, 400, 'bad_status', `Only a game that is ${from} can be changed this way.`);
    await record(to === 'listed' ? 'list' : 'unlist', m[1]);
    return json({ ok: true });
  }
  if ((m = match('POST', /^\/api\/admin\/games\/([a-z0-9-]+)\/featured$/))) {
    admin();
    const on = (await body(req)).on === true;
    // A newly recommended game goes to the end of the row.
    const last = Number((await db.get(`select coalesce(max(featured), 0) as n from game_games`))!.n);
    const hit = on
      ? await db.run(`update game_games set featured = ? where id = ? and status = 'listed' and featured = 0`, last + 1, m[1])
      : await db.run(`update game_games set featured = 0 where id = ? and status = 'listed'`, m[1]);
    need(hit === 1 || on, 400, 'bad_status', 'Only a listed game can be recommended.');
    if (on && hit === 0) need(await db.get(`select 1 as x from game_games where id = ? and status = 'listed'`, m[1]), 400, 'bad_status', 'Only a listed game can be recommended.');
    await record(on ? 'feature' : 'unfeature', m[1]);
    return json({ ok: true });
  }
  if (is('POST', '/api/admin/featured')) {
    admin();
    // The whole row at once, in the order given. Games left out are no longer recommended.
    const ids = (await body(req)).ids;
    need(Array.isArray(ids) && ids.length <= 50 && ids.every((x) => typeof x === 'string'), 400, 'bad_list', 'Send the list of game ids.');
    await db.run(`update game_games set featured = 0 where featured > 0`);
    let n = 0;
    for (const id of new Set(ids as string[])) n += await db.run(`update game_games set featured = ? where id = ? and status = 'listed'`, n + 1, id);
    await record('feature_order', null, [...new Set(ids as string[])].join(' '));
    return json({ ok: true, count: n });
  }
  if ((m = match('POST', /^\/api\/admin\/(?:creators|users)\/([A-Za-z0-9_-]+)\/suspend$/))) {
    const a = admin();
    const on = (await body(req)).on === true;
    need(m[1] !== a.id, 400, 'self', 'You cannot suspend yourself.');
    // Only this service's own record changes. The shared account system is never written to.
    const hit = await db.run(`update game_users set banned_at = ? where id = ? and role != 'admin'`, on ? now : null, m[1]);
    need(hit === 1, 404, 'no_user', 'This account does not exist.');
    if (on) await db.run(`delete from game_sessions where user_id = ?`, m[1]);
    await record(on ? 'suspend' : 'restore', m[1]);
    return json({ ok: true });
  }
  if (is('GET', '/api/admin/creators')) {
    admin();
    const creators = await db.all(`select u.id, u.email, u.name, u.created_at, u.banned_at, u.markup_percent, u.can_upload, u.can_sell,
      (select count(*) from game_games g where g.owner_id = u.id) as games,
      (select coalesce(sum(delta_micro), 0) from game_credit_ledger c where c.user_id = u.id) as credit_micro,
      (select coalesce(sum(share_micro), 0) from game_earnings_ledger e where e.user_id = u.id and e.source != 'payout') as earned_micro
      from game_users u where u.role = 'creator' order by u.created_at desc`);
    const invites = await db.all(`select code, email, credit_micro, created_at, used_at from game_invites order by created_at desc limit 200`);
    // Operations sees who the creators are, not their money.
    if (level === 'ops') return json({ creators: creators.map((c) => ({ ...c, markup_percent: null, credit_micro: null, earned_micro: null })), invites: invites.map((i) => ({ ...i, credit_micro: null })), markupPercent: null });
    return json({ creators, invites, markupPercent: Number(await setting('markup_percent')) });
  }
  // What a creator is allowed: bringing own pictures and sounds, selling in the asset store. Each is switched for itself.
  if ((m = match('POST', /^\/api\/admin\/creators\/([\w-]{1,64})\/rights$/))) {
    admin();
    need(level !== 'finance', 403, 'no_right', 'Your company account may not do this.');
    const b = await body(req);
    const had = await db.get(`select can_upload, can_sell from game_users where id = ? and role = 'creator'`, m[1]);
    need(had, 404, 'no_user', 'This creator does not exist.');
    need(typeof b.upload === 'boolean' || typeof b.sell === 'boolean', 400, 'nothing', 'Say what to switch.');
    const upload = typeof b.upload === 'boolean' ? (b.upload ? 1 : 0) : Number(had.can_upload), sell = typeof b.sell === 'boolean' ? (b.sell ? 1 : 0) : Number(had.can_sell);
    await db.run(`update game_users set can_upload = ?, can_sell = ? where id = ?`, upload, sell, m[1]);
    const said = [upload !== Number(had.can_upload) ? `upload ${upload ? 'on' : 'off'}` : '', sell !== Number(had.can_sell) ? `sell ${sell ? 'on' : 'off'}` : ''].filter(Boolean).join(', ');
    if (said) await record('creator_rights', m[1], said);
    return json({ ok: true, upload: upload === 1, sell: sell === 1 });
  }
  // A creator's own markup: a number of percent, or null to go back to the site's.
  if ((m = match('POST', /^\/api\/admin\/creators\/([\w-]{1,64})\/markup$/))) {
    admin('finance');
    const raw = (await body(req)).percent;
    const percent = raw === null || raw === undefined || raw === '' ? null : Number(raw);
    const d = SETTINGS.markup_percent;
    need(percent === null || Number.isInteger(percent) && percent >= d.min! && percent <= d.max!, 400, 'bad_percent', `The markup is a whole number between ${d.min} and ${d.max} percent.`);
    const hit = await db.run(`update game_users set markup_percent = ? where id = ? and role != 'player'`, percent, m[1]);
    need(hit === 1, 404, 'no_user', 'This creator does not exist.');
    await record('markup', m[1], percent === null ? 'site' : `${percent}%`);
    return json({ ok: true });
  }
  if (is('POST', '/api/admin/invites')) {
    const a = admin();
    const email = str((await body(req)).email, 200).toLowerCase();
    need(!email || /^[^@\s]+@[^@\s]+$/.test(email), 400, 'bad_email', 'That is not an e-mail address.');
    const code = token().slice(0, 16);
    const credit = Math.round(Number(await setting('invite_credit_usd')) * 1_000_000);
    await db.run(`insert into game_invites(code, email, credit_micro, created_by, created_at) values (?, ?, ?, ?, ?)`, code, email || null, credit, a.id, now);
    await record('invite_made', email || null, `${credit / 1_000_000} USD`);
    return json({ ok: true, code }, 201);
  }
  if (is('GET', '/api/admin/vouchers')) {
    admin();
    const vouchers = await db.all(`select v.code, v.amount_micro, v.note, v.expires_at, v.created_at, v.used_at, v.void_at, u.email as used_email, u.name as used_name
      from game_vouchers v left join game_users u on u.id = v.used_by order by v.created_at desc, v.code limit 1000`);
    return json({ vouchers, now });
  }
  if (is('POST', '/api/admin/vouchers')) {
    const a = admin();
    const b = await body(req);
    const amount = Number(b.amountUsd), count = Number(b.count ?? 1), days = Number(b.days ?? 0);
    need(Number.isFinite(amount) && amount >= 0.01 && amount <= 1000, 400, 'bad_amount', 'The amount must be between 0.01 and 1000 dollars.');
    need(Number.isInteger(count) && count >= 1 && count <= 100, 400, 'bad_count', 'Make between 1 and 100 vouchers at a time.');
    need(Number.isInteger(days) && days >= 0 && days <= 3650, 400, 'bad_days', 'The number of valid days must be between 0 and 3650.');
    const note = str(b.note, 200).trim() || null;
    const micro = Math.round(amount * 1_000_000);
    const expires = days ? new Date(Date.parse(now) + days * 86_400_000).toISOString() : null;
    const codes: string[] = [];
    for (let i = 0; i < count; i++) {
      // Sixteen letters and digits in groups of four, easy to read out and to type.
      const code = token().replace(/[^a-zA-Z0-9]/g, '').slice(0, 16).toUpperCase().replace(/(.{4})(?=.)/g, '$1-');
      await db.run(`insert into game_vouchers(code, amount_micro, note, expires_at, created_by, created_at) values (?, ?, ?, ?, ?, ?)`, code, micro, note, expires, a.id, now);
      codes.push(code);
    }
    await record('voucher_made', null, `${count} x ${amount} USD${note ? ' · ' + note : ''}`);
    return json({ ok: true, codes }, 201);
  }
  if ((m = match('POST', /^\/api\/admin\/vouchers\/([A-Z0-9-]{1,64})\/void$/))) {
    admin();
    const hit = await db.run(`update game_vouchers set void_at = ? where code = ? and used_by is null and void_at is null`, now, m[1]);
    need(hit === 1, 400, 'bad_voucher', 'This voucher was already used or cancelled.');
    await record('voucher_void', null, m[1]);
    return json({ ok: true });
  }
  // The gate: its signing keys (numbers and times only, never the keys themselves) and the checks that failed.
  if (is('GET', '/api/admin/gate')) {
    admin();
    const keys = await db.all(`select n, made_at, until, voided_at, secret_enc is not null as signing from game_sign_keys order by n desc limit 30`);
    const since = new Date(Date.parse(now) + 9 * 3_600_000 - 7 * 86_400_000).toISOString().slice(0, 10);
    const reports = await db.all(`select day, game_id, reason, origin, n from game_gate_reports where day >= ? order by day desc, n desc limit 200`, since);
    const runs = await db.get(`select count(*) as n, count(user_id) as signed from game_runs where started_at >= ?`, new Date(Date.parse(now) - 86_400_000).toISOString());
    return json({ keys: keys.map((k) => ({ ...k, signing: !!k.signing, good: !k.voided_at && String(k.until) >= now })), reports, runs: { day: Number(runs?.n ?? 0), signed: Number(runs?.signed ?? 0) } });
  }
  // A new key at the next start of a play. The gate makes it; this only leaves the wish.
  if (is('POST', '/api/admin/gate/rotate')) {
    admin();
    await db.run(`insert into game_settings(key, value, updated_by, updated_at) values ('gate_rotate_asked', ?, ?, ?) on conflict(key) do update set value = excluded.value, updated_by = excluded.updated_by, updated_at = excluded.updated_at`, now, user!.id, now);
    await record('gate_rotate', null);
    return json({ ok: true });
  }
  // Takes one key out of use at once: tokens signed with it stop passing, and running games ask for new ones.
  if ((m = match('POST', /^\/api\/admin\/gate\/keys\/(\d{1,9})\/void$/))) {
    admin();
    const hit = await db.run(`update game_sign_keys set voided_at = ?, secret_enc = null where n = ? and voided_at is null`, now, Number(m[1]));
    need(hit === 1, 400, 'bad_key', 'This key is not in use.');
    await record('gate_void', m[1]);
    return json({ ok: true });
  }
  if ((m = match('POST', /^\/api\/admin\/games\/([a-z0-9-]+)\/gate$/))) {
    admin();
    const level = str((await body(req)).level, 10);
    need((GATE_LEVELS as readonly string[]).includes(level), 400, 'bad_level', 'Choose none, weak, medium or strong.');
    need((await db.run(`update game_games set gate = ? where id = ?`, level, m[1])) === 1, 404, 'no_game', 'This game does not exist.');
    await record('gate_level', m[1], level);
    return json({ ok: true });
  }
  // A notice to everyone who has the app and allowed notifications: one text per language, each sent to the readers
  // of that language. Super admins only (the path has no entry in ADMIN_RIGHTS).
  if (is('GET', '/api/admin/notices')) {
    admin();
    const sent = await db.all(`select at, detail from game_audit where action = 'notice_sent' order by at desc limit 20`);
    return json({ open: !!deps.notices, sent });
  }
  if (is('POST', '/api/admin/notices')) {
    admin();
    need(deps.notices, 503, 'notices_closed', 'Notices to the app are not open yet.');
    const b = await body(req), titles = (b.title ?? {}) as Record<string, unknown>, texts = (b.text ?? {}) as Record<string, unknown>;
    const notes = TEXT_LANGS.map((l) => ({ lang: l, title: str(titles[l], 60).trim(), text: str(texts[l], 180).trim() })).filter((n) => n.title || n.text);
    need(notes.length && notes.every((n) => n.title && n.text), 400, 'bad_notice', 'A notice needs a title and a text in each language it is sent in.');
    await limit('notice', 5, 3600);
    const done: string[] = [];
    for (const n of notes) {
      try { await deps.notices.send(`lang_${n.lang}`, n.title, n.text); done.push(n.lang); } catch (e) {
        await record('notice_failed', null, `${n.lang}: ${e instanceof Error ? e.message : String(e)}`.slice(0, 300));
        need(false, 502, 'notice_failed', `The notice service refused the notice${done.length ? ` (already sent: ${done.join(', ')})` : ''}.`);
      }
    }
    await record('notice_sent', null, notes.map((n) => `${n.lang}: ${n.title}`).join(' / ').slice(0, 300));
    return json({ ok: true, sent: done });
  }
  if (is('GET', '/api/admin/settings')) {
    admin();
    const saved = new Map((await db.all(`select key, value from game_settings`)).map((r) => [String(r.key), String(r.value)]));
    return json({ settings: Object.entries(SETTINGS).map(([key, d]) => ({ key, kind: d.kind, value: saved.get(key) ?? d.value, standard: d.value, min: d.min ?? null, max: d.max ?? null })) });
  }
  if (is('POST', '/api/admin/settings')) {
    admin();
    const values = (await body(req)).values;
    need(values && typeof values === 'object' && !Array.isArray(values), 400, 'bad_settings', 'Send the settings to change.');
    const changes: [string, string][] = [];
    for (const [key, raw] of Object.entries(values as Record<string, unknown>)) {
      const d = SETTINGS[key];
      need(d, 400, 'bad_settings', `There is no setting called ${key}.`);
      const value = str(String(raw ?? ''), 100);
      if (d.kind === 'number') {
        const n = Number(value);
        need(value !== '' && Number.isFinite(n) && n >= (d.min ?? -Infinity) && n <= (d.max ?? Infinity), 400, 'bad_settings', `${key} must be a number between ${d.min} and ${d.max}.`);
      } else if (d.kind === 'origins') {
        const typed = String(raw ?? '').split(/[\s,]+/).filter(Boolean), list = originList(String(raw ?? ''));
        need(list.length === typed.length && list.length <= 50, 400, 'bad_settings', `${key} is a list of addresses such as https://example.com, separated by commas.`);
        changes.push([key, list.join(',')]);
        continue;
      } else if (d.kind === 'ips') {
        const list = ipList(String(raw ?? ''));
        need(list.every((a) => ipRange(a)) && list.length <= 50, 400, 'bad_settings', `${key} is a list of addresses or networks separated by commas.`);
        // Never let the list shut out the person who is saving it.
        need(list.length === 0 || !ip || ipListed(ip, list), 400, 'own_ip', `The list must contain the address you are on now (${ip}).`);
        changes.push([key, list.join(',')]);
        continue;
      } else {
        need(/^[A-Za-z0-9._:\/-]*$/.test(value), 400, 'bad_settings', `${key} may only hold letters, digits and . _ : / -`);
      }
      changes.push([key, value]);
    }
    // Checked as a whole first, so a bad value never leaves half of the form saved.
    for (const [key, value] of changes) {
      if (value === await setting(key)) continue;
      await db.run(`insert into game_settings(key, value, updated_by, updated_at) values (?, ?, ?, ?) on conflict(key) do update set value = excluded.value, updated_by = excluded.updated_by, updated_at = excluded.updated_at`, key, value, user!.id, now);
      await record('setting', key, value);
    }
    return json({ ok: true });
  }
  if (is('GET', '/api/admin/jobs')) {
    admin();
    const jobs = await db.all(`select j.id, j.kind, j.status, j.step, j.error, j.cost_micro, j.progress, j.created_at, j.updated_at, j.game_id, g.title, u.name as creator, u.email,
      (select body from game_prompts p where p.job_id = j.id and p.source = 'creator' order by p.id limit 1) as ask
      from game_jobs j join game_users u on u.id = j.user_id left join game_games g on g.id = j.game_id where j.kind in ('generate', 'edit') order by j.id desc limit 200`);
    const spent = Number((await db.get(`select coalesce(sum(cost_micro), 0) as n from game_jobs`))!.n);
    return json({ jobs, spentMicro: spent });
  }
  // A queued job runs by itself as soon as the worker is free. Staff can take one out of the line before that.
  if ((m = match('POST', /^\/api\/admin\/jobs\/(\d+)\/cancel$/))) {
    admin();
    const hit = await db.run(`update game_jobs set status = 'failed', error = 'cancelled', updated_at = ? where id = ? and status = 'queued'`, now, Number(m[1]));
    need(hit === 1, 400, 'bad_status', 'Only a waiting job can be cancelled.');
    await record('job_cancel', m[1]);
    return json({ ok: true });
  }
  if (is('GET', '/api/admin/usage')) {
    admin();
    const since = new Date(Date.parse(now) - 30 * 86_400_000).toISOString();
    return json({
      since,
      // Credit that left accounts, by what it paid for. Gifts and top-ups are shown apart.
      spent: await db.all(`select reason, count(*) as n, -sum(delta_micro) as micro from game_credit_ledger where delta_micro < 0 and at >= ? group by reason order by micro desc`, since),
      granted: await db.all(`select reason, count(*) as n, sum(delta_micro) as micro from game_credit_ledger where delta_micro > 0 and at >= ? group by reason order by micro desc`, since),
      jobs: await db.all(`select kind, status, count(*) as n from game_jobs where created_at >= ? group by kind, status order by kind, status`, since),
      top: await db.all(`select u.name, u.email, -sum(c.delta_micro) as micro from game_credit_ledger c join game_users u on u.id = c.user_id where c.delta_micro < 0 and c.at >= ? group by c.user_id order by micro desc limit 10`, since),
    });
  }
  if (is('GET', '/api/admin/prompts')) {
    admin();
    const where: string[] = [];
    const params: Value[] = [];
    const game = str(url.searchParams.get('game'), 80);
    if (game) { where.push('p.game_id = ?'); params.push(game); }
    const source = url.searchParams.get('source');
    if (source === 'creator' || source === 'pipeline') { where.push('p.source = ?'); params.push(source); }
    const mark = url.searchParams.get('mark');
    if (mark === 'flagged' || mark === 'ok') { where.push('p.mark = ?'); params.push(mark); }
    else if (mark === 'open') where.push(`p.mark = ''`);
    for (const word of str(url.searchParams.get('q'), 100).toLowerCase().split(/\s+/).filter(Boolean).slice(0, 5)) {
      where.push(`(lower(p.body) like ? or lower(g.title) like ? or lower(u.name) like ? or lower(u.email) like ? or p.game_id like ?)`);
      const like = `%${word}%`;
      params.push(like, like, like, like, like);
    }
    // The list carries the start of each text only; the whole text is fetched one prompt at a time.
    const rows = await db.all(`select p.id, p.game_id, g.title as game, g.status as game_status, p.user_id, u.name, u.email, p.version, p.job_id, p.source, p.step, p.model,
      substr(p.body, 1, 240) as head, length(p.body) as size, p.mark, p.note, p.at
      from game_prompts p join game_games g on g.id = p.game_id join game_users u on u.id = p.user_id ${where.length ? 'where ' + where.join(' and ') : ''} order by p.id desc limit 1000`, ...params);
    const count = await db.get(`select count(*) as n, coalesce(sum(mark = 'flagged'), 0) as flagged from game_prompts`);
    return json({ prompts: rows, total: count!.n, flagged: count!.flagged });
  }
  if ((m = match('GET', /^\/api\/admin\/prompts\/(\d+)$/))) {
    admin();
    const row = await db.get(`select p.id, p.game_id, g.title as game, g.status as game_status, p.user_id, u.name, u.email, p.version, p.job_id, p.source, p.step, p.model, p.body, p.mark, p.note, p.marked_at, p.at,
      (select name from game_users where id = p.marked_by) as marked_name
      from game_prompts p join game_games g on g.id = p.game_id join game_users u on u.id = p.user_id where p.id = ?`, Number(m[1]));
    need(row, 404, 'no_prompt', 'This prompt does not exist.');
    return json({ prompt: row });
  }
  if ((m = match('POST', /^\/api\/admin\/prompts\/(\d+)\/mark$/))) {
    const a = admin();
    const b = await body(req);
    const mark = b.mark === 'flagged' || b.mark === 'ok' ? b.mark : '';
    const note = str(b.note, 500);
    // Only the mark and its note can change. The text of a prompt is never edited or removed.
    const hit = await db.run(`update game_prompts set mark = ?, note = ?, marked_by = ?, marked_at = ? where id = ?`, mark, note || null, a.id, now, Number(m[1]));
    need(hit === 1, 404, 'no_prompt', 'This prompt does not exist.');
    await record(mark === 'flagged' ? 'prompt_flagged' : mark === 'ok' ? 'prompt_ok' : 'prompt_unmarked', m[1], note);
    return json({ ok: true });
  }
  if (is('GET', '/api/admin/log')) {
    admin();
    const rows = await db.all(`select a.id, a.at, a.action, a.target, a.detail, u.name as by_name, u.email as by_email from game_audit a left join game_users u on u.id = a.user_id order by a.id desc limit 500`);
    return json({ log: rows });
  }

  // ───── every account, for operations ─────
  if (is('GET', '/api/admin/users')) {
    admin();
    const q = str(url.searchParams.get('q'), 80).toLowerCase();
    const role = url.searchParams.get('role');
    const size = [10, 20, 50, 100].includes(Number(url.searchParams.get('size'))) ? Number(url.searchParams.get('size')) : 20;
    const page = Math.max(1, Math.floor(Number(url.searchParams.get('page'))) || 1);
    const by = ({ name: 'u.name collate nocase', email: 'u.email collate nocase', role: 'u.role', created: 'u.created_at' } as Record<string, string>)[url.searchParams.get('sort') ?? ''] ?? 'u.created_at';
    const dir = url.searchParams.get('dir') === 'asc' ? 'asc' : 'desc';
    const where: string[] = [], args: (string | number)[] = [];
    if (q) { where.push(`(lower(u.name) like ? or lower(u.email) like ?)`); args.push(`%${q}%`, `%${q}%`); }
    if (role === 'player' || role === 'creator' || role === 'admin') { where.push(`u.role = ?`); args.push(role); }
    const cond = where.length ? `where ${where.join(' and ')}` : '';
    const total = Number((await db.get(`select count(*) as n from game_users u ${cond}`, ...args))!.n);
    const users = await db.all(`select u.id, u.email, u.name, u.role, u.admin_level, u.country, u.created_at, u.banned_at,
      (select count(*) from game_games g where g.owner_id = u.id) as games,
      (select count(*) from game_plays p where p.user_id = u.id) as plays
      from game_users u ${cond} order by ${by} ${dir}, u.id limit ? offset ?`, ...args, size, (page - 1) * size);
    return json({ users, total, page, size });
  }

  // ───── company accounts, for super admins ─────
  if (is('GET', '/api/admin/admins')) {
    admin();
    const rows = await db.all(`select id, email, name, admin_level, created_at from game_users where role = 'admin' order by created_at`);
    return json({ admins: rows.map((r) => ({ id: r.id, email: r.email, name: r.name, level: levelOf({ admin_level: r.admin_level as string | null }), created_at: r.created_at })) });
  }
  // Gives an existing account a company level, or changes the level it has. Super admins are not made here.
  if (is('POST', '/api/admin/admins')) {
    const a = admin();
    const b = await body(req);
    const email = str(b.email, 200).toLowerCase();
    const to = b.level === 'ops' || b.level === 'finance' ? b.level : null;
    need(to, 400, 'bad_level', 'Choose operations or finance.');
    const u = await db.get<Row>(`select id, role, admin_level, banned_at from game_users where lower(email) = ?`, email);
    need(u, 404, 'no_user', 'No account has this e-mail address. The person signs in once first.');
    need(u.id !== a.id, 400, 'self', 'You cannot change your own level.');
    need(!u.banned_at, 400, 'banned', 'This account has been suspended.');
    // A creator's games and credit stay with a creator account: company work gets an account of its own.
    need(u.role !== 'creator', 400, 'is_creator', 'A creator account cannot become a company account. Use another account.');
    need(u.role !== 'admin' || u.admin_level === 'ops' || u.admin_level === 'finance', 400, 'is_super', 'A super admin is not changed here.');
    await db.run(`update game_users set role = 'admin', admin_level = ? where id = ?`, to, u.id);
    await record(u.role === 'admin' ? 'admin_level' : 'admin_add', String(u.id), to);
    return json({ ok: true });
  }
  if ((m = match('POST', /^\/api\/admin\/admins\/([\w-]{1,64})\/remove$/))) {
    const a = admin();
    need(m[1] !== a.id, 400, 'self', 'You cannot remove yourself.');
    const hit = await db.run(`update game_users set role = 'player', admin_level = null where id = ? and role = 'admin' and admin_level in ('ops', 'finance')`, m[1]);
    need(hit === 1, 404, 'no_user', 'This company account does not exist, or it is a super admin.');
    await db.run(`delete from game_sessions where user_id = ?`, m[1]);
    await record('admin_remove', m[1]);
    return json({ ok: true });
  }

  // ───── the figures behind the overview charts ─────
  if (is('GET', '/api/admin/dashboard')) {
    admin();
    const days = [7, 30, 90].includes(Number(url.searchParams.get('days'))) ? Number(url.searchParams.get('days')) : 30;
    const people = level !== 'finance', money = level !== 'ops';
    // Days are counted in Japan time. `from` is the first moment of the first day shown, `before` the same for the period before it.
    const JST = 9 * 3_600_000, DAY = 86_400_000;
    const today = Math.floor((Date.parse(now) + JST) / DAY);
    const iso = (day: number) => new Date(day * DAY - JST).toISOString();
    const from = iso(today - days + 1), before = iso(today - 2 * days + 1);
    const names = Array.from({ length: days }, (_, i) => new Date((today - days + 1 + i) * DAY).toISOString().slice(0, 10));
    const DAY_OF = (column: string) => `substr(datetime(${column}, '+9 hours'), 1, 10)`;
    /** One figure per day of the period, and its total in the period before. */
    const series = async (table: string, column: string, value: string, cond = '1 = 1') => {
      const rows = await db.all(`select ${DAY_OF(column)} as day, ${value} as n from ${table} where ${column} >= ? and ${cond} group by day`, from);
      const at = new Map(rows.map((r) => [String(r.day), Number(r.n) || 0]));
      const was = Number((await db.get(`select ${value} as n from ${table} where ${column} >= ? and ${column} < ? and ${cond}`, before, from))?.n) || 0;
      const perDay = names.map((d) => at.get(d) ?? 0);
      const sum = perDay.reduce((a, b) => a + b, 0);
      // Growth against the period before, in percent. Null when there is nothing to compare with.
      return { perDay, sum, was, growth: was > 0 ? Math.round(((sum - was) / was) * 1000) / 10 : null };
    };
    const out: Record<string, unknown> = { days, names, people: null, money: null };
    if (people) {
      const fresh = await series('game_users', 'created_at', 'count(*)');
      const total = Number((await db.get(`select count(*) as n from game_users`))!.n);
      let running = total - fresh.sum;
      out.people = {
        totalUsers: total, newUsers: fresh, usersSoFar: fresh.perDay.map((n) => (running += n)),
        plays: await series('game_plays', 'at', 'count(*)'),
        players: await series('game_plays', 'at', 'count(distinct user_id)', 'user_id is not null'),
        jobsDone: await series('game_jobs', 'created_at', 'count(*)', `status = 'done'`),
        jobsFailed: await series('game_jobs', 'created_at', 'count(*)', `status = 'failed'`),
        gamesMade: await series('game_games', 'created_at', 'count(*)'),
      };
    }
    if (money) {
      out.money = {
        income: await series('game_credit_ledger', 'at', 'coalesce(sum(delta_micro), 0)', `reason = 'topup'`),
        usage: await series('game_credit_ledger', 'at', 'coalesce(-sum(delta_micro), 0)', `delta_micro < 0`),
        cost: await series('game_jobs', 'created_at', 'coalesce(sum(cost_micro), 0)'),
        top: await db.all(`select u.name, u.email, -sum(c.delta_micro) as micro from game_credit_ledger c join game_users u on u.id = c.user_id where c.delta_micro < 0 and c.at >= ? group by c.user_id order by micro desc limit 10`, from),
      };
    }
    return json(out);
  }

  throw new Fail(404, 'not_found', 'Not found.');
}
