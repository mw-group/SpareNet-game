"""Write Blender's evaluated design in the original animation container.
The armature and its sampled GLTF channels stay byte exact, including the first-frame offset.
"""
import json,struct
from pathlib import Path
import numpy as np
from collections import Counter
import bpy
OLD='refs/man1.glb'
NEW='out/lh-bathhouse-man1.glb'
def read(path):
    b=Path(path).read_bytes()
    magic,version,size,l,t=struct.unpack_from('<4sIII4s',b)
    assert magic==b'glTF' and version==2 and size==len(b) and t==b'JSON'
    return json.loads(b[20:20+l]),b[28+l:]
def write(path,g,buf):
    d=json.dumps(g,separators=(',',':'),allow_nan=False).encode()
    d+=b' '*(-len(d)%4)
    Path(path).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(d)+len(buf),len(d),b'JSON')+d+struct.pack('<I4s',len(buf),b'BIN\x00')+buf)
def export(ob):
    m=ob.data
    m.calc_loop_triangles()
    old,source=read(OLD)
    views=old['bufferViews'];access=old['accessors']
    names=[old['nodes'][i]['name'] for i in old['skins'][0]['joints']]
    attr=old['meshes'][0]['primitives'][0]['attributes']
    del attr['COLOR_0']
    attr['TEXCOORD_0']=2
    access[2]['type']='VEC2'
    # Split vertices only on actual UV seams
    ix=[];loopmap={};p=[];n=[];st=[];j=[];w=[]
    for tri in m.loop_triangles:
        for idx in tri.loops:
            i=m.loops[idx].vertex_index
            u,v=m.uv_layers.active.data[idx].uv
            key=(i,u,v)
            if key not in loopmap:
                vert=m.vertices[i]
                loopmap[key]=len(p)
                x,y,z=vert.co
                p.append((x,z,-y))
                a,b,c=vert.normal
                n.append((a,c,-b))
                st.append((u,1-v))
                skin=sorted([(e.weight,names.index(ob.vertex_groups[e.group].name)) for e in vert.groups if e.weight>1e-6],reverse=True)
                assert 1<=len(skin)<=4
                skin+=[(0.,0)]*(4-len(skin))
                j.append([bone for _,bone in skin])
                w.append([f/sum(t for t,_ in skin) for f,_ in skin])
            ix.append(loopmap[key])
    arrays=[np.array(x,dtype=fmt) for x,fmt in zip((p,n,st,j,w,ix),('<f4','<f4','<f4','u1','<f4','<u2'))]
    access[0]['max']=arrays[0].max(0).tolist();access[0]['min']=arrays[0].min(0).tolist()
    for i,a in enumerate(arrays):access[i]['count']=len(a)
    jpeg=Path('tmp/Koume.jpg').read_bytes()
    assert jpeg[:2]==b'\xff\xd8'
    k=len(views)
    views.append({'buffer':0})
    data=bytearray()
    for i,d in enumerate(views):
        if i<6:raw=arrays[i].tobytes()
        elif i==k:raw=jpeg
        else:raw=source[d['byteOffset']:d['byteOffset']+d['byteLength']]
        d['byteOffset']=len(data);d['byteLength']=len(raw)
        data.extend(raw);data.extend(b'\0'*(-len(data)%4))
    old['buffers'][0]['byteLength']=len(data)
    old['images']=[dict(name='Koume',mimeType='image/jpeg',bufferView=k)]
    old['textures']=[dict(source=0,sampler=0)]
    old['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)]
    old['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    old['asset']['generator']='Blender '+bpy.app.version_string+' / Koume'
    write(NEW,old,data)
    print('Packed',len(ix)//3,'triangles,',len(p),'vertices with UV splits,',len(data),'bytes')
def view(g,b,i):
    v=g['bufferViews'][i]
    return b[v['byteOffset']:v['byteOffset']+v['byteLength']]
def verify():
    def description(g):
        bones=[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
        meshes=[i['name'] for i in g['meshes']]
        motion={}
        for a in g['animations']:
            times=[g['accessors'][s['input']] for s in a['samplers']]
            r=(min(t['min'][0] for t in times),max(t['max'][0] for t in times))
            motion[a['name']]=(r[1]-r[0],max(t['count'] for t in times))
        return bones,meshes,motion
    g,b=read(NEW);ref,orig=read(OLD)
    bones,meshes,motion=description(g);oldbones,oldmeshes,oldmotion=description(ref)
    assert [v['name'] for v in g['materials']]==[v['name'] for v in ref['materials']]==['wax']
    assert (bones,meshes,motion)==(oldbones,oldmeshes,oldmotion)
    for field in ['nodes','animations','skins','scenes']:assert g[field]==ref[field]
    assert g['accessors'][6:]==ref['accessors'][6:]
    assert all(view(g,b,i)==view(ref,orig,i) for i in range(6,len(ref['bufferViews'])))
    def array(i):
        a=g['accessors'][i]
        return np.frombuffer(view(g,b,a['bufferView']),dtype={5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
    p,n,uv,j,w,f=map(array,range(6))
    assert np.isfinite(p).all() and np.isfinite(n).all() and np.isfinite(uv).all()
    assert np.max(abs(w.sum(1)-1))<1e-5 and w.min()>=0 and j.max()<len(bones)
    assert np.max(abs(np.linalg.norm(n,axis=1)-1))<1e-4
    assert set(g['meshes'][0]['primitives'][0]['attributes'])=={'POSITION','NORMAL','JOINTS_0','WEIGHTS_0','TEXCOORD_0'}
    assert len(f)%3==0 and len(f)//3<=6500 and f.max()<len(p)
    assert uv.min()>=0 and uv.max()<=1
    assert abs(float(p[:,1].max())-ref['accessors'][0]['max'][1])<.00001
    assert abs(float(p[:,1].min()))<1e-6
    jpeg=view(g,b,g['images'][0]['bufferView'])
    assert jpeg==Path('tmp/Koume.jpg').read_bytes()
    img=bpy.data.images.load(str(Path('tmp/Koume.jpg').resolve()),check_existing=True)
    assert list(img.size[:])==[1024,1024] and len(g['textures'])==1
    _,weld=np.unique(p,axis=0,return_inverse=True)
    tris=weld[f.ravel()].reshape((-1,3))
    edges=Counter()
    links=[set() for _ in range(weld.max()+1)]
    for a,bb,c in tris:
        for i,k in [(a,bb),(bb,c),(c,a)]:
            assert i!=k
            edges[(i,k)]+=1;links[i].add(k);links[k].add(i)
    assert all(v==1 and edges[(k,i)]==1 for (i,k),v in edges.items())
    todo=set(range(len(links)));shells=0
    while todo:
        stack=[todo.pop()];shells+=1
        while stack:
            t=links[stack.pop()]&todo;todo-=t;stack+=list(t)
    assert shells==2
    lines=['# Koume • Bathhouse guest','',
           f'{len(f)//3:,} triangles · {shells} closed shells (figure and spectacles) · one 1024 × 1024 base color JPEG, quality 97. The 39 UV islands have 10 px gutters.','',
           f'Height {p[:,1].max():.6f} m. The crown keeps the source height. The sandals now touch zero. The handL grip has a 28 mm opening for the separate bat. No bat was supplied for a fit test. Maximum of {int((w>0).sum(1).max())} bone influences per vertex.','',
           '## File comparison','',
           'Read both GLBs after export. The mesh lists match ('+', '.join(meshes)+'). Both use wax. The armature, joint order, rest transforms, inverse bind matrices and sampled animation channels match, including the original timestamps.','',
           f'All {len(bones)} joint names match in order.','',
           ', '.join(bones), '',
           'Durations below run from the first key to the last in seconds. Both files start the clips at 1/24 second.','',
           '| Motion | Reference | Export | Samples¹ |','|---|---:|---:|---:|']
    for name,(sec,count) in motion.items():lines.append(f'| {name} | {oldmotion[name][0]:.6f} | {sec:.6f} | {count} |')
    lines+=['','¹ Longest channel per clip. Constant tracks retain their original two keys.','','## Remaining rough edges','',
            'With the original wrist paths, the raised arms clip the ears and hair in cheer. There is briefer contact with the face and glasses in glad and smash, and the sleeves can fold through at the armpit.','']
    Path('out/notes.md').write_text('\n'.join(lines))
    print('Verified',len(motion),'motions,',len(bones),'bones,',meshes,shells,'shells')
