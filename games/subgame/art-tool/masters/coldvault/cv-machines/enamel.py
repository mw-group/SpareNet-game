"""Native-res cast surfaces and trim reliefs. Atlas pixel origin upper left."""
import numpy as np
from math import pi
tiles={
'teal':(0,0,1200,1024),'pipe':(1200,0,1248,1024),'ochre':(2448,0,1040,1024),'wheel':(3488,0,608,624),'seat':(3488,624,608,400),
'steel':(0,1024,1200,1024),'duct':(1200,1024,1248,1024),'panel':(2448,1024,1040,1024),'gold':(3488,1024,608,1024),
'reel':(0,2048,1504,1504),'door':(1504,2048,784,1360),'vent':(2288,2048,928,704),
'board':(2288,2752,928,800),'gauge':(3216,2048,440,440),'dial':(3656,2048,440,440),
'breaker':(3216,2488,880,480),'wire':(3216,2968,880,360),'cord':(3216,3328,880,224),
'bolt':(1504,3408,784,144),'warning':(0,3552,1472,224),'bed':(0,3776,1472,320),
'band':(1472,3552,1312,200),'lip':(1472,3752,1312,168),'oak':(1472,3920,1312,176),
'iron':(2784,3552,768,544),'shadow':(3552,3552,544,544)}
pad=12
def uv(t,u,v):
    x,y,w,h=tiles[t]
    return ((x+pad+(w-2*pad)*u)/4096,1-(y+pad+(h-2*pad)*v)/4096)

def sat(v):return np.clip(v,0,1)
def nd(v):return np.asarray(v)[...,None]
def mix(a,b,f):return a+nd(sat(f))*(np.asarray(b)-a)
def gauss(d,s):return np.exp(-.5*(d/s)**2)
def band(d,r):return sat(r+.5-abs(d))
def noise(s,sy=None):
    sy=sy or s
    R=rng.standard_normal((int(H/sy)+3,int(W/s)+3),dtype='f')
    x=X/s;y=Y/sy
    i,j=x.astype('i'),y.astype('i')
    u,v=x-i.astype('f'),y-j.astype('f')
    u=u*u*(3-2*u);v=v*v*(3-2*v)
    return (1-v)*((1-u)*R[j,i]+u*R[j,i+1])+v*((1-u)*R[j+1,i]+u*R[j+1,i+1])

def read_paint(root):
    import bpy
    global refs
    refs=[]
    for i in range(1,4):
        f=bpy.data.images.load(str(root/f'hd/source{i}.png'))
        w,h=f.size;pix=np.empty((h,w,4),dtype='f')
        f.pixels.foreach_get(pix.ravel())
        for row in range(2):
            for k in range(2):
                y=int((row+.5)*h/2);x=int((k+.5)*w/2)
                v=pix[::-1][y-293:y+293,x-293:x+293,:3]*255
                refs.append(v)
        bpy.data.images.remove(f)
def sample(i,ox,oy):
    ref=refs[i]
    return ref[(Y.astype('i')+oy)%586,(X.astype('i')+ox)%586]
def composite(sources,col,weight):
    # Overlap multiple independent plates at native pitch. Feather joins through grain masks.
    a,b=sources
    j,k=rng.integers(0,586,2)
    A=sample(a,j,k);B=sample(b,j+277,k+281)
    d=np.minimum(abs((X+j)%586-293),abs((Y+k)%586-293))
    e=np.minimum(abs((X+j+277)%586-293),abs((Y+k+281)%586-293))
    def remap(C,i):
        diff=C-np.mean(refs[i],(0,1))
        return np.array(col,'f')+weight*(diff*.66+nd(diff.mean(2))*.34)
    ratio=sat(.5+.0017*(e-d)+.18*fog+.06*grit)
    ratio=sat(ratio+sat((d-251)/32)-sat((e-251)/32))
    return mix(remap(A,a),remap(B,b),ratio)
def put(c,f):
    global color
    color=mix(color,c,f).astype('f')
def tone(v):
    global color
    color*=nd(v)
def inc(v):
    global color
    color+=nd(v)

# High relief is stored at one sample for every master texel.
def recess(d,amount,r=3):
    global z
    z+=amount*sat(.5-d/r)
def groove(d,width=1.4,depth=2.3):
    global z
    profile=gauss(d,width)
    z-=profile*depth
    tone(1-.58*profile-.15*gauss(d,width*4))
    inc(19*gauss(abs(d)-width*2.25,width*.65))
def rect(x,y,w,h,r):
    dx=abs(X-x)-w/2+r;dy=abs(Y-y)-h/2+r
    return np.hypot(np.maximum(dx,0),np.maximum(dy,0))+np.minimum(np.maximum(dx,dy),0)-r
def fastener(x,y,r,slot=False):
    global z,metal,rough
    dx=X-x;dy=Y-y;d=np.hypot(dx,dy);a=np.arctan2(dy,dx)
    t=(a+.7+x*.041)%(pi/3)-pi/6
    q=d if slot else d*np.cos(t)
    rim=sat(1.35*r-d+.5)
    tone(1-.43*gauss(d,1.9*r))
    put(np.array([102,90,77])+nd(8*grain+7*grit),rim)
    put([29,26,25],1.17*r-d)
    put(np.array([126,119,105])+nd(8*grain+4*grit+17*np.cos(t*10)),r-q)
    recess(d-r*1.32,1.7,1.7)
    recess(q-.95*r,4,2.4)
    recess(q-.70*r,1.6,2)
    if slot:
        b=band(dx*.71+dy*.71,1.25)*sat(.69*r-d)
        z-=2*b;put([30,25,23],b)
    metal+=rim*(.78-metal)
    rough+=rim*(.45-rough)
def corners(x,y,w,h,r):
    for u in [-1,1]:
        for v in [-1,1]:fastener(x+u*w*.5,y+v*h*.5,r,True)
def slats(x,y,w,h,n):
    global z,metal
    d=rect(x,y,w,h,12);p=h/n;f=(Y-y+h/2)%p/p
    groove(d-4,2,4);recess(d,-8,5)
    a=sat(.5-d)
    z+=a*(8*sat((f-.35)*2)-5*sat((f-.91)*12))
    put(np.array([18,19,18])+nd(3*grain+3*fog+65*sat((f-.52)*2.2)+40*gauss(f-.88,.036)),a)
    metal+=a*(.54-metal)
def instrument(angle):
    global z,metal,rough
    dx=X-W/2;dy=Y-H/2
    R=W*.498;r=np.hypot(dx,dy);d=r/R
    a=np.arctan2(dx,-dy)
    tone(.67+.28*gauss(d-.955,.04))
    groove(r-.957*R,1.8)
    groove(r-.895*R,2.9)
    recess(r-.92*R,3,4)
    recess(r-.887*R,-6,6)
    g=sat((.886-d)*R)
    put(np.array([228,213,175])+nd(grain*3+fog*2-48*gauss(d-.875,.065)-9*gauss(d-.26,.14)),g)
    metal*=1-g;rough+=g*(.24+.016*fine-rough)
    for l,h,t in [(.72,.735,2.4),(.53,.535,2.4),(.59,.71,2.31)]:
        mask=sat((h-d)*R)*sat((d-l)*R)*(abs(a)<t)
        if l==.59:
            put([163,55,28],mask*(a>1.44));put([64,114,99],mask*(a<-.98))
        else:put([57,46,34],mask)
    for k,j,b in [(pi/50,.653,.79),(pi/10,.57,1.95)]:
        put([34,29,26],band(((a+k/2)%k-k/2)*r,b)*sat((.79-d)*R)*sat((d-j)*R)*(abs(a)<2.4))
    for v in [-1,1]:fastener(W/2+v*R*.45,H/2+R*.39,6,True)
    u=dx*np.cos(angle)+dy*np.sin(angle);v=dx*np.sin(angle)-dy*np.cos(angle)
    mask=sat(v+R*.28)*sat(R*.76-v)
    put([71,59,48],.42*band(u-3,6-v*.017)*mask)
    put([32,25,21],band(u,5-v*.019)*mask)
    put([185,50,23],band(u,1.85)*mask*(v>R*.51))
    put([41,30,24],.105*R-r)
    put([138,107,65],.069*R-r);put([49,45,36],.035*R-r)
    put([197,222,224],.17*g*sat((-dy-dx*.36)/R*10-1.32))
    z[:]=z*(1-g)+g*(2.6-d*d*3+grain*.012)

swatches={
'teal':((0,4),(56,100,103),.85,.52,.09),'pipe':((1,5),(150,57,40),.92,.59,.065),
'ochre':((2,8),(199,133,47),.77,.59,.06),'wheel':((1,5),(182,43,28),.68,.42,.07),
'steel':((3,11),(100,98,91),.72,.47,.75),'duct':((7,11),(135,139,136),.91,.56,.69),
'panel':((4,0),(74,103,102),.75,.56,.09),'gold':((8,2),(203,136,47),.70,.51,.12),
'reel':((6,10),(166,124,80),.97,.78,0),'oak':((6,10),(139,99,62),.81,.77,0),
'door':((4,0),(104,128,121),.75,.54,.06),'vent':((0,4),(53,90,92),.7,.58,.11),
'board':((0,4),(67,82,80),.5,.45,.15),'breaker':((3,11),(56,54,50),.5,.52,.27),
'gauge':((11,9),(160,129,88),.69,.33,.77),'dial':((3,11),(130,122,102),.7,.34,.74),
'iron':((3,9),(89,78,70),.7,.59,.62),'bed':((3,9),(83,75,68),.9,.63,.55),
'lip':((9,3),(99,82,69),.85,.59,.62),'band':((3,0),(78,87,83),.77,.58,.57),
'warning':((8,2),(213,147,43),.7,.57,.06),'cord':((9,11),(153,91,52),.62,.4,.77),
'wire':((3,11),(45,42,38),.26,.49,.04),'bolt':((11,3),(131,120,104),.65,.43,.77),
'seat':((9,3),(103,90,77),.78,.49,.72),'shadow':((3,9),(29,25,23),.3,.74,.16)}
def sculpt(t):
    global color,z,rough,metal,W,H,X,Y,grain,fog,grit,fine
    a,b,w,h=tiles[t];W=w-2*pad;H=h-2*pad
    Y,X=np.indices((H,W),dtype='f')+.5
    U=X/W;V=Y/H
    grain=rng.standard_normal((H,W),dtype='f')
    fog=noise(65);grit=noise(6);fine=noise(1.8)
    patina=.56*noise(16)+.47*grit+.26*fine+.12*grain+.46*fog
    drip=.5*noise(3,65)+.5*noise(11,170)
    sources,col,weight,ro,me=swatches[t]
    if t in ['teal','panel','door','board','pipe']:weight*=.75
    color=composite(sources,col,weight)
    if t in ['teal','door','panel','board']:
        mask=sat((np.mean(col)-color.mean(2)-17)/15)
        put(np.array([105,69,45])+nd(grain*10+grit*4),mask*.74)
    ed=np.minimum.reduce((X,Y,W-X,H-Y))
    edge=gauss(ed,15);end=gauss(np.minimum(Y,H-Y),9)
    v=color.mean(2)-np.mean(col)
    z=(.007*v+.037*fine+.028*grain+.11*patina+.42*fog).astype('f')
    rough=(ro+.032*grain+.035*patina-.0021*v).astype('f')
    metal=np.full_like(z,me)
    inc(1.9*grain+1.25*fine+4.7*patina+2.6*drip)
    wood=t in ['oak','reel']
    if not wood and t not in ('shadow','gauge','dial','wire'):
        mask=.78*patina+.22*drip+.49*grit+.24*grain
        if t in ['door','ochre','panel','board','vent','duct','breaker']:mask+=edge*.95+gauss(H-Y,43)*.46
        if t in ['band','bed','lip','warning']:mask+=end*.88
        bare=sat((mask-2.22)*5)
        rust=sat((mask-2.48)*6)
        put([114,66,41],sat((mask-1.49)*.62)*.68)
        put(np.array([166,150,124])+nd(grain*16),bare)
        put(np.array([108,58,31])+nd(grain*12+fog*14),rust)
        put([49,37,28],(mask-3.13)*4)
        metal+=bare*(.88-metal);metal*=1-rust*.90
        rough+=.24*rust-.12*bare
        z-=.63*bare+.28*rust
        # Localised scuff cuts through paint
        for i in range(int(W*H/7400)):
            x,y=rng.uniform(0,W),rng.uniform(0,H);l=rng.uniform(7,67);theta=rng.uniform(0,pi)
            ix=np.s_[max(0,int(y-l)):int(y+l+1),max(0,int(x-l)):int(x+l+1)]
            dx=X[ix]-x;dy=Y[ix]-y
            u=dx*np.cos(theta)+dy*np.sin(theta);q=dy*np.cos(theta)-dx*np.sin(theta)
            f=sat(1-(u/l)**2)*sat(.69+fine[ix]*.35)*sat(.99-abs(q+.00095*u*u))
            color[ix]+=nd(f*(86 if i%3 else -54))
            z[ix]-=.43*f;rough[ix]-=.14*f;metal[ix]+=.28*f
    if t=='seat':
        e=np.minimum(Y,H-Y);tone(.75+.37*gauss(V-.31,.21))
        groove(e-14,3,3)
        inc(19*gauss(e-23,3))
        for offset in (37,43,51,60,68):
            groove(Y-offset,.77,.42)
        r=np.hypot((U-.5)*1.25,(V-.53))
        tone(1-.53*gauss(r,.225))
        groove((r-.293)*H,2.7)
        recess((r-.281)*H,3.6,4)
    if t in ('teal','pipe','steel','gold','wheel','cord','iron'):
        tone(1.12-.50*V**1.6+.045*gauss(V-.27,.16))
        if t in ('teal','pipe','wheel'):
            tone(1.02-.32*sat(V*1.8-.45))
            inc(14*gauss(V-.235,.134)+5*gauss(V-.246,.039)+4*gauss(V-.868,.042))
        if t=='teal':
            # Oxide freckles sit below exposed primer on the rough cast body.
            blot=.68*patina+.43*grit+.21*fine+.14*grain
            put(np.array([148,115,80])+nd(11*grain),sat((blot-1.78)*5)*.79)
            put(np.array([106,58,28])+nd(12*grain),sat((blot-2.01)*5))
            put(np.array([135,87,48])+nd(15*patina),sat(-v*.048-1.02)*.83)
            z-=.47*sat((blot-1.82)*5)
            tone(1-.23*gauss(V-.78,.18))
        if t=='iron':
            tone(.69/(1.12-.50*V**1.6+.045*gauss(V-.27,.16)))
        if t=='steel':
            tone(.85+.47*gauss(V-.27,.11)-.19*V)
        if t=='pipe':
            tone(1-.20*gauss(H-Y,96))
            # roll seam and a welded bead
            weld=abs(X-W*.46+grit*.4+fog)
            tone(1-.23*gauss(weld,10))
            z+=2.1*gauss(weld,4)*(.87+.13*np.cos(.84*Y-weld*.48))
            inc(13*gauss(weld,3))
        if t=='steel':
            inc(2*noise(64,1.5))
    if t in ('door','panel','ochre','vent','board','duct','breaker'):
        tone((1.05-.18*V-.21*gauss(H-Y,49))*(1-.32*gauss(ed,15)))
        groove(ed-6,2,3);recess(11-ed,2.5,6)
        corners(W/2,H/2,W-52,H-52,7.2)
        rain=gauss(Y,190)*sat(drip-1.05)*.68+gauss(H-Y,90)*sat(patina-1)*.46
        put(np.array([76,44,28])+nd(7*grain),rain*.74)
    if t=='door':
        slats(W*.5,H*.795,W*.69,H*.20,7)
        d=rect(W*.46,H*.485,241,52,5)
        put([185,169,136],sat(1-d+patina)*.88)
        groove(d,1.6);recess(d,1.8)
        for x in [-99,99]:fastener(W*.46+x,H*.485,5,True)
        d=rect(W*.5,H*.235,W*.72,H*.286,9)
        tone(1-.16*sat(.5-d));groove(d,2.4);recess(d,3)
        corners(W*.5,H*.235,W*.72-38,H*.286-38,6.4)
    if t=='board':
        groove(Y-H*.535,1.4)
        for k in [0,1]:
            x=(.26+.48*k)*W
            d=rect(x,H*.634,.438*W,.138*H,8)
            groove(d);put([31,33,31],sat(-d)*.84);recess(d,-3)
            for j in range(4):
                dx=X-x-(j-1.5)*.102*W
                put([185,172,144],band(Y-H*.684,3)*band(dx,18))
        for k in range(7):
            x=W*(.11+.13*k)
            d=rect(x,H*.844,.104*W,.214*H,7)
            groove(d,1.6);put([29,29,27],sat(-d)*.87);recess(d,-4)
            put([203,186,158],band(Y-H*.759,4)*band(X-x,16))
    if t=='breaker':
        d=rect(W*.5,H*.626,W*.67,H*.48,18)
        groove(d,2);put([18,16,16],sat(-d)*.9);recess(d,-7)
    if t=='vent':slats(W/2,H/2,W-83,H-78,10)
    if t in ('dial','gauge'):instrument(-.94 if t=='dial' else .48)
    if t=='duct':
        m=np.minimum(abs(V-U),abs(1-V-U))*H
        z-=4*gauss(m,5)+11*gauss(m,100)
        tone(1-.27*gauss(m,9));inc(14*gauss(m-14,6)+11*np.sign(V-.5)*gauss(m,90))
    if t=='reel':
        d=np.hypot(X-W/2,Y-H/2)
        for i in [1,2,3,4,5,6,7]:
            groove(X-W*i/8-.55*grit-.43*fine,2.6,4)
        for i in range(28):
            a=i*pi/14+.072
            fastener(W/2+.46*W*np.sin(a),H/2+.46*W*np.cos(a),5,True)
        z+=v*.013+noise(2,108)*.21
        tone(1-.49*gauss(d-W*.12,84)-.24*gauss(d-W*.5,38))
        groove(d-.484*W,1.6)
    if t=='oak':inc(noise(46,2)*6)
    if t=='bolt':
        inc(30*gauss(V-.38,.18))
    if t=='wire':
        f=Y%42/42
        z+=6*np.sin(f*pi)
        tone(.4+.72*np.sin(f*pi));inc(16*gauss(f-.29,.082))
    if t=='warning':
        put(np.array([33,33,31])+nd(grain*4+patina*5),sat(W/20-abs((X+Y*.94)%(W/5)-W/10))*sat(2.52-patina))
    if t in ('bed','band','lip','oak','warning','bolt'):
        e=np.minimum(Y,H-Y)
        tone((1.09-.29*V)*(1-.42*gauss(e,13)))
        groove(e-5,1.9);recess(10-e,2,4)
        if t=='lip':groove(Y-H/2,3,3.8)
        if t in ('bed','band'):
            for i in range(4):fastener((i+.5)*W/4,H/2,16 if t=='bed' else 13)
    if t=='shadow':tone(1.26-1.05*V)
    return z

def bake(t):
    # Orthogonal projection through a dense gridded relief in the trim's
    # local tangent frame. Horizon AO, gradients and signed mean curvature.
    v,u=np.gradient(z)
    nx=-u;ny=v
    l=np.sqrt(1+nx*nx+ny*ny)
    normal=np.stack((nx/l,ny/l,1/l),2)
    curv=-.5*(np.gradient(u/l,axis=1)+np.gradient(v/l,axis=0))
    occ=np.zeros_like(z)
    for i,j in [(1,0),(0,1),(-1,0),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
        peak=np.zeros_like(z)
        for k in [2,4,8,16,31]:
            slope=(np.roll(z,(i*k,j*k),axis=(0,1))-z)/(k*(i*i+j*j)**.5)
            peak=np.maximum(peak,slope)
        occ+=peak/np.sqrt(1+peak*peak)
    ao=sat(1-.82*occ/8+np.minimum(0,curv)*.24)
    out=color*nd(ao**.71)+nd(63*curv)
    orm=np.stack((ao,sat(rough-.22*curv),sat(metal)),2)
    return out,(normal+1)*127.5,orm*255
def paint(root):
    global rng
    rng=np.random.default_rng(81017)
    read_paint(root)
    height=np.zeros((4096,4096),'f')
    maps=np.empty((3,4096,4096,3),'uint8')
    for t,(x,y,w,h) in tiles.items():
        print('Sculpt and bake',t,flush=True)
        zz=sculpt(t)
        height[y:y+h,x:x+w]=np.pad(zz,pad,mode='edge')
        for i,arr in enumerate(bake(t)):
            maps[i,y:y+h,x:x+w]=np.pad(np.clip(arr+.5,0,255).astype('uint8'),((pad,pad),(pad,pad),(0,0)),'edge')
    np.save(root/'hd/relief.npy',height)
    return maps
