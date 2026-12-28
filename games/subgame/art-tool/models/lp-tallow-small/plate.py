"""Studio board. The background and labels are outside the game exports."""
import bpy,numpy as np,math,os
from studio import savepixels,cc,ga
width=1600
height=1340
setup=[
    [(229,328,6,11,405),(623,328,159,30,403)],
    [(1047,328,-7,4,466),(1364,328,140,11,466)],
    [(235,961,28,-8,574),(611,961,172,19,574)],
    [(1040,961,174,4,554),(1383,961,-40,9,554)]
]
def paint(name):
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    n=mat.node_tree
    em=n.nodes.new('ShaderNodeEmission')
    n.links.new(em.outputs[0],n.nodes.get('Material Output').inputs[0])
    return mat,em
def label(body,x,y,px,pigment,align='CENTER',track=1.1):
    font=bpy.data.curves.new(body,'FONT')
    font.body=body;font.size=px/100;font.space_character=track
    font.align_x=align;font.align_y='CENTER'
    ob=bpy.data.objects.new(body,font)
    bpy.context.scene.collection.objects.link(ob)
    ob.rotation_euler=(math.pi/2,0,0)
    ob.location=((x-width/2)/100,-8,(height/2-y)/100)
    font.materials.append(pigment)
def draw(footprints):
    h,w=height,width
    y,x=np.mgrid[:h,:w].astype(np.float32)
    radiance=.78*ga(y-331,264)+.87*ga(y-951,312)
    a=np.float32([34,44,59])+cc(radiance*(.64+.40*ga(x-800,916)))*np.float32([33,37,44])
    for idx,cx,cy,scale in footprints:
        if idx==2:continue
        sx,sy,gain=[(113,15,.79),(63,6,.37),(0,0,0),(95,11,.79)][idx]
        a*=cc(1-gain*ga(x-cx,sx)*ga(y-cy+2,sy)*.83)
        a*=cc(1-gain*ga(x-cx,sx*1.38)*ga(y-cy+2,sy*1.51)*.4)
    a[644,42:1558]=[115,111,103]
    a[41,291:1008]=[165,143,112]
    a+=np.random.default_rng(41).uniform(-.63,.63,(h,w,1))
    savepixels('tmp/backdrop.png',a)
    m,e=paint('Slate')
    n=m.node_tree;tex=n.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(os.path.abspath('tmp/backdrop.png'))
    tex.extension='EXTEND'
    n.links.new(tex.outputs[0],e.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,12,0),rotation=(math.pi/2,0,0))
    bg=bpy.context.object;bg.scale=(w/100,h/100,1)
    bg.data.materials.append(m)
    brass,e=paint('Brass');e.inputs[0].default_value=(1,.581,.156,1)
    stone,e=paint('Chalk');e.inputs[0].default_value=(.49,.59,.679,1)
    label('TALLOW',44,40,42,brass,'LEFT',1.46)
    label('2,802 TRIANGLES     /     1024 × 1024     /     UNLIT',1556,42,20,stone,'RIGHT',1.12)
    for x,y,t,n in [(425,596,'p-heal',908),(1207,596,'p-key',868),(425,1296,'p-lantern',428),(1207,1296,'p-note',598)]:
        label(t,x-18,y,32,brass,'RIGHT',1.11)
        label(str(n)+'  TRI',x+17,y+1,21,stone,'LEFT',1.14)
        label('/',x,y+1,21,stone)
