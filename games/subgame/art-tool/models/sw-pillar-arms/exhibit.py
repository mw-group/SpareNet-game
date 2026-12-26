from stage import *
from workshop import C
def importmodel(path):
    before=set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(Path(path).absolute()),bone_heuristic='BLENDER',guess_original_bind_pose=True)
    return [o for o in bpy.context.scene.objects if o not in before]
def setup(hero,pose):
    global rig,fig,rule,held,line,bob,dial,sword,skeleton,posed
    rig=hero
    fig=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('part-')]
    posed=pose
    sword=next(o for o in importmodel('refs/sw-sword.glb') if o.type=='MESH')
    rule=next(o for o in importmodel('out/sw-rule.glb') if o.type=='MESH')
    dial=next(o for o in importmodel('out/sw-dial.glb') if o.type=='MESH')
    p=importmodel('out/sw-plumb.glb')
    held,line,bob=[next(o for o in p if o.name==s and o.type=='MESH') for s in ['held','line','bob']]
    skeleton=next(o for o in p if o.type=='ARMATURE')
    for mat in bpy.data.materials:
        if mat.use_nodes:
            t=mat.node_tree
            images=[n for n in t.nodes if n.type=='TEX_IMAGE']
            if images:t.nodes.active=images[0]
def freeze(o):
    dg=bpy.context.evaluated_depsgraph_get()
    mesh=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg)
    return bpy.data.objects.new('Pose',mesh)
def dress(action,t,item):
    right,left=posed(rig,action,t)
    group=[(freeze(o),o.matrix_world.copy()) for o in fig]
    if item=='dial':group.extend([(dial,left@C),(sword,right@C)])
    elif item=='rule':group.append((rule,right@C))
    elif item=='held':group.append((held,right@C))
    elif item=='cast':group.extend(throw(right.translation))
    elif item=='sword':group.append((sword,right@C))
    return group
def show(group,x,y,scale,yaw=0,tilt=0,roll=0,d=0):
    for obj,matrix in group:put(obj,x,y,scale,yaw,tilt,roll,d=d,matrix=matrix)
def text_at(s,x,y,size,c,track=1.14,align='LEFT',z=4):
    font=bpy.data.curves.new('Title','FONT')
    font.body=s;font.size=size/500;font.align_x=align
    font.align_y='CENTER';font.space_character=track;font.resolution_u=8
    o=solid(bpy.data.objects.new('Title',font),c)
    o.rotation_euler=(math.pi/2,0,0)
    o.location=(x/500,z,-y/500)
    return o
def throw(origin):
    from mathutils import Quaternion
    p=origin
    sk=skeleton
    # A posed cast, frame frozen after deformation. Transforms are applied to the
    # imported joints, not the mesh. Keep each ring on its own joint.
    for i in range(11):
        pb=sk.pose.bones['line'+str(i) if i<10 else 'bob']
        a=math.radians([34,23,14,5,-5,-13,-22,-29,-35,-39,-41][i])
        direction=Vector((-.28,-.96,0))*math.cos(a)+Vector((0,0,1))*math.sin(a)
        q=Vector((0,1,0)).rotation_difference(direction)
        pb.matrix=sk.matrix_world.inverted() @ Matrix.Translation(p) @ q.to_matrix().to_4x4()
        bpy.context.view_layer.update()
        p=p+direction*.30
    return [(freeze(o),o.matrix_world.copy()) for o in [line,bob]]
def probes():
    begin(1600,1240)
    rect(0,0,1600,1240,(174,169,162))
    for idx,(a,t,e,yaw) in enumerate([('pole-idle',0,'rule',0),('pole-idle',0,'held',-15),('maul-ready',2,'held',23),('ready',0,'dial',13),('guard',2,'dial',0),
        ('pole-ready',0,'rule',-54),('walk',3,'held',-22),('toss',8,'held',-23),('light',6,'held',0),('ready',4,'sword',-17)]):
        x=160+320*(idx%5);y=456+355*(idx//5)
        show(dress(a,t,e),x,y,154,yaw)
        text_at(a+'  '+e,x,y+31,16,(28,27,26),align='CENTER')
    show(dress('toss',9,'cast'),560,1210,185,65)
    render('tmp/poses.png')
DARK=(32,31,30)
GREY=(148,144,139)
PAPER=(232,228,218)
LIGHT=(246,243,234)
def mark(x,y,r,c,z=3):
    # same broken-needle punch as on the collar and dial
    pts=[(0,-1),(1,0),(0,1),(-1,0)]
    q=[(u*.84,v*.84) for u,v in pts]
    shapes=[(pts[i],pts[(i+1)%4],q[(i+1)%4],q[i]) for i in range(4)]
    shapes.extend([[(.18,-.62),(.126,-.09),(-.09,.002)],[(-.18,.62),(-.126,.09),(.09,-.002)]])
    for points in shapes:
        mesh=bpy.data.meshes.new('Chop')
        mesh.from_pydata([((x+a*r)/500,z,-(y+b*r)/500) for a,b in points],[],[list(range(len(points)))[::-1]])
        solid(bpy.data.objects.new('Chop',mesh),c)
def printsheet():
    begin(1600,2200)
    rect(0,0,1600,2200,(194,190,183),8)
    rect(0,0,1600,92,DARK)
    mark(61,46,25,PAPER)
    text_at('THE OFFICE OF MEASURES',112,46,38,LIGHT,1.17)
    text_at('ARMS    /    I   -   III',1542,47,21,PAPER,1.28,'RIGHT')
    text_at('01    THE LONG RULE',56,135,24,DARK,1.2)
    text_at('SW-RULE     /     2.60 M',1544,135,16,DARK,1.22,'RIGHT')
    for y,angle in [(213,0),(297,157)]:
        put(rule,800,y,562,angle,0,90,(0,0,.70))
    rect(50,365,1500,1,(103,100,96))
    text_at('02    THE PLUMB BOB',56,407,24,DARK,1.2)
    text_at('SW-PLUMB    /    0.20 M',568,408,16,DARK,1.21,'RIGHT')
    text_at('03    THE DIAL',649,407,24,DARK,1.2)
    text_at('SW-DIAL     /     0.54 M',1544,408,16,DARK,1.22,'RIGHT')
    rect(602,399,1,542,(121,118,114))
    put(held,171,708,1020,-13,5,-3,(0,0,-.136))
    put(held,449,708,1020,137,-2,4,(0,0,-.136))
    put(dial,872,708,861)
    put(dial,1341,708,846,141,8,0,(0,-.066,0))
    rect(0,990,1600,66,DARK)
    text_at('IN HAND',54,1023,24,PAPER,1.23)
    text_at('5 M    /    UNLIT',1543,1023,17,PAPER,1.24,'RIGHT')
    a=dress('pole-idle',0,'rule')
    b=dress('pole-idle',6,'held')
    c=dress('ready',2,'dial')
    for i,(x,w,ground,fg) in enumerate([(0,533,(3,3,3),PAPER),(533,534,(128,126,124),LIGHT),(1067,533,(236,233,226),DARK)]):
        rect(x,1056,w,708,ground)
        show(a,x+94,1502,155,-17)
        show(b,x+256,1502,155,-23)
        show(c,x+418,1502,155,14)
        rect(x+31,1541,w-62,1,tuple(int(.3*f+.7*g) for f,g in zip(fg,ground)),6)
        put(rule,x+266,1592,173,0,0,90,(0,0,.70))
        put(sword,x+143,1672,173,0,0,90,(0,0,.4165))
        put(held,x+317,1673,173,-13,-7,0,(0,0,-.14))
        put(dial,x+443,1672,173)
        text_at('SW-SWORD',x+142,1732,14,fg,1.25,'CENTER')
        text_at('02',x+317,1732,14,fg,1.22,'CENTER')
        text_at('03',x+443,1732,14,fg,1.22,'CENTER')
    rect(0,1764,1600,436,(155,151,146))
    show(dress('toss',9,'cast'),155,2175,219,65)
    text_at('THE CAST',535,2088,25,DARK,1.23)
    text_at('3.00 M     /     TEN LINKS',535,2126,16,DARK,1.14)
    rect(928,1764,672,436,(53,51,49),6)
    text_at('02    IN FLIGHT',1550,1811,19,LIGHT,1.24,'RIGHT')
    text_at('LEAD    /    STEEL',975,2153,15,PAPER,1.24)
    # Viewport detail of the last section of the deployed line in bind pose.
    from workshop import rest_grip,xyz
    import bmesh
    origin=Vector(xyz(rest_grip()))
    cut=origin.y-2.7
    temp=line.data.copy()
    bm=bmesh.new();bm.from_mesh(temp)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.y>cut+.0001],context='VERTS')
    bm.to_mesh(temp);bm.free()
    close=bpy.data.objects.new('Last link',temp)
    start=origin+Vector((0,-2.70,0))
    matrix=Matrix.Rotation(math.radians(-79),4,'Y')@Matrix.Translation(-start)
    for ob in [close,bob]:
        put(ob,932,1826,1225,90,0,26,matrix=matrix)
    render('out/sheet.png')
