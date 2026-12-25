// Pass the Face On: what players reach who trust one witness, know half of the habits, or know all.
//   node --experimental-strip-types --no-warnings check.mjs
import { registerHooks } from "node:module";
registerHooks({ resolve: (s, c, next) => next(s.startsWith(".") && !/\.\w+$/.test(s) ? s + ".ts" : s, c) });
const R = await import("./rules.ts"), N = 3000, r = R.dice(99);
console.log("no need | none half all | pass% none half 75% all");
R.CASES.forEach((c, i) => { const col = [0, 0.5, 0.75, 1].map((k) => { let s = 0, ok = 0; for (let n = 0; n < N; n++) { const v = R.guess(R.affair(c, n * 17 + i, R.anyFace(R.dice(n + 5))), k, r); s += v; ok += v >= c.need; } return [s / N, 100 * ok / N]; }); console.log(String(i + 1).padStart(2), c.need, "|", [0, 1, 3].map((k) => col[k][0].toFixed(0)).join(" "), "|", col.map((q) => q[1].toFixed(0)).join(" ")); });
