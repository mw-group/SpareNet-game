"""A contact sheet made only from the re-imported GLB in Flat / Texture mode."""
import bpy,numpy as np,os
from motion import *
from math import pi
from show import times
def setup():
    global scene,cam,arm,orig
    scene=bpy.context.scene;arm=bpy.data.objects['sw-human']
    orig=[bpy.data.objects[n] for n in ('body','parcel')]
    for o in bpy.data.objects:o.hide_render=True
    scene.render.engine='BLENDER_WORKBENCH'
    scene.display.shading.light='FLAT';scene.display.shading.color_type='TEXTURE'
    scene.display.shading.show_specular_highlight=False
    scene.display.render_aa='16'
    scene.render.film_transparent=True
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.view_settings.view_transform='Standard'
    cam=bpy.data.cameras.new('plates');cam.type='ORTHO'
    co=bpy.data.objects.new('proof',cam);scene.collection.objects.link(co)
    cam.clip_end=50000
    co.rotation_euler=(pi/2,0,0);scene.camera=co
    for tr in arm.animation_data.nla_tracks:tr.mute=True
def exposure(w,h,out):
    cam.ortho_scale=max(w,h)
    scene.camera.location=(w/2,-20000,h/2)
    scene.render.resolution_x=w;scene.render.resolution_y=h
    dest=os.path.abspath('tmp/'+out+'.png')
    scene.render.filepath=dest
    bpy.ops.render.render(write_still=True)
    img=bpy.data.images.load(dest)
    pixels=np.empty(w*h*4,'f');img.pixels.foreach_get(pixels)
    bpy.data.images.remove(img)
    return pixels.reshape(h,w,4)[::-1]
def plate(rows,w,h,name):
    assets=[]
    for j,(action,t,angle,size,cz,dx,dist) in enumerate(rows):
        arm.animation_data.action=bpy.data.actions[action]
        scene.frame_set(t)
        bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get()
        for o in orig:
            ev=o.evaluated_get(dg)
            me=bpy.data.meshes.new_from_object(ev,depsgraph=dg)
            P=np.array([v.co[:] for v in me.vertices])
            P=P@np.array(ev.matrix_world)[:3,:3].T+np.array(ev.matrix_world)[:3,3]
            A=(P*[-1,-1,1])@yaw(angle).T
            if o.name=='body':
                if t==0:assert abs(A[:,2].max()-1.72)<.0001
                print(name,action,t,'span',np.round(A.min(0),3),np.round(A.max(0),3))
            if dist:
                A[:,2]-=1.57
                A*=dist/(dist-A[:,1,None])
                A[:,2]+=1.57
            A[:,2]-=cz
            B=A*[-size,-size,size]+[(j+.5)*w+dx,0,h/2]
            me.vertices.foreach_set('co',B.astype('f').ravel());me.update()
            item=bpy.data.objects.new(name,me);scene.collection.objects.link(item)
            assets.append(item)
    raw=exposure(w*len(rows),h,name)
    for item in assets:
        me=item.data
        bpy.data.objects.remove(item,do_unlink=True)
        bpy.data.meshes.remove(me)
    return [raw[:,w*j:w*(j+1)] for j in range(len(rows))]
def sheet():
    setup()
    W=1600
    head=72
    turn=1112
    meet=520
    small=396
    act=421
    strip=39
    M=head+turn
    V=M+strip+meet
    K=V+strip+small
    H=K+4*act
    canvas=np.empty((H,W,3),np.float32)
    paper=np.array([205,201,192])
    coal=np.array([38,37,35])
    words=[]
    def label(s,x,y,sz,align='LEFT',lt=True,space=1.24):
        words.append((s,x,y,sz,align,lt,space))
    def header(y,left,right):
        canvas[y:y+strip]=coal
        label(left,28,y+19,18)
        label(right,1572,y+19,16,'RIGHT')
    def fit(tile,x,y,w,h,zoom=1):
        dh,dw=tile.shape[:2]
        # The margins around each workbench camera crop isolate adjacent views.
        assert w*zoom<=dw and h*zoom<=dh
        a=(dh-h*zoom)//2;b=(dw-w*zoom)//2
        img=tile[a:a+h*zoom,b:b+w*zoom]
        if zoom>1:
            img=img.reshape(h,zoom,w,zoom,4).mean((1,3))
        canvas[y:y+h,x:x+w]=canvas[y:y+h,x:x+w]*(1-img[:,:,3:])+img[:,:,:3]*255*img[:,:,3:]
    def ground(x,y,w):
        x0=max(0,int(x-w*1.85));x1=min(W,int(x+w*1.85))
        j,i=np.mgrid[y-15:y+16,x0:x1]
        canvas[y-15:y+16,x0:x1]*=(1-.24*np.exp(-2*((i-x)/w)**2-((j-y)/(w*.058))**2))[:,:,None]
    canvas[:head]=coal;canvas[head:M]=paper
    label('THE KEEPER OF THE CUPBOARD',30,36,36,space=1.15)
    label('1.72 M     /     3 392 TRIANGLES     /     UNLIT',1570,36,18,'RIGHT')
    rows=[('talk',0,a,588,.86,d,0) for a,d in [(0,0),(90,60),(180,0),(37,34)]]
    for i,tile in enumerate(plate(rows,520,1060,'elevations')):
        x=i*400
        ground(x+200+(0,20,0,10)[i],head+1046,123)
        fit(tile,x,head+10,400,1060)
        label(['FRONT','PROFILE','BACK','THREE QUARTER'][i],x+200,M-29,17,'CENTER',False)
    header(M,'AT THE COUNTER     /     2.5 M','PORTRAIT')
    bg=[[0,0,0],[125,124,121],[238,235,228]]
    view=plate([('talk',0,0,505,1.27,0,2.5)],420,540,'gaze')[0]
    for i in range(3):
        x=348*i;y=M+strip
        canvas[y:y+meet,x:x+348]=bg[i]
        fit(view,x,y,348,meet)
    y=M+strip
    canvas[y:y+meet,1044:]=[153,150,145]
    face=plate([('talk',0,26,1710,1.592,26,0)],900,544,'portrait')[0]
    fit(face,1044,y,556,meet)
    header(V,'SILHOUETTE     /     5 M','FRONT     /     BACK')
    distant=plate([('talk',0,a,203,.87,0,5.) for a in [0,180]],265,396,'far')
    for i in range(3):
        x=round(1600*i/3);end=round(1600*(i+1)/3);y=V+strip
        canvas[y:y+small,x:end]=bg[i]
        for j in range(2):
            p=x+159+j*216
            ground(p,y+380,45)
            fit(distant[j],p-103,y,206,small)
    for r,name in enumerate(times):
        y=K+r*act
        header(y,name.upper(),('%0.1f S'% (lengths[name]/30))+'     /     30 FPS'+('     /     LOOP' if r<2 else ''))
        canvas[y+strip:y+act]=np.array([[207,204,197],[183,180,173],[207,204,197],[183,180,173]])[r]
        angle=[-17,25,74,-25][r]
        frames=times[name]
        rows=[]
        for t in frames:
            dx=[-7,11,28,-11][r]
            if name=='bow':dx+=int(10*sin(pi*t/54))
            rows.append((name,t,angle,196,.86,dx,0))
        for j,tile in enumerate(plate(rows,250,370,'frames-'+name)):
            px=j*200;py=y+strip
            ground(px+100+rows[j][5],py+347,44)
            fit(tile,px,py,200,356)
            label('%03d'%frames[j],px+100,y+act-17,14,'CENTER',False)
    scene.display.shading.color_type='SINGLE'
    scene.display.shading.single_color=(1,1,1)
    for s,x,y,size,align,lt,spacing in words:
        cu=bpy.data.curves.new(s,'FONT');cu.body=s;cu.align_x=align;cu.align_y='CENTER'
        cu.size=size;cu.space_character=spacing
        obj=bpy.data.objects.new(s,cu);scene.collection.objects.link(obj)
        obj.location=(x,0,H-y);obj.rotation_euler=(pi/2,0,0)
    alpha=exposure(W,H,'captions')[:,:,3:]
    for s,x,y,size,align,lt,space in words:
        sl=slice(y-size//2-2,y+size//2+3)
        if np.max(alpha[sl])==0:continue
        col=([234,231,223] if lt else [52,50,46])
        canvas[sl]=canvas[sl]*(1-alpha[sl])+col*alpha[sl]
        alpha[sl]=0
    pic=bpy.data.images.new('The Keeper',width=W,height=H,alpha=False)
    rgba=np.ones((H,W,4),'f');rgba[:,:,:3]=np.clip(canvas[::-1]/255,0,1)
    pic.pixels.foreach_set(rgba.ravel())
    pic.filepath_raw=os.path.abspath('out/sheet.png');pic.file_format='PNG';pic.save()
