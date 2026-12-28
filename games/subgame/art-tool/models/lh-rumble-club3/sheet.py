# The model sheet is rendered from the final player asset, including the JPEG.
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.fps=24
bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/lh-rumble-club3.glb'))
rig=bpy.data.objects['club3']
ob=bpy.data.objects['soft']
rig.data.pose_position='REST'
init_render('TEXTURE')
s.display.render_aa='32'
def distances():
    for i,(a,dist) in enumerate([(0,2),(pi,3)]):
        if i:show('ready',10)
        else:show('idle',26)
        cam=s.camera
        cam.data.type='PERSP'
        ctr=Vector((0,0,.74))
        cam.location=ctr+Vector((0,(-1 if i==0 else 1)*dist,.25 if i==0 else .46))
        cam.rotation_euler=(ctr-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.data.lens=42
        s.render.resolution_x=s.render.resolution_y=760
        s.render.filepath=os.path.abspath('tmp/game%d.png'%i)
        bpy.ops.render.render(write_still=True)
    s.camera.data.type='ORTHO'
    rig.data.pose_position='REST'
    bpy.context.view_layer.update()
distances()
def picture(name):
    im=bpy.data.images.load(os.path.abspath('tmp/'+name+'.png'),check_existing=False)
    w,h=im.size;im.colorspace_settings.name='Non-Color'
    px=np.empty((h,w,4),'f')
    im.pixels.foreach_get(px.ravel())
    bpy.data.images.remove(im)
    return px[::-1]
W=1600;H=1090
yy,xx=np.mgrid[:H,:W].astype('f')
vignette=((xx-800)/950)**2+((yy-366)/518)**2
paper=np.array([244,245,239])[None,None,:]-vignette[...,None]*10
paper[701:]=np.array([243,233,217])[None,None,:]+(yy[701:,:,None]-879)*.019-((xx[701:,:,None]-800)/800)**2*4
canvas=paper/255
def place(name,cx,bottom,w,h):
    p=picture(name)
    inside=p[:,:,3]>.12
    ys,xs=np.where(inside)
    p=p[ys.min():ys.max()+1,xs.min():xs.max()+1].copy()
    # Integrate subpixels in premultiplied alpha.
    sh,sw=p.shape[:2]
    p[:,:,:3]*=p[:,:,3:]
    hh=sh//2;ww=sw//2
    a=p[:hh*2,:ww*2].reshape(hh,2,ww,2,4).mean(axis=(1,3))
    ix=round(cx-ww/2);iy=bottom-hh
    assert ix>=0 and ix+ww<=W and iy>=0 and bottom<=H
    # Grounding shadow anchored to each shoe
    footprint=np.where(a[-max(5,int(hh*.028)):,:,3].max(0)>.08)[0]
    center=ix+footprint.mean()
    dx=xx-center;dy=yy-bottom
    sw=(footprint.max()-footprint.min())*.5
    shadow=np.exp(-(dx/(sw*1.1+hh*.078))**2-(dy/(hh*.021))**2)*.145
    for x in np.split(footprint,np.where(np.diff(footprint)>3)[0]+1):
        if len(x)<3:continue
        shadow+=np.exp(-((xx-(ix+x.mean()))/(len(x)*.66))**2-(dy/(hh*.0098))**2)*.235
    canvas[:]*=1-shadow[...,None]*np.array([.91,.97,1.])
    dest=canvas[iy:bottom,ix:ix+ww]
    dest[:]=a[:,:,:3]+dest*(1-a[:,:,3:])
    print(name,ix,iy,ww,hh)
for i,angle in enumerate([0,pi/2,pi,.71]):
    name='sheet%d'%i
    render(name,angle,(0,0,.69),1.496,858,1300,.026 if i==3 else 0)
    place(name,200+i*400,650,400,621)
poses=[('ready',21,-2.91),('throw',28,1.3),('throw',39,-.28),('glad',19,-.29),('cheer',13,.04),('sad',32,-.51)]
for i,(name,fr,a) in enumerate(poses):
    tag='take%d'%i
    snap(name,fr,a,tag,536,680,.07)
    place(tag,round((i+.5)*W/6),1041,254,326)
def save_png(dst,arr):
    h,w=arr.shape[:2]
    block=np.ones((h,w,4),'f')
    block[:,:,:3]=np.clip(arr[::-1],0,1)
    im=bpy.data.images.new('Frog | league',w,h,alpha=False,float_buffer=False)
    im.pixels.foreach_set(block.ravel())
    im.update()
    im.filepath_raw=os.path.abspath(dst)
    im.file_format='PNG'
    im.save()
save_png('out/sheet.png',canvas)
