"""Perspective colour checks at gameplay distances with a 55-degree vertical FOV."""
def strip(shot,cam,arm,body,savepic):
    import numpy as np, bpy, math
    from mathutils import Vector
    from rig import action
    def panel(d,azimuth,tilt,mode,frame,h=404,w=360,bg=(.32,.52,.47)):
        action(arm,mode,frame)
        az=math.radians(azimuth)
        ray=Vector((math.sin(az),-math.cos(az),tilt)).normalized()
        rot=(-ray).to_track_quat('-Z','Y')
        inv=rot.inverted()
        deps=bpy.context.evaluated_depsgraph_get()
        pts=np.array([(inv@v.co)[:] for v in body.evaluated_get(deps).data.vertices])
        cam.location=rot@Vector((pts.min(0)+pts.max(0))/2)+ray*d;cam.rotation_euler=rot.to_euler()
        cam.data.type='PERSP';cam.data.sensor_fit='VERTICAL';cam.data.lens=cam.data.sensor_height*720/h/(2*math.tan(math.radians(27.5)))
        img=shot(w,h)
        img[:,:,:3]+=(1-img[:,:,3:])*np.array(bg)
        return img
    row1=[panel(z,a,.26,'idle',42) for z,a in [(4,-12),(8,10),(12,0)]]
    row2=[panel(5,-90,.1,None,1,bg=[.84,.75,.52]),panel(6,0,.32,'wind-throw',27,bg=[.19,.32,.43]),panel(6,0,.32,'throw',8,bg=[.19,.32,.43])]
    savepic(np.vstack((np.hstack(row1),np.hstack(row2)))[::-1],'tmp/game.png')
