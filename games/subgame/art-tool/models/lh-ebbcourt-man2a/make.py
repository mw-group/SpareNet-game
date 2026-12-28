"""Run via node blender.mjs make.py. Default builds all deliverables.
Optional runs: ref, clay, grid, test, reach or eval for pose/contact diagnostics.
Add repaint to reuse tmp/geo.npz when editing only the paint layers.
"""
import os,sys,bpy
from mathutils import Vector
import numpy as np
from math import sin,cos,pi
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.getcwd())
for folder in ('tmp','out'):os.makedirs(folder,exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/man2a.glb'))
obj=bpy.data.objects['soft']
rig=obj.parent
rig.data.pose_position='REST'
print(os.getcwd(),args,[(o.name,o.type) for o in sc.objects],len(obj.data.polygons))
print('local',obj.matrix_world, 'rig',rig.matrix_world)
print([(c.name,c.domain) for c in obj.data.color_attributes])
print([(b.name,tuple(round(x,4) for x in b.head_local),tuple(round(x,4) for x in b.tail_local)) for b in rig.data.bones])
print([ (a.name,tuple(a.frame_range)) for a in bpy.data.actions])
print([ (a.name,a.mute) for a in rig.animation_data.nla_tracks])
verts=np.array([v.co[:] for v in obj.data.vertices])
print(verts.min(0),verts.max(0))
def camera():
 c=bpy.data.cameras.new('cam')
 cam=bpy.data.objects.new('cam',c)
 sc.collection.objects.link(cam)
 sc.camera=cam
 c.type='ORTHO'
 sc.render.engine='BLENDER_WORKBENCH'
 sc.display.shading.light='FLAT'
 sc.display.shading.color_type='VERTEX'
 sc.display.shading.show_specular_highlight=False
 sc.view_settings.view_transform='Standard'
 sc.render.film_transparent=True
 sc.render.resolution_percentage=100
 sc.display.render_aa='16'
def snap(angle,path,w,h,height,target=(0,0,.94),elev=0):
 cam=sc.camera
 cam.data.ortho_scale=height*max(1,w/h)
 d=Vector((sin(angle)*cos(elev),-cos(angle)*cos(elev),sin(elev)))
 cam.location=Vector(target)+5*d
 cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
 sc.render.resolution_x=w
 sc.render.resolution_y=h
 sc.render.filepath=os.path.abspath(path)
 bpy.ops.render.render(write_still=True)
if 'ref' in args:
 camera()
 for i in range(4):snap(i*pi/2,'tmp/r%d.png'%i,404,860,2.13)
 sys.exit()
from sculpt import V,W,F,UV,groups
import bmesh
from mathutils.bvhtree import BVHTree
def create():
    data=bpy.data.meshes.new('athlete')
    data.from_pydata((V*.001).tolist(),[],F)
    obj.data=data
    data.update()
    uv=data.uv_layers.new(name='Paint')
    uv.data.foreach_set('uv',np.array([(x/1024,1-y/1024) for patch in UV for x,y in patch],dtype='f').ravel())
    bm=bmesh.new();bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY')
    bm.to_mesh(data);bm.free();data.update()
    for poly in data.polygons:poly.use_smooth=True
    for b in rig.data.bones:obj.vertex_groups.new(name=b.name)
    for i,w in enumerate(W):
        for j,v in w.items():obj.vertex_groups[j].add([i],float(v),'REPLACE')
    print('verts',len(data.vertices),'triangles',len(data.polygons))
    return data
data=create()
T=np.array([p.vertices[:] for p in data.polygons])
bvh=BVHTree.FromPolygons(V,T,all_triangles=True)
def check(v,t,b):
    errs=[]
    for i,j in b.overlap(b):
        if i>j and not (set(t[i]) & set(t[j])):errs.append((i,j))
    assert not errs, errs[:3]
    print('intersections',len(errs))
    for i,j in errs:print(t[i],t[j],v[t[i]].mean(axis=0).round(1),v[t[j]].mean(axis=0).round(1))
check(V,T,bvh)
def distance_check():
    smallest=1000
    nearby=0
    for k,v in enumerate(V):
        for q,n,j,r in bvh.find_nearest_range(v,5):
            if k in T[j]:continue
            if n.dot(data.vertices[k].normal)<0.4:continue
            smallest=min(r,smallest)
            if r<4:
                print('close',round(r,2),v.round(1),T[j])
                nearby+=1
    print('clearance check',smallest,nearby)
    assert not nearby
distance_check()
if 'clay' in args:
    camera()
    sc.display.shading.color_type='SINGLE';sc.display.shading.light='STUDIO'
    sc.display.shading.show_cavity=True;sc.display.shading.cavity_type='WORLD'
    for i,angle in enumerate([0,pi/2,pi,.65]):
        snap(angle,'tmp/c%d.png'%i,500,1060,1.85,(0,0,.87))
    sys.exit()
from sculpt import U
# Bake soft contact shading against the final low mesh.
def ambient(v,n):
    rng=np.random.default_rng(923)
    dirs=rng.normal(size=(264,3))
    dirs=dirs/np.linalg.norm(dirs,axis=1,keepdims=True)
    occ=np.zeros(len(n))
    for i,(p,N) in enumerate(zip(v,n)):
        dot=dirs@N
        for d,k in zip(dirs[dot>.05],dot[dot>.05]):
            hit=bvh.ray_cast(p+N*1.2,d,220)
            if hit[0] is not None:occ[i]+=k*(1-hit[3]/220)/66
    return occ
def bake():
    nn=np.array([v.normal[:] for v in data.vertices])
    occ=ambient(V,nn)
    tv=np.array([u.uv[:] for u in data.uv_layers.active.data]).reshape(-1,3,2)*[1024,-1024]+[0,1024]
    # rasterize surface coordinates, chart rows and cage normals into the atlas
    attrs=np.column_stack((V,nn,occ,U))
    spread=np.zeros((1024,1024,attrs.shape[1]),dtype='f')
    mask=np.zeros((1024,1024),dtype=bool)
    ids=np.zeros((1024,1024),dtype=np.int32)
    for l,(tri,uv) in enumerate(zip(T,tv)):
        a,b,c=uv
        (x,y),(x1,y1)=np.floor([uv.min(axis=0),uv.max(axis=0)]).astype(int)
        q,p=np.mgrid[y:y1+1,x:x1+1]
        u,v=b-a,c-a
        det=u[0]*v[1]-v[0]*u[1]
        assert abs(det)>.001
        s=((p+.5-a[0])*v[1]-(q+.5-a[1])*v[0])/det
        t=((q+.5-a[1])*u[0]-(p+.5-a[0])*u[1])/det
        m=(s>=-1.e-7)&(t>=-1.e-7)&(s+t<=1.0000001)
        I=q[m],p[m]
        spread[I]=np.column_stack((1-s[m]-t[m],s[m],t[m]))@attrs[tri]
        mask[I]=True
        ids[I]=l
    print('UV cover',mask.mean())
    np.savez('tmp/geo.npz',mask=mask,attrs=spread[mask],ids=ids[mask])
if not 'repaint' in args:bake()
import paint
def saveImage(path,rgb,jpeg=False):
    img=bpy.data.images.new('Canvas',width=rgb.shape[1],height=rgb.shape[0],alpha=True)
    img.colorspace_settings.name='sRGB'
    raw=np.ones((*rgb.shape[:2],4),dtype='f')
    raw[...,:rgb.shape[2]]=rgb[::-1]
    img.pixels.foreach_set(raw.ravel())
    sc.render.image_settings.file_format='JPEG' if jpeg else 'PNG'
    sc.render.image_settings.quality=99
    sc.view_settings.view_transform='Standard'
    img.save_render(os.path.abspath(path),scene=sc)
    sc.render.image_settings.file_format='PNG'
    bpy.data.images.remove(img)
saveImage('tmp/wax.jpg',paint.atlas(),True)
img=bpy.data.images.load(os.path.abspath('tmp/wax.jpg'))
mat=bpy.data.materials['wax']
mat.use_nodes=True
n=mat.node_tree.nodes
tex=n.new('ShaderNodeTexImage');tex.image=img
n.active=tex
mat.node_tree.links.new(tex.outputs[0],n.get('Principled BSDF').inputs['Base Color'])
data.materials.append(mat)
camera()
sc.display.shading.color_type='TEXTURE'
for i,angle in enumerate([0,pi/2,pi,-.66]):
    snap(angle,'tmp/m%d.png'%i,538,1110,1.84,(0,0,.87))
for i,angle in enumerate([0,.79,2.5]):
    snap(angle,'tmp/f%d.png'%i,680,680,.51,(0,0,1.51),.055)
def pose(name,frame):
    rig.data.pose_position='POSE'
    rig.animation_data.action=None
    for bone in rig.pose.bones:
        bone.matrix_basis.identity()
    ac=bpy.data.actions[name]
    rig.animation_data.action=ac
    rig.animation_data.action_slot=ac.slots[0]
    sc.frame_set(frame)
    bpy.context.view_layer.update()
    return np.array([v.co[:] for v in obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices])
def readpix(path):
    im=bpy.data.images.load(os.path.abspath(path))
    p=np.empty((*tuple(im.size)[::-1],4),dtype='f')
    im.pixels.foreach_get(p.ravel())
    bpy.data.images.remove(im)
    return p[::-1]
def grid():
    h,w=246,292
    img=np.ones((13*h,6*w,3),dtype='f')*.91
    sc.display.render_aa='8'
    for i,ac in enumerate(bpy.data.actions):
        for j,frame in enumerate(np.rint(np.linspace(*ac.frame_range,6)).astype(int)):
            p=pose(ac.name,int(frame))
            angle=[0,.83,1.5,-.37,2.46,-1.11][j]
            mid=(p.max(0)+p.min(0))*.5
            width=np.ptp(p[:,0]*cos(angle)+p[:,1]*sin(angle))
            ht=max(np.ptp(p[:,2]),width*h/w)+.19
            snap(angle,'tmp/ac.png',w,h,ht,mid,.07)
            pix=readpix('tmp/ac.png')
            img[i*h:(i+1)*h,j*w:(j+1)*w]=pix[...,:3]*pix[...,3:]+.91*(1-pix[...,3:])
    saveImage('tmp/actions.png',img)
if 'grid' in args:grid()
def test():
    for i,(act,frame,ang) in enumerate([('ready',15,.55),('block',12,.64),('cheer',15,2.73),('run',6,-.88),('spike',8,.9),('idle',42,-1.57),('sad',22,.35),('pass',9,-.2)]):
        p=pose(act,frame)
        mid=(p.max(0)+p.min(0))*.5
        snap(ang,'tmp/test%d.png'%i,640,860,2,mid,.095)
if 'test' in args:test()
def evaluate():
    for ac in bpy.data.actions:
        cnts=[]
        locs=[]
        for frame in range(int(ac.frame_range[0]),int(ac.frame_range[1])+1):
            p=pose(ac.name,frame)
            b=BVHTree.FromPolygons(p,T,all_triangles=True)
            errors=[(i,j) for i,j in b.overlap(b) if i>j and not (set(T[i]) & set(T[j]))]
            cnts.append((len(errors),frame))
            locs.extend([tuple(sorted((int(V[T[i],2].mean()//100),int(V[T[j],2].mean()//100)))) for i,j in errors])
        import collections
        print('contacts',ac.name,max(cnts),len([s for s,i in cnts if s]),collections.Counter(locs).most_common(8))
if 'eval' in args:evaluate()
if not args or 'deliver' in args:
    import package_glb
    package_glb.export(obj)
    package_glb.verify()
    # Render the actual packaged mesh, UVs and actions after a clean reimport.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(package_glb.final))
    obj=bpy.data.objects['soft'];rig=obj.parent
    rig.data.pose_position='REST'
    mat=obj.data.materials[0]
    nodes=mat.node_tree.nodes
    nodes.active=next(n for n in nodes if n.type=='TEX_IMAGE')
    camera()
    sc.display.shading.color_type='TEXTURE'
    sc.display.render_aa='16'
    bpy.context.view_layer.update()
    print('import back',len(obj.data.polygons),len(bpy.data.actions),len(rig.data.bones))
    def sheet():
        H=1340;Y,X=np.mgrid[0:H,:1600]
        paper=np.ones((H,1600,3),dtype='f')*[.955,.96,.93]
        paper+=np.expand_dims(.013*np.cos((Y-600)/400)-.009*((X-800)/800)**2,2)
        paper[905:]=np.array([.809,.904,.878])+.032*np.cos((Y[905:]-1110)/138)[...,None]
        def contact(cx,cy,r,h,alpha):
            d=np.exp(-((X-cx)/r)**2-((Y-cy)/h)**2)[...,None]*alpha
            paper[:]=paper*(1-d)+np.array([.13,.26,.29])*d
        def place(px,cy,w,h,angle,mid,scl,tilt):
            snap(angle,'tmp/sample.png',w*2,h*2,h/scl,mid,tilt)
            src=readpix('tmp/sample.png')
            src[...,:3]*=src[...,3:]
            src=src.reshape(h,2,w,2,4).mean((1,3))
            x0=int(px-w/2);y0=int(cy-h/2)
            box=paper[y0:y0+h,x0:x0+w]
            box[:]=box*(1-src[...,3:])+src[...,:3]
            yy,xx=np.where(src[...,3]>.5)
            print('crop',px,xx.min(),xx.max(),yy.min(),yy.max())
        for i,(angle,px) in enumerate([(0,200),(pi/2,600),(pi,1000),(.58,1400)]):
            contact(px,853,138,17,.13)
            for s in [-1,1]:
                contact(px+s*cos(angle)*62-18*sin(angle),852,53,8,.23 if i!=1 else .16)
            place(px,450,400,880,angle,(0,-.001,.86865),462,.022)
        moments=[('ready',17,-.42,0,243),('dive',11,-1.21,235,574),('run',5,.94,603,839),
                 ('set',11,-.36,839,1050),('serve',8,.47,1050,1314),('cheer',12,-.43,1314,1600)]
        for i,(act,fr,theta,left,right) in enumerate(moments):
            p=pose(act,fr)
            tilt=.08
            u=Vector((cos(theta),sin(theta),0))
            v=Vector((-sin(theta)*sin(tilt),cos(theta)*sin(tilt),cos(tilt)))
            hor=p@u;ver=p@v;w=right-left
            c=(np.asarray(u)*(hor.min()+hor.max())+np.asarray(v)*(ver.min()+ver.max()))*.5
            scl=min((w-22)/np.ptp(hor),340/np.ptp(ver),202 if i==0 else 191)
            offset=[0,48,3,18,8,21][i]
            floor=1296
            cy=floor-np.ptp(ver)*scl/2-offset
            cx=(left+right)/2
            contact(cx,floor,104 if i!=1 else 181,12,.13)
            hh=int(np.ptp(ver)*scl)+20
            place(cx,cy,w,hh,theta,c,scl,tilt)
        saveImage('out/sheet.png',paper)
    sheet()
    # Perspective gameplay review from three, five and eight metres.
    sc.camera.data.type='PERSP'
    sc.camera.data.lens=34
    sc.camera.data.sensor_fit='VERTICAL'
    previews=[]
    for dist,act,fr,ang,elev in [(3,'idle',23,.18,.045),(5,'ready',13,pi,.24),(8,'run',8,pi-.24,.24)]:
        p=pose(act,fr)
        mid=(p.min(0)+p.max(0))*.5
        d=Vector((sin(ang)*cos(elev),-cos(ang)*cos(elev),sin(elev)))
        cam=sc.camera
        cam.location=Vector(mid)+dist*d
        cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        sc.render.resolution_x=320;sc.render.resolution_y=540
        sc.render.filepath=os.path.abspath('tmp/away.png')
        bpy.ops.render.render(write_still=True)
        pix=readpix('tmp/away.png')
        previews.append(pix[...,:3]*pix[...,3:]+np.array([.95,.94,.88])*(1-pix[...,3:]))
    saveImage('tmp/distance.png',np.concatenate(previews,axis=1))
if 'reach' in args:
    for i,(act,fr,ang) in enumerate([('set',11,0),('block',10,pi),('set',13,1.28),('cheer',13,.4)]):
        p=pose(act,fr)
        mid=rig.pose.bones['armR'].head
        snap(ang,'tmp/reach%d.png'%i,480,470,.52,mid,0)
