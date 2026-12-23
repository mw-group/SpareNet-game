// Plays hundreds of boards by the rules alone and stops at the first thing that is wrong.
//   node games/subgame/minesweeper/check.mjs
import { registerHooks } from 'node:module';

registerHooks({ resolve: (name, from, next) => next(name === './solve' ? './solve.ts' : name, from) });
const { CLOSED, FLAG, Field, SIZES, sane } = await import('./rules.ts');
let seed = 7;
const random = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
const must = (ok, what) => { if (!ok) throw new Error(what); };
const own = [sane({ w: 1, h: 99, mines: 999 }), sane({ w: 40, h: 24, mines: 190 }), sane({ w: 8, h: 8, mines: 0 })];
must(own[0].w === 8 && own[0].h === 24 && own[0].mines === 57, 'own size');
for (const size of [...SIZES, ...own]) {
  let won = 0, lost = 0, pure = 0, slow = 0;
  const cells = size.w * size.h, rounds = size.mines / cells > 0.25 ? 6 : cells > 400 ? 30 : 200;
  for (let n = 0; n < rounds; n++) {
    const f = new Field(size, n % 2 === 0, random), first = Math.floor(random() * cells), t = performance.now();
    while (!f.deal(first, 12)) { /* goes on in the next picture */ }
    slow = Math.max(slow, performance.now() - t);
    must(f.mine.reduce((a, b) => a + b, 0) === size.mines, 'number of mines');
    const m = f.open(first);
    must(m.hit < 0 && f.shown[first] === 0 && m.open.length >= 4, 'the first press opens an area');
    if (f.pure && f.logic) pure++;
    for (let guard = 0; !f.result; guard++) {
      must(guard < 5000, 'no end');
      const a = f.advise();
      if (a.kind === 'safe') { must(!f.mine[a.cell], 'advice opened a mine'); f.open(a.cell); } else if (a.kind === 'mine') { must(f.mine[a.cell], 'advice flagged a safe cell'); f.mark(a.cell, false); } else {
        must(a.kind === 'none', 'a right flag was called wrong');
        must(!(f.pure && f.logic), 'a board without guessing needed a guess');
        f.open(f.shown.findIndex((s) => s === CLOSED));
      }
    }
    const back = Field.from(JSON.parse(JSON.stringify(f.keep())));
    must(back.shown.join() === f.shown.join() && back.mine.join() === f.mine.join(), 'kept and read again');
    if (f.result === 'won') { won++; must(f.rest === 0 && f.least() <= f.clicks, 'fewest presses'); } else { lost++; must(f.mine[f.hit], 'lost without a mine'); }
  }
  console.log(`${size.w}x${size.h} ${size.mines}: won ${won}, lost ${lost}, without guessing ${pure} of ${rounds / 2}, slowest deal ${slow.toFixed(0)} ms`);
}
// A number with its flags opens the rest; with a wrong flag it goes off.
for (const wrong of [false, true]) {
  const f = new Field(SIZES[0], true, random);
  while (!f.deal(40)) { /* */ }
  f.open(40);
  const i = f.shown.findIndex((s, k) => s === 1 && f.round(k).length > 1), all = f.round(i), mine = all.find((j) => f.mine[j]);
  must(f.chord(i) === null, 'opened round a number without flags');
  f.mark(wrong ? all.find((j) => !f.mine[j]) : mine, false);
  const m = f.chord(i);
  must(wrong ? m.hit === mine && f.result === 'lost' : m.hit < 0 && m.open.length >= all.length - 1 && f.shown[mine] === FLAG, 'round a number');
}
console.log('all rules hold');
