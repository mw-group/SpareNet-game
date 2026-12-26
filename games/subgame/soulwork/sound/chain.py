"""Lighter Than the Dead / the Chain: seven links, each as big as a house, on which a city hangs. Python and NumPy only.

    python3 chain.py [folder] [name ...]

Iron and felt must never be mistaken for each other: a foot on iron drags the ring of the whole link behind it, a foot
on felt has nothing behind it at all. Strokes and rooms are those of bear.py and high.py, which lie beside this file."""
import json
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
for up in [HERE, *HERE.parents]:
    for d in (up, up/'soulwork/sound'):
        if (d/'high.py').exists(): sys.path.insert(0, str(d)); break
    else: continue
    break
sys.dont_write_bytecode = True
import high
import bear as b
from bear import SR, TAU, S, U, clock, curve, ramp, edge, drift, noise, filt, unit, db, put, knock, cloth, strain, scatter, mass, begin, finish, piano, bow, hz
from high import D2, low_pass, sway, wind, hum, drone, pipe, rope_run, bare

ONLY = set(sys.argv[2:])
# A closed ring bends in pairs: its tones stand to each other as those of a hoop, far apart and never a chord.
HOOP = [1, 2.83, 5.42, 8.77, 12.86, 17.7]

def link(at, g, p=0, f=92, d=2.4, hard=.5):
    # The whole link answers. Heavier and harder strokes wake more of it and longer.
    t = clock(d); x = 0
    for i, r in enumerate(HOOP):
        fr = f*r*U(.996, 1.004)
        if fr > 7000: continue
        a = [.8, 1, .75, .5, .32, .2][i]*(1 if i < 2 else hard**(.4*(i-1)))
        x = x+a*(np.sin(TAU*fr*t+U(-.6, .6))+.7*np.sin(TAU*fr*(1+.0021/(i+1))*t+U(-.6, .6)))*np.exp(-t*(1.25+.62*i)*2.4/d)
    put(at, x*edge(t, .0012+.006*(1-hard), .2), g*.5, p)

def iron(at, g, p=0, f=92, hard=.5, d=2.4):
    knock(at, 'link', 410*U(.95, 1.05), .5*g, p, .7, hard); knock(at, 'lead', 170*U(.96, 1.04), .55*g, p, .9, hard*.7); link(at+.001, .55*g, p, f, d, hard)

def grate(at, d, g, p=0, f=620, speed=60, bend=1.):
    # Iron over iron.
    strain(at, d, f, g, p, bend, 'grit', speed); t = clock(d)
    for r, a in [(1, 1), (1.47, .6), (2.31, .5), (3.62, .3)]:
        put(at, np.sin(np.cumsum(TAU*f*r*(1+.004*drift(t, 30)))/SR)*np.clip(.5+.6*drift(t, 23), 0, 1.4)*edge(t, .02, .08), .1*g*a, p if np.isscalar(p) else 0)

# Places ---------------------------------------------------------------------
def airs():
    # Inside a link on iron; the game plays it a little faster from link to link, so the wind rises with the height.
    begin('air-link', 14, True)
    wind(.36, 170, 820, (1, 3, .2), (3, 2, 1.4)); t = clock(14)
    for f, g, p, k in [(196, .3, -.4, 1), (554, .13, .5, 2), (1062, .05, -.1, 3)]: put(0, noise(t, f*.985, f*1.015, 0, True)*sway(t, (k, 5, k), (k+2, 2, 1)), g, p)
    grate(9.3, .6, .05, .5, 410, 30); finish(-33, .36, 3)
    # Straw, quilts, felt to the ceiling: every sound ends where it is made.
    begin('air-padded', 14, True)
    wind(.3, 120, 420, (1, 2, 0), (2, 1.5, 2), color=.9); hum(4.2, D2*.75, 5, .2, .2, 1.4, 1.2)
    for i in range(4): bare(8.6+i*.7, .16, -.3+.2*i, 104)
    low_pass(1300); finish(-37, .04, .3)
    # The seventh: open, narrow, very high.
    begin('air-gap', 14, True)
    wind(.5, 260, 1500, (1, 4, .3), (2, 3, 1.9)); wind(.2, 1400, 4600, (1, 4, .6), (4, 2, .7)); t = clock(14)
    for f, g, p, k in [(294, .16, .5, 1), (831, .1, -.5, 2), (1593, .05, .2, 1)]: put(0, noise(t, f*.988, f*1.012, 0, True)*sway(t, (k, 7, k), (k+1, 3, 2)), g, p)
    finish(-32, .22, 2.4)
    # The padded chain at the gap: hand-thick, taut between two people, on an iron rim.
    begin('two-chain', 8, True)
    drone(D2*1.5, .24, 0, .5)
    for i, at in enumerate([.3, 1.6, 2.5, 4.1, 5.5, 6.6]): grate(at, .7, .22*[1, .6, .8, 1, .5, .7][i], .1*(-1)**i, 370+20*(i % 3), 26, 1.1); knock(at+.62, 'link', 520+30*i, .1, 0, .7, .3)
    finish(-28, .18, 1.6)
    # Down a cable as thick as a waist, slowly, the whole city below.
    begin('cable-slide', 4, True)
    t = clock(4); put(0, noise(t, 260, 2300, .55, True)*sway(t, (2, 2, 0), (5, 1, 1)), .6); drone(D2*2, .32, 0, .5, (1, 2)); wind(.3, 700, 3600, (1, 3, 0))
    finish(-24, .06, .8)

def signs():
    # The whole Chain takes up the load once more: every half minute, felt more than heard.
    for j in (1, 2):
        begin(f'chain-bears{j}', 8); hum(.05, D2*.5, 7.8, 1, -.1, 1.7, .22); hum(.4, D2*(1, .75)[j-1], 7, .4, .2, 2, .4)
        for i in range(3): strain(1.6+i*1.1, .7, 118+9*i, .16, -.5+.5*i, 1.1, 'grit', 15)
        finish(-27, .3, 3, tail=1.6)
    # Somebody drags a chain over the iron above him; always one link ahead.
    for j in (1, 2):
        begin(f'chain-drags{j}', 5)
        n = 7+j
        for i in range(n):
            at = .1+i*.5*(1+.05*(i % 3)); p = (-.6+1.2*i/n)*(-1)**j; grate(at, .34, .34, p, 440, 52, .9)
            for k in range(3): knock(at+.05+k*.09, 'link', 480+60*k, .22*U(.6, 1), p, .8, .4)
        link(.1, .2, 0, 92, 4); low_pass(1500); finish(-28, .36, 2.2, tail=.9)
    for j in (1, 2):
        begin(f'joint-padded{j}', 1.6); knock(.02, 'pad', 88+8*j, 1, 0, 1.6, .15); strain(.02, 1, 130, .24, 0, .9, 'twine', 23); cloth(.05, 1, .5, 0, 180, 1100); low_pass(1500); finish(-27, .05, .3, tail=.4)
        begin(f'joint-bare{j}', 2.6); grate(.02, 1.3, .7, -.1, 690+70*j, 44, 1.12); iron(1.28, .5, .1, 104, .7, 1.3); finish(-26, .3, 2, tail=.7)
    # Feet. Iron first: three on the same link, then felt, straw.
    for j in (1, 2, 3, 4):
        begin(f'step-link{j}', 1.3); iron(.002, .5, 0, 92+2*(j % 3), .42+.04*j, .4); link(.003, 1, 0, 92, 2.6, .6); finish(-24.5, .1, .9, tail=.6)
        begin(f'step-felt{j}', .24); cloth(.001, .15, .8, 0, 200, 900+90*j, (0, 1, .4, .5, .8, 0)); knock(.002, 'pad', 82+5*j, .8, 0, .62, .05); low_pass(1250, 60); finish(-27, 0, tail=.06)
        begin(f'step-straw{j}', .34); cloth(.001, .28, .5, 0, 900, 5200, (0, 1, .5, .7, .6, 0), .9)
        for i in range(7): knock(.01+U(0, .22), 'oak', U(1500, 3300), .16, U(-.3, .3), .16, .7)
        knock(.002, 'pad', 100, .4, 0, .6, .1); finish(-27, 0, tail=.06)
    begin('land-link', 3); iron(.002, 1, 0, 92, .75, 3); mass(.002, .9, 62, 1, 0, .4); finish(-19, .24, 1.8, tail=1)
    begin('roll-link', 2)
    for i, a in enumerate((1, .6, .8, .5)): iron(.005+i*.11, .6*a, -.2+.13*i, 92, .5, 1.6)
    cloth(0, .5, .5); finish(-21.5, .18, 1.3, tail=.7)
    begin('land-felt', .6); mass(.002, 1, 62, .7, 0, .95); cloth(.001, .4, .8, 0, 200, 1100); low_pass(1200, 40); finish(-23, 0, tail=.15)
    # He knocks; somebody above knocks back. One stroke each: the game counts them.
    begin('wall-knock', 1.5); knock(.002, 'oak', 330, .7, 0, .6, .6); iron(.002, .5, 0, 104, .6, 1.4); finish(-22, .16, 1.2, tail=.6)
    for j in (1, 2, 3):
        begin(f'wall-answer{j}', 1.3); knock(.002, 'oak', 255+9*j, .5, -.15, .8, .25); link(.003, .7, .1, 88, 1.2, .3); low_pass(1350); finish(-26, .4, 1.6, tail=.5)
    begin('crumb-rings', 2.2)
    for i, (at, g) in enumerate([(.002, 1), (.21, .5), (.35, .3), (.44, .2), (.5, .13)]): knock(at, 'lead', 640+20*i, .5*g, .1*i, .6, .9); link(at, .7*g, .1*i, 92, 2, .8)
    finish(-22, .3, 1.9, tail=.7)
    # The ear-tube on the wall: a foot, a drip, a breath of wind two links on.
    begin('tube-hears', 4); bare(.7, .5, 0, 118); bare(1.4, .5, 0, 116); bare(2.1, .5, 0, 114); grate(2.8, .6, .2, 0, 390, 30); t = clock(4)
    put(0, noise(t, 330, 420)*edge(t, .4, .8), .3); low_pass(1500, 230); finish(-27, .3, .8, tail=.7)

# Those who live there -------------------------------------------------------
def foes():
    for j in (1, 2):
        begin(f'listen-near{j}', 2.4); cloth(.05, 1.2, .3, 0, 300, 1500); grate(.5, .5, .14, .1, 460, 22); link(.6, .3, 0, 92, 1.6, .2); knock(1.4+.2*j, 'pad', 140, .2); finish(-29, .3, 1.6, tail=.5)
    begin('listen-lifts', .9); cloth(0, .7, .8, (0, -.2, 1, .2), 340, 2100, (0, .5, .8, 1, .6, 0)); strain(.05, .6, 220, .4, 0, 1.5, 'grit', 50); finish(-23, .14, .8, tail=.12)
    begin('listen-strikes', 1.8); iron(.002, 1.1, 0, 92, .9, 1.7); mass(.002, .6, 76, .8, 0, .4); finish(-19.5, .2, 1.5, tail=.7)
    # What runs through the iron to where he stands, 0.8 s before the rust leaps: the tone draws together to its end.
    begin('rust-runs', .8)
    t = clock(.8); q = t/.8; ph = np.cumsum(TAU*(260+520*q*q))/SR
    put(0, unit(np.sin(ph)+.6*np.sin(2.41*ph)+.4*np.sin(3.9*ph))*db(-12+15*q*q)*(1+.4*np.sin(TAU*(14*t+13*t*t))), .5); strain(0, .79, 480, .13, 0, 1.7, 'grit', 120)
    finish(-21, .05, .4, tail=.004)
    begin('rust-leaps', 1.3); grate(0, .5, .6, 0, 820, 140, .7); cloth(.0, .8, .9, 0, 700, 5200, (0, 1, .5, .3, .2, 0), .8); link(0, .7, 0, 104, 1.2, .8); finish(-19.5, .16, 1, tail=.3)
    begin('listen-falls', 2.8); cloth(0, .9, .6); iron(.5, .8, .1, 92, .4, 2.2); knock(.52, 'pad', 118, .7, 0, 1.2, .2); knock(.9, 'pad', 150, .3, .2, .9, .2); finish(-23, .26, 1.7, tail=.9)

    for j in (1, 2, 3):
        begin(f'linked-sways{j}', 2.6)
        for i, p in enumerate((-.4, 0, .4)): cloth(.05+i*.3, 1.5, .5, (0, p-.3, 1, p+.3), 260, 1500+100*j, (0, .4, 1, .7, .3, 0)); strain(.3+i*.42, .5, 200+22*((i+j) % 3), .2, p, 1.2, 'twine', 26)
        finish(-29, .22, 1.3, tail=.5)
    begin('linked-holds', 1); knock(.002, 'pad', 125, .9, 0, 1.2, .25)
    for i in range(4): cloth(.01+i*.09, .5, .5, -.4+.27*i, 280, 1900); strain(.05+i*.1, .3, 240+30*i, .3, -.4+.27*i, 1.5, 'twine', 80)
    finish(-21.5, .12, .7, tail=.2)
    begin('linked-parts', 2.6)
    for i in range(4): strain(.02+i*.31, .24, 270-20*i, .5, -.5+.33*i, .7, 'twine', 100); cloth(.2+i*.31, .8, .5, -.5+.33*i, 300, 2100); iron(.62+i*.33, .5*.8**i, -.5+.33*i, 92, .35, 1.4)
    finish(-22, .22, 1.4, tail=.7)

    for j in (1, 2):
        begin(f'scrape-near{j}', 2.2)
        for i in range(3): grate(.05+i*.68, .44, .5*(.8+.2*(i == j)), .3*(-1)**i, 760+50*i, 78, .86); cloth(.4+i*.68, .2, .2, 0, 1200, 6000)
        finish(-27, .24, 1.3, tail=.4)
    for j in (1, 2):
        begin(f'scrape-walks{j}', .9); iron(.002, .7, 0, 92+3*j, .5, .85); cloth(.08, .4, .4, 0, 800, 4200, (0, 1, .5, .6, .3, 0), .8); finish(-26, .1, .7, tail=.3)
    begin('scrape-cuts', .9); t = clock(.4); put(0, noise(t, 900, 5200, .3)*curve(t, 0, .1, .09, 1, .4, 0), .7); grate(.1, .5, .8, 0, 980, 170, .8); link(.1, .4, 0, 104, .7, .8); finish(-20.5, .14, .8, tail=.2)
    begin('powder-flies', 3); t = clock(3); put(0, noise(t, 480, 4600, .5)*curve(t, 0, .1, .14, 1, .5, .55, 1.4, .24, 2.9, 0), .9); cloth(.02, .5, .6, 0, 260, 1500)
    for i in range(26): knock(.4+U(0, 2.1), 'link', U(1900, 4200), .05*U(.4, 1), U(-.8, .8), .2, .8)
    finish(-23, .14, 1, tail=.8)
    begin('sack-bursts', 2.2); knock(.002, 'pad', 110, .9, 0, 1.2, .3); cloth(.0, .4, 1, 0, 380, 3000, (0, 1, .7, .4, .2, 0)); t = clock(2); put(.06, noise(t, 700, 5200, .4)*curve(t, 0, .2, .1, 1, .8, .5, 1.9, 0), .6); finish(-21.5, .14, .9, tail=.5)
    begin('scrape-falls', 2.8); iron(.3, .9, -.2, 92, .5, 2.2); iron(.66, .5, .3, 118, .8, 1.6); grate(.7, .7, .3, .3, 820, 60, .7); cloth(0, .9, .6); finish(-22, .24, 1.5, tail=.9)

    more()

def more():
    # Asked for by the moves in content/foes.ts. What warns has the length of its move and is loudest in its last moment.
    begin('linked-reaches', 1.1); cloth(0, 1.08, .8, (0, -.4, 1, .3), 280, 1900, (0, .25, .4, .55, .8, 1), .4)
    for i in range(4): strain(.05+i*.24, .3, 232+16*i, .3+.1*i, -.45+.3*i, 1.35, 'twine', 60+14*i)
    b.warn([0, -3, .12, -1, .22, -6, .42, 0, .52, -5, .74, 2, .82, -3, 1.09, 8.5])
    begin('linked-opens', .85); cloth(0, .84, 1, 0, 320, 2600, (0, .2, .35, .55, .8, 1), .35); strain(.03, .4, 210, .4, -.4, .8, 'twine', 60); strain(.3, .54, 262, .5, .4, 1.5, 'twine', 80)
    b.warn([0, -2, .1, 1, .2, -5, .4, 1, .5, -5, .66, 1, .84, 8.5])
    begin('linked-claps', .6); knock(.001, 'pad', 205, 1, 0, 1.1, .75); knock(.005, 'pad', 262, .7, .1, 1, .8); cloth(0, .3, .5, 0, 420, 3200, (0, 1, .4, .2, .1, 0)); finish(-20, .16, .8, tail=.14)
    begin('linked-hand', .8); cloth(0, .79, .9, 0, 360, 2500, (0, .3, .3, .6, .7, 1), .4); strain(.1, .68, 300, .4, 0, 1.4, 'twine', 74); strain(.02, .3, 380, .2, .1, .9, 'grit', 60)
    b.warn([0, -4, .14, 0, .24, -6, .42, 0, .5, -4, .62, 1, .79, 8.5])
    begin('linked-lets', 1.6); cloth(0, .7, .6, 0, 280, 1700); strain(.02, .3, 262, .3, 0, .6, 'twine', 60); knock(.44, 'pad', 170, .6, 0, .8, .25); iron(.5, .3, .1, 118, .3, 1.1); finish(-24, .22, 1.3, tail=.6)
    begin('scrape-raises', .95); grate(.0, .4, .5, -.3, 900, 60, 1.2); grate(.12, .8, .7, .2, 760, 96, 1.35); cloth(0, .94, .7, 0, 500, 3400, (0, .2, .3, .6, .8, 1), .4)
    b.warn([0, 0, .1, 2, .24, -6, .4, 1, .52, -4, .7, 1, .94, 8.5])
    begin('scrape-planes', 1.3); iron(.001, .7, 0, 104, .8, 1.1); grate(.01, .8, 1, 0, 700, 150, .72); cloth(.02, .8, .5, 0, 900, 5200, (0, 1, .7, .5, .2, 0)); finish(-18.5, .16, 1, tail=.25)

def together():
    # The two of them: the small chain is cut. Dull; and then the rings run away below him, and further, and do not stop at once.
    begin('two-parted', 9)
    knock(.004, 'lead', 96, 1.2, 0, 1.6, .3); mass(.004, .9, 70, .9, 0, .8); knock(.02, 'pad', 120, .8, 0, 1.2, .2)
    at, k = .16, 0
    while at < 7.6: knock(at, 'link', 470+70*(k % 4), .42*np.exp(-at*.46), .25*(-1)**k, .9, .42*np.exp(-at*.2)); at += .085+.014*(k % 3)+.004*k; k += 1
    low_pass(3400); finish(-24, .3, 2.6, tail=1.8)
    # Or it slips off where it was caught, and both come back on to the floor.
    begin('two-freed', 3.4)
    grate(0, .5, .5, 0, 440, 60, .8); iron(.5, .5, 0, 92, .5, 1.6); cloth(.6, 1, .5, 0, 300, 1900)
    for i in range(5): knock(.62+i*.12, 'link', 500+30*i, .3*.8**i, .1, .9, .4)
    knock(1.25, 'pad', 104, .8, .2, 1.3, .2); knock(1.42, 'pad', 142, .5, -.2, 1, .2); finish(-23, .24, 1.6, tail=.9)

# Score ----------------------------------------------------------------------
def music():
    # The two at the gap. One sings above and falls, one below and climbs: the same six notes turned over, always a beat
    # late. Between them one tone that neither can let go. They come within a step of each other and never meet.
    beat = 60/54; begin('gap', round(12*4*beat, 6), True)
    drone(hz(50), .13, 0, .7, (2, 3)); wind(.03, 500, 2300, (2, 4, 0))
    high_part = [(0, 81, 1.8), (2, 79, 1.8), (4, 77, 2.8), (7, 76, .9), (8, 74, 2.6), (12, 76, 1.8), (14, 74, 1.8), (16, 72, 2.7), (19, 70, .9), (20, 69, 3.2),
                 (24, 81, 1.8), (26, 77, 1.8), (28, 76, 2.8), (32, 74, 1.8), (34, 72, 1.8), (36, 70, 2.6), (40, 69, 1.8), (42, 67, 1.7), (44, 69, 2.6)]
    low_part = [(1, 38, 1.8), (3, 40, 1.8), (5, 41, 2.8), (9, 43, 2.7), (13, 45, 1.8), (15, 46, 1.8), (17, 48, 2.7), (21, 50, 3), (25, 38, 1.8), (27, 41, 1.8),
                (29, 45, 2.8), (33, 46, 1.8), (35, 45, 1.8), (37, 43, 2.8), (41, 45, 1.8), (43, 49, 1.7), (45, 50, 2.4)]
    for i, (at, key, hold) in enumerate(high_part):
        b.rng = np.random.default_rng([b.seed, 601, i]); piano(at*beat, key, hold*beat, 1.3*(1 if at % 4 == 0 else .82), .42)
        if hold > 2.5: bow(at*beat, key, hold*beat, .24, .55, .8, .9, -12, .9)
    for i, (at, key, hold) in enumerate(low_part):
        b.rng = np.random.default_rng([b.seed, 602, i]); piano(at*beat, key+12, hold*beat, .4, -.42); bow(at*beat, key, hold*beat, .32, -.5, .4, .7, 14, .8)
    finish(-21, .3, 2.8)
    (b.DEST/'music.json').write_text(json.dumps({'gap': dict(bpm=54, beats_per_bar=4, bars=12, seconds=round(48*beat, 3), loop=True)}, indent=2)+'\n')

if __name__ == '__main__':
    for part in (airs, signs, foes, together, music):
        if not ONLY or part.__name__ in ONLY: part()
