from mathutils import Euler
def gamesheet():
    # Screen space in final pixels, landscape 4:3, camera tipped down slightly
    w,h=1600,1200
    tilt=.055
    seq=[('rest',1,0,231,720,352),('rest',1,90,607,720,352),('rest',1,180,937,720,352),('rest',1,-49,1358,720,352),
        ('idle',31,3,129,1124,185),('walk',5,-30,390,1124,185),('attack',8,14,666,1124,185),('hit',6,-14,937,1124,185),('melt',14,62,1205,1124,185),('rise',26,-30,1470,1124,185)]
    # Set each pair of body/light meshes at the requested magnification.
    items=snapshots([(n,f,a,0,0) for n,f,a,*r in seq])
    shadows=[]
    for i,(n,f,a,col,base,res) in enumerate(seq):
        pair=items[i*2:i*2+2]
        rot=np.array(Euler((0,0,a*pi/180)).to_matrix())
        xyz=np.array([v.co[:] for v in pair[0].data.vertices])@rot.T*res
        X=xyz[:,0]
        Z=xyz[:,2]*cos(tilt)+xyz[:,1]*sin(tilt)
        if n=='rest':mid=0
        else:mid=(X.min()+X.max())/2
        zero=Z.min()
        print('plate',n,int(col+X.min()-mid),int(col+X.max()-mid),int(base-(Z.max()-zero)))
        for o in pair:
            o.scale=(res,res,res)
            o.location=(col-mid-w/2,0,(h/2-base-zero)/cos(tilt))
        foot=X[Z<zero+7]
        shadows.append((col-mid+np.mean(foot),base,res,np.ptp(foot)))
    def typeface(msg,x,y,height,track,tint,align='CENTER'):
        font=bpy.data.curves.new('caption','FONT')
        font.body=msg
        font.size=height
        font.align_x=align
        font.align_y='CENTER'
        font.space_character=track
        font.resolution_u=12
        o=bpy.data.objects.new('caption',font)
        sc.collection.objects.link(o)
        o.rotation_euler.x=pi/2-tilt
        o.location=(x-w/2,0,(h/2-y)/cos(tilt))
        mat=bpy.data.materials.new('caption')
        mat.diffuse_color=tuple((np.array(tint)/255)**2.2)+(1,)
        o.data.materials.append(mat)
    title=[162,236,221];ivory=[250,221,156]
    typeface('DRIP',46,38,40,1.47,title,'LEFT')
    typeface('3,200 TRIANGLES     /     1024 PX     /     UNLIT',1553,37,17.5,1.19,[179,202,208],'RIGHT')
    for n,f,a,x,base,res in seq[4:]:typeface(n.upper(),x,1163,21,1.35,ivory)
    sc.render.film_transparent=True
    sc.render.image_settings.color_mode='RGBA'
    # Named in pixels so the plate can be reproduced at a different resolution.
    global cam_render
    cam_render('plate.png',[],[],w*2,h*2,w,0,tilt)
    im=bpy.data.images.load(os.path.abspath('plate.png'))
    im.colorspace_settings.name='Non-Color'
    data=np.empty(w*h*4*4,np.float32)
    im.pixels.foreach_get(data)
    px=data.reshape(h*2,w*2,4)[::-1]
    print('corner alpha',px[0,0].tolist())
    y,x=np.mgrid[:h,:w]
    glow=np.exp(-((y-423)/363)**2-((x-765)/1140)**2)
    back=np.array([33.,44.,60.])+glow[:,:,None]*[28,30,28]
    back+=rgb2(np.exp(-((y-993)/190)**2))*[9,11,12]
    for cx,fy,res,spread in shadows:
        r=spread*.65+res*.066
        m=np.exp(-((x-cx)/(r*1.33))**2-((y-fy)/(res*.026))**2)
        d=np.exp(-((x-cx)/(r*.76))**2-((y-fy)/(res*.011))**2)
        back*=1-rgb2(.33*m+.43*d)
    back[756,44:1555]=[102,130,138]
    back[37,232:1085]=[114,138,137]
    alpha=px[:,:,3:]
    layer=px[:,:,:3]*alpha
    photo=layer.reshape(h,2,w,2,3).mean((1,3))*255
    amt=alpha.reshape(h,2,w,2,1).mean((1,3))
    savepic(photo+back*(1-amt),'out/sheet.png','PNG')
def rgb2(t):return t[:,:,None]
gamesheet()
