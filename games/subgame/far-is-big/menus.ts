// The title, the house with the twenty doors, a door from near, Aunt Ma's shop, and the evening at the end.
import type { Ctx } from '../../../engine/api/core';
import { Art, C, floorOf } from './art';
import { Heap, L, Scene } from './common';
import { ROOMS, TAIL_AFTER, TAIL_PRICE, TAILS, TOOLS } from './rooms';
import { MORE, SORTS, type Tool } from './rules';
import { hear } from './sounds';
import { easeBack, easeOut } from './stage';
import { ENDING, KIND_NAMES, MA, ROOM_NAMES, TAIL_WORDS, TOOL_WORDS } from './words';

export function title(ctx: Ctx): void {
  const s = new Scene(ctx, 'hall'), { art, kept } = s; s.pic(art.get('night'), 0, 0, L.sky, { width: 1280, height: 720 }); const me = s.pic(art.get('hero-0'), -500, -196, 20, { width: 192, height: 208 }), sling = s.pic(art.get('sling'), -424, -186, 21, { width: 78, height: 72 }); sling.angle = 28;
  // A shot leaves his hand as a grain and is a pot when it passes the moon.
  const ball = s.pic(art.get('shot-0'), 0, 0, 22), names = ['shot-0', 'shot-1', 'shot-2', 'shot-3', 'shot-4'], num = s.pic(art.num(1, 'y'), 0, 0, 23, Art.numSize(1, 1.2)); let last = 0; s.each((dt) => { const t = ctx.time.now % 4.6, k = t / 3.2, on = k < 1; ball.visible = num.visible = on; me.scaleX = 1; if (!on) return; const n = Math.max(1, Math.floor(k * 27)), i = Math.min(4, Math.floor(k * 5.4)); ball.setImage(art.get(names[i])); ball.x = -420 + k * 960; ball.y = -170 + k * 470 - k * k * 190; ball.scaleX = ball.scaleY = [1.3, 1.6, 1.7, 1.7, 2.1][i] * (0.85 + (k * 5.4 % 1) * 0.3); ball.angle -= dt * 200; if (n !== last) { last = n; num.setImage(art.num(n, 'y')); num.scaleX = Art.numSize(n).width / Art.numSize(1).width; } num.x = ball.x; num.y = ball.y + 40 + k * 90; });
  const name = s.word('title'), size = s.lang === 'en' ? 150 : Math.min(140, 1000 / name.length); s.sign(-90, 250, name, size, C.straw, L.hud, { line: C.ink, width: 18 }); s.tag(-210, 92, s.word('sub'), 28, L.hud, 'dark', 760);
  const been = kept.done.length > 0; s.button({ x: 0, y: -254, w: 380, h: 112, label: s.word('play'), size: 46, kind: 'main', layer: L.hud, tag: 'start', go: () => ctx.goto(been ? 'door' : 'room') }); if (been) s.button({ x: 380, y: -258, w: 300, h: 92, label: s.word('doors'), size: 30, layer: L.hud, tag: 'doors', go: () => ctx.goto('doors') });
  s.lead('start'); s.warm(['room-0-0', 'shot-1', 'shot-2', 'shot-3', 'shot-4', 'rice-0', 'rice-1', 'rice-2']);
}

function purse(s: Scene, x: number, y: number): () => void { const { art, kept } = s; s.plate('dark', x, y, 150, 76, L.hud); s.pic(art.get('grain'), x - 44, y + 2, L.hud + 1); const a = s.pic(art.num(1, 'y'), x + 22, y + 2, L.hud + 1, Art.numSize(1, 1.1)), set = (): void => { a.setImage(art.num(kept.rice, 'y')); a.scaleX = Art.numSize(kept.rice).width / Art.numSize(1).width; }; set(); return set; }
function back(s: Scene, to: string): void { const go = (): void => s.ctx.goto(to); s.button({ x: -576, y: 302, w: 96, h: 84, icon: s.art.get('left'), iconSize: 46, layer: L.hud, tag: 'back', go: go }); s.onBack = go; }

/** Where a door stands in the cut-open house: five on a floor, the first floor at the bottom. */
const doorAt = (i: number): [x: number, y: number] => [-440 + (i % 5) * 220, 360 - (34 + (3 - Math.floor(i / 5)) * 36 + 33) * 4 + 64];
export function doors(ctx: Ctx): void {
  const s = new Scene(ctx, 'hall'), { art, kept } = s, list = kept.heavy ? kept.done2 : kept.done, open = Math.min(19, list.filter(Boolean).length); s.pic(art.get('house'), 0, 0, L.sky, { width: 1280, height: 720 }); back(s, 'title'); if (kept.done.length > 3) { const shop = TOOLS.some((t) => kept.done.length >= t.after && !kept.own.includes(t.id) && kept.rice >= t.price); s.button({ x: 540, y: 302, w: 176, h: 84, label: s.word('shop'), size: 28, layer: L.hud, kind: shop ? 'main' : 'button', tag: 'shop', go: () => ctx.goto('shop') }); }
  if (kept.done.filter(Boolean).length >= 20) s.button({ x: 0, y: 262, w: 330, h: 70, label: s.word(kept.heavy ? 'light' : 'heavy'), size: 28, kind: kept.heavy ? 'button' : 'red', color: kept.heavy ? undefined : C.cream, layer: L.hud, tag: 'heavy', go: () => { kept.heavy = !kept.heavy; kept.at = Math.min(19, (kept.heavy ? kept.done2 : kept.done).filter(Boolean).length); s.save(); ctx.goto('doors'); } });
  for (let i = 0; i < 20; i++) {
    const [x, y] = doorAt(i), b = list[i], can = i <= open, a = s.pic(art.get(b?.stamp ? 'door-stamp' : can ? 'door-open' : 'door-shut'), x, y, L.ground, { width: 100, height: 128 }), n = s.pic(art.num(i + 1, can ? 'c' : 'd'), x, y + 24, L.ground + 1, Art.numSize(i + 1, 1.1)); if (!can) n.alpha = 0.8;
    if (b) { s.pic(art.num(b.biggest, 'y'), x + 84, y + 6, L.ground + 1, Art.numSize(b.biggest, 0.9)); s.pic(art.get('shot-' + (b.biggest >= 22 ? 4 : b.biggest >= 15 ? 3 : b.biggest >= 8 ? 2 : 1)), x + 84, y + 44, L.ground + 1, { width: 38, height: 38 }); s.pic(art.num(b.most), x + 84, y - 44, L.ground + 1, Art.numSize(b.most, 0.8)); }
    if (i === open && !b) { const g = s.box(x, y, 118, 144, C.straw, L.ground - 1); s.each(() => { g.alpha = 0.55 + 0.35 * Math.sin(ctx.time.now * 2.4); }); }
    s.spot({ x: x, y: y, w: 150, h: 134, layer: L.ground, tag: 'door' + i, alive: () => a.alive, big: (k) => { a.scaleX = a.scaleY = 1 + 0.06 * k; }, go: () => { if (!can) { hear(ctx, 'nope', { volume: 0.5 }); return; } hear(ctx, 'tap'); kept.at = i; s.save(); ctx.goto('door'); } });
  }
  s.lead('door' + (kept.at <= open ? kept.at : open));
}

/** One door: who comes, what one takes along, the best so far. */
export function door(ctx: Ctx): void {
  const s = new Scene(ctx, 'hall'), { art, kept } = s, n = kept.at, o = ROOMS[n], best = kept.best(n), picks = new Heap(); s.pic(art.get(`room-${floorOf(n)}-${n % 2}`), 0, 0, L.sky, { width: 1280, height: 720 }); s.box(0, 0, 1700, 1300, '#071214', L.sky + 1).alpha = 0.45; back(s, 'doors');
  s.sign(0, 296, `${n + 1}  ${s.line(ROOM_NAMES[n])}`, 62, C.straw, L.hud, { line: C.ink, width: 10 }); if (kept.heavy) s.tag(0, 226, s.word('heavyIs'), 28, L.hud, 'red', 800);
  // Who comes, large, with its weight and how many.
  const w = Math.min(230, 1000 / o.waves.length), high = 74; s.plate('dark', 0, high, Math.max(560, o.waves.length * w + 60), 232, L.hud - 3); o.waves.forEach(([kind, count], i) => { const x = (i - (o.waves.length - 1) / 2) * w, z = Art.size(kind + '-0', kind === 'gourd' ? 0.8 : 1.15), a = s.pic(art.get(kind + '-0'), x - 30, high + 22, L.hud, z), num = SORTS[kind].weight + (kept.heavy ? MORE : 0); let t = i * 0.4; s.each((dt) => { t += dt; a.setImage(art.get(`${kind}-${1 + Math.floor(t * 3) % 2}`)); }); s.pic(art.num(num, 'c'), x + 58, high + 50, L.hud, Art.numSize(num, 1.2)); s.text(x + 58, high + 2, '×' + count, 30, C.dim, L.hud); s.text(x, high - 84, s.line(KIND_NAMES[kind]), 26, C.cream, L.hud); });
  s.plate('board', 0, -86, 760, 64, L.hud - 1); s.text(0, -84, best ? `${s.word('big', best.biggest)}   ${s.word('most', best.most)}` : s.word('stampAt', o.line), 27, C.cream, L.hud); if (best?.stamp) s.pic(art.get('stamp'), 340, -84, L.hud + 1, { width: 84, height: 84 }); else if (best) s.pic(art.num(o.line, 'd'), 340, -84, L.hud + 1, Art.numSize(o.line));
  // Two tools at most: a third takes the place of the one chosen first.
  const own = TOOLS.filter((t) => kept.own.includes(t.id)).map((t) => t.id); const toggle = (t: Tool): void => { const i = kept.pick.indexOf(t); if (i >= 0) kept.pick.splice(i, 1); else { kept.pick.push(t); if (kept.pick.length > 2) kept.pick.shift(); } s.save(); draw(); s.at = null; s.lead('t-' + t); }, draw = (): void => { picks.clear(); own.forEach((t, i) => { const x = -560 + 86 + i * 128, on = kept.pick.includes(t); picks.add(s.button({ x: x, y: -262, w: 116, h: 104, icon: art.get('tool-' + t), iconSize: 80, kind: on ? 'main' : 'none', layer: L.hud, tag: 't-' + t, go: () => toggle(t), focus: () => tell(t) })); if (on) picks.add(s.pic(art.get('tick'), x + 40, -222, L.hud + 3)); }); };
  const tip = new Heap(), tell = (t: Tool): void => { tip.clear(); const v = TOOL_WORDS[t]; for (const a of s.tag(0, -160, `${s.line(v.name)}: ${s.line(v.text)}`, 26, L.tip, 'paper', 1100)) tip.add(a); };
  if (own.length) { draw(); s.text(-560 + 28, -186, s.word('two'), 26, C.cream, L.hud, { align: 'left', line: C.ink, width: 6 }); }
  s.button({ x: own.length ? 330 : 0, y: -262, w: 400, h: 116, label: s.word('goIn'), size: 46, kind: 'main', layer: L.hud, tag: 'start', go: () => ctx.goto('room') }); s.lead('start'); s.warm([...o.waves.flatMap((v) => [v[0] + '-1', v[0] + '-2']), 'hero-1', 'hero-2']);
}

export function shop(ctx: Ctx): void {
  const s = new Scene(ctx, 'hall'), { art, kept } = s, done = kept.done.length, talk = new Heap(), cards = new Heap(); s.pic(art.get('room-1-1'), 0, 0, L.sky, { width: 1280, height: 720 }); s.box(0, 0, 1700, 1300, '#1a0a12', L.sky + 1).alpha = 0.35; back(s, 'doors'); const paid = purse(s, 540, 302); s.sign(0, 300, s.word('shop'), 58, C.straw, L.hud, { line: C.ink, width: 10 });
  const ma = s.pic(art.get('ma-0'), -470, 60, 10, { width: 236, height: 286 }), speak = (t: string, glad = false): void => { talk.clear(); ma.setImage(art.get(glad ? 'ma-1' : 'ma-0')); for (const a of s.tag(110, 206, t, 29, L.hud, 'paper', 860)) talk.add(a); }; speak(s.line(MA[done % MA.length]));
  s.box(0, -132, 1290, 26, '#c98f56', 12); s.box(0, -252, 1290, 216, '#94603a', 12); for (let i = -9; i < 10; i++) s.box(i * 70, -252, 4, 216, '#7a4c2c', 13);
  let chosen = ''; const tools = TOOLS.filter((t) => done >= t.after), tails = TAILS.filter((_, i) => done >= TAIL_AFTER + i); if (!tools.length) speak(s.word('none'));
  const draw = (lead?: string): void => {
    cards.clear(); tools.forEach((t, i) => card(-250 + i * 200, 24, 180, 190, 'tool-' + t.id, 120, t.price, kept.own.includes(t.id), false, 'buy-' + t.id, `${s.line(TOOL_WORDS[t.id].name)}: ${s.line(TOOL_WORDS[t.id].text)}`, () => { kept.own.push(t.id); if (kept.pick.length < 2) kept.pick.push(t.id); }, () => undefined));
    tails.forEach((t, i) => card(-540 + i * 158, -240, 146, 170, 'tail-' + t, 92, TAIL_PRICE, kept.tails.includes(t), kept.tail === t, 'tail-' + t, s.line(TAIL_WORDS[t]), () => { kept.tails.push(t); kept.tail = t; }, () => { kept.tail = kept.tail === t ? '' : t; })); s.lead(lead ?? (tools.length ? 'buy-' + (tools.find((t) => !kept.own.includes(t.id)) ?? tools[tools.length - 1]).id : 'back'));
  };
  const card = (x: number, y: number, w: number, h: number, pic: string, k: number, price: number, own: boolean, on: boolean, tag: string, text: string, take: () => void, use: () => void): void => {
    cards.add(s.button({ x: x, y: y, w: w, h: h, kind: chosen === tag ? 'main' : own ? 'none' : 'button', layer: 20, tag: tag, go: () => { if (own) { use(); s.save(); speak(text); draw(tag); return; } if (chosen !== tag) { chosen = tag; speak(text); draw(tag); return; } if (kept.rice < price) { hear(ctx, 'nope', { volume: 0.5 }); speak(s.word('few')); return; } kept.rice -= price; take(); chosen = ''; s.save(); paid(); hear(ctx, 'buy', { volume: 0.6 }); speak(text, true); draw(tag); } }));
    const z = Art.size(pic); cards.add(s.pic(art.get(pic), x, y + h * 0.13, 22, { width: k, height: k * z.height / z.width })); if (own) cards.add(s.text(x, y - h * 0.34, s.word(on ? 'on' : 'have'), 24, on ? C.straw : C.dim, 22)); else { cards.add(s.pic(art.get('grain'), x - 24, y - h * 0.33, 22, { width: 30, height: 39 })); cards.add(s.pic(art.num(price, 'c'), x + 18, y - h * 0.33, 22, Art.numSize(price, 0.9))); }
  };
  draw(); s.button({ x: 516, y: -240, w: 206, h: 110, label: s.word('next'), size: 30, kind: 'main', layer: 24, tag: 'go', go: () => ctx.goto('door') });
}

/** Twenty bowls, and one last throw across the whole room. */
export async function end(ctx: Ctx): Promise<void> {
  const s = new Scene(ctx, 'hall'), { art, kept } = s; s.pic(art.get('room-0-1'), 0, 0, L.sky, { width: 1280, height: 720 }); const ma = s.pic(art.get('ma-0'), 400, 40, 30, { width: 196, height: 238 }), me = s.pic(art.get('hero-0'), 190, -4, 30, { width: 144, height: 156 }); me.scaleX = 1;
  for (let i = 0; i < 20; i++) { const b = s.pic(art.get('bowl-3'), -450 + (i % 10) * 100, i < 10 ? -170 : -264, 40 + Math.floor(i / 10), { width: 96, height: 77 }); b.scaleX = b.scaleY = 0; void s.run(0.25, (k) => { b.scaleX = b.scaleY = easeBack(k); }, 0.4 + i * 0.09).then(() => { if (i % 4 === 0) hear(ctx, 'pop' + (1 + i / 4 % 4), { volume: 0.3 }); }); }
  s.sign(0, 290, s.word('end'), 66, C.straw, L.hud, { line: C.ink, width: 11 }); await s.wait(2.6);
  const speak = async (i: number): Promise<void> => { const h = new Heap(), v = ENDING[i], who = v.who === 'ma' ? ma : me; for (const a of s.tag(Math.max(-250, Math.min(250, who.x)), 200, s.line(v.line), 31, L.tip, 'paper', 760)) h.add(a); await new Promise<void>((go) => { let t = 0; const press = { go: false }; const spot = s.spot({ x: 0, y: 0, w: 1400, h: 900, layer: L.tip, tag: 'talk', alive: () => !press.go, go: () => { if (t > 0.5) { press.go = true; go(); } } }); s.each((dt) => { t += dt; }, () => !press.go); void spot; }); h.clear(); };
  await speak(0); await speak(1); let step = 0; me.scaleX = 1; const x0 = me.x; await s.run(2.4, (k) => { me.x = x0 - 690 * k; const f = 1 + Math.floor(k * 14) % 2; if (f !== step) { step = f; me.setImage(art.get('hero-' + f)); hear(ctx, 'step' + f, { volume: 0.2 }); } }); me.setImage(art.get('hero-0')); await s.wait(0.5);
  const corn = s.pic(art.get('corn'), me.x, me.y, 60), num = s.pic(art.num(1, 'y'), 0, 0, 61, Art.numSize(1, 1.2)); hear(ctx, 'shot1', { volume: 0.5 }); let last = 1; await s.run(1.9, (k) => { corn.x = me.x + 40 + (ma.x - me.x - 50) * k; corn.y = me.y + 20 + Math.sin(k * Math.PI) * 190 + 30 * k; corn.angle = -500 * k; corn.scaleX = corn.scaleY = 1 + 0.6 * k; const n = Math.max(1, Math.floor(k * 11)); if (n !== last) { last = n; num.setImage(art.num(n, 'y')); num.scaleX = Art.numSize(n).width / Art.numSize(1).width; } num.x = corn.x; num.y = corn.y + 52; });
  corn.kill(); num.kill(); ma.setImage(art.get('ma-1')); hear(ctx, 'won', { volume: 0.6 }); void s.run(0.3, (k) => { ma.scaleY = 1 + 0.05 * Math.sin(k * Math.PI); }); await speak(2); kept.at = 0; s.save();
  const t = s.tag(0, 190, s.word('after'), 30, L.hud, 'dark', 900); for (const a of t) { a.alpha = 0; } void s.run(0.4, (k) => { for (const a of t) a.alpha = easeOut(k); }); s.button({ x: 0, y: 84, w: 380, h: 100, label: s.word('doors'), size: 36, kind: 'main', layer: L.tip, tag: 'doors', go: () => ctx.goto('doors') }); s.lead('doors');
}
