"""Fit the clasping stems, flower cups and small accessories to one another."""
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import defaultdict
def index(m):
    batches=defaultdict(list)
    for f,_,_,_,label in m.f:
        batches[label if label!='fold' else 'paper'].append(f)
    return {k:np.array(v) for k,v in batches.items()}

def stats(m):
    p=np.array(m.p)
    parts=index(m)
    print('body dimensions',p.min(0),p.max(0),np.ptp(p,0))
    for lab,f in parts.items():
        if lab=='paper':continue
        target=[];nearL=[]
        for l2,g in parts.items():
            if lab==l2:continue
            if np.any(np.ptp(p[f],(0,1))+np.ptp(p[g],(0,1))+.08<np.ptp(p[np.r_[f,g]],(0,1))):continue
            tree=BVHTree.FromPolygons(p,g,all_triangles=True)
            d=np.array([tree.find_nearest(p[v])[-1] for v in np.unique(f)])
            nearL.append((round(min(d),4),l2))
        print(lab,sorted(nearL)[:4])

def separate(p,tri,obstacle,direction,base=.005):
    tree=BVHTree.FromPolygons(p,obstacle,all_triangles=True)
    ut=np.unique(tri)
    for i in range(100):
        hits=tree.overlap(BVHTree.FromPolygons(p,tri,all_triangles=True))
        if not hits:break
        ix=np.unique(tri[[j for a,j in hits]])
        if callable(direction):
            vec=direction(p[ix])
        else:vec=np.array(direction)
        p[ix]+=base*vec
    else:print('residual',ix)
def arrange(p,idx,obstacle,desired,options=(),margin=.002):
    # Move an intact leaf or letter into contact without flattening it.
    tree=BVHTree.FromPolygons(p,obstacle,all_triangles=True)
    use=np.unique(idx);q=p[use].copy()
    def hit(a):
        p[use]=q+a
        return bool(tree.overlap(BVHTree.FromPolygons(p,idx,all_triangles=True)))
    inside=hit(np.zeros(3))
    goal=None
    for di in [desired,*options]:
        unit=np.array(di)/np.linalg.norm(di)*(1 if inside else -1)
        for h in np.arange(.01,.34,.01):
            if goal is not None and goal[0]<h-.01:break
            if hit(unit*h)==inside:continue
            lo=h-.01;hi=h
            for _ in range(9):
                mid=(lo+hi)*.5
                if hit(mid*unit)==inside:lo=mid
                else:hi=mid
            if goal is None or hi<goal[0]:goal=(hi,unit*((lo+hi)*.5+(margin if inside else -margin)))
            break
    if goal is None:
        p[use]=q
        print('no translation',use[0],inside)
    else:
        p[use]=q+goal[1]

def tailor(m,debug=False):
    p=np.array(m.p);pieces=index(m)
    def paper_norm(q):
        x,y,d=q.T
        # corner wrap follows the bevel at the outside of the envelope
        v=np.stack([abs(x)-1.499,abs(y)-1.05,abs(d)-np.where(d>0,.293,.212)],axis=1)
        v=np.clip(v-np.max(v,axis=1)[:,None]+.139,0,.16)*np.sign(q)
        return v/np.linalg.norm(v,axis=1)[:,None]
    def tuck(title,contacts,direction):
        separate(p,pieces[title],np.concatenate([pieces[j] for j in contacts]),direction)
    for s in [-1,1]:
        u='arch'+str(s);v='arm'+str(s)
        k=int(s==1)
        for shape in [u,v,'tail'+str(3*k),'tail'+str(1+k)]:
            tuck(shape,['paper'],paper_norm)
        tuck('tail'+str(3*k),[v],(0,-.85,-.15))
        tuck('tail'+str(1+k),[v],(0,-.93,.07))
        rose='rose'+str(k)
        tuck(rose,[u,'paper'],(0,0,1))
        arrange(p,pieces[rose],np.concatenate([pieces[u],pieces['paper']]),(0,0,1),margin=.0035)
    tuck('arm-1',['arm1'],(0,-.45,.94))
    arrange(p,pieces['billet'],pieces['arm-1'],(0,0,-1))
    for s in [-1,1]:
        u='arch'+str(s);v='arm'+str(s);k=int(s==1)
        rose='rose'+str(k)
        obstacles=np.concatenate([pieces[j] for j in [rose,u,'arm1','arm-1','billet','paper']])
        for i,di in enumerate([(s,-.2,0),(-s,.61,.2),(s,0,-.6),(s,0,0),(0,-1,.15),(0,-1,0),(0,1,0),(.22*s,1,0)]):
            name='leaf'+str(10*k+i)
            arrange(p,pieces[name],obstacles,di,[(0,0,-1),(0,0,1),(-s,0,0),(s,0,0),(0,1,0),(0,-1,0)],.003)
    for tag,ids in pieces.items():
        before=np.array(m.p)[ids]
        delta=np.linalg.norm(p[ids]-before,axis=2)
        if delta.max()>.125:print('tuck',tag,delta.max())
        if debug and tag in ("arch1","rose1","leaf3","leaf14"):
            for j in np.unique(ids):
                if np.linalg.norm(p[j]-m.p[j])>.051:print(tag,j,m.p[j].round(2),p[j].round(2))
    p[:,0]-=np.sign(p[:,0])*.165*np.maximum(abs(p[:,0])-1.52,0)
    p[:,1]-=.092*np.maximum(p[:,1]-1.08,0)
    for s in [-1,1]:
        u='arch'+str(s);v='arm'+str(s)
        tuck(u,['paper'],paper_norm)
        tuck(v,['paper'],paper_norm)
    m.p=list(p)
    if debug:stats(m)
def motion(arm,obs,models):
    import bpy,rig
    from collections import Counter
    deps=bpy.context.evaluated_depsgraph_get()
    m=models[0];o=obs[0];me=o.data
    edges=np.array([list(e.vertices) for e in me.edges])
    def verts(obj):
        a=np.empty(len(obj.data.vertices)*3,'f')
        obj.evaluated_get(deps).data.vertices.foreach_get('co',a)
        return a.reshape(-1,3)
    def edge(p):return np.linalg.norm(p[edges[:,0]]-p[edges[:,1]],axis=1)
    rig.action(arm,None,1);rest=verts(o);L=edge(rest)
    labels={i:f[-1] for f in m.f for i in f[0]};tris=np.array([f[0] for f in m.f])
    def area(pt):
        a,b,c=pt[tris].transpose(1,0,2)
        return np.linalg.norm(np.cross(b-a,c-a),axis=1)
    at=area(rest)
    print('short edges',len(np.where(L<.03)[0]),'slivers',[(m.f[i][-1],i,round(float(at[i]),7)) for i in np.where(at<.0001)[0]][:25])
    for a in bpy.data.actions:
        worst=[0];lo=[1];al=[1];contacts=Counter();floor=4
        for frame in range(1,int(a.frame_range[-1])+1):
            rig.action(arm,a.name,frame)
            v=verts(o);ratio=edge(v)/L;ar=area(v)/at
            assert np.isfinite(v).all()
            floor=min(floor,v[:,2].min())
            if ratio.max()>worst[0]:
                i=edges[ratio.argmax()]
                worst=[round(float(ratio.max()),4),labels[i[0]],frame,i.tolist()]
            if ratio.min()<lo[0]:
                i=edges[ratio.argmin()]
                lo=[round(float(ratio.min()),4),labels[i[0]],frame,i.tolist()]
            if ar.min()<al[0]:al=[round(float(ar.min()),5),m.f[ar.argmin()][-1],frame,int(ar.argmin())]
            if frame%4==1:
                tree=BVHTree.FromPolygons(v,tris,all_triangles=True)
                for i,j in tree.overlap(tree):
                    if i>=j or set(tris[i])&set(tris[j]):continue
                    l1=m.f[i][-1];l2=m.f[j][-1]
                    if l1==l2 or 'tail' in l1+l2:contacts[tuple(sorted((l1,l2)))]+=1
        print('pose',a.name,'edges',worst,lo,'area',al,'floor',round(float(floor),3),'hits',contacts)
    rig.action(arm,None,1)
def report(arm,o,m):
    import rig,bpy
    deps=bpy.context.evaluated_depsgraph_get()
    labels={i:f[-1] for f in m.f for i in f[0]}
    for a,f in [('open',1),('bow',16),('end',91)]:
        rig.action(arm,a,f)
        v=np.array([v.co[:] for v in o.evaluated_get(deps).data.vertices])
        for tag in index(m):
            q=v[[i for i,k in labels.items() if k==tag]]
            if tag.startswith('tail'):
                print('Sweep',a,tag,q[:70].reshape(-1,5,3).mean(1).round(2))
            if q[:,2].min()<-.04:print(a,tag,'floor',round(float(q[:,2].min()),3))
    rig.action(arm,None,1)

def gap(ms):
    main=ms[0]
    paper=BVHTree.FromPolygons(main.p,[f[0] for f in main.f],all_triangles=True)
    for wax in ms[1:]:
        hits=paper.overlap(BVHTree.FromPolygons(wax.p,[f[0] for f in wax.f],all_triangles=True))
        ds=[]
        for shell in wax.shells:
            ds.append(round(min(paper.find_nearest(wax.p[v])[-1] for i in shell for v in wax.f[i][0]),4))
        print('wax & paper',wax.name,len(hits),'dist',ds)
        assert not hits
def fit_wax(ms):
    for wax in ms[1:]:
        n=len(ms[0].p)
        p=np.r_[ms[0].p,wax.p]
        target=index(ms[0])['paper']
        for shell in wax.shells:
            tri=n+np.array([wax.f[i][0] for i in shell])
            arrange(p,tri,target,(0,0,1),margin=.001)
        wax.p=list(p[n:])
