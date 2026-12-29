from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,json
groups,shadows,stats=json.load(open('tmp/board.json'))
W=1600
heights=[465,439,406,371,495,310,350]
H=116+sum(heights)+24
paper=(225,221,212);ink=(38,46,50);muted=(94,91,85);rule=(156,149,136);orange=(164,69,29)
sheet=Image.new('RGB',(W*2,H*2),paper);draw=ImageDraw.Draw(sheet)
def line(x,y,w,col=rule,b=1):
    draw.rectangle((2*x,2*y,(x+w)*2,(y+b)*2-1),col)
def text(x,y,str0,size,col=ink,weight=0,anchor='la'):
    font=ImageFont.load_default(size*2)
    draw.text((2*x,2*y),str0,font=font,fill=col,stroke_width=weight,anchor=anchor)
line(44,30,9,orange,54)
text(73,32,'Canyon Research Station',47,ink,1)
text(1556,35,'YARD     /     EXTERIORS',20,ink,1,'ra')
text(1556,68,'12 MODELS      +      UNLIT      +      1024 x 1024',14,muted,0,'ra')
bank={}
for name,n,w,h,views in groups:
    plate=Image.open('tmp/'+name+'.png').convert('RGBA')
    for i,(nm,az,el,fill) in enumerate(views):
        x,y=i%n*w,i//n*h
        im=plate.crop((x,y,x+w,y+h))
        foot,faces=shadows[name][i]
        mask=Image.new('L',(w,h),0)
        if el>0 and nm!='scrub':
            dr=ImageDraw.Draw(mask)
            for f in sorted(faces,key=lambda f:sum(foot[t][2] for t in f),reverse=True):
                z=sum(foot[t][2] for t in f)/3
                dr.polygon([tuple(foot[t][:2]) for t in f],round(132/(1+(z/118)**2)))
            bl=Image.blend(mask.filter(ImageFilter.GaussianBlur(6)),mask.filter(ImageFilter.GaussianBlur(19)),.65)
            # feather the ambient footprint towards the tile perimeter
            a=np.array(bl,dtype='float32')
            a*=np.clip((h-np.arange(h))[:,None]/31,0,1)
            under=Image.new('RGBA',(w,h),(48,36,26));under.putalpha(Image.fromarray(a.astype('uint8')))
            im=Image.alpha_composite(under,im)
        bank.setdefault(nm,[]).append(im)
rows=[
    [('van-police',44,1512)],
    [('truck-robbers',44,1512)],
    [('car-wreck',44,1512)],
    [('gate',44,756),('fence',842,714)],
    [('booth',44,688),('lamp',778,289),('lamp-work',1111,445)],
    [('barrier-arm',44,880),('scrub',970,586)],
    [('rock-a',44,737),('rock-b',825,731)]]
y=116;i=0
for items,height in zip(rows,heights):
    for nm,left,width in items:
        i+=1
        line(left,y,width)
        text(left,y+16,'%02d'%i,18,orange,1)
        text(left+39,y+12,nm,25,ink,1)
        text(left+width,y+18,f'{stats[nm][0]:,} TRI',15,muted,0,'ra')
        for j,im in enumerate(bank[nm]):
            c=im.getchannel('A').getbbox()
            im=im.crop(c)
            rate=min((width-28)/im.width,(height-66)*2/im.height)
            if nm in ('gate','fence','barrier-arm','rock-a','rock-b','scrub'):rate*=.978
            im=im.resize((round(im.width*rate),round(im.height*rate)),1)
            X=2*left+width*(j+.5)-im.width*.5
            Y=2*y+height+39-im.height*.5
            sheet.paste(im,(round(X),round(Y)),im)
    y+=height
line(44,y,1512)
sheet=sheet.resize((W,H),1)
sheet.save('out/sheet.png')
sheet.thumbnail((980,2100));sheet.save('tmp/sheet.png')
