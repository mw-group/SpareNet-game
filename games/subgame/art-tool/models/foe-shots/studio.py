"""Unlit proof renders and presentation sheet, orthographic cameras."""
import bpy,os,math
from mathutils import Vector,Matrix
from math import pi, radians,cos,sin
import numpy as np
def rgb(col):
    return tuple(((v/255.+.055)/1.055)**2.4 for v in bytes.fromhex(col))+(1,)
def emission(m,shade):
    t=m.node_tree
    out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
    s=t.nodes.new('ShaderNodeEmission')
    if isinstance(shade,str):s.inputs[0].default_value=rgb(shade)
    else:t.links.new(shade,s.inputs[0])
    t.links.new(s.outputs[0],out.inputs['Surface'])
def flat(name,col):
    m=bpy.data.materials.new(name);m.use_nodes=True;emission(m,col);return m

def render(objs,mats,im):
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.samples=5
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.view_settings.view_transform="Standard"
    sc.view_settings.look="None"
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.resolution_percentage=100
    sc.render.filter_size=1.35
    sc.world=bpy.data.worlds.new('Paper')
    sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=rgb('f8f2e6')
    for m in mats:
        tex=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
        emission(m,tex.outputs[0])
    for obj in objs.values():obj.hide_render=True
    camera=bpy.data.cameras.new('Layout')
    camera.type='ORTHO';camera.clip_end=10000.
    ref=bpy.data.objects.new('Layout',camera)
    sc.collection.objects.link(ref);sc.camera=ref
    row=[]
    def layout(w,h):
        for o in row:bpy.data.objects.remove(o,do_unlink=True)
        row.clear()
        sc.render.resolution_x=w;sc.render.resolution_y=h
        camera.ortho_scale=w
        ref.location=(w*.5,-h*.5,2000)
    def view(k,x,y,az,el,w,h,roll=0,scale=0):
        ob=list(objs.values())[k]
        a,e,r=map(radians,[az,el,roll])
        eye=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
        right=Vector((cos(a),sin(a),0))
        rot=Matrix.Rotation(r,3,'Z')@Matrix((right,eye.cross(right),eye))
        P=np.array([rot@v.co for v in ob.data.vertices])
        bounds=P.max(0)-P.min(0)
        factor=scale or min(w/bounds[0],h/bounds[1])
        loc=np.array([x,-y,0])-factor*(P.max(0)+P.min(0))*.5
        cp=bpy.data.objects.new("proof",ob.data);row.append(cp)
        cp.matrix_world=Matrix.Translation(loc)@rot.to_4x4()@Matrix.Scale(factor,4)
        sc.collection.objects.link(cp)
    def save(path):
        sc.render.filepath=os.path.abspath(path)
        bpy.ops.render.render(write_still=True)
    layout(1650,1100)
    for j in range(4):
        el=[0,0,0,6][j]
        for i,(a,e) in enumerate([(0,el),(90,el),(180,el),(270,el),(-35,[28,45,57,32][j]),(140,[18,-42,-56,63][j])]):
            view(j,138+i*275,138+j*275,a,e,255,243)
    save('tmp/check.png')

    # The same camera at 2m, 6m and 12m with a 60 degree horizontal field.
    reduced=im.copy()
    reduced.scale(256,256)
    def swap(image):
        for m in mats:
            tex=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
            tex.image=image
    swap(reduced)
    layout(1440,864)
    for j,(a,e) in enumerate([(155,17),(49,25),(-20,42),(12,34)]):
        for i,d in enumerate([2,6,12] if j<3 else [6,9,12]):
            view(j,[209,719,1209][i],[85,249,414,679][j],a,e,1,1,scale=624/d)
    save('tmp/flight.png')
    swap(im)
    layout(1600,1400)
    # A soft contact wash anchors the two rising briars. The flyers hover
    # over narrower shadows. No shadow, light or background is in the GLBs.
    def ground():
        w,h=1600,1400
        y,x=np.mgrid[0:h,0:w].astype('f')
        value=.20*y/h+.15*(x/w)**2+.06*np.cos(y*.013)
        for cx,cy,rx,ry,gain in [
                (208,359,114,11,.27),(587,359,107,11,.27),
                (1010,359,111,11,.23),(1385,359,112,11,.23),
                (423,779,222,16,.21),(1189,779,224,16,.21),
                (410,1246,243,75,.34),(1190,1218,239,104,.34)]:
            r=((x-cx)/rx)**2+((y-cy)/ry)**2
            value+=gain*np.exp(-r)
            if cy>900:
                value+=.26*np.exp(-((np.sqrt(r)-.875)/.24)**2)
        value=np.clip(value,0,1)
        arr=np.ones((h,w,4),'f')
        for k,(a,b) in enumerate(zip(rgb('fff8e9'),rgb('c7a688'))):
            if k<3:arr[:,:,k]=a+(b-a)*value
        im=bpy.data.images.new('Paper',width=w,height=h,alpha=False,float_buffer=True)
        im.pixels.foreach_set(arr[::-1].copy().ravel());im.update()
        mesh=bpy.data.meshes.new('Paper')
        mesh.from_pydata([(0,-h,-970),(w,-h,-970),(w,0,-970),(0,0,-970)],[],[(0,1,2,3)])
        plane=bpy.data.objects.new('Paper',mesh)
        sc.collection.objects.link(plane)
        uv=mesh.uv_layers.new()
        for l,xy in zip(uv.data,[(0,0),(1,0),(1,1),(0,1)]):l.uv=xy
        m=bpy.data.materials.new('Backdrop');m.use_nodes=True
        tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im
        emission(m,tex.outputs[0]);mesh.materials.append(m)
    ground()
    text_mat=flat('Caption','65463f')
    def caption(x,y,s):
        cv=bpy.data.curves.new("Label",'FONT')
        cv.body=s
        cv.size=34
        cv.align_x='CENTER';cv.align_y='CENTER'
        cv.space_character=1.20
        ob=bpy.data.objects.new("Label",cv)
        sc.collection.objects.link(ob);ob.location=(x,-y,30)
        cv.materials.append(text_mat);row.append(ob)
    view(0,208,193,14,23,321,300,-6)
    view(0,587,193,158,22,321,302,4)
    view(2,1010,193,-14,61,318,303)
    view(2,1385,193,157,-56,316,301)
    caption(405,408,"m2-spark");caption(1196,408,"m5-page")
    view(1,410,612,67,37,662,311)
    view(1,1190,609,-54,-35,662,311,5)
    caption(800,837,"m4-page")
    view(3,410,1095,-16,23,714,425)
    view(3,1190,1095,158,47,704,437)
    caption(800,1352,"m5-thorn")
    sc.cycles.samples=12
    save('out/sheet.png')
