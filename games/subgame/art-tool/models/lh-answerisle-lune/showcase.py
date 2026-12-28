import bpy,numpy as np,os,math
from mathutils import Vector
def render(scene,az,el,w,h,centre,span=2,distance=None):
    c=scene.camera
    c.rotation_euler=(math.radians(90-el),0,math.radians(az))
    c.location=Vector(centre)+c.rotation_euler.to_matrix()@Vector((0,0,distance or 6))
    c.data.type='PERSP' if distance else 'ORTHO'
    c.data.ortho_scale=span
    if distance:c.data.angle=math.radians(42)
    scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.render.filepath=os.path.abspath('tmp/frame.png')
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(scene.render.filepath,check_existing=False)
    ar=np.empty(w*h*4,'f');im.pixels.foreach_get(ar)
    bpy.data.images.remove(im)
    return ar.reshape(h,w,4)
def flatten(a,b):
    return a[:,:,:3]*a[:,:,3:]+b*(1-a[:,:,3:])
def distances(scene,pose,save):
    tiles=[]
    for d,ang,el,ac,f,z in [(2.5,8,3,'talk',29,.8),(6,155,34,'walk',13,.78),(9,180,38,'stand',35,.78)]:
        pose(ac,f)
        a=render(scene,ang,el,536,656,(0,0,z),distance=d)
        tiles.append(flatten(a,np.array([.82,.89,.85])))
    save('tmp/game.png',np.hstack(tiles))
def lettering(bg,token,centre,y):
    forms=dict(W='0027436780',A='073067 1555',L='000767',K='0007 0560 2367',
               V='00374770',E='60000767 0353',F='0007 0060 0353',I='2027',
               S='60100102234465665707',H='0007 6067 0363',P='07005061635404',
               C='601002051767',T='0060 3037',R='07005061635404 3467')
    widths=dict(I=0,W=8,K=6)
    x=centre-sum(2*widths.get(c,6)+6 for c in token)/2+3
    def line(x0,y0,x1,y1):
        xlow=int(min(x0,x1))-2;ylow=int(min(y0,y1))-2
        xhi=int(max(x0,x1))+3;yhi=int(max(y0,y1))+3
        Y,X=np.mgrid[ylow:yhi,xlow:xhi]
        t=np.clip(((X-x0)*(x1-x0)+(Y-y0)*(y1-y0))/max(.001,((x1-x0)**2+(y1-y0)**2)),0,1)
        r=np.hypot(X-x0-t*(x1-x0),Y-y0-t*(y1-y0))
        a=np.clip(1.49-r,0,1)[:,:,None]
        dst=bg[ylow:yhi,xlow:xhi]
        dst[:]=dst*(1-a)+np.array([.216,.303,.372])*a
    for c in token:
        for path in forms[c].split():
            pts=[(x+2*(int(a)-(2 if c=='I' else 0)),y+14-2*int(b)) for a,b in zip(path[::2],path[1::2])]
            for a,b in zip(pts,pts[1:]):line(*a,*b)
        x+=2*widths.get(c,6)+6

def sheet(scene,rig,body,pose,save):
    w=1600;h=1110
    y,x=np.mgrid[:h,:w]
    warm=np.array([.999,.98,.943])
    sand=np.array([.967,.936,.864])
    sea=np.array([.856,.923,.897])
    sky=np.array([.907,.953,.944])
    def grad(a,b,k):
        return a+(b-a)*np.clip(k,0,1)[:,:,None]
    bg=np.where((y<424)[:,:,None],grad(sea,sky,y/424),grad(sand,warm,np.sqrt(np.maximum(0,(y-424)/685))))
    rng=np.random.default_rng(48)
    bg+=rng.normal(0,.0025,(h,w,1))
    def place(centre,baseline,az,el,scale,maxw,shadow,hgt=0):
        # Size by the actual skinned bounds in camera space.
        c=scene.camera
        c.rotation_euler=(math.radians(90-el),0,math.radians(az))
        rot=np.array(c.rotation_euler.to_matrix())
        ob=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        ar=np.empty(len(ob.data.vertices)*3,'f')
        ob.data.vertices.foreach_get('co',ar)
        p=ar.reshape(-1,3)@rot
        mid=(p.max(0)+p.min(0))/2
        dx,dy,dz=np.ptp(p,axis=0)
        px=min(scale,maxw/dx)
        ww=math.ceil(dx*px)+6;hh=math.ceil(dy*px)+6
        ss=3
        a=render(scene,az,el,ww*ss,hh*ss,rot@mid,max(ww,hh)/px)
        l=round(centre-ww/2);b=baseline-3+hgt
        assert b+hh<h and l>=0 and l+ww<=w,(l,b,ww,hh,centre)
        u=x-centre
        v=y-baseline
        shadowx=shadow
        blob=(np.exp(-((u/shadowx)**2+(v/8)**2))*.09+np.exp(-((u/(shadowx*.79))**2+(v/4.1)**2))*(.05 if hgt else .16))[:,:,None]
        bg[:]*=(1-blob)
        dest=bg[b:b+hh,l:l+ww]
        a[:,:,:3]*=a[:,:,3:]
        img=a.reshape(hh,ss,ww,ss,4).mean((1,3))
        dest[:]=img[:,:,:3]+dest*(1-img[:,:,3:])
    rig.data.pose_position='REST'
    for i,(az,el) in enumerate([(0,0),(90,0),(180,0),(-37,5)]):
        place(202+399*i,465,az,el,381,374,124)
    scenes=[('walk',13,146,22),('wave',12,18,5),('fish',22,-53,7),('pick',8,36,9),('sit',36,27,10),('cheer',22,0,5)]
    for i,(action,f,az,el) in enumerate(scenes):
        pose(action,f)
        cx=round((i+.5)*w/6)
        place(cx,70,az,el,185,248,71,19 if i==5 else 0)
        lettering(bg,action.upper(),cx,31)
    save('out/sheet.png',np.clip(bg,0,1))
