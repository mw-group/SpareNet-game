"""Keep the reference GLB intact up to its first animation accessor. Bake IK directly in joint locals."""
import os
from publish import *
import choreography as c
PATH='out/sw-moves-kin.glb'

def samples(name,L):
    act=name.split('-')[1]
    windows={'ring':[(.784,1.799)],'ringback':[(0,.32),(.62,1.59)],'close':[(.09,.33),(.52,1.39)],'count2':[(2.91,3.205)],
             'hurt':[(0,.5)],'killed':[(.52,1.35)],'lead':[(.68,1.54)],'link':[(.68,1.54)],'hold':[(.68,1.54)],
             'relink':[(.01,.45),(.965,1.42)],'die':[(.13,1.),(2.,3.5)],'rise':[(.14,.96)]}
    win=windows.get(act,[])
    if act=='count2':
        u=.35*(int(name[-1])+1)
        win+=[(u-.34,u+.17)]
    step=1 if act=='open' else .5
    times=[0,.005,L-.005,L,*np.arange(0,L*30,step)/30]
    for a,b in win:times.extend(np.arange(max(0,int(a*30)),min(round(L*30),np.ceil(b*30)),.125 if act in ('count2','close','ring','ringback','lead','link','hold') else .25)/30)
    if act in ('ring','ringback'):
        T,D,d=(.95,.65,1) if act=='ring' else (.8,.55,-1)
        times.extend([T,T+D])
        for i in range(6):
            for j in (-1,1):
                times.append(T+(i*.5+.102+j*.0705)*D/3)
    if act=='close':times+=[*[.6+i/12 for i in range(7)]]
    return np.unique(np.round(times,8))

def bake():
    g,b=read('refs/sw-kin.glb')
    j0=min(s['input'] for a in g['animations'] for s in a['samplers'])
    v0=g['accessors'][j0]['bufferView']
    b=b[:g['bufferViews'][v0]['byteOffset']]
    g['accessors']=g['accessors'][:j0]
    g['bufferViews']=g['bufferViews'][:v0]
    bind=basis(g)
    g['animations']=[]
    ids={a['name']:i for i,a in enumerate(g['nodes']) if 'mesh' not in a}
    shared={}
    def write(values,kind):
        v=np.asarray(values,'<f4')
        identity=(kind,v.tobytes())
        if identity in shared:return shared[identity]
        shared[identity]=len(g['accessors'])
        a=dict(bufferView=len(g['bufferViews']),type=kind,count=len(v),componentType=5126)
        if kind=='SCALAR':a.update(min=[float(v.min())],max=[float(v.max())])
        g['accessors'].append(a)
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=v.nbytes))
        b.extend(v.tobytes())
        return len(g['accessors'])-1
    for name,L in c.clips.items():
        ts=samples(name,L)
        fs=[c.move(name,float(t)) for t in ts]
        fs[1]=fs[0];fs[-2]=fs[-1]
        an=dict(name=name,samplers=[],channels=[])
        g['animations'].append(an)
        time=write(ts,'SCALAR')
        def channel(j,path,data):
            an['channels'].append(dict(sampler=len(an['samplers']),target=dict(node=ids[j],path=path)))
            an['samplers'].append(dict(input=time,output=write(data,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for j,(p,v,_) in bones.items():
            base=axis.T@bind[j][1]
            if p:
                pa=bind[p][1].T@axis@np.stack([f[p][1].T for f in fs])
                loc=np.einsum('ijk,ik->ij',pa,np.stack([f[j][0]-f[p][0] for f in fs]))
                rots=pa@np.stack([f[j][1] for f in fs])@base
            else:
                loc=np.zeros((len(ts),3));rots=[bind[j][1]]*len(ts)
            vals=np.array([qv(Matrix(R).to_quaternion()) for R in rots])
            sign=np.where((vals[:-1]*vals[1:]).sum(1)<0,-1,1).cumprod()
            vals[1:]*=sign[:,None]
            channel(j,'rotation',vals)
            if j in ('hips','root','skirt') or j.startswith(('arm','fore','knot','shin','foot')):
                channel(j,'translation',loc)
    pack(g,b,PATH)
    print('Wrote',len(g['animations']),'animations',len(b),'bytes of data',flush=True)

def unit4(q):
    return q/np.linalg.norm(q,axis=-1,keepdims=True)
def matrix(q):
    x,y,z,w=unit4(q).T
    return np.array([[1-2*y*y-2*z*z,2*x*y-2*z*w,2*x*z+2*y*w],
         [2*x*y+2*z*w,1-2*x*x-2*z*z,2*y*z-2*x*w],[2*x*z-2*y*w,2*y*z+2*x*w,1-2*x*x-2*y*y]]).transpose(2,0,1)
class Game:
    def __init__(self):
        g,b=read(PATH)
        old,buf=read('refs/sw-kin.glb')
        for k in old:
            if k in ['buffers','animations']:continue
            if k in ['accessors','bufferViews']:
                idx=55 if k=='accessors' else 56
                assert old[k][:idx]==g[k][:idx]
            else:assert old[k]==g[k]
        cut=g['bufferViews'][56]['byteOffset']
        assert buf[:cut]==b[:cut]
        self.nodes={a['name']:a for a in g['nodes'] if 'mesh' not in a}
        js=g['skins'][0]['joints']
        self.inverse={g['nodes'][j]['name']:a.reshape(4,4).T for j,a in zip(js,arr(g,b,g['skins'][0]['inverseBindMatrices']))}
        self.keys={}
        for a in g['animations']:
            channels={}
            name=a['name']
            for ch in a['channels']:
                s=a['samplers'][ch['sampler']]
                assert s['interpolation']=='LINEAR'
                t=arr(g,b,s['input']).ravel().astype(float)
                target=ch['target']
                j=g['nodes'][target['node']]['name']
                channels[j,target['path']]=arr(g,b,s['output']).astype(float)
            assert set(j for j,p in channels)==set(bones) and abs(t[-1]-c.clips[name])<1e-6 and t[0]==0 and (np.diff(t)>0).all()
            self.keys[name]=t,channels
        assert list(self.keys)==list(c.clips)
    def at(self,name,ts):
        ts=np.asarray(ts)
        t,chs=self.keys[name]
        i=np.clip(np.searchsorted(t,ts,'right')-1,0,len(t)-2)
        u=np.clip((ts-t[i])/(t[i+1]-t[i]),0,1)[:,None]
        world={};f={}
        for j,(p,h,_) in bones.items():
            a=chs[j,'rotation']
            q,r=unit4(a[i]),unit4(a[i+1])
            theta=np.arccos(np.clip((q*r).sum(1,keepdims=True),-1,1))
            assert theta.max()<1.571
            R=matrix(q*np.sinc((1-u)*theta/pi)*(1-u)+r*np.sinc(u*theta/pi)*u)
            M=np.zeros((len(i),4,4));M[:,3,3]=1
            M[:,:3,:3]=R*self.nodes[j].get('scale',[1,1,1])
            d=chs.get((j,'translation'))
            M[:,:3,3]=self.nodes[j].get('translation',[0,0,0]) if d is None else d[i]+(d[i+1]-d[i])*u
            if p:M=world[p]@M
            world[j]=M
            m=M@self.inverse[j]
            r=axis.T@m[:,:3,:3]@axis
            f[j]=(m[:,:3,3]@axis+r@h,r)
        return f
def frame(f,i):
    return {j:(p[i],r[i]) for j,(p,r) in f.items()}
def deform(mesh,f):
    v=np.array(mesh.v)
    out=np.zeros((len(f['hips'][0]),len(v),3))
    for j,(_,a,_) in bones.items():
        wt=np.array([w.get(j,0) for w in mesh.w])
        ids=np.flatnonzero(wt)
        if not len(ids):continue
        p,r=f[j]
        out[:,ids]+=(p[:,None]+(v[ids]-a)@r.transpose(0,2,1))*wt[ids,None]
    return out
