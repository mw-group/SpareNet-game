"""Typeset the unlit views directly from Blender's reimport of the binary."""
from PIL import Image,ImageDraw,ImageFont
import numpy as np
paper=(206,201,192);dark=(37,36,34);white=(244,241,235)
from filmdata import moments
def plates():
    w,h=1600,2970
    sheet=Image.new('RGB',(w,h),paper)
    d=ImageDraw.Draw(sheet)
    def band(y,bot,col,start=0,end=w):
        d.rectangle((start,y,end-1,bot-1),fill=col)
    def text(x,y,word,sz=16,col=dark,align='left',space=1.7):
        f=ImageFont.load_default(size=sz)
        width=sum(f.getlength(t)+space for t in word)-space
        x-=width*{'center':.5,'left':0,'right':1}[align]
        for t in word:
            d.text((x,y),t,font=f,fill=col,anchor='lm')
            x+=f.getlength(t)+space
    def paste(name,x0,x1,y0,y1,pad=10,mode='fit',maxw=None):
        im=Image.open('tmp/'+name+'.png').convert('RGBA')
        b=im.getbbox()
        if mode=='fit':
            im=im.crop(b)
            a=min((x1-x0-2*pad)/im.width,(y1-y0-2*pad)/im.height)
        elif mode=='portrait':a=(x1-x0)/im.width
        else:a=(y1-y0)/im.height
        new=im.resize((round(a*im.width),round(a*im.height)),Image.Resampling.LANCZOS)
        x=round((x1+x0-new.width)/2);y=round((y0+y1-new.height)/2)
        if mode=='portrait':y=y1-new.height
        sheet.paste(new,(x,y),new)
    band(0,66,dark)
    text(29,34,'THE  BOASTER',29,white,space=3)
    text(1571,34,'THE ONE WHO HAS BEEN EVERYWHERE',15,white,'right',2.7)
    for name,caption,x0,x1 in [('front','FRONT',5,352),('profile','PROFILE',352,835),('back','BACK',835,1162),('turn','THREE QUARTERS',1162,1595)]:
        paste(name,x0,x1,82,585,12)
        text((x0+x1)/2,608,caption,14,dark,'center')
    for x,c in enumerate([(5,5,5),(121,120,117),(235,232,226)]):
        band(636,1078,c,x*348,(x+1)*348)
        paste('meet',348*x,348*(x+1),646,1068,0,'player')
    band(636,1078,(159,155,149),1044,1600)
    paste('eyes',1044,1600,636,1078,0,'portrait')
    band(1078,1122,dark)
    text(28,1101,'PLAYER VIEW   /   2.5 M',14,white)
    text(1570,1101,'UNLIT    /    BASE COLOR',14,white,'right')
    for j,(name,frames) in enumerate(moments.items()):
        y=1122+j*265
        col=(196,191,182) if j%2 else (220,216,208)
        band(y,y+265,col)
        text(26,y+24,name.upper(),17)
        text(1574,y+24,['6.0 S     /     LOOP','4.0 S     /     LOOP','2.6 S     /     LEFT','1.2 S'][j],14,dark,'right')
        band(y+40,y+41,(154,149,143),25,1575)
        for i,t in enumerate(frames):
            x0=10+197.5*i
            paste(name+str(i),x0,x0+197.5,y+45,y+243,6,mode='motion')
            text(x0+97,y+246,f'{t:03}',12,(84,81,76),'center',1.25)
    band(2182,2230,dark)
    text(28,2207,'HEAD TURN    /    DETAIL',14,white)
    text(1570,2207,'TALK    /    FRAME 027',14,white,'right')
    for j,angle in enumerate([0,45,90,180]):
        band(2230,2622,(177,172,165),400*j,400*(j+1))
        paste('curl'+str(angle),400*j,400*(j+1),2230,2622,0,'portrait')
    band(2622,2666,dark)
    text(28,2644,'SAME ANGLES    /    2.5 M',14,white)
    text(1570,2644,'FRONT     /     45°     /     90°     /     180°',14,white,'right')
    band(2666,2970,paper)
    for j,angle in enumerate([0,45,90,180]):
        paste('dist'+str(angle),400*j,400*(j+1),2666,2970,0,'player')
    sheet.save('out/sheet.png')
if __name__=='__main__':plates()
