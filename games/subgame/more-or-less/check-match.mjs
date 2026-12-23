// Plays whole evenings without a picture and checks the rules: node check-match.mjs
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, ctx, next) => next(/^\.\/[a-z]+$/.test(name) ? `${name}.ts` : name, ctx) });
const { Match, worth } = await import('./match.ts'), { DECK, dice, said, told } = await import('./deck.ts'), { blanks, judge } = await import('./judge.ts'), { doodles } = await import('./doodles.ts');
let bad = 0; const must = (ok, what) => { if (!ok) { bad++; console.log('WRONG:', what); } };

const id = (w) => DECK.find((e) => e.en.includes(w)).id;
for (const [text, word, tongue, want] of [['A Cat', 'cat', 'en', 'right'], ['cats', 'cat', 'en', 'right'], ['elefant', 'elephant', 'en', 'close'], ["it's an elephant", 'elephant', 'en', 'right'], ['ネコ', 'cat', 'ja', 'right'], ['猫', 'cat', 'ja', 'right'], ['ねこ', 'cat', 'zh', 'right'], ['きりぎ', 'giraffe', 'ja', 'close'], ['ジェットコスター', 'roller coaster', 'ja', 'right'], ['苹', 'apple', 'zh', 'close'], ['长劲鹿', 'giraffe', 'zh', 'close'], ['小狗', 'dog', 'zh', 'right'], ['icecream', 'ice cream', 'en', 'right'], ['icecreem', 'ice cream', 'en', 'close'], ['dog', 'cat', 'en', 'wrong'], ['ship', 'boat', 'en', 'right'], ['Ｂｕｓ', 'bus', 'en', 'right'], ['鸡', 'egg', 'zh', 'close'], ['bat', 'cat', 'en', 'wrong'], ['car', 'carrot', 'en', 'wrong'], ['', 'cat', 'en', 'wrong'], ['!?', 'cat', 'zh', 'wrong']]) { const r = judge(text, id(word), tongue); must(r === want, `"${text}" for ${word} is ${r}, not ${want}`); }
for (const e of DECK) for (const l of ['en', 'ja', 'zh']) { must(judge(said(e.id, l), e.id, l) === 'right', `${said(e.id, l)} is not its own answer`); must(blanks(e.id, l, 9, 3).includes('_'), `${said(e.id, l)} is told completely`); }
const again = new Map(); for (const e of DECK) for (const l of ['en', 'ja', 'zh']) { const k = l + told(e.id, l); must(!again.has(k), `${k} is there twice`); again.set(k, 1); }
must(doodles(512).every((d) => d.strokes.every((s) => s.p.length <= 480 && s.p.every((v, i) => Math.abs(v) <= (i % 2 ? 200 : 256)))), 'a drawing leaves the sheet');

let games = 0, close = 0; const next = dice(5);
for (let g = 0; g < 400; g++) {
  const n = 2 + (g % 7), way = g % 5 === 4 ? 'table' : 'line', set = { tongue: 'en', mix: g % 3, laps: 1 + (g % 3), seconds: 80, seed: g + 1, way, seats: Array.from({ length: n }, (_, i) => ({ seat: i, cat: i })) };
  const a = new Match(set, 0), b = new Match(set, 0); let t = 0, drawn = 0; const give = (e) => { const r = a.take(e); must(b.take(structuredClone(e)) === r, 'two machines differ'); return r; };
  const choices = a.offers.flat(); if (n * set.laps * 3 <= 75) must(new Set(choices).size === choices.length, 'a word is offered twice');
  for (let i = 0; i < 60000 && a.phase !== 'end'; i++) {
    t += 0.5; const e = a.tend(t); if (e) give(e);
    if (a.phase === 'pass') give({ k: 'ready' });
    if (a.phase === 'pick' && next() < 0.3) { give({ k: 'pick', word: a.choice[Math.floor(next() * 3)], at: t }); drawn++; }
    if (a.phase === 'draw' && next() < 0.02 * (way === 'table' ? 1 : a.guessers.length)) { const s = a.guessers[Math.floor(next() * a.guessers.length)]; if (s !== undefined) give({ k: 'hit', seat: s, at: t }); }
    if (a.phase === 'show' && way === 'table') give({ k: 'go', turn: a.turn, at: t });
    if (g % 11 === 10 && next() < 0.0008) give({ k: 'gone', seat: Math.floor(next() * n), at: t });
  }
  must(a.phase === 'end', `game ${g} does not end`); games++; if (!a.gone.size) must(a.sheets.length === n * set.laps, `game ${g}: ${a.sheets.length} drawings`);
  must(!give({ k: 'hit', seat: 0, at: t }), 'a hit after the end counts'); const p = a.order.map((s) => a.points.get(s)); if (p[0] - p[1] < 60) close++;
}
must(worth(0, true) === 120 && worth(1, false) === 50, 'points');
console.log(`${games} games, ${close} of them close at the end, ${DECK.length} words, ${bad ? `${bad} faults` : 'all right'}`);
process.exit(bad ? 1 : 0);
