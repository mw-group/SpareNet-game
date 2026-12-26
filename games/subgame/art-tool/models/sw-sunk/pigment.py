"""Transfer washes from the turnaround through three projection cages.
Brush the silhouette light and occlusion into the same monochrome atlas.
"""
import numpy as np
from sculpture import *
from raster import fragments,lookup,interp
def noise(a,b,seed=0):
    i=np.floor(a);j=np.floor(b);u=sm(a-i);d=sm(b-j)
    def h(x,y):
        r=np.sin(x*48.484+y*234.405+seed)*15433.33
        return r-np.floor(r)-.5
    return mix(mix(h(i,j),h(i+1,j),u),mix(h(i,j+1),h(i+1,j+1),u),d)
def fit(z,knots):
    k=np.array(knots)
    return [np.interp(z,k[:,0],t) for t in k.T[1:]]
def paint(source,tag,p,no,attr):
    nx,ny,nz=no.T;u,vv,h,g,b,l=attr.T
    x,y,t=p.T
    def src(x,h):return lookup(source,x,h)
    def proj(f,r,s,w,amount=.86):
        return mix(mix(f,r,sm(.5+b*1.7)),s,amount*sm(w))
    light=sm(.51+.45*nz-.18*nx-.27*ny)
    # Irregular brush edges, using coordinates fixed to the body
    flick=noise((x+.55*y)/6.2,t/24)+.5*noise((x+.55*y)/2.5,t/8)
    paper=8*flick+noise((x-y)*.66,t*.4)*5
    edge=0
    if tag in ('wave','wake'):
        d=.4 if tag=='wave' else .29
        r=np.sqrt((x/d)**2+((y-(.745 if d<.4 else 0))/(d if d>.3 else d*1.13))**2)
        a=np.arctan2(y-(.745 if d<.4 else 0),x)
        r0=r+.012*np.sin(a*5)+.014*np.sin(a*3+1.7)+.006*np.sin(a*8+r*40)
        brush=noise(np.sin(a)*7,r0*23,7)+.46*noise(np.cos(a)*12,r*43)
        sun=.5+.5*np.cos(a+2.37)
        val=102+26*(sun-.5)+16*brush+20*(1-r)-28*sm((r0-.44)/.18)
        val-=28*np.exp(-((r0-.748)/.048)**2)
        val+=(41+60*sun+25*brush)*np.exp(-((r0-.665)/(.044+.032*sun))**2)
        val+=28*sm((sun+.25*brush-.4)*4)*np.exp(-((r0-.31)/.07)**2)
        return mix(val,101,sm((r-.81)/.19))
    if tag=='face':
        # Front plate stays intact over the brow and both lids, right around to the temples.
        f=src(u,h)
        z=src(np.maximum(622, vv),h)
        q=sm((np.abs(g)-.73)*4.4)+sm((ny+.12)*2)
        val=mix(f,z,sat(q))*(.92+.17*light)
        for ex,eh,rad in [(222.35,155.2,6.6),(258.9,145.3,6.45)]:
            r=np.sqrt((u-ex)**2+((h-eh)*1.04)**2)
            w=sm((rad+.55-r)/1.1)
            wash=251-38*(r/rad)**2+8*noise(u/2,h/2)
            wash=mix(wash,9,sm((1.93-r)/.72))
            wash+=142*sm((.96-np.hypot(u-ex+.8,h-eh+.8))/.61)
            val=mix(val,wash,w*sm((.9-np.abs(g))*6))
        # dry fractured tide line under the eyes
        stain=h-169+(u-242)*.24+1.8*noise(u/5,h/7)
        val-=14*sm(stain*.55)*sm((16-stain)*.16)
        val+=15*np.exp(-((stain+1)/1.2)**2)
        val-=10*sm((h-178)/26)+6*sm((ny+.4)*4)
        edge=sm((abs(g)-.88)*10)*sm((.5-ny)*3)*sm((.5+nz)*3)*.28
    elif tag=='crown':
        f=src(np.clip(u,184,318),np.maximum(h,23))
        r=src(1536-u,np.maximum(h,24))
        side=src(np.clip(vv,627,747),np.maximum(h,25))
        val=mix(mix(f,r,sm(.5+ny)),side,.75*sm((abs(nx)-.32)*1.83))
        val=val*(.7+.4*light)+17*nz-11
        seam=src(240+(u-240)/1.055/.86,150+(h-154)/.85)
        seam=mix(seam,src(np.clip(648+(y-657)/.86,622,717),t),sm((y-630)/35))
        val=mix(seam*(.92+.17*light),val,sm(l*1.45))
        edge=sm((nz-.31)*1.75)*sm((5.1-l)*.86)*sm((l-1)*1.25)+sm((l-4.68)*4)
        edge*=sm((np.maximum(abs(nx),abs(ny))-.18)*2.2)
    elif tag=='shelf':
        f=src(np.clip(u,291,395),np.maximum(h,114))
        r=src(np.clip(1532-u,1123,1309),np.maximum(h,115))
        side=src(np.clip(vv,748,864),np.maximum(h,115))
        val=mix(mix(f,r,sm((ny+.3)*1.7)),side,.38*sm(abs(nx)*1.4))*(.76+.36*light)+22*nz-5
        val=val*(.65+.37*sm((l-.6)*.6))
        edge=sm((nz-.06)*2.2)*sm((l-1.8)*3)*sm((3.3-l)*3)+sm((l-4.66)*4)*sm((abs(nx)+abs(ny)-.3)*2)
    elif tag=='neck':
        val=src(np.clip(y,661,693),np.clip(t,153,200))*.78+6*light
    elif tag=='shirt':
        front=src(u,h);rear=src(1526-u,h)
        # join the dark straps over the two crests of the shirt
        val=mix(front,rear,sm((b+.21)*2.5))
        val=mix(val,src(vv,h),.5*sm((abs(g)-.77)*4.6)*sm((l-1)*.65)*sm((5.-l)*1.2))
        belt=sm((l-6.45)*2)*sm((8.05-l)*2)
        strap=sm((.173-abs(abs(g)-.697))*18)
        val=mix(val,34+12*light+4*paper,belt*strap*.74)
        val=val*(.8+.27*light)-8*sm((h-414)/64)
        val=mix(val,src(np.minimum(y,716),np.clip(h,145,195))*.88,sm((l-8.05)*1.18))
        # ink underneath the shoulder slab, broken buckles
        val*=1-.35*sm((l-4.83)*1.4)*sm((b-.29)*3)*sm((g+.73)*3)
        for xx,zz,rake in [(246,337,-.385),(312,345,.235)]:
            dx=u-xx+rake*(h-zz);dy=h-zz-rake*(u-xx)
            buckle=np.maximum(abs(dx)-9.8,abs(dy)-3.8)
            val=mix(val,27+103*sm(-dy*.3),sm(2-abs(buckle))*sm(-b*3))
            val+=sm(2-np.hypot(dx,dy-21))*95*sm(-b*3)
        edge=sm((abs(g)-.953)*24)*sm((5-l)*.9)*(.10+.83*sm((nz-.035)*5))
        edge*=sm((np.sin(.095*h+g*8+b*3.1)+.32)*2)*(.45+.4*sm((370-h)*.08))
        edge+=sm((l-6)*1.5)*sm((8.1-l)*1.7)*sm((nz-.31)*2.3)*sm((abs(g)-.63)*3)*(.7+.25*flick)
    elif tag.startswith('leg'):
        s=1 if tag.endswith('L') else -1
        cx,r=fit(h,[(486,53,38),(535,55,46),(601,57,46),(656,55,45),(710,52,44),(769,49,30),(813,45,21),(844,47,15),(883,45,12),(910,48,13),(933,50,18),(965,56,26),(991,65,32)])
        if s>0:cx-=np.interp(h,[500,671,811,904,936],[0,0,11,13,10])
        else:cx+=6
        xx=273+s*(cx+r*g)
        center,radius=fit(h,[(480,771,70),(611,745,59),(655,755,62),(723,754,52),(807,765,26),(846,770,19),(908,777,14),(929,776,24),(948,773,28),(969,749,49),(992,738,72)])
        side=src(center+radius*b,h)
        # The profile illustration has the dangling hand across this thigh.
        # Source the hidden fabric from the adjacent deep pleat in the back view.
        patch=src(1276+30*b,h+5*g)
        side=mix(side,patch,sm((h-443)*.057)*sm((621-h)*.053)*sm((.92-abs(b))/.29))
        h1=np.minimum(h,995)
        val=proj(src(xx,h1),src(1525-xx,h1),side,(abs(g)-.55)*2.24,.92)
        val=mix(val,src(np.clip(y,675,805),np.minimum(h,994)),.48*sm((h-938)/27))
        val*=.82+.3*light
        val*=1-.37*sm((-g-.43)*2.8)-.20*sm((h-980)*.07)
        val=mix(val,22+paper,sm((h-994)/5))
        # only outer fold crests catch top light
        # Pick high corners of individual folds. The long axis runs
        # obliquely along each cuff or dart, with the pigment thinning
        # towards the tip. Alternate the near and far plane.
        def ridge(z,slant,off,span,r):
            v0=b*radius-off
            w0=(h-z-slant*v0+flick*3.5)/r
            return sm(1.6*(1-(v0/span)**2-w0*w0))*sm((g-.58)*4)
        hem=sm((g-.86)*7)*sm((.46+nz)*2.1)
        edge=.17*hem
        for z0,slant,off,span,thick in [
            (517,-1.51,-3,10,17),(546,-.36,16,12,5),
            (627,.97,-10,13,8),(651,.47,6,17,6),
            (739,-.89,-4,9,8),(780,-.35,3,10,6),
            (820,.31,-5,10,4),(864,-1.35,1,7,11),(906,.33,-2,8,5)]:
            edge+=.74*ridge(z0+s*6,slant,off,span,thick)
        val+=sm((g-.74)*4.4)*sm((nz+.41)*2.4)*24
        edge+=.35*sm((g-.88)*10)*sm((nz-.06)*5)
        # Tattered slanted coal-grey darn on right knee
        if s>0:
            dx=xx-329;dz=h-609
            du=dx+.42*dz;dw=dz-.48*dx
            rr=np.maximum(abs(du)-26,abs(dw)-43)+4*flick
            patch=sm((-b-.19)*4)
            val=mix(val,102+15*flick-12*sm(dw/42),patch*sm((1-rr)/4)*.73)
            stitch=sm((np.cos((dw+du)*.61)-.31)*4)*sm((5-abs(rr))*.68)
            val+=49*stitch*patch
        # continuous fly and hips into the trouser paint
        hemval=mix(src(x,t),src(1526-x,t),sm((b+.21)*2.5))*(.8+.27*light)-8
        val=mix(hemval,val,sm((l+1)*1.15))
        edge*=.80-.32*sm((h-780)/100)
        # soften transitions at the shins and the toe box
        val+=12*sm((h-826)/42)*sm((980-h)/40)*sm((g+.36)*1.6)
        edge+=sm((g-.854)*7)*sm((h-842)/27)*sm((989-h)/43)*(.11+.13*sm(nz*4))
    elif tag.startswith('arm'):
        s=1 if tag.endswith('L') else -1
        cx,w=fit(h,[(168,78,18),(213,89,22),(249,99,24),(280,104,30),(303,102,26),(327,108,32),(350,109,29),(360,112,18),(389,123,19),(423,142,15),(462,165,12),(478,174,12)])
        xx=273+s*(cx+w*g)
        z,r=fit(h,[(164,783,12),(201,796,30),(246,805,36),(282,810,33),(305,815,27),(328,814,35),(351,815,23),(388,815,18),(424,807,12),(479,777,14)])
        side=src(z+r*b,h)
        val=proj(src(xx,h),src(1527-xx,h),side,(abs(g)-.58)*2.9,.72)
        val=(val-6)*(.77+.36*light)
        val-=27*sm((l-5.25)*2)*sm((8.55-l)*.64)
        val*=1-.28*sm((-g-.44)*2)*sm((6-l)*.66)
        val=mix(val,163+22*light,sm((l-8.7)*.86)*.69)
        edge=sm((g-.916+.035*flick)*15)*sm((nz+.48)*2.9)*sm((9.92-l)*2)*(.24+.76*sm((.25+noise(x/60,t/21,28))*5))
        br=sm((np.cos((t+b*29)*.099+s*1.2)+.38+flick*.31)*2.4)
        edge*=.13+.81*br*sm((np.sin(.073*t-5*b)+1.1)*1.12)
        edge+=sm((.75-l)*1.6)*sm((nz-.4)*2)*.68
        val+=sm((g-.69)*3)*sm((nz+.51)*2.6)*18
        # short scratch of light where the rolled sleeve turns
        edge+=.56*sm((g-.59)*2.6)*sm((7-abs(h-321+9*s+12*b+flick*5))*.27)
        # cooler lead plane against the darker, rolled cuffs
        val-=14*sm((h-343)*.4)*sm((444-h)*.05)
    elif tag.startswith('hand'):
        xx=273+(-1 if tag.endswith('R') else 1)*l
        hand=mix(src(xx,h),src(1527-xx,h),sm(.55+ny*1.6))
        val=mix(hand,180+15*light,sm((h-511)*.05)*.45)
        val=val*(.84+.24*light)+8
        val=mix(val,112+62*light+98*g-20*np.exp(-((g-.51)/.075)**2),sm((g+.05)*4))
        val=mix(170+18*light,val,sm((h-477)/13))
        val-=sm((g-.11)*6)*sm((.76-g)*3)*26
        val-=sm((.8-g)*5)*sm((abs(nx)-.28)*2)*22
        val-=12*np.exp(-((g-.32)/.036)**2)
        val+=16*sm((g-.68)*3)
        # A palm crease and a sliver of plane change at the finger pads
        fold=h-514+(l-197)*.22+5*np.sin((l-174)*.093)
        val-=np.exp(-((fold+flick)/1.55)**2)*40*sm(-ny*3)*sm((l-169)*.15)
        val+=np.exp(-((fold-2)/1.42)**2)*20*sm(-ny*3)
        val-=sm((g-.47)*2)*sm((abs(nx)-.53)*3)*28
    # Pigment pooled below the shirt rolls and along the rear of the crown
    if tag.startswith('arm'):
        val-=20*sm((l-4.95)*2.5)*sm((6.4-l)*2.2)
    if np.max(edge)>0:
        # Broken, dry ends with quiet rests, no random flecks across the cloth.
        cuts=noise((x-.46*y)/42,t/39,72)+.16*flick
        pressure=sm((cuts+.223)*6.9)
        if tag.startswith(('leg','arm')):pressure=.7+.3*pressure
        val=mix(val,239+12*pressure,sat(edge)*(.12+.88*pressure))
    return np.clip((val-95)*1.07+95+paper*1.85,9,254)

def bake(objs,source,ss=2):
    L=512*ss;canvas=np.zeros((L,L),float);mask=np.zeros((L,L),bool)
    for name,m in objs.items():
        for tag in np.unique(m.tags):
            idx=np.where(m.tags==tag)[0]
            for y,x,i,w in fragments(m.uv[idx]*ss,L,L,80):
                I=idx[i]
                if not len(I):continue
                canvas[y,x]=paint(source,tag,interp(m.p[m.f],I,w),unit(interp(m.n[m.f],I,w)),interp(m.attrs,I,w))
                mask[y,x]=True
    print('UV coverage',round(mask.mean(),3))
    for j in range(7*ss):
        tmp=np.zeros_like(mask)
        for d,a in [(1,0),(0,-1),(-1,0),(0,1)]:
            take=~mask & np.roll(mask,(d,a),(0,1))
            canvas[take]=np.roll(canvas,(d,a),(0,1))[take]
            tmp|=take
        mask|=tmp
    canvas[~mask]=57
    return np.rint(canvas.reshape(512,ss,512,ss).mean((1,3))).clip(0,255).astype(np.uint8)
if __name__=='__main__':
 from PIL import Image
 from raster import render
 objs=objects();m=objs['body']
 im=bake(objs,np.array(Image.open('concept.png').convert('L'),float))
 Image.fromarray(im).save('tmp/lead.jpg',quality=98)
 tex=np.asarray(Image.open('tmp/lead.jpg'),float)
 def show(a):return render([(m,m.xyz)],tex,460,810,435,az=a,bg=150)
 Image.fromarray(np.hstack([show(a) for a in [0,45,90,180]])).save('tmp/test.png')
 Image.fromarray(np.hstack([render([(m,m.xyz)],tex,460,520,1390,center=(-.015,-.18,1.57),az=a,bg=85) for a in (0,38,85)])).save('tmp/portrait.png')
