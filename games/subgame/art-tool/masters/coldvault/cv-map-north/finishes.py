"""North: high relief and texture baker. Atlas in image axes.
Each 4m relief is a regular height mesh sampled at 512 points per metre.
Use the same UVs on the game plane. Evaluate the orthographic projection
directly in the lattice to preserve small features at grazing angles.
"""
import numpy as np,os,bpy
from math import pi
names='cast enamel floor steel glass rock trim deck service recess paving ceiling annex'.split()
styles='danger bolt brass vent cable jamb duct skirt gauge rib'.split()
hardware='zinc oxide cableblack rail ochre light gasket red amber pewter'.split()
def getuv(st,u,v):
    for trims in (styles,hardware):
        if st in trims:return (u,(trims.index(st)*204+10+v*184)/2048)
    return u,v
def material(st):
    return 6 if st in styles else 8 if st in hardware else names.index(st)
def samplepath(n,s=''):return os.path.abspath('tmp/hd_'+n+s+'.jpg')
size=2048
def read(n):
    im=bpy.data.images.load(os.path.abspath('study/'+n+'.png'),check_existing=False)
    w,h=im.size[:];a=np.empty((h,w,4),'f');im.pixels.foreach_get(a.ravel());bpy.data.images.remove(im)
    return (a[::-1,:,:3]*255).copy()
def write(n,a):
    sc=bpy.context.scene
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=95
    im=bpy.data.images.new(n,width=size,height=size,alpha=False,float_buffer=False)
    # Standard view transform, byte buffer in sRGB. Data channels arrive
    # already encoded as byte values and should round-trip without gamma.
    b=np.ones((size,size,4),'f');b[:,:,:3]=np.clip(a[::-1]/255,0,1)
    im.pixels.foreach_set(b.ravel())
    im.save_render(n,scene=sc);bpy.data.images.remove(im)
def sat(a):return np.clip(a,0,1)
def step(a,width=1):return sat(.5+a/width)
def mix(a,b,t):return a+(np.asarray(b,'f')-a)*t[...,None]
def lum(a):return a[:,:,0]*.3+a[:,:,1]*.52+a[:,:,2]*.18
def noise(dx,dy=None):
    dy=dy or dx
    i,j=size//dy,size//dx
    t=rng.standard_normal((i,j),dtype='f')
    for axis,m in enumerate([i,j]):
        u=np.arange(size,dtype='f')*(m/size)
        x=u.astype('i');w=(u-x).astype('f');w=w*w*(3-2*w)
        if axis==0:w=w[:,None]
        t=np.take(t,x,axis=axis)*(1-w)+np.take(t,(x+1)%m,axis=axis)*w
    return t
def quilt(n,rotation=True):
    # Four offset swatches, native texels. Overlap by 192 pixels with
    # irregular joins around the circumference of the tile.
    a=read(n)
    h,w=a.shape[:2];l=min(h,w,1220);p=(l-1024)//2;l=1024+2*p
    assert p>0,n
    x=np.arange(l,dtype='f');r=sat(np.minimum(x,l-1-x)/max(2*p,1))
    r=r*r*(3-2*r)
    weight=(r[:,None]*r[None,:])[:,:,None]
    result=np.zeros((2048,2048,3),'f')
    for i in range(4):
        y0,x0=rng.integers(0,h-l+1),rng.integers(0,w-l+1)
        b=a[y0:y0+l,x0:x0+l]
        if rotation:b=np.rot90(b,i)
        else:b=np.roll(b,217*i,axis=1)
        ii=(np.arange(l)-p+1024*(i//2))%size;jj=(np.arange(l)-p+1024*(i%2))%size
        result[ii[:,None],jj]+=weight*b
    return result
def field(a,tint,contrast=1):
    return (a-a.mean((0,1)))*contrast+np.array(tint,'f')
def shade(a,d):return a*d[...,None]
def project(n,C,H,R,M):
    # Orthographic high-to-low bake. Integrate horizon angles along eight
    # rays. H in texels, increasing towards viewer. glTF tangent space +Y.
    shift=lambda a,u,v:np.roll(a,(v,u),axis=(0,1))
    dx=.5*(shift(H,1,0)-shift(H,-1,0))
    dy=.5*(shift(H,0,-1)-shift(H,0,1))
    normal=np.dstack([dx,dy,np.ones_like(dx)])
    normal*=1/np.sqrt(1+dx*dx+dy*dy)[:,:,None]
    occ=np.zeros_like(dx)
    for u,v in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1)]:
        horizon=np.zeros_like(dx)
        for d in (1,2,4,8,16,32,64):
            np.maximum(horizon,(shift(H,d*u,d*v)-H)/(d*(u*u+v*v)**.5),out=horizon)
        occ+=horizon/np.sqrt(1+horizon*horizon)
    ao=np.clip(1-.102*occ,.36,1)
    curve=H-(shift(H,2,0)+shift(H,-2,0)+shift(H,0,2)+shift(H,0,-2))*.25
    shine=np.clip(curve*.14,-.13,.24)
    C=shade(C,.42+.58*ao+shine)
    R=np.broadcast_to(R,H.shape)-shine*.3+(1-ao)*.15
    orm=np.stack([ao,np.clip(R,.12,.98),np.clip(np.broadcast_to(M,H.shape),0,1)],2)
    for suffix,img in [('',C),('_n',127.5+127.5*normal),('_orm',255*orm)]:
        write(samplepath(n,suffix),img)
def make(n):
    global rng
    print('high relief / project',n,flush=True)
    rng=np.random.default_rng(311+names.index(n))
    x=np.arange(size,dtype='f')[None,:];y=x.T.copy()
    grain=noise(1);pits=noise(4);scale=noise(16);medium=noise(64)
    broad=noise(256);streak=noise(4,128)
    fault=scale*.6+medium*.6+pits*.4+grain*.32
    detail=grain*.6+pits*.48+scale*.31
    H=.065*grain+.055*pits+.05*scale
    R=.72+.028*grain+.037*scale+.047*medium
    M=0
    if n in ['cast','ceiling','enamel']:
        base=quilt('cast',False);plaster=quilt('plaster');mortar=quilt('mortar')
        PL=field(plaster,[190,186,164],.65)
        pebble=field(mortar,[150,146,131],.85)
        G=field(base,[139,133,121],.84)
        if n=='enamel':
            paint=field(quilt('paint'),[56,98,83],.83)
            sep=2048-512*1.53+1.2*detail+.85*scale
            g=step(y-sep);line=step(32-abs(y-sep-70))
            # Thin cove reveal above the scuffed white datum
            pin=step(5-abs(y-sep-20))
            C=mix(PL,paint,g)
            C=mix(C,PL+14,line);C=mix(C,[40,60,55],pin*.65)
            decay=(y/2048)**6
            chips=step(fault+medium*.52+.37*broad+.32*streak+decay*.79+(150-lum(pebble))*.024-2.83,.19)
            C=mix(C,pebble,chips)
            dirt=sat((.5*medium+scale*.24+streak*.53+broad*.36)*.18+decay*.42)
            C=mix(C,[64,50,31],dirt*.44)
            C=shade(C,1-.34*sat((y-1910+fault*13)/138))
            H+=.005*(lum(PL)-185)*(1-g)+.004*(lum(paint)-75)*g+.19*line-.91*chips
            R+=.047-.19*g+.18*chips+.047*streak
        else:
            C=mix(G,pebble,sat(.37+medium*.24+scale*.15))
            H+=(lum(C)-135)*.013+.06*pits+.045*streak
            C=shade(C,1+.026*streak-.052*sat(broad))
            if n=='ceiling':
                C=mix(C,PL,.4+medium*.06)
            dx=abs((x+512)%1024-512);dy=abs((y+256)%512-256)
            d=np.minimum(dx,dy)+.39*detail
            gap=sat((5-d)*.36)
            socket=(abs(dx-88)**2+abs(dy-69)**2)**.5
            holes=step(9-socket+detail*.7,3)
            if n=='ceiling':holes*=.14
            C=shade(C,1-gap*.38-holes*.47-.13*np.exp(-d*.079))
            H-=2.6*gap+3.1*holes
            R+=.09
    elif n in ['paving','floor']:
        vault=n=='paving'
        stone=field(quilt('tile'),[154,153,139] if not vault else [123,128,123],.7)
        grime=field(quilt('dust'),[125,115,105],1)
        t=sat(.22+medium*.13+broad*.09+detail*.04+(110-lum(grime))*.007)
        C=mix(stone,grime,t)
        m=512 if vault else 256
        dx=abs((x+m/2)%m-m/2);dy=abs((y+m/2)%m-m/2)
        d=np.minimum(dx,dy)+.38*detail-.37*sat(fault)*medium
        chip=step(fault+1.2*sat(1-d/14)-2.93,.48)
        gap=sat((3.8-d)/2.8+chip*.55)
        tone=rng.normal(1,.045,(size//m,size//m)).astype('f')[(y//m).astype('i'),(x//m).astype('i')]
        C=shade(C,tone*(1-.44*gap-.09*np.exp(-d/10)))
        C=mix(C,[91,76,55],.11*sat(broad+.25*medium+.15*scale))
        H*=.38
        H+=.003*(lum(stone)-150)-1.67*gap-.51*chip-.61*sat(1-d/6)+.048*scale
        R+=-.28+.17*t+.21*gap-.04*broad
    elif n=='rock':
        a=quilt('rock',False);b=quilt('cast',False)
        C=shade(a,.98+.001*(lum(b)-126)+.05*medium+.035*scale)
        H+=.027*(lum(C)-110)+.22*detail+.28*scale+.22*noise(64,8);R+=.16
    elif n in ('recess','annex'):
        C=np.zeros((2048,2048,3),'f')
        for j in range(4):
            a=read('bay'+str(j+(4 if n=='annex' else 0)));h,w=a.shape[:2]
            C[j//2*1024:j//2*1024+1024,j%2*1024:j%2*1024+1024]=a[(h-1024)//2:(h-1024)//2+1024,(w-1024)//2:(w-1024)//2+1024]
        R+=-.14;H*=.15;H+=.002*lum(C)
    elif n=='glass':
        a=quilt('zinc');b=quilt('dust')
        dx=abs((x+y+24)%32-16);dy=abs((x-y+8)%32-16)
        grid=step(1.54-np.minimum(dx,dy),.78)
        glow=np.exp(-((y-510+.26*x)**2)/2200)*sat((1840-x)/232)*sat((x-770)/190)
        C=mix(field(a,[87,138,117],.35),field(b,[119,147,125],.25),sat(.32+medium*.08+streak*.17))
        C=mix(C,[196,244,205],glow*.84)
        C=mix(C,[15,22,20],grid*.97)
        H=.016*grain+.025*pits-.32*grid
        R+=-.46+.055*streak
    else:
        steel=field(quilt('iron'),[70,78,83],.93)
        zinc=field(quilt('zinc'),[145,144,133],.79)
        rust=sat((steel[:,:,0]-steel[:,:,2]+13)*.029)
        C=mix(steel,zinc,sat(fault*.08+.015))
        H+=.008*(lum(C)-75)-.11*rust
        R+=-.27+.22*rust+.045*streak;M=.86-rust*.58
        if n=='deck':
            # Staggered embossed checkers and recessed fasteners
            u=(x+y)%64-32;v=(x-y)%64-32
            d1=(u/26)**2+(v/6)**2;d2=((32-abs(u))/6)**2+((32-abs(v))/26)**2
            crest=sat((1.04-np.minimum(d1,d2))*1.6)
            C=mix(C,zinc,.45*crest);H+=1.87*crest;R-=.1*crest
        if n in ['deck','steel']:
            d=np.minimum(abs((x+512)%1024-512),abs((y+512)%1024-512))
            seam=sat(1.3-d*.31)
            C=shade(C,1-.61*seam-.19*np.exp(-d/15))
            H-=1.75*seam
        else:
            yellow=field(quilt('ochre'),[221,151,43],.86)
            worn=step(fault+.4*medium+.38*streak-1.85,.46)
            yellow=mix(yellow,steel,worn)
            green=field(quilt('paint'),[71,100,88],.71)
            for j,key in enumerate(styles if n=='trim' else hardware):
                s=slice(j*204, (j+1)*204 if j<9 else 2048)
                v=y[s]-102-204*j;edge=abs(v)
                A=steel[s];B=zinc[s];Y=yellow[s];G=green[s]
                col=A.copy();h=H[s];metal=M[s];rough=R[s]
                def trimline(t,k=.76):
                    nonlocal col
                    col=shade(col,1-.48*t);h[:]-=k*t
                if key=='danger':
                    col=mix(A*.6,Y,step(((x+v*.94)%256)-128+detail[s]*1.74));metal[:]=.13;rough+=.12
                elif key in ['brass','ochre']:col=Y;metal[:]=.15
                elif key in ['bolt','jamb','rib','duct','skirt','gauge']:
                    col={'bolt':A*1.08,'jamb':G,'rib':A*1.39,'duct':B*.72,'skirt':A*.67,'gauge':G*.8}[key]
                    if key in ['jamb','gauge']:metal[:]=.24
                    trimline(step(2.5-abs(edge-66)))
                    col=mix(col,B,.51*step(2-abs(edge-61)))
                    if key=='gauge':trimline(step(2-abs((x+128)%256-128)))
                    if key in ['bolt','rib','gauge','jamb','duct']:
                        r=((x%256-128)**2+(v if key in ['bolt','rib'] else edge-47)**2)**.5
                        trimline(step(16-r,4),.47);h+=step(13-r,3)*1.9
                        col=mix(col,B*1.18,step(12-r))
                        trimline(step(2-abs(v))*step(9-r) if key=='bolt' else step(6-r)*.68)
                elif key=='vent':
                    col=A*.79
                    trimline(step(17-abs((x+32)%64-32))*step(70-edge),3)
                elif key in ['cable','cableblack','gasket']:col=A*(.38 if key!='cable' else .58);metal[:]=.04
                elif key=='zinc':col=B
                elif key=='rail':col=G;metal[:]=.27
                elif key=='pewter':col=B*1.32
                elif key in ['red','oxide']:
                    col=mix(field(A,[155,61,38] if key=='red' else [139,88,53],.76),B,worn[s]);metal[:]=.45
                elif key in ['amber','light']:
                    col=mix(B,[255,187,79] if key=='amber' else [219,255,238],np.ones_like(h)*.965)
                    metal[:]=0;rough[:]=.19;h*=.1
                    if key=='amber':
                        sub=col[:,:1024]
                        U=x[:,:1024]%256-128
                        D=np.hypot(U,v);angle=np.arctan2(U,-v)
                        # Recessed ivory scale with a dead sector, faded
                        # red limit band, minor divisions and jewelled hub.
                        face=mix(field(B[:,:1024],[215,201,154],.27),[47,41,34],sat((D-70)/13))
                        face=mix(face,[153,58,32],step(angle-1.25,.02)*step(2.32-angle,.02)*step(6-abs(D-65)))
                        ticks=step(1.15-abs(np.sin(22*angle))*2.9)
                        tick=step(1.4-abs(np.sin(5.5*angle))*3.6)
                        marks=step(72-D)*step(D-60+tick*12)*ticks*step(2.36-abs(angle),.03)
                        face=mix(face,[35,37,32],marks)
                        face=mix(face,[87,63,38],step(1.2-abs(D-50))*step(2.4-abs(angle),.03))
                        needle=np.array([-1.24,.32,1.05,-.43],'f')[(x[:,:1024]//256).astype(int)]
                        line=U*np.cos(needle)+v*np.sin(needle)
                        along=U*np.sin(needle)-v*np.cos(needle)
                        hand=step(2.6-.02*along-abs(line))*step(65-along)*step(along+17)
                        face=mix(face,[39,31,26],np.maximum(step(8-D),hand))
                        face=mix(face,[140,129,95],step(4-D))
                        sub[:]=face
                        col[:,1024:]=mix(B[:,1024:],[235,167,89],sat(.77+.18*medium[s,1024:]+.13*detail[s,1024:]))
                if key not in ['amber','light']:
                    wear=sat((edge-84+detail[s]*3)*.24)
                    col=mix(col,B*1.28,wear*.74)
                    col=shade(col,1-.21*sat((edge-67)/14))
                    h+=wear*.4
                C[s]=col
    project(n,C,H,R,M)
def bake_all(reuse):
    for n in names:
        if not reuse or ('refresh' in __import__('sys').argv and n in ('service','annex')) or not all(os.path.isfile(samplepath(n,s)) for s in ('','_n','_orm')):make(n)
