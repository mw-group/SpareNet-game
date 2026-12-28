# Re-open the shipped file in an empty scene. Render only what the engine gets.
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=24
bpy.ops.import_scene.gltf(filepath=path(target),bone_heuristic='BLENDER')
body=bpy.data.objects['body'];arm=bpy.data.objects['bakery3']
arm.data.pose_position='REST'
mat=body.data.materials[0]
mat.node_tree.nodes.active=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
c=viewsetup('TEXTURE')
scene.display.render_aa='32'
def letters(act,w,h):
    data=bpy.data.curves.new('Caption','FONT')
    data.body=act.upper()
    data.space_character=1.22
    data.align_x='CENTER'
    data.align_y='CENTER'
    data.size=.23
    text=bpy.data.objects.new('Caption',data)
    scene.collection.objects.link(text)
    text.rotation_euler[0]=pi/2
    body.hide_render=True
    view(c,0,0,(0,0,0),.38,w,h,'caption')
    body.hide_render=False
    bpy.data.objects.remove(text,do_unlink=True)
    im=bpy.data.images.load(path('tmp/caption.png'),check_existing=False)
    buf=np.empty(w*h*4,'f');im.pixels.foreach_get(buf)
    bpy.data.images.remove(im)
    txt=buf.reshape(h,w,4)[::-1]
    txt[:,:,:3]=[.265,.334,.302]
    return txt
def contact(image,cx,bottom,wide,blur,strength):
    y,x=np.ogrid[:image.shape[0],:image.shape[1]]
    shadow=np.exp(-((x-cx)/wide)**2-((y-bottom)/blur)**2)*strength
    image[:]=image*(1-shadow[:,:,None]*[.84,.91,1])
def makesheet():
    y,x=np.ogrid[0:1152,0:1600]
    sheet=np.zeros((1152,1600,3),'f')
    t=.62*((x-790)/980)**2+((y-334)/665)**2
    sheet[:]=C([250,248,239])-mul2(t,[16,16,14])
    sheet[766:]=C([211,226,212])-mul2(t[766:],[6,6,4])+mul2((y[766:]-766)/390,[14,12,14])
    sheet[765:767]=[184,188,168]
    m=2
    for j,(cx,az) in enumerate(zip([210,601,986,1388],[0,-90,180,37])):
        im=renderframe(None,1,az,0,394*m,748*m,size=1.901)
        yy,xx=np.where(im[:,:,3]>.1)
        x0=round((cx*m-(xx.min()+xx.max())/2)/m)
        y0=round((717*m-yy.max())/m)
        contact(sheet,cx,717,149,16,.143)
        contact(sheet,cx,716,77,5,.26)
        add(sheet,im.reshape(748,m,394,m,4).mean(axis=(1,3)),x0,y0)
    for i,(name,frame,az,el) in enumerate([('run',4,23,5),('pass',5,-22,7),('kick',5,31,7),('slide',11,27,12),('sprint',5,-57,6),('cheer',19,-14,6)]):
        cx=[143,405,670,933,1194,1452][i]
        im=renderframe(name,frame,az,el,268*m,316*m,margin=1.115)
        yy,xx=np.where(im[:,:,3]>.1)
        x0=round((cx*m-(xx.min()+xx.max())/2)/m)
        y0=round((1081*m-yy.max())/m)
        if name=='cheer':y0-=6
        contact(sheet,cx,1083,98,12,.175)
        add(sheet,im.reshape(316,m,268,m,4).mean(axis=(1,3)),x0,y0)
        add(sheet,letters(name,720,120).reshape(40,3,240,3,4).mean(axis=(1,3)),cx-120,1093)
    writepic(sheet,'out/sheet.png')
def mul2(t,v):return t[...,None]*C(v)
def fieldtest():
    pic=np.zeros((450,930,3),'f')+[101,163,73]
    for i,(a,k,az) in enumerate([('idle',1,0),('kick',5,42),('run',5,-49),('sprint',1,139),('slide',10,21),('pass',3,180),('draw',5,30),('run',13,-115)]):
        # 50 degree vertical field of view on a 1080 pixel display
        dist=8 if i<4 else 15
        h=dist*math.tan(radians(25))*2*256/1080
        im=renderframe(a,k,az,32,230,256,size=h)
        add(pic,im,i%4*230,0 if i<4 else 187)
    writepic(pic,'tmp/field.png')
makesheet()
fieldtest()
