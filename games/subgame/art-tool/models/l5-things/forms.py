"""Parametric surfaces in metres. s,t are trim coordinates from the lower left."""
from math import *
import numpy as np
from collections import Counter
limits={'shelf':360,'shelf-far':30,'shelf-low':220,'desk':520,'chute':340,'trolley':360,'lamp':240,'heap-a':200,'heap-b':420,'heap-b-far':40,'loose':60,'letter':260}
models={}
def start(name):
    global P,F,T,seen
    P=[];F=[];T=[];seen={}
    models[name]=(P,F,T)
def face(verts,tex,uv=None,flip=False):
    if tex=='beam':tex='post'
    if tex=='wine':tex=('hide',.36,.14,.427,.85)
    if uv is None: uv=[(0,0),(1,0),(1,1),(0,1)]
    if isinstance(tex,tuple):
        tex,x0,y0,x1,y1=tex
        uv=[(x0+u*(x1-x0),y0+v*(y1-y0)) for u,v in uv]
    assert len(uv)==len(verts),(verts,uv)
    ids=[]
    for xyz in verts:
        p=tuple(round(float(k),6) for k in xyz)
        if p not in seen:
            seen[p]=len(P);P.append(p)
        ids.append(seen[p])
    assert len(set(ids))==len(ids),(ids,verts)
    F.append(ids[::-1] if flip else ids);T.append((tex,uv[::-1] if flip else uv))
def panel(a,b,c,d,tex,u0=0,u1=1,v0=0,v1=1,flip=False):
    face([a,b,c,d],tex,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)],flip)
def cap(loop,tex,flip=False,axes=(0,1)):
    v=np.array(loop)[:,axes]
    face(loop,tex,(v-v.min(0))/np.maximum(1e-6,np.ptp(v,axis=0)),flip)
def band(a,b,tex,t0=0,t1=1,reps=1,offset=0,flip=False):
    n=len(a)
    for i in range(n):
        j=(i+1)%n
        s=((i+offset)*reps/n+.000001)%1-.000001
        panel(a[i],a[j],b[j],b[i],tex,s,s+reps/n,t0,t1,flip)
def rect(w,h,r,z,x=0,y=0):
    return [(x+u,y+v,z) for u,v in [(-w+r,-h),(w-r,-h),(w,-h+r),(w,h-r),(w-r,h),(-w+r,h),(-w,h-r),(-w,-h+r)]]
def trim(a,b,front,side=None,edge=None,back=None,**kwargs):
    for i in range(8):
        j=(i+1)%8
        mat=(edge or 'rail') if i%2 else (side or front) if i%4 else (back or front) if i else front
        panel(a[i],a[j],b[j],b[i],mat,**kwargs)
def polar(n,k=0):
    return [(cos((i+k)*tau/n),sin((i+k)*tau/n)) for i in range(n)]
def lathe(x,y,n,rings,styles,bottom=None,top=None,k=.5):
    prev=None
    for j,(z,r) in enumerate(rings):
        a=[(x+r*c,y+r*s,z) for c,s in polar(n,k)]
        if j:
            m=styles[j-1]
            if isinstance(m,list):band(prev,a,*m)
            else:band(prev,a,m)
        elif bottom:cap(a,bottom,True)
        prev=a
    if top:cap(a,top)
    return a
def pipe(path,n,tex,ends=(False,False),axis=(0,1,0),k=0):
    # loft along a planar bent centreline, sharing the radial edge loops
    pts=np.array([p[:3] for p in path]); cs=polar(n,k);rings=[]
    for i,p in enumerate(pts):
        t=pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)]; t=t/np.linalg.norm(t)
        b=np.cross(t,axis);b/=np.linalg.norm(b);a=np.cross(b,t)
        rings.append([p+path[i][3]*(c*a+s*b) for c,s in cs])
        if i>0:
            mat=tex[i-1] if isinstance(tex,list) else tex
            if mat in ('vine','rope'):
                for l in range(n):
                    h=(l+1)%n
                    x0=(i-1)/(len(pts)-1);x1=i/(len(pts)-1)
                    if mat=='rope':x0=0;x1=1
                    v=lambda j:.49+.49*cos(tau*j/n+2.3)
                    face([rings[-2][l],rings[-2][h],rings[-1][h],rings[-1][l]],mat,[(x0,v(l)),(x0,v(h)),(x1,v(h)),(x1,v(l))])
            else:band(rings[-2],rings[-1],mat)
    uv=[(.5+c*.48,.5+s*.48) for c,s in cs]
    if ends[0]:face(rings[0],ends[0],uv,True)
    if ends[1]:face(rings[-1],ends[1],uv)
    return rings
def ntri():
    return sum(len(f)-2 for f in F)
br='brass';dark=('grain',.68,0,1,.38);shine=('brass',.04,.68,.26,.98)
def shelve(low=False):
    start('shelf-low' if low else 'shelf')
    w=1.6 if low else 2.1;h=1.89 if low else 4.324
    cols=5 if low else 6;rows=3 if low else 7
    u=w-.325
    # Continuous sweep. Pilasters stand proud of the slightly bowed field.
    def loop(ww,d,z,mid=False,profile=None):
        q=[-ww+.09]+[u*(2*i/cols-1) for i in range(cols+1)]+[ww-.09]
        a=[]
        for i,x in enumerate(q):
            y=-d
            if mid and i not in (0,len(q)-1): y+=.101+.029*cos(x/u*3)
            zz=z
            if profile=='toe':zz+=.045*(1-(x/ww)**2)
            if profile=='top':
                if low:zz-=.044*(abs(x)/ww)**1.6
                else: zz-=[.051,.061,.078,.041,0,.041,.078,.30,.324][i]
            a.append((x,y,zz))
        l=a[0][2];r=a[-1][2]
        a.extend([(ww,-d+.091,r),(ww,d-.091,r),(ww-.09,d,r),(-ww+.09,d,l),(-ww,d-.091,l),(-ww,-d+.091,l)])
        return a
    bot=loop(w-.04,.493,0)
    base=loop(w,.51,.115,profile='toe')
    startz=.216 if low else .312;stopz=h-(.21 if low else .448)
    A=loop(w-.065,.463,startz,True,'toe');B=loop(w-.066,.47,stopz,True)
    lip=loop(w,.52,stopz+.072)
    top=loop(w-.031,.49,h,False,'top')
    e=cols+2
    def rails(a,b,tex,lo,hi):
        for i in range(len(a)):
            j=(i+1)%len(a)
            f=tex;x0=0;x1=1
            if i<e:
                x0=.5+.5*a[i][0]/w;x1=.5+.5*a[j][0]/w
                if tex=='crest' and not low and i>=6:f='break';x0=[0,.76][i-6];x1=[.76,1][i-6]
            elif i==e+3: f='rail' if tex=='crest' else tex
            elif i in (e+1,e+5):x0=.026;x1=.195
            else: x0=.11;x1=.153
            if f=='crest' and i<e:
                stretch=lambda u:.5+(u-.5)*(1+(.37 if low else .19)*(1-(u-.5)**2*4))
                x0=stretch(x0);x1=stretch(x1)
            panel(a[i],a[j],b[j],b[i],f,x0,x1,lo,hi)
    rails(bot,base,'foot',0,.43);rails(base,A,'foot',.43,1)
    # The seven rows share the same six by five library, staggered and mirrored.
    grid=[]
    for j in range(rows+1):
        row=[]
        for i in range(cols+1):
            t=j/rows
            x,y,z=np.array(A[i+1])*(1-t)+np.array(B[i+1])*t
            row.append((x+.011*sin(t*pi)*sin(2*i),y+.035*sin(pi*t),z-.035*sin(pi*t)*cos(1.45*x)))
        grid.append(row)
    for j in range(rows):
        for i in range(cols):
            r,c=([(1,5-i),(3,i),(2,5-i)][j] if low else [(0,5-i),(3,(i+3)%6),(4,i),(2,i),(1,i),(0,i),(3,5-i)][j])
            a,b=grid[j][i:i+2];d,g=grid[j+1][i:i+2]
            u0,u1=(c+.021)/6,(c+.979)/6
            v0,v1=1-(r+.978)/5,1-(r+.022)/5
            if (not low or (r,c)!=(1,4)) and (r,c) in [(1,0),(1,4),(2,2),(3,4),(4,1),(0,2)]:
                # Inside a sparse cubby, return the rim into its shadow
                walls=[a,b,g,d]
                uv=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
                C=np.mean(walls,0);Cuv=np.mean(uv,0)
                inner=[C+(p-C)*.816+[0,.102,0] for p in walls]
                suv=[Cuv+(p-Cuv)*.774 for p in uv]
                for k in range(4):
                    l=(k+1)%4
                    face([walls[k],walls[l],inner[l],inner[k]],'slots',[uv[k],uv[l],suv[l],suv[k]])
                face(inner,'slots',suv)
            else:panel(a,b,g,d,'slots',u0,u1,v0,v1)
    # Share every boundary vertex with the turned posts
    for i,k in [(0,0),(e-1,cols)]:
        col=[r[k] for r in grid]
        p=[A[0]]+col+[B[0]] if i==0 else [A[e]]+col+[B[e]]
        face(p,'post',[(0,0)]+[(.845+3*(y-col[0][1]),j/rows) for j,(x,y,z) in enumerate(col)]+[(0,1)],i!=0)
    for i in range(e,len(A)):
        j=(i+1)%len(A)
        mat='back' if i==e+3 else 'side' if i in (e+1,e+5) else 'post'
        panel(A[i],A[j],B[j],B[i],mat)
    rails(B,lip,'rail',.013,.48)
    rails(lip,top,'crest',.19,1)
    # Back of crown follows the bow as well.
    end=len(top)-3
    rear=[top[end]]+[(x,.49,z) for x,y,z in top[1:e]]+[top[end-1]]
    # replace the single back face by its gently arched version
    k=len(F)-4
    assert F[k][0]==seen[tuple(round(f,6) for f in lip[end-1])]
    F.pop(k);T.pop(k)
    face([lip[end-1],lip[end]]+rear,'rail',[(0,0),(1,0)]+[(.5-x/(2*w),(z-lip[0][2]+.03)/(h-lip[0][2]+.03)) for x,y,z in rear])
    for i in range(e):
        panel(top[i],top[i+1],rear[i+1],rear[i],'grain',.5+top[i][0]/(2*w),.5+top[i+1][0]/(2*w))
    for group in [[top[e]]+top[e+1:e+4],top[-3:]+[top[0]]]:
        cap(group,'grain')
    cap(bot,'grain',True)
    if not low:
        # Jagged split through the thickness of the last section of the cornice
        for a,b,L in [(top,rear,False),(rear,top,True)]:
            extra=[(1.316,a[6][1],4.263),(1.38,a[6][1],4.119),(1.49,a[6][1],4.153),(1.57,a[6][1],4.021),(1.652,a[6][1],4.061)]
            a[7:7]=extra
        def remove(p,q):
            for i in reversed(range(len(F))):
                if all(seen[tuple(round(t,6) for t in pt)] in F[i] for pt in (p,q)):
                    F.pop(i);T.pop(i)
        remove(top[6],top[12]);remove(rear[6],rear[12])
        frontbreak=top[6:13]
        face([lip[6],lip[7]]+frontbreak[::-1],'break',[(0,0),(.79,0)]+[(.79*(x-u*2/3)/(u/3),(z-lip[0][2])/.328) for x,y,z in frontbreak[::-1]])
        face([lip[end-1],lip[end]]+rear,'rail',[(0,0),(1,0)]+[(.5-x/(2*w),(z-lip[0][2]+.03)/(h-lip[0][2]+.03)) for x,y,z in rear])
        x0=.18
        for i in range(6,12):
            x1=x0+dist(top[i],top[i+1])*.42
            panel(top[i],top[i+1],rear[i+1],rear[i],'grain',x0,x1)
            x0=x1
    print('cabinet',ntri())
def distantShelf():
    start('shelf-far')
    outline=[(-2.05,0),(2.05,0),(2.05,4.0),(1.58,4.04),(1.27,4.258),(0,4.324),(-1.22,4.246),(-2.05,4.273)]
    f=[(x,-.48,z) for x,z in outline];b=[(x,.52,z) for x,z in outline]
    face(f,'dfront',[(.5+x/4.2,z/4.324) for x,z in outline])
    face(b,'dback',[(.5-x/4.2,z/4.324) for x,z in outline],True)
    for i in range(len(f)):
        j=(i+1)%len(f)
        if i==1:panel(f[i],b[i],b[j],f[j],'dside')
        elif j==0:panel(b[j],f[j],f[i],b[i],'dside',1,0)
        else:face([f[j],f[i],b[i],b[j]],'dtop',[(1,.5+f[j][0]/4.2),(1,.5+f[i][0]/4.2),(0,.5+f[i][0]/4.2),(0,.5+f[j][0]/4.2)])
def lastLetter():
    start('letter')
    # punched ring in the envelope flows into the pool of wax
    pts=[(-.33,-.192),(-.31,-.216),(.0,-.22),(.31,-.215),(.33,-.19),(.327,.19),(.305,.217),(0,.22),(-.308,.216),(-.33,.193)]
    n=len(pts)
    front=[(x,-.024,z) for x,z in pts]
    back=[(x,.023,z) for x,z in pts]
    uv=lambda a:[(.5+x/.66,.5+z/.44) for x,y,z in a]
    face(back,'address',[(1-u,v) for u,v in uv(back)],True)
    band(back,front,('edges',0,.38,1,.75),reps=2)
    ring=[];seal=[];stampUV=[]
    for i,(c,s) in enumerate(polar(n,-4.5)):
        r=.096+.003*sin(i*4)
        ring.append((r*c,-.024,-.052+r*s))
        seal.append((.95*r*c,-.075+.004*cos(i*3),-.052+.95*r*s))
        stampUV.append((.5+c*.473,.5+s*.473))
    uf=uv(front);ur=uv(ring)
    for i in range(n):
        j=(i+1)%n
        face([front[i],front[j],ring[j],ring[i]],'flap',[uf[i],uf[j],ur[j],ur[i]])
        inn=lambda k:tuple(.5+(a-.5)*.94 for a in stampUV[k])
        face([ring[i],ring[j],seal[j],seal[i]],'wax',[stampUV[i],stampUV[j],inn(j),inn(i)])
    face(seal,'wax',[inn(i) for i in range(n)])
    for side in (-1,1):
        path=[(.29,.043,-.194,.020),(.382,.043,-.095,.020),(.395,-.02,.017,.026),(.365,-.002,.113,.024),(.354,.004,.225,.028),(.287,.006,.266,.024),(.194,-.016,.25,.021),(.108,-.04,.288,.02)]
        path=[(side*x,y,z+(side==1)*.014*sin(i*1.3),r) for i,(x,y,z,r) in enumerate(path)]
        offset=len(F)
        loops=pipe(path[:-1],5,'vine',('vine',False))
        for i in range(5):
            face([loops[-1][i],loops[-1][(i+1)%5],path[-1][:3]],'vine',[(.8,0),(.8,1),(1,.53)])
        # Replace sections along the outside curve by thorns using their actual boundary.
        for section in [4,2]:
            tri=list(range(offset+5*section,offset+5*section+5))
            k=max(tri,key=lambda i:side*sum(P[v][0] for v in F[i]))
            loop=[P[i] for i in F.pop(k)]
            T.pop(k)
            x,y,z=np.mean(loop,axis=0)
            end=(x+side*.036,y-.012,z+(.059 if section==2 else .037))
            uv=[(.64,.2),(.73,.25),(.77,.71),(.64,.68)]
            for j in range(4):
                l=(j+1)%4
                face([loop[j],loop[l],end],'vine',[uv[j],uv[l],(.612,.99)])
    # Small unfurling rose
    def rosette(n,cy,r):
        return [(.332+c*r,cy-.012*s,.207+r*s) for c,s in polar(n,.15)]
    small=[(.348+c*.026,-.027-.001*t,.212+t*.026) for c,t in polar(7,.15)]
    face(small,('rose',.23,.22,.77,.78),[(.5+c*.43,.5+t*.43) for c,t in polar(7,.15)],True)
    a=rosette(7,-.048,.081);b=rosette(7,-.069,.058)
    band(small,a,('rose',.24,.53,.72,.73)); 
    for i,(c,v) in enumerate(polar(7,.15)):
        j=(i+1)%7
        def petal(i,r):
            u,v=polar(7,.15)[i]
            return (.5+u*r,.5+v*r)
        face([a[i],a[j],b[j],b[i]],'rose',[petal(i,.464),petal(j,.464),petal(j,.314),petal(i,.314)])
    face(b,'rose',[(.5+c*.314,.5+s*.314) for c,s in polar(7,.15)])
    print('letter',ntri())
def letter(x,y,z,w,h,ang=0,depth=.043,tex='letter',slope=(0,0),bottom=False,corner=False,wall='edges',curl=False):
    def loop(t):
        k=min(w,h)*.095
        pts=rect(w/2,h/2,k,0) if corner else [(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)]
        out=[]
        for u,v,_ in pts:
            i=u*cos(ang)-v*sin(ang);j=u*sin(ang)+v*cos(ang)
            out.append((x+i,y+j,z+i*slope[0]+j*slope[1]+t))
        return out
    b=loop(0);a=loop(depth)
    def cover(loop,ma,rev=False):
        k=min(w,h)*.095
        face(loop,ma,[(u+.5,v+.5) for u,v,_ in rect(.5,.5,.08,0)] if corner else None,rev)
    if bottom:cover(b,'address' if tex=='letter' else 'letter',True)
    if curl:
        a[3]=b[3]
        panel(b[0],b[1],a[1],a[0],wall)
        panel(b[1],b[2],a[2],a[1],wall)
        face([b[2],b[3],a[2]],wall,[(0,0),(1,0),(0,1)])
        face([b[3],b[0],a[0]],wall,[(0,0),(1,0),(1,1)])
        cover(a,tex)
        return
    for i in range(len(a)):
        j=(i+1)%len(a)
        panel(b[i],b[j],a[j],a[i],wall if (not corner or i%2==0) else ('edges',.1,0,.2,1))
    cover(a,tex)
def loose():
    start('loose')
    for i,(x,y,ang) in enumerate([(0,0,0),(.506,-.388,0),(.934,.251,0),(-.498,-.044,1.047),(-.132,.747,-1.047),(.245,.276,-1.047),(-.465,-.731,-1.047)]):
        letter(x,y,.004,.34 if i==5 else .377,.21 if i==5 else .252,ang+.023*sin(i),curl=i not in (0,2),depth=.041 if i!=2 else .074,tex=['letter','letter','letter','address','pack','address','letter'][i])
    print('loose',ntri())
def lamp():
    start('lamp')
    # Scalloped verdigris glass, rolled brass skirt, stem and ceiling socket in a single surface
    rings=[(-2.379,.128),(-2.321,.223),(-2.177,.463),(-2.112,.611),(-2.05,.611),(-1.789,.541),(-1.608,.407),(-1.508,.256),(-1.455,.257),(-1.374,.126),(-1.30,.032),(-.11,.032),(0,.113)]
    glass=['glass',0,.37]; g2=['glass',.37,.73];g3=['glass',.73,1]
    styles=[br,('glass',.032,.18,.841,.46),'brass','brass',glass,g2,g3,'brass','hide','brass',('brass',.1,.13,.78,.9),'brass']
    n=9
    for j,(z,r) in enumerate(rings):
        a=[(r*c,r*s,z+(.026*sin(i*2.95) if j in (3,4) else 0)) for i,(c,s) in enumerate(polar(n,.25))]
        if j:
            mat=styles[j-1]
            if type(mat)==list:band(prev,a,*mat)
            else:band(prev,a,mat)
        else:cap(a,'wheel',True)
        prev=a
    cap(a,dark)
    P[:]=[(x,y*1.044,z) for x,y,z in P]
    print('lamp',ntri())
def chute():
    start('chute')
    # The inside lip, elbow and flared bell are cross-sections of the same bent tube.
    rings=[(.203,-.957,1.498,.308,58),(.205,-1.314,1.245,.44,61),(.205,-1.388,1.208,.544,61),(.21,-1.246,1.284,.555,61),(.169,-.785,1.603,.395,47),(.083,-.232,2.20,.423,21),(0,0,3.39,.416,0),(0,0,3.57,.475,0),(0,0,4.83,.428,0),(0,0,4.98,.48,0),(0,0,5.33,.414,0),(0,0,5.767,.581,0),(0,0,6.083,.934,0),(0,0,6.237,.94,0),(0,0,6.206,.807,0)]
    n=8
    mats=[('grain',.29,.005,.994,.75),br,'brass','brass',('brass',0,.1,1,.89),'brass','hide','brass','hide',br,('brass',0,.04,1,.44),('brass',0,.44,1,.92),br,shine]
    for j,(x,y,z,r,t) in enumerate(rings):
        a=[(x+r*c,y+r*s*cos(radians(t)),z-r*s*sin(radians(t))) for c,s in polar(n)]
        if j:band(prev,a,mats[j-1],reps=2 if j>=11 else 1,offset=0 if j>=11 else 0)
        else:face(a,('slots',.353,.422,.484,.569),[(.5+.456*c,.5+.456*s) for c,s in polar(n)],True)
        if j==7:
            F.pop(-5);T.pop(-5)
            F.pop(-7);T.pop(-7)
            connections=[]
            for i in [0,3]:
                # pentagonal socket cut directly into each sloped collar panel
                angle=tau*(i+.5)/8
                X=np.array((cos(angle),sin(angle),0));Y=np.array((-sin(angle),cos(angle),0));Z=np.array((0,0,1))
                def pos(u,z):return X*((.416+.059*(z-3.39)/.18)*cos(pi/8))+Y*u+Z*z
                hole=[pos(.072*c,3.482-.068*v) for c,v in polar(5)]
                connections.append((X,Y,Z,hole))
                q=[prev[i],prev[i+1],a[i+1],a[i]]
                # Work in the tangent/vertical plane for constrained triangulation
                def local(p):return (np.dot(p,Y),p[2],0.)
                from mathutils.geometry import delaunay_2d_cdt
                from mathutils import Vector
                pp=q+hole
                _,_,fs,ori,_,ids=delaunay_2d_cdt([Vector(local(p)[:2]) for p in pp],[],[list(range(4)),list(range(8,3,-1))],1,1e-7)
                for tri,ls in zip(fs,ids):
                    if tuple(ls)==(0,):
                        ps=[pp[ori[k][0]] for k in tri]
                        face(ps,'hide',[(.5+np.dot(p,Y)/.38,(p[2]-3.39)/.18) for p in ps])
        prev=a
    center=(0,0,5.623)
    for i,(c,s) in enumerate(polar(n)):
        d,g=polar(n)[(i+1)%n]
        face([a[i],a[(i+1)%n],center],('grain',.08,.01,.99,.99),[(.5+.49*c,.5+.49*s),(.5+.49*d,.5+.49*g),(.5,.5)])
    # curved feet, backs disappear below the floor
    for X,Y,Z,hole in connections:
        lo=[X*.605+Y*(.096*c)-X*(.096*v)+Z*(-.207) for c,v in polar(5)]
        mid=[X*.565+Y*(.079*c)-X*(.079*v)+Z*1.97 for c,v in polar(5)]
        band(lo,mid,'post');band(mid,hole,'beam')
    # a frozen stream of tumbling letters
    for i,(x,y,z,rx,ry,rz) in enumerate([(.20,-1.59,.946,27,-10,0),(.309,-1.67,.67,44,33,-15),(.109,-1.75,.39,25,25,65),(.166,-1.851,.111,59,-3,-60)]):
        from mathutils import Euler
        R=np.array(Euler(tuple(map(radians,(rx,ry,rz)))).to_matrix())
        a,b=[[(x,y,z)+R@np.array([u,v,w]) for u,v in [(-.206,-.132),(.206,-.132),(.206,.132),(-.206,.132)]] for w in [-.02,.02]]
        face(b,'letter' if i!=2 else 'address');face(a,'address' if i!=2 else 'letter',flip=True);band(a,b,'edges')
    print('chute',ntri())
def perforated(loop,holes,tex,flip=False,projection=None,extra=()):
    from mathutils.geometry import delaunay_2d_cdt
    from mathutils import Vector
    pts=[];indices=[]
    for a in [loop]+holes:
        indices.append(list(range(len(pts),len(pts)+len(a))))
        pts.extend(a)
    pts.extend(extra)
    verts,edges,faces,origin,_,ids=delaunay_2d_cdt([Vector(p[:2]) for p in pts],[],indices,1,1e-6)
    assert len(pts)==len(verts),(len(pts),len(verts))
    for t,li in zip(faces,ids):
        if len(li)==1 and li[0]==0:
            a=[pts[origin[i][0]] for i in t]
            face(a,tex,[projection(p) if projection else (.5+p[0]/3.2,.5+p[1]/3.2) for p in a],flip)
def desk():
    start('desk')
    rings=[rect(1.407,.56,.086,.713),rect(1.427,.59,.084,.827),rect(1.50,.65,.115,.898),rect(1.471,.631,.112,.988)]
    # Shaped apron
    a,b,c,d=rings
    for i in range(8):
        j=(i+1)%8
        panel(a[i],a[j],b[j],b[i],('rail' if i!=0 else 'foot'))
    trim(b,c,'rail','rail','rail');trim(c,d,'rail','rail','rail')
    table=d
    holes=[]
    for side in [-1,1]:
        def cheek(x,y,r,z):return rect(x,y,r,z,1.28*side)
        base=cheek(.16,.563,.071,-.03);leg=cheek(.116,.482,.068,.119)
        top=cheek(.118,.53,.063,.713)
        trim(base,leg,'foot','foot')
        trim(leg,top,'post','side','post')
        holes.append(top)
    perforated(a,holes,'grain',True,lambda p:(.5+p[0]/2.87,.5+p[1]/1.14))
    print('desk so far',ntri())
    # Stool, padded hide with a stitched pad
    a,b,c=[rect(w,h,r,z,.1,-1) for w,h,r,z in [(.286,.266,.09,.421),(.298,.273,.097,.477),(.266,.25,.096,.522)]]
    trim(a,c,'hide','hide','wine')
    cap(c,('hide',.354,.032,.457,.965))
    feet=[]
    for x in [-.103,.303]:
        for y in [-1.168,-.832]:
            leg=[(x+.046*u,y+.046*v,.421) for u,v in polar(5)]
            bottom=[(.1+(x-.1)*1.276+.046*u,-1+(y+1)*1.27+.046*v,-.027) for u,v in polar(5)]
            band(bottom,leg,'post')
            feet.append(leg)
    perforated(a,feet,dark,True,lambda p:(.5+(p[0]-.1)*1.6,.5+(p[1]+1)*1.6))
    print('stool',ntri())
    # Desk lamp in the rear corner
    lathe(1.15,.3,7,[(.988,.146),(1.043,.135),(1.087,.043),(1.423,.056),(1.464,.306),(1.519,.292),(1.737,.177),(1.77,.095)],[br,br,'beam','brass','brass','glass',br],top='wheel')
    # Walnut stamp and blue-black ink
    lathe(.90,-.302,5,[(.988,.094),(1.052,.089),(1.109,.04),(1.201,.081),(1.253,.056)],[br,'rail','wine','wine'],top='stud')
    lathe(.62,-.255,6,[(.988,.097),(1.066,.104),(1.093,.057),(1.133,.059)],['ink','ink',br],top=('ink',.3,0,.7,1))
    print('tools',ntri())
    for i,x in enumerate([-.95,-.33,.29]):
        letter(x,.3,.988,.49,.362,[-.23,.153,-.215][i],[.086,.125,.169][i],['letter','pack','letter'][i],corner=False)
    letter(.10,-.30,.988,.463,.32,.067,.041,'address')
    items=[[(x+r*c,y+r*s,.988) for c,s in polar(n,.5)] for x,y,r,n in [(1.15,.30,.146,7),(.9,-.302,.094,5),(.62,-.255,.097,6)]]
    for x,y,w,h,t in [(-.95,.3,.49,.362,-.23),(-.33,.3,.49,.362,.153),(.29,.3,.49,.362,-.215),(.1,-.30,.463,.32,.067)]:
        items.append([(x+u*cos(t)-v*sin(t),y+u*sin(t)+v*cos(t),.988) for u,v in [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]])
    perforated(table,items,'desk',projection=lambda p:(.5+p[0]/3,.5+p[1]/1.3))
    print('desk',ntri())
def trolley():
    start('trolley')
    # cart base folds up into a gathered mail sack, then over its rolled rim
    a,b,c,d,e,g,h=[rect(w,v,r,z) for w,v,r,z in [(.477,.742,.07,.344918),(.48,.76,.08,.406),(.417,.677,.12,.466),(.482,.733,.145,.72),(.446,.708,.086,.89),(.48,.749,.094,.974),(.392,.663,.087,.943)]]
    underside=a;trim(a,b,'rail');trim(b,c,'foot')
    def fabric(a,b,lo,hi):
        trim(a,b,'bag','bag','post',v0=lo,v1=hi)
    fabric(c,d,0,.53);fabric(d,e,.53,1)
    trim(e,g,'brass','brass','brass');trim(g,h,'hide','hide','wine')
    F.pop(-4);T.pop(-4)
    sockets=[]
    for s in [-1,1]:
        sockets.append([(.284*s+u*.034,.705+v*.036,.943+.031*(.042+v*.036)/.086) for u,v in polar(6)])
    perforated([g[4],g[5],h[5],h[4]],sockets,'hide',projection=lambda p:(.5-p[0]/.78,(p[1]-.663)/.086))
    top=rect(.303,.445,.085,1.015)
    uv=lambda p:(.5+p[0]*.485,.5+p[1]*.473)
    for i in range(8):
        j=(i+1)%8
        pp=[h[i],h[j],top[j],top[i]]
        face(pp,'hill',[uv(p) for p in pp])
    # Folded letters on the crest
    pieces=[]
    for x,y,theta in [(-.063,-.219,.34),(.055,.165,-.43)]:
        q=[(x+i*cos(theta)-j*sin(theta),y+i*sin(theta)+j*cos(theta),1.015) for i,j in [(-.165,-.104),(.165,-.104),(.165,.104),(-.165,.104)]]
        a=[(i,j,z+.067+.102*(i-x)) for i,j,z in q]
        band(q,a,'edges');face(a,'letter' if y<0 else 'address')
        pieces.append(q)
    perforated(top,pieces,'hill',projection=uv)
    hubs=[]
    for side in [-1,1]:
        for y in [-.55,.55]:
            def rim(x):return [(x,y+.185*c,.174+.185*s) for c,s in polar(8,.5)]
            p=rim(side*.377);q=rim(side*.466)
            band(p,q,dark,flip=side<0)
            F.pop(-7);T.pop(-7)
            hubs.append([p[1],p[2],q[2],q[1]][::side])
            uvw=[(.5+.5*c,.5+.5*s) for c,s in polar(8,.5)]
            face(p,'wheel',uvw,side>0);face(q,'wheel',uvw,side<0)
    perforated(underside,hubs,'grain',True,lambda p:(.5+p[0],.5+p[1]/1.5))
    print('trolley body',ntri())
    def elbow(s):
        return [((.367+.04*c)*s,.885+.035*v,1.169-.017*v+.016*c) for c,v in polar(6)]
    def grip(s):
        return [(.293*s,.935+.044*v,1.24+.044*c) for c,v in polar(6)]
    for i,s in enumerate([-1,1]):
        base=[(.284*s+u*.034*s,.705+v*.036,.943+.031*(.042+v*.036)/.086) for u,v in polar(6)]
        band(base,elbow(s),br,flip=s<0);band(elbow(s),grip(s),br,flip=s<0)
    # Rope grip runs along the X axis.
    a=grip(-1);b=grip(1)
    for i in range(6):
        j=(i+1)%6
        v=lambda k:.5+.48*cos(k*tau/6+1.21)
        face([a[i],a[j],b[j],b[i]],'rope',[(0,v(i)),(0,v(j)),(1,v(j)),(1,v(i))],True)

    print('trolley',ntri())
def heaps():
    import random,json
    for big in [False,True]:
        start('heap-b' if big else 'heap-a')
        rng=random.Random(332+big)
        R,S,H,D,N=(2.53,2.472,1.276,.276,26) if big else (1.29,1.058,.512,.198,18)
        def level(x,y):
            u=x/R;v=y/S
            r=hypot(u,v)
            return H-(H+D)*r**1.78+.024*sin(x*7+2*y)*cos(y*9)
        def coord(p):
            x,y,z=p;u=x/R;v=y/S
            return (min(.999,max(.001,.5+(.464+.034*(u*u+v*v))*u)),min(.999,max(.001,.5+(.464+.034*(u*u+v*v))*v))) if big else (.51-.368*v,.47+.368*u)
        bound=[]
        for i,(u,v) in enumerate(polar(N)):
            r=rng.uniform(.965,1.)
            if i==N//2 and big:r=1.061
            if i==0:r=.968 if big else 1.006
            if abs(v)>.98:r=1.004
            bound.append((R*r*u,S*r*v,-D+rng.uniform(0,.07)))
        bound[0]=(*bound[0][:2],-D)
        # Constrained triangulation keeps every letter rooted into the same dune.
        def overlap(a,b,margin):
            a=np.array(a);b=np.array(b)
            for p in (a,b):
                for vec in (p[1]-p[0],p[2]-p[1]):
                    vec=vec/np.linalg.norm(vec)
                    if max(a@vec)+margin<min(b@vec) or max(b@vec)+margin<min(a@vec):return False
            return True
        holes=[];stamps=[];extra=[]
        for i in range(23 if big else 10):
            for tries in range(500):
                t=rng.uniform(-pi,pi)
                r=sqrt(rng.random())*.852 if i else .012
                x,y=R*cos(t)*r,S*sin(t)*r
                angle=rng.uniform(-pi,pi) if i else -.28
                w=(.79 if i==0 else rng.uniform(.485,.85)) if big else (.426 if i==0 else rng.uniform(.291,.445))
                h=w*rng.uniform(.55,.738)
                pts=[(x+u*cos(angle)-v*sin(angle),y+u*sin(angle)+v*cos(angle)) for u,v in [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]]
                if any(hypot(u/R,v/S)>.936 for u,v in pts):continue
                if not any(overlap(pts,a,.064 if big else .04) for a in stamps):break
            else:raise RuntimeError(('no site',i))
            stamps.append(pts)
            a=[(u,v,level(u,v)) for u,v in pts];holes.append(a)
            tex=['letter','pack','address','letter','letter','pack','letter','address'][i%8]
            tall=tex=='pack'
            depth=(.19 if tall else rng.uniform(.062,.128)) if big else (.092 if tall else rng.uniform(.045,.075))
            if i==0:depth=H+(.143 if big else .086)-max(p[2] for p in a)
            b=[(u,v,z+depth+rng.uniform(-.007,.006)) for u,v,z in a]
            for j in range(4):
                k=(j+1)%4
                panel(a[j],a[k],b[k],b[j],'edges' if not tall else ('tie',.02,.02,.98,.426))
            face(b,tex)
        for trial in range(500):
            t=rng.uniform(0,tau);r=sqrt(rng.random())*.93
            x=R*r*cos(t);y=S*r*sin(t)
            if any(overlap([(x,y),(x+.002,y),(x+.002,y+.002),(x,y+.002)],a,.11 if big else .075) for a in stamps):continue
            if any(hypot(x-u,y-v)<.27 for u,v,z in extra):continue
            extra.append((x,y,level(x,y)))
            if len(extra)>=(12 if big else 11):break
        first=len(F)
        perforated(bound,holes,'hill',projection=coord,extra=extra)
        if big:
            # Ease local stretch on steep flanks while preserving continuous UVs.
            q=np.array([coord(p) for p in P])
            ix=np.array(F[first:])
            a=np.array(P)[ix]
            area=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)
            threshold=area*(71/428.8)**2
            for _ in range(160):
                v=q[ix];edges=v[:,1:]-v[:,:1]
                want=threshold-np.linalg.det(edges)
                if max(want)<1e-8:break
                dif=np.roll(v,-1,axis=1)-np.roll(v,1,axis=1)
                g=dif[:,:,::-1]*[1,-1]
                weight=1+14*(.49<abs(v-.5))
                f=want.clip(min=0)/np.sum(g*g/weight,axis=(1,2))
                np.add.at(q,ix, .48*f[:,None,None]*g/weight)
                np.clip(q,0,1,out=q)
            T[first:]=[('hill',q[p]) for p in ix]
            json.dump([[list(q[seen[tuple(round(float(v),6) for v in p)]]) for p in a] for a in holes],open('tmp/shadows.json','w'))
        print('heap',big,ntri())
    start('heap-b-far')
    n=8
    a=[(u*(2.58-.104*u),2.467*v,-.276) for u,v in polar(n)]
    b=[(u*1.904,1.906*v,.542+.04*cos(3*tau*i/n)) for i,(u,v) in enumerate(polar(n))]
    c=[(.735*u,.736*v,1.242+.047*sin(i*3)) for i,(u,v) in enumerate(polar(5))]
    def tex(p):return (max(.002,.52+p[0]*.19),.5+p[1]*.193)
    def patch(poly):
        face(poly,'dheap',[tex(p) for p in poly])
    for i in range(n):
        j=(i+1)%n
        patch([a[i],a[j],b[j],b[i]])
    i=j=0
    while i<8 or j<5:
        if (i+1)/8<(j+1)/5:
            patch([b[i%8],b[(i+1)%8],c[j%5]])
            i+=1
        else:
            patch([b[i%8],c[(j+1)%5],c[j%5]])
            j+=1
    for i in range(5):patch([c[i],c[(i+1)%5],(.015,0,1.419)])
    cap(a,'dheap',True)
    print('heap far',ntri())
