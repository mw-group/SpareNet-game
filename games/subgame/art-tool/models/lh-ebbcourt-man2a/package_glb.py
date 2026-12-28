"""Serialize Blender's mesh with the native skin hierarchy, avoiding bone-axis conversion drift."""
import struct,json,numpy as np
from pathlib import Path
orig='refs/man2a.glb'
final='out/lh-ebbcourt-man2a.glb'
def read(path):
    raw=Path(path).read_bytes()
    magic,ver,size,n,kind=struct.unpack_from('<4sIII4s',raw)
    assert magic==b'glTF' and ver==2 and size==len(raw) and kind==b'JSON'
    g=json.loads(raw[20:20+n]);buf=raw[n+28:]
    def acc(i):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
        d=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[a['type']]
        return np.frombuffer(buf,dtype={5126:'<f4',5121:'u1',5123:'<u2'}[a['componentType']],count=a['count']*d,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,d)
    return g,acc
def export(obj):
    old,get=read(orig)
    g={key:old[key] for key in ('scene','scenes','nodes')}
    g.update(asset={'version':'2.0','generator':'Blender 5.1 / Low Tide'},accessors=[],bufferViews=[],animations=[])
    bin=bytearray()
    def view(b,target=0):
        i=len(g['bufferViews'])
        v=dict(buffer=0,byteOffset=len(bin),byteLength=len(b))
        if target:v.update(target=target)
        g['bufferViews'].append(v)
        bin.extend(b)
        bin.extend(bytes(-len(bin)%4))
        return i
    def acc(typ,m,ct=5126,target=0,limits=False):
        i=len(g['accessors'])
        ar=np.asarray(m,dtype={5126:'<f4',5121:'u1',5123:'<u2'}[ct]).reshape(len(m),-1)
        a=dict(type=typ,componentType=ct,count=len(m),bufferView=view(ar.tobytes(),target))
        if limits:a.update(min=ar.min(0).tolist(),max=ar.max(0).tolist())
        g['accessors'].append(a)
        return i
    skin=dict(old['skins'][0])
    skin['inverseBindMatrices']=acc('MAT4',get(skin['inverseBindMatrices']))
    g['skins']=[skin]
    jnames=[g['nodes'][i]['name'] for i in skin['joints']]
    geo=obj.data
    P=[];N=[];U=[];J=[];W=[];ind=[];vertices={}
    for loop,uvdata in zip(geo.loops,geo.uv_layers.active.data):
        v=geo.vertices[loop.vertex_index]
        u,vv=uvdata.uv
        key=(v.index,u,vv)
        if key not in vertices:
            vertices[key]=len(P)
            P.append((v.co.x,v.co.z,-v.co.y))
            N.append((v.normal.x,v.normal.z,-v.normal.y))
            U.append((u,1-vv))
            values=sorted([(grp.weight,jnames.index(obj.vertex_groups[grp.group].name)) for grp in v.groups],reverse=True)
            assert len(values)<=4
            w,j=zip(*(values+[(0.,0)]*(4-len(values))))
            J.append(j);W.append(w)
        ind.append(vertices[key])
    attrs=dict(POSITION=acc('VEC3',P,target=34962,limits=True),NORMAL=acc('VEC3',N,target=34962),
               TEXCOORD_0=acc('VEC2',U,target=34962),JOINTS_0=acc('VEC4',J,5121,34962),WEIGHTS_0=acc('VEC4',W,target=34962))
    prim=dict(attributes=attrs,indices=acc('SCALAR',ind,5123,34963),material=0)
    g['meshes']=[dict(name=obj.name,primitives=[prim])]
    g['images']=[dict(name='Low tide',bufferView=view(Path('tmp/wax.jpg').read_bytes()),mimeType='image/jpeg')]
    g['textures']=[dict(source=0)]
    mat=dict(old['materials'][0]);mat['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    g['materials']=[mat]
    # 24 fps including the original endpoints and the 0-frame constant channels.
    # Linear glTF rotations interpolate by shortest-path slerp.
    for action in old['animations']:
        ss=action['samplers']
        first=min(float(get(s['input'])[0,0]) for s in ss)
        last=max(float(get(s['input'])[-1,0]) for s in ss)
        frames=np.arange(round(first*24),round(last*24)+1)
        times=frames/24.
        inp=acc('SCALAR',times,limits=True)
        sampled=[]
        for s in ss:
            assert s.get('interpolation','LINEAR')=='LINEAR' or len(get(s['input']))==1
            t=np.rint(get(s['input']).flatten()*24).astype(int)
            v=get(s['output']).astype(float)
            isquat=v.shape[1]==4
            rows=[]
            for f in frames:
                b=np.searchsorted(t,f,side='left')
                if b==len(t):val=v[-1]
                elif b==0 or t[b]==f:val=v[b]
                else:
                    a=b-1
                    r=(f-t[a])/(t[b]-t[a])
                    if isquat:
                        q0,q1=v[a],v[b]
                        theta=np.arccos(np.clip(abs(q0@q1),0,1))
                        if q0@q1<0:q1=-q1
                        if theta<1.e-5:val=(1-r)*q0+r*q1
                        else:val=(np.sin((1-r)*theta)*q0+np.sin(r*theta)*q1)/np.sin(theta)
                        val=val/np.linalg.norm(val)
                    else:val=(1-r)*v[a]+r*v[b]
                rows.append(val)
            sampled.append(dict(input=inp,output=acc('VEC4' if isquat else 'VEC3',rows),interpolation=s.get('interpolation','LINEAR')))
        g['animations'].append(dict(name=action['name'],channels=action['channels'],samplers=sampled))
    g['buffers']=[{'byteLength':len(bin)}]
    js=json.dumps(g,separators=(',',':'),allow_nan=False).encode()
    js+=b' '*(-len(js)%4)
    Path(final).write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(js)+len(bin)+28,len(js),b'JSON')+js+struct.pack('<I4s',len(bin),b'BIN\0')+bin)
def inspect_uv(uv,faces):
    from collections import Counter
    edges=np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]])
    boundary=np.array([e for e,n in Counter(tuple(sorted(e)) for e in edges).items() if n==1])
    label=np.arange(len(uv))
    for a,b in edges:
        if label[a]!=label[b]:label[label==label[a]]=label[b]
    d=np.diff(uv[faces],axis=1)
    areas=.5*(d[:,0,0]*d[:,1,1]-d[:,0,1]*d[:,1,0])
    islands=set(label)
    padding=1024.
    for k in islands:
        # Each strip has a simple boundary, with interior triangles sharing one orientation.
        assert len(set(np.sign(areas[label[faces[:,0]]==k])))==1
        f=label[boundary[:,0]]==k
        x=uv[boundary[f,0]]
        a,b=uv[boundary[~f,0]],uv[boundary[~f,1]]
        v=b-a;delta=x[:,None]-a[None]
        u=np.clip((delta*v[None]).sum(2)/((v*v).sum(1)[None]),0,1)
        padding=min(padding,float(np.min(np.linalg.norm(delta-u[...,None]*v,axis=-1))))
    assert padding>=8 and uv.min()>=4 and uv.max()<=1020
    return len(islands),abs(areas).sum()/1024**2,padding

def verify():
    a,A=read(orig);b,B=read(final)
    names=lambda g:[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
    meshes=lambda g:[m['name'] for m in g['meshes']]
    def times(g,acc):
        info={}
        for ac in g['animations']:
            t=[acc(s['input']) for s in ac['samplers']]
            info[ac['name']]=(float(min(q.min() for q in t)),float(max(q.max() for q in t)))
        return info
    assert names(a)==names(b) and meshes(a)==meshes(b)
    assert a['nodes']==b['nodes']
    assert np.array_equal(A(a['skins'][0]['inverseBindMatrices']),B(b['skins'][0]['inverseBindMatrices']))
    src,dst=times(a,A),times(b,B)
    assert src==dst
    for ac,bc in zip(a['animations'],b['animations']):
        assert ac['channels']==bc['channels']
        for sa,sb in zip(ac['samplers'],bc['samplers']):
            t=A(sa['input']).flatten()
            new=B(sb['input']).flatten()
            i=np.searchsorted(new,t)
            assert np.array_equal(t,new[i])
            assert np.array_equal(A(sa['output']),B(sb['output'])[i])
    p=b['meshes'][0]['primitives'][0];attrs=p['attributes']
    xyz=B(attrs['POSITION'])
    assert np.allclose(np.linalg.norm(B(attrs['NORMAL']),axis=1),1,atol=1.e-5)
    assert np.allclose(B(attrs['WEIGHTS_0']).sum(axis=1),1)
    assert not any('COLOR' in k for k in attrs)
    assert b['images'][0]['mimeType']=='image/jpeg'
    assert [m['name'] for m in a['materials']]==[m['name'] for m in b['materials']]==['wax']
    charts,coverage,gap=inspect_uv(B(attrs['TEXCOORD_0'])*1024,B(p['indices']).reshape(-1,3))
    prev=A(a['meshes'][0]['primitives'][0]['attributes']['POSITION'])
    assert abs(np.ptp(xyz[:,1])-np.ptp(prev[:,1]))<1.e-6
    # Rejoin UV boundaries by spatial position to measure connectivity.
    verts,idx=np.unique(xyz,axis=0,return_inverse=True)
    triangles=idx.ravel()[B(p['indices']).reshape(-1,3)]
    edges=np.concatenate([triangles[:,[0,1]],triangles[:,[1,2]],triangles[:,[2,0]]])
    edge_min=1000*np.min(np.linalg.norm(verts[edges[:,0]]-verts[edges[:,1]],axis=1))
    assert edge_min>=8
    print('atlas',charts,coverage,gap,'minimum edge mm',edge_min)
    assert len(triangles)<=5600
    assert np.all(np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1]==2)
    nn=[set() for _ in verts]
    for i,j in edges:nn[i].add(j);nn[j].add(i)
    pool=set(range(len(verts)));count=0
    while pool:
        stack=[pool.pop()];count+=1
        while stack:
            t=nn[stack.pop()]&pool
            stack.extend(t);pool-=t
    assert count==1
    print('checked',names(b),meshes(b),len(src),'actions, shells',count)
    report=f'''# Low tide · man2a

{len(triangles):,} triangles, {len(verts):,} welded vertices, {count} connected closed shell and no loose parts. Height {np.ptp(xyz[:,1]):.6f} m from the soles. One 1024 × 1024 JPEG, quality 99, on `wax`. The {charts} UV islands cover {coverage:.1%} of the image with {gap:g} px minimum spacing. Lighting and occlusion are painted into Base Color.

The deepest bends and overhead reaches still pinch and overlap locally, especially at the armpits. Hands or forearms can clip the head during a few gestures. The toes are painted on a shared forefoot.

Rebuild with `node blender.mjs make.py` in the project folder. The sheet uses the exported GLB reimported into Blender with flat texture shading.

## File comparison

Read `refs/man2a.glb` and `lh-ebbcourt-man2a.glb` after export. Both have mesh **{', '.join(meshes(b))}** and material **wax**. All {len(names(b))} joint names, rest transforms, hierarchy and inverse bind matrices match.

{', '.join(names(b))}

All {len(src)} motion names and time spans match. The table gives first and last frames at 24 fps, including any frame-zero constant tracks. Durations use elapsed time between those endpoints. All original sample values were checked against the exported channels.

| Motion | Source frames | GLB frames | Source seconds | GLB seconds |
|---|---:|---:|---:|---:|
'''
    for name,(s,e) in src.items():
        x,y=dst[name]
        report+=f'| {name} | {round(s*24)}–{round(e*24)} | {round(x*24)}–{round(y*24)} | {e-s:.6f} | {y-x:.6f} |\n'
    Path('out/notes.md').write_text(report)
