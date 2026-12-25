"""Use the accepted GLB as the bind data, baking only local animation streams."""
import bpy
from mathutils import Matrix,Quaternion,Vector
from motions import *
from copy import deepcopy
path='out/sw-moves-leadback.glb'
def times(n):
    end=D[n]
    times=list(np.arange(0,end))+[end]
    if n in hits:
        a,b=hits[n]
        times+=list(np.arange(a-5,b+2,.25))
    if n in warn:times+=list(warn[n])
    if n in steps:
        a,b,d=steps[n]
        times+=list(np.arange(a-6,b+4,.5)) if n!='topple' else list(np.arange(0,b+3,.5))
    if n=='backfall':times+=list(np.arange(41,64,.5))
    if n=='killed':times+=[31.5]
    return np.unique(times)
def quat(r):return Quaternion((r[3],*r[:3]))
def qlist(q):return (q.x,q.y,q.z,q.w)
def bake():
    g=deepcopy(G)
    g['accessors']=g['accessors'][:13]
    g['bufferViews']=g['bufferViews'][:14]
    buf=B[:G['bufferViews'][14]['byteOffset']]
    g['animations']=[]
    ids={g['nodes'][i]['name']:i for i in g['skins'][0]['joints']}
    inv=arr(g['skins'][0]['inverseBindMatrices'],G,B).reshape(-1,4,4).transpose(0,2,1)
    basis={n:gl2b@np.array(Matrix(r[:3,:3]).to_quaternion().to_matrix()).T for n,r in zip(jointnames,inv)}
    reference={}
    for c in G['animations'][0]['channels']:
        target=c['target']
        s=G['animations'][0]['samplers'][c['sampler']]
        reference[target['node'],target['path']]=arr(s['output'],G,B)[0]
    def accessor(values,kind):
        a=np.array(values,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes))
        buf.extend(a.tobytes())
        meta=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(a),componentType=5126)
        if kind=='SCALAR':meta.update(min=[float(a.min())],max=[float(a.max())])
        g['accessors'].append(meta)
        return len(g['accessors'])-1
    bpy.context.scene.render.fps=30
    for name in D:
        tt=times(name)
        fs=[pose(name,t) for t in tt]
        ti=accessor(tt/30,'SCALAR')
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        def channel(n,path,samples):
            dst=accessor(samples,'VEC4' if path=='rotation' else 'VEC3')
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=ti,output=dst,interpolation='LINEAR'))
        for n,(parent,p,q) in bones.items():
            if parent is None:continue # fixed root, as in the supplied publisher
            node=g['nodes'][ids[n]]
            bind=quat(node.get('rotation',(0,0,0,1)))
            restpos=Vector(node.get('translation',(0,0,0)))
            rots=[];locs=[];prev=None
            for f in fs:
                r=Matrix(basis[n].T@f.rot(parent).T@f.rot(n)@basis[n]).to_quaternion()
                q=bind@r
                if f is base:q=quat(reference[ids[n],'rotation'])
                if prev and q.dot(prev)<0:q.negate()
                prev=q
                rots.append(qlist(q))
                if n=='hips':
                    loc=Vector(basis[n].T@(f.pos(n)-p))
                    locs.append(reference[ids[n],'translation'] if f is base else restpos+bind@loc)
            channel(n,'rotation',rots)
            if locs:channel(n,'translation',locs)
        print(name,len(fs),tt[-1]/30)
    pack(g,buf,path)
class Runtime:
    def __init__(self,path):
        g,b=read(path)
        assert all(g[k]==G[k] for k in G if k not in ('accessors','bufferViews','buffers','animations'))
        assert b[:589956]==B[:589956] and g['accessors'][:13]==G['accessors'][:13]
        self.tracks={}
        self.nodes=g['nodes']
        self.joints=g['skins'][0]['joints']
        self.inv=arr(g['skins'][0]['inverseBindMatrices'],g,b).reshape(-1,4,4).transpose(0,2,1)
        for anim in g['animations']:
            streams={}
            for c in anim['channels']:
                t=c['target'];s=anim['samplers'][c['sampler']]
                assert self.nodes[t['node']]['name']!='root' and s['interpolation']=='LINEAR'
                streams[t['node'],t['path']]=arr(s['output'],g,b)
            tt=arr(s['input'],g,b).ravel().astype(float)*30
            assert len(streams)==len(bones) and abs(tt[-1]-D[anim['name']])<.00001
            self.tracks[anim['name']]=tt,streams
        assert list(self.tracks)==list(D)
    def eval(self,n,t):
        tt,s=self.tracks[n]
        i=min(max(0,tt.searchsorted(t)-1),len(tt)-2)
        a=float(np.clip((t-tt[i])/(tt[i+1]-tt[i]),0,1))
        mats={}
        for ji,j in enumerate(self.joints):
            node=self.nodes[j]
            name=node['name']
            if (j,'rotation') in s:
                q=s[j,'rotation'];r=quat(q[i]).slerp(quat(q[i+1]),a)
            else:r=quat(node['rotation'])
            if (j,'translation') in s:
                v=s[j,'translation'];loc=mix(v[i],v[i+1],a)
            else:loc=node.get('translation',[0,0,0])
            m=np.eye(4);m[:3,:3]=np.array(r.to_matrix())*node.get('scale',[1,1,1])
            m[:3,3]=loc
            par=bones[name][0]
            mats[name]=mats[par]@m if par else m
        f=Pose()
        for ji,name in enumerate(jointnames):
            m=mats[name]@self.inv[ji]
            rot=gl2b@m[:3,:3]@gl2b.T
            f.world[name]=(rot@rest(name)+gl2b@m[:3,3],rot)
        return f
