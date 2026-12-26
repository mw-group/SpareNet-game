"""Unlit proof plates. Pillow only typesets and resizes Blender renders."""
from PIL import Image,ImageDraw,ImageFont
from moves import clips
paper=(224,221,211);light=(239,236,226);ink=(32,40,40);dark=(55,61,60);red=(156,58,32)
dim=(82,84,79);line=(168,166,157);stone=(187,185,175);gold=(243,166,119)
w=1600
out=Image.new('RGB',(w,5200),paper)
d=ImageDraw.Draw(out)
def block(x,y,width,height,c):d.rectangle((x,y,x+width-1,y+height-1),fill=c)
def label(x,y,t,size=16,color=ink,gap=1,anchor='l'):
    f=ImageFont.load_default(size=size)
    width=sum(f.getlength(c)+gap for c in t)-gap
    x-=width*dict(l=0,m=.5,r=1)[anchor]
    for c in t:
        d.text((round(x),y),c,fill=color,font=f,anchor='lm')
        x+=f.getlength(c)+gap
def load(n):return Image.open('tmp/'+n+'.png').convert('RGBA')
def crop(im,i,j,n,m=1):
    u,v=im.width//n,im.height//m
    return im.crop((i*u,j*v,(i+1)*u,(j+1)*v))
def place(im,x,y,bw,bh,trim=True,blk=False,base=False):
    if trim:im=im.crop(im.getbbox())
    scale=min(bw/im.width,bh/im.height)
    im=im.resize((int(im.width*scale+.5),int(im.height*scale+.5)),Image.Resampling.LANCZOS)
    left=round(x-im.width*.5);top=round(y-im.height*(1 if base else .5))
    out.paste((0,0,0) if blk else im,(left,top,left+im.width,top+im.height),im)
def diamond(x,y,h,c):
    d.polygon([(x-h*.68,y),(x,y-h),(x+h*.68,y),(x,y+h)],fill=c)
block(0,0,w,102,ink)
diamond(53,51,27,gold);diamond(53,51,17,ink);diamond(53,51,7,gold)
label(98,50,'THE CATCHER',43,light,4)
label(1565,36,'MOTION STUDIES     /     11 ACTIONS',19,light,2,'r')
label(1565,69,'30 FPS     /     32 BONES     /     UNLIT',14,gold,2,'r')
turn=load('turn')
for i,(x,t) in enumerate([(218,'FRONT'),(532,'SIDE'),(849,'BACK'),(1220,'THREE QUARTERS')]):
    place(crop(turn,i,0,4),x,541,354,402,base=True)
    label(x,572,t,15,dim,2,'m')
block(1415,133,1,440,line)
place(load('far'),1507,280,147,109)
label(1507,373,'10 M',15,ink,2,'m')
label(1507,401,'IN GAME',12,dim,2,'m')
block(0,604,1600,370,light)
label(32,640,'HELD WARNINGS',19,red,2)
label(1568,640,'FRONT     /     HIGH CAMERA',14,dim,2,'r')
block(32,663,1536,1,line)
block(800,680,1,260,line)
warn=load('warnings')
for i,x in enumerate((403,1197)):
    place(crop(warn,i,0,2,3),x-168,800,377,204,blk=True)
    place(crop(warn,i,1,2,3),x+182,800,310,204,blk=True)
    label(x,938,('CATCH     /     0.40 - 0.78 S','SWEEP     /     0.30 - 0.62 S')[i],16,ink,2,'m')
y=974
block(0,y,1600,57,ink)
label(32,y+28,'MOTION STRIPS',19,light,2)
label(1568,y+28,'12 EVEN SAMPLES     /     SECONDS',14,light,2,'r')
y+=57
info={
 'notice':'PALMS FIRST','listen':'LOOP','catch':'STEP   3.60 M     /     HIT   1.00 - 1.22 S',
 'missed':'FROM CATCH   1.25 S','crush':'FROM CATCH   1.25 S     /     SQUEEZE   0.90 S',
 'sweep':'HIT   0.72 - 0.98 S','hurt':'GUARD','open':'ENDS ON BOTH KNEES',
 'killed':'FROM OPEN     /     THRUST   0.60 - 1.05 S','rise':'FROM KILLED','die':'ENDS ON BACK'}
rows=[2,3,3,3,2,3,2,0,3,1,3]
impact=load('impact')
for ix,(n,(fn,frames)) in enumerate(clips.items()):
    total=frames/30;ix2=ix+1
    im=load(n)
    bg=paper if not ix%2 else (213,210,201)
    block(0,y,w,217,bg)
    label(33,y+25,str(ix2).zfill(2),17,red,1)
    label(80,y+24,n,27,ink,.6)
    label(266,y+25,f'{total:.2f} S',15,dim,1)
    label(1568,y+25,info[n],14,red if n in ('catch','sweep') else dim,1.6,'r')
    block(32,y+46,1536,1,line)
    for j in range(12):
        u=96+j*128
        frame=crop(im,j,rows[ix],12,4)
        if n in ('catch','sweep'):
            place(frame,u,y+117,122,117)
        else:
            place(frame,u,y+116,128,128,False)
        t=j*total/11
        hit=(n=='catch' and 1<=t<=1.22 or n=='sweep' and .72<=t<=.98)
        if j: block(u-64,y+177,1,19,line)
        if hit:block(u-30,y+183,61,22,red)
        label(u,y+194,f'{t:.2f}',13,light if hit else dim,1,'m')
    y+=217
    if n in ('catch','sweep'):
        i=int(n=='sweep')
        block(0,y,1600,290,dark)
        label(32,y+25,'CLOSING ARC' if i==0 else 'SWEEP ARC',16,light,2)
        label(1568,y+25,'FROM ABOVE     /     FRAMES',13,gold,2,'r')
        for j,t in enumerate(([28,30,31,32,32.75,35.4],[21.6,24,25.125,26.25,29.4,34])[i]):
            x=160+256*j
            place(crop(impact,j,i,6,2),x,y+149,248,207,False)
            label(x,y+267,f'{t:g}',15,gold if (i==0 and j==4 or i==1 and j==2) else light,1,'m')
        y+=290
    else:block(0,y-1,1600,1,line)
block(0,y,1600,391,stone)
label(32,y+28,'KEY POSES',18,ink,2)
block(32,y+54,1536,1,(143,143,135))
focus=load('focus')
for i,text in enumerate(['LISTEN   /   34','MISSED   /   40','OPEN   /   66','DIE   /   84']):
    x=224+384*i
    place(crop(focus,i,0,4),x,y+202,353,253)
    label(x,y+359,text,14,ink,1.8,'m')
y+=391
block(0,y,1600,12,ink)
out=out.crop((0,0,1600,y+12))
out.save('out/sheet.png')
print('sheet',out.size)
out.resize((800,out.height//2),Image.Resampling.LANCZOS).save('tmp/layout.png')
