import bpy,sys,os,math,numpy as np
from mathutils.bvhtree import BVHTree
from collections import defaultdict,Counter
from form import *
from __main__ import load,camera,emission,render,args
import gl

def pack(scale):
    space=[(0,0,1023,1023)]
    packed={}
    for name in sorted(charts,key=lambda k:-max(charts[k])-.52*min(charts[k])):
        a,b=[round(f*scale)+10 for f in charts[name]]
        opts=[(min(w-u,h-v),max(w-u,h-v),x+y,x,y,u,v) for x,y,w,h in space for u,v in [(a,b),(b,a)] if u<=w and v<=h]
        if not opts:return
        _,_,_,x,y,u,v=min(opts)
        packed[name]=(x+5,y+5,u-10,v-10,u!=a)
        temp=[]
        for xx,yy,w,h in space:
            if x+u<=xx or y+v<=yy or xx+w<=x or yy+h<=y:temp.append((xx,yy,w,h));continue
            if xx<x:temp.append((xx,yy,x-xx,h))
            if yy<y:temp.append((xx,yy,w,y-yy))
            if xx+w>x+u:temp.append((x+u,yy,xx+w-x-u,h))
            if yy+h>y+v:temp.append((xx,y+v,w,yy+h-y-v))
        space=[q for q in set(temp) if not any(r!=q and r[0]<=q[0] and r[1]<=q[1] and r[0]+r[2]>=q[0]+q[2] and r[1]+r[3]>=q[1]+q[3] for r in temp)]
    return packed
def orient():
    # Propagate winding, then choose the outside of each closed shell.
    edges=defaultdict(list)
    for j,(ix,*_) in enumerate(faces):
        for a,b in zip(ix,ix[1:]+ix[:1]):
            edges[tuple(sorted((a,b)))].append((j,a<b))
    print('edges',Counter(len(x) for x in edges.values()))
    nei=defaultdict(list)
    for k,pair in edges.items():
        if len(pair)!=2:print('bad edge',k,pair);continue
        (i,a),(j,b)=pair
        nei[i].append((j,a==b));nei[j].append((i,a==b))
    flip={};stats=[]
    for seed in range(len(faces)):
        if seed in flip:continue
        flip[seed]=False;q=[seed];vol=0
        for i in q:
            ix=faces[i][0]
            for j,b in nei[i]:
                if j in flip:assert flip[j]==flip[i]^b
                else:flip[j]=flip[i]^b;q.append(j)
            for k in range(1,len(ix)-1):
                vol+=np.dot(np.cross(P[ix[k]],P[ix[k+1]]),P[ix[0]])*(-1 if flip[i] else 1)
        stats.append((len(q),vol))
        for j in q:
            if flip[j]!=(vol<0):faces[j][0].reverse();faces[j][2].reverse()
    print('shells',stats)
def mesh():
    design()
    orient()
    for scale in np.arange(1,.5,-.005):
        rect=pack(scale)
        if rect:break
    print('coverage',scale,sum(w*h for x,y,w,h,t in rect.values())/1024**2)
    def coords(n,u,v):
        x,y,w,h,tr=rect[n]
        if tr:u,v=v,u
        return ((x+u*w)/1024,1-(y+v*h)/1024)
    # Build the skinned low mesh in the imported armature object.
    obj=bpy.data.objects['body']
    keep=sorted(set(k for ix,*_ in faces for k in ix))
    new=dict(zip(keep,range(len(keep))))
    me=bpy.data.meshes.new('Orizu')
    me.from_pydata([P[k]*.001 for k in keep],[],[[new[k] for k in ix] for ix,*_ in faces])
    obj.data=me
    obj.vertex_groups.clear()
    for j,b in enumerate(['cart','body','head','armL','armR']):
        vg=obj.vertex_groups.new(name=b)
        for i,k in enumerate(keep):
            if W[k].get(j,0)>0:vg.add([i],W[k][j],'REPLACE')
    me.update()
    for f in me.polygons:f.use_smooth=True
    uv=me.uv_layers.new(name='UVMap')
    luv=np.array([coords(n,*p) for ix,n,uvv,g in faces for p in uvv],np.float32)
    uv.data.foreach_set('uv',luv.ravel())
    me.calc_loop_triangles()
    loopi=np.array([t.loops[:] for t in me.loop_triangles])
    vids=np.array([t.vertices[:] for t in me.loop_triangles])
    faceid=np.array([t.polygon_index for t in me.loop_triangles])
    points=np.array(P)[keep]
    tris=points[vids]
    types=np.array([faces[i][1] for i in faceid])
    groups=[faces[i][3] for i in faceid]
    np.save("tmp/types.npy",types)
    # angle-weighted normals on each continuous paper fold
    nrm=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])
    areas=np.linalg.norm(nrm,axis=1)
    print('tiny faces',[(types[k],round(areas[k],3)) for k in np.where(areas<2)[0]][:12])
    nrm/=np.maximum(areas[:,None],1e-12)
    acc=defaultdict(lambda:np.zeros(3))
    for i in range(3):
        ab=tris[:,(i+1)%3]-tris[:,i]
        ac=tris[:,(i-1)%3]-tris[:,i]
        angles=np.arctan2(areas,(ab*ac).sum(1))
        for k,(j,g) in enumerate(zip(vids[:,i],groups)):
            acc[j,g]+=angles[k]*nrm[k]
    nor=np.array([[unit(acc[j,g]) for j in row] for row,g in zip(vids,groups)])
    cnor=np.ones((len(me.loops),3))
    cnor[loopi]=nor
    me.normals_split_custom_set(cnor.tolist())
    tree=BVHTree.FromPolygons(points.tolist(),vids.tolist(),all_triangles=True)
    cross=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(vids[i]).intersection(vids[j])]
    print('intersections',Counter(tuple(sorted([str(types[i]),str(types[j])])) for i,j in cross))
    with open('tmp/intersections.txt','w') as f:
        for i,j in cross:print(i,j,types[i],types[j],tris[i].astype(int).tolist(),tris[j].astype(int).tolist(),file=f)
    import paint
    tex=paint.main(tris,nor,luv[loopi],types,tree,rect)
    im=bpy.data.images.new('Sakura',1024,1024,alpha=False)
    im.pixels.foreach_set(np.ascontiguousarray(np.concatenate([tex/255,np.ones((1024,1024,1))],axis=2),np.float32).ravel())
    im.update()
    sc=bpy.context.scene
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=100
    im.file_format='JPEG'
    im.save(filepath=os.path.abspath('tmp/Sakura.jpg'),quality=100)
    mat=bpy.data.materials['solid']
    mat.node_tree.nodes.clear()
    sh=mat.node_tree.nodes.new('ShaderNodeBsdfPrincipled')
    tx=mat.node_tree.nodes.new('ShaderNodeTexImage');tx.image=im
    out=mat.node_tree.nodes.new('ShaderNodeOutputMaterial')
    mat.node_tree.links.new(tx.outputs[0],sh.inputs[0]);mat.node_tree.links.new(sh.outputs[0],out.inputs[0])
    me.materials.append(mat)
    # glTF splits vertices only at UV and normal seams
    idx=[];rec=[];memo={}
    for i,row in enumerate(vids):
        for j,k in enumerate(row):
            u,vv=luv[loopi[i,j]]
            x,y,z=tris[i,j]/1000
            nx,ny,nz=nor[i,j]
            wt=W[keep[k]]
            js=[a for a,b in wt.items() if b>0]
            weights=[wt[l] for l in js]+[0]*(4-len(js))
            t=tuple([x,z,-y,nx,nz,-ny,u,1-vv]+js+[0]*(4-len(js))+weights)
            if t not in memo:memo[t]=len(rec);rec.append(t)
            idx.append(memo[t])
    gl.write(rec,idx,open('tmp/Sakura.jpg','rb').read())
def run():
    if 'preview' not in args:
        load(gl.ref)
        mesh()
    if "check" in args:
        import check
        check.test()
    sc=load(gl.target)
    cam=camera(sc);emission(sc)
    sc.cycles.samples=4
    for i,(a,e) in enumerate([(0,3),(90,3),(180,5),(-90,6),(-37,17),(144,18),(0,67),(180,22)]):
        render(sc,'look'+str(i),a,e,2.43 if i not in [0,2,7] else 1.76,572,572)
    if 'motion' in args or 'sheet' in args:
        motion(sc)

def motion(sc):
    rig=bpy.data.objects['driver']
    rig.data.pose_position='POSE'
    ad=rig.animation_data
    ad.use_nla=False
    def pose(name,time):
        ad.action=None
        for bone in rig.pose.bones:bone.matrix_basis.identity()
        action=bpy.data.actions[name]
        ad.action=action
        ad.action_slot=action.slots[0]
        sc.frame_set(round(24*time))
        bpy.context.view_layer.update()
    picks=[('idle',.875,157,16),('lean',.04166667,21,12),('air',.16666667,46,10),('hit',.2083333,-17,10),('lean',1.29,-148,18),('cheer',.75,-20,9)]
    if 'motion' in args:
        for i,(name,time,a,e) in enumerate(picks+[('cheer',.25,170,7),('air',.25,-18,11)]):
            pose(name,time)
            render(sc,'pose'+str(i),a,e,2.6,500,500,center=(0,0,.95))
    if 'sheet' in args:
        rig.data.pose_position='REST'
        sc.cycles.samples=6
        for i,(a,e) in enumerate([(0,4),(90,4),(180,6),(-35,16)]):
            render(sc,'turn'+str(i),a,e,2.53,1120,1100)
        rig.data.pose_position='POSE'
        for i,(name,time,a,e) in enumerate(picks):
            pose(name,time)
            render(sc,'moment'+str(i),a,e,2.59,740,710,center=(0,0,.954))
        # Physical race distance and reduced texture, in a 60 degree phone view.
        pose('idle',.875)
        cam=sc.camera
        cam.data.type='PERSP'
        cam.data.angle=math.radians(60)
        for i,d in enumerate([3,4,5]):
            if i>0:
                m=bpy.data.materials['solid']
                tex=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
                tex.image.scale(256 if i==1 else 128,256 if i==1 else 128)
            render(sc,'race'+str(i),180-6*i,17,2.1,736,512,center=(0,0,.94),distance=d)
