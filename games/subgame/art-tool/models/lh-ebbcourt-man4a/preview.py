import bpy, math
from math import pi
import numpy as np
from mathutils import Vector,Matrix
sc=bpy.context.scene
def pose(rig,source,action,frame):
    if action is not None:
        rig.data.pose_position='POSE'
        rig.animation_data.action=None
        for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
        new=bpy.data.actions[action]
        rig.animation_data.action=new
        rig.animation_data.action_slot=new.slots[0]
        sc.frame_set(frame)
    else:
        rig.data.pose_position='REST'
    bpy.context.view_layer.update()
    ob=source.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return ob.data.copy()
def snapshot(rig,source,action=None,frame=0,az=0,elev=0,x=0,z=0,size=1,width=20,align=False):
    data=pose(rig,source,action,frame)
    R=Matrix.Rotation(elev,4,'X')@Matrix.Rotation(az,4,'Z')
    ob=bpy.data.objects.new('anatomy',data);sc.collection.objects.link(ob)
    pts=np.array([(R@v.co)[:] for v in data.vertices])
    px,py,pz=((pts.max(0)+pts.min(0))/2)
    s=min(size,width/np.ptp(pts[:,0]))
    ob.matrix_world=Matrix.Translation((x-px*s,0,z-s*(pts[:,2].min() if align else pz))) @ Matrix.Scale(s,4) @ R
    return ob
def review(rig,source,camera):
    for q,names in enumerate([['cheer','run','block','spike'],['ready','pass','set','dive'],['clap','idle','glad','sad','serve']]):
        objs=[]
        for j,name in enumerate(names):
            a=bpy.data.actions[name]
            last=int(a.frame_range[1])
            times=[int(1+i*(last-1)/5) for i in range(6)]
            print(name,times)
            for i,f in enumerate(times):
                objs.append(snapshot(rig,source,name,f,az=[0,.9,0,-.72,pi,0][i],x=(i-2.5)*1.64,z=(len(names)*.5-.5-j)*2.29,width=1.58))
        camera('tmp/test'+str(q),1800,420*len(names),max(6*1.64,len(names)*2.29),(0,0,0))
        for o in objs:bpy.data.objects.remove(o,do_unlink=True)
def audit(rig,source,m):
    from mathutils.bvhtree import BVHTree
    from collections import Counter
    data=source.data
    data.calc_loop_triangles()
    tri=np.array([list(t.vertices) for t in data.loop_triangles])
    names=np.array([m.NAME[t.polygon_index] for t in data.loop_triangles])
    def area(p):
        a,b,c=p[tri.T]
        return np.linalg.norm(np.cross(b-a,c-a),axis=1)
    v=np.array(m.P)
    base=area(v)
    print('min area',base.min(),names[np.argmin(base)],tri[np.argmin(base)])
    print('min edge',min((np.linalg.norm(v[a]-v[b]),a,b) for a,b in [e.vertices for e in data.edges]))
    print('short',[(round(np.linalg.norm(v[a]-v[b]),1),a,b) for a,b in [e.vertices for e in data.edges] if np.linalg.norm(v[a]-v[b])<5.0][:20])
    fsets=[set(t) for t in tri]
    for act in [None]+[a.name for a in bpy.data.actions]:
        count=Counter();mn=1;worst=(0,0)
        for j in ([0] if act is None else range(0,int(bpy.data.actions[act].frame_range[1])+1)):
            data=pose(rig,source,act,j)
            vv=np.empty(len(v)*3,np.float32);data.vertices.foreach_get('co',vv)
            vv=vv.reshape((-1,3))*1000
            ratio=area(vv)/base
            if ratio.min()<mn:
                mn=ratio.min();idx=np.argmin(ratio);worst=(j,names[idx],tri[idx].tolist())
            bvh=BVHTree.FromPolygons(vv,tri,all_triangles=True)
            pairs=[(a,b) for a,b in bvh.overlap(bvh) if a<b and fsets[a].isdisjoint(fsets[b])]
            for a,b in pairs:count[','.join(sorted([names[a],names[b]]))]+=1
            bpy.data.meshes.remove(data)
        print(act,'min',round(mn,3),worst,'contacts',count.most_common(12))
    rig.animation_data.action=None
    rig.data.pose_position='REST'
def close(rig,ref,camera):
    ref.hide_render=True
    areas=[]
    for i,(az,t) in enumerate([(0,.02),(1.075,.09),(2.6,.2)]):
        obj=bpy.data.objects.new('close',ref.data);sc.collection.objects.link(obj)
        R=Matrix.Rotation(t,4,'X')@Matrix.Rotation(az,4,'Z')
        obj.matrix_world=Matrix.Translation(((i-1)*.568,0,0))@R@Matrix.Translation((0,0,-1.412))
        areas.append(obj)
    camera('tmp/detail',1830,820,1.69,(0,0,0))
    for obj in areas:bpy.data.objects.remove(obj,do_unlink=True)
    objs=[]
    for a,f in [('block',10)]:
        data=pose(rig,ref,a,f)
        p=data.vertices[293].co
        for i,ang in enumerate([0,1.42,2.56]):
            obj=bpy.data.objects.new('shoulders',data);sc.collection.objects.link(obj)
            obj.matrix_world=Matrix.Translation(((i-1)*.78,0,0))@Matrix.Rotation(ang,4,'Z')@Matrix.Translation((0,0,-p.z))
            objs.append(obj)
    camera('tmp/arms',1470,460,2.35,(0,0,0))
    for obj in objs:bpy.data.objects.remove(obj,do_unlink=True)
    rig.data.pose_position='REST'
def proximity(ob):
    from mathutils.geometry import closest_point_on_tri,intersect_line_line
    d=ob.data
    p=[v.co*1000 for v in d.vertices];tri=[tuple(t.vertices) for t in d.loop_triangles]
    def edges(t):
        return [(t[0],t[1]),(t[1],t[2]),(t[2],t[0])]
    near=[]
    corners=np.array(p)[np.array(tri)]
    lo=corners.min(1)
    hi=corners.max(1)
    candidates=[]
    for j in range(0,len(tri),150):
        q=hi[j:j+150]+4.001
        r=lo[j:j+150]-4.001
        pairs=(q[:,None,0]>lo[None,:,0])&(r[:,None,0]<hi[None,:,0])
        for k in (1,2):
            pairs&=(q[:,None,k]>lo[None,:,k])&(r[:,None,k]<hi[None,:,k])
        candidates+=list(zip(np.where(pairs)[0]+j,np.where(pairs)[1]))
    print('short edges',[(a,b,round((p[a]-p[b]).length,2)) for a,b in [e.vertices for e in d.edges] if (p[a]-p[b]).length<8])
    for a,b in candidates:
        if a>=b or not set(tri[a]).isdisjoint(tri[b]):continue
        if d.loop_triangles[a].normal.dot(d.loop_triangles[b].normal)<.1:continue
        s,t=tri[a],tri[b]
        p1=[p[i] for i in s];p2=[p[i] for i in t]
        ds=min((v-closest_point_on_tri(v,*p2)).length for v in p1)
        ds=min(ds,min((v-closest_point_on_tri(v,*p1)).length for v in p2))
        for u,v in edges(p1):
            for r,q in edges(p2):
                pts=intersect_line_line(u,v,r,q)
                if not pts:continue
                n,m=pts
                if (n-u).dot(n-v)<0 and (m-q).dot(m-r)<0:
                    ds=min(ds,(n-m).length)
        if ds<4.001:near.append((ds,s,t,d.loop_triangles[a].normal.dot(d.loop_triangles[b].normal)))
    print('gaps',len(near),sorted(near)[:28])
    assert not near
