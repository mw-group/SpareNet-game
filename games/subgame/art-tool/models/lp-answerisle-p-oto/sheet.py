# Workbench contact sheet made only from the exported file, including JPEG decoding.
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24
bpy.ops.import_scene.gltf(filepath=os.path.abspath(dst),bone_heuristic='BLENDER',merge_vertices=True)
arm=bpy.data.objects['person'];body=bpy.data.objects['body']
arm.data.pose_position='REST'
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
cam=camera()
sc.display.shading.color_type='TEXTURE'
sc.display.render_aa='16'
body.data.calc_loop_triangles()
print('Reimport',len(body.data.vertices),len(body.data.loop_triangles),body.data.materials)
P=np.asarray([list(v.co) for v in body.data.vertices])
T=[list(t.vertices) for t in body.data.loop_triangles]
assert len(body.data.vertices)==1602 and len(T)==3200
assert len(bpy.data.actions)==10
assert len(body.data.materials)==1
assert tuple(next(n.image.size[:] for n in body.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE'))==(1024,1024)
script('motion')
def readrender(path):
    render(path)
    pic=bpy.data.images.load(os.path.abspath(path))
    w,h=pic.size
    pix=np.empty((h*w*4,),'f');pic.pixels.foreach_get(pix)
    bpy.data.images.remove(pic)
    return pix.reshape(h,w,4)[::-1].copy()
def snap(w,h,fac,path):
    sc.render.resolution_x=w*fac;sc.render.resolution_y=h*fac
    px=readrender(path)
    px[:,:,:3]*=px[:,:,3:4]
    return px.reshape(h,fac,w,fac,4).mean(axis=(1,3))
def overlay(sheet,pic,x,y,color=None):
    h,w=pic.shape[:2]
    l=max(x,0);t=max(y,0)
    r=min(x+w,sheet.shape[1]);b=min(y+h,sheet.shape[0])
    patch=pic[t-y:b-y,l-x:r-x]
    m=patch[:,:,3:4]
    fg=patch[:,:,:3]*255 if color is None else color*m
    sheet[t:b,l:r]=sheet[t:b,l:r]*(1-m)+fg
def panelbg(h,w,line):
    j,i=np.mgrid[:h,:w]
    y=j/line
    c=mix([255,252,242],[249,243,224],ramp(y,.27,1))
    c=add(c,2*bell((i-w/2)/w,.4))
    t=ramp(j,line,h)
    bg=mix([226,243,237],[223,237,218],t)
    out=mix(c,bg,(j>=line).astype(float))
    return add(out,rng.normal(0,.63,size=(h,w)))
def shadow(sheet,x,y,w,r,fade=1):
    x,y=int(x),int(y)
    patch=sheet[y-2*r:y+2*r,max(0,x-2*w):min(x+2*w,sheet.shape[1])]
    j,i=np.mgrid[:patch.shape[0],:patch.shape[1]]
    X=(i-min(x,w*2))/w
    Z=(j-2*r)/r
    amt=(np.exp(-X**2-Z**2)*.14+np.exp(-X**2*1.7-Z**2*3.9)*.21)*fade
    patch[:]=mix(patch,[121,77,47],amt)
def shoot(sheet,cx,ground,az,tilt,px,label,frame=0,maxw=388):
    if frame:
        pos=pose(label,frame)
    else:
        arm.data.pose_position='REST'
        pos=P
    aim(cam,az,tilt,(0,0,0),1,1,1)
    rot=np.array(cam.rotation_euler.to_matrix())
    im=pos@rot
    mi=im.min(axis=0);ma=im.max(axis=0)
    center=rot@((mi+ma)*.5)
    px=min(px,maxw/(ma[0]-mi[0]))
    if frame:px=min(px,313/(ma[1]-mi[1]))
    w=int(math.ceil((ma[0]-mi[0])*px))+18;h=int(math.ceil((ma[1]-mi[1])*px))+18
    cam.data.ortho_scale=max(w,h)/px
    cam.location=Vector(center)+cam.rotation_euler.to_matrix()@Vector((0,0,8))
    cut=snap(w,h,2,'tmp/'+label+'.png')
    alpha=cut[:,:,3]
    assert alpha[0].max()==0 and alpha[-1].max()==0 and alpha[:,0].max()==0 and alpha[:,-1].max()==0
    print(label,'pixels',w,h,'range',cut.min(),cut.max())
    lift=18 if label=='cheer' else 0
    sh=round(px*(.292 if az==90 else .316))
    shadow(sheet,cx,ground-2,sh,round(px*.039),.65 if lift else .92)
    overlay(sheet,cut,round(cx-w/2),ground-h+9-lift)
def game_size():
    sheet=panelbg(325,960,40)
    for i,(act,f,a,dist) in enumerate([('wave',18,29,6),('walk',6,147,7.5),('pick',9,-30,8),('fish',22,-62,9),('stand',18,0,12)]):
        shoot(sheet,[112,325,514,690,864][i],279,a,33,920/dist,act,f,207)
    save_colors('In game',sheet,'tmp/game.png')
def labels(sheet,actions):
    body.hide_render=True
    w=1600;h=56
    aim(cam,0,0,(0,0,0),16,w,h)
    sc.display.shading.color_type='SINGLE'
    for i,(label,*_) in enumerate(actions):
        data=bpy.data.curves.new(label,'FONT')
        data.body=label.upper()
        data.align_x='CENTER';data.align_y='CENTER'
        data.space_character=1.24
        data.size=.304
        ob=bpy.data.objects.new(label,data)
        ob.rotation_euler=(pi/2,0,0)
        ob.location=((i-2.5)*2.66,0,.003)
        sc.collection.objects.link(ob)
    letters=snap(w,h,3,'tmp/labels.png')
    overlay(sheet,letters,0,1043,np.array([57,89,82]))
def layout():
    sheet=panelbg(1110,1600,684)
    for label,az,tilt,cx in [('front',0,1,205),('side',90,2,599),('back',180,1,981),('turn',-36,8,1383)]:
        shoot(sheet,cx,646,az,tilt,377,label,maxw=374)
    actions=[('walk',13,139,18),('wave',18,-5,6),('fish',55,-39,12),('pick',8,32,7),('sit',27,17,11),('cheer',10,-10,5)]
    for i,(label,f,az,tilt) in enumerate(actions):
        shoot(sheet,135+i*266,1041,az,tilt,190,label,f,maxw=243)
    labels(sheet,actions)
    save_colors('Oto',sheet,'out/sheet.png')
game_size()
layout()
