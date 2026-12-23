// Questions of the six primary school years. Each program makes one question with its likely slips as wrong answers.
import { f, put, s, year, type Fig, type Kind } from './ask-kit';
import { fr, gcd, lcm, num } from './maths';

export const PRIMARY: Kind[] = [];
const y1 = year(PRIMARY, 1), y2 = year(PRIMARY, 2), y3 = year(PRIMARY, 3), y4 = year(PRIMARY, 4), y5 = year(PRIMARY, 5), y6 = year(PRIMARY, 6);

// ───────── Year 1 ─────────
y1('add10', ['Adding up to 10', '10までのたしざん', '10 以内加法'], ['Start with the larger number and count on.', '大きいほうのかずから、つづけてかぞえよう。', '从大的数开始，接着往上数。'], (d, l) => {
  const a = d.int(1, 4 + l), b = d.int(1, Math.min(10 - a, 3 + l));
  return put(d, [f(`${a}+${b}=_`)], a + b, [Math.abs(a - b)], [`${a}+${b}=${a + b}`]);
});
y1('sub10', ['Taking away up to 10', '10までのひきざん', '10 以内减法'], ['Start at the first number and count back.', 'はじめのかずから、もどってかぞえよう。', '从第一个数开始，往回数。'], (d, l) => {
  const a = d.int(4 + l, 7 + l), b = d.int(1, a - 1);
  return put(d, [f(`${a}-${b}=_`)], a - b, [a + b], [`${a}-${b}=${a - b}`, `${a - b}+${b}=${a}`]);
});
y1('make10', ['Filling up to 10', '10をつくる', '凑成 10'], ['How many are still missing?', 'あといくつ足りないかな？', '还差几个？'], (d, l) => {
  const a = d.int(1, 9), t = l > 2 ? d.int(11, 15) : 10;
  return put(d, [f(`${a}+_=${t}`)], t - a, [a, t], [`${t}-${a}=${t - a}`, `${a}+${t - a}=${t}`]);
});
y1('add20', ['Adding past 10', 'くり上がりのたしざん', '进位加法'], ['Fill up to 10 first, then add the rest.', 'まず 10 をつくって、のこりをたそう。', '先凑成 10，再加剩下的。'], (d) => {
  const a = d.int(6, 9), b = d.int(11 - a, 9), up = 10 - a, rest = b - up;
  return put(d, [f(`${a}+${b}=_`)], a + b, [a + b - 10, a + b - 1, a + b + 10], [`${a}+${up}=10`, `10+${rest}=${a + b}`]);
});
y1('sub20', ['Taking away past 10', 'くり下がりのひきざん', '退位减法'], ['Go down to 10 first, then take away the rest.', 'まず 10 までひいて、のこりをひこう。', '先减到 10，再减剩下的。'], (d) => {
  const a = d.int(11, 17), b = d.int(a - 9, 9), one = a - 10;
  return put(d, [f(`${a}-${b}=_`)], a - b, [a - b + 1, b - one, a - b - 1], [`${a}-${one}=10`, `10-${b - one}=${a - b}`]);
});
y1('three', ['Three numbers', '3つのかずのけいさん', '三个数的计算'], ['Go from left to right, one step at a time.', '左から、ひとつずつけいさんしよう。', '从左往右，一步一步算。'], (d, l) => {
  const a = d.int(2, 4 + l), b = d.int(1, 3 + l), c = d.int(1, a + b - 1);
  return put(d, [f(`${a}+${b}-${c}=_`)], a + b - c, [a + b + c, a + b], [`${a}+${b}=${a + b}`, `${a + b}-${c}=${a + b - c}`]);
});
y1('larger', ['Larger or smaller', 'どちらが大きい', '比大小'], ['The open side of the sign looks at the larger number.', 'しるしは、大きいかずのほうにひらいているよ。', '符号张开的一边对着大的数。'], (d, l) => {
  const a = d.int(1, 9), b = d.int(1, 9), total = l > 1 ? a + b : a, c = d.chance(0.25) ? total : Math.max(1, total + d.int(-3, 3)), sign = total < c ? '<' : total > c ? '>' : '=', left = l > 1 ? `${a}+${b}` : `${a}`;
  return { lines: [f(`${left}_${c}`)], opts: ['<', '=', '>'], right: ['<', '=', '>'].indexOf(sign), why: l > 1 ? [`${left}=${total}`, `${total}${sign}${c}`] : [`${total}${sign}${c}`] };
});

// ───────── Year 2 ─────────
y2('add100', ['Adding two-digit numbers', '2けたのたし算', '两位数加法'], ['Add the tens, add the ones, then put them together.', '十のくらいどうし、一のくらいどうしをたして、合わせよう。', '十位加十位，个位加个位，再合起来。'], (d, l) => {
  const a = d.int(12, 25 + 15 * l), b = d.int(11, 20 + 8 * l), ta = a - (a % 10), tb = b - (b % 10), o = (a % 10) + (b % 10);
  return put(d, [f(`${a}+${b}=_`)], a + b, [o > 9 ? a + b - 10 : a + b + 10, a + b + 1], [`${ta}+${tb}=${ta + tb}`, `${a % 10}+${b % 10}=${o}`, `${ta + tb}+${o}=${a + b}`]);
});
y2('sub100', ['Taking away two-digit numbers', '2けたのひき算', '两位数减法'], ['Take away the tens first, then the ones.', '先に十のくらいをひいて、それから一のくらいをひこう。', '先减几十，再减几个。'], (d, l) => {
  const a = d.int(35 + 10 * l, 60 + 13 * l), b = d.int(12, a - 11), t = b - (b % 10);
  return put(d, [f(`${a}-${b}=_`)], a - b, [a - b + 10, a - b - 10], [`${a}-${t}=${a - t}`, `${a - t}-${b % 10}=${a - b}`]);
});
y2('times', ['Multiplication table', '九九', '乘法口诀'], ['Go on from a line of the table you know.', 'わかる九九から、ひとつぶんずつたしていこう。', '从会背的那句口诀往下推。'], (d, l) => {
  const a = d.int(2, 3 + 2 * l), b = d.int(2, 9);
  return put(d, [f(`${a}*${b}=_`)], a * b, [a * (b + 1), a * (b - 1), (a + 1) * b, a + b], [`${a}*${b - 1}=${a * (b - 1)}`, `${a * (b - 1)}+${a}=${a * b}`]);
});
y2('factor', ['The missing factor', 'かける数をさがす', '找乘数'], ['Look in the table: how many times does it fit?', '九九の中から、答えになるものをさがそう。', '在口诀里找：几个它才等于这个数？'], (d, l) => {
  const a = d.int(2, 3 + 2 * l), b = d.int(2, 9);
  return put(d, [f(d.chance(0.5) ? `${a}*_=${a * b}` : `_*${a}=${a * b}`)], b, [b + 1, b - 1, a * b - a], [`${a}*${b}=${a * b}`]);
});
y2('timesplus', ['Times and plus', 'かけ算とたし算', '乘加混合'], ['Multiply first, then add or take away.', 'かけ算を先に、それからたし算・ひき算。', '先算乘法，再算加减。'], (d, l) => {
  const a = d.int(2, 3 + l), b = d.int(2, 9), c = d.int(2, 9), minus = l > 1 && a * b > c && d.chance(0.4), r = minus ? a * b - c : a * b + c, op = minus ? '-' : '+';
  return put(d, [f(`${a}*${b}${op}${c}=_`)], r, [minus ? a * Math.abs(b - c) : a * (b + c), a * b], [`${a}*${b}=${a * b}`, `${a * b}${op}${c}=${r}`]);
});
y2('half', ['Twice the same number', '同じ数を2つ', '两个相同的数'], ['The same number twice: each is half of the total.', '同じ数が2つだから、半分にしよう。', '两个数一样，各是总数的一半。'], (d, l) => {
  const a = d.int(3 + 2 * l, 6 + 6 * l);
  return put(d, [f(`_+_=${2 * a}`)], a, [2 * a - 2, 2 * a], [`${a}+${a}=${2 * a}`]);
});

// ───────── Year 3 ─────────
y3('div', ['Division', 'わり算', '除法'], ['Ask the table: how many times does it fit?', '九九で考えよう。何回入るかな？', '用口诀想：里面有几个它？'], (d, l) => {
  const a = d.int(2, 5 + l), b = d.int(2, 9);
  return put(d, [f(`${a * b}:${a}=_`)], b, [b + 1, b - 1, a * b - a], [`${a}*${b}=${a * b}`, `${a * b}:${a}=${b}`]);
});
y3('rest', ['What is left over', 'あまり', '余数'], ['Take away as many whole groups as fit. The rest is left over.', '入るだけの組をひいた、のこりがあまり。', '减去能分的整组，剩下的就是余数。'], (d, l) => {
  const a = d.int(3, 6 + l), b = d.int(2, 9), r = d.int(1, a - 1), t = a * b + r;
  return put(d, [f(`${t}=${a}*${b}+_`)], r, [r + 1, a - r, r + a], [`${a}*${b}=${a * b}`, `${t}-${a * b}=${r}`]);
});
y3('add1000', ['Three-digit numbers', '3けたの計算', '三位数加减'], ['Hundreds, tens, ones: go step by step and mind the carry.', '百、十、一のくらいのじゅんに。くり上がりに気をつけて。', '百位、十位、个位分开算，注意进位。'], (d, l) => {
  const a = d.int(120, 250 + 120 * l), b = d.int(105, 200 + 60 * l), minus = a > b + 20 && d.chance(0.45), r = minus ? a - b : a + b, h = b - (b % 100), m = minus ? a - h : a + h, op = minus ? '-' : '+';
  return put(d, [f(`${a}${op}${b}=_`)], r, [r + 10, r - 10, r + 100, r - 100], [`${a}${op}${h}=${m}`, `${m}${op}${b - h}=${r}`]);
});
y3('mul1', ['Two digits times one', '2けた×1けた', '两位数乘一位数'], ['Split the number into tens and ones, multiply both, add.', '十のくらいと一のくらいに分けてかけ、あとでたそう。', '拆成几十和几，分别乘，再加起来。'], (d, l) => {
  const a = d.int(12, 20 + 22 * l), b = d.int(3, 6 + l), o = a % 10, t = a - o;
  return put(d, [f(`${a}*${b}=_`)], a * b, [t * b + o, a * b + 10, a * b - 10, a * b + b], [`${t}*${b}=${t * b}`, `${o}*${b}=${o * b}`, `${t * b}+${o * b}=${a * b}`]);
});
y3('fracsame', ['Fractions, same bottom', '分母が同じ分数', '同分母分数'], ['The bottom stays. Only the tops are added.', '分母はそのまま。分子だけを計算しよう。', '分母不变，只把分子相加减。'], (d, l) => {
  const q = d.pick([5, 7, 9, 11]), a = d.int(1, q - 2), b = d.int(1, q - 1 - a), minus = l > 1 && a !== b && d.chance(0.5), x = Math.max(a, b), y = Math.min(a, b), r = minus ? x - y : a + b, op = minus ? '-' : '+';
  return put(d, [f(`frac(${x},${q})${op}frac(${y},${q})=_`)], `frac(${r},${q})`, [`frac(${r},${2 * q})`, `frac(${r + 1},${q})`, `frac(${minus ? x + y : Math.max(1, x - y)},${q})`, `frac(${r},${q + 1})`, `frac(${r + 2},${q})`], [`frac(${x}${op}${y},${q})=frac(${r},${q})`]);
});
y3('tenths', ['Tenths', '小数のたし算・ひき算', '一位小数'], ['Think in tenths: 0.7 is seven tenths.', '0.1 がいくつ分かで考えよう。', '想成几个 0.1。'], (d, l) => {
  const a = d.int(3, 9 + 14 * (l - 1)), b = d.int(2, 9 + 6 * (l - 1)), minus = a > b + 1 && d.chance(0.4), r = minus ? a - b : a + b, op = minus ? '-' : '+';
  return put(d, [f(`${num(a / 10)}${op}${num(b / 10)}=_`)], num(r / 10), [num(r / 100), num((r + 1) / 10), num((r + 10) / 10), num(Math.abs(r - 1) / 10)], [`${a}${op}${b}=${r}`, `${num(a / 10)}${op}${num(b / 10)}=${num(r / 10)}`]);
});

// ───────── Year 4 ─────────
y4('order', ['Which step first', '計算の順番', '运算顺序'], ['Brackets first, then times and divide, then plus and minus.', 'かっこ、かけ算・わり算、たし算・ひき算の順。', '先括号，再乘除，最后加减。'], (d, l) => {
  const a = d.int(2, 8), b = d.int(2, 7), c = d.int(2, 4 + l), q = a + b;
  if (d.chance(0.5)) return put(d, [f(`${a}+${b}*${c}=_`)], a + b * c, [(a + b) * c, a * b + c], [`${b}*${c}=${b * c}`, `${a}+${b * c}=${a + b * c}`]);
  return put(d, [f(`(${q}-${a})*${c}=_`)], b * c, [q - a * c, q * c - a, (q + a) * c], [`${q}-${a}=${b}`, `${b}*${c}=${b * c}`]);
});
y4('rect', ['Area of a rectangle', '長方形の面積', '长方形面积'], ['Length times width.', 'たて × よこ。', '长乘宽。'], (d, l) => {
  const w = d.int(4, 7 + 2 * l), h = d.int(3, 5 + l), fig: Fig = { k: 'rect', w, h };
  return put(d, [s('area')], w * h, [2 * (w + h), w + h, w * h + w], [`${w}*${h}=${w * h}`], { fig, claim: { fig } });
});
y4('straight', ['Angles on a line', '一直線の角', '平角'], ['A straight line is 180 degrees.', '一直線は 180 度。', '一条直线是 180 度。'], (d, l) => {
  const a = d.int(4, 14) * 10 + (l > 1 ? d.int(0, 1) * 5 : 0), fig: Fig = { k: 'line', a };
  return put(d, [s('angle')], 180 - a, [Math.abs(90 - a) || 80, 360 - a, 190 - a, 170 - a], [`180-${a}=${180 - a}`], { fig, claim: { fig } });
});
y4('mul2', ['Two digits times two', '2けた×2けた', '两位数乘两位数'], ['Multiply by the tens, then by the ones, and add.', '何十をかけて、いくつをかけて、たそう。', '先乘几十，再乘几，然后相加。'], (d, l) => {
  const a = d.int(12, 20 + 10 * l), b = d.int(11, 15 + 8 * l), o = b % 10, t = b - o;
  if (!o) return put(d, [f(`${a}*${b}=_`)], a * b, [(a * b) / 10, a * b + 100, a * b - 10], [`${a}*${b / 10}=${(a * b) / 10}`, `${(a * b) / 10}*10=${a * b}`]);
  return put(d, [f(`${a}*${b}=_`)], a * b, [a * t, a * b + 100, a * b - 10, a * b + 10], [`${a}*${t}=${a * t}`, `${a}*${o}=${a * o}`, `${a * t}+${a * o}=${a * b}`]);
});
y4('hundredths', ['Hundredths', '小数第二位の計算', '两位小数'], ['Write the points under each other. An empty place is a nought.', '小数点をそろえよう。空いた位は 0。', '小数点对齐，空的位当作 0。'], (d) => {
  const a = d.int(12, 95) / 10, b = d.int(105, 399) / 100, minus = a > b + 0.5 && d.chance(0.5), r = minus ? a - b : a + b, op = minus ? '-' : '+';
  return put(d, [f(`${num(a)}${op}${num(b)}=_`)], num(r), [num(r + 0.1), num(r - 0.09), num(r + 1), num(r + 0.01)], [`${a.toFixed(2)}${op}${b.toFixed(2)}=${num(r)}`]);
});
y4('mixed', ['Mixed numbers', '帯分数と仮分数', '带分数和假分数'], ['Take out the wholes. What is left stays on top.', '1 になる分を取り出して、のこりを分子に。', '取出整数部分，剩下的留在分子。'], (d, l) => {
  const q = d.int(3, 6 + l), w = d.int(1, 2 + l), r = d.int(1, q - 1), t = w * q + r;
  return d.chance(0.5) ? put(d, [f(`frac(${t},${q})=mixed(${w},_,${q})`)], r, [t - w, q - r, w], [`${w}*${q}=${w * q}`, `${t}-${w * q}=${r}`])
    : put(d, [f(`mixed(${w},${r},${q})=frac(_,${q})`)], t, [w + r, w * r + q, t + q], [`${w}*${q}=${w * q}`, `${w * q}+${r}=${t}`]);
});
y4('div3', ['Long division', '大きい数のわり算', '多位数除以一位数'], ['Divide the large part first, then the rest.', '大きいかたまりから分けて、のこりを分けよう。', '先分大的部分，再分剩下的。'], (d, l) => {
  const b = d.int(3, 5 + l), q = d.int(21, 40 + 20 * l), t = q - (q % 10);
  return put(d, [f(`${q * b}:${b}=_`)], q, [q + 10, q - 10, q + 1], q % 10 ? [`${t * b}:${b}=${t}`, `${q * b - t * b}:${b}=${q - t}`, `${t}+${q - t}=${q}`] : [`${q}*${b}=${q * b}`]);
});

// ───────── Year 5 ─────────
y5('fracadd', ['Fractions, different bottoms', '分母がちがう分数', '异分母分数'], ['Give both the same bottom, then add the tops.', '通分して分母をそろえてから、分子を計算。', '先通分，再把分子相加减。'], (d, l) => {
  const [p, q] = d.pick(l < 2 ? [[2, 3], [2, 5], [3, 4], [2, 7]] : [[3, 5], [4, 5], [4, 6], [6, 9], [3, 8], [5, 6]]), a = d.int(1, p - 1), b = d.int(1, q - 1), m = lcm(p, q), x = (a * m) / p, y = (b * m) / q, minus = x !== y && d.chance(0.4), swap = minus && x < y;
  const L = swap ? `frac(${b},${q})` : `frac(${a},${p})`, R = swap ? `frac(${a},${p})` : `frac(${b},${q})`, u = swap ? y : x, v = swap ? x : y, op = minus ? '-' : '+', r = minus ? u - v : u + v;
  return put(d, [f(`${L}${op}${R}=_`)], fr(r, m), [`frac(${minus ? Math.max(1, Math.abs(a - b)) : a + b},${p + q})`, fr(r + 1, m), fr(r > 1 ? r - 1 : r + 2, m), fr(r + 3, m), fr(r + 5, m)], [`${L}${op}${R}=frac(${u},${m})${op}frac(${v},${m})`, `frac(${u}${op}${v},${m})=${fr(r, m)}`]);
});
y5('reduce', ['Equal fractions', '等しい分数', '约分'], ['Divide top and bottom by the same number.', '分母と分子を同じ数でわろう。', '分子分母同时除以同一个数。'], (d, l) => {
  const q = d.int(3, 7 + l), p = d.pick([1, 2, 3, 4, 5, 6, 7, 8, 9].filter((i) => i < q && gcd(i, q) === 1)), k = d.int(2, 3 + l);
  return put(d, [f(`frac(${p * k},${q * k})=frac(_,${q})`)], p, [p * k, q - p, p + 1], [`frac(${p * k}:${k},${q * k}:${k})=frac(${p},${q})`]);
});
y5('percent', ['Percent', '百分率', '百分数'], ['1 % is one hundredth, 10 % one tenth: start from there.', '1% は 100 分の 1、10% は 10 分の 1。そこから考えよう。', '1% 是百分之一，10% 是十分之一，从这里推。'], (d, l) => {
  const p = d.pick(l < 2 ? [10, 20, 50] : [5, 15, 25, 30, 40, 60, 75]), b = d.int(2, 9 + 4 * l) * 20, r = (p * b) / 100;
  return put(d, [f(`pct(${p})*${b}=_`)], num(r), [num(r * 10), num(r / 10), num(b - r), num(r + 5), num(r + 10)], [`pct(${p})=${num(p / 100)}`, `${num(p / 100)}*${b}=${num(r)}`]);
});
y5('triangle', ['Area of a triangle', '三角形の面積', '三角形面积'], ['Base times height, and half of it.', '底辺 × 高さ ÷ 2。', '底乘高，再除以 2。'], (d, l) => {
  const b = d.int(2, 5 + l) * 2, h = d.int(3, 7 + l), fig: Fig = { k: 'tri', b, h };
  return put(d, [s('area')], (b * h) / 2, [b * h, b + h, (b * h) / 2 + b], [`${b}*${h}=${b * h}`, `${b * h}:2=${(b * h) / 2}`], { fig, claim: { fig } });
});
y5('divisor', ['Divisors and multiples', '約数と倍数', '因数和倍数'], ['Split both numbers into small factors and compare.', '小さい数の積に分けて、くらべよう。', '把两个数拆成小的因数来比较。'], (d, l) => {
  const g = d.int(2, 3 + 2 * l), [p, q] = d.pick([[2, 3], [3, 4], [2, 5], [3, 5], [4, 5]]), a = g * p, b = g * q, m = g * p * q;
  return d.chance(0.5) ? put(d, [s('gcd', a, b)], g, [m, 1, g * 2, p], [`${a}=${g}*${p}`, `${b}=${g}*${q}`], { claim: { of: [a, b], want: 'gcd' } })
    : put(d, [s('lcm', a, b)], m, [a * b, g, m * 2, a + b], [`${m}=${a}*${q}`, `${m}=${b}*${p}`], { claim: { of: [a, b], want: 'lcm' } });
});
y5('mean', ['Average', '平均', '平均数'], ['Add everything, then divide by how many there are.', 'ぜんぶたして、個数でわろう。', '全部加起来，再除以个数。'], (d, l) => {
  const m = d.int(6, 9 + 6 * l), a = d.int(1, 4), b = d.int(1, 4), list = d.shuffle(l > 1 ? [m - a, m + a, m - b, m + b - 1, m + 1] : [m - a, m + a + b, m - b]), n = list.length;
  return put(d, [s('mean'), f(`list(${list.join(',')})`)], m, [m + 1, m - 1, Math.max(...list), m * n], [`${list.join('+')}=${m * n}`, `${m * n}:${n}=${m}`], { claim: { list, want: 'mean' } });
});
y5('decmul', ['Multiplying decimals', '小数のかけ算', '小数乘法'], ['Multiply without the points, then put the point back.', '小数点なしでかけてから、小数点をもどそう。', '先当整数乘，再点上小数点。'], (d, l) => {
  const a = d.int(2, 9 + 8 * (l - 1)), b = d.int(3, 9 + 3 * (l - 1)), r = (a * b) / 100;
  return put(d, [f(`${num(a / 10)}*${num(b / 10)}=_`)], num(r), [num(r * 10), num(r / 10), num((a + b) / 10), num(r + 0.1), num(r + 0.2)], [`${a}*${b}=${a * b}`, `${a * b}:100=${num(r)}`]);
});

// ───────── Year 6 ─────────
y6('fracmul', ['Multiplying fractions', '分数のかけ算', '分数乘法'], ['Top times top, bottom times bottom, then reduce.', '分子どうし、分母どうしをかけて、約分。', '分子乘分子，分母乘分母，再约分。'], (d, l) => {
  const p = d.int(2, 4 + l), q = d.int(2, 4 + l), a = d.int(1, p - 1), b = d.int(1, q - 1);
  return put(d, [f(`frac(${a},${p})*frac(${b},${q})=_`)], fr(a * b, p * q), [`frac(${a + b},${p + q})`, fr(a * q, p * b), fr(a * b + 1, p * q), fr(a * b, p * q * 2), fr(a * b + 2, p * q)], [`frac(${a},${p})*frac(${b},${q})=frac(${a}*${b},${p}*${q})`, `frac(${a}*${b},${p}*${q})=${fr(a * b, p * q)}`]);
});
y6('fracdiv', ['Dividing by a fraction', '分数のわり算', '分数除法'], ['Turn the second fraction over and multiply.', 'わる数をひっくり返して、かけよう。', '把除数倒过来，再相乘。'], (d, l) => {
  const p = d.int(2, 4 + l), q = d.int(2, 4 + l), a = d.int(1, p - 1), b = d.int(1, q - 1);
  return put(d, [f(`frac(${a},${p}):frac(${b},${q})=_`)], fr(a * q, p * b), [fr(a * b, p * q), fr(p * b, a * q), fr(a * q + 1, p * b), fr(a * q + 2, p * b), fr(a * q + 3, p * b)], [`frac(${a},${p}):frac(${b},${q})=frac(${a},${p})*frac(${q},${b})`, `frac(${a}*${q},${p}*${b})=${fr(a * q, p * b)}`]);
});
y6('ratio', ['Ratios', '比', '比'], ['Whatever one side is multiplied by, the other is too.', '片方が何倍になったかを見て、もう片方も同じ倍に。', '一边乘了几，另一边也乘几。'], (d, l) => {
  const [a, b] = d.pick([[2, 3], [3, 4], [3, 5], [2, 7], [5, 8], [4, 9]]), k = d.int(2, 4 + 2 * l);
  return d.chance(0.5) ? put(d, [f(`ratio(${a},${b})=ratio(_,${b * k})`)], a * k, [a + b * k - b, a * (k + 1), a * (k - 1)], [`${b * k}:${b}=${k}`, `${a}*${k}=${a * k}`])
    : put(d, [f(`ratio(${a},${b})=ratio(${a * k},_)`)], b * k, [b + a * k - a, b * (k + 1), b * (k - 1)], [`${a * k}:${a}=${k}`, `${b}*${k}=${b * k}`]);
});
y6('speed', ['Speed, way and time', '速さ・道のり・時間', '速度、路程、时间'], ['Way = speed × time.', '道のり = 速さ × 時間。', '路程 = 速度 × 时间。'], (d, l) => {
  const v = d.int(3, 8 + 4 * l) * (l > 1 ? 5 : 2), t = d.int(2, 4 + l);
  return d.chance(0.5) ? put(d, [s('way', v, t)], v * t, [v + t, v * (t + 1), v * t + 10], [`${v}*${t}=${v * t}`], { claim: { speed: [v, t], want: 'way' } })
    : put(d, [s('time', v * t, v)], t, [t + 1, t - 1, v * t - v], [`${v * t}:${v}=${t}`], { claim: { speed: [v * t, v], want: 'time' } });
});
y6('circle', ['Area of a circle', '円の面積', '圆面积'], ['Radius times radius times 3.14.', '半径 × 半径 × 3.14。', '半径乘半径，再乘 3.14。'], (d, l) => {
  const r = d.pick(l < 2 ? [1, 2, 3, 10, 20] : [3, 4, 5, 6, 7, 8, 9, 30]), fig: Fig = { k: 'circle', r };
  return put(d, [s('areaPi')], num(3.14 * r * r), [num(3.14 * 2 * r), num(3.14 * r), num(3.14 * 4 * r * r), num(3.14 * (r + 1) * (r + 1)), num(3.14 * (r + 2)), num(3.14 * r * r + 1)], [`${r}*${r}=${r * r}`, `${r * r}*3.14=${num(3.14 * r * r)}`], { fig, claim: { fig } });
});
y6('findx', ['A number called x', '文字 x を使った式', '用 x 表示的数'], ['Undo the steps from the end with the opposite step.', '逆の計算でもどそう。', '用相反的运算倒推回去。'], (d, l) => {
  const x = d.int(3, 9 + 2 * l), a = d.int(2, 9), b = l > 1 ? d.int(2, 9) : 0, eq = b ? `x*${a}+${b}=${x * a + b}` : `x*${a}=${x * a}`;
  return put(d, [f(eq), s('solveX')], x, [x + 1, x - 1, x * a, x + a], [...(b ? [`${x * a + b}-${b}=${x * a}`] : []), `${x * a}:${a}=${x}`], { claim: { solve: eq, pick: 'only' } });
});
