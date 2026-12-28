"""Validate the binary asset as consumed by a game engine, independent of the working scene."""
import numpy as np,struct,math
from mathutils import Vector,Quaternion,Matrix
from mathutils.bvhtree import BVHTree
from gltf import readfile,ref,path
from collections import Counter,defaultdict
def blob(file,i):
    gl,bin=file
    v=gl['bufferViews'][i]
    start=v.get('byteOffset',0)
    return bin[start:start+v['byteLength']]
def acc(file,i):
    a=file[0]['accessors'][i];data=blob(file,a['bufferView'])
    return np.frombuffer(data,dtype={5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
def read_names(file):
    gl=file[0]
    bone=[gl['nodes'][i]['name'] for i in gl['skins'][0]['joints']]
    meshes=[m['name'] for m in gl['meshes']]
    mats=[m['name'] for m in gl['materials']]
    clips={}
    for a in gl['animations']:
        times=np.concatenate([acc(file,s['input']) for s in a['samplers']])
        clips[a['name']]=(round(float(times.min())*24),round(float(times.max())*24))
    return bone,meshes,mats,clips
def components(tris):
    groups={}
    for a,b,c in tris:
        join=set.union(*[groups.get(i,{i}) for i in (a,b,c)])
        for i in join:groups[i]=join
    return groups,len(set(id(s) for s in groups.values()))
def margins(uv,faces):
    # Get exact island distance from boundary vertices to all segments of other islands.
    groups,count=components(faces)
    hist=Counter(tuple(sorted((a,b))) for t in faces for a,b in zip(t,np.roll(t,1)))
    edges=np.array([e for e,k in hist.items() if k==1])
    A,B=uv[edges].transpose(1,0,2)*1024
    diff=B-A;den=(diff**2).sum(1).clip(1e-9)
    ids=np.array([id(groups[a]) for a,b in edges])
    dist=1024
    for i in np.unique(edges):
        v=uv[i]*1024-A
        t=np.clip((v*diff).sum(1)/den,0,1)
        d=np.linalg.norm(v-t[:,None]*diff,axis=1)
        dist=min(dist,float(d[ids!=id(groups[i])].min()))
    a,b,c=uv[faces].transpose(1,0,2)
    signed=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0])
    print('UV',count,dist,abs(signed).sum()/2, (signed>=0).sum())
    return dist,abs(signed).sum()/2
def poses(file):
    gl=file[0]
    skin=gl['skins'][0]
    rest=acc(file,skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    parent={kid:i for i,n in enumerate(gl['nodes']) for kid in n.get('children',[])}
    for a in gl['animations']:
        tracks=[]
        for c in a['channels']:
            target=c['target'];s=a['samplers'][c['sampler']]
            tracks.append((target['node'],target['path'],acc(file,s['input']).ravel(),acc(file,s['output'])))
        lo,hi=read_names(file)[3][a['name']]
        for frame in range(lo,hi+1):
            time=frame/24.
            values=defaultdict(dict)
            for i,path,t,y in tracks:
                j=min(max(1,int(t.searchsorted(time))),len(t)-1)
                w=min(1,max(0,float((time-t[j-1])/(t[j]-t[j-1]))))
                if path=='rotation':
                    def quat(q):return Quaternion((q[3],*q[:3]))
                    values[i][path]=quat(y[j-1]).slerp(quat(y[j]),w)
                else:values[i][path]=Vector(y[j-1]).lerp(Vector(y[j]),w)
            world={}
            def get(i):
                if i not in world:
                    x=values[i]
                    world[i]=Matrix.LocRotScale(x['translation'],x['rotation'],x['scale'])
                    if parent.get(i) in skin['joints']:world[i]=get(parent[i])@world[i]
                return world[i]
            yield a['name'],frame,np.array([get(i) for i in skin['joints']])@rest

def compare(write=True):
    original=readfile(ref);file=readfile(path)
    g0=original[0];gl=file[0]
    names=read_names(file);old=read_names(original)
    assert names==old
    bones,meshes,mats,actions=names
    assert all(g0[k]==gl[k] for k in ['nodes','animations','skins'])
    assert gl['accessors'][6:]==g0['accessors'][6:]
    assert all(blob(file,i)==blob(original,i) for i in range(6,len(g0['bufferViews'])))
    print('exact rig and motion match',names)
    prim=gl['meshes'][0]['primitives'][0]
    assert set(prim['attributes'])=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    p,n,uv,ji,w=[acc(file,i) for i in range(5)]
    oldp=acc(original,0)
    height=np.ptp(p[:,1])
    assert abs(np.ptp(oldp[:,1])-height)<1e-6 and min(p[:,1])==0
    assert np.max(abs(np.linalg.norm(n,axis=1)-1))<1e-5
    assert w.shape[1]<=4 and np.max(abs(w.sum(axis=1)-1))<1e-6
    assert uv.min()>=0 and uv.max()<=1
    idx=acc(file,prim['indices']).reshape(-1,3)
    gap,use=margins(uv,idx)
    assert gap>=8
    _,first,remap=np.unique(p,axis=0,return_inverse=True,return_index=True)
    faces=remap.reshape(-1)[idx]
    assert (w==w[first][remap]).all() and (ji==ji[first][remap]).all()
    p=p[first];w=w[first];ji=ji[first]
    edges=Counter((a,b) for tri in faces for a,b in zip(tri,np.roll(tri,1)))
    assert all(v==1 and edges[b,a]==1 for (a,b),v in edges.items())
    edge=np.array(list(edges));length=np.linalg.norm(p[edge[:,0]]-p[edge[:,1]],axis=1).min()
    _,shells=components(faces)
    print('height',height,'triangles',len(idx),'shells',shells,'edge',length,'influences',(w>0).sum(axis=1).max())
    assert len(idx)<=3800 and length>=.008
    assert len(gl['images'])==1 and gl['images'][0]['mimeType']=='image/jpeg'
    jpg=blob(file,gl['images'][0]['bufferView'])
    assert jpg.startswith(bytes([255,216]))
    size=struct.unpack_from('>HH',jpg,jpg.index(b'\xff\xc0')+5)
    assert max(size)<=1024
    print('JPEG',size,len(jpg))
    F=faces.tolist()
    def test(pos):
        tree=BVHTree.FromPolygons(pos.tolist(),F,all_triangles=True)
        return [(i,j) for i,j in tree.overlap(tree) if i<j and not set(F[i])&set(F[j])]
    assert not test(p)
    tree=BVHTree.FromPolygons(p.tolist(),F,all_triangles=True)
    near=0
    for k,v in enumerate(p):
        for hit,normal,i,d in tree.find_nearest_range(v,.004):
            if k not in F[i] and normal.dot(Vector(n[first[k]]))>.4:near+=1
    print("nearby same-facing samples",near)
    assert near==0
    samples=0
    bad=[]
    for name,frame,m in poses(file):
        transformed=(m[ji]*w[:,:,None,None]).sum(1)
        pos=(transformed[:,:3,:3]@p[:,:,None]).squeeze(-1)+transformed[:,:3,3]
        pairs=test(pos)
        if pairs:bad.append((name,frame,len(pairs)))
        samples+=1
    print('motion checks',samples,'intersections',bad)
    if not write:return
    assert not bad
    report=f"""# Flowers 1

{len(idx):,} triangles · {size[1]} × {size[0]} JPEG · {shells} closed shells · {height:.6f} m tall

The body is one continuous surface from the boots to the crown. Five hair locks, two scarf ends, the flower and five parts of the apron bow account for the other {shells-1} shells. The UV islands cover {use:.1%} of the atlas with a minimum gap of {gap:.1f} pixels.

The ponytail still looks angular in profile. The apron creases sharply in the deepest slide.

## File comparison

Both GLBs contain mesh `{meshes[0]}`, material `{mats[0]}` and the same {len(bones)} bones. The node hierarchy, rest transforms, inverse bind matrices and sampled animation data match exactly.

{', '.join(chr(96)+b+chr(96) for b in bones)}

All ten action names and time ranges match. Durations exclude the shared 1/24 s start offset.

| Action | Reference (s) | Export (s) |
| --- | ---: | ---: |
"""
    for name,(a,b) in actions.items():
        c,d=old[3][name]
        report+=f'| {name} | {(d-c)/24:.6f} | {(b-a)/24:.6f} |\n'
    report+=f'\nChecked the exported skin at {samples} poses at 24 fps. No intersections were detected between triangles that do not share a vertex.\n'
    open('out/notes.md','w').write(report)
