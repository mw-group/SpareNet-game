// node --experimental-transform-types check-days.mjs   proves the sums against the machine's own calendar and measures every lesson
import { ask, daily, daysIn, GUESTS, guestAsk, leap, LESSONS, mod7, pinOf, PINS, road, steps, weekday, yearDay, years, MONTH_PRICE, COVER, OWN, OWN_MOST, GUEST_PAY, EXAM, EXAM_NEED, sumOf } from './rules.ts';
let bad = 0, n = 0; const no = (...a) => { bad++; if (bad < 20) console.log('WRONG', ...a); }, real = (y, m, d) => (new Date(Date.UTC(y, m - 1, d)).getUTCDay() + 6) % 7;
for (let y = 1900; y < 2100; y++) {
  for (let m = 1; m < 13; m++) { if (real(y, m, pinOf(y, m)) !== yearDay(y)) no('pin', y, m); if (daysIn(y, m) !== new Date(Date.UTC(y, m, 0)).getUTCDate()) no('length', y, m);
    for (let d = 1; d <= daysIn(y, m); d++) { n++; const q = { y, m, d }, r = road(q); if (weekday(q) !== real(y, m, d)) no('day', q); if (Math.abs(r.days) > 3 || r.from + r.weeks * 7 + r.days !== d) no('road', q); if (mod7(yearDay(y) + r.days) !== real(y, m, d)) no('road end', q); } }
  const s = sumOf(y); if (mod7(s.base + s.left) !== yearDay(y)) no('sum', y);
  for (let b = Math.max(1900, y - 13); b < Math.min(2100, y + 14); b++) if (mod7(yearDay(y) + years(y, b).reduce((a, k) => a + k.add, 0)) !== yearDay(b)) no('years', y, b);
}
console.log(n, 'days,', bad, 'wrong');
for (const now of [2024, 2026, 2027, 2028, 2040]) for (let l = 0; l < 12; l++) {
  let sum = 0, k = 0, months = new Set(), same = 0;
  for (let t = 0; t < 700; t++) { const last = []; for (let i = 0; i < 6; i++) { const q = ask(l, i, now, last, Math.random); if (q.d < 1 || q.d > daysIn(q.y, q.m) || q.y < 1900 || q.y > 2099) no('ask', l, q); if (l < 7 && l !== 5 && q.y !== now) no('year too early', l, q); if (new Set(LESSONS[l].months).size > 5 && last.some((o) => o.m === q.m)) same++; last.push(q); sum += steps(q, now); k++; months.add(q.m); } }
  if (now === 2026) console.log('lesson', l + 1, 'steps', (sum / k).toFixed(1), 'ring', LESSONS[l].ring, 's =', ((sum / k) * 60 / LESSONS[l].ring).toFixed(1), 'a minute; months', [...months].sort((a, b) => a - b).join(' '), same ? 'SAME MONTH ' + same : '');
}
for (let d = 1; d < 13; d++) for (let t = 0; t < 200; t++) { const q = daily(d, Array.from({ length: 12 }, Math.random), 2026, Math.random); if (q.length !== 3) no('daily'); if (d < 7 && q.some((o) => !LESSONS.slice(0, d).some((l) => l.months.includes(o.m)))) no('daily asks what nobody taught', d, q); }
console.log('guests', GUESTS.length, GUESTS.map((_, i) => { const q = guestAsk(i, 2026); return `${q.y}/${q.m}/${q.d} ${'一二三四五六日'[weekday(q)]}`; }).join(', '));
const earn = LESSONS.reduce((a, l) => a + l.pay, 0) + GUESTS.length * GUEST_PAY, cost = COVER + MONTH_PRICE.reduce((a, b) => a + b, 0) + OWN * OWN_MOST; console.log('papers earned', earn, 'to spend', cost); if (earn < cost) no('money');
for (const p of [0.8, 0.9, 0.95]) { let once = 0, two = 0; const N = 40000; for (let i = 0; i < N; i++) { let r = 0; for (let k = 0; k < EXAM; k++) if (Math.random() < p) r++; if (r >= EXAM_NEED) once++; let s = r; for (let k = r; k < EXAM; k++) if (Math.random() < p) s++; if (s >= EXAM_NEED) two++; } console.log('exam at', p, 'first go', (once / N).toFixed(2), 'after asking the wrong ones again', (two / N).toFixed(3)); }
console.log(PINS.join(' '), leap(1900)); console.log(bad ? 'FAULTS ' + bad : 'ALL RIGHT'); process.exit(bad ? 1 : 0);
