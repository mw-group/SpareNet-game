"""Per-chart projective painting, procedural brushwork and indirect shading."""
import os,bpy,numpy as np
import sculpt as m
from math import pi,tau,cos,sin,ceil
from __main__ import path,S,args
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def pack(U):
    def fit(scale):
        spaces=[(0,0,1024,1024)];boxes={}
        for key,(w,h) in sorted(m.charts.items(),key=lambda e:-(max(e[1])+.23*min(e[1]))):
            w=ceil(w*scale)+10;h=ceil(h*scale)+10
            best=1e10
            for x,y,W,H in spaces:
                for a,b,rot in [(w,h,False),(h,w,True)]:
                    if W>=a and H>=b:
                        cost=min(W-a,H-b)+.00002*(W*H-a*b)
                        if cost<best:best=cost;rect=x,y,a,b,rot
            if best==1e10:return None
            x,y,a,b,rot=rect;boxes[key]=(x+5,y+5,a-10,b-10,rot)
            ns=[]
            for l,t,W,H in spaces:
                r=l+W;d=t+H
                if l>=x+a or r<=x or t>=y+b or d<=y:ns.append((l,t,W,H));continue
                if l<x:ns.append((l,t,x-l,H))
                if r>x+a:ns.append((x+a,t,r-x-a,H))
                if t<y:ns.append((l,t,W,y-t))
                if d>y+b:ns.append((l,y+b,W,d-y-b))
            spaces=[(l,t,W,H) for l,t,W,H in set(ns) if not any(L<=l and T<=t and L+A>=l+W and T+B>=t+H and A*B>W*H for L,T,A,B in ns)]
        return boxes
    for tick in range(203,120,-1):
        rects=fit(tick/200)
        if rects:break
    print('atlas scale',tick/200,flush=True)
    A=U.copy()
    for i,k in enumerate(m.T):
        x,y,w,h,r=rects[k]
        if r:A[i]=np.stack([1-U[i,:,1],U[i,:,0]],1)
        A[i]=A[i]*[w,h]+[x,y]
    return A
def ambient(P,F,N):
    # cosine-weighted distribution, short visibility rays for closure under folds
    tree=BVHTree.FromPolygons(P,F,all_triangles=True)
    ao=[]
    dirs=[Vector((cos(i*2.39996)*(1-z*z)**.5,sin(i*2.39996)*(1-z*z)**.5,z)) for i,z in enumerate(np.linspace(-.994,.994,128))]
    for x,n in zip(P,N):
        p=Vector(x)+Vector(n)*.68;occ=0
        for d in dirs:
            w=Vector(n).dot(d)
            if w>0:
                r=tree.ray_cast(p,d,110)[3]
                if r is not None:occ+=w*48/(r+48)*(1-r/130)
        ao.append(occ/32)
    return np.array(ao)
def sat(t):return np.maximum(0,np.minimum(1,t))
def fade(t,a,b):
    v=sat((t-a)/(b-a));return v*v*(3-2*v)
def blend(a,b,t):return np.asarray(a)+(np.asarray(b)-a)*np.asarray(t)[...,None]
def mul(a,v):return a*np.asarray(v)[...,None]
def G(v,w):return np.exp(-(v/w)**2)
def interp(x,*pairs):
    return np.interp(x,*np.array(pairs).T)
def ref(x,y):
    x,y=np.broadcast_arrays(x-.5,y-.5)
    i=x.astype(int);j=y.astype(int);f=x-i;g=y-j
    return blend(blend(I[j,i],I[j,i+1],f),blend(I[j+1,i],I[j+1,i+1],f),g)
def shift(c):
    a=c.copy();a[...,0]=a[...,0]*.84;a[...,1]=a[...,1]*1.05+3;a[...,2]=a[...,2]*1.20+5
    return a
def pink(c):
    a=c.copy();a[...,2]=np.minimum(248,a[...,2]+.298*a[...,0]);a[...,1]=a[...,1]+.068*a[...,0]
    return a
def tone(base,dark,light,t):
    return blend(blend(dark,base,fade(t,-1,0)),light,fade(t,0,1))
def shade(tag,p,n,uv,ao):
    x,d,y=p.T;u,v=uv.T;h,k,z=n.T
    X=abs(x);sn=np.sign(x);sh=h*sn
    lamp=-.25*h-.41*k-.79*z

    occl=.47
    c=np.zeros((len(x),3))
    # warm/cool ramps, bounced light on undersides
    skin=tone([236,144,86],[164,71,45],[255,189,123],lamp*.87-.09)
    violet=tone([124,69,169],[61,29,93],[176,111,212],lamp*.9)
    hair=tone([91,38,26],[47,18,17],[159,69,34],lamp)
    apron=tone([190,34,107],[109,20,68],[242,69,143],lamp)
    shirt=tone([239,111,157],[173,48,104],[255,159,191],lamp)
    if tag in ('visage','nape','underchin'):
        edge=interp(y,(96,66),(160,73),(190,76),(207,82),(226,80),(241,73),(255,62),(268,49),(279,24))
        proj=ref(296+sn*np.minimum(X,edge-3),np.minimum(y,275))
        warm=skin*np.array([.99,.85,.85])
        c=blend(warm,proj,fade(X,edge+3,edge-5)*fade(-d,38,72)*fade(y,280,269))
        # violet reflected backlight in the nape. Wavy locks curl toward the ears
        line=interp(d,(-82,99),(-70,142),(-56,203),(-48,212),(-37,196),(-13,188),(0,198),(15,228),(29,245),(45,260),(90,268))
        line+=3*np.sin(x*.24+d*.08)
        line=np.where(d>-4,interp(d,(-4,224),(1,234),(8,250),(30,264),(42,268))+4*np.sin(x*.23-.08*d),line)
        theta=np.arctan2(x,d)
        t=theta*14+1.65*np.sin(.075*y+theta*1.2)
        lock=mul(hair,.79+.21*np.cos(t)+.07*np.sin(2*t)+.14*G(y-222,16)+.035*np.sin(6*t))
        c=blend(c,lock,fade(y,line+1,line-2))
        if tag=='underchin':
            c=mul(warm,.88)
            c=blend(c,hair*.7,fade(d,17,43))
        occl=.26
    elif tag.startswith('ear'):
        if 'back' in tag:
            c=mul(skin*[1,.77,.7],.83+.21*v-.12*G(v,.22))
            c=blend(c,hair*.8,fade(d,-17,0)*fade(v,.53,.24))
            c=blend(c,hair*.82,fade(y,206,182)*fade(v,.64,.12))
        else:
            a=np.arctan2(2*u-1,1-2*v)
            r=np.hypot(2*u-1,2*v-1)
            f=r*np.cos(a-3.15);g=r*np.sin(a-3.15)
            c=ref(393+f*12-g*2,204+g*20)
            c=blend(c,skin*[1,.77,.70],fade(r,.80,.98)*.75)
            c=mul(c,1+.10*G(r-.82,.13)-.10*G(r-.48,.14))
    elif tag=='lock':
        a=2*pi*(u-.5)
        t=3.1*a+v*1.6+np.sin(a*6)*.45
        c=mul(hair,1+.21*np.sin(4*t)+.10*np.sin(9*t)+.048*np.sin(t*18))
        c=mul(c,.69+.51*G(v-.61-.08*np.sin(t*3),.31))
        # apply the swept brush strokes over the forelock
        left=ref(np.clip(296+x,213,318),np.clip(y,72,129))
        c=blend(c,left,fade(-d,79,107)*fade(x,37,12)*fade(x,-99,-70)*fade(left[:,0]-left[:,2],12,39)*fade(v,0,.23))
    elif tag in ('wrap','top','crown'):
        a=np.arctan2(x,d)
        if tag=='wrap':
            w=sat((v-.05)/.95)
            fold=interp(w,(0,187),(.15,172),(.45,145),(.72,107),(1,69))
            Xr=101*np.sin(np.minimum(abs(a),1.47))*(1-.40*w**2)
            yr=fold-(Xr/104)**2*45*(1-w)
            cap=shift(ref(1247+sn*Xr,yr))
            cap=blend(cap,violet,fade(yr,170,183)*fade(Xr,34,11))
            cap=blend(cap,violet,fade(np.abs(a),1.07,1.83))
            c=mul(cap,.83+.17*fade(v,0,.22)+.07*np.sin(a*3+9*v)+.045*np.cos(18*v-.9*np.cos(a*2)))
            c=blend(c,[164,103,209],.96*fade(v,.67,1))
            c=mul(c,1-.19*G(v-.064,.038)+.11*G(v-.129,.047))
        else:
            c=blend([164,103,209],[185,120,221],fade(np.hypot(x,d),58,6))
            a=np.arctan2(x,d)
            c=mul(c,1+.033*np.sin(a*5+.013*d)*fade(np.hypot(x,d),50,22))
    elif tag.startswith('daisy'):
        if tag=='daisybase':
            c=blend(mul(violet,1-.32*fade(v,.03,.82)),[244,199,161],fade(v,.76,.96))
        else:
            a=np.arctan2(u-.5,.5-v);r=np.hypot(u-.5,v-.5)*2
            q=(np.cos(8*a-pi/3)+1)/2
            white=tone([255,234,201],[207,132,104],[255,255,245],np.clip(.9*q-.3+.45*lamp-.65*G(r-.36,.15),-1,1))
            white=mul(white,1-.15*G(q,.065)+.035*np.sin(a*32)-.15*fade(r,.84,1))
            core=tone([255,183,15],[172,62,10],[255,245,123],.66-.68*np.sin(a)*r-.98*(v-.5)-1.5*(r/.395)**2)
            c=blend(white,core,fade(r,.39,.34))
    elif tag=='knot':
        c=shift(ref(1249-x*.69,190+(y-191)*.57))
    elif tag.startswith('tie'):
        if 'end' in tag:c=violet
        else:
            line=interp(v,(0,191),(.25,205),(.5,226),(.75,250),(1,273))
            center=interp(line,(191,1267),(206,1274),(226,1282),(250,1291),(273,1301))
            a=u*2*pi-2.28
            c=shift(ref(center+np.cos(a)*np.minimum((274-line)*.5,15),line))
            c=mul(blend(c,violet,.30),.91+.14*np.sin(2*a)+.085*lamp-.12*G(a-1.6,.21)+.09*G(a-1.15,.32))
    elif tag=='collar':
        front=fade(-d,17,35)
        collar=mul(shirt,.96+.08*lamp-.19*G(v-.48,.046)+.20*G(v-.57,.049)-.08*G(v-.93,.07))
        c=blend(mul(skin,.74+.17*fade(y,280,301)),collar,fade(v,.40,.45))
        placket=X-interp(y,(281,16),(295,12),(315,11),(340,4),(353,0))
        c=blend(c,skin*[1,.92,.87],front*fade(placket,2,-1))
        c=mul(c,1+front*(.12*G(placket-4,2)-.19*G(placket,2)))
        c=blend(c,[144,14,65],fade(d,7,30)*fade(y,300,306))
    elif tag in ('yoke','tunic'):
        front=ref(300+sn*np.minimum(X/.934,interp(y,(300,37),(312,49),(325,69),(331,98),(394,80),(422,73),(435,74),(458,80),(474,72),(478,69),(483,74),(490,77),(573,80))),np.clip(y,303,514))
        back=ref(1237-x*.91,np.clip(y,308,604))
        f=fade(-d,15,46)
        b=fade(d,22,50)
        front=blend(front,pink(front),fade(front[:,0]-front[:,1],114,160))
        back=blend(back,pink(back),fade(back[:,0]-back[:,1],112,153))
        c=mul(shirt,1-.11*G(y-457-7*np.cos(x*.13)-.36*d,6)+.054*G(y-449-8*np.cos(x*.13)-.36*d,7))
        c=blend(c,front,f*fade(y,505,489))
        c=blend(c,back,b)
        waist=fade(y,474,481)*fade(y,519,511)
        c=blend(c,mul(apron,.87+.24*G(y-487,7)),waist*fade(abs(d),69,33))
        # extend the piping as it rounds the side
        c=mul(c,1-.16*G(y-516,3)*fade(abs(d),60,35))
        yoke=G(y-486,15)*fade(-d,52,70)*fade(X,52,68)
        c=blend(c,apron,yoke*.65)
        c=mul(c,1-.10*G(y-477-2*np.sin(.1*x),4)*fade(abs(d),64,20))
        if tag=='yoke':
            c=blend(shirt,c,fade(y,301,318))
            placket=X-interp(y,(295,12),(315,11),(340,4),(353,0))
            c=blend(c,skin*[1,.95,.9],f*fade(placket,2,-1)*fade(y,335,321))
            c=mul(c,1+f*(.13*G(placket-4,2)-.19*G(placket,2))*fade(y,341,324))
            c=blend(c,[144,14,65],fade(d,12,24)*fade(y,314,306))
            # apron ties turn over the shoulder towards the back of the collar
            strip=np.hypot(x*.92,d*.84)-43
            band=mul(apron,1-.18*G(abs(strip)-6,2)+.10*G(strip+1,3))
            c=blend(c,band,fade(abs(strip),9,6)*fade(y,331,317)*fade(d,-43,-31))
            c=blend(c,shirt,fade(X,61,77))
        if tag=='tunic':
            c=mul(c,1-.14*G(y-565,8)*fade(d,71,40)+.09*G(y-553,4))
            plum=mul([108,23,69],1+.19*lamp-.22*G(x,15)*fade(y,578,620))
            c=blend(c,plum,fade(y,565,573))
            c=blend(c,pink(back),fade(d,37,62)*fade(y,545,573)*fade(y,620,598)*fade(X,67,36))
            c=mul(c,1-.15*G(y-578,9)*fade(X,45,84))
            c=mul(c,1-.09*G(x,2)*fade(d,34,56)*fade(y,602,626))
            c=mul(c,1-.19*G(d+1,2)*fade(y,555,581))
            c=blend(c,shirt,fade(X,60,77)*fade(y,436,408))
            c=mul(c,1-.17*G(y-400,36)*fade(X,62,80))
    elif tag.startswith('panel'):
        # bind-off stripe and pockets follow each independently moving panel
        px=u*105;py=v*176
        c=mul(apron,1-.10*G(px-86,9)+.058*G(px-72,10)+.14*G(py-12,12)-.08*G(py-158,27))
        edge=np.minimum(101-px,174-py)
        c=blend(c,[255,202,135],fade(abs(edge-7),3,1.5))
        c=mul(c,1-.18*G(edge-11,2)-.31*G(edge,3)-.21*G(px,4)+.13*G(px-5,2)+.12*G(edge-14,2))
        xc=(px-44)/43;yc=(py-63)/50
        rad=np.hypot(np.maximum(abs(xc)-.606,0),np.maximum(abs(yc)-.636,0))-.19
        pic=pink(ref(300+xc*88,562+yc*57))
        c=mul(c,1-.31*G(rad-.005,.06))
        c=blend(c,pic,fade(rad,.018,-.032))
        # repaint the centres with the contrasting embroidered bakery emblems
        stamp=fade(rad,-.061,-.126)*fade(yc,-.56,-.46)
        u1=px-44;v1=py-65
        sx=300+u1*1.18;sy=561+v1*1.18
        if tag.endswith('R'):
            motif=pink(ref(np.clip(sx,264,334),np.clip(sy,529,595)))
            motif=blend(motif,ref(np.clip(sx,264,334),np.clip(sy,529,595)),fade(motif[:,1],88,154))
        else:
            sx=344+u1*.89-v1*.25
            sy=568+v1*.89+u1*.25
            motif=pink(ref(np.clip(sx,331,364),np.clip(sy,535,595)))
            motif=blend(motif,ref(np.clip(sx,331,364),np.clip(sy,535,595)),fade(motif[:,1],77,139))
            motif=blend(motif,[190,36,99],fade(sx,334,330))
        c=blend(c,motif,stamp)
        if tag.endswith('L'):
            # accidental flour dust
            noise=np.random.default_rng(245).standard_normal(len(px))+.48*np.sin(px*.29+py*.48+np.sin(px*.81+np.cos(py*.67))*2)
            t=G(px-35-.55*(py-140),26)*G(py-136,17)+.6*G(px-58,9)*G(py-121,11)
            c=blend(c,[255,217,195],t*sat(.17+.53*noise))
            for l,b,s in [(15,147,2),(40,149,1.8),(47,124,2.9),(31,148,1.7),(51,107,1.5),(58,129,2),(47,153,1),(20,130,2)]:
                c=blend(c,[255,232,225],G(px-l,s)*G(py-b,s)*.58)
    elif tag.startswith(('lining','hem')):
        c=mul(apron,.77+.13*lamp+.08*G(u-.05,.04))
    elif tag.startswith('leg'):
        a=(u-.5)*pi*2
        xx=np.sin(a)*34
        c=ref(354+xx,np.clip(y,692,779))
        c=blend(c,ref(1294-xx,np.clip(y,641,779)),fade(d,-28,35))
        c=mul(c,1+.12*lamp-.25*G(y-790,11)-.19*fade(y,705,615)-.14*G(np.cos(a),.07))
        c*=np.array([1,.86,1.19])
        plum=mul([108,23,69],1+.19*lamp-.16*G(x,15)*fade(y,578,620))
        c=blend(c,plum,fade(y,701,630))
        outer=fade(X,65,87)
        seam=d+np.sin((y-620)*.063)*2+2
        c=mul(c,1+outer*(-.19*G(seam,2.5)+.099*G(seam-4,2.3)+.085*G(seam+4,1.8)*fade(np.sin(y*1.26),-.23,.3)))
        c=mul(c,1+.058*G(y-716+7*np.sin(X*.03),8)*fade(d,0,-21))
    elif tag.startswith('boot'):
        a=(u-.5)*pi*2
        q=v*233
        warm=tone([246,158,20],[168,71,10],[255,215,57],lamp+.1)
        cuff=tone([246,189,104],[177,92,39],[255,230,161],lamp+.07)
        c=mul(warm,1-.31*G(q-63,17)-.18*G(q-207,13)+.1*G(q-177,12))
        line=d+50+6*np.cos(x*.066)
        c=mul(c,1-.18*G(line,2)*fade(y,876,898)+.13*G(line+3,3)*fade(y,876,898))
        c=mul(c,1-.1*G(q-105-5*np.sin(a*3),4)+.085*G(q-113-5*np.sin(a*3),6))
        c=blend(c,mul(cuff,1+.045*np.sin(a*7+v*23)-.20*G(q-3,9)+.09*G(q-17,7)+.065*G(q-43,4)),fade(q,61,55))
        c=mul(c,1-.24*G(q,8))
        # welt stitches, highlights at toe and the folded cuff
        line2=d+54+5*np.cos(x*.066)
        c=mul(c,1+.20*G(line2,1.15)*fade(y,885,898)*fade(y,936,929)*fade(np.sin((y-X*.60)*1.21),-.3,.4))
        c=mul(c,1+.085*G(y-907,7)*G(X-48,22)*fade(d,-82,-99)-.18*G(y-933-1.3*d/95,3))
        c=mul(c,1-.15*G(q-46,2)+.11*G(q-42,3)-.10*G(q-18,2)+.1*G(q-21,2))
        # backstay and folded leather at the heel
        heel=fade(d,12,31)*fade(q,59,80)*fade(q,205,187)
        seam=abs(X-50)-12
        c=mul(c,1+heel*(-.19*G(seam,2)+.124*G(seam+3,2)+.11*G(seam-4,1.4)*fade(np.sin(y*1.23),-.34,.4))-.098*G(y-917,3.6)*fade(d,-15,5))
        sole=tone([90,44,34],[44,19,29],[157,81,40],lamp)
        c=blend(c,mul(sole,1-.25*G(np.sin(25*a),.37)*fade(q,216,228)+.42*G(q-212,2.5)),fade(q,201,205))
    elif tag.startswith('sole'):
        c=blend([53,24,25],[88,46,38],fade(np.sin(.34*d+.22*abs(X-54)),-.48,.3))
    elif tag.startswith('sleeve'):
        a=tau*u;q=v*249
        c=mul(shirt,1+.046*np.sin(a*5+v*8)+.04*np.sin(a*8-v*7))
        seam=q-21+np.sin(a*2+.7)*5
        c=blend(c,shirt,fade(q,25,2))
        c=mul(c,1-.17*G(y-400,36)*fade(q,25,2)-.13*G(q-5,2.1)+.13*G(q-10,2.9))
        fold=q-83-13*np.cos(a*2-.3)
        c=mul(c,1-.17*G(fold,7)+.105*G(fold+9,6)-.22*G(q-101,8))
        c=mul(c,1-.10*G(q-63-19*np.cos(a*2+1.7),5)+.075*G(q-55-19*np.cos(a*2+1.7),7))
        linen=tone([255,224,195],[187,120,97],[255,254,232],lamp+.08)
        f=q-128+4*np.sin(a+.8)+2*np.sin(a*3)
        c=blend(c,mul(linen,1-.11*G(f,4)+.06*G(f+6,5)-.18*G(q-104,5)),fade(q,98,102))
        c=blend(c,mul(skin,1-.27*G(q-162,13)+.036*np.cos(a*3)),fade(q,156,160))
    else:
        c=mul(skin,1-.045*G(y-555,4)-.12*fade(y,562,614))
        c*=np.array([1,.94,.93])
        c=mul(c,1-.11*G(y-593,4)*G(d+22,22)+.10*G(y-586,7)*fade(X,249,270))
        if tag.startswith('palm'):c=mul(c,1-.13*G(np.sin((d+7)*.224),.44)*fade(y,575,593)*fade(X,250,269))
        if tag.startswith('thumbroot'):
            c=mul(c,1-.085*G(v-.76,.20)*fade(d,-44,-14))
        if tag.startswith('digit') or tag in ('thumbR','thumbL'):
            c=mul(c,1-.074*G(v-.35,.19))
            if tag.startswith('digit'):c=mul(c,1-.14*G(np.sin((u-.19)*3.14),.21)+.09*G(u-.10,.06))
            if tag.startswith('digit') or tag in ('thumbR','thumbL'):
                t=np.hypot((u-.096)/.083,(v-.779)/.149)
                c=blend(c,[255,186,135],fade(t,1,.64)*.72)
                c=mul(c,1-.10*G(v-.39,.059))
        wrist=fade(y,568,547)
        c=blend(c,skin,wrist)
    c=mul(c,1-occl*ao)
    # shared warm key and cool bounce
    c=mul(c,1+.046*lamp+.035*h*h-.07*fade(z,.2,.83))
    return np.clip(c,0,255)

def bake(ob,P,F,U):
    global I
    src=bpy.data.images.load(path('concept.png'));src.colorspace_settings.name='Non-Color'
    I=np.empty(len(src.pixels),np.float32);src.pixels.foreach_get(I)
    I=I.reshape(src.size[1],src.size[0],4)[::-1,:,:3]*255
    mesh=ob.data
    N=np.array([v.normal[:] for v in mesh.vertices])*[1,1,-1]
    ao=ambient(P,F,N)
    A=pack(U)
    layer=mesh.uv_layers.new(name='Atelier')
    for i,t in enumerate(mesh.polygons):
        for l in t.loop_indices:
            ix=mesh.loops[l].vertex_index
            j=m.F[i].index(ix)
            xx,yy=A[i,j]/1024
            layer.data[l].uv=(xx,1-yy)
    ss=2
    R=1024*ss
    out=np.zeros((R,R,4),np.float32)
    data=np.concatenate((P,N,ao[:,None]),1)
    for key in m.charts:
        points=[]
        for i in [j for j,t in enumerate(m.T) if t==key]:
            a=A[i]*ss
            l,b=np.floor(a.min(0)).astype(int);r,t=np.ceil(a.max(0)).astype(int)
            Y,X=np.mgrid[b:t,l:r]
            q=(np.c_[X.ravel(),Y.ravel()]+.5-a[0])@np.linalg.inv(a[1:]-a[0])
            good=(q.min(1)>=-1e-6)&(q.sum(1)<=1.000001)
            if not good.any():continue
            q=q[good]
            vals=np.c_[1-q.sum(1),q]@np.column_stack((data[F[i]],U[i]))
            points.append(np.column_stack((X.ravel()[good],Y.ravel()[good],vals)))
        if not points:continue
        buf=np.concatenate(points)
        X,Y=buf[:,:2].T.astype(int)
        rgb=shade(key,buf[:,2:5],buf[:,5:8],buf[:,9:11],buf[:,8])
        out[Y,X,:3]=rgb;out[Y,X,3]=1
    pixels=out.reshape(1024,ss,1024,ss,4).mean(axis=(1,3))
    col=pixels[...,:3]/np.maximum(.0001,pixels[...,3:])
    mask=pixels[...,3]>0
    print('UV occupancy',np.mean(pixels[...,3]))
    noise=np.random.default_rng(41).standard_normal(mask.shape)+.45*np.cos((np.mgrid[:1024,:1024].sum(0))*2.6)
    col+=noise[...,None]*2.2
    for step in range(8):
        den=0;total=0
        for shift in [(0,1),(1,0),(0,-1),(-1,0),(1,-1),(-1,-1),(1,1),(-1,1)]:
            a=np.roll(mask,shift,(0,1)).astype(np.float32)
            den=den+a;total=total+np.roll(col,shift,(0,1))*a[...,None]
        fill=(~mask)&(den!=0)
        col[fill]=total[fill]/den[fill,None]
        mask|=fill
    col[~mask]=[115,45,71]
    pixels[:,:,:3]=np.clip(col/255,0,1);pixels[:,:,3]=1
    im=bpy.data.images.new('Gilly',1024,1024,alpha=False)
    im.pixels.foreach_set(pixels[::-1].ravel())
    S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=99
    S.view_settings.view_transform='Standard'
    im.save_render(path('tmp/wax.jpg'),scene=S)
    S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA'
    tex=bpy.data.images.load(path('tmp/wax.jpg'))
    mat=bpy.data.materials['wax']
    mesh.materials.clear();mesh.materials.append(mat)
    mat.use_nodes=True;nodes=mat.node_tree.nodes;nodes.clear()
    output=nodes.new('ShaderNodeOutputMaterial')
    emit=nodes.new('ShaderNodeEmission');sam=nodes.new('ShaderNodeTexImage');sam.image=tex
    mat.node_tree.links.new(sam.outputs[0],emit.inputs[0]);mat.node_tree.links.new(emit.outputs[0],output.inputs[0])
    nodes.active=sam
