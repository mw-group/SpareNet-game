// Draws the sketch of the big map from plan.mjs: node map/draw-plan.mjs  ->  docs/map-side.svg, docs/map-top.svg, docs/map-stages.svg
import { writeFileSync } from 'node:fs';
import { PLACES, WAYS, ARM, PIVOT, LEAN, highPan, lowPan } from './plan.mjs';

const INK = '#d5dadd', DIM = '#7f8a91', NIGHT = '#14181b', WARM = '#e0a458', AHA = '#7fb3c8';
const FONT = `font-family="Hiragino Sans, PingFang SC, Noto Sans CJK SC, sans-serif"`;
const text = (x, y, s, size = 14, fill = INK, anchor = 'middle') => `<text x="${x}" y="${y}" font-size="${size}" fill="${fill}" text-anchor="${anchor}" ${FONT} paint-order="stroke" stroke="${NIGHT}" stroke-width="4" stroke-linejoin="round">${s}</text>`;
const poly = (points, fill, extra = '') => `<polygon points="${points.map((p) => p.join(',')).join(' ')}" fill="${fill}" ${extra}/>`;
const page = (w, h, body) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}"><rect width="${w}" height="${h}" fill="${NIGHT}"/>${body}</svg>\n`;

/** The balance seen from the south. X, Y turn metres into the page. */
function balance(X, Y, stage, k, full) {
  const out = [], hi = highPan(stage), lo = lowPan(stage), top = PIVOT + LEAN[stage], end = PIVOT - LEAN[stage];
  const box = (x0, x1, y0, y1, fill) => out.push(`<rect x="${X(x0)}" y="${Y(y1)}" width="${(x1 - x0) * k}" height="${(y1 - y0) * k}" fill="${fill}"/>`);
  // Ground: the plain in the west, the land that breaks off east of the gate, the chasm, its far wall.
  out.push(poly([[X(-430), Y(0)], [X(-240), Y(-4)], [X(-75), Y(2)], [X(60), Y(6)], [X(72), Y(-60)], [X(110), Y(-200)], [X(400), Y(-200)], [X(412), Y(-60)], [X(430), Y(14)], [X(430), Y(-262)], [X(-430), Y(-262)]], '#22292d'));
  out.push(poly([[X(-170), Y(-205)], [X(120), Y(-205)], [X(104), Y(-236)], [X(-150), Y(-236)]], '#39434a'));
  // The pillar, wider at the foot.
  out.push(poly([[X(-22), Y(PIVOT)], [X(22), Y(PIVOT)], [X(35), Y(0)], [X(42), Y(-205)], [X(-42), Y(-205)], [X(-35), Y(0)]], '#4a555c'));
  for (let y = 32; y < 118; y += 14) box(-60 + (y - 32) * 0.18, 60 - (y - 32) * 0.18, y, y + 8, '#5d6a71');
  // The gate stands in front of the pillar, the foundry behind the edge of the chasm.
  out.push(poly([[X(-60), Y(2)], [X(-40), Y(14)], [X(-18), Y(14)], [X(-18), Y(30)], [X(18), Y(30)], [X(18), Y(16)], [X(60), Y(16)], [X(60), Y(2)]], '#8b979d'));
  out.push(poly([[X(68), Y(6)], [X(150), Y(8)], [X(150), Y(-34)], [X(200), Y(-34)], [X(200), Y(-40)], [X(150), Y(-40)], [X(140), Y(-60)], [X(80), Y(-60)]], '#66737a'));
  // Beam, chains, pans.
  out.push(poly([[X(-ARM), Y(top + 6)], [X(ARM), Y(end + 6)], [X(ARM), Y(end - 4)], [X(-ARM), Y(top - 4)]], '#97a4ab'));
  const pan = (x, y, from, fill, glow) => {
    for (const d of [-78, 78]) out.push(`<line x1="${X(x)}" y1="${Y(from)}" x2="${X(x + d)}" y2="${Y(y)}" stroke="#97a4ab" stroke-width="${2.4 * k + 1}"/>`);
    out.push(poly([[X(x - 85), Y(y)], [X(x + 85), Y(y)], [X(x + 52), Y(y - 18)], [X(x - 52), Y(y - 18)]], fill));
    for (const [a, w, h] of [[-66, 20, 16], [-42, 24, 30], [-14, 30, 46], [20, 22, 34], [46, 24, 20]]) box(x + a, x + a + w, y, y + h, fill);
    if (glow) for (const [a, h] of [[-32, 12], [-4, 28], [4, 14], [30, 18], [56, 8]]) box(x + a, x + a + 3, y + h, y + h + 4, WARM);
  };
  pan(-ARM, hi, top, '#b9c4c9', false); pan(ARM, lo, end, '#59646a', true);
  if (full) for (const [x, y] of [[-6, 8], [-20, 60], [22, 88], [2, 180], [3, -110], [-60, -218]]) box(x, x + 4, y, y + 5, WARM);
  return out.join('');
}

{ // From the south, as the player first finds it.
  const k = 1.42, X = (x) => 700 + x * k, Y = (y) => 690 - y * k, w = 1400, h = 1090;
  const label = (x, y, name, note, a = 'middle') => text(X(x), Y(y), name, 21, INK, a) + text(X(x), Y(y) + 21, note, 13, DIM, a);
  const way = (d, aha) => `<path d="${d.map(([x, y], i) => `${i ? 'L' : 'M'}${X(x)} ${Y(y)}`).join('')}" fill="none" stroke="${aha ? AHA : INK}" stroke-width="2.2" stroke-dasharray="${aha ? '7 5' : ''}" opacity="0.9"/>`;
  writeFileSync(new URL('../docs/map-side.svg', import.meta.url), page(w, h, balance(X, Y, 0, k, true)
    + way([[-70, -9], [-70, -218]], true) + way([[8, 14], [8, -4], [52, -4], [52, -206]], true) + way([[-22, -200], [-46, -215]], true)
    + way([[-300, 192], [-300, 10]], true) + way([[200, -37], [236, -128]], true) + way([[285, 84], [60, 100]], true)
    + label(-196, 236, '高盘', '飘着的白城') + label(300, -166, '低盘', '沉在坑里的铅城') + label(352, 40, '吊链', '一环一座楼', 'start') + label(120, 214, '大梁', '最后一战', 'start')
    + label(-66, 214, '秤柱', '所有的路都回到这里', 'end') + label(-74, 84, '早秤街', '绕着柱子住', 'end') + label(-82, 26, '验重口', '第一片，从这里开始', 'end') + label(142, 24, '冷铸坊', '断码头伸向空处', 'start')
    + label(-300, -34, '坠物原', '上面掉下来的东西全在这里') + label(-110, -252, '泥床', '死人本来该去的地方')
    + text(X(-76), Y(-120), '竖井，爬出来是起点', 13, AHA, 'end') + text(X(58), Y(-168), '大秤台', 13, AHA, 'start') + text(X(-292), Y(90), '绳筐', 13, AHA, 'start') + text(X(170), Y(100), '检修吊索', 13, AHA)
    + text(28, 40, '从南面看，刚开始的时候', 18, DIM, 'start') + text(28, 66, '虚线是走远了才打通的近道；暖色是灯', 13, DIM, 'start')
    + text(w - 28, 40, '高低差约 650 米，东西约 770 米', 13, DIM, 'end')));
}
{ // From above.
  const k = 1.5, X = (x) => 690 + x * k, Y = (z) => 270 - z * k, w = 1340, h = 830;
  const fill = { field: '#2b3338', mud: 'none', gate: '#8b979d', foundry: '#66737a', low: '#59646a', high: '#b9c4c9', street: '#5d6a71', pillar: '#39434a' };
  const out = [`<rect x="${X(72)}" y="0" width="${w - X(72)}" height="${h}" fill="#0c0f11"/>`, text(X(150), 740, '断崖，下面是坑', 14, DIM, 'start')];
  for (const key of ['field', 'gate', 'foundry', 'low', 'high', 'street', 'pillar', 'mud']) {
    const [x0, x1, , , z0, z1] = PLACES[key].box, round = key === 'low' || key === 'high' || key === 'street' || key === 'pillar';
    const line = key === 'mud' ? `stroke="${DIM}" stroke-dasharray="4 6"` : '';
    out.push(round ? `<circle cx="${X((x0 + x1) / 2)}" cy="${Y((z0 + z1) / 2)}" r="${(x1 - x0) / 2 * k}" fill="${fill[key]}" ${key === 'high' ? 'opacity="0.8"' : ''}/>` : `<rect x="${X(x0)}" y="${Y(z1)}" width="${(x1 - x0) * k}" height="${(z1 - z0) * k}" rx="10" fill="${fill[key]}" ${line}/>`);
  }
  out.push(`<rect x="${X(-300)}" y="${Y(4)}" width="${600 * k}" height="${8 * k}" fill="#97a4ab" opacity="0.75"/>`);
  const at = (x, z, s, size = 20, c = INK) => text(X(x), Y(z), s, size, c);
  out.push(at(-300, 40, '高盘'), at(300, 40, '低盘'), at(0, -4, '秤柱'), at(0, 50, '早秤街', 15), at(136, 92, '冷铸坊'), at(-150, -110, '坠物原'), at(-8, -170, '验重口'), at(-115, -270, '泥床（正下方 200 米）', 14, DIM),
    at(-6, -114, '弃物坑，起点', 13, WARM), at(-4, -84, '城门', 13, WARM), at(26, -136, '悬崖', 13, WARM), at(-4, -208, '称重厅', 13, WARM), at(150, 12, '大梁', 14));
  out.push(text(28, 40, '从上面看，北在上', 18, DIM, 'start'));
  writeFileSync(new URL('../docs/map-top.svg', import.meta.url), page(w, h, out.join('')));
}
{ // The four states of the balance.
  const k = 0.62, w = 1200, h = 1040, out = [];
  const say = ['一开始', '吞砝码的倒下以后', '替众人背的倒下以后', '收绳的倒下以后'];
  const what = ['两座城都只能看，走不到', '低盘升一点，对上秤柱的东门', '低盘停在断码头，高盘的绳筐够到地面', '两座城都停在验重口的高度，大梁平了'];
  for (let s = 0; s < 4; s++) {
    const ox = 300 + (s % 2) * 600, oy = 305 + (s > 1 ? 1 : 0) * 500, X = (x) => ox + x * k, Y = (y) => oy - y * k;
    out.push(`<svg x="${ox - 290}" y="${oy - 290}" width="580" height="455" viewBox="${ox - 290} ${oy - 290} 580 455">${balance(X, Y, s, k, false)}</svg>`, text(ox, oy + 186, `${s}　${say[s]}`, 18), text(ox, oy + 206, what[s], 13, DIM));
  }
  writeFileSync(new URL('../docs/map-stages.svg', import.meta.url), page(w, h, out.join('')));
}
console.log(WAYS.length, 'ways drawn');
