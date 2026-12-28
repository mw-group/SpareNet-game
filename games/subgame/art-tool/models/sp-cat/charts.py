
# rectangular arc-length charts. Coordinates in atlas pixels. 12 px gutters.
charts={'face':(5,5,486,285),'nape':(503,5,516,124),'band':(503,141,516,90),
'tongue':(717,243,137,47),'mouth':(503,243,147,47),'keeper':(662,243,43,47),'cap':(5,302,520,132),'puff':(537,302,243,132),
'ear.L':(792,302,108,132),'ear.R':(912,302,107,132),
'torso':(5,446,437,210),'scarf':(454,446,565,81),'tail':(454,539,565,117),
'leg.L':(5,668,242,221),'leg.R':(259,668,242,221),
'arm.L':(513,668,247,175),'arm.R':(772,668,247,175),
'end':(5,901,185,118),'thumb.L':(202,901,144,118),'thumb.R':(358,901,143,118)}
for sn,side in enumerate(['.L','.R']):
    for n in range(3):
        charts['digit'+str(n)+side]=(513+n*173,855+sn*88,160,76)
def chart(n,uv):
    u,t=uv
    if n=='tail':u,t=t,u
    x,y,w,h=charts[n]
    return x+w*u,y+h*(1-t)
uvpx=[[chart(name,p) for p in us] for name,us in zip(regions,U)]
# Wind the cage as a whole before cutting team panels, and triangulate
# identically for UV rasterization and the exported skin.
bm=bmesh.new()
bv=[bm.verts.new(p) for p in V]
for f in F:bm.faces.new([bv[q] for q in f])
bm.verts.index_update();bm.faces.index_update()
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
bm.normal_update()
print('volume',bm.calc_volume(signed=True)/125000000)
N=np.array([tuple(q.normal) for q in bv])
from mathutils.geometry import tessellate_polygon
tri=[]
for face in bm.faces:
    fi=face.index
    ids=[q.index for q in face.verts]
    ts=tessellate_polygon([[Vector(V[i]) for i in ids]]) if len(ids)>3 else [[0,1,2]]
    for inds in ts:
        vi=[ids[q] for q in inds]
        st=[uvpx[fi][F[fi].index(q)] for q in vi]
        tri.append((regions[fi],vi,st))
bm.free()
print('triangles',len(tri))
