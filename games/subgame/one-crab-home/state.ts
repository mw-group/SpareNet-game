// What is remembered between visits.
import type { Ctx } from '../../../engine/api/core';
import { SHELLS, bedPlace, heir, thing, type Put } from './rules';
import { load, store } from './ui';

export interface Tenant { m: number; left: string[] }
export interface Kept {
  home: number; all: Put[]; mouth: string[]; offers: string[] | null; round: number; waited: number; sand: number; sender: [string, number] | null;
  painted: number[]; best: number[]; tenants: (Tenant | null)[]; /** What came along into each home. */ packs: string[][]; seen: string[]; album: string[]; ended: boolean; begun: boolean;
}
const fresh = (): Kept => ({ home: 0, all: [bedPlace(SHELLS[0])], mouth: [], offers: null, round: 0, waited: 0, sand: 0, sender: null, painted: new Array<number>(12).fill(-1), best: new Array<number>(12).fill(0), tenants: new Array<Tenant | null>(12).fill(null), packs: [], seen: [], album: [], ended: false, begun: false });
export const open = (ctx: Ctx): Kept => load(ctx, fresh());
export const keep = (ctx: Ctx, k: Kept): void => store(ctx, k);

/** Leaves the present home. `all` is how things lie in the next one, the bed among them. */
export function move(k: Kept, all: Put[]): string[] {
  const come = new Set(all.map((p) => p.id)), left = [...k.all.map((p) => p.id), ...k.mouth].filter((id) => id !== 'bed' && !come.has(id)), m = heir(left);
  k.tenants[k.home] = { m, left }; const page = `${k.home}.${m}`; if (!k.album.includes(page)) k.album.push(page); k.sand += left.length * 3; k.home++; k.packs[k.home] = all.filter((p) => p.id !== 'bed').map((p) => p.id);
  Object.assign(k, { all, mouth: [], offers: null, round: 0, waited: 0, sender: null }); return left;
}
/** After the end: moves out from an old shell once more, with what had come along into it. */
export function again(k: Kept, i: number): void {
  const ids = i ? (k.packs[i] ?? []) : []; Object.assign(k, { home: i, all: [bedPlace(SHELLS[i])], mouth: ids, offers: null, round: 0, waited: 0, sender: null, sand: Math.max(k.sand, 6) }); for (let j = i; j < 12; j++) k.tenants[j] = null; k.packs.length = i + 1; k.seen = k.seen.filter((s) => !/^(home|ready)/.test(s) || Number(s.replace(/\D/g, '')) < i);
}
/** The biggest thing left in the first home; its tenant brings it back at the end. */
export const gift = (k: Kept): string | null => [...(k.tenants[0]?.left ?? [])].sort((a, b) => thing(b).cells.length - thing(a).cells.length)[0] ?? null;
/** Something that lived in all twelve homes. */
export const friend = (k: Kept): string | null => (k.packs[1] ?? []).find((id) => Array.from({ length: 11 }, (_, i) => i + 1).every((i) => k.packs[i]?.includes(id)) && k.all.some((p) => p.id === id)) ?? null;
