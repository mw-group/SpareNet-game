"""Short-range ink wash, sampled on the posed mesh in Blender.
Use the visible side even on open cloth and darken overlap and fold valleys.
"""
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from carve import *
import subprocess
def occlude(skins):
    f=pose('stay',0)
    points=[];indices=[];charts=[];tags=[]
    for m in skins:
        p=np.einsum('ij,jkl,il->ik',m.weights,f.palette(bones),m.pos)
        indices+= (np.array(m.F)+len(points)).tolist()
        points+=p.tolist()
        charts+=[np.array(u) for u in m.U]
        tags+=m.tags
    tree=BVHTree.FromPolygons(points,indices,all_triangles=True)
    N=314
    buf=np.zeros((N,N))
    side=np.array(points)
    dirs=[Vector((cos(i*2.3999)*sqrt(1-z*z),sin(i*2.3999)*sqrt(1-z*z),z)) for i in range(42) for z in [(i+.5)/21-1]]
    import json
    specs=json.load(open('tmp/layout.json'))
    for j,face in enumerate(indices):
        tag=tags[j]
        if tag.startswith(('cord','knuckle','key','earend')):continue
        x,y,w,h,r=specs[tag]
        a=charts[j]*[w,h]
        if r:a=a[:,::-1]
        a=(a+[x,y])*N/1024
        l,b=np.floor(a.min(0)).astype(int)
        u,t=np.ceil(a.max(0)).astype(int)
        Y,X=np.mgrid[b:t,l:u]
        coords=np.stack([X.ravel()+.5,Y.ravel()+.5],axis=1)
        bc=(coords-a[0])@np.linalg.inv(a[1:]-a[:1])
        bc=np.column_stack((1-bc.sum(1),bc))
        valid=bc.min(1)>=0
        if not valid.any():continue
        tri=side[face]
        n=Vector(unit(np.cross(tri[1]-tri[0],tri[2]-tri[0])))
        rays=[(d,d.dot(n)) for d in dirs if d.dot(n)>.04]
        total=sum(w for d,w in rays)
        mult=.57
        if tag.startswith(('revere','teacup','handle','knob','spoon','thimble','key','bell','label','pawn')):mult=.12
        if tag in ('mask','pate','occiput','neck','jaw') or tag.startswith(('ear','temple')):mult=.18
        if tag.startswith(('sleeve','trouser','wrist','palm','thumb','fist','index','oxford')):mult=.26
        for loc,pt in zip(coords[valid],bc[valid]@tri):
            origin=Vector(pt)+n*.0022
            ao=0.
            for d,weight in rays:
                _,_,k,dist=tree.ray_cast(origin,d,.112)
                if dist is not None and k!=j:
                    ao+=weight*(1-dist/.112)**1.2
            buf[int(loc[1]),int(loc[0])]=min(.61,ao*mult/total)
    np.save('tmp/occlusion.npy',np.uint8(np.clip(buf*255,0,255)))
    subprocess.run(['python3','ink.py','bake'],check=True)
