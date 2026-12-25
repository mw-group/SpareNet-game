"""Hand-cut cross-sections. Coordinates in metres, x across, z up."""
from sculpt import Part,zip_rows
from pigment import uv
from math import sin,cos,pi,hypot,atan2

UP=(0,0,1)
DOWN=(0,0,-1)
def look(s):return (0,s,0)
def project(key):
    return lambda p:uv(key,.5+p[0]/4,1-p[2]/4)

def mid(b,far):
    m=Part(6 if far else 76 if b else 64)
    for s in (-1,1):
        def line(z,*items):
            return [(-2,s*.3,z)]+[(x,(.30+out)*s,h) for x,h,out in items]+[(2,s*.3,z)]
        foot,sky=line(0),line(4)
        # Arrises of stones terminate in an unbroken face.
        if far: rows=[foot,sky]
        elif b:
            rows=[foot,line(.88,(-.68,.901,-.021),),
                  line(1.94,(-1.4,1.74,.026),(.845,1.99,.018)),
                  line(2.92,(-.51,2.89,-.012),(.46,3.054,-.048),(.77,3.013,.021),(1.62,3.03,.038)),
                  line(3.17,(.017,3.108,.02),(.501,3.15,.028),(.834,3.12,-.031),(1.63,3.135,-.016)),
                  line(3.64,(.831,3.524,.02),(1.44,3.68,.047)),sky]
        else:
            rows=[foot,
                  line(.568,(-1.61,.562,.024),(-.79,.66,-.024),(-.25,.665,.047)),
                  line(.795,(-1.64,.706,-.017),(-.83,.766,.039),(.16,.759,-.018),),
                  line(1.356,(-1.50,1.35,.05),(-1.,1.264,.032),(-.37,1.19,.029)),
                  line(1.594,(-1.46,1.47,-.025),(-.891,1.398,-.012),),
                  sky]
        # All of the relief is on the weather face. The flush courtyard side
        # lets the distance mesh hold the same side profile with six triangles.
        paint=project(('f' if far else '')+('b' if b else 'a'))
        if s>0:
            m.patch([foot,sky],paint,look(s))
        elif far:
            k=(.46,-.26,3.054) if b else (-1.,-.26,1.264)
            rim=foot+sky[::-1]
            for j in range(4):m.face([k,rim[j-1],rim[j]],paint,look(s))
        else:
            z0=3.054 if b else 1.264
            def cut(p):
                x,y,z=p
                if abs(x)==2:return p
                a=min(z/z0,(4-z)/(4-z0))
                d=.04*a*max(.08,min(1,.585+(.3+y)*12))
                spine=(-.68,.845,.46,.501,.831) if b else (-.79,-.83,-1.,-.891)
                if x in spine:d=.04*a
                return x,-.3+d,z
            m.patch([[cut(p) for p in row] for row in rows],paint,look(s))
    return m

def top_plane(m,rims,far,steep=()):
    # Spalls expose the dark cross-grain of the beds.
    for i,(a,b) in enumerate(zip(rims[0],rims[0][1:])):
        d,c=rims[1][i:i+2]
        if not far and i in steep:
            m.panel([a,d,c,b],'post',UP,(.68,.2,.01,.314))
        else:
            m.face([a,b,c,d],lambda p:uv('fsky' if far else 'sky',.5+p[0]*.25,.5+p[1]*1.66),UP)

def coping(far):
    m=Part(10 if far else 80)
    # One continuous bed. The shallow saddle from x=.42 to 1.22 has
    # worn shoulders, with the low point carried across the entire coping.
    # x, front height, back height, front and back wear, back offset
    profile=[
        (-2,   3.95, 3.95,  0,    0,    0),
        (-1.57,3.934,3.951,.021,.008, .06),
        (-1.12,3.968,3.958,.011,.016, .02),
        (-1.01,3.996,3.978,.031,.009, .038),
        (-.54, 4.0,  3.985,.008,.024,-.057),
        (-.08, 3.958,3.926,.017,.039, .065),
        (.42,  3.95, 3.95, .013,.017, 0),
        (.584, 3.789,3.82, .046,.026, .032),
        (.736, 3.75, 3.75, .028,.019, .018),
        (1.028,3.793,3.775,.015,.039, .047),
        (1.22, 3.95, 3.95, .037,.018, 0),
        (1.68, 3.976,3.962,.01, .027,-.036),
        (2,    3.95, 3.95,  0,    0,   0)]
    seat=[(-2,3.65),(-1.14,3.633),(-.92,3.666),(-.17,3.647),
          (.436,3.657),(.768,3.622),(1.27,3.641),(2,3.65)]
    rims=[]
    for s in (-1,1):
        base=[(-2,.3*s,0),(2,.3*s,0)]
        if far:
            top=[(x,.3*s,3.95) for x in (-2,2)]
            bed=[(x,.3*s,3.65) for x in (-2,2)]
            for lo,hi,v,w in [(base,bed,1,.102),(bed,top,.102,0)]:
                m.patch([lo,hi],lambda p:uv('fcrown',.5+p[0]/4,v if p in lo else w),look(s))
        else:
            top=[(x,-.3+d,h) if s<0 else (x+dx,.3-f,k) for x,h,k,d,f,dx in profile]
            bed=[(x,.3*s,z) for x,z in seat]
            m.patch([base,bed],lambda p:uv('a',.5-p[0]/4,0 if p in base else .825),look(s))
            # Retain the painted glint on the lip even where the bed shows
            # through. Compress the dark underside only on the fallen stone.
            def cove(p):
                x,y,z=p
                v=.014 if p in top else .94
                if p in bed and .6<x<1:v=.52
                return uv('cap',.5+x*.25,v)
            m.patch([bed,top],cove,look(s))
        rims.append(top)
    top_plane(m,rims,far)
    return m

def parapet(far):
    m=Part(8 if far else 40)
    rims=[]
    for s in [-1,1]:
        top=[(-2,.25*s,1.1),(-1.12,.238*s,1.043),(-.99,.231*s,.936),
             (-.89,.24*s,1.074),
             (.92,.237*s,.947+.03*s),(1.12,.243*s,1.06),(2,.25*s,1.10)]
        base=[(-2,.25*s,-.30),(2,.25*s,-.30)]
        if s>0:top=[(x,.25,1.1-(1.1-z)*.042) for x,y,z in top]
        else:top=[(x,-.25,z) for x,y,z in top]
        if far:
            top=[top[0],(-.99,-.25,.908),top[-1]] if s<0 else [top[0],top[-1]]
            m.patch([base,top],lambda p:uv('flow',.5+p[0]/4,int(p in base)),look(s))
        else:
            bed=[(-2,.25*s,.732),(-1.042,.25*s,.708),(.961,.25*s,.702),(2,.25*s,.732)]
            m.patch([base,bed],lambda p:uv('a',.5+p[0]/4,.724 if p in bed else 1),look(s))
            m.patch([bed,top],lambda p:uv('cap',.5+p[0]/4,int(p in bed)),look(s))
        rims.append(top)
    if far:m.patch(rims,lambda p:uv('fsky',.5+p[0]/4,.5+1.98*p[1]),UP)
    else:top_plane(m,rims,False)
    return m

def shaft(far,corner=False):
    # Every pair of vertical edges bounds a face or one hand-worn arris.
    # Keep both stack rings identical, including the paint coordinates.
    m=Part((8 if far else 40) if corner else (12 if far else 96))
    d=.45
    if far:
        chains=[[(x,y,0),(x,y,4)] for x,y in
                ([(-d,-d),(d,-d),(d,d),(-d,d)] if corner else
                 [(-d,-d),(.34,-d),(d,-.34),(d,d),(-.34,d),(-d,.34)])]
    else:
        # The corner is a softer cut of the wall stone. Stagger the wear
        # on opposing sides of each bevel, without disturbing the flats.
        cuts=[(.039,[(1.24,.058),(2.82,.032)]),(.048,[(2.42,.033)]),
              (.041,[(1.52,.031),(3.14,.058)]),(.053,[(1.86,.033)]),
              (.038,[(.81,.056),(2.34,.031)]),(.034,[(1.45,.058)]),
              (.043,[(1.75,.053),(2.27,.059)]),(.055,[(2.87,.032)])]
        chains=[]
        for i,(r,wear) in enumerate(cuts):
            if not corner:
                r=[.058,.11,.11,.064,.058,.11,.11,.064][i]
                wear=[]
            def xy(a):
                return [(-d+a,-d),(d-a,-d),(d,-d+a),(d,d-a),
                        (d-a,d),(-d+a,d),(-d,d-a),(-d,-d+a)][i]
            chains.append([(*xy(a),z) for z,a in [(0,r),*wear,(4,r)]])
    # Quiet lengths of wash. Two fragments of masonry continue into
    # plain stone on the returns. Both ends sample the matched selvage.
    corners=[('a',.098,.313),('b',.647,.681),('b',.357,.128),('a',.19,.154),
             ('b',.984,.765),('b',.716,.68),('a',.691,.927),('a',.159,.202)]
    for i,left in enumerate(chains):
        right=chains[(i+1)%len(chains)]
        j=([0,2,4,6] if corner else [0,1,2,4,5,6])[i] if far else i
        def tex(p):
            a=p in left
            t=p[2]*.25
            if corner:
                key,u,v=corners[j]
                return uv(('f' if far else '')+key,u if a else v,1-t)
            # Turn a quiet length of wall glaze across the front of the shaft.
            # Never cross the horizontal marks of the old foot. The broad
            # planes run all the way through, with shade on opposing cuts.
            key,l,r,hi,lo={
                0:('a',.417,.599,0,1),
                1:('post',.70732,.91057,0,.61827),
                2:('a',.682,.49,0,1),
                3:('post',.78862,1,.59251,0),
                4:('a',.276,.468,1,0),
                5:('post',.91057,.70732,.61827,0),
                6:('b',.525,.316,1,0),
                7:('post',1,.78862,0,.59251)
            }[j]
            if far and key=='post':
                l,r,hi,lo=(.69565,.82609,0,.31148) if j==1 else (.82609,.69565,.31148,0)
            key=('f' if far else '')+key
            if j==0:return uv(key,1-t,l if a else r)
            return uv(key,l if a else r,lo if t==0 else hi)
        mid=[left[0][k]+right[0][k] for k in range(2)]
        m.patch([left,right],tex,(*mid,0))
    return m

def leaf(far):
    m=Part(12 if far else 110)
    # Maintain the full throw of the leaf. The iron relief and the board are a
    # single skin. Three rings of loops carry the painting around the knocker.
    outer=[(0,0),(1,0),(1,3),(0,3)] if far else [
        (0,0),(.317,.016),(.616,0),(.927,.026),(1,.099),(1,1.34),(.984,1.537),
        (1,2.31),(.988,2.93),(.919,2.979),(.42,3),(0,3)]
    key='fdoor' if far else 'door'
    def tex(p):return uv(key,p[0],1-p[2]/3)
    a=[(x,-.06 if far else -.056,z) for x,z in outer]
    b=[(x,.06,z) for x,z in outer]
    m.face(b,tex,look(1))
    if far:m.face(a,tex,look(-1))
    else:
        def ring(r,y):return [(.728+r*cos(i*pi/5),y,1.44+r*1.068*sin(i*pi/5)) for i in range(10)]
        out=ring(.198,-.038)
        for prev,nex in [(out,ring(.169,-.060)),(ring(.169,-.060),ring(.122,-.037))]:
            for i in range(10):m.face([prev[i-1],prev[i],nex[i],nex[i-1]],tex,look(-1))
        m.face(nex,tex,look(-1))
        # Split the annulus at the four quadrants to keep the face planar.
        for indices,inside in [([6,7,8,9,10,11],[4,3,2,1,0]),([11,0],[6,5,4]),
                               ([0,1,2,3,4,5],[9,8,7,6]),([5,6],[0,9])]:
            ps=[a[k] for k in indices]+[out[k] for k in inside]
            # Concave n-gons need the actual loop orientation, even at a dent.
            m.polys.append([m.points.setdefault(tuple(round(w,6) for w in v),len(m.points)) for v in ps])
            m.uvs.extend([(u,1-v) for u,v in map(tex,ps)])
    for i,(x,z) in enumerate(outer):
        j=(i+1)%len(a)
        dx,dz=outer[j][0]-x,outer[j][1]-z
        u=.81 if dz<=0 else .039
        m.panel([a[i],b[i],b[j],a[j]],key,(dz,0,-dx),(u,0,u+.135,hypot(dx,dz)/3))
    return m

def gate(far):
    m=Part(24 if far else 130)
    jambs={}
    # Front and back share the recessed door stop and through soffit.
    for s in [-1,1]:
        levels=[(-.30,-.30,-.30,1.,.30,.30), (3,3,3,1.,.30,.30)] if far else [
            (-.30,-.30,-.30,1.20,.344,.195),
            (.72,.806,.826,1.146,.36,.228),
            (.854,.873,.931,1.106,.298,.213),
            (1.864,1.82+.032*s,1.85,1.167,.343,.181),
            (3.104,3.102-.023*s,3,1.096,.318,.196)]
        sections=[]
        for k,(za,zb,zc,r,d,e) in enumerate(levels):
            if far:
                points=[(2*s,-d,za),(s,-.348 if za<0 else -.329,zc),(s,.348 if za<0 else .329,zc),(2*s,d,za)]
            else:
                points=[(2*s,-.3,za),(r*s,-d,zb),(s,-e,zc),(s,e,zc),
                        ((r+.031)*s,d,zb),(2*s,.3,za)]
            sections.append(points)
        jambs[s]=sections[-1]
        for k,(a,b) in enumerate(zip(sections,sections[1:])):
            last=len(a)-2
            for j in range(last+1):
                quad=[b[j],b[j+1],a[j+1],a[j]]
                if j==0 or j==last:
                    side=1 if j else -1
                    def jamb(p):
                        return uv('fa' if far else 'a',(2-abs(p[0]))*.275,(4.0-p[2])/4.3)
                    m.face(quad,jamb,look(side))
                elif j==last//2:
                    m.face(quad,lambda p:uv('fpost' if far else 'post',.464+p[1]*1.675,
                                          .02+(3-p[2])/4.46),(-s,0,0))
                else:
                    side=1 if j>2 else -1
                    # Broken bevel, with a high left edge and an ink return.
                    l,r=(.015,.314) if s==1 else (.961,.668)
                    if j>2:l,r=r,l
                    m.panel(quad,'post',(s*-.65,side,0),(l,(3.32-b[j][2])/4.22,r,(3.32-a[j][2])/4.22))
    L,R=jambs[-1],jambs[1]
    for sign,i,j,k in [(-1,0,1,2),(1,-1,-2,-3)]:
        top=[(-2,.30*sign,4),(2,.30*sign,4)]
        if far:
            m.patch([top,[L[i],L[j],R[j],R[i]]],lambda p:uv('fbeam',.5+p[0]/4,(4-p[2])),look(sign))
        else:
            lip=[L[i],L[j],(-.47,.346*sign,3.129),(.555,.36*sign,3.084),
                 (.66,.302*sign,3.139),(.758,.356*sign,3.12),R[j],R[i]]
            ridge=[(-2,.3*sign,3.764),(-1.68,.31*sign,3.794),
                   (1.43,.303*sign,3.766),(1.557,.276*sign,3.73),(1.735,.324*sign,3.739),(2,.3*sign,3.764)]
            def stoneface(p):
                x=.5+p[0]/4
                v=0 if p in top else .872 if p in lip else .225
                return uv('beam',x,v)
            m.patch([top,ridge,lip],stoneface,look(sign))
            m.patch([lip[1:-1],[L[k],R[k]]],lambda p:uv('beam',.5+p[0]*.25,.812 if p in lip else 1),
                    (0,sign,-1))
    i=1 if far else 2
    m.panel([L[i],R[i],R[i+1],L[i+1]],'fshade' if far else 'beam',DOWN,
            (0,0,1,1) if far else (.012,.63,.59,.999))
    return m

def models(only=None):
    from terrain import bank,elbow,brink,quiet_bank
    result={}
    for k,fn in [('wall-mid-a',lambda f:mid(False,f)),('wall-mid-b',lambda f:mid(True,f)),
                 ('wall-top',coping),('low',parapet),
                 ('cliff',lambda f:bank(False,f)),('cliff-b',quiet_bank),('cliff-top',lambda f:brink(False,f)),
                 ('cliff-corner',elbow),('earth',lambda f:bank(True,f)),('earth-top',lambda f:brink(True,f)),
                 ('pillar',shaft),('door',leaf),('frame',gate),('corner',lambda f:shaft(f,True))]:
        for far in [False,True]:
            name='sw-'+k+('-far' if far else '')
            if only is None or name in only:result[name]=fn(far)
    return result
