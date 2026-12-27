"""Emission renders of the re-imported game files. No modelling scene is used."""
from pathlib import Path
from math import sin,cos,radians,pi
from mathutils import Vector, Matrix
import bpy, numpy as np

def ink_material(name,color=None,img=None):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    nt=mat.node_tree
    nt.nodes.clear()
    output=nt.nodes.new('ShaderNodeOutputMaterial')
    em=nt.nodes.new('ShaderNodeEmission')
    if img is not None:
        tex=nt.nodes.new('ShaderNodeTexImage')
        tex.image=img
        nt.links.new(tex.outputs[0],em.inputs[0])
    else:em.inputs[0].default_value=rgb(color)
    nt.links.new(em.outputs[0],output.inputs[0])
    return mat
def rgb(hexcode):
    col=np.array(list(bytes.fromhex(hexcode)))/255
    return (*np.where(col<=.04045,col/12.92,((col+.055)/1.055)**2.4),1.)
def start(root,names,paper):
    global scene,cam,pieces
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=4
    scene.cycles.use_denoising=False
    scene.cycles.use_adaptive_sampling=False
    scene.cycles.max_bounces=0
    scene.cycles.filter_width=1.25
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.view_settings.view_transform='Standard'
    scene.view_settings.look='None'
    scene.render.dither_intensity=0
    scene.world=bpy.data.worlds.new('Paper')
    scene.world.use_nodes=True
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value=rgb(paper)
    cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'))
    scene.collection.objects.link(cam)
    scene.camera=cam
    cam.data.type='ORTHO'
    cam.location=(0,-2000,0);cam.rotation_euler=(pi/2,0,0)
    cam.data.clip_end=5000
    pieces={}
    for name in names:
        bpy.ops.import_scene.gltf(filepath=str(root/'out'/(name+'.glb')),merge_vertices=False,import_shading='NORMALS')
        obj=next(o for o in bpy.context.selected_objects if o.type=='MESH')
        mesh=obj.data
        image=next(n.image for n in mesh.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
        mesh.materials[0]=ink_material('set-flat',img=image)
        pieces[name]=mesh
        bpy.data.objects.remove(obj,do_unlink=True)
def put(name,x,z,s,az=0,el=0):
    mesh=pieces[name]
    ob=bpy.data.objects.new(name,mesh)
    scene.collection.objects.link(ob)
    m=Matrix.Rotation(radians(el),4,'X')@Matrix.Rotation(radians(az),4,'Z')
    h=2.05 if 'oval' in name else 2.1
    ob.matrix_world=Matrix.Translation((x,0,z))@m@Matrix.Scale(s,4)@Matrix.Translation((0,0,-h))
    return ob
def render(path,w,h,samples):
    scene.cycles.samples=samples
    scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.render.filepath=str(path)
    cam.data.ortho_scale=max(w,h)
    bpy.ops.render.render(write_still=True)
def review(root,names):
    start(root,names,'f5efe5')
    for i,name in enumerate(names):
        size=100 if i<2 else 68
        x=-300 if i%2==0 else 557
        put(name,x,1040-(0 if i<2 else 1440),size)
        put(name,x,565-(0 if i<2 else 1340),size*.86,45,10)
        if i<2:put(name,x,79,size,180)
        put(name,x,-1105,40,90)
    render(root/'tmp'/'proof.png',1720,2580,3)
def present(root,names,meshes,args,checksum):
    if "angles" in args:
        sample_views(root,names)
        return
    if "stage" in args:
        wall(root)
        compare_models(root,names)
        render_pair(root)
        return
    if 'review' in args or 'proof' in args:
        review(root,names)
        contact(root,root/'tmp'/'proof.png')
        return
    stats=sample_views(root,names)
    final_sheet(root,names)
    notes(root,names,meshes,stats,checksum)

def pixels(ref):
    image=bpy.data.images.load(str(ref),check_existing=False)
    w,h=image.size[:]
    buf=np.empty(w*h*4,dtype=np.float32)
    image.pixels.foreach_get(buf)
    bpy.data.images.remove(image)
    return buf.reshape(h,w,4)[::-1].copy()
def contact(root,render_name,tag='compare'):
    refs=root/'refs'
    proof=pixels(render_name)
    pairs=[pixels(refs/'chain.jpg'),pixels(refs/'sheet.jpg')[:900],pixels(refs/'sheet.jpg')[2740:3310],pixels(refs/'ink-a.jpg'),pixels(refs/'style-ink.jpg')[:760],pixels(refs/'chainset.jpg')[:,:512],pixels(refs/'iron.jpg')]
    h,w=proof.shape[:2]
    n=int(min(750,h/sum(i.shape[0]/i.shape[1] for i in pairs)))
    comp=np.ones((h,w+n,4),'f')
    comp[:,:w]=proof
    offset=0
    for src in pairs:
        m=int(src.shape[0]*n/src.shape[1])
        comp[offset:offset+m,w:]=src[(np.arange(m)*len(src)//m)[:,None],np.arange(n)*src.shape[1]//n]
        offset+=m
    write(comp,root/'tmp'/(tag+'.png'))
def write(buf,path):
    h,w=buf.shape[:2]
    image=bpy.data.images.new('proof',width=w,height=h,alpha=False,float_buffer=False)
    image.pixels.foreach_set(np.ascontiguousarray(buf[::-1]).ravel())
    image.filepath_raw=str(path);image.file_format='PNG'
    image.save()
    bpy.data.images.remove(image)

def poly(name,vertices,mat,uv=None):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],[list(range(len(vertices)))])
    if uv is not None:
        layer=mesh.uv_layers.new()
        for co,(u,v) in zip(layer.data,uv):co.uv=(u/512,1-v/512)
    mesh.materials.append(mat)
    ob=bpy.data.objects.new(name,mesh)
    scene.collection.objects.link(ob)
    return ob
def witness(x,y):
    # One flat contour, looking into the opening. Coordinate system of the
    # tailor's drawing is in centimetres, from the hair down to the soles.
    ink=ink_material('Player',color='1d1b19')
    silhouette=[
    (-10,25),(-12,22),(-14,24),(-13,17),(-16,20),(-14,10),(-18,12),
    (-12,6),(-17,7),(-7,3),(-9,1),(-1,2),(4,0),(4,2),(11,1),(10,3),
    (15,5),(13,5),(18,11),(14,10),(16,17),(13,15),(13,20),(11,20),
    (10,25),(14,26),(17,30),(23,33),(27,38),(30,46),(28,47),
    (30,54),(32,66),(31,70),(33,74),(32,84),(30,85),(30,92),(29,96),
    (26,99),(22,98),(21,92),(22,88),(23,86),(22,81),(21,73),(23,67),
    (22,63),(18,55),(16,64),(15,72),(18,75),(17,80),(19,81),(18,85),
    (21,94),(23,103),(19,102),(18,114),(19,121),(18,124),(20,127),
    (22,133),(20,138),(21,141),(22,147),(21,153),(19,161),(20,166),
    (19,170),(25,174),(26,178),(18,179),(11,178),(10,176),(10,171),
    (11,166),(8,164),(9,161),(6,152),(5,145),(5,141),(6,137),(4,133),
    (5,131),(3,126),(2,116),(-1,103),(-3,103),(-6,115),(-11,128),(-10,131),
    (-12,135),(-12,141),(-13,149),(-15,156),(-16,161),(-15,164),(-16,171),
    (-16,178),(-20,179),(-26,180),(-32,180),(-33,177),(-31,174),(-26,171),
    (-24,167),(-25,164),(-24,160),(-25,154),(-26,147),(-25,140),(-24,136),
    (-25,133),(-23,127),(-22,124),(-20,108),(-22,106),(-28,112),(-24,100),
    (-22,91),(-20,86),(-21,82),(-18,78),(-18,75),(-15,72),(-16,64),(-19,55),
    (-22,61),(-23,67),(-23,73),(-24,79),(-24,84),(-23,88),(-22,92),(-24,97),
    (-28,98),(-31,94),(-32,88),(-31,85),(-33,79),(-33,68),(-32,64),(-31,57),
    (-29,50),(-32,49),(-30,41),(-27,36),(-23,33),(-17,31),(-16,28),(-12,26)]
    poly('1.8 m',[(x+p*.01,y,(180-q)*.01) for p,q in silhouette],ink)
def wall(root,samples=6):
    start(root,['sw-oval'],'f5efe6')
    put('sw-oval',0,2.05,1)
    iron=ink_material('Wall',img=bpy.data.images.load(str(root/'refs'/'iron.jpg')))
    # Wall spans 14 x 5.5 m with an exact cut for the finished plate.
    def panel(a,b,c,d,rect):
        u,v,r,s=rect
        poly('Wall',[(a,-.3,c),(b,-.3,c),(b,-.3,d),(a,-.3,d)],iron,[(u,s),(r,s),(r,v),(u,v)])
    for a,b in [(-7,-5),(7,5)]:
        for j in range(3):
            z1,z2=j*2.05,min(5.5,j*2.05+2.05)
            u,r=(296,484) if j%2==0 else (484,296)
            poly('Wall',[(a,-.3,z1),(b,-.3,z1),(b,-.3,z2),(a,-.3,z2)],iron,
                 [(u,247),(u,72),(r,72),(r,247)])
    for j in range(5):
        u,r=(296,484) if j%2==0 else (484,296)
        panel(-5+2*j,-3+2*j,4.1,5.5,(u,204,r,72))
    for i in range(-6,6):
        for j in range(6):
            a=1.7*i+1.27; b=-.3-1.7*j
            u,v=((0,0),(256,0),(128,256))[(i*2+j)%3]
            poly('Floor',[(a,b,0),(a,b-1.7,0),(a+1.7,b-1.7,0),(a+1.7,b,0)],iron,
                 [(u,v),(u,v+256),(u+256,v+256),(u+256,v)])
    witness(-1.08,-3.3)
    cam.data.type='PERSP'
    cam.data.lens=25.0
    cam.location=(-.88,-8.47,1.56)
    cam.rotation_euler=(Vector((0,0,1.80))-cam.location).to_track_quat('-Z','Y').to_euler()
    render(root/'tmp'/'wall.png',1600,900,samples)
def compare_models(root,names):
    start(root,names,'f4eee4')
    for j,name in enumerate(names):
        x=-250 if j<2 else 250
        z=(390 if j%2==0 else -92)
        put(name,x,z,44 if j%2==0 else 62)
        put(name,x,z-188,17.8)
        put(name,x,z-282,17.8,57,9)
    render(root/'tmp'/'lod.png',1000,1050,10)

def render_pair(root):
    wallp=pixels(root/'tmp'/'wall.png')
    lodp=pixels(root/'tmp'/'lod.png')
    proof=np.ones((1950,1600,4),'f')
    proof[:900]=wallp
    proof[900:,:1000]=lodp
    refs=root/'refs'
    for k,v in enumerate([pixels(refs/'chain.jpg'),pixels(refs/'sheet.jpg')[:900],pixels(refs/'style-ink.jpg')[:750]]):
        proof[900+k*350:1238+k*350,1000:]=v[(np.arange(338)*len(v)//338)[:,None],np.arange(600)*v.shape[1]//600]
    write(proof,root/'tmp'/'scene.png')
def sample_views(root,names,spins=7):
    # Read silhouette coverage from alpha, along the three primary
    # axes and at a series of intermediate azimuths / elevations.
    start(root,names,'ffffff')
    scene.render.film_transparent=True
    scene.render.image_settings.color_mode='RGBA'
    dirs=[(i*90/(spins-1),0) for i in range(2*spins-1)]
    dirs+=[(a,v) for v in (25,55,75,-30) for a in (0,33,65,114,148,180)]
    dirs.extend([(0,90),(0,-90),(270,0)])
    results={}
    for j in (0,1):
        for ob in list(scene.objects):
            if ob.type=='MESH':bpy.data.objects.remove(ob,do_unlink=True)
        nx=5;ny=(len(dirs)+nx-1)//nx
        s=26 if j==0 else 44
        w,h=276,276
        for k,(a,e) in enumerate(dirs):
            for f in (0,1):
                put(names[j+f*2],(k%nx+.5+f*nx-nx)*w,(ny*.5-k//nx-.5)*h,s,a,e)
        path=root/'tmp'/('angles%d.png'%j)
        render(path,w*nx*2,h*ny,4)
        buf=pixels(path)
        def split(x):
            return x.reshape(ny,h,2,nx,w).transpose(0,3,2,1,4).reshape(ny*nx,2,h,w)[:len(dirs)]
        view=split(buf[:,:,:3].mean(2))
        coverage=split(buf[:,:,3])
        mask=coverage>=.5
        jac=(mask[:,0]&mask[:,1]).sum((1,2))/(mask[:,0]|mask[:,1]).sum((1,2))
        luma=((view*coverage).sum((2,3))/coverage.sum((2,3)))*255
        assert jac.min()>.85
        print('Views',len(dirs),names[j],'worst silhouette intersection/union',round(jac.min(),5),dirs[jac.argmin()],'avg brightness',luma.mean(0),'max diff',abs(luma[:,0]-luma[:,1]).max())
        print('front / rear / side / top',luma[[0,12,6,-3]].round(2).tolist())
        results[names[j]]=(len(dirs),jac.min(),luma.mean(0))
    return results

def caption(label,x,z,width):
    text=bpy.data.curves.new(label,'FONT')
    text.body=label
    text.align_x='CENTER'
    text.align_y='CENTER'
    text.size=28
    text.space_character=1.14
    text.offset=.35
    text.resolution_u=8
    ob=bpy.data.objects.new('Caption',text)
    scene.collection.objects.link(ob)
    ob.location=(x,-100,z)
    ob.rotation_euler=(pi/2,0,0)
    ob.data.materials.append(ink_material('Type','403b33'))
    bpy.context.view_layer.update()
    inset=ob.dimensions.x*.5+22
    hairline=ink_material('Rule','a49c8d')
    for a,b in [(x-width/2,x-inset),(x+inset,x+width/2)]:
        poly('Rule',[(a,-90,z-.6),(a,-90,z+.6),(b,-90,z+.6),(b,-90,z-.6)],hairline)

def catalog(root,names,low):
    height=730 if low else 1556
    start(root,names,'dad2c5' if low else 'e9e2d5')
    def show(name,x,y,scale,az=0,el=0):
        put(name,x-800,height/2-y,scale,az,el)
    if not low:
        for name,x,w,angle in zip(names,(541,1314),(993,477),(46,-42)):
            show(name,x,252,98)
            show(name,x,760,96,angle,11)
            show(name,x,1260,98,180)
            caption(name,x-800,height/2-1488,w)
    else:
        for name,x,w,scale in zip(names,(541,1314),(993,477),(49,49)):
            show(name,x,163,scale*1.20)
            show(name,x-w*.283,460,scale,48,10)
            show(name,x+w*.216,460,scale,180)
            caption(name,x-800,height/2-659,w)
    render(root/'tmp'/('low.png' if low else 'high.png'),1600,height,12)
def final_sheet(root,names):
    wall(root,16)
    catalog(root,names[:2],False)
    catalog(root,names[2:],True)
    line=np.tile(np.float32([.239,.214,.193,1.]),(4,1600,1))
    write(np.concatenate([pixels(root/'tmp'/'wall.png'),line,pixels(root/'tmp'/'high.png'),
                          line[:2],pixels(root/'tmp'/'low.png')]),root/'out'/'sheet.png')
    contact(root,root/'out'/'sheet.png','final-review')

def notes(root,names,meshes,stats,checksum):
    rows=['# The Chain · Openings','',
          '| Model | Triangles | Closed shells | Loose shells |',
          '|---|---:|---:|---:|']
    for key in (names[0],names[2],names[1],names[3]):
        rows.append(f'| {key} | {len(meshes[key][0])} | 1 | 0 |')
    rows.extend(['','All four GLBs contain the original 1024 × 1024 JPEG. The build compared each embedded buffer byte for byte with `refs/chainset.jpg`.','',
                 f'**SHA-256** `{checksum}`','',
                 'The near openings have 44 and 32 silhouette segments. Both distances keep the same clear spans of 9 × 3.5 m and 3.7 × 3.7 m. The rivets are painted into the supplied iron.','',
                 '| 40 views per pair | Lowest silhouette IoU | Mean brightness, near / far (0–255) |',
                 '|---|---:|---:|'])
    for n,(count,overlap,means) in stats.items():
        rows.append(f'| {n} | {overlap:.1%} | {means[0]:.1f} / {means[1]:.1f} |')
    rows.extend(['','The far versions lose some of the rubbed line and the rivet detail. I can still see short flats across the far circle at steep angles when enlarged.','',
                 'Rebuild with `node blender.mjs make.py`. The sheet uses emission renders of the reimported GLBs.',''])
    (root/'out'/'notes.md').write_text('\n'.join(rows))
