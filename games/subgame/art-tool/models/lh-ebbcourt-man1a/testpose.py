import numpy as np,bpy
from collections import Counter
from mathutils.bvhtree import BVHTree
from deliver import pose
import model as m
def examine(e):
    obj=e.obj;mesh=obj.data
    f=np.array(m.faces)
    p=np.array(m.verts)

    def area(p):
        a,b,c=p[f].transpose(1,0,2)
        return np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5
    ref=area(p)
    def where(i):
        return m.tags[i]+str(np.round(np.mean(m.field[i],axis=0),2))
    print('Small triangles',[(where(i),round(float(ref[i]),2)) for i in ref.argsort()[:10]])
    edge=np.array([a.vertices[:] for a in mesh.edges])
    le=np.linalg.norm(p[edge[:,0]]-p[edge[:,1]],axis=1)
    print('Short edges',len(le[le<5]),p[edge[le.argsort()[:4]]])
    for ac in sorted(bpy.data.actions,key=lambda a:a.name):
        hist=Counter();low=Counter();small=1;tot=0;worst=[]
        for t in np.arange(1,round(ac.frame_range[1]/1.25)+1,1):
            me=pose(e,ac.name,t*1.25)
            x=np.empty(3*len(mesh.vertices),np.float32)
            me.vertices.foreach_get('co',x);x=x.reshape(-1,3)*1000
            ratio=area(x)/ref
            low.update([m.tags[j] for j in np.where(ratio<.20)[0]])
            if ratio.min()<small:small=ratio.min();worst=[t,where(ratio.argmin())]
            tree=BVHTree.FromPolygons(x.tolist(),m.faces,all_triangles=True)
            hits=[(i,j) for i,j in tree.overlap(tree) if j>i and not set(m.faces[i])&set(m.faces[j])]
            hist.update([(m.tags[i],m.tags[j]) for i,j in hits])
            for i,j in hits:
                if "head" not in (m.tags[i],m.tags[j]) and (m.tags[i]==m.tags[j] or m.tags[i]=="body"):print("fold",ac.name,t,where(i),where(j))
            if len(hits)>tot:
                tot=len(hits)
                with open('tmp/'+ac.name+'.txt','w') as file:
                    for i,j in hits:print(t,where(i),where(j),np.round(p[f[i]].mean(axis=0)),np.round(p[f[j]].mean(axis=0)),file=file)
            bpy.data.meshes.remove(me)
        print(ac.name,'min area',round(float(small),3),worst,'<20%',low,'hits',hist.most_common(12))
