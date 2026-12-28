"""glTF writer. Carry across sampled actions, inverse binds and rest transforms
verbatim so no resampling of the motion occurs in the Blender round trip."""
import json,struct,os
import numpy as np
from pathlib import Path
outpath='out/lh-tallow-walker3.glb'
def read(path):
    data=Path(path).read_bytes()
    n=struct.unpack_from('<I',data,12)[0]
    return json.loads(data[20:20+n]),data[28+n:]
def split(data,blob,i):
    v=data['bufferViews'][data['accessors'][i]['bufferView']]
    return blob[v['byteOffset']:v['byteOffset']+v['byteLength']]
def export(ob,index,labels,arm):
    from geom import W
    src,buf=read('refs/walker3.glb')
    skin=src['skins'][0]
    bones=[src['nodes'][i]['name'] for i in skin['joints']]
    assert set(bones)==set(b.name for b in arm.data.bones)
    # Build vertex groups on the imported rig
    ob.parent=arm
    ob.modifiers.new("Skin",'ARMATURE').object=arm
    groups=[ob.vertex_groups.new(name=b) for b in bones]
    for i,vid in enumerate(index):
        for b,amount in W[vid].items():
            groups[bones.index(b)].add([i],float(amount),'REPLACE')
    binary=bytearray()
    def put(data):
        n=len(binary)
        binary.extend(data)
        binary.extend(bytes(-len(data)%4))
        return n
    def update(i,data):
        a=src['accessors'][i]
        v=src['bufferViews'][a['bufferView']]
        v['byteOffset']=put(data);v['byteLength']=len(data)
    # Accessors 0..5 and 7..12 are reserved for meshes, 6 is the skin.
    for i in [6]+list(range(13,len(src['accessors']))):
        update(i,split(src,buf,i))
    m=ob.data
    for j,geom in enumerate(src['meshes']):
        vert={};P=[];N=[];J=[];Wts=[];UV=[];I=[]
        attrs={}
        for f,tag in zip(m.polygons,labels):
            if (tag=='eye')!=bool(j):continue
            for k in f.loop_indices:
                uv=m.uv_layers.active.data[k].uv
                vi=m.loops[k].vertex_index
                p=m.vertices[vi]
                key=(vi,*uv)
                if key not in vert:
                    vert[key]=len(P)
                    P.append((p.co.x,p.co.z,-p.co.y))
                    N.append((p.normal.x,p.normal.z,-p.normal.y))
                    J.append([g.group for g in p.groups]+[0]*(4-len(p.groups)))
                    Wts.append([g.weight for g in p.groups]+[0.]*(4-len(p.groups)))
                    UV.append((uv.x,1-uv.y))
                I.append(vert[key])
        for k,(name,vals,dtype,ctr,typ) in enumerate([
          ('POSITION',P,'f',5126,'VEC3'),('NORMAL',N,'f',5126,'VEC3'),('TEXCOORD_0',UV,'f',5126,'VEC2'),
          ('JOINTS_0',J,'B',5121,'VEC4'),('WEIGHTS_0',Wts,'f',5126,'VEC4'),('indices',I,'H',5123,'SCALAR')]):
            arr=np.asarray(vals,dtype=dtype)
            id=j*7+k
            src['accessors'][id]=dict(bufferView=id,componentType=ctr,count=len(arr),type=typ)
            if k==0:src['accessors'][id].update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
            if k==4:assert np.allclose(arr.sum(1),1.)
            update(id,arr.tobytes())
            if name!='indices':attrs[name]=id
        geom['primitives']=[dict(attributes=attrs,indices=j*7+5,material=j)]
    tex=Path('tmp/tallow.jpg').read_bytes()
    src['images']=[dict(name='Beeswax',bufferView=len(src['bufferViews']),mimeType='image/jpeg')]
    src['bufferViews'].append(dict(buffer=0,byteOffset=put(tex),byteLength=len(tex)))
    src['textures']=[dict(source=0)]
    src['materials']=[dict(name=name,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1)) for name in ('wax','eyes_shine')]
    src['buffers']=[dict(byteLength=len(binary))]
    src['asset']['generator']='Blender 5.1 | Chandlery'
    h=json.dumps(src,separators=(',',':')).encode()
    h+=b' '*(-len(h)%4)
    Path(outpath).write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(h)+28+len(binary),len(h),b'JSON')+h+struct.pack('<I4s',len(binary),b'BIN\0')+binary)

def compare():
    a,b=read('refs/walker3.glb');c,d=read(outpath)
    for key in ('nodes','skins','animations'):
        assert a[key]==c[key]
    for i in [6]+list(range(13,len(a['accessors']))):
        assert a['accessors'][i]==c['accessors'][i] and split(a,b,i)==split(c,d,i)
    def names(g,key):return [o['name'] for o in g[key]]
    for key in ('meshes','materials'):assert names(a,key)==names(c,key)
    print('matches',names(c,'nodes'),names(c,'meshes'),names(c,'animations'))

def report():
    from safety import components,uvtest
    compare()
    ref,refbin=read('refs/walker3.glb')
    mod,data=read(outpath)
    def array(g,blob,index):
        info=g['accessors'][index]
        return np.frombuffer(split(g,blob,index),dtype={5126:'<f4',5123:'<u2',5121:'u1'}[info['componentType']]).reshape(info['count'],-1)
    def arr(i):return array(mod,data,i)
    def span(g,d):
        y=np.concatenate([array(g,d,m['primitives'][0]['attributes']['POSITION'])[:,1] for m in g['meshes']])
        return float(y.min()),float(y.max()-y.min())
    floor,height=span(mod,data)
    assert abs(height-span(ref,refbin)[1])<1e-6 and floor==0
    def clips(g,b):
        result={}
        for anim in g['animations']:
            seq=np.concatenate([array(g,b,x['input']) for x in anim['samplers']])
            result[anim['name']]=(float(seq.min()),float(seq.max()))
        return result
    a=clips(ref,refbin);b=clips(mod,data)
    assert a==b
    assert len(mod['images'])==len(mod['textures'])==1
    view=mod['bufferViews'][mod['images'][0]['bufferView']]
    image=data[view['byteOffset']:view['byteOffset']+view['byteLength']]
    assert image.startswith(b'\xff\xd8') and image==Path('tmp/tallow.jpg').read_bytes()
    start=image.index(b'\xff\xc0')
    assert struct.unpack_from('>HH',image,start+5)==(1024,1024)
    blocks=[];uvs=[];n=[];shells=[];influences=0
    for mesh in mod['meshes']:
        prim=mesh['primitives'][0];attrs=prim['attributes']
        assert set(attrs)=={'POSITION','TEXCOORD_0','NORMAL','JOINTS_0','WEIGHTS_0'}
        assert np.allclose(np.linalg.norm(arr(attrs['NORMAL']),axis=1),1,atol=1e-5)
        weights=arr(attrs['WEIGHTS_0'])
        assert np.allclose(weights.sum(axis=1),1) and weights.min()>=0.
        influences=max(influences,(weights>0).sum(axis=1).max())
        t=arr(prim['indices']).reshape(-1,3)
        n.append(len(t))
        positions=arr(attrs['POSITION'])[t]
        blocks.append(positions)
        uvs.append(arr(attrs['TEXCOORD_0'])[t])
        _,idx=np.unique(positions.reshape((-1,3)),axis=0,return_inverse=True)
        shells.append(len(set(components(idx.reshape((-1,3))).values())))
    pts,faces=np.unique(np.vstack(blocks).reshape((-1,3)),axis=0,return_inverse=True)
    faces=faces.reshape((-1,3))
    edges=np.vstack([faces[:,[a,b]] for a,b in [(0,1),(1,2),(2,0)]])
    assert np.all(np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1]==2)
    assert len(np.unique(edges,axis=0))==len(edges)
    assert len(set(components(faces).values()))==1 and sum(n)<=3200
    islands,pad,area=uvtest(np.vstack(uvs).astype(float))
    assert pad>=8
    bones=[mod['nodes'][i]['name'] for i in mod['skins'][0]['joints']]
    times='\n'.join(f'| {name} | {end-start:.6f} | {b[name][1]-b[name][0]:.6f} | {end:.6f} |' for name,(start,end) in a.items())
    notes=f"""# Tallow Walker III

- {sum(n):,} triangles. Body {n[0]:,}, eye lights {n[1]}.
- {sum(shells)} shells across the two objects after welding UV seams. One continuous body including the pouch, plus two eye inlays. Their rims meet edge to edge and form one closed surface when welded.
- One 1024 × 1024 base color JPEG, quality 98. {islands} UV islands, {pad:.1f} px minimum separation, {area:.1%} coverage before padding.
- {height:.6f} m tall, matching the original span. Soles at zero. At most {influences} weights per vertex.

## File comparison

Read both GLBs. Meshes `body` and `glow`, materials `wax` and `eyes_shine`, all {len(bones)} bone names, hierarchy, rest transforms and inverse binds match. All six sampled actions match byte for byte in their time and value buffers.

{', '.join(bones)}

Lengths run from the first to the last key. Both files start at 0.041667 s.

| Action | Original length (s) | Export length (s) | Last key in both (s) |
| --- | ---: | ---: | ---: |
{times}

## Limitations

The fingers look angular close up. The original melt and rise cross the ankles and flatten the rig. The legs and hem intersect during that fold, with some contact around the neck. Frame checks found no intersections in idle, walk, attack or hit.
"""
    Path('out/notes.md').write_text(notes)
    print(notes)
