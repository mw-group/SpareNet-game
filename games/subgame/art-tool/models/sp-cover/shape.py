import numpy as np
from math import pi,sin,cos,sqrt,atan2,exp,hypot
from collections import defaultdict
tau=2*pi
models={}
charts={}
def rect(key,w,h):
    if key in charts: assert charts[key]==(w,h)
    charts[key]=(w,h)
    return key

class Model:
    def __init__(self,name,budget):
        models[name]=self
        self.name=name; self.limit=budget
        self.v=[];self.f=[];self.maps=[];self.attr=[]
    def vertex(self,p,*a):
        self.attr.append([*a]+[0]*(4-len(a)))
        self.v.append(tuple(p))
        return len(self.v)-1
    def face(self,key,vs,uv):
        if len(vs)==4:
            a,b,c,d=[self.v[k] for k in vs]
            if sum((x-y)**2 for x,y in zip(a,c))>sum((x-y)**2 for x,y in zip(b,d))*1.04:
                vs=vs[1:]+vs[:1];uv=uv[1:]+uv[:1]
        for i in range(1,len(vs)-1):
            self.f.append((vs[0],vs[i],vs[i+1]))
            self.maps.append((key,tuple((round(float(u),8),round(float(v),8)) for u,v in (uv[0],uv[i],uv[i+1]))))
    def join(self,key,ring,ring2,v0,v1,us=None,closed=True):
        n=len(ring)
        if us is None: us=np.linspace(0,1,n+int(closed))
        for i in range(n-1+int(closed)):
            j=(i+1)%n
            self.face(key,[ring[i],ring[j],ring2[j],ring2[i]],[(us[i],v0),(us[i+1],v0),(us[i+1],v1),(us[i],v1)])
    def planar(self,key,f,func):
        self.face(key,f,[func(*self.v[i]) for i in f])
    def cap(self,key,ring,p,func,*a):
        k=self.vertex(p,*a)
        for i in range(len(ring)):
            self.planar(key,[ring[i-1],ring[i],k],func)
    def finish(self):
        v=np.array(self.v,float)
        faces=self.f
        edges=defaultdict(list)
        for i,(a,b,c) in enumerate(faces):
            for u,w in ((a,b),(b,c),(c,a)): edges[tuple(sorted((u,w)))].append((i,u<w))
        adj=defaultdict(list); border=set()
        for (u,w),ff in edges.items():
            if len(ff)==1: border.update([u,w]);continue
            assert len(ff)==2,(self.name,(u,w),ff)
            (i,a),(j,b)=ff
            adj[i].append((j,a==b));adj[j].append((i,a==b))
        assert set(sum((list(f) for f in faces),[]))==set(range(len(v))),self.name
        flipped={};self.shells=0
        for seed in range(len(faces)):
            if seed in flipped:continue
            q=[seed];flipped[seed]=False;self.shells+=1
            for i in q:
                for j,flip in adj[i]:
                    ff=flipped[i]^flip
                    if j in flipped:assert flipped[j]==ff
                    else:flipped[j]=ff;q.append(j)
            tri=v[[faces[i] for i in q]]
            vol=(np.array([1-2*flipped[i] for i in q])*np.linalg.det(tri)).sum()
            for i in q:
                if flipped[i]^(vol<0):
                    faces[i]=faces[i][::-1]
                    k,uv=self.maps[i];self.maps[i]=k,uv[::-1]
        self.v=v;self.attr=np.array(self.attr)
        a,b,c=v[np.array(faces)].transpose(1,0,2)
        fn=np.cross(b-a,c-a)
        ar=np.linalg.norm(fn,axis=1)
        normals=fn/ar[:,None]
        self.n=np.zeros_like(v)
        for j in range(3):
            u,w=(b-a),(c-a)
            ang=np.arctan2(ar,(u*w).sum(axis=1))
            np.add.at(self.n,np.array(faces)[:,j],normals*ang[:,None])
            a,b,c=b,c,a
        self.n/=np.maximum(.00001,np.linalg.norm(self.n,axis=1)[:,None])
        self.min_edge=min(np.linalg.norm(v[a]-v[b]) for a,b in edges)
        self.size=v.max(0)-v.min(0);self.size[2]=v[:,2].max()
        print(self.name,len(faces),'/',self.limit, self.shells,'shells',self.size.round(3),'min edge',round(self.min_edge,4),'area',round(ar.min(),6),'border',len(border),v[list(border),2].max(),flush=True)
        assert len(faces)<=self.limit
        assert np.allclose(v[list(border),2],-.1)

def walls(kind):
    high=kind=='high'; L=kind=='corner';low=kind=='low'
    m=Model('wall-'+kind,900 if high else (800 if L else 700))
    length=2.4 if not L else 2.324
    # Distance along the centre of the wall, from one hand-rounded end to the other
    if low:
        ss=[0,.107,.26,.46,.6,.673,.708,.75,.872,1.20,1.50,1.65,1.686,1.72,1.78,1.984,2.151,2.286,2.4]
        zz=[-.1,.035,.127,.243,.355,.474,.70,.769]
    if high:
        ss=[0,.114,.378,.62,.735,.852,.965,1.08,1.2,1.32,1.435,1.548,1.67,1.8,2.,2.288,2.4]
        zz=[-.1,.05,.165,.326,.672,.816,.924,1.038,1.152,1.26,1.437]
    if L:
        ss=[0,.112,.341,.625,.818,.932,1.022,1.115,1.208,1.301,1.392,1.506,1.695,1.864,2.069,2.213,length]
        zz=[-.1,.045,.121,.24,.351,.482,.584,.655,.737,.78]
    n=len(ss)-1;h=len(zz)-1
    H=1.5 if high else .8
    key=rect(kind+'side',296 if not L else 302,185 if high else 101)
    # smooth bend with generous radii on both skins
    def pos(s,d,z):
        if not L:return s-length*.5,d,z
        r=.34; offset=(length-r*pi/2)/2
        cx=-.5+r;cy=.5-r
        if s<offset:return cx-r+d,cy+s-offset,z
        if s>length-offset:return cx+s-length+offset,cy+r-d,z
        a=(s-offset)/r
        return cx-(r-d)*cos(a),cy+(r-d)*sin(a),z
    def crown(s):
        bump=.020*sin(s*9+1)+.015*cos(s*14.8)+.017*sin(s*24.9)
        if low:
            bump-=.238*min(1,max(0,min((s-.672)/.078,(1.72-s)/.07)))
            if .7<s<.748 or 1.653<s<1.693:bump-=.012
        return H-.075+bump
    def wallpt(i,j,t):
        s=ss[i]; z=zz[j];edge=i in (0,n)
        if high:
            if 6<=i<=10 and 5<=j<=9 and max(abs(i-8),abs(j-7))==2:
                a=atan2(j-7,i-8)
                s=1.2+.251*cos(a);z=1.038+.251*sin(a)
            elif j==h:z=crown(s)
        else:
            if j==h:z=crown(s)
            elif j==h-1:z=crown(s)-(.076 if not L else .056)
            elif L and j==h-2:z=crown(s)-.109
            elif L and j==h-3:z=crown(s)-.16
            elif low and j>=5:
                z=min(z,crown(s)-(.107 if j==6 else .165))
        if j>0 and j<h-1 and not (L and j>=h-3):
            z+=.011*sin(s*8+j*2)+.005*cos(16*s-2.6*j+t)
            if low and j>=4 and .712<=s<=1.67:
                z=[.295,.342,.398][j-4]+.006*sin(s*8)
        if j==h and edge:z-=.026
        if edge:
            s+= (1 if not i else -1)*(.055+.009*cos(9*z)+.004*(j==h))
        elif low and j==h-1:
            if i in (5,6):s-=.031
            if i in (12,13):s+=.029
        if j>0 and not edge and not (high and abs(i-8)<=2 and 5<=j<=9):
            s+=.008*sin(s*11+z*14)
        d=.221+.009*sin(s*6+z*6+t)+.006*cos(s*16-5*z+t)
        if j==0:d=.249
        if j==1:d=.246+.009*cos(14*s+t)
        if j==h:d=.162+.018*cos(s*19+t)
        if j==h-1:d=.237+.018*cos(s*13+t)
        if j in ([3,4,7] if high else [3,5]):d-=.024
        if low and j==5 and (s>.71 and s<1.687):d+=.016
        if edge:d-=.052
        if high and 6<=i<=10 and 5<=j<=9:d=.203
        return s,d*t,z
    sides=[];data={}
    for t in [-1,1]:
        grid={}
        for i in range(n+1):
            for j in range(h+1):
                if high and abs(i-8)<2 and abs(j-7)<2:continue
                s,d,z=wallpt(i,j,t)
                grid[i,j]=k=m.vertex(pos(s,d,z),s,d,crown(s),j-h)
                data[k]=(s,d,z)
        sides.append(grid)
        side=rect(kind+str(t),*charts[key])
        for i in range(n):
            for j in range(h):
                p=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
                if any(q not in grid for q in p):continue
                f=[grid[q] for q in p]
                m.face(side,f,[(0 if q[0]==0 else 1 if q[0]==n else data[k][0]/length,(data[k][2]+.1)/(H+.1)) for q,k in zip(p,f)])
    charts.pop(key)
    for end in (0,n):
        key=rect(kind+'end'+str(end),55,164 if high else 92)
        rings=[]
        for t in range(4):
            if t in (0,3):
                rings.append([sides[t//3][end,j] for j in range(h+1)]);continue
            line=[]
            for j in range(h+1):
                s,d,z=data[sides[0][end,j]]
                s-= (1 if not end else -1)*(.055 if j!=h else .036)
                d*=.40 if t==1 else -.4
                if j==h:z+=.009
                k=m.vertex(pos(s,d,z),s,d,crown(s),j-h)
                line.append(k);data[k]=s,d,z
            rings.append(line)
        for i in range(3):
            for j in range(h):
                f=[rings[i][j],rings[i][j+1],rings[i+1][j+1],rings[i+1][j]]
                m.face(key,f,[(u/3,(data[k][2]+.1)/(H+.1)) for u,k in zip((i,i,i+1,i+1),f)])
        data['end'+str(end)]=[row[-1] for row in rings]
    key=rect(kind+'top',53,277)
    top=[]
    for i in range(n+1):
        if i in (0,n):top.append(data['end'+str(i)]);continue
        row=[sides[0][i,h]]
        for t in (-1,1):
            s=ss[i];d=t*.068
            z=crown(s)+.042+.008*sin(s*18+t)
            k=m.vertex(pos(s,d,z),s,d,crown(s),1)
            row.append(k);data[k]=(s,d,z)
        top.append(row+[sides[1][i,h]])
    ls=[0]+list(np.cumsum([hypot(ss[i]-ss[i-1],crown(ss[i])-crown(ss[i-1])) for i in range(1,n+1)]))
    for i in range(n):
        m.join(key,top[i],top[i+1],ls[i]/ls[-1],ls[i+1]/ls[-1],closed=False)
    if high:
        key=rect('window',183,64)
        path=[(i,j) for i,j in sides[0] if max(abs(i-8),abs(j-7))==2]
        path.sort(key=lambda p:atan2(p[1]-7,p[0]-8))
        for l,(d,r) in enumerate([(-1,0),(-.154,.195),(.154,.195),(1,0)]):
            ring=[]
            for i,j in path:
                a=atan2(j-7,i-8)
                if r:
                    s=1.2+r*cos(a);z=1.038+r*sin(a)
                    ring.append(m.vertex(pos(s,d,z),s,d,crown(s),-5))
                else:ring.append(sides[int(d>0)][i,j])
            if l:m.join(key,prev,ring,[0,.17,.83][l-1],[.17,.83,1][l-1])
            prev=ring
    m.finish()

# Five tilted courses of broken masonry, smoothed into a shared snow bank
chips=[(-.955,.015,.116,.206,.193,.175,.21,-.09),
       (-.571,-.023,.170,.225,.179,.188,-.30,.16),
       (-.155,.036,.251,.251,.191,.205,.31,-.16),
       (.302,-.021,.194,.242,.168,.179,-.27,-.19),
       (.705,.019,.132,.19,.201,.153,.19,.14),
       (1.005,-.027,.082,.142,.186,.143,-.36,-.13)]
def chip_fields(x,y,z):
    all=[]
    for u,v,h,a,b,c,tilt,rot in chips:
        p=(x-u)*cos(rot)+(y-v)*sin(rot)
        q=-(x-u)*sin(rot)+(y-v)*cos(rot)
        r=(z-h)*cos(tilt)-p*sin(tilt)
        t=(z-h)*sin(tilt)+p*cos(tilt)
        dx=abs(t)-a+.072;dy=abs(q)-b+.072;dz=abs(r)-c+.072
        dist=np.sqrt(np.maximum(0,dx)**2+np.maximum(0,dy)**2+np.maximum(0,dz)**2)-.072+np.minimum(np.maximum(np.maximum(dx,dy),dz),0)
        all.append(dist)
    return np.stack(all,axis=-1)

def broken():
    m=Model('wall-broken',500)
    key=rect('rubble',310,131)
    xs=[-1.196,-1.115,-1.05,-.91,-.779,-.714,-.601,-.47,-.369,-.311,-.22,-.033,.024,.094,.19,.342,.47,.531,.607,.722,.827,.893,1,1.11,1.196]
    for i,x in enumerate(xs):
        for j in range(11):
            t=(j-5)/5
            sy=1 if t>0 else -1
            a=t*pi/2
            aa=sin(a);bb=cos(a)
            xx=x+.026*sin(6*x+3*t)+.015*t*cos(17*x)
            xx=xx*(1-.055*t**6)
            base=.055+.026*sin(13*xx+t*4)
            if j in (0,10) or i in (0,24):
                y=sin(t*1.54)*(.248+.013*cos(13*x+t))*(1-.24*(x/1.2)**6)
                z=-.1
                if i in (0,24):xx=x*(1-.063*t**4)
            elif j in (1,9):
                y=sy*(.229+.017*cos(15*xx+3*t))*(1-.21*(x/1.2)**6)
                z=.026+.024*cos(11*xx+2*t)
            else:
                r=np.linspace(.055,.598,160)
                Y=aa*r;Z=bb*r*1.15+base*.57
                distances=chip_fields(xx,Y,Z)
                offset=np.min(distances,axis=-1)
                final=np.flatnonzero(offset<0)
                k=final[-1] if len(final) else 0
                y=Y[k];z=Z[k]+.007*sin(xx*21+t*14)
                y=sy*min(abs(y),.201+.017*cos(12*xx+t))
                if j==5:y=0
            k=m.vertex((xx,y,z))
            if i and j:
                f=[k-12,k-1,k,k-11]
                coords=[(u/24,v/10) for u,v in ((i-1,j-1),(i,j-1),(i,j),(i-1,j))]
                if sum(m.v[q][2]==-.1 for q in f)==3:
                    v=next(jj for jj,q in enumerate(f) if m.v[q][2]!=-.1)
                    which=[(v+b)%4 for b in [0,1,3]]
                    m.face(key,[f[w] for w in which],[coords[w] for w in which])
                else:m.face(key,f,coords)
    ids=sorted(set(q for tri in m.f for q in tri))
    lut={q:i for i,q in enumerate(ids)}
    m.v=[m.v[q] for q in ids];m.attr=[m.attr[q] for q in ids]
    m.f=[tuple(lut[q] for q in tri) for tri in m.f]
    m.v=[(x,y,z*.4/max(k[2] for k in m.v) if z>0 else z) for x,y,z in m.v]
    m.finish()

def snowman():
    m=Model('snowman',1400)
    # Every loop runs from back, around left to front. Cap, pail and scarf share transition loops.
    # height radius x-centre tilt in X wave chart
    rows=[
    (-.10,.408,0,0,0),(.020,.441,0,0,.012),(.080,.394,0,0,.021),
    (.208,.451,-.005,.00,.007),(.355,.457,-.01,0,.006),(.488,.415,-.014,0,.006),
    (.596,.335,-.015,.013,.006),
    (.624,.312,-.012,.016,.013),(.657,.377,-.012,.014,.022),
    (.737,.389,-.014,.019,.018),(.806,.352,-.014,.025,.013),
    (.844,.314,-.01,.031,.007),(.896,.354,0,.04,.003),
    (.979,.379,.005,.046,0),(1.095,.363,.01,.056,0),
    (1.207,.319,.017,.066,0),(1.271,.292,.02,.085,0),
    (1.28,.325,.018,.086,0),(1.327,.313,.007,.083,0),
    (1.326,.283,.007,.076,0),(1.483,.233,-.039,.065,0),
    (1.509,.258,-.042,.066,.019),(1.548,.245,-.05,.064,.009),
    (1.566,.193,-.055,.051,.006),(1.574,.119,-.061,.032,.003)]
    N=20
    R=[]
    spans=[(0,7,rect('belly',390,141)),(7,11,rect('scarf',456,71)),(11,16,rect('face',528,143)),(16,21,rect('hat',357,91)),(21,24,rect('frost',232,41))]
    for l,(z,r,c,tilt,w) in enumerate(rows):
        ring=[]
        for i in range(N):
            a=(i/N-.5)*tau
            f=.65*sin(a*3+.3)+.34*sin(5*a-.9)
            rho=r+(.009*sin(a*3+z*5)+.004*cos(a*6-z*2))*(l<16)
            if l in (1,2):rho+=.022*cos(a*7)
            x=c+rho*sin(a); y=-rho*cos(a)
            zz=z+tilt*sin(a)+w*f
            if l in (1,2):zz+=.021*cos(7*a+.5)
            if l in (7,8,9,10,11):zz+=.032*exp(-((a-.69)/.37)**2)
            if l==21:zz-=.0266*(.5+.5*cos(6*a))**3
            ring.append(m.vertex((x,y,zz),l))
        R.append(ring)
    for first,last,key in spans:
        vs=[0]+list(np.cumsum([hypot(rows[j][0]-rows[j-1][0],rows[j][1]-rows[j-1][1]) for j in range(first+1,last+1)]))
        for j in range(first,last):
            for i in range(N):
                if (j in (5,) and i in (5,14)) or (j==8 and i in (11,12)) or (j==13 and i in (9,10)):continue
                ip=(i+1)%N
                m.face(key,[R[j][i],R[j][ip],R[j+1][ip],R[j+1][i]],[(u/N,vs[v-first]/vs[-1]) for u,v in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))])
    m.cap(rect('frostcap',43,43),R[-1],(-.06,0,1.584),lambda x,y,z:((x+.061)/.254+.5,y/.25+.5),25)
    # Six-edge carrot socket
    base=R[13][9:12]+R[14][9:12][::-1]
    for i,k in enumerate(base):
        angle=(i/6-.41666667)*tau
        m.v[k]=(.008+.092*cos(angle),-.367+.009*abs(cos(angle)),1.036+.083*sin(angle))
    nose=rect('nose',80,70)
    for j,(x,y,z,r) in enumerate([(.008,-.401,1.035,.059),(.036,-.462,1.036,.052),(.080,-.535,1.055,.033),(.094,-.563,1.068,.022)]):
        ring=[]
        steps=[12,12,6,6][j]
        for i in range(steps):
            a=tau*i/steps-pi*5/6
            ring.append(m.vertex((x+r*cos(a),y+r*(.45*cos(a)+.29*sin(a)),z+r*sin(a)),j))
        v0=[0,.18,.53,.89][j];v1=[.18,.53,.89,.97][j]
        if len(base)==steps:
            m.join(nose,base,ring,v0,v1)
        else:
            small,big=(base,ring) if j==0 else (ring,base)
            start,end=(v0,v1) if j==0 else (v1,v0)
            for i in range(6):
                u=i/6
                id0,id1=small[i],small[(i+1)%6]
                k0,k1,k2=big[2*i],big[2*i+1],big[(2*i+2)%12]
                m.face(nose,[id0,k0,k1],[(u,start),(u,end),(u+1/12,end)])
                m.face(nose,[id0,k1,id1],[(u,start),(u+1/12,end),(u+1/6,start)])
                m.face(nose,[id1,k1,k2],[(u+1/6,start),(u+1/12,end),(u+1/6,end)])
        base=ring
    tip=m.vertex((.103,-.583,1.076),4)
    for i in range(6):m.face(nose,[base[i],base[(i+1)%6],tip],[(i/6,.97),((i+1)/6,.97),((i+.5)/6,1)])
    # Grow a branched twig out of an opening on each shoulder
    for side,i in ((-1,5),(1,14)):
        def twig(u,v,h):
            return (side*u,v-.071,h+(.027 if side==1 else 0))
        prev=[R[5][i],R[5][i+1],R[6][i+1],R[6][i]]
        if side==1:prev=[prev[j] for j in (1,0,3,2)]
        key=rect('twig'+str(side),52,76)
        def branch(p,r,b=.65):
            return [m.vertex(twig(p[0]+a*r*b,p[1]+d*r,p[2]-a*r*sqrt(1-b*b)),1) for a,d in [(1,1),(1,-1),(-1,-1),(-1,1)]]
        for j,(x,y,z,r) in enumerate([(.406,.014,.565,.024),(.453,.004,.638,.022),(.476,0,.698,.021),(.472,.006,.775,.018),(.468,.01,.799,.015)]):
            ring=branch((x,y,z),r,.84 if j<3 else .998)
            if j==2:
                tab=[prev[0],prev[1],ring[1],ring[0]]
                for k in (1,2,3):
                    m.face(key,[prev[k],prev[(k+1)%4],ring[(k+1)%4],ring[k]],[(k/4,.38),((k+1)/4,.38),((k+1)/4,.61),(k/4,.61)])
            else:m.join(key,prev,ring,[0,.15,.38,.61,.8][j],[.15,.38,.61,.8,.89][j])
            prev=ring
        m.face(key,ring,[(0,.89),(.25,.89),(.25,1),(0,1)])
        key=rect('fork'+str(side),41,36)
        for j,(x,y,z,r) in enumerate([(.523,-.004,.691,.019),(.549,-.012,.713,.016),(.566,-.011,.732,.012)]):
            ring=branch((x,y,z),r,.52)
            m.join(key,tab,ring,[0,.44,.74][j],[.44,.74,.89][j])
            tab=ring
        m.face(key,ring,[(0,.89),(.25,.89),(.25,1),(0,1)])
    # Folded end of the scarf stands free from the chest
    prev=R[8][11:14]+R[9][11:14][::-1]
    key=rect('tail',138,119)
    for j,(a,r,z,w,th,b) in enumerate([
        (.622,.43,.698,.106,.035,1.05),(.64,.456,.625,.106,.036,.37),
        (.685,.494,.544,.105,.039,.32),(.73,.523,.424,.111,.037,.14),(.77,.538,.383,.104,.032,.11),(.784,.54,.315,.101,.028,.02)]):
        ring=[]
        for u,d in [(-1,-1),(0,-1),(1,-1),(1,1),(0,1),(-1,1)]:
            rr=r+th*d*cos(b)-u*u*.013
            x=rr*sin(a)+u*w*cos(a)-.015
            y=-rr*cos(a)+u*w*sin(a)
            ring.append(m.vertex((x,y,z+th*d*sin(b)+u*.022+.009*(u==0)),j))
        m.join(key,prev,ring,[0,.13,.32,.51,.77,.86][j],[.13,.32,.51,.77,.86,.97][j],[0,.2,.4,.5,.7,.9,1])
        prev=ring
    m.face(key,[prev[i] for i in (0,1,4,5)],[(0,.97),(.2,.97),(.2,1),(0,1)])
    m.face(key,[prev[i] for i in (1,2,3,4)],[(.2,.97),(.4,.97),(.4,1),(.2,1)])
    # Make the body and cheeks plump, keeping the fork tips inside the gameplay width.
    def plush(x,y,z):
        full=.078*exp(-((z-.23)/.51)**4)+.072*exp(-((z-.98)/.30)**4)
        w=1+full*min(1,max(0,(.555-abs(x))/.102))
        return (x*w,y*(1+full*.57),z)
    m.v=[plush(*p) for p in m.v]
    m.finish()

def bale():
    m=Model('hay',500)
    key=rect('straw',455,165)
    n=24;lines=[]
    # Snow sags past the tightly wound straw in little flutes
    for j,(y,r) in enumerate([(-.594,.451),(-.568,.542),(-.483,.611),(-.343,.628),(-.17,.639),(.045,.635),(.237,.641),(.379,.622),(.504,.603),(.565,.532),(.59,.45)]):
        ring=[]
        for i in range(n):
            a=(i/n-.5)*tau
            rr=r+.011*cos(5*a+y*4)+.009*sin(9*a+y*7)
            rise=max(0,(cos(a)-.15)/.85)
            drip=.08*(.5+.5*sin(y*15+a*2)+.33*cos(y*31-a*5))**2
            x=rr*sin(a);z=.484+rr*cos(a)+.07*rise
            yy=y+(1 if y>0 else -1)*(.013*cos(4*a)+.012*sin(7*a))*(1-rise)
            if i in (7,17):
                z=.74-.7*drip
                x*=1.032
            if i in (8,16):
                z=.825-.32*drip
                x*=1.072
            if z<.11:z=.068+.032*sin(6*y+4*a)
            if i in (0,1,2,22,23):
                z=-.1
                x=.338*sin(a)/.5
                if j in (0,10):x*=.84
            if j in (0,10) and rise>.1:
                z-=.06*(1+sin(a*8+j))
                yy+=(-1 if y<0 else 1)*.027
            ring.append(m.vertex((x,yy,z),j,i))
        lines.append(ring)
    for j in range(10):
        for i in range(2,22):
            f=[lines[b][a] for a,b in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]]
            m.face(key,f,[((a-2)/20,b/10) for a,b in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))])
    for j in (0,10):
        key=rect('twist'+str(j),180,166)
        m.cap(key,lines[j],(.01,-.593 if j==0 else .591,.48),lambda x,y,z:(.5+x/1.04,(z+.11)/1.22),j,12)
    unused=set(range(len(m.v)))-set(i for f in m.f for i in f)
    keep=[i for i in range(len(m.v)) if i not in unused];idx={k:i for i,k in enumerate(keep)}
    m.v=[m.v[i] for i in keep];m.attr=[m.attr[i] for i in keep]
    m.f=[tuple(idx[i] for i in f) for f in m.f]
    m.finish()

woodcenters=[(-.741+.494*i,.137) for i in range(4)]+[(-.494+.494*i,.563) for i in range(3)]
def timber():
    m=Model('logs',900)
    contour=[]
    for side in (-1,1):
        key=rect('cuts'+str(side),344,161)
        def mapping(x,y,z): return x/2.06+.5,(z+.105)/.955
        outer={};boundary={}
        for l,(u,z) in enumerate(woodcenters):
            inn=[];out=[]
            depth=.38+.011*cos(l*14+side*8)
            for i in range(12):
                a=i*pi/6
                r=.19+.009*sin(3*a+l*4+side*2)
                inn.append(m.vertex((u+r*cos(a),side*(depth+.006*sin(a*3+l)),z+r*sin(a)),1,l))
                dx=cos(a); dz=sin(a)
                # share the six contact points and three-way junctions
                hrad=.247/(cos(pi/6) if i%2 else 1)
                x0=u+hrad*dx;z0=z+hrad*dz
                idx=(round(x0,2),round(z0,2))
                if idx not in outer:
                    touch=sum(hypot(x0-s,z0-t)<.29 for s,t in woodcenters)
                    rr=hrad if touch>1 else .246+.008*cos(a*4+l)
                    x=u+rr*dx; zz=z+rr*dz
                    y=.316
                    if touch>1:y-=.033
                    if l<4 and 7<=i<=11:zz=-.1
                    if zz>.61:
                        y=.35+.016*sin(24*x)
                        zz+=.007*cos(x*17)
                    outer[idx]=m.vertex((x,side*y,zz),0,l)
                out.append(outer[idx])
            m.cap(key,inn,(u,side*depth,z),mapping,1,l)
            for i in range(12):
                a,b=out[i-1],out[i]
                if (b,a) in boundary:boundary.pop((b,a))
                else:boundary[a,b]=1
                m.planar(key,[a,b,inn[i],inn[i-1]],mapping)
        # The only exposed bark follows the silhouette of the entire bundle
        border={a:b for a,b in boundary if m.v[a][2]>-.099 or m.v[b][2]>-.099}
        # a small reverse facet under each log is omitted with the rest of the buried underside
        start=max((a for a in border if a not in border.values()),key=lambda a:m.v[a][0])
        chain=[start]
        while chain[-1] in border:chain.append(border[chain[-1]])
        contour.append(chain)
    print('log contour',len(contour[0]),len(border))
    key=rect('bark',443,113)
    rings=[contour[0]]
    for j in range(1,5):
        row=[]
        for i,k in enumerate(contour[0]):
            x,_,z=m.v[k];y=(j-2.5)*.136
            if z>-.09:
                x+=.008*cos(y*16+12*z)
                z+=.014*sin(y*13+x*7)+.008*cos(x*15-y*6)
                if z>.6:z+=.014
            row.append(m.vertex((x,y,z),0,0))
        rings.append(row)
    rings.append(contour[1])
    u=[0]+list(np.cumsum([np.linalg.norm(np.subtract(m.v[a],m.v[b])) for a,b in zip(rings[0],rings[0][1:])]))
    for j in range(len(rings)-1):
        m.join(key,rings[j],rings[j+1],j/5,(j+1)/5,np.array(u)/u[-1],False)
    m.v=[(x,y,z*.942 if z>0 else z) for x,y,z in m.v]
    m.finish()

market=[(-.341,.235,.335,.285,-.08,.635),(-.166,-.341,.259,.207,.075,.393),(.388,.087,.31,.31,-.2,.535)]
def produce():
    m=Model('crates',700)
    for l,(cx,cy,w,h,ang,high) in enumerate(market):
        def pt(x,y,z):return (cx+cos(ang)*x-sin(ang)*y,cy+sin(ang)*x+cos(ang)*y,z)
        barrel=l==2
        if barrel:
            border=[(cos(pi*i/6-pi*.75),sin(pi*i/6-pi*.75)) for i in range(12)]
            rows=[(-.1,.91),(.068,.977),(.243,1),(.441,.96),(.509,.91),(.535,.87),(.535,.785)]
        else:
            border=[(-.88,-1),(.88,-1),(1,-.86),(1,.86),(.88,1),(-.88,1),(-1,.86),(-1,-.86)]
            rows=[(-.1,.98),(.086,1),(high-.113,.975),(high-.087,1),(high-.019,1),(high,.943),(high,.813)]
        key=rect('tub' if barrel else 'box'+str(l),307 if not l else 264,113 if not l else 96)
        us=[0]+list(np.cumsum([hypot((x-u)*w,(y-v)*h) for (x,y),(u,v) in zip(border,border[1:]+border[:1])]))
        us=np.array(us)/us[-1]
        vrows=[0,.167,.615,.696,.817,.891,1] if not barrel else [0,.21,.454,.68,.793,.883,1]
        for j,(z,r) in enumerate(rows):
            ring=[m.vertex(pt(x*w*r,y*h*r,z),x,y,j,l) for x,y in border]
            if j:m.join(key,prev,ring,vrows[j-1],vrows[j],us)
            prev=ring
        key=rect('crop'+str(l),125,122)
        def top(f):m.face(key,f,[(.5+.477*m.attr[k][0],.5+.477*m.attr[k][1]) for k in f])
        # Every mound of mandarins shares a continuous valley with the next
        def fruit(x,y,z,path,n,r):
            ring=[]
            for i in range(n):
                a=i*tau/n+.21
                xx=x+r*cos(a)/w;yy=y+r*sin(a)/h
                ring.append(m.vertex(pt(xx*w,yy*h,z-r*.515),xx/.813,yy/.813,1,l))
            mid=m.vertex(pt(x*w+.006,y*h-.009,z),x/.813,y/.813,1,l)
            inner=[]
            for i in range(5):
                aa=i*tau/5+.21
                xx=x+r*.54*cos(aa)/w;yy=y+r*.54*sin(aa)/h
                inner.append(m.vertex(pt(xx*w,yy*h,z-r*.103),xx/.813,yy/.813,1,l))
            for i in range(5):top([inner[i-1],inner[i],mid])
            events=sorted([((i-.5)/5,0,i) for i in range(5)]+[((i-.5)/n,1,i) for i in range(n)])
            u=v=-1
            for a,j,i in events:
                if j==0:top([inner[u],inner[i],ring[v]]);u=i
                else:top([ring[v],ring[i],inner[u]]);v=i
            # Stitch in angular order between two convex rings
            def theta(k):
                p=m.v[k];return (atan2(p[1]-cy-sin(ang)*x*w-cos(ang)*y*h,p[0]-cx-cos(ang)*x*w+sin(ang)*y*h)-ang)%tau
            path=sorted(path,key=theta)
            def mid_angle(v,i):
                return (theta(v[i])-((theta(v[i])-theta(v[i-1]))%tau)*.5)%tau
            e=sorted([(mid_angle(path,i),0,i) for i in range(len(path))]+[(mid_angle(ring,i),1,i) for i in range(n)])
            u,v=[[i for a,j,i in e if j==k][-1] for k in range(2)]
            for a,j,i in e:
                if j==0:top([path[u],path[i],ring[v]]);u=i
                else:top([ring[v],ring[i],path[u]]);v=i
        if not barrel:
            mid=m.vertex(pt(0,0,high+.042),0,0,0,l)
            ends=[]
            for i in range(4):
                x,y=[(0,-.77),(.77,0),(0,.77),(-.77,0)][i]
                k=m.vertex(pt(x*w,y*h,high-.01),x/.813,y/.813,0,l)
                top([prev[i*2],prev[i*2+1],k]);ends.append(k)
            for i,(x,y) in enumerate([(-1,-1),(1,-1),(1,1),(-1,1)]):
                path=[mid,ends[i-1],prev[2*i-1],prev[2*i],ends[i]]
                r=min(w,h)*.316
                fruit(.374*x,.364*y,high+[.114,.082,.146,.098][i]*(1-.18*l),path,7,r)
        else:
            mid=m.vertex(pt(0,0,high+.075),0,0,0,l)
            for i in range(4):
                a=i*pi/2-pi/2
                fruit(.46*cos(a),.46*sin(a),high+[.106,.143,.112,.135][i],[mid]+[prev[j%12] for j in range(3*i,3*i+4)],7,.091)
    m.finish()

def build():
    for w in ['low','high','corner']:walls(w)
    broken();snowman();bale();timber();produce()
