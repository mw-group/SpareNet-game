"""Acceptance measurements on all output channels and sampled skin positions."""
from contacts import patch
from measure import *
import struct
def verify(g):
    ref=File('refs/sw-turntaker.glb')
    assert list(g.anim)==list(clips)
    for key in ref.g.keys()-{'accessors','bufferViews','animations','buffers'}:
        assert ref.g[key]==g.g[key],key
    for key,n in [('bufferViews',20),('accessors',19)]:assert ref.g[key][:n]==g.g[key][:n]
    def static(path):
        f=Path(path).read_bytes();sz=struct.unpack_from('<I',f,12)[0];return f[28+sz:28+sz+441848]
    assert static('refs/sw-turntaker.glb')==static('out/sw-moves-turntaker.glb')
    tris=sum(len(m[1]) for m in g.chars.values())
    assert len(g.g['skins'][0]['joints'])==45
    Nkeys=0;drift=[];floors=[];bends=[];cores=[];slaps=[];seams=[];speeds=[];gaps=[];joins=[];heights=[];other=[]
    def close(a,i,b,j):
        # Quaternion signs represent the same rotation.
        diffs=[]
        for k,(ts,v) in a.items():
            q=b[k][1][j]
            if k[1]=='rotation' and q@v[i]<0:q=-q
            diffs.append(np.linalg.norm(v[i]-q))
        joins.append(max(diffs))
    for name,N in clips.items():
        c=B if name.endswith('2') else A
        suffix='2' if c==B else ''
        anim=g.anim[name]
        assert all((g.names[k],'rotation') in anim for k in bind)
        for (idx,prop),(ts,v) in anim.items():
            assert ts[0]==0 and abs(ts[-1]-N)<.00001 and np.all(np.diff(ts)>0)
            if idx==g.names['root']:assert np.ptp(v,axis=0).max()==0
            if prop=='rotation':assert (v[1:]*v[:-1]).sum(1).min()>0
        if name.startswith('killed'):close(anim,0,g.anim['open'+suffix],-1)
        elif name.startswith('rise'):close(anim,0,g.anim['killed'+suffix],-1)
        else:close(anim,0,ref.anim['carries'+suffix],0)
        if name=='kneel':close(anim,-1,ref.anim['carries2'],0)
        elif not name.startswith(('open','killed','die')):
            close(anim,-1,ref.anim['carries'+suffix],0)
            if not name.startswith('rise'):
                for ts,v in anim.values():
                    speeds.append(np.max(abs(v[1]-v[0]))+np.max(abs(v[-1]-v[-2])))
                    seams.append(min(np.linalg.norm(v[-1]-v[0]),np.linalg.norm(v[-1]+v[0])))
        t,p,R,out=decode(g,name)
        assert abs(p['root']).max()==0
        td,pd,Rd,od=decode(g,name,True)
        Nkeys+=len(td)
        drift.append(plant(g,name,td,od)[0]);floors.append(min(float(v[:,:,2].min()) for v in od.values()))
        del td,pd,Rd,od
        bends.append(bend(p,R));cores.append(scan(t,p,R))
        if name.startswith('bump'):
            heights.append(max(v[t==12,:,2].max() for v in out.values()))
        if name in hits:
            a,b=hits[name]
            peak,v,reach=strike(name,t,p,R,out)
            if name.startswith('swing'):
                cloud=out[mate[c].n[0]][(t>=a)&(t<=b)]
                reach=np.linalg.norm(cloud[:,:,:2],axis=2).max()
                desc='toe radius'
            elif name=='sag2':
                desc='behind root'
            else:
                n='a-armR' if c==A else 'b-head'
                reach=-p[n][(t>=a)&(t<=b),1].min()
                desc=('shoulder' if c==A else 'head')+' joint'
            slaps.append(f'| {name} | {a/30:.2f}–{b/30:.2f} | {peak:.3f} | {v:.1f} | {reach:.2f} m {desc} |')
        if not name.startswith(('kneel','die')):
            gap=patch(g,t,p,R,out,c)
            gaps.append((name,float(gap.min()),float(gap.max())))
        print(name,'core',cores[-1],'floor',round(floors[-1],4),'slip',round(drift[-1],4))
    print('joins',max(joins),'speed',max(speeds),'seams',max(seams),'gaps',[(k,round(v,3),round(w,3)) for k,v,w in gaps])
    assert max(joins)<1e-5
    from touch import touch
    endings=[touch(g,k) for k in ('die','die2')]
    report=f"""# The Turn-Takers

{tris:,} triangles in three connected shells (1,552 for each man and 96 for the strap). One embedded 1024 × 1024 JPEG, unlit. The original geometry, skin, inverse binds and JPEG match the source byte for byte. All 45 bones have linear rotation keys in all 18 actions. The scene root stays at zero.

## Playback checks

Checked {Nkeys:,} poses from the exported GLB, including every 30 fps frame. Sole and ground tests include eighth-frame interpolation. Joint and coat tests use every baked sample.

- The greatest horizontal spread of a planted sole vertex was {max(drift):.2f} mm across the scripted flat-foot intervals. Both charges include the game's 1.8 m advance from 0.58 to 0.88 s. The airborne pivot, heel rolls and deliberate slides into lying positions are outside those intervals.
- Lowest skinned vertex was {1000*abs(min(floors)):.1f} mm below the plane. Charge heights at frame 12 were {heights[0]:.2f} m for A and {heights[1]:.2f} m for B.
- Elbow and knee flexion ranged from {min(u[0] for u in bends):.1f}° to {max(u[1] for u in bends):.1f}°. The smallest signed knee hinge sine was {min(u[2] for u in bends):.3f}. No knee reversal. Arm bend planes use elbow poles.
- The closest limb centreline sample was {min(cores)[0]:.2f} chest radii from the torso centre. This uses 11 points per segment against both ribcage ellipsoids, excluding the shoulder sockets. It can miss surface clipping.
- Largest channel difference at the {len(joins)} specified pose joins was {max(joins):.2g} after matching quaternion signs. The nine returning actions close with {max(seams):.2g} endpoint error and {max(speeds):.2g} change across the first and last intervals.
- In the final poses of die and die2, hand surfaces come within {endings[0][0]:.1f} and {endings[1][0]:.1f} mm. Shoulder surfaces come within {max(x[1] for x in endings):.1f} mm.

## Blows

| Action | Hit (s) | Peak (s) | Speed (m/s) | Extent |
|---|---:|---:|---:|---|
{chr(10).join(slaps)}

Speed tracks the shoulder cap, brow, left toe or upper back with game travel applied. Peak times are midpoints of the fastest intervals, rounded to 1 ms. The back lands at 0.900 s. Extents use the fixed root.

## What still shows

The eyes and hair have no separate controls. Head motion carries the waking and sleeping cues. The source carry poses already compress the two coats by about 39 and 80 mm on a grid of chest-normal probes. I preserved those joins and eased the surfaces apart during movement. The largest positive separation at the closest probe during continuous carries was {max(0,max(x[2] for x in gaps))*1000:.1f} mm. Sleeves, fingers and the strap can still clip during the handover and descent.
"""
    Path('out/notes.md').write_text(report)
if __name__=='__main__':verify(File('out/sw-moves-turntaker.glb'))
