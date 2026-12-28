import bpy,numpy as np,sculpt as sc
from math import pi
from numpy import maximum as mx,minimum as mn,sin,cos,sqrt,exp,abs
def sat(a):return np.clip(a,0,1)
def g(t):return exp(-t*t)
def dot(a,b):return np.sum(a*b,axis=-1)
def unit(a):return a/np.maximum(.000001,np.linalg.norm(a,axis=-1,keepdims=True))
def rgb(s):
    if type(s)==str:return np.array(list(bytes.fromhex(s)),np.float32)
    return np.asarray(s)
def tint(a,t):return rgb(a)*np.asarray(t)[...,None]
def lerp(a,b,t):return rgb(a)+tint(rgb(b)-rgb(a),sat(t))
def occ(p,N,ind):
    # Bake short-range cavity shadow, leaving room for the moving limbs.
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    tree=BVHTree.FromPolygons(p.tolist(),ind.tolist(),all_triangles=True)
    out=np.zeros(len(p))
    q=np.arange(192);z=1-(q+.5)*2/len(q)
    a=2.39996323*q;h=sqrt(1-z*z)
    rays=[Vector(t) for t in zip(h*sin(a),h*cos(a),z)]
    for i,(v,n) in enumerate(zip(p,N)):
        eye=Vector(v+n*3);n=Vector(n)
        for d in rays:
            facing=n.dot(d)
            if facing<=.035:continue
            hit=tree.ray_cast(eye,d,225)[3]
            if hit!=None:out[i]+=facing*(1-hit/225)**1.25
    return out*4/len(q)
def ras(groups):
    p=np.array(sc.P)
    ind=np.array([l for key,t,l,uv in groups])
    a,b,c=p[ind].transpose(1,0,2)
    n=unit(np.cross(b-a,c-a))
    N=np.zeros_like(p)
    for i in range(3):np.add.at(N,ind[:,i],n)
    N=unit(N)
    attrs=np.c_[p,N,occ(p,N,ind)]
    buf={t:np.zeros((h,w,8),np.float32) for t,(x,y,w,h,r,rot) in sc.tiles.items()}
    for key,t,l,uv in groups:
        x,y,w,h,r,rot=sc.tiles[t]
        if rot:w,h=h,w
        loc=np.array(uv)*[w,h/r]
        a,b,c=loc
        l0,y0=np.maximum(0,np.floor(loc.min(axis=0))).astype(int);l1,y1=np.minimum([w,h],np.ceil(loc.max(axis=0))).astype(int)
        dy,dx=np.ogrid[y0:y1,l0:l1]
        dx=dx+.5-a[0];dy=dy+.5-a[1];d=b-a;e=c-a;det=d[0]*e[1]-d[1]*e[0]
        if abs(det)<.001:print('zero uv',t,uv);continue
        f=(dx*e[1]-dy*e[0])/det;h1=(dy*d[0]-dx*d[1])/det
        ma=(f>=-1e-4)&(h1>=-1e-4)&(f+h1<=1.0001)
        dest=buf[t].transpose(1,0,2) if rot else buf[t]
        u,v,w1=attrs[l]
        dest[y0:y1,l0:l1,:7][ma]=u+f[ma,None]*(v-u)+h1[ma,None]*(w1-u)
        dest[y0:y1,l0:l1,7][ma]=1
    return buf
def bleed(im,mask,count=6):
    for i in range(count):
        a=mask.copy()
        for axis,step in [(1,1),(0,1),(1,-1),(0,-1)]:
            use=(~a)&np.roll(mask,step,axis)
            im[use]=np.roll(im,step,axis)[use]
            a|=use
        mask=a
    return im
def bake(groups,path,preview=False):
    global guide
    im=bpy.data.images.load(path('concept.png'))
    a=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(a)
    guide=255*a.reshape(im.size[1],im.size[0],4)[::-1,:,:3]
    tex=np.zeros((1024,1024,3),np.float32)
    buf=ras(groups)
    for t,arr in buf.items():
        x,y,w,h,r,rot=sc.tiles[t]
        v,u=np.mgrid[0:h,0:w].astype(np.float32)
        u=(u+.5)/w;v=(v+.5)/h
        if rot:u,v=v,u
        n=unit(arr[:,:,3:6]);p=arr[:,:,:3]
        C=shader(t,u,v*r,p,n) if not preview else quick(t,u,v*r,p,n)
        ao=sat(arr[:,:,6])
        if t=="skin":ao*=.61
        C=C*(1-tint([.57,.72,.57],ao**.89))
        tex[y:y+h,x:x+w]=np.where(arr[:,:,7:8]>0,np.clip(C,3,255),tex[y:y+h,x:x+w])
    tex=bleed(tex,tex[:,:,0]>0,8)
    tex[tex[:,:,0]==0]=[73,47,40]
    im=bpy.data.images.new('Salt',width=1024,height=1024,alpha=False)
    out=np.ones((1024,1024,4),np.float32)
    out[:,:,:3]=tex[::-1]/255
    im.pixels.foreach_set(out.ravel());im.update()
    im.filepath_raw=path('tmp/paint.png');im.file_format='PNG';im.save()
    return im
def quick(t,u,r,p,n):
    c='945927'
    if t.startswith('arm') or t=='coat':c='21b1ac'
    if t in ['wrap','knot','hat'] or t.startswith('tail'):c='fc4535'
    if t=='hair':c='77351b'
    if t=='skin' or t.startswith('hand'):c='ffb27c'
    if t=='pom':c='faefdb'
    if t.startswith('leg'):c=lerp('263859','f9b11a',r-5)
    if t=='hat':c=lerp('fff3d7',c,r-4)
    return tint(c,.79+.33*dot(n,[-.32,-.35,.84])+.2*np.abs(n[:,:,1]))
def sample(x,y):
    x=np.clip(x,0,2059);y=np.clip(y,0,761)
    a=x.astype(int);b=y.astype(int)
    return lerp(lerp(guide[b,a],guide[b,a+1],x-a),lerp(guide[b+1,a],guide[b+1,a+1],x-a),y-b)
def ease(a,b,x):
    m=sat((x-a)/(b-a))
    return m*m*(3-2*m)
def ramp(a,b,c,l):
    return lerp(lerp(a,b,l*2),c,(l-.5)*2)
def grain(u,v):
    a=np.floor(u).astype(np.int64);b=np.floor(v).astype(np.int64)
    def val(x,y):
        return np.mod(np.sin(x*172.33+y*46.71)*42751.65,1).astype(np.float32)
    s=ease(0,1,u-a);t=ease(0,1,v-b)
    return ((val(a,b)*(1-s)+val(a+1,b)*s)*(1-t)+(val(a,b+1)*(1-s)+val(a+1,b+1)*s)*t)-.5
def mark(d,w=.7):return g(d/w)
def wool(q,r,amt=.12):
    t=q+.11*sin(5.2*r)
    w=np.cos(2*pi*t)
    return 1+amt*(.55*w-.47*sat(-2*w)**3+.24*sin(2*pi*(t*2+.28*r)) +.32*sin(8*r+3*w))
def sheen(l):
    return ramp('943e19','ef9819','ffdf49',l)+tint('fff0ce',.7*ease(.82,1,l))
def cream(l):return ramp('86514a','edc699','fff9e6',l)
def red(l):return ramp('791430','e43319','ff7538',l)
def aqua(l):return ramp('092e48','087680','38d5c5',l)+tint('fffabe',.35*ease(.85,1.19,l))
def chestnut(t,v,L,glint):
    # tapered primary and secondary locks. lighter, broken lines skim each plane
    f=t%1
    j=np.floor(t)
    peak=sin(f*pi)
    sub=t*4+0.21*sin(v*1.12+j*11)+.5*cos(v*.75+t*2)
    tooth=abs(sin(sub*pi))**.4
    ray=grain(t*22,v*.72)+.38*grain(t*60,v*.44)
    a=L+.27*peak**.7+.095*tooth+.138*ray-.10*(1-tooth)**2-.09*ease(.36,0,f)
    c=ramp('231425','552520','b25727',a)
    hit=glint*(.53+.47*cos((f-.64)*pi*2))*(.7+.27*sin(2*pi*sub)+ray*.64)
    c+=tint('ffbd75',hit*.50)
    strands=g((sin(pi*(t*6.5+.18*cos(v*.64))))/.24)*g((f-.7)/.33)
    c+=tint('ffc67a',(.11+.34*glint)*strands)
    c+=tint('efa978',(.68+.5*ray)*.31*g((f-.70+.14*sin(v*1.48+j))/.047)*glint)
    return c
def shader(t,u,r,p,n):
    x,y,z=p.transpose(2,0,1);nx,ny,nz=n.transpose(2,0,1)
    X=abs(x)
    warm=dot(n,[-.54,-.46,.72]);sky=dot(n,[.31,.57,.76])
    L=.38+.34*warm+.24*sky+.105*abs(ny)+.1*abs(nx)
    rim=sat((abs(nx)-.7)*3)*(1+nz*.45)
    w,h=sc.tiles[t][2:4]
    U=u*w;V=h*r/sc.tiles[t][4]
    # dry brush broken over a fine canvas grain
    br=grain(U*.27+V*.19,V*.088-U*.05)+.4*grain(U*.52+V*.43,V*.13)+.32*grain(U,V)
    L+=.046*br
    if t=='skin':
        # transfer the eyes, smile and freckles; shape light around cheekbones
        sx=505.0+x*.308;sy=277+(1507-z)*.306
        f=sample(sx,sy)
        safe=np.interp(sy,[205,235,246,257,269,284,296,310,325],[34,48,58,68,69,67,62,52,26])
        mask=ease(0,-10,abs(sx-504)-safe)*ease(316,301,sy)*ease(223,239,sy)
        # clear any bangs at the upper eyelid, paint the arch above
        mask*=ease(231,239,sy+mx(0,(sx-493)*.09))
        mask*=1-ease(233,226,sy)*ease(421,445,sx)
        mask*=1-g((sx-479)/23)*ease(244,236,sy)
        mask*=1-g((sx-536)/18)*ease(243,232,sy)
        l=.54+.22*(-ny)+.10*warm+.072*nz+.024*br
        c=ramp('9b4333','f18855','ffde9d',l)
        c=lerp(c,'ff8051',.71*g((X-192)/92)*g((z-1496)/69))
        c=lerp(c,f,mask)
        c+=tint('ffe6bc',.12*g((X-149)/64)*g((z-1414)/38))
        c=tint(c,1-.13*g((r-10.86)/.58)-.20*ease(.74,.96,abs(u*2-1)))
        c+=tint('ffbc97',.12*g(X/120)*g((z-1370)/30))
        # two dark curved raised brows
        bx=(X-139)/57;by=z-(1685-21*bx**2-(x<0)*5)
        b=sqrt(bx*bx+(by/15)**2)
        c=lerp(c,'622616',ease(1.24,.76,b))
        c=lerp(c,'3e1b1a',ease(1,.72,b)*ease(7,-6,by))
        c+=tint('ffeedc',.21*g(x/23)*g((z-1520)/10))
        # narrow warm lash and soft peach bounce beneath the eye
        c=tint(c,1-.056*g((z-1642)/12)*g((X-133)/55))
        c+=tint('ffebca',.14*g((z-1542)/10)*g((X-124)/56))
        c=tint(c,1-.23*ease(2.9,.42,r)-.32*ease(10.35,11.47,r)-.31*ease(.81,1,abs(u*2-1)))
        # swept fringe
        a=u*4.24-.32*(r-11)+.048*(r-11)**2+.12*sin(6*u)
        hair=chestnut(a,r,.10+.18*g((r-12.6)/1.15),g((r-12.5+.36*sin(u*11))/.62))
        c=lerp(c,hair,ease(11.04,11.28,r+.075*sin(33*u)))
    elif t.startswith('ear'):
        c=ramp('812e27','e87541','ffb572',.19+.64*L+.40*g((r-1.79)/.59)-.21*g((r-2.66)/.33))
        da=(u-.52)*2*pi
        c=lerp(c,'8d3d29',.72*g((r-2.32+.21*sin(da))/.32)*ease(-1.,.82,cos(da+.54)))
        c+=tint('ff9857',.34*g((r-2.54)/.2)*g(da/.91))
        c=tint(c,.47+.53*ease(.45,1.4,r))
        c=lerp(c,"562729",ease(2.4,.44,r)*.68*ease(.76,.58,u))
    elif t=='hair':
        # offset ribbons of paint follow the lifted, outward-turning lobes
        q=u*8
        v=r+.5*cos(q*3.14)
        flow=.19*sin(.50*r+q*.86)+.09*cos(r*.68-1)
        a=q+.74*flow+.27*sin(q*1.63)*sin(r*.48)
        highlight=g((v-7.7)/1.92)+.63*g((v-4.8)/.82)
        c=chestnut(a,v,.02+.35*L-.18*ease(9.4,12.4,r)-.18*ease(3.4,1.3,r),highlight*.81)
        b=q*1.22+.25*sin(r*.72)+.15*cos(q*1.56)+.29
        wave=7.9-2.6*abs(sin(pi*b))**.69+.84*sin(q*3.7)
        bmask=ease(wave-.12,wave+.14,r)
        upper=chestnut(b,r,.04+.33*L-.26*ease(9.3,13.3,r),g((r-8.5+.92*cos(q*3.3))/1.29))
        c=tint(c,1-.38*g((r-wave)/.69))
        c=lerp(c,upper,bmask)
        c+=tint('d68668',.15*rim)
        c=tint(c,1-.33*ease(11.3,13.8,r))
    elif t=='hat':
        # wool turned cuff, corded red welt and Fair Isle waves
        l=.31+.47*L+.17*warm+.11*sky
        wave=abs((u*12+.5)%1-.5)*2
        a=r+.05*sin(12*pi*u)
        l+=.08*sin(47*pi*2*u)+.05*sin(94*pi*2*u+.6*sin(r*10))
        l-=.20*g((a-7.1)/.52)+.15*g((a-4)/.52)+.25*g((a-12.6)/1.22)
        c=red(l)
        zig=abs(a-8.18-1.11*wave)
        diamond=abs(a-10.48)+.96*wave
        c=lerp(c,cream(.46+.45*L),mx(ease(.36,.23,zig),ease(.57,.39,diamond)))
        c=tint(c,wool(u*54,r*1.4,.076))
        welt=red(L+.12+.13*g((r-6.1)/.77)-.19*g((r-4)/.42))
        c=lerp(c,tint(welt,wool(60*u,r*.24,.16)),ease(7.39,7.14,r))
        trim=cream(.21+.83*L+.21*g((r-2.5)/.8)-.32*g((r-4.17)/.67))
        c=lerp(c,tint(trim,wool(54*u,r*.32,.135)),ease(4.33,4.08,r))
    elif t=='pom':
        q=u*20+.46*sin(u*31+r*.96)+.23*grain(u*14,r*.8)
        l=L*.8+.21-.23*ease(1.9,0,r)+.095*sin(q*6.28)+.15*grain(q*2,r*.8)
        c=cream(l)
        c+=tint('ffeede',.13*g(((q%.5)-.3)/.086)*ease(.4,3,r))
    elif t=='wrap' or t=='knot' or t.startswith('tail'):
        l=.27+.71*L+.09*br
        if t=='wrap':
            q=r+.48*sin(4*pi*u+.68)+.16*sin(8*pi*u+1.37)
            l+=.15*cos((q-.25)*2.63)-.29*g((q-3.86)/.29)+.14*g((q-3.3)/.32)-.15*ease(4.63,6,r)
            c=tint(red(l),wool(q*3+sin(31*u)*.14,24*u,.083))
        elif t=='knot':c=red(.91*l)
        else:
            l+=.13*sin(6*pi*u+.6*r)+.14*g((r-4.35)/1.06)-.18*g((r-.4)/1.18)
            c=tint(lerp(red(l),cream(l+.094),ease(4.43,4.99,r+.1*cos(59*u))),wool(u*19,r,.083))
    elif t=='coat':
        # structured centre placket flanked by fluting, underarm and strap shadows
        l=.265+.67*L-.29*ease(1020,1160,z)-.17*g((X-244)/49)*g((z-984)/105)
        front=ease(-30,-94,y); back=ease(89,171,y)
        q=X-(142+.216*mx(0,937-z))
        l+=front*(.097*g(q/98)-.24*g((q-17)/14)+.11*g((q+1)/6)-.121*g((q-54)/24))
        l+=(.065*cos(33*u+r*.55)+.08*cos(19*u-.32*r))*g((r-6)/2.1)
        l+=.105*g(x/90)*back-.23*back*g((z-1090)/110)
        m=z-886-.24*X
        l+=back*(-.16*g(m/9)+.089*g((m-15)/8))
        c=aqua(l)
        c+=tint('84dfcd',.45*g((q+8)/3.5)*front*ease(603,670,z))
        c+=tint('d5f7ce',.39*g((r-5.25)/.08))
        c=lerp(c,cream(L+.084),ease(5.11,4.96,r))
        c=lerp(c,ramp('15132e','2d3e68','57749b',.17+.37*L-.17*ease(.12,1.6,r)),ease(3.13,2.95,r))
        # leather braces taper around both sides under the arms
        # paint the domed engraved brass into the colour
        for zc in [735,875,1015]:
            dy=z-zc;dx=X-(83+(1015-z)*.060)
            dist=sqrt(dx**2+dy**2)
            c=tint(c,1-front*(.7*g(sqrt(dx**2+(dy+15)**2)/39)+.14*g((dist-34)/5)))
            stud=sample(481+dx*.31,409-dy*.31)
            c=lerp(c,stud,front*ease(38,32,dist))
            c+=tint('fff3cd',.41*front*g((dx+10)/6)*g((dy-10)/7))
    elif t.startswith('arm'):
        q=u*2*pi
        l=.245+.64*L-.18*cos(q+1.26*ease(2,1,r))-.04*g((r-.48)/1.18)
        a=r+.6*cos(q+.35)
        l+=.09*sin(4*a)*g((r-3)/1.7)-.12*g((a-3.65)/.28)+.16*g((r-5)/.29)
        c=aqua(l)
        rib=tint(ramp('061e35','075360','28a1a1',l-.16*g((r-6.23)/.26)),wool(18*u,.15*r,.22))
        c=lerp(c,rib,ease(5.18,5.41,r))
        c=lerp(c,tint(cream(L+.15-.18*g((r-12.7)/.47)),wool(17*u,r,.092)),ease(9.36,9.68,r))
    elif t.startswith('hand'):
        l=L*.82+.17
        if 'd' in t:l+=.17*ease(.1,2,r)-.069
        else:l-=.35*ease(1.7,0,r)
        c=ramp('933e2c','f69656','ffdd9d',l)
        if 'd' in t:
            c+=tint('ffefd4',.38*g((u-.55)/.139)*g((r-1.84)/.54))
    elif t.startswith('leg'):
        q=u*2*pi-2*pi/3
        a=r+sin(q*2+.62)*.34+.21*cos(q*3-.97)
        l=.13+.65*L-.32*ease(419,539,z)+.085*cos(3*q+r)+.08*cos(5*a)
        l+=-.12*g((a-3.69)/.20)+.11*g((a-3.97)/.18)-.08*g((a-2.4)/.18)
        c=ramp('15132e','2d3e68','57749b',l)
        seam=abs(q-pi/2)
        c=tint(c,1-.27*g(seam/.079)+.17*g((seam-.092)/.038))
        cuff=tint(cream(.26+.72*L+.16*g((r-6.9)/.56)),wool(u*24,r,.08))
        c=lerp(c,cuff,ease(5.18,5.75,r))
        # sunset yellow rubber, toe reflections, piped edge, darker gum treads
        R=dot(n,[-.34,-.68,.64])
        q+=.098
        l=.45+.47*L-.31*g((r-9)/.62)-.11*g((r-15.9)/.4)+.08*cos(2*q)
        l+=.084*g((q-1.63)/.16)-.15*g((q-1.76)/.067)
        boot=sheen(l)
        boot+=tint('fffbde',.49*g((R-1)/.04)+.43*g((q+.52)/.09)*g((r-10.5)/1.12)+.27*g((r-12.45)/.32)*g(q/.85))
        boot+=tint('fff5c6',.49*g((r-15.96)/.15))
        sole=ramp('612721','c57114','ffb426',L+.10-.27*g((r-15.72)/.21)-.33*ease(16.6,18,r))
        boot=lerp(boot,sole,ease(15.41,15.58,r))
        # Raised heel strip, reflective gold welt and dark tread
        d=abs(q-pi-.098)
        boot=tint(boot,1-.26*g((d-.264)/.045)*ease(16.1,15,r)+.13*g((d-.18)/.046))
        tread=abs(((y*.022+abs(x-(168 if t=='leg1' else -168))*.006))%1-.5)
        boot=tint(boot,1-.27*g(tread/.13)*ease(17,18,r)+.18*ease(17,18,r))
        band=ease(10.48,10.18,r)*ease(8.86,9.33,r)*ease(.46,.35,d)
        boot=lerp(boot,'ea7411',band*.76)
        boot+=tint('fff5c6',band*ease(.22,.11,d+abs(r-9.78)*.43)*.80)
        c=lerp(c,boot,ease(8.32,8.72,r))
    else:
        c=lantern(t,u,r,x,y,z,L,br)
    if t=='coat':
        # follow the angle of the back rather than stretching a decal across the armhole
        q=mn(u,1-u)*20
        a=q-2.12-.084*(mx(0,9.6-r))**2+.12*mx(0,r-9)
        b=10-q-1.74
        d=mn(abs(a),abs(b))
        z0=8.06-.51*sat((q-2)/2)
        k=mn(d*.95,mx(abs(r-z0),mx(mx(-a,-b),0)+.018))
        mask=ease(z0-.48,z0-.32,r)
        c=tint(c,1-.52*g(k/.59)*mask)
        l=.33+.27*L+.13*g(k/.26)+.20*g((k-.265)/.043)-.14*g((k-.19)/.042)
        strap=ramp('331524','98451c','ee9f48',l)
        strap+=tint('ffd687',.51*g((k-.202)/.022)*ease(.09,.59,sin(24*r+19*q)))
        c=lerp(c,strap,mask*ease(.354,.298,k))
    return c+tint('ffe9ba',br*.031)
def lantern(t,u,r,x,y,z,L,br):
    l=.22+.61*L
    if t.startswith('lug'):return ramp('331524','98451c','f1a55c',.32+.41*L+.1*sin(u*16*pi))
    if t=='loop':
        return sheen(.51+.36*cos(2*pi*u)+.24*sin(4*pi*u+2*pi*r/14)+.17*sin(6*pi*r/14))
    if t=='canopy':
        a=np.arctan2(y-420,x)
        l+=.15*cos(4*a)-.22*g((r-1.5)/.35)+.16*g((r-2.1)/.21)-.29*g((r-4.65)/.38)
        l+=.21*g((abs(sin(4*a)))/.18)
        l-=.18+.09*sin(4*a+.42)
        c=sheen(l)
        c+=tint('fff3bd',.39*g((r-3.49-.25*cos(8*a))/.054))
        c+=tint('fffcdc',.5*g((r-1)/.18)+.44*g((r-2.4)/.075))
        return c
    if t in ['panel0','panel1','bottom']:
        return ramp('37161b','793416','ac5926',L*.77+.12*sin(x*.134+sin(y*.08)))
    if t.startswith('post'):
        l+=.13*sin(14*pi*u+.26*sin(r*8))-.18*g((r-.48)/.25)-.12
        l+=.25*g(((u*4)%1-.68)/.116)
        wood=ramp('41151c','94421c','ec9744',l)
        return lerp(wood,sheen(l+.20),ease(1.04,.96,mn(r,3-r)))
    if t.startswith('edge'):
        if t=='edge0':r=4-r
        a=r+.07*sin(u*83+.16*sin(30*u))+.12*sin(5*r+u*33)
        l+=.08*cos(22*a)+.18*g((r-2.9)/.16)-.21*g((r-1)/.28)-.11
        c=ramp('401621','aa4d1c','e9984d',l)
        c=lerp(c,sheen(l+.08),ease(2.38,2.56,r))
        a=mx(abs(x)-172,abs(y-420)-133)
        # inset brass rivet heads and painted corner bindings
        a=mn(abs(x)-169,abs(y-420)-131)
        stud=(a/12)**2+((r-1.67)/.27)**2
        c=tint(c,1-.63*g(stud/1.06))
        c=lerp(c,sheen(.5+1.8*(r-1.64)),ease(.9,.28,stud))
        c+=tint('ffeeca',.29*g((r-2.54)/.07))
        return c
    raise ValueError(t)
