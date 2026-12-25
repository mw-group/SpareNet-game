// The few engine types that several files need.
import type { Ctx } from '../../../engine/api/core';
export type { Actor, Ctx } from '../../../engine/api/core';
export type AudioLoop = ReturnType<Ctx['audio']['loop']>;
