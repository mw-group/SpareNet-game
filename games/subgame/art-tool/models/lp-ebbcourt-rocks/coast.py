import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from forms import stack,cut
def unit(x): return x/np.maximum(1e-12,np.linalg.norm(x,axis=-1,keepdims=True))
def check(X,F):
    used={}
    for i,tri in enumerate(F):
        for a,b in zip(tri,np.roll(tri,-1)):
            if (a,b) in used:print("repeated",int(a),int(b))
            used[a,b]=i
    print("NF",len(F),"NV",len(X),"unpaired",[(int(a),int(b)) for a,b in used if (b,a) not in used])
    bvh=BVHTree.FromPolygons(X,F,all_triangles=True)
    print("Intersections",[(F[i].tolist(),F[j].tolist()) for i,j in bvh.overlap(bvh) if i<j and not set(F[i])&set(F[j])])
    a,b,c=X[F].transpose(1,0,2)
    n=np.cross(b-a,c-a)
    print('down',F[:-37][unit(n[:-37])[:,2]<-.18])
    print('flipped bottom',F[-37:][unit(n[-37:])[:,2]>0])
    edge=X[F]-X[np.roll(F,1,axis=1)]
    print('shortest',np.linalg.norm(edge,axis=2).min(),'min height',np.min(np.linalg.norm(n,axis=1)/np.linalg.norm(edge,axis=2).max(1)))
    print("short",F[np.linalg.norm(n,axis=1)/np.linalg.norm(edge,axis=2).max(1)<.021])
    print("acute",[(int(a),int(b),round(float(unit(n)[i]@unit(n)[used[b,a]]),2)) for (a,b),i in used.items() if a<b and unit(n)[i]@unit(n)[used[b,a]]<-.78])
    return unit(n)
def clay(app,s):
    n=check(s.X,s.F)
    d=app.mesh('study',s.X,s.F)
    attr=d.color_attributes.new('paint','FLOAT_COLOR','CORNER')
    c=(.35+.48*n.dot(unit(np.array([-.55,-.33,.88]))))[:,None]+[.09,.04,.01]
    attr.data.foreach_set('color',np.c_[np.maximum(c,.048),np.ones(len(c))].repeat(3,axis=0).astype('f').ravel())
    m,nt,e=app.emit('clay')
    node=nt.nodes.new('ShaderNodeVertexColor');node.layer_name='paint'
    nt.links.new(node.outputs[0],e.inputs[0]);d.materials.append(m)
    for i,(az,el) in enumerate([(0,8),(32,25),(90,8),(180,12),(255,14),(0,90)]):
        app.view(d,400+(i%2)*800,257+514*(i//2),760,468,az,el)
    app.render('tmp/clay.png',1600,1542)
from forms import sandbar,headland
from maps import flatten,chart,raster
from paint import surf,expand,baked_frame,stone,interpolate
def setimage(pixels,filename):
    im=bpy.data.images.new('Tide',width=1024,height=1024,alpha=False)
    im.colorspace_settings.name='sRGB'
    im.pixels.foreach_set(np.concatenate([np.clip(pixels/255,0,1),np.ones((1024,1024,1))],-1).astype('f').ravel())
    im.update()
    im.file_format='JPEG'
    im.filepath_raw=filename
    im.save(quality=98)
    bpy.data.images.remove(im)
    return bpy.data.images.load(filename)
def shade(im):
    m,nt,e=app.emit("atlas")
    n=nt.nodes.new('ShaderNodeTexImage')
    n.image=im;nt.links.new(n.outputs[0],e.inputs[0])
    return m
def model(verts,f,uv,m):
    d=app.mesh('hard',verts,f)
    u=d.uv_layers.new(name='Tide')
    u.data.foreach_set('uv',(uv/1024).astype('f').ravel())
    d.materials.append(m)
    return d

def fit(s,ref):
    lo,hi=ref.min(0),ref.max(0)
    return lo+(s.X-s.X.min(0))/np.ptp(s.X,axis=0)*(hi-lo)
def paint_cliffs(s,uv,res):
    frame=baked_frame(s,uv)
    xy,fi,bary=raster(uv[s.F[:s.cap]]*(res-1)+.5)
    canv=np.zeros((6,res,res,3),'f');valid=np.zeros((res,res),bool)
    for k in range(0,len(xy),81000):
        idx=slice(k,k+81000)
        px=xy[idx]
        col=stone(s,frame,px/(res-1),fi[idx],bary[idx])
        canv[:,px[:,1],px[:,0]]=col
    valid[xy[:,1],xy[:,0]]=True
    for c in canv:
        expand(c,valid.copy(),4)
    return canv
def atlas(s,h,d,uv,layout,res):
    canv=paint_cliffs(s,uv,res)
    canv[3:]=paint_cliffs(h,uv,res)[3:]
    img=np.full((1024,1024,3),128.,'f')
    valid=np.zeros((1024,1024),bool)
    for i,mapping in enumerate(layout):
        form=d if i==6 else (h if i>2 else s)
        xy,fi,bary=raster(mapping)
        a=fi<form.cap
        if i==6:clr=surf((form.X[form.F[fi[a]]]*bary[a,:,None]).sum(1))
        else:
            p=(uv[form.F[fi[a]]]*bary[a,:,None]).sum(1)
            clr=interpolate(canv[i],p*(res-1))
        x,y=xy.T
        assert not valid[y,x].any(), ("overlap",i)
        valid[y,x]=True
        img[y[a],x[a]]=clr
        img[y[~a],x[~a]]=np.percentile(clr,6,axis=0)
    expand(img,valid,18)
    return setimage(img,str(app.root/'tmp/tide.jpg'))
def studies(models):
    for i,(az,el) in enumerate([(0,8),(32,25),(90,8),(180,12),(255,14),(0,90)]):
        app.view(models[0],400+(i%2)*800,257+514*(i//2),760,468,az,el)
    app.render('tmp/paint.png',1600,1542)
def make(application):
    global app
    app=application
    import stage,paint
    paint.cache_preview=any(x in app.mode for x in ("turn","paint","quick"))
    if "proof" in app.mode:
        models=stage.reimport(app)
        stage.sheet(app,models)
        stage.shore(app,models)
        return
    s=cut(stack());d=sandbar();h=headland()
    if "head" in app.mode:return clay(app,h)
    if 'clay' in app.mode:return clay(app,s)
    uv=flatten(s,1.)
    layout=[chart(d if i==6 else s,i,uv) for i in range(7)]
    mat=shade(atlas(s,h,d,uv,layout,351 if 'quick' in app.mode else 701))
    objects=[]
    for i,name in enumerate(app.names):
        form=d if i==6 else (h if i>2 else s)
        v=fit(form,app.ref[name][1])
        objects.append(model(v,form.F,layout[i],mat))
    if not any(x in app.mode for x in ("turn","paint","quick")):
        import delivery
        for i,name in enumerate(app.names):
            delivery.export(name,objects[i],(d if i==6 else s).cap,app.ref[name])
        delivery.audit(app)
        models=stage.reimport(app)
        stage.sheet(app,models)
        stage.shore(app,models)
        return
    if "paint" in app.mode:studies(objects)
    else:turnaround(objects)

def turnaround(models):
    for i,d in enumerate(models):
        for j,(az,el) in enumerate([(0,9),(92,21),(194,12),(319,30)]):
            if i==6:el=[53,44,22,80][j]
            app.view(d,200+j*400,116+i*232,382,210,az,el)
    app.render('tmp/turn.png',1600,1624,bg=(.73,.85,.86),samples=5)
