# How near the thing on the shoulder comes to his head while he drinks. Under 0.13 m it is in his hair.
from g import *
j,b=load('hero-drink.glb'); r=Rig(j,b); M='../../../../soulwork/assets/models/'; B=np.random.default_rng(1).dirichlet([1,1,1],10)
def pts(f):
    J,K=load(M+f+'.glb'); out=[]
    for n in J['nodes']:
        if 'mesh' in n and '~' not in n['name'] and n['name'] not in('line','bob'):
            q=np.array(n.get('rotation',[0,0,0,1]),float); m=np.stack([rot(q,e) for e in np.eye(3)],1)
            for p in J['meshes'][n['mesh']]['primitives']:
                v=acc(J,K,p['attributes']['POSITION'])@m.T+np.array(n.get('translation',[0,0,0])); f_=acc(J,K,p['indices'])[:,0].astype(int).reshape(-1,3); out.append(np.einsum('sk,fkc->sfc',B,v[f_]).reshape(-1,3))
    return np.concatenate(out)
for f,k in (('rule','great'),('minute-hand','great'),('lead-cutter','great'),('maul','maul'),('push-board','maul'),('pendulum','maul'),('coatstand','pole'),('pole','pole'),('prop-post','pole'),('ladle','pole'),('hook',''),('kindling-axe','')):
    v=pts(f); r.clip(k+'-drink' if k else 'drink'); o=[]; lo=9
    for t in np.linspace(0,1.1,23):
        p=r.pose(t); P,Q=r.world(p,'gripR'); m=np.stack([rot(Q,e) for e in np.eye(3)],1); w=v@m.T+P; H,q=r.world(p,'head'); c=H+rot(q,[0,.075,0]); o.append(np.linalg.norm(w-c,axis=1).min()); lo=min(lo,w[:,1].min())
    print(f,'head %.2f at %.2f'%(min(o),np.linspace(0,1.1,23)[int(np.argmin(o))]),'floor %.2f'%lo)
