"""Batch many frozen poses into orthographic Blender Workbench contact prints."""
from motion import *
import bpy,os,zlib
def png(dest,img):
    def block(code,data):return struct.pack('>I',len(data))+code+data+struct.pack('>I',zlib.crc32(code+data)&0xffffffff)
    h,w=img.shape
    payload=np.c_[np.zeros(h,'u1'),np.clip(img+.5,0,255).astype('u1')].tobytes()
    Path(dest).write_bytes(b'\x89PNG\r\n\x1a\n'+block(b'IHDR',struct.pack('>IIBBBBB',w,h,8,0,0,0,0))+block(b'IDAT',zlib.compress(payload,5))+block(b'IEND',b''))
def setup():
    global sc,cam,mat
    sc=bpy.context.scene
    for o in sc.objects:o.hide_render=True
    cam=bpy.data.cameras.new('Inspection');o=bpy.data.objects.new('Print',cam);sc.collection.objects.link(o);sc.camera=o
    cam.type='ORTHO';cam.clip_start=.1;cam.clip_end=15000
    o.rotation_euler=(pi/2,0,0)
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard';sc.render.filepath=os.path.abspath('tmp/render.png')
    sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_shadows=False;sh.show_cavity=False;sh.show_object_outline=False
    sc.display.render_aa='8'
    file=Path('tmp/Charcoal.jpg')
    file.write_bytes(chunk(src,gs['images'][0]['bufferView']))
    mat=bpy.data.materials.new('Inspection');mat.use_nodes=True;mat.use_backface_culling=True
    nodes=mat.node_tree.nodes
    t=nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(file.absolute()))
    mat.node_tree.links.new(t.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
    nodes.active=t
class Contact:
    def __init__(self,w,h):
        self.w=w;self.h=h
        self.points=[];self.tris=[];self.uv=[];self.count=0
    def frame(self,p,x,y,w,h,angle=0,el=0,size=None,align=True,perspective=None):
        a=yaw(angle)@pitch(-el)
        view=np.stack([-a@X,-a@Z,a@Y])
        points=[deform(m,p)@view.T for m in ms]
        if perspective:
            # project from a pinhole directly above and behind the hero
            mid=view@v(0,0,1.34)
            for q in points:q[:,:2]=mid[:2]+(q[:,:2]-mid[:2])*perspective/(perspective+mid[2]-q[:,2:])
        P=np.vstack(points);lo,hi=P.min(0),P.max(0)
        scale=min((w-9)/(hi[0]-lo[0]),(h-10)/(hi[1]-lo[1]),size or 1.e4)
        q=(lo+hi)*.5;offset=v(x+w*.5,y+h*.5,0)
        if align:offset[1]=y+h-5-(hi[1]-q[1])*scale
        for m,u in zip(ms,points):
            self.points.append(((u-q)*scale+offset)*[1,-1,-1])
            self.tris.append(m.F+self.count);self.count+=len(u)
            self.uv.append(m.uv[m.F.ravel()])
    def print(self):
        w,h=self.w,self.h
        data=bpy.data.meshes.new('Proof')
        P=np.vstack(self.points)[:,[0,2,1]].astype('f');F=np.vstack(self.tris).astype('i')
        data.vertices.add(len(P));data.vertices.foreach_set('co',P.ravel())
        data.loops.add(F.size);data.loops.foreach_set('vertex_index',F.ravel())
        data.polygons.add(len(F));data.polygons.foreach_set('loop_start',np.arange(0,F.size,3,dtype='i'))
        data.update(calc_edges=True);data.materials.append(mat)
        uv=data.uv_layers.new(name='UV')
        uv.data.foreach_set('uv',(np.vstack(self.uv)*[1,-1]+[0,1]).astype('f').ravel())
        o=bpy.data.objects.new('Poses',data);sc.collection.objects.link(o)
        sc.camera.location=(w/2,-6500,-h/2);cam.ortho_scale=max(w,h)
        sc.render.resolution_x=w;sc.render.resolution_y=h
        try:bpy.ops.render.render(write_still=True)
        except Exception as e:
            print(e)
            sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=4
            nodes=mat.node_tree.nodes;em=nodes.new('ShaderNodeEmission')
            mat.node_tree.links.new(nodes.get('Image Texture').outputs[0],em.inputs[0])
            mat.node_tree.links.new(em.outputs[0],nodes.get('Material Output').inputs[0])
            bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(sc.render.filepath)
        pixels=np.empty(w*h*4,'f');im.pixels.foreach_get(pixels)
        pixels=pixels.reshape(h,w,4)[::-1]
        bpy.data.images.remove(im);bpy.data.objects.remove(o,do_unlink=True);bpy.data.meshes.remove(data)
        return pixels[:,:,0]*255,pixels[:,:,3].copy()
def warnings():
    a=Contact(1800,1820)
    for j,p in enumerate([rest]+[pose(n,t) for n,t in warn.items()]):
        for i,(angle,elev) in enumerate([(0,0),(88,0),(0,14)]):
            a.frame(p,j*300,i*600,300,595,angle,elev,177,perspective=6 if i==2 else None)
    ink,mask=a.print();ink[1200:]=0
    png('tmp/warnings.png',mix(210,ink,mask))
def run(quick):
    global pose
    if Path('out/sw-moves-striker.glb').exists() and not quick:
        from readings import decode
        pose=decode
    setup();warnings()
    if not quick:
        proofs()
        sheet()
def proofs():
    # 12 evenly spaced samples in each of three synchronized views.
    for k in range(0,len(clips),4):
        W,H=224,323
        a=Contact(W*12,H*12)
        for i,n in enumerate(list(clips)[k:k+4]):
            for j,t in enumerate(np.linspace(0,clips[n],12)):
                p=pose(n,t)
                for m,(angle,elev) in enumerate([(0,0),(90,0),(0,20)]):
                    a.frame(p,j*W,(i*3+m)*H,W,H,angle,elev,94 if n in hits else 144,perspective=4.5 if m==2 else None)
        ink,mask=a.print()
        proof=mix(np.repeat(np.array([217,187,200]*4),H)[:,None],ink,mask)
        png('tmp/film%d.png'%k,proof)
        for i in range(4):
            part=proof[H*i*3:H*(i+1)*3]
            png('tmp/'+list(clips)[k+i]+'.png',part)
        png('tmp/small%d.png'%k,proof.reshape(12*H//2,2,W*6,2).mean((1,3)))
def sheet():
    import blf,imbuf
    heights=[229,278,278,278,276,229,278,229,229,229,229,228]
    W,H=1600,1060+sum(heights)+40
    a=Contact(W,H)
    paper=np.full((H,W),209.,'f')
    labels=imbuf.new((W,H))
    def label(x,y,title,sz=16,ink=20,align=0,space=1.5,weight=0):
        blf.size(0,sz)
        widths=[blf.dimensions(0,c)[0]+space for c in title]
        x-=align*(sum(widths)-space)
        with blf.bind_imbuf(0,labels):
            blf.color(0,ink/255,ink/255,ink/255,1)
            for c,advance in zip(title,widths):
                for j in range(weight+1):
                    blf.position(0,round(x)+j,H-y,0);blf.draw_buffer(0,c)
                x+=advance
    paper[:87]=22
    label(36,61,'STRIKER',50,244,space=4.8,weight=2)
    label(1558,52,'MOTION STUDY    /    12 ACTIONS    /    30 FPS',19,229,1,2.4)
    paper[87:611]=190
    paper[557:559]=152
    for angle,x,w,title in [(0,11,281,'FRONT'),(90,304,393,'PROFILE'),(180,703,280,'BACK'),(38,982,382,'THREE QUARTERS')]:
        a.frame(rest,x,101,w,461,angle,0,248)
        label(x+w/2,592,title,16,38,.5,2.2)
    # A second scale on the right shows how the overhead reads in play.
    paper[87:611,1364:]=156
    a.frame(rest,1367,169,101,187,0,13,74,perspective=6)
    a.frame(pose('first',12),1467,107,124,249,0,13,74,perspective=6)
    label(1482,388,'6 M',16,12,.5,1.7)
    a.frame(rest,1370,402,98,148,0,9,40,perspective=11)
    a.frame(pose('first',12),1469,402,124,148,0,9,40,perspective=11)
    label(1482,583,'11 M',16,12,.5,1.7)
    paper[611:655]=24
    label(36,640,'HELD WARNINGS',20,237,space=2.2,weight=1)
    label(1560,639,'PLAYER VIEW    /    6 M',16,215,1,1.8)
    paper[655:1060]=232
    for i,n in enumerate(['stands']+list(warn)):
        x=20+260*i
        p=rest if i==0 else pose(n,warn[n])
        a.frame(p,x,666,260,339,0,14,97,perspective=6)
        label(x+130,1035,n.upper(),17,27,.5,2,1)
    y=1060
    for i,(n,d) in enumerate(clips.items()):
        h=heights[i]
        paper[y:y+h]=[199,215][i%2]
        paper[y:y+41]=31
        label(36,y+28,'%02d'%(i+1),17,160,space=1)
        label(90,y+29,n,23,244,space=1.5,weight=1)
        title=''
        if n in hits:title='HIT  %.2f – %.2f S     /     '%(hits[n]/30,hits[n]/30+.12)
        if n=='alone':title='LOOP     /     '+title
        label(1561,y+27,title+'%.2f S'%(d/30),17,224,1,1.4)
        # Timing ruler with eleven intervals. The black mark is the active impact window.
        py=y+h-13
        paper[py:py+1,85:1516]=135
        if n in hits:
            x0=85+round(1430*hits[n]/d);x1=85+round(1430*(hits[n]+3.6)/d)
            paper[py-2:py+3,x0:x1]=23
        angle=[31,22,31,37,28,24,29,20,34,28,33,21][i]
        for j,t in enumerate(np.linspace(0,d,12)):
            x=20+130*j;paper[py-3:py+4,x+65]=86
            a.frame(pose(n,t),x,y+44,130,h-62,angle,5 if n!='die' else 12,63 if n in hits else 87)
        y+=h
    paper[y:]=24
    label(36,y+27,'SW    /    STRIKER',15,212,space=1.7)
    label(1561,y+27,'12 EVEN SAMPLES PER ACTION',15,212,1,1.7)
    ink,mask=a.print()
    ink[655:1060]=0
    plate=mix(paper,ink,mask)
    filename=str(Path('tmp/type.png').absolute())
    imbuf.write(labels,filepath=filename);labels.free()
    im=bpy.data.images.load(filename)
    px=np.empty(W*H*4,'f');im.pixels.foreach_get(px);px=px.reshape(H,W,4)[::-1]
    plate=mix(plate,px[:,:,0]*255,px[:,:,3])
    bpy.data.images.remove(im)
    png('out/sheet.png',plate)
    png('tmp/top.png',plate[:1060])
    png('tmp/thumb.png',plate[:H//2*2].reshape(H//2,2,W//2,2).mean((1,3)))
