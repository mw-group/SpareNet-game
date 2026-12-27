import json, struct, os
from controls import *
src='refs/sw-inverted.glb'
out='out/sw-moves-inverted.glb'
D=V([1,0,0],[0,0,1],[0,-1,0])
def read(path):
    b=open(path,'rb').read()
    h,v,size,n,t=struct.unpack_from('<4sIII4s',b)
    assert h==b'glTF' and size==len(b) and v==2
    return json.loads(b[20:20+n]),b[28+n:]
def put(path,g,b):
    g['buffers'][0]['byteLength']=len(b)
    s=json.dumps(g,separators=(',',':')).encode()
    s+=b' '*(-len(s)%4)
    open(path,'wb').write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(b),len(s),b'JSON')+s+struct.pack('<I4s',len(b),b'BIN\0')+b)
def rest(g):
    nodes={a['name']:a for a in g['nodes']}
    R={}
    for n,p in parents.items():
        q=np.roll(nodes[n].get('rotation',[0,0,0,1]),1)
        R[n]=(R[p] if p else D.T)@matrix(q)
    return R
def timing(k,e):
    extra={'drop':[12.6,18.6,28.5,32.4],'leap':[10.2,18.6,33.6],'climb':[28.5],'killed':[31.5]}.get(k,[])
    ts=set(np.arange(0,e+.01,.5 if k!='cling' else 1.))|set(extra)
    if k in loops:ts|={.05,e-.05}
    if k=='climb':ts|={28.75,29.25,29.75}
    return np.array(sorted(ts))
def export(bake=None,path=out):
    g,u=read(src)
    buf=bytearray(u[:g['bufferViews'][8]['byteOffset']])
    g['accessors']=g['accessors'][:7]
    g['bufferViews']=g['bufferViews'][:8]
    g['animations']=[]
    ids={o['name']:i for i,o in enumerate(g['nodes'])}
    def write(v):
        v=np.array(v,'<f4')
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=v.nbytes))
        buf.extend(v.tobytes())
        a=dict(bufferView=len(g['bufferViews'])-1,type='SCALAR' if v.ndim==1 else 'VEC%d'%v.shape[1],count=len(v),componentType=5126)
        if v.ndim==1:a.update(min=[float(v.min())],max=[float(v.max())])
        g['accessors'].append(a)
        return len(g['accessors'])-1
    R=rest(g)
    for clip,end in lengths.items():
        anim=dict(name=clip,samplers=[],channels=[])
        g['animations'].append(anim)
        ts=timing(clip,end);key=write(ts/30)
        fs=[pose(clip,t) for t in ts]
        def channel(n,typ,v):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=typ)))
            anim['samplers'].append(dict(input=key,output=write(v),interpolation='LINEAR'))
        A={n:np.array([f.r[n] for f in fs])@bind.r[n].T for n in parents}
        curves={}
        for n,p in parents.items():
            node=g['nodes'][ids[n]]
            inv=A[p].transpose(0,2,1) if p else np.tile(I,(len(ts),1,1))
            rot=(R[p].T if p else D)@inv@A[n]@R[n]
            Q=np.array([np.roll(quat(m),-1) for m in rot])
            if Q[0]@node.get('rotation',[0,0,0,1])<0:Q*=-1
            for i in range(1,len(Q)):
                if Q[i]@Q[i-1]<0:Q[i]*=-1
            if n=='root':Q[:]=node['rotation']
            curves[n,'rotation']=Q
            if n in ('hips','hair1','hair2','gownF','gownB'):
                v=np.array([f.p[n]-f.p[p] for f in fs])
                curves[n,'translation']=node['translation']+(np.einsum('nij,nj->ni',inv,v)-(bind.p[n]-bind.p[p]))@R[p]
        if clip in loops:
            # Match tangent vectors on both sides of the seam. For rotations
            # project the symmetric difference onto the unit quaternion sphere.
            for (n,kind),v in curves.items():
                v[-1]=v[0]
                tangent=(v[1]-v[-2])*.5
                if kind=='rotation':
                    tangent-=v[0]*(v[0]@tangent)
                    c=sqrt(1-tangent@tangent)
                else:c=1
                v[1]=v[0]*c+tangent
                v[-2]=v[0]*c-tangent
        if bake:bake(clip,ts,curves,R,g)
        for (n,attr),v in curves.items():channel(n,attr,v)
    put(path,g,buf)
if __name__=='__main__':export(path='tmp/trial.glb')
