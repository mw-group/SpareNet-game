// Star Catcher, the pictures in the sky (they come with the nights, content/). Each is a drawing of lines inside a square from -1 to 1;
// the stars a player has to catch are spread evenly along its lines.

export interface Picture { lines: [number, number][][] }

const long = (a: [number, number], b: [number, number]): number => Math.hypot(b[0] - a[0], b[1] - a[1]);

/** `n` places for stars along the lines of a picture, in the order in which one would draw it. */
export function places(pic: Picture, n: number): [number, number][] {
  const each = pic.lines.map((line) => line.slice(1).reduce((sum, p, i) => sum + long(line[i], p), 0));
  const all = each.reduce((a, b) => a + b, 0);
  // Every line gets its share, at least two; the longest one takes what is left over.
  const share = each.map((l) => Math.max(2, Math.round((l / all) * n)));
  const main = each.indexOf(Math.max(...each));
  share[main] += n - share.reduce((a, b) => a + b, 0);
  const out: [number, number][] = [];
  pic.lines.forEach((line, k) => {
    const a = line[0], z = line[line.length - 1];
    const closed = long(a, z) < 0.01;
    for (let i = 0; i < share[k]; i++) {
      let left = (each[k] * i) / (closed ? share[k] : Math.max(1, share[k] - 1));
      let j = 0;
      while (j < line.length - 2 && left > long(line[j], line[j + 1])) { left -= long(line[j], line[j + 1]); j++; }
      const t = Math.min(1, left / Math.max(0.001, long(line[j], line[j + 1])));
      out.push([line[j][0] + (line[j + 1][0] - line[j][0]) * t, line[j][1] + (line[j + 1][1] - line[j][1]) * t]);
    }
  });
  return out;
}
