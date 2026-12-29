"""The high relief master. Each section is sculpted in texel space, y down.
Z values in texels above (or below) the tangent plane. Bake from this common
dense displaced surface, so castings sharing a trim inherit identical detail."""
import numpy as np, math, zlib,struct,bpy,os
from pathlib import Path
from numpy import sin,cos,pi,exp,sqrt,abs,maximum,minimum,arctan2
tiles={
'jade':(0,0,1776,1880),'kick':(0,1880,1776,496),
'wire':(0,2376,1056,552),'grid':(1056,2376,720,552),
'red':(0,2928,768,456),'hot':(768,2928,336,456),'eye':(1104,2928,336,456),'bolt':(1440,2928,336,456),
'sash':(0,3384,1776,224),'milk':(0,3608,1776,224),'neon':(0,3832,1776,128),'rubber':(0,3960,1776,136),
'well':(1776,0,1080,1040),'dial':(2856,0,620,620),'cap':(3476,0,620,620),
'brass':(2856,620,1240,220),'vent':(2856,840,1240,200)}
y=1040
for name,h in [('rim',332),('beam',408),('slat',288),('warning',256),('yellow',304),('steel',420),('iron',376),('panel',672)]:
    tiles[name]=(1776,y,2320,h);y+=h
assert y==4096
def tex(key,u,v):
    x,y,w,h=tiles[key]
    return ((x+12+(w-24)*u)/4096,(y+12+(h-24)*v)/4096)
def png(path,a):
    def chunk(k,d):
        return struct.pack('>I',len(d))+k+d+struct.pack('>I',zlib.crc32(k+d))
    h,w,c=a.shape
    with open(path,'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6 if c==4 else 2,0,0,0)))
        f.write(chunk(b'IDAT',zlib.compress(b''.join(b'\0'+r.tobytes() for r in a),8)))
        f.write(chunk(b'IEND',b''))
def sat(a):return np.clip(a,0.,1.)
def bell(d,r):return exp(-(d/r)**2)
def sources():
    def read(i):
        img=bpy.data.images.load(os.path.abspath('sources/metal%d.png'%i),check_existing=False)
        img.colorspace_settings.name='Non-Color'
        w,h=img.size
        pixels=np.empty(w*h*4,'f');img.pixels.foreach_get(pixels)
        array=pixels.reshape(h,w,4)[::-1,:,:3]*255
        bpy.data.images.remove(img)
        for y in (0,h//2):
            for x in (0,w//2):yield array[y+14:y+h//2-14,x+14:x+w//2-14].copy()
    return list(read(1))+list(read(2))

def surface(name,loc,src):
    xx,yy,ww,hh=loc
    rng=np.random.default_rng(134961+xx+yy)
    w,h=ww-24,hh-24
    y,x=np.indices((h,w),'f')+.5
    u,v=x/w,y/h
    def noise(dx,dy=None):
        dy=dy or dx
        grid=rng.standard_normal((int(h/dy)+3,int(w/dx)+3),dtype='f')
        a,b=x/dx,y/dy
        i,j=a.astype('i'),b.astype('i')
        a-=i;b-=j
        a=a*a*(3-2*a);b=b*b*(3-2*b)
        return ((1-b)*((1-a)*grid[j,i]+a*grid[j,i+1])+b*((1-a)*grid[j+1,i]+a*grid[j+1,i+1]))
    def quilt(index):
        # Two stochastic, offset native-pixel crops crossfade through the seams.
        tile=src[index];n=tile.shape[0]
        def patch():
            a,b=(x.astype('i')+int(rng.integers(n)))%n,(y.astype('i')+int(rng.integers(n)))%n
            c,d=(a+n//2)%n,(b+n//2)%n
            g=sat((minimum(minimum(a,n-a),minimum(b,n-b))-2)/63).astype('f')
            ex,ey=(a+n//2)%n,(b+n//2)%n
            sx=sat((minimum(a,n-a)-2)/83).astype('f')[:,:,None]
            sy=sat((minimum(b,n-b)-2)/83).astype('f')[:,:,None]
            return (tile[b,a]*sx+tile[b,c]*(1-sx))*sy+(tile[d,a]*sx+tile[d,c]*(1-sx))*(1-sy)
        return patch()-tile.mean((0,1))
    fine=rng.standard_normal(x.shape,dtype='f')
    fleck=noise(1.85);cluster=noise(5);cloud=noise(22);pool=noise(69);swipe=noise(137,23)
    rain=noise(2,91)*.51+noise(7,176)*.85
    grain=noise(87,1.25)
    chip=.7*fleck+.71*cluster+.59*cloud+.37*fine+.31*pool
    edge=minimum(y,h-y);end=minimum(x,w-x);d=minimum(edge,end)
    metal,rough=.55,.5
    # coating, colour, variation in roughness and substrate
    if name in ('jade','panel','sash'):
        base=(61,98,83) if name!='sash' else (54,83,72)
        art=quilt(0)*.86+quilt(4)*.52
        metal,rough=.065,.56
    elif name in ('iron','beam','well','grid','rubber','wire','vent'):
        base=dict(well=(64,72,76),iron=(56,63,69),beam=(55,64,70),rubber=(29,33,33),wire=(57,76,72),grid=(67,72,75),vent=(38,44,47))[name]
        art=quilt(1)*.84+quilt(5)*.42
        if name=='rubber':metal,rough=.02,.65
    elif name in ('yellow','warning','dial','brass'):
        base=(218,150,38) if name in ('yellow','warning') else (176,121,56)
        art=quilt(3 if name in ('yellow','warning') else 7)
        metal,rough=(.09,.53) if name in ('yellow','warning') else (.8,.36)
    else:
        base=dict(slat=(109,111,108),milk=(182,179,158),kick=(90,97,98),rim=(157,153,143)).get(name,(151,148,139))
        art=quilt(2)*.71+quilt(6)*.68
        metal,rough=(.71,.38) if name not in ('milk','slat') else (.24,.49)
    rgb=np.float32(base)+art
    pat=pool*3.3+cloud*2+cluster*1.6+fleck*1.8+fine*2.9+rain*1.9
    Z=fine*.037+fleck*.046+cluster*.056+cloud*.19+pool*.41+art.mean(2)*.005
    ao=x*0+1;alpha=x*0+1
    mt=x*0+metal;rg=x*0+rough+.045*pool+.04*cloud+.02*fleck+.019*fine-art.mean(2)*.0017
    def put(c,t=1.):
        a=sat(t)
        if np.ndim(a):a=a[...,None]
        rgb[:]=rgb*(1-a)+np.float32(c)*a
    def light(f):rgb[:]+=np.broadcast_to(f,x.shape)[...,None]
    def line(ds,r,val):light(val*bell(ds,r))
    def cut(ds,width=2,depth=1.9):
        k=bell(ds,width)
        Z[:]-=depth*k
        ao[:]*=1-.54*k-.22*bell(ds,width*2.2)
        line(abs(ds)-width*1.65,width*.62,15)
    def wear(ds,scale=1.,amount=1.):
        hit=chip+scale*(bell(ds,9)*2.3+bell(ds,1.7)*1.96)
        oxide=sat((hit-2.71)*2.0)*amount
        prime=sat((hit-3.38)*2.6)*amount
        exposed=sat((hit-3.91)*3.5)*amount
        put((113,63,35),oxide*.91);put((45,40,35),prime)
        put((181,164,135),exposed)
        rg[:]+=oxide*.26-exposed*.44
        mt[:]=mt*(1-oxide)+exposed*.85
        light(oxide*(fine*12+fleck*9));line(ds,1.5,19*amount)
        Z[:]+=.31*oxide-.7*prime-.31*exposed
    def stud(cx,cy,r,hex=False):
        # Slotted domes or hex heads on embossed washers
        a=x-cx;b=y-cy;radius=np.hypot(a,b);phi=arctan2(b,a)
        dr=radius*cos((phi+pi/6)%(pi/3)-pi/6) if hex else radius
        ao[:]*=1-.49*bell(radius,1.71*r)
        cut(radius-r*1.21,r*.113,r*.16)
        Z[:]+=r*.17*sat((1.22-radius/r)*7)
        on=sat((r-dr)*1.4)
        Z[:]+=r*.41*sat((1-dr/r)*3.3)
        put((139,130,112),on)
        light(on*(fine*7-36*b/r));line(dr-r*.8,1.1,36)
        mt[:]=mt*(1-on)+.68*on
        if not hex:
            a1=rng.uniform(-1.15,1.15)
            slot=bell(a*sin(a1)+b*cos(a1),max(1.3,r*.12))*sat(r*.77-radius)
            ao[:]*=1-.85*slot;Z[:]-=r*.28*slot
    light(pat)
    if name in ('jade','panel','kick','beam','sash','slat','warning','rim'):
        panel=name in ('jade','panel','kick')
        ds=d if panel else edge
        lip=22 if panel else 11
        roll=sat((lip-ds)*.23)
        Z+=roll*3.1
        ao*=1-.37*bell(ds-lip-4,21)-.21*bell(ds,52)
        if name in ('jade','panel','kick'):
            light(4*rain+7*cloud*.33-16*v**3)
            ao*=1-.31*v**9
            put((115,71,39),.37*sat(rain*.69+.18*chip)*bell(ds-33,28))
            if name=='kick':
                light(6*grain+5*swipe)
                put((125,75,41),sat(.44*chip+bell(h-y,67)-1.14))
            for cx,cy in [(44,44),(w-44,44),(44,h-44),(w-44,h-44),(w*.5,44),(w*.5,h-44)]+([] if name!='jade' else [(44,h*.52),(w-44,h*.52)]):
                runoff=bell(x-cx+2*fleck+2*rain,5.6)*sat(1-(y-cy)/173)*sat((y-cy)/6)
                put((130,70,33),runoff*sat(.37+.34*cluster))
                stud(cx,cy,9)
        if name=='warning':
            mask=sat(((u*6+v*.43)%1-.5)*360)
            put((36,39,39),mask)
            light(mask*(pat+art.mean(2)*.46))
            Z+=mask*.36
        if name=='rim':
            cut(y-36,2.1);cut(h-y-29,2.3)
            light(6*grain+7*swipe+7*sin(pi*v)+12*sin(4*pi*u+.3))
        if name=='slat':
            light(4.7*grain+3.7*rain)
            ao*=1-.4*bell(y,40)
        if name=='beam':
            for a in np.linspace(.1,.9,5):stud(a*w,h*.5,17,True)
            ao*=1-.16*bell(edge,60)
        cut(ds-lip,2.6,2.4)
        line(ds-5,2,28)
        wear(ds-lip-4,.91,.84)
        wear(ds-1,.84,.69)
    elif name in ('steel','iron','yellow','milk','brass','rubber','vent'):
        light(3.8*grain+swipe*4);Z+=grain*.064
        if name!='rubber':
            wear(edge-6,.9,.77)
            if name=='yellow':
                wear(end-10,1.18,.97);wear(y-h*.28,.69,.7)
                ao*=1-.43*bell(end,26)
                light(24*bell(v-.3,.13)-34*bell(v-.76,.18)+3.5*grain)
            if name in ('brass','steel'):light(24*bell(v-.28,.14)-27*bell(v-.72,.15))
        if name=='vent':
            t=(v*6)%1;Z+=4*sat(t*8)-5*sat((t-.82)*6)
            ao*=.29+.71*sat(t*1.61);light(18*bell(t-.78,.05))
    elif name=='well':
        # UV for one 45 degree wedge of the dished door core. The two
        # ends meet underneath the forged ribs, which cast the contact shade.
        k=abs(u-.5)*w
        light(5.4*grain+5*swipe);Z+=.095*grain
        ao*=1-.33*bell(k,78)-.14*bell(k,155)
        ao*=1-.57*bell(h-y,48)-.56*bell(y,92)
        cut(h-y-84,2.2);cut(h-y-76,2.2)
        Z+=sat((y-h+79)*.24)*3.5
        wear(h-y-84,.86,.75)
        for a in (.065,.31,.69,.935):stud(a*w,h-44,10,True)
        cut(y-39,2.2);wear(edge-9,.78,.58)
    elif name=='wire':
        a=((u*14+v*7+.5)%1-.5)*51;b=((u*14-v*7+.5)%1-.5)*51
        dist=minimum(abs(a),abs(b))
        dust=sat((cloud*.42+fleck*.42+fine*.18-1.1)*4)
        alpha=maximum(sat(2.65-dist+.24*fleck),dust)
        put((29,41,41),sat(2.1-dist));light(89*bell(a+.8,1.21)+81*bell(b+.9,1.21))
        Z+=1.21*bell(dist,1.4)
    elif name=='grid':
        a=((u*12+.5)%1-.5)*57;b=((v*8+.5)%1-.5)*65
        alpha=sat(maximum(6-abs(a),7-abs(b)))
        Z+=3*sat(maximum(5-abs(a),6-abs(b))*.46)
        light(36*bell(a+3,1.2)+69*bell(b+4,1.6)+2.4*grain)
        ao*=1-.49*bell(abs(b)-6,2.1);wear(abs(a)-5,.53,.56)
    elif name in ('neon','red','hot'):
        mt*=0;rg=.21+.018*fine+.017*pool;Z*=.16
        if name=='neon':
            put((128,189,178));put((227,255,236),sat(.28+1.15*bell(v-.45,.32)))
            put((249,255,240),.72*bell(v-.29,.115))
            ao*=1-.31*bell(end,28)
        if name=='hot':
            put((199,92,21));put((255,186,71),sat(.31+.74*bell(u-.46,.39)))
            put((255,248,198),sat(bell(u-.49,.36)*1.4*bell(v-.56,.54)))
            light(9*cos(x*.61)+pat*.21);Z+=1.2*cos(x*.61)
            ao*=1-.24*bell(v-.5,.47)*(bell(u-.5,.045)+.6*(bell(v-.29,.048)+bell(v-.71,.043)))
        if name=='red':
            put((72,5,7));put((168,17,12),.88*bell(u-.53,.32))
            t=2*pi*9*v
            Z+=1.86*sin(t)+.48*sin(2*t)+.25*cos(48*u*pi)
            light(10*sin(t)+6*cos(2*t)+7*bell(v-.75,.18)+2.4*cos(48*u*pi)+.3*pat)
            put((250,69,39),.4*bell(u-.53,.2)*bell(v-.51,.27))
            put((255,174,117),.55*bell(u-.33,.032)*sat((.88-v)*4)*sat(v*8))
            light(26*bell(u-.76,.022)+11*bell(v-.09,.031))
            ao*=.48+.52*sat(minimum(v+.13,1-v)*5.3)
            put((122,16,12),sat((.153-v)*11))
    else:
        X=x-w/2;Y=(y-h/2)*w/h
        R=np.hypot(X,Y);r=R*2/w;t=arctan2(Y,X)
        if name=='eye':
            mt*=.05;rg=.125+.013*cloud
            put((12,22,28));light(.25*pat)
            for k in (.9,.84,.77,.7,.42):cut((r-k)*w*.5,2.3)
            put((4,9,15),sat((.65-r)*30))
            put((34,94,108),.91*bell(r-.51,.13)*bell(t-1,1.13))
            put((158,211,221),.78*bell(r-.56,.048)*bell(t+1.82,.76))
            put((212,245,250),.91*bell(X+36,18)*bell(Y+31+.22*X,10))
            put((220,245,255),.81*bell(X+43,5)*bell(Y+14,5))
        else:
            light(17*cos(2*t+2)+11*cos(5*t+1)+4*sin(2.6*R))
            Z+=.071*sin(2.6*R)
            if name=='dial':
                tick=abs((t/pi*40+.5)%1-.5);major=abs((t/pi*8+.5)%1-.5)
                k=sat((.14-tick)*13)*sat((.816-r)*190)*sat((r-.72+.16*sat(1-8*major))*190)
                Z-=k*1.6;ao*=1-.81*k
                for a in np.arange(6)*pi/3:stud(w*(.5+.225*cos(a)),h*(.5+.225*sin(a)),10)
            if name=='cap':
                for a in np.arange(8)*pi/4:stud(w*(.5+.374*cos(a)),h*(.5+.374*sin(a)),15,True)
            for k in dict(dial=(.945,.878,.849,.39,.363),cap=(.94,.88,.60,.566,.42),bolt=(.865,.74,.42))[name]:
                cut((r-k)*w*.5,1.9)
            wear((r-.93)*w*.5,.83,.6)
    # Fine displaced gouges, built at output resolution.
    if name not in ('red','neon','hot','eye','wire','grid'):
        for i in range(int(w*h/6500)):
            cx,cy=rng.integers(w),rng.integers(h)
            a=rng.uniform(-pi,pi) if i%3==0 else rng.normal(0,.33)
            ca,sa=np.float32(cos(a)),np.float32(sin(a))
            r=int(min(165,7+rng.exponential(23)))
            ij=np.s_[max(0,cy-r):cy+r,max(0,cx-r):cx+r]
            U=x[ij]-float(cx);V=y[ij]-float(cy)
            perp=U*sa-V*ca+.29*fleck[ij]+(U/r)**2*float(rng.normal(0,2))
            k=sat(1-((U*ca+V*sa)/r)**2)*sat(.79+.31*fleck[ij])*rng.uniform(.24,1.1)
            Z[ij]-=.55*bell(perp,.88)*k
            rgb[ij]+=((67*bell(perp,.72)-33*bell(perp+1.1,.9))*k)[:,:,None]
            rg[ij]-=.13*k*bell(perp,1.4)
    return Z,ao,rgb,alpha,rg,mt
def bake(Z,ao,rgb,alpha,rg,mt):
    # Finite differences of the dense surface, +Y tangent convention.
    dy,dx=np.gradient(Z)
    inv=1/sqrt(1+dx*dx+dy*dy)
    nrm=np.stack((-dx*inv,dy*inv,inv),2)
    curv=-np.gradient(dx*inv,axis=1)-np.gradient(dy*inv,axis=0)
    # Integrate the visible horizon in eight directions, five distances.
    occlusion=np.zeros_like(Z)
    for a,b in [(0,1),(1,0),(1,1),(-1,1)]:
        for sign in (-1,1):
            slope=np.zeros_like(Z)
            for r in (2,5,11,22,46):
                disp=np.roll(Z,(sign*a*r,sign*b*r),axis=(0,1))-Z
                slope=maximum(slope,disp/(r*math.hypot(a,b)))
            occlusion+=slope/sqrt(1+slope*slope)
    ao*=1-occlusion/8
    rgb+=np.clip(curv,-.9,.85)[:,:,None]*46
    rgb*=np.power(ao,.84)[:,:,None]
    return (np.dstack((rgb,alpha*255)),(nrm+1)*127.5,
            np.stack([ao,sat(rg-.085*curv),sat(mt)],2)*255)
maps=['tmp/Foundry.png','tmp/Normal.jpg','tmp/ORM.jpg']
def jpeg(file,data):
    h,w,_=data.shape
    im=bpy.data.images.new('Bake',w,h,alpha=False,float_buffer=False,is_data=True)
    pix=np.ones((h,w,4),'f');pix[:,:,:3]=data[::-1].astype('f')/255
    im.pixels.foreach_set(pix.ravel())
    sc=bpy.context.scene
    sc.view_settings.view_transform='Raw'
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.quality=95;sc.render.dither_intensity=0
    im.save_render(os.path.abspath(file),scene=sc)
    bpy.data.images.remove(im)
def paint(cast):
    src=sources()
    atlas=[np.zeros((4096,4096,c),np.uint8) for c in (4,3,3)]
    master=np.zeros((4096,4096),'f')
    for name,loc in tiles.items():
        print('High relief and tangent bake',name,flush=True)
        x,y,w,h=loc
        surf=surface(name,loc,src)
        if name in cast:
            heights,shelter=cast[name]
            surf[0][:]+=heights
            surf[1][:]*=1-.68*shelter
        master[y:y+h,x:x+w]=np.pad(surf[0],12,mode='edge')
        for target,data in zip(atlas,bake(*surf)):
            target[y:y+h,x:x+w]=np.pad(np.clip(data+.5,0,255).astype('B'),((12,12),(12,12),(0,0)),mode='edge')
        del surf
    np.save('tmp/Relief.npy',master)
    png(maps[0],atlas[0])
    for p,data in zip(maps[1:],atlas[1:]):jpeg(p,data)
