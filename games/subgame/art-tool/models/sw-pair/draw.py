import bpy,numpy as np,os
from rig import *
def flat(name,colour=None,image=None):
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    n=mat.node_tree.nodes;m=mat.node_tree.links
    e=n.new('ShaderNodeEmission')
    if image:
        tex=n.new('ShaderNodeTexImage');tex.image=image
        m.new(tex.outputs['Color'],e.inputs['Color'])
    else:
        c=colour/255;c=c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
        e.inputs['Color'].default_value=(c,c,c,1)
    m.new(e.outputs[0],n.get('Material Output').inputs[0])
    return mat
class Page:
    def __init__(self,w,h,img):
        self.w=w;self.h=h
        self.tex=flat('Proof',image=img)
        self.solids={};self.rect(0,0,w,h,187,-6)
        self.V=[];self.F=[];self.U=[]
    def solid(self,c):
        if c not in self.solids:self.solids[c]=flat('Ink '+str(c),c)
        return self.solids[c]
    def mesh(self,V,F,M,uv=None):
        me=bpy.data.meshes.new('print')
        me.from_pydata(V,[],F)
        ob=bpy.data.objects.new('print',me);bpy.context.collection.objects.link(ob)
        me.materials.append(M)
        if uv is not None:
            layer=me.uv_layers.new()
            layer.data.foreach_set('uv',np.asarray(uv,dtype='f').ravel())
        return ob
    def rect(self,x,y,w,h,c,z=-4):
        self.mesh([(x,self.h-y,z),(x+w,self.h-y,z),(x+w,self.h-y-h,z),(x,self.h-y-h,z)],[(0,1,2,3)],self.solid(c))
    def draw(self,p,P,x,y,scale,turn=0,tilt=0,focus=None,dist=None,crop=False):
        R=pitch(tilt)@yaw(turn)
        D=(P-(O if focus is None else focus))@R.T
        Q=D[:,[0,2,1]].copy()
        Q[:,0]*=-1
        Q[:,:2]*=scale
        if dist:Q[:,:2]*=dist/(dist-D[:,1:2])
        Q[:,:2]+=v(x,self.h-y)
        keep=Q[p.F,1].max(axis=1)>self.h-crop if crop else np.ones(len(p.F),bool)
        if crop:Q[:,1]=np.maximum(Q[:,1],self.h-crop)
        self.F.append(p.F[keep]+sum(len(z) for z in self.V))
        self.V.append(Q);self.U.append(p.UV.reshape(-1,3,2)[keep].reshape(-1,2))
    def render(self,path,samples=2):
        self.mesh(np.vstack(self.V).tolist(),np.vstack(self.F).tolist(),self.tex,np.vstack(self.U))
        scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU'
        scene.cycles.samples=samples;scene.cycles.use_denoising=False
        scene.cycles.max_bounces=0
        scene.render.resolution_x=self.w;scene.render.resolution_y=self.h;scene.render.resolution_percentage=100
        scene.render.image_settings.file_format='PNG'
        cam=bpy.data.cameras.new('Paper');cam.type='ORTHO';cam.ortho_scale=max(self.w,self.h)
        cam.clip_start=.1;cam.clip_end=100
        obj=bpy.data.objects.new('Paper',cam);bpy.context.collection.objects.link(obj)
        obj.location=(self.w/2,self.h/2,20)
        scene.camera=obj;scene.render.filepath=os.path.abspath(path)
        bpy.ops.render.render(write_still=True)
