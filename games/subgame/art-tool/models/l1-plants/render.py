import bpy
from pathlib import Path
from mathutils import Vector, Matrix
from math import pi,sin,cos,radians
from plants import V
import numpy as np
root=Path(__file__).resolve().parent
def material():
    mat=bpy.data.materials.new('set')
    mat.use_nodes=True
    tree=mat.node_tree
    tree.nodes.clear()
    col=tree.nodes.new('ShaderNodeTexImage')
    col.image=bpy.data.images.load(str(root/'tmp/atlas.jpg'))
    col.interpolation='Linear'
    output=tree.nodes.new('ShaderNodeOutputMaterial')
    shader=tree.nodes.new('ShaderNodeEmission')
    tree.links.new(col.outputs[0],shader.inputs[0])
    tree.links.new(shader.outputs[0],output.inputs[0])
    return mat
def rotation(az,el):
    return Matrix.Rotation(radians(el-90),4,'X') @ Matrix.Rotation(radians(-az),4,'Z')
def arrange(ob,x,y,w,h,az,el):
    rot=rotation(az,el)
    pos=np.array([rot@v.co for v in ob.data.vertices])
    lo,hi=pos.min(axis=0),pos.max(axis=0)
    sc=min(w/(hi[0]-lo[0]),h/(hi[1]-lo[1]))
    off=Vector((x,y,0))-Vector((lo+hi)*sc*.5)
    inst=ob.copy()
    inst.matrix_world=Matrix.Translation(off)@Matrix.Scale(sc,4)@rot
    bpy.context.scene.collection.objects.link(inst)
def render(objects,mode):
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=3
    scene.cycles.use_denoising=False
    scene.cycles.max_bounces=0
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.view_settings.view_transform='Standard'
    scene.render.film_transparent=False
    scene.world=bpy.data.worlds.new('Paper')
    scene.world.use_nodes=True
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.945,.863,.721,1)
    camera=bpy.data.cameras.new('Proof')
    camera.type='ORTHO'
    camera.clip_end=7000
    camera.clip_start=1
    scene.camera=bpy.data.objects.new('Proof',camera)
    scene.collection.objects.link(scene.camera)
    out='tmp/'+mode+'.png'
    if mode=='check':
        angles=[(0,13),(90,17),(180,11),(-90,21),(37,38),(-18,68)]
        W=1680
        H=264*len(objects)
        for i,(name,ob) in enumerate(objects.items()):
            for j,(az,el) in enumerate(angles):
                arrange(ob,140+j*280,H-(i+.5)*264,251,238,az,el)
    elif mode=='hero':
        W,H=1600,1650
        for i,(a,b) in enumerate([(0,19),(90,25),(180,20),(-90,24),(27,41),(0,72)]):
            arrange(next(iter(objects.values())),400+800*(i%2),H-275-(i//2)*550,740,520,a,b)
    else:
        W,H=layout(objects,mode)
        if mode=='sheet':out='out/sheet.png'
    scene.render.resolution_x=W
    scene.render.resolution_y=H
    camera.ortho_scale=max(W,H)
    scene.camera.location=(W*.5,H*.5,3500)
    scene.render.filepath=str(root/out)
    bpy.ops.render.render(write_still=True)

def crop(ob):
    # For display only. Preserve the underground skirts in the exported meshes.
    import bmesh
    disp=ob.copy()
    mesh=ob.data.copy()
    disp.data=mesh
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],dist=1e-6,
        plane_co=V(0,0),plane_no=V(0,0,1),clear_inner=True)
    bm.to_mesh(mesh)
    bm.free()
    return disp

def text_label(body,x,y,sz):
    curve=bpy.data.curves.new('Label','FONT')
    curve.body=body
    curve.size=sz
    curve.align_x='CENTER'
    curve.align_y='CENTER'
    curve.space_character=1.09
    label=bpy.data.objects.new('Label',curve)
    label.location=(x,y,1000)
    mat=bpy.data.materials.get('Ink')
    if not mat:
        mat=bpy.data.materials.new('Ink')
        mat.use_nodes=True
        tree=mat.node_tree
        tree.nodes.clear()
        sh=tree.nodes.new('ShaderNodeEmission')
        sh.inputs[0].default_value=(.077,.108,.049,1)
        tree.links.new(sh.outputs[0],tree.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    curve.materials.append(mat)
    bpy.context.scene.collection.objects.link(label)

def paper(w,h,ellipses,far):
    # Painted contact shadows on the proofing paper only.
    bg=np.ones((h,w,4),'f')
    bg[:,:,:3]=(.938,.881,.757) if not far else (.285,.492,.091)
    for x,y,sx,sy in ellipses:
        x0,x1=max(0,int(x-2*sx)),min(w,int(x+2*sx))
        y0,y1=max(0,int(y-3*sy)),min(h,int(y+3*sy))
        iy,ix=np.ogrid[y0:y1,x0:x1]
        d=((iy-y)/sy)**2+((ix-x)/sx)**2
        shade=.209*np.exp(-.93*d)+.35*np.exp(-3.9*d)
        bg[y0:y1,x0:x1,:3]*=1-shade[:,:,None]*np.array([.86,.989,1.14])
    if not far:
        for i in range(5):
            y=h-354*(i+1)-7
            bg[y:y+1,56:w-56,:3]*=.795
        for i in range(5):
            y=h-354*(i+1)+44
            bg[y:y+251,799:800,:3]*=.828
    im=bpy.data.images.new('Soft ground',w,h,float_buffer=True)
    im.pixels.foreach_set(bg.ravel())
    im.update()
    mat=bpy.data.materials.new('Ground')
    mat.use_nodes=True
    tree=mat.node_tree
    tree.nodes.clear()
    tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=im
    tex.extension='EXTEND'
    em=tree.nodes.new('ShaderNodeEmission')
    tree.links.new(tex.outputs[0],em.inputs[0])
    tree.links.new(em.outputs[0],tree.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    bpy.ops.mesh.primitive_plane_add(location=(w/2,h/2,-1500))
    ground=bpy.context.object
    ground.scale=(w/2,h/2,1)
    ground.data.materials.append(mat)

def layout(objects,mode):
    scene=bpy.context.scene
    far=mode=='far'
    w,h=(1600,1000) if far else (1600,2320)
    ellipses=[]
    angles={'tuft':[(-10,24),(213,41)],'mead':[(15,25),(219,42)],
        'flower-a':[(-7,34),(-111,47)],'flower-b':[(9,31),(119,43)],
        'flower-c':[(4,33),(-112,52)],'wheat':[(-6,23),(163,19)],
        'cabbage':[(-17,29),(141,49)],'fern':[(13,31),(164,52)],
        'reed':[(15,18),(-177,34)],'hay':[(21,14),(-137,26)],
        'bloom':[(-4,27),(150,51)]}
    for i,(name,ob) in enumerate(objects.items()):
        display=crop(ob)
        dim=np.array([v.co for v in display.data.vertices])
        wide=dim.max(0)-dim.min(0)
        floor=dim[dim[:,2]<dim[:,2].min()+.04,:]
        root=Vector((np.mean(floor[:,0]),np.mean(floor[:,1]),dim[:,2].min()))
        r=max((floor.max(0)-floor.min(0))[:2])*.53
        hero=name=='bloom'
        if not far:
            midx=800 if hero else 400+800*(i%2)
            midy=291 if hero else h-161-354*(i//2)
            text_label(name,midx,48 if hero else midy-156,34 if hero else 31)
            views=angles[name]
        else:
            views=[(0,14),(18,7),(28,3.8)]
        shapes=[]
        for a,b in views:
            rot=rotation(a,b)
            p=dim@np.array(rot)[:3,:3].T
            lo,hi=p.min(0),p.max(0)
            shapes.append((rot,lo,hi))
        sc=min(min((720 if hero else 338)/(hi[0]-lo[0]),(415 if hero else 256)/(hi[1]-lo[1])) for rot,lo,hi in shapes)
        for j,(rot,lo,hi) in enumerate(shapes):
            if far:
                sc=1210/[8,17,32][j]
                x=142+264*i if i<6 else [112,393,665,938,1331][i-6]
                y=([892,728,612] if i<6 else [415,220,88])[j]
            else:
                x=midx+(2*j-1)*(388 if hero else 178)
                y=midy
            off=V(x,y,0)-Vector((lo+hi)*sc*.5)
            inst=display.copy()
            inst.matrix_world=Matrix.Translation(off)@Matrix.Scale(sc,4)@rot
            scene.collection.objects.link(inst)
            cen=off+rot@(root*sc)
            sx=max(r*1.16,wide[0]*.245)*sc
            sy=max(2.4,sx*sin(radians(views[j][1]))*.735)
            ellipses.append((cen.x+sx*.041,cen.y,sx,sy))
    paper(w,h,ellipses,far)
    scene.cycles.samples=12 if not far else 4
    return w,h
