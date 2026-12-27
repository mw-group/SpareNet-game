"""Proof from the uploaded engine file. Neutral surround and type are added only here."""
from proof import *
from playback import File
from motion import allskins,extremes,bones,lengths
from PIL import ImageFilter
from math import exp,tan
import random
W,H=1600,2756
paper=(212,207,197);ink=(35,34,32);ash=(187,182,174);white=(245,241,233)
gl=File();tex=gl.tex
photo=Image.new('RGB',(W,H),paper)
def panel(x,y,w,h,color,grain=0):
    a=Image.new('RGB',(w,h),color)
    if grain:
        rng=np.random.default_rng(34+x+y)
        noise=np.zeros((h,w))
        for r,b in [(1,1.35),(5,.67),(47,.74)]:
            noise+=np.asarray(Image.fromarray(rng.normal(0,1,(h//r,w//r)).astype('f')).resize((w,h),Image.Resampling.BILINEAR))*b
        a=Image.fromarray(np.clip(np.asarray(a)+noise[:,:,None]*grain,0,255).astype(np.uint8))
    photo.paste(a,(x,y))
def label(x,y,text,size=16,spacing=1.55,color=ink,align='center'):
    font=ImageFont.load_default(size=int(size*3))
    widths=[font.getlength(c)+3*spacing for c in text]
    w=sum(widths)
    tmp=Image.new('RGBA',(int(w+14),int(size*4.6)))
    draw=ImageDraw.Draw(tmp)
    offset=2
    for c,gw in zip(text,widths):
        draw.text((offset,0),c,font=font,fill=color)
        offset+=gw
    tmp=tmp.crop(tmp.getbbox())
    tmp=tmp.resize((round(tmp.width/3),round(tmp.height/3)),Image.Resampling.LANCZOS)
    x=int(x-(tmp.width/2 if align=='center' else tmp.width if align=='right' else 0))
    photo.paste(tmp,(x,int(y-tmp.height/2)),tmp)
def shadow(cx,y,width,dark=.24):
    width=int(width)
    h=max(6,int(width*.056))
    yy,xx=np.mgrid[-h:h,-width:width]
    v=(xx/(width*.47))**2+(yy/(h*.48))**2
    q=np.exp(-v)*dark
    photo.paste(ink,(int(cx-width),int(y-h),int(cx+width),int(y+h)),Image.fromarray((q*255).astype(np.uint8)))
def put(m,angle,cx,base,w,h,elev=5,scale=None,black=False,contact=True,emit=None,ss=2):
    M=view(angle,elev)
    p=np.concatenate([o.p for o in m])@M.T
    lo=p.min(0);hi=p.max(0)
    if scale is None:scale=min((w-4)/(hi[0]-lo[0]),(h-4)/(hi[1]-lo[1]))
    mid=(lo+hi)/2
    if emit is not None:
        rng=random.Random(466)
        E=(M@emit-mid)*scale
        ex=cx+E[0];ey=base-(hi[1]-lo[1])*scale*.5+E[1]
        end=ey+scale*emit[2]*cos(radians(elev))
        if end>base+1:end=base
        draw=ImageDraw.Draw(photo,'RGBA')
        for j in range(int((end-ey)*4)):
            v=rng.random();x=ex+rng.gauss(0,scale*(3+v*5))+2.4*sin(6*v)
            y=ey+v*(end-ey);d=rng.random()*.89+.28
            draw.ellipse((x-d,y-d,x+d,y+d),fill=(125+rng.randrange(47),66,38,round(168*(1-.53*v))))
    pic=render(m,tex if not black else np.zeros((1,1)),angle,elev,w,h,scale=scale,ss=ss)
    height=int((hi[1]-lo[1])*scale)
    if contact and not black:shadow(cx,base-1,min(w*.49,scale*530),.34)
    photo.paste(pic,(round(cx-w/2),round(base-height*.5-h*.5)),pic)
def man(x,y,scale,col):
    path=[(0,1800),(51,1790),(73,1758),(79,1710),(77,1666),(86,1660),(76,1626),(67,1626),
          (52,1591),(51,1559),(128,1528),(178,1512),(199,1476),(212,1420),(220,1341),(241,1246),
          (255,1199),(248,1165),(275,1090),(287,1000),(308,952),(312,892),(301,858),(285,845),
          (275,898),(258,931),(253,917),(233,890),(237,932),(244,960),(199,1087),(191,1174),
          (166,1228),(141,1311),(118,1208),(117,1134),(140,1054),(147,981),(144,904),(150,831),
          (135,719),(128,606),(125,515),(150,401),(144,323),(130,218),(124,111),(137,77),
          (166,43),(171,10),(164,0),(76,0),(64,15),(64,74),(71,129),(52,314),(57,393),
          (46,494),(57,567),(34,680),(8,836),(0,849)]
    pp=path+[(-u,v) for u,v in path[::-1]]
    width=round(662*scale+6);height=round(1812*scale+7)
    tmp=Image.new('RGBA',(width*4,height*4))
    ImageDraw.Draw(tmp).line([(width*2+4*u*scale,(height-4)*4-4*v*scale) for u,v in pp],fill=col,width=6,joint='curve')
    tmp=tmp.resize((width,height),Image.Resampling.LANCZOS)
    photo.paste(tmp,(round(x-width/2),round(y-height+4)),tmp)
def band(y,title,caption):
    panel(0,y,W,42,ink)
    label(30,y+21,title,16,2.3,white,'left')
    label(1570,y+21,caption,14,1.8,paper,'right')
def assemble():
    rest=[gl.mesh['body'],gl.mesh['sack']];empty=[rest[0],gl.mesh['flat']]
    panel(0,0,W,74,ink)
    label(30,37,'THE RUST-SCRAPER',36,3.4,white,'left')
    label(1568,37,'SW   /   1.35 m      +      2 984 TRIANGLES      +      UNLIT',15,1.7,paper,'right')
    panel(0,74,W,489,paper,1)
    for i,(a,title) in enumerate([(0,'FRONT'),(90,'PROFILE'),(180,'BACK'),(35,'THREE QUARTERS')]):
        put(rest,a,i*400+200,514,399,428,4,scale=.304,ss=3)
        label(i*400+200,540,title,14,2.25)
    panel(0,563,W,357,(63,61,59),.7)
    face=render(rest,tex,21,3,408,357,center=(12,409,784),scale=1.027,ss=2)
    photo.paste(face,(0,563),face)
    for x,ang,title in [(575,136,'FULL    /    POWDER PREVIEW'),(901,167,'EMPTY'),(1198,-82,'EMPTY    /    PROFILE')]:
        put(rest if x==575 else empty,ang,x,866,313,284,elev=8,scale=.187 if x==575 else .211,emit=bones['leak'][1] if x==575 else None)
        label(x,894,title,13,1.68,white)
    panel(1350,563,250,357,(174,169,161),.75)
    for i,a in enumerate([0,180]):
        put(rest,a,1475,721+154*i,228,150,5,black=True,ss=2)
    label(1475,895,'SILHOUETTES',12,1.79)
    band(920,'DISTANCE   /   FRONT AND BACK','1.80 m REFERENCE     /     50° VERTICAL FIELD     /     456 px')
    for i,color in enumerate([(0,0,0),(127,127,127),(250,248,243)]):
        x=(0,533,1067)[i]
        panel(x,962,(533,534,533)[i],457,color)
        col=(184,181,177) if i==0 else (218,215,211) if i==1 else (128,126,125)
        for distance,base in [(3,1276),(10,1393)]:
            px=456/(2*tan(radians(25))*1000*distance)
            for a,xx in [(0,x+118),(180,x+416)]:
                put(rest,a,xx,base,228,241 if distance==3 else 85,5,scale=px,ss=3,contact=False)
            man(x+267,base,px,col)
            label(x+267,base+14,str(distance)+' m',12,1.28,col)
    band(1419,'RANGE OF MOTION','60° WIND-UP     /     1.50 m THRUST     /     STRESS POSES')
    poses=extremes(allskins())
    for j,(name,f,angle) in enumerate(poses):
        i=j%3;y=1461+j//3*310
        x=266+534*i
        if i==0:panel(0,y,W,310,ash if j==0 else paper,.88)
        a=[52,-98,5,-5,-86,74][j]
        m=gl.apply(gl.palette(f))
        put(m,a,x,y+269,501,256,elev=6 if j!=1 else 13,ss=2,contact=j!=4,emit=f.p['leak'] if j==4 else None)
        label(x,y+290,['DRAW BACK','THRUST','CROSS','TEAR APART','LEAP BACK','FALL'][j],14,2)
    for i,(name,N) in enumerate(lengths.items()):
        y=2081+225*i
        band(y,name.upper(),['2.20 s     /     66 FRAMES','3.30 m/s     /     18 FRAMES','1.20 m/s     /     36 FRAMES'][i])
        panel(0,y+42,W,183,[paper,ash,paper][i],.84)
        angle=[67,-72,60][i]
        frames=[gl.apply(gl.pose(name,N*j/10)) for j in range(10)]
        M=view(angle,5)
        bounds=[np.concatenate([o.p for o in m])@M.T for m in frames]
        sc=min(151/max(np.ptp(p[:,0]) for p in bounds),154/max(np.ptp(p[:,1]) for p in bounds))
        for j,(m,p) in enumerate(zip(frames,bounds)):
            cx=80+160*j
            base=y+213-max(0,round(min(o.p[:,2].min() for o in m)*sc))
            put(m,angle,cx,base,158,166,5,scale=sc,ss=3,contact=False)
    photo.save('out/sheet.png')
    photo.resize((1000,round(H*1000/W)),Image.Resampling.LANCZOS).save('tmp/layout.png')
if __name__=='__main__':assemble()
