// Starts the game inside the fixed empty scene. The build step puts the game at assets/game/main.ts.

import { _decorator, director, Director, game as ccGame } from 'cc';
import game from '../../game/main';
import { Runtime, RuntimeDriver } from './runtime';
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
  canvas.addComponent(RuntimeDriver).rt = new Runtime(canvas, game);
  // Keyboard input only arrives while the canvas has focus.
  const el = ccGame.canvas;
  if (el) { el.focus(); el.addEventListener('pointerdown', () => el.focus()); }
});
