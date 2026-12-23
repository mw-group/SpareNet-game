// Questions of the three years of upper secondary school (years 10 to 12 in the program).
import { f, put, putText, s, year, type Kind } from './ask-kit';
import { br, choose, fr, num, poly } from './maths';

export const UPPER: Kind[] = [];
const y10 = year(UPPER, 10), y11 = year(UPPER, 11), y12 = year(UPPER, 12);

// ───────── Year 10 ─────────
y10('vertex', ['Lowest point of a parabola', '二次関数の最小値', '二次函数最小值'], ['Complete the square: the part in brackets is at least 0.', '平方完成しよう。2乗の部分は 0 以上。', '配方：平方的部分最小是 0。'], (d, l) => {
  const p = d.int(-3 - l, 3 + l) || 2, q = d.int(-6, 6), e = poly([1, -2 * p, p * p + q]);
  return put(d, [s('least'), f(e)], q, [p * p + q, -q, p, q - p * p], [`${e}=(${poly([1, -p])})^2${q ? (q < 0 ? q : '+' + q) : ''}`], { claim: { least: e } });
});
const S3 = 'frac(root(3),2)', S2 = 'frac(root(2),2)', T3 = 'frac(root(3),3)', HALF = 'frac(1,2)';
const SPECIAL: [string, number, string][] = [['sin', 30, HALF], ['sin', 45, S2], ['sin', 60, S3], ['cos', 30, S3], ['cos', 45, S2], ['cos', 60, HALF], ['tan', 30, T3], ['tan', 45, '1'], ['tan', 60, 'root(3)'], ['sin', 120, S3], ['cos', 120, '-' + HALF], ['cos', 150, '-' + S3], ['tan', 135, '-1'], ['sin', 150, HALF], ['cos', 135, '-' + S2]];
const UP = [HALF, S2, S3, '1', 'root(3)', T3], DOWN = ['-' + HALF, '-' + S3, '-1', '-' + S2];
y10('special', ['Special angles', '三角比の値', '特殊角的三角函数'], ['Think of the triangle with 30°, 60°, 90° and of the half square.', '30°・60°・90° と、直角二等辺三角形を思い出そう。', '想想 30°、60°、90° 的三角形和等腰直角三角形。'], (d, l) => {
  const [fn, a, r] = d.pick(SPECIAL.slice(0, l < 2 ? 9 : 15)), below = r[0] === '-', plain = below ? r.slice(1) : r, at = `${fn}(deg(${a}))`;
  const why = a > 90 ? [`${at}=${fn === 'sin' ? '' : '-'}${fn}(deg(${180 - a}))`, `${fn}(deg(${180 - a}))=${plain}`] : fn === 'tan' ? [`${at}=frac(sin(deg(${a})),cos(deg(${a})))`, `${at}=${r}`] : [`${at}=${fn === 'sin' ? 'cos' : 'sin'}(deg(${90 - a}))`, `${at}=${r}`];
  return put(d, [f(`${at}=_`)], r, a > 90 ? [below ? plain : '-' + r, ...d.shuffle(DOWN), ...UP] : d.shuffle(UP), why);
});
y10('identity', ['From sine to cosine', '三角比の相互関係', '同角三角函数关系'], ['The squares of sine and cosine together make 1.', 'sin と cos の2乗の和は 1。', '正弦平方加余弦平方等于 1。'], (d) => {
  const [p, q, r] = d.pick([[3, 4, 5], [4, 3, 5], [5, 12, 13], [12, 5, 13], [8, 15, 17], [15, 8, 17], [7, 24, 25], [24, 7, 25], [20, 21, 29], [21, 20, 29]]), cos = d.chance(0.6);
  return put(d, [s('acute'), f(`sin(x)=frac(${p},${r})`), f(cos ? 'cos(x)=_' : 'tan(x)=_')], cos ? `frac(${q},${r})` : `frac(${p},${q})`, [cos ? `frac(${p},${q})` : `frac(${q},${r})`, `frac(${r},${q})`, `frac(${r - p},${r})`, `frac(${q},${p})`], [`(frac(${p},${r}))^2+(frac(${q},${r}))^2=1`, `cos(x)=frac(${q},${r})`, ...(cos ? [] : ['tan(x)=frac(sin(x),cos(x))'])], { env: { x: Math.asin(p / r) } });
});
y10('choose', ['Choosing and arranging', '順列と組合せ', '排列与组合'], ['Arranging: the order counts. Choosing: divide by the number of orders.', '順列は順番を区別。組合せは並べ方の数でわる。', '排列计较次序，组合要除以排列次序的个数。'], (d, l) => {
  const n = d.int(4, 6 + l), k = d.int(2, 3), C = choose(n, k), P = C * (k === 2 ? 2 : 6), top = (k === 2 ? [n, n - 1] : [n, n - 1, n - 2]).join('*');
  return d.chance(0.6) ? put(d, [f(`comb(${n},${k})=_`)], C, [P, n * k, n ** k, C + n], [`comb(${n},${k})=frac(${top},${k === 2 ? '2*1' : '3*2*1'})`, `frac(${P},${k === 2 ? 2 : 6})=${C}`]) : put(d, [f(`perm(${n},${k})=_`)], P, [C, n * k, n ** k, P + n], [`perm(${n},${k})=${top}`, `${top}=${P}`]);
});
y10('inequality', ['Between two bounds', '不等式と整数', '不等式的整数解'], ['Find the two ends first, then count what lies between.', 'まず両端を求めて、間の整数を数えよう。', '先求两端，再数中间的整数。'], (d, l) => {
  const a = d.int(-4, 5) || 3, b = d.int(2, 3 + l), hi = a + b + 1;
  if (d.chance(0.5)) { const c = `abs(${poly([1, -a])})<${b}`; return put(d, [f(c), s('count')], 2 * b - 1, [2 * b, 2 * b + 1, b, b - 1], [`${a - b}<x`, `x<${a + b}`], { env: { x: a }, claim: { count: c } }); }
  const e = poly([1, -a - hi, a * hi]), side = (r: number): string => (r ? `(${poly([1, -r])})` : 'x');
  return put(d, [f(`${e}<0`), s('count')], b, [b + 1, b + 2, b - 1], [`${e}=${hi ? side(a) + side(hi) : side(hi) + side(a)}`, `${a}<x`, `x<${hi}`], { env: { x: a + 0.5 }, claim: { count: `${e}<0` } });
});
y10('cosine', ['The cosine rule', '余弦定理', '余弦定理'], ['Add the squares, take away twice the product times the cosine.', '2乗の和から、2 × 積 × cos をひこう。', '平方和减去两倍的积乘余弦。'], (d, l) => {
  const a = d.int(2, 5 + l), b = d.int(3, 6 + l), t = l > 1 ? d.pick([60, 120]) : 60, c = t === 60 ? 1 : -1, r = a * a + b * b - c * a * b;
  return put(d, [s('cosine', a, b, t)], r, [a * a + b * b, a * a + b * b + c * a * b, a * a + b * b - 2 * c * a * b, r + a], [`cos(deg(${t}))=${c < 0 ? '-' : ''}${HALF}`, `${a}^2+${b}^2-2*${a}*${b}*cos(deg(${t}))=${r}`], { claim: { cosine: [a, b, t] } });
});

// ───────── Year 11 ─────────
y11('log', ['Logarithms', '対数', '对数'], ['Ask: to which power must the base be raised?', '底を何乗したら、その数になる？', '想：底数的几次方是这个数？'], (d, l) => {
  if (l > 1 && d.chance(0.5)) {
    const [b, p, q, op, r] = d.pick([[2, 12, 3, '-', 2], [3, 18, 2, '-', 2], [6, 4, 9, '+', 2], [10, 4, 25, '+', 2], [2, 24, 3, '-', 3], [5, 50, 2, '-', 2], [3, 54, 2, '-', 3], [10, 8, 125, '+', 3]] as [number, number, number, string, number][]), inner = b ** r;
    return put(d, [f(`log(${b},${p})${op}log(${b},${q})=_`)], r, [inner, r + 1, r - 1, b], [`log(${b},${p})${op}log(${b},${q})=log(${b},${inner})`, `${b}^${r}=${inner}`]);
  }
  const b = d.pick([2, 3, 5, 10]), m = d.int(2, b === 2 ? 6 : 3), v = b ** m;
  return put(d, [f(`log(${b},${v})=_`)], m, [v / b, b * m, m + 1, m - 1], [`${b}^${m}=${v}`]);
});
y11('fracpow', ['Fractions as powers', '分数の指数', '分数指数幂'], ['The bottom is the root, the top is the power. Minus turns it over.', '分母は累乗根、分子は累乗。マイナスは逆数。', '分母是开方，分子是乘方，负号取倒数。'], (d, l) => {
  const b = d.int(2, l > 1 ? 4 : 3), q = b === 4 ? 2 : d.int(2, 3), p = d.pick(q === 2 ? [1, 3] : [1, 2]), base = b ** q, neg = l > 1 && d.chance(0.4), v = b ** p, e = `${neg ? '-' : ''}frac(${p},${q})`;
  return put(d, [f(`${base}^(${e})=_`)], neg ? fr(1, v) : v, neg ? [v, `-${v}`, fr(1, v * b), fr(1, v + 1), fr(1, base + 1)] : [fr(1, v), fr(base * p, q), v * b, v + 1], [`${base}=${b}^${q}`, `(${b}^${q})^(${e})=${b}^${neg ? `(-${p})` : p}`]);
});
y11('derive', ['Derivatives', '微分', '求导'], ['Bring the power down in front and lower it by one.', '指数を前に下ろして、指数を1つへらそう。', '把指数拿到前面相乘，指数减 1。'], (d, l) => {
  const c = l < 2 ? [d.int(1, 5), d.int(-6, 6) || 2, d.int(-9, 9)] : [d.int(1, 3), d.int(-4, 4) || 1, d.int(-6, 6), d.int(1, 9)], n = c.length - 1, dc = c.slice(0, n).map((v, i) => v * (n - i));
  const steps = c.slice(0, n).map((v, i): [number, number] => [v, n - i]).filter(([v]) => v).map(([v, p]) => `diff(${poly([v, ...Array(p).fill(0)])})=${poly([v * p, ...Array(p - 1).fill(0)])}`);
  return put(d, [f(`diff(${poly(c)})=_`)], poly(dc), [poly(c.slice(0, n)), poly([...dc.slice(0, -1), dc[n - 1] + (c[n] || 3)]), poly([...dc, 0]), poly([dc[0] + 1, ...dc.slice(1)]), poly([-dc[0], ...dc.slice(1)])], steps);
});
y11('integral', ['Integrals', '定積分', '定积分'], ['Find the antiderivative, put in the upper bound, take away the lower.', '原始関数に上端を入れ、下端を入れた値をひこう。', '求原函数，上限代入减去下限代入。'], (d, l) => {
  const n = l < 2 ? 1 : d.int(1, 2), k = d.int(1, 3), lo = l > 1 ? d.int(0, 1) : 0, hi = lo + d.int(1, 2), c = (n + 1) * k, r = k * (hi ** (n + 1) - lo ** (n + 1)), body = poly([c, ...Array(n).fill(0)]), F = poly([k, ...Array(n + 1).fill(0)]);
  return put(d, [f(`int(${lo},${hi},${body})=_`)], r, [c * (hi ** n - lo ** n), r + k, c * hi ** n, k * (hi ** (n + 1) + lo ** (n + 1) + 1)], [`diff(${F})=${body}`, `${k}*${hi}^${n + 1}-${k}*${lo}^${n + 1}=${r}`]);
});
y11('sequence', ['Sequences', '等差・等比数列', '等差、等比数列'], ['Find the step from one term to the next and count the steps.', 'となりの項への変わり方を見つけ、何回分か数えよう。', '找出相邻两项的规律，数数要走几步。'], (d, l) => {
  const a = d.int(1, 5), geo = d.chance(0.45), q = d.int(2, 3), step = d.int(2, 6 + l) * (l > 1 && d.chance(0.3) ? -1 : 1), at = geo ? d.int(5, 6) : d.int(8, 10 + 5 * l), term = (n: number): number => (geo ? a * q ** (n - 1) : a + step * (n - 1)), terms = [1, 2, 3, 4].map(term);
  return put(d, [s('term', at), f(`list(${terms.join(',')})`)], term(at), [term(at + 1), term(at - 1), geo ? a * q * at : a * at + step, term(at) + 1], [geo ? `${a}*${q}^${at - 1}=${term(at)}` : `${a}+${br(step)}*${at - 1}=${term(at)}`], { claim: { terms, at } });
});
y11('sigma', ['Sums with Σ', 'シグマの和', '求和 Σ'], ['Pair the first with the last: number of terms × (first + last) ÷ 2.', '最初と最後を組にして、項数 × (初項 + 末項) ÷ 2。', '首尾配对：项数乘（首项加末项）除以 2。'], (d, l) => {
  const n = d.int(4, 6 + 4 * l), a = d.int(1, 1 + l), b = l > 1 ? d.int(-3, 4) : 0, first = a + b, last = a * n + b, r = (n * (first + last)) / 2;
  return put(d, [f(`sum(1,${n},${poly([a, b], 'k')})=_`)], r, [last, n * (first + last), r - last, r + n, a * n * n], [`frac(${n}*(${first}+${br(last)}),2)=${r}`]);
});
y11('radian', ['Radians', 'ラジアンの三角関数', '弧度制'], ['π is 180 degrees.', 'π は 180°。', 'π 就是 180 度。'], (d) => {
  const [fn, p, q, r] = d.pick([['sin', 1, 6, HALF], ['cos', 1, 3, HALF], ['sin', 1, 3, S3], ['cos', 1, 6, S3], ['sin', 1, 4, S2], ['cos', 3, 4, '-' + S2], ['cos', 2, 3, '-' + HALF], ['sin', 7, 6, '-' + HALF], ['tan', 1, 3, 'root(3)'], ['tan', 1, 4, '1'], ['cos', 5, 6, '-' + S3], ['sin', 2, 3, S3], ['sin', 3, 4, S2], ['sin', 5, 6, HALF], ['cos', 1, 4, S2], ['sin', 5, 4, '-' + S2], ['sin', 4, 3, '-' + S3]] as [string, number, number, string][]), arg = `frac(${p === 1 ? '' : p}pi,${q})`, deg = `deg(${(180 * p) / q})`, below = r[0] === '-';
  return put(d, [f(`${fn}(${arg})=_`)], r, [below ? r.slice(1) : '-' + r, ...d.shuffle(below ? DOWN : UP)], [`${arg}=${deg}`, `${fn}(${deg})=${r}`]);
});
y11('dot', ['Dot product', 'ベクトルの内積', '向量数量积'], ['First times first, second times second, then add.', '成分どうしをかけて、たそう。', '对应分量相乘，再相加。'], (d, l) => {
  const n = 3 + l, [a, b, c, e] = [0, 0, 0, 0].map(() => d.int(-n, n) || 2), r = a * c + b * e;
  return put(d, [f(`vec(${a},${b})·vec(${c},${e})=_`)], r, [a * c - b * e, a * e + b * c, a + b + c + e, -r], [`${br(a)}*${br(c)}+${br(b)}*${br(e)}=${r}`]);
});

// ───────── Year 12 ─────────
const cx = (re: number, im: number): string => (!im ? num(re) : `${re ? num(re) + (im < 0 ? '-' : '+') : im < 0 ? '-' : ''}${Math.abs(im) === 1 ? '' : Math.abs(im)}i`);
y12('ipower', ['Powers of i', '虚数単位の累乗', '虚数单位的幂'], ['After four steps it starts again: i, −1, −i, 1.', '4乗で元にもどる: i、−1、−i、1。', '每四次一个循环：i、−1、−i、1。'], (d, l) => {
  const n = d.int(5, 10 + 8 * l), all = ['1', 'i', '-1', '-i'], r = all[n % 4];
  return putText(d, [f(`i^${n}=_`)], r, all, [`${n}=4*${Math.floor(n / 4)}${n % 4 ? '+' + (n % 4) : ''}`, 'i^4=1', `i^${n}=${r}`]);
});
y12('complex', ['Multiplying complex numbers', '複素数の積', '复数乘法'], ['Multiply the brackets out. i times i is −1.', '展開しよう。i × i は −1。', '像多项式一样展开，i 乘 i 是 −1。'], (d) => {
  const [a, b, c, e] = [1, 1, 1, 1].map(() => d.int(-3, 4) || 1), re = a * c - b * e, im = a * e + b * c;
  return putText(d, [f(`(${cx(a, b)})(${cx(c, e)})=_`)], cx(re, im), [cx(a * c + b * e, im), cx(re, a * e - b * c), cx(a * c, b * e), cx(re + 1, im), cx(re, im + 1), cx(re + 2, im)], [`${br(a)}*${br(c)}-${br(b)}*${br(e)}=${re}`, `${br(a)}*${br(e)}+${br(b)}*${br(c)}=${im}`]);
});
y12('modulus', ['Size of a complex number', '複素数の絶対値', '复数的模'], ['Square both parts and add them.', '実部と虚部をそれぞれ2乗して、たそう。', '实部、虚部分别平方，再相加。'], (d) => {
  const a = d.int(-7, 7) || 3, b = d.int(-7, 7) || 2, r = a * a + b * b;
  return put(d, [f(cx(a, b)), s('square')], r, [Math.abs(a * a - b * b), (a + b) ** 2, Math.abs(a) + Math.abs(b), r + 2], [`${br(a)}^2+${br(b)}^2=${r}`], { claim: { square: [a, b] } });
});
y12('limitinf', ['Limits at infinity', '無限大での極限', '无穷处的极限'], ['Divide by the highest power. Everything smaller goes to 0.', '最も高い次数でわると、ほかは 0 に近づく。', '除以最高次幂，其余的趋于 0。'], (d) => {
  const a = d.int(1, 7), q = d.int(2, 6), b = d.int(1, 8), c = d.int(1, 9), t = `frac(${poly([a, b, 0])},${poly([q, 0, c])})`;
  return put(d, [f(`lim(x,inf,${t})=_`)], fr(a, q), [fr(q, a), '0', fr(b, c), fr(a + b, q + c), fr(a + 1, q)], [`${t}=frac(${a}+frac(${b},x),${q}+frac(${c},x^2))`, `lim(x,inf,frac(${b},x))=0`]);
});
y12('limitsin', ['Limits with sine', 'sin の極限', '正弦的极限'], ['sin x and x are almost the same close to 0.', '0 の近くで sin x と x はほとんど同じ。', '在 0 附近，sin x 和 x 几乎相等。'], (d) => {
  const a = d.int(2, 7), b = d.int(1, 5), bx = poly([b, 0]);
  return put(d, [f(`lim(x,0,frac(sin(${a}x),${bx}))=_`)], fr(a, b), [fr(b, a), '1', '0', fr(a + 1, b), fr(a * b + 1, 1)], [`lim(x,0,frac(sin(${a}x),${a}x))=1`, `frac(${a}x,${bx})=${fr(a, b)}`]);
});
y12('chain', ['The chain rule', '合成関数の微分', '复合函数求导'], ['Derive the outside, then multiply by the derivative of the inside.', '外側を微分して、中身の微分をかけよう。', '先对外层求导，再乘内层的导数。'], (d) => {
  const a = d.int(2, 6), t = `${a}x`, which = d.int(0, 4);
  if (which === 0) return put(d, [f(`diff(e^(${t}))=_`)], `${a}e^(${t})`, [`e^(${t})`, `${a}xe^(${t})`, `e^${a}`, `frac(1,${a})e^(${t})`], [`diff(${t})=${a}`, `diff(e^(${t}))=e^(${t})*${a}`]);
  if (which === 1) return put(d, [f(`diff(sin(${t}))=_`)], `${a}cos(${t})`, [`cos(${t})`, `-${a}cos(${t})`, `${a}sin(${t})`, `${a}cos(x)`], [`diff(${t})=${a}`, `diff(sin(${t}))=cos(${t})*${a}`]);
  if (which === 2) return put(d, [f(`diff(cos(${t}))=_`)], `-${a}sin(${t})`, [`-sin(${t})`, `${a}sin(${t})`, `-${a}cos(${t})`, `-${a}sin(x)`], [`diff(${t})=${a}`, `diff(cos(${t}))=-sin(${t})*${a}`]);
  if (which === 3) return put(d, [f(`diff(ln(x^2+${a}))=_`)], `frac(2x,x^2+${a})`, [`frac(1,x^2+${a})`, 'frac(1,2x)', `2xln(x^2+${a})`, 'frac(2x,x^2)'], [`diff(x^2+${a})=2x`, `diff(ln(x^2+${a}))=frac(1,x^2+${a})*2x`]);
  return put(d, [f(`diff((${t}+1)^3)=_`)], `${3 * a}(${t}+1)^2`, [`3(${t}+1)^2`, `${a}(${t}+1)^2`, `${3 * a}(${t}+1)^3`, `${3 * a}x^2`], [`diff(${t}+1)=${a}`, `diff((${t}+1)^3)=3(${t}+1)^2*${a}`]);
});
y12('product', ['The product rule', '積の微分', '乘积求导'], ['First derived times second, plus first times second derived.', '前を微分 × 後ろ ＋ 前 × 後ろを微分。', '前导后不导，加上前不导后导。'], (d) => {
  const k = d.int(2, 6), p = `x^${k}`, up = k === 2 ? '2x' : `${k}x^${k - 1}`, low = k === 2 ? 'x' : `x^${k - 1}`, which = d.int(0, 2);
  if (which === 0) return put(d, [f(`diff(${p}e^x)=_`)], `(${up}+${p})e^x`, [`${up}e^x`, `(${up}-${p})e^x`, `${p}e^x`, `(${k}+${p})e^x`], [`diff(${p})=${up}`, 'diff(e^x)=e^x']);
  if (which === 1) return put(d, [f(`diff(${p}sin(x))=_`)], `${up}sin(x)+${p}cos(x)`, [`${up}cos(x)`, `${up}sin(x)-${p}cos(x)`, `${p}cos(x)`, `${up}sin(x)`], [`diff(${p})=${up}`, 'diff(sin(x))=cos(x)']);
  return put(d, [f(`diff(${p}ln(x))=_`)], `${up}ln(x)+${low}`, [k === 2 ? '2' : k === 3 ? '3x' : `${k}x^${k - 2}`, `${up}ln(x)`, `${up}ln(x)-${low}`, low], [`diff(${p})=${up}`, 'diff(ln(x))=frac(1,x)']);
});
y12('areas', ['Integrals of e, sine and 1/x', 'いろいろな定積分', '常见函数的定积分'], ['Go back to the function whose derivative this is.', '微分するとこの式になる関数を思い出そう。', '想想哪个函数的导数是它。'], (d) => {
  const k = d.int(2, 6), which = d.int(0, 3);
  if (which === 0) return put(d, [f(`int(0,pi,${k}sin(x))=_`)], 2 * k, ['0', k, `-${2 * k}`, `${k}pi`], [`diff(-${k}cos(x))=${k}sin(x)`, `-${k}cos(pi)+${k}cos(0)=${2 * k}`]);
  if (which === 1) return put(d, [f(`int(0,frac(pi,2),${k}cos(x))=_`)], k, ['0', `-${k}`, 2 * k, `frac(${k}pi,2)`], [`diff(${k}sin(x))=${k}cos(x)`, `${k}sin(frac(pi,2))-${k}sin(0)=${k}`]);
  if (which === 2) return put(d, [f(`int(1,e,frac(${k},x))=_`)], k, [`${k}e`, `${k}e-${k}`, 1, `frac(${k},e)`], [`diff(${k}ln(x))=frac(${k},x)`, `${k}ln(e)-${k}ln(1)=${k}`]);
  return put(d, [f(`int(0,1,${k}e^x)=_`)], `${k}e-${k}`, [`${k}e`, `${k}e-1`, String(k), `${k}e+${k}`], [`diff(${k}e^x)=${k}e^x`, `${k}e^1-${k}e^0=${k}e-${k}`]);
});
y12('endless', ['Endless sums', '無限等比級数', '无穷等比级数'], ['First term divided by (1 − factor).', '初項 ÷ (1 − 公比)。', '首项除以（1 减公比）。'], (d) => {
  const q = d.int(2, 5), p = d.int(1, q - 1), a = d.int(1, 6), r = fr(p, q);
  return put(d, [f(`sum(0,inf,${a}*(${r})^k)=_`)], fr(a * q, q - p), [fr(a, q), fr(a * q, q + p), fr(a * q, p), fr(a * p, q - p), fr(a * q + 1, q - p)], [`1-${r}=${fr(q - p, q)}`, `${a}:${fr(q - p, q)}=${fr(a * q, q - p)}`]);
});
