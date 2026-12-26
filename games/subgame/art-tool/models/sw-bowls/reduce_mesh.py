"""Reduce the fitted, painted model. Preserve the atlas exactly.

Only collapse to existing samples (and keep those samples' weights). Test each
proposed edge in several poses. A cut may move along a UV boundary but must
preserve its two sides. At forks, finger webs and joints we lock the vertex.
"""
from collections import Counter, defaultdict
import numpy as np
from sculpt import dishes,rowY,handled,v

def cross2(a,b):
    return a[...,0]*b[...,1]-a[...,1]*b[...,0]

def length(x):
    return np.sqrt(np.einsum('...j,...j->...',x,x))

def plan(skin,data):
    F,tags,st,uv,N=data
    groups=[None]*len(skin.V)
    price=np.ones(len(groups))
    protected=set()
    for key in np.unique(tags):
        mask=tags==key
        # Each set of bands has an angular index (j) and a row (h).
        for i,(j,h) in zip(F[mask].ravel(),st[mask].reshape(-1,2)):
            if key.startswith(('digit','palm','thumb','corner','bowl')):
                protected.add(i)
            elif key=='face':
                j%=24
                if ((j<=12 and h<=14) or h==0
                        or (15<=h<=17 and j in (2,4,6,8,10))
                        or (h in (18,19) and j in (0,1,11,12))):
                    protected.add(i)
                groups[i]='hair'
                if j<=12: price[i]=1.5
            elif key=='coat':
                groups[i]='coat'
                # Keep the indentations where the cuffs tuck into the coat.
                if (h in (0,11) or (h in (2,3,4) and j%12 in (0,1,11))
                        or (h==5 and j in (3,9,15,21))):
                    protected.add(i)
                if 1<=j<=11:price[i]=1.3
            elif key.startswith('sleeve'):
                groups[i]='sleeve'
                if h in (0,8,9,10,11,13,14):protected.add(i)
                if j in (6,7,8,9,10):price[i]=1.5
            elif key=='apron':
                groups[i]='apron'
                if h==0 or (3<=j<=9 and 1<=h<=5):protected.add(i)
                if h==7 or j in (0,12,24):price[i]=1.5
            elif key.startswith('pant'):
                groups[i]='pant'
                if h<=1 and j==5:protected.add(i)
            elif key.startswith('straw'):
                groups[i]='straw'
                if h<=1 or (h==5 and j==2):protected.add(i)
            elif key.startswith('knot'): groups[i]='knot'
            elif key=='ear': groups[i]='ear'
            elif key=='wood':
                groups[i]='wood'
                if j not in (1,2,3,8,9) or (h in (1,2) and j==3):protected.add(i)
            elif key=='stone':
                groups[i]='stone'
                # Preserve the lobes seen in silhouette below the board.
                left=skin.V[i][0]>0
                outline=((0,1,2,4),(0,2,4,5,6)) if left else ((0,1,3,4),(0,2,4,5,6,8))
                if h in (1,2) and j%9 in outline[h-1]:
                    protected.add(i)
                if h==3:price[i]=.45
            elif key=='iron':
                groups[i]='iron'
                if h==0:
                    if j%2==0:protected.add(i)
                elif h not in (1,3) or j not in (2,4,8,10):protected.add(i)
            elif key=='handle':
                groups[i]='handle'
                if h not in (2,4) or j%4<2:protected.add(i)
    for i in protected:groups[i]=None
    return groups,price

def candidates(F,uv,groups,quota):
    # A face in the star of i is (i,a,b). Walk a -> b to find the two
    # triangles of an edge and the target paint coordinates on either side.
    stars=defaultdict(dict)
    for f,tri in enumerate(F.tolist()):
        for j,i in enumerate(tri):
            stars[i][tri[j-2]]=(tri[j-1],f,j)
    coords=uv.tolist()
    for i,ring in stars.items():
        if not quota.get(groups[i],0):continue
        if len(ring)<4:continue
        incoming={b:a for a,(b,f,j) in ring.items()}
        def at(a):
            _,f,j=ring[a]
            return coords[f][j]
        seams=[a for a in ring if at(a)!=at(incoming[a])]
        if len(seams)>2:continue
        for a in seams or ring:
            b,f,j=ring[a]
            c=incoming[a]
            _,k,l=ring[c]
            # Link condition prevents a pinch or a doubled face.
            if len(ring.keys() & stars[a].keys())!=2:continue
            if len(stars[a])+len(ring)>15:continue
            if min(len(stars[b]),len(stars[c]))<=3:continue
            if not seams and coords[f][j-2]!=coords[k][l-1]:continue
            new={tuple(coords[f][j]):(f,j-2),tuple(coords[k][l]):(k,l-1)}
            if seams:
                other=next(x for x in seams if x!=a)
                _,o,r=ring[other]
                _,p,s=ring[incoming[other]]
                # Bounded change of UV boundary protects the mipmap gutter.
                for y,d,z in [(o,r-2,r),(p,s-1,s)]:
                    x0,y0=coords[y][z]
                    e,q=new[x0,y0]
                    x1,y1=coords[e][q];x2,y2=coords[y][d]
                    u=x2-x1;w=y2-y1
                    t=max(0,min(1,((x0-x1)*u+(y0-y1)*w)/(u*u+w*w+1e-18)))
                    limit={'iron':4.5,'stone':6}.get(groups[i],1.95)
                    if ((x0-x1-t*u)**2+(y0-y1-t*w)**2)>(limit/1024)**2:break
                else:
                    yield i,a,f,k,ring,new
                continue
            yield i,a,f,k,ring,new

def scores(F,uv,poses,cuts):
    # Score all the faces of each affected star together. Each row names
    # one old corner and the corner that would take its place.
    rows=[];start=[]
    for i,a,f,k,ring,new in cuts:
        start.append(len(rows))
        for _,g,j in ring.values():
            if g not in (f,k):
                y,z=new[tuple(uv[g,j])]
                rows.append((g,j,y,z))
    g,j,y,z=np.array(rows).T
    u,w=uv[g,j-2],uv[g,j-1]
    o,t=uv[g,j],uv[y,z]
    A=cross2(u-o,w-o);B=cross2(u-t,w-t)
    bad=B<A*.045
    # Reconstruct the old sample in the replacement triangle. At least
    # one new face should contain it (or approach it at an island edge).
    safe=np.maximum(B,1.e-16)
    alpha=cross2(o-t,w-t)/safe
    beta=cross2(u-t,o-t)/safe
    outside=np.maximum.reduce([-alpha,-beta,-A/safe,np.zeros_like(A)])
    after=poses[:,F[y,z]]
    old=poses[:,F[g,j]]
    p=poses[:,F[g,j-2]]
    q=poses[:,F[g,j-1]]
    da,db=p-after,q-after
    n=np.cross(da,db);area=length(n)
    prev=np.cross(p-old,q-old);area0=length(prev)
    dot=np.einsum('...i,...i->...',n,prev)
    bad|=((dot<.12*area*area0)|(area<.01)).any(0)
    shape=(length(da)**2+length(db)**2+length(p-q)**2)/(area+1e-8)
    # Difference in millimetres. Penalize silhouette loss and stretch in
    # the painted surface, including in the poses with folded elbows.
    d=old-after
    plane=abs(np.einsum('...i,...i->...',d,n))/(area+1.e-8)
    err=length(d-alpha[None,:,None]*da-beta[None,:,None]*db)
    density=area/(area0+1.e-8)*(A/safe)
    skew=np.maximum(density,1/np.maximum(1e-12,density))
    score=(plane*.7+err*.55)/(1+3*outside)+.25*np.maximum(0,shape-6)+1.8*(skew-1)
    worst=np.maximum.reduceat(score.max(0),start)
    worst[np.logical_or.reduceat(bad,start)]=np.inf
    return worst,rows,start+[len(rows)]

def collapse(skin,data,poses,quota):
    F,tags,st,uv,N=(x.copy() for x in data)
    groups,price=plan(skin,data)
    quota=quota.copy()
    errors=defaultdict(list)
    while any(quota.values()):
        cuts=list(candidates(F,uv,groups,quota))
        if not cuts:break
        cost,rows,where=scores(F,uv,poses,cuts)
        order=np.argsort(cost*[price[c[0]] for c in cuts],kind='stable')
        keep=np.ones(len(F),bool);busy=set()
        for h in order:
            if not np.isfinite(cost[h]):break
            i,a,f,k,ring,new=cuts[h]
            group=groups[i]
            if not quota[group] or i in busy or not busy.isdisjoint(ring):continue
            busy.update(ring);busy.add(i)
            errors[group].append(cost[h])
            quota[group]-=1
            keep[[f,k]]=False
            for g,j,y,z in rows[where[h]:where[h+1]]:
                F[g,j]=a;uv[g,j]=uv[y,z];st[g,j]=st[y,z]
        if keep.all():break
        F,tags,st,uv=(x[keep] for x in (F,tags,st,uv))
    print(skin.name,'cuts / highest cost',{k:(len(a),round(float(max(a)),2)) for k,a in errors.items()})
    assert not any(quota.values()),('Unfinished reductions',quota)
    return F,tags,st,uv,N

def dishes_low(skin,data):
    """Octagonal lip, six facets around the belly, a plain four-point foot.
    Sample each of the old UV half-panels at the new angular stations.
    The dark well converges to one vertex at the old depth."""
    F,tag,st,uv,N=data
    well=(tag=='iron')&(st[:,:,1].max(1)==7)
    visible=(tag!='bowl')&~well
    faces=F[visible].tolist(); labels=list(tag[visible])
    coords=st[visible].tolist(); atlas=uv[visible].tolist()
    # End the pot interior at the original well depth without extra rings.
    inner=well&(st[:,:,1].min(1)==6)
    base=F[well][st[well][:,:,1]==7]
    center=skin.add(np.array(skin.V)[base].mean(0),'root')
    for side in (0,1):
        panel=inner&((st[:,:,0].min(1)>=6)==side)
        target=uv[panel][st[panel,:,1]==7].mean(0)
        for tri,xy,tex in zip(F[panel],st[panel],uv[panel]):
            i=xy[:,1]==7
            if i.sum()!=1:continue
            tri[i]=center;tex[i]=target
            faces.append(tri);labels.append('iron');coords.append(xy);atlas.append(tex)
    # The dish blanks are consecutive in the source pattern.
    stock=np.unique(F[tag=='bowl']).reshape(len(dishes),5,10)
    for num,(x,y) in enumerate(zip(dishes,rowY)):
        rings=[]
        joint='belt' if num==handled else 'root'
        # The longer octagon chords need a slight inward bevel for the wipe.
        for n,radius,z in [(4,29,0),(6,54,21),(8,70,73),(8,58,70.8)]:
            r=[]
            for j in range(n):
                theta=2*np.pi*j/n
                pt=v(x+radius*np.cos(theta),y+radius*np.sin(theta),360+z)
                r.append(skin.add(pt,joint))
            rings.append(r)
        rings.append([skin.add(v(x,y,384),joint)])
        patch={}
        sample=(tag=='bowl')&np.isin(F[:,0],stock[num])
        for tri,t,tc in zip(F[sample],st[sample],uv[sample]):
            lo,hi=t[:,1].min(),t[:,1].max()
            if lo==hi==4:continue
            panel=-1 if lo==hi==0 else int(lo)
            for k,(j,h) in enumerate(t):
                side=int(t[:,0].min()>=5) if panel!=-1 else 0
                patch[panel,side,j,h]=tc[k]
        def add(band,*indices):
            pts=[];tex=[];pattern=[]
            side=int(indices[0][0]>=.5) if band>=0 else 0
            for u,h in indices:
                ring=rings[h]
                idx=round(u*len(ring))%len(ring)
                pts.append(ring[idx])
                t=10*u if h!=4 else 2.5+side*5
                j=int(t);k=(j+1)%10 if band<0 else min(5+side*5,j+1)
                tex.append((1-t+j)*patch[band,side,j,h]+(t-j)*patch[band,side,k,h])
                pattern.append((t,h))
            faces.append(pts);atlas.append(tex);coords.append(pattern);labels.append('bowl')
        for j in (1,2):
            add(-1,(0,0),((j+1)/4,0),(j/4,0))
        for h in range(3):
            a,b=len(rings[h]),len(rings[h+1])
            i=j=0
            while i<a or j<b:
                # Both stations span the seam at half a revolution.
                if (i+.5)/a <= (j+.5)/b:
                    add(h,(i/a,h),((i+1)/a,h),(j/b,h+1))
                    i+=1
                else:
                    add(h,(j/b,h+1),(i/a,h),((j+1)/b,h+1))
                    j+=1
        for j in range(8):
            add(3,(j/8,3),((j+1)/8,3),(0,4))
    return np.array(faces),np.array(labels),np.array(coords),np.array(atlas),N

def compact(skin,data):
    F,tag,st,uv,_=data
    selected,inv=np.unique(F,return_inverse=True)
    F=inv.reshape(F.shape)
    skin.V=[skin.V[i] for i in selected]
    skin.W=[skin.W[i] for i in selected]
    skin.F=F.tolist()
    edges=Counter((i,j) for f in skin.F for i,j in zip(f,f[1:]+f[:1]))
    assert all(count==edges[j,i]==1 for (i,j),count in edges.items())
    p=np.array(skin.V)
    normal=np.cross(p[F[:,1]]-p[F[:,0]],p[F[:,2]]-p[F[:,0]])
    N=np.zeros_like(p)
    for col in F.T:np.add.at(N,col,normal)
    N/=length(N)[:,None]
    area=cross2(uv[:,1]-uv[:,0],uv[:,2]-uv[:,0])/2
    print(skin.name,len(F),'triangles, UV area',round(area.sum(),4),'inversions',Counter(tag[area<=0]))
    assert area.min()>0
    return F,tag,st,uv,N

def reduce(skins,D):
    from motion import bind,skin,matrices,frame
    body,table=skins
    binding=bind(body)
    poses=[np.array(body.V),binding[0][:,:3]]
    for n,t in [('talk',0),('talk',24),('talk',65),('stay',52),('stay',68),
                ('stay',147),('give',39),('flinch',6),('flinch',15)]:
        poses.append(skin(binding,matrices(frame(n,t))))
    b=collapse(body,D['body'],np.stack(poses),
        dict(hair=169,ear=31,knot=21,coat=94,sleeve=43,apron=57,pant=36,straw=62))
    t=collapse(table,D['table'],np.array([table.V]),dict(wood=16,stone=22,iron=14,handle=8))
    D['body']=compact(body,b)
    D['table']=compact(table,dishes_low(table,t))
    total=sum(s.cost() for s in skins)
    print('Final triangle count',total)
    assert 3300<=total<=3500
