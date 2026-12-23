"""Hand-set sections. All angles in turns, from north through west.
The mapping is in atlas pixels with its origin top left.
"""
import math
import numpy as np
from math import sin,cos,pi,tau
RECT={
 'skirt0':(6,6,506,116),'skirt1':(6,128,506,228),
 'skirt2':(6,240,403,328),'trunk':(415,240,506,328),
 'skirt3':(6,340,279,419),'boot':(291,340,364,419),
 'lod':(376,340,506,506),'drift':(6,431,236,506),
 'reed0':(247,431,262,506),'reed1':(272,431,287,506),'reed2':(297,431,312,506),
 'reed3':(322,431,338,506),'reed4':(348,431,364,463),
 'reed5':(348,473,364,506)}
def atlas(tag,s,t):
    x,y,X,Y=RECT[tag]
    return (x+s*(X-x),y+t*(Y-y))

class Form:
    def __init__(self,name):
        self.name='m4-'+name
        self.p=[]; self.f=[]; self.uv=[]; self.islands=[]
    def vert(self,p):
        self.p.append(tuple(p))
        return len(self.p)-1
    def face(self,ids,tag,sts):
        self.f.append(tuple(ids))
        self.uv.append([atlas(tag,s,t) for s,t in sts])
        self.islands.append(tag)
    def ring(self,n,x,y,z,rx,ry=None,phase=0,h=0,r=1,a=0,tilt=0):
        # Heading variations measured in degrees. Tilt turns +Z towards +X.
        if ry is None: ry=rx
        f=lambda v,i: v[i] if hasattr(v,'__len__') else v
        row=[]
        if self.name=="m4-fir" and n>=7:
            b=z in (.95,2.12,3.31,4.51)
            if b:
                rx*=.924 if n==12 else 1.01; ry*=.924 if n==12 else 1.01
                h=np.array(h)*.77
                z-=.057
                r=1+(np.asarray(r)-1)*.77
            else:
                rx*=1.028 if n==12 else .99; ry*=1.024 if n==12 else .99
                z-=.065
                h=np.array(h)*.92
                r=1+(np.asarray(r)-1)*.61
        for i in range(n):
            u=i/n+phase+f(a,i)/360
            dx=-rx*f(r,i)*sin(tau*u)
            dy=ry*f(r,i)*cos(tau*u)
            row.append((self.vert((x+dx*cos(tilt),y+dy,z+f(h,i)-dx*sin(tilt))),i/n))
        return row+[(row[0][0],1.)]
    def span(self,l,r,tag,v,w,us=(0,1),ut=(0,1)):
        # Interleave two open seam rings. Use the shorter angular diagonal.
        i=j=0
        while i<len(l)-1 or j<len(r)-1:
            a=(*l[i],v,us); b=(*r[j],w,ut)
            if j==len(r)-1 or (i<len(l)-1 and abs(l[i+1][1]-b[1]) < abs(r[j+1][1]-a[1])+1e-7):
                i+=1
                tri=[a,(*l[i],v,us),b]
            else:
                j+=1
                tri=[a,(*r[j],w,ut),b]
            self.face([p[0] for p in tri],tag,[(u0+s*(u1-u0),t) for _,s,t,(u0,u1) in tri])
    def cap(self,l,point,tag,v,w,us=(0,1),rev=False):
        k=self.vert(point)
        for (i,s),(j,t) in zip(l,l[1:]):
            if rev: i,j,s,t=j,i,t,s
            a=us[0]+s*(us[1]-us[0]); b=us[0]+t*(us[1]-us[0])
            self.face([i,j,k],tag,[(a,v),(b,v),((a+b)/2,w)])

def fir():
    g=Form('fir')
    foot=g.ring(5,0,0,-.4,.47,.485,phase=.035,r=[1,1,1.06,1,.98])
    root=g.ring(5,.012,0,.32,.277,.282,phase=.027,h=[0,-.055,.07,-.06,.03])
    bark=g.ring(5,-.036,-.01,1.10,.247,.25,phase=.008,h=[.02,.08,-.07,.08,-.02])
    g.span(foot,root,'trunk',1,.55)
    g.span(root,bark,'trunk',.55,0)
    # Pairs of branch tips and rounded snow shoulders. The largest pillows
    # interrupt the rhythm, with alternating high gaps around the trunk.
    low=g.ring(12,0,0,.95,1.382,1.585,
        h=[-.09,.12,-.03,-.21,.105,-.16,.23,-.12,.02,-.05,.175,-.18],
        r=[1,.87,.98,1,.87,.99,.9,1,.91,.97,.88,1.02],
        a=[0,-3,2,0,-4,-1,-4,-4,2,3,1,0])
    roll=g.ring(12,-.012,-.028,1.51,1.37,1.54,
        h=[-.04,.08,.02,-.20,.07,-.10,.17,-.115,.13,-.065,.1,-.17],
        r=[.98,.95,.90,.998,.99,.903,1.02,.99,.967,.976,.895,.96],
        a=[3,2,-5,-4,-1,5,0,2,0,-1,4,-3])
    neck=g.ring(6,-.064,.016,2.116,.728,.827,phase=.01,h=[.065,-.06,.06,-.06,.025,-.03])
    g.span(bark,low,'skirt0',1,.84)
    g.span(low,roll,'skirt0',.84,.47)
    g.span(roll,neck,'skirt0',.47,0)
    low=g.ring(10,-.053,.04,2.12,1.115,1.28,
        h=[.15,-.16,-.10,.2,-.18,.085,-.22,-.03,.14,-.12],
        r=[.94,1,.85,.9,1.02,.99,1.03,1,.86,.98],
        a=[-4,0,-1,-1,3,2,3,4,-1,-3])
    roll=g.ring(10,-.035,.045,2.69,1.071,1.192,
        h=[.03,-.14,.04,.12,-.1,.1,-.195,-.03,.11,-.11],
        r=[1,.93,1.07,.92,1,.94,.99,.96,.94,.98],
        a=[0,3,2,-4,0,0,1,-1,4,-4])
    neck2=g.ring(5,.008,.032,3.338,.58,.65,h=[.05,.02,-.06,.04,.07])
    g.span(neck,low,'skirt1',1,.84)
    g.span(low,roll,'skirt1',.84,.47)
    g.span(roll,neck2,'skirt1',.47,0)
    low=g.ring(9,.047,.01,3.31,.897,.997,
        h=[-.11,.14,-.175,.01,.165,-.09,.055,-.12,.12],
        r=[1.05,.93,1.02,.935,.91,1,1.01,.93,1],
        a=[5,3,-4,-1,3,-3,3,3,3])
    roll=g.ring(9,.024,0,3.83,.853,.9,
        h=[-.07,.08,-.135,.01,.125,-.095,.105,-.065,.055],
        r=[.94,.96,1,.95,1.03,1,.92,.99,.89],
        a=[4,-1,1,2,1,2,-2,3,0])
    neck3=g.ring(4,-.035,-.036,4.506,.403,.475,h=[.06,-.015,-.04,.04])
    g.span(neck2,low,'skirt2',1,.84)
    g.span(low,roll,'skirt2',.84,.47)
    g.span(roll,neck3,'skirt2',.47,0)
    low=g.ring(7,-.015,-.06,4.51,.645,.717,
        h=[-.08,.13,-.18,.02,.135,-.1,.06],
        r=[1,.89,1.03,.99,.9,1.01,.91],a=[-3,5,-4,4,-3,2,3])
    roll=g.ring(7,-.068,-.033,5.02,.574,.59,
        h=[.025,.07,-.19,.025,.11,-.12,.085],
        r=[.84,.9,1,.96,.96,.97,1],a=[3,-3,-2,4,1,-4,3])
    crook=g.ring(4,.019,.013,5.667,.338,.333,phase=-.022,tilt=.375)
    curl=g.ring(4,.262,.043,6.081,.218,.213,phase=.014,tilt=1.2)
    end=g.ring(3,.535,.078,6.135,.135,.143,phase=-.079,tilt=1.99)
    g.span(neck3,low,'skirt3',1,.87)
    g.span(low,roll,'skirt3',.87,.59)
    g.span(roll,crook,'skirt3',.59,.26,ut=(.12,.88))
    g.span(crook,curl,'skirt3',.26,.1,us=(.12,.88),ut=(.25,.75))
    g.span(curl,end,'skirt3',.10,.035,us=(.25,.75),ut=(.30,.70))
    g.cap(end,(.63,.085,6.012),'skirt3',.035,0,us=(.30,.70))
    return g

def far():
    g=Form('fir-far')
    a=g.ring(3,0,.008,-.40,.476,.486,phase=.015)
    b=g.ring(3,-.03,.015,1.04,.294,.314,phase=.01)
    # Profile fitted against full-size horizontal sections from 32 bearings.
    def course(points):
        a=[(g.vert(point),i/len(points)) for i,point in enumerate(points)]
        return a+[(a[0][0],1.)]
    c=course([(0,1.574,.775),(-1.248,.794,.932),(-1.345,-.722,.747),
              (-.01,-1.633,1.04),(1.345,-.731,.802),(1.231,.805,.842)])
    d=course([(.008,.977,3.39),(-.875,.285,3.176),(-.517,-.767,3.242),
              (.45,-.85,3.141),(.755,.338,3.344)])
    # A leaning, raked closing plane catches the curl of the crown.
    e=course([(-.25,.255,5.857),(-.202,-.371,5.814),(.39,.06,6.279)])
    tag='lod'
    g.face((0,2,1),tag,[(0,.966),(1/6,1),(1/3,.966)])
    g.span(a,b,tag,.966,.833)
    g.span(b,c,tag,.833,.794)
    g.span(c,d,tag,.794,.458)
    g.span(d,e,tag,.458,.079)
    g.face((17,18,19),tag,[(0,.079),(.36,.079),(.18,.0)])
    return g

def drift():
    # The pass wind runs along X. The folds on the lee side travel a little
    # further downwind than the crest. One connected surface, buried hem.
    g=Form('drift')
    stations=[
      [(-1.76,-.216,-.10),(-1.665,-.022,.035),(-1.688,.15,.115),(-1.75,.31,.13),(-1.75,.48,.04),(-1.688,.675,-.1)],
      [(-1.202,-.488,-.1),(-1.225,-.25,.113),(-1.14,.028,.216),(-1.245,.268,.299),(-1.19,.566,.203),(-1.119,.879,-.1)],
      [(-.701,-.807,-.1),(-.784,-.50,.122),(-.71,-.24,.393),(-.621,.14,.489),(-.601,.569,.291),(-.486,.872,-.1)],
      [(-.026,-.9,-.1),(-.194,-.62,.14),(-.223,-.303,.497),(-.148,.036,.55),(.069,.504,.363),(.19,.882,-.1)],
      [(.622,-.783,-.1),(.39,-.526,.122),(.372,-.345,.389),(.388,-.065,.498),(.655,.31,.266),(.859,.715,-.1)],
      [(1.29,-.879,-.1),(1.114,-.622,.137),(1.15,-.325,.329),(1.058,-.16,.332),(1.202,.204,.175),(1.382,.493,-.1)],
      [(1.867,-.684,-.10),(1.75,-.514,.086),(1.734,-.344,.162),(1.719,-.163,.141),(1.774,.06,.06),(1.966,.243,-.1)]
    ]
    rows=[[g.vert(p) for p in station] for station in stations]
    a=g.vert((-1.986,.206,-.1))
    b=g.vert((2.185,-.24,-.1))
    def tri(i,j,k):
        g.face((i,j,k),'drift',[((g.p[v][0]+1.986)/4.171,(.882-g.p[v][1])/1.782) for v in (i,j,k)])
    for j in range(5):
        tri(a,rows[0][j],rows[0][j+1])
        tri(rows[-1][j],b,rows[-1][j+1])
    p=np.array(g.p)
    for l,r in zip(rows,rows[1:]):
        for j in range(5):
            i,k=l[j:j+2]; m,n=r[j:j+2]
            if np.linalg.norm(p[i]-p[n])<np.linalg.norm(p[k]-p[m]):
                tri(i,m,n);tri(i,n,k)
            else:
                tri(i,m,k);tri(k,m,n)
    return g

def tuft():
    g=Form('tuft')
    # A small, slightly scalloped snow pillow. Each root edge is laid
    # precisely on a triangle of the crown of the pillow.
    foot=g.ring(7,0,0,-.054,.34,.34,phase=1/14)
    top=g.ring(5,0,0,.057,.165,.167,h=[.001,-.013,.005,-.002,-.01],r=[1,1.11,.94,1.06,1])
    centre=g.vert((0,0,.085))
    def snow(i,j,k):
        g.face((i,j,k),'boot',[(.5+g.p[v][0]/.666,(.308-g.p[v][1])/.65) for v in (i,j,k)])
    g.span(foot,top,'boot',1,0)
    for i in range(len(g.f)):
        g.uv[i]=[atlas('boot',.5+g.p[v][0]/.666,(.308-g.p[v][1])/.65) for v in g.f[i]]
    for (i,_),(j,_) in zip(top,top[1:]):snow(i,j,centre)
    def blade(sector,t,r,levels,tag):
        # Each tuple indicates a bend in the midrib, the remaining width,
        # and the turning of its plane as it catches the wind.
        pa,pb=(np.asarray(g.p[top[i][0]]) for i in (sector,sector+1))
        pc=np.array(g.p[centre])
        row=[]
        for f in [t-.5*levels[0],t+.5*levels[0]]:
            row.append(g.vert(pc+r*((1-f)*pa+f*pb-pc)))
        last=1
        for k,(x,y,z,width,angle,v) in enumerate(levels[1:]):
            d=math.radians(angle)
            v1=np.array((cos(d),sin(d),0))*width*.5
            mid=np.array([x,y,z])
            if width:
                prev=(np.array(g.p[row[0]])+np.array(g.p[row[1]]))*.5
                tangent=np.array(levels[k+2][:3])-prev
                tangent=tangent/np.linalg.norm(tangent)
                v1-=np.dot(tangent,v1)*tangent
                v1*=width/(2*np.linalg.norm(v1))
                pair=[g.vert(mid-v1),g.vert(mid+v1)]
                g.face((row[0],row[1],pair[0]),tag,[(0,last),(1,last),(0,v)])
                g.face((row[1],pair[1],pair[0]),tag,[(1,last),(1,v),(0,v)])
                row=pair
            else:
                g.face((row[0],row[1],g.vert(mid)),tag,[(0,last),(1,last),(.5,0)])
            last=v
    blade(2,.39,.58,[.69,(-.085,-.111,.211,.067,-12,.61),(-.185,-.158,.298,.053,-12,.305),(-.31,-.189,.317,0,0,0)],'reed0')
    blade(1,.54,.397,[.90,(-.098,-.022,.251,.064,-50,.57),(-.110,.019,.409,.048,-31,.24),(-.074,.063,.518,0,0,0)],'reed1')
    blade(4,.46,.398,[.91,(.064,.096,.260,.067,145,.64),(.141,.156,.412,.052,148,.282),(.248,.208,.479,0,0,0)],'reed2')
    blade(3,.49,.628,[.628,(.143,-.058,.217,.067,59,.641),(.216,-.079,.297,.054,17,.32),(.329,-.108,.336,0,0,0)],'reed3')
    blade(0,.48,.642,[.65,(-.039,.175,.258,.065,215,.441),(.024,.287,.376,0,0,0)],'reed4')
    blade(2,.77,.891,[.391,(.067,-.213,.208,.061,-7,.53),(.147,-.304,.278,0,0,0)],'reed5')
    return g
