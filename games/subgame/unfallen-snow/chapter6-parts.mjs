#!/usr/bin/env node
// Puts chapter 6 and the epilogue into the shared files. Can be deleted afterwards.
//
//   node games/subgame/unfallen-snow/chapter6-parts.mjs [folder]        without a folder: its own
//
// Every old text must stand in its file exactly once, or nothing at all is written.
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
const dir = process.argv[2] ?? fileURLToPath(new URL('.', import.meta.url));

const EDITS = {
  'chapters.ts': [
    [`import { CHAPTER5 } from './chapter5';\n`, `import { CHAPTER5 } from './chapter5';\nimport { CHAPTER6, CHAPTER7 } from './chapter6';\n`],
    [`CHAPTER4, CHAPTER5];`, `CHAPTER4, CHAPTER5, CHAPTER6, CHAPTER7];`],
    [`/** The hand that holds the other one (hold.ts). */`, `/** The last trial, which is held and not won (hold.ts). */`],
    [`  things: Thing[];\n  ways?: Way[];`, `  /** It is snowing here since this holds; the event itself lets it begin with { snow }. */
  snowWhen?: When;
  /** A picture that hangs over the place while this holds, and rises out of sight afterwards. */
  over?: { pic: string; y: number; when: When };
  things: Thing[];\n  ways?: Way[];`],
  ],
  'chapter5.ts': [[`{ dark: 1 }, { end: true },`, `{ dark: 1 }, { go: 'stairs', at: 120 },`]],
  'chapter4.ts': [[
    `['corvin', 'Every tenth year, one child goes up Mount Hush and stays with Winter. So that he keeps the snow gentle. It is a very old arrangement.', '十年に一度、子どもがひとり默山へ登り、冬のそばに残る。雪を、おだやかにしてもらうために。たいへん古い取り決めです。', '每十年，要有一个孩子上默山，留在冬的身边，这样他才会让雪下得温和。这是很老的规矩了。'],`,
    `['corvin', 'The old books say: when the winters turn bad, one child goes up Mount Hush and stays with Winter. Nobody living had ever seen it done. Then the winters turned bad.', '古い書物に、こうあります。冬が荒れたら、子どもがひとり默山へ登り、冬のそばに残る。見たことのある者は、もういませんでした。そこへ、冬が荒れだしたのです。', '老书上写着：冬天变坏了，就要有一个孩子上默山，留在冬的身边。活着的人谁也没见过。后来，冬天真的变坏了。'],`,
  ]],
  'words.ts': [[`toBeText: ['This is`, `fin: ['The End', 'おしまい', '完'], toBeText: ['This is`]],
  'foes.ts': [[`\n  },\n};`, `\n  },
  // ───────── chapter 6 ─────────
  sledge: {
    name: ['One More Ride', 'あと一回のそり', '再滑一次'], promise: ['"One more ride, and then we\\'ll go in."', '「あと一回すべったら、帰ろうね」', '“再滑一次，滑完就回家。”'],
    hp: 105, pic: 'f-sledge', tall: 130, xp: 2, coins: 10,
    moves: [{ k: 'hit', n: 17, at: 'strong' }, { k: 'rest' }, { k: 'hit', n: 11, at: 'all' }],
  },
  shovel: {
    name: ['Early Shovel', '早起きの雪かき', '早起的雪铲'], promise: ['"I\\'ll have it cleared before you\\'re up."', '「起きるまえに、雪かきしておくよ」', '“你起床以前，我就把雪扫好。”'],
    hp: 135, pic: 'f-shovel', tall: 220, xp: 3, coins: 14,
    moves: [{ k: 'guard', n: 18 }, { k: 'hit', n: 20, at: 'turn' }, { k: 'word', rounds: 2, want: 62, say: ['"Before you\\'re up."', '「起きるまえに」', '“你起床以前。”'], then: { all: 20 } }],
  },
  strand: {
    name: ['Loose Strand', 'ちぎれ縄', '断股'], promise: ['"…and then I\\'ll… you\\'ll see… always…"', '「……したら、きっと……いつか……」', '“……等我……一定……到时候……”'],
    hp: 88, pic: 'f-strand', tall: 120, lift: 34, xp: 2, coins: 7,
    moves: [{ k: 'hit', n: 14, at: 'turn' }, { k: 'snag', n: 1 }, { k: 'hit', n: 16, at: 'weak' }],
  },
  greatrope: {
    name: ['The Great Rope', '大綱', '巨绳'], promise: ['"I get up at three." "I\\'ll never forgive you." "I\\'ll mend your gloves."', '「三時に起きるよ」「ぜったい許さない」「手袋、つくろっておくね」', '“我三点起床。”“我永远不原谅你。”“手套我给你补好。”'],
    hp: 760, pic: 'f-greatrope', tall: 370, xp: 14, coins: 0, boss: true, memory: 'm-rope',
    told: ['Somebody still gets up at three. Somebody still hasn\\'t forgiven her sister, and goes to tell her so every morning. And those gloves have been mended four times. You aren\\'t a rope. You are all of theirs.', 'いまも、三時に起きてるよ。いまも許してなくて、毎朝そう言いに行ってる。手袋は、もう四回つくろってある。あなたは、綱じゃない。みんなの、ひもだよ。', '有人现在还是三点起床。有人到现在还没原谅姐姐，每天早上都要去告诉她一声。那双手套已经补过四回了。你不是一根大绳，你是大家的绳子。'],
    moves: [
      { k: 'hit', n: 14, at: 'all' }, { k: 'snag', n: 2 }, { k: 'hit', n: 25, at: 'turn' },
      { k: 'word', rounds: 3, want: 180, say: ['"Till… tomorrow… for ever…"', '「マタ……アシタ……ズット……」', '“等……明天……永远……”'], then: { all: 34 } },
      { k: 'hit', n: 16, at: 'all' }, { k: 'hit', n: 28, at: 'strong' }, { k: 'guard', n: 28 }, { k: 'mend', n: 30 }, { k: 'hit', n: 22, at: 'weak' },
    ],
  },
};`]],
  'look.ts': [
    [`  // Things of the interface; the plates`, `  // Chapter 6 and the epilogue.
  'bg-stairs': [2160, 720], 'bg-corridor': [2160, 720], 'bg-hut': [1440, 720], 'bg-summit': [1440, 720], 'bg-white': [2160, 720], 'bg-attic': [1440, 720], 'bg-autumn': [2160, 720],
  'h-saya': [180, 296], 'boot-saya': [52, 58], 'n-winter': [200, 360], 'n-pellrest': [220, 300],
  'p-winter': [360, 420], 'p-winter-glad': [360, 420], 'p-corvin-sad': [360, 420], 'p-saya-glad': [360, 420],
  'f-sledge': [210, 150], 'f-shovel': [150, 240], 'f-strand': [180, 130], 'f-greatrope': [400, 360], 'x-snow': [1400, 460], 'x-newknot': [150, 150],
  // Things of the interface; the plates`],
    [`/^(bg-|n-|f-|p-|h-|boot-|wrist)/`, `/^(bg-|n-|f-|p-|h-|x-|boot-|wrist)/`],
    [`'h-pell': { apart: 34, over: 30 },`, `'h-pell': { apart: 34, over: 30 }, 'h-saya': { apart: 22, over: 26 },`],
  ],
  'walk.ts': [
    [`import { GOODS } from './goods';\n`, `import { GOODS } from './goods';\nimport { hold, holdPics } from './hold';\n`],
    [`import type { HeroId } from './rules';\n`, `import { newword } from './newword';\nimport type { HeroId } from './rules';\n`],
    [`  const out = new Set<string>([p.pic]);\n`, `  const out = new Set<string>([p.pic]);\n  if (p.over) out.add(p.over.pic);\n`],
    [`      else if ('thread' in s) out.add('wrist');\n`, `      else if ('thread' in s) out.add('wrist');\n      else if ('hold' in s) holdPics(g).forEach((n) => out.add(n));\n      else if ('newword' in s) { out.add('p-winter'); out.add('x-newknot'); }\n`],
    [`  private ground: Actor | null = null;\n`, `  private ground: Actor | null = null;\n  private above: Actor | null = null;\n`],
    [`    this.snow = 0;\n`, `    this.snow = p.snowWhen && holds(p.snowWhen, (f) => has(g, f)) ? 3 : 0;\n`],
    [`    this.back.clear();\n    this.signs.clear();\n`, `    this.back.clear();\n    this.above = null;\n    this.signs.clear();\n`],
    [`    const should = (t: Thing)`, `    const o = this.place.over, hangs = !!o && holds(o.when, (f) => has(g, f)), up = this.above;
    if (o && hangs && !up) this.above = this.back.add(s.pic(o.pic, 0, o.y, L.air - 2, 1.06));
    else if (up && !hangs) { const y = up.y; this.above = null; void s.run(5, (k) => { if (up.alive) up.y = y + 420 * k * k; }); }
    const should = (t: Thing)`],
    [`    else if ('shop' in x) await openShop(s, g, x.shop);\n`, `    else if ('shop' in x) await openShop(s, g, x.shop);
    else if ('hold' in x) { this.play('last'); this.hide(true); await hold(s, g); this.hide(false); this.play(null); }
    else if ('newword' in x) await newword(s);\n`],
    // The epilogue has a name and no number.
    [`h.add(s.text(0, 66, s.say('chapter', n), 30, GOLD, L.talk))`, `h.add(s.text(0, 66, n < CHAPTERS.length ? s.say('chapter', n) : '', 30, GOLD, L.talk))`],
    [`  /** As far as the story goes for now. */\n`, `  /** The end of the story, or as far as it goes for now. */\n`],
    [`    await this.dark(0.8);\n    const h = new Heap();\n    h.add(s.sign(0, 70, s.say('toBe'), 56, CREAM, L.talk));\n    h.add(s.text(0, -6, s.say('toBeText'), 28, CREAM, L.talk));\n`,
      `    const h = new Heap(), fin = has(g, 'fin');
    await this.dark(fin ? 2.4 : 0.8);
    if (fin) {
      const a = [h.add(s.sign(0, 96, s.say('title'), 76, CREAM, L.talk)), h.add(s.box(0, 24, 420, 3, THREAD, L.talk)), h.add(s.text(0, -24, s.say('fin'), 30, CREAM, L.talk))];
      await s.run(1.6, (k) => a.forEach((v) => { v.alpha = k; }));
      await s.wait(2);
    } else {
      h.add(s.sign(0, 70, s.say('toBe'), 56, CREAM, L.talk));
      h.add(s.text(0, -6, s.say('toBeText'), 28, CREAM, L.talk));
    }\n`],
  ],
  'main.ts': [['note: `${s.say(\'chapter\', g.chapter)}  ·  ', 'note: `${g.chapter < CHAPTERS.length ? s.say(\'chapter\', g.chapter) : s.line(CHAPTERS[g.chapter - 1].name)}  ·  ']],
  'check-story.mjs': [[`else if (s.shop || s.walk) row = 0;`, `else if (s.shop || s.walk || s.hold || s.newword) row = 0;`]],
};

const out = {}, bad = [];
for (const [file, list] of Object.entries(EDITS)) {
  let t = readFileSync(join(dir, file), 'utf8');
  list.forEach(([a, b], i) => {
    if (t.includes(b)) return;
    const n = t.split(a).length - 1;
    if (n !== 1) bad.push(`${file}, part ${i + 1}: the old text stands there ${n} times: ${a.slice(0, 70)}`);
    else t = t.replace(a, () => b);
  });
  out[file] = t;
}
if (bad.length) { console.error(bad.join('\n') + '\nnothing written'); process.exit(1); }
for (const [file, t] of Object.entries(out)) writeFileSync(join(dir, file), t);
console.log(`${Object.keys(out).length} files done`);
