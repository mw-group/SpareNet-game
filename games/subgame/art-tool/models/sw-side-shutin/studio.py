"""Blender Workbench contact prints, using skinning evaluated from the on-disk GLB."""
import os,math,shutil,subprocess,bpy
from asset import *
from math import sin,cos,pi
def setup(a):
    global material
    photo=Path('tmp/ink.jpg')
    photo.write_bytes(a.view(a.g['images'][0]['bufferView']))
    im=bpy.data.images.load(str(photo.absolute()))
    material=bpy.data.materials.new('Proof')
    material.use_nodes=True
    nodes=material.node_tree.nodes
    source=nodes.new('ShaderNodeTexImage')
    source.image=im
    material.node_tree.links.new(source.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])
    nodes.active=source
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE'
    sh.show_shadows=sh.show_cavity=sh.show_specular_highlight=False
    sc.render.resolution_percentage=100
    sc.view_settings.view_transform='Standard'
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.display.render_aa='8'
    cam=bpy.data.objects.new('Orthographic',bpy.data.cameras.new('Orthographic'))
    sc.collection.objects.link(cam)
    cam.rotation_euler=(pi/2,0,0)
    cam.data.type='ORTHO';cam.data.clip_end=14000
    sc.camera=cam
def draw(a,shots,W,H,file,ss=1):
    # Orthographic layout in pixel units, with optional perspective per tile.
    sc=bpy.context.scene
    cam=sc.camera
    cam.data.ortho_scale=max(W,H);cam.location=(W/2,-6000,H/2)
    verts=[];uv=[];tri=[];offset=0
    for n,t,az,el,x,y,scale,center,dist in shots:
        A,E=np.radians([az,el])
        q=np.array([[cos(A),sin(A),0],[-sin(A),cos(A),0],[0,0,1]])
        r=np.array([[1,0,0],[0,cos(E),-sin(E)],[0,sin(E),cos(E)]])@q
        for p,m in zip(a.sample(n,t),a.meshes):
            p=(p-center)@r.T
            if dist:
                p[:,[0,2]]*=dist/(dist+p[:,1,None])
            verts.append(p*scale+[x,0,H-y]);tri.append(m['tri']+offset)
            uv.append(m['TEXCOORD_0'][m['tri'].ravel()]*[1,-1]+[0,1])
            offset+=len(p)
    geo=bpy.data.meshes.new('On film')
    co=np.concatenate(verts);idx=np.concatenate(tri)
    geo.vertices.add(len(co));geo.loops.add(idx.size);geo.polygons.add(len(idx))
    geo.vertices.foreach_set('co',co.astype('f').ravel())
    geo.loops.foreach_set('vertex_index',idx.astype('i').ravel())
    geo.polygons.foreach_set('loop_start',np.arange(0,idx.size,3,dtype='i'))
    geo.update()
    tex=geo.uv_layers.new(name='UVMap')
    tex.data.foreach_set('uv',np.concatenate(uv).astype('f').ravel())
    geo.materials.append(material)
    ob=bpy.data.objects.new('Print',geo)
    sc.collection.objects.link(ob)
    sc.render.resolution_x=round(W*ss);sc.render.resolution_y=round(H*ss)
    sc.render.filepath=os.path.abspath('tmp/'+file+'.png')
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.meshes.remove(geo)
def reference(a):
    shots=[('idle',0,ang,2,220+i*416,720,254,[0,0,0],None) for i,ang in enumerate([0,90,180,-32])]
    for i in range(8):
        for j,ang in enumerate([0,90]):
            shots.append(('walk',i*39/8,ang,0,104+i*208,1120+390*j,135,[0,0,0],None))
    draw(a,shots,1664,1536,'reference')
def proof(a):
    for n in CLIPS:
        shots=[]
        for j,(az,el,dist) in enumerate(((0,0,None),(90,0,None),(-9,18,4.15))):
            for i in range(12):
                shots.append((n,i*39/12,az,el,122+244*i,227+448*j,149 if j<2 else 131,[0,0,1.32],dist))
        draw(a,shots,2928,1344,n)
def sheet(a):
    # All cover poses are also taken from the three shipped tracks.
    cover=[('walk-left',6.75,0,184),('walk',10.5,90,490),
           ('walk-right',.125,180,746),('walk-left',12,-34,1047)]
    draw(a,[(n,t,az,4 if az==-34 else 0,x,575,199,[0,0,0],None) for n,t,az,x in cover],1260,624,'turn',2)
    draw(a,[('walk-left',11,-3,-2,170,184,548,[.042,-.326,2.038],None)],340,350,'detail',3)
    draw(a,[('walk-left',6,-9,18,110,135,77,[0,0,1.32],4.15),
            ('walk-right',13,-9,9,257,181,40,[0,0,1.32],8)],340,248,'range',3)
    silhouettes=[]
    for j,n in enumerate(CLIPS):
        az=[-7,-7,65][j]
        shots=[(n,(i+.5)*39/12,az,2.5,118+124*i,237,78,[0,0,0],None) for i in range(12)]
        draw(a,shots,1600,264,'film'+str(j),3)
        for i,t in enumerate([(4,8.5,14,19),(4,8,12.5,17),(0,5,10.5,15.5)][j]):
            silhouettes.append((n,t,0 if j<2 else 90,0,97+512*j+128*i,171,57,[0,0,0],None))
    draw(a,silhouettes,1600,184,'shadow',3)
    from steps import FLIGHTS, PHASE
    stances={}
    for n in CLIPS:
        stances[n]={}
        for k,spans in FLIGHTS[n].items():
            stances[n][k]=[]
            for (_,end,_),(start,_,_) in zip(spans,spans[1:]+spans[:1]):
                if start<end:start+=39
                for offset in (-39,0):
                    lo=max(0,end-PHASE[n]+offset)
                    hi=min(39,start-PHASE[n]+offset)
                    if hi>lo:stances[n][k].append([lo,hi])
    Path('tmp/contacts.json').write_text(json.dumps(stances))
    py=shutil.which('python3')
    if os.path.isfile('/opt/homebrew/bin/python3'):py='/opt/homebrew/bin/python3'
    if Path('plate.py').exists():subprocess.run([py,'plate.py'],check=True)
