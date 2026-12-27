"""Fit brushwork to the cut pattern, then print edge lights and deep folds in atlas space."""
import numpy as np
from math import pi
import bpy,os
def read(path):
    img=bpy.data.images.load(os.path.abspath(path))
    w,h=img.size
    ar=np.empty(4*w*h,'f')
    img.pixels.foreach_get(ar)
    return ar.reshape(h,w,4)[::-1,:,0].copy()*255
def lerp(a,b,k):return a+(b-a)*k
def sat(x):return np.clip(x,0,1)
def ramp(x,a,b):
    z=sat((x-a)/(b-a))
    return z*z*(3-2*z)
def sample(img,x,y):
    i=np.clip(x,0,img.shape[1]-1.01);j=np.clip(y,0,img.shape[0]-1.01)
    X=i.astype(int);Y=j.astype(int)
    return lerp(lerp(img[Y,X],img[Y,X+1],i-X),lerp(img[Y+1,X],img[Y+1,X+1],i-X),j-Y)
def patch(img,x,y,r):return sample(img,x+np.cos(r)*.5,y+np.sin(r)*.5)
def at(x,*keys):
    k,v=np.array(keys).T
    return np.interp(x,k,v)
def smoothnoise(x,y,seed=0):
    r=np.random.default_rng(seed).uniform(-1,1,(813,641))
    return sample(r,(x+200)%640,(y+90)%812)
def paint(p,name,u,t,w,h):
    L=p.L
    a=(u-.5)*2*pi;d=np.cos(a);s=np.sin(a)
    x=u*w;y=t*h
    ink=smoothnoise(x*.89,y*.74,19)
    stria=smoothnoise(x*.35+np.sin(y*.08),y*.093,3)
    bloom=smoothnoise(x*.076,y*.06,5)
    stroke=.4*stria+.19*ink+.36*bloom
    brk=ramp(stroke,-.31,.13)
    def white(c,rim,power=1):
        return lerp(c,241+ink*12,sat(power*rim*brk))
    if name=='portrait':
        q=abs(a)*10/pi
        if L:
            # seven stations from hairline through orbital arch to chin
            sy=at(t,(0,32),(.115,67),(.181,102),(.247,128),(.356,189),(.431,242),(.514,286),(.583,321),(.653,348),(.731,384),(.827,462),(.891,502),(1,617))
            sx=at(q,(0,0),(1,31),(2,60),(3,98),(4,123),(5,153),(6,187))
            front=sample(FA,331-np.sign(a)*sx-.029*(sy-231),sy)
            profile=at(q,(0,1120),(1,1086),(2,1040),(3,1001),(4,949),(5,864),(6,803),(7,763),(8,750),(9,795),(10,767))
            profile-=ramp(t,.77,.96)*np.maximum(0,profile-955)
            side=sample(FA,profile+7*np.sin(q*2+sy/42),np.clip(sy-5,47,615))
            hair=sample(FA,819+61*np.sin(2*a+5*t)+26*np.sin(5*a-t*17),110+252*t+22*np.cos(6*a))
        else:
            sy=at(t,(0,679),(.084,694),(.157,709),(.225,734),(.342,789),(.426,844),(.516,886),(.582,922),(.653,951),(.735,989),(.84,1069),(.921,1129),(1,1214))
            sx=at(q,(0,0),(1,32),(2,62),(3,109),(4,139),(5,170))
            dx=-np.sign(a)*sx
            front=sample(FA,331+dx+.106*(sy-844),sy-.168*dx)
            profile=at(q,(0,1116),(1,1082),(2,1048),(3,1007),(4,954),(5,855),(6,798),(7,739),(8,701),(9,749),(10,728))
            profile-=ramp(t,.79,.98)*np.maximum(0,profile-956)
            side=sample(FA,profile+6*np.sin(q*2+sy/42),sy-5)
            hair=sample(FA,745+68*np.sin(2*a-4*t)+19*np.sin(5*a-11*t),732+349*t+18*np.cos(6*a))
        c=lerp(front,side,ramp(q,2.82,4.23))
        c=lerp(c,hair,ramp(q,5.75,7.1)*ramp(t,.89,.72))
        c=lerp(c,hair,ramp(t,.212 if L else .146,.035))
        if L:c+=ramp(t,.28,.074)*(14+29*stria)
        c*=1-.25*ramp(t,.86,.98)
        c=lerp(c,73+stroke*21,ramp(t,.896,.995))
        if L:c=lerp(c,49+stroke*34,ramp(q,5.45,6.76)*ramp(t,.655,.84))
        c+=4*ink
        rim=(ramp(t,.156,.025)+ramp(q,4,4.6)*ramp(q,5.54,4.98)*.75)*(.35+.65*ramp(t,.69,.42))
        # Chalk catches behind the ear, and at the roots of the crown.
        c=white(c,rim,.71)
        return white(c,ramp(q,5.6,6.2)*ramp(q,7.1,6.4)*ramp(t,.84,.67),.68)
    if name=='coat':
        # overlap is cut on the bias. Print the same closures and repairs on both.
        sy=at(t,(0,169),(.033,184),(.067,192),(.117,220),(.182,259),(.24,290),(.29,315),(.439,384),(.585,449),(.714,535),(.855,612),(.965,692),(1,722))
        width=at(t,(0,22),(.067,44),(.117,58),(.24,65),(.44,57),(.585,55),(.714,66),(.855,88),(.965,92))
        dx=-s*width
        front=sample(CO,140+dx,sy+8*s*ramp(t,.35,.75))
        back=sample(CO,1128+1.03*s*width,sy+7+6*s)
        # lose the ground and hands beyond the cut
        sy2=at(t,(0,199),(.13,248),(.45,408),(.72,559),(.96,712))
        flank=sample(CO,918+20*np.sin(a*4)+22*t,sy2)
        flank=np.minimum(87,flank)
        c=lerp(back,front,ramp(d,-.1,.1))
        c=lerp(c,flank,.88*ramp(abs(s),.78,.995)*ramp(t,.06,.21))
        c=np.where((t>.50)&(abs(s)>.77)&(c>112),flank,c)
        c=np.where((t>.73)&(c>153),c*.29,c)
        c=lerp(c,14+stroke*10,ramp(t,.963,.981))
        fold=np.sin(a*15+3*np.sin(6*t+a)+.22*stria)
        c=c*1.07-9+ink*5+stria*9+bloom*6
        c*=1-.42*ramp(-fold,.36,1)*ramp(t,.41,.94)
        c+=18*ramp(fold,.35,1)*ramp(t,.65,.92)
        # scraped seams and broken rim of white chalk
        edge=ramp(abs(s),.98+.009*stria,.999)*(.6+.47*np.sin(27*t+3*s))*(.7+.25*s)
        shoulder=ramp(t,.157,.116)*ramp(t,.082,.114)*ramp(abs(s),.3,.7)
        collar=ramp(abs(t-.067+.006*stroke),.013,.002)*(.78-.26*d)
        hem=ramp(abs(t-.957+.014*stroke),.014,.003)*(.38+.34*np.sin(a*9)) 
        c=white(c,edge*1.13+collar*.58+shoulder*.55+hem*.69,1.22)
        c=lerp(c,73+stroke*21,ramp(t,.038,.006))
        return c
    R=name[1]=='R'
    if name[0]=='a':
        # inner seam at u=0, outer ridge at .5
        sy=at(t,(0,201),(.092,245),(.224,317),(.343,379),(.417,406),(.506,445),(.574,470),(.662,514),(.706,520))
        sx=at(t,(0,606),(.22,606),(.41,607),(.58,617),(.706,628))
        width=at(t,(0,13),(.092,34),(.3,32),(.41,33),(.56,35),(.662,23))
        c=sample(CO,sx-s*width,sy+5*d+6*s)
        c=np.minimum(c,107)
        c=(c*1.11-11+stria*11+ink*4)*(1-.46*ramp(d,.14,-1))
        c*=1-.59*ramp(t,.658,.706)
        rim=ramp(d,.846+stroke*.036,.974)*(.77+.35*np.sin(29*t-1.2))
        rim+=ramp(t,.14,.06)*ramp(d,-.42,.74)*.77
        c=white(c,rim*.74+ramp(d,-.79,-.99)*(.71+.33*np.sin(32*t))*ramp(t,.635,.22),1.16 if R else .96)
        skin=sample(CO,at(t,(.7,852),(.85,858),(.93,856),(1,853))-s*at(t,(.7,12),(.84,15),(.93,22),(1,14)),at(t,(.7,526),(.85,568),(.93,602),(1,636)))
        skin=(skin*1.17-4+5*ink)*(1-.34*ramp(d,.52,-.7))*(1-.59*ramp(t,.764,.70))
        c=lerp(c,skin,ramp(t,.696,.71))
        if R!=L:
            steel=153+22*stroke+43*d+16*np.sin(4*a)+18*stria
            steel*=1-.71*ramp(abs(t-.795),.024,.032)
            steel+=93*ramp(abs(t-.774),.006,.002)+94*ramp(abs(t-.81),.005,.001)
            stud=np.hypot((u*4+.49)%1-.5,(t-.792)*12)
            steel=lerp(steel,55+129*ramp(t,.795,.787),ramp(stud,.098,.055))
            c=lerp(c,steel,ramp(t,.745,.759)*ramp(t,.849,.83))
        # joint creases and gathered fingers
        fingers=(.5+.5*np.cos((u*8+1.4*t+.25*stria)*2*pi))**7
        c*=1-.51*fingers*ramp(t,.924,.993)
        c=white(c,ramp(d,.96,.999)*ramp(t,.79,.89),.72)
        return c
    # back of calf at u=.5. Bias wraps run at an angle around the instep.
    sy=at(t,(0,743),(.11,786),(.197,830),(.282,852),(.334,868),(.46,901),(.607,937),(.72,960),(.80,972),(.923,990),(1,1002))
    sx=at(t,(0,350),(.1,357),(.197,360),(.334,365),(.46,368),(.72,368),(.80,365),(.923,355),(1,355))
    width=at(t,(0,26),(.197,30),(.282,23),(.34,27),(.45,21),(.72,15),(.83,19),(.94,33),(1,26))
    c=sample(CO,sx+s*width,sy+s*3)
    c=lerp(c,sample(CO,at(t,(.78,834),(.93,848),(1,848))-d*at(t,(.78,24),(.93,59),(1,56)),sy),ramp(t,.733,.88))
    c=np.where(c>191,115,c)
    c=(1.14*c-15+stria*10+ink*6)*(1-.21*ramp(-s,0,1)-.18*ramp(d,-.2,1))
    c*=.28+.72*ramp(t,.055,.28)
    c*=1-.68*ramp(t,.94,.99)
    return white(c,ramp(s,.88,.99)*(.83+.29*np.sin(t*28))+ramp(-s,.91,.999)*.6,1.12)
def bake(pair):
    global CO,FA
    CO=read('concept.png');FA=read('studies.png')
    board=np.zeros((1024,1024))
    for p in pair:
        for key,(x,y,w,h) in p.box.items():
            x+=p.x0;y+=6
            yy,xx=np.mgrid[-5:h+5,-5:w+5]
            u=(xx+.5)/w;t=(yy+.5)/h
            c=paint(p,key,u,np.clip(t,.001,.999),w,h)
            board[y-5:y+h+5,x-5:x+w+5]=np.clip(c,6,255)
        for x,r,c in p.caps:
            x+=p.x0
            if c==122:
                yy,xx=np.mgrid[971:1024,-r-5:r+5]
                c=sample(FA,803+xx*1.32,125+(yy-993)*2 if p.L else 768+(yy-993)*2)
                if p.L:c=c*.89+40
            if isinstance(c,int) and c==33:
                yy,xx=np.mgrid[971:1024,-r-5:r+5]
                c=sample(CO,851+xx,976+(yy-993)*.59)*.36-5
            if isinstance(c,int) and c==1:
                yy,xx=np.mgrid[971:1024,-r-5:r+5]
                c=119+9*np.cos(xx*.55)-29*np.sin(yy*.159)-49*(.5+.5*np.cos(.54*xx+.11*yy))**7
            board[971:,x-r-5:x+r+5]=c
    img=bpy.data.images.new('Waterline',width=1024,height=1024,alpha=False)
    A=np.ones((1024,1024,4),'f');A[:,:,:3]=board[::-1,:,None]/255
    img.pixels.foreach_set(A.ravel())
    img.filepath_raw=os.path.abspath('tmp/wash.jpg');img.file_format='JPEG';img.save(quality=98)
    return bpy.data.images.load(img.filepath_raw)
