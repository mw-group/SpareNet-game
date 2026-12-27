"""Presentation-only scene rebuilt by importing the GLBs in an empty file.
The models use image colour straight into emission with Standard / sRGB.
No hall geometry, lights or presentation overrides enter the exports.
"""
import bpy, math
from pathlib import Path
from math import cos,sin,pi,sqrt
from mathutils import Vector
ROOT=Path(__file__).resolve().parent
TMP=ROOT/'tmp'
def rgb(hexcode):
    def linear(t):
        return t/12.92 if t<.04045 else ((t+.055)/1.055)**2.4
    return (*[linear(x/255) for x in bytes.fromhex(hexcode)],1)
def setup(sky):
    global sc,eye,cam,images
    bpy.ops.wm.read_factory_settings(use_empty=True)
    images={}
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=4
    sc.cycles.max_bounces=0
    sc.cycles.use_denoising=False
    sc.cycles.use_adaptive_sampling=False
    sc.render.film_transparent=False
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.dither_intensity=0
    sc.world=bpy.data.worlds.new('Paper')
    sc.world.use_nodes=True
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=rgb(sky)
    sc.view_settings.view_transform='Standard'
    cam=bpy.data.cameras.new('Camera')
    eye=bpy.data.objects.new('Camera',cam)
    sc.collection.objects.link(eye);sc.camera=eye
def aim(eye_pos,at,width,focal=None):
    eye.location=eye_pos
    eye.rotation_euler=(Vector(at)-Vector(eye_pos)).to_track_quat('-Z','Y').to_euler()
    cam.type='ORTHO' if focal is None else 'PERSP'
    if focal is None:cam.ortho_scale=width
    else:cam.lens=focal
def snap(filename,w,h):
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.filepath=str(TMP/(filename+'.png'))
    bpy.ops.render.render(write_still=True)
def flat(color=None,texture=None,value=1.,culled=False):
    mat=bpy.data.materials.new("Emission")
    mat.use_nodes=True
    tree=mat.node_tree
    tree.nodes.clear()
    node=tree.nodes.new
    join=tree.links.new
    e=node('ShaderNodeEmission')
    e.inputs['Strength'].default_value=value
    out=node('ShaderNodeOutputMaterial')
    if texture:
        im=node('ShaderNodeTexImage')
        im.image=texture
        join(im.outputs[0],e.inputs['Color'])
    else:e.inputs['Color'].default_value=rgb(color)
    if not culled:join(e.outputs[0],out.inputs[0])
    else:
        mix=node('ShaderNodeMixShader')
        join(node('ShaderNodeNewGeometry').outputs['Backfacing'],mix.inputs[0])
        join(e.outputs[0],mix.inputs[1])
        join(node('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[2])
        join(mix.outputs[0],out.inputs[0])
    return mat
def load(kind,x=0,y=0,z=0,far=False):
    name='sw-high'+kind+('-far' if far else '')
    bpy.ops.import_scene.gltf(filepath=str(ROOT/'out'/(name+'.glb')))
    obj=bpy.context.selected_objects[0]
    obj.location=(x,y,z)
    obj.rotation_mode='XYZ'
    m=obj.data.materials[0]
    image=next(n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
    obj.data.materials[0]=flat(texture=image,culled=True)
    return obj
def geo(name,v,f,m,uv=None):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(v,[],f)
    obj=bpy.data.objects.new(name,mesh)
    sc.collection.objects.link(obj)
    mesh.materials.append(m)
    if uv:
        uvmap=mesh.uv_layers.new()
        for l in mesh.loops: uvmap.data[l.index].uv=uv(v[l.vertex_index],l.vertex_index)
    return obj
def quad(m,a,b,c,d,uv):
    geo('Plane',[a,b,c,d],[(0,1,2,3)],m,uv)
def texmat(name,value):
    if name not in images: images[name]=bpy.data.images.load(str(ROOT/'refs'/(name+'.jpg')))
    return flat(texture=images[name],value=value)
def person(x,y):
    # A scale figure only. Back turned, weight on the right foot.
    coat=flat('302b29'); fold=flat('282423'); dark=flat('211f1e')
    mantle=flat('393330'); sole=flat('1d1b19'); hair=flat('242121')
    def form(mat,rows,n=16,tilt=0):
        v=[]; f=[]
        for k,(h,cx,cy,rx,ry) in enumerate(rows):
            for i in range(n):
                t=2*pi*i/n
                v.append((x+cx+rx*cos(t),y+cy+ry*sin(t),h+tilt*cos(t)))
                a=k*n+i;b=k*n+((i+1)%n)
                if k:f.append((a-n,b-n,b,a))
        f.extend([list(range(n))[::-1],list(range((len(rows)-1)*n,len(rows)*n))])
        geo('Figure',v,f,mat)
    for s in [-1,1]:
        off=s*.135
        sy=.03 if s==1 else -.041
        form(sole,[(0,off,sy+.043,.059,.127),(.035,off,sy+.043,.063,.137),(.07,off,sy+.04,.06,.125),(.13,off,sy,.05,.065)])
        form(dark,[(.044,off,sy,.061,.077),(.17,off,sy,.046,.053),(.33,off,sy+.01,.068,.071),(.401,off*.97,sy+.01,.061,.068),(.416,off*.97,sy+.01,.072,.074),(.435,off*.97,sy+.01,.07,.07)])
        form(fold,[(.37,off,sy,.056,.062),(.51,off*.96,sy+.016,.066,.078),(.54,off*.9,sy+.025,.073,.080),(.73,off*.83,sy,.095,.10),(.96,off*.69,.0,.101,.119)])
        form(fold,[(.844,s*.308,.06,.031,.036),(.886,s*.313,.063,.042,.04),(.967,s*.306,.049,.04,.042),(.996,s*.30,.035,.043,.05),(1.093,s*.296,.012,.053,.058),(1.161,s*.285,0,.056,.063),(1.22,s*.268,.0,.05,.055)])
        form(coat,[(1.12,s*.283,.0,.059,.068),(1.162,s*.293,.0,.067,.075),(1.245,s*.270,.0,.071,.083),(1.407,s*.225,.0,.084,.1),(1.47,s*.18,.0,.073,.092)])
    form(coat,[(.75,.0,0,.24,.164),(.797,.005,0,.239,.16),(.934,.018,0,.195,.134),(1.073,.018,0,.157,.112),(1.29,.013,.0,.197,.134),(1.409,.012,.0,.228,.141),(1.475,.008,.0,.176,.108),(1.52,.002,.0,.094,.08)],tilt=.013)
    form(fold,[(1.004,.019,.0,.181,.126),(1.077,.02,.0,.171,.122)])
    form(fold,[(1.43,.0,0,.073,.069),(1.63,0,.015,.074,.069)])
    form(mantle,[(1.362,-.058,-.022,.208,.153),(1.425,.0,-.02,.269,.149),(1.51,.0,-.012,.155,.133),(1.542,.0,.0,.101,.114)],tilt=.028)
    form(coat,[(1.46,0.,-.013,.132,.13),(1.513,0,-.013,.15,.145),(1.558,-.008,-.012,.116,.114)],tilt=-.011)
    form(hair,[(1.52,-.008,.014,.069,.077),(1.608,-.008,.011,.097,.108),(1.691,-.012,0,.106,.119),(1.746,-.01,0,.095,.106),(1.783,-.008,0,.067,.077),(1.8,-.01,0,.021,.027)],n=20)
def hall():
    setup('fffaf5')
    wx,ax,bx=-7.12,.86,8.59
    load('round',wx,0,1.1)
    load('arch',ax,0,0)
    load('blind',bx,-.4,0)
    white=texmat('white',.795)
    shade=texmat('white',.318)
    side=texmat('white',.72)
    def wall(a,b,h,k):
        for y in [-.4,.4]:
            quad(white,(a,y,h),(b,y,h),(b,y,k),(a,y,k),paper)
    def paper(p,i):
        return (p[0]/15.4+.301,p[2]/7.7-.069)
    wall(-12,wx-2.5,0,10);wall(wx-2.5,wx+2.5,0,1.1);wall(wx-2.5,wx+2.5,7,10)
    wall(wx+2.5,ax-3.5,0,10);wall(ax-3.5,ax+3.5,8.4,10)
    wall(ax+3.5,12,0,10)
    # Plaster infill follows the square holes up to the stone.
    for x,cz,a,b,circle in [(wx,4.05,2.50,2.95,True),(ax,4.9,3.5,3.5,False)]:
        for sign in [-1,1]:
            for zsign in ([-1,1] if circle else [1]):
                for y in [-.4,.4]:
                    loop=[(x+sign*a,y,cz+zsign*b)]
                    loop+=[(x+sign*a*cos(t*pi/64),y,cz+zsign*b*sin(t*pi/64)) for t in range(33)]
                    geo('Plaster',loop,[(0,i,i+1) for i in range(1,len(loop)-1)],white,paper)
    # Walled opening, a third lower in display value. Mask edge hidden inside the frame.
    ring=[(bx+1.736,-.402,0)]+[(bx+1.736*cos(t*pi/48),-.402,3+1.736*sin(t*pi/48)) for t in range(49)]+[(bx-1.736,-.402,0)]
    geo('Blocked',ring,[tuple(range(len(ring)))],shade,paper)
    for a in [12,-12]:
        quad(side,(a,-25,0),(a,.4,0),(a,.4,10),(a,-25,10),lambda p,i:(p[1]/15.4+.505,p[2]/7.7-.069))
    # Reuse the existing two-stone painting underfoot.
    floor=texmat('high',1.08)
    # Ground contact for the scale figure on the room floor only.
    t=floor.node_tree
    vector=t.nodes.new("ShaderNodeNewGeometry")
    dist=t.nodes.new("ShaderNodeVectorMath")
    dist.operation='DISTANCE'
    dist.inputs[1].default_value=(-.845,-3.4,0.)
    t.links.new(vector.outputs['Position'],dist.inputs[0])
    fade=t.nodes.new("ShaderNodeMapRange")
    fade.interpolation_type='SMOOTHERSTEP'
    for inp,val in [('From Min',.02),('From Max',.62),('To Min',.48),('To Max',1.11)]:
        fade.inputs[inp].default_value=val
    t.links.new(dist.outputs['Value'],fade.inputs[0])
    t.links.new(fade.outputs[0],next(n for n in t.nodes if n.type=='EMISSION').inputs['Strength'])
    for i in range(8):
        for j in range(7):
            x=-14.2+4*j
            y=.42-1.72*i
            u=(546.7,1021) if (i+j)%3!=0 else (1021,546.7)
            v=(64+i%3,252) if (i*2+j)%3 else (252,66)
            quad(floor,(x,y,0),(x+4,y,0),(x+4,y-1.72,0),(x,y-1.72,0),
                 lambda p,k:(u[int(k in [1,2])]/1024,1.-v[k//2]/1024))
    # Long, quiet boards crossing the ceiling, sampled from the same atlas.
    ceil=texmat('high',1.)
    # The mock-up uses the existing wood with a uniform coat of whitewash.
    tree=ceil.node_tree
    wash=tree.nodes.new('ShaderNodeMixRGB')
    wash.inputs[0].default_value=.52
    wash.inputs[2].default_value=rgb('e2dbd3')
    tree.links.new(next(n for n in tree.nodes if n.type=='TEX_IMAGE').outputs['Color'],wash.inputs[1])
    tree.links.new(wash.outputs[0],next(n for n in tree.nodes if n.type=='EMISSION').inputs[0])
    for i in range(7):
        for j in range(6):
            x=-12+4*j
            y=.4-2.6*i
            u=(275.,539.) if (i+j)%3 else (539.,275.)
            v=(14.,402.) if (i+j)%2==0 else (402.,14.)
            quad(ceil,(x,y,10),(x+4,y,10),(x+4,y-2.6,10),(x,y-2.6,10),
                 lambda p,k:(u[k//2]/1024,1-v[int(k in [1,2])]/1024))
    person(-.845,-3.4)
    aim((-2.9,-15.92,2.25),(-.57,-.4,4.36),0,21.1)
    snap('hall',3200,1712)
def models(rear=False):
    setup('f3efe8')
    # Three independent turntable views each. Keep the blind open to the rear.
    for k,H in [('round',6.2),('arch',8.85),('blind',5)]:
        if rear and k!='blind': continue
        obj=load(k)
        obj.location.z=-H/2 if k!='round' else -2.95
        for i,(yaw,elev) in enumerate([(0,0),(49,12),(196,5)]):
            if rear and i!=2: continue
            if k=='blind' and i==2: yaw=245;elev=11
            obj.rotation_euler.z=math.radians(yaw)
            el=math.radians(elev)
            aim((0,-24*cos(el),24*sin(el)),(0,0,0),H*1.19)
            snap(k+str(i),1024,1120)
        obj.hide_render=True
    if rear: return
    # 45 metres at 1600 px and 64 degrees horizontal field of view.
    for k,H in [('round',6.2),('arch',8.85),('blind',5)]:
        for far in [False,True]:
            obj=load(k,far=far)
            obj.location.z=.15 if k=='round' else 0
            for i,yaw in enumerate([0,43]):
                obj.rotation_euler.z=math.radians(yaw)
                aim((0,-45,1.65),(0,0,H*.5),0,28.8*1600/400)
                snap(k+('Far' if far else 'Near')+str(i),800,600)
            obj.hide_render=True
