// Whole matches without a picture: club against club, and beginners of three kinds against the club.
import { register } from 'node:module';
register('data:text/javascript,' + encodeURIComponent('export async function resolve(s,c,n){return n(/^\\.\\/\\w+$/.test(s)?s+".ts":s,c)}'));
const { Rally } = await import('./rally.ts'), { Score } = await import('./score.ts'), { Hand } = await import('./ai.ts');
let seed = 5; const next = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
const g = () => (next() + next() + next() - 1.5) * 1.6;
/** Somebody at the phone: strikes `late` seconds off, aims roughly. */
class Person { constructor(r, side, late, pace) { Object.assign(this, { r, side, late, pace, n: -1 }); } update() { const r = this.r; if (r.turn !== this.side) return; if (r.phase === 'ready') { if (r.t > 0.6) r.strike(this.side, { aim: g() * 0.5, deep: 0.7, pace: 0.3, top: 0.3, side: 0 }); return; }
  if (this.n !== r.n) { this.n = r.n; this.at = r.path.best - 0.1 + g() * this.late; } if (r.t > this.at) r.strike(this.side, { aim: g() * 0.8, deep: 0.75, pace: this.pace + g() * 0.15, top: 0.35, side: g() * 0.2 }); } }
function match(make) { const r = new Rally(new Score(1, next() < 0.5 ? 0 : 1), next), men = [make(r, 0, 0), make(r, 1, 1)]; if (men[0] instanceof Person) r.ease[0] = [1.6, 1.2, 1][men[1].level]; let t = 0, strokes = [], why = {}; while (r.phase !== 'over' && t < 3000) { for (const m of men) m.update(); r.update(1 / 60); t += 1 / 60; for (const e of r.news) if (e.kind === 'point') { strokes.push(e.count); why[e.why] = (why[e.why] ?? 0) + 1; } r.news = []; } return { p: r.score.sheet[0], w: r.score.winner, t, strokes, why }; }
const say = (name, make, n = 12) => { let a = [], win = 0, time = 0, why = {}, diff = 0; for (let i = 0; i < n; i++) { const m = match(make); a.push(...m.strokes); win += m.w === 0; time += m.t; diff += m.p[0] - m.p[1]; for (const k in m.why) why[k] = (why[k] ?? 0) + m.why[k]; } a.sort((x, y) => x - y);
  console.log(name.padEnd(34), `wins ${win}/${n}  by ${(diff / n).toFixed(1)}  strokes ${(a.reduce((x, y) => x + y, 0) / a.length).toFixed(1)} mean, ${a[a.length >> 1]} middle, ${a[a.length - 1]} longest  ${(time / n / 60).toFixed(1)} min `, JSON.stringify(why)); };
for (const lv of [0, 1, 2]) for (const [who, late, pace] of [['clumsy', 0.22, 0.25], ['normal', 0.12, 0.4], ['good', 0.05, 0.65]]) say(`${who} against strength ${lv}`, (r, s) => (s ? new Hand(r, 1, Math.floor(next() * 4), lv, next) : new Person(r, 0, late, pace)));
for (const lv of [0, 1, 2]) for (let a = 0; a < 4; a++) say(`${a} against the others, strength ${lv}`, (r, s) => new Hand(r, s, s ? (a + 1 + Math.floor(next() * 3)) % 4 : a, lv, next));
