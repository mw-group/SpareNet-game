"""Build command: node blender.mjs make.py
For the 3x supersampled delivery sheet, run python3 -B sheet.py --final
after the build. This also checks the embedded GLB against the accepted asset.
Optional switches: preview (unlit angle tests), rig (skip the proof sheet).
All poses are authored by the analytic IK control rig in controls.py.
"""
import bpy,bmesh,os,sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.getcwd())
from export import *
import controls as ctrl
from mathutils import Matrix,Vector
from gallery import material,scene,render,flip
from inspect_asset import check
from verify_repaint import apply_paint
import sheet

def build(m,mat):
    data=bpy.data.meshes.new(m.name)
    data.from_pydata(((np.array(m.V)+rest_offset)*flip).tolist(),[],m.tri.tolist())
    us=m.uv[m.ff].reshape(-1,2).copy()
    us[:,1]=1-us[:,1]
    data.uv_layers.new()
    data.uv_layers[0].data.foreach_set('uv',us.astype('f').ravel())
    data.materials.append(mat)
    for p in data.polygons:p.use_smooth=True
    data.update()
    assert len(data.polygons)==m.count()
    assert not data.validate()
    return data

def studio(ms,meshes):
    rig=bpy.data.objects.new('sw-recarver',bpy.data.armatures.new('sw-recarver'))
    scene=bpy.context.scene
    scene.collection.objects.link(rig)
    rig.select_set(True);bpy.context.view_layer.objects.active=rig
    scene.render.fps=30;scene.frame_start=0;scene.frame_end=102
    B=bind()
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(p,a,b) in bones.items():
        joint=rig.data.edit_bones.new(n)
        loc=rest_offset if p else O
        joint.head=flip*(a+loc);joint.tail=flip*(b+loc)
        joint.align_roll(Vector(flip*B[n][:,2]))
        if p:joint.parent=rig.data.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    # Rig motion in Blender's bone spaces. The exported joint bases are stored
    # separately so that root is identity and grip +Y points down the tool.
    for m,me in zip(ms,meshes):
        ob=bpy.data.objects.new(m.name,me)
        scene.collection.objects.link(ob)
        ob.parent=rig
        for n in names:ob.vertex_groups.new(name=n)
        for i,weights in enumerate(m.W):
            for n,w in weights.items():ob.vertex_groups[n].add([i],w,'REPLACE')
        ob.modifiers.new('sw-recarver','ARMATURE').object=rig
    rig.animation_data_create()
    for clip,times,poses in keys():
        act=bpy.data.actions.new(clip)
        act.use_fake_user=True
        rig.animation_data.action=act
        for n,(p,a,b) in bones.items():
            pb=rig.pose.bones[n]
            pb.rotation_mode='QUATERNION'
            M=np.array(rig.data.bones[n].matrix_local.to_3x3())
            R=flip[:,None]*M
            prev=None
            for t,f in zip(times,poses):
                q=Matrix(R.T@(f.rot[p].T if p else I)@f.rot[n]@R).to_quaternion()
                if prev and q.dot(prev)<0:q.negate()
                pb.rotation_quaternion=q;prev=q
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                if n=='hips':
                    pb.location=R.T@(f.pos[n]-a-rest_offset)
                    pb.keyframe_insert('location',frame=float(t),group=n)
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        rig.animation_data.action=None
    rig.animation_data.action=bpy.data.actions['idle']
    scene.frame_set(0)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/recarver.blend'))
    for ob in list(scene.objects):bpy.data.objects.remove(ob,do_unlink=True)

def solid(col):
    mat=bpy.data.materials.new('proof ink')
    mat.use_nodes=True
    node=mat.node_tree.nodes.new('ShaderNodeEmission')
    node.inputs[0].default_value=tuple((v/255/12.92 if v<11 else ((v/255+.055)/1.055)**2.4) for v in col)+(1,)
    mat.node_tree.links.new(node.outputs[0],mat.node_tree.nodes.get('Material Output').inputs[0])
    return mat
class Plate:
    def __init__(self,ms,meshes):
        self.ms=ms;self.meshes=meshes;self.labels=[]
        self.depth=4000
    def rect(self,x,y,w,h,c):
        self.depth-=1
        data=bpy.data.meshes.new('field')
        data.from_pydata([(i,self.depth,-j) for i,j in [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]],[],[(0,1,2,3)])
        data.materials.append(solid(c))
        bpy.context.collection.objects.link(bpy.data.objects.new('field',data))
    def text(self):
        for x,y,t,size,c,anchor in self.labels:
            data=bpy.data.curves.new('letter','FONT')
            data.body=t;data.size=size*1.32
            data.align_x={'lm':'LEFT','mm':'CENTER','rm':'RIGHT'}[anchor];data.align_y='CENTER'
            data.materials.append(solid(c))
            ob=bpy.data.objects.new('legend',data)
            ob.location=(x,-1700,-y);ob.rotation_euler=(pi/2,0,0)
            bpy.context.collection.objects.link(ob)
    def view(self,f,x,y,scale,ang=0,el=0,origin=(0,0,0),cut=False,box=None,persp=None):
        R=pitch(-el)@yaw(ang)
        for m,me in zip(self.ms,self.meshes):
            if m.name==('end' if not cut else 'rope'):continue
            P=(m.pose(f)-origin)@R.T
            V=P*flip*scale
            if persp:V*=persp/(persp-P[:,1:2])
            V+=v(x,0,-y)
            mesh=me.copy()
            mesh.vertices.foreach_set('co',V.astype('f').ravel());mesh.update()
            if box:
                # Trim the copies for the plate, interpolating UVs as well
                # as positions. Shortening just the rope would crush its lay.
                x0,y0,x1,y1=box
                cuts=[(0,x0,-1),(0,x1,1),(2,-y0,1),(2,-y1,-1)]
                bm=None
                for axis,limit,sign in cuts:
                    if ((V[:,axis]-limit)*sign).max()<=.001:continue
                    if bm is None:
                        bm=bmesh.new()
                        bm.from_mesh(mesh)
                    normal=Vector((0,0,0));normal[axis]=sign
                    geom=list(bm.verts)+list(bm.edges)+list(bm.faces)
                    bmesh.ops.bisect_plane(bm,geom=geom,plane_co=normal*(sign*limit),
                                            plane_no=normal,clear_outer=True,dist=.0001)
                if bm is not None:
                    bm.to_mesh(mesh);bm.free();mesh.update()
                    if not len(mesh.polygons):continue
            ob=bpy.data.objects.new(m.name,mesh)
            bpy.context.collection.objects.link(ob)
def main():
    os.makedirs('tmp',exist_ok=True)
    os.makedirs('out',exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if hasattr(bpy.context.preferences.filepaths,'file_preview_type'):
        bpy.context.preferences.filepaths.file_preview_type='NONE'
    ms=assemble()
    ctrl.hang+=.02-ms[0].pose(idle(0))[:,2].min()
    init(ms)
    mat0=material(bake())
    meshes=[build(m,mat0) for m in ms]
    if 'preview' in sys.argv:
        from gallery import preview
        preview(ms,meshes)
        return
    studio(ms,meshes)
    write(ms,'tmp/scene.glb')
    # A clean build needs only the source. In a repaint, always carry
    # forward the exact accepted glTF blocks, including every key sample.
    if os.path.exists('out/sw-recarver.glb'):
        apply_paint('out/sw-recarver.glb','tmp/scene.glb','tmp/scene.glb')
    assert os.path.getsize('tmp/scene.glb')<700000
    check(ms,'tmp/scene.glb')
    if 'rig' not in sys.argv:
        scene(sheet.width,sheet.height)
        p=Plate(ms,meshes)
        sheet.design(p)
        p.text()
        bpy.context.scene.cycles.samples=20
        render('tmp/plate.png')
    os.replace('tmp/scene.glb','out/sw-recarver.glb')
    if 'rig' not in sys.argv:os.replace('tmp/plate.png','out/sheet.png')
if __name__=='__main__':main()
