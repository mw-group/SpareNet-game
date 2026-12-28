"""Unlit contact sheet. All geometry in the views comes from the reimported GLB."""
import bpy,math,os,numpy as np
def studio(scene):
    world=scene.world
    n=world.node_tree.nodes
    l=world.node_tree.links
    a=n.new('ShaderNodeTexCoord')
    b=n.new('ShaderNodeVectorMath');b.operation='DOT_PRODUCT'
    b.inputs[1].default_value=(0,0,-1)
    l.new(a.outputs['Normal'],b.inputs[0])
    c=n.new('ShaderNodeMath');c.operation='ADD';c.inputs[1].default_value=.5
    l.new(b.outputs[1],c.inputs[0])
    d=n.new('ShaderNodeValToRGB')
    l.new(c.outputs[0],d.inputs[0])
    ramp=d.color_ramp
    ramp.elements.remove(ramp.elements[1])
    for i,(loc,color) in enumerate([(0,(.40,.115,.073,1)),(.39,(.692,.308,.154,1)),(.481,(.92,.516,.278,1)),(.496,(1,.605,.355,1)),(.535,(1,.806,.558,1)),(.626,(.66,.765,.767,1)),(.845,(.208,.517,.703,1)),(1,(.112,.3,.53,1))]):
        t=ramp.elements.new(loc) if i else ramp.elements[0]
        t.position=loc;t.color=color
    ramp.interpolation='EASE'
    l.new(d.outputs[0],n['Background'].inputs[0])
def shots(scene,look):
    studio(scene)
    overlay=title(scene)
    look('tmp/hero',(.148,5.28,1.17),(-.06,-4.8,.80),26.3,1600,914)
    for o in overlay:o.hide_render=True
    look('tmp/reverse',(2.53,-23.91,2.20),(-.09,-17.02,1.115),27.5,911,518)
    look('tmp/detail',(-.45,-14.82,1.04),(-.03,-17.54,.931),29,681,518)
    sheet()
def title(scene):
    # Lettering on the contact sheet only, set in Blender's built-in font
    c=scene.camera
    ratio=36/26.3/1600
    stuff=[]
    def ink(name,r,g,b):
        m=bpy.data.materials.new(name);m.use_nodes=True
        t=m.node_tree.nodes.new('ShaderNodeEmission')
        t.inputs[0].default_value=(r,g,b,1)
        m.node_tree.links.new(t.outputs[0],m.node_tree.nodes.get('Material Output').inputs[0])
        return m
    cream=ink('cream',1,.878,.676)
    cherry=ink('oxblood',.505,.037,.079)
    def add(data,m,x,y,dist):
        o=bpy.data.objects.new('Letterpress',data)
        scene.collection.objects.link(o);o.parent=c
        o.location=(x*ratio*dist,y*ratio*dist,-dist)
        o.scale=(ratio*dist,)*3
        data.materials.append(m)
        stuff.append(o)
    for offset,m in [(1.7,cream),(0,cherry)]:
        data=bpy.data.curves.new('hall2','FONT')
        data.body='hall2';data.align_x='CENTER';data.align_y='CENTER'
        data.size=62;data.space_character=1.09;data.shear=.17;data.offset=offset
        add(data,m,0,389-offset*.58,.15+offset*.01)
    for s in [-1,1]:
        data=bpy.data.meshes.new('Twinkle')
        verts=[(x*s,y,0) for x,y in [(0,19),(3,4),(15,0),(3,-4),(0,-19),(-3,-4),(-15,0),(-3,4)]]
        faces=[list(range(8))]
        for dx,dy,w in [(13,0,84),(8,6,57),(8,-6,57)]:
            start=len(verts)
            verts+= [((dx+x)*s,dy+y,0) for x,y in [(0,-1.4),(w,0),(0,1.4)]]
            faces.append([start+i for i in range(3)])
        data.from_pydata(verts,[],faces)
        add(data,cream,104*s,389,.165)
    return stuff
def sheet():
    canvas=np.empty((1440,1600,4),dtype='f')
    canvas[:]=[.988,.935,.851,1]
    for name,x,y in [('hero',0,526),('reverse',0,0),('detail',919,0)]:
        img=bpy.data.images.load(os.path.abspath('tmp/'+name+'.png'))
        img.colorspace_settings.name='Non-Color'
        w,h=img.size
        tmp=np.empty(w*h*4,'f')
        img.pixels.foreach_get(tmp)
        canvas[y:y+h,x:x+w]=tmp.reshape(h,w,4)
    out=bpy.data.images.new('hall2',width=1600,height=1440,alpha=False)
    out.colorspace_settings.name='Non-Color'
    out.pixels.foreach_set(canvas.ravel())
    out.filepath_raw=os.path.abspath('out/sheet.png')
    out.file_format='PNG'
    out.save()
