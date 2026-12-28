"""UV-space painting in Blender. Coordinates used for brush placement are
interpolated from the actual triangles in the rest pose. Colour values in
the paint recipes are in sRGB byte units. No lighting in the runtime file.
"""
import os,math
import bpy,numpy as np
from numpy import exp,sin,cos,sqrt,arctan2,hypot,pi,maximum as mx,minimum as mn

def linear(a):
    a=np.clip(a,0,255)/255.
    return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def srgb(a):
    return np.where(a<.0031308,12.92*a,1.055*mx(0,a)**(1/2.4)-.055)*255
def sat(a):return np.clip(a,0,1)
def ramp(a,b,x):
    t=sat((x-a)/(b-a))
    return t*t*(3.-2.*t)
def gauss(x,w=1):return exp(-np.minimum(50,(x/w)**2))
def inside(d,w=.003):return ramp(w,-w,d)
def rounded(x,y,a,b,r):
    u,v=abs(x)-a+r,abs(y)-b+r
    return hypot(mx(0,u),mx(0,v))+mn(mx(u,v),0)-r
def noise(x,y):
    a=sin(x*32.672+y*19.137)*14917.193
    return (a-np.floor(a))-.5
def value(x,y):
    i=np.floor(x);j=np.floor(y)
    u=ramp(0,1,x-i);v=ramp(0,1,y-j)
    return (1-v)*((1-u)*noise(i,j)+u*noise(i+1,j))+v*((1-u)*noise(i,j+1)+u*noise(i+1,j+1))
def col(a):
    if type(a)==str:
        return np.array(bytes_to_rgb(a),dtype=float)
    return np.asarray(a,dtype=float)
def bytes_to_rgb(s):return list(bytes.fromhex(s))
def gray(a):return np.asarray(a)[...,None]
def mix(a,b,t):return col(a)+(col(b)-col(a))*gray(sat(t))
def tint(a,v):return col(a)+gray(v)
def sample(x,y):
    h,w,_=concept.shape
    i=np.clip(x.astype(int),0,w-2);j=np.clip(y.astype(int),0,h-2)
    return mix(mix(concept[j,i],concept[j,i+1],x-i),mix(concept[j+1,i],concept[j+1,i+1],x-i),y-j)
def paint(k,p,normal,at):
    x,y,z=p.T
    nx,ny,nz=normal.T
    nxm=nx*np.sign(x)
    a=abs(x);h,i=at.T
    grain=noise(x*1980+y*1101,z*989+y*1771)
    sun=.81*nz-.49*ny-.3*nx
    if k in ('head','ear','arm','coat','tuft'):
        t=ramp(-.93,.63,nz*.86-ny*.24-nx*.18)
        c=mix('958da7','fff9ef',t)
        c=mix(c,'ffe2ce',.32*gauss(sun-.19,.51))
        c=tint(c,12*gauss(nz-.82,.33))
        base=c
        if k in ('ear','head','tuft'):

            zz=z-1.27
            # soft cylindrical catchlight around the back, cool bounce by the collar
            d=(z-1.014)/.527
            ang=arctan2(x,.243-y)
            fur=value(ang*118+1.6*sin(ang*9+z*21),z*47)
            iso=.84*(z-1.262)/.258-.17*nx-.14*ny+.16*sun
            c=mix('8c859e','fef6ed',ramp(-1.16,.58,iso))
            c=mix(c,'fffef8',.6*gauss(iso-.59,.36))
            c=mix(c,'fff2db',.23*gauss(zz+.041,.095))
            c=tint(c,22*gauss(nz+.72,.166)+5*sin(ang*6+6*zz)*gauss(zz,.17)+10*fur)
            # Soft roots on either side of the head
            c=tint(c,-37*gauss(hypot(hypot(a-.266,y-.275),z-1.478),.107))
            c=tint(c,-41*gauss(hypot(hypot(x-.021,y-.082),z-1.49),.102))
            c=tint(c,1.8*grain+3*value(ang*55+zz*7,z*28))
            # Portrait brush projected from the image-tool concept on the sculpted face
            u=351+x/.00219;v=315-(z-1.014)/.00217
            mask=ramp(.30,.21,a)*ramp(.194,.072,y)*ramp(1.476,1.405,z)*ramp(1.019,1.067,z+.027-.056*(a/.24)**2)
            mask*=ramp(314,295,v+.00096*(u-351)**2)
            mask*=ramp(96,131,v)
            face=sample(u,v)
            c=mix(c,face,mask)
            # Brush out crescent tufts towards the cheek and the nape.
            strokes=np.zeros_like(y)
            for j in range(3):
                zone=(a-(.206+.021*j))/.066
                wave=z-(1.293-j*.043+.009*cos(ang*4)+.021*zone-.024*zone**2)
                strokes+=gauss(zone,.88)*(12*gauss(wave,.013)-16*gauss(wave+.014,.009))
            c=tint(c,strokes*ramp(.26,.384,y))
            c=tint(c,3*value(ang*39+z*8,z*9)*ramp(.33,.494,y))
            furbase=c
            # cheek tufts curve into the side plane
            for j in range(3):
                xx=a-(.255+.014*j); dz=zz+.132-.04*j+.02*cos((xx+.03)*37)
                q=gauss(xx,.04)*ramp(.19,.05,y)*ramp(.15,.246,a)
                c=tint(c,(-13*gauss(dz+.009,.007)+10*gauss(dz,.009))*q)
        if k=='tuft':
            brush=sin(118*z+1.6*sin(23*x)+1.1*sin(16*x+7*y)+55*y)
            crown=mix('d2bfb3','fffdf7',.7+.29*nz+.15*brush)
            crown=tint(crown,brush*8+9*value(79*z+31*y,x*18))
            u=345+x/.00232
            v=31+(1.597-z)/.00191
            crest=sample(u,v)
            amt=ramp(278,304,u)*ramp(421,390,u)*ramp(116,93,v)*ramp(33,54,v)*ramp(.123,.054,y)
            crown=mix(crown,crest,amt*.91)
            c=mix(furbase,tint(crown,-30*gauss(h-.81,.31)),ramp(.06,1.28,h))
        if k=='ear':
            rim=tint(base,-9*gauss(h-1.7,1.15)+7*gauss(h-5,.62))
            rear=mix('9686a2','fffdf4',ramp(1.393,1.554,z-.12*nxm*.14))
            rear=tint(rear,3*grain+10*value(x*51+y*160,z*49)+9*gauss(h-2.2,.9))
            rim=mix(rim,rear,ramp(.17,.266,y))
            c=mix(furbase,rim,ramp(.1,2.37,h))
            pink=mix('bb565c','ffb9a2',ramp(1.54,1.435,z))
            pink=tint(pink,-29*gauss(h-6.25,.54)+14*gauss(h-7,.72)+5*grain)
            c=mix(c,pink,ramp(5.67,6.07,h))
            c=tint(c,-11*gauss(h-5.9,.16)+9*gauss(h-5.45,.19))
        if k=='arm':
            c=tint(c,-15*gauss(h-7,.63)+7*gauss(h-8,.63))
            c=mix(dungarees(base,x,y,z,nx,ny,nz,grain),c,ramp(0,1.05,h))
            pad=ramp(7.3,10.75,h)
            c=mix(c,mix('b96e70','ffd3c5',.45+.48*sun),pad*.94)
            # three plush digits, shadows deepen between knuckles
            q=.768*(z-.835)-.64*(y+.2)
            q+=.013*sin((a-.102)*27)-.002
            for j in [.015,.06]:
                dp=q-j
                wt=ramp(.271,.189,a)*ramp(8.8,10.2,h)
                c=tint(c,wt*(-52*gauss(dp,.0048)-29*gauss(dp,.013)+17*gauss(dp+.012,.009)))
            c=tint(c,6*value(i*12,h*2.5)+3*grain)
            c=tint(c,gauss(h-8,.6)*gauss(i-4.1,.83)*-18)
        if k=='coat':c=dungarees(c,x,y,z,nx,ny,nz,grain)
    elif k=='wall': c=wall(x,y,z,nx,ny,nz,grain)
    elif k=='sole':c=tint('212336',grain*5-9*gauss(x,.27))
    elif k=='deck':c=deck(x,y,z,nx,ny,nz,grain)
    elif k=='match':c=matchwood(x,y,z,nx,ny,nz,h,i,grain)
    else:
        c=mix('100f22','48445a',ramp(-.66,.85,sun))
        c=tint(c,85*gauss(sun-.89,.11)+21*gauss(sun-.58,.22)+16*gauss(nz+.85,.18))
        if k=='cap':
            r=hypot(a,(z-.85)/.768)
            c=mix(c,tint('e49723',360*(z-.84)+27*gauss(r-.02,.003)),inside(r-.024))
    return np.clip(c,0,255)
def dungarees(c,x,y,z,nx,ny,nz,g):
    a=abs(x)
    front=(y<.24)
    # Raised bib, straps and indigo seams. Coordinate follows the cloth round the body.
    u=arctan2(a,abs(.244-y))*.253
    strap=abs(u-(.143+.14*(z-.89)))-.034
    bib=z-(.922-.019*(u/.17)**2)
    side=z-(.791+.017*sin(u*12+2))
    d=mn(side,mx(bib,u-.178))
    c=tint(c,-46*gauss(z-1.007,.052)-65*gauss(d,.014)-36*gauss(strap,.009))
    fold=sin(u*42-38*z+sin(u*16+z*14))*gauss(u-.226,.074)
    light=.59-.17*nx-.17*ny+.54*nz+.3*(z-.79)+.09*fold
    blue=mix('122553','559ffc',light)
    blue=tint(blue,5*g+4*sin(x*670+z*673)+8*value(u*107,z*220))
    blue=tint(blue,gauss(u-.27,.084)*(17*gauss(z+.19*u-.842,.008)-19*gauss(z+.19*u-.853,.007)))
    blue=tint(blue,-34*gauss(z-.705,.047)-28*gauss(z-.991,.046)-20*gauss(u-.225,.023))
    blue=tint(blue,-43*gauss(u-.21,.004)+36*gauss(u-.217,.004))
    # Narrow tape and stitched top edge
    bc=tint(blue,17-39*gauss(strap,.006)+26*gauss(strap+.009,.006))
    bc=mix(bc,'e0d3a6',gauss(strap+.011,.003)*ramp(-.36,.45,cos(y*268)))
    c=mix(c,bc,inside(strap,.003))
    blue=tint(blue,46*gauss(d+.006,.006)-37*gauss(d+.026,.006)-35*gauss(d,.003))
    blue=mix(blue,'f5e4be',gauss(d+.016,.003)*ramp(-.68,.05,cos(u*271)))
    q=rounded(u,z-.792,.085,.062,.025)
    blue=tint(blue,front*(-29*gauss(q+.005,.004)+33*gauss(q-.002,.005)))
    c=mix(c,blue,inside(d))
    for xx,zz,scale in [(.145,.866,.023),(.222,.764,.014)]:
        r=hypot(u-xx,z-zz)
        c=tint(c,-77*gauss(hypot(u-xx,z-zz+.006),scale*1.3))
        gold=mix('aa4716','ffda53',sat(.61+(z-zz)/scale))
        gold=tint(gold,48*gauss(r-.74*scale,.003)+110*gauss(hypot(u-xx+.005,z-zz-.007),.006)-57*gauss(r-scale,.004))
        c=mix(c,gold,inside(r-scale))
    return c
def wall(x,y,z,nx,ny,nz,g):
    a=abs(x); sy=abs(y+.05)
    top=z-.52
    # Mirror rolled edge of plated bumper against the graphite chassis
    low=mix('222339','525161',ramp(.245,.323,z))
    low=tint(low,32*gauss(z-.315,.012)-18*gauss(z-.344,.012))
    t=ramp(.239,.323,z)
    steel=mix('5a607a','f6f1dd',t)
    steel=tint(steel,(-38*gauss(z-.287,.024)+86*gauss(z-.255,.011)
               +51*gauss(z-.321,.007)-59*gauss(z-.344,.011)
               +62*gauss(a+.6*(z-.302)-.418,.024)-27*gauss(a-.469,.019)+5*g))
    steel=tint(steel,-55*gauss(z-.282,.026)+9*sin(11*(x+y)+nz)+55*gauss(ny,.12))
    screw=hypot(a-.395,z-.291)
    screwface=mix('444157','faf6e2',ramp(.265,.311,z))
    screwface=tint(screwface,115*gauss(screw-.018,.003)+69*gauss(z-.30,.005))
    steel=tint(steel,-99*gauss(screw,.026))
    steel=mix(steel,screwface,inside(screw-.018))
    steel=tint(steel,46*gauss(screw-.025,.004)-52*gauss(screw-.021,.004))
    low=mix(low,steel,ramp(.697,.73,abs(y)))
    low=tint(low,-63*gauss(z-.354,.009)+g*5)
    # Golden board, folded edge shading, continuous across all four corners.
    gold=mix('da7713','ffca30',ramp(.375,.607,z))
    gold=tint(gold,53*gauss(z-.65,.011)+22*gauss(z-.637,.024)-42*gauss(z-.37,.014)+32*gauss(z-.398,.006))
    gold=tint(gold,gauss(abs(nx)-.65,.24)*36+16*gauss(a-.447,.019)+g*5)
    # Recessed striker with patterned aggregate and a rolled paper surround
    sd=rounded(y+.05,top,.603,.114,.024)
    q=(y+.05)/.034;r=top/.028
    dots=mn(hypot((q+.5)%1-.5,(r+.5)%1-.5),hypot(q%1-.5,r%1-.5))
    speed=value(y*61,z*70)
    cocoa=mix('582b22','995036',.54+.23*sin(y*5+z*7)+.31*speed)
    cocoa=tint(cocoa,-27*inside(dots-.26,.085)+g*17+17*gauss(dots-.307,.05)*sin(r*2*pi))
    cocoa=tint(cocoa,-28*gauss(sd,.021)+16*gauss(sd+.009,.0026))
    side=mix(gold,cocoa,inside(sd))
    side=tint(side,-97*gauss(sd,.0042)+47*gauss(sd-.007,.004)-25*gauss(sd-.017,.005)+19*gauss(sd-.024,.005))
    # Letterpress insignia with four toes, rolled highlights on the foil
    border=rounded(x,top,.45,.116,.03)
    dark=mix('96230e','fa571c',sat(.61+top*2.8))
    dark=tint(dark,7*g+8*sin(x*10)+7*cos(x*33+z*20)-38*gauss(border,.019)+34*gauss(border+.012,.005))
    face=mix(gold,dark,inside(border))
    face=tint(face,65*gauss(border-.009,.004)-82*gauss(border,.005))
    face=mix(face,'ffcd64',gauss(border+.011,.003)*.94)
    # Embossed winged paw mark
    rim=hypot(x,top)
    face=tint(face,-66*gauss(rim-.099,.01)*ramp(.25,.114,a))
    pad=mn(hypot(x,(top+.015)*1.01)-.034,hypot(a-.023,(top+.03)*1.06)-.026)
    pad=mn(pad,mn(hypot(a-.019,(top-.041)*.82)-.014,hypot(a-.052,(top-.022)*.87)-.013))
    wing=rounded(a-.18,top-.037,.085,.011,.008)
    wing=mn(wing,rounded(a-.166,top-.005,.068,.01,.007))
    wing=mn(wing,rounded(a-.151,top+.026,.052,.009,.007))
    symbol=mn(mn(pad,abs(rim-.095)-.006),mx(wing,.11-rim))
    foil=mix('ffac33','fff5b3',ramp(-.083,.041,top))
    foil=tint(foil,18*gauss(symbol+.004,.003))
    face=tint(face,-74*gauss(symbol-.002,.006))
    face=mix(face,foil,inside(symbol,.002))
    # front headlights and ruby rear lamps
    u=a-.349;v=top
    rad=hypot(u,v);back=y>0
    rr=rad/np.where(back,.066,.078)
    face=tint(face,-91*gauss(rr-.96,.19))
    lamps=mix('7b350d','fff2a4',sat(.55+v*9))
    lamps=tint(lamps,74*gauss(rr-.91,.05)-104*gauss(rr-.79,.045)+54*gauss(rr-.72,.032))
    face=mix(face,lamps,inside(rr-1,.032))
    lens=mix('ff9715','fffad4',gauss(rr,.49))
    lens=mix(lens,mix('bd1024','ff6531',gauss(rr,.63)),back)
    lens=tint(lens,62*gauss(rr-.622,.056)+15*sin(220*v)+13*sin(240*u)+132*gauss(hypot(u+.012,v-.018),.014)+98*gauss(rr,.35))
    face=mix(face,lens,inside(rr-.69,.022))
    face=tint(face,(1-back*.6)*gauss(rr,.91)*40)
    panel=mix(side,face,abs(ny)>.55)
    return mix(low,panel,ramp(.361,.366,z))
def deck(x,y,z,nx,ny,nz,g):
    a=abs(x)
    c=tint('ffcd32',g*6+21*gauss(a-.428,.022)+10*gauss(y+.682,.025))
    # Sunburst paper label
    paper=rounded(x,y+.42,.365,.237,.029)
    c=tint(c,-72*gauss(paper,.01))
    card=tint('fff1c9',g*6+9*value(110*x,55*y)-31*gauss(paper,.012)+17*gauss(paper+.009,.005))
    card=mix(card,'d39749',gauss(paper+.019,.003)*.94)
    r=hypot(x,y+.423)
    sun=mix('d3281a','ff5737',ramp(-.237,-.564,y))
    sun=tint(sun,g*5+11*gauss(r-.14,.007))
    card=mix(card,sun,inside(r-.167))
    c=mix(c,card,inside(paper))
    c=tint(c,-62*gauss(hypot(x,y+.385),.071)-29*gauss(hypot(a,y+.33),.153))
    cut=rounded(x,y-.197,.34,.305,.139)
    c=tint(c,-39*gauss(cut,.022)+32*gauss(cut-.015,.009))
    c=mix(mix('13122b','60404a',sat(.3+nz*.5)),c,ramp(.65,.679,z))
    c=tint(c,-57*gauss(hypot(a-.13*np.round(mn(a,.26)/.13),y-.553),.052))
    return c
def matchwood(x,y,z,nx,ny,nz,h,i,g):
    # grain, toasted edge, dipped sulphur
    light=nx*-.45+ny*.66+nz*.62
    wood=mix('965036','ffdb89',.67+.36*light)
    wood=tint(wood,22*value(i*6+sin(h*3),h*4)+13*sin(i*14+value(i*6,h*2)*1.5)+5*g)
    wood=tint(wood,35*gauss((i%2)-1,.114)-63*gauss(h,.167)-71*gauss(h-1.19,.21))
    p=h-1.36-.12*sin(i*6*pi/4)-.09*cos(i*16)-.06*g
    red=mix('8a1016','ff3820',sat(.51+.61*light+.19*(h-3.3)))
    red=tint(red,54*gauss(light-.85,.18)+77*gauss(hypot((light-.95)*1.4,(h-4.39)*.29),.139))
    red=tint(red,20*gauss(ny+.87,.16)+23*g+19*value(i*9,h*26)+32*gauss(h-5.5,.46)-32*gauss(p,.41))
    red=tint(red,111*gauss(h-4.14,.44)*gauss(light-.71,.14)-24*gauss(h-2.58,.62)-19*gauss(ny,.22))
    red=tint(red,18*gauss(h-5.05,.39)-37*gauss(p-.05,.13))
    return mix(wood,red,ramp(-.08,.08,p))

def bake(ob,g):
    global concept
    image=bpy.data.images.load(os.path.abspath('concept.png'))
    data=np.empty((image.size[1],image.size[0],4),dtype='f')
    image.pixels.foreach_get(data.ravel())
    concept=255*data[::-1,:,:3]
    normals=np.asarray([v.normal[:] for v in ob.data.vertices],float)
    verts=np.array(g.V);fs=np.array(g.F);attr=np.array(g.A)
    size=1024
    atlas=np.zeros((size,size,3),float)
    owner=np.full((size,size),-1,int)
    weights=np.zeros_like(atlas)
    overlap=0
    for j,uv in enumerate(np.asarray(g.UV)):
        x0,y0=np.floor(np.min(uv,axis=0)).astype(int)
        x1,y1=np.ceil(np.max(uv,axis=0)).astype(int)
        y,x=np.mgrid[y0:y1,x0:x1]
        a,b,c=uv
        w=np.stack((x+.5-a[0],y+.5-a[1]),-1)@np.linalg.inv(np.stack((b-a,c-a)))
        w=np.concatenate((1-w.sum(-1,keepdims=True),w),-1)
        keep=w.min(-1)>=-1e-8
        ov=owner[y,x]>=0
        overlap+=np.count_nonzero(ov & (w.min(-1)>1e-6))
        weights[y[keep],x[keep]]=w[keep]
        owner[y[keep],x[keep]]=j
    print('UV area',round(100*np.mean(owner>=0),2),'% overlap',overlap)
    keys=np.array(g.T)
    for k in sorted(set(g.T)):
        y,x=np.where((keys[owner]==k)&(owner>=0))
        j=owner[y,x]
        w=weights[y,x]
        def interp(t):return np.einsum('ij,ijk->ik',w,t)
        n=interp(normals[fs[j]])
        n/=np.maximum(1e-8,np.linalg.norm(n,axis=1,keepdims=True))
        atlas[y,x]=paint(k,interp(verts[fs[j]]),n,interp(attr[j]))
    mask=(owner>=0)
    for _ in range(12):
        fill=np.zeros_like(atlas)
        hits=np.zeros_like(owner)
        for shift in [(0,1),(0,-1),(1,0),(-1,0)]:
            fill+=np.roll(atlas,shift,(0,1))
            hits+=np.roll(mask,shift,(0,1))
        ok=(hits>0)&~mask
        atlas[ok]=fill[ok]/hits[ok,None]
        mask|=ok
    im=bpy.data.images.new('Gomu enamel',size,size,float_buffer=True)
    rgba=np.ones((size,size,4),dtype='f');rgba[:,:,:3]=linear(atlas)
    im.pixels.foreach_set(rgba.ravel());im.update()
    settings=bpy.context.scene.render.image_settings
    bpy.context.scene.view_settings.view_transform='Standard'
    settings.file_format='JPEG';settings.color_mode='RGB';settings.quality=98
    im.save_render(os.path.abspath('atlas.jpg'),scene=bpy.context.scene)
    settings.file_format='PNG';settings.color_mode='RGBA'
    mat=bpy.data.materials.get('solid') or bpy.data.materials.new('solid')
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    tex=nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(os.path.abspath('atlas.jpg'))
    nodes.active=tex
    mat.node_tree.links.new(tex.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])
    ob.data.materials.append(mat)
