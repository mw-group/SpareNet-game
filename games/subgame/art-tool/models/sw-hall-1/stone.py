"""Weighing Gate. Coordinates on the mason's drawing are (right, up, out from wall)."""
import numpy as np
from math import sqrt, hypot
from collections import defaultdict, Counter
from functools import partial

# JPEG pixel coordinates, from top left. Guard between unrelated paintings.
trims={
    'road':(7,7,410,410), 'masonry':(427,8,829,421),
    'spill':(846,7,1016,221), 'dim':(846,235,1016,445),
    'ashlar':(426,457,1015,596), 'flake':(7,667,410,819),
    'run':(7,831,410,1019), 'black':(7,884,410,1017),
    'course':(7,480,410,526), 'lip':(7,426,410,466),
    'ash':(828,867,967,1008),
}
def unit(v):
    return v/np.linalg.norm(v)
def tri_axes(v):
    a,b,c=v
    s=unit(b-a)
    w=unit(np.cross(b-a,c-a))
    return np.stack([s,np.cross(w,s)],axis=1)
def metric(v,uv):
    ax=tri_axes(v)
    return np.linalg.svd(np.linalg.solve((v[1:]-v[:1])@ax,uv[1:]-uv[:1]),compute_uv=False)

class Stone:
    def __init__(self,name):
        self.name=name
        self.fs=[]
        self.check=[]
        self.errors=[]
    def panel(self,ps,trim='flake',scale=133,fx=.5,fy=0.,axis=None,mode=None,flip=False,xy=None,rev=False):
        # Author an orthonormal frame on each cut plane. Quads share their chart.
        if len(ps)==4:
            if ps[0]==ps[-1]: ps=ps[:-1]
            else: ps=[p for i,p in enumerate(ps) if p!=ps[i-1]]
        if len(ps)<3:return
        v=np.array(ps,dtype=float)
        if len(ps)==3: ts=[(0,1,2)]
        else:
            assert len(v)==4
            options=[[(0,1,2),(2,3,0)],[(0,1,3),(1,2,3)]]
            def rate(tris):
                ns=[]
                for idx in tris:
                    a,b,c=v[list(idx)]
                    n=np.cross(b-a,c-a)
                    ns.append(n/max(1e-8,np.linalg.norm(n)))
                return np.dot(*ns)-.03*np.linalg.norm(v[tris[0][0]]-v[tris[0][2]])
            ts=options[int(rev)] if rev else max(options,key=rate)
        normal=unit(np.cross(v[1]-v[0],v[-1]-v[0]) if len(ps)==3 else np.cross(v[2]-v[0],v[3]-v[1]))
        if axis is None:axis=(1,0,0) if abs(normal[0])<.79 else (0,0,1)
        if isinstance(axis,int):axis=v[(axis+1)%len(v)]-v[axis]
        def frame(n):
            u=np.array(axis,dtype=float)
            if np.linalg.norm(np.cross(u,n))<.01:u=np.eye(3)[np.argmin(abs(n))]
            u=unit(u-n*np.dot(u,n))
            t=np.cross(n,u)
            if (t[1] if abs(t[1])>.38 else -t[2])>0:t=-t
            return np.stack([u*(-1 if flip else 1),t],axis=1)
        def place(v,mat):
            q=v@mat
            if mode=='turn': q=q[:,::-1]
            if mode=='upside': q[:,1]*=-1
            x,y,X,Y=trims[trim]
            avail=np.array([X-x,Y-y])
            ext=np.ptp(q,axis=0)
            k=min(scale,*(avail/np.maximum(.00001,ext)))
            if k<100 and mode=='auto':
                for i in range(len(v)):
                    b=unit(v[i]-v[i-1])
                    bm=np.stack([b,np.cross(normal,b)],axis=1)
                    qq=v@bm
                    if min(avail/np.maximum(np.ptp(qq,axis=0),.00001))>k:
                        q=qq; ext=np.ptp(q,axis=0)
                        k=min(scale,*(avail/np.maximum(.00001,ext)))
            return (q-q.min(axis=0))*k+np.array([x,y])+(avail-ext*k)*np.array([fx,fy])
        uv=place(v,frame(normal)) if xy is None else np.array([xy(*p) for p in ps],float)
        bounds=np.array(trims[trim]).reshape(2,2)
        for idx in ts:
            a=v[list(idx)]
            p=uv[list(idx)]
            m,n=metric(a,p)
            if m/n>1.38 or n<(86 if trim=="run" else 94) or m>164 or (p.min(0)<bounds[0]-.01).any() or (p.max(0)>bounds[1]+.01).any():
                norm=unit(np.cross(a[1]-a[0],a[2]-a[0]))
                p=place(a,frame(norm))
                m,n=metric(a,p)
            if n<(86 if trim=="run" else 94) or m>164 or m/n>1.39:
                self.errors.append((len(self.fs),trim,round(m,1),round(n,1),a.tolist()))
            self.fs.append(([ps[i] for i in idx],p.tolist(),trim))
            self.check.append((m,n))
    def orient(self):
        edges=defaultdict(list);todo=[]
        for j,(vs,_,_) in enumerate(self.fs):
            for a,b in zip(vs,vs[1:]+vs[:1]):
                edges[tuple(sorted((a,b)))].append((j,1 if a<b else -1))
        adj=defaultdict(list);openings=[]
        for (a,b),ij in edges.items():
            if len(ij)==1:
                if not(a[2]==b[2]==0 or a[1]==b[1]==-.3):openings.append([a,b])
            elif len(ij)==2:
                (u,r),(v,s)=ij
                adj[u].append((v,-r*s));adj[v].append((u,-r*s))
            else:raise ValueError((a,b,ij))
        assert not openings,openings
        signs={}; shells=0
        for k in range(len(self.fs)):
            if k in signs:continue
            shells+=1; todo=[k];signs[k]=1;region=[]
            while todo:
                u=todo.pop();region.append(u)
                for v,s in adj[u]:
                    if v not in signs: todo.append(v); signs[v]=s*signs[u]
                    else:assert signs[v]==s*signs[u]
            def projected(i):
                a,b,c=np.array(self.fs[i][0]);return np.cross(b-a,c-a)[2]*signs[i]
            turn=sum(projected(i) for i in region)<0
            for i in region:
                if (signs[i]<0)!=turn:
                    ps,uv,kind=self.fs[i];ps.reverse();uv.reverse()
        self.shells=shells
        print(self.name,len(self.fs),'tri',shells,'shells',len(openings),'non-contact boundaries',len(self.errors),'UV warnings')
        assert not self.errors,self.errors
        return self

def buttress(far,high=False):
    from supports import support
    return support(far,high)

def fill(poly,func,axes=(0,1)):
    """Triangulate the outline in its dominant projection. Penalize slivers."""
    from functools import lru_cache
    uv=[(p[axes[0]],p[axes[1]]) for p in poly]
    def det(a,b,c):
        return (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
    sign=np.sign(sum(det(uv[0],a,b) for a,b in zip(uv[1:],uv[2:])))
    @lru_cache(None)
    def chain(i,j):
        if i+1==j:return 0,[]
        best=(1e20,None)
        for k in range(i+1,j):
            h=sign*det(uv[i],uv[k],uv[j])
            if h<=1.e-6:continue
            da,ta=chain(i,k);db,tb=chain(k,j)
            if ta==None or tb==None:continue
            lengths=[mathdist(poly[x],poly[y]) for x,y in [(i,k),(k,j),(j,i)]]
            alt=h/max(lengths)
            score=da+db+sum(l*l for l in lengths)+.8/alt
            if score<best[0]:best=score,ta+tb+[[poly[i],poly[k],poly[j]]]
        return best
    cost,tris=chain(0,len(uv)-1)
    if tris is None:raise ValueError(poly)
    for t in tris:func(t)
def mathdist(p,q):return sqrt(sum((a-b)**2 for a,b in zip(p,q)))

def breach(far):
    m=Stone('sw-breach'+('-far' if far else ''))
    # Outer trace, torn lip and the flat black scar. Broken joints are offset
    # across the wall's thickness instead of converging on a centre.
    P=[(-2.59,.31,.27),(-2.8,1.52,.29),(-2.55,1.59,.26),(-2.49,2.64,.24),
       (-2.22,2.70,.32),(-2.35,3.76,.31),(-2.10,3.81,.25),(-2.02,5.46,.3),
       (-1.13,5.60,.26),(-1.02,5.11,.33),(-.19,5.22,.32),(-.13,4.74,.27),
       (.74,4.31,.25),(.79,4.03,.35),(1.93,3.82,.31),(1.87,3.34,.24),
       (2.61,3.19,.29),(2.47,1.95,.28),(2.8,1.84,.32),(2.68,.79,.30),
       (2.37,.72,.24),(2.22,.29,.18)]
    Q=[(-2.02,.43,.21),(-1.95,1.21,.31),(-1.72,1.30,.24),(-1.81,2.18,.29),
       (-1.56,2.26,.33),(-1.65,3.41,.27),(-1.42,3.46,.26),(-1.35,4.75,.35),
       (-.78,4.73,.32),(-.69,4.31,.30),(-.18,4.25,.28),(.34,3.58,.32),
       (.92,3.55,.26),(1.,3.03,.31),(1.83,2.86,.31),(1.84,2.06,.34),
       (2.01,1.91,.28),(1.97,.97,.33),(1.88,.37,.19)]
    I=[(x+(.078 if i<8 else -.05),z+(-.11 if 7<=i<=14 else .015),.04) for i,(x,z,d) in enumerate(Q)]
    O=[(x,z,0) for x,z,d in P]; O[0]=(-2.61,-.3,0);O[-1]=(2.24,-.3,0)
    if far:
        O=[O[0],O[1],O[7],O[8],O[9],O[10],(2.56,3.40,0),O[18],O[-1]]
        P=[(-2.61,-.3,.34),(-2.8,1.58,.32),(-2.01,5.46,.31),(-1.15,5.60,.29),(-1.08,5.10,.31),
           (-.18,5.16,.30),(2.58,3.34,.31),(2.8,1.86,.34),(2.34,-.30,.34)]
        I=[(-1.93,.655,.10),(-1.33,4.72,.09),(-.20,4.25,.08),(1.80,2.87,.09),(1.89,.38,.11)]
    def edge(vs,inside=False):
        a,b=vs[:2]
        dx=b[0]-a[0];dz=b[1]-a[1]
        sun=(.6*dz+dx)*(-1 if inside else 1)
        l=mathdist(a,b)
        k=abs(a[0]*1.25+a[1]*3.71)%1
        key=('ashlar' if inside else 'road') if sun>l*.64 else ('masonry' if sun>.0 else 'flake')
        if inside and sun<.13*l:key='dim' if l<1.62 else 'black'
        m.panel(vs,key,146,k,.05 if sun>0 else .72,axis=0,mode='auto')
    # Corner spalls are cut all the way back to the wall plane.
    if not far:
        chips={1:(-2.675,1.554,.221),7:(-1.802,5.495,.246),
               16:(2.59,3.016,.23),18:(2.80,1.662,.32)}
        P[1]=(-2.8,1.334,.29);P[7]=(-2.04,5.267,.304)
        P[16]=(2.448,3.253,.33);P[18]=(2.654,1.892,.26)
        for i in chips:O[i]=(*P[i][:2],0)
        for i,(a,b) in enumerate(zip(O,O[1:])):
            if i in chips:
                extra=chips[i]
                pt=(*extra[:2],0)
                edge([a,pt,extra,P[i]])
                edge([pt,b,P[i+1],extra])
            else:edge([a,b,P[i+1],P[i]])
    else:
        for i,(a,b) in enumerate(zip(O,O[1:])):
            edge([a,b,P[i+1],P[i]])
    def inside(ts):
        # Use the dense ink below the wet edge, with the masonry just visible.
        k=abs(sum(n[0] for n in ts)*.87)%1
        lens=[mathdist(v,ts[i-1]) for i,v in enumerate(ts)]
        i=int(np.argmax(lens))
        axis=np.subtract(ts[i],ts[i-1])
        # Long strips through the deepest pool of ink. Pick the quiet end so
        # the opposing diagonals of the two beams remain legible.
        h=np.linalg.norm(np.cross(axis,np.subtract(ts[i-2],ts[i-1])))/max(lens)
        if h>1.415 and max(lens)>2.3:
            m.panel(ts,"run",101,.55,.9,axis=axis)
        elif h>1.415:
            m.panel(ts,'spill',101,.73,.99,axis=axis,mode='turn')
        else:
            scale=max(95,min(109,182/max(lens)))
            shift=max(0,min(.99,(185-.50*max(0,max(lens)*scale-172))/(403-max(lens)*scale)))
            m.panel(ts,'black',scale,shift,.04,axis=axis)
    def mantle(i,j,h,k,style,inner):
        vs=[P[i],P[j],inner[k],inner[h]]
        if not far and i in chips:
            m.panel([P[i],chips[i],inner[h]],"flake" if i in (1,18) else "ashlar",141,.29,.12 if i==7 else .54)
            vs[0]=chips[i]
        v=(i*.276+.3)%1
        t={'l':'road','b':'ashlar','g':'flake','s':'masonry','d':'dim'}[style]
        m.panel(vs,t,146,v,.01 if t!='masonry' else .31,mode='auto')
    if far:
        for i,j,h,k,st in [(0,1,0,0,'b'),(1,2,0,1,'l'),(2,3,1,1,'b'),(3,4,1,1,'g'),(4,5,1,2,'b'),(5,6,2,3,'b'),(6,7,3,4,'l'),(7,8,4,4,'b')]:
            mantle(i,j,h,k,st,I)
    else:
        for i,(a,b) in enumerate(zip(Q,Q[1:])):edge([a,b,I[i+1],I[i]],True)
        for i,j,h,k,st in [
            (0,1,0,1,'b'),(1,2,1,2,'g'),(2,3,2,3,'l'),(3,4,3,4,'s'),
            (4,5,4,5,'b'),(5,6,5,6,'g'),(6,7,6,7,'l'),(7,8,7,7,'b'),
            (8,9,7,7,'g'),(9,10,7,8,'b'),(10,11,8,9,'g'),(11,11,9,10,'b'),
            (11,12,10,11,'l'),(12,13,11,12,'g'),(13,14,12,13,'b'),
            (14,15,13,13,'l'),(15,16,13,14,'l'),(16,17,14,15,'b'),
            (17,18,15,16,'g'),(18,19,16,17,'l'),(19,20,17,17,'b'),(20,21,17,18,'b')]:
            mantle(i,j,h,k,st,Q)
    def darkpoly(vs):fill(vs,inside)
    a=(-.34,.65,.04);b=(.18,.60,.04);c=(.47,.704,.04);d=(1.08,.69,.04)
    l=(-1.22,3.40,.04);r=(-.73,3.21,.04)
    u=(1.22,2.3,.04);v=(1.63,2.04,.04)
    if far:
        b=c=(.314,.565,.04)
        darkpoly([I[0],I[1],l,a])
        m.panel([a,l,r,b],'flake',139,.15,.71,axis=0)
        m.panel([c,u,v,d],'flake',139,.28,.77,axis=0)
        darkpoly([I[1],I[2],I[3],u,r,l])
        darkpoly([b,r,u])
        darkpoly([u,I[3],I[4],d,v])
        crest=[P[0],I[0],a,b,d,I[-1],P[-1]]
    else:
        t=(-.893,3.41,.04)
        s=(1.48,2.29,.04)
        f=(-1.12,.79,.04)
        g=(1.47,.49,.04)
        # Projecting break planes, rooted directly in the floor of the breach.
        def beam(pts,front,second):
            aa,ll,tt,rr,bb=pts
            A,L,T,R,B=front
            m.panel([aa,ll,L,A],'flake',142,.48,.25,axis=0)
            m.panel([ll,tt,T,L],'ashlar',141,.13,.14)
            m.panel([tt,rr,R,T],'ashlar',141,.88,.09)
            m.panel([rr,bb,B,R],'black',118,.7,.09,axis=0)
            
            m.panel([A,L,R,B],'flake',139,.28 if second else .15,.77 if second else .71,axis=0)
            m.panel([L,T,R],'flake',147,.53,.39)
            return A,B
        A,B=beam([a,l,t,r,b],[(-.29,.66,.196),(-1.15,3.28,.21),(-.916,3.30,.175),(-.785,3.11,.178),(.11,.62,.173)],False)
        C,D=beam([c,u,s,v,d],[(.563,.69,.201),(1.265,2.169,.198),(1.45,2.20,.167),(1.575,1.976,.193),(.96,.69,.20)],True)
        # A few half-buried masonry courses emerge only at the edge of the ink.
        heel=(-1.005,1.205,.04)
        m.panel([I[0],I[1],heel,f],'dim',135,.13,.38)
        m.panel([I[1],I[2],heel],'dim',131,.10,.11)
        darkpoly(I[2:8]+[l,a,f,heel])
        h=(.33,2.69,.04)
        darkpoly(I[7:15]+[u,h,r,t,l])
        darkpoly([I[14],I[15],I[16],I[17],d,v,s,u])
        for ts in [[I[17],I[18],g],[I[17],g,d]]:
            m.panel(ts,'dim',124,.15,.29,xy=lambda x,z,d:(848+(x-1.08)*132,298+(1-z)*132))
        darkpoly([b,r,h,u,c])
        crest=[P[0],Q[0],I[0],f,a,A,B,b,c,C,D,d,g,I[-1],Q[-1],P[-1]]
    # Fallen stones. A shared, folded skin runs from the scar to the buried toe.
    if far:
        front=[(-2.34,.475,.88),(-.68,.58,1.4),(1.899,.48,.891)]
        ground=[(-2.43,-.3,.972),(-.24,-.3,1.4),(1.965,-.3,.91)]
        fill(ground+front[::-1],partial(m.panel,trim='flake',mode='auto'))
        fill(crest+front[::-1],partial(m.panel,trim='ashlar',mode='auto'),(0,2))
        for o,p,w,e in [(O[0],P[0],front[0],ground[0]),(O[-1],P[-1],front[-1],ground[-1])]:
            m.panel([p,w,e],'flake',146,.65,.17)
    else:
        # Paired vertices on the change of direction give six broad stones
        # across the front, each with an independent lean.
        front=[(-2.53,.27,.69),(-1.91,.40,.93),(-1.77,.47,1.20),(-1.04,.58,1.08),
               (-.91,.35,1.18),(-.22,.27,1.4),(-.11,.22,1.20),(.49,.35,1.29),
               (.58,.55,1.12),(1.34,.43,1.024),(1.52,.24,.87),(2.15,.31,.53)]
        ground=[(-2.60,-.3,.77),(-1.94,-.3,.99),(-1.85,-.3,1.29),(-1.01,-.3,1.19),
                (-.83,-.3,1.22),(-.18,-.3,1.39),(-.07,-.3,1.25),(.58,-.3,1.31),
                (.72,-.3,1.18),(1.41,-.3,1.09),(1.53,-.3,.93),(2.20,-.3,.67)]
        bed=[(-2.44,.32,.37),(-1.82,.47,.51),(-1.71,.58,.58),(-.995,.50,.63),
             (-.823,.41,.79),(-.15,.38,.72),(-.03,.33,.62),(.54,.46,.66),
             (.71,.575,.56),(1.30,.56,.49),(1.49,.35,.40),(2.065,.33,.41)]
        for i in range(len(front)-1):
            k=.16*i%1
            m.panel([ground[i],ground[i+1],front[i+1],front[i]],'black' if i%2 else ('flake' if i!=2 else 'ashlar'),148,k,.21 if i%2 else .02)
            m.panel([front[i],front[i+1],bed[i+1],bed[i]],'flake' if i%2 else ('road' if i in (2,8) else 'ashlar'),152,1-k,.31 if i%2 else .02)
        for o,p,q,w,e in [(O[0],P[0],bed[0],front[0],ground[0]),(O[-1],P[-1],bed[-1],front[-1],ground[-1])]:
            m.panel([o,p,q,e],'flake',129,.32,.38)
            m.panel([q,w,e],'flake',129,.16,.27)
        ridge=[(-2.13,.43,.368),(-1.76,.58,.41),(-1.59,.76,.35),(-.87,.89,.49),
               (-.69,.56,.56),(-.04,.44,.48),(.211,.55,.45),(.79,.47,.38),
               (1.21,.79,.355),(1.67,.47,.335)]
        def connects(A,B,ids,cap):
            a,b=0,0
            for i,(c,d) in enumerate(ids):
                aa=[A[a],A[c],B[d],B[b]]
                k=(.21+i*.37)%1
                key=('road' if i in (3,7) else 'ashlar') if cap else ('masonry' if i==0 else 'flake')
                if (cap and i in (2,4,6,9,11)) or (not cap and i in (1,3,5,7,8,10)):key='flake' if cap else 'dim'
                m.panel(aa,key,152,k,.01 if (cap or i%2==0) else .5,mode='auto')
                a,b=c,d
        connects(bed,ridge,[(1,1),(2,2),(3,3),(4,4),(5,5),(6,6),(7,7),(8,7),(9,8),(10,9),(11,9)],False)
        connects(ridge,crest,[(0,1),(1,2),(2,2),(3,3),(4,4),(4,5),(5,6),(6,6),(6,7),(6,8),(7,9),(7,10),(8,10),(8,11),(8,12),(9,13),(9,14),(9,15)],True)
        for a,b,c in [(bed[0],ridge[0],crest[0]),(bed[-1],ridge[-1],crest[-1])]:
            m.panel([a,b,c],'ashlar',145,.41,.34)
    return m.orient()

if __name__=='__main__':
    for b in (False,True):breach(b)

def settle_ink(design,grey):
    """Find dark, low-contrast placements for the plane of the breach.
    Read the trim sheet for tone only. Use the same bounded UV scales as for the stone.
    """
    if 'breach' not in design.name:return
    angles=np.arange(0,360,4)*np.pi/180
    matrices=np.stack([np.cos(angles),np.sin(angles),-np.sin(angles),np.cos(angles)],axis=1).reshape(-1,2,2)
    spacing=np.array([(u,v) for u in np.linspace(0,1,12) for v in (0,.11,.25,.53,.82,1)])
    bary=np.array([(i/10,j/10,(10-i-j)/10) for i in range(11) for j in range(11-i)])
    dense=np.array([(i/29,j/29,(29-i-j)/29) for i in range(30) for j in range(30-i)])
    for idx,(ps,st,kind) in enumerate(design.fs):
        if kind not in ['black','run','spill']:continue
        a=np.array(ps)
        ax=tri_axes(a)
        q=(a@ax)@matrices
        scores=[]
        for key in ['run','spill']:
            x,y,X,Y=trims[key]
            qs=q-q.min(1,keepdims=True)
            ext=qs.max(1)
            avail=(np.array([X-x,Y-y])-1)/np.maximum(ext,.001)
            sizes=np.clip(avail,0,103.)
            sizes=np.vstack([sizes,np.minimum(avail,np.array([117.,88.])),np.minimum(avail,np.array([89.,115.]))])
            qs=np.tile(qs,(3,1,1))
            keep=(np.prod(sizes,axis=-1)>=10010)&(sizes.max(1)<1.36*sizes.min(1))
            if not keep.any():continue
            q1=qs[keep]*sizes[keep,None,:]
            dims=np.array([X-x-1,Y-y-1])-q1.max(1)
            vv=q1[:,None,:,:]+spacing[None,:,None,:]*dims[:,None,None,:]+np.array([x+.5,y+.5])
            vv=vv.reshape(-1,3,2)
            probes=(bary@vv).astype(int)
            vals=grey[probes[:,:,1],probes[:,:,0]]
            cost=vals.mean(1)+1.18*vals.std(1)+.40*vals.max(1)
            vv=vv[np.argpartition(cost,min(len(cost)-1,100))[:100]]
            probes=(dense@vv).astype(int)
            vals=grey[probes[:,:,1],probes[:,:,0]]
            cost=vals.mean(1)+1.3*vals.std(1)+.32*vals.max(1)
            best=np.argmin(cost)
            scores.append((cost[best],key,vv[best]))
        if scores:
            _,key,points=min(scores,key=lambda t:t[0])
            design.fs[idx]=(ps,points.tolist(),key)
