import os,math,bpy,numpy as np
from mathutils import Vector
from rig import action

def savepic(p,path,quality=None):
    h,w=p.shape[:2]
    im=bpy.data.images.new("Surface",width=w,height=h,alpha=False)
    im.colorspace_settings.name='sRGB'
    a=np.ones((h,w,4),'f')
    a[:,:,:3]=np.clip(p[::-1,:,:3],0,1)
    im.pixels.foreach_set(a.ravel())
    im.filepath_raw=os.path.abspath(path)
    im.file_format='JPEG' if quality else 'PNG'
    if quality:im.save(quality=quality)
    else:im.save()
    bpy.data.images.remove(im)
def texture(o,p,q=94):
    savepic(p/255,'tmp/paint.jpg',q)
    im=bpy.data.images.load(os.path.abspath('tmp/paint.jpg'),check_existing=False)
    im.pack()
    mat=bpy.data.materials.new('body');mat.use_nodes=True
    mat.use_backface_culling=True
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im
    mat.node_tree.links.new(tex.outputs[0],mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    mat.node_tree.nodes.active=tex
    o.data.materials.append(mat)
    print('JPEG',os.path.getsize('tmp/paint.jpg'))
def preview(o,arm,headonly=False,reduced=False):
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH';sc.display.render_aa='8'
    sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_cavity=False;sh.show_specular_highlight=False
    sh.show_backface_culling=True
    sc.render.film_transparent=True;sc.view_settings.view_transform='Standard'
    sc.render.resolution_percentage=100
    cam=bpy.data.objects.new('view',bpy.data.cameras.new('view'));sc.collection.objects.link(cam);sc.camera=cam
    def shot(a,ctr,w,h,size,dist=0,tilt=0):
        sc.render.resolution_x=w;sc.render.resolution_y=h
        a=math.radians(a)
        ray=Vector((math.sin(a),-math.cos(a),tilt)).normalized()
        cam.location=Vector(ctr)+ray*(dist or 5)
        cam.rotation_euler=(-ray).to_track_quat('-Z','Y').to_euler()
        cam.data.type='PERSP' if dist else 'ORTHO'
        if dist:cam.data.angle=2*math.atan(.5*size/dist)
        else:cam.data.ortho_scale=size
        sc.render.filepath=os.path.abspath('tmp/exposure.png')
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(sc.render.filepath,check_existing=False)
        p=np.empty(4*w*h,'f');im.pixels.foreach_get(p)
        bpy.data.images.remove(im)
        p=p.reshape(h,w,4)[::-1]
        return p[:,:,:3]*p[:,:,3:]+np.array([.87,.86,.8])*(1-p[:,:,3:])
    action(arm,None,1)
    arr=[shot(a,(0,-.135,1.433),536,574,.668,1.7) for a in [0,45,90]]
    savepic(np.hstack(arr),'tmp/face.png')
    if headonly:
        savepic(np.hstack([shot(a,(0,-.135,1.433),536,574,.668,1.7) for a in [-45,140,180]]),"tmp/reverse.png")
        for n,angles in enumerate([[0,49,93],[-28,-76,-120]]):
            savepic(np.hstack([shot(a,(0,-.15,1.288),486,810,.922,1.7) for a in angles]),"tmp/beard%d.png"%n)
        savepic(np.hstack([shot(a,(0,-.11,1.525),514,455,.615,1.7,.53) for a in [-63,95,155]]),"tmp/scalp.png")
        return
    savepic(np.hstack([shot(a,(0,-.064,.857),406,706,1.94,0,.05) for a in (0,-90,180,-38)]),'tmp/proof.png')
    if reduced:
        im=next(n.image for n in o.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
        im.scale(512,512)
        action(arm,'idle',18)
        arr=[shot(a,(0,-.07,.89),w,664,1.01*dist,dist,.058) for a,w,dist in [(0,360,2),(135,256,4),(20,120,8),(0,95,20)]]
        savepic(np.hstack(arr),'tmp/game.png')
    bpy.data.objects.remove(cam,do_unlink=True)
    action(arm,None,1)
