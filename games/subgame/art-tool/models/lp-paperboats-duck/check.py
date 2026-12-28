from mathutils.bvhtree import BVHTree
import bpy
import numpy as np
from collections import Counter

def poses(arm):
    sc=bpy.context.scene
    arm.data.pose_position='REST'
    bpy.context.view_layer.update()
    yield 'rest',0
    arm.data.pose_position='POSE'
    ad=arm.animation_data
    for t in ad.nla_tracks:t.mute=True
    for a in bpy.data.actions:
        ad.action=None
        for b in arm.pose.bones:
            b.matrix_basis.identity()
            b.matrix_basis=b.matrix_basis.Identity(4)
        ad.action=a
        if len(a.slots):ad.action_slot=a.slots[0]
        for t in np.linspace(*a.frame_range,2*round((a.frame_range[1]-a.frame_range[0])/2.5)+1):
            sc.frame_set(int(t),subframe=float(t-int(t)))
            yield a.name,round(t,2)
    arm.data.pose_position='REST'

def check(s,arm,verbose=False):
    me=s.me
    tris=[tuple(t.vertices) for t in me.loop_triangles]
    q=[s.reg[t.polygon_index] for t in me.loop_triangles]
    ta=np.asarray(tris)
    issues={}
    for an,tm in poses(arm):
        dg=bpy.context.evaluated_depsgraph_get()
        obj=s.ob.evaluated_get(dg)
        verts=[v.co.copy() for v in obj.data.vertices]
        b=BVHTree.FromPolygons(verts,tris,all_triangles=True)
        bad=[(i,j) for i,j in b.overlap(b) if i<j and not (set(tris[i]) & set(tris[j]))]
        for i,j in bad:
            if (i,j) not in issues:issues[i,j]=[]
            issues[i,j].append((an,tm))
        if an=='rest':
            vs=np.array(verts)
            d=np.linalg.norm(vs[:,None]-vs[None,:],axis=-1)+np.eye(len(vs))*20
            print('bounds',vs.min(axis=0),vs.max(axis=0),'closest points',d.min(),np.unravel_index(d.argmin(),d.shape))
            p=vs[ta]
            e=np.roll(p,-1,axis=1)-p
            n=np.cross(e[:,0],e[:,1])
            h=np.linalg.norm(n,axis=1)/np.linalg.norm(e,axis=2).max(axis=1)
            print('short triangle alt',[(i,q[i],tris[i],round(float(h[i]),5)) for i in np.where(h<.006)[0]])
            dots=(n/np.linalg.norm(n,axis=1)[:,None]*np.array([r.normal[:] for r in me.vertices])[ta].mean(axis=1)).sum(axis=1)
            print('flipped',[(int(i),q[i],tris[i],round(float(dots[i]),3)) for i in np.where(dots<.15)[0]])
    print('collisions',len(issues),Counter((q[i],q[j]) for i,j in issues))
    for (i,j),times in list(issues.items())[:40]:
        print(q[i],tris[i],q[j],tris[j],len(times),times[0],times[-1])
    if verbose:
        with open('tmp/vertices.txt','w') as f:
            for i,v in enumerate(s.p):print(i,tuple(round(float(k),4) for k in v),{n:round(w,2) for n,w in s.w[i].items()},file=f)

def dot(a,b):return np.einsum('...i,...i->...',a,b)
def vertex_plane(t1,t2):
    # Orthogonal projections inside faces
    a,b,c=t2.transpose(1,0,2)
    n=np.cross(b-a,c-a)
    rel=t1-a[:,None,:]
    ok=np.ones(rel.shape[:2],bool)
    for k in range(3):
        side=np.cross(n,t2[:,(k+1)%3]-t2[:,k])
        ok &= dot(t1-t2[:,k:k+1],side[:,None])>=0
    return np.min(np.where(ok,dot(rel,n[:,None,:])**2/dot(n,n)[:,None],1),axis=1)
def segment_dist(t1,t2):
    a=np.repeat(t1,3,axis=1)
    b=np.tile(t2,(1,3,1))
    d=np.roll(a,-3,axis=1)-a
    e=np.roll(b,-1,axis=1)-b
    f=a-b
    de=dot(d,e)
    dd=dot(d,d)
    ee=dot(e,e)
    df=dot(d,f)
    ef=dot(e,f)
    u=np.clip((de*ef-df*ee)/np.maximum(dd*ee-de*de,1.e-25),0,1)
    v=np.clip((ef+u*de)/ee,0,1)
    u=np.clip((de*v-df)/dd,0,1)
    g=f+d*u[:,:,None]-e*v[:,:,None]
    return dot(g,g).min(axis=1)
def proximity(t,ids,pad=.004):
    lo=t.min(axis=1)
    hi=t.max(axis=1)+pad
    order=np.argsort(lo[:,0])
    left=np.arange(len(hi))
    count=np.searchsorted(lo[order,0],hi[order,0])-left-1
    i=np.repeat(left,count)
    j=i+np.arange(len(i))-np.repeat(count.cumsum()-count,count)+1
    i,j=order[i],order[j]
    valid=(lo[i,1]<hi[j,1])&(lo[j,1]<hi[i,1])&(lo[i,2]<hi[j,2])&(lo[j,2]<hi[i,2])
    i,j=i[valid],j[valid]
    distant=(ids[i,: ,None]!=ids[j,None,:]).all(axis=(1,2))
    i,j=i[distant],j[distant]
    if len(i)==0:return []
    a,b=t[i],t[j]
    n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    n/=np.linalg.norm(n,axis=1)[:,None]
    d=np.minimum(np.minimum(vertex_plane(a,b),vertex_plane(b,a)),segment_dist(a,b))
    return [(int(i[k]),int(j[k]),round(float(np.sqrt(d[k])),6),round(float(dot(n[i[k]],n[j[k]])),4)) for k in np.flatnonzero(d<pad*pad)]

def final_audit(arm,pose):
    # Test the actual triangulated export, including the separate wake.
    meshes=[bpy.data.objects[n] for n in ['soft','ring-light']]
    tris=[]
    unique=[]
    for o in meshes:
        offset=len(unique)
        unique.extend([v.co[:] for v in o.data.vertices])
        tris.extend([[p+offset for p in t.vertices] for t in o.data.loop_triangles])
    ta=np.array(tris)
    _,ids=np.unique(np.array(unique),axis=0,return_inverse=True)
    ids=ids.ravel()[ta]
    problems={}
    near={}
    calls=0
    for name,end in [(None,0),('flap',18),('swim',25)]:
        for tick in range(end*2+1):
            pose(name,tick*.5)
            dg=bpy.context.evaluated_depsgraph_get()
            vs=[v.co.copy() for o in meshes for v in o.evaluated_get(dg).data.vertices]
            tree=BVHTree.FromPolygons(vs,tris,all_triangles=True)
            for i,j in tree.overlap(tree):
                if i<j and not set(ids[i]) & set(ids[j]):problems[(i,j)]=(name,tick)
            for i,j,d,n in proximity(np.array(vs)[ta],ids):
                if (i,j) not in near or near[(i,j)][0]>d:near[(i,j)]=(d,n,name,tick)
            calls+=1
    print('audited poses',calls,'intersections',len(problems),list(problems.items())[:5],'near',len(near),list(near.items())[:15])
    if near:
        for p in list(near)[:3]:
            print('triangles',np.array(unique)[ta[list(p)]])
    return calls,problems,near
