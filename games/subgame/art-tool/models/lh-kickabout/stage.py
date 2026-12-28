import bpy,numpy as np,math,os
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from collections import Counter
R=math.radians
def pose(rig,name,frame):
    if name=='rest':
        rig.data.pose_position='REST'
    else:
        rig.data.pose_position='POSE'
        ad=rig.animation_data;ad.use_nla=False
        ad.action=a=bpy.data.actions[name]
        ad.action_slot=a.slots[0]
        bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()
def sample(rig,obj,name,f):
    pose(rig,name,f)
    dg=bpy.context.evaluated_depsgraph_get()
    motion=obj.evaluated_get(dg)
    return bpy.data.meshes.new_from_object(motion,preserve_all_data_layers=True,depsgraph=dg)
def grid(rig,obj,tiles,width,height,path):
    sc=bpy.context.scene
    cam=bpy.data.objects.new('View',bpy.data.cameras.new('Orthographic'))
    sc.collection.objects.link(cam)
    cam.data.type='ORTHO';sc.camera=cam
    cam.location=(width/200,-30,height/200)
    cam.rotation_euler[0]=math.pi/2
    cam.data.ortho_scale=max(width,height)/100
    cam.data.clip_end=100
    ground=[]
    for name,idx,az,el,cx,cy,w,h in tiles:
        mesh=sample(rig,obj,name,idx)
        side=bpy.data.objects.new('Still',mesh)
        sc.collection.objects.link(side)
        rot=Matrix.Rotation(R(el),4,'X')@Matrix.Rotation(R(az),4,'Z')
        mesh.transform(rot)
        p=np.array([x.co[:] for x in mesh.vertices])
        a=p.min(0);b=p.max(0)
        size=min(w/(b[0]-a[0]),h/(b[2]-a[2]))
        side.scale=(size/100,)*3
        side.location=((cx-size*(a[0]+b[0])*.5)/100,0,(height-cy-size*(a[2]+b[2])*.5)/100)
        ground.append(cy+size*(b[2]-a[2])*.5-2)
    if path in ('out/sheet.png','game.png'):paper(width,height,tiles,ground)
    obj.hide_render=True
    sc.render.engine='BLENDER_WORKBENCH'
    sc.render.resolution_x=width;sc.render.resolution_y=height;sc.render.resolution_percentage=100
    sc.display.shading.light='FLAT';sc.display.shading.color_type='TEXTURE'
    sc.display.render_aa='32'
    sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new('staging');sc.world.color=(.65,.62,.57)
    sc.render.filepath=os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
def contact(rig,obj):
    tiles=[]
    for j,(name,frames) in enumerate([('run',[1,5,9,13]),('cheer',[1,7,13,21]),('kick',[1,3,5,9]),('slide',[1,3,9,21]),('sprint',[1,5,9,11])]):
        for i,frame in enumerate(frames):tiles.append((name,frame,[-15,48,-65,162][i],10,190+380*i,181+362*j,369,349))
    grid(rig,obj,tiles,1520,1810,'motion.png')
def diagnose(rig,obj,packs):
    names=[]
    for tag,faces in packs.items():names.extend([tag]*len(faces))
    tris=[tuple(f.vertices) for f in obj.data.polygons]
    group=[set(t) for t in tris]
    luv=np.zeros(len(obj.data.vertices)*3,'f')
    def part(i):return names[i]
    for a in bpy.data.actions:
        count=Counter();dic={}
        for f in range(1,int(a.frame_range[1])+1):
            pose(rig,a.name,f)
            ob=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
            ob.data.vertices.foreach_get('co',luv)
            tree=BVHTree.FromPolygons(luv.reshape(-1,3).tolist(),tris,all_triangles=True)
            hist=Counter((part(i),part(j)) for i,j in tree.overlap(tree) if j>i and group[i].isdisjoint(group[j]))
            for k in hist:
                if hist[k]>count[k]:count[k]=hist[k];dic[k]=f
        print(a.name,' '.join('%s:%d@%d'%('/'.join(k),v,dic[k]) for k,v in count.most_common(20)))
def stress(rig,obj):
    tiles=[]
    for j,(name,f) in enumerate([('cheer',7),('sprint',11),('sad',1),('fall',20)]):
        for i,(a,e) in enumerate([(0,0),(82,4),(26,35),(-116,25)]):
            tiles.append((name,f,a,e,210+420*i,210+420*j,411,404))
    grid(rig,obj,tiles,1680,1680,'stress.png')
def playing(rig,obj):
    tiles=[]
    for j,dist in enumerate((8,12,15)):
        for i,(name,f,az) in enumerate([('run',7,-40),('kick',5,31),('sprint',5,-110),('pass',3,70),('run',11,160),('idle',12,0),('slide',5,-68),('cheer',8,42)]):
            tiles.append((name,f,az,38,96+192*i,110+182*j,183,165*8/dist))
    grid(rig,obj,tiles,1536,575,'game.png')
def sheet(rig,obj):
    tiles=[('rest',1,az,el,cx,378,378,680) for az,el,cx in [(0,0,216),(90,0,593),(180,0,978),(-38,4,1382)]]
    for i,(name,f,az,el) in enumerate([('run',5,34,7),('pass',3,-26,17),('kick',5,-56,5),('slide',8,-45,16),('sprint',4,63,32),('cheer',7,28,4)]):
        tiles.append((name,f,az,el,150+260*i,944,244,286))
    grid(rig,obj,tiles,1600,1152,'out/sheet.png')
def paper(w,h,tiles,ground):
    # seamless unlit studio paper and painted contact shadows. Preview stage only.
    yy,xx=np.mgrid[0:h,0:w].astype('f')
    if w==1600:
        base=np.array([.916,.915,.875],'f')
        px=base[None,None,:]+(.029*np.cos((yy-310)*.0045)+.009*np.sin(xx*.003))[...,None]
        low=yy>=768
        px[low]=[.803,.851,.802]
        px[low]+=((yy[low]-768)/8500)[:,None]
        px[(yy==767)]=[.675,.72,.632]
    else:
        px=np.zeros((h,w,3),'f')
        px[:]=[.42,.69,.38]
        px+=(((xx//200)%2)*.04)[...,None]
    for index,(_,_,az,el,cx,cy,tw,th) in enumerate(tiles):
        gy=ground[index]
        ru=tw*(.254 if index<4 and w==1600 else .29)
        rv=ru*.095+.038*el
        d=((xx-cx)/ru)**2+((yy-gy)/rv)**2
        dz=((xx-cx)/(ru*1.54))**2+((yy-gy)/(rv*2.4))**2
        px-=np.exp(-d)[...,None]*[.127,.137,.131]
        px-=np.exp(-dz)[...,None]*[.056,.057,.072]
    mat=bpy.data.materials.new('Paper')
    mat.use_nodes=True
    node=mat.node_tree.nodes.new('ShaderNodeTexImage')
    node.image=bpy.data.images.new('wash',width=w,height=h,alpha=False)
    node.image.colorspace_settings.name='Non-Color'
    val=np.ones((h,w,4),np.float32);val[:,:,:3]=np.clip(px[::-1],0,1)**2.2
    node.image.pixels.foreach_set(val.ravel())
    node.image.update();mat.node_tree.nodes.active=node
    bpy.ops.mesh.primitive_plane_add(size=2,location=(w/200,12,h/200),rotation=(np.pi/2,0,0))
    plane=bpy.context.object
    plane.scale=(w/200,h/200,1)
    plane.data.materials.append(mat)
    if w!=1600:return
    ink=bpy.data.materials.new('Ink')
    ink.diffuse_color=(.071,.112,.099,1)
    for name,f,az,el,cx,cy,tw,th in tiles[4:]:
        bpy.ops.object.text_add(location=(cx/100,6,(h-1111)/100),rotation=(np.pi/2,0,0))
        txt=bpy.context.object
        txt.data.body=name.upper();txt.data.align_x='CENTER';txt.data.align_y='CENTER'
        txt.data.size=.211;txt.data.space_character=1.24
        txt.data.materials.append(ink)
        bpy.ops.object.convert(target='MESH')
def portrait(rig,obj):
    grid(rig,obj,[('rest',1,-23,5,385,1317,1490,2550),('rest',1,70,2,1155,1317,1490,2550)],1540,970,'heads.png')
