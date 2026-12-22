// The Last Night of Tallow Hollow, the settings, opened from the title and from the pause menu.

import { Panel, prefsOf, type Prefs, type Screen } from './kit';
import { CREAM, GOLD } from './look';

export function settings(s: Screen, done: () => void): Panel {
  const { ctx } = s, panel = new Panel(s, 720, 520, s.say('settings'));
  const put = (change: Partial<Prefs>): void => ctx.save.set('prefs', { ...prefsOf(ctx), ...change });
  const row = (y: number, name: string, value: () => string, less: () => void, more: () => void): void => {
    panel.left(-296, y, s.say(name), 26, CREAM);
    const now = panel.sign(168, y, value(), 30, GOLD);
    const tap = (fn: () => void) => (): void => { fn(); now.setText(value()); };
    panel.button(66, y, 76, 66, '−', 'blue', name + '-less', tap(less));
    panel.button(270, y, 76, 66, '+', 'blue', name + '-more', tap(more));
  };
  const turn = (by: number) => (): void => put({ turn: Math.round(Math.max(0.3, Math.min(3, prefsOf(ctx).turn + by)) * 10) / 10 });
  row(92, 'turnSpeed', () => prefsOf(ctx).turn.toFixed(1), turn(-0.1), turn(0.1));
  const flip = (key: 'bob' | 'help') => (): void => put({ [key]: !prefsOf(ctx)[key] });
  row(8, 'bob', () => s.say(prefsOf(ctx).bob ? 'on' : 'off'), flip('bob'), flip('bob'));
  row(-76, 'help', () => s.say(prefsOf(ctx).help ? 'on' : 'off'), flip('help'), flip('help'));
  panel.button(0, -182, 280, 80, s.say('back'), 'gold', 'back', () => { panel.close(); done(); });
  return panel;
}
