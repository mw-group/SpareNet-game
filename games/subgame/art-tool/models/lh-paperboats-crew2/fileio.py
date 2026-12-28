# Lossless rig and motion hand-off, including the original sample timestamps.
import copy
def glb_read(path):
    f=open(path,'rb').read()
    n=struct.unpack_from('<I',f,12)[0]
    return json.loads(f[20:20+n]),f[28+n:]
ref,buf=glb_read('refs/crew2.glb')
def acc(i,g=ref,b=buf):
    a=g['accessors'][i]
    view=g['bufferViews'][a['bufferView']]
    offset=view.get('byteOffset',0)+a.get('byteOffset',0)
    t={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
    return np.frombuffer(b,t,count=a['count']*dict(VEC2=2,VEC3=3,VEC4=4,MAT4=16,SCALAR=1)[a['type']],offset=offset).reshape(a['count'],-1)
jn=ref['skins'][0]['joints']
names=[ref['nodes'][i]['name'] for i in jn]
ib=acc(5).reshape(-1,4,4).transpose(0,2,1).astype(float)
def poses(a,t):
    nodes=copy.deepcopy(ref['nodes'])
    if a is not None:
        act=next(k for k in ref['animations'] if k['name']==a)
        for c in act['channels']:
            target=c['target']
            s=act['samplers'][c['sampler']]
            T=acc(s['input'])[:,0]
            vals=acc(s['output'])
            j=np.searchsorted(T,t)
            if j==0: q=vals[0]
            elif j==len(T): q=vals[-1]
            else:
                r=float((t-T[j-1])/(T[j]-T[j-1]))
                if vals.shape[1]==4:
                    q1,q2=(Quaternion(np.roll(vals[l],1)) for l in (j-1,j))
                    q=np.roll(q1.slerp(q2,r),-1)
                else: q=vals[j-1]*(1-r)+vals[j]*r
            nodes[target['node']][target['path']]=q
    out={}
    for i in jn:
        n=nodes[i]
        par=next((p for p in jn if i in nodes[p].get('children',[])),None)
        m=Matrix.LocRotScale(Vector(n['translation']),Quaternion(np.roll(n['rotation'],1)),Vector(n.get('scale',[1]*3)))
        out[i]=out[par]@m if par!=None else m
    sw=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1]],float)
    return sw@np.array([np.array(out[i]) for i in jn])@ib@sw.T
