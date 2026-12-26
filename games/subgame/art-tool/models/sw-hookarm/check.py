from mathutils.bvhtree import BVHTree
from collections import Counter
from rig import *
def report(meshes,pose=None,detail=False,near=False):
    faces=[];verts=[];tags=[];contact=Counter();tight=Counter()
    for m in meshes:
        faces.extend((np.array(m.faces)+len(verts)).tolist())
        P=m.V if pose is None else pose.deform(m)
        verts.extend(P.tolist())
        tags.extend([n for n,uv in m.maps])
    tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
    for i,j in tree.overlap(tree):
        if i>=j or set(faces[i])&set(faces[j]):continue
        if any(length(np.array(verts[a])-verts[b])<.01 for a in faces[i] for b in faces[j]):continue
        contact[tags[i],tags[j]]+=1
        if detail and contact[tags[i],tags[j]]<=3:print('X',i,j,tags[i],tags[j],np.round(np.array(verts)[[faces[i],faces[j]]],1).tolist())
    if near:
        f=np.array(faces)
        p=np.array(verts)[f]
        norm=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        norm/=np.linalg.norm(norm,axis=1)[:,None]
        adjacent=[set() for a in verts]
        for a,b,c in faces:
            adjacent[a].update([b,c]);adjacent[b].update([a,c]);adjacent[c].update([a,b])
        for i,face in enumerate(faces):
            for a in face:
                for q,n,j,d in tree.find_nearest_range(verts[a],5.999):
                    if adjacent[a]&set(faces[j]) or set(face)&set(faces[j]) or (np.array(n)@norm[i])<.65 or d<.001: continue
                    if any(length(np.array(verts[b])-verts[c])<.01 for b in face for c in faces[j]):continue
                    tight[tags[i],tags[j]]+=1
                    if detail and tight[tags[i],tags[j]]==1:print('close',tags[i],tags[j],i,j, np.round(verts[a]),round(d,1))
        print('tight',tight)
        assert not tight
    return contact
