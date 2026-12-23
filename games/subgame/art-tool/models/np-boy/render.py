from mathutils import Euler
cam=bpy.data.objects.new('inspect',bpy.data.cameras.new('camera'))
scene.collection.objects.link(cam)
scene.camera=cam;cam.data.type='ORTHO'
def view(angle=0,size=1.5,at=(0,0,.66),pitch=0):
    v=Vector((sin(radians(angle))*cos(radians(pitch)),-cos(radians(angle))*cos(radians(pitch)),sin(radians(pitch))))
    cam.location=Vector(at)+v*4
    cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=size
def config(clay=False):
    scene.render.engine='BLENDER_WORKBENCH'
    scene.display.shading.light='STUDIO' if clay else 'FLAT'
    scene.display.shading.color_type='SINGLE' if clay else 'TEXTURE'
    scene.display.shading.show_specular_highlight=False
    scene.display.shading.show_object_outline=False
    scene.display.shading.show_cavity=clay
    scene.display.shading.cavity_type='WORLD'
    scene.display.render_aa='8'
    scene.render.film_transparent=True
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
def snap(name,w,h):
    scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.render.filepath=os.path.join(D,'tmp',name+'.png')
    bpy.ops.render.render(write_still=True)
def views(name,angles,w,h,size=1.45,at=(0,0,.66),pitch=0):
    copies=[]
    for i,a in enumerate(angles):
        copy=obj.copy();copy.data=obj.data
        scene.collection.objects.link(copy)
        copy.rotation_euler.z=-radians(a)
        copy.location=Vector(((i-(len(angles)-1)*.5)*size*w/h,0,0))-copy.rotation_euler.to_matrix()@Vector(at)
        copies.append(copy)
    obj.hide_render=True
    view(0,max(size,size*w/h*len(angles)),(0,0,0),pitch)
    snap(name,w*len(angles),h)
    for copy in copies:bpy.data.objects.remove(copy,do_unlink=True)
    obj.hide_render=False
config('imagefile' not in globals())
views('study',[0,55,90,180,-115],340,900)
views('heads',[0,-47,90,180],415,512,.36,(0,0,1.18),5)
views('hands',[0,58,110,178],342,440,.23,(.166,-.045,.615))
views('boots',[10,65,115,175],370,390,.30,(.05,-.045,.12),11)
def line(name,samples,w,h,size=1.46,at=(0,0,.66),pitch=0):
    objs=[]
    for i,(clip,f,ang) in enumerate(samples):
        pose(clip,f)
        data=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        copy=bpy.data.objects.new('Pose',data)
        scene.collection.objects.link(copy)
        copy.rotation_euler.z=-radians(ang)
        copy.location=Vector(((i-(len(samples)-1)*.5)*size*w/h,0,0))-copy.rotation_euler.to_matrix()@Vector(at)
        objs.append(copy)
    obj.hide_render=True
    view(0,max(size,size*w/h*len(samples)),(0,0,0),pitch)
    snap(name,w*len(samples),h)
    for copy in objs:
        data=copy.data
        bpy.data.objects.remove(copy,do_unlink=True)
        bpy.data.meshes.remove(data)
    obj.hide_render=False
    pose('stand',0)
line('steps',[('walk',f,87) for f in (0,4,8,12,16)],357,642)
line('gestures',[('stand',60,0),('turn',45,0),('turn',90,0),('bow',38,45),('walk',18,-37)],350,738)
line('neck',[('turn',i,a) for i,a in ((50,0),(87,0),(87,-80),(87,180))],384,470,.38,(0,0,1.165),6)
def viewer_test():
    cam.data.type='PERSP'
    cam.data.sensor_fit='VERTICAL'
    cam.data.angle=radians(55)
    cam.location=(0,-1.5,1.56)
    cam.rotation_euler=(Vector((0,0,.77))-cam.location).to_track_quat('-Z','Y').to_euler()
    snap('lamp',512,720)
    # Eye level over a receding line of copies. Head height goes from 1.5 to 14 m.
    obj.hide_render=True
    copies=[]
    cam.location=(0,0,1.56)
    cam.rotation_euler=(Vector((0,1,-.24))).to_track_quat('-Z','Y').to_euler()
    for distance,delta,a in [(1.5,-.67,159),(2.75,-.17,-62),(4.5,.12,0),(7,.36,-140),(14,.63,180)]:
        data=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        copy=bpy.data.objects.new('Far',data)
        scene.collection.objects.link(copy)
        copy.rotation_euler.z=radians(a)
        copy.location=(delta*distance,distance,0)
        copies.append(copy)
    snap('range',1320,768)
    for copy in copies:bpy.data.objects.remove(copy,do_unlink=True)
    cam.data.type='ORTHO'
    cam.data.sensor_fit='AUTO'
    obj.hide_render=False
viewer_test()
def print_caption(name,labels):
    letters=[]
    for i,text in enumerate(labels):
        curve=bpy.data.curves.new(name,'FONT')
        curve.body=text
        curve.size=22
        curve.space_character=1.22
        curve.align_x='CENTER';curve.align_y='CENTER'
        word=bpy.data.objects.new('ink',curve)
        scene.collection.objects.link(word)
        word.rotation_euler=(pi/2,0,0)
        word.location=((i-1.5)*400,0,0)
        letters.append(word)
    obj.hide_render=True
    view(0,1600,(0,0,0))
    scene.display.shading.color_type='SINGLE'
    snap(name,3200,112)
    for word in letters:bpy.data.objects.remove(word,do_unlink=True)
    obj.hide_render=False
    scene.display.shading.color_type='TEXTURE'
def rgba(name):
    im=bpy.data.images.load(os.path.join(D,'tmp',name+'.png'),check_existing=False)
    im.colorspace_settings.name='Non-Color'
    w,h=im.size
    x=np.zeros(w*h*4,'f')
    im.pixels.foreach_get(x)
    bpy.data.images.remove(im)
    return x.reshape(h,w,4)[::-1]
def sheet():
    scene.display.render_aa='16'
    line('views',[('stand',0,a) for a in (0,90,180,-39)],400,900,1.455)
    line('actions',[('stand',60,-12),('walk',18,64),('turn',45,10),('bow',37.5,62)],400,672,1.47)
    print_caption('directions',['FRONT','PROFILE','BACK','THREE QUARTERS'])
    print_caption('clips',['STAND','WALK','TURN','BOW'])
    H=1670;W=1600
    yy,xx=np.mgrid[0:H,0:W]
    # A mount of warm grey paper. The figures are flat Workbench texture renders.
    brightness=4*np.cos((yy-390)*pi/900)+4*(1-((xx-800)/800)**2)
    paper=(np.array([219,216,205])+brightness[:,:,None]).astype('f')
    paper+=np.random.default_rng(87).normal(0,.68,(H,W,1))
    def row(img,text,top,caption):
        image=rgba(img)
        rgb=image[:,:,:3]*255
        alpha=image[:,:,3:]
        target=paper[top:top+len(image)]
        # contact, limited to the surface of the mount
        for cell in range(4):
            off=400*cell
            mask=alpha[:,off:off+400,0]
            pts=np.argwhere(mask>.65)
            last=max(pts[:,0])
            base=mask[last-7:last+1].mean(axis=0)
            g=np.arange(-85,86)
            y,x=np.mgrid[0:len(image),0:400]
            shade=np.zeros_like(x,dtype='f')
            for sigma,dy,opacity in [(46,10,.15),(12,3,.29)]:
                blur=gauss(g,sigma);blur/=blur.sum()
                shade+=np.convolve(base,blur,mode='same')*gauss(y-last,dy)*opacity
            target[:,off:off+400]=mix(target[:,off:off+400],[67,55,49],shade)
        target[:]=target*(1-alpha)+alpha*rgb
        ink=rgba(text)[:,:,3].reshape(56,2,1600,2).mean(axis=(1,3))
        region=paper[caption-28:caption+28]
        region[:]=mix(region,[59,74,80],ink)
    row('views','directions',5,909)
    row('actions','clips',943,1624)
    paper[946,58:777]=[163,148,122]
    paper[946,823:1542]=[163,148,122]
    # repeat the little embroidered compass rose between rows
    theta=np.arctan2(yy-946,xx-800)
    r=np.hypot(xx-800,yy-946)
    star=np.cos(4*theta)**10
    ink=cl(3+star*(8+2*np.cos(4*theta))-r,0,1)
    paper=mix(paper,[159,126,80],ink)
    # write sRGB values as PNG without a second display transform
    import zlib
    def chunk(k,p):
        return struct.pack('>I',len(p))+k+p+struct.pack('>I',zlib.crc32(k+p))
    rows=cl(paper+.5,0,255).astype('uint8')
    idat=zlib.compress(b''.join(b'\0'+r.tobytes() for r in rows),8)
    open('out/sheet.png','wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',W,H,8,2,0,0,0))+chunk(b'IDAT',idat)+chunk(b'IEND',b''))
sheet()
