"""Stage multiple evaluations under one flat textured Workbench camera."""
import bpy
from asset import *
from functools import lru_cache
@lru_cache(None)
def material():
    a=ref['bufferViews'][6];i=a['byteOffset']
    with open('tmp/ink.jpg','wb') as stream:stream.write(data[i:i+a['byteLength']])
    mat=bpy.data.materials.new('Walnut')
    mat.use_nodes=True
    nt=mat.node_tree
    tex=nt.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(os.path.abspath('tmp/ink.jpg'))
    nt.links.new(tex.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])
    nt.nodes.active=tex
    return mat
def project(f,az,el,dist=None):
    p=np.concatenate([m.skin(f) for m in meshes])
    R=rx(el)@rz(-az)
    p=(p-Z*(1.25 if dist else 0))@R.T
    if dist:
        p[:,[0,2]]*=dist/(dist+p[:,1,None])
        p[:,2]+=1.25
    return p
def gallery(name,w,h,shots,ss=1,aa='8',guide=False):
    sc=bpy.context.scene
    faces=np.vstack((meshes[0].F,len(meshes[0].V)+meshes[1].F))
    uv=np.vstack([m.uv for m in meshes]).copy()
    uv[:,1]=1-uv[:,1]
    pts=[]
    for f,a,e,x,y,s,dist in shots:
        p=project(f,a,e,dist)
        lo,hi=p.min(0),p.max(0)
        # Inspection pass. Draw the skin over the wood so the head
        # and shoulders remain visible through the opaque side and roof.
        if guide=='inside':p[len(meshes[0].V):,1]+=3
        if guide:pts.append(p*s+v(x,0,h-y))
        else:pts.append(p*s+v(x-(lo[0]+hi[0])*.5*s,0,h-y-lo[2]*s))
    q=np.vstack(pts)
    tr=(faces[None]+len(uv)*np.arange(len(shots))[:,None,None]).reshape(-1,3)
    mesh=bpy.data.meshes.new('Film')
    mesh.vertices.add(len(q))
    mesh.vertices.foreach_set('co',q.astype('f').ravel())
    mesh.loops.add(tr.size)
    mesh.loops.foreach_set('vertex_index',tr.astype('i').ravel())
    mesh.polygons.add(len(tr))
    mesh.polygons.foreach_set('loop_start',np.arange(0,tr.size,3,dtype='i'))
    mesh.update(calc_edges=True)
    mesh.uv_layers.new().data.foreach_set('uv',np.tile(uv[faces].ravel(),len(shots)))
    mesh.materials.append(material())
    ob=bpy.data.objects.new('Study',mesh)
    sc.collection.objects.link(ob)
    cam=bpy.data.objects.new('Stand',bpy.data.cameras.new('Stand'))
    sc.collection.objects.link(cam)
    cam.location=(w/2,-6000,h/2)
    cam.rotation_euler=(pi/2,0,0)
    cam.data.type='ORTHO'
    cam.data.ortho_scale=max(w,h)
    cam.data.clip_end=12000
    sc.camera=cam
    if guide:
        from standin import stage
        proxy=stage(sc,shots[2:] if guide=='close' else shots,h)
    sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading
    sh.light='FLAT';sh.color_type='TEXTURE'
    sh.show_shadows=sh.show_cavity=sh.show_specular_highlight=False
    sc.display.render_aa=aa
    sc.render.resolution_x=int(w*ss);sc.render.resolution_y=int(h*ss)
    sc.render.resolution_percentage=100
    sc.view_settings.view_transform='Standard'
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.render.filepath=os.path.abspath('tmp/'+name+'.png')
    bpy.ops.render.render(write_still=True)
    for obj in [ob,cam]:bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.meshes.remove(mesh)
    if guide:
        pm=proxy.data
        bpy.data.objects.remove(proxy,do_unlink=True)
        bpy.data.meshes.remove(pm)
def strips(tag,fn):
    from actions import DUR,WARN
    frames={name:[fn(name,t) for t in np.linspace(0,end,12)] for name,end in DUR.items()}
    for cam,az,el,dist in [('front',0,0,None),('side',90,0,None),('hero',-6,19,4.65)]:
        shots=[]
        cw=180;ch=214
        for j,(name,poses) in enumerate(frames.items()):
            row=[]
            for f in poses:
                # Centre of the lens is above a 1.8 m player at -2.5.
                p=project(f,az,el,dist)
                s=min((ch-12)/np.ptp(p[:,2]),(cw-8)/np.ptp(p[:,0]))
                row.append(s)
            size=min(*row,76)
            for i,f in enumerate(poses):
                shots.append((f,az,el,i*cw+cw/2,j*ch+ch-6,size,dist))
        gallery(tag+cam,12*cw,len(frames)*ch,shots,aa='5')
    gallery(tag+'warn',1500,365,[(fn(n,t),0,0,150+j*300,351,124,None) for j,(n,t) in enumerate(WARN.items())])
def grip_proof(movie):
    from standin import times,station,scale
    for name,ts in times.items():
        shots=[]
        for j,t in enumerate(ts):
            f=movie(name,t*30)
            shots.extend([(f,90,0,station(j),366,scale,None),
                          (f,90,90,station(j),588,scale,None)])
        gallery('player-'+name,1600,778,shots,2,guide=True)
        gallery('inside-'+name,1600,778,shots,2,guide='inside')

def embrace_print(movie):
    # Put two views of the fast three-frame return next to the clasp.
    # The last two exposures include the scale figure. The grip can be
    # read across the back here and in profile on the inspection plates.
    poses=[('gulp',36.3,71,13,387,453,169),('gulp',37.8,56,18,731,453,169),
           ('gulp',39.6,25,12,1057,453,169),('gulp-hold',4.5,-25,12,1362,453,169)]
    shots=[(movie(name,t),a,e,x,y,sz,None) for name,t,a,e,x,y,sz in poses]
    gallery('embrace',1600,506,shots,2,guide='close')

def proof(movie):
    grip_proof(movie)
    embrace_print(movie)
    from actions import DUR,WARN
    def sample(n,t,az,el,x,y,mw,mh,dist=None,cap=999):
        f=movie(n,t)
        p=project(f,az,el,dist)
        s=min(mw/np.ptp(p[:,0]),mh/np.ptp(p[:,2]),cap)
        return f,az,el,x,y,s,dist
    gallery('plate',1600,600,[
        sample('notice',27,0,0,169,580,263,540),
        sample('notice',27,90,0,423,580,222,540),
        sample('notice',27,180,0,680,580,271,540),
        sample('gulp',24,-34,5,1094,580,491,546),
        sample('gulp',25,0,0,1470,580,193,201,8,79)
    ],2)
    gallery('shadows',1600,286,[sample(n,t,0,1,160+320*i,277,275,254,None,96) for i,(n,t) in enumerate(WARN.items())],2)
    hits=[('gulp',36.3,55,13),('slam',20.125,-39,19),('tip',40.5,-53,24),('fall',21,39,26),('whirl',26,-15,24)]
    gallery('hits',1600,316,[sample(n,t,a,e,160+320*i,300,299,281,None,110) for i,(n,t,a,e) in enumerate(hits)],2)
    # Choose one constant view and magnification for each row.
    angles=[(-12,3),(43,8),(-22,16),(26,8),(-54,8),(57,24),(-14,14),(-12,4),(-26,8),(16,6),(-27,8),(-13,4)]
    for part in range(2):
        shots=[]
        for j,(n,d) in enumerate(list(DUR.items())[part*6:(part+1)*6]):
            az,el=angles[part*6+j]
            row=[sample(n,t,az,el,85+130*i,208+222*j,122,194) for i,t in enumerate(np.linspace(0,d,12))]
            scale=min(z[5] for z in row)
            for f,a,e,x,y,s,dist in row:
                shots.append((f,a,e,x,y,scale,dist))
        gallery('panels'+str(part),1600,222*6,shots,2)
    close=[('gulp',25,-3,3),('gulp',36.3,34,11),('gulp-hold',6,14,15),('killed',48,0,4),('open',66,-14,7),('die',18,-15,7),('tip',60,-18,0),('fall',36,51,33)]
    gallery('poses',2048,1140,[sample(n,t,a,e,256+512*(i%4),550+570*(i//4),501,517) for i,(n,t,a,e) in enumerate(close)],1)

def study(tag,fn):
    # Inspect the splice into the grip, both swings and the tired release.
    shots=[]
    samples=[('gulp',t) for t in (36.3,37.6,39.6,49,57,68)]+[('gulp-hold',t) for t in (4,10,16,21,25,31)]
    for j,(n,t) in enumerate(samples):
        for k,(az,el) in enumerate(((0,4),(90,0),(-9,71))):
            f=fn(n,t)
            q=project(f,az,el)
            x,y=166+332*(j%6),339+348*(k+3*(j//6))
            s=min(318/np.ptp(q[:,0]),331/np.ptp(q[:,2]),144)
            shots.append((f,az,el,x,y,s,None))
    gallery(tag+'detail',1992,2088,shots)
