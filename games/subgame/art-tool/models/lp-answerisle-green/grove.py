"""Continuous orchard surfaces in metres. Rings are indexed counter-clockwise around a shoot."""
from math import pi,sin,cos,atan2,sqrt
import numpy as np
import bpy,bmesh
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from paint import uv
tau=2*pi
def polar(a,r=1,h=0):return Vector((r*cos(a),r*sin(a),h))
up=Vector((0,0,1))
class Form:
    def __init__(self):
        self.v=[];self.faces=[]; self.charts=[]
    def add(self,co):
        self.v.append(Vector(co));return len(self.v)-1
    def f(self,key,idx,xy):
        if len(idx)==4:
            a,b,c,d=[self.v[i] for i in idx]
            if (a-c).length>(d-b).length:
                idx=idx[1:]+idx[:1];xy=xy[1:]+xy[:1]
            self.f(key,idx[:3],xy[:3])
            self.f(key,[idx[j] for j in (0,2,3)],[xy[j] for j in (0,2,3)])
        else:
            self.faces.append(idx); self.charts.append((key,xy))
    def tube(self,key,lo,hi,y0=-1,y1=1,shift=0):
        n=len(lo);assert n==len(hi)
        for j in range(n):
            k=(j+1)%n
            a=(j+shift)%n*2/n-1;b=a+2/n
            self.f(key,[lo[j],lo[k],hi[k],hi[j]],[(a,y0),(b,y0),(b,y1),(a,y1)])
    def band(self,key,lo,hi,r0,r1,a0=0,a1=None,turn=0):
        n,m=len(lo),len(hi)
        if a1==None:a1=a0
        def d(j,N,r,offset):
            a=tau*j/N+offset+turn
            return r*cos(a),r*sin(a)
        i=j=0
        while i<n or j<m:
            p=(i+1)*m; q=(j+1)*n
            idx=[lo[i%n]];xy=[d(i,n,r0,a0)]
            if p<=q:idx.append(lo[(i+1)%n]);xy.append(d(i+1,n,r0,a0))
            if q<=p:idx.append(hi[(j+1)%m]);xy.append(d(j+1,m,r1,a1))
            idx.append(hi[j%m]);xy.append(d(j,m,r1,a1))
            self.f(key,idx,xy)
            i+=p<=q;j+=q<=p
    def close(self,key,lo,p,r=1,a=0):
        n=len(lo)
        for j in range(n):
            self.f(key,[lo[j],lo[(j+1)%n],p],[(r*cos(tau*k/n+a),r*sin(tau*k/n+a)) for k in [j,j+1]]+[(0,0)])
    def align(self,lo,hi):
        def dist(r):
            return sum((self.v[i]-self.v[j]).length_squared for i,j in zip(lo,r))
        return min([hi[i:]+hi[:i] for i in range(len(hi))],key=dist)
    def ring(self,loc,rad,n,offset=0,normal=up,aspect=1):
        rot=up.rotation_difference(Vector(normal).normalized())
        return [self.add(Vector(loc)+rot @ (polar(offset+tau*i/n,rad)*Vector((1,aspect,1)))) for i in range(n)]
    def split3(self,lo,c,start=0):
        n=len(lo);h=n//3;assert n%3==0
        ix=self.add(c)
        return [[lo[(j*h+k+start)%n] for k in range(h+1)]+[ix] for j in range(3)]
    def split(self,lo,a,b):
        lo=lo[a:]+lo[:a]
        return lo[:b+1],lo[b:]+[lo[0]]
    def relax(self,start,finish,weight,iterations=1):
        adj={i:set() for i in range(start,finish)}
        for t in self.faces:
            for i in t:
                if i in adj:adj[i].update(t)
        for j in range(iterations):
            w=self.v.copy()
            for i in adj:
                adj[i].discard(i)
                if adj[i]:
                    self.v[i]=w[i].lerp(sum((w[k] for k in adj[i]),Vector())/len(adj[i]),weight)
    def fit(self,ref):
        a,b=ref.min(0),ref.max(0)
        p=np.array(self.v)
        self.v=list(map(Vector,(p-p.min(0))/np.ptp(p,axis=0)*(b-a)+a))
    def finish(self,name):
        mesh=bpy.data.meshes.new('soft')
        mesh.from_pydata(self.v,[],self.faces)
        layer=mesh.uv_layers.new(name='UVMap')
        self.charts=unwrap(self.v,self.faces,self.charts)
        layer.data.foreach_set('uv',np.array([uv(key,x,y) for key,xy in self.charts for x,y in xy],'f').ravel())
        bm=bmesh.new(); bm.from_mesh(mesh)
        bad=[e for e in bm.edges if not e.is_manifold]
        assert not bad,(name,len(bad))
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
        self.v=fair(self.v,[list(v.index for v in f.verts) for f in bm.faces])
        for v in bm.verts:v.co=self.v[v.index]
        bm.normal_update()
        bm.to_mesh(mesh);bm.free()
        mesh.update()
        mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),bool))
        obj=bpy.data.objects.new('soft',mesh);bpy.context.collection.objects.link(obj)
        hits=overlaps(self.v,self.faces)
        print(name,len(self.faces),'triangles',len(hits),'crossings',hits[:8])
        if hits:
            for a,b in hits[:3]:print('   ',self.faces[a],self.faces[b],self.charts[a][0],self.charts[b][0])
        return obj

def overlaps(verts,faces):
    tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
    return [(i,j) for i,j in tree.overlap(tree) if i<j and not set(faces[i]).intersection(faces[j])]

def crown(F,season,kind):
    bush=kind=='bush'; fruit=kind=='fruit'
    s='4' if fruit else str(season)
    # Five lower pillows wrap the central crown, each with a different pitch.
    phi=-1.54
    if bush:
        heights=[1.57,1.58,1.68,1.53,1.48]; offset=Vector((-.045,.074,0))
        zTop=2.0; lift=.46
    elif fruit:
        heights=[1.58,1.62,1.72,1.56,1.62];offset=Vector((.02,.06,0))
        zTop=2.02;lift=.598
    else:
        heights=[1.858,1.566,1.851,1.68,1.742];offset=Vector((.094,.051,0))
        zTop=2.226;lift=.659
    top=[];bt=[];sides=[]
    def ang(k):return phi+(k-1.5)*tau/15
    for k in range(15):
        a=ang(k);i=k//3
        z=(heights[i-1]+heights[i])*.5 if k%3==0 else heights[i]
        top.append(F.add(polar(a,.517+.034*(k%3==0),zTop+(z-1.6)*.49-.05*(k%3==0)-.202)+offset*.62))
        bt.append(F.add(polar(a,.612+.036*(k%3!=0),1.32+.32*(z-1.52)+.027*(k%3==0))))
        if k%3==0:sides.append(F.add(polar(a,.819,z+.083)))
    puff=[]
    for i,H in enumerate(heights):
        puff.append(len(F.v))
        a=phi+i*tau/5;N=polar(a);U=polar(a+pi/2)
        outer=[sides[(i+1)%5]]+[top[(3*i+3-j)%15] for j in range(4)]+[sides[i]]+[bt[(3*i+j)%15] for j in range(4)]
        key='flora'+s if bush else ('a' if i in [0,2] else 'b')+s
        prev=outer;r0=1;prevang=0
        lean=[.128,-.118,.105,.084,.10][i]* (.61 if bush or fruit else 1.)
        rz=.434 if bush else .443 if fruit else [.51,.435,.503,.442,.544][i]
        w=[.49,.473,.452,.51,.504][i]
        for j,(dr,dx,dy,dz,slant,twist,R) in enumerate([(.782,1.02,1.,.014,-.082,-.01,.743),(.985,.893,.828,.052,-.076,.066,.477),(1.083,.52,.485,.103,-.048,.006,.262)]):
            if (bush or fruit or i in [2,3]) and j==2:continue
            ring=[]
            for k in range(10):
                t=k*tau/10+twist
                c,d=cos(t),sin(t)
                lobe=1+.032*cos(t*5-.35*i)+.042*sin(i*9+k*2+j*.3)
                z=H+dz+d*dy*rz*lobe+lean*c*dx+.048*max(0,-d)
                rad=dr+d*slant+.029*cos(t*5-.35*i)+.025*sin(i*5+1)
                pt=N*rad+U*(w*c*dx*lobe)+up*z
                ring.append(F.add(pt))
            F.band(key,prev,ring,r0,R,prevang,twist)
            prev=ring;prevang=twist;r0=R
        pole=F.add(N*(1.107+.036*sin(i*13))+up*(H+.137)+U*lean*.53)
        F.close(key,prev,pole,r0,prevang)
    puff.append(len(F.v))
    # Crown lip and whorl
    key='tuft'+s if bush else 'cap'+s
    prev=top;r0=1;prevang=ang(0)
    shape=[(15,.719,.252,.674,.015),(10,.503,.767,.372,.018)] if bush or fruit else [(15,.688,.141,.761,.013),(13,.652,.534,.543,.003),(9,.379,.864,.289,.017)]
    for j,(n,rad,z,rr,twist) in enumerate(shape):
        ring=[]
        for k in range(n):
            a=ang(0)+k*tau/n+twist
            fac=1+(.072*cos(5*a+.43)+.032*sin(3*a))*(1.-.4*j)
            ring.append(F.add(polar(a,rad*fac,zTop+lift*z+.037*sin(a*3-.4)+.048*cos(a-.8))+offset))
        F.band(key,prev,ring,r0,rr,prevang,ang(0)+twist)
        prev=ring;prevang=ang(0)+twist;r0=rr
    F.close(key,prev,F.add(offset+Vector((.022,.032,zTop+lift+.024))),r0,prevang)
    F.relax(0,len(F.v),.41 if bush or fruit else .338,2)
    for vi,P in enumerate(F.v):
        x,y,z=P
        if bush or fruit:
            # Low thicket, round fruit-tree crown
            center=Vector((0,0,1.693 if bush else 1.745))
            shape=Vector((1.12,1.02,.701 if bush else .819))
            Q=P-center
            weight=.57 if bush else .83
            Q=Q.lerp(Q/sqrt(sum((a/b)**2 for a,b in zip(Q,shape))),weight)
            point=center+Q
            if bush:
                point.z+=.032*point.x
                point.z=max(point.z,1.044)
            F.v[vi]=point
        else:
            F.v[vi].x+=.076*max(0,z-2.0)
            # give the top and side cushions a scalloped, wind swept silhouette
            a=atan2(y,x)
            if vi>=len(F.v)-38:
                P.x+=.053*sin(a*5)*x
                P.y+=.054*sin(a*5)*y
                P.z+=.041*(x+.27*y)+.016*sin(4*a)
            elif vi>34:
                P.z+=.026*sin(12*a+.5)+.061*x*max(z-1.5,0)
            P.x-=.098*max(0,1-abs(z-2.22)*2.)*max(0,-x)
            P.z+=.091*max(0,-x)*max(0,1-abs(z-2.13)*1.7)
            F.v[vi].z=1.21+(P.z-1.21)*1.029
    F.relax(0,len(F.v),.28 if bush or fruit else .197,1)
    if kind=='leaf':
        # Round the shoulders and underside of the crown. Retain slight
        # scallops in the outline where the painted leaves turn over.
        for i,H in enumerate(heights):
            a=phi+i*tau/5;N=polar(a);U=polar(a+pi/2)
            C=N*.625+up*(H+.054)+U*([.09,.014,-.067,.025,-.022][i])
            for j in range(puff[i],puff[i+1]):
                P=F.v[j]; D=P-C
                x=D.dot(U);z=D.z
                ang=atan2(z,x)
                length=sqrt((D.dot(N)/.551)**2+(x/.556)**2+((z-.17*x)/[.434,.391,.492,.437,.49][i])**2)
                P=C+D.lerp(D/length,.79)
                if j<puff[i]+20:
                    P.z+=.034*cos(5*ang-.5*i)+.023*max(-1,-sin(ang))
                P.z+=.035*sin(2.6*a+4.2*P.x)
                F.v[j]=P
        C=Vector((.131,.021,2.314))
        for j in range(puff[-1],len(F.v)):
            P=F.v[j];D=P-C
            D.x-=.176*D.z
            length=sqrt((D.x/.723)**2+(D.y/.711)**2+((D.z-.068*D.x)/.555)**2)
            D=D.lerp(D/length,.845)
            D.x+=.152*D.z
            D.z+=.024*cos(5*atan2(D.y,D.x))*min(1.,D.xy.length/.61)
            F.v[j]=C+D
        F.relax(0,len(F.v),.114)
    if bush:
        F.close('u'+str(3+season),bt,F.add((0,0,1.216)))
    elif fruit:
        return bt
    else:
        return F.split3(bt,(0,0,1.423),6)
def stem(F,style):
    # Raised flutes taper continuously from the six toe ridges to the fork.
    rings=[]; low=style in ('fruit','pine')
    profile=[(-.26,.302,.202,0,0,.0,-1),(.006,.477,.251,.008,0,.0,-.54),(.129,.292,.193,.016,-.013,.03,-.22),
             (.387,.196,.15,-.035,-.02,.172,.11),(.674,.175,.15,-.077,.014,.26,.516),(.89,.194,.173,-.021,.016,.0,1.)]
    if low:profile.pop(3)
    for j,(z,ra,rb,x,y,tw,V) in enumerate(profile):
        ring=[]
        for k in range(12):
            a=pi/2+tau*k/12+tw
            r=(rb if k%2==1 else ra)*(1+.124*sin(3.36*k+.33)*max(.34,1-z*2))
            ring.append(F.add(Vector((x,y,0))+polar(a,r,z+.028*cos(a*3+.2)*sin(pi*j/(len(profile)-1)))))
        if style=='fruit':V=-1+(z+.26)*1.236
        if style=='pine' and j==len(profile)-1:V=.719
        if j:F.tube('wood',rings[-1],ring,w,V)
        else:F.close('u8',ring,F.add((0,0,z)))
        rings.append(ring);w=V
    F.rootrings=rings[:3]
    return rings[-1]

def summer(F,s):
    rings=crown(F,s,'leaf')
    top=stem(F,'leaf')
    forks=F.split3(top,(-.016,.002,.967),2)
    # Parent sectors facing left, right, back. The reverse set opens in the canopy.
    first=len(F.v)
    for i,(lo,hi) in enumerate(zip(forks,[rings[1],rings[2],rings[0]])):
        dx=(-1,1,0)[i]
        if dx:
            path=[((dx*.204-.011,-.076,1.016),.112,(dx*.74,-.27,.66)),
                  ((dx*.359,-.16,1.126),.093,(dx*.58,-.135,.787)),
                  ((dx*.396,-.171,1.308),.077,(dx*.11,0,1))]
        else:
            path=[((.046,.128,1.026),.132,(.32,.45,.885)),((.12,.237,1.221),.103,(.18,.45,1.)),((.04,.337,1.354),.103,(-.16,0,1))]
        for j,(pt,r,n) in enumerate(path):
            ring=F.align(lo,F.ring(pt,r,6,pi/2,n))
            F.tube('arm',lo,ring,-1+2*j/3,-1+2*(j+1)/3)
            lo=ring
        hi=F.align(lo,hi)
        F.band('u'+str(s),hi,lo,1,.41)
    F.relax(first-13,len(F.v),.345)
def orchard(F):
    bt=crown(F,1,'fruit')
    base=stem(F,'fruit')
    a=F.ring((.034,.026,1.105),.149,12,pi/2)
    b=F.ring((.075,.006,1.358),.238,12,pi/2)
    F.tube('wood',base,a,-1+1.15*1.236,.73);F.tube('wood',a,b,.73,1)
    F.band('u7',F.align(b,bt),b,1,.42)

def form(name,ref):
    F=Form()
    if name.startswith('bush'):crown(F,int(name[-1]),'bush')
    elif name=='fruit':orchard(F)
    elif name.startswith('pine'):pine(F,int(name[-1]))
    elif name=='leaf3':winter(F)
    else:summer(F,int(name[-1]))
    # Keep full buried length in the deliverable.
    F.fit(ref)
    if not name.startswith('bush'):
        # Keep the widest part of every buttress at the soil plane.
        for k,vi in enumerate(F.rootrings[1]):
            F.v[vi].z=-.014+.004*sin(4*k)
        for k,vi in enumerate(F.rootrings[2]):
            F.v[vi].z=(.089 if name=='fruit' else .139)+.014*cos(k*2.3)
    return F.finish(name)

def split_shoot(F,root,theta):
    # Split an even section in half, inserting the saddle edge shared by both shoots.
    c=sum((F.v[k] for k in root),Vector())/len(root)
    def p(i):return F.v[root[i%len(root)]]-c
    mid=max(range(len(root)),key=lambda i:p(i).dot(polar(theta)))
    if len(root)==12:
        a,b=F.split(root,mid-2,4)
        return a,b
    if len(root)==6:return F.split(root,(mid-1)%6,3)
    assert len(root)==4
    a,b=F.split(root,mid-1,2)
    pt=F.add(c+up*.046)
    return a+[pt],b+[pt]

def join(F,lo,hi,key,v0,v1):
    if len(lo)==len(hi):
        hi=F.align(lo,hi);F.tube(key,lo,hi,v0,v1);return hi
    a=(F.v[lo[0]]-sum((F.v[i] for i in lo),Vector())/len(lo)).normalized()
    c=sum((F.v[i] for i in hi),Vector())/len(hi)
    k=max(range(len(hi)),key=lambda i:(F.v[hi[i]]-c).dot(a))
    hi=hi[k:]+hi[:k]; n=len(lo);m=len(hi)
    i=j=0
    while i<n or j<m:
        p=(i+1)*m;q=(j+1)*n
        idx=[lo[i%n]];xy=[(i*2/n-1,v0)]
        if p<=q:idx.append(lo[(i+1)%n]);xy.append(((i+1)*2/n-1,v0))
        if p>=q:idx.append(hi[(j+1)%m]);xy.append(((j+1)*2/m-1,v1))
        idx.append(hi[j%m]);xy.append((j*2/m-1,v1))
        F.f(key,idx,xy)
        i+=p<=q;j+=q<=p
    return hi

def pine_pad(F,stem,index,win):
    # Whorled branch tips with upturned outer lobes and a pressed snow lip.
    cx,cy,h,w,deep,height,tilt=[
        (.555,-.22,1.473,.502,.472,.208,.091),
        (-.503,-.202,1.895,.707,.63,.235,-.062),
        (.48,.143,2.332,.498,.516,.228,.145),
        (-.09,-.042,2.823,.548,.512,.244,-.076)][index]
    key='frost3' if win else 'fir3'
    start=index*1.32
    n=16 if index!=1 else 18
    def ring(N,rad,z,textureangle,amount):
        ri=[]
        for j in range(N):
            a=j*tau/N+start+textureangle
            fl=cos(a*3-index*2)*.094+.037*sin(a*5+index)
            tip=(1 if j%2 else -1)*amount
            rr=rad*(1+fl+tip)
            x=w*rr*cos(a); y=deep*rr*sin(a)
            if index==1 and x>0:x*=1-.31*(.99+sin(a)*.88)*rad
            if index==2 and x<0:x*=1-.188*(1.-sin(a)*.72)*rad
            lift=.034*cos(3*a-index*2)+.026*sin(5*a+index)
            v=h+height*z+tilt*x-.057*y+rad*(lift-tip*.287)
            ri.append(F.add((cx+x,cy+y,v)))
        return ri
    prev=ring(n,1.,-.18,0,.088)
    # underside spans the fused cuff at each tip
    ang=atan2(F.v[prev[0]].y-cy,F.v[prev[0]].x-cx)
    cen=sum((F.v[i] for i in stem),Vector())/len(stem)
    k=max(range(len(stem)),key=lambda j:(F.v[stem[j]]-cen).dot(polar(ang)))
    stem=stem[k:]+stem[:k]
    F.band('shade3',prev,stem,1,.14,start)
    r0=1.;a0=start
    desc=[(n,.79,.49,.677,.054,.055),(8,.452,.897,.337,.018,.04)]
    if win:desc=[(n,.9,.342,.803,.033,.081),(n,.754,.742,.568,-.012,.053),(8,.37,1.1,.284,.017,.024)]
    for N,R,z,r,angle,amount in desc:
        row=ring(N,R,z,angle,amount)
        F.band(key,prev,row,r0,r,a0,start+angle)
        prev=row;r0=r;a0=start+angle
    F.close(key,prev,F.add((cx-.03,cy+.03,h+height*(1.235 if win else 1.093))),r0,a0)

def pine(F,win):
    base=stem(F,'pine')
    first=len(F.v)
    ring=join(F,base,F.ring((.045,.042,1.083),.132,8,pi/2),'wood',.719,1)
    # trunk slaloms through three forks. Each lateral turns up into a flattened bough.
    arms=[]
    for i,(sign,ys,baseH) in enumerate([(1,-.17,1.083),(-1,-.14,1.526),(1,.13,1.98)]):
        if i==0:a,b=F.split(ring,4,3)
        elif i==1:a,b=split_shoot(F,ring,3.58)
        else:a,b=split_shoot(F,ring,.15)
        px=[.455,-.382,.344][i]; pz=[1.32,1.72,2.148][i]
        r=[.073,.066,.053][i]
        mid=(px*.694,ys*.85,pz-.104)
        elbow=join(F,a,F.ring(mid,r,4,.64,(sign*.8,-.22,.62)),'arm',-1,.17)
        arms.append(join(F,elbow,F.ring((px,ys,pz),r*1.15,5,1.16),'arm',.17,1))
        pp,qq=[
            ((-.143,.091,1.296),(-.1,.028,1.526)),
            ((.137,.189,1.754),(.111,.118,1.98)),
            ((-.143,-.084,2.236),(-.061,-.016,2.648))][i]
        mid=join(F,b,F.ring(pp,.108-.015*i,6 if i==0 else 4,pi/2),'bark',-1,-.12)
        r=6 if i==0 else 4 if i==1 else 6
        if i==2:
            mid=join(F,mid,F.ring((-.169,-.055,2.426),.066,5,pi/2),'bark',-.12,.4)
        ring=join(F,mid,F.ring(qq,.105-.016*i,r,pi/2),'bark',.4 if i==2 else -.12,1)
    arms.append(ring)
    F.relax(first-12,len(F.v)-6,.335)
    for i,arm in enumerate(arms):pine_pad(F,arm,i,win)

def snowpad(F,lo,center,w,angle):
    # A small overhang with a cool underside and a rounded, uneven crest
    prev=None
    for n,r,z in [(8,1.,-.076),(6,.747,.376)]:
        ring=[]
        for j in range(n):
            a=j*tau/n+angle
            R=r*(1+.113*sin(a*3+angle)+.092*cos(a*4-angle))
            x=cos(a)*R
            ring.append(F.add(Vector(center)+Vector((x,.828*sin(a)*R,z+.092*cos(3*a)+x*.117*sin(angle)-.052*sin(a)))*w))
        if prev is None:
            vec0=sum((F.v[k] for k in lo),Vector())/len(lo)
            k=max(range(len(lo)),key=lambda i:(F.v[lo[i]]-vec0).dot(polar(angle)))
            F.band('ice',ring,lo[k:]+lo[:k],1,.22,angle)
        else:F.band('snow',prev,ring,1,.58,angle)
        prev=ring
    F.close('snow',ring,F.add(Vector(center)+up*w*.62),.58,angle)

def winter(F):
    base=stem(F,'winter')
    start=len(F.v)
    forks=F.split3(base,(-.02,.003,1.002),2)
    tips=[]
    def cap(lo,x,y,z,w,angle):
        end=join(F,lo,F.ring((x,y,z-w*.41),w*.22,4,angle),'twig',-.174,1.)
        tips.append((end,(x,y,z),w,angle))
    def bud(lo,mid,end,r=.021):
        row=join(F,lo,F.ring(mid,r,4,.2,(Vector(end)-Vector(mid))),'twig',-.49,.6)
        F.close('u9',row,F.add(end))
    for i,side in enumerate([-1,1]):
        x=side
        v=.014 if i else -.018
        z=.044 if i else 0.
        lo=forks[i]
        path=[((.213*x-.014,v,1.073),.115,(.682*x,-.158,.784)),
              ((.382*x,v*1.5,1.228+z),.089,(.725*x,0,.72)),
              ((.457*x,v*1.7,1.359+z),.082,(.206*x,0,.94))]
        for j,(pt,r,n) in enumerate(path):
            lo=join(F,lo,F.ring(pt,r,6,pi/2,n),'arm',-1+j*.57,-.43+j*.57)
        front,limb=split_shoot(F,lo,-1.57)
        a=join(F,front,F.ring((x*.4,-.173,1.449+z),.048,4,.85,(-.43*x,-.65,.74)),'twig',-1,-.174)
        cap(a,x*(.362 if i else .327),-.232,1.596+z,.182 if i else .156,1.58+i*1.96)
        b=join(F,limb,F.ring((x*.486,v+.038,1.601+z),.068,6,.016),'leader',-1,.49)
        outer,inner=split_shoot(F,b,0 if i else pi)
        c=join(F,outer,F.ring((x*.641,v+.021,1.735+z),.053,4,.7,(x*.75,0,.67)),'twig',-1,-.174)
        twig,shoot=split_shoot(F,c,.15 if i else pi)
        bud(twig,(x*.797,v-.012,1.788+z),(x*.884,v+.014,1.917+z))
        cap(shoot,x*.695,v+.067,1.99+z,.209 if i else .23,2.67+i*1.2)
        d=join(F,inner,F.ring((x*.345,.092 if not i else .175,1.866),.046,4,.64,(-x*.34,.08,1.)),'twig',-1,-.174)
        twig,shoot=split_shoot(F,d,-pi*.5)
        bud(twig,(x*.411,-.016,1.952),(x*.469,-.018,2.062),.019)
        cap(shoot,x*(.291 if not i else .348),.125 if not i else .178,2.201 if not i else 2.102,.224 if not i else .18,5.1+i*2.78)
    b=forks[-1]
    for j,(x,y,z,r) in enumerate([(-.002,.166,1.142,.094),(.092,.192,1.35,.084),(.018,.116,1.534,.08),(-.047,.072,1.729,.059)]):
        b=join(F,b,F.ring((x,y,z),r,6,pi/2),'leader',-1+j*.5,-.5+j*.5)
    twig,shoot=split_shoot(F,b,-2.1)
    bud(twig,(-.147,-.064,1.829),(-.202,-.072,1.995),.033)
    d=join(F,shoot,F.ring((.081,.046,1.863),.044,4,.66),'twig',-1,-.174)
    cap(d,.063,-.05,2.022,.175,.236)
    F.relax(start-12,len(F.v),.207)
    for desc in tips:snowpad(F,*desc)

def fair(verts,faces):
    # A few local dihedral-energy steps to open up very tight folds,
    # limiting displacement by the incident edge lengths. No topology change.
    pos=np.array(verts); g=np.array(faces,dtype=int)
    pairs={}
    for j,row in enumerate(faces):
        for l in range(3):pairs[row[l],row[(l+1)%3]]=j
    pair=np.array([(i,pairs[b,a]) for (a,b),i in pairs.items()])
    edges=np.array(list(pairs.keys()))
    norm=lambda v: np.linalg.norm(v,axis=1)
    initial=pos.copy()
    radius=np.full(len(pos),np.inf)
    np.minimum.at(radius,edges[:,0],norm(pos[edges[:,0]]-pos[edges[:,1]]))
    for _ in range(30):
        a,b,c=pos[g].transpose(1,0,2)
        u=b-a; v=c-a
        n=np.cross(u,v); area=norm(n)[:,None];n/=area
        A=n[pair[:,0]];B=n[pair[:,1]]
        co=(A*B).sum(1)
        # The transient gradient vanishes below the chosen crease threshold.
        w=np.clip(-.29-co,0.,1.)
        if max(w)<.002:break
        dn=np.zeros_like(n)
        np.add.at(dn,pair[:,0],(B-co[:,None]*A)*w[:,None])
        db=np.cross(v,dn)/area;dc=np.cross(dn,u)/area
        grad=np.zeros_like(pos)
        for j,s in enumerate([-db-dc,db,dc]): np.add.at(grad,g[:,j],s)
        step=grad * np.minimum(radius*radius*.079,radius*.037/np.maximum(1e-10,norm(grad)))[:,None]
        pos+=step
        diff=pos-initial
        pos=initial+diff*np.minimum(1.,radius*.294/np.maximum(1e-9,norm(diff)))[:,None]
    pos=(pos-pos.min(0))/np.ptp(pos,axis=0)*np.ptp(initial,axis=0)+initial.min(0)
    return list(map(Vector,pos))

def unwrap(verts,faces,charts):
    # Minimize angle distortion of every lobe independently. Boundary points
    # slide slightly along the chart rim to follow the actual edge lengths.
    out=list(charts)
    group={}
    for i,(key,xy) in enumerate(charts):
        if key[:-1] in ['a','b','cap','flora','tuft','fir','frost','snow']:
            group.setdefault(key,[]).append(i)
    for key,ix in group.items():
        ids={};ref=[];vtx=[]
        for i in ix:
            f=[]
            for v,pt in zip(faces[i],charts[i][1]):
                k=(v,round(pt[0],5),round(pt[1],5))
                if k not in ids:
                    ids[k]=len(ids);ref.append(pt);vtx.append(verts[v])
                f.append(ids[k])
        tri=np.array([[ids[v,round(pt[0],5),round(pt[1],5)] for v,pt in zip(faces[i],charts[i][1])] for i in ix])
        ref=np.asarray(ref);xyz=np.asarray(vtx)
        # Discrete Dirichlet energy on the 3D triangles
        H=np.zeros((len(ids),len(ids)))
        for j in range(3):
            a,b,c=tri[:,j],tri[:,(j+1)%3],tri[:,(j+2)%3]
            u=xyz[b]-xyz[a];v=xyz[c]-xyz[a]
            wt=np.maximum(-.20,(u*v).sum(1)/np.linalg.norm(np.cross(u,v),axis=1))
            np.add.at(H,(b,c),-wt);np.add.at(H,(c,b),-wt)
            np.add.at(H,(b,b),wt);np.add.at(H,(c,c),wt)
        rim=np.linalg.norm(ref,axis=1)>.995
        B=ref.copy()
        for j in range(6):
            W=np.where(rim,6.,.34)
            B=np.linalg.solve(H+np.diag(W),np.where(rim[:,None],B,ref)*W[:,None])
            B[rim]/=np.linalg.norm(B[rim],axis=1)[:,None]
            B[rim]=.72*B[rim]+.28*ref[rim]
            B[rim]/=np.linalg.norm(B[rim],axis=1)[:,None]
        def determinant(X):
            a,b,c=X[tri].transpose(1,0,2)
            return (b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0])
        while (determinant(B)*determinant(ref)<.16*determinant(ref)**2).any():B=.5*(ref+B)
        for i,points in zip(ix,B[tri]*.828+ref[tri]*.172):
            out[i]=(key,points)
    return out
