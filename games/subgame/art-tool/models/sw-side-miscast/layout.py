"""Unlit inspection sheet. Geometry, poses and the single JPEG come from
the delivery. Each run of twelve uses one camera and constant magnification.
"""
from lateral import *
from proof import eyes,flat
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
from review import read_pair

W=1600
ink='#182125';faint='#415359';amber='#f4bb6b';paper='#edf0ed'
PANEL='#c8d1d2'
@lru_cache(None)
def font(size):return ImageFont.load_default(size=size)

def screen(P,a):
    if a=='hero':
        # perspective from above/behind the 1.8 m traveller on (0,-2.5)
        cam=v(.22,-3.74,2.57)
        aim=v(0,0,.83)
        z=unit(cam-aim);x=unit(np.cross(Z,z));y=np.cross(z,x)
        R=(P-cam)@np.array([x,y,z]).T
        R[:,:2]*=-np.linalg.norm(cam-aim)/R[:,2,None]
    else:R=P@eyes(*a).T
    return R@eyes(0,0)
def turns(frames,a,data,tex,w,h,aa=2,bg=188,ppm=None):
    Q=[screen(p,a) for p in frames]
    P=np.vstack(Q)
    lo=P.min(0);hi=P.max(0)
    pm=min((w-12)/(hi-lo)[0],(h-10)/(hi-lo)[2])
    if ppm:pm=min(pm,ppm)
    return np.hstack([flat(p,data[2],data[3],tex,(w,h),center=(lo+hi)/2,ppm=pm,bg=bg,aa=aa) for p in Q])

class Sheet:
    def __init__(self,b):
        self.b=b
        self.pg=Image.new('RGB',(W,5400),paper)
        self.pen=ImageDraw.Draw(self.pg)
        self.black=np.zeros_like(b.tex)
    def label(self,x,y,s,size=16,col=ink,align='l',track=1.,strong=False):
        f=font(size)
        widths=[f.getlength(c)+track for c in s]
        x-=(sum(widths)-track)*dict(l=0,c=.5,r=1)[align]
        for adv,c in zip(widths,s):
            self.pen.text((round(x),round(y)),c,anchor='lm',font=f,fill=col,stroke_width=1 if strong else 0)
            x+=adv
    def block(self,x,y,w,h,c):
        self.pen.rectangle((x,y,x+w-1,y+h-1),fill=c)
    def place(self,Q,x,y,w,h,ppm=None,black=False,aa=4):
        mid=(Q.max(0)+Q.min(0))*.5
        size=np.ptp(Q,axis=0)
        scale=min((w-8)/size[0],(h-6)/size[2],ppm or 1e4)
        a,m=flat(Q,self.b.data[2],self.b.data[3],self.black if black else self.b.tex,(w,h),
                 center=mid,ppm=scale,bg=0,aa=aa,return_mask=True)
        mask=Image.fromarray(m)
        g=np.minimum(255,np.round(a.astype(float)*255/np.maximum(m,1))).astype('uint8')
        self.pg.paste(Image.fromarray(g).convert('RGB'),(x,y),mask)
    def title(self):
        self.block(0,0,W,165,ink)
        self.label(37,35,'LATERAL MOVEMENT',16,amber,track=4)
        self.label(32,100,'THE MISCAST',59,'#f6f6ef',track=4,strong=True)
        self.label(584,78,'06   LOOPS',17,'#d7e0df',track=2)
        self.label(584,113,'30   FPS',17,'#d7e0df',track=2)
        self.block(785,20,787,125,PANEL)
        self.label(810,68,'GAME SCALE',15,ink,track=1.6)
        self.label(810,96,'6 M   /   UNLIT',13,faint,track=1.4)
        for j,(x,w,t) in enumerate([(973,177,4),(1161,172,11),(1350,198,8)]):
            p=self.b.points(FORMS[j]+'-left',t)
            Q=screen(p,(0,10))
            h=round(np.ptp(Q[:,2])*39)+8
            self.place(Q,x,137-h,w,h,39,aa=6)
        return 165
    def views(self,y,i):
        n,t,az,el,h,widths=[
          ('creeps-left',3,41,12,258,[406,352,406,436]),
          ('stalks-right',12,-43,6,480,[450,249,450,451]),
          ('sways-left',9,-37,7,232,[492,178,492,438])][i]
        title=['LOW','TALL','LONG'][i]
        word=['CREEPS','STALKS','SWAYS'][i]
        self.block(0,y,W,h+99,'#d7dddc')
        self.label(34,y+37,f'0{i+1}',21,faint,track=1)
        self.label(93,y+34,title,32,ink,track=2,strong=True)
        self.label(1566,y+35,f'{word}     /     {RATE[i]:.1f} M/S     /     {RATE[i]*LENGTH[n]/30:.2f} M PER LOOP',16,ink,'r',1.6)
        Q=[screen(self.b.points(n,t),(a,el)) for a in (0,90,180,az)]
        pm=min(min((w-37)/np.ptp(p[:,0]),(h-12)/np.ptp(p[:,2])) for w,p in zip(widths,Q))
        x=0
        for a,w,lab in zip(Q,widths,['FRONT','SIDE','BACK','THREE QUARTERS']):
            self.place(a,x,y+58,w,h,pm,aa=4)
            self.label(x+w/2,y+h+76,lab,13,faint,'c',2.5)
            x+=w
        return y+h+99
    def strip(self,y,n):
        i,d,N=params(n)
        ts=np.arange(12)*N/12
        frames=[self.b.points(n,q) for q in ts]
        self.block(0,y,W,48,ink)
        self.label(32,y+23,n,22,paper,track=1)
        self.label(257,y+24,'+X' if d==1 else '-X',17,amber,track=1.6)
        self.label(1565,y+24,f'{N} FRAMES     /     {N/30:.2f} S     /     12 SAMPLES',15,paper,'r',1.4)
        y+=48
        # The larger film runs also live in tmp for reviewing each action
        # at full size from the three cameras.
        full=[]
        for j,(a,name,h,bg) in enumerate([((0,4),'FRONT',[64,134,71][i],233),
                                        ((90,4),'SIDE',[89,164,116][i],214),
                                        ('hero','HERO',[79,142,82][i],233)]):
            row=turns(frames,a,self.b.data,self.b.tex,124,h,5,bg)
            self.block(0,y,W,h,(bg,)*3)
            self.pg.paste(Image.fromarray(row),(97,y))
            self.label(26,y+h/2,name,13,faint,track=1.1)
            y+=h
            large=turns(frames,a,self.b.data,self.b.tex,292,round(h*2.22),3,bg)
            full.append(large)
        Image.fromarray(np.vstack(full)).save('tmp/film-'+n+'.png')
        return y
    def outline(self,y):
        self.block(0,y,W,53,ink)
        self.label(33,y+26,'TRAVEL SILHOUETTES',18,paper,track=2.7)
        self.label(1567,y+26,'CONTINUOUS LOOPS    /    NO HELD WARNINGS',14,amber,'r',1.6)
        y+=53
        self.block(0,y,W,290,'#f1f2ed')
        for j,(n,t) in enumerate(zip(LENGTH,[4,4,13,13,10,10])):
            x=11+j*263
            self.place(screen(self.b.points(n,t),(0,7)),x+4,y+13,255,218,black=True)
            self.label(x+131,y+253,n,16,ink,'c',.8)
        return y+290
    def draw(self):
        y=self.title()
        for i,f in enumerate(FORMS):
            y=self.views(y,i)
            for d in DIR:y=self.strip(y,f+'-'+d)
        y=self.outline(y)
        self.block(0,y,W,7,ink)
        assert y+7<=self.pg.height
        pg=self.pg.crop((0,0,W,y+7))
        pg.save('out/sheet.png')
        pg.resize((800,(y+7)//2),Image.Resampling.LANCZOS).save('tmp/proof.png')
        print('Sheet',pg.size)

if __name__=='__main__':Sheet(read_pair()[1]).draw()
