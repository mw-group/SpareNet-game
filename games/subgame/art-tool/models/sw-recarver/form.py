"""Retopology drawn directly as contiguous rings. All stations and pattern drafts in mm."""
from controls import *
from math import pi
tau=2*pi
def weights(a,b,q):
    return {a:1-q,b:q}
class Model:
    def __init__(self,name):
        self.name=name;self.V=[];self.W=[];self.F=[];self.UV=[];self.labels=[]
    def add(self,p,w):
        self.V.append(p)
        self.W.append({w:1.} if isinstance(w,str) else {k:g for k,g in w.items() if g>1e-6})
        return len(self.V)-1
    def face(self,f,uv,tag):
        self.F.append(f);self.UV.append(uv);self.labels.append(tag)
    def stitch(self,a,b,tag,start,end,skip=(),seam=0):
        n=len(a)
        for i in range(n):
            j=(i+1)%n
            if i in skip:continue
            u=(i-seam)%n/n
            self.face([a[i],a[j],b[j],b[i]],[(u,start),(u+1/n,start),(u+1/n,end),(u,end)],tag)
    def close(self,a,tag,shift=0):
        ts=[tau*i/len(a)+shift for i in range(len(a))]
        self.face(a,[(.5+.49*cos(t),.5+.49*sin(t)) for t in ts],tag)
    def pose(self,f):
        if f is None:return np.array(self.V)
        if not hasattr(self,'influence'):
            self.influence=np.array([[w.get(n,0) for n in names] for w in self.W])
        mat=(self.influence@f.palette().reshape(len(names),12)).reshape(-1,3,4)
        return np.einsum('ijk,ik->ij',mat,np.column_stack((self.V,np.ones(len(self.V)))))
    def count(self):return sum(len(a)-2 for a in self.F)
# contour (level, half-width, front, back)
torso=[
 (841,178,108,123),(893,184,117,144),(945,171,113,127),(965,164,112,127),
 (1004,159,104,113),(1041,142,102,102),(1098,143,107,105),(1174,160,122,120),
 (1255,176,127,144),(1323,177,126,145),(1388,171,114,127),(1429,163,85,99),
 (1445,104,78,82)]
# intentional drop in the front of the draped kerchief
skull=[(1445,104,78,82),(1468,97,108,86),(1505,78,141,76),(1545,86,148,72),
 (1573,85,126,81),(1604,88,121,86),(1617,98,124,94),(1643,96,120,90),
 (1653,85,105,79),(1678,66,85,60),(1695,39,59,27)]
legs=[(841,96,0,86,110,110),(789,95,3,90,107,104),(717,99,12,86,105,94),
 (640,99,17,78,88,82),(556,99,21,69,78,68),(497,96,21,64,72,61),
 (455,96,13,64,67,60),(417,96,2,69,64,68),(394,97,2,54,54,63),
 (343,98,-9,53,50,66),(277,96,-13,46,43,54),(187,95,-9,34,38,38),
 (164,95,-7,44,44,48),(109,95,-3,41,49,52),(84,95,14,48,88,75),
 (60,95,57,57,139,124),(27,95,61,61,145,132),(0,95,61,58,142,129)]
arms=[(0,81,88,78),(57,91,79,80),(113,83,66,73),(191,64,63,64),
 (225,70,76,80),(262,79,82,81),(289,57,53,53),(335,43,42,45),
 (381,52,46,52),(441,49,41,45),(530,35,29,34),(602,27,24,29),
 (639,31,26,31),(668,43,35,46),(697,47,41,50),(729,46,40,50),
 (754,37,35,46),(768,25,22,39)]
def body():
    m=Model('body')
    loops=[]
    rows=torso+skull[1:]
    for i,(z,w,d,b) in enumerate(rows):
        ring=[]
        for j in range(16):
            t=(j-8)*pi/8
            u=sin(t);l=cos(t);a=abs(u);front=max(0,l);back=max(0,-l)
            x=w*u;y=l*(d if l>0 else b);h=z
            if i<=2:
                h-=front**4*(32,11,0)[i]
                x*=1+.04*front
            if i<=5:
                y-=back**15*[0,5,26,34,37,7][i]
                y-=back**8*8
            if 5<=i<=10:
                y+=5*sin(5*t+.013*z)*l-7*back**9
                y+=6*front**2
            if 8<=i<=11:
                x*=1-[.17,.085,.02,.02][i-8]*a**6
                if abs(a-.924)<.01:y*=1.31
                h-=[0,0,4,19][i-8]*a**5
            if i>=12:
                if i<16:
                    h-=[6,33,26,12][i-12]*front**4
                    h+=sin(t)*[7,11,7,4][i-12]
                    y+=12*front**14
                    if i==13:y+=27*front**5
                    if i==12:y+=31*front**3
                if i in (15,16,17):
                    x*=1+.138*front**4
                    y+=8*front**14
                    if i==17:h+=4*front
                    if a>.99:x*=1.16 if i==16 else 1.04
                    if i==16 and a>.99:y+=12
                    if i==17:h+=10*front**2
                    if i==15:h-=9*front**2
                if i in (18,19,20):
                    h+=8*front**2
                    h+=6*u*l+5*u
                    y-=4*front**4
                if i>=21:y+=14*l*l*(1-l*l)
            if i<5:
                q=sat((1020-h)/296)*(.86-.11*abs(l)**5)
                if not a>.05:q=0
                y-=front**3*[20,26,19,10,0][i]
                wt=weights('hips','leg'+('R' if x>0 else 'L'),q)
            elif i<8:wt=weights('hips','spine',smooth((z-1000)/147))
            elif i<12:
                q=smooth((abs(x)-58)/119)*[.4,.76,.9,.84][i-8]
                wt=weights('chest','shoulder'+('R' if x>0 else 'L'),q)
                if i==8: wt.update(chest=wt['chest']-.16,spine=.16)
            elif i==12:wt=weights('chest','neck',.38)
            elif i==13:wt={'chest':.22,'neck':.58,'head':.20}
            elif i==14:wt=weights('neck','head',.41)
            else:wt='head'
            ring.append(m.add(v(x,y,h)*.001,wt))
        if i:
            m.stitch(loops[-1],ring,'coat' if i<=12 else 'face',rows[i-1][0],z,[3,4,11,12] if i in (9,10,11) else range(5,11) if i in (16,17) else [])
        loops.append(ring)
    # crown of scalp
    centre=m.add(v(0,.017,1.70),'head')
    for i in range(16):
        def cap(t):return (.5+.49*cos(t*pi/8),.5+.49*sin(t*pi/8))
        m.face([loops[-1][i],loops[-1][(i+1)%16],centre],[cap(i),cap(i+1),(.5,.5)],'crown')
    bridge=m.add(v(0,0,.788),'hips')
    for k,s in sides.items():
        def idx(j):return (8+s*j)%16
        prev=[loops[0][idx(j)] for j in range(8,-1,-1)]+[bridge]
        for i,(z,x,y,w,d,b) in enumerate(legs[1:],1):
            r=[]
            for j in range(10):
                t=(j-4)*pi/5
                u=cos(t);l=sin(t)
                xx=x+w*u;yy=y+(d if l>0 else b)*l;zz=z
                if i<=3:
                    xx+=.12*w*max(0,-u)**2
                    yy-=max(0,l)**3*(19 if i==1 else 4 if i==2 else 0)
                    zz+=max(0,-l)**3*(32-8*i)+max(0,-u)**3*(18-5*i)
                if 2<=i<=7:
                    xx+=u*6*sin(3*t+.017*z)
                    yy+=l*7*sin(4*t+.029*z)
                    zz+=9*sin(2*t+.021*z)
                if i in (7,8):zz+=12*l+4*u
                if i>=14:
                    xx=x+w*u*(1.07+.14*l)-7*l
                    yy=y+(d if l>0 else b)*l*1.05
                    if i in (14,15):zz-=max(l,0)**2*(12 if i==14 else 3)
                    if i==17:zz+=max(0,l)**2*4
                if i<=3:
                    wt=weights('hips','leg'+k,[0,.72,.94,1][i]-.07*abs(l)**3*(i==1))
                elif i<12:wt=weights('leg'+k,'shin'+k,mix(smooth((577-z)/189),sat((650-z)/330),max(0,-l)**.64))
                else:wt=weights('shin'+k,'foot'+k,smooth((167-z)/89))
                r.append(m.add(v(s*xx,yy,zz)*.001,wt))
            m.stitch(prev,r,'leg'+k,legs[i-1][0],z,seam=9)
            prev=r
        m.close(prev,'sole'+k,-4*pi/5)
        # 10 point armscye follows collarbone, pectoral and latissimus
        prev=[loops[8][idx(j)] for j in (5,4,3)]+[loops[i][idx(3)] for i in (9,10)]+[loops[11][idx(j)] for j in (3,4,5)]+[loops[i][idx(5)] for i in (10,9)]
        D=down[k];L=v(-s*D[2],0,s*D[0])
        c=bones['arm'+k][1]
        for i,(d,above,below,w) in enumerate(arms[1:],1):
            r=[]
            for j in range(10):
                t=(j-1)*pi/5
                u=-cos(t);l=sin(t)
                h=d
                a=(above if u>0 else below)*u
                b=l*w
                if i<=3:
                    a+=10-4*i
                    if i==1:h-=20*max(u,0)**2
                    b+=7
                    if i==2:h+=11*l
                if 3<=i<=6:
                    h+=10*sin(t+.4)+6*sin(3*t+i)
                    a+=5*sin(3*t+i)
                if 7<=i<=11:
                    b+=[-5,7,10,7,3][i-7]
                    a+=[-5,2,8,5,2][i-7]+3*sin(t*3+.025*h)
                    h+=6*l
                if i>=13:
                    a*=1.06
                    b*=1.08
                    if i in (13,14,15,16):
                        # extensor ridge of the thumb and the heel of a clenched palm
                        thumb=[.65,1,.69,0][i-13]*max(0,l)**2
                        a-=21*thumb
                        b+=10*thumb
                        h+=8*l
                    if i==17:
                        h+=3*l+5*(1-l*l)
                        a+=6*u**3
                    if i==15:a+=3*u
                    if i==16:a+=6*u
                    if i==14:h-=9*max(0,l)
                p=c+.001*(D*h+L*a+Y*b)
                if i==1:
                    p=mix(p,m.V[prev[j]],.19+.21*max(-u,0))
                    p+=.014*L*max(u,0)
                if i<=3:wt=weights('shoulder'+k,'arm'+k,smooth((d+8-13*u)/133))
                elif i<11:wt=weights('arm'+k,'fore'+k,mix(smooth((d-256)/160),sat((d-214)/242),max(0,l)**.5))
                else:wt=weights('fore'+k,'hand'+k,smooth((d-587)/89))
                r.append(m.add(p,wt))
            m.stitch(prev,r,'arm'+k,arms[i-1][0],d,seam=1)
            prev=r
        centre=m.add(c+.778*D,'hand'+k)
        def cap(j):
            t=(j-1)*pi/5
            return (.5+.49*cos(t),.5+.49*sin(t))
        for j in range(10):
            i=(j+1)%10
            m.face([prev[j],prev[i],centre],[cap(j),cap(i),(.5,.5)],'fist'+k)
        # Goggle cups open into the face, lower side higher in relief
        prev=[loops[i][idx(j)] for i,j in [(16,3),(17,3),(17,2),(17,1),(17,0),(16,0),(15,0),(15,1),(15,2),(15,3)]]
        for i,(y,radius) in enumerate(((120,37),(138,36),(153,36),(158,30))):
            r=[]
            for j in range(10):
                t=j*pi/5
                x=42+radius*cos(t);z=1574+radius*sin(t)
                yy=y-.238*(x-42)-(.16*(z-1574) if not i else 0)
                r.append(m.add(.001*v(x*s,yy,z),'head'))
            if r:
                for j in range(10):
                    a=(j+1)%10
                    def lens(idx,row):
                        d=[.353,.321,.283,.225,.50][row]
                        return (.5+d*cos(idx*pi/5),.5+d*sin(idx*pi/5))
                    m.face([prev[j],prev[a],r[a],r[j]],[lens(j,i-1),lens(a,i-1),lens(a,i),lens(j,i)],'lens'+k)
            prev=r
        m.face(r,[lens(j,3) for j in range(10)],'lens'+k)
    # Slit apron tab. The leather is seen on both sides during the swing.
    prev=None
    for i,(z,w,y) in enumerate(((961,106,124),(873,51,194),(725,61,214),(579,76,212))):
        r=[]
        for j in range(5):
            l=(j-2)*.5
            x=l*w+[0,1,1,6][i]
            h=z+(abs(l)*78+[7,-18,-26,6,-18][j] if i==3 else 6*l)
            b=y-(22 if i<2 else 50)*l*l+([1,8,-3,4,-1][j])*i
            r.append(m.add(.001*v(x,b,h),weights('hips','apron',[0,.78,1,1][i])))
        if i:
            for j in range(4):m.face([prev[j],prev[j+1],r[j+1],r[j]],[(j/4,(i-1)/3),((j+1)/4,(i-1)/3),((j+1)/4,i/3),(j/4,i/3)],'tab')
        prev=r
    # Knotted cloth tails share an angled join
    for j in range(2):
        prev=None
        for i,(x,y,z,w) in enumerate([(-45,-82-13*j,1630+10*j,15),(-76,-111-23*j,1623+21*j,26),(-89,-127-36*j,1591+57*j,26),(-112-43*j,-132-65*j,1490+89*j,11)]):
            r=[]
            for side in (-1,1):
                r.append(m.add(.001*v(x+side*w+19*j,y-side*9,z+side*(10+j*8)),'head'))
            if prev:m.face([*prev,*r[::-1]],[(0,(i-1)/3),(1,(i-1)/3),(1,i/3),(0,i/3)],'tie'+str(j))
            prev=r
    # Round out the rolled sleeves, the thumb root, cheekbones, boot collar
    # and the knee of the folded trousers with extra supporting rings.
    def support(tag,station,factor,axis,gain,bias=O):
        lookup={};fragment=[]
        for row,us,n in zip(m.F,m.UV,m.labels):
            if tag!=n or len(row)!=4 or abs(us[0][1]-station)>.01:continue
            a,b,c,d=row
            nn=[]
            for j,k in [(a,d),(b,c)]:
                if (j,k) not in lookup:
                    p=mix(m.V[j],m.V[k],factor)
                    q=p-axis[0];out=q-axis[1]*(q@axis[1])
                    tangent=unit(out)
                    dis=gain(tangent) if callable(gain) else gain
                    w={n:mix(m.W[j].get(n,0),m.W[k].get(n,0),factor) for n in set(m.W[j])|set(m.W[k])}
                    lookup[j,k]=m.add(p+dis*tangent+bias,w)
                nn.append(lookup[j,k])
            e,f=nn
            new=[tuple(mix(np.array(us[0]),np.array(us[3]),factor)),tuple(mix(np.array(us[1]),np.array(us[2]),factor))]
            fragment.append(([e,f,c,d],new+us[2:],tag))
            row[2:]=[f,e];us[2:]=new[::-1]
        for r in fragment:m.face(*r)
    for k,s in sides.items():
        J=(bones['arm'+k][1],down[k])
        M=(v(.095*s,.01,0),Z)
        support('arm'+k,191,.70,J,.008)
        support('arm'+k,262,.54,J,.012,-.004*Y)
        support('arm'+k,668,.54,J,lambda d:.016*max(0,d[1])**2+.002)
        support('arm'+k,729,.57,J,lambda d:.0035+.006*max(0,d[1])**2)
        support('leg'+k,556,.59,M,lambda d:.007+.005*max(0,d[1]))
        support('leg'+k,417,.52,M,.006)
    support('face',1468,.49,(v(0,0,0),Z),.009)
    # remove points inside the socket and arm openings
    used=sorted({j for f in m.F for j in f})
    lut={j:i for i,j in enumerate(used)}
    m.V=[m.V[j] for j in used];m.W=[m.W[j] for j in used]
    m.F=[[lut[j] for j in f] for f in m.F]
    return m
def equipment():
    def lathe(m,n,tag,bone,origin,D,U,V,rows,caps,shape=1):
        last=None
        for i,(t,w,d) in enumerate(rows):
            r=[]
            for j in range(n):
                a=tau*j/n
                x=np.clip(cos(a)*shape,-1,1);y=np.clip(sin(a)*shape,-1,1)
                p=origin+.001*(D*t+U*(x*w)+V*(y*d))
                if tag=='end' and i:
                    p+=.001*v(14*sin(i*1.7),-19*sin(i*.94)-5*i,0)
                    if i==len(rows)-1:p+=.001*Z*(17*sin(2*a)+10*cos(a))
                r.append(m.add(p,bone))
            if i:m.stitch(last,r,tag,rows[i-1][0],t)
            elif caps[0]:m.close(r,caps[0])
            last=r
        if caps[1]:m.close(r,caps[1])
    m=Model('chisel')
    lathe(m,6,'iron','gripR',grip['R'],-Y,down['R'],np.cross(-Y,down['R']),[(-250,25,24),(-229,26,23),(-200,17,17),(935,15,15),(1120,24,14),(1250,26,7)],['poll','edge'])
    a=Model('mallet')
    c=grip['L']
    D=down['L'];L=np.cross(Y,D)
    lathe(a,6,'wood','gripL',c,Y,D,L,[(-123,22,23),(-93,18,18),(74,16,16),(156,24,24)],['heel',None])
    lathe(a,8,'maul','gripL',c+.229*Y,D,Y,L,[(-96,58,58),(-78,72,72),(69,74,74),(97,60,60)],['strike','butt'],1.13)
    r=Model('rope');e=Model('end')
    lathe(r,6,'rope','rope1',belt,Z,X,Y,[(0,20,20),(6000,20,20)],[None,None])
    lathe(e,6,'end','rope2',belt,-Z,X,-Y,[(0,22,22),(105,20,20),(290,18,18),(391,28,27)],[None,'fray'])
    return [m,a,r,e]
def assemble():
    models=[body(),*equipment()]
    print('triangles',[(m.name,m.count()) for m in models],sum(m.count() for m in models))
    return models
