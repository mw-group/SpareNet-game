for mat in materials:
    tree=mat.node_tree
    emm=tree.nodes.new('ShaderNodeEmission')
    col=tree.nodes.get('Image Texture').outputs[0]
    tree.links.new(col,emm.inputs['Color'])
    tree.links.new(emm.outputs[0],tree.nodes.get('Material Output').inputs['Surface'])
def deform():
    bms={b.name:np.array(b.matrix@b.bone.matrix_local.inverted()) for b in rig.pose.bones}
    mats=np.array([sum(bms[k]*t for k,t in w.items()) for w in W])
    return np.einsum('ijk,ik->ij',mats[:,:3],np.column_stack((P*.001,np.ones(len(P)))))
def viewpoints(a,b):
    return np.array(( (cos(a),sin(a),0),(-sin(a)*sin(b),cos(a)*sin(b),cos(b)),(sin(a)*cos(b),-cos(a)*cos(b),sin(b)) ))
def montage(shots,cols,width,height,path):
    rows=math.ceil(len(shots)/cols)
    resx=width*cols;resy=height*rows
    camera=bpy.data.cameras.new('orthographic');camera.type='ORTHO';camera.ortho_scale=max(resx,resy)/100
    ob=bpy.data.objects.new('review',camera);scene.collection.objects.link(ob);ob.location=(0,0,35);scene.camera=ob
    obs=[ob]
    for idx,(action,frame,az,el) in enumerate(shots):
        pose(action,frame)
        verts=deform()@viewpoints(math.radians(az),math.radians(el)).T
        lo,hi=verts.min(0),verts.max(0)
        factor=min(width*.93/(hi-lo)[0],height*.92/(hi-lo)[1])
        verts=(verts-(lo+hi)/2)*factor
        verts[:,0]+=(idx%cols+.5)*width-resx/2
        verts[:,1]+=resy/2-(idx//cols+.5)*height
        part=mesh.copy();part.vertices.foreach_set('co',(verts*.01).astype(np.float32).ravel());part.update()
        obj=bpy.data.objects.new('turn',part);scene.collection.objects.link(obj)
        obs.append(obj)
    scene.render.engine='CYCLES'
    scene.cycles.samples=2;scene.cycles.use_denoising=False;scene.cycles.max_bounces=0
    scene.world=bpy.data.worlds.new('peaches')
    scene.world.use_nodes=True;scene.world.node_tree.nodes.get("Background").inputs[0].default_value=(.98,.80,.67,1)
    scene.render.resolution_x=resx;scene.render.resolution_y=resy;scene.render.resolution_percentage=100
    scene.view_settings.view_transform='Standard'
    scene.render.filepath=os.path.abspath(path);scene.render.image_settings.file_format='PNG'
    bpy.ops.render.render(write_still=True)
    for ob in obs:bpy.data.objects.remove(ob,do_unlink=True)
if "kick" in args:
    montage([("run",f,a,6) for f in range(0,15,2) for a in (-40,60)],4,260,266,"tmp/run.png")
elif "choices" in args:
    samples=[('knead',[4,10,18,24,28]),('throw',[3,6,8,10,14]),('fall-back',[5,9,12,17,20]),('fall-front',[5,8,12,15,20]),
             ('dizzy',[5,18,28,42,50]),('run',[2,5,8,11,14]),('glad',[5,13,17,27,45]),('sad',[8,13,25,53,64])]
    for k in [0,1]:
        shots=[(name,f,az,el) for name,fs in samples[4*k:4*k+4] for f,az,el in zip(fs,[-16,36,-26,62,-49],[5,7,3,10,6])]
        montage(shots,5,282,310,'tmp/choices%d.png'%k)
elif "screen" in args:
    montage([(None,0,-90,0),(None,0,35,14),(None,0,-139,27),(None,0,175,34),
          ('run',3,-158,30),('aim',10,134,26),('knead',12,182,29),('throw',8,167,31)],4,152,176,'tmp/play.png')
elif "tight" in args:
    shots=[(n,f,az,el) for n,f in [('glad',17),('glad',31),('dodge',12),('sad-2',52),('hit',6),('dizzy',15),('knead',7),('walk',20),('carry',44),('sad',36)] for az,el in [(0,0),(-98,8)]]
    montage(shots,4,290,325,'tmp/tight.png')
elif "sheet" in args or export:run('sheet.py')
elif "all" not in args:montage([(None,0,a,b) for a,b in [(0,0),(90,0),(180,0),(-38,9)]]+[('idle',38,0,0),('glad',13,0,4),('sad',23,0,0),('dizzy',28,15,3)],4,430,584,'tmp/turn.png')
else:
    act=[(a.name,int(a.frame_range[1])) for a in bpy.data.actions]
    shots=[(t,round(n*f),az,el) for t,n in act for f,az,el in [(.23,16,6),(.51,-45,8),(.75,147,27)]]
    montage(shots,9,195,230,'tmp/all.png')
