import bpy,bmesh
import form as g
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import os,math,rig
import numpy as np
from collections import Counter
# u,v are material coordinates on garment. Allocate space in proportion to view importance.
boxes={
'curl':(907,828,1019,1019,0,1,[0,34,75,110,140,162,179,191]),
'turn':(676,916,721,1019,0,1,[0,32,57,78,94,103]),
'face':(5,5,357,313,-8,8,[0,14,40,67,93,105,119,136,155,178,202,226,252,280,308]),
'hair':(5,323,357,430,0,12,[0,10,23,49,76,96,107]),
'coat':(367,5,1019,430,-12,12,[0,14,23,76,133,193,202,234,244,282,323,351,376,387,402,425]),
'hat':(5,440,559,642,0,1,[0,31,58,67,97,132,148,169,189,202]),
'armL':(5,652,277,850,0,1,[0,35,55,81,95,111,123,148,157,184,191,198]),
'armR':(287,652,559,850,0,1,[0,35,55,81,95,111,123,148,157,184,191,198]),
'legL':(569,440,789,670,0,1,[0,17,24,42,59,85,103,151,161,170,186,201,220,230]),
'legR':(799,440,1019,670,0,1,[0,17,24,42,59,85,103,151,161,170,186,201,220,230]),
'palmL':(5,860,162,1019,0,1,[0,29,63,97,128,146,153,165]),
'palmR':(172,860,329,1019,0,1,[0,29,63,97,128,146,153,165]),
'thumbL':(339,860,409,938,0,1,[0,31,58,72,84]),
'thumbR':(339,948,409,1019,0,1,[0,28,52,65,77]),
'tube':(569,680,721,906,0,1,[0,34,52,89,101,190,211,226]),
'earL':(731,680,820,818),'earR':(830,680,919,818),
'silver':(929,680,1019,818,0,1,[0,41,73,103,126,138]),
'soleL':(731,828,809,1019),'soleR':(819,828,897,1019),
'neck':(419,860,559,914),'keeper':(524,924,558,953,0,4,[0,29]),'crown':(419,924,514,1019),
'glass':(569,916,666,1019),'tab':(525,964,558,1019)
}
def coords(t,u,v):
    x,y,b,c,*q=boxes[t]
    if q:
        lo,hi,ys=q
        return x+(b-x)*(u-lo)/(hi-lo),c-np.interp(v,np.arange(len(ys)),ys)
    return x+u*(b-x),c-v*(c-y)
def model(arm):
    bm=bmesh.new()
    layer=bm.faces.layers.int.new('cloth')
    uv=bm.loops.layers.uv.new('UVMap')
    weights=bm.verts.layers.deform.new()
    vs=[bm.verts.new(Vector(p)*.001) for p in g.P]
    for f,t,r in zip(g.F,g.T,g.UV):
        p=bm.faces.new([vs[k] for k in f])
        p[layer]=list(boxes).index(t)
        for l,(u,v) in zip(p.loops,r):
            x,y=coords(t,u,v)
            l[uv].uv=(x/1024,1-y/1024)
    obj=bpy.data.objects.new('body',bpy.data.meshes.new('body'))
    bpy.context.collection.objects.link(obj)
    groups={b.name:obj.vertex_groups.new(name=b.name).index for b in arm.data.bones}
    for v,w in zip(vs,g.W):
        if not v.link_edges:bm.verts.remove(v);continue
        for key,value in w.items():
            if value>.0001:v[weights][groups[key]]=value
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.normal_update()
    for f in bm.faces:f.smooth=True
    print('nonmanifold',sum(not e.is_manifold for e in bm.edges),'short edges',Counter(list(boxes)[e.link_faces[0][layer]] for e in bm.edges if e.calc_length()<.0099))
    bm.to_mesh(obj.data);bm.free()
    obj.data.update()
    rig.bind(obj,arm);bpy.context.view_layer.update()
    return obj
def hits(obj,arm,save=False):
    tags=[list(boxes)[l.value] for l in obj.data.attributes['cloth'].data]
    polys=[list(p.vertices) for p in obj.data.polygons]
    d=bpy.context.evaluated_depsgraph_get()
    for ac in [None,'idle','talk','wave']:
        collision=Counter();examples={}
        for t in (range(1,int(bpy.data.actions[ac].frame_range[1])+1,1) if ac else [1]):
            rig.action(arm,ac,t)
            pts=[v.co.copy() for v in obj.evaluated_get(d).data.vertices]
            tree=BVHTree.FromPolygons(pts,polys,all_triangles=True)
            for i,j in tree.overlap(tree):
                if i>=j or not set(polys[i]).isdisjoint(polys[j]):continue
                pair=tags[i],tags[j];collision[pair]+=1
                examples[pair]=(i,j,np.rint(np.array([pts[k][:] for k in polys[i]]).mean(0)*1000).astype(int).tolist())
        print("intersections",ac,collision)
        assert not collision,examples
    rig.action(arm,None,1)
def strain(obj,arm):
    mesh=obj.data
    d=bpy.context.evaluated_depsgraph_get()
    def evalmesh():
        return np.array([v.co[:] for v in obj.evaluated_get(d).data.vertices])
    v=evalmesh()
    a,b=np.asarray([e.vertices[:] for e in mesh.edges]).T
    ps=np.array([p.vertices[:] for p in mesh.polygons])
    def metrics(p):
        f=p[ps]
        return np.linalg.norm(p[a]-p[b],axis=1),np.linalg.norm(np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0]),axis=1)
    rest=metrics(v)
    for ac in ['idle','talk','wave']:
        A=[];B=[]
        for t in range(1,int(bpy.data.actions[ac].frame_range[1])+1,3):
            rig.action(arm,ac,t)
            L,Q=metrics(evalmesh())
            A.append(L/rest[0]);B.append(Q/rest[1])
        for which,scores in enumerate((np.min(A,axis=0),np.max(A,axis=0))):
            idx=np.argsort(scores)[:3] if which==0 else np.argsort(-scores)[:3]
            print('edge',ac,[(round(float(scores[i]),2),[a[i].item(),b[i].item()],np.rint(v[[a[i],b[i]]]*1000).astype(int).tolist()) for i in idx])
        sq=np.min(B,axis=0)
        print('area',ac,[(round(float(sq[i]),2),i,g.T[i]) for i in np.argsort(sq)[:4]])
    rig.action(arm,None,1)
