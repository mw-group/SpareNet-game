"""The drowned coast. Coordinates are metres, Z up. UV layout uses pixels from top left."""
import math
import numpy as np
from math import cos, sin, pi
tau = 2*pi

class Sculpture:
    def __init__(self, name):
        self.name = 'm3-'+name
        self.P, self.F, self.U, self.tags = [], [], [], []
    def verts(self, pp):
        i=len(self.P)
        self.P.extend(pp)
        return list(range(i,len(self.P)))
    def tri(self,tag,vs,uv):
        self.F.append(tuple(vs))
        self.U.append(uv)
        self.tags.append(tag)
    def finish(self):
        self.P,self.F,self.U=map(np.array,(self.P,self.F,self.U))
        # Angle-weighted normals, independent of triangulation density.
        self.N=np.zeros_like(self.P,dtype=float)
        a,b,c=self.P[self.F].transpose(1,0,2)
        n=np.cross(b-a,c-a)
        n/=np.linalg.norm(n,axis=1)[:,None]
        for i,(p,q,r) in enumerate([(a,b,c),(b,c,a),(c,a,b)]):
            angle=np.arctan2(np.linalg.norm(np.cross(q-p,r-p),axis=1),((q-p)*(r-p)).sum(1))
            np.add.at(self.N,self.F[:,i],n*angle[:,None])
        self.N/=np.linalg.norm(self.N,axis=1)[:,None]
        return self

def ring(m,x,y,z,r,d,n=6,lean=0,rot=0,rough=(),lift=()):
    # A bending section tilts with the axis of the bough.
    s,c=sin(lean),cos(lean)
    pts=[]
    for i in range(n):
        a=rot+i*tau/n
        f=rough[i] if rough else 1.
        xx=-sin(a)*r*f
        pts.append((x+xx*c,y+cos(a)*d*f,z-xx*s+(lift[i] if lift else 0)))
    return m.verts(pts)

def connect(m,tag,A,B,uvA,uvB,offset=0):
    # Walk the two loops, joining corresponding arcs. Seam duplicated only in UV space.
    n,k=len(A),len(B)
    i=j=0
    def pair(i,j):
        return [(A[i%n],uvA[i%len(uvA)]),(B[j%k],uvB[j%len(uvB)])]
    while i<n or j<k:
        p,q=pair(i,j)
        if i<n and (j==k or (i+.5)/n<=(j+.5)/k+offset):
            v=[p,pair(i+1,j)[0],q]
            i+=1
        else:
            v=[p,pair(i,j+1)[1],q]
            j+=1
        m.tri(tag,*zip(*v))

def strip(m,tag,rows,box,levels):
    x,w=box
    uv=[[(x+w*i/len(A),v) for i in range(len(A)+1)] for A,v in zip(rows,levels)]
    for a,b,u,v in zip(rows,rows[1:],uv,uv[1:]):
        connect(m,tag,a,b,u,v)

def disc(row,x,y,w,h,rot=0):
    return [(x-w*sin(rot+i*tau/len(row)),y-h*cos(rot+i*tau/len(row))) for i in range(len(row))]
def lid(m,tag,row,coords,mid,at):
    for i in range(len(row)):
        m.tri(tag,(row[i-1],row[i],mid),(coords[i-1],coords[i],at))

def foot(m,row,far=False):
    if far:
        m.tri('sole',row[::-1],[(179,488),(192,489),(185,505)])
    else:
        uv=disc(row,149,496,13,9)
        for i in range(1,len(row)-1):
            m.tri('sole',[row[0],row[i+1],row[i]],[uv[0],uv[i+1],uv[i]])

def pine():
    m=Sculpture('pine')
    root=ring(m,0,-.019,-.760,.437,.414,3)
    flare=ring(m,.012,-.02,.035,.46,.38,6,.05,0,[1,.84,1.07,.92,.93,.84],
               [.1,.12,-.03,.11,-.04,.16])
    shin=ring(m,.154,.019,.65,.30,.274,6,.25,.09,[.97,1,.94,1.06,1,1])
    knot=ring(m,.342,-.119,1.69,.301,.271,6,-.01,-.05,[1,.96,1,1.08,1.06,1])
    neck=ring(m,.174,-.043,2.61,.263,.227,4,-.27,-.14)
    fork=m.verts([(.074,.238,3.739),(-.224,.136,3.342),(-.244,-.103,3.306),
                  (.024,-.174,3.716),(.261,-.142,3.395),(.26,.156,3.381)])
    foot(m,root)
    strip(m,'bark',[root,flare,shin,knot,neck,fork],(6,120),[506,478,437,374,317,264])
    left=ring(m,-.438,-.099,3.755,.151,.147,4,-1.102,-.364)
    crook=ring(m,-.824,-.207,3.849,.133,.137,3,-.992,-.24)
    bud=ring(m,-1.112,-.251,4.064,.137,.148,3,-.187)
    right=ring(m,.361,.07,4.026,.202,.193,4,.798,.339)
    tip=ring(m,.891,.022,4.353,.176,.193,4,.304,.242)
    strip(m,'lee',[fork[:4],left,crook,bud],(136,56),[373,332,296,264])
    strip(m,'wind',[[fork[i] for i in [0,3,4,5]],right,tip],(136,56),[477,436,383])

    # Low windward pad. The rim pitches up into the shelter of the taller crown.
    low=m.verts([(-1.27,.371,4.152),(-2.102,.126,4.195),(-2.034,-.62,4.131),
                 (-1.537,-.988,4.107),(-.76,-.95,4.158),(-.453,-.046,4.31)])
    belt=m.verts([(-1.158,.605,4.514),(-1.901,.45,4.524),(-2.225,.055,4.466),
                  (-2.256,-.561,4.394),(-1.896,-.868,4.387),(-1.571,-1.164,4.435),
                  (-.89,-1.177,4.541),(-.284,-.741,4.532),(-.24,.016,4.549)])
    h=m.verts([(-1.233,.387,4.814),(-1.852,.26,4.809),(-2.055,-.478,4.738),
               (-1.526,-.968,4.855),(-.89,-.975,4.829),(-.432,-.356,4.794)])
    crest,=m.verts([(-1.284,-.367,4.98)])
    connect(m,'little_under',bud,low,disc(bud,251,306,7.2,6),disc(low,245,303,43,39))
    strip(m,'little',[low,belt,h],(6,282),[254,209,160])
    lid(m,'little_cap',h,disc(h,471,193,35,33),crest,(471,193))

    # The larger leeward crown. Three irregular swelling arcs share the same rim.
    low=m.verts([(.68,1.026,4.71),(-.262,1.324,4.934),(-1.097,.805,4.901),
                 (-1.063,.115,4.969),(-.339,-.695,4.918),(.298,-1.038,4.651),
                 (1.122,-1.209,4.479),(1.694,-.68,4.79),(2.628,-.381,4.534),
                 (2.741,.396,4.537),(2.257,1.016,4.422),(1.323,.809,4.65)])
    belt=m.verts([(.616,1.169,5.099),(.031,1.459,5.243),(-.68,1.395,5.378),
                  (-1.146,.768,5.255),(-1.223,.138,5.23),(-.736,-.469,5.236),
                  (-.208,-.837,5.292),(.113,-1.234,5.017),(.719,-1.404,4.848),
                  (1.36,-1.347,4.937),(1.735,-.988,5.023),(1.872,-.654,5.089),
                  (2.613,-.619,4.916),(2.982,.034,4.834),(2.846,.855,4.88),
                  (2.121,1.224,4.832),(1.625,1.054,4.975),(1.176,1.29,5.211)])
    h=m.verts([(.663,1.048,5.456),(.105,1.271,5.556),(-.533,1.169,5.61),
               (-.972,.482,5.528),(-.663,-.243,5.567),(-.116,-.654,5.608),
               (.334,-1.076,5.373),(.928,-1.261,5.346),(1.53,-1.086,5.272),
               (1.778,-.43,5.341),(2.463,-.405,5.268),(2.775,.238,5.119),
               (2.315,.948,5.222),(1.625,.804,5.32),(1.24,1.07,5.49)])
    crown=m.verts([(.715,.652,5.636),(.058,.932,5.735),(-.489,.561,5.757),
                   (-.194,-.187,5.739),(.469,-.491,5.716),(1.18,-.866,5.509),
                   (1.558,-.075,5.457),(2.112,.213,5.409),(1.327,.541,5.613)])
    p,q=m.verts([(.339,.28,5.715),(1.048,.016,5.68)])
    uv=disc(crown,363,193,64,33)
    mp=dict(zip(crown+[p,q],uv+[(345,188),(383,202)]))
    for i in range(9):
        v=(crown[i],crown[(i+1)%9],p if i<4 else q)
        m.tri('cap',v,[mp[t] for t in v])
    for v in [(p,crown[4],q),(p,q,crown[0])]:
        m.tri('cap',v,[mp[t] for t in v])
    connect(m,'under',tip,low,disc(tip,393,290,10,8),disc(low,402,290,104,52))
    strip(m,'leaves',[low,belt,h,crown],(6,500),[150,100,54,6])
    return m.finish()

# Seven full-height material strips, reused across similar fronds.
swatches=[(202,18),(229,18),(256,18),(283,19),(311,31),(351,31),(391,20)]
def ribbon(m,tag,sections,apex,levels=None):
    u0,w=swatches[int(tag[-1])]
    prev=None
    for i,(x,y,z,width,a,tilt) in enumerate(sections):
        a,tilt=map(math.radians,(a,tilt))
        off=.5*width*np.array([cos(a)*cos(tilt),sin(a)*cos(tilt),sin(tilt)])
        row=m.verts([np.array([x,y,z])-off,np.array([x,y,z])+off])
        t=levels[i] if levels else i/len(sections)
        uv=[(u0,506-154*t),(u0+w,506-154*t)]
        if prev:
            p,q=prev
            m.tri(tag,(p,q,row[1]),[last[0],last[1],uv[1]])
            m.tri(tag,(p,row[1],row[0]),[last[0],uv[1],uv[0]])
        prev,last=row,uv
    tip,=m.verts([apex])
    m.tri(tag,(*row,tip),[uv[0],uv[1],(u0+.5*w,352)])

def dune():
    m=Sculpture('dune')
    def leaf(t,A,B,C,D):
        ribbon(m,'dune'+str(t),[A,B,C],D,[0,.39,.738])
    leaf(0,(-.236,-.067,-.055,.157,18,0),(-.322,-.069,.335,.133,6,13),(-.289,-.009,.562,.093,-12,-17),(-.119,.072,.753))
    leaf(1,(-.103,-.164,-.055,.174,-22,0),(-.161,-.204,.241,.182,-23,8),(-.111,-.217,.444,.11,-16,-25),(.007,-.154,.584))
    leaf(2,(.017,-.238,-.055,.146,15,0),(.066,-.288,.207,.164,15,-21),(.215,-.223,.366,.11,36,-56),(.416,-.092,.435))
    leaf(0,(.18,-.097,-.055,.152,24,0),(.251,-.079,.273,.167,9,-18),(.324,.045,.496,.121,-9,-22),(.459,.248,.666))
    leaf(1,(-.128,.149,-.055,.193,21,0),(-.129,.19,.385,.188,28,-4),(-.048,.285,.688,.117,14,-29),(.162,.436,.794))
    leaf(0,(.011,.211,-.055,.18,-5,0),(.021,.269,.314,.179,3,-15),(.149,.375,.508,.108,-9,-40),(.313,.602,.571))
    ribbon(m,'dune1',[(.191,.114,-.055,.115,63,0),(.344,.209,.263,.093,59,-34)],(.441,.356,.291),[0,.55])
    # The seedheads keep a narrow stem below the awns.
    ribbon(m,'dune3',[(-.121,.027,-.055,.043,19,0),(-.054,.065,.622,.037,20,-12),
           (.041,.108,.844,.094,26,-39),(.184,.194,.970,.078,18,-65)],(.364,.273,1.026),[0,.468,.684,.842])
    ribbon(m,'dune3',[(.055,-.059,-.055,.042,44,0),(.132,.035,.569,.04,46,-13),
           (.244,.114,.766,.091,34,-48),(.357,.182,.842,.081,26,-72)],(.459,.235,.854),[0,.468,.684,.842])
    shape(m,[7]*6+[5]+[9]*2,
          [(0,-16,-28),(-24,-15,0),(24,8,-4),(37,21,14),
           (-43,-39,-36),(34,17,-8),(-6,22),(-6,-7,-3,-2),(27,22,10,4)],.61,.57)
    for i,dx,dy in [(0,-.012,.016),(7,.021,-.009),(14,.014,-.026),(21,.01,.018),
                    (28,-.003,-.027),(35,.019,.014)]:
        m.P[i:i+2,:2] += (dx,dy)
    fit(m,(-.405,-.342),(.46,.602))
    return m.finish()

def weed():
    m=Sculpture('weed')
    # Ribbon paths in a local radial frame. The side drift and rising tip roll
    # about the axis of growth. The two low fronds arch out across the sand.
    def frond(k,bearing,height,reach,curve,phase,twist,spread,climb,drift=0):
        c=[]
        a=math.radians(bearing)
        R=np.array([cos(a),sin(a)])
        T=np.array([-sin(a),cos(a)])
        def path(t):
            r=.095+reach*(1-(1-t)**1.23)+.017*(cos(t*tau+phase)-cos(phase))
            u=curve*(sin(t*8.35+phase)*sin(t*2.05)+.24*t)+drift*t
            xy=R*r+T*u+[.077*t*t,.023*t*t]
            z=-.06+(height+.06)*(t*(1-climb)+climb*sin(t*1.68))
            return np.array([*xy,z])
        for j,t in enumerate([0,.133,.268,.403,.542,.68,.802,.918]):
            center=path(t)
            width=spread*[.064,.096,.126,.147,.154,.142,.108,.074][j]
            d=path(t+.003)-path(t-.003)
            d[0:2]*=.39
            along=d/np.linalg.norm(d)
            normal=np.cross(along,[*T,0])
            normal/=np.linalg.norm(normal)
            side=np.cross(normal,along)
            theta=math.radians(twist*(.41+.77*sin(t*5.4+phase+.08)))
            side=cos(theta)*side+sin(theta)*normal
            c.append([*center,width,math.degrees(math.atan2(side[1],side[0])),math.degrees(math.asin(side[2]))])
        ribbon(m,'kelp'+str(k),c,path(1.),[0,.13,.277,.42,.558,.692,.814,.917])
    frond(4,-147,.726,.148,.057,-.77,36,1.,.03,.017)
    frond(6,-27,.55,.21,.055,.4,58,1.,.16,-.023)
    frond(5,89,.672,.145,.053,1.6,47,.96,.034,.019)
    frond(6,151,.519,.163,.054,1.7,-24,1.,.22,-.026)
    frond(4,30,.337,.211,.035,-1.13,21,.92,.32,.019)
    frond(5,-84,.361,.236,.039,.91,42,.96,.32,.024)
    fit(m,(-.249,-.431),(.375,.26))
    return m.finish()

def shape(m,counts,degrees,sx,sy):
    j=0
    points=np.array(m.P)
    for count,turns in zip(counts,degrees):
        pp=points[j:j+count]
        j+=count
        row=pp[:-1].reshape(-1,2,3)
        center=row.mean(axis=1)
        spine=np.vstack((center,pp[-1]))
        for k in range(len(center)):
            t=k/len(center)
            x,y,z=center[k]
            shake=np.array([x*(sx-1),y*(sy-1),0])*(1-t)**2
            # Preserve a rounded arc through each control.
            if k:shake+=(.10 if count==9 else .196)*(spine[k-1]+spine[k+1]-2*spine[k])
            diff=row[k,1]-center[k]
            a=math.radians(turns[k])
            dx,dy,dz=diff
            v=np.array([cos(a)*dx-sin(a)*dy,sin(a)*dx+cos(a)*dy,dz])
            if count<9:v*=.88
            row[k]=[center[k]+shake-v,center[k]+shake+v]
    m.P=points

def fit(m,mini,maxi):
    pp=np.array(m.P)
    a,b=pp[:,:2].min(0),pp[:,:2].max(0)
    pp[:,:2]=mini+(pp[:,:2]-a)*(np.array(maxi)-mini)/(b-a)
    m.P=pp


def far():
    m=Sculpture('pine-far')
    footring=ring(m,-.033,-.036,-.760,.481,.414,3,0,.28)
    mid=ring(m,.331,-.072,1.722,.337,.31,3,-.01,.245)
    joint=m.verts([(-.115,.216,4.006),(-.23,-.19,3.855),(.37,-.083,3.941)])
    foot(m,footring,True)
    strip(m,'farwood',[footring,mid,joint],(478,28),[506,462,436])
    rim=m.verts([(.052,1.459,5.14),(-2.074,.423,4.752),(-2.256,-.66,4.399),
                 (-.964,-1.117,4.185),(.996,-1.404,4.69),(2.628,-.643,4.706),
                 (2.982,.419,4.952),(1.922,1.207,4.713)])
    cap=m.verts([(-.826,.485,5.675),(.648,-.947,5.757),(1.94,.721,5.521)])
    strip(m,'farleaf',[joint,rim],(420,86),[426,397])
    # Offset the triangulation to meet the three crowns on the shorter arcs.
    connect(m,'farleaf',rim,cap,[(420+86*j/8,397) for j in range(9)],
            [(420+86*j/3,352) for j in range(4)],offset=.122)
    m.tri('fartop',cap,[(423,458),(441,505),(467,447)])
    return m.finish()
