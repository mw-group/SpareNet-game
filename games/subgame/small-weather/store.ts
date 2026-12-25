// Small Weather: what the platform keeps for the game (content/) is fetched here, once, before anything needs it.
import type { Ctx } from '../../../engine/api/core';
import { EVENTS, type Events } from './events';
import { FORMS, type Form } from './forms';
import { TABLES, type FormId, type Tables } from './rules';

let ready: Promise<void> | null = null;

export function fill(events: Events, forms: Record<FormId, Form>, tables: Tables): void { Object.assign(EVENTS, events); Object.assign(FORMS, forms); Object.assign(TABLES, tables); }

export function fetchAll(ctx: Ctx): Promise<void> {
  const c = ctx.content;
  return (ready ??= Promise.all([c.get<Events>('events'), c.get<Record<FormId, Form>>('forms'), c.get<Tables>('tables')]).then(([e, f, t]) => fill(e, f, t)));
}
