from pipeline import *
import bpy
from mathutils import Vector
def studio(gl):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='BLENDER_WORKBENCH'
    s.view_settings.view_transform='Standard'
    s.display.render_aa='8'
    sh=s.display.shading
    sh.light='FLAT';sh.color_type='TEXTURE';sh.show_specular_highlight=False
    s.render.dither_intensity=0
    s.world=bpy.data.worlds.new('Backdrop')
    s.world.color=(.034,.05,.076)
    sh.background_type='WORLD'
    c=bpy.data.cameras.new('ortho')
    s.camera=bpy.data.objects.new('film',c)
    s.collection.objects.link(s.camera)
    c.type='ORTHO'
    s.camera.location=(0,0,16)
    open('tmp/field.jpg','wb').write(gl.jpg)
    m=bpy.data.materials.new('Porcelain');m.use_nodes=True
    nodes=m.node_tree.nodes
    tex=nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(os.path.abspath('tmp/field.jpg'))
    m.node_tree.links.new(tex.outputs[0],nodes.get('Principled BSDF').inputs[0])
    nodes.active=tex
    return s,m
def vis(f,gl,az,el):
    right=yaw(az)@X
    back=yaw(az)@pitch(90+el)@-Z
    R=np.array([right,np.cross(back,right),back]).T
    return np.vstack([points(o,f) for o in gl.meshes])@R
def draw(s,m,gl,vs,W,H,path):
    p=np.vstack(vs).astype('f')
    a,b=gl.meshes
    F=np.concatenate([a['F'],b['F']+len(a['P'])])
    fac=(F[None,:,:]+np.arange(len(vs))[:,None,None]*len(vs[0])).astype('i').reshape(-1,3)
    uv=np.tile(np.vstack([a['U'],b['U']]),(len(vs),1,1))
    me=bpy.data.meshes.new('strip')
    me.vertices.add(len(p));me.vertices.foreach_set('co',p.ravel())
    me.loops.add(fac.size);me.loops.foreach_set('vertex_index',fac.ravel())
    me.polygons.add(len(fac));me.polygons.foreach_set('loop_start',np.arange(len(fac),dtype='i')*3)
    me.update(calc_edges=True)
    me.uv_layers.new().data.foreach_set('uv',uv.astype('f').ravel())
    me.materials.append(m)
    ob=bpy.data.objects.new('strip',me);s.collection.objects.link(ob)
    s.camera.data.ortho_scale=max(W,H);s.camera.data.clip_end=2000
    s.camera.location.z=700
    aa=2 if path.endswith('sheet.png') else 1
    s.render.resolution_x=W*aa;s.render.resolution_y=H*aa;s.render.resolution_percentage=100
    s.render.filepath=os.path.abspath(path if aa==1 else "tmp/large.png")
    bpy.ops.render.render(write_still=True)
    if aa==2:
        large=bpy.data.images.load(s.render.filepath)
        large.scale(W,H)
        large.filepath_raw=os.path.abspath(path)
        large.file_format='PNG'
        large.save()
    bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.meshes.remove(me)
def strips(gl,name,px):
    s,m=studio(gl)
    for az,el in ([(90,0)] if name=='accepted' else [(90,0),(180,0),(35,12)]):
        vs=[];w=px;h=int(px*1.04);W=w*12;H=h*len(gl.clips)
        for i,(n,(ts,_)) in enumerate(gl.clips.items()):
            row=[vis(gl.pose(n,t),gl,az,el) for t in np.linspace(0,ts[-1],12)]
            scale=min((w-6)/max(np.ptp(a[:,0]) for a in row),(h-7)/max(a[:,1].max() for a in row),px*.51)
            for j,a in enumerate(row):
                p=(j+.5)*w-W/2
                dx=np.clip(p,p-w*.49-scale*a[:,0].min(),p+w*.49-scale*a[:,0].max())
                vs.append(a*scale+v(dx,H/2-h*(i+1)+6,0))
        draw(s,m,gl,vs,W,H,'tmp/'+name+str(az)+'.png')

def sheet(gl):
    from choreography import dur,hits,loops
    s,m=studio(gl)
    s.world.color=(.012,.024,.042)
    margin=24;row=156;top=226
    W=1600;H=top+row*12+22
    w=118;left=160
    mats={}
    def color(co):
        if co not in mats:
            ma=bpy.data.materials.new('paper'+str(len(mats)))
            ma.diffuse_color=(*co,1)
            mats[co]=ma
        return mats[co]
    ivory=(.87,.84,.75);blue=(.39,.626,.78);gold=(1,.412,.164);gray=(.304,.409,.49)
    def label(x,y,txt,sz,co=ivory,mid=False):
        ft=bpy.data.curves.new('type','FONT')
        ft.body=txt;ft.size=sz;ft.align_x='CENTER' if mid else 'LEFT'
        ft.materials.append(color(co))
        ob=bpy.data.objects.new(txt,ft);s.collection.objects.link(ob)
        ob.location=(x-W/2,H/2-y,340)
    def rect(x,y,w,h,co,depth=-312):
        me=bpy.data.meshes.new('paper')
        me.from_pydata([(x-W/2+dx,H/2-y-dy,depth) for dx,dy in [(0,0),(w,0),(w,h),(0,h)]],[],[(0,3,2,1)])
        me.materials.append(color(co))
        ob=bpy.data.objects.new('ground',me);s.collection.objects.link(ob)
        return ob
    vs=[]
    label(34,51,'SW     /     ANIMATION     +     COMBAT',18,blue)
    label(30,122,'Sword motions',79)
    label(34,163,'12 ACTIONS      /      30 FPS      /      SIDE VIEW',19,gray)
    rect(34,190,38,4,gold)
    label(84,197,'Blade contact',18,ivory)
    rect(246,190,38,4,blue)
    label(296,197,'Loop',18,ivory)
    for j,(az,el,txt) in enumerate([(180,0,'FRONT'),(-90,0,'SIDE'),(0,0,'BACK'),(-37,8,'REAR   3/4')]):
        x=908+j*183
        a=vis(gl.pose('light1',0),gl,az,el)
        vs.append(a*91+v(x-W/2-45.5*(a[:,0].min()+a[:,0].max()),H/2-174,0))
        label(x,202,txt,15,gray,True)
    for i,(n,T) in enumerate(dur.items()):
        y=top+row*i
        rect(margin,y,W-2*margin,row-3,(.024,.044,.067) if i%2==0 else (.018,.034,.055))
        rect(149,y+20,1,row-43,(.069,.103,.135),-279)
        label(39,y+46,'%02d'%(i+1),17,blue)
        label(38,y+82,n,27)
        label(39,y+109,'%.2f s'%(T/30),19,gray)
        line=y+row-15
        x0=left+w/2
        rect(x0,line,11*w,1,(.094,.137,.173),-260)
        if n in hits:
            a,b=hits[n];wd=(b-a)/T*11*w
            rect(x0+a/T*11*w-(3 if wd==0 else 0),line-(3 if wd==0 else 1),max(6,wd),7 if wd==0 else 3,gold,-240)
        if n in loops:
            rect(x0,line,11*w,2,blue,-242)
        strip=[vis(gl.pose(n,t),gl,-90,0) for t in np.linspace(0,T,12)]
        # Distribute room for an extended point across adjacent columns.
        # Hold magnification constant within each action.
        center=np.array([.5*(a[:,0].min()+a[:,0].max()) for a in strip])
        hw=np.array([.5*np.ptp(a[:,0]) for a in strip])
        sc=min((row-31)/max(a[:,1].max() for a in strip),76)
        axis=x0+w*np.arange(12)
        while True:
            lo=axis-22;hi=axis+22
            lo[0]=max(lo[0],left+hw[0]*sc)
            hi[-1]=min(hi[-1],W-26-hw[-1]*sc)
            for j in range(1,12):
                lo[j]=max(lo[j],lo[j-1]+(hw[j-1]+hw[j])*sc+9)
            if (lo<=hi).all():break
            sc-=.25
        for j in reversed(range(11)):
            hi[j]=min(hi[j],hi[j+1]-(hw[j+1]+hw[j])*sc-9)
        for j,a in enumerate(strip):
            x=axis[j]
            if j:lo[j]=max(lo[j],last+(hw[j-1]+hw[j])*sc+9)
            last=np.clip(x,lo[j],hi[j])
            dx=last-x-sc*center[j]
            vs.append(a*sc+v(x+dx-W/2,H/2-line+5,0))
            rect(x-.6,line-2,1.2,5,gray,-252)
    draw(s,m,gl,vs,W,H,'out/sheet.png')

def trails(gl):
    """Inspect the arc over a blow in the plane where it reads most clearly."""
    from choreography import hits
    s,m=studio(gl)
    vs=[];W=12*284;H=len(hits)*272
    mat=bpy.data.materials.new('Point');mat.diffuse_color=(1,.47,.126,1)
    V=[];F=[]
    for i,(n,(a,b)) in enumerate(hits.items()):
        az,el=(180,22) if n in ['light1','light2','run-hit'] else (-90,0)
        start=max(0,a-(1.8 if b==a else .8))
        end=b+(1.8 if b==a else .8)
        x=yaw(az)@X; z=yaw(az)@pitch(90+el)@-Z
        R=np.array([x,np.cross(z,x),z]).T
        def trans(t):return gl.pose(n,t).tip()@R
        ts=np.linspace(start,end,12)
        row=[vis(gl.pose(n,t),gl,az,el) for t in ts]
        xs=np.vstack(row)
        scale=min(267/np.ptp(xs[:,0]),255/np.ptp(xs[:,1]))
        for j,(p,t) in enumerate(zip(row,ts)):
            delta=v((j+.5)*284-W/2-scale*(xs[:,0].min()+xs[:,0].max())/2,
                    H/2-(i+1)*272+6-scale*xs[:,1].min(),0)
            vs.append(p*scale+delta)
            line=np.array([trans(u)*scale+delta for u in np.linspace(ts[max(0,j-2)],t,11)])
            for q,r in zip(line,line[1:]):
                d=unit(np.cross(r-q,Z))*.85
                F.append([len(V)+l for l in range(4)])
                V.extend([v(h[0],h[1],220) for h in (q-d,q+d,r+d,r-d)])
            a0=line[-1];d=v(a0[0],a0[1],221)
            F.append(list(range(len(V),len(V)+12)))
            V.extend([d+yaw(b0)@X*2.35 for b0 in range(0,360,30)])
    me=bpy.data.meshes.new('trace')
    me.from_pydata(V,[],F);me.materials.append(mat)
    s.collection.objects.link(bpy.data.objects.new('trace',me))
    draw(s,m,gl,vs,W,H,'tmp/paths.png')
