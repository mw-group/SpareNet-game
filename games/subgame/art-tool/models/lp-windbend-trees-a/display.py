"""Unlit studio contact sheet and a driver's-eye, true-scale proof."""
import bpy,mathutils,bmesh
import numpy as np
from math import pi,cos,sin,radians
from pathlib import Path

def rgb(hexcode):
    value=np.array([int(hexcode[q:q+2],16)/255 for q in (0,2,4)])
    return tuple(np.where(value<.04045,value/12.92,((value+.055)/1.055)**2.4))
def emission(c):
    mat=bpy.data.materials.new('Proof ink')
    nd=mat.node_tree.nodes; links=mat.node_tree.links
    out=nd.get('Material Output')
    em=nd.new('ShaderNodeEmission')
    links.new(em.outputs[0],out.inputs[0])
    if c is not None:em.inputs[0].default_value=(*rgb(c),1)
    else:
        vc=nd.new('ShaderNodeVertexColor')
        vc.layer_name='Ink'
        links.new(vc.outputs[0],em.inputs[0])
    return mat
def load(name,showmat):
    bpy.ops.import_scene.gltf(filepath=str(Path('out',name+'.glb').resolve()))
    model=bpy.context.selected_objects[0]
    showmat(model,False)
    model.rotation_mode='XYZ'
    return model
def above_ground(ob):
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_co=(0,0,0),plane_no=(0,0,1),clear_inner=True)
    bm.to_mesh(ob.data);bm.free();ob.data.update()
def sheet(clear,ortho,showmat):
    s=clear()
    w,h=1600,2060
    s.cycles.samples=16
    s.render.filter_size=1.22
    palette=emission(None)
    def coord(x,y,d):return ((x-w/2)/100,d,(h/2-y)/100)
    def panel(verts,faces,colors,depth):
        me=bpy.data.meshes.new('Paper')
        me.from_pydata([coord(x,y,depth) for x,y in verts],[],faces)
        me.update()
        att=me.color_attributes.new('Ink','FLOAT_COLOR','POINT')
        att.data.foreach_set('color',np.array([(*c,1) for c in colors],np.float32).ravel())
        obj=bpy.data.objects.new('Paper',me)
        s.collection.objects.link(obj)
        me.materials.append(palette)
    def quad(x,y,w,h,t,b=None,skew=0,depth=8):
        panel([(x+skew,y),(x+w+skew,y),(x+w,y+h),(x,y+h)],[[0,1,2,3]],[rgb(t)]*2+[rgb(b or t)]*2,depth)
    def label(x,y,txt,sz,c,slant=0,spacing=1,align='CENTER'):
        font=bpy.data.curves.new('Caption','FONT')
        font.body=txt
        font.align_x=align;font.align_y='CENTER'
        font.shear=slant
        font.space_character=spacing
        font.size=sz/100
        font.resolution_u=16
        obj=bpy.data.objects.new('Caption',font)
        s.collection.objects.link(obj)
        obj.location=coord(x,y,-6)
        obj.rotation_euler=(pi/2,0,0)
        font.materials.append(emission(c))
    def shadow(x,y,rx,ry,top,bottom,f):
        verts=[];faces=[];colors=[]
        segs=56
        for k in range(14):
            r=k/13
            for j in range(segs):
                a=2*pi*j/segs
                u=rx*r*cos(a);v=ry*r*sin(a)
                c=np.array(rgb(top))*(1-f-v/rowh)+np.array(rgb(bottom))*(f+v/rowh)
                verts.append((x+u,y+v))
                t=(1-r*r)**2
                colors.append(tuple(c*(1-.24*t)+np.array([.027,.053,.098])*t))
                if k:
                    b=k*segs+j
                    d=k*segs+(j+1)%segs
                    faces.append((b-segs,d-segs,d,b))
        panel(verts,faces,colors,4.5)
    quad(-5,-5,w+10,h+10,'ffffff',depth=13)
    quad(-1,0,w+2,91,'ffffff','f6f9fd',depth=10)
    for j,c in enumerate(['ffbe0c','1645d7','0a54e7']):
        quad(42+17*j,31,12,31,c,skew=10)
    label(110,46,'WINDBEND',49,'102556',.238,1.07,'LEFT')
    label(411,46,'ROADSIDE',49,'124fe2',.238,1.07,'LEFT')
    label(1553,48,'FLORA     /     01',22,'39567b',0,1.26,'RIGHT')
    quad(40,88,1520,1.6,'bbcbe1')
    rows=[
        (502,'f7fafe','e9f0fa', [('maple',-9,149),('pine',-11,149)]),
        (502,'f7fafe','e6eff9', [('cedar',6,-143),('cedar2',-6,139)]),
        (490,'d3e3f2','b7cee6', [('fir',4,-141),('fir2',4,140)]),
        (476,'f5f9fd','e6eef9', [('bamboo',13,152),('moss',-12,147)])]
    top=90
    for row,(rowh,t,b,items) in enumerate(rows):
        quad(-1,top,w+2,rowh,t,b,depth=10)
        quad(799.35,top+29,1.3,rowh-58,'bdd0e5' if row!=2 else 'a3bcd5')
        if row:quad(-1,top,w+2,1.4,'b9cde3')
        for col,(name,front,other) in enumerate(items):
            model=load(name,showmat)
            above_ground(model)
            center=400+800*col
            label(center,top+rowh-32,name.upper(),25,'224e85' if row!=2 else '183f70',0,1.31)
            for view,angle in enumerate([front,other]):
                ob=model
                if view:
                    ob=model.copy()
                    s.collection.objects.link(ob)
                pitch=([7,21] if name=='moss' else [2,8])[view]
                rot=mathutils.Euler((radians(pitch),0,-radians(angle)),'ZXY').to_matrix()
                ob.rotation_euler=rot.to_euler()
                pts=np.array([v.co[:] for v in ob.data.vertices])@np.array(rot).T
                ext=np.ptp(pts,axis=0)
                sw={'cedar':143,'cedar2':151,'bamboo':155,'maple':188,'pine':180,'moss':193,'fir':174,'fir2':178}[name]
                factor=min((rowh-91)/ext[2],(sw*2-24)/ext[0])
                if name=='moss':factor=min(factor,134)
                f=(rowh-62)/2+10
                x=center+sw*(2*view-1)
                cx=x-((pts[:,0].min()+pts[:,0].max())/2)*factor
                cy=top+f+((pts[:,2].max()+pts[:,2].min())/2)*factor
                ob.scale=(factor/100,)*3
                ob.location=coord(cx,cy,0)
                rx=70 if name not in ['bamboo','moss'] else (97 if name=='bamboo' else 180)
                ry=11 if not view else 14
                if name=='moss':ry=52 if view else 27
                sy=cy+(21 if view else 6) if name=='moss' else cy
                shadow(cx,sy,rx,ry,t,b,(sy-top)/rowh)
        top+=rowh
    ortho(s,w,h,h/100,'out/sheet.png')
def distance(clear,showmat):
    s=clear()
    s.world=bpy.data.worlds.new('Clear sky')
    s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.495,.73,.96,1)
    s.render.film_transparent=False
    s.cycles.samples=10
    s.render.resolution_x=1856
    s.render.resolution_y=880
    bpy.ops.mesh.primitive_plane_add(size=700)
    bpy.context.object.data.materials.append(emission('a1bd73'))
    camera=bpy.data.cameras.new('Road')
    cam=bpy.data.objects.new('Road',camera)
    s.collection.objects.link(cam)
    cam.location=(0,0,1.55)
    cam.rotation_euler=(pi/2+.107,0,0)
    camera.clip_end=500
    camera.lens=17.5
    camera.sensor_width=36
    s.camera=cam
    for i,name in enumerate(['maple','cedar','fir','pine','bamboo','fir2','cedar2','moss']):
        ob=load(name,showmat)
        for k in range(3):
            o=ob if not k else ob.copy()
            if k:s.collection.objects.link(o)
            x,depth=[(-.745,10),(-.525,26),(-.315,18),(-.097,20),(.118,18),(.322,14),(.551,22),(.817,5)][i]
            if k:x=(-.2+i*.048)*(1 if k==1 else .33);depth=[0,85,150][k]
            o.location=(x*depth,depth,0)
            o.rotation_euler.z=radians(18+131*k)
    s.render.filepath=str(Path('tmp/track.png').resolve())
    bpy.ops.render.render(write_still=True)
