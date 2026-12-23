// The panels that open over the island: seeds, a repair, trade, bag, notes, finds, pause. Each says what was chosen, play.ts does it.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CROPS, CROP_IDS, CURIOS, DECOR_COST, DECOR_IDS, FISH_IDS, STUFF, WORKS, isFood, type CropId, type Stuff, type Who, type WorkId } from './data';
import { H, PAL } from './look';
import type { DecorId } from './map';
import { Panel, icon } from './panel';
import type { Isle } from './rules';
import { ITEMS, NAMES, RULES, UI, WORK_WORDS, HELP, fill, type Lang } from './words';

export class Sheets {
  constructor(private ctx: Ctx, private isle: Isle, private lang: Lang) {}
  private tr(k: { en: string; ja: string; zh: string }): string { return k[this.lang]; }
  time(minutes: number): string { return minutes < 1 ? this.tr(UI.once) : minutes < 60 ? fill(this.tr(UI.min), Math.ceil(minutes)) : fill(this.tr(UI.hour), Math.round(minutes / 30) / 2); }

  /** A board with a heading and a way to close it. */
  private open(h: number, title: string, close: () => void, y = 0): Panel {
    const m = new Panel(this.ctx);
    m.shade(); m.board(0, y, 508, h);
    m.text(0, y + h / 2 - 50, title, 32, PAL.ink, 'center', undefined, { font: 'title' });
    const b = m.button(212, y + h / 2 - 34, 64, 60, 'side', close);
    for (const angle of [45, -45]) { const a = m.rect(212, y + h / 2 - 34, 28, 6, PAL.paper, 3, 5); a.angle = angle; b.parts.push(a); }
    m.back = close;
    return m;
  }
  private coins(m: Panel, x: number, y: number, n: number, bad = false): void { m.icon(x, y, 'coins', 26); m.text(x + 18, y, String(n), 21, bad ? PAL.bad : PAL.ink, 'left'); }

  seeds(bed: number, chosen: (c: CropId) => void, close: () => void): Panel {
    const { isle } = this, list = isle.crops(bed), rows = Math.ceil(list.length / 3), h = 150 + rows * 176, y0 = h / 2 - 170, m = this.open(h, this.tr(UI.seeds), close);
    list.forEach((c, i) => {
      const q = CROPS[c], x = -156 + (i % 3) * 156, y = y0 - Math.floor(i / 3) * 176, can = isle.s.coins >= q.seed, parts = [m.board(x, y, 146, 164, 'cell', 2)];
      parts.push(m.icon(x, y + 34, c, 68), m.fit(x, y - 14, this.tr(ITEMS[c]), 21, 134));
      m.text(x, y - 38, this.time(q.minutes), 18, PAL.soft); this.coins(m, x - 20, y - 62, q.seed, !can);
      const b = m.area(x, y, 146, 164, () => chosen(c), parts); b.on = can; if (!can) for (const a of parts) a.alpha = 0.45;
    });
    // Keys begin at the first plant, not at the cross.
    m.first = 1;
    return m;
  }
  work(id: WorkId, build: () => void, close: () => void): Panel {
    const { isle } = this, w = WORKS[id], [name, what] = WORK_WORDS[id], site = isle.s.site, own = site?.id === id, m = this.open(430, this.tr(name), close);
    m.text(0, 100, this.tr(what), 23, PAL.soft, 'center', 420);
    if (own) { m.text(0, -20, fill(this.tr(UI.wait), this.time(site!.left)), 28); m.button(0, -140, 300, 78, 'main', close, this.tr(UI.ok), 28); m.first = 1; return m; }
    const cost: [string, number, number][] = [...STUFF.filter((s) => w.cost[s]).map((s) => [s, w.cost[s]!, isle.count(s)] as [string, number, number]), ...(w.coins ? [['coins', w.coins, isle.s.coins] as [string, number, number]] : [])];
    cost.forEach(([item, n, have], i) => { const x = (i - (cost.length - 1) / 2) * 112; m.board(x, 6, 104, 98, 'cell', 2); m.icon(x, 22, item, 54); m.fit(x, -26, item === 'coins' ? `${n}` : `${Math.min(have, 99)}/${n}`, 22, 92, have >= n ? PAL.ok : PAL.bad); });
    const can = isle.canBuild(id);
    m.text(0, -70, can || !site ? (can ? this.time(w.minutes) : this.tr(UI.short)) : this.tr(UI.busy), 21, can ? PAL.soft : PAL.bad);
    if (can) m.button(0, -140, 300, 78, 'main', build, this.tr(UI.build), 30); else m.button(0, -140, 300, 78, 'side', close, this.tr(UI.ok), 28);
    m.first = 1;
    return m;
  }
  /** The bag, for looking; with `sell` for trading. */
  bag(sell: ((item: string, n: number) => void) | null, buy: ((s: Stuff) => void) | null, finds: () => void, close: () => void): Panel {
    const { isle } = this, own = Object.keys(isle.s.bag).filter((i) => !(CURIOS as readonly string[]).includes(i)), list = (sell ? own.filter(isFood) : own).slice(0, 16), h = 780;
    const m = this.open(h, this.tr(sell ? UI.sell : UI.bag), close);
    this.coins(m, -206, h / 2 - 52, isle.s.coins);
    if (!list.length) m.text(0, 130, this.tr(UI.empty), 24, PAL.soft);
    list.forEach((it, i) => {
      const x = -174 + (i % 4) * 116, y = h / 2 - 150 - Math.floor(i / 4) * 122, parts = [m.board(x, y, 108, 114, 'cell', 2), m.icon(x, y + 14, it, 62)];
      m.text(x + 46, y + 42, String(isle.count(it)), 21, PAL.ink, 'right');
      if (sell) { this.coins(m, x - 22, y - 38, isle.worth(it)); m.area(x, y, 108, 114, () => sell(it, 1), parts); } else m.fit(x, y - 38, this.tr(ITEMS[it]), 18, 98);
    });
    const low = -h / 2 + 74;
    if (buy) {
      m.text(-214, low + 104, this.tr(UI.buy), 21, PAL.soft, 'left');
      STUFF.forEach((s, i) => { const x = -174 + i * 116, y = low + 46, b = m.area(x, y, 108, 78, () => buy(s), [m.board(x, y, 108, 78, 'cell', 2), m.icon(x - 22, y, s, 46)]); this.coins(m, x + 14, y - 2, isle.buyPrice(s)); b.on = isle.s.coins >= isle.buyPrice(s); if (!b.on) for (const a of b.parts) a.alpha = 0.45; });
      if (list.length) m.button(0, low - 28, 300, 62, 'main', () => { for (const it of list) { const keep = isle.s.wishes.filter((w) => !w.done && w.item === it).reduce((a, w) => a + w.n, 0); if (isle.count(it) > keep) sell!(it, isle.count(it) - keep); } }, this.tr(UI.all), 25);
    } else m.button(0, low, 340, 72, 'side', finds, this.tr(UI.shelf), 26);
    m.first = 1;
    return m;
  }
  /** Wishes and repairs; a line that is chosen leads there. */
  notes(go: (to: Who | WorkId) => void, close: () => void): Panel {
    const { isle } = this, h = 800, m = this.open(h, this.tr(UI.book), close), works = isle.s.site ? [isle.s.site.id, ...isle.open()] : isle.open();
    let y = h / 2 - 112;
    m.text(-216, y, this.tr(UI.wishes), 22, PAL.soft, 'left');
    if (!isle.s.wishes.length) m.fit(0, y - 60, this.tr(UI.noWish), 22, 420);
    isle.s.wishes.forEach((w, i) => {
      const q = y - 58 - i * 80, parts = [m.board(0, q, 440, 72, 'cell', 2), m.icon(-186, q, w.item, 54)];
      m.fit(-150, q + 13, this.tr(NAMES[w.who]), 23, 130, PAL.ink, 'left');
      m.text(-150, q - 15, w.done ? this.tr(UI.thanks) : `${isle.count(w.item)} / ${w.n}`, 20, w.done || isle.canGive(i) ? PAL.ok : PAL.soft, 'left');
      m.fit(20, q, this.tr(ITEMS[w.item]), 21, 130); this.coins(m, 148, q, w.pay);
      if (w.done) for (const a of parts) a.alpha = 0.5; else m.area(0, q, 440, 72, () => go(w.who), parts);
    });
    y -= 330;
    m.text(-216, y, this.tr(UI.works), 22, PAL.soft, 'left');
    if (!works.length) m.fit(0, y - 60, this.tr(UI.noWork), 22, 420);
    works.slice(0, 4).forEach((id, i) => {
      const q = y - 54 - i * 74, parts = [m.board(0, q, 440, 66, 'cell', 2)], w = WORKS[id];
      m.fit(-204, q, this.tr(WORK_WORDS[id][0]), 23, 168, PAL.ink, 'left');
      if (isle.s.site?.id === id) m.fit(204, q, fill(this.tr(UI.wait), this.time(isle.s.site.left)), 20, 230, PAL.soft, 'right');
      else {
        let x = -12;
        for (const s of STUFF) if (w.cost[s]) { m.icon(x, q, s, 34); m.text(x + 18, q, String(w.cost[s]), 20, isle.count(s) >= w.cost[s]! ? PAL.ok : PAL.bad, 'left'); x += 58; }
        if (w.coins) { m.icon(x, q, 'coins', 30); m.text(x + 18, q, String(w.coins), 20, isle.s.coins >= w.coins ? PAL.ok : PAL.bad, 'left'); }
      }
      m.area(0, q, 440, 66, () => go(id), parts);
    });
    m.first = 1;
    return m;
  }
  /** Everything found so far; what is still unknown stands there as a shadow. */
  finds(close: () => void): Panel {
    const m = this.open(820, this.tr(UI.shelf), close), all = [...CROP_IDS, ...FISH_IDS, ...CURIOS];
    all.forEach((it, i) => {
      const x = -185 + (i % 6) * 74, y = 290 - Math.floor(i / 6) * 104, known = !!this.isle.s.book[it], a: Actor = m.icon(x, y + 8, it, 58);
      m.board(x, y, 70, 98, 'cell', 2);
      if (!known) a.alpha = 0.13; else m.fit(x, y - 36, this.tr(ITEMS[it]), 15, 66, PAL.soft);
    });
    const n = all.filter((i) => this.isle.s.book[i]).length;
    m.text(0, -350, `${n} / ${all.length}`, 24, PAL.soft);
    return m;
  }
  /** What makes the island nicer: bought once, then set up or put away as one likes. */
  decor(chosen: (id: DecorId) => void, close: () => void): Panel {
    const { isle } = this, h = 846, m = this.open(h, this.tr(UI.decor), close);
    this.coins(m, -206, h / 2 - 52, isle.s.coins);
    DECOR_IDS.forEach((d, i) => {
      const x = -152 + (i % 3) * 152, y = h / 2 - 174 - Math.floor(i / 3) * 172, own = isle.owns(d), up = isle.has('x-' + d), can = own || isle.s.coins >= DECOR_COST[d], parts = [m.board(x, y, 144, 160, 'cell', 2), m.icon(x, y + 26, 'x-' + d, 84), m.fit(x, y - 32, this.tr(ITEMS['x-' + d]), 20, 130)];
      if (own) parts.push(m.fit(x, y - 58, this.tr(up ? UI.stands : UI.stored), 18, 130, up ? PAL.ok : PAL.soft)); else this.coins(m, x - 26, y - 58, DECOR_COST[d], !can);
      m.area(x, y, 144, 160, () => chosen(d), parts).on = can;
      if (!can) for (const a of parts) a.alpha = 0.45;
    });
    m.first = 1;
    return m;
  }
  pause(always: boolean, toggle: () => void, toTitle: () => void, close: () => void): Panel {
    const m = this.open(720, this.tr(UI.pause), close);
    m.button(0, 220, 380, 78, 'main', close, this.tr(UI.resume), 30);
    m.button(0, 130, 380, 72, 'side', toggle, fill(this.tr(UI.always), this.tr(always ? UI.on : UI.off)), 24);
    m.button(0, 46, 380, 72, 'side', toTitle, this.tr(UI.toTitle), 24);
    [HELP[this.ctx.input.device], ...RULES].forEach((r, i) => m.text(0, -36 - i * 72, this.tr(r), 20, i ? PAL.soft : PAL.ink, 'center', 430));
    m.first = 1;
    return m;
  }
  /** A small card of news: a heading, lines, buttons. */
  card(title: string, lines: string[], buttons: [string, () => void][], y = 0): Panel {
    const m = new Panel(this.ctx), h = 170 + lines.length * 50 + buttons.length * 84;
    m.shade(); m.board(0, y, 500, h);
    m.fit(0, y + h / 2 - 60, title, 34, 400, PAL.ink, 'center', { font: 'title' });
    lines.forEach((l, i) => m.text(0, y + h / 2 - 122 - i * 50, l, 22, i ? PAL.soft : PAL.ink, 'center', 410));
    buttons.forEach(([label, fn], i) => m.button(0, y - h / 2 + 74 + (buttons.length - 1 - i) * 84, 340, 74, i ? 'side' : 'main', fn, label, 27));
    m.back = buttons[buttons.length - 1][1];
    return m;
  }
  static readonly top = H / 2;
  icon(x: number, y: number, item: string, size: number, layer: number): Actor { return icon(this.ctx, x, y, item, size, layer); }
}
