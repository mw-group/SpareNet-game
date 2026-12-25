// Everything is ink: a colour keeps only a breath of itself. Warm light and the red of a seal are left alone by not asking.

/** `keep`: how much of the colour stays, 0 to 1. */
export function wash(color: string, keep = 0.14): string {
  const n = [1, 3, 5].map((i) => parseInt(color.slice(i, i + 2), 16)), grey = n[0] * 0.3 + n[1] * 0.59 + n[2] * 0.11, warm = [1.02, 1, 0.965];
  return '#' + n.map((v, i) => Math.max(0, Math.min(255, Math.round((grey + (v - grey) * keep) * warm[i]))).toString(16).padStart(2, '0')).join('') + color.slice(7);
}
