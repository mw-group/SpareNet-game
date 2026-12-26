"""Proof renders from decoded GLB triangles. Only the diffuse JPEG feeds
a unit emission shader, no world lighting, scene grading or shadows."""
from motion import *
import os,bpy,blf,imbuf
from mathutils import Matrix
import proof
def start(tex):
    global sc,cam,mat
    sc=bpy.data.scenes.new('Print');bpy.context.window.scene=sc
    sc.render.engine='CYCLES';sc.cycles.device='CPU'
    sc.cycles.samples=4;sc.cycles.use_denoising=False;sc.cycles.max_bounces=0
    sc.render.film_transparent=True;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    cam=bpy.data.objects.new('Print',bpy.data.cameras.new('Print'))
    sc.collection.objects.link(cam);sc.camera=cam
    mat=emission(tex)
def emission(tex):
    m=bpy.data.materials.new('proof');m.use_nodes=True
    tr=m.node_tree;tr.nodes.clear()
    img=tr.nodes.new('ShaderNodeTexImage');img.image=tex
    e=tr.nodes.new('ShaderNodeEmission');out=tr.nodes.new('ShaderNodeOutputMaterial')
    tr.links.new(img.outputs[0],e.inputs[0]);tr.links.new(e.outputs[0],out.inputs['Surface'])
    return m
def merged(items,material):
    verts=np.concatenate([t for t,u in items]).reshape(-1,3)
    uv=np.concatenate([u for t,u in items]).reshape(-1,2)/512
    uv[:,1]=1-uv[:,1]
    me=bpy.data.meshes.new('Review')
    me.from_pydata(verts.tolist(),[],np.arange(len(verts)).reshape(-1,3).tolist())
    me.uv_layers.new().data.foreach_set('uv',np.ascontiguousarray(uv,dtype='f').ravel())
    me.materials.append(material);me.update()
    ob=bpy.data.objects.new('Review',me);sc.collection.objects.link(ob)
    return ob
def pixels(path):
    im=bpy.data.images.load(os.path.abspath(path),check_existing=False)
    w,h=im.size
    buf=np.empty(w*h*4,'f');im.pixels.foreach_get(buf)
    bpy.data.images.remove(im)
    return buf.reshape(h,w,4)[::-1]
def tile(items,w,h,bg=130,ctr=(0,0,.88),scale=1.95,az=0,el=0,dist=0,extra=None):
    objects=[merged(items,mat)]
    if extra is not None:objects.append(merged(*extra))
    Q=rot(Z,rad(az))@rot(X,rad(90-el))
    cam.location=V(*ctr)+Q[:,2]*(dist or 12)
    cam.rotation_euler=Matrix(Q).to_euler();cam.data.type='PERSP' if dist else 'ORTHO'
    cam.data.sensor_fit='HORIZONTAL'
    cam.data.ortho_scale=scale*w/h
    if dist:cam.data.lens=cam.data.sensor_width*dist/(scale*w/h)
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.filepath=os.path.abspath('tmp/print.png')
    bpy.ops.render.render(write_still=True,scene=sc.name)
    for ob in objects:
        me=ob.data;bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(me)
    pix=pixels('tmp/print.png')
    return pix[:,:,:3]*255*pix[:,:,3:]+np.array(bg)*(1-pix[:,:,3:])
def letter(path,labels):
    ib=imbuf.load(os.path.abspath(path))
    with blf.bind_imbuf(0,ib):
        for txt,x,y,sz,col,align in labels:
            blf.size(0,sz);blf.color(0,col/255,col/255,col/255,1)
            pos=x-blf.dimensions(0,txt)[0]*align
            blf.position(0,pos,ib.size[1]-y,0);blf.draw_buffer(0,txt)
    imbuf.write(ib,filepath=os.path.abspath(path))
def test(kin,img):
    start(img)
    a=tile(proof.batch(kin),620,700,bg=[221,219,211],az=12,el=3)
    proof.save(a,'tmp/angle.png')
    letter('tmp/angle.png',[('THE HOUSEHOLD',12,36,20,31,0)])

def hero():
    """Pose the provided traveller at the beginning of ready, for scale only."""
    from publish import read,arr,qr,axis
    from verify import embedded
    g,b=read('refs/sw-body.glb')
    path=os.path.abspath('tmp/traveller.jpg')
    open(path,'wb').write(embedded(g,b))
    material=emission(bpy.data.images.load(path))
    # The supplied collision-scale hero has a coloured blockout material.
    # Set it in charcoal so it reads as a foreground scale figure.
    tr=material.node_tree
    greys=tr.nodes.new('ShaderNodeRGBToBW')
    density=tr.nodes.new('ShaderNodeMath');density.operation='MULTIPLY';density.inputs[1].default_value=.085
    tr.links.new(next(n for n in tr.nodes if n.type=='TEX_IMAGE').outputs[0],greys.inputs[0])
    tr.links.new(greys.outputs[0],density.inputs[0])
    tr.links.new(density.outputs[0],next(n for n in tr.nodes if n.type=='EMISSION').inputs[0])
    nodes=g['nodes'];clip=next(c for c in g['animations'] if c['name']=='ready')
    for c in clip['channels']:
        samp=clip['samplers'][c['sampler']]
        nodes[c['target']['node']][c['target']['path']]=arr(g,b,samp['output'])[0]
    world={}
    def rec(j,parent):
        n=nodes[j]
        U=np.array(qr(n.get('rotation',[0,0,0,1])).to_matrix().to_4x4())
        U[:3,3]=n.get('translation',[0,0,0])
        world[j]=parent@U
        for child in n.get('children',[]):rec(child,world[j])
    for j in g['scenes'][0]['nodes']:rec(j,np.eye(4))
    items=[]
    for n in nodes:
        if 'mesh' not in n:continue
        sk=g['skins'][n['skin']]
        transforms=np.array([world[i]@row.reshape(4,4).T for i,row in zip(sk['joints'],arr(g,b,sk['inverseBindMatrices']))])
        for prim in g['meshes'][n['mesh']]['primitives']:
            att={k:arr(g,b,v) for k,v in prim['attributes'].items()}
            local=np.c_[att['POSITION'],np.ones(len(att['POSITION']))]
            mat=(transforms[att['JOINTS_0']]*att['WEIGHTS_0'][:,:,None,None]).sum(1)
            f=arr(g,b,prim['indices']).reshape(-1,3)
            pts=np.einsum('ijk,ik->ij',mat,local)[:,:3]@axis
            items.append((pts[f],512*att['TEXCOORD_0'][f]))
    return items,material

def print_sheet(ms,prop,tex,p):
    start(tex)
    from proof import batch,save
    def kin(n,mode,t,k):
        f=p.get(n,mode,round((t+72*k/n if mode=='idle' else t)%(72 if mode=='idle' else 24),5))
        return batch(ms,f,k%3,k%3==1)
    def circle(n,mode,t):
        a=pi/n;r=.75/sin(a)
        # Angle the place between two dancers, keeping the table centred.
        result=[(v@rot(Z,a-pi/6).T,u) for v,u in batch(prop)]
        for j in range(n):
            result.extend([((v-r*Y)@rot(Z,-2*j*a).T,u) for v,u in kin(n,mode,t,j)])
        return result
    pale=(225,221,212);ink=(18,18,18);ash=(130,128,124);stone=(192,187,177);black=(39,38,36)
    labels=[];rows=[]
    def H():return sum(r.shape[0] for r in rows)
    def label(txt,x,y,size=15,light=False,align=0):
        labels.append((txt,x,H()+y,size,236 if light else 32,align))
    def bar(left,right,high=46):
        label(left,24,high*.68,17,True)
        label(right,1576,high*.68,15,True,1)
        rows.append(np.full((high,1600,3),black,'f'))
    label('THE HOUSEHOLD',25,52,39,True)
    label('THE DROPFIELDS      /      SECOND SHAPE',1572,50,19,True,1)
    rows.append(np.full((80,1600,3),black,'f'))
    group=[]
    for i,(w,bg,az,el,sk) in enumerate([(550,pale,2,2,False),(500,stone,65,5,True),(550,pale,176,4,False)]):
        items=batch(ms,rest,i,sk)
        group.append(tile(items,w,628,bg,ctr=(.10 if i==1 else 0,0,.83),scale=2.04,az=az,el=el))
        label(['sw-kin    /    headA','sw-kin    /    headB + skirt','sw-kin    /    headC'][i],[275,800,1325][i],602,17,False,.5)
    rows.append(np.hstack(group))
    close=[]
    for i in range(3):
        close.append(tile(batch(ms,rest,i),314,315,[(94,93,90),(112,109,105),(97,95,91)][i],ctr=(0,-.018,1.618),scale=.359,az=[-16,25,-27][i],el=4))
    joined=[]
    for j in [0,-1]:
        for v,u in kin(6,'idle',12,j):
            joined.append(((v-1.5*Y)@rot(Z,-j*pi/3).T,u))
    focus=rot(Z,pi/6)@V(0,-1.5*cos(pi/6),1)
    close.append(tile(joined,658,315,ink,ctr=focus,scale=.421,az=30,el=5))
    label('knotL   +   knotR',1271,292,16,True,.5)
    rows.append(np.hstack(close))
    bar('sw-table     /     THE EMPTY PLACE','TABLE    +    CHAIR                1.00 m    /    0.74 m')
    rows.append(np.hstack([tile(batch(prop),w,456,bg,ctr=(.142,-.21,.45),scale=scale,az=az,el=el) for w,bg,scale,az,el in [(550,stone,1.78,-25,21),(500,ash,1.77,138,12),(550,pale,1.77,32,81)]]))
    bar('sw-kin     /     VALUE STUDY','INK                       GREY                       PAPER')
    chips=[]
    for w,bg in [(550,(4,4,4)),(500,ash),(550,pale)]:
        items=[]
        for k in range(2):
            f=p.get(6,'idle',16 if k==0 else 56)
            items.extend([(v@rot(Z,rad(7 if k==0 else 157)).T+X*(k-.5)*1.93,u) for v,u in batch(ms,f,k,k==1)])
        chips.append(tile(items,w,259,bg,ctr=(0,0,.87),scale=2.055,el=6))
    rows.append(np.hstack(chips))
    bar('THE RING     /     06   —   03','IDLE      2.40 s                       SIDE STEP      2.70 m/s')
    hero_parts,hero_mat=hero()
    for i,n in enumerate([6,5,4,3]):
        a=pi/n;r=.75/sin(a);panels=[]
        for col in range(3):
            w=[550,500,550][col];h=427
            bg=[(10,10,10),ash,pale][col]
            if col==0:
                items=circle(n,'idle',9+17*i)
                panels.append(tile(items,w,h,bg,ctr=(0,0,.89),scale=max(2.49,2*r*.85+.47),az=-8,el=9))
                label(f'0{n}     /     FRONT',16,28,14,True)
            if col==1:
                items=circle(n,'walk',i*3+.5)
                panels.append(tile(items,w,h,bg,ctr=(0,0,.82),scale=2*r+1.24,az=-7,el=83))
                label('ABOVE',566,28,14,True)
            if col==2:
                items=circle(n,'idle',16+i*10)
                scale=3.58 if n>4 else 3.29
                dist=6.45
                traveller=[(v@rot(Z,pi-.25).T+V(-.90,-3.46,0),u) for v,u in hero_parts]
                panels.append(tile(items,w,h,bg,ctr=(0,-.31,.73),scale=scale,el=18,dist=dist,extra=(traveller,hero_mat)))
                label('PLAYER VIEW',1066,28,14,False)
        rows.append(np.hstack(panels))
        if i!=3:rows.append(np.full((2,1600,3),black,'f'))
    bar('sw-kin     /     EXTREMES','SKIN TEST     +     CLOSED WRISTS')
    cards=[]
    for j in range(6):
        width=[309,226,283,277,243,262][j]
        x=sum(c.shape[1] for c in cards)
        if j<5:items=batch(ms,stress(j),j%3)
        else:items=batch(ms,rest,0,False,True)
        az=[0,21,-42,66,68,-16][j]
        ctr=[(0,0,.93),(0,0,1.04),(-.18,-.02,.86),(0,-.105,.79),(0,.072,.621),(0,0,.81)][j]
        scale=[2.37,2.69,2.34,2.19,1.91,2.17][j]
        cards.append(tile(items,width,366,stone if j%2==0 else pale,ctr=ctr,az=az,scale=scale))
        label(['LEVEL','OVERHEAD','PULL','HANG   /   40°','KNEEL','stumpR  +  stumpL'][j],x+width*.5,352,14,False,.5)
    rows.append(np.hstack(cards))
    bar('sw-kin     /     6-walk','24 FRAMES      /      30 FPS')
    rows.append(np.hstack([tile(batch(ms,p.get(6,'walk',t),1,True),200,236,stone,ctr=(0,0,.84),scale=1.96,az=6) for t in range(0,24,3)]))
    data=np.vstack(rows)
    path='out/sheet.png';save(data,path);letter(path,labels)
    preview=bpy.data.images.load(os.path.abspath(path))
    preview.scale(800,int(data.shape[0]/2))
    preview.filepath_raw=os.path.abspath('tmp/press.png');preview.file_format='PNG';preview.save()
