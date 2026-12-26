// The sheets: title, pause, the lamp with what it offers, equipment, belongings, laying weight down, controls.
// They change the save through gear/ only and never touch a body; the world fits the hero afterwards.

import * as gear from './gear/gear';
import { FAINT, AMBER, L, INK, Sheet, type Row, type Screen } from './kit';
import type { Deeds } from './types';
import type { World } from './world';

type Words = [string, string, string];
/** content/items.ts and content/places.ts. */
export interface Texts { items: Record<string, { name: Words; use?: Words; text: Words }>; places: Record<string, { name?: Words; text?: Words }> }

export const named = (s: Screen, t: Texts, item: string): string => (t.items[item] ? s.pick(t.items[item].name) : item);
export const placed = (s: Screen, t: Texts, id: string): string => { const p = t.places[id]; return p?.name ? s.pick(p.name) : ''; };
const GRADES = ['light', 'even', 'heavy', 'pressed'];
export const gradeOf = (d: Deeds): number => GRADES.indexOf(gear.tier(d).id);
const SLOTS: gear.Slot[] = ['right', 'left', 'head', 'body', 'arms', 'legs', 'ring1', 'ring2'];
const held = (d: Deeds): string[] => Object.keys(d.bag).filter((id) => d.bag[id] > 0);

/** Words beside the rows that follow the marked one. */
class Side {
  private s: Screen; private name; private use; private text; private foot;
  constructor(s: Screen, sheet: Sheet, x = 330) {
    this.s = s; const width = 480, of = (y: number, size: number, color: string) => s.text(x, y, '', size, color, L.sheet, { align: 'left', width });
    this.name = s.title(x, 206, '', 32, INK, L.sheet, { align: 'left', width }); this.use = of(128, 21, AMBER); this.text = of(0, 21, INK); this.foot = of(-190, 21, FAINT);
    sheet.add(this.name, this.use, this.text, this.foot);
  }
  show(name: string, use = '', text = '', foot = ''): void { const s = this.s; s.set(this.name, name); s.set(this.use, use); s.set(this.text, text); s.set(this.foot, foot); }
  item(t: Texts, id: string, foot = ''): void { const i = t.items[id]; if (!i) this.show(id, '', '', foot); else this.show(this.s.pick(i.name), i.use ? this.s.pick(i.use) : '', this.s.pick(i.text), foot); }
}
const loadLine = (s: Screen, d: Deeds): string => `${s.say('burden')}  ${gear.wornWeight(d) + d.weight} / ${gear.bears(d)}   ${s.say('b' + gradeOf(d))}`;
/** A sheet with rows on the left and what the marked one is on the right. */
function pair(s: Screen, heading: string, rows: Row[], show: (side: Side, i: number) => void): Sheet {
  let side: Side | null = null;
  const sheet: Sheet = new Sheet(s, heading, rows, () => sheet.close(), { x: -260, w: 520, y: 190, shade: 0.9, on: (i) => { if (side) show(side, i); } });
  side = new Side(s, sheet); show(side, 0); return sheet;
}

export function title(s: Screen, name: string, has: boolean, go: (fresh: boolean) => void): void {
  const rows: Row[] = [];
  if (has) rows.push({ label: s.say('goOn'), fn: () => go(false) });
  rows.push({ label: s.say(has ? 'anew' : 'begin'), fn: () => { if (!has) go(true); else ask(s, s.say('sure'), () => go(true)); } }, { label: s.say('how'), fn: () => controls(s) });
  const sheet = new Sheet(s, '', rows, () => { /* nothing lies behind it */ }, { y: -90, w: 380, shade: 1 });
  sheet.add(s.title(0, 130, name, 82, INK, L.sheet), s.box(0, 58, 300, 2, AMBER, L.sheet));
}
export function ask(s: Screen, text: string, yes: () => void): void {
  const sheet: Sheet = new Sheet(s, '', [{ label: s.say('no'), fn: () => sheet.close() }, { label: s.say('yes'), fn: () => { sheet.close(); yes(); } }], () => sheet.close(), { y: -40, w: 380, shade: 0.9 });
  sheet.add(s.text(0, 70, text, 27, INK, L.sheet, { width: 860 }));
}
export function controls(s: Screen): void {
  const sheet: Sheet = new Sheet(s, '', [{ label: s.say('back'), fn: () => sheet.close() }], () => sheet.close(), { y: -300, w: 300, shade: 0.94 });
  sheet.add(s.title(0, 306, s.say('how'), 36, INK, L.sheet));
  ['move', 'look', 'light', 'heavy', 'guard', 'roll', 'lock', 'drink', 'use', 'toss', 'lay', 'menu'].forEach((k, i) => { const y = 248 - i * 42; if (s.key(k)) sheet.add(s.left(-430, y, s.key(k), 23, AMBER, L.sheet, 320), s.left(-90, y, s.say('h-' + k), 23, INK, L.sheet, 560)); });
}

export interface Doings { resume(): void; leave(): void; /** Whether the words of the foes are shown; `turn` changes it. */ cries(turn: boolean): boolean; /** Something was worn, bought, laid down. */ changed(sound?: string): void }

export function pause(s: Screen, w: World, t: Texts, on: Doings): void {
  const back = (): void => { sheet.close(); on.resume(); };
  const rows = (): Row[] => [
    { label: s.say('resume'), fn: back }, { label: s.say('worn'), fn: () => equipment(s, w, t, on) }, { label: s.say('bag'), fn: () => belongings(s, w, t) },
    { label: s.say('put'), dead: !w.deeds.weight || w.hero.way !== 'ground', fn: () => lay(s, w, (done) => { if (done) { sheet.close(); on.changed(); on.resume(); } }) },
    { label: s.say('how'), fn: () => controls(s) }, { label: s.say('cries'), note: s.say(on.cries(false) ? 'shown' : 'hidden'), fn: () => { on.cries(true); sheet.fill(rows()); } }, { label: s.say('toTitle'), fn: () => { s.shutAll(); on.leave(); } },
  ];
  const sheet: Sheet = new Sheet(s, s.say('pause'), rows(), back);
  sheet.add(s.text(0, -300, s.say('saved'), 20, FAINT, L.sheet));
}

/** All or half of what one carries, with what would be lost by it. */
export function lay(s: Screen, w: World, end: (done: boolean) => void): void {
  const n = w.deeds.weight, close = (): void => { sheet.close(); end(false); }, put = (k: number) => () => { sheet.close(); w.layDown(k); end(true); };
  const rows: Row[] = n ? [{ label: s.say('putAll', n), fn: put(1) }, { label: s.say('putHalf', Math.round(n / 2)), dead: n < 2, fn: put(0.5) }, { label: s.say('back'), fn: close }] : [{ label: s.say('nothing'), fn: close }];
  const sheet: Sheet = new Sheet(s, s.say('put'), rows, close);
  const lost = gear.leave(w.deeds, n, [0, 0, 0]).lost; if (n && lost) sheet.add(s.text(0, -120, s.say('loses', lost), 23, AMBER, L.sheet, { width: 760 }));
}

export function equipment(s: Screen, w: World, t: Texts, on: Pick<Doings, 'changed'>): void {
  const rows = (): Row[] => SLOTS.map((k) => ({ label: s.say(k), note: w.deeds.worn[k] ? named(s, t, w.deeds.worn[k]) : s.say('none'), fn: () => choose(s, w, t, k, () => { sheet.fill(rows()); on.changed(); }) }));
  const sheet: Sheet = pair(s, s.say('worn'), rows(), (side, i) => { const id = w.deeds.worn[SLOTS[i]], foot = loadLine(s, w.deeds); if (id) side.item(t, id, foot); else side.show('', '', '', foot); });
}
function choose(s: Screen, w: World, t: Texts, slot: gear.Slot, done: () => void): void {
  const fits = (id: string): boolean => { const q = gear.slotOf(id); return q === slot || (q === 'ring1' && slot === 'ring2'); };
  const ids = ['', ...held(w.deeds).filter(fits)];
  const rows = ids.map((id): Row => ({
    label: id ? named(s, t, id) + (w.deeds.up[id] ? ` +${w.deeds.up[id]}` : '') : s.say('none'), note: id && w.deeds.worn[slot] === id ? '•' : id ? String(gear.weightOf(id, w.deeds)) : '',
    fn: () => { w.deeds = gear.wear(w.deeds, slot, id); w.changed(); sheet.close(); done(); },
  }));
  const sheet: Sheet = pair(s, s.say(slot), rows, (side, i) => { const id = ids[i], foot = `→  ${loadLine(s, gear.wear(w.deeds, slot, id))}`; if (id) side.item(t, id, foot); else side.show(s.say('none'), '', '', foot); });
}
export function belongings(s: Screen, w: World, t: Texts): void {
  const ids = held(w.deeds);
  pair(s, s.say('bag'), ids.map((id) => ({ label: named(s, t, id), note: w.deeds.bag[id] > 1 ? '× ' + w.deeds.bag[id] : '' })), (side, i) => { if (ids[i]) side.item(t, ids[i]); });
}

/** At the lamp. */
export function rest(s: Screen, w: World, t: Texts, on: Doings): void {
  const up = (): void => { sheet.close(); on.resume(); };
  const sheet: Sheet = new Sheet(s, s.say('lamp'), [
    { label: s.say('level'), fn: () => levels(s, w, on) }, { label: s.say('mend'), fn: () => smith(s, w, t, on) }, { label: s.say('worn'), fn: () => equipment(s, w, t, on) }, { label: s.say('bag'), fn: () => belongings(s, w, t) }, { label: s.say('stand'), fn: up },
  ], up, { x: -330, w: 420, shade: 0.35 });
}
function levels(s: Screen, w: World, on: Pick<Doings, 'changed'>): void {
  const stats = ['bone', 'breath', 'shoulder', 'arm', 'hand'];
  const rows = (): Row[] => stats.map((k) => ({ label: s.say(k), note: String(w.deeds.stats[k] ?? 0), dead: w.deeds.weight < gear.levelPrice(w.deeds), fn: () => { const d = gear.raise(w.deeds, k); if (d) { w.deeds = d; w.changed(); sheet.fill(rows()); on.changed('grow'); } } }));
  const sheet: Sheet = pair(s, s.say('level'), rows(), (side, i) => side.show(s.say(stats[i]), s.say(stats[i] + 'T'), s.say('price', gear.levelPrice(w.deeds), w.deeds.weight), loadLine(s, w.deeds)));
}
function smith(s: Screen, w: World, t: Texts, on: Pick<Doings, 'changed'>): void {
  const all = gear.tables().weapons, ids = held(w.deeds).filter((id) => all[id]), stuff = gear.tables().improve.item;
  const rows = (): Row[] => ids.map((id) => ({ label: named(s, t, id), note: `${w.deeds.cuts?.[id] ? s.say(w.deeds.cuts[id] === 'lead' ? 'isLead' : 'isHollow') + '  ' : ''}+${w.deeds.up[id] ?? 0}`, fn: () => one(id) }));
  const one = (id: string): void => {
    const back = (): void => { q.close(); sheet.fill(rows()); }, take = (d: Deeds | null): void => { if (d) { w.deeds = d; w.changed(); on.changed(); q.fill(act()); } };
    // What the marked line does, below the lines.
    const tells = (i: number): string => { const cut = gear.mayCut(w.deeds, id); return cut && i === 1 ? s.say('cutLeadT') : cut && i === 2 ? s.say('cutHollowT') : cut || w.deeds.cuts?.[id] ? s.say('cutUndo') : ''; };
    const act = (): Row[] => { const p = gear.improvePrice(w.deeds, id); return [
      { label: p ? `+${(w.deeds.up[id] ?? 0) + 1}` : s.say('full'), note: p ? s.say('rivets', p.stuff, p.weight) : '', dead: !gear.improve(w.deeds, id), fn: () => take(gear.improve(w.deeds, id)) },
      // Once, from the third step on: filled with lead or hollowed out, for the same price as the plain step.
      ...(p && gear.mayCut(w.deeds, id) ? (['lead', 'hollow'] as const).map((c): Row => ({ label: s.say(c === 'lead' ? 'cutLead' : 'cutHollow', (w.deeds.up[id] ?? 0) + 1), note: s.say('rivets', p.stuff, p.weight), dead: !gear.improve(w.deeds, id, c), fn: () => take(gear.improve(w.deeds, id, c)) })) : []),
      { label: s.say('undo'), dead: !gear.undo(w.deeds, id), fn: () => take(gear.undo(w.deeds, id)) }, { label: s.say('back'), fn: back }]; };
    const q: Sheet = new Sheet(s, named(s, t, id), act(), back, { w: 700, shade: 0.9, on: (i) => { if (note) s.set(note, tells(i)); } }), note = s.text(0, -230, tells(0), 22, INK, L.sheet, { width: 760 }); q.add(note);
  };
  const sheet: Sheet = pair(s, s.say('mend'), rows(), (side, i) => { if (ids[i]) side.item(t, ids[i], `${named(s, t, stuff)}  × ${w.deeds.bag[stuff] ?? 0}`); });
}
/** Words on a board, or what one sees. */
export function reading(s: Screen, text: string, done: () => void): void {
  const back = (): void => { sheet.close(); done(); }, sheet: Sheet = new Sheet(s, '', [{ label: s.say('back'), fn: back }], back, { y: -230, w: 260, shade: 0.55 });
  sheet.add(s.box(0, -90, 940, 190, '#e9e4d9ee', L.sheet - 1, 6), s.text(0, -90, text, 26, INK, L.sheet, { width: 860 }));
}
