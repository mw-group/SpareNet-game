from stage import *
import bpy

def start(w,h,file,samples=5):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH'
    sc.render.dither_intensity=0
    sc.display.render_aa=str(samples)
    d=sc.display.shading
    d.light='FLAT'
    d.color_type='TEXTURE'
    d.show_shadows=False
    d.show_cavity=False
    d.show_specular_highlight=False
    d.show_object_outline=False
    sc.world=bpy.data.worlds.new('Stage')
    sc.world.color=(.038,.055,.074)
    d.background_type='WORLD'
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.filepath=os.path.abspath(file)
    cam=bpy.data.cameras.new('Orthographic')
    ob=bpy.data.objects.new('Camera',cam)
    ob.location=(w/2,-6000,-h/2)
    ob.rotation_euler=(math.pi/2,0,0)
    cam.type='ORTHO';cam.ortho_scale=max(w,h)
    cam.clip_start=10;cam.clip_end=12000
    sc.collection.objects.link(ob);sc.camera=ob
    with open('tmp/field.jpg','wb') as fp:fp.write(base.texture())
    mat=bpy.data.materials.new('Porcelain')
    mat.use_nodes=True
    nt=mat.node_tree
    t=nt.nodes.new('ShaderNodeTexImage')
    t.image=bpy.data.images.load(os.path.abspath('tmp/field.jpg'))
    nt.links.new(t.outputs[0],nt.nodes.get('Principled BSDF').inputs[0]);nt.nodes.active=t
    return mat
def plot(name,verts,faces,uv,mat):
    me=bpy.data.meshes.new(name)
    faces=np.ascontiguousarray(faces,'i')
    me.vertices.add(len(verts));me.vertices.foreach_set('co',np.ascontiguousarray(verts,'f').ravel())
    me.loops.add(faces.size);me.loops.foreach_set('vertex_index',faces.ravel())
    me.polygons.add(len(faces));me.polygons.foreach_set('loop_start',np.arange(0,faces.size,3,dtype='i'))
    me.update()
    me.uv_layers.new(do_init=False).data.foreach_set('uv',np.ascontiguousarray(uv,'f').ravel())
    ob=bpy.data.objects.new(name,me);me.materials.append(mat)
    bpy.context.collection.objects.link(ob)
    return ob
def grid(mat,poses):
    for obj in (body,sword):
        pts=[]
        for f,x,y,az,el,scale in poses:
            r=pitch(el)@yaw(az)
            p=obj.points(f)@r.T
            pts.append(p*v(-scale,-scale,scale)+v(x,0,-y))
        faces=(np.arange(len(pts))[:,None,None]*len(obj.P)+obj.F).reshape(-1,3)
        uv=np.tile(obj.U[obj.F],(len(pts),1,1))
        plot(obj.name,np.concatenate(pts),faces,uv,mat)
def render():
    bpy.ops.render.render(write_still=True)
def references():
    poses=[]
    mat=start(1920,12*190,'tmp/reference.png')
    for j,n in enumerate([*base.anims,'strafeL','strafeR','back','jog','great-jog','pole-jog']):
        gl=base if n in base.anims else hero
        dur=max(ts[-1] for ts,q in gl.clip(n).values())
        for i in range(12):
            f=gl.pose(n,i*dur/12)
            poses.append((f,160*i+78,190*j+177,(-62 if j not in [6,7,8] else 151),-5,77))
    grid(mat,poses)
    render()
    mat=start(1600,5*309,'tmp/guards.png')
    poses=[]
    for j,n in enumerate(weapons):
        for i in range(8):
            f=hero.pose(n+('ready' if i<4 else 'jog'),0 if i<4 else (i-4)*5.1)
            poses.append((f,200*i+94,309*j+278,[0,-90,180,-135,0,-80,-150,42][i],-4,116))
    grid(mat,poses);render()

def flat(name,color):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    return m

def quads(name,rects,m,depth=500):
    verts=np.array([(a,depth,-b) for x,y,w,h in rects for a,b in [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]])
    faces=np.array([[0,1,2],[0,2,3]])[None]+4*np.arange(len(rects))[:,None,None]
    plot(name,verts,faces.reshape(-1,3),np.zeros((len(rects)*6,2)),m)
def tracks(fx,poses,sz):
    vertices=[];tri=[]
    for frames,x,y,az,el,scale in poses:
        for j,f in enumerate(frames):
            p=pitch(el)@yaw(az)@f.tip()
            centre=p*v(-scale,0,scale)+v(x,-500,-y)
            i=len(vertices)
            rad=sz*(2 if j%3==0 else 1)
            for k in range(8):
                theta=k*math.pi/4
                vertices.append(centre+rad*v(cos(theta),0,sin(theta)))
            for k in range(1,7):tri.append([i,i+k,i+k+1])
    plot('Tip samples',vertices,tri,np.zeros((len(tri)*3,2)),fx)
def strips(folder,fn,group=weapons):
    os.makedirs(folder,exist_ok=True)
    for w in group:
        cw,rh=279,351
        mat=start(cw*13,rh*9,folder+'/'+(w[:-1] or 'sword')+'.png',8)
        poses=[];paths=[];baselines=[]
        for j,d in enumerate(dirs):
            frames=[fn(w,d,i/2) for i in range(36)]
            for k,(az,el) in enumerate([(-90,0),(0,0),(-143,-8)]):
                scale=142 if w=='axe-' else 169
                P=np.vstack([o.points(f) for o in (body,sword) for f in frames])@(pitch(el)@yaw(az)).T
                scale=min(scale,(cw-14)/np.ptp(P[:,0]))
                x=cw/2+.5*scale*(P[:,0].min()+P[:,0].max())
                y=rh*(3*j+k+1)-19
                if el:y-=7
                baselines.append([0,y,cw*13,1.5])
                for i,f in enumerate(frames[::3]):
                    poses.append((f,x+cw*i,y,az,el,scale))
                poses.append((frames[0],x+cw*12,y,az,el,scale))
                paths.append((frames,x+cw*12,y,az,el,scale))
        grid(mat,poses)
        quads('Ground',baselines,flat('Slate',(.15,.19,.22)))
        tracks(flat('Trace',(1,.43,.09)),paths,1.6)
        render()

def label(s,x,y,size,m,align='LEFT',tracking=1.0):
    txt=bpy.data.curves.new('Type','FONT')
    txt.body=s;txt.align_x=align;txt.size=size;txt.space_character=tracking
    txt.materials.append(m)
    ob=bpy.data.objects.new('Type',txt)
    bpy.context.collection.objects.link(ob)
    ob.location=(x,-750,-y)
    ob.rotation_euler=(math.pi*.5,0,0)
    return ob

def sheet(gl):
    # All profile renders share a floor. Within a strip the camera never follows
    # either the hand or the foot. Frame 18 is the repeat and is left out.
    w=1600
    header=259;rh=199;gap=14
    h=header+rh*15+gap*4+60
    mat=start(w,h,'out/sheet.png',16)
    sc=bpy.context.scene
    sc.world.color=(.018,.029,.043)
    panel=flat('Panel',(.027,.043,.062))
    ink=flat('Ivory',(.905,.892,.824))
    soft=flat('Caption',(.48,.63,.71))
    amber=flat('Accent',(.98,.425,.181))
    blue=flat('Support',(.277,.61,.904))
    line=flat('Rule',(.109,.176,.22))
    positions=[]
    stripground=[];bands=[];left=[];right=[]
    label('ARMED LOCOMOTION',48,49,20,amber,tracking=1.25)
    label('Side & back jogs',44,122,77,ink)
    label('15 loops     /     0.60 s     /     30 fps     /     4.7 m/s',48,167,26,soft)
    idle=base.pose('ready',0)
    for (x,az,s) in [(900,0,'Front'),(1047,-90,'Side'),(1250,180,'Back'),(1422,-138,'Three-quarter')]:
        positions.append((idle,x,174,az,0,83))
        label(s,x+(22 if az==-90 else 0),202,18,soft,'CENTER')
    stripground.append((40,221,w-80,1.5))
    cell=(w-68)/12
    centres=34+cell*(np.arange(12)+.5)
    for i,cx in enumerate(centres):
        label('%.2f s'%(i/20),cx,249,16,soft,'CENTER')
    for j,n in enumerate(names):
        y=header+j*rh+(j//3)*gap
        if j//3%2==0 and j%3==0:bands.append((0,y,w,3*rh))
        foot=y+rh-14
        label('%02d'%(j+1),41,y+27,18,amber)
        label(n,84,y+28,24,ink)
        fs=[gl.pose(n,i*1.5) for i in range(12)]
        pts=np.concatenate([m.points(f) for f in fs for m in (body,sword)])
        lo,hi=pts[:,1].min(),pts[:,1].max()
        scale=min((rh-53)/pts[:,2].max(),(cell-9)/(hi-lo),82)
        for i,f in enumerate(fs):
            x=centres[i]-(lo+hi)*.5*scale
            positions.append((f,x,foot,-90,0,scale))
            if i%6<4:
                p=f.pos('toe'+('L' if i<6 else 'R'))
                (left if i<6 else right).append((x+p[1]*scale-6,foot+1,12,2.5))
        stripground.append((37,foot,w-74,1))
    grid(mat,positions)
    quads('Bands',bands,panel,1200)
    quads('Baselines',stripground,line,800)
    quads('Left',left,blue,200);quads('Right',right,amber,200)
    quads('Left key',[(46,h-31,18,3)],blue)
    quads('Right key',[(226,h-31,18,3)],amber)
    label('Left support',75,h-24,19,soft)
    label('Right support',255,h-24,19,soft)
    label('Side view     /     50 ms intervals     /     In place',w-42,h-24,19,soft,'RIGHT')
    render()

def in_game(gl):
    # Perspective projection onto individual panels, at 3.5 m from the spine.
    # Stage is unlit. Third-person camera elevated by 13 degrees.
    size=322
    mat=start(size*8,size*5,'tmp/game.png',8)
    poses=[]
    for j,w in enumerate(weapons):
        for i,(d,t,az) in enumerate([('jogL',.8,180),('jogL',4.5,168),('jogL',8,180),('jogR',2,180),('jogR',7.1,201),('jogR',13,180),('jog-back',3,180),('jog-back',16.2,165)]):
            poses.append((gl.pose(w+d,t),size*(i+.5),size*(j+.53),az))
    for obj in [body,sword]:
        rows=[]
        for f,x,y,az in poses:
            p=(obj.points(f)-v(0,0,.925))@(pitch(13)@yaw(az)).T
            factor=(3.50/(3.50-p[:,1]))
            p[:,0]*=factor;p[:,2]*=factor
            rows.append(p*v(-127,-127,127)+v(x,0,-y))
        faces=(np.arange(len(rows))[:,None,None]*len(obj.P)+obj.F).reshape(-1,3)
        plot(obj.name,np.vstack(rows),faces,np.tile(obj.U[obj.F],(len(rows),1,1)),mat)
    render()
