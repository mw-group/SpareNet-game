"""Use the published glTF time tracks and skin for inspection, no Blender process."""
from strips import *
from verify import report
paper=(229,226,219);ink=(32,39,41);quiet=(76,82,82);fire=(177,63,26);amber=(255,150,96)
page=Image.new('RGB',(1600,4600),paper)
pen=ImageDraw.Draw(page)
def rect(x,y,w,h,c):pen.rectangle((x,y,x+w-1,y+h-1),fill=c)
def label(x,y,txt,col=ink,size=16,space=1,anchor='l'):
    f=ImageFont.load_default(size=3*size)
    spans=[f.getlength(ch)+space*3 for ch in txt]
    W=round(sum(spans)/3)+4
    m=Image.new('L',(3*W,6*size),0)
    w=ImageDraw.Draw(m);a=4
    for ch,s in zip(txt,spans):
        w.text((a,size*3),ch,font=f,anchor='lm',fill=255);a+=s
    x=round(x-{'l':0,'r':1,'c':.5}[anchor]*W)
    page.paste(col,(x,y-size,x+W,y+size),m.resize((W,2*size),Image.Resampling.LANCZOS))
def shot(p,x,y,w,h,a,e,bg,**kw):
    im=view(p,a,e,(w,h),aa=4,bg=bg,**kw)
    page.paste(im,(x,y))
def section(y,left,right):
    rect(0,y,1600,41,ink);rect(0,y,8,41,amber)
    label(24,y+20,left,paper,16,2)
    label(1577,y+20,right,paper,14,1,'r')
def hero(x,bottom,h):
    pts=[(0,0),(.043,.01),(.053,.044),(.04,.114),(.109,.164),(.14,.26),(.137,.333),(.166,.458),(.14,.54),(.122,.502),(.09,.333),(.076,.366),(.095,.507),(.071,.764),(.05,.95),(.084,.985),(.075,1),(.025,1),(.016,.856),(.023,.689),(0,.531)]
    pts+=[(-a,b) for a,b in pts[::-1]]
    pen.line([(x+a*h,bottom-(1-b)*h) for a,b in pts],fill=quiet,width=1)
def contact():
    rect(0,0,1600,85,ink)
    label(24,41,'THE PAVING',paper,44,5)
    label(1576,42,'13   MOTIONS      /      30   FPS      /      UNLIT',amber,17,2,'r')
    for i,(ang,name) in enumerate([(0,'FRONT'),(90,'PROFILE'),(180,'BACK'),(-35,'THREE QUARTER')]):
        shot(idle,20+318*i,101,318,364,ang,6,paper,scale=.171,center=V(0,71,970))
        label(179+318*i,483,name,quiet,14,2,'c')
    rect(1309,113,1,367,(169,167,161))
    shot(idle,1328,197,159,194,0,22,paper,center=V(0,0,939),scale=.081)
    hero(1530,367,139)
    label(1451,413,'6 M   /   PLAYER VIEW',quiet,13,1,'c')
    label(1451,438,'1.80 M   FIGURE',quiet,12,1,'c')
    section(510,'SILHOUETTES','BEFORE IMPACT     /     COMMON SCALE')
    for i,(p,title,frame) in enumerate([(idle,'STOOPS','REST'),(game.pose('heave',0),'HEAVE','0.00 s'),
                                        (game.pose('slab',24),'SLAB','0.80 s'),(game.pose('edge',14),'EDGE','0.47 s')]):
        shot(p,400*i,560,400,346,0,22,paper,scale=.091,center=V(-350 if i==3 else 0,0,1758),black=True,road=0 if i==1 else -100)
        label(200+i*400,929,title+'    /    '+frame,ink,16,2,'c')
    section(956,'CONTACT','HEAVE     /     SLAB     /     EDGE')
    for i,(n,t,a,e) in enumerate([('heave',5.5,47,14),('slab',36,54,20),('edge',23.4,35,14)]):
        shot(game.pose(n,t),i*533,998,533,288,a,e,paper,road=0)
        label(266+i*533,1307,n.upper()+'    /    '+format(t/30,'.3f')+' s',fire,15,2,'c')
    y=1340
    section(y,'MOTION STRIPS','12   EVEN SAMPLES PER CLIP     /     ORANGE MARKS THE HIT WINDOW')
    y+=41
    layout={'tremble':(-6,13,76),'heave':(31,9,158),'pinned':(6,39,98),'slab':(32,18,226),
            'edge':(13,18,169),'shell':(50,17,162),'notice':(11,6,164),'hurt':(-16,14,144),
            'hurt-lies':(4,6,55),'open':(-28,9,149),'killed':(25,7,149),'rise':(29,8,162),'die':(28,20,161)}
    hit={'heave':(.12,.24),'slab':(1.2,1.34),'edge':(.75,.90)}
    for i,n in enumerate(duration):
        a,e,h=layout[n];bg=[(237,235,230),(220,218,212)][i%2]
        rect(0,y,1600,h+56,bg)
        label(22,y+20,'%02d'%(i+1),fire,15,1)
        label(65,y+20,n,ink,21,1)
        if n in hit:label(791,y+20,'HIT    %.2f  -  %.2f s'%hit[n],fire,14,1,'c')
        label(1578,y+20,'%02d f     /     %.2f s'%(duration[n],duration[n]/30),quiet,15,1,'r')
        page.paste(linefilm(n,a,e,130,h,aa=4,paper=bg),(20,y+37))
        y+=h+46
        rect(85,y,1431,1,(161,163,158))
        for j in range(12):rect(84+j*130,y-2,3,5,quiet)
        if n in hit:
            u,v=hit[n]
            rect(85+round(1430*30*u/duration[n]),y-2,round(1430*30*(v-u)/duration[n]),5,fire)
        y+=10
    rect(0,y,1600,8,ink)
    page.crop((0,0,1600,y+8)).save('out/sheet.png')
if __name__=='__main__':
    contact()
    sheets()
    from angle import camera
    camera()
    report(game)
