"""Encode Blender's triangulated skinned mesh, retaining the source animation streams exactly."""
from glbio import *
import os,math
from collections import Counter
dest='out/lh-blotter-kart-pim.glb'
source='refs/kart-pim.glb'
def encode(obj):
    g,b=read(source)
    pr=g['meshes'][0]['primitives'][0]
    v,ac=g['bufferViews'],g['accessors']
    data=bytearray()
    g['bufferViews']=[]
    def blob(block):
        data.extend(b'\0'*(-len(data)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(block)))
        data.extend(block)
        return len(g['bufferViews'])-1
    def attrib(arr,kind,typ,replace=None):
        arr=np.array(arr,{5126:np.float32,5123:np.uint16,5121:np.uint8}[kind])
        a=dict(bufferView=blob(arr.tobytes()),componentType=kind,count=len(arr),type=typ)
        if replace==0:a.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
        if replace is None:
            ac.append(a)
            return len(ac)-1
        ac[replace]=a
        return replace
    m=obj.data
    names=[g['nodes'][j]['name'] for j in g['skins'][0]['joints']]
    vertmap={};pos=[];nor=[];tex=[];joints=[];weights=[];ids=[]
    # A seam can split UVs but retains identical skinning and smooth normals
    def up(p):return float(p[0]),float(p[2]),float(-p[1])
    for t in m.loop_triangles:
        for li in t.loops:
            i=m.loops[li].vertex_index
            u,vv=m.uv_layers.active.data[li].uv
            key=(i,u,vv)
            if key not in vertmap:
                vertmap[key]=len(pos)
                vtx=m.vertices[i]
                pos.append(up(vtx.co));nor.append(up(vtx.normal));tex.append((u,1-vv))
                pairs=sorted([(names.index(obj.vertex_groups[q.group].name),q.weight) for q in vtx.groups if q.weight>0],key=lambda j:-j[1])
                assert len(pairs)<=4 and abs(sum(q[1] for q in pairs)-1)<1e-5
                j,w=zip(*(pairs+[(0,0.)]*(4-len(pairs))))
                joints.append(j);weights.append(w)
            ids.append(vertmap[key])
    attr=pr['attributes']
    del attr['COLOR_0']
    attrib(pos,5126,'VEC3',0)
    attr['NORMAL']=attrib(nor,5126,'VEC3',1)
    attrib(joints,5121,'VEC4',2);attrib(weights,5126,'VEC4',3)
    attrib(ids,5123,'SCALAR',4)
    for i,slot in enumerate(v[5:],5):
        assert ac[i]['bufferView']==i
        off=slot['byteOffset']
        assert blob(b[off:off+slot['byteLength']])==i
    for anim in g['animations']:
        for ch in anim['samplers']:
            i=ch['input'];times=acc(g,data,i).copy()
            ac[i].update(min=times.min(0).tolist(),max=times.max(0).tolist())
    attr['TEXCOORD_0']=attrib(tex,5126,'VEC2')
    jpg=blob(open('tmp/pim.jpg','rb').read())
    g.update(images=[dict(bufferView=jpg,mimeType='image/jpeg',name='Pim')],textures=[dict(source=0)])
    g['materials'][0].update(pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0.,roughnessFactor=1.),doubleSided=False)
    g['asset']={'version':'2.0','generator':'Blender 5.1 | Pim'}
    g['buffers'][0]['byteLength']=len(data)
    data.extend(b'\0'*(-len(data)%4))
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open(dest,'wb') as f:
        f.write(struct.pack('<4sIIII',b'glTF',2,28+len(js)+len(data),len(js),0x4e4f534a))
        f.write(js);f.write(struct.pack('<II',len(data),0x004e4942));f.write(data)
def compare():
    def stats(file):
        g,b=read(file)
        p=g['meshes'][0]['primitives'][0]
        bones=[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
        meshes=[m['name'] for m in g['meshes']]
        clips={}
        tracks=[]
        for a in g['animations']:
            channels=[]
            for s in a['samplers']:
                times=acc(g,b,s['input']).flatten()
                vals=acc(g,b,s['output'])
                tracks.append((times.tobytes(),vals.tobytes()))
                channels.extend([float(min(times)),float(max(times))])
            clips[a['name']]=(min(channels),max(channels))
        pos=acc(g,b,p['attributes']['POSITION'])
        return g,b,bones,meshes,clips,tracks,pos
    src,sb,bs,ms,cs,ts,ps=stats(source)
    dst,db,bd,md,cd,td,pd=stats(dest)
    assert (bs,ms,cs,ts)==(bd,md,cd,td)
    assert [m['name'] for m in src['materials']]==[m['name'] for m in dst['materials']]
    assert len(dst['images'])==1 and dst['images'][0]['mimeType']=='image/jpeg'
    assert 'cameras' not in dst and 'extensions' not in dst
    assert src['nodes']==dst['nodes'] and src['skins']==dst['skins'] and src['animations']==dst['animations']
    assert np.array_equal(acc(src,sb,5),acc(dst,db,5))
    assert (ps[:,1].min(),ps[:,1].max())==(pd[:,1].min(),pd[:,1].max())
    pr=dst['meshes'][0]['primitives'][0]
    I=acc(dst,db,pr['indices']).reshape(-1,3)
    vt,ids=np.unique(pd,axis=0,return_inverse=True)
    tr=ids.reshape(-1)[I]
    parents=list(range(len(vt)))
    def root(i):
        while parents[i]!=i:i=parents[i]
        return i
    edges=Counter()
    for a,b,c in tr:
        for j,k in [(a,b),(b,c),(c,a)]:
            parents[root(j)]=root(k)
            edges[j,k]+=1
    assert all(edges[a,b]==edges[b,a]==1 for a,b in edges)
    shell=len({root(i) for i in range(len(vt))})
    print('After UV weld:',len(vt),'vertices',shell,'watertight shells,',len(tr),'triangles')
    print('Min edge length',np.linalg.norm(vt[tr]-np.roll(vt[tr],1,axis=1),axis=-1).min())
    attr=pr['attributes']
    assert np.allclose(np.linalg.norm(acc(dst,db,attr['NORMAL']),axis=1),1,atol=1e-4)
    assert 'COLOR_0' not in attr
    return cs,cd,bs,bd,ms,md,len(tr),shell
def notes():
    from check import charts,near,check_edges
    # Compare again from disk after the proof render.
    cs,cd,bs,bd,ms,md,count,shells=compare()
    g,b=read(dest)
    p=g['meshes'][0]['primitives'][0]
    attr=p['attributes']
    uv=acc(g,b,attr['TEXCOORD_0'])
    tr=acc(g,b,p['indices']).reshape(-1,3)
    xyz=acc(g,b,attr['POSITION'])
    wt=acc(g,b,attr['WEIGHTS_0'])
    wx=int((wt>0).sum(1).max())
    uv=uv[tr]*1024
    coverage=abs(np.linalg.det(uv[:,1:]-uv[:,:1])).sum()/(2*1024**2)
    d=np.load('tmp/cage.npz')
    gap=charts(uv,d['tri'],d['tags'])
    assert not near(d['pts'],d['tri'],d['tags'])
    assert not check_edges(d['pts'],d['tri'],d['tags'])
    assert gap>=8
    assert wx<=4
    def names(items):return ', '.join('`'+item+'`' for item in items)
    report=f"""# Pim

{count:,} triangles · {shells} closed shells · one embedded 1024 × 1024 RGB JPEG · `solid`

Pim, including the gloves and scarf, is one continuous surface. The spool, cockpit and steering wheel form the second shell. The bumper frame is the third. The atlas uses {coverage:.1%} of its area with a {gap:.0f} px minimum gap between islands. At most {wx} bones influence a vertex.

## File comparison

The build compared `refs/kart-pim.glb` with `out/lh-blotter-kart-pim.glb` after export. The hierarchy, rest transforms, inverse bind matrices, animation targets, interpolation, sample times and sampled values match exactly.

| Item | Reference | Export |
|---|---|---|
| Bones | {names(bs)} | {names(bd)} |
| Mesh | {names(ms)} | {names(md)} |
| Height | {float(np.ptp(acc(*read(source),0)[:,1])):.7f} m | {float(np.ptp(xyz[:,1])):.7f} m |

| Action | Reference start–end (s) | Export start–end (s) | Length in both (s) |
|---|---|---|---|
"""
    for key,(lo,hi) in cs.items():
        a,z=cd[key]
        report+=f'| `{key}` | {lo:.5f}–{hi:.5f} | {a:.5f}–{z:.5f} | {z-a:.5f} |\n'
    report+="""
## What still bothers me

At full lean the gloves slide across the wheel and can clip the rim. The fingertips press into the cap during the cheer. On hard hits the torso can clip the seat and the scarf can clip the cap.

Rebuild from this folder with `node blender.mjs make.py`. The build uses the installed Python 3, NumPy and Pillow to assemble the sheet from Blender renders.
"""
    open('out/notes.md','w').write(report)
