"""GLB writer for the single skinned Blender mesh. Retain the reference's
sampled actions verbatim, including channel interpolation and subframe times."""
import json,struct
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
import bpy
REF=Path('refs/kart-moku.glb')
OUTPUT=Path('out/lh-blotter-kart-moku.glb')
def read(path):
    b=path.read_bytes()
    magic,ver,size,n,tag=struct.unpack_from('<4sIII4s',b)
    assert (magic,ver,size,tag)==(b'glTF',2,len(b),b'JSON')
    g=json.loads(b[20:20+n])
    views=[]
    for v in g['bufferViews']:
        k=n+28+v.get('byteOffset',0)
        views.append(b[k:k+v['byteLength']])
    return g,views
def pad(b,char=b'\0'):return b+char*((-len(b))%4)
def write(path,g,views):
    b=b''
    for d,v in zip(views,g['bufferViews']):
        v.update(buffer=0,byteOffset=len(b),byteLength=len(d))
        b+=pad(d)
    g['buffers']=[dict(byteLength=len(b))]
    t=pad(json.dumps(g,ensure_ascii=False,separators=(',',':')).encode(),b' ')
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(t)+len(b),len(t),b'JSON')+t+struct.pack('<I4s',len(b),b'BIN\0')+b)
def buf(g,views,i):
    a=g['accessors'][i]
    return np.frombuffer(views[a['bufferView']],dtype={5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']]).reshape((a['count'],-1))
def export(ob,sc,rig):
    g,views=read(REF)
    # Capture precisely what is attached to the imported armature in Blender.
    mapping={g['nodes'][node]['name']:i for i,node in enumerate(g['skins'][0]['joints'])}
    assert set(mapping)==set(rig.data.bones.keys())
    assert set(a.name for a in bpy.data.actions)==set(a['name'] for a in g['animations'])
    indices=[];pos=[];norm=[];uv=[];weights=[];joints=[];register={}
    me=ob.data
    uvdata=me.uv_layers.active.data
    def y_up(v):return [v[0],v[2],-v[1]]
    for loop in me.loops:
        u,v=uvdata[loop.index].uv
        i=loop.vertex_index
        key=i,u,v
        if key not in register:
            register[key]=len(register)
            vertex=me.vertices[i]
            pos.append(y_up(vertex.co));norm.append(y_up(vertex.normal.normalized()))
            uv.append([u,1-v])
            entries=sorted(((w.weight,mapping[ob.vertex_groups[w.group].name]) for w in vertex.groups if w.weight>1.e-6),reverse=True)
            assert 1<=len(entries)<=4
            entries+=[(0,0)]*(4-len(entries))
            weights.append([w for w,j in entries])
            joints.append([j for w,j in entries])
        indices.append(register[key])
    av=g['accessors']
    for i,typ,vals,ct,dtype in [(0,'VEC3',pos,5126,'<f4'),(1,'VEC3',norm,5126,'<f4'),(2,'VEC4',joints,5121,'u1'),(3,'VEC4',weights,5126,'<f4'),(4,'SCALAR',indices,5123,'<u2'),(len(av),'VEC2',uv,5126,'<f4')]:
        if i==len(av):
            av.append({});views.append(b'');g['bufferViews'].append({})
        a=np.array(vals,dtype)
        av[i]=dict(type=typ,componentType=ct,count=len(a),bufferView=i)
        views[i]=a.tobytes()
        g['bufferViews'][i]=dict(target=34963 if i==4 else 34962)
        if i==0:av[i].update(min=a.min(0).tolist(),max=a.max(0).tolist())
    g['meshes'][0]['primitives'][0]['attributes']=dict(POSITION=0,NORMAL=1,JOINTS_0=2,WEIGHTS_0=3,TEXCOORD_0=len(av)-1)
    for anim in g['animations']:
        for sam in anim['samplers']:
            k=sam['input']
            t=buf(g,views,k)
            av[k].update(min=[float(t.min())],max=[float(t.max())])
    g['images']=[dict(bufferView=len(views),name='Moku',mimeType='image/jpeg')]
    g['textures']=[dict(source=0,sampler=0)]
    g['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)]
    g['materials'][0]['pbrMetallicRoughness']['baseColorTexture']=dict(index=0)
    g['bufferViews'].append({})
    views.append(Path('tmp/Moku.jpg').read_bytes())
    g['asset']={'version':'2.0','generator':'Blender '+bpy.app.version_string+' / Moku'}
    write(OUTPUT,g,views)
def island_audit(T,tex):
    # Rejoin coincident vertices split at UV seams and count physical components.
    # Texel distances are the minimum point-to-segment distances on chart borders.
    def groups(tri):
        parent=list(range(int(tri.max()+1)))
        def root(i):
            while parent[i]!=i:
                parent[i]=parent[parent[i]]
                i=parent[i]
            return i
        for a,b,d in tri:
            parent[root(b)]=root(a);parent[root(d)]=root(a)
        return np.array([root(i) for i in range(len(parent))])
    chart=groups(T)
    edges=Counter(tuple(sorted((a,b))) for f in T for a,b in zip(f,np.roll(f,1)))
    E=np.array([k for k,n in edges.items() if n==1]);A,B=tex[E[:,0]],tex[E[:,1]]
    V=B-A
    D=(V*V).sum(1)
    gap=1024
    ID=chart[E[:,0]]
    for i in np.unique(ID):
        ix=ID!=i
        p=tex[chart==i,None,:]
        da=p-A[ix]
        alpha=np.clip((da*V[ix]).sum(2)/D[ix],0.,1.)
        dist=np.linalg.norm(da-alpha[:,:,None]*V[ix],axis=2)
        gap=min(gap,dist.min())
        if dist.min()<7.99:
            j,k=np.unravel_index(dist.argmin(),dist.shape)
            print('tight:',dist.min(),p[j],A[ix][k],B[ix][k])
    U=tex[T]
    A=U[:,1]-U[:,0];B=U[:,2]-U[:,0]
    area=abs(A[:,0]*B[:,1]-A[:,1]*B[:,0]).sum()/2
    return len(set(chart)),gap,area,groups
def summary(g,v):
    names=lambda key:[d['name'] for d in g[key]]
    clips={}
    for a in g['animations']:
        times=[buf(g,v,s['input']) for s in a['samplers']]
        clips[a['name']]=(float(min(t.min() for t in times)),float(max(t.max() for t in times)))
    return ([names('nodes')[i] for i in g['skins'][0]['joints']],names('meshes'),[n['name'] for n in g['nodes'] if 'mesh' in n],names('materials'),clips)
def compare():
    orig,old=read(REF)
    g,v=read(OUTPUT)
    assert summary(orig,old)==summary(g,v)
    bones,meshes,nodes,mats,clips=summary(g,v)
    for k in ['nodes','skins','animations']:assert g[k]==orig[k]
    for k in range(5,len(orig['accessors'])):assert old[k]==v[k]
    prim=g['meshes'][0]['primitives'][0]
    att=prim['attributes']
    assert set(att)=={'POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0'}
    P,N,U,W,J=[buf(g,v,att[k]) for k in ['POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0']]
    assert np.allclose(np.linalg.norm(N,axis=1),1,atol=.0001) and np.allclose(W.sum(1),1) and W.min()>=0 and J.max()<len(bones)
    origP=buf(orig,old,0)
    assert np.array_equal([P[:,1].min(),P[:,1].max()],[origP[:,1].min(),origP[:,1].max()])
    T=buf(g,v,prim['indices']).astype(int).reshape(-1,3)
    islands,gap,area,groups=island_audit(T,U*1024.)
    P,inv=np.unique(P,axis=0,return_inverse=True)
    idx=inv.ravel()[T]
    shells=len(set(groups(idx)))
    E=Counter((a,b) for f in idx for a,b in zip(f,np.roll(f,1)))
    assert all(n==1 and E.get((b,a))==1 for (a,b),n in E.items())
    shortest=min(np.linalg.norm(P[a]-P[b]) for a,b in E)*1000
    print('GLB check',len(T),islands,gap,area/1024**2,shells,shortest,clips)
    assert len(T)<=3500 and shells==2 and shortest>=8 and gap>=8
    assert len(g['images'])==1 and v[-1].startswith(b'\xff\xd8')
    im=bpy.data.images.load(str(Path('tmp/Moku.jpg').absolute()))
    assert tuple(im.size)==(1024,1024) and v[-1]==Path('tmp/Moku.jpg').read_bytes()
    fmt=lambda a:', '.join('`'+t+'`' for t in a)
    rows='\n'.join(f'| {a} | {s:.6f}–{e:.6f} | {e-s:.6f} | {e-s:.6f} |' for a,(s,e) in clips.items())
    note=f"""# Moku

{len(T):,} triangles · {shells} closed loose shells · one 1024 × 1024 RGB JPEG at quality 98

The wooden driver and the tape-dispenser kart each form one continuous surface. The wheel rim, column, cutter, reel and bumpers join the kart. The separate road wheels are omitted. The {islands} UV islands cover {100*area/1024**2:.1f}% of the atlas with a minimum gap of {gap:.1f} px. The shortest mesh edge is {shortest:.2f} mm. Rest height matches the reference at {P[:,1].max()-P[:,1].min():.5f} m, from {P[:,1].min():.5f} to {P[:,1].max():.5f} m on the GLB Y axis.

## File comparison

Reopened `refs/kart-moku.glb` and `out/lh-blotter-kart-moku.glb`. The two files match on the following checks.

- Both the mesh and its node are {fmt(meshes)} under `driver`.
- Both skeletons have {fmt(bones)} in skin order. Bone transforms and inverse bind matrices match exactly.
- Both use `solid`. The original unused `wax` material entry is preserved.
- All five action names, sample times, values and interpolation modes match byte for byte. The times below are in seconds. The span runs from the first to the last key across all channels.

| Action | Keys in both files | Original span | New span |
|---|---:|---:|---:|
{rows}

## What still bothers me

The source leans the hands across a fixed wheel. The grip can clip through the wheel during `lean` and briefly during `hit`. The fingers press into the head in `cheer`. I kept the original motions and steering position.

Rebuild with `node blender.mjs make.py`. The turnaround and its built-in image tool prompt are saved as `concept.png` and `concept-prompt.txt` alongside the scripts.
"""
    Path('out/notes.md').write_text(note)
