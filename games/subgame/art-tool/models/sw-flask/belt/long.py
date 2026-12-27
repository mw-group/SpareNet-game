# How deep a long weapon goes into the floor while he drinks, with the right arm of the clip and with that of other clips.
from g import *
j,b=load('hero-drink.glb'); r=Rig(j,b); M='../../../../soulwork/assets/models/'; ARM=['shoulderR','armR','foreR','handR','fingersR','gripR']
def verts(f):
    J,B=load(M+f+'.glb'); out=[]
    for n in J['nodes']:
        if 'mesh' in n and '~' not in n['name'] and n['name'] not in('line','bob'):
            v=np.concatenate([acc(J,B,p['attributes']['POSITION']) for p in J['meshes'][n['mesh']]['primitives']]); q=np.array(n.get('rotation',[0,0,0,1]),float); m=np.stack([rot(q,e) for e in np.eye(3)],1); out.append(v@m.T+np.array(n.get('translation',[0,0,0])))
    return np.concatenate(out)
def low(v,arm):
    res=[]
    for t in np.linspace(0,1.1,12):
        r.clip('drink'); p=r.pose(t)
        if arm:
            r.clip(arm[0]); q=r.pose(arm[1])
            for n in ARM: p[n]=q[n]
        P,Q=r.world(p,'gripR'); m=np.stack([rot(Q,e) for e in np.eye(3)],1); y=(v@m.T+P); res.append(y[:,1].min())
    return min(res),res[0],res[7]
names=[a['name'] for a in j['animations']]
for f,k in (('rule','great'),('minute-hand','great'),('lead-cutter','great'),('hook','axe'),('kindling-axe','axe'),('maul','maul'),('push-board','maul'),('coatstand','pole'),('pole','pole'),('prop-post','pole'),('ladle','pole'),('pendulum','maul')):
    v=verts(f); print(f,'size',v.min(0).round(2),v.max(0).round(2),'now %.2f %.2f %.2f'%low(v,None),*[f"{c} %.2f"%low(v,(k+'-'+c,.3))[0] for c in('idle','ready','walk','guard','toss') if k+'-'+c in names])
