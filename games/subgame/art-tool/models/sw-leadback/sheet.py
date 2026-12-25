import bpy,os
from sculpt import data
from rig import *
from mathutils import Vector

def material(name,value=None,img=None):
    m=bpy.data.materials.new(name);m.use_nodes=True
    t=m.node_tree;t.nodes.clear()
    out=t.nodes.new('ShaderNodeOutputMaterial')
    sh=t.nodes.new('ShaderNodeEmission')
    t.links.new(sh.outputs[0],out.inputs[0])
    if img:
        tex=t.nodes.new('ShaderNodeTexImage');tex.image=img
        t.links.new(tex.outputs[0],sh.inputs[0])
    else:
        sh.inputs[0].default_value=(*[((c/255+.055)/1.055)**2.4 for c in value],1)
    return m
def link(me,mat):
    ob=bpy.data.objects.new(me.name,me)
    bpy.context.collection.objects.link(ob);me.materials.append(mat)
    return ob

class Page:
    def __init__(self,objects,W,H):
        self.w=W;self.h=H
        self.parts=[]
        for ob in objects:
            P,N,F,A,G,UV,Wt=data(ob)
            self.parts.append((ob,np.column_stack((P,np.ones(len(P)))),Wt))
            ob.hide_render=True
        tex=next(n for n in objects[0].data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
        self.color=material('Flat print',img=tex.image)
    def rect(self,x,y,w,h,c,d=950):
        me=bpy.data.meshes.new('paper');me.from_pydata([(x,d,-y),(x+w,d,-y),(x+w,d,-y-h),(x,d,-y-h)],[],[(0,1,2,3)])
        link(me,material('ground',c))
    def label(self,text,x,y,scale=14,c=(72,68,64)):
        cr=bpy.data.curves.new('type','FONT')
        cr.body=text;cr.align_x='CENTER';cr.align_y='CENTER';cr.size=scale
        cr.space_character=1.18
        ob=link(cr,material('printing ink',c));ob.location=(x,400,-y)
        ob.rotation_euler=(pi/2,0,0)
    def figure(self,frame,x,base,scale,yaw=0,down=0,center=True):
        q=rx(-down)@rz(yaw)
        arrays=[]
        for ob,P,W in self.parts:
            A=(W@frame.palette().reshape(len(bones),12)).reshape(-1,3,4)
            coords=np.einsum('ijk,ik->ij',A,P)@q.T*scale
            arrays.append(coords)
        allp=np.concatenate(arrays)
        dx=(allp[:,0].min()+allp[:,0].max())*.5 if center else 0
        dz=allp[:,2].min()
        for (ob,P,W),coords in zip(self.parts,arrays):
            me=ob.data.copy();me.materials.clear()
            me.vertices.foreach_set('co',np.array(coords+v(x-dx,0,-base-dz),'f').ravel())
            me.update();link(me,self.color)
    def save(self,name,samples=4):
        scene=bpy.context.scene;rr=scene.render
        cam=bpy.data.cameras.new('Orthographic');cam.type='ORTHO';cam.ortho_scale=max(self.w,self.h)
        cam.clip_end=10000;cam.clip_start=1
        view=bpy.data.objects.new('Proof',cam)
        bpy.context.collection.objects.link(view)
        view.location=(self.w/2,-2000,-self.h/2)
        view.rotation_euler=(pi/2,0,0);scene.camera=view
        scene.view_settings.view_transform='Standard'
        rr.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=samples
        scene.cycles.use_denoising=False;scene.cycles.max_bounces=0
        rr.resolution_percentage=100;rr.resolution_x=self.w;rr.resolution_y=self.h
        rr.image_settings.file_format='PNG';rr.image_settings.color_mode='RGB'
        rr.filepath=os.path.abspath(name);bpy.ops.render.render(write_still=True)
def proof(objects):
    p=Page(objects,1720,1072);p.rect(0,0,1720,1072,(168,163,157))
    for row,views in enumerate(((0,-90,180),(41,90,143))):
        for i,a in enumerate(views):p.figure(Pose(),290+570*i,512+524*row,211,a,7 if row else 0)
    p.save('tmp/proof.png')
def sheet(objects):
    from moves import walk,study,idle
    p=Page(objects,1600,1160)
    p.rect(0,0,1600,1160,(203,198,190))
    for i,a in enumerate((0,-90,180,37)):
        p.figure(Pose(),201+399*i,393,161 if i<3 else 150,a,0 if i<3 else 7)
        p.label(['FRONT','PROFILE','BACK','THREE QUARTER'][i],201+399*i,416)
    for i,c in enumerate([(40,38,37),(126,123,119),(229,225,217)]):
        x=round(i*1600/3);p.rect(x,438,534,204,c,910)
        p.figure(idle(0),x+267,622,76,0,2)
    p.rect(0,642,1600,307,(180,175,168),910)
    for n,x,sc,a,tilt in [('raise',161,89,-46,3),('bow',465,109,43,2),
                           ('belly',785,101,-76,7),('back',1117,102,73,11),('knee',1439,107,-60,3)]:
        p.figure(study(n),x,909,sc,a,tilt)
        p.label({'raise':'OVERHEAD','bow':'BRACE','belly':'PRONE','back':'SUPINE','knee':'KNEEL'}[n],x,929)
    p.rect(0,949,1600,211,(218,214,207),910)
    for i in range(10):p.figure(walk(i*4.5),80+i*160,1111,62,-62,3)
    p.label('WALK    /    1.5 m/s                                 45 FRAMES    /    30 FPS',800,1137)
    p.save('out/sheet.png',10)
