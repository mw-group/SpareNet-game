"""Small unlit NumPy rasterizer. Only consumes data read from the finished GLBs."""
import math
import numpy as np
from PIL import Image
from panfile import OUT,NAMES,Pan

PAPER = (247,241,232)


def lookup(tex, s, t):
    h,w = tex.shape[:2]
    x = np.clip(s*w-.5,0,w-1.001)
    y = np.clip(t*h-.5,0,h-1.001)
    i,j = x.astype('i'),y.astype('i')
    a,b = (x-i)[:,None].astype('f'),(y-j)[:,None].astype('f')
    return (1-b)*((1-a)*tex[j,i]+a*tex[j,i+1])+b*((1-a)*tex[j+1,i]+a*tex[j+1,i+1])


class Renderer:
    def __init__(self,filename):
        p = Pan(OUT/filename)
        # Work in the studio's X right, Y forward, Z up.
        self.xyz = p.xyz[:,[0,2,1]].astype(float)*[1,-1,1]
        self.tris = p.f
        self.uv = p.uv.astype(float)
        tex = p.atlas.astype('f')
        self.mips = [tex]
        for _ in range(7):
            h,w = tex.shape[:2]
            tex = tex.reshape(h//2,2,w//2,2,3).mean((1,3))
            self.mips.append(tex)

    def draw(self, width, height, az, el, *, span=0, focus=35, dist=190,
             eye=-152, yaw=0, fov=78, aa=2):
        w,h = width*aa,height*aa
        a,e = np.deg2rad([az+yaw,el])
        right = np.array([-math.sin(a),math.cos(a),0])
        look = np.array([-math.cos(a)*math.cos(e),-math.sin(a)*math.cos(e),math.sin(e)])
        up = np.cross(right,look)
        if span:
            cam = [0,0,focus] - look*650
            focal = w/span
        else:
            cam = [dist*math.cos(math.radians(az)),dist*math.sin(math.radians(az)),eye]
            focal = w/(2*math.tan(math.radians(fov/2)))
        px,py,z = ((self.xyz-cam) @ np.array([right,-up,look]).T).T
        tris,uv=self.tris,self.uv
        if z.min()<1:
            # Looking out from under the bowl puts part of the near rim
            # behind us. Clip in camera coordinates before perspective division.
            pts=np.column_stack((px,py,z,uv))
            faces=[]
            for tri in tris:
                clipped=[]
                prev=pts[tri[-1]]
                for cur in pts[tri]:
                    if (prev[2]<1) != (cur[2]<1):
                        clipped.append(prev+(cur-prev)*((1-prev[2])/(cur[2]-prev[2])))
                    if cur[2]>=1:
                        clipped.append(cur)
                    prev=cur
                for j in range(2,len(clipped)):
                    faces.append([clipped[0],clipped[j-1],clipped[j]])
            verts=np.array(faces).reshape(-1,5)
            px,py,z=verts[:,:3].T
            uv=verts[:,3:]
            tris=np.arange(len(verts)).reshape(-1,3)
        div = np.ones_like(z) if span else 1/z
        xy = np.column_stack((w*.5+focal*px*div-.5,h*.5+focal*py*div-.5))
        # Orthographic depth and reciprocal perspective depth are affine on screen.
        depth = -z if span else div
        zbuf = np.full((h,w),-np.inf,'f')
        image = np.zeros((h,w,4),'uint8')
        for tri in tris:
            pts = xy[tri]
            (x0,y0),(x1,y1),(x2,y2) = pts
            det = (x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
            if det >= -1e-9:   # y is down on screen, so clockwise is the back
                continue
            l,t = np.maximum(np.ceil(pts.min(0)).astype(int),0)
            r,b = np.minimum(np.floor(pts.max(0)).astype(int)+1,(w,h))
            if r<=l or b<=t:
                continue
            dx = (np.arange(l,r)-x0)[None,:]
            dy = (np.arange(t,b)-y0)[:,None]
            vx,vy = (y2-y0)/det,(x0-x2)/det
            wx,wy = (y0-y1)/det,(x1-x0)/det
            v = dx*vx + dy*vy
            u = dx*wx + dy*wy
            mask = (v>=-1.e-9)&(u>=-1.e-9)&(v+u<=1.000000001)
            row,col = np.nonzero(mask)
            if not len(row):
                continue
            v,u = v[row,col],u[row,col]
            row+=t
            col+=l
            d0,d1,d2 = depth[tri]
            d = d0 + v*(d1-d0) + u*(d2-d0)
            ok = d>zbuf[row,col]
            if not ok.any():
                continue
            row,col,v,u,d = row[ok],col[ok],v[ok],u[ok],d[ok]
            zbuf[row,col] = d
            rec = 1 if span else d
            q0,q1,q2 = uv[tri]*div[tri,None]
            s,tv = [(i+v*(j-i)+u*(k-i))/rec for i,j,k in zip(q0,q1,q2)]
            # Compute trilinear minification from perspective-correct
            # texture derivatives, measured per supersample.
            def footprint(av,au):
                ds,dt = av*(q1-q0)+au*(q2-q0)
                if span:
                    return np.hypot(ds,dt)
                dz = av*(d1-d0)+au*(d2-d0)
                return np.hypot(ds-s*dz,dt-tv*dz)/d
            rho = np.maximum(footprint(vx,wx),footprint(vy,wy))
            lod = np.clip(np.log2(np.maximum(1,1024*rho)),0,len(self.mips)-1.0001)
            if np.max(lod)<.001:
                rgb = lookup(self.mips[0],s,tv)
            elif span:
                idx = int(lod)
                rgb = (1+idx-lod)*lookup(self.mips[idx],s,tv)+(lod-idx)*lookup(self.mips[idx+1],s,tv)
            else:
                rgb = np.empty((len(row),3),'f')
                for idx in range(int(lod.min()),int(lod.max())+1):
                    slots=(lod>=idx)&(lod<idx+1)
                    k = (lod[slots]-idx)[:,None]
                    p,q = s[slots],tv[slots]
                    rgb[slots]=(1-k)*lookup(self.mips[idx],p,q)+k*lookup(self.mips[idx+1],p,q)
            image[row,col,:3] = np.clip(rgb+.5,0,255).astype('uint8')
            image[row,col,3] = 255
        out = Image.fromarray(image)
        return out if aa==1 else out.resize((width,height),Image.Resampling.LANCZOS)


def onpaper(model,haze=0):
    page=Image.new('RGB',model.size,PAPER)
    page.paste(model,(0,0),model.getchannel('A').point(lambda a: round((1-haze)*a)))
    return page


INSIDE = dict(dist=90,eye=26-240*math.tan(math.radians(25)),fov=66)
OUTSIDE = dict(dist=190,eye=26-178,fov=72,yaw=-19)


def review():
    shots=[(-90,2),(90,2),(180,5),(0,5),(-94,22),(-135,31)]
    page=Image.new('RGB',(1600,2140),PAPER)
    for i,name in enumerate(NAMES):
        model=Renderer(name)
        for j,(a,e) in enumerate(shots):
            im=model.draw(800,294 if j<4 else 470,a,e,span=326,focus=39 if j<4 else 40)
            page.paste(onpaper(im),(800*(j%2),1070*i+[0,294,588][j//2]))
    page.save('tmp/angles.jpg',quality=95)
    model=Renderer(NAMES[0])
    onpaper(model.draw(880,880,-90,90,span=310)).save('tmp/plan.png')
    onpaper(model.draw(1200,650,-77,35,**OUTSIDE),.6).save('tmp/mist.png')
    onpaper(model.draw(1200,600,90,25,**INSIDE),.6).save('tmp/mist2.png')
    onpaper(model.draw(1200,650,-90,35,dist=190),.6).save('tmp/straight.png')


if __name__=='__main__':
    review()
