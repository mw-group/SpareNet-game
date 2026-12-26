"""Unlit proof from the published GLB. Run with the workspace Python after make.py."""
from check import *
from PIL import ImageDraw,ImageFont
gl=Read()
B,S=body(),stone()
paper=209
page=Image.new('L',(1600,2650),paper)
draw=ImageDraw.Draw(page)
def rect(x,y,w,h,col):draw.rectangle((x,y,x+w-1,y+h-1),fill=col)
def label(x,y,line,col=42,sz=14,space=2,align='center'):
    font=ImageFont.load_default(size=sz*3)
    lengths=[font.getlength(ch)+space*3 for ch in line]
    w=round(sum(lengths)/3)+4
    m=Image.new('L',(w*3,sz*6),0);pen=ImageDraw.Draw(m)
    u=5
    for ch,k in zip(line,lengths):
        pen.text((u,3*sz),ch,font=font,fill=255,anchor='lm');u+=k
    m=m.resize((w,2*sz),Image.Resampling.LANCZOS)
    x=round(x-w*{'left':0,'center':.5,'right':1}[align])
    page.paste(col,(x,y-sz,x+w,y+sz),m)
def line(y,left,right):
    rect(0,y,1600,38,39)
    label(25,y+19,left,227,15,2,'left')
    label(1575,y+19,right,201,13,2,'right')
def shot(ms,x,y,w,h,a=0,e=5,scale=None,bg=paper,center=None,grey=False,aa=3):
    im=view(ms,a,e,(w,h),zoom=scale,bg=bg,tex=gl.tex,center=center,grey=grey,aa=aa)
    page.paste(im,(x,y))
def man(x,bottom,h,bg):
    # 1.8 m outline drawn in the same projection as the unlit model
    p=[(0,0),(.043,.01),(.053,.044),(.045,.094),(.03,.111),(.034,.139),(.107,.168),(.126,.195),(.138,.294),(.145,.346),(.167,.46),(.161,.5),(.14,.541),(.127,.516),(.13,.473),(.098,.371),(.086,.308),(.074,.36),(.087,.423),(.097,.511),(.084,.643),(.083,.708),(.078,.774),(.059,.917),(.06,.959),(.083,.988),(.078,1),(.025,1),(.021,.968),(.023,.898),(.014,.784),(.022,.706),(.013,.614),(0,.536)]
    p+= [(-a,b) for a,b in p[::-1]]
    w=round(.42*h)+4;H=round(h)+4
    m=Image.new('L',(w*4,H*4),bg)
    ImageDraw.Draw(m).line([((w*.5+a*h)*4,(b*h+2)*4) for a,b in p],fill=153 if bg<64 else (60 if bg<160 else 109),width=6 if h>100 else 4,joint='curve')
    page.paste(m.resize((w,H),Image.Resampling.LANCZOS),(round(x-w*.5),round(bottom-h-2)))

rect(0,0,1600,71,27)
label(26,35,'THE PAVING',239,35,5,'left')
label(1574,36,'LOWER PAN      /      UNLIT      /      2 784 TRIANGLES',201,15,2,'right')
stand=gl.model('stoops',0)
for i,(a,title) in enumerate([(0,'FRONT'),(90,'PROFILE'),(180,'BACK'),(-39,'THREE QUARTER')]):
    shot(stand,400*i,77,400,477,a,6,.222)
    label(i*400+200,564,title,51,13,2)
y=589
line(y,'VALUE AND SCALE','1.80 M REFERENCE     /     SAME FOCAL LENGTH')
y+=38
for i,bg in enumerate([0,128,238]):
    left=[0,534,1067][i];t=191 if i==0 else 37
    rect(left,y,534,350,bg)
    for d,offset,xc,manx in [(3,0,141,313),(10,373,430,499)]:
        z=.426/d
        h=round(2010*z)+9
        bottom=y+310
        shot(stand,left+xc-round(.5*(256 if d==3 else 97)),bottom-h+5,256 if d==3 else 97,h,0,0,z,bg,V(0,0,(h/2-5)/z))
        man(left+manx,bottom,1800*z,bg)
        label(left+(214 if d==3 else 460),y+331,str(d)+' M',t,13,2)
y+=350
rect(0,y,1600,334,99)
# Orthographic head study, road surface, back print and silhouette
shot(stand,0,y,470,303,14,1,.567,100,V(0,555,1473))
prone=gl.model('lies',0)
page.paste(view(prone,0,90,(376,303),zoom=.224,bg=100,tex=gl.tex,aa=3,center=V(0,115,0),ground=True),(470,y))
shot(stand[:1],846,y,445,303,190,41,.275,100,V(0,-145,1423))
shot(stand,1291,y,309,303,182,1,.136,180,None,True)
for x,title,c in [(235,'THE WORN CHEEK',235),(658,'AT STREET LEVEL    /    1.24 M',235),(1068,'PRESSURE MARK',235),(1446,'BACK SILHOUETTE',33)]:
    if x==1446:rect(1291,y+303,309,31,180)
    label(x,y+316,title,c,12,2)
y+=334
line(y,'RANGE OF MOTION','STONE AND HANDS')
y+=38
for i,(n,title,a,e) in enumerate([('lift','FULL EXTENSION',25,5),('slam','IMPACT   /   1.90 M',54,8),('turn','TURN   /   60 DEG',-1,7),('knee','ONE KNEE',-57,4)]):
    pose=testpose(n)
    shot([(m,pose.skin(m)) for m in [B,S]],400*i,y,400,318,a,e,bg=184)
    rect(400*i,y+318,400,33,184);label(200+i*400,y+331,title,33,13,2)
y+=351
line(y,'RISE','9 FRAMES     /     0.30 S BLEND')
y+=38
for i,t in enumerate([0,2,4,6,8,9]):
    x=round(i*1600/6)
    shot(gl.model('rise',t),x,y,267,202,71,6,bg=156,aa=2)
    rect(x,y+202,267,26,156)
    label(x+133,y+211,'F '+str(t).zfill(2),26,12,2)
y+=228
for n,title,h,a,e,sc,col in [('lies','2.00 S     /     BREATH  +4 MM TO -4 MM',117,80,8,.062,192),('stoops','3.00 S     /     WEIGHT SHIFT',193,11,4,.086,207),('trudge','1.60 S     /     1.5 M/S',191,68,5,.078,193)]:
    line(y,n.upper()+'      /      30 FPS',title);y+=38
    for i in range(10):
        t=lengths[n]/10*i
        ms=gl.model(n,t)
        ctr={'lies':V(0,-326,-572),'stoops':V(0,0,964),'trudge':V(0,0,897)}[n]
        shot(ms,160*i,y,160,h,a,e,sc,col,ctr,aa=3)
    y+=h
page.crop((0,0,1600,y)).save('out/sheet.png')
print('sheet',1600,y)
