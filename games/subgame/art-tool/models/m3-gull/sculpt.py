"""The undelivered. All dimensions are in metres. Build the bird as one manifold
from cross sections, leaving sockets for the articulated bill, feet and fans."""
import bpy,bmesh
import numpy as np
from mathutils import Vector,geometry
from math import cos,sin,pi,sqrt,exp
tau=2*pi
verts=[]; weights=[]; faces=[]; charts={}; ids=[]; uv=[]; shine=[]
def vert(pos,w='body'):
    verts.append(tuple(pos))
    weights.append({w:1} if isinstance(w,str) else {k:v for k,v in w.items() if v>1.e-4})
    return len(verts)-1
def tri(tag,vs,coords,eye=False):
    faces.append(list(vs));ids.append(tag);uv.append(list(coords));shine.append(eye)
def quad(tag,vs,coords,eye=False):
    a,b,c,d=[Vector(verts[j]) for j in vs]
    if ((a-c).length>(b-d).length) != (tag.startswith("root") and vs[0] in [ring(5,7),ring(5,-7)]):
        vs=vs[1:]+vs[:1];coords=coords[1:]+coords[:1]
    tri(tag,vs[:3],coords[:3],eye)
    tri(tag,[vs[0],vs[2],vs[3]],[coords[0],coords[2],coords[3]],eye)
def chart(name,w,h):
    charts[name]=(w,h)
    return name
def loft(tag,ra,rb,a,b,skip=(),ta=None,tb=None):
    na=len(ra);nb=len(rb)
    ta=np.linspace(0,1,na+1) if ta is None else ta
    tb=np.linspace(0,1,nb+1) if tb is None else tb
    i=j=0
    while i<na or j<nb:
        x=ta[i+1] if i<na else 100
        y=tb[j+1] if j<nb else 100
        p=ra[i%na];q=rb[j%nb]
        s=(ta[i],a);t=(tb[j],b)
        if abs(x-y)<1e-6:
            if i not in skip:quad(tag,[p,ra[(i+1)%na],rb[(j+1)%nb],q],[s,(x,a),(y,b),t])
            i+=1;j+=1
        elif x<y:
            tri(tag,[p,ra[(i+1)%na],q],[s,(x,a),t]);i+=1
        else:
            tri(tag,[p,rb[(j+1)%nb],q],[s,(y,b),t]);j+=1
def cap(tag,ring,center,a,b):
    n=len(ring)
    for i in range(n):
        tri(tag,[ring[i],ring[(i+1)%n],center],[(i/n,a),((i+1)/n,a),((i+.5)/n,b)])
def mix(a,b,t): return {a:1-t,b:t}
def smooth(a,b,t):
    r=min(1,max(0,(t-a)/(b-a)))
    return r*r*(3-2*r)
def side(s):return 'R' if s>0 else 'L'

# radius, foremost and rearmost ordinate, height. Several sections overhang
# the previous one to get a deep keel, puffed cheeks and a nape.
sections=[
(.299,-.279,.27,.366),(.387,-.37,.376,.454),(.443,-.417,.457,.592),
(.449,-.425,.522,.737),(.422,-.422,.522,.821),(.376,-.427,.454,.91),
(.339,-.465,.307,1.00),(.318,-.54,.099,1.061),(.31,-.597,-.052,1.104),
(.311,-.644,-.112,1.151),(.308,-.66,-.137,1.202),
(.30,-.659,-.156,1.259),(.287,-.646,-.169,1.317),
(.266,-.621,-.181,1.36),(.231,-.575,-.208,1.396)]
rings=[]
def ring(j,i):return rings[j][i%20]
def torso():
    for j,(r,front,back,h) in enumerate(sections):
        row=[]
        for i in range(20):
            t=(i if i<=10 else i-20)*pi/10
            k=min(i,20-i)
            x=r*sin(t);y=(back+front-(back-front)*cos(t))/2;z=h
            if j>=7:
                # More plane across the face; express the cheek and eye socket.
                y-=.021*max(0,cos(t))*sin(t)**2*3
                if k<=3:
                    if j in (10,11,12):
                        x=[0,.055,.132,.208][k]*(-1 if i>10 else 1)
                        y=front+[0,.004,.022,.075][k]
                        z+=[0,-.006,0,.006][k] if j==12 else 0
                    if j==9 and k==2:z+=.015
                    if j==9 and k==3:x*=.923;y-=.008
                    if j==10 and k in (1,2):z-=.022;y+=.023
                    if j==8 and k==2:z+=.034;x*=.944
                    if j==7 and k==2:z+=.052;x*=.823;y-=.017
                if j>=12:z+=x*(.04 if j==12 else .115)-max(-.004,(y+.49))*(.1 if j==12 else .185)
            if 3<=j<=6 and 4<=k<=7:
                z+=.018 if j==6 else -.015 if j==4 else 0
            # Keep the nape with the neck for longer than the throat.
            u=smooth(.82,1.085,z-.24*(y+.24))
            v=smooth(.911,1.112,z-.16*(y+.35))
            if j>=7 and k<=3:v=u=1
            if 3<=j<=6 and k<=3:
                u=[.30,.67,.94,1][j-3];v=[.03,.17,.4,.8][j-3]
            if j>=6 and k>=4:
                v*=smooth(5.6,8,j);u=max(u,.25*smooth(5,7,j))
                u*=.32 if j==6 else .62 if j==7 else 1
            w={'body':1-u,'neck':u*(1-v),'head':u*v}
            if 3<=j<=6 and 4<=k<=7:
                t0=([.052,.21,.272,.19][j-3]) * ([.46,1,1,.63][k-4])
                w={kk:m*(1-t0) for kk,m in w.items()};w['wing'+side(x)]=t0
            if 2<=j<=5 and k>=8:
                t0=[.05,.23,.32,.17][j-2]
                w={kk:m*(1-t0) for kk,m in w.items()};w['tail']=t0
            if j<2 and 1<=k<=9:
                t0=[.026,.012][j]*sin(k*pi/10)
                w=mix('body','leg'+side(x),t0)
            row.append(vert((x,y,z),w))
        rings.append(row)
    body=chart('down',495,174)
    head=chart('face',430,207)
    nape=chart('nape',230,124)
    for j in range(14):
        for i in range(-10,10):
            k=min(abs(i),abs(i+1))
            if 4<=j<6 and 4<=k<7:continue
            if 3<=j<5 and k>=8:continue
            if 7<=j<10 and k<2:continue
            if 10<=j<12 and 1<=k<3:continue
            if j==9 and 3<=k<=4:continue
            if j<7:
                tag=body;u=(i+10)/20;du=1/20
                v=[0,.14,.31,.47,.6,.72,.86,1]
            elif k<5:
                tag=head;u=(i+5)/10;du=.1;v=[0]*7+[0,.115,.257,.40,.59,.76,.90,1]
            else:
                tag=nape;u=((i-5)%20)/10;du=.1;v=[0]*7+[0,.20,.345,.47,.60,.73,.87,1]
            quad(tag,[ring(j,i),ring(j,i+1),ring(j+1,i+1),ring(j+1,i)],[(u,v[j]),(u+du,v[j]),(u+du,v[j+1]),(u,v[j+1])])
    for s in (-1,1):
        rim=[ring(j,s*k) for j,k in [(11,3),(12,3),(12,2),(12,1),(11,1),(10,1),(10,2),(10,3)]]
        mid=vert((.123*s,-.662,1.254),'head')
        inn=[]
        for i in range(8):
            a=i*pi/4
            inn.append(vert((s*(.123+.052*cos(a)),-.648+.021*cos(a),1.254+.052*sin(a)+.006*cos(a)),'head'))
        def tex(n):
            i,j=[(3,11),(3,12),(2,12),(1,12),(1,11),(1,10),(2,10),(3,10)][n]
            return (.5+s*i*.1,[.4,.59,.76][j-10])
        def iris(n):return (.5+s*(.2+.064*cos(n*pi/4)),.586+.139*sin(n*pi/4))
        for i in range(8):
            n=(i+1)%8
            quad('face',[rim[i],rim[n],inn[n],inn[i]],[tex(i),tex(n),iris(n),iris(i)])
            tri('face',[inn[i],inn[n],mid],[iris(i),iris(n),(.5+s*.2,.586)],True)

def cheeks():
    for s in (1,-1):
        for k in (3,4):
            boundary=[ring(j,i*s) for j,i in ((9,k),(9,k+1),(10,k+1),(10,k))]
            origin=np.mean([verts[i] for i in boundary],axis=0)
            if k==3:
                off=np.array([.046*s,-.024,-.014])
                delta=np.array([.096*s,-.012,-.066])
            else:
                off=np.array([.045*s,.002,-.018])
                delta=np.array([.078*s,.065,-.061])
            tag=chart('ruff'+side(s)+str(k),74,39)
            rr=[vert(origin+off+.64*(verts[i]-origin),'head') for i in boundary]
            loft(tag,boundary,rr,0,.52)
            cap(tag,rr,vert(origin+delta,'head'),.52,1)

def bills():
    # Two half mouths meeting at a shared hinge line.
    corners=[ring(9,-2),ring(9,2)]
    throat=[vert((i*.079,-.612,1.136+.009*abs(i)),'head') for i in (1,0,-1)]
    for top in [True,False]:
        if top:
            tag=chart('hook',206,158)
            base=[corners[0]]+[ring(10,i) for i in range(-2,3)]+[corners[1]]+throat
            # distance, half-width, lip height, rise, lip camber
            table=[(.687,.158,1.145,.052,.009),(.732,.126,1.138,.069,.009),
                   (.783,.107,1.14,.081,.008),(.816,.099,1.144,.093,.007),(.85,.094,1.142,.10,.006),
                   (.885,.085,1.124,.101,.005),(.913,.062,1.087,.093,.003),
                   (.919,.042,1.054,.064,0)]
        else:
            tag=chart('chin',161,88)
            base=[corners[0],ring(8,-2)]+[ring(7,i) for i in range(-2,3)]+[ring(8,2),corners[1]]+throat
            table=[(.689,.144,1.139,-.059,.008),(.738,.118,1.132,-.064,.009),(.79,.097,1.137,-.052,.009),(.84,.082,1.138,-.043,.004),(.87,.06,1.121,-.039,.004)]
        last=base;v=0
        for j,(d,r,h,height,tilt) in enumerate(table):
            row=[]
            w='head' if top else mix('head','jaw',[.78,1,1,1,1][j])
            for i in range(10):
                a=(i/6 if i<7 else 1+(i-6)/4)*pi
                x=-cos(a)*r;y=-d+.016*cos(a)**2*(1-j/len(table))
                z=h+tilt*cos(a)**2
                if i<7:
                    z+=height*sin(a)**.79
                    if top:y-=.026*smooth(.82,.915,d)*sin(a)
                else:
                    z+=sin(a)*(-.009 if top else .005)
                    if top and j>3:y+=.006*abs(sin(a))
                row.append(vert((x,y,z),w))
            t=(j+1)/(len(table)+.65)
            loft(tag,last,row,v,t)
            last=row;v=t
        end=vert((0,-.937,1.036) if top else (0,-.887,1.10),w)
        cap(tag,last,end,v,1)

def feet():
    mid=vert((0,.033,.333))
    for s in (1,-1):
        leg='leg'+side(s)
        tag=chart(leg,157,100)
        prev=[ring(0,i*s) for i in range(11)]+[mid]
        v=0
        for rx,ry,x,y,z,n,t,wt in [
          (.118,.142,.16,.016,.304,8,.22,.065),(.071,.081,.159,.035,.269,8,.36,.127),
          (.048,.05,.158,.044,.234,8,.46,.188),(.042,.042,.166,.014,.153,8,.72,.43),
          (.049,.051,.174,-.012,.103,8,.89,.636)]:
            row=[vert((s*(x+rx*sin(tau*i/n)),y-ry*cos(tau*i/n),z),mix('body',leg,wt-.052*cos(tau*i/n))) for i in range(n)]
            loft(tag,prev,row,v,t);prev=row;v=t
        # Splayed web and 3 broad toe pads
        toes=[(0,-.269),(.028,-.257),(.042,-.20),(.073,-.173),(.11,-.208),(.136,-.213),(.15,-.193),(.124,-.117),(.075,-.027),(.04,.047),(0,.069),(-.046,.047),(-.072,-.038),(-.11,-.133),(-.121,-.184),(-.103,-.201),(-.08,-.196),(-.059,-.166),(-.033,-.21),(-.023,-.255)]
        def toe(x,y,z):return vert((s*(.177+.97*x-.233*y),.232*x+.97*y,z),mix('body',leg,(.926 if z<.033 else .823 if z<.05 else .792)+.030*smooth(-.11,.016,y)))
        foot=chart('web'+side(s),116,105)
        lead=[toe(x*.864,y*.694-.008,.064 if i not in (2,3,17,18) else .04) for i,(x,y) in enumerate(toes) if i in (0,2,3,5,7,8,10,12,13,15,17,18)]
        loft(tag,prev,lead,v,1)
        edge=[toe(x,y,.029 if i not in (3,17) else .018) for i,(x,y) in enumerate(toes)]
        sole=[toe(x*.949,y*.96,0) for x,y in toes]
        loft(foot,lead,edge,0,.52)
        loft(foot,edge,sole,.52,.65)
        flat=chart('sole'+side(s),69,74)
        tris=geometry.delaunay_2d_cdt([Vector(p) for p in toes],[],[list(range(len(toes)))],1,.00001)
        for f in tris[2]:
            I=[tris[3][i][0] for i in f]
            tri(flat,[sole[i] for i in I],[toes[i] for i in I])

def tail():
    tag=chart('train',191,104)
    edge=[ring(5,i) for i in range(8,13)]+[ring(4,12)]+[ring(3,i) for i in range(12,7,-1)]+[ring(4,8)]
    last=edge;v=0
    for y,h,r,th,n,t in [(.579,.827,.19,.074,6,.35),(.682,.794,.217,.051,10,.64),(.774,.748,.244,.024,16,.94)]:
        row=[]
        for b in [1,-1]:
            for k in range(n):
                a=(k+.5)/n*2-1
                scallop=.052*(1+cos(a*pi*5))*.5 if n==16 else 0
                row.append(vert((-a*r*b,y+.018-.069*a*a-scallop,h+th*b*(1-.37*a*a)+.041*a*a+scallop*.52),'tail'))
        loft(tag,last,row,v,t);v=t;last=row
    # narrow rounded trailing rim
    tag=chart("trim",143,14)
    for i in range(n-1):
        quad(tag,[row[i],row[i+1],row[-2-i],row[-1-i]],[(i/n,v),((i+1)/n,v),((i+1)/n,1),(i/n,1)])

# Planform plotted on the gouache study. Vary airfoil, cant and camber
# continuously from the shoulder out to the thumb feather.
outline=[(537,193),(503,170),(461,128),(405,92),(335,71),(268,57),(195,54),(132,60),(86,74),(52,95),(39,107),(43,115),(66,116),(118,109),
(69,141),(32,181),(13,209),(15,218),(29,221),(62,213),(116,190),
(81,235),(56,277),(47,304),(50,316),(64,318),(96,305),(155,266),
(138,335),(133,376),(139,392),(156,390),(191,366),(243,310),
(228,378),(226,418),(233,433),(244,432),(271,410),(310,358),
(306,414),(310,441),(321,446),(336,438),(357,417),(380,376),
(382,422),(392,444),(407,441),(421,425),(436,391),
(444,430),(453,446),(467,441),(481,423),(490,395),
(503,430),(518,433),(535,412)]
spine=[(537,239),(537,298),(537,358)]
inside=[(482,219),(479,310),(441,163),(427,242),(411,330),(368,117),(344,204),(326,300),(282,104),(256,187),(220,266),(202,80),(175,157),(133,229),(110,90)]
def wings():
    # two separate paint charts for the dorsal and ventral surfaces
    for s in [-1,1]:
        k=side(s)
        root=[ring(6,s*i) for i in range(4,8)]+[ring(5,7*s)]+[ring(4,i*s) for i in range(7,3,-1)]+[ring(5,4*s)]
        tag=chart('root'+k,180,67)
        loop=[];layers=[]
        n=len(outline)
        pts=outline+spine[::-1]+inside
        tris=geometry.delaunay_2d_cdt([Vector(p) for p in pts],[],[list(range(n+3))],1,.0001)
        assert len(tris[0])==len(pts)
        for b in (1,-1):
            panel=chart(('upper' if b==1 else 'lower')+k,409,249)
            layer=[]
            for index,(u,v) in enumerate(pts):
                x=.517+(537-u)*.00232
                y=.042+(v-176)*.00136
                arch=.155*exp(-((x-1.19)/.459)**2)
                z=.998+arch+(215-v)*(.00150-.00074*smooth(308,537,u))+.05*smooth(397,536,u)
                d=.012 if index<n else .042+.045*smooth(90,537,u)
                if index==1:y-=.046
                if index<=7:d+=.021*(1-index/9)
                if u>=535:
                    x+=.017*sin((v-193)/219*pi)
                    y-=.065*(1-(v-193)/219)
                    z-=.034
                    d=.066 if index==0 else .037 if index==n-1 else .103-.00023*(v-239)
                r=smooth(.58,1.035,x)
                q=smooth(.351,.88,x)
                hold=np.interp(x,[.50,.68,.87,1.07,1.39,1.74],[.574,.375,.224,.122,.042,.017])
                hold+=.134*smooth(.615,1.069,x)*smooth(230,95,v)
                hold+=.04*smooth(.525,.85,x)*smooth(1.59,1.1,x)
                y-=.093*smooth(1.0,.51,x)*smooth(130,399,v)
                y+=.105*exp(-((x-1.095)/.351)**2)*smooth(238,75,v)
                w={'body':hold,'wing'+k:(1-r)*(1-hold),'hand'+k:r*(1-hold)}
                layer.append(vert((s*x,y,z+d*b),w))
            for f in tris[2]:
                I=[tris[3][i][0] for i in f]
                tri(panel,[layer[i] for i in I],[pts[i] for i in I])
            layers.append(layer)
            loop+=[layer[i] for i in ([0,n+2,n+1,n,n-1] if b==1 else [n-1,n,n+1,n+2,0])]
        loft(tag,root,loop,0,1)
        seam=chart('edge'+k,458,15)
        arc=np.cumsum([0]+[mathdist(outline[i],outline[i-1]) for i in range(1,n)])
        arc/=arc[-1]
        for j in range(n-1):
            a,c=layers
            quad(seam,[a[j],a[j+1],c[j+1],c[j]],[(arc[j],0),(arc[j+1],0),(arc[j+1],1),(arc[j],1)])
def mathdist(a,b):return np.linalg.norm(np.subtract(a,b))

def crown():
    band=chart('bramble',417,101)
    last=rings[-1];v=0
    rows=[last]
    for j,(rx,ry,h,t) in enumerate([(.282,.244,1.393,.17),(.298,.261,1.431,.38),(.27,.233,1.479,.59),(.184,.165,1.504,.79),(.105,.09,1.49,.92)]):
        row=[]
        for i in range(20):
            a=tau*(i+.21*sin(j*1.73))/20
            r=.01*sin(5*a-j*2)
            x=(rx+r)*sin(a);y=-(ry+r)*cos(a)
            z=h+x*.089-y*.081+.009*sin(3*a+.6*j)
            row.append(vert((x,y-.387,z),'head'))
        loft(band,last,row,v,t,skip=([1,5,9,12,17] if j==2 else [14,16] if j==3 else []))
        rows.append(row);last=row;v=t
    cap(band,last,vert((0,-.392,1.49),'head'),v,1)
    for i in (1,5,9,12,17,14,16):
        leaf=i in [14,16]
        j=3 if leaf else 2
        base=[rows[j][i],rows[j][i+1],rows[j+1][i+1],rows[j+1][i]]
        p=np.mean([verts[k] for k in base],axis=0)
        a=tau*(i+.5)/20;R=np.array([sin(a),-cos(a),0]);T=np.array([cos(a),sin(a),0]);Z=np.array([0,0,1])
        tag=chart(('leaf' if leaf else 'thorn')+str(i),80 if leaf else 46,51 if leaf else 33)
        if leaf:
            D=R*(.17 if i==14 else .174)+T*(.011 if i==14 else .009)+Z*(.018 if i==14 else .09)
            U=np.array([.026,.027,-.056]) if i==14 else np.array([.038,.025,.046])
            V=np.cross(D,U);V=V/np.linalg.norm(V)*.023
            old=base
            for m in (1,2):
                center=p+D*(.28 if m==1 else .72)+Z*(.041 if i==14 else .016)
                if i==14:
                    if m==1:
                        lr=[vert(p+(.78*(np.array(verts[k])-p))+R*.024+Z*.075,'head') for k in base]
                    else:
                        lr=[vert(center+q,'head') for q in (-T*.046-Z*.023,-Z*.022,T*.046+Z*.023,Z*.022)]
                else:lr=[vert(center+q*(1 if m==1 else .76),'head') for q in (-U,-V,U,V)]
                loft(tag,old,lr,(m-1)*.39,m*.39)
                old=lr
            cap(tag,old,vert(p+D,'head'),.78,1)
        else:
            D=R*(.054 if i in (1,9,17) else .092)+T*.035+Z*(.066 if i in (1,9,17) else .049)
            br=[vert(.44*np.array(verts[k])+.56*p+D*.265,'head') for k in base]
            loft(tag,base,br,0,.36)
            cap(tag,br,vert(p+D,'head'),.36,1)

def bag():
    # cut gussets and rolled mouth, with projecting packets
    tag=chart('pouch',297,138)
    def local(x,y,z):
        t=x*.984-z*.177;h=z*.984+x*.177
        return (.386+.76*t+.65*y,-.347+.65*t-.76*y,.526+h+.09*y)
    shape=[(-.99,-.7),(-.77,-1),(.77,-1),(.99,-.7),(1,.57),(.88,.93),(.53,1),(0,1.05),(-.53,1),(-.88,.93),(-1,.57),(-1,0)]
    v=0
    for j,(r,d,h,t) in enumerate([(.156,.052,-.161,.11),(.187,.082,-.127,.23),(.194,.09,.022,.57),(.201,.081,.125,.85),(.176,.06,.121,.918)]):
        row=[vert(local(r*x,d*y,h+(.019*x*x if h>.1 else .005*x*x))) for x,y in shape]
        if not j:cap(tag,row,vert(local(0,0,-.166)),t,0)
        else:loft(tag,last,row,v,t)
        last=row;v=t
    # the top is crowded with envelopes, with a dark open V at both ends
    throat=[vert(local(x*.161,y*.044,.087)) for x,y in shape]
    loft(tag,last,throat,v,1)
    for j in range(2):
        mail=chart('mail'+str(j),154,71)
        base=([throat[i] for i in [11,0,1,2,3,4]] if j==0 else [throat[i] for i in [4,5,6,7,8,9,10,11]])
        def letter(x,y):
            return vert(local(x*.153-.017*j,(j-.5)*.042+.014*y,.285-.038*j+x*(.031 if j else -.059)))
        top=[letter(x,y) for x,y in ([(-1,1),(-1,-1),(-.5,-1),(.56,-1),(1,-1),(1,1)] if not j else [(1,-1),(1,1),(.5,1),(0,1),(-.5,1),(-1,1),(-1,-1),(-.12,-1)])]
        loft(mail,base,top,0,.92)
        cap(mail,top,letter(0,0),.92,1)

def model():
    for f in (torso,bills,feet,tail,wings,crown,bag,cheeks):
        f();print(f.__name__,len(verts),len(faces))
    active=sorted(set(k for f in faces for k in f))
    lut={j:i for i,j in enumerate(active)}
    verts[:]=[verts[i] for i in active];weights[:]=[weights[i] for i in active]
    faces[:]=[[lut[j] for j in f] for f in faces]
    mesh=bpy.data.meshes.new('gull')
    mesh.from_pydata(verts,[],faces)
    obj=bpy.data.objects.new('gull',mesh)
    bpy.context.collection.objects.link(obj)
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    print('edge errors',len([e for e in bm.edges if not e.is_manifold]),'edges below 14mm',sorted((round(e.calc_length(),4),ids[e.link_faces[0].index]) for e in bm.edges if e.calc_length()<.014)[:40])
    bm.to_mesh(mesh);bm.free()
    mesh.update()
    for p in mesh.polygons:
        p.use_smooth=True
        p.material_index=int(shine[p.index])
        assert sorted(faces[p.index])==sorted(p.vertices)
    for j,w in enumerate(weights):
        for k,v in w.items():
            group=obj.vertex_groups.get(k) or obj.vertex_groups.new(name=k)
            group.add([j],v,'REPLACE')
    attr=mesh.attributes.new('cloth','INT','FACE')
    attr.data.foreach_set('value',np.array([list(charts).index(id) for id in ids],dtype='i'))
    return obj
