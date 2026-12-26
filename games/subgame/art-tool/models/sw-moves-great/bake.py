from drape import *
from clearance import clear
from copy import deepcopy
def frames(n):
    T=dur[n]
    if n in names[11:17]+['guard-walk']:
        return np.round(walk.clips[n][0],7)
    if n in names[9:19]:return np.unique(np.round(np.r_[np.arange(0,T,1/30),.00166667,T-.00166667,T],7))
    step=1/90
    dense=hits.get(n,(.02,.35))
    a,b=dense
    controls=[key[0] for track in tracks(n) for key in track]
    return np.unique(np.round(np.clip(np.r_[np.arange(0,T,step),np.arange(max(0,a-.09),b+.05,1/180),controls,.52,a,b,(a+b)/2,T],0,T),6))
def poses(n):
    ts=frames(n)
    fs=[motion(n,t) for t in ts]
    wind(n,fs,ts)
    clear(n,ts,fs)
    if n=='ready':
        for t,f in zip(ts,fs):
            blendcloth(f,restcloth(motion('ready',0)),smooth(1-min(t,dur[n]-t)/.54))
    if n in names[9:19]:fs[-1]=fs[0]
    return ts,fs
def quats(mat):
    # Batch xyzw extraction with a stable dominant component at half turns
    r=np.asarray(mat)
    x,y,z=np.moveaxis(r,1,0)
    cands=np.array([[1+x[:,0]-y[:,1]-z[:,2],x[:,1]+y[:,0],x[:,2]+z[:,0],z[:,1]-y[:,2]],
        [y[:,0]+x[:,1],1-x[:,0]+y[:,1]-z[:,2],z[:,1]+y[:,2],x[:,2]-z[:,0]],
        [x[:,2]+z[:,0],z[:,1]+y[:,2],1-x[:,0]-y[:,1]+z[:,2],y[:,0]-x[:,1]],
        [z[:,1]-y[:,2],x[:,2]-z[:,0],y[:,0]-x[:,1],1+x[:,0]+y[:,1]+z[:,2]]])
    q=cands[np.argmax(cands[range(4),range(4)],axis=0),:,np.arange(len(r))]
    q/=np.linalg.norm(q,axis=1)[:,None]
    q[1:]*=np.cumprod(np.where((q[1:]*q[:-1]).sum(1)<0,-1,1))[:,None]
    return q
def sample(n,ts,fs):
    R={k:np.array([f.rot(k) for f in fs]) for k in bones}
    data={}
    for k,(p,a,b) in bones.items():
        m=R[k]@base[k]
        if p:m=np.transpose(R[p]@base[p],(0,2,1))@m
        else:m=C@m
        q=quats(m)
        if n in names[9:19]:
            # central seam tangent in S3
            first=q[0];s=1 if first@q[-1]>0 else -1
            d=(q[1]-s*q[-2])*.5
            d-=first*(first@d)
            q[1]=unit(first+d);q[-2]=s*unit(first-d)
        data[k,'rotation']=q
        if k=='hips':
            a=np.array([f.pos(k)@base['root'] for f in fs])
            if n in names[9:19]:
                d=(a[1]-a[-2])*.5
                a[1]=a[0]+d;a[-2]=a[0]-d
            data[k,'translation']=a
        if k=='root':data[k,'translation']=np.zeros((len(ts),3))
    return data
def pack(g,buf,path):
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode('utf8')
    s+=b' '*(-len(s)%4);buf+=b'\0'*(-len(buf)%4)
    with open(path,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def export(baker=None):
    # Use the bind transforms including the 4 unweighted cloth controls from walk.
    # Only body primitive, image and inverse binds survive compaction.
    g=deepcopy(walk.g)
    g['animations']=[];g['meshes']=g['meshes'][:1]
    g['accessors']=g['accessors'][:7];g['bufferViews']=g['bufferViews'][:8]
    g['nodes'].pop(29)
    def reindex(ix):return [i-(i>29) for i in ix if i!=29]
    for node in g['nodes']:
        if 'children' in node:node['children']=reindex(node['children'])
    g['skins'][0]['joints']=reindex(g['skins'][0]['joints'])
    for scene in g['scenes']:scene['nodes']=reindex(scene['nodes'])
    ids={node['name']:i for i,node in enumerate(g['nodes'])}
    buf=bytearray()
    for view in g['bufferViews']:
        i=view['byteOffset'];buf.extend(b'\0'*(-len(buf)%4));view['byteOffset']=len(buf)
        buf.extend(walk.bin[i:i+view['byteLength']])
    def access(a,kind):
        v=np.asarray(a,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=v.nbytes))
        buf.extend(v.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(v),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(v.min())],max=[float(v.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    for n in names:
        ts,fs=poses(n)
        data=sample(n,ts,fs)
        if baker:baker('great-'+n,ts,fs,data)
        anim=dict(name='great-'+n,channels=[],samplers=[])
        g['animations'].append(anim)
        source=access(ts,'SCALAR')
        for (k,path),values in data.items():
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[k],path=path)))
            anim['samplers'].append(dict(input=source,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        print('baked',n,len(fs),flush=True)
    pack(g,buf,'out/sw-moves-great.glb')
if __name__=='__main__':export()
