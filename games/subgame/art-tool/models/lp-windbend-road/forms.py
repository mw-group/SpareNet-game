"""Surface lofts and tailored planar cuts. Model space is Blender Z up."""
import bpy,bmesh
import numpy as np
from mathutils import Vector,geometry
from math import sin,cos,pi
from paint import texuv
class Surface:
    def __init__(self):
        self.faces=[]; self.verts={};self.labels=[];self.uv=[]
    def vid(self,p):
        key=tuple(round(float(i),7) for i in p)
        return self.verts.setdefault(key,len(self.verts))
    def f(self,ps,tile,uv,lit=0):
        face=[self.vid(p) for p in ps]
        assert len(set(face))==len(ps),(ps,tile)
        assert len(uv)==len(ps)
        self.faces.append(face);self.labels.append(lit)
        self.uv.extend(texuv(tile,*t) for t in uv)
    def quad(self,a,b,c,d,k,u0=0,v0=0,u1=1,v1=1,lit=0):
        self.f([a,b,c,d],k,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)],lit)
    def flat(self,ps,k,axis='xy',lit=0,holes=(),uv=None):
        ax,ay=['xyz'.index(a) for a in axis]
        if not uv:
            a,b=[min(p[i] for p in ps) for i in (ax,ay)]
            w,h=[max(p[i] for p in ps)-l for i,l in [(ax,a),(ay,b)]]
            uv=lambda p:((p[ax]-a)/w,(p[ay]-b)/h)
        if not holes:
            self.f(ps,k,[uv(p) for p in ps],lit)
            return
        paths=[ps,*holes]; points=sum(paths,[])
        polys=[]
        for path in paths:
            r=[Vector((p[ax],p[ay],0)) for p in path]
            polys.append(r)
        for t in geometry.tessellate_polygon(polys):
            vs=[points[i] for i in t]
            self.f(vs,k,[uv(p) for p in vs],lit)
    def loft(self,a,b,k,v0=0,v1=1,repeats=1,lit=0,omit=(),u0=0,u1=1):
        count=len(a)
        assert count==len(b) and count%repeats==0
        for i in range(count):
            if i in omit:continue
            j=(i+1)%count
            u=(i%(count//repeats))*repeats/count
            self.quad(a[i],a[j],b[j],b[i],k,u0+(u1-u0)*u,v0,u0+(u1-u0)*(u+repeats/count),v1,lit)
    def end(self,ring,k='trim',plane='xy',u0=.64,u1=.81,v0=.08,v1=.2,lit=0):
        ax,ay=['xyz'.index(i) for i in plane]
        a,b=[min(p[i] for p in ring) for i in (ax,ay)]
        w,h=[max(p[i] for p in ring)-l for i,l in [(ax,a),(ay,b)]]
        self.f(ring,k,[(u0+(u1-u0)*(p[ax]-a)/w,v0+(v1-v0)*(p[ay]-b)/h) for p in ring],lit)
    def mesh(self,name,bounds):
        verts=np.array(list(self.verts))
        lo,hi=bounds
        pts=lo+(verts-verts.min(0))/np.ptp(verts,axis=0)*(hi-lo)
        me=bpy.data.meshes.new(name)
        me.from_pydata(pts.tolist(),[],self.faces)
        me.uv_layers.new(name='Windbend').data.foreach_set('uv',np.asarray(self.uv,'f').ravel())
        me.polygons.foreach_set('material_index',np.asarray(self.labels,np.int32))
        me.update()
        bm=bmesh.new();bm.from_mesh(me)
        bad=[e for e in bm.edges if not e.is_manifold]
        assert not bad,(name,len(bad),[tuple(tuple(round(t,4) for t in v.co) for v in e.verts) for e in bad[:9]])
        bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        assert all(e.is_contiguous for e in bm.edges),name
        bm.to_mesh(me);bm.free()
        me.update()
        assert not me.validate(),name
        return me

def ring(x,y,z,r,n,phase=pi/2,ry=None):
    return [(x+r*cos(phase+i*2*pi/n),y+(r if ry is None else ry)*sin(phase+i*2*pi/n),z) for i in range(n)]
def rect(x,y,z,a,b):
    return [(x+sx*a,y+sy*b,z) for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
def oct2(a,b,c):
    return [(-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c)]
def panel(y,z,a,b,c):
    return [(x,y,z+h) for x,h in oct2(a,b,c)]
def signs(s,left):
    # Arrow windows are cut out of the metal face. Only the exposed diffusers light up.
    face=panel(.065,1.25,1.227,.452,.102)
    edge=panel(.032,1.25,1.25,.475,.12)
    tail=panel(-.075,1.25,1.25,.475,.12)
    cap=panel(-.11,1.25,1.222,.447,.099)
    cuts=[]
    for x in ([-.70,.02,.74] if left else [-.74,-.02,.70]):
        cut=[(x+a,.065,1.25+b) for a,b in [(-.32,0),(0,.36),(.32,.36),(0,0),(.32,-.36),(0,-.36)]]
        cuts.append(cut)
    trans=lambda p:((p[0]+1.25)/2.5,(p[2]-.775)/.95)
    rightmap=lambda p:trans((p[0]+(.04 if abs(p[0])<1.1 and not left else 0),p[1],p[2]))
    s.flat(face,'sign','xz',holes=cuts,uv=rightmap)
    for cut in cuts:
        s.flat(cut,'sign','xz',lit=1,uv=rightmap)
    s.flat(cap,'back','xz',uv=trans)
    posts=[]
    for x in [-.83,.83]:
        posts.append(rect(x,-.023,.775,.105,.042))
        a=rect(x,-.023,.63,.078,.038)
        c=rect(x,-.023,-.20,.096,.053)
        s.loft(c,a,'leg',0,.833,2)
        s.loft(a,posts[-1],'leg',.833,1,2)
        s.end(c)
    A,B=posts
    under=lambda L:s.flat(L,'trim',uv=lambda p:((p[0]+1.25)/2.5,(p[1]+.08)/.12))
    under([tail[0],edge[0],A[3],A[0]])
    under([tail[1],edge[1],B[2],B[1]])
    under([A[1],A[2],B[3],B[0]])
    for t,l,r in [(tail,[*A[:2]],[*B[:2]]),(edge,[A[3],A[2]],[B[3],B[2]])]:
        under([t[0],*l])
        under([t[1],*r])
        under([t[0],t[1],r[0],l[1]])
    for i in range(8):
        j=(i+1)%8
        s.f([face[i],edge[i],edge[j],face[j]],'sign',[trans(p) for p in [face[i],edge[i],edge[j],face[j]]])
        s.f([tail[i],cap[i],cap[j],tail[j]],'back',[trans(p) for p in [tail[i],cap[i],cap[j],tail[j]]])
        if i:
            q=[edge[i],tail[i],tail[j],edge[j]]
            s.quad(*q,'lip',.05,.14 if i!=4 else .62,.85,.89)
    if not left:s.verts={(-x,y,z):i for (x,y,z),i in s.verts.items()}
def boll(s):
    rs=[];v=[]
    for z,r,t in [(-.20,.412,0),(.105,.388,.234),(.198,.3,.294),(.577,.284,.59),(.733,.45,.698),(.932,.429,.944)]:
        rs.append(ring(0,0,z,r,8));v.append(t)
    for i in range(5):s.loft(rs[i],rs[i+1],'gold',v[i],v[i+1])
    s.end(rs[0])
    for i in range(8):
        p=[rs[-1][i-1],rs[-1][i],(0,0,1)]
        s.f(p,'goldcap',[(.5+x/.86,.5+y/.86) for x,y,z in p])
def drums(s):
    for i,(x,y,ang,k) in enumerate([(0,0,.31,'blue'),(.77,-.192,-2.893,'red'),(.278,-.758,-.115,'blue')]):
        rs=[ring(x,y,z,r,11,pi+ang) for z,r in [(-.10,.344),(.218,.361),(.889,.354),(.95,.326)]]
        for j,(l,h) in enumerate([(0,.328),(.328,.957),(.957,1)]):s.loft(rs[j],rs[j+1],k,l,h)
        s.end(rs[0])
        top=rs[-1]
        s.f(top,k[0]+'lid',[(.5+(a-x)/.652,.5+(b-y)/.652) for a,b,c in top])
def wood(s):
    cuts=[(-1.56,1.47),(-1.48,1.503),(-1.533,1.556),(-1.45,1.588),(-1.546,1.437),(-1.582,1.50)]
    dirs=[0,60,90,120,180,240,270,300]
    for i,(a,b) in enumerate(cuts):
        cx=[-.682,0,.682,-.341,.341,0][i]
        cz=.35+[0,0,0,.586,.586,1.172][i]
        vs=[]
        for j,y in enumerate([a,b]):
            t=[]
            for num,d in enumerate(dirs):
                angle=d*pi/180
                r=(.33875-.00031*(1+cos(num*21+i+3*j)) if d%90 else .34-.0021*(1+cos(num*21+i+3*j)))
                t.append((cx+r*cos(angle),y+.033*sin(i*12.3+num*1.39+j*.43),cz+r*sin(angle)))
            vs.append(t)
            k='heart' if (i,j) in [(0,0),(1,1),(4,0),(5,1)] else 'cut'
            rot=[.07,2.61,.82,-.43,-.32,1.8][i]+j*1.8
            h=1 if i%3 else -1
            s.f(t,k,[(.5+h*((xx-cx)*cos(rot)+(zz-cz)*sin(rot))/.69,
                      .5+((zz-cz)*cos(rot)-(xx-cx)*sin(rot))/.69) for xx,yy,zz in t])
        # different cuts on the same flitch. Only the top trunk gets the full sky bounce.
        high=[.69,.608,.74,.83,.77,.994][i]
        l,r=[(.025,.979),(.78,.22),(.98,.14),(.06,.88),(.975,.328),(.022,.692)][i]
        for j in range(8):
            jj=(j+1)%8
            v0=high*(1-abs((j-2+4)%8-4)/4)
            v1=high*(1-abs((jj-2+4)%8-4)/4)
            s.quad(vs[0][j],vs[1][j],vs[1][jj],vs[0][jj],'bark',l,v0,r,v1)
def granite(s):
    # upturned six-sided roof, one uninterrupted profile from foot to jewel
    p=[(-.30,.583,0),(.175,.541,.162),(.31,.273,.232),
       (1.116,.184,.416),(1.354,.49,.493),(1.495,.463,.533),(1.531,.333,.555),
       (2.036,.339,.737),(2.17,.75,.784),(2.261,.393,.862),(2.502,.119,.924),(2.639,.163,.95)]
    rs=[ring(0,0,z,r,6,pi/2) for z,r,t in p]
    for i in range(len(p)-1):
        s.loft(rs[i],rs[i+1],'stone',p[i][2],p[i+1][2],3,lit=int(i==6))
    s.end(rs[0])
    for i in range(6):
        s.f([rs[-1][i-1],rs[-1][i],(0,0,2.85)],'stone',[(0,.942),(.5,.942),(.25,1)])
def festival(s):
    # eight corner timber T with an actual suspension socket
    outline=[(-.067,-.30),(.067,-.30),(.049,3.121),(.45,3.158),(.45,3.3),(-.45,3.3),(-.45,3.158),(-.049,3.121)]
    f,b=([ (x,y,z) for x,z in outline] for y in (-.054,.054))
    for L in (f,b):
        s.quad(L[0],L[1],L[2],L[7],'cedar',.025,0,.48,.98)
        # top edge split by central stem
        s.f([L[i] for i in [2,3,4,5,6,7]],'cedar',[(.5-3.5*(outline[i][1]-3.16),(outline[i][0]+.45)/.9) for i in [2,3,4,5,6,7]])
    socket=[(x,y,3.121+(x-.049)*.037/.401) for x,y,z in rect(.38,0,0,.021,.02)]
    s.flat([f[2],f[3],b[3],b[2]],'cedar','xy',holes=[socket])
    for i in [0,1,3,4,5,6,7]:
        j=(i+1)%8
        s.quad(f[i],b[i],b[j],f[j],'cedar',.51,.03 if i!=7 else .98,.96,.98 if i!=7 else .03)
    hook=rect(.38,0,3.02,.021,.02)
    s.loft(hook,socket,'trim')
    rs=[ring(.38,0,z,r,7,pi) for z,r in [(2.18,.152),(2.367,.26),(2.835,.264),(3.02,.139)]]
    s.flat(rs[-1],'trim',holes=[hook])
    s.end(rs[0])
    for i,(v,w) in enumerate([(0,.194),(.194,.798),(.798,1)]):
        for j in range(7):
            l=(j+1)%7
            s.quad(rs[i][j],rs[i][l],rs[i+1][l],rs[i+1][j],'paper',j/3 if j<3 else (j-3)/4,v,(j+1)/3 if j<3 else (j-2)/4,w,lit=1)
def street(s):
    # sweep six rails from the foot, around the elbow and out through the fairing
    rs=[]
    for z,y,a,r,q in [(-.3,0,0,.18,.2),(.34,0,0,.179,.193),(.711,0,0,.109,.117),
                       (6.213,0,0,.079,.082),(6.626,-.109,34,.078,.082),
                       (6.897,-.424,71,.073,.076),(7.013,-.855,83,.066,.068),
                       (7.056,-2.027,90,.081,.064),(7.018,-2.19,90,.18,.138),
                       (7.031,-2.847,90,.179,.116),(7.07,-3.,90,.126,.052)]:
        t=a*pi/180
        bottom=.835 if y<-2 else .65
        waist=-.24 if y<-2 else 0
        rs.append([(r*u,y+v*q*cos(t),z+v*q*sin(t)) for u,v in [(-bottom,-1),(bottom,-1),(1,waist),(.65,1),(-.65,1),(-1,waist)]])
    s.end(rs[0]);s.end(rs[-1],'steel','xz')
    for j,(a,b) in enumerate(zip(rs,rs[1:])):
        if j<7:
            v=[0,.163,.265,.775,.819,.872,.913,1]
            if j==6:
                s.loft(a,b,'steel',.32,.913)
            else:s.loft(a,b,'lamp',v[j],v[j+1])
        else:
            for i in range(6):
                h=(i+1)%6
                t=[0,.185,.857,1]
                if i in [5,4,1,2]:
                    s.quad(a[i],b[i],b[h],a[h],'beam',t[j-7],{1:0,2:.46,4:1,5:.46}[i],t[j-6],{1:.46,2:1,4:.46,5:0}[i])
                elif i==0:
                    s.quad(a[i],a[h],b[h],b[i],'lens',0,t[j-7],1,t[j-6],lit=1)
                else:s.quad(a[i],a[h],b[h],b[i],'steel',0,t[j-7],1,t[j-6])
def marker(s):
    # Rectangular mast with tapered foot. Crossbeam grows out of the head.
    rs=[rect(0,0,z,w,d) for z,w,d in [(-.5,.454,.45),(.655,.337,.312),(8.346,.221,.256),(8.9,.264,.27)]]
    for i,(v,w) in enumerate([(0,.17),(.17,1)]):
        # wrap front + side as one half of the pole
        s.loft(rs[i],rs[i+1],'mast',v,w,repeats=2)
    s.end(rs[0])
    s.loft(rs[2],rs[3],'crown',repeats=4,omit=[1,3])
    s.end(rs[-1],'crown','xy',.21,.4,.72,.88)
    for sign in (-1,1):
        base=[rs[2][1],rs[2][2],rs[3][2],rs[3][1]] if sign==1 else [rs[2][0],rs[2][3],rs[3][3],rs[3][0]]
        # Rising wing tips
        def span(x,z,Z,dep):return [(sign*x,-dep,z),(sign*x,dep,z),(sign*(x+.068),dep,Z),(sign*(x+.068),-dep,Z)]
        elbow=span(1.379,8.461,9.04,.195)
        tip=span(1.78,8.546,9.074,.158)
        tip[2]=(sign*1.768,.159,9.08);tip[3]=(sign*1.768,-.159,9.08)
        point={2:(sign*2.10,.106,9.15),3:(sign*2.10,-.106,9.15)}
        for j,(a,b) in enumerate([(base,elbow),(elbow,tip)]):
            for i in range(4):
                if j and i==3:continue
                h=(i+1)%4
                if i in (1,3):
                    s.quad(a[i],b[i],b[h],a[h],'wing',j*.74,0 if i==1 else 1,.74+.26*j,1 if i==1 else 0)
                else:s.quad(a[i],b[i],b[h],a[h],'crown',.12,.73 if i else .08,.87,.9 if i else .22)
        s.quad(tip[0],tip[1],point[2],point[3],'crown',.14,.13,.28,.81)
        s.quad(tip[2],tip[3],point[3],point[2],'crown',.15,.78,.78,.927)
        s.f([tip[0],point[3],tip[3]],'wing',[(.74,0),(1,1),(.74,1)])
        s.f([tip[1],point[2],tip[2]],'wing',[(.74,0),(1,1),(.74,1)])
        # underside of each arm cantilevers out into a steel suspension
        x=sign*1.6
        arm=[elbow[0],tip[0],tip[3],elbow[3]]
        bend=[(x-sign*.105,-.841,8.372),(x+sign*.105,-.841,8.372),(x+sign*.105,-1.152,8.724),(x-sign*.105,-1.152,8.724)]
        collar=rect(x,-1,8.176,sign*.074,-.076)
        cord=rect(x,-1,7.07,sign*.063,-.066)
        s.loft(arm,bend,'steel',.13,.91,omit=[1,3])
        for ii in (1,3):
            h=(ii+1)%4
            s.quad(arm[ii],bend[ii],bend[h],arm[h],'beam',.037,0 if ii==1 else 1,.91,1 if ii==1 else 0)
        s.loft(bend,collar,'cuff',1,0,repeats=4)
        s.loft(collar,cord,'strut',1,0)
        # weights. Identical stamp on the two faces. Top cross section is the cord socket.
        sections=[]
        for z,r,d,c in [(5.55,.619,.776,.157),(5.73,.75,.95,.182),(6.885,.75,.95,.182),(7.07,.608,.751,.165)]:
            sections.append([(x+u,-1+v,z) for u,v in oct2(r,d,c)])
        s.flat(sections[-1],'steel',holes=[cord])
        bottom=rect(x,-1,5.55,.578,.74)
        s.end(bottom)
        sections[0]=bottom
        k='bweight' if sign<0 else 'yweight'
        for j,(a,b) in enumerate(zip(sections,sections[1:])):
            v=[0,.087,.913,1]
            if j==0:
                for i in range(4):
                    s.quad(a[i],a[(i+1)%4],b[2*i+1],b[2*i],k,.11,.004,.89,.087)
                    s.f([a[i],b[2*i],b[2*i-1]],k,[(.11,.004),(.11,.087),(.024,.087)])
                continue
            for i in range(8):
                h=(i+1)%8
                if i%2==0:
                    s.quad(a[i],a[h],b[h],b[i],k,.059,v[j],.941,v[j+1])
                else:s.quad(a[i],a[h],b[h],b[i],k,.005,v[j],.057,v[j+1])
def build(k,bounds):
    s=Surface()
    if k.startswith('arrow'):signs(s,k.endswith('l'))
    else:dict(lantern=granite,lamp=street,paperlamp=festival,logs=wood,bollard=boll,drums=drums,pylon=marker,gate=finish_gate)[k](s)
    return s.mesh(k,bounds)

def pennant(s,x,k):
    # square spar up through the fabric luff, extruded wavy hem ends at a squared tip
    a=rect(x,0,6.78,.041,.042);b=rect(x,0,7.448,.044,.045)
    c=rect(x,0,8.144,.044,.045);d=rect(x,0,8.2,.036,.038)
    s.loft(a,b,'chrome',.17,.97)
    s.loft(b,c,'chrome',.08,.87,omit=[1])
    s.loft(c,d,'steel',.71,.99)
    s.end(d,'chrome','xy',.12,.48,.61,.94)
    last=[b[1],b[2],c[2],c[1]]
    u=0
    for t,y,h,offset in [(.14,.071,.878,.04),(.34,.101,.714,.004),(.62,-.022,.448,-.10),(.83,-.048,.211,-.127),(1,.023,.056,-.155)]:
        q=.346*h;z=7.796+offset
        xx=x+.044+1.006*t
        new=[(xx,y+a,z+b) for a,b in [(-.022,-q),(.022,-q),(.022,q),(-.022,q)]]
        l=(1.02-.98*u)*.48;m=(1.02-.98*t)*.48
        for i in (1,3):
            j=(i+1)%4;sign=1 if i==1 else -1
            s.f([last[i],new[i],new[j],last[j]],k,[(u,.5-sign*l),(t,.5-sign*m),(t,.5+sign*m),(u,.5+sign*l)])
        for i in [0,2]:
            s.quad(last[i],last[i+1],new[i+1],new[i],'trim',.26,.29,.53,.85)
        last=new;u=t
    s.end(last,'trim','yz')
    return a

def tower(s,x):
    # Alternating stacks of resilient tyre buffers over a fluted foot.
    z=.029785
    loops=[ring(x,0,z,.49,12)]
    s.end(loops[0])
    for j in range(4):
        k=['white','tire'][j%2]
        for v,w,r in [(0,.198,.604),(.198,.71,.62),(.71,.908,.574),(.908,1,.471)]:
            b=ring(x,0,z+(w+j)*.499,r,12)
            s.loft(loops[-1],b,k,v,w,2)
            loops.append(b)
    a=loops[-1]
    for z,r,k,v,w in [(2.072,.246,'steel',.65,.91),(2.36,.213,'band',0,1),(5.013,.165,'tower',.02,.902),(5.141,.202,'chrome',.45,.93),(5.42,.232,'trim',.1,.98)]:
        b=ring(x,0,z,r,12)
        s.loft(a,b,k,v,w,4 if k=='band' else 2 if k=='tower' else 1)
        a=b
    return a

def finish_gate(s):
    # Octagonal sections along the span, a shallow upward bow in the centre.
    # Dadoes in the top and bottom faces take all uprights. There are no interior caps.
    def section(x,lo,hi,depth,cut):
        return [(x,y,z+(lo+hi)*.5) for y,z in oct2(depth,(hi-lo)*.5,cut)]
    for sign in [-1,1]:
        st=section(sign*2.57,5.338,6.913,.499,.116)
        step=section(sign*2.82,5.451,6.749,.392,.108)
        shoulder=section(sign*4.87,5.472,6.78,.388,.105)
        side=section(sign*7.938,5.42,6.78,.414,.118)
        end=section(sign*8.037,5.54,6.669,.317,.091)
        if sign==-1: left=st
        else:right=st
        for a,b,t in [(st,step,0),(step,shoulder,1),(shoulder,side,2),(side,end,3)]:
            for i in range(8):
                if t==2 and i in (0,4):continue
                j=(i+1)%8
                if t in (1,2) and i in (2,6):
                    k='checks' if i==2 else 'grille'
                    va,vb=(0,1) if i==2 else (1,0)
                    u0,u1=(0,.402) if t==1 else (.402,1)
                    if sign<0:u0,u1=1-u0,1-u1
                    s.quad(a[i],b[i],b[j],a[j],k,u0,va,u1,vb)
                else:
                    k='steel' if t in (0,3) else 'lip'
                    v= [.08,.25,.45,.75,.95,.86,.37,.16][i]
                    s.quad(a[i],a[j],b[j],b[i],k,.066,v-.074,.845,min(.999,v+.074))
        s.flat(end,'band','yz')
        pennants=[pennant(s,sign*x,k) for x,k in [(5.39,'fb'),(6.495,'fy'),(7.6,'fr')]]
        foot=tower(s,sign*7.56945)
        s.flat([shoulder[4],shoulder[5],side[5],side[4]],'steel',holes=pennants)
        s.flat([shoulder[0],shoulder[1],side[1],side[0]],'trim',holes=[foot])
    for i in range(8):
        j=(i+1)%8
        if i in (2,6):
            s.quad(left[i],right[i],right[j],left[j],'race' if i==2 else 'grille',0,int(i==6),1,int(i!=6))
        else:s.quad(left[i],left[j],right[j],right[i],'lip',.12,.41 if i<4 else .75,.884,.22 if i<4 else .98)
