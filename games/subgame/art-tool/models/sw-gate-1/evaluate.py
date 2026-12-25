"""Measure raw orthographic screen coverage and average painted values at a switch."""
import numpy as np
from math import cos,sin,radians
import atlas as A

def compare(models):
    img=A.read('tmp/atlas.jpg')
    def view(key,angle,elev=0):
        a=radians(angle);e=radians(elev)
        mat=np.array([(cos(a),-sin(a),0),(sin(a)*sin(e),cos(a)*sin(e),cos(e)),(sin(a)*cos(e),cos(a)*cos(e),-sin(e))])
        scale=44
        pixels=np.full((scale*16,scale*12),-1.)
        z=np.ones_like(pixels)*1.e6
        for obj in models[key]:
            md=obj.data
            verts=np.array([v.co[:] for v in md.vertices])@mat.T*scale+[scale*6.01,scale*6.03,0]
            for tri in md.loop_triangles:
                va,vb,vc=verts[list(tri.vertices)]
                xy=np.array([va,vb,vc])[:,:2]
                x0,y0=np.ceil(xy.min(0)).astype(int)
                x1,y1=xy.max(0).astype(int)+1
                d=vb-va;f=vc-va
                det=d[0]*f[1]-d[1]*f[0]
                if abs(det)<1.e-5 or x1<=x0 or y1<=y0:continue
                y,x=np.ogrid[y0:y1,x0:x1]
                b=((x-va[0])*f[1]-(y-va[1])*f[0])/det
                c=(-(x-va[0])*d[1]+(y-va[1])*d[0])/det
                dep=va[2]+b*d[2]+c*f[2]
                zz=z[y0:y1,x0:x1]
                use=(b>=0)&(c>=0)&(b+c<=1)&(dep<zz)
                if not use.any():continue
                zz[use]=dep[use]
                U,V,W=np.array([md.uv_layers[0].data[i].uv[:] for i in tri.loops])*1024
                uv=(U+b[use,None]*(V-U)+c[use,None]*(W-U)).astype(int)
                pixels[y0:y1,x0:x1][use]=img[1023-uv[:,1],uv[:,0],1]
        return pixels
    for key in ['steps','wall','arch','pier','lamp']:
        print(key)
        for az,el in [(0,0),(180,0),(90,0),(270,0),(38,15),(0,90)]:
            a,b=view(key,az,el),view(key+'-far',az,el)
            p=a>=0;q=b>=0
            print('%3d %2d'%(az,el), 'overlap=%0.3f'%((p&q).sum()/max(1,(p|q).sum())), 'area=%0.3f'%(q.sum()/max(1,p.sum())), 'value', round(a[p].mean()) if p.any() else '-',round(b[q].mean()) if q.any() else '-')
