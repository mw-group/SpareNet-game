"""Galley pickups. Profiles in centimetres. X right, Y aft, Z up."""
from math import *
import numpy as np

rects={'fish':(0,0,500,292),'fork':(500,0,168,194),'sail':(500,194,168,98),
       'pale':(668,0,356,146),'tan':(668,146,356,146),
       'sun':(0,292,288,288),'coal':(288,292,288,288),
       'sunbase':(0,292,38,38),'coalbase':(288,292,38,38)}
for i in range(4):
    rects[f'slice{i}']=(576+224*(i%2),292+144*(i//2),224,144)
for i,k in enumerate(['fresh','pink','crisp']):
    rects[k]=(0,580+148*i,548,148)
for i,k in enumerate(['fan','cod0','cod1','cod2','bite0','bite1','bite2','bite3']):
    rects[k]=(548+238*(i%2),580+111*(i//2),238,111)

class Skin:
    def __init__(self):
        self.v=[]; self.p=[]; self.faces=[]; self.uv=[]; self.patches=[]
    def point(self,xyz,local):
        self.v.append(xyz)
        self.p.append(local)
        return len(self.v)-1
    def draw(self,patch,corners):
        # Corners are (vertex id, u, v). Keep a six texel gutter on every side.
        x,y,w,h=rects[patch]
        def tri(i,j,k):
            a=[corners[q] for q in (i,j,k)]
            self.faces.append([v for v,s,t in a])
            self.uv.append([(x+6+(w-12)*s,y+6+(h-12)*t) for v,s,t in a])
            self.patches.append(patch)
        if len(corners)==3:
            tri(0,1,2)
        else:
            a,b,c,d=[np.asarray(self.v[v]) for v,s,t in corners]
            if np.linalg.norm(a-c)<=np.linalg.norm(b-d):
                tri(0,1,2);tri(0,2,3)
            else:
                tri(0,1,3);tri(1,2,3)
    def strip(self,key,rr,uu,ww=None,seam=0,skip=None,vt=None):
        # One UV island down the length of a continuous loft. Seam underneath.
        count=max(map(len,rr))
        ww=ww or [1]*len(rr)
        def pt(i,j):
            ring=rr[i]
            if len(ring)==1: return (ring[0],uu[i],.5)
            t=vt[j] if vt is not None else j/count
            return (ring[(seam+j)%count],uu[i],.5+(t-.5)*ww[i])
        for i in range(len(rr)-1):
            for j in range(count):
                if skip and skip(i,(seam+j)%count):continue
                ab=[pt(i,j),pt(i,j+1)] if len(rr[i])>1 else [pt(i,j)]
                dc=[pt(i+1,j+1),pt(i+1,j)] if len(rr[i+1])>1 else [pt(i+1,j)]
                self.draw(key,ab+dc)
    def endstrip(self,key,rr,uu,ww):
        # A fan ends in a scalloped edge. Continue around the rim into the underside.
        n=len(rr[0])//2
        def pt(i,j,under):
            v=rr[i][(-j if under else j)%(2*n)]
            return (v,.5+(j/n-.5)*ww[i],.5+(-1 if under else 1)*(.5-uu[i]))
        for under in (False,True):
            for i in range(len(rr)-1):
                for j in range(n):
                    self.draw(key,[pt(i,j,under),pt(i,j+1,under),pt(i+1,j+1,under),pt(i+1,j,under)])
        for j in range(n):
            a=[pt(-1,j,False),pt(-1,j+1,False),pt(-1,j+1,True),pt(-1,j,True)]
            if j==0:a=a[:-1]
            if j==n-1:a.pop(2)
            self.draw(key,a)
    def fit(self,bounds):
        keep,indices=np.unique(self.faces,return_inverse=True)
        self.faces=indices.reshape(-1,3).tolist()
        a=np.array(self.v)[keep]
        self.v=bounds.min(0)+((a-a.min(0))/np.ptp(a,axis=0))*np.ptp(bounds,axis=0)
        self.p=np.array(self.p,float)[keep]
        self.uv=np.array(self.uv,float)
        # Consistent orientation across strips and caps, including any branch.
        adjacency={}; graph=[[] for f in self.faces]
        for i,f in enumerate(self.faces):
            for a,b in zip(f,f[1:]+f[:1]):
                key=tuple(sorted((a,b)))
                adjacency.setdefault(key,[]).append((i,a<b))
        for k,v in adjacency.items():
            assert len(v)==2,(k,v)
            (a,x),(b,y)=v
            graph[a].append((b,x==y))
            graph[b].append((a,x==y))
        self.shells=[]; seen={}
        for fi in range(len(self.faces)):
            if fi in seen:continue
            seen[fi]=False; group=[fi]
            for i in group:
                for j,flip in graph[i]:
                    value=seen[i]^flip
                    if j not in seen:seen[j]=value;group.append(j)
                    assert seen[j]==value
            f=np.array([self.faces[i] for i in group])
            a,b,c=self.v[f].transpose(1,0,2)
            invert=np.sum(np.sum(a*np.cross(b,c),axis=1)*[(-1 if seen[i] else 1) for i in group])<0
            for i in group:
                if seen[i]^invert:
                    self.faces[i].reverse()
                    self.uv[i]=self.uv[i,::-1]
            self.shells.append(np.unique(f))
        self.faces=np.array(self.faces)
        return self

def eggs(m):
    for side,(key,cx,cy,rx,h,lean) in enumerate([('pale',-9.68,-3.5,9.76,22.25,-1.95),('tan',9.65,3.35,9.69,23.55,1.04)]):
        def add(z,t,r):
            x,y=r*cos(t),r*sin(t)
            return m.point((cx+rx*x+lean*z,cy+rx*y+(.65 if side else -.3)*z,(1+z)*h*.5),(x,y,z))
        rr=[[add(-1,0,0)]]
        for z,r in [(-.915,.482),(-.658,.839),(-.269,1.0),(.102,.978),(.442,.839),(.732,.613),(.93,.329)]:
            rr.append([add(z,2*pi*j/12+pi*(.25+side*.09),r) for j in range(12)])
        rr.append([add(1,0,0)])
        m.strip(key,rr,[0,.113,.246,.397,.562,.712,.839,.937,1],[0,.63,.89,1,1,.93,.845,.645,0])
def disk(m,key):
    fried=key=='sun'
    n=22 if fried else 20
    rr=[]
    if fried:
        # Sharp cooked lip, soft ridges around white, small well at yolk.
        pro=[(0,10),(.213,9.51),(.329,8.51),(.416,6.68),(.451,4.56),(.522,3.98),(.665,3.43),(.836,3.67),(.958,2.96),(1.012,1.9),(.963,.54),(0,0)]
        uv=[0,.17,.295,.389,.47,.52,.636,.777,.86,.929,1]
    else:
        pro=[(0,0)]+[(r,0) for r in (.213,.315,.422,.534,.655,.763,.862,.951,1.01,.963)]+[(0,0)]
        uv=[0,.106,.22,.339,.451,.562,.662,.753,.833,.92,1]
    for i,(r,h) in enumerate(pro):
        row=[]
        for j in range(n if r else 1):
            a=2*pi*j/n
            if fried:
                # Offset sunny centre and give white a broken three-leaf contour.
                l=max(0,(r-.45)/.55)
                ph=a+.045*l*sin(7*a)
                R=r*(1+l*(-.115*sin(3*a)+.042*sin(5*a+.7)+.048*sin(8*a+1.3)+.014*cos(10*a)))
                x=R*cos(ph)+.048*(1-l); y=R*sin(ph)-.056*(1-l)
                z=h+(min(1,l*2)*(.83 if i<9 else .39)*(.47*sin(6*a+.66*i)+.29*cos(9*a+.24*i)+.18*cos(4*a)) if i<10 else 0)
            else:
                ph=a+.032*r*sin(6*a+.5)
                l=min(1,r*1.22)
                R=r*(1+l*(-.158*sin(3*a)+.032*cos(5*a-.3)+.033*sin(8*a+1)))
                x=R*cos(ph); y=R*sin(ph)
                peaks=[(0,.52,1),(-.489,-.298,.86),(.479,-.324,.795)]
                near=max(k*exp(-((x-xx)**2+(y-yy)**2)*4.8) for xx,yy,k in peaks)
                foot=1 if i<8 else [1,.63,.135,0][i-8]
                z=(7.41+9.4*near**.72-1.48*r*r+.43*cos(14*x+4*y)*sin(11*y))*foot
            row.append(m.point((18*x,17*y,z),(x,y,r)))
        rr.append(row)
    def get(i,j,base=False):
        k=rr[i][j%len(rr[i])]
        a=2*pi*j/n
        r=(1 if i==10 else 0) if base else uv[i]
        return k,.5+.5*r*cos(a),.5+.5*r*sin(a)
    for i in range(11):
        for j in range(n):
            f=[get(i,j,i==10),get(i+1,j,i==10)]
            if i!=10:f.append(get(i+1,j+1))
            if i!=0:f.append(get(i,j+1,i==10))
            m.draw(key+('base' if i==10 else ''),f)

def whole(m):
    # Fish laid on one cheek, head left. The plane of the fork is XY.
    prof=[(-26,0,-1.72,0,6.52),(-25.13,3.4,-1.47,3.05,6.9),(-22.7,6.58,-1.03,5.43,7.29),
          (-19.5,8.50,-.73,6.92,7.75),(-15.4,9.99,-.42,8.14,8.37),
          (-11,10.66,-.28,8.97,9.02),(-6,10.94,-.21,9.28,9.24),
          (-1.3,10.51,-.22,9,9.08),(3.4,9.48,-.29,8.25,8.67),
          (8,7.91,-.49,6.87,8.1),(12.55,5.76,-.53,5.26,7.5),
          (19.17,2.89,.12,2.68,7.23)]
    rr=[]
    for i,(x,r,y,h,z) in enumerate(prof):
        ring=[]
        for j in range(16 if r else 1):
            t=j*pi/8
            X=x
            Y=y+r*cos(t)
            Z=z+h*sin(t)
            ring.append(m.point((X,Y,Z),(X,cos(t)*r,sin(t)*r)))
        rr.append(ring)
    # Remove the two faces across the ridge wherever the dorsal grows out.
    m.strip('fish',rr,[0,.068,.133,.218,.32,.427,.533,.635,.736,.821,.91,1],
            [0,.66,.841,.945,1,1,1,1,.974,.918,.823,.604],12,
            lambda i,j: 5<=i<9 and j in [15,0],
            [0,.025,.05,.083,.135,.213,.31,.399,.485,.57,.654,.735,.81,.867,.919,.962,1])
    # Swept dorsal fin.
    base=[rr[i][1] for i in range(5,10)]+[rr[9][0]]+[rr[i][15] for i in range(9,4,-1)]+[rr[5][0]]
    fr=[base]
    for k,row in enumerate([
        [(-9.4,11.38),(-5.22,12.23),(-.56,12.25),(4.37,11.35),(8.38,9.5),(9,8.33)],
        [(-7.0,12.65),(-3.2,14.18),(1.04,14.87),(5.37,13.51),(8.75,10.92),(9.79,9.52)],
        [(-4.12,13.79),(-1.56,15.19),(2.38,15.73),(6.28,14.16),(9.45,12.06),(10.54,10.52)]
        ]):
        ring=[]
        for j in range(12):
            a=j if j<=5 else (10-j if j<11 else 0)
            x,y=row[a]
            if j==11: x-=1.25;y-=.58
            z=9.2-.065*x+([2.05,1.19,.60][k] * (1 if j<5 else -1 if 5<j<11 else 0))
            ring.append(m.point((x,y,z),(x,y,z-9.2+.065*x)))
        fr.append(ring)
    fr=[r[-1:]+r[:-1] for r in fr]
    m.endstrip('sail',fr,[0,.211,.352,.457],[1,.96,.907,.83])
    fork=[rr[-1]]
    for k,(x0,w,thick) in enumerate([(21.55,5.15,2.23),(24.24,7.36,1.79),(26.83,8.79,1.52),(29.4,9.42,.69)]):
        row=[]
        for j in range(16):
            h=j if j<=8 else 16-j
            d=abs(h-4)
            f=[0,.19,.58,1][k]
            x=x0+[-3.56,-.94,1.93,3.58,2.12][d]*f
            y=.12+w*(cos(pi*j/8)*(1-f)+[1,.819,.54,.24,0,-.24,-.54,-.819,-1][h]*f)
            x+=.38*y/w*f
            z=7.26+.11*(x-19.1)+.75*f*(y/w)**2+thick*(0 if d==4 else (1 if j<8 else -1)*[.79,.90,1,.89,0][d])
            row.append(m.point((x,y,z),(x,y-.12,z-7.26)))
        fork.append(row)
    m.endstrip('fork',fork,[0,.125,.238,.354,.475],[.37,.563,.817,.934,.99])
def shrimp(m,key):
    # Five segments taper into the telson. A single ring sequence even through the fan.
    fried=key=='crisp'
    rr=[]
    # coordinate along the curl, girth, and ripple around each joint
    seg=[(-.51,.0),(-.33,.57),(-.16,.862),(.18,1.014),(.59,1.026),
         (1,.899),(1.25,1.015),(1.63,.996),(2,.84),(2.26,.971),(2.65,.929),
         (3,.764),(3.24,.887),(3.65,.834),(4,.652),(4.19,.721),(4.58,.639),(5,.411)]
    def center(u):
        a=3.145+.79*u
        return np.array([-3+13.97*cos(a),.15+13.79*sin(a),6.66-.35*u+.44*cos(u*1.36)]),np.array([cos(a),sin(a),0])
    for i,(u,r) in enumerate(seg):
        row=[]
        for j in range(12 if i else 1):
            t=j*pi/6
            du=0 if i in (0,17) else .06*cos(t)+.065*sin(2*t+u*.78)
            pos,d=center(u+du)
            f=r
            if fried and i not in (0,17):
                f= .978*r+.042+.047*sin(j*94.55+i*32)+.036*sin(24.12*j-18.41*i)
            xyz=pos+d*7.87*cos(t)*f+[0,0,6.97*f*sin(t)]
            row.append(m.point(xyz,(u,cos(t)*r,sin(t)*r)))
        rr.append(row)
    m.strip(key,rr,[(u+.51)/5.51 for u,r in seg],[min(1,.48+.57*r) for u,r in seg],9,vt=[0,.049,.109,.189,.291,.40,.5,.60,.709,.811,.891,.951,1])
    base,d=center(5)
    fr=[rr[-1]]
    for i,(l,w,h) in enumerate([(1.65,3.64,2.16),(4.14,5.21,1.95),(6.80,6.48,1.62),(9.18,7.28,1.19),(10.87,7.29,.82)]):
        row=[]
        f=l/10.79
        for j in range(12):
            b=min(j,12-j)
            co=(1-f)*cos(pi*j/6)+f*[1,.691,.367,-.036,-.392,-.713,-1][b]
            ext=[-1.87,1.09,-.87,2.25,-1.07,.825,-1.74][b]*f**2.6
            z=base[2]+.275*l+.049*l**1.63+.75*co*f+(.37 if b%2 else -.17)*f
            z+=h*(1 if j<6 else -1)*[0,.9,.773,1,.773,.90,0][b]
            a=2.343+.27*f
            x=base[0]+(l+ext)*cos(a)+co*w*sin(a)
            y=base[1]+(l+ext)*sin(a)-co*w*cos(a)
            row.append(m.point((x,y,z),(5+f,co,1 if j<6 else -1)))
        fr.append(row)
    m.endstrip('fan',fr,[0,.098,.207,.31,.395,.465],[.54,.651,.854,.945,1,.978])

def portions(m,sort):
    cut=sort=='slice'
    fried=sort=='bite'
    # Each fish piece has its own outline, cross-grain and colour variation.
    if cut:
        layout=[(-16.6,-.41,0,14),(-5.72,.51,.09,14),(5.79,-.04,.03,14),(16.72,.68,0,14)]
    else:
        layout=[(-9.51,-7.35,0,4),(9.32,-7.94,0,26),(1.0,9.81,0,-33)]
        if fried:layout.append((-.7,-.78,11.12,-14))
    for i,(cx,cy,z0,ang) in enumerate(layout):
        a=radians(ang)
        if cut:
            rx,ry,h=5.03,12.05-.25*cos(i*2),5.47
        else:
            rx,ry,h=8.09,8.05,5.74 if fried else 6.27
        rr=[]
        if fried:
            profile=[(0,-1),(.759,-.726),(1,-.04),(.737,.709),(0,1),(-.727,.716),(-1,.08),(-.743,-.742)]
        else:
            profile=[(0,-1),(.76,-.937),(.971,-.57),(.988,.412),(.737,.883),(0,1),(-.698,.925),(-.98,.54),(-.974,-.53),(-.768,-.946)]
        layers=[(-1,0),(-.962,.673),(-.778,.959),(-.31,1),(.284,.982),(.731,.947),(.954,.656),(1,0)]
        for k,(y,r) in enumerate(layers):
            row=[]
            for j,(x,z) in enumerate(profile if r else [(0,0)]):
                skew=1+.047*sin(2.6*i+.52*k+1.7*j)+(.092*cos(12.8*k-8.6*j+7*i) if fried else (.028 if cut else .045)*sin(7*j+4*k+i))
                X=x*r*skew
                Y=y*(1-.024*x*r)+(.027*sin(j*5+i)*r if r else 0)
                Z=z*r*skew
                if cut:
                    X+=.14*Z+.12*(y*y-.55)
                    Y+=.114*Z
                    Z+=.062*y+.064*X-.139*max(y,0)**2
                else:
                    X+=.093*Z+.107*(y*y-.55)+.042*i*Y
                    Z+=.114*Y-.103*X-.047*X**2
                real=(cx+rx*X*cos(a)-ry*Y*sin(a),cy+rx*X*sin(a)+ry*Y*cos(a),z0+h*(1+Z))
                if fried and i==3:
                    # Set the last piece on the three rounded shoulders below it.
                    px,py,pz=real
                    real=px,py,pz-.04453*px-.04585*py-1.2831
                row.append(m.point(real,(X,Y,Z)))
            rr.append(row)
        m.strip(sort+str(i),rr,[0,.093,.207,.397,.617,.80,.92,1],[0,.809,.968,1,1,.975,.794,0],
                vt=[0,.046,.117,.24,.374,.5,.626,.76,.883,.954,1] if not fried else [0,.059,.18,.346,.5,.654,.82,.941,1])
def shape(k,ref):
    m=Skin()
    if k=='egg-raw':eggs(m)
    elif k=='egg-fried':disk(m,'sun')
    elif k=='burnt':disk(m,'coal')
    elif k=='fish-raw':whole(m)
    elif k.startswith('fish-'):portions(m,{'cut':'slice','boiled':'cod','fried':'bite'}[k.split('-')[1]])
    else:shrimp(m,{'raw':'fresh','boiled':'pink','fried':'crisp'}[k.split('-')[1]])
    return m.fit(ref)
