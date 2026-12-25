from motion import *
from runtime import *
from mathutils.bvhtree import BVHTree
from collections import defaultdict
# Test the actual deformed triangles of the trunk against limbs beyond the
# connecting tissue. Exclude the seam rings at armpit and hip.
label=np.array(list(bones))[W[F].sum(1).argmax(1)]
cent=P[F].mean(1)
trunk=np.isin(label,['hips','spine','chest','neck','head','jaw'])
main=shells(P,F)[1]==0
trunk &= main
upper=np.char.startswith(label,'arm')&(cent[:,2]<3.08)
lower=np.char.startswith(label,'leg')&(cent[:,2]<1.23)
limbs=upper|lower
for stem in ['fore','hand','fingers','thumb','shin','foot']:
    limbs|=np.char.startswith(label,stem)
def bvh(mask):
    idx,tri=np.unique(F[mask],return_inverse=True)
    faces=tri.reshape(-1,3).tolist()
    def construct(q):
        return BVHTree.FromPolygons(q[idx].tolist(),faces,all_triangles=True)
    return construct
tr=bvh(trunk);li=bvh(limbs)
Tidx=np.flatnonzero(trunk);Lidx=np.flatnonzero(limbs)
top=np.unique(P,axis=0,return_inverse=True)[1].ravel()[F]
tsides=[set(face) for face in top]
def find(q,details=False):
    overlaps=tr(q).overlap(li(q))
    pairs=[(Tidx[x],Lidx[y]) for x,y in overlaps if not tsides[Tidx[x]] & tsides[Lidx[y]]]
    if details:return pairs
    return set((label[x],label[y]) for x,y in pairs)
def bends(ms):
    values={}
    for side in sides:
        for f,g in [('arm','fore'),('leg','shin')]:
            first,second=f+side,g+side
            a=point(ms,first,True)-point(ms,first)
            b=point(ms,second,True)-point(ms,second)
            ref=ms[:,list(bones).index(first),:3,:3]@unit(np.cross(axis(second),axis(first)))
            angle=np.degrees(np.arctan2((ref*np.cross(b,a)).sum(1),(a*b).sum(1)))
            values[second]=angle
    return values
def ground_lift(n,t):
    # Reference plane in the engine. Grounded tracks and the prone part
    # of drop use zero. No assumption about the game's extra drop height.
    if n in ('open','killed','rise','die') or (n=='drop' and t>=52.5):return 0
    return 1.1
def run(path):
    g,buf=read(path)
    for key in base:
        if key not in ('animations','buffers','accessors','bufferViews'):assert g[key]==base[key],key
    for key,end in (('accessors',13),('bufferViews',14)):
        assert g[key][:end]==base[key][:end]
    assert buf[:1074420]==data[:1074420]
    jpg=bytes(view(6,g,buf))
    assert struct.unpack_from('>HH',jpg,jpg.index(b'\xff\xc0')+5)==(1024,1024)
    anims={a['name']:a for a in g['animations']}
    assert list(anims)==list(dur) and len(g['animations'])==12
    amounts=[shells(q,f)[0] for q,w,u,f in [mesh(0),mesh(1)]]
    print('Triangle counts per shell',amounts)
    stats=[];speeds=[]
    def pose(n,t):return palette(g,buf,anims[n],[t])[0]
    float0=palette(base,data,base['animations'][2],[0])[0]
    start={'slap2':pose('slap',21.6),'slap3':pose('slap2',20.1),'rise':pose('open',66),'killed':pose('open',66)}
    error=splice=0
    angles=[[],[]]
    slide={}
    plants={'open':(36,66),'killed':(0,48),'rise':(0,6),'die':(26,107)}
    total=0
    for n,a in anims.items():
        for c in a['channels']:
            sampler=a['samplers'][c['sampler']]
            at=acc(sampler['input'],g,buf).ravel()
            assert (np.diff(at)>0).all() and abs(at[-1]-dur[n]/30)<.000001
            assert np.max(abs(at*30-np.array(keys(n))))<.00003
            if names[c['target']['node']]=='root':
                val=acc(sampler['output'],g,buf)
                assert np.max(abs(val-val[0]))==0
                if c['target']['path']=='translation':assert np.max(abs(val))==0
        assert {names[c['target']['node']] for c in a['channels']}==set(bones)
        ts=np.unique([*keys(n),*np.arange(0,dur[n]+.001,.25)])
        ms=palette(g,buf,a,ts)
        total+=len(ts)
        bad=defaultdict(list)
        offsets=travel_at(n,ts,travel)
        zmin=100;feet=100
        footmask=np.char.startswith(labels,'foot')
        for i,(t,m) in enumerate(zip(ts,ms)):
            q=deform(m)
            zmin=min(zmin,q[:,2].min()+ground_lift(n,t))
            feet=min(feet,q[footmask,2].min()+ground_lift(n,t))
            for x,y in find(q):
                bad[x+'-'+y].append(t)
            if n in plants and plants[n][0]<=t<=plants[n][1]:
                sole=q[footmask]+offsets[i]
                if t==plants[n][0]:
                    # Pick all vertices against the floor on each foot.
                    base_sole=sole.copy()
                    touch=sole[:,2]<.025
                    assert touch.any()
                slip=np.linalg.norm((sole-base_sole)[touch],axis=1).max()
                slide[n]=max(slide.get(n,0),slip)
        expected=np.array([sample_motion(n,t).matrices() for t in keys(n)])
        error=max(error,np.max(abs(ms[np.searchsorted(ts,keys(n))]-expected)))
        splice=max(splice,np.max(abs(ms[0]-start.get(n,float0))))
        if n not in ('open','die'):
            splice=max(splice,np.max(abs(ms[-1]-(start[n] if n=='killed' else float0))))
        if n=='fly':
            first,next_,prev,last=[deform(pose(n,x)) for x in (0,1,47,48)]
            closure=np.linalg.norm(first-last,axis=1).max()
            velocity=np.linalg.norm((next_-first)-(last-prev),axis=1).max()*30
        if n=='die':pat=deform(pose(n,80))[labels=='handR',2].mean()
        bm=bends(ms)
        for k,x in bm.items():angles[int('shin' in k)].extend(x.tolist())
        print(n,'floor',round(zmin,5),'feet',round(feet,5),'overlap',{k:(float(min(x)),float(max(x)),len(x)) for k,x in bad.items()})
        stats.append((n,zmin,feet,sum(map(len,bad.values()))))
        if n in hit:
            for k in (('R',) if n=='slap' else ('L',) if n=='slap2' else ('L','R') if n!='drop' else ('chest',)):
                xyz=(point(ms,'chest') if k=='chest' else point(ms,'fingers1'+k))+offsets
                speed=np.linalg.norm(np.diff(xyz,axis=0),axis=1)*30/np.diff(ts)
                i=speed.argmax()
                print(k,float(ts[i+1]/30),float(speed[i]))
                speeds.append((n,k,ts[i+1]/30,speed[i]))
    print('matrix diff',error,'splice',splice,'closure',closure,velocity,'slip',slide,'pat',pat)
    print('elbows and knees',[(min(ar),max(ar)) for ar in angles])
    lines=['# Swallower of Weights · Light', '',
      'The GLB contains the 12 new actions at 30 fps. Every joint has linear keys. Root translation stays at zero. The meshes, skin, rest transforms, material and embedded 1024 × 1024 JPEG match the source. The binary prefix through the last index buffer is identical.', '',
      '| Mesh | Triangles | Closed shells including body | Loose shells |','|---|---:|---:|---:|']
    for name,counts in zip(['heavy','light'],amounts):
        lines.append(f'| {name} | {counts.sum():,} | {len(counts)} | {len(counts)-1} |')
    lines+=['',f'Total {sum(a.sum() for a in amounts):,} triangles. Shells counted after welding UV splits by position. Only `light` was used to judge motion.', '',
      '## Playback checks','',
      f'Read back the runtime TRS keys and inverse binds at {total:,} times, every quarter frame plus all exact keys. Maximum matrix error against the rig was {error:.2g}. Maximum error at the float, seated and combo joins was {splice:.2g}. The two cuts use 0.72 s of slap and 0.67 s of slap2. The 1.05 s slap ends at frame 31.5.', '',
      f'Fly closes within {closure*1000:.4f} mm in position and {velocity*1000:.4f} mm/s in one-frame velocity across all light vertices. Forward travel is external.', '',
      'The floor is 1.1 m below the origin during flight. I used zero for open, killed, rise, die and drop from 1.75 s. All STEP intervals are airborne. Minimum heights use the stated lift only, with no extra height assumed for the jump.', '',
      '| Clip | Length (s) | Lowest point (mm) | Lowest foot (mm) | Limb / trunk overlaps |','|---|---:|---:|---:|---:|']
    for n,z,f,x in stats:lines.append(f'| {n} | {dur[n]/30:.2f} | {z*1000:.1f} | {f*1000:.1f} | {x} |')
    lines+=['', 'Applied the prescribed forward travel before checking contact. Maximum displacement of vertices within 25 mm of the floor at the start of each plant was '+', '.join(f'{s*1000:.3f} mm in {n} (frames {plants[n][0]}–{plants[n][1]})' for n,s in slide.items())+'. The feet roll free when he tips onto his side.', '',
      f'Signed bend was {min(angles[0]):.1f}° to {max(angles[0]):.1f}° at the elbows and {min(angles[1]):.1f}° to {max(angles[1]):.1f}° at the knees. Positive is the bind bend direction. The overlap test compares the main torso, neck and head triangles with the limbs beyond the hip and shoulder junctions. It excludes shared vertices, hanging skin and accessories.', '',
      f'The right hand averaged {pat:.3f} m above the floor during the pat at frame 80.', '',
      '## Peak striking speeds','',
      'Measured at the base of the fingers or the chest pivot for drop. Times mark arrival at the end of the fastest quarter-frame interval. Speeds include horizontal game travel. The vertical game trajectory is unspecified and excluded.', '',
      '| Clip | Part | HIT (s) | Peak (s) | m/s |','|---|---|---:|---:|---:|']
    for n,k,t,s in speeds:
        part={'chest':'chest','R':'right hand','L':'left hand'}[k]
        lines.append(f'| {n} | {part} | {hit[n][0]:.2f}–{hit[n][1]:.2f} | {t:.4f} | {s:.1f} |')
    lines+=['','## Art review','',
      'I used front, side and elevated player views plus black warning silhouettes. The last few frames of the side roll are the least natural to my eye. The long sleeve stays stiffer than the hand as it comes to rest.', '',
      'Rebuild with `node blender.mjs make.py`. The Blender actions and additional review strips are in `tmp/`.']
    with open('out/notes.md','w') as file:file.write('\n'.join(lines)+'\n')
    assert error<.00003 and splice<.00003
    assert min(z for n,z,f,x in stats)>=-.015 and max(slide.values())<.02
    assert not any(x for n,z,f,x in stats)
    assert min(map(min,angles))>0 and velocity<.002
    assert all(hit[n][0]-1e-6<=t<=hit[n][1]+1e-6 for n,k,t,s in speeds)
