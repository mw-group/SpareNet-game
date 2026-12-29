"""Transfer the high model to shared master surfaces in the orthographic chart frames."""
from mathutils.bvhtree import BVHTree
def transfer(name,bm):
    # The silhouette is represented directly by the low mesh. Sample contact rays in
    # a hemisphere around the chart normal, and a short cage ray for the fine relief.
    panels={'cabinet':('file',-.213,.213,-.171,.090,.378),
            'desk':('drawer',-.731,-.372,-.362,.124,.291333),
            'computer':('reel',-.597,-.109,-.341,1.219,1.707),
            'fume':('glass',-.621,.621,-.249,1.02,1.694),
            'board':('diagram',-.8,.8,-.030,.864,1.83)}
    if name not in panels:return
    sw,x,X,f,z,Z=panels[name];w,h=tiles[sw][2:]
    tree=BVHTree.FromBMesh(bm)
    def sample(az,r):return Vector((r*cos(az),-sqrt(1-r*r),r*sin(az)))
    rays=[sample(j*2.39996,sqrt((j+.5)/20)) for j in range(20)]
    ao=np.ones((h,w),'f');relief=np.zeros_like(ao)
    forward=Vector((0,1,0))
    for i in range(h):
        for j in range(w):
            if sw in ('glass','diagram') and min(i,h-1-i,j,w-1-j)>105:continue
            X0=x+(X-x)*j/(w-1);Z0=Z-(Z-z)*i/(h-1)
            p=Vector((X0,f-.003,Z0))
            spot,n,idx,d=tree.ray_cast(p,forward,.006)
            if d!=None and n.y<-.30:relief[i,j]=(.003-d)*w/(X-x)
            p.y=f-.001
            hit=[tree.ray_cast(p,d,.076)[3] for d in rays]
            ao[i,j]=1-.72*sum(1-t/.076 for t in hit if t!=None)/len(rays)
    if sw=='drawer':
        # Offset for the other drawer sizes in the family, no hard contour in the contact.
        ao=np.maximum(ao,.64)
    np.save('tmp/cast_'+sw+'.npy',ao)
    np.save('tmp/high_'+sw+'.npy',relief)
