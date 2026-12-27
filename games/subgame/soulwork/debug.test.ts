/// <reference lib="dom" />
// The panel for trying things out, on the key 0; what the picture costs, on the key 9, and 8 copies it. Only in the copy that is played on this computer: a build for the public leaves this file out altogether.
// It is drawn by the browser, not by the game, so it costs the game neither letters nor pictures. Chinese only.
// From the moment it is opened the game keeps another save, a copy of the real one, until 回到原来的存档 is pressed.
//
// Reaches into play.ts and world.ts on purpose, past what they show to others: nothing there has to know about it.

import type { Ctx } from '../../../engine/api/core';
import * as gear from './gear/gear';
import { MODELS } from './models';
import type { Play } from './play';
import type { Hold, Probe, Probing } from './probe';
import type { Area, Body, Deeds, Field, Order, Spot, Wish } from './types';
import { THINGS } from './ui-atlas';
import type { World } from './world';

type Words = [en: string, ja: string, zh: string];
interface Names { items: Record<string, { name: Words }>; places: Record<string, { name?: Words }> }
interface Inner {
  ctx: Ctx; t: Names; talk: string[] | null; waking: boolean; tending: boolean; sinks: unknown; target: Body | null;
  halt(): void; go(): void; travel(id: string): Promise<void>; changed(sound?: string): void; buttons(): string[];
}
interface Land { seat: string; news: { t: string; who?: Body }[]; raiseAll(): void; leaveRoom(): void; look(): void; through(a: Area, layer: number): string }

// ───────── The other save ─────────
const OWN = ['deeds', 'learned', 'read'], ON = 'debug-on', BEFORE = 'debug-before';
const wrapped = new WeakSet<object>();
let on = false;
/** As long as it is on, what belongs to the journey is read and written under names of its own. Called wherever a scene begins; the real save is never touched. */
function saves(ctx: Ctx): void {
  const s = ctx.save as { get<T>(key: string, fallback: T): T; set(key: string, value: unknown): void }; if (wrapped.has(s)) { sign(); return; } wrapped.add(s);
  const get = s.get.bind(s), set = s.set.bind(s), name = (key: string): string => (on && OWN.includes(key) ? 'debug-' + key : key);
  on = get(ON, false); s.get = (key, fallback) => get(name(key), fallback); s.set = (key, value) => set(name(key), value); sign();
}
/** The journey as it stands goes on in the other save. What lay there before can be fetched back once. */
function begin(ctx: Ctx, deeds: Deeds): void {
  if (on) return; const was = ctx.save.get<Deeds | null>('debug-deeds', null), known = ctx.save.get<string[]>('learned', []); if (was) ctx.save.set(BEFORE, was);
  on = true; ctx.save.set(ON, true); ctx.save.set('deeds', deeds); ctx.save.set('learned', known); sign();
}
let mark: HTMLElement | null = null, show = false;
function sign(): void {
  if (!on && !show) { mark?.remove(); mark = null; return; }
  if (!mark) { mark = el('div', on ? '调试中' : '', 'position:fixed;right:10px;bottom:8px;z-index:99998;font:14px sans-serif;color:#eee;background:#0009;padding:3px 8px;border-radius:4px;pointer-events:none;white-space:pre;text-align:left'); }
  if (!mark.isConnected || mark.parentElement !== home()) home().append(mark);
}

// ───────── Cheats ─────────
const CHEATS = { safe: '无敌', kill: '一击必杀', breath: '体力不减', flask: '血瓶不减', calm: '怪不动手' };
type Cheat = keyof typeof CHEATS;
const cheat: Record<Cheat, boolean> = { safe: false, kill: false, breath: false, flask: false, calm: false };
/** The rules stay as they are; what goes into a step and comes out of it is changed. */
function cheats(w: World): void {
  const p = w.parts as { think(f: Field, dt: number): Map<number, Order>; land(f: Field, dt: number): void }, own = w as unknown as Land, think = p.think, land = p.land, step = w.step.bind(w);
  p.think = (f, dt) => (cheat.calm ? new Map(w.foes.map((q) => [q.id, { vx: 0, vz: 0, face: q.face, turn: 0 }])) : think(f, dt));
  p.land = (f, dt) => {
    if (!cheat.kill) { land(f, dt); return; }
    // With one life left every blow is the last one. The life is only lent for this moment: how a boss behaves goes by it.
    const was = w.foes.filter((q) => q.stance !== 'dead').map((q) => [q, q.hp] as const), n = own.news.length; for (const [q] of was) q.hp = Math.min(q.hp, 1); land(f, dt);
    const hit = new Set(own.news.slice(n).filter((q) => q.t === 'hit').map((q) => q.who)); for (const [q, hp] of was) if (q.stance !== 'dead' && !hit.has(q)) q.hp = hp;
  };
  w.step = (wish: Wish) => {
    const h = w.hero, d = h.drinks, lives = h.stance !== 'dead', lent = cheat.safe && lives; if (cheat.breath) h.stamina = h.staminaMax; if (lent) h.hp = 1e9;
    step(wish);
    if (lent && h.stance !== 'dead') h.hp = h.hpMax; if (cheat.breath) h.stamina = h.staminaMax; if (cheat.flask && lives && h.drinks < d) h.drinks = d;
  };
}

// ───────── What it costs to draw ─────────
/** The engine draws with WebGL 1; its clock and its way to draw many at once are extensions there. */
interface Timer { TIME_ELAPSED_EXT: number; GPU_DISJOINT_EXT: number; QUERY_RESULT_EXT: number; QUERY_RESULT_AVAILABLE_EXT: number; createQueryEXT(): object | null; deleteQueryEXT(q: object): void; beginQueryEXT(to: number, q: object): void; endQueryEXT(to: number): void; getQueryObjectEXT(q: object, what: number): unknown }
let gl: WebGLRenderingContext | null | undefined, timer: Timer | null = null, faces = 0, draws = 0, asked: object[] = [], gpu = -1, frames = 0, since = 0, fps = 0;
function meter(): void {
  if (gl !== undefined) return; const g = (gl = document.querySelector('canvas')?.getContext('webgl') ?? null); if (!g) return;
  const count = (mode: number, n: number, times = 1): void => { if (!show) return; draws++; faces += times * (mode === g.TRIANGLES ? n / 3 : mode === g.TRIANGLE_STRIP || mode === g.TRIANGLE_FAN ? Math.max(0, n - 2) : 0); }, a = g.drawElements.bind(g), b = g.drawArrays.bind(g);
  g.drawElements = (m, k, t, o) => { count(m, k); a(m, k, t, o); }; g.drawArrays = (m, f, k) => { count(m, k); b(m, f, k); };
  const many = g.getExtension('ANGLE_instanced_arrays');
  if (many) { const c = many.drawElementsInstancedANGLE.bind(many), d = many.drawArraysInstancedANGLE.bind(many); many.drawElementsInstancedANGLE = (m, k, t, o, i) => { count(m, k, i); c(m, k, t, o, i); }; many.drawArraysInstancedANGLE = (m, f, k, i) => { count(m, k, i); d(m, f, k, i); }; }
  timer = g.getExtension('EXT_disjoint_timer_query') as Timer | null;
}
/** How much the pictures take on the card, counted from the first one as they are handed over and let go. */
const held = new Map<object, number>(); let bytes = 0;
function weigh(): void {
  document.addEventListener('visibilitychange', () => { last = 0; });
  const P = globalThis.WebGLRenderingContext?.prototype as unknown as Record<string, (...a: unknown[]) => unknown> | undefined; if (!P) return;
  const over = (name: string, then: (g: WebGLRenderingContext, a: unknown[]) => void): void => { const was = P[name]; if (was) P[name] = function (this: WebGLRenderingContext, ...a: unknown[]) { const r = was.apply(this, a); try { then(this, a); } catch { /* Only counted, never in the way. */ } return r; }; };
  const bound = (g: WebGLRenderingContext, to: unknown): object | null => (to === g.TEXTURE_2D ? g.getParameter(g.TEXTURE_BINDING_2D) : null) as object | null, note = (t: object | null, n: number): void => { if (t) { bytes += n - (held.get(t) ?? 0); held.set(t, n); } };
  const deep = (g: WebGLRenderingContext, format: unknown): number => (format === g.LUMINANCE || format === g.ALPHA ? 1 : format === g.LUMINANCE_ALPHA ? 2 : 4);
  over('texImage2D', (g, a) => { if (a[1]) return; const t = bound(g, a[0]); if (t) small.delete(t); const p = a[5] as { width?: number; height?: number } | undefined, [w, h, f] = a.length > 6 ? [Number(a[3]), Number(a[4]), a[6]] : [p?.width ?? 0, p?.height ?? 0, a[3]]; note(t, w * h * deep(g, f)); });
  over('compressedTexImage2D', (g, a) => { if (!a[1]) note(bound(g, a[0]), (a[6] as ArrayBufferView | undefined)?.byteLength ?? 0); });
  // The smaller versions of a picture are a third of it.
  over('generateMipmap', (g, a) => { const t = bound(g, a[0]), n = t && held.get(t); if (t && n && !small.has(t)) { small.add(t); note(t, (n * 4) / 3); } });
  over('deleteTexture', (_, [t]) => { const n = held.get(t as object); if (n === undefined) return; bytes -= n; held.delete(t as object); });
}
const small = new WeakSet<object>();

/** The pictures of the last ten seconds and how long each was waited for; and the last few that took very long, with the place where he was. */
const OFTEN = 500, SPAN = 10000, LONG = 100, KEPT = 8;
let last = 0, waits: [at: number, ms: number][] = [], halts: string[] = [], where = '', view = '', told = 0;
const clock = (): string => new Date().toLocaleTimeString('ja-JP', { hour12: false });
const worst = (): number => waits.reduce((n, q) => Math.max(n, q[1]), 0);
/** Once in every picture, before it is drawn. */
function measure(h: Body, here: string, eye: { yaw: number; pitch: number }): void {
  if (!mark) return; if (!show) { if (mark.textContent !== '调试中') mark.textContent = '调试中'; last = 0; waits = []; return; }
  const round = (a: number): number => Math.round(((a % 360) + 360) % 360);
  meter(); const now = performance.now(), took = last ? now - last : 0; last = now; frames++; where = `${here}　x ${h.x.toFixed(1)}　y ${h.y.toFixed(1)}　z ${h.z.toFixed(1)}　朝向 ${round(h.face)}`; view = `镜头 ${round(eye.yaw)}，俯仰 ${Math.round(eye.pitch)}`;
  if (took) { waits.push([now, took]); while (waits.length && now - waits[0]![0] > SPAN) waits.shift(); if (took >= LONG) { halts.push(`${clock()}　${Math.round(took)} 毫秒　${where}`); if (halts.length > KEPT) halts.shift(); } }
  if (now - since > OFTEN) {
    if (since) { fps = Math.round((frames * 1000) / (now - since)); count = [Math.round(faces), draws]; } frames = 0; since = now;
    mark.textContent = `${on ? '调试中　' : ''}${numbers()}\n${where}\n${now < told ? '已复制，贴给我们就行' : '按 8 复制　按 9 关掉'}`;
  }
  faces = draws = 0; if (!gl || !timer) return; const g = gl, t = timer;
  while (asked.length && t.getQueryObjectEXT(asked[0]!, t.QUERY_RESULT_AVAILABLE_EXT)) { const q = asked.shift()!; if (!g.getParameter(t.GPU_DISJOINT_EXT)) { const ms = Number(t.getQueryObjectEXT(q, t.QUERY_RESULT_EXT)) / 1e6; gpu = gpu < 0 ? ms : gpu * 0.9 + ms * 0.1; } t.deleteQueryEXT(q); }
  // Asked now, answered some pictures later. The drawing is done before anything else that waits gets its turn.
  if (asked.length > 4) return; const q = t.createQueryEXT(); if (!q) return; asked.push(q); t.beginQueryEXT(t.TIME_ELAPSED_EXT, q); void Promise.resolve().then(() => t.endQueryEXT(t.TIME_ELAPSED_EXT));
}

let count = [0, 0];
const numbers = (): string => `每秒 ${fps} 帧　十秒里最慢 ${Math.round(worst())} 毫秒　显卡 ${gpu < 0 ? '量不到' : gpu.toFixed(1) + ' 毫秒'}\n${count[0]} 面　${count[1]} 次绘制　图占显存 ${(bytes / 1e6).toFixed(0)} MB`;
let built = '';
function turn(): void {
  // Not every copy has this file.
  if (!built) void fetch('build.json').then((r) => r.json()).then((q: { built?: string }) => { built = q.built ?? ''; }, () => undefined);
  show = !show; frames = since = last = 0; waits = []; halts = []; sign();
}
/** Everything one has to know to stand in the same place, as text to be pasted. */
async function copy(): Promise<boolean> { // Nothing is waited for before the copying: a browser allows it only right after a key or a click.
  const info = gl?.getExtension('WEBGL_debug_renderer_info'), card = info ? String(gl!.getParameter(info.UNMASKED_RENDERER_WEBGL)) : '', c = document.querySelector('canvas');
  const text = ['比死者更轻　画面数字　' + new Date().toLocaleString('ja-JP', { hour12: false }), where + '　' + view, numbers(), ...(halts.length ? ['顿过的几下：', ...halts] : ['没有超过 0.1 秒的停顿']), `画面 ${c?.width ?? 0}×${c?.height ?? 0}　${card}`, built && '打包时间 ' + built].filter(Boolean).join('\n');
  let done = false; try { await navigator.clipboard.writeText(text); done = true; } catch {
    // Where the browser does not allow it, the old way.
    const t = el('textarea', '', 'position:fixed;opacity:0') as HTMLTextAreaElement; t.value = text; home().append(t); t.select(); done = document.execCommand('copy'); t.remove(); document.querySelector('canvas')?.focus();
  }
  if (done) told = performance.now() + 2500; return done;
}

// ───────── The panel ─────────
const home = (): HTMLElement => (document.fullscreenElement as HTMLElement | null) ?? document.body;
function el(tag: string, text = '', css = ''): HTMLElement { const e = document.createElement(tag); if (text) e.textContent = text; if (css) e.style.cssText = css; return e; }
const BTN = 'font:16px sans-serif;min-height:40px;padding:6px 12px;margin:3px;border:1px solid #777;border-radius:5px;color:#eee;background:#3a3a3a;cursor:pointer';
const KINDS: [string, string][] = [['short', '短剑'], ['great', '大剑'], ['axe', '斧子'], ['hammer', '锤子'], ['spear', '长枪']], WEAR: [string, string][] = [['head', '头'], ['body', '身'], ['arms', '手臂'], ['legs', '腿']];
const STATS: [string, string][] = [['bone', '骨（生命）'], ['breath', '息（体力）'], ['shoulder', '肩（负重）'], ['arm', '臂（重武器）'], ['hand', '手（轻武器）']];

class Debug implements Probe {
  private p: Inner; private w: World; private play: Play; private box: HTMLElement | null = null; private lands: Area[] | null = null; private folded = new Set<string>(['装备', '道具']); private said = ''; private busy = false; private gone = false;
  constructor(hold: Hold) {
    this.play = hold.play; this.p = hold.play as unknown as Inner; this.w = hold.world; cheats(this.w); sign(); window.addEventListener('keydown', this.key, true);
  }
  tick(): void { measure(this.w.hero, this.place('area-' + this.w.here), this.play.eye); }
  stop(): void { this.gone = true; window.removeEventListener('keydown', this.key, true); this.box?.remove(); this.box = null; }
  private key = (e: KeyboardEvent): void => {
    if (e.repeat) return; if (e.code === 'Digit9' || e.code === 'Numpad9') { turn(); this.draw(); return; } if (show && (e.code === 'Digit8' || e.code === 'Numpad8')) { void copy(); return; }
    if ((e.code !== 'Digit0' && e.code !== 'Numpad0')) return; if (this.box) this.close(); else this.open();
  };
  private open(): void {
    const { p, w, play } = this; if (!play.ready || play.open || w.dead || p.talk || p.waking || p.sinks || this.busy) return;
    p.halt(); play.save(); begin(p.ctx, w.keep()); this.said = '';
    this.box = el('div', '', 'position:fixed;right:0;top:0;bottom:0;width:min(520px,60vw);overflow:auto;z-index:99999;background:#1c1c1cf2;color:#eee;font:16px sans-serif;text-align:left;padding:12px;box-sizing:border-box;user-select:none');
    for (const n of ['pointerdown', 'pointerup', 'mousedown', 'mouseup', 'click', 'wheel', 'touchstart', 'touchend', 'contextmenu']) this.box.addEventListener(n, (e) => { e.stopPropagation(); if (n === 'contextmenu' || (n === 'mousedown' && e.target !== this.box)) e.preventDefault(); });
    home().append(this.box); this.draw(); if (!this.lands) void this.fetch();
  }
  /** The game hears keys only while its picture has the focus, which a button that was pressed has taken. */
  private shut(): void { this.box?.remove(); this.box = null; document.querySelector('canvas')?.focus(); }
  private close(): void { this.shut(); if (!this.gone) this.p.go(); }
  private async fetch(): Promise<void> { const c = this.p.ctx.content, all: Area[] = []; for (let i = 0; i < c.count('areas'); i++) all.push(await c.get<Area>('areas', i, { quiet: true })); this.lands = all; this.draw(); }

  private item(id: string): string { return this.p.t.items[id]?.name[2] ?? id; }
  private place(id: string): string { return this.p.t.places[id]?.name?.[2] ?? id; }

  private lamp(id: string): string { return this.place(({ 'gate-lamp': 'rest-pit', 'gate-lamp2': 'rest-hall' } as Record<string, string>)[id] ?? 'rest-' + id.slice(id.indexOf('-') + 1)); }

  // ───────── Drawing it ─────────
  private draw(): void {
    const b = this.box; if (!b) return; const at = b.scrollTop, w = this.w, d = w.deeds, T = gear.tables(), out: HTMLElement[] = [];
    const head = (text: string): boolean => { const shut = this.folded.has(text), h = el('div', (shut ? '＋ ' : '－ ') + text, 'font-size:18px;font-weight:bold;margin:14px 0 4px;padding:4px 0;border-bottom:1px solid #666;cursor:pointer'); h.addEventListener('click', () => { if (shut) this.folded.delete(text); else this.folded.add(text); this.draw(); }); out.push(h); return !shut; };
    const line = (label = ''): HTMLElement => { const q = el('div', '', 'display:flex;flex-wrap:wrap;align-items:center'); if (label) q.append(el('span', label, 'min-width:150px;color:#bbb')); out.push(q); return q; };
    const act = (to: HTMLElement, text: string, fn: () => void, lit = false): HTMLElement => { const q = el('button', text, BTN + (lit ? ';background:#c98a2b;color:#111;border-color:#ffd27a' : '')); q.addEventListener('click', () => { if (this.busy) return; fn(); this.draw(); }); to.append(q); return q; };
    const top = line(); act(top, '关（0）', () => this.close()); act(top, '回到原来的存档', () => this.back()); if (this.p.ctx.save.get(BEFORE, null)) act(top, '接着上次的调试存档', () => this.before());
    out.push(el('div', this.said || (this.busy ? '正在过去……' : '现在用的是另一份存档，原来的不动。'), 'color:#ffd27a;margin:4px 3px'));

    if (head('开关')) { const q = line(); for (const k of Object.keys(CHEATS) as Cheat[]) act(q, CHEATS[k] + (cheat[k] ? '：开' : '：关'), () => { cheat[k] = !cheat[k]; }, cheat[k]); }

    if (head('画面数字')) {
      const q = line(); act(q, '显示（9）' + (show ? '：开' : '：关'), () => turn(), show); if (show) act(q, '复制（8）', () => { void copy().then((ok) => { this.said = ok ? '已复制，贴给我们就行。' : '浏览器不让复制。'; this.draw(); }); });
      q.append(el('span', '碰到卡或难看的地方，站着不动按 8。', 'color:#bbb'));
    }

    if (head('血瓶')) {
      const f = gear.flask(d), h = gear.flaskHolds(f), q = line(`喝 ${w.hero.drinks}/${h.drinks} 次`), set = (more: number, better: number): void => { const m = T.flask.most, c = (n: number): number => Math.max(0, Math.min(m, n)); w.deeds.flask = { more: c(more), better: c(better) }; w.changed(); w.hero.drinks = Math.min(w.hero.drinks, gear.flaskHolds(gear.flask(w.deeds)).drinks); };
      act(q, f ? '补满' : '拿到血瓶', () => { if (!gear.flask(w.deeds)) set(0, 0); w.hero.drinks = gear.flaskHolds(gear.flask(w.deeds)).drinks; });
      if (f) { const a = line(`次数 ${f.more}/${T.flask.most}`); act(a, '－', () => set(f.more - 1, f.better)); act(a, '＋', () => set(f.more + 1, f.better)); const c = line(`恢复 ${f.better}/${T.flask.most}`); act(c, '－', () => set(f.more, f.better - 1)); act(c, '＋', () => set(f.more, f.better + 1)); }
    }

    if (head('重量和等级')) {
      const q = line(`重量 ${d.weight}`), add = (n: number): void => { w.weight = w.deeds.weight + n; }; act(q, '＋100', () => add(100)); act(q, '＋1000', () => add(1000)); act(q, '清零', () => { w.weight = 0; });
      const all = line(`等级 ${gear.level(d)}`), grow = (k: string, n: number): void => { w.deeds.stats[k] = Math.max(0, (w.deeds.stats[k] ?? 0) + n); w.changed(); }; act(all, '每项 ＋1', () => { for (const [k] of STATS) grow(k, 1); }); act(all, '每项 －1', () => { for (const [k] of STATS) grow(k, -1); });
      for (const [k, name] of STATS) { const r = line(`${name} ${d.stats[k] ?? 0}`); act(r, '－', () => grow(k, -1)); act(r, '＋', () => grow(k, 1)); act(r, '＋10', () => grow(k, 10)); }
    }

    // What has no picture yet belongs to lands that are not made.
    const made = (of: object): string[] => Object.keys(of).filter((id) => THINGS.includes(id)), arms = made(T.weapons).filter((id) => id === 'sword' || MODELS['held-' + id]), shields = made(T.shields), clothes = made(T.clothes), charms = made(T.charms), every = [...arms, ...shields, ...clothes, ...charms];
    if (head('装备')) {
      const take = (id: string): void => { w.deeds.bag[id] ||= 1; const slot = gear.slotOf(id); if (slot) w.deeds = gear.wear(w.deeds, slot, id); w.changed(); }, has = (id: string): boolean => !!w.deeds.bag[id], list = (name: string, ids: string[]): void => { if (!ids.length) return; const q = line(name); for (const id of ids) act(q, this.item(id) + (gear.wears(d, id) ? '（用着）' : ''), () => take(id), has(id)); };
      const q = line(); act(q, '全部给我', () => { for (const id of every) w.deeds.bag[id] ||= 1; w.changed(); this.said = '全部装备都在包里了。'; }); q.append(el('span', '点一下：拿到并换上。亮的是已经有的。', 'color:#bbb'));
      const now = d.worn.right, up = now ? d.up[now] ?? 0 : 0; if (now && T.weapons[now]) { const r = line(`${this.item(now)} 强化`); for (let i = 0; i <= T.improve.max; i++) act(r, String(i), () => { w.deeds.up[now] = i; if (i < T.improve.cutAt && w.deeds.cuts) delete w.deeds.cuts[now]; w.changed(); }, i === up); }
      for (const [k, name] of KINDS) list(name, arms.filter((id) => T.weapons[id]!.sort === k)); list('盾', shields); for (const [k, name] of WEAR) list(name, clothes.filter((id) => T.clothes[id]!.slot === k)); list('挂件', charms);
    }

    if (head('道具')) {
      const q = line(); q.append(el('span', '点一下加一个，按住加十个。', 'color:#bbb'));
      const all = line(); for (const id of Object.keys(this.p.t.items)) if (!gear.slotOf(id) && id !== 'flask') {
        const e = el('button', `${this.item(id)}${d.bag[id] ? ' × ' + d.bag[id] : ''}`, BTN + (d.bag[id] ? ';background:#c98a2b;color:#111;border-color:#ffd27a' : '')); let hold = 0, long = false; const add = (n: number): void => { w.deeds.bag[id] = (w.deeds.bag[id] ?? 0) + n; w.changed(); this.play.hud.counted(); this.draw(); };
        e.addEventListener('pointerdown', () => { long = false; hold = window.setTimeout(() => { long = true; add(10); }, 500); }); for (const n of ['pointerup', 'pointerleave']) e.addEventListener(n, () => window.clearTimeout(hold)); e.addEventListener('click', () => { if (!long) add(1); }); all.append(e);
      }
    }

    if (head('传送')) {
      for (const k of w.known) if (k.rests.length) { const q = line(this.place('area-' + k.id)); for (const id of k.rests) act(q, this.lamp(id), () => void this.go(id)); }
      const q = line('大怪门口'); if (!this.lands) q.append(el('span', '正在取地图……', 'color:#bbb')); for (const a of this.lands ?? []) for (const r of a.rooms) act(q, this.place('foe-' + r.boss), () => void this.go(a.rests[0]?.id ?? '', a, r));
      const m = line('大怪重打'); for (const a of this.lands ?? []) for (const r of a.rooms) act(m, this.place('foe-' + r.boss), () => { this.again(a, r.id); void this.go(a.rests[0]?.id ?? '', a, r); });
      const o = line(); act(o, '打开全部的门', () => this.doors()); act(o, '全部怪复活', () => { const ids = new Set((this.lands ?? []).flatMap((a) => a.foes.filter((f) => f.once && !f.room).map((f) => f.id))); w.deeds.done = w.deeds.done.filter((id) => !ids.has(id)); (w as unknown as Land).leaveRoom(); (w as unknown as Land).raiseAll(); this.p.target = null; (w as unknown as Land).look(); this.said = '小怪都活过来了。大怪用“大怪重打”。'; });
      act(o, '掌灯的马上出现', () => { w.deeds.people.guide = w.deeds.people['guide-next'] = '1'; this.said = '她在每盏亮着的灯旁，走近就看得见。'; });
    }
    b.replaceChildren(...out); b.scrollTop = at;
  }

  // ───────── Going somewhere ─────────
  /** To a lamp, lit or not; from there, if a room is given, before its mist. */
  private async go(lamp: string, a?: Area, room?: Area['rooms'][number]): Promise<void> {
    const { p, w } = this, own = w as unknown as Land, area = w.known.find((q) => q.rests.includes(lamp)); if (this.busy) return;
    // Its area may have no lamp of its own: then the way leads over one that has.
    if (!area) { this.said = '这一片没有灯，去不了。'; this.draw(); return; }
    this.busy = true; this.shut(); if (!w.deeds.lit.includes(lamp)) w.deeds.lit.push(lamp); own.leaveRoom(); p.target = null; own.seat = '-'; w.hero.way = 'still'; w.hero.wayT = 0; w.hero.vx = w.hero.vz = w.hero.vy = 0;
    try { await p.travel(lamp); if (!this.gone && a && room) this.outside(room); } finally { this.busy = false; }
  }
  /** Outside the mist, two or three steps from it, looking in. */
  private outside(room: Area['rooms'][number]): void {
    const w = this.w, cx = room.p.reduce((n, c) => n + c[0], 0) / room.p.length, cz = room.p.reduce((n, c) => n + c[1], 0) / room.p.length;
    for (const far of [2.6, 2, 3.4, 1.6]) for (const m of room.mist) {
      const x = (m.a[0] + m.b[0]) / 2, z = (m.a[1] + m.b[1]) / 2, l = Math.hypot(m.b[0] - m.a[0], m.b[1] - m.a[1]) || 1; let nx = -(m.b[1] - m.a[1]) / l, nz = (m.b[0] - m.a[0]) / l; if ((cx - x) * nx + (cz - z) * nz > 0) { nx = -nx; nz = -nz; }
      const at: Spot = { x: x + nx * far, y: m.y0, z: z + nz * far }, y = w.ground.floorAt(at.x, at.z, m.y0 + 0.4); if (y === null || Math.abs(y - m.y0) > 2.5 || w.ground.blocked(at.x, at.z, y, 0.4)) continue;
      w.walk.put(w.hero, at.x, y, at.z, (Math.atan2(-nx, -nz) * 180) / Math.PI); (w as unknown as Land).look(); this.play.eye.behind(w.hero, 0); this.play.save(); return;
    }
    this.said = '门口没有站得住的地方，停在灯旁。';
  }
  private again(a: Area, room: string): void {
    const w = this.w, off = new Set([...a.foes.filter((f) => f.room === room).map((f) => f.id), ...[1, 2].map((n) => (w as unknown as Land).through(a, n)), ...(a.ropes ?? []).map((r) => r.id)]); w.deeds.done = w.deeds.done.filter((id) => !off.has(id));
  }
  private doors(): void {
    const w = this.w; if (!this.lands) { this.said = '地图还没取完，等一下再按。'; return; }
    for (const a of this.lands) for (const id of [...a.doors.map((q) => q.id), ...a.links.filter((l) => l.first).map((l) => l.id)]) { if (!w.did(id)) w.deeds.done.push(id); w.ground.open(id); } this.said = '门都开了，升降台和梯子也能用了。';
  }

  // ───────── Which save ─────────
  /** What was tried out stays in the other save; the real journey is opened again as it was left. */
  private back(): void { const { ctx } = this.p; this.play.save(); on = false; ctx.save.set(ON, false); for (const k of Object.keys(cheat) as Cheat[]) cheat[k] = false; show = false; sign(); this.leave(); }
  private before(): void { const { ctx } = this.p, was = ctx.save.get<Deeds | null>(BEFORE, null); if (!was) return; ctx.save.set(BEFORE, this.w.keep()); ctx.save.set('deeds', was); this.leave(); }
  /** The scene begins anew and reads the save that counts now. Nothing may write into it before. */
  private leave(): void { this.play.save = () => undefined; this.busy = true; this.shut(); this.p.ctx.platform.mayLeave(false); this.p.ctx.goto('title'); }
}

export const debug: Probing = { watch: weigh, save: saves, on: (hold) => new Debug(hold) };
