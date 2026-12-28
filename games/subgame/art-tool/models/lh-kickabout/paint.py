"""Bake a single unlit colour map. Surface coordinates are evaluated before slicing at the UV seams."""
import bpy, os,math
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from form import charts
from numpy import exp, cos, sin, pi, abs, minimum as mn, maximum as mx, sqrt
def clip(a):return np.clip(a,0,1)
def ramp(a,b,x):
    t=clip((x-a)/(b-a))
    return t*t*(3-2*t)
def fade(a,b,c,d,x):
    return ramp(a,b,x)*ramp(d,c,x)
def ga(q):return exp(-q*q)
def g(q,r,d):return ga((q-r)/d)
def col(*seq):return np.stack(np.broadcast_arrays(*seq),axis=-1)
def m(a):return np.asarray(a)[...,None]
def ler(a,b,t):
    return np.asarray(a)*(1-m(t))+np.asarray(b)*m(t)
def palette(a,*pairs):
    rgb=np.array(pairs[0][1])
    for (u,_),(v,b) in zip(pairs,pairs[1:]):
        rgb=ler(rgb,b,clip((a-u)/(v-u)))
    return rgb
def lum(h,r=1,g=1,b=1):return col(h*r,h*g,h*b)
def concept():
    im=bpy.data.images.load(os.path.abspath('concept.png'))
    w,h=im.size[:]
    im.colorspace_settings.name='Non-Color'
    a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a)
    a=a.reshape(h,w,4)[::-1,:,:3].copy()*255
    def lookup(x,y):
        x=np.clip(x,0,w-2);y=np.clip(y,0,h-2)
        ix=x.astype('int32');iy=y.astype('int32')
        return ler(ler(a[iy,ix],a[iy,ix+1],x-ix),ler(a[iy+1,ix],a[iy+1,ix+1],x-ix),y-iy)
    return lookup
def exposure(verts,ns,tri):
    tree=BVHTree.FromPolygons(verts.tolist(),tri,all_triangles=True)
    a=np.zeros(len(verts))
    # cosine-weighted hemisphere, short falloff at seams
    for i,(p,n) in enumerate(zip(verts,ns)):
        p=Vector(p+n*1.8);n=Vector(n)
        e=n.orthogonal().normalized()
        b=n.cross(e)
        count=64
        for j in range(count):
            ra=(j+.5)/count;t=j*2.39996
            d=n*math.sqrt(1-ra)+math.sqrt(ra)*(e*math.cos(t)+b*math.sin(t))
            q=tree.ray_cast(p,d,280)[3]
            if q is not None:a[i]+=1/(1+(q/94)**1.4)
    return a/count
def hair(x,y,z,nx,ny,nz,u,t):
    # Lock motif, curved secondary brushstrokes and bounced warm edge
    a=np.arctan2(x,-y)
    v=(z-1300)*.0083
    phase=a*14+2.1*sin(3*v+a*3)+.82*cos(7*v-a*2)
    edge=ramp(.92,.1,abs(v-.95))
    lines=sin(3*phase-v*4)+.43*cos(8*phase+v*6)
    shine=g(v,.94+.16*sin(a*6),.26)
    value=.29+.24*nz-.073*ny-.058*nx+.054*cos(phase)+.025*lines
    value+=edge*(.11*cos(phase)-.06*cos(2*phase))+.28*shine-.13*g(v,.01,.16)
    value+=.06*sin(phase*.45+v)
    # chunky hook-shaped locks under the cap
    p=(z-1370)*.023
    ripple=(a*12+1.1*np.sin(p*1.95+a*2)+.6*np.sin(a*4))
    curl=cos(ripple)-.36*abs(sin(ripple*.5))
    value+=ramp(1309,1390,z)*(.078*curl+.048*sin(ripple*2.7+.6*p)+.033*sin(ripple*5.6-p*1.5))
    value+=.14*g(z,1398-17*cos(ripple+.8),10)*g(curl,.72,.43)
    return palette(value,(0,(25,13,27)),(.29,(46,24,32)),(.49,(65,36,39)),(.74,(102,55,42)),(1,(169,88,48)))
def skin(q):
    return palette(q,(-.15,(95,36,30)),(.2,(141,55,32)),(.64,(184,77,41)),(1,(221,112,55)),(1.37,(255,157,92)))
def pants(q):
    return palette(q,(-.2,(42,20,29)),(.15,(64,32,32)),(.59,(99,49,31)),(1,(140,76,42)),(1.28,(192,117,60)))
def paint(tag,u,t,a,art):
    x,y,z,nx,ny,nz,occ=a.T
    side=np.sign(x)
    X=abs(x)
    val=.62-.17*nx-.19*ny+.32*nz
    # subtle bristle texture with a broken grain
    grain=sin(.56*x+.63*y+.51*z)+.55*cos(.49*z-.89*y+.7*x)
    grain+=.87*cos(.18*z+.43*x+.36*y+sin(.088*x+.19*z))
    speck=sin(x*61.39+y*83.4+z*47.14)
    grain+=1.4*speck
    shade=1-.56*occ
    if tag=='face':
        # face painting from the concept. Preserve precise eyelid, pupil and lip shapes
        q=381.3+x*.437
        w=np.interp(z,[1134,1163,1210,1274,1324,1377,1410,1450],[289,277,248.5,219.7,197,174,158,140])
        shade=1-.35*occ
        cr=skin(.43+.31*nz-.24*ny-.12*nx)
        cr+=lum(g(z,1260,52)*g(X,139,45)*25,1,-.18,.1)
        painted=art(q,w)
        mask=ramp(154,126,X)*ramp(1161,1188,z)*ramp(-63,-106,y)
        mask*=ramp(1419,1391,z-ramp(119,72,X)*10)
        mask*=ramp(0,1,(z-1136-.003*X*X)/28)
        cr=ler(cr,painted,mask)
        # blush spill at the temples, matte chin
        cr+=lum(6*g(z,1243,30)*g(X,130,35),1,-.17,-.35)
        a0=np.arctan2(X,-y)
        hairline=np.interp(a0,[0,.31,.65,.82,.93,1.08,1.22,1.37,1.57,1.9,2.13,2.4,2.8,3.15],
                   [1421,1446,1417,1404,1386,1320,1294,1315,1297,1254,1227,1205,1187,1183])
        hairline+=4*cos(a0*12)+3*sin(26*a0+.6)+4*sin(5*a0*side)
        cr*=m(1-.36*g(z,hairline,15))
        haircol=hair(x,y,z,nx,ny,nz,u,t)
        cr=ler(cr,haircol,ramp(-1.7,2,z-hairline))
        cr=ler(cr,skin(.3+.22*nz-.08*ny),ramp(1183,1140,z)*ramp(105,70,X))
        # painted shadow of the fringe
        cr*=m(1-.21*g(x,-78,74)*g(z,1417,20))
        return cr*m(shade)+lum(grain*.84)
    if tag.startswith('ear'):
        cr=skin(.47+.28*nz-.27*ny)
        dx=(X-187)*.78+(y+10)*.63
        dz=z-1276
        shell=(dx/37)**2+(dz/51)**2
        cr+=lum(29*ga(shell-.51),1,-.09,-.05)
        cr-=lum(g(dx,1,15)*g(dz,3,32)*55,1,.72,.52)
        # concha
        concha=art(466.5+.348*dx,221.5-.417*dz)
        cr=ler(cr,concha,ramp(1,.62,shell)*ramp(16,-21,y))
        cr-=lum(30*g(shell,.47,.15)*ramp(-15,18,dz),1,.59,.47)
        cr=ler(cr,hair(x,y,z,nx,ny,nz,u,t),ramp(21,44,y)*ramp(191,164,X)*ramp(1260,1307,z))
        base=paint('face',u,t,a,art)
        radial=sqrt(((y+12)/44)**2+((z-1275)/55)**2)
        # carry the actual temple/nape painting around the root of the ear, soften the rim
        mask=ramp(0,.19,t)*ramp(1.26,.87,radial)
        h=26*g(radial,.85,.094)*g(z,1304,32)-27*g(radial,1.01,.1)
        cr+=lum(h,.92,.5,.36)
        return ler(base,cr*m(.98-.43*occ)+lum(grain),mask)
    if tag=='crown':
        h=hair(x,y,z,nx,ny,nz,u,t)
        A=(u-.5)*(pi*2)
        f=8*A+.6
        edge=t+.008*sin(A*3)+.005*sin(A*7+.6)
        # amber skylight in thick canvas flutes
        r=clip((t-.078)*2.43)
        f+=1.4*sin(r*3.5)-1.36
        cr=palette(t,(0,(255,250,229)),(.128,(255,249,232)),(.264,(255,240,217)),(.373,(249,210,179)),(.443,(216,167,151)),(.535,(168,109,96)))
        cr+=lum((-12*nx-7*ny+18*nz-2)*r,1,1,.83)
        crease=cos(f)
        v=10*cos(f)-30*ga((crease+1)/.21)+3*cos(3*f-.5)
        v+=5*cos(2*f)+9*sin(f+.2)+6*sin(5*A+.65)
        v*=ramp(0,.32,t)
        v+=g(t,.32+.06*cos(f+1.1),.125)*(sin(5*f+r*7)*2.2+cos(10*f+.3)*1.5+sin(f*4)*3)
        cr+=lum(v,.66,1,.88)
        cr+=lum(17*g(t,.298+.032*cos(f-.6),.076)*g(crease,.58,.46),.51,1,1)
        # woven fitted band
        bt=t+.006*sin(A*3+.7)
        band=palette(bt,(.523,(134,72,61)),(.594,(206,133,94)),(.646,(252,226,194)),(.703,(255,237,209)),(.73,(249,222,187)),(.762,(181,113,82)),(.786,(96,45,42)))
        band+=lum((8*cos(A+.8)+6*cos(A*2)+5*sin(17*bt+A*3)))
        band-=lum(18*g(bt,.716,.004)+10*g(bt,.618,.006))
        band+=lum(16*g(bt,.724,.005)+8*g(bt,.628,.006)+8*g(bt,.7,.004)*sin(125*A))
        cr=ler(cr,band,ramp(.515,.542,t))
        cr=ler(cr,h,ramp(.769,.78,t))
        return cr*m(1-.42*occ)+lum(grain*1.25)
    if tag=='tieJoin':return ler([150,25,15],[175,20,19],t)*m(shade)+lum(grain)
    if tag=='hairJoin':return ler([43,22,27],[54,25,27],t)*m(shade)+lum(grain)
    if tag=='curl':
        phase=u*pi*2+.48*sin(t*6)
        h=.34+.26*nz-.17*ny-.08*nx+.06*cos(phase*3)+.034*sin(phase*8+2*t)
        h+=.29*g(t,.64,.11)+.18*g(t,.21,.08)-.18*g(t,.46,.08)
        h+=.165*g(cos(phase*3-.83),1,.12)*ga((t-.6)/.15)
        h+=.064*sin(phase*6+.32*cos(t*9))+.058*cos(phase*3-t*6)
        h+=.145*g(u,.406+.065*sin(t*9),.024)+.09*g(u,.486+.057*sin(t*8),.015)
        return palette(h,(-.1,(21,12,23)),(.26,(39,19,27)),(.56,(74,34,29)),(.85,(120,59,39)),(1.2,(206,116,63)))*m(shade)+lum(grain)
    if tag=='body':
        # back and front folds
        zz=np.interp(t,[.17,.301,.472,.602,.653,.694],[308,342,391,418,429,439])
        xx=x*.406
        shirt=art(np.clip(1483+xx,1418,1548),zz)
        shirt=ler(shirt,art(np.clip(381+xx,314,448),np.clip(zz,384,438)),ramp(30,-50,y)*ramp(378,397,zz))
        shirt+=lum(10*nx+6*nz+4*cos(7*u*pi+4*t))
        shirt*=m(1-.36*ramp(-70,-120,y)*g(X,56,42)*g(z,982+(.93*(56-X)),28)-.22*g(t,.175,.04))
        shirt+=lum(16*g(t,.57+.071*sin(5*u*pi),.027)*ramp(40,127,X))
        shirt*=m(.78+.24*ramp(0,1,val)+.06*ramp(90,150,X))
        # neckerchief wrap
        b=(t-.044)/.111
        red=palette(b,(0,(131,28,16)),(.19,(198,30,17)),(.4,(245,53,18)),(.6,(201,28,18)),(.81,(240,47,14)),(1,(132,17,20)))
        red+=lum(18*sin(8*b+3*sin(5*pi*u))+12*nz,1,.55,.3)
        shirt=ler(shirt,red,ramp(.168,.152,t))
        shirt=ler(shirt,skin(.37+.13*nz-.1*ny),ramp(.059,.045,t))
        # trousers & painted apron tie
        seat=pants(val-.13)
        seat-=lum(21*ga(x/6)+14*g(z,702,18))
        seat+=lum(12*g(X,10,4))
        sash=palette(t,(.697,(185,111,74)),(.718,(239,188,146)),(.735,(255,222,180)),(.756,(226,167,125)),(.768,(249,206,163)),(.783,(178,116,90)),(.799,(72,33,26)))
        sash+=lum(8*sin(u*6*pi+54*t)+7*nx+7*ny)
        shirt=ler(shirt,sash,ramp(.695,.71,t))
        shirt=ler(shirt,seat,ramp(.788,.798,t))
        # bow motif painted on the rear
        bow=art(1483+.47*x,np.interp(z,[587,661,714,744,760],[572,511,468,450,441]))
        ratio=clip((bow[:,1]-77)/36)
        shirt=ler(shirt,bow,ratio*ramp(596,613,z)*ramp(148,107,X)*ramp(42,80,y)*ramp(759,747,z))
        return shirt*m(1-.48*occ)+lum(grain*1.12)
    if tag=='knot':
        # scarf leaves, threadlike glints
        b=cos(2*pi*(u-.5))
        val=.56+.13*nz-.12*ny-.08*nx+.16*b-.22*abs(sin(2*pi*t))
        red=palette(val,(.04,(110,9,24)),(.46,(177,18,24)),(.74,(234,39,15)),(1,(255,89,31)))
        k=abs(t-.5)
        red+=lum((12*sin(u*pi*6+k*6)+6*sin(u*4*pi-4*k)+8)*ramp(.15,.32,k))
        red+=lum(g(k,.09,.036)*(-39)+g(k,.014,.038)*18+27*g(u,.39,.053))
        red+=lum(29*g(u,.474-.08*sin(8*t),.025)*g(k,.29,.16)-16*g(u,.55,.025),1,.67,.26)
        return red*m(shade)+lum(grain)
    if tag in ('apron','lining'):
        q=np.interp(t,[0,.044,.081,.875,1],[459,467,475,621,643])
        width=np.interp(t,[0,.044,.081,.875,1],[62,65,68,83,87])
        # account for V vent, perimeter has a turn-under
        sx=np.interp(u,[0,1/7,2/7,3/7,4/7,5/7,6/7,1],[-1,-.73,-.41,-.045,.045,.41,.73,1])
        # Two patch pockets, so the embroidery stays wholly on the moving right panel.
        xp=381+sx*width
        cr=art(xp,q)
        dist=abs(sx)
        xp2=np.interp(dist,[.04,.12,.18,.72,.82,.93,1],[320,324,350,417,436,440,442])
        yf=np.interp(t,[0,.081,.154,.409,.52,1],[457,474,495,552,589,642])
        pocket=art(np.where(sx>0,xp2,328+32*(1-abs(xp2-382)/54)),yf)
        panel=art(np.where(sx>0,441-1.2*sin(12*t),322+1.6*sin(10*t)),q)
        pocket=ler(panel,pocket,ramp(.015,.107,dist)*ramp(.975,.888,dist))
        cr=ler(cr,pocket,fade(.067,.117,.548,.633,t)*ramp(.96,.81,dist))
        cr+=lum(-23*g(dist,.07,.014)+16*g(dist,.099,.018)+11*g(dist,.148,.015)*sin(t*164))
        cr+=lum(7*cos(9*dist+t*3))
        cr+=lum(11*nx-35*g(abs(sx),1,.018)-28*g(t,.01,.021))
        cr+=lum(8*g(t,.955,.012)-14*g(t,.981,.006))
        cr-=lum(11*ga((X-9)/7)*ramp(.35,.46,t))
        if tag=='lining':cr=ler(cr,[168,94,61],.55)
        return cr*m(1-.23*occ)+lum(grain*.83)
    if tag=='hem':return ler([235,198,153],[149,90,64],t)
    if tag.startswith('leg'):
        # chocolate twill breeches with a side seam, leather boots
        phase=(u-1/3)*2*pi
        r=sin(phase)
        px=1435+np.clip((X-90)*.34,-25,25)
        py=np.interp(t,[0,.108,.235,.321,.364,.407,.45],[571,577,614,638,652,665,677])
        cloth=ler(pants(val),art(px,py),.64)
        cloth=ler(cloth,pants(val-.13),ramp(.124,0,t))
        cloth+=lum(9*sin(phase*3+22*t)*g(t,.34,.12))
        cloth+=lum(-24*g(u,.574,.007)+8*g(u,.589,.008))
        cloth+=lum(-20*g(t,.44,.019)-14*g(t,.303+.027*cos(phase*2),.013))
        cuff=palette(t,(.451,(111,53,24)),(.484,(230,146,63)),(.521,(234,144,53)),(.56,(207,112,38)),(.59,(160,75,30)),(.608,(71,23,20)))
        cuff+=lum(16*nz-10*nx+7*sin(phase*3+t*14)+7*cos(28*t+phase*2))
        cuff+=lum(10*g(t,.567,.004)*sin(phase*29)+7*g(t,.552,.008))
        cloth=ler(cloth,cuff,ramp(.448,.458,t))
        boot=palette(val,(0,(79,23,26)),(.36,(125,30,25)),(.71,(145,36,25)),(.97,(183,53,32)),(1.2,(227,91,37)))
        boot+=lum(-34*g(t,.61,.027)+8*g(t,.63,.006)+10*sin(21*t+phase*2),1,.5,.35)
        dx=X-94
        heel=ga((t-.797)/.115)
        # burnished piping and raised toe cap
        capdist=y+107-.006*dx**2
        boot+=lum(16*g(capdist,-8,4)-34*g(capdist,0,4)+9*g(capdist,8,3)*sin(dx*.62),1,.55,.38)*m(heel)
        boot+=lum(-29*g(u,.618,.008)+13*g(u,.635,.008)*sin(t*235),1,.53,.4)
        boot+=lum(46*g(y,-158,23)*g(dx,-15,34)+22*g(t,.74,.016)*g(u,.33,.09),1,.88,.61)
        boot+=lum(-23*g(t,.717+.034*r,.01)*ramp(-40,-80,y),1,.5,.31)
        boot-=lum(34*g(t,.888,.012),1,.48,.28)
        boot+=lum((17*g(t,.783,.017)-19*g(t,.752,.009))*g(u,.333,.133)+35*g(t,.812,.022)*g(u,.302,.064),1,.69,.5)
        boot+=lum(-27*g(t,.865,.015)+7*g(t,.895,.008),1,.5,.24)
        boot+=lum(21*g(u,.436,.033)*g(t,.689,.051),1,.49,.27)
        sole=palette(t,(.878,(49,19,25)),(.896,(131,65,36)),(.909,(76,37,29)),(.922,(67,34,30)),(.962,(46,22,27)),(1,(40,24,31)))
        sole+=lum(7*sin(88*pi*u)*g(t,.954,.02))
        boot=ler(boot,sole,ramp(.879,.889,t))
        return ler(cloth,boot,ramp(.595,.607,t))*m(shade)+lum(grain*1.27)
    if tag.startswith('sole'):
        w=mx(abs(u-.5),abs(t-.5))
        return ler([40,21,24],[62,31,27],.5+.48*sin((t+abs(u-.5)*.23)*52)*ramp(.48,.29,w))+lum(grain)
    if tag.startswith('arm'):
        angle=(u-.25)*2*pi
        # tight gathered folds flow towards the inner elbow
        px=273+np.clip((X-190)*-.23-32*cos(angle-pi*.5),-32,16)
        py=323+143*t
        orange=palette(val,(-.1,(151,54,12)),(.4,(220,98,9)),(.8,(255,149,9)),(1.12,(255,193,46)))
        orange+=lum(16*sin(2*angle+13*t)*g(t,.29,.159),.54,1,.36)
        # triangle-shaped larger creases with dashed seam
        a=t-.324-.037*cos(angle*2+.6)
        b=t-.267+.053*sin(angle+.8)
        orange+=lum(12*g(a,0,.04)-28*g(a,.043,.022)-21*g(b,0,.013)+8*g(b,.035,.018),.78,1,.48)
        orange+=lum(8*g(t,.072,.014)-17*g(t,.04,.012))
        orange*=m(1-.21*g(t,.414,.04))
        cuff=palette(t,(.402,(162,69,8)),(.448,(242,147,14)),(.477,(255,189,35)),(.525,(255,179,41)),(.554,(253,167,39)),(.595,(239,142,24)),(.641,(134,53,9)))
        cuff+=lum(20*nz-11*nx-11*ny+9*sin(angle*3+24*t))
        cuff+=lum(11*g(t,.52+.014*cos(angle*2),.021)-15*g(t,.536+.014*cos(angle*2),.012)+10*g(t,.58,.006)*sin(angle*34))
        orange=ler(orange,cuff,ramp(.416,.428,t))
        cr=skin(val-.104)
        cr-=lum(32*g(t,.65,.055),1,.58,.29)
        cr+=lum(9*g(t,.92,.035)*cos(2*angle)+6*g(t,.968,.024)*sin(8*angle))
        return ler(orange,cr,ramp(.622,.638,t))*m(1-.49*occ)+lum(grain)
    if tag.startswith(('digit','thumb')):
        cr=skin(val-.08)+lum(7*g(t,.76,.145),1,-.38,-.19)
        cr-=lum(17*g(t,.445,.032)*g(u,.76,.19))
        na=((u-.75)/.155)**2+((t-.731)/.15)**2
        cr+=lum(ga(na)*49-23*g(na,1,.28),1,1,.78)
        return cr*m(1-.45*occ)+lum(grain)
    raise RuntimeError(tag)
def generate(base):
    pos,norm,packs=base
    art=concept()
    occ=exposure(pos,norm,[[j[0] for j in tri] for faces in packs.values() for tri in faces])
    attributes=np.column_stack((pos,norm,occ))
    atlas=np.zeros((1024,1024,3),np.float32)
    mask=np.zeros((1024,1024),bool)
    for tag,faces in packs.items():
        ox,oy,w,h=charts[tag]
        frag=np.zeros((h,w,7),np.float32)
        filled=np.zeros((h,w),bool)
        for tri in faces:
            ids=np.array([t[0] for t in tri])
            uv=np.asarray([t[1:] for t in tri])*[w,h]
            a,b,c=uv
            x0,y0=np.floor(uv.min(0)).astype(int);x1,y1=np.ceil(uv.max(0)).astype(int)
            ys,xs=np.mgrid[y0:y1,x0:x1]
            ab=b-a;ac=c-a
            dx=xs+.5-a[0];dy=ys+.5-a[1]
            det=ab[0]*ac[1]-ab[1]*ac[0]
            r=(dx*ac[1]-dy*ac[0])/det; s=(dy*ab[0]-dx*ab[1])/det
            valid=(r>=-1.e-6)&(s>=-1.e-6)&(r+s<=1.000001)
            i,j=ys[valid],xs[valid]
            filled[i,j]=True
            frag[i,j,:]=col(1-r[valid]-s[valid],r[valid],s[valid])@attributes[ids]
        i,j=np.where(filled)
        color=paint(tag,(j+.5)/w,(i+.5)/h,frag[i,j,:],art)
        assert not mask[oy+i,ox+j].any(),tag
        mask[oy+i,ox+j]=True
        atlas[oy+i,ox+j,:]=color
    print('UV use',mask.mean())
    # dilate all texture islands outward across the gutters
    for _ in range(18):
        old=mask.copy()
        for axis,step in [(0,1),(1,-1),(0,-1),(1,1)]:
            ids=np.where(~mask&np.roll(old,step,axis))
            src=list(ids);src[axis]=(src[axis]-step)%1024
            atlas[ids]=atlas[tuple(src)]
            mask[ids]=True
    atlas[~mask]=[114,51,34]
    px=np.ones((1024,1024,4),np.float32)
    px[:,:,:3]=clip(atlas[::-1]/255)
    im=bpy.data.images.new('Pigments',width=1024,height=1024,alpha=False)
    im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(px.ravel());im.update()
    im.filepath_raw=os.path.abspath('baker.jpg')
    im.file_format='JPEG'
    im.save(quality=98)
    return bpy.data.images.load(os.path.abspath('baker.jpg'),check_existing=False)
