from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
def bvh(parts):
    vs=[];ft=[]
    for p in parts:
        me=bpy.data.meshes.new('contact')
        me.from_pydata(p.pos,[],p.fs);me.update()
        ft.extend([tuple(i+len(vs) for i in t.vertices) for t in me.loop_triangles])
        vs.extend(p.pos)
        bpy.data.meshes.remove(me)
    return BVHTree.FromPolygons(vs,ft,all_triangles=True)
def offset(p,v):
    p.rows=p.rows+vec(v)
    p.pos=[pt+vec(v) for pt in p.pos]
def settle(fixed,p,axis,start=.16,stop=-.11):
    tree=bvh(fixed)
    direction=vec(axis)
    def touching(d):
        offset(p,direction*d)
        found=len(tree.overlap(bvh([p])))>0
        offset(p,-direction*d)
        return found
    assert not touching(start),(p.key,'already embedded')
    for v in np.arange(start-.005,stop,-.005):
        if touching(v):break
    else:raise ValueError('cannot fit '+p.key)
    a,b=v,v+.005
    for i in range(12):
        mid=(a+b)*.5
        if touching(mid):a=mid
        else:b=mid
    offset(p,direction*(b+.00005))
    log('seated',p.key,round(b,4))
def fit_rim(p,i,fixed,d):
    b=bvh([fixed])
    idx=i if i>=0 else len(p.rows)+i
    for j,v in enumerate(p.rows[i]):
        pt=Vector(v)-Vector(d)*.09
        hit,n,ind,dist=b.ray_cast(pt,Vector(d),.20)
        if hit is None:print('rim missed',p.key,j);continue
        p.rows[i,j]=vec(hit)+vec(d)*.0004
        p.pos[idx*p.n+j]=p.rows[i,j].copy()
def fit():
    pole,cloth=assets['flag'].parts
    fit_rim(cloth,0,pole,(-1,0,0))
    arch,f,b,banner=assets['arch'].parts
    for r,sign in [(f,-1),(b,1)]:
        settle([arch],r,(0,sign,0),.22)

    settle([f],banner,(0,-1,0),.31,-.249)
    post,light,wreath=assets['lamp'].parts
    seat,*legs=assets['bench'].parts

    pit=assets['fire'].parts
    for j in range(9,12):settle(pit[:j],pit[j],(0,0,1))
    sled=assets['sledge'].parts
    for j in [1,2,4,5]:
        fit_rim(sled[j],0,sled[0 if j<3 else 3],(0,0,-1))
        fit_rim(sled[j],-1,sled[6],(0,0,1))
    fit_rim(sled[-1],0,sled[0],(-1,0,0))
    fit_rim(sled[-1],-1,sled[3],(1,0,0))
    cord,*flags=assets['bunting'].parts
    for p in flags:settle([cord],p,(0,0,-1),.058)
fit()
