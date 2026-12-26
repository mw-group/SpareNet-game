"""Lossless animation replacement and independent playback for the proof cameras."""
from rig import *
from publish import read, write
import bpy, os
from mathutils import Quaternion, Matrix
from collections import Counter
from mathutils.bvhtree import BVHTree
import struct
SOURCE='refs/sw-swallower.glb'
DEST='out/sw-side-swallower.glb'
C=np.array([X,Z,-Y])
def rotation(q):
    x,y,z,w=q
    return np.array(Quaternion((w,x,y,z)).normalized().to_matrix())
def quat(R):
    w,x,y,z=Matrix(R).to_quaternion()
    return np.array([x,y,z,w])/np.linalg.norm([x,y,z,w])

class File:
    def __init__(self,path=SOURCE):
        self.g,self.buf=g,b=read(path)
        self.nodes=g['nodes']
        self.ids={node['name']:i for i,node in enumerate(self.nodes)}
        skin=g['skins'][0]
        self.joints=skin['joints']
        self.index=[self.joints.index(self.ids[n]) for n in bones]
        self.ib=self.acc(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)[self.index]
        self.bind=np.linalg.inv(self.ib)
        self.anim={a['name']:a for a in g['animations']}
        self.tex=self.view(g['images'][0]['bufferView'])
        self.size=struct.unpack_from('>HH',self.tex,self.tex.index(b'\xff\xc0')+5)
    def view(self,i):
        b=self.g['bufferViews'][i]
        start=b.get('byteOffset',0)
        return self.buf[start:start+b['byteLength']]
    def acc(self,i):
        a=self.g['accessors'][i]
        d={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        return np.frombuffer(self.view(a['bufferView']),d,offset=a.get('byteOffset',0)).reshape(a['count'],-1).astype(float)
    def tracks(self,name):
        a=self.anim[name]
        vals={}
        for c in a['channels']:
            s=a['samplers'][c['sampler']]; t=c['target']
            assert s['interpolation']=='LINEAR'
            v=self.acc(s['output'])
            times=self.acc(s['input'])[:,0]
            assert np.max(abs(times-np.arange(len(v))/30))<1e-6
            vals[self.nodes[t['node']]['name'],t['path']]=v
        return vals
    def play(self,tracks,t):
        i=int(t);h=t-i
        pose=Pose()
        globalm={}
        for j,(n,(parent,*_)) in enumerate(bones.items()):
            node=self.nodes[self.ids[n]]
            def fetch(path,default):
                q=tracks.get((n,path))
                if q is None:return node.get(path,default)
                if not h:return q[i]
                if path=='rotation':
                    a=acos(min(1.,float(q[i]@q[i+1])))
                    if a>.001:return (sin(a*(1-h))*q[i]+sin(a*h)*q[i+1])/sin(a)
                return lerp(q[i],q[i+1],h)
            m=np.eye(4)
            m[:3,:3]=rotation(fetch('rotation',(0,0,0,1)))*fetch('scale',(1,1,1))
            m[:3,3]=fetch('translation',O)
            globalm[n]=m if not parent else globalm[parent]@m
            w=globalm[n]@self.ib[j]
            pose.pos[n]=C.T@globalm[n][:3,3]
            pose.scale[n]=np.linalg.norm(w[:3,0])
            pose.r[n]=C.T@w[:3,:3]@C/pose.scale[n]
        pose.skin=np.array([np.column_stack([C.T@w[:3,:3]@C,C.T@w[:3,3]]) for w in np.array(list(globalm.values()))@self.ib])
        return pose
    def bake(self,poses):
        g=self.g
        idle=self.tracks('idle')
        # Keep the complete static block. No re-encoding of vertex data or JPEG.
        cut=min(s['input'] for a in self.anim.values() for s in a['samplers'])
        first=g['accessors'][cut]['bufferView']
        buf=self.buf[:g['bufferViews'][first]['byteOffset']]
        g['accessors']=g['accessors'][:cut];g['bufferViews']=g['bufferViews'][:first]
        g['animations']=[]
        def store(a,kind):
            d=np.asarray(a,dtype='<f4')
            spec=dict(type=kind,bufferView=len(g['bufferViews']),componentType=5126,count=len(d))
            if kind=='SCALAR':spec.update(min=[float(d.min())],max=[float(d.max())])
            g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=d.nbytes))
            buf.extend(d.tobytes())
            g['accessors'].append(spec)
            return len(g['accessors'])-1
        for name,frames in poses.items():
            anim=dict(name=name,samplers=[],channels=[])
            g['animations'].append(anim)
            times=store(np.arange(len(frames))/30,'SCALAR')
            def channel(n,path,values):
                if name=='gulp-set' and (n,path) in idle:
                    # Bit-identical final sample from the approved action.
                    values[-1]=idle[n,path][0]
                anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=self.ids[n],path=path)))
                anim['samplers'].append(dict(input=times,output=store(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
            for j,(n,(p,a,_)) in enumerate(bones.items()):
                node=self.nodes[self.ids[n]]
                q0=np.array(node.get('rotation',(0,0,0,1)))
                axis=C.T@self.bind[j,:3,:3]
                if p is None:
                    channel(n,'rotation',[q0]*len(frames))
                    channel(n,'translation',[O]*len(frames))
                    continue
                qout=[]
                for pose in frames:
                    R=rotation(q0)@axis.T@pose.r[p].T@pose.r[n]@axis
                    q=quat(R)
                    if q@(qout[-1] if qout else q0)<0:q=-q
                    qout.append(q)
                channel(n,'rotation',qout)
                if n=='hips':
                    channel(n,'translation',[node['translation']+rotation(q0)@axis.T@(pose.pos[n]-a) for pose in frames])
                if n.startswith('belly'):
                    channel(n,'scale',[[pose.scale[n]/pose.scale[p]]*3 for pose in frames])
        write(DEST,g,buf)
from math import acos
class Mesh:
    def __init__(self,file,j=0):
        m=file.g['meshes'][j]
        prim=m['primitives'][0];A=prim['attributes']
        self.p=file.acc(A['POSITION'])@C
        self.f=file.acc(prim['indices']).reshape(-1,3).astype(int)
        self.uv=file.acc(A['TEXCOORD_0'])*[1,-1]+[0,1]
        self.w=np.zeros((len(self.p),len(bones)))
        np.add.at(self.w,(np.arange(len(self.p))[:,None],file.acc(A['JOINTS_0']).astype(int)),file.acc(A['WEIGHTS_0']))
        self.w=self.w[:,file.index]
        self.weld,V=np.unique(self.p,axis=0,return_inverse=True)
        self.F=V.reshape(-1)[self.f]
        self.labels=np.array(list(bones))[self.w[self.f].sum(axis=1).argmax(axis=1)]
        groups=np.arange(len(self.weld))
        def end(i):
            while groups[i]!=i:i=groups[i]
            return i
        for a,b,c in self.F:
            groups[end(a)]=end(b);groups[end(c)]=end(b)
        self.shells=Counter(end(a) for a in range(len(groups)))
        self.outer=np.array([end(a)==self.shells.most_common(1)[0][0] for a in self.F[:,0]])
        self.labels[~self.outer]='relic'
        self.masks={k:(self.p[:,0]*s>0)&(self.p[:,2]<.001) for k,s in sides.items()}
    def skin(self,f):
        return np.einsum('nij,nj->ni',np.einsum('nb,bij->nij',self.w,f.skin if hasattr(f,'skin') else f.matrices()),np.column_stack([self.p,np.ones(len(self.p))]))
    def hits(self,P):
        tree=BVHTree.FromPolygons(P.tolist(),self.f.tolist(),all_triangles=True)
        return [(i,j) for i,j in tree.overlap(tree) if i<j and not set(self.F[i])&set(self.F[j])]
    def stats(self,hits):
        return Counter('/'.join(sorted((str(self.labels[i]),str(self.labels[j])))) for i,j in hits)
    def model(self,file):
        path=os.path.abspath('tmp/original.jpg')
        open(path,'wb').write(file.tex)
        im=bpy.data.images.load(path,check_existing=True)
        mat=bpy.data.materials.new('Vellum');mat.use_nodes=True
        nodes=mat.node_tree.nodes
        tex=nodes.new("ShaderNodeTexImage");tex.image=im
        mat.node_tree.links.new(tex.outputs[0],nodes.get("Principled BSDF").inputs['Base Color'])
        nodes.active=tex
        me=bpy.data.meshes.new('heavy')
        me.from_pydata(self.p.tolist(),[],self.f.tolist())
        me.materials.append(mat)
        uv=me.uv_layers.new()
        uv.data.foreach_set('uv',self.uv[self.f].astype('f').ravel())
        me.update()
        return me
