"""Flat-textured contact sheet. All cameras share a single orthographic render."""
from controls import *
import os,sys,zlib,struct
from pathlib import Path
from atlas import stamp,load
def png(dest,img):
    def chunk(code,data):return struct.pack('>I',len(data))+code+data+struct.pack('>I',zlib.crc32(code+data)&0xffffffff)
    h,w=img.shape
    payload=np.c_[np.zeros(h,'u1'),np.clip(img,0,255).astype('u1')].tobytes()
    Path(dest).write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,0,0,0,0))+chunk(b'IDAT',zlib.compress(payload,6))+chunk(b'IEND',b''))
def graphics(ms):
    H=3050;W=1600
    base=np.full((H,W),202.,'f');items=[]
    # grayscale numeric type and spacing, kept independent of installed fonts
    glyph=load('type.png')
    def label(x,y,text,size=14,ink=40,alignment='center',track=.145):
        gap=int(size*track);sz=int(size*.71)
        wide=(sz+gap)*len(text)-gap
        if alignment=='center':x-=wide//2
        if alignment=='right':x-=wide
        x=int(x);y=int(y)
        for c in text.upper():
            ix=(ord(c)-32)*44
            iy,jx=np.mgrid[0:size,0:sz]
            mask=sum(stamp(glyph,ix+(jx+dx)*44/sz,(iy+dy)*62/size) for dx in [.2,.5,.8] for dy in [.2,.5,.8])/(255*9)
            mask=np.minimum(mask*1.26,1)
            r=base[y:y+size,x:x+sz];r[:]=mix(r,ink,mask)
            x+=sz+gap
    def outline(x,y,h,fg):
        # human height gauge, crown to ground 1.80 m
        pts=[(0,0),(.034,.009),(.046,.041),(.041,.093),(.026,.118),(.029,.141),(.12,.174),(.141,.209),(.165,.383),(.192,.505),(.186,.567),(.161,.578),(.151,.516),(.112,.39),(.094,.31),(.084,.41),(.104,.52),(.088,.735),(.083,.817),(.075,.948),(.104,.985),(.103,1),(.041,1),(.04,.956),(.027,.814),(.033,.739),(.0,.554)]
        pts+= [(-a,b) for a,b in pts[::-1]]
        for a,b in zip(pts,pts[1:]):
            v0=np.array([x,y])+np.array(a)*h;v1=np.array([x,y])+np.array(b)*h
            d=v1-v0
            if d@d<.01:continue
            l,t=np.floor(np.minimum(v0,v1)-2).astype(int);r,u=np.ceil(np.maximum(v0,v1)+2).astype(int)
            yy,xx=np.mgrid[t:u,l:r]
            q=np.clip(((xx-v0[0])*d[0]+(yy-v0[1])*d[1])/(d@d),0,1)
            dist=np.hypot(xx-v0[0]-q*d[0],yy-v0[1]-q*d[1])
            base[t:u,l:r]=mix(base[t:u,l:r],fg,np.clip(1.25-dist,0,1))
    def card(p,x,top,w,h,angle=0,elev=0,sz=None,only=False,floor=True,center=None):
        x=int(x);top=int(top);w=int(w);h=int(h)
        a=yaw(angle)@pitch(-elev)
        view=np.stack([-a@X,-a@Z,a@Y])
        meshes=ms[:1] if only else ms
        points=[deform(m,p)@view.T for m in meshes]
        P=np.vstack(points);lo,hi=P.min(0),P.max(0)
        scale=min((w-8)/(hi[0]-lo[0]),(h-7)/(hi[1]-lo[1])) if sz==None else sz
        mid=(hi+lo)*.5
        if center is not None:mid=view@center
        offset=v(x+w/2,top+h/2,0)
        if floor:offset[1]=top+h-3-(hi-mid)[1]*scale
        items.append(((x,top,w,h),[(m,(p-mid)*scale+offset) for m,p in zip(meshes,points)]))
    base[:78]=28
    label(39,19,'THE STRIKER',39,234,'left',.16)
    label(1560,30,'COLD FOUNDRY    /    1.80 M',18,207,'right')
    stance=stands(0)
    for a,x,w,title in [(0,10,319,'FRONT'),(90,336,477,'PROFILE'),(180,810,314,'BACK'),(42,1130,463,'THREE QUARTERS')]:
        card(stance,x,99,w,598,a,0,325)
        label(x+w//2,716,title,16)
    base[755:1139]=128
    for i,bg in enumerate([0,125,235]):
        x=i*534
        base[755:1139,x:x+534]=bg
        card(stance,x+18,784,177,304,0,0,160)
        outline(x+253,1085-288,288,[128,180,138][i])
        card(stance,x+349,974,76,114,0,0,48)
        outline(x+465,1085-86.4,86.4,[128,180,138][i])
        label(x+158,1101,'3 M',15,193 if bg<150 else 64)
        label(x+420,1101,'10 M',15,193 if bg<150 else 64)
    # portrait and back study
    base[1139:1577]=162
    for i,(a,c,s) in enumerate([(3,v(0,.137,1.578),1060),(59,v(0,.138,1.568),966),(135,v(0,.043,1.31),455)]):
        card(stance,534*i,1139,532,438,a,2,s,True,False,c)
    base[1577:1621]=43
    label(35,1589,'RANGE OF MOTION',17,235,'left')
    label(1564,1589,'SKIN TESTS',16,211,'right')
    for i,(p,a,el,x,w,name) in enumerate(zip(tests(),[52,14,68,45,115],[3,4,1,4,35],[0,233,571,985,1269],[231,331,408,282,328],['20 DEG BACK','WIDE REACH','2.20 M STRIKE','KNEEL','PRONE'])):
        card(p,x+6,1633,w-12,299,a,el,only=i in [1,3,4],floor=False)
        label(x+w//2,1942,name,15)
    for i,(name,times,a,el,sz) in enumerate([
        ('stands',[0,9,16,19.5,26,39,50,58.5,65,73],32,2,98),
        ('trudge',[0,4,7,11,14,18,22,25,29,33],63,2,79),
        ('work',[0,8,15,21,25,28,30,42,52,66],40,3,61)]):
        y=[1979,2205,2428][i];high=[226,223,252][i]
        base[y:y+high]=[182,211,166][i];base[y:y+36]=40
        label(33,y+9,name,17,237,'left')
        caption=['78 FR   /   30 FPS','36 FR   /   1.50 M/S','78 FR   /   IMPACT 30'][i]
        label(1560,y+10,caption,15,212,'right')
        for j,t in enumerate(times):card(pose(name,t),160*j,y+39,160,high-45,a,el,sz)
    # A rear silhouette pair at the very same scale as the distance panels.
    # The second figure is a drawn height gauge, with bent elbows and the same
    # square hammer end seen behind the heels. Supersample the edge on paper.
    def worker(x0,y0,scale):
        path=[(0,1.8),(.048,1.792),(.077,1.765),(.088,1.721),(.084,1.658),
              (.072,1.626),(.054,1.608),(.055,1.547),(.089,1.533),(.192,1.508),
              (.228,1.482),(.253,1.445),(.29,1.321),(.321,1.228),(.328,1.171),
              (.317,1.138),(.285,1.102),(.233,1.091),(.188,1.102),(.172,1.124),
              (.155,1.042),(.167,.984),(.183,.926),(.196,.844),(.204,.733),
              (.217,.606),(.215,.53),(.225,.419),(.232,.346),(.224,.25),
              (.216,.14),(.228,.092),(.259,.055),(.263,.0),(.148,0),(.141,.031),
              (.149,.125),(.123,.217),(.102,.32),(.095,.434),(.069,.484),
              (.051,.597),(.026,.723),(0,.799)]
        path+= [(-x,y) for x,y in path[::-1]]
        hole=[(.177,1.278),(.199,1.334),(.217,1.227),(.178,1.185)]
        hammer=[(-.15,.032),(-.121,0),(.121,0),(.15,.032),(.15,.312),(.122,.34),(-.122,.34),(-.15,.312)]
        r=round(.36*scale)
        ys,xs=np.mgrid[0:round(1.82*scale)*4,0:8*r]
        xs=(xs+.5)/(4*scale)-r/scale;ys=(ys+.5)/(4*scale)
        def fill(loop):
            inside=np.zeros_like(xs,bool)
            for (x,y),(u,w) in zip(loop,loop[1:]+loop[:1]):
                if w!=y:inside^=((y>ys)!=(w>ys))&(xs < x+(u-x)*(ys-y)/(w-y))
            return inside
        mask=(fill(path)&~fill(hole)&~fill([(-a,b) for a,b in hole]))|fill(hammer)|((np.abs(xs)<.023)&(ys<.84))
        mask=mask.reshape(-1,4,2*r,4).mean((1,3))[::-1]
        base[y0-len(mask):y0,x0-r:x0+r]*=(1-mask)
    base[2680:3050]=222
    base[2680:2721]=42
    label(34,2692,"SILHOUETTE    /    STRIKER + 1.80 M WORKER",16,236,"left")
    label(1563,2692,"POOL LIGHT    /    3 M",16,215,"right")
    base[2721:,830:]=12
    for x0,sz,gap,distance in [(78,80,108,'REAR   /   6 M'),(319,48,79,'REAR   /   10 M')]:
        card(stance,x0-54,2740,108,211,180,0,sz)
        worker(x0+gap,2948,sz)
        label(x0+gap//2,2997,distance,14,45)
    for x0,w,theta,title in [(536,106,0,"FRONT"),(717,183,90,"SIDE")]:
        card(stance,x0-w//2,2740,w,211,theta,0,80)
        label(x0,2997,title+"  /  6 M",14,45)
    card(stance,850,2733,270,298,180,0,160)
    card(stance,1120,2733,455,298,135,0,160)
    # Contact prints outside the sheet, in the same render and lighting.
    count=len(items)
    for i,a in enumerate([0,45,90,135,180,-65]):
        card(stance,1670+i*626,20,624,871,a,0,456)
    for i,a in enumerate([0,42,90,135,180]):
        card(bind(),1670+i*750,924,748,675,a,0,359,True)
    card(stance,5610,600,900,622,21,6,1260,False,False,v(.032,.428,1.233))
    return base,items,count
def proofs(ms,mat,tex):
    import bpy
    from mathutils import Vector
    base,items,count=graphics(ms)
    sc=bpy.context.scene
    for ob in list(sc.objects):ob.hide_render=True
    # The portrait panels are cropped by their own viewports in a separate strip.
    V=[];F=[];UV=[]
    for j,(box,group) in enumerate(items):
        for m,p in group:
            q=p.copy()
            if 10<=j<13:
                q[:,0]+=2600+(j-10)*440
                q[:,1]+=550
            F.extend((m.F+len(V)).tolist())
            V.extend(np.column_stack((q[:,0],-q[:,2],-q[:,1])).tolist())
            UV.append(m.UV)
    data=bpy.data.meshes.new('Poses');data.from_pydata(V,[],F);data.materials.append(mat)
    u=data.uv_layers.new(name='Wash')
    u.data.foreach_set('uv',((np.vstack(UV)/1024)*[1,-1]+[0,1]).astype('f').ravel())
    ob=bpy.data.objects.new('Poses',data);sc.collection.objects.link(ob)
    cam=bpy.data.cameras.new('Flat');obj=bpy.data.objects.new('Flat',cam);sc.collection.objects.link(obj);sc.camera=obj
    cam.type='ORTHO';cam.ortho_scale=6656;cam.clip_start=.1;cam.clip_end=12000
    obj.location=(3328,-5300,-1525);obj.rotation_euler=(pi/2,0,0)
    sc.render.resolution_x=6656;sc.render.resolution_y=3050;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard';sc.render.filepath=os.path.abspath('tmp/unlit.png')
    def flat():
        sc.render.engine='BLENDER_WORKBENCH'
        sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_shadows=False;sh.show_cavity=False;sh.show_object_outline=False
        sc.display.render_aa='16'
    try:flat();bpy.ops.render.render(write_still=True)
    except Exception as error:
        print('Workbench unavailable',error)
        sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=4
        nodes=mat.node_tree.nodes;em=nodes.new('ShaderNodeEmission')
        mat.node_tree.links.new(nodes.get('Image Texture').outputs[0],em.inputs[0])
        mat.node_tree.links.new(em.outputs[0],nodes.get('Material Output').inputs[0])
        bpy.ops.render.render(write_still=True)
    image=bpy.data.images.load(sc.render.filepath)
    arr=np.empty(6656*3050*4,'f');image.pixels.foreach_get(arr)
    arr=arr.reshape(3050,6656,4)[::-1]
    for i,(y,h,bg) in enumerate([(15,886,10),(916,682,167)]):
        area=arr[y:y+h,1664:5426]
        png('tmp/angles%d.png'%i,mix(bg,area[:,:,0]*255,area[:,:,3]))
    area=arr[600:1222,5610:6510]
    png('tmp/grips.png',mix(115,area[:,:,0]*255,area[:,:,3]))
    for j,((x,y,w,h),group) in enumerate(items[:count]):
        a,b=x,y
        if 10<=j<13:a+=2600+(j-10)*440;b+=550
        area=arr[b:b+h,a:a+w];mask=area[:,:,3]
        ink=0 if y==2740 else area[:,:,0]*255
        base[y:y+h,x:x+w]=mix(base[y:y+h,x:x+w],ink,mask)
    sheet=np.vstack([base[:1139],base[2680:],base[1139:2680]])
    png('out/sheet.png',sheet)
