import blf, imbuf
from mathutils.geometry import convex_hull_2d

def lights():
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.samples=20 if 'testsheet' not in args else 3
    sc.cycles.max_bounces=3
    sc.cycles.diffuse_bounces=2
    sc.cycles.glossy_bounces=2
    sc.cycles.use_denoising=True
    sc.render.film_transparent=True
    sky=bpy.data.worlds.new('Proof softbox')
    sc.world=sky
    sky.color=(.73,.804,.883)
    def sun(name,direction,power,color,angle):
        d=bpy.data.lights.new(name,'SUN');d.energy=power;d.angle=radians(angle);d.color=color
        ob=bpy.data.objects.new(name,d);sc.collection.objects.link(ob)
        ob.rotation_euler=(-V(direction)).to_track_quat('-Z','Y').to_euler()
    sun('Sun through wired glass',(-.61,1,.79),2.75,(1,.827,.626),32)
    sun('Sky bounce',(1,.15,.62),1.45,(.59,.76,1),49)
    sun('High rim',(.38,.73,-.57),2.95,(1,.89,.72),24)
    sun('Front diffusion',(-.32,-.31,1),1.25,(1.0,.946,.84),66)
    sc.view_settings.view_transform='AgX' 
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=.2

def make_sheet():
    W=1600
    rows=[
        ('turbine',370,(21,16),(-141,13),(34,21)),
        ('pump',368,(32,20),(-149,21),(19,15)),
        ('tank',444,(37,16),(-142,25),(-15,10)),
        ('pipe-straight',236,(34,17),(-126,23),(19,12)),
        ('pipe-bend',335,(-25,31),(144,38),(-22,50)),
        ('pipe-valve',416,(39,24),(-132,27),(17,32)),
        ('ducts',240,(32,18),(-130,19),(24,14)),
        ('switchgear',418,(27,15),(-143,24),(-14,11)),
        ('desk-control',359,(26,31),(-148,19),(-12,32)),
        ('cable-drum',415,(-32,18),(127,23),(31,13)),
        ('crane',544,(18,11),(-146,19),(27,12))]
    if 'testsheet' in args:rows=[rows[i] for i in [0,1,8,10]]
    H=sum(r[1] for r in rows)+164
    data=np.empty((H,W,3),np.float32)
    data[:]=[215,215,206]
    data[:,1147:]=[202,204,196]
    data[:96]=[30,42,44];data[96:101]=[212,144,52]
    labels=[]
    def label(x,y,txt,size,color=(.1,.15,.16),right=False):
        labels.append((x,y,txt,size,color,right))
    label(36,65,'Station machinery',48,(.95,.94,.88))
    label(1563,60,'11 ASSETS     /     '+f'{sum(counts.values()):,}'+' TRIANGLES     /     4096²  SHARED ATLAS',19,(.81,.82,.77),True)
    label(38,133,'01    /    FRONT    +    MATERIALS',17)
    label(602,133,'02    /    REVERSE    +    MATERIALS',17)
    label(1172,133,'03    /    BASE COLOUR ONLY',17)
    y=148;lit=[];flat_items=[]
    for n,(m,hh,*angles) in enumerate(rows):
        data[y:y+1,30:1570]=[153,156,147]
        data[y+15:y+36,37:44]=[175,100,32]
        label(56,y+34,m,25)
        label(1120,y+31,f'{counts[m]:,} TRI',15,(.32,.34,.31),True)
        for j,(a,e) in enumerate(angles):
            lo,hi=[(12,574),(574,1147),(1147,1596)][j]
            X=(lo+hi)*.5;Y=y+hh*.5+11
            w=hi-lo-43;h=hh-79
            dst=lit if j<2 else flat_items
            dst.append((m,a,e,X,Y,w,h))
            _,rot,center,dims=view(m,a,e)
            s=min(w/dims.x,h/dims.y)
            mask=data[y+38:y+hh-2,lo:hi]
            yy,xx=np.ogrid[y+38:y+hh-2,lo:hi]
            corners=[rot@v.co for o in assets[m] for v in o.data.vertices if v.co.z<.001]
            hull=convex_hull_2d([p.xy for p in corners])
            outline=[(X+(corners[k].x-center.x)*s,Y-(corners[k].y-center.y)*s) for k in hull]
            occlusion=np.full(mask.shape[:2],1e5)
            for k,(x1,y1) in enumerate(outline):
                x2,y2=outline[(k+1)%len(outline)]
                if hypot(x2-x1,y2-y1)<1e-4:continue
                if m=='pipe-bend' and hypot(x2-x1,y2-y1)>s*.17:continue
                ratio=np.clip(((xx-x1)*(x2-x1)+(yy-y1)*(y2-y1))/((x2-x1)**2+(y2-y1)**2),0,1)
                dist=np.hypot(xx-x1-ratio*(x2-x1),yy-y1-ratio*(y2-y1))
                occlusion=np.minimum(occlusion,dist)
            f=occlusion if m!="pipe-bend" else occlusion*.75
            mask-=(67*np.exp(-.19*f)+29*np.exp(-.081*f))[:,:,None]
        y+=hh

    def layer(name):
        sheet=bpy.data.images.load(str(root/('tmp/'+name+'.png')),check_existing=False)
        raw=np.empty(W*H*4,dtype=np.float32);sheet.pixels.foreach_get(raw)
        raw=raw.reshape(H,W,4)[::-1]
        a=raw[:,:,3:4]
        data[:]=data*(1-a)+raw[:,:,:3]*a*255.
        bpy.data.images.remove(sheet)
    proof('unlit',W,H,flat_items);layer('unlit')
    lights()
    proof('softlight',W,H,lit);layer('softlight')
    sc.view_settings.view_transform='Standard'
    sc.view_settings.look='None';sc.view_settings.exposure=0
    save_image('tmp/paper.png',data)
    buff=imbuf.load(str(root/'tmp/paper.png'))
    with blf.bind_imbuf(0,buff):
        for x,y,t,size,c,right in labels:
            blf.size(0,size)
            if right:x-=blf.dimensions(0,t)[0]
            blf.color(0,*c,1)
            blf.position(0,x,H-y,0)
            blf.draw_buffer(0,t)
    imbuf.write(buff,filepath=str(root/('hd/preview.png' if 'testsheet' in args else 'out/sheet.png')))
    print('Sheet',W,H)
make_sheet()
