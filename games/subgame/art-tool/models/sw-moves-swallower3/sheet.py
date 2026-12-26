"""A 1600 px unlit plate, composed as geometry in a temporary Workbench scene."""
from boards import *
def linear(hexcode):
    c=np.frombuffer(bytes.fromhex(hexcode),np.uint8)/255
    return tuple(np.where(c>.04045,((c+.055)/1.055)**2.4,c/12.92))
paper='f3f0e7';ink='252526';rust='a34125';muted='625d55';line='bdb6a9';sand='e4dfd3';gold='fac08c';ivory='fffaf1'
class Plate(Board):
    def __init__(self,w,h):
        super().__init__(w,h)
        self.s.world.color=linear(paper)
        self.colors={}
    def color(self,c):
        if c not in self.colors:
            ma=bpy.data.materials.new(c)
            ma.diffuse_color=(*linear(c),1)
            self.colors[c]=ma
        return self.colors[c]
    def xy(self,x,y,z=-15):
        return ((x-self.w/2)*.01,(self.h/2-y)*.01,z)
    def obj(self,mesh,c):
        ob=bpy.data.objects.new('plate',mesh)
        self.s.collection.objects.link(ob)
        mesh.materials.append(self.color(c))
        return ob
    def text(self,x,y,s,pt,c=ink,align='LEFT',track=1,bold=0):
        cu=bpy.data.curves.new('type','FONT')
        cu.body=s
        cu.align_x=align;cu.align_y='CENTER'
        cu.size=.01*pt
        cu.space_character=track
        cu.offset=bold*.01
        ob=self.obj(cu,c)
        ob.location=self.xy(x,y,15)
    def poly(self,c,*pts,z=-15):
        me=bpy.data.meshes.new('rule')
        me.from_pydata([self.xy(x,y,z) for x,y in pts],[],[tuple(reversed(range(len(pts))))])
        self.obj(me,c)
    def rect(self,x,y,w,h,c,z=-15):
        self.poly(c,(x,y),(x+w,y),(x+w,y+h),(x,y+h),z=z)
    def line(self,x,y,X,Y,c=line,width=1.4):
        n=unit(v(y-Y,X-x))*width/2
        i,j=n
        self.poly(c,(x-i,y-j),(X-i,Y-j),(X+i,Y+j),(x+i,y+j),z=-10)
    def diamond(self,x,y,r,c):
        self.poly(c,(x,y-r),(x+r,y),(x,y+r),(x-r,y),z=-6)
    def scales(self,x,y):
        self.line(x,y-27,x,y+25,gold,3.3)
        self.diamond(x,y-32,6,gold)
        self.line(x-23,y+26,x+23,y+26,gold,3.5)
        self.line(x-33,y-12,x+33,y-12,gold,3.5)
        for s in [-1,1]:
            j=x+30*s
            for u in (-1,1): self.line(j,y-12,j+u*14,y+11,gold,1.6)
            self.poly(gold,(j-16,y+10),(j+16,y+10),(j+9,y+16),(j-9,y+16),z=-10)
    def portrait(self,a,t,d,x,y,w,h,bw=False,factor=None):
        V=view(a,t,d) if not isinstance(d,np.ndarray) else d
        scale=min(w/np.ptp(V[:,0]),h/np.ptp(V[:,1])) if factor is None else factor
        mid=(V.max(0)+V.min(0))/2
        self.add(a.m,V,x-mid[0]*scale,y+mid[1]*scale,scale,bw)
        return scale
    def caption(self,x,y,s,c=muted,align='CENTER',pt=20):
        self.text(x,y,s,pt,c,align,1.18,.22)
    def strip(self,a,y):
        x=50;w=125
        self.line(x,y,1550,y,ink,2)
        self.text(x,y+38,a.name,39,ink,bold=.68)
        self.caption(301,y+39,a.m.name.upper(),rust,'LEFT',19)
        self.text(545,y+39,'STEP',21,muted,track=1.15)
        ds,ta,tb=a.step
        self.text(631,y+39,f'{ds:.1f} m     {ta/30:.2f} - {tb/30:.2f} s',24,ink)
        self.text(988,y+39,'HIT',21,rust,track=1.15,bold=.35)
        self.text(1050,y+39,f'{a.hit[0]/30:.2f} - {a.hit[1]/30:.2f} s',24,ink)
        self.text(1550,y+39,f'{a.last/30:.2f} s',29,ink,'RIGHT',1.03,.22)
        ts=even(a)
        hi=np.argmin(abs(ts-a.peak))
        depth=290 if a.big else 211
        self.rect(x+hi*w+2,y+69,w-4,depth+36,'e9d9c7')
        for i,t in enumerate(ts):
            xc=x+(i+.5)*w
            self.line(x+i*w,y+72,x+i*w,y+69+depth,line,.95)
            self.text(xc,y+69+depth+18,f'{t/30:.2f}',19,rust if i==hi else muted,'CENTER',1.08,.26 if i==hi else 0)
        self.line(1550,y+72,1550,y+69+depth,line,.95)
        if a.big:
            self.grid(a,ts,(0,-5),x,y+69,w,140,margin=.92)
            self.grid(a,ts,(90,0),x,y+220,w,139,margin=.94)
        else:
            self.grid(a,ts,'hero',x,y+69,w,80,margin=.93)
            self.grid(a,ts,(90,0),x,y+152,w,125,margin=.9)
        y+=depth-148
        self.line(x,y+267,1550,y+267,line,1.3)
        for t in (0,1,2,3,a.last/30):
            u=x+t/(a.last/30)*1500
            self.line(u,y+261,u,y+273,muted,2.2)
        self.rect(x+1500*a.hit[0]/a.last,y+264,1500*(a.hit[1]-a.hit[0])/a.last,6,rust,-8)
        self.diamond(x+1500*a.peak/a.last,y+267,7,rust)
def make(acts):
    a,b=acts
    sh=Plate(1600,2277)
    sh.rect(0,0,1600,138,ink,-20)
    sh.scales(94,69)
    sh.line(166,34,166,104,'70645b',1.4)
    sh.text(207,70,'The Swallower of Weights',75,ivory,track=1.01,bold=.7)
    sh.caption(1550,49,'BOSS  01',gold,'RIGHT',25)
    sh.caption(1550,89,'ATTACK MOTIONS   /   30 FPS',paper,'RIGHT',18)
    # The exact same first key of the heavy mesh, rotating the view.
    for x,d,txt in [(213,0,'FRONT'),(541,90,'SIDE'),(869,180,'BACK'),(1197,38,'THREE QUARTERS')]:
        sh.portrait(a,0,(d,0),x,331,320,306,factor=71.5)
        sh.caption(x,526,txt)
    sh.line(1366,185,1366,490,line,1.3)
    for act,y in [(a,252),(b,420)]:
        V=proj(act.pts(0),eye=v(0,-10,1.8),focus=v(0,0,2))
        sh.portrait(act,0,V,1473,y,147,139,factor=28)
    sh.caption(1473,526,'10 M')
    sh.rect(0,563,1600,538,sand,-20)
    sh.line(606,595,606,1060,'bfb6a6')
    for i,(act,x,X) in enumerate([(a,50,558),(b,665,1550)]):
        sh.caption(x,609,['01   /   BELLYFALL','02   /   LIGHT-DROP'][i],rust,'LEFT',21)
        sh.text(X,609,f'{act.peak/30:.2f} s',25,ink,'RIGHT',1.08,.36)
        sh.portrait(act,act.peak,'hero',(x+X)/2,856,X-x,428)
    # One silhouette row. Match the scale within each pair, including perspective.
    sh.caption(50,1147,'WARNING SILHOUETTES',ink,'LEFT',21)
    sh.caption(1550,1147,'VIEW FROM BEHIND THE HERO',muted,'RIGHT',18)
    for act,xa,xb,w,h in [(a,183,512,325,207),(b,880,1305,484,206)]:
        ts=[act.span[0],act.peak]
        sc=sh.portrait(act,ts[1],'hero',xb,1286,w,h,True)
        sh.portrait(act,ts[0],'hero',xa,1286,w,h,True,sc)
        mid=(xa+xb)/2-(70 if act==b else 24)
        sh.line(mid-30,1286,mid+30,1286,rust,2)
        sh.poly(rust,(mid+22,1280),(mid+34,1286),(mid+22,1292))
        for x,t in zip([xa,xb],ts):
            sh.text(x,1421,f'{t/30:.2f} s',23,ink,'CENTER',1.1)
    sh.line(706,1182,706,1430,line)
    sh.strip(a,1464)
    sh.strip(b,1904)
    sh.render('out/sheet','32')
