// node check.mjs : every race can be won with room to spare in each of its three skies, never by doing nothing.
import { register } from 'node:module';
register('data:text/javascript,export async function resolve(s,c,n){return s.startsWith(".")&&!/\\.\\w+$/.test(s)?n(s+".ts",c):n(s,c)}', import.meta.url);
const { RACES, draw } = await import('./races.ts'), { SKIES } = await import('./skies.ts'), W = await import('./wind.ts'), only = process.argv[2] ? process.argv[2].split(',').map(Number) : RACES.map((_, i) => i); let bad = 0;
const gearFor = (n) => { const g = { climb: 0, burner: 0, vent: 0, basket: 0 }; for (const k of ['climb', 'burner', 'vent', 'climb', 'basket', 'climb', 'vent', 'burner', 'climb', 'basket', 'vent'].slice(0, n)) g[k]++; return g; };
for (const i of only) for (const s of SKIES[i].seeds) { const sky = draw(RACES[i], s), g = gearFor(RACES[i].parts), low = W.best(sky, g), st = W.still(sky, g), ok = low <= SKIES[i].limit / 1.06 && st > SKIES[i].limit; if (!ok) bad++; console.log(ok ? 'ok ' : 'BAD', i + 1, s, 'best', low.toFixed(1), 'limit', SKIES[i].limit, 'medal', (SKIES[i].limit * 0.92).toFixed(1), 'drifting', st.toFixed(0)); }
process.exit(bad ? 1 : 0);
