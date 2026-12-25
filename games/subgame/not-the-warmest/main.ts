// Not the Warmest Thing: a hotel in the snow, a boiler to mend, and something that walks to whatever is warmest.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { PICTURES, behind, pic } from './art';
import { Cellar, Ending, head, morning, nameOf, nightOf, open, partsAt, type Going } from './cellar';
import { House, replay } from './house';
import { INK, PAL } from './look';
import { EMPTY } from './rules';
import { SOUNDS } from './sounds';
import { Page, dress, langOf, say, store, write, type Line } from './ui';
import { T } from './words';

let page: Page | null = null, sheet: Page | null = null, corner: Page | null = null, cellar: Cellar | null = null, house: House | null = null, ending: Ending | null = null, now: Going | null = null, held = 0, age = 0, flakes: { a: ReturnType<Ctx['world']['spawn']>; v: number }[] = [], walker: ReturnType<Ctx['world']['spawn']> | null = null;

function how(ctx: Ctx, back: () => void): Page {
  const p = new Page(ctx, 220), lang = langOf(ctx), d = ctx.input.device; p.shade(0.7); p.panel(0, 6, 1120, 680); p.text(0, 298, say(T.how, lang), 42, PAL.warm, head(lang)); let y = 254;
  ([[T.r1, 'frost.0', 0.62], [T.r2, 'stove.1', 0.52], [T.r3, 'frost.3', 0.62], [T.r4, 'frost.4', 0.62], [T.r5, 'man.0.4', 0.66]] as [Line, string, number][]).forEach(([l, im, z]) => { const a = p.text(50, 0, say(l, lang), 27, INK, { align: 'left', wrap: 880 }), h = Math.max(a.height, 80); a.y = y - h / 2; p.image(-478, a.y, pic(ctx, im), z); y -= h + 8; });
  p.text(0, y - 14, say(d === 'touch' ? T.keysT : d === 'pad' ? T.keysP : T.keysK, lang), 24, PAL.low, { room: 1060 }); p.button(0, -282, 280, 70, say(T.back, lang), back, 'main', 30); p.back = back; return p;
}
function pause(ctx: Ctx): void {
  if (sheet) return; const lang = langOf(ctx), p = (sheet = new Page(ctx, 200)), go = (): void => { p.kill(); sheet = null; ctx.platform.mayLeave(false); }; ctx.platform.mayLeave(true); p.shade(); p.panel(0, 0, 580, 540); p.text(0, 206, say(T.paused, lang), 42, PAL.warm, { ...head(lang), room: 520 });
  p.button(0, 112, 420, 86, say(T.resumeP, lang), go, 'main', 34); p.button(0, 10, 420, 78, say(T.restart, lang), () => { const k = open(ctx); k.open = null; store(ctx, k); ctx.goto('night', now); }, 'side', 28); p.button(0, -86, 420, 78, say(T.how, lang), () => { p.kill(); sheet = how(ctx, () => { sheet?.kill(); sheet = null; pause(ctx); }); }, 'side', 29); p.button(0, -182, 420, 78, say(T.leave, lang), () => ctx.goto('cellar'), 'side', 28); p.back = go; p.point();
}
const shut = (): void => { sheet?.kill(); page?.kill(); corner?.kill(); sheet = page = corner = null; };
function snow(ctx: Ctx, n: number, layer: number): void { const f = ctx.screen.full; flakes = Array.from({ length: n }, () => { const a = ctx.world.spawn({ x: (ctx.random.next() - 0.5) * f.width, y: (ctx.random.next() - 0.5) * f.height, image: pic(ctx, 'flake'), layer }); const z = 0.35 + ctx.random.next() * 0.9; a.scaleX = a.scaleY = z; a.alpha = 0.3 + z * 0.45; return { a, v: 34 + z * 60 }; }); }
function fall(ctx: Ctx, dt: number): void { const f = ctx.screen.full; for (const q of flakes) { q.a.y -= q.v * dt; q.a.x += Math.sin(age + q.v) * 14 * dt - 9 * dt; if (q.a.y < -f.height / 2 - 10) { q.a.y = f.height / 2 + 10; q.a.x = (ctx.random.next() - 0.5) * f.width; } } }

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: PICTURES, sounds: SOUNDS, fonts: { title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text.ttf' } } },
  // In this order a gamepad has them on A, X, B, Y, RB, LB, RT, LT.
  actions: { move: { kind: 'stick', label: 'Walk', keys: 'arrows' }, ok: { kind: 'button', label: 'Search', keys: ['Space', 'Enter', 'NumpadEnter'] }, feed: { kind: 'button', label: 'Log', keys: ['KeyF'] }, back: { kind: 'button', label: 'Candle', keys: ['KeyC', 'Backspace'] }, kettle: { kind: 'button', label: 'Kettle', keys: ['KeyV'] }, wait: { kind: 'button', label: 'Wait', keys: ['KeyX', 'Period'] }, look: { kind: 'button', label: 'Its way', keys: ['Tab'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] }, restart: { kind: 'button', label: 'Again', keys: ['KeyR'] } },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx) {
        dress(ctx); age = 0; ctx.audio.loop('wind', { volume: 0.5 }); behind(ctx, 'outside'); const lang = langOf(ctx), k = open(ctx), p = (page = new Page(ctx, 60).awake()); const h = ctx.world.spawn({ x: 0, y: -92, image: pic(ctx, 'hotel'), layer: 2 }); h.scaleX = h.scaleY = 1.12; for (const [x, y] of [[-161, 25]]) { const g = ctx.world.spawn({ x, y: y - 88 + 28, image: pic(ctx, 'glow'), layer: 4 }); g.scaleX = g.scaleY = 0.5; const w = ctx.world.spawn({ x: -161, y: -63, layer: 3, shape: { kind: 'rect', width: 29, height: 45, color: '#ffc25a' } }); void w; } walker = ctx.world.spawn({ x: -520, y: -258, image: pic(ctx, 'frost.0'), layer: 6 }); walker.scaleX = walker.scaleY = 1.15; snow(ctx, 90, 8);
        p.text(0, 270, say(T.title, lang), lang === 0 ? 84 : lang === 1 ? 74 : 104, PAL.pale, { font: 'title', room: 1180, outline: { color: '#070b13', width: 12 } }); p.panel(0, 186, 860, 54, 'note', 1); p.text(0, 186, say(T.under, lang), 27, PAL.pale, { room: 820 });
        p.button(0, -218, 440, 100, say(k.begun ? T.go : T.start, lang), () => { const first = !k.begun; k.begun = true; store(ctx, k); if (first) ctx.goto('night', { mode: 'night', no: 0 }); else ctx.goto('cellar'); }, 'main', 40); p.button(0, -318, 300, 66, say(T.how, lang), () => { sheet = how(ctx, () => { sheet?.kill(); sheet = null; }); }, 'side', 28); p.point();
      },
      update(ctx, dt) { age += dt; fall(ctx, dt); if (walker) { const q = 1 + (Math.floor(age * 3) % 2); walker.x += dt * 26; if (walker.x > 760) walker.x = -760; if (walker.state.q !== q) { walker.state.q = q; walker.setImage(pic(ctx, `frost.${q}`)); } } if (sheet) sheet.update(dt); else page?.update(dt); }, leave() { shut(); flakes = []; walker = null; },
    },
    cellar: { controls: 'none', enter(ctx) { dress(ctx); const k = open(ctx); ctx.audio.loop(k.ended ? 'fire' : 'wind', { volume: k.ended ? 0.4 : 0.22 }); cellar = new Cellar(ctx, (g) => { if (g === 'title') ctx.goto('title'); else if (g === 'resume') ctx.goto('night', { ...open(ctx).open!, resume: true }); else ctx.goto('night', g); }); }, update(_c, dt) { cellar?.update(dt); }, leave() { cellar?.kill(); cellar = null; } },
    night: {
      controls: 'none',
      enter(ctx, data) {
        dress(ctx); held = -1; age = 0; const g = (now = (data ?? { mode: 'night', no: 0 }) as Going & { resume?: boolean }), k = open(ctx), back = 'resume' in g && g.resume && k.open ? k.open : null, kit = back ? { ...EMPTY, ...back.kit } : k.kit, n = nightOf(g, kit); now = { mode: g.mode, no: g.no }; if (back) replay(n, back.acts); ctx.platform.event('level_start', { night: g.no + 1, mode: g.mode }); const at = now;
        const h = (house = new House(ctx, { night: n, no: g.mode === 'week' ? 5 : g.no, name: nameOf(g), seen: k.seen, way: k.way, first: g.mode === 'night' && g.no === 0 && k.night === 0, parts: partsAt(g) }, (acts) => { const s = open(ctx); s.open = { ...at, kit: { ...kit }, acts }; s.seen = k.seen; store(ctx, s); }, (m) => { corner?.kill(); corner = null; const s = open(ctx); s.way = k.way; store(ctx, s); page = morning(ctx, at, m, (w) => { const on = (): void => { if (w === 'again') ctx.goto('night', at); else ctx.goto(w); }; if (k.runs % 4 === 3 && w === 'cellar') void ctx.platform.ads.break().then(on); else on(); }); })); if (back) h.acts = back.acts.slice(); snow(ctx, 40, 0.7);
        corner = new Page(ctx, 90).awake(); corner.button(600, 326, 72, 58, 'II', () => { if (!page) pause(ctx); }, 'side', 26); if (h.acts.length === 0) { const t = write(ctx, 0, 60, say(nameOf(g), langOf(ctx)), 64, PAL.warm, 80, { ...head(langOf(ctx)), outline: { color: '#070b13', width: 14 }, room: 1100 }); ctx.time.after(1.1, () => { if (t.alive) void t.tween({ alpha: 0 }, 0.5).then(() => t.alive && t.kill()); }); }
      },
      update(ctx, dt) { age += dt; fall(ctx, dt); if (sheet) { sheet.update(dt); return; } if (page) { house?.update(dt); page.update(dt); return; } if (ctx.input.pressed('pause')) { pause(ctx); return; } held = ctx.input.down('restart') ? Math.max(0, held) + dt : 0; if (held > 0.6) { const k = open(ctx); k.open = null; store(ctx, k); ctx.goto('night', now); return; } house?.update(dt); }, leave() { shut(); house?.kill(); house = null; flakes = []; },
    },
    end: { controls: 'none', enter(ctx) { dress(ctx); ctx.audio.loop('fire', { volume: 0.5 }); ctx.platform.event('game_over', { ended: 1 }); ending = new Ending(ctx, () => ctx.goto('cellar')); }, update(_c, dt) { ending?.update(dt); }, leave() { ending?.kill(); ending = null; } },
  },
});
