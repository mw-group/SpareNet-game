from inspectref import *
def quat(q):
 x,y,z,w=q
 return np.array([[1-2*y*y-2*z*z,2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+w*z),1-2*x*x-2*z*z,2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*x*x-2*y*y]])
def pose(name,t):
 anim=next(x for x in j['animations'] if x['name']==name)
 overrides={}
 for c in anim['channels']:
    sm=anim['samplers'][c['sampler']]
    v=acc(sm['output']);time=acc(sm['input'])[:,0]*24
    ri=min(len(time)-1,np.searchsorted(time,t));li=max(ri-1,0)
    a=v[li];b=v[ri];blend=(t-time[li])/max(1e-8,time[ri]-time[li])
    if len(a)==4 and a@b<0:b=-b
    vec=a+(b-a)*np.clip(blend,0,1)
    if len(a)==4:vec/=np.linalg.norm(vec)
    overrides.setdefault(c['target']['node'],{})[c['target']['path']]=vec
 nodes=j['nodes']
 def mat(i):
    p=next((k for k,m in enumerate(nodes) if i in m.get('children',[])),None)
    tr=nodes[i]|overrides.get(i,{})
    m=np.eye(4);m[:3,3]=tr.get('translation',[0]*3)
    m[:3,:3]=quat(tr.get('rotation',[0,0,0,1]))*np.array(tr.get('scale',[1]*3))
    return m if p is None else mat(p)@m
 rot=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1.]])
 return {nodes[i]['name']:rot@mat(i)@ib.reshape(4,4).T@rot.T for i,ib in zip(j['skins'][0]['joints'],acc(10))}
if __name__=='__main__':
 for name,fr in [('wait',26),('air',6),('lean',31),('stunt',12),('cheer',8)]:
    m=pose(name,fr);print(name)
    for s,n in [(-1,'L'),(1,'R')]:
        for b,p in [('fore',[s*.337,-.42,.977,1]),('shin',[s*.206,.203,.411,1])]:
          print(b+n,(m[b+n]@p)[:3].round(3),'target',(m['fork' if b=='fore' else 'frame']@p)[:3].round(3))
