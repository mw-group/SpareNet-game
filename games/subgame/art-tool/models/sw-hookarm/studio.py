import bpy,bmesh,os
import numpy as np
from mathutils import Matrix,Vector
from rig import *
from paint import bake
def init():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30;scene.frame_start=0;scene.frame_end=90
    scene.view_settings.view_transform='Standard'
    scene.render.image_settings.file_format='JPEG'
    scene.render.image_settings.quality=98
    scene.render.image_settings.color_mode='RGB'
    return scene
def texture(box):
    def read_ink(path):
        source=bpy.data.images.load(os.path.abspath(path))
        w,h=source.size
        assert (w,h)==((2172,724) if path=='concept-flaps.png' else (1536,1024)),path
        src=np.empty(w*h*4,np.float32)
        source.pixels.foreach_get(src)
        bpy.data.images.remove(source)
        src=src.reshape(h,w,4)[::-1,:,:3]
        return src@np.array([.299,.587,.114])*255
    atlas=bake(box,read_ink('concept.png'),read_ink('hood-study.png'),read_ink('concept-hood.png'),read_ink('concept-flaps.png'))
    im=bpy.data.images.new('Brush & lampblack',width=1024,height=1024,alpha=False)
    im.pixels.foreach_set(np.dstack([atlas/255,np.ones((1024,1024))]).astype('f').flatten())
    im.file_format='JPEG'
    im.filepath_raw=os.path.abspath('tmp/weigher.jpg')
    im.save(quality=98)
    return bpy.data.images.load(os.path.abspath('tmp/weigher.jpg'))
def material(im,emit=False):
    mat=bpy.data.materials.new('Print' if emit else 'India ink')
    mat.use_nodes=True
    n=mat.node_tree.nodes;link=mat.node_tree.links.new
    tex=n.new('ShaderNodeTexImage');tex.image=im
    if emit:
        bs=n.new('ShaderNodeEmission')
        link(tex.outputs[0],bs.inputs[0]);link(bs.outputs[0],n.get('Material Output').inputs[0])
    else:
        link(tex.outputs[0],n.get('Principled BSDF').inputs[0])
    n.active=tex
    return mat
def sculpt(m,mat):
    me=bpy.data.meshes.new(m.name)
    me.from_pydata(m.V*.001,[],m.faces)
    for p in me.polygons:p.use_smooth=True
    tx=me.uv_layers.new()
    tx.data.foreach_set('uv',m.uv.astype('f').ravel())
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(me);bm.free();me.update()
    ob=bpy.data.objects.new(m.name,me)
    bpy.context.collection.objects.link(ob)
    for name in bones:ob.vertex_groups.new(name=name)
    for i,w in enumerate(m.W):
        for n,r in w.items():ob.vertex_groups[n].add([i],r,'REPLACE')
    ob.data.materials.append(mat)
    return ob

def flat(name,value):
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    n=mat.node_tree.nodes;link=mat.node_tree.links.new
    bs=n.new('ShaderNodeEmission')
    col=np.array(value)*np.ones(3)
    bs.inputs[0].default_value=(*np.where(col<=10,col/3294.6,((col+14.025)/269.025)**2.4),1)
    link(bs.outputs[0],n.get('Material Output').inputs[0])
    return mat

class Sheet:
    """An orthographic contact sheet. One emission pass, no illumination."""
    def __init__(self,models,objects,im,w,h):
        self.models=models;self.objects=objects
        self.material=material(im,True)
        for o in objects:o.hide_render=True
        s=bpy.context.scene
        s.render.engine='CYCLES'
        s.cycles.device='CPU';s.cycles.samples=3;s.cycles.use_denoising=False
        s.cycles.max_bounces=0
        s.render.resolution_x=w;s.render.resolution_y=h
        s.render.resolution_percentage=100
        s.render.image_settings.file_format='PNG'
        s.render.image_settings.color_mode='RGB'
        self.w,self.h=w,h
        cam=bpy.data.cameras.new('orthographic')
        o=bpy.data.objects.new('plate',cam);bpy.context.collection.objects.link(o)
        cam.type='ORTHO';cam.ortho_scale=max(w,h)*.001
        o.location=(w*.0005,-10,-h*.0005);o.rotation_euler=(pi/2,0,0)
        s.camera=o
        self.mats={}
    def ink(self,col):
        if col not in self.mats:self.mats[col]=flat(str(col),col)
        return self.mats[col]
    def rect(self,x,y,w,h,c,d=4):
        mesh=bpy.data.meshes.new('Paper')
        mesh.from_pydata([(a*.001,d,-b*.001) for a,b in [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]],[],[(0,1,2,3)])
        o=bpy.data.objects.new('Paper',mesh)
        bpy.context.collection.objects.link(o)
        mesh.materials.append(self.ink(c))
    def label(self,x,y,text,sz,col,align='CENTER',track=1.15):
        f=bpy.data.curves.new('type','FONT')
        f.body=text;f.size=sz*.001;f.align_x=align;f.align_y='CENTER';f.space_character=track
        ob=bpy.data.objects.new(text,f);bpy.context.collection.objects.link(ob)
        ob.location=(x*.001,-6,-y*.001);ob.rotation_euler=(pi/2,0,0)
        f.materials.append(self.ink(col))
    def place(self,x,y,h,angle=0,pitch=0,pose=None,mid=False,fit=None,distance=None):
        a=nod(pitch)@yaw(angle)
        ps=[(m.V if pose==None else pose.deform(m))@a.T for m in self.models]
        if distance:
            for q in ps:
                zoom=distance/(distance+q[:,1])
                q[:,0]*=zoom
                q[:,2]=1000+(q[:,2]-1000)*zoom
        p=np.vstack(ps);lo=p.min(0);hi=p.max(0)
        r=h/2000
        if fit:r=min(h/(hi[2]-lo[2]),fit/(hi[0]-lo[0]))
        if mid or fit:x-=r*(lo[0]+hi[0])/2
        if fit:y+=lo[2]*r
        for origin,q in zip(self.objects,ps):
            data=origin.data.copy()
            data.vertices.foreach_set('co',((q*r+v(x,0,-y))*.001).astype('f').ravel())
            data.update()
            o=bpy.data.objects.new('proof',data);bpy.context.collection.objects.link(o)
            o.data.materials.clear();o.data.materials.append(self.material)
    def render(self,file,samples=3):
        s=bpy.context.scene
        s.cycles.samples=samples
        s.render.filepath=os.path.abspath(file)
        bpy.ops.render.render(write_still=True)

def proof(meshes,obs,im):
    sh=Sheet(meshes,obs,im,1900,1390)
    sh.rect(-1,-1,1902,1392,(161,157,151))
    for i,a in enumerate([0,-90,180,-35,90]):
        sh.place(204+i*377,886,854,a,-4 if a==-35 else 0,mid=True)
    sh.rect(0,910,455,480,5,3);sh.rect(455,910,445,480,225,3)
    sh.place(228,1362,428,0,mid=True)
    sh.place(676,1362,428,0,mid=True)
    sh.place(1142,3596,2648,-29,-2)
    sh.place(1616,3535,2620,0,0)
    sh.render('tmp/proof.png')
