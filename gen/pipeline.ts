// From one sentence to a game folder, and from a change request to a changed game. Each step asks one
// model with one of the prompts in prompts/, keeps what came back in <game folder>/.gen/, and tells the
// caller how far it is. The caller (gen/worker.ts for the site, gen/cli.ts by hand) supplies the models,
// the build and the bookkeeping, so nothing here knows about the database or about keys.

import { spawnSync } from 'node:child_process';
import { copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { dirname, join, relative, resolve } from 'node:path';
import { Declined, type Models, type Turn } from './models.ts';
import { fitPng, png } from './png.ts';
import { IMAGE_CEILING_MICRO, textCeilingMicro } from './prices.ts';
import { CATEGORIES, prompts } from './prompts.ts';
import { cleanTexts, type GameTexts } from '../server/texts.ts';
import { effectWav, tuneWav, type Effect, type Tune } from './synth.ts';

/** The steps a creator sees. */
export type StepId = 'plan' | 'art' | 'sound' | 'code' | 'build' | 'texts';
/** One line of progress: what happened, as a code the site turns into words, with the values that go into them. */
export interface Note { step: StepId; code: string; data?: Record<string, string | number> }

export interface Io {
  /** The repository: prompts/, engine/api/ and the type checker are found from here. */
  root: string;
  /** The folder of this game: main.ts, assets/, and .gen/ with what the steps answered. */
  dir: string;
  models: Models;
  model: { plan: string; code: string; review: string; image: string };
  /**
   * How often one picture may be drawn again when the check finds a fault in it (0 to 5). Missing or 0: pictures
   * are neither checked nor drawn again.
   */
  redraws?: number;
  note(n: Note): Promise<void> | void;
  /** Called with every prompt before it is sent, so that the company can read it later. */
  prompt(step: string, model: string, body: string): Promise<void> | void;
  /**
   * Called before every call with the most it can cost. Throws a Stop when the run, or all runs together,
   * would go over their limit: the call is then not made.
   */
  reserve(micro: number): void;
  /** Called after every call with what it did cost and what had been reserved for it. */
  spend(micro: number, reserved: number, lost?: boolean): void;
  /** Called when a part of a first generation has left its result behind. */
  partDone?(): void;
  /** Called before each part but the one a run starts with. It may wait, and it throws `Pause` to stop the run there. */
  gate?(part: Gate): Promise<void>;
  build(): Promise<{ ok: boolean; log: string }>;
}

/** A run that ends without a game, for a reason the creator can be told. */
export class Stop extends Error {
  code: 'declined' | 'limit' | 'total' | 'credit' | 'time' | 'code' | 'build' | 'service' | 'answer';
  constructor(code: Stop['code'], detail = '') { super(detail || code); this.name = 'Stop'; this.code = code; }
}

interface Texts { en: string; ja: string; zh: string }
export interface Plan {
  title: Texts; blurb: Texts; category: string; orientation: 'landscape' | 'portrait';
  design: { width: number; height: number }; modules: string[]; notes?: string;
  /** What the game needs made for it, decided with the design so that art, sound and program can start together. */
  look?: { palette: unknown[]; view: string };
  pictures?: PictureNeed[]; sounds?: SoundAsk[]; music?: Art['music']; shapes?: unknown[];
  [more: string]: unknown;
}
/** A picture the design asks for: what it is and how large, not yet how it is drawn. */
interface PictureNeed { class: ImageClass; name: string; for: string; width: number; height: number; transparent: boolean }
/** What a picture is for: a thing of the game world, a piece of the interface, or a texture for particle effects. */
export type ImageClass = 'game' | 'ui' | 'fx';
interface ImageAsk { class: ImageClass; name: string; file: string; for: string; width: number; height: number; transparent: boolean; frames: number; prompt: string }
interface SoundAsk { name: string; file: string; for: string; seconds: number; prompt: string }
interface Art { style: string; palette: unknown[]; view: string; images: ImageAsk[]; shapes: unknown[]; sounds: SoundAsk[]; music: (SoundAsk & { tempo?: unknown }) | null; notes?: string }
/** A file that exists in the game's assets folder, as the programmer is told about it. */
export interface Asset {
  kind: 'image' | 'sound' | 'music'; name: string; file: string; for: string; width?: number; height?: number; seconds?: number;
  class?: ImageClass;
  /** The real one could not be made: a plain stand-in is in its place so that the game still builds. */
  placeholder?: boolean;
}
export interface Review { verdict: 'pass' | 'reject' | 'unsure'; findings: unknown[]; note: Texts }
/** An earlier take of a picture or sound, set aside when it was made again: `file` is its place under the game's old/ folder. */
export interface Old { kind: Asset['kind']; name: string; k: number; prompt: string; file: string }
/** `texts`: the manual and the description when this run wrote them anew; the site then asks the creator to confirm them. */
export interface Outcome { plan: Plan; assets: Asset[]; review: Review | null; changed: boolean; summary: Texts | null; texts?: GameTexts | null }

const FENCE = '`'.repeat(3);
const MAX_SOUNDS = 8, FIX_ROUNDS = 2, REPAIR_ROUNDS = 2;
const NAME = /^[a-z0-9][a-z0-9-]{0,39}$/;
/** The most pictures of each class one game gets. */
export const MAX_OF_CLASS: Record<ImageClass, number> = { game: 8, ui: 6, fx: 4 };
/** What every request of a class ends with, whatever the art director wrote: the classes are drawn to different rules. */
const CLASS_RULE: Record<ImageClass, string> = {
  game: '',
  ui: ' Interface element: flat and clean, crisp edges, readable at a small size, evenly lit, no scenery, no text.',
  fx: ' Particle texture: one single soft shape, centred, bright, on a fully transparent background, no outline, no scenery, no text.',
};
/** The longest answer each step may give, in tokens (thinking included). It bounds what one call can cost. */
// The upper length of one answer. The model's thinking counts into it, so it is far above what the answer itself
// needs: at 8000 the art list of the first real runs was cut off before its JSON was complete.
const MAX_TOKENS: Record<string, number> = { planner: 20000, 'art-director': 20000, 'sound-designer': 16000, programmer: 128000, editor: 128000, 'self-check': 128000, reviewer: 12000, writer: 16000 };
// How hard a step thinks. Lists and verdicts need less of it than a design or a program.
const EFFORT: Record<string, 'low' | 'medium' | 'high'> = { planner: 'high', 'art-director': 'medium', 'sound-designer': 'medium', programmer: 'high', editor: 'high', 'self-check': 'high', reviewer: 'medium', writer: 'medium' };
const BANNED = ['window', 'document', 'fetch', 'eval', 'localStorage', 'setTimeout', 'setInterval', 'Math.random', 'globalThis', 'XMLHttpRequest', 'Date'];

const texts = (v: unknown, standard = ''): Texts => {
  const o = (v && typeof v === 'object' ? v : {}) as Record<string, unknown>;
  const pick = (k: string) => (typeof o[k] === 'string' && (o[k] as string).trim() ? (o[k] as string).trim() : '');
  const en = pick('en') || pick('ja') || pick('zh') || standard;
  return { en, ja: pick('ja') || en, zh: pick('zh') || en };
};
const list = <T>(v: unknown): T[] => (Array.isArray(v) ? (v.filter((x) => x && typeof x === 'object') as T[]) : []);

function keep(io: Io, name: string, value: unknown): void {
  mkdirSync(join(io.dir, '.gen'), { recursive: true });
  writeFileSync(join(io.dir, '.gen', name), JSON.stringify(value, null, 2) + '\n');
}
function kept<T>(io: Io, name: string): T | null {
  const file = join(io.dir, '.gen', name);
  return existsSync(file) ? (JSON.parse(readFileSync(file, 'utf8')) as T) : null;
}

/** One call. `label` names the system prompt in the kept record; the fixed prompt text itself is in prompts/. */
async function ask(io: Io, step: string, model: string, system: string, turns: Turn[]) {
  const last = turns[turns.length - 1];
  await io.prompt(step, model, `[system prompt: prompts/${step.split(':')[0]}.md]\n\n${typeof last.content === 'string' ? last.content : JSON.stringify(last.content)}`);
  const maxTokens = MAX_TOKENS[step.split(':')[0]] ?? 8000;
  const ceiling = textCeilingMicro(model, system.length + JSON.stringify(turns).length, maxTokens);
  if (ceiling === null) throw new Stop('service', `no price is known for the model "${model}", so it is not called`);
  io.reserve(ceiling);
  let answer;
  try { answer = await io.models.text({ model, system, turns, maxTokens, effort: EFFORT[step.split(':')[0]] ?? 'high' }); }
  catch (e) {
    // What a failed call cost is not known; the whole reserved amount is counted, to stay on the safe side.
    io.spend(ceiling, ceiling, true);
    throw e instanceof Declined ? new Stop('declined', e.message) : e;
  }
  io.spend(answer.costMicro, ceiling);
  return answer;
}

/** The JSON object in an answer, whether or not the model wrapped it in a code block. */
function jsonIn(text: string): Record<string, unknown> {
  const from = text.indexOf('{'), to = text.lastIndexOf('}');
  if (from < 0 || to <= from) throw new Error('no JSON object in the answer');
  const v = JSON.parse(text.slice(from, to + 1));
  if (!v || typeof v !== 'object' || Array.isArray(v)) throw new Error('the answer is not a JSON object');
  return v;
}

/** A call whose answer must be one JSON object. A broken answer is sent back once. */
async function askJson(io: Io, step: string, model: string, system: string, turns: Turn[]): Promise<{ value: Record<string, unknown>; turns: Turn[] }> {
  const all = [...turns];
  for (let round = 0; ; round++) {
    const answer = await ask(io, round ? `${step}:again` : step, model, system, all);
    all.push({ role: 'assistant', content: answer.raw });
    try { return { value: jsonIn(answer.text), turns: all }; }
    catch (e) {
      if (round >= 1) throw new Stop('answer', `${step}: ${(e as Error).message}`);
      all.push({ role: 'user', content: `That answer could not be read as JSON (${(e as Error).message}). Answer again with the one JSON object and nothing else.` });
    }
  }
}

// ───── files of a game ─────

function sources(dir: string): Map<string, string> {
  const found = new Map<string, string>();
  const walk = (d: string) => {
    for (const entry of readdirSync(d, { withFileTypes: true })) {
      if (entry.name.startsWith('.') || (d === dir && entry.name === 'assets')) continue;
      if (entry.isDirectory()) walk(join(d, entry.name));
      else if (entry.name.endsWith('.ts')) found.set(relative(dir, join(d, entry.name)).replace(/\\/g, '/'), readFileSync(join(d, entry.name), 'utf8'));
    }
  };
  if (existsSync(dir)) walk(dir);
  return new Map([...found].sort(([a], [b]) => (a === 'main.ts' ? -1 : b === 'main.ts' ? 1 : a.localeCompare(b))));
}
const shown = (files: Map<string, string>) => [...files].map(([path, body]) => `${path}\n${FENCE}ts\n${body.trimEnd()}\n${FENCE}`).join('\n\n');

/** How much program text a step wrote: shown to the creator instead of the code itself. */
const sizeOf = (files: { path: string; content: string }[]) => ({ files: files.length, lines: files.reduce((n, f) => n + f.content.split('\n').length, 0) });

function write(io: Io, files: { path: string; content: string }[]): void {
  for (const f of files) {
    if (!/^[a-z0-9_-]+(\/[a-z0-9_-]+)*\.ts$/i.test(f.path)) throw new Stop('answer', `a file was named "${f.path}"`);
    const to = join(io.dir, f.path);
    mkdirSync(dirname(to), { recursive: true });
    writeFileSync(to, f.content.endsWith('\n') ? f.content : f.content + '\n');
  }
}

/** The files of a programmer's answer: each in a fenced block with its path on the line before. */
function filesIn(text: string): { path: string; content: string }[] {
  const found: { path: string; content: string }[] = [];
  const block = new RegExp(`(?:^|\\n)[^\\n\`]*?([\\w./-]+\\.ts)[^\\n\`]*\\n${FENCE}(?:ts|typescript)?\\n([\\s\\S]*?)\\n${FENCE}`, 'g');
  for (const m of text.matchAll(block)) found.push({ path: m[1].replace(/^\.\//, ''), content: m[2] });
  if (found.length === 0) {
    const only = text.match(new RegExp(`${FENCE}(?:ts|typescript)?\\n([\\s\\S]*?)\\n${FENCE}`));
    if (only) found.push({ path: 'main.ts', content: only[1] });
  }
  if (!found.some((f) => f.path === 'main.ts')) throw new Stop('answer', 'the program has no main.ts');
  return found;
}
const fileList = (v: unknown) => list<{ path: string; content: string }>(v).filter((f) => typeof f.path === 'string' && typeof f.content === 'string');

/** How a game in this folder writes the path to the engine API. */
const apiPath = (io: Io) => relative(io.dir, join(io.root, 'engine', 'api')).replace(/\\/g, '/');

/**
 * Faults a build would reject, as text a model can act on. Empty when the game is fine. `expected` names the asset
 * files that count as there: the ones of the art list, while they are still being made beside the program.
 */
export function check(io: Io, expected?: string[]): string {
  const files = sources(io.dir), faults: string[] = [];
  for (const [path, code] of files) {
    for (const m of code.matchAll(/(?:from|import)\s+['"]([^'"]+)['"]/g)) {
      const spec = m[1];
      if (/^(?:\.\.\/)+engine\/api\/[a-z0-9]+$/.test(spec)) continue;
      if (spec.startsWith('.') && files.has(relative(io.dir, resolve(io.dir, dirname(path), spec + '.ts')).replace(/\\/g, '/'))) continue;
      faults.push(`${path}: forbidden import "${spec}". Only the engine API and files of the game's own folder may be imported.`);
    }
    if (/\bimport\s*\(|\brequire\s*\(/.test(code)) faults.push(`${path}: import(...) and require(...) are not allowed.`);
    const used = BANNED.filter((w) => new RegExp('(?<![.\\w\'"])' + w.replace('.', '\\.') + '\\b(?!\\s*[:?])').test(code.replace(/\/\/.*|\/\*[\s\S]*?\*\//g, '')));
    if (used.length) faults.push(`${path}: forbidden globals used: ${used.join(', ')}. Time, randomness and storage come from ctx.`);
    for (const m of code.matchAll(/['"]((?:img|sfx|music)\/[\w./-]+\.(?:png|wav))['"]/g)) {
      if (expected ? !expected.includes(m[1]) : !existsSync(join(io.dir, 'assets', m[1]))) faults.push(`${path}: the asset file "${m[1]}" does not exist. Use only files of the asset list, or draw with shapes.`);
    }
  }
  if (faults.length) return faults.join('\n');
  const tsc = join(io.root, 'node_modules', 'typescript', 'bin', 'tsc');
  if (!existsSync(tsc)) throw new Stop('service', `the type checker is not installed (${tsc})`);
  const flags = ['--noEmit', '--strict', '--target', 'ES2020', '--module', 'ESNext', '--moduleResolution', 'Bundler', '--skipLibCheck', '--lib', 'ES2020', '--pretty', 'false', '--ignoreConfig'];
  const r = spawnSync(process.execPath, [tsc, ...flags, join(io.dir, 'main.ts')], { cwd: io.dir, encoding: 'utf8', maxBuffer: 16 * 1024 * 1024 });
  if (r.status === 0) return '';
  const output = ((r.stdout ?? '') + (r.stderr ?? '')).trim();
  // An error that names no source file comes from the checker's own setup, which no model can repair.
  if (r.error || !/\.ts[(:]/.test(output)) throw new Stop('service', 'the type check could not run: ' + (r.error?.message ?? output.slice(0, 400)));
  return ('TypeScript errors:\n' + output).slice(0, 6000);
}

// ───── pictures and sounds ─────

/** What stands in for a picture that could not be made: one flat, half see-through grey. */
const standIn = (width: number, height: number) => png(width, height, () => [138, 143, 152, 150]);
/** A short silent sound: what stands in for a sound that could not be made. */
function silentWav(seconds = 0.2): Uint8Array {
  const n = Math.round(44100 * seconds), out = Buffer.alloc(44 + n * 2);
  out.write('RIFF', 0); out.writeUInt32LE(36 + n * 2, 4); out.write('WAVEfmt ', 8); out.writeUInt32LE(16, 16); out.writeUInt16LE(1, 20); out.writeUInt16LE(1, 22);
  out.writeUInt32LE(44100, 24); out.writeUInt32LE(88200, 28); out.writeUInt16LE(2, 32); out.writeUInt16LE(16, 34); out.write('data', 36); out.writeUInt32LE(n * 2, 40);
  return new Uint8Array(out);
}

/** The two pictures a game has for the shop window: the wide store picture every list shows, and an icon nobody has to make. */
export type StorePicture = 'cover' | 'icon';
/** What is kept about them: the words each is drawn from, and whether it was made. */
type Store = Record<StorePicture, { prompt: string; made: boolean }>;
const STORE_SIZE: Record<StorePicture, { ask: [number, number]; keep: [number, number]; file: string }> = {
  // The picture model has no 16:9; the middle of its wide picture is cut to the size the listed games use.
  cover: { ask: [1536, 1024], keep: [1280, 720], file: 'cover.png' },
  icon: { ask: [1024, 1024], keep: [1024, 1024], file: 'icon.png' },
};

function storeWords(plan: Plan, style: string, look: { palette: unknown[]; view: string }): Record<StorePicture, string> {
  const colours = look.palette.length ? `Colours: ${JSON.stringify(look.palette)}.` : '';
  return {
    cover: [
      `Store picture for the game "${plan.title.en}": ${plan.blurb.en}`,
      'One inviting scene that shows what the player does, with the main character or object large and clear in the middle and the game world behind it.',
      style && `Drawn this way: ${style}`, look.view && `View: ${look.view}.`, colours,
      'Wide picture. It is cut to 16:9 afterwards, so keep everything that matters away from the top and bottom edges. No text, no letters, no logo, no interface elements, no frame.',
    ].filter(Boolean).join('\n'),
    icon: [
      `App icon for the game "${plan.title.en}": ${plan.blurb.en}`,
      'One single object or character of the game, large, in the middle, on a plain background of one colour that fills the whole square to its corners. Simple and readable at a very small size.',
      style && `Drawn this way: ${style}`, colours,
      'Square picture. No text, no letters, no logo, no frame, no rounded corners.',
    ].filter(Boolean).join('\n'),
  };
}

/**
 * Draw one of the two store pictures and keep it beside the game's files (the build takes the store picture
 * from there). Returns whether it was made; a store picture that fails leaves the game its two colours.
 */
async function storePicture(io: Io, which: StorePicture, prompt: string): Promise<boolean> {
  const image = io.models.image, size = STORE_SIZE[which];
  if (!image) return false;
  const store = kept<Store>(io, 'store.json') ?? { cover: { prompt: '', made: false }, icon: { prompt: '', made: false } };
  store[which] = { prompt, made: store[which]?.made ?? false };
  keep(io, 'store.json', store);
  try {
    await io.prompt('image', io.model.image, prompt);
    io.reserve(IMAGE_CEILING_MICRO);
    let answer;
    try { answer = await image({ model: io.model.image, prompt, width: size.ask[0], height: size.ask[1], transparent: false }); }
    catch (e) { io.spend(IMAGE_CEILING_MICRO, IMAGE_CEILING_MICRO, true); throw e; }
    io.spend(answer.costMicro, IMAGE_CEILING_MICRO);
    writeFileSync(join(io.dir, size.file), fitPng(answer.png, size.keep[0], size.keep[1]) ?? answer.png);
    store[which].made = true;
    keep(io, 'store.json', store);
    await io.note({ step: 'art', code: which });
    return true;
  } catch (e) {
    if (e instanceof Stop) throw e;
    await io.note({ step: 'art', code: `${which}_failed` });
    return false;
  }
}

/**
 * With a first generation: the store picture is drawn, and the words for an icon are written down so that the
 * creator can have one made later. The icon itself is never made unasked.
 */
async function cover(io: Io, plan: Plan, style: string, look: { palette: unknown[]; view: string }): Promise<void> {
  const words = storeWords(plan, style, look);
  keep(io, 'store.json', { cover: { prompt: words.cover, made: false }, icon: { prompt: words.icon, made: false } } satisfies Store);
  await storePicture(io, 'cover', words.cover);
}

/**
 * The store picture or the icon made (again) on the creator's request, from changed words or from the ones kept.
 * The game itself stays as it is and is built once more, so that its listing gets the new picture.
 */
export async function redoStore(io: Io, input: { which: StorePicture; prompt: string }): Promise<Outcome> {
  const plan = kept<Plan>(io, 'plan.json');
  if (!plan) throw new Stop('service', 'this game is not on this machine');
  await io.note({ step: 'plan', code: 'read' });
  const art = kept<Art>(io, 'art.json'), store = kept<Store>(io, 'store.json');
  const prompt = input.prompt.trim() || store?.[input.which]?.prompt || storeWords(plan, art?.style ?? '', { palette: (art?.palette ?? []) as unknown[], view: art?.view ?? '' })[input.which];
  const file = join(io.dir, STORE_SIZE[input.which].file), before = existsSync(file) ? new Uint8Array(readFileSync(file)) : null;
  if (!(await storePicture(io, input.which, prompt))) {
    if (before) writeFileSync(file, before);
    throw new Stop('service', `the ${input.which === 'cover' ? 'store picture' : 'icon'} could not be made`);
  }
  await io.note({ step: 'code', code: 'kept' });
  await built(io, plan);
  return { plan, assets: kept<Asset[]>(io, 'assets.json') ?? [], review: null, changed: true, summary: null };
}

/** The longer side of the copy the checker is shown, in points, and the longest answer it may give. */
const CHECK_SIDE = 768, CHECK_TOKENS = 3000;
/** What the copy shown to the checker counts as when the most a check can cost is worked out, in characters. */
const CHECK_PICTURE_CHARS = 6000;
/** What the checker said about one drawn picture. */
interface Verdict { ok: boolean; faults: string[]; fix: string }

/**
 * A second pair of eyes on a drawn picture: the review model is shown a small copy of it with what was asked for.
 * Whatever goes wrong with the check itself counts as a pass, so that a fault of the checker never costs a picture.
 */
async function looksRight(io: Io, a: ImageAsk, prompt: string, bytes: Uint8Array): Promise<Verdict> {
  const pass: Verdict = { ok: true, faults: [], fix: '' };
  const b = Buffer.from(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  if (b.length < 24 || b.readUInt32BE(0) !== 0x89504e47) return pass;
  // The copy keeps the shape the picture came in, which is the provider's and not the one asked for.
  const w = b.readUInt32BE(16), h = b.readUInt32BE(20), scale = Math.min(1, CHECK_SIDE / Math.max(w, h, 1));
  const small = fitPng(bytes, Math.max(1, Math.round(w * scale)), Math.max(1, Math.round(h * scale))) ?? (bytes.length < 3_000_000 ? bytes : null);
  if (!small) return pass;
  const model = io.model.review, system = prompts(io.root).pictureCheck();
  const words = [`What it is for (class "${a.class ?? 'game'}"): ${a.for}`, `Shown in the game at ${a.width} x ${a.height} points.`,
    `Background asked for: ${a.transparent ? 'transparent' : 'filled'}.`, '', 'The request the painter was given:', prompt].join('\n');
  const ceiling = textCeilingMicro(model, system.length + words.length + CHECK_PICTURE_CHARS, CHECK_TOKENS);
  if (ceiling === null) return pass;
  await io.prompt('picture-check', model, `[system prompt: prompts/picture-check.md]\n\n[picture: ${a.name}]\n${words}`);
  io.reserve(ceiling);
  let answer;
  try {
    answer = await io.models.text({ model, system, maxTokens: CHECK_TOKENS, effort: 'low', turns: [{ role: 'user', content: [
      { type: 'image', source: { type: 'base64', media_type: 'image/png', data: Buffer.from(small).toString('base64') } }, { type: 'text', text: words }] }] });
  } catch { io.spend(ceiling, ceiling, true); return pass; }
  io.spend(answer.costMicro, ceiling);
  try {
    const v = jsonIn(answer.text);
    if (v.ok !== false) return pass;
    const faults = (Array.isArray(v.faults) ? v.faults : []).filter((f): f is string => typeof f === 'string' && !!f.trim()).map((f) => f.trim().slice(0, 200)).slice(0, 6);
    return { ok: false, faults, fix: (typeof v.fix === 'string' ? v.fix.trim() : '').slice(0, 600) || faults.join('; ') };
  } catch { return pass; }
}

export async function pictures(io: Io, asks: ImageAsk[], step: StepId): Promise<Asset[]> {
  const made: Asset[] = [];
  const image = io.models.image;
  if (!image || asks.length === 0) return made;
  let next = 0, done = 0;
  const place = (a: ImageAsk) => { mkdirSync(join(io.dir, 'assets', 'img'), { recursive: true }); return join(io.dir, 'assets', 'img', `${a.name}.png`); };
  const redraws = Math.max(0, Math.min(5, Math.round(io.redraws ?? 0) || 0));
  const draw = async (a: ImageAsk, prompt: string) => {
    await io.prompt('image', io.model.image, prompt);
    io.reserve(IMAGE_CEILING_MICRO);
    let answer;
    try { answer = await image({ model: io.model.image, prompt, width: a.width, height: a.height, transparent: a.transparent }); }
    catch (e) { io.spend(IMAGE_CEILING_MICRO, IMAGE_CEILING_MICRO, true); throw e; }
    io.spend(answer.costMicro, IMAGE_CEILING_MICRO);
    return answer;
  };
  const planned = (a: ImageAsk): Asset => ({ kind: 'image', class: a.class ?? 'game', name: a.name, file: `img/${a.name}.png`, for: a.for, width: a.width, height: a.height });
  // Three at a time: quick enough, and gentle on the provider's rate limits.
  const worker = async () => {
    while (next < asks.length) {
      const a = asks[next++];
      try {
        const prompt = a.prompt + CLASS_RULE[a.class ?? 'game'];
        let answer = await draw(a, prompt);
        // Checked, and drawn again with what was wrong added to the request. The take after the last allowed
        // redraw is kept unchecked, and so is the take before a redraw that failed.
        for (let k = 1; k <= redraws; k++) {
          const verdict = await looksRight(io, a, prompt, answer.png);
          if (verdict.ok) break;
          await io.note({ step, code: 'image_again', data: { name: a.name, k, why: verdict.faults.join('; ').slice(0, 300) } });
          try { answer = await draw(a, `${prompt} The last attempt was sent back. Do this differently: ${verdict.fix}`); }
          catch (e) { if (e instanceof Stop) throw e; break; }
        }
        writeFileSync(place(a), answer.png);
        made.push(planned(a));
        await io.note({ step, code: 'image', data: { name: a.name, i: ++done, n: asks.length } });
      } catch (e) {
        if (e instanceof Stop) throw e;
        // A picture that could not be made gets a plain stand-in, so that the program that counts on it still
        // builds; the creator sees which one it is and can have it made again.
        writeFileSync(place(a), standIn(a.width, a.height));
        made.push({ ...planned(a), placeholder: true });
        await io.note({ step, code: 'image_failed', data: { name: a.name, i: ++done, n: asks.length } });
      }
    }
  };
  await Promise.all([worker(), worker(), worker()]);
  return made.sort((a, b) => asks.findIndex((x) => x.name === a.name) - asks.findIndex((x) => x.name === b.name));
}

async function sounds(io: Io, plan: Plan, asks: SoundAsk[], music: Art['music'], step: StepId, wish = ''): Promise<Asset[]> {
  const made: Asset[] = [];
  if (asks.length === 0 && !music) return made;
  const user = [`The game: ${plan.title.en}. ${plan.blurb.en}`, '', 'Sounds:', JSON.stringify(asks.map(({ name, seconds, prompt, ...a }) => ({ name, for: a.for, seconds, description: prompt })), null, 2),
    '', 'Music loop:', music ? JSON.stringify({ for: music.for, seconds: music.seconds, tempo: music.tempo, description: music.prompt }, null, 2) : 'none'].join('\n') + wish;
  const { value } = await askJson(io, 'sound-designer', io.model.code, prompts(io.root).sound(), [{ role: 'user', content: user }]);
  const recipes = new Map(list<{ name: string } & Effect>(value.sounds).map((s) => [s.name, s]));
  for (const a of asks) {
    try {
      const bytes = effectWav(recipes.get(a.name) as Effect, Math.min(6, Math.max(0.2, Number(a.seconds) || 1) + 1));
      const file = `sfx/${a.name}.wav`;
      mkdirSync(join(io.dir, 'assets', 'sfx'), { recursive: true });
      writeFileSync(join(io.dir, 'assets', file), bytes);
      made.push({ kind: 'sound', name: a.name, file, for: a.for, seconds: Number(((bytes.length - 44) / 44100).toFixed(2)) });
    } catch {
      mkdirSync(join(io.dir, 'assets', 'sfx'), { recursive: true });
      writeFileSync(join(io.dir, 'assets', 'sfx', `${a.name}.wav`), silentWav());
      made.push({ kind: 'sound', name: a.name, file: `sfx/${a.name}.wav`, for: a.for, seconds: 0.2, placeholder: true });
      await io.note({ step, code: 'sound_failed', data: { name: a.name } });
    }
  }
  if (music) {
    try {
      mkdirSync(join(io.dir, 'assets', 'music'), { recursive: true });
      const bytes = tuneWav(value.music as Tune);
      writeFileSync(join(io.dir, 'assets', 'music', `${music.name}.wav`), bytes);
      made.push({ kind: 'music', name: music.name, file: `music/${music.name}.wav`, for: music.for, seconds: Number(((bytes.length - 44) / 44100).toFixed(2)) });
    } catch {
      writeFileSync(join(io.dir, 'assets', 'music', `${music.name}.wav`), silentWav(1));
      made.push({ kind: 'music', name: music.name, file: `music/${music.name}.wav`, for: music.for, seconds: 1, placeholder: true });
      await io.note({ step, code: 'sound_failed', data: { name: music.name } });
    }
  }
  await io.note({ step, code: 'sounds', data: { n: made.length } });
  return made;
}

/** The pictures a design asks for, brought into shape: sound names, sizes, no more of a class than it may have. */
const pictureNeeds = (v: unknown, taken: Set<string>): PictureNeed[] => list<PictureNeed>(v)
  .filter((a) => NAME.test(a.name) && !taken.has('image:' + a.name))
  .map((a) => ({ ...a, class: classOf(a.class) }))
  // No more of a class than it may have; the list keeps its order.
  .filter((a, i, all) => all.slice(0, i).filter((b) => b.class === a.class).length < MAX_OF_CLASS[a.class])
  .map((a) => ({ class: a.class, name: a.name, for: String(a.for ?? ''), width: Math.round(Number(a.width)) || 256, height: Math.round(Number(a.height)) || 256, transparent: a.class === 'fx' || a.transparent !== false }));
const imageAsks = (v: unknown, taken: Set<string>): ImageAsk[] => list<ImageAsk>(v)
  .filter((a) => NAME.test(a.name) && typeof a.prompt === 'string' && a.prompt.trim() && !taken.has('image:' + a.name))
  .map((a) => ({ ...a, class: classOf(a.class) }))
  // No more of a class than it may have; the list keeps its order.
  .filter((a, i, all) => all.slice(0, i).filter((b) => b.class === a.class).length < MAX_OF_CLASS[a.class])
  .map((a) => ({ ...a, for: String(a.for ?? ''), width: Math.round(Number(a.width)) || 256, height: Math.round(Number(a.height)) || 256, transparent: a.class === 'fx' || a.transparent !== false, frames: 1 }));
const classOf = (v: unknown): ImageClass => (v === 'ui' || v === 'fx' ? v : 'game');
const soundAsks = (v: unknown, taken: Set<string>): SoundAsk[] => list<SoundAsk>(v)
  .filter((a) => NAME.test(a.name) && typeof a.prompt === 'string' && a.prompt.trim() && !taken.has('sound:' + a.name))
  .slice(0, MAX_SOUNDS).map((a) => ({ ...a, for: String(a.for ?? '') }));

// ───── build, repair, review ─────

/** Type check, then build. Faults go back to the model that wrote the code, as often as `fix` allows. */
async function checked(io: Io, fix: (problem: string, round: number) => Promise<boolean>, expected?: string[]): Promise<void> {
  for (let round = 0; ; round++) {
    await io.note({ step: 'code', code: 'check' });
    const problem = check(io, expected);
    if (!problem) return;
    if (round >= FIX_ROUNDS || !(await fix(problem, round + 1))) throw new Stop('code', problem.slice(0, 600));
  }
}

async function built(io: Io, plan: Plan): Promise<void> {
  for (let round = 0; ; round++) {
    await io.note({ step: 'build', code: round ? 'rebuild' : 'start' });
    const b = await io.build();
    if (b.ok) return;
    // Only faults in the game's own files are a model's business. A build tool that is missing or crashed is ours:
    // sending that to a model costs money and repairs nothing.
    const own = b.log.split('\n').filter((line) => /error TS\d+|a game may import|are not allowed in a game/.test(line) && !/(^|[\s/])engine\//.test(line));
    if (own.length === 0) throw new Stop('service', b.log.slice(-600));
    if (round >= REPAIR_ROUNDS) throw new Stop('build', b.log.slice(-600));
    await io.note({ step: 'build', code: 'repair', data: { round: round + 1 } });
    const user = ['The build failed. No test run exists yet, so judge from the build output alone.', '', '## Design', JSON.stringify(plan, null, 2), '', '## Source', shown(sources(io.dir)),
      '', '## Build output (the end of it)', FENCE, b.log.slice(-6000), FENCE].join('\n');
    const { value } = await askJson(io, 'self-check', io.model.code, prompts(io.root).selfCheck(plan.modules), [{ role: 'user', content: user }]);
    if (value.result === 'service') throw new Stop('service', String(value.summary ?? '').slice(0, 600));
    const files = fileList(value.files);
    if (value.result !== 'fixed' || files.length === 0) throw new Stop('build', String(value.summary ?? b.log).slice(-600));
    write(io, files);
    const problem = check(io);
    if (problem) throw new Stop('build', problem.slice(0, 600));
  }
}

async function review(io: Io, plan: Plan, assets: Asset[]): Promise<Review | null> {
  await io.note({ step: 'build', code: 'review' });
  const art = kept<Art>(io, 'art.json');
  const described = assets.map((a) => ({ kind: a.kind, name: a.name, described_as: a.kind === 'image' ? art?.images.find((i) => i.name === a.name)?.prompt ?? a.for : a.for }));
  const user = ['## Title', JSON.stringify(plan.title), '', '## Blurb', JSON.stringify(plan.blurb), '', '## Texts', JSON.stringify(plan.texts ?? [], null, 2),
    '', '## Pictures and sounds (described by the requests they were made from; the files themselves are not attached)', JSON.stringify(described, null, 2),
    '', '## Screenshots', 'None: no test run has been made.', '', '## Source', shown(sources(io.dir))].join('\n');
  try {
    const { value } = await askJson(io, 'reviewer', io.model.review, prompts(io.root).reviewer(), [{ role: 'user', content: user }]);
    const verdict = value.verdict === 'pass' || value.verdict === 'reject' ? value.verdict : 'unsure';
    const result: Review = { verdict, findings: list(value.findings), note: texts(value.note) };
    keep(io, 'review.json', result);
    await io.note({ step: 'build', code: 'reviewed', data: { verdict } });
    return result;
  } catch (e) {
    // The game exists and works; a review that could not be read leaves the decision to the company's staff.
    if (e instanceof Stop && e.code !== 'answer' && e.code !== 'declined') throw e;
    return null;
  }
}

/**
 * The manual and the description of the finished game, written from its design and its source. A fault here
 * never costs the game: it is noted, and the creator writes the texts or has them written again.
 */
async function written(io: Io, plan: Plan): Promise<GameTexts | null> {
  await io.note({ step: 'texts', code: 'start' });
  try {
    const user = ['## Design', JSON.stringify({ title: plan.title, blurb: plan.blurb, loop: plan.loop, end: plan.end, score: plan.score, difficulty: plan.difficulty, actions: plan.actions }, null, 2), '', '## Source', shown(sources(io.dir))].join('\n');
    const { value } = await askJson(io, 'writer', io.model.plan, prompts(io.root).writer(), [{ role: 'user', content: user }]);
    const texts = cleanTexts(value);
    if (!texts.manual.en || !texts.about.en) throw new Stop('answer', 'the texts lack their English part');
    keep(io, 'texts.json', texts);
    await io.note({ step: 'texts', code: 'done' });
    return texts;
  } catch (e) {
    await io.note({ step: 'texts', code: 'failed' });
    return null;
  }
}

/** The manual and the description written again for a game that stands, at the creator's request. Nothing is built. */
export async function redoTexts(io: Io): Promise<Outcome> {
  const plan = kept<Plan>(io, 'plan.json');
  if (!plan) throw new Stop('service', 'this game is not on this machine');
  const texts = await written(io, plan);
  if (!texts) throw new Stop('service', 'the manual and the description could not be written');
  return { plan, assets: kept<Asset[]>(io, 'assets.json') ?? [], review: null, changed: false, summary: null, texts };
}

// ───── the two jobs ─────

/**
 * The parts of a first generation. The design comes first; from it the art, the sound and the program are made
 * side by side; the build needs all three. Each part leaves files behind when it is done.
 */
const PARTS = ['plan', 'art', 'sound', 'code', 'build'] as const;
export type Part = (typeof PARTS)[number];
/** The three parts that are made at the same time. */
const LINES = ['art', 'sound', 'code'] as const;
/** What is made from each part: when a part is made again, these are out of date. */
const AFTER: Record<Part, Part[]> = { plan: ['art', 'sound', 'code', 'build'], art: ['build'], sound: ['build'], code: ['build'], build: [] };
/**
 * The parts whose results stand on this machine. The list beside the game says more than the files do: a part
 * that was made again leaves the files of what is made from it in place, and those are out of date.
 */
export function finishedParts(dir: string): Part[] {
  const has = (name: string) => existsSync(join(dir, '.gen', name));
  let said: string[] | null = null;
  try { const v = has('done.json') ? JSON.parse(readFileSync(join(dir, '.gen', 'done.json'), 'utf8')) : null; said = Array.isArray(v) ? v.map(String) : null; } catch { said = null; }
  // Games made before art and sound were parts of their own: their pictures and sounds were one part, "assets".
  if (said?.includes('assets')) said = [...said, 'art', 'sound'];
  const there: Record<Part, boolean> = { plan: has('plan.json'), art: has('art.json') && has('assets.json'), sound: has('assets.json'), code: has('code.json') && existsSync(join(dir, 'main.ts')), build: false };
  if (!there.plan || (said && !said.includes('plan'))) return [];
  return PARTS.filter((part) => there[part] && (!said || said.includes(part)));
}
/** Where a generation that stopped half way goes on: the first part whose result does not stand. */
export function resumeAt(dir: string): Part {
  const done = finishedParts(dir);
  return !done.includes('plan') ? 'plan' : LINES.find((part) => !done.includes(part)) ?? 'build';
}
/** Where a generation can stop to wait for the creator: before the three parts that are made together, and before the build. */
export type Gate = 'lines' | 'build';
/** Thrown at a gate when the generation stops there to wait for the creator. Nothing is lost by it. */
export class Pause extends Error {
  part: Gate;
  constructor(part: Gate) { super(`waiting before ${part}`); this.part = part; }
}
/** What the creator added to a part in their own words when they had it made again. */
export type Notes = Partial<Record<Part, string>>;

/**
 * A new game from the creator's sentence. `from` names the part to make (again) when an earlier try of the same
 * job left results behind: every part whose result stands is used as it is and not paid again, the rest is made.
 */
export async function generate(io: Io, input: { idea: string; category: string; orientation: 'landscape' | 'portrait' }, from: Part = 'plan'): Promise<Outcome> {
  const p = prompts(io.root);
  mkdirSync(io.dir, { recursive: true });
  let finished: Part[] = from === 'plan' ? [] : finishedParts(io.dir).filter((x) => x !== from && !AFTER[from].includes(x));
  keep(io, 'done.json', finished);
  const done = (part: Part) => finished.includes(part);
  let plan = done('plan') ? kept<Plan>(io, 'plan.json') : null;
  const notes = kept<Notes>(io, 'notes.json') ?? {};
  const wish = (part: Part, about: string) => (notes[part]?.trim() ? `\n\n## What the creator asks of the ${about}\n${notes[part]!.trim()}` : '');
  // A part is finished when its result is kept; what is made from it is out of date from then on.
  const finish = (part: Part) => { finished = PARTS.filter((x) => x === part || (finished.includes(x) && !AFTER[part].includes(x))); keep(io, 'done.json', finished); io.partDone?.(); };
  // Art and sound are made at the same time and write into the same two files. Each takes the file as it is at
  // that moment and puts its own share in, in one go, so neither loses what the other wrote.
  const intoArt = (share: Partial<Art>) => keep(io, 'art.json', { ...(kept<Art>(io, 'art.json') ?? { style: '', palette: [], view: '', images: [], shapes: [], sounds: [], music: null }), ...share });
  const intoAssets = (mine: (a: Asset) => boolean, made: Asset[]) => keep(io, 'assets.json', [...(kept<Asset[]>(io, 'assets.json') ?? []).filter((a) => !mine(a)), ...made]);

  if (!plan) {
  await io.note({ step: 'plan', code: 'start' });
  const limits = ['## Limits of this version', '- Every picture is a single frame, no sprite sheets. Movement is shown by the program (moving, turning, squashing).',
    `- At most ${MAX_OF_CLASS.game} game pictures, ${MAX_OF_CLASS.ui} interface pictures, ${MAX_OF_CLASS.fx} effect textures and ${MAX_SOUNDS} sounds.`, '- Sounds are synthesised from simple tones, so describe sounds that tones and noise can make; no voices, no real instruments.',
    ...(io.models.image ? [] : ['- No picture service is connected: answer with an empty "pictures" list and describe every visual under "shapes".'])].join('\n');
  const planned = await askJson(io, 'planner', io.model.plan, p.planner(), [{ role: 'user',
    content: `The creator's sentence:\n${notes.plan?.trim() || input.idea}\n\nThe creator chose the category "${input.category}" and the orientation "${input.orientation}". Keep both.\n\n${limits}` }]);
  const raw = planned.value;
  const size = (raw.design ?? {}) as { width?: unknown; height?: unknown };
  const standard = input.orientation === 'portrait' ? [540, 960] : [960, 540];
  const w = Math.round(Number(size.width)), h = Math.round(Number(size.height));
  const fits = w >= 320 && h >= 320 && w <= 1920 && h <= 1920 && (w > h) === (input.orientation === 'landscape');
  const none = new Set<string>(), look = (raw.look ?? {}) as { palette?: unknown; view?: unknown }, m = raw.music as Art['music'];
  plan = {
    ...raw, title: texts(raw.title, 'Untitled'), blurb: texts(raw.blurb), orientation: input.orientation,
    category: CATEGORIES.includes(String(raw.category)) ? String(raw.category) : input.category,
    design: fits ? { width: w, height: h } : { width: standard[0], height: standard[1] },
    modules: (Array.isArray(raw.modules) ? raw.modules.map(String) : []).filter((m) => p.modules.includes(m)),
    look: { palette: list(look.palette), view: String(look.view ?? '') }, shapes: list(raw.shapes),
    pictures: io.models.image ? pictureNeeds(raw.pictures, none) : [], sounds: soundAsks(raw.sounds, none),
    music: m && typeof m === 'object' && typeof m.prompt === 'string' ? { ...m, name: NAME.test(m.name) ? m.name : 'theme', for: String(m.for ?? 'background') } : null,
  };
  keep(io, 'plan.json', plan);
  // What an earlier design left behind belongs to that design.
  keep(io, 'art.json', null);
  keep(io, 'assets.json', []);
  finish('plan');
  await io.note({ step: 'plan', code: 'done', data: { title: plan.title.en, ...plan.title } });
  await io.gate?.('lines');
  }

  // What the game is to get, by the design; for a game from before designs listed it, by what was made for it then.
  const old = kept<Art>(io, 'art.json');
  const needs = {
    pictures: plan.pictures ?? (old?.images ?? []).map((i): PictureNeed => ({ class: i.class ?? 'game', name: i.name, for: i.for, width: i.width, height: i.height, transparent: i.transparent })),
    sounds: plan.sounds ?? old?.sounds ?? [], music: plan.music !== undefined ? plan.music : old?.music ?? null,
    look: plan.look ?? { palette: old?.palette ?? [], view: old?.view ?? '' }, shapes: plan.shapes ?? old?.shapes ?? [],
  };
  const drawn = io.models.image ? needs.pictures : [];
  const expected: Asset[] = [
    ...drawn.map((i): Asset => ({ kind: 'image', class: i.class, name: i.name, file: `img/${i.name}.png`, for: i.for, width: i.width, height: i.height })),
    ...needs.sounds.map((x): Asset => ({ kind: 'sound', name: x.name, file: `sfx/${x.name}.wav`, for: x.for, seconds: Number(x.seconds) || 1 })),
    ...(needs.music ? [{ kind: 'music', name: needs.music.name, file: `music/${needs.music.name}.wav`, for: needs.music.for, seconds: Number(needs.music.seconds) || 8 } as Asset] : []),
  ];
  const thePlan = plan;

  // The art: one way of drawing for the whole game, the words for every picture, then the pictures themselves.
  const makeArt = async () => {
    await io.note({ step: 'art', code: 'start' });
    let style = '', words = new Map<string, string>();
    if (drawn.length) {
      const directed = await askJson(io, 'art-director', io.model.plan, p.art(), [{ role: 'user', content: [
        '## Design', JSON.stringify({ title: thePlan.title, blurb: thePlan.blurb, loop: thePlan.loop, entities: thePlan.entities, scenes: thePlan.scenes }, null, 2),
        '', '## Palette and view (decided with the design; keep them)', JSON.stringify(needs.look, null, 2),
        '', '## Pictures to write requests for', JSON.stringify(drawn, null, 2),
      ].join('\n') + wish('art', 'pictures') }]);
      style = String(directed.value.style ?? '');
      words = new Map(list<{ name: string; prompt: string }>(directed.value.images).filter((i) => typeof i.prompt === 'string' && i.prompt.trim()).map((i) => [i.name, i.prompt]));
    }
    const asks = drawn.map((i): ImageAsk => ({ ...i, file: `img/${i.name}.png`, frames: 1, prompt: words.get(i.name) ?? `${i.for || i.name}. ${style} Only this object, no people, no scenery, no text.` }));
    intoArt({ style, palette: needs.look.palette, view: needs.look.view, shapes: needs.shapes, images: asks });
    await io.note({ step: 'art', code: 'listed', data: { images: asks.length } });
    const [images] = await Promise.all([pictures(io, asks, 'art'), cover(io, thePlan, style, needs.look)]);
    intoAssets((a) => a.kind === 'image', images);
    finish('art');
    await io.note({ step: 'art', code: 'made', data: { n: images.length } });
  };
  // The sound: a recipe for every effect and the music, played by the synthesiser.
  const makeSound = async () => {
    await io.note({ step: 'sound', code: 'start', data: { n: needs.sounds.length + (needs.music ? 1 : 0) } });
    intoArt({ sounds: needs.sounds, music: needs.music });
    const audio = await sounds(io, thePlan, needs.sounds, needs.music, 'sound', wish('sound', 'sounds'));
    intoAssets((a) => a.kind !== 'image', audio);
    finish('sound');
    await io.note({ step: 'sound', code: 'made', data: { n: audio.length } });
  };
  // The program is told which files there will be, not shown them: it is written while they are being made.
  const makeCode = async () => {
  const waiting = !done('art') || !done('sound');
  await io.note({ step: 'code', code: 'start' });
  const turns: Turn[] = [{ role: 'user', content: [
    '## Design', JSON.stringify(thePlan, null, 2),
    '', '## Asset list (these files exist under the game\'s assets folder; nothing else does)', JSON.stringify(expected, null, 2),
    '', 'Pictures of the class "ui" are pieces of the interface (buttons, panels, icons). Pictures of the class "fx" are textures for particle effects: use them as the `image` of a particle kind, not as actors.',
    '', '## Drawn with shapes in code', JSON.stringify(needs.shapes, null, 2),
    '', '## Palette and view', JSON.stringify(needs.look, null, 2),
    '', '## Where the game lives', `Import the engine API as \`from '${apiPath(io)}/core'\` (and \`${apiPath(io)}/<module>\` for a module). Asset paths in \`assets\` are written as in the asset list, for example \`img/name.png\`.`,
  ].join('\n') + wish('code', 'program') }];
  const system = p.programmer(thePlan.modules);
  const first = await ask(io, 'programmer', io.model.code, system, turns);
  turns.push({ role: 'assistant', content: first.raw });
  const firstFiles = filesIn(first.text);
  write(io, firstFiles);
  await io.note({ step: 'code', code: 'files', data: sizeOf(firstFiles) });
  await checked(io, async (problem, round) => {
    await io.note({ step: 'code', code: 'fix', data: { round } });
    turns.push({ role: 'user', content: `The game does not pass the checks. Fix it and answer with every file that changes, whole, in the same format.\n\n${problem}` });
    const again = await ask(io, 'programmer:fix', io.model.code, system, turns);
    turns.push({ role: 'assistant', content: again.raw });
    write(io, filesIn(again.text).filter((f) => f.content.trim()));
    return true;
  }, waiting ? expected.map((a) => a.file) : undefined);
  keep(io, 'code.json', { checked: true });
  finish('code');
  await io.note({ step: 'code', code: 'done' });
  };
  // Did the program stand before this run touched anything? Then the texts written from it stand as well.
  const reused = done('code') && !!kept<GameTexts>(io, 'texts.json');
  // Each of the three is taken to its end even when another fails: what was finished is kept for the next try.
  const make = { art: makeArt, sound: makeSound, code: makeCode };
  const sides = await Promise.allSettled(LINES.filter((part) => !done(part)).map((part) => make[part]()));
  const faults = sides.filter((x): x is PromiseRejectedResult => x.status === 'rejected').map((x) => x.reason);
  if (faults.length) throw faults.find((e) => e instanceof Stop) ?? faults[0];

  if (from !== 'build') await io.gate?.('build');
  // The texts for the game page are written while the game builds. They stand when the program they were written
  // from stands: a run that only builds again keeps them and does not pay for them twice.
  const [building, writing] = await Promise.allSettled([built(io, plan), reused ? Promise.resolve(null) : written(io, plan)]);
  if (building.status === 'rejected') throw building.reason;
  const assets = kept<Asset[]>(io, 'assets.json') ?? [];
  return { plan, assets, review: await review(io, plan, assets), changed: true, summary: null, texts: writing.status === 'fulfilled' ? writing.value : null };
}

/** A change to an existing game, asked for in one sentence. */
export async function edit(io: Io, input: { ask: string }): Promise<Outcome> {
  const p = prompts(io.root);
  const plan = kept<Plan>(io, 'plan.json');
  const before = sources(io.dir);
  if (!plan || !before.has('main.ts')) throw new Stop('service', 'the source of this game is not on this machine');
  let assets = kept<Asset[]>(io, 'assets.json') ?? [];

  await io.note({ step: 'plan', code: 'read' });
  const system = p.editor(plan.modules);
  const turns: Turn[] = [{ role: 'user', content: [
    '## The creator\'s request', input.ask, '', '## Design', JSON.stringify(plan, null, 2), '', '## Asset list', JSON.stringify(assets, null, 2),
    '', `## Source (the engine API is imported from '${apiPath(io)}/...')`, shown(before),
  ].join('\n') }];
  await io.note({ step: 'code', code: 'start' });
  let answer = await askJson(io, 'editor', io.model.code, system, turns);
  const summary = () => texts(answer.value.summary);
  if (answer.value.changed === false || fileList(answer.value.files).length === 0) return { plan, assets, review: null, changed: false, summary: summary() };

  // New pictures and sounds the change asked for, in the format of the art step's lists.
  const taken = new Set(assets.map((a) => `${a.kind === 'image' ? 'image' : 'sound'}:${a.name}`));
  const wanted = list<Record<string, unknown>>(answer.value.assets_needed);
  const newImages = imageAsks(wanted.filter((a) => String(a.file ?? '').endsWith('.png')), taken);
  const newSounds = soundAsks(wanted.filter((a) => String(a.file ?? '').endsWith('.wav')), taken);
  if (newImages.length + newSounds.length > 0) {
    await io.note({ step: 'art', code: 'listed', data: { images: io.models.image ? newImages.length : 0, sounds: newSounds.length } });
    const [images, audio] = await Promise.all([pictures(io, newImages, 'art'), sounds(io, plan, newSounds, null, 'art')]);
    assets = [...assets, ...images, ...audio];
    keep(io, 'assets.json', assets);
  }

  write(io, fileList(answer.value.files));
  await io.note({ step: 'code', code: 'files', data: sizeOf(fileList(answer.value.files)) });
  await checked(io, async (problem, round) => {
    await io.note({ step: 'code', code: 'fix', data: { round } });
    answer = await askJson(io, 'editor:fix', io.model.code, system, [...answer.turns,
      { role: 'user', content: `The changed game does not pass the checks. Fix it and answer with the same JSON object again, with every changed file whole.\n\n${problem}` }]);
    write(io, fileList(answer.value.files));
    return true;
  });

  await built(io, plan);
  return { plan, assets, review: await review(io, plan, assets), changed: true, summary: summary() };
}

/**
 * One picture or sound made again from changed words, or an earlier take of it brought back. Nothing else is
 * touched: the program stays as it is and the game is built once more. The take that is replaced is set aside,
 * so the creator can return to it.
 */
export async function redo(io: Io, input: { kind: Asset['kind']; name: string; prompt: string; use?: number; own?: boolean }): Promise<Outcome> {
  const plan = kept<Plan>(io, 'plan.json'), art = kept<Art>(io, 'art.json');
  const assets = kept<Asset[]>(io, 'assets.json') ?? [];
  const asset = assets.find((a) => a.kind === input.kind && a.name === input.name);
  const ask = input.kind === 'image' ? art?.images.find((a) => a.name === input.name) : input.kind === 'sound' ? art?.sounds.find((a) => a.name === input.name) : art?.music?.name === input.name ? art.music : undefined;
  if (!plan || !art || !asset || !ask) throw new Stop('service', 'this picture or sound is not part of the game on this machine');
  await io.note({ step: 'plan', code: 'read' });

  const at = join(io.dir, 'assets', asset.file), ext = input.kind === 'image' ? 'png' : 'wav';
  const olds = kept<Old[]>(io, 'old.json') ?? [];
  const aside = (k: number) => `${dirname(asset.file)}/${input.name}/${k}.${ext}`;
  const put = (file: string, bytes: Uint8Array) => { mkdirSync(dirname(join(io.dir, 'old', file)), { recursive: true }); writeFileSync(join(io.dir, 'old', file), bytes); };
  // Generated sounds are 16-bit mono at 22050 Hz, 44100 bytes a second. A creator's file names its own byte rate in its header.
  const seconds = () => { const b = readFileSync(at), rate = input.own && b.length > 32 ? b.readUInt32LE(28) : 44100; return Number(((b.length - 44) / (rate || 44100)).toFixed(2)); };
  const before = new Uint8Array(readFileSync(at)), beforePrompt = ask.prompt;

  if (input.own) {
    // The creator's own file, which the site put beside the game, takes the place. What was there is kept as an earlier take.
    const mine = join(io.dir, '.gen', 'own', `${input.kind}-${input.name}.${ext}`);
    if (!existsSync(mine)) throw new Stop('service', 'the own file for this picture or sound is not on this machine');
    const k = Math.max(0, ...olds.filter((o) => o.kind === input.kind && o.name === input.name).map((o) => o.k)) + 1;
    put(aside(k), before);
    olds.push({ kind: input.kind, name: input.name, k, prompt: beforePrompt, file: aside(k) });
    copyFileSync(mine, at);
    asset.placeholder = false;
  } else if (input.use !== undefined) {
    // The earlier take and the current one change places.
    const old = olds.find((o) => o.kind === input.kind && o.name === input.name && o.k === input.use);
    if (!old || !existsSync(join(io.dir, 'old', old.file))) throw new Stop('service', 'this earlier take is not on this machine');
    copyFileSync(join(io.dir, 'old', old.file), at);
    put(old.file, before);
    ask.prompt = old.prompt;
    old.prompt = beforePrompt;
  } else {
    const k = Math.max(0, ...olds.filter((o) => o.kind === input.kind && o.name === input.name).map((o) => o.k)) + 1;
    put(aside(k), before);
    olds.push({ kind: input.kind, name: input.name, k, prompt: beforePrompt, file: aside(k) });
    ask.prompt = input.prompt;
    const made = input.kind === 'image' ? await pictures(io, [ask as ImageAsk], 'art')
      : input.kind === 'sound' ? await sounds(io, plan, [ask as SoundAsk], null, 'art') : await sounds(io, plan, [], ask as Art['music'], 'art');
    if (made.length === 0 || made[0].placeholder) {
      // What was there before comes back: a stand-in must not take the place of a take that worked.
      writeFileSync(at, before);
      throw new Stop('service', `the ${input.kind} "${input.name}" could not be made again`);
    }
    asset.placeholder = false;
  }
  if (input.kind !== 'image') asset.seconds = seconds();
  keep(io, 'art.json', art);
  keep(io, 'assets.json', assets);
  keep(io, 'old.json', olds);
  await io.note({ step: 'art', code: 'redo', data: { kind: input.kind, name: input.name } });
  await io.note({ step: 'code', code: 'kept' });
  await built(io, plan);
  return { plan, assets, review: null, changed: true, summary: null };
}
