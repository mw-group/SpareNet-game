"""Hand laid rings. Coordinates are metres, z up. The only seams are in the paint."""
from math import sin,cos,pi,radians,sqrt,exp,atan2
import numpy as np
import bpy, bmesh
from mathutils import Vector as V

rect={
'face':(6,6,454,460),'back':(464,6,822,390),'rim':(464,400,1018,460),
'door':(6,470,332,772),'inside':(342,868,520,1018),
'caneL':(342,470,674,858),'caneR':(684,470,1018,858),
'footL':(6,782,332,895),'footR':(6,905,332,1018),
'soleL':(530,868,600,938),'soleR':(530,948,600,1018),
'pit':(610,868,740,998),
'rose0':(832,6,944,118),'rose1':(832,128,934,230),'rose2':(832,240,934,342),
}
def mix(a,b,u):return (1-u)*a+u*b
def pt(i,u,v):return (i,u,v)
def uv(tag,u,v):
    x,y,a,b=rect[tag];return (mix(x,a,u),mix(y,b,v))
def unit(s):return 'L' if s<0 else 'R'
def W(bone,t=1.0,b='body'):return {bone:t,b:1-t} if bone!=b else {'body':1}
def pp(i,a,r=.5):
    return pt(i,.5+r*cos(a),.5+r*sin(a))
def polar(ir,r=.5,phase=0):
    return [pp(i,phase+k*2*pi/len(ir),r) for k,i in enumerate(ir)]
def cycle(rl):
    for k,x in enumerate(rl):yield x,rl[(k+1)%len(rl)]
def side(j,s):return (s*j+10)%32-10

class Model:
    def __init__(self):
        self.p=[];self.w=[];self.tris=[]
    def vert(self,p,w=None):
        self.p.append(V(p));self.w.append(w if w else W('body'))
        return len(self.p)-1
    def face(self,t,*q,eye=False):
        if len(q)==4:
            a,b,c,d=[self.p[l[0]] for l in q]
            def qual(a,b,c):
                return (b-a).cross(c-a).length/((b-a).length_squared+(c-a).length_squared+(c-b).length_squared+.000001)
            if min(qual(a,b,c),qual(a,c,d))<min(qual(a,b,d),qual(b,c,d)):
                q=q[1:]+q[:1]
        for k in range(1,len(q)-1):
            f=(q[0],q[k],q[k+1])
            self.tris.append((t,tuple(int(e[0]) for e in f),[uv(t,*e[1:]) for e in f],int(eye)))
    def strip(self,t,a,b):
        for i in range(len(a)):self.face(t,a[i-1],a[i],b[i],b[i-1])
    def fan(self,t,ring,c):
        for a,b in cycle(ring):self.face(t,a,b,c)
    def build(self,name,arm):
        used=sorted(set(i for _,q,_,_ in self.tris for i in q))
        remap={k:i for i,k in enumerate(used)}
        me=bpy.data.meshes.new(name)
        me.from_pydata([self.p[i] for i in used],[],[[remap[v] for v in f] for t,f,u,e in self.tris])
        lay=me.uv_layers.new(name='Paint')
        tags=me.attributes.new('cloth','INT','FACE')
        for k,(tag,f,u,m) in enumerate(self.tris):
            me.polygons[k].material_index=m
            me.polygons[k].use_smooth=True
            tags.data[k].value=list(rect).index(tag)
            for n,(x,y) in enumerate(u):lay.data[3*k+n].uv=(x/1024,1-y/1024)
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        print(name,'nonmanifold',sum(not e.is_manifold for e in bm.edges),'verts',len(used),'tris',len(bm.faces),'min edge',round(min(e.calc_length() for e in bm.edges),5),'signed volume',bm.calc_volume(signed=True))
        bm.to_mesh(me);bm.free()
        me.update()
        o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
        for bone in arm.data.bones:
            g=o.vertex_groups.new(name=bone.name)
            for i in used:
                w=self.w[i].get(bone.name,0)
                if w>.0001:g.add([remap[i]],w,'REPLACE')
        o.parent=arm;o.modifiers.new('stump','ARMATURE').object=arm
        return o

# Angular control points map the eyelids, brow ridges and cheek grain to the painted study.
az=[0,.099,.212,.299,.396,.503,.61,.791,1.05,1.34,pi/2]
fx=[0,.037,.082,.112,.150,.187,.222,.275,.351,.432,.5]
fy=[1,.92,.80,.69,.612,.492,.416,.355,.287,.231,.184,.136,.096,.049,0]
zs=[.488,.63,.845,1.035,1.15,1.36,1.472,1.576,1.666,1.738,1.793,1.861,1.92,1.984,2.08]
rads=[.532,.594,.606,.577,.552,.522,.53,.541,.546,.556,.569,.582,.578,.562,.57]
depth=[.427,.534,.569,.553,.532,.514,.512,.519,.522,.518,.524,.538,.537,.534,.55]
crown=[2.005,2.107,2.179,2.134,2.221,2.233,2.205,2.115,2.048,2.104,2.04,
        2.149,2.208,2.168,2.276,2.309,2.182,2.088,2.219,2.198,2.131,2.053,
        2.105,2.133,2.074,2.054,2.133,2.073,2.126,2.088,2.141,2.097]
# At the eye corners the loops turn into the lower lid, then over the brow.
arcs={
  7:[.353,.353,.320,.338,.345,.337,.314,.36,.37,.36,.355],
  8:[.287,.287,.268,.281,.289,.297,.285,.322,.34,.307,.287],
  9:[.215,.203,.225,.211,.216,.238,.261,.282,.303,.252,.231],
 10:[.16,.145,.157,.167,.190,.210,.227,.250,.269,.213,.184],
 11:[.121,.094,.094,.108,.135,.16,.185,.213,.224,.167,.136],
 12:[.083,.066,.064,.075,.096,.119,.141,.160,.170,.121,.096],
 13:[.043,.033,.032,.038,.048,.060,.071,.080,.085,.06,.049],
}
def front_uv(k,j):
    t=abs(j);u=fx[t];v=arcs.get(k,[fy[k]]*11)[t]
    if t in (2,6) and k in (7,8,9):u=[[.094,.207],[.087,.212],[.104,.205]][k-7][int(t==6)]
    return .5+(u if j>=0 else -u),v

def bark(k,j):
    t=abs(j);h=crown[j];z=zs[k];r=rads[k];d=depth[k]
    a=(az[t]*(1 if j>=0 else -1) if t<=10 else pi/2+(j-10)*pi/12)
    wave=.026*sin(7*a+z*4.2)+.016*sin(11*a-z*3+1)+.013*cos(4*a-z*5.2)
    norm=1 if t>=10 else min(1,max(0,(t-6)*.28))
    if k>=10:z+=(h-2.08)*[.008,.065,.21,.58,1][k-10]
    if k==0:z+=.068*sin(a)**2
    if t<=10:
        u,v=front_uv(k,j)
        if 7<=k<=9 and t in (2,6):a+=(1 if j>0 else -1)*(abs(u-.5)-fx[t])*2
        if 7<=k<=13:
            z-=(v-fy[k])*(1.47 if k<=11 else (1.15 if k==12 else .85))
    # flare into the feet, a slight twist across the upper half
    spin=.072*sin(z*4.5+a*2)+.042*cos(z*6-a)
    a+=spin*norm
    x=(r+wave*norm)*sin(a)+(.046*sin(3.4*z+.4)*norm+.018*(z-1.64))
    y=-(d+wave*norm)*cos(a)
    if t>=10:
        y+=.070*sin(a-pi/2)**2
        # high relief where the canes cross behind the stump
        u=(j-10)/12;v=fy[k]
        dist=min(abs(v-(.204+.50*u)),abs(v-(.69-.495*u)))
        y+=.070*exp(-(dist/.070)**2)*sin(a-pi/2)**2
    else:
        y-=.035*(sin(2*a))**2
        if k<7:
            y+=.014*sin(7*a+z*3.5)*(1-norm)
            if k<=4:y-=.016*cos(2*a)
        if k>=6:
            hump=exp(-((t-4)/4)**4)
            y+=[.0,.012,.049,.047,-.029,-.096,-.067,-.013,.005][k-6]*hump
            if k in [7,8,9] and 2<=t<=6:
                y+=.012 if k!=8 or t in (2,6) else -.029
            if t<=1:
                y-=.033*(1-t*.6)*exp(-((k-8)/2.4)**2)
                if k in (10,11,12) and t==0:y+=.075
    # Tuck the shoulder openings towards the rest pivots
    w=exp(-((abs(x)-.548)/.18)**4-((z-1.36)/.344)**4-(y/.339)**4)
    x=x*(1-.16*w)
    if t<10:
        x*=1+.106*exp(-((k-8)/2.9)**2-(t/7)**4)
        z+=(z-1.667)*.087*exp(-((k-8)/2.9)**2-(t/7)**4)
    if k>=9:x*=1+.035*(k-9)/5
    return V((x,y,z))

def trunk(m):
    B={}
    for j in range(-10,22):
        for k in range(15):
            v=bark(k,j)
            B[j,k]=m.vert(v)
    # Crown sockets reserved for living blossoms
    crowns=[(-6,13),(-9,12),(8,12)]
    for j in range(-10,22):
        front=j<10
        klist=list(range(15)) if front or j in (10,21) else [0,1,2,3,4,5,6,7,9,11,13,14]
        def col(j,k):
            u,v=front_uv(k,j) if front else ((j-10)/12,fy[k])
            return pt(B[side(j,1),k],u,v)
        for k,f in zip(klist,klist[1:]):
            if 4<=k<7 and (8<=j<11 or j>=21 or j in (-10,-9)):continue
            if (j,k) in crowns:continue
            eye=(7<=k<=8 and front and 2<=abs(j+.5)<6)
            q=[col(j,k),col(j+1,k),col(j+1,f),col(j,f)]
            tag='face' if front else 'back'
            if j in (10,21) and k in (7,9,11):
                if j==10:m.face(tag,q[0],q[1],q[3])
                else:m.face(tag,q[0],q[1],q[2])
            elif j in (10,21) and k in (8,10,12):
                if j==10:m.face(tag,col(j+1,k-1),*q[2:],q[0])
                else:m.face(tag,col(j,k-1),q[1],q[2],q[3])
            else:m.face(tag,*q,eye=eye)
    # Continuous splintered lip, pale cut wood, inner shadow, tapered deep bowl
    rings=[[B[side(j,1),14] for j in range(32)]]
    for k,(r,dz) in enumerate([(.945,.033),(.733,.014),(.625,-.35)]):
        row=[]
        for j,i in enumerate(rings[0]):
            x,y,z=m.p[i]
            row.append(m.vert((x*r,y*r, (z+dz if k!=2 else 1.718+.031*sin(j*2.3)))))
        rings.append(row)
    for k in range(3):
        def q(i,j):return pt(rings[i][j%32],j/32,[0,.12,.39,1][i])
        for j in range(32):m.face('rim',q(k,j),q(k,j+1),q(k+1,j+1),q(k+1,j))
    m.fan('pit',polar(rings[-1]),pt(m.vert((0,0,1.658)),.5,.5))
    saddle=[m.vert((0,y,.571-.036*abs(y))) for y in [.217,0,-.217]]
    for s in [-1,1]:
        leg(m,s,[B[side(j,s),0] for j in range(17)]+saddle)
        collar=[B[side(j,s),k] for j,k in [(8,4),(9,4),(10,4),(11,4),(11,5),(11,6),(11,7),(10,7),(9,7),(8,7),(8,6),(8,5)]]
        cane(m,s,collar)
    for n,(j,k) in enumerate(crowns):
        rose(m,n,[B[j,k],B[j+1,k],B[j+1,k+1],B[j,k+1]])
    # Set the flower height without disturbing the shoulder and hip pivots.
    top=max(p.z for p in m.p)
    for p in m.p:
        if p.z>1.767:p.z=1.767+(p.z-1.767)*(2.302-1.767)/(top-1.767)
        if p.z<.0001:p.z=0.
    return m

# Five thick continuous root lobes with pinched splits and an asymmetric instep
toes=[(.12,-.24),(.168,-.345),(.249,-.384),(.31,-.312),(.34,-.44),(.43,-.473),
      (.516,-.432),(.513,-.302),(.62,-.35),(.701,-.286),(.716,-.193),(.606,-.094),
      (.692,.028),(.646,.16),(.568,.201),(.470,.188),(.398,.275),(.264,.243),(.142,.103),(.096,-.073)]
def leg(m,s,hip):
    bone='leg'+unit(s);name='foot'+unit(s)
    rings=[hip]
    for i in hip:
        x,y,z=m.p[i]
        if abs(x)>.001:m.w[i]=W(bone,.22)
    for k,(z,scale,fit,w) in enumerate([(.42,.81,.09,.495),(.306,.73,.19,.751),(.195,.76,.5,.943),(.115,.96,.89,1),(.042,1,1,1),(0,.927,1,1)]):
        row=[]
        for j,(x,y) in enumerate(toes):
            a=2*pi*(j-3.28+.18*k)/20
            g=1+.087*cos(5*a+.5*k)
            px=mix(.306*sin(a)*g,x-.388,fit)
            py=mix(-.346*cos(a)*g,y+.094,fit)
            t=(1-fit)
            p=((.347-.040*t+.922*scale*px)*s,-.097+.086*t+scale*py,z+(.024*sin(a*5+.5*k)+.017*cos(a*3))*sin(pi*k/5))
            if k==0:
                h=m.p[hip[j]]
                p=V(p).lerp(V((h.x,h.y,z)),.35)
            row.append(m.vert(p,W(bone,w)))
        rings.append(row)
    def q(k,j):return pt(rings[k][j%20],j/20,[0,.20,.39,.58,.77,.93,1][k])
    for k in range(6):
        for j in range(20):m.face(name,q(k,j),q(k,j+1),q(k+1,j+1),q(k+1,j))
    m.fan('sole'+unit(s),polar(rings[-1]),pt(m.vert((s*.387,-.087,0),W(bone)),.5,.5))

# x, depth, z, pitch down, radius, upper arm weight, forearm weight, paint ordinate
path=[
 (.554,-.011,1.375,0,.178,.18,0,.055),
 (.700,-.019,1.375,10,.174,.811,0,.127),
 (.808,-.05,1.342,23,.171,.94,.04,.184),
 (.875,-.096,1.273,48,.165,.64,.36,.245),
 (.928,-.136,1.187,70,.164,.30,.70,.299),
 (.964,-.165,1.087,78,.179,.06,.94,.361),
 (.994,-.204,.966,85,.184,0,1,.426),
 (1.003,-.243,.854,91,.160,0,1,.481),
 (.992,-.276,.754,96,.172,0,1,.536),
 (.980,-.31,.662,92,.216,0,1,.594),
 (.987,-.35,.568,86,.260,0,1,.66),
 (1.0,-.393,.459,87,.303,0,1,.728),
 (1.012,-.405,.334,90,.306,0,1,.792),
 (1.006,-.439,.222,95,.273,0,1,.859),
 (.986,-.457,.133,103,.211,0,1,.916),
 (.962,-.462,.081,109,.12,0,1,.966)]
def cane(m,s,collar):
    tag='cane'+unit(s);rings=[collar]
    up='arm'+unit(s);fore='fore'+unit(s)
    for j,i in enumerate(collar):
        a=radians(-135+30*j)
        m.p[i]=V((s*(.46+.018*cos(2*a)),.225*cos(a),1.36+.218*sin(a)))
        m.w[i]=W(up,.095)
    for k,(x,y,z,beta,r,u,f,v) in enumerate(path,1):
        b=radians(beta)
        # Parallel sections along a curved, drooping axis.
        A=V((s*sin(b),0,cos(b)))
        D=V((s*cos(b),0,-sin(b)))
        delta=.0 if k<=2 else (.11 if k==3 else .21+.11*sin(b))
        if k<=2:A=V((0,0,1))
        B=V((0,1,0))*cos(delta)+D*sin(delta)
        row=[]
        for j in range(12):
            # Pre-twist the transition around X against the 165 degree wind-up.
            twist=9 if k==1 else 89 if k==2 else 90
            a=radians(-135+30*j+twist)
            lobe=.116*cos(3*a+k*1.114+s*.31)+.051*sin(2*a-k*.72)
            if k<=2:lobe*=.23
            if k>=11:
                lobe+=.052*cos(4*a-k*.7)
                x=path[k-1][0]+.021
            p=V((s*x,y,z))+r*(1+lobe)*(A*sin(a)+B*cos(a))
            wt=u
            if s<0 and k==1:wt+=.135*max(cos(a),0)
            if s<0 and k==2:wt-=.088*max(cos(a),0)
            row.append(m.vert(p,{up:wt,fore:f,'body':max(0.,1-f-wt)}))
        rings.append(row)
    # thorns take the place of quads in the surface rather than intersecting it
    loc=[(2,7,.112,.048),(6,9,.163,.055),(10,7,.17,.078),(12,11,.148,.071),(13,5,.176,.067)]
    loc=[(k,(j-3)%12,h,r) for k,j,h,r in loc]
    def q(k,j):return pt(rings[k][j%12],((j-3)%12)/12,0 if k==0 else path[k-1][-1])
    for k in range(len(path)):
        for j in range(3,15):
            if any((k==kk or k==kk+1) and j%12==jj for kk,jj,*_ in loc):continue
            a,b,c,d=q(k,j),q(k,j+1),q(k+1,j+1),q(k+1,j)
            if j==14:b=pt(b[0],1,b[2]);c=pt(c[0],1,c[2])
            m.face(tag,a,b,c,d)
    tip=m.vert((s*.944,-.508,.064),W(fore))
    for j in range(3,15):
        a=q(16,j);b=q(16,j+1)
        m.face(tag,a,pt(b[0],a[1]+1/12,b[2]),pt(tip,a[1]+1/24,1))
    for n,(k,j,h,r) in enumerate(loc):
        ids=[rings[k+dk][(j+dj)%12] for dk,dj in [(0,0),(0,1),(1,1),(2,1),(2,0),(1,0)]]
        thorn(m,n+(0 if s<0 else 5),ids,h,r)

def thorn(m,n,ids,h,r):
    tag='thorn'+str(n)
    x=750+(n%5)*55;y=868+78*(n//5);rect[tag]=(x,y,x+45,y+66)
    P=[m.p[i] for i in ids]
    C=sum(P,V())/6
    A=(P[3]+P[4]-P[0]-P[1]).normalized()
    B=(P[2]-P[5]);B=(B-A*B.dot(A)).normalized()
    D=A.cross(B).normalized()
    if D.x*C.x+D.y*(C.y+.3)<0:D=-D
    if n%5==0 and D.z<0:D=-D
    if n%5==2:D=(.86*D+V((.28*np.sign(C.x),-.28,.33))).normalized()
    if n%5==1:D=(D+V((.54*np.sign(C.x),0,.53))).normalized()
    if n%5==3:D=V((-.663*np.sign(C.x),-.74,.03)).normalized()
    w=m.w[ids[5]]
    last=polar(ids)
    for k in range(2):
        row=[]
        for j in range(6):
            a=(j-2)*pi/3
            pos=C+D*(.047 if k==0 else h)+A*(-.007 if k==0 else (-.026 if n%5!=3 else .092))
            p=pos+(cos(a)*B+sin(a)*A)*[r,.018][k]
            row.append(m.vert(p,w))
        new=polar(row,[.322,.099][k])
        m.strip(tag,last,new);last=new
    m.face(tag,*last)


def rose(m,n,ids):
    tag='rose'+str(n)
    norm=V([(-.324,-.82,.61),(-.58,-.75,.36),(.85,-.53,.37)][n]).normalized()
    X=V((0,0,1)).cross(norm).normalized();Z=norm.cross(X)
    c=sum((m.p[i] for i in ids),V())*.25
    c+=norm*[.164,.127,.158][n]+Z*[.066,-.024,.037][n]
    rad=[.183,.125,.151][n]
    def pos(a,r,d):return c+rad*(r*cos(a)*X+r*sin(a)*Z+d*norm)
    phase=[.16,-.21,.33][n]
    # blossom surface, rolled edge and narrowing calyx
    def flowerpoint(a,r,d):
        i=m.vert(pos(a+phase,r,d))
        return pp(i,-a,.405*r)
    center=pt(m.vert(c+norm*.032),.5,.5)
    mid=[flowerpoint(pi/2+2*pi*i/5,.505,-.022) for i in range(5)]
    m.fan(tag,mid,center)
    edge=[]
    for i in range(5):
        a=pi/2+2*pi*i/5
        edge.extend([flowerpoint(a-.40,.882,.086),flowerpoint(a,1,.158),flowerpoint(a+.40,.882,.069),flowerpoint(a+pi/5,.667,-.043)])
    for i in range(5):
        for j in range(3):m.face(tag,mid[i],edge[4*i+j],edge[4*i+j+1])
        m.face(tag,mid[i],mid[(i+1)%5],edge[4*i+3])
        m.face(tag,mid[(i+1)%5],edge[(4*i+4)%20],edge[4*i+3])
    tag='calyx'+str(n)
    rect[tag]=(954,6+n*79,1018,70+n*79)
    edge=[pp(e[0],-pi/2-(j-1)*pi/10,.5) for j,e in enumerate(edge)]
    base=[]
    for i in range(5):
        a=pi/2+i*2*pi/5
        base.append(pp(m.vert(pos(a+phase,.51,-.358)),-a,.277))
    for i in range(5):
        a=base[i];b=base[(i+1)%5]
        for j in range(3):m.face(tag,a,edge[4*i+j],edge[4*i+j+1])
        m.face(tag,a,edge[4*i+3],b)
        m.face(tag,b,edge[4*i+3],edge[(4*i+4)%20])
    # Transition to a four-sided opening in the wood
    outer=[pp(i,-pi*.681-j*pi/2,.117) for j,i in enumerate([ids[3],ids[0],ids[1],ids[2]])]
    def leaf(a,b,d,num,yaw,len0):
        # Thick almond leaves grow continuously from the calyx
        L='leaf%d'%num
        x0=944+38*(num%2);y0=246+51*(num//2)
        rect[L]=(x0,y0,x0+29,y0+40)
        q=(m.p[a[0]]+m.p[b[0]]+m.p[d[0]])/3
        ang=radians(yaw)
        P=cos(ang)*X+sin(ang)*Z
        S=norm.cross(P)
        if S.dot(m.p[a[0]]-m.p[b[0]])<0:S=-S
        midpt=q+P*len0*.60+norm*.009
        left=m.vert(midpt+S*len0*.294)
        right=m.vert(midpt-S*len0*.294)
        bottom=m.vert(midpt-norm*.032)
        end=m.vert(q+P*len0+norm*.028)
        r1=[pp(i[0],j*2*pi/3+pi/6,.50) for j,i in enumerate((a,b,d))]
        r2=[pp(i,j*2*pi/3+pi/6,.335) for j,i in enumerate((left,right,bottom))]
        m.strip(L,r1,r2)
        m.fan(L,r2,pt(end,.5,.5))
    if n in (0,1):
        leaf(base[0],base[1],outer[0],n*2,[137,184][n],[.257,.196][n])
        m.face(tag,base[1],outer[1],outer[0])
    else:m.face(tag,base[0],base[1],outer[1],outer[0])
    m.face(tag,base[1],base[2],outer[1])
    if n==1:
        leaf(base[2],base[3],outer[2],3,258,.181)
        m.face(tag,base[2],outer[2],outer[1])
    else:m.face(tag,base[2],base[3],outer[2],outer[1])
    if n==2:
        leaf(base[3],base[4],outer[3],4,-55,.248)
        m.face(tag,base[3],outer[3],outer[2])
    else:m.face(tag,base[3],base[4],outer[3],outer[2])
    if n==0:
        leaf(base[4],base[0],outer[0],1,33,.225)
        m.face(tag,base[4],outer[0],outer[3])
    else:m.face(tag,base[4],base[0],outer[0],outer[3])

# Arch proportions precisely follow the painted letter-box door. Coordinates on the design sheet.
perimeter=[(205,466),(210,438),(221,414),(239,395),(270,379),(312,368),(355,364),
 (398,368),(440,380),(470,394),(490,415),(501,438),(505,467),
 (502,521),(498,571),(493,609),(485,623),(433,635),(354,644),(276,636),(217,625),(206,613),(204,571),(201,521)]
def shield(m):
    cx,cy=354,501
    def point(x,y,d):
        X=(x-cx)*.00325
        Z=1.355-(y-364)*.00326
        return m.vert((X,-.6515+.372*X*X+.113*(Z-.842)**2+d,Z))
    loops=[]
    for r,d in [(.87,-.112),(.963,-.119),(1,-.09),(.983,0)]:
        row=[]
        for j,(x,y) in enumerate(perimeter):
            a,b=mix(cx,x,r),mix(cy,y,r)
            i=point(a,b,d)
            row.append(pt(i,(a-199)/309,(b-360)/287))
        loops.append(row)
    for k in range(3):
        a,b=loops[k],loops[k+1]
        if k==2:
            a=[pp(i[0],pi+2*pi*j/24,.50) for j,i in enumerate(a)]
            b=[pp(i[0],pi+2*pi*j/24,.376) for j,i in enumerate(b)]
            m.strip('inside',a,b)
        else:m.strip('door',a,b)
    for k,tag in [(0,'door'),(3,'inside')]:
        a=loops[k]
        if k==3:a=[pp(i[0],pi+2*pi*j/24,.376) for j,i in enumerate(a)]
        # raised centre of the curved door
        m.fan(tag,a,pt(point(cx,cy,0 if k else -.124),(cx-199)/309 if not k else .5,(cy-360)/287 if not k else .5))
    return m
