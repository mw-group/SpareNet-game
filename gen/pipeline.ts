// From one sentence to a game folder, and from a change request to a changed game. Each step asks one
// model with one of the prompts in prompts/, keeps what came back in <game folder>/.gen/, and tells the
// caller how far it is. The caller (gen/worker.ts for the site, gen/cli.ts by hand) supplies the models,
// the build and the bookkeeping, so nothing here knows about the database or about keys.

import { spawnSync } from 'node:child_process';
import { copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { dirname, join, relative, resolve } from 'node:path';
import { Declined, type Models, type Turn } from './models.ts';
import { IMAGE_CEILING_MICRO, textCeilingMicro } from './prices.ts';
import { CATEGORIES, prompts } from './prompts.ts';
import { effectWav, tuneWav, type Effect, type Tune } from './synth.ts';

/** The steps a creator sees. */
export type StepId = 'plan' | 'art' | 'code' | 'build';
/** One line of progress: what happened, as a code the site turns into words, with the values that go into them. */
export interface Note { step: StepId; code: string; data?: Record<string, string | number> }

export interface Io {
  /** The repository: prompts/, engine/api/ and the type checker are found from here. */
  root: string;
  /** The folder of this game: main.ts, assets/, and .gen/ with what the steps answered. */
  dir: string;
  models: Models;
  model: { plan: string; code: string; review: string; image: string };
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
  gate?(part: Part): Promise<void>;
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
  design: { width: number; height: number }; modules: string[]; notes?: string; [more: string]: unknown;
}
interface ImageAsk { name: string; file: string; for: string; width: number; height: number; transparent: boolean; frames: number; prompt: string }
interface SoundAsk { name: string; file: string; for: string; seconds: number; prompt: string }
interface Art { style: string; palette: unknown[]; view: string; images: ImageAsk[]; shapes: unknown[]; sounds: SoundAsk[]; music: (SoundAsk & { tempo?: unknown }) | null; notes?: string }
/** A file that exists in the game's assets folder, as the programmer is told about it. */
export interface Asset { kind: 'image' | 'sound' | 'music'; name: string; file: string; for: string; width?: number; height?: number; seconds?: number }
export interface Review { verdict: 'pass' | 'reject' | 'unsure'; findings: unknown[]; note: Texts }
/** An earlier take of a picture or sound, set aside when it was made again: `file` is its place under the game's old/ folder. */
export interface Old { kind: Asset['kind']; name: string; k: number; prompt: string; file: string }
export interface Outcome { plan: Plan; assets: Asset[]; review: Review | null; changed: boolean; summary: Texts | null }

const FENCE = '`'.repeat(3);
const MAX_PICTURES = 8, MAX_SOUNDS = 8, FIX_ROUNDS = 2, REPAIR_ROUNDS = 2;
const NAME = /^[a-z0-9][a-z0-9-]{0,39}$/;
/** The longest answer each step may give, in tokens (thinking included). It bounds what one call can cost. */
// The upper length of one answer. The model's thinking counts into it, so it is far above what the answer itself
// needs: at 8000 the art list of the first real runs was cut off before its JSON was complete.
const MAX_TOKENS: Record<string, number> = { planner: 20000, 'art-director': 20000, 'sound-designer': 16000, programmer: 128000, editor: 128000, 'self-check': 128000, reviewer: 12000 };
// How hard a step thinks. Lists and verdicts need less of it than a design or a program.
const EFFORT: Record<string, 'low' | 'medium' | 'high'> = { planner: 'high', 'art-director': 'medium', 'sound-designer': 'medium', programmer: 'high', editor: 'high', 'self-check': 'high', reviewer: 'medium' };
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

/** Faults a build would reject, as text a model can act on. Empty when the game is fine. */
export function check(io: Io): string {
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
      if (!existsSync(join(io.dir, 'assets', m[1]))) faults.push(`${path}: the asset file "${m[1]}" does not exist. Use only files of the asset list, or draw with shapes.`);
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

async function pictures(io: Io, asks: ImageAsk[], step: StepId): Promise<Asset[]> {
  const made: Asset[] = [];
  const image = io.models.image;
  if (!image || asks.length === 0) return made;
  let next = 0, done = 0;
  // Three at a time: quick enough, and gentle on the provider's rate limits.
  const worker = async () => {
    while (next < asks.length) {
      const a = asks[next++];
      try {
        await io.prompt('image', io.model.image, a.prompt);
        io.reserve(IMAGE_CEILING_MICRO);
        let answer;
        try { answer = await image({ model: io.model.image, prompt: a.prompt, width: a.width, height: a.height, transparent: a.transparent }); }
        catch (e) { io.spend(IMAGE_CEILING_MICRO, IMAGE_CEILING_MICRO, true); throw e; }
        io.spend(answer.costMicro, IMAGE_CEILING_MICRO);
        const file = `img/${a.name}.png`;
        mkdirSync(join(io.dir, 'assets', 'img'), { recursive: true });
        writeFileSync(join(io.dir, 'assets', file), answer.png);
        made.push({ kind: 'image', name: a.name, file, for: a.for, width: a.width, height: a.height });
        await io.note({ step, code: 'image', data: { name: a.name, i: ++done, n: asks.length } });
      } catch (e) {
        if (e instanceof Stop) throw e;
        // A picture that could not be made is left out; the program draws that thing with shapes.
        await io.note({ step, code: 'image_failed', data: { name: a.name, i: ++done, n: asks.length } });
      }
    }
  };
  await Promise.all([worker(), worker(), worker()]);
  return made.sort((a, b) => asks.findIndex((x) => x.name === a.name) - asks.findIndex((x) => x.name === b.name));
}

async function sounds(io: Io, plan: Plan, asks: SoundAsk[], music: Art['music'], step: StepId): Promise<Asset[]> {
  const made: Asset[] = [];
  if (asks.length === 0 && !music) return made;
  const user = [`The game: ${plan.title.en}. ${plan.blurb.en}`, '', 'Sounds:', JSON.stringify(asks.map(({ name, seconds, prompt, ...a }) => ({ name, for: a.for, seconds, description: prompt })), null, 2),
    '', 'Music loop:', music ? JSON.stringify({ for: music.for, seconds: music.seconds, tempo: music.tempo, description: music.prompt }, null, 2) : 'none'].join('\n');
  const { value } = await askJson(io, 'sound-designer', io.model.code, prompts(io.root).sound(), [{ role: 'user', content: user }]);
  const recipes = new Map(list<{ name: string } & Effect>(value.sounds).map((s) => [s.name, s]));
  for (const a of asks) {
    try {
      const bytes = effectWav(recipes.get(a.name) as Effect, Math.min(6, Math.max(0.2, Number(a.seconds) || 1) + 1));
      const file = `sfx/${a.name}.wav`;
      mkdirSync(join(io.dir, 'assets', 'sfx'), { recursive: true });
      writeFileSync(join(io.dir, 'assets', file), bytes);
      made.push({ kind: 'sound', name: a.name, file, for: a.for, seconds: Number(((bytes.length - 44) / 44100).toFixed(2)) });
    } catch { await io.note({ step, code: 'sound_failed', data: { name: a.name } }); }
  }
  if (music && value.music) {
    try {
      const bytes = tuneWav(value.music as Tune);
      mkdirSync(join(io.dir, 'assets', 'music'), { recursive: true });
      writeFileSync(join(io.dir, 'assets', 'music', `${music.name}.wav`), bytes);
      made.push({ kind: 'music', name: music.name, file: `music/${music.name}.wav`, for: music.for, seconds: Number(((bytes.length - 44) / 44100).toFixed(2)) });
    } catch { await io.note({ step, code: 'sound_failed', data: { name: music.name } }); }
  }
  await io.note({ step, code: 'sounds', data: { n: made.length } });
  return made;
}

const imageAsks = (v: unknown, taken: Set<string>): ImageAsk[] => list<ImageAsk>(v)
  .filter((a) => NAME.test(a.name) && typeof a.prompt === 'string' && a.prompt.trim() && !taken.has('image:' + a.name))
  .slice(0, MAX_PICTURES)
  .map((a) => ({ ...a, for: String(a.for ?? ''), width: Math.round(Number(a.width)) || 256, height: Math.round(Number(a.height)) || 256, transparent: a.transparent !== false, frames: 1 }));
const soundAsks = (v: unknown, taken: Set<string>): SoundAsk[] => list<SoundAsk>(v)
  .filter((a) => NAME.test(a.name) && typeof a.prompt === 'string' && a.prompt.trim() && !taken.has('sound:' + a.name))
  .slice(0, MAX_SOUNDS).map((a) => ({ ...a, for: String(a.for ?? '') }));

// ───── build, repair, review ─────

/** Type check, then build. Faults go back to the model that wrote the code, as often as `fix` allows. */
async function checked(io: Io, fix: (problem: string, round: number) => Promise<boolean>): Promise<void> {
  for (let round = 0; ; round++) {
    await io.note({ step: 'code', code: 'check' });
    const problem = check(io);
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

// ───── the two jobs ─────

/** The parts of a first generation, in their order. Each leaves a file behind when it is done. */
const PARTS = ['plan', 'art', 'assets', 'code', 'build'] as const;
export type Part = (typeof PARTS)[number];
/** Where a generation that stopped half way goes on: the first part whose result is not on this machine. */
export function resumeAt(dir: string): Part {
  const has = (name: string) => existsSync(join(dir, '.gen', name));
  // The list of finished parts says more than the files do: a part that was made again leaves the files of the
  // parts after it in place, and those are out of date until they are made again or taken as they are.
  let done: string[] | null = null;
  try { const v = has('done.json') ? JSON.parse(readFileSync(join(dir, '.gen', 'done.json'), 'utf8')) : null; done = Array.isArray(v) ? v.map(String) : null; } catch { done = null; }
  const ready = (part: Part, file: string) => has(file) && (!done || done.includes(part));
  return !ready('plan', 'plan.json') ? 'plan' : !ready('art', 'art.json') ? 'art' : !ready('assets', 'assets.json') ? 'assets' : !ready('code', 'code.json') || !existsSync(join(dir, 'main.ts')) ? 'code' : 'build';
}
/** Thrown between two parts when the generation stops there to wait for the creator. Nothing is lost by it. */
export class Pause extends Error {
  part: Part;
  constructor(part: Part) { super(`waiting before ${part}`); this.part = part; }
}
/** What the creator added to a part in their own words when they had it made again. */
export type Notes = Partial<Record<Part, string>>;

/**
 * A new game from the creator's sentence. `from` names the part to start with when an earlier try of the same
 * job stopped later than the beginning: what the parts before it left behind is used as it is and not paid again.
 */
export async function generate(io: Io, input: { idea: string; category: string; orientation: 'landscape' | 'portrait' }, from: Part = 'plan'): Promise<Outcome> {
  const p = prompts(io.root);
  mkdirSync(io.dir, { recursive: true });
  const done = (part: Part) => PARTS.indexOf(part) < PARTS.indexOf(from);
  let plan = done('plan') ? kept<Plan>(io, 'plan.json') : null, art = done('art') ? kept<Art>(io, 'art.json') : null;
  let assets = done('assets') ? kept<Asset[]>(io, 'assets.json') : null;
  const notes = kept<Notes>(io, 'notes.json') ?? {};
  const wish = (part: Part, about: string) => (notes[part]?.trim() ? `\n\n## What the creator asks of the ${about}\n${notes[part]!.trim()}` : '');
  // A part is finished when its result is kept; what stood after it in the list is out of date from then on.
  const finish = (part: Part) => { keep(io, 'done.json', PARTS.slice(0, PARTS.indexOf(part) + 1)); io.partDone?.(); };
  const gate = async (part: Part) => { if (part !== from) await io.gate?.(part); };
  keep(io, 'done.json', PARTS.slice(0, PARTS.indexOf(from)));

  if (!plan) {
  await io.note({ step: 'plan', code: 'start' });
  const planned = await askJson(io, 'planner', io.model.plan, p.planner(), [{ role: 'user',
    content: `The creator's sentence:\n${notes.plan?.trim() || input.idea}\n\nThe creator chose the category "${input.category}" and the orientation "${input.orientation}". Keep both.` }]);
  const raw = planned.value;
  const size = (raw.design ?? {}) as { width?: unknown; height?: unknown };
  const standard = input.orientation === 'portrait' ? [540, 960] : [960, 540];
  const w = Math.round(Number(size.width)), h = Math.round(Number(size.height));
  const fits = w >= 320 && h >= 320 && w <= 1920 && h <= 1920 && (w > h) === (input.orientation === 'landscape');
  plan = {
    ...raw, title: texts(raw.title, 'Untitled'), blurb: texts(raw.blurb), orientation: input.orientation,
    category: CATEGORIES.includes(String(raw.category)) ? String(raw.category) : input.category,
    design: fits ? { width: w, height: h } : { width: standard[0], height: standard[1] },
    modules: (Array.isArray(raw.modules) ? raw.modules.map(String) : []).filter((m) => p.modules.includes(m)),
  };
  keep(io, 'plan.json', plan);
  finish('plan');
  await io.note({ step: 'plan', code: 'done', data: { title: plan.title.en, ...plan.title } });
  }

  if (!art) {
  await gate('art');
  await io.note({ step: 'art', code: 'start' });
  const limits = ['## Limits of this version', `- Every picture is a single frame: "frames" is 1, no sprite sheets. Movement is shown by the program (moving, turning, squashing).`,
    `- At most ${MAX_PICTURES} pictures and ${MAX_SOUNDS} sounds.`, '- Sounds are synthesised from simple tones, so describe sounds that tones and noise can make; no voices, no real instruments.',
    ...(io.models.image ? [] : ['- No picture service is connected: answer with an empty "images" list and describe every visual under "shapes".'])].join('\n');
  const directed = await askJson(io, 'art-director', io.model.plan, p.art(), [{ role: 'user', content: `## Design\n${JSON.stringify(plan, null, 2)}\n\n${limits}${wish('art', 'pictures and sounds')}` }]);
  const none = new Set<string>();
  const m = directed.value.music as Art['music'];
  art = {
    style: String(directed.value.style ?? ''), view: String(directed.value.view ?? ''), palette: list(directed.value.palette), shapes: list(directed.value.shapes),
    images: imageAsks(directed.value.images, none), sounds: soundAsks(directed.value.sounds, none),
    music: m && typeof m === 'object' && typeof m.prompt === 'string' ? { ...m, name: NAME.test(m.name) ? m.name : 'theme', for: String(m.for ?? 'background') } : null,
  };
  keep(io, 'art.json', art);
  finish('art');
  await io.note({ step: 'art', code: 'listed', data: { images: io.models.image ? art.images.length : 0, sounds: art.sounds.length + (art.music ? 1 : 0) } });
  }
  if (!assets) {
  await gate('assets');
  const [images, audio] = await Promise.all([pictures(io, art.images, 'art'), sounds(io, plan, art.sounds, art.music, 'art')]);
  assets = [...images, ...audio];
  keep(io, 'assets.json', assets);
  finish('assets');
  }

  if (!done('code')) {
  await gate('code');
  const images = assets.filter((a) => a.kind === 'image');
  await io.note({ step: 'code', code: 'start' });
  const missing = art.images.filter((i) => !images.some((a) => a.name === i.name)).map((i) => ({ for: i.for, how: `no picture exists; draw it with shapes, about ${i.width}x${i.height}` }));
  const turns: Turn[] = [{ role: 'user', content: [
    '## Design', JSON.stringify(plan, null, 2),
    '', '## Asset list (these files exist under the game\'s assets folder; nothing else does)', JSON.stringify(assets, null, 2),
    '', '## Drawn with shapes in code', JSON.stringify([...art.shapes, ...missing], null, 2),
    '', '## Palette and style', JSON.stringify({ style: art.style, view: art.view, palette: art.palette }, null, 2),
    '', '## Where the game lives', `Import the engine API as \`from '${apiPath(io)}/core'\` (and \`${apiPath(io)}/<module>\` for a module). Asset paths in \`assets\` are written as in the asset list, for example \`img/name.png\`.`,
  ].join('\n') + wish('code', 'program') }];
  const system = p.programmer(plan.modules);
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
  });
  keep(io, 'code.json', { checked: true });
  finish('code');
  }

  await gate('build');
  await built(io, plan);
  return { plan, assets, review: await review(io, plan, assets), changed: true, summary: null };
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
export async function redo(io: Io, input: { kind: Asset['kind']; name: string; prompt: string; use?: number }): Promise<Outcome> {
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
  const seconds = () => Number(((readFileSync(at).length - 44) / 44100).toFixed(2));
  const before = new Uint8Array(readFileSync(at)), beforePrompt = ask.prompt;

  if (input.use !== undefined) {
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
    if (made.length === 0) throw new Stop('service', `the ${input.kind} "${input.name}" could not be made again`);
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
