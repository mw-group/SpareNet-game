"""node blender.mjs make.py [refs | views | sheet]"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from assets import *
import bpy
from mathutils import Matrix, Vector
import math

def material(name,im=None,rgb=None):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    n=m.node_tree.nodes
    link=m.node_tree.links.new
    n.clear()
    e=n.new('ShaderNodeEmission')
    if im is not None:
        t=n.new('ShaderNodeTexImage')
        t.image=im
        link(t.outputs[0],e.inputs[0])
    elif rgb is not None: e.inputs[0].default_value=(*linear(rgb),1)
    else:
        t=n.new('ShaderNodeVertexColor')
        t.layer_name='paint'
        link(t.outputs[0],e.inputs[0])
    link(e.outputs[0],n.new('ShaderNodeOutputMaterial').inputs['Surface'])
    return m

def setup(w,h,samples=4,bg=(239,233,210)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES'
    s.cycles.device='CPU'
    s.cycles.samples=samples
    s.cycles.use_denoising=False
    s.cycles.max_bounces=0
    s.render.resolution_x=w
    s.render.resolution_y=h
    s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.view_settings.view_transform='Standard'
    s.view_settings.look='None'
    s.render.film_transparent=False
    s.world=bpy.data.worlds.new('Day')
    s.world.color=linear(bg).tolist()
    s.world.use_nodes=True
    s.world.node_tree.nodes.get("Background").inputs[0].default_value=(*linear(bg),1)
    cam=bpy.data.cameras.new('Review')
    cam.type='ORTHO'
    cam.ortho_scale=max(w,h)/100
    s.camera=bpy.data.objects.new('View',cam)
    s.camera.location=(w/200,-h/200,50)
    s.collection.objects.link(s.camera)
    return s

def displaymesh(f,mat):
    mesh=bpy.data.meshes.new('hard')
    mesh.from_pydata(f.v.tolist(),[],f.tri.tolist())
    mesh.materials.append(mat)
    if 'COLOR_0' in f.attr:
        col=mesh.color_attributes.new('paint','FLOAT_COLOR','POINT')
        for i,c in enumerate(f.attr['COLOR_0']):col.data[i].color=(*c[:3],1)
    else:
        uv=mesh.uv_layers.new()
        t=f.attr['TEXCOORD_0'][f.tri.ravel()].copy()
        t[:,1]=1-t[:,1]
        uv.data.foreach_set('uv',t.astype('f').ravel())
    mesh.update()
    return mesh

def place(mesh,v,x,y,w,h,az,el,scale=None):
    a,e=np.radians([az,el])
    sn,cs=math.sin,math.cos
    R=np.array([[cs(a),sn(a),0],[-sn(a)*sn(e),cs(a)*sn(e),cs(e)],[sn(a)*cs(e),-cs(a)*cs(e),sn(e)]])
    p=v@R.T
    cen=(p.max(0)+p.min(0))*.5
    if scale is None:scale=min(np.array([w,h])/np.ptp(p,0)[:2])
    o=bpy.data.objects.new('Display',mesh)
    bpy.context.collection.objects.link(o)
    o.matrix_world=Matrix.Translation(Vector((np.array([x,-y,0])-cen*scale)/100)) @ Matrix(R.tolist()).to_4x4() @ Matrix.Scale(scale/100,4)
    return scale,cen,R

def render(s,path):
    s.render.filepath=str(root/path)
    bpy.ops.render.render(write_still=True)

def reference():
    s=setup(1500,1250)
    m=material('solid')
    for i,name in enumerate(names):
        g=GLB(name)
        mesh=displaymesh(g,m)
        for j,ang in enumerate([(14,43),(153,20)]):
            place(mesh,g.v,(i%3)*500+125+j*250,(i//3)*250+125,218,205,*ang)
    render(s,'tmp/references.png')

def textured():
    g=GLB('posy0','out')
    p=root/'tmp'/'proof.jpg'
    p.write_bytes(g.view(g.j['images'][0]['bufferView']))
    return material('solid',bpy.data.images.load(str(p)))
def proof():
    s=setup(1600,1620,6,(239,236,218))
    m=textured()
    for i,name in enumerate(names):
        g=GLB(name,'out')
        mesh=displaymesh(g,m)
        for j,ang in enumerate([(18,44),(-156,23)]):
            place(mesh,g.v,(i%3)*532+135+j*266,(i//3)*324+162,250,296,*ang)
    render(s,'tmp/proof.png')

def turn(nameset,tag):
    s=setup(1736,320*len(nameset),9,(217,222,202))
    m=textured()
    for i,name in enumerate(nameset):
        g=GLB(name,'out')
        mesh=displaymesh(g,m)
        for j,ang in enumerate([(0,8),(90,16),(180,7),(-90,20),(-33,38),(133,55)]):
            place(mesh,g.v,144+j*289,i*320+159,274,288,*ang)
    render(s,'tmp/turn'+tag+'.png')
