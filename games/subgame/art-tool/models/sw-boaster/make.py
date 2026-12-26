import bpy,bmesh,numpy as np
import os,sys,subprocess,json
from mathutils import Vector,Matrix,Quaternion
sys.path[:0]=['.','refs']
from carve import *
flip=np.diag([-1.,-1.,1.])
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine='BLENDER_WORKBENCH'
    scene.render.film_transparent=True
    scene.display.render_aa='16'
    scene.display.shading.light='FLAT'
    scene.display.shading.color_type='TEXTURE'
    scene.display.shading.show_specular_highlight=False
    scene.display.shading.show_shadows=False
    scene.display.shading.show_cavity=False
    scene.display.shading.show_object_outline=False
    scene.view_settings.view_transform='Standard'
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.fps=30
    data=bpy.data.cameras.new('View')
    cam=bpy.data.objects.new('View',data)
    scene.collection.objects.link(cam);scene.camera=cam
    return scene
def objects():
    subprocess.run(['python3','ink.py'],check=True)
    layout=json.load(open('tmp/layout.json'))
    mat=bpy.data.materials.new("Washi")
    mat.use_nodes=True
    nt=mat.node_tree
    tex=nt.nodes.new('ShaderNodeTexImage')
    nt.nodes.active=tex
    tex.image=bpy.data.images.load(os.path.abspath('tmp/washi.jpg'))
    nt.links.new(tex.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])
    ans=[]
    for name,skin in zip(('body','chair'),build()):
        mesh=bpy.data.meshes.new(name)
        ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
        mesh.from_pydata(np.array(skin.V)@flip,[],skin.F);mesh.materials.append(mat)
        uv=mesh.uv_layers.new(name='Ink')
        uvs=[]
        for i,p in enumerate(mesh.polygons):
            x,y,w,h,j=layout[skin.tags[i]]
            for a,b in skin.U[i]:
                u,v=a*w,b*h
                if j:u,v=v,u
                uvs.extend(((x+u)/1024,1-(y+v)/1024))
        uv.data.foreach_set('uv',uvs)
        bm=bmesh.new();bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(mesh);bm.free();mesh.update()
        for p in mesh.polygons:p.use_smooth=True
        skin.pos=np.array([np.r_[p,1.] for p in skin.V])
        skin.weights=np.array([[w.get(n,0) for n in bones] for w in skin.W])
        skin.mesh=mesh
        print(name,len(skin.F),len(skin.V))
        ans.append(skin)
    return ans
def deform(skins,name,t):
    f=pose(name,t)
    for m in skins:
        co=np.einsum('ij,jkl,il->ik',m.weights,f.palette(bones),m.pos)
        m.mesh.vertices.foreach_set('co',np.asarray(co@flip,dtype=np.float32).ravel())
        m.mesh.update()
def view(sc,path,camera,target,scale,w,h,persp=False):
    cam=sc.camera;cam.data.type='PERSP' if persp else 'ORTHO'
    if persp:cam.data.lens=scale
    else:cam.data.ortho_scale=scale
    cam.location=camera
    cam.rotation_euler=(Vector(target)-Vector(camera)).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.filepath=os.path.abspath('tmp/'+path+'.png')
    bpy.ops.render.render(write_still=True)
def test(sc,skins):
    for i,(name,t,loc,tgt,zoom) in enumerate([
        ('stay',0,(0,-3,1.35),(0,-.18,.64),1.53),
        ('stay',0,(3,-.3,.88),(0,-.3,.6),1.65),
        ('stay',0,(0,3,1.05),(0,0,.6),1.5),
        ('point',35,(0,-3,1.36),(0,.11,.98),.70),
        ('stay',95,(-2,-3,1.66),(0,0,.75),1.36),
        ('talk',39,(2,-3,1.58),(0,-.12,.69),1.6),
        ('flinch',12,(0,-3,1.55),(0,0,.79),1.16),
        ('point',33,(0,-3,1.0),(.25,-.21,.65),1.56)]):
        deform(skins,name,t);view(sc,'t'+str(i),loc,tgt,zoom,740,740)
if __name__=='__main__':
    os.makedirs('tmp',exist_ok=True)
    os.makedirs('out',exist_ok=True)
    sc=setup();skins=objects()
    import audit
    counts=audit.audit(skins)
    if "audit" in sys.argv:
        import fit,contact
        fit.solve(skins)
        contact.verify(skins)
    elif "check" in sys.argv:
        import check
        check.quality(skins)
    elif "test" in sys.argv:test(sc,skins)
    else:
        import bake,deliver
        bake.occlude(skins)
        deliver.save(skins)
        deliver.verify(skins)
        sc=setup()
        arm=deliver.reimport()
        import film
        film.draw(sc,arm,'inspect' in sys.argv)
        if 'inspect' not in sys.argv:deliver.write_notes(counts)
