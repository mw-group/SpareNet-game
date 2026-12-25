"""Landforms. The courses at the sides and the four corners all land at y=0."""
from sculpt import Part,zip_rows
from pigment import uv
from math import hypot

front=(0,-1,0)
up=(0,0,1)
def line(z,*inside):
    return [(-2,0,z),*inside,(2,0,z)]

def bank(soil,far):
    m=Part((6 if soil else 8) if far else (60 if soil else 76))
    key=('f' if far else '')+('soil' if soil else 'rock')
    def paint(p):return uv(key,.5+p[0]*.25,1-p[2]*.25)
    base,top=line(0),line(4)
    if far:
        if soil:
            a,b=base
            d,c=top
            e,f=(.484,-.298,.528),(-1.183,-.308,2.655)
            for tri in [(a,b,e),(b,c,e),(e,c,f),(a,e,f),(a,f,d),(f,c,d)]:
                m.face(tri,paint,front)
        else:
            mid=line(1.71,(-.4394,-.4507,1.9841),(.3482,.3373,2.1743))
            m.patch([base,mid,top],paint,front)
    elif not soil:
        # Stone planes rake to the right. The bed rolls out to a lip on the right.
        a=line(.887,(-1.44,-0.1548,.68),(-1.08,-0.2267,.94),(-.257,.119,.75),
               (.34,-.097,.88),(1.29,-0.1976,.961))
        b=line(1.53,(-1.275,-0.2,1.27),(-.706,-.393,1.76),(.024,0.2243,1.48),
               (.343,-0.3094,1.506),(.73,-0.323,1.59),(1.376,-0.272,1.78))
        c=line(1.86,(-1.12,-0.386,1.995),(-.615,-.46,1.94),(.067,0.2798,1.68),
               (.446,0.168,1.67),(.874,.041,1.746),(1.51,-0.209,1.941))
        d=line(2.51,(-.899,-0.2806,2.821),(-.481,-0.3004,2.598),(.12,0.2941,2.25),
               (.672,.353,2.216),(1.22,0.017,2.45),(1.68,-0.0614,2.55))
        e=line(3.382,(-.446,-.115,3.475),(.55,0.1767,3.31),(1.18,0.1564,3.215),(1.62,0.027,3.16))
        # Unfold the shelf lips into the painted light, preserving the return.
        def cliffs(p):
            x,y,z=p
            if p in b:z-=max(0,min(1,(x+.06)*3,(1.48-x)*2.1))*.124
            if p in c:z+=max(0,min(1,(x+.06)*3,(1.48-x)*2.1))*.123
            return uv(key,.5+x/4,1-z/4)
        m.patch([base,a,b,c,d,e,top],cliffs,front)
    else:
        a=line(.45,(-1.33,-.066,.59),(-.403,-.173,.445),(.53,-.208,.38),
               (.866,-.238,.437),(1.496,-.191,.545))
        b=line(.65,(-.524,-.155,.77),(.56,-.243,.512),(.792,-.379,.588),(1.22,-.362,.635),(1.66,-.232,.762))
        c=line(.953,(-1.37,-.13,1.273),(.228,-.278,.914),(.669,-.262,.694),
               (1.161,-.144,.764),(1.61,-.166,.864))
        d=line(1.82,(-1.31,-.245,1.839),(-.841,-.307,1.569),(.408,-.166,1.761),(1.359,-.118,1.831))
        e=line(2.973,(-1.687,-.111,3.09),(-.821,-.31,2.739),(-.28,-.21,2.815),
              (.97,-.129,2.786),(1.57,-.091,3.063))
        def soilface(p):
            x,y,z=p
            if p in c and .4<x<1.61:z+=.113
            if p in b and .6<x<1.45:z-=.026
            return uv(key,.5+.25*x,1-z*.25)
        m.patch([base,a,b,c,d,e,top],soilface,front)
    return m

def elbow(far):
    m=Part(8 if far else 76)
    path=[(-1,0),(-.686,.008),(-.439,.103),(-.215,.243),(-.064,.49),(-.014,.758),(0,1)]
    if far:path=[(-1,0),(-.51,.073),(-.205,.238),(-.048,.536),(0,1)]
    sections=[]
    for z,sw in ([(0,0),(4,0)] if far else [(0,0),(.887,.04),(1.53,.069),(1.86,-.024),(2.51,-.046),(3.382,.021),(4,0)]):
        section=[]
        for i,(x,y) in enumerate(path):
            if i and i<len(path)-1 and not far:
                dx=[0,.06,.47,.845,.77,.27,0][i]
                dy=[0,.29,.83,.69,.38,.05,0][i]
                section.append((x+dx*sw,y-dy*sw,z+sw*(i-2.51)*.598))
            else:section.append((x,y,z))
        sections.append(section)
    for low,high in zip(sections,sections[1:]):
        for i in range(len(path)-1):
            def tex(p):
                u=(i+int(p in [low[i+1],high[i+1]]))/(len(path)-1)
                return uv('frock' if far else 'rock',u,1-p[2]*.25)
            m.face([low[i],low[i+1],high[i+1],high[i]],tex,(1,-1,0))
    return m

def brink(soil,far):
    m=Part(10 if far else 80 if soil else 90)
    key=('f' if far else '')+('soil' if soil else 'rock')
    height=2.5 if soil else 3.
    depth=1.5 if soil else 2
    foot=line(0)
    back=[(-2,depth,height),(2,depth,height)]
    if far:
        high=[(-2,0,height),(-.012,-.328,2.484) if soil else (-.592,-.369,2.999),
              (.516,-.0646,2.4134) if soil else (.473,.195,2.927),(2,0,height)]
        pivot=(.536,-.0604,1.7491) if soil else (-.867,-.277,1.076)
        if soil:rim=foot+high[::-1]
        else:
            rim=foot+[high[2],high[1],high[0]]
            m.face([foot[1],high[3],high[2]],lambda p:uv(key,.5+p[0]*.25,1-p[2]*.316),front)
        for j in range(len(rim)):
            m.face([pivot,rim[j-1],rim[j]],lambda p:uv(key,.5+(-1 if soil else 1)*.25*p[0],
                   (.735 if p[2]==0 else (height-p[2])*.345) if soil else 1-p[2]*.316),front)
        m.patch([high,back],lambda p:uv('frocktop',.5+.25*p[0],int(p in high)),up)
        return m
    if soil:
        b=line(1.899,(-.732,0.0,1.916),(.22,-0.0615,1.83),(1.346,-0.0328,1.755))
        c=line(2.276,(-1.63,-.154,2.144),(-.975,-.203,2.212),(-.406,-.254,2.231),
               (.416,-.205,2.262),(1.225,-.239,2.21),(1.692,-.112,2.137))
        crest=line(2.5,(-1.624,-.147,2.423),(-1.13,-.255,2.472),(-.753,-.3,2.418),
                   (-.089,-.285,2.497),(.544,-.161,2.388),(1.04,-.267,2.44),(1.44,-.213,2.384),(1.796,-.112,2.456))
        # Reverse the soil for the hanging roots and bury their shoulders
        # beneath a strip of overhanging turf.
        def tex(p):
            x,y,z=p
            return uv(key,.5-.25*x, .735 if z==0 else max(0,(2.5-z)*.345))
        m.patch([foot,b,c],tex,front)
    else:
        a=line(1.021,(-1.454,-0.1187,.92),(-.895,-.239,.888),
               (.244,0.0719,1.037),(.871,-.048,.875),(1.29,-0.1973,.951))
        c=line(2.478,(-1.43,-.23,2.456),(-.923,-0.3532,2.268),(-.389,-0.32,2.516),
               (.153,-.218,2.67),(.49,0.1551,2.49),(1.138,0.15,2.245),(1.766,-0.049,2.39))
        crest=line(3,(-1.55,-.107,2.883),(-1.306,-.181,2.706),(-.822,-.286,2.768),
                   (-.677,-.293,3.05),(0,-.185,3),(.285,-.08,3.087),(.709,.154,2.742),
                   (1.169,.136,2.696),(1.369,.008,2.94),(1.707,-.046,3.032))
        tex=lambda p:uv(key,.5+p[0]/4,1-p[2]*.317)
        m.patch([foot,a,c],tex,front)
    ledge=[(-2,.344,height),(-1.20,.145,height-.075),(.217,.22,height-.02),
           (1.40,.214,height-.06),(2,.344,height)]
    # Blades are individually folded out from the ridge. Each is one peaked
    # triangular fold with an exposed, ink-loaded face, connected on all sides.
    knives=[(1,.19,-.031,.149),(1,.52,.065,.127),(4,.33,-.044,.118),(7,.14,.051,.159),(7,.55,.084,.132)] if soil else [
            (2,.21,-.023,.295),(2,.54,.062,.208),(9,.21,.035,.14),(9,.59,.099,.122)]
    def ground(p):return uv('rock' if not soil else 'soil',.5+p[0]*.25,.731-(p[1]+.32)*.269)
    def lip(p):return uv('sky',.5+p[0]*.25,0 if p in ledge else 1)
    m.patch([ledge,back],ground,up)
    # Re-triangulate the rim at the four tufts, so there is no floating grass.
    seams={}
    for tri in zip_rows(crest,ledge):
        top=[p for p in tri if p in crest]
        if len(top)==2:
            i=crest.index(top[0])
            cuts=[k for k in knives if k[0]==i]
            if cuts:
                a,b=top
                d=tri[-1]
                def at(t):
                    return tuple(v+t*(w-v) for v,w in zip(a,b))
                start=a
                for _,t,wind,h in cuts:
                    mid=at(t)
                    end=at(t+.068/(b[0]-a[0]))
                    seams.setdefault((a,b),[]).extend([mid,end])
                    point=(mid[0]+wind,mid[1]+.042,mid[2]+h)
                    m.face([start,mid,d],lip,up)
                    m.face([mid,end,point],[uv('post',x,y) for x,y in [(.73,.955),(.98,.955),(.85,.064)]],front)
                    m.face([mid,point,d],[(uv('sky',.52,.6)),uv('sky',.58,.92),uv('sky',.28,.06)],None)
                    m.face([point,end,d],[uv('sky',.51,.94),uv('sky',.64,.66),uv('sky',.85,.04)],None)
                    start=end
                m.face([start,b,d],lip,up)
                continue
        m.face(tri,lip,up)
    for tri in zip_rows(c,crest):
        p,q,r=tri
        path=[r]+seams.get((r,q),[])+[q]
        for x,y in zip(path,path[1:]):m.face([p,x,y],tex,front)
    return m
