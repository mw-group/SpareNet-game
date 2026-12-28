"""Rebuild the set with node blender.mjs make.py
Optional stages: refs, geo, preview, review, loupe, check, sheet.
No external assets are needed for the new paint or mesh generation.
"""
import os, sys
from pathlib import Path
import bpy, numpy as np
from mathutils import Matrix
from math import sin,cos,pi,radians
root = Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
for folder in ['out','tmp']:
    (root/folder).mkdir(exist_ok=True)
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print(root,args)
names=['ground'+str(i)+str(j) for i in range(6) for j in range(2)]
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES'
    s.cycles.device='CPU'
    s.cycles.samples=3
    s.cycles.use_denoising=False
    s.cycles.max_bounces=0
    s.view_settings.view_transform='Standard'
    s.render.film_transparent=True
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGBA'
    s.render.resolution_percentage=100
    s.render.dither_intensity=0
    return s
def ortho(w,h,span):
    s=bpy.context.scene
    cam=bpy.data.cameras.new('studio')
    obj=bpy.data.objects.new('studio',cam)
    s.collection.objects.link(obj)
    obj.location.z=10
    cam.type='ORTHO'
    cam.ortho_scale=span*max(1,h/w)
    s.render.resolution_x=w
    s.render.resolution_y=h
    s.camera=obj
def emit(m,ref=False):
    m.use_nodes=True
    nt=m.node_tree
    if ref: node=nt.nodes.new('ShaderNodeVertexColor')
    else: node=next(n for n in nt.nodes if n.type=='TEX_IMAGE')
    surf=nt.nodes.new('ShaderNodeEmission')
    nt.links.new(node.outputs[0],surf.inputs[0])
    out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
    nt.links.new(surf.outputs[0],out.inputs[0])
def display(folder,name):
    bpy.ops.import_scene.gltf(filepath=str(root/folder/(name+'.glb')))
    a=list(bpy.context.selected_objects)
    for o in a: emit(o.data.materials[0],folder=='refs')
    return a
def show(a,x,y,az,alt,scale=1):
    R=Matrix.Rotation(radians(alt-90),4,'X')@Matrix.Rotation(radians(-az),4,'Z')
    for ob in a:
        o=ob.copy()
        bpy.context.scene.collection.objects.link(o)
        o.matrix_world=Matrix.Translation((x,y,0))@R@Matrix.Scale(scale,4)
def save_render(fn):
    s=bpy.context.scene
    s.render.filepath=str(root/fn)
    bpy.ops.render.render(write_still=True)
def contact(folder):
    clear()
    ortho(1650,1370,6.0)
    for i,n in enumerate(names):
        a=display(folder,n)
        x=(i%4-1.5)*1.49
        y=(1-i//4)*1.64
        show(a,x,y+.295,32,52)
        show(a,x,y-.58,180,11)
        for o in a: bpy.data.objects.remove(o,do_unlink=True)
    save_render('tmp/'+folder+'.png')

import terrain as T
def build(idx,draft=False):
    clear()
    materials=[]
    img=bpy.data.images.load(str(root/'tmp/paint.jpg')) if not draft else None
    for n in ['solid','lit_shine']:
        m=bpy.data.materials.new(n)
        m.use_nodes=True
        if img:
            tree=m.node_tree
            node=tree.nodes.new('ShaderNodeTexImage')
            node.image=img
            bsdf=tree.nodes.get('Principled BSDF')
            tree.links.new(node.outputs[0],bsdf.inputs['Base Color'])
            bsdf.inputs['Roughness'].default_value=1
        materials.append(m)
    form=T.Form(idx//2,idx%2)
    form.make(materials)
    if not draft:
        bpy.ops.export_scene.gltf(filepath=str(root/'out'/(names[idx]+'.glb')),export_format='GLB',
            use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_image_format='AUTO',
            export_normals=True,export_draco_mesh_compression_enable=False,export_texcoords=True,export_vertex_color='NONE')

def compile_all():
    import paint
    clear()
    paint.bake(root/'tmp/paint.jpg',2 if 'preview' in args else 3)
    import audit
    for idx in range(12):
        build(idx)
        audit.unlit(root/"out"/(names[idx]+".glb"))
    contact('out')

def inspection():
    for panel in range(2):
        s=clear()
        s.cycles.samples=6
        ortho(1780,1400,4.12)
        for col in range(3):
            a=display('out',names[(3*panel+col)*2])
            x=(col-1)*1.38
            show(a,x,1.02,31,39)
            for n,(az,alt) in enumerate([(0,7),(90,11),(180,12),(270,6)]):
                show(a,x,.315-n*.391,az,alt)
            show(a,x,-1.288,199,24)
            for o in a:bpy.data.objects.remove(o,do_unlink=True)
        save_render('tmp/review%d.png'%panel)
def gametest():
    s=clear()
    s.cycles.samples=10
    ortho(1600,950,16.42)
    for i,name in enumerate(names):
        a=display('out',name)
        for r in range(4):
            for c in range(4):
                if (r+c)%2==i%2:
                    R=Matrix.Rotation(radians(-37),4,'X')@Matrix.Rotation(radians(-23),4,'Z')
                    offset=Matrix.Translation(((i//2%3-1)*5.37,(.5-i//6)*4.56,0))
                    for ob in a:
                        o=ob.copy()
                        s.collection.objects.link(o)
                        o.matrix_world=offset@R@Matrix.Translation((r-1.5,c-1.5,0))
        for ob in a:bpy.data.objects.remove(ob,do_unlink=True)
    save_render('tmp/game.png')


def paper(backdrop,span):
    # Print the background and the soft footprint of each tile on a presentation plane.
    h,w,_=backdrop.shape
    H=span*h/w
    image=bpy.data.images.new('Paper',w,h,alpha=False,float_buffer=True)
    color=np.clip(backdrop/255,0,1)
    rgba=np.ones((h,w,4),dtype=np.float32)
    rgba[:,:,:3]=np.where(color<.04045,color/12.92,((color+.055)/1.055)**2.4)
    image.pixels.foreach_set(rgba.ravel()); image.update()
    m=bpy.data.materials.new('Paper')
    m.use_nodes=True
    tex=m.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=image
    tex.extension='EXTEND'
    emit(m)
    data=bpy.data.meshes.new('Paper')
    data.from_pydata([(-span/2,-H/2,-3),(span/2,-H/2,-3),(span/2,H/2,-3),(-span/2,H/2,-3)],[],[(0,1,2,3)])
    p=data.uv_layers.new()
    for k,co in enumerate([(0,0),(1,0),(1,1),(0,1)]):p.data[k].uv=co
    data.materials.append(m)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new('Paper',data))
def sheet():
    from paint import mix,ink,fade,box,bell,C
    width=1600
    row=366
    height=row*6+52
    s=clear()
    s.cycles.samples=18
    s.cycles.pixel_filter_type='BLACKMAN_HARRIS'
    s.cycles.filter_width=1.12
    ppm=285
    span=width/ppm
    ortho(width,height,span)
    y,x=np.mgrid[0:height,0:width].astype(np.float32)
    bg=mix('e1ebed','fcf8ef',.5+.5*np.cos(2*pi*y/height))
    # Fine airmail selvedge in the postman's palette.
    stripe=np.minimum(y,height-1-y)<9
    bg[stripe]=np.array([C('245086'),C('fffaf1'),C('d64a44'),C('fffaf1')])[((x[stripe]+.64*y[stripe])//21%4).astype(int)]
    text=bpy.data.materials.new('Letterpress')
    text.use_nodes=True
    nt=text.node_tree
    n=nt.nodes.new('ShaderNodeEmission')
    n.inputs[0].default_value=(.021,.065,.135,1)
    nt.links.new(n.outputs[0],nt.nodes.get('Material Output').inputs[0])
    for i,name in enumerate(names):
        r=i//2
        origin=26+row*r
        cx=415+(i%2)*770
        line=height-origin-340
        a=display('out',name)
        for u,v,az,alt,scale in [(-164,151,31,46,1.),(203,176,201,23,.825)]:
            tx=cx+u
            ty=height-origin-v
            show(a,(tx-width/2)/ppm,(ty-height/2)/ppm,az,alt,scale)
            p=ppm*scale
            bottom=.14 if r==5 else .12
            t=radians(az)
            # Local coordinates in the plane of the tabletop.
            subset=np.s_[max(0,int(ty-214)):int(ty+165),max(0,tx-250):tx+242]
            X=(x[subset]-tx-4)/p
            Y=(y[subset]-ty+bottom*p*cos(radians(alt))+4)/(p*sin(radians(alt)))
            d=box(X*cos(t)-Y*sin(t),X*sin(t)+Y*cos(t),.449,.449,.089)
            shadow=.18*fade(.075,-.028,d)+.135*fade(.182,-.07,d)
            ink(bg[subset],shadow,'55515a')
        for o in a:bpy.data.objects.remove(o,do_unlink=True)
        curve=bpy.data.curves.new(name,'FONT')
        curve.body=name
        curve.size=30/ppm
        curve.space_character=1.13
        curve.align_x='CENTER'
        curve.align_y='CENTER'
        curve.materials.append(text)
        ob=bpy.data.objects.new('caption',curve)
        s.collection.objects.link(ob)
        ob.location=((cx-width/2)/ppm,(line-height/2)/ppm,0)
        for side in (-1,1):
            sl=np.s_[line-6:line+7,cx-321:cx+322]
            dx=(x[sl]-cx)*side
            dy=y[sl]-line
            ink(bg[sl],fade(1.12,.12,abs(dy))*fade(94,109,dx)*fade(318,115,dx)*.55,'7f98a6')
            ink(bg[sl],fade(4,3,abs(dx-98)+abs(dy)),'d09b42')
    paper(bg,span)
    save_render('out/sheet.png')

def loupe():
    s=clear()
    ortho(1650,1380,2.80)
    s.cycles.samples=12
    for i,n in enumerate(('ground00','ground31','ground41','ground21')):
        a=display('out',n)
        show(a,(i%2-.5)*1.386,.64-1.17*(i//2),24,47)
        for o in a:bpy.data.objects.remove(o,do_unlink=True)
    save_render('tmp/loupe.png')
def main():
    full=not args
    if full or 'refs' in args: contact('refs')
    if 'geo' in args:
        for idx in range(12): build(idx,True)
    if full or 'preview' in args: compile_all()
    if full or 'review' in args:
        inspection()
        gametest()
    if 'loupe' in args: loupe()
    if full or 'sheet' in args: sheet()
    if full or 'check' in args:
        import audit
        audit.run(names)

if __name__=='__main__': main()
