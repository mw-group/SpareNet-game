"""Lossless skeleton passthrough and 24 Hz sampling for Blender mesh data.
Keep the source key values and the source inverse binds verbatim, to avoid
bone-axis reconstruction and motion name changes during the round trip."""
import numpy as np,struct,json,copy
from pathlib import Path
source='refs/cook0.glb'
target='out/lh-supper.glb'
def read(path):
    d=Path(path).read_bytes()
    n=struct.unpack_from('<I',d,12)[0]
    return json.loads(d[20:20+n]),d[n+28:]
def array(g,b,i):
    a=g['accessors'][i]
    view=g['bufferViews'][a['bufferView']]
    start=view.get('byteOffset',0)+a.get('byteOffset',0)
    dim={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
    return np.frombuffer(b,dtype={5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']],count=a['count']*dim,offset=start).reshape(-1,dim)
def write(mesh):
    data=mesh.data
    ref,src=read(source)
    g=copy.deepcopy(ref)
    g['asset']={'version':'2.0','generator':'Blender 5.1 / Galley'}
    g['bufferViews']=[];g['accessors']=[]
    blob=bytearray()
    def block(binary):
        g['bufferViews'].append({'buffer':0,'byteOffset':len(blob),'byteLength':len(binary)})
        blob.extend(binary)
        blob.extend(b'\x00'*(-len(blob)%4))
        return len(g['bufferViews'])-1
    def put(a,dtype='<f4',bounds=False):
        a=np.asarray(a,dtype=dtype)
        k={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4',16:'MAT4'}[a.shape[1] if a.ndim==2 else 1]
        view={'bufferView':block(a.tobytes()),'componentType':{'<f4':5126,'<u2':5123,'u1':5121}[dtype],'count':len(a),'type':k}
        if bounds:
            view['min']=a.min(axis=0).reshape(-1).tolist()
            view['max']=a.max(axis=0).reshape(-1).tolist()
        g['accessors'].append(view)
        return len(g['accessors'])-1
    skin=g['skins'][0]
    names=[g['nodes'][i]['name'] for i in skin['joints']]
    skin['inverseBindMatrices']=put(array(ref,src,skin['inverseBindMatrices']))
    pos=[];norm=[];uv=[];joint=[];weight=[];idx=[]
    def rotate(p):return p.x,p.z,-p.y
    shared={}
    for tri in data.loop_triangles:
        for lid in tri.loops:
            u,v=data.uv_layers.active.data[lid].uv
            i=data.loops[lid].vertex_index
            key=(i,u,v)
            if key not in shared:
                shared[key]=len(pos)
                vt=data.vertices[i]
                pos.append(rotate(vt.co));norm.append(rotate(vt.normal));uv.append((u,1-v))
                weights=sorted([(gr.weight,names.index(mesh.vertex_groups[gr.group].name)) for gr in vt.groups],reverse=True)
                assert 1<=len(weights)<=4
                w,j=zip(*(weights+[(0,0)]*(4-len(weights))))
                weight.append(np.array(w)/sum(w));joint.append(j)
            idx.append(shared[key])
    prim={'attributes':{'POSITION':put(pos,bounds=True),'NORMAL':put(norm),'TEXCOORD_0':put(uv),'JOINTS_0':put(joint,'u1'),'WEIGHTS_0':put(weight)},'indices':put(idx,'<u2'),'material':0}
    g['meshes']=[{'name':mesh.name,'primitives':[prim]}]
    g['images']=[{'name':'Galley','mimeType':'image/jpeg','bufferView':block(Path('tmp/wax.jpg').read_bytes())}]
    g['textures']=[{'source':0}]
    g['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    g['materials'][0]['doubleSided']=False
    for a in g['animations']:
        times=max([array(ref,src,k['input']) for k in a['samplers']],key=len).ravel()
        frames=np.linspace(times[0],times[-1],1+round((times[-1]-times[0])*24),dtype='f')
        frames[::2]=times
        t=put(np.r_[np.float32(0),frames],bounds=True)
        for sm in a['samplers']:
            old=array(ref,src,sm['output'])
            if len(old)==1:
                new=np.repeat(old,len(frames),axis=0)
            else:
                new=np.empty((len(frames),old.shape[1]))
                new[::2]=old
                b,c=old[:-1].astype(float),old[1:].astype(float)
                if b.shape[1]==4:
                    c=np.where(np.sum(b*c,axis=1)[:,None]<0,-c,c)
                    # The normalized midpoint of a quaternion arc is the halfway SLERP sample.
                    new[1::2]=(b+c)/np.linalg.norm(b+c,axis=1)[:,None]
                else:new[1::2]=(b+c)/2
            sm.update(input=t,output=put(np.vstack((new[0],new))))
    g['buffers']=[{'byteLength':len(blob)}]
    j=json.dumps(g,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    Path(target).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(blob),len(j),b'JSON')+j+struct.pack('<I4s',len(blob),b'BIN\x00')+blob)
