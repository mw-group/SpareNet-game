"""The pier, in Blender coordinates. The bowler looks along -Y from the approach."""
import bpy
import palette as P
from math import sin,cos,pi
import math
from mathutils import Vector
class Mesh:
    def __init__(self):
        self.v=[];self.p=[];self.st=[];self.index={};self.count=0
    def vert(self,xyz):
        k=tuple(round(c,6) for c in xyz)
        if k not in self.index:
            self.index[k]=len(self.v);self.v.append(k)
        return self.index[k]
    def face(self,name,xyz,uv,flip=False):
        ids=[];tc=[]
        for p,t in zip(xyz,uv):
            i=self.vert(p)
            if i not in ids:ids.append(i);tc.append(P.uv(name,*t))
        if len(ids)<3:return
        self.p.append(ids[::-1] if flip else ids);self.st.extend(tc[::-1] if flip else tc)
        self.count+=len(ids)-2
    def make(self,obname,mename,matname,image):
        me=bpy.data.meshes.new(mename);me.from_pydata(self.v,[],self.p)
        attr=me.uv_layers.new(name='UVMap')
        attr.data.foreach_set('uv',[x for t in self.st for x in t])
        assert not me.validate(verbose=True)
        me.update()
        for face in me.polygons:face.use_smooth=True
        me.set_sharp_from_angle(angle=math.radians(44))
        me.update()
        ob=bpy.data.objects.new(obname,me)
        bpy.context.collection.objects.link(ob)
        mat=bpy.data.materials.new(matname)
        if not mat.node_tree:mat.use_nodes=True
        nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
        tex=nt.nodes.new('ShaderNodeTexImage');tex.image=image
        nt.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
        me.materials.append(mat)
        print('Built',obname,'verts:',len(me.vertices),'tris:',self.count)
        return ob
M=Mesh();L=Mesh()
def quad(name,xyz,u=0,v=0,r=1,t=1,flip=False):
    M.face(name,xyz,[(u,v),(r,v),(r,t),(u,t)],flip)
def loft(name,R,U,V,flip=False,mesh=M):
    # section contours with a seam between last and first
    n=len(R[0])
    for j,(a,b) in enumerate(zip(R,R[1:])):
        for i in range(n):
            k=(i+1)%n
            mesh.face(name,[a[i],a[k],b[k],b[i]],[(U[i],V[j]),(U[i+1],V[j]),(U[i+1],V[j+1]),(U[i],V[j+1])],flip)
def line(n):return [i/n for i in range(n+1)]
def octagon(a,b,k):
    return [(a,-b+k),(a,b-k),(a-k,b),(-a+k,b),(-a,b-k),(-a,-b+k),(-a+k,-b),(a-k,-b),(a,-b+k)]
def panel_end(name,row,st,flip=False):M.face(name,row,st,flip)
def frame(name,row1,row2,U,V,flip=False):
    for i in range(len(row1)-1):
        quad(name,[row1[i],row2[i],row2[i+1],row1[i+1]],U[0],V[i],U[1],V[i+1],flip)
def horizontal_panel(outline,holes,z,mapuv,key,reverse=False):
    # Cut out the exact contacts on the two decks and the parcel resting on the large crate.
    # A constrained triangulation retains the perimeter, even for a notch at the dock edge.
    from mathutils.geometry import delaunay_2d_cdt
    vs=[];edges=[];faces=[]
    for loop in [outline]+holes:
        if sum(x*b-y*a for (x,y),(a,b) in zip(loop,loop[1:]+loop[:1]))<0:loop=loop[::-1]
        j=len(vs);faces.append(list(range(j,j+len(loop))))
        vs.extend(Vector((x,y)) for x,y in loop)
        edges.extend((k,j+(k+1-j)%len(loop)) for k in faces[-1])
    pt,_,tr,_,_,src=delaunay_2d_cdt(vs,edges,faces,1,.000001)
    for t,f in zip(tr,src):
        if list(f)!=[0]:continue
        xy=[tuple(pt[j]) for j in t]
        M.face(key,[(x,y,z) for x,y in xy],[mapuv(x,y) for x,y in xy],reverse)
def footprint(c,r):
    x,y,z,w,ang=c
    return [(x+w*(a*cos(ang)-b*sin(ang)),y+w*(a*sin(ang)+b*cos(ang))) for a,b in [(r,-r),(r,r),(-r,r),(-r,-r)]]
def deck():
    for s in (-1,1):
        a=.864*s;b=4.596*s
        p=[(a,.005),(a,-23.495),(b,-23.495),(b,.005)]
        holes=[]
        for y in P.posts:
            holes.append([(s*(2.9+x),y+dy) for x,dy in octagon(.119,.119,.028)[:-1]])
        for j,(x,y) in enumerate(P.barrels):
            if s*x>0:holes.append([(xx,yy) for xx,yy,z in ring(x,y,0,.235,16,j*.67)])
        for c in P.crates:
            if c[0]*s>0 and c[2]==0:holes.append(footprint(c,.456))
        holes.append([(s*(.86+x),-17.5+y) for x,y in octagon(.10,.07,.024)[:-1]])
        holes.append([(.78*s,-17.63),(.78*s,-20.50),(.90*s,-20.50),(.90*s,-17.63)])
        horizontal_panel(p,holes,0,lambda x,y:((.005-y)/23.5,(x*s-.864)/3.732),'east' if s==1 else 'west')
        for j in range(3):
            if j:
                skirt((*p[j],0),(*p[j+1],0),s<0)
            else:
                for start,stop in [(.005,-17.43),(-17.57,-17.63),(-20.50,-23.495)]:
                    skirt((a,start,0),(a,stop,0),s<0)
    p=[(-4.596,.065),(4.596,.065),(4.596,8.995),(-4.596,8.995)]
    bed=[(xx,yy) for xx,yy,z in M.v if z==0 and .85<=yy<=2.35 and 1.1<xx<1.6]
    bed.sort(key=lambda p:math.atan2(p[1]-1.6,p[0]-1.35))
    horizontal_panel(p,[bed],0,lambda x,y:((x+4.596)/9.192,(y-.065)/8.93),'foyer')
    for j in range(4):skirt((*p[j],0),(*p[(j+1)%4],0),False)
def floor():
    for s in (-1,1):
        # The chamfered lane lips are six sections per side.
        for i in range(6):
            y1=-3*i-.01;y2=-3*i-2.99 if i!=5 else -17.43
            section=[(-.033,-.055),(-.045,-.043),(-.045,.043),(-.033,.055),(.033,.055),(.045,.043),(.045,-.043),(.033,-.055)]
            R=[[(s*(.81+x),y,z) for x,z in section] for y in (y1,y2)]
            if i==5:
                R[1]=[(x,y-max(0,.784-abs(x)),z) for x,y,z in R[1]]
            frame('bumper',*R,(0,1),[0,.08,.66,.73,.93,1,.23,.14],s<0)
            for j in [0,1]:
                if i==5 and j:continue
                panel_end('fascia',R[j],[(.36+2*x,z*8+.5) for x,z in section],bool(j)!=(s<0))
    a,b=-4.60,4.60
    q=[(.005,-.095),(.005,.005),(.055,.005),(.055,-.095)]
    r=[[(x,y,z) for y,z in q] for x in (a,b)]
    frame('fascia',*r,(0,1),[0,.35,.97,.08])
    for j in range(2):
        quad('fascia',r[j],.2,0,.21,1,j==1)
def skirt(p,q,flip):
    a=Vector(p);b=Vector(q)
    n=math.ceil((b-a).length/3.5)
    for i in range(n):
        c=a.lerp(b,i/n);d=a.lerp(b,(i+1)/n);k=Vector((0,0,-.1))
        quad('fascia',[c+k,d+k,d,c],flip=flip)
def post(s,y):
    R=[];V=[]
    for z,r in [(0,.119),(.025,.129),(.245,.129),(.271,.116),(.30,.111),(.83,.106),(2.667,.106),(2.698,.122),(2.867,.122),(2.89,.106),(3.222,.111),(3.245,.122),(3.477,.122),(3.50,.114)]:
        # clockwise UV origin falls at centre of the outside face
        contour=[(r,-r+.028),(r,r-.028),(r-.028,r),(-r+.028,r),(-r,r-.028),(-r,-r+.028),(-r+.028,-r),(r-.028,-r)]
        R.append([(2.9*s+x*s,y+dy,z) for x,dy in contour]);V.append(z/3.5)
    # Map the long flats to the middle of each 1/4 turn.
    U=[.016,.234,.266,.484,.516,.734,.766,.984,1.016]
    U=[(u-.016) for u in U]
    loft('post',R,U,V,s<0)
def crosshead(y):
    a=3.205
    def profile(x,k):
        d=.121-k;h=.1238667-k
        pts=[(-d+.026,-h),(-d,-h+.026),(-d,h-.026),(-d+.026,h),(d-.026,h),(d,h-.026),(d,-h+.026),(d-.026,-h)]
        return [(x,y+w,z+3.6238667) for w,z in pts]
    ab=[(-a,.043),(-a+.017,.014),(-a+.046,0),(a-.046,0),(a-.017,.014),(a,.043)]
    R=[profile(x,k) for x,k in ab]
    for j in range(5):
        for i,(v,t) in enumerate([(.283,.341),(.341,.659),(.659,.717),(.717,1),(.717,.659),(.659,.341),(.341,.283),(.283,0)]):
            k=(i+1)%8
            quad('girder',[R[j][i],R[j+1][i],R[j+1][k],R[j][k]],ab[j][0]/6.41+.5,v,ab[j+1][0]/6.41+.5,t)
    for j in (0,-1):
        panel_end('fascia',R[j],[(.3+.36*(w-y),.5+5*(z-3.624)) for x,w,z in R[j]],j==-1)
def bracket(s,y):
    # Concave ogee knee fitted between the beam and the iron collar.
    pts=[(0,0),(.614,0),(.608,.055),(.576,.105),(.521,.137),(.415,.158),(.33,.19),(.26,.234),(.201,.294),(.155,.373),(.124,.484),(.102,.538),(.061,.572),(-.014,.585),(-.011,.278),(0,.255)]
    # The shallow step at the root meets the top ferrule.
    R=[[(s*(2.778-x),y+o,3.5-z) for x,z in pts] for o in [-.067,.067]]
    for j in range(2):
        panel_end('prop',R[j],[(max(0,(x+.014)/.628),z/.585) for x,z in pts],bool(j)!=(s<0))
    for i in range(1,13):
        quad('fascia',[R[0][i],R[1][i],R[1][i+1],R[0][i+1]],.14,.26,.17,.35,s<0)
def rails(s,y,last):
    # Return last rail into the lower rail at the end of the landing.
    def row(yy,z,w,h,k,c=1,ss=0):
        return [(s*(2.9+x),yy+ss*dz,z+c*dz) for x,dz in [(w,-h+k),(w,h-k),(w-k,h),(-w+k,h),(-w,h-k),(-w,-h+k),(-w+k,-h),(w-k,-h)]]
    for j in range(2):
        z,w,h=(.620,.05,.060) if j else (.25,.04,.05)
        y0=y-(.129 if j==0 else .108)
        y1=y-3.4+(.129 if j==0 else .108) if not last else -24.07
        R=[row(yy,z,w,h,.014) for yy in [y0,y1]]
        # Square mortises, end cuts follow the profile of the uprights.
        for i in range(1 if last else 2):
            def radius(z):
                if z<.245:return .129
                if z<.271:return .129-(z-.245)*.5
                if z<.30:return .116-.005*(z-.271)/.029
                return .111-.005*(z-.30)/.53
            R[i]=[(x,y-3.4*i+radius(height)*(2*i-1),height) for x,yy,height in R[i]]
        if last:
            for k in range(1,5):
                t=pi*.125*k;d=(1 if j else -1)
                R.append(row(y1-.12*sin(t),z-d*.12*(1-cos(t)),w,h,.014,cos(t),-d*sin(t)))
            if j:R.append(row(-24.19,.37,.04,.05,.014,0,-1))
        for l,(a,b) in enumerate(zip(R,R[1:])):
            for i,(v,t) in enumerate([(.32,.7),(.7,.78),(.78,1),(.78,.7),(.7,.32),(.32,.25),(.25,0),(.25,.32)]):
                k=(i+1)%8
                quad('rail',[a[i],b[i],b[k],a[k]],0 if l==0 else .07,v,1 if l==0 else .10,t,s>0)
def arches():
    for i,y in enumerate(P.posts):
        crosshead(y)
        for s in [-1,1]:
            post(s,y);bracket(s,y);rails(s,y,i==6)
def ring(x,y,z,r,n,t=0):return [(x+r*cos(2*pi*i/n+t),y+r*sin(2*pi*i/n+t),z) for i in range(n)]
def lights():
    # The loom and all sockets in a bay share their opening loops.
    for s in [-1,1]:
        x=2.8*s
        for by in P.posts[:-1]:
            def wire(y,z):return [(x-.010,y,z-.010),(x+.010,y,z-.010),(x+.010,y,z+.010),(x-.010,y,z+.010)]
            prev=wire(by-.088,3.074)
            for j in range(4):
                p=.125+j*.25;y=by-p*3.4
                z=2.701875+(.175 if j in (0,3) else 0)
                n=8
                cap=[(-.05,0),(-.0355,.0355),(0,.05),(.032,.0384),(.05,.021)]
                loft('bulb',[ring(x,y,z+dz,r,n,pi*.125 if dz>0 else 0) for dz,r in cap],line(n),[0,.25,.5,.715,1],mesh=L)
                # Square brass socket shoulder and dark wire with a subtly rounded swag
                r=wire(y+.010,z+.08);l=wire(y-.010,z+.08)
                loft('socket',[prev,r],line(4),[.52,.89])
                prev=l
                low=ring(x,y,z+.050,.021,n,pi*.125)
                top=[l[1],r[1],r[0],l[0]]
                for k in range(4):
                    m=k*2;h=(k+1)%4
                    quad('socket',[low[m],low[m+1],top[h],top[k]],0,0,.25,.55)
                    M.face('socket',[low[m+1],low[(m+2)%8],top[h]],[(.25,0),(.5,0),(.375,.55)])
                for i in [1,2,3]:
                    j0=(i+1)%4
                    quad('socket',[r[i],l[i],l[j0],r[j0]],.13,.64,.46,.91,True)
                p+=.125;yy=by-p*3.4
                a=wire(yy,2.76+1.4*(p-.5)**2) if j<3 else wire(by-3.4+.088,3.074)
                loft('socket',[prev,a],line(4),[.52,.89])
                prev=a
def cargo():
    n=16
    contour=[(0,.235),(.024,.25),(.083,.269),(.093,.285),(.145,.293),(.157,.282),(.275,.305),(.354,.31),(.50,.288),(.513,.30),(.566,.29),(.578,.274),(.649,.252),(.68,.247)]
    for j,(x,y) in enumerate(P.barrels):
        t=j*.67
        rings=[ring(x,y,z,r,n,t) for z,r in contour]
        loft('drum',rings,line(n),[z/.68 for z,r in contour])
        # rolled wood lip transitioning to inset lid
        a=rings[-1];b=ring(x,y,.68,.216,n,t);d=ring(x,y,.651,.207,n,t)
        def m(p,r=.247):return [(.5+.50*(xx-x)/r,.5+.50*(yy-y)/r) for xx,yy,z in p]
        for i in range(n):
            k=(i+1)%n
            for r,s in [(a,b),(b,d)]:
                q=[r[i],r[k],s[k],s[i]];M.face('head',q,m(q))
        M.face('head',d,m(d))
    for j,(x,y,z,w,ang) in enumerate(P.crates):
        def loc(a,b,c):return (x+w*(a*cos(ang)-b*sin(ang)),y+w*(a*sin(ang)+b*cos(ang)),z+c*w)
        def corners(k):return [(k,-k),(k,k),(-k,k),(-k,-k)]
        a=corners(.456)
        b=octagon(.5,.5,.048)[:-1]
        top=[loc(xx,yy,1) for xx,yy in a];base=[loc(xx,yy,0) for xx,yy in a]
        A=[loc(xx,yy,.044) for xx,yy in b];B=[loc(xx,yy,.956) for xx,yy in b]
        if j==0 or z>0:
            def lidmap(l,m):
                aa=(l-x)/w;bb=(m-y)/w
                return (.5+.998*(aa*cos(ang)+bb*sin(ang)),.5+.998*(-aa*sin(ang)+bb*cos(ang)))
            horizontal_panel(footprint(P.crates[j],.456),[footprint(P.crates[2-j],.456)],.5,lidmap,'lid',z>0)
        if j!=0:quad('lid',top,.04,.04,.96,.96)
        for i in range(4):
            k=(i+1)%4;l=i*2;r=l+1;s=(l+2)%8
            name='chest' if (i+j)%2==0 else 'lid'
            quad(name,[A[l],A[r],B[r],B[l]],.04,.04,.96,.96)
            quad(name,[A[r],A[s],B[s],B[r]],0,.04,.04,.96)
            quad(name,[B[l],B[r],top[k],top[i]],.04,.96,.96,1)
            quad(name,[base[i],base[k],A[r],A[l]],.04,0,.96,.04)
            M.face(name,[B[r],B[s],top[k]],[(.96,.96),(1,.96),(.96,1)])
            M.face(name,[A[s],A[r],base[k]],[(.04,.04),(0,.04),(.04,0)])
def rings():
    n=32;w=10
    for s,y in [(-1,-7.3),(1,-7.3),(-1,-14.1)]:
        def point(i,j):
            a=i*2*pi/n;t=j*2*pi/w
            r=.236+.058*cos(t)
            return (s*(2.732+.058*sin(t)),y+cos(a)*r,1.50+sin(a)*r)
        rr=[[point(i,j) for i in range(n)] for j in range(w+1)]
        loft('float',rr,line(n),line(w),s<0)
def returner():
    # Long rounded cast housing. The curved sides and rolled tray lip form one continuous skin.
    n=6;ix=1.35;iy=1.6
    def outline(w,h,r,z,rise=0):
        row=[]
        for i in range(4):
            for k in range(n+1):
                t=pi/2*(i+k/n)
                x=(w-r)*(1 if i in [0,3] else -1)+r*cos(t)
                y=(h-r)*(1 if i<2 else -1)+r*sin(t)
                row.append((ix+x,iy+y,z+rise*(1-(y/h)**2)))
        # points in the length of the tray let the rim sweep upwards
        for j in reversed([1,3]):
            idx=(j+1)*(n+1)
            row[idx:idx]=[(ix+(-w if j==1 else w),iy+(h-r)*k*(1 if j==1 else -1),z+rise*(1-((h-r)*k/h)**2)) for k in [.667,.333,0,-.333,-.667]]
        return row
    def hoop(a,b,name,l,t):
        for i in range(len(a)):
            j=(i+1)%len(a)
            quad(name,[a[i],a[j],b[j],b[i]],i/len(a),l,(i+1)/len(a),t)
    def section(d,z,rise=0):return outline(.21+d,.75+d,max(.032,.104+d),z,rise)
    a=section(-.018,0)
    for name,d,z,rise,l,t in [('fascia',0,.032,0,.015,.32),('fascia',0,.082,0,.36,1),('gold',-.008,.103,0,0,.69),('gold',-.024,.113,0,.69,1)]:
        b=section(d,z,rise)
        hoop(a,b,name,l,t);a=b
    b=section(-.024,.555,.044)
    for i in range(len(a)):
        j=(i+1)%len(a)
        if i in (n,3*n+7):
            quad('end',[a[i],a[j],b[j],b[i]])
        else:
            # Equivalent arc length along both sweeps
            def t(i):
                f=i%(2*n+7)
                if f<=n:return .908+.092*f/n
                if f<2*n+2:return .092*(f-n-1)/n
                return .092+(f-(2*n+1))*(.816/6)
            quad('cart',[a[i],a[j],b[j],b[i]],t(i),0,t(j),1)
    a=b
    for d,z,rise,l,t in [(-.011,.565,.044,0,.11),(0,.580,.044,.11,.29),(0,.610,.044,.29,.71),(-.011,.624,.044,.71,.88),(-.048,.624,.044,.88,1),(-.058,.611,.044,.81,.16),(-.058,.6,0,.22,0)]:
        b=section(d,z,rise);hoop(a,b,'gold',l,t);a=b
    M.face('bath',a,[((y-iy)/1.462+.5,(x-ix)/.328+.5) for x,y,z in a])
    for j,name in enumerate(['cherry','lagoon','lemon']):
        r=.1085;lon=28;lat=17
        rows=[]
        for t in line(lat):
            a=(t-.5)*pi
            rows.append([(ix+r*sin(u*2*pi-pi)*cos(a),2.10-j*.35+r*cos(u*2*pi-pi)*cos(a),.7085+r*sin(a)) for u in line(lon)[:-1]])
        loft(name,rows,line(lon),line(lat),True)
def pins():
    # Original strike faces, opening, dark pit and return chute.
    a,b=-20.4,-17.63
    quad('dark',[(-.78,a,-.281),(.78,a,-.281),(.78,-19.30,-.281),(-.78,-19.30,-.281)],0,0,1,.18)
    # Continuous rubber bumper profile. Preserve the 4 cm forward strike pad on the end wall.
    surf=[(a,-.281,0),(a,.15,.213),(a+.028,.15,.221),(a+.040,.162,.232),
          (a+.040,.238,.286),(a+.028,.25,.302),(a,.25,.312),(a,1.15,1)]
    for (y,z,v),(yy,zz,t) in zip(surf,surf[1:]):
        quad('dark',[(.78,y,z),(-.78,y,z),(-.78,yy,zz),(.78,yy,zz)],0,v,1,t)
    M.face('plain',[(x,a-.10,z) for x,z in [(-.90,0),(-.864,0),(-.864,-.331),(.864,-.331),(.864,0),(.90,0),(.90,1.15),(-.90,1.15)]],
        [(.5+x/1.8,(z+.331)/1.481) for x,z in [(-.90,0),(-.864,0),(-.864,-.331),(.864,-.331),(.864,0),(.90,0),(.90,1.15),(-.90,1.15)]])
    quad('fascia',[(-.78,-19.30,-.331),(-.78,-19.30,-.281),(.78,-19.30,-.281),(.78,-19.30,-.331)])
    quad('fascia',[(-.9,a-.10,1.15),(.9,a-.10,1.15),(.78,a,1.15),(-.78,a,1.15)])
    for s in (-1,1):
        x=.78*s;w=.90*s
        quad('fascia',[(x,b,-.281),(s*.864,b,0),(s*.864,b,1.15),(x,b,1.15)],.35,.1,.44,1,s>0)
        quad('fascia',[(s*.864,b,0),(w,b,0),(w,b,1.15),(s*.864,b,1.15)],.44,.1,.48,1,s>0)
        side=[(x,a,-.281),(x,b,-.281),(x,b,1.15),(x,a,1.15)]+[(x,y,z) for y,z,v in surf[-2:0:-1]]
        M.face('dark',side,[(.02+.63*(y-a)/(b-a),(z+.281)/1.431) for x,y,z in side],s>0)
        quad('side',[(w,a-.1,0),(w,b,0),(w,b,1.15),(w,a-.1,1.15)],flip=s<0)
        quad('fascia',[(x,a,1.15),(w,a-.1,1.15),(w,b,1.15),(x,b,1.15)],0,.49,1,.97,s<0)
        # Continue each curb through the gap behind the cheek of the pilaster.
        prof=[(.78,-.055),(.777,-.055),(.765,-.043),(.765,.043),(.777,.055),(.78,.055)]
        t=[(s*i,-17.57+(.784-i),z) for i,z in prof]
        e=[(s*i,-17.99,z) for i,z in prof]
        frame('bumper',t,e,(.85,1),[0,.01,.08,.66,.73,.74],s<0)
        M.face('fascia',e,[(i-.65,.5+z*8) for i,z in prof],s>0)
        # pilasters stepped at plinth and capital
        q=[];V=[]
        for z,d in [(-.13,0),(0,0),(.105,0),(.15,0),(.81,0),(.841,.012),(.914,.012),(.937,0),(.9975,0)]:
            q.append([(s*(.86+x),-17.5+y,z) for x,y in octagon(.10+d,.07+d,.024)[:-1]])
            V.append((z+.13)/1.1275)
        for j,(l,r) in enumerate(zip(q,q[1:])):
            for i in range(8):
                k=(i+1)%8
                if j==0 and i in [0,1,7]: continue
                if j==0 and i in [2,6]:
                    k0=1 if i==6 else 0
                    l=l.copy();r=r.copy()
                    l[i+k0]=(s*.864, l[i+k0][1], l[i+k0][2])
                    r[i+k0]=(s*.864, r[i+k0][1], r[i+k0][2])
                quad('column',[l[i],l[k],r[k],r[i]],.06 if i%2==0 else 0,V[j],.94 if i%2==0 else .11,V[j+1],s<0)
    # stepped gilded cove, crest below absolute height of the old headboard
    X=[-1.13,-1.113,-1.08]+[i*.06 for i in range(-17,18)]+[1.08,1.113,1.13]
    A=[]
    for x in X:
        r=float(P.crownheight(x))-.036*max(0,(abs(x)-1.08)/.05)**2
        f=.9975+.024*max(0,(abs(x)-1.08)/.05)**2
        A.append([(x,y,z) for y,z in [(-17.42,f),(-17.39,f+.03),(-17.39,.9975+r-.025),(-17.415,.9975+r),(-17.605,.9975+r),(-17.63,.9975+r-.025),(-17.63,f+.03),(-17.60,f)]])
    for j in range(len(A)-1):
        l=A[j];r=A[j+1]
        for i in range(8):
            k=(i+1)%8
            pts=[l[i],l[k],r[k],r[i]]
            if i in (1,5):
                M.face('arch',pts,[(.5+x/2.26,(z-.9975)/.6975) for x,y,z in pts])
            else:
                quad('gold',pts,.19 if i in (0,6,7) else .43,.5+X[j]/2.26,.86,.5+X[j+1]/2.26)
    for j in [0,-1]:
        M.face('gold',A[j],[(.5+3*(y+17.51),(z-.9975)*2.1) for x,y,z in A[j]],j==0)
def fittings():
    # cast hooks between timber and life rings, no floating bands
    for s,y in [(-1,-7.3),(1,-7.3),(-1,-14.1)]:
        def hoop(x,z,r,a):
            return [(s*(x+r*cos(t*pi/4)*sin(a)),y+r*sin(t*pi/4),z+r*cos(t*pi/4)*cos(a)) for t in range(8)]
        R=[hoop(*v) for v in [(2.794,1.645,.021,0),(2.752,1.66,.014,0),(2.704,1.66,.014,0),(2.679,1.668,.015,.34),(2.66,1.692,.017,1.34),(2.658,1.718,.023,pi/2),(2.658,1.734,.014,pi/2)]]
        loft('gold',R,line(8),[.1,.44,.72,.62,.29,.85,.97],s<0)
        M.face('gold',R[-1],[(.3+.17*cos(t*pi/4),.6+.17*sin(t*pi/4)) for t in range(8)],s<0)
    # Slim silver-grey scull in the vertical position of the old hanging bar.
    a=[(.87,.043,.021),(.899,.06,.03),(1.233,.052,.027),(1.339,.037,.026),(1.40,.022,.022),(2.22,.02,.02),(2.306,.027,.021),(2.333,.055,.022),(2.37,.048,.017)]
    R=[[(-2.70+xx*cos(t*pi/4),-11+yy*sin(t*pi/4),z) for t in range(8)] for z,yy,xx in a]
    for j in range(len(R)-1):
        name='post' if j<3 else 'rail' if j<5 else 'gold'
        for k in range(8):
            v=(k+1)%8
            quad(name,[R[j][k],R[j][v],R[j+1][v],R[j+1][k]],k/8,.010+j*.02 if j<3 else .27,(k+1)/8,.030+j*.02 if j<3 else .85)
    for j in [0,-1]:M.face('gold',R[j],[(.47+.4*cos(t*pi/4),.5+.3*sin(t*pi/4)) for t in range(8)],j==0)
    # bent iron cleat between rail post and scull
    pts=[(-2.80,-10.77),(-2.77,-10.826),(-2.738,-10.914),(-2.709,-10.984)]
    R=[[(x+.014*cos(t*pi/3),y,2.298+.015*sin(t*pi/3)) for t in range(6)] for x,y in pts]
    loft('gold',R,line(6),[.12,.67,.44,.79])
