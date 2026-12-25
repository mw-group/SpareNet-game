"""Re-evaluate the exact exported accessors, including bind matrices and weights."""
import struct,json, numpy as np
def read(path):
    b=open(path,'rb').read()
    L=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+L]),memoryview(b)[28+L:]
def transform(q,t):
    x,y,z,w=q
    a=np.eye(4)
    a[:3,:3]=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]
    a[:3,3]=t
    return a
class File:
    def __init__(self,path='out/sw-tethered.glb'):
        self.g,self.buf=read(path);g=self.g
        skin=g['skins'][0];self.nodes=g['nodes'];self.joints=skin['joints']
        self.parent={c:p for p,node in enumerate(self.nodes) for c in node.get('children',())}
        self.names={self.nodes[j]['name']:j for j in self.joints}
        self.inverse=self.a(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        self.meshes=[];self.clips={}
        for m in g['meshes']:
            p=m['primitives'][0];a=p['attributes']
            assert set(a)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
            P=self.a(a['POSITION']);N=self.a(a['NORMAL']);weights=self.a(a['WEIGHTS_0']);joints=self.a(a['JOINTS_0'])
            assert np.max(abs(np.linalg.norm(N,axis=1)-1))<1e-5
            assert np.max(abs(weights.sum(1)-1))<1e-6
            F=self.a(p['indices']).reshape(-1,3)
            W=np.zeros((len(P),len(self.joints)))
            np.add.at(W,(np.arange(len(P))[:,None],joints),weights)
            pts,I,lookup=np.unique(P,axis=0,return_index=True,return_inverse=True)
            print(m['name'],len(F),'triangles',len(pts),'positions. Max influences',np.sum(W>0,axis=1).max())
            assert np.max(abs(W[I][lookup]-W))<1e-5
            self.meshes.append((np.c_[pts,np.ones(len(pts))],W[I],lookup[F]))
        for clip in g['animations']:
            anim={}
            for ch in clip['channels']:
                sm=clip['samplers'][ch['sampler']];target=ch['target']
                assert sm['interpolation']=='LINEAR'
                time=self.a(sm['input']).ravel()
                values=self.a(sm['output'])
                assert target['node'] in self.joints
                anim[target['node'],target['path']]=values
                assert abs(values[0]-values[-1]).max()<1e-5
                assert abs(values[1]-values[0]-values[-1]+values[-2]).max()<.0001
            assert set(t for t,k in anim)==set(self.joints)
            assert np.ptp(anim[self.names['root'],'rotation'],axis=0).max()==0
            self.clips[clip['name']]=time,anim
    def a(self,i):
        a=self.g['accessors'][i];v=self.g['bufferViews'][a['bufferView']]
        n={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1,'MAT4':16}[a['type']]
        return np.frombuffer(self.buf,offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*n,dtype={5126:'f',5125:'I',5123:'H',5121:'B'}[a['componentType']]).reshape(-1,n)
    def pose(self,name=None,index=None):
        anim={} if name is None else self.clips[name][1]
        world={}
        for i in self.joints:
            node=self.nodes[i]
            def channel(path,default):
                if (i,path) in anim:return anim[i,path][index].astype(float)
                return np.array(node.get(path,default),float)
            world[i]=world.get(self.parent[i],np.eye(4))@transform(channel('rotation',[0,0,0,1]),channel('translation',[0,0,0]))
        palette=np.array([world[i] for i in self.joints])@self.inverse
        pp=[]
        for P,W,F in self.meshes:
            V=np.einsum('ijk,ik->ij',(W@palette.reshape(len(palette),16)).reshape(-1,4,4),P)
            pp.append(V[:,[0,2,1]])
        return pp,{n:world[i][[0,2,1],3] for n,i in self.names.items()}
def report():
    f=File()
    print(f.g['images'],f.g['materials'])
    for name,(times,anim) in f.clips.items():
        lens=[];floor=[]
        for i in range(len(times)):
            (a,b),d=f.pose(name,i)
            pts=[d['cord'+str(k)] for k in range(1,6)]+[d['stone']+[0,0,.246]]
            lens.append(np.linalg.norm(np.diff(pts,axis=0),axis=1).sum())
            floor.append(b[:,2].min())
        print(name,'duration',times[-1],'floor',min(floor),max(floor),'length',min(lens),max(lens))
if __name__=='__main__':report()
def uv_distance():
    f=File();border=[];offset=0;area=0
    for m in f.g['meshes']:
        pr=m['primitives'][0];uv=f.a(pr['attributes']['TEXCOORD_0']).astype(float)*1024
        tri=f.a(pr['indices']).reshape(-1,3).astype(int)
        parent=list(range(len(uv)))
        def root(i):
            while parent[i]!=i:i=parent[i]
            return i
        edges=set()
        for face in tri:
            for a,b in zip(face,np.roll(face,-1)):
                parent[root(a)]=root(b)
                if (b,a) in edges:edges.remove((b,a))
                else:edges.add((a,b))
        for a,b in edges:border.append((offset+root(a),uv[a],uv[b]))
        offset+=len(uv)
        p,q,r=uv[tri].transpose(1,0,2)
        area+=abs(np.linalg.det(np.stack([q-p,r-p],1))).sum()/2
    island=np.array([j for j,p,q in border]);a=np.array([p for j,p,q in border]);b=np.array([q for j,p,q in border]);d=b-a
    gap=100.
    for i in range(0,len(a),64):
        w=a[i:i+64,None]-a[None]
        t=np.clip((w*d).sum(2)/(d*d).sum(1),0,1)
        z=np.linalg.norm(w-d*t[:,:,None],axis=2)
        gap=min(gap,z[island[i:i+64,None]!=island[None]].min())
    print('islands',len(set(island)),'area',area/1024**2,'clearance',gap)
