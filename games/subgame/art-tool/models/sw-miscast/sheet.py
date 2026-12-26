"""Proof sheet. Every view is unlit, sampled from the embedded texture in the GLB."""
from verify import *
from PIL import ImageDraw,ImageFont
from functools import lru_cache
W=1600
page=Image.new('L',(W,5800),206)
draw=ImageDraw.Draw(page)
@lru_cache(None)
def font(sz):return ImageFont.load_default(size=sz)
def text(x,y,t,sz=15,c=36,align='l',tracking=2):
    f=font(sz)
    advance=np.array([f.getlength(s)+tracking for s in t])
    x-=dict(l=0,r=1,c=.5)[align]*(advance.sum()-tracking)
    for i,s in enumerate(t):
        draw.text((round(x),y),s,font=f,fill=c,anchor='lm')
        x+=advance[i]
def rect(x,y,w,h,c):
    draw.rectangle([x,y,x+w-1,y+h-1],fill=c)
def strip(y,a,b,h=44,ink=32):
    rect(0,y,W,h,ink)
    text(27,y+h//2,a,17,237)
    text(1572,y+h//2,b,14,212,'r')
    return y+h
def image(x,y,w,h,P,deg=0,elev=4,bg=206,aa=3,center=None,ppm=None,silhouette=False):
    pic=flat(P,d[2],d[3],ink if silhouette else book.tex,(w,h),deg,elev,center,ppm,bg,aa)
    page.paste(Image.fromarray(pic),(int(x),int(y)))
def man(cx,base,ppm,bg):
    # 1.80 m study outline, to the same camera scale as the adjacent model.
    half=[(.0,1.80),(.066,1.78),(.085,1.72),(.074,1.624),(.054,1.579),(.058,1.54),(.192,1.491),(.217,1.432),(.238,1.22),(.282,.991),(.28,.873),(.244,.849),(.218,.932),(.218,.987),(.157,1.244),(.142,1.141),(.175,1.008),(.172,.867),(.147,.587),(.152,.32),(.137,.102),(.171,.044),(.164,.0),(.065,.0),(.079,.081),(.053,.33),(.068,.467),(.04,.638),(.00,.846)]
    line=half+[(-x,y) for x,y in half[-2::-1]]
    r=int(ppm*.33)+2;h=int(ppm*1.8)+5
    pic=Image.new('L',(r*8,h*4),bg)
    ImageDraw.Draw(pic).line([(int(4*(r+x*ppm)),int(4*(h-2-y*ppm))) for x,y in line],fill=160 if bg<60 else (61 if bg<180 else 127),width=5 if ppm<50 else 6,joint='curve')
    page.paste(pic.resize((2*r,h),Image.Resampling.LANCZOS),(int(cx-r),int(base-h+2)))
def intro(y):
    rect(0,y,W,79,24)
    text(26,y+40,'THE MISCAST',38,248,tracking=4)
    text(1570,y+41,'FOUNDRY    /    COLD LEAD      /      2 994 TRIANGLES',16,216,'r')
    return y+79
def turn(y):
    for i,(n,label,sub,sz,ppm,angles,el,widths,bg) in enumerate([
        ('towers','01    TALL','2.80 M',661,211,[0,90,180,-45],6,[423,295,440,442],190),
        ('crouches','00    LOW','1.00 M',315,194,[0,90,180,45],13,[393,363,398,446],211),
        ('spreads','02    LONG','1.50 M    /    SPAN 3.00 M',292,152,[0,90,180,-45],8,[485,205,485,425],183)]):
        rect(0,y,W,sz,bg)
        text(24,y+23,label,15,40)
        text(1574,y+23,sub,14,40,'r')
        x=0
        for j,(a,w) in enumerate(zip(angles,widths)):
            P=book.points(n)
            pm=min(ppm,(sz-69)/np.ptp(P@eyes(a,el)[1]),(w-18)/np.ptp(P@eyes(a,el)[0]))
            image(x,y+36,w,sz-67,P,a,el,bg,3,ppm=pm)
            text(x+w//2,y+sz-18,['FRONT','SIDE','BACK','THREE QUARTERS'][j],13,51,'c')
            x+=w
        y+=sz
    y=strip(y,'SILHOUETTES','LOW     /     TALL     /     LONG',39)
    rect(0,y,W,234,233)
    for x,w,n,el in [(0,501,'crouches',4),(501,442,'towers',5),(943,657,'spreads',7)]:
        image(x,y,w,234,book.points(n),47 if n=='crouches' else 0,el,233,4,silhouette=True)
    return y+234
def details(y):
    y=strip(y,'CASTINGS','LEAD     /     UNLIT DETAILS',40)
    P=book.points('towers')
    rect(0,y,W,427,33)
    for x,w,a,e,pm,c,tag,bg in [
        (0,495,-14,11,484,(-.121,.05,2.544),'KETTLE',86),
        (497,413,8,3,378,(0,0,2.04),'CASEMENT',135),
        (912,320,-7,3,422,(-.722,-.064,1.26),'UMBRELLA',173),
        (1234,366,25,9,334,(0,.033,.506),'CHAIR',109)]:
        image(x,y,w,392,P,a,e,bg,4,center=v(*c),ppm=pm)
        text(x+w//2,y+410,tag,13,216,'c')
    return y+427
def values(y):
    y=strip(y,'DISTANCE    /    FRONT','TRAVELLER    1.80 M      /      UNLIT')
    h=801
    for j,bg in enumerate((0,128,239)):
        x=[0,533,1066][j]
        rect(x,y,534,h,bg)
        colour=212 if bg==0 else 38
        for u,t in [(198,'3 M'),(458,'10 M')]:text(x+u,y+23,t,15,colour,'c')
        for n,z,el in [('towers',344,3),('crouches',559,7),('spreads',770,4)]:
            P=book.points(n)
            for u,ppm in [(198,98),(458,29.4)]:
                p=P@eyes(0,el).T
                l,hgt=np.ptp(p[:,:2],axis=0)
                w=int(l*ppm)+6;h2=int(hgt*ppm)+6
                origin=x+u-(w+.66*ppm+7)/2
                image(origin,y+z-h2+3,w,h2,P,0,el,bg,4,ppm=ppm)
                man(origin+w+.35*ppm+4,y+z,ppm,bg)
    y=strip(y+h,'SIX METRES    /    REAR THREE QUARTERS','LOW     /     TALL     /     LONG     /     TRAVELLER')
    for j,bg in enumerate((0,128,239)):
        x=[0,533,1066][j]
        rect(x,y,534,194,bg)
        for u,n in [(82,'crouches'),(218,'towers'),(364,'spreads')]:
            P=book.points(n)
            p=P@eyes(157,6).T
            w,h2=np.ceil(np.ptp(p[:,:2],axis=0)*49).astype(int)+6
            image(x+u-w//2,y+173-h2,w,h2,P,157,6,bg,5,ppm=49)
        man(x+480,y+170,49,bg)
    return y+194
def hard(y):
    y=strip(y,'RANGE OF MOTION','SKIN TESTS')
    rect(0,y,W,391,172)
    for x,w,n,a,e,tag in [(0,379,'apart',0,84,'APART    /    R 0.90 M'),(379,433,'belly',-80,59,'PRONE    /    3.30 M'),(812,289,'raised',42,6,'TUCK'),(1101,499,'reach',64,12,'REACH    /    4.30 M')]:
        P=skin(d,stress(n,d))
        image(x,y+5,w,345,P,a,e,172,3)
        text(x+w//2,y+363,tag,14,37,'c')
    return y+391
def film(y):
    y=strip(y,'MOTION    /    30 FPS','TEN SAMPLES PER ACTION')
    for j,(n,N) in enumerate(DUR.items()):
        lp=j<6
        bg=210 if j%2==0 else 192
        h=[121,129,220,220,105,116,189,177,107][j]
        a=[28,63,-14,60,8,41,30,22,20][j]
        el=[16,13,5,8,6,8,9,8,12][j]
        step=160
        rect(0,y,W,h+40,bg)
        mark=['LOW','LOW','TALL','TALL','LONG','LONG','LOW   /   TALL','TALL   /   LONG','LONG   /   LOW'][j]
        text(21,y+19,n.upper()+'     /     '+mark,14,38)
        speed=('      /      %.1f M/S'%SPEED[n]) if n in SPEED else ''
        text(1578,y+19,('%d FRAMES    /    %.1f S    /    '%(N,N/30))+('LOOP' if lp else 'ONCE')+speed,13,61,'r')
        poses=[book.points(n,t) for t in np.linspace(0,N,10,endpoint=not lp)]
        Q=eyes(a,el)
        lo,hi=[fn(np.vstack(poses)@Q.T,axis=0) for fn in (np.min,np.max)]
        center=Q.T@((lo+hi)/2)
        ppm=min(151/(hi[0]-lo[0]),(h-8)/(hi[1]-lo[1]))
        for i,P in enumerate(poses):
            image(i*step,y+35,step,h,P,a,el,bg,4,center,ppm)
        y+=h+40
    return y
if __name__=='__main__':
    book=Glb();book.check()
    d=book.data;ink=np.full_like(book.tex,12)
    y=film(hard(values(details(turn(intro(0))))))
    y=strip(y,'SW    /    MISCAST','ONE ATLAS     /     1 024  x  1 024     /     JPEG')
    page=page.crop((0,0,W,y))
    print('sheet',page.size)
    page.save('out/sheet.png')
    page.resize((800,y//2),Image.Resampling.LANCZOS).save('tmp/small.png')
