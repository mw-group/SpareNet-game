// Seven Keys Till Dawn, the settings, opened from the title and from the pause menu.

import { Panel, prefsOf, type Prefs, type Screen } from './kit';
import { CREAM, GOLD } from './look';

export function settings(s: Screen, done: () => void): Panel {
  const { ctx } = s, panel = new Panel(s, 720, 440, s.say('settings'));
  const put = (change: Partial<Prefs>): void => ctx.save.set('prefs', { ...prefsOf(ctx), ...change });
  const row = (y: number, name: string, value: () => string, less: () => void, more: () => void): void => {
    panel.left(-296, y, s.say(name), 26, CREAM);
    const now = panel.sign(168, y, value(), 30, GOLD);
    const tap = (fn: () => void) => (): void => { fn(); now.setText(value()); };
    panel.button(66, y, 76, 66, '−', 'green', name + '-less', tap(less));
    panel.button(270, y, 76, 66, '+', 'green', name + '-more', tap(more));
  };
  const turn = (by: number) => (): void => put({ turn: Math.round(Math.max(0.3, Math.min(3, prefsOf(ctx).turn + by)) * 10) / 10 });
  row(62, 'turnSpeed', () => prefsOf(ctx).turn.toFixed(1), turn(-0.1), turn(0.1));
  const flip = (): void => put({ bob: !prefsOf(ctx).bob });
  row(-26, 'bob', () => s.say(prefsOf(ctx).bob ? 'on' : 'off'), flip, flip);
  panel.button(0, -142, 280, 80, s.say('back'), 'cream', 'back', () => { panel.close(); done(); });
  return panel;
}
