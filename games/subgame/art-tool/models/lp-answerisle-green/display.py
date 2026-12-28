"""Emission proving sheets from the reloaded glTF data. Nothing here goes into the models."""
import bpy, bmesh, math
import numpy as np
from pathlib import Path
from mathutils import Matrix,Vector
from paint import col, mix

def ground_level(mesh):
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.000001,plane_co=(0,0,0),plane_no=(0,0,1),clear_inner=True)
    bm.to_mesh(mesh);bm.free();mesh.update()

def ink(rgb):
    m=bpy.data.materials.new('print')
    nodes=m.node_tree.nodes;nodes.clear()
    emit=nodes.new('ShaderNodeEmission')
    emit.inputs[0].default_value=tuple((col(rgb)/255.)**2.2)+(1.,)
    m.node_tree.links.new(emit.outputs[0],nodes.new('ShaderNodeOutputMaterial').inputs[0])
    return m

def caption(x,y,name,mat,size):
    data=bpy.data.curves.new('Type',type='FONT')
    data.body=name;data.align_x='CENTER';data.align_y='CENTER'
    data.space_character=1.14
    data.size=size
    ob=bpy.data.objects.new('label',data)
    bpy.context.collection.objects.link(ob)
    data.materials.append(mat)
    ob.location=(x,y,3.)

def backdrop(pic,material):
    h,w=pic.shape[:2]
    bg=bpy.data.images.new('paper',width=w,height=h,alpha=False)
    bg.pixels.foreach_set(np.dstack((pic/255,np.ones((h,w)))).astype('f').ravel())
    bg.update()
    bpy.ops.mesh.primitive_plane_add(size=2,location=(0,0,-4.))
    o=bpy.context.object
    o.scale=(w/800,h/800,1)
    o.data.materials.append(material(bg))

def paint_shadow(image,x,y,r,h,bush=False):
    l=max(int(x-r*2),0);b=max(int(y-h*2.6),0);t=min(int(y+h*2.6),len(image));right=min(int(x+2*r),image.shape[1])
    v,u=np.mgrid[b:t,l:right]
    X=(u-x)/r;Y=(v-y)/h
    value=np.exp(-X**2-1.5*Y**2)*.25+np.exp(-.85*X**2-.286*Y**2)*.084
    image[b:t,l:right]=mix(image[b:t,l:right],col('686343' if not bush else '3c553a'),value)

def sheet(sc,meshes,material,render):
    w=1600
    rows=[(['leaf0','leaf1'],516,'fff7e6','fbf2de'),
          (['leaf2','leaf3'],516,'e4f2ec','dfede1'),
          (['pine0','pine3','fruit'],393,'fff7e6','faf0dc'),
          (['bush0','bush1','bush2','bush3'],224,'e3f1ea','dbeada')]
    h=sum(r[1] for r in rows)
    paper=np.empty((h,w,3),'f')
    typ=ink('31584f')
    ytop=h
    for items,rh,c1,c2 in rows:
        count=len(items);wid=w/count
        y=ytop-rh;ytop=y
        T=np.linspace(0,1,rh)[:,None]
        paper[y:y+rh]=mix(col(c2),col(c1),T)
        bush=items[0].startswith('bush')
        for k,n in enumerate(items):
            mesh=meshes[n]
            mid=wid*(k+.5)
            caption((mid-w/2)/400,(y+(24 if bush else 30)-h/2)/400,n,typ,(26 if bush else 31)/400)
            pad=21 if bush else 30
            upper=y+rh-pad
            lower=y+(50 if bush else 66)
            for j,(az,el) in enumerate([(5,11),(208,34)]):
                if n=='leaf3':az,el=[(-6,9),(205,31)][j]
                if bush:az,el=[(-10,14),(151,39)][j]
                if n.startswith('pine'):az,el=[(-4,11),(202,35)][j]
                R=Matrix.Rotation(math.radians(el)-math.pi/2,3,'X') @ Matrix.Rotation(math.radians(-az),3,'Z')
                vv=np.array([R@v.co for v in mesh.vertices])
                bounds=np.ptp(vv[:,:2],axis=0)
                scale=min((wid*.5-(24 if bush else 33))/bounds[0],(upper-lower)/bounds[1])
                x=mid+(j-.5)*(wid*.5-(.5*pad))
                y0=lower+(upper-lower-scale*bounds[1])*.38
                center=(vv.min(0)+vv.max(0))/2
                dx=x-scale*center[0]; dy=y0-scale*vv[:,1].min()
                obj=bpy.data.objects.new(n,mesh)
                bpy.context.collection.objects.link(obj)
                obj.matrix_world=Matrix.Translation(Vector(((dx-w/2)/400,(dy-h/2)/400,0)))@(R*(scale/400)).to_4x4()
                if bush:
                    paint_shadow(paper,x,y0+11,scale*.48,12,True)
                else:
                    root=vv[np.array([v.co.z<.04 for v in mesh.vertices])]
                    radius=np.ptp(root[:,0])*scale/2
                    sx=dx+(root[:,0].min()+root[:,0].max())*scale*.5
                    sy=dy+(root[:,1].min()+root[:,1].max())*scale*.5
                    paint_shadow(paper,sx,sy,radius*1.26,max(7,(sy-y0)*1.07))
                    paint_shadow(paper,sx,sy,radius*.82,max(5,(sy-y0)*.84))
    paper+=np.random.default_rng(142).normal(0,.68,(h,w,1))
    backdrop(paper,material)
    sc.cycles.samples=12
    render(sc,'out/sheet.png',w,h,400)

def game(sc,meshes):
    cam=bpy.data.cameras.new('8 metres')
    cam.type='PERSP';cam.lens=38
    ob=bpy.data.objects.new('view',cam);sc.collection.objects.link(ob)
    sc.camera=ob
    positions=[('leaf0',-2.54,.75,-.1),('pine0',-.24,1.07,.21),('leaf2',2.42,.94,.29),
               ('bush0',-2.59,-.89,.44),('fruit',-1.16,-.63,-.33),('bush2',.49,-1.19,-.31),('bush1',2.24,-.894,-.29)]
    ob.location=Vector((0,-7.484,6.27))
    ob.rotation_euler=(Vector((0,0,1))-ob.location).to_track_quat('-Z','Y').to_euler()
    for name,x,y,a in positions:
        obj=bpy.data.objects.new(name,meshes[name]);sc.collection.objects.link(obj)
        obj.location=(x,y,0);obj.rotation_euler.z=a
    bpy.ops.mesh.primitive_plane_add(size=100)
    m=ink('a2cc72')
    bpy.context.object.data.materials.append(m)
    nodes=m.node_tree.nodes;link=m.node_tree.links.new
    emit=next(n for n in nodes if n.type=='EMISSION')
    ao=nodes.new('ShaderNodeAmbientOcclusion')
    ao.inputs['Distance'].default_value=1.31
    ao.samples=8
    mx=nodes.new('ShaderNodeMixRGB')
    mx.inputs[1].default_value=(.108,.195,.097,1.)
    mx.inputs[2].default_value=(.442,.695,.206,1.)
    link(ao.outputs['AO'],mx.inputs[0])
    link(mx.outputs[0],emit.inputs[0])
    sc.cycles.samples=8
    sc.render.resolution_x=1200;sc.render.resolution_y=688;sc.render.resolution_percentage=100
    sc.render.filepath=str(Path('tmp/game.png').resolve())
    bpy.ops.render.render(write_still=True)
