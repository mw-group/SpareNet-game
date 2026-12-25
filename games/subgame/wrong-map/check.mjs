// Walks every route many times with three kinds of players. node --experimental-strip-types --no-warnings check.mjs [days]
import { Day, ROUTES, tally, reach } from "./map.ts";
const days = +(process.argv[2] ?? 1500), skills = [["new", 0.55, false], ["usual", 0.8, true], ["sharp", 1, true]];
const BOT = 0.75;
ROUTES.forEach((R, i) => {
  const out = [`${i + 1}`.padStart(2), `need ${R.need}`];
  for (const [name, eye, wide] of skills) { const got = [], mine = []; let self = 0, bad = 0; for (let k = 0; k < days; k++) { const d = new Day(R, k * 7 + i * 1000 + 1, 0), lvl = Math.min(3, Math.floor(i / 3)), lamp = Math.min(3, (R.lamp ?? 0) + (i > 8 ? 1 : 0)), bell = i > 9 ? 1 : 0;
      const talk = (q) => { const s = d.answer(q); d.say(s); for (let p = 0; p < d.n; p++) if (d.wantsFlag(p, s)) d.flag(p, s); if (d.wantsBack(s)) d.back(s); }; while (!d.over) { talk(d.ask(d.asker)); d.next(); } for (let b = 0; b < bell; b++) talk(d.ask(0));
      const cells = Array.from({ length: d.size ** 2 }, (_, c) => c), lit = name === "new" ? [] : cells.sort((a, b) => ((a * 7 + k) % 16) - ((b * 7 + k) % 16)).slice(0, lamp), ans = Array.from({ length: d.n }, (_, p) => p ? d.guess(p, BOT) : d.think(0, eye, wide, reach(lvl), lit)[0].h), t = tally(d.wrong, ans, 0); got.push(t.points); mine.push(t.right[0]); if (d.wrong.includes(0)) { bad++; if (ans[0].includes(0)) self++; } }
    const avg = (a) => a.reduce((x, y) => x + y, 0) / a.length; out.push(`${name} ${avg(got).toFixed(0)} pass ${[R.need, ...(process.argv[3] ? [48, 52, 55, 58, 62, 70] : [])].map((v) => (got.filter((g) => g >= v).length / days * 100).toFixed(0)).join('/')}% right ${(avg(mine) * 100).toFixed(0)}% self ${(self / Math.max(1, bad) * 100).toFixed(0)}%`); }
  console.log(out.join(" | "));
});
