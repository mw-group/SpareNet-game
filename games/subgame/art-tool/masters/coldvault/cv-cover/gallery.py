"""Offscreen contact prints, with one actual shaded floor for each camera."""
import bpy,math,numpy as np
from mathutils import Matrix,Vector
from pathlib import Path
def setup(scope):
    globals().update(scope)
    global lights,bg,floor,worldcolor
    worldcolor=world.node_tree.nodes['Background'].inputs['Color']
    bg=(.033,.042,.052,1)
    lights=[]
    def light(name,pos,power,size,tint):
        lamp=bpy.data.lights.new(name,'AREA')
        lamp.energy=power;lamp.shape='DISK';lamp.size=size;lamp.color=tint
        obj=bpy.data.objects.new(name,lamp)
        scene.collection.objects.link(obj)
        obj.location=pos
        obj.rotation_euler=(Vector((0,0,.74))-obj.location).to_track_quat('-Z','Y').to_euler()
        lights.append(obj)
    light('Muslin',(-3.8,-3.4,5.3),466,4.7,(1,.83,.65))
    light('Skylight',(1.8,2.4,4.0),326,3.45,(.72,.84,1))
    light('Card',(3.35,-1.6,1.95),92,4,(.77,.88,1))
    # shadow receiver
    material0=material('Slate',color=bg)
    nodes=material0.node_tree.nodes;link=material0.node_tree.links.new
    ao=nodes.new('ShaderNodeAmbientOcclusion')
    ao.inputs['Color'].default_value=bg;ao.inputs['Distance'].default_value=.64;ao.samples=3
    mult=nodes.new('ShaderNodeMath');mult.operation='POWER';mult.inputs[1].default_value=2.5
    link(ao.outputs[1],mult.inputs[0]);link(mult.outputs[0],nodes.get('Emission').inputs['Strength'])
    bpy.ops.mesh.primitive_plane_add(size=120,location=(0,0,-.002))
    floor=bpy.context.object;floor.data.materials.append(material0)
    floor.visible_diffuse=False;floor.visible_glossy=False;floor.visible_shadow=False
    # Use the red occlusion channel to attenuate ambient light on the turntable.
    nd=game.node_tree.nodes;ln=game.node_tree.links.new
    mix=nd.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.45
    sh=nd['Principled BSDF'];albedo=sh.inputs['Base Color'].links[0].from_socket
    ln(albedo,mix.inputs[1]);ln(next(n for n in nd if n.type=='SEPARATE_COLOR').outputs[0],mix.inputs[2])
    ln(mix.outputs[0],sh.inputs['Base Color'])
    scene.cycles.max_bounces=1
    scene.cycles.use_adaptive_sampling=False
    scene.cycles.filter_width=1.35
    scene.render.dither_intensity=0
def mode(lit):
    for ob in lights:ob.hide_render=not lit
    floor.hide_render=not lit
    worldcolor.default_value=(.34,.394,.48,1) if lit else bg
def portrait(name,a,e,i,spp):
    obj=objects[name]
    lit=i<2;mode(lit)
    w,h=[(578,355),(530,355),(412,355)][i]
    page(w,h)
    scene.cycles.samples=spp if lit else max(7,spp//2)
    R=Matrix.Rotation(math.radians(a),4,'Z')
    E=Matrix.Rotation(math.radians(e),4,'X')
    x=[R@v.co for v in obj.data.vertices]
    size=1.96/max(np.ptp(np.array(x),axis=0))
    v=np.array([E@p for p in x])*size
    dim=np.ptp(v,axis=0)
    unit=min((w-50)/dim[0],(h-51)/dim[2])
    m=(v.max(0)+v.min(0))*.5
    cam.location=E.inverted()@Vector((m[0],-15,m[2]-.02))
    cam.rotation_euler=(math.radians(90-e),0,0)
    camera.ortho_scale=w/unit
    obj.matrix_world=Matrix.Scale(float(size),4)@R
    obj.hide_render=False;obj.data.materials[0]=game if lit else flat
    printpage('hd/'+name+'-'+str(i)+'.png')
    obj.hide_render=True;obj.matrix_world=Matrix.Identity(4);obj.data.materials[0]=flat
def plates(samples):
    for name in objects:
        az,el,back,tilt={
         'crate':(32,22,202,13),'crate-low':(29,19,202,14),'crate-steel':(31,24,207,13),
         'container':(47,17,218,13),'barrel':(38,30,211,11),'barrel-three':(24,23,213,29),
         'barrier':(27,16,206,12),'sandbags':(29,22,203,13),'pallets':(29,19,220,27),'gold':(26,18,204,12)
        }[name]
        for i,(a,e) in enumerate([(az,el),(back,tilt),(az,el)]):
            portrait(name,a,e,i,samples)
def closeups():
    camera.type='PERSP';camera.lens=28
    mode(True);floor.hide_render=True
    scene.cycles.samples=16
    for name,eye,target in [
        ('crate-steel',(.48,-1.09,1.135),(.56,-.43,.78)),
        ('container',(-2.17,-.59,1.25),(-1.36,-.45,1.042)),
        ('barrel',(.34,-.68,1.162),(.02,-.07,.69)),
        ('crate',(-.68,-1.22,1.38),(-.43,-.52,.99)),
        ('sandbags',(-.55,-.945,1.087),(-.37,-.23,.792)),
        ('gold',(-.15,-1.08,1.119),(.03,-.34,.86))]:
        if name not in objects:continue
        page(900,600)
        cam.location=eye
        cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        o=objects[name];o.hide_render=False
        o.data.materials[0]=game
        printpage(f'hd/near-{name}.png')
        o.hide_render=True;o.data.materials[0]=flat
    camera.type='ORTHO'
def contact():
    mode(False)
    page(1600,4450)
    scene.cycles.samples=6
    scene.cycles.max_bounces=0
    cam.location=(0,-40,0);cam.rotation_euler=(math.pi/2,0,0)
    camera.type='ORTHO'
    w,h=1600,4450
    def ink(name,r,g,b):
        return material(name,color=tuple((i/255)**2.22 for i in (r,g,b))+(1,))
    title=ink('Bone',240,236,220)
    faint=ink('Dust',176,189,193)
    rule=ink('Line',87,102,108)
    mark=ink('Safety',235,166,77)
    def draw(data,finish,x,y,z):
        obj=bpy.data.objects.new('proof',data)
        scene.collection.objects.link(obj)
        obj.location=((x-w/2)/100,z,(h/2-y)/100)
        obj.rotation_euler=(math.pi/2,0,0)
        data.materials.append(finish)
        printpage.__globals__['items'].append(obj)
        return obj
    def label(message,x,y,sz,finish,right=False,spacing=1):
        data=bpy.data.curves.new('index','FONT')
        data.body=message;data.size=sz/100;data.align_y='CENTER'
        data.align_x='RIGHT' if right else 'LEFT';data.space_character=spacing
        draw(data,finish,x,y,-7)
    def line(x,y,w,h,finish):
        me=bpy.data.meshes.new('rule')
        me.from_pydata([(0,0,0),(w/100,0,0),(w/100,-h/100,0),(0,-h/100,0)],[],[(0,1,2,3)])
        draw(me,finish,x,y,6)
    label('Canyon Research Station',45,66,58,title)
    label('FIELD EQUIPMENT    /    COVER',1554,49,23,mark,True,1.13)
    label('10 props     •     4096 × 4096 shared atlas',1554,86,23,faint,True)
    line(46,125,1508,2,mark)
    label('01    /    SOFT LIGHT',48,161,22,faint,False,1.15)
    label('02    /    REVERSE',625,161,22,faint,False,1.15)
    label('03    /    BASE COLOUR',1152,161,22,mark,False,1.15)
    for i,name in enumerate(objects):
        y=192+i*421
        line(46,y,1508,1.5,rule)
        label('%02d'%(i+1),47,y+36,27,mark)
        label(name,105,y+34,36,title)
        label(' × '.join(('%g'%u) for u in specs[name][:3])+' m',1320,y+36,24,faint,True)
        label(f'{stats[name][0]:,} tris',1553,y+36,24,title,True)
    line(46,4400,1508,2,mark)
    printpage('hd/index.png')
    def pixels(path):
        im=bpy.data.images.load(str(ROOT/path));a=np.empty((im.size[1],im.size[0],4),'f')
        im.pixels.foreach_get(a.ravel());bpy.data.images.remove(im)
        return a[::-1].copy()
    col=pixels('hd/index.png')
    for i,name in enumerate(objects):
        y=192+i*421+61
        for j,x in enumerate([32,610,1140]):
            image=pixels('hd/'+name+'-'+str(j)+'.png')
            H,W=image.shape[:2]
            # Feather only the empty margins of the floor
            p,q=np.indices((H,W))
            f=np.minimum(np.minimum(p,H-p),np.minimum(q,W-q))
            f=np.clip(f/19.,0,1)[...,None]
            roi=col[y:y+H,x:x+W];roi[:]=roi*(1-f)+image*f
    output=bpy.data.images.new('Review',width=w,height=h,alpha=False)
    output.pixels.foreach_set(col[::-1].copy().ravel())
    output.filepath_raw=str(ROOT/'out/sheet.png');output.file_format='PNG';output.save()
    bpy.data.images.remove(output)
