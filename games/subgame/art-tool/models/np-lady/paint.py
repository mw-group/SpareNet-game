# Unlit colour bake. Reproject the paintings with local registration corrections
# for the folds, limbs, temple and jaw. Add occlusion, satin and brush grain.
def readpaint(fn):
    im=bpy.data.images.load(str(root/fn))
    a=np.empty(4*im.size[0]*im.size[1],np.float32);im.pixels.foreach_get(a)
    return a.reshape(im.size[1],im.size[0],4)[::-1,:,:3]*255
C=readpaint('concept.png')
P=readpaint('portrait.png')
def limit(x):
    return np.clip(x,0.,1.)
def ss(a,b,x):
    k=limit((x-a)/(b-a));return (3.-2*k)*k*k
def interp(x,p):
    return np.interp(x,*zip(*p))
def mix(x,y,k):
    return x+(y-x)*k[...,None]
def ga(d,x):return np.exp(-(d/x)**2)
def add(c,l):return c+l[...,None]
def sample(A,x,y):
    X=np.clip(x-.5,0,A.shape[1]-1.001);Y=np.clip(y-.5,0,A.shape[0]-1.001)
    i=X.astype(int);j=Y.astype(int)
    return mix(mix(A[j,i],A[j,i+1],X-i),mix(A[j+1,i],A[j+1,i+1],X-i),Y-j)
def at(x,y):return sample(C,x,y)
def pic(x,y):return sample(P,x,y)
rng=np.random.default_rng(427)
N=np.array([tuple(v.normal) for v in me.vertices])
tree=BVHTree.FromPolygons([v.co for v in me.vertices],[list(tri.vertices) for tri in me.loop_triangles],all_triangles=True)
def occlusion(i):
    n=Vector(N[i]);p=me.vertices[i].co+n*.002
    w=n.orthogonal().normalized();v=n.cross(w)
    total=0.
    rays=84
    for j in range(rays):
        d=sqrt((j+.5)/rays);a=j*2.399963
        direction=w*(d*cos(a))+v*(d*sin(a))+n*sqrt(1-d*d)
        dist=tree.ray_cast(p,direction,.195)[-1]
        if dist is not None:total+=1/(1+dist*14)
    return total/rays
data=np.c_[V,N,[occlusion(i) for i in range(len(V))]]
def fields(area):
    x0,y0,x1,y1=boxes[area]
    field=np.zeros((y1-y0,x1-x0,8))
    for tri in me.loop_triangles:
        if islands[tri.polygon_index]!=area:continue
        a,b,c=[np.array([1024*me.uv_layers.active.data[l].uv[0]-x0,1024*(1-me.uv_layers.active.data[l].uv[1])-y0]) for l in tri.loops]
        l,t=np.floor(np.min([a,b,c],axis=0)).astype(int).clip(0)
        r,d=np.ceil(np.max([a,b,c],axis=0)).astype(int)
        r=min(x1-x0,r);d=min(y1-y0,d)
        if r<=l or d<=t:continue
        m,n=np.mgrid[t:d,l:r]+.5
        p,q=b-a,c-a
        det=p[0]*q[1]-p[1]*q[0]
        if abs(det)<.0001:continue
        n-=a[0];m-=a[1]
        j=(n*q[1]-m*q[0])/det;k=(m*p[0]-n*p[1])/det
        k0=1-j-k
        inside=(k0>=-1e-6)&(j>=-1e-6)&(k>=-1e-6)
        a1,b1,c1=data[list(tri.vertices)]
        field[t:d,l:r,:7][inside]=k0[inside,None]*a1+j[inside,None]*b1+k[inside,None]*c1
        field[t:d,l:r,7][inside]=1
    m,n=np.nonzero(field[...,7]);uu=(n+.5)/(x1-x0);vv=(m+.5)/(y1-y0)
    p=field[m,n,:7]
    p[:,3:6]/=np.maximum(.01,np.linalg.norm(p[:,3:6],axis=1))[:,None]
    return (m+y0,n+x0),uu,vv,p.T

def portrait(u,v,x,y,z,nx,ny,nz,ao):
    H=(v*538+126)
    X=x/Hscale;Y=y/Hscale+835
    # Fade to shaded skin under the chin, into the hairline at back.
    hh=np.minimum(623,H)
    frontX=interp(hh,[(126,270),(260,279),(389,282),(493,285),(565,289),(610,292)])+X
    fx=np.clip(frontX,38+123*ss(355,431,H),450-48*ss(360,435,H))
    fy=np.maximum(np.minimum(hh,625-ss(50,139,abs(X))*58),151+86*ss(75,183,abs(X)))
    f=pic(fx,fy)
    # Slide the profile to meet the front painting at the cheekbone.
    sy=interp(H,[(126,145),(250,255),(350,351),(414,403),(470,467),(490,481),(530,518),(581,572),(630,610),(664,642)])
    profile=Y+27*ga(Y-759,84)*ga(H-496,106)+.55*np.maximum(0,Y-756)*ga(Y-799,69)*ga(H-437,61)
    profile+=9*ga(Y-827,50)*ga(H-568,62)
    sx=np.maximum(profile,interp(sy,[(140,760),(195,601),(260,556),(330,560),(400,581),(468,536),(505,568),(540,572),(580,583),(615,621),(650,750)]))
    sx=np.minimum(sx,interp(sy,[(140,809),(228,930),(318,969),(383,1028),(455,1044),(548,1018),(587,982),(626,920),(670,858)]))
    sx=np.maximum(sx,828+37*ss(880,951,Y))*ss(815,850,Y)*ss(505,559,H)+sx*(1-ss(815,850,Y)*ss(505,559,H))
    side=pic(sx,sy)
    # Keep the underside of the knot in the shadow of the rolled hair.
    mask=ss(789,853,Y)*ss(504,567,H)
    side=mix(side,pic(914+(Y-938)*.46,518+np.sin(Y*.036)*18+(H-551)*.49),mask)
    side=mix(side,pic(811+.38*(sx-754),202+(sy-151)*.32),ss(249,175,H))
    side=mix(side,pic(888+np.cos(Y*.02)*45,337+np.sin(Y*.03)*23),ss(284,230,H)*ga(Y-622,119))
    backx=1293-X*np.where(X<0,.78,.80)*(1-.36*ss(450,552,H))
    back=pic(np.clip(backx,1115,1482),np.clip(141+1.035*(H-126),161+ss(45,166,abs(X))*99,655-ss(48,169,abs(X))*106))
    # One rolled wave is much fuller at the right temple.
    frontw=1-ss(612+50*ga(H-320,75)+60*ga(H-177,58),747+58*ga(H-312,90),Y)
    frontw=np.maximum(frontw,ss(718,605,Y)*ss(486,564,H))
    frontw=lerp(frontw,ss(736,622,Y),ss(375,427,H))
    frontw=np.maximum(frontw,ss(764,649,Y)*ss(560,617,H))
    frontw=lerp(frontw,ss(765,620,Y),ss(410,345,H)*ss(5,-72,X))
    sidew=ss(856+27*ga(H-420,95),947-22*ga(H-240,75),Y)
    col=mix(mix(side,f,frontw),back,sidew)
    # Cover the underside of the chignon and the part over the temple with
    # strands of the knot. The pearl stays just in front of this region.
    knot=pic(1266-X*.39,np.clip(492+.49*(H-486)+22*np.sin(Y*.023),398,594))
    col=mix(col,knot,ss(806,870,Y)*ss(415,500,H)*ss(1014,960,Y))
    col=mix(col,pic(174+.44*(X+184),217+23*np.sin(Y*.03)+.4*(H-264)),ss(-90,-154,X)*ss(309,245,H)*ss(761,638,Y))
    col=mix(col,pic(1303+.5*X,222+.37*(H-156)+25*np.sin(Y*.018)),ss(197,143,H))
    col=mix(col,side,ga(Y-754,65)*ss(375,426,H)*ss(582,548,H))
    col=mix(col,side,ss(538,475,H)*ss(378,417,H)*ss(703,750,Y)*ss(830,779,Y))
    rolled=pic(np.clip(872+.64*(Y-800),828,965),375+.69*(H-427))
    col=mix(col,rolled,ss(755,816,Y)*ss(503,443,H)*ss(390,422,H)*ss(902,822,Y))
    # Tinted reflected light under the hair
    collar=np.array([174.,127,104])+np.sin(u*tau+.6)[:,None]*7
    col=mix(col,collar,ss(624,661,H))
    col=mix(col,knot,ss(604,630,H)*ss(827,918,Y)*ss(657,628,H))
    col=add(col,-21*ga(H-637,17)*ss(806,893,Y))
    col=add(col,-ga(H-631,25)*21-10*ss(470,574,H)*ga(Y-748,89))
    col=add(col,5*nz-ao*49+2)
    return col

def paint(area,u,v,A):
    x,y,h,nx,ny,nz,ao=A
    t=(u-.5)*tau
    a=np.sin(t);b=np.cos(t)
    if area=='head':return portrait(u,v,*A)
    if area=='skirt':
        hh=v*676+329
        # Corresponding strokes of the painted godets
        rx=interp(hh,[(329,46),(357,61),(395,76),(435,85),(490,83),(545,83),(590,94),(656,104),(774,123),(878,145),(957,168),(1005,193)])
        xb=interp(hh,[(329,41),(390,71),(438,80),(506,82),(557,87),(670,104),(790,128),(913,153),(976,186),(1005,196)])
        xf=306-6*v+a*(rx-6*ss(.68,.99,abs(a)))
        yr=hh-(4+12*abs(a)**2)*ss(966,1005,hh)
        f=at(xf,yr)
        r=at(1233-a*xb,yr)
        c=mix(r,f,ss(-.34,.34,b))
        # Profile of the silk. The painted rear folds carry through the sides.
        sideH=hh-6*ss(949,1006,hh)
        sideX=1230+np.sign(a)*(26-101*b)*interp(hh,[(329,.31),(420,.55),(670,.71),(1005,1.23)])
        side=at(sideX,sideH+ss(390,350,hh)*28)
        c=mix(c,side,ss(.59,.16,abs(b)))
        # Sculpted satin. Darken the troughs and pull a soft brush stroke
        # along the tall edge of each flute.
        ph=t*14+.33*np.sin(3*t)+.3*np.sin(5*t-v*4)
        crease=(12*np.cos(ph)+3*np.cos(ph*2)+3.5*np.sin(ph-.5))*ss(.15,.84,v)
        light=9*nz-6*nx+crease*1.22-6*ga(v,.007)-ao*62+4*ga(hh-414,59)-ss(940,1005,hh)*11
        light+=ga(hh-994,1.8)*12-ga(hh-989,2)*6-ga(hh-1004,3)*13
        # Increase the separation of light and dark threads.
        c=(c-[164,106,98])*1.23+[168,106,102]
        return add(c,light)
    if area=='hem':
        c=at(285+55*np.sin(x*.05),882+y*.2)
        return c*.47+[13,11,17]
    if area=='torso':
        k=v*1.09-.09
        # Subtle crossover panels converge under the brooch
        x1=306+a*interp(h,[(214,59),(264,59),(297,51),(323,46),(355,51)])
        h1=np.clip(h+3,215,340)
        c1=at(x1,np.maximum(h1,238-13*a+3*np.sin(t*2)))
        c2=at(1233-38*a,np.maximum(h,331)+np.sin(2*t)*4)
        c=mix(c2,c1,ss(-.06,.52,b))
        c=mix(c,at(1239+36*a,336+19*k+5*np.sin(t*3)),.62*ss(.5,-.35,b))
        c=mix(c,at(312+37*a,329+5*np.sin(2*t)),ss(.88,1,k)*.18)
        c=mix(c,at(1234-a*42,337+8*np.cos(t*2)),ss(.8,1,k)*ss(.49,-.52,b)*.64)
        return add(c,8*nz-4*nx-49*ao-18*ss(.26,-.02,k)+4*ga(k-.91,.036)-8*ga(k-1,.025)-12*ss(.32,-.4,b))
    if area=='stole':
        # Follow the oblique upper and lower borders with a small overlap
        # at each rolled edge. Pin an undistorted flower over the gathers.
        xf=np.clip(305+x,198,411)
        lo=interp(xf,[(198,210),(206,181),(227,159),(248,181),(279,196),(311,202),(340,205),(358,201),(378,188),(394,168),(406,188),(411,201)])
        hi=interp(xf,[(198,276),(220,261),(257,242),(306,231),(344,219),(360,213),(375,225),(394,252),(411,271)])
        # Above and below the flower the controlled source is clean silk.
        yf=lerp(lo+3,hi-4,v)+np.sin(pi*v)*2
        front=at(xf,yf)
        # The pin itself
        d=np.hypot((x-53)*1.14,(v-.53)*41)
        brooch=at(362+(x-53)*1.09,207+(v-.53)*40)
        taupe=at(332+12*np.sin(x*.06),208+10*v)
        front=mix(front,taupe,ss(31,13,abs(x-55))*ss(.22,.65,b))
        front=mix(front,brooch,ss(20,14,d)*ss(.1,.44,b))
        # Reference profile has already got the angle of the wrap in it.
        sideX=interp(b,[(-.64,822),(-.33,813),(0,798),(.36,767),(.7,744)])
        top=interp(sideX,[(744,182),(766,168),(795,165),(815,184),(822,194)])
        bottom=interp(sideX,[(744,237),(765,251),(795,277),(815,286),(822,265)])
        profile=at(sideX,lerp(top+4,bottom-4,v))
        xb=np.clip(1232-x,1129,1332)
        ax=abs(xb-1232)
        lo=interp(ax,[(0,226),(28,217),(52,203),(77,181),(85,169),(94,184),(105,209)])
        hi=interp(ax,[(0,319),(38,304),(73,284),(99,258),(111,244)])
        back=at(xb,lerp(lo+3,hi-3,v)+np.sin(pi*v)*2)
        c=mix(mix(back,front,ss(-.41,.4,b)),profile,ss(.68,.09,abs(b)))
        c=(c-[209,178,145])*1.16+[211,180,147]
        return add(c,10*nz-6*nx-45*ao+ga(v-.08,.03)*8-ss(.94,1,v)*16+8*np.sin(5*pi*v+.35*np.sin(6*t)))
    if area=='skin':
        fy=np.clip(h+2,140,192-ss(17,62,abs(x))*16)
        f=at(np.clip(306+x,244,369),fy)
        r=at(np.clip(1233-x,1186,1284),np.clip(h+1,141,202-ss(0,60,abs(x))*27))
        c=mix(r,f,ss(-.44,.49,b))
        c=mix(c,at(340+12*np.sin(t),169+2*np.sin(8*t)),ss(.78,.23,abs(b))*ss(.24,.65,v))
        return add(c,nz*5-49*ao-11*ss(.76,1,v)-3*nx+2*ga(abs(x)-10,6))
    if area=='neck':
        c=mix(at(1231-20*a,131+13*v),at(306+20*a,132+13*v),ss(-.62,.64,b))
        return add(c,-ao*44-10*(1-v))
    if area.startswith('arm') or area.startswith('thumb'):
        s=-1 if area.endswith('-1') else 1
        af=np.array(arms[s])
        rx=np.interp(h,af[:,0],af[:,3])
        a=-np.cos(u*tau);b=np.sin(u*tau)
        # Narrow bands of the study wrap round the tapered arm.
        mx=interp(h,[(267,222),(300,219),(327,215),(359,210),(390,205),(420,202),(451,200),(479,202),(555,205)]) if s<0 else interp(h,[(258,384),(300,386),(326,388),(359,394),(390,400),(430,407),(450,409),(480,410),(555,410)])
        xf=mx+s*a*rx*.63
        cf=at(xf,np.clip(h,273,477))
        if s>0:
            # Offset the ripples across the back of the gauntlet.
            cs=at(mx-6*b,np.clip(h+4,310,469))
            cf=mix(cf,cs,.65*ss(313,329,h)*ss(.44,-.7,b))
        a=lerp(a,nx*s,ss(451,478,h));b=lerp(b,-ny,ss(451,478,h))
        # Modulate the palm, divide a fan of four fingers in the paint.
        palm=at((409 if s>0 else 201)+a*6,466+np.sin(h*.09)*7)
        if s>0:palm=palm*.72+np.array([220,191,170])*.28
        c=mix(cf,palm,ss(458,480,h))
        light=nz*8-6*nx-46*ao-27*ss(320,267,h)+7*a+5*b
        if area.startswith('arm'):
            hand=ss(498+b,514+2*b,h)*ss(554,541,h)
            # The palm faces the gown. Index the four fingers along its width.
            u2=interp((u-.25)%1,[(0,0),(.125,.117),(.25,.5),(.375,.883),(.5,1),(.625,.883),(.75,.5),(.875,.117),(1,0)])
            f=u2*4+.045*np.sin((h-510)*.08)
            joint=f%1-.5
            trench=ga(f-np.round(f),.088)*ss(.02,.13,u2)*ss(.98,.87,u2)
            light+=hand*(3-37*trench-6*np.cos(tau*f))-4*ga(h-506+4*b,3)-6*ga(h-527+b*3,1.75)
            light+=ss(.18,.8,a)*(-7*ga(joint-.32,.09)+3*ga(joint+.21,.10))*hand
            light+=7*ga(h-504+3*np.cos(f*tau),5)*ss(.25,.97,a)-9*ss(532,551,h)
            if s<0:
                nail=ga(joint,.335)*ga(h-541+12*(u2-.38)**2,4.6)*ss(.08,.65,a)
                c+=nail[:,None]*[25,10,11]
            top=ss(.102,.015,v)
            light-=top*21
            c=mix(c,at(302+43*np.sin(u*tau),221+6*np.sin(u*tau))*.78,top*ss(29,56,abs(y)))
            if s>0:light+=ga(h-308-3*b,1.5)*14-ga(h-304-3*b,1.8)*21+ss(305,341,h)*(3*np.sin(h*.93+3*b)+3*np.sin(h*.42+1.3*a))*ss(479,434,h)
        else:
            light+=ss(.04,.28,v)*4*np.sin(u*tau+.25)
            light+=7*ga(v-.8,.115)*ss(.05,.88,b)-6*ga(v-.54,.049)
        return add(c,light)
    raise RuntimeError(area)
atlas=np.zeros((1024,1024,3),np.float32);mask=np.zeros((1024,1024),bool)
for area in boxes:
    ij,U,W,A=fields(area)
    rgb=paint(area,U,W,A)
    atlas[ij]=rgb
    mask[ij]=True
# Cool, slightly faded hand tint; preserve the darkest painted accents.
a=atlas[mask]
lum=a@[.28,.55,.17]
a=np.clip(a*.93+lum[:,None]*.07,0,255)
a=a*[.965,1.004,1.036]+[4.,6.,15.]
atlas[mask]=a+rng.normal(0,1.34,(len(a),1))
print('coverage',mask.sum()/1024**2)
# Extrude texel colours for bilinear filtering and mip levels.
for i in range(12):
    a=atlas.copy();m=mask.copy()
    for axis,by in [(0,1),(0,-1),(1,1),(1,-1)]:
        fill=np.roll(mask,by,axis)&~m
        a[fill]=np.roll(atlas,by,axis)[fill];m[fill]=True
    atlas,mask=a,m
atlas[~mask]=[147,108,112]
def savepix(name,a,fmt='PNG'):
    h,w=a.shape[:2]
    im=bpy.data.images.new(name,width=w,height=h,alpha=False)
    b=np.ones((h,w,4),np.float32);b[:,:,:3]=np.clip(a[::-1],0,255)/255.
    im.pixels.foreach_set(b.ravel())
    im.filepath_raw=str(root/name);im.file_format=fmt
    scene.render.image_settings.file_format=fmt
    scene.render.image_settings.quality=97
    im.save_render(str(root/name),scene=scene)
    bpy.data.images.remove(im)
# A final dry-brush accent on the edges of value changes.
around4=sum(np.roll(atlas,d,axis) for d in (-1,1) for axis in (0,1))*.25
atlas+=np.clip(atlas-around4,-10,10)*.68
savepix('tmp/silk.jpg',atlas,'JPEG')
tex=bpy.data.images.load(str(root/'tmp/silk.jpg'))
mat=bpy.data.materials.new('Rose de minuit')
mat.use_nodes=True;mat.use_backface_culling=True
nodes=mat.node_tree.nodes;link=mat.node_tree.links.new
img=nodes.new('ShaderNodeTexImage');img.image=tex
nodes.active=img
link(img.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])
me.materials.append(mat)
