# Writes the briefs of the two people who are new in the second batch of soulwork: the grinder in the street of the morning weighing, the claimer in the low pan.
# Who they are follows soulwork/docs/PEOPLE.md, section 2 (5) and section 12. python3 soulwork-people3.py, then: node ../model.mjs sw-grinder
import os, runpy
here = os.path.dirname(os.path.abspath(__file__))
second = runpy.run_path(os.path.join(here, 'soulwork-second.py'))
brief, SKEL, RIG, CALM, MAN, SHEET = (second[k] for k in ('brief', 'SKEL', 'RIG', 'CALM', 'MAN', 'SHEET'))
ART = 'soulwork/art/concepts/'
PERSON = ' An ordinary grown-up person and no monster, but NOT an everyday one: the bare black shape, from behind as well as from the front, must be known at once at 10 metres and be mistaken for nobody else; not symmetrical, nothing new, nothing tidy. Cloth is dull like felt, never shining.'
HUES = '\n- Only black, grey and white of ink; no colour anywhere on it.'

brief('sw-grinder', """The grinder: a very tall woman who only sharpens what is old and never makes anything new. She speaks to the blade, not to the one who stands there. About sixty, big boned, she would be 1.92 m if she stood up, broad round shoulders bent over the work for decades, long strong forearms, big hands grown thin; a long calm face with a heavy jaw and lowered lids, grey hair tied at the back with a strip of rag, some of it fallen out.
A dark wide work dress with sleeves pushed up, over it a stiff leather apron to the floor whose lap is worn PALE by iron dust; round neck and shoulders a thick shawl, crossed and knotted behind.
She SITS on a low block, knees wide, and between them stands A LONG FLAT WHETSTONE in a wooden trough, 0.70 x 0.22 m, its middle hollowed out by use, paler than all the rest; on it a long old knife without a handle guard. Behind her left shoulder leans a BUNDLE OF SEVEN OLD BLADES of different length in a split basket, all points turned AWAY from the visitor, towards the wall. A big dark hill of a woman, a pale lap, a pale stone, a comb of blades beside the head: that is the sign of her.
HER HANDS ARE NOT STEADY ANY MORE and she hides it: the left hand always presses flat on the stone, fingers spread, the wrist locked, so that nobody sees. NEVER SHOW ANY TREMBLING: one only sees how hard she presses.""" + PERSON,
  'The player stands 1.5 to 3 metres in front of her, a little above, on the steps that go down into her shop, and talks; the light comes from the open door before her.', 3500,
  SKEL + """- She sits: the origin is on the floor under the block she sits on. MESHES: 'body', 'knife' (skinned to handR only), 'stone' (stone and trough, root only), 'blades' (basket and blades, root only, at most 260 triangles) and 'box' (a flat tin box, 0.16 x 0.10 x 0.05 m, full of dark iron dust, skinned to handL only; the game shows it only in 'gives'). One texture 1024 x 1024.""" + HUES + """
- """ + RIG + CALM + """  'stay' 6.0 s loop: the right hand draws the knife slowly along the stone, away and back, three times; the left lies pressed on the stone's end and does not move; at 4.6 she stops, holds the blade level before her eyes, looks along the edge, lays it down again.
  'talk' 4.0 s loop: the knife rests on the stone; she speaks down to it; once the face comes up half way, not up to the visitor, and sinks again; the left hand presses harder.
  'flinch' 1.2 s, from and to the first pose of talk: struck; she only lays her forearm over the knife so that nobody gets cut, looks at the hand and not at the one who did it.
  'gives' 2.8 s, from and to the first pose of talk: the left hand comes off the stone for the first time, brings the box from her lap, holds it out to the front at 1.2 (0.6 m before the breast, held until 2.0), face still on the stone, goes back.
  'stay2' 6.0 s loop, after she has handed it over: the same work, but now BOTH hands lie loose on the blade, shoulders have sunk, long even strokes, four of them; she no longer tests the edge.
  'talk2' 4.0 s loop: like talk, both hands open in her lap, palms up; the face comes up all the way to the visitor once, only for a moment.""", SHEET,
  MAN + [ART + 'street.jpg'])

brief('sw-claimer', """The claimer: a man who has walked down here to take back the weight he once gave away, and who cannot tell which of the many blocks of lead is his. About fifty-five, 1.72 m, thin, stooping, friendly and embarrassed, as in a cloakroom when one has lost one's number. A round nearly bald head with a wreath of grey fluff, big ears, raised eyebrows, a small mouth that starts to say something.
A good old overcoat, MUCH TOO WIDE for him now: once it fitted; it hangs in deep folds, shoulders half way down the upper arms, hem at the ankles, sleeves over the fingers; dark, the hem white with dust. Under it soft slippers. On his back, on two strings, AN EMPTY FRAME FOR CARRYING, light laths, 0.50 x 0.75 m, higher than his head, with a folded cloth tied to it: he brought it along to take his weight home, and one looks through it. A thin man in a coat for two with an empty frame above his head: that is the sign of him.
He STANDS bent forward, both hands on the knees or on a block before him.""" + PERSON,
  'The player stands 1.5 to 3 metres in front of him in a hall under the ground, among a hill of grey lead blocks that all look alike, and talks; a little light from below.', 3400,
  SKEL + """- He stands: the origin is on the floor between his feet. MESHES: 'body' (with coat; hem and sleeves swing a little), 'frame' (chest only, at most 200 triangles), 'block' (a plain cube of lead with worn edges, 0.30 m, no writing, on the floor 0.55 m before his feet, skinned to root only) and 'load' (the same cube again, skinned to chest only, held before the belly: the game shows either 'block' or 'load'). One texture 1024 x 1024.""" + HUES + """
- """ + RIG + CALM + """  'stay' 6.0 s loop: bent over the block he wipes its top with the sleeve, lays an ear on it, listens; straightens up half way, looks at the next one beside it, back again.
  'talk' 4.0 s loop: hands leave the block, the right one shows a size in the air, a different one each time; he smiles as if to excuse himself; the sleeve falls over the hand, he pushes it back.
  'flinch' 1.2 s, from and to the first pose of talk: struck; one step sideways, both hands on the block so that it does not fall, then an apologising nod.
  'lifts' 3.0 s, once, from the first pose of talk to the first pose of 'holds': squats, both arms round the block (it changes from 'block' to 'load' at exactly 1.2 s: hands and place must fit), rises heavily, for the first time stands straight under it.
  'holds' 5.0 s loop: stands with the cube in both arms before the belly, coat now filled by it so that it nearly fits, cheek laid against its edge; breathes, shifts his feet once.
  'talk2' 4.0 s loop: the same while speaking, looks down on the cube, then up, content.""", SHEET,
  MAN + [ART + 'lowpan.jpg'])
