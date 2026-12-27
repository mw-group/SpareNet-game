"""Read-only audit of the actual GLB including bind matrices and every baked joint."""
import sys,struct,json,numpy as np
sys.path.insert(0,'refs')
from forms import Figure
from action import bank,pose,lengths,points,rest
from collections import Counter
data=open('out/sw-pair.glb','rb').read()
k=struct.unpack_from('<I',data,12)[0]
g=json.loads(data[20:20+k]);blob=data[28+k:]
def access(i):
    a=g['accessors'][i];w={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
    z=g['bufferViews'][a['bufferView']];dt={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
    return np.frombuffer(blob,dt,w*a['count'],z.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,w)
def tr(q,t):
    x,y,z,w=q
    return np.array([[1-2*y*y-2*z*z,2*x*y-2*z*w,2*x*z+2*y*w,t[0]],[2*x*y+2*z*w,1-2*x*x-2*z*z,2*y*z-2*x*w,t[1]],[2*x*z-2*y*w,2*y*z+2*x*w,1-2*x*x-2*y*y,t[2]],[0,0,0,1]])
nodes=g['nodes'];ids={n['name']:i for i,n in enumerate(nodes)}
skin=g['skins'][0];bones=skin['joints'];names=[nodes[j]['name'] for j in bones]
ib=access(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
assert len(g['meshes'])==2 and len(bones)==65 and len(g['skins'])==1
assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
parents={c:i for i,b in enumerate(nodes) for c in b.get('children',[])}
def frame(F):
    ws={}
    for n in bones:
        b=nodes[n]
        t=F.get((n,'translation'),b.get('translation',[0,0,0]))
        q=F.get((n,'rotation'),b.get('rotation',[0,0,0,1]))
        ws[n]=ws.get(parents[n],np.eye(4))@tr(q,t)
    return ws
def mesh(p):
    m=g['meshes'][nodes[ids[p.name]]['mesh']]['primitives'][0]
    v=m['attributes']
    assert set(v)=={'POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0'}
    P,U,W,J=[access(v[k]) for k in ['POSITION','TEXCOORD_0','WEIGHTS_0','JOINTS_0']]
    fs=access(m['indices']).reshape(-1,3)
    assert abs(W.sum(axis=1)-1).max()<1e-5 and all(n.startswith(p.pre) for n in np.array(names)[J[W>0]])
    assert len(fs)<=2100
    A,B,C=U[fs].transpose(1,0,2);det=np.linalg.det(np.stack([A-C,B-C],1))
    assert min(abs(det))>1.e-8
    ps,idx=np.unique(P,axis=0,return_inverse=True)
    fs0=idx[fs]
    e=Counter((a,b) for face in fs0 for a,b in zip(face,np.roll(face,1)))
    assert all(r==1 and e[b,a]==1 for (a,b),r in e.items())
    conn={i:set() for i in range(len(ps))}
    for a,b in e:conn[a].add(b)
    todo=[0];seen={0}
    for i in todo:
        for j in conn[i]-seen:seen.add(j);todo.append(j)
    assert len(seen)==len(ps)
    print(p.name,'one closed shell',len(fs),'tris',round(float(P[:,1].max()),5),'m, UV occupied',round(float(abs(det).sum()*50),2),'%, joints',W.astype(bool).sum(1).max())
    p.WT=np.array([[w.get(n,0) for n in rest] for w in p.W])
    ref=(np.array(p.V)*p.scale)[:,[0,2,1]]*[-1,1,1]
    ind={(x,y,z):i for i,(x,y,z) in enumerate(ref.astype('f'))}
    mapping=np.array([ind[tuple(v)] for v in P]);p.mapping=mapping
    def sample(ws):
        M=np.array([ws[n] for n in bones])@ib
        A=(M[J]*W[:,:,None,None]).sum(1)
        return np.einsum('ijk,ik->ij',A[:,:3,:3],P)+A[:,:3,3]
    p.sample=sample
pair=[Figure(True),Figure(False)]
for p in pair:mesh(p)
assert {a['name'] for a in g['animations']}==set(lengths)
for a in g['animations']:
    name=a['name'];ch={}
    for c in a['channels']:
        sm=a['samplers'][c['sampler']]
        assert sm['interpolation']=='LINEAR'
        times=access(sm['input']).ravel()*30
        ch[c['target']['node'],c['target']['path']]=access(sm['output']).astype(float)
    assert abs(times[-1]-lengths[name])<1e-4 and set(j for j,k in ch)==set(bones)
    assert all((np.ptp(v,axis=0)==0).all() for (j,path),v in ch.items() if j==ids['root'])
    delta=max(np.degrees(np.arccos(np.minimum(1,abs(np.sum(x[1:]*x[:-1],1))))).max()*2 for x in ch.values() if x.shape[1]==4)
    if name not in ['held','looks']:assert max(np.linalg.norm(x[-1]-x[0]) for x in ch.values())<1.e-5
    poses=[frame({k:arr[i] for k,arr in ch.items()}) for i in range(len(times))]
    print(name,len(times),'largest local step',round(float(delta),2))
    if name.startswith('hang') or name=='looks':
        for p in pair:
            drift=max(np.linalg.norm(ws[ids[p.pre+n]][[0,2],3]) for ws in poses for n in ('cuff','gripR','gripL'))
            low=[min(p.sample(ws)[:,1]) for ws in poses[::15]]
            print(p.name,'chain drift',round(1000*float(drift),4),'mm, low',np.round([min(low),max(low)],3))
            assert drift<.005
    if name in ('walk','walk-talk','stand'):
        for p in pair:
            for side in ('R','L'):
                pivot=p.rings['b'+side][-1]
                toe,heel=[np.flatnonzero(p.mapping==pivot[j])[0] for j in (0,6)]
                pts=np.array([p.sample(ws)[[toe,heel]] for ws in poses])
                slip=0
                last=None
                for idx,t in enumerate(times):
                    if name=='stand':
                        if not p.L and side=='L' and 35<=t<=117:continue
                        delta=pts[idx,0]-pts[0,0]
                    else:
                        tf=t+(0 if p.L else 4)-(18 if side=='L' else 0)
                        u=tf%36
                        if u>(18.5 if p.L else 20):continue
                        ip=0 if p.L or u>4 else 1
                        mark=(tf//36,ip)
                        if mark!=last:
                            base=pts[idx,ip]
                            shift=t
                            last=mark
                        delta=pts[idx,ip]-base+[0,0,(t-shift)/30]
                    slip=max(slip,np.linalg.norm(delta))
                print(name,p.name,side,'contact slip',round(1000*float(slip),3),'mm','min sole',round(1000*float(pts[:,:,1].min()),3),'mm')
    for p in pair:
        for i in [0,len(times)//2,-1]:
            f=bank(p) if i==-1 and name=="held" else pose(p,name,0 if i==-1 else float(times[i]))
            expected=points(p,f)[p.mapping][:,[0,2,1]]*[-1,1,1]
            error=abs(expected-p.sample(poses[i])).max()
            assert error<1e-4,(name,times[i],p.name,error)
print('Exported skin matches posed proof samples')
