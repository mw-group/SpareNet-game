"""Profiles in millimetres. UV rectangles in top-down atlas pixels."""
from math import pi,sin,cos
import bpy
TAU=pi*2
rects={
 'glass':(8,8,1008,224),'inside':(8,244,520,126),'crown':(540,244,264,126),'bulb':(816,244,200,126),
 'rail':(8,382,330,70),'drop':(8,464,330,48),'fin':(350,382,146,130),'hub':(508,382,116,130),
 'rose':(636,382,224,130),'top':(872,382,78,78),'heel':(962,382,54,54),'chalk':(962,448,54,54),
 'shaft':(8,524,1008,80),
 **{'grip'+str(i):(8,616+i*103,1008,91) for i in range(4)}
}
def map_uv(key,uv):
    x,y,w,h=rects[key]
    return [((x+w*u)/1024,1-(y+h*v)/1024) for u,v in uv]
class Surface:
    def __init__(self):
        self.xyz=[]
        self.poly=[]
        self.uv=[]
    def point(self,x,y,z):
        self.xyz.append((.001*x,.001*y,.001*z))
        return len(self.xyz)-1
    def face(self,idx,key,uv):
        self.poly.append(idx)
        self.uv+=map_uv(key,uv)
    def band(self,a,b,key,va,vb,flip=False,rot=False):
        # traverse both circles with the shortest diagonal at changes of density
        n,m=len(a),len(b)
        i=j=0
        while i<n or j<m:
            at=(2*i+1)*m
            bt=(2*j+1)*n
            ii=i+(at<=bt)
            jj=j+(bt<=at)
            p=[a[i%n],b[j%m]]
            u=[(i/n,va),(j/m,vb)]
            if jj>j:
                p.append(b[jj%m])
                u.append((jj/m,vb))
            if ii>i:
                p.append(a[ii%n])
                u.append((ii/n,va))
            if flip: p.reverse(); u.reverse()
            if rot: u=[(s,t) for t,s in u]
            self.face(p,key,u)
            i,j=ii,jj
    def disc(self,ring,center,key,flip=False):
        n=len(ring)
        def uv(i):
            return (.5+.5*sin(TAU*i/n),.5-.5*cos(TAU*i/n))
        for i in range(n):
            p=[ring[i],center,ring[(i+1)%n]]
            u=[uv(i),(.5,.5),uv(i+1)]
            if flip: p.reverse(); u.reverse()
            self.face(p,key,u)
    def pole(self,a,xyz,key,t,flip=False,rot=False):
        n=len(a)
        j=self.point(*xyz)
        for i in range(n):
            p=[a[i],j,a[(i+1)%n]]
            u=[(i/n,t),((i+.5)/n,1),((i+1)/n,t)]
            if flip: p.reverse(); u.reverse()
            if rot: u=[(v,u) for u,v in u]
            self.face(p,key,u)
    def object(self,name,mat):
        me=bpy.data.meshes.new(name)
        me.from_pydata(self.xyz,[],self.poly)
        me.update()
        assert not me.validate(verbose=True)
        channel=me.uv_layers.new(name="UVMap")
        channel.uv.foreach_set('vector',[a for coord in self.uv for a in coord])
        for f in me.polygons:f.use_smooth=True
        me.materials.append(mat)
        ob=bpy.data.objects.new(name,me)
        bpy.context.collection.objects.link(ob)
        me.calc_loop_triangles()
        print(name,len(self.xyz),'vertices',len(me.loop_triangles),'triangles')
        return ob

# Maple and lacquer meet at the break joint at 730 mm
def cue(i):
    S=Surface()
    profile=[
        (1.1,4.25),(3.5,5.95),(6.4,6.35),(34,6.46),(155,6.67),
        (320,7.16),(530,8.62),(730,10.54),
        (750,10.70),(913,11.84),(1008,12.66),
        (1155,13.39),(1306,14.32),(1418,14.87),
        (1430,14.90),(1433,14.55),(1450,14.53),(1456,13.48),(1459,11.3)]
    # 24 radial segments, one smooth taper from chalk to bumper
    def ring(y,r):
        return [S.point(r*cos(a),y,r*sin(a)) for a in [TAU*j/24-pi/2 for j in range(24)]]
    for k,(y,r) in enumerate(profile):
        b=ring(y,r)
        if not k: S.disc(b,S.point(0,0,0),'chalk',True)
        else:
            if y<=730:key,base,span='shaft',1.1,728.9
            else:key,base,span='grip'+str(i),730,729
            S.band(a,b,key,(prev-base)/span,(y-base)/span,rot=True)
        a=b
        prev=y
    S.disc(a,S.point(0,1460,0),'heel')
    return S

# rail surface of revolution about X, junctions have an open window with
# eight vertices on its edge. Those same vertices start each vertical loft.
def lamp():
    s=Surface()
    def ring(x,r,sgn=0):
        c=[]
        for j in range(8):
            t=j*pi/4
            if sgn and ((j-2+2*sgn)%8 in (1,7)):
                # shrink the corners of this cutout to round the shoulder
                base=0 if sgn==1 else pi
                t=base+(.48 if sin(t-base)>0 else -.48)
            c.append(s.point(x,r*sin(t),1320-r*cos(t)))
        return c
    def horizontal(a,b,key,u,v,opening=-5):
        for j in range(8):
            if opening>=0 and j in (opening,(opening-1)%8):continue
            k=(j+1)%8
            s.face([a[j],a[k],b[k],b[j]],key,[(u,j/8),(u,(j+1)/8),(v,(j+1)/8),(v,j/8)])
    # outward finials
    ends=[]
    for side in [-1,1]:
        for k,(x,r,u) in enumerate([(909,17,0),(923,21,.108),(929,21,.17),(935,17,.226),
                    (942,31,.31),(951,36,.39),(962,37,.50),(976,32,.63),(988,21,.756),
                    (990,12,.82),(998,11,.88),(1003,7,.935)]):
            b=ring(side*x,r)
            if not k:ends.append(b)
            elif side<0:horizontal(b,a,'fin',u,pu)
            else:horizontal(a,b,'fin',pu,u)
            a,pu=b,u
        s.pole(a,(side*1006,0,1320),'fin',pu,side>0,True)
    cur=ends[0]
    for x in (-800,-550,0,550,800):
        lower=abs(x)!=550
        t=0 if lower else 4
        # six exterior courses create the socket moulding
        rings=[]
        for d,r,u in [(-38,17,0),(-24,26,.208),(-16.5,31,.30),(0,33,.50),
                       (16.5,31,.70),(24,26,.792),(38,17,1)]:
            nxt=ring(x+d,r,(1 if lower else -1) if abs(d)==16.5 else 0)
            if not rings:horizontal(cur,nxt,'rail',0,1)
            else:horizontal(cur,nxt,'hub',last,u,t if d in (0,16.5) else -5)
            rings.append(nxt)
            last,cur=u,nxt
        l,m,r=rings[2:5]
        prev,next_=(t-1)%8,(t+1)%8
        if not lower: prev,next_=next_,prev
        # counterclockwise around z, starting at left
        window=[l[t],l[prev],m[prev],r[prev],r[t],r[next_],m[next_],l[next_]]
        if lower: shade(s,x,window)
        else: hanger(s,x,window)
    horizontal(cur,ends[1],'rail',0,1)
    # interior vertices of the five cutouts were unused
    used=sorted({i for f in s.poly for i in f})
    remap={k:i for i,k in enumerate(used)}
    s.xyz=[s.xyz[k] for k in used]
    s.poly=[[remap[i] for i in f] for f in s.poly]
    return s

def circle(s,x,z,r,n,wave=0,flute=0):
    pts=[]
    for j in range(n):
        t=TAU*j/n-pi
        d=(1+cos(8*t))*.5
        scallop=(1+cos(6*t))*.5
        rad=r-flute*(1-d)
        pts.append(s.point(x+rad*cos(t),rad*sin(t),z+wave*scallop))
    return pts

def hanger(s,x,window):
    a=window
    p=0
    for z,r,v in [(1358,18,.08),(1366,18,.13),(1374,10,.21),(2317,10,.86),(2324,17,.92),(2336,17,1)]:
        b=circle(s,x,z,r,8)
        s.band(a,b,'drop',p,v,True,True)
        a,p=b,v
    p=0
    for z,r,v in [(2343,27,.11),(2354,34,.25),(2370,52,.49),(2378,68,.67),(2391,71,.84),(2400,65,1)]:
        b=circle(s,x,z,r,12)
        s.band(a,b,'rose',p,v,True)
        a,p=b,v
    s.disc(a,s.point(x,0,2400),'top',True)
def shade(s,x,window):
    a=window
    p=0
    for z,r,n,v in [(1283,16,8,.055),(1271,15,8,.113),(1264,23,8,.19),(1255,24,8,.245),
                    (1249,36,12,.342),(1235,46,16,.47),(1212,51,16,.678),(1207,59,16,.774),(1194,57,16,1)]:
        b=circle(s,x,z,r,n)
        s.band(a,b,'crown',p,v)
        a,p=b,v
    p=0
    # shoulder, flare, soft lobes, rolled metal edge turning into the reflector
    for z,r,n,v,wave,flute in [
        (1184,56,16,.05,0,0),(1155,66,32,.16,0,3.8),(1130,85,32,.28,0,4.2),
        (1109,114,32,.404,0,3.5),(1089,151,32,.55,0,2),(1067,177,32,.679,0,1.5),
        (1042,192,36,.785,2,1.4),(1015,201,36,.863,8,2),(1008,210,36,.906,8,2.7),
        (999,209,36,.945,8,2.7),(995,199,36,.98,8,2.2),(1001,190,36,1,8,1.3)]:
        b=circle(s,x,z,r,n,wave,flute)
        s.band(a,b,'glass',p,v)
        a,p=b,v
    p=0
    for z,r,n,v,wave in [(1036,181,24,.155,3),(1060,164,16,.28,0),(1083,134,16,.432,0),
                          (1120,79,12,.68,0),(1146,54,12,.818,0),(1152,36,12,.9,0),(1128,29,12,1,0)]:
        b=circle(s,x,z,r,n,wave)
        s.band(a,b,'inside',p,v)
        a,p=b,v
    p=0
    for z,r,v in [(1114,33,.10),(1090,51,.30),(1068,57,.436),(1046,53,.58),(1028,43,.72),(1014,25,.86)]:
        b=circle(s,x,z,r,12)
        s.band(a,b,'bulb',p,v)
        a,p=b,v
    s.pole(a,(x,0,1008),'bulb',p)
