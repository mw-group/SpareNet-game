"""Proof sheet drawn with the unlit rasterizer supplied with the accepted robe.
All turnarounds, the modularity study and the motion frames read the written GLB."""
import sys
from core import *
sys.path.insert(0,'refs')
from studio import Studio,meshdata
from catalogue import place,text,paper,INK,DARK,WHITE
from PIL import Image, ImageDraw
def show(aa=3):
    s=Studio('out/sw-plate.glb')
    def load(T=None,swap=15,solo=None):
        trans=(stand(-2) if T is None else T).copy()
        trans[:,:3,3]*=.001
        s.scene=meshdata([(s.robe if (swap>>i)&1 else s.hero,i) for i in range(4) if solo==None or i==solo],trans)
    # Slightly parted arms. The same transforms are used on the hero, solo pieces and hybrids.
    def view(*a,**kw):return s.view(*a,aa=aa,**kw)
    gallery=Image.new('RGB',(1600,1664),paper(187))
    for mask in range(16):
        load(swap=mask)
        x,y=400*(mask%4),416*(mask//4)
        for j,a in enumerate([0,168]):
            im=s.view(200,392,a,4,1.94,aa=2)
            place(gallery,im,x+100+200*j,y)
        text(gallery,'   '.join('H B A L'.split()[i] if mask>>i&1 else '·' for i in range(4)),x+200,y+398,14)
    gallery.save('tmp/mixtures.png')
    page=Image.new('RGB',(1600,3474),paper(196))
    def band(y,y1,c,x=0,x1=1600):page.paste(c,(x,y,x1,y1))
    band(0,73,DARK)
    text(page,'TWENTY-FOUR POUNDS',42,37,31,WHITE,4,'left')
    text(page,'ROOF LEAD    /    SW   PLATE',1558,38,17,WHITE,3,'right')
    load()
    for j,(angle,name) in enumerate([(0,'FRONT'),(90,'PROFILE'),(180,'BACK'),(-34,'THREE QUARTER')]):
        x=200+400*j
        im=view(400,780,angle,3,1.927)
        place(page,im,x,79,True)
        text(page,name,x,873,15)
    # Match crown-to-sole height, with the original back plate cropped from the turnaround.
    art=Image.open('concept.png').convert('RGB')
    crop=art.crop((998,0,1518,1024)).resize((344,676),Image.Resampling.LANCZOS)
    col=tuple(int(n) for n in np.median(np.asarray(crop)[10:640,:10],axis=(0,1)))
    band(900,1640,col)
    page.paste(crop,(28,907))
    place(page,view(400,676,180,0,1.874),600,907,True)
    band(1584,1640,DARK)
    text(page,'CONCEPT',200,1612,15,WHITE)
    text(page,'MODEL',600,1612,15,WHITE)
    for x,y,shade,yaw,el,sp,cen in [(800,900,135,-14,2,.398,(0,1.612,.092)),(800,1242,158,161,14,.493,(0,1.325,-.092))]:
        band(y,y+342,paper(shade),x,1600)
        place(page,view(800,342,yaw,el,sp,cen),1200,y)
    text(page,'FOLDED HOOD    /    SHOULDER LAPS',1200,1612,15,WHITE)
    top=1640
    for j,(bg,fg,name) in enumerate([((6,6,6),WHITE,'INK'),(paper(126),WHITE,'GREY'),(paper(233),INK,'PAPER'),(paper(126),WHITE,'GREY'),(paper(233),INK,'PAPER')]):
        left=j*320
        band(top,top+365,bg,left,left+320)
        for k,mask in enumerate([0,15]):
            load(swap=mask)
            im=view(158,318,180,21,5*27/50,(0,.94,0),distance=5)
            if j>=3:
                ink=Image.new('RGBA',im.size,(5,5,5,0));ink.putalpha(im.getchannel('A'));im=ink
            place(page,im,left+79+159*k,top+1)
        text(page,'5 m   /   '+name+('    •    SILHOUETTE' if j>=3 else ''),left+160,top+334,13,fg,1.55)
    top+=365
    band(top,top+695,paper(178))
    poses=[('ready',18,-36,6),('run',15,62,10),('roll',8,61,11),('heavy',21,-52,4),
           ('climb',10,153,8),('great-heavy',25,15,6),('guard',23,-27,6),('pole-poke',13,117,12)]
    for j,(clip,frame,angle,elev) in enumerate(poses):
        load(pose(clip,frame))
        x=200+j%4*400;y=top+j//4*347
        im=view(390,302,angle,elev,margin=1.12)
        place(page,im,x,y+6)
        text(page,clip.upper().replace('-',' ')+'   /   '+str(frame).zfill(2),x,y+319,14)
    top+=695
    band(top,top+407,paper(215))
    for j,(name,angle,angle2) in enumerate(zip(['HEAD','BODY','ARMS','LEGS'],[16,156,-13,35],[-29,160,24,-19])):
        x=200+j*400
        load(swap=1<<j)
        place(page,view(390,366,angle,3,1.961),x,top+6,True)
        text(page,'HERO   +   '+name,x,top+380,15)
        load(solo=j)
        y=top+407
        band(y,page.height,paper(102),x-200,x+200)
        place(page,view(382,302,angle2,7,margin=1.119),x,y+10)
        text(page,'PLATE-'+name,x,y+332,15,WHITE)
    page.save('out/sheet.png')
    page.resize((960,2084),Image.Resampling.LANCZOS).save('tmp/page.png')
if __name__=='__main__':show(int(sys.argv[1]) if len(sys.argv)>1 else 3)
