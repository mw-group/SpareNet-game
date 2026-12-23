// Bramblepost: a young courier carries letters through a land overgrown with brambles. One open land, walked in any direction.
//
// land.ts     the shape of the land, its roads and level places (make-world.mjs bakes it into models and the map)
// things.ts   what stands on it, and the places where something happens
// hero.ts     how the courier moves and strikes; foes.ts how the brambles do
// world.ts    everything that happens; check-moves.mjs and check-story.mjs play it without a picture
// scene.ts    what is seen, camera.ts the eye, play.ts hands and events, hud.ts the flat screen while playing
// menu.ts     the title and all sheets of paper; kit.ts letters, buttons, panels; look.ts pictures and styles
// words.ts    every word on the screen; talk.ts what people say; sounds.ts is written by the sound tool

import { defineGame, type Ctx } from "../../../engine/api/core";
import { IMAGES, LATER, MODELS } from "./look";
import { titleScene } from "./menu";
import { playScene } from "./play";
import { MUSIC, SOUNDS } from "./sounds";

export default defineGame({
  screen: { width: 1280, height: 720, orientation: "landscape" },
  assets: { images: IMAGES, models: MODELS, sounds: SOUNDS, music: MUSIC, later: LATER, fonts: { sign: "sign.ttf", "sign-zh": "sign-zh.ttf", body: "body.ttf" } },
  // The order gives the buttons of a gamepad: A, X, B, Y, RB, LB, RT, LT.
  actions: {
    move: { kind: "stick", label: "Move", keys: "both" },
    jump: { kind: "button", label: "Jump", keys: ["Space"] },
    light: { kind: "button", label: "Strike", keys: ["Mouse0", "KeyJ"] },
    dodge: { kind: "button", label: "Dodge", keys: ["ShiftLeft", "ShiftRight"] },
    heavy: { kind: "button", label: "Heavy", keys: ["Mouse2", "KeyK"] },
    horn: { kind: "button", label: "Horn", keys: ["KeyQ", "KeyL"] },
    use: { kind: "button", label: "Use", keys: ["KeyE", "Enter"] },
    map: { kind: "button", label: "Map", keys: ["KeyM", "Tab"] },
    menu: { kind: "button", label: "Menu", keys: ["Escape", "KeyP"] },
  },
  start: "title",
  scenes: { title: { controls: "none", ...titleScene() }, play: { controls: ["move", "jump", "light", "dodge", "heavy", "horn"], ...playScene() } },
});
export type { Ctx };
