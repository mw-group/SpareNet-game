from rig import *
import bpy
from mathutils import Vector
root=os.getcwd()
vm=Reader('out/vm-pistol-old.glb');world=Reader('out/w-pistol-old.glb')
def scene(flat):
    global s,cam
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='BLENDER_WORKBENCH' if flat else 'CYCLES'
    sh=s.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_specular_highlight=False
    s.display.render_aa='8'
    s.render.film_transparent=True
    s.render.resolution_percentage=100;s.render.image_settings.color_mode='RGBA'
    s.view_settings.view_transform='Standard' if flat else 'AgX'
    if not flat:
        s.view_settings.look='AgX - Medium High Contrast'
        s.cycles.samples=12;s.cycles.use_denoising=True;s.cycles.max_bounces=3
        w=s.world=bpy.data.worlds.new('Tent');w.color=(.63,.68,.79)
        for p,size,power,color in [((-.64,.14,.18),.71,3.2,(.85,.9,1)),((-.52,-.31,.64),.68,9,(1,.88,.74)),((.45,.26,.42),.52,17,(.77,.85,1)),((-.04,.42,-.11),.25,2.6,(1,.89,.7)),((.04,-.29,.45),.3,2.5,(.8,.94,1))]:
            l=bpy.data.lights.new('box','AREA');l.shape='DISK';l.energy=power;l.size=size;l.color=color
            ob=bpy.data.objects.new('box',l);s.collection.objects.link(ob)
            ob.location=p;ob.rotation_euler=(Vector((0,.13,0))-Vector(p)).to_track_quat('-Z','Y').to_euler()
    c=bpy.data.cameras.new('eye');c.clip_start=.005;c.clip_end=10
    cam=bpy.data.objects.new('eye',c);s.collection.objects.link(cam);s.camera=cam
def material(reader):
    mat=bpy.data.materials.new('finish');mat.use_nodes=True
    nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF');im=[]
    for i,img in enumerate(reader.j['images']):
        path=root+'/tmp/'+img['name']+'.jpg'
        open(path,'wb').write(reader.raw(img['bufferView']))
        tex=nt.nodes.new('ShaderNodeTexImage')
        tex.image=bpy.data.images.load(path)
        if i:tex.image.colorspace_settings.name='Non-Color'
        im.append(tex)
    link=nt.links.new
    link(im[0].outputs[0],bs.inputs['Base Color'])
    norm=nt.nodes.new('ShaderNodeNormalMap');link(im[1].outputs[0],norm.inputs['Color']);link(norm.outputs[0],bs.inputs['Normal'])
    split=nt.nodes.new('ShaderNodeSeparateColor');link(im[2].outputs[0],split.inputs[0])
    link(split.outputs[1],bs.inputs['Roughness']);link(split.outputs[2],bs.inputs['Metallic'])
    nt.nodes.active=im[0]
    return mat
def load(reader,mat):
    output=[]
    for i,src in enumerate(reader.j['meshes']):
        a=mesh(reader,i)
        m=bpy.data.meshes.new('mesh');m.from_pydata(a['POSITION']@H*.001,[],a['tris']);m.update()
        for f in m.polygons:f.use_smooth=True
        o=bpy.data.objects.new(src['name'],m);s.collection.objects.link(o);m.materials.append(mat)
        uv=m.uv_layers.new();tex=a['TEXCOORD_0'][a['tris'].ravel()].copy();tex[:,1]=1-tex[:,1]
        uv.data.foreach_set('uv',tex.ravel().astype('f'))
        m.normals_split_custom_set_from_vertices(a['NORMAL']@H)
        output.append((o,a))
    return output
def shot(file,w,h,angle=(0,-1,0),span=0,center=(0,50,4)):
    c=cam.data;cam.rotation_euler=Vector(angle).to_track_quat('Z','Y').to_euler()
    c.type='ORTHO' if span else 'PERSP'
    cam.location=(Vector(center)*.001+Vector(angle).normalized()*.6) if span else (0,0,0)
    c.ortho_scale=span*.001 if span else .2;c.lens=36/(2*math.tan(math.radians(32.5))*16/9)
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=root+'/tmp/'+file+'.png'
    bpy.ops.render.render(write_still=True)
def matrices(clip,t):
    ani=next(a for a in vm.j['animations'] if a['name']==clip)
    m=np.tile(np.eye(4),(49,1,1))
    for ch in ani['channels']:
        k=ch['target']['node'];v=vm.acc(ani['samplers'][ch['sampler']]['output'])[t].astype(float)
        if len(v)==4:m[k,:3,:3]=rotation(v)
        else:m[k,:3,3]=v*1000
    m[0]=mat(R0.T)@m[0]
    for i in range(1,len(m)):m[i]=m[parents[i]]@m[i]
    return m
def update(objects,clip='idle',t=0,origin=False):
    m=matrices(clip,t)
    if origin:m=inv(m[38])@m
    for o,a in objects:
        if 'JOINTS_0' not in a:continue
        p,n=skin(a,m);o.data.vertices.foreach_set('co',(p*.001).astype('f').ravel())
        o.data.update();o.data.normals_split_custom_set_from_vertices(n)
def hide(objects,val):
    for o,a in objects:o.hide_render=val;o.hide_set(val)
moments=[('idle',31),('run',4),('fire',2),('aim-idle',0),('reload',21),('reload',47),('reload-empty',58),('look',26)]
def run(mode):
    flat=mode in ('preview','flat')
    scene(flat);gm=material(vm)
    gun=load(vm,gm);w=load(world,gm);hide(w,True);update(gun,origin=True)
    if mode!='hands':
        prefix='base' if flat else 'lit'
        width=1120 if not flat else 1000
        for index,obj in enumerate([gun,w]):
            hide(gun,index>0);hide(w,index==0)
            for k,a in enumerate(([(-1,.04,.02),(.86,.49,.23)] if index==0 else [(-.91,-.39,.21),(1,.03,.015)])):
                shot(prefix+str(index)+str(k),width,int(.73*width),a,215)
        hide(w,True);hide(gun,False)
        if mode in ('preview','final'):
            for k,a in enumerate([(0,1,0),(0,-1,0),(-.55,-.85,.4),(.67,-.8,.35)]):
                shot(prefix+'detail'+str(k),640,680,a,150 if k<2 else 182)
    if mode=='final':
        for k,(angle,center,span) in enumerate([((-.64,-.8,.38),(0,-11,44),86),((-.96,-.23,.22),(0,-9,-26),73),((.65,.86,.22),(0,111,48),83)]):
            shot('macro'+str(k),800,480,angle,span,center)
    if mode=='flat':return
    if mode=='studio':return
    if not flat:
        for light in bpy.data.lights:
            if light.energy>5:light.energy*=.56
        s.world.color=(.78,.81,.88)
    sleeves=load(arms,material(arms));parts=gun+sleeves
    for i,(clip,t) in enumerate(moments):
        update(parts,clip,t)
        shot(('preview' if flat else 'game')+str(i),960,540)
    if flat:
        update(parts,origin=True)
        for i,axis in enumerate([(-1,.03,.11),(1,.03,.07),(-.12,1,.18)]):
            shot('hands'+str(i),800,672,axis,250,(0,30,-12))
def review():
    scene(True);gun=load(vm,material(vm));sleeves=load(arms,material(arms))
    for i,k in enumerate([10,15,19,21,23,25,28,34,38,40,43,46,48,52,58,63]):
        update(gun+sleeves,'reload-empty' if i>12 else 'reload',k)
        shot('sequence%02d'%i,640,360)
    for i,k in enumerate([0,11,19,24,28,40,48,58]):
        update(gun+sleeves,'reload-empty',k,True)
        shot('grasp%02d'%i,600,480,(-1,.15,-.10),300,(0,-5,-67))
