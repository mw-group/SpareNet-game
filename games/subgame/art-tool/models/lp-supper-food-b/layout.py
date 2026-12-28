"""Orthographic model sheet. Rendered in Blender using only the shared unlit colour."""
import numpy as np
import bpy
from mathutils import Vector,Matrix
def ground(t,w,h):
    # Height of the lowest point of the mesh over each pixel of the floor.
    z=np.full((h,w),500,dtype=np.float32)
    for i in t:
        x0,y0=np.maximum(0,i[:,:2].min(0).astype(int))
        x1,y1=np.minimum((w,h),np.ceil(i[:,:2].max(0)).astype(int)+1)
        if x1<=x0 or y1<=y0:continue
        a,b,c=i
        mat=np.stack((b[:2]-a[:2],c[:2]-a[:2])).T
        if abs(np.linalg.det(mat))<.0001:continue
        y,x=np.mgrid[y0:y1,x0:x1];uv=np.linalg.inv(mat)@np.stack([x.ravel()-a[0],y.ravel()-a[1]])
        u,v=uv.reshape(2,y1-y0,x1-x0)
        mask=(u>=0)&(v>=0)&(u+v<=1)
        out=z[y0:y1,x0:x1]
        out[mask]=np.minimum(out[mask],(a[2]+(b[2]-a[2])*u+(c[2]-a[2])*v)[mask])
    def blur(r,d):
        im=np.exp(-z/d)
        for i in range(3):
            for j in [0,1]:
                pad=[(0,0)]*2;pad[j]=(r+1,r)
                dif=np.cumsum(np.pad(im,pad),axis=j)
                im=(np.roll(dif,-2*r-1,axis=j)-dif).take(range(im.shape[j]),axis=j)/(2*r+1)
        return im
    return .25*blur(6,14)+.16*blur(13,32)
def sheet(m,data):
    m.clean()
    mat=m.flatmat('Pigment',bpy.data.images.load(str(m.root/'galley.jpg')))
    textmat=m.flatmat('Ink',rgb=(.038,.103,.111))
    w=1600;h=1488;cw=400;ch=496
    y,x=np.mgrid[:h,:w]
    field=np.exp(-((x%cw-cw*.5)/249)**2-((y%ch-ch*.55)/436)**2)
    bg=np.zeros((h,w,4),np.float32);bg[:,:,:3]=np.array([211,229,226])+field[...,None]*[21,14,13]
    bg[:,:,3]=255
    poses=[
       [(-26,38),(157,24)], [(-21,52),(145,27)],[(24,39),(-134,24)],[(-18,51),(147,32)],
       [(26,36),(-137,31)], [(-19,47),(144,32)],[(20,41),(-138,32)],[(-17,46),(151,30)],
       [(-29,38),(147,26)],[(30,47),(-127,25)],[(17,33),(-139,30)],[(23,42),(-143,29)]]
    for i,(key,(_,p,f,attrs,_)) in enumerate(data.items()):
        ob=m.newobj(key,p,f,mat)
        ob.data.uv_layers.new().data.foreach_set('uv',(attrs['TEXCOORD_0'][f.ravel()]*[1,-1]+[0,1]).astype('f').ravel())
        col=i%4;row=2-i//4
        cx=(col+.5)*cw;cy=ch*row
        for j,(az,el) in enumerate(poses[i]):
            if j:ob=ob.copy();m.sc.collection.objects.link(ob)
            R=m.view(az,el);r=np.array(R)[:3,:3];pp=p@r.T
            mid=(pp.max(0)+pp.min(0))/2
            px=min((343,284)[j]/np.ptp(pp[:,0]),(216,152)[j]/np.ptp(pp[:,1]),(720,540)[j])
            center=np.array([cx,cy+[360,146][j],0.])
            ob.matrix_world=Matrix.Translation(Vector(center))@Matrix.Scale(px,4)@Matrix.Translation(-Vector(mid))@R
            floor=p.copy();floor[:,2]=p[:,2].min()
            shadow=(floor@r.T-mid)*px+center
            shadow[:,0]-=col*cw;shadow[:,1]-=cy
            shadow[:,2]=(p[:,2]-floor[:,2])*px
            piece=bg[row*ch:row*ch+ch,col*cw:col*cw+cw,:3]
            d=ground(shadow[f],cw,ch)
            piece*=1-d[:,:,None]*[.94,.85,.84]
        font=bpy.data.curves.new(key,'FONT')
        font.body=key;font.align_x='CENTER';font.align_y='CENTER';font.space_character=1.08
        font.size=28;font.offset=.26;font.materials.append(textmat)
        title=bpy.data.objects.new('Label',font);m.sc.collection.objects.link(title);title.matrix_world=Matrix.Translation((cx,cy+31,0))
    im=bpy.data.images.new('Seaglass',width=w,height=h,alpha=False)
    im.pixels.foreach_set((bg/255.).ravel());im.update()
    plane=m.newobj('Ground',np.array([[-1,-1,-520],[w+1,-1,-520],[w+1,h+1,-520],[-1,h+1,-520]]),np.array([[0,1,2,3]]),m.flatmat('Ground',im))
    plane.data.uv_layers.new().data.foreach_set('uv',np.array([0,0,1,0,1,1,0,1],np.float32))
    for o in m.sc.objects:o.matrix_world=Matrix.Scale(.005,4)@Matrix.Translation((-w/2,-h/2,0))@o.matrix_world
    m.render('out/sheet.png',w,h,max(w,h)*.005,32)
