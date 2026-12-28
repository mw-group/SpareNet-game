"""Write the Blender mesh and UV data with the unmodified sampled animations and skin.
Preserving GLB sampler streams avoids losing the source's first frame and STEP channels.
"""
import json, struct
import numpy as np
from collections import Counter
import form as g
source='refs/club3.glb'
target='out/lh-rumble-club3.glb'
def read(path):
    raw=open(path,'rb').read()
    magic,version,size,jslen,k=struct.unpack_from('<4s4I',raw)
    assert magic==b'glTF' and size==len(raw) and version==2 and k==0x4e4f534a
    js=json.loads(raw[20:20+jslen])
    return js,raw[28+jslen:]
def bytes_for(js,data,index):
    a=js['accessors'][index]
    view=js['bufferViews'][a['bufferView']]
    k=view.get('byteOffset',0)
    return data[k:k+view['byteLength']]
def dump(mesh):
    js,original=read(source)
    js['asset']['generator']='Blender 5.1 / Club 3'
    buf=bytearray()
    def append(data,target=None):
        while len(buf)%4:buf.append(0)
        view=dict(buffer=0,byteOffset=len(buf),byteLength=len(data))
        if target:view['target']=target
        buf.extend(data)
        return view
    # Input accessors 0..5 are replaced completely, including the vertex colour at 2.
    for i,view in enumerate(js['bufferViews'][6:],6):
        k=view.get('byteOffset',0)
        js['bufferViews'][i]=append(original[k:k+view['byteLength']])
    slots=[js['nodes'][j]['name'] for j in js['skins'][0]['joints']]
    pos=[];norm=[];tex=[];bones=[];weights=[];ind=[];saved={}
    def yup(v):return v.x,v.z,-v.y
    uv=mesh.uv_layers.active.data
    for t in mesh.loop_triangles:
        for i,li in zip(t.vertices,t.loops):
            u,v=uv[li].uv
            key=(i,u,v)
            if key not in saved:
                saved[key]=len(saved)
                pos.append(yup(mesh.vertices[i].co))
                norm.append(yup(mesh.vertices[i].normal))
                tex.append((u,1-v))
                w=sorted([(a,slots.index(b)) for b,a in g.W[i].items() if a>0],reverse=True)
                assert len(w)<=4 and abs(sum(x[0] for x in w)-1)<.0001
                w+= [(0.,0)]*(4-len(w))
                bones.append([x[1] for x in w])
                weights.append([x[0] for x in w])
            ind.append(saved[key])
    for k,(array,dt,enum,typename) in enumerate([(pos,'<f4',5126,'VEC3'),(norm,'<f4',5126,'VEC3'),(tex,'<f4',5126,'VEC2'),(bones,'u1',5121,'VEC4'),(weights,'<f4',5126,'VEC4'),(ind,'<u2',5123,'SCALAR')]):
        arr=np.asarray(array,dtype=dt)
        assert np.isfinite(arr).all()
        js['bufferViews'][k]=append(arr.tobytes(),34963 if k==5 else 34962)
        acc=dict(bufferView=k,componentType=enum,count=len(arr),type=typename)
        if k==0:acc.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
        js['accessors'][k]=acc
    att=js['meshes'][0]['primitives'][0]['attributes']
    att['TEXCOORD_0']=att.pop('COLOR_0')
    js['images']=[dict(name='League',mimeType='image/jpeg',bufferView=len(js['bufferViews']))]
    js['bufferViews'].append(append(open('tmp/league.jpg','rb').read()))
    js['textures']=[dict(source=0)]
    mat=js['materials'][0]
    mat['pbrMetallicRoughness']['baseColorTexture']=dict(index=0)
    mat['doubleSided']=False
    js['buffers']=[dict(byteLength=len(buf))]
    while len(buf)%4:buf.append(0)
    jsraw=json.dumps(js,separators=(',',':')).encode()
    jsraw+=b' '*(-len(jsraw)%4)
    with open(target,'wb') as f:
        f.write(struct.pack('<4s4I',b'glTF',2,28+len(jsraw)+len(buf),len(jsraw),0x4e4f534a))
        f.write(jsraw)
        f.write(struct.pack('<II',len(buf),0x004e4942))
        f.write(buf)
    validate()
def validate():
    a,ab=read(source);b,bb=read(target)
    def array(doc,blob,i):
        acc=doc['accessors'][i]
        typ={5126:'<f4',5123:'<u2',5121:'u1'}[acc['componentType']]
        return np.frombuffer(bytes_for(doc,blob,i),typ).reshape(acc['count'],-1)
    def inventory(doc,blob):
        sk=doc['skins'][0]
        bones=[doc['nodes'][i]['name'] for i in sk['joints']]
        meshes=[m['name'] for m in doc['meshes']]
        times={}
        for act in doc['animations']:
            inputs=[array(doc,blob,q['input']) for q in act['samplers']]
            times[act['name']]=(float(min(x.min() for x in inputs)),float(max(x.max() for x in inputs)))
        return bones,meshes,times
    bones,meshes,times=inventory(a,ab)
    bones2,meshes2,times2=inventory(b,bb)
    assert (bones,meshes,times)==(bones2,meshes2,times2)
    for k in ['animations','nodes','skins']:
        assert a[k]==b[k]
    for i in range(6,len(a['accessors'])):
        assert a['accessors'][i]==b['accessors'][i] and bytes_for(a,ab,i)==bytes_for(b,bb,i)
    v=array(b,bb,0)
    h=v[:,1].max()-v[:,1].min()
    assert abs(float(h)-a['accessors'][0]['max'][1])<.0002 and v[:,1].min()==0
    assert np.allclose(np.linalg.norm(array(b,bb,1),axis=1),1,atol=1e-5)
    assert np.allclose(np.sum(array(b,bb,4),axis=1),1)
    uv=array(b,bb,2)
    assert uv.min()>0 and uv.max()<1
    assert b['materials'][0]['name']==a['materials'][0]['name']=='wax'
    assert b['meshes'][0]['primitives'][0]['attributes'].keys()=={'POSITION','NORMAL','JOINTS_0','WEIGHTS_0','TEXCOORD_0'}
    # Weld only exact duplicate positions introduced at UV seams.
    unique,inv=np.unique(v,axis=0,return_inverse=True)
    tri=inv.reshape(-1)[array(b,bb,5).reshape(-1,3)]
    assert len(tri)<=6000 and not (np.diff(np.sort(tri,axis=1),axis=1)==0).any()
    edges=Counter();graph=[set() for _ in unique]
    for f in tri:
        for i,j in zip(f,np.roll(f,1)):
            graph[i].add(j);graph[j].add(i)
            edges[i,j]+=1
    assert all(count==1 and edges[j,i]==1 for (i,j),count in edges.items())
    shells=0
    remaining=set(range(len(graph)))
    while remaining:
        stack=[remaining.pop()]
        while stack:
            i=stack.pop()
            for k in graph[i].intersection(remaining):
                stack.append(k);remaining.remove(k)
        shells+=1
    assert shells==1
    img=b['bufferViews'][b['images'][0]['bufferView']]
    p=img['byteOffset'];jpeg=bb[p:p+img['byteLength']]
    assert jpeg[:2]==b'\xff\xd8' and len(b['images'])==1
    wh=struct.unpack_from('>HH',jpeg,jpeg.index(b'\xff\xc0')+5)
    assert wh==(1024,1024)
    print('Reopened and checked both GLBs:',len(tri),'triangles',len(v),'vertices with UV seams',shells,'shell',h,'m',wh,times)
    bone_list=', '.join(f'`{name}`' for name in bones2)
    with open('out/notes.md','w') as f:
        f.write(f"""# Club 3 · Bowling frog

{len(tri):,} triangles, {shells} continuous closed shell, {float(h):.6f} m tall. One {wh[1]} × {wh[0]} high-quality JPEG supplies the base colour for `wax`. The light, contact shadows and reflections are painted in. The skin uses at most four influences per vertex.

## File comparison

Read back `refs/club3.glb` and `out/lh-rumble-club3.glb`. Both have the single mesh `{meshes2[0]}` on `club3`. All {len(bones)} bone names, parents, rest transforms and inverse bind matrices match.

{bone_list}

All seven action names and lengths match. The sampled channels and timing data are byte-identical. Lengths run from first to last key. Both files start at 1/24 s.

| Action | Reference length (s) | Export length (s) | Last key (s) |
| --- | ---: | ---: | ---: |
""")
        for name,(start,end) in times.items():
            start2,end2=times2[name]
            f.write(f'| {name} | {end-start:.6f} | {end2-start2:.6f} | {end2:.6f} |\n')
        f.write("""
## Remaining compromises

The raised arms clip the sides of the head during `cheer`. The fingertips briefly clip the crown in `glad`. The throwing sleeve pinches at full twist. The fixed smile leaves the bowed pose to convey sadness.
""")
