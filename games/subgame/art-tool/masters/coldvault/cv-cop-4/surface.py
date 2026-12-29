"""Blender high surface, low cage, UV charts and bake samples."""
import os,time,json,math
import bpy,bmesh
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from design import *
def pack(material):
    items=[(i,x,y) for i,(_,x,y,h) in enumerate(charts) if h==material]
    items.sort(key=lambda r: -max(r[1:]))
    def try_pack(k):
        free=[(0,0,4096,4096)];out={}
        for index,x,y in items:
            w=max(10,round(x*k))+20;h=max(10,round(y*k))+20
            candidates=[(min(s-w,t-h),max(s-w,t-h),a,b) for a,b,s,t in free if w<=s and h<=t]
            if not candidates:return None
            _,__,X,Y=min(candidates)
            out[index]=[X+10,Y+10,w-20,h-20]
            nxt=[]
            for a,b,s,t in free:
                if a>=X+w or b>=Y+h or a+s<=X or b+t<=Y:nxt.append((a,b,s,t));continue
                if X>a:nxt.append((a,b,X-a,t))
                if X+w<a+s:nxt.append((X+w,b,s+a-X-w,t))
                if Y>b:nxt.append((a,b,s,Y-b))
                if Y+h<b+t:nxt.append((a,Y+h,s,t+b-Y-h))
            free=[(a,b,s,t) for a,b,s,t in set(nxt) if min(s,t)>=30 and not any(c<=a and d<=b and c+p>=a+s and d+q>=b+t and (c,d,p,q)!=(a,b,s,t) for c,d,p,q in nxt)]
        return out
    rate=4096/sqrt(sum(x*y for i,x,y in items))
    while not (out:=try_pack(rate)):rate*=.982
    print('pack',material,len(items),rate,round(sum(w*h for x,y,w,h in out.values())/4096**2,3))
    return out
def get(coll,key,count=3,dtype='f'):
    arr=np.empty(len(coll)*count,dtype);coll.foreach_get(key,arr)
    return arr.reshape((-1,count)) if count>1 else arr
def gather(mesh,level,do_ao=False):
    mesh.calc_loop_triangles()
    tri=get(mesh.loop_triangles,'loops',3,'i')
    ids=get(mesh.loops,'vertex_index',1,'i')
    vert=get(mesh.vertices,'co')*1000
    n=get(mesh.vertices,'normal')
    uv=get(mesh.uv_layers.active.data,'uv',2)
    mat=get(mesh.loop_triangles,'material_index',1,'i')
    xtra={}
    if level=='high':
        # Signed normal variation from the dense sculpt
        edges=get(mesh.edges,'vertices',2,'i')
        a,b=edges.T
        diff=vert[a]-vert[b]
        k=((n[a]-n[b])*diff).sum(1)/np.maximum(.003,np.linalg.norm(diff,axis=1))
        curv=np.bincount(edges.ravel(),np.repeat(k,2))/np.maximum(1,np.bincount(edges.ravel()))
        ao=np.ones(len(n),'f')
        if do_ao:
            t=time.time()
            tree=BVHTree.FromPolygons(vert.tolist(),ids[tri].tolist(),all_triangles=True)
            # Cosine weighted Fibonacci hemisphere with a deterministic per-vertex rotation
            samples=24 if do_ao==1 else 8
            dirs=[Vector((sqrt((j+.5)/samples)*cos(j*2.399963),sqrt((j+.5)/samples)*sin(j*2.399963),sqrt(1-(j+.5)/samples))) for j in range(samples)]
            for i,(p,no) in enumerate(zip(vert.tolist(),n.tolist())):
                up=Vector(no)
                pos=Vector(p)+up*.47
                rot=up.to_track_quat('Z','Y')
                acc=0
                for d in dirs:
                    r=tree.ray_cast(pos,rot@d,94)[3]
                    if r!=None:acc+=1/(1+r*.034)
                ao[i]-=acc/samples
            print('Occlusion rays',len(ao)*samples,time.time()-t)
        xtra=dict(ao=ao,curve=curv.astype('f'))
    else:
        mesh.calc_tangents()
        tang=get(mesh.loops,'tangent');bs=get(mesh.loops,'bitangent_sign',1)
        joints=np.zeros((len(vert),4),'u1');weight=np.zeros((len(vert),4),'f')
        for i,vt in enumerate(mesh.vertices):
            for j,g in enumerate(sorted([g for g in vt.groups if g.group<len(bodybones)],key=lambda a:-a.weight)[:4]):
                joints[i,j]=g.group;weight[i,j]=g.weight
        weight/=np.maximum(.00001,weight.sum(1,keepdims=True))
        xtra=dict(tang=tang,bs=bs,joints=joints,weight=weight)
    print(level,len(vert),len(tri))
    np.savez('tmp/'+level,vert=vert,n=n,uv=uv,ids=ids,tri=tri,mat=mat,**xtra)
def build(body,mode,revision=False):
    global bodybones
    bodybones=list(body.vertex_groups)
    me=body.data;box=pack(0)|pack(1)
    if revision:
        # Keep the samples concentrated in the face, including around the eyelids.
        layout=[(10,2816,2250,556),(10,3392,2250,298),(10,10,4076,1520),
            (10,3710,828,376),(1706,3710,84,64),(858,3710,828,376),
            (1810,3710,84,64),(10,1550,4076,1246),(2280,2816,1806,94),
            (2280,2930,1806,1156),(1914,3710,148,133)]
        box.update(dict(zip([j for j,c in enumerate(charts) if c[3]],layout)))
    layer=me.uv_layers.new(name='patterns')
    for f,(_,uv,ch) in zip(me.polygons,F):
        x,y,w,h=box[ch]
        for l,(a,b) in zip(f.loop_indices,uv):
            if revision and charts[ch][0]=='face':
                a+=.096*sin(tau*(a-.5))
            layer.data[l].uv=((x+a*w)/4096,(y+b*h)/4096)
    for tag in ['body','head']:me.materials.append(bpy.data.materials.new('game '+tag))
    for f,(_,_,ch) in zip(me.polygons,F):f.material_index=charts[ch][3]
    json.dump(dict(charts=charts,box=box,bones=[g.name for g in body.vertex_groups]),open('tmp/pages.json','w'))
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    print('Bad edges',sum(not e.is_contiguous and not e.is_boundary for e in bm.edges))
    bm.to_mesh(me);bm.free()
    bpy.context.view_layer.objects.active=body
    sub=body.modifiers.new('Tailored high','SUBSURF');sub.levels=2 if mode=='bake' else 1;sub.uv_smooth='NONE'
    dg=bpy.context.evaluated_depsgraph_get()
    hi=body.evaluated_get(dg).data
    gather(hi,'high',1 if mode=='bake' else 2)
    body.modifiers.remove(sub)
    # Relax cage toward limit surface, then pin construction edges via small adjacent loops
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.triangulate(bm,faces=[p for p in bm.faces if len(p.verts)>4])
    bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.25,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.to_mesh(me);bm.free()
    me.update()
    import fit;fit.finalize(me)
    gather(me,'low')
    if revision:
        # Decimate only above the throat. Preserve the entire border and stitch it onto
        # the approved decimated neck using its existing skinned positions.
        bm=bmesh.new();bm.from_mesh(me)
        uv=bm.loops.layers.uv.active
        x,y,w,h=box[53]
        def neck(f):
            u,v=f.loops[0][uv].uv*4096
            return x-.1<=u<=x+w+.1 and y-.1<=v<=y+h+.1
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index==0 or neck(f)],context='FACES')
        bm.verts.index_update()
        free=[v.index for v in bm.verts if not v.is_boundary]
        print("Border",len(bm.verts)-len(free))
        bm.to_mesh(me);bm.free();me.update()
        body.vertex_groups.new(name='Collapse').add(free,1.,'REPLACE')
    dec=body.modifiers.new('Distance' ,'DECIMATE');dec.ratio=(2028 if revision else 8790)/sum(len(p.vertices)-2 for p in me.polygons);dec.use_collapse_triangulate=True
    if revision:
        dec.vertex_group='Collapse';dec.vertex_group_factor=1000
    dg=bpy.context.evaluated_depsgraph_get();far=body.evaluated_get(dg).data.copy()
    if revision:
        body.vertex_groups.remove(body.vertex_groups['Collapse'])
    else:fit.finalize(far)
    gather(far,'far')
    if revision:
        import preserve
        preserve.combine('low');preserve.combine('far')
    import spacing
