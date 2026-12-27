# The lines in the game's program, for build/january/mine.sh: figure.ts, faint.ts, models.ts, scene.ts.
import sys
p=sys.argv[1]; s=open(p,encoding='utf8').read()
def put(a,b):
    global s
    assert s.count(a)==1,(p,s.count(a),a[:70]); s=s.replace(a,b)
if 'export class Faint ' in s: put("'held-pillow': ['sw-pillow'],","'held-pillow': ['sw-pillow'], 'held-flask': ['full', 'dry', 'full-cord', 'dry-cord'],")
if 'export const MODELS' in s: put("'held-pillow': 'models/pillow.glb',","'held-pillow': 'models/pillow.glb', 'held-flask': 'models/flask.glb',")
if 'export class Scene' in s:
    put("w.parts.pads().length ? 'pillow' : '', ...this.leads.needs(w)","w.parts.pads().length ? 'pillow' : '', w.parts.flask?.of(w.deeds) ? 'flask' : '', ...this.leads.needs(w)")
    put("this.hero.dress(show); this.hero.tend(","this.hero.dress(show); this.hero.bottle(w.parts.flask?.of(w.deeds) && this.near.has(heldOf(['flask'])) ? w.hero.drinks > 0 : null); this.hero.tend(")
if 'export class Figure ' in s:
    put("poke: RAISED, drink: RAISED,","poke: RAISED, drink: BACK_OF_ARM,")
    put("BENT = [0, 0, -45], OVER = [-45, 0, 0];","BENT = [0, 0, -45], OVER = [-45, 0, 0], BACK_OF_ARM = [63, 90, 0];\n/** While he drinks it is pushed up on the back of his forearm, so that the fingers are free: metres from the grip. The large ones go lower; the umbrella is put away. */\nconst PUSHED: Record<string, number[]> = { 'paving-shield': [0.125, -0.219, -0.429], casement: [0.125, -0.246, -0.483] }, PUSH = [0.095, -0.155, -0.305];\n/** The bottle on its cord behind his left hip, and in his fingers between these seconds of the drink (art-tool/models/sw-flask/belt). */\nconst BELT = { x: 0.125, y: 0.0789, z: 0.0526, rx: 176 }, FINGERS = { y: 0.0059, z: 0.0116, rx: -27 }, SIP = [0.26, 0.97];")
    put("const SMALL = Object.fromEntries(['idle',","const SMALL = Object.fromEntries(['drink', 'idle',")
    put("  private bears = [...BENT];","""  private flask: { belt: Faint; hand: Faint } | null = null;
  /** What hangs at his belt: a bottle with something in it, an empty one, or null as long as he has none. */
  bottle(full: boolean | null): void {
    if (full === null) { if (this.flask) { this.flask.belt.it.remove(); this.flask.hand.it.remove(); this.flask = null; } return; }
    const add = (joint: string, at: object): Faint => this.faded(this.stage.add('held-flask', { parent: this.man.joint(joint), ...at }), 'held-flask'), f = this.flask ??= { belt: add('skirtB', BELT), hand: add('gripL', FINGERS) };
    const b = this.body, sips = !!b && b.stance === 'act' && b.move === 'drink' && b.t > SIP[0] && b.t < SIP[1];
    // The last sip is still in it until it is back at the belt.
    const wet = full || (!!b && b.stance === 'act' && b.move === 'drink');
    for (const [q, cord, on] of [[f.belt, '-cord', !sips], [f.hand, '', sips]] as const) { q.it.visible = on; for (const c of ['', '-cord']) { q.show('full' + c, c === cord && wet); q.show('dry' + c, c === cord && !wet); } }
  }
  private pushed = 0; private bears = [...BENT];""")
    put("this.plate.ry = b[1]; }","this.plate.ry = b[1]; const at = PUSHED[this.held.left] ?? PUSH, k = this.pushed; t.x = at[0] * k; t.y = at[1] * k; t.z = at[2] * k; }")
    put("this.bears = this.bears.map((q, i) => q + (to[i] - q) * k); this.bear();","const sips = !this.shape.foe && w.name === 'drink'; this.pushed += ((sips ? 1 : 0) - this.pushed) * k; const away = sips && this.held.left === 'umbrella'; if (this.plate.visible === away) this.plate.visible = !away; this.bears = this.bears.map((q, i) => q + (to[i] - q) * k); this.bear();")
    put("for (const f of [this.whole, this.in.right, this.in.left, this.thrown])","for (const f of [this.whole, this.in.right, this.in.left, this.thrown, this.flask?.belt, this.flask?.hand])")
open(p,'w',encoding='utf8').write(s)
