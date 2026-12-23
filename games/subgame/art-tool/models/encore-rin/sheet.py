# Unlit contact sheet. Use rendered alpha over a midnight gradient and
# a small painted contact shadow. Pixel coordinates are top-down.
PW,PH=1600,2536
def label(x,y,caption,size,lit=False,align='CENTER'):
    font=bpy.data.curves.new('caption','FONT')
    font.body=caption;font.align_x=align;font.align_y='CENTER'
    font.space_character=1.18;font.size=size/400
    o=bpy.data.objects.new('caption',font);sc.collection.objects.link(o)
    o.location=((x-PW*.5)/400,-3,(PH*.5-y)/400);o.rotation_euler[0]=pi*.5
    mat=bpy.data.materials.new('lettering')
    mat.diffuse_color=(.21,.94,1,1) if lit else (.78,.83,.94,1)
    font.materials.append(mat);snaps.append(o)
yy,xx=np.ogrid[:PH,:PW]
background=np.zeros((PH,PW,3),np.float32)
background[:]=[.016,.018,.04]
background+=np.exp(-((yy-429.)/490)**2)[:,:,None]*[.049,.051,.075]
background+=np.exp(-((xx-1310.)/550)**2-((yy-445.)/450)**2)[:,:,None]*[0,.018,.025]
background+=np.exp(-((xx-168.)/472)**2-((yy-435.)/460)**2)[:,:,None]*[.018,0,.013]
def figure(name,x,baseline,angle,px,w,h,el=0):
    tmp=snap(name,0,0,angle,1,el)
    vs=np.array([list(tmp.matrix_world@p.co) for p in tmp.data.vertices])
    mn,mx=vs.min(0),vs.max(0)
    k=min(px,w/(mx[0]-mn[0]),h/(mx[2]-mn[2]))
    tmp.matrix_world=Matrix.Translation(((x-PW*.5-(mn[0]+mx[0])*k/2)/400,0,(PH*.5-baseline-mn[2]*k)/400))@Matrix.Scale(k/400,4)@tmp.matrix_world
    mxpos=x+k*(np.mean(vs[vs[:,2]<mn[2]+.035,0])-.5*(mn[0]+mx[0]))
    sw=k*(.35 if name=='squat' else .206)
    sy=baseline+1
    background[max(0,sy-33):sy+34]*=(1-.62*np.exp(-((yy[max(0,sy-33):sy+34]-sy)/9)**2-((xx-mxpos)/sw)**2))[:,:,None]
def rule(y):
    background[y:y+1,47:-47]=[.145,.157,.227]
    background[y-1:y+2,47:123]=[.07,.88,1]
    background[y-1:y+2,-75:-47]=[.97,.055,.31]
label(48,39,'RIN',39,True,'LEFT')
label(1552,40,'ENCORE    /    CHARACTER TURNAROUND',19,False,'RIGHT')
rule(68)
for j,(x,a,legend) in enumerate([(212,0,'FRONT'),(591,90,'PROFILE'),(966,180,'BACK'),(1378,-37,'THREE-QUARTER')]):
    figure('idle',x,840,a,429,377,748)
    label(x,874,legend,19)
rule(910)
captions=['DEEP SQUAT','HIGH KNEE','REACH','CROSSED ARMS','ELBOW   140°','TWIST   50°','SIDE BEND   35°','HIP SHIFT   12 CM','FRONT KICK']
for i,(name,a,legend) in enumerate(zip(poses,angles,captions)):
    j=i//3;x=[278,800,1322][i%3]
    baseline=1375+533*j
    background[baseline-442:baseline+18]+=np.exp(-((yy[baseline-442:baseline+18]-baseline+218)/198)**2-((xx-x)/242)**2)[:,:,None]*[.032,.038,.064]
    figure(name,x,baseline,a,248 if i!=0 else 325,481,436)
    label(x,baseline+44,'%02d    /    '%(i+1)+legend,20,True)
rule(PH-22)
render('tmp/proofs.png',PW,PH,4)
sheet=bpy.data.images.load(os.path.abspath('tmp/proofs.png'))
sheet.colorspace_settings.name='Non-Color'
pixels=np.empty(PH*PW*4,np.float32);sheet.pixels.foreach_get(pixels)
pixels=pixels.reshape(PH,PW,4)
alpha=pixels[:,:,3:4]
back=1.055*np.power(background[::-1],1/2.4)-.055
pixels[:,:,:3]=pixels[:,:,:3]*alpha+back*(1-alpha)
pixels[:,:,3]=1
final=bpy.data.images.new('Rin turntable',PW,PH,float_buffer=False,alpha=False)
final.colorspace_settings.name="Non-Color"
final.pixels.foreach_set(pixels.ravel());final.update()
sc.render.image_settings.color_mode='RGB'
final.filepath_raw=os.path.abspath('out/sheet.png');final.file_format='PNG';final.save()
