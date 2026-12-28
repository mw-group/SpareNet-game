import numpy as np
import bpy
import collections
from mathutils.bvhtree import BVHTree
def evaluate(models,objects,rig,action):
    # Brute force the possible tight spots, then check distances between non-neighbours.
    fs=[]; keys=[];count=0
    for m,obj in zip(models,objects):
        fs.extend([[count+i for i in face.vertices] for face in obj.data.polygons])
        keys.extend(k for k,f in m.faces)
        count+=len(m.xyz)
    f=np.array(fs)
    def metrics(xyz):
        a,b,c=xyz[f].transpose(1,0,2)
        n=np.cross(b-a,c-a)
        length=np.linalg.norm(n,axis=1)
        return n/length[:,None],length
    rxyz=np.concatenate([m.xyz for m in models])
    _,area=metrics(rxyz)
    edges=np.concatenate([f[:,[i,(i+1)%3]] for i in range(3)])
    def lengths(xyz):
        return np.linalg.norm(xyz[edges[:,0]]-xyz[edges[:,1]],axis=1)
    lengths0=lengths(rxyz)
    print('min edge',lengths0.min())
    print('skin sums', min(sum(w.values()) for m in models for w in m.skin),max(len(w) for m in models for w in m.skin))
    gap={}
    areas=[];le=[]
    def edges_nearby(xyz,n,label):
        # Edge-edge candidates with both projections interior to their segments.
        # Endpoint and edge-face minima are covered by the vertex check below.
        lo=xyz[f].min(1)
        hi=xyz[f].max(1)+.004001
        order=np.argsort(lo[:,0])
        count=np.searchsorted(lo[order,0],hi[order,0])-np.arange(len(f))-1
        count=np.maximum(0,count)
        starts=count.cumsum()-count
        p=np.repeat(np.arange(len(f)),count)
        q=p+np.arange(len(p))+1-starts[p]
        a,b=order[p],order[q]
        for i in (1,2):
            ok=(hi[a,i]>lo[b,i]) & (hi[b,i]>lo[a,i])
            a,b=a[ok],b[ok]
        mask=(n[a]*n[b]).sum(1)>.6
        for j in range(3):mask &= (f[a,j,None]!=f[b]).all(1)
        a,b=a[mask],b[mask]
        for i in range(3):
            for j in range(3):
                A=xyz[f[a,i]];B=xyz[f[b,j]]
                u=xyz[f[a,(i+1)%3]]-A;v=xyz[f[b,(j+1)%3]]-B
                N=np.cross(u,v)
                d=(N*N).sum(1)+1e-35
                sa=(np.cross(B-A,v)*N).sum(1)/d
                sb=(np.cross(B-A,u)*N).sum(1)/d
                valid=(sa>0)&(sa<1)&(sb>0)&(sb<1)
                dist=abs(((B-A)*N).sum(1))/np.sqrt(d)
                for k in np.where(valid&(dist<.004))[0]:
                    key=(keys[a[k]],keys[b[k]])
                    if key not in gap or gap[key][0]>dist[k]:
                        gap[key]=(dist[k],label,a[k],b[k])
    
    def test(label):
        bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get()
        xyz=np.array([v.co[:] for o in objects for v in o.evaluated_get(dg).data.vertices])
        n,ar=metrics(xyz)
        areas.append((min(ar/area),label,keys[(ar/area).argmin()]))
        len1=lengths(xyz)
        le.append((min(len1/lengths0),label,keys[(len1/lengths0).argmin()%len(keys)]))
        bvh=BVHTree.FromPolygons(xyz,fs,all_triangles=True)
        bad=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(fs[i])&set(fs[j])]
        if bad: print('intersections',label,collections.Counter((keys[i],keys[j]) for i,j in bad))
        assert not bad
        edges_nearby(xyz,n,label)
        for i,p in enumerate(xyz):
            for q,normal,j,d in bvh.find_nearest_range(p,.004):
                if i in fs[j]: continue
                sel=n[np.unique(np.where(f==i)[0])]
                dot=(sel@n[j]).max()
                if dot>.6:
                    k=keys[np.where(f==i)[0][0]],keys[j]
                    if k not in gap or gap[k][0]>d:gap[k]=d,label,i,j,dot
    rig.data.pose_position='REST'
    test('rest')
    rig.data.pose_position='POSE'
    for act in bpy.data.actions:
        for t in range(1,int(act.frame_range[1])+1):
            action(rig,act.name,t)
            test(act.name+str(t))
            if t<act.frame_range[1]:
                bpy.context.scene.frame_set(t,subframe=.5)
                test(act.name+str(t+.5))
    rig.data.pose_position='REST'
    print('Poses checked',len(areas))
    print('min area ratio',min(areas),'min length ratio',min(le))
    print('nearby',gap)
    assert not gap
    assert min(areas)[0]>.1
    assert min(lengths0)>.008
