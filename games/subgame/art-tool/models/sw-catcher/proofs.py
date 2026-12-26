from control import *
from collections import Counter
from mathutils.bvhtree import BVHTree
import bpy
import sculpture as m
def state(me):
    P=np.array([v.co[:] for v in me.vertices]);F=np.array([p.vertices[:] for p in me.polygons])
    W=np.array([[m.W[i].get(n,0) for n in B] for i in m.orig])
    assert max(abs(W.sum(1)-1))<1e-5
    return P,W,F
def inspect(me):
    P,W,F=state(me)
    names=np.array([m.tags[a.value] for a in me.attributes['section'].data])
    print('skin bounds',P.min(0),P.max(0))
    fs=F.tolist();sets=[set(f) for f in fs]
    def hits(Q):
        t=BVHTree.FromPolygons(Q.tolist(),fs,all_triangles=True)
        return [(i,j) for i,j in t.overlap(t) if i<j and not sets[i]&sets[j]]
    for name in [*trials,*motions]:
        ct=Counter();height=[];problem=Counter()
        frames=[trial(name)] if name in trials else [motions[name][0](t) for t in range(motions[name][1])]
        for p in frames:
            Q=p.skin(P,W)
            for i,j in hits(Q):
                ct[(str(names[i]),str(names[j]))]+=1
                problem[(tuple(fs[i]),tuple(fs[j]))]+=1
            height.append(Q[:,2].min())
        print(name,'intersections',sum(ct.values()),len(frames),'ground',round(min(height),4),ct.most_common(8),problem.most_common(2))
def gallery(me,sc,render):
    P,W,F=state(me)
    def shoot(name,p,angle,elev=0,wide=760,high=900,center=None,width=None,top=False):
        Q=P if p is None else p.skin(P,W)
        me.vertices.foreach_set('co',Q.astype('f').ravel());me.update()
        look=rz(angle)@rx(-elev)
        rng=Q@look
        mid=(rng.min(0)+rng.max(0))/2
        if center is None:center=look@mid
        if width is None:width=max(np.ptp(rng[:,0]),np.ptp(rng[:,2])*wide/high)*1.1
        if top:
            render(sc,name,center,vec(center[0],center[1]-.001,6),wide,high,width,True)
        else:render(sc,name,center,center+look@(-Y)*6,wide,high,width)
    for d in (3,10):
        render(sc,'distance'+str(d),vec(0,0,.986),vec(0,-d,.986),880,940,2.23*d/3,True)
    for j,a in enumerate((0,90,-90,180,-36)):
        shoot('turn'+str(j),None,a,6 if j==4 else 0,1000,1200,width=1.81)
    shoot('portrait',None,0,89.99,800,800,vec(0,.04,1.82),.416)
    shoot('palms',None,-10,21,780,780,vec(.58,-.295,.204),.564)
    shoot('high',None,0,89.99,1050,720,vec(0,0,1),1.79,True)
    shoot('highwalk',walk(3),0,89.99,1000,1000,vec(0,-.5,1),2.46,True)
    for name in trials:
        p=trial(name);ang,elev={'leap':(73,17),'prone':(-62,44),'reach':(-10,4),'hug':(-26,14),'look':(65,16)}[name]
        shoot(name,p,ang,elev,900,920)
        shoot(name+'2',p,125,0,580,720)
        shoot(name+'up',p,0,89.99,700,700,width={'reach':1.65,'hug':1.44,'look':2.07,'prone':2.18,'leap':3.45}[name],top=True)
    for name,(fn,period) in motions.items():
        for i in range(10):
            p=fn(i*period/10)
            if name=='walk':
                shoot(name+str(i),p,63,7,510,650,vec(0,-.596,.96),2.32)
                shoot(name+'up'+str(i),p,0,89.99,510,680,vec(0,-.49,1),1.96,True)
            else:
                shoot(name+str(i),p,-9,10,510,650,vec(0,0,1),1.90)
                shoot(name+'up'+str(i),p,0,89.99,510,360,vec(0,-.10,1),1.85,True)
    me.vertices.foreach_set('co',P.astype('f').ravel());me.update()

def orbit(sc,render):
    for a in (45,90,135,-45,-90,-135):
        for d in (3,10):
            centre=vec(0,0,.98)
            render(sc,'orbit_%d_%d'%(a,d),centre,centre+rz(a)@(-Y)*d,960,1230,2.02*d/3,True)
