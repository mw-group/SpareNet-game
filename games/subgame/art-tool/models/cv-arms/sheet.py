from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
import numpy as np
import math
rng=np.random.default_rng(92)
W=1600;H=4016
ink=(28,34,36);orange=(215,137,63);paper=(217,214,204);dim=(87,91,90)
sheet=Image.new('RGB',(W,H),ink)
dr=ImageDraw.Draw(sheet)
def panel(x,y,w,h,col):dr.rectangle((x,y,x+w-1,y+h-1),col)
def label(s,x,y,size=20,col=ink,anchor='lt',bold=0):
    f=ImageFont.load_default(size=size)
    dr.text((x,y),s,font=f,fill=col,anchor=anchor,stroke_width=bold,stroke_fill=col)
def tracking(s,x,y,size,col,gap=3):
    f=ImageFont.load_default(size=size)
    for c in s:
        dr.text((x,y),c,font=f,anchor='lt',fill=col)
        x+=dr.textlength(c,font=f)+gap
def photo(name,x,y,w,h):
    im=Image.open('tmp/'+name+'.png').convert('RGBA')
    im=im.crop(im.getbbox())
    im=ImageOps.contain(im,(w,h),Image.Resampling.LANCZOS)
    sheet.paste(im,(round(x+(w-im.width)/2),round(y+(h-im.height)/2)),im)
def mark(x,y,c):
    panel(x-6,y,13,1,c);panel(x,y-6,1,13,c)
# Ivory technical plates
panel(0,145,W,1868,paper)
panel(40,31,6,82,orange)
label('CANYON STATION',68,34,62,paper,bold=1)
tracking('EQUIPMENT   /   CARBINE AND CREW',72,101,15,orange,3)
label('FIELD STUDIES     01',1553,42,25,paper,'rt')
label('4 MODELS     /     2 ATLASES     /     UNLIT',1553,89,17,(172,178,171),'rt')
y=145
for i,(name,tri,info,height) in enumerate([('vm-rifle-carbine','3,608','FIRST PERSON',374),('w-rifle-carbine','712','WORLD',374),('arms-police','5,052','NAVY RIPSTOP   /   LEATHER',560),('arms-robber','4,720','ROLLED CANVAS   /   TAPE',560)]):
    panel(0,y,1600,height,(224,221,211) if i%2==0 else (213,211,202))
    panel(42,y+22,38,26,ink)
    label('0'+str(i+1),61,y+27,16,paper,'mt')
    label(name,96,y+19,30,ink,bold=1)
    label(info+'      /      '+tri+' TRIANGLES',1553,y+28,16,dim,'rt')
    panel(44,y+64,1512,1,(165,164,157))
    for x in [45,800,1555]:mark(x,y+64,dim)
    if i<2:
        photo('plate%d0'%i,49,y+79,718,272)
        photo('plate%d1'%i,831,y+79,718,272)
    else:
        for k in range(2):
            photo('sleeve%d0%d'%(i-2,k),43+k*776,y+89,735,215)
            photo('sleeve%d1%d'%(i-2,k),43+k*776,y+322,735,216)
    y+=height
# restrained blurred canyon station colour study for the camera plates
def backdrop():
    w,h=752,423
    yy,xx=np.mgrid[:h,:w].astype('f')
    v=yy/h
    a=np.array([191,199,191])*(1-v[:,:,None])+np.array([251,209,157])*v[:,:,None]
    rock=np.array([171,123,92])
    edge=76+np.sin(xx*.03)*9+np.sin(xx*.10)*3+46*(xx>103)-11*(xx>300)+19*np.sin(.019*xx)
    r=(rock[None,None,:]+(13*np.cos(.041*xx)+9*np.sin(.094*xx)+29*np.sin(.015*xx)+21*np.cos(.018*yy+.7*np.sin(xx*.024)))[:,:,None]*np.array([.77,.68,.54]))
    a=np.where((yy>edge)[:,:,None],r,a)
    im=Image.fromarray(np.clip(a,0,255).astype('uint8'))
    d=ImageDraw.Draw(im)
    d.polygon([(0,229),(255,202),(680,230),(752,423),(0,423)],(157,144,125))
    d.polygon([(0,334),(363,294),(720,321),(752,423),(0,423)],(112,113,109))
    d.polygon([(0,0),(163,0),(166,240),(0,305)],(98,103,104))
    d.polygon([(75,0),(191,0),(195,235),(80,272)],(142,142,132))
    d.polygon([(80,0),(190,0),(191,55),(80,228)],(196,176,148))
    d.polygon([(360,125),(752,29),(752,324),(360,245)],(133,132,121))
    d.polygon([(424,146),(740,93),(752,317),(424,260)],(79,90,94))
    d.polygon([(395,120),(752,37),(752,125),(395,164)],(118,118,110))
    d.polygon([(376,91),(752,-22),(752,53),(376,134)],(210,186,150))
    d.polygon([(402,126),(436,121),(438,262),(403,259)],(160,155,136))
    d.polygon([(515,121),(570,115),(575,291),(516,281)],(142,136,120))
    for k in range(3):d.rectangle((599+42*k,162,628+42*k,172),(172,183,158))
    d.polygon([(5,0),(42,0),(42,264),(5,279)],(55,62,68))
    d.polygon([(376,119),(752,38),(752,64),(376,141)],(158,131,98))
    d.rectangle((595,159,714,170),(210,225,192))
    for z in (198,215,240):d.rectangle((455,z,515,z+4),(59,68,72))
    d.polygon([(182,402),(452,247),(610,307),(428,423)],(178,152,119))
    im=im.filter(ImageFilter.GaussianBlur(10))
    b=np.array(im)*.81+np.array([148,146,132])*.19
    b+=rng.normal(0,1,(h,w,1))
    return Image.fromarray(np.clip(b,0,255).astype('uint8'))
label('PLAYER VIEW',43,2051,33,paper,bold=1)
label('POLICE      /      65° VERTICAL      /      16:9      /      30 FPS',1556,2060,17,paper,'rt')
bg=backdrop()
for i,(title,frame) in enumerate([('Idle',38),('Run',9),('Fire',2),('Aim',30),('Reload   /   Magazine out',18),('Reload   /   Seating',44),('Reload empty   /   Charging',67),('Look',24)]):
    x=40+i%2*768;y=2111+i//2*472
    sheet.paste(bg,(x,y))
    im=Image.open('tmp/view'+str(i)+'.png').resize(bg.size,Image.Resampling.LANCZOS)
    sheet.paste(im,(x,y),im)
    label('%02d'%(i+1),x,y+436,16,orange)
    label(title,x+35,y+434,20,paper)
    label('F  %02d'%frame,x+751,y+436,15,(155,161,159),'rt')
sheet.save('out/sheet.png')
sheet.resize((920,round(920*H/W)),Image.Resampling.LANCZOS).save('tmp/small.png')
