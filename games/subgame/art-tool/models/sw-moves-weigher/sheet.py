"""Compose a print from only the saved GLB and the supplied unlit rasterizer."""
from proof import *
from functools import lru_cache
file=Asset('out/sw-moves-weigher.glb')
ink=(27,30,31);ghost=(91,91,85);red=(160,60,32);paper=(240,238,230)
w=1600;row=201;top=1327;H=top+row*13+54
sheet=Image.new('RGB',(w,H),paper)
draw=ImageDraw.Draw(sheet)
@lru_cache(None)
def font(sz,face):return ImageFont.truetype(face+'.ttc',sz)
def mark(x,y,s,sz=17,color=ink,face='Helvetica',anchor='lm',space=0):
    f=font(sz,face)
    if not space:draw.text((x,y),s,font=f,fill=color,anchor=anchor);return
    wid=sum(f.getlength(c) for c in s)+space*(len(s)-1)
    if anchor=='mm':x-=wid/2
    if anchor=='rm':x-=wid
    for c in s:
        draw.text((round(x),y),c,font=f,fill=color,anchor='lm')
        x+=f.getlength(c)+space
def box(x,y,ww,h,c):draw.rectangle((x,y,x+ww-1,y+h-1),fill=c)
def panel(q,x,y,width,height,bg=paper,cap=200,foot=12,sil=False,ss=3,pad=10):
    low=q.min(0);hi=q.max(0)
    s=min((width-2*pad)/(hi[0]-low[0]),(height-foot-pad)/(hi[2]-low[2]),cap)
    center=(hi+low)/2
    center[2]=low[2]+(.5*height-foot)/s
    # Split the background colour before reduction so the material stays neutral.
    a=ras(q,src.f,src.uv,img*0 if sil else img,0,0,width*ss,height*ss,s*ss,253,center,1)
    grey=np.asarray(a);pix=np.repeat(grey[:,:,None],3,axis=2)
    pix[grey==253]=bg
    sheet.paste(Image.fromarray(pix).resize((width,height),Image.Resampling.LANCZOS),(x,y))
def bar(y,left,right):
    box(0,y,w,43,ink)
    mark(32,y+22,left,16,paper,space=2)
    mark(1568,y+22,right,14,(220,216,204),anchor='rm',space=1.4)
def view(n,t,az=0,el=3,eye=None):return project(file.sample(n,t),az,el,eye)
def header():
    box(0,0,1600,99,ink)
    mark(34,53,'The Morning Weigher',61,paper,'Times')
    mark(1568,38,'MOTION STUDIES     /     01–13',17,paper,anchor='rm',space=2.1)
    mark(1568,68,'30 FPS     /     28 JOINTS     /     UNLIT',13,(209,207,193),anchor='rm',space=1.8)
    for x,ww,a,n in [(0,223,0,'FRONT'),(223,553,90,'PROFILE'),(776,222,180,'BACK'),(998,437,42,'THREE QUARTERS')]:
        panel(view('notice',0,a,3),x,105,ww,384,cap=134,foot=20,ss=3)
        mark(x+ww/2,503,n,14,ghost,anchor='mm',space=1.65)
    bg=(212,210,201)
    box(1445,127,130,370,bg)
    panel(view('notice',0,eye=(-.39,6,2.54)),1445,128,130,182,bg,cap=52,foot=14)
    mark(1510,317,'6 M',14,ink,anchor='mm',space=2)
    panel(view('notice',0,eye=(-.39,11,2.54)),1445,329,130,117,bg,cap=28,foot=8)
    mark(1510,464,'11 M',14,ink,anchor='mm',space=2)
    bar(532,'HELD WARNINGS','VIEW FROM BEHIND THE TRAVELLER     /     6 M')
    for j,((n,t),label) in enumerate(zip(warn,['standing','dip','tail','round','kick'])):
        x=j*320
        panel(view(n,t,eye=(-.39,6,2.54)),x,590,320,303,cap=104,sil=True,ss=3,pad=13)
        mark(x+160,913,label.upper(),16,red if j else ghost,anchor='mm',space=2)
    bar(947,'CONTACT','FRONT PAN     /     COUNTERWEIGHT     /     SWEEP     /     RIGHT SOLE')
    for i,(n,t,az,el,stamp) in enumerate([('dip',27,65,3,'0.90 S'),('tail',27,76,3,'0.90 S'),('round',27,54,26,'0.90 S'),('kick',20,75,1,'0.67 S')]):
        panel(view(n,t,az,el),i*400,995,400,263,cap=99,foot=11,ss=3,pad=17)
        mark(i*400+200,1280,n.upper()+'     /     '+stamp,16,ink,anchor='mm',space=1.8)
angles0=[(17,4),(32,4),(14,6),(38,18),(38,4),(41,4),(-16,17),(44,4),(-18,5),(16,5),(17,5),(16,5),(44,17)]
hits={'dip':(.9,1.02),'tail':(.9,1.02),'round':(.8,1.05),'kick':(.6,.7)}
def strips():
    for i,((n,d),(az,el)) in enumerate(zip(lengths.items(),angles0)):
        y=top+i*row;bg=paper if i%2==0 else (231,229,221)
        box(0,y,1600,row,bg);box(27,y,1546,1,(150,148,137))
        mark(30,y+23,'%02d'%(i+1),15,red,space=1.2)
        mark(78,y+23,n,28,ink,'Times')
        mark(1569,y+23,'%.2f S'%(d/30),16,ghost,anchor='rm',space=1.4)
        if n in hits:
            a,b=hits[n]
            mark(1435,y+23,'HIT   %.2f – %.2f S'%(a,b),14,red,anchor='rm',space=1.3)
        elif n in ('rise','killed'):
            mark(1435,y+23,'FROM   '+('KILLED' if n=='rise' else 'OPEN'),13,ghost,anchor='rm',space=1.4)
        seq=[]
        for j,t in enumerate(np.linspace(0,d,12)):
            q=view(n,t,az,el)
            seq.append(q)
        # Maintain one scale per action, allowing the long beam to turn on screen.
        scales=[min(120/np.ptp(q[:,0]),135/np.ptp(q[:,2])) for q in seq]
        for j,(q,s) in enumerate(zip(seq,scales)):
            x=j*130+20
            cap=min(s,1.19*min(scales))
            panel(q,x,y+42,130,148,bg,cap=cap,foot=9,ss=3,pad=4)
            box(x+59,y+189,12,1,(157,152,141))
        print(n,flush=True)
header();sheet.save('tmp/layout.png');strips()
box(0,H-54,1600,54,ink)
mark(31,H-26,'THE MORNING WEIGHER',15,paper,space=2)
mark(1568,H-26,'12 SAMPLES PER ACTION     /     LINEAR     /     IN PLACE',14,paper,anchor='rm',space=1.6)
sheet.save('out/sheet.png')
