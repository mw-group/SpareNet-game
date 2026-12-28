from mathutils.bvhtree import BVHTree
import bpy,numpy as np
from collections import Counter
import __main__ as app
def check():
    for name in app.models:
        app.clean()
        bpy.ops.import_scene.gltf(filepath=str(app.base/f'out/hold-{name}.glb'))
        points=[];faces=[];labels=[]
        for obj in bpy.context.selected_objects:
            k=len(points)
            points.extend([np.array(v.co)*1000 for v in obj.data.vertices])
            for p in obj.data.polygons:
                faces.append([i+k for i in p.vertices])
                labels.append(obj.name)
        positions=np.array(points)
        faces=np.array(faces)
        tree=BVHTree.FromPolygons(points,faces,all_triangles=True)
        a,b,c=positions[faces].transpose(1,0,2)
        normals=np.cross(b-a,c-a)
        normals/=np.linalg.norm(normals,axis=-1,keepdims=True)
        centers=positions[faces].mean(1)
        count=Counter()
        for k,(p,n) in enumerate(zip(centers,normals)):
            for s in [1,-1]:
                hit,n2,i,t=tree.ray_cast(p+.01*n*s,n*s,4.99)
                if i is None or i==k:continue
                if n@normals[i]>.8:
                    count[labels[k],labels[i]]+=1
                    print(labels[k],labels[i],p.round(1),round(t,2),round(n@normals[i],3),n.round(2),s,centers[i].round(2))
        print(name,count)
