from mathutils import Vector
# AO rays into the actual rest cage. Sample evenly distributed directions on a Fibonacci sphere.
def occlusion():
    if 'cache' in args and os.path.exists('tmp/ao.npy'):
        return np.load('tmp/ao.npy')
    bvh=BVHTree.FromPolygons([v.co for v in me.vertices],co.tolist(),all_triangles=True)
    nd=220
    dirs=[]
    for i in range(nd):
        z=1-2*(i+.5)/nd
        r=math.sqrt(1-z*z)
        dirs.append(Vector((r*cos(i*2.39996),r*sin(i*2.39996),z)))
    out=[]
    for v in me.vertices:
        o=v.co+v.normal*.003
        occ=0
        for d in dirs:
            w=v.normal.dot(d)
            if w<0:continue
            p,n,idx,t=bvh.ray_cast(o,d,.145)
            if p:occ+=w*(1-t/.145)**1.6
        out.append(min(.95,4*occ/nd))
    np.save('tmp/ao.npy',out)
    return out
def loadpic(pic):
    im=bpy.data.images.load(path(pic),check_existing=False)
    width,height=im.size[:]
    arr=np.empty(width*height*4,dtype='f')
    im.pixels.foreach_get(arr)
    return arr.reshape(height,width,4)[::-1,:,:3]*255
art=loadpic('concept.png')
# Recover crisp edges at 1:1 from the turnaround before evaluating the projection.
avg=sum(np.roll(art,(i,j),axis=(0,1)) for i in [-2,0,2] for j in [-2,0,2])/9
art=np.clip(art+.62*(art-avg),0,255)
def ref(u,v):
    u,v=np.broadcast_arrays(u,v)
    u=np.clip(u,0,art.shape[1]-2)
    v=np.clip(v,0,art.shape[0]-2)
    i=u.astype(int);j=v.astype(int)
    a=mix(art[j,i],art[j,i+1],(u-i)[:,None])
    b=mix(art[j+1,i],art[j+1,i+1],(u-i)[:,None])
    return mix(a,b,(v-j)[:,None])
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def g(x,w=1):return np.exp(-(x/w)**2)
def C(c):return np.array(c,dtype='f')
def tint(src,rgb,a):return mix(C(src),C(rgb),np.clip(a,0,1)[:,None])
def mul(rgb,amount):return rgb*amount[:,None]
def grad(q,stops):
    t=np.array(stops)
    return np.stack([np.interp(q,t[:,0],col) for col in t.T[1:]],axis=1)
def shade(label,data):
    x,y,z,nx,ny,nz,u,v,w,ao=data.T
    X=abs(x);ax=abs(nx)
    nx,ny,nz=(data[:,3:6]/np.maximum(.04,np.linalg.norm(data[:,3:6],axis=1))[:,None]).T
    light=.72*nz-.14*nx-.23*ny+.13*ax
    angle=np.arctan2(x,-y)
    noise=1.9*np.sin(.57*x+.22*y+1.5*z)*np.sin(1.4*x+.7*y-.3*z)+1.25*np.cos(2*x+2*y+z)+1.2*np.sin(.36*x+.45*y+z)
    dark=.51
    if label in ('skin','nose','neck'):
        light0=np.clip(.55+.43*light-.28*ao,0,1)
        rgb=grad(light0,[(0,108,42,30),(.56,184,83,45),(1,242,152,88)])
        rgb+=mul(C([23,-2,0]),g(z-237,27))
        if label!='neck':
            # Round over the projected cheeks and chin. Compress near the temples
            U=np.minimum(X,np.interp(z,[155,180,210,240,254,269,278,287,294],[54,64,68,68,68,59,46,31,17]))
            Z=np.clip(z,165+7*smooth(38,60,X),288)
            U=np.minimum(66,U+.007*np.maximum(U-37,0)**2*g(z-206,14))
            Z=np.maximum(Z,165.5)
            facecol=ref(241.1+np.sign(x)*U,Z)
            fore=tint([158,65,34],[213,104,55],g(x,57)*.76)
            facecol=tint(facecol,fore,smooth(166,163,z-.031*X))
            facecol+=mul(C([22,25,19]),g(z-211,5)*g(X-27,7))
            facecol+=mul(C([22,21,16]),g(z-227,2)*g(X-5,3))
            facecol-=mul(C([18,14,10]),g(z-165,5)*g(x+24,32))
            facecol+=mul(C([9,10,10]),1-smooth(60,80,X))
            fac=smooth(1,33,-y)*smooth(294,283,z)*smooth(76,60,X)
            rgb=tint(rgb,facecol,fac)
            rgb+=mul(C([14,10,7]),g(z-268,4)*g(x,15))
            rgb+=mul(C([13,16,16]),g(z-230,3)*g(X-57,7))
            rgb-=mul(C([11,6,3]),g(z-241,5)*g(X-15,12))
            dark=.19
            noise*=.42
    elif label=='ear':
        rgb=grad(light, [(-1,135,49,27),(0,188,76,41),(1,239,118,65)])
        src=ref(241+np.sign(x)*np.clip(X-5,74,94),np.clip(z,216,252))
        src=tint(src,[173,65,33],smooth(246,254,z)*smooth(85,94,X))
        base=grad(.55+.43*light-.28*ao,[(0,108,42,30),(.56,184,83,45),(1,242,152,88)])+mul(C([23,-2,0]),g(z-237,27))
        rgb=tint(base,rgb,smooth(75,85,X))
        rgb=tint(rgb,src,smooth(-2,-15,y)*smooth(74,85,X))
        rgb+=mul(C([31,20,15]),g(z-215,7)*smooth(76,93,X)+.6*g(y-2,4)*smooth(78,100,X))
        dark=.27
    elif label in ('hair','curl'):
        a=angle*9+.71*np.sin(.097*z+angle*3)-.05*z
        b=.36*np.sin(a)+.16*np.sin(2.1*a)+.1*np.sin(4*a+.11*z)+.06*np.sin(9*a)
        f=light*.48+.21*np.sin(.073*z+angle*4)+b
        rgb=grad(f,[(-1,29,15,23),(-.42,42,21,25),(0,60,30,29),(.66,85,43,31),(1.2,133,66,41)])
        if label=='curl':
            tex=ref(np.clip(x+241,183,231),np.clip(z,140,161))
            rgb=tint(rgb,tex,smooth(-.1,-.8,ny)*smooth(132,146,z)*.66)+mul(C([23,9,2]),g(v-.57,.4))
            rgb+=mul(C([34,18,10]),np.cos(w*7+.7*u)*.39+g(w-.21,.35)*g(u-1.6,.7))
            rgb+=mul(C([25,14,9]),g(z-152+(.016*(x+34)**2),2.4)*g(x+45,18))
        else:
            tex=ref(1088-x*.82,np.clip(z,195,238))
            rgb=tint(rgb,tex,smooth(0,59,y)*.38)
            wave=angle*10+np.sin(z*.075+1.4*np.sin(angle*2))+.014*z
            rgb+=mul(C([20,10,5]),(np.cos(wave)*.72+.18*np.sin(wave*4)+.27*np.sin(wave*2.4))*g(z-185,54))
            rgb-=mul(C([16,8,6]),g(z-159-.15*x-15*(-np.cos(angle)),10))
            rgb+=mul(C([25,10,3]),g(z-194+13*np.sin(angle*7+1.2),9)*g(y,40))
        dark=.71
    elif label=='cap':
        # Scalloped vertical tucks, warmer edges and reflected color at the underturn.
        phase=8*np.arctan2(x-16,-y)-np.interp(u,[0,1,2,3,4,5],[0,.48,1.2,1.92,3.04,4.32])
        flutes=.5+.5*np.cos(phase+.24*np.sin(.11*z+angle)+.36)
        rad=np.hypot(x-16,y)
        f=flutes**4*smooth(12,91,rad)
        q=.68+.38*nz-.06*ny-.14*nx-.345*f+.07*np.sin(phase)*smooth(19,97,rad)
        q-=.15*g(rad-107,13)*smooth(99,130,z-.25*x)
        q+=.038*np.sin(phase*3+.043*z)+.013*np.cos(phase*6+.071*z)
        rgb=grad(q,[(-.2,134,69,56),(.29,199,131,109),(.55,238,192,163),(.76,255,229,199),(.92,255,244,218),(1.2,255,255,243)])
        dark=.39
    elif label=='band':
        h=z-.16*x+18*np.maximum(0,np.cos(angle))-5*np.maximum(0,-np.cos(angle))
        q=.6+.34*light-.48*g(h-122,7)+.19*g(h-147,3)-.37*g(h-142,1.4)+.15*g(h-144,1)
        rgb=grad(q,[(-.5,88,39,28),(.12,171,102,69),(.45,231,179,138),(.83,255,235,202),(1.3,255,250,218)])
        dark=.42
    elif label in ('shirt','sleeve'):
        f=.55+.49*light+.13*np.cos(.04*x+.05*z)+.04*np.sin(x*.2-y*.17+.10*z)
        if label=='shirt':
            f+=-.29*g(z-446-3*np.sin(.08*x+.06*y),4)+.12*g(z-439+.11*x,6)-.31*g(z-454,5)
            f-=.23*g(X-52,5)*smooth(336,370,z)*smooth(0,-17,y)
        else:
            f+=.063*np.sin(.17*u+.1*v+.06*w)-.20*g(u-94-4*np.sin(.11*v),5)+.09*g(u-76+.14*w,8)
            f-=.10*g(u+v*.22-w*.17-67,3.8)*smooth(26,-12,w)
            f+=.07*g(u+v*.22-w*.17-61,5)*smooth(26,-12,w)
            f-=.18*g(u-92,6)
        rgb=grad(f,[(-.3,124,48,7),(.16,186,80,5),(.46,231,114,5),(.8,255,159,15),(1.22,255,206,65)])
        if label=='shirt':
            # bib with stitched binding and neck straps
            width=46+.048*(z-357)+5*smooth(432,460,z)
            bib=smooth(-.8,1,width-X)*smooth(354,356,z)*smooth(-10,-22,y)
            bibc=ref(241+x*46/width,np.clip(z,356,459))
            bibc=tint(bibc,[249,215,181],smooth(42,35,X)*smooth(387,376,z))
            bibc+=mul(C([12,10,10]),g(z-359,1.7))
            bibc-=mul(C([27,34,26]),g(z-365,1)+g(z-356,6)*g(X-22,14))
            bibc-=mul(C([31,43,39]),g(X-width+6,1)*(.55+.45*np.sin(z*1.18)))
            bibc=mul(bibc,.99+.09*light)
            strap=smooth(6,4,abs(X-35-.5*(z-345)))*smooth(370,350,z)*smooth(0,-30,y)
            rgb=tint(rgb,[255,216,170],strap)
            rgb=tint(rgb,bibc,bib)
            tex=ref(1088-x*.9,np.clip(z,341,450))
            fold=z-419-.36*X+2*np.sin(x*.133)
            tex+=mul(C([26,20,7]),g(fold,5)-g(fold-8,5))
            tex+=mul(C([18,14,6]),g(z-393+.32*X,8)-g(z-401+.32*X,6))
            rgb=tint(rgb,tex,smooth(9,40,y)*.57)
        if label=='sleeve':
            d=(X-61-.083*(z-348))*.93-(y*.033)
            seam=g(d,1.75)-g(d-3,1.9)*.74
            rgb-=mul(C([29,28,12]),seam*smooth(396,354,z))
            rgb-=mul(C([25,16,6]),g(u-98,8.3))
        dark=.54
    elif label in ('scarf','knot'):
        f=.49+.4*light-.16*np.sin(.36*z+.09*x+.12*y)-.15*g(z-332,3)
        rgb=grad(f,[(-.3,102,19,15),(.25,171,28,13),(.63,222,41,15),(.91,255,70,24),(1.25,255,134,63)])
        if label=='knot':
            color=ref(np.clip(241+x,210,272),np.clip(z,321,375))
            rgb=tint(rgb,color,.84*smooth(-53,-68,y)*smooth(18,9,X))
            rgb+=mul(C([33,19,11]),(.84*np.cos(X*.38-z*.16)+.46)*smooth(11,22,X))
            rgb-=mul(C([34,24,18]),g(X-11,2)*g(z-342,14))
        else:
            rgb=tint(rgb,ref(1088-x*.9,np.clip(z,301,326)),.64*smooth(15,36,y))
        dark=.53
    elif label=='cuff':
        f=.60+.39*light+.054*np.sin(u*.39-.037*v)+.20*g(u-111-.04*w,5)-.14*g(u-132-.14*w,2.5)-.19*g(u-141,6)
        rgb=grad(f,[(-.2,163,53,6),(.31,221,123,17),(.6,255,178,35),(.89,255,210,62),(1.1,255,239,103)])
    elif label in ('forearm','hand'):
        f=.49+.48*light-.48*g(u-141,12)+.15*g(u-160,14)+.06*np.cos(w*.11+u*.09)
        rgb=grad(f,[(-.4,100,35,23),(.21,157,58,32),(.54,195,81,41),(.92,234,126,71),(1.3,255,153,88)])
        if label=='hand':
            nail=0
            for t,l in [(-21.3,254),(-7.1,258),(7.1,256),(21.3,248),(-42,229)]:
                nail=nail+smooth(1.28,.68,((w-t)/3.4)**2+((u-l+4.5)/4)**2)
            rgb=tint(rgb,[255,158,100],nail*smooth(-.1,.72,ax)*.69)
            rgb+=mul(C([22,12,7]),g(v-8,7)*g(u-226,8)*np.cos((w-7)*.448))
        dark=.56
    elif label in ('apron','belt','hem','bow','loop'):
        f=.65+.32*light+.08*np.sin(.29*z+.085*x)
        if label in ('apron','hem'):
            f+=.13*np.sin(.11*x+.028*z)-.17*g(X-1,8)
        rgb=grad(f,[(-.35,138,74,57),(.08,180,113,82),(.41,222,169,131),(.67,250,211,173),(1.1,255,248,218)])
        if label in ('apron','hem'):
            front=smooth(-.14,-.65,ny)
            if label=='hem':front*=.4
            spr=np.interp(z,[486,577,628,677],[0,3.5,4.5,6])
            left=np.maximum(0,(X-spr))*np.interp(z,[464,510,612,677],[1.04,1.03,1.05,1.06])
            col=ref(241+np.sign(x)*np.minimum(left, np.interp(z,[458,499,595,675],[61,66,75,83])),np.clip(z+1.5,459,675))
            # Two independently stitched patch pockets, the right one has a wheat ear
            sx=(X-38-.03*(z-509))*1.84
            sy=(z-493)*1.12+492
            m=smooth(481,490,z)*smooth(583,570,z)
            zx=np.where(x>0,sx,np.minimum(-20,-abs(sx)))
            zx=np.where(x>0,np.where(sx<-29,sx,sx*.92+4),zx)
            source=ref(241+np.clip(zx,-65,61),np.clip(sy,479,593))
            col=tint(col,source,m)
            col=mul(col,1-.112*g(X-spr,3.8)+.054*light+.037*np.cos(x*.138+.011*z))
            rgb=tint(rgb,col,front)
            rgb=tint(rgb,[224,92,26],.81*smooth(5.5,3.6,np.minimum(abs(z-640+2*(X/85)**2),abs(z-657+2*(X/85)**2))))
            rgb+=mul(C([20,15,13]),g(X-spr-2,1.1))
        if label in ('bow','loop'):
            U=1088-x
            Z=np.clip(z,462,555)
            col=ref(np.clip(U,1034,1144),Z)
            mask=smooth(509,499,z) if label=='loop' else smooth(488,481,z)*smooth(19,12,X)
            rgb=tint(rgb,col,.84*mask*smooth(49,69,y))
            if label=='bow':rgb+=mul(C([9,11,8]),np.sin(X*.43-z*.13))
        dark=.38
    elif label=='trouser':
        f=.53+.47*light+.07*np.cos(X*.18+z*.04)-.21*g(z-660+7*np.sin(y*.057),6)+.08*g(z-682+.4*y,12)-.31*g(z-704,5)
        f-=.2*g(X,25)+.2*smooth(0,-36,y)
        rgb=grad(f,[(-.25,42,17,20),(.15,61,29,25),(.5,89,43,27),(.92,126,70,45),(1.18,155,92,55)])
        seam=y-2*np.sin(z*.089)+3
        rgb+=mul(C([19,12,6]),g(X-46,20)*g(z-681,13)-g(z-658+.25*X,6)-g(X-5,18))
        rgb+=mul(C([18,9,6]),(g(seam-4,2)-1.4*g(seam,1.6))*smooth(60,73,X))
        dark=.64
    elif label=='gaiter':
        f=.51+.52*light+.082*np.cos(z*.18)+.27*g(z-712,7)-.22*g(z-741,7)-.16*g(y+3,1.7)*smooth(57,79,X)
        rgb=grad(f,[(-.1,129,45,12),(.27,189,88,10),(.56,231,133,21),(.95,255,182,48),(1.3,255,225,90)])
    elif label=='boot':
        f=.47+.52*light-.34*g(z-747,10)+.24*g(z-795,10)*smooth(-43,-77,y)-.11*g(z-815,5)-.13*g(X,30)
        rgb=grad(f,[(-.25,83,21,16),(.26,135,30,18),(.6,173,41,19),(.92,217,60,27),(1.26,253,108,60)])
        seam1=y+3+4*np.sin(z*.08)
        seam2=y+41+np.maximum(795-z,0)*.74-4*g(z-814,10)
        rgb+=mul(C([32,18,10]),(g(seam1+3,1.9)-g(seam1,1.8))*smooth(54,71,X)+.85*g(seam2+3,2)-1.3*g(seam2,2.1))
        rgb+=mul(C([30,15,7]),g(z-814,1.2))
        rgb+=mul(C([33,20,10]),g(seam1+4,1.0)*np.cos(1.3*z)+g(z-799,4)*g(X-36,12)*smooth(-66,-96,y))
        seam3=z-786-.018*(X-44)**2
        rgb+=mul(C([22,12,7]),(g(seam3-2,2.5)-g(seam3+1,1.7))*smooth(17,30,y))
    elif label in ('sole','tread'):
        f=.43+.34*light+.15*np.sin(x*.74+y*.83)*smooth(825,834,z)+.72*g(z-820,1.4)
        rgb=grad(f,[(-.3,30,14,21),(.32,52,23,24),(.92,89,44,28),(1.36,163,87,37)])
        rgb+=mul(C([22,12,10]),np.sin((y-.49*abs(X-44))*.45)*smooth(832,837,z))
    else:raise Exception(label)
    return np.clip(mul(rgb,1-ao*dark)+noise[:,None],0,255)
def bake():
    av=occlusion()
    props=np.array([(*verts[i],*me.vertices[k].normal[:],*uvdata[i],av[k]) for k,i in enumerate(old)],dtype='f')
    scale=2
    size=scale*1024
    ids,bary=raster(size)
    val=np.zeros((size,size,4),'f')
    for label in set(labels):
        mask=np.where((ids>=0)&(lname[ids]==label))
        V=props[co[ids[mask]]]
        samples=np.einsum('ij,ijk->ik',bary[mask],V)
        val[mask]=np.column_stack([shade(label,samples)/255,np.ones(len(samples))])
    raw=val.reshape(1024,scale,1024,scale,4).sum(axis=(1,3))
    raw[:,:,:3]/=np.maximum(1,raw[:,:,3:])
    raw[:,:,3]=np.minimum(1,raw[:,:,3])
    for _ in range(13):
        empty=raw[:,:,3]==0
        if not empty.any():break
        for axis in [0,1]:
            for side in [1,-1]:
                fill=np.roll(raw,side,axis=axis)
                keep=empty&(fill[:,:,3]>0)
                raw[keep]=fill[keep];empty[keep]=False
    raw[raw[:,:,3]==0]=[.51,.23,.11,1]
    im=bpy.data.images.new('paint',width=1024,height=1024,alpha=False)
    im.pixels.foreach_set(raw.ravel())
    im.update()
    im.filepath_raw=path('tmp/bakery.jpg')
    im.file_format='JPEG'
    scene.render.image_settings.quality=99
    im.save(quality=99)
if 'reuse' not in args:bake()
tex=bpy.data.images.load(path('tmp/bakery.jpg'),check_existing=False)
mat=bpy.data.materials.get('wax') or bpy.data.materials.new('wax')
mat.use_nodes=True
nodes=mat.node_tree.nodes
nodes.clear()
pbr=nodes.new('ShaderNodeBsdfPrincipled')
out=nodes.new('ShaderNodeOutputMaterial')
img=nodes.new('ShaderNodeTexImage')
img.image=tex
nodes.active=img
mat.node_tree.links.new(img.outputs[0],pbr.inputs['Base Color'])
mat.node_tree.links.new(pbr.outputs[0],out.inputs[0])
me.materials.clear()
me.materials.append(mat)
