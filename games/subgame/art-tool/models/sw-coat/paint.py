"""Tailor the brushwork from the colour study to each grain line of the actual UV pattern."""
from tailor import *
from PIL import Image,ImageDraw,ImageFilter
import io
rng=np.random.default_rng(383)
sz=768
ref=np.array(Image.open('concept.png').convert('L'),float)
src=np.array(Image.open(io.BytesIO(hero.block(hero.g['images'][0]['bufferView']))).convert('RGB'))
atlas=np.zeros((sz,sz,3),'u1')+31
def grid(box):
 x,y,w,h=box
 v,u=np.mgrid[:h,:w]
 return (u+.5)/w,(v+.5)/h
def store(box,c):
 x,y,w,h=box
 if c.ndim==2:
    c=np.clip(c,8,248)
    tint=np.minimum(1,(c-7)/70)
    c=np.stack([c+6.3*tint,c+.4*tint,c-5*tint],2)
 atlas[y-4:y+h+4,x-4:x+w+4]=np.pad(np.clip(c,0,255).astype('u1'),((4,4),(4,4),(0,0)),mode='edge')
def tap(x,y,im=ref):
 i=np.clip(x.astype(int),0,im.shape[1]-2);j=np.clip(y.astype(int),0,im.shape[0]-2)
 return mix(mix(im[j,i],im[j,i+1],x-i),mix(im[j+1,i],im[j+1,i+1],x-i),y-j)
def noise(u,x=5,y=5):
 h,w=u.shape
 a=rng.standard_normal((max(2,int(h/y)),max(2,int(w/x)))).astype('f')
 return np.array(Image.fromarray(a).resize((w,h),Image.Resampling.BILINEAR))
def paper(u):
 return 4.8*noise(u,1,1)+5.8*noise(u,3,4)+6.2*noise(u,7,9)+4*noise(u,2,23)
def sat(x):return np.clip(x,0,1)
def ramp(x,a,b):return sat((x-a)/(b-a))
def bell(x,w):return np.exp(-np.square(x/w))
def edge(x,r,d):return sat(.5+(r-np.abs(x))/d)
def crackle(u):return noise(u,1.4,1.7)*.4+noise(u,3,6)*.4+noise(u,5,11)*.34
def white(c,k,n):
 return mix(c,231+10*n,sat(k+n*.51)*sat(k*4))
def stitch(c,x,y,x0,y0,x1,y1,w,light=231):
 a,b=x1-x0,y1-y0
 t=sat(((x-x0)*a+(y-y0)*b)/(a*a+b*b+1e-8))
 d=np.hypot(x-x0-a*t,y-y0-b*t)
 c=mix(c,21,sat(w+1.32-d)*.87)
 return mix(c,light,sat(w+.43-d))
def portraitpaint():
 portrait()
 for tag,(box,dst) in copies.items():
    x,y,w,h=box
    crop=Image.fromarray(src).resize((dst[2],dst[3]),Image.Resampling.LANCZOS,box=(x,y,x+w,y+h))
    store(dst,np.array(crop))
def rubbed(c,k,d):
 # A dry brush touches the seam intermittently, exposing the nap between marks.
 return mix(c,225+9*d,sat(k)*sat(.79+.89*d))
def hat():
 box=(4,654,360,110);u,v=grid(box);t=u*TAU
 n=paper(u);d=crackle(u)
 phase=v+.003*np.sin(5*t+9*v)+.004*d
 # Sample the felt outside the band on the rear study, bending it around the oval.
 x=np.sin(t);y=np.cos(t)
 wash=tap(1250-94*x,113+12*y+11*(v-.49))
 c=27+5*x+n*.37+4*noise(u,19,9)+ramp(v,0,.31)*8
 top=43+(wash-58)*.49+9*x+n*.45+4*noise(u,14,6)
 top+=11*bell(phase-.455,.118)-19*bell(phase-.7,.056)
 c=mix(c,top,ramp(v,.337,.37))
 crown=42+8*x+n*.46+4*noise(u,15,6)
 crown+=12*ramp(v,.827,1)+12*bell(phase-.785,.036)-11*bell(phase-.838,.012)
 crown-=17*bell(phase-.733,.021)
 c=mix(c,crown,ramp(v,.703,.716))
 c+=10*bell(phase-.819,.008)*sat(d+.43)
 # Most of the cut edge remains dark. Tiny worn runs cross the top fold.
 k=sat(.32+.43*x+.27*np.sin(4*t+.48)+.27*np.cos(9*t-.5)+.17*np.sin(17*t))
 c-=9*bell(phase-.335,.015)
 c=rubbed(c,edge(phase-.361,.008+.008*k,.011)*k*1.45,d)
 c+=11*bell(phase-.976,.025)*sat(x-.15)*sat(-y+.23)*sat(d+.5)
 store(box,c)
 box=(373,655,108,108);u,v=grid(box);x=2*u-1;y=2*v-1
 r=np.hypot(x,y);d=crackle(x)
 c=tap(1252-43*x,45+18*y)+paper(u)*.33
 c=mix(c,55+11*x+.45*paper(x),ramp(r,.69,.984))
 c=rubbed(c,bell(r-.953,.032)*sat(x-.1)*sat(.3-y)*1.24,d)
 store(box,c)
def coat():
 box=(4,4,480,460);u,v=grid(box)
 t=(u-.25)*TAU;n=paper(u);d=crackle(u)
 b=np.cos(t)<0;x=np.where(b,-np.sin(t),np.sin(t))
 a=np.abs(x)
 X=(u-.25)*480;Y=v*460
 # Project the original gouache onto the two pattern pieces. Ease the
 # neckline horizontally, then let the lapel run diagonally to the knot.
 V=[0,.021,.052,.081,.118,.165,.207,.274,.326,.358,.374]
 ty=np.interp(v,V,[201,207,216,225,245,269,290,320,344,355,358])
 ty-=a**2*np.interp(v,V,[23,22,10,4,0,0,0,0,0,0,0])
 width=np.interp(v,V,[36,48,86,87,85,80,77,72,69,67,66])
 tx=291+x*width*(1+.15*(1-a))
 backY=np.interp(v,V,[168,179,191,215,238,260,286,319,343,354,358])+a**3*ramp(v,.15,.055)*17
 backX=1255+x*width*(1+.11*(1-a))
 # Reserve the breast opening for the sewn-up inner pocket.
 c=tap(np.where(b,backX,tx),np.where(b,backY,ty))
 c=np.where(c>150,83,c)
 c=c*.89+13+n*.39
 c-=11*a**6+8*bell(v-.366,.024)
 # The pocket mouth follows the slant of the facing. Leave the linen showing.
 pocket=ramp(ty,204,212)*ramp(ty,260,244)*ramp(abs(tx-292),17,9)*(~b)
 c=mix(c,108+.55*n+12*noise(u,11,12)-20*bell(ty-249,9),pocket)
 c=mix(c,40+.28*n,edge(Y+.39*X-34,1.65,1)*edge(X-1,11,2))
 for j,h in enumerate([-7.7,-3.1,1,4.4,9.2]):
    z=34-.39*h+.73*np.sin(j*3.5)
    c=stitch(c,X,Y,h-1,z-2.9-(j%2),h+[2.4,1.6,.7,1.8,2.2][j],z+2+1.2*(j%2),.87,228)
 # Short dark seam on the bias where the two lapels cross.
 seam=tx-np.interp(ty,[201,223,245,263,292,330,357],[326,319,310,299,285,270,262])
 c-=bell(seam+1.4,2.2)*ramp(ty,207,236)*ramp(ty,361,336)*23*(~b)
 c+=bell(seam-1.4,1.1)*ramp(ty,215,246)*ramp(ty,349,325)*sat(d+.6)*16*(~b)
 # A single joining seam on the back. A fold of cloth lies flat over it.
 c+=(14*bell(X-238.2,.95)-21*bell(X-240,1.03))*ramp(v,.4,.08)*ramp(v,.019,.045)
 c=mix(c,68+.58*n-15*np.sin(3*t+.3)-13*bell(v,.021)+14*bell(v-.024,.007),b*ramp(v,.037,.026))
 c-=27*bell(v-.034,.0038)*b
 c-=21*bell(v-.041,.013)*b
 c-=9*bell(v,.012)
 c-=18*bell(a-.947,.026)*ramp(v,.23,.16)*ramp(v,.042,.063)
 k=sat(.3-.75*x+.28*np.sin(6*t))*ramp(a,.5,.88)
 c=rubbed(c,edge(v-.052,.0023+.0037*k,.005)*k,d)
 # The skirts use separate long brush fields. Keep the shadows low and
 # wide and never draw a highlight along the length of a fold.
 h=ramp(v,.403,1)
 off=np.minimum(abs(u-.25),abs(u-.75))*480
 w=ramp(off,12,120)
 s=np.sign(x)
 sy=384+354*h
 ax=np.sin(w*1.43)
 # Sample either side of the real vents, avoiding the painted pockets.
 sw=28+22*ramp(h,0,.54)+37*ramp(h,.54,.76)
 sx=1256+s*(4+22*ramp(h,.35,1)+sw*ax)
 # Switch the source at the side seam so the grain runs continuously over the fold.
 back=tap(sx,sy)
 front=tap(291+s*(13+24*h+sw*ax),sy)
 back=mix(back,tap(1255+s*(21+86*ax),606+122*h),ramp(w,.31,.78)*ramp(h,.65,.37))
 front=mix(tap(1254+s*(6+21*h+sw*ax),sy+3),front,ramp(h,.52,.61))
 side=tap(1256+s*(77+13*np.sin(w*7+3*h)),583+151*h)
 sc=mix(np.where(b,back,front),side,ramp(w,.56,.975))
 sc=np.clip(sc,37,133)*.78+19+n*.49
 # Block in the return of each panel and the shadow of the side bags.
 warp=w+.026*np.sin(8*w-2*h+s)+.007*d
 sc+=8*bell(warp-.21,.13)-14*bell(warp-.365-.083*h,.073)
 sc+=6*bell(warp-.529,.083)-12*bell(warp-.78,.121)
 sc-=11*ax**5+18*bell(w-.62,.21)*ramp(h,.69,.35)
 sc-=ramp(h,.27,.015)*18
 sc+=5*noise(u,14,25)
 # Broken dry patches at the top of the vent and along the turned hem.
 sc+=ramp(h,.64,.965)*sat(d+.23)*8
 sc-=19*bell(h-.979+.0019*d,.0036)
 sc+=8*bell(h-.97,.006)
 sc-=20*bell(h-.998,.008)
 sc-=21*bell(w-.6,.224)*edge(h-.255,.211,.102)
 sc-=27*bell(w-.59,.26)*bell(h-.515,.036)
 sc=rubbed(sc,edge(h-.993,.004,.005)*sat(.27-.37*x+.28*np.sin(t*13+1)+.19*np.cos(t*7)),d)
 # Project the bag perimeter back to the supporting pattern before laying down
 # two thin contact washes. The atlas seam passes under each pocket.
 support=body().drops
 for outline in support.values():
    points=np.asarray(outline).reshape(6,7,2)
    contour=np.concatenate([points[0],points[1:,-1],points[-1,-2::-1],points[-2:0:-1,0]])
    ink=Image.new('L',(480,460))
    for du in (-480,0,480):
        ImageDraw.Draw(ink).polygon([tuple(x) for x in (contour+[du+1,5])],255)
    sc-=np.asarray(ink.filter(ImageFilter.GaussianBlur(3.2)))*.107
    sc-=np.asarray(ink.filter(ImageFilter.GaussianBlur(8.2)))*.067
 # Smooth convergence at the top of each slit as the vent returns unfold.
 wid=12*np.where(b,ramp(v,.527,.577),ramp(v,.404,.443))
 sc=mix(23+4*np.sin(302*u)+n*.28,sc,ramp(off-wid,-.64,1.08))
 sc-=bell(off-wid-1.2,1.1)*19
 sc+=bell(off-wid-2.95,1)*sat(.6+d)*11
 sc+=np.where(b,(13*bell(X-238.2,.95)-19*bell(X-240,1.04))*ramp(v,.53,.45),0)
 c=mix(c,sc,ramp(v,.377,.405))
 # Rough hemp crossing the waist, slacker on one side of the knot.
 y=Y-179.2+.36*d+.57*np.sin(5*t+.8)
 twist=np.sin(TAU*(u*54-y*.09)+.5*d)
 cord=126+n*.66+twist*24-25*sat((abs(y)-1.2)*.67)+bell(y+1,1)*30
 c-=bell(y-2.91,4.1)*34+bell(y+3,2.1)*13
 c=mix(c,cord,edge(y,3.06,1))
 for i in (0,1):
    length=97-i*28
    x0=X-17-4*i-y*.068-np.sin(y*.071+i)*1.62+.26*d
    c-=bell(x0+2,3)*edge(y-length/2,length/2,3)*40
    c=mix(c,133+n*.68+23*np.sin(y*1.41-x0*.92)-15*x0,edge(x0,1.63,1)*edge(y-length/2,length/2,3))
    r=np.hypot((X-16-i*5-.37*y)/1.07,y-1.1)
    c=mix(c,132+n+25*np.sin(.72*X+.48*y)-9*y,edge(r,4.42,1))
 store(box,c)
def pockets():
 for i in range(4):
    box=(322+i*42,560,34,86);u,v=grid(box)
    n=paper(u);d=crackle(u)
    # The bias of the grain falls from the top corner of the slit.
    # A deep brush mark folds the loose tip over a more soiled centre.
    x=u
    lean=.16+.23*v+.007*d
    if i<2:
        sx=330+v*31+x*(17+19*v)
        sy=398+v*70+x*(31-24*v)
    else:
        sx=368+v*14+x*20
        sy=486+v*73-x*3
    c=np.clip(tap(sx,sy),100,195)*.56+61+n*.57+8*noise(u,5,9)
    c+=21*bell(x-lean+.091,.106)-30*bell(x-lean,.08)
    c+=15*bell(x-.55-.08*v,.15)-25*bell(x-.76-.035*v,.10)
    c-=18*bell(v-.16-.05*np.sin(7*u+.6),.024)
    c+=11*bell(v-.12-.05*np.sin(7*u+.6),.035)
    c+=21*bell(v-.59+.34*u,.087)*ramp(x,.88,.41)-23*bell(v-.69+.34*u,.083)*ramp(x,.81,.28)
    c-=edge(v,.06,.13)*41+16*bell(u-.975,.048)+17*bell(v-.928,.016)
    if i>1:c-=29*bell(v-.14,.19)
    c=rubbed(c,edge(x,.046,.04)*.8+edge(v-.987,.017,.024)*.53,d)
    store(box,c)
def arms():
 for s in [-1,1]:
    box=(492 if s<0 else 632,4,132,292)
    u,v=grid(box);d=crackle(u);n=paper(u);y=v*292
    # Resume the same grain on the far side of the atlas gutter.
    v=np.interp(v,[0,.401,.415,.425,.439,.46,.533,1],[0,.401,.368,.378,.395,.434,.533,1])
    t=TAU*(u-.25)
    # Carry the same weave straight across the upper/forearm equipment cut.
    h=ramp(v,.016,.796);x=np.sin(t);b=np.cos(t)<0
    xp=np.interp(h,[0,.15,.3,.46,.58,.71,.87,1],[386,392,403,417,423,435,447,453])
    xr=np.interp(h,[0,.15,.3,.46,.58,.71,.87,1],[1341,1348,1356,1379,1388,1404,1415,1426])
    rad=np.interp(h,[0,.18,.4,.55,.8,1],[12,21,26,27,23,21])
    sx=np.where(b,xr,xp)+rad*x
    sy=np.where(b,222,218)+h*221-7*x
    c=tap(sx,sy)
    c=np.where(c>149,87,c)
    side=tap(1352+17*np.sin(5*v+3*x)+48*h,231+h*202)
    side=np.clip(side,38,112)
    c=mix(c,side,ramp(x,.635,.94))
    c=mix(c,64+8*x+.45*n+5*noise(u,9,14),ramp(x,.06,-.81))
    c=mix(c,75+8*x+.49*n+8*noise(u,15,18),bell(v-.408,.059)*.84)
    c=c*.81+20+n*.45+7*x-7*ramp(v,.16,.02)
    c-=23*ramp(x,.25,-.9)*ramp(v,.86,.47)
    c-=22*bell(v-.021,.007)*sat(.7+x)
    c-=12*bell(v-.178-.034*np.sin(t+.35),.02)
    # At the elbow folds pass obliquely through both equipment pieces.
    z=np.cos(t+.17*s)
    crease=v-.45-.088*z-.003*d
    c-=27*bell(crease,.021)*sat(x+.95)
    c+=10*bell(crease-.029,.026)*sat(x+.71)
    c-=15*bell(v-.319+.052*z,.019)*sat(.7+x)
    c-=13*bell(v-.546+.044*z,.018)
    c-=16*bell(v-.357-.046*z,.019)*sat(.59+x)
    c-=10*bell(v-.468+.036*z,.014)
    c+=12*bell(v-.498+.053*z,.021)
    c+=7*bell(v-.427,.045)
    # Cross-grain breaks where heavy cloth compresses at the elbow.
    c-=12*edge(v-.45-.058*z,.016,.021)*ramp(x,-.81,.12)
    c+=13*edge(v-.48-.064*z,.018,.026)*ramp(x,-.79,.08)
    c-=12*edge(v-.31+.044*z+.002*d,.018,.028)
    c+=9*edge(v-.277+.044*z+.006*d,.012,.025)
    c+=6*noise(u,9,19)
    # Align the wash across the two pattern edges. The roll of the sleeve
    # should read from shoulder to wrist despite the gap at the elbow.
    weave=79+10*x-14*ramp(x,-.18,-.94)+.58*n+3*np.sin(13*t+22*v)
    weave-=24*bell(v-.451+.055*z,.021)*sat(.85+.64*x)
    weave+=11*bell(v-.422+.055*z,.024)
    c=mix(c,weave,.86*bell(v-.401,.083))
    c-=8*bell(u-.50,.004)*sat(.52+d)
    c=rubbed(c,edge(v-.038,.005,.005)*sat(x+.05)*(.68-.21*s),d)
    # A narrow turned cuff, with a worn edge and an ink-dark inside.
    fold=v-.736+.004*np.sin(t*3)+.002*d
    c-=33*bell(fold,.007)+14*bell(fold+.008,.011)
    c+=6*edge(fold-.028,.024,.008)+13*bell(fold-.008,.006)-19*bell(fold-.038,.009)
    c=rubbed(c,edge(v-.782,.004,.005)*sat(.44+.38*x+.32*np.cos(4*t)),d)
    # Dark glove welt with identical handedness of the two cut leather pieces
    g=28+9*x+.53*n+6*np.sin(4*t-15*v)
    g+=19*bell(v-.843,.014)-19*bell(v-.822,.012)
    g+=19*bell(v-.916,.039)*sat(x+.16)
    seam=(.364 if s<0 else .787)+.086*np.sin(25*v)
    g+=28*bell(v-.817,.013)+12*bell(v-.8,.015)-14*bell(v-.836,.007)
    g+=20*bell(u-.65,.051)*edge(v-.93,.063,.011)
    g-=21*edge(u-seam,.018,.018)
    g+=68*edge(u-seam+.018,.006,.01)
    r=np.hypot((u-(.415 if s<0 else .842))*132,y-249)
    g=mix(g,183+n-26*(y-249),edge(r,2.87,1))
    g-=bell(r-3.34,.6)*20
    for j in range(3):
        q=v-.912-.024*j+.006*np.sin(t-.9)
        g-=24*bell(q,.005)*sat(.86-x)
        g+=13*bell(q-.009,.006)*sat(.86-x)
    g+=15*bell(v-.878,.008)*sat(.75+d)
    g+=26*bell(u-.58,.048)*bell(v-.918,.057)
    g+=24*bell(u-.36,.066)*bell(v-.963,.055)
    for h0 in [.31,.373,.445]:
        g-=12*bell(u-h0-(v-.94)*.26,.012)*bell(v-.97,.05)
    g+=bell(u-.554,.035)*ramp(v,.899,.949)*sat(d+.4)*31
    g+=bell(u-.628,.03)*bell(v-.91,.047)*sat(d+.5)*30
    g+=bell(u-.493,.058)*edge(v-.803,.007,.013)*28
    c=mix(c,g,ramp(v,.782,.795))
    # Same dye either side of the joint clearance.
    c[115:119]=c[114:115]
    c[119:124]=c[124:125]
    store(box,c)
    store((406+(s+1)*17,540,24,12),32+paper(np.zeros((12,24))))
def patch(c,x,y,x0,y0,w,h,ang,tone,n,d):
 a=x-x0;b=y-y0
 u=a*np.cos(ang)+b*np.sin(ang);v=b*np.cos(ang)-a*np.sin(ang)
 dist=np.maximum(abs(u)-w,abs(v)-h)+.97*d
 c-=38*bell(dist-1.8,1.95)
 inner=tone+.83*n+7*np.sin(.27*u+.51*v)+11*bell(u+w-2,1.7)
 c=mix(c,inner,sat(.6-dist))
 for s in [-1,1]:
    for i in np.arange(-w+3,w,8.4):
        f=i+rng.uniform(-1.3,1.3)
        c=stitch(c,u,v,f,s*(h+1.7),f+1,s*(h-2.53),.56,175)
    for i in np.arange(-h+4,h,9.2):
        c=stitch(c,u,v,s*(w+1.6),i-.9,s*(w-2.55),i+.44,.57,172)
 return c
def boots():
 box=(492,708,168,56);u,v=grid(box);store(box,35+paper(u)*.55+9*np.cos(u*32))
 for s in (-1,1):
    box=(492 if s<0 else 632,304,132,396)
    u,v=grid(box);n=paper(u);d=crackle(u)
    t=TAU*(u-1/6);x=u*132;y=v*396
    c=48+n*.57+7*np.sin(t)+7*np.cos(4*t+7*v)+5*np.sin(9*t+3*v)
    for h,k in [(.22,.024),(.32,.04),(.415,-.013),(.459,.003),(.521,.018),(.668,.023),(.705,-.023),(.734,.01),(.791,-.024)]:
        e=v-h+k*np.sin(t+.2*s)+d*.005
        c-=18*bell(e,.016)
        c+=12*bell(e+.018,.012)
    c-=25*bell(v-.49,.009)
    c+=24*bell(v-.47,.008)
    c-=18*bell(u-.66,.01)
    c+=13*bell(u-.68,.007)
    c+=ramp(v,.55,.816)*(8+11*np.cos(2*t))
    for q in [[29,223,14,17,.12,113],[35,234,10,10,-.2,78],[72,222,14,12,-.09,89],[95,255,13,17,-.16,108],[86,268,10,12,.13,144],[43,280,12,14,.24,94],[16,299,8,12,-.09,116],[99,300,10,11,.28,87],[89,307,8,9,-.1,127]]:
        X,Y,*r=q
        if s>0:
            X-=8 if Y>275 else 4
            Y+=10*np.cos(X*2)
            r[-1]-=9
        elif Y>=255:r[-1]-=9
        c=patch(c,x,y,X,Y,*r,n,d)
    # Dry pale ash accumulates on the foot and laps up the folds at the ankle.
    dust=sat(.43+.23*np.cos(t)+.23*np.cos(2*t)+.12*d)
    c+=75*dust*ramp(v+.022*d,.695,.889)
    c+=8*bell(v-.905-.02*np.cos(3*t),.022)
    c+=19*sat(d+.4)*ramp(v+.01*d,.715,.86)
    c-=18*bell(v-.854-.018*np.cos(3*t),.006)*sat(.7+np.cos(t))
    c-=47*bell(v-.933,.009)
    c+=23*bell(v-.943,.005)
    c=mix(c,28+n*.65+17*np.sin(3*t),ramp(v,.946,.954))
    c=patch(c,x,y,48,386,13,6,.03,84,n,d)
    c=patch(c,x,y,85,386,10,6,.04,103,n,d)
    c+=12*bell(u-.417,.073)*sat(.31+.43*np.sin(37*v)+.15*np.cos(16*v)+.4*d)
    c+=32*bell(v-.889,.031)*sat(.15+np.cos(t)*.75+d)
    store(box,c)
    box=(669+48*int(s>0),708,42,56);u,v=grid(box)
    store(box,37+.62*paper(u)+6*np.cos(v*21)+8*noise(u,8,10))
if __name__=='__main__':
 portraitpaint();hat();coat();pockets();arms();boots()
 Image.fromarray(atlas).save('tmp/ash.jpg',quality=96,subsampling=0)
