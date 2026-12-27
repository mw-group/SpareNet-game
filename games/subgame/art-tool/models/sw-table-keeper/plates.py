"""Flat Blender contact prints. For the studio views the props can be struck."""
import bpy
from keeper import *
from math import pi
def setup():
    global scene,cam,paint,slab,cup
    scene=bpy.context.scene
    scene.render.fps=30
    scene.render.engine='BLENDER_WORKBENCH'
    scene.display.shading.light='FLAT'
    scene.display.shading.color_type='TEXTURE'
    scene.display.shading.show_specular_highlight=False
    scene.display.render_aa='8'
    scene.render.film_transparent=True
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.view_settings.view_transform='Standard'
    cam=bpy.data.cameras.new('projection')
    cam.type='ORTHO'
    co=bpy.data.objects.new('proof',cam)
    scene.collection.objects.link(co)
    cam.clip_end=50000
    co.rotation_euler=(pi/2,0,0)
    scene.camera=co
    paint=bpy.data.materials.new('Unlit')
    paint.use_nodes=True
    a=g['bufferViews'][1]
    fn=os.path.abspath('tmp/ledger.jpg')
    open(fn,'wb').write(raw[a['byteOffset']:a['byteOffset']+a['byteLength']])
    tex=paint.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(fn)
    paint.node_tree.nodes.active=tex
    assert list(tex.image.size)==[1024,1024]
    def colour(name,c):
        m=bpy.data.materials.new(name)
        m.diffuse_color=(*(np.array(c)/255)**2.2,1)
        return m
    slab=[colour('wood',c) for c in [(138,102,78),(110,83,68),(165,127,85)]]
    cup=[colour('clay',c) for c in [(196,169,128),(136,120,107),(232,211,165)]]
def exposure(w,h,path):
    cam.ortho_scale=max(w,h)
    scene.camera.location=(w/2,-20000,h/2)
    scene.render.resolution_x=w;scene.render.resolution_y=h
    dest=os.path.abspath('tmp/'+path+'.png')
    scene.render.filepath=dest
    bpy.ops.render.render(write_still=True)
    img=bpy.data.images.load(dest)
    pixels=np.empty(w*h*4,'f');img.pixels.foreach_get(pixels)
    bpy.data.images.remove(img)
    return pixels.reshape(h,w,4)[::-1]
def save(canvas,path):
    h,w=canvas.shape[:2]
    pic=bpy.data.images.new('Table',width=w,height=h,alpha=False)
    rgba=np.ones((h,w,4),'f')
    rgba[:,:,:3]=np.clip(canvas[::-1]/255,0,1)
    pic.pixels.foreach_set(rgba.ravel())
    pic.filepath_raw=os.path.abspath(path);pic.file_format='PNG';pic.save()
    bpy.data.images.remove(pic)
def cube(p,size,mats):
    vert=np.array([[x,y,z] for z in [-1,1] for y in [-1,1] for x in [-1,1]])*.5*size+p
    return vert,[(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5),(0,2,3,1),(4,5,7,6)],mats,None
def props():
    yield cube([0,.62,.34],[.9,.5,.04],slab)
    for x in [-.404,.404]:
        for y in [.424,.816]:
            yield cube([x,y,.16],[.048,.048,.32],slab)
    yield cube([0,.55,.399],[.165,.165,.078],cup)
def project(a,az,el,center,dist):
    a=(a-center)@turn(az).T@tilt(-el).T
    if dist:a=a*dist/(dist-a[:,1:2])
    return a
def plate(w,h,panels,path):
    ob=[]
    for A,B,x,y,sc,az,el,center,dist,stage in panels:
        parts=[(pts,m.faces,[paint],m) for m,pts in zip((body,box),(A,B))]
        if stage:parts+=list(props())
        for p,f,mtl,m in parts:
            a=project(p,az,el,center,dist)
            coord=a*[-sc,-sc,sc]+[x,0,h-y]
            me=bpy.data.meshes.new('proof')
            me.from_pydata(coord.tolist(),[],f)
            for mt in mtl:me.materials.append(mt)
            if m:
                uv=me.uv_layers.new()
                UV=m.uv[m.F]*[1,-1]+[0,1]
                uv.data.foreach_set('uv',UV.astype('f').ravel())
            else:
                for poly,i in zip(me.polygons,[0,0,1,1,1,2]):poly.material_index=i
            me.update()
            item=bpy.data.objects.new('study',me);scene.collection.objects.link(item)
            ob.append(item)
    raw=exposure(w,h,path)
    for item in ob:
        me=item.data
        bpy.data.objects.remove(item,do_unlink=True)
        bpy.data.meshes.remove(me)
    return raw
def plain(w,h,panels,name):
    raw=plate(w,h,panels,name)
    save(raw[:,:,:3]*255*raw[:,:,3:]+[205,202,193]*(1-raw[:,:,3:]),'tmp/'+name+'.png')
def proof(pp,name='proof'):
    setup()
    p=[]
    for x,y,sc,az,el,cy,cz,stage in [
        (290,350,740,0,0,.32,.43,0),(1000,350,740,90,0,.42,.43,0),(1710,350,740,180,0,.32,.43,0),
        (382,1040,620,-58,13,.4,.4,0),(1150,1040,610,49,32,.4,.36,1),(1722,1040,605,-4,52,.38,.28,0)]:
        p.append((*pp,x,y,sc,az,el,v(0,cy,cz),0,stage))
    plain(2000,1400,p,name)

def hero_view():
    # Camera 20 cm above and a little to the right of the hero, looking down.
    eye=v(.34,2.5,2.0);aim=v(0,.31,.45)
    fw=eye-aim
    return -degrees(math.atan2(fw[0],fw[1])),degrees(math.asin(fw[2]/norm(fw))),aim,norm(fw)
def detail(frames,name):
    setup()
    # Separate, widely spaced profile and en face crops.
    p=[]
    for j,t in enumerate((0,45,112)):
        A,B=frames[t]
        for i,az in enumerate((-90,-28)):
            p.append((A,B,400+i*1700,345+1350*j,1350,az,0,v(0,.075,.637),0,0))
    raw=plate(2880,4050,p,name)
    full=raw[:,:,:3]*255*raw[:,:,3:]+[185,181,171]*(1-raw[:,:,3:])
    save(np.concatenate([np.hstack((full[j:j+620,:742],full[j:j+620,1630:2580])) for j in [0,1350,2700]]),'tmp/'+name+'.png')
