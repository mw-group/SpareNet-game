"""Bake the three concept projections plus the portrait study and edge strokes on the cage."""
import numpy as np, os, sys

def read(name):
    if 'bpy' in sys.modules:
        import bpy
        im=bpy.data.images.load(os.path.abspath(name))
        a=np.empty(im.size[0]*im.size[1]*4,'f')
        im.pixels.foreach_get(a)
        return a.reshape(im.size[1],im.size[0],4)[::-1,: ,:3]@np.array([.25,.65,.1],'f')*255
    from PIL import Image
    return np.array(Image.open(name).convert('L'),float)

def sm(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def lerp(a,b,t):return a+(b-a)*t
def at(img,x,y):
    x=np.clip(x,0,img.shape[1]-1.01);y=np.clip(y,0,img.shape[0]-1.01)
    i=x.astype(int);j=y.astype(int)
    return lerp(lerp(img[j,i],img[j,i+1],x-i),lerp(img[j+1,i],img[j+1,i+1],x-i),y-j)
def grain(x,y):
    def val(a,b):
        o=np.sin(a*13.124+b*53.7)*43104.93
        return (o%1)*2-1
    i=np.floor(x);j=np.floor(y)
    return lerp(lerp(val(i,j),val(i+1,j),x-i),lerp(val(i,j+1),val(i+1,j+1),x-i),y-j)
def paint(d,A,B,*,underpainting=False):
    x,y,h,nx,ny,nz,fx,fy,bx,by,sx,sy,sd,fb,rim,head,shade,ax,ay,az=d.T
    N=np.stack([nx,ny,nz])
    nx,ny,nz=N/np.maximum(.0001,np.linalg.norm(N,axis=0))
    # Interpolate between studies across the plane breaks
    front=at(A,fx,fy);side=at(A,sx,sy);back=at(A,bx,by)
    mask=head>.998
    front[mask]=at(B,fx[mask],fy[mask])
    side[mask]=at(B,sx[mask],sy[mask])
    v=lerp(lerp(front,back,sm(-.46,.46,fb)),side,sm(0,1,sd))
    collar=(head>0)&~mask
    collar_t=sm(-35,6,y)
    throat=at(A,361+x*.69,143+(h-132)*.62)*.78
    nape=at(A,1326-.68*x,112+.33*(h-114))*.88
    v[collar]=lerp(throat,nape,collar_t)[collar]
    # dip of the dry brush, dragged across the shoulders and along the limbs
    q=x*.81+1.12*y+.16*h
    dry=grain(q/3,h/17)+.52*grain(q/1.5,h/6)+.3*grain(x+y,h)
    chop=grain((x-y)/21,h/23)
    texture=grain((x+.53*y-.49*h)/5,h/14)
    v=(v-85)*1.085+82
    shade=shade*(.985+.07*nz-.04*nx)
    v*=shade
    v+=3*dry+3*texture
    # painted crests catch the backlight independently of the engine
    # Suppress stray samples at the tips where the opposite hand curls
    finger=sm(504,541,h)*sm(606,591,h)*sm(187,214,abs(x))
    knuckle=grain(y/12,h/15)*10+15*nz+11*texture+9*nx
    v=lerp(v,np.where(x<0,34+.64*knuckle,98+knuckle),finger*.56)
    # build up ink at the left shoulder, keep the ground plane on the right free of detail
    dome=sm(74,102,x)*sm(220,132,h+28*texture*.28)*sm(205,144,x)
    v*=1-.68*dome
    # keep pigment in the turn of the dark shoulder, which has no profile in the study
    shoulder=sm(120,158,x)*sm(229,149,h+8*texture+5*dry)*sm(-.05,.77,nx)
    fibre=at(A,462+.58*(x-155)+.18*y,151+.63*(h-125)+.11*y)
    v=lerp(v,np.minimum(v,.76*fibre+9*texture),shoulder*.95)
    # contact ink in the bends of fingers and toe pads
    digit=sm(526,547,h)*sm(610,590,h)*sm(185,220,np.abs(x))
    v*=1-.39*digit*sm(.25,.96,abs(ny))
    v+=digit*(13*grain(y/7,h/16)+23*sm(.65,.99,abs(nx))*sm(-.35,.3,chop))
    sole=sm(895,918,h)*sm(.32,.75,-nz)
    v=lerp(v,77+19*grain(x/23,y/35)+12*texture+6*dry,sole)
    polish=sm(-122,-144,x)*sm(-235,-204,x)*sm(152,177,h)*sm(316,245,h)*sm(-37,-64,y)
    v=lerp(v,np.maximum(v,221+5*texture+5*dry),.83*polish)
    if underpainting:
        return v*(1-.115*sm(276,330,h)*sm(474,420,h)*sm(200,135,abs(x)))
    hair=sm(48,32,h)*head
    # Thin grazing strokes. Largely dry over the crown and the bunched trousers.
    bristle=.06*dry+.096*chop+.029*texture
    energy=.985*rim+.065*nz-.028*nx+bristle
    energy-=.17*hair
    energy-=.043*sm(195,121,h)
    stroke=sm(.879,1.046,energy)
    crest=sm(.52,.92,rim)*sm(.27,.05,abs(ny))*sm(.38,.73,nz+.44)*sm(-.6,.21,chop)
    stroke=np.maximum(stroke,.66*crest)
    stroke*=1-.24*hair
    # A second, narrower load of chalk skips across the side planes
    stroke=np.maximum(stroke,sm(.75,.96,rim)*sm(.35,.15,abs(ny)+.063*dry)*sm(-.9,-.19,chop+.21*dry))
    pen=grain((x-.48*y)/14,(y+.48*x)/22)
    top=sm(28,10,h+4*pen-3*dry)*sm(-.55,.35,.5*nx+.8*nz+pen*.6)
    stroke=np.maximum(stroke,top)
    lights=sm(145,96,h+8*chop+5*dry)*sm(51,86,x)*sm(.88,.985,nz+.045*dry+.12*chop)
    stroke=np.maximum(stroke,lights)
    # broken accents across the glancing surfaces of the knuckles and feet
    accent=sm(.84,.96,nx*np.sign(x)+.07*dry+.14*chop)
    stroke=np.maximum(stroke,.54*accent*sm(-.02,.49,chop)*digit)
    stroke*=1-.42*digit
    # Frayed edge, with a narrower break over the cloth at the waist
    cloth=sm(246,326,h)*sm(768,667,h)*sm(221,148,abs(x))
    stroke*=1-cloth*(.31+.48*sm(-.5,.53,-chop+.32*dry))
    stroke*=1-.35*hair
    stroke=np.maximum(stroke,sm(.68,.93,rim)*sm(-.05,.42,texture+chop)*sm(.30,.13,abs(ny))*sm(200,225,h)*.68)
    stroke*=1-.20*sm(346,369,h)*sm(478,416,h)*sm(205,150,abs(x))
    # A few strokes placed specifically for the lean. Use normals in the loaded pose
    # so that the glancing ribbon remains visible on both front and back.
    leanedge=sm(.27,.076,abs(ay+.028*dry))
    outer=sm(.32,.84,rim)
    trousers=sm(411,460,h)*sm(746,696,h)*sm(100,132,abs(x))*sm(203,167,abs(x))
    thrust=sm(166,228,abs(x))*sm(468,530,h)*sm(604,584,h)
    boundary=sm(.34,.81,ax*np.sign(x))
    outer=np.maximum(outer,boundary*np.maximum(trousers,thrust))
    scratch=sm(-.48,.20,grain(x/13+y/16,h/23)+.17*dry+.23*texture)
    coverage=leanedge*outer*(.12+.88*scratch)
    stroke*=1-.48*sm(240,341,h)*sm(887,811,h)
    stroke=np.maximum(stroke,coverage*sm(72,114,h)*sm(905,870,h)*.97)
    # Dry, cresting edge on the hair and back of the head
    stroke*=1-.78*hair
    cap=sm(23,9,h+3*dry+3*chop)*sm(.10,.65,nz-.35*nx)*sm(-.55,.38,pen+.43*dry)
    stroke=np.maximum(stroke,cap)
    # shadow on the underside of the rope
    v*=1-.115*sm(276,330,h)*sm(474,420,h)*sm(200,135,abs(x))
    v=lerp(v,np.maximum(v,239+8*texture+6*dry),stroke)
    v=np.clip(v,13,252)
    tint=np.minimum(v/50,1)
    return np.stack([v+4*tint,v+.8*tint,v-4.8*tint],axis=-1)
def bake(m,P,N,F,ix,UV,**kw):
    A=read('concept.png');B=read('portrait.png')
    import motion
    _,pose=motion.skinning(m,ix)
    loaded=pose(P,motion.idle(8))
    a,b,c=loaded[F].transpose(1,0,2)
    normals=np.zeros_like(P)
    q=np.cross(b-a,c-a);q/=np.maximum(1e-12,np.linalg.norm(q,axis=1)[:,None])
    for i in range(3):np.add.at(normals,F[:,i],q)
    normals/=np.maximum(1e-12,np.linalg.norm(normals,axis=1)[:,None])
    extra=np.column_stack((np.array(m.v)[ix],N,np.array(m.tex)[ix],normals))
    size=1024;rgb=np.zeros((size,size,3),float)
    mask=np.zeros((size,size),bool)
    ij=[];field=[];tri_id=[]
    for k,(tri,t) in enumerate(zip(F,UV*size-.5)):
        a,b,c=t;M=np.stack([a-c,b-c]).T
        lo=np.ceil(t.min(0)).astype(int);hi=np.floor(t.max(0)).astype(int)
        y,x=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1].reshape(2,-1)
        uv=(np.linalg.inv(M)@(np.stack([x,y])-c[:,None])).T
        bar=np.column_stack([uv,1-uv.sum(axis=1)])
        valid=(bar>=-1e-7).all(axis=1)
        if not valid.any():continue
        ij.append(np.stack((y[valid],x[valid]),axis=-1))
        field.append(bar[valid]@extra[tri])
        tri_id.append(np.full(valid.sum(),k))
    y,x=np.concatenate(ij).T
    ids=np.concatenate(tri_id)
    mask[y,x]=1
    _,ci,co=np.unique(y*size+x,return_index=True,return_counts=True)
    print('coverage',round(mask.mean(),4),'overpaint',len(x)-mask.sum(),ix[F[ids[ci[co>1]]]][:12])
    rgb[y,x]=paint(np.concatenate(field),A,B)
    for sweep in range(11):
        cnt=np.zeros_like(rgb[:,:,0]);color=np.zeros_like(rgb)
        for axis,shift in ((0,1),(0,-1),(1,-1),(1,1)):
            cnt+=np.roll(mask,shift,axis)
            color+=np.roll(rgb,shift,axis)
        use=(cnt>0)&~mask
        rgb[use]=color[use]/cnt[use,None]
        mask|=use
    rgb[~mask]=[58,54,51]
    return np.clip(rgb,0,255)
def material(ob,rgb):
    import bpy
    im=bpy.data.images.new('ash',width=1024,height=1024,alpha=False)
    im.pixels.foreach_set(np.dstack((rgb/255,np.ones((1024,1024)))).astype('f').ravel())
    im.filepath_raw=os.path.abspath('tmp/ash.jpg')
    im.file_format='JPEG';im.save(quality=98)
    tex=bpy.data.images.load(im.filepath_raw)
    mat=bpy.data.materials.new('Grey office')
    mat.use_nodes=True
    ns=mat.node_tree.nodes
    n=ns.new('ShaderNodeTexImage');n.image=tex
    ns.active=n
    mat.node_tree.links.new(n.outputs[0],ns.get('Principled BSDF').inputs['Base Color'])
    ob.data.materials.append(mat)
    return tex
if __name__=='__main__':
    from PIL import Image
    import form
    a=bake(form.build(),**np.load('tmp/body.npz'))
    Image.fromarray(a[::-1].astype('uint8')).save('tmp/test.jpg',quality=98)
