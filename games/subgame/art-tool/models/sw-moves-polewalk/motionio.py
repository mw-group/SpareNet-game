"""GLB sampling for control rig, unlit dailies and final checks. Metres, right/forward/up."""
import sys, os, struct, json, io
sys.path.insert(0,os.path.abspath('refs'))
from rig import *
from math import pi
C=np.array([[-1.,0,0],[0,0,1],[0,1,0]])
out_path='out/sw-moves-polewalk.glb'
cloth=[
 ('cape1','chest',(0,-.13,1.42),(0,-.16,1.05)),
 ('cape2','cape1',(0,-.16,1.05),(0,-.18,.62)),
 ('skirtF','hips',(0,.11,.98),(0,.13,.55)),
 ('skirtB','hips',(0,-.12,.98),(0,-.15,.55))]
for n,p,a,b in cloth:bone(n,p,v(*a),v(*b))
def read(fn):
    raw=open(fn,'rb').read()
    end=20+struct.unpack_from('<I',raw,12)[0]
    return json.loads(raw[20:end]),raw[end+8:]
def orient(q):
    x,y,z,w=unit(np.asarray(q))
    return I+2*np.array([[-y*y-z*z,x*y-z*w,x*z+y*w],[x*y+z*w,-x*x-z*z,y*z-x*w],[x*z-y*w,y*z+x*w,-x*x-y*y]])
def slerp(a,b,t):
    d=a@b
    if d<0:b=-b;d=-d
    if d>.99999:return unit(mix(a,b,t))
    u=acos(d)
    return (a*sin((1-t)*u)+b*sin(t*u))/sin(u)
def direction(f,n='gripR'):return f.rot(n)@rest[n][1][:,0]
def tip(f):return f.pos('gripR')+1.7*direction(f)
def butt(f):return f.pos('gripR')-.6*direction(f)
def angles(r):
    return np.round([degrees(atan2(r[0,1],r[1,1])),degrees(atan2(-r[2,1],norm(r[:2,1]))),degrees(atan2(-r[2,0],r[2,2]))],2)
def bend(f,joint,distal):
    a=f.rot(joint)@rest[joint][1]
    b=direction(f,distal)
    return degrees(atan2(-a[:,1]@b,a[:,0]@b))
class File:
    def arr(self,i):
        a=self.g['accessors'][i];b=self.g['bufferViews'][a['bufferView']]
        return np.frombuffer(self.bin,offset=b.get('byteOffset',0)+a.get('byteOffset',0),dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],count=a['count']*{'SCALAR':1,'VEC3':3,'VEC4':4,'VEC2':2,'MAT4':16}[a['type']]).reshape(a['count'],-1).astype(float)
    def image(self,i):
        a=self.g['bufferViews'][self.g['images'][i]['bufferView']]
        return self.bin[a['byteOffset']:a['byteOffset']+a['byteLength']]
    def __init__(self,fn):
        self.g,self.bin=read(fn)
        g=self.g
        self.nodes=g['nodes'];self.ids={n['name']:i for i,n in enumerate(self.nodes)}
        self.clips={}
        for a in g.get('animations',[]):
            d={}
            for ch in a['channels']:
                s=a['samplers'][ch['sampler']];dest=ch['target']
                d[self.nodes[dest['node']]['name'],dest['path']]=self.arr(s['output'])
            ts=self.arr(s['input']).ravel()
            self.clips[a['name']]=(np.round(ts*30,4),d)
        if not g.get('skins'):return
        skin=g['skins'][0];self.joints=skin['joints']
        self.names=[self.nodes[j]['name'] for j in self.joints]
        self.bind=dict(zip(self.names,self.arr(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)))
        self.meshes=[]
        for m in g['meshes']:
            p=m['primitives'][0];attrs=p['attributes']
            P=self.arr(attrs['POSITION'])[:,[0,2,1]]*[-1,1,1]
            assert np.isfinite(P).all()
            J=self.arr(attrs['JOINTS_0']).astype(int)
            W=self.arr(attrs['WEIGHTS_0'])
            F=self.arr(p['indices']).astype(np.int32).reshape(-1,3)
            U=self.arr(attrs['TEXCOORD_0'])
            im=g['textures'][g['materials'][p['material']]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
            self.meshes.append(dict(P=P,J=J,W=W,U=U,F=F,im=im))
        self.local={n:(self.nodes[i].get('rotation',[0,0,0,1]),self.nodes[i].get('translation',[0,0,0])) for i,n in zip(self.joints,self.names)}
        self.basis={n:C@self.bind[n][:3,:3].T for n in self.names}
    def sample(self,name,t):
        ts,data=self.clips[name]
        j=max(0,min(len(ts)-2,int(ts.searchsorted(t)-1)))
        q=(t-ts[j])/(ts[j+1]-ts[j])
        if abs(q-1)<1e-7 or abs(q)<1e-7:
            return {k:a[j+int(q>.5)] for k,a in data.items()}
        return {k:(slerp if k[1]=='rotation' else mix)(a[j],a[j+1],q) for k,a in data.items()}
    def pose(self,name,t=0):
        data=self.sample(name,t) if name else {}
        f=Frame()
        for n,(par,_,_) in bones.items():
            if n not in self.local: continue
            q,p=self.local[n]
            r=orient(data.get((n,'rotation'),q))
            p=data.get((n,'translation'),p)
            parent=C if not par else f.rot(par)@self.basis[par]
            f.d[n]=((O if not par else f.pos(par))+parent@p,parent@r@self.basis[n].T)
        return f
    def points(self,f):
        pal=np.array([np.column_stack((f.rot(n),f.pos(n)+f.rot(n)@self.basis[n]@self.bind[n][:3,3])) if n in f.d else np.zeros((3,4)) for n in self.names])
        return [np.einsum('vk,vkij,vj->vi',m['W'],pal[m['J']],np.column_stack((m['P'],np.ones(len(m['P']))))) for m in self.meshes]
