import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from tailor import P,F,C,UV
from numpy import sin,cos,pi,exp,abs,clip,sqrt,maximum as mx,minimum as mn
# atlas, measured from lower left. Last list distributes texels along each loft.
layout={
'face':(6,6,345,295,[0,25,72,99,111,124,138,170,212,252,275,295]),
'hair':(363,6,655,295,[0,33,59,95,134,175,205,233,258,273,285,295]),
'hat':(6,313,623,257,[0,26,60,69,78,131,139,162,185,208,232,257]),
'torso':(641,313,377,257,[0,29,54,61,77,83,96,114,144,174,198,218,232,241,249,257]),
'jaw':(464,955,351,63,[0,1]),
'leaf':(955,590,62,26,[0,1]),'crop':(827,582,115,174,[0,32,80,98,115,138,155,174])}
for k,l in enumerate(['R','L']):
    layout['leg'+l]=(6+229*k,582,217,436,[0,39,71,98,119,142,161,179,195,202,214,236,244,265,282,329,347,368,375,392,398])
    layout['arm'+l]=(464+181*k,582,169,249,[0,28,50,72,87,98,105,116,135,146,171,193,206,227,249])
    layout['sole'+l]=(827+k*101,768,90,161,[0,1])
    for i in range(4):layout['f'+str(i)+l]=(464+90*i,843+k*56,78,44,[0,1,2,3])
    layout['thumb'+l]=(827+k*101,941,90,77,[0,1,2,3,4])
def mapuv(name,p):
    x,y,w,h,S=layout[name]
    return [x+p[0]*w,y+h*np.interp(p[1],np.arange(len(S)),S)/S[-1]]
def sample(x,y):
    i=clip(x,0,1771).astype(int);j=clip(y,0,884).astype(int)
    dx=x-i;dy=y-j
    return blend(blend(src[j,i],src[j,i+1],dx),blend(src[j+1,i],src[j+1,i+1],dx),dy)
def blend(a,b,t):
    return a+(np.array(b)-a)*np.clip(t,0,1)[...,None]
def rgb(*args):
    return np.stack(args,-1)
def color(a,t):
    return np.array(a)*np.array(t)[...,None]
def bell(x):
    return exp(-x*x)
def smooth(x):
    v=clip(x,0,1)
    return v*v*(3-2*v)
def step(x,d=1.7): return smooth(.5+x/d)
def soft(x,m,w):
    return bell((x-m)/w)
def ramp(x,L):
    return np.array([np.interp(x,[row[0] for row in L],[row[i] for row in L])for i in (1,2,3)]).T
def occlusion(me):
    bvh=BVHTree.FromPolygons(P,F,all_triangles=True)
    norms=np.array([v.normal for v in me.vertices])
    rays=[]
    for i in range(128):
        z=(i+.5)/64-1;d=sqrt(1-z*z)
        rays.append(Vector((cos(i*2.39996)*d,sin(i*2.39996)*d,z)))
    ao=[]
    for p,n in zip(P,norms):
        v=Vector(p)+Vector(n)*2
        t=0
        for r in rays:
            k=r.dot(n)
            if k<.01:continue
            hit=bvh.ray_cast(v,r,155)
            if hit[0]:t+=k*(1-hit[-1]/155)**1.4
        ao.append(t/32)
    return np.column_stack((P,norms,ao))
def bake(me):
    global src
    im=bpy.data.images.load(bpy.path.abspath('//concept.png') if bpy.data.filepath else __import__('os').path.abspath('concept.png'),check_existing=False)
    im.colorspace_settings.name='Non-Color'
    src=np.empty(1774*887*4,'f');im.pixels.foreach_get(src)
    src=src.reshape(887,1774,4)[::-1,:,:3]*255
    buf=np.zeros((1024,1024,10),np.float32)
    att=occlusion(me)
    layer=me.uv_layers.new(name='Market')
    for k,(f,name,uv) in enumerate(zip(F,C,UV)):
        uvp=np.array([mapuv(name,u)for u in uv])
        for i in me.polygons[k].loop_indices:
            layer.data[i].uv=uvp[f.index(me.loops[i].vertex_index)]/1024
        a,b=uvp.min(0).astype(int);c,d=uvp.max(0).astype(int)
        y,x=np.mgrid[b:d+1,a:c+1]
        m=np.linalg.inv(np.column_stack((uvp,np.ones(3))))
        mat=np.stack((x+.5,y+.5,np.ones_like(x)),-1)@m
        inside=mat.min(-1)>-1e-6
        prop=np.column_stack([att[f],uv,np.ones(3)])
        buf[y[inside],x[inside]]=mat[inside]@prop
    atlas=np.zeros((1024,1024,3))
    mask=buf[:,:,9]>0
    for name,(x,y,w,h,_) in layout.items():
        a=buf[y:y+h,x:x+w]
        ok=a[:,:,9]>0
        atlas[y:y+h,x:x+w][ok]=paint(name,*a[ok,:9].T)
    for i in range(10):
        for d in (1,-1):
            for j in (0,1):
                m=np.roll(mask,d,j)&~mask
                atlas[m]=np.roll(atlas,d,j)[m]
                mask[m]=1
    atlas[~mask]=[100,49,27]
    print('usage',np.mean(buf[:,:,9]>0))
    return atlas
def paint(name,x,y,z,nx,ny,nz,ao,u,v):
    a=2*pi*u
    X=abs(x)
    R=(x>0)*2-1
    n=-.22*nx-.42*ny+.86*nz
    key=clip(n,0,1)
    grain=np.random.default_rng(71).normal(size=u.shape)
    # brushed speckle in the weave and rubbed leather
    mot=sin(x*.18+y*.145+sin(z*.13))*sin(z*.19-x*.09)+.6*cos(y*.51+x*.43+z*.61)
    fleck=grain*2+mot*2
    if name=='face':
        # Project the painted expression onto the moulded mask
        sx=372+x*.502
        sy=295-(z-1073)/1.925
        # tuck cheek and jaw colour around the rim; keep the sunhat out of the bangs
        limit=np.interp(sy,[0,129,155,180,220,247,259,270,280,290,295],[46,62,72,77,78,77,74,65,52,32,11])
        sx=372+R*mn(abs(sx-372),limit)
        sy=clip(sy,113+6*bell((sx-302)/42),286)
        cc=sample(sx,sy)
        jawedge=1074+36*abs(2*u-1)**2
        cc=blend(cc,blend([189,92,54],[248,153,97],smooth((z-jawedge)/32)),smooth((jawedge+29-z)/23))
        cc*= (1-.23*abs(2*u-1)**7-.1*bell((v-.1)/.9))[...,None]
        cc+=color([7,2,0],bell((z-1220)/100))
        return cc
    if name=='jaw':
        return blend([111,38,20],[223,128,78],step(.155-mn(u,1-u),.06))*(1-.57*ao)[...,None]
    if name=='hair':
        # flowing auburn ribbons. Locks tighten where the hair turns under
        t=(u*26-1)/4
        q=t+.115*sin(v*.96+t*2.6)+.046*cos(v*.86-t*3.1)
        q+=.17*sin(t*1.4+.3)*bell((v-2.1)/1.3)
        q+=.065*sin(4*t+.46)*bell((v-6.4)/1.25)
        s=q%1
        f=.5-.5*cos(q*2*pi)
        f=f**.72
        h=.5+.5*sin((v+.45*cos(t*2.3))*1.53+1.02)
        stroke=sin(39*q+1.2*sin(13*q+v))+sin(83*q+.82*sin(v*.86))+sin(q*138)*.45+sin(24*q+1.5)
        hot=bell((s-.57-.12*sin(2*q))/.30)*h
        val=.14+.51*f+.13*key+.06*ny+.17*h+.17*hot+.049*stroke+.017*mot
        val-=(.21*bell((v-1.1)/1.45)+.21*smooth((v-7)/4)+.38*ao)
        val-=.19*bell(mn(s,1-s)/.060)+.105*bell((s-.84)/.022)
        val+=.093*bell((s-.795)/.031)*h
        val+=.08*sin(17*q+v*.53)+.08*bell((s-.31)/.034)
        val-=.14*bell((v-1.85-.42*cos(2*pi*s))/1.7)
        val+=.10*bell((v-5.5+.43*sin(t*2.5))/.6)*f
        val+=.17*bell((v-4.7-.31*sin(7*t)-s*.35)/.43)*f
        cc=ramp(val,[(-.1,53,16,20),(.21,79,24,17),(.48,126,39,16),(.72,175,56,20),(.94,217,83,29),(1.15,255,142,61)])
        cc+=color([16,12,9],bell((abs(nx)-.94)/.12)*h)
        return cc+grain[:,None]*1.4
    if name=='hat':
        # broad over-under plaits and the bound selvedge
        b=np.interp(v,[0,1,2,3,4,5,6,7,8,9,10,11],[0,2,5,5,5,9.5,10,11.3,12.6,14,15.6,17.35])
        side=v<2
        p=u*32
        q=p+b
        r=p-b
        iq=np.floor(q);ir=np.floor(r)
        s=np.where((iq+ir)%4<2,q%1,r%1)
        t=np.where((iq+ir)%4<2,((r+iq)%4)/2,((q+ir-2)%4)/2)
        weave=.035*sin(s*31+iq)+.031*sin(s*54+ir)+.026*sin(s*13.5)+.068*sin(np.where((iq+ir)%4<2,iq*91,ir*67))
        weave+=.16*sin(s*pi)+.16*sin(t*pi)-.15*bell((s-.95)/.067)-.145*bell((t-.04)/.12)
        val=.54+.17*n+.09*cos(3*a+.4)+.22*smooth((v-6)/4)+weave*.87
        val-=.31*side+.24*bell((v-.35)/1.16)+.31*bell((v-5.5)/.89)+.46*ao
        edge=(u*42+.14*v)%1
        rim=.69+.17*sin((v-2.3)*1.93)+.105*sin(edge*2.8)-.23*bell((edge-.034)/.065)+.09*key
        val=val*(1-step(mn(v-1.98,4.12-v),.12))+rim*step(mn(v-1.98,4.12-v),.12)
        val+=.18*bell((v-3.63)/.21)-.18*bell((v-4.19)/.13)
        cc=ramp(val,[(-.35,101,39,16),(.15,160,76,27),(.46,205,119,37),(.7,241,162,54),(.96,255,207,91),(1.22,255,238,159)])
        ribbon=v-.038*sin(a*3)
        cloth=ramp(.3+.29*key+.18*n+.15*bell((ribbon-6.82)/.14)-.14*bell((ribbon-5.83)/.11)+.04*mot,[(0,100,25,24),(.3,159,38,22),(.65,202,54,28),(.94,245,100,46)])
        cloth+=color([22,19,11],bell((ribbon-6.91)/.035)+bell((ribbon-5.74)/.033))
        return blend(cc,cloth,step(mn(ribbon-5.61,7.01-ribbon),.09))+fleck[:,None]
    if name.startswith('sole'):
        tread=bell(((u*6)%1-.5)/.2)+bell((((v-abs(u-.5)*.24)*8)%1-.5)/.25)
        return color([66,37,30],.83+.36*tread)
    green=lambda l:ramp(l,[(0,21,59,29),(.25,39,90,31),(.58,67,143,42),(.92,107,182,59),(1.26,174,220,92)])
    lime=lambda l:ramp(l,[(0,91,95,26),(.31,137,156,36),(.61,178,204,55),(.98,213,235,100),(1.3,255,253,160)])
    leather=lambda l:ramp(l,[(0,79,31,20),(.31,129,53,25),(.58,165,78,34),(.81,193,100,46),(1.14,234,143,65)])
    skin=lambda l:ramp(l,[(-.1,145,54,33),(.15,201,94,54),(.46,245,148,90),(.72,255,183,124),(1.06,255,220,166)])
    light=.46+.27*n+.10*key+.055*sin(3*a+.3)-ao*.83
    if name.startswith('arm'):
        # captured fabric rolls
        ff=sin(a*2+.2)*.15
        val=light+.11-.2*bell(v/.47)-.22*bell((v-4.96)/.7)
        for left,right in [(1.08,1.71),(2.74,2.26),(3.17,4.0),(4.8,3.96)]:
            fold=v-(left+right)/2-(left-right)*cos(a*1.5+.7)/2
            val+=(-.21*bell(fold/.12)+.12*bell((fold-.19)/.19))*bell((v-3)/1.57)
        val+=.025*mot-.115*bell((v-.44)/.07)+.12*bell((v-.56)/.1)
        cc=green(val)+fleck[:,None]
        # fitted armscye with a folded seam
        cap=.58+.31*n-.95*ao-.08*ny
        cap-=.17*bell((v-.28)/.085)+.09*bell((v-.28)/.22)
        cap+=.13*bell((v-.42)/.09)+.08*bell((v-.72)/.36)
        cc=blend(cc,green(cap)+fleck[:,None],1-smooth((v-.36)/.68))
        d=v+ff*.37
        c=lime(light+.11+.16*bell((d-6.17)/.51)+.21*bell((d-7.43)/.4)-.3*bell((d-6.84)/.20)-.22*bell((d-5.14)/.28)-.25*bell((d-8.85)/.4))
        cc=blend(cc,c+fleck[:,None],step(v-5.03,.08))
        tone=light+.17-.43*bell((v-9)/.67)-.06*bell((v-11.59)/.71)-.15*bell((v-14)/.41)
        return blend(cc,skin(tone),step(v-8.92,.1))
    if name.startswith('f') or name.startswith('thumb'):
        vv=v*(.75 if name.startswith('t') else 1)
        nail=bell((mn(u,1-u)/.111)**2)*bell(((vv-1.84)/.52)**2)
        if name.startswith('t'):nail=bell(((u-.35)/.12)**2)*bell(((vv-2.2)/.44)**2)
        return blend(skin(light+.07-.11*bell((vv-2)/.81)),[255,198,156],nail*.84)
    if name=='leaf':return lime(.65+.31*key-.11*bell((z-761)/22))
    if name=='crop':
        t=v-.055*sin(2*a+.7)
        val=light+.16-.42*bell(v/.81)+.19*bell((t-2.62)/.31)
        for xx,yy in [(.31,1.4),(.07,1.75),(.24,2.22),(.51,2.49),(.85,1.38)]:
            val+=bell((u-xx)/.087)*(.33*bell((t-yy)/.06)-.34*bell((t-yy-.08)/.048))
        cc=ramp(val,[(0,146,44,9),(.33,213,68,4),(.59,255,105,8),(.86,255,151,18),(1.2,255,204,69)])
        veins=light+.26*sin(32*u+.32*v)+.25*cos(43*u-.4*v)-.3*bell((v-4)/.6)
        po=leather(light+.01)+color([56,32,11],bell((z-629)/2.7))
        po=blend(po,[255,191,111],step(4-abs((x%14)-7),2)*bell((z-621)/2))
        cc=blend(po,cc,step(z-644,2))
        return blend(cc,blend(green(veins),lime(veins),smooth((v-4)*.46)),step(v-3.79,.11))
    # Tack stitching, piping and brass rivets
    def detail(cc,d,along,w=9):
        seam=bell((d-w)/1.6)
        dash=step(4.45-abs((along%14)-7),2)
        cc=cc+color([45,32,19],bell((d-4)/2.1))-color([42,26,10],bell((d-1)/2)+bell((d-w)/3.6)*.54)
        return blend(cc,[255,193,108],dash*seam*.96)
    def patch(cc,d,c,dz=3):
        return blend(cc*(1-.32*bell((d+dz*.5)/(dz+2)))[:,None],c,step(d,2))
    def rivet(cc,dx,dy,r):
        l=sqrt(dx*dx+dy*dy)/r
        h=bell((dx/r+.24)/.34)*bell((dy/r-.35)/.29)
        b=ramp(l,[(0,255,174,27),(.54,231,128,14),(.72,180,79,9),(.83,255,203,60),(.90,255,180,41),(1,147,56,3)])
        return patch(cc,(1-l)*r,blend(b,[255,248,177],h))
    def pants():
        h=.53+.32*n-.77*ao+.04*sin(a*3+.8)+.019*mot
        if name!='torso':
            for j,f in enumerate([4.4,5.67,7.18]):
                d=v-f-.43*cos(a*2+2.3*j)
                h+=.09*bell((d+.33)/.29)-.17*bell(d/.2)
            h-=.22*bell((v-8.91)/.49)+.16*bell((u-.51)/.008)
            h+=.17*bell((u-.525)/.013)
        else:h-=.31*bell((v-2.65)/.72)
        return ramp(h,[(-.2,46,26,22),(.2,72,44,26),(.47,96,65,33),(.72,130,92,49),(1.15,168,121,65)])+fleck[:,None]
    def skirt(cc,t): 
        # leather panels and patch pocket
        hem=t
        sideline=134+(640-z)*.18-X+mn(y+41,0)*.01
        side=mn(sideline,-y-56+.10*(590-z))
        d=mn(side,hem)
        value=.62+.17*n-.52*ao+.023*mot+.07*sin(.066*x+.016*z)+.06*cos(x*.036+.041*z)-.15*bell((z-647)/16)
        if name!='torso':
            slit=mx(538-z,0)
            d=mn(d,mx(X-3-.01*slit,z-545))
            d=mn(mn(hem,(.28+.04*v-u)*530),mn(u*550+2,mx(X-3-.01*slit,z-545)))
        panel=detail(leather(value)+fleck[:,None],d,np.where(side<hem,z+X*.2,X))
        # worn patches of flour catch the light near the hem
        flour=bell((x+76)/47)*bell((z-451+.51*(x+76))/36)
        chalk=smooth(.21*grain+.16*mot+.17*sin(x*.25+z*.15)+.43)
        panel=blend(panel,[255,216,157],.56*flour*chalk)
        cc=patch(cc,d,panel)
        dx=x-66;dz=z-564
        df=mn(56-abs(dx),74-abs(dz))-.25*mx(abs(dx)+abs(dz)-104,0)
        pv=value-.14+.12*bell((dz-60)/4.1)-.07*bell((dz-49)/3.3)
        po=detail(leather(pv)+fleck[:,None],df,np.where(56-abs(dx)<74-abs(dz),dz,dx))
        po+=color([26,19,9],bell((dz-67)/3))
        return patch(cc,mn(df,-y-72),po,6)
    if name.startswith('leg'):
        cc=skirt(pants(),(3.02-v)*56)
        # knitted olive gaiter
        g=light+.028+.18*bell((v-10.3)/.64)-.29*bell((v-11.99)/.37)-.08*bell((v-9.13)/.12)+.031*cos(76*a)
        cc=blend(cc,lime(g)*[.93,.89,.85]+fleck[:,None],step(v-8.93,.14))
        # chestnut boots with kick scuffs at the toe
        d=abs(X-91)
        sh=.45+.33*n-.62*ao+.03*mot-.32*bell((v-11.9)/.66)-.17*bell((v-13.92)/.24)
        sh+=.15*bell((v-13.5)/.37)*cos(a*2)
        sh-=.20*bell((y+5)/3.1)
        sh+=.11*bell((y+10)/3.5)
        line=y+110+.25*(z-80)
        sh+=.24*bell((line+5)/4)-.22*bell(line/3.6)
        sh+=.36*bell((y+152)/28)*bell((d-14)/29)
        boot=ramp(sh,[(-.1,35,20,24),(.18,53,27,23),(.39,78,38,26),(.64,104,55,35),(.86,145,78,49),(1.3,205,134,88)])+fleck[:,None]
        bot=ramp(.48+.22*n+.34*bell((v-17.8)/.19)+.06*cos(a*36)-.17*bell((v-19.4)/.18),[(.13,34,21,25),(.52,52,32,30),(.74,74,43,35),(1,122,80,50)])
        boot=blend(boot,bot,step(v-17.46,.16))
        return blend(cc,boot,step(v-11.96,.09))
    if name=='torso':
        shirt=.53+.27*n+.065*sin(7*a+2.1)-.83*ao+.025*mot
        for j in range(4):
            fold=v-5.58-j*.89-.54*cos(4*a+2*j)
            shirt+=.09*bell((fold-.31)/.25)-.18*bell(fold/.155)
        shirt+=.08*bell((v-10.7)/1.5)-.23*bell((v-5.44)/.56)
        shirt+=.13*bell((z-989)/32)-.16*bell((z-920)/12)*bell((X-120)/40)
        shirt=shirt+(.58+.31*n-.95*ao-.08*ny-shirt)*smooth((X-89)/27)*smooth((z-833)/42)
        cc=green(shirt)+fleck[:,None]
        # straps have dipped edges and cast a narrow warm shadow
        def strap(base,width):
            d=14-abs(width)
            val=light*.58+.17*bell((d-3)/1.75)-.13*bell(d/2)
            return patch(base,d,leather(val)*[.84,.86,1]+fleck[:,None],6)
        front=strap(cc,X-73-.051*(z-915))
        back=strap(strap(cc,x+(z-851)*.54),x-(z-851)*.54)
        cc=blend(front,back,step(y))
        # bib
        dist=mn(92-X+.022*(z-772),900-z-.044*X)
        dist=mn(dist,-y-52)
        bib=leather(.54+.29*n+.024*mot+.068*sin(x*.066-z*.02)-.36*ao+.075*bell((z-889)/9))+fleck[:,None]
        bib=detail(bib,dist,np.where(92-X<900-z,z,X))
        # a golden ear of wheat on the bib, worked in chain stitch
        dx=x+19-(z-790)*.39
        dy=z-790
        emb=bell((dx/2.7)**2)*step(38-abs(dy+5),4)
        for side in (-1,1):
            for i in range(3):
                ex=dx-10*side
                ey=dy+17-i*16
                field=(ex*.68-side*.73*ey)**2/33+(ex*.73+side*.68*ey)**2/161
                emb=mx(emb,step(1-field,.86))
        emb=mx(emb,step(1-dx*dx/42-((dy-31)/13)**2,.8))
        bib=blend(bib,[255,189,77],emb*.91)
        cc=patch(cc,dist,bib,7)
        cc=blend(cc,rivet(cc,X-72,z-873,15),step(-y))
        # waist
        waist=leather(.33+.18*n+.19*bell((v-3.8)/.18)-.15*bell((v-2.8)/.21)-.26*ao)+fleck[:,None]
        waist=blend(waist,rivet(waist,X-88,z-671,12),step(y))
        cc=blend(cc,waist,step(4.61-v,.22))
        cc=blend(cc,skirt(pants(),z-387),step(2.5-v,.08))
        # collar points and V neck
        edge= np.interp(X,[0,33,52,79,97,114],[930,961,967,937,972,1018])
        cut=mn(z-edge,109-X)
        cut=np.where(y>-20,(v-11.38)*44,cut)
        collar=lime(light+.28-.29*bell((cut-3)/2)+.18*bell((cut-7)/4))
        cc=patch(cc,cut,collar+fleck[:,None],5)
        neck=mx((v-13.91)*19,mn(mn(940+(.001)-X*1.55+z-1880,58-X),-y))
        cc=blend(cc,skin(.55+.21*n-.49*ao-.21*bell((z-1066)/18)),step(neck,3))
        return cc
    raise ValueError(name)
