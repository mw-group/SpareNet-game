"""Compose print proofs from the flat Blender passes. Requires the host's Pillow."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from ledger import duration,hits,warn
import math,json,os
from functools import lru_cache
paper=(235,230,217);cream=(245,241,230);ink=(35,33,32);muted=(95,86,75);gold=(230,171,79)
oxide=(147,63,37);edge=(192,182,163);line=(201,192,176)
@lru_cache(None)
def font(sz):return ImageFont.load_default(size=sz*3)
def text(dst,x,y,s,size,color=ink,gap=0,align='l',heavy=False):
    f=font(size);w=round(sum(f.getlength(c) for c in s)+3*gap*len(s))+20
    tmp=Image.new('RGBA',(max(10,w),6*size))
    d=ImageDraw.Draw(tmp);u=6
    for c in s:
        d.text((round(u),3*size),c,font=f,fill=color,anchor='lm',stroke_width=1 if heavy else 0)
        u+=f.getlength(c)+3*gap
    tmp=tmp.crop(tmp.getbbox())
    tmp=tmp.resize((max(1,round(tmp.width/3)),max(1,round(tmp.height/3))),Image.Resampling.LANCZOS)
    dst.paste(tmp,(round(x-{'l':0,'r':1,'c':.5}[align]*tmp.width),round(y-tmp.height*.5)),tmp)
def tile(source,i,j=0,n=5):
    sz=source.width//n
    return source.crop((i*sz,j*sz,(i+1)*sz,(j+1)*sz))
def cast(im,x,y,w,h):
    w,h=int(w),int(h)
    patch=Image.new('RGBA',(w+80,h+76))
    ImageDraw.Draw(patch).ellipse((40,38,w+40,h+38),fill=(43,30,18,64))
    patch=patch.filter(ImageFilter.GaussianBlur(.59*h))
    im.paste(patch,(int(x-patch.width*.5),int(y-patch.height*.5)),patch)
def fit(im,src,x,base,w,h,shadow=True,black=False):
    src=src.crop(src.getchannel('A').getbbox())
    src.thumbnail((w,h),Image.Resampling.LANCZOS)
    if shadow:cast(im,x,base-1,src.width*.91,max(4,src.width*.046))
    pt=(int(x-src.width*.5),int(base-src.height))
    if black:im.paste((8,8,8),(*pt,pt[0]+src.width,pt[1]+src.height),src)
    else:im.paste(src,pt,src)
def hero(dst,x,bottom,height):
    # Projected 1.80 m observer. Two and a half metres in front of the sill.
    bitmap=Image.new('RGBA',(350,500));d=ImageDraw.Draw(bitmap)
    dark=(58,40,28,250);trim=(235,178,89)
    for a in [-1,1]:
        d.line([(174+21*a,238),(174+27*a,338),(174+38*a,443),(174+56*a,446)],fill=dark,width=30,joint='curve')
        d.line([(174+42*a,104),(174+66*a,169),(174+74*a,245)],fill=dark,width=23,joint='curve')
    d.ellipse((143,11,205,86),fill=dark)
    d.polygon([(174,69),(230,97),(212,175),(231,266),(112,266),(136,175),(118,97)],fill=dark)
    d.line([(147,88),(201,88),(235,119)],fill=trim,width=15)
    d.line([(136,193),(214,193)],fill=trim,width=6)
    height=round(height)
    bitmap=bitmap.resize((round(height*350/450),round(height*500/450)),Image.Resampling.LANCZOS)
    cast(dst,x,bottom,height*.52,4)
    dst.paste(bitmap,(round(x-bitmap.width/2),round(bottom-height*1.02)),bitmap)
def film(name,src,data):
    sheet=Image.new('RGB',(4320,1168),paper)
    sheet.paste(ink,(0,0,4320,60))
    text(sheet,24,30,'HOUSEHOLD    /    '+name,26,cream,1.5,heavy=True)
    text(sheet,4294,30,'FRONT     /     PROFILE     /     OVER THE PLAYER       +       30 FPS',19,gold,1.7,'r')
    for j in range(3):
        y=60+360*j
        if j==1:sheet.paste((222,216,202),(0,y,4320,y+360))
        for i in range(12):
            pic=tile(src,i,j,12);x=i*360
            bbox=pic.getchannel('A').getbbox()
            if j<2 and bbox:cast(sheet,x+(bbox[0]+bbox[2])/2,bbox[3]+y-1,(bbox[2]-bbox[0])*.81,9)
            sheet.paste(pic,(x,y),pic)
            if j==2:
                lo,hi=data[j][2]
                hero(sheet,x+(.5+lo[0])*360,y+(.5-lo[2])*360,(hi[2]-lo[2])*360)
                text(sheet,x+180,1150,f'{duration[name]*i/330:.2f} s',15,muted,1,'c')
    sheet.save('tmp/film-'+name+'.jpg',quality=95,subsampling=0)

W=1600;rh=182;start=1208;tail=start+rh*len(duration);H=tail+393
page=Image.new('RGB',(W,H),paper);d=ImageDraw.Draw(page)
def band(y,h,c,x=0,w=W):d.rectangle((x,y,x+w-1,y+h-1),fill=c)
def label(x,y,s,sz=14,c=ink,g=1.3,a='l',bold=False):text(page,x,y,s,sz,c,g,a,bold)
def section(y,title,r):
    band(y,41,ink);band(y,41,gold,0,8)
    label(27,y+20,title,16,cream,2,'l',True);label(1574,y+20,r,13,gold,1.3,'r')
def load(n):return Image.open('tmp/'+n+'.png').convert('RGBA')
gates=json.load(open('tmp/gates.json'))
turn=load('turn');black=load('warnings');impact=load('impacts')
band(0,106,ink);band(102,4,gold)
label(31,45,'The Household',48,cream,.3,'l',True)
label(33,84,'FIRST SHAPE     /     MOTION STUDIES',13,gold,2.2)
label(1570,40,'17  ACTIONS     /     30  FPS',21,cream,1.6,'r')
label(1570,77,'6.00 M WIDE     +     35 JOINTS     +     6,948 TRIANGLES',13,gold,1.25,'r')
band(106,377,cream)
for i,(x,w,caption) in enumerate([(180,331,'FRONT'),(506,295,'PROFILE'),(837,326,'BACK'),(1193,370,'THREE QUARTERS')]):
    fit(page,tile(turn,i),x,438,w,310)
    label(x,463,caption,13,muted,2,'c')
band(106,377,(201,196,178),1403,197)
fit(page,tile(turn,4),1502,365,171,174)
label(1501,158,'GAME VIEW',13,ink,1.6,'c')
label(1501,411,'UNLIT',12,muted,1.6,'c')
section(483,'01   /   HELD WARNINGS','COMMON SCALE     +     SECONDS FROM START')
band(524,297,(217,209,190))
for i,(n,(a,b)) in enumerate(warn.items()):
    x=160+320*i
    if i:band(544,255,(197,187,165),i*320,1)
    src=tile(black,i,1)
    src=src.crop(src.getchannel('A').getbbox())
    f=281/440
    src=src.resize((round(f*src.width),round(f*src.height)),Image.Resampling.LANCZOS)
    fit(page,src,x,747,282,222,False,True)
    label(x,771,n,22,ink,.3,'c',True)
    label(x,797,f'{a/30:.2f}   -   {b/30:.2f} s',14,muted,1,'c')
band(821,346,cream)
for i,(n,(a,b)) in enumerate(hits.items()):
    x=160+320*i
    fit(page,tile(impact,i),x,1108,287,264)
    label(x,1140,f'HIT    {a/30:.2f}  -  {b/30:.2f} s',14,oxide,1.35,'c',True)
section(1167,'02   /   MOTION STRIPS','12 EVEN SAMPLES PER ACTION     +     AMBER HOLD     /     RED HIT')
view=[0,3,0,0,3,3,3,3,0,3,3,3,3,3,0,0,3]
detail=['count  /  idle','5.00 m forward','right stamp','left stamp','four hands','draw  /  pat  /  release','deck at 2.40 m','roof catch','left to right','sill down','thrust at 0.60 s','return to idle','F1  /  1.90 m per s','F1 + F2  /  1.90 m per s','F1  /  at rest','F1 + F2  /  at rest','roof  /  walls  /  boards']
for i,(name,end) in enumerate(duration.items()):
    y=start+rh*i
    src=load(name)
    film(name,src,gates[name])
    bg=cream if i%2==0 else paper
    band(y,rh,bg)
    band(y,1,line)
    label(27,y+22,f'{i+1:02d}',15,oxide,1.1,'l',True)
    label(73,y+21,name,23,ink,.24,'l',True)
    label(316,y+22,f'{end/30:.2f} s',16,muted,.9)
    label(438,y+22,detail[i].upper(),12,muted,1.28)
    if name.startswith('limp'):label(872,y+22,'LOOP',12,oxide,1.5)
    left=1020;right=1572
    band(y+21,2,edge,left,right-left)
    for j in range(12):
        x=round(left+(right-left)*j/11)
        band(y+17,10 if j in [0,11] else 7,muted,x,1)
    for events,c in [(warn,(213,147,53)),(hits,(168,59,36))]:
        if name in events:
            a,b=events[name];band(y+18,8,c,left+round(a/end*(right-left)),round((b-a)/end*(right-left)))
    for j in range(12):
        pic=tile(src,j,view[i],12)
        pic=pic.resize((130,130),Image.Resampling.LANCZOS)
        l,u,r,b=pic.getchannel('A').getbbox()
        x=20+j*130
        if name!='collapse' or j<5:cast(page,x+(l+r)/2,y+38+b-1,(r-l)*.79,4)
        page.paste(pic,(x,y+38),pic)
section(tail,'03   /   THE LAST ROOM','OPEN     +     COLLAPSE')
band(tail+41,352,(213,205,188))
for j,title in enumerate(['SILL DOWN','THE ROOF SLIPS','HINGES GIVE','THE FOUR WALLS','BOARDS AT 0.12 M']):
    x=160+320*j
    fit(page,tile(impact,j,1),x,tail+327,293,263,j==0)
    label(x,tail+358,title,13,ink,1.55,'c',True)
band(H-5,5,ink)
page.save('out/sheet.png',compress_level=6)
