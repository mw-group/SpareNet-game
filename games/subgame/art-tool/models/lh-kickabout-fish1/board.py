import bpy,math,numpy as np
from mathutils import Matrix
def backdrop(sc,w,h,scale,centers,small):
    # A softly graded studio floor with contact shadows, outside the game asset
    y,x=np.mgrid[0:h,0:w].astype('f')
    t=((x-809)/1000)**2+((y-385)/570)**2
    rgb=np.clip(np.array([251.,249.,239.])-t[...,None]*11,0,255)
    row=(y>765)
    rgb[row]=np.array([216.,232.,237.])+((y[row]-958)/56-t[row]*5)[:,None]
    rgb[765:768]=[186,204,207]
    def shadow(cx,cy,rx,ry,depth):
        a=np.exp(-((x-cx)/rx)**2-((y-cy)/ry)**2)
        rgb[:]-=a[...,None]*depth
    for i,p in enumerate(centers):
        x0=p+[0,35,0,-8][i]
        shadow(x0,715,141,19,28)
        shadow(x0,715,88,7,38)
        for dx in ([-38,38],[-18,22],[-38,38],[-31,28])[i]:shadow(x0+dx,714,33,4,49)
    for i,p in enumerate(small):
        shadow(p,1086,85,10,18)
        shadow(p,1086,49,5,9 if i in (0,4,5) else 23)
    rgb+=np.random.default_rng(3).normal(0,.48,(h,w,1))
    im=bpy.data.images.new('paper',width=w,height=h,alpha=False)
    im.pixels.foreach_set(np.concatenate((rgb[::-1]/255,np.ones((h,w,1))),2).astype('f').ravel())
    mat=bpy.data.materials.new('paper')
    mat.use_nodes=True
    tree=mat.node_tree;t=tree.nodes.new('ShaderNodeTexImage');t.image=im;tree.nodes.active=t
    me=bpy.data.meshes.new('floor')
    me.from_pydata([(.5*a*w*scale,2,.5*b*h*scale) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]],[],[(0,1,2,3)])
    me.uv_layers.new().data.foreach_set('uv',np.array([0,0,1,0,1,1,0,1],'f'))
    ob=bpy.data.objects.new('paper',me);sc.collection.objects.link(ob)
    me.materials.append(mat)
def caption(sc,action,x,y,scale):
    mat=bpy.data.materials.new('ink')
    mat.diffuse_color=(.053,.115,.157,1)
    cv=bpy.data.curves.new('caption','FONT')
    cv.body=action.upper()
    cv.size=23*scale
    cv.align_x='CENTER';cv.align_y='CENTER'
    cv.space_character=1.29
    o=bpy.data.objects.new('label',cv)
    sc.collection.objects.link(o)
    o.rotation_euler.x=math.pi/2
    o.location=(x,1,y)
    cv.materials.append(mat)
def studio(camera,staging,staged):
    sc,arm,ob=staging()
    w,h=1600,1152
    scale=.0024
    def center(x,y):return ((x-w/2)*scale,(h/2-y)*scale)
    main=[209,591,983,1377]
    sub=np.arange(6)*260+150
    camera(sc,w,h,scale*w,'out/sheet.png')
    for x,angle in zip(main,[0,90,180,-41]):
        staged(sc,arm,ob,None,0,angle,0,center(x,378),(394*scale,674*scale))
    moments=[('run',6,-18,6),('pass',6,21,14),('kick',7,-41,4),('slide',14,31,9),('sprint',10,-37,9),('cheer',14,-12,5)]
    for i,(x,(action,frame,rot,tilt)) in enumerate(zip(sub,moments)):
        sz=staged(sc,arm,ob,action,frame,rot,tilt,center(x,942),(244*scale,285*scale))
        caption(sc,action,*center(x,1112),scale)
    backdrop(sc,w,h,scale,main,sub)
    ob.hide_render=True
    bpy.ops.render.render(write_still=True)
def field(camera,staging,staged):
    sc,arm,ob=staging()
    camera(sc,1250,480,13,'tmp/field.png')
    sc.world.color=(.18,.38,.21)
    for j in range(2):
        for i,action in enumerate(['run','idle','kick','pass','sprint','slide','run','cheer']):
            staged(sc,arm,ob,action,[6,22,7,5,3,11,11,13][i],[-49,0,50,156,80,-5,220,24][i],36,(1.56*(i-3.5),1.1*(1-2*j)),(1.46,1.77),[1,.57][j])
    ob.hide_render=True
    bpy.ops.render.render(write_still=True)
