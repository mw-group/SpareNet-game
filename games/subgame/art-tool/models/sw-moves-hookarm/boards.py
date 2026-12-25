from acting import *
from studio import Sheet
import bpy
paper=(184,181,172)
def shots(sh,n,view,base_y,width,height,sample):
    a,p=view
    for j,t in enumerate(np.linspace(0,dur[n],12)):
        f=sample(n,t)
        sh.place((j+.5)*width,base_y+height-9,height-20,a,p,f,fit=width-8)
def proofs(models,name,sample=pose):
    w=188
    for j,names in enumerate([['cast','reap','rake','rake2'],['hurt','notice','open'],['killed','rise','die']]):
        names=[n for n in names if n in book]
        if not names:continue
        h=217
        sh=Sheet(*models,w*12,h*3*len(names)+int(j==0)*375)
        sh.rect(-1,-1,sh.w+2,sh.h+2,paper,5)
        for i,n in enumerate(names):
            # Orthographic coverage, including a high over-shoulder sightline.
            for k,view in enumerate([(0,0),(-90,0),(-13,30)]):
                y=(i*3+k)*h
                sh.rect(0,y,sh.w,h-1,[(188,185,178),(167,166,162),(197,192,183)][k])
                shots(sh,n,view,y,w,h,sample)
        if not j:
            sh.material=sh.ink(4)
            for i,(n,(a,b,_,_)) in enumerate(windows.items()):
                sh.place((i+.5)*3*w,sh.h-24,326,0,0,sample(n,15*(a+b)),fit=w*3-30)
        sh.render(f'tmp/{name}{j}.png',2)
        for o in list(bpy.context.scene.objects):
            if o not in models[1]:bpy.data.objects.remove(o,do_unlink=True)

def plate(models,sample,quality=12):
    # Cover, four warning silhouettes, a true-scale view of the entire
    # cast and ten strips. Set a uniform reference scale within each row.
    w=1600;h=3916
    sh=Sheet(*models,w,h)
    charcoal=(32,42,44);ink=(39,48,49);cream=(236,230,215)
    copper=(223,151,100);muted=(169,190,185)
    sh.rect(-4,-4,w+8,h+8,charcoal,5)
    def text(x,y,string,size=17,c=cream,anchor='LEFT',sp=1.14):
        sh.label(x,y,string,size,c,anchor,sp)
    text(34,48,'THE  HOOK  ARM',47,cream,'LEFT',1.16)
    text(1562,39,'THE WEIGHING GATE     /     MOTION STUDY',20,copper,'RIGHT',1.22)
    text(1562,69,'10 ACTIONS      30 FPS      2.00 M',16,muted,'RIGHT')
    sh.rect(-1,98,1602,706,(195,194,184))
    f=sample('cast',0)
    def place(x,y,f,h,w,a,p=0):
        pts=np.vstack([f.deform(m) for m in models[0]])@(nod(p)@yaw(a)).T
        size=min(h,w*2000/np.ptp(pts[:,0]))
        sh.place(x,y,size,a,p,f,True)
    for x,a,tag in [(181,0,'FRONT'),(525,-90,'PROFILE'),(869,180,'BACK'),(1216,-36,'THREE QUARTER')]:
        place(x,744,f,601,312,a)
        text(x,774,tag,16,ink,'CENTER',1.28)
    sh.rect(1397,98,204,706,(106,122,122),3)
    text(1499,141,'UNLIT',18,cream,'CENTER',1.25)
    for y,d in [(485,3000),(711,10000)]:
        sh.place(1498,y,852000/d,0,0,f,True,distance=d)
        text(1499,y+30,f'{d//1000} M',16,cream,'CENTER')
    text(32,832,'HELD WARNINGS',21)
    text(1561,832,'FRONT     /     SILHOUETTE',16,muted,'RIGHT')
    sh.rect(-1,859,1602,403,(216,213,199))
    textured=sh.material
    sh.material=sh.ink(0)
    for j,(n,(a,b,_,_)) in enumerate(windows.items()):
        x=200+400*j
        pose=sample(n,15*(a+b))
        sh.place(x,1203,313,0,0,pose,fit=374)
        text(x,1233,n.upper()+'     /     %.2f - %.2f S'%(a,b),16,ink,'CENTER',1.12)
    sh.material=textured
    sh.rect(-1,1264,1602,302,(156,171,169))
    sh.place(810,1547,264,-90,0,sample('cast',35.4),fit=1450)
    text(40,1297,'CAST    /    FULL REACH',21,ink)
    text(40,1327,'7.40 M     AT     1.18 S',16,ink)
    text(32,1595,'ACTION STRIPS',21)
    text(1563,1595,'12 EVEN SAMPLES     /     SECONDS',16,muted,'RIGHT')
    views={'cast':(-23,10),'reap':(-29,8),'rake':(0,8),'rake2':(0,8),'hurt':(-11,4),
           'open':(14,10),'killed':(20,11),'rise':(17,10),'die':(-14,4),'notice':(60,6)}
    # Emphasise motion against the floor. Allow the widest poses to fit
    # the columns but never enlarge a crouch or a fall to standing height.
    for i,(n,end) in enumerate(dur.items()):
        y=1622+224*i
        col=[(199,196,185),(186,189,182)][i%2]
        sh.rect(0,y,1601,222,col)
        sh.rect(0,y,1601,38,(48,64,65),3)
        text(24,y+19,'%02d'%(i+1),18,copper)
        text(74,y+19,n,24,cream)
        if n in windows:
            a,b,c,d=windows[n]
            text(801,y+19,'HIT    %.2f - %.2f S'%(c,d),16,copper,'CENTER')
        text(1576,y+19,'%.2f S      /      %02d F'%(end/30,end),16,cream,'RIGHT')
        a,p=views[n]
        for j,t in enumerate(np.linspace(0,end,12)):
            x=30+(j+.5)*1540/12
            if j:sh.rect(x-1540/24,y+47,1,165,tuple(k-19 for k in col),3)
            f=sample(n,t)
            points=np.vstack([f.deform(m) for m in models[0]])@(nod(p)@yaw(a)).T
            scale=min(161/2000,158/np.ptp(points[:,2]),121/np.ptp(points[:,0]))
            sh.place(x,y+209+scale*points[:,2].min(),scale*2000,a,p,f,True)
    text(34,3888,'SW    /    WEIGHER',16,copper)
    text(1566,3888,'28 BONES      /      FIXED ROOT',16,muted,'RIGHT')
    sh.render('out/sheet.png',quality)
