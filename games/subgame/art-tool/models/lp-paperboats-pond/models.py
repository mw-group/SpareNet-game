"""Ring lofts, swept profiles and petal nets for the pond. Blender metres, Z up."""
import numpy as np
from math import sin,cos,pi,tau,hypot,sqrt,atan2
from paint import uv
V=np.array
def unit(x):return V(x)/np.linalg.norm(x)
def frame(n):
    n=unit(n)
    a=unit(np.cross([0,1,0] if abs(n[1])<.95 else [0,0,1],n))
    return a,np.cross(n,a),n
class Net:
    def __init__(self,name):
        self.name=name
        self.p=[]
        self.faces=[]
        self.uvs=[]
    def point(self,p):
        self.p.append(V(p,dtype=float))
        return len(self.p)-1
    def face(self,key,ids,coords):
        self.faces.append(list(ids))
        self.uvs.append([uv(key,*c) for c in coords])
    def ring(self,n,fn):
        return [self.point(fn(tau*i/n)) for i in range(n)]
    def single(self,p):return [self.point(p)]
    def join(self,a,b,key,t=0,s=1,rep=1,shift=0,mapping=None,rev=False,cut=False):
        N=max(len(a),len(b))
        n=N-int(cut)
        for i in range(n):
            j=(i+1)%N
            u=(rep*i%n)/n
            w=u+rep/n
            r=[(a[i%len(a)],u,t),(a[j%len(a)],w,t),(b[j%len(b)],w,s),(b[i%len(b)],u,s)]
            if len(a)==1:r=[(a[0],(u+w)*.5,t),*r[2:]]
            if len(b)==1:r=[*r[:2],(b[0],(u+w)*.5,s)]
            if rev:r=r[::-1]
            self.face(key,[k for k,_,_ in r],[mapping(k) if mapping else (x+shift,y) for k,x,y in r])
    def lathe(self,n,rows,key,center=(0,0,0),phase=0,rep=1):
        last=None
        for row in rows:
            z,r,t,*extra=row
            x,y=[*extra,0,0][:2]
            rim=self.ring(n if r else 1,lambda a:V(center)+[x+r*cos(a+phase),y+r*sin(a+phase),z])
            if last:self.join(last,rim,key,prev,t,rep)
            last,prev=rim,t
        return rim
    def fit(self,lo,hi):
        p=V(self.p)
        self.p=list((p-p.min(0))/np.ptp(p,axis=0)*(hi-lo)+lo)
def projected(o,key,center,radius,normal,profiles,n):
    # Circular form projected onto each face. Depth follows the signed local axis
    x,y,z=frame(normal)
    L={}
    last=None
    for t,r in profiles:
        def point(a):
            h,k=cos(a)*r,sin(a)*r
            p=o.point(V(center)+x*h*radius+y*k*radius+z*t)
            L[p]=(.5+h*.494,.5+k*.494)
            return p
        rim=[point(tau*i/n) for i in range(n if r else 1)]
        if last:o.join(last,rim,key,mapping=L.get)
        last=rim
def pad():
    o,l=Net('hard'),Net('hard-light')
    n=46
    rows=[]
    paint={}
    # A slit pad is a single folded pie-shaped shell. Both sides of the cut roll up.
    for radius,z,k in [(0,.028,.04),(.69,.021,.21),(.967,.031,.43),(1,.063,.62),(1,.091,.81),(.964,.103,1),(.912,.076,0),(.72,.079,0),(.395,.072,0),(0,.064,0)]:
        rim=[]
        for i in range(n+1 if radius else 1):
            tip=i in (0,n)
            a=(.196+(tau-.392)*i/n)
            a+=.046*cos(a*3+.4)*sin(pi*radius)+(.056 if i==0 else -.056 if i==n else 0)*radius**7
            w=.029*sin(3*a+.7)+.016*cos(7*a)+.018*sin(10*a+.5)+.008*sin(17*a)
            r=radius*(1+w*radius)
            x,y=r*cos(a),r*sin(a)
            h=z+radius**2*(.013*sin(5*a)+.008*cos(7*a))+.012*radius*int(tip)
            j=o.point((x,y,h))
            rim.append(j)
            paint[j]=(.5+.514*radius*cos(a),.5+.514*radius*sin(a))
        if rows:
            last,prev=rows[-1]
            o.join(last,rim,'pad' if k==0 else 'edge',prev,k,cut=True,mapping=paint.get if k==0 else None)
        rows.append((rim,k))
    for side in (0,-1):
        path=[r[side] for r,_ in rows]
        # pair the upper radii to the lower ones without projecting the notch across the pad
        for inds in [[0,9,8],[0,8,1],[1,8,7],[1,7,6],[1,6,2],[2,6,5],[2,5,4],[2,4,3]]:
            ids=[path[i] for i in inds]
            if side==0:ids.reverse()
            o.face('edge',ids,[(min(1,hypot(*o.p[j][:2])*.95),min(1,o.p[j][2]*8)) for j in ids])
    for x,y in [(-.30,.50),(.45,-.30)]:
        projected(l,'dew',(x,y,.085),.06,(0,0,1),[(0,0),(.009,1),(.035,.80),(.050,0)],12)
    return [o,l]
def cap():
    o=Net('hard')
    x,y,z=frame((-.212,-.407,.889))
    n=42
    rings=[]
    L={}
    # Fold back the lip to a recessed underside. One rib per three angular samples
    for r,h,depth,t in [(0,.247,0,0),(.644,.224,0,.13),(.70,.027,.092,.30),(.74,0,.129,.396),(.754,.037,.13,.472),(.717,.244,.042,.835),(.683,.292,0,1),(.617,.324,0,1),(.538,.321,0,1),(0,.339,0,1)]:
        rim=[]
        for i in range(n if r else 1):
            a=tau*(i-1.5)/n
            F=1 if i%3 in [1,2] else 0
            R=r+depth*F
            j=o.point(x*R*cos(a)+y*R*sin(a)+z*(h+(.017 if F==0 and h<.09 else 0)))
            L[j]=(.5-.50*r/.683*cos(a),.5-.50*r/.683*sin(a))
            rim.append(j)
        if rings:
            last,b=rings[-1]
            if len(rings)>6:o.join(last,rim,'cap',mapping=L.get)
            else:o.join(last,rim,'crimp',b,t,14)
        rings.append((rim,t))
    return [o]
def dream():
    o,l=Net('soft'),Net('hard')
    last=None
    L={}
    for z,r in [(-.21,0),(-.209,.50),(-.164,.75),(-.091,.92),(0,1),(.091,.93),(.164,.75),(.209,.50),(.21,0)]:
        rim=[]
        n=32
        for i in range(n if r else 1):
            a=tau*i/n
            a-=.085
            arc=(a+.085+pi/6)%(pi/3)-pi/6
            w=1+r**1.27*(.101-.202*(arc/(pi/6))**2+.038*sin(3*a)+.030*sin(4*a+.3)-.012*cos(5*a))
            a+=.029*sin(a*6+.51)*r+.019*cos(a*2)
            h,k=w*r*cos(a),w*r*sin(a)
            j=o.point((.35+.46*h,-z,.638+.326*k+.025*h))
            L[j]=(.5+.48*r*cos(a),.5+.48*r*sin(a))
            rim.append(j)
        if last:o.join(last,rim,'cloud',mapping=L.get)
        last=rim
    for p,r,n in [((.088,0,.218),.068,9),((-.008,0,.097),.05,7)]:
        projected(o,'pearl',p,r,(0,-1,0),[(-r,0),(-r*.65,.78),(0,1),(r*.65,.78),(r,0)],n)
    for x in (.15,.35,.55):
        projected(l,'dot',(x,.211,.64),.055,(0,1,0),[(0,0),(.008,1),(.029,.864),(.04,0)],8)
    return [o,l]
def stone(o,pos,size,n,profile,key='stone',seed=1,planes=(),top_hole=0):
    X,Y,Z=pos
    w,d,h=size
    last=None
    for j,(r,b,t) in enumerate(profile):
        ring=[]
        for i in range(n if r else 1):
            a=tau*i/n+.43*seed
            f=.056*cos(3*a+seed)+.034*sin(5*a+seed)+.018*cos(8*a+.1*seed)
            R=r*(1+f+.021*sin(4*a+b*2))
            if top_hole and j==len(profile)-1:R=top_hole/w
            p=V([w*(R*cos(a)-.095*b),d*(R*sin(a)+.043*b)])
            height=b+r*(.085*cos(a+2.1*seed)+.043*cos(4*a)+.032*sin(7*a+.2))
            if key=='moss' and t>.695:
                height+=r*.031*sin(a*8+seed)
            if top_hole and j==len(profile)-1:
                p=top_hole*V([cos(a),sin(a)])
                height=b
            for axis,limit,tilt in planes:
                s=np.dot(p,axis)-limit-(Z+h*height)*tilt
                p-=axis*.5*(s+sqrt(s*s+.0023))
            ring.append(o.point([X+p[0],Y+p[1],Z+h*height]))
        if last:
            if key=='moss' and t>=.90 and not top_hole:
                def crown(k):
                    q=(o.p[k][:2]-[X,Y])/[w,d]
                    f=profile[j-1 if k in last else j][0]
                    return .5+.489*unit(q+[.095,-.043])*f/(.528 if n==26 else .412) if f else (.5,.5)
                o.join(last,ring,'tuft' if n==26 else 'tuft2',mapping=crown)
            else:o.join(last,ring,('silt' if key=='stone' and n==10 else 'basalt' if key=='stone' and seed==5 else key),prev,t)
        last,prev=ring,t
    return last
def pebbles():
    o=Net('soft')
    shape=[(0,-1,0),(.77,-.68,.21),(.99,-.24,.37),(1,.23,.49),(.729,.696,.667),(.478,.866,.756),(.412,.948,.825),(0,1,1)]
    small=[(0,-1,0),(.72,-.746,.185),(.992,-.228,.37),(.993,.195,.496),(.795,.69,.71),(.502,.888,.852),(0,1,1)]
    p=[(-.044,-.093,.091),(.855,.292,.002),(-.794,.332,-.02),(.533,-.601,-.015)]
    radii=[(.871,.791,.55),(.483,.525,.346),(.383,.345,.267),(.348,.333,.22)]
    cuts=[[] for i in p]
    for i in range(1,4):
        delta=V(p[i][:2])-p[0][:2]
        a=unit(delta)
        d=np.linalg.norm(delta)
        b=d*[0,.686,.725,.755][i]
        cuts[0].append((a,b-.004,.55))
        cuts[i].append((-a,d-b-.004,-.55))
    for i,n in enumerate([18,11,11,10]):
        stone(o,p[i],radii[i],n,small if i else shape,'stone' if i else 'moss',[1,3,5,7][i],cuts[i])
    return [o]
def rock():
    o,l=Net('soft'),Net('hard-light')
    S=[(0,-1,0),(.59,-.845,.17),(.92,-.399,.329),(1,-.103,.423),(.986,.17,.498),(.891,.491,.599),(.758,.685,.69),(.61,.739,.736),(.592,.813,.771),(.528,.929,.823),(.263,.98,.908),(0,1,1)]
    stone(o,(0,0,.107),(.96,.943,.862),26,S,'moss',1)
    for i,(x,y,b,h) in enumerate([(-.18,-.096,-.055,1.132),(.132,.117,.054,1.132)]):
        # little daisies. Flute a single continuous rim around a golden button
        base=.990 if i==0 else .975
        last=o.lathe(5,[(base,0,0),(base,.015,.07),((base+h)*.5,.014,.43,b*.1),(h-.016,.012,.92,b*.69)],'green',center=(x-b*.69,y,0))
        # Transition to 15 samples at the underside of the corolla
        C=V((x,y,h))
        A,B,N=frame([b*3,-.18+.26*i,1])
        L={}
        for k in last:L[k]=(.5+.04*(o.p[k][0]-x)/.012,.5+.04*(o.p[k][1]-y)/.012)
        for j,(r,z) in enumerate([(.088,.003),(.089,.017),(.028,.025),(0,.041)]):
            rim=[]
            for k in range(15 if r else 1):
                a=tau*k/15
                f=.67 if k%3==0 and j<2 else 1
                R=r*f
                p=o.point(C+A*R*cos(a)+B*R*sin(a)+N*(z+.011*(f-1)))
                L[p]=(.5+R/.18*cos(a),.5+R/.18*sin(a))
                rim.append(p)
            if j==0:
                for q in range(5):
                    ids=[last[q],last[(q+1)%5],rim[(3*q+3)%15],rim[3*q+2],rim[3*q+1],rim[3*q]]
                    for k in range(1,5):
                        tri=[ids[0],ids[k],ids[k+1]]
                        o.face('daisy',tri,[L[p] for p in tri])
            else:o.join(last,rim,'daisy',mapping=L.get)
            last=rim
    # Shallow volume of the foamy waterline, inside contour is clear of the rock
    rings=[]
    for r,z,t in [(1.067,.012,.02),(1.19,.012,.11),(1.20,.024,.93),(1.113,.032,.65),(1.067,.026,.34)]:
        ring=l.ring(32,lambda a:[(r+(.011*cos(7*a)+.008*sin(11*a)))*cos(a),(r+.018*sin(6*a))*sin(a),z])
        rings.append((ring,t))
    for (a,t),(b,s) in zip(rings,rings[1:]+rings[:1]):l.join(a,b,'ripple',t,s,4)
    return [o,l]
def flower():
    o=Net('soft')
    # Rows follow the rising cup. Angle widths taper independently of the side profile.
    rows=[
    (8,'petal',.07,[(.115,.140,0,0),(.188,.157,.362,.026),(.307,.184,.383,.036),(.405,.238,.354,.033),(.467,.302,.197,.021),(.505,.332,0,0)]),
    (7,'petal',.5,[(.100,.174,0,0),(.169,.212,.418,.024),(.248,.282,.435,.037),(.318,.372,.412,.037),(.359,.462,.238,.023),(.373,.521,0,0)]),
    (5,'cream',.22,[(.094,.221,0,0),(.119,.281,.554,.020),(.157,.368,.597,.027),(.191,.45,.562,.026),(.227,.527,.332,.017),(.24,.565,0,0)])]
    for layer,(number,key,rotation,sections) in enumerate(rows):
        for i in range(number):
            b=rotation+i*tau/number
            last=None
            for j,(r,z,width,depth) in enumerate(sections):
                t=j/(len(sections)-1)
                v=sections[min(j+1,5)]
                u=sections[max(j-1,0)]
                dr,dz=unit([v[0]-u[0],v[1]-u[1]])
                def loop(a):
                    D=depth*(cos(a)+.69*sin(a)**2)
                    rad=r-dz*D+.015*sin(2*b+.19*layer)*t**2
                    angle=b-width*sin(a)/.881+.056*t+.017*sin(b*3)*t*t
                    h=z+dr*D+.017*sin(b*3+layer)*t*t+.009*sin(a)*t*width
                    return (rad*cos(angle),rad*sin(angle),h)
                rim=o.ring(6 if depth else 1,loop)
                if last:o.join(last,rim,key,t-.2,t)
                last=rim
    # Calyx closes into the fluted yellow receptacle
    last=None
    for j,(r,z,t) in enumerate([(0,.06,.05),(.106,.063,.28),(.144,.104,.73),(.100,.139,.96),(.069,.239,.06),(.099,.344,.39),(.103,.392,.70),(.080,.421,.86),(0,.424,1)]):
        def loop(a):
            p=cos(8*a)
            R=r*(1+(.103 if j>=5 else .033)*p)
            return [R*cos(a),R*sin(a),z+(.012*p if j in (6,7) else 0)]
        rim=o.ring(16 if r else 1,loop)
        if last:o.join(last,rim,'green' if j<4 else 'pollen',0 if j==4 else prev,t)
        last,prev=rim,t
    return [o]
def taper(o,a,b,key,t,s):
    # two rim vertices to one for smaller turned details
    n=len(b)
    assert len(a)==2*n
    for i in range(n):
        x,y,z=i/n,(i+.5)/n,(i+1)/n
        h,k,g=a[2*i],a[2*i+1],a[(2*i+2)%(2*n)]
        c,d=b[i],b[(i+1)%n]
        o.face(key,[h,k,c],[(x,t),(y,t),(x,s)])
        o.face(key,[c,k,d],[(x,s),(y,t),(z,s)])
        o.face(key,[k,g,d],[(y,t),(z,t),(z,s)])
def lantern():
    o,l=Net('hard'),Net('hard-light')
    # irregular swept sapling
    path=[(-.039,-.102,.112,.01),(.026,1.23,.087,.30),
          (-.004,1.97,.094,.47),(-.053,2.52,.099,.598),(-.049,2.884,.089,.672),
          (-.025,2.923,.106,.68),(.015,3.072,.099,.716),(.020,3.10,.081,.725),
          (.138,3.374,.086,.792),(.314,3.577,.073,.852),(.356,3.62,.086,.86),
          (.46,3.68,.081,.889),(.49,3.694,.066,.897),(.618,3.701,.068,.949),(.807,3.675,.058,1)]
    for i,(x,z,r,v) in enumerate(path):
        p,q=path[max(0,i-1)],path[min(i+1,len(path)-1)]
        dx,dz=unit((q[0]-p[0],q[1]-p[1]))
        if not i:dx,dz=0,1
        A,B,N=frame((dx,0,dz))
        C=V([x,0,z])
        rim=o.ring(8,lambda a:C+r*(A*cos(a+pi/8)+B*sin(a+pi/8)))
        if i==0:last=o.single(C);prev=.0
        o.join(last,rim,'twig',prev,v)
        last,prev=rim,v
    hole=o.faces.pop()
    o.uvs.pop()
    o.join(last,o.single(C+.004*N),'gold',.32,.68)
    # A rib between each pair of luminous paper folds.
    X=.68
    def circle(o,n,r,h,offset=0):
        return o.ring(n,lambda a:(X+offset-r*.975*cos(a),-r*sin(a),h))
    for i in range(15):
        t=i/14
        h=2.8+.5*sin((t-.5)*2.18)/sin(1.09)
        r=.56*cos((t-.5)*2.18)*(.965 if i%2==0 else 1)
        if i==0 or i==14:r=.246
        if i in (5,9):r=.544
        if i in (6,8):
            h=2.8+(i-7)*.037
            r=.56
        if i!=7:
            rim=circle(l,16,r,h)
            if i and i!=8:l.join(last,rim,'paper',.525 if i==9 else t-1/14,.475 if i==6 else t,2)
            last=rim
        if 6<=i<=8:
            rim=circle(o,16,.584 if i==7 else r,h)
            if i>6:o.join(outer,rim,'paper',.475 if i==7 else .50,.50 if i==7 else .525,2)
            outer=rim
    for sign in [-1,1]:
        z=2.8+.5*sign
        last=circle(o,16,.246,z)
        def link(a,b,key,lo,hi):
            if sign==1:o.join(a,b,key,lo,hi)
            else:o.join(b,a,key,hi,lo)
        for r,h,v,t in [(.276,.024,0,.225),(.26,.093,.225,.91),(.229,.113,.91,1)]:
            rim=circle(o,16,r,z+sign*h)
            link(last,rim,'lacquer',v,t)
            last=rim
        rim=circle(o,8,.058,z+sign*.115)
        if sign==1:taper(o,last,rim,'lacquer',.94,.46)
        else:
            start=len(o.faces)
            taper(o,last,rim,'lacquer',.94,.46)
            for k in range(start,len(o.faces)):
                o.faces[k].reverse()
                o.uvs[k].reverse()
        last=rim
        if sign==1:
            rows=[(.041,.165,'red',.01,.49,0),(.026,.206,'red',.49,.84,0),(.034,.296,'red',.19,.915,.016)]
        else:
            rows=[(.069,.147,'red',0,.44,0),(.039,.177,'red',.44,.86,0),(.072,.223,'gold',1,.55,0),
                  (.048,.271,'gold',.55,.04,.005),(.073,.311,'silk',1,.74,.012),(.108,.432,'silk',.74,.09,.047),(.095,.45,'silk',.09,0,.048),(0,.447,'silk',.06,0,.048)]
        for r,h,key,v,t,ox in rows:
            rim=circle(o,8,r,z+sign*h,ox) if r else o.single([X+ox,0,z+sign*h])
            link(last,rim,key,v,t)
            last=rim
        if sign==1:
            # Sew the cord directly into the underside of the overhanging arm.
            taper(o,last,[hole[0],hole[3],hole[2],hole[1]],'red',.52,.98)
    return [o,l]
def sprig(o,root,span,width,up):
    T=unit(span)
    A=unit(V(up)-T*np.dot(up,T))
    B=np.cross(T,A)
    last=o.single(root)
    prev=0
    for t,w,h in [(.256,.5,.13),(.534,1,.17),(.797,.66,.108),(1,0,0)]:
        center=root+V(span)*t+A*np.linalg.norm(span)*h
        rim=o.ring(6 if w else 1,lambda a:center+B*w*width*sin(a)+A*(.024*cos(a)-.022*sin(a)**2)*w)
        o.join(last,rim,'leaf',prev,t)
        last,prev=rim,t
def goal():
    o,l=Net('soft'),Net('hard-light')
    # A stone mortise transitions directly into each planted cane.
    for sign in (-1,1):
        X=sign*6.30
        n=10
        shape=[(0,-1,0),(.77,-.76,.17),(1,-.12,.40),(.909,.524,.59),(.585,.951,.79),(.28,1,.93)]
        last=stone(o,(X,0,.094),(.552,.495,.39),n,shape,'moss',2.3 if sign==1 else 4.7,top_hole=.173)
        phase=.43*(2.3 if sign==1 else 4.7)
        prev=0
        rows=[(.096,.158),(.1,.196),(.141,.192),(.147,.15)]
        for z in (.18,.4,.62,.84):
            rows.extend([(z-.016,.154),(z,.182),(z+.012,.166),(z+.021,.149)])
        rows.extend([(.88,.16),(.889,.193),(.968,.193),(.978,.155),(1,.16)])
        for t,r in rows:
            z=.484+4.421*t
            rim=o.ring(n,lambda a:(X+r*cos(a+phase),r*sin(a+phase),z))
            o.join(last,rim,'bamboo',prev,t)
            last,prev=rim,t
        prev=.06
        for z,r,t in [(4.966,.195,.21),(5.098,.235,.48),(5.215,.199,.68),(5.284,.12,.836),(5.32,0,1)]:
            rim=o.ring(n if r else 1,lambda a:(X+r*cos(a+phase),r*sin(a+phase),z))
            o.join(last,rim,'gold',prev,t)
            last,prev=rim,t
        for i,t in enumerate([.4,.62,.84]):
            z=.484+4.421*t+.006
            y=(-1)**i
            a=V([X+sign*.185,.018*y,z])
            sprig(o,a,(sign*(.82-.045*(i%2)),-.22*y,.36+.11*sin(i+sign)),.132,(0,-.72*y,1))
            sprig(o,a+[0,.017*y,.048],(sign*.497,.34*y,.621-.06*i),.118,(0,.44*y,1))
    # suspended line
    def H(x):return 3.72+1.014*(x/6.15)**2
    for i in range(33):
        x=(i/16-1)*6.097
        T=unit([1,0,.0536*x])
        A=V([0,1,0])
        B=np.cross(T,A)
        rim=o.ring(6,lambda a:V([x,0,H(x)])+.036*(A*cos(a)+B*sin(a)))
        if i:o.join(last,rim,'rope',0,1)
        if i==0:o.join(o.single([x,0,H(x)]),rim,'rope',.18,.36)
        if i==32:o.join(rim,o.single([x,0,H(x)]),'rope',.36,.18)
        last=rim
    # Sixteen cloth pennants. Two curved faces and an uninterrupted sewn edge.
    for i in range(16):
        X=(i-7.5)*.759
        key='flag'+str(i%5)
        front={}
        back={}
        L={}
        drift=.046*sin(i*3.3)+.025
        for s,table in [(1,back),(-1,front)]:
            for j in range(4):
                v=j/3
                for k in range(j+1):
                    u=(2*k-j)/6
                    x=X+u*.69+drift*(1-v)**2
                    z=H(x)-.038-(1-v)*(.786+.04*cos(3*i))
                    y=.021*s+(.112*sin(i*1.54)+.132)*(1-v)**2+.078*sin(4.5*u+1.81*i)*sin(pi*v)
                    idx=o.point((x,y,z))
                    table[j,k]=idx
                    L[idx]=(u+.50,v)
        def panel(ids):
            o.face(key,ids,[L[x] for x in ids])
        for table in (front,back):
            for j in range(3):
                for k in range(j+1):
                    ids=[table[j,k],table[j+1,k+1],table[j+1,k]]
                    if k<j:ids.insert(1,table[j,k+1])
                    if len(ids)==3:panel(ids if table is front else ids[::-1])
                    else:
                        for tri in [[ids[0],ids[1],ids[2]],[ids[2],ids[3],ids[0]]]:
                            panel(tri if table is front else tri[::-1])
        edge=[(0,0),(1,1),(2,2),(3,3),(3,2),(3,1),(3,0),(2,0),(1,0)]
        for a,b in zip(edge,edge[1:]+edge[:1]):
            ids=[front[a],back[a],back[b],front[b]]
            o.face(key,ids,[L[front[a]],.91*V(L[back[a]])+[.045,.064],.91*V(L[back[b]])+[.045,.064],L[front[b]]])
    # one thin floating finish ribbon
    for i in range(13):
        x=-5.16+i*.86
        rim=[l.point((x,y,z)) for y,z in [(-.455,.025),(.455,.025),(.455,.055),(-.455,.055)]]
        if i:
            a=(i-1)%4/4
            b=a+.25
            for j in range(4):
                k=(j+1)%4
                v=[0,1,.994,.006]
                l.face('race',[last[j],last[k],rim[k],rim[j]],[(a,v[j]),(a,v[k]),(b,v[k]),(b,v[j])])
        if i in (0,12):
            ids=rim if i else rim[::-1]
            l.face('race',ids,[(.005,0),(.005,1),(.038,1),(.038,0)])
        last=rim
    return [o,l]
