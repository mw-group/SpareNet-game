"""Lofting and joinery. All coordinates in Blender metres."""
import bpy,bmesh
from mathutils import Vector, Matrix, geometry
from math import *
import random, numpy as np
import paint
V=Vector
def start():
    global verts,faces,tex,lit
    verts={}; faces=[];tex=[];lit=[]
def count():
    return sum(len(f)-2 for f in faces)
def pt(p):
    return tuple(round(k,6) for k in p)
def face(v,t,st=None,glow=False):
    if st==None:st=[(0,0),(1,0),(1,1),(0,1)][:len(v)]
    ix=tuple(verts.setdefault(pt(p),len(verts)) for p in v)
    if len(set(ix))<len(ix):raise ValueError((v,t))
    faces.append(ix)
    tex.append([paint.uv(t,*s) for s in st])
    lit.append(glow)
def quad(a,b,c,d,t,u=0,U=1,v=0,w=1,flip=False):
    st=[(u,v),(U,v),(U,w),(u,w)]
    face([a,b,c,d],t,[s[::-1] for s in st] if flip else st)
def chain(A,B,nm,v=0,w=1,us=None,closed=True,flip=False):
    n=len(A) if closed else len(A)-1
    if us is None:us=np.linspace(0,1,n+1)
    for i in range(n):
        j=(i+1)%len(A)
        quad(A[i],A[j],B[j],B[i],nm,us[i],us[i+1],v,w,flip)
def patch(contour,t,func=None,holes=(),rev=False,glow=False):
    # Triangulation in projected space keeps cutouts in the surface, including collinear points.
    rings=[contour]+list(holes)
    ps=[v for ring in rings for v in ring]
    if func is None:
        x,y,z=np.array(ps).min(0);X,Y,Z=np.array(ps).max(0)
        func=lambda p:((p[0]-x)/(X-x),(p[1]-y)/(Y-y))
    st=[func(p) for p in ps]
    rings2=[[Vector((p[0],p[1],0)) for p in ring] for ring in rings]
    if holes:
        vv=[Vector((p[0],p[1])) for p in ps]
        edges=[];i=0
        for ring in rings:
            edges.extend((i+j,i+(j+1)%len(ring)) for j in range(len(ring)))
            i+=len(ring)
        v,e,tr,orig,_,_=geometry.delaunay_2d_cdt(vv,edges,[],1,.0000005)
        if len(v)!=len(ps):print("Crossed holes",t,len(v),len(ps),[tuple(v[i]) for i,f in enumerate(orig) if len(f)!=1])
        def inside(a,b,r):
            return sum((p[1]>b)!=(q[1]>b) and a<p[0]+(b-p[1])*(q[0]-p[0])/(q[1]-p[1]) for p,q in zip(r,r[1:]+r[:1]))%2
        triangles=[tuple(orig[i][0] for i in tri) for tri in tr if not any(inside(*((v[tri[0]]+v[tri[1]]+v[tri[2]])/3),hole) for hole in holes)]
    else:triangles=geometry.tessellate_polygon(rings2)
    for tri in triangles:
        i,j,k=tri
        sign=(ps[j][0]-ps[i][0])*(ps[k][1]-ps[i][1])-(ps[k][0]-ps[i][0])*(ps[j][1]-ps[i][1])
        if abs(sign)<1e-10:continue
        if (sign<0)!=rev:tri=tri[::-1]
        face([ps[i] for i in tri],t,[st[i] for i in tri],glow)
def circle(x,y,z,r,n,off=0):
    return [(x+r*sin(i*tau/n+off),y-r*cos(i*tau/n+off),z) for i in range(n)]
def radial(C,t='log',rev=False,f=.48):
    x,y,z=np.mean(C,axis=0)
    r=max(hypot(p[0]-x,p[1]-y) for p in C)
    patch(C,t,lambda p:(.5+f*(p[0]-x)/r,.5+f*(p[1]-y)/r),rev=rev)
def lathe(x,y,n,profile,nm,top=None,bottom=None,off=0,um=(0,1)):
    # (height, radius, ordinate in trim, [dy, dx])
    loops=[circle(x+(p[4] if len(p)>4 else 0),y+(p[3] if len(p)>3 else 0),p[0],p[1],n,off) for p in profile]
    for j,(a,b) in enumerate(zip(loops,loops[1:])):
        chain(a,b,nm,profile[j][2],profile[j+1][2],np.linspace(*um,n+1))
    if bottom:radial(loops[0],bottom,True)
    if top:radial(loops[-1],top)
    return loops[0],loops[-1]
def rr(x,y,z,w,h,c,div=1):
    # chamfered rectangle CCW, starting at left end of forward edge
    a=w/2;b=h/2
    return [(x+u,y+v,z) for u,v in [(-a+c,-b),(a-c,-b)]+[(a,-b+c+(h-2*c)*i/div) for i in range(div+1)]+[(a-c,b),(-a+c,b)]+[(-a,b-c-(h-2*c)*i/div) for i in range(div+1)]]
def sep(index):
    return [t for t in range(len(faces)) if lit[t]==index]
def create(mats):
    objects=[]
    mesh=bpy.data.meshes.new('joined')
    mesh.from_pydata(list(verts),[],faces)
    mesh.update()
    ul=mesh.uv_layers.new(name='UVMap')
    for f,st,li in zip(mesh.polygons,tex,lit):
        f.material_index=int(li)
        for i,q in zip(f.loop_indices,st):ul.data[i].uv=q
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    # normals for the clipped parts are solved with the rest of the skin before material separation
    bm.normal_update()
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY')
    flat=[f for f in bm.faces if f.calc_area()<.00000002]
    assert not flat
    bad=[e for e in bm.edges if not e.is_manifold]
    print('boundary',len(bad),[[tuple(round(c,3) for c in v.co) for v in e.verts] for e in bad[:4]])
    assert not bad
    for f in bm.faces:f.smooth=True
    for e in bm.edges:e.smooth=e.calc_face_angle()<radians(52)
    for i,name in enumerate(['hard','hard-light']):
        if not sep(i):continue
        b=bm.copy()
        bmesh.ops.delete(b,geom=[f for f in b.faces if f.material_index!=i],context='FACES')
        for f in b.faces:f.material_index=0
        me=bpy.data.meshes.new(name);b.to_mesh(me);me.update();b.free()
        me.materials.append(mats[i])
        ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob)
        ob.select_set(True)
        objects.append(ob)
    bm.free()
    bpy.data.meshes.remove(mesh)
    return objects
def hull(kind):
    # half-breadth plans, width, longitudinal position, upward sheer
    w,L,Y,H,S,T={
      'liner':(2,5.457,5.262,1.85,.37,.205),
      'dinghy':(.58,1.26,1.248,.433,.075,.085),
      'market':(.85,1.86,1.824,.59,.106,.089)}[kind]
    half=[(0,-1,1),(.58,-.768,.45),(.901,-.438,.124),(1,.144,0),(.973,.624,.044),(.853,.906,.197),(.631,.989,.282),(0,1,.3)]
    if kind=='liner':half=[(0,-1,1),(.282,-.919,.647),(.55,-.788,.39),(.815,-.585,.128),(.957,-.37,.031),(1,-.059,0),(1,.426,0),(.97,.722,.041),(.884,.885,.105),(.683,.97,.145),(.4,.996,.176),(0,1,.18)]
    if kind=='market':half=[(0,-1,1),(.54,-.828,.575),(.857,-.549,.19),(.976,-.29,.03),(1,.152,0),(.967,.676,.122),(.823,.918,.21),(.56,.994,.28),(0,1,.291)]
    pp=[(a*w,b*(Y if b>0 else L),c*S) for a,b,c in half]
    ds=[0]
    for a,b in zip(pp,pp[1:]):ds.append(ds[-1]+hypot(a[0]-b[0],a[1]-b[1]))
    us=[d/ds[-1] for d in ds]
    ds=us+us[-2::-1]
    plan=pp+[(-a,b,c) for a,b,c in pp[-2:0:-1]]
    def course(s,q,h,l):return [(s*a,q*b,h*H+l*c) for a,b,c in plan]
    bottom=course(.625,.8,0,0)
    chin=course(.858,.92,.155,.39)
    flare=course(.969,.977,.546,.78)
    neck=course(.979,.988,.863,1)
    lip=course(1,1,.971,1)
    crown=course(.978,.992,1,1)
    inner=course((w-T)/w,1-T*1.42/L,.982,.94)
    sole=course(1-T*(1.09 if kind=="liner" else 1.58)/w,1-T*2.2/L,{'liner':.952,'dinghy':.481,'market':.88}[kind],0)
    patch(bottom,kind,lambda p:(.52+p[0]*.12/w,.042+p[1]*.032/L),rev=True)
    chain(bottom,chin,kind,0,.19,ds)
    if kind=='liner':
        chain(chin,flare,kind,.19,.64,ds)
        chain(flare,neck,kind,.64,1,ds)
    else:chain(chin,neck,kind,.19,1,ds)
    for a,b,v,q in [(neck,lip,0,.422),(lip,crown,.422,.565),(crown,inner,.565,.828)]:
        chain(a,b,'wale',v,q,ds)
    chain(inner,sole,'belly',.99,.007,ds)
    return sole
def tube(pts,radii,n,t,vs=None,limits=(0,1),rope=False,flat=1,up=(0,0,1),caps=False):
    pts=list(map(V,pts))
    if isinstance(radii,(int,float)):radii=[radii]*len(pts)
    if vs is None:vs=np.linspace(0,1,len(pts))
    rings=[]
    for i,p in enumerate(pts):
        d=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        a=d.cross(V(up)).normalized();b=a.cross(d)
        k=radii[i]
        if not isinstance(k,tuple):k=(k,k*flat)
        rings.append([p+k[0]*a*cos(j*tau/n)+k[1]*b*sin(j*tau/n) for j in range(n)])
    us=[limits[0]+(limits[1]-limits[0])*(.5+.5*sin(j*tau/n)) for j in range(n+1)] if rope else np.linspace(*limits,n+1)
    if n%4 and rope:us=[limits[0]+(limits[1]-limits[0])*(.5+.5*sin(j*tau/n+.15)) for j in range(n+1)]
    for i in range(len(rings)-1):chain(rings[i],rings[i+1],t,vs[i],vs[i+1],us,flip=True)
    if caps:
        for i,u in [(0,.02),(-1,.977)]:
            face(rings[i],t,[(u+.015*cos(j*tau/n),.5+.34*sin(j*tau/n)) for j in range(n)])
    return rings
def buoy():
    lathe(0,0,10,[(-.1,.024,0),(-.081,.046,.078),(-.046,.087,.181),(.008,.113,.31),(.054,.12,.412),(.099,.113,.53),(.145,.083,.624),(.168,.048,.67),(.183,.031,.724),(.277,.018,.918),(.3,.017,.99)],'boule',off=0)
    # close both ends in tiny samples taken from the corresponding paint
    for z,r,v in [(-.1,.024,.02),(.3,.017,.98)]:
        c=circle(0,0,z,r,10)
        patch(c,'boule',lambda p:(.31+.94*p[0],v+.44*p[1]),rev=z<0)
def rowboat():
    deck=hull('dinghy')
    patch(deck,'floor')
    for y,w in [(-.35,.512),(.5,.533)]:
        a=rr(0,y,.44545 if y<0 else .4371,2*w,.221,.025)
        c=rr(0,y,.502,2*w-.022,.206,.027)
        for j,(A,B,v,q) in enumerate([(a,c,.015,.31)]):
            for i in range(8):quad(A[i-1],A[i],B[i],B[i-1],'seat',0,1,v,q)
        patch(c,'seat',lambda p:(.5+p[0]/(2*w),.65+(p[1]-y)*3.13))
        patch(a,'beam',rev=True)
    for s in [-1,1]:
        p=V((.254*s,-.444,.530));delta=V((.674*s,1.111,.081))
        ts=[0,.57,.686,.945,1]
        tube([p+delta*t for t in ts],[.028,.025,(.056,.018),(.083,.017),(.057,.015)],4,'oar',ts,rope=True,caps=True)
def walls(A,B,t,v=0,w=1):
    for i in range(len(A)):
        a,b=(.127,.21) if t=='counter' and i%2==0 else (0,1)
        quad(A[i-1],A[i],B[i],B[i-1],t,a,b,v,w)
def flag(P,t,i=0):
    # small folded wedge of canvas with a sewn floral device
    du=.2
    a,b,c=P;d=V((0,.023,0))
    f=[V(p) for p in P];g=[p+d for p in f]
    for ring in [f,g]:
        face(ring,t,[(i*du+.006,.99),((i+1)*du-.006,.99),((i+.5)*du,.034)])
    for j in [0,2]:quad(f[j-1],f[j],g[j],g[j-1],t,i*du+.062,i*du+.138,.22,.42)
    return [f[0],f[1],g[1],g[0]]
def bibiboat():
    deck=hull('market')
    z=deck[0][2]
    A=rr(0,.596,z,1.074,1.097,.081)
    B=rr(0,.596,1.02,1.114,1.121,.102)
    C=rr(0,.596,1.096,1.048,1.067,.08)
    walls(A,B,'counter',0,.812);walls(B,C,'counter',.812,1);patch(C,'boxlid')
    cuts=[A]
    for i,(x,y,angle) in enumerate([(-.328,-.683,.17),(.276,-.767,-.065),(-.013,-1.205,.13)]):
        def crate(w,h,z):
            a=Matrix.Rotation(angle,3,'Z')
            return [V((x,y,z))+a@V(p) for p in [(-w,-h,0),(w,-h,0),(w,h,0),(-w,h,0)]]
        a=crate(.192,.17,z);b=crate(.222,.196,.872)
        cuts.append(a)
        walls(a,b,'crate')
        low,high=lathe(x,y,6,[(.872,.097,0),(.969,.15,.41),(1.046,.087,.934)],'apple',um=(.018,.455) if i==0 else (.55,.977))
        patch(high,'leaves',lambda p:((.25 if not i else .75)+2.52*(p[0]-x),.5+5.14*(p[1]-y)))
        patch(b,'straw',lambda p:(.5+((p[0]-x)*cos(angle)+(p[1]-y)*sin(angle))/.445,.5+((p[1]-y)*cos(angle)-(p[0]-x)*sin(angle))/.393),holes=[low[::-1]])
    supports=[]
    for x in [-.609,.609]:
        for y in [-.041,1.193]:
            a,b=lathe(x,y,4,[(z,.054,0),(1.497,.049,1)],'mast',off=pi/4)
            cuts.append(a);supports.append(b)
    patch(deck,'marketdeck',holes=[q[::-1] for q in cuts])
    # hem with scallops; the long runs share the same embroidered panel
    pp=[];rim=[];inside=[]
    for i,n in enumerate([3,2,3,2]):
        for j in range(2*n):
            t=j/(2*n)
            x,y=[(t-.5,-.5),(.5,t-.5),(.5-t,.5),(-.5,.5-t)][i]
            pp.append((x*1.56,.586+y*1.658,1.462-(.088 if j%2 else 0)))
            rim.append((x*1.505,.586+y*1.602,1.527+.022*(1-4*x*x)*(1 if abs(y)==.5 else 0)))
            inside.append((x*1.414,.586+y*1.508,1.497))
    def cloth(p):return (.5+p[0]/1.517,.5+(p[1]-.586)/1.617)
    for k in range(20):
        l=(k+1)%20;j=k%10
        face([pp[k],pp[l],rim[l],rim[k]],'frill',[(j*.1,.034 if j%2 else .302),((j+1)*.1,.302 if j%2 else .034),((j+1)*.1,1),(j*.1,1)])
        quad(inside[k],inside[l],pp[l],pp[k],'frill',j*.1,(j+1)*.1,.76,.21)
        q=[rim[k],rim[l],(0,.586,1.585)]
        face(q,'awning',[cloth(p) for p in q])
    for j in range(5):
        x=(j-2)*.284
        supports.append(flag([(x-.12,-.154,1.497),(x+.12,-.154,1.497),(x+.019,-.207,1.174-.036*cos(j*2.1))],'flags',j))
    patch(inside,'awning',cloth,[q[::-1] for q in supports],rev=True)
def wallpanel(a,b,c,d,style,glazed):
    if not glazed:quad(a,b,c,d,style);return
    def sample(u,v):return (V(a)*(1-u)+V(b)*u)*(1-v)+(V(d)*(1-u)+V(c)*u)*v
    u,m,v,n=(.33,.651,.184,.081) if style=='cab' else (.432,.561,.253,.048)
    loop=[(.5-u+n,m-v),(.5+u-n,m-v),(.5+u,m-v+.05),(.5+u,m+v-.05),(.5+u-n,m+v),(.5-u+n,m+v),(.5-u,m+v-.05),(.5-u,m-v+.05)]
    outer=[(0,0),(1,0),(1,1),(0,1)]
    normal=(V(b)-V(a)).cross(V(d)-V(a)).normalized()
    for j in range(4):
        i=j*2
        for st in [[outer[j],outer[(j+1)%4],loop[i+1],loop[i]],[outer[j],loop[i],loop[i-1]]]:
            face([sample(*p) for p in st],style,st)
    p=[sample(*q) for q in loop]
    st=[(.5+.93*(a-.5)/2/u,.5+.9*(b-m)/2/v) for a,b in loop]
    g=[sample(.5+.964*(a-.5),m+.958*(b-m))+normal*.035 for a,b in loop]
    if style=='cab':
        face(p,'glass',st,True)
        return
    for j in range(8):
        face([p[j-1],p[j],g[j],g[j-1]],'glass',[*[(.5+(.5-a)*-1.07,.5+(.5-b)*-1.1) for a,b in [st[j-1],st[j]]],st[j],st[j-1]],True)
    face(g,'glass',st,True)
def cabin(pilot,z):
    x,y,W,D,h,c,n=(0,-.6,2,1.6,4.945,.143,1) if pilot else (0,.8,2.958,5.4,3.449,.225,5)
    a=rr(x,y,z,W+.048,D+.038,c,n)
    b=rr(x,y,h,W-.039,D-.041,c,n)
    # window panels separated by the cabin corner stiles
    for i in range(len(a)):
        if i in [0,n+3]:
            t='pilot' if pilot else 'door';gl=pilot and i==0
        elif i in [1,n+2,n+4,2*n+5]:
            quad(a[i],a[(i+1)%len(a)],b[(i+1)%len(a)],b[i],'cab',.004,.074)
            continue
        else:t='pilot' if pilot else 'cab';gl=not pilot
        wallpanel(a[i],a[(i+1)%len(a)],b[(i+1)%len(a)],b[i],t,gl)
    dz=.192 if pilot else .311
    e=rr(x,y,h+.018,W+.34,D+.34,c+.098,n)
    f=rr(x,y,h+dz*.557,W+.434,D+.43,c+.188,n)
    r=rr(x,y,h+dz,W+.132,D+.134,c+.16,n)
    for i in range(len(a)):
        j=(i+1)%len(a)
        u,w=(0,1) if i in [0,n+3] or pilot else (.03,.53)
        if i in [1,n+2,n+4,2*n+5]:u,w=.42,.61
        for A,B,l,m in [(b,e,0,.266),(e,f,.266,.53),(f,r,.53,1)]:
            quad(A[i],A[j],B[j],B[i],'eave',u,w,l,m)
    return a,r
def lifering(s):
    rings=[];n=12
    for i in range(n):
        a=tau*i/n
        rings.append([(s*(1.755+.092*cos(b)), -1.965+(.302+.095*sin(b))*cos(a),2.598+(.302+.095*sin(b))*sin(a)) for b in [j*tau/4 for j in range(4)]])
    for i in range(n):chain(rings[i-1],rings[i],'lifering',(i%6)/6,(i%6+1)/6,us=[.525,.24,.005,.76,.525],flip=True)
def ferry():
    deck=hull('liner')
    h=deck[0][2]
    cabinbase,roof=cabin(False,h)
    bridge,cap=cabin(True,roof[0][2])
    a,b=lathe(0,2.021,10,[(3.76,.64,0),(5.192,.473,.827,.185),(5.216,.531,.857,.187),(5.44,.521,.971,.202),(5.47,.429,1,.202),(5.221,.407,.843,.202)],'stack')
    patch(b,'iron',lambda p:(.595+.21*p[0],.056+.074*(p[1]-2.221)))
    patch(roof,'roof',holes=[bridge,a])
    # short signal mast, cap and brass fog bell
    z=cap[0][2]
    a,collar=lathe(0,-.414,7,[(z,.142,0),(z+.126,.109,.08),(z+.139,.058,.124)],'mast')
    b=circle(0,-.414,6.435,.046,7)
    for i in range(7):
        if i==3:continue
        j=(i+1)%7
        quad(collar[i],collar[j],b[j],b[i],'mast',i/7,(i+1)/7,.124,.992)
    c,d=lathe(0,-.414,7,[(6.435,.046,0),(6.52,.1,.58),(6.6,.052,1)],'gold',top='gold')
    bell,_=lathe(.644,-.726,5,[(z,.106,0),(5.196,.166,.2),(5.226,.148,.28),(5.317,.105,.62),(5.452,.083,.94)],'gold',top='gold')
    patch(cap,'top',holes=[a,bell])
    # flag flutters towards stern
    # Flag is sewn into the aft face of the spar.
    corners=[collar[3],collar[4],b[4],b[3]]
    outline=[(0,0),(1,0),(1,1),(0,1)]
    st=[(.095,.492),(.905,.492),(.905,.971),(.095,.971)]
    hem=[V(collar[3]).lerp(V(collar[4]),u).lerp(V(b[3]).lerp(V(b[4]),u),v) for u,v in st]
    for i in range(4):
        face([corners[i-1],corners[i],hem[i],hem[i-1]],'mast',[(.61+.136*u,.124+.865*v) for u,v in [outline[i-1],outline[i],st[i],st[i-1]]])
    P=[hem[0],(.144,-.051,5.973),(.081,.31,6.041),(-.024,.745,6.137)]
    Q=[hem[3],(.144,-.051,6.451),(.081,.31,6.322),(-.024,.745,6.193)]
    R=[hem[1]]+[(x-.031,y,z) for x,y,z in P[1:]]
    S=[hem[2]]+[(x-.031,y,z) for x,y,z in Q[1:]]
    chain(P,Q,'flag',closed=False);chain(R,S,'flag',closed=False)
    chain(P,R,'red',closed=False);chain(Q,S,'red',closed=False)
    quad(P[3],Q[3],S[3],R[3],'red')
    for s in [-1,1]:lifering(s)
    cuts=[cabinbase]
    poles=[(0,-4.667,2.665),(1.052,-3.492,2.476),(1.596,-1.94,2.43),(1.58,3.198,2.411),(1.109,4.351,2.42)]
    def knot(x,y,top,angles):
        n=5
        target=[int(round(((a+pi/2)/tau*n-.5)))%n for a in angles]
        if len(target)==2:assert (target[0]-target[1])%n in [2,3]
        low=circle(x,y,h,.069,n)
        neck=circle(x,y,top-.032,.068,n)
        cap=circle(x,y,top+.032,.068,n)
        cuts.append(low)
        chain(low,neck,'mast',.01,.874)
        radial(cap)
        for k in range(n):
            j=(k+1)%n
            if k not in target:quad(neck[k],neck[j],cap[j],cap[k],'mast',k/n,(k+1)/n,.875,.999)
        return [[neck[k],neck[(k+1)%n],cap[(k+1)%n],cap[k]] for k in target]
    ang=atan2(poles[1][1]-poles[0][1],poles[1][0])
    bow=knot(*poles[0],[ang,pi-ang])
    for sign,line in zip([1,-1],bow):
        for i in range(1,len(poles)):
            x,y,top=poles[i];p,q,r=poles[i-1]
            angles=[atan2(poles[j][1]-y,sign*(poles[j][0]-x)) for j in [i-1,i+1] if j<len(poles)]
            target=knot(sign*x,y,top,angles)
            chords=[line]
            for t in ([.28,.5,.72] if i==3 else [.5]):
                dz=-(.186 if i==3 else .143)*4*t*(1-t)
                X=V((sign*(p+t*(x-p)),q+t*(y-q),r+(top-r)*t+dz))
                N=V((q-y,sign*(x-p),0)).normalized()*.034
                chords.append([X+j*N+V((0,0,.032*k)) for j,k in [(-1,-1),(1,-1),(1,1),(-1,1)]])
            chords.append([target[0][k] for k in [1,0,3,2]])
            for j in range(len(chords)-1):
                chain(chords[j],chords[j+1],'rope',j/(len(chords)-1),(j+1)/(len(chords)-1),us=[.15,.005,.862,.98,.15],flip=True)
            line=target[-1]
    patch(deck,'deck',holes=cuts)
def crossing(is_bridge):
    # Outer edges are scalloped by the rounded end of each tread. Posts, treads
    # and hand lines share the same boundaries through the mortises.
    rnd=random.Random(244)
    m=6 if is_bridge else 5
    y0,span=(-6.396,2.132) if is_bridge else (-10.9,2.26)
    xpost=.656 if is_bridge else 1.253
    rad=.113 if is_bridge else .145
    top=1.5 if is_bridge else 1.44
    end=6.579 if is_bridge else .591
    n=8;off=pi/8
    def height(y):return (.816+.106*cos(pi*y/12.82)**2) if is_bridge else .814+.012*sin(y*1.7)
    def rope(A,B):
        def origin(a):return sum(map(V,a),V())/4
        a=origin(A);b=origin(B)
        line=[A]
        for t in [.25,.5,.75]:
            center=a.lerp(b,t)
            center.z-=.188*4*t*(1-t)
            line.append([center+V((s*.031,0,q*.031)) for s,q in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        line.append(B)
        for j in range(4):chain(line[j],line[j+1],'rope',j/4,(j+1)/4,us=[.15,.005,.862,.98,.15],flip=True)
    ties={}
    def post(x,y,h,b,i,s):
        # chamfered end grain, painted ferrule and hemp binding
        peak=top-(.083*(y/6.4)**2 if is_bridge else 0)
        a,c=lathe(x,y,n,[(b,rad*.984,.697),(-2.2 if is_bridge else -1.98,rad*1.09,.02)],'post',top='beam',off=off)
        t=circle(x,y,h,rad,n,off)
        r=circle(x,y,peak-.114,rad*.92,n,off)
        for k in [7,0,1,2,3,4,5,6]:
            j=(k+1)%n
            pts=[t[k],t[j],r[j],r[k]]
            if (k==7 and i>0) or (k==3 and i<m):
                sense=-1 if k==7 else 1
                # map a ring into the y-facing octagon facet
                def bilerp(u,v):return V(t[k]).lerp(V(t[j]),u).lerp(V(r[k]).lerp(V(r[j]),u),v)
                v=.814
                du=.032/(rad*.94*.76537);dv=.032/(r[j][2]-h)
                st=[(a,b) for a,b in [(.5-du,v-dv),(.5+du,v-dv),(.5+du,v+dv),(.5-du,v+dv)]]
                inside=[bilerp(*p) for p in st]
                outside=[(0,0),(1,0),(1,1),(0,1)]
                for z in range(4):
                    uvv=[outside[z-1],outside[z],st[z],st[z-1]]
                    face([pts[z-1],pts[z],inside[z],inside[z-1]],'post',[((k+u)/8,.752+.191*w) for u,w in uvv])
                if sense>0:ties[s]=[inside[j] for j in [1,0,3,2]]
                else:rope(ties[s],inside)
            else:face(pts,'post',[(k/n,.752),((k+1)/n,.752),((k+1)/n,.943),(k/n,.943)])
        R=circle(x,y,peak-.044,rad*1.117,n,off)
        U=circle(x,y,peak,rad*.887,n,off)
        if is_bridge:
            chain(r,R,'post',.942,.974)
            chain(R,U,'post',.974,1)
            radial(U)
        else:
            chain(r,R,'cab',.093,.24,us=np.linspace(.02,.073,9))
            chain(R,U,'cab',.238,.564,us=np.linspace(.02,.073,9))
            radial(U,'tack')
        return t,a
    first=-end if is_bridge else -11.097
    # First and last course terminate square to the abutments
    total=m*5+1
    side0=.791 if is_bridge else 1.427
    step=span/5
    def seam(j):
        y=first if j==0 else end if j==total else y0+step*(j-.5)
        h=height(y)
        pts=[]
        for s in [-1,1]:
            w=side0-rnd.uniform(.057,.109)
            pts.append((s*w,y,h-.045))
        return pts
    front=seam(0)
    order=[2,1,3,0,4,1,0,3,2,4,3,1,4,0,2,0,1,3,0,2,4,1,3,2,4,3,1,4,2,0,3]
    def endface(top,base,rev):
        quad(top[0],top[1],base[1],base[0],'beam',int(rev),1-int(rev),.892,.13)
    for j in range(total):
        pad=(j%5==0)
        y=y0+j*step;h=height(y)+(.004 if pad else rnd.uniform(-.006,.007));b=h-.166
        next=seam(j+1)
        ya=front[0][1];yb=next[0][1]
        # variable overhang and one corner cut back more than the other
        wa,wb=(side0,side0) if pad else [side0-rnd.uniform(.005,.06) for _ in range(2)]
        T0=[(-wa,ya+.032,h),(wb,ya+.032,h)]
        T1=[(-wa,yb-.032,h),(wb,yb-.032,h)]
        B0=[(-wa,ya+.032,b),(wb,ya+.032,b)]
        B1=[(-wa,yb-.032,b),(wb,yb-.032,b)]
        cuts=[];low=[]
        if pad:
            for s in [-1,1]:
                upper,under=post(s*xpost,y,h,b,j//5,s)
                cuts.append(upper);low.append(under)
        if not is_bridge and j==1:
            for x in [-.944,.944]:
                a,_=lathe(x,y,8,[(h,.166,0),(h+.054,.171,.189),(h+.072,.098,.253),(h+.197,.105,.59),(h+.221,.161,.69),(h+.282,.151,.89),(h+.3,.124,1)],'iron',top='tack')
                cuts.append(a)
        t='board'+str(4 if pad else order[j]%4)
        def boarduv(p):
            u=(p[0]+wa)/(wa+wb)
            if j%3==0:u=1-u
            v=(p[1]-ya-.032)/(yb-ya-.064)
            return (.026+.948*u,.052+.896*v)
        patch(T0+T1[::-1],t,boarduv,cuts)
        patch(B0+B1[::-1],'beam',holes=low,rev=True)
        for f,T,base,back,it in [(front,T0,B0,False,j==0),(next,T1,B1,True,j==total-1)]:
            if it:bot=[(x,y,z-.116) for x,y,z in f];endface(f,bot,back)
            else:
                bot=[(x,y,height(y)-.161) for x,y,z in f]
            for k in [0,1]:
                quad(f[k],T[k],base[k],bot[k],'end',.01,.126,1,.014)
            quad(bot[0],bot[1],base[1],base[0],'beam',0,1,.22,.41)
            uv0=boarduv(T[0])[0];uv1=boarduv(T[1])[0]
            quad(f[0],f[1],T[1],T[0],t,uv0,uv1,1 if back else 0,.948 if back else .052)
        for k in [0,1]:quad(B0[k],B1[k],T1[k],T0[k],'end')
        front=next
    if is_bridge:
        rotated=[(y,-x,z) for x,y,z in verts.keys()]
        verts.clear();verts.update({p:i for i,p in enumerate(rotated)})
def bridge():crossing(True)
def pier1():crossing(False)
def pier0():
    # Wrecked trestle. The two stringers are exposed where the deck has been
    # wrenched away. Tilted treads seat directly into the surviving frame.
    rng=random.Random(10)
    left,right=1.13,1.37
    xmid=(left+right)/2
    q=.649;z=.475
    first=-10.91;end=-.09
    timbers=[(-10.8,.812,.916),(-8.68,1.196,1.021),(-6.56,.894,1.114),(-4.44,None,None),(-2.32,.823,1.113),(-.2,.764,.825)]
    planks=[(-10,.175,.143),(-9.53,.152,.047),(-9.087,.154,-.049),(-8.252,.17,-.07),(-7.818,.151,-.089),(-7.01,.153,.127),(-6.097,.178,-.118),(-5.654,.16,-.052),(-5.243,.165,.021),(-4.44,.188,.077),(-1.058,.172,-.172)]
    lows={};highs={}
    for side in [-1,1]:
        for j,(y,a,b) in enumerate(timbers):
            h=a if side<0 else b
            x=xmid*side
            r=.106 if j not in [0,5] else .094
            n=6
            ll=circle(x,y,-1.98,.11 if j in (0,5) else .157,n)
            rr=circle(x,y,z,r,n)
            chain(ll,rr,'post',.03,.71)
            radial(ll,'beam',True)
            lows[side,j]=rr
            if h:
                base=circle(x,y,q,r,n)
                eye=circle(x,y,h-.073,r*1.037,n)
                crown=circle(x,y,h,r*.827,n)
                crown=[(u,v,w-(rng.random()**1.43)*.06 if i else w) for i,(u,v,w) in enumerate(crown)]
                chain(base,eye,'post',.779 if h>1.002 else .822,.951)
                chain(eye,crown,'post',.951,1)
                radial(crown)
                highs[side,j]=base
    for side in [-1,1]:
        lo,hi=sorted([side*left,side*right])
        def beamrow(y,z,slant=0):return [(x,y+slant*x/right,z) for x in (lo,hi)]
        # bottom of each sleeper
        bottom=beamrow(first,z)+beamrow(end,z)[::-1]
        patch(bottom,'beam',holes=[lows[side,j] for j in range(6)],rev=True)
        front=beamrow(first,q)
        quad(*beamrow(first,z),*front[::-1],'end')
        # sides use a fan ending on the bottom chord
        edges=[[v] for v in front]
        for j,(y,d,a) in enumerate(planks+[(end,0,0)]):
            nxt=beamrow(y-d,q,a)
            holes=[ring for (k,t),ring in highs.items() if k==side and front[0][1]<timbers[t][0]<nxt[0][1]]
            patch(front+nxt[::-1],'beam',lambda p:((p[1]-front[0][1])/(nxt[0][1]-front[0][1]+.399),.55+(p[0]-xmid*side)*2.2),holes)
            front=beamrow(y+d,q,a)
            for k in [0,1]:
                edges[k].append(nxt[k])
                if j<len(planks):edges[k].append(front[k])
        quad(*front,*beamrow(end,z)[::-1],'end')
        for k in [0,1]:
            line=edges[k]
            A=beamrow(first,z)[k];B=beamrow(end,z)[k]
            for j in range(len(line)-1):
                a,b=line[j:j+2];c=A if j<11 else B
                face([a,b,c],'beam',[(.002,.848),(.94,.848),(.45,.098)])
            face([A,B,line[11]],'beam',[(0,0),(1,0),(.5,.868)])
    for j,(y,d,tilt) in enumerate(planks):
        rise=rng.uniform(-.062,.062)
        h=rng.uniform(.786,.863)
        def span(s,t,z):return (s,y+d*t+tilt*s/right,z)
        W=right+rng.uniform(-.075,.04)
        w=right+rng.uniform(-.058,.035)
        if j==8:W=1.412
        if j==3:w=1.41
        top=[span(-W,-.82,h-rise),span(-W+.062,-1,h-rise),span(w-.044,-1,h+rise),span(w,-.71,h+rise),span(w,.833,h+rise),span(w-.034,1,h+rise),span(-W+.061,1,h-rise),span(-W,.62,h-rise)]
        under=[span(-right,-1,q),span(-left,-1,q),span(left,-1,q),span(right,-1,q),span(right,1,q),span(left,1,q),span(-left,1,q),span(-right,1,q)]
        t='board'+str([2,1,3,0,2,1,4,2,3,0,4][j])
        patch(top,t,lambda p:((p[0]+W)/(W+w),.5+(p[1]-y-tilt*p[0]/right)/d*.496))
        face([under[i] for i in [1,2,5,6]],'beam')
        for i in range(8):
            j1=(i+1)%8
            if i in [3,7]:quad(under[i],under[j1],top[j1],top[i],'end')
            else:quad(under[i],under[j1],top[j1],top[i],'beam',0,1 if i in (1,5) else .15,.2,1)
