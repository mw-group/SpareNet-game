"""Shared trim masters. Units in these height sculptures are physical texels.
A swatch is a regular grid high surface. Differential projection removes the
coarse profile already cut into the retopology before baking the normal.
"""
import bpy, numpy as np
from pathlib import Path
from layout import sizes,pack
from functools import lru_cache
rects=pack()
def uv(name,s,t):
    x,y,rot=rects[name];w,h=sizes[name]
    a,b=.5+s*(w-1),.5+t*(h-1)
    if rot:a,b=b,w-a
    return ((x+a)/4096,(y+b)/4096)
@lru_cache(None)
def source(name):
    im=bpy.data.images.load(str(Path('art/'+name+'.png').absolute()))
    im.colorspace_settings.name='Non-Color'
    w,h=im.size
    buf=np.empty(w*h*4,'f');im.pixels.foreach_get(buf)
    a=(buf.reshape(h,w,4)[::-1,:,:3]*255).copy()
    bpy.data.images.remove(im)
    print(name,a.shape,flush=True)
    return a
def scan(name,l=0,t=0,turn=False):
    # Unscaled texel crops. Offset successive full-size plates to avoid a straight repeat.
    a=source(name)
    if turn:a=a.transpose(1,0,2)
    return a[(t+H-1-py.astype('i'))%len(a),(l+px.astype('i'))%a.shape[1]]
def sat(t):return np.clip(t,0,1)
def c(t):return np.asarray(t,dtype='f')[...,None]
def blend(a,b,t):
    t=c(sat(t));return a*(1-t)+b*t
def g(d,w):return np.exp(-((d/w)**2))
def rand(w,h=None):
    h=h or w
    T=rng.standard_normal((H//h+2,W//w+2),dtype='f')
    if w==1 and h==1:return T[:H,:W]
    i=(px/w).astype('i');j=(py/h).astype('i')
    f=px/w-i.astype('f');q=py/h-j.astype('f')
    return (T[j,i]*(1-f)+T[j,i+1]*f)*(1-q)+(T[j+1,i]*(1-f)+T[j+1,i+1]*f)*q
def start(key):
    global W,H,x,y,px,py,e,ex,ey,A,R,M,high,coarse,contact,grain,rust,noise,blot,wave,speck,rng,scar
    W,H=sizes[key];py,px=np.indices((H,W),dtype='f')
    ex=np.minimum(px,W-1-px);ey=np.minimum(py,H-1-py);e=np.minimum(ex,ey)
    x=px/(W-1);y=py/(H-1);rng=np.random.default_rng(489+sum(map(ord,key)))
    grain=rand(1);speck=rand(3);wave=rand(61);blot=rand(13)
    noise=.28*grain+.61*speck+.58*blot+.37*wave+.34*rand(6)
    rust=[111,62,34]+c(13*blot+17*speck+11*grain)
    high=.048*grain+.045*speck+.036*blot
    contact=np.ones_like(x);coarse=np.zeros_like(x)
    # thin oblique gouges in the high surface
    scar=np.zeros_like(x)
    for i in range(1+int(W*H/12500)):
        length=rng.integers(16,125);v=rng.uniform(-1,1)
        xx,yy=rng.integers(W),rng.integers(H)
        sl=np.s_[max(0,yy-length):yy+length,max(0,xx-length):xx+length]
        dx=px[sl]-xx;dy=py[sl]-yy
        scar[sl]+=g(dy-v*dx-.34*speck[sl],rng.uniform(.48,1.7))*g(dx,.54*length)*sat(.72+.35*blot[sl])
def ground(im,r=.7,m=0,rough=.55):
    global A,R,M,high
    A=im.astype('f');R=x*0+r;M=x*0+m
    lum=A.mean(-1)
    high+=rough*np.clip((lum-lum.mean())/60,-1,1)
    R+=.022*grain+.037*speck+.041*blot+.032*wave-.0012*(lum-lum.mean())
def damage(bias,scale=1,cut=1):
    global A,R,M,high
    a=(noise+scale*scar+bias-1.72)
    paint=sat(4*(a+.29))
    show=sat(5*(a-.08))
    raw=[148,144,133]+c(18*grain+23*speck+13*blot)
    A=blend(blend(A,rust,paint),raw,show)
    M=M*(1-paint)+show*.89
    R=R*(1-paint)+paint*.83-show*.46
    high-=paint*.74*cut+scar*.38
def recess(d,w,depth,shade=.2):
    global A,high,contact
    high-=depth*g(d,w)
    contact*=1-shade*g(d,w*1.4)
def fastener(u,v,r,slot=0):
    global A,high,M,R,contact
    a=px-u*(W-1);b=py-v*(H-1)
    t=np.hypot(a,b)
    contact*=1-.43*g(t-r-1,3.5)-.16*g(t,r*1.85)
    h=r*.44*sat((r-t)/2.2)+sat(1-(t/r)**2)*r*.23
    if slot:h-=2*sat(r*.67-t)*sat(1.75-abs(.81*a+.58*b))
    metal=[128,120,104]+c(speck*19+grain*8+44*g(t-r+1,1.6)-32*(t/r)**2)
    A=blend(A,metal,r+.6-t);high+=h
    M=np.maximum(M,.88*sat(r+1-t));R-=.29*sat(r+1-t)
def weld(d,q):
    global high,A,contact
    p=d+.66*speck+blot
    seam=g(p,5)
    high+=seam*(3.2+np.cos((q+.15*p*p)*.79)*.78)
    A=blend(A,[113,95,81]+c(10*grain+15*noise),seam*.76)
    contact*=1-.3*g(abs(p)-6,2.7)
def timber(k):
    global A,high,contact
    if k.startswith('wood'):
        i=int(k[-1])
        t=[9,205,372,544,707,873][i]
        ground(scan('lumber',53,t)*.79+[15,14,13],.79,0,.77)
        contact*=(1-.38*g(ex,37)-.10*g(ex,126))*(1-.36*g(ey,5))*(.90+.10*sat(py/14))
        for u in [.049,.951]:fastener(u,.36 if i%2 else .64,5)
    elif k=='end':
        p=scan('fir',127,291)
        mid=np.hypot(px*.63,py-32)+blot*1.2+wave*5
        ground(p*.62+[31,29,22]+c(11*np.sin(mid*.75)+6*noise))
        contact*=.82-.23*g(ey,10)
    else:
        ground(scan('fir',11,dict(rail=39,beam=282,oak=810)[k])*.79+[19,15,11],.74,0,.69)
        contact*=1-.21*g(ex,24)
        if k!='oak':
            for u in [.055,.945]:
                for v in [.25,.755]:fastener(u,v,9,1)
            mark=sat((22-abs(ex-190)+.94*speck)/2)*sat(1.15-.48*noise-.3*wave)
            A=blend(A,[47,79,68]+c(6*speck+7*noise),mark*.84)
            high+=mark*.39
        else:contact*=.72+.20*y-.43*g(py,49)
    fibre=rand(18,1)
    high+=.095*fibre-.91*g(ey,3)-.38*scar
    A+=c(5*fibre+2*grain+17*scar+21*g(ey-5,2))
    contact*=(1-.31*g(ey,2))
def metal(k):
    global A,M,R,high,contact
    if k=='gold':
        a=scan('iron',120,788)
        a[-62:]=scan('iron',632,785)[12:74]
        ground([218,155,61]+c((a.mean(-1)-a.mean())*.5+3*wave+6*speck+2*grain),.32,.965,.29)
        A+=c(27*g(e-5,4)+27*scar+10*rand(84,12))
        high-=.29*scar+.65*g(e,3)
        contact*=(.75+.31*y-.34*g(py,22)-.29*g(ex,9))
        A+=c(22*g(y-.84,.039)-9*g(y-.71,.051))
        return
    if k in ['tyre','wheel']:
        t=np.hypot(x-.5,y-.5)*2
        ground([39,37,34]+c(5*wave+5*speck+3*grain),.79,0,.25)
        if k=='wheel':
            A=blend(A,scan('iron',0,0)*.81,sat((.61-t)*99));M=sat((.61-t)*64)*.83
            for a in np.arange(5)*np.pi*.4:fastener(.5+.201*np.cos(a),.5+.201*np.sin(a),8)
            fastener(.5,.5,21)
            for f in [.65,.76,.91]:recess(t-f,.016,1.7,.35)
        else:recess(np.sin(3*np.pi*y),.19,1.4,.39)
        return
    if k=='seal':
        t=np.hypot(x-.5,y-.5)*2+.012*noise
        ground([143,39,24]+c(9*noise),.45,.05)
        recess(t-.68,.042,2,.4);high+=3*g(t-.77,.08)
        for i in (-1,0,1):recess(np.hypot(x-.5+.14*i,y-.5+.04*i),.05,1.8,.4)
        return
    if k=='strap':
        ground(scan('duck',0,113)*[.54,.32,.16]+[80,36,4],.77,0,.41)
        rib=np.cos(py*2)*np.sin(px*1.8)
        A+=c(rib*13);high+=rib*.13
        recess(ey-12,3,2,.66)
        stitch=g(ey-12,1.31)*sat(np.cos(px*.54)*3+.84)
        high+=stitch*1.34;A+=c(stitch*120)
        return
    if k=='plug' or k=='nut':
        t=np.hypot(x-.5,y-.5)*2
        ground(scan('iron',574,24)*.88,.43,.86,.34)
        recess(t-.77,.039,1.85,.6)
        if k=='plug':
            recess(t-.5,.05,3,.35)
            groove=sat(5-abs(py-H*.5))*sat(34-abs(px-W*.5))
            high-=3*groove;A*=c(1-.6*groove)
        return
    y0={'steel':516,'nickel':72,'iron':302}[k]
    ground(scan('iron',52,y0)*(.85 if k!='nickel' else .82),.46,.81,.32)
    A+=c(13*scar+25*g(ey-7,4));high-=.51*scar+.82*g(ey,6)
    contact*=.92-.48*g(ey,3.2)-.22*g(ey,16)-.12*g(ex,14)
    if k=='nickel':A+=c(42*g(y-.66,.087)-54*g(y-.215,.16))
    if k=='steel':A+=c(27*g(ey-10,6)-10*g(py,86))
    if k=='iron':A*=.63
    f=sat((noise+g(e,21)-1.33)*2)
    A=blend(A,rust,f*.69);M*=1-f*.85;R+=.25*f
def body(k):
    global A,M,R,high,coarse,contact
    if k.startswith('case') or k in ['olive','lip']:
        idx=int(k[-1]) if k.startswith('case') else 0
        z=scan('olive',11+idx*328,18)
        z=z*.52+c(z.mean(-1)*.32)+[9,17,22]
        ground(z,.56,.045,.41)
        if k.startswith('case'):
            dx=px-(W-1)/2
            d=np.hypot(dx,np.maximum(0,abs(y-.5)-.346)*H)-.281*W
            if idx==3:
                t=sat(.185*W-abs(dx)+1.1*noise)*sat(2-noise)
                A=blend(A,[200,137,48]+c(9*noise+4*wave),t)
                high+=.38*t
            coarse=-21*sat((8-d)/22)
            high+=coarse+1.6*g(d-9,5)-.98*g(d+14,5)
            contact*=(1-.26*g(d+12,17)-.11*sat(-d*.05))*(1-.27*g(ey,44))
            A+=c(21*g(d-8,5))
            damage(1.12*g(d-8,9)+1.02*g(ey,21),1.8)
        elif k=='lip':
            d=py-61
            recess(d,5,4,.59);recess(d+24,4,1,.44)
            high+=3*g(d-13,7)
            A+=c(42*g(d-13,5)+26*g(ey-11,6))
            damage(.96*g(d-11,12)+.85*g(ey,15))
        else:damage(.84*g(e,12))
        return
    if k.startswith('rust') or k in ['door','frame']:
        if k.startswith('rust'):
            z=scan('oxide',10,16,True) if k=='rust0' else scan('oxide',304,102,True)
        else:z=scan('oxide',121,419 if k=='frame' else 552)
        ground(z*.77+[10,13,17]+c(5*rand(8,144)+3*rand(2,82)),.64,.025,.36)
        if k.startswith('rust'):
            s=abs((x*2)%1-.5)
            d=(s-.192)*W/2
            coarse=59*sat((.376-s)/.226)
            high+=coarse+1.6*g(d+17.8,4)-1.1*g(d-68,6)
            contact*=(1-.23*sat((s-.16)*4.4)-.15*g(d-68,9))*(.94-.22*g(py,110)*(k=="rust0")-.19*g(H-py,101)*(k=="rust1"))
            A+=c(27*g(d+17.8,5)+8*rand(50,211))
            damage(.75*g(d+17.8,11)+.65*g(ey,24)+.3*rand(4,92),1.8)
            # Common joint, with a native-size strip of the same enamel.
            if k=='rust0':
                A[:132]=blend(A[:132],rust[:132],sat((noise[:132]+.95*g(py[:132],64)-.91)*1.7))
            seam=sat(1-(H-1-py if k=='rust0' else py)/76)**2
            ref=scan('oxide',61,113)[((py+48 if k=='rust1' else py-H+49)%H).astype('i'),px.astype('i')]
            A=blend(A,ref*.77+[10,13,17]+c(27*g(d+17.8,5)),seam)
            contact[:]=contact*(1-seam)+seam*(1-.23*sat((s-.16)*4.4)-.15*g(d-68,9))*.94
        elif k=='door':
            d=ey-.205*H
            high+=1.7*g(d,6)-g(d-45,8)
            A+=c(16*g(d,6))
            contact*=1-.23*g(d-48,20)-.15*sat((d-43)*.03)
            damage(.93*g(d,11)+.18*rand(3,78),2)
        else:
            damage(.89*g(ey,22)+.25*rand(2,43))
            contact*=.95-.34*g(ey,8)-.14*g(py,45)
            weld(py-10,px)
            for u in [.08,.36,.64,.92]:fastener(u,.55,9)
        return
    i=k=='drum1'
    z=scan('blue',319 if i else 12,238 if i else 0)
    if k!='lid':
        # Move the scan boundary out of the paint field.
        z=scan('blue',366 if i else 4,-44)
        for j in range(44):
            z[j]=z[44+j];z[-1-j]=z[-45-j]
    ground(z*.78+[5,14,14],.52,.036,.33)
    if k=='lid':
        d=np.hypot(px-W*.5,py-H*.5)
        recess(d-309,7,3,.36);high+=2.8*g(d-295,9)
        contact*=1-.32*g(d-345,18)
        for cx,cy,r in [(.197,.50,57),(.817,.50,38)]:
            t=np.hypot(px-cx*W,py-cy*H)
            contact*=1-.5*g(t-r,16)
            weld(t-r,t+px+py)
        damage(1.21*g(d-327,29)+.61*g(d-309,17)+.11,2)
        return
    for v,h,tone in [(.803,.077,[218,205,166]),(.899,.012,[225,150,37]),(.704,.006,[235,183,72])]:
        t=sat((h-abs(y-v))*H+noise*1.66+wave*1.5)*sat(2.06-noise)
        A=blend(A,np.array(tone)+c(7*noise+.55*(A.mean(-1)-A.mean())),t)
        high+=t*.53;R+=t*.108
    d=np.minimum(abs(y-.325),abs(y-.662))*H
    contact*=(.84+.18*y-.38*g(py,72)-.25*g(ey,31))*(1-.29*g(d-22,13))
    A+=c(36*g(d,9))
    high+=1.5*g(d,10)
    damage(1.2*g(d,9)+1.05*g(ey,48)+.13*rand(4,71),1.83)
def fabric(k):
    global A,high,contact
    cash=k=='money'
    if cash:
        # Seamlessly join two native width portions of the same canvas.
        z=scan('duck',21,21)
        p=scan('duck',554,-326)
        z=blend(p,z,sat((y-.49)*9+.09*noise))
    elif k=='cloth':
        z=blend(scan('hessian',633,302),scan('hessian',56,540),sat((y-.42)*8+.16*noise))
    else:
        n=int(k[-1])
        z=scan(['hessian','hessian','duck'][n],[355,227,353][n],[28,556,552][n])
    if cash:ground(z*.83+[23,21,16],.89,0,.45)
    else:
        z=(z-z.mean())*.62+[138,122,99]
        ground(z,.89,0,.49)
    twill=np.sin(px*1.38+blot*.39)*np.cos(py*1.43+speck*.27)
    high+=twill*.17+wave*.42
    A+=c(6*twill+3*grain)
    if k!='cloth':
        for i in range(8):
            a=(x if i%2 else 1-x)
            d=(y-rng.uniform(.05,.95)-rng.uniform(-.68,.68)*a)*H+wave*6
            f=(g(d,10)-.61*g(d+15,12))*g(a,.32)
            high+=f*3.4;A+=c(f*27)
        s=px-W*(.152 if k!='sack1' else .827)-wave*5-.6*blot
        stitch=g(s+26,2)*sat(3*np.sin(py*.61)+.62)
        recess(s+26,4,1.6,.44)
        high+=2.6*stitch
        A+=c(52*stitch)
        l=sat(11-abs(s))+sat(4-abs(s-22))
        A=blend(A,([37,65,90] if cash else [51,64,58])+c(19*noise),l*sat(.79+.12*noise))
        contact*=(1-.39*g(ex,64))*(1-.57*g(py,72)-.32*g(H-py,62))
        if cash:contact*=1-.41*g(y-.772,.058)
        else:
            seam=H-py-13+blot
            thread=g(seam-4,1.9)*sat(2*np.sin(.68*px)+1)
            recess(seam,3,2.4,.54)
            high+=thread*2;A+=c(thread*65)
    else:
        contact*=.971-.226*g(e,68)
        high+=.67*rand(11,64)
        A+=c(7*blot+8*wave)
def stone(k):
    global A,R,high,contact
    z=scan('cement',66,94)
    ground(z*.79+[25,25,24],.88,0,.74)
    if k=='stripe':
        mark=scan('wear',23,365)
        d=np.sin((x*4+.78*y+.2)*np.pi*2)+.028*noise
        pigment=blend([33,33,32],[229,159,27],sat(d*45))
        paint=sat((mark[:,:,0]-mark[:,:,2]-43)/68)*sat(2.28-.71*noise-.86*g(ey,21))
        A=blend(A,pigment+c((z.mean(-1)-160)*.36+6*noise+3*grain),paint)
        high+=.87*paint;R-=.23*paint
        contact*=1-.19*g(py,14)
    else:
        contact*=.91+.06*y-.45*g(py,69)-.13*g(py,194)+.16*g(y-.411,.151)-.081*g(y-.592,.033)-.2*g(1-y,.031)
        high+=1.1*g(y-.573,.009)-.72*g(y-.594,.005)
        A=blend(A,[93,63,43]+c(17*noise),g(py,130)*sat(.51+.25*noise))
        for u,v in [(.246,.77),(.749,.77),(.236,.35),(.731,.35)]:
            dx=px-u*W;dy=py-v*H
            t=np.hypot(dx,dy)+noise*1.6
            recess(t,14,11,.7);high+=g(t-18,4)
            contact*=1-.17*g(dx,8)*g(dy,85)*sat(-dy/10)
    high+=.11*speck+.072*grain+wave*.38
    A+=c(.024*grain+rand(6,75)*4)
def master(k):
    start(k)
    if k.startswith('wood') or k in ['end','rail','beam','oak']:timber(k)
    elif k in ['tyre','wheel','seal','strap','plug','nut','steel','nickel','gold','iron']:metal(k)
    elif k in ['cast','stripe']:stone(k)
    elif k.startswith('sack') or k in ['money','cloth']:fabric(k)
    else:body(k)
def bake_tile(k):
    # Horizon occlusion along eight azimuths. Positive Z is out of the high grid.
    master(k)
    z=high.astype('f')
    occ=np.zeros_like(z)
    h=np.pad(z,48,mode='edge')
    for u,v in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
        slope=np.zeros_like(z)
        for q in (1,3,7,14,27,48):
            i=48+v*q;j=48+u*q
            slope=np.maximum(slope,(h[i:i+H,j:j+W]-z-.19)/(q*np.hypot(u,v)))
        occ+=slope/np.sqrt(1+slope*slope)/8
    ny,nx=np.gradient(z)
    curv=np.clip(-.5*(np.gradient(ny,axis=0)+np.gradient(nx,axis=1)),-1,1)
    ny,nx=np.gradient(z-coarse)
    ao=sat((1-occ*.92)*np.sqrt(contact))
    alb=A*c(contact*(1-.48*occ))+c(curv*18)
    orm=np.stack([ao,np.clip(R-.094*curv,.20,.995),sat(M)],axis=2)*255
    X,Y,rot=rects[k]
    # tangent frame follows rotation inside the atlas
    nn=np.stack([-ny,nx,np.ones_like(nx)] if rot else [-nx,-ny,np.ones_like(nx)],axis=2)
    nn=127.5*(nn/np.linalg.norm(nn,axis=2,keepdims=True)+1.)
    for dst,im in zip(maps,[alb,nn,orm]):
        if rot:im=im.transpose(1,0,2)[::-1]
        p=np.pad(np.clip(im+.5,0,255).astype('uint8'),((10,10),(10,10),(0,0)),mode='edge')
        dst[Y-10:Y-10+len(p),X-10:X-10+p.shape[1]]=p
    np.savez('hd/relief/'+k+'.npz',height=z.astype('f2'),curvature=curv.astype('f2'),ao=ao.astype('f2'))
names=['albedo','normal','orm']
def bake(geometry):
    global maps
    Path('hd/relief').mkdir(exist_ok=True)
    maps=[np.full((4096,4096,3),c,'uint8') for c in [(80,67,52),(128,128,255),(255,189,0)]]
    for k in sizes:
        print('Sculpt and project',k,flush=True)
        bake_tile(k)
    source.cache_clear()
    # Larger contact shadows are projected from the actual high meshes.
    if geometry is not None:
        maps[0][:]=(maps[0]*c(1-.36*sat(geometry))+.5).astype('uint8')
        maps[2][:,:,0]=(maps[2][:,:,0]*(1-.74*sat(geometry))+.5).astype('uint8')
    s=bpy.context.scene;s.view_settings.view_transform='Standard'
    s.render.image_settings.file_format='JPEG'
    s.render.image_settings.quality=95;s.render.image_settings.color_mode='RGB';s.render.dither_intensity=0
    for dst,name in zip(maps,names):
        buf=bpy.data.images.new(name,width=4096,height=4096,float_buffer=True,alpha=False)
        rgba=np.ones((4096,4096,4),'f')
        table=np.arange(256,dtype='f')/255
        table=np.where(table>.04045,((table+.055)/1.055)**2.4,table/12.92)
        rgba[:,:,:3]=table[dst]
        buf.pixels.foreach_set(rgba.ravel());del rgba
        buf.save_render(str(Path('hd/'+name+'.jpg').absolute()),scene=s)
        bpy.data.images.remove(buf)
    maps=[]
