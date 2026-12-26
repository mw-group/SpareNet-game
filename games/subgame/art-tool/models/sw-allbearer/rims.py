from form import *
# Outer contours of the forearm, legs, head and coat in the main pose. Trace the
# edge in both directions so that steep foreshortening doesn't widen the brush.
class Contour:
    def __init__(self,m):
        from motion import pose
        self.pos=pose('stoops',49).skin(m);self.lines={}
        def family(k):
            if k.startswith(('thumb','palm')) or 'digit' in k:return 'hands'
            if k.startswith('sleeve'):return 'sleeves'
            if k.startswith('leg'):return 'legs'
            if k in ('front','back'):return 'coat'
            if k in ('portrait','hair'):return 'head'
        self.group={k:family(k) for k in set(m.tags)}
        for group in set(self.group.values()):
            if not group:continue
            for side in (-1,1):
                tri=self.pos[m.F[[self.group[k]==group for k in m.tags]]]*v(side,1,1)
                for dim in [0,2]:
                    line=np.full(1301,-2.)
                    for a,b in zip(tri.transpose(1,0,2),np.roll(tri,1,1).transpose(1,0,2)):
                        for p,q in zip(a,b):
                            i,j=p[dim],q[dim]
                            if i>j:p,q=q,p;i,j=j,i
                            if j<0 or i==j:continue
                            lo=max(0,math.ceil(i*300));hi=math.floor(j*300)+1
                            if lo>=hi:continue
                            line[lo:hi]=np.maximum(line[lo:hi],p[2-dim]+(q[2-dim]-p[2-dim])*(np.arange(lo,hi)/300-i)/(j-i))
                    self.lines[group,side,dim]=line
        # Use world-space distance to actual contour edges. A projection
        # alone would produce a broad white stripe on a glancing surface.
        self.outline=defaultdict(list);edges=defaultdict(list)
        for i,tri in enumerate(m.F):
            x,y,z=self.pos[tri]
            facing=np.cross(y-x,z-x)[1]>0
            for a,b in zip(tri,np.roll(tri,-1)):edges[min(a,b),max(a,b)].append((facing,i))
        for (a,b),((front,i),(back,j)) in edges.items():
            if front==back:continue
            p,q=self.pos[[a,b]]
            x,y,z=(p+q)*.5
            for g in set([self.group[m.tags[i]],self.group[m.tags[j]]])-{None}:
                s=1 if x>=0 else -1
                def L(axis,r):return self.lines[g,s,axis][max(0,min(1300,round(300*r)))]
                if L(2,z)-abs(x)<.012 or (g in ('sleeves','head') and L(0,abs(x))-z<.014):
                    self.outline[g].append((p,q))

    def apply(self,k,values,P,gr,dry):
        group=self.group[k]
        if not group:return values
        x,y,z=P.T
        u=np.abs(x)
        def distance(dim,a,b):
            l=np.clip(np.rint(a*300).astype(int),0,1300)
            return np.where(x>0,self.lines[group,1,dim][l],self.lines[group,-1,dim][l])-b
        d=distance(2,z,u)
        if group in ['head','sleeves']:d=np.minimum(d,distance(0,u,z))
        grain=.63+.24*np.sin(13*z+u*16)+.22*np.sin(26*z+u*18)+.018*gr+.24*dry
        weight=np.clip(grain*1.4-.25,0,1)
        if group=='legs':weight*=np.clip((1.31-z)*7,0,1)*np.clip((z-.082)*12,0,1)
        if group=='hands':weight*=np.clip((1.21-z)*10,0,1)*np.clip((z-.119)*9,0,1)
        if group=='sleeves':weight*=np.clip((z-1.074)*12,0,1)
        if group=='coat':weight*=np.clip((1.861-z)*6,0,1)
        if group=='head':weight*=np.clip((z-3.436)*14,0,1)*np.clip((-1.22-y)*8,0,1)
        mask=d<.046
        pts=P[mask];dst=np.full(len(pts),10.)
        for a,b in self.outline[group]:
            f=b-a
            test=(np.abs(pts[:,2]-a[2])<abs(f[2])+.03)&(np.abs(pts[:,0]-a[0])<abs(f[0])+.03)
            sub=pts[test]-a
            t=np.clip((sub@f)/max(1e-6,f@f),0,1)
            dst[test]=np.minimum(dst[test],np.linalg.norm(sub-t[:,None]*f,axis=1))
        weight[~mask]=0
        weight[mask]*=np.clip((.0185-dst+gr[mask]*.00008)/.008,0,1)
        if group=='coat':weight*=.69
        if group=='legs':weight*=.81
        if group=='hands':weight*=.67
        # diffuse edge light in the dark skin behind the thin paper strokes
        if group in ('sleeves','legs','hands','head'):
            soft=np.clip((.056-d)/.05,0,1)*np.clip(.72+.25*dry+.003*gr,0,1)
            if group=='hands':soft*=.64
            if group=='head':soft*=np.clip((z-3.279)*5,0,1)
            values=values+(179-values)*soft*.42
        return values+(244-values)*weight
