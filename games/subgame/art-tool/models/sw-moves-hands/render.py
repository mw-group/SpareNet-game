"""Unlit Blender contact sheets. One shared atlas render per review pass."""
from reader import *
import bpy
from mathutils import Matrix
def crop_blade(p,faces,uv,mid,half):
    # A blade spans several detail cells. Clip long triangles at the camera
    # boundary so a column never shows a neighbouring moment.
    triangles=np.concatenate((p[faces],uv),axis=-1)
    pts=[];uvs=[]
    for tri in triangles:
        loop=list(tri)
        for sign in [-1,1]:
            cut=[]
            for i,v0 in enumerate(loop):
                v1=loop[i-1]
                a=(v0[0]-mid)*sign-half;b=(v1[0]-mid)*sign-half
                if (a>0)!=(b>0):cut.append(mix(v0,v1,a/(a-b)))
                if a<=0:cut.append(v0)
            loop=cut
        for i in range(1,len(loop)-1):
            for q in [loop[0],loop[i],loop[i+1]]:
                pts.append(q[:3]);uvs.append(q[3:])
    return np.array(pts),np.arange(len(pts)).reshape(-1,3),np.array(uvs).reshape(-1,3,2)

def film(gl,mat):
    scene=bpy.context.scene
    for ob in scene.objects:ob.hide_render=True
    scene.render.engine='BLENDER_WORKBENCH'
    s=scene.display.shading
    s.light='FLAT';s.color_type='TEXTURE';s.show_shadows=False
    s.show_cavity=False;s.show_object_outline=False;s.show_specular_highlight=False
    scene.display.render_aa='8'
    scene.view_settings.view_transform='Standard';scene.render.film_transparent=True
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
    cam=bpy.data.cameras.new('strip');cam.type='ORTHO'
    camera=bpy.data.objects.new('strip',cam)
    scene.collection.objects.link(camera)
    scene.camera=camera;camera.location=(0,-20,0);camera.rotation_euler=(radians(90),0,0)
    # side, face on, over the left shoulder, front oblique
    angles=[(-90,2),(0,2),(-138,9),(-39,6)]
    W,H=420,462
    def atlas(jobs,key,nrows):
        xres,yres=12*W,H*nrows
        scene.render.resolution_x=xres;scene.render.resolution_y=yres
        scene.render.resolution_percentage=100
        cam.ortho_scale=max(xres,yres)/216
        shown=[]
        for row,col,f,az,el,zoom,cx,cz,shield in jobs:
            matview=yaw(az)@pitch(el)
            parts=[(m,points(m,f),mat) for m in gl.meshes]
            if shield:parts+=[(lid,lid['P']@f.world['gripL'].T+f.pos('gripL'),lidmat)]
            for m,verts,ma in parts:
                p=verts@matview*v(zoom,-zoom,zoom)
                p+=v((col+.5)*W/216-xres/432-cx*zoom,0,yres/432-(row+.5)*H/216-cz*zoom)
                faces=m['F']
                uv_co=m['U']
                if key=='hands':
                    # Guard band beyond the final wrist detail crop.
                    local=(verts@matview-v(cx,0,cz))[:,[0,2]]
                    mask=(abs(local[faces]).min(1)<.163).all(1)
                    faces=faces[mask];uv_co=uv_co[mask]
                    if not len(faces):continue
                    if m is gl.meshes[1]:
                        p,faces,uv_co=crop_blade(p,faces,uv_co,((col+.5)*W-xres*.5)/216,.87)
                        if not len(faces):continue
                me=bpy.data.meshes.new('sample')
                me.from_pydata(p.tolist(),[],faces.tolist())
                uv=me.uv_layers.new()
                coords=uv_co.copy();coords[:,:,1]=1-coords[:,:,1]
                uv.data.foreach_set('uv',coords.astype('f').ravel())
                me.materials.append(ma)
                ob=bpy.data.objects.new('sample',me)
                scene.collection.objects.link(ob)
                shown.append(ob)
        scene.render.filepath=os.path.abspath('tmp/'+key+'.png')
        bpy.ops.render.render(write_still=True)
        for ob in shown:ob.hide_render=True
    lidfile=File('refs/sw-lid.glb');lid=lidfile.meshes[0]
    lidmat=mat.copy()
    with open('tmp/lid.jpg','wb') as file:file.write(lidfile.image)
    for node in lidmat.node_tree.nodes:
        if node.type=='TEX_IMAGE':node.image=bpy.data.images.load(os.path.abspath('tmp/lid.jpg'));lidmat.node_tree.nodes.active=node
    for node in mat.node_tree.nodes:
        if node.type=='TEX_IMAGE':mat.node_tree.nodes.active=node
    jobs=[]
    for j,(name,(ts,data)) in enumerate(gl.clips.items()):
        poses=[gl.pose(name,t) for t in np.linspace(0,ts[-1],12)]
        for a,(az,el) in enumerate(angles):
            for i,f in enumerate(poses):
                jobs.append((j*4+a,i,f,az,el,1,[.405,0,.16,.235][a],.94,False))
    atlas(jobs,'strips',12)
    jobs=[]
    for j,(name,(ts,data)) in enumerate(gl.clips.items()):
        for i,t in enumerate(np.linspace(0,ts[-1],12)):
            jobs.append((j,i,gl.pose(name,t),-38,8,.86,.22,1.04,True))
    start=gl.pose('receive',0)
    for i,az in enumerate([0,-90,180,-39,90,-138]):
        jobs.append((3,i,start,az,3,1,[0,.405,0,.235,-.405,.16][i],.94,False))
    for i,(name,t) in enumerate([('receive',14),('receive',25.5),('receive',33),('kindle',18),('haul',10),('haul',24)]):
        jobs.append((3,i+6,gl.pose(name,t),-53,6,1,.3,.94,False))
    atlas(jobs,'fit',4)

    jobs=[]
    for j,(name,(ts,data)) in enumerate(gl.clips.items()):
        for i,t in enumerate(np.linspace(0,ts[-1],12)):
            f=gl.pose(name,t)
            for r,k,az,el in [(0,'L',-67,8),(1,'R',61,2)]:
                center=f.pos('grip'+k)@(yaw(az)@pitch(el))
                if k=='R':center[0]-=.012;center[2]+=.015
                jobs.append((j*2+r,i,f,az,el,4.6,center[0],center[2],False))
    atlas(jobs,'hands',6)
