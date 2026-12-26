from bake import *
import bpy
from gallery import scene,material,render,flip
from mathutils.bvhtree import BVHTree
from collections import Counter
def groups():
    m=ms[0]
    from paint import layout
    uv=m.uv[m.tri].mean(1)*1024
    uv[:,1]=1024-uv[:,1]
    tags=np.full(len(uv),'',dtype='<U9')
    for tag,(x,y,w,h,*_) in layout.items():
        inside=(uv[:,0]>=x)&(uv[:,0]<=x+w)&(uv[:,1]>=y)&(uv[:,1]<=y+h)
        tags[inside]=tag
    labs=m.labels[m.tri]
    return tags,labs
def check(allposes):
    tags,labs=groups()
    tri=ms[0].tri
    limbs=np.array([t.startswith(('arm','leg','fist','sole')) for t in tags])
    trunk=np.isin(tags,['coat','face','lensL','lensR','crown'])
    distal=limbs&np.any(np.char.startswith(labs,'fore')|np.char.startswith(labs,'hand')|np.char.startswith(labs,'shin')|np.char.startswith(labs,'foot'),axis=1)
    mid=ms[0].V[tri].mean(1)
    outer=limbs&(((abs(mid[:,0])>.278)&(mid[:,2]> .8)) | (mid[:,2]<.69))
    arms=limbs & (mid[:,2]>.85)
    data={}
    for name,(ts,fs) in allposes.items():
        hits={};extra={};edge={}
        for t,f in zip(ts,fs):
            P=ms[0].pose(f)
            def tree(p,tr):return BVHTree.FromPolygons(p.tolist(),tr.tolist(),all_triangles=True)
            a=tree(P,tri[trunk]);b=tree(P,tri[distal])
            for i,j in a.overlap(b):
                hits.setdefault(tags[distal][j]+'/'+tags[trunk][i],set()).add(t)
            u=tree(P,tri[outer])
            for i,j in a.overlap(u):
                edge.setdefault(tags[outer][j]+'/'+tags[trunk][i],set()).add(t)
            for m in ms[1:3]:
                z=tree(m.pose(f),m.tri)
                for i,j in a.overlap(z):
                    extra.setdefault(m.name+'/'+tags[trunk][i],set()).add(t)
        data[name]=[len(set().union(*hits.values())),len(set().union(*extra.values())),len(set().union(*edge.values()))]
        print('check',name,{k:sorted(map(float,v))[:25] for k,v in (hits|extra|edge).items()})
    json.dump(data,open('tmp/bvh.json','w'))
def rgb(c):return tuple(int(c[i:i+2],16) for i in (0,2,4))
ink='202a30'; rust='a03e20'; stock='eeeae0';snow='faf8f2'; faint='777e7a';teal='236358'
def solid(c):
    mat=bpy.data.materials.new(c)
    mat.use_nodes=True
    n=mat.node_tree.nodes.new('ShaderNodeEmission')
    n.inputs[0].default_value=tuple((i/255/12.92 if i<11 else ((i/255+.055)/1.055)**2.4) for i in rgb(c))+(1,)
    mat.node_tree.links.new(n.outputs[0],mat.node_tree.nodes.get('Material Output').inputs[0])
    return mat
def init(W,H,ns):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene(W,H)
    sc=bpy.context.scene
    sc.cycles.samples=ns;sc.cycles.max_bounces=0;sc.cycles.use_adaptive_sampling=False
    sc.cycles.filter_width=1.25
    open('tmp/ref.jpg','wb').write(src.raw(0))
    mat=material(bpy.data.images.load(os.path.abspath('tmp/ref.jpg')))
    global geo,palette,depth
    palette={};geo=[];depth=2100
    for m in ms:
        me=bpy.data.meshes.new(m.name)
        me.from_pydata((m.V*flip).tolist(),[],m.tri.tolist())
        uv=m.uv[m.tri].reshape(-1,2).copy();uv[:,1]=1-uv[:,1]
        me.uv_layers.new().data.foreach_set('uv',uv.astype('f').ravel())
        me.materials.append(mat);me.update();geo.append(me)
def add(data,c=None):
    if c:
        if c not in palette:palette[c]=solid(c)
        data.materials.clear();data.materials.append(palette[c])
    ob=bpy.data.objects.new('proof',data)
    bpy.context.collection.objects.link(ob)
    return ob
def box(x,y,w,h,c):
    global depth
    depth-=.5
    me=bpy.data.meshes.new('paper')
    me.from_pydata([(i,depth,-j) for i,j in [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]],[],[(0,1,2,3)])
    add(me,c)
def text(x,y,t,r=14,c=ink,align='LEFT'):
    d=bpy.data.curves.new('type','FONT')
    d.body=t;d.size=r*1.36;d.align_x=align;d.align_y='CENTER'
    ob=add(d,c);ob.location=(x,-2100,-y);ob.rotation_euler=(pi/2,0,0)
def project(f,cut,az,el,hero=False,z=0):
    R=pitch(-el)@yaw(az)
    origin=v(0,0,0)
    if hero:
        origin=v(0,0,1.65 if not cut else .86)
        view=v(-.38,3.54,2.44)-origin
        R=axes(-np.cross(Z,view),view).T
        D=norm(view)
    d={}
    for i,m in enumerate(ms):
        if i==(3 if cut else 4):continue
        q=(m.pose(f)+z*Z-origin)@R.T
        if hero:q[:,:1]*=D/np.maximum(.42,D-q[:,1:2]);q[:,2]*=D/np.maximum(.42,D-q[:,1])
        d[i]=q
    return d
def dims(d):
    q=np.vstack([r for i,r in d.items() if i!=3])
    l,b=q[:,[0,2]].min(0);r,t=q[:,[0,2]].max(0)
    return v(l,b,r,t)
def draw(d,x,y,sc,top,black=False):
    for i,q in d.items():
        P=q*sc*flip+v(x,0,-y)
        if i==3:
            up=ms[i].V[:,2]>3
            di=P[up].mean(0)-P[~up].mean(0)
            P[up]+=di*((-top-P[up,2:])/di[2])
        mesh=geo[i].copy();mesh.vertices.foreach_set('co',P.astype('f').ravel());mesh.update()
        add(mesh,'030303' if black else None)
def fit(d,x,y,w,h,black=False,p=12,S=None):
    l,b,r,t=dims(d);sc=S or min((w-2*p)/(r-l),(h-2*p)/(t-b))
    draw(d,x+w/2+.5*sc*(r+l),y+h/2+.5*sc*(b+t),sc,y,black)
@lru_cache(None)
def get(name,t):
    ts,fs=poses[name]
    i=np.argmin(abs(ts-t))
    if abs(ts[i]-t)<.00001:return fs[i]
    # Evaluate the glTF local channels at exact, equally spaced times.
    i=ts.searchsorted(t)-1;u=(t-ts[i])/(ts[i+1]-ts[i])
    q={}
    for key,x in streams[name].items():
        a,b=x[i],x[i+1];r=mix(a,b,u)
        if len(a)==4:
            angle=np.arccos(np.clip(unit(a)@unit(b),-1,1))
            if angle>1e-5:r=(sin(angle*(1-u))*a+sin(angle*u)*b)/sin(angle)
        q[key]=[r]
    return exported.pose(q,0)
warnings=[('chisel',38),('cross',38),('peck',23)]
def turn(n,t,a,e=0,hero=False):
    c=clips[n]
    return project(get(n,t),c.cut,a,e,hero,ground(c,t) if hero or n=='drop' else 0)
def strip(n,y,w,h,a,e,hero=False,detail=False):
    c=clips[n];times=np.linspace(0,c.N,12)
    ds=[turn(n,t,a,e,hero) for t in times]
    M=np.stack([dims(d) for d in ds])
    span=M[:,3].max()-M[:,1].min()
    sc=min((w-12)/max(M[:,2]-M[:,0]),(h-14)/span)
    base=y+h/2+.5*sc*(M[:,3].max()+M[:,1].min())
    for j,d in enumerate(ds):
        l,b,r,t=M[j]
        if j:box(w*j,y+8,1,h-16,'d2cec3')
        draw(d,w*(j+.5)+sc*(r+l)*.5,base,sc,y)
        if detail:text(w*j+5,y+h-10,'%04.2f'%(times[j]/30),12,faint)
def proofs(round):
    w,h=245,266
    for idx,(a,e,hero) in enumerate([(0,0,False),(90,0,False),(0,0,True)]):
        init(w*12,h*12+310,3)
        for j,n in enumerate(clips):
            y=j*h
            box(0,y,w*12,h,stock if j%2 else snow)
            text(11,y+16,n,17)
            strip(n,y,w,h,a,e,hero,True)
        box(0,h*12,w*12,310,'fffefa')
        for j,(n,t) in enumerate(warnings):
            for k,(q,r) in enumerate([(a,e),(-41,6),(74,2)]):
                fit(turn(n,t,q,r,hero and not k),j*w*4+k*w*1.33,12*h,w*1.33,310,True)
        render('tmp/%s-%s.png'%(round,['front','side','hero'][idx]))
def accents(round):
    w,h=354,331
    init(w*7,h*9,5)
    for j,(n,ts) in enumerate([('chisel',[38,41,42,42.25,43.5,45,53]),('cross',[38,42,42.5,43.35,44,45,49]),('cross',[50,52,53,54,55.5,57,60]),('peck',[23,27,28.6,29.5,30.5,31.5,37])]):
        for k,a in enumerate((26,86)):
            y=h*(2*j+k)
            box(0,y,w*7,h,snow if k else stock)
            for l,t in enumerate(ts):
                fit(turn(n,t,a,6),l*w,y,w,h)
                text(w*l+12,y+21,n+'  /  '+str(t),14)
    box(0,h*8,w*7,h,stock)
    for j,(n,t,a) in enumerate([('notice',12,21),('drop',12,69),('drop',73,62),('open',66,15),('killed',22,28),('die2',43,69),('die2',72,63)]):
        fit(turn(n,t,a,14),j*w,h*8,w,h)
    render('tmp/'+round+'-detail.png')
def sheet(ns):
    W=1600;hh=211;y0=671;B=y0+hh*12
    init(W,B+710,ns)
    box(0,0,W,83,ink)
    text(30,44,'THE RECARVER',36,snow)
    text(1570,44,'MOTION STUDY      /      12 ACTIONS       +       30 FPS',17,stock,'RIGHT')
    box(0,83,W,535,'ded9cd')
    for i,(a,label) in enumerate([(0,'FRONT'),(90,'PROFILE'),(180,'BACK'),(-38,'THREE QUARTERS')]):
        d=project(anchors[0],False,a,0)
        fit(d,342*i,83,342,481,p=15,S=259)
        text(171+i*342,586,label,16,ink,'CENTER')
    box(1368,83,232,535,'bec9c2')
    for j,D in enumerate([3,8]):
        f=project(anchors[0],False,-18,4)
        for q in f.values():
            q[:,2]-=.5
            q[:,[0,2]]*=D/np.maximum(.1,D-q[:,1:2])
        fit(f,1368,83+288*j,232,[258,173][j],p=4,S=313/D)
        text(1484,345+241*j,str(D)+' m     /     UNLIT',15,ink,'CENTER')
    box(0,618,W,53,teal);text(29,645,'ACTION INDEX     /     30 FPS',19,snow)
    text(1570,645,'TWELVE EVEN SAMPLES PER ACTION',15,snow,'RIGHT')
    angles=[(4,4),(28,3),(-14,5),(-9,4),(33,18),(-24,4),(29,6),(-14,4),(17,5),(-38,2),(-18,8),(34,9)]
    hits={'chisel':'1.40 - 1.50','cross':'1.40 - 1.50     /     1.80 - 1.90','peck':'0.95 - 1.05'}
    for j,(n,c) in enumerate(clips.items()):
        y=y0+hh*j
        color=teal if j<6 else rust
        box(0,y,W,hh,snow if j%2==0 else stock)
        box(0,y,W,34,'d9dad0' if j<6 else 'e2d4c5')
        box(0,y,8,34,color)
        text(21,y+18,'%02d'%(j+1),15,color)
        text(67,y+17,n,20)
        if n in hits:text(274,y+18,'HIT     '+hits[n]+' s',15,rust)
        text(1571,y+17,('ROPE BREAK' if n=='drop' else 'HANG' if j<6 else 'FLOOR')+'       /       %.2f s'%(c.N/30),15,color,'RIGHT')
        strip(n,y+34,W/12,hh-34,*angles[j])
    box(0,B,W,52,teal)
    text(27,B+26,'THE BLOW',21,snow)
    text(1570,B+26,'MALLET CONTACT     /     FULL REACH',15,stock,'RIGHT')
    box(0,B+52,W,258,'e1ded4')
    for j,(n,t,end) in enumerate([('chisel',42.25,45),('cross',43.35,45),('cross',54,57),('peck',28.6,31.5)]):
        x=400*j
        if j:box(x,B+65,1,222,'aaa99f')
        for k,u in enumerate((t,end)):
            fit(turn(n,u,[44,63,68,48][j],5),x+200*k,B+52,200,216,p=10)
        text(x+200,B+282,n+'     /     %.2f  -  %.2f s'%(t/30,end/30),15,ink,'CENTER')
    B+=310
    box(0,B,W,55,ink);text(27,B+28,'HELD WARNINGS' ,21,snow)
    text(1570,B+28,'SILHOUETTE      /      FRONT   +   TURN',15,stock,'RIGHT')
    box(0,B+55,W,345,snow)
    for j,(n,t) in enumerate(warnings):
        for k,a in enumerate([0,63 if n!='cross' else -43]):
            fit(turn(n,t,a,1),j*W/3+k*W/6,B+55,W/6,300,True,10)
        text(267+j*W/3,B+370,n+'      /      %.2f s'%(t/30),18,ink,'CENTER')
    render('out/sheet.png')
def review(allposes,round,ns):
    global poses,streams,exported
    poses=allposes
    exported=File(out)
    streams={an['name']:exported.tracks(an)[1] for an in exported.doc['animations']}
    check(poses)
    import report
    open('tmp/ref.jpg','wb').write(src.raw(0))
    texture=tuple(bpy.data.images.load(os.path.abspath('tmp/ref.jpg')).size)
    report.metrics(poses,json.load(open('tmp/bvh.json')),texture)
    proofs(round);accents(round);sheet(ns)
