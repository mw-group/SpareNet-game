# The Grey Army · encounters five through eight

## Using the art

Open `sheet.png` at native size. The first row ends with Grava on foot. The second row ends with his walker. The last two rows show Hundred Feet stretched straight and Iron Crown over two screens. Each comparison uses a 64-pixel standing Rosa. Silhouettes use the deepest violet ink in the game palette.

The attack pictures are one 640 × 360 camera each. The matching large pictures show the same pixels at display size. The end of the drill train and the stern of the battleship can be off camera. In play, keep the attack cue inside the camera. Use pale yellow at the centre of a spark for one frame, at most two. Never wash the whole picture in light.

### Assembly

* Load the transparent atlas in each JSON file’s `atlas` field. Allocate an empty RGBA image with the given `canvas` dimensions. Use `parts` for the intact drawing, or a complete list from `frames.worn`, `frames.wreck` or `frames.surrender`. Grava alone has a surrender frame.
* Draw in ascending `z`. Copy the rectangle `rect` given as left, top, width, height to `xy` on the canvas. Reused rectangles are intentional. Origins are upper left with downward positive Y. Coordinates denote pixel centres. All rest transforms have zero rotation.
* The joint is `xy + pivot`. The pivot is local to the cropped piece and the placement is absolute. Use `parent` to propagate motion about the parent’s joint. Retain the original absolute positions when the parent is at rest. Drawing order and parent order can differ. A missing parent field value means a free assembly. A part can break away by dropping the parent and retaining its current world position.
* Each state carries its own registration. The worn and wreck lists include cuts in the metal, loose leads and separate fire where applicable. Swap complete lists at a damage threshold. Play the actual break between poses by throwing the outgoing pieces, then switching to the exposed backing. The combat pictures show attack timing and staging. Additional sparks, debris, extended springs and beams are drawn in the scene program.
* All timing below describes proposed behaviour. Allow a full readable cue before each attack, including after a phase change. Collision shapes, interpolation and network timing still need a gameplay pass.

## Level five · the quarry

### Warden Digger

The warden tugs both levers, the three keys kick forward and the bucket turns teeth up. The boom then drives the shovel into the deck and drags it left. When the cage roof hops twice, three hot coals arc over the bucket. Stay close to the shovel heel during the high throw.

Pivot the boom at its base, the stick at the elbow and the bucket at its hinge. Let the key ring lag a beat behind the reversals. Hit the brass catch first. The door slides up, the cage catches fire and the warden leans on the controls. Break the elbow next. The bucket, outer stick and cage tip off together. The near belt opens and the second bogie comes away. **The exposed firebox below his hands** still drives a short, desperate charge.

### Hundred Feet

Loose chips fall along the intended route. The shift whistle opens on the tail, the feet fold up and the visor rises. The two short bits spin first. When the long bit catches up, the head punches through the wall, doubles back along the ceiling and rakes the low platform. A spare work mitt swings under the whistle.

Use `hundred-feet-segment.png` twenty times, from the tail towards the head. Place the first centre at (179, 33) and step 58 pixels along the path. The tile pivot is (33, 15). Turn each link along the tangent and alternate the three near toes with the two darker far toes. At rest, draw links 19 down to 00, then the head and tail. The JSON module list gives the exact top-left positions and local pivots. Turn the three bits independently about their long axes.

Shoot the hot collars while a bit is pulling free. The upper cutter and whistle go first, followed by scattered sleeves and feet. The lower cutter, tail point and visor go next. The centre bit can still lunge. **The orange seam behind the visor and the exposed couplings** take damage during that last pull.

## Level six · the crossing

### Red Kestrel

The ace checks his moustache. His scarf goes straight, the upper wing tips left and the propeller skips a beat. He dives across three firing lanes. The nine barrels recoil in threes with a gap after the last volley. On the return pass he can clip the players with his wheels.

Break the tail fin, lower wing and three of the guns. The six surviving barrels now fire in pairs. Take the top wing, gear and propeller next. The middle wing and two guns stay bolted to the drum for one low glide. **The brass spinner and hot slot behind the drum** are vulnerable as the nose comes up.

### Still Cloud

The washing goes slack when the engines reverse. The gun castle swings left under its nine chains. The forward battery fires high to low. The pointed roofs then glow in sequence and four columns of fire cut the deck. The dark interval between two lit roofs is safe.

The forward engine and its propeller tear away first. The washing, middle fin, two small spires and three guns follow. Hit the aft engine to pull the remaining weight off centre. Five chains, the brow and most towers go overboard. The central spire and two barrels keep firing. **The two exposed engine grilles and the central lantern** share the remaining pressure supply.

## Level seven · the city railway

### Light Gun

The two beams sweep in opposite directions. The nearer one stops, the farther one crosses it and the coffee pot lifts off the tender. The barrel kicks back as the big shell follows the last lit line. The carriage immediately rolls forward behind the cowcatcher.

Shoot the forward lamp and the low rail. The rear lamp continues to track but the gun sags towards street level. Break its yoke and the breech collar to drop the barrel, tender, plough and centre wheel. **The glowing furnace between the two surviving wheels** powers the final runaway pass.

### Four Generals

From the front, the stout chairman points, the thin baron objects, the tiny bugler protests through a loudhailer and the oldest raises his fist. Each has a steering wheel. Their conflicting turns wind the four lifts. When the bugler takes a breath the turrets spring up in steps and the cannons fire across the city. Duck the low shot and move while the lifts compress.

Rock each officer separately. Turn the corresponding `helm` and grip about the wheel hub. The bugler has both hands occupied and lets his wheel spin. Break the baron’s lift first. His seat ejects and the first pair of springs gives way. The chairman goes next, taking the apron and belt with him. The bugler loses his barrel but keeps calling the shots. **The oldest general’s lit breech and the exposed lift boilers** still feed one working cannon.

## Level eight · the palace

### Guard Captain

The captain once stood second to Ines. She recognises the shield drill. She plants her rear heel, lets her plume fall forward and taps the tower rim with the guard of her sabre. A short step becomes a sudden crossing slash, followed by a shield drive. Move through the space behind her when the point passes.

Her first missed block dents the gold scroll and opens a crack across the plate. She snarls and cuts lower. Break the shield crown, plume and sabre tip on the second parry. She drops to one knee with her sword hand still out. **The coal slit in the shield and the brass clasp under the breastplate** are exposed during recovery. The broken blade still has a short reach.

### Iron Crown

Keep a 640-pixel camera on the active end of the 1,280-pixel machine. The terrified stoker hangs on to his hatch as the light dips, the main battery slides forward and the claw opens. The gun fires above the claw, the jaws close at the middle platform and the three-tooth ram drives along the floor. The claw uses the digger’s two-stage reach. The ram repeats the rail plough’s low charge.

The bottom jaw, searchlight, shortest funnel, anchor, outer plates and two wheels go first. The damaged gun now droops into the claw’s lane. Break the upper jaw pin and recoil bed to release the entire battery. The ram, belt and another funnel then fall away. **The glowing cells behind the skirts and the socket beneath the crown** are the final targets. Release the bridge before the drive boxes collapse.

The bridge parts reuse the walker artwork. For the intact transfer subtract (627, 0) from the ship coordinates of the shared bridge pieces. Leave the ship’s `bridge-socket` and `communications` behind. Unfold the two thighs, pistons and shoes from under the walker’s `socket`. Use the intact bridge during the lift if Grava starts the last fight with his cap and coronet.

### Marshal Grava

Grava points at a landing spot with one hand while pulling a lever with the other. A shoe turns sole out, the opposite knee locks and the crown sinks. His stamp throws a low pressure wave along the carpet and sends brass medals bouncing in a higher arc. Jump the first wave and let the medals pass overhead.

Strike the unloaded knee pins first. The crown tilts and Grava points more wildly. Strip the coronet and skirt to knock his cap off and leave the hoses swinging. **The central orange grille** is now open, but both feet can still stamp. At zero pressure the bridge settles. Switch to `marshal-surrender.png` on the same baseline. There are two boots, two open five-digit gloves and two rows of four large medals. Stop all attack collision as he raises his hands.

## Count sheet

Counts describe the intact side view. The damage lists identify each surviving piece by the same ID. Hands behind a fairing or shield stay behind it. At game size the fingers of a closed glove form a single group.

| Boss | Running gear | Weapons and moving equipment | Crew |
| --- | --- | --- | --- |
| Warden Digger | Two belts, four near bogies | One shovel, one cage, three keys | One driver, two hands on controls |
| Hundred Feet | Twenty links, one hundred toes | Three bits, one whistle, one tail cone | One spare mitt on a hook |
| Red Kestrel | Two main wheels, one tailwheel | Three wings, nine guns, one two-blade propeller | One ace, arms below the cockpit rim |
| Still Cloud | Two engines, two two-blade propellers | Seven guns, six spires, nine chains | Laundry on the envelope |
| Light Gun | Three visible rail wheels | One cannon, two lights, one ram | One coffee pot |
| Four Generals | Ten road wheels, four steering wheels | Four turrets and barrels, one loudhailer | Four officers, two arms each, legs below deck |
| Guard Captain | Two boots | One sabre, one tower shield | Two arms, shield hand behind the plate |
| Iron Crown | Fourteen visible wheels | One main gun, one two-jaw claw, one three-tooth ram, three funnels | Grava and one stoker, four hands above deck |
| Marshal | Two articulated legs and shoes | Two stampers and loose medals | One pilot, two arms, two legs on foot |

## Rebuild

Run `python3 build.py` from the project folder with Pillow and NumPy. The five local studies and original references are the source material. The build needs no external service. It writes the art and these notes to `out/`. The contact sheets and audit report are in `review/`. Run `python3 verify.py` separately to check the published files. It reads the atlas pixels and JSON afresh.

The reference repetitions measured 5× for the cast, 4× for the run, 6× for the foes and 3× for the scene. The cast’s Rosa was 57 pixels tall after recovery. Seven rows through the drawing bring the standing pose to 64. Running poses retain their lower stance. Every visible swatch in the 16 by 6 palette comes from those references. The comparison silhouettes use violet-brown instead of pure black.
