"""A shell is lofted by hand at the curvature changes. All coordinates here
are pilot right, forward, up. Transform to Blender coordinates at the end."""
from math import *
from layout import uv,panel
from mathutils import Vector

def lerp(a,b,t):return a+t*(b-a)
def rect(tag,l,t,r,b):return [uv(tag,u,v) for u,v in [(l,t),(r,t),(r,b),(l,b)]]
def pt(a,b,c):return Vector((a,b,c))
def oval(tag,x,y):return uv(tag,.5+.5*x,.5-.5*y)
def flat(tag,n,r=.36):
    return [oval(tag,r*cos(2*pi*j/n),r*sin(2*pi*j/n)) for j in range(n)]

class Builder:
    def __init__(self,i):
        self.i=i;self.v=[];self.polys=[]
    def vert(self,p):
        self.v.append(Vector(p))
        return len(self.v)-1
    def face(self,q,u):
        assert len(set(q))==len(q)==len(u)
        self.polys.append((q,u))
    def skin(self,a,b,tag,l,r,rows=None,skip=()):
        n=len(a)
        for j in range(n):
            if j in skip: continue
            k=(j+1)%n
            v,w=(rows[j:j+2] if rows else (j/n,(j+1)/n))
            self.face([a[j],b[j],b[k],a[k]],rect(tag,l,v,r,w))
    def close(self,r,tag='wood'):
        self.face(r,flat(tag,len(r)))
    def tub(self):
        i=self.i
        hide=['leather','bronze','leather'][i]
        wide=[.564,.442,.702][i]
        self.wide=wide
        w=wide-[.062,.047,.073][i]
        dz=[0,-.01,0][i]
        front=[.66,.64,.68][i]
        end=[.895,.854,.904][i]
        top0=[-.137,-.156,-.113][i]
        # pixel landmarks along the arched cockpit brow
        offsets=[0,151,286,391,451,477]
        tops=[159,170,204,250,296,346]
        slope=[.001102,.000974,.00139][i]
        floor=[-.662,-.667,-.695][i]
        profiles={}; trims={}; coords={}; edges={}
        for j in range(-5,6):
            f=offsets[abs(j)]/477*(1 if j>=0 else -1)
            x=f*w
            y=front-.044*f*f
            tx=768+f*477
            ty=tops[abs(j)]
            top=top0-(ty-159)*slope
            side=abs(f)**5
            top+=[.054,.037,.071][i]*side
            low=top0-(565-159)*slope-.002*side
            rim=.038+.024*side
            outs=wide+.033
            skin=lerp(end,.782+dz,abs(f)**12)
            fx=x*(wide+.023)/w
            htop=top-.027-.03*abs(f)
            hbot=low+.046
            if abs(j)<=3:
                # shoulders of the forward cowl, with a watertight 14-edge mouth
                fx=[0,.447,.81,1][abs(j)]*[.504,.403,.618][i]*(1 if j>0 else -1)
                htop=[-.169,-.168,-.269][i]-[0,.023,.080,.158][abs(j)]*[1,.93,1.0][i]
                hbot=[-.574,-.543,-.68][i]+[0,.017,.057,.112][abs(j)]
                skin=end
            if abs(j)==4:
                fx=(wide+.002)*(1 if j>0 else -1)
                htop=top-.027
                hbot=low+.019
            if abs(j)==5:
                fx=outs*(1 if j>0 else -1)
                htop=top-.02
                hbot=low+.015
            profiles[j]=[(x,y-.014,low),(x,y,top-rim),(x,y+.019,top-.003),
                (x*1.06,y+.091,top+.003),
                (fx,skin,htop),(fx*.985,skin,hbot),
                (fx*.961,skin-.041,low-.022),(x,y+.021,low-.026)]
            coords[j]=(tx,ty)
            trims[j]=.5+f*.5
        for sign in (-1,1):
            for index,(s,d,z,b) in enumerate([
                 (wide,.554+dz,-.226+dz,floor+.016),
                 (wide+.014,.315,-.204+dz,floor),
                 (wide+.018,-.439,-.207+dz,floor-.009),
                 (wide+.001,[-.55,-.569,-.551][i],-.26+dz,floor+.033)
                    ]):
                j=(index+6)*sign
                ext=[.116,.046,.042,.032][index]
                profiles[j]=[(s-.015,d,b+.027),(s-.023,d,z-.043),(s-.017,d,z-.007),
                    (s+.019,d+ext*.70,z+.004),(s+.042,d+ext,z-.034),
                    (s+.031,d+ext,b+.031),(s+.017,d+ext*.83,b),(s-.001,d,b)]
                profiles[j]=[(xx*sign,yy,zz) for xx,yy,zz in profiles[j]]
                edges[j]=[0,.209,.90,1][index]
                trims[j]=edges[j]
        rings={j:[self.vert(p) for p in q] for j,q in profiles.items()}
        for l in range(-9,9):
            r=l+1
            a,b=rings[l],rings[r]
            dash=-5<=l and r<=5
            hinge=abs(l+r)==11
            sg=1 if l>=0 else -1
            u,v=trims[l],trims[r]
            if hinge:u,v=.0,.11
            for k in range(8):
                q=[a[k],b[k],b[(k+1)%8],a[(k+1)%8]]
                if dash and k in [0,1]:
                    tx,ty=coords[l];sx,sy=coords[r]
                    if k==0:
                        tex=[panel(tx,565),panel(sx,565),panel(sx,sy+33),panel(tx,ty+33)]
                    else:tex=[panel(tx,ty+33),panel(sx,sy+33),panel(sx,sy),panel(tx,ty)]
                elif k==0:
                    if hinge:tex=rect('hinge'+str(i),0,1,1,0)
                    else:
                        tag='map' if sg>0 else 'crank'
                        tex=rect(tag,u if sg>0 else 1-u,1,v if sg>0 else 1-v,0)
                elif k==1:tex=rect(hide,u,1,v,.29)
                elif k==2:
                    if hinge: continue # sill opening for the frame
                    tex=rect(hide,u,.30,v,.05)
                elif k==3:
                    if dash:tex=rect(hide,u,.1,v,.98)
                    else:tex=rect(hide,u,.27,v,1)
                elif k==4:
                    if -3<=l and r<=3:continue # aperture for the engine cheek
                    if dash or hinge:tex=rect('wood',.18,.09,.91,.85)
                    else:tex=rect('oak',u,.0,v,1)
                elif k==5:tex=rect('wood',u,.84,v,1)
                else:tex=rect('wood',u,.72+(k-6)*.135,v,.72+(k-5)*.135)
                self.face(q,tex)
        feet={}
        for s in (-1,1):
            q=rings[9*s]
            # the solid back edge of each open sill
            for k in range(3):
                self.face([q[(k+7)%8],q[k],q[5-k],q[6-k]],
                    rect('hinge'+str(i),0,[1,.89,.11][k],1,[.89,.11,0][k]))
            a=rings[5*s];b=rings[6*s]
            feet[s]=[b[2],b[3],a[3],a[2]]
        mouth=[rings[j][4] for j in range(4)]+[rings[j][5] for j in range(3,-4,-1)]+[rings[j][4] for j in range(-3,0)]
        self.hood(mouth)
        self.cage(feet)
    def hood(self,mouth):
        i=self.i
        sections=[
            [(.975,.497,-.366,.205,.08),(1.54,.452,-.396,.193,.60),(1.899,.389,-.446,.179,.92),(2,.337,-.46,.145,1)],
            [(.964,.399,-.342,.19,.07),(1.71,.351,-.38,.178,.55),(2.29,.26,-.436,.142,.94),(2.39990234375,.217,-.45,.111,1)],
            [(1.017,.585,-.536,.244,.20),(1.217,.487,-.599,.21691796875,.81),(1.2998046875,.413,-.617,.174,1)]
            ][i]
        prev=mouth
        left=0
        for d,w,z,h,u in sections:
            ring=[];cap=[]
            for j in range(14):
                theta=j*pi/7
                sx,sy=sin(theta),cos(theta)
                x=copysign(abs(sx)**.82,sx)/sin(3*pi/7)**.82
                y=copysign(abs(sy)**.86,sy)
                ring.append(self.vert((x*w,d,z+h*y)))
                cap.append(oval('cap'+str(i),x,y))
            self.skin(prev,ring,'motor'+str(i),left,u,[min(j,14-j)/7 for j in range(15)])
            left=u;prev=ring
        self.face(prev,cap)
    def cage(self,feet):
        i=self.i
        high=[.372,.39599609375,.390][i]
        w=[.497,.377,.633][i]
        d=[.402,.378,.43][i]
        r=[.024,.02,.029][i]
        # glassless raked frame in a plane tilted back from the coaming
        up=pt(0,-.59,.81).normalized()
        normal=pt(0,.81,.59).normalized()
        across=pt(1,0,0)
        center=[]
        for s in (-1,1):
            rail='rail'+str(i)
            sections=[(self.wide-.017,.618+(.006 if i==2 else -.011*i),-.124,0,1.26,0),
                (w+.027,d+.082,high-.155,.15,1.02,.41),
                (w+.003,d+.039,high-.081,.36,1,.49),
                (w-.041,d+.014,high-.043,.94,1,.54),
                (w-.112,d,high-.029,1.43,1,.602)]
            rings=[];old=None
            for a,b,c,phi,rs,u in sections:
                axis=pt(a*s,b,c)
                side=(s*across*cos(phi)+up*sin(phi))
                ring=[]
                for j in range(6):
                    ang=j*pi/3
                    p=axis+r*rs*(cos(ang)*side+sin(ang)*(pt(0,1,.12) if not rings else normal))
                    ring.append(self.vert(p))
                if old is None:
                    # order is outside-aft / outside-fore / inside-fore / inside-aft
                    joins=[(1,0),(1,1),(2,2),(3,3),(3,4),(0,5)]
                    for j,(k,l) in enumerate(joins):
                        jj=(j+1)%6
                        m,n=joins[jj]
                        q=[feet[s][k],ring[l],ring[n]]
                        tc=[uv(rail,0,j/6),uv(rail,.153,j/6),uv(rail,.153,(j+1)/6)]
                        if m!=k:
                            q.append(feet[s][m]);tc.append(uv(rail,0,(j+1)/6))
                        self.face(q,tc)
                else:self.skin(old,ring,rail,last,u,skip=(4,) if len(rings)==3 else ())
                rings.append(ring);old=ring;last=.153 if u==0 else u
            center.append(old)
            # a four-sided rear rail grows from an opening in the bend
            joint=[rings[2][4],rings[3][4],rings[3][5],rings[2][5]]
            prev=joint
            for j,(y,z,x,rr) in enumerate([(d-.141,high-.043,w-.023,r*.82),(-.6,high-.042,w-.034,r*.71)]):
                ring=[self.vert((s*(x+rx*rr),y,z+rz*rr)) for rx,rz in [(-1,-1),(-1,1),(1,1),(1,-1)]]
                self.skin(prev,ring,rail,0 if j==0 else .19,.19 if j==0 else .987)
                prev=ring
            self.close(prev,tag=rail)
        ring=[self.vert(pt(0,d-.007,high-r*(up.z*.5+normal.z*.866025403784))+
                  r*(cos(j*pi/3)*up+sin(j*pi/3)*normal)) for j in range(6)]
        for edge in center:self.skin(edge,ring,rail,.602,1)
    def wing(self,s):
        i=self.i
        start=[.75,.6,1.30][i]
        stop=[5.2001953,4.2001953,9][i]
        cr=[1.40009765625,1.3998046875,2.5001953125][i]
        tip=[1.2,.805,1.49][i]
        lead=[.8,.6,.05][i]
        sweep=[.1,.5,.50][i]
        z=[.344,-.99560547,.214][i]
        lift=[.15425279,.318,.47392939][i]
        thick=[.245,.245,.471][i]
        tapered=[.212,.137,.299][i]
        # profile measured from nose to trailing edge. The lip and the trailing land
        # have real thickness, even at the outboard station.
        profile=[(0,.45),(.049,.823),(.236,1),(.61,.805),(1,.337),
                 (1,.225),(.71,.063),(.374,0),(.125,.047),(.029,.212)]
        rows=[.5,.462,.375,.19,0,1,.854,.688,.565,.52,.5]
        if i==2:stations=[0,.776/7.7,1.089/7.7,1.511/7.7,1.824/7.7,.922,.974,1]
        else:stations=[[0,.10,.53,.909,.968,1],[0,.076,.42,.903,.956,1]][i]
        rings=[]
        for k,u in enumerate(stations):
            chord=lerp(cr,tip,u)
            span=start+(stop-start)*u
            h=lerp(thick,tapered,u)
            base=z+lift*u
            top=lead-sweep*u
            blend=[0,.183,.47][max(0,k-len(stations)+3)]
            if u==1: blend=.68
            if u==0:blend=0
            base+=blend*h*.26
            h=h*(1-blend)
            ring=[]
            for j,(f,n) in enumerate(profile):
                x=span
                y=top-f*chord
                y+=chord*(f-.57)*blend*.59
                if k==len(stations)-2:x-=.067*(abs(f-.533)*1.9)**3
                if k==len(stations)-1:x-=[.088,.076,.142][i]*abs((f-.565)*1.81)**2
                if j==3 and u==1:x=stop
                zz=base+h*n
                if i==2 and k in [1,2,3,4] and j==7:
                    x=2.60+[0,-.295,-.11,.11,.295][k]
                    y=-1.451
                    zz=[0,.258,.291,.30,.287][k]
                if j==4:zz=max(zz,base+h*.225+.015)
                if k==0 and f in (0,1):y=top-f*chord
                if i==2 and k in [2,3] and j in (8,9):ring.append(None);continue
                if i==2 and k in [2,3] and j==0:zz+=.119
                if i==2 and k in [2,3] and j==7:zz+=.024
                ring.append(self.vert((s*x,y,zz)))
            rings.append(ring)
            if k==0:
                self.face(ring,[uv('root'+str(i),f,.999-.998*h0) for f,h0 in profile])
            else:
                a=rings[k-1];b=ring
                skip=[4]
                if i==2 and 2<=k<=4:skip.extend((7,8,9))
                if i==0 and k==2:
                    skip.append(7)
                    self.strut(s,[a[7],b[7],b[8],a[8]],stations[k-1],u,rows[7],rows[8])
                if i==2:
                    # Reproject the underside at the engine fillets to keep the painted
                    # hinge lines and roundels straight across the swept cut-out.
                    def surf(m,n):
                        if n!=7 or m<1 or m>4:return uv('wing2',stations[m],rows[n])
                        x,y,z=self.v[rings[m][n]]
                        span=(abs(x)-start)/(stop-start)
                        local=(lead-sweep*span-y)/lerp(cr,tip,span)
                        return uv('wing2',span,.5+.5*local)
                    for j in range(10):
                        if j in skip:continue
                        n=(j+1)%10
                        self.face([a[j],b[j],b[n],a[n]],[surf(k-1,j),surf(k,j),surf(k,n),surf(k-1,n)])
                else:self.skin(a,b,'wing'+str(i),stations[k-1],u,rows,skip)
                self.face([a[4],b[4],b[5],a[5]],rect('wing'+str(i),stations[k-1],.987,u,1))
        self.face(rings[-1],[uv('wing'+str(i),.968+.027*n,.51-.43*f) for f,n in profile])
        if i==2:self.pod(s,rings[1:5])
    def strut(self,s,quad,l,r,a,b):
        # A socket cut directly into the lower wing skin
        q=[];tex=[];p0,p1,p2,p3=[self.v[j] for j in quad]
        for x,y in [(.704,.201),(.765,.201),(.765,.462),(.704,.462)]:
            pos=p0.lerp(p1,x).lerp(p3.lerp(p2,x),y)
            q.append(self.vert(pos))
            tex.append(uv('wing0',lerp(l,r,x),lerp(a,b,y)))
        corners=rect('wing0',l,a,r,b)
        for j in range(4):
            k=(j+1)%4
            self.face([quad[j],quad[k],q[k],q[j]],[corners[j],corners[k],tex[k],tex[j]])
        # Fairing narrows into a flattened load-bearing brace
        start=sum((self.v[j] for j in q),Vector((0,0,0)))*.25
        end=pt(.627*s,.248,-.7388989)
        old=q
        u=0
        for d,radius in [(.075,.031),(.923,.036),(1,.043)]:
            cen=start.lerp(end,d)
            pa=pt(s*.51,0,-.86)*radius
            pb=pt(0,.92,0)*radius
            ring=[self.vert(cen+pa*x+pb*y) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            self.skin(old,ring,'cream',u,d)
            old=ring;u=d
        self.close(old)
    def pod(self,s,rings):
        # 10-sided cowl, sharing the cutout boundary with the wing.
        # Cross sections count clockwise from the inner shoulder.
        p=[(-.809,.588),(-.309,.951),(.309,.951),(.809,.588),
           (1,0),(.809,-.588),(.309,-.951),(-.309,-.951),(-.809,-.588),(-1,0)]
        prev=None
        for j,(d,z,r,u,k) in enumerate([(.65,.094,.425,1,None),(.472,.088,.55,.904,None),
               (0,.077,.539,.69,0),(-.15,.071,.524,.64,9),(-.387,.056,.518,.566,8),(-1.451,.066,.355,.079,7),(-1.6,.043,.268,0,None)]):
            ring=[]
            for n,(sx,sy) in enumerate(p):
                if n<=3 and k is not None:
                    if n in (0,3) or k in (0,7):ring.append(rings[n][k])
                    continue
                pos=pt(s*(2.60+sx*r),d,z+sy*r)
                if j==6:
                    if n in (1,2):pos.z=.238
                    if n in (0,3):pos.z=.181
                if k is not None:
                    mid=(self.v[rings[0][k]]+self.v[rings[3][k]])*.5
                    pos.y=mid.y
                ring.append(self.vert(pos))
            if prev is None:self.face(ring,[oval('fan',a,b) for a,b in p])
            else:
                for n in range(10):
                    nxt=(n+1)%10
                    if j in (3,4,5) and n in (0,1,2):continue
                    v=lambda m: abs(1.5-m)*.2 if m<=6 else (11.5-m)*.2
                    def idx(q,m):
                        if len(q)==10:return q[m]
                        return q[m-2 if m>0 else 0]
                    ids=[idx(prev,n),idx(ring,n),idx(ring,nxt),idx(prev,nxt)]
                    v0,v1=v(n),v(nxt)
                    if n==1:v0,v1=.032,.1
                    if n==6:v0,v1=.90,1
                    # Follow the fore-and-aft paint stripe through the fillet.
                    tex=rect('motor3',last,v0,u,v1)
                    if n in (3,9):
                        loc=[.303,.293,.291,.242,.217,.215,.17]
                        a,b=(0,1) if n==3 else (3,2)
                        tex[a]=uv('motor3',last,loc[j-1])
                        tex[b]=uv('motor3',u,loc[j])
                    self.face(ids,tex)
            prev=ring;last=u
        self.face(ring,[oval('tail',a,b) for a,b in p])
    def build(self):
        self.tub()
        for s in (-1,1):self.wing(s)
        tris=sum(len(q)-2 for q,t in self.polys)
        print('Shape',self.i,len(self.v),'verts,',tris,'tris')
        return [(-p.x,-p.y,p.z) for p in self.v],self.polys
