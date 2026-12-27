"""Loft patterns. Shared perimeter indices at the armscyes, wrist fork and arch springings."""
from motion import *
from collections import defaultdict
# Rectangular paint areas, pixel edges from upper left
areas={'robe':(8,8,1016,530),'L':(8,542,200,933),'R':(212,542,404,933),'ferrule':(8,945,200,1016),
       'shoeL':(212,945,302,1016),'shoeR':(314,945,404,1016),'lip':(416,542,1016,594),
       'floor':(416,606,477,667),'brass':(489,606,738,748),'tongue':(750,606,838,696),
       'arc':(416,760,708,786),'pole':(850,606,1016,786),'board':(416,798,1016,1016),
       'endA':(750,708,793,786),'endB':(805,708,838,786),'under':(416,679,477,748)}
def blend(a,b,w):
    return {a:1-w,b:w}
def reducew(w):
    a=sorted(((n,x) for n,x in w.items() if x>1.e-6),key=lambda p:-p[1])[:4]
    return {n:x/sum(k for _,k in a) for n,x in a}
class Pattern:
    def __init__(self,name):
        self.name=name;self.P=[];self.W=[];self.T=[];self.U=[];self.tags=[]
    def vert(self,p,w):
        self.P.append(p); self.W.append({w:1.} if isinstance(w,str) else reducew(w))
        return len(self.P)-1
    def patch(self,name,f,uc,diag=0):
        x,y,r,b=areas[name]
        uv=np.asarray(uc)*[r-x,b-y]+[x,y]
        if len(f)==3:tr=[(0,1,2)]
        else:
            if not diag:
                a,c,e,g=(self.P[i] for i in f)
                diag=1 if length(e-a)<length(c-g) else 2
            tr=[(0,1,2),(2,3,0)] if diag==1 else [(1,2,3),(3,0,1)]
        for i in tr:
            self.T.append(tuple(f[k] for k in i))
            self.U.append(uv[list(i)]); self.tags.append(name)
    def band(self,name,a,b,v1,v2,start=0,skip=(),across=False,U=None):
        N=len(a)
        for j in range(N):
            i=(start+j)%N;l=(i+1)%N
            if i in skip:continue
            u1,u2=(j/N,(j+1)/N) if U is None else U[j:j+2]
            t=[[u1,v1],[u2,v1],[u2,v2],[u1,v2]]
            self.patch(name,[a[i],a[l],b[l],b[i]],np.array(t)[:,::-1] if across else t)
    def cap(self,name,row,p,w,center=(.5,.5),rx=.46,ry=.46):
        n=len(row);i=self.vert(p,w)
        u=[(center[0]+rx*cos(j*2*pi/n),center[1]+ry*sin(j*2*pi/n)) for j in range(n)]
        for j in range(n):self.patch(name,(i,row[j-1],row[j]),[center,u[j-1],u[j]])
    def finish(self):
        # Remove points inside cutouts, orient connected surfaces by adjacency & volume
        seen=np.unique(self.T);rev=np.zeros(len(self.P),int)
        rev[seen]=np.arange(len(seen))
        self.T=rev[np.array(self.T)]; self.U=np.array(self.U)
        self.P=np.array(self.P)[seen]
        self.W=np.array([[self.W[i].get(n,0) for n in bones] for i in seen])
        edge=defaultdict(list)
        for i,(a,b,c) in enumerate(self.T):
            for u,w in [(a,b),(b,c),(c,a)]:
                edge[min(u,w),max(u,w)].append((i,u<w))
        assert max(map(len,edge.values()))<=2
        adj=defaultdict(list)
        for e in edge.values():
            if len(e)==2:
                (i,a),(j,b)=e
                adj[i].append((j,a==b));adj[j].append((i,a==b))
        src={};self.shells=[]
        for i in range(len(self.T)):
            if i in src:continue
            src[i]=False;part=[i]
            for f in part:
                for g,s in adj[f]:
                    rev=src[f]^s
                    if g not in src:src[g]=rev;part.append(g)
                    else:assert src[g]==rev
            self.shells.append(len(part))
            A,B,C=self.P[self.T[part]].transpose(1,0,2)
            vol=(np.cross(A,B)*C).sum(1)@np.array([1-2*int(src[k]) for k in part])
            for k in part:
                if src[k]^(vol<0):
                    self.T[k]=self.T[k,::-1];self.U[k]=self.U[k,::-1]
        print(self.name,len(self.T),'shells',self.shells,'boundary',sum(len(e)<2 for e in edge.values()),'min edge',min(length(self.P[i]-self.P[j]) for i,j in edge))
        return self
    def skin(self,d):
        return np.einsum('ijk,ik->ij',(self.W@palette(d).reshape(len(bones),12)).reshape(-1,3,4),np.column_stack((self.P,np.ones(len(self.P)))))
# height, radius, depth, drift, UV baseline
sections=[
 (.042,.593,.46,.006,530),(.177,.555,.43,.017,500),(.35,.483,.389,.029,460),
 (.631,.401,.331,.035,397),(.89,.333,.274,.029,338),(1.14,.26,.223,.017,282),
 (1.30,.215,.184,0,246),(1.446,.182,.161,-.011,213),(1.571,.172,.15,-.021,186),
 (1.69,.173,.16,-.028,159),(1.817,.159,.17,-.044,130),(1.979,.174,.168,-.071,94),
 (2.145,.183,.148,-.096,55),(2.171,.204,.15,-.124,8)]
def armweight(z,k):return blend('chest','shoulder'+k,smooth((z-1.81)/.25))
def dressweight(z,t,j):
    if z<1.29:
        w=smooth((1.29-z)/1.22)
        q=abs(sin(t));side=smooth(q/.765)
        return {'hips':1-w,'gownL' if sin(t)>0 else 'gownR':w*side,'gownF' if cos(t)>0 else 'gownB':w*(1-side)}
    if z<1.62:return blend('hips','spine',smooth((z-1.29)/.27))
    if z<1.84:return blend('spine','chest',smooth((z-1.62)/.22))
    return {'chest':1}
def bow_radius(j,i,t):
    # carved godets broaden and drift as the apron meets the floor
    a=[-.024,.018,-.023,.035,-.023,.055,-.050,.045,.01,-.063,.042,.025,-.053,.036,-.009,.042,
       .016,-.036,.042,-.061,.041,.026,-.033,.036,.029,-.052,.046,-.033,.04,-.014,.024,-.017][j]
    return a*smooth((1.83-sections[i][0])/1.53)
def build():
    m=Pattern('body');T=[]
    for i,(z,w,d,yc,row) in enumerate(sections):
        rowlist=[]
        for j in range(32):
            t=(j-16)*pi/16
            s,c=sin(t),cos(t)
            g=smooth((1.65-z)/1.60)
            a=t+.056*sin(3*t+z*2)*g+.034*sin(5*t-1)*g
            off=bow_radius(j,i,t)
            x=(w+off)*sin(a)+.013*sin(z*4)*g
            y=yc-(d+off)*cos(a)
            zz=z-.025*s*s*s*s*s*s*smooth((z-1.69)/.375)*np.sign(s)
            zz+=.029*sin(4*a+z*3)*g+.013*sin(10*a+.5)*g
            if i<=3:
                align=smooth((.7-z)/.4)
                # Keep the bias cut of the pleats, restrain their depth at the moving edge
                x=mix(x,w*s,align*.88)
                y=mix(y,yc-(d+off*.58)*c,align*.8)
            if i==0:zz=(.054+.022*c+.014*sin(9*t)+.011*sin(14*t+1))*c*c+.009+.025*abs(c)
            if min(j,32-j)<=2 and i<12:
                y-=.019*(1-g*.5)
                if j in (2,30):y+=.024
            if i==12:
                zz+=.029*max(0,-c)**2-.063*max(0,c)**3
            if i==13:
                zz+=.031*max(0,-c)**1.5+.246*abs(s)**4
                y+=.108*abs(s)**(4 if c<0 else 9)-.014*c
                x+=.002
            if i in [10,11,12] and abs(s)>.90:
                k=abs(abs(j-16)-8)
                zz=[[1.902,1.918,1.962],[2.045]*3,[2.203,2.184,2.137]][i-10][k]-.024*np.sign(s)
                y=-.089-c*.209
                x=np.sign(s)*([.153,.164,.189][i-10]+.001*k*k)
            wt=dressweight(z,t,j)
            if i in [10,11,12]:
                q=smooth((abs(s)-.52)/.46)*[.05,.48,.58][i-10]
                wt=blend('chest','shoulder'+('L' if s>0 else 'R'),q)
                if i==12:wt['collar']=(.56+.34*max(0,-c)**3)*(1-q);wt['chest']-=wt['collar']
            if i==13:wt='collar'
            rowlist.append(m.vert(v(x,y,zz),wt))
        if i:m.band('robe',T[-1],rowlist,(sections[i-1][4]-8)/522,(row-8)/522,8,
                    [6,7,8,9,22,23,24,25] if i in [11,12] else [])
        T.append(rowlist)
    # Inside the high rolled collar and the two feet of its narrow bridge
    prev=T[-1]
    for i in range(2):
        a=[]
        for j,ix in enumerate(T[-1]):
            x,y,z=m.P[ix];s=sin((j-16)*pi/16);c=cos((j-16)*pi/16)
            p=v(x-.023*s,y+.023*c,z-.006) if not i else v(.127*s,-.115-.089*c,2.074-.026*c)
            a.append(m.vert(p,'collar' if not i else blend('chest','collar',.54)))
        m.band('lip',prev,a,[0,.22][i],[.22,1][i],0,[7,8,23,24] if i==0 else [])
        if not i:inner=a
        prev=a
    m.cap('floor',prev,v(0,-.12,2.018),'chest')
    left=[T[-1][j] for j in [9,8,7]]+[inner[j] for j in [7,8,9]]
    right=[T[-1][j] for j in [23,24,25]]+[inner[j] for j in [25,24,23]]
    prev=left
    for i in range(1,13):
        t=pi*i/12
        a=right if i==12 else []
        if not a:
            for j in range(6):
                north=[.68,1,.68,-.68,-1,-.68][j]; f=[-1,0,1,1,0,-1][j]
                drift=.016+.025*abs(cos(t))**6
                p=v(.005-(.193+north*.0135)*cos(t),-.150+.142*abs(cos(t))**1.52+drift*f,
                    2.407+(.1795+north*.0135)*sin(t)+.023*cos(t))
                a.append(m.vert(p,'collar'))
        m.band('arc',prev,a,(i-1)/12,i/12,across=True)
        prev=a
    # wrist crotch, sculpted as a Y junction
    saddle=[m.vert(grip+v(0,y,z),'pole') for y,z in [(.051,-.057),(.067,-.011),(.086,.028),(.077,.073),(.036,.072),(-.015,.061),(-.049,.015)]]
    rim=[None]*12
    for k,s in sides.items():
        # open boundary: medial, anterior, shoulder point, posterior
        def armid(i,j):return T[i][16+s*j]
        prev=[armid(i,j) for i,j in [(10,8),(10,7),(10,6),(11,6),(12,6),(12,7),(12,8),(12,9),(12,10),(11,10),(10,10),(10,9)]]
        socket=np.array([m.P[j] for j in prev])
        A,E=bones['arm'+k][1:]
        # Sculpt the sleeve head with an overhanging pressed return before the soft elbow
        rings=[(.086,.105,.126,27),(.132,.112,.12,51),(.158,.092,.102,62),(.237,.082,.093,87),
               (.373,.077,.085,129),(.475,.068,.074,161),(.549,.067,.065,186),(.624,.063,.069,208),
               (.737,.065,.074,244),(.883,.057,.066,292),(1.016,.047,.057,333),(1.106,.043,.048,362)]
        base=0
        for i,(di,w,d,end) in enumerate(rings):
            a=[]
            t=(di-.55)/.674
            cen=mix(A,E,di/.55) if t<0 else mix(E,grip,t)
            cen=cen+X*s*(.016*sin(pi*di/.55) if t<0 else .015*sin(t*pi))
            cen+=Y*(.038*sin(pi*di/.55) if t<0 else -.019*sin(t*pi))
            down=unit(mix(unit(E-A),unit(grip-E),smooth((di-.394)/.295)))
            front=unit(np.cross(s*X,down)*(-s))
            outward=unit(np.cross(down,front)*(-s))
            for j in range(12):
                th=j*pi/6
                u,l=-cos(th),sin(th)
                rad=1+.065*sin(5*th+di*5)+.038*sin(th*3-di*12)
                p=cen+rad*(w*u*outward+d*l*front)
                if i<4:
                    # bends around the acromion, then doubles back towards the armpit
                    center,radial,zy,zr,forward,deep=[(.211,.029,2.049,.153,-.098,.108),
                            (.249,.058,1.993,.141,-.109,.119),(.269,.065,1.939,.104,-.134,.109),
                            (.267,.072,1.855,.041,-.169,.094)][i]
                    px=center+radial*u+.009*l*l
                    p=v(s*px,forward-deep*l-.01*u,zy+zr*u+.026*l-.024*s)
                    if i==1:p+=v(s*.009,-.007,.018)*l*l
                    if i==2:p+=v(s*.011,-.006,.024)*l*l
                if i<5:
                    wt=blend('shoulder'+k,'arm'+k,[.14,.27,.43,.77,1][i])
                else:wt=blend('arm'+k,'fore'+k,smooth((di-.43)/.239))
                if i>8:
                    # Carry the wrist to the weapon driver (also allows extension under load)
                    wt=blend('fore'+k,'pole',.17*smooth((di-.77)/.32)+.36*smooth((di-1.037)/.115))
                a.append(m.vert(p,wt))
            m.band(k,prev,a,base/391,end/391)
            base=end;prev=a
        a=[]
        for j in range(12):
            if j>=9 or j<=3:
                id=saddle[(j+3)%12]
            else:
                u=-cos(j*pi/6); l=sin(j*pi/6)
                id=m.vert(grip+v(s*.062*u,-.052*l,-.020+.036*l),'pole')
            if 3<=j<=9:rim[(s*(j-3))%12]=id
            a.append(id)
        m.band(k,prev,a,base/391,1)
    prev=rim
    for z,r,dy,a,b in [(1.000,.055,0.,0,.58),(.944,.042,0.,.58,1)]:
        row=[m.vert(v(r*sin(j*pi/6),by+dy-r*cos(j*pi/6),z),'pole') for j in range(12)]
        m.band('ferrule',prev,row,a,b,6)
        prev=row
    # Hollow bronze, broad flared lip and central clapper
    def spin(name,bone,N,profile,level,u):
        prev=None
        for i,(r,z) in enumerate(profile):
            row=[]
            for j in range(N):
                t=(2*j/N-1)*pi
                p=pivot+v(r*sin(t),-r*cos(t),z*(.90 if name=="brass" else 1))
                row.append(m.vert(p,'collar' if name=='brass' and i==0 else bone))
            if prev is not None:m.band(name,prev,row,level[i-1],level[i])
            prev=row
        m.cap('under',row,pivot+Z*(profile[-1][1]*(.90 if name=='brass' else 1)+u),bone,(.50,.25 if name=='brass' else .77),.42,.18)
    spin('brass','bell',12,[(.024,.005),(.032,-.018),(.024,-.038),(.066,-.071),(.080,-.100),(.093,-.168),(.116,-.207),(.116,-.226),(.096,-.226),(.060,-.147)],
        [0,.066,.118,.205,.31,.50,.61,.675,.72,.875],.013)
    spin('tongue','clapper',7,[(.014,-.129),(.014,-.249),(.03,-.269),(.027,-.292),(.015,-.308)],[0,.43,.61,.76,.87],-.004)
    for k,s in sides.items():
        prev=None
        for i,(z,w,d,y0) in enumerate([(0,.083,.172,-.312),(.028,.09,.184,-.314),(.055,.079,.163,-.298),(.082,.052,.084,-.226)]):
            row=[]
            for j in range(8):
                t=j*pi/4
                row.append(m.vert(v(s*(.18-.023*cos(t))+w*sin(t),y0+d*cos(t),z),'foot'+k))
            if prev is not None:m.band('shoe'+k,prev,row,(i-1)*.181,i*.181)
            else:heelrow=row
            prev=row
        m.cap('shoe'+k,row,v(.18*s,-.221,.094),'foot'+k,(.22,.82),.209,.145)
        m.cap('shoe'+k,heelrow,v(.18*s,-.312,0),'foot'+k,(.78,.82),.209,.145)
    return m.finish(),tool()
def tool():
    m=Pattern('board')
    prev=None;rows=[]
    # YZ endgrain sections from underneath, along front, over crown and down back
    us=[0,.117,.15,.485,.525,.646,.684,.961,1]
    cross=[(.049,0),(-.052,0),(-.07,.022),(-.066,.279),(-.048,.30),(.048,.30),(.067,.278),(.07,.024)]
    xs=[-.95,-.926,-.79,-.067,.067,.626,.927,.95]
    for i,x in enumerate(xs):
        a=[];s=np.sign(x)
        for j,(y,z) in enumerate(cross):
            xx=x-.032*z/.3*s*abs(x)**4
            if i in [0,7]:
                y*=.72;z=.148+.87*(z-.148)
            elif i not in [3,4]:
                if z>.15:z-=[0,.015,.006,0,0,.006,.014,0][i]
                if z>.27 and j not in [4,5]:z-=.008*sin(i*3)
            a.append(m.vert(v(xx,y+by,z),'board'))
        rows.append(a)
        if prev is not None:m.band('board',prev,a,(xs[i-1]+.95)/1.9,(x+.95)/1.9,
                 skip=[4] if i==4 else [],across=True,U=us)
        prev=a
    for k,row,x in zip('AB',[rows[0],rows[-1]],[-1,1]):
        u=[(.5+m.P[n][1]*0+(m.P[n][1]-by)*8,1-m.P[n][2]/.30) for n in row]
        a=m.vert(v(.933*x,by,.15),'board')
        for i in range(8):m.patch('end'+k,[a,row[i-1],row[i]],[(.5,.5),u[i-1],u[i]])
    base=[rows[4][4],rows[4][5],rows[3][5],rows[3][4]]
    # Flat saddle with a rounded, swivelling pole heel. A turn does not wind the mesh up.
    seat=[m.vert(v(.047*sin(j*pi/4),by-.047*cos(j*pi/4),.343),'board') for j in range(8)]
    for j in range(4):
        i=j*2+1
        pa,pb=base[j],base[(j+1)%4]
        ma,mb,mc=(seat[(i+k)%8] for k in range(3))
        u=j*.25
        for f in [(pa,ma,mb),(pa,mb,pb),(pb,mb,mc)]:
            uv={pa:[u,1],pb:[u+.25,1],ma:[u,.915],mb:[u+.125,.915],mc:[u+.25,.915]}
            m.patch('pole',f,[uv[e] for e in f])
    m.cap('pole',seat,v(0,by,.343),'board',(.24,.796),.193,.054)
    prev=None
    for z,r,q in [(.348,.018,.682),(.368,.038,.645),(.409,.043,.575)]:
        row=[m.vert(v(r*sin(j*pi/3),by-r*cos(j*pi/3),z),'pole') for j in range(6)]
        if prev is None:m.cap('pole',row,v(0,by,.3435),'pole',(.76,.796),.193,.054)
        else:m.band('pole',prev,row,level,q,3)
        prev=row;level=q
    ring=[m.vert(v(.042*sin(j*pi/6),by-.042*cos(j*pi/6),.944),'pole') for j in range(12)]
    for j in range(6):
        pa,pb=prev[(j+3)%6],prev[(j+4)%6]
        ma,mb,mc=(ring[(2*j+6+k)%12] for k in range(3))
        for f in [(pa,ma,mb),(pa,mb,pb),(pb,mb,mc)]:
            uv={pa:[j/6,level],pb:[(j+1)/6,level],ma:[j/6,0],mb:[(j+.5)/6,0],mc:[(j+1)/6,0]}
            m.patch('pole',f,[uv[e] for e in f])
    return m.finish()
if __name__=='__main__':build()
