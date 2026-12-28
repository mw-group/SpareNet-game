"""Blender proof stages. Reimport the release GLBs. Use only the embedded paint."""
import bpy,math,numpy as np
from mathutils import Vector
from pathlib import Path

def reset():
    for ob in list(bpy.context.scene.objects):
        bpy.data.objects.remove(ob,do_unlink=True)

def reimport(app):
    reset()
    meshes=[]
    for name in app.names:
        path=app.root/'out'/(name+'.glb')
        result=bpy.ops.import_scene.gltf(filepath=str(path),merge_vertices=True)
        assert 'FINISHED' in result
        obj,=[o for o in bpy.context.scene.objects if o.type=='MESH']
        data=obj.data
        assert len(data.polygons)==len(app.parse(path)[2])
        im=next(n.image for n in data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
        assert tuple(im.size)==(1024,1024)
        m,nt,e=app.emit('Flat proof')
        n=nt.nodes.new('ShaderNodeTexImage');n.image=im
        nt.links.new(n.outputs[0],e.inputs[0]);data.materials[0]=m
        meshes.append(data)
        reset()
    return meshes

def put(data,where):
    ob=bpy.data.objects.new('Proof',data)
    bpy.context.scene.collection.objects.link(ob)
    ob.location=where
    return ob

def flat(app,color):
    m,nt,e=app.emit('Paint')
    e.inputs[0].default_value=(*color,1.)
    return m

def quad(app,x,y,z,w,h,rgb):
    d=app.mesh('Background',np.array([[-w,-h,0],[w,-h,0],[w,h,0],[-w,h,0]])*.5,np.array([[0,1,2,3]]))
    d.materials.append(flat(app,rgb))
    return put(d,(x,y,z))

def footprint(app,cx,cy,w,h,bg):
    # Soft ground contact on the presentation paper. The GLBs contain no shadow cards.
    p=[];faces=[];colors=[]
    n=60
    for i,r in enumerate([.001,.18,.38,.51,.62,.72,.80,.90,1.]):
        a=np.arange(n)*math.tau/n
        p.extend(np.c_[w*r*np.cos(a),h*r*np.sin(a),a*0])
        color=np.array(bg)*(1.-np.array([.374,.262,.228])*(1.-r*r)**3)
        colors.extend([[*color,1.]]*n)
        if i:
            for j in range(n):
                v=i*n+j;u=i*n+(j+1)%n
                faces.append([v-n,v,u,u-n])
    d=app.mesh('Contact',np.array(p),np.array(faces))
    at=d.color_attributes.new('tone','FLOAT_COLOR','POINT')
    at.data.foreach_set('color',np.array(colors,'f').ravel())
    m,nt,e=app.emit('Paper')
    node=nt.nodes.new('ShaderNodeVertexColor');node.layer_name='tone'
    nt.links.new(node.outputs[0],e.inputs[0]);d.materials.append(m)
    return put(d,(cx,-cy,-530))

def label(app,string,x,y):
    data=bpy.data.curves.new('Caption','FONT')
    data.body=string;data.align_x='CENTER';data.align_y='CENTER'
    data.size=32;data.space_character=1.09
    data.materials.append(flat(app,(.054,.143,.168)))
    put(data,(x,-y,-100))
def sheet(app,models):
    reset()
    bg=(.891,.919,.873)
    mint=(.594,.834,.824)
    quad(app,800,-1295,-650,1605,410,mint)
    for i,model in enumerate(models[:6]):
        row=i%3
        x=400+800*(i//3)
        y=[160,510,883][row]
        lab=[315,698,1056][row]
        for side in range(2):
            left=x+[-167,205][side]
            front=[(7,10),(-8,10),(14,10),(10,14),(-10,11),(13,14)][i]
            back=[(207,19),(211,17),(194,17),(216,20),(204,19),(209,20)][i]
            ob=app.view(model,left,y,[392,308][side],[255,300,262][row]-(34 if side else 0),*(back if side else front))
            coords=np.array([ob.matrix_world@v.co for v in ob.data.vertices])
            foot=coords[coords[:,1]<coords[:,1].min()+.18*np.ptp(coords[:,1])]
            cx=np.mean([foot[:,0].mean(),left,left])
            width=np.ptp(coords[:,0])
            footprint(app,cx,-coords[:,1].min()-width*(.058 if side else .028),.635*width,(.124 if side else .085)*width,bg)
        label(app,app.names[i],x,lab)
    for j,(az,el) in enumerate([(0,68),(203,32)]):
        ob=app.view(models[6],408+782*j,1263,724,300,az,el)
    label(app,'dune',800,1456)
    app.render('out/sheet.png',1600,1500,bg=bg,samples=12)

def shore(app,models):
    reset()
    # At 8 metres from the near stone. Three isles 73–80 m from the camera.
    sc=bpy.context.scene
    sc.world=bpy.data.worlds.new('sky')
    sc.world.use_nodes=True
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.56,.833,1.,1.)
    put(models[0],(-1,1,0))
    put(models[1],(14,16,0)).rotation_euler.z=-.61
    put(models[2],(-8,7,0)).rotation_euler.z=.73
    put(models[3],(-37,60,0)).rotation_euler.z=.1
    put(models[4],(-5,72,0)).rotation_euler.z=-.54
    put(models[5],(22,66,0)).rotation_euler.z=.52
    put(models[6],(0,-5,0))
    quad(app,0,0,-.51,1200,1200,[.074,.597,.677])
    cam=bpy.data.objects.new('Court',bpy.data.cameras.new('Court'))
    cam.data.lens=24
    cam.data.clip_end=1000
    cam.location=(0,-7,1.76)
    cam.rotation_euler=(Vector((0,8,.03))-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.camera=cam;sc.collection.objects.link(cam)
    sc.render.engine='CYCLES';sc.cycles.samples=8
    sc.cycles.use_denoising=False;sc.cycles.max_bounces=0
    sc.render.resolution_x=1440;sc.render.resolution_y=720;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    sc.view_settings.view_transform='Standard';sc.render.filepath=str(app.root/'tmp/shore.png')
    bpy.ops.render.render(write_still=True)
