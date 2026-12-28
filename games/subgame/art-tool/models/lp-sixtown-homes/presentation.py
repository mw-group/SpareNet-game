"""Orthographic contact sheet, from the exported GLBs in emission. The shadows are on the paper only."""
from pathlib import Path
import bpy,math
from mathutils import Matrix,Vector
import numpy as np
from math import sin,cos,radians
def vec(s):return np.array(list(bytes.fromhex(s)),dtype='f')
def gradient(c1,c2,f):return vec(c1)+(vec(c2)-vec(c1))*np.clip(f,0,1)[...,None]
def material(name):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    tree=m.node_tree
    tree.nodes.clear()
    output=tree.nodes.new('ShaderNodeOutputMaterial')
    e=tree.nodes.new('ShaderNodeEmission')
    tree.links.new(e.outputs[0],output.inputs['Surface'])
    return m,e
def proof(root,scale=2):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES'
    s.cycles.device='CPU'
    s.cycles.samples=8 if scale==2 else 4
    s.cycles.use_denoising=False
    s.cycles.max_bounces=0
    s.cycles.use_adaptive_sampling=False
    s.render.film_transparent=True
    s.view_settings.view_transform='Standard'
    s.view_settings.look='None'
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGBA'
    s.render.image_settings.color_depth='8'
    s.render.resolution_percentage=100
    w,h=1600,1372
    s.render.resolution_x=w*scale;s.render.resolution_y=h*scale
    camera=bpy.data.cameras.new('Proof')
    camera.type='ORTHO';camera.ortho_scale=w;camera.clip_end=6000
    s.camera=bpy.data.objects.new('Proof',camera);s.collection.objects.link(s.camera)
    s.camera.location=(w/2,h/2,3000)
    c,e=material('Caption')
    e.inputs[0].default_value=(.027,.071,.147,1)
    y,x=np.mgrid[:h,:w].astype('f')
    bg=gradient('fffdf6','f7f1e8',y/505)
    bg[505:950]=gradient('e5f1f7','f1f8fa',(y[505:950]-505)/445)
    bg[950:]=gradient('fffaf0','f9f4ea',(y[950:]-950)/422)
    for yy in [505,950]:
        r=(x-y*.69)%68;sel=(y>=yy-4)&(y<yy+4)
        bg[sel]=vec('fffdfa')
        bg[sel&(r<16)]=vec('e74b41');bg[sel&(r>=34)&(r<50)]=vec('325886')
    def label(name,cx,baseline):
        f=bpy.data.curves.new('Name','FONT');f.body=name;f.align_x='CENTER';f.size=29;f.space_character=1.2
        ob=bpy.data.objects.new('Name',f);s.collection.objects.link(ob)
        f.materials.append(c);ob.location=(cx,h-baseline,0)
        lines=(abs(y-baseline+6)<.6)&(abs(x-cx)>88)&(abs(x-cx)<158)
        bg[lines]=.8*bg[lines]+.2*vec('496887')
    def display(obs,az,el,cx,cy,W,H,door):
        a=radians(az);b=radians(el)
        R=np.array([[cos(a),sin(a),0],[-sin(a)*sin(b),cos(a)*sin(b),cos(b)],[sin(a)*cos(b),-cos(a)*cos(b),sin(b)]])
        V=np.array([tuple(v.co) for o in obs for v in o.data.vertices])@R.T
        dim=np.ptp(V,axis=0); mid=(V.min(0)+V.max(0))*.5
        ppm=min(W/dim[0],H/dim[1])
        origin=Vector((cx,h-cy,0))-Vector(tuple(mid))*ppm
        M=Matrix.Translation(origin)@Matrix(R.tolist()).to_4x4()@Matrix.Scale(ppm,4)
        for o in obs:o.matrix_world=M
        dx=(x-origin.x)/ppm-.017;dy=(h-y-origin.y)/(ppm*sin(b))+.028
        u=dx*cos(a)-dy*sin(a);v=dx*sin(a)+dy*cos(a)
        def shadow(w,t,f,blur):
            d=(np.abs(u/w)**9+np.abs(v/t)**9)**(1/9)
            alpha=f*np.exp(-((np.maximum(d-.77,0)/blur)**2))
            bg[:]*=(1-alpha[...,None]*np.array([.81,.96,1.14],dtype='f'))
        if door:
            shadow(.397,.429,.092,.24)
            shadow(.4,.44,.067,.46)
            bg[:]*=1-.18*np.exp(-((u-.411)**2+(v+.42)**2)/.009)[...,None]
        else:
            shadow(.304,.304,.094,.43)
            shadow(.276,.276,.22,.275)
    for row,fam in enumerate(('door','home','parcel')):
        for col,k in enumerate('abc'):
            name=fam+'-'+k
            cx=270+530*col
            bpy.ops.object.select_all(action='DESELECT')
            bpy.ops.import_scene.gltf(filepath=str(root/'out'/(name+'.glb')))
            obs=list(bpy.context.selected_objects)
            for ob in obs:
                orig=ob.data.materials[0]
                img=next(n.image for n in orig.node_tree.nodes if n.type=='TEX_IMAGE')
                m,e=material('Ink')
                node=m.node_tree.nodes.new('ShaderNodeTexImage');node.image=img
                m.node_tree.links.new(node.outputs['Color'],e.inputs[0])
                ob.data.materials[0]=m
            back=[]
            for ob in obs:
                q=ob.copy();s.collection.objects.link(q);back.append(q)
            if row==0:
                display(obs,12,34,cx-109,229,264,392,True)
                display(back,-147,48,cx+132,230,195,392,True)
                label(name,cx,473)
            else:
                yy=704 if row==1 else 1134
                display(obs,28,33,cx-103,yy,265,339,False)
                display(back,-144,49,cx+138,yy,187,255,False)
                label(name,cx,914 if row==1 else 1335)
    fn=str(root/'tmp/sheet-ink.png')
    s.render.filepath=fn
    bpy.ops.render.render(write_still=True)
    img=bpy.data.images.load(fn,check_existing=False)
    ink=np.empty((h*scale,w*scale,4),dtype='f')
    img.pixels.foreach_get(ink.ravel())
    ink=ink[::-1]
    # Convert the straight, encoded PNG bytes to scene-linear for antialiasing.
    alpha=ink[:,:,3:]
    rgb=ink[:,:,:3]
    rgb=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)*alpha
    rgb=rgb.reshape(h,scale,w,scale,3).mean((1,3))
    alpha=alpha.reshape(h,scale,w,scale,1).mean((1,3))
    base=np.maximum((bg/255+.055)/1.055,0)**2.4
    px=np.ones((h,w,4),dtype='f');px[:,:,:3]=rgb+base*(1-alpha)
    result=bpy.data.images.new('Sheet',width=w,height=h,alpha=False,float_buffer=True)
    result.pixels.foreach_set(px[::-1].copy().ravel());result.update()
    s.render.image_settings.color_mode='RGB'
    result.save_render(str(root/'out/sheet.png'),scene=s)

def distance_check(root):
    """One perspective proof at 8, 10 and 12 metres down the camera axis."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES'
    s.cycles.device='CPU'
    s.cycles.samples=12
    s.cycles.max_bounces=0
    s.cycles.use_denoising=False
    s.render.resolution_percentage=100
    s.render.resolution_x=1400
    s.render.resolution_y=740
    s.render.image_settings.file_format='PNG'
    s.view_settings.view_transform='Standard'
    s.world=bpy.data.worlds.new('Ivory')
    s.world.color=(.86,.86,.81)
    cam=bpy.data.cameras.new('Gameplay')
    cam.lens=35
    s.camera=bpy.data.objects.new('Gameplay',cam)
    s.collection.objects.link(s.camera)
    focus=1400*35/36
    for row,d in enumerate((8,10,12)):
        for j in range(9):
            kind=('door','home','parcel')[j//3]
            name=kind+'-'+'abc'[j%3]+'.glb'
            bpy.ops.object.select_all(action='DESELECT')
            bpy.ops.import_scene.gltf(filepath=str(root/'out'/name))
            a=radians([17,-52,157][row]);b=radians([35,44,39][row])
            R=Matrix([[cos(a),sin(a),0],[-sin(a)*sin(b),cos(a)*sin(b),cos(b)],[sin(a)*cos(b),-cos(a)*cos(b),sin(b)]])
            # Centre a head-on local camera on each mark, then off-axis film position.
            center=Vector((.108,-.088,.767) if kind=='door' else (0,0,.33))
            cx=[104,286,470,638,777,916,1050,1184,1316][j]
            cy=[164,416,626][row]
            pos=Vector(((cx-700)*d/focus,(370-cy)*d/focus,-d))
            M=Matrix.Translation(pos)@R.to_4x4()@Matrix.Translation(-center)
            for ob in bpy.context.selected_objects:
                img=next(n.image for n in ob.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
                m,e=material('Albedo')
                tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=img
                m.node_tree.links.new(tex.outputs['Color'],e.inputs[0])
                ob.data.materials[0]=m
                ob.matrix_world=M
    s.render.filepath=str(root/'tmp/distance.png')
    bpy.ops.render.render(write_still=True)
