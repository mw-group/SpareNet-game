# Ease the junctions using their edge neighbours
adj=[set() for i in P];tags=[set() for i in P]
for tri,tg in zip(F,C):
    for i in tri:
        adj[i].update(set(tri)-{i});tags[i].add(tg)
amounts=np.zeros((len(P),1));skin=np.zeros_like(amounts)
for i,(p,groups) in enumerate(zip(P,tags)):
    x,y,z=p; x=abs(x)
    am=0;sk=0
    limbs=any(t.startswith(('leg','arm','thumb','digits','body','tail','tab','scarf')) for t in groups)
    if limbs:sk=.42
    if len(groups)>=2 and not "inside" in groups:am=.46
    if 'face' in groups and 'mane' in groups:am=.64
    if 'face' in groups and x<130 and z<920:am=0
    if 'mane' in groups and z<840 and y<0:am=max(am,.33)
    if 'mane' in groups and len(groups)==1:am=max(am,.13)
    if any(t.startswith('puff') for t in groups):am=max(am,.16)
    if 128<x<273 and 423<z<565 and y<110:am=max(am,.26)
    if 'body' in groups and z<300:am=max(am,.11)
    if any(t.startswith('leg') for t in groups) and z>=124:am=max(am,.14)
    if any(t.startswith(('arm','thumb','digits','ends')) for t in groups) and z<375:am=max(am,.14)
    amounts[i]=am;skin[i]=sk
def ease(v,coeff,cycles):
    e=np.array([(i,j) for i in range(len(P)) for j in adj[i]])
    den=np.bincount(e[:,0]).reshape(-1,1)
    for it in range(cycles):
        q=np.zeros_like(v);np.add.at(q,e[:,0],v[e[:,1]])
        v=mix(v,q/den,coeff)
    return v
P=list(ease(np.array(P),amounts,3))
bones=[b.name for b in rig.data.bones]
wt=ease(np.array([[w.get(n,0.) for n in bones] for w in W]),skin,3)
W=[tw(dict(zip(bones,w)),1) for w in wt]
