"""Contact sheet from transparent, unlit Blender renders. Run by make.py."""
from PIL import Image,ImageFont,ImageDraw,ImageFilter
import numpy as np,os,json
W=1600;H=2490
paper=(215,210,201);ink=(38,36,34);slate=(60,57,55);chalk=(240,236,228)
page=Image.new('RGB',(W,H),paper);draw=ImageDraw.Draw(page)
def band(y,h,col,x=0,w=1600):
    draw.rectangle((x,y,x+w-1,y+h-1),fill=col)
def label(x,y,txt,sz=13,c=ink,gap=2,align='center'):
    f=ImageFont.load_default(size=sz*3)
    total=int(sum(f.getlength(l) for l in txt)+3*gap*len(txt)+6)
    tile=Image.new('RGBA',(total,sz*6))
    d=ImageDraw.Draw(tile);a=2
    for l in txt:
        d.text((round(a),sz*3),l,fill=c,font=f,anchor='lm')
        a+=f.getlength(l)+3*gap
    tile=tile.crop(tile.getbbox());tw=round(tile.width/3);th=round(tile.height/3)
    tile=tile.resize((tw,th),Image.Resampling.LANCZOS)
    page.paste(tile,(round(x-{'center':.5,'left':0,'right':1}[align]*tw),round(y-th*.5)),tile)
def shadow(x,y,w,h=10):
    layer=Image.new('RGBA',(w+80,88))
    d=ImageDraw.Draw(layer)
    d.ellipse((38,43-h/2,w+42,43+h/2),fill=(26,22,16,63))
    layer=layer.filter(ImageFilter.GaussianBlur(radius=h*.71))
    page.paste(layer,(int(x-w/2-40),int(y-44)),layer)
def model(name,x,y,w,h,base=None,ao=True,scale=1):
    im=Image.open('tmp/'+name+'.png').convert('RGBA')
    box=im.getchannel('A').getbbox()
    if 0 in box or im.width in box:print('check framing',name,box)
    im=im.crop(box)
    fac=(.492 if name.startswith("walk") else min(w/im.width,h/im.height))*scale
    im=im.resize((round(im.width*fac),round(im.height*fac)),Image.Resampling.LANCZOS)
    if base is None:base=round(y+im.height/2)
    if ao:shadow(x,base-1,int(im.width*.81),max(5,im.width*.027))
    if ao and os.path.exists('tmp/'+name+'.json'):
        with open('tmp/'+name+'.json') as fp:contacts=json.load(fp)
        layer=Image.new('RGBA',(im.width+40,im.height+40));d=ImageDraw.Draw(layer)
        for a,b in contacts:
            u=(a-box[0])*fac+20;v=(b-box[1])*fac+20
            r=im.width*.019
            d.ellipse((u-r,v-r*.18,u+r,v+1+r*.28),fill=(31,28,25,116))
        layer=layer.filter(ImageFilter.GaussianBlur(radius=max(1.1,im.width*.007)))
        page.paste(layer,(round(x-im.width/2)-20,int(base-im.height)-20),layer)
    page.paste(im,(round(x-im.width/2),int(base-im.height)),im)
    return im.height
def man(x,y,height,col):
    # 7.7 heads at 1.8 m
    knots=[(0,0),(4,1),(5,4),(5,9),(4,12),(3,14),(5,15),(12,18),(14,22),(15,31),(17,39),(18,47),(17,50),(15,49),(14,45),(14,42),(11,33),(9,27),(8,38),(10,45),(10,53),(9,62),(9,68),(10,74),(9,85),(10,94),(13,97),(13,99),(6,99),(5,94),(4,81),(4,74),(3,69),(2,63),(0,53)]
    pts=knots+[(-a,b) for a,b in knots[-2::-1]]
    layer=Image.new('RGBA',(200,440));d=ImageDraw.Draw(layer)
    d.line([(100+4*a,20+4*b) for a,b in pts],fill=col,width=7,joint='curve')
    layer=layer.resize((round(height*.5),round(height*1.1)),Image.Resampling.LANCZOS)
    page.paste(layer,(round(x-layer.width/2),round(y-height*1.05)),layer)
band(0,70,ink)
label(30,35,'THE HOUSEHOLD',31,chalk,3,'left')
label(828,35,'THE DROPFIELDS    /    FIRST SHAPE',14,paper,2)
label(1569,35,'6 948 TRIANGLES    /    1 024 PX',13,paper,1.6,'right')
for i,(x,k,cap,w) in enumerate([(200,0,'FRONT',363),(567,1,'PROFILE',322),(936,2,'BACK',354),(1350,3,'THREE QUARTERS',457)]):
    model('stand'+str(k),x,0,w,362,base=453)
    label(x,479,cap)
# Value test
for i,(col,manink,caption) in enumerate([((10,10,10),(164,164,164),'BLACK'),((128,127,126),(194,194,194),'MIDDLE GREY'),((242,239,232),(118,118,118),'PAPER')]):
    x=round((i+.5)*W/3)
    band(505,290,col,round(i*W/3),534)
    h=model('stand0',x-25,0,238,235,base=758)
    man(x+135,758,h*1.8/6.466,manink)
    label(x,775,caption+'    /    1.80 M',12,chalk if i<2 else slate,1.8)
# Player view and removal studies
band(795,655,(170,165,157))
band(795,655,(195,190,182),0,665)
model('idle18',332,1104,635,573)
label(332,1421,'FROM THE PLAIN    /    EYE HEIGHT 1.80 M',13,slate,1.8)
for i,(name,text) in enumerate([('idle59','REVERSE'),('one0','F1 CUT'),('three0','F1 + F2 + M1 CUT'),('count124','WAITING FOR SEVEN'),('stamp0','STAMP'),('rear0','REAR UP')]):
    x=822+(i%3)*311;y=795+i//3*322
    model(name,x,y+152,292,255,base=y+279)
    label(x,y+305,text,12,slate,1.65)
band(1450,39,ink)
label(25,1469,'GIVING WAY',14,chalk,2,'left')
label(1575,1469,'20 DEGREES    /    SILL TO GROUND',12,paper,1.8,'right')
for i,(name,txt) in enumerate([('front0','FORWARD'),('left0','LEFT'),('right0','RIGHT'),('down0','SILL DOWN')]):
    x=200+i*400
    model(name,x,0,365,277,base=1783)
    label(x,1808,txt)
band(1831,410,(157,152,145))
for x,w,n,title in [(272,511,'reach0','THE FOUR HANDS'),(795,476,'inside0','UNDER THE ROOF'),(1322,510,'fallen0','THE LAST ROOM')]:
    model(n,x,2017,w,343,ao=n!='fallen0')
    label(x,2213,title,13,ink,2)
band(2241,38,ink)
label(25,2260,'WALK    /    1.90 M/S',14,chalk,1.9,'left')
label(1575,2260,'48 FRAMES    /    30 FPS',13,paper,1.9,'right')
for i,t in enumerate([0,5,10,14,19,24,29,34,38,43]):
    x=80+160*i
    model('walk'+str(t),x,0,151,158,base=2454)
    label(x,2471,'%02d'%t,12,slate,1.6)
grain=np.random.default_rng(47).normal(0,1.5,(H,W,1))
arr=np.clip(np.asarray(page)+grain,0,255).round().astype('uint8')
Image.fromarray(arr).save('out/sheet.png')
