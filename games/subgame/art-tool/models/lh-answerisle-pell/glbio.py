import json,numpy as np,struct
def load(path):
    b=open(path,'rb').read()
    n=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+n]),b[28+n:]
def acc(g,b,i):
    a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
    n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
    return np.frombuffer(b,offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=n*a['count'],dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(-1,n)

# This specialised exporter writes the triangulated Blender mesh and reuses the
# rig's original animation buffers. No conversion through Euler angles or time rounding.
source='refs/pell.glb'
target='out/lh-answerisle-pell.glb'
def write(ob):
    g,blob=load(source)
    original=g['accessors']
    src=[acc(g,blob,i) for i in range(len(original))]
    buf=bytearray()
    g['accessors']=[];g['bufferViews']=[]
    def append(raw,target=None):
        buf.extend(bytes((-len(buf))%4))
        view=dict(buffer=0,byteOffset=len(buf),byteLength=len(raw))
        if target:view['target']=target
        g['bufferViews'].append(view)
        buf.extend(raw)
        return len(g['bufferViews'])-1
    def data(arr,kind,typ=5126,usage=None,limits=False):
        a=np.array(arr,{5126:'<f4',5123:'<u2',5121:'u1'}[typ])
        view=append(a.tobytes(),usage)
        desc=dict(bufferView=view,count=len(a),type=kind,componentType=typ)
        if limits:
            desc.update(min=a.reshape(len(a),-1).min(0).tolist(),max=a.reshape(len(a),-1).max(0).tolist())
        g['accessors'].append(desc)
        return len(g['accessors'])-1
    bones=[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
    me=ob.data
    tex=me.uv_layers.active
    keys={};tri=[];pos=[];nrm=[];uv=[];wt=[];joint=[]
    def yup(vec):return (vec.x,vec.z,-vec.y)
    for t in me.loop_triangles:
        for corner,index in zip(t.loops,t.vertices):
            u,v=tex.data[corner].uv
            key=(index,u,v)
            if key not in keys:
                keys[key]=len(pos)
                vert=me.vertices[index]
                pos.append(yup(vert.co));nrm.append(yup(vert.normal));uv.append((u,1-v))
                influence=sorted([(vg.weight,bones.index(ob.vertex_groups[vg.group].name)) for vg in vert.groups if vg.weight>0],reverse=True)
                assert 1<=len(influence)<=4
                influence+=[(0.,0)]*(4-len(influence))
                joint.append([j for w,j in influence]);wt.append([w for w,j in influence])
            tri.append(keys[key])
    attrs=dict(POSITION=data(pos,'VEC3',usage=34962,limits=True),NORMAL=data(nrm,'VEC3',usage=34962),
               TEXCOORD_0=data(uv,'VEC2',usage=34962),JOINTS_0=data(joint,'VEC4',5121,34962),
               WEIGHTS_0=data(wt,'VEC4',usage=34962))
    prim=dict(attributes=attrs,indices=data(tri,'SCALAR',5123,34963),material=0)
    g['meshes'][0]['primitives']=[prim]
    remap={}
    def migrate(i):
        if i not in remap:remap[i]=data(src[i],original[i]['type'],limits=original[i]['type']=='SCALAR')
        return remap[i]
    for skin in g['skins']:
        skin['inverseBindMatrices']=migrate(skin['inverseBindMatrices'])
    for an in g['animations']:
        for s in an['samplers']:
            for channel in ('input','output'):s[channel]=migrate(s[channel])
    g['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    g['materials'][0]['doubleSided']=False
    img=open('tmp/atlas.jpg','rb').read()
    assert img[:2]==b'\xff\xd8'
    g['images']=[dict(name='Pell',mimeType='image/jpeg',bufferView=append(img))]
    g['textures']=[dict(sampler=0,source=0)]
    g['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)]
    g['asset']=dict(version='2.0',generator='Pell / Blender 5.1')
    g['buffers']=[dict(byteLength=len(buf))]
    buf.extend(bytes((-len(buf))%4))
    meta=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode('utf-8')
    meta+=b' '*((-len(meta))%4)
    with open(target,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(buf)+len(meta),len(meta),b'JSON'))
        f.write(meta);f.write(struct.pack('<I4s',len(buf),b'BIN\0'));f.write(buf)
    verify()
def verify():
    a,ab=load(source);b,bb=load(target)
    def A(i):return acc(a,ab,i)
    def B(i):return acc(b,bb,i)
    def names(g,tag):return [i['name'] for i in g[tag]]
    def bones(g):return [g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
    for key in ('meshes','animations','materials'):assert names(a,key)==names(b,key)
    assert bones(a)==bones(b) and a['nodes']==b['nodes']
    assert np.array_equal(A(a['skins'][0]['inverseBindMatrices']),B(b['skins'][0]['inverseBindMatrices']))
    def motion(act,read):
        keys=[read(s['input']) for s in act['samplers']]
        return (min(float(t.min()) for t in keys),max(float(t.max()) for t in keys))
    lengths=[]
    for old,new in zip(a['animations'],b['animations']):
        assert old['channels']==new['channels']
        assert len(old['samplers'])==len(new['samplers'])
        for sam,other in zip(old['samplers'],new['samplers']):
            for key in ('input','output'):assert np.array_equal(A(sam[key]),B(other[key]))
            assert sam.get('interpolation')==other.get('interpolation')
        start,end=motion(old,A)
        t0,t1=motion(new,B)
        lengths.append(f"| {old['name']} | {start:.6f} | {end:.6f} | {t0:.6f} | {t1:.6f} | {t1-t0:.6f} |")
    prim=b['meshes'][0]['primitives'][0]
    attrs=prim['attributes']
    assert set(attrs)=={'POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0'}
    pts=B(attrs['POSITION'])
    assert pts[:,1].min()==0 and np.ptp(pts[:,1])==np.ptp(A(0)[:,1])
    assert np.allclose(np.linalg.norm(B(attrs['NORMAL']),axis=1),1)
    assert np.allclose(B(attrs['WEIGHTS_0']).sum(1),1)
    assert B(attrs['JOINTS_0']).max()<7
    tr=B(prim['indices']).reshape(-1,3)
    assert len(tr)<=5500
    # Weld only UV splits when counting geometric components.
    parents={}
    def find(p):
        p=tuple(p)
        while p!=parents.setdefault(p,p):p=parents[p]
        return p
    for i,j,k in tr:
        v=find(pts[i])
        for index in (j,k):parents[find(pts[index])]=v
    shells=len({find(p) for p in pts})
    assert shells==3
    uv=B(attrs['TEXCOORD_0'])[tr]
    d1,d2=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]
    area=abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]).sum()*.5
    note=f"""# Pell

{len(tr):,} triangles · {shells} connected shells after welding the UV splits · {np.ptp(pts[:,1]):.6f} m tall

The body runs continuously from the soles to the crown. The spectacles and the bow are separate. A single 1024 × 1024 JPEG supplies the base colour. The UV triangles cover {area:.1%} of the atlas. No vertex colours, shape keys or external files.

## File comparison

Compared `refs/pell.glb` and `out/lh-answerisle-pell.glb` after writing. Mesh `{names(b,'meshes')[0]}`, material `{names(b,'materials')[0]}` and all {len(bones(b))} joint names match. The joint order is {', '.join(bones(b))}. Node transforms, hierarchy, inverse bind matrices and every sampled channel, time and value match exactly.

All {len(lengths)} clip names and lengths match. Times are in seconds. Some tracks start on frame one and some have a constant key at zero, so both time bounds are included.

| Action | Original start | Original end | Export start | Export end | Span |
| --- | ---: | ---: | ---: | ---: | ---: |
"""+'\n'.join(lengths)+"""

## Remaining compromise

The sleeve narrows when the arm lifts high. I kept the original seven-bone rig and tucked the waving side of the bob higher to clear the cuff. The fingers are individually shaped but move with the hand.
"""
    open('out/notes.md','w').write(note)
    print(note)
if __name__=='__main__':verify()
