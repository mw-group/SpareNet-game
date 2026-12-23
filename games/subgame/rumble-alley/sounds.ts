// Written by ../art-tool/sound/install.mjs once the sounds are made.
import type { Ctx } from '../../../engine/api/core';
export const SOUNDS: Record<string, string> = {};
export const MUSIC: Record<string, string> = {};
export function hear(_ctx: Ctx, _name: string, _options?: { volume?: number; rate?: number }): void {}
