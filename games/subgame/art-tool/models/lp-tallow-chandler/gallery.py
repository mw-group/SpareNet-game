import bpy,numpy as np, math,os
from mathutils import Vector,Matrix
from math import sin,cos,pi
def turn(read,camera,render,emit,args):
    import rig
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=24
    arm=read(rig.dst)
    objects=[bpy.data.objects[n] for n in ('body','shell','glow')]
    for ob in objects:
        mt=ob.data.materials[0]
        emit(mt,next(n for n in mt.node_tree.nodes if n.type=='TEX_IMAGE'))
        ob.hide_render=True
    arm.animation_data.use_nla=False
    def copyframe(action,frame,theta,x,y,w,h,tilt=0,exact=None):
        arm.data.pose_position='REST' if not action else 'POSE'
        if action:
            a=bpy.data.actions[action]
            arm.animation_data.action=a
            arm.animation_data.action_slot=a.slots[0]
            scene.frame_set(frame)
        bpy.context.view_layer.update()
        deps=bpy.context.evaluated_depsgraph_get()
        M=Matrix.Rotation(tilt,4,'X')@Matrix.Rotation(-theta,4,'Z')
        shapes=[];allpoints=[]
        for ob in objects:
            ev=ob.evaluated_get(deps)
            mesh=bpy.data.meshes.new_from_object(ev,depsgraph=deps)
            mesh.transform(M@ev.matrix_world)
            xyz=np.empty(len(mesh.vertices)*3,dtype=np.float32)
            mesh.vertices.foreach_get('co',xyz)
            allpoints.append(xyz.reshape(-1,3))
            shapes.append(mesh)
        p=np.concatenate(allpoints)
        lo=p.min(0);hi=p.max(0)
        sc=exact or min(w/(hi[0]-lo[0]),h/(hi[2]-lo[2]))
        for mesh in shapes:
            ob=bpy.data.objects.new('Pose',mesh)
            scene.collection.objects.link(ob)
            ob.location=(x-(hi[0]+lo[0])*.5*sc,0,y-lo[2]*sc)
            ob.scale=(sc,)*3
        return sc
    if 'poses' in args:
        for j,(name,frames) in enumerate([('idle',[1,25,49,73]),('walk',[1,13,26,39]),('attack',[1,19,31,45]),('throw',[1,17,27,41]),('dazed',[1,17,37,55]),('charge',[1,5,11,15]),('hit',[1,5,9,13]),('melt',[7,17,23,29]),('rise',[5,11,17,27])]):
            for i,f in enumerate(frames):
                copyframe(name,f,[.1,-.6,.62,-1.7][i],-10.4+((4*j+i)%6)*4.16,10.5-4.1*((4*j+i)//6)-1.96,4.06,3.99)
        camera(2100,2100,25,0);render('tmp/poses')
        return
    if 'detail' in args:
        for i,(act,f,a) in enumerate([('',0,.48),('dazed',19,-.76),('idle',1,-1.48)]):
            copyframe(act,f,a,2.3*(i-1),-2.9,4,4,exact=1)
        camera(1920,880,6.8,.035)
        scene.cycles.samples=6
        render('tmp/detail')
        return
    if 'more' in args:
        for j,(name,frames) in enumerate([('melt',[9,13,16,19,23]),('charge',[1,3,5,9,15]),('attack',[16,19,25,30,33])]):
            for i,f in enumerate(frames):
                copyframe(name,f,[-.24,1.3,.53,-.9,-1.88][i],-8+4*i,4-(4*j)-1.96,3.92,3.88)
        camera(1780,1068,20,0);scene.cycles.samples=5;render('tmp/action')
        return
    if "macro" in args:
        copyframe("",0,-.12,-.72,-1.35,4,4,exact=1)
        camera(1520,870,3.2,0);scene.cycles.samples=8;render("tmp/macro")
        return
    if 'range' in args:
        for ang,x in [(-1.57,-5.9),(.84,-2.55),(1.57,.82)]:
            copyframe('',0,ang,x,-1.9,3.65,3.84,.06)
        for x,h in [(3,2.25),(5,1.1),(6.25,.68)]:
            copyframe('idle',23,.17,x,-1.9,h,h,.09)
        camera(1680,510,14,0);scene.cycles.samples=10;render('tmp/range')
        return
    # Orthographic catalogue. Units are 100 pixels. All character colours are straight emission.
    width,height=1600,1060
    camera(width,height,16,0)
    scene.cycles.samples=24
    scene.cycles.pixel_filter_type='BLACKMAN_HARRIS'
    scene.cycles.filter_width=1.3
    def X(p):return (p-800)/100
    def Z(p):return (height/2-p)/100
    yy,xx=np.mgrid[0:height,0:width].astype(np.float32)
    band=np.where(yy<679,(yy-358)/400,(yy-832)/276)
    glow=np.exp(-band**2*1.38-.18*((xx-800)/780)**2)
    backdrop=np.array([24,30,44])+glow[...,None]*np.array([37,43,46])
    def shadow(cx,cy,w,h):
        m=np.exp(-((xx-cx)/w)**2-((yy-cy)/h)**2)
        b=np.exp(-((xx-cx)/(.9*w))**2-((yy-cy)/(.35*h))**2)
        backdrop[:]*=(1-.47*m-.24*b)[...,None]
    def ink(name,color):
        mat=bpy.data.materials.new(name);mat.use_nodes=True
        nt=mat.node_tree
        em=nt.nodes.new('ShaderNodeEmission')
        em.inputs[0].default_value=(*((np.array(color)/255)**2.2),1)
        nt.links.new(em.outputs[0],nt.nodes.get('Material Output').inputs[0])
        return mat
    gold=ink('honey lettering',[255,199,108])
    white=ink('ash lettering',[187,198,207])
    def label(text,x,y,size,space=1.3,align='CENTER',mt=gold):
        curve=bpy.data.curves.new(text,'FONT')
        curve.body=text;curve.size=size*.01
        curve.space_character=space
        curve.align_x=align
        curve.align_y='CENTER'
        curve.materials.append(mt)
        target=bpy.data.objects.new(text,curve)
        scene.collection.objects.link(target)
        target.location=(X(x),-5,Z(y))
        target.rotation_euler.x=pi/2
    label('THE CHANDLER',34,32,33,1.28,'LEFT')
    label('4,388 TRIANGLES    /    1024²    /    UNLIT',1566,32,17,1.12,'RIGHT',white)
    backdrop[32:33,373:1110]=[126,107,82]
    backdrop[677:678,32:-32]=[124,108,86]
    for ang,cx,w in [(0,246,463),(pi*.5,612,241),(pi,973,461),(-.79,1410,352)]:
        sc=copyframe('',0,ang,X(cx),Z(642),w/100,5.54,0 if ang>=0 else .065)
        print('Size',ang,round(sc,3))
        shadow(cx,642,102 if ang!=pi*.5 else 63,11)
    for j,(name,frame,angle,pitch) in enumerate([
        ('idle',1,.14,0),('charge',5,.68,.08),('attack',19,.23,.025),
        ('throw',26,.87,.06),('dazed',17,-.76,.07),('melt',15,.86,.07)]):
        cx=141+j*264
        sc=copyframe(name,frame,angle,X(cx),Z(985),2.53,2.84,pitch)
        print(name,frame,round(sc,2))
        shadow(cx,985,54,6)
        label(name.upper(),cx,1024,19,1.25)
    plate=bpy.data.images.new('Dusk',width,height,alpha=False,float_buffer=True)
    plate.pixels.foreach_set(np.dstack((((backdrop[::-1]/255+.055)/1.055)**2.4,np.ones_like(yy))).astype(np.float32).ravel())
    plate.update()
    bpy.ops.mesh.primitive_plane_add(size=2,location=(0,5,0),rotation=(pi/2,0,0))
    plane=bpy.context.object
    plane.scale=(8,height/200,1)
    mat=ink('Stage',[255]*3)
    n=mat.node_tree.nodes.new('ShaderNodeTexImage')
    n.image=plate
    emit(mat,n);plane.data.materials.append(mat)
    render('out/sheet')
