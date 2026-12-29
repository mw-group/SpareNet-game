"""Compose side-by-side PBR and diffuse contact proofs. No compositing on the props."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,json
from survey import rates,quant,read
from pathlib import Path
def density(n):
    measurements=[rates(x,u) for x,u,m in read(Path('out/'+n+'.glb'))]
    a,r=(np.hstack(v) for v in zip(*measurements))
    ix=np.argsort(r)
    return r[ix[np.searchsorted(a[ix].cumsum(),a.sum()/2)]]

groups,shadows,stats=json.load(open('tmp/board.json'))
W=1600
heights=[362,365,319,392,363,498,517,479,261,348,388,310]
H=165+sum(heights)+67+104+3*581+25
paper=(231,229,221);ink=(34,45,48);muted=(89,91,87);rule=(162,160,148);orange=(173,74,33)
sheet=Image.new('RGB',(W*2,H*2),paper);draw=ImageDraw.Draw(sheet)
def line(x,y,w,col=rule,b=1):
    draw.rectangle((2*x,2*y,(x+w)*2,(y+b)*2-1),col)
def text(x,y,str0,size,col=ink,weight=0,anchor='la'):
    font=ImageFont.load_default(size*2)
    draw.text((2*x,2*y),str0,font=font,fill=col,stroke_width=weight,anchor=anchor)
line(0,0,1600,ink,107)
line(39,27,9,(227,116,58),53)
text(68,27,'Canyon Research Station',44,paper,1)
text(1555,27,'YARD    /    EXTERIORS',22,paper,1,'ra')
text(1555,60,'12 ASSETS      /      9 TEXTURE SETS      /      4096 x 4096',16,(211,201,182),0,'ra')
for i,(x,label) in enumerate([(42,'01   /   FRONT QUARTER'),(594,'02   /   REAR QUARTER'),(1120,'03   /   BASE COLOUR ONLY')]):
    line(x,128,7,orange if i<2 else muted,15)
    text(x+17,126,label,16,ink,1)
bank={}
for name,n,w,h,views in groups:
    plate=Image.open('tmp/'+name+'.png').convert('RGBA')
    for i,(nm,az,el,fill) in enumerate(views):
        x,y=i%n*w,i//n*h
        im=plate.crop((x,y,x+w,y+h))
        if shadows[name] and el>0:
            foot,faces=shadows[name][i]
            mask=Image.new('L',(w,h),0);dr=ImageDraw.Draw(mask)
            for f in sorted(faces,key=lambda f:sum(foot[t][2] for t in f),reverse=True):
                z=sum(foot[t][2] for t in f)/3
                dr.polygon([tuple(foot[t][:2]) for t in f],round(141/(1+(z/98)**2)))
            bl=Image.blend(mask.filter(ImageFilter.GaussianBlur(6)),mask.filter(ImageFilter.GaussianBlur(20)),.65)
            a=np.array(bl,dtype='float32')
            a*=np.clip((h-np.arange(h))[:,None]/31,0,1)*np.clip(np.minimum(np.arange(w),w-np.arange(w))/29,0,1)
            under=Image.new('RGBA',(w,h),(48,36,26));under.putalpha(Image.fromarray(a.astype('uint8')))
            im=Image.alpha_composite(under,im)
        bank.setdefault(nm,[]).append(im)
y=165
for i,((nm,imgs),height) in enumerate(zip(bank.items(),heights,strict=True)):
    line(42,y,1515)
    text(42,y+16,'%02d'%(i+1),18,orange,1)
    text(82,y+11,nm,26,ink,1)
    text(1556,y+15,f'{density(nm):.1f} PX/CM    /    {stats[nm][0]:,} TRI',17,muted,0,'ra')
    line(1094,y+52,1,(200,196,183),height-72)
    for j,im in enumerate([imgs[1],imgs[2],imgs[0]]):
        im=im.crop(im.getchannel('A').getbbox())
        rate=min(([531,518,446][j])*2/im.width,(height-66)*2/im.height)
        im=im.resize((round(im.width*rate),round(im.height*rate)),1)
        X=2*[300,827,1336][j]-im.width*.5
        Y=2*y+height+37-im.height*.5
        sheet.paste(im,(round(X),round(Y)),im)
    y+=height
line(42,y,1515)
text(42,y+21,'SOFT LIGHT     /     BASE COLOUR    +    TANGENT NORMAL    +    OCCLUSION    +    ROUGHNESS    +    METALLIC',15,muted)
text(1556,y+21,'VIEWS FIT EACH FRAME',15,muted,0,'ra')
y+=67
line(0,y,1600,ink,89)
line(39,y+25,9,(227,116,58),39)
text(68,y+19,'Surface studies',37,paper,1)
text(1555,y+32,'1 METRE    /    PERSPECTIVE    /    ALL MAPS',19,paper,1,'ra')
y+=104
for i,(nm,detail) in enumerate([
    ('van-police','Armour and wheel arch'),('truck-robbers','Load straps and drop side'),
    ('car-wreck','Flaking enamel'),('booth','Wired glass and ledge'),
    ('rock-a','Cleaved sandstone'),('rock-b','Weathered strata')]):
    x=42+i%2*773
    v=y+(i//2)*581
    text(x,v+14,nm,23,ink,1)
    text(x+741,v+20,detail,16,muted,0,'ra')
    thumb=Image.open('tmp/close-'+nm+'.png').convert('RGB')
    sheet.paste(thumb.resize((1482,988),1),(x*2,(v+56)*2))
    line(x,v+553,741,rule)
sheet=sheet.resize((W,H),1);sheet.save('out/sheet.png')
sheet.thumbnail((936,3600));sheet.save('tmp/sheet.png')
