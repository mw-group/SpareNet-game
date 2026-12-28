"""Studio proof, composed only from fresh unlit renders of the output GLB.
Custom lettering keeps the build independent of platform fonts."""
from bake import col,grad,blob,edge,mix,line,s,atan,bell
from ornament import cloud
import math
from math import pi
from numpy import sqrt,abs
from mathutils import Vector

cam=wb()
flat(cam)
scene.render.image_settings.color_mode='RGBA'
rig.data.pose_position='REST'
# Line lettering on a ten-unit em
font={
'A':'0,10 4,0 8,10|1.6,6.4 6.4,6.4',
'B':'0,10 0,0 4,0 5.5,.45 6.2,1.5 6.2,3.2 5.5,4.3 4,4.8 0,4.8|4,4.8 5.8,5.2 6.9,6.5 6.9,8 6,9.4 4.4,10 0,10',
'C':'7.6,1.1 6,.2 4,0 2,.5 .6,2 0,4 0,6 .6,8 2,9.5 4,10 6,9.8 7.6,8.9',
'D':'0,10 0,0 3,0 5,.5 6.7,1.8 7.5,3.7 7.5,6.3 6.7,8.2 5,9.5 3,10 0,10',
'E':'6,0 0,0 0,10 6,10|0,4.8 5.4,4.8',
'F':'6,0 0,0 0,10|0,5 5.4,5',
'G':'8,1.1 6,.2 4,0 2,.5 .6,2 0,4 0,6 .6,8 2,9.5 4,10 6,9.8 8,9 8,5.8 5.2,5.8',
'H':'0,0 0,10|8,0 8,10|0,4.75 8,4.75',
'I':'0,0 0,10','K':'0,0 0,10|6.8,0 0,6.8|2.6,4.2 7.2,10',
'L':'0,0 0,10 6,10',
'M':'0,10 0,0 4.5,7 9,0 9,10',
'N':'0,10 0,0 7.7,10 7.7,0',
'P':'0,10 0,0 4.5,0 6,.55 6.8,1.9 6.8,3.7 6,5 4.5,5.6 0,5.6',
'R':'0,10 0,0 4.5,0 6,.55 6.8,1.9 6.8,3.7 6,5 4.5,5.6 0,5.6|3.7,5.6 7.2,10',
'S':'6.4,1 5,.2 3,0 1.4,.3 .3,1.5 .3,3 1.2,4.1 5.6,5.7 6.6,6.8 6.6,8.4 5.5,9.6 3.6,10 1.5,9.7 0,8.8',
'T':'0,0 8,0|4,0 4,10',
'U':'0,0 0,6.5 .5,8.4 1.9,9.6 3.7,10 5.5,9.6 6.9,8.4 7.4,6.5 7.4,0',
'V':'0,0 4,10 8,0',
'W':'0,0 2,10 5,3 8,10 10,0',
'X':'0,0 7,10|7,0 0,10','Y':'0,0 4,5.5 8,0|4,5.5 4,10',
'0':'2.9,0 1.3,.45 .4,1.8 0,4 0,6 .4,8.2 1.3,9.55 2.9,10 4.5,9.55 5.4,8.2 5.8,6 5.8,4 5.4,1.8 4.5,.45 2.9,0',
'1':'0,1.7 2.8,0 2.8,10|.7,10 5,10',
'2':'0,1.4 1.2,.35 2.9,0 4.6,.35 5.7,1.6 5.7,3.2 4.6,5 0,10 6.1,10',
'3':'0,.75 1.5,.1 3.4,0 5,.45 5.8,1.5 5.8,3.1 4.9,4.3 3.2,4.9 1.8,4.9|3.2,4.9 5,5.4 6,6.7 6,8.1 5,9.4 3.4,10 1.5,9.9 0,9.1',
'4':'4.9,10 4.9,0 0,6.8 6.6,6.8',
'5':'5.6,0 .7,0 .3,4.4 2.7,4 4.5,4.3 5.7,5.4 6,7 5.6,8.5 4.4,9.6 2.9,10 1.5,9.9 0,9.2',
'6':'5.5,.6 4,0 2.3,.25 .8,1.65 0,4 0,7 .6,8.8 1.8,9.8 3.6,10 5.2,9.2 6,7.75 5.9,5.9 4.9,4.6 3.4,4.1 1.7,4.35 0,5.5',
'7':'0,0 6,0 1.6,10',
'8':'3,4.8 1,4 .3,2.4 1,.75 3,0 5,.75 5.7,2.4 5,4 3,4.8 .8,5.8 0,7.5 .8,9.2 3,10 5.2,9.2 6,7.5 5.2,5.8 3,4.8',
'9':'0,9.5 1.7,10 3.6,9.8 5,8.5 5.8,6.1 5.8,3.2 5.2,1.3 4,.3 2.2,0 .65,.9 0,2.5 .1,4.25 1,5.4 2.6,6 4.4,5.6 5.8,4.6',
'.':'0,9.65 0,10',',':'1,9 0,11.8','/':'0,10 4,0','x':'0,3 5,9|5,3 0,9',' ':'0,0 4,0'}
font['O']='0,5 0,5'
font['Q']='0,5 0,5'
def letters(canvas,word,cx,y,h,clr,space=4,weight=1.18,slant=0):
    path=[];cursor=0
    for k in word:
        if k in 'OQ':
            t=np.linspace(0,pi*2,31)
            strokes=[np.stack([4.45+4.45*np.cos(t),5+5*np.sin(t)],axis=1)]
            if k=='Q':strokes.append(np.array([[5.5,7.5],[9.2,10.6]]))
        else:
            strokes=[np.array([list(map(float,pair.split(','))) for pair in q.split()]) for q in font[k].split('|')]
        if k!=' ':path.extend([st+[cursor,0] for st in strokes])
        cursor+=max(st[:,0].max() for st in strokes)+space
    size=h/10
    for p in path:
        p[:,0]+=(5-p[:,1])*slant
        p=p*size+[cx-(cursor-space)*size/2,y-h/2]
        for a,b in zip(p,p[1:]):
            l,t=(np.minimum(a,b)-size*weight-2).astype(int)
            r,d=(np.maximum(a,b)+size*weight+2).astype(int)
            yy,xx=np.mgrid[t:d,l:r]
            mask=edge(line(xx+.5,yy+.5,*a,*b)-weight*size*.5,.68)
            canvas[t:d,l:r,:3]=mix(canvas[t:d,l:r,:3],clr,mask)

def stamp(sheet):
    yy,xx=np.mgrid[:115,:135]
    ink='192f41';red='e5312b'
    c=sheet[:115,:135,:3].copy()
    for i in range(3):
        c=mix(c,red,edge(line(xx,yy,40+i*8,57+i*8,74,57+i*8)-2.7,.75))
    x=xx-96;y=yy-65
    r=np.hypot(x,y)
    c=mix(c,ink,edge(r-33,.75))
    c=mix(c,'ffb527',edge(r-27.5,.75))
    f=cloud(x*1.6,y*1.48)
    c=mix(c,ink,edge(f-4,1.15))
    c=mix(c,'fff7dd',edge(f,1.1))
    a=atan(y,x);r=np.hypot(x,y)
    z=np.minimum(abs(r-4-a*1.2),abs(r-11.54-a*1.2))
    c=mix(c,red,s(11,7,r)*edge(z-1.2,.72))
    sheet[:115,:135,:3]=c
H=920
yy,xx=np.mgrid[0:H,0:1600].astype(np.float32)
sheet=np.full((H,1600,4),255,np.float32)
c=sheet[:,:,:3]
c[:]=grad(yy,(0,'f4f0e6'),(238,'fcf9f0'),(471,'ebe5d9'),(547,'e7e0d3'),(548,'253e4b'),(H,'142534'))
c[:]=mix(c,'ffffff',.13*blob(xx-840,yy-235,630,224))
stamp(sheet)
letters(sheet,'WATA',251,64,38,'192f41',4.7,3.1,.21)
letters(sheet,'3,500 TRIANGLES    /    1024 x 1024 RGB    /    UNLIT',1284,65,10.5,'39505b',3.75,1.32)
c[64:66,390:974]=col('c6bca9')
c[546:552]=col('eb3d31')
c[546:552,:206]=col('ffb629')
c[546:552,206:229]=col('169d97')
def tile(az,el,center,base,pixels,animation=False):
    large=1160 if not animation else 770
    render=take(cam,az,el,large,large,large/(pixels*2),(0,0,.88))
    rgba=render.copy()
    rgba[:,:,:3]*=rgba[:,:,3:]
    rgba=rgba.reshape(large//2,2,large//2,2,4).mean((1,3))
    mask=rgba[:,:,3]>.025
    py,px=np.where(mask)
    i,j=py.min(),py.max()+1
    l,r=px.min(),px.max()+1
    img=rgba[i:j,l:r];h,w=img.shape[:2]
    left=round(center-w/2)
    print('tile',az,el,w,h,'at',left,base-h)
    assert left>=0 and left+w<=1600
    width=w*(.35 if abs(az)<10 or abs(az-180)<10 else .46)
    ht=(.023+.047*abs(math.sin(math.radians(el))))*w
    d=blob(xx-center,yy-base,width,ht)*.32+blob(xx-center,yy-base,width*.74,ht*.43)*.28
    c[:]=mix(c,'041320' if animation else '796754',d)
    region=c[base-h:base,left:left+w]
    region[:]=img[:,:,:3]*255+region*(1-img[:,:,3:])
for i,(a,e,title) in enumerate([(0,3,'FRONT'),(90,2,'SIDE'),(180,4,'BACK'),(-39,18,'THREE QUARTERS')]):
    cx=209+394*i
    tile(a,e,cx,458,202)
    letters(sheet,title,cx,508,11.5,'38515d',4.8,1.25)
for i,(act,f,az,el) in enumerate([('idle',19,173,22),('lean',1,12,10),('air',4,-57,10),('hit',8,-23,15),('lean',31,139,17),('cheer',18,13,8)]):
    pose(act,f/24)
    cx=143+262.8*i
    tile(az,el,cx,798,124,True)
    letters(sheet,act.upper(),cx,848,14,'fff8dc',4.4,1.12)
    letters(sheet,'%.2f S'%(f/24),cx,880,10.2,'79d4c9',3.7,1.25)
savepic(sheet/255,'out/sheet.png')
# Actual perspective chase-camera study at three and five metres.
views=[]
rig.data.pose_position='REST'
cam.data.type='PERSP'
cam.data.lens=29
for meters in (3,5):
    elev=20*pi/180
    center=Vector((0,0,.90))
    look=Vector((0,math.cos(elev),math.sin(elev)))
    cam.location=center+look*meters
    cam.rotation_euler=(-look).to_track_quat('-Z','Y').to_euler()
    scene.render.resolution_x=620
    scene.render.resolution_y=390
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(scene.render.filepath,check_existing=False)
    data=np.array(im.pixels[:]).reshape(390,620,4)[::-1]
    data[:,:,:3]=data[:,:,:3]*data[:,:,3:]+np.array([.73,.55,.39])*(1-data[:,:,3:])
    data[:,:,3]=1
    views.append(data)
    bpy.data.images.remove(im)
savepic(np.hstack(views),'chase.png')
