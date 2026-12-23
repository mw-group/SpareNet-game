// Questions of the three years of lower secondary school (years 7 to 9 in the program).
import { f, put, s, year, type Fig, type Kind } from './ask-kit';
import { br, fr, gcd, num, poly } from './maths';

export const LOWER: Kind[] = [];
const y7 = year(LOWER, 7), y8 = year(LOWER, 8), y9 = year(LOWER, 9);

// ───────── Year 7 ─────────
y7('negadd', ['Below nought', '正負のたし算・ひき算', '正负数加减'], ['Walk along the number line. Minus a minus turns into plus.', '数直線の上を進もう。負の数をひくと、たし算になる。', '在数轴上走。减去负数就是加。'], (d, l) => {
  const n = 5 + 4 * l, a = d.int(-n, n) || -3, b = -d.int(2, n), minus = d.chance(0.5), r = minus ? a - b : a + b;
  return put(d, [f(`${num(a)}${minus ? '-' : '+'}${br(b)}=_`)], r, [minus ? a + b : a - b, -r, Math.abs(a) - b, r + 1], [`${a}${minus ? '-' : '+'}${br(b)}=${a}${minus ? '+' : '-'}${-b}`, `${a}${minus ? '+' : '-'}${-b}=${r}`]);
});
y7('negmul', ['Signs when multiplying', '正負のかけ算・わり算', '正负数乘除'], ['Equal signs give plus, different signs give minus.', '同じ符号なら ＋、ちがう符号なら －。', '同号得正，异号得负。'], (d, l) => {
  const a = -d.int(2, 7 + l), b = d.int(2, 9) * (d.chance(0.5) ? -1 : 1), c = l > 1 ? -d.int(2, 3) : 0;
  if (c) return put(d, [f(`${br(a)}*${br(b)}*${br(c)}=_`)], a * b * c, [-a * b * c, a * b + c, a * b], [`${br(a)}*${br(b)}=${a * b}`, `${br(a * b)}*${br(c)}=${a * b * c}`]);
  return d.chance(0.5) ? put(d, [f(`${br(a)}*${br(b)}=_`)], a * b, [-a * b, a + b, a * b + a], [`${br(a)}*${br(b)}=${a * b}`]) : put(d, [f(`${br(a * b)}:${br(b)}=_`)], a, [-a, a * b - b, a - 1], [`${br(a)}*${br(b)}=${a * b}`]);
});
y7('linear', ['Equations', '一次方程式', '一元一次方程'], ['Do the same on both sides until x stands alone.', '両辺に同じことをして、x だけにしよう。', '两边做同样的运算，直到只剩 x。'], (d, l) => {
  const x = d.int(-3 * l, 8) || 2, a = d.int(2, 5 + l), b = d.int(-9, 9) || 4, c = l > 1 ? d.int(1, a - 1) : 0, eq = `${poly([a, b])}=${c ? poly([c, a * x + b - c * x]) : num(a * x + b)}`;
  return put(d, [f(eq), s('solveX')], x, [-x, x + 1, x - 1, a * x], a - c === 1 ? [`${poly([a, 0])}-${poly([c, 0])}=x`, `x=${x}`] : [`${poly([a - c, 0])}=${(a - c) * x}`, `x=${x}`], { env: { x }, claim: { solve: eq, pick: 'only' } });
});
y7('subst', ['Putting a number in', '式の値', '代入求值'], ['Put the number in brackets where x stands.', 'x のところに、かっこをつけて数を入れよう。', '把数加上括号，放到 x 的位置。'], (d, l) => {
  const x = d.int(-5, -2), a = d.int(2, 4 + l), b = d.int(-9, 9) || 5;
  if (l > 1 && d.chance(0.6)) return put(d, [f(poly([1, 0, b])), s('when', x)], x * x + b, [-x * x + b, 2 * x + b, x * x - b], [`${br(x)}^2=${x * x}`, `${x * x}+${br(b)}=${x * x + b}`], { env: { x } });
  return put(d, [f(poly([a, b])), s('when', x)], a * x + b, [-a * x + b, a * x - b, a + x + b], [`${a}*${br(x)}=${a * x}`, `${a * x}+${br(b)}=${a * x + b}`], { env: { x } });
});
y7('negpow', ['Powers and signs', '累乗と符号', '乘方和符号'], ['With brackets the minus is multiplied too. Without them it waits outside.', 'かっこがあればマイナスごとかける。なければ、かけたあとにマイナスをつける。', '有括号时负号也要一起乘，没有括号时先乘方，再添负号。'], (d, l) => {
  const a = d.int(2, 3 + l), n = l > 1 ? d.int(2, 3) : 2, inside = d.chance(0.5), r = inside ? (-a) ** n : -(a ** n), left = inside ? `(-${a})^${n}` : `-${a}^${n}`;
  return put(d, [f(`${left}=_`)], r, [-r, -a * n, a * n], [inside ? `${left}=${Array(n).fill(`(-${a})`).join('*')}` : `${left}=-(${Array(n).fill(a).join('*')})`, `${left}=${r}`]);
});
y7('collect', ['Like terms', '同類項をまとめる', '合并同类项'], ['Put x to x and numbers to numbers. A minus turns every sign in the bracket.', 'x は x どうし、数は数どうし。かっこの前のマイナスは全部の符号を変える。', 'x 和 x 合并，数和数合并。括号前的负号会改变里面每一项的符号。'], (d) => {
  const a = d.int(3, 9), b = d.int(1, 9), c = d.int(1, a - 1), e = d.int(1, 9), q = `${poly([a, b])}-(${poly([c, e])})`, cx = poly([c, 0]);
  return put(d, [f(`${q}=_`)], poly([a - c, b - e]), [poly([a - c, b + e]), poly([a + c, b - e]), poly([a - c + 1, b - e]), poly([a - c, b - e + 2])], [`${q}=${poly([a, b])}-${cx}-${e}`, `${a}x-${cx}=${poly([a - c, 0])}`]);
});

// ───────── Year 8 ─────────
y8('system', ['Two equations', '連立方程式', '二元一次方程组'], ['Add the equations so that one letter disappears.', '2つの式をたして、文字を1つ消そう。', '把两个式子相加，消去一个字母。'], (d, l) => {
  const x = d.int(1, 5 + l), y = d.int(1, 5 + l), a = l > 1 ? d.int(2, 4) : 1, p = `${poly([a, 0])}+y=${a * x + y}`, q = `x-y=${x - y}`, want = d.pick(['x', 'y'] as const), r = want === 'x' ? x : y;
  return put(d, [f(p), f(q), s(want === 'x' ? 'wantX' : 'wantY')], r, [want === 'x' ? y : x, x + y, r + 1], [`${a + 1}x=${(a + 1) * x}`, `x=${x}`, `y=${y}`], { env: { x, y }, claim: { both: [p, q], want } });
});
y8('slope', ['Slope of a line', '直線の傾き', '直线的斜率'], ['How far up, divided by how far to the right.', 'y の増えた分 ÷ x の増えた分。', '纵向变化除以横向变化。'], (d, l) => {
  const m = d.int(-3, 3) || 2, run = d.int(2, 3 + l), x = d.int(-3, 2), y = d.int(-3, 4), v = y + m * run, w = x + run;
  return put(d, [s('slope', x, y, w, v)], m, [-m, fr(1, m), m * run, m + 1, m - 1], [`frac(${v}-${br(y)},${w}-${br(x)})=frac(${m * run},${run})`, `frac(${m * run},${run})=${m}`], { claim: { line: [x, y, w, v] } });
});
y8('polygon', ['Angles of a polygon', '多角形の内角', '多边形内角和'], ['Cut it into triangles from one corner: two fewer than corners.', '1つの頂点から三角形に分けると、頂点の数より2つ少ない。', '从一个顶点切成三角形，个数比顶点少 2。'], (d, l) => {
  const n = d.int(5, 8 + 2 * l);
  return put(d, [s('polygon', n)], 180 * (n - 2), [180 * n, 180 * (n - 1), 180 * (n - 3), 360], [`${n}-2=${n - 2}`, `180*${n - 2}=${180 * (n - 2)}`], { claim: { polygon: n } });
});
y8('powers', ['Multiplying powers', '単項式のかけ算・わり算', '幂的乘除'], ['Times: add the small numbers. Divide: subtract them.', 'かけ算は指数をたす。わり算は指数をひく。', '相乘时指数相加，相除时指数相减。'], (d, l) => {
  const a = d.int(2, 4 + l), b = d.int(2, 3 + l), p = d.int(2, 5), q = d.int(2, 5), t = (n: number, e: number): string => poly([n, ...Array(e).fill(0)]);
  if (d.chance(0.55)) return put(d, [f(`${p}x^${a}*${q}x^${b}=_`)], t(p * q, a + b), [t(p * q, a * b), t(p + q, a + b), t(p * q, a + b + 1), t(p + q, a * b), t(p * q + 1, a + b), t(p * q + 2, a + b)], [`${p}*${q}=${p * q}`, `x^${a}*x^${b}=x^(${a}+${b})`]);
  return put(d, [f(`${p * q}x^${a + b}:(${p}x^${b})=_`)], t(q, a), [t(q, a + 2 * b), t(p * q - p, a), t(q, a + 1), t(q + 1, a)], [`${p * q}:${p}=${q}`, `x^${a + b}:x^${b}=x^(${a + b}-${b})`]);
});
y8('dice', ['Two dice', 'さいころの確率', '骰子的概率'], ['Count the pairs that fit, out of 36.', '36 通りのうち、あてはまる組を数えよう。', '在 36 种情况里，数一数符合的。'], (d) => {
  const t = d.int(2, 12), n = 6 - Math.abs(7 - t);
  return put(d, [s('dice', t)], fr(n, 36), [fr(1, 11), fr(n + 1, 36), fr(n + 2, 36), fr(n, 12), fr(1, 6)], ['6*6=36', ...(gcd(n, 36) > 1 ? [`frac(${n},36)=${fr(n, 36)}`] : [])], { claim: { dice: t } });
});
y8('median', ['Median', '中央値', '中位数'], ['Put the numbers in order and take the middle one.', '小さい順に並べて、真ん中を見よう。', '从小到大排好，取中间那个。'], (d, l) => {
  const n = l > 2 ? 6 : 5, pool = d.shuffle([2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19]).slice(0, n), up = [...pool].sort((a, b) => a - b), m = n % 2 ? up[2] : (up[2] + up[3]) / 2;
  return put(d, [s('median'), f(`list(${pool.join(',')})`)], num(m), [pool[2], up[1], up[3], up[4], up[0]], [`list(${up.join(',')})`, ...(n % 2 ? [] : [`(${up[2]}+${up[3]}):2=${num(m)}`])], { claim: { list: pool, want: 'median' } });
});
y8('linfun', ['Linear functions', '一次関数', '一次函数'], ['Put the x in and work it out.', 'x の値を入れて計算しよう。', '把 x 代入算一算。'], (d, l) => {
  const a = d.int(-3 - l, 4) || 2, b = d.int(-8, 8) || 3, x = d.int(-4, 6) || 3, y = a * x + b;
  return put(d, [f(`y=${poly([a, b])}`), f(`x=${x}`), f('y=_')], y, [a * x - b, -a * x + b, a + x + b, y + a], [`${a}*${br(x)}=${a * x}`, `${a * x}+${br(b)}=${y}`], { env: { x, y } });
});

// ───────── Year 9 ─────────
y9('expand', ['Multiplying brackets out', '展開', '展开'], ['Every part of the first bracket times every part of the second.', '前のかっこの項を、後ろのかっこのすべてにかけよう。', '第一个括号的每一项乘第二个括号的每一项。'], (d, l) => {
  const a = d.int(-5, 6) || 2, b = l > 2 ? a : d.int(-5, 6) || 3, q = a === b ? `(${poly([1, a])})^2` : `(${poly([1, a])})(${poly([1, b])})`;
  return put(d, [f(`${q}=_`)], poly([1, a + b, a * b]), [poly([1, a * b, a + b]), poly([1, 0, a * b]), poly([1, a - b, a * b]), poly([1, a + b, -a * b]), poly([1, a + b, a + b]), poly([1, a + b + 1, a * b])], [`${br(a)}+${br(b)}=${a + b}`, `${br(a)}*${br(b)}=${a * b}`]);
});
const pair = (p: number, q: number): string => { const g = (n: number): string => (n ? `(${poly([1, n])})` : 'x'); return p === q ? `${g(p)}^2` : p && !q ? g(q) + g(p) : g(p) + g(q); };
y9('factorize', ['Splitting into brackets', '因数分解', '因式分解'], ['Find two numbers: their product is the last one, their sum the middle one.', 'かけて定数項、たして x の係数になる2つの数をさがそう。', '找两个数：乘积是常数项，和是 x 的系数。'], (d) => {
  const a = d.int(-6, 6) || 1, c = d.int(-6, 6) || 4, b = a === c ? (c === -1 ? 1 : c + 1) : c;
  return put(d, [f(`${poly([1, a + b, a * b])}=_`)], pair(a, b), [pair(-a, -b), pair(a, -b), pair(-a, b), pair(a + 1, b), pair(a, b + 2)], [`${br(a)}*${br(b)}=${a * b}`, `${br(a)}+${br(b)}=${a + b}`]);
});
y9('rootout', ['Simplifying roots', '根号をかんたんに', '化简根式'], ['Look for a square number inside: its root may come out.', '中から平方数をさがして、外に出そう。', '找出里面的平方数，开出来。'], (d, l) => {
  const a = d.int(2, 3 + l), b = d.pick([2, 3, 5, 6, 7]);
  return put(d, [f(`root(${a * a * b})=_`)], `${a}root(${b})`, [`${b}root(${a})`, `${a * a}root(${b})`, `${a + 1}root(${b})`, `${a}root(${b + 1})`], [`${a * a * b}=${a * a}*${b}`, `root(${a * a})=${a}`]);
});
y9('rootadd', ['Adding roots', '根号のたし算', '根式加减'], ['Simplify first. Only equal roots can be added.', 'まずかんたんに。同じ根号どうしだけたせる。', '先化简，只有相同的根式才能相加。'], (d, l) => {
  const b = d.pick([2, 3, 5]), p = d.int(2, 3 + l), q = d.int(1, 3), t = q === 1 ? '' : String(q);
  return put(d, [f(`root(${p * p * b})+${t}root(${b})=_`)], `${p + q}root(${b})`, [`root(${p * p * b + q * b})`, `${p * p + q}root(${b})`, `${p + q}root(${2 * b})`, `${p + q + 1}root(${b})`], [`root(${p * p * b})=${p}root(${b})`, `${p}root(${b})+${t}root(${b})=${p + q}root(${b})`]);
});
y9('quadratic', ['Quadratic equations', '二次方程式', '一元二次方程'], ['Split it into two brackets. One of them must be nought.', '因数分解して、どちらかのかっこが 0 になる x をさがそう。', '分解成两个括号，其中一个必须等于 0。'], (d, l) => {
  const a = d.int(-3 - l, 5), c = d.int(-3 - l, 5), b = a === c ? c + 1 : c, hi = Math.max(a, b), lo = Math.min(a, b), big = d.chance(0.5), left = poly([1, -a - b, a * b]);
  return put(d, [f(`${left}=0`), s(big ? 'larger' : 'smaller')], big ? hi : lo, [big ? lo : hi, big ? -lo : -hi, a + b, a * b], [`${left}=${pair(-lo, -hi)}`], { claim: { solve: `${left}=0`, pick: big ? 'max' : 'min' } });
});
y9('pythagoras', ['Right triangles', '三平方の定理', '勾股定理'], ['The squares of the short sides together make the square of the long one.', '直角をはさむ2辺の2乗の和が、斜辺の2乗。', '两条直角边的平方和等于斜边的平方。'], (d, l) => {
  const [p, q, r] = d.pick([[3, 4, 5], [5, 12, 13], [8, 15, 17], [7, 24, 25]].slice(0, 1 + l)), k = p === 3 ? d.int(1, 3) : 1, a = p * k, b = q * k, c = r * k, ask = l > 1 ? d.pick(['a', 'b', 'c'] as const) : 'c', fig: Fig = { k: 'right', a, b, c, ask };
  if (ask === 'c') return put(d, [s('side')], c, [a + b, c + 1, c - 1, b - a], [`${a}^2+${b}^2=${c * c}`, `root(${c * c})=${c}`], { fig, claim: { fig } });
  const x = ask === 'a' ? a : b, y = ask === 'a' ? b : a;
  return put(d, [s('side')], x, [c - y, x + 1, x - 1, c + y], [`${c}^2-${y}^2=${x * x}`, `root(${x * x})=${x}`], { fig, claim: { fig } });
});
y9('parabola', ['Parabolas', '関数 y=ax²', '函数 y=ax²'], ['Square x first, then multiply.', '先に x を2乗して、それからかけよう。', '先算 x 的平方，再乘系数。'], (d, l) => {
  const a = d.pick([2, 3, -2, -1, 4].slice(0, 2 + l)), x = -d.int(2, 4 + l), y = a * x * x;
  return put(d, [f(`y=${poly([a, 0, 0])}`), f(`x=${x}`), f('y=_')], y, [-y, a * x * 2, (a * x) ** 2, a * x], [`${br(x)}^2=${x * x}`, `${a}*${x * x}=${y}`], { env: { x, y } });
});
