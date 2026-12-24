// node --experimental-transform-types check-nights.mjs [runs] : three kinds of hands play the twenty nights.
import { readFileSync, writeFileSync, mkdtempSync } from 'node:fs'; import { tmpdir } from 'node:os';
const d = mkdtempSync(tmpdir() + '/s'); writeFileSync(d + '/rules.ts', readFileSync(new URL('./rules.ts', import.meta.url))); const { Night, NIGHTS } = await import(d + '/rules.ts');
const runs = +(process.argv[2] ?? 200), g = () => Math.sqrt(-2 * Math.log(1 - Math.random())) * Math.cos(6.283 * Math.random());
const WHO = { good: [.03, .04, .85, .1], usual: [.05, .07, .75, .2], new: [.075, .11, .62, .35], 'usual, always 7 % slower': [.05, .07, .07, 0, 'flat'], 'usual, never looks at the fist': [.05, .07, .75, 0, 'one'], 'wild tapping': [.3, 0, 0, 0, 'flat'], 'never slower': [.05, .07, 0, 0, 'flat'] };
export function play(no, [shake, lead, dare, miss, blind], tries) {
  const n = new Night(NIGHTS[no], Math.random), easier = Math.max(.72, 1 - tries * .012); shake *= easier; lead *= easier; let next = .3, led = 0, first = true, swaps = 0;
  for (let t = 0; t < 200 && (n.state === 'wait' || n.state === 'on'); t += 1 / 60) {
    if (first) { n.pat(); first = false; next = n.h * (1 + g() * shake); continue; }
    for (const e of n.step(1 / 60)) if (e.kind === 'noise') led = 3;
    if (n.t - n.last < next) continue; n.pat(); swaps++;
    let seen = n.fist; if (Math.random() < miss) seen += Math.random() < .5 ? -.42 : .42; seen = Math.max(.35, Math.min(2.6, seen));
    let more = blind === 'flat' ? dare : blind === 'one' ? dare * n.def.base : seen < .6 ? 0 : dare * n.def.base * seen; if (n.pats < 3) more = 0; more = Math.min(more, Math.max(0, n.goal * 1.03 / n.h - 1));
    let y = n.h * (1 + more); if (led) { y *= 1 - lead; led--; } const s = n.def.special === 'swap' && swaps % 5 === 0 ? shake * 1.5 : shake; next = y * (1 + g() * s);
  }
  return n;
}
for (const [name, w] of Object.entries(WHO)) {
  const tot = [], per = NIGHTS.map(() => 0); let sec = 0, dead = 0, patch = 0;
  for (let r = 0; r < (name.includes('wild') || name.includes('never slower') ? 3 : runs); r++) { let k = 0; for (let i = 0; i < 20; i++) for (;;) { const n = play(i, w, k++); per[i]++; sec += n.t + 10; patch += n.patches; if (n.state === 'asleep') break; if (k > 900) { dead++; break; } if (dead) break; } tot.push(k); }
  const m = tot.reduce((a, b) => a + b) / tot.length; console.log(name.padEnd(32), dead ? 'never gets through' : `nights ${m.toFixed(1)} most ${Math.max(...tot)} minutes ${(sec / tot.length / 60).toFixed(0)} patches ${(patch / tot.length).toFixed(0)}  ` + per.map((v) => (v / tot.length).toFixed(1)).join(' '));
}
