import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, at, next) => next(name.startsWith('./') && !/\.\w+$/.test(name) ? name + '.ts' : name, at) });
const R = await import(process.cwd() + '/rules.ts'), { ISLES } = await import(process.cwd() + '/isles.ts');
ISLES.forEach((o, i) => { const t = Date.now(), s = R.solve(o, R.wrong(o), 3); console.log(i + 1, 'answers', s.length, s[0] && R.marks(o).every((m) => s[0][m] === o.spots[m]), 'days', o.days, 'known', R.tour(o, []), 'shoes', R.tour(o, ['shoes']), 'boat', R.tour(o, ['boat']), Date.now() - t + 'ms'); });
for (let k = 0; k < 5; k++) for (let p = 0; p < 4; p++) { const t = Date.now(); let n = 0, o = null, ds = {}; let got = 0; while (Date.now() - t < 1500) { o = R.draw(k, R.PAGES[p].n, R.offOf(k, p), k * 1e6 + p * 1e5 + n++); if (o) { got++; ds[o.days - 1] = (ds[o.days - 1] ?? 0) + 1; } } console.log('kind', k, 'page', p, 'tries', n, 'got', got, 'days', JSON.stringify(ds)); }
