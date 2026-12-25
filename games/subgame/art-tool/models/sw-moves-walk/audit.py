"""Post-bake checks on the delivered GLB, including per-vertex skinning."""
from film import *
from steps import *
from tails import tail
from mathutils.bvhtree import BVHTree
from collections import defaultdict
import bpy
import os

def bend(f,joint,distal):
    a=f.rot(joint)@rest[joint][1]
    b=f.rot(distal)@rest[distal][1][:,0]
    return degrees(atan2(-a[:,1]@b,a[:,0]@b))

def maxturn(f,g):
    return max((angle((f.rot(p).T@f.rot(n)).T@g.rot(p).T@g.rot(n)),n) for n,(p,*_) in bones.items() if p)
def closure(gl,n):
    ts,d=gl.clips[n]
    for a in d.values(): assert np.array_equal(a[0],a[-1])
    h=.00001
    f,a,b,g=[gl.pose(n,t) for t in (0,h,ts[-1]-h,ts[-1])]
    vel=max(norm((a.pos(k)-f.pos(k))-(g.pos(k)-b.pos(k)))*30/h for k in bones)
    rate=max(norm((a.rot(k)-f.rot(k))-(g.rot(k)-b.rot(k)))*30/h/sqrt(2) for k in bones)
    return vel,rate

def check_contacts(n,ts,fs,gl):
    # Track the actual two sole vertices as the contact rolls from heel to
    # ball, including contact runs split by the animation seam.
    P=gl.meshes[0][0]
    worst=0
    for k,s in sides.items():
        tests=[('heel',v(s*.087,-.058,0)),('toe',v(s*.082,.188,0))]
        offset=travel.get(n,O)/30
        for part,vtx in tests:
            j=np.linalg.norm(P-vtx,axis=1).argmin()
            assert norm(P[j]-vtx)<1.e-5
            stream=[]
            for t,(f,kind,body) in zip(ts,fs):
                p=body[j]+offset*t
                stream.append(p if kind[k] in (part,'flat') else None)
            start=next((i for i,p in enumerate(stream) if p is None),0)
            unwrapped=stream[start:]+[None if p is None else p+period[n]*offset for p in stream[:start]]
            seq=[]
            for p in unwrapped+[None]:
                if p is not None:
                    seq.append(p)
                elif seq:
                    a=np.array(seq)[:,:2]
                    worst=max(worst,np.linalg.norm(a[:,None]-a[None,:],axis=2).max())
                    seq=[]
    return worst*1000

def shells(P,F):
    ids=np.unique(P,axis=0,return_inverse=True)[1].ravel()
    edges=defaultdict(set)
    for i,j,k in ids[F]:
        edges[i].update([j,k]);edges[j].update([i,k]);edges[k].update([i,j])
    count=0
    while edges:
        stack=[next(iter(edges))]
        while stack:stack.extend(edges.pop(stack.pop(),()))
        count+=1
    return count

def check(path):
    src=Game();gl=Game(path)
    assert list(gl.clips)==list(period)
    assert gl.jpeg==src.jpeg
    assert gl.names==src.names+cloth
    for j in src.js:
        assert np.array_equal(gl.bind[j],src.bind[j])
        for field in ['name','translation','rotation','scale']:
            assert gl.nodes[j].get(field)==src.nodes[j].get(field)
    assert gl.g['materials']==src.g['materials'] and gl.g['meshes']==src.g['meshes']
    for a,b in zip(gl.meshes,src.meshes):
        for j in (0,2,3):assert np.array_equal(a[j],b[j])
        assert np.array_equal(a[1][:,:28],b[1]) and not a[1][:,28:].any()
    for field,keys in src.clips['ready'][1].items():
        assert np.array_equal(keys,gl.clips['ready'][1][field])
    assert np.array_equal(src.clips['ready'][0],gl.clips['ready'][0])
    assert not any(k in gl.g for k in ['cameras','extensionsRequired'])
    P,W,U,F=gl.meshes[0];Q,_,_,L=gl.meshes[1]
    tags=np.array(gl.names)[W[F].mean(1).argmax(1)]
    blade=((Q[L].mean(1)-rest['gripR'][0])@rest['gripR'][1][:,0])>.0721
    Flist=F.tolist();Llist=L.tolist()
    armfaces=np.where(np.isin(tags,['foreL','handL','fingersL','foreR','handR','fingersR']))[0]
    other=np.where(np.isin(tags,['spine','hips','chest','legL','legR','head']))[0]
    alist=F[armfaces].tolist();olist=F[other].tolist()
    nbody= shells(P,F);nsword=shells(Q,L)
    print(len(F),len(L),'shells',nbody,nsword)
    rows=[];overall=defaultdict(float);total=0
    for anim in gl.g['animations']:
        n=anim['name']
        ts,data=gl.clips[n]
        assert all(s['interpolation']=='LINEAR' and s['input']==anim['samplers'][0]['input'] for s in anim['samplers'])
        assert all((j,'rotation') in data for j in gl.js)
        assert np.all(np.diff(ts)>0) and abs(ts[-1]-period[n])<.00001
        vel,rate=closure(gl,n)
        stats=defaultdict(list)
        checks=sorted(np.r_[ts,(ts[:-1]+ts[1:])*.5])
        total+=len(checks)
        fs=[];hits=defaultdict(list)
        for t in checks:
            f=gl.pose(n,t)
            assert norm(f.pos('root'))<1.e-7
            authored=pose(n,round(float(t),4))
            kind=getattr(authored,'support',{'L':'flat','R':'flat'})
            body,steel=gl.points(f)
            assert np.all(np.isfinite(body)) and np.all(np.isfinite(steel))
            fs.append((f,kind,body))
            stats['floor'].append(min(body[:,2].min(),steel[:,2].min()))
            stats['tip'].append(f.tip()[2])
            for k in sides:
                stats['knees'].append(bend(f,'leg'+k,'shin'+k))
                stats['elbows'].append(bend(f,'arm'+k,'fore'+k))
            tr=BVHTree.FromPolygons(body.tolist(),Flist,all_triangles=True)
            sw=BVHTree.FromPolygons(steel.tolist(),Llist,all_triangles=True)
            for i,j in tr.overlap(sw):
                if blade[j]:hits['blade vs '+tags[i]].append(t)
                elif tags[i] not in ['handR','fingersR','foreR']:hits['hilt vs '+tags[i]].append(t)
            for tag in cloth:
                d=tail(f,tag)-f.pos(tag)
                loc,normal,i,dist=tr.ray_cast(f.pos(tag),unit(d),norm(d))
                if loc is not None:hits[tag+' vs '+tags[i]].append((t,dist))
            if t in ts:
                a=BVHTree.FromPolygons(body.tolist(),alist,all_triangles=True)
                b=BVHTree.FromPolygons(body.tolist(),olist,all_triangles=True)
                for i,j in a.overlap(b):
                    hits[tags[armfaces[i]]+' vs '+tags[other[j]]].append(t)
        # Sweep one-frame windows even for clips with non-integral lengths.
        turns=[(*maxturn(f,gl.pose(n,(t+1)%ts[-1])),t) for t,(f,_,_) in zip(checks,fs)]
        turn,joint,when=max(turns)
        slip=check_contacts(n,checks,fs,gl)
        low=max(0,-min(stats['floor'])*1000)
        def band(k):return f"{min(stats[k]):.1f}–{max(stats[k]):.1f}"
        row=f"| {n} | {period[n]/30:.2f} | {len(ts)} | {slip:.3f} | {low:.3f} | {band('knees')} | {band('elbows')} | {turn:.1f} | {vel:.5f} |"
        rows.append(row)
        print(row,joint,round(float(when),2),'tip',round(float(min(stats['tip'])),3),'rad/s',round(rate,5))
        for k,results in hits.items():
            print(' ',k,len(results),np.round(results[0],4),np.round(results[-1],4),'max',np.round(np.max(results,axis=0),4))
        for k,num in [('slip',slip),('low',low),('turn',turn),('velocity',vel),('rate',rate)]:
            overall[k]=max(overall[k],num)
        overall['blade']+=sum(len(v) for k,v in hits.items() if 'blade' in k)
        overall['cloth']+=sum(len(v) for k,v in hits.items() if k.startswith(('cape','skirt')))
        assert min(stats['knees']+stats['elbows'])>0 and max(stats['knees']+stats['elbows'])<=150
    print('aggregate',dict(overall))
    Path('tmp/checks.json').write_text(json.dumps([rows,overall,total,len(F),len(L),nbody,nsword]))
    assert overall['slip']<15 and overall['low']<10 and overall['turn']<60
    assert overall['velocity']<.001 and overall['rate']<.001
    assert overall['blade']==overall['cloth']==0
    tex=bpy.data.images.load(os.path.abspath('tmp/field.jpg'),check_existing=True)
    assert tuple(tex.size)==(1024,1024)
    notes=f"""# Sword locomotion

{len(F)+len(L):,} triangles ({len(F):,} body, {len(L)} sword). {nbody+nsword} connected shells, one per mesh. One embedded {tex.size[0]} × {tex.size[1]} JPEG. The mesh data, weights, UVs, material, image, original bind matrices and every original `ready` track match the approved GLB.

Ten in-place loops at 30 fps. All 32 bones have linear keys, including the four unweighted cloth bones. The root stays fixed. Each loop returns to its own first pose. There are no one-shot actions or hit windows in this set.

## Checks on the exported file

I checked {total:,} poses across all keys and their midpoints. Slip is the greatest horizontal drift of a planted heel or toe vertex with game travel added, including contacts spanning the loop boundary. Floor depth includes the entire skinned figure and sword. Joint ranges are signed flexion angles. Turn is the largest local bone rotation over a 1/30 s interval.

| Action | Seconds | Keys per track | Slip mm | Floor depth mm | Knee ° | Elbow ° | Turn ° | Seam speed error m/s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
"""+"\n".join(rows)+f"""

The endpoints match exactly. Maximum angular velocity difference at a loop boundary was {overall['rate']:.5f} rad/s. No reversed bends, blade intersections or cloth bone segments crossing the body were detected. Cloth follows the upper body and hips with 2–4 frames of delay. The checks cover bone paths only, since there is no garment mesh.

I reviewed 12 evenly spaced poses per loop from the side, front and rear three-quarter view with blade-tip paths. I revised the arm swing, knee recovery and foot placement, then checked the reimport at 5 m.

**Remaining limitation** — The lateral gather reads much more clearly from behind. From the side the feet overlap briefly, making the two strafe directions harder to distinguish.
"""
    Path('out/notes.md').write_text(notes)
