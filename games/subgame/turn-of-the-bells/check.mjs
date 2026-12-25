// node --experimental-transform-types check.mjs : every round of every evening rings every bell once, everybody comes home, and calls are possible.
import { STAGES, Ringing, isHome, plan, whole, wholeStage, weekStage, next, home, slotTime, prizeEnd, GOODS } from './rules.ts';
let bad = 0; const say = (ok, t) => { if (!ok) { bad++; console.log('FAULT', t); } };
let money = 0, sec = 0; STAGES.forEach((s, i) => {
  const r = new Ringing(s), p = plan(s); let path = ''; const seen = {}; let twice = 0; for (;;) { say(new Set(r.order).size === s.n, i + ' twice'); path += r.place() + 1; const k = r.order.join(''); if (r.used.length && r.used.at(-1) !== '-' && seen[k]) twice++; seen[k] = 1; if (p.C.includes(r.at)) say(r.call('C'), i + ' call at ' + r.at); if (p.stop.includes(r.at)) say(r.call('-'), i + ' stop at ' + r.at); if (!r.step()) break; }
  say(isHome(r.order), 'evening ' + (i + 1) + ' does not come home: ' + r.order); say(slotTime(s) > 0.4, 'too tight'); if (s.calls) { const q = new Ringing(s); while (q.step()); say(!isHome(q.order) || q.called < s.calls, 'evening ' + (i + 1) + ' comes home without a call'); } money += s.rows * 0.8 + prizeEnd(i); sec += s.rows * s.span + 12; console.log(String(i + 1).padStart(2), s.n, 'bells', s.rows, 'rounds', (s.rows * s.span / 60).toFixed(1), 'min, slot', slotTime(s).toFixed(2), path, p.C.join(), p.stop.join(), twice ? 'same order again ' + twice : '');
});
console.log('once through', (sec / 60).toFixed(0), 'min, coins', money.toFixed(0), 'of', GOODS.reduce((a, g) => a + g.cost, 0));
for (const n of [5, 6]) { const w = whole(n); let o = home(n); const all = new Set([o.join('')]); w.forEach((p, i) => { o = next(o, 'S' + p); if (i < w.length - 1) { say(!all.has(o.join('')), 'whole twice'); all.add(o.join('')); } }); say(isHome(o), 'whole not home'); console.log('all orders of', n, all.size, 'rounds', w.length, 'parts', w.length / 120); say(wholeStage(n, 0).stage.seq.length === 120, 'part'); }
for (let k = 0; k < 300; k++) { const s = weekStage(k), r = new Ringing(s); while (r.step()); say(isHome(r.order), 'week ' + k); }
console.log(bad ? 'FAULTS ' + bad : 'all well');
