"""Surface patches, in metres. Rings wind anticlockwise, starting on local X."""
from assets import *
from math import sin,cos,pi,sqrt
from itertools import accumulate
Z=np.array([0.,0.,1.])
def xyz(x,y,z=0):return np.array([x,y,z],float)
def vec(a):return xyz(cos(a),sin(a))
def unit(v):return v/np.linalg.norm(v)
def cross(v,w):return np.cross(v,w)
def polar(a,r):return np.array([.5+.5*r*cos(a),.5+.5*r*sin(a)])

# Pixel coordinates from lower left. Six texels of bleed on each side.
boxes={}
def tile(n,x,y,w,h):boxes[n]=(x+6,y+6,w-12,h-12)
for i in range(2):tile('soil'+str(i),416*i,0,416,416)
tile('cap',832,0,192,192)
tile('gill',832,192,120,120)
tile('stipe',952,192,72,120)
tile('bark',832,312,192,104)
for i in range(6):
    tile('petal'+str(i),120*i,416,120,144)
    tile('calyx'+str(i),93*i,560,93,112)
tile('berry',560,560,160,112)
for i in range(3):tile('fall'+str(i),720+i*100,416,100,176)
tile('twig',720,592,304,80)
for i in range(4):tile('leaf'+str(i),144*i,672,144,352)
for i in range(2):tile('sedge'+str(i),576+128*i,672,128,352)
tile('cane',832,672,96,352)
tile('rush',928,672,96,352)

class Surface:
    def __init__(self):
        self.v=[];self.tri=[];self.uv=[];self.lab=[]
    def pt(self,p):self.v.append(np.array(p));return len(self.v)-1
    def face(self,key,idx,t):
        assert len(set(idx))==3
        q=np.array(t)
        assert np.all(q>=-.001) and np.all(q<=1.001),(key,t)
        self.tri.append(idx)
        self.uv.append((np.array(boxes[key][:2])+q*np.array(boxes[key][2:]))/1024.)
        self.lab.append(key)
    def mapped(self,key,idx,uv):self.face(key,idx,[uv[j] for j in idx])
    def circle(self,c,n,r,phase=0,X=vec(0),Y=vec(pi/2)):
        return [self.pt(c+r*(X*cos(a)+Y*sin(a))) for a in np.arange(n)*2*pi/n+phase]
    def join(self,key,lower,upper,uv=None,span=(0,1),u=(0,1),skip=()):
        n,m=len(lower),len(upper)
        i=j=0
        def t(x,y):return [u[0]+x*(u[1]-u[0]),span[y]]
        while i<n or j<m:
            if (i+.5)*m <= (j+.5)*n:
                q=(lower[i%n],lower[(i+1)%n],upper[j%m])
                ts=[t(i/n,0),t((i+1)/n,0),t(j/m,1)]
                i+=1
            else:
                q=(lower[i%n],upper[(j+1)%m],upper[j%m])
                ts=[t(i/n,0),t((j+1)/m,1),t(j/m,1)]
                j+=1
            if set(q) not in skip:
                if uv is None:self.face(key,q,ts)
                else:self.mapped(key,q,uv)
    def fan(self,key,r,tip,uv=None,span=(0,1),u=(0,1),rev=False):
        for i,a in enumerate(r):
            q=[a,r[(i+1)%len(r)],tip]
            if rev:q=q[::-1]
            if uv is not None:self.mapped(key,q,uv)
            else:
                x=u[0]+(u[1]-u[0])*i/len(r)
                dx=(u[1]-u[0])/len(r)
                self.face(key,q,[(x,span[0]),(x+dx,span[0]),(x+.5*dx,span[1])])
    def fit(self,name):
        f=GLB(name)
        v=np.array(self.v)
        self.v=(v-v.min(0))*f.d/np.ptp(v,0)+f.lo
        self.tri=np.asarray(self.tri)
        self.uv=np.asarray(self.uv)
        assert len(self.tri)<=limit[name],(name,len(self.tri))
        return self

def flower(s,c,r,col,normal,phase,side,lean):
    # A leaf is grown through an opening in the triangular stalk. The corolla
    # opens straight out of the neck and is sewn back across the scalloped rim.
    N=unit(xyz(*normal,1))
    X=unit(cross(vec(pi/2),N));Y=cross(N,X)
    def offset(a,w,h):return c+r*(w*(cos(a)*X+sin(a)*Y)+N*h)
    mouth=c-N*r*.31
    bend=mouth-xyz(*lean)*.60
    bend[2]=mouth[2]*.44
    base=mouth-xyz(*lean)
    base[2]=-.062 if normal[1]<=-.49 else -.02
    a=side-pi/3
    b=s.circle(base,3,.015,a)
    k=s.circle(bend,3,.0125,a) if normal[1]<=-.49 else [s.pt(bend+.0125*vec(a+i*2*pi/3)) for i in (0,1)]
    h=s.circle(mouth,3,.0115,a)
    if len(k)==3:
        s.join('twig',b,k,span=(0,.48),skip=[{b[1],k[1],k[0]}])
        s.join('twig',k,h,span=(.48,1))
    else:
        s.face('twig',[b[0],b[1],k[0]],[(0,0),(.333,0),(0,.48)])
        s.face('twig',[k[0],k[1],h[0]],[(0,.48),(.333,.48),(0,1)])
        s.face('twig',[h[0],k[1],h[1]],[(0,1),(.333,.48),(.333,1)])
        for i in [1,2]:
            left=[b[i],b[(i+1)%3],h[(i+1)%3],h[i]]
            ts=[(i/3,0),((i+1)/3,0),((i+1)/3,1),(i/3,1)]
            for j in range(4):
                if j!=(3 if i==1 else 1):
                    s.face('twig',[left[j],left[(j+1)%4],k[i%2]],[ts[j],ts[(j+1)%4],(1/3 if i==1 else 1,.48)])
    # The lower edge of the new leaf is tucked into a stalk node
    node=s.pt((s.v[k[0]]+s.v[k[1]])*.5+vec(side)*.016-Z*.017)
    s.face('twig',[b[1],k[1],node],[(.333,0),(.333,.48),(.167,.37)])
    s.face('twig',[b[1],node,k[0]],[(.333,0),(.167,.37),(0,.48)])
    D=vec(side); W=vec(side+pi/2)
    L=r*1.12
    p=bend+L*(D*.49+Z*.32)
    rim=[s.pt(p+W*.029+Z*.004),s.pt(p-W*.029-Z*.004),s.pt(p+D*.009-Z*.016)]
    end=s.pt(bend+L*(D*.98+Z*.65)+W*.014)
    start=[k[1],k[0],node]
    key='leaf1' if col in (2,3,4,5) else 'leaf0'
    # Leaf coordinates run from one margin through the midrib to the other.
    for i in range(3):
        j=(i+1)%3
        tx=[.06,.94,.50,.06]
        for tri,ts in [([start[i],start[j],rim[i]],[(tx[i],.22),(tx[i+1],.22),(tx[i],.52)]),
                       ([rim[i],start[j],rim[j]],[(tx[i],.52),(tx[i+1],.22),(tx[i+1],.52)]),
                       ([rim[i],rim[j],end],[(tx[i],.52),(tx[i+1],.52),(.50,.98)])]:
            s.face(key,tri,ts)
    rim=[];uv={}
    petals=5 if len(k)==3 else 4
    for i in range(petals):
        for d,w,z in [(-.5,.535,.056),(-.304,.866,.203),(.013,.998,.286),(.299,.86,.218)]:
            turn=(i+d)*2*pi/petals
            ang=phase+turn
            idx=s.pt(offset(ang,w*(1+.032*sin(i*2.6+phase)),z+.090*sin(ang*3+.5)))
            rim.append(idx)
            uv[idx]=polar(turn,w)
    tip=s.pt(c+N*.148*r)
    uv[tip]=(.5,.5)
    s.fan('petal'+str(col),rim,tip,uv)
    # Map the back of the blossom onto the painted star of green sepals.
    for i,k in enumerate(h):
        uv[k]=polar(a+2*pi*i/3-phase,.13)
    d=round((a-phase+pi/petals)*len(rim)/(2*pi))%len(rim)
    s.join('calyx'+str(col),h,rim[d:]+rim[:d],uv)

def field(s,n):
    # x y head height, radius, petal colour, head tilt, rotation, leaf direction
    if n==0:
        data=[(-.214,.050,.175,.088,0,-.16,-.28,.1,2.8),
              (.055,.103,.175,.081,1,.29,-.16,-.6,.35),
              (-.375,-.337,.230,.094,1,-.31,-.27,.52,-.18),
              (-.037,-.131,.202,.094,0,.19,-.38,.72,3.6),
              (-.202,.305,.158,.082,1,.11,.20,.81,.19),
              (.298,-.221,.176,.085,1,.30,-.32,-.21,2.7)]
    else:
        data=[(.265,-.074,.230,.099,5,.22,-.33,.70,3.46),
              (-.385,-.084,.260,.103,3,-.24,-.36,.10,.45),
              (-.145,.231,.249,.097,3,-.22,.23,-.43,3.65),
              (.117,.232,.215,.091,5,.25,.16,.35,3.31),
              (.485,.173,.234,.093,3,.36,-.28,.91,-1.56),
              (-.065,-.033,.167,.080,3,.03,-.40,.27,.25)]
    for i,(x,y,z,r,col,nx,ny,phase,side) in enumerate(data):
        flower(s,xyz(x,y,z),r,col,(nx,ny),phase,side,(nx*.14,ny*.091))

def blade(s,key,rings,tip,quad=True,stops=(0,.42,.74,1),shade=False):
    # The crease runs the length of the leaf. Separate front & back
    # mappings keep the rib centred even on a blade turned on edge.
    n=4 if quad else 3
    us=[.5,1,.5,0,.5] if quad else [0,1,.5,0]
    for layer,(r,next_r) in enumerate(zip(rings,rings[1:]+[None])):
        for i in range(n):
            j=(i+1)%n
            back=(i in ((0,3) if quad else (1,2)))
            u,v=us[i],us[i+1]
            a,b=stops[layer:layer+2]
            if back and (quad or len(rings)<4):a,b=a*.86,b*.86
            elif not back and not quad and len(rings)==4:a,b=a*.91,b*.91
            if shade:a,b=a*.91,b*.91
            if next_r is None:
                s.face(key,[r[i],r[j],tip],[(u,a),(v,a),(.50,b)])
            else:
                s.face(key,[r[i],r[j],next_r[i]],[(u,a),(v,a),(u,b)])
                s.face(key,[next_r[i],r[j],next_r[j]],[(u,b),(v,a),(v,b)])

def tuft(s,n):
    # Arch the blades around a shared seven-way crown. The central ridge
    # is continuous from the root to the point, with a slight twist along it.
    C=xyz(.004,.0)
    # azimuth, tip position, crest height, half width, twist
    profiles=[
        (.02,(.315,-.005,.151),.194,.069,-.53),
        (.94,(.165,.165,.205),.233,.062,.58),
        (1.76,(-.071,.068,.322),.322,.052,-.37),
        (2.71,(-.289,.114,.169),.206,.068,.47),
        (3.54,(-.251,-.118,.114),.148,.057,.58),
        (4.4,(-.042,-.204,.099),.148,.060,-.44),
        (5.421,(.165,-.143,.179),.194,.057,.59)]
    shared=[s.pt(C+.078*vec((p[0]+q[0])*.5)-Z*.062) for p,q in zip(profiles,profiles[1:]+[(2*pi+.02,)])]
    centre=s.pt(C+Z*.041)
    for i,(a,point,height,w,roll) in enumerate(profiles):
        D=vec(a);W=cross(Z,D)
        tip=xyz(*point)
        rings=[[shared[i-1],shared[i],centre]]
        if i==2:steps=[(.061,.35,.67,.06),(.060,.64,.99,.145),(.072,.85,.67,.34)]
        else:steps=[(.105,.466,.649,.52),(.46*np.linalg.norm(tip[:2])+.019,.825,1.,1.44),(.716*np.linalg.norm(tip[:2]),.97,.775,8.)]
        for j,(dist,h,width,f) in enumerate(steps):
            N=unit(D-f*Z)
            B=unit(W+roll*N*(j+.5)*.43)
            N=unit(N-W*roll*(j+.5)*.43)
            p=C+dist*D+Z*h*height+W*(tip@W)*(.08,.34,.68)[j]+W*.013*sin(i*4)*[.28,.83,.79][j]
            b=B*w*width
            rings.append([s.pt(p-b+N*.008),s.pt(p+b+N*.008),s.pt(p-N*width*.021)])
        blade(s,'leaf'+str(n),rings,s.pt(tip),False,(0,.32,.57,.777,1),shade=i in (1,4))
    if n<2:
        col=2 if n==0 else 4
        flower(s,xyz(-.163,-.178,.301),.113,col,(-.28,-.59),.36,3.25,(-.075,-.042))
        flower(s,xyz(.182,-.177,.267),.103,col,(.37,-.5),-.25,-.41,(.086,-.026))

def verge(s,n):
    # Three little fans along the path. Each blade shares its first seam
    # with its neighbour. The folds face the path and the tips roll forward.
    for base,targets in [
        ((-.335,.0),[(-.47,-.049,.123),(-.291,.080,.232),(-.215,-.112,.194)]),
        ((-.006,.027),[(-.163,-.052,.17),(-.059,-.168,.162),(.06,.090,.212),(.165,-.085,.128)]),
        ((.308,-.007),[(.212,-.114,.151),(.383,.032,.235),(.47,-.069,.18)])]:
        C=xyz(*base)
        width=.052
        ends=[s.pt(C+xyz((i-len(targets)/2)*width,0,-.06)) for i in range(len(targets)+1)]
        back=s.pt(C+xyz(0,.094,-.06))
        for j,(x,y,z) in enumerate(targets):
            d=xyz(x,y)-C
            
            start=C+xyz((j+.5-len(targets)/2)*.078,0)
            root=[ends[j],ends[j+1],back]
            r=[root]
            for u,portion,wide in [(.37,.124,.035),(.735,.529,.031)]:
                p=start+(d+C-start)*portion+Z*(u*z)
                a=(x-C[0])*(2.6 if y<0 else -2.8)+.24*sin(x*50+u)
                W=vec(a)
                D=unit(cross(W,Z)+Z*(.46 if y>0 else -.46)*u)
                r.append([s.pt(p-W*wide+D*.008),s.pt(p+W*wide+D*.008),s.pt(p-D*.026)])
            tip=s.pt(xyz(x,y,z))
            blade(s,'leaf'+str(n),r,tip,False,shade=(j==0))

def autumn(s):
    # Two chanterelle-coloured woodland mushrooms with rolled lips.
    for pos,scale in [(xyz(.092,-.05),1.),(xyz(-.128,-.145),.71)]:
        tilt=1 if scale==1 else -1
        X=unit(xyz(1,0,-.096*tilt));Y=unit(xyz(.008*tilt,1,.083));N=cross(X,Y)
        c=pos+Z*.121*scale
        b=s.circle(pos-xyz(.019*tilt,-.005)*scale,6,.048*scale)
        m=s.circle(pos+xyz(-.014*tilt,0,.066)*scale,6,.031*scale)
        h=s.circle(c,6,.034*scale,0,X,Y)
        s.join('stipe',b,m,span=(0,.55));s.join('stipe',m,h,span=(.55,1))
        uv={j:polar(i*pi/3,.25) for i,j in enumerate(h)}
        def circ(r,z,t):
            arr=[]
            for i in range(10):
                a=i*pi/5
                q=1+.028*sin(3*a+tilt)+.03*cos(4*a)
                j=s.pt(c+scale*(r*q*(cos(a)*X+sin(a)*Y)+N*(z+.005*sin(3*a+.3))))
                uv[j]=polar(a,t)
                arr.append(j)
            return arr
        lip=circ(.129,.011,.985)
        s.join('gill',h,lip,uv)
        middle=circ(.100,.062,.71)
        s.join('cap',lip,middle,uv)
        tip=s.pt(c+N*.101*scale-X*.010*scale*tilt);uv[tip]=(.5,.5)
        s.fan('cap',middle,tip,uv)
    # Each leaf has a folded top, a shaded underside, and a curled tip.
    for i,(x,y,a,r,col) in enumerate([
        (-.226,.246,-33,.107,0),(-.499,-.211,-136,.104,1),(-.047,-.442,-18,.112,2),
        (.416,-.328,63,.108,0),(-.548,-.008,41,.101,1),(.121,.383,22,.113,2),
        (.003,.118,-126,.111,0),(-.307,-.295,145,.102,1),(-.069,.366,97,.087,2),
        (-.202,-.44,50,.086,0),(.301,.108,-62,.106,1)]):
        C=xyz(x,y,.0);D=vec(a*pi/180);W=cross(D,Z)
        uv={}
        ring=[]
        for u,v,z in [(0,-1,.1),(.55,-.33,.03),(.48,.23,.12),(0,1,.35),(-.53,.2,.09),(-.54,-.4,0)]:
            p=s.pt(C+r*(W*u+D*v+Z*z))
            ring.append(p);uv[p]=(.5+u*.86,.5+v*.488)
        top=s.pt(C+Z*.027);bottom=s.pt(C+Z*.003)
        uv[top]=uv[bottom]=(.50,.455)
        s.fan('fall'+str(col),ring,top,uv)
        s.fan('fall'+str(col),ring,bottom,uv,rev=True)

def berries(s):
    for i,(x,y,z,bx,by) in enumerate([(.198,-.111,.301,.103,-.05),(-.407,-.11,.39,-.213,-.04),
                                        (-.324,.184,.368,-.142,.113),(-.028,.042,.32,.0,.015)]):
        r=[.057,.062,.051,.061][i]
        C=xyz(x,y,z);B=xyz(bx,by,-.037)
        bend=(C+B)*.5+vec(i*3.5-1.1)*.038
        direction=unit(C-bend)
        X=unit(cross(vec(pi/2),direction));Y=cross(direction,X)
        T=xyz(x,y,z)-direction*r*.92
        b=s.circle(B,3,.019)
        m=s.circle(bend,3,.016)
        t=s.circle(T,3,.0125,0,X,Y)
        s.join('bark',b,m,span=(0,.49))
        # Swollen bud scars cut into the outline at the crook of the stem.
        s.join('bark',m,t,span=(.49,1))
        if i in (0,1):
            a,bp,c=s.tri[-6]
            k=s.pt((s.v[a]+s.v[bp])*.5+vec(pi/3)*.018+Z*.018)
            s.tri.pop(-6);s.uv.pop(-6);s.lab.pop(-6)
            uv={a:(0,.49),bp:(1/3,.49),c:(0,1),k:(.167,.575)}
            for f in [[a,bp,k],[bp,c,k],[c,a,k]]:s.mapped('bark',f,uv)
        bottom=s.circle(C-direction*.391*r,6,.904*r,0,X,Y)
        top=s.circle(C+direction*.405*r,7,.909*r,.2,X,Y)
        apex=s.pt(C+direction*r*.95)
        uv={}
        for ring,radius,phi in [(bottom,.833,0),(top,.616,.2)]:
            for j,k in enumerate(ring):uv[k]=polar(2*pi*j/len(ring)+phi,radius)
        uv[apex]=(.5,.5)
        # Dark reflected colour under the berry, painted in the corner
        # of the same patch as the blushed skin.
        s.join('berry',t,bottom,span=(.003,.122),u=(.002,.138))
        s.join('berry',bottom,top,uv)
        s.fan('berry',top,apex,uv)

def reeds(s):
    # Seed heads and stems are a single profile, with a small taper above
    # the seed head. The stems and leaf blades sway in the same breeze.
    for i,(x,y,bx,by,h) in enumerate([(.316,-.029,.40,.018,1.366),(.487,-.193,.433,-.182,.878),(.609,.079,.466,.055,1.132)]):
        a=xyz(bx,by,-.104)
        c=xyz(x,y,h-.165)
        b=(a+c)*.50+xyz(-.037+.022*i,.015)
        N=unit(c-b)
        X=unit(cross(vec(pi*.5),N));Y=cross(N,X)
        base=s.circle(a,4,.026)
        m=s.circle(b,4,.018)
        t=s.circle(c-N*.138,4,.014,0,X,Y)
        s.join('cane',base,m,span=(0,.5))
        s.join('cane',m,t,span=(.5,1))
        prev=t
        v=0
        for z,r,f in [(-.116,.045,.094),(-.063,.055,.27),(.080,.050,.74),(.111,.035,.86)]:
            q=s.circle(c+N*z,6,r,0,X,Y)
            s.join('rush',prev,q,span=(v,f))
            prev=q;v=f
        s.fan('rush',q,s.pt(c+N*.165),span=(v,1))
    for i,(x,y,dx,dy,h,w,a,col) in enumerate([
        (-.034,.106,-.168,.163,.866,.068,.45,0),(.092,.109,.215,.18,1.11,.072,-.32,0),
        (-.015,-.144,-.163,-.16,1.128,.063,-.75,1),(.113,-.222,.007,-.279,.64,.064,.33,0),
        (.153,-.125,.202,-.209,.957,.066,.35,1),(.288,.055,.285,.191,.755,.060,.1,1),
        (.335,-.172,.367,-.232,1.017,.052,.51,0),(.504,-.031,.635,-.095,.650,.059,-.3,0)]):
        A=xyz(x,y,-.104);B=xyz(dx,dy,h)
        D=xyz(dx-x,dy-y)
        steps=[(0,0,.55),(.392,.066,1.),(.748,.401,.785)]
        stop=(0,.45,.82,1.)
        if i in (0,2):
            steps.append((.931,.694,.51))
            stop=(0,.45,.82,.948,1.)
        rings=[]
        for t,bend,width in steps:
            p=A+D*bend+Z*(h+.104)*t
            W=vec(a+t*.72*sin(1.7*i))
            N=cross(W,Z)*.018*width
            rings.append([s.pt(p+N),s.pt(p+W*w*width),s.pt(p-N),s.pt(p-W*w*width)])
        blade(s,'sedge'+str(col),rings,s.pt(B),stops=stop,shade=i==5)

# Soil profile positions for both the sculpt and the paint.
sx=[-.607,-.542,-.38,-.034,.324,.521,.606]
sy=[-.607,-.543,-.454,-.356,-.248,-.157,-.046,.055,.158,.252,.356,.448,.543,.611]
def bed(s,n):
    key='soil'+str(n)
    grid=[];uv={}
    for j,y in enumerate(sy):
        row=[]
        for i,x in enumerate(sx):
            a=i in (0,6);b=j in (0,13)
            jitter=sin(i*14.1+j*3.2)
            u=x+(.006 if a else .017)*jitter
            v=y+(.005 if b else .012)*cos(j*8+i*2.3)
            if a and b:u*=.945;v*=.945
            dx=[0,.49,.906,1,.94,.62,0][i]
            z=.126+.009*sin(i+j*4)+.116*dx*[0,.14,.96,.97,.094,.08,.955,.93,.07,.12,.96,.93,.15,0][j]
            if a or b:z=.110+.008*jitter
            k=s.pt(xyz(u,v,z))
            row.append(k);uv[k]=(.5+x*.674,.5+y*.674)
        grid.append(row)
    for j in range(13):
        for i in range(6):
            a,b,c,d=grid[j][i],grid[j][i+1],grid[j+1][i+1],grid[j+1][i]
            if (i+j)%2 or (i,j)==(0,12):a,b,c,d=b,c,d,a
            s.mapped(key,[a,b,c],uv);s.mapped(key,[a,c,d],uv)
    ring=grid[0][:-1]+[r[-1] for r in grid[:-1]]+grid[-1][::-1][:-1]+[r[0] for r in grid[::-1][:-1]]
    # Sew the nonuniform top lattice to two softer, simpler perimeter loops.
    sides=[(-.603,-.664),(-.238,-.662),(.224,-.670),(.588,-.659)]
    def border(scale,z,r):
        res=[]
        for i in range(4):
            for j,(x,y) in enumerate(sides):
                if j==2 and scale<1:continue
                d=(x*vec(i*pi/2)+y*vec((i+1)*pi/2))
                if scale<1 and j==1:d=.66*(-vec((i+1)*pi/2))
                k=s.pt(d*scale+Z*(z+(.008*sin(i*6+j) if scale==1 else 0)))
                uv[k]=np.array([.5,.5])+r*d[:2]/.67
                res.append(k)
        return res
    base=border(.969,-.03,.495)
    bevel=border(1,.066,.443)
    s.join(key,base,bevel,uv)
    def corner(i):return ring[i%38]
    for i,(lo,hi) in enumerate([(0,6),(6,19),(19,25),(25,38)]):
        p=bevel[i*4:i*4+4]
        m=hi-lo
        offset=[round(m*q) for q in [0,.22,.5,.77,1.]]
        for j in range(4):
            for k in range(lo+offset[j],lo+offset[j+1]):s.mapped(key,[p[j],corner(k+1),corner(k)],uv)
            s.mapped(key,[p[j],bevel[(i*4+j+1)%16],corner(lo+offset[j+1])],uv)

def design(name):
    s=Surface()
    if name=='reed':reeds(s)
    else:
        n=int(name[-1])
        if name.startswith('posy'):
            if n<2:field(s,n)
            elif n==2:autumn(s)
            else:berries(s)
        if name.startswith('tuft'):tuft(s,n)
        if name.startswith('edge'):verge(s,n)
        if name.startswith('bed'):bed(s,n)
    return s.fit(name)
