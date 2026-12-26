"""Blender unlit stage. Project the deformed triangles into a single contact print."""
from score import *
import bpy,os,json
def windows():
    for n,w,az in [('front',305,0),('side',94,90),('back',305,180),('angle',235,41),('opposite',108,-90),('rear',235,-136)]:
        yield n,w,452,'idle',0,(0,0,1.05),206,az,0
    yield 'portrait',422,302,'idle',0,(.015,0,1.976),960,-19,1
    yield 'close',508,444,'clutch',25.5,(0,-.07,.197),663,-21,30
    yield 'sweep',646,410,'killed',47,(.17,-1.42,.06),165,80,60
    yield 'full',436,430,'clutch',35,(0,0,.24),218,-21,36
    yield 'peer',430,288,'notice',0,(.17,-.038,.033),730,63,28
    yield 'reach',424,355,'clutch',23.5,(0,0,.20),225,5,22
    yield 'packet',452,400,'killed',46,(.33,-1.105,.1),494,55,54
    yield 'long',665,300,'open',39,(0,-1.13,.25),142,83,54
    for i,t in enumerate((0,9,18,23,25.5,35)):
        yield 'tell'+str(i),266,162,'clutch',t,(0,0,.188),156,0,9
        yield 'dist'+str(i),266,200,'clutch',t,(0,0,.13),119,0,46
    for n,dur in lengths.items():
        flat=n in ('open','killed','rise')
        for axis in ('front','side','game'):
            for i,t in enumerate(np.linspace(0,dur,12)):
                tag=n+'_'+axis+str(i)
                w=212;h=176
                if flat:
                    if axis=='front':cam=((.12 if n in ('killed','rise') else 0),-.71,.57),72,0,9
                    if axis=='side':cam=(0,-1.008,.51),44,90,5
                    if axis=='game':h=310;cam=(0,-1.30,.24),53,0,46
                elif n=='notice':
                    if axis=='front':cam=(.18,-.056,.038),423,0,6
                    if axis=='side':cam=(.17,-.028,.034),380,90,9
                    if axis=='game':cam=(.17,-.028,.044),316,0,46
                else:
                    if axis=='front':cam=(0,0,.248),119,0,8
                    if axis=='side':cam=(0,0,.248),129,90,8
                    if axis=='game':cam=(-.048,0,.13),104,0,46
                yield tag,w,h,n,t,*cam

def surface(name,P,F,U,mat):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(np.asarray(P).tolist(),[],np.asarray(F).tolist())
    mesh.update()
    uv=mesh.uv_layers.new(name='UVMap')
    a=np.asarray(U,dtype=np.float32).reshape(-1,2)/1024;a[:,1]=1-a[:,1]
    uv.data.foreach_set('uv',a.ravel());mesh.materials.append(mat)
    book=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(book)
    return book
def material():
    raw=open('refs/sw-underfloor.glb','rb').read()
    l=int.from_bytes(raw[12:16],'little');g=json.loads(raw[20:20+l])
    V=g['bufferViews'][g['images'][0]['bufferView']];offset=l+28+V['byteOffset']
    with open('tmp/original.jpg','wb') as out:out.write(raw[offset:offset+V['byteLength']])
    mat=bpy.data.materials.new('Ink on rag paper')
    mat.use_nodes=True;nt=mat.node_tree
    tx=nt.nodes.new('ShaderNodeTexImage')
    tx.image=bpy.data.images.load(os.path.abspath('tmp/original.jpg'))
    nt.links.new(tx.outputs[0],nt.nodes.get('Principled BSDF').inputs['Base Color'])
    nt.nodes.active=tx
    return mat
def render(m,b,mat,surface):
    samples=dict(np.load('tmp/samples.npz')) if os.path.isfile('tmp/samples.npz') else {}
    import bpy
    from mathutils import Euler
    sc=bpy.context.scene
    for ob in list(sc.objects):ob.hide_render=True
    W=3952;X0=Y0=8;mh=0;pos={}
    P=[];F=[];U=[]
    def clip(t,axis,side,d):
        out=[];a=t[-1];da=(a[axis]-d)*side
        for c in t:
            dc=(c[axis]-d)*side
            if (da<0)!=(dc<0):out.append(a+(c-a)*(da/(da-dc)))
            if dc>=0:out.append(c)
            a,da=c,dc
        return out
    for n,w,h,kind,time,c,s,az,el in windows():
        if X0+w+8>W:X0=8;Y0+=mh+8;mh=0
        mh=max(mh,h)
        pos[n]=[X0,Y0,w,h];ox,oy=X0+w/2,Y0+h/2
        stage=pose(kind,time) if kind=='idle' else moves[kind](time)
        view=rz(az)@rx(-el)
        for model in ([m] if kind=='idle' else [m,b]):
            if kind in samples and '_' in n:
                idx=int(n.split('_')[-1].lstrip('frontsidegam'))
                full=samples[kind][idx]
                pts=full[:len(m.V)] if model is m else full[len(m.V):]
            else:pts=stage.positions(model)
            pp=(pts-c)@view*s
            if '_game' in n or n.startswith('dist'):
                # Perspective, six metres from the boards. Hero mark at (0,-2.5,0).
                # The crop moves with the action, the viewpoint stays over the shoulder.
                lens=rz(9)@rx(-46)
                proj=pts@lens
                xy=proj[:,[0,2]]*6/(6+proj[:,1,None])
                centre=np.array(c)@lens
                pp[:,[0,2]]=(xy-centre[[0,2]]*6/(6+centre[1]))*s
                pp[:,1]=proj[:,1]*s
            tri=np.concatenate([pp[model.F],model.uv,pts[model.F,2,None]],axis=2)
            bounds=[(0,1,-w/2),(0,-1,w/2),(2,1,-h/2),(2,-1,h/2)]
            if model is m and kind!='idle':bounds.append((5,1,-.008))
            lo=tri.min(1);hi=tri.max(1)
            keep=np.ones(len(tri),bool);inside=keep.copy()
            for ax,sign,d in bounds:
                keep&=((hi[:,ax]>=d) if sign>0 else (lo[:,ax]<=d))
                inside&=((lo[:,ax]>=d) if sign>0 else (hi[:,ax]<=d))
            for idx in np.where(keep)[0]:
                t=tri[idx]
                if not inside[idx]:
                    for ax,sign,d in bounds:
                        t=clip(t,ax,sign,d)
                        if len(t)<3:break
                    if len(t)<3:continue
                    t=np.array(t)
                offset=len(P)
                P.extend((t[:,:3]+[ox,0,-oy])*.001)
                for j in range(1,len(t)-1):
                    F.append([offset,offset+j,offset+j+1]);U.append(t[[0,j,j+1],3:5])
        X0+=w+8
    H=Y0+mh+8
    book=surface('Contact print',P,F,U,mat)
    cd=bpy.data.cameras.new('Orthographic print');camera=bpy.data.objects.new('Orthographic print',cd)
    bpy.context.collection.objects.link(camera)
    cd.type='ORTHO';cd.ortho_scale=max(H,W)*.001
    camera.location=(W*.0005,-5,-H*.0005);camera.rotation_euler=(pi/2,0,0);sc.camera=camera
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.render_aa="16"
    sc.display.shading.light='FLAT';sc.display.shading.color_type='TEXTURE'
    sc.display.shading.show_shadows=False;sc.display.shading.show_cavity=False
    sc.display.shading.show_specular_highlight=False;sc.display.shading.show_object_outline=False
    sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.resolution_percentage=100
    sc.render.filepath=os.path.abspath('tmp/proofs.png')
    with open('tmp/frames.json','w') as f:json.dump(pos,f)
    print('rendering',W,H,len(F))
    bpy.ops.render.render(write_still=True)
