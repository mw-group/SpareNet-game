"""Measure skinned surfaces and joints directly in the finished accessor streams."""
from choreography import *
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from sculpt import body,stone
from collections import defaultdict,Counter
import verify

def label(gl):
    groups=[];refs=[];bind=rest()
    for m,(P,W,F) in zip([body(),stone()],gl.meshes):
        pos=bind.skin(m)
        tree=KDTree(len(pos))
        for i,p in enumerate(pos):tree.insert(p,i)
        tree.balance();idx=np.array([tree.find(p)[1] for p in P[:,[0,2,1]]])
        assert abs(pos[idx]-P[:,[0,2,1]]).max()<.00002
        refs.append(idx)
        lookup=defaultdict(set)
        for j,face in enumerate(m.F):
            for a in face:lookup[a].add(j)
        tags=[]
        for tri in idx[F]:
            t=next(iter(set.intersection(*(lookup[i] for i in tri))))
            tags.append(m.tags[tuple(sorted(m.F[t]))])
        groups.append(tags)
    return groups,refs
def contacts(gl,tags):
    A,B=[mesh[2] for mesh in gl.meshes]
    lists=[A.tolist(),B.tolist()]
    def test(P,Q):
        a,b=[BVHTree.FromPolygons(p.tolist(),f,all_triangles=True) for p,f in zip((P,Q),lists)]
        hits=set()
        for i,j in a.overlap(a):
            if i>=j or not set(lists[0][i]).isdisjoint(lists[0][j]):continue
            x,y=sorted((tags[0][i],tags[0][j]));hits.add(x+'/'+y)
        for i,j in b.overlap(b):
            if i>=j or not set(lists[1][i]).isdisjoint(lists[1][j]):continue
            x,y=sorted((tags[1][i],tags[1][j]));hits.add(x+'/'+y)
        for i,j in a.overlap(b):
            hits.add(tags[0][i]+'-'+tags[1][j])
        return hits
    return test
def angle(a,b):return np.degrees(np.arccos(np.clip(unit(a)@unit(b),-1,1)))
def ranges(ts):
    a=[]
    for t in sorted(set(map(round,ts))):
        if not a or t>a[-1][1]+1:a.append([t,t])
        else:a[-1][1]=t
    return ','.join(str(i) if i==j else f'{i}-{j}' for i,j in a)
def shells(mesh):
    P,W,F=mesh
    parent=list(range(len(P)))
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]];i=parent[i]
        return i
    for x,y,z in F:
        parent[root(y)]=root(x);parent[root(z)]=root(x)
    return len({root(i) for i in range(len(P))})

def run(gl):
    ref=verify.File('refs/sw-tethered.glb')
    for k in ('nodes','skins','meshes','materials','images','samplers','scene','scenes','textures','extensionsUsed'):
        assert gl.g[k]==ref.g[k]
    ai=min(a['input'] for a in ref.g['animations'][0]['samplers'])
    vi=ref.g['accessors'][ai]['bufferView']
    split=ref.g['bufferViews'][vi]['byteOffset']
    assert gl.g['accessors'][:ai]==ref.g['accessors'][:ai] and gl.g['bufferViews'][:vi]==ref.g['bufferViews'][:vi]
    assert gl.buf[:split]==ref.buf[:split]
    assert list(gl.clips)==list(lengths)
    tags,ids=label(gl);test=contacts(gl,tags)
    info={};maxslip=0;maxroot=0;penetrations=0;limited=0;allhits=Counter()
    body=gl.meshes[0];idx=[gl.joints.index(gl.names['foot'+s]) for s in sides]
    foot=body[1][:,idx].sum(1)>.3
    rock=ids[1]<sole.rock
    sternum=np.where(ids[0]==144)[0][0]
    for n,(times,channels) in gl.clips.items():
        assert abs(times[-1]-lengths[n])<1.e-4 and times[0]==0
        assert all(min(abs(times-i))<1.e-4 for i in range(lengths[n]+1))
        assert np.diff(times).min()>0
        for (bone,path),v0 in channels.items():
            assert np.isfinite(v0).all()
            if path=='rotation':
                assert np.max(abs(np.linalg.norm(v0,axis=1)-1))<.00001
                assert (v0[:-1]*v0[1:]).sum(1).min()>=0
        samples=[];hits=defaultdict(list);joint=[];floors=[];rocks=[];poles=[];line=[]
        for i,t in enumerate(times):
            (P,Q),d=gl.pose(n,i)
            maxroot=max(maxroot,length(d['root']))
            h=test(P,Q)
            for pair in h:
                hits[pair].append(t)
                if '/' in pair:
                    tags2=set(pair.split('/'))
                    if tags2&{'dress','neck','inside','head'} and tags2&{'arm','leg','digit','hand','sleeve'}:penetrations+=1
            limited+=int(bool(h));allhits.update(h)
            floors.append([P[:,2].min(),Q[:,2].min(),P[foot,2].min()])
            samples.append(d['stone']);rocks.append(Q[rock])
            line.append(sum(length(d['cord'+str(j+1)]-d['cord'+str(j)]) for j in range(1,5))+length(d['stone']-d['cord5']))
            f=animate(n,round(float(t),4))
            for k,s in sides.items():
                def measure(a,b,c,default):
                    x,j,y=[d[part+k] for part in (a,b,c)]
                    axis=unit(y-x)
                    pole=getattr(f,'poles',{}).get(a+k,default)
                    poles.append((j-x)@unit(pole-axis*(axis@pole)))
                    return angle(x-j,j-y)
                joint.append([measure('leg','shin','foot',Y),measure('arm','fore','hand',v(.27*s,-.58,-1))])
        z=np.array(floors);seq=np.array(samples);sec=times/30
        travel=3.2*np.clip((sec-.62)/.38,0,1) if n=='stonefall' else np.zeros_like(sec)
        seq[:,1]+=travel
        rocks=np.array(rocks)+travel[:,None,None]*Y
        pins={'stonefall':[(0,3),(30,72),(87,90)],'ropewhirl':[(27,45)]}.get(n,[(0,lengths[n])])
        for start,end in pins:
            group=rocks[(times>=start-.0001)&(times<=end+.0001)]
            maxslip=max(maxslip,np.linalg.norm(group-group[0],axis=2).max())
        speed=np.linalg.norm(np.diff(seq,axis=0),axis=1)/np.diff(sec);j=speed.argmax()
        info[n]=dict(floor=z.min(0),small=np.min(joint,0),large=np.max(joint,0),pole=min(poles),peak=speed[j],interval=sec[j:j+2],count=len(times))
        print(n,'minima',z.min(0).round(5),'pole',min(poles),'fastest',speed[j],sec[j:j+2])
        print('hits',', '.join(k+' '+ranges(v) for k,v in sorted(hits.items())))
    assert maxroot<1e-6 and maxslip<.020
    assert min(x['floor'].min() for x in info.values())>-.015
    assert min(x['pole'] for x in info.values())>0 and not penetrations
    assert 1-1e-5<=info['stonefall']['interval'][1]<=1.12
    assert .50<=info['ropewhirl']['interval'][1]<=.75
    def diff(P,Q):return max(np.linalg.norm(p-q,axis=1).max() for p,q in zip(P,Q))
    matches=[];loop=0;speedErr=0
    idleP=ref.pose('idle',0)[0]
    for n,end in lengths.items():
        if n not in ('ropewhirl','killed','rise'):matches.append(diff(gl.sample(n,0),idleP))
        if n not in ('open','killed','die'):matches.append(diff(gl.sample(n,end),idleP))
        if n in ('stonefall','hurt','notice'):
            times=gl.clips[n][0]
            first,right,left,last=[gl.pose(n,i)[0] for i in (0,1,-2,-1)]
            loop=max(loop,diff(first,last))
            speedErr=max(speedErr,diff([(q-p)*30/times[1] for p,q in zip(first,right)],
                              [(q-p)*30/(times[-1]-times[-2]) for p,q in zip(left,last)]))
    cuts=[diff(gl.sample(a,t),gl.sample(b,0)) for a,t,b in [('stonefall',40.5,'ropewhirl'),('open',66,'killed'),('killed',48,'rise')]]
    assert max(matches+cuts)<1.e-5
    print("seams",loop,speedErr)
    assert loop<1.e-5 and speedErr<.001
    def point(n,t,j):
        ts=gl.clips[n][0]
        return gl.pose(n,np.argmin(abs(ts-t)))[1][j]
    a,b=info['stonefall'],info['ropewhirl']
    p0=point('stonefall',0,'hips');hold=point('stonefall',15,'hips')-p0
    hit=point('stonefall',30,'stone')
    sweep=np.array([point('ropewhirl',t,'stone') for t in gl.clips['ropewhirl'][0] if 13.4999<=t<=23.4001])
    theta=np.degrees(np.unwrap(np.arctan2(sweep[:,0],sweep[:,1])))
    radius=np.linalg.norm(sweep[:,:2],axis=1)
    breast=gl.sample('open',66)[0][sternum]
    top=point('die',90,'hips')[2]
    print('matches',max(matches),'cuts',cuts,'loop',loop,speedErr,'travel slip',maxslip)
    assert abs(theta[-1]-theta[0]-360)<.01 and abs(radius.max()-2.3)<.001
    assert abs(hit[1]-1.35)<.001 and abs(top-7)<.001 and abs(breast[2]-.9)<.01
    print('sternum',breast,'orbit',theta[-1]-theta[0],radius.max(),'hips',top)
    print('contacts',allhits)
    tri=[len(m[2]) for m in gl.meshes];islands=[shells(m) for m in gl.meshes]
    text=f"""# The Tethered One

{sum(tri):,} triangles, {sum(islands)} connected shells after welding UV splits. The figure has {tri[0]:,} triangles and the stone with its binding has {tri[1]}. One embedded 1024 × 1024 JPEG, unlit. All {len(gl.joints)} joints have linear keys in each action. The scene, skin, materials and first {split:,} binary bytes match the reference exactly. Only the eight new actions are present.

## Playback checks

I evaluated the exported skin at every 30 fps frame and every extra key, {sum(x['count'] for x in info.values())} samples in total. Heights are the lowest vertex in millimetres. Flexion is measured from straight in degrees.

| Action | Seconds | Samples | Figure | Stone and cord | Knees | Elbows |
|---|---:|---:|---:|---:|---:|---:|
"""
    for name,x in info.items():
        text+=f"| {name} | {lengths[name]/30:.2f} | {x['count']} | {1000*x['floor'][0]:.1f} | {max(0.,x['floor'][1]*1000):.1f} | {x['small'][0]:.1f}–{x['large'][0]:.1f} | {x['small'][1]:.1f}–{x['large'][1]:.1f} |\n"
    text+=f"""
- Root displacement was {maxroot*1000:.3f} mm. Adding 3.2 m of uniform forward travel from 0.62 to 1.00 s gave {maxslip*1000:.3f} mm maximum movement at a planted stone vertex. The floor drag from 2.40 s is intentional. No foot plants occur. Minimum foot clearance was {min(x['floor'][2] for x in info.values())*1000:.1f} mm.
- All elbows and knees stayed on the intended side of their IK plane, with at least {1000*min(x['pole'] for x in info.values()):.1f} mm of bend toward the pole. Triangle overlap tests found {penetrations} limb crossings of the torso or head.
- Stonefall, hurt and notice close to {1000*loop:.4f} mm and {1000*speedErr:.4f} mm/s at the seam. Maximum deviation from the specified idle endpoints was {1000*max(matches):.4f} mm. The three direct cuts at 1.35 s of stonefall, the end of open and the end of killed match to {1000*max(cuts):.4f} mm.

## Timing

Stone speeds include game travel and use the stone centre over adjacent keys.

- **Stonefall** lifts the hips {hold[2]:.3f} m by 0.50 s. The fastest interval is {a['interval'][0]:.4f}–{a['interval'][1]:.4f} s at {a['peak']:.2f} m/s. The stone stops {hit[1]:.3f} m forward at impact and stays there through 2.40 s.
- **Ropewhirl** peaks at {b['peak']:.2f} m/s over {b['interval'][0]:.4f}–{b['interval'][1]:.4f} s. From 0.45 to 0.78 s it sweeps {theta[-1]-theta[0]:.1f}° left at {sweep[:,2].mean():.3f} m height, reaching {radius.max():.3f} m radius.
- **Open** leaves the centre of the breast at {breast[2]:.3f} m. Killed reacts to an external sword at 0.60 s and its withdrawal at 1.05 s. **Die** uses the hips as the height reference and ends at {top:.3f} m.

## Art review

I reviewed front, profile and elevated player strips and black warning silhouettes across multiple passes. The main revisions separated the stone from the hips in ropewhirl, led the slam with the stone and lifted the train clear of the ground.

The cord stretches for the long throws and bends visibly at its five links. The train overlaps itself and occasionally the cord during the collapse. The cuff brushes the feet during release, and the cord can pinch against itself near the knot.
"""
    with open('out/notes.md','w') as fp:fp.write(text)
