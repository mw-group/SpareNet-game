"""Unlit turntable stage. The shadow wash on the ground belongs to the sheet only."""
from mathutils import Matrix,Vector
import math,numpy as np,bpy

class Ground:
    def __init__(self,w,h):
        self.w=w
        self.h=h
        y,x=np.ogrid[0:h,0:w]
        val=np.exp(-((x/w-.49)**2*2.37+(y/h-.44)**2*2.8))
        self.data=np.empty((h,w,4),np.float32)
        self.data[:,:,0]=212+31*val+4*y/h
        self.data[:,:,1]=223+23*val
        self.data[:,:,2]=224+16*val-4*y/h
    def spot(self,x,y,w,h,a,ang=0):
        t=math.radians(ang)
        dx=int(3*(abs(w*math.cos(t))+abs(h*math.sin(t))))+2
        dy=int(3*(abs(w*math.sin(t))+abs(h*math.cos(t))))+2
        l,r=max(0,int(x)-dx),min(self.w,int(x)+dx)
        u,d=max(0,int(y)-dy),min(self.h,int(y)+dy)
        Y,X=np.ogrid[u:d,l:r]
        X=X-x
        Y=Y-y
        fall=np.exp(-((X*math.cos(t)+Y*math.sin(t))/w)**2-((Y*math.cos(t)-X*math.sin(t))/h)**2)
        self.data[u:d,l:r,:3]*=(1-a*fall)[:,:,None]
    def cast(self,r,mid,x,y,s):
        def project(a,b):
            p=r@Vector((a,b,-1.268))-Vector(mid)
            return x+p[0]*s,y-p[1]*s
        def ang(a,b):
            p,q=project(a,b)
            i,j=project(0,0)
            return math.degrees(math.atan2(q-j,p-i))
        for a,b in [(-1.145,-.35),(1.145,-.35),(0,-1.85)]:
            X,Y=project(a,b)
            self.spot(X,Y,.45*s,.11*s,.136)
            self.spot(X,Y,.197*s,.044*s,.207)
        self.spot(*project(.03,-.47),s*1.72,s*.33,.09,ang(0,1))
        self.spot(*project(.055,-.09),s*2.89,s*.40,.085,ang(1,0))
    def setup(self):
        w=self.w
        h=self.h
        self.data[:,:,:3]=((self.data[:,:,:3]/255+.055)/1.055)**2.4
        self.data[:,:,3]=1
        im=bpy.data.images.new('Skylight',width=w,height=h,float_buffer=True)
        im.pixels.foreach_set(self.data[::-1].ravel())
        bpy.ops.mesh.primitive_plane_add(size=1,location=(0,0,-11))
        ob=bpy.context.object
        ob.scale=(w/100,h/100,1)
        mat=bpy.data.materials.new('Paper')
        mat.use_nodes=True
        tr=mat.node_tree
        tex=tr.nodes.new('ShaderNodeTexImage')
        tex.image=im
        em=tr.nodes.new('ShaderNodeEmission')
        tr.links.new(tex.outputs[0],em.inputs[0])
        tr.links.new(em.outputs[0],next(n for n in tr.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
        ob.data.materials.append(mat)
def chase(sc,filename):
    bpy.ops.object.camera_add()
    cam=bpy.context.object
    sc.camera=cam
    cam.data.type='PERSP'
    cam.data.angle=math.radians(64)
    sc.render.resolution_x=720
    sc.render.resolution_y=420
    sc.cycles.samples=16
    for radius,yaw,pitch in [(12,179,21),(20,163,27)]:
        r=math.radians(yaw)
        t=math.radians(pitch)
        cam.location=(radius*math.sin(r)*math.cos(t),-radius*math.cos(r)*math.cos(t),radius*math.sin(t))
        cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=filename+str(radius)+'.png'
        bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam,do_unlink=True)
