"""Paint in anatomical coordinates. The design drawing doubles as the source
of brushwork for the atlas. Bake a lighting and occlusion pass on top."""
import bpy,numpy as np,bake,os
import sculpt as S
from numpy import sin,cos,sqrt,exp,arctan2,pi,clip,interp,abs
from collections import defaultdict
def sat(x):return clip(x,0,1)
def ramp(x,a,b):
    f=sat((x-a)/(b-a));return f*f*(3-2*f)
def mix(a,b,t):return a+(np.asarray(b)-a)*np.asarray(t)[...,None]
def G(x):return exp(-x*x)
def sample(x,y):
    x=clip(np.asarray(x)-.5,0,art.shape[1]-1.001);y=clip(np.asarray(y)-.5,0,art.shape[0]-1.001)
    i=x.astype(int);j=y.astype(int);u=x-i;v=y-j
    return mix(mix(art[j,i],art[j,i+1],u),mix(art[j+1,i],art[j+1,i+1],u),v)
def read():
    global art
    im=bpy.data.images.load(os.path.abspath('pepper.png'),check_existing=False)
    art=np.array(im.pixels[:],dtype='f').reshape(im.size[1],im.size[0],4)[::-1,:,:3].copy()*255
    bpy.data.images.remove(im)
def spectrum(x):
    return (.43*sin(x)+.27*sin(x*2.13+.32)+.21*cos(x*4.13+.75)+.09*sin(8.86*x+.71))
def cloth(t,X,N,ao,a,b,kind):
    x,y,z=X.T;u=abs(x);nx,ny,nz=N.T
    # peach light and cool reflected sky in the black, amber occlusion in pale fleece
    light=clip(-.475*nx-.492*ny+.728*nz,-1,1)
    dusk=sat(.45-.58*light)
    shine=sat(light)**5
    brush=spectrum(.54*x+.18*y+.08*z+sin(z*.052+y*.024)*1.3+1.9*sin(.073*x+.032*z)+1.5*cos(.12*y+.09*x))
    grain=spectrum(.82*x+.29*y-.51*z+sin(y*.26)*4+sin(z*.38+x*.145)*3)
    warm=np.array([1,.87,.68])
    dark=np.array([53,38,39])+np.outer(14*light+10*nz+13*shine+brush*5,[.84,.91,1.07])
    amber=np.array([238,197,153])+np.outer(20*light+20*nz+10*shine+brush*7,[.49,1,1.27])
    factor=1
    if t in ['body','flankL','flankR','neck','jaw']:
        # the saddle runs around both sides, down into the tips of the locks
        sx=interp(y,[-410,-330,-250,-158,-65,45,148,239,335,450],[678,693,740,803,875,950,1013,1080,1134,1172])
        sy=interp(z,[359,410,465,544,640,710,752,794],[658,636,598,545,477,419,395,380])
        sy=np.maximum(sy,interp(sx,[673,757,865,927,966,1010,1050,1090,1168],[491,448,407,395,405,388,388,409,484]))
        sy=np.minimum(sy,interp(sx,[670,730,810,895,940,980,1020,1120,1175],[578,623,635,640,612,628,638,617,550]))
        side=sample(sx,sy)
        side+=np.outer(7*G((sx-795)/128)*G((sy-509)/125),[1,.88,.85])
        side=mix(side,dark,ramp(side[:,0],87,130)*ramp(y,40,-10))
        side=mix(side,dark,ramp(z,681,744)*ramp(y,46,-83))
        # chest and rump
        chx=interp(x,[-198,-120,-52,0,55,112,203],[162,206,244,282,332,367,408])
        chy=interp(z,[360,400,525,645,710],[634,613,562,489,466])
        chx+=10*sin((z-525)/44)
        chest=sample(chx,chy)
        # harmonise chest centre and remove the hanging bell's shadow from under the wool
        chest=mix(chest,sample(247+x*.35,clip(chy+34,516,592)),ramp(abs(chx-306),58,36)*ramp(chy,548,530))
        chest=mix(chest,dark,ramp(chest[:,0],93,138))
        chest+=np.outer(14*G((u-89)/65)*G((z-540)/118),[1,.91,.85])
        side=mix(side,chest,ramp(y,-190,-328)*ramp(u,193,98))
        rux=1498+x*.72
        ruy=interp(z,[382,460,559,690,755],[639,607,545,471,443])
        rump=sample(rux,np.maximum(ruy,492-G(x/75)*(-14)))
        side=mix(side,rump,ramp(y,275,414)*ramp(u,206,105))
        # carry the charcoal over the bottom curl
        # Cream belly curl grows forwards of the hind legs.
        lower=ramp(z-.22*y,468,384)*ramp(y,158,98)*ramp(y,31,52)
        tip=sample(clip(962+y*.46+(z-403)*.17,968,1040),clip(604-(z-417)*.48,515,637))
        tip+=np.outer(9*G((y-61)/22)+6*brush,[.5,.87,1.12])
        side=mix(side,tip,lower)
        # Colour boundary curves around a last pointed lock
        wave=33+.52*(481-z)+14*sin(z*.044)+1.5*brush
        shade=G((y-wave)/37)
        drop=sample(clip(843+y*.53,837,925),clip(587-(z-420)*.63,500,633))
        drop+=np.outer(9*G((y-wave+11)/15),[1,.82,.73])
        side=mix(side,drop,ramp(z,495,457)*ramp(y-wave,12,-4)*ramp(y,-70,-5))
        side-=np.outer(21*shade*ramp(z,513,467),[1,.96,.92])
        # Blend the reflected light under the collar into the back.
        ruffle=sample(1498+x*.37+sin(z*.033)*12,clip(237-(z-800)*.7,197,277))
        side=mix(side,mix(dark,ruffle,.58),ramp(z,591,716)*ramp(y,28,-72))
        # shaping light over the tips and shadow under the belly
        side*=1.+(.115*light+.10*nz-.17*ramp(z,497,343))[:,None]
        # The crown of the cream locks picks up golden light, especially
        # where it curves down and around the haunch
        side+=np.outer(12*G((y-295)/74)*G((z-660)/43)-11*G((y-333)/53)*G((z-576)/27),[.71,1,.85])
        side+=np.outer(10*G((y+100)/162)*G((z-587)/105)*ramp(u,105,177),[1,.81,.64])
        side+=np.outer(brush*4+shine*8,[1,.93,.88])
        # neck ruff
        px=1499+x*.30+sin(z*.033)*12
        wool=sample(px,clip(237-(z-800)*.7,197,277))
        ruff=mix(dark,wool,.6+light*.12)
        if t=='neck':side=ruff
        if t=='jaw':side=mix(ruff,amber,ramp(y,-529,-618))
        c=side
        if t=='neck':
            # echo the locks of the cheek as a dark ruff under the jaw
            f=.090*x+.051*y+1.20*sin(.042*z+.019*y)+.15*sin(.094*z)
            c+=np.outer((7*sin(f)-5*cos(2.26*f)+3*spectrum(f*3.6))*ramp(z,738,806)-14*G((z-846)/15),[1,.87,.82])
        if t in ['body','flankL','flankR']:
            strand=G((z-483)/126)*G((y+282)/196)*ramp(u,155,87)
            c+=np.outer((3+8*spectrum(.078*x+3*sin(z*.035)))*strand,[1,.87,.81])
    elif t=='face':
        # Wrap the fur around both temples. The blaze and the socket share a
        # feathered edge, with the darker eye folds painted above this layer.
        right=x>0
        h=b-2.1*ramp(a,25,78)*G((b-217)/37)
        side=sample(1498+x*.49,clip(h+10,136,292))
        side=mix(dark,side,.65*ramp(y,-544,-289))
        side+=np.outer((6+9*G((z-881)/27))*G((u-114)/31)*G((y+541)/54),[1,.87,.75])
        face=sample(301+np.where(right,a,-a),clip(h,256,318))
        face=mix(side,face,ramp(a,76,52)*.98+.02)
        face=mix(face,side,ramp(a,27,47)*ramp(h,267,251))
        face+=np.outer(6*G((a-31)/17)*G((h-270)/10),[1,.31,.12])
        # Roll light from the muzzle up the white bridge, under the curl
        fringe=G((x+25)/49)*ramp(z,958,1048)
        w=interp(h,[128,155,185,216,234,244,250,258],[11,15,17,15,18,22,25,32])
        blaze=w-abs(a-np.sign(x)*(1+6*G((h-162)/36)))
        blaze+=.51*spectrum(.51*h+.05*x)+.34*sin(h*.81+.07*x)
        ivory=np.array([246,224,196])+np.outer(7*light+7*nz+4*brush-28*fringe-7*G((a-16)/9),[.62,.92,1.05])
        fur=mix(side,ivory,ramp(blaze,-2.6,2.5)*ramp(h,127,158))
        # Nut brown mask, soft edge under the eye. One brow lifted.
        xeye=.483*u+.206*np.maximum(0,y+587)
        X=(xeye-45.4)/24.5
        heye=226.5-.622*(z-954)+.04*(u-83)
        h0=226.3-2.86*X-.3*X*X
        Y=heye-h0
        browlift=np.where(right,4.8,-.75)
        socket=(X/1.47)**2+((Y+7)/38)**2
        pad=np.array([107,69,53])+np.outer(59*G((Y-16)/12)*G(X/1.29)+11*G(X/.89)+5*brush,[1,.91,.78])
        pad+=np.outer(12*light+6*shine-12*G((X+1)/.5),[1,.86,.8])
        skin=mix(fur,pad,ramp(socket,1.25,.76)*ramp(blaze,1,-5))
        # Fold of the upper eyelid, follow the arc of the eyeball
        arc=sqrt(sat(1-X*X))
        top=-(11.2+browlift*.39)*arc + 1.65*X**2+1.4*X
        bottom=17.4*arc+1.65*X**2+1.4*X
        eyelid=Y-top
        fold=Y+22.5+browlift*.93-X**2*12.8
        ball=ramp(abs(X),1.15,.89)
        skin+=np.outer((43*G((eyelid+5.4)/5.7)-35*G(fold/2.65)-14*G(fold/6))*ball*G(X/1.1),[1,.94,.84])
        # rim light beneath lower lid, thicker brown shadow on upper lid
        dist=np.maximum(abs(X)*25-25,np.maximum(-eyelid,Y-bottom))
        skin+=np.outer((24*G((dist-4.5)/2.6)-21*G((dist-2)/2.1))*ramp(Y,-6,9)*ball,[1,.9,.72])
        skin=mix(skin,[74,37,23],ramp(dist,3.25,-.4))
        skin=mix(skin,[58,30,21],ramp(eyelid,-3.6,-1.3)*ramp(Y,3,-.3)*ramp(abs(X),1.076,1))
        # darken the top of the sclera under the lid. Amber ring around
        # horizontal pupil with two reflections from the sky
        eye=np.array([238,200,138])+np.outer(11*G(X/.9)-51*G(eyelid/7)-31*X**2,[.92,1,.85])
        ex=xeye-42.4
        ey=heye-227.2+1.8*X
        rad=np.hypot(ex/18.5,(ey+.7)/18.25)
        iris=mix(np.array([115,52,16]),[255,169,40],ramp(ey,-12.5,10))
        iris+=np.outer((17*spectrum(arctan2(ey,ex)*13.)+9*spectrum(arctan2(ey,ex)*34.))*G((rad-.68)/.27)+G((rad-.74)/.17)*20,[.78,.98,.76])
        iris=mix(iris,[102,46,15],ramp(rad,.79,.95))
        iris=mix(iris,[67,28,14],ramp(rad,.94,1.03))
        eye=mix(eye,iris,ramp(rad,1.073,.99))
        pupil=(ex/13.0)**4+(ey/5.35)**2
        eye=mix(eye,[47,21,15],ramp(pupil,1.38,.71))
        eye+=np.outer(G((ey+5.6)/4)*G(ex/12)*28-36*G(eyelid/5),[1,.89,1.20])
        # light strikes both eyes from the same direction
        spark=ex+np.sign(x)*6.9
        turn=ex-np.sign(x)*8.9
        eye+=np.outer(117*G(spark/4.5)*G((ey+4.2)/4.3)+59*G(turn/3)*G((ey-5)/2.8),[1,1,.98])
        eye=mix(eye,[255,253,237],ramp((spark/3.35)**2+((ey+4.2)/3.2)**2,1.34,.57))
        eye=mix(eye,[255,231,159],ramp((turn/1.85)**2+((ey-5)/1.84)**2,1.24,.6))
        skin=mix(skin,eye,ramp(dist,.07,-1.83))
        # Soft curved brow tapering at the temples
        by=Y+34.1+1.67*browlift-(11.8+browlift*.30)*X**2+1.4*X
        br=np.hypot(by,np.maximum(abs(X+.045)-.67,0)*24)
        thick=(5.85-2.1*X)
        skin-=np.outer(G((by-4)/7.4)*G((X+.04)/.93)*21,[.89,.78,.76])
        brow=np.array([44,27,26])+np.outer(G((by+1.3)/2.72)*32*G((X+.06)/.77)+6*brush,[1,.79,.72])
        skin=mix(skin,brow,ramp(br-thick,2.1,-1.1))
        skin=mix(fur,skin,ramp(y,-481,-535))
        # the nose, lips and chin from the original drawing
        bd=interp(h,[235,248,273,298,322],[76,78,79,62,42])
        across=ramp(a,bd+9,bd-10)*ramp(y,-464,-524)
        muzzle=mix(side,face,across)
        c=mix(skin,muzzle,ramp(h,248+6*ramp(a,15,40),258+11*ramp(a,15,40)))
        for fx,fy,size in [(17.4,275,1.36),(22.7,272.5,1.13),(24.4,277.2,.93),(28,270,.75)]:
            ds=((a-fx)/size)**2+((h-fy+(1.2 if fx<23 else .4)*np.sign(x))/size)**2
            c-=np.outer(ramp(ds,2,.06)*52,[.69,1,.85])
        # small plane of light against the edge of the lower lid
        c+=np.outer(8*G((Y-19.2)/3)*G((X+.14)/.44)*ramp(y,-501,-551),[1,.77,.64])
        # throw form shadow just under the cheek
        c-=np.outer(10*G((u-95)/34)*G((z-853)/15)*G((y+547)/75),[1,.91,.85])
        c+=np.outer(brush*2+light*5+shine*4-13*fringe,[1,.94,.85])
        c-=np.outer(12*G((z-998)/25)*G((x+57)/61)*ramp(y,-511,-565),[1,.87,.74])
    elif t=='mane':
        # Lock curling from ear to cheek
        L=clip((y+397)/149,0,1)
        mid=912-29*sin(pi*L)
        sx=interp(L,[0,.3,.55,.8,1],[776,797,824,847,864])
        c=sample(sx,clip(309-(z-mid)*.39,287,328))
        c=mix(dark,c,.48)
        c+=np.outer(9*light+12*G((z-mid-15)/19)+5*spectrum(.31*(z-mid)),[1,.85,.78])
    elif t=='crest':
        # broad bands following the sweep of the forelock
        A=clip(a,0,6)
        v=clip(b,-1,1)
        sx=interp(A,[0,1,2,3,4,5,6],[290,283,260,226,192,172,161])
        mid=interp(A,[0,1,2,3,4,5,6],[119,134,149,162,169,162,151])
        size=interp(A,[0,1,2,3,4,5,6],[9,20,38,34,22,12,5])
        c=sample(sx,mid-v*size)
        c=mix(c,dark,ramp(ny,.15,1)*.7)
        c=mix(c,dark,ramp(A,1.2,0.))
        c+=np.outer(14*G((b-.01)/.48)*G((a-2.67)/1.5)-11*G((b+.78)/.16)*G((a-3.48)/2.1),[1,.87,.73])
        c+=np.outer(12*G((b-.28)/.28)-11*G((b+.57)/.21)+6*G((b-.76)/.13),[1,.91,.86])
        c+=np.outer(light*10+shine*13+8*spectrum(b*19+a*.7)+brush*3,[.9,.86,1])
    elif t.startswith('horn'):
        along=a/(7 if t=='hornR' else 5)
        # use a varying ring spacing on each horn
        r=along*(10.2 if t=='hornR' else 5.6)-along*along*1.8+.08*nx+.048*sin(6*nz+3*ny)
        f=r%1
        col=mix(np.array([141,69,31]),[247,173,88],sat(.22+.46*nz-.14*nx-.29*ny+.2))
        col=mix(col,[129,60,25],ramp(along,.13,-.04)*.51)
        bands=-45*G(f/.052)-34*G((1-f)/.06)+28*G((f-.14)/.074)+15*sin(f*pi)
        c=col+np.outer(bands+shine*31+brush*6+4*spectrum(100*r),[.79,.92,.77])
        c+=np.outer(G((nz-.69)/.12)*ramp(-ny,-.1,.75)*46,[.55,.84,1])
        c=mix(dark-2,c,ramp(a,-.31,-.095))
        c+=np.outer(28*G((a-.025)/.065)+18*G((a+.14)/.035)-16*G((a+.064)/.052),[1,.82,.46])
    elif t.startswith('ear'):
        if t.endswith('L'):
            # 'a' is distance to the tip and b height
            sy=interp(a,[0,1,2,3,4,5],[201,201,198,186,167,152])
            sx=interp(a,[0,1,2,3,4,5],[193,173,133,94,73,60])
            e=sample(sx,sy-b*interp(a,[0,1,2,3,4,5],[14,19,30,32,15,5]))
            c=mix(dark,e,ramp(-ny,-.30,.28)*ramp(a,.18,1.26)*ramp(abs(b),1,.77))
            c=mix(c,[194,83,53],ramp(-ny,-.1,.24)*ramp(a,.6,1.6)*ramp(abs(b),.9,.48)*ramp(a,4.8,4.1)*.62)
            # shadow from rolled inner rim, pink reflected light
            edge=np.hypot(.88*b,(a-2.38)*.355)
            wall=ramp(-ny,-.14,.38)*ramp(a,.61,1.25)
            e=mix(np.array([110,43,36]),[234,114,79],ramp(-b,-.72,.70)*.7+.26*G((a-3.3)/1.31))
            e+=np.outer(-25*G((a-1.4)/.62)*G(b/.38)-24*G((edge-.67)/.13)+4*brush,[1,.94,.85])
            c=mix(dark,e,wall*ramp(edge,.781,.66))
            c+=np.outer((27*G((edge-.837)/.09)+11*G((b+.36)/.17))*ramp(a,.76,2.3),[1,.8,.67])
        else:
            sy=interp(a,[0,1,2,3,4,5,6],[173,196,221,248,271,294,307])
            sx=interp(a,[0,1,2,3,4,5,6],[385,400,413,428,432,429,426])
            c=sample(sx+b*interp(a,[0,1,2,3,4,5,6],[5,9,18,23,24,16,6]),sy)
            c=mix(c,dark,np.maximum(ramp(c[:,0],99,151),ramp(a,1.8,0)))
            c=mix(c,dark,ramp(ny,-.18,.6)*.8)
            c+=np.outer(20*G((b-.54)/.31)+22*G((a-2.24)/.8)-17*G((a-1.0)/.35)+11*G((b+.3)/.22)-10*G((b+.12)/.15),[1,.87,.8])
        if t.endswith('R'):
            edge=b-.17*sin(1.3*a)
            c+=np.outer(13*G((edge-.4)/.27)-13*G((edge+.26)/.27)-10*G((a-1.42)/.4)+5*spectrum(edge*19.),[1,.85,.72])
            # rose reflected in the underside, crease at the bend
            fold=b+.27*sin((a-2)*1.36)
            c=mix(c,[160,68,46],ramp(fold,-.56,-.93)*ramp(a,1.5,2.25)*ramp(a,5.1,3.06)*.81)
            c+=np.outer((18*G((a-2.12+b*.15)/.28)-21*G((a-2.8+b*.31)/.21))*ramp(-ny,-.2,.64),[1,.8,.76])
            c=mix(c,[173,79,49],ramp(b,-.42,-.86)*ramp(a,1.26,2.6)*ramp(a,5.38,3.84)*.78)
        c+=np.outer(brush*4+shine*11+light*9,[1,.87,.78])
    elif t=='beard':
        c=sample(clip(300+x*.27,293,312),clip(316+(793-z)*.41,315,365))
        c=mix(c,amber,.4)
        layer=x-19-15*cos((z-731)*.053)
        c+=np.outer(21*G((layer-6)/9)-25*G((layer+12)/7)+6*spectrum(layer*.55),[.68,1,1.1])
        c+=np.outer(17*light+shine*13+9*spectrum(x*.46+3*sin(z*.063)),[.72,1,1.2])
        c=mix(dark,c,np.maximum(ramp(y,-510,-576),ramp(z,816,776)))
        c=mix(c,dark,ramp(u,33,57)*ramp(z,775,816))
        c+=np.outer(16*G((x-5*sin(z*.06))/11)+6*spectrum(x*.26+.18*y+sin(z*.158)*.4),[.5,.8,1])
        c-=np.outer(G((z-791)/12)*27,[.72,.9,1])
    elif t=='tail':
        c=sample(1500+x*.38,clip(458-(z-741)*.64,411,464))
        c=mix(c,amber,.45)
        base=sample(1498+x*.72,np.maximum(interp(z,[382,460,559,690,755],[639,607,545,471,443]),492+G(x/75)*14))
        c=mix(base,c,ramp(z,692,745))
        c+=np.outer(17*G((x+.2*(z-738)-13)/17)-23*G((x+.18*(z-735)+20)/14)*ramp(z,705,800),[.52,.89,1.05])
        c+=np.outer((24*G((x-17)/14)-19*G((x+26)/13))*G((z-789)/57),[.65,.9,1])
        c+=np.outer(24*light+shine*14+8*spectrum(x*.37+sin(z*.053))+15*sin(.11*x+.9*sin(z*.044))*ramp(z,699,775),[.61,.94,1])
    elif t=='collar':
        r=b
        # burnished vermilion leather with two saddle-stitched seams
        d=np.minimum(r,1-r)
        c=np.array([191,44,30])+np.outer(34*light+17*nz+18*shine+brush*10+5*spectrum(1.21*x+.45*y),[1,.64,.45])
        c=mix(c,[81,25,23],ramp(d,.056,-.07)*.9)
        c+=np.outer(45*G((d-.047)/.021)-21*G((d-.146)/.027),[1,.88,.64])
        # irregular waxed stitches follow the cut edge
        e=((a*52+.5)%1)-.5
        c+=np.outer(4*grain,[1,.87,.72])
        def stitch(off=0):
            return ramp((e/.387)**4+((d-.155-off-e*.026)/.030)**2,1.6,.55)
        c=mix(c,[89,32,20],stitch(-.027)*.88)
        c=mix(c,[255,189,93],stitch()*.94)
        c+=np.outer(G((d-.17)/.013)*stitch()*43,[1,.86,.63])
        # chamfered brass buckle and the little oblong holes in the strap
        U=(a-.279)*13.8
        V=r-.50
        Q=abs(U)-.29;W=abs(V)-.265
        box=np.hypot(np.maximum(0,Q),np.maximum(0,W))+np.minimum(0,np.maximum(Q,W))-.105
        c*=1-.48*G((box+.009)/.105)[:,None]
        brass=np.array([215,131,52])+np.outer(42*sin(box*43)+25*light+26*sin(11*U+6*V)+16*grain,[.81,1,.85])
        brass+=np.outer(52*G((box+.008)/.034),[.74,.93,1])
        c=mix(c,brass,ramp(abs(box),.092,.037))
        for offset in [.03,-.78,-1.17]:
            dist=np.hypot(U-offset,V)
            c=mix(c,[239,117,50],ramp(dist,.111,.044))
            c=mix(c,[81,21,14],ramp(dist,.082,.032))
        pin=np.hypot(np.maximum(0,abs(U-.22)-.188),V)
        c=mix(c,np.array([142,70,32])+np.outer(140*G((V-.018)/.038),[1,.91,.58]),ramp(pin,.072,.027))
        for offset in [1.14,6.11]:
            dist=np.hypot(U-offset,V-.008)
            c=mix(c,[94,32,21],ramp(dist,.14,.094))
            c=mix(c,np.array([147,72,23])+np.outer(156*G((dist-.02)/.043)*G((V-.02)/.071),[1,.83,.45]),ramp(dist,.108,.070))
    elif t=='bell':
        # bronze with a horizon reflection, turned ridge and keyhole
        a=arctan2(x,-y-502)
        h=(z-621)/54
        v=h+.08*sin(a*2)
        c=np.array([163,85,34])+np.outer(39*light+40*nz+44*shine+8*brush-27*G((v+.36)/.21)+47*G((v+.76)/.23),[1,.89,.64])
        c+=np.outer(113*G((h-.15)/.052)-84*G((h-.028)/.054)+27*G((h-.24)/.06),[1,.88,.64])
        c=mix(c,[63,29,11],np.maximum(ramp((x/12)**2+((h+.33)/.22)**2,1.21,.77),ramp(abs(x),5,3)*ramp(h,-.28,-.45)))
        c+=np.outer(35*G((h+.66)/.10)*G((u-30)/14)+42*G((h-.42)/.15)*G((x+16)/23)-23*G((h+.18)/.25)*G((x-36)/10),[1,.92,.67])
        c+=np.outer(G((x+13)/10)*G((h-.495)/.166)*143+G((x-30)/6)*G((h-.39)/.22)*47,[1,1,1])
        c=mix(c,np.array([172,88,27])+np.outer(75*light+43*shine,[1,.88,.59]),ramp(z,659,680))
        # Stitches continue across the bail tab. Shaded recess and brass clasp.
        r=(z-685-u*.07)/65
        d=np.minimum(r,1-r)
        tab=np.array([191,44,30])+np.outer(34*light+17*nz+18*shine+brush*10+5*spectrum(1.21*x+.45*y),[1,.64,.45])
        tab=mix(tab,[81,25,23],ramp(d,.056,-.07)*.9)
        tab+=np.outer(45*G((d-.047)/.021)-21*G((d-.146)/.027),[1,.88,.64])
        e=(x/17+.5)%1-.5
        tab=mix(tab,[253,187,85],ramp((e/.387)**4+((d-.155-e*.026)/.032)**2,1.6,.55)*.94)
        tab-=np.outer((G((u-13)/7)*47+G(u/23)*23)*ramp(z,738,718),[1,.72,.61])
        tab+=np.outer(G((np.hypot(x,z-713)-17)/4)*ramp(z,690,713)*65,[1,.91,.68])
        mount=np.hypot(x,np.maximum(0,z-712))
        c=mix(c,tab,ramp(mount,8,15)*ramp(z,671,687))
        c+=np.outer(G((x+5)/4.7)*ramp(z,667,690)*ramp(z,737,711)*85,[.87,.76,.6])
    elif t=='sole':c=dark*.57
    else:
        # pastern and parted hoof
        white=t.startswith('hind')
        y0=interp(z,[0,75,160,240,292,380,420],[280,306,317,329,326,252,252] if white else [-200,-171,-157,-154,-169,-165,-165])
        d=u-104.
        phi=arctan2(d,y0-y)
        q=sin(phi)
        stripe=spectrum(phi*12+sin(z*.049+2*phi))
        if white:
            fur=sample(1432+q*17,clip(814-z*.47+30,631,805))
        else:
            fur=sample(232+q*17,clip(817-z*.45+29,640,796))
        fur=mix(fur,amber if white else dark,.32)
        fur+=np.outer(20*light+5*stripe+4*brush-32*G((z-79)/25)+11*G((z-302)/25),[.72,.78,.87])
        knee=G((z-303)/29)*G((d-4)/32)*ramp(cos(phi)*(-1 if white else 1),0,1)
        fur+=np.outer(18*knee-16*G((z-264)/21)+10*G((z-116)/24),[1,.86,.71])
        fur*=1-.33*ramp(z,305,430)[:,None]
        h=z-(73+7*cos(phi)-7*sin(phi*3.5)**2)
        hoof=np.array([73,49,43])+np.outer(22*light+17*nz+16*shine+9*stripe+4*brush,[1,.94,.9])
        crease=ramp(cos(phi),.35,.78)*G(d/(6+(65-z)*.07))
        hoof*=1-(.75*crease+.49*ramp(z,17,0)+.34*ramp(h,-13,0))[:,None]
        hoof+=np.outer(G((abs(d)-15)/6)*G((z-37)/31)*24+G((z-11)/3)*17,[1,.83,.64])
        hoof+=np.outer(14*G((z-47)/13)*ramp(-ny,0,.8)*G((abs(d)-31)/22),[1,.89,.82])
        c=mix(hoof,fur,ramp(h,-2,2))
        t0=interp(z,[330,383,408,443],[0,.08,.72,.94])
        if white:
            topcoat=sample(1498+x*.72,clip(624+(405-z)*.32,590,644))*.80
        else:
            topcoat=dark*.84
        c=mix(c,topcoat,t0)
        c+=np.outer((19*G((h-5)/4)-34*G(h/3)),[.76,.74,.7])
        c+=np.outer((11*G((z-305)/16)-8*G((z-271)/16)+6*stripe)*G((z-289)/67),[.78,.84,.76])
        c+=np.outer(22*G((z-45)/25)*G((abs(d)-29)/23)*ramp(-ny,-.15,.77),[1,.73,.52])
    if t in ('crest','face'):
        # Follow a curved hair line across the seam on the forehead
        u0=x+34
        circle=1-(u0/70)**2-((z-1065)/64)**2
        crest=G((x+1)/64)*ramp(y,-542,-581)*ramp(z,970,1012)
        curl=z-1015-.0053*(x+89)**2
        accent=G((curl+2)/9)*11+G((curl-24)/14)*17-12*G((curl+16)/13)+6*spectrum(.42*curl+x*.024)
        edge=dark-6+np.outer(accent+4*brush,[1,.81,.78])
        if t=='face':
            shade=G((circle+.06)/.29)*crest
            c-=np.outer(shade*55,[.87,.76,.69])
            c=mix(c,edge,ramp(circle,-.055,.067)*ramp(y,-530,-568)*ramp(x,-56,-22))
        else:
            c=mix(c,edge,ramp(x,-37,-4)*ramp(z,1065,1041)*.72)
    # Shared colours across the chin / jaw / beard and ear root seams
    if t in ('face','jaw','beard','neck'):
        strand=spectrum(.51*x+.23*y+sin(.09*z)+sin(.04*x+.09*z))
        width=41+8*ramp(z,789,821)+1.7*strand
        chin=sample(clip(301+x*.31,285,319),clip(306+(807-z)*.43,301,347))
        chin+=np.outer(9*light+8*strand-22*G((z-794)/16)-18*ramp(y,-611,-563),[.84,.87,1])
        mink=dark+np.outer(6*strand-6*G((z-843)/18),[1,.78,.74])
        base=mix(mink,chin,ramp(width-u,-9,8)*ramp(y,-543,-591))
        if t=='beard':c=mix(c,base,ramp(z,764,785))
        elif t=='face':c=mix(c,base,ramp(z,835+19*ramp(y,-632,-500),805+22*ramp(y,-632,-500)))
        elif t=='jaw':c=base
        else:c=mix(c,base,ramp(z,799,839)*ramp(y,-334,-444))
    if t in ('mane','face'):
        edge=ramp(y,-443,-397)*ramp(y,-245,-297)*ramp(u,94,124)*ramp(z,831,870)*ramp(z,977,946)
        curl=z-888-.00185*(y+327)**2
        trim=dark+np.outer(-9+10*light+12*G((curl-8)/14)-10*G((curl+15)/7)+7*spectrum(.29*curl+.035*y),[1,.83,.78])
        c=mix(c,trim,edge)
    if t=='face' or t.startswith('ear'):
        join=dark+np.outer(4*brush-7*G((z-952)/36),[1,.86,.81])
        if t=='face':c=mix(c,join,ramp(y,-535,-492)*ramp(z,902,950)*ramp(u,89,123))
        else:c=mix(join,c,ramp(a,.27,1.84))
    if t in ('body','hindL','hindR','foreL','foreR','flankR','flankL'):
        # A lambent band under the fleece, crossing the leg seams
        pole=G((z-(414+11*cos(.051*x+.027*y)))/19)*ramp(abs(y-55),95,163)
        coat=mix(dark*.71,amber*.70,ramp(y,80,180))
        c=mix(c,coat,pole*.69)
    if t in ('face','mane') or t.startswith('horn'):
        # warm cast shadow where horn grows from skull
        depth=G((u-63)/54)*G((y+437)/80)*G((z-1104)/31)
        c-=np.outer(14*depth,[1,.91,.79])
    if t in ('body','flankR','flankL','neck'):
        # shade of the throat below the rolled edge of the strap
        edge=z-.345*(y+269)-725
        c-=np.outer(11*G((edge+12)/18)*ramp(y,22,-95),[1,.88,.77])
    c*=1-ao[:,None]*np.array([.71,.82,.83])
    # warm darks, ultramarine bounce
    c+=np.outer(ramp(c[:,0],113,29),[2,4,10])
    c+=np.outer(5*shine+1.2*brush+3.6*grain,[1,.91,.84])
    return c
def params():
    maps=defaultdict(dict)
    for k,row in enumerate(S.H):
        values=[[0,24,47,62,79],[0,23,43,52,70,79,90],[0,24,43,51,70,83,95],[0,20,39,46,65,76,88],
                [0,20,31,41,62,78,89],[0,20,30,45,63,77,94],[0,18,33,48,63,78,90],[0,20,36,50,64,78,92],[0,21,36,52,66,77,94]][k]
        for j,v in enumerate(row):
            x,y,z=S.P(v);j=min(j,len(row)-j)
            a=values[j] if j<len(values) else 96+j*3
            if k in (1,2,3):
                a+=interp(j,[0,1,2,3,4,5],[0,0,5,8,6,0])*ramp(z,916,878)
            b=interp(z,[790,832,854,889,916,954,1000,1055,1106],[320,297,283,263,249,226,192,151,122])
            # level the eye line over the rising contour
            b+=ramp(z,890,946)*ramp(z,1030,984)*interp(j,[1,2,3,4,5,6],[0,-1,-2,2,7,9])
            maps['face'][v]=(a,b)
    for k,row in enumerate(S.N):
        for j,v in enumerate(row):maps['collar'][v]=(j/16,[-.4,-.12,0,1,1.13,1.3,1.5][k])
    for t,start,n in [('earR',880,5),('earL',921,4),('crest',1039,5)]:
        for k in range(n):
            num=(12 if k==0 else 6) if t=='crest' else 8
            for j in range(num):maps[t][start+j]=(k+1,-cos(j*2*pi/num))
            start+=num
        maps[t][start]=(n+1,0.)
    for t in ['hornL','hornR']:
        for i,(k,f) in S.attrib[t].items():maps[t][i]=(k,f)
    return maps
def paint(obj,original,tags):
    read()
    geo=bake.surface_bake(obj,obj.data,samples=94)
    mesh=obj.data
    uv=(np.array([l.uv[:] for l in mesh.uv_layers.active.data])*[1024,-1024]+[0,1024]).reshape(-1,3,2)
    ids=np.array([original[l.vertex_index] for l in mesh.loops]).reshape(-1,3)
    img=np.zeros((1024,1024,3),'f')
    attrs=np.zeros((1024,1024,2),'f');groups=np.full((1024,1024),-1,int)
    maps=params()
    for i,(pts,tri,attr) in enumerate(zip(uv,ids,mesh.attributes['cloth'].data)):
        lo=np.floor(pts.min(0)).astype(int);hi=np.ceil(pts.max(0)).astype(int)
        yy,xx=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]]
        mat=np.c_[pts,np.ones(3)]
        w=np.stack([xx+.5,yy+.5,np.ones_like(xx)],-1)@np.linalg.inv(mat)
        ok=(w.min(-1)>=0);xx=xx[ok];yy=yy[ok]
        t=tags[attr.value]
        p=np.array([maps[t].get(j,(116,135) if t=='face' else (-.55,0) if t.startswith('horn') else (0,0)) for j in tri],float)
        if t=='collar' and np.ptp(p[:,0])>.5:p[p[:,0]<.5,0]+=1
        attrs[yy,xx]=w[ok]@p
        groups[yy,xx]=attr.value
    for i,t in enumerate(tags):
        q=groups==i
        a=geo[q];x,y=attrs[q].T
        norm=a[:,3:6]
        norm/=np.maximum(.001,np.linalg.norm(norm,axis=1,keepdims=True))
        img[q]=cloth(t,a[:,:3]*1000,norm,a[:,6],x,y,i)
    mask=groups>=0
    wash_edges(img,groups,mesh,uv,ids,tags)
    img[~mask]=[113,72,54]
    mat=bake.material(obj,bake.expand(img,mask,12))
    mat.name='body'
    return mat

def wash_edges(img,groups,mesh,uv,ids,tags):
    """Match the two paint recipes at the same point along a shared contour.
    Let the correction fall away across a few texels on either side."""
    seam=defaultdict(list)
    for tri,coords,t in zip(ids,uv,mesh.attributes['cloth'].data):
        for k in range(3):
            a,b=tri[k-1],tri[k]
            p,q=coords[k-1],coords[k]
            if a>b:a,b=b,a;p,q=q,p
            seam[a,b].append((p,q,t.value))
    adjust=np.zeros_like(img)
    counts=np.zeros(img.shape[:2],'f')
    # Sample on the cut line after a small temporary dilation
    mask=groups>=0
    source=bake.expand(img.copy(),mask.copy(),4)
    from packing import sample as at
    for e,both in seam.items():
        (p,q,t),(u,v,f)=both
        if t==f:continue
        kinds={tags[t],tags[f]}
        if kinds & {'sole','bell','collar'}:continue
        radius=7 if kinds & {'tail','neck','body'} else 4.8
        for x0,x1,m,y0,y1 in [(p,q,t,u,v),(u,v,f,p,q)]:
            lo=np.maximum(0,np.floor(np.minimum(x0,x1)-radius).astype(int))
            hi=np.minimum(1024,np.ceil(np.maximum(x0,x1)+radius).astype(int))
            yy,xx=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]]
            ok=groups[yy,xx]==m
            yy=yy[ok];xx=xx[ok]
            xy=np.c_[xx,yy]+.5
            d=x1-x0
            h=clip((xy-x0)@d/(d@d),0,1)
            src=x0+d*h[:,None]
            dst=y0+(y1-y0)*h[:,None]
            w=ramp(np.linalg.norm(xy-src,axis=1),radius,.54)
            shift=(at(source,*dst.T)-at(source,*src.T))*.50
            adjust[yy,xx]+=w[:,None]*shift
            counts[yy,xx]+=w
    img+=adjust/np.maximum(1,counts[:,:,None])
