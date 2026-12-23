# More viewpoints for checking seams, feet, hinges and low-resolution silhouettes.
show.view(models,list(budgets),'tmp/views.png',views=[(0,3),(90,4),(180,3),(-90,4)],cols=2,cell=202,height=260,names=False)
show.view(models,list(budgets),'tmp/distance.png',views=[(-23,11)],cols=7,cell=158,height=178,names=False,scale=.72)
opened={}
walls=[]
for i,o in enumerate(models['wardrobe']):
    d=o.copy();d.data=o.data.copy();scene.collection.objects.link(d)
    if i:d.data.transform(Matrix.Rotation(-1.43 if i==1 else 1.43,4,'Z'))
    walls.append(d)
opened['wardrobe']=walls
show.view(opened,['wardrobe'],'tmp/inside.png',views=[(5,9),(-44,16)],cols=1,cell=580,height=560,names=False)
# Actual viewpoint scale. The far door is twelve metres from the eye.
posed=[]
def place(what,x,y,z=0,rot=0):
    for o in models[what]:
        d=bpy.data.objects.new('Study',o.data);scene.collection.objects.link(d)
        d.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z')@Matrix.Translation(o.location)
        posed.append(d)
place('door',-.48,12)
place('frame',0,12)
place('sconce',-.91,12,1.55)
place('wardrobe',-2.18,5.19)
place('window',-2.51,8.4,.2)
place('basin',2.13,5.6)
place('mirror',1.33,5.23,0,-.29)
place('bed-used',-.92,2.75,0,.29)
place('night',-1.54,3.23)
place('nightlamp',-1.54,3.23,.6)
place('seat',.74,2.52,0,-.87)
place('rail',1.42,3.46)
place('vase',1.55,3.46,.8)
c=bpy.data.objects.new('Room study',bpy.data.cameras.new('Room study'))
scene.collection.objects.link(c)
c.data.lens=25
scene.camera=c;c.location=(0,0,1.51);c.rotation_euler=(1.327,0,0)
scene.render.resolution_x=1350;scene.render.resolution_y=840
scene.render.filepath=str(root/'tmp/scale.png')
bpy.ops.render.render(write_still=True)
for d in posed+[c]:bpy.data.objects.remove(d,do_unlink=True)
