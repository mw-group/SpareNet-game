import numpy as np
from readref import read
from mathutils.bvhtree import BVHTree
from mathutils import Quaternion
def motion_check(mesh,body,fs,strict=False):
    g,a,data=read('refs/rui.glb')
    joint=g['skins'][0]['joints']
    B=a(5).reshape(-1,4,4).transpose(0,2,1)
    names=[n['name'] for n in g['nodes']]
    parents={i:k for k,n in enumerate(g['nodes']) for i in n.get('children',[])}
    p=np.array([v.co[:] for v in mesh.vertices])[:,[0,2,1]]*[1,1,-1]
    weights=np.zeros((len(p),7))
    for i,v in enumerate(mesh.vertices):
        for gv in v.groups:weights[i,joint.index(names.index(body.vertex_groups[gv.group].name))]=gv.weight
    weights/=weights.sum(axis=1,keepdims=True)
    tris=np.array([t.vertices[:] for t in mesh.loop_triangles])
    tags=[fs[t.polygon_index][0] for t in mesh.loop_triangles]
    from collections import Counter
    outcomes={}
    for anim in g['animations']:
        name=anim['name']
        times=sorted(set(float(t) for s in anim['samplers'] for t in a(s['input'])[:,0]))
        if strict:times=sorted(times+[(a+b)*.5 for a,b in zip(times,times[1:])])
        if not strict and len(times)>18 and name not in ('wave','cheer'):times=times[::4]
        counts=[];which=Counter();who=set()
        for t in times:
            actions={}
            for ch in anim['channels']:
                target=ch['target']
                sm=anim['samplers'][ch['sampler']]
                ts=a(sm['input'])[:,0];vals=a(sm['output'])
                val=vals[0] if len(vals)==1 else np.array([np.interp(t,ts,v) for v in vals.T])
                if len(vals)>1 and target['path']=='rotation':
                    index=min(len(ts)-2,max(0,np.searchsorted(ts,t)-1))
                    qa,qb=vals[index:index+2]
                    amount=np.clip((t-ts[index])/(ts[index+1]-ts[index]),0,1)
                    qb=qb if qa.dot(qb)>=0 else -qb
                    theta=np.arccos(np.clip(qa.dot(qb),0,1))
                    val=qa*(1-amount)+qb*amount if theta<.002 else (qa*np.sin((1-amount)*theta)+qb*np.sin(amount*theta))/np.sin(theta)
                actions[target['node'],target['path']]=val
            bones=[]
            for idx in joint:
                node=g['nodes'][idx]
                q=actions.get((idx,'rotation'),node.get('rotation',[0,0,0,1]))
                m=np.eye(4)
                m[:3,:3]=np.array(Quaternion((q[3],*q[:3])).normalized().to_matrix())*np.array(node.get('scale',[1]*3))[None,:]
                m[:3,3]=actions.get((idx,'translation'),node.get('translation',[0]*3))
                if parents[idx] in joint:m=bones[joint.index(parents[idx])]@m
                bones.append(m)
            matrices=np.asarray(bones)@B
            sk=(weights@matrices.reshape(7,16)).reshape(-1,4,4)
            cur=np.einsum('ijk,ik->ij',sk[:,:3,:3],p)+sk[:,:3,3]
            bvh=BVHTree.FromPolygons(cur,tris,all_triangles=True)
            hits=[(i,j) for i,j in bvh.overlap(bvh) if i<j and set(tris[i]).isdisjoint(tris[j])]
            counts.append(len(hits))
            for i,j in hits:
                who.update(tris[i].tolist()+tris[j].tolist())
                which[tuple(sorted([tags[i],tags[j]]))]+=1
        print(name,len(times),'max',max(counts), 'total',sum(counts),str(which)[:170],sorted(who)[:24])
        outcomes[name]=[len(times),max(counts),sum(counts)]
    return outcomes

def proximity(mesh,fs):
    from mathutils.geometry import closest_point_on_tri,intersect_line_line
    points=[v.co.copy() for v in mesh.vertices]
    tri=mesh.loop_triangles
    faces=[list(t.vertices) for t in tri]
    bvh=BVHTree.FromPolygons(points,faces,all_triangles=True,epsilon=.004)
    close=[]
    for i,j in bvh.overlap(bvh):
        if i>=j or not set(faces[i]).isdisjoint(faces[j]) or tri[i].normal.dot(tri[j].normal)<=0: continue
        a,b=[[points[idx] for idx in f] for f in (faces[i],faces[j])]
        dist=min([(p-closest_point_on_tri(p,*b)).length for p in a]+[(p-closest_point_on_tri(p,*a)).length for p in b])
        for u,v in zip(a,a[1:]+a[:1]):
            for r,s in zip(b,b[1:]+b[:1]):
                h=intersect_line_line(u,v,r,s)
                if h is not None and (h[0]-u).dot(h[0]-v)<0 and (h[1]-r).dot(h[1]-s)<0:
                    dist=min(dist,(h[0]-h[1]).length)
        if dist<.003999:
            close.append((round(dist,5),fs[tri[i].polygon_index][0],faces[i],fs[tri[j].polygon_index][0],faces[j]))
    print('NEAR',len(close))
    for hit in sorted(close)[:23]:print(hit)
    return len(close)
