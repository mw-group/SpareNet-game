# Orthographic unlit workbench renders with the atlas from the exported file
s.render.engine='BLENDER_WORKBENCH'
st=s.display.shading
st.light='FLAT'
st.color_type='TEXTURE'
st.show_specular_highlight=False
st.show_cavity=False
st.show_object_outline=False
st.show_shadows=False
s.display.render_aa='16'
s.view_settings.view_transform='Standard'
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.film_transparent=False
s.world=bpy.data.worlds.new('Backdrop')
s.world.color=(.034,.045,.065)
for ob in list(s.objects):ob.hide_render=True
bpy.ops.object.camera_add(location=(0,-1250,0),rotation=(pi/2,0,0))
cam=s.camera=bpy.context.object
cam.data.type='ORTHO'
cam.data.clip_end=3000
def shoot(path,w,h):
    s.render.filepath=os.path.abspath(path)
    cam.data.ortho_scale=w
    s.render.resolution_x=w;s.render.resolution_y=h
    bpy.ops.render.render(write_still=True)
def stage(act,frame,angle,center,base,scale,tilt=0):
    p=xyz.copy() if not act else pose(act,frame)
    R=np.array(Matrix.Rotation(radians(-tilt),3,'X')@Matrix.Rotation(radians(angle),3,'Z'))
    p=p@R.T
    p[:,0]-=.5*(p[:,0].max()+p[:,0].min())
    p[:,2]-=p[:,2].min()
    p*=scale
    p[:,0]+=center;p[:,2]+=base
    for k,model in enumerate(models):
        clone=bpy.data.objects.new('Turntable',model.data.copy())
        s.collection.objects.link(clone)
        indices=sorted({pt for g,f in zip(G,F) if int(g)==k for pt in f})
        clone.data.vertices.foreach_set('co',p[indices].ravel().astype('f'))
        clone.data.update()
    return np.ptp(p,axis=0).round(1)
if 'motion' in opts:
    for i,(act,frames) in enumerate([('idle',[3,33,51]),('walk',[2,10,18]),('attack',[1,8,12,16,20,26]),('hit',[2,6,11]),('rise',[1,18,26]),('melt',[1,8,15,20,25,31])]):
        for k,time in enumerate(frames):
            idx=(0,3,6,12,15,18)[i]+k
            a=[0,-35,-90,0,-35,-75,0,30,68,-35,15,-80,-20,10,65,0,70,0,10,-20,-90,50,-70,12][idx]
            size=stage(act,time,a,(idx%6-2.5)*365,490-475*(idx//6),211,5 if idx>14 else 0)
            print(act,time,size)
    shoot('actions.png',2190,1900)
if 'final' in opts:
    exec(open('composition.py').read())
if 'game' in opts:
    s.world.color=(.007,.011,.02)
    stage('idle',32,0,-380,-310,313)
    stage('walk',20,0,33,-110,115)
    stage('walk',7,0,268,-62,64)
    stage('walk',25,0,440,-42,43)
    shoot('game.png',1200,690)
