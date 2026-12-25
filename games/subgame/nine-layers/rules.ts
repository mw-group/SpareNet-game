// One Actor, Nine Roles, as numbers: what covers which part of the body, who wants which colours, and what can be taken off between two scenes.
// Proved by check-plays.mjs.

export type Color = 'y' | 'k' | 'r' | 'w' | 'b' | 'g';
/** Parts of the body: 0 head, 1 neck, 2 trunk, 3 arms, 4 legs, 5 feet. */
export interface Piece { color: Color; at: number[] }
/** Roles in the order they appear, hands for each change, fewest pieces, one way (last role first), pieces of no use. */
export interface Play { roles: number[]; hands: number; least: number; way: number[][]; more: number[] }

export const PIECES: Piece[] = [
  { color: 'y', at: [0] }, // 0 草帽
  { color: 'y', at: [1] }, // 1 金链
  { color: 'y', at: [2] }, // 2 黄马甲
  { color: 'y', at: [2, 3, 4] }, // 3 黄戏袍
  { color: 'y', at: [5] }, // 4 草鞋
  { color: 'k', at: [0] }, // 5 黑礼帽
  { color: 'k', at: [2, 3] }, // 6 黑礼服
  { color: 'k', at: [1, 2, 3, 4] }, // 7 黑斗篷
  { color: 'k', at: [4] }, // 8 黑裤
  { color: 'k', at: [5] }, // 9 黑靴
  { color: 'r', at: [0] }, // 10 花冠
  { color: 'r', at: [1] }, // 11 红围巾
  { color: 'r', at: [2, 3, 4] }, // 12 红袍
  { color: 'r', at: [4] }, // 13 红裙
  { color: 'r', at: [3] }, // 14 红手套
  { color: 'r', at: [5] }, // 15 红绣鞋
  { color: 'w', at: [0] }, // 16 白头巾
  { color: 'w', at: [1] }, // 17 白领结
  { color: 'w', at: [2, 3] }, // 18 白衬衫
  { color: 'w', at: [2, 4] }, // 19 白长裙
  { color: 'w', at: [4] }, // 20 白裤
  { color: 'w', at: [3] }, // 21 白手套
  { color: 'w', at: [5] }, // 22 白布鞋
  { color: 'b', at: [0, 1] }, // 23 蓝风帽
  { color: 'b', at: [2, 3] }, // 24 蓝短褂
  { color: 'b', at: [2, 3, 4] }, // 25 蓝大褂
  { color: 'b', at: [2, 4] }, // 26 蓝工装
  { color: 'b', at: [4, 5] }, // 27 蓝胶靴
  { color: 'g', at: [1, 3] }, // 28 绿披肩
  { color: 'g', at: [2] }, // 29 绿坎肩
  { color: 'g', at: [1, 2, 3] }, // 30 绿蓑衣
  { color: 'g', at: [4] }, // 31 绿灯笼裤
];
export const ROLES: string[] = [
  'y.b.b.', // 0 渔夫
  'r.r..r', // 1 新娘
  '.ww...', // 2 医生
  'kwb...', // 3 船长
  'w.y..y', // 4 农妇
  'k.k..k', // 5 强盗
  '.yr.r.', // 6 国王
  'y.g.b.', // 7 园丁
  '.wkw..', // 8 侍者
  '.gg..b', // 9 雨客
  'w.w.w.', // 10 雪姑娘
  '...rr.', // 11 舞女
  'k.y.y.', // 12 将军
  '.kk.k.', // 13 幽灵
  'r...g.', // 14 卖花女
  '..bb.k', // 15 邮差
  'wrw...', // 16 厨子
  '..yww.', // 17 磨坊主
  'kw..k.', // 18 魔术师
  '.g.g.y', // 19 牧羊人
  'ww..w.', // 20 月亮
  'y.y.y.', // 21 太阳
  '.ryr..', // 22 狐狸
  '..ggg.', // 23 老树
  '..krb.', // 24 铁匠
  '.y..wr', // 25 歌女
  'b.k..w', // 26 夜神
];
export const PLAYS: Play[] = [
  { roles: [3, 2], hands: 3, least: 4, way: [[17, 18], [5, 24]], more: [23] }, // 病船
  { roles: [7, 4], hands: 3, least: 6, way: [[16, 2, 4], [0, 29, 27]], more: [25] }, // 菜园
  { roles: [7, 3], hands: 3, least: 5, way: [[5, 17, 25], [0, 29]], more: [24] }, // 出海
  { roles: [4, 1, 8], hands: 3, least: 9, way: [[17, 6, 21], [10, 12, 15], [16, 2, 4]], more: [25] }, // 乡下婚礼
  { roles: [10, 11, 16], hands: 3, least: 5, way: [[16, 11, 18], [12], [19]], more: [3] }, // 雪夜小馆
  { roles: [6, 17, 16], hands: 3, least: 7, way: [[16, 11, 18, 19], [2], [1, 12]], more: [31] }, // 国王等开饭
  { roles: [1, 22, 10], hands: 3, least: 8, way: [[16, 19], [11, 2, 14], [10, 12, 15]], more: [24, 25] }, // 狐狸抢亲
  { roles: [0, 8, 9], hands: 3, least: 7, way: [[30, 27], [17, 6, 21], [0, 24]], more: [16, 9] }, // 漏雨的饭馆
  { roles: [2, 15, 13], hands: 2, least: 5, way: [[7], [24, 9], [17, 18]], more: [30, 26] }, // 夜里的信
  { roles: [12, 10, 19], hands: 2, least: 6, way: [[28, 4], [16, 19], [5, 3]], more: [2, 9] }, // 将军迷路
  { roles: [15, 12, 8], hands: 2, least: 7, way: [[17, 6, 21], [5, 3], [24, 9]], more: [29, 27] }, // 送错的军令
  { roles: [5, 24, 15], hands: 2, least: 5, way: [[25, 9], [6, 14], [5]], more: [16, 19] }, // 赃物里有封信
  { roles: [0, 3, 5, 17], hands: 3, least: 9, way: [[18, 2, 20], [5, 6, 9], [17, 25], [0]], more: [19, 8, 13] }, // 劫船
  { roles: [13, 25, 22, 26], hands: 3, least: 10, way: [[23, 6, 22], [11, 2, 14], [1, 19, 15], [7]], more: [18, 12, 25] }, // 幽灵点歌
  { roles: [11, 21, 6, 20], hands: 3, least: 9, way: [[16, 17, 19], [1, 12], [0, 3], [13, 14]], more: [6, 25, 9] }, // 日月争王
  { roles: [6, 3, 2, 11], hands: 3, least: 8, way: [[13, 14], [17, 18], [5, 24], [1, 12]], more: [10, 6, 4] }, // 国王晕船
  { roles: [0, 18, 13, 15], hands: 2, least: 7, way: [[24, 9], [7], [5, 17], [0, 26]], more: [10, 11, 2] }, // 变出来的信
  { roles: [10, 9, 15, 19], hands: 2, least: 8, way: [[28, 4], [24, 9], [29, 27], [16, 19]], more: [18, 6, 20] }, // 化雪
  { roles: [7, 15, 12, 22], hands: 2, least: 8, way: [[11, 3, 14], [5], [25, 9], [0, 29]], more: [28, 2, 12, 26] }, // 狐狸参军
  { roles: [5, 15, 23, 1], hands: 2, least: 9, way: [[10, 12, 15], [30, 31], [24, 9], [5, 6]], more: [11, 1, 29, 27] }, // 树下抢亲
  { roles: [25, 24, 19, 15, 13], hands: 3, least: 10, way: [[7], [25, 9], [28, 4], [6, 14], [1, 19, 15]], more: [2, 20, 27, 21] }, // 谷仓里的歌声
  { roles: [17, 11, 2, 22, 14], hands: 3, least: 11, way: [[10, 31], [11, 2, 14], [17, 18], [12], [3, 20, 21]], more: [0, 6, 29, 26] }, // 狐狸看病
  { roles: [2, 15, 24, 25, 16], hands: 3, least: 12, way: [[16, 11, 19], [1, 15], [6, 27, 14], [24, 9], [17, 18]], more: [23, 3, 4, 22] }, // 嗓子哑了
  { roles: [13, 7, 26, 23, 16], hands: 3, least: 12, way: [[16, 11, 18], [30, 31], [23, 6, 22], [0, 29, 27], [7]], more: [17, 1, 3, 4] }, // 午夜菜园
  { roles: [4, 19, 24, 3, 18], hands: 2, least: 10, way: [[5, 17, 8], [25], [6, 14], [28, 4], [16, 2]], more: [10, 24, 20, 13, 21] }, // 帽子里有羊
  { roles: [21, 19, 11, 10, 9], hands: 2, least: 9, way: [[30, 27], [16, 19], [12], [28, 4], [0, 3]], more: [18, 24, 29, 25, 9] }, // 牧场的四季
  { roles: [0, 6, 20, 4, 22], hands: 2, least: 11, way: [[11, 2, 14], [16, 4], [17, 19], [1, 12], [0, 26]], more: [10, 29, 30, 13, 22] }, // 国王下田
  { roles: [6, 23, 0, 11, 21], hands: 2, least: 9, way: [[0, 3], [13, 14], [25], [30, 31], [1, 12]], more: [5, 9, 15, 4, 27] }, // 国王变成树
  { roles: [14, 5, 22, 24, 16, 21], hands: 3, least: 14, way: [[0, 3], [16, 11, 18], [6, 27, 14], [2], [5, 7, 9], [10, 31]], more: [17, 19, 25, 22, 21] }, // 三更打铁
  { roles: [24, 11, 3, 13, 16, 4], hands: 3, least: 13, way: [[16, 2, 4], [11, 18], [7], [5, 17, 24], [12], [6, 27, 14]], more: [23, 28, 19, 30, 20] }, // 幽灵船开饭
  { roles: [7, 23, 14, 2, 6, 17], hands: 3, least: 12, way: [[18, 2, 20], [1, 12], [17, 19], [10, 31], [30], [0, 27]], more: [23, 6, 29, 7, 26, 14] }, // 老树的喜事
  { roles: [25, 21, 6, 10, 18, 26], hands: 2, least: 13, way: [[23, 7, 22], [5, 17], [16, 19], [1, 12], [0, 3], [20, 15]], more: [2, 29, 25, 8, 13, 31] }, // 唱亮一夜
  { roles: [6, 9, 11, 16, 19, 10], hands: 2, least: 11, way: [[16, 19], [28, 4], [11], [13, 14], [30, 27], [1, 12]], more: [10, 23, 18, 25, 31, 9] }, // 雨中宫宴
  { roles: [22, 9, 26, 5, 17, 10, 6], hands: 3, least: 16, way: [[1, 12], [16, 18, 19], [2], [5, 6, 9], [23, 22], [30, 27], [11, 3, 14]], more: [17, 24, 20, 13, 26, 15] }, // 磨坊疑案
  { roles: [7, 14, 26, 23, 2, 13, 24, 17], hands: 3, least: 18, way: [[18, 2, 20], [7, 27, 14], [8], [17, 19], [30, 31], [23, 6, 22], [10], [0, 25, 29]], more: [1, 12, 26, 15, 4, 21] }, // 四季一夜
  { roles: [15, 16, 0, 14, 5, 11, 24, 6, 2], hands: 3, least: 18, way: [[17, 18], [1, 12], [6, 27, 14], [13], [5, 9], [10, 31], [0, 26], [16, 11, 19], [24]], more: [23, 28, 29, 3, 20, 15] }, // 告别演出
];
export const PARTS = 6;
/** Pieces the first eight plays are made of; the others come with the two chests. */
export const FIRST = [...new Set(PLAYS.slice(0, 8).flatMap((p) => [...p.way.flat(), ...p.more]))].sort((a, b) => a - b);
const LATER = PIECES.map((_p, i) => i).filter((i) => !FIRST.includes(i));
export const CHESTS = [LATER.slice(0, Math.ceil(LATER.length / 2)), LATER.slice(Math.ceil(LATER.length / 2))];

/** Which piece shows at each part, -1 for bare. */
export function shown(worn: number[]): number[] { const v = Array<number>(PARTS).fill(-1); for (const p of worn) for (const z of PIECES[p].at) v[z] = p; return v; }
/** The part is right, wrong, or the role does not mind. */
export function fits(role: number, view: number[]): (boolean | null)[] { return [...ROLES[role]].map((c, z) => (c === '.' ? null : view[z] >= 0 && PIECES[view[z]].color === c)); }
export const is = (role: number, view: number[]): boolean => fits(role, view).every((v) => v !== false);
/** A piece comes off only when nothing lies on it. Gives what lies on it, or -1. */
export function holds(worn: number[], piece: number): number { const i = worn.indexOf(piece); for (let j = worn.length - 1; j > i; j--) if (PIECES[worn[j]].at.some((z) => PIECES[piece].at.includes(z))) return worn[j]; return -1; }
export const loose = (worn: number[]): number[] => worn.filter((p) => holds(worn, p) < 0);

/** The best evening these clothes allow: what is still worn at each scene, as far as it goes. */
export function evening(worn: number[], roles: number[], hands: number): number[][] {
  let best: number[][] = []; const seen = new Set<string>();
  const go = (at: number, now: number[], path: number[][]): boolean => {
    // `now` already shows role number at.
    path = [...path, now]; if (path.length > best.length) best = path;
    if (at === roles.length - 1) return true;
    const key = at + ':' + now.join(); if (seen.has(key)) return false; seen.add(key);
    let level = [now]; const met = new Set<string>([now.join()]);
    for (let h = 0; h <= hands; h++) {
      for (const v of level) if (is(roles[at + 1], shown(v)) && go(at + 1, v, path)) return true;
      const next: number[][] = [];
      for (const v of level) for (const p of loose(v)) { const w = v.filter((x) => x !== p), k = w.join(); if (!met.has(k)) { met.add(k); next.push(w); } }
      level = next;
    }
    return false;
  };
  if (is(roles[0], shown(worn))) go(0, worn, []);
  return best;
}
/** Whether the evening can still be saved from here, with `left` hands before the next role shows. */
export function hope(worn: number[], roles: number[], at: number, hands: number, left: number): boolean {
  if (at >= roles.length) return true;
  let level = [worn];
  for (let h = 0; h <= left; h++) {
    for (const v of level) if (is(roles[at], shown(v)) && evening(v, roles.slice(at), hands).length === roles.length - at) return true;
    level = level.flatMap((v) => loose(v).map((p) => v.filter((x) => x !== p)));
  }
  return false;
}

interface Node { view: number[]; used: number; n: number; way: number[][] }
/** Dresses from the last role to the first with few pieces. `wide` is how many half-finished ways are kept; with `all` pieces of no use for this or the role before are tried as well. */
export function dress(roles: number[], hands: number, rack: number[], wide = 260, all = false, cap = 99): number[][] | null {
  let now: Node[] = [{ view: Array<number>(PARTS).fill(-1), used: 0, n: 0, way: [] }];
  for (let i = roles.length - 1; i >= 0; i--) {
    const want = ROLES[roles[i]], before = i ? ROLES[roles[i - 1]] : '......', max = i === roles.length - 1 ? 4 : hands, next = new Map<string, Node>();
    const helps = rack.filter((p) => all || PIECES[p].at.some((z) => want[z] === PIECES[p].color || before[z] === PIECES[p].color));
    for (const o of now) {
      const go = (view: number[], used: number, step: number[]): void => {
        let open = 0; for (let z = 0; z < PARTS; z++) if (want[z] !== '.' && !(view[z] >= 0 && PIECES[view[z]].color === want[z])) open++;
        if (!open) { const k = view.join() + '|' + used; if (!next.has(k)) next.set(k, { view: view, used: used, n: o.n + step.length, way: [...o.way, step] }); }
        if (step.length >= max || o.n + step.length >= cap) return;
        // The last hand must close everything that is still open.
        for (const p of helps) { if ((used >>> p) & 1) continue; const v = view.slice(); for (const z of PIECES[p].at) v[z] = p; if (step.length === max - 1 && !is(roles[i], v)) continue; go(v, (used | (1 << p)) >>> 0, [...step, p]); }
      };
      go(o.view, o.used, []);
    }
    now = [...next.values()].sort((a, b) => a.n - b.n).slice(0, wide);
    if (!now.length) return null;
  }
  return now[0].way;
}

/** Something to wear for one role alone: for photographs and the first look. */
export function plain(role: number): number[] { return (dress([role], 4, PIECES.map((_p, i) => i), 80) ?? [[]])[0]; }

/** A play on tour: roles drawn at random, proved, with a few pieces that only look right. */
export function tour(stage: number, own: number[], roll: () => number): Play {
  for (;;) {
    const n = Math.min(7, 4 + Math.floor(stage / 3)), hands = stage % 3 === 2 ? 2 : 3, roles: number[] = [];
    while (roles.length < n) { const r = Math.floor(roll() * ROLES.length); if (!roles.includes(r)) roles.push(r); }
    const way = dress(roles, hands, own, 60);
    if (!way) continue;
    const used = way.flat(), rest = own.filter((p) => !used.includes(p)), more: number[] = [];
    while (more.length < Math.min(rest.length, 4 + Math.floor(stage / 4), 24 - used.length)) more.push(rest.splice(Math.floor(roll() * rest.length), 1)[0]);
    return { roles: roles, hands: hands, least: used.length, way: way, more: more };
  }
}

// ───────── Stars and what they buy ─────────

export type Tool = 'mirror' | 'chest1' | 'chest2' | 'notes' | 'gown0' | 'gown1' | 'gown2' | 'gown3' | 'prompt' | 'poster0' | 'poster1' | 'poster2';
/** Price, and how many plays must be finished before it is offered. */
export const SHOP: { id: Tool; price: number; after: number }[] = [
  { id: 'mirror', price: 4, after: 3 }, { id: 'chest1', price: 6, after: 5 }, { id: 'chest2', price: 6, after: 8 }, { id: 'notes', price: 6, after: 11 },
  { id: 'gown0', price: 5, after: 13 }, { id: 'gown1', price: 6, after: 16 }, { id: 'gown2', price: 6, after: 18 }, { id: 'gown3', price: 6, after: 21 },
  { id: 'prompt', price: 5, after: 23 }, { id: 'poster0', price: 6, after: 27 }, { id: 'poster1', price: 6, after: 30 }, { id: 'poster2', price: 6, after: 33 },
];
/** Played to the end, at most one piece more than needed, right at the first try. */
export const stars = (used: number, least: number, first: boolean): boolean[] => [true, used <= least + 1, first];
/** A season opens when six plays of the one before are finished. */
export const opened = (done: boolean[], n: number): boolean => { const q = Math.floor(n / 9); if (!q) return n === 0 || done.slice(0, 9).filter(Boolean).length > 0 || !!done[n]; return Array.from({ length: q }, (_v, i) => done.slice(i * 9, i * 9 + 9).filter(Boolean).length >= 6).every(Boolean); };
