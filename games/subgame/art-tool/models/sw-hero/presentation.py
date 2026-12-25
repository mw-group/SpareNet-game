# All views on this plate are flat-textured Workbench renders of the rig.
def field(W,H,c):
    j,i=np.mgrid[0:H,0:W]
    uneven=noise(i/120,j/152)*1.46+noise(i/5,j/9)*.83+noise(i*.88,j*.93)*1.67
    return v(*c)+uneven[:,:,None]
def align(back,im,cx,y):
    h,w=im.shape[:2];x=cx-w//2
    if x<0:im=im[:,-x:];x=0
    if x+im.shape[1]>1600:im=im[:,:1600-x]
    paste(back,im,x,y)
def stamp(back,word,x,y,tone=67,size=14):
    font=bpy.data.curves.new('caption','FONT')
    font.body=word;font.align_x='CENTER';font.align_y='CENTER';font.space_character=1.32
    font.size=size/100
    ob=bpy.data.objects.new('caption',font);bpy.context.collection.objects.link(ob)
    ob.rotation_euler.x=pi/2
    for m in models.values():m.obj.hide_render=True
    w=212;h=38
    data=render(w,h,0,0,h/100,(0,0,0))
    for m in models.values():m.obj.hide_render=False
    bpy.data.objects.remove(ob,do_unlink=True)
    data[:,:,:3]=tone/255
    align(back,data,x,y-19)
def shadow(back,im,cx,y):
    iy,ix=np.where(im[:,:,3]>.25)
    ex=ix[iy>iy.max()-12]
    if not len(ex):return
    x=int(cx+ex.mean()-im.shape[1]/2)
    y+=iy.max()
    j,i=np.mgrid[-13:14,-112:113]
    dark=np.exp(-((i/78)**2+(j/5.3)**2))*(.16+.048*noise(i/19,j*.78))
    back[y-13:y+14,x-112:x+113]*=1-dark[:,:,None]
stand()
canvas=field(1600,2680,(203,200,194))
for cx,angle in [(211,0),(574,90),(927,180),(1395,37)]:
    h=665
    im=render(720,h,angle,3,2.045,(0,0,.875))
    shadow(canvas,im,cx,0);align(canvas,im,cx,0)
# high camera at 5 metres from waist
for j,bg in enumerate([(45,44,44),(133,131,129),(231,228,221)]):
    x=j*338;w=338;h=408;y=666
    canvas[y:y+h,x:x+w]=field(w,h,bg)
    cam.data.type='PERSP';cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=27;cam.data.lens=46
    im=render(w,h,183,19,2.5,(0,0,.92))
    cam.data.type='ORTHO';cam.data.sensor_fit='AUTO'
    paste(canvas,im,x,y)
canvas[666:1074,1014:]=field(586,408,(151,148,145))
paste(canvas,render(586,408,-9,3,.421,(0,-.005,1.612)),1014,666)
canvas[1074:1900]=field(1600,826,(170,168,164))
for j,(name,t,angle,elev) in enumerate([
    ('ready',13,-39,8),('run',6.5,-94,6),('roll',12.75,-48,14),
    ('light',14.5,0,9),('heavy',27.5,-75,11),('hurt',3,-44,9)]):
    pose(name,t)
    x=266+534*(j%3);y=1074+413*(j//3)
    im=fitpose(522,364,angle,elev,1.1)
    align(canvas,im,x,y+7)
    stamp(canvas,name.upper(),x,y+384,64,15)
canvas[1900:2290]=field(1600,390,(215,211,204))
stand()
for i,(name,angle,elev,view) in enumerate([('head',28,6,.43),('body',164,9,1.07),('hands',165,5,1.11),('legs',19,4,1.18)]):
    for k,m in models.items():m.obj.hide_render=k!=name
    x=200+400*i
    im=fitpose(392,316,angle,elev,1.21 if i==0 else 1.055)
    align(canvas,im,x,1914)
    stamp(canvas,models[name].label.upper(),x,2253,67,15)
canvas[2290:]=field(1600,390,(130,128,125))
for m in models.values():m.obj.hide_render=True
for path in ('sw-lid','sw-sword'):
    prop=loadprop(path)
    if path=='sw-lid':
        for x,angle in ((205,1),(587,144)):
            im=render(380,328,angle,8,.636,(0,-.074,0))
            align(canvas,im,x,2302)
    else:
        prop.rotation_mode="XYZ";prop.rotation_euler.y=radians(74)
        im=render(800,320,-1,4,.465,(.400,0,.115))
        align(canvas,im,1182,2304)
    bpy.data.objects.remove(prop,do_unlink=True)
stamp(canvas,'SW-LID',397,2643,236,15)
stamp(canvas,'SW-SWORD',1182,2643,236,15)
output(canvas,'out/sheet.png')
