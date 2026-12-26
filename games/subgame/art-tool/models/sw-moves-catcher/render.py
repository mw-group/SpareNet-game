import bpy
from asset import *
def stage():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH'
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.display.render_aa='8'
    sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE'
    sh.show_shadows=False;sh.show_cavity=False;sh.show_object_outline=False;sh.show_specular_highlight=False
    camera=bpy.data.cameras.new('Lens')
    sc.camera=bpy.data.objects.new('Lens',camera)
    bpy.context.collection.objects.link(sc.camera)
    sc.camera.location=(0,-10,0)
    sc.camera.rotation_euler=(pi/2,0,0)
    camera.type='ORTHO'
    mat=bpy.data.materials.new('Catcher')
    mat.use_nodes=True
    open('tmp/original.jpg','wb').write(jpg)
    ns=mat.node_tree.nodes
    tex=ns.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(os.path.abspath('tmp/original.jpg'))
    mat.node_tree.links.new(tex.outputs['Color'],ns.get('Principled BSDF').inputs['Base Color'])
    ns.active=tex
    return sc,mat
def shots(studio,name,grid,w,h):
    sc,mat=studio
    nr,nc=len(grid),len(grid[0])
    coords=[]
    for i,row in enumerate(grid):
        for j,q in enumerate(row):coords.append(q+vec((j-(nc-1)*.5)*w/h,0,(nr-1)*.5-i))
    faces=np.concatenate([F+len(P)*i for i in range(len(coords))])
    me=bpy.data.meshes.new('Review');me.from_pydata(np.concatenate(coords).tolist(),[],faces.tolist())
    me.uv_layers.new();me.uv_layers[0].data.foreach_set('uv',UV[faces.ravel()%len(P)].ravel())
    ob=bpy.data.objects.new('Review',me)
    bpy.context.collection.objects.link(ob);me.materials.append(mat);me.update()
    sc.render.resolution_x=w*nc;sc.render.resolution_y=h*nr
    sc.render.resolution_percentage=100;sc.camera.data.ortho_scale=max(nr,nc*w/h)
    sc.render.filepath=os.path.abspath('tmp/'+name+'.png')
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(me)
def fit(Q,aspect=1,pad=1.07,ground=False):
    L=Q.min(axis=(0,1));H=Q.max(axis=(0,1))
    if ground:L[2]=min(0,L[2])
    dim=max((H[0]-L[0])/aspect,H[2]-L[2])*pad
    mid=(L+H)*.5
    if ground:mid[2]=L[2]+.46*dim
    return (Q-mid)/dim
def feature(moves):
    st=stage()
    def pose(name,t,a,e,d=1):
        q=xyz(moves[name][0](t))
        return fit((q@rz(a)@rx(-e))[None],aspect=d)[0]
    grid=[]
    for n,t in [('sweep',34),('catch',37.5),('open',66),('die',84)]:
        grid.append([pose(n,t,a,e) for a,e in [(8,9),(90,1),(-40,28),(0,80)]])
    shots(st,'close',grid,550,550)

def gameview(Q):
    # Project the high chase camera from above and behind a 1.8 m hero at y = -2.5 m.
    eye=vec(0,-4.16,5.55)
    axis=unit(vec(0,-.43,.94)-eye)
    m=np.stack([X,axis,np.cross(X,axis)],axis=1)
    v=(Q-eye)@m
    v[:,:,[0,2]]*=6/v[:,:,1:2]
    return v
def review(moves):
    st=stage()
    def view(n,t,az,elev):
        return xyz(moves[n][0](t))@rz(az)@rx(-elev)
    for name,(fn,d) in moves.items():
        Q=np.array([xyz(fn(u)) for u in np.linspace(0,d,12)])
        az,el={'notice':(-19,17),'listen':(14,12),'catch':(38,29),'missed':(59,14),
               'crush':(-49,24),'sweep':(-9,35),'hurt':(25,14),'open':(24,10),'killed':(-39,15),
               'rise':(52,15),'die':(44,23)}[name]
        hero=gameview(Q)
        grid=[fit(Q,ground=True,pad=1.11),fit(Q@rz(90),ground=True,pad=1.11),
              fit(hero,pad=1.09),fit(Q@rz(az)@rx(-el),pad=1.074)]
        shots(st,name,grid,384,384)
    # Warning and contact tests sampled directly from the baked clips.
    holds=np.array([xyz(moves[n][0](t)) for n,t in [('catch',17),('sweep',15)]])
    shots(st,'warnings',[fit(A,1.5) for A in [holds,gameview(holds),holds@rx(-82)]],960,640)
    actions=[]
    for name,t in [('catch',[28,30,31,32,32.75,35.4]),('sweep',[21.6,24,25.125,26.25,29.4,34])]:
        v=np.array([view(name,u,0,60) for u in t])
        actions.append(fit(v,1.16,pad=1.053))
    shots(st,'impact',actions,580,500)
    ref=xyz(moves['notice'][0](0))
    views=[fit((ref@rz(a)@rx(-e))[None],.74)[0] for a,e in [(0,0),(90,0),(180,0),(-42,15)]]
    shots(st,'turn',[views],592,800)
    # Unlit 45-degree vertical FOV distance comparison at ten metres.
    z=ref-Z*.95
    z[:,[0,2]]/=((10+z[:,1:2])*.828427)
    shots(st,'far',[[z]],480,480)
    focus=[('listen',34,-27,28),('missed',40,36,16),('open',66,33,9),('die',84,-31,46)]
    shots(st,'focus',[[fit(view(*q)[None],1.31,pad=1.085)[0] for q in focus]],786,600)
