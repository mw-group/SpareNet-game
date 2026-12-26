"""Read skin, texture and linear tracks as stored, including original seam splits."""
import bpy
from pathlib import Path
from types import SimpleNamespace
from mathutils import Quaternion
from publish import read
from rig import *
SOURCE='refs/sw-hookarm.glb'
OUT='out/sw-side-hookarm.glb'
B=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)  # Blender -> glTF
def quat(q):
    return Quaternion((q[3],*q[:3]))
def welded(m):
    _,inv=np.unique(m.V,axis=0,return_inverse=True)
    return inv.ravel()[m.faces]
def shells(m):
    f=welded(m)
    group=list(range(f.max()+1))
    def find(i):
        while group[i]!=i:
            i=group[i]
        return i
    for a,b,c in f:
        group[find(b)]=find(a)
        group[find(c)]=find(a)
    return len({find(i) for i in group})
class File:
    def __init__(self,path):
        g,self.buf=read(path)
        self.g=g
        self.ids={nd['name']:i for i,nd in enumerate(g['nodes'])}
        sk=g['skins'][0]
        order=[g['nodes'][j]['name'] for j in sk['joints']]
        assert set(order)==set(bones)
        self.joints=[self.ids[n] for n in bones]
        ids=[order.index(n) for n in bones]
        self.ib=self.data(sk['inverseBindMatrices'])[ids].reshape(-1,4,4).transpose(0,2,1)
        self.jpeg=self.view(g['images'][0]['bufferView'])
        self.meshes=[]
        for m in g['meshes']:
            p,=m['primitives']
            a={k:self.data(i) for k,i in p['attributes'].items()}
            vert=a['POSITION'].astype(float)@B*1000
            weights=(a['WEIGHTS_0'][:,:,None]*(a['JOINTS_0'][:,:,None]==np.array(ids))).sum(1)
            faces=self.data(p['indices']).reshape(-1,3).astype(int)
            uv=a['TEXCOORD_0'].copy()
            uv[:,1]=1-uv[:,1]
            self.meshes.append(SimpleNamespace(name=m['name'],V=vert,faces=faces,weights=weights,uv=uv))
        self.tracks={}
        for anim in g['animations']:
            tr={}
            for ch in anim['channels']:
                target=ch['target']
                sampler=anim['samplers'][ch['sampler']]
                assert sampler['interpolation']=='LINEAR'
                tr[g['nodes'][target['node']]['name'],target['path']]=(self.data(sampler['input']).ravel().astype(float),self.data(sampler['output']).astype(float))
            self.tracks[anim['name']]=tr
    def view(self,i):
        b=self.g['bufferViews'][i]
        at=b.get('byteOffset',0)
        return self.buf[at:at+b['byteLength']]
    def data(self,i):
        a=self.g['accessors'][i]
        return np.frombuffer(self.view(a['bufferView']),dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
    def studio(self):
        path=Path('tmp/accepted.jpg').resolve()
        path.write_bytes(self.jpeg)
        im=bpy.data.images.load(str(path))
        objects=[]
        for m in self.meshes:
            mesh=bpy.data.meshes.new(m.name)
            mesh.from_pydata(m.V*.001,[],m.faces.tolist())
            mesh.uv_layers.new().data.foreach_set('uv',m.uv[m.faces].ravel())
            mesh.update()
            ob=bpy.data.objects.new(m.name,mesh)
            bpy.context.collection.objects.link(ob)
            objects.append(ob)
        return self.meshes,objects,im
    def sample(self,name,t,mix=None):
        """glTF LINEAR playback in double precision. Reconstruct matrices for skinning."""
        tr=self.tracks[name] if name else {}
        def interpolate(path,a,b,f):
            if f==0:return a
            if f==1:return b
            if path=='rotation':
                a,b=unit(a),unit(b)
                dot=a@b
                if dot<0:b=-b
                if abs(dot)<.999999:
                    theta=np.arccos(abs(dot))
                    return (sin((1-f)*theta)*a+sin(f*theta)*b)/sin(theta)
            return lerp(a,b,f)
        def track(tr,n,path,time,default):
            if (n,path) not in tr:
                return np.array(self.g['nodes'][self.ids[n]].get(path,default))
            times,values=tr[n,path]
            i=min(len(times)-1,max(1,np.searchsorted(times,time)))
            f=(time-times[i-1])/(times[i]-times[i-1])
            return interpolate(path,values[i-1],values[i],f)
        def get(n,path,default):
            b=track(tr,n,path,t,default)
            if mix is None:return b
            other,time,f=mix
            return interpolate(path,track(other,n,path,time,default),b,f)
        frame=Pose()
        world={}
        for i,(n,(parent,_,_)) in enumerate(bones.items()):
            mat=np.eye(4)
            x,y,z,w=unit(get(n,'rotation',[0,0,0,1]))
            mat[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],
                                 [2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],
                                 [2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])*get(n,'scale',[1,1,1])
            mat[:3,3]=get(n,'translation',[0,0,0])
            world[n]=world[parent]@mat if parent else mat
            skin=world[n]@self.ib[i]
            frame.p[n]=B.T@world[n][:3,3]*1000
            frame.r[n]=B.T@skin[:3,:3]@B
        palette=np.stack(list(world.values()))@self.ib
        palette[:,:3,:3]=B.T@palette[:,:3,:3]@B
        palette[:,:3,3]=palette[:,:3,3]@B*1000
        def deform(m):
            skin=(m.weights@palette[:,:3,:].reshape(len(bones),12)).reshape(-1,3,4)
            return np.einsum('bij,bj->bi',skin,np.column_stack([m.V,np.ones(len(m.V))]))
        frame.deform=deform
        return frame
