"""Flat studio. One Workbench pass over independent views of the baked character."""
import os,bpy
from moves import *
from verify import File
from publish import deformed
from mathutils import Vector
W,H=1600,2460
coal=(39,37,36);paper=(237,233,225);slate=(126,123,119)
def rgba(c):return tuple(((x/255+.055)/1.055)**2.4 for x in c)+(1.,)
def sheet(ms,sc,bind):
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.shading.light='FLAT';sc.display.shading.color_type='TEXTURE'
    sc.display.shading.show_cavity=False
    sc.display.shading.show_object_outline=False
    sc.display.render_aa='16'
    for m in ms:m.ob.hide_render=True
    sc.render.resolution_x=W;sc.render.resolution_y=H
    cam=bpy.data.objects.new('press',bpy.data.cameras.new('plate'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.type='ORTHO';cam.data.ortho_scale=H
    cam.data.clip_start=1;cam.data.clip_end=15000;cam.location=(0,0,8000)
    mats={}
    def item(me,c):
        if c not in mats:
            material=bpy.data.materials.new('swatch');material.diffuse_color=rgba(c);mats[c]=material
        me.materials.append(mats[c])
        ob=bpy.data.objects.new('proof',me);sc.collection.objects.link(ob)
        return ob
    def panel(x,y,w,h,c,z=-3010):
        me=bpy.data.meshes.new('paper');me.from_pydata([(0,0,0),(w,0,0),(w,h,0),(0,h,0)],[],[(0,1,2,3)])
        ob=item(me,c);ob.location=(x-W/2,H/2-y-h,z)
    def type_at(x,y,body,size=17,color=paper,align='LEFT',space=1.18):
        font=bpy.data.curves.new('caption','FONT');font.body=body
        font.align_x=align;font.align_y='CENTER';font.size=size;font.space_character=space
        ob=item(font,color);ob.location=(x-W/2,H/2-y,3030)
    gl=File()
    pts,idx=gl.pose()
    indices=[]
    for m,P in zip(ms,pts):
        goal=bind.skin(m)[m.ids]
        indices.append(np.argmin(np.sum((P[None,:,:]-goal[:,None,:])**2,axis=2),axis=1))
    def frame(name,t):
        if name=='stress':return [deformed(m,trial(t,ms[1].P[:ms[1].rock]),bind)[m.ids] for m in ms]
        if name is None:return [P[ix] for P,ix in zip(pts,indices)]
        ts=gl.clips[name][0]
        P,_=gl.pose(name,np.argmin(abs(ts*30-t)))
        return [p[ix] for p,ix in zip(P,indices)]
    def place(x,y,angle=0,height=None,width=None,name=None,t=0,distance=None,scale=None):
        coords=[p@yaw(angle).T for p in frame(name,t)]
        if distance:
            for p in coords:
                p[:,2]-=1.44
                p[:,[0,2]]*=316/(distance-p[:,1:2])
        cloud=np.vstack(coords)
        if not scale:
            scale=1 if distance else min(height/np.ptp(cloud[:,2]),width/np.ptp(cloud[:,0]))
        mid=(cloud.max(0)[0]+cloud.min(0)[0])/2
        low=cloud[:,2].min()
        for m,p in zip(ms,coords):
            mesh=m.ob.data.copy()
            co=(p[:,[0,2,1]]-[mid,low,0])*scale
            mesh.vertices.foreach_set('co',co.astype('f').ravel());mesh.update()
            ob=bpy.data.objects.new('view',mesh);sc.collection.objects.link(ob)
            ob.location=(x-W/2,H/2-y,0)
        return np.ptp(cloud[:,0])*scale,np.ptp(cloud[:,2])*scale
    panel(0,0,W,H,coal,-3020)
    type_at(32,37,'THE TETHERED ONE',37,space=1.08)
    type_at(1565,38,f'SW   /   01       +       {sum(len(m.FT) for m in ms):,} TRIANGLES       +       1024 PX',17,paper,'RIGHT')
    panel(0,74,W,712,(149,146,140))
    for x,ang,cap in [(161,0,'FRONT'),(555,-90,'PROFILE'),(953,180,'BACK'),(1346,-43,'THREE QUARTER')]:
        print('turn',x,place(x,737,ang,scale=221))
        type_at(x,764,cap,16,coal,'CENTER',1.28)
    for i,(c,col) in enumerate([((10,10,10),paper),((123,122,120),paper),((236,232,224),coal)]):
        base=i*W/3
        panel(base,786,W/3,390,c)
        for d,u in [(3,196),(10,397)]:
            place(base+u,1128,distance=d)
            type_at(base+u,1155,str(d)+' M',16,col,'CENTER')
    panel(0,1176,1600,412,(167,163,157))
    for i,(ang,text) in enumerate([(-32,'OVERHEAD'),(69,'BACKBEND'),(-52,'PRONE'),(29,'EXTENDED'),(71,'CURLED')]):
        x=[150,436,801,1163,1450][i]
        wid=[262,280,415,276,273][i]
        w,h=place(x,1543,ang,340,wid,'stress',i)
        print('stress',text,w,h)
        if h<300:
            for ob in list(sc.collection.objects)[-2:]:ob.location.y+=(340-h)*.35
        type_at(x,1565,text,16,coal,'CENTER')
    for row,(name,duration,caption) in enumerate([('idle',96,'IDLE      /      3.2 S'),('walk',48,'WALK      /      1.6 S      /      2.4 M/S')]):
        y=1588+row*290
        panel(0,y+40,1600,250,slate if not row else (154,150,145))
        type_at(25,y+20,caption,16)
        type_at(1574,y+20,'30 FPS       /       '+str(duration)+' FRAMES',15,paper,'RIGHT')
        ts=[round(i*duration/10) for i in range(10)]
        ang=19 if not row else 48
        cloud=[np.vstack(frame(name,t))@yaw(ang).T for t in ts]
        # Uniform film scale, aligned ground line
        scale=min(225/max(C[:,2].max() for C in cloud),151/max(np.ptp(C[:,0]) for C in cloud))
        for i,t in enumerate(ts):
            place(80+i*160,y+277-scale*cloud[i][:,2].min(),ang,name=name,t=t,scale=scale)
    # Cut three enlarged windows directly from the unlit model.
    panel(0,2168,1600,292,(96,93,90))
    def detail(which,angle,center,scale,x0,x1):
        m=ms[which];p=frame(None,0)[which]
        co=((p-center)@yaw(angle).T)[:,[0,2,1]]*scale
        co+=v((x0+x1)/2-W/2,H/2-2314,0)
        mesh=m.ob.data.copy();mesh.vertices.foreach_set('co',co.astype('f').ravel());mesh.update()
        import bmesh
        bm=bmesh.new();bm.from_mesh(mesh)
        for no,pt in [((-1,0,0),(x0-W/2,0,0)),((1,0,0),(x1-W/2,0,0)),((0,1,0),(0,H/2-2170,0))]:
            bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_no=no,plane_co=pt,clear_outer=True)
        bm.to_mesh(mesh);bm.free()
        ob=bpy.data.objects.new('detail',mesh);sc.collection.objects.link(ob)
    detail(0,-17,bind.point("head",v(.001,.075,1.666)),994,0,545)
    for i in (0,1):detail(i,19,bind.pos("footL")+v(-.034,.036,.006),1030,546,1050)
    detail(1,-12,v(.0,0,.276),659,1051,1600)
    panel(0,2168,1600,3,coal,3060);panel(544,2168,3,292,coal,3060);panel(1049,2168,3,292,coal,3060)
    sc.render.filepath=os.path.abspath('out/sheet.png')
    bpy.ops.render.render(write_still=True)
