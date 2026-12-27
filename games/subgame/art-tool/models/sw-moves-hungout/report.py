"""Check the shipped file, including the interpolants used by bake.py."""
import json,io
from PIL import Image
from player import *
from motions import lengths

def write():
    old=File();new=File(output)
    g=new.g
    assert list(new.actions)==list(lengths)
    for k in g:
        if k not in ['animations','accessors','bufferViews','buffers']:assert old.g[k]==g[k]
    assert old.g['accessors'][:7]==g['accessors'][:7]
    assert old.g['bufferViews'][:8]==g['bufferViews'][:8]
    assert old.data[:240908]==new.data[:240908]
    img=Image.open(io.BytesIO(new.jpg))
    assert img.format=='JPEG' and img.size==(512,512)
    adjacency=[set() for i in new.weld]
    for a,b,c in new.faces:
        for i,j in [(a,b),(b,c),(c,a)]:
            adjacency[i].add(j);adjacency[j].add(i)
    todo=set(range(len(adjacency)));shells=[]
    while todo:
        stack=[todo.pop()]
        for i in stack:
            for j in adjacency[i]:
                if j in todo:todo.remove(j);stack.append(j)
        shells.append(len(stack))
    assert sorted(shells)==[48,48,708]
    print('Shells',shells)
    h=old.sample('hangs')[0][0]
    stats=json.load(open('tmp/check.json'))
    stored={};slips={};rows=[];speeds={};floors={}
    wrist=[];pegs=[];ext=[];joins=[];rests=[];ankle=[]
    def contact(v):
        # Worst pairwise planar displacement of each vertex during a contiguous
        # interval within 15 mm of the ground. No game displacement in this set.
        worst=0.
        for v0 in v[:,new.weld].transpose(1,0,2):
            t=np.where(v0[:,2]<=.015)[0]
            if not len(t):continue
            for ids in np.split(t,np.where(np.diff(t)>1)[0]+1):
                if len(ids)>1:
                    p=v0[ids,:2]
                    worst=max(worst,np.linalg.norm(p[None]-p[:,None],axis=-1).max())
        return 1000*worst
    for name,last in lengths.items():
        ts,ch=new.channels(name)
        assert ts[0]==0 and abs(ts[-1]-last/30)<1e-6
        assert np.min(abs(np.arange(int(last)+1)[:,None]-ts*30),axis=1).max()<.0001
        assert not np.any(ch['root','translation'])
        assert (ch['root','rotation']==[0,0,0,1]).all()
        at=np.sort(np.r_[ts,(ts[1:]+ts[:-1])*.5])
        V,P,pal=new.sample(name,at)
        stored[name]=(at,V)
        assert len(at)==stats[name]['samples'] and not stats[name]['hits']
        assert np.isfinite(V).all()
        assert np.linalg.det(pal[:,:,:3,:3]).min()>.3
        def R(n):return C.T@pal[:,new.joints.index(n),:3,:3]@C
        def sub(a,b):return P[a]-P[b]
        def dot(a,b):return (a*b).sum(-1)
        for k,s in zip('LR',[1,-1]):
            a=sub('fore'+k,'arm'+k);b=sub('hand'+k,'fore'+k)
            normal=R('arm'+k)[:,:,1]
            angle=np.rad2deg(np.arctan2(s*dot(np.cross(a,b),normal),dot(a,b)))
            wrist.extend(angle)
            if name!='die' and (k=='L' or name not in ['open','killed','rise']):
                pegs.extend(np.abs(P['peg'+k][:,2]-2.30))
            for u,v in [('leg'+k,'foot'+k),('low','leg'+k)]:
                a=-R(u)[:,:,2];b=-R(v)[:,:,2]
                ankle.extend(np.rad2deg(np.arccos(np.clip(dot(a,b),-1,1))))
        for start in (True,False):
            i,j=(0,1) if start else (-2,-1)
            ext.append(np.linalg.norm(V[i]-V[j],axis=-1).max()/abs(at[j]-at[i]))
        if name in ['notice','drop','slap','hurt','open','die']:
            rests.append(abs(V[0]-h).max())
        if name in ['notice','drop','slap','hurt','rise']:
            rests.append(abs(V[-1]-h).max())
        low=V[:,:,2].min()*1000;floors[name]=low
        slips[name]=contact(V)
        print(name,'slip',slips[name],'min',low)
        d=np.linalg.norm(np.diff(V,axis=0),axis=-1)/np.diff(at)[:,None]
        def peak(group):
            ids=np.flatnonzero(new.W[:,new.joints.index(group)]>.75)
            q=d[:,ids].max(1);i=q.argmax()
            return '%.2f m/s at %.3f s'%(q[i],(at[i]+at[i+1])*.5)
        if name=='drop':
            speeds['hem']=peak('footR');speeds['L']=peak('handL');speeds['R']=peak('handR')
        if name=='slap':
            speeds['lash']=peak('handR')
        if name=='killed':
            j=np.linalg.norm(new.P-[0,-.018,1.83],axis=-1).argmin()
            i=np.argmax(d[:,j]);speeds['chest']='%.2f m/s at %.3f s'%(d[i,j],(at[i]+at[i+1])*.5)
        rows.append('| `%s` | %.2f | %d | %.1f | %s |'%(name,last/30,len(at),low,('%.2f'%slips[name] if low<15 else 'air')))
    def frame(n,f):
        t,v=stored[n]
        return v[np.argmin(abs(t*30-f))]
    for n,i,m,j in [('drop',30,'drop-hold',0),('drop-hold',33,'drop',51),('open',66,'killed',0),('killed',48,'rise',0)]:
        joins.append(abs(frame(n,i)-frame(m,j)).max())
    print('wrist angle range',min(wrist),max(wrist),'max leg bend',max(ankle))
    print('rest',max(rests),'pegs',max(pegs),'speed ends',max(ext),'joins',max(joins))
    assert min(wrist)>0 and max(ankle)<100
    assert max(slips.values())<20 and min(floors.values())>=-15
    assert max(rests+joins)<1e-6 and max(ext)<1e-6
    print(speeds)
    # Closest point in time to the centre crossing of the painted palm.
    at,V=stored['slap']
    palm=V[:,new.W[:,new.joints.index('handR')]>.75].mean(1)
    i=np.where((palm[:-1,0]<0)&(palm[1:,0]>=0))[0][0]
    u=-palm[i,0]/(palm[i+1,0]-palm[i,0])
    t=at[i]+u*(at[i+1]-at[i])
    x,y,z=palm[i]+u*(palm[i+1]-palm[i])
    pos=new.sample('drop',np.array([.55,.8]))[1]
    at,V=stored['drop']
    span=np.ptp(V[:,:,0],axis=1)
    j=np.where((span[:-1]>1.15)&(span[1:]<1.15))[0][0]
    cross=at[j]+(at[j+1]-at[j])*(1.15-span[j])/(span[j+1]-span[j])
    print('palm',t,x,y,z,'span',cross,'belly',pos['belly'])
    table='\n'.join(rows)
    notes=f"""# The Hung-Out · motion set

{len(new.F):,} triangles, one continuous cloth shell and two loose peg shells. One 512 × 512 JPEG. The first 240,908 binary bytes match the source, including geometry, skin, inverse binds and texture. All nodes and materials match. Only the nine new actions are included.

## Playback checks

30 fps, linear translation, rotation and scale on all 20 bones. `hurt` ends at frame 13.5. Blender checked every key and the midpoint of every interval, including the extra keys around impacts. Floor values are the lowest vertex in millimetres. Slip is the greatest horizontal travel of any single vertex during continuous contact within 15 mm of the floor. No STEP or game travel applies.

| Clip | Seconds | Samples | Floor mm | Slip mm |
| --- | ---: | ---: | ---: | ---: |
{table}

- {sum(x['samples'] for x in stats.values()):,} poses, zero non-adjacent triangle intersections. No inverted joint transforms. Sleeve bends stayed on their IK pole side ({min(wrist):.1f}° to {max(wrist):.1f}°). The largest leg or foot bend was {max(ankle):.1f}°.
- Root travel was zero. Pinned peg heights stayed within {max(pegs)*1000:.3f} mm of 2.30 m.
- No cycling clips. The four returns to `hangs`, the two `drop-hold` joins at 1.00 and 1.70 s, and the `open` → `killed` → `rise` joins match within 0.001 mm. Endpoint speeds are zero.

## Contact

Speeds use the fastest skinned vertex with more than 75% weight on the named part. Times mark the middle of the sample interval.

- **Drop** held the belly at {pos['belly'][0,2]:.2f} m. The sweep narrowed through 1.15 m at {cross:.3f} s. Left cuff {speeds['L']}, right cuff {speeds['R']}, lower hem {speeds['hem']}. HIT 0.90–1.05 s.
- **Slap** peaked at {speeds['lash']}. The palm centre crossed the front at {t:.3f} s, {z:.2f} m high and {-y:.2f} m forward. HIT 0.65–0.78 s.
- **Killed** responds to the external sword. The centre of the breast reached {speeds['chest']} as it yielded to the thrust.

## Limits

The loose peg shares its weights with the corner, so they fly off the line together. The two cuffs overlap around the catch but cannot make two full turns. I used a pinched, edge-on fold for the slit. The continuous cloth cannot open a hole with these bones.

Rebuild with `node blender.mjs make.py`, then `python3 -B sheet.py`. The optional `python3 -B dailies.py` produces the three-view strips in `tmp/`.
"""
    open('out/notes.md','w').write(notes)
if __name__=='__main__':write()
