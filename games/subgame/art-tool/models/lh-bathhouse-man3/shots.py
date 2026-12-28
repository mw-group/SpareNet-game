import bpy,os,sys,mathutils
import numpy as np
from mathutils import Matrix,Vector
from math import *
from collections import Counter,defaultdict
def setup(rig):
    rig.data.pose_position='POSE'
    rig.animation_data_create()
    for track in rig.animation_data.nla_tracks:track.mute=True
def act(rig,a,frame):
    s=bpy.context.scene
    rig.animation_data.action=a
    rig.animation_data.action_slot=a.slots[0]
    s.frame_set(int(frame))
    bpy.context.view_layer.update()
def snapshot(obj,ang,origin,scale=1):
    me=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    ob=bpy.data.objects.new('Take',me)
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world=Matrix.Translation(origin)@Matrix.Rotation(radians(ang),4,'Z')@Matrix.Scale(scale,4)
    return ob
def motioncheck(rig,obj,cam,F,tags):
    s=bpy.context.scene
    setup(rig)
    cam.location.z=0;cam.data.ortho_scale=6.96
    s.render.resolution_x=2020;s.render.resolution_y=1810
    s.display.shading.light='FLAT';s.display.shading.color_type='TEXTURE'
    for i,a in enumerate(list(bpy.data.actions)):
        frames=range(1,int(a.frame_range.y)+1)
        worst={};ct=Counter()
        for f in frames:
            act(rig,a,f)
            ob=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
            P=np.empty(len(ob.data.vertices)*3,np.float32);ob.data.vertices.foreach_get('co',P)
            pts=P.reshape(-1,3)
            tr=mathutils.bvhtree.BVHTree.FromPolygons(pts,F)
            bad=[(i,j) for i,j in tr.overlap(tr) if i<j and not set(F[i])&set(F[j])]
            pairs=Counter((tags[i],tags[j])for i,j in bad)
            for k,t in pairs.items():
                if k not in worst or t>worst[k][0]:worst[k]=t,f
                ct[k]+=1
        print(a.name,' / '.join('%s-%s %s:%s/%s'%(*k,*v,ct[k]) for k,v in worst.items()))
        for j,frame in enumerate([round(len(frames)*.35),round(len(frames)*.68)]):
            act(rig,a,frame)
            k=i*2+j
            snapshot(obj,[10,-30][j],((k%6-2.5)*1.16,0,(1.5-k//6)*1.54-.715))
    obj.hide_render=True
    s.render.filepath=os.path.abspath('moves.png')
    bpy.ops.render.render(write_still=True)
def inspect_pose(rig,obj,F,tags,K,V):
    setup(rig)
    for name,f in [('back',11),('ready',1),('cheer',14),('chop',9),('smash',13),('smash',5),('glad',7)]:
        act(rig,bpy.data.actions[name],f)
        ob=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        P=np.empty(len(ob.data.vertices)*3,np.float32);ob.data.vertices.foreach_get('co',P)
        pts=P.reshape(-1,3)*1000
        tr=mathutils.bvhtree.BVHTree.FromPolygons(pts,F)
        bad=[(i,j) for i,j in tr.overlap(tr) if i<j and not set(F[i])&set(F[j])]
        print(name,f)
        rows=defaultdict(Counter)
        for i,j in bad:
            rows[tags[i],tags[j]][(round(min(k[1] for k in K[i]),3),round(min(k[1] for k in K[j]),3))]+=1
        for k,r in sorted(rows.items()):
            print(k,*r.most_common(5))
        for b in ['head','armL','foreL','handL','handR','legL']:
            print(b,(np.asarray(rig.pose.bones[b].head)*1000).round(),(np.asarray(rig.pose.bones[b].tail)*1000).round())
def active_image(mat):
    for n in mat.node_tree.nodes:
        if n.type=='TEX_IMAGE':
            mat.node_tree.nodes.active=n
            return n.image
def flat(s,cam):
    s.display.shading.light='FLAT'
    s.display.shading.color_type='TEXTURE'
    s.display.shading.show_specular_highlight=False
    s.display.shading.show_shadows=False
    s.view_settings.view_transform='Standard'
    s.display.render_aa='32'
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
def game_distance(obj,rig,cam):
    s=bpy.context.scene;flat(s,cam)
    cam.data.type='PERSP';cam.data.lens=36
    s.render.resolution_x=1110;s.render.resolution_y=740
    setup(rig)
    for name,frame,ang,r,h in [('front',12,0,4,.87),('behind',10,170,2.5,1.23),('contact',5,15,4,1.05),('raise',14,52,3,1.05)]:
        act(rig,bpy.data.actions[{'contact':'smash','raise':'cheer'}.get(name,'ready')],frame)
        cam.location=(sin(radians(ang))*r,-cos(radians(ang))*r,h)
        cam.rotation_euler=(Vector((0,0,.71))-cam.location).to_track_quat('-Z','Y').to_euler()
        s.render.filepath=os.path.abspath('tmp/'+name+'.png')
        bpy.ops.render.render(write_still=True)
def sheet(obj,rig,cam):
    s=bpy.context.scene;flat(s,cam)
    cam.data.type='ORTHO';cam.data.ortho_scale=4
    cam.location=(0,-9,0);cam.rotation_euler=(pi/2,0,0)
    s.render.resolution_x=1600;s.render.resolution_y=1270
    def coord(x,y,d=0):return Vector(((x-800)/400,d,(635-y)/400))
    shadow=[]
    def figure(x,y,width,h,ang,title,frame=0,turn=0):
        if frame:
            act(rig,bpy.data.actions[title],frame)
        ob=snapshot(obj,ang,(0,0,0),1)
        mat=Matrix.Rotation(radians(turn),4,'X')@ob.matrix_world
        xyz=np.array([mat@p.co for p in ob.data.vertices])
        hi=xyz.max(0);lo=xyz.min(0)
        scl=min(h/(hi[2]-lo[2]),width/(hi[0]-lo[0]))
        base=coord(x-.5*(lo[0]+hi[0])*scl,y+lo[2]*scl)
        ob.matrix_world=Matrix.Translation(base)@Matrix.Scale(scl/400,4)@mat
        feet=xyz[xyz[:,2]<lo[2]+.084,0]*scl+800+base[0]*400
        shadow.append((float(np.median(feet)),y+1,max(45,(feet.max()-feet.min())*.8),10 if frame else 16))
    rig.data.pose_position='REST'
    bpy.context.view_layer.update()
    xx=[206,599,982,1381]
    for x,a in zip(xx,[0,-90,180,37]):figure(x,721,376,615,a,'')
    setup(rig)
    takes=[('ready',15,-8),('serve',21,12),('fore',7,28),('back',10,-151),('smash',9,-25),('cheer',9,-14)]
    for i,(name,f,a) in enumerate(takes):
        figure((i+.5)*1600/6,1180 if name!='cheer' else 1168,246,334 if name!='cheer' else 342,a,name,f,5)
    obj.hide_render=True
    # The backdrop and labels are for this camera only.
    paper(s,coord,shadow)
    ink=(.009,.093,.084,1)
    def title(t,x,y,w,sp=1,center=True):
        f=bpy.data.curves.new('Lettering',type='FONT')
        f.body=t;f.align_x='CENTER' if center else 'LEFT'
        f.align_y='CENTER';f.space_character=sp;f.size=1
        ob=bpy.data.objects.new('Label',f);s.collection.objects.link(ob)
        ob.location=coord(x,y,1);ob.rotation_euler[0]=pi/2
        mt=bpy.data.materials.new('Ink');mt.diffuse_color=ink;f.materials.append(mt)
        bpy.context.view_layer.update()
        sc=w/(ob.dimensions.x*400)
        ob.scale=(sc,sc,sc)
    title('Bathhouse Guest',106,51,314,1.018,False)
    title('TABLE TENNIS    /    CHARACTER STUDY',1321,52,455,1.31)
    for x,text,w in zip(xx,['Front','Profile','Back','Three-quarter'],[55,66,49,143]):title(text,x,769,w)
    for i,(name,_,_) in enumerate(takes):
        title(name.upper(),(i+.5)*1600/6,1226,{'ready':70,'serve':66,'fore':55,'back':58,'smash':74,'cheer':71}[name],1.29)
    s.render.filepath=os.path.abspath('out/sheet.png')
    bpy.ops.render.render(write_still=True)
def paper(s,coord,shadows):
    from paint import mix,g,fan
    Y,X=np.mgrid[1269:-1:-1,0:1600].reshape(2,-1)
    bg=mix([250,246,235],[230,241,233],(Y>=808)*1.)
    bg[(Y>=805)&(Y<808)]=[193,212,201]
    bg[abs(Y-84)<=.55]=[208,201,174]
    bg[Y<13]=[231,172,64]
    bg[Y<9]=[20,84,68]
    med=(X-67)**2+(Y-50)**2<=23**2
    bg[med]=[20,91,73]
    mark=fan((X-67)*6,(66-Y)*6+671)
    bg=mix(bg,[255,241,195],mark)
    for x in [407,789,1187]:
        bg[(abs(X-x)<10)&(abs(Y-769)<2)]=[218,154,55]
    for i,(x,y,w,h) in enumerate(shadows):
        r=g(X-x,w*.82)*g(Y-y,h)
        r=r*.16+.064*g(X-x,w*1.13)*g(Y-y,h*1.75)
        bg=mix(bg,[67,48,36],r)
    rgba=np.ones((1270,1600,4),np.float32)
    rgba[:,:,:3]=((bg.reshape(1270,1600,3)/255+.055)/1.055)**2.4
    im=bpy.data.images.new('Stock',1600,1270,float_buffer=True,alpha=False)
    im.pixels.foreach_set(rgba.ravel());im.update()
    mt=bpy.data.materials.new('Ivory');mt.use_nodes=True
    nt=mt.node_tree
    tex=nt.nodes.new('ShaderNodeTexImage');tex.image=im;nt.nodes.active=tex
    nt.links.new(tex.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])
    mesh=bpy.data.meshes.new('Backdrop')
    mesh.from_pydata([coord(x,y,2) for x,y in [(0,1270),(1600,1270),(1600,0),(0,0)]],[],[[0,1,2,3]])
    uv=mesh.uv_layers.new()
    for i,pair in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=pair
    mesh.materials.append(mt)
    ob=bpy.data.objects.new('Backdrop',mesh)
    s.collection.objects.link(ob)
