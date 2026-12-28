"""Proofs and contact sheet are Cycles emission renders of the reimported files."""
import bpy,math
from mathutils import Vector
def color(c):
    return tuple(((v/255+.055)/1.055)**2.4 if v>10 else v/3294.6 for v in bytes.fromhex(c))
def prepare(s,models,width,height,cam,material):
    cam(s,width,height)
    s.cycles.samples=10
    s.cycles.use_adaptive_sampling=False
    s.render.filter_size=1.25
    for ob in sum(models.values(),[]):ob.hide_render=False
    cache={}
    def ink(c):
        if c not in cache:cache[c]=material(c,col=color(c))
        return cache[c]
    def place(me,c,x,y,z):
        ob=bpy.data.objects.new('Page',me)
        ob.location=(x-width/2,height/2-y,z)
        s.collection.objects.link(ob)
        me.materials.append(ink(c))
        return ob
    def txt(text,x,y,size,c='263e67',align='CENTER',slant=0,spacing=1.09,bold=.04):
        me=bpy.data.curves.new('type','FONT')
        me.body=text
        me.space_character=spacing
        me.size=size
        me.align_x=align
        me.align_y='CENTER'
        me.shear=slant
        me.offset=bold
        place(me,c,x,y,3)
    def bar(x,y,w,h,c,slant=0,z=1):
        me=bpy.data.meshes.new('rule')
        me.from_pydata([(slant,0,0),(slant+w,0,0),(w,-h,0),(0,-h,0)],[],[(3,2,1,0)])
        return place(me,c,x,y,z)
    def paper(x,y,w,h,top,bottom):
        ob=bar(x,y,w,h,top,0,-1600)
        ma=ob.data.materials[0].copy()
        ob.data.materials[0]=ma
        n=ma.node_tree
        coord=n.nodes.new('ShaderNodeTexCoord')
        sep=n.nodes.new('ShaderNodeSeparateXYZ')
        stops=n.nodes.new('ShaderNodeValToRGB')
        stops.color_ramp.elements[0].color=(*color(bottom),1)
        stops.color_ramp.elements[1].color=(*color(top),1)
        n.links.new(coord.outputs['Generated'],sep.inputs[0])
        n.links.new(sep.outputs[1],stops.inputs[0])
        n.links.new(stops.outputs['Color'],n.nodes.get('Emission').inputs[0])
    return txt,bar,paper

def page(api):
    s,groups,cam,material,display,render,path=api
    w,h=1600,1960
    txt,bar,paper=prepare(s,groups,w,h,cam,material)
    s.cycles.samples=16
    def show(key,x,y,width,height,view):
        display(groups[key],x-w/2,h/2-y,width,height,view)
    navy,blue,pale='14254b','1157db','c1cee4'
    paper(-2,-2,w+4,450,'ffffff','e2ecf6')
    paper(-2,448,w+4,480,'f9fbfd','e5edf7')
    paper(-2,928,w+4,h-926,'fbfcff','edf3f9')
    for j,co in enumerate(('ffb610',blue,blue)):bar(38+j*17,27,12,31,co,10)
    txt('WINDBEND',97,43,45,navy,'LEFT',.24,1.072,.28)
    txt('HARBOUR',368,43,45,blue,'LEFT',.24,1.072,.28)
    txt('TRACKSIDE     /     11 MODELS',1556,45,20,'435b80','RIGHT',0,1.15)
    bar(40,77,1520,1.5,pale)
    show('ship',484,243,875,293,(.205,-1,.16))
    show('ship',1252,251,621,274,(-.91,1,.45))
    txt('ship',800,417,26,navy)
    bar(0,447,1600,2,pale)
    bar(914,474,1,423,pale)
    show('crane',278,675,484,387,(1,.38,.27))
    show('crane',704,675,357,386,(-.62,-1,.25))
    show('boat',1100,675,288,384,(.12,-1,.14))
    show('boat',1417,675,284,384,(-.66,1,.32))
    txt('crane',464,894,26,navy)
    txt('boat',1253,894,26,navy)
    bar(0,927,w,2,pale)
    bar(800,953,1,h-980,pale)
    for i,c in enumerate(['blue','green','red','sand']):
        y=930+i*254
        for k in [0,1]:
            name='box-'+c+('2' if k else '')
            dx=k*780
            show(name,dx+264,y+109,438,181,(1,.31,.295 if k==0 else .23))
            show(name,dx+646,y+109,260,181,(-.48,-1,.285))
            txt(name,dx+410,y+221,22.5,navy)
        if i<3:bar(40,y+253,1520,1.3,pale)
    for ob in sum(groups.values(),[]):ob.hide_render=True
    render(s,path/'sheet.png')
def study(api,keys,fn):
    s,groups,cam,material,display,render,path=api
    rh=702 if "crane" in keys else 440
    w,h=1900,rh*len(keys)
    txt,bar,paper=prepare(s,groups,w,h,cam,material)
    s.cycles.samples=6
    paper(-2,-2,w+4,h+4,'f1f7fd','d4deeb')
    for i,key in enumerate(keys):
        row=rh*i
        views=[(0,-1,0),(1,0,0),(0,1,0),(-1,0,0),(.65,-1,.37)]
        for j,d in enumerate(views):
            display(groups[key],200+j*359-w/2,h/2-row-170,335,285,d)
        # Apparent sizes on a 1280-wide screen with a 70 degree horizontal field of view
        for j,d in enumerate([75,150]):
            scale=640/math.tan(math.radians(35))/d
            if key=='ship':scale*=.75
            display(groups[key],-488+j*800,h/2-row-rh/2-150,225,132,(.72,-1,.14),scale=scale)
            txt('%d m'%round(d/(.75 if key=='ship' else 1)),711+j*800,row+rh/2+150,17)
        txt(key,30,row+rh/2+150,22,'14254b','LEFT')
        bar(0,row+rh-2,w,1,'a5b5cd')
    for ob in sum(groups.values(),[]):ob.hide_render=True
    render(s,path/fn)


def ride(api,key,origin,target,fov):
    s,groups,cam,material,display,render,path=api
    cam(s,1170,600)
    s.cycles.samples=7
    ob=s.camera
    ob.data.type='PERSP'
    ob.data.angle=math.radians(fov)
    ob.location=origin
    ob.rotation_euler=(Vector(target)-Vector(origin)).to_track_quat('-Z','Y').to_euler()
    s.world.use_nodes=True
    s.world.node_tree.nodes.get('Background').inputs[0].default_value=(*color('a3d7f4'),1)
    for group in groups.values():
        for ob in group:ob.hide_render=group is not groups[key]
    render(s,path/(key+'.png'))
