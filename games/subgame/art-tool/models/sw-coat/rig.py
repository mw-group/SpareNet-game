import numpy as np,struct,json
from pathlib import Path
from collections import Counter,defaultdict
class File:
 def __init__(self,path):
    a=Path(path).read_bytes(); n=struct.unpack_from('<I',a,12)[0]
    self.g=g=json.loads(a[20:20+n]);self.data=a[28+n:]
    self.nodes=g['nodes'];self.skin=g.get('skins',[{}])[0];self.joints=[self.nodes[i]['name'] for i in self.skin.get('joints',[])]
    if self.joints:self.ibm=self.fetch(self.skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)
 def block(self,i):
    b=self.g['bufferViews'][i];start=b.get('byteOffset',0)
    return self.data[start:start+b['byteLength']]
 def fetch(self,i):
    a=self.g['accessors'][i];dt={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]
    w=dict(VEC2=2,VEC3=3,VEC4=4,MAT4=16,SCALAR=1)[a['type']]
    v=self.g['bufferViews'][a['bufferView']]
    r=np.ndarray((a['count'],w),dtype=dt,buffer=self.data,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',np.dtype(dt).itemsize*w),np.dtype(dt).itemsize))
    return r.astype(float)/np.iinfo(dt).max if a.get('normalized') else r
 def mesh(self,i):
    pr=self.g['meshes'][i]['primitives'][0]
    return {**{k:self.fetch(v) for k,v in pr['attributes'].items()},'f':self.fetch(pr['indices']).reshape(-1,3).astype(int)}
def weld(p,f):
    _,i,inv=np.unique(p,return_index=True,return_inverse=True,axis=0)
    return np.sort(i),np.argsort(i).argsort()[inv.flatten()][f]
def boundaries(f):
    e=Counter(tuple(sorted((a,b))) for a,b in zip(f.ravel(),np.roll(f,-1,axis=1).ravel()))
    return {x for k,v in e.items() if v==1 for x in k}
if __name__=='__main__':
 for name in ['sw-hero','sw-robe','sw-plate','hero','flask']:
    h=File('refs/'+name+'.glb')
    print(name,len(h.nodes),h.joints)
    print([m['name'] for m in h.g['meshes']][:40],len(h.g['images']))
    if name=='hero':print([m['name'] for m in h.g['animations']]);continue
    if name=='flask':print(h.nodes);print(h.mesh(0)['POSITION'].min(0),h.mesh(0)['POSITION'].max(0));continue
    if name=='sw-hero':
        print(h.nodes,h.g['materials'])
        for j,b in zip(h.joints,np.linalg.inv(h.ibm)):print(j,np.round(b[:3,3]*1000).astype(int))
    Path('tmp/'+name+'.jpg').write_bytes(h.block(h.g['images'][0]['bufferView']))
    for i in range(4):
        m=h.mesh(i);p=m['POSITION'];f=m['f'];idx,fw=weld(p,f)
        p=np.rint(p*1000).astype(int)
        print(i,len(p),len(f),len(idx),p.min(0),p.max(0),'boundary',len(boundaries(fw)))
        if name=='sw-hero':
            with open('tmp/p%d'%i,'w') as out:
                for vi,k in enumerate(idx):
                    print(vi,'*' if vi in boundaries(fw) else '-',*p[k],'/',' '.join(h.joints[j]+str(round(w*100)) for j,w in zip(m['JOINTS_0'][k],m['WEIGHTS_0'][k]) if w>0),'/',*np.rint(m['TEXCOORD_0'][k]*1024).astype(int),file=out)

def rot(q):
 x,y,z,w=np.moveaxis(q,-1,0)
 return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],axis=-1).reshape(q.shape[:-1]+(3,3))
def motions(h):
 keys=[]; mats=[]
 for clip in h.g['animations']:
    a=clip['samplers']
    times=np.linspace(0,max(h.g['accessors'][s['input']]['max'][0] for s in a),8)
    keys.extend([clip['name']+' '+str(i) for i in range(8)])
    pose={}
    for ch in clip['channels']:
        tg=ch['target'];sm=a[ch['sampler']];k=tg['path']
        ts=h.fetch(sm['input']).flatten()
        vs=h.fetch(sm['output']).astype(float)
        if len(ts)==1:q=np.tile(vs,(8,1))
        else:
            i=np.clip(np.searchsorted(ts,times)-1,0,len(ts)-2)
            f=np.clip((times-ts[i])/(ts[i+1]-ts[i]),0,1)[:,None];l,r=vs[i],vs[i+1]
            if k=='rotation':
                d=(l*r).sum(1,keepdims=True);r=np.where(d<0,-r,r);theta=np.arccos(np.minimum(abs(d),1-1e-10))
                q=(l*np.sin((1-f)*theta)+r*np.sin(f*theta))/np.sin(theta)
                q=q/np.linalg.norm(q,axis=1)[:,None]
            else:q=l+(r-l)*f
        pose[tg['node'],k]=q
    world={}
    def frame(i,parent):
        n=h.nodes[i]
        def v(k,d):return np.array(pose.get((i,k),n.get(k,d)))
        m=np.tile(np.eye(4),(8,1,1))
        m[:,:3,:3]=rot(v('rotation',[0,0,0,1]))*np.broadcast_to(v('scale',[1,1,1]),(8,3))[:,None,:]
        m[:,:3,3]=v('translation',[0,0,0])
        m=world[i]=parent@m
        for c in n.get('children',[]):frame(c,m)
    for i in h.g['scenes'][h.g['scene']]['nodes']:frame(i,np.eye(4))
    mats.append(np.stack([world[i] for i in h.skin['joints']],1)@h.ibm)
 M=np.concatenate(mats);M[:,:,:3,3]*=1000
 return keys,M
def flask():
 h=File('refs/sw-hero.glb');fl=File('refs/flask.glb');b=np.linalg.inv(h.ibm[-1]);q=np.deg2rad(88)
 for i in [0,2]:
    m=fl.mesh(i)
    p=(m['POSITION']@rot(np.array([np.sin(q),0,0,np.cos(q)])).T+[.125,.0789,.0526])@b[:3,:3].T+b[:3,3]
    yield p*1000,m['f']
