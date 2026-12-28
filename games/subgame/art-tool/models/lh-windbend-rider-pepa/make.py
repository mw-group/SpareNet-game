"""Rebuild from source using node blender.mjs make.py

The default run creates the atlas, GLB, previews, motion sheet and file comparison.
Use -- ref to inspect the input or -- check to include the BVH diagnostics.
Geometry uses millimetres until the glTF conversion in export.py.
"""
import bpy, math, sys, os, numpy as np
from mathutils import Vector, Euler, Matrix
from math import sin, cos, pi, radians
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
sys.path.insert(0,root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24
bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/rider-pepa.glb'))
rig=next(o for o in sc.objects if o.type=='ARMATURE')
rig.data.pose_position='REST'
bpy.context.view_layer.update()
meshes=[o for o in sc.objects if o.type=='MESH' and o.name.startswith('frame')]
def inspect():
    print(args,os.getcwd())
    for b in rig.data.bones:print(b.name,tuple(round(x,4) for x in rig.matrix_world@b.head_local),tuple(round(x,4) for x in rig.matrix_world@b.tail_local))
    for m in meshes:print(m.name,m.matrix_world,m.data.color_attributes.keys(),m.vertex_groups.keys())
    for a in bpy.data.actions:print(a.name,a.frame_range)
    print(rig.animation_data.action,[(t.name, [(s.name,s.frame_start,s.frame_end) for s in t.strips]) for t in rig.animation_data.nla_tracks])
def draw(views,w,h,path,ref=False,tex=None):
    sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading
    sh.light='FLAT'
    sh.color_type='VERTEX' if ref else 'TEXTURE'
    sh.show_object_outline=False
    sh.show_shadows=False
    sh.show_specular_highlight=False
    sc.display.render_aa='16'
    sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new('Studio')
    sc.world.color=(.63,.72,.79)
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    cam=bpy.data.objects.new('Cam',bpy.data.cameras.new('Ortho'))
    sc.collection.objects.link(cam)
    sc.camera=cam
    cam.data.type='ORTHO'
    cam.data.ortho_scale=w/200
    cam.location=(0,0,20)
    copies=[]
    board=path.endswith('sheet.png')
    if board:
        import layout
        layout.add(sc,copies)
    for view in views:
        ang,elev,cen,x,y,fac=view[:6]
        if len(view)>6:
            action,frame=view[6:]
            rig.data.pose_position='POSE'
            rig.animation_data.use_nla=False
            rig.animation_data.action=bpy.data.actions[action]
            rig.animation_data.action_slot=rig.animation_data.action.slots[0]
            for bone in rig.pose.bones:bone.matrix_basis=Matrix.Identity(4)
            sc.frame_set(frame)
            bpy.context.view_layer.update()
            dg=bpy.context.evaluated_depsgraph_get()
            objects=[o.evaluated_get(dg) for o in meshes]
            mm=[bpy.data.meshes.new_from_object(ob) for ob in objects]
        else:mm=[o.data for o in meshes]
        rot=Euler((radians(90-elev),0,radians(ang))).to_matrix().inverted().to_4x4()
        if cen is None:
            bbox=np.array([rot@(o.matrix_world@v.co) for o,me in zip(meshes,mm) for v in me.vertices])
            cen=rot.inverted()@Vector((bbox.min(0)+bbox.max(0))*.5)
            fac=min(np.array(fac)/np.ptp(bbox,0)[:2])
        mat=Matrix.Translation(((x-w*.5)/200,(h*.5-y)/200,0))@ Matrix.Scale(fac/200,4) @ rot @ Matrix.Translation(-Vector(cen))
        for o,me in zip(meshes,mm):
            ob=bpy.data.objects.new('v',me)
            sc.collection.objects.link(ob)
            ob.matrix_world=mat@o.matrix_world
            copies.append(ob)
    for o in meshes:o.hide_render=True
    sc.render.filepath=os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
    for ob in copies:bpy.data.objects.remove(ob,do_unlink=True)
    for o in meshes:o.hide_render=False
if 'ref' in args:
    inspect()
    draw([(a,el,(0,0,1),x,y,235) for a,el,x,y in [(0,0,170,205),(90,0,625,205),(180,0,1080,205),(-90,0,1535,205),(40,18,235,675),(135,15,715,675),(0,90,1100,675),(0,-90,1450,675)]],1840,980,'ref.png',True)
    draw([(58,0,None,301,302,(572,558),'wait',43),(75,4,None,902,302,(571,558),'cheer',12)],1200,608,'tmp/refposes.png',True)
else:
    import build as B, paint,export
    target='out/lh-windbend-rider-pepa.glb'
    if 'read' not in args:
        B.allparts();import fit;fit.fit(B);shells=B.orient();B.arrange();data=B.attribs()
        import skin
        skin.relax(B,data,rig,sc)
        if 'check' in args:
            import inspect_model
            inspect_model.check(B,data)
        def loadrgb(path):
            im=bpy.data.images.load(os.path.abspath(path))
            rgb=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(rgb)
            rgb=rgb.reshape(im.size[1],im.size[0],4)[::-1,:,:3]
            return (np.where(rgb>.0031308,1.055*rgb**(1/2.4)-.055,12.92*rgb)*255).clip(0,255)
        col=paint.fill(data,loadrgb('portrait.png'),1 if 'fast' in args else 2)/255
        tex=bpy.data.images.new('Pepa',width=1024,height=1024,alpha=False,float_buffer=True)
        rgb=np.ones((1024,1024,4),np.float32)
        rgb[:,:,:3]=np.where(col>.04045,((col+.055)/1.055)**2.4,col/12.92)
        tex.pixels.foreach_set(rgb[::-1].copy().ravel())
        sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=100
        sc.view_settings.view_transform='Standard'
        tex.save_render(os.path.abspath('pepa.jpg'),scene=sc)
        export.write(target,data,open('pepa.jpg','rb').read())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(target))
    rig=next(o for o in sc.objects if o.type=='ARMATURE')
    rig.data.pose_position='REST'
    meshes=[o for o in sc.objects if o.name in ('frame','frame-light')]
    bpy.context.view_layer.update()
    draw([(a,el,(0,0,1),x,y,fc) for a,el,x,y,fc in [(0,0,185,302,352),(90,0,768,302,352),(180,0,1351,302,352),(-90,0,1928,302,352),(40,12,358,947,377),(145,14,1042,947,377),(0,21,1610,947,300),(-155,22,2015,933,235)]],2330,1320,'preview.png')
    draw([(a,el,(0,-.18,1.558),x,270,1280) for a,el,x in [(0,0,250),(47,4,750),(90,0,1250),(155,10,1750)]],2000,520,'head.png')

    if 'motion' in args:
        draw([(a,el,cen,x,y,fc,act,fr) for act,fr,a,el,cen,x,y,fc in [
             ('wait',18,55,6,(0,0,1),345,300,300),('lean',1,-142,12,(0,0,1),970,300,300),('air',6,94,0,(0,0,1),1620,300,298),
             ('stunt',12,68,6,(0,.22,1),345,910,265),('fall',37,0,87,(-.62,0,.4),970,910,220),('cheer',20,24,5,(0,0,1.13),1620,910,277)
             ]],1980,1220,'moves.png')

    import layout
    draw(layout.views(),1600,1216,'out/sheet.png')
    if 'contact' in args:
        draw([(ang,el,None,260+j*514,182+i*370,(483,339),anim,k) for i,(anim,ang,el,times) in enumerate([('fall',0,74,(15,23,29,45)),('lean',-132,15,(7,13,21,30)),('stunt',90,4,(6,10,13,19)),('cheer',9,6,(3,11,17,23))]) for j,k in enumerate(times)],2060,1480,'tmp/choose.png')
        draw([(90,0,(.12,.225,.881),433,320,920),(180,12,(0,0,1.05),1090,320,305),(180,11,(0,0,1.05),1520,320,184)],1820,666,'tmp/detail.png')
    import audit, animate
    frames=animate.test(rig,meshes,sc)
    audit.compare(target,frames)
