// Bramblepost: a young courier carries letters through five lands overgrown with brambles, each open in every direction.
//
// content/    what happens in the five lands and what is said there; the platform keeps it and hands it out land by land
// regions.ts  the list of the lands. Each has a shape (land1.ts to land5.ts, sizes of its models in shapes2.ts to shapes5.ts),
//             rules of its own (valley, moor, coast, pass, heart), a view of its own (look1.ts to look5.ts, listed in views.ts),
//             and a way for the stand-ins (tour2.mjs to tour5.mjs); roses.ts blooms at the end
// land.ts     the shape of the land, its roads and level places (make-world.mjs bakes it into models and the map)
// things.ts   what stands on it, and the places where something happens
// hero.ts     how the courier moves and strikes; foes.ts how the brambles do
// world.ts    everything that happens; check-moves.mjs and check-story.mjs play it without a picture
// scene.ts    what is seen, camera.ts the eye, play.ts hands and events, hud.ts the flat screen while playing
// menu.ts     the title and all sheets of paper; kit.ts letters, buttons, panels; look.ts pictures and styles
// words.ts    every word on the screen that belongs to no land; sounds.ts is written by the sound tool

import { defineGame, type Ctx } from "../../../engine/api/core";
import { IMAGES, LATER, MODELS } from "./look";
import { titleScene } from "./menu";
import { BUTTONS, playScene } from "./play";
import { MUSIC, SOUNDS } from "./sounds";

export default defineGame({
  screen: { width: 1280, height: 720, orientation: "landscape" },
  musicFade: true,
  assets: { effects: ["ground"], images: IMAGES, models: MODELS, sounds: SOUNDS, music: MUSIC, later: LATER, fonts: { sign: "sign.ttf", "sign-zh": "sign-zh.ttf", body: "body.ttf" } },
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
  scenes: { title: { controls: "none", ...titleScene() }, play: { controls: BUTTONS, ...playScene() } },
});
export type { Ctx };
