from theatre import *
import json,os
# Each print window is in pixels. Orthos share the same magnification.
def windows():
    for n,w,angle in [('front',430,0),('profile',121,90),('back',430,180),('turn',316,45),('return',303,135),('other',121,-90)]:
        yield n,w,620,'idle',0,(0,0,1.05),278,angle,0
    yield 'portrait',545,300,'idle',0,(.012,0,1.993),1132,-11,4
    yield 'nails',450,300,'idle',0,(-.55,-.005,.486),729,-17,3
    yield 'detail',605,300,'listens',51,(.158,.049,.044),1080,64,49
    yield 'warning',376,282,'warning',0,(0,0,.156),243,7,20
    yield 'grasp',346,282,'grasp',0,(0,0,.217),438,-20,24
    yield 'press',443,282,'press',0,(0,0,.225),287,0,67
    yield 'prone',435,282,'prone',0,(0,0,.084),126,-67,65
    for d,w,h in [(3,240,330),(10,91,126),(15,64,78)]:
        yield 'm'+str(d),w,h,'idle',0,(0,0,1.05),439/d,180 if d==15 else 0,0
    for i in range(10):
        yield 'l'+str(i),158,137,'listens',i*12,(.151,.01,.051),303,71,54
        yield 'd'+str(i),158,121,'drags',i*3.6,(-.07,-.599,.025),452,-9,13
def render(m,b,mat,surface):
    import bpy
    from mathutils import Euler
    sc=bpy.context.scene
    for ob in list(sc.objects):ob.hide_render=True
    W=1800;X0=Y0=8;mh=0;pos={}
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
        stage=pose(kind,time)
        view=rz(az)@rx(-el)
        for model in ([m] if kind=='idle' else [m,b]):
            pts=stage.positions(model)
            pp=(pts-c)@view*s
            tri=np.concatenate([pp[model.F],model.uv,pts[model.F,2,None]],axis=2)
            bounds=[(0,1,-w/2),(0,-1,w/2),(2,1,-h/2),(2,-1,h/2)]
            if model is m and kind in ('listens','drags','warning','grasp','press'):bounds.append((5,1,0))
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
    sc.display.shading.light='FLAT';sc.display.shading.color_type='TEXTURE'
    sc.display.shading.show_shadows=False;sc.display.shading.show_cavity=False
    sc.display.shading.show_specular_highlight=False;sc.display.shading.show_object_outline=False
    sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.render.resolution_x=W*2;sc.render.resolution_y=H*2;sc.render.resolution_percentage=100
    sc.render.filepath=os.path.abspath('tmp/proofs.png')
    with open('tmp/frames.json','w') as f:json.dump(pos,f)
    print('rendering',W,H,len(F))
    bpy.ops.render.render(write_still=True)
