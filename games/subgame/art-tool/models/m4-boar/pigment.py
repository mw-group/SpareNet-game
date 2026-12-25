"""Bake in rest space. The turnaround is the painted material library.
Surface coordinates control the strokes even when they cross UV charts."""
import numpy as np,math,os,bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import sculpture as S, bake
from craft import fade as f
from math import pi
from numpy import sin,cos,abs,exp,sqrt,maximum as mx,minimum as mn,clip
def mix(x,y,t):
    t=np.asarray(t)[...,None]
    return np.asarray(x)*(1-t)+np.asarray(y)*t
def mul(x,y):return x*np.asarray(y)[...,None]
def bell(x):return exp(-x*x)
def color(*a):return np.column_stack(a)
def grain(x,y,z):
    return np.mod(sin(256.53*x+312.39*y+153.39*z)*43758.5453,1)-.5
def read():
    global art,wood
    im=bpy.data.images.load(os.path.abspath('concept.png'),check_existing=False)
    w,h=im.size
    arr=np.empty(w*h*4,dtype='f');im.pixels.foreach_get(arr)
    art=arr.reshape(h,w,4)[::-1,:,:3].copy()*255
    bpy.data.images.remove(im)
    # Mask non-vine regions so the coat can run behind the face and ornaments.
    r,g,b=art.transpose(2,0,1)
    y,x=np.mgrid[:h,:w]
    keep=(b>g*1.025)&(r>b*.88)&(r<237)&(r<g*4.45)&(g<158)&(b<184)
    keep &= (abs(x-276)>80)|(y<420)|(y>560)
    keep &= ((x<282)|(x>424)|(y>273))
    keep &= ((x<646)|(x>804)|(y>276))
    keep &= ((x<1465)|(x>1625)|(y<442)|(y>598))
    wood=np.where(keep[:,:,None],art,0)
    # Bleed the borders of the masked material under the other paint layers.
    for j in range(20):
        v=np.roll(wood,1,axis=0)+np.roll(wood,-1,axis=0)+np.roll(wood,1,axis=1)+np.roll(wood,-1,axis=1)
        c=keep.astype('f')
        num=np.roll(c,1,axis=0)+np.roll(c,-1,axis=0)+np.roll(c,1,axis=1)+np.roll(c,-1,axis=1)
        ix=(~keep)&(num>0)
        wood[ix]=v[ix]/num[ix,None];keep|=ix
    wood[~keep]=[69,30,57]
    # use neighbouring locks to continue the coat behind the ear and the tail
    def patch(cx,cy,rx,ry,dx,dy,angle=0.,stretch=1.):
        yy,xx=np.mgrid[max(cy-ry,0):cy+ry,max(cx-rx,0):cx+rx]
        u=xx-cx;v=yy-cy
        brush=f((u/rx)**2+(v/ry)**2,1,.3)
        wet=swatch(dx+(u*cos(angle)-v*sin(angle))*stretch,dy+(v*cos(angle)+u*sin(angle))*stretch,wood)
        wood[yy,xx]=mix(wood[yy,xx],wet,brush)
    patch(1540,530,130,135,811,485,.62,.72)
    patch(1558,625,103,81,814,479,-.25,.7)
    patch(786,319,103,85,875,428,-.66,.65)
    patch(804,305,71,64,869,418,-.49,.6)
    patch(904,343,48,46,900,390,-.44,.58)
    patch(1055,399,58,59,1043,454,-.36,.65)
    patch(969,494,54,41,932,479,-.26,.58)
    patch(719,553,98,118,812,495,.28,.84)
    patch(840,572,47,54,853,533,-.25,.6)
    patch(1158,558,78,65,1092,528,-.4,.72)
    patch(1378,490,75,92,1428,459,-.33,.7)
    patch(1460,491,50,77,1424,486,.18,.72)
    patch(1690,480,67,115,1630,460,-.14,.54)
    for cx in (125,427):
        patch(cx,504,94,94,811,461,.04 if cx>276 else 1.45,.7)
    patch(278,588,65,46,321,589,.0,.59)
    patch(746,413,60,55,792,432,0,.7)
    patch(1143,621,98,78,1112,513,-.64,.7)
def swatch(x,y,a=None):
    if a is None:a=art
    x=clip(x,0,a.shape[1]-1.001);y=clip(y,0,a.shape[0]-1.001)
    i=x.astype(int);j=y.astype(int)
    return mix(mix(a[j,i],a[j,i+1],x-i),mix(a[j+1,i],a[j+1,i+1],x-i),y-j)
def ambient(me,samples=64):
    bm=bmesh.new();bm.from_mesh(me)
    tree=BVHTree.FromBMesh(bm)
    dirs=[]
    for k in range(samples):
        a=2*pi*.61803399*k;z=(k+.5)*2/samples-1;r=sqrt(1-z*z)
        dirs.append(Vector((cos(a)*r,sin(a)*r,z)))
    values=[]
    for v in me.vertices:
        normal=v.normal;p=v.co+normal*.003
        occ=norm=0
        for vec in dirs:
            cosine=vec.dot(normal)
            if cosine<=.025:continue
            pos,nn,tri,dist=tree.ray_cast(p,vec,.37)
            if pos:occ+=cosine*(1-dist/.37)**2
            norm+=cosine
        values.append(occ/max(norm,.01))
    bm.free()
    return values
def render(obs,dim):
    read()
    result=np.zeros((dim,dim,3),dtype='f')
    mask=np.zeros((dim,dim),bool)
    for obj,tags,ids in obs:
        me=obj.data
        occ=ambient(me)
        # Store the three vertex values of each triangle separately at seams.
        T=np.array([l.vertex_index for l in me.loops]).reshape(-1,3)
        uv=(np.array([l.uv[:] for l in me.uv_layers.active.data])*[dim,-dim]+[0,dim]).reshape(-1,3,2)
        attr=np.zeros((len(T),3,13))
        for j,tri in enumerate(T):
            for k,i in enumerate(tri):
                v=me.vertices[i]
                attr[j,k,:7]=[*v.co,*v.normal,occ[i]]
                guide=S.guides.get((tags[j],ids[i]),())
                attr[j,k,7:7+len(guide)]=guide
                attr[j,k,10:]=me.polygons[j].normal[:]
        bounds=mx(0,np.floor(uv.min(1)).astype(int))
        wh=mn(dim,np.ceil(uv.max(1)).astype(int))-bounds
        size=wh[:,0]*wh[:,1]
        d1=uv[:,1]-uv[:,0];d2=uv[:,2]-uv[:,0]
        for group in dict.fromkeys(tags):
            subset=np.where(np.array(tags)==group)[0]
            for start in range(0,len(subset),110):
                sub=subset[start:start+110]
                ind=np.repeat(sub,size[sub])
                loc=np.arange(len(ind))-np.repeat(size[sub].cumsum()-size[sub],size[sub])
                x=loc%wh[ind,0]+bounds[ind,0];y=loc//wh[ind,0]+bounds[ind,1]
                dx=x+.5-uv[ind,0,0];dy=y+.5-uv[ind,0,1]
                det=(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0])[ind]+1e-18
                u=(dx*d2[ind,1]-dy*d2[ind,0])/det
                v=(dy*d1[ind,0]-dx*d1[ind,1])/det
                ok=(u>=0)&(v>=0)&(u+v<=1)
                ix=ind[ok];u=u[ok];v=v[ok];x=x[ok];y=y[ok]
                a=attr[ix,0]*(1-u-v)[:,None]+attr[ix,1]*u[:,None]+attr[ix,2]*v[:,None]
                out=paint(group,a,np.stack([1-u-v,u,v],1))
                result[y,x]=clip(out,0,255)
                if mask[y,x].any():print('UV overlap',group,int(mask[y,x].sum()))
                mask[y,x]=1
    if dim==2048:
        def half(a):return a.reshape(1024,2,1024,2,-1).mean((1,3))
        result=half(result)/mx(.25,half(mask))
        mask=half(mask)[:,:,0]>0
    return bake.expand(result,mask,12)
def coat(x,y,z,h,u,v,light,n):
    # three hand registered swatches
    fx=u+276;fy=v
    front=swatch(fx,fy,wood)

    sx=np.interp(y,[-1.23,-.96,-.74,-.60,-.39,-.20,.05,.34,.6,.78,.98],[649,695,745,784,841,901,962,1027,1098,1159,1195])
    sy=750-z*368+np.interp(y,[-1.,-.43,.1,.45,.85],[24,4,9,27,62])
    side=swatch(sx,clip(sy,293,629),wood)
    # Glazed edges catching the light at the top of the wine-red strands.
    highlight=f(side[:,0],122,206)*f(z,.53,1.13)
    side+=mul([21,19,31],highlight**2)
    # pig's cheeks flow from the front down into the thicker flank brambles
    t=f(y+.55*(h-.38),-1.065,-.696)
    col=mix(front,side,t)
    # The beard turns down under the chin in two little hooks.
    chin=swatch(276+u*.83,clip(562+(v-553)*1.46,558,657),wood)
    col=mix(col,chin,f(v,538,567)*f(abs(u),145,73)*f(y,-.804,-1.02))
    rx=1537-x*433
    ry=496+(.786-z)*398
    back=swatch(rx,clip(ry,355,662),wood)
    col=mix(col,back,f(y-.40*h,.515,.873))
    # warm key, cool bounce on the underbelly, dark roots
    col=mul(col,1.068+.228*light)+[4,0,6]
    # Ice crystals catch on the highest relief of some of the red vines
    high=f(col[:,0]+n*26,174,237)*f(z,.53,1.064)*f(y,-1.099,-.956)
    col=mix(col,[248,216,232],high*.58)
    col=mix(col,[255,236,243],f(n,.751,1.01)*f(z,.62,1.04)*f(col[:,0],110,200))
    col=mix(col,[46,20,45],.74*f(z,.58,.26)*f(y,-1.06,-.7)*f(.37-h,0,.25))
    # Frost along the upper ridges. A separate smooth mantle remains under the shield.
    ripple=.015*sin(y*22+x*12)+.009*sin(y*41-14*h)+.006*cos(69*x+22*y)+n*.009
    brim=np.interp(y,[-1.15,-.94,-.72,-.5,-.18,.22,.49,.74,.99],[1.48,1.325,1.29,1.285,1.246,1.146,1.056,.996,.928])
    level=z-brim+ripple
    col=mix(col,[50,24,62],.55*bell((level+.018)/.026))
    col=mix(col,[179,140,184],.46*bell((level+.01)/.012))
    snow=mix([153,143,191],[244,241,248],f(level,-.005,.08))
    snow+=color(4*light,3*light,7-3*light)
    strokes=sin(42*x+15*y+cos(21*y+8*x)*2)+.32*sin(66*x+45*y)
    snow+=mul(np.array([1,.9,.6]),7*strokes+4*sin(75*x-30*y)+n*10)
    snow-=mul([22,20,12],f(strokes,-.48,-1.29)*f(level,.01,.12))
    snow=mix(snow,[162,188,221],.43*bell((h-.187)/.112)*f(y,-.72,-.36)*f(y,.82,.51))
    # Short waved locks under the packed snow
    tips=sin(43*x+sin(y*25+2*x)*2.2)+.45*sin(84*x+3*cos(8*y))
    col=mix(col,snow,f(level,-.007,.006))
    col=mix(col,[145,154,207],f(tips,-.78,-1.38)*f(level,-.004,.08)*.39)
    # sealed letter lying diagonally across the snow below the rear crystal
    a=x+.011;b=(y-.281)*1.13
    ax=.93*a+.367*b;ay=.93*b-.367*a
    l=letter(ax,ay)
    d=mx(abs(ax)-.212,abs(ay)-.138)
    col=mix(col,[112,96,142],.65*f(d,.041,-.01)*f(z,.86,1.06))
    col=mix(col,l,f(d,.006,-.002)*f(z,.86,1.06))
    # Leaf pairs beside a few of the thorns. Repeat the same vein on each.
    for sy,sz,sgn in [(-.14,.774,1),(.486,.952,-1)]:
        m=(h>.281)&(abs(y-sy)<.25)&(abs(z-sz)<.18)&(level<-.011)
        if np.any(m):
            xx=sgn*(y[m]-sy);yy=z[m]-sz
            for a,b,angle,length in [(.041,.057,1.05,.137),(.086,.003,-.09,.115)]:
                aa=((xx-a)*cos(angle)+(yy-b)*sin(angle))/length*2
                bb=(-(xx-a)*sin(angle)+(yy-b)*cos(angle))/.041-.26*aa**2
                radius=abs(aa)**1.68+abs(bb)**1.08
                leaf=mix([59,87,41],[176,192,65],f(bb+.54*aa,-.6,.65))
                leaf+=mul([68,51,18],bell((bb+.03)/.142)+.38*bell((radius-.82)/.106))
                col[m]=mix(col[m],[48,22,39],f(radius,1.78,.89)*.62)
                col[m]=mix(col[m],leaf,f(radius,1.12,.85))
    return col
def letter(x,y):
    a=abs(x)
    c=mix([242,186,114],[255,242,198],f(y,-.15,.12))
    fold=y-.067+a*.79
    c=mix(c,[138,60,34],.73*bell((y-.01-a*.67)/.008))
    c=mix(c,[152,65,35],.86*bell((fold-.005)/.015))
    c=mix(c,[255,236,176],f(fold,.0,-.006))
    c=mix(c,[255,255,227],bell((fold+.012)/.009))
    r=np.hypot(x,y-.026)+.002*cos(7*np.arctan2(y-.026,x))
    c=mix(c,[121,42,32],f(r,.087,.063))
    wax=mix([148,22,37],[246,62,47],f(x+y,.09,-.01))
    wax+=mul(np.array([82,96,57]),bell((r-.058)/.004)-.7*bell((r-.047)/.004))
    wax=mix(wax,[255,187,100],f(abs(x)+abs(y-.026)*.83,.032,.021))
    return mix(c,wax,f(r,.068,.063))
def paint(tag,attr,bary):
    x,y,z,nx,ny,nz,oc,r,s,t,px,py,pz=attr.T
    h=abs(x);u=x/.00256;w=abs(u)
    u=u/(1+.065*bell((z-.89)/.112)*bell((y+1.16)/.111))
    w=abs(u)
    v=np.where(z>=.6336,750-z/.00264,510+(.6336-z)/.00206)
    light=-.44*nx-.39*ny+.803*nz
    glint=-.44*px-.39*py+.803*pz
    g=grain(x,y,z)
    n=g+.4*sin(325*x-142*y+67*z)+.27*sin(237*y-453*z)
    noise=mul(np.array([1,.84,.93]),n*5)
    if tag.startswith('ice'):
        k=int(tag[3:])
        # Luminous blue core with prismatic internal reflections and chipped porcelain tips.
        shine=clip(.48+glint*.48+sin(k*3.65)*.07,0,1)
        col=mix([18,70,150],[83,191,240],shine)
        col+=mul([18,27,24],sin(r*3.6+.4)+.38*cos(r*9+y*17))
        col=mix(col,[87,118,195],.63*bell(r/.19))
        band=sin(33*x+14*y+32*z+k)+.75*sin(28*y-14*x+16*z)
        col+=mul([19,14,7],f(band,-.04,.04)-.3)
        ridge=bary.min(1)
        col=mix(col,[197,245,255],.51*f(ridge,.034,0)*(.69+.31*cos(27*x+12*y)))
        col=mix(col,[208,244,255],.54*bell(band/.066)*f(r,.19,.54))
        chip=r+.06*sin(x*63+y*33)+.034*cos(69*y-23*x)+n*.02
        col=mix(col,[174,229,255],.47*f(chip,.45,.79))
        col=mix(col,mix([183,211,243],[253,254,255],shine),f(chip,.7,.728))
        col=mix(col,[248,250,255],f(r,.846,.98))
        return col+noise
    if tag=='tusk':
        a=np.arctan2(t,s)
        ice=mix([53,126,176],[161,229,252],clip(.55+.49*s-.19*t+.18*light,0,1))
        ice=mix(ice,[86,118,182],.65*f(r,1.1,0))
        ice+=mul([16,14,7],sin(r*1.27+a*3)+.7*cos(a*7-r))
        ice=mix(ice,[224,255,255],.92*bell((s-.05+.12*sin(r*1.1))/.085))
        ice=mix(ice,[218,251,255],.6*f(abs(s),.64,.97))
        crack=sin(r*2.5+a*3)+.73*cos(a*4-.69*r)
        ice=mix(ice,[233,255,255],.56*bell(crack/.137))
        ice=mix(ice,[247,253,255],f(r,4.65,6.7))
        return ice+noise
    if tag=='eyes':
        eyes=swatch(u+276,v)
        # Keep the honey-coloured ring legible in mips
        xx=(w-61)/32;yy=(v-415)/29
        eyes=mul(eyes,1.16)+[11,6,0]
        eyes+=mul([24,15,4],f(yy,-.33,.65))
        eyes=mix(eyes,[255,255,240],f(np.hypot(xx+.21,yy+.27),.195,.115))
        return eyes
    if tag=='pad':
        col=swatch(u+276,v)
        return mul(col,1.025+.08*light)+[6,9,13]+noise*.47
    if tag=='bridge':
        # Rolled leather-like rim of the snout
        d=y+1.456+.33*(z-.802)
        col=mix([157,77,83],[233,143,146],clip(.35+.68*light,0,1))
        col+=mul([38,33,30],.85*bell((d-.024)/.021)-bell((d-.074)/.021))
        hide=mix([68,28,54],[176,105,140],clip(.4+light*.51,0,1))
        hide+=mul([27,23,22],cos(d*83-6*z))
        col=mix(col,hide,f(d,.068,.102))
        col=mix(col,[244,235,251],f(z+n*.022,.775,.836)*f(d,.22,.13))
        col=mix(col,swatch(u+276,v),f(d,.037,.002))
        return mul(col,1-.26*oc)+noise
    if tag=='ear':
        col=swatch(r,s)
        return mul(col,1.07+light*.12-.39*oc)+noise
    if tag=='earback':
        col=mix([56,18,51],[177,84,117],clip(.39+.55*light+.21*sin(26*z+34*h+12*y),0,1))
        col+=mul([39,27,36],bell((r-1.16-.29*sin(np.arctan2(t,s)*3))/.26))
        col=mix(col,[212,111,133],f(z,1.254,1.388)*.74)
        col=mix(coat(x,y,z,h,u,v,light,n),col,f(r,0,.62))
        return mul(col,1-.59*oc)+noise
    if tag=='rose':
        a=np.arctan2(s-215,r-359)
        radial=np.hypot((r-359)/61,(s-215)/49)
        rr=mn(.94,radial*1.065)
        cx=360+cos(a)*rr*50;cy=214+sin(a)*rr*40
        col=swatch(cx,cy)
        col=mix(col,[146,21,51],f(col[:,1]-col[:,0],-59,-5)*f(t,2.8,.55))
        # Petals turn around the sides of the frozen bloom.
        b=sin(4*a+.57*t)*.36
        ridge=t-.91-b
        petal=mix([108,12,34],[213,39,55],f(ridge,-1.,.2))
        petal+=mul([51,82,71],bell(ridge/.135)-.51*bell((ridge-.19)/.15))
        petal+=mul([28,21,20],sin(5*a+.9*t))
        col=mix(petal,col,f(t,1.,2.15))
        col=mix(col,[255,226,245],f(t,1.65,2.89)*f(s+4*n,192,175))
        col=mix(col,[255,239,255],.56*bell((ridge+n*.11)/.107)*f(z,1.29,1.41))
        # Two overlapping sepals grow from the seam of the flower
        low=coat(x,y,z,h,u,v,light,n)
        col=mix(low,col,f(t,-.92,.07))
        for direction in [1,-1]:
            dx=direction*(r-359)-37
            dy=s-236
            u1=(dx*.82-dy*.57)/27
            v1=(dx*.57+dy*.82)/14+.25*u1**2
            q=abs(u1)**1.63+abs(v1)
            leaf=mix([57,79,32],[172,183,61],f(.35*u1-v1,-.83,.74))
            leaf+=mul([39,35,16],bell(v1/.13))
            col=mix(col,[76,30,46],f(q,1.61,.96)*.64*f(t,-1,-.5))
            col=mix(col,leaf,f(q,1.16,.82)*f(t,-1,-.5))
        return mul(col,1.1+.091*light-.49*oc)+noise
    if tag=='spur':
        col=mix([140,62,20],[255,181,42],clip(.4+.64*glint+.34*r,0,1))
        col+=mul([62,74,80],.73*bell((r-.4)/.065)+.46*glint)
        col+=mul([24,23,12],.37+.48*sin(3*np.arctan2(t,s)+r))
        col=mix(col,[255,234,140],f(r,.58,1.))
        rad=sqrt(s*s+t*t)
        root=coat(x,y,z,h,u,v,light,n)
        root=mul(root,.68+.32*f(r,.21,0))
        col=mix(root,col,f(r-.38*rad,-.155,.009))
        return col+noise
    if tag=='sole':return color(51+x,26+y,30+z)
    if tag=='limb':
        # Cuffs turn with the animated legs; use the painted hoof viewed end-on
        a=np.arctan2(t,s)
        xx=s*np.sign(x)
        col=swatch(390+xx*47,clip(587+(r+1)*24+7*sin(a*3),576,646),wood)
        col=mul(col,.79+.22*sin(a*4+r*1.65)+.21*light)+[12,5,12]
        lip=swatch(391+xx*56,clip(646+(r-1.85)*30+17*xx*xx,646,690))
        lip=mix(lip,[126,66,98],f(abs(xx),.7,1))
        col=mix(col,lip,f(r,1.26,2.04))
        col=mix(col,[61,26,46],f(r,2.81,3.54))
        frost=f(abs(r-2.27+.13*cos(a*3))+n*.12,.38,.046)
        col=mix(col,[237,213,239],.82*frost*f(n,-.59,.45))
        hoof=swatch(394+xx*52,clip(695+(r-4)*22+12*xx*xx,698,747))
        hoof=mix(hoof,[129,78,58],f(t,-.68,.18))
        hoof=mul(hoof,.8+.35*light+.15*cos(a*7+.57*r))
        hoof=mix(hoof,[47,21,28],.94*f(r,5.71,6.08))
        col=mix(col,hoof,f(r,3.69,4.01))
        col=mix(col,coat(x,y,z,h,u,v,light,n),f(r,.54,-.9))
        return mul(col,1-.67*oc)+noise
    if tag=='curl':
        col=mix([67,24,49],[202,103,139],clip(.36+.48*light+.22*cos(5*np.arctan2(t,s)+r*.85)+.1*sin(2*r),0,1))
        col=mix(col,[230,208,230],f(z+n*.016,1.05,1.109))
        return mul(col,1-.55*oc)+noise
    col=coat(x,y,z,h,u,v,light,n)
    if tag in ('mask','temple'):
        artface=swatch(u+276,v)
        area=f(v,459,433)*f(v,282,305)*f(w,142,108)
        area=mx(area,f(v,428,402)*f(w,95,72)*f(v,248,285))
        area*=f(v+abs(w-150)*.34,347,371)+f(w,112,89)
        col=mix(col,artface,clip(area,0,1))
    col=mul(col,1-.56*oc)
    return col+noise*.58
def bind(obs,paint,quality=94):
    h,w=paint.shape[:2]
    im=bpy.data.images.new('Blackthorn',width=w,height=h,alpha=False)
    arr=np.ones((h,w,4),dtype='f')
    arr[:,:,:3]=clip(paint[::-1]/255,0,1)
    im.pixels.foreach_set(arr.ravel())
    im.filepath_raw=os.path.abspath('tmp/blackthorn.jpg');im.file_format='JPEG'
    for q in range(quality,72,-2):
        im.save(quality=q)
        if os.stat(im.filepath_raw).st_size<254000:break
    print('JPEG quality',q,os.stat(im.filepath_raw).st_size)
    bpy.data.images.remove(im)
    im=bpy.data.images.load(os.path.abspath('tmp/blackthorn.jpg'),check_existing=False)
    mats=[]
    for name in ['body','eyes_shine','lit_shine']:
        mat=bpy.data.materials.new(name);mat.use_nodes=True
        mat.use_backface_culling=True
        bs=mat.node_tree.nodes.get('Principled BSDF')
        tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im
        mat.node_tree.links.new(tex.outputs[0],bs.inputs[0])
        mat.node_tree.nodes.active=tex;mats.append(mat)
    for o,tags,ids in obs:
        for m in mats[:1 if o==obs[1][0] else 3]:o.data.materials.append(m)
        for p,t in zip(o.data.polygons,tags):p.material_index={'eyes':1,'tusk':2}.get(t,0)
