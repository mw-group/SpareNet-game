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

def battlement(far):
    m=Part(10 if far else 80)
    # Two lost capstones. Both short vertical scars are part of the top skin.
    xs=[-2,-1.53,-1.43,-1.09,-.92,-.84,.01,.115,.71,.79,1.23,1.32,2]
    zs=[3.97,3.92,3.67,3.613,3.65,3.98,4,3.927,3.854,3.646,3.625,3.945,3.97]
    ys=[.3,.292,.261,.285,.29,.298,.272,.296,.28,.245,.272,.296,.30]
    rims=[]
    for s in (-1,1):
        top=[(x+(s>0)*[0,.03,.002,.02,-.028,.01,.02,.06,-.022,.003,-.017,.022,0][i],
              s*ys[i],zs[i]-(s>0)*[0,.039,-.014,-.02,.028,.044,.03,.042,.048,.02,-.025,.025,0][i])
             for i,x in enumerate(xs)]
        foot=[(-2,.30*s,0),(2,.30*s,0)]
        if far:
            top=[top[0],(.74,.30*s,3.616),top[-1]]
            m.patch([foot,top],lambda p:uv('fcrown',.5+p[0]/4,int(p in foot)),look(s))
        else:
            bed=[(x,s*.3,h) for x,th,h in [(-2,.30,3.575),(-1.43,.278,3.556),(-.88,.31,3.57),
                (-.093,.289,3.588),(.32,.257,3.562),(.79,.302,3.565),(1.276,.336,3.556),(2,.30,3.575)]]
            m.patch([foot,bed],lambda p:uv('a',.5-p[0]/4,0 if p in foot else .825),look(s))
            for i,j,ia,ib,l,r in [(0,2,0,1,0,.16),(2,4,1,2,.31,.47),(4,6,2,3,.18,.449),
                                  (6,9,3,5,.44,.696),(9,10,5,6,.32,.465),(10,12,6,7,.772,1)]:
                def face(p):
                    if p in top:q=(p[0]-top[i][0])/(top[j][0]-top[i][0])
                    else:q=(p[0]-bed[ia][0])/(bed[ib][0]-bed[ia][0])
                    return uv('cap',l+q*(r-l),(.06 if i in (2,9) else 0) if p in top else (.33 if i in (2,9) else 1))
                m.patch([bed[ia:ib+1],top[i:j+1]],face,look(s))
        rims.append(top)
    top_plane(m,rims,far,() if far else (1,4,8,10))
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

def pier(far):
    m=Part(12 if far else 96)
    if far:
        outline=[(-.342,-.371),(.341,-.371),(.405,0),(.343,.371),(-.342,.371),(-.405,0)]
        rings=[[(x,y,z) for x,y in outline] for z in (0,4)]
    else:
        rings=[]
        for z,d,r in [(0,.45,.127),(.287,.439,.112),(.77,.419,.093),(.856,.376,.076),
                      (2.09,.375,.114),(3.68,.375,.073),(4,.45,.127)]:
            line=[]
            for i,(x,y) in enumerate([(-d+r,-d),(d-r,-d),(d,-d+r),(d,d-r),(d-r,d),(-d+r,d),(-d,d-r),(-d,-d+r)]):
                h=z
                if z not in (0,4):
                    h+=[.009,-.025,-.004,.035,.014,-.013,-.003,.024][i]
                    x*=1+.025*sin(i*4+z)
                    y*=1+.026*cos(i*5+z*3)
                line.append((x,y,h))
            rings.append(line)
    for a,b in zip(rings,rings[1:]):
        for i,p in enumerate(a):
            j=(i+1)%len(a)
            n=(p[0]+a[j][0],p[1]+a[j][1],0)
            x,y=([(0,.78),(.16,.91),(.76,1),(.96,.18),(.8,.04),(.23,0)] if far else
                [(.12,.743),(.75,.98),(.3,.999),(.97,.735),(.87,.186),(.21,.015),(.78,.115),(.208,.006)])[i]
            def tex(v):
                return uv('fpost' if far else 'post',x if v in (a[i],b[i]) else y,1-v[2]/4)
            m.face([p,a[j],b[j],b[i]],tex,n)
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

def models():
    from terrain import bank,elbow,brink
    result={}
    for k,fn in [('wall-mid-a',lambda f:mid(False,f)),('wall-mid-b',lambda f:mid(True,f)),
                 ('wall-top',battlement),('low',parapet),
                 ('cliff',lambda f:bank(False,f)),('cliff-top',lambda f:brink(False,f)),
                 ('cliff-corner',elbow),('earth',lambda f:bank(True,f)),('earth-top',lambda f:brink(True,f)),
                 ('pillar',pier),('door',leaf),('frame',gate)]:
        for far in [False,True]:
            result['sw-'+k+('-far' if far else '')]=fn(far)
    return result
