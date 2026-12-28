import json,struct,numpy as np
from pathlib import Path
names='arch gate arrow-l arrow-r stamp star sticky windup axle parcel flyer crane lens pan pan2 pan3'.split()
limits=dict(zip(names,[1520,1680,180,180,160,220,280,460,710,240,150,150,410,320,320,320]))
def data(path):
    b=Path(path).read_bytes()
    l=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+l]),b[28+l:]
def attr(g,b,i):
    a=g['accessors'][i]
    v=g['bufferViews'][a['bufferView']]
    dt=np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
    arr=np.frombuffer(b,dt,offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*{'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]).reshape(a['count'],-1)
    return arr/np.iinfo(dt).max if a.get('normalized') else arr
def read(path):
    g,b=data(path)
    d={}
    for node in g['nodes']:
        p=g['meshes'][node['mesh']]['primitives'][0]
        a=p['attributes']
        d[node['name']]=attr(g,b,a['POSITION']),attr(g,b,p['indices']).reshape(-1,3),attr(g,b,a.get('COLOR_0',a.get('TEXCOORD_0')))
    return d
def to_bl(v):return v[:,[0,2,1]]*[1,-1,1]
if __name__=='__main__':
    for n in names:
        for obj,(v,f,c) in read('refs/'+n+'.glb').items():
            print(n,obj)
            col=np.rint(255*np.where(c>.0031308,1.055*c**(1/2.4)-.055,c*12.92)).astype(int)
            cl,k=np.unique(col,axis=0,return_counts=True)
            for i in np.argsort(-k)[:15]:
                sub=v[np.all(col==cl[i],1)]
                print('%02x%02x%02x'%tuple(cl[i]),len(sub),sub.min(axis=0).round(2),sub.max(axis=0).round(2))
def export(name,meshes):
    jpeg=Path('tmp/atlas.jpg').read_bytes()
    g=dict(asset=dict(generator='Blotter | Blender 5.1',version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(meshes))))],nodes=[],meshes=[],materials=[],textures=[dict(source=0)],images=[dict(bufferView=0,mimeType='image/jpeg',name='Blotter')],extensionsUsed=['KHR_materials_unlit'],accessors=[],bufferViews=[])
    binary=bytearray()
    def view(raw):
        i=len(g['bufferViews'])
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(binary),byteLength=len(raw)))
        binary.extend(raw)
        binary.extend(b'\0'*(-len(binary)%4))
        return i
    view(jpeg)
    def accessor(a,d,fmt=5126,box=False):
        a=np.asarray(a,dtype='<f4' if fmt==5126 else '<u2')
        idx=len(g['accessors'])
        item=dict(bufferView=view(a.tobytes()),componentType=fmt,type=d,count=len(a))
        if box:item.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        g['accessors'].append(item)
        return idx
    for i,(n,m) in enumerate(meshes.items()):
        cache={};v=[];uv=[];no=[];f=[]
        def yUp(p):return (p[0],p[2],-p[1])
        for l in m.loops:
            t=m.uv_layers[0].data[l.index].uv
            k=(l.vertex_index,t[0],1-t[1])
            if k not in cache:
                cache[k]=len(v)
                p=m.vertices[l.vertex_index]
                v.append(yUp(p.co));no.append(yUp(p.normal));uv.append(k[1:])
            f.append(cache[k])
        g['nodes'].append(dict(name=n,mesh=i))
        g['meshes'].append(dict(name=n,primitives=[dict(attributes=dict(POSITION=accessor(v,'VEC3',box=True),NORMAL=accessor(no,'VEC3'),TEXCOORD_0=accessor(uv,'VEC2')),indices=accessor(f,'SCALAR',5123),material=i)]))
        g['materials'].append(dict(name='lit_shine' if n=='hard-light' else 'solid',extensions=dict(KHR_materials_unlit={}),pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1)))
    g['buffers']=[dict(byteLength=len(binary))]
    s=json.dumps(g,separators=(',',':')).encode()
    s+=b' '*(-len(s)%4)
    Path('out/'+name+'.glb').write_bytes(struct.pack('<4s4I',b'glTF',2,len(s)+len(binary)+28,len(s),0x4e4f534a)+s+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
