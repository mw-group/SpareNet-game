// Plays whole evenings without a picture and checks the rules: node check-match.mjs
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, ctx, next) => next(/^\.\.?\/[a-z]+$/.test(name) ? `${name}.ts` : name, ctx) });
const { Match, worth } = await import('./match.ts'), { deal, dice, learn, listed, said, told } = await import('./deck.ts'), { blanks, judge } = await import('./judge.ts'), { drawing, strokes } = await import('./doodles.ts');
const SHELVES = (await import('./content/words.ts')).default.map(listed), DECK = SHELVES.flat(), PICTURES = (await import('./content/doodles.ts')).default.map(drawing); learn(DECK);
let bad = 0; const must = (ok, what) => { if (!ok) { bad++; console.log('WRONG:', what); } };

const id = (w) => DECK.find((e) => e.en.includes(w)).id;
for (const [text, word, tongue, want] of [['A Cat', 'cat', 'en', 'right'], ['cats', 'cat', 'en', 'right'], ['elefant', 'elephant', 'en', 'close'], ["it's an elephant", 'elephant', 'en', 'right'], ['ネコ', 'cat', 'ja', 'right'], ['猫', 'cat', 'ja', 'right'], ['ねこ', 'cat', 'zh', 'right'], ['きりぎ', 'giraffe', 'ja', 'close'], ['ジェットコスター', 'roller coaster', 'ja', 'right'], ['苹', 'apple', 'zh', 'close'], ['长劲鹿', 'giraffe', 'zh', 'close'], ['小狗', 'dog', 'zh', 'right'], ['icecream', 'ice cream', 'en', 'right'], ['icecreem', 'ice cream', 'en', 'close'], ['dog', 'cat', 'en', 'wrong'], ['ship', 'boat', 'en', 'right'], ['Ｂｕｓ', 'bus', 'en', 'right'], ['鸡', 'egg', 'zh', 'close'], ['bat', 'cat', 'en', 'wrong'], ['car', 'carrot', 'en', 'wrong'], ['', 'cat', 'en', 'wrong'], ['!?', 'cat', 'zh', 'wrong']]) { const r = judge(text, id(word), tongue); must(r === want, `"${text}" for ${word} is ${r}, not ${want}`); }
for (const e of DECK) for (const l of ['en', 'ja', 'zh']) { must(judge(said(e.id, l), e.id, l) === 'right', `${said(e.id, l)} is not its own answer`); must(blanks(e.id, l, 9, 3).includes('_'), `${said(e.id, l)} is told completely`); }
const again = new Map(); for (const e of DECK) for (const l of ['en', 'ja', 'zh']) { const k = l + told(e.id, l); must(!again.has(k), `${k} is there twice`); again.set(k, 1); }
for (const d of PICTURES) must(DECK.some((e) => e.en.join() === d.entry.en.join() && e.ja.join() === d.entry.ja.join() && e.zh.join() === d.entry.zh.join()), `the drawing ${d.entry.en[0]} has another word than the list`);
must(PICTURES.every((d) => strokes(d, 512).every((s) => s.p.length <= 480 && s.p.every((v, i) => Math.abs(v) <= (i % 2 ? 200 : 256)))), 'a drawing leaves the sheet');

let games = 0, close = 0; const next = dice(5);
for (let g = 0; g < 400; g++) {
  const n = 2 + (g % 7), way = g % 5 === 4 ? 'table' : 'line', set = { tongue: 'en', mix: g % 3, laps: 1 + (g % 3), seconds: 80, seed: g + 1, way, seats: Array.from({ length: n }, (_, i) => ({ seat: i, cat: i })) };
  Object.assign(set, deal(SHELVES, set.seed, n * set.laps, set.mix)); must(set.deck.length === new Set(set.offers.flat()).size, 'the deck has other words than are offered');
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
{
  // The bin and the way back; the wrong cat; two players are not always even.
  const seats = [0, 1, 2].map((i) => ({ seat: i, cat: i })), base = { tongue: 'en', mix: 0, laps: 1, seconds: 80, seed: 3 }, line = (n) => ({ c: '#000', w: 5, p: [n, 0, n, 9] });
  const m = new Match({ ...base, way: 'table', seats, ...deal(SHELVES, 3, 3, 0) }, 0); m.take({ k: 'ready' }); m.take({ k: 'pick', word: m.choice[0], at: 1 });
  for (const e of [{ k: 'stroke', s: line(1) }, { k: 'stroke', s: line(2) }, { k: 'clear' }, { k: 'stroke', s: line(3) }, { k: 'undo' }, { k: 'undo' }]) m.take(e);
  must(m.sheet.strokes.length === 2 && m.sheet.strokes[1].p[0] === 2, 'the bin cannot be taken back'); must(m.take({ k: 'undo' }) && m.sheet.strokes.length === 1, 'no step back after the bin');
  m.take({ k: 'hit', seat: 1, at: 21 }); must(m.phase === 'show' && m.points.get(1) > 0 && m.points.get(0) > 0, 'no points'); must(m.take({ k: 'back', turn: 0, at: 30 }), 'the wrong cat stays');
  must(m.phase === 'draw' && m.since === 10 && [...m.points.values()].every((v) => v === 0) && m.sheet.strokes.length === 1, 'the wrong cat keeps something');
  m.take({ k: 'hit', seat: 2, at: 31 }); must(m.points.get(2) > 0 && m.points.get(1) === 0, 'the right cat gets nothing');
  const two = new Match({ ...base, way: 'line', seats: seats.slice(0, 2), ...deal(SHELVES, 3, 2, 0) }, 0);
  two.take({ k: 'pick', word: two.choice[0], at: 0 }); two.take({ k: 'hit', seat: 1, at: 10 }); two.take({ k: 'go', turn: 0, at: 12 }); two.take({ k: 'pick', word: two.choice[0], at: 12 }); two.take({ k: 'hit', seat: 0, at: 62 });
  must(two.points.get(1) > two.points.get(0), 'the quicker of two does not win');
}
must(worth(0, true) === 120 && worth(1, false) === 50, 'points');
console.log(`${games} games, ${close} of them close at the end, ${DECK.length} words, ${bad ? `${bad} faults` : 'all right'}`);
process.exit(bad ? 1 : 0);
