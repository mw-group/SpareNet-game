# Each entry is a station on the curving street, west to east.
# x, y, foundation level, roof span, length, height, facing, chimney side
lots=[
 (-9.22,-1.44,.68,3.72,3.13,3.83, 12,-1),
 (-6.03, 2.51,1.67,3.44,3.00,3.58,-8,0),
 (-2.10,  .05,2.80,4.46,3.65,4.72, 5,-1),
 ( 2.19, 2.33,2.61,3.94,3.20,4.43,-7,1),
 ( 5.65,-1.81,1.42,3.54,2.93,3.63,-9,0),
 ( 9.50, .46,.55,3.42,3.00,3.28,-15,-1)]
class Cottage:
    def __init__(self,n,lot):
        self.x,self.y,self.z,self.w,self.d,self.h,a,self.flue=lot
        self.sn=sin(radians(a));self.cs=cos(radians(a))
        self.n=n; self.p=[]
    def point(self,u,v,h=0):
        x=u*self.w;y=v*self.d
        return (self.x+x*self.cs-y*self.sn,self.y+y*self.cs+x*self.sn,self.z+self.h*h)
    def local(self,x,y):
        x=x-self.x;y=y-self.y
        return self.cs*x+self.sn*y,-self.sn*x+self.cs*y
    def sdf(self,x,y):
        u,v=self.local(x,y)
        a=np.abs(u)-.397*self.w;b=np.abs(v)-.407*self.d
        return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(0,np.maximum(a,b))
    def build(self,s):
        n=self.n
        # Sweep the profile of the gable through a swell in the middle of the roof.
        # In the chimney bay the middle section forks around the opening.
        X=[-.397,-.452,-.500,-.458,-.247,-.083,0,.083,.247,.458,.500,.452,.397]
        z0=.46 if n in (0,1,4,5) else .50
        Z=[z0,z0+.008,z0+.096,z0+.197,.797,.963,1,.963,.797,z0+.197,z0+.096,z0+.008,z0]
        V=[245,232,196,167,112,64,40,64,112,167,196,232,245]
        com=[.407,.472,.476,.490,.50,.485,.478,.485,.50,.490,.476,.472,.407]
        ends=[];Base=[]
        for end in [-1,1]:
            typ='front' if end==-1 else 'back'
            tile,coords=gables[typ,n]
            base=[s.vert(*self.point(a,.407*end)) for a in (-.397,.397)]
            Base.append(base)
            roof=[s.vert(*self.point(x,end*y,z)) for x,y,z in zip(X,com,Z)]
            apex=s.vert(*self.point(0,end*.419,.804))
            ends.append(roof)
            pts=roof+[apex]+base
            def patch(ids):
                if end==1:ids=ids[::-1]
                s.patch([pts[k] for k in ids],[tile(coords[k]) for k in ids])
            patch([14,15,12,0])
            patch([0,12,13])
            for k in range(12):patch([13,k+1,k])
        self.p=Base[0]+Base[1][::-1]
        side=rects['side%d'%n]
        def walluv(t,v):
            return side.uv((t-33)/447,(v-34)/442)
        for e,k in [(0,0),(1,12)]:
            q=[Base[0][e],ends[0][k],ends[1][k],Base[1][e]]
            uv=[walluv(u,v) for u,v in [(50,472),(50,245),(462,245),(462,472)]]
            if e==1:q=q[::-1];uv=uv[::-1]
            s.patch(q,uv)
        # Rows run from the street to the rear garden.
        cut={-1:4,1:7,0:-8}[self.flue]
        rows=[]
        for i in range(13):
            row=[]
            m=min(i,12-i)
            uh=[50,36,31,39,41,45,48][m]
            vi=V[i]
            row.append((ends[0][i],walluv(uh,vi)))
            if m>=2:
                hole=i in (cut,cut+1)
                for t in ([.012,.204] if hole else [.032*sin(i*.85+n)]):
                    x=X[i]*(1.042 if m<4 else 1)
                    z=Z[i]+[-.01,-.01,-.025,-.007,.015,.027,.033][m]
                    if hole:
                        x+=.050*self.flue
                        z-=.052+.005*t
                    k=s.vert(*self.point(x,t,z))
                    row.append((k,walluv(256+t*449,vi+(-7 if m==2 else 0))))
            row.append((ends[1][i],walluv(512-uh,vi)))
            rows.append(row)
        def panel(points):
            s.patch([p[0] for p in points],[p[1] for p in points])
        for i,(a,b) in enumerate(zip(rows,rows[1:])):
            panel([a[0],b[0],b[1],a[1]])
            if len(a)==2 and len(b)==2:continue
            if len(a)>2 and len(b)>2:panel([a[-2],b[-2],b[-1],a[-1]])
            if len(a)<len(b):panel([a[1],b[1],b[2]])
            if len(a)>len(b):panel([a[1],b[1],a[2]])
            if i==cut:
                self.stack(s,[a[1][0],b[1][0],b[2][0],a[2][0]])
    def stack(self,s,base):
        c=np.mean([s.v[k] for k in base],axis=0)
        rise=self.z+self.h*(1.100 if self.n==2 else 1.128)
        courses=[base]
        for ht,flare in [(rise-.225,1.18),(rise,.92)]:
            courses.append([s.vert(*((np.array(s.v[k])-c)*flare+c)[:2],ht) for k in base])
        for j,(a,b) in enumerate(zip(courses,courses[1:])):
            for i in range(4):
                k=(i+1)%4
                tile=rects['stone%d'%(int(i in (1,2)))]
                # Level courses on the sloping cut through the snow.
                height=(rise-.225)-min(s.v[p][2] for p in base)
                ids=[a[i],a[k],b[k],b[i]]
                def course(p):
                    return .02 if s.v[p][2]>rise-.1 else .25+.72*(rise-.225-s.v[p][2])/height
                s.patch(ids,[tile.uv(u,course(p)) for u,p in zip([0,1,1,0],ids)])
        s.patch(courses[-1],[rects['cap'](uv) for uv in [(0,0),(1,0),(1,1),(0,1)]])
gables={}
def cottages_paint():
    # Use the painted contour of each gable to pin the UVs at the lip,
    # the two tangencies of its rising curve, and the crown.
    for typ,src,ty,th in [('front','gable',374,160),('back','reverse',548,124),('side','eaves',686,120)]:
        sheet=paint(src)
        for n in range(6):
            x=(n%3)*512; y=(n//3)*512
            p=sheet[y:y+512,x:x+512].copy()
            visible=(p[:,:,0]>55)|(p[:,:,1]>57)|(p[:,:,2]>108)
            mid=256
            yt=visible.argmax(axis=0)
            yb=511-visible[::-1].argmax(axis=0)
            # Extrude colour from the painted contour into the unused gutter
            # without an alpha channel or a dark outline.
            for j in range(28):
                q=~visible
                if not q.any():break
                for axis,offset in [(1,1),(1,-1),(0,1),(0,-1)]:
                    mask=np.roll(visible,offset,axis=axis)&~visible
                    p[mask]=np.roll(p,offset,axis=axis)[mask]
                    visible|=mask
            p[~visible]=[232,189,196]
            # Faint warm haze on the walls, let the candlelight through.
            b=np.arange(512)[:,None]
            p=mix(p,[225,175,187],.11*smooth((220-p.mean(axis=2))/135))
            p=mix(p,[255,222,222],.08*smooth((b-361)/80))
            p=decorate(p,n,typ)
            if typ=='side':
                Tile('side%d'%n,15+n*168,ty,154,th,p[34:477,33:481])
                continue
            ylip=[255,255,239,235,254,255][n]
            if typ=='back':ylip=254
            xb=[76,76,80,88,74,73][n] if typ=='front' else 76
            xf=[51,52,55,59,50,49][n] if typ=='front' else 51
            xe=[31,31,28,37,30,30][n] if typ=='front' else 30
            yc=[217,217,204,201,216,215][n] if typ=='front' else 217
            left=[(xb,ylip-1),(xf,ylip-6),(xe,yc)]
            right=[(512-xp,yp) for xp,yp in left]
            for xp in [xe+21,144,211]:
                left.append((xp,yt[xp]+6))
                right.append((512-xp,yt[512-xp]+6))
            coords=left+[(256,yt[mid]+4)]+right[::-1]+[(256,109),(xb,yb[xb]-5),(512-xb,yb[512-xb]-5)]
            tile=Tile(typ+str(n),15+n*168,ty,154,th,p[18:478,18:495])
            gables[typ,n]=tile,[((x-18)/476,(y-18)/459) for x,y in coords]
    # Small planar islands for the two lit directions on the stacks.
    stone=paint('reverse')[423:470,75:163]
    snow=paint('eaves')[95:222,134:290]
    stone=np.vstack([stone,stone[:,::-1],stone])
    for i in range(2):
        block=scale(stone,180,248)
        block=mix(block,[82,52,78],.27+.25*i)
        block[:21]*=.77
        block[-54:]=mix(block[-54:],[232,192,214],smooth(np.linspace(0,1,54))[:,None]*.66)
        hood=scale(snow,180,84)
        Tile('stone%d'%i,800+106*i,820,92,139,np.vstack([hood,block]))
    Tile('cap',800,973,197,41,paint('snow')[:180,:360])
