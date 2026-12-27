"""Cut the surface as a continuous series of sections, with shared openings.
All measurements in metres in the artist's frame (front -Y). Pixel coordinates
in the pattern are top-left based, before Blender's V flip.
"""
from math import sin,cos,pi,atan2,sqrt,radians
import numpy as np
from collections import defaultdict,Counter
X,Y,Z=np.eye(3)
def v(*x):return np.array(x,float)
def unit(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-10)
def mix(a,b,t):return (1-t)*a+t*b
def basis(axis,side):
    t=unit(axis); b=unit(np.cross(t,side)); a=np.cross(b,t)
    return np.column_stack([a,b,t])
def rot(axis,degrees):
    a,b,c=unit(axis);K=np.array([[0,-c,b],[c,0,-a],[-b,a,0]])
    d=radians(degrees)
    return np.eye(3)+sin(d)*K+(1-cos(d))*(K@K)
def L(a,b,t):return {a:1-t,b:t}
sides=dict(R=-1,L=1)
def mm(*q):return v(*q)*.001
bones={}
def bone(name,parent,h,t): bones[name]=(parent,h,t)
H=mm(0,47,285)
S=mm(0,-39,391)
C=mm(0,-123,489)
N=mm(0,-254,573)
J=mm(0,-333,589)
B=mm(-21,196,727)
bone('root',None,v(0,0,0),.12*Z)
for name,parent,a,b in [('hips','root',H,S),('spine','hips',S,C),('chest','spine',C,N),('neck','chest',N,J),('head','neck',J,mm(0,-388,749)),('ball','chest',B,B+.28*Z)]:
    bone(name,parent,a,b)
class Cut:
    def __init__(self):
        self.p=[];self.w=[];self.f=[];self.uv=[];self.names=[];self.marks={}
    def point(self,p,w):
        self.p.append(p)
        self.w.append({w:1.} if type(w)==str else {k:q for k,q in w.items() if q>1.e-6})
        return len(self.p)-1
    def tri(self,name,ids,uv):
        self.names.append(name); self.f.append(tuple(ids));self.uv.append(uv)
    def panels(self,name,rows,skip=(),shift=0):
        # Triangulated graded gussets allow an 8-edge wrist to open
        # onto a 12-edge set of knuckles without interior faces.
        for i,(a,b) in enumerate(zip(rows,rows[1:])):
            l,r=len(a),len(b);j=k=0
            while j<l or k<r:
                p,q=a[(shift+j)%l],b[(shift+k)%r]
                u,t=j/l,k/r
                x,y=a[(shift+j+1)%l],b[(shift+k+1)%r]
                if (j+1)*r==(k+1)*l:
                    adv=np.linalg.norm(self.p[x]-self.p[q])<=np.linalg.norm(self.p[y]-self.p[p])
                else:adv=(j+1)*r<(k+1)*l
                z=x if adv else y
                g=((j+1)/l,i) if adv else ((k+1)/r,i+1)
                if (i,(shift+min(j,k))%l) not in skip:self.tri(name,[p,z,q],[(u,i),g,(t,i+1)])
                if adv:j+=1
                else:k+=1
    def close(self,name,row,num,step=1):
        # fan converging at the centre, used for ends on the UV chart
        p=self.point(np.mean([self.p[i] for i in row],0),self.w[row[0]])
        for j,a in enumerate(row):
            b=row[(j+1)%len(row)]
            self.tri(name,[a,b,p],[(j/len(row),num),((j+1)/len(row),num),((j+.5)/len(row),num+step)])
        return p
    def finish(self):
        # consistent outward winding, drop unused vertices in the armholes
        taken=np.unique(self.f);inv=np.zeros(len(self.p),int);inv[taken]=np.arange(len(taken))
        self.p=np.array(self.p)[taken]; self.f=inv[self.f];self.w=[self.w[i] for i in taken]
        self.uv=np.array(self.uv,float);self.names=np.array(self.names)
        self.marks={n:inv[r] for n,r in self.marks.items()}
        edges=defaultdict(list)
        for i,(a,b,c) in enumerate(self.f):
            for p,q in [(a,b),(b,c),(c,a)]:edges[min(p,q),max(p,q)].append((i,p<q))
        assert all(len(x)==2 for x in edges.values()),[x for x in edges.items() if len(x[1])!=2][:10]
        adj=defaultdict(list)
        for (i,s),(j,t) in edges.values():
            adj[i].append((j,s==t));adj[j].append((i,s==t))
        flip={};self.shells=[]
        for i in range(len(self.f)):
            if i in flip:continue
            part=[i];flip[i]=False
            for j in part:
                for k,parity in adj[j]:
                    if k not in flip:flip[k]=flip[j]^parity;part.append(k)
                    assert flip[k]==flip[j]^parity
            a,b,c=self.p[self.f[part]].transpose(1,0,2)
            vol=np.sum((a*np.cross(b,c)).sum(axis=1)*[(-1)**flip[u] for u in part])
            if vol<0:
                for j in part:flip[j]=not flip[j]
            self.shells.append(len(part))
        x=[j for j,f in flip.items() if f]
        self.f[x]=self.f[x,::-1];self.uv[x]=self.uv[x,::-1]
        print('Topology',len(self.p),'verts',len(self.f),'tri, shells by tri count',self.shells)
        return self
def smock(m):
    T=[]
    # width, centre (y,z), front seam and back seam. The bottom flares
    # and turns under on itself to form the gusset beneath the tunic.
    for i,(w,y,z,fy,fz,by,bz,wt) in enumerate([
       (213,-49,228,-70,323,-34,128,'hips'),
       (252,35,214,-69,355,78,106,'hips'),
       (247,78,257,-98,383,182,138,L('hips','spine',.12)),
       (208,63,306,-132,399,185,223,L('hips','spine',.34)),
       (163,12,394,-163,412,125,339,L('hips','spine',.76)),
       (178,-68,494,-231,426,22,473,L('spine','chest',.52)),
       (204,-129,550,-281,459,-42,574,'chest'),
       (202,-181,626,-310,488,-106,662,'chest'),
       (136,-245,599,-317,511,-164,675,L('chest','neck',.33)),
       (77,-283,584,-329,527,-231,645,L('neck','head',.13))]):
        row=[]
        for j in range(12):
            a=j*pi/6;d=cos(a);s=sin(a)
            x=w*s;yy=mix(y,fy if d>0 else by,abs(d));zz=mix(z,fz if d>0 else bz,abs(d))
            if i<=3:
                zz+= (11*sin(5*a+.8)+6*cos(3*a))*(1-abs(i-1)*.26)
                yy+=8*sin(4*a-.4)
            if d<-.45 and 3<=i<=7:
                move=([25,43,42,28,17][i-3])*(-d)**2
                yy+=move*.602;zz+=move*.48
            if d>0 and 1<=i<=5:x*=1-.42*d
            if i in (5,6,7,8) and abs(s)>.6:
                wt1= L('chest','shoulder'+('L' if s>0 else 'R'), [.35,.80,.82,.44][i-5])
            elif i<=1:
                q=(.34 if i==0 else .097)*(.63-.37*d)
                wt1=L('hips','leg'+('L' if x>1 else 'R'),q) if abs(x)>1 else {'hips':1-q,'legR':q*.5,'legL':q*.5}
            else:wt1=wt
            row.append(m.point(mm(x,yy,zz),wt1))
        T.append(row)
    m.panels('coat',T,[(i,j) for i in (5,6) for j in (2,3,8,9)])
    bridge=[m.point(mm(0,-53,215),'hips')]
    for k,s in sides.items():
        ix=lambda i,j:T[i][(j*s)%12]
        leg(m,k,s,[ix(0,j) for j in range(7)]+bridge)
        arm(m,k,s,[ix(i,j) for i,j in [(5,3),(5,2),(6,2),(7,2),(7,3),(7,4),(6,4),(5,4)]])
    head(m,T[-1])
def leg(m,k,s,start):
    h=H+.114*s*X; knee=mm(215*s,-410,559);ankle=mm(103*s,-233,72)
    l,b,f='leg'+k,'shin'+k,'foot'+k
    bone(l,'hips',h,knee);bone(b,l,knee,ankle);bone(f,b,ankle,ankle+mm(30*s,-178,-48))
    rows=[start]
    # front/top and inside of the folded knee are cut at different lengths
    for i,(x,y,z,w,fy,fz,by,bz,wt) in enumerate([
        (139,-107,244,109,-96,365,-129,141,L('hips',l,.48)),
        (173,-159,322,99,-118,421,-210,243,L('hips',l,.85)),
        (203,-219,437,91,-159,500,-260,349,l),
        (224,-261,519,88,-198,566,-307,432,L(l,b,.06)),
        (233,-300,548,81,-263,626,-318,454,L(l,b,.31)),
        (232,-348,544,76,-352,625,-341,445,L(l,b,.67)),
        (224,-367,498,78,-416,540,-341,410,L(l,b,.9)),
        (207,-361,408,85,-436,429,-338,363,b),
        (192,-344,341,79,-420,347,-300,323,b),
        (189,-334,300,54,-387,320,-292,291,b),
        (169,-301,237,45,-348,255,-257,218,b),
        (127,-248,102,34,-288,114,-210,97,L(b,f,.26)),
        (122,-255,65,45,-344,64,-193,61,L(b,f,.89)),
        (128,-300,39,56,-432,35,-187,31,f),
        (129,-306,14,60,-451,16,-186,12,f),
        (130,-306,0,55,-444,0,-196,0,f)]):
        row=[]
        for j in range(8):
            a=j*pi/4;d=cos(a);q=sin(a);u=abs(d)
            if i>=13:u=u**.54
            xx=x+w*q*(1+.10*d)
            yy=mix(y,fy if d>0 else by,u);zz=mix(z,fz if d>0 else bz,u)
            if i in (7,8):zz+=sin(a*3+.32*s)*10
            if i>=12:
                xx+=(-yy-260)*.157
                if q>0 and d>0:yy+=14*q*d
                if i==13:zz+=7*(1-u)
            xx-=[0,0,6,15,18,18,19,22,24,24,22,18,18,18,18,18][i]
            yy+=12*(min(i/13,1)**3)
            if i>10:yy+=(-29 if s<0 else 11)*min(1,(i-10)/3)
            yy-=[15,58,99,109,101,95,85,62,50,49,32,5,0,0,0,0][i]
            row.append(m.point(mm(s*xx,yy,zz),wt))
        rows.append(row)
    m.panels('leg'+k,rows,shift=6)
    m.marks['sole'+k]=row
    for j in range(1,7):
        ids=[row[t] for t in (0,j,j+1)]
        def uv(t):
            x,y,z=m.p[t];return ((x*s-.054)*6.3,(-y-.18+(-.029 if s<0 else .011))*3.6)
        m.tri('sole'+k,ids,[uv(t) for t in ids])
def arm(m,k,s,start):
    U,F,D='arm'+k,'fore'+k,'hand'+k
    A=mm(230*s,-111,583);E=mm(420*s,-219,356);W=mm((405 if s<0 else 382)*s,-496 if s<0 else -514,448 if s==-1 else 367)
    bone('shoulder'+k,'chest',C+.042*s*X,A)
    bone(U,'shoulder'+k,A,E);bone(F,U,E,W)
    # hand axes, local spread, back of hand, and reach
    d=unit(v((.102 if s<0 else .164)*s,-.78,-.47 if s<0 else -.49));R=basis(d,s*X)
    a,g,_=R.T;g*=s
    G=W+.118*d
    bone(D,F,W,G)
    if k=='R':bone('gripR',D,G-.025*g,G+.069*d-.025*g)
    rows=[start]
    for i,(x,y,z,w,r,wt) in enumerate([
        (258,-106,556,89,78,L('shoulder'+k,U,.44)),
        (318,-122,515,81,83,L('shoulder'+k,U,.89)),
        (368,-162,444,74,87,U),
        (404,-209,377,78,94,L(U,F,.13)),
        (408,-253,350,83,98,L(U,F,.53)),
        (414,-302,347,89,89,L(U,F,.93)),
        (408,-360,356,74,77,F),
        (403,-392,353,92,95,F),
        (400,-405,354,48,52,F),
        (396,-455,355,38,40,L(F,D,.07)),
        (390,-512,360,32,31,L(F,D,.55)),
        (0,0,0,51,29,D),
        (0,0,0,82,24,D)]):
        ctr=mm(x*s,y,z)
        if i<5:
            # opening starts at bottom, then front, top, back
            ax=unit(v(.75*s,-.24,-.61));front=unit(-Y-(-Y@ax)*ax);low=s*np.cross(ax,front)
            if i>2:
                ax=unit(mix(ax,-Y,(i-2)/3))
                low=unit(v(-.66*s,0,-.75));low=unit(low-(ax@low)*ax)
                front=s*np.cross(low,ax)
        else:
            roll=radians(42- min(1,(i-5)/6)*42)
            low=-Z*cos(roll)-s*X*sin(roll);front=unit(np.cross(low,-Y))*s
            ctr+=(W-mm(390*s,-512,360))*((i-5)/5)
        if i>=10:
            ctr=W+d*[0,.05,.078][i-10];front=-a;low=-g
        row=[]
        for j in range(8):
            t=j*pi/4;u,p=cos(t),sin(t)
            pos=ctr+(low*u*r+front*p*w)*.001
            if i==0:pos=mix(pos,m.p[start[j]],.48)
            if i in [3,5,7]:
                pos+=(.014*sin(t*3+1)+.006*sin(t*5+s))*(low*u+front*p)
                if i==7:pos-=Y*(.012*sin(3*t+.5)+.028*(u+.25))
            row.append(m.point(pos,wt))
        rows.append(row)
    # continuous webs across all four fingers and opposed thumb
    web=[]
    for j in range(6):
        pos=G+a*((j-2.5)*.0345)+d*[-.019,-.005,.003,.009,.001,-.014][j]-g*[.023,.008,0,0,.004,.012][j]
        web.append([m.point(pos+g*(.0148*z),D) for z in [-1,1]])
    loop=[web[j][0] for j in (2,1,0)]+[web[j][1] for j in range(6)]+[web[j][0] for j in (5,4,3)]
    rows.append(loop)
    m.panels('arm'+k,rows)
    for j in range(5):
        base=[web[j][0],web[j][1],web[j+1][1],web[j+1][0]]
        p=np.mean([m.p[x] for x in base],0)
        rows=[base];n=['thumb','fingA','fingB','fingB','fingB'][j]
        aa,bb=n+k,n+'2'+k
        q=p
        for i,(l,r) in enumerate(zip([.049,.085,.079,.072,.079,.048,.038],[.018,.015,.017,.0135,.013,.019,.011])):
            spread=[-.55,-.29,.016,.29,.531][j]
            spread+=sin(i*.95+j*1.8+.75*s)*.124 + [.0,.02,.06,.09,.04,-.21,-.49][i]*cos(j*1.47+s*.5)
            bend=[.105,.14,.057,-.33,-.69,-.58,.36][i]+[.22,.071,-.032,.10,.071][j]+.15*sin(i*1.43+j*2.20+s*.7)+(.135*cos(j*2+.34*i)-.09 if s<0 else .0)
            u=unit(d*cos(spread)+a*sin(spread)+g*bend)
            q=q+u*l
            ra=unit(a-u*(a@u));rg=unit(s*np.cross(u,ra))
            wt=[L(D,aa,.71),aa,L(aa,bb,.41),L(aa,bb,.91),bb,bb,bb][i]
            if i==2:joint=q
            ring=[]
            for h,(x,y) in enumerate([(-1,-1),(-1,1),(1,1),(1,-1)]):
                angle=.16*sin(i*1.8+j)
                pos=q+r*((x*cos(angle)+y*sin(angle))*ra+(y*cos(angle)-x*sin(angle))*rg)*.84
                if i==6:pos+=(.024 if h in (0,2) else -.014)*u
                ring.append(m.point(pos,wt))
            rows.append(ring)
        if j in (0,1,2):
            bone(aa,D,p,joint);bone(bb,aa,joint,q)
        name='cord'+k+str(j)
        m.panels(name,rows)
        m.close(name,ring,7,.34)
        m.marks[name]=np.array(rows)
def head(m,neck):
    T=[neck]
    for i,(z,w,y,f,b) in enumerate([(511,53,-398,-475,-360),(533,81,-408,-508,-326),(575,104,-403,-532,-302),(611,114,-405,-535,-290),(641,119,-409,-515,-286),(670,121,-406,-523,-280),(710,116,-399,-520,-275),(746,100,-397,-496,-294),(772,69,-389,-458,-317),(786,37,-392,-423,-350)]):
        row=[]
        for j in range(12):
            t=j*pi/6;q=sin(t);d=cos(t)
            xx=w*q*(1+.16*max(d,0)**2)
            yy=mix(y,f if d>0 else b,abs(d)**1.12)
            zz=z
            if d<0:
                zz+=-d*([650,662,674,687,702,721,739,756,774,786][i]-z)
                yy+=-d*([-263,-273,-276,-264,-253,-253,-268,-291,-317,-350][i]-b)
            if i in (3,4,5,6):
                yy+=[-6,-14,-7,-5][i-3]*max(d,0)**45+5*sin(t*2)**2*max(d,0)
            if i==0:
                zz+=9*(1-d)
                if d<-.2:xx*=1.32;yy+=15
                if abs(d)<.2:xx*=1.42;zz+=27
            row.append(m.point(mm(xx,yy,zz),'head'))
        T.append(row)
    m.panels('head',T,shift=6);m.close('head',row[6:]+row[:6],10,.65)
    # side-tied kerchief, two folded ends branching from one pinched knot
    rows=[]
    for i,(x,y,z,r) in enumerate([(-116,-440,674,13),(-140,-443,673,31),(-164,-437,668,21)]):
        row=[m.point(mm(x,y+r*cos(j*pi/3),z+r*sin(j*pi/3)),'head') for j in range(6)]
        rows.append(row)
    m.panels('bow',rows);m.close('bow',rows[0],0,-.58)
    for h,points in enumerate([[(-188,-444,692,24),(-210,-463,703,24),(-240,-489,706,13)],[(-177,-464,633,22),(-158,-488,614,20),(-147,-528,580,14)]]):
        rows=[[row[(i+3*h)%6] for i in range(4)]]
        for x,y,z,w in points:
            a=Z if h==0 else X
            rows.append([m.point(mm(x,y,z)+.001*(a*w*r+Y*d*14),'head') for r,d in ([(0,1),(1,0),(0,-1),(-1,0)] if h==0 else [(0,-1),(1,-.4),(.87,1),(-1,.85)])])
        m.panels('tail'+str(h),rows);m.close('tail'+str(h),rows[-1],3,.45)
def make():
    m=Cut();smock(m)
    print('before pack',len(m.p),len(m.f))
    import bundle
    bundle.load_ball(m)
    return m.finish()
