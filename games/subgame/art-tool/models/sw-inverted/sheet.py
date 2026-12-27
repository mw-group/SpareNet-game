"""Base colour proof, read from the published skin. Run with python3 sheet.py."""
from verify import *
from functools import lru_cache
a=Actor()
m=model()
# No scene lights, ambient occlusion, shadow plane or tone mapping.
W=1600
H=3436
page=Image.new('L',(W,H),180)
draw=ImageDraw.Draw(page)
dark=29
paper=234
@lru_cache(None)
def font(name,size):
    return ImageFont.truetype('/System/Library/Fonts/Supplemental/'+name,size)
def label(x,y,words,value=dark,sz=14,align='center',spacing=2,face='Arial.ttf'):
    face=font(face,sz)
    advances=[face.getlength(letter)+spacing for letter in words]
    width=sum(advances)-spacing
    if align=='right':x-=width
    if align=='center':x-=width*.5
    for letter,inc in zip(words,advances):
        draw.text((round(x),y),letter,font=face,fill=value,anchor='lm');x+=inc
def bar(y,left,right,h=42):
    draw.rectangle((0,y,W,y+h-1),fill=dark)
    label(27,y+h//2,left,235,16,'left',2)
    label(W-27,y+h//2,right,202,13,'right',1.7)
def project(d,up):
    vert=unit(np.cross(d,np.cross(up,d)))
    return np.array([unit(np.cross(vert,d)),-vert,unit(d)]).T
def picture(rect,act='clings',t=0,d=-Z,up=-Y,bg=180,zoom=None,focus=None,shadow=False,post=False,ss=3):
    x,y,w,h=rect
    points=a.skin(act,t) if act in lengths else m.deformed(pose(act,t))[a.ids]
    f=a.f;uv=a.uv;tex=a.tex
    if shadow:tex=np.zeros_like(a.tex)
    if post:
        # dimensions of the contact guide are exactly 300 x 300 mm
        lev=[0,2.86] if act=='clasps' else [.07,1.94]
        bar=np.array([[u,v,z] for z in lev for u,v in [(-.15,-.15),(.15,-.15),(.15,.15),(-.15,.15)]])
        tri=[];ton=[]
        for i,k in enumerate([bg-34,bg-48,bg-22,bg-39]):
            j=(i+1)%4;tri.extend([(i,j,i+4),(i+4,j,j+4)]);ton.extend([k,k])
        f=np.vstack((f,np.array(tri)+len(points)));points=np.vstack((points,bar))
        pad=np.zeros((1030,1030),np.uint8)
        pad[:1024,:1024]=tex
        ts=[]
        for j,k in enumerate(ton):
            pad[1025:,j*6:j*6+5]=k
            ts.append([[(j*6+2)/1030,1027/1030]]*3)
        uv=np.vstack((uv*1024/1030,np.array(ts)))
        tex=pad
    centre=None if focus is None else np.array(focus)@project(d,up)
    tile=render(points,f,uv,tex,(w,h),d,up,zoom,centre,bg,ss)
    page.paste(tile,(x,y))
def traveller(x,y,scale,bg):
    # 1.80 m scale figure drawn with a single contour
    k=4
    path=[(0,1.8),(.047,1.794),(.075,1.767),(.085,1.716),(.081,1.666),(.068,1.637),(.05,1.616),(.053,1.567),(.089,1.544),(.18,1.515),(.208,1.475),(.222,1.42),(.234,1.297),(.25,1.248),(.265,1.219),(.282,1.113),(.293,1.031),(.317,.99),(.321,.947),(.307,.888),(.281,.892),(.269,.954),(.255,.948),(.247,1.005),(.213,1.112),(.19,1.208),(.156,1.326),(.136,1.223),(.125,1.154),(.151,1.044),(.163,.982),(.18,.879),(.177,.78),(.153,.575),(.16,.516),(.165,.404),(.143,.239),(.135,.091),(.178,.045),(.186,.013),(.174,0),(.086,0),(.075,.026),(.077,.084),(.067,.179),(.059,.321),(.045,.406),(.055,.534),(.022,.704),(.014,.826),(0,.856)]
    img=Image.new('L',(int(scale*.73*k),int(scale*1.87*k)),bg)
    pts=[(int(img.width/2+u*k*scale),int((1.835-v)*k*scale)) for u,v in path+ [(-u,v) for u,v in path[::-1]]]
    ImageDraw.Draw(img).line(pts,fill=(112 if bg>184 else 195 if bg>70 else 140),width=int(k*max(1,scale*.0097)),joint='curve')
    img=img.resize((round(img.width/k),round(img.height/k)),Image.Resampling.LANCZOS)
    page.paste(img,(x-img.width//2,y-img.height//2))
def board():
    draw.rectangle((0,0,W,87),fill=dark)
    label(31,45,'THE UPSIDE-DOWN',243,42,'left',1.7,'Baskerville.ttc')
    label(1568,35,'THE WHITE CITY     /     SW–INVERTED',225,15,'right',2)
    label(1568,60,'1.90 M     •     2 792 TRIANGLES     •     UNLIT',184,13,'right',1.54)
    # full-figure ceiling views
    y=88
    draw.rectangle((0,y,W,746),fill=177)
    for x,w,d,capt,act in [(0,430,Z,'FRONT','clings'),(430,223,X,'SIDE','clings'),(653,452,-Z,'BACK   /   FROM BELOW','clings'),(1105,495,-Z-.54*X-.44*Y,'THREE QUARTERS','turn')]:
        picture((x,y+8,w,600),act,0,d,-Y,177)
        label(x+w//2,715,capt,39,14,spacing=2.35)
    # close studies of cloth and grips
    y=747
    picture((0,y,545,325),'turn',0,pose('turn').r['head']@Y+.09*X-.08*Y,-Y,57,1150,pose('turn').pt('head',0,0,.094))
    picture((546,y,547,325),'clings',0,-Z,-Y,82,843,bind.pt('chest',0,-.07,.062))
    picture((1094,y,506,325),'clings',0,-Z,bind.r['handR'][:,0],166,965,bind.pt('handR',.129,0,.027))
    bar(1072,'DISTANCE    /    FRONT & BACK','1.80 M FIGURE AT CENTRE     •     TOP ROW  3 M     /     LOWER ROW  10 M')
    for i,(x,w,color) in enumerate([(0,533,4),(533,534,128),(1067,533,248)]):
        draw.rectangle((x,1114,x+w-1,1573),fill=color)
        for y,h,scale in [(1114,310,117),(1440,120,35.1)]:
            cx=x+w//2
            for dx,d in [(-150,Z),(150,-Z)]:
                picture((cx+dx-108,y,216,h),'clings',0,d,-Y,color,scale,ss=4)
            traveller(cx,y+h//2,scale,color)
        draw.line((x+24,1430,x+w-24,1430),fill=[39,152,219][i],width=1)
    bar(1574,'SILHOUETTE','CEILING     /     CRAWL     /     SIDE     /     POST     /     RELEASE')
    y=1616
    for i,(act,t,d,up) in enumerate([('clings',0,-Z,-Y),('crawls',11,-Z-.51*Y,-Y),('clings',32,-X-.28*Z,-Y),('clasps',29,-Y-.38*X,Z),('flag',0,-Y,Z)]):
        picture((i*320,y,320,351),act,t,d,up,224,shadow=True)
    bar(1967,'RANGE OF MOTION','SKIN TESTS     /     0.30 M SQUARE POST')
    y=2009
    draw.rectangle((0,y,W,2493),fill=161)
    for x,w,act,d,up,text in [(0,245,'hang',-Y+.13*X,Z,'SUSPEND'),(245,344,'turn',-Z-.24*Y,-Y,'TURN'),(589,244,'hug',-Y-.28*X,Z,'CLOSE'),(833,307,'clasps',X+.23*Y,Z,'CLASP'),(1140,460,'flag',-Y+.08*X,Z,'BREAK AWAY')]:
        picture((x,y+7,w,426),act,0,d,up,161,post=act in ['clasps','flag'])
        label(x+w//2,2467,text,36,14)
    for row,(act,capt,time,d,up,scale,focus,bg) in enumerate([
        ('clings','CLINGS    /    3.6 S','108 FRAMES',-Z-.28*Y,-Y,81,V(0,0,-.222),211),
        ('crawls','CRAWLS    /    1.0 S','30 FRAMES    /    2.2 M PER S',-Z-.22*Y,-Y,79,V(0,-.025,-.22),158),
        ('clasps','CLASPS    /    2.4 S','72 FRAMES    /    40 MM SLIDE',-X-.49*Y,Z,86,V(0,-.18,1.42),202)]):
        y=2494+row*314
        bar(y,capt,time+'     •     30 FPS')
        draw.rectangle((0,y+42,W,y+313),fill=bg)
        for i in range(10):
            t=round(lengths[act]*i/10)
            picture((i*160,y+44,160,232),act,t,d,up,bg,scale,focus,post=row==2,ss=4)
            label(i*160+80,y+291,'%03d'%t,67,12,spacing=1.63)
    page.save('out/sheet.png')
    page.resize((880,1890),Image.Resampling.LANCZOS).save('tmp/full.png')
if __name__=='__main__':board()
