"""Bake directional colour, ambient occlusion and painted motifs into the UV atlas.
No lighting or vertex tint is needed by the renderer.
"""
import bpy,numpy as np,math,os
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import sculpt as g
from numpy import sin,cos,exp,sqrt,pi,abs,minimum as mn,maximum as mx


def unit(p):
    return p/np.maximum(np.linalg.norm(p,axis=-1,keepdims=True),.00001)


def sat(t):return np.clip(t,0,1)


def ramp(a,b,x):
    t=sat((x-a)/(b-a))
    return t*t*(3-2*t)


def mix(a,b,t):
    t=np.asarray(t)
    if t.ndim:t=t[...,None]
    return np.asarray(a)*(1-t)+np.asarray(b)*t


def gauss(x):return exp(-x*x)


def bump(x,y):return exp(-x*x-y*y)


def palette(f,cols):
    c=np.asarray(cols)
    l=np.clip(f,0,.9999)*(len(c)-1)
    i=l.astype('i')
    return mix(c[i],c[i+1],l-i)


def disk(x,y,r,aa=.003):
    return ramp(r+aa,r-aa,sqrt(x*x+y*y))


def line(d,w,aa=.003):
    return ramp(w+aa,w-aa,abs(d))


def smoothnoise(u,v):
    i=np.floor(u).astype('i');j=np.floor(v).astype('i')
    s=u-i;t=v-j
    s=s*s*(3-2*s);t=t*t*(3-2*t)
    def hash2(x,y):
        a=sin(x*127.1+y*311.7+420.7)*43758.5453
        return 2*(a-np.floor(a))-1
    return (hash2(i,j)*(1-s)+hash2(i+1,j)*s)*(1-t)+(hash2(i,j+1)*(1-s)+hash2(i+1,j+1)*s)*t


def ambient(co,no,step=6):
    # cosine-weighted visibility on a subdivided version of each triangle.
    # Interpolate the same sample at both sides of every shared edge.
    mesh=BVHTree.FromPolygons(g.xyz,g.faces,all_triangles=True)
    rays=[]
    for k in range(116):
        z=(k+.5)/58-1
        a=k*2.399963
        rays.append(Vector((math.cos(a)*math.sqrt(1-z*z),math.sin(a)*math.sqrt(1-z*z),z)))
    def occ(p,n):
        N=Vector(n).normalized();P=Vector(p)+.004*N
        shadow=0
        for r in rays:
            c=N.dot(r)
            if c<=0:continue
            _,_,idx,d=mesh.ray_cast(P,r,.45)
            if idx is not None:
                shadow+=c*(1-d/.45)**2
        return shadow*4/len(rays)
    occlusion=np.zeros((len(g.faces),step+2,step+2))
    for i in range(step+1):
        for j in range(step+1-i):
            q=np.array([step-i-j,i,j])/step
            pts=np.einsum('ijk,j->ik',co,q)
            ns=np.einsum('ijk,j->ik',no,q)
            occlusion[:,i,j]=[occ(p,n) for p,n in zip(pts,ns)]
    return occlusion


def canvas(obj,size=1024):
    f=np.array(g.faces)
    co=np.array(g.xyz)[f]
    no=np.array([v.normal[:] for v in obj.data.vertices])[f]
    aot=ambient(co,no)
    st=aot.shape[-1]-2
    F=np.full((size,size),-1,dtype=int); U=np.zeros((size,size));V=U.copy()
    total=0
    for i,(a,b,c) in enumerate(np.array(g.uv)*size/1024):
        lo=np.floor(np.minimum.reduce([a,b,c])).astype(int)
        hi=np.ceil(np.maximum.reduce([a,b,c])).astype(int)
        yy,xx=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]]
        p=xx+.5-a[0];q=yy+.5-a[1]
        (dx,dy),(fx,fy)=b-a,c-a
        k=dx*fy-fx*dy
        assert abs(k)>.001,(i,'bad UV')
        u=(p*fy-q*fx)/k;v=(q*dx-p*dy)/k
        inside=(u>=-1e-8)&(v>=-1e-8)&(u+v<=1.0000001)
        m,l=yy[inside],xx[inside]
        total+=np.sum((F[m,l]!=-1)&(u[inside]>1e-6)&(v[inside]>1e-6)&(u[inside]+v[inside]<.999999))
        F[m,l]=i;U[m,l]=u[inside];V[m,l]=v[inside]
    print('coverage',np.mean(F>=0),'overlap',total,flush=True)
    assert total==0
    out=np.zeros((size,size,3))
    for tag in dict.fromkeys(g.tags):
        ii,jj=np.nonzero((F>=0)&(np.array(g.tags)[F]==tag))
        fi=F[ii,jj];u=U[ii,jj];v=V[ii,jj]
        bc=np.column_stack([1-u-v,u,v])
        def lerp(X):return np.einsum('ijk,ij->ik',X[fi],bc)
        points=lerp(co)
        norm=unit(lerp(no))
        field=lerp(np.array(g.fields))
        # Triangular interpolation inside the AO grid
        a=(u*st).astype(int);b=(v*st).astype(int)
        x=u*st-a;y=v*st-b
        ao=(aot[fi,a,b]*mx(0,1-x-y)+aot[fi,a+1,b]*mn(x,1-y)+
            aot[fi,a,b+1]*mn(1-x,y)+aot[fi,a+1,b+1]*mx(0,x+y-1))
        col=paint(tag,points,norm,field,ao)
        out[ii,jj]=col
    # extrude the border beyond the sampling margin
    live=F>=0
    for i in range(13*size//1024):
        for ax in [1,0]:
            m1=np.roll(live,1,axis=ax);m2=np.roll(live,-1,axis=ax)
            for d,m in [(1,m1),(-1,m2)]:
                where=(~live)&m
                out[where]=np.roll(out,d,axis=ax)[where]
                live|=m
    out[~live]=[165,56,46]
    return np.clip(out,0,255)

crimson=[[88,27,45],[139,36,48],[187,50,46],[222,70,55],[245,91,65],[255,131,79],[255,189,106]]
cream=[[145,63,52],[197,108,72],[232,161,106],[255,204,146],[255,229,183],[255,242,205]]
ivory=[[145,63,53],[207,128,93],[239,183,142],[255,224,182],[255,244,213],[255,252,231]]
gold=[[155,55,41],[209,86,41],[240,121,51],[255,165,79],[255,208,124],[255,242,186]]


def paint(tag,p,n,field,ao):
    x,y,z=p.T;nx,ny,nz=n.T
    X=abs(x)
    a,t=field.T
    # flow direction of the brush follows the plates
    A=(x+.33*y)*18;B=(z-.48*y)*18
    if tag in ('dome','stalk0','stalk1'):
        A=np.arctan2(x*.71,y)*12;B=np.hypot(x*.71,y)*27
    if tag.startswith(('claw','leg','arm')):
        A=a*(24 if tag.startswith('claw') else 14);B=t*17
    if tag=='belly':
        A=(z+.1*y-.32*x*x)*23;B=24*x
    flow=smoothnoise(A*.42,B*.55)
    j=smoothnoise(A*1.5,B*.67)
    mid=smoothnoise(A*3.2+.42*j+.7*flow,B*.89)
    hair=smoothnoise(A*7+1.5*flow+.7*j,B*1.73)
    grain=smoothnoise(209*(x+y*.71),209*(z-y*.47))
    brush=.40*flow+.54*j+.71*mid+.50*hair+.23*grain
    f=.523+.273*nz+.064*ny-.052*nx+.036*brush
    # Shared material at the borders of separate UV charts
    flare=.019*smoothnoise(x*42+y*11,z*38)+.013*smoothnoise(x*139+y*57,97*z)
    fold=palette(.418+.13*nz+.052*ny-.024*nx+flare-.13*ramp(.399,.45,z),crimson)
    wrist=palette(.294+.153*nz+.051*ny+flare,crimson)
    red=palette(f,crimson)
    c=red
    if tag=='dome':
        r=np.hypot(a,t)
        angle=np.arctan2(a,t)
        # Soft fluting and a narrow roll of light above the shadowed edge
        flute=cos(16*angle+.21*sin(angle*6)+.34*flow)
        lip=r+.004*brush
        base=.561+.129*nz+.047*ny-.031*nx+.060*brush
        base+=.038*flute*ramp(.29,.79,r)+.029*sin(2*angle+1)
        base+=.09*gauss((lip-.705)/.096)+.075*gauss((lip-.763)/.024)
        base-=.31*ramp(.778,.96,lip)+.104*ramp(.91,1,lip)
        c=palette(base,crimson)
        c=mix(c,[255,192,113],.68*gauss((lip-.748)/.021)*sat(.64+.41*flute+.32*j))
        c=mix(c,[255,233,159],.80*gauss((lip-.739)/.009)*sat(flute*1.1+.33*j))
        # painted shell grain, broken highlights
        c+=((gauss((r-.47)/.27)*mx(0,mid-.21)*17)[:,None])*[.34,.9,.8]
        for u,v,w,h in [(.325,.29,.011,.021),(.296,.3,.005,.009),(.309,.32,.006,.01),(.415,.237,.022,.043),(.375,.259,.012,.018),(.46,.184,.013,.019),(.531,.087,.018,.03),(.488,.091,.009,.013),(.525,-.09,.01,.015),(.474,-.157,.022,.038),(.452,-.209,.009,.015),(.438,-.166,.008,.01),(.494,-.09,.011,.02)]:
            dx=X-u;dy=y-v
            du=dx*.77+dy*.64*np.sign(v)
            dv=dy*.77-dx*.64*np.sign(v)
            h1=ramp(1.23,.82,sqrt((du/h)**2+(dv/w)**2)+brush*.11)
            c=mix(c,[255,207,136],h1*(.63+mid*.13))
        # Flecks of warm reflected sky follow the ridges
        h=angle+.004*mid
        r1=r+.008*mid
        for omega in [.372,.72,1.19,1.75,2.27,2.748]:
            w=abs(h)-omega
            hl=bump(w/.026,(r1-.675+.115*w)/.056)
            c=mix(c,[255,199,113],hl*.34)
        # Setting sun on the nape, projected across the actual 3D plates
        b=(y+.289)*.89+(z-.662)*.68+.0018*brush
        swell=.027*sin(12*x+.25)
        L=b-swell
        gate=ramp(.04,-.052,y)*ramp(.795,.70,r)
        sun=disk(x,b,.128,.0028)*ramp(.003,.009,L)*gate
        c=mix(c,palette(.653+.189*ramp(0,.127,b)+.034*brush,gold),sun)
        c=mix(c,[255,227,145],sun*ramp(.112,.132,np.hypot(x,b))*.60)
        for h,k,rw,rh in [(0,.18,.022,.03),(.114,.145,.017,.02),(.182,.088,.012,.015)]:
            d=abs(X-h)/rw+abs(b-k)/rh
            c=mix(c,[255,219,144],gate*ramp(1.15,.87,d+.06*mid))
        for d,w,rad,shift in [(0,.016,.277,-.014),(-.069,.022,.305,.018)]:
            F=(x-shift)/rad
            v=L-d-.041*F**3
            shape=w*sat(1-F*F)**.65
            wave=line(v,shape,.003)*ramp(1.01,.95,abs(F))*gate
            c=mix(c,[175,62,45],.42*line(v+.007,shape,.004)*ramp(1.01,.95,abs(F))*gate)
            c=mix(c,mix([255,196,124],[255,234,172],sat(.47+.21*brush+.4*v/w)),wave)
        c=mix(c,fold,ramp(.896,.992,r))
        c=mix(c,[82,22,39],.46*ramp(.911,.988,r))
    elif tag=='belly':
        front=ramp(-.1,.32,y)
        # Warm reflected colour under the brim, peach plates on the breast
        lower=.218-.135*(X/.44)**2-.28*mx(0,.055-y)
        mask=ramp(.531,.311,X+.411*(z-.264))*ramp(.115,.32,y)+ramp(lower+.055,lower-.013,z)
        mask=mx(mask,ramp(.244,.173,z)*ramp(.421,.226,X))
        mask=mn(1,mask)*ramp(.008,.134,t)
        v=.18+.491*ramp(0,.37,z)+.075*ny-.31*gauss(t/.135)+.044*brush
        belly=palette(v,cream)
        c=mix(fold,belly,mask)
        c=mix(c,[84,19,34],.54*gauss(t/.092))
        c=mix(c,[255,162,91],.26*gauss((z-.223+.036*x*x+.006*mid)/.024)*ramp(-.18,-.35,y))
        c=mix(c,[135,41,39],.15*gauss((t-.082)/.11))
        for h in [.258,.172]:
            d=z-h-.102*x*x+.001*brush
            m=mask*ramp(.424,.215,X)*front
            c=mix(c,[147,61,43],.30*gauss(d/.009)*m)
            c=mix(c,[255,236,182],.32*gauss((d+.014)/.013)*m)
        # Powdered cheeks and freckles
        dx=X-.234;dz=z-.378
        blush=bump(dx/.093,dz/.064)*front
        c=mix(c,[255,102,61],.75*blush)
        c=mix(c,[255,146,74],.26*disk(dx,dz*1.33,.078,.011)*front)
        for u,v,w in [(-.023,.016,.009),(.009,.025,.008),(.026,.001,.006),(-.008,-.006,.007)]:
            c=mix(c,[221,75,44],.78*disk(dx-u,dz-v,w,.003)*front)
        for u,v,w in [(-.052,.027,.007),(-.037,.036,.004),(.066,.024,.006)]:
            c=mix(c,[255,237,183],.9*disk(dx-u,dz-v,w,.002)*front)
        # Curved smile with turned ends
        ex=mn(X,.088)
        d=z-.357-.042*(ex/.088)**2
        dist=np.hypot(mx(0,X-.088),d/sqrt(1+(10*ex)**2))
        c=mix(c,[255,238,188],.70*front*gauss(np.hypot(mx(0,X-.088),d+.017)/.013))
        c=mix(c,[203,83,47],.31*front*gauss(dist/.024))
        c=mix(c,[100,37,30],front*ramp(.0125,.007,dist-.003*(ex/.088)**5))
    elif tag.startswith('eye'):
        c=palette(.645+.302*nz+.048*ny-.039*nx+.019*brush,ivory)
        c=mix(c,[136,45,38],ramp(.067,-.011,t))
        # Dark limbal ring, chestnut iris, amber bounce, double catchlight
        u=(x-.192*np.sign(x))/.093
        v=(z-1.005)/.098
        r=np.hypot(u,v)
        gate=ramp(.22,.286,y)
        c=mix(c,[188,93,57],.50*gate*gauss((r-1)/.084))
        c=mix(c,[64,22,22],ramp(1.022,.972,r)*gate)
        iris=ramp(.90,.84,r)*gate
        spokes=sin(32*np.arctan2(u,v)+.8*flow)
        q=sat(.42-.49*v+.044*spokes+.077*brush)
        c=mix(c,palette(q,[[56,20,26],[88,30,23],[162,63,22],[254,162,54]]),iris)
        c=mix(c,[32,16,26],disk(u,v-.062,.629,.032)*gate)
        c=mix(c,[128,81,101],.50*gate*bump((u+.05)/.88,(v-.54)/.26))
        c=mix(c,[255,230,178],gate*.87*disk(u+.33,v-.402,.212,.03))
        c=mix(c,[255,255,241],gate*disk(u+.33,v-.411,.181,.022))
        c=mix(c,[255,234,200],gate*.87*disk(u-.36,v+.34,.085,.024))
        c=mix(c,[255,174,57],gate*.51*gauss((r-.761)/.052)*gauss((u+.26)/.33)*ramp(-.42,-.55,v))
        c=mix(c,[255,255,244],gate*.68*bump((u+.47)/.36,(v-.876)/.059))
    elif tag.startswith('stalk'):
        r=np.hypot(X-.151,y-.20)
        base=.561+.129*nz+.047*ny-.031*nx+.060*brush+.029*sin(2*np.arctan2(x*.71,y)+1)
        height=t-.006*brush
        base-=.148*gauss((height-.264)/.097)+.213*ramp(.24,.87,height)
        c=palette(base,crimson)
        c=mix(c,[137,40,31],.58*gauss((height-.251)/.034))
        c=mix(c,[255,156,88],.33*gauss((height-.18)/.035))
        ao*=1-.28*ramp(.04,.73,t)
    elif tag.startswith('claw'):
        # ivory at the blunted ends, broken into little brush strokes
        l=mn(t,1-t)
        tip=ramp(.256,.084,l+brush*.043)
        shell=f+.027*brush+.015
        c=mix(palette(shell,crimson),palette(f+.059+.09*(1-l*4),gold),tip)
        c=mix(c,[255,232,172],ramp(.09,0,l)*.48)
        # Shadow of the upper finger in the bite
        lobe=gauss((t-.501)/.238)*gauss((cos(a*2*pi)+1)/.25)
        c=mix(c,[110,31,42],lobe*.42)
        # Milk fleck clusters on both sides
        for x0,z0,w,h in [(1.051,.853,.017,.042),(.997,.873,.013,.029),(1.084,.783,.009,.017),(1.049,.802,.008,.011),(1.01,.82,.006,.011)]:
            d=X-x0;b=z-z0
            dot=sqrt(((d+.53*b)/w)**2+(b/h)**2)
            c=mix(c,[255,201,126],ramp(1.23,.82,dot+.10*mid)*(.68+.126*j))
        gloss=bump((nx*np.sign(x)-.24)/.4,(nz-.62)/.32)
        c=mix(c,[255,224,149],gloss*(.56+.28*mid))
        gleam=gauss((z-1.057+.86*(X-.81)**2)/.012)*gauss((X-.825)/.116)
        c=mix(c,[255,245,187],gleam*(.75+.25*j)*ramp(.18,.393,y))
        c=mix(c,[255,235,157],.77*gauss(((X-.979)+.9*(z-.951))/.022)*gauss((z-.951)/.043)*ramp(.2,.411,y))
        c=mix(c,[255,226,140],.67*bump((X-1.03)/.008,(z-.889)/.013))
        c=mix(c,[255,223,148],.42*gauss((z-.625-.44*(X-.774))/.011)*gauss((X-.786)/.066))
        # The socket is painted across both UV islands
        d=(X-.835)*.36+(z-.56)*.93
        c=mix(c,wrist,ramp(.074,.003,d)*ramp(.705,.768,X))
        c=mix(c,[135,28,34],ramp(.21,.27,t)*gauss((d-.006)/.013)*.52)
        # Lights along the contour of the pincer
        k=X-.904
        glint=(z-1.043+1.43*k*k+.002*hair)
        c=mix(c,[255,244,196],gauss(glint/.009)*gauss((X-.849)/.086)*.81)
        glint=z-.688-3.8*(X-.77)**2+.0015*hair
        c=mix(c,[255,224,149],gauss(glint/.008)*gauss((X-.717)/.051)*.69)
    elif tag.startswith('arm'):
        c=palette(f-.062,crimson)
        c=mix(fold,c,ramp(.006,.4,t))
        # painted crease around the shoulder
        ht=(z-.396)/.117
        a=X+.275*(y-.195)-.597+.039*ht**2
        c=mix(c,[109,22,35],.57*gauss(a/.028))
        c=mix(c,[255,142,75],.46*gauss((a-.048)/.016)*ramp(.311,.45,z))
        c=mix(c,[78,17,38],.51*gauss((z-.477)/.05)*ramp(.28,0,t))
        c=mix(c,wrist,ramp(.63,.936,t))
        c=mix(c,[116,33,38],.67*gauss((t-.837)/.044))
        c=mix(c,[255,133,79],.4*gauss((t-.759)/.04)*ramp(.353,.501,z))
    elif tag.startswith('leg'):
        lid=gauss((t-.409)/.038)
        base=f+.011*brush-.115*ramp(.50,.21,t)-.17*lid-.077*gauss(t/.17)
        c=palette(base,crimson)
        c=mix(fold,c,ramp(0,.29,t))
        c=mix(c,[130,30,29],.81*gauss((t-.183)/.045))
        c=mix(c,[250,138,75],.32*gauss((t-.237)/.035)*ramp(.18,.31,z))
        c=mix(c,[255,148,84],.45*gauss((t-.473)/.035))
        tip=ramp(.591,.823,t-.068*brush)
        c=mix(c,palette(.541+.18*nz+.082*ny+.06*brush+.11*ramp(.77,1,t),gold),tip)
        c=mix(c,[255,205,137],.61*gauss((t-.576)/.107)*gauss((nz-.657)/.149))
        u=a*2*pi
        edge=gauss((t-.636)/.125)*gauss((sin(u-.628)+.48*sqrt(mx(0,t-.38))+.053*hair)/.14)
        c=mix(c,[255,210,140],.57*edge)
    # Breast paint wraps across the chart cuts into the leg sockets
    if tag.startswith(('leg','arm')):
        v=.18+.491*ramp(0,.37,z)+.075*ny+.04*brush
        belly=palette(v,cream)
        mask=ramp(.531,.311,X+.411*(z-.264))*ramp(.115,.32,y)
        if tag.startswith('arm'):
            mask*=ramp(.492,.403,z)
        c=mix(c,belly,mask*ramp(.29,0,t))
    # Violet ambient in the folds, warm light from the ground
    c=mix(c,[69,15,39],mn(.8,ao*1.12))
    # A coral cast over the vermilion and a hint of red-violet in the shadows
    c[:,2]+=ramp(.85,.48,c[:,1]/mx(1,c[:,0]))*5.6
    return c+grain[:,None]*2


def bake(obj):
    size=1024
    rgb=canvas(obj,size)
    rgba=np.ones((size,size,4),np.float32)
    rgba[:,:,:3]=rgb[::-1]/255.
    img=bpy.data.images.new('Tidelight',width=size,height=size,alpha=False)
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw=os.path.abspath('tmp/wax.jpg')
    img.file_format='JPEG'
    img.update()
    img.save(quality=97)
    return bpy.data.images.load(img.filepath_raw,check_existing=False)
