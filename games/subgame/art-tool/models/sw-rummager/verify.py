"""GLB reader and animation checks independent of Blender."""
import numpy as np
import struct,json
from motion import bones,moves,lengths,Pose,hard_poses,seat_load
from form import *
B=np.array([[1.,0,0],[0,0,1],[0,-1,0]])
def matrix(q):
    x,y,z,w=q/np.linalg.norm(q)
    return np.array([[1-2*y*y-2*z*z,2*x*y-2*z*w,2*x*z+2*y*w],[2*x*y+2*z*w,1-2*x*x-2*z*z,2*y*z-2*x*w],[2*x*z-2*y*w,2*y*z+2*x*w,1-2*x*x-2*y*y]])
def interpolate(a,b,t,slerp):
    if not slerp:return mix(a,b,t)
    c=a@b
    if c<0:c=-c;b=-b
    if c>.9995:return mix(a,b,t)
    h=np.arccos(c)
    return (a*sin(h*(1-t))+b*sin(h*t))/sin(h)
class Player:
    def __init__(self):
        with open('out/sw-rummager.glb','rb') as fp:
            magic,version,size,l,h=struct.unpack('<4sIII4s',fp.read(20))
            g=json.loads(fp.read(l));l,t=struct.unpack('<I4s',fp.read(8))
            raw=fp.read(l)
        def get(j):
            a=g['accessors'][j];vv=g['bufferViews'][a['bufferView']]
            k={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
            n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
            return np.frombuffer(raw,k,count=n*a['count'],offset=vv.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n).astype(float)
        self.g=g;self.nodes=g['nodes']
        self.ids={n['name']:j for j,n in enumerate(self.nodes)}
        self.skin=g['skins'][0]
        self.inv=get(self.skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        self.anim={}
        for a in g['animations']:
            clips={}
            for c in a['channels']:
                sampler=a['samplers'][c['sampler']];assert sampler['interpolation']=='LINEAR'
                clips[(c['target']['node'],c['target']['path'])]=get(sampler['output'])
            kt=get(sampler['input']).ravel()*30
            self.anim[a['name']]=(kt,clips)
            print('keys',a['name'],kt[-1],len(kt),len(clips))
            assert abs(kt[-1]-lengths[a['name']])<1e-4 and np.all(np.diff(kt)>0)
            assert all((self.ids[n],'rotation') in clips for n in bones)
        self.faces=0;self.meshes={};self.shells={}
        for m in g['meshes']:
            assert len(m['primitives'])==1
            prim=m['primitives'][0]
            attrs=prim['attributes']
            assert set(attrs)=={'POSITION','TEXCOORD_0','NORMAL','WEIGHTS_0','JOINTS_0'}
            pp,uv,nn,ww,jj=[get(attrs[n]) for n in ('POSITION','TEXCOORD_0','NORMAL','WEIGHTS_0','JOINTS_0')]
            assert abs(ww.sum(1)-1).max()<1e-5 and np.isfinite(pp).all()
            assert uv.min()>=0 and uv.max()<=1 and abs(np.linalg.norm(nn,axis=1)-1).max()<.002
            ff=get(prim['indices']).astype(int).reshape(-1,3)
            self.faces+=len(ff)
            uni,rev=np.unique(pp,axis=0,return_inverse=True)
            ffw=rev.ravel()[ff];edges=Counter(tuple(sorted((a,b))) for tri in ffw for a,b in zip(tri,np.roll(tri,1)))
            assert set(edges.values())=={2},Counter(edges.values())
            shells=[];seen=set();adj=[[] for p in uni]
            for a,b in edges:adj[a].append(b);adj[b].append(a)
            for i in range(len(uni)):
                if i in seen:continue
                q=[i];seen.add(i)
                for j in q:
                    for k in adj[j]:
                        if k not in seen:q.append(k);seen.add(k)
                shells.append(len(q))
            self.shells[m['name']]=shells
            print(m['name'],len(ff),'faces',shells,'bounds',pp.min(0).round(4),pp.max(0).round(4),'weights',(ww>1e-6).sum(1).max())
            self.meshes[m['name']]=(pp@B,ww,jj.astype(int),ff,uv)
        v=g['bufferViews'][g['images'][0]['bufferView']]
        i=v.get('byteOffset',0);self.img=raw[i:i+v['byteLength']]
        assert self.img[:2]==b'\xff\xd8'
        print('total',self.faces,'JPEG bytes',len(self.img))
        assert self.faces<=1500 and set(self.anim)==set(lengths)
        assert set(self.meshes)=={'body','rags','lead','bundle'} and len(g['images'])==1
        assert len(g['skins'])==1 and len(self.skin['joints'])==20 and 'sw-rummager' in self.ids
    def pose(self,name,t):
        if name:
            kt,clips=self.anim[name]
            j=min(max(1,np.searchsorted(kt,t)),len(kt)-1);w=np.clip((t-kt[j-1])/(kt[j]-kt[j-1]),0,1)
        H={}
        for k,(parent,base,tail) in bones.items():
            i=self.ids[k];node=self.nodes[i]
            def get(target,default):
                if name and (i,target) in clips:
                    a=clips[i,target];return interpolate(a[j-1],a[j],w,target=='rotation')
                return np.array(node.get(target,default))
            M=np.eye(4);M[:3,:3]=matrix(get('rotation',[0,0,0,1]))*get('scale',[1,1,1]);M[:3,3]=get('translation',[0,0,0])
            H[k]=M if not parent else H[parent]@M
        f=Pose()
        for i,idx in enumerate(self.skin['joints']):
            k=self.nodes[idx]['name'];G=H[k]@self.inv[i]
            f.R[k]=B.T@G[:3,:3]@B
            f.H[k]=B.T@G[:3,3]+f.R[k]@bones[k][1]
        return f
    def test(self,skins=None):
        if skins is None:skins=supported()
        rest=self.pose(None,0)
        err=max(norm(rest.H[n]-a) for n,(p,a,b) in bones.items())
        print('bind residual',err)
        assert err<2e-5
        for name,T in lengths.items():
            maxerr=0;seam=0
            for t in np.arange(0,T,.5 if name=='rummage' else 1):
                p=self.pose(name,t);q=seat_load(moves[name](t),skins)
                maxerr=max(maxerr,max(norm(p.H[k]-q.H[k]) for k in bones))
            f,g=self.pose(name,0),self.pose(name,T)
            seam=max(norm(f.H[k]-g.H[k])+norm(f.R[k]-g.R[k]) for k in bones)
            print(name,'max key deviation mm',round(float(maxerr*1000),4),'wrap',seam)
            assert maxerr<.0001 and seam<.0001
        for k,offset in [('L',-2.32),('R',6.98)]:
            t=np.linspace(0,4.72,237)
            delta=[]
            for u in t:
                f=self.pose('walk',(u+offset)%18.6)
                P=f.H['foot'+k];R=f.R['foot'+k]
                target=np.array([.112 if k=='L' else -.112,-.222+3.5*u/30,.065])
                delta.append([P-target+(R-np.eye(3))@v(0,y,-.065) for y in [-.17,.045]])
            residual=np.linalg.norm(np.array(delta),axis=-1)
            print(k,'max contact error mm',round(float(1000*residual.max()),4))
            assert residual.max()<.015
if __name__=='__main__':Player().test()

def notes(play):
    rows=[]
    for k,when in [('body','Always'),('bundle','Until burst'),('rags','After burst'),('lead','With the stolen weight')]:
        rows.append(f'| {k} | {len(play.meshes[k][3]):,} | {len(play.shells[k])} | {when} |')
    with open('out/notes.md','w') as fp:
        fp.write(f'''# The Rummager

{play.faces:,} triangles in seven closed shells, counting every optional part. One embedded 512 × 512 JPEG, shared by all four meshes. The complete body is one connected surface.

| Mesh | Triangles | Shells | Show |
| --- | ---: | ---: | --- |
'''+'\n'.join(rows)+'''

The bundle shells are the sheet, knotted ends, chair leg and ladle. The loaded figure stands 1.15 m tall before adding lead. Scale `bundle2` uniformly about the contact point on the back.

The rig has 20 bones and up to three weights per vertex. Release on frame 39. The two steps take 18.6 frames at 30 fps to keep the cycle at 0.62 s.

The turned-out linings are painted into the coat. At 10 m the expression is hard to read, especially the parted lips. The smallest two fingers share a silhouette. The coat still pinches around the knees, and the sleeves and fingers can clip briefly in deep reaches.
''')
