// Starts the game inside the fixed empty scene. The build step puts the game at assets/game/main.ts.

import { _decorator, director, Director, game as ccGame, ResolutionPolicy, view } from 'cc';
import game from '../../game/main';
import { hasModule, Runtime, RuntimeDriver } from './runtime';
import { Watcher, watching } from './live';
import './platformer';
import './grid';
import './shooter';
import './cards';
import './story';
import './defense';
import './fx';
import './net';
import './skin';
import './sketch';
import './paint';
import './extras';

_decorator.ccclass('MwRuntimeDriver')(RuntimeDriver);

let started = false;
director.on(Director.EVENT_AFTER_SCENE_LAUNCH, () => {
  if (started) return;
  const canvas = director.getScene()?.getChildByName('Canvas');
  if (!canvas) return;
  started = true;
  // Opened to watch somebody play: the game itself does not run, the picture comes from the one who shows it.
  const show = watching();
  if (show) {
    view.setDesignResolutionSize(game.screen.width, game.screen.height, ResolutionPolicy.SHOW_ALL);
    // A game with a 3D stage: the watcher builds the stage from the game's own files, which a runtime that never starts holds.
    const files = hasModule('stage3d') ? new Runtime(canvas, game, true) : null;
    canvas.addComponent(RuntimeDriver).watcher = new Watcher(canvas, show, files);
    return;
  }
  canvas.addComponent(RuntimeDriver).rt = new Runtime(canvas, game);
  // Keyboard input only arrives while the canvas has focus.
  const el = ccGame.canvas;
  if (el) { el.focus(); el.addEventListener('pointerdown', () => el.focus()); }
});
