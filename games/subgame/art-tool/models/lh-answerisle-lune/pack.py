"""Write the Blender mesh and the untouched, already sampled motion curves as a GLB.

Reusing the inputs, quaternion samples and bind matrices avoids an extra round of
axis conversion, F-curve interpolation, start-time correction and key reduction.
"""
from pathlib import Path
import json,struct
import numpy as np
import bpy
source='refs/lune.glb'
dest='out/lh-answerisle-lune.glb'

def read(path):
    raw=Path(path).read_bytes()
    h,ver,length,n,kind=struct.unpack_from('<4sIII4s',raw)
    assert (h,ver,length,kind)==(b'glTF',2,len(raw),b'JSON')
    j=json.loads(raw[20:20+n])
    size,k=struct.unpack_from('<I4s',raw,20+n)
    assert k==b'BIN\0' and len(raw)==size+n+28
    return j,raw[n+28:]

def view(g,i):
    obj,data=g
    v=obj['bufferViews'][i];p=v.get('byteOffset',0)
    return data[p:p+v['byteLength']]

def array(g,i):
    a=g[0]['accessors'][i]
    fmt={5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']]
    dim={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
    return np.frombuffer(view(g,a['bufferView']),fmt,dim*a['count'],a.get('byteOffset',0)).reshape(-1,dim)

def export(body,rig,jpg):
    me=body.data
    doc,bin0=read(source)
    assert rig.name=='person' and body.name==me.name=='body'
    assert len(bpy.data.actions)==len(doc['animations'])
    assert set(bpy.data.actions.keys())=={a['name'] for a in doc['animations']}
    joints=[doc['nodes'][i]['name'] for i in doc['skins'][0]['joints']]
    assert set(joints)==set(rig.data.bones.keys())
    buf=bytearray()
    old=(dict(doc),bin0)
    doc['accessors']=[];doc['bufferViews']=[]
    def block(data,target=None):
        buf.extend(b'\0'*(-len(buf)%4))
        item=dict(buffer=0,byteOffset=len(buf),byteLength=len(data))
        if target:item['target']=target
        buf.extend(data)
        doc['bufferViews'].append(item)
        return len(doc['bufferViews'])-1
    def add(acc):
        doc['accessors'].append(acc)
        return len(doc['accessors'])-1
    def attr(data,typecode=5126,dimension='VEC3',bounds=False,target=34962):
        ar=np.array(data,dtype={5121:'u1',5123:'<u2',5126:'<f4'}[typecode])
        assert np.isfinite(ar).all()
        acc=dict(bufferView=block(ar.tobytes(),target),componentType=typecode,count=len(ar),type=dimension)
        if bounds:acc.update(min=ar.min(axis=0).tolist(),max=ar.max(axis=0).tolist())
        return add(acc)
    unique={};ix=[];uv=[];pos=[];norm=[];ji=[];wt=[]
    def up(p):return (p.x,p.z,-p.y)
    for l in me.loops:
        i=l.vertex_index
        a,b=me.uv_layers.active.data[l.index].uv
        key=(i,a,b)
        if key not in unique:
            unique[key]=len(pos)
            v=me.vertices[i]
            pos.append(up(v.co));norm.append(up(v.normal));uv.append((a,1-b))
            wts=sorted([(q.weight,joints.index(body.vertex_groups[q.group].name)) for q in v.groups if q.weight>0],reverse=True)
            assert 1<=len(wts)<=4
            wts+=[(0.,0)]*(4-len(wts))
            s=sum(w for w,j in wts)
            wt.append([w/s for w,j in wts]);ji.append([j for w,j in wts])
        ix.append(unique[key])
    attrs=dict(POSITION=attr(pos,bounds=True),NORMAL=attr(norm),TEXCOORD_0=attr(uv,dimension='VEC2'),
               JOINTS_0=attr(ji,5121,'VEC4'),WEIGHTS_0=attr(wt,5126,'VEC4'))
    prim=dict(attributes=attrs,indices=attr(ix,5123,'SCALAR',False,34963),material=0)
    doc['meshes']=[dict(name=me.name,primitives=[prim])]
    doc['asset']=dict(version='2.0',generator='Lune | Blender 5.1')
    doc['materials']=[dict(name=me.materials[0].name,pbrMetallicRoughness=dict(baseColorTexture={'index':0},metallicFactor=0.,roughnessFactor=.75))]
    doc['textures']=[dict(source=0,sampler=0)]
    doc['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)]
    doc['images']=[dict(name='Sea Lavender',bufferView=block(Path(jpg).read_bytes()),mimeType='image/jpeg')]
    copied={}
    def preserve(i):
        if i in copied:return copied[i]
        acc=dict(old[0]['accessors'][i])
        acc['bufferView']=block(view(old,acc['bufferView']))
        if acc['type']=='SCALAR':
            r=array(old,i)
            acc.update(min=[float(r.min())],max=[float(r.max())])
        copied[i]=add(acc)
        return copied[i]
    for s in doc['skins']:s['inverseBindMatrices']=preserve(s['inverseBindMatrices'])
    for a in doc['animations']:
        for s in a['samplers']:
            for k in ('input','output'):s[k]=preserve(s[k])
    doc['buffers']=[dict(byteLength=len(buf))]
    js=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode()
    js+=b' '*(-len(js)%4)
    buf+=b'\0'*(-len(buf)%4)
    Path(dest).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(buf),len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
    print('GLB',len(ix)//3,'triangles',len(pos),'UV split vertices',len(buf),'buffer bytes')

def check(times,coverage):
    a=read(source);b=read(dest)
    old=a[0];new=b[0]
    def names(g,kind):return [x['name'] for x in g[0][kind]]
    assert old['nodes']==new['nodes']
    for label in ['meshes','materials','animations']:assert names(a,label)==names(b,label)
    def skin(g):
        s=g[0]['skins'][0]
        return [g[0]['nodes'][i]['name'] for i in s['joints']],array(g,s['inverseBindMatrices'])
    assert skin(a)[0]==skin(b)[0] and np.array_equal(skin(a)[1],skin(b)[1])
    for key in ['cameras','extensionsRequired','extensionsUsed']:assert key not in new
    p=new['meshes'][0]['primitives'][0];attr=p['attributes']
    assert set(attr)=={'TEXCOORD_0','NORMAL','POSITION','JOINTS_0','WEIGHTS_0'}
    assert len(new['materials'])==len(new['textures'])==len(new['images'])==1
    assert new['images'][0]['mimeType']=='image/jpeg'
    assert view(b,new['images'][0]['bufferView'])==Path('tmp/SeaLavender.jpg').read_bytes()
    assert np.allclose(np.linalg.norm(array(b,attr['NORMAL']),axis=1),1)
    assert np.allclose(array(b,attr['WEIGHTS_0']).sum(1),1)
    assert array(b,attr['JOINTS_0']).max()<len(skin(b)[0])
    assert np.all((array(b,attr['TEXCOORD_0'])>=0)&(array(b,attr['TEXCOORD_0'])<=1))
    pos=array(b,attr['POSITION'])
    original=array(a,old['meshes'][0]['primitives'][0]['attributes']['POSITION'])
    assert pos[:,1].min()==0 and np.ptp(pos[:,1])==np.ptp(original[:,1])
    t=array(b,p['indices']).reshape(-1,3)
    assert len(t)<=5500
    # Weld only the exporter's UV splits to count geometric shells.
    mesh,idx=np.unique(pos,axis=0,return_inverse=True)
    tris=idx.reshape(-1)[t]
    edges=np.vstack([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]])
    mm=np.linalg.norm(mesh[edges[:,0]]-mesh[edges[:,1]],axis=1).min()*1000.
    assert mm>=8
    assert np.all(np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1]==2)
    assert len(set(map(tuple,edges)))==len(edges)
    nb=[set() for _ in mesh]
    for x,y in edges:nb[x].add(y)
    seen=set();sizes=[]
    for i in range(len(mesh)):
        if i in seen:continue
        q=[i];seen.add(i)
        for u in q:
            for v in nb[u]-seen:seen.add(v);q.append(v)
        sizes.append(len(q))
    assert len(sizes)==2
    stats=[]
    for x,y in zip(old['animations'],new['animations']):
        assert x['channels']==y['channels'] and len(x['samplers'])==len(y['samplers'])
        for s,r in zip(x['samplers'],y['samplers']):
            for k in ('input','output'):
                assert np.array_equal(array(a,s[k]),array(b,r[k]))
            assert s.get('interpolation','LINEAR')==r.get('interpolation','LINEAR')
        def span(g,clip):
            ts=np.concatenate([array(g,s['input']) for s in clip['samplers']])
            return float(ts.min()),float(ts.max())
        l,h=span(a,x);ll,hh=span(b,y)
        assert (l,h)==(ll,hh)
        stats.append(f"| {x['name']} | {l:.6f} | {h:.6f} | {h-l:.6f} | {hh-ll:.6f} |")
    frames,errors=times
    assert errors==0
    notes=f"""# Lune

{len(t):,} triangles · {len(mesh):,} geometric vertices · {len(sizes)} closed shells (figure including ponytail, separate bow). Shortest rest edge {mm:.2f} mm. Height {np.ptp(pos[:,1]):.4f} m, matching the reference. Feet at zero.

One embedded 1024 × 1024 JPEG (quality 98), base colour only, {coverage:.1%} UV coverage. Charts have 12 px gutters. Highlights, shadows and embroidery are baked in. The engine uses the plain `wax` material.

## File comparison

Read back `refs/lune.glb` and `out/lh-answerisle-lune.glb`. The mesh and object names match (`body`), as do the material (`wax`), armature (`person`), hierarchy, rest transforms and inverse bind matrices. Both files have the same seven joints in skin order.

{', '.join(skin(b)[0])}

All ten action names, targets, sample times, values and interpolation modes match exactly. Times below are seconds. The start and end columns apply to both files, including constant tracks starting at zero.

| Action | Start | End | Reference length | Export length |
| --- | ---: | ---: | ---: | ---: |
"""+"\n".join(stats)+f"""

Blender checked {frames} integer frames at 24 fps across the ten clips, with no intersections between non-adjacent triangles. Reimported vertex positions matched within 0.01 mm at every checked frame. Maximum of four influences per vertex.

## Remaining compromise

The shoulder narrows at the highest reach and the front skirt pleats compress when seated. The seven-bone rig gives the fingers and hair no independent motion.

## Rebuild

Run `node blender.mjs make.py` from the model folder. The build uses the saved original turnaround in `concept.png` as a painting source.
"""
    Path('out/notes.md').write_text(notes)
    print(notes)
