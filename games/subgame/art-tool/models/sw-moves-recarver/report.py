"""Read-back tests over every exported time, including subframe breakdowns."""
windows={'chisel':[(42,45)],'cross':[(42,45),(54,57)],'peck':[(28.5,31.5)]}
from bake import *
def shell_count(m):
    idx=np.unique(m.V,axis=0,return_inverse=True)[1].reshape(-1)
    groups=[{i} for i in range(idx.max()+1)]
    for face in idx[m.tri]:
        g=set().union(*(groups[i] for i in face))
        for i in g:groups[i]=g
    return len(set(map(min,groups)))
def metrics(poses,coverage,texture):
    result=File(out)
    assert [an['name'] for an in result.doc['animations']]==order
    assert tuple(texture)==(1024,1024) and result.raw(0)[:2]==b'\xff\xd8'
    ib=result.get(0).reshape(-1,4,4).transpose(0,2,1).astype(float)
    for i,n in enumerate(names):
        assert np.max(abs(ib[i,:3,:3]-basis[n].T@swap.T))<1e-6
        assert np.max(abs(ib[i,:3,3]+basis[n].T@(bones[n][1]+(.02*Z if i else O))))<1e-6
    table=[];hits=[];errors=[];stops=[];ropes=[];held=[];allslip=[];samplecount=0
    def error(f,g):return abs(f.palette()-g.palette()).max()
    for n,(ts,fs) in poses.items():
        c=clips[n];samplecount+=len(fs)
        assert set(np.arange(0,c.N+.01,.5)).issubset(set(ts))
        floor=100;shoes=[];bends=[[],[]]
        for t,f in zip(ts,fs):
            assert np.max(abs(f.rot['root']-I))<1e-9 and norm(f.pos['root'])<1e-9
            z=ground(c,t)
            coords=[m.pose(f) for m in ms]
            floor=min(floor,min(a[:,2].min() for j,a in enumerate(coords) if j!=(3 if c.cut else 4))+z)
            shoes.append([coords[0][ms[0].labels=='foot'+k,2].min()+z for k in sides])
            if not c.cut:ropes.append(norm((f.rot['rope1']@Z-Z)[:2])*6)
            for k in sides:
                for j,(a,b,d,dir) in enumerate([('arm','fore',down[k],-Y),('leg','shin',-Z,Y)]):
                    u=f.rot[a+k].T@f.rot[b+k]@d
                    bends[j].append(degrees(atan2(-u@dir,u@d)))
        slip=[]
        for i,k in enumerate(sides):
            b='foot'+k
            offset=v(0,.203,-.076) if n in ['peck','die2'] and k=='L' else v(0,0,-.08)
            active=np.flatnonzero(np.array(shoes)[:,i]<.009)
            for idx in np.split(active,1+np.where(np.diff(active)>1)[0]):
                if len(idx)<2:continue
                # Include the entry and exit of contact in the measured interval.
                pos=np.array([(fs[j].pos[b]+fs[j].rot[b]@offset)[:2] for j in idx])
                slip.append(1000*np.linalg.norm(pos-pos[0],axis=1).max())
        if slip:allslip+=slip
        if c.start is H or c.start is F:errors.append(error(fs[0],anchors[int(c.start is F)]))
        if c.end is H or c.end is F:errors.append(error(fs[-1],anchors[int(c.end is F)]))
        if c.start is c.end:
            errors.append(error(fs[0],fs[-1]))
            stops.append(max(error(fs[0],fs[1]),error(fs[-1],fs[-2]))*300)
        count=coverage[n]
        table.append('| %s | %.2f | %s | %.1f | %s | %s | %d |'%(n,c.N/30,'%.1f'%max(slip) if slip else '—',max(0,-1000*floor),*['%.1f–%.1f'%(min(x),max(x)) for x in bends],max(count[0],count[2])))
        if n in windows:
            tip=np.stack([f.edge() for f in fs]);speed=30*np.linalg.norm(np.diff(tip,axis=0),axis=1)/np.diff(ts)
            for a,b in windows[n]:
                local=np.flatnonzero((ts[:-1]>=a-4)&(ts[1:]<=b+4))
                j=local[speed[local].argmax()]
                assert ts[j]>=a and ts[j+1]<=b
                end=tip[np.argmin(abs(ts-b))];reach=norm(end[:2])
                hits.append('| %s | %.2f–%.2f | %.4f–%.4f | %.2f | %.3f |'%(n,a/30,b/30,ts[j]/30,ts[j+1]/30,speed[j],end[1]))
            ii=np.where((ts>=c.lock[0])&(ts<=c.lock[1]))[0]
            for j in ii:
                for k in ['head','chest','hips','armR','gripR','footR','footL','apron','rope1','rope2']:
                    vals=[f.pos[k] for f in [fs[ii[0]],fs[j]]]
                    held.append(norm(vals[1]-vals[0]))
                held.append(norm(tip[j]-tip[ii[0]]))
    for a,b in [('open','killed'),('killed','rise')]:
        prev=poses[a][1];new=poses[b][1];errors.append(error(prev[-1],new[0]))
        stops.append(max(error(prev[-1],prev[-2]),error(new[1],new[0]))*300)
    print('seam',max(errors),'velocity',max(stops),'lock',max(held),'rope',max(ropes),'slip',max(allslip))
    assert max(errors)<1e-5 and max(stops)<1e-5 and max(ropes)<1e-5 and max(held)<1e-5
    print(*table,*hits,sep='\n')
    content=f'''# Recarver · motion set

{sum(len(m.tri) for m in ms):,} triangles · {sum(shell_count(m) for m in ms)} connected shells across the five meshes · one embedded 1024 × 1024 JPEG. The original mesh and skin buffers, JPEG, node defaults and inverse binds are unchanged. Only the 12 new clips are present.

## Playback

30 fps with linear keys on all 25 joints. The two 0.45 s clips end at frame 13.5. Root stays at zero. The game supplies the 1.5 m hanging height, switches `rope` to `end` at the start of `drop`, and lowers the figure from 0.05 to 0.40 s. No horizontal game travel is specified. The chisel slides through the right hand while the seated figure braces on it. The attacker and sword stay external.

## Checks on the exported GLB

{samplecount:,} samples including every frame, half frames and additional strike keys. Slip is horizontal drift from first contact while the sole is within 9 mm of the floor. I tracked the sole centre or the fixed left toe pivot in peck and die2. Depth includes the tools and active tether. Angles are signed flexion in the upper segment's bend plane. Crossings count samples with triangle intersections against coat or head, excluding the sewn shoulder and hip joins.

| Clip | Seconds | Slip mm | Depth mm | Elbow ° | Knee ° | Crossings |
|---|---:|---:|---:|---:|---:|---:|
{chr(10).join(table)}

The six returning clips close at rest. Maximum joint transform difference at idle and linked joins is {max(errors):.1e}. Endpoint velocity mismatch is {max(stops):.1e} per second. Maximum lateral deviation over 6 m of rope is {max(ropes)*1000:.3f} mm. Maximum measured displacement of head, chisel point and supporting joints during the holds is {max(held)*1000:.3f} mm.

## Chisel edge

The speed is measured at the centre of the cutting edge between consecutive keys. Forward distance is measured at the end of each hit window.

| Clip | Hit s | Fastest interval s | m/s | Forward m |
|---|---:|---:|---:|---:|
{chr(10).join(hits)}

## Artist’s note

The second cross strike is clearest at an angle. Straight on, the shaft briefly overlaps the apron. The left fist is sculpted closed, so the wipe reads as a pass of the knuckles.

Rebuild with `node blender.mjs make.py`. The original controls import a missing math module. Local `rig.py` supplies it, with idle poses read directly from the reference. The front, side, player and contact proofs are in `tmp/`.
'''
    open('out/notes.md','w').write(content)
if __name__=='__main__':
    from PIL import Image
    from io import BytesIO
    metrics(read(),json.load(open('tmp/bvh.json')),Image.open(BytesIO(src.raw(0))).size)
