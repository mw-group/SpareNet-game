"""Continuous skins. Each opening is the starting contour of the next section.
UV charts are drawn with the section lines, including the webs of the hands."""
from motion import *
from collections import defaultdict
def blend(a,b,t):return {a:1-t,b:t}
def turn(a,j):return a[j:]+a[:j]
def ring(j,n):
    t=j*2*pi/n
    return cos(t),sin(t)
class Skin:
    def __init__(self,name):
        self.name=name;self.pos=[];self.wt=[];self.faces=[];self.uv=[];self.groups=[];self.charts={}
    def vertex(self,p,w):
        self.wt.append(w if type(w)==dict else {w:1})
        self.pos.append(p)
        return len(self.pos)-1
    def chart(self,label,x,y,w,h):
        self.key=label
        self.charts[label]=(x+(512 if self.name=='b' else 0),y,w,h)
    def face(self,verts,uv):
        if len(verts)==4:
            a,b,c,d=[self.pos[j] for j in verts]
            if np.linalg.norm(a-c)>np.linalg.norm(b-d):
                verts=turn(verts,1);uv=turn(uv,1)
        for i in range(1,len(verts)-1):
            self.faces.append([verts[j] for j in (0,i,i+1)])
            self.groups.append(self.key)
            self.uv.append([uv[j] for j in (0,i,i+1)])
    def band(self,a,b,u,v,skip=(),cols=None):
        na,nb=len(a),len(b)
        if cols is not None:
            ca=cb=cols
        else:
            ca=np.linspace(0,1,na+1);cb=np.linspace(0,1,nb+1)
        i=j=0
        while i<na or j<nb:
            P=[a[i%na],b[j%nb]];T=[(ca[i],u),(cb[j],v)]
            step=(i+1)/na-(j+1)/nb
            if i==na:step=1
            if j==nb:step=-1
            ii=i
            if abs(step)<.00001 or step<0:
                i+=1;P.insert(1,a[i%na]);T.insert(1,(ca[i],u))
            if abs(step)<.00001 or step>0:
                j+=1;P.insert(-1,b[j%nb]);T.insert(-1,(cb[j],v))
            if ii not in skip:self.face(P,T)
    def cap(self,a):
        self.face(a,[(.5+.49*x,.5+.49*y) for x,y in [ring(j,len(a)) for j in range(len(a))]])
    def finish(self):
        # Orient the complete manifold, including the mirrored branches.
        edge=defaultdict(list)
        for i,f in enumerate(self.faces):
            for a,b in zip(f,f[1:]+f[:1]):edge[min(a,b),max(a,b)].append((i,a<b))
        bad=[(k,q) for k,q in edge.items() if len(q)!=2]
        if bad:raise ValueError(bad[:6])
        adj=defaultdict(list)
        for (i,a),(j,b) in edge.values():
            adj[i].append((j,a==b));adj[j].append((i,a==b))
        seen={0:False};comp=[0]
        for i in comp:
            for j,t in adj[i]:
                if j not in seen:comp.append(j);seen[j]=seen[i]^t
                assert seen[j]==seen[i]^t
        assert len(seen)==len(self.faces)
        self.P=np.array(self.pos)
        self.F=np.array(self.faces)
        self.T=np.array(self.uv)
        flip=np.array([seen[j] for j in range(len(self.F))])
        self.F[flip]=self.F[flip,::-1];self.T[flip]=self.T[flip,::-1]
        a,b,c=self.P[self.F].transpose(1,0,2)
        if (a*np.cross(b,c)).sum()<0:self.F=self.F[:,::-1];self.T=self.T[:,::-1]
        self.W=np.zeros((len(self.P),len(bind)))
        for j,d in enumerate(self.wt):
            for k,v in d.items():self.W[j,list(bind).index(k)]=v
        assert np.allclose(self.W.sum(1),1)
        self.UV=self.T.copy()
        for i,key in enumerate(self.groups):
            x,y,w,h=self.charts[key]
            self.UV[i]=self.T[i]*[w,h]+[x,y]
        return self
    def deform(self,f):return np.einsum('ik,kjl,il->ij',self.W,f.palette(),np.column_stack((self.P,np.ones(len(self.P)))),optimize=True)
def person(c):
    b=c.b
    m=Skin(c.n[0]);n=c.n
    m.chart('coat',6,6,500,210)
    T=[]
    d=c.sw/.297
    # hip, waist, rib cage, thoracic inlet, base of neck
    for i,(z,w,fr,bk,t) in enumerate([
        (-.054,.298,.185,.224,1),(.046,.302,.182,.206,.874),
        (.156,.267,.151,.177,.754),(.265,.25,.155,.157,.638),
        (.39,.238,.196,.199,.505),(c.sh-.178,.257,.202,.202,.385),
        (c.sh-.04,.318,.195,.208,.257),(c.sh+.057,.277,.134,.161,.138),
        (c.neck+.006,.114,.089,.098,.066),(c.head-.067,.082,.071,.085,0)]):
        row=[]
        for j in range(12):
            u,v=ring(j,12)
            if i==6 and j in (0,6):row.append(-1);continue
            x=u*w*d;y=(bk if v>0 else fr)*v*(.957 if b else 1)
            zz=z
            if i<4:
                zz+=.036*u*v
                y+=.016*sin(j*5+1)*(1-i/4)
            if i==7:zz-=.014*abs(u)**3
            if i==8:zz+=.017*v
            if i==9:zz+=.015*v
            wgt=blend(n+'hips',n+'spine',smooth((z-.066)/.23)) if i<=3 else blend(n+'spine',n+'chest',smooth((z-.30)/.205))
            if i in [5,6,7] and abs(u)>.8:
                wgt=blend(n+'chest',n+'arm'+('L' if x>0 else 'R'),[.12,.26,.26][i-5]*(1 if abs(u)>.99 else .63))
            if i==8:wgt=blend(n+'chest',n+'neck',.54)
            if i==9:wgt=blend(n+'neck',n+'head',.22)
            row.append(m.vertex(V(x,y,c.h+zz),wgt))
        t*=.705
        if T:m.band(T[-1],row,t0,t,skip=[11,0,5,6] if i in (6,7) else [])
        T.append(row);t0=t
    # The two skirts come down from a shared, deep swallowtail fold across the seat.
    first=T[0].copy()
    edge=[];inside=[]
    for j in range(7):
        a=first[j];sign=1 if j<3 else -1
        w=blend(n+'hips',n+'leg'+('L' if sign>0 else 'R'),.19 if j!=3 else 0)
        x=[.403,.348,.232,.063,-.109,-.296,-.375][j]
        y=[.043,.241,.304,.324,.321,.266,.067][j]
        z=[-.263,-.476,-.324,-.57,-.408,-.291,-.492][j]
        if not b:z=z*.75-.003
        edge.append(m.vertex(V(x*(.935 if b else 1),y,z+c.h),w))
        inside.append(m.vertex(m.pos[a]+V(-.021*sign,-.023,-.026),w))
    for j in range(6):
        l=j/12;r=(j+1)/12
        m.face([first[j],first[j+1],edge[j+1],edge[j]],[(l,.705),(r,.705),(r,.953),(l,.953)])
        m.face([edge[j],edge[j+1],inside[j+1],inside[j]],[(l,.953),(r,.953),(r,1),(l,1)])
    for j in (0,6):
        x=.53 if j==0 else .69
        h=11 if j==0 else 7
        m.face([T[0][j],edge[j],inside[j]],[(x,.8),(x+.089,.943),(x+.082,.78)])
        m.face([T[0][h],T[0][j],inside[j]],[(x+.011,.756),(x,.8),(x+.082,.78)])
    first[:7]=inside
    bridge=m.vertex(V(0,0,c.h-.165),n+'hips')
    for k,s in sides.items():
        idx=lambda j:(j if s==1 else 6-j)%12
        root=[first[idx(j)] for j in range(-3,4)]+[bridge]
        leg(m,c,k,s,root)
        sleeve=[T[5][idx(j)] for j in (-1,0,1)]+[T[6][idx(1)]]+[T[7][idx(j)] for j in (1,0,-1)]+[T[6][idx(-1)]]
        arm(m,c,k,s,sleeve)
    head(m,c,turn(T[-1],3))
    return m.finish()

def leg(m,c,k,s,prev):
    b=c.b;n=c.n;l=n+'leg'+k;r=n+'shin'+k;ft=n+'foot'+k
    m.chart('leg'+k,6 if s<0 else 262,228,244,338)
    # hem with a scalloped outside, into pressed trouser, patella, folded cuff, ankle.
    v0=0
    for i,(h,rx_,dy,ry_,w,t) in enumerate([
        (.165,.139,-.008,.159,blend(n+'hips',l,.57),.094),
        (.31,.146,-.004,.161,l,.18),
        (.483,.154,.002,.164,l,.321),
        (.45,.087,.0,.087,l,.367),
        (c.th,.099,-.02,.117,blend(l,r,.47),.442),
        (c.th+.109,.091,.011,.091,r,.519),
        (c.th+.224,.099,.032,.115,r,.608),
        (c.th+.317,.092,.017,.09,r,.674),
        (c.th+.353,.054,.008,.061,r,.71),
        (c.th+c.ca-.029,.057,0,.07,blend(r,ft,.35),.803),
        (c.th+c.ca+.025,.066,-.033,.094,ft,.861),
        (c.th+c.ca+.049,.083,-.075,.162,ft,.953),
        (c.th+c.ca+.095,.079,-.075,.161,ft,1)]):
        row=[]
        for j in range(12 if i>10 else 8):
            u,v=ring(j-3,8)
            x=c.hw+u*rx_*(.88 if b else 1)
            y=dy+v*ry_*(.926 if b and i<9 else 1)
            z=c.h-h
            if i<4:
                if i==0:z-=.025*min(0,u)
                if i<=2:
                    x+=.009+.016*(u>0)*sin(j*4.65+s)
                    if u<0:x=max(.014,x)
                    y*=1+.08*cos(j*4.68-.19)
                if i==2:
                    z+= [.037,-.048,.061,-.125,.082,.047,.088,.038][j]+.032*s*sin(j*4.3+.81)-(.039 if b else 0)
                    if u>0:x+=.026
                    if v>.2:y+=.005
                if i==3:z+=.06
            if i in (5,6,7):
                x+=.013*u*sin(j*4.82+i)
                z+=.029*s*u
            if i==10:
                z+=min(v,0)*.013
            if i>=11:
                u,v=ring(j-4,12)
                x=c.hw+rx_*np.clip(u*1.19,-1,1)*(1-.235*v)-.012*max(0,-v)
                y=dy+ry_*np.clip(v*1.21,-1,1)
                if i==11:z+=.014*v+.012*(u<0 and abs(v)<.4)-.009*max(u,0)**2
                if v<-.8:y=-.245+.029*max(0,u)+.003*(i==11)
                if v>.9:y=.085
                if i==11 and v<-.9:y+=.009
                if i==11 and abs(v)<.1 and u<0:x+=.021
                if i==11 and abs(v)<.1 and u>0:x-=.012
            row.append(m.vertex(V(s*x,y,z),w))
        m.band(turn(prev,len(prev)-1),turn(row,len(row)-1),v0,t)
        prev=row;v0=t
    m.chart('sole'+k,6 if s<0 else 74,963,56,55)
    m.cap(prev)

def arm(m,c,k,s,prev):
    n=c.n;b=c.b
    ua=n+'arm'+k;fa=n+'fore'+k;ha=n+'hand'+k;fg=n+'fingers'+k
    a=bind[ua];wrist=bind[ha]
    R=ry(-s*c.open)
    m.chart('arm'+k,6 if s<0 else 148,578,130,300)
    v0=0
    for i,(pos,wide,deep,t,q) in enumerate([
        (.064,.132,.143,.079,blend(n+'chest',ua,.63)),
        (.17,.138,.151,.171,ua),
        (c.uu*.64,.124,.139,.33,ua),
        (c.uu-.07,.116,.119,.431,blend(ua,fa,.10)),
        (c.uu,.109,.115,.519,blend(ua,fa,.5)),
        (c.uu+.092,.125,.127,.632,fa),
        (c.uu+.204,.118,.108,.756,fa),
        (c.uu+.18,.063,.068,.81,fa),
        (c.uu+c.ff-.082,.046,.052,.932,fa),
        (c.uu+c.ff,.042,.038,1,blend(fa,ha,.52))]):
        row=[]
        for j in range(8):
            u,v=ring(5-j,8)
            d=(.84 if b else 1)
            x=wide*u*d;y=deep*v*d
            z=-pos
            if i in (0,1):
                x+=.054-.041*u
                z+=.014*u*(1-i*.51)
            if i==6:
                z+=[-.027,.052,-.089,.026,-.072,.038,-.119,.055][j]*(.73 if b else 1)+.014*s
                x*=1.15
                y*=1.13
            p=a+R@V(s*x,y,z)
            if i<=1:p=mix(p,m.pos[prev[j]],max(0,-u)*(.62 if i==0 else .25))
            row.append(m.vertex(p,q))
        m.band(turn(prev,2),turn(row,2),v0,t)
        v0=t;prev=row
    # Dorsum, then split into arched knuckles with four individual curled digits.
    L=c.hand
    scale=L/.394
    wid=.079 if not b else .059
    def add(x,y,z,wt):return m.vertex(wrist+R@V(x*s,y,-z),wt)
    m.chart('palm'+k,6 if s<0 else 148,890,130,61)
    kn=blend(ha,fg,.21)
    p1=[];p2=[]
    for j in range(8):
        u,v=ring(5-j,8)
        p1.append(add(.068*u*(.82 if b else 1),.048*v-.006,.087*scale,ha))
    # width of each knuckle, five points along back and front of hand
    for j in range(10):
        h=j if j<5 else 9-j
        x=(h-2)*wid/2
        p2.append(add(x,(-.041 if j<5 else .019)+.014*(h/2-1)**2,(.18-.024*(h/2-1)**2)*scale,kn))
    # contour from inner front corner -> inner back -> outside -> front
    p2=[p2[i] for i in (0,9,8,7,6,5,4,3,2,1)]
    m.band(prev,p1,0,.44)
    m.band(p1,p2,.44,1,skip=(0,))
    for j in range(5):
        # finger charts
        m.chart('digit'+str(j)+k,291+43*j,804+(0 if s<0 else 79),32,67)
        if j==4:
            row=[p1[0],p1[1],p2[1],p2[0]]
            for h,(x,y,z,r) in enumerate([(-1.54,-.005,.143,.023),(-1.63,.068,.236,.017)]):
                nxt=[add(x*wid+r*i,y*scale+r*v,z*scale-.009*i,ha) for i,v in [(-.7,-1),(-1,.6),(.61,1),(1,-.78)]]
                m.band(row,nxt,h*.42,(.42, .87)[h]);row=nxt
        else:
            row=[p2[-j],p2[j+1],p2[j+2],p2[-j-1]]
            for h in range(2):
                tip=(.366,.408,.369,.298)[j]
                z=((.272 if j<3 else .249) if h==0 else tip)*scale
                y=((.005+.006*j) if h==0 else .047+.018*j+.009*sin(2*j+s))*scale
                x=(j-1.5)*wid*(.566 if h==0 else .57+.045*sin(s*2+j))
                nxt=[add(x+i*wid*(.217 if h==0 else .16),y+v*(.024 if h==0 else .018)*(.86 if b else 1),z-v*(.007 if h==0 else .013),fg) for i,v in [(-1,-1),(-1,1),(1,1),(1,-1)]]
                m.band(row,nxt,h*.46,(.46,.82)[h]);row=nxt
        m.face(row,[(0,.87 if j==4 else .82),(.25,.87 if j==4 else .82),(.25,1),(0,1)])

def head(m,c,prev):
    b=c.b;n=c.n;center=bind[n+'head']
    m.chart('head',290,578,216,214)
    # rear hair / hood, temple, cheek plane, nose down to chin
    v0=1
    for i,(z,fw,front,nose,side,back,t) in enumerate((
        [(-.051,.042,.109,.104,.155,.145,.90),(-.009,.061,.126,.129,.161,.147,.79),
         (.043,.079,.126,.132,.158,.157,.67),(.087,.093,.124,.182,.152,.169,.56),
         (.14,.109,.12,.152,.144,.17,.444),(.179,.112,.133,.143,.143,.169,.35),
         (.228,.12,.131,.131,.147,.15,.232),(.278,.101,.105,.111,.122,.122,.12),
         (.303,.059,.056,.073,.072,.071,.051)] if b else
        [(-.088,.035,.138,.14,.166,.146,.91),(-.042,.049,.161,.173,.18,.169,.806),
         (.004,.067,.154,.17,.192,.186,.69),(.042,.078,.146,.226,.197,.184,.577),
         (.119,.105,.142,.196,.195,.18,.451),(.166,.111,.154,.172,.187,.174,.361),
         (.206,.129,.232,.25,.178,.165,.256),(.276,.11,.146,.183,.14,.14,.13),
         (.32,.066,.08,.1,.084,.085,.046)])):
        row=[]
        for j in range(16):
            h=abs(j-8)
            xx=[0,.369*fw,.82*fw,fw,side*.83,side,.89*side,.55*side,0][h]
            y=[-nose,-front,-front+.011,-front+.047,-.113 if b else -.173,-.017,back*.55,back*.9,back][h]
            zz=z
            if h>=4:
                if i<=5:
                    zz=mix(z,[-.098,-.041,.015,.076,.137,.194][i],.8)
                    if i==0:zz=-.059+[-.015,.037,-.025,.024,-.058,.038,-.027,.044][j%8]
                    if i==1 and b:zz+=.019*sin(j*4.5)
                if h==4:
                    zz-=.012
                    if not b:y-=.032*sin(i*.6)
                    else:y+=.027*sin(i*1.25+j)
                if h==5 and b:xx+=.027*sin(.94*i+j)
                if h==6 and b:y+=.026*sin(.91*i+j)
            if i==6 and not b:
                zz+=.03-.021*min(4,h)
                if h==3:y=-.225
            if i==3 and h==0:zz-=.009 if b else .013
            if i==0 and h<4:zz+=.029*h/3
            x=xx*np.sign(j-8)
            if i==0 and h>=4:zz+=.022
            if i>=7:
                x=np.sin((j-8)*pi/8)*side+(-.009 if b else .011)*(i-6)
                y=-np.cos((j-8)*pi/8)*back
                zz=z
            if i==6:
                if h>=4:
                    y=[-.142 if not b else -.062,-.026,.061,.119,.157][h-4]
                    xx=side*[.89,1,.87,.48,0][h-4]
                    x=xx*np.sign(j-8)
                    zz=z
            if not b and h==4 and i in (4,5):zz-=.013
            if b and h>=4:
                if i==0:
                    zz=min(zz,-.064-.018*cos(j*3.05))
                    if h==4:zz=-.15 if j>8 else -.128;y=-.191;x*=1.21
                    if h==6:zz=-.134 if j<8 else -.141;y=.209;x*=1.26
                    if h==8:zz=-.158;y=.203
                if i==1:
                    zz=-.023+.011*cos(j*2.5)
                    if h in (4,6):x*=1.08;y*=1.23
            p=center+V(x,y,zz)
            wt=blend(n+'neck',n+'head',(.47 if i==0 else .79) if i<=1 and h>=4 else 1)
            row.append(m.vertex(p,wt))
        m.band(prev,row,v0,t);prev=row;v0=t
    pole=m.vertex(center+V(-.045 if b else .03,.008,.327 if b else .349),n+'head')
    for j in range(16):
        m.face([prev[j],prev[(j+1)%16],pole],[(j/16,t),((j+1)/16,t),((j+.5)/16,0)])

def strap():
    m=Skin('strap')
    m.chart('leather',657,963,361,55)
    for i,(x,y,u) in enumerate([(0,-.231,.5),(.153,-.203,1),(.257,-.132,1),(.262,0,1),(.232,.121,1),(.141,.188,1),(0,.225,.5),(-.141,.188,0),(-.232,.121,0),(-.262,0,0),(-.257,-.132,0),(-.153,-.203,0)]):
        k=1 if u==1 else 0
        wt=blend(handles[k],handles[3-k],smooth((y+.165)/.33)) if u!=.5 else blend(handles[0],handles[1],.5) if y<0 else blend(handles[2],handles[3],.5)
        row=[]
        for a,b in [(0,-1),(0,1),(1,1),(1,-1)]:
            row.append(m.vertex(V(.959*x*(1-.066*a),.942*y*(1-.08*a),1.5+.067*b+.012*sin(1.2*i+.4*b)),wt))
        if not i:first=row
        else:m.band(prev,row,(i-1)/12,i/12,cols=[0,.405,.5,.905,1])
        prev=row
    m.band(prev,first,11/12,1,cols=[0,.405,.5,.905,1])
    m.UV=[]
    m.T=[]
    m.uv=[[(v,u) for u,v in a] for a in m.uv]
    return m.finish()

def build():
    return [person(A),person(B),strap()]

