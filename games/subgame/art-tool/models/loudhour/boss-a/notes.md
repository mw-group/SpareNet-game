# Grey Army • field and animation notes

The upper half of `sheet.png` pairs each patrol with its level boss. Read across the harbour and town, then the swamp and railway. The lower half repeats the line-up in outline ink. Rosa stands 64 pixels high at each machine's feet. The comparison uses the standing cast drawing, whose original painted height was 57 pixels. Her running poses keep their crouch.

## 1 • Sea-Dog

**Read the funnel.** The pilot spins the helm towards the pier. The oiler faces the wrong way, winds the whistle and ducks. The paddle turns backwards for a beat. That is the last safe moment to jump. A swivel shot cuts across the jump path, then the bow shuts on the boards. Let the boat hang by its teeth before it drops back into the water.

**Break order.** Hit the orange jaw clutch while the shears are shut. The swivel comes off with its pin. The paddle tears free and the oiler dives after the whistle. The second hit strips the gunwale, helm, lower blade and casing. The pilot bails out. The bent funnel still vents through the return pipe.

**Last target.** The hot bulb behind the paddle. The upper blade can still swipe once.

## 1 • Iron-Crab

**Watch the hanging boat.** The skiff swings out as the rear legs dig in. The outer pincer closes first. Its partner follows one beat later while the low bow gun rakes the ladder. Jump onto the bow turret, climb to the high gun and cross the bridge during recoil. The laundry snaps tight just before the stern gun fires.

**Break order.** Hit a glowing wrist on the backswing. The near hook tears away, the lookout ducks below and a hull plate takes the ladder with it. The long arm then drops at the port anchorage. The davit releases the skiff, the two low gun decks shear off and the mast folds over the bridge. Leave the eight feet cycling out of time.

**Last target.** The starboard ratchet above the third near leg. Its boom still moves beneath the high gun.

## 2 • Twin-Car

**Follow the drivers' noses.** Each driver tugs a lever and calls for a different gear. The centre tyre spins while the other two brake. Both guns fire outwards. The car kicks one body length towards the driver who let go last. Jump as the brass vent goes dark.

**Break order.** Break the centre regulator. The levers fly out and the front gun jams loose. The rear driver still fires as the car reverses. Hit the exposed gauge to throw the middle wheel and stack. Both drivers duck into their cabs and the rear gun falls away.

**Last target.** The hot pressure gauge between the two surviving wheels. The loose spring can still bounce the chassis over a low shot.

## 2 • Gate-Breaker

**Count the windows.** The ground gun fires level, the middle pair sweep the balconies and the roof mortar lobs over cover. The three furnace windows flare from bottom to top. When the coffee pot lifts, the track stops and the ram extends 77 pixels in two strokes. The retained sleeve gives the shoe a short pause inside the wall.

**Break order.** Shoot the shutter frames on recoil. The ladder, upper railings, one middle barrel, faceplate and one track skirt go first. Crack the ram shoe on the next extension. The roof and lower rooms collapse, the crews escape and two bogies seize. The remaining middle room hangs from the service annex.

**Last target.** The middle pressure lamp. The snapped piston has a second small hot end that can interrupt its short jab.

## 3 • Walkers

**Watch the coffee pot.** The thin walker bends at the knees until the pot swings out. Its neck extends for a high steam lance. The round boiler spreads its boots and vents low, then both lead fists shoot forward. Pass between the jets or duck the high one on the upper walk. Stagger the return steps so that the thin walker has to wait for its partner.

**Break order.** The round lid and short chimney blow first. Both rear mitts drop and the tall bib falls off with the pot. Next the round pressure shell splits, the long flue goes and both trailing arms detach. The knees still work.

**Last targets.** Two independent glowing cores, one in each spine. Each survivor keeps its lead fist. Stop one to make the other stumble over its abandoned boot path.

## 3 • Mud-Turtle

**Watch the reeds.** The periscope dives. Reed tips tilt outwards as the submerged tank rises. Five mortar mouths pitch apart and recoil in sequence. Three brass wheels then spin, raising the grilles and flushing the walkways as the shells come down. The snout knocks back anyone camped beside the first gate.

**Break order.** Hit the left gate wheel as it rises. The grille, periscope and two mortar mounts leave with the muddy outer plates. The other three mounts tear free on the next volley. The snout cap and outer sluices buckle, exposing the buoyancy tank.

**Last target.** The centre gate's orange pump. Its discharge continues until the pump stops.

## 4 • Roof-Twins

**Listen for the missed turn.** Pepper cranks while Salt sights down the upper barrel. The belt jerks, the crank pauses and both brothers lean back. Two rows of tracers cross the roof, one just above the other. Clear them together. The trolley rolls a wheel turn backwards before the brake catches.

**Break order.** Strike the feed while it is straight. The belt jumps loose. The brothers bare their teeth and hand-feed the guns. Next hit the brass crank during its pause. The upper receiver breaks off, both hats fly away and the brothers slump against the bent mount. The lower barrel drags on its hinge.

**Last target.** The coal-coloured clutch under the guns. Popping it disengages the trolley and lets the brothers coast out.

## 4 • Black-Plough

**Watch the shovel.** The stoker lifts it the wrong way round. The fire door rises, the wheels slip and the pin lights brighten. The lower share scoops under a wagon as the upper blade closes. The train pulls the wreckage into the gap, then spits the splinters along the roof.

**Break order.** Shoot the pins while the blades separate. The snow slides off, the first connecting rod snaps and two boiler covers strip away with the external line. The front dome and loose coal go overboard. Then the upper share, other rods, chimney, tender and two wheels give way. The stoker abandons the shovel and jumps clear.

**Last target.** The exposed furnace behind the missing fire door. Stay off the track until the lower share stops dragging.

## Assembly

Run `python3 build.py` in the project folder to regenerate the delivery and review sheets. Run `python3 verify.py` to test the exported files independently. The build uses the local references, Pillow and NumPy. The drawing programs contain the final native-pixel geometry. No model call or connection is needed to rebuild.

Each JSON file uses a top-left origin with positive y down. Crop the atlas at `rect` in x, y, width, height order. Composite the crops at `position` in ascending `order`. All resting positions are absolute. A turning centre on the canvas is `position + pivot`. An external pivot can sit beyond the crop, as on a hat rotating about the wearer's neck.

For the attack key, apply `attack` as a translation in the parent's axes and a counterclockwise rotation in degrees about the local pivot. Inherit the parent transform once. Round to the nearest pixel. Leave room around the resting canvas for extended mechanisms. See `Rig.pos` and `Rig.render` in `ink.py`. The shots add scenery, heroes, shells, water, smoke and debris after posing the mechanisms.

`lost` gives the first damage state in which a piece detaches. Children depart with their parents. The worn and wrecked PNGs also include torn edges, new faces and bent parts drawn by the build. Hiding parts alone will reproduce only the removals. All three states share one origin.

Use pale yellow for the small tip of a muzzle flash for at most two frames. The amber furnace and clutch colours can hold. Use nearest-neighbour sampling. Only the large shots are scaled in this delivery.

## Count check

Counts refer to the intact side view. Far wheels share their axle's silhouette. In the damage columns, barrels count even when jammed. A broken tool remains counted while attached.

| Boss | Running gear, intact → worn → wreck | Weapons, intact → worn → wreck |
| --- | --- | --- |
| Sea-Dog | 1 → 0 → 0 paddle wheels | 1 → 0 → 0 guns, 2 → 2 → 1 blades |
| Iron-Crab | 8 → 8 → 8 legs | 3 → 3 → 1 cannons, 4 → 3 → 0 claw blades |
| Twin-Car | 3 → 3 → 2 wheels | 2 → 1 → 0 guns |
| Gate-Breaker | 7 → 7 → 5 road wheels | 4 → 3 → 0 barrels, 1 ram with a detachable shoe |
| Walkers | 4 → 4 → 4 legs | 4 → 2 → 2 mitts, 2 steam outlets |
| Mud-Turtle | 2 armoured floats and 1 tank | 5 → 3 → 0 mortars, 3 → 3 → 1 sluices |
| Roof-Twins | 2 → 2 → 2 trolley wheels | 2 → 2 → 1 barrels |
| Black-Plough | 6 → 6 → 4 wheels | 2 → 2 → 1 shares |

The two gunners each have two legs and two gloved arms. Their closed fists show grouped knuckles and a thumb. Each walking machine has two three-plate mitts with opposed thumbs and two articulated legs. Cabin crews are waist-up cutouts with two gripping hands each. Legs stay below the coaming. The heroes retain the hands and weapons of the supplied poses.

## Animation review

Check the time between the two pincer strikes in a four-player playtest. The near wrist crosses the high turret in projection. Keep the turret platform active while the claw passes. Check the gap between steam jets against the jump arc, especially with network delay. The shots show contact poses. Warning durations and collision shapes still need tuning in the game.
