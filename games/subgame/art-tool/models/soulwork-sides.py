# Writes the briefs of the foes' steps to the side, made on their accepted rigs: python3 soulwork-sides.py [names]. Order and state: soulwork/docs/JANUARY.md.
# After them figure.ts has to use them: gait() takes <walk>-left and <walk>-right where the file has them and then turns the body no more; the swallower plays gulp-carry while the hero hangs in his hands.
# Speeds are those measured in the game (soulwork/docs/FAULTS.md, 103 to 105); the game plays a clip between 0.4 and 1.7 times as fast as it is.
import os, runpy, sys
here = os.path.dirname(os.path.abspath(__file__))
foe = runpy.run_path(os.path.join(here, 'soulwork-foemoves2.py'), run_name='lib')['foe']

LOOPS = """THESE ARE LOOPS, no blows: there is no HIT, no warning and no held pose; where the text below speaks of blows it does not count. Each loop begins and ends in the same pose with the same speed, and that pose lies near the first pose of '{rest}', so that the game can blend from one into the other in 0.16 s."""
SIDE = """  {n} {walk}-left, {long:.2f} s, loop: it goes to ITS OWN LEFT (+X in the file as it is exported, front towards +Z) at {v} m/s, {far:.2f} m in one round, while hips, breast and eyes stay on the hero straight ahead. {how}
  {m} {walk}-right, the same to its own right. Not a plain mirror image where the figure itself is not the same on both sides: the load, the weapon and the bad leg stay where they are."""
FEET = ' The feet NEVER cross: the leading foot reaches out to the side, the weight goes over, the other is drawn up after it. At every moment one foot stands, and it moves against the way at exactly the speed given.'

def side(name, who, walk, rest, v, long, how, n=1): return SIDE.format(n=n, m=n + 1, walk=walk, long=long, v=v, far=v * long, how=how + FEET)
JOBS = {}
def job(name, who, rest, moves, weight): JOBS[name] = lambda: foe(f'sw-side-{name}', who, f'sw-{name}', LOOPS.format(rest=rest), moves, 'One or two of them, 2 to 8 metres away, seen from the front and a little from above.', weight)

job('hookarm', 'the hook arm', 'idle', side('hookarm', '', 'walk', 'idle', 1.8, 1.0, 'It stalks: long, low steps, knees bent, the hook held back and out so that it never touches the floor; the hook arrives a moment after the hip.'),
    'It keeps its distance and waits for its moment: watchful, dry, long-legged.')
job('leadback', 'the lead carrier', 'idle', side('leadback', '', 'walk', 'idle', 0.85, 1.5, 'Two heavy steps in one round. Each time the load on the back tips over to the side first and he has to step after it to stay beneath it.'),
    'The load goes where it likes and the man follows. Slow, never quite in balance.')
job('swallower', 'the first boss, the Swallower of Weights, in his HEAVY shape', 'idle', side('swallower', '', 'walk', 'idle', 0.8, 2.0, 'Two steps in one round, each as if a house were set down; the belly swings on after every step and pulls back.') + """
  3 gulp-carry, 0.90 s, loop, straight ahead at 3.4 m/s, 3.06 m in one round: the hero, 1.8 m tall, is held before the chest between both hands, as in 'gulp' at 1.70 s, and this loop lies near that pose. He hurries with his catch to the door, nobody knows how far it is: two long, heavy, rolling strides of a very fat giant in one round, bent over what he holds, elbows out, careful with
    the hands and careless with everything else, the belly swings from side to side against the legs.
  4 gulp-set, 0.90 s, NOT a loop, no step: begins in the first pose of gulp-carry. He stops dead, the belly goes on; the hands go down and forward and open at 0.40 s, 1.2 m before the root, 0.2 m above the floor: he sets him down, gently. Looks at him for a breath, bent, empty hands open; ends in the first pose of 'idle'.
  5 walk, 2.20 s, loop, straight ahead at 1.2 m/s: the walk of the accepted file made anew, because its standing foot slips by more than 1 m/s: same bearing, same weight, but the foot that stands really stands.""",
    'The heaviest thing in the city, and he means it well. Every step costs him a breath.')
job('leaner', 'the leaner', 'idle', side('leaner', '', 'walk', 'idle', 0.6, 1.4, 'It leans to the side it goes to as if a wall stood there, and steps under itself only when it would fall.'),
    'It has leaned on others all its life; when nobody is there it leans on the air.')
job('shutin', 'the shut-in, a wardrobe with somebody in it', 'idle', side('shutin', '', 'walk', 'idle', 0.9, 1.3, 'The wardrobe is walked like a piece of furniture one moves alone: corner after corner, tipping over the one that stands. The door swings a hand wide and falls to again.') + """
  3 walk, 1.30 s, loop, straight ahead at 1.2 m/s: the walk of the accepted file made anew, because its feet sink 50 mm into the floor and slip half of the time: same bearing, soles on the floor, never below it.""",
    'A heavy box and two feet beneath it that are not used to being outside.')
job('striker', 'the striker, one of a pair', 'stands', side('striker', '', 'trudge', 'stands', 1.0, 1.2, 'The haft lies across the body, the head of the hammer hangs low on the right and swings half a beat behind.'),
    'A craftsman who changes his place at the piece, no more than needed.')
job('ladler', 'the ladler', 'holds', side('ladler', '', 'shuffle', 'holds', 0.8, 1.6, "Small, sliding, level steps; the ladle does not rise or fall by more than 10 mm and the mesh 'lead' stays level in every frame.") + "\n" + side('ladler', '', 'hurries', 'hollow', 1.8, 0.9, 'EMPTY, these two begin near the first pose of \'hollow\', the ladle on the shoulder: quick, clumsy side steps, hood turned back towards the pool.', 3),
    'As long as the ladle is full nothing else exists for it. Empty it is ashamed.')
job('trimmer', 'the trimmer', 'snips', side('trimmer', '', 'scurries', 'snips', 2.0, 0.44, 'Four quick, tiny steps in one round, joints close to the body, both blades shut and pointing down.'),
    'Quick, dry, neat, nervous like a bird; grown up and tired behind all the haste, never childlike.')
job('miscast', 'the miscast, a creature of lead things in three forms', 'crouches, towers or spreads', side('miscast', '', 'creeps', 'crouches', 1.6, 0.9, 'LOW: the limbs on the side it goes to stretch out thin, take hold, and the rest is drawn after them along the floor.') + "\n"
    + side('miscast', '', 'stalks', 'towers', 1.0, 1.6, 'TALL: like a ladder walked from one foot to the other.', 3) + "\n" + side('miscast', '', 'sways', 'spreads', 1.2, 1.3, 'LONG: the ribs swing out to the side and pull the frame along.', 5),
    'Lead that remembers. No muscles: it leans, tips, slides; each piece arrives a moment after the last. Not a beast, not a man, never funny.')

if __name__ == '__main__':
  for n in sys.argv[1:] or JOBS: JOBS[n]()
