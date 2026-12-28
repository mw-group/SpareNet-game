"""Unlit Cycles contact sheet. The typography and background exist only here."""
import bpy,math
from mathutils import Matrix,Vector
W,H=1600,1672
def colour(c):
    return tuple(((int(c[i:i+2],16)/255+.055)/1.055)**2.4 for i in [0,2,4])+(1.,)
def plain(c):
    m=bpy.data.materials.new('Ink')
    m.use_nodes=True;t=m.node_tree
    t.nodes.clear()
    node=t.nodes.new('ShaderNodeEmission')
    node.inputs[0].default_value=colour(c)
    t.links.new(node.outputs[0],t.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    return m
def gradient(c,d,axis='Z'):
    m=plain(c);t=m.node_tree;L=t.links.new
    uv=t.nodes.new('ShaderNodeTexCoord')
    f=t.nodes.new('ShaderNodeSeparateXYZ');L(uv.outputs[0],f.inputs[0])
    ramp=t.nodes.new('ShaderNodeValToRGB');r=ramp.color_ramp
    r.elements[0].color=colour(c);r.elements[1].color=colour(d)
    L(f.outputs[axis],ramp.inputs[0]);L(ramp.outputs[0],next(x for x in t.nodes if x.type=='EMISSION').inputs[0])
    return m
def draw(pts,mat,depth=650):
    v=[(x,depth,H-y) for x,y in pts]
    me=bpy.data.meshes.new('Paper');me.from_pydata(v,[],[list(range(len(v)))])
    ob=bpy.data.objects.new('Paper',me);bpy.context.collection.objects.link(ob);me.materials.append(mat)
def block(x,y,w,h,mat,z=650,shear=0):
    draw([(x+shear,y),(x+w+shear,y),(x+w,y+h),(x,y+h)],mat,z)
def label(text,x,y,size,mat,space=1.15,slant=0,align='LEFT'):
    cur=bpy.data.curves.new('Caption','FONT')
    cur.body=text;cur.size=size;cur.space_character=space;cur.shear=slant;cur.align_x=align
    cur.materials.append(mat)
    ob=bpy.data.objects.new('Caption',cur)
    bpy.context.collection.objects.link(ob)
    ob.rotation_euler.x=math.pi/2
    ob.location=(x,520,H-y)
def stationery():
    ink=plain('112453');blue=plain('1453d1');gold=plain('ffbd12')
    fine=plain('c6d4e7');text=plain('47618b')
    block(-5,-5,W+10,H+10,plain('ffffff'),900)
    wash=gradient('e8eef7','ffffff')
    for i in range(4):
        Y=88+396*i
        block(-2,Y,W+4,396,wash,870)
        block(36,Y,1528,1.3,fine)
        block(799.4,Y+18,1.2,360,fine)
    for i in range(3):block(38+15*i,31,10,29,[gold,blue,blue][i],600,9)
    label('WINDBEND',103,60,50,ink,1.08,.21)
    label('ROADSIDE',421,60,50,blue,1.08,.21)
    label('ENVIRONMENT    /    08',1560,57,20,text,1.20,0,'RIGHT')
    for i,title in enumerate(['HOUSE','FARM','CABIN','HUT','SHED','SHRINE','LIGHTHOUSE','PUMP']):
        X=40+(i%2)*800;Y=88+(i//2)*396
        label('%02d'%(i+1),X,Y+45,21,blue,1.1,.16)
        block(X+38,Y+30,3,16,gold,580,5)
        label(title,X+61,Y+46,26,ink,1.16)
def place(i,k,name,pts,width,height):
    colsX=i%2*800
    Y=88+i//2*396
    tall=name in ('lighthouse','pump')
    avail=(371,334)[k];limit=(308,272)[k]
    if tall:avail=(359,320)[k];limit=(300,278)[k]
    x=colsX+([220,595] if not tall else [260,555])[k]
    scale=min(avail/width,limit/height)
    h=height*scale;w=width*scale
    bottom=Y+365
    if not tall:bottom-=max(0,(295-h)*.44)
    center=Vector((x,0,H-bottom+h/2))
    return center,scale
