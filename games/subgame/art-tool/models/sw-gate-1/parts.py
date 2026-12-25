"""Station lofts and shaped strip meshes. Coordinates stay in Blender metres."""
from math import sin,cos,pi,sqrt,dist
from random import Random
import numpy as np
import bpy
import atlas as A
from collections import Counter,defaultdict

def rect(u=0,v=0,U=1,V=1):
    return [(u,V),(U,V),(U,v),(u,v)]
def tile(i,mirror=False):
    a,b=i*.25+.001,(i+1)*.25-.001
    return (b,a) if mirror else (a,b)
def ring(x,y,z,rx,ry,n=8,phase=0):
    return [(x+rx*cos(2*pi*i/n+phase),y+ry*sin(2*pi*i/n+phase),z) for i in range(n)]
def cham(x,y,z,a,b,c,d):
    return [(x+u,y+v,z) for u,v in ((-a+c,-b),(a-c,-b),(a,-b+d),(a,b-d),(a-c,b),(-a+c,b),(-a,b-d),(-a,-b+d))]
def cut(row,i):
    return row[i:]+row[:i]
class Clay:
    def __init__(self,name):
        self.name=name
        self.xyz=[];self.ids={}
        self.faces=[];self.coords=[]
    def vid(self,p):
        key=tuple(round(float(x),6) for x in p)
        if key not in self.ids:
            self.ids[key]=len(self.xyz)
            self.xyz.append(key)
        return self.ids[key]
    def face(self,points,key,st=None,reverse=False):
        if st is None:st=rect()
        if len(st)!=len(points):raise ValueError((key,st,points))
        ids=[self.vid(p) for p in points]
        assert len(set(ids))==len(ids),(key,points)
        self.faces.append(ids[::-1] if reverse else ids)
        self.coords.append([A.uv(key,*p) for p in (st[::-1] if reverse else st)])
    def lid(self,points,key,rangeUV=(0,0,1,1),axes=(0,1),reverse=False):
        u,v,U,V=rangeUV
        xy=np.array(points)[:,axes]
        norm=(xy-xy.min(0))/np.maximum(xy.max(0)-xy.min(0),.00001)
        self.face(points,key,[(u+(U-u)*s,V+(v-V)*t) for s,t in norm],reverse)
    def build(self,mat):
        md=bpy.data.meshes.new('hard')
        md.from_pydata(self.xyz,[],self.faces)
        md.update()
        uv=md.uv_layers.new(name='UVMap')
        uv.data.foreach_set('uv',np.array([p for f in self.coords for p in f],'f').ravel())
        md.materials.append(mat)
        obj=bpy.data.objects.new(self.name,md)
        bpy.context.collection.objects.link(obj)
        assert not md.validate(),self.name
        md.calc_loop_triangles()
        edges=Counter()
        for f in self.faces:
            for a,b in zip(f,f[1:]+f[:1]):
                edges[a,b]+=1
        assert max(edges.values())==1,(self.name,[(self.xyz[a],self.xyz[b]) for (a,b),c in edges.items() if c>1][:6])
        assert min(t.area for t in md.loop_triangles)>1e-7,self.name
        print(self.name,len(md.loop_triangles),'triangles,',sum((b,a) not in edges for a,b in edges),'boundary edges')
        return obj
def strip(a,b,i):
    j=(i+1)%len(a)
    return [a[i],a[j],b[j],b[i]]
def road():
    m=Clay('sw-road')
    r=Random(91)
    rows=[]
    for j in range(7):
        row=[]
        for i in range(7):
            x=i*4/6-2
            y=j*4/6-2
            z=0
            if i and i<6 and j and j<6:
                x+=r.uniform(-.18,.18)
                y+=r.uniform(-.19,.19)
                z=r.uniform(-.029,.029)
            row.append((x,y,z))
        rows.append(row)
    def flag(pts):m.face(pts,'road',[(x/4+.5,.5-y/4) for x,y,z in pts])
    for j in range(6):
        for i in range(6):
            pts=strip(rows[j],rows[j+1],i)
            if (i,j) in ((0,1),(2,1),(3,4),(3,2),(5,0),(4,3),(0,5),(1,3)):
                x,y,z=np.mean(pts,0)
                v=(x+.035,y-.068,r.uniform(-.026,.026))
                for k in range(4):flag([pts[k-1],pts[k],v])
            else:flag(pts)
    return m

def steps():
    m=Clay('sw-steps')
    r=Random(1229)
    xs=[-2,-1.39,-.82,-.14,.54,1.36,2]
    row=[(x,-2,0) for x in xs]
    for j in range(10):
        y,z=-2+.4*j,.2*(j+1)
        front=[];back=[];us=[]
        for i,x in enumerate(xs):
            if i==0 or i==6:
                front.append((x,y,z));back.append((x,y+.4,z))
                us.append(i/6)
            else:
                h=1-(x/2)**2
                dx=r.uniform(-.14,.14)
                depth=h*r.uniform(.006,.044) if j else 0
                low=(r.uniform(.018,.048)*h + r.uniform(-.012,.005))
                front.append((x+dx,y+depth,z-low))
                back.append((x+dx*.91,y+.4+(r.uniform(-.028,.028) if j<9 else 0),z-r.uniform(.001,.013)*h if j<9 else z))
                us.append(.5+(x+dx)/4)
        u0,u1=[(0,1),(.83,.04),(.165,1),(.998,.054),(.853,0),(.07,.944),(.97,.21),(.08,.911),(.96,.018),(.018,.866)][j]
        chip=[3,1,4,2,1,3,2,4,1,3][j]
        for i in range(6):
            lo,hi=(u0,u1) if i<3 else (u1,u0)
            if i<3:s,t=us[i]/us[3],us[i+1]/us[3]
            else:s,t=(us[i]-us[3])/(1-us[3]),(us[i+1]-us[3])/(1-us[3])
            a=lo+s*(hi-lo)*.888;b=lo+t*(hi-lo)*.888
            if i>=3:a+=.112*(hi-lo);b+=.112*(hi-lo)
            fa,fb=front[i:i+2]
            if i==chip:
                mid=tuple((np.array(fa)*.32+np.array(fb)*.68+[0,.060 if j else 0,-.036]).tolist())
                # Include the chipped nose in both faces, with an interior fan on each side.
                rise=[row[i],row[i+1],fb,mid,fa]
                tread=[fa,mid,fb,back[i+1],back[i]]
                uv1=rect(a,0,b,1);uv2=rect(a,0,b,1)
                u=.32*a+.68*b
                uv1.insert(3,(u,.035));uv2.insert(1,(u,.93))
                for f,uv,k,pivot in [(rise,uv1,'rise'+str(j%2),3),(tread,uv2,'step'+str((j//2)%2),1)]:
                    f=cut(f,pivot);uv=cut(uv,pivot)
                    for ii in range(1,4):
                        m.face([f[0],f[ii],f[ii+1]],k,[uv[0],uv[ii],uv[ii+1]])
            else:
                m.face(strip(row,front,i),'rise'+str(j%2),rect(a,0,b,1))
                m.face(strip(front,back,i),'step'+str((j//2)%2),rect(a,0,b,1))
        row=back
    return m

def wall():
    m=Clay('sw-wall')
    r=Random(417)
    rows=[]
    for side in [-1,1]:
        prev=None
        for j,(t,depth) in enumerate([(1,.299),(.797,.268),(.635,.246),(.468,.266),(.294,.239),(.102,.230),(.084,.298),(0,.30)]):
            row=[];uv=[]
            for i in range(6):
                x=-2+.8*i;z=4-4.3*t
                if i in [0,5]:
                    d=.30
                else:
                    x+=r.uniform(-.175,.175) if j!=6 else prev[i][0]-x
                    if j==6:z=prev[i][2]+r.uniform(.060,.094)
                    elif j==7:z-=r.uniform(.000,.034)
                    elif j:z+=r.uniform(-.047,.047)
                    d=depth+r.uniform(-.031,.024)
                    d=min(.30,d)
                row.append((x,side*d,z))
                u=x/4+.5
                uv.append((u if side<0 else 1-u,(4-z)/4.3))
            if j:
                for i in range(5):
                    if j==6:m.face(strip(prev,row,i),'wet',rect(.19,.79,.49,.91),side>0)
                    else:m.face(strip(prev,row,i),'wall',strip(old,uv,i),side>0)
            prev=row;old=uv
        rows.append(row)
    for i in range(5):
        face=strip(*rows,i)
        m.face(face,'road',[(x/4+.5,.394-y/4) for x,y,z in face])
    return m

def pier():
    m=Clay('sw-pier')
    # Width, projecting toe, back, chamfers and offset all change along the battered profile.
    profile=[
      (-.3,.65,.60,.60,.14,.16,0),(.28,.637,.594,.57,.115,.15,.01),
      (.48,.594,.566,.526,.144,.10,-.012),(.55,.523,.547,.47,.126,.14,.002),
      (2.45,.431,.412,.402,.102,.094,-.022),(2.56,.424,.33,.40,.086,.068,-.026),
      (3.84,.386,.337,.373,.061,.075,.005),(3.93,.479,.434,.46,.091,.079,-.009),
      (4.31,.452,.409,.438,.102,.108,.006),(4.4,.405,.359,.376,.083,.061,.006)]
    r=Random(477)
    levels=[]
    for j,(z,w,a,b,c,d,x) in enumerate(profile):
        row=cham(x,(b-a)/2,z,w,(a+b)/2,c,d)
        row=[(X,Y,Z+(r.uniform(-.028,.022) if 0<j<9 else (r.uniform(-.029,0) if j==9 and i!=1 else 0))) for i,(X,Y,Z) in enumerate(row)]
        levels.append(row)
        if j:
            for i in range(8):
                k='rock'
                u=r.uniform(.02,.53);U=u+(.11 if i%2 else .44)
                a,b=0,1
                if j==1:k='wet';a=.3
                if j==2:a=.1;b=.72
                if j in (3,5,9):
                    k='vous';u,U=tile((i+j)%4);a=.035;b=.27
                if j==4:
                    if i==0:k='rock';u,U=.014,.47
                    elif i in (2,4,6):k='wall';u,U={2:(.32,.54),4:(.3,.03),6:(.74,.969)}[i];a=.125;b=.816
                    else:k='rain';a=.05
                if j==6:k='wet';a=.02;b=.56
                if j==7:k='wet';a=.59;b=.98
                if j==8:k='wall';u=.01 if i%2==0 else .38;U=.292 if i%2==0 else .425;a=.002;b=.107
                m.face(strip(levels[-2],row,i),k,rect(u,a,U,b))
    m.lid(row,'vous',(.26,.058,.488,.793))
    return m

def link(m,x,y,z,angle,rx,rz,wire,n):
    # A triangular section catches a bright rubbed arris above a black underside.
    d=np.array([cos(angle),sin(angle),0])
    normal=np.array([sin(angle),-cos(angle),0])
    hoops=[]
    for i in range(n):
        th=2*pi*i/n
        offset=d*cos(th)*rx+[0,0,sin(th)*rz]
        radial=d*cos(th)+[0,0,sin(th)]
        ctr=np.array([x,y,z])+offset
        hoops.append([ctr+wire*(cos(t)*radial+sin(t)*normal) for t in (0,2*pi/3,4*pi/3)])
    for i in range(n):
        for j in range(3):
            k=(i+1)%n
            u=.13+.08*i
            a,b=[(.02,.26),(.39,.81),(.75,.95)][j]
            m.face(strip(hoops[i],hoops[k],j),'red' if n==4 else 'iron' if n<8 else 'rivet',rect(u,0,u+.26,1) if n==4 else rect(u,a,u+.075,b),True)
def arch():
    m=Clay('sw-arch')
    r=Random(747)
    profile=[(-5,-.3),(-4.985,.86),(-4.89,2.26),(-4.69,3.1),
     (-4.32,5.08),(-4.04,7.51),(-3.56,7.89),(-3.2,8.065),(-1.68,8.008),
     (-1.47,7.65),(.31,7.6),(.58,7.94),(2.57,7.865),(2.85,8.6),(4.04,8.51),
     (4.34,5.635),(4.69,3.06),(4.81,1.77),(4.98,.69),(5,-.3)]
    rows=[]
    for i,(X,Z) in enumerate(profile):
        foot=i<3 or i>16
        if foot:
            j=min(i,19-i)
            sign=1 if i>16 else -1
            z=([-.30,.83,1.94] if sign<0 else [-.30,1.06,2.06])[j]
            x=3*sign
            u=(4.055-.106*j+r.uniform(-.066,.043))*sign
            h=z if not j else z+r.uniform(-.09,.09)
        else:
            a=(i-3)*pi/13
            if i not in (3,9,10,16):a+=r.uniform(-.028,.028)
            ri=3/cos(pi/26) if i in (9,10) else 3
            x=-ri*cos(a);z=3+ri*sin(a)
            rr=3.73+r.uniform(-.06,.082)+(.065 if i in (9,10) else 0)
            u=-rr*cos(a);h=3+rr*sin(a)
        # Dressed ring, rebate, spandrel, sloping buttress, outer flank, and back.
        deep=max(.547,.976-.077*Z)
        outer=min(1,1-.065*Z+r.uniform(-.028,.016))
        if Z>5:outer=.547
        if i in (0,19):outer=deep=1
        j=min(i,19-i)
        if j<=5:
            dx=.49 if j<3 else .302
            if j==5:dx=.29
            xx=X+(dx if i<10 else -dx);zz=Z-(.404 if j==5 else 0)
        else:
            xx=X;zz=Z-.365+r.uniform(-.058,.03)
        inD=min(1,1.017-.044*z+r.uniform(-.043,.032))
        outD=min(1,.96-.04*h+r.uniform(-.03,.04))
        rev=min(deep-.084,outD-.096,.547 if j>=4 else 1)
        def half(s):
            return [(x,s*inD,z),(u,s*outD,h),(u,s*rev,h),
                    (xx,s*(deep-.095 if j<4 else .547),zz),(X,s*outer,Z)]
        rows.append(half(-1)+half(1)[::-1])
    idx=[2,0,1,3,0,2,1,3,2,1,0,3,2,0,1,3,0,2,1]
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        for k in range(10):
            face=strip(a,b,k)
            j=min(k,8-k)
            if k==9:
                # Paired dark rims and a soft lighter band through the middle.
                lo=[.04,.46,.10,.53][i%4]
                lo*=.31
                hi=lo+.82
                m.face(face,'vault',rect(0,lo,1,hi))
            elif j==0:
                l,r0=tile(idx[i],(i in (2,6,7,8,12,13,17))^(k>4))
                # Wedge joints radiate from the centre of the opening.
                st=[(l,.997),(l,.002),(r0,.002),(r0,.997)]
                if i<3:st=rect(r0,.002,l,.997)
                if i>=16:st=rect(l,.997,r0,.002)
                if k>4:st=[st[1],st[0],st[3],st[2]]
                m.face(face,'vous',st)
            elif j==1:
                u=.084*(i%6)
                m.face(face,'wet',rect(u,.71,u+.37,.87))
            elif j==2:
                lo=min(p[0] for p in face)
                maxz=max(p[2] for p in face)
                minz=min(p[2] for p in face)
                k0=(i%4)*.019
                if i in (0,1,2,16,17,18):k0=.19+.128*(i%3)
                span=max(p[0] for p in face)-lo
                width=min(1-k0,max(.54,span*.51))
                st=[(k0+(p[0]-lo)*width/span,.011+.98*(maxz-p[2])/(maxz-minz)) for p in face]
                m.face(face,'wet' if i not in (0,2,3,15,17) else 'rock',st)
            elif j==3:
                l=.06*(i%5);h=l+.43
                if i<5 or i>13:
                    st=rect(l,.001,h,.99)
                    if i>13:st=st[::-1]
                    m.face(face,'rock',st)
                else:
                    st=[(l,.98),(l,.03),(h,.03),(h,.98)]
                    if k>4:st=[st[1],st[0],st[3],st[2]]
                    m.face(face,'step'+str(i%2),st)
            else:
                u=r.uniform(.008,.42)
                if i<5 or i>13:
                    st=rect(u*.35,.03,u*.35+.835,.993)
                    if i>13:st=st[::-1]
                    m.face(face,'wet' if i in (0,2,4,14,16,18) else 'rock',st)
                else:
                    l,h=tile(idx[i])
                    m.face(face,'road',rect(.05,.04,.601,.413))
    m.faces=[f[::-1] for f in m.faces]
    m.coords=[f[::-1] for f in m.coords]
    # Six-plane hewn lintel with adzed lower edge.
    stations=[]
    for x,z,dy in [(-4.52,7.19,0),(-3.38,7.215,0),(-.35,7.174,0),(3.06,7.219,0),(4.51,7.243,-.01)]:
        stations.append([(x,y+dy,z+d) for y,d in [(-.947,-.196),(-.575,-.196),(-.5471,.142),(-.587,.22),(-.94,.22),(-.985,.112)]])
    for i,(a,b) in enumerate(zip(stations,stations[1:])):
        for k in range(6):
            u,U=[(.0,.445),(.94,.122),(.024,.998),(.55,.998)][i]
            s,t=[(.206,.997),(.986,.012),(.32,.04),(.871,.051),(.002,.256),(.106,.992)][k]
            m.face(strip(a,b,k),'beam',[(u,s),(u,t),(U,t),(U,s)])
    for i in (0,-1):
        m.lid(stations[i],'beam',(.175,.063,.284,.95),(1,2),i==0)
    link(m,2.42,-.817,6.74148,.12,.176,.217,.056,8)
    prev=None
    for i,(x,z,rad) in enumerate([(2.42,6.46839,.080),(2.392,6.392,.108),(2.429,6.314,.081),(2.414,6.095,.069),(2.33,5.87,.084)]):
        cur=ring(x,-.812,z,rad,rad,4,.48+.24*i)
        if i:
            for j in range(4):
                m.face(strip(prev,cur,j),'rope',rect(j*.24,.022,j*.24+.24,.98),True)
        else:m.lid(cur,'rope')
        prev=cur
    m.lid(cur,'rope',reverse=True)
    return m

def seat(m):
    levels=[]
    for i,(x,y,z,w,d,l,s) in enumerate([
        (-1.25,.05,-.30,.65,.35,.099,.137),
        (-1.25,.05,.11,.641,.35,.084,.117),
        (-1.243,.03,.405,.577,.319,.119,.093),
        (-1.239,.03,.45,.528,.283,.115,.073)]):
        row=cham(x,y,z,w,d,l,s)
        shift=[(.01,.01),(-.03,.0),(-.01,.03),(-.01,-.02),(.035,0),(.04,-.009),(.01,.04),(.022,-.01)]
        if i:row=[(a+u,b+v,c-[.0,.006,.026,.014,.036,.0,.015,.019][j]) for j,((a,b,c),(u,v)) in enumerate(zip(row,shift))]
        levels.append(row)
        if not i:continue
        for j in range(8):
            u=.093*j
            if i==1:k='wet';st=rect(u,.36,u+(.22 if j%2 else .349),.995)
            elif i==2:
                if j==0:k='litrock';st=rect()
                elif j in (1,2):k='foot';st=rect(.03,.08,.998,.78)
                else:k='rock';st=rect(u,0,u+(.14 if j%2 else .43),1)
            else:
                k='seat';st=[((x+1.90)/1.30,(.4-y)/.70) for x,y,z in strip(levels[-2],row,j)]
            m.face(strip(levels[-2],row,j),k,st)
    m.lid(levels[-1],'seat',(.107,.105,.921,.903))

def post(m):
    # Section through the pivot is opened at left and right to continue into arms.
    rows=[]
    for i,(z,rad,style) in enumerate([
        (-.30,.362,''),(.188,.295,'foot'),(.229,.267,'lip'),(.229,.145,'lip'),
        (.357,.135,'base'),(.397,.096,'edging'),(1.023,.081,'shaft'),(1.088,.10,'cin'),
        (1.507,.075,'shaft'),(1.57,.092,'lace'),(2.049,.072,'shaft'),
        (2.068,.119,'edging'),(2.214,.119,'boss'),(2.258,.105,'edging'),(2.30,.053,'lid')]):
        row=ring(0,0,z,rad,rad,6,pi/6)
        if i<=2:
            row=[(x*[1,.88,1.07,.98,1,.97][j],y*[.96,.87,1,.89,1,.99][j],z+([-.013,.011,.006,.004,.0,.002][j] if i==1 else 0)) for j,(x,y,z) in enumerate(row)]
        if i in (6,7,8,9):row=[(x,y,Z+.02*sin(j*pi/3+i//2)) for j,(x,y,Z) in enumerate(row)]
        if i:
            for j in range(6):
                p=strip(rows[-1],row,j)
                u=.012+j*.116
                k='iron';st=rect(u,.012,u+.177,.99)
                if style=='foot':
                    if j in (2,3):k='foot';st=rect(0 if j==2 else .375,.07,.999,.95)
                    else:k='wet';st=rect(u,.019,u+.204,.948)
                if style=='lip':k='litrock';st=rect(.54 if j in (2,3) else u,.001,.91 if j in (2,3) else u+.19,.146)
                if style in ('edging','lid'):k='rivet';st=rect(u,0,u+.086,.264)
                if style=='base' or style=='boss':
                    if style=='boss' and j in (2,5):continue
                    k='rivet'
                    a=[.412,.015,.24,.424,.79,.62][j]
                    st=rect(a,.01,a+.154,.998)
                if style in ('cin','lace'):
                    k='twine' if style=='lace' else 'red'
                    st=rect(0,.015,.51,.985) if j%2 else rect(.49,.02,1,.98)
                if style=='shaft':
                    k='fire' if j in (2,3) else 'iron'
                    a=[.10,.47,.05,.385,.07,.4][j]
                    b=a+.56 if a<.44 else .99
                    t,T=[(.28,.72),(.03,.53),(.51,.99),(.99,.24),(.07,.49),(.47,.79)][j]
                    st=[(a,t),(a,T),(b,T),(b,t)]
                m.face(p,k,st)
        rows.append(row)
    m.lid(row,'rivet',(.12,.0,.273,.25))
    for sign,i in [(-1,2),(1,5)]:
        prev=strip(rows[11],rows[12],i)
        for j,(x,w,h) in enumerate([(.551,.054,.052),(.582,.064,.06),(.65,.064,.06)]):
            cur=[(sign*x,(-1 if y<0 else 1)*w,2.141+(-1 if z<2.141 else 1)*h) for _,y,z in prev]
            for k in range(4):
                u,v=[(.62,.82),(.04,.998),(.02,.23),(.99,.004)][k]
                if j:k0='rivet';a,b=(.12,.191) if j==1 else (.43,.56)
                else:k0='iron';a,b=(.018,.47) if sign==1 else (.474,.99)
                m.face(strip(prev,cur,k),k0,[(a,u),(a,v),(b,v),(b,u)])
            prev=cur
        m.lid(cur,'rivet',(.025,.18,.176,.80),(1,2))

def chits(m):
    # Slips hang clear of the iron. Slightly turned lower edges make a paper curl.
    for x,y,z,w,h,lean,tw in [(-.083,-.115,.963,.136,.229,-.078,.33),
                               (.032,-.153,1.007,.133,.221,.078,-.23),
                               (.087,-.103,1.472,.126,.232,.095,.35)]:
        tx=x*.50
        for i,(t,d) in enumerate([(0,0),(.74,.017),(1,.047)]):
            xx=x+lean*t
            row=[(xx+s*w*.5,y-s*tw*w*.45-d,z-h*t+s*lean*.19) for s in (-1,1)]
            if i:
                a=.0 if i==1 else .74
                if i==1:
                    for p0,p1,f0,f1 in [(prev[0],ends[0],0,.5-.021/w),(ends[0],ends[1],.5-.021/w,.5+.021/w)]:
                        m.face([p0,p1,row[0]],'ticket',[(f0,0),(f1,0),(0,t)],True)
                    m.face([ends[1],prev[1],row[1],row[0]],'ticket',[(.5+.021/w,0),(1,0),(1,t),(0,t)],True)
                else:m.face(strip(prev,row,0),'ticket',[(0,a),(1,a),(1,t),(0,t)],True)
            else:
                root=[(tx+s*.021,-.1002 if z<1.2 else -.0921,(1.054 if z<1.2 else 1.538)+s*lean*.04) for s in (-1,1)]
                ends=[tuple(np.array(row[0])*(.5-s*.021/w)+np.array(row[1])*(.5+s*.021/w)) for s in (-1,1)]
                m.face(root+ends[::-1],'red' if z<1.2 else 'twine',[(0,0),(0,1),(.33,1),(.33,0)],True)
            prev=row
    for k,(x,z,r) in enumerate([(-.074,1.013,.026),(-.069,1.06,.052),(-.06,1.104,.032)]):
        row=ring(x,-.129,z,r,r*.69,4,k*.81)
        if k:
            for j in range(4):
                m.face(strip(prev,row,j),'red',rect(.045*j,0,.33+.045*j,1))
        else:m.lid(row,'red',reverse=True)
        prev=row
    m.lid(row,'red')
def lantern(m,g):
    X=-.582
    prev=None
    for i,(z,rad) in enumerate([(1.35,.101),(1.395,.18),(1.438,.161),
                               (1.588,.187),(1.739,.155),(1.779,.189),
                               (1.856,.117),(1.898,.105)]):
        row=ring(X,0,z,rad,rad,8,0)
        if not i:
            m.lid(row,'iron',(.0,.36,.21,.74),reverse=True)
        else:
            for j in range(8):
                pts=strip(prev,row,j)
                if i in (3,4):
                    u=[.5,1,0,.5,1,.5,0,.5,1]
                    # One bright heart across the front pair and another across the back.
                    a,b=(0,.56) if j%2 else (.56,1)
                    lo,hi=(.498,1) if i==3 else (0,.498)
                    g.face(pts,'glass',rect(a,lo,b,hi))
                else:
                    u=.032+(j%4)*.218
                    key='iron'
                    if i==1:st=rect(u,.35,u+.162,.95)
                    if i==2:key='fire';st=rect(u,.821,u+.224,.035)
                    if i==5:key='fire';st=rect(u,.044,u+.218,.999)
                    if i==6:st=rect(u,.006,u+.215,.947)
                    if i==7:key='rivet';st=rect(u,.01,u+.15,.88)
                    m.face(pts,key,st)
        prev=row
    m.lid(row,'rivet',(.43,.1,.558,.6))
def weight(m):
    r=Random(51)
    rows=[]
    for i,(z,rad,t) in enumerate([(1.54,.08,1),(1.652,.169,.684),(1.766,.166,.305),(1.883,.083,.038)]):
        row=ring(.582,0,z,rad,rad,7,i*.21)
        row=[(x,y,1.898 if i==3 else z+r.uniform(-.014,.014)) for x,y,z in row]
        if i:
            for j in range(7):
                u=[0,.31,.63,1,.764,.538,.237,.006]
                m.face(strip(rows[-1],row,j),'weight',rect(u[j],t,u[j+1],vt))
        else:m.lid(row,'weight',(.33,.85,.61,1),reverse=True)
        rows.append(row);vt=t
    m.lid(row,'rock',(.59,.013,.76,.275))
def lamp():
    m=Clay('sw-lamp');g=Clay('hard-light')
    seat(m);post(m)
    for x in [-.582,.582]:
        link(m,x,0,2.011,.62,.051,.05679,.024,6)
        link(m,x,0,1.968,.62-pi/2,.051,.05679,.024,6)
    weight(m)
    lantern(m,g)
    chits(m)
    return m,g
