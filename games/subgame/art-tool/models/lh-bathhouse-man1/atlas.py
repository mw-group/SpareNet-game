import numpy as np
import bpy,math
from mathutils import Vector
import shape
from collections import defaultdict
N=1024
regions={}
def box(tag,x,y,w,h):regions[tag]=(x+5,y+5,w-10,h-10)
box('face',0,0,807,235)
box('nose',807,99,137,79)
box('bridge',944,99,80,79)
box('pinL',807,178,135,57)
box('pinR',942,178,82,57)
box('hair',0,235,764,213)
box('knot',764,235,260,162)
box('knotneck',764,397,140,51)
box('blouse',0,448,546,219)
box('coat',0,667,494,117)
box('obi',0,895,460,54)
box('neck',0,949,250,36)
box('jaw',0,985,250,39)
for i,lr in enumerate('LR'):
    box('ear'+lr,807+108*i,0,108,99)
    box('pinroot'+lr,904+60*i,397,60,51)
    box('sleeve'+lr,546+239*i,448,239,164)
    box('rim'+lr,546+239*i,612,239,55)
    box('pants'+lr,494+265*i,667,265,117)
    box('grip'+lr,148*i,784,148,111)
    box('arm'+lr,296+128*i,784,128,111)
    box('calf'+lr,552+107*i,784,107,111)
    box('foot'+lr,766+129*i,784,129,111)
    box('sole'+lr,460+177*i,895,177,54)
    box('base'+lr,814+105*i,895,105,129)
    box('palm'+lr,250,949+37*i,196,37)
    box('temple'+lr,446+184*i,949,184,75)
def uv(n,u,v):
    if n.startswith('base'):
        u,v=(.5+.5*math.sin(2*math.pi*u)*(1-v), .5+.5*math.cos(2*math.pi*u)*(1-v))
    if n=="gripR":v=(v+.04)/.80
    if n=='face':
        u=np.interp(u,[0,.25,.3125,.5,.6875,.75,1],[0,.076,.14,.50,.86,.924,1])
    if n=='hair':u=np.interp(u,[0,.25,.5,.75,1],[0,.23,.5,.77,1])
    if n.startswith(('rim','pin','temple')):u,v=v,u
    x,y,w,h=regions[n]
    return (x+w*u)/N,(y+h*v)/N
def layout(me):
    layer=me.uv_layers.new(name='Lacquer')
    for p,n,us in zip(me.polygons,shape.tags,shape.U):
        for j,(u,v) in zip(p.loop_indices,us):layer.data[j].uv=uv(n,u,v)
def ao(me,tree):
    k=92
    rays=[Vector((math.sqrt(1-z*z)*math.cos(j*2.39996),math.sqrt(1-z*z)*math.sin(j*2.39996),z)) for j in range(k) for z in [(j+.5)*2/k-1]]
    vals=[]
    for v in me.vertices:
        n=v.normal;o=v.co+n*.002
        light=0
        for d in rays:
            dot=n.dot(d)
            if dot>0:
                _,_,_,h=tree.ray_cast(o,d,.25)
                if h!=None:light+=dot*max(0,1-math.sqrt(h/.25))
        vals.append(min(1,light*4/k))
    vals=np.array(vals)
    links=np.array([e.vertices[:] for e in me.edges])
    def soften(x,t):
        i,j=links.T
        avg=(np.bincount(i,x[j],len(x))+np.bincount(j,x[i],len(x)))/(np.bincount(i,minlength=len(x))+np.bincount(j,minlength=len(x)))
        return x*(1-t)+avg*t
    return soften(vals,.21)
def bake(me,tree,shader):
    me.calc_loop_triangles()
    occ=ao(me,tree)
    normals=np.array([tuple(v.normal) for v in me.vertices])
    # each bake samples world position, smooth normal, ambient occlusion, local pattern coordinates
    def data(v):
        return (*[i*1000 for i in v.co],*normals[v.index],occ[v.index])
    dat=np.array([data(v) for v in me.vertices])
    layer=me.uv_layers.active.data
    local={}
    for p,n,us in zip(me.polygons,shape.tags,shape.U):
        by_uv={tuple(np.round(np.array(uv(n,u,v))*N,2)):(u,v) for u,v in us}
        for j in p.loop_indices:
            q=tuple(np.round(np.array(layer[j].uv)*N,2))
            local[j]=by_uv[min(by_uv,key=lambda r: (q[0]-r[0])**2+(q[1]-r[1])**2)]
    surfaces=defaultdict(list)
    for tri in me.loop_triangles:surfaces[shape.tags[tri.polygon_index]].append(tri)
    im=np.zeros((N,N,3))
    valid=np.zeros((N,N),bool)
    for name,triangles in surfaces.items():
        xs=[];ys=[];vals=[]
        for tri in triangles:
            ij=np.array(tri.loops);vv=np.array(tri.vertices)
            XY=np.array([layer[j].uv[:] for j in ij])*N-.5
            vs=np.column_stack((dat[vv],np.array([local[j] for j in ij])))
            lt,bt=np.ceil(XY.min(0)-.001).astype(int)
            rt,tp=np.floor(XY.max(0)+.001).astype(int)
            if rt<lt or tp<bt:continue
            y,x=np.mgrid[bt:tp+1,lt:rt+1]
            b=np.linalg.inv(np.column_stack((XY,np.ones(3))))
            weights=x[:,:,None]*b[0]+y[:,:,None]*b[1]+b[2]
            idx=np.all(weights>=-1e-5,axis=-1)
            xs.append(x[idx]);ys.append(y[idx]);vals.append(weights[idx]@vs)
        x=np.concatenate(xs);y=np.concatenate(ys);d=np.vstack(vals)
        d[:,3:6]/=np.maximum(.001,np.linalg.norm(d[:,3:6],axis=1,keepdims=True))
        im[y,x]=shader(name,*d.T)
        valid[y,x]=True
    print('coverage',np.mean(valid))
    for i in range(9):
        grown=valid.copy()
        for axis,k in [(1,1),(1,-1),(0,1),(0,-1)]:
            f=np.roll(valid,k,axis=axis)&(~grown)
            im[f]=np.roll(im,k,axis=axis)[f]
            grown|=f
        valid=grown
    srgb=np.clip(im/255,0,1)
    pixels=np.ones((N,N,4),dtype=np.float32)
    pixels[:,:,:3]=np.where(srgb>.04045,((srgb+.055)/1.055)**2.4,srgb/12.92)
    img=bpy.data.images.new('Koume',N,N,alpha=False,float_buffer=True)
    img.pixels.foreach_set(pixels.ravel())
    img.update()
    import os
    path=os.path.abspath('tmp/Koume.jpg')
    sc=bpy.context.scene;sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=97
    sc.render.dither_intensity=0
    img.save_render(filepath=path,scene=sc)
    return bpy.data.images.load(path)
