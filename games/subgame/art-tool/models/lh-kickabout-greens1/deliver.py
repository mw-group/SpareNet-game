"""Write the fitted Blender mesh and its atlas. Keep the authored rig and
sample buffers as delivered, including STEP interpolation and time origins."""
import numpy as np, json,struct
from pathlib import Path
from collections import Counter
from tailor import W
SRC='refs/greens1.glb'
GLB='out/lh-kickabout-greens1.glb'
def read(path):
    b=Path(path).read_bytes()
    magic,v,size,l=struct.unpack('<4sIII',b[:16])
    assert magic==b'glTF' and size==len(b) and v==2
    return json.loads(b[20:20+l]),b[28+l:]
def view(g,b,i):
    v=g['bufferViews'][i];s=v['byteOffset']
    return b[s:s+v['byteLength']]
def data(g,b,i):
    a=g['accessors'][i]
    d={5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']]
    return np.frombuffer(view(g,b,a['bufferView']),d).reshape(a['count'],-1)
def joints(g):return [g['nodes'][i]['name']for i in g['skins'][0]['joints']]
def export(me):
    g,b=read(SRC)
    joint_names=joints(g)
    assert [a['bufferView'] for a in g['accessors'][:6]]==list(range(6))
    arrays=[[],[],[],[],[],[]]
    table={}
    for p in me.polygons:
        for j in p.loop_indices:
            i=me.loops[j].vertex_index
            uv=me.uv_layers[0].data[j].uv
            key=(i,uv.x,uv.y)
            if key not in table:
                table[key]=len(table)
                vertex=me.vertices[i]
                for a,v in zip(arrays,(vertex.co,vertex.normal)):
                    a.append([v.x,v.z,-v.y])
                arrays[2].append((uv.x,1-uv.y))
                w=sorted([(weight,joint_names.index(name)) for name,weight in W[i].items()],reverse=True)
                assert len(w)<=4 and all(v>=0 for v,id in w)
                w=w+[(0,0)]*(4-len(w))
                arrays[3].append([k for v,k in w])
                arrays[4].append([v for v,k in w])
            arrays[5].append(table[key])
    material=g['materials'][0]
    material['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    material.pop('doubleSided',None)
    prim=g['meshes'][0]['primitives'][0]
    prim['attributes'].pop('COLOR_0')
    prim['attributes']['TEXCOORD_0']=2
    chunks=[view(g,b,i)for i in range(len(g['bufferViews']))]
    for i,(a,d) in enumerate(zip(arrays,('<f4','<f4','<f4','u1','<f4','<u2'))):
        ar=np.array(a,dtype=d)
        chunks[i]=ar.tobytes()
        acc=g['accessors'][i]
        acc['count']=len(a)
        if i==0:acc.update(min=ar.min(0).tolist(),max=ar.max(0).tolist())
        if i==2:acc['type']='VEC2'
    g['images']=[dict(name='Market day',bufferView=len(chunks),mimeType='image/jpeg')]
    g['textures']=[dict(source=0,sampler=0)]
    g['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)]
    chunks.append(Path('tmp/honey.jpg').read_bytes())
    g['bufferViews'].append(dict(buffer=0))
    buf=bytearray()
    for chunk,v in zip(chunks,g['bufferViews']):
        v.update(byteLength=len(chunk),byteOffset=len(buf))
        buf.extend(chunk);buf.extend(bytes(-len(buf)%4))
    g['buffers']=[dict(byteLength=len(buf))]
    g['asset']={'version':'2.0','generator':'Blender 5.1 | Market kit'}
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    Path(GLB).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(buf),len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

def audit_files():
    g,b=read(GLB);r,t=read(SRC)
    assert g['nodes']==r['nodes'] and g['skins']==r['skins']
    assert g['animations']==r['animations']
    assert g['accessors'][6:]==r['accessors'][6:]
    for i in range(6,len(g['accessors'])):assert (data(g,b,i)==data(r,t,i)).all()
    def table(a,b):
        result={}
        for clip in a['animations']:
            times=np.unique(np.concatenate([data(a,b,s['input'])[:,0]for s in clip['samplers']]))
            result[clip['name']]=(times.min(),times.max(),times.max()-times.min(),len(times))
        return result
    one,two=table(r,t),table(g,b)
    assert one==two
    print('Clips',two)
    for key in ('materials','meshes'):assert [i['name']for i in r[key]]==[i['name'] for i in g[key]]
    assert joints(r)==joints(g)
    m=g['meshes'][0]['primitives'][0]
    a={k:data(g,b,i)for k,i in m['attributes'].items()}
    assert set(a)=={'POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0'}
    assert np.allclose(np.linalg.norm(a['NORMAL'],axis=1),1,atol=1e-5)
    assert np.allclose(a['WEIGHTS_0'].sum(1),1)
    assert a['TEXCOORD_0'].max()<=1 and a['TEXCOORD_0'].min()>=0
    image=view(g,b,g['images'][0]['bufferView'])
    assert image[:2]==b'\xff\xd8' and len(g['images'])==1
    start=max(image.find(b'\xff\xc0'),image.find(b'\xff\xc2'))
    height,width=struct.unpack('>HH',image[start+5:start+9])
    assert height==width==1024
    xyz=a['POSITION']
    reference=data(r,t,0)
    h=np.ptp(xyz[:,1])
    assert abs(np.ptp(reference[:,1])-h)<.000001 and min(xyz[:,1])==0
    # weld only the texture splits and check for a closed orientable manifold
    p,ix,back=np.unique(xyz,axis=0,return_index=True,return_inverse=True)
    back=back.ravel()
    for key in ['WEIGHTS_0','JOINTS_0']:assert np.all(a[key][ix][back]==a[key])
    f=back[data(g,b,m['indices']).ravel()].reshape(-1,3)
    assert len(f)<=3800
    e=Counter((i,j) for i,j,k in f for i,j in ((i,j),(j,k),(k,i)))
    assert all(e[j,i]==e[i,j]==1 for i,j in e)
    pt=p[f]
    assert np.einsum('ij,ij->',np.cross(pt[:,0],pt[:,1]),pt[:,2])>0
    components=list(range(len(p)))
    def find(i):
        while i!=components[i]:i=components[i]
        return i
    for i,j in e:components[find(i)]=find(j)
    shells=len(set(find(i)for i in components))
    print('Geometry',h,len(f),shells,len(xyz),len(p))
    assert shells==1 and len(p)-len(e)//2+len(f)==2
    text=f"""# Greens 1

{len(f):,} triangles · {shells} closed shell · {len(p):,} welded vertices · {h:.6f} m tall  
One embedded {width} × {height} JPEG in the base colour of `wax`. UV charts use 86% of the image, with 12 px gaps. Up to four joint influences per vertex.

I gave the apron a centre vent for running and kicking. The shoulder still narrows at the highest point of the cheer, and the wide brim hides her eyes from steep overhead angles.

## File comparison

Read back `{SRC}` and `{GLB}`. Both have one mesh named `body` and one material named `wax`. The {len(joints(g))} joint names, hierarchy, rest transforms and inverse bind matrices match.

{', '.join('&#96;'+n+'&#96;' for n in joints(g))}

All {len(one)} action names and durations match. Original time offsets, STEP interpolation and all sampled channels are identical. Durations below run from the first to last key in seconds.

| Action | Reference | Export | Key times |
| --- | ---: | ---: | ---: |
"""
    for k,v in one.items():text+=f'| {k} | {v[2]:.6f} | {two[k][2]:.6f} | {v[3]} |\n'
    Path('out/notes.md').write_text(text.replace('&#96;',chr(96)))
