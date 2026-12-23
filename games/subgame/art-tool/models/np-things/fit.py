from mathutils.bvhtree import BVHTree
def geo(m):
    vs=[];fs=[]
    for obj in m.objects:
        base=len(vs)
        vs.extend(v.co*1000 for v in obj.data.vertices)
        fs.extend([base+i for i in f.vertices] for f in obj.data.polygons)
    return BVHTree.FromPolygons(vs,fs,all_triangles=True),[sum((vs[i] for i in f),Vector())/3 for f in fs]
lamp_geo,p=geo(models['np-lantern'])
hand_geo,q=geo(models['np-hand'])
hits=lamp_geo.overlap(hand_geo)
print(len(hits),'intersections on grip')
for i,j in hits[:40]:print('grip',np.round(A(p[i],float),1),np.round(A(q[j],float),1))
if "test" not in args:assert not hits
