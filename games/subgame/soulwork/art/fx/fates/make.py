#!/usr/bin/env python3
"""Rebuild all assets offline with python3 make.py. No installation or network.
Use --render NAME ... to rebuild particular PNGs, --publish to regenerate the
proofs and previews from existing sheets, or --check for an audit and proofs.
"""
import argparse, json, time
from brush import *
import deaths, hero, drink

# name, painter, frame count, seconds, width in metres, pivot (top-left origin)
effects=[
 ('foe-small',deaths.small,12,.9,2.05,(.50,.86)),
 ('foe-heavy',deaths.heavy,16,1.8,3.65,(.50,.86)),
 ('foe-executed',deaths.executed,16,1.6,3.1,(.50,.86)),
 ('boss-crack',deaths.boss_crack,14,1.6,6.25,(.50,.86)),
 ('boss-fall',deaths.boss_fall,20,3.2,6.25,(.50,.86)),
 ('boss-quiet',deaths.remains,16,3.,6.25,(.50,.86)),
 ('hero-falls',hero.falls,16,2.,2.35,(.50,.835)),
 ('hero-pool',hero.pool,16,2.4,2.35,(.50,.50)),
 ('hero-weight',hero.weight,14,1.4,2.35,(.50,.85)),
 ('hero-ink-in',hero.ink_in,16,2.4,1.,(.50,.50)),
 ('hero-returns',hero.returns,16,1.8,2.35,(.50,.85)),
 ('drink-mouth',drink.mouth,10,.7,.58,(.39,.48)),
 ('drink-heal',drink.heal,14,1.1,2.35,(.50,.85)),
 ('drink-ground',drink.ring,12,1.,1.76,(.50,.50)),
 ('drink-spilled',drink.spilled,10,.6,1.51,(.18,.45)),
 ('drink-empty',drink.empty,8,.6,.48,(.48,.30))
]
meta={}
for name,painter,n,seconds,metres,pivot in effects:
    side=256 if name in ('drink-empty','drink-mouth') else 512
    faces='ground' if name in ('hero-pool','drink-ground') else 'camera'
    meta[name]=dict(file=name+'.png',columns=4,rows=(n+3)//4,frames=n,width=side,
                    height=side,seconds=seconds,loop=False,anchor=list(pivot),
                    size=metres,faces=faces,blend='normal')

def produce(name):
    painter=next(r[1] for r in effects if r[0]==name)
    m=meta[name];s=m['width'];n=m['frames']
    atlas=Image.new('RGBA',(s*4,s*m['rows']))
    start=time.monotonic()
    for i in range(n):
        a=blank()
        painter(a,i/(n-1))
        if s!=512:a=a.resize((s,s),Image.Resampling.LANCZOS)
        if name!='hero-ink-in':
            # Guard against resampling tails near a cell edge. Report any visible cut.
            alpha=np.array(a.getchannel(3))
            border=np.r_[alpha[:6].ravel(),alpha[-6:].ravel(),alpha[:,:6].ravel(),alpha[:,-6:].ravel()]
            if border.max()>4: print('margin warning',name,i,border.max(),flush=True)
            edge=np.minimum(np.arange(s),np.arange(s)[::-1]).astype(F)
            guard=ease(5,10,edge)
            a.putalpha(Image.fromarray(byte(alpha*guard[:,None]*guard[None,:])))
        a=pad_color(a)
        atlas.paste(a,(s*(i%4),s*(i//4)))
    atlas.save(OUT/m['file'],compress_level=5)
    print('%-16s  %2d cells    %.2f s'%(name,n,time.monotonic()-start),flush=True)

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    mode=cli.add_mutually_exclusive_group()
    mode.add_argument('--render',nargs='+',choices=list(meta)+['all'])
    mode.add_argument('--publish',action='store_true')
    mode.add_argument('--check',action='store_true')
    opt=cli.parse_args()
    OUT.mkdir(exist_ok=True); REVIEW.mkdir(exist_ok=True)
    if not (opt.publish or opt.check):
        for name in meta:
            if not opt.render or name in opt.render or 'all' in opt.render:
                produce(name)
    (OUT/'effects.json').write_text(json.dumps(meta,indent=2)+'\n')
    if opt.render:return
    import proofs
    frames=proofs.check(meta)
    proofs.contacts(meta,frames)
    if opt.check:return
    proofs.publish(meta,frames)

if __name__=='__main__': main()
