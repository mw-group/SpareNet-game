import bpy,os,bmesh,math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import sculpture as S,rig
from collections import Counter
def fade(x,a,b):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def skin(i):
    x,y,z=S.P[i]
    if i in S.locks and S.locks[i]=='body':return {'body':1}
    if i in S.locks and S.locks[i]=='tail':return {'tail':.41,'body':.59}
    head=.83*fade(y,-.475,-1.161)
    head=head*(1-.56*fade(z,1.,1.3))+.56*fade(z,1.,1.3)*.53*fade(y,-.568,-.913)
    if z<.64:
        head*=1-.82*fade(.64-z,0,.235)*fade(y,-1.12,-.65)
    jaw=fade(.6-z,-.012,.153)*fade(y,-.759,-1.068)*.38
    w={'body':1-head,'head':head*(1-jaw),'jaw':jaw*head}
    if i in S.attaches:
        name,k=S.attaches[i]
        fac=[.29,.44,.55,.60,.63,.66,.67,.68,.68,.68,.68][k+1]
        if k==-1:fac*=.53+.47*fade(z,.64,.36)
        shin=fade(z,.52,.183)
        # Let the floor anchor carry part of the sole during the deep crouch
        floor=.218*fade(z,.33,.018)
        w={'body':1-fac-floor,'leg'+name:fac*(1-shin),'shin'+name:fac*shin,'root':floor}
    elif z<.68 and abs(x)>.098:
        fore=y<.1
        cx=.285 if fore else .265;cy=-.37 if fore else .57
        fac=.26*fade(z,.68,.4)*fade(abs(y-cy),.445,.25)*fade(abs(x),.10,.23)
        name=('F' if fore else 'B')+('R' if x>0 else 'L')
        w={k:v*(1-fac) for k,v in w.items()}
        w['leg'+name]=fac
    if y>.89:w={'body':1-.33*fade(y,.904,.997),'tail':.33*fade(y,.904,.997)}
    return w
def build(arm,shield=False):
    tris=[(t,f) for t,f in S.F if t.startswith('ice')==shield]
    tags=[t for t,f in tris]
    ids=sorted({v for t,f in tris for v in f})
    idx={x:i for i,x in enumerate(ids)}
    me=bpy.data.meshes.new('shield' if shield else 'boar')
    me.from_pydata([S.P[x] for x in ids],[],[[idx[x] for x in f] for t,f in tris]);me.update()
    ob=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(ob)
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.normal_update()
    if shield and sum(f.normal.z*f.calc_area() for f in bm.faces)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    for e in bm.edges:
        a,b=[ids[v.index] for v in e.verts]
        t={tags[f.index] for f in e.link_faces}
        if len(t)>1 or tuple(sorted((a,b))) in S.cut:e.seam=True
        if len(t)==1 and 'flank' in t and abs(S.P[a][0])+abs(S.P[b][0])<.001:e.seam=True
        if 'bridge' in t and max(S.P[a][2],S.P[b][2])<.59 and abs(S.P[a][0])+abs(S.P[b][0])<.001:e.seam=True
    bm.to_mesh(me);bm.free()
    for p,t in zip(me.polygons,tags):
        p.use_smooth=not shield
        p.material_index={'tusk':2,'eyes':1}.get(t,0)
    groups={b.name:ob.vertex_groups.new(name=b.name) for b in arm.data.bones}
    for j,i in enumerate(ids):
        for k,v in skin(i).items():
            if v>.0001:groups[k].add([j],v,'REPLACE')
    rig.bind(ob,arm)
    return ob,tags,ids
def test(data):
    ob,tags,ids=data
    me=ob.data;bm=bmesh.new();bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    tree=BVHTree.FromBMesh(bm)
    hits=Counter();near=Counter();short=Counter()
    log=[]
    for i,j in tree.overlap(tree):
        if j<=i:continue
        if set(bm.faces[i].verts)&set(bm.faces[j].verts):continue
        hits[tags[i],tags[j]]+=1;log.append((tags[i],tags[j],[ids[v.index] for v in bm.faces[i].verts],[ids[v.index] for v in bm.faces[j].verts]))
    for v in bm.verts:
        for p,n,i,d in tree.find_nearest_range(v.co,.006):
            f=bm.faces[i]
            if v in f.verts or n.dot(v.normal)<.65:continue
            if any(vert in f.verts for e in v.link_edges for vert in e.verts):continue
            near[tags[v.link_faces[0].index],tags[i]]+=1
    for e in bm.edges:
        if e.calc_length()<.014:short[tags[e.link_faces[0].index]]+=1
    print(ob.name,len(ids),len(tags),'hits',hits,'tight',near,'short',short,'bounds',np.round(ob.dimensions[:],3))
    open('tmp/'+ob.name+'-cross','w').write('\n'.join(map(str,log)))
    bm.free()
def unwrap(obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o,tags,ids in obs:
        o.select_set(True)
        o.data.uv_layers.new()
    bpy.context.view_layer.objects.active=obs[0][0]
    def edit():
        bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT')
    edit()
    bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.001)
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode='OBJECT')
    for o,tags,ids in obs:
        uv=o.data.uv_layers.active.data
        for p,t in zip(o.data.polygons,tags):
            w={'mask':1.48,'eyes':1.82,'temple':1.22,'pad':1.42,'rose':1.55,'ear':1.25,'tusk':1.22,'sole':.55,'limb':.89,'curl':.85}.get(t,1.)
            for k in p.loop_indices:uv[k].uv*=w
    edit()
    bpy.ops.uv.pack_islands(rotate=True,rotate_method='ANY',shape_method='CONCAVE',margin_method='FRACTION',margin=.005)
    bpy.ops.object.mode_set(mode='OBJECT')
    for o,tags,ids in obs:
        me=o.data;uv=np.array([t.uv[:] for t in me.uv_layers.active.data]).reshape(-1,3,2)*1024
        det=np.linalg.det(uv[:,1:]-uv[:,0:1])
        print('UV occupied',round(abs(det).sum()*.5/1024**2,3),'flips',Counter(t for t,d in zip(tags,det) if d<0),'tiny',Counter(t for t,d in zip(tags,det) if abs(d)<5))
