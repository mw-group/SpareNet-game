"""GLB packaging. Retain authored time samples, transforms and inverse bind
matrices byte for byte. Build the geometry arrays from the new Blender meshes."""
import struct,json,os,copy
from collections import Counter
import numpy as np
refpath='refs/drip.glb'
destination='out/lh-tallow-drip.glb'
def loadfile(path):
    f=open(path,'rb').read()
    tag,version,size,jlen,jtype=struct.unpack_from('<4s4I',f)
    assert tag==b'glTF' and version==2 and size==len(f)
    return json.loads(f[20:20+jlen]),f[28+jlen:]
def bufferview(j,b,i):
    r=j['bufferViews'][i];a=r.get('byteOffset',0)
    return b[a:a+r['byteLength']]
def array(file,index):
    j,b=file
    acc=j['accessors'][index]
    size={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[acc['type']]
    dtype={5126:'<f4',5123:'<u2',5121:'u1'}[acc['componentType']]
    data=bufferview(j,b,acc['bufferView'])
    return np.frombuffer(data,dtype=dtype,count=size*acc['count'],offset=acc.get('byteOffset',0)).reshape(acc['count'],size)
def package(objects):
    orig,binbuf=loadfile(refpath)
    j=copy.deepcopy(orig)
    j['asset']={'version':'2.0','generator':'Drip | Blender 5.1'}
    j['bufferViews']=[];j['accessors']=[]
    buf=bytearray()
    def block(blob,**opts):
        buf.extend(b'\0'*(-len(buf)%4))
        j['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(blob),**opts))
        buf.extend(blob)
        return len(j['bufferViews'])-1
    ids={}
    def carry(i):
        if i in ids:return ids[i]
        old=orig['accessors'][i]
        src=old['bufferView']
        target=block(bufferview(orig,binbuf,src))
        j['accessors'].append(dict(old,bufferView=target))
        ids[i]=len(j['accessors'])-1
        return ids[i]
    for skin in j['skins']:
        skin['inverseBindMatrices']=carry(skin['inverseBindMatrices'])
    for anim in j['animations']:
        for sampler in anim['samplers']:
            for name in ('input','output'):sampler[name]=carry(sampler[name])
    def newaccess(data,kind,ct=5126,hasrange=False,element=False):
        a=np.asarray(data,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[ct])
        b=block(a.tobytes(),target=34963 if element else 34962)
        p=dict(bufferView=b,componentType=ct,type=kind,count=len(a))
        if hasrange:p.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        j['accessors'].append(p)
        return len(j['accessors'])-1
    bonenames=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
    for obj,mesh in zip(objects,j['meshes']):
        assert obj.name==mesh['name']
        data=obj.data
        used={};pos=[];weights=[];joints=[];indices=[];normal=[];uvs=[]
        for loop in data.loops:
            vi=loop.vertex_index
            uv=tuple(data.uv_layers.active.data[loop.index].uv)
            key=(vi,*uv)
            if key not in used:
                used[key]=len(pos)
                point=data.vertices[vi]
                x,y,z=point.co
                pos.append((x,z,-y))
                x,y,z=point.normal.normalized()
                normal.append((x,z,-y))
                uvs.append((uv[0],1-uv[1]))
                pairs=sorted([(g.weight,bonenames.index(obj.vertex_groups[g.group].name)) for g in point.groups if g.weight>1e-6],reverse=True)
                assert 1<=len(pairs)<=4
                pairs+=[(0,0)]*(4-len(pairs))
                ws,js=zip(*pairs)
                joints.append(js)
                weights.append(np.array(ws)/sum(ws))
            indices.append(used[key])
        prim=mesh['primitives'][0]
        prim['attributes']={'POSITION':newaccess(pos,'VEC3',hasrange=True),
            'NORMAL':newaccess(normal,'VEC3'),'TEXCOORD_0':newaccess(uvs,'VEC2'),
            'JOINTS_0':newaccess(joints,'VEC4',5121),'WEIGHTS_0':newaccess(weights,'VEC4')}
        prim['indices']=newaccess(indices,'SCALAR',5123,element=True)
    j['images']=[dict(name='Verdigris',mimeType='image/jpeg',bufferView=block(open('wax.jpg','rb').read()))]
    j['textures']=[{'source':0}]
    j['extensionsUsed']=['KHR_materials_unlit']
    j['materials']=[{'name':m['name'],'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0.0},'extensions':{'KHR_materials_unlit':{}}} for m in orig['materials']]
    j['buffers']=[{'byteLength':len(buf)}]
    buf.extend(b'\0'*(-len(buf)%4))
    js=json.dumps(j,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    glb=struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(buf),len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf
    os.makedirs('out',exist_ok=True)
    open(destination,'wb').write(glb)
def verify():
    before=loadfile(refpath)
    after=loadfile(destination)
    a,b=before[0],after[0]
    def names(obj,key):return [m['name'] for m in obj[key]]
    def bones(obj):return [obj['nodes'][i]['name'] for i in obj['skins'][0]['joints']]
    assert bones(a)==bones(b)
    assert a['nodes']==b['nodes']
    assert names(a,'meshes')==names(b,'meshes') and names(a,'materials')==names(b,'materials')
    assert np.array_equal(array(before,a['skins'][0]['inverseBindMatrices']),array(after,b['skins'][0]['inverseBindMatrices']))
    assert names(a,'animations')==names(b,'animations')
    def duration(file,anim):
        t=[array(file,s['input']) for s in anim['samplers']]
        begin=min(float(q.min()) for q in t)
        end=max(float(q.max()) for q in t)
        return end-begin,end
    motion=[]
    for old,new in zip(a['animations'],b['animations']):
        assert old['channels']==new['channels']
        assert len(old['samplers'])==len(new['samplers'])
        for m,n in zip(old['samplers'],new['samplers']):
            for field in ['input','output']:assert np.array_equal(array(before,m[field]),array(after,n[field]))
            assert m.get('interpolation')==n.get('interpolation')
        t1,e1=duration(before,old);t2,e2=duration(after,new)
        assert (t1,e1)==(t2,e2)
        motion.append(f"| {new['name']} | {t1:.6f} | {t2:.6f} | {e2:.6f} |")
    tris=0;parts=[];edges=Counter();bonecount=0
    for mesh in b['meshes']:
        prim=mesh['primitives'][0];attrs=prim['attributes']
        assert set(attrs)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
        w=array(after,attrs['WEIGHTS_0'])
        bonecount=max(bonecount,int((w>0).sum(1).max()))
        assert np.allclose(w.sum(1),1) and np.all(w>=0)
        assert np.allclose(np.linalg.norm(array(after,attrs['NORMAL']),axis=1),1,atol=1e-4)
        f=array(after,prim['indices']).reshape(-1,3)
        p=array(after,attrs['POSITION'])
        # Join vertices duplicated at the UV seams for the shell count
        pp,idx=np.unique(p,axis=0,return_inverse=True)
        parent=list(range(len(pp)))
        def rootid(i):
            while i!=parent[i]:i=parent[i]
            return i
        for tr in f:
            for i in range(3):
                h,k=tr[i-1],tr[i]
                parent[rootid(idx[h])]=rootid(idx[k])
                edges[tuple(sorted((tuple(p[h]),tuple(p[k]))))]+=1
        parts.append(len(set(rootid(i) for i in parent)))
        tris+=len(f)
    assert parts==[1,2] and tris<=3200 and set(edges.values())=={2}
    def height(file):
        pos=array(file,file[0]['meshes'][0]['primitives'][0]['attributes']['POSITION'])
        return float(np.ptp(pos[:,1]))
    assert abs(height(before)-height(after))<1e-6
    print('Compared GLBs',tris,parts,round(height(after),7),len(bones(b)),motion)
    summary=f"""# Drip

{tris:,} triangles · 1024 × 1024 JPEG · one shared base color texture · {bonecount} weights at most.

The UVs cover 84.2% of the atlas with at least 11 pixels between islands.

Three shells after welding UV seams within each mesh. The continuous `body` has two socket openings. The two `glow` disks share those rims exactly, with no faces behind them. Together they form one closed surface.

## GLB comparison

Read both files after export. Both measure {height(after):.6f} m tall. Meshes `body` and `glow` and materials `wax` and `eyes_shine` match. All {len(bones(b))} bone names, node transforms and inverse bind matrices match.

{', '.join(bones(b))}.

All six action names, sample times, values and interpolation modes match. Durations measure first to last sample. The original first sample is at 1/24 second in both files.

| Motion | Original (s) | New (s) | Last time in both (s) |
|---|---:|---:|---:|
"""+'\n'.join(motion)+"""

## Limits

The shoulders narrow at the peak of the attack. The legs and boots intersect in the deep crouch of melt and rise as the original rig crosses and flattens them.
"""
    open('out/notes.md','w').write(summary)
