// Proves the numbers of the prompt: the most tickets in one walk, every door can be opened, and how people fare who look one or two towns ahead.
// node games/subgame/talked-about/check-doors.mjs
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import { stripTypeScriptTypes } from 'node:module';
const here = path.dirname(fileURLToPath(import.meta.url));
const { TOWNS, LAST, best, after, worth, opens, wayTo } = await import('data:text/javascript,' + encodeURIComponent(stripTypeScriptTypes(fs.readFileSync(path.join(here, 'rules.ts'), 'utf8'), { mode: 'transform' })));
let wrong = 0; const say = (ok, ...x) => { if (!ok) wrong++; console.log(ok ? 'ok   ' : 'WRONG', ...x); };
const zero = [0, 0, 0], top = best(0, zero);
say(top.sum === 39, 'most tickets in one walk', top.sum);
// The walk written in the prompt: deed, teller.
const walk = [[1, 0], [1, 0], [1, 0], [0, 1], [0, 1], [1, 1], [2, 2], [3, 2], [3, 1]], got = []; let n = zero;
walk.forEach(([d, t], i) => { n = after(i, n, d, t); got.push(worth(TOWNS[i + 1], n)); });
say(got.join() === '2,2,4,5,3,5,6,6,6', 'the walk of the prompt gives', got.join());
let shut = 0; for (let t = 1; t <= LAST; t++) for (let d = 0; d < 3; d++) if (!wayTo(0, zero, t, d)) shut++;
say(shut === 0, 'doors that never open', shut);
// All names one can arrive with at each town.
let set = new Set([zero.join()]); const all = [set];
for (let t = 0; t < LAST; t++) { const next = new Set(); for (const k of set) { const m = k.split(',').map(Number); TOWNS[t].deeds.forEach((_d, i) => TOWNS[t].tellers.forEach((_x, j) => next.add(after(t, m, i, j).join()))); } set = next; all.push(set); }
const far = [...all[4]].filter((k) => wayTo(4, k.split(',').map(Number), 5, 2)).length;
say(all[4].size === 92 && far === 13, 'names possible at town 5', all[4].size, 'of them can still open the far door', far);
const people = (look, rounds = 4000) => { let sum = 0, low = 99, high = 0; for (let r = 0; r < rounds; r++) { let m = zero, s = 0; for (let t = 0; t < LAST; t++) { const list = []; TOWNS[t].deeds.forEach((_d, i) => TOWNS[t].tellers.forEach((_x, j) => { const a = after(t, m, i, j); list.push([look === 0 ? 0 : worth(TOWNS[t + 1], a) + (look > 1 ? best(t + 1, a, look - 1).sum : 0), a]); })); const v = Math.max(...list.map((x) => x[0])), pick = list.filter((x) => x[0] === v); m = pick[Math.floor(Math.random() * pick.length)][1]; s += worth(TOWNS[t + 1], m); } sum += s; low = Math.min(low, s); high = Math.max(high, s); } return [+(sum / rounds).toFixed(1), low, high]; };
const two = people(2), one = people(1), none = people(0);
say(Math.abs(two[0] - 34) < 1.5, 'looks two towns ahead', ...two); say(Math.abs(one[0] - 26) < 1.5, 'looks one town ahead', ...one); say(Math.abs(none[0] - 10.7) < 1, 'does not look', ...none);
// Three walks that open everything.
const open = new Set(), sums = [];
for (let w = 0; w < 6 && open.size < 27; w++) { let m = zero; const memo = new Map(), value = (t, a) => TOWNS[t].doors.reduce((s, d, i) => s + (opens(d, a) && !open.has(t * 3 + i) ? d.tickets : 0), 0); for (let t = 0; t < LAST; t++) { const b = best(t, m, 99, value, memo); m = after(t, m, b.deed, b.teller); TOWNS[t + 1].doors.forEach((d, i) => { if (opens(d, m)) open.add((t + 1) * 3 + i); }); memo.clear(); } sums.push([...open].reduce((s, k) => s + (k % 3) + 1, 0)); }
say(sums.join() === '39,49,54', 'tickets after each of the fewest walks', sums.join());
console.log('wrong', wrong);
