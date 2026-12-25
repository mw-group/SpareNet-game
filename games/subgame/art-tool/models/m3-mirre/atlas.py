import numpy as np, bpy, os
import form as m
from math import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def pack():
    # Split free rectangles after each placement and drop contained ones.
    def attempt(scale,sort,metric):
        specs=[]
        for k,(w,h) in m.tiles.items():
            f=1
            if k in ['portrait']:f=1.26
            if k in ['lining','base','under','soleR','soleL','collar']:f=.69
            if k.startswith(('digit','leg','thumb','fore','ear','palm','sleeve')):f=.82
            if k.startswith(('plait','bow')):f=.85
            if k=='wicker':f=1.1
            specs.append((k,int(scale*f*w)+10,int(scale*f*h)+10))
        specs.sort(reverse=True,key=lambda s:sort(*s[1:]))
        rects=[(0,0,1024,1024)];loc={}
        for k,w,h in specs:
            best=min(((metric(r-l-W,b-t-H),l,t,W,H,rot) for l,t,r,b in rects for W,H,rot in [(w,h,0),(h,w,1)] if r-l>=W and b-t>=H),default=None)
            if best is None:return
            _,x,y,a,b,rot=best
            loc[k]=(x+5,y+5,a-10,b-10,rot)
            new=[]
            for L,T,R,B in rects:
                if x>=R or x+a<=L or y>=B or y+b<=T:new.append((L,T,R,B));continue
                if L<x:new.append((L,T,x,B))
                if T<y:new.append((L,T,R,y))
                if R>x+a:new.append((x+a,T,R,B))
                if B>y+b:new.append((L,y+b,R,B))
            new=list(set(new))
            rects=[s for s in new if not any(l<=s[0] and t<=s[1] and r>=s[2] and b>=s[3] and (l,t,r,b)!=s for l,t,r,b in new)]
        return loc
    for scale in np.arange(.96,.65,-.007):
        for sort in [max,lambda a,b:a*b,lambda a,b:a+b,min]:
            for metric in [lambda dx,dy:(min(dx,dy),max(dx,dy)),lambda dx,dy:dx*dy]:
                loc=attempt(scale,sort,metric)
                if loc:
                    print('tiles',len(loc),round(scale,4),'face',loc['portrait'])
                    return loc
    raise RuntimeError()
def unwrap(o,faces):
    me=o.data
    loc=pack()
    uv=np.array(m.tex)
    assert uv.min()>=0 and uv.max()<=1
    mapped=[]
    for k,t in zip(m.tags,uv):
        x,y,w,h,rot=loc[k]
        if rot:t=t[:,::-1]*[1,-1]+[0,1]
        mapped.append([x,y]+t*[w,h])
    mapped=np.array(mapped)
    layer=me.uv_layers.new(name='Paint')
    loops=np.array([p.vertices[:] for p in me.polygons])
    ids=np.argwhere(loops[:,:,None]==faces[:,None,:])[:,-1].reshape(len(faces),3)
    uv=mapped[np.arange(len(ids))[:,None],ids]
    layer.data.foreach_set('uv',np.ascontiguousarray(uv/[1024,-1024]+[0,1],dtype='f').ravel())
    me.update()
    return mapped

def ambient(me):
    tree=BVHTree.FromPolygons([p.co for p in me.vertices],[t.vertices[:] for t in me.polygons],all_triangles=True)
    rays=[]
    for i in range(108):
        a=i*2.39996;z=(i+.5)/54-1;r=sqrt(1-z*z)
        rays.append(Vector((r*cos(a),r*sin(a),z)))
    attr=[]
    for v in me.vertices:
        n=v.normal
        p=v.co+n*.002
        occ=0;total=0
        for d in rays:
            c=d.dot(n)
            if c<.01:continue
            total+=c
            dep=tree.ray_cast(p,d,.25)[3]
            if dep is not None:occ+=c*(1-dep/.25)**2
        attr.append([v.co.x*1000,-v.co.y*1000,v.co.z*1000,n.x,-n.y,n.z,occ/total])
    return np.array(attr)
def raster(o,faces,uv,S):
    data=ambient(o.data);uv=uv*S
    pts=np.concatenate([data[faces],np.array(m.tex)],axis=-1)
    ids=np.array([list(m.tiles).index(k) for k in m.tags])
    dim=S*1024
    out=np.zeros((dim,dim,10),np.float32)
    for i,(tri,attr) in enumerate(zip(uv,pts)):
        x,y=tri.min(0).astype(int)
        a,b=tri.max(0).astype(int)
        Y,X=np.mgrid[y:b+1,x:a+1]
        dx=X+.5-tri[0,0];dy=Y+.5-tri[0,1]
        x1,y1=tri[1]-tri[0];x2,y2=tri[2]-tri[0]
        det=x1*y2-y1*x2
        if abs(det)<.001:print('null',i,m.tags[i]);continue
        u=(dx*y2-dy*x2)/det;v=(dy*x1-dx*y1)/det
        ok=(u>=-1.e-7)&(v>=-1.e-7)&(u+v<=1.0000001)
        yy=Y[ok];xx=X[ok]
        out[yy,xx,:9]=attr[0]+(attr[1]-attr[0])*u[ok,None]+(attr[2]-attr[0])*v[ok,None]
        out[yy,xx,9]=ids[i]+1
    print('atlas occupancy',round((out[:,:,9]>0).mean()*100,2))
    return out

def readpic(path):
    im=bpy.data.images.load(os.path.abspath(path),check_existing=False)
    w,h=im.size
    pixels=np.empty(w*h*4,'f')
    im.pixels.foreach_get(pixels)
    bpy.data.images.remove(im)
    return pixels.reshape(h,w,4)[::-1,:,:3]*255
def savepic(a,path,quality=95):
    h,w=a.shape[:2]
    im=bpy.data.images.new('develop',width=w,height=h,alpha=False)
    im.colorspace_settings.name='sRGB'
    pix=np.ones((h,w,4),dtype='f')
    pix[:,:,:3]=np.clip(a[:,:,:3],0,1)
    im.pixels.foreach_set(pix.ravel())
    im.filepath_raw=os.path.abspath(path)
    if path.endswith('jpg'):
        sc=bpy.context.scene
        sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=quality
        sc.view_settings.view_transform='Standard'
        im.file_format='JPEG'
        im.save(quality=quality)
    else:
        im.file_format='PNG';im.save()
    bpy.data.images.remove(im)
def material(o,path):
    im=bpy.data.images.load(os.path.abspath(path),check_existing=False)
    im.pack()
    mat=bpy.data.materials.new('body')
    mat.use_nodes=True;mat.use_backface_culling=True
    bs=mat.node_tree.nodes.get('Principled BSDF')
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im
    mat.node_tree.links.new(tex.outputs[0],bs.inputs['Base Color'])
    mat.node_tree.nodes.active=tex
    o.data.materials.append(mat)
    return im
def paint(obj,faces,uv,S=1):
    import paintbrush,bake
    attr=raster(obj,faces,uv,S)
    paintbrush.sources(readpic('concept.png'),readpic('face.png'))
    pixels=np.zeros((*attr.shape[:2],3),'f')
    mask=attr[:,:,9]>0
    ids=attr[:,:,9].astype(int).ravel()
    sort=np.argsort(ids,kind='stable')
    pix=pixels.reshape(-1,3)
    for i,k in enumerate(m.tiles):
        ix=sort[np.searchsorted(ids,i+1,sorter=sort):np.searchsorted(ids,i+2,sorter=sort)]
        if len(ix):pix[ix]=paintbrush.paint(k,*attr.reshape(-1,10)[ix,:9].T)
    if S==2:
        pixels=bake.expand(pixels,mask.copy(),2)
        pixels=pixels.reshape(1024,S,1024,S,3).mean((1,3))
        mask=mask.reshape(1024,S,1024,S).any((1,3))
    del attr
    pixels=bake.expand(pixels,mask.copy(),10)
    pixels[~pixels.any(2)]=[138,73,47]
    for quality in range(90,70,-1):
        savepic(pixels[::-1]/255,'tmp/mirre.jpg',quality)
        size=os.stat('tmp/mirre.jpg').st_size
        if size<260000:break
    print('jpeg',quality,size)
    return material(obj,'tmp/mirre.jpg')
