armature=bpy.data.armatures.new('Snowball')
rig=bpy.data.objects.new('Snowball',armature)
scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
edit=armature.edit_bones
def bone(name,start,end,parent=None):
    bone=edit.new(name)
    bone.head=Vector(start)*.002;bone.tail=Vector(end)*.002
    if parent:bone.parent=edit[parent]
    if parent and name!='chest' and (bone.head-bone.parent.tail).length<1e-5:bone.use_connect=True
    return bone
bone('root',(0,0,0),(0,0,67))
bone('hips',(0,0,113),(0,0,155),'root')
bone('spine',(0,0,155),(0,0,223),'hips')
bone('chest',(0,0,223),(0,0,287),'spine')
bone('neck',(0,0,287),(0,0,352),'chest')
bone('head',(0,0,352),(0,0,552),'neck')
bone('jaw',(0,-72,412),(0,-157,399),'head')
for s,side in [(1,'.L'),(-1,'.R')]:
    bone('brow'+side,(56*s,-123,505),(78*s,-113,506),'head')
    bone('lid'+side,(74*s,-136,460),(74*s,-136,442),'head')
    bone('ear1'+side,(113*s,0,532),(135*s,-3,584),'head')
    bone('ear2'+side,(135*s,-3,584),(147*s,-4,631),'ear1'+side)
    bone('shoulder'+side,(32*s,0,267),(99*s,0,256),'chest')
    bone('arm1'+side,(99*s,0,256),(147*s,-5,215),'shoulder'+side)
    bone('arm2'+side,(147*s,-5,215),(178*s,-16,180),'arm1'+side)
    bone('hand'+side,(178*s,-16,180),(201*s,-22,155),'arm2'+side)
    bone('fingers'+side,(201*s,-22,155),(221*s,-26,132),'hand'+side)
    bone('thumb'+side,(179*s,-35,169),(183*s,-67,132),'hand'+side)
    bone('leg1'+side,(54*s,0,128),(56*s,-8,80),'hips')
    bone('leg2'+side,(56*s,-8,80),(58*s,1,39),'leg1'+side)
    bone('foot'+side,(58*s,1,39),(66*s,-59,23),'leg2'+side)
    bone('toe'+side,(66*s,-59,23),(70*s,-112,20),'foot'+side)
bone('tail1',(0,89,166),tailpath[5],'hips')
bone('tail2',tailpath[5],tailpath[10],'tail1')
bone('tail3',tailpath[10],(-151,185,360),'tail2')
bone('hold.R',(-161,-31,103),(-161,-71,103),'hand.R')
for side,idx in [('.L',16),('.R',8)]:
    pivot=P(front[4][idx])
    bone('mouth'+side,pivot,pivot+Vector((0,0,14)),'head')
bone('tongue',(0,-143,398),(0,-157,398-14*13/85),'jaw')
print(len(edit),'bones')
bpy.ops.object.mode_set(mode='OBJECT')
for name,ob in objs.items():
    group={k:ob.vertex_groups.new(name=k) for k in armature.bones.keys()}
    for j,i in enumerate(orig[name]):
        assert 1<=len(W[i])<=4
        for k,num in W[i].items():group[k].add([j],num,'REPLACE')
    mod=ob.modifiers.new('Skin','ARMATURE');mod.object=rig;ob.parent=rig
scene.render.fps=24
scene.frame_start=1;scene.frame_end=49
stage('expressions')
for f in range(1,50):
    t=(f-1)*pi2/48
    breathe=sin(t)
    move('chest',(0,-1.1*breathe,3.7*breathe),f)
    pose['spine'].scale=(1+.018*breathe,1+.024*breathe,1+.014*breathe)
    pose['spine'].keyframe_insert('scale',frame=f,group='spine')
    rotate('neck',(1,0,0),.98*sin(t-.42),f)
    rotate('head',(0,1,0),1.05*sin(t+.18),f)
    for side in ('.L','.R'):
        shut={24:.12,25:.69,26:1,27:1,28:.70,29:.29,30:.08}.get(f,0)
        move('lid'+side,(0,0,-29*shut),f)
        move('brow'+side,(0,0,-2.7*shut+.86*breathe),f)
    rotate('tail1',(0,0,1),-10*sin(t),f)
    rotate('tail2',(0,1,0),9*sin(t-.76),f)
    rotate('tail3',(1,0,0),10*sin(t-1.23),f)
rig.animation_data.action.name='idle'
def checks(quiet=False):
    dg=bpy.context.evaluated_depsgraph_get()
    coords=[(0,0,0)]*len(V)
    for name,obj in objs.items():
        ob=obj.evaluated_get(dg)
        for vt,i in zip(ob.data.vertices,orig[name]):coords[i]=tuple(vt.co*500)
    polygons=[inds for _,inds,_ in tri]
    bvh=BVHTree.FromPolygons(coords,polygons,all_triangles=True)
    collisions=[(i,j) for i,j in bvh.overlap(bvh) if j>i and not set(polygons[i]) & set(polygons[j])]
    if collisions or not quiet:
        print('pose',scene.frame_current,len(collisions),'collisions',collections.Counter((tri[i][0],tri[j][0]) for i,j in collisions))
    if 'detail' in args:
        for i,j in collisions[:8]:print(i,j,[(tuple(round(x) for x in coords[k])) for k in polygons[i]+polygons[j]])
    assert not collisions, (scene.frame_current,collisions[:3])
if 'check' in args or 'noexport' not in args:
    for f in range(1,50):
        scene.frame_set(f);checks(quiet=True)
    print('idle, all 49 samples clear')
scene.frame_set(1)
if 'noexport' not in args:
    bpy.ops.export_scene.gltf(filepath=str(BASE/'tmp/raw.glb'),
        export_format='GLB',export_yup=True,export_skins=True,export_image_format='AUTO',
        export_jpeg_quality=98,export_materials='EXPORT',export_animations=True,
        export_anim_slide_to_zero=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=True,
        export_rest_position_armature=True,export_optimize_animation_size=True,export_morph=False,
        export_influence_nb=4,export_normals=True,export_texcoords=True,export_vertex_color='NONE',
        export_cameras=False,export_lights=False)
