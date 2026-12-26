"""Export Blender's rest meshes and skin. Sample the IK control rig in the
actual exported joint spaces, including the scene's Z to Y conversion."""
import bpy,os,struct,json
from mathutils import Matrix,Quaternion,Vector
from motion import *
from functools import lru_cache
axis=np.array([[1,0,0],[0,0,1],[0,-1,0.]])
def read(file):
    d=open(file,'rb').read()
    n=struct.unpack_from('<I',d,12)[0]
    return json.loads(d[20:20+n]),bytearray(d[n+28:])
def pack(g,buf,file):
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode('utf8')
    s+=b' '*(-len(s)%4)
    buf+=b'\x00'*(-len(buf)%4)
    with open(file,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\x00')+buf)
def arr(g,buf,idx):
    a=g['accessors'][idx];v=g['bufferViews'][a['bufferView']]
    dt={5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']]
    k={'VEC3':3,'VEC4':4,'VEC2':2,'MAT4':16,'SCALAR':1}[a['type']]
    return np.frombuffer(buf,dtype=dt,count=a['count']*k,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k).copy()
def qr(v):
    x,y,z,w=v
    return Quaternion((w,x,y,z))
def qv(q):return [q.x,q.y,q.z,q.w]
def basis(g):
    nodes=g['nodes'];pa={child:i for i,a in enumerate(nodes) for child in a.get('children',[])}
    @lru_cache(None)
    def world(i):
        a=nodes[i]
        r=np.array(qr(a.get('rotation',(0,0,0,1))).to_matrix())
        v=np.array(a.get('translation',(0,0,0)))
        if i not in pa:return v,r
        p,P=world(pa[i])
        return p+P@v,P@r
    return {a['name']:world(i) for i,a in enumerate(nodes) if 'mesh' not in a}
def motion(g,buf):
    bind=basis(g)
    ids={a['name']:i for i,a in enumerate(g['nodes']) if 'mesh' not in a}
    for n,(_,p,_) in bones.items():
        assert np.linalg.norm(bind[n][0]-axis@p)<1e-5,(n,p,bind[n][0])
    g['animations']=[]
    def access(data,typ):
        vals=np.array(data,'<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=vals.nbytes))
        buf.extend(vals.tobytes())
        a=dict(bufferView=len(g['bufferViews'])-1,type=typ,count=len(vals),componentType=5126)
        if typ=='SCALAR':a.update(min=[float(vals.min())],max=[float(vals.max())])
        g['accessors'].append(a)
        return len(g['accessors'])-1
    for n in [6,5,4,3]:
        for name,length,step in [('idle',72,1),('walk',24,.25)]:
            times=np.unique(np.r_[np.arange(0,length,step),.0625,length-.0625,length])
            poses=[pose(n,name,t) for t in times]
            anim=dict(name=f'{n}-{name}',channels=[],samplers=[])
            g['animations'].append(anim)
            source=access(times/30,'SCALAR')
            def channel(j,path,values):
                anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[j],path=path)))
                anim['samplers'].append(dict(input=source,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
            for j,(p,a,b) in bones.items():
                B=axis.T@bind[j][1]
                prev=None;locations=[];quats=[]
                for f in poses:
                    if p:
                        A=bind[p][1].T@axis@f[p][1].T
                        loc=A@(f[j][0]-f[p][0])
                        q=Matrix(A@f[j][1]@B).to_quaternion()
                    else:
                        loc=bind[j][0];q=Matrix(bind[j][1]).to_quaternion()
                    if prev is not None and prev.dot(q)<0:q.negate()
                    prev=q
                    locations.append(loc);quats.append(q)
                quats[-1]=quats[0].copy();locations[-1]=locations[0].copy()
                tangent=quats[0].rotation_difference(quats[1]).slerp(quats[-2].rotation_difference(quats[0]),.5)
                quats[1]=quats[0]@tangent;quats[-2]=quats[0]@tangent.inverted()
                delta=.5*(locations[1]-locations[-2])
                locations[1]=locations[0]+delta;locations[-2]=locations[0]-delta
                channel(j,'rotation',[qv(q) for q in quats])
                if j=='hips' or j.startswith(('fore','knot','shin','foot')):
                    channel(j,'translation',locations)
def export(name,objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:o.select_set(True)
    path='out/'+name+'.glb'
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(path),export_format='GLB',export_animations=False,export_yup=True,use_selection=True,export_image_format='JPEG',export_jpeg_quality=99,export_skins=True,export_attributes=False,export_normals=True,export_texcoords=True,export_all_influences=False,export_rest_position_armature=True)
    g,buf=read(path)
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    assert len(g['materials'])==1
    if name=='sw-kin':motion(g,buf)
    pack(g,buf,path)
    print(name,[m['name'] for m in g['meshes']])
