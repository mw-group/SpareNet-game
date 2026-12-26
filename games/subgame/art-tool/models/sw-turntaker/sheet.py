"""Review board, direct supersampled unlit rendering of exported surfaces."""
from look import *
from review import File
from strain import still
import math
from functools import lru_cache
@lru_cache(None)
def typeface(size,face):
    name={'serif':'Baskerville.ttc','sans':'GillSans.ttc','number':'DIN Alternate Bold.ttf'}[face]
    return ImageFont.truetype('/System/Library/Fonts/Supplemental/'+name,size)
def board(glb):
    page=Image.new('L',(1600,2982),183)
    pen=ImageDraw.Draw(page)
    def box(x,y,w,h,col):pen.rectangle((x,y,x+w-1,y+h-1),fill=col)
    def text(x,y,msg,size=16,col=224,face='sans',track=1.7,align='l'):
        font=typeface(size,face)
        length=sum(font.getlength(c) for c in msg)+track*(len(msg)-1)
        if align=='c':x-=length/2
        if align=='r':x-=length
        for c in msg:
            pen.text((round(x),y),c,fill=col,font=font,anchor='lm')
            x+=font.getlength(c)+track
    def line(y,head,detail):
        box(0,y,1600,42,35)
        text(27,y+22,head,17,232)
        text(1573,y+22,detail,15,194,'sans',1.65,'r')
    def panel(o,x,y,w,h,az=0,el=3,bg=184,aa=4,**kw):
        page.paste(shot(o,glb.atlas,w,h,az,el,bg=bg,aa=aa,**kw),(x,y))
    def human(x,y,h,col):
        # Standing comparison at 180 cm
        half=[(0,0),(.03,.006),(.051,.025),(.051,.071),(.031,.107),(.031,.127),
          (.112,.163),(.127,.199),(.143,.297),(.178,.436),(.192,.495),(.177,.535),
          (.151,.503),(.15,.458),(.11,.366),(.087,.277),(.076,.35),(.096,.477),
          (.086,.639),(.087,.744),(.074,.858),(.068,.956),(.102,.984),(.10,1),(.043,1),
          (.035,.98),(.039,.914),(.023,.787),(.024,.71),(0,.564)]
        xy=[(x+u*h,y-h+v*h) for u,v in half+ [(-u,v) for u,v in half[::-1]]]
        pen.line(xy,fill=col,width=max(1,round(h*.005)),joint='curve')
    hero=glb.shot('carries',0)
    box(0,0,1600,86,29)
    text(28,46,'THE TURN-TAKERS',45,235,'serif',2.8)
    text(1570,44,'LOWER PAN     /     2.20 M       ·       3,200 TRIANGLES',17,202,'sans',1.75,'r')
    for j,(az,title) in enumerate([(0,'FRONT'),(90,'PROFILE'),(180,'BACK'),(36,'THREE QUARTER')]):
        panel(hero,j*400,86,400,576,az,3,193,scale=236,center=(0,-.017,1.10))
        box(j*400,662,400,36,193)
        text(200+j*400,671,title,15,55,'sans',2,'c')
    line(698,'STREET DISTANCE','3 M    /    10 M         ·         STANDING FIGURE   1.80 M')
    for j,(bg,stroke) in enumerate([(0,142),(117,193),(232,128)]):
        x=[0,533,1066][j]
        w=[533,533,534][j]
        box(x,740,w,470,bg)
        for d in [3,10]:
            scale=455/d
            l,r=(0,300) if d==3 else (354,493)
            y=1152-round(1.10*scale*(1.063 if d==3 else 1))
            hh=2*(1155-y)+44
            panel(hero,x+l,y-hh//2,r-l,hh,0,0,bg,5,scale=scale,dist=d,center=(0,0,1.10))
            human(x+(317 if d==3 else 494),1157,round(scale*1.8),stroke)
            text(x+(151 if d==3 else 424),1183,str(d)+' M',15,stroke,'sans',1.6,'c')
    line(1210,'THE EXCHANGE','A   /   B          ·          FACE AND SILHOUETTE')
    for j in range(2):
        o=glb.shot('carries2' if j else 'carries',0)
        panel(o,j*530,1252,530,433,-18 if j else 16,4,151,4,scale=511,center=(0,-.435,1.766 if j else 1.838))
    for j,ang in enumerate([0,180]):
        panel(hero,1060+270*j,1252,270,433,ang,2,211,4,sil=True,scale=168)
    line(1685,'RANGE OF MOTION','EXTENSION     /     KNEEL     /     LIFT     /     FALL     /     REST')
    models=build()
    for i,(az,el,title) in enumerate([(110,9,'SPIN'),(-29,6,'KNEEL'),(44,6,'LIFT'),(83,5,'FALL'),(19,65,'REST')]):
        panel(still(models,i),320*i,1727,320,319,az,el,178)
        box(320*i,2046,320,31,178)
        text(160+320*i,2055,title,14,55,'sans',2,'c')
    for r,(name,N) in enumerate(lengths.items()):
        y=2077+r*226
        box(0,y,1600,34,35)
        text(26,y+18,name,19,236,'sans',1.6)
        info=['A CARRIES B      /      3.0 S','B CARRIES A      /      3.0 S','2.1 M/S      /      1.4 S','1.6 M/S      /      1.8 S'][r]
        text(1572,y+18,info+'       ·       '+str(N)+' FRAMES     /     30 FPS',14,201,'sans',1.53,'r')
        for i in range(10):
            t=i*N/10
            panel(glb.shot(name,t),160*i,y+34,160,192,[32,-34,76,68][r],4,191,5,center=(0,-.017,1.172 if r==0 else 1.071),scale=[74,79,72,75][r])
    page.save('out/sheet.png')
if __name__=='__main__':
    from atlascheck import uvcheck
    g=File();g.test()
    overlap,margin=uvcheck(g)
    assert not overlap and margin>=8
    board(g)
    preview(g.shot,g.atlas)
