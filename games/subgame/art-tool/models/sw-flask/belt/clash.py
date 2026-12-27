# How deep the body gets into the bottle on the hip, over whole clips. The bottle is a ball of 5 cm.
import sys; sys.path.insert(0,'.'); from g import *
j,b=load('hero-drink.glb'); r=Rig(j,b); s=json.load(open('sits.json'))['hip']
def mats(p):
    M={}
    def w(i):
        if i in M: return M[i]
        n=j['nodes'][i]['name']; t,q,sc=p[n]; m=np.eye(4); m[:3,:3]=np.stack([rot(q,e) for e in np.eye(3)],1)*sc; m[:3,3]=t; u=r.up.get(i); M[i]=m if u is None else w(u)@m; return M[i]
    return w
parts={}
for n in j['nodes']:
    if 'mesh' in n and '~' not in n['name'] and 'skin' in n and n['name'].split('-')[-1] in('body','legs','hands','arms') or n['name'].startswith('robe') and 'mesh' in n and '~' not in n['name']:
        k=j['skins'][n['skin']]; ib=acc(j,b,k['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        for pr in j['meshes'][n['mesh']]['primitives']:
            a=pr['attributes']; f=acc(j,b,pr['indices'])[:,0].astype(int).reshape(-1,3); parts[n['name']]=(acc(j,b,a['POSITION']),acc(j,b,a['JOINTS_0']).astype(int),acc(j,b,a['WEIGHTS_0']),k['joints'],ib,f)
print(list(parts))
names=[a['name'] for a in j['animations']]; want=sys.argv[1:] or [n for n in names if not n.startswith(('great-','axe-','maul-','pole-'))]
B=np.random.default_rng(1).dirichlet([1,1,1],12)
for c in want:
    r.clip(c); L=max(q[2][-1] for q in r.ch); worst={}
    for t in np.linspace(0,L,9):
        p=r.pose(t); w=mats(p); P,Q=r.world(p,'skirtB'); C=P+rot(Q,s[0])
        for n,(v,J,W,jo,ib,f) in parts.items():
            m=np.array([w(q)@ib[i] for i,q in enumerate(jo)]); h=np.c_[v,np.ones(len(v))]; x=np.einsum('vk,vkab,vb->va',W,m[J],h)[:,:3]; y=np.einsum('sk,fkc->sfc',B,x[f]).reshape(-1,3); d=np.linalg.norm(y-C,axis=1); g=.05-d.min(); 
            if g>worst.get(n,(-9,))[0]: worst[n]=(g,round(float(t),2),(rot(qinv(Q),y[d.argmin()]-C)/max(d.min(),1e-6)).round(1).tolist())
    q={n:(round(float(a[0])*100,1),*a[1:]) for n,a in worst.items() if a[0]>.012}
    if q: print(c,round(float(L),2),q)
print('checked',len(want))
