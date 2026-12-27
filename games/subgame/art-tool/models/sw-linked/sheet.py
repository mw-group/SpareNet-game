"""Flat texture proof directly from the GLB. Run with the system python3 after make.py."""
from proof import *
from readback import Game
gl=Game()
W=1600
paper='#d4cfc3';black='#232220';grey='#89867f';light='#f2eee5';stone='#aaa59b'
im=Image.new('RGB',(W,6000),paper)
draw=ImageDraw.Draw(im)
def block(x,y,w,h,color):draw.rectangle((x,y,x+w-1,y+h-1),fill=color)
def label(x,y,txt,color=black,sz=18,tracking=2,where='center',font='Avenir'):
    ft=ImageFont.truetype(font,sz)
    wid=sum(ft.getlength(c) for c in txt)+tracking*(len(txt)-1)
    if where=='center':x-=wid*.5
    elif where=='right':x-=wid
    for c in txt:
        draw.text((round(x),y),c,font=ft,fill=color,anchor='lm')
        x+=ft.getlength(c)+tracking
def bar(y,left,right):
    block(0,y,W,51,black)
    label(34,y+26,left,light,19,3,'left')
    label(W-34,y+26,right,paper,16,2,'right')
def surface(v,f,q,tex,points,faces,vals):
    # The neutral beam and the load are depth-tested studio guides, never exported.
    t=len(v)
    f2=[];u=[]
    for r,col in zip(faces,vals):
        for k in range(2,len(r)):
            f2.append([r[0]+t,r[k-1]+t,r[k]+t])
            tile=int(col)
            tex[1:4,4*tile:4*tile+3]=[tile]*3
            u.append([[ (4*tile+1.5)/1024,2.5/1024]]*3)
    return np.vstack((v,points)),np.vstack((f,f2)),np.vstack((q,u)),tex
def guides(data,beam=True,weight=False):
    v,f,q,tex=data
    if beam:
        a=[V(x,y,z) for x in (-.689,.689) for y,z in [(-.029,.146),(.029,.146),(.029,.195),(-.029,.195)]]
        fs=[[0,1,2,3],[4,5,6,7]]+[[i,(i+1)%4,(i+1)%4+4,i+4] for i in range(4)]
        v,f,q,tex=surface(v,f,q,tex,a,fs,[112,104,161,122,89,117])
    if weight:
        # A dark cast-iron test weight with a narrow upper shoulder.
        a=[]
        for h,w in [(-.119,.069),(-.019,.147),(.077,.162),(.112,.128)]:
            for j in range(8):
                theta=(j+.5)*pi/4
                a.append(V(.005+w*sin(theta),.69-w*cos(theta),h))
        fs=[[i for i in range(8)],[24+i for i in range(8)]]
        vals=[104,42]
        for j in range(3):
            for k in range(8):
                b=j*8+k;c=j*8+(k+1)%8
                fs.append([b,c,c+8,b+8]);vals.append([92,59,35][j]+round(20*cos(k*.77)))
        v,f,q,tex=surface(v,f,q,tex,a,fs,vals)
    return v,f,q,tex
def figure(x,y,w,h,ppm,ang=0,ctr=(0,0,3.75),kind=None,t=0,dist=0,beam=False,load=False,flat=False,pitch=0,flip=False,aa=2):
    data=(*gl.read(kind,t),gl.tex.copy())
    if beam or load:data=guides(data,beam,load)
    a=render(*data,angle=ang,center=V(*ctr),size=(w,h),ppm=ppm,samples=aa,dist=dist,pitch=pitch)
    if flip:a=a.transpose(Image.Transpose.ROTATE_180)
    im.paste('#000000' if flat else a,(x,y,x+w,y+h),a)
def man(cx,bottom,ppm,color):
    # Hand drawn standing scale, 1.8 m, in the plane of the beam.
    w=round(.84*ppm);h=round(1.8*ppm);z=5
    a=Image.new('RGBA',(w*z+20,h*z+20))
    p=ImageDraw.Draw(a)
    pts=[(0,0),(.06,.012),(.086,.055),(.084,.141),(.062,.19),(.066,.236),(.189,.28),(.211,.306),(.236,.49),(.263,.593),(.29,.75),(.325,.837),(.309,.915),(.284,.925),(.254,.846),(.234,.793),(.176,.61),(.15,.465),(.132,.652),(.161,.845),(.148,1.13),(.16,1.32),(.141,1.533),(.136,1.71),(.196,1.772),(.195,1.8),(.061,1.8),(.059,1.71),(.07,1.558),(.048,1.378),(.045,1.24),(.017,.98),(0,.963)]
    pts+=[(-x,y) for x,y in pts[::-1]]
    p.line([(w*z/2+x*z*ppm+10,y*z*ppm+10) for x,y in pts],color,width=round(z*max(1.14,.019*ppm)),joint='curve')
    a=a.resize((w+4,h+4),Image.Resampling.LANCZOS)
    im.paste(a,(cx-w//2-2,bottom-h-2),a)
block(0,0,W,104,black)
label(37,53,'THE HAND-OVER-HAND',light,51,2,'left','Baskerville')
label(1564,37,'SW-LINKED    /    7.50 M',light,20,3,'right')
label(1564,72,'3,200 TRIANGLES     1 × 1024²     45 BONES',paper,16,2,'right')
y=104
block(0,y,W,1800,'#ccc7bb')
for i,(angle,name) in enumerate([(0,'FRONT'),(90,'PROFILE'),(180,'BACK'),(45,'THREE QUARTERS')]):
    x=400*i
    figure(x,y+21,400,1705,220,angle,beam=True)
    label(x+200,y+1757,name,black,18,3)
# Four measurement marks follow the anchors of the chain
for j,pt in enumerate(anchor):
    v=y+21+852.5+(pt[2]-3.75)*220 if j!=4 else y+21+852.5+3.75*220
    draw.line((0,v,19,v),fill='#625e57',width=2)
    draw.line((1580,v,1600,v),fill='#625e57',width=2)
y+=1800
bar(y,'THE LAST MAN','FACE TURNED UPRIGHT      /      THE GRIP      /      OPEN PALMS');y+=51
block(0,y,500,372,'#8b877f')
figure(0,y,500,372,886,5,(-.018,-.083,6.708),flip=True,aa=3)
block(500,y,530,372,'#393735')
figure(500,y,530,372,655,-12,(-.104,-.107,1.889))
block(1030,y,570,372,'#615e58')
figure(1030,y,570,372,564,0,(.006,-.096,7.21))
y+=372
bar(y,'VALUE STUDY    /    3 M','FRONT AND BACK      /      1.80 M TRAVELLER');y+=51
grounds=['#000000','#818181','#f6f3ea'];tones=['#aaa9a5','#e1dfd9','#74736e']
def values(y,dist,height):
    ppm=273/dist
    for i in range(3):
        x=round(W*i/3)
        block(x,y,round(W*(i+1)/3)-x,height,grounds[i])
        for j in range(2):
            cx=x+110+267*j
            figure(cx-101,y+4,202,height-10,ppm,j*180,(0,0,4.18),dist=dist,aa=3 if dist==3 else 5)
            bottom=round(y+height/2+(8.9-4.18)*ppm)
            man(round(cx+.94*ppm),bottom,ppm,['#9e9e9e','#c8c8c8','#939393'][i])
    return y+height
y=values(y,3,912)
bar(y,'VALUE STUDY    /    10 M','SAME LENS      /      1.80 M TRAVELLER');y+=51
y=values(y,10,290)
bar(y,'SILHOUETTES','FROM BELOW      /      135°      225°      270°      315°');y+=51
block(0,y,W,445,paper)
for i,angle in enumerate([0,90,180,45]):
    figure(198*i,y,198,445,54,angle,flat=True,aa=3)
for i,angle in enumerate([135,225,270,315]):
    block(792+202*i,y,202,445,'#55524c')
    figure(792+202*i,y,202,445,59,angle,(0,0,4.43),aa=3,dist=9,pitch=-29)
y+=445
bar(y,'RANGE OF MOTION','GREY BEAM AND TEST WEIGHT OMITTED FROM THE GAME MODEL');y+=51
block(0,y,W,506,stone)
figure(0,y+10,545,436,169,111,(0,-.53,.97),'gather',beam=True,load=True,aa=3)
figure(545,y+10,414,436,168,159,(0,-.53,.97),'gather',beam=True,load=True,aa=3)
figure(958,y+10,150,436,49,9,(0,0,4.1),'full',beam=True,aa=4)
figure(1108,y+10,158,436,53,90,(0,-.58,3.7),'forward',beam=True,aa=4)
figure(1266,y+10,334,436,207,-13,(0,-.12,.946),'release',beam=True,aa=3)
for x,s in [(266,'GATHERED    /    2.20 M'),(752,'UNDER LOAD'),(1033,'8.20 M'),(1187,'+1.20 M'),(1433,'RELEASE')]:
    label(x,y+472,s,black,16,2)
y+=506
for note,name,step,ang,bg,fg in [('5.00 S     /     150 FRAMES     /     0.25 M EACH WAY','hangs',15,0,'#393735',paper),('2.00 S     /     60 FRAMES     /     40 MM UNDER LOAD','reaches',6,30,'#bbb6aa',black)]:
    bar(y,name.upper()+'    /    30 FPS',note);y+=51
    block(0,y,W,594,bg)
    for i in range(10):
        x=i*160;frame=step*i
        figure(x,y+9,160,538,65.4,ang,(0,0,3.8 if name=='hangs' else 3.96),name,frame,beam=True,aa=3)
        label(x+80,y+566,'%03d'%frame,fg,15,1,'center','Menlo')
    y+=594
im=im.crop((0,0,W,y))
im.save('out/sheet.png',compress_level=7)
im.resize((800,y//2),Image.Resampling.LANCZOS).save('tmp/sheet.jpg',quality=93)
print('proof',im.size)
