import bpy,bmesh
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector, Matrix
import __main__ as app
from forms import *
from pathlib import Path
import sys,time,math,struct,json

def arrange():
    # Maximal empty rectangles. Each pattern gets a five pixel bleed on all sides.
    for pc in range(100,60,-1):
        free=[(0,0,1024,1024)]
        for key,data in sorted(atlas.items(),key=lambda x:-max(x[1]['size'])-min(x[1]['size'])*.38):
            w,h=[int(n*pc/100)+12 for n in data['size']]
            options=[]
            for x,y,a,b in free:
                for rw,rh,r in [(w,h,False),(h,w,True)]:
                    if rw<=a and rh<=b:options.append((min(a-rw,b-rh),a*b-rw*rh,x,y,rw,rh,r))
            if not options:break
            _,_,x,y,rw,rh,r=min(options)
            data['rect']=x,y,w,h,r
            new=[]
            for l,t,a,b in free:
                if x>=l+a or y>=t+b or x+rw<=l or y+rh<=t:new.append((l,t,a,b));continue
                if x>l:new.append((l,t,x-l,b))
                if y>t:new.append((l,t,a,y-t))
                if x+rw<l+a:new.append((x+rw,t,l+a-x-rw,b))
                if y+rh<t+b:new.append((l,y+rh,a,t+b-y-rh))
            free=[i for i in new if not any(i!=j and j[0]<=i[0] and j[1]<=i[1] and j[0]+j[2]>=i[0]+i[2] and j[1]+j[3]>=i[1]+i[3] for j in new)]
        else:
            print('atlas scale',pc,'coverage',sum((t['rect'][2]-12)*(t['rect'][3]-12) for t in atlas.values())/1024**2)
            return
    raise ValueError('packing')
def tuv(key,u,v):
    x,y,w,h,r=atlas[key]['rect']
    u=u*(w-12)+6;v=v*(h-12)+6
    if r:u,v=v,u
    return ((x+u)/1024,(y+v)/1024)

def makeobj(m,k,mat):
    faces=[(f,key,uv) for part,f,key,uv in m.faces if part==k]
    ids=sorted({i for f,*_ in faces for i in f})
    idx={a:b for b,a in enumerate(ids)}
    me=bpy.data.meshes.new(k)
    me.from_pydata(m.coord(ids)*[.001,-.001,.001],[],[[idx[i] for i in f] for f,*_ in faces])
    uv=me.uv_layers.new()
    for poly,(_,key,uvs) in zip(me.polygons,faces):
        for i,(u,v) in zip(poly.loop_indices,uvs):
            uv.data[i].uv=tuv(key,u,v)
    obj=bpy.data.objects.new(k,me)
    bpy.context.collection.objects.link(obj)
    me.materials.append(mat)
    bm=bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
    # Orient open fittings from their local centres. The gauge is a flat disk.
    bm.normal_update()
    todo=set(bm.faces)
    while todo:
        stack=[todo.pop()];linked=[]
        while stack:
            cur=stack.pop()
            linked.append(cur)
            for edge in cur.edges:
                for f in edge.link_faces:
                    if f in todo:todo.remove(f);stack.append(f)
        pts={v for f in linked for v in f.verts}
        center=sum((v.co for v in pts),Vector())/len(pts)
        orientation=sum(f.normal.dot(f.calc_center_median()-center)*f.calc_area() for f in linked)
        if orientation<-1e-9:
            bmesh.ops.reverse_faces(bm,faces=linked)
    bm.to_mesh(me);bm.free()
    me.update()
    for p in me.polygons:p.use_smooth=True
    me.update()
    return obj

def put(tex):
    im=bpy.data.images.new('Tallow',1024,1024,alpha=False,float_buffer=False)
    a=np.ones((1024,1024,4),np.float32);a[:,:,:3]=tex/255
    im.pixels.foreach_set(a.ravel())
    im.update()
    s=bpy.context.scene
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=98
    s.render.image_settings.color_mode='RGB'
    s.view_settings.view_transform='Standard'
    path=str(app.base/'tmp/Tallow.jpg')
    im.save_render(path,scene=s)
    return bpy.data.images.load(path)
def material(name,im):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    t=mat.node_tree;t.nodes.clear()
    tex=t.nodes.new('ShaderNodeTexImage');tex.image=im
    em=t.nodes.new('ShaderNodeEmission');out=t.nodes.new('ShaderNodeOutputMaterial')
    t.links.new(tex.outputs[0],em.inputs[0]);t.links.new(em.outputs[0],out.inputs[0])
    return mat

def showcase(groups,mode):
    # camera positions in Blender convention
    if mode=='check':
        for n,group in enumerate(groups):
            views=[(1,.04,.19),(-1,-.4,.12),(-.32,1,.27),(.35,-1,-.23)]
            for k,v in enumerate(views):
                app.display(group,v,(0,-.1,0),(k-1.5)*.91,(1-n)*.66,1 if n!=1 else .83)
        w,h,scale=2200,1200,3.64
    elif mode=='full':
        for n,group in enumerate(groups):
            for k,v in enumerate([(1,0,.05),(-1,0,.2),(0,1,.32),(0,-1,0)]):
                app.display(group,v,(0,.1,-.13),(k-1.5)*1.56,(1-n)*.98,1 if n!=1 else .91)
        w,h,scale=2100,1000,6.24
    elif mode=='eye':
        for n,group in enumerate(groups):
            app.display(group,(.35,1,.46),(0,.02,-.02),n-1,0,1.36)
        w,h,scale=2100,810,3
    for group in groups:
        for o in group:bpy.data.objects.remove(o,do_unlink=True)
    app.render('tmp/'+mode+'.png',w,h,scale)
def run(args):
    app.clean()
    ms=build();arrange()
    import paint
    im=put(paint.bake(ms,'fast' not in args))
    mats=[material(k,im) for k in ['solid','lit_shine','wax']]
    groups=[[makeobj(m,k,mat) for k,mat in zip(['gun','gun-light','hands'],mats)] for m in ms]
    for mode in ['check','full','eye']:
        if mode in args:
            showcase(groups,mode);return
    import delivery
    delivery.finish(ms,groups)
