"""Low-poly sheet construction in metres, Z up, front -Y."""
import math, json, struct
from math import pi, cos, sin, radians, sqrt
from mathutils import Vector
from pathlib import Path
from atlas import uv
Z=Vector((0,0,1))
O=Vector((0,0,0))
def V(x,y,z=0):return Vector((x,y,z))
def D(a):return V(cos(a),sin(a))
def at(deg):return D(radians(deg))
def perp(d):return V(d.y,-d.x)
def normal_basis(n):
    e=V(1,0,0)
    e=(e-e.dot(n)*n).normalized()
    return e,n.cross(e)

limits=dict(zip('tuft mead flower-a flower-b flower-c wheat cabbage fern reed hay bloom'.split(),[30,48,48,48,48,64,90,90,80,110,900]))

def bounds(name):
    src=(Path(__file__).parent/'refs'/(name+'.glb')).read_bytes()
    doc=json.loads(src[20:20+struct.unpack_from('<I',src,12)[0]])
    acc=[doc['accessors'][p['attributes']['POSITION']] for m in doc['meshes'] for p in m['primitives']]
    a,b=[Vector(f(x[key][i] for x in acc) for i in range(3)) for key,f in [('min',min),('max',max)]]
    return V(a.x,-b.z,a.y), V(b.x,-a.z,b.y)

class Mesh:
    def __init__(self,name):
        self.name=name
        self.vert=[];self.tri=[];self.uv=[]
    def p(self,v,k,u,t):
        i=len(self.vert)
        self.vert.append(v)
        return (i,uv(k,u,t))
    def face(self,a,b,c):
        self.tri.append((a[0],b[0],c[0]))
        self.uv.extend([a[1],b[1],c[1]])
    def bridge(self,base,top,flip=False):
        # A band between two unequal loops, or two rows on an open blade
        i=j=0
        while i<len(base)-1 or j<len(top)-1:
            if j==len(top)-1 or (i<len(base)-1 and (i+.5)*(len(top)-1)<=(j+.5)*(len(base)-1)):
                a,b,c=base[i],base[i+1],top[j]
                i+=1
            else:
                a,b,c=base[i],top[j+1],top[j]
                j+=1
            self.face(a,c,b) if flip else self.face(a,b,c)
    def loops(self,a,b,flip=False):
        self.bridge(a+[a[0]],b+[b[0]],flip)
    def cap(self,a,p,flip=False):
        self.bridge(a+[a[0]],[p],flip)
    def fit(self):
        assert len(self.tri)<=limits[self.name]
        a,b=bounds(self.name)
        lo,hi=[Vector(f(x[i] for x in self.vert) for i in range(3)) for f in (min,max)]
        mul=V(*[(b[i]-a[i])/(hi[i]-lo[i]) for i in range(3)])
        self.vert=[a+V(*[(p[i]-lo[i])*mul[i] for i in range(3)]) for p in self.vert]
        print(self.name,len(self.tri),'tris, fit',*[round(x,3) for x in mul])
        return self
    def strip(self,mat,rows):
        prev=None
        for c,side,t in rows:
            if side is None:
                row=[self.p(c,mat,.5,t)]
            else:
                row=[self.p(c+side*i,mat,.5+.5*i,t) for i in (-1,1)]
            if prev:self.bridge(prev,row)
            prev=row
        return prev

def blade(m,k,root,a,reach,height,drop,width,steps=3,twist=0,sway=0):
    """A curved, broad grass ribbon. Sweep the last section past its crest."""
    d=at(a)
    t=perp(d)
    rows=[]
    profile={
      2:[(0,0,.67,0),(.51,.948,.91,.58),(1,1-drop,0,1)],
      3:[(0,0,.68,0),(.269,.789,.97,.47),(.635,1,.568,.769),(1,1-drop,0,1)],
      4:[(0,0,.67,0),(.147,.63,.964,.342),(.4,.92,.874,.588),(.726,1,.464,.814),(1,1-drop,0,1)]
    }
    for i,(x,z,w,q) in enumerate(profile[steps]):
        offset=reach*x*d+t*sway*(sin(q*pi)*.37+q*q)
        c=root+offset+Z*height*z
        roll=twist*(.36+.64*q)
        side=(perp(at(a+roll)) + Z*(.135*sin(q*3+roll*.05)-.54*q*sin(radians(roll)))).normalized()
        rows.append((c,side*(max(.019,width*(.219 if k!='dry' else .201)) if not i else width*w*.5) if w else None,q))
    m.strip(k,rows)

def grass(m,large=False):
    if large:
        spec=[(-87,.115,.314,.30,.177,.235,3,-33,-.081,'grass'),(-149,.122,.51,.394,.19,.229,4,37,-.093,'glow'),
          (160,.11,.48,.31,.209,.225,3,24,-.04,'shade'),(113,.128,.357,.423,.156,.212,3,-27,.035,'grass'),
          (39,.119,.48,.46,.155,.24,4,29,-.065,'glow'),(-21,.126,.492,.343,.153,.208,3,-39,.04,'grass'),
          (-46,.027,.37,.486,.083,.215,3,-39,.02,'shade'),(169,.05,.365,.579,.055,.205,3,-39,.085,'grass'),
          (60,.047,.21,.514,-.02,.185,2,35,.035,'glow')]
    else:
        spec=[(-88,.044,.147,.257,.169,.133,3,-27,-.062,'grass'),
          (-148,.044,.204,.362,.192,.126,4,33,.003,'glow'),
          (118,.048,.164,.322,.117,.139,3,-25,.021,'shade'),
          (24,.055,.172,.316,.216,.148,4,49,-.028,'grass'),
          (-39,.004,.171,.427,.062,.127,3,-19,-.065,'glow')]
    for a,r,s,h,z,w,q,roll,bend,k in spec:
        blade(m,k,at(a)*(r+.013)-Z*.05,a,s,h,z,w,q,roll,bend)

def flowers(m,kind):
    for i,(x,y,h,a,amt,rad) in enumerate([(0,-.156,.332,-90,.68,.119),(.136,.079,.399,-19,.611,.119),(-.139,.077,.47,-126,.57,.121)]):
        d=at(a)
        n=(Z+amt*d).normalized()
        c=V(x,y,h)
        e,f=normal_basis(n)
        t=perp(at([-67,-127,-56][i]))
        base=V(x*.24,y*.22,-.04)
        bend=base.lerp(c,.585)+V(-.009,-.013,.011)
        tip=m.strip('stem',[(base,perp(at([-130,-47,-109][i]))*.022,0),(bend,t*.018,.58),(c,None,1)])[0]
        ring=[]
        count=10
        r0=[.09,.18,-.22][i]
        for j in range(count):
            a0=2*pi*j/count+r0
            petal=(j%2==0)
            r=rad*{'blue':(1.116,.793),'daisy':(1.062,.854),'gold':(1.009,.979)}[kind][0 if petal else 1]
            z=[.253,-.495,.458][['daisy','gold','blue'].index(kind)]
            z+=.067*sin(a0*3+.91*i)+(.087 if petal else -.056)
            tex=a0
            if kind=='daisy':
                tex=radians([0,45,67.5,90,135,180,225,247.5,270,315][j])
                a0=tex+r0
                r=rad*(.836 if j in (2,7) else 1.027)
                z=.158+.085*cos(tex*4+.29)+.044*cos(tex*3)
                if j in (2,7):z=.03
            ring.append(m.p(c+(cos(a0)*e+sin(a0)*f)*r+n*z*rad,kind,.5+.497*cos(tex),.5+.497*sin(tex)))
        m.cap(ring,(tip[0],uv(kind,.5,.5)))
    for a,r,h,tw,k in [(-144,.244,.219,37,'mint'),(-36,.248,.226,-38,'leaf'),(82,.224,.244,37,'mint')]:
        blade(m,k,at(a)*.056-Z*.04,a,r,h,.124,.199,2,tw,.012)

def fern(m):
    feet=[m.p(at(-120+60*i)*.044+Z*.295,'fern',.5+.07*cos(radians(i*60)),.076+.06*sin(radians(i*60))) for i in range(6)]
    m.cap(feet,m.p(Z*.307,'fern',.5,.076))
    for j in range(6):
        a=60*j-90
        d=at(a)
        t=perp(d)
        root=d*.038+Z*.295
        reach=[.927,.894,.986,.939,.94,.949][j]
        height=[.347,.443,.502,.448,.49,.393][j]
        sway=[-.035,.032,-.053,.013,.02,-.056][j]
        old=[(feet[(j+1)%6][0],uv('fern',.45,0)),(feet[j][0],uv('fern',.55,0))]
        for i,(x,z,w,q) in enumerate([(.263,.729,.144,.256),(.307,.795,.087,.312),
                (.451,.951,.212,.466),(.503,.976,.117,.518),(.663,1,.211,.681),
                (.772,.946,.125,.782),(1,.707,.05,1)]):
            c=root+d*reach*x+Z*height*z+t*(sway*x+.038*sin(x*pi+j)*x)*x
            side=(t+Z*(.22*sin(x*4+j*2))+d*.09*cos(i*1.45)*x).normalized()
            if q==1:
                row=[m.p(c-d*.068+Z*.041-side*w*1.19,'fern',.365,.94),
                     m.p(c+side*.019,'fern',.543,1)]
            else:
                row=[m.p(c+side*w*k,'fern',.5+w/.426*k,q) for k in (-1,1)]
            m.bridge(old,row)
            old=row

def wheat(m):
    # A continuous ribbon from the cut stalk to the nodding head.
    for j,(x,y,a,h,w,tilt) in enumerate([(-.141,.055,161,.844,.176,-41),(.177,.013,24,.752,.178,37),
                 (.019,-.117,-104,.656,.172,-19),(.097,.142,72,.902,.179,-28)]):
        d=at(a)
        t=perp(d)
        b=V(x*.54,y*.54,-.042)
        start=V(x,y,h-.107)
        def side(q):
            theta=radians(tilt)*(1-.17*q)
            pitch=radians(-7+112*q)
            return t*cos(theta)+(d*cos(pitch)-Z*sin(pitch))*sin(theta)
        stem=m.strip('cane',[(b,side(0)*.027,0),(b.lerp(start,.63)-d*.041,side(.03)*.022,.667),(start,side(0)*.023,1)])
        old=[(v[0],uv('ear',u,0)) for v,u in zip(stem,[0,1])]
        for s,z,width,q in [(.05,.157,1,.32),(.199,.249,.975,.68),(.315,.255,.666,.87),(.408,.20,0,1)]:
            c=start+d*s+Z*z
            row=[m.p(c+side(q)*i*w*width*.5,'ear',.5+i*.5,q) for i in ([-1,1] if width else [0])]
            m.bridge(old,row)
            old=row
    for a,r,h,b in [(-149,.387,.585,54),(-87,.294,.55,21),(-23,.422,.684,-46),(131,.389,.794,38)]:
        blade(m,'dry',at(a)*.155-Z*.042,a,r,h,.184,.179,3,b,.063)

def reed(m):
    for j,(x,y,a,h) in enumerate([(-.172,.074,149,1.282),(.213,-.126,-26,1.111)]):
        d=at(a)
        e=perp(d)
        n=(Z+d*[.17,.249][j]).normalized()
        f=n.cross(e)
        c=V(x,y,h)-n*.359
        base=V(x*.46,y*.48,-.304)
        prev=None
        for count,center,r,k,v in [(3,base,.029,'stem',0),(3,c,.021,'stem',1),
                               (4,c+n*.04,.077,'rush',.07),(4,c+n*.333,.073,'rush',.898)]:
            row=[m.p(center+r*(e*cos(i*2*pi/count)+f*sin(i*2*pi/count)),k,i/count,v) for i in range(count)]
            ring=row+[(row[0][0],uv(k,1,v))]
            if prev:
                if v==.07:prev=[(p[0],uv(k,i/3,0)) for i,p in enumerate(prev)]
                m.bridge(prev,ring)
            prev=ring
        tip=m.p(c+n*.359,'rush',.5,1)
        for i in range(4):
            m.face(prev[i],prev[i+1],(tip[0],uv('rush',(i+.5)/4,1)))
    for j,(a,r,h) in enumerate([(-149,.39,.951),(-36,.489,1.083),(26,.482,1.264),(89,.321,1.136),(158,.392,1.227),(-93,.328,.949)]):
        blade(m,['shade','glow','grass'][j%3],at(a)*.152-Z*.304,a,r,h,.117,.157,3,[38,-41,36,29,-39,-26][j],.048)

def build(name):
    m=Mesh(name)
    if name in ('tuft','mead'):grass(m,name=='mead')
    elif name.startswith('flower'):flowers(m,{'a':'daisy','b':'gold','c':'blue'}[name[-1]])
    else:globals()[name](m)
    return m.fit()

def map_disc(m,c,k,n,r,h,ang,tex,lean=0):
    turn=1.91 if k=='head' else 0
    return [m.p(c+D(a)*r+Z*(h+lean*sin(3*a)),k,.5+tex*cos(a+turn),.5+tex*sin(a+turn))
            for a in (ang+j*2*pi/n for j in range(n))]

def cabbage(m):
    start=radians(-60)
    center=V(-.013,.01,0)
    foot=map_disc(m,O,'head',5,.148,-.031,start,.499)
    broad=map_disc(m,center,'head',7,.247,.211,start,.397,.012)
    crown=map_disc(m,center+V(.023,.021,0),'head',7,.173,.38,start+.16,.262,.009)
    m.loops(foot,broad)
    m.loops(broad,crown)
    m.cap(crown,m.p(V(.009,.01,.437),'head',.5,.5))
    for j in range(5):
        theta=start+2*pi*(j+.5)/5
        base=[(foot[(j+i)%5][0],uv('ruffle',i,0)) for i in (0,1)]
        for r,z,span,sweep,roll,v in [(.278,.067,.62,-.063,.006,.33),
            (.349,.302,.672,.027,.048,.804),(.419,.292,.524,.079,.109,1)]:
            row=[]
            for i in [-1,0,1]:
                a=theta+i*span+sweep
                radius=r+(i*.031+.01*cos(j*4.2))*v-roll*.52*abs(i)
                h=z+v*(sin(theta)*.041+.017*sin(4.13*j+2*i))-roll*abs(i)
                if v>.9:
                    h+=.024*cos(j*3+i*2)
                    radius+=.012*sin(j*2+i)-.019*abs(i)
                row.append(m.p(D(a)*radius+Z*h,'ruffle',.5+.5*i,v))
            m.bridge(base,row,True)
            base=row

def hay(m):
    # The peg is continuous with the last ring. Only the bottom is open.
    prev=None
    for j,(n,r,z,v) in enumerate([(8,.59,-.505,.0),(13,.852,.057,.068),(10,.706,.295,.247),
                (10,.708,.687,.549),(9,.502,1.023,.816),(5,.076,1.215,1)]):
        row=[]
        for i in range(n):
            a=2*pi*i/n+pi/2
            ang=a+.051*sin(a*3+j*.5)+.031*cos(7*a-j)
            radius=r*(1+.034*cos(a*3.0+.4*j)+.019*cos(a*5.0+3*j))
            level=z+(.033*sin(3*a+.64*j)+.021*cos(4*a+j))*sin(j*.655)
            if j==1:
                radius+=.052*(-1)**i
                level+=.055*(-1)**(i+1)
            center=V(-.039*v*v,.012*v*v,level)
            row.append(m.p(center+D(ang)*radius,'hay',i/n,v))
        ring=row+[(row[0][0],uv('hay',1,v))]
        if prev:m.bridge(prev,ring)
        prev=ring
    prev=[(pt[0],uv('bark',i/5,0)) for i,pt in enumerate(prev)]
    post=[]
    for i in range(5):
        a=2*pi*i/5+pi/2
        post.append(m.p(V(-.011,.015,1.394)+D(a)*.072+Z*.011*cos(a),'bark',i/5,1))
    m.bridge(prev,post+[(post[0][0],uv('bark',1,1))])
    end=[(p[0],uv('wood',.5+.496*cos(i*2*pi/5),.5+.496*sin(i*2*pi/5))) for i,p in enumerate(post)]
    for i in range(1,4):m.face(end[0],end[i],end[i+1])

def rose(m,c,n,r,k,phase,heading,foot):
    # Sweep the whorl out of the opening in the moss. The low and high
    # edges of the collar follow the local slope of the ground.
    f=-perp(at(heading))
    e=f.cross(n).normalized()
    f=n.cross(e)
    def circle(count,rad,h,start,uvr,ripple,stagger):
        row=[]
        for i in range(count):
            a=(i+start)*2*pi/count
            w=cos(5*a+phase*4+stagger)
            b=a+.04*sin(a*3.0+phase)
            dh=ripple*(w+.32*sin(3*a+stagger))
            radius=rad*(1+.055*w+.03*sin(3*a+2*phase))
            p=c+(radius*(cos(b)*e+sin(b)*f)+n*(h+dh))*r
            v=b+radians(heading)+phase
            row.append(m.p(p,k,.5+uvr*cos(v),.5+uvr*sin(v)))
        return row
    edge=circle(12,1,-.011,0,.408,.104,.4)
    lip=circle(10,.806,.359,.15,.303,.092,1.85)
    bud=circle(6,.418,.529,.22,.155,.081,2.435)
    bottom=[]
    for i,v in enumerate(foot):
        a=i*2*pi/len(foot)+radians(heading)+phase
        bottom.append((v[0],uv(k,.5+.499*cos(a),.5+.499*sin(a))))
    m.loops(bottom,edge)
    m.loops(edge,lip)
    m.loops(lip,bud)
    m.cap(bud,m.p(c+n*(r*.447),k,.5,.5))

def bloom(m):
    # A continuous moss cushion pierced by nine calyx rims.  The bottom
    # edge is the only open loop of this part of the mesh.
    rings=[]
    for j,(rr,h,tex) in enumerate([(1.034,-.14,.499),(.992,.078,.361),(.789,.212,.238)]):
        row=[]
        for i in range(16):
            a=radians(-90+i*22.5)
            r=rr*(1+.054*cos(3*a+.8)+.033*sin(6*a+.41))
            z=h if not j else h+.033*sin(4*a+2*j)+.011*sin(7*a)
            row.append(m.p(D(a)*r+Z*z,'moss',.5+tex*cos(a),.5+tex*sin(a)))
        if rings:m.loops(rings[-1],row)
        rings.append(row)
    outer=rings[-1]
    middle=map_disc(m,O,'moss',8,.196,.49,-pi/2,.067)
    feet=[]
    for j in range(8):
        d=at(-90+45*j)
        pts=[]
        for i in range(6):
            p=.486*d+at(-90+45*j+60*i)*.158
            p.z=.594-.494*p.length
            pts.append(m.p(p,'moss',.5+p.x*.291,.5+p.y*.291))
        feet.append(pts)
    for j in range(8):
        a,b=feet[j],feet[(j+1)%8]
        l,r=middle[j],middle[(j+1)%8]
        u,v,w=outer[j*2],outer[j*2+1],outer[(j*2+2)%16]
        m.bridge([u,v],[a[0],a[1]])
        m.face(v,b[5],a[1])
        m.bridge([v,w],[b[5],b[0]])
        m.bridge([a[1],b[5]],[a[2],b[4]])
        m.face(a[3],a[2],l)
        m.bridge([a[2],b[4]],[l,r])
        m.face(b[4],b[3],r)
    roses=[(.665,.503,.316,49,'pink'),(.637,.458,.235,48,'ivory'),
        (.652,.578,.319,44,'pink'),(.632,.46,.242,40,'ivory'),(.673,.541,.317,47,'pink'),
        (.642,.47,.239,45,'ivory'),(.65,.551,.307,39,'pink'),(.644,.469,.24,46,'ivory')]
    for i,(offset,z,r,pitch,k) in enumerate(roses):
        a=-90+45*i
        d=at(a)
        n=at(a+[-1,2,-4,1,1,0,-3,1][i])*sin(radians(pitch))+Z*cos(radians(pitch))
        c=d*(offset+.034)+Z*z
        rose(m,c,n,r*.949,k,[.2,-.19,.37,.09,-.37,.34,-.29,.15][i],a,feet[i])
    rose(m,V(.007,-.015,.724),V(.065,-.412,.909).normalized(),.382,'pink',-.12,-90,middle)
    # Stagger the smaller sprays in the notches, below the rose faces.
    from mathutils.bvhtree import BVHTree
    cushion=BVHTree.FromPolygons(m.vert,m.tri[:152],all_triangles=True)
    def floor(p):
        hit=cushion.ray_cast(V(p.x,p.y,1),-Z)[0]
        return hit.z if hit else 0
    tips=[]
    for j in range(20):
        a=j*18-90
        d=at(a)
        t=perp(d)
        end=[1.143,1.091,1.135,1.19,1.118][j%5]+.045*cos(3*radians(a))
        high=[.253,.338,.317,.319,.366][j%5]+.024*sin(j*3.66)
        drop=[.168,.186,.165,.18][j%4]
        w=[.263,.247,.287,.256][j%4]
        curl=[.029,-.036,.022,-.027][j%4]
        root=.799
        pos=[]
        for q,z,width,v in [(0,0,.053,.167),(.339,high-.031,w*.46,.376),(.612,high,w*.49,.638),
                           (.867,high-drop*.344,w*.315,.841),(1,high-drop,0,1)]:
            s=root+(end-root)*q
            c=d*s+t*(curl*q*q)+Z*z
            side=(perp(at(a+q*curl*154))+Z*(.19*cos(j)+.084*q)).normalized()
            if not q:
                left,right=[floor(c+side*width*i) for i in [-1,1]]
                c.z=max((left+right)/2,floor(c))+.001
                side.z=(right-left)*.5/width
            else:
                c.z=max(c.z,floor(c)+.046,floor(c+side*width)+.048,floor(c-side*width)+.048)
            pos.append((c,side*width if width else None,v))
        tips.append(m.strip(['leaf','mint','shadowleaf','leaf'][j%4],pos)[0][0])
    for i,(j,r) in enumerate([(2,.076),(6,.08),(10,.074),(14,.08),(18,.075)]):
        a=j*18-90
        d=at(a)
        n=(d+Z*.75).normalized()
        e,f=normal_basis(n)
        anchor=tips[j]
        contact=m.vert[anchor]
        c=contact+n*.031
        ring=[]
        for j in range(8):
            q=j*2*pi/8
            b=c+(cos(q)*e+sin(q)*f)*r+n*(.011*cos(3*q))
            ring.append(m.p(b,'sun',.5+.48*cos(q),.5+.48*sin(q)))
        m.cap(ring,(anchor,uv('sun',.5,.5)))
