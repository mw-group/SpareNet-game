exec(Path('clearance.py').read_text())
from mathutils.bvhtree import BVHTree
def audit(o):
    me=o.data
    P=np.array([tuple(v.co) for v in me.vertices])
    F=np.array([tuple(t.vertices) for t in me.loop_triangles])
    uv=np.array([tuple(v.uv) for v in me.uv_layers.active.data])*4096
    T=uv[np.array([tuple(t.loops) for t in me.loop_triangles])]
    xyz=P[F]
    area=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)*.5
    a=T[:,1]-T[:,0];b=T[:,2]-T[:,0]
    px=np.abs(a[:,0]*b[:,1]-b[:,0]*a[:,1])*.5
    print(o.name, 'mean density', round(np.sqrt(px.sum()/area.sum())/100,2),'UV bounds',np.round([np.min(uv),np.max(uv)],2),'degenerate',sum(area<1e-7),sum(px<.001))
    bad=np.where(px<.001)[0]
    if len(bad)>0:print('bad uv',xyz[bad[:1]])
    lengths=np.linalg.norm(xyz-np.roll(xyz,1,axis=1),axis=2)
    print("shortest triangle edge",round(lengths.min(),5))
    zq=np.argwhere(lengths<.009999)
    if len(zq):
        x={}
        for i,j in zq:
            x.setdefault(round(lengths[i,j],4),[]).append(xyz[i,j])
        for k,v in x.items():print("short",k,len(v),np.round(v[0],4),np.round(v[-1],4))
    if area.min()<1e-9:print('BAD',xyz[area.argmin()])
    bvh=BVHTree.FromPolygons(P,F,all_triangles=True)
    hits=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(F[i])&set(F[j])]
    print('Intersections:',len(hits),np.round(np.unique([xyz[[i,j]].mean(axis=(0,1)) for i,j in hits],axis=0)[:8],3))
    if len(hits):
        for i,j in hits[:1]:print(xyz[i].round(4),xyz[j].round(4))
    if hits:print('CHECK')
    if 'verify' in args:clearance(P,F,o.name)
    assert not hits and lengths.min()>=.009998 and area.min()>1e-7 and px.min()>.001

for group in assets.values():
    for o in group:audit(o)
