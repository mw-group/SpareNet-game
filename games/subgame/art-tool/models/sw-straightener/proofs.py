"""Flat, unlit proof of the actual skinned GLB without starting Blender."""
from pathlib import Path
import numpy as np
from PIL import Image
from verify import File, Rx, Rz, V, Z, Bones, testpose
from view import raster

class Proof:
    def __init__(self, path):
        self.gl = File(path)
        self.tex = np.asarray(self.gl.tex, np.float32)
        self.bones = [self.gl.ns[i]['name'] for i in self.gl.skin['joints']]
        self.shapes = list(self.gl.meshes())
        self.uv = np.vstack([shape[-1] for shape in self.shapes])
        self.tri = np.vstack([shape[-2]+bias for shape,bias in zip(self.shapes,[0,len(self.shapes[0][0])])])
        self.cache = {}

    def skin(self,clip,frame=0):
        if (clip, frame) not in self.cache:
            if clip in self.gl.anim or clip is None:
                m = self.gl.matrices(clip,frame)
                matrices = np.asarray([m[n][:3] for n in self.bones])
                joints = self.gl.joints.copy()
            else:
                # The original seven non-published posing tests.
                p = testpose(clip)
                m = dict(zip(Bones,p.skin()))
                matrices = np.asarray([m[n] for n in self.bones])
                joints = p.p
            out = []
            for p,j,w,f,u in self.shapes:
                t = (matrices[j]*w[:,:,None,None]).sum(axis=1)
                out.append(np.einsum('nij,nj->ni',t,np.c_[p,np.ones(len(p))]))
            self.cache[clip,frame] = np.vstack(out), joints
        return self.cache[clip,frame]

    def draw(self,clip,frame,w,h,angle=0,span=5.1,centre=None,pitch=0,distance=None,ss=2,rule=True,align=False):
        pos,joints = self.skin(clip,frame)
        if centre is None: centre = [.09,0,2.47]
        a = (pos-np.array(centre)) @ Rz(-angle).T
        if distance:
            # A fixed-height observer at eye level, pitching towards the same
            # point on the central axis from both distances.
            dz = centre[2]-1.8
            pitch = -np.degrees(np.arctan2(dz,distance))
        p = a @ Rx(pitch).T
        if distance:
            depth = np.hypot(distance,dz)+p[:,1]
            p[:,[0,2]] *= distance/depth[:,None]
            p[:,1] = -1/depth
        screen = np.column_stack((p[:,0],-p[:,2],-p[:,1]))
        screen[:,:2] = screen[:,:2]*h/span + np.array([w/2,h/2])
        n = len(self.tri) if rule else len(self.shapes[0][-2])
        # Back faces point away from the camera in this projection.
        if align:
            pts = screen[:None if rule else len(self.shapes[0][0]),:2]
            screen[:,:2] += np.array([w,h])*.5 - (pts.min(0)+pts.max(0))*.5
            # Lock feet to the same camera ground plane in distance views.
            if distance:
                screen[:,1] = -p[:,2]*(h/span)+h*.5-32/distance
            if np.any(pts.min(0)<1) or np.any(pts.max(0)>[w-1,h-1]):
                raise ValueError(('clip',clip,angle,pts.min(0),pts.max(0),w,h))
        tri = self.tri[:n]
        pts = screen[tri]
        d,e = (pts[:,1]-pts[:,0]),(pts[:,2]-pts[:,0])
        see = d[:,0]*e[:,1] < d[:,1]*e[:,0]
        return raster(screen,tri[see],self.uv[:n][see],self.tex,(w,h),ss,perspective=bool(distance))

def over(pic,bg):
    return np.uint8(np.clip(pic[:,:,:3]+(1-pic[:,:,3:])*np.asarray(bg)+.5,0,255))

def study(model):
    cols = []
    for a,c in [(0,0),(45,126),(90,0),(135,225),(180,0)]:
        centre = V(.10 if a<85 or a>155 else .02, -.16,2.38)
        shot = model.draw('idle',8,372,1030,a,5.04,centre,ss=3)
        cols.append(over(shot,[c]*3))
    Image.fromarray(np.hstack(cols)).save('tmp/matte/angles.png')
    cols = []
    for a,c in [(0,125),(-48,213),(-90,134),(-136,12),(180,220)]:
        centre= V(-.12,-.16,2.45)
        shot = model.draw('idle2',17,374,1030,a,5.04,centre,ss=2)
        cols.append(over(shot,[c]*3))
    Image.fromarray(np.hstack(cols)).save('tmp/matte/reverse.png')
    cols=[]
    for angle,q in [(-15,'chest'),(70,'chest'),(149,'chest')]:
        j=model.skin('idle2',17)[1]
        base=j[q]+Z*.34
        shot=model.draw('idle2',17,578,707,angle,1.85,base,-4,ss=2)
        cols.append(over(shot,[152,149,143]))
    Image.fromarray(np.hstack(cols)).save('tmp/matte/detail.png')

if __name__=='__main__':
    m=Proof('out/sw-straightener.glb')
    study(m)

def board(m,path):
    from sheet import words,man,stroke
    paper = (213,209,200)
    pale = (238,235,227)
    black = (34,33,31)
    soft = (95,91,83)
    middle = (161,157,148)
    sheet = np.full((3640,1600,3),paper,np.uint8)
    def print_at(x,y,s,h=13,ink=black,align=0,w=1.45):
        words(sheet,x,y,s,h,ink,align,w)
    def place(x,y,pic):
        h,w = pic.shape[:2]
        rect = sheet[y:y+h,x:x+w]
        rect[:] = over(pic,rect)
    def bar(y,left,right):
        sheet[y:y+54] = black
        print_at(30,y+20,left,15,pale)
        print_at(1570,y+21,right,13,pale,1)
    def dial(x,y):
        dx,dy = np.sin(np.arange(81)*np.pi/40),np.cos(np.arange(81)*np.pi/40)
        for i in range(80):
            stroke(sheet,x+21*dx[i],y+21*dy[i],x+21*dx[i+1],y+21*dy[i+1],pale,1.4)
            if i%5==0:
                r = 12 if i%20==0 else 15
                stroke(sheet,x+r*dx[i],y+r*dy[i],x+17*dx[i],y+17*dy[i],paper,1.35)
        stroke(sheet,x,y,x,y,paper,3.2)
    sheet[:94]=black
    dial(52,47)
    print_at(98,31,'THE STRAIGHTENER',31,pale,0,2.45)
    print_at(1570,39,'THE PILLAR     /     4.40 M     +     6.40 M',14,pale,1,1.5)
    # Full, constant-scale elevations. A small height register ties the
    # figure and the oversize rule to the same ground line.
    px = 1072/6.68
    for x,s in [(19,1),(1581,-1)]:
        for k in range(65):
            y = 104+536+(3.2-k*.1)*px
            stroke(sheet,x,y,x+s*(13 if k%10==0 else 8 if k%5==0 else 4),y,
                   (134,129,119) if k%5==0 else (173,168,158),1)
    for i,(clip,f,a,title) in enumerate([('idle',8,0,'FRONT   /   09'),('idle2',17,90,'PROFILE   /   00'),
                              ('idle',8,180,'BACK   /   09'),('idle',8,39,'THREE QUARTER')]):
        place(i*400+16,104,m.draw(clip,f,368,1072,a,6.68,ss=3,align=True))
        print_at(200+400*i,1183,title,13,black,.5)
    bar(1225,'08 M     /     UNLIT','EYE HEIGHT   1.80 M      /      TRAVELLER   1.80 M')
    bar(1785,'16 M     /     UNLIT','SAME LENS      /      SAME EYE HEIGHT')
    # All backgrounds composite exactly the same rendered pixels. Distance
    # is measured to the axis through the feet. The short row is cropped,
    # with unchanged focal length. No outlines are applied to the model.
    grounds = [((0,0,0),(163,161,157)),((128,128,128),(212,211,207)),(pale,(115,112,105))]
    for distance,top,h,gap in [(8,1279,468,38),(16,1839,244,37)]:
        for i,(bg,ink) in enumerate(grounds):
            l,r=[0,533,1067,1600][i:i+2]
            sheet[top:top+h+gap,l:r] = bg
        for x,clip,a,name in [(71,'idle',0,'LEAN'),(239,'idle2',0,'UPRIGHT'),(350,'idle',90,'SIDE'),(462,'idle',180,'BACK')]:
            f = 17 if clip=='idle2' else 8
            width = 138 if a!=90 else 84
            shot=m.draw(clip,f,width,h,a,h*distance/521,V(0,0,3.2),
                        distance=distance,ss=4 if distance==8 else 7,align=True)
            for i,(bg,ink) in enumerate(grounds):
                base = [0,533,1067][i]
                place(base+x-width//2,top,shot)
                print_at(base+x,top+h+9,name,11,ink,.5,1.35)
        for i,(bg,ink) in enumerate(grounds):
            # Match the height of a vertical segment in the camera plane.
            d = np.hypot(distance,1.4)
            pixel = lambda dz: 521*distance*dz/(d*d+1.4*dz)
            ht = pixel(-1.4)-pixel(-3.2)
            man(sheet,[0,533,1067][i]+156,top+h*.5-pixel(-3.2)-32/distance,ht,ink)
    sheet[2120:2660,:516]=(159,155,148)
    sheet[2120:2660,516:1008]=(177,173,165)
    sheet[2120:2660,1008:]=(112,110,104)
    # Study the portrait, the dry hair, and the vertical against the lean.
    for x,w,clip,f,j,a,span,z in [(0,516,'idle2',17,'head',-16,.746,.176),
                   (516,492,'idle2',17,'head',74,.788,.165),
                   (1008,592,'idle',8,'chest',-8,1.27,.178)]:
        anchor = m.skin(clip,f)[1][j]+Z*z
        place(x,2120,m.draw(clip,f,w,540,a,span,anchor,pitch=-3,ss=2))
    bar(2660,'RANGE OF MOTION','SEVEN SKIN TESTS     /     30 FPS')
    sheet[2714:3060]=(199,194,185)
    for i,(pose,a,caption) in enumerate([('lift',7,'LIFT'),('level',-15,'STRIKE'),('left',26,'TURN L  100'),
                      ('right',-26,'TURN R  100'),('bend',2,'LEAN  30'),('kneel',51,'KNEEL  45')]):
        pts = m.skin(pose)[0]@Rz(-a).T
        dx,_,dz = np.ptp(pts,axis=0)
        h,w=284,256
        size = max(dz,dx*h/w)*1.065
        place(7+266*i,2726,m.draw(pose,0,w,h,a,size,ss=3,align=True))
        print_at(135+266*i,3021,caption,12,black,.5)
    sheet[3060:3210]=(174,170,162)
    place(336,3060,m.draw('prone',0,928,150,90,1.04,pitch=2,rule=False,ss=3,align=True))
    print_at(145,3129,'PRONE',12,black,.5)
    print_at(1455,3129,'07  /  07',12,black,.5)
    bar(3210,'WALK     /     1.70 M/S','54 FRAMES     /     1.80 S')
    for i in range(10):
        t=round(5.4*i)
        place(i*160,3268,m.draw('walk',t,160,328,64,6.99,ss=4,align=True))
        print_at(i*160+80,3604,'%02d'%t,12,black,.5)
    Image.fromarray(sheet).save(path)
