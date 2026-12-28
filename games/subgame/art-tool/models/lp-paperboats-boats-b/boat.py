"""A single sewn mesh. Each section traces a fold all the way around the hull.
The two paths share both stem vertices, the keel and the narrow flag edges."""
import math
from math import sin,cos,pi,exp,sqrt
import numpy as np
import bpy,bmesh
from mathutils import Vector

# 15 longitudinal stations along each quarter of the paper
Y=np.array([0,.140,.282,.408,.446,.480,.615,.74,.847,.975,1.105,1.225,1.31,1.367,1.4])
X=np.array([.535,.534,.53,.522,.511,.486,.410,.347,.289,.217,.147,.085,.048,.022,0])
Z=np.array([.463,.464,.471,.483,.487,.492,.506,.527,.554,.587,.634,.699,.757,.802,.834])
KEEL=np.array([.0,.148,.316,.477,.546,.6,.624,.643,.66,.675,.689,.702,.715,.729,.742])
PANEL=np.array([.166,.166,.166,.157,.140,.111,.097,.085,.069,.057,.047,.033,.024,.011,0])
R0=np.array([PANEL,KEEL,.028+.022*(KEEL/.742)**3]).T
R1=np.array([
[.342,0,.14],[.34,.151,.141],[.339,.307,.142],[.334,.485,.146],[.316,.522,.147],[.268,.57,.149],
[.237,.622,.166],[.202,.68,.196],[.172,.735,.227],[.138,.788,.257],[.097,.838,.29],[.064,.89,.325],[.039,.939,.36],[.018,.973,.393],[0,.994,.410]])
R2=np.array([
[.466,0,.304],[.465,.144,.306],[.461,.292,.31],[.453,.453,.316],[.439,.491,.318],[.398,.525,.32],
[.346,.629,.341],[.295,.721,.366],[.249,.81,.39],[.186,.914,.43],[.126,1.014,.481],[.077,1.102,.541],[.046,1.17,.591],[.022,1.213,.639],[0,1.24,.657]])
# Lip: four turned edges. Move inward along the local plan normals,
# keeping the rounded nose of each fold a little thicker.
NX=np.array([1,1,1,.984,.93,.876,.87,.88,.88,.89,.89,.895,.89,.72,0.])
NY=np.array([0,.018,.04,.171,.35,.47,.49,.48,.48,.476,.457,.45,.46,.70,1.])
def rim(inset,dz):
    return np.array([X-inset*NX,Y-inset*NY,Z-dz]).T
R3=rim(.002,.025);R4=rim(.0,.008);R5=rim(.012,0);R6=rim(.036,-.001);R7=rim(.048,.012)
# Offset the ends along the hull too, so the return edge never crosses the stem
for a,b,c in [(R3,.015,.022),(R4,.0,.022),(R5,.013,.021),(R6,.044,.019),(R7,.064,.019)]:
    a[-1,1]=1.4-b
    a[-2,:2]=[c,1.369-b*.97]
    a[-3,:2]=[.047-b*.10,1.31-b*.94]
    a[-4,:2]=[.085-b*.25,1.225-b*.87]
    a[-5,:2]=[.147-b*.55,1.105-b*.74]
R8=np.array([
[.343,0,.243],[.340,.153,.248],[.335,.30,.252],[.328,.429,.261],[.318,.46,.267],[.302,.487,.275],
[.262,.578,.3],[.219,.677,.341],[.186,.757,.376],[.143,.856,.428],[.098,.961,.482],[.065,1.046,.545],[.042,1.11,.589],[.019,1.15,.628],[0,1.179,.661]])
R9=np.array([
[.269,0,.14],[.251,.124,.143],[.23,.244,.15],[.201,.351,.164],[.193,.387,.17],[.184,.416,.18],
[.145,.513,.208],[.112,.616,.239],[.084,.693,.266],[.064,.799,.32],[.050,.89,.377],[.038,.95,.419],[.026,.985,.446],[.014,1.01,.465],[0,1.027,.48]])
ROWS=[R0,R1,R2,R3,R4,R5,R6,R7,R8,R9]
# Simple space for hand painting in pixel centres on the common atlas.
HEIGHT=[15,45,76,104,107,109,114,117,147,178]
TRIM=[0,1,2,3,4,5,7,9,11,13,14]
VALLEY=[0,1,2,3,4,5,6,7,8,9,10,11,12,14]
FULL=list(range(15))

def lerp(a,b,t):
    return (1-t)*a+t*b

def interpolate(a,t):
    i=min(13,int(t))
    return lerp(a[i],a[i+1],t-i)

def both(seq):
    return [-j for j in seq[:0:-1]]+list(seq)

def g(x,rad): return exp(-(x/rad)**2)

class Skiff:
    def __init__(self,h,w):
        self.p=[];self.f=[];self.uv=[]
        self.w=w; self.h=h
        self.off=np.array([(h-2)*512,w*340+2])
    def v(self,p):
        self.p.append(p)
        return len(self.p)-1
    def face(self,*vs):
        points=[];uv=[]
        for i,(x,y) in vs:
            if i not in points:
                points.append(i)
                uv.append(((x+self.off[0])/1024,1-(y+self.off[1])/1024))
        if len(points)>2:
            self.f.append(points); self.uv.extend(uv)
    def stitch(self,a,b):
        # Merge unevenly sampled crease loops with a triangulated fan.
        u,v=sorted(a),sorted(b)
        i=j=0
        while i<len(u)-1 or j<len(v)-1:
            ia=u[i+1] if i+1<len(u) else 1e5
            ib=v[j+1] if j+1<len(v) else 1e5
            if ia==ib:
                self.face(a[u[i]],a[ia],b[ib],b[v[j]]); i+=1; j+=1
            elif ia<ib:
                self.face(a[u[i]],a[ia],b[v[j]]); i+=1
            else:
                self.face(a[u[i]],b[ib],b[v[j]]); j+=1
    def hull(self):
        w=self.w
        joint={};valleys={}
        # A pair of broken fibers withdraw from the rim on wet boats
        for side in [1,-1]:
            last={}
            for k,table in enumerate(ROWS):
                curve={}
                seq=both((TRIM if k==0 else VALLEY if k==9 else FULL))
                if 2<=k<=8 and w:
                    if w==1: seq.extend([7.6,7.81,8.21,8.54])
                    else: seq.extend([7.46,7.65,7.82,8.18,8.37,8.59,-1.77,-1.49,-1.28,-1.12,-.81,-.60])
                for n in sorted(seq):
                    sg=1 if n>=0 else -1
                    t=abs(n)
                    q=interpolate(Y,t)/1.4
                    x,y,z=interpolate(table,t)
                    # A fore-and-aft rise, skew and buckle from carrying water
                    s=sg*q
                    bend=w*(.012*sin(8*s+side)+.012*sin(15*s-side*.87)+.005*cos(25*s+side*.6))
                    wet=[0,.03,.06,.41,.99,1,.99,.93,.24,0][k]
                    if k==3: wet=.91
                    if k==2 or k==8: wet=.60
                    z+=s**3*.025*(k/7 if k<7 else 1.)
                    z*=1-w*.076
                    z+=wet*(bend*(1-q**2)-.006*q**4*w)
                    offset=w*.014*sin(10*s+.3)*x/.535
                    x+=(wet*offset+.012*sin(6*s)*w*z)*(1-q**3)
                    # Tear locations in unrolled coordinates, mirrored on the far panel.
                    if w and k in (2,8):
                        d=(.031*g(n-8,.76)+.020*g(n+1.35,1))*w*.5
                        z-=d
                        x-=d*.48
                    if w and 3<=k<=7:
                        cuts=({7.6:0,7.81:.022,8:.078,8.21:.044,8.54:0} if w==1 else
                              {7.46:0,7.65:.045,7.82:.042,8:.105,8.18:.057,8.37:.046,8.59:0,
                               -1.77:0,-1.49:.033,-1.28:.076,-1.12:.033,-1:.037,-.81:.018,-.60:0})
                        depth=cuts.get(n,0.)
                        if depth:
                            direction=interpolate(R2,t)-interpolate(R4,t)
                            x+=direction[0]*depth*4.2
                            y+=direction[1]*depth*4.2
                            z-=depth*.66
                            x+=.009*depth/.139
                        if w==2:
                            x+=.014*g(n-8.54,.27)+.017*g(n+1.64,.32)
                            z-=.014*g(n+1.64,.30)
                    x*=side
                    y*=sg*side
                    z+=((s*side)**3-s**3)*(.025*min(k/7,1))
                    if t==14: x=0
                    if t==14 and (k,sg*side) in joint: idx=joint[k,sg*side]
                    else:
                        idx=self.v((x,y,z))
                        if t==14:joint[k,sg*side]=idx
                    curve[n]=(idx,(256+250*s,HEIGHT[k]))
                if k==0:
                    bottom={}
                    for n in both([0,1,2,3,4,5,7,9,11,14]):
                        a=abs(n)
                        if a==14: bottom[n]=curve[n]; continue
                        if n*side not in joint:
                            y=np.sign(n*side)*KEEL[a]*.993
                            joint[n*side]=self.v((0,y,-.011+.031*(y/.742)**4))
                        bottom[n]=(joint[n*side],(256+250*Y[a]*np.sign(n)/1.4,6))
                    self.stitch(bottom,curve)
                else:
                    self.stitch(last,curve)
                last=curve
            valleys[side]={n*side:j for n,(j,uv) in last.items()}
        self.peak(valleys)
    def peak(self,valleys):
        w=self.w
        tip=self.axis(0)
        end={}
        edge={}; top={}
        # Folded paper pyramid. The two end ridges meet along the long
        # diagonal, with a small reverse fold under the pole.
        spike=np.array([[.270,0],[.245,.120],[.219,.236],[.188,.35],[.18,.38],[.173,.41],
                        [.144,.504],[.114,.593],[.092,.660],[.069,.735],[.048,.812],[.031,.867],[.015,.911],[.009,.922],[0,.94]])
        for side in (1,-1):
            last={}
            for r,(f,knots) in enumerate([(0,VALLEY),(.135,VALLEY),(.50,[0,1,2,3,5,7,9,11,12,14]),
                                     (.82,[0,2,5,9,11,14]),(.944,[0,5,10,14]),(1,[0,7,14])]):
                cur={}
                for n in both(knots):
                    t=abs(n);sg=1 if n>=0 else -1
                    q=spike[t,1]/.94
                    x0,y0,z0=R9[t]
                    z0*=1-.076*w
                    z0+=sg*.025*(Y[t]/1.4)**3
                    xx=lerp(x0,spike[t,0]*1.08,min(f/.135,1))
                    yy=lerp(y0,spike[t,1]*.81,min(f/.135,1))
                    x=xx*side*(1-f)+tip[0]*f
                    y=yy*sg*(1-f)+tip[1]*f
                    z=lerp(z0,tip[2],f)-(.155*q**1.75*min(1,f/.135)*(1-f))
                    x+=side*(.007*sin(pi*f)*(1-q))
                    if f==1:
                        ang=pi*n/28
                        x=tip[0]+side*.035*cos(ang);y=tip[1]+.035*sin(ang)
                    else:
                        x+=side*.032*q**5*(1-f)*sin(pi*f)*.7
                        if t==14: x=tip[0]*f
                        x+=w*.023*sin(f*4)*sin(q*4*sg+.7)*sin(pi*f)
                        z-=w*.035*sin(pi*f)*(.42+.58*sin(q*5*sg-1))
                        y+=.016*sg*sin(f*pi)*q
                        if f==.944:
                            x+=side*.027*cos(q*pi/2)
                            y+=.026*q*sg
                            z-=.016*q
                    if r==0: idx=valleys[side][n]
                    elif t==14 and (r,sg) in edge:idx=edge[r,sg]
                    else:
                        idx=self.v((x,y,z))
                        if t==14:edge[r,sg]=idx
                    if f==1:
                        top[(n//7 if side==1 else 4-n//7)%8]=idx
                    # The leading edge is the joint between mirrored UV panels
                    u=167+sg*q*(158*(1-f)+7*f)
                    v=334-140*f-(z0-.14)*110*(1-f)
                    cur[n]=(idx,(u,v))
                if last:self.stitch(last,cur)
                last=cur
        self.mast([top[j] for j in range(8)])
    def axis(self,t):
        w=self.w
        return np.array([(.037+.031*t)*w+.013*sin(4*t),.016+.046*t+.009*sin(5*t),1.192-.09*w+t*.69814])
    def mast(self,top):
        self.pole={}
        # profile up the twig and acorn cap
        loft=[(0,.035),(.05,.031),(.145,.028),(.248,.028),(.397,.030),(.525,.029),(.663,.027),(.757,.027),(.804,.029),(.827,.041),(.86,.055),(.888,.058),(.898,.073),(.93,.070),(.958,.053),(.973,.029),(.984,.018),(1,.015)]
        last=None
        for l,(t,r) in enumerate(loft):
            c=self.axis(t)
            this=top if l==0 else [self.v(c+np.array([cos(j*pi/4)*r,sin(j*pi/4)*r,0])) for j in range(8)]
            if 3<=l<=7:self.pole[l-3]=this[1:4:2]
            if last:
                def uv(t,j):
                    if l<=8:return 337+t/.804*168,293+41*((j-1)%8)/8
                    return 6+((j-1)%8)*8.,233-40*(t-.804)/.196
                for j in range(1,9):
                    if 4<=l<=7 and j in (1,2):continue
                    a=j%8;b=(j+1)%8
                    u1,v1=uv(lt,j);u2,v2=uv(t,j)
                    dx,dy=(0,41/8) if l<=8 else (8.,0)
                    self.face((last[a],(u1,v1)),(last[b],(u1+dx,v1+dy)),(this[b],(u2+dx,v2+dy)),(this[a],(u2,v2)))
                if l in [3,7]:self.pole[l-3].insert(1,this[2])
            last=this;lt=t
        for j in range(8):
            self.face((this[j],(95+6*cos(j*pi/4),204+6*sin(j*pi/4))),
                      (this[(j+1)%8],(95+6*cos((j+1)*pi/4),204+6*sin((j+1)*pi/4))),
                      (self.cap if j else self.cap_vertex(c),(95,204)))
        self.flag()
    def cap_vertex(self,c):
        self.cap=self.v(c+[0,0,.010])
        return self.cap
    def flag(self):
        w=self.w
        cols=[0,.053,.124,.226,.338,.445,.554,.666,.762,.851,.93,1]
        if w: cols=sorted(cols+[.515,.589,.805,.89])
        poles=self.pole
        bothsides={}
        for side in [1,-1]:
            prev={}
            grid=[]
            for i,u in enumerate(cols):
                cur={}
                for j,v in enumerate([0,.285,.544,.815,1.]):
                    if u>.85 and j in (1,3):continue
                    if u==1 and j==2: continue
                    if i==0:
                        idx=poles[j][0 if side==1 else -1]
                    else:
                        curl=.044*sin(7.2*u+.53*v*(1.-u)-.5)-.26*u
                        width=.357*(1-u**1.47)+.024*u
                        # Deformed spar and hem. Ragged cuts open in the leeward corner.
                        cut=({.515:.020,.554:.073,.589:.016,.805:.037} if w==1 else
                             {.515:.038,.554:.127,.589:.033,.762:.063,.805:.041,.851:.046} if w==2 else {})
                        low=cut.get(u,0)
                        high={.666:.014,.762:.008,.805:.015,.89:.022}.get(u,0) if w==2 else 0
                        height=(v-.5)*width+low*(1-v)-high*v
                        z=.351-.042*u+.029*sin(7.2*u+.1)*min(1,u*3)+height
                        z-=w*(.049*u+.020*sin(u*3.6))+.077*(w/2)**2*u**4
                        axis=lerp(self.axis(.248+.509*v),self.axis(.49),min(1.,u*2.25))
                        z=lerp((axis[2]-self.axis(0)[2]),z,min(1,u*7))
                        x=axis[0]+curl*min(1,u*8)+w*.017*u+side*.010
                        y=axis[1]+.024+u*.607
                        idx=self.v([x,y,self.axis(0)[2]+z])
                    cur[j]=(idx,(341+160*u,237-(v-.5)*(85*(1-u**1.47)+6*u)))
                if prev:self.stitch(prev,cur)
                prev=cur;grid.append(cur)
            bothsides[side]=grid
        for j in [0,4]:
            dy=3 if not j else -3
            for i in range(len(cols)-1):
                a,ua=bothsides[1][i][j];b,ub=bothsides[1][i+1][j]
                c,_=bothsides[-1][i+1][j];d,_=bothsides[-1][i][j]
                uvb=(ub[0],ub[1]+dy);uva=(ua[0],ua[1]+dy)
                if i==0:
                    mid=poles[j][1];mu=(ua[0]+2,ua[1]+dy*.5)
                    self.face((mid,mu),(a,ua),(b,ub))
                    self.face((mid,mu),(b,ub),(c,uvb))
                    self.face((mid,mu),(c,uvb),(d,uva))
                else:self.face((a,ua),(b,ub),(c,uvb),(d,uva))
        a,ua=bothsides[1][-1][0];b,ub=bothsides[1][-1][4]
        c,_=bothsides[-1][-1][4];d,_=bothsides[-1][-1][0]
        self.face((a,ua),(b,ub),(c,(504,234)),(d,(504,240)))
    def make(self,low,high):
        self.hull()
        xyz=np.array(self.p,dtype=float)
        xyz[:,0]+=self.w*.027*(xyz[:,1]/1.4)**3
        xyz[:,2]+=self.w*.032*(xyz[:,1]/1.4)**3
        xyz=(xyz-xyz.min(0))/np.ptp(xyz,axis=0)*(high-low)+low
        me=bpy.data.meshes.new('hard')
        me.from_pydata(xyz,[],self.f)
        me.uv_layers.new(name='Paper')
        me.uv_layers.active.uv.foreach_set('vector',np.array(self.uv,dtype=np.float32).ravel())
        bm=bmesh.new()
        bm.from_mesh(me)
        unused=[v for v in bm.verts if not v.link_faces]
        if unused: bmesh.ops.delete(bm,geom=unused,context='VERTS')
        bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY')
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        print('build',self.h,self.w,'vertices',len(bm.verts),'triangles',len(bm.faces),'nonmanifold',len([a for a in bm.edges if not a.is_manifold]),'small edges',len([e for e in bm.edges if e.calc_length()<.01]),'min',min(e.calc_length() for e in bm.edges))
        from mathutils.bvhtree import BVHTree
        bm.faces.index_update()
        bm.faces.ensure_lookup_table()
        tree=BVHTree.FromBMesh(bm)
        cross=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(bm.faces[a].verts).intersection(bm.faces[b].verts)]
        print('short edges',[(e.index,[tuple(round(z,3) for z in v.co) for v in e.verts]) for e in bm.edges if e.calc_length()<.010][:4])
        print('intersections',len(cross),[(a,b,tuple(round(v,3) for v in bm.faces[a].calc_center_median()),tuple(round(v,3) for v in bm.faces[b].calc_center_median())) for a,b in cross[:20]])
        for f in bm.faces: f.smooth=True
        for e in bm.edges: e.smooth=e.calc_face_angle(0)<.96
        bm.to_mesh(me)
        bm.free()
        me.update()
        ob=bpy.data.objects.new('hard',me)
        bpy.context.collection.objects.link(ob)
        return ob
