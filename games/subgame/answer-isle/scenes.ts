// Answer Isle: what a scene of the story is. The story itself is kept by the platform: content/story.ts.
// fillStory() puts it here before the island is entered.
import type { Item, Who } from './data';
import type { T3 } from './words';

export interface Line { by?: Who | ''; en: string; ja: string; zh: string }
export interface Scene {
  id: string; who: Who; lines: Line[];
  need: { day?: number; heart?: number; built?: string[]; told?: string[]; low?: boolean; bag?: Partial<Record<Item, number>> };
  gift?: Partial<Record<Item | 'coins', number>>;
  /** From now on this person answers the ferry's whistle too. */
  answers?: boolean;
}
export interface Story { scenes: Scene[]; chat: Record<Who, T3[]>; thanks: Record<Who, T3>; finale: T3[] }

export let SCENES: Scene[] = [], CHAT: Story['chat'], THANKS: Story['thanks'], FINALE: T3[] = [];
export function fillStory(s: Story): void { SCENES = s.scenes; CHAT = s.chat; THANKS = s.thanks; FINALE = s.finale; }
