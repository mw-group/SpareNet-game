// A file one folder down, importing a type from the engine with a longer path.
import type { Vec2 } from '../../../engine/api/core';

export function more(): string {
  const v: Vec2 = { x: 1, y: 2 };
  return `ok${v.x + v.y}`;
}
