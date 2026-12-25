"""Raster paint and vertex visibility bake. Values below are in paper/sRGB space."""
from sculpt import *
import os,bpy
from mathutils.bvhtree import BVHTree
def clip(x):return np.clip(x,0,1)
def step(a,b,x):
    t=clip((x-a)/(b-a));return t*t*(3-2*t)
def gauss(x):return np.exp(-x*x)
def image(name):
    im=bpy.data.images.load(os.path.abspath(name+'.png'))
    a=np.empty(im.size[0]*im.size[1]*4,'f')
    im.pixels.foreach_get(a)
    return 255*a.reshape(im.size[1],im.size[0],4)[::-1,:,1]
def sample(im,x,y):
    return im[np.clip(y.astype(int),0,len(im)-1),np.clip(x.astype(int),0,im.shape[1]-1)]
grid=np.random.default_rng(80).uniform(-1,1,(512,512))
def noise(x,y):
    i=np.floor(x).astype(int);j=np.floor(y).astype(int);r=x-i;s=y-j
    return mix(mix(grid[i%512,j%512],grid[(i+1)%512,j%512],r),mix(grid[i%512,(j+1)%512],grid[(i+1)%512,(j+1)%512],r),s)
def brush(t,h):
    # Broken load on a broad, dragged brush
    t=t+.0027*noise(t*92,h*23)+.0035*noise(t*53,h*11)
    load=noise(t*47,h*11); g=noise(t*119,h*18)
    return 19*load+12*g+9*noise(t*260,h*33)+13*noise(t*430,h*160)+16*step(.3,.55,load)
def wind(a):return (a+pi)%(2*pi)-pi
def cordbraid(ph):
    r=wind(ph)
    return 113+52*np.cos(r)+27*np.sin(r)-43*step(2.1,3,abs(r))+39*gauss((r-.6)/.53)+14*np.cos(5*r)
def line(x,y,pts,w):
    out=0
    for (a,b),(c,d) in zip(pts,pts[1:]):
        dx=c-a;dy=d-b
        t=clip(((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy))
        dist=np.hypot(x-a-dx*t,y-b-dy*t)
        out=np.maximum(out,step(w,w*.42,dist))
    return out
def visibility(ms):
    V=[];F=[]
    for m in ms:
        F.extend(m.FT+len(V));V.extend([p.co[:] for p in m.ob.data.vertices])
    tree=BVHTree.FromPolygons(V,F,all_triangles=True)
    N=108;t=np.arange(N);z=1-(t+.5)*2/N;h=np.sqrt(1-z*z)
    dirs=np.stack([h*np.cos(2.4*t),h*np.sin(2.4*t),z],axis=1)
    for m in ms:
        vis=[]
        for p in m.ob.data.vertices:
            d=dirs@p.normal;vals=0
            origin=p.co+p.normal*.003
            for i in np.nonzero(d>0)[0]:
                _,_,_,l=tree.ray_cast(origin,dirs[i],.34)
                if l is not None:vals+=d[i]*(1-l/.34)**1.4
            vis.append(clip(1-vals*4/N))
        m.ao=np.array(vis)
def surface(m,tag,face,w):
    tri=m.FT[face];idx=m.ids[tri]
    def interp(a):return np.einsum('ij,ijk->ik',w,a)
    P=interp(m.P[idx]);x,y,z=P.T
    # Other than the knot, mechanical components are evaluated in their local frames.
    A=interp(m.info[idx]);u,l,h,s=A.T
    Q=interp(m.pos[tri]);Xw,Yw,Zw=Q.T
    n=interp(m.normal[tri]);n/=np.maximum(.001,np.linalg.norm(n,axis=1)[:,None])
    faceN=m.normface[face]
    n=.78*n+.22*faceN
    nx,ny,nz=n.T
    ao=np.einsum('ij,ij->i',w,m.ao[tri])
    light=n@unit(v(-.61,.40,.9))
    angle=np.arctan2(u,l)
    # deliberate paint steps, with feathering at the terminator
    g=Xw+Yw*.74
    grain=noise(g*415+Zw*106,Zw*353-Yw*296)
    drag=brush(g+.12*Zw,Zw)
    chalk=step(.16,.41,noise(g*28,Zw*15)+.45*grain)
    val=168+45*light+22*step(.03,.27,light+drag*.004)+drag*.7
    edge=step(.56,.9,abs(nx)+.32*nz+.004*drag)
    rim=1.
    shadow=1.
    if tag in ['dress','neck']:
        width=np.interp(z,[.45,.679,.85,1.02,1.11,1.23,1.31,1.41,1.45,1.50,1.57],
                        [197,192,165,120,117,148,152,172,158,56,52])*.001
        cx=x/width
        row=np.interp(z,[.47,.61,.78,.88,1.05,1.13,1.32,1.411,1.46,1.485],[1160,988,815,666,474,392,238,124,51,0])
        wid=np.interp(row,[0,52,99,249,382,461,565,720,802,987,1150],[63,170,193,159,117,116,161,191,214,239,238])
        front=sample(linen,333+wid*cx,row)
        back=sample(linen,937-wid*cx,row)
        ref=mix(back,front,step(-.32,.27,l))
        fold=brush(.14*angle-.34*z+.22*x,z)
        under=1-step(.56,.74,z-.049*np.cos(7*angle))
        val=ref*1.14-13+27*light+fold*.69-42*under
        val-=71*step(.70,1.,abs(u))*step(1.46,1.26,z)
        if tag=='neck':
            val=151+light*58+drag*.45+36*gauss((abs(x)-.028-(z-1.48)*.13)/.009)-44*gauss(x/.02)
            val-=61*step(1.5,1.558,z)
        edge=step(.69,.952,abs(u)+fold*.004)*.99+step(.72,.9,nz+drag*.004)
        if tag=='dress':edge+=step(1.423,1.455,z)*step(.076,.141,abs(x))*.8
    elif tag=='inside':
        val=120+17*light+drag*.58;rim=.15;shadow=.27
    elif tag in ['head','hair','wisp']:
        # Wet ink under the part, separate brush loads swept from the
        # temples and the nape along the curving cross sections of the hair.
        turninfo=interp(m.comb[idx])
        phase=np.arctan2(turninfo[:,0],turninfo[:,1])
        path=turninfo[:,2]
        sep=wind(phase+.143+.074*np.sin(10*path))
        t=abs(sep)
        arc=np.minimum(t,pi)
        phase+=.108*np.sin(10*path-.25)+.074*np.sin(17*path+2*phase)
        rolloff=step(.012,-.155,path)
        phase-=np.sign(sep)*(.14*np.sin(arc)*rolloff)
        lane=.094*phase
        teeth=noise(lane*370,path*18)
        loading=noise(lane*93,path*9)
        bloom=noise(lane*38,path*5)
        grain2=noise(lane*176,path*31)
        comb=14*teeth+11*grain2+18*loading+15*bloom
        field=wind(phase-.71*path)/(2*pi)
        # Mirror the long brush marks around a seam under the fall.
        material=sample(floss,28+abs(field*4%2-1)*1190,914-path*1850)
        paint=material*.91-20
        cap=paint+36*light+.62*comb+15*step(.08,.39,light)+9*step(.2,.43,path)
        cap+=5*np.sin(12*phase+1.3*np.sin(3*phase+path*7)) + 6*np.cos(26*phase+.77*np.sin(path*11))
        # Unequal, tapered, overlapping ribbons of glint and shade.
        for n0,arc0 in enumerate([-.18,.32,.87,1.32,1.97,2.31,2.84,-2.86,-2.22,-1.6,-1.22,-.71]):
            slide=wind(phase-arc0-.086*np.sin(13*path+n0*2.73))
            width=.086+.043*np.cos(15*path+n0*.85)+.027*loading
            load=.75+.24*np.sin(14*path+n0)+.19*bloom
            cap-=.53*load*(57*gauss(slide/width)+16*gauss((slide+.067)/.159))
            cap+=.62*load*(28*gauss((slide-.16)/.14)+27*gauss((slide-.125)/.044))
        cap-=74*gauss(sep/.058)*step(.108,-.054,path)
        cap+=28*gauss((t-.115)/.071)*step(.156,-.05,path)
        cap-=16*step(.17,.01,path)*step(1.65,2.44,t)
        cap-=18*gauss((path-.105)/.063)
        # Let the ink lighten across the hand-span where the hair forks.
        cap-=36*gauss((path-.111+.019*np.cos(phase*4))/.038)
        cap-=48*step(-.054,-.19,path)*step(1.3,2.87,t)
        cap-=39*gauss((path-.135-.034*np.sin(phase*2))/.073)*step(1.7,.23,t)
        cap-=24*gauss((path-.176+.04*np.sin(phase*3))/.08)*step(2.,2.75,t)
        cap+=26*gauss((path-.024+.013*np.cos(phase*5))/.035)
        cap=mix(cap,173+34*light+.45*comb,step(.27,.412,path)*.38)
        edge=np.maximum(step(.71,.99,nz+.08+comb*.004),step(.71,.994,abs(nx)+.035+comb*.004))
        edge*=.27+.57*step(-.53,.28,loading+teeth*.44+bloom*.63)
        val=cap;shadow=.76
        if tag=='head':
            row=np.interp(z,[1.533,1.542,1.582,1.622,1.636,1.68,1.703,1.763,1.80],[1125,1080,889,747,715,530,423,168,0])
            col=626+x*3890
            ref=sample(portrait,col,row)
            skin=ref*1.16-23+light*11+grain*5
            skin-=32*gauss((row-542)/16)*gauss((abs(col-626)-184)/128)
            skin-=21*gauss((row-879)/45)*gauss((col-626)/121)
            theta=np.arctan2(x,y)
            # Off-centre hairline with a soft return in front of the ear.
            arc=abs(theta+.124)
            hairline=np.interp(abs(theta),[0,.38,.60,.8,.97,1.1,1.26,1.41,1.68,2.2,2.59,pi],
                [1.748,1.752,1.743,1.724,1.694,1.677,1.658,1.64,1.629,1.606,1.59,1.571])
            hairline+=.005*np.sin(5*theta+.5)-.012*gauss(arc/.145)+.003*noise(x*156+z*61,z*82)
            q=z-hairline
            lock=x+.24*y+.008*np.sin(48*z)+.27*(z-1.709)
            base=122+62*light+brush(lock,z)*1.04+24*np.sin(lock*219)-34*step(1.711,1.57,z)
            skin-=44*gauss((q+.002)/.006)+17*gauss((q+.007)/.009)
            skin=mix(base,skin,step(.007,.065,y+grain*.006))
            # Front hair sweeps out of a low, asymmetric part and rounds the ears.
            front=step(.025,.085,y)*step(1.802,1.762,z)
            rad=abs(theta+.12)
            sweep=np.interp(rad,[0,.21,.37,.64,.83,1.,1.25,1.67],[141,125,127,178,244,341,502,617])
            temple=sample(portrait,626+np.clip(theta+.12,-1.73,1.73)*358,sweep-2840*q)
            cap=mix(cap,temple*1.26-52+18*light+comb*.49,front*.95)
            # Arching over the brow, the two forelocks comb backwards.
            bow=z-1.744-.04*(1-np.exp(-rad*4))+.067*rad**2
            bow+=.0013*teeth
            cap+=front*(29*gauss((bow-.011)/.008)-38*gauss((bow-.024)/.008))
            cap-=front*74*gauss((theta+.122+.24*(z-1.74))/.055)
            cap+=17*gauss((q-.009)/.012)
            cap-=17*step(.097,.014,y)*step(1.722,1.671,z)
            cap+=13*step(1.602,1.555,z)
            cap-=18*gauss((q-.003)/.005)
            f=step(-.005,.006,q+.002*teeth)
            val=mix(skin,cap,f)
            rim_skin=step(.56,.9,abs(nx)+.32*nz+.004*drag)*.91
            edge=mix(rim_skin,edge*.68,f)
            shadow=.44
            edge*=1-.56*step(1.71,1.61,z)*f
    elif tag in ['tail','tailbase']:
        base=tag.endswith('base')
        coord=.041*angle+h*.034+.005*np.sin(h*22+s)+.035*s
        a=brush(coord,h)
        flow=3*angle+.37*np.sin(h*39+s)+s*.72+.008*a
        if base:a=drag;flow=x*95+z*31
        trough=step(.43,.92,np.cos(flow))
        val=172+53*light+23*step(-.12,.36,light)+1.03*a+10*np.sin(3*flow)-48*trough
        val-=21+33*step(.1,-.3,light)
        val+=step(.55,.79,h)*26
        if base:val-=41
        edge=np.maximum(edge,step(.71,.92,abs(u)+a*.006)*.94 if not base else 0)
        edge=np.maximum(edge,step(.64,.96,nz+a*.005))
        # The thin grey reverse catches light transmitted through the cloth.
        reverse=step(.22,-.43,faceN[:,2]) if base else step(.42,-.23,l)
        reverse=np.maximum(reverse,step(116,31,val-(1-ao)*124))
        grey=131+14*light+.62*a+10*np.cos(flow)-13*trough+11*step(.36,.65,h)
        val=mix(val,grey,reverse)
        shadow=1-.80*reverse
    elif tag in ['sleeve','arm','leg']:
        leg=tag=='leg'
        streak=brush(angle*.052+.012*np.sin(h*21),h)
        if tag=='sleeve':
            val=181+45*light+streak*1.1-42*step(.5,.93,np.sin(5*angle+h*14))
            val-=92*step(.065,.16,h)*step(.01,-.44,nz)
            edge=np.maximum(edge,step(.57,.77,nz+drag*.006))
        else:
            val=172+42*light+25*step(-.08,.17,light+streak*.005)+streak*.74
            val+=22*gauss((angle-.22*np.sin(h*8))/.36)
            if leg:
                val-=85*step(.409,.59,h)+61*gauss((h-.018)/.057)
                val-=36*gauss((h-.385-.028*l)/.022)
                val+=29*gauss((h-.419)/.038)*l
                val-=35*gauss((angle+1.75)/1.0)
                # foreshortened toe and tendon strokes
                toes=step(-.123,-.184,h)*step(.2,.6,l)
                val-=toes*(83*step(.38,.99,np.cos(2*pi*(abs(x)-.024)/.016))+24)
                val-=35*gauss((h+.12)/.012)*step(.0,-.5,l)
            else:
                val-=71*step(.244,.135,h)+28*gauss((h-.328-.012*l)/.016)
                bleed=step(.475,.70,h+.024*np.sin(angle*5)+.0013*streak)
                val=mix(val,43+23*light+.69*streak,bleed)
            edge=step(.48,.76,u+.006*streak)+.57*step(-.8,-.96,u-.004*streak)
    elif tag in ['hand','digit']:
        val=34+39*light+drag*.76+16*nz
        val+=38*gauss((h-.091)/.016)+17*gauss((h-.174)/.016)
        if tag=='hand':
            val-=25*gauss((h-.065+u*.26)/.006)+18*gauss((h-.097-.27*u)/.006)
        edge=step(.67,.98,abs(nx)+nz*.28+drag*.004);rim=.65;shadow=.47
    elif tag=='rock':
        # Split shale. A few large oblique planes, with a ragged light
        # lip on the weather side and a cool, dense break beneath it.
        xx,yy,zz=(P@groove).T
        d=zz-.48*xx+.27*yy
        slope=brush(d,xx+yy)
        chips=noise(132*x+zz*43,yy*146+zz*124)
        drag2=brush(zz+.29*xx-.71*yy,xx-yy)
        fleck=noise(zz*51-xx*60+yy*28,(zz+xx+yy)*26)+slope*.017
        flat=faceN@unit(v(-.54,.15,.88))
        val=15+12*light+4*flat+5*nz+slope*.17+5*step(.27,.69,fleck)+4*chips
        # Individual bedding planes, chipped out at different depths.
        a=x+.53*y
        for j,(dx,dy,h0,shade,ridge) in enumerate([
            (-.39,.09,.089,10,45),(.31,-.23,.235,-13,35),(.58,.46,.158,16,67),
            (-.25,.14,.327,19,112),(.17,-.31,.422,24,153)]):
            across=xx*dx+yy*dy
            dep=zz-across-h0
            shear=xx*dy-yy*dx
            dry=brush(dep,shear)
            seam=dep+.009*noise(shear*29+3*j,dep*14)+.004*chips+.00012*dry
            mark=step(.067,.012,abs(seam))
            patch=noise(shear*11+j,across*15-3*j)+.012*drag2
            reach=step(-.46,.11,patch+.19*fleck)
            val+=reach*step(-.005,.007,seam)*(shade+dry*.29)
            val+=reach*mark*(.38*dry+14*step(.2,.5,fleck))
            val-=reach*gauss((seam+.013)/.008)*21
            val+=reach*gauss((seam-.007)/.009)*ridge*step(-.24,.54,patch+.018*dry+grain*.36)
        val+=14*step(.18,.87,flat)-6*step(.21,.015,zz)
        cut=zz+.55*yy-.23*xx+.005*chips+.004*slope/20
        band=step(.294,.305,cut)*step(.38,.37,cut)*step(.18,.04,yy)
        val+=band*(17+9*fleck)
        val+=step(.18,.04,yy)*gauss((cut-.374)/.006)*step(.08,.81,fleck+slope*.014)*104
        # Broken shadow planes at the foot of the block.
        flake=zz-.135-xx*.18+yy*.27+.014*fleck
        val+=step(-.012,.008,flake)*step(.122,.017,flake)*step(-.13,.04,xx)*(9+.31*drag2)
        val+=gauss(flake/.008)*step(.06,.62,fleck)*48
        val-=step(.26,.29,zz)*step(.36,.29,zz)*step(.1,.197,yy)*step(.035,.076,xx)*24
        val-=21*gauss((abs(xx)-.028)/.016)
        # A chipped skyline, with short, dry broken accents on hard arrises.
        edge=step(.70,.97,np.maximum(abs(nx)*.89+nz*.49,nz)+.0044*slope)
        edge*=step(-.25,.29,fleck+.47*light)*step(.112,.26,z)*step(.028,.046,abs(xx))
        edge*=.35+.65*step(-.13,.42,noise(xx*22+zz*47,yy*35+zz*17)+.33*fleck)
        chip=step(.78,.946,abs(nx)+.11*nx+.09*fleck)
        edge+=chip*step(-.11,.73,drag2*.042+chips*.33)*step(.041,.148,z)*.24
        rim=.92
        # Worn tally 17. Leave the cuts visible on the stone beside the groove.
        xx=x-.121+(.205-z)*.185+grain*.0016
        tally=line(xx,z+.025,[(-.104,.262),(-.077,.289),(-.082,.183)],.008)
        tally+=line(xx,z+.025,[(-.058,.284),(.011,.292),(-.035,.182)],.009)
        tally+=line(xx,z+.025,[(-.057,.225),(-.003,.236)],.006)
        tally+=line(xx,z+.025,[(-.111,.157),(-.033,.164)],.004)
        tally+=line(xx,z+.025,[(-.324,.235),(-.288,.3)],.005)
        tally+=line(xx,z+.025,[(-.312,.228),(-.278,.285)],.0035)
        val+=clip(tally)*step(.054,.145,y)*step(-1.08,-.33,fleck+grain*.62)*(184+slope)
    else:
        if tag=='cord':
            val=cordbraid(tau*h/.049+2*angle)*.83+12
        elif tag=='lash':
            q=np.arctan2(u,l)
            val=cordbraid(q*35+h*147)*.91-36*(abs(h)/.019)**2
        elif tag=='cuff':
            a=np.arctan2(l,u)
            track=h+.009*np.sin(a*2)
            val=cordbraid(a*15+track*153)*.86+6
            val-=122*gauss((track-.002)/.008)
            val-=35*step(.024,.044,abs(track))
        elif tag=='knot':
            # Two bights pass through one another, with an oblique locking turn.
            a=x+.057;b=z+.014
            u=.82*a+.57*b
            v0=.82*b-.57*a
            val=62+drag*.49
            for cx in [-.021,.021]:
                r=np.hypot(u-cx,v0*.73)
                ph=np.arctan2(v0*.73,u-cx)
                band=step(.017,.010,abs(r-.018))
                val=mix(val,cordbraid(ph*4+(r-.018)*92)*.74+55*gauss((r-.018)/.009),band)
            r=abs(u+.1*v0)
            val-=73*gauss((r-.016)/.005)
            val=mix(val,cordbraid(v0*196+u*134)*.81+60*gauss((u+.003)/.009),step(.016,.012,r))
        else:val=cordbraid((Xw+Zw+Yw)*141)*.72+6
        val+=light*32+grain*17
        edge=step(.69,.948,abs(nx)+nz*.25+drag*.006);rim=.77
    if tag=='wisp':
        swept=val;glint=edge
        p=m.locks[idx]
        u,l,h,s=interp(p).T
        angle=np.arctan2(u,l)
        fade=step(.08,1.1,h)
        a=brush(.026*angle+.004*np.sin(2*h+s),h*.032)
        val=175+light*44+fade*(a+13*np.sin(5*angle+.4*h)-37*gauss(wind(angle+.72-.22*h)/.26))
        val+=14*step(2.1,.05,h)
        screen=step(2.3,2.9,s)
        val-=screen*(10+9*gauss((h-.87)/.57))
        val+=11*noise(h*7,u*22)
        val+=fade*17*step(.24,.81,np.sin(4*angle+.4*h))
        val+=step(2.2,4.9,h)*21
        edge=np.maximum(.59*edge,step(.48,.86,nz+.006*a))
        fade=step(.0,1.38,h)
        val=mix(swept,val,fade)
        edge=mix(glint,edge,fade)
        shadow=.62
    val-=shadow*(1-ao)*124
    val=mix(val,253+grain*6,clip(edge)*rim*(.68+.32*chalk)*step(.11,.65,ao))
    if tag in ['head','wisp','hair']:
        # Carry two fine locks across the seam between scalp and side curls.
        depth=np.interp(z,[1.586,1.621,1.65,1.68,1.712,1.744,1.774,1.81],
                        [-.034,.009,.036,.049,.052,.059,.055,.026])
        side=abs(x)
        curl=step(.066,.087,side)*step(1.584,1.646,z)*step(1.777,1.725,z)
        stroke=y-depth+.011*np.sin(x*17+z*32)+.001*grain
        daub=brush(stroke,z)
        strokes=180+39*gauss(stroke/.013)-54*gauss((stroke+.019)/.006)+17*gauss((stroke-.015)/.007)
        strokes+=.67*daub+12*np.cos(stroke*575)+13*light
        val=mix(val,strokes,.85*step(.049,.017,abs(stroke))*curl)
    return np.clip(val+grain*4,9,254)

def paint(ms):
    global portrait,linen,floss
    portrait=image('portrait');linen=image('linen');floss=image('floss')
    visibility(ms)
    from layout import old_shading
    for m in ms:old_shading(m)
    body=ms[0]
    body.comb=body.info.copy()
    body.comb[:336,2]=body.comb[:336,2]-1.836
    for k,field in body.flow.items():body.comb[k]=field
    body.locks=body.info.copy()
    for k in range(2,len(body.maps),2):
        for pt in body.maps[k].keys()|body.maps[k+1].keys():
            if pt in body.flow:body.locks[pt]=(0,0,0,(k-2)//2)
        tip_ids=list(body.maps[k].keys()|body.maps[k+1].keys())
        base=np.array([i for i in tip_ids if i in body.flow])
        for i in tip_ids:
            if i in body.flow:continue
            delta=np.linalg.norm(body.P[base]-body.P[i],axis=1)
            info=np.average(body.comb[base],axis=0,weights=1/(.01+delta)**4)
            info[2]+=.032*body.locks[i,2]
            body.comb[i]=info
    size=1024;board=np.zeros((size,size));mask=board>0
    for m in ms:
        me=m.ob.data
        m.pos=np.array([p.co[:] for p in me.vertices])*[1,-1,1]
        m.normal=np.array([p.normal[:] for p in me.vertices])*[1,-1,1]
        m.normface=np.array([p.normal[:] for p in me.polygons])*[1,-1,1]
        for tag in set(m.tagsT):
            samples=[]
            for i in np.where(m.tagsT==tag)[0]:
                a,b,c=m.uv[i]*size-.5
                lo=np.ceil(np.minimum(np.minimum(a,b),c)).astype(int)
                hi=np.floor(np.maximum(np.maximum(a,b),c)).astype(int)
                y,x=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1].reshape(2,-1)
                w=np.linalg.inv(np.array([a-c,b-c]).T)@(np.stack([x,y])-c[:,None])
                w=np.array([*w,1-w.sum(0)]);ok=(w>=-1.e-7).all(0)
                samples.append(np.column_stack((x[ok],y[ok],np.full(ok.sum(),i),w[:,ok].T)))
            arr=np.vstack(samples)
            x,y,face=arr[:,:3].astype(int).T
            if tag=='rock':
                # A rotated four-sample footprint keeps the chalk strokes
                # legible on the steeper faces of the quarry cut.
                directions=m.uv[:,:2]-m.uv[:,2:3]
                inverse=np.linalg.inv(directions*size)
                values=0
                for dx,dy in [(-.36,-.13),(.13,-.36),(.36,.13),(-.13,.36)]:
                    weights=arr[:,3:].copy()
                    weights[:,:2]+=(np.array([dx,dy])@inverse)[face]
                    weights[:,2]=1-weights[:,:2].sum(axis=1)
                    values+=surface(m,tag,face,weights)*.25
                board[y,x]=values
            else:
                board[y,x]=surface(m,tag,face,arr[:,3:])
            mask[y,x]=True
    print('Coverage',mask.mean())
    for j in range(10):
        old=mask.copy()
        for ax in [1,0]:
            for r in [-1,1]:
                hit=~mask & np.roll(old,r,ax)
                board[hit]=np.roll(board,r,ax)[hit];mask[hit]=True
    board[~mask]=118
    pixels=np.stack((board+3,board,board-5,np.full_like(board,255)),axis=2)/255
    img=bpy.data.images.new('Ash',width=size,height=size,alpha=False)
    img.pixels.foreach_set(np.clip(pixels,0,1).astype('f').ravel())
    img.filepath_raw=os.path.abspath('tmp/ash.jpg');img.file_format='JPEG'
    img.save(quality=98)
    img=bpy.data.images.load(img.filepath_raw)
    mat=bpy.data.materials.new('Ash and chalk')
    mat.use_nodes=True;nodes=mat.node_tree.nodes
    tex=nodes.new('ShaderNodeTexImage');tex.image=img
    mat.node_tree.links.new(tex.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
    for m in ms:m.ob.data.materials.append(mat)
