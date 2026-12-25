// Stands in until art-tool/sound/install.mjs writes this file: nothing is heard yet. The names are in sound/README.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {};
export const MUSIC: Record<string, string> = {};
export function hear(_ctx: Ctx, _name: string, _options?: { volume?: number; rate?: number }): void { /* not made yet */ }
