"""Hand lofted control rings and continuous branching topology."""
import numpy as np, math, bpy, bmesh, rose
from math import pi, sin, cos, atan2
from mathutils import Vector
from collections import Counter
from rig import bind
V=Vector
def unit(v):return V(v).normalized()
def mix(a,b,t):return a*(1-t)+b*t
def skin(a,b,t):
    return {k:w for k,w in [(a,1-t),(b,t)] if w>.0001}

class Model:
    def __init__(self,name):
        self.name=name
        self.p=[];self.w=[];self.f=[];self.uv=[];self.idx=[];self.mat=[]
        self.charts={};self.names=[];self.sprouts={}
    def v(self,co,w='body'):
        self.p.append(V(co));self.w.append({w:1} if isinstance(w,str) else w)
        return len(self.p)-1
    def chart(self,name,w,h):
        self.current=name
        if name not in self.charts:self.names.append(name)
        self.charts[name]=(w,h)
    def face(self,ids,uv,mat=0):
        if len(ids)==4:
            a,b,c,d=[self.p[i] for i in ids]
            if (d-b).length < (a-c).length-.0001:
                ids=ids[1:]+ids[:1];uv=uv[1:]+uv[:1]
            self.face(ids[:3],uv[:3],mat)
            self.face([ids[2],ids[3],ids[0]],[uv[2],uv[3],uv[0]],mat)
            return
        assert len(ids)==3
        self.f.append(tuple(ids));self.uv.append(uv);self.mat.append(mat);self.idx.append(self.names.index(self.current))
    def bridge(self,a,b,y0,y1,skip=(),mat=0):
        """Stitch two increasing ring parameterizations including their seam."""
        i=j=0
        m=len(a);n=len(b)
        while i<m or j<n:
            k=(i+1)/m;l=(j+1)/n
            ids=[a[i%m]];uv=[(i/m,y0)]
            old=i
            if k<=l+1e-6:
                ids.append(a[(i+1)%m]);uv.append((k,y0));i+=1
            if l<=k+1e-6:
                ids.append(b[(j+1)%n]);uv.append((l,y1));j+=1
            ids.append(b[(j-int(l<=k+1e-6))%n]);uv.append(((j-int(l<=k+1e-6))/n,y1))
            if old not in skip:self.face(ids,uv,mat)
    def end(self,a,i,y,dy=0,mat=0):
        for j in range(len(a)):
            u=j/len(a);v=(j+1)/len(a)
            self.face([a[j],a[(j+1)%len(a)],i],[(u,y),(v,y),((u+v)/2,y+dy)],mat)
    def make(self,arm):
        me=bpy.data.meshes.new(self.name)
        me.from_pydata(self.p,[],self.f);me.update()
        o=bpy.data.objects.new(self.name,me);bpy.context.collection.objects.link(o)
        uv=me.uv_layers.new(name='Gouache')
        uv.data.foreach_set('uv',np.array(self.uv,'f').ravel())
        attr=me.attributes.new('cloth','INT','FACE')
        attr.data.foreach_set('value',np.array(self.idx,dtype='i'))
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(me);bm.free();me.update()
        for i,p in enumerate(me.polygons):
            p.use_smooth=True
            p.material_index=self.mat[i]
        for b in arm.data.bones:
            vg=o.vertex_groups.new(name=b.name)
            for i,d in enumerate(self.w):
                if b.name in d:vg.add([i],d[b.name],'REPLACE')
        bind(o,arm);self.o=o
        print(self.name,len(self.f),len(self.p),len(self.charts),Counter([self.names[i].split('_')[0] for i in self.idx]))
        return o
    def ring(self,C,U,W,n,weight='body',phase=0,tw=0,shape=1):
        def soft(a):
            return math.copysign(abs(a)**shape,a)
        loop=[]
        for j in range(n):
            a=j*2*pi/n+phase
            val=1+.10*cos(a*3+tw) if tw else 1
            loop.append(self.v(V(C)+(soft(cos(a))*V(U)+soft(sin(a))*V(W))*val,weight))
        return loop

def bud(m):
    # The angular stations are positioned to frame the eight limb sockets.
    theta=[0,.158,.33,.513,.712,.914,1.12,1.35,1.59,1.846,2.10,2.356,2.624,2.88,pi]
    zrows=[.295,.383,.516,.676,.848,1.024,1.205,1.384,1.507]
    rx=[.295,.50,.625,.69,.746,.778,.74,.662,.559]
    ry=[.32,.537,.65,.71,.771,.767,.725,.64,.534]
    grid=[]
    for r,z in enumerate(zrows):
        row=[]
        for j in range(28):
            a=theta[j] if j<=14 else 2*pi-theta[28-j]
            t=cos(a)
            petal=max(0,(r-4)/6)
            ridge=cos(7*a-4*petal+.3*sin(a*3))
            lobe=1+(.026+.049*petal)*ridge+.021*sin(3*a+2*r)
            if t>.68 and r>=3 and r<9:lobe=mix(lobe,1,.8)
            if r>=5:lobe=mix(lobe,1,.69)
            h=z+.017*sin(3*a+1.74*r)+petal*.008*ridge
            x=rx[r]*sin(a)*lobe
            y=-ry[r]*t*lobe-.039+.104*petal
            if r in [2,3,4] and 6<=min(j,28-j)<=12:
                y=mix(y,(-.398+(min(j,28-j)-6)*.161),.80)
            amt=[.86,.87,.91,.93,.95,.98,1,1,1,1,1][r]
            if t>.55:amt=mix(amt,1,(t-.55)*1.6)
            row.append(m.v((x,y,h),skin('root','body',amt)))
        grid.append(row)
    m.chart('woven',641,155)
    for r in range(5):
        skip=[]
        for i,j,lo,hi in [(0,4,5,8),(4,6,3,5),(6,12,2,4)]:
            if lo<=r<hi:
                skip+=list(range(i,j))+list(range(28-j,28-i))
        a,b=grid[r],grid[r+1]
        # Hide the seam behind a leg. Reduce the underside to 14 stations.
        a=a[6:]+a[:6];b=b[6:]+b[:6]
        if r==0:a=a[::2]
        m.bridge(a,b,.078+.184*r,.078+.184*(r+1),[(x-6)%28 for x in skip])
    m.end((grid[0][6:]+grid[0][:6])[::2],m.v((0,-.035,.246),skin('root','body',.84)),.078,-.078)
    rose.cap(m,grid)
    def hole(s,i,j,r,t):
        return [grid[y][s*x] for x,y in ([(a,r) for a in range(i,j)]+[(j,b) for b in range(r,t)]+[(a,t) for a in range(j,i,-1)]+[(i,b) for b in range(t,r,-1)])]
    for s,l in [(-1,'L'),(1,'R')]:
        for k in range(3):
            legs(m,s,l,k,hole(s,6+2*k,8+2*k,2,4))
        arms(m,s,l,hole(s,4,6,3,5))
        eyes(m,s,l,hole(s,0,4,5,8))
    trim(m)

def trim(m):
    # interior grid points of open sockets are not part of the surface
    used=sorted(set(j for f in m.f for j in f))
    ids={v:i for i,v in enumerate(used)}
    m.f=[tuple(ids[v] for v in f) for f in m.f]
    m.p=[m.p[i] for i in used];m.w=[m.w[i] for i in used]

def sprout(m,base,name,axis,bend,leaf=False):
    c=sum([m.p[i] for i in base],V())/len(base)
    # keep a thorn and its base in the same skin
    w={}
    for j in base:
        for b,q in m.w[j].items():w[b]=w.get(b,0)+q*.25
    chart=('leaf_' if leaf else 'thorn_')+name
    # Recover the UV of each lip from the stem it branches from.
    parent=('twist_' if len(name)==3 else 'sleeve_')+name[:-1]
    prior={}
    for tri,uv,t in zip(m.f,m.uv,m.idx):
        if m.names[t]==parent:
            for i,st in zip(tri,uv):
                if i in base:prior[i]=st
    m.sprouts[chart]=(parent,np.array([prior[i] for i in base]))
    m.chart(chart,42 if leaf else 41,44 if leaf else 33)
    if not leaf:
        # Hexagonal collar and a short blunted, upswept tip. The base
        # stays wine-coloured where it grows out of the stem.
        d=unit(axis)
        delta=m.p[base[0]]-c
        u=unit(delta-d*delta.dot(d))
        v=unit(d.cross(u))
        if v.dot(m.p[base[1]]-c)<0:v=-v
        n=6
        root=m.ring(c+V(axis)*.28,u*.059,v*.059,n,w)
        rim=m.ring(c+V(axis)*.87+V(bend)*.62,u*.022,v*.022,3,w)
        m.bridge(base,root,0,.31)
        m.bridge(root,rim,.31,.81)
        m.face(rim,[(1/3,1),(1/3,.81),(2/3,.81)])
        return
    start=c+V(axis)*.51+V(bend)*.15
    ring=[m.v(start+(m.p[i]-c)*.83,w) for i in base]
    m.bridge(base,ring,0,.48)
    m.end(ring,m.v(c+V(axis)+V(bend),w),.48,.52)

def legs(m,s,l,k,base):
    bn='leg'+l+str(k)
    # front pair stand taller, the last two splay and rake back
    dx=[-.03,-.034,-.101][k]; dy=[-.208,.124,.457][k]
    points=[
        (.765, .762,.133),(.871,.766,.126),(.99,.848,.156),
        (1.14,.863,.161),(1.244,.805,.135),(1.28,.691,.119),
        (1.306,.571,.142),(1.352,.421,.122),(1.384,.275,.092),
        (1.38,.156,.075),(1.337,.068,.052),(1.276,0,0.)]
    path=[]
    for i,(x,z,r) in enumerate(points):
        t=min(1,(i+1)/5)
        x+=dx*t+(-.026 if k==2 and i<3 else 0)
        x-=[0,.154,.302][k]*max(0,(i-5)/6)**1.37
        y=[-.214,.136,.459][k]+dy*(.04+.96*min(1,i/8))+.015*sin(i*.78+k)
        if not k:y-=.006*min(1,max(0,(i-6)/2))
        if k==1:y+=.032*min(1,max(0,(i-7)/2))
        z+=([.04,-.04,-.099][k])*sin(pi*(i+1)/12)**.84
        if i==9:z=max(z,.139)
        if i==10:z=.063
        if i==11:z=0
        path.append(V((x*s,y,z)))
    path.append(path[-1]*2-path[-2])
    name=l+str(k)
    loops=[base]
    tlist=[0,.105,.197,.29,.374,.459,.544,.634,.73,.818,.892,.952,1]
    m.chart('twist_'+name,107,184)
    for i,(x,z,r) in enumerate(points[:-1]):
        if i==0:continue
        tang=unit(path[i+1]-(path[i-1] if i else V((.616*s,[-.238,.1,.438][k],.66))))
        v=unit(tang.cross(V((0,s,0))))
        u=unit(v.cross(tang))*s
        body=[1,.761,.552,.429,.356,.291,.208,.12,.062,.028,.01][i]
        body+=([.073,.03,.007][k])*sin(min(1,(i+.34)/8)*pi)**1.38
        foot=[0,.038,.089,.123,.195,.295,.406,.558,.739,.88,.963][i]
        w={'body':body,bn:foot,'root':1-body-foot}
        ring=m.ring(path[i],u*r,v*r*1.04,8,w,-3*pi/4,.8-i*1.18-k*2)
        drop=[]
        if i==4 and k!=1:drop.append(4)
        if i==5 and k==0:drop.append(5)
        m.bridge(loops[-1],ring,tlist[i] if i>1 else 0,tlist[i+1],drop)
        loops.append(ring)
    loops.insert(0,None)
    m.end(loops[-1],m.v(path[-2],bn),tlist[-2],1-tlist[-2])
    for i,j,axis,bend,leaf in [(4,4,(s*.102,.036,.111),(-s*.027,-.009,.027),False),
                                (5,5,(s*.145,-.077,.185),(s*.035,.027,-.038),True)]:
        if i==4 and k==1 or i==5 and k!=0:continue
        sprout(m,[loops[i][j],loops[i][j+1],loops[i+1][j+1],loops[i+1][j]],name+str(i),axis,bend,leaf)

def arms(m,s,l,base):
    # 8-point shoulder to 12-point wrist, branched into the two stone fingers
    bn='arm'+l;cl='claw'+l;ja='jaw'+l
    points=[(.679,-.646,.857,.147,.151),(.807,-.756,.895,.154,.172),
        (.942,-.864,.933,.158,.175),(1.083,-.947,.891,.152,.155),(1.198,-1.023,.814,.151,.143),
        (1.265,-1.146,.793,.176,.181),(1.247,-1.245,.809,.199,.225),(1.222,-1.344,.827,.218,.241),
        (1.181,-1.44,.827,.235,.251)]
    m.chart('sleeve_'+l,160,160)
    ts=[0,.118,.225,.336,.443,.56,.70,.817,.905,1]
    prev=base;loops=[base]
    for i,(x,y,z,r,d) in enumerate(points):
        t=[.95,.816,.72,.597,.41,.193,-.12,-.215,-.18][i]
        U=V((s*cos(t),sin(t),0));W=V((0,0,1))
        if i<4:w=skin('body',bn,[.2,.48,.73,.94][i])
        else:w=skin(bn,cl,[.14,.38,.59,.74,.83][i-4])
        n=8 if i<6 else 12
        ring=m.ring((x*s,y,z),U*r,W*d,n,w,-3*pi/4 if n==8 else -5*pi/6,1+i*.99 if i<7 else 0)
        if i==8:
            for j in [3,4,5,6,7]:m.w[ring[j]]=skin(cl,ja,.18 if j in (4,5,6) else .125)
        m.bridge(prev,ring,ts[i],ts[i+1],[4] if i==3 else [5] if i==7 else [])
        loops.append(ring);prev=ring
    for i,j,axis,bend in [(3,4,(s*.078,-.037,.114),(s*.008,.027,-.009)),(7,5,(s*.084,0,.075),(-s*.017,.024,.038))]:
        sprout(m,[loops[i][j],loops[i][j+1],loops[i+1][j+1],loops[i+1][j]],l+str(i),axis,bend)
    # Split down the palm, with a shared web ending at the hinge.
    a=prev
    mid=m.v((s*1.162,-1.514,.837),skin(cl,ja,.2))
    # indices 2 = bottom, 8 = top
    inner=[a[8],a[9],a[10],a[11],a[0],a[1],a[2],mid]
    outer=[a[2],a[3],a[4],a[5],a[6],a[7],a[8],mid]
    finger(m,s,l,inner,False)
    finger(m,s,l,outer,True)
def finger(m,s,l,base,out):
    cl='claw'+l;ja='jaw'+l
    if out:
        path=[(1.278,-1.583,.954,.135,.202),(1.255,-1.752,1.047,.155,.202),
            (1.174,-1.897,1.102,.149,.172),(1.047,-2.02,1.133,.133,.14),
            (.901,-2.128,1.142,.106,.112),(.741,-2.204,1.102,.069,.075),
            (.612,-2.247,1.018,0,0)]
    else:
        path=[(1.023,-1.568,.759,.153,.218),(.992,-1.735,.687,.188,.218),
            (.989,-1.918,.617,.209,.191),(.957,-2.098,.596,.202,.17),
            (.891,-2.25,.598,.169,.149),(.763,-2.363,.619,.131,.127),
            (.625,-2.436,.657,.084,.077),(.492,-2.47,.724,0,0)]
    m.chart(('jaw_' if out else 'talon_')+l,125 if out else 149,161 if out else 176)
    prev=base
    n=len(path)
    def weights(i):
        t=min(i/4,1)
        if out:return skin(cl,ja,.328+.522*t)
        return {cl:.67-.18*t,ja:.065+.265*t,'arm'+l:.265-.085*t}
    for i,(x,y,z,r,d) in enumerate(path[:-1]):
        if i==0:t=0
        else:t=atan2(path[i+1][0]-path[i-1][0],path[i-1][1]-path[i+1][1])
        U=V((s*cos(t),sin(t),0))
        ring=m.ring((s*x,y,z),U*r,(0,0,d),8,weights(i),-pi/2 if out else pi/2,0,.78)
        m.bridge(prev,ring,i/n,(i+1)/n)
        prev=ring
    x,y,z,_,_=path[-1]
    m.end(prev,m.v((s*x,y,z),weights(n)),(n-1)/n,1/n)

def eyes(m,s,l,base):
    # sculpt eye-stalk bases out of front panels. Upper socket is lifted into
    # a continuous canted eyebrow with a curling tip.
    prev=base
    n=len(base)
    m.chart('stalk_'+l,174,64)
    for i,(y,r,h) in enumerate([(-.825,.219,.224),(-.921,.217,.214),(-.982,.193,.187),(-.986,.165,.158)]):
        loop=[]
        for j in range(n):
            a=(j-2)*2*pi/n-pi/2
            u=cos(a);v=sin(a)
            crown=max(v,0)**.88
            x=.237+r*u
            z=1.245+h*v
            if i in [1,2]:z+=.044*crown
            yy=y+.066*u+.018*u*u
            if i in [1,2]:yy-=.05*crown
            loop.append(m.v((x*s,yy,z)))
        m.bridge(prev,loop,i/4,(i+1)/4,range(6,12) if i==2 else [])
        if i==1:back=loop
        if i==2:front=loop
        prev=loop
    m.chart('gaze_'+l,150,142)
    def uv(j,r):
        a=(j-2)*2*pi/n-pi/2
        return (.5+.5*r*cos(a),.5+.5*r*sin(a))
    for i,(y,r,h,f,t) in enumerate([(-1.054,.131,.129,1,.80),(-1.091,.079,.079,.80,.485)]):
        loop=[]
        for j in range(n):
            a=(j-2)*2*pi/n-pi/2
            loop.append(m.v((s*(.237+r*cos(a)),y+r*.32*cos(a),1.245+h*sin(a))))
        for j in range(n):
            k=(j+1)%n
            m.face([prev[j],prev[k],loop[k],loop[j]],[uv(j,f),uv(k,f),uv(k,t),uv(j,t)],1)
        prev=loop
    top=m.v((.237*s,-1.107,1.245))
    for j in range(n):m.face([prev[j],prev[(j+1)%n],top],[uv(j,t),uv(j+1,t),(.5,.5)],1)
    brow(m,s,l,front,back)
def brow(m,s,l,F,B):
    brow_start=len(m.f)
    m.chart('brow_'+l,168,94)
    # long S-curve with an upturned outer flick
    path=[(.047,-1.061,1.327,.038),(.095,-1.082,1.397,.077),
        (.172,-1.096,1.452,.096),(.265,-1.077,1.46,.104),
        (.36,-1.041,1.428,.104),(.451,-.98,1.389,.098),
        (.532,-.912,1.375,.08),(.606,-.856,1.4,.057),(.646,-.817,1.46,.037)]
    loops=[]
    for i,(x,y,z,r) in enumerate(path):
        a=[.76,.73,.34,-.1,-.39,-.367,.04,.64,1.1][i]
        c=V((s*x,y,z));u=V((-s*sin(a),0,cos(a)))*r;v=V((0,-r*.824,0))
        if i<7:
            row=[B[12-i],m.v(c+u),m.v(c+v*.87+u*.59),m.v(c+v*.91-u*.56),m.v(c-u),F[12-i]]
        else:
            row=[m.v(c-v*.61+u*.64),m.v(c+u),m.v(c+v*.87+u*.59),m.v(c+v*.91-u*.56),m.v(c-u),m.v(c-v*.77-u*.45)]
        loops.append(row)
        if i:
            for j in range(6 if i>6 else 5):
                k=(j+1)%6
                m.face([pr[j],row[j],row[k],pr[k]],[((i-1)/9,j/6),((.043 if i==0 else i/9),j/6),((.043 if i==0 else i/9),(j+1)/6),((i-1)/9,(j+1)/6)])
        pr=row
    for k in range(brow_start,len(m.f)):
        m.uv[k]=[(max(.043,x),y) for x,y in m.uv[k]]
    for i,p in [(0,m.v((s*.037,-1.067,1.276))),(8,m.v((s*.643,-.793,1.522)))]:
        for j in range(6):
            x=0 if i==0 else 1
            m.face([loops[i][j],loops[i][(j+1)%6],p],[((.043 if i==0 else i/9),j/6),((.043 if i==0 else i/9),(j+1)/6),(x,.45 if i==0 else (j+.5)/6)])
