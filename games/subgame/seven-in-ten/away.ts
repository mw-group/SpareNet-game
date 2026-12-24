// A village without a book: twenty evenings of watching and noting, seven evenings of boards, and one question at the end.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CREAM, INK, ROSE, STRAW } from './art';
import { Sheet, Stage } from './kit';
import { village } from './rules';
import { hear } from './sounds';
import { awayOf, have, noted, purse, type Away, type Tally } from './state';
import { bar, into, L, Street } from './village';
import { OMEN, say, VILLAGE, W } from './words';

const NIGHTS = 20, LOOKS = 3;
const half = (v: number | null): string => (v === null ? '–' : String(v));

export function awayScene(ctx: Ctx): void {
  const s = new Stage(ctx), t = (key: string, ...v: (string | number)[]): string => say(W[key], s.lang, ...v), a = awayOf(ctx), v = village(a.seed), name = say(VILLAGE[a.seed % VILLAGE.length], s.lang);
  if (a.night >= NIGHTS && a.day < 7) { ctx.goto('play', { away: true }); return; }
  ctx.audio.music('evening', { volume: 0.3, fade: 1 });
  const street = new Street(s, a.seed % 5, null, false);
  bar(s, name, purse(ctx), () => ctx.goto('title'), 'back');
  const save = (): void => ctx.save.set('away', a);

  if (!have(ctx).includes('notes')) {
    s.plate('say', 0, -120, 660, 240, L.low);
    s.text(0, -60, t('awayHead'), 36, ROSE, L.text, { width: 600, max: 1 });
    s.text(0, -146, t('notesText'), 30, INK, L.text, { width: 600, max: 3 });
    s.button(0, -360, 460, 104, t('shop'), L.low, 'shop', () => ctx.goto('shop'), { look: 'primary', icon: 'bag', size: 36, first: true });
    return;
  }
  if (a.day >= 7) { finish(s, a, street); return; }

  // ───────── Watching ─────────

  let picked: number[] = [], low = new Sheet(), busy = false;
  const line = (o: number): string => { const n = a.tally[o] ?? [0, 0, 0, 0]; return `${n[1]}/${n[0]}`; }, dry = (o: number): string => { const n = a.tally[o] ?? [0, 0, 0, 0]; return `${n[3]}/${n[2]}`; };
  const draw = (seen: Record<number, boolean> | null, rain: boolean | null): void => {
    low.kill();
    low = into(s, new Sheet(), () => {
      s.plate('say', 0, -8, 704, 86, L.low);
      s.text(0, -8, rain === null ? (a.night === 0 && !picked.length ? t('awayText') : t('awayPick', a.night + 1)) : t(rain ? 'awayRain' : 'awayDry'), 28, INK, L.text, { width: 670, max: a.night === 0 ? 3 : 2 });
      s.pic('drop', 136, -76, L.low + 1); s.pic('sun', 272, -76, L.low + 1);
      v.omens.forEach((o, i) => {
        const y = -140 - i * 86, on = picked.includes(o), face = s.plate(on ? 'seen' : 'card', 0, y, 704, 80, L.low), ink = on ? INK : CREAM;
        s.box(-300, y, 70, 70, '#8f78b0', L.low + 1); s.pic((seen && on && !seen[o] ? 'un' : 'om') + o, -300, y, L.text, 0.68);
        s.text(-250, y, say(OMEN[o], s.lang), 29, ink, L.text, { width: 250, align: 'left', max: 1 });
        if (seen && on) s.text(40, y, t(seen[o] ? 'seen' : 'unseen'), 24, ROSE, L.text, { width: 120, max: 1 }); else if (on) s.pic('tick', 40, y, L.text);
        s.print(150, y, line(o), 32, ink, L.text, 110); s.print(284, y, dry(o), 32, ink, L.text, 110);
        if (!seen) s.press([face], 704, 80, 'look-' + i, () => { if (on) picked = picked.filter((x) => x !== o); else if (picked.length < LOOKS) picked.push(o); else { hear(ctx, 'nope', { volume: 0.4 }); return; } hear(ctx, 'tap', { volume: 0.4 }); draw(null, null); }, { quiet: true, first: i === 0 });
      });
      if (!seen && picked.length === LOOKS) s.button(0, -592, 460, 80, t('awayWatch'), L.low, 'watch', () => { void watch(); }, { look: 'primary', size: 34, first: true });
    });
  };
  const watch = async (): Promise<void> => {
    if (busy) return;
    busy = true;
    const r = (): number => ctx.random.next(), rain = r() * 10 < v.base, seen: Record<number, boolean> = {};
    for (const o of picked) seen[o] = r() * 10 < (rain ? v.table[o].rain : v.table[o].dry);
    street.show(picked, picked.map((o) => seen[o]));
    draw(seen, null);
    for (const o of picked) { const n = a.tally[o] ?? [0, 0, 0, 0] as Tally; if (rain) { n[0]++; if (seen[o]) n[1]++; } else { n[2]++; if (seen[o]) n[3]++; } a.tally[o] = n; }
    a.night++; if (rain) a.rain++;
    save();
    await s.run(0.9, () => undefined);
    await street.night(0.75, 0.25);
    street.rain(rain); hear(ctx, rain ? 'drip1' : 'bird', { volume: 0.5 });
    await street.night(0, 0.3);
    draw(seen, rain); hear(ctx, 'page', { volume: 0.4 });
    await s.run(1.1, () => undefined);
    street.rain(false); street.show([], []);
    busy = false;
    if (a.night >= NIGHTS) ctx.goto('play', { away: true }); else draw(null, null);
  };
  draw(null, null);
}

/** The end of a village: what was noted, what is true, and which omen means nothing. */
function finish(s: Stage, a: Away, street: Street): void {
  const { ctx } = s, t = (key: string, ...v: (string | number)[]): string => say(W[key], s.lang, ...v), v = village(a.seed), blank = v.omens.find((o) => v.table[o].rain === v.table[o].dry)!;
  let low = new Sheet(), top: Actor | null = null;
  void street; void top; top = null;
  const draw = (answer: number | null): void => {
    low.kill();
    low = into(s, new Sheet(), () => {
      s.plate('say', 0, 6, 704, 122, L.low);
      s.text(0, 6, answer === null ? t('awayAsk') : t(answer === blank ? 'awayRight' : 'awayWrong'), 28, INK, L.text, { width: 664, max: 3 });
      s.pic('drop', 136, -80, L.low + 1); s.pic('sun', 272, -80, L.low + 1);
      v.omens.forEach((o, i) => {
        const y = -148 - i * 88, on = answer !== null && o === blank, face = s.plate(on ? 'seen' : 'card', 0, y, 704, 82, L.low), ink = on ? INK : CREAM, n = noted(a, o);
        s.box(-300, y, 70, 70, '#8f78b0', L.low + 1); s.pic('om' + o, -300, y, L.text, 0.68);
        s.text(-250, y, say(OMEN[o], s.lang), 29, ink, L.text, { width: 280, align: 'left', max: 1 });
        s.print(136, y + (answer === null ? 0 : 18), half(n.rain), 30, ink, L.text, 90); s.print(272, y + (answer === null ? 0 : 18), half(n.dry), 30, ink, L.text, 90);
        if (answer !== null) { s.print(136, y - 18, String(v.table[o].rain), 30, on ? ROSE : STRAW, L.text, 90); s.print(272, y - 18, String(v.table[o].dry), 30, on ? ROSE : STRAW, L.text, 90); }
        else s.press([face], 704, 82, 'blank-' + i, () => { const right = o === blank; if (right) ctx.save.set('beans', purse(ctx) + 5); a.asked = true; ctx.save.set('away', { seed: a.seed + 1, night: 0, rain: 0, tally: {}, day: 0, eve: null, beans: 0, asked: false }); hear(ctx, right ? 'win' : 'page', { volume: 0.7 }); draw(o); }, { quiet: true, first: i === 0 });
      });
      if (answer !== null) { s.plate('say', 0, 96, 560, 50, L.low + 1); s.text(0, 96, t('awayTrue'), 25, INK, L.text + 1, { width: 540, max: 1 }); s.button(-176, -596, 320, 76, t('goOn'), L.low, 'home', () => ctx.goto('play'), { size: 28 }); s.button(176, -596, 320, 76, t('awayNext'), L.low, 'next', () => ctx.goto('away'), { look: 'primary', size: 30, first: true }); }
    });
  };
  draw(null);
}
