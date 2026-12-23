# Painted trim library & parametric maps. All colour arithmetic is in display sRGB.
tiles={}
def tile(name,w,h,shader,grain=1):
    tiles[name]=(w,h,shader,grain)
def col(c): return np.array(c,dtype=float)
def field(c):return np.asarray(c)[...,None]
def mix(a,b,k):return a+field(np.clip(k,0,1))*(b-a)
def bump(d,w):return np.exp(-np.square(d/w))
def band(d,w,aa=.004):return np.clip((w-abs(d))/aa+.5,0,1)
def wave(u):return np.cos(TAU*u)
def saw(u):return (u+.5)%1-.5
def stop(y,data):
    return np.stack([np.interp(y,[k[0] for k in data],[k[1][j] for k in data]) for j in range(3)],axis=-1)
gold=col([186,126,61]);hi=col([246,200,125]);umber=col([79,42,27])
cream=col([235,211,170]);rose=col([166,60,50]);wine=col([85,32,32])
coal=col([53,46,47]);steel=col([164,147,132]);silver=col([208,193,174])
moss=col([83,92,57]);brown=col([97,51,36])
def metal(u,v,c=gold):
    return field(.83+.22*wave(u-.24)+.11*wave(3*u-.1)+.095*wave(5*u+.07)+.17*bump(saw(u+.02),.045)+.08*wave(2*v))*c+field(11*bump(saw(u-.05),.022))*col([1,1.4,1.65])
def trim(u,v,c):
    return metal(u,v,c)*field(.78+.22*np.sin(pi*v)+.28*bump(v-.8,.1))
def stipple(u,v,base):
    return base+field(4*wave(3*u-v)+4*wave(v*3+u)+5*wave(v-u*.5))
for t,c in [('brass',gold),('silver',steel),('dark',coal),('leather',brown),('red',rose),('linen',cream),('ink',col([46,33,31])),('silk',wine),('warm',umber),('green',moss)]:
    tile(t,69,26,lambda u,v,c=c:trim(u,v,c))
def rgb_image(path):
    img=bpy.data.images.load(str(root/path))
    w,h=img.size
    data=np.empty(w*h*4,dtype='f')
    img.pixels.foreach_get(data)
    return np.maximum(0,data.reshape(h,w,4)[::-1,:,:3]**(.83))*255
art=rgb_image('paint.png')

def sample(img,x,y):
    x=np.clip(x,0,img.shape[1]-1.001);y=np.clip(y,0,img.shape[0]-1.001)
    i=x.astype(int);j=y.astype(int)
    return mix(mix(img[j,i],img[j,i+1],x-i),mix(img[j+1,i],img[j+1,i+1],x-i),y-j)
def decal(u,v,coords):
    l,t,r,b=coords
    return sample(art,l+(r-l)*u,b+(t-b)*v)
def stamp(name,w,h,coords,tint=(1,1,1)):
    tile(name,w,h,lambda u,v:decal(u,v,coords)*col(tint),.34)
def atlas_uv(t,x,y):
    px,py,w,h=layout[t]
    return (px+float(x)*w)/1024,(py+float(y)*h)/1024
def arrange(scale):
    free=[(1,1,1022,1022)]
    rects={}
    for name,(rw,rh,_,_) in sorted(tiles.items(),key=lambda t:-max(t[1][:2])-.25*min(t[1][:2])):
        w,h=int(rw*scale)+11,int(rh*scale)+11
        valid=[(min(a-w,b-h),max(a-w,b-h),x,y) for x,y,a,b in free if a>=w and b>=h]
        if not valid:return None
        _,_,l,d=min(valid)
        rects[name]=(l+5,d+5,w-10,h-10)
        new=[]
        for x,y,a,b in free:
            if x>=l+w or x+a<=l or y>=d+h or y+b<=d:new.append((x,y,a,b));continue
            if x<l:new.append((x,y,l-x,b))
            if y<d:new.append((x,y,a,d-y))
            if x+a>l+w:new.append((l+w,y,x+a-l-w,b))
            if y+b>d+h:new.append((x,d+h,a,y+b-d-h))
        free=[r for r in set(new) if not any(r!=s and s[0]<=r[0] and s[1]<=r[1] and s[0]+s[2]>=r[0]+r[2] and s[1]+s[3]>=r[1]+r[3] for s in new)]
    return rects
def pack():
    global layout,atlas
    size=sum(w*h for w,h,_,_ in tiles.values())
    for scale in np.arange(min(1.6,1024/sqrt(size)),.3,-.008):
        layout=arrange(scale)
        if layout: break
    print('atlas',len(layout),'areas, scale',scale,'fill',size*scale**2/1024**2)
    rng=np.random.default_rng(631)
    sheet=np.full((1024,1024,4),.22,'f');sheet[:,:,3]=1.
    for t,(x,y,w,h) in layout.items():
        _,_,shader,amt=tiles[t]
        layers=[]
        for s in [.25,.75]:
            for q in [.25,.75]:
                v,u=np.mgrid[0:h,0:w]
                layers.append(shader((u+s)/w,(v+q)/h))
        c=np.mean(layers,axis=0)
        # Small irregular gouache strokes over a low frequency wash
        def noise(sx,sy):
            g=rng.standard_normal((int(h/sy)+5,int(w/sx+h/sy*.25)+5,3))
            return sample(g,u/sx+v/sy*.25,v/sy)[:,:,0]
        f=3.5*noise(10,11)+3.4*noise(5,2)+3*noise(2.4,1.6)+rng.standard_normal((h,w))*4.8
        c=c+field(f*amt)*col([1,.94,.83])
        layer=np.clip(c/255,.045,.998)
        layer=np.where(layer<.04045,layer/12.92,((layer+.055)/1.055)**2.4)
        sheet[y-5:y+h+5,x-5:x+w+5,:3]=np.pad(layer,((5,5),(5,5),(0,0)),mode='edge')
    im=bpy.data.images.new('Alpenglow',1024,1024,alpha=False,float_buffer=True)
    im.pixels.foreach_set(sheet.ravel());im.update()
    scene.render.image_settings.file_format='JPEG'
    im.save_render(str(root/'tmp/Belvedere.jpg'),scene=scene)
    atlas=bpy.data.images.load(str(root/'tmp/Belvedere.jpg'))
