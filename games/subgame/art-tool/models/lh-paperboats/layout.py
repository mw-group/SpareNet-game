import bpy,math,numpy as np
from mathutils import Matrix, Vector
from moves import pose
def tint(h):
    return tuple((((int(h[i:i+2],16)/255)+.055)/1.055)**2.4 for i in [0,2,4])
def proof(rig,soft,scene,cam,base):
    cam.location=(0,-6,0);cam.rotation_euler.x=math.pi/2
    cam.data.type='PERSP'
    cam.data.lens=36
    scene.render.resolution_x,scene.render.resolution_y=1360,880
    scene.render.filepath=base+'/distance.png'
    soft.hide_render=True
    views=[]
    for n,(clip,f,az,el,dist,u,v) in enumerate([('row',1,182,41,4,0,.15),('row',11,135,42,8,-.27,-.126),('left',17,206,32,8,.265,-.126),('wait',25,175,36,6,0,-.13)]):
        pose(rig,clip,f)
        m=bpy.data.meshes.new_from_object(soft.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        ob=bpy.data.objects.new('race',m)
        scene.collection.objects.link(ob);views.append(ob)
        ma=Matrix.Rotation(math.radians(el),4,'X')@Matrix.Rotation(math.radians(az),4,'Z')
        ob.matrix_world=Matrix.Translation((u*dist,dist-6,v*dist))@ma@Matrix.Translation((0,.37,-.41))
    scene.world.color=tint('a3d8d1')
    bpy.ops.render.render(write_still=True)
    for ob in views:bpy.data.objects.remove(ob,do_unlink=True)
def sheet(rig,soft,scene,cam,base):
    soft.hide_render=True
    W,H=1600,1690
    scene.render.resolution_x,scene.render.resolution_y=W,H
    scene.render.filepath=base+'/out/sheet.png'
    scene.render.image_settings.color_mode='RGB'
    scene.display.render_aa='32'
    cam.location=(0,-7,0);cam.rotation_euler.x=math.pi/2
    cam.data.type='ORTHO';cam.data.ortho_scale=max(W,H)/1000
    scene.world.color=tint('fbf6eb')
    pigments={}
    def mat(data,h):
        if h not in pigments:
            m=bpy.data.materials.new(h)
            m.diffuse_color=(*tint(h),1)
            pigments[h]=m
        data.materials.append(pigments[h])
    def poly(pts,c,depth=2):
        m=bpy.data.meshes.new('paper')
        m.from_pydata([((x-W*.5)/1000,depth,(H*.5-y)/1000) for x,y in pts],[],[list(range(len(pts)))])
        m.update()
        mat(m,c)
        ob=bpy.data.objects.new('art',m);scene.collection.objects.link(ob)
    def rect(x,y,w,h,c):
        poly([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],c)
    def label(txt,x,y,size,col,align='CENTER',spacing=1):
        data=bpy.data.curves.new('caption','FONT')
        data.body=txt
        data.align_x=align;data.align_y='CENTER'
        data.size=size*.001;data.space_character=spacing
        data.resolution_u=8
        mat(data,col)
        ob=bpy.data.objects.new(txt,data)
        scene.collection.objects.link(ob)
        ob.rotation_euler.x=math.pi/2
        ob.location=((x-W*.5)/1000,-2,(H*.5-y)/1000)
    def frame(x,y,w,h,az,el,name=None,t=0):
        pose(rig,name,t)
        m=bpy.data.meshes.new_from_object(soft.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        ob=bpy.data.objects.new('view',m)
        scene.collection.objects.link(ob)
        ma=Matrix.Rotation(math.radians(el),4,'X')@Matrix.Rotation(math.radians(az),4,'Z')
        p=np.array([ma@v.co for v in m.vertices])
        center=(p.min(0)+p.max(0))*.5
        extent=np.ptp(p,axis=0)
        scale=min(w/extent[0],h/extent[2])*.001
        ob.matrix_world=Matrix.Translation(Vector(((x-W*.5)*.001,0,(H*.5-y)*.001))-Vector(center*scale))@Matrix.Scale(scale,4)@ma
        print('view',name,t,'extent',extent*scale)
    navy='283248';light='557777';red='ce4230'
    # A small folded boat mark, confined to the proof sheet
    poly([(48,47),(119,47),(104,64),(63,64)],red)
    poly([(62,47),(87,26),(98,47)],'f37643')
    poly([(62,47),(87,26),(80,47)],'fcb757',1.8)
    label('PAPERBOATS',140,47,27,navy,'LEFT',1.22)
    label('LADYBIRD   /   CREW  0',1550,47,21,light,'RIGHT',1.14)
    frame(800,372,1468,612,-50,14,'wait',20)
    rect(50,719,1500,2,'ddd9cf')
    frame(361,886,630,306,0,0)
    frame(800,882,284,271,90,0)
    frame(1239,883,630,306,180,20)
    for x,txt in [(361,'FRONT'),(800,'PROFILE'),(1239,'BACK')]:label(txt,x,1050,19,light,spacing=1.24)
    rect(-5,1098,1610,605,'dcece8')
    views=[('row',1,148,43),('glanceL',15,41,13),('left',13,-153,36),('cheer',19,-24,10),('hit',9,43,18),('wait',32,6,4)]
    for n,(clip,fr,az,el) in enumerate(views):
        x=294+506*(n%3);y=1226+(n//3)*279
        frame(x,y,458,202,az,el,clip,fr)
        label(clip,x,y+125,25,navy,spacing=1.045)
    bpy.ops.render.render(write_still=True)
def angles(rig,soft,scene,cam,base):
    soft.hide_render=True
    cam.location=(0,-9,0)
    cam.rotation_euler.x=math.pi/2
    cam.data.type='ORTHO';cam.data.ortho_scale=4.8
    scene.world.color=tint('fbf6eb')
    for i,(name,fr,az,el) in enumerate([(None,0,-41,10),(None,0,43,22),(None,0,-35,26),('wait',29,-32,16),('glanceR',13,-54,16),('glanceL',13,53,18),('row',15,-33,23),('row',6,-41,17),('row',22,35,8)]):
        pose(rig,name,fr)
        m=bpy.data.meshes.new_from_object(soft.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        ob=bpy.data.objects.new('view',m)
        scene.collection.objects.link(ob)
        ma=Matrix.Rotation(math.radians(el),4,'X')@Matrix.Rotation(math.radians(az),4,'Z')
        ob.matrix_world=Matrix.Translation(((i%3-1)*1.65,i*.23,(1-i//3)*1.39))@ma@Matrix.Translation((0,.423,-.44))
    scene.render.resolution_x,scene.render.resolution_y=1800,1660
    scene.render.filepath=base+'/angles.png'
    bpy.ops.render.render(write_still=True)
