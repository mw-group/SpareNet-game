import numpy as np,bpy,bmesh,math,os
import sculpt,rig
from mathutils.bvhtree import BVHTree
from collections import Counter,defaultdict
from mathutils import Vector

def pack(boxes):
    # pack non-overlapping rectangular charts with ten pixels between
    def attempt(scale,order,score):
        free=[(0,0,1016,1016)]
        rect={}
        for name in order:
            w,h=[int(x*scale)+10 for x in boxes[name]]
            choices=[]
            for x,y,a,b in free:
                if w<=a and h<=b:
                    choices.append((score(x,y,a,b,w,h),x,y,w,h,False))
                if h<=a and w<=b:
                    choices.append((score(x,y,a,b,h,w),x,y,h,w,True))
            if not choices:return
            _,x,y,w,h,rotate=min(choices)
            rect[name]=(x+9,y+9,w-10,h-10,rotate)
            left=[]
            for u,v,a,b in free:
                if u>=x+w or v>=y+h or u+a<=x or v+b<=y:left.append((u,v,a,b));continue
                if x>u:left.append((u,v,x-u,b))
                if y>v:left.append((u,v,a,y-v))
                if x+w<u+a:left.append((x+w,v,u+a-x-w,b))
                if y+h<v+b:left.append((u,y+h,a,v+b-y-h))
            free=[r for r in set(left) if not any(q!=r and q[0]<=r[0] and q[1]<=r[1] and q[0]+q[2]>=r[0]+r[2] and q[1]+q[3]>=r[1]+r[3] for q in left)]
        return rect
    for scale in np.arange(1.18,.66,-.01):
        for key in [lambda a:max(a),lambda a:a[0]*a[1],lambda a:sum(a)]:
            order=sorted(boxes,key=lambda n:-key(boxes[n]))
            for score in [lambda x,y,a,b,w,h:(min(a-w,b-h),max(a-w,b-h)),lambda x,y,a,b,w,h:(a*b-w*h,y+h),lambda x,y,a,b,w,h:(y+h,x)]:
                r=attempt(scale,order,score)
                if r:
                    print('layout',scale);return r
def create(arm):
    p,skin,faces=sculpt.build()
    rect=pack(sculpt.charts)
    names=list(sculpt.charts)
    n=np.array([names.index(t[1]) for t in faces])
    coords=np.array([t[2] for t in faces],float)
    uv=coords[:,:,:2].copy()
    for j,key in enumerate(names):
        ix=n==j
        a=uv[ix];a-=a.min((0,1));a/=a.max((0,1))
        coords[ix,:,:2]=a
        x,y,w,h,r=rect[key]
        if r:a=a[:,:,[1,0]]
        uv[ix]=a*[w,h]+[x,y]
    m=bpy.data.meshes.new('body')
    m.from_pydata(p,[],[f[0] for f in faces]);m.update()
    o=bpy.data.objects.new('body',m)
    bpy.context.scene.collection.objects.link(o)
    c=m.attributes.new('cloth','INT','FACE'); c.data.foreach_set('value',np.ascontiguousarray(n,'i'))
    layer=m.uv_layers.new(name='Linen')
    layer.data.foreach_set('uv',np.ascontiguousarray(uv/[1024,-1024]+[0,1],'f').ravel())
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    print('volume',bm.calc_volume(signed=True))
    bm.to_mesh(m);bm.free()
    for f in m.polygons:f.use_smooth=True
    m.update()
    for b in arm.data.bones:o.vertex_groups.new(name=b.name)
    for i,w in enumerate(skin):
        for b,t in w.items():
            if t>.001:o.vertex_groups[b].add([i],t,'REPLACE')
    rig.bind(o,arm)
    order=np.array([[list(t[0]).index(i) for i in f.vertices] for t,f in zip(faces,m.polygons)])
    coords=coords[np.arange(len(n))[:,None],order]
    return o,names,n,coords

def contacts(o,arm,names,ids,allframes=False):
    dg=bpy.context.evaluated_depsgraph_get()
    m=o.data
    polys=[tuple(f.vertices) for f in m.polygons]
    def test():
        eo=o.evaluated_get(dg)
        v=[p.co.copy() for p in eo.data.vertices]
        tree=BVHTree.FromPolygons(v,polys,all_triangles=True)
        pairs=defaultdict(list)
        # Check the evaluated skin at each original frame, not just rest.
        for j,pt in enumerate(v):
            for pos,no,idx,dist in tree.find_nearest_range(pt,.004):
                if j in polys[idx]:continue
                if no.dot(eo.data.vertices[j].normal)>.62:
                    raise AssertionError(('clearance',j,idx,dist))
        for a,b in tree.overlap(tree):
            if a>=b or set(polys[a]).intersection(polys[b]):continue
            pairs[names[ids[a]],names[ids[b]]].append((a,b))
        return pairs
    rig.action(arm,None,1)
    pairs=test()
    for key,lst in pairs.items():
        print('REST',key,len(lst),[(polys[a],polys[b]) for a,b in lst[:4]])
    contacts_found=bool(pairs)
    for a in bpy.data.actions:
        counts=Counter();frames={}
        for i in range(1,round(a.frame_range[1])+1,1 if allframes else 8):
            rig.action(arm,a.name,i)
            for k,lst in test().items():
                if counts[k]<len(lst):
                    counts[k]=len(lst)
                    frames[k]=(i,polys[lst[0][0]],polys[lst[0][1]])
        print(a.name,'intersections by panel',dict(counts))
        contacts_found |= bool(counts)
        for k,val in frames.items():
            if counts[k]>len(pairs.get(k,[])):print(k,*val)
    rig.action(arm,None,1)
    assert not contacts_found
def pixels(path):
    im=bpy.data.images.load(os.path.abspath(path),check_existing=False)
    w,h=im.size
    buf=np.empty(h*w*4,'f')
    im.pixels.foreach_get(buf)
    bpy.data.images.remove(im)
    return buf.reshape(h,w,4)[::-1].copy()
def save(pic,path):
    h,w=pic.shape[:2]
    im=bpy.data.images.new('proof',width=w,height=h,alpha=False)
    im.pixels.foreach_set(np.ascontiguousarray(pic,dtype='f').ravel())
    im.file_format='PNG';im.filepath_raw=os.path.abspath(path);im.save()
    bpy.data.images.remove(im)
def preview(body,arm,final=False):
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH'
    sc.render.film_transparent=True;sc.display.render_aa='8'
    sh=sc.display.shading
    sh.light='FLAT';sh.color_type='TEXTURE';sh.show_cavity=False;sh.show_specular_highlight=False
    sc.view_settings.view_transform='Standard'
    cam=bpy.data.objects.new('Proof',bpy.data.cameras.new('Proof'));sc.collection.objects.link(cam);sc.camera=cam
    def shot(w,h,angle,mid,scale,clip=None,f=1,dist=None):
        rig.action(arm,clip,f)
        a=math.radians(angle)
        ray=Vector((math.sin(a),-math.cos(a),.04)).normalized()
        cam.location=Vector(mid)+ray*(dist or 5)
        cam.rotation_euler=(-ray).to_track_quat('-Z','Y').to_euler()
        if dist:cam.data.type='PERSP';cam.data.angle=math.radians(24.8 if dist==1.7 else 51)
        else:cam.data.type='ORTHO';cam.data.ortho_scale=scale
        sc.render.resolution_percentage=100
        sc.render.resolution_x=w;sc.render.resolution_y=h
        sc.render.filepath=os.path.abspath('tmp/view.png')
        bpy.ops.render.render(write_still=True)
        p=pixels('tmp/view.png')
        p[:,:,:3]=p[:,:,:3]*p[:,:,3:]+np.array([.956,.924,.88])*(1-p[:,:,3:])
        p[:,:,3]=1
        return p
    for title,pictures in [
       ('views',[(586 if a!=90 and a!=-90 else 350,700,a,(0,-.076,.90),1.91) for a in (0,90,180,-90)]),
       ('portrait',[(560,565,a,(0,-.115,1.465),.785,None,1,1.7) for a in (0,45,90)]),
       ('reverse',[(560,565,a,(0,-.115,1.465),.785,None,1,1.7) for a in (-45,-90,140)]),
       ('turn',[(458,700,a,(0,-.09,.90),1.91,'idle',70) for a in (0,45,90,-66)]),
       ('actions',[(520,600,a,(0,-.045,.90),1.91,b,f) for a,b,f in ((-25,'idle',16),(20,'talk',9),(-34,'talk',24),(0,'wave',5),(-46,'wave',22))]),
       ('range',[(388,588,a,(0,0,.935),1.91,'idle',42,d) for a,d in ((0,2.0),(-37,4),(140,7),(0,20))])]:
        if title=='range' and not final:continue
        save(np.concatenate([shot(*r) for r in pictures],axis=1)[::-1],'tmp/'+title+'.png')
    # Check the JPEG with the target game's 512-square texture budget.
    tex=next(t for t in body.data.materials[0].node_tree.nodes if t.type=='TEX_IMAGE')
    master=tex.image
    small=master.copy()
    small.scale(512,512)
    tex.image=small
    body.data.materials[0].node_tree.nodes.active=tex
    save(np.concatenate([shot(456,474,a,(0,-.115,1.465),.785,None,1,1.7) for a in (0,45,90,-65)],axis=1)[::-1],'tmp/mobile.png')
    save(np.concatenate([shot(458,648,a,(0,0,.90),1.91,'idle',70,d) for a,d in ((0,2.25),(38,2.25),(127,3),(0,20))],axis=1)[::-1],'tmp/mobile-game.png')
    tex.image=master
    bpy.data.images.remove(small)
    bpy.data.objects.remove(cam,do_unlink=True);rig.action(arm,None,1)
